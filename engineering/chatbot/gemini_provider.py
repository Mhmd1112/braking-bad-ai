"""Stdlib-only Gemini REST API adapter implementing LLMProvider.

Secret handling rules:
- Reads GEMINI_API_KEY and GEMINI_MODEL strictly from environment variables.
- Sends the API key ONLY in the `x-goog-api-key` HTTP header (never in the URL).
- Never prints, logs, echoes, or includes the API key or request headers in errors.
- Uses Python standard library `urllib.request` only (no third-party SDK).
"""

from __future__ import annotations

import json
import os
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from engineering.chatbot.provider import LLMProvider, LLMResponse, Message, ToolSpec

_GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"
_KEY_LIKE_RE = re.compile(r"(AIza[0-9A-Za-z\-_]{20,}|sk-[A-Za-z0-9]{20,})")
_URL_QUERY_RE = re.compile(r"\?[^\s\"'<>]+")


class GeminiProviderError(RuntimeError):
    """Raised when a Gemini REST call fails, carrying a short secret-safe reason."""

    def __init__(self, message: str, *, short_reason: str | None = None) -> None:
        super().__init__(message)
        self.short_reason = short_reason or message


class GeminiConfigError(GeminiProviderError):
    """Raised when GEMINI_API_KEY or GEMINI_MODEL is missing."""


def _scrub_and_truncate(text: str, secret: str, *, max_len: int = 200) -> str:
    cleaned = text.replace("\r", " ").replace("\n", " ").strip()
    if secret:
        cleaned = cleaned.replace(secret, "[REDACTED]")
    cleaned = _KEY_LIKE_RE.sub("[REDACTED]", cleaned)
    cleaned = _URL_QUERY_RE.sub("?[REDACTED]", cleaned)
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 3].rstrip() + "..."
    return cleaned


def _extract_http_error_detail(exc: urllib.error.HTTPError, secret: str) -> str:
    code = getattr(exc, "code", "unknown")
    raw_body = ""
    try:
        raw_bytes = exc.read()
        if isinstance(raw_bytes, bytes):
            raw_body = raw_bytes.decode("utf-8", errors="replace")
        elif isinstance(raw_bytes, str):
            raw_body = raw_bytes
    except Exception:
        raw_body = ""

    err_status = ""
    err_message = ""
    if raw_body.strip():
        try:
            parsed = json.loads(raw_body)
            err_obj = parsed.get("error") if isinstance(parsed, dict) else None
            if isinstance(err_obj, dict):
                err_status = str(err_obj.get("status", "")).strip()
                err_message = str(err_obj.get("message", "")).strip()
        except json.JSONDecodeError:
            err_message = raw_body.strip()

    if err_status and err_message:
        detail = f"HTTP {code} {err_status}: {err_message}"
    elif err_message:
        detail = f"HTTP {code}: {err_message}"
    elif err_status:
        detail = f"HTTP {code} {err_status}"
    else:
        detail = f"HTTP {code}"
    return _scrub_and_truncate(detail, secret, max_len=200)


