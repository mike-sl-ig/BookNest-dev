"""BookNest 启动入口。作者：王家浩　学号：2024214372。"""
from __future__ import annotations

import argparse
import logging
import os
from pathlib import Path

from app.server import create_server

ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description="BookNest 图书借阅管理系统")
    parser.add_argument("--host", default=os.environ.get("HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8765")))
    parser.add_argument(
        "--db", default=os.environ.get("BOOKNEST_DB", str(ROOT / "data" / "booknest.db"))
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    server = create_server(args.host, args.port, args.db, ROOT / "static")
    print(f"BookNest listening on http://{args.host}:{args.port}", flush=True)
    print(f"SQLite database: {Path(args.db).resolve()}", flush=True)
    try:
        server.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt:
        print("BookNest stopped", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
