"""Hugging Face Spaces entrypoint for Braking Bad AI (serves on 0.0.0.0:7860)."""

from __future__ import annotations

import os
import sys

os.environ.setdefault("PORT", os.environ.get("GRADIO_SERVER_PORT", "7860"))
os.environ.setdefault("HOST", "0.0.0.0")

try:
    import spaces  # type: ignore

    @spaces.GPU
    def _hf_zerogpu_keepalive():
        return None
except ImportError:
    pass

from engineering.chatbot.web.server import main


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
