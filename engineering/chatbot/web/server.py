"""Local stdlib-only HTTP JSON API server for Elevator AI (127.0.0.1 only).

Endpoints:
- GET  /api/config  -> available providers (booleans only; never env values)
- POST /api/ask     -> PROTOTYPE mode (G-180 T3 case study)
- POST /api/expert  -> EXPERT mode (all user-supplied ExpertInputs)
- POST /api/simple  -> SIMPLE mode (session slots + defaults gate)

Security invariants:
- Binds strictly to 127.0.0.1 (refuses non-loopback addresses).
- Rejects request bodies > 50 KB (51,200 bytes) with HTTP 413 JSON.
- HTML-escapes returned text fields to neutralize injected <script> payloads.
- API keys stay in environment variables only; never logged or returned.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import urllib.parse
from collections.abc import Mapping
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from engineering.chatbot.conversation.agent import ConversationAgent
from engineering.chatbot.conversation.tools import ConversationToolbox
from engineering.chatbot.expert.engine import (
    EXPERT_BOUNDARY,
    EXPERT_EVIDENCE_CLASS,
    expert_inputs_from_mapping,
)
from engineering.chatbot.gemini_provider import GeminiConfigError, GeminiProvider
from engineering.chatbot.knowledge import KnowledgeBase
from engineering.chatbot.orchestrator import ChatbotOrchestrator
from engineering.chatbot.provider import LLMProvider, MockProvider
from engineering.chatbot.simple.defaults import load_defaults_table
from engineering.chatbot.simple.engine import (
    CAVEAT_AR,
    CAVEAT_EN,
    compute_simple_analysis,
    format_simple_report,
)
from engineering.chatbot.simple.session import SLOT_ORDER, SimpleSession
from engineering.core.validation import EngineeringInputError

LOOPBACK_HOST = "127.0.0.1"
DEFAULT_PORT = 8765
MAX_BODY_BYTES = 50 * 1024  # 50 KB
STATIC_DIR = (Path(__file__).resolve().parent / "static").resolve()
_STATIC_IMAGE_TYPES: dict[str, str] = {
    ".jpeg": "image/jpeg",
    ".jpg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
}

_DL_RE = re.compile(r"\bDL-\d{2}\b", re.I)

_ESTIMATE_NOTICE_EN = (
    "This is an analytical estimate—not a real measurement or datasheet verification."
)
_ESTIMATE_NOTICE_AR = (
    "هذا تقدير تحليلي وليس قياساً حقيقياً أو توثيقاً من ورقة بيانات."
)


def _esc(value: Any) -> str:
    return html.escape(str(value), quote=False)


def _esc_obj(obj: Any) -> Any:
    if isinstance(obj, str):
        return _esc(obj)
    if isinstance(obj, list):
        return [_esc_obj(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _esc_obj(v) for k, v in obj.items()}
    return obj


def _estimate_notice(language: str) -> str:
    return _ESTIMATE_NOTICE_AR if language == "ar" else _ESTIMATE_NOTICE_EN


class ChatbotWebContext:
    """Shared read-only state for the local web API server."""

    def __init__(
        self,
        project_root: str | Path,
        *,
        env: Mapping[str, str] | None = None,
        defaults_path: str | Path | None = None,
        gemini_provider_factory: Any = None,
        conversation_http_opener: Any = None,
    ) -> None:
        self.project_root = Path(project_root).resolve(strict=True)
        self.env: Mapping[str, str] = env if env is not None else os.environ
        self.defaults_path = (
            Path(defaults_path)
            if defaults_path is not None
            else self.project_root / "project_manifests" / "simple_mode_defaults.json"
        )
        self.kb = KnowledgeBase(self.project_root)
        self._gemini_factory = gemini_provider_factory
        self.conversation_agent = ConversationAgent(
            ConversationToolbox(self.kb, self.defaults_path),
            env=self.env,
            http_opener=conversation_http_opener,
        )

    def gemini_available(self) -> bool:
        return bool(
            str(self.env.get("GEMINI_API_KEY", "")).strip()
            and str(self.env.get("GEMINI_MODEL", "")).strip()
        )

    def make_orchestrator(self, provider_name: str) -> ChatbotOrchestrator:
        if provider_name == "mock":
            return ChatbotOrchestrator(self.kb, MockProvider())
        if provider_name == "gemini":
            provider: LLMProvider
            if self._gemini_factory is not None:
                provider = self._gemini_factory(self.env)
            else:
                provider = GeminiProvider(env=self.env)
            return ChatbotOrchestrator(self.kb, provider)
        raise EngineeringInputError("provider must be 'mock' or 'gemini'.")


class ChatbotAPIHTTPServer(ThreadingHTTPServer):
    """ThreadingHTTPServer pinned to 127.0.0.1 with attached ChatbotWebContext."""

    allow_reuse_address = True

    def __init__(
        self,
        server_address: tuple[str, int],
        handler_cls: type[BaseHTTPRequestHandler],
        context: ChatbotWebContext,
        *,
        allow_non_loopback: bool = False,
    ) -> None:
        host, port = server_address
        if host != LOOPBACK_HOST and not allow_non_loopback:
            raise ValueError(f"Refusing to bind non-loopback host {host!r}; only {LOOPBACK_HOST!r} is allowed.")
        self.context = context
        super().__init__((host, port), handler_cls)


class ChatbotRequestHandler(BaseHTTPRequestHandler):
    server: ChatbotAPIHTTPServer

    def log_message(self, format: str, *args: Any) -> None:
        # Suppress default stderr request logging (never log headers/keys/bodies)
        return

    def _send_json(self, status_code: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> tuple[dict[str, Any] | None, tuple[int, dict[str, Any]] | None]:
        raw_len = self.headers.get("Content-Length")
        if raw_len is None:
            return None, (
                HTTPStatus.LENGTH_REQUIRED,
                {"status": "error", "error": "Missing Content-Length header."},
            )
        try:
            content_len = int(raw_len)
        except ValueError:
            return None, (
                HTTPStatus.BAD_REQUEST,
                {"status": "error", "error": "Invalid Content-Length header."},
            )
        if content_len < 0:
            return None, (
                HTTPStatus.BAD_REQUEST,
                {"status": "error", "error": "Invalid Content-Length header."},
            )
        if content_len > MAX_BODY_BYTES:
            return None, (
                HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                {
                    "status": "error",
                    "error": f"Request body exceeds maximum allowed size of {MAX_BODY_BYTES} bytes (50 KB).",
                },
            )
        raw_bytes = self.rfile.read(content_len)
        if len(raw_bytes) > MAX_BODY_BYTES:
            return None, (
                HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                {
                    "status": "error",
                    "error": f"Request body exceeds maximum allowed size of {MAX_BODY_BYTES} bytes (50 KB).",
                },
            )
        try:
            parsed = json.loads(raw_bytes.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None, (
                HTTPStatus.BAD_REQUEST,
                {"status": "error", "error": "Request body must be valid UTF-8 JSON."},
            )
        if not isinstance(parsed, dict):
            return None, (
                HTTPStatus.BAD_REQUEST,
                {"status": "error", "error": "JSON payload must be an object."},
            )
        return parsed, None

    def do_GET(self) -> None:
        req_path = urllib.parse.urlsplit(self.path).path

        if req_path in {"/", "/index.html"}:
            index_path = Path(__file__).resolve().parent / "static" / "index.html"
            if not index_path.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"status": "error", "error": "UI file not found."})
                return
            html_bytes = index_path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_bytes)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
            )
            self.end_headers()
            self.wfile.write(html_bytes)
            return

        if req_path == "/favicon.ico":
            fav_path = (STATIC_DIR / "favicon.png").resolve()
            if fav_path.parent == STATIC_DIR and fav_path.is_file():
                img_bytes = fav_path.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(img_bytes)))
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Cache-Control", "public, max-age=3600")
                self.end_headers()
                self.wfile.write(img_bytes)
                return

        if req_path.startswith("/static/"):
            raw_rel = req_path[len("/static/") :]
            decoded = urllib.parse.unquote(raw_rel)
            if (
                not decoded
                or "/" in decoded
                or "\\" in decoded
                or ".." in decoded
                or "\x00" in decoded
                or "/" in raw_rel
                or "\\" in raw_rel
                or ".." in raw_rel
            ):
                self._send_json(HTTPStatus.FORBIDDEN, {"status": "error", "error": "Invalid static path."})
                return
            candidate = (STATIC_DIR / decoded).resolve()
            if candidate.parent != STATIC_DIR or not candidate.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"status": "error", "error": "Static file not found."})
                return
            mime = _STATIC_IMAGE_TYPES.get(candidate.suffix.lower())
            if mime is None:
                self._send_json(HTTPStatus.FORBIDDEN, {"status": "error", "error": "Unsupported static file type."})
                return
            img_bytes = candidate.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(img_bytes)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "public, max-age=3600")
            self.end_headers()
            self.wfile.write(img_bytes)
            return

        if self.path == "/api/config":
            ctx = self.server.context
            self._send_json(
                HTTPStatus.OK,
                {
                    "status": "ok",
                    "bind_host": LOOPBACK_HOST,
                    "mode_default": "prototype",
                    "modes": ["prototype", "expert", "simple"],
                    "providers": {
                        "mock": True,
                        "gemini": ctx.gemini_available(),
                    },
                    "max_body_bytes": MAX_BODY_BYTES,
                },
            )
            return

        self._send_json(
            HTTPStatus.NOT_FOUND,
            {"status": "error", "error": "Endpoint not found."},
        )

    def do_POST(self) -> None:
        if self.path not in {"/api/ask", "/api/expert", "/api/simple", "/api/chat"}:
            self._send_json(
                HTTPStatus.NOT_FOUND,
                {"status": "error", "error": "Endpoint not found."},
            )
            return

        body, err = self._read_json_body()
        if err is not None:
            self._send_json(err[0], err[1])
            return
        assert body is not None

        if self.path == "/api/ask":
            self._handle_ask(body)
        elif self.path == "/api/expert":
            self._handle_expert(body)
        elif self.path == "/api/simple":
            self._handle_simple(body)
        elif self.path == "/api/chat":
            self._handle_chat(body)

    def _handle_chat(self, body: dict[str, Any]) -> None:
        message = body.get("message")
        if not isinstance(message, str) or not message.strip():
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"status": "error", "error": "Field 'message' must be a non-empty string."},
            )
            return

        raw_sid = body.get("session_id")
        session_id = raw_sid if isinstance(raw_sid, str) and raw_sid.strip() else None

        ctx = self.server.context
        res = ctx.conversation_agent.chat(message, session_id=session_id)
        self._send_json(
            HTTPStatus.OK,
            {
                "status": res.status,
                "reply": _esc(res.reply),
                "badges": [_esc(b) for b in res.badges],
                "details": _esc_obj(res.details),
                "estimate_notice": _esc(res.estimate_notice),
                "session_id": _esc(res.session_id),
                "language": res.language,
                "tool_calls_made": [_esc(t) for t in res.tool_calls_made],
                "post_check_replaced": res.post_check_replaced,
            },
        )

    def _handle_ask(self, body: dict[str, Any]) -> None:
        question = body.get("question")
        if not isinstance(question, str) or not question.strip():
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"status": "error", "error": "Field 'question' must be a non-empty string."},
            )
            return

        provider_name = str(body.get("provider", "mock")).strip().lower()
        ctx = self.server.context
        try:
            orch = ctx.make_orchestrator(provider_name)
        except (EngineeringInputError, GeminiConfigError) as exc:
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"status": "error", "error": _esc(exc)},
            )
            return

        turn = orch.ask(question)
        badges_set: list[str] = []
        details_list: list[dict[str, Any]] = []
        dl_ids: set[str] = set(_DL_RE.findall(turn.answer))

        for item in turn.cited_items:
            if item.evidence_class and item.evidence_class not in badges_set:
                badges_set.append(item.evidence_class)
            if _DL_RE.fullmatch(item.item_id):
                dl_ids.add(item.item_id.upper())
            details_list.append(
                {
                    "source_file": _esc(item.source_file),
                    "pdf_page": item.pdf_page,
                    "printed_page": _esc(item.printed_page),
                    "sha256": _esc(item.sha256),
                    "review_status": _esc(item.review_status),
                    "boundary": _esc(item.boundary),
                    "evidence_class": _esc(item.evidence_class),
                }
            )

        if turn.tool_result and turn.tool_result.get("evidence_class"):
            tc = str(turn.tool_result["evidence_class"])
            if tc not in badges_set:
                badges_set.append(tc)
        if not badges_set:
            badges_set.append("unknown")

        self._send_json(
            HTTPStatus.OK,
            {
                "status": "ok",
                "mode": "prototype",
                "language": turn.language,
                "provider": turn.provider_name,
                "fallback_used": turn.fallback_used,
                "short_answer": _esc(turn.answer),
                "badges": [_esc(b) for b in badges_set],
                "details": {
                    "sources": details_list,
                    "open_dl_ids": sorted(dl_ids),
                    "boundary": _esc(
                        turn.tool_result["boundary"]
                        if turn.tool_result and "boundary" in turn.tool_result
                        else (turn.cited_items[0].boundary if turn.cited_items else "not stated")
                    ),
                },
                "estimate_notice": _esc(_estimate_notice(turn.language)),
            },
        )

    def _handle_expert(self, body: dict[str, Any]) -> None:
        lang = "ar" if str(body.get("language", "en")).strip().lower() == "ar" else "en"
        provider_name = str(body.get("provider", "mock")).strip().lower()
        ctx = self.server.context

        try:
            expert_inputs = expert_inputs_from_mapping(body)
            orch = ctx.make_orchestrator(provider_name)
        except (EngineeringInputError, GeminiConfigError, ValueError, TypeError) as exc:
            prefix = "خطأ في مدخلات وضع الخبير" if lang == "ar" else "Expert input validation error"
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {
                    "status": "error",
                    "mode": "expert",
                    "language": lang,
                    "error": _esc(f"{prefix}: {exc}"),
                    "estimate_notice": _esc(_estimate_notice(lang)),
                },
            )
            return

        turn = orch.run_expert(expert_inputs, language=lang)
        self._send_json(
            HTTPStatus.OK,
            {
                "status": "ok",
                "mode": "expert",
                "language": lang,
                "provider": turn.provider_name,
                "fallback_used": turn.fallback_used,
                "short_answer": _esc(turn.answer),
                "badges": [_esc(EXPERT_EVIDENCE_CLASS)],
                "details": {
                    "sources": [
                        {
                            "source_file": "engineering/case_study/g180_t3_report_model.py",
                            "pdf_page": None,
                            "printed_page": "Eqs. 86-95",
                            "sha256": "deterministic-code",
                            "review_status": "user_supplied_inputs",
                            "boundary": _esc(EXPERT_BOUNDARY),
                            "evidence_class": _esc(EXPERT_EVIDENCE_CLASS),
                        }
                    ],
                    "open_dl_ids": ["DL-01", "DL-02", "DL-03", "DL-04", "DL-05"],
                    "boundary": _esc(EXPERT_BOUNDARY),
                    "result": _esc_obj(turn.tool_result),
                },
                "estimate_notice": _esc(_estimate_notice(lang)),
            },
        )

    def _handle_simple(self, body: dict[str, Any]) -> None:
        lang = "ar" if str(body.get("language", "en")).strip().lower() == "ar" else "en"
        allow_pending = bool(body.get("allow_pending", False))
        ctx = self.server.context

        session = SimpleSession()
        if isinstance(body.get("currency"), str) and body["currency"].strip():
            session.currency = body["currency"].strip()

        try:
            for slot_name in SLOT_ORDER:
                if slot_name in body:
                    session.set_slot(slot_name, body[slot_name])
        except EngineeringInputError as exc:
            prefix = "خطأ في المدخلات" if lang == "ar" else "Input validation error"
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {
                    "status": "error",
                    "mode": "simple",
                    "language": lang,
                    "error": _esc(f"{prefix}: {exc}"),
                    "estimate_notice": _esc(CAVEAT_AR if lang == "ar" else CAVEAT_EN),
                },
            )
            return

        if not session.is_ready():
            nxt = session.next_question(language=lang)
            assert nxt is not None
            self._send_json(
                HTTPStatus.OK,
                {
                    "status": "needs_input",
                    "mode": "simple",
                    "language": lang,
                    "next_slot": nxt[0],
                    "short_answer": _esc(nxt[1]),
                    "badges": ["approximate value"],
                    "details": {"sources": [], "open_dl_ids": [], "boundary": "not stated"},
                    "estimate_notice": _esc(CAVEAT_AR if lang == "ar" else CAVEAT_EN),
                },
            )
            return

        defaults = load_defaults_table(ctx.defaults_path)
        res = compute_simple_analysis(session, defaults, allow_pending=allow_pending)
        report_text = format_simple_report(res, language=lang)

        if res.status == "defaults_missing":
            self._send_json(
                HTTPStatus.OK,
                {
                    "status": "defaults_missing",
                    "mode": "simple",
                    "language": lang,
                    "missing_default_ids": list(res.missing_default_ids),
                    "short_answer": _esc(report_text),
                    "badges": ["defaults_missing"],
                    "details": {
                        "sources": [],
                        "open_dl_ids": [],
                        "boundary": "not computed (defaults missing)",
                    },
                    "estimate_notice": _esc(CAVEAT_AR if lang == "ar" else CAVEAT_EN),
                },
            )
            return

        self._send_json(
            HTTPStatus.OK,
            {
                "status": "ok",
                "mode": "simple",
                "language": lang,
                "short_answer": _esc(report_text),
                "badges": ["approximate value"],
                "details": {
                    "sources": [
                        {
                            "parameter": _esc(e.parameter),
                            "value": _esc(e.value_display),
                            "source_file": _esc(e.source),
                            "pdf_page": None,
                            "printed_page": "defaults-table",
                            "sha256": "defaults-table",
                            "review_status": _esc(e.status_label),
                            "boundary": "approximate estimate (not whole-building metered)",
                        }
                        for e in res.how_calculated
                    ],
                    "open_dl_ids": [],
                    "boundary": "approximate estimate (not whole-building metered)",
                    "ranges": {
                        "annual_gross_kwh": list(res.annual_gross_kwh_range or ()),
                        "annual_usable_kwh": list(res.annual_usable_kwh_range or ()),
                        "annual_money_saved": list(res.annual_money_saved_range or ()),
                        "payback_years": list(res.payback_years_range) if res.payback_years_range else None,
                        "currency": _esc(res.currency),
                    },
                },
                "estimate_notice": _esc(CAVEAT_AR if lang == "ar" else CAVEAT_EN),
            },
        )


def resolve_bind_host_and_port(
    env: Mapping[str, str] | None = None,
    *,
    cli_port: int | None = None,
    cli_host: str | None = None,
) -> tuple[str, int, bool]:
    """Resolve (host, port, allow_non_loopback) for local or cloud (Render) environments.

    - PORT env var sets the port (default 8765 if unset).
    - HOST env var sets the bind address; if unset, defaults to '0.0.0.0' when PORT is
      present in env (cloud environment), otherwise '127.0.0.1' (local development).
    """
    source_env = os.environ if env is None else env
    raw_port = str(source_env.get("PORT", "")).strip()
    raw_host = str(source_env.get("HOST", "")).strip()
    has_env_port = bool(raw_port)

    if cli_port is not None:
        port = int(cli_port)
    elif has_env_port:
        try:
            port = int(raw_port)
        except ValueError:
            raise ValueError(f"Invalid PORT environment variable: {raw_port!r}") from None
    else:
        port = DEFAULT_PORT

    if cli_host is not None and str(cli_host).strip():
        host = str(cli_host).strip()
    elif raw_host:
        host = raw_host
    elif has_env_port:
        host = "0.0.0.0"
    else:
        host = LOOPBACK_HOST

    allow_non_loopback = bool(has_env_port or raw_host or (cli_host and str(cli_host).strip()))
    return host, port, allow_non_loopback


def create_server(
    *,
    project_root: str | Path | None = None,
    host: str = LOOPBACK_HOST,
    port: int = DEFAULT_PORT,
    env: Mapping[str, str] | None = None,
    defaults_path: str | Path | None = None,
    gemini_provider_factory: Any = None,
    conversation_http_opener: Any = None,
    allow_non_loopback: bool = False,
) -> ChatbotAPIHTTPServer:
    root = Path(project_root) if project_root is not None else Path(__file__).resolve().parents[3]
    ctx = ChatbotWebContext(
        root,
        env=env,
        defaults_path=defaults_path,
        gemini_provider_factory=gemini_provider_factory,
        conversation_http_opener=conversation_http_opener,
    )
    return ChatbotAPIHTTPServer(
        (host, int(port)),
        ChatbotRequestHandler,
        ctx,
        allow_non_loopback=allow_non_loopback,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m engineering.chatbot.web",
        description="Run the Braking Bad AI web server (127.0.0.1 locally, or 0.0.0.0:$PORT in cloud).",
    )
    parser.add_argument("--host", type=str, default=None, help="Bind host (defaults to HOST env, 0.0.0.0 if PORT is set, else 127.0.0.1).")
    parser.add_argument("--port", type=int, default=None, help=f"Bind port (defaults to PORT env or {DEFAULT_PORT}).")
    parser.add_argument(
        "--project-root",
        type=Path,
        default=Path(__file__).resolve().parents[3],
        help="Repository root containing project_manifests/.",
    )
    args = parser.parse_args(argv)

    host, port, allow_non_loopback = resolve_bind_host_and_port(
        os.environ,
        cli_port=args.port,
        cli_host=args.host,
    )
    srv = create_server(
        project_root=args.project_root,
        host=host,
        port=port,
        allow_non_loopback=allow_non_loopback,
    )
    print(f"Braking Bad AI server listening on http://{host}:{srv.server_address[1]} (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0
