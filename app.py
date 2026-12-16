"""Hugging Face Spaces & local entrypoint for Braking Bad AI.

- On Hugging Face Spaces (when `gradio` is installed): starts the Braking Bad AI
  web server on 127.0.0.1:8765 in a daemon thread, launches a `gradio.Blocks`
  app with a `@spaces.GPU` hook on 0.0.0.0:7860 so ZeroGPU startup checks pass,
  and proxies all non-Gradio HTTP traffic (`/`, `/api/...`, `/static/...`) to
  the internal backend.
- Locally (when `gradio` is not installed): runs `engineering.chatbot.web`
  directly on 127.0.0.1:8765.
"""

from __future__ import annotations

import asyncio
import os
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
from typing import Any

DEFAULT_CLOUD_PORT = 7860
DEFAULT_CLOUD_HOST = "0.0.0.0"
INTERNAL_BACKEND_HOST = "127.0.0.1"
INTERNAL_BACKEND_PORT = 8765

_GRADIO_INTERNAL_PREFIXES: tuple[str, ...] = (
    "/gradio_api",
    "/queue",
    "/config",
    "/info",
    "/heartbeat",
    "/theme.css",
    "/file=",
    "/gradio",
)

_SAFE_REQUEST_HEADERS: frozenset[str] = frozenset(
    {"content-type", "accept", "accept-language"}
)
_SAFE_RESPONSE_HEADERS: tuple[str, ...] = (
    "X-Content-Type-Options",
    "Content-Security-Policy",
    "Cache-Control",
)


def _is_gradio_internal_path(path: str) -> bool:
    return any(path.startswith(prefix) for prefix in _GRADIO_INTERNAL_PREFIXES)


def _wait_for_tcp(host: str, port: int, timeout_s: float = 5.0) -> None:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.5):
                return
        except OSError:
            time.sleep(0.05)
    raise RuntimeError(f"Internal backend {host}:{port} did not start within {timeout_s}s.")


def _start_internal_backend() -> Any:
    from engineering.chatbot.web.server import create_server

    srv = create_server(
        host=INTERNAL_BACKEND_HOST,
        port=INTERNAL_BACKEND_PORT,
        allow_non_loopback=False,
    )
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    _wait_for_tcp(INTERNAL_BACKEND_HOST, INTERNAL_BACKEND_PORT)
    return srv


def _proxy_to_backend(
    method: str,
    path_and_query: str,
    headers: dict[str, str],
    body: bytes,
) -> tuple[int, str, bytes, dict[str, str]]:
    url = f"http://{INTERNAL_BACKEND_HOST}:{INTERNAL_BACKEND_PORT}{path_and_query}"
    req_headers = {k: v for k, v in headers.items() if k.lower() in _SAFE_REQUEST_HEADERS}
    data = body if body and method.upper() in {"POST", "PUT", "PATCH"} else None
    req = urllib.request.Request(url=url, data=data, headers=req_headers, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=60.0) as resp:
            resp_body = resp.read()
            ctype = resp.headers.get("Content-Type", "application/octet-stream")
            extra = {h: resp.headers[h] for h in _SAFE_RESPONSE_HEADERS if h in resp.headers}
            return resp.status, ctype, resp_body, extra
    except urllib.error.HTTPError as exc:
        err_body = exc.read()
        ctype = exc.headers.get("Content-Type", "application/json; charset=utf-8") if exc.headers else "application/json; charset=utf-8"
        extra = {h: exc.headers[h] for h in _SAFE_RESPONSE_HEADERS if exc.headers and h in exc.headers}
        return exc.code, ctype, err_body, extra


def _run_with_gradio() -> int:
    import gradio as gr  # type: ignore
    from starlette.requests import Request  # type: ignore
    from starlette.responses import Response  # type: ignore
    from starlette.routing import BaseRoute, Match  # type: ignore

    try:
        import spaces  # type: ignore

        gpu_decorator = spaces.GPU
    except ImportError:
        gpu_decorator = lambda fn: fn  # noqa: E731

    srv = _start_internal_backend()

    with gr.Blocks(title="Braking Bad AI") as demo:
        keepalive_btn = gr.Button("Keepalive", visible=False)

        @gpu_decorator
        def _gpu_keepalive():
            return None

        keepalive_btn.click(_gpu_keepalive, inputs=[], outputs=[])

    async def _forward_to_backend(request: Request) -> Response:
        path_and_query = request.url.path
        if request.url.query:
            path_and_query = f"{path_and_query}?{request.url.query}"
        body = await request.body()
        status, ctype, resp_body, extra_headers = await asyncio.to_thread(
            _proxy_to_backend,
            request.method,
            path_and_query,
            dict(request.headers),
            body,
        )
        return Response(
            content=resp_body,
            status_code=status,
            media_type=ctype.split(";")[0].strip(),
            headers=extra_headers,
        )

    class _BackendProxyRoute(BaseRoute):
        def matches(self, scope: dict[str, Any]) -> tuple[Any, dict[str, Any]]:
            if scope.get("type") != "http":
                return Match.NONE, {}
            path = scope.get("path", "/")
            if _is_gradio_internal_path(path):
                return Match.NONE, {}
            return Match.FULL, {}

        async def handle(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
            request = Request(scope, receive)
            response = await _forward_to_backend(request)
            await response(scope, receive, send)

    cloud_port = int(
        os.environ.get("PORT", os.environ.get("GRADIO_SERVER_PORT", str(DEFAULT_CLOUD_PORT)))
    )
    launch_kwargs: dict[str, Any] = {
        "server_name": DEFAULT_CLOUD_HOST,
        "server_port": cloud_port,
        "prevent_thread_lock": True,
        "ssr_mode": False,
    }
    try:
        demo.launch(**launch_kwargs)
    except TypeError:
        launch_kwargs.pop("ssr_mode", None)
        demo.launch(**launch_kwargs)

    demo.app.router.routes.insert(0, _BackendProxyRoute())

    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        srv.shutdown()
        srv.server_close()
    return 0


def _run_local_direct(argv: list[str]) -> int:
    os.environ.setdefault("HOST", INTERNAL_BACKEND_HOST)
    os.environ.setdefault("PORT", str(INTERNAL_BACKEND_PORT))
    from engineering.chatbot.web.server import main as web_main

    return web_main(argv)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    try:
        import gradio  # noqa: F401  # type: ignore
    except ImportError:
        return _run_local_direct(args)
    return _run_with_gradio()


if __name__ == "__main__":
    raise SystemExit(main())
