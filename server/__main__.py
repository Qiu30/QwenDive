"""Start a loopback gateway on the same address as the Windows client."""
import os
from pathlib import Path
from urllib.parse import urlsplit

import uvicorn
from dotenv import load_dotenv


if __name__ == "__main__":
    load_dotenv(Path(__file__).resolve().parents[1] / ".env", encoding="utf-8-sig")
    endpoint = urlsplit(os.environ.get("QWENDIVE_SERVER", ""))
    if endpoint.scheme != "ws" or endpoint.hostname not in ("127.0.0.1", "::1") or not endpoint.port:
        raise SystemExit("Set QWENDIVE_SERVER=ws://127.0.0.1:18151/ws/skydive-native in .env for local use.")

    # Uvicorn's info-level WebSocket logs include the session token in the URL.
    uvicorn.run(
        "server.gateway:app",
        host=endpoint.hostname,
        port=endpoint.port,
        log_level="warning",
        ws_per_message_deflate=False,
    )