class GeminiProvider(LLMProvider):
    """Provider adapter calling the Gemini generateContent REST API via urllib."""

    def __init__(
        self,
        *,
        env: Mapping[str, str] | None = None,
        timeout_s: float = 20.0,
        max_retries: int = 1,
        http_opener: Callable[[urllib.request.Request, float], Any] | None = None,
        debug_provider: bool = False,
    ) -> None:
        source_env = env if env is not None else os.environ
        api_key = str(source_env.get("GEMINI_API_KEY", "")).strip()
        model = str(source_env.get("GEMINI_MODEL", "")).strip()

        if not api_key:
            raise GeminiConfigError(
                "Missing required environment variable: GEMINI_API_KEY is not set.",
                short_reason="missing_GEMINI_API_KEY",
            )
        if not model:
            raise GeminiConfigError(
                "Missing required environment variable: GEMINI_MODEL is not set.",
                short_reason="missing_GEMINI_MODEL",
            )

        self._api_key = api_key
        self._model = model.removeprefix("models/")
        self._timeout_s = float(timeout_s)
        self._max_retries = max(0, int(max_retries))
        self._http_opener = http_opener
        self._debug_provider = bool(debug_provider)

    @property
    def name(self) -> str:
        return "gemini"

    def _endpoint_url(self) -> str:
        safe_model = urllib.parse.quote(self._model, safe="-._")
        return f"{_GEMINI_BASE_URL}/{safe_model}:generateContent"

    def _build_payload(
        self,
        system_prompt: str,
        messages: Sequence[Message],
    ) -> dict[str, Any]:
        contents: list[dict[str, Any]] = []
        for msg in messages:
            if msg.role == "system":
                continue
            role = "model" if msg.role == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": msg.content}]})
        if not contents:
            contents.append({"role": "user", "parts": [{"text": ""}]})

        return {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": contents,
            "generationConfig": {
                "temperature": 0.0,
            },
        }

    def generate(
        self,
        system_prompt: str,
        messages: Sequence[Message],
        tools: Sequence[ToolSpec] = (),
    ) -> LLMResponse:
        del tools  # Deterministic tool execution is handled by the orchestrator.
        url = self._endpoint_url()
        payload = self._build_payload(system_prompt, messages)
        body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")

        if self._debug_provider:
            parsed_url = urllib.parse.urlsplit(url)
            print(
                f"[debug-provider] model={self._model} url_path={parsed_url.path} "
                f"request_body_keys={sorted(payload.keys())}",
                file=sys.stderr,
            )

        headers = {
            "Content-Type": "application/json; charset=utf-8",
            "x-goog-api-key": self._api_key,
        }

        last_error: Exception | None = None
        attempts = 1 + self._max_retries
        for attempt in range(attempts):
            req = urllib.request.Request(
                url=url,
                data=body_bytes,
                headers=headers,
                method="POST",
            )
            try:
                if self._http_opener is not None:
                    resp = self._http_opener(req, self._timeout_s)
                else:
                    resp = urllib.request.urlopen(req, timeout=self._timeout_s)
                with resp:
                    raw = resp.read().decode("utf-8", errors="replace")
                return self._parse_response(raw)
            except urllib.error.HTTPError as exc:
                status = getattr(exc, "code", "unknown")
                if status in {429, 500, 502, 503, 504} and attempt + 1 < attempts:
                    last_error = exc
                    continue
                detail = _extract_http_error_detail(exc, self._api_key)
                raise GeminiProviderError(
                    f"Gemini API HTTP error ({detail}).",
                    short_reason=detail,
                ) from None
            except (TimeoutError, socket.timeout) as exc:
                last_error = exc
                if attempt + 1 < attempts:
                    continue
                raise GeminiProviderError(
                    f"Gemini API request timed out after {attempts} attempt(s).",
                    short_reason="timeout",
                ) from None
            except urllib.error.URLError as exc:
                last_error = exc
                if attempt + 1 < attempts:
                    continue
                inner = getattr(exc, "reason", exc)
                cls_name = type(inner).__name__ if isinstance(inner, BaseException) else "URLError"
                scrubbed = _scrub_and_truncate(f"{cls_name}: {inner}", self._api_key, max_len=200)
                raise GeminiProviderError(
                    f"Gemini API network error: {scrubbed}",
                    short_reason=scrubbed,
                ) from None
            except GeminiProviderError:
                raise
            except Exception as exc:
                scrubbed = _scrub_and_truncate(f"{type(exc).__name__}: {exc}", self._api_key, max_len=200)
                raise GeminiProviderError(
                    f"Gemini API call failed: {scrubbed}",
                    short_reason=scrubbed,
                ) from None

        scrubbed_last = _scrub_and_truncate(
            f"{type(last_error).__name__}: {last_error}" if last_error is not None else "unknown_error",
            self._api_key,
            max_len=200,
        )
        raise GeminiProviderError(
            f"Gemini API call failed: {scrubbed_last}",
            short_reason=scrubbed_last,
        )

    def _parse_response(self, raw_json: str) -> LLMResponse:
        try:
            data = json.loads(raw_json)
        except json.JSONDecodeError:
            raise GeminiProviderError(
                "Gemini API returned invalid JSON.",
                short_reason="invalid_json",
            ) from None

        if not isinstance(data, dict):
            raise GeminiProviderError(
                "Gemini API returned unexpected JSON structure.",
                short_reason="invalid_json",
            )

        prompt_fb = data.get("promptFeedback")
        if isinstance(prompt_fb, dict) and prompt_fb.get("blockReason"):
            block_reason = str(prompt_fb["blockReason"]).strip()
            raise GeminiProviderError(
                f"Gemini API blocked prompt ({block_reason}).",
                short_reason=f"blocked:{block_reason}",
            )

        candidates = data.get("candidates")
        if not isinstance(candidates, list) or not candidates:
            raise GeminiProviderError(
                "Gemini API returned no candidates.",
                short_reason="no_candidates",
            )

        first = candidates[0] if isinstance(candidates[0], dict) else {}
        finish_reason = str(first.get("finishReason", "")).strip()
        content = first.get("content") or {}
        parts = content.get("parts") or []
        texts = [str(p.get("text", "")) for p in parts if isinstance(p, dict) and p.get("text")]
        reply_text = "\n".join(texts).strip()

        if finish_reason and finish_reason != "STOP":
            raise GeminiProviderError(
                f"Gemini API finished with finishReason={finish_reason}.",
                short_reason=f"finishReason:{finish_reason}",
            )

        if not reply_text:
            raise GeminiProviderError(
                "Gemini API returned an empty response.",
                short_reason="empty_response",
            )

        return LLMResponse(text=reply_text, provider_name=self.name)
