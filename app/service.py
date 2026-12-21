"""BookNest 应用服务：认证、馆藏、借阅、收藏与统计。

作者：王家浩　学号：2024214372
"""
from __future__ import annotations

import math
import re
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Callable, Iterator

from .database import connect, init_db
from .domain import (
    LOAN_PERIOD_DAYS,
    MAX_ACTIVE_LOANS,
    MAX_RENEWALS,
    RENEW_PERIOD_DAYS,
    STATE_LABELS,
    PolicyError,
    compute_due_date,
    from_iso,
    loan_state,
    renew_due_date,
    renewal_decision,
    to_iso,
    utcnow,
)
from .security import hash_password, new_session_token, session_digest, verify_password
from .seed import seed_database

COVER_TONES = {
    "jade",
    "amber",
    "plum",
    "coral",
    "sand",
    "moss",
    "clay",
    "indigo",
    "slate",
    "rust",
    "sky",
    "lavender",
    "rose",
    "umber",
    "dusk",
    "navy",
}


class ServiceError(Exception):
    """携带 HTTP 状态、错误码与中文提示的业务异常。"""

    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


class LibraryService:
    """面向 HTTP 层的应用服务；所有写操作在一个进程锁和 SQLite 事务中执行。"""

    def __init__(
        self, db_path: str | Path, now_fn: Callable[[], datetime] = utcnow
    ):
        self.db_path = Path(db_path)
        self.now_fn = now_fn
        self._lock = threading.RLock()
        init_db(self.db_path)
        with self._db() as conn:
            seed_database(conn)

    def now(self) -> datetime:
        value = self.now_fn()
        if value.tzinfo is None:
            raise ValueError("now_fn 必须返回带时区的时间")
        return value

    @contextmanager
    def _db(self) -> Iterator[sqlite3.Connection]:
        conn = connect(self.db_path)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # ------------------------------------------------------------------ 认证
    @staticmethod
    def _public_user(row: sqlite3.Row | dict[str, Any]) -> dict[str, Any]:
        return {
            "id": row["id"],
            "student_id": row["student_id"],
            "name": row["name"],
            "role": row["role"],
            "created_at": row["created_at"],
        }

    @staticmethod
    def _require_admin(actor: dict[str, Any] | None) -> None:
        if not actor:
            raise ServiceError(401, "UNAUTHORIZED", "请先登录")
        if actor.get("role") != "admin":
            raise ServiceError(403, "FORBIDDEN", "该操作仅管理员可用")

    def register(self, payload: dict[str, Any]) -> dict[str, Any]:
        student_id = str(payload.get("student_id", "")).strip()
        name = " ".join(str(payload.get("name", "")).split())
        password = payload.get("password", "")
        if not re.fullmatch(r"\d{6,20}", student_id):
            raise ServiceError(422, "INVALID_STUDENT_ID", "学号应为 6–20 位数字")
        if not 2 <= len(name) <= 30:
            raise ServiceError(422, "INVALID_NAME", "姓名长度应为 2–30 个字符")
        if not isinstance(password, str) or not 8 <= len(password) <= 64:
            raise ServiceError(422, "INVALID_PASSWORD", "密码长度应为 8–64 位")
        if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
            raise ServiceError(422, "WEAK_PASSWORD", "密码需同时包含字母和数字")
        with self._lock, self._db() as conn:
            if conn.execute(
                "SELECT 1 FROM users WHERE student_id = ?", (student_id,)
            ).fetchone():
                raise ServiceError(409, "STUDENT_ID_EXISTS", "该学号已注册，请直接登录")
            try:
                cur = conn.execute(
                    "INSERT INTO users(student_id, name, password_hash, role, created_at) VALUES (?, ?, ?, 'reader', ?)",
                    (student_id, name, hash_password(password), to_iso(self.now())),
                )
            except sqlite3.IntegrityError as exc:
                raise ServiceError(409, "STUDENT_ID_EXISTS", "该学号已注册，请直接登录") from exc
            row = conn.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
            return self._public_user(row)

    def login(self, student_id: str, password: str) -> dict[str, Any] | None:
        with self._lock, self._db() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE student_id = ?", (str(student_id).strip(),)
            ).fetchone()
        if not row or not isinstance(password, str) or not verify_password(password, row["password_hash"]):
            return None
        return self._public_user(row)

    def create_session(self, user_id: int, ttl_days: int = 7) -> str:
        token = new_session_token()
        now = self.now()
        with self._lock, self._db() as conn:
            conn.execute("DELETE FROM sessions WHERE expires_at <= ?", (to_iso(now),))
            conn.execute(
                "INSERT INTO sessions(token_hash, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
                (
                    session_digest(token),
                    user_id,
                    to_iso(now),
                    to_iso(now + timedelta(days=ttl_days)),
                ),
            )
        return token

    def user_by_session(self, token: str | None) -> dict[str, Any] | None:
        if not token:
            return None
        with self._lock, self._db() as conn:
            row = conn.execute(
                """SELECT u.*, s.expires_at AS session_expires_at
                   FROM sessions s JOIN users u ON u.id = s.user_id
                   WHERE s.token_hash = ?""",
                (session_digest(token),),
            ).fetchone()
            if not row:
                return None
            if from_iso(row["session_expires_at"]) <= self.now():
                conn.execute("DELETE FROM sessions WHERE token_hash = ?", (session_digest(token),))
                return None
            return self._public_user(row)

    def logout(self, token: str | None) -> None:
        if not token:
            return
        with self._lock, self._db() as conn:
            conn.execute("DELETE FROM sessions WHERE token_hash = ?", (session_digest(token),))

    # ------------------------------------------------------------------ 馆藏
    _BOOK_SELECT = """SELECT b.*, c.name AS category_name,
        EXISTS(SELECT 1 FROM favorites f WHERE f.book_id = b.id AND f.user_id = :uid) AS is_favorite,
        EXISTS(SELECT 1 FROM loans l WHERE l.book_id = b.id AND l.user_id = :uid AND l.status = 'active') AS is_borrowed
        FROM books b JOIN categories c ON c.id = b.category_id"""

    @staticmethod
    def _book_payload(row: sqlite3.Row) -> dict[str, Any]:
        item = dict(row)
        item["is_archived"] = bool(item.get("is_archived", 0))
        item["is_favorite"] = bool(item.get("is_favorite", 0))
        item["is_borrowed"] = bool(item.get("is_borrowed", 0))
        return item

    def list_categories(self) -> list[dict[str, Any]]:
        with self._db() as conn:
            rows = conn.execute(
                """SELECT c.id, c.name, c.description,
                          COUNT(b.id) AS title_count,
                          COALESCE(SUM(b.available_copies), 0) AS available_count
                   FROM categories c
                   LEFT JOIN books b ON b.category_id = c.id AND b.is_archived = 0
                   GROUP BY c.id ORDER BY c.id"""
            ).fetchall()
            return [dict(row) for row in rows]

    def overview(self) -> dict[str, Any]:
        now_iso = to_iso(self.now())
        with self._db() as conn:
            row = conn.execute(
                """SELECT
                    (SELECT COUNT(*) FROM books WHERE is_archived = 0) AS title_count,
                    (SELECT COALESCE(SUM(total_copies), 0) FROM books WHERE is_archived = 0) AS total_copies,
                    (SELECT COALESCE(SUM(available_copies), 0) FROM books WHERE is_archived = 0) AS available_copies,
                    (SELECT COUNT(*) FROM loans WHERE status = 'active') AS active_loans,
                    (SELECT COUNT(*) FROM loans WHERE status = 'active' AND due_at < ?) AS overdue_loans,
                    (SELECT COUNT(*) FROM users WHERE role = 'reader') AS reader_count,
                    (SELECT COUNT(*) FROM categories) AS category_count,
                    (SELECT COUNT(*) FROM favorites) AS favorite_count
                """,
                (now_iso,),
            ).fetchone()
            return dict(row)

    @staticmethod
    def policy() -> dict[str, int]:
        """向前端公开的借阅规则，与领域常量保持同一来源。"""
        return {
            "loan_days": LOAN_PERIOD_DAYS,
            "renew_days": RENEW_PERIOD_DAYS,
            "max_renewals": MAX_RENEWALS,
            "max_active_loans": MAX_ACTIVE_LOANS,
        }

    def list_books(
        self,
        user_id: int | None = None,
        q: str = "",
        category_id: int | None = None,
        availability: str = "",
        include_archived: bool = False,
        sort: str = "curated",
    ) -> list[dict[str, Any]]:
        sql = self._BOOK_SELECT + " WHERE 1 = 1"
        params: dict[str, Any] = {"uid": user_id or 0}
        if not include_archived:
            sql += " AND b.is_archived = 0"
        query = (q or "").strip()
        if query:
            escaped = query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            sql += """ AND (b.title LIKE :q ESCAPE '\\' OR b.author LIKE :q ESCAPE '\\'
                              OR b.isbn LIKE :q ESCAPE '\\' OR b.publisher LIKE :q ESCAPE '\\')"""
            params["q"] = f"%{escaped}%"
        if category_id is not None:
            sql += " AND b.category_id = :category_id"
            params["category_id"] = category_id
        if availability == "available":
            sql += " AND b.available_copies > 0"
        elif availability == "unavailable":
            sql += " AND b.available_copies = 0"
        order = {
            "title": " ORDER BY b.is_archived ASC, b.title COLLATE NOCASE ASC",
            "year": " ORDER BY b.is_archived ASC, b.publish_year DESC, b.id ASC",
            "curated": " ORDER BY b.is_archived ASC, (b.available_copies = 0) ASC, b.id ASC",
        }.get(sort, " ORDER BY b.is_archived ASC, (b.available_copies = 0) ASC, b.id ASC")
        with self._db() as conn:
            rows = conn.execute(sql + order, params).fetchall()
            return [self._book_payload(row) for row in rows]

    def get_book(self, book_id: int, user_id: int | None = None) -> dict[str, Any]:
        with self._db() as conn:
            row = conn.execute(
                self._BOOK_SELECT + " WHERE b.id = :book_id", {"uid": user_id or 0, "book_id": book_id}
            ).fetchone()
            if not row:
                raise ServiceError(404, "BOOK_NOT_FOUND", "未找到该图书")
            return self._book_payload(row)

    @staticmethod
    def _text(payload: dict[str, Any], key: str, label: str, *, min_len: int = 1, max_len: int = 100) -> str:
        value = payload.get(key, "")
        if not isinstance(value, str):
            raise ServiceError(422, "INVALID_FIELD", f"{label}格式不正确")
        value = " ".join(value.strip().split()) if key != "description" else value.strip()
        if len(value) < min_len:
            raise ServiceError(422, "INVALID_FIELD", f"{label}不能为空")
        if len(value) > max_len:
            raise ServiceError(422, "INVALID_FIELD", f"{label}不能超过 {max_len} 个字符")
        return value

    @staticmethod
    def _integer(payload: dict[str, Any], key: str, label: str, low: int, high: int) -> int:
        value = payload.get(key)
        if isinstance(value, bool):
            raise ServiceError(422, "INVALID_FIELD", f"{label}格式不正确")
        try:
            number = int(value)
        except (ValueError, TypeError):
            raise ServiceError(422, "INVALID_FIELD", f"{label}应为整数") from None
        if str(value).strip() != str(number) and not isinstance(value, int):
            raise ServiceError(422, "INVALID_FIELD", f"{label}应为整数")
        if not low <= number <= high:
            raise ServiceError(422, "INVALID_FIELD", f"{label}应在 {low}–{high} 之间")
        return number

    def _validated_book(self, payload: dict[str, Any], conn: sqlite3.Connection) -> dict[str, Any]:
        title = self._text(payload, "title", "书名", min_len=1, max_len=80)
        author = self._text(payload, "author", "作者", min_len=1, max_len=60)
        publisher = self._text(payload, "publisher", "出版社", min_len=0, max_len=80)
        isbn = re.sub(r"[\s-]", "", str(payload.get("isbn", ""))).upper()
        if not re.fullmatch(r"\d{13}|\d{9}[\dX]", isbn):
            raise ServiceError(422, "INVALID_ISBN", "ISBN 应为 10 位或 13 位数字（10 位末位可为 X）")
        year = self._integer(payload, "publish_year", "出版年", 1000, self.now().year + 1)
        copies = self._integer(payload, "total_copies", "馆藏册数", 1, 999)
        category_id = self._integer(payload, "category_id", "分类", 1, 10**9)
        if not conn.execute("SELECT 1 FROM categories WHERE id = ?", (category_id,)).fetchone():
            raise ServiceError(422, "INVALID_CATEGORY", "所选分类不存在")
        tone = str(payload.get("cover_tone", "jade")).strip()
        if tone not in COVER_TONES:
            raise ServiceError(422, "INVALID_TONE", "封面配色不在可选范围内")
        description = payload.get("description", "")
        if not isinstance(description, str) or len(description.strip()) > 600:
            raise ServiceError(422, "INVALID_FIELD", "简介不能超过 600 个字符")
        return {
            "title": title,
            "author": author,
            "publisher": publisher,
            "isbn": isbn,
            "publish_year": year,
            "total_copies": copies,
            "category_id": category_id,
            "cover_tone": tone,
            "description": description.strip(),
        }

    def add_book(self, payload: dict[str, Any], actor: dict[str, Any] | None) -> dict[str, Any]:
        self._require_admin(actor)
        with self._lock, self._db() as conn:
            data = self._validated_book(payload, conn)
            if conn.execute("SELECT 1 FROM books WHERE isbn = ?", (data["isbn"],)).fetchone():
                raise ServiceError(409, "ISBN_EXISTS", "该 ISBN 已存在于馆藏中")
            now = to_iso(self.now())
            cur = conn.execute(
                """INSERT INTO books(isbn, title, author, category_id, publisher, publish_year,
                       total_copies, available_copies, description, cover_tone, created_at, updated_at)
                   VALUES (:isbn, :title, :author, :category_id, :publisher, :publish_year,
                       :total_copies, :total_copies, :description, :cover_tone, :now, :now)""",
                {**data, "now": now},
            )
            new_id = cur.lastrowid
        return self.get_book(new_id, actor["id"])

    def update_book(self, book_id: int, payload: dict[str, Any], actor: dict[str, Any] | None) -> dict[str, Any]:
        self._require_admin(actor)
        with self._lock, self._db() as conn:
            old = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
            if not old:
                raise ServiceError(404, "BOOK_NOT_FOUND", "未找到该图书")
            data = self._validated_book(payload, conn)
            conflict = conn.execute(
                "SELECT 1 FROM books WHERE isbn = ? AND id != ?", (data["isbn"], book_id)
            ).fetchone()
            if conflict:
                raise ServiceError(409, "ISBN_EXISTS", "该 ISBN 已被其他图书使用")
            borrowed = old["total_copies"] - old["available_copies"]
            if data["total_copies"] < borrowed:
                raise ServiceError(
                    409,
                    "TOTAL_BELOW_LOANS",
                    f"当前有 {borrowed} 册在借，馆藏总册数不能少于 {borrowed}",
                )
            conn.execute(
                """UPDATE books SET isbn=:isbn, title=:title, author=:author, category_id=:category_id,
                       publisher=:publisher, publish_year=:publish_year, total_copies=:total_copies,
                       available_copies=:available, description=:description, cover_tone=:cover_tone,
                       updated_at=:now WHERE id=:id""",
                {
                    **data,
                    "available": data["total_copies"] - borrowed,
                    "now": to_iso(self.now()),
                    "id": book_id,
                },
            )
        return self.get_book(book_id, actor["id"])

    def archive_book(self, book_id: int, actor: dict[str, Any] | None) -> dict[str, Any]:
        self._require_admin(actor)
        with self._lock, self._db() as conn:
            if not conn.execute("SELECT 1 FROM books WHERE id = ?", (book_id,)).fetchone():
                raise ServiceError(404, "BOOK_NOT_FOUND", "未找到该图书")
            conn.execute(
                "UPDATE books SET is_archived = 1, updated_at = ? WHERE id = ?",
                (to_iso(self.now()), book_id),
            )
        return self.get_book(book_id, actor["id"])

    def restore_book(self, book_id: int, actor: dict[str, Any] | None) -> dict[str, Any]:
        self._require_admin(actor)
        with self._lock, self._db() as conn:
            if not conn.execute("SELECT 1 FROM books WHERE id = ?", (book_id,)).fetchone():
                raise ServiceError(404, "BOOK_NOT_FOUND", "未找到该图书")
            conn.execute(
                "UPDATE books SET is_archived = 0, updated_at = ? WHERE id = ?",
                (to_iso(self.now()), book_id),
            )
        return self.get_book(book_id, actor["id"])

    # ------------------------------------------------------------------ 借阅
    _LOAN_SELECT = """SELECT l.*, b.title AS book_title, b.author AS book_author, b.isbn AS book_isbn,
            b.cover_tone AS cover_tone, b.category_id AS category_id, c.name AS category_name,
            u.name AS user_name, u.student_id AS user_student_id
        FROM loans l JOIN books b ON b.id = l.book_id
        JOIN categories c ON c.id = b.category_id
        JOIN users u ON u.id = l.user_id"""

    def _loan_payload(self, row: sqlite3.Row, now: datetime | None = None) -> dict[str, Any]:
        now = now or self.now()
        item = dict(row)
        state = loan_state(item, now)
        allowed, reason = renewal_decision(item, now)
        due = from_iso(item["due_at"])
        item["state"] = state
        item["state_label"] = STATE_LABELS[state]
        item["renewable"] = allowed
        item["renewal_hint"] = reason
        item["days_left"] = math.ceil((due - now).total_seconds() / 86400)
        return item

    def _loan_by_id(self, conn: sqlite3.Connection, loan_id: int) -> sqlite3.Row | None:
        return conn.execute(self._LOAN_SELECT + " WHERE l.id = ?", (loan_id,)).fetchone()

    def get_loan(self, loan_id: int) -> dict[str, Any]:
        with self._db() as conn:
            row = self._loan_by_id(conn, loan_id)
            if not row:
                raise ServiceError(404, "LOAN_NOT_FOUND", "未找到该借阅记录")
            return self._loan_payload(row)

    def borrow_book(self, user_id: int, book_id: int) -> dict[str, Any]:
        now = self.now()
        with self._lock, self._db() as conn:
            book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
            if not book:
                raise ServiceError(404, "BOOK_NOT_FOUND", "未找到该图书")
            if book["is_archived"]:
                raise ServiceError(409, "BOOK_ARCHIVED", "该图书已下架，暂不可借阅")
            already = conn.execute(
                "SELECT 1 FROM loans WHERE user_id = ? AND book_id = ? AND status = 'active'",
                (user_id, book_id),
            ).fetchone()
            if already:
                raise ServiceError(409, "ALREADY_BORROWED", "你已借阅这本书，请勿重复借阅")
            active_count = conn.execute(
                "SELECT COUNT(*) FROM loans WHERE user_id = ? AND status = 'active'", (user_id,)
            ).fetchone()[0]
            if active_count >= MAX_ACTIVE_LOANS:
                raise ServiceError(
                    409, "BORROW_LIMIT", f"最多同时借阅 {MAX_ACTIVE_LOANS} 本，请先归还部分图书"
                )
            if book["available_copies"] <= 0:
                raise ServiceError(409, "OUT_OF_STOCK", "馆藏复本已全部借出，请稍后再试")
            changed = conn.execute(
                """UPDATE books SET available_copies = available_copies - 1, updated_at = ?
                   WHERE id = ? AND available_copies > 0 AND is_archived = 0""",
                (to_iso(now), book_id),
            )
            if changed.rowcount != 1:
                raise ServiceError(409, "OUT_OF_STOCK", "馆藏复本已全部借出，请稍后再试")
            cur = conn.execute(
                """INSERT INTO loans(user_id, book_id, borrowed_at, due_at, status)
                   VALUES (?, ?, ?, ?, 'active')""",
                (user_id, book_id, to_iso(now), to_iso(compute_due_date(now, LOAN_PERIOD_DAYS))),
            )
            loan_id = cur.lastrowid
            row = self._loan_by_id(conn, loan_id)
            return self._loan_payload(row, now)

    def list_my_loans(self, user_id: int) -> list[dict[str, Any]]:
        now = self.now()
        with self._db() as conn:
            rows = conn.execute(
                self._LOAN_SELECT
                + " WHERE l.user_id = ? ORDER BY (l.status = 'active') DESC, l.due_at ASC, l.id DESC",
                (user_id,),
            ).fetchall()
            return [self._loan_payload(row, now) for row in rows]

    def renew_loan(self, loan_id: int, user_id: int) -> dict[str, Any]:
        now = self.now()
        with self._lock, self._db() as conn:
            row = self._loan_by_id(conn, loan_id)
            if not row:
                raise ServiceError(404, "LOAN_NOT_FOUND", "未找到该借阅记录")
            if row["user_id"] != user_id:
                raise ServiceError(403, "FORBIDDEN", "只能续借自己的借阅记录")
            allowed, reason = renewal_decision(dict(row), now)
            if not allowed:
                raise ServiceError(409, "RENEW_NOT_ALLOWED", reason)
            try:
                new_due = renew_due_date(from_iso(row["due_at"]))
            except PolicyError as exc:
                raise ServiceError(409, "RENEW_NOT_ALLOWED", str(exc)) from exc
            conn.execute(
                "UPDATE loans SET due_at = ?, renewed_count = renewed_count + 1 WHERE id = ? AND status = 'active'",
                (to_iso(new_due), loan_id),
            )
            updated = self._loan_by_id(conn, loan_id)
            return self._loan_payload(updated, now)

    def return_loan(self, loan_id: int, actor: dict[str, Any]) -> dict[str, Any]:
        now = self.now()
        with self._lock, self._db() as conn:
            row = self._loan_by_id(conn, loan_id)
            if not row:
                raise ServiceError(404, "LOAN_NOT_FOUND", "未找到该借阅记录")
            if actor.get("role") != "admin" and row["user_id"] != actor.get("id"):
                raise ServiceError(403, "FORBIDDEN", "只能归还自己的借阅记录")
            if row["status"] == "returned" or row["returned_at"]:
                raise ServiceError(409, "ALREADY_RETURNED", "该借阅记录已归还，请勿重复操作")
            conn.execute(
                "UPDATE loans SET status = 'returned', returned_at = ? WHERE id = ?",
                (to_iso(now), loan_id),
            )
            conn.execute(
                """UPDATE books SET available_copies =
                       CASE WHEN available_copies < total_copies THEN available_copies + 1 ELSE available_copies END,
                       updated_at = ? WHERE id = ?""",
                (to_iso(now), row["book_id"]),
            )
            updated = self._loan_by_id(conn, loan_id)
            return self._loan_payload(updated, now)

    def list_all_loans(self, actor: dict[str, Any]) -> list[dict[str, Any]]:
        self._require_admin(actor)
        now = self.now()
        with self._db() as conn:
            rows = conn.execute(
                self._LOAN_SELECT
                + " ORDER BY (l.status = 'active') DESC, l.due_at ASC, l.id DESC"
            ).fetchall()
            return [self._loan_payload(row, now) for row in rows]

    def stats(self, actor: dict[str, Any]) -> dict[str, Any]:
        self._require_admin(actor)
        now_iso = to_iso(self.now())
        with self._db() as conn:
            row = conn.execute(
                """SELECT
                    (SELECT COUNT(*) FROM books WHERE is_archived = 0) AS title_count,
                    (SELECT COUNT(*) FROM books WHERE is_archived = 1) AS archived_titles,
                    (SELECT COALESCE(SUM(total_copies), 0) FROM books WHERE is_archived = 0) AS total_copies,
                    (SELECT COALESCE(SUM(available_copies), 0) FROM books WHERE is_archived = 0) AS available_copies,
                    (SELECT COUNT(*) FROM loans WHERE status = 'active') AS active_loans,
                    (SELECT COUNT(*) FROM loans WHERE status = 'active' AND due_at < ?) AS overdue_loans,
                    (SELECT COUNT(*) FROM loans WHERE status = 'returned') AS returned_loans,
                    (SELECT COUNT(*) FROM loans) AS total_loans,
                    (SELECT COUNT(*) FROM users WHERE role = 'reader') AS reader_count,
                    (SELECT COUNT(*) FROM categories) AS category_count,
                    (SELECT COUNT(*) FROM favorites) AS favorite_count,
                    (SELECT COUNT(DISTINCT user_id) FROM loans WHERE status = 'active') AS active_borrowers
                """,
                (now_iso,),
            ).fetchone()
            result = dict(row)
            result["policy"] = self.policy()
            return result

    # ------------------------------------------------------------------ 收藏
    def list_favorites(self, user_id: int) -> list[dict[str, Any]]:
        with self._db() as conn:
            rows = conn.execute(
                """SELECT b.*, c.name AS category_name, 1 AS is_favorite,
                          EXISTS(SELECT 1 FROM loans l WHERE l.book_id = b.id AND l.user_id = :uid AND l.status = 'active') AS is_borrowed
                   FROM favorites f JOIN books b ON b.id = f.book_id
                   JOIN categories c ON c.id = b.category_id
                   WHERE f.user_id = :uid AND b.is_archived = 0
                   ORDER BY f.created_at DESC, b.id ASC""",
                {"uid": user_id},
            ).fetchall()
            return [self._book_payload(row) for row in rows]

    def add_favorite(self, user_id: int, book_id: int) -> dict[str, Any]:
        with self._lock, self._db() as conn:
            book = conn.execute("SELECT is_archived FROM books WHERE id = ?", (book_id,)).fetchone()
            if not book:
                raise ServiceError(404, "BOOK_NOT_FOUND", "未找到该图书")
            if book["is_archived"]:
                raise ServiceError(409, "BOOK_ARCHIVED", "已下架的图书不能收藏")
            conn.execute(
                "INSERT OR IGNORE INTO favorites(user_id, book_id, created_at) VALUES (?, ?, ?)",
                (user_id, book_id, to_iso(self.now())),
            )
        return {"book_id": book_id, "favorite": True}

    def remove_favorite(self, user_id: int, book_id: int) -> dict[str, Any]:
        with self._lock, self._db() as conn:
            conn.execute(
                "DELETE FROM favorites WHERE user_id = ? AND book_id = ?", (user_id, book_id)
            )
        return {"book_id": book_id, "favorite": False}
