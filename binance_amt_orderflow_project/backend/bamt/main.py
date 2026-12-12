"""Entry point: ``python -m bamt.main`` (binds 127.0.0.1 by default)."""

from __future__ import annotations

import uvicorn

from .api.app import create_app
from .config import load_settings


def main() -> None:
    settings = load_settings()
    if settings.host not in ("127.0.0.1", "localhost", "::1"):
        print("WARNING: the API is bound to a non-local address. Put it behind TLS and authentication.")
    uvicorn.run(create_app(settings), host=settings.host, port=settings.port, log_level="warning")


if __name__ == "__main__":
    main()
