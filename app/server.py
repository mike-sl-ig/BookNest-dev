"""BookNest HTTP 服务：静态资源 + JSON REST API。

作者：王家浩　学号：2024214372
"""
from __future__ import annotations

import json
import logging
import mimetypes
import re
import traceback
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlsplit

from . import __version__
from .domain import to_iso
from .service import LibraryService, ServiceError

LOGGER = logging.getLogger("booknest.http")
COOKIE_NAME = "booknest_session"
MAX_BODY_BYTES = 64 * 1024


class BookNestServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address: tuple[str, int], service: LibraryService, static_dir: Path):
        self.service = service
        self.static_dir = static_dir.resolve()
        super().__init__(address, BookNestHandler)


class BookNestHandler(BaseHTTPRequestHandler):
    server: BookNestServer
    server_version = "BookNest/" + __version__

    # ------------------------------------------------------------ HTTP 基础
    def log_message(self, fmt: str, *args: Any) -> None:
        LOGGER.info("%s - " + fmt, self.address_string(), *args)

    def _send_bytes(
        self,
        status: int,
        data: bytes,
        content_type: str,
        headers: dict[str, str] | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("X-Frame-Options", "DENY")
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _send_json(
        self, status: int, payload: Any, headers: dict[str, str] | None = None
    ) -> None:
        data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        all_headers = {"Cache-Control": "no-store"}
        all_headers.update(headers or {})
        self._send_bytes(status, data, "application/json; charset=utf-8", all_headers)

    def _cookie_token(self) -> str | None:
        raw = self.headers.get("Cookie")
        if not raw:
            return None
        try:
            jar = SimpleCookie()
            jar.load(raw)
            morsel = jar.get(COOKIE_NAME)
            return morsel.value if morsel else None
        except Exception:
            return None

    def _current_user(self) -> dict[str, Any] | None:
        return self.server.service.user_by_session(self._cookie_token())

    def _read_json(self) -> dict[str, Any]:
        length_header = self.headers.get("Content-Length", "0")
        try:
            length = int(length_header)
        except ValueError:
            raise ServiceError(400, "BAD_REQUEST", "无效的 Content-Length") from None
        if length < 0 or length > MAX_BODY_BYTES:
            raise ServiceError(413, "PAYLOAD_TOO_LARGE", "请求体过大")
        if length == 0:
            return {}
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ServiceError(400, "INVALID_JSON", "请求体不是有效的 JSON") from None
        if not isinstance(payload, dict):
            raise ServiceError(400, "INVALID_JSON", "请求体应为 JSON 对象")
        return payload

    @staticmethod
    def _require_user(user: dict[str, Any] | None) -> dict[str, Any]:
        if not user:
            raise ServiceError(401, "UNAUTHORIZED", "请先登录后再操作")
        return user

    @staticmethod
    def _positive_id(value: str, label: str = "编号") -> int:
        if not re.fullmatch(r"[1-9]\d{0,9}", value):
            raise ServiceError(404, "NOT_FOUND", f"无效的{label}")
        return int(value)

    # ------------------------------------------------------------ 请求入口
    def do_GET(self) -> None:  # noqa: N802
        self._dispatch("GET")

    def do_HEAD(self) -> None:  # noqa: N802
        self._dispatch("GET")

    def do_POST(self) -> None:  # noqa: N802
        self._dispatch("POST")

    def do_PUT(self) -> None:  # noqa: N802
        self._dispatch("PUT")

    def do_DELETE(self) -> None:  # noqa: N802
        self._dispatch("DELETE")

    def do_OPTIONS(self) -> None:  # noqa: N802
        self._send_bytes(204, b"", "text/plain", {"Allow": "GET, HEAD, POST, PUT, DELETE, OPTIONS"})

    def _dispatch(self, method: str) -> None:
        parsed = urlsplit(self.path)
        path = unquote(parsed.path)
        try:
            if path.startswith("/api/"):
                status, payload, headers = self._api(method, path, parse_qs(parsed.query))
                self._send_json(status, payload, headers)
            elif method == "GET":
                self._serve_static(path)
            else:
                raise ServiceError(405, "METHOD_NOT_ALLOWED", "该资源不支持此请求方法")
        except ServiceError as exc:
            self._send_json(exc.status, {"error": {"code": exc.code, "message": exc.message}})
        except (BrokenPipeError, ConnectionResetError):
            return
        except Exception:
            LOGGER.error("Unhandled error on %s %s\n%s", method, path, traceback.format_exc())
            try:
                self._send_json(500, {"error": {"code": "INTERNAL_ERROR", "message": "服务器暂时无法处理请求，请稍后再试"}})
            except (BrokenPipeError, ConnectionResetError):
                return

    # ------------------------------------------------------------ 静态文件
    def _serve_static(self, path: str) -> None:
        if path in ("/", "/index.html"):
            relative = "index.html"
        elif path.startswith("/static/"):
            relative = path[len("/static/"):]
        elif path == "/favicon.ico":
            relative = "favicon.svg"
        else:
            # SPA 使用 hash 路由；未知页面路径返回首页，资源路径则明确 404。
            if "." in path.rsplit("/", 1)[-1]:
                raise ServiceError(404, "NOT_FOUND", "资源不存在")
            relative = "index.html"
        target = (self.server.static_dir / relative).resolve()
        try:
            target.relative_to(self.server.static_dir)
        except ValueError:
            raise ServiceError(404, "NOT_FOUND", "资源不存在") from None
        if not target.is_file():
            raise ServiceError(404, "NOT_FOUND", "资源不存在")
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if content_type.startswith("text/") or content_type in ("application/javascript", "image/svg+xml"):
            content_type += "; charset=utf-8"
        if target.suffix == ".js":
            content_type = "text/javascript; charset=utf-8"
        self._send_bytes(200, target.read_bytes(), content_type, {"Cache-Control": "no-cache"})

    # ------------------------------------------------------------ REST 路由
    def _api(
        self, method: str, path: str, query: dict[str, list[str]]
    ) -> tuple[int, Any, dict[str, str]]:
        service = self.server.service
        user = self._current_user()
        headers: dict[str, str] = {}
        body = self._read_json() if method in ("POST", "PUT", "DELETE") else {}

        if method == "GET":
            if path == "/api/health":
                return 200, {
                    "status": "ok",
                    "service": "BookNest",
                    "version": __version__,
                    "time": to_iso(service.now()),
                    "database": "persistent",
                }, headers
            if path == "/api/auth/me":
                return 200, {"user": user}, headers
            if path == "/api/overview":
                return 200, {"overview": service.overview(), "policy": service.policy()}, headers
            if path == "/api/categories":
                return 200, {"categories": service.list_categories()}, headers
            if path == "/api/books":
                category_raw = (query.get("category") or [""])[0]
                if category_raw and not category_raw.isdigit():
                    raise ServiceError(422, "INVALID_CATEGORY", "分类参数不正确")
                include_archived = (
                    (query.get("include_archived") or [""])[0] in ("1", "true")
                    and bool(user and user.get("role") == "admin")
                )
                books = service.list_books(
                    user["id"] if user else None,
                    q=(query.get("q") or [""])[0],
                    category_id=int(category_raw) if category_raw else None,
                    availability=(query.get("availability") or [""])[0],
                    include_archived=include_archived,
                    sort=(query.get("sort") or ["curated"])[0],
                )
                return 200, {"books": books, "count": len(books)}, headers
            match = re.fullmatch(r"/api/books/(\d+)", path)
            if match:
                return 200, {"book": service.get_book(int(match.group(1)), user["id"] if user else None)}, headers
            if path == "/api/loans/my":
                me = self._require_user(user)
                return 200, {"loans": service.list_my_loans(me["id"])}, headers
            if path == "/api/favorites":
                me = self._require_user(user)
                return 200, {"books": service.list_favorites(me["id"])}, headers
            if path == "/api/admin/loans":
                self._require_user(user)
                return 200, {"loans": service.list_all_loans(user)}, headers
            if path == "/api/admin/stats":
                self._require_user(user)
                return 200, {"stats": service.stats(user)}, headers
            raise ServiceError(404, "NOT_FOUND", "接口不存在")

        if method == "POST":
            if path == "/api/auth/register":
                created = service.register(body)
                token = service.create_session(created["id"])
                headers["Set-Cookie"] = self._session_cookie(token)
                return 201, {"user": created, "registered": True}, headers
            if path == "/api/auth/login":
                found = service.login(body.get("student_id", ""), body.get("password", ""))
                if not found:
                    raise ServiceError(401, "INVALID_CREDENTIALS", "学号或密码不正确")
                headers["Set-Cookie"] = self._session_cookie(service.create_session(found["id"]))
                return 200, {"user": found}, headers
            if path == "/api/auth/logout":
                service.logout(self._cookie_token())
                headers["Set-Cookie"] = f"{COOKIE_NAME}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"
                return 200, {"ok": True}, headers
            if path == "/api/loans":
                me = self._require_user(user)
                book_id = self._json_int(body.get("book_id"), "图书编号")
                return 201, {"loan": service.borrow_book(me["id"], book_id)}, headers
            match = re.fullmatch(r"/api/loans/(\d+)/(renew|return)", path)
            if match:
                me = self._require_user(user)
                loan_id = int(match.group(1))
                if match.group(2) == "renew":
                    return 200, {"loan": service.renew_loan(loan_id, me["id"])}, headers
                return 200, {"loan": service.return_loan(loan_id, me)}, headers
            if path == "/api/books":
                me = self._require_user(user)
                return 201, {"book": service.add_book(body, me)}, headers
            match = re.fullmatch(r"/api/books/(\d+)/restore", path)
            if match:
                me = self._require_user(user)
                return 200, {"book": service.restore_book(int(match.group(1)), me)}, headers
            match = re.fullmatch(r"/api/favorites/(\d+)", path)
            if match:
                me = self._require_user(user)
                return 200, service.add_favorite(me["id"], int(match.group(1))), headers
            raise ServiceError(404, "NOT_FOUND", "接口不存在")

        if method == "PUT":
            match = re.fullmatch(r"/api/books/(\d+)", path)
            if match:
                me = self._require_user(user)
                return 200, {"book": service.update_book(int(match.group(1)), body, me)}, headers
            raise ServiceError(404, "NOT_FOUND", "接口不存在")

        if method == "DELETE":
            match = re.fullmatch(r"/api/books/(\d+)", path)
            if match:
                me = self._require_user(user)
                return 200, {"book": service.archive_book(int(match.group(1)), me)}, headers
            match = re.fullmatch(r"/api/favorites/(\d+)", path)
            if match:
                me = self._require_user(user)
                return 200, service.remove_favorite(me["id"], int(match.group(1))), headers
            raise ServiceError(404, "NOT_FOUND", "接口不存在")

        raise ServiceError(405, "METHOD_NOT_ALLOWED", "该接口不支持此请求方法")

    @staticmethod
    def _json_int(value: Any, label: str) -> int:
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ServiceError(422, "INVALID_FIELD", f"{label}应为正整数")
        return value

    @staticmethod
    def _session_cookie(token: str) -> str:
        return f"{COOKIE_NAME}={token}; Path=/; HttpOnly; SameSite=Lax; Max-Age=604800"

    def handle_one_request(self) -> None:
        try:
            super().handle_one_request()
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True


def create_server(
    host: str, port: int, db_path: str | Path, static_dir: str | Path
) -> BookNestServer:
    """构造服务器但不阻塞，便于测试与生产入口复用。"""
    service = LibraryService(db_path)
    return BookNestServer((host, port), service, Path(static_dir))
