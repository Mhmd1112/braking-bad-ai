"""Entrypoint for `python -m engineering.chatbot.web`."""

from engineering.chatbot.web.server import main

if __name__ == "__main__":
    raise SystemExit(main())
