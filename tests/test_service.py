"""领域服务集成测试（临时 SQLite，不依赖外部网络）。作者：王家浩　学号：2024214372。"""
from __future__ import annotations

import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.domain import LOAN_PERIOD_DAYS, RENEW_PERIOD_DAYS, from_iso
from app.service import LibraryService, ServiceError


class Clock:
    def __init__(self, value=None):
        self.value = value or datetime(2026, 12, 21, 8, 0, tzinfo=timezone.utc)

    def now(self):
        return self.value

    def advance(self, **kwargs):
        self.value = self.value + timedelta(**kwargs)


class ServiceTestCase(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "booknest-test.db"
        self.clock = Clock()
        self.service = LibraryService(self.db, self.clock.now)
        self.admin = self.service.login("2024214372", "BookNest@2026")
        self.reader = self.service.login("2024000001", "Reader@2026")
        self.assertIsNotNone(self.admin)
        self.assertIsNotNone(self.reader)

    def tearDown(self):
        self.temp.cleanup()

    def expect_error(self, status, code, fn, *args):
        with self.assertRaises(ServiceError) as ctx:
            fn(*args)
        self.assertEqual(ctx.exception.status, status)
        self.assertEqual(ctx.exception.code, code)
        return ctx.exception

    def new_book(self, **overrides):
        payload = {
            "title": "测试驱动的艺术",
            "author": "王实验",
            "isbn": "9780000000002",
            "category_id": 3,
            "publisher": "BookNest 测试出版社",
            "publish_year": 2026,
            "total_copies": 2,
            "cover_tone": "jade",
            "description": "用于验证馆藏维护流程的测试图书。",
        }
        payload.update(overrides)
        return payload

    def test_seed_is_complete_and_credentials_verified(self):
        overview = self.service.overview()
        self.assertEqual(overview["title_count"], 16)
        self.assertEqual(overview["total_copies"], 34)
        self.assertEqual(overview["available_copies"], 34)
        self.assertEqual(overview["category_count"], 6)
        self.assertEqual(self.admin["name"], "王家浩")
        self.assertEqual(self.admin["role"], "admin")
        self.assertEqual(self.reader["role"], "reader")
        first = self.service.get_book(1)
        self.assertEqual(first["cover_tone"], "jade")
        self.assertNotEqual(first["description"], "jade")
        self.assertIn("普通人的一生", first["description"])
        self.assertTrue(all(b["cover_tone"] in {"jade", "amber", "plum", "coral"} for b in self.service.list_books()[:4]))
        self.assertIsNone(self.service.login("2024214372", "wrong-password"))
        self.assertIsNone(self.service.login("nobody", "whatever"))
        self.assertNotIn("password_hash", self.admin)

    def test_register_session_expiry_and_logout(self):
        created = self.service.register(
            {"student_id": "2024214001", "name": "新读者", "password": "Study@2026"}
        )
        self.assertEqual(created["role"], "reader")
        user = self.service.login("2024214001", "Study@2026")
        token = self.service.create_session(user["id"])
        self.assertEqual(self.service.user_by_session(token)["id"], user["id"])
        self.clock.advance(days=8)
        self.assertIsNone(self.service.user_by_session(token))
        token2 = self.service.create_session(user["id"])
        self.service.logout(token2)
        self.assertIsNone(self.service.user_by_session(token2))
        self.assertIsNone(self.service.user_by_session(None))

    def test_registration_validation_and_duplicate(self):
        self.expect_error(
            409, "STUDENT_ID_EXISTS", self.service.register,
            {"student_id": "2024214372", "name": "重复学号", "password": "Study@2026"},
        )
        self.expect_error(
            422, "WEAK_PASSWORD", self.service.register,
            {"student_id": "2024214002", "name": "弱密码", "password": "onlyletters"},
        )
        self.expect_error(
            422, "INVALID_STUDENT_ID", self.service.register,
            {"student_id": "abc", "name": "非法学号", "password": "Study@2026"},
        )
        self.expect_error(
            422, "INVALID_NAME", self.service.register,
            {"student_id": "2024214003", "name": "王", "password": "Study@2026"},
        )

    def test_role_permissions_on_management_endpoints(self):
        self.expect_error(403, "FORBIDDEN", self.service.add_book, self.new_book(), self.reader)
        self.expect_error(403, "FORBIDDEN", self.service.stats, self.reader)
        self.expect_error(401, "UNAUTHORIZED", self.service.add_book, self.new_book(), None)
        self.expect_error(403, "FORBIDDEN", self.service.archive_book, 1, self.reader)
        self.expect_error(403, "FORBIDDEN", self.service.list_all_loans, self.reader)

    def test_admin_book_lifecycle_and_archive_visibility(self):
        created = self.service.add_book(self.new_book(), self.admin)
        self.assertEqual(created["available_copies"], 2)
        self.assertEqual(created["category_name"], "计算机")
        self.assertTrue(any(b["id"] == created["id"] for b in self.service.list_books()))
        self.expect_error(
            409, "ISBN_EXISTS", self.service.add_book, self.new_book(title="另一本书"), self.admin
        )
        changed = self.service.update_book(
            created["id"], self.new_book(title="测试驱动的艺术（第二版）", total_copies=3), self.admin
        )
        self.assertEqual(changed["title"], "测试驱动的艺术（第二版）")
        self.assertEqual(changed["total_copies"], 3)
        self.assertEqual(changed["available_copies"], 3)
        archived = self.service.archive_book(created["id"], self.admin)
        self.assertTrue(archived["is_archived"])
        self.assertFalse(any(b["id"] == created["id"] for b in self.service.list_books()))
        admin_list = self.service.list_books(self.admin["id"], include_archived=True)
        self.assertTrue(any(b["id"] == created["id"] for b in admin_list))
        self.expect_error(409, "BOOK_ARCHIVED", self.service.borrow_book, self.reader["id"], created["id"])
        restored = self.service.restore_book(created["id"], self.admin)
        self.assertFalse(restored["is_archived"])

    def test_admin_cannot_reduce_copies_below_active_loans(self):
        book = self.service.add_book(self.new_book(total_copies=2), self.admin)
        self.service.borrow_book(self.admin["id"], book["id"])
        self.service.borrow_book(self.reader["id"], book["id"])
        self.expect_error(
            409, "TOTAL_BELOW_LOANS", self.service.update_book,
            book["id"], self.new_book(total_copies=1), self.admin,
        )
        unchanged = self.service.get_book(book["id"])
        self.assertEqual(unchanged["available_copies"], 0)

    def test_book_validation_rejects_bad_isbn_year_and_tone(self):
        self.expect_error(422, "INVALID_ISBN", self.service.add_book, self.new_book(isbn="123"), self.admin)
        self.expect_error(422, "INVALID_FIELD", self.service.add_book, self.new_book(publish_year=99), self.admin)
        self.expect_error(422, "INVALID_TONE", self.service.add_book, self.new_book(cover_tone="neon"), self.admin)
        self.expect_error(422, "INVALID_CATEGORY", self.service.add_book, self.new_book(category_id=99), self.admin)

    def test_borrow_renew_return_full_flow(self):
        before = self.service.get_book(1, self.reader["id"])
        loan = self.service.borrow_book(self.reader["id"], 1)
        self.assertEqual(loan["state"], "borrowed")
        self.assertEqual(loan["state_label"], "借阅中")
        self.assertEqual(from_iso(loan["due_at"]), self.clock.value + timedelta(days=LOAN_PERIOD_DAYS))
        after = self.service.get_book(1, self.reader["id"])
        self.assertEqual(after["available_copies"], before["available_copies"] - 1)
        self.assertTrue(after["is_borrowed"])
        renewed = self.service.renew_loan(loan["id"], self.reader["id"])
        self.assertEqual(renewed["state"], "renewed")
        self.assertEqual(renewed["state_label"], "已续借")
        self.assertEqual(renewed["renewed_count"], 1)
        self.assertEqual(
            from_iso(renewed["due_at"]),
            self.clock.value + timedelta(days=LOAN_PERIOD_DAYS + RENEW_PERIOD_DAYS),
        )
        self.expect_error(409, "RENEW_NOT_ALLOWED", self.service.renew_loan, loan["id"], self.reader["id"])
        returned = self.service.return_loan(loan["id"], self.reader)
        self.assertEqual(returned["state"], "returned")
        self.assertEqual(returned["state_label"], "已归还")
        self.assertIsNotNone(returned["returned_at"])
        restored = self.service.get_book(1, self.reader["id"])
        self.assertEqual(restored["available_copies"], before["available_copies"])
        self.assertFalse(restored["is_borrowed"])
        self.expect_error(409, "ALREADY_RETURNED", self.service.return_loan, loan["id"], self.reader)

    def test_overdue_derivation_blocks_renewal_but_allows_return(self):
        loan = self.service.borrow_book(self.reader["id"], 1)
        self.clock.advance(days=30, seconds=1)
        mine = self.service.list_my_loans(self.reader["id"])
        self.assertEqual(mine[0]["state"], "overdue")
        self.assertFalse(mine[0]["renewable"])
        self.assertEqual(self.service.overview()["overdue_loans"], 1)
        self.expect_error(409, "RENEW_NOT_ALLOWED", self.service.renew_loan, loan["id"], self.reader["id"])
        returned = self.service.return_loan(loan["id"], self.reader)
        self.assertEqual(returned["state"], "returned")
        self.assertEqual(self.service.overview()["overdue_loans"], 0)

    def test_duplicate_borrow_does_not_double_decrement(self):
        original = self.service.get_book(1)["available_copies"]
        self.service.borrow_book(self.reader["id"], 1)
        self.expect_error(409, "ALREADY_BORROWED", self.service.borrow_book, self.reader["id"], 1)
        self.assertEqual(self.service.get_book(1)["available_copies"], original - 1)
        self.assertEqual(len(self.service.list_my_loans(self.reader["id"])), 1)

    def test_out_of_stock_and_wait_for_return(self):
        book = self.service.get_book(10)  # 《代码整洁之道》种子仅 1 册
        self.assertEqual(book["total_copies"], 1)
        self.service.borrow_book(self.admin["id"], book["id"])
        self.assertEqual(self.service.get_book(book["id"])["available_copies"], 0)
        self.expect_error(409, "OUT_OF_STOCK", self.service.borrow_book, self.reader["id"], book["id"])
        self.service.return_loan(self.service.list_my_loans(self.admin["id"])[0]["id"], self.admin)
        self.assertEqual(self.service.get_book(book["id"])["available_copies"], 1)
        self.assertEqual(self.service.borrow_book(self.reader["id"], book["id"])["state"], "borrowed")

    def test_borrow_limit_is_five_distinct_active_loans(self):
        for book_id in range(1, 6):
            self.service.borrow_book(self.reader["id"], book_id)
        self.expect_error(409, "BORROW_LIMIT", self.service.borrow_book, self.reader["id"], 6)
        self.service.return_loan(self.service.list_my_loans(self.reader["id"])[0]["id"], self.reader)
        self.assertEqual(self.service.borrow_book(self.reader["id"], 6)["state"], "borrowed")

    def test_loan_ownership_and_admin_return_override(self):
        loan = self.service.borrow_book(self.reader["id"], 1)
        self.expect_error(403, "FORBIDDEN", self.service.renew_loan, loan["id"], self.admin["id"])
        other_user = self.service.register(
            {"student_id": "2024214099", "name": "另一位读者", "password": "Study@2026"}
        )
        other = self.service.login("2024214099", "Study@2026")
        self.expect_error(403, "FORBIDDEN", self.service.return_loan, loan["id"], other)
        self.assertEqual(self.service.list_my_loans(other_user["id"]), [])
        returned = self.service.return_loan(loan["id"], self.admin)
        self.assertEqual(returned["state"], "returned")
        self.expect_error(409, "ALREADY_RETURNED", self.service.return_loan, loan["id"], self.admin)

    def test_favorites_are_many_to_many_and_idempotent(self):
        first = self.service.add_favorite(self.reader["id"], 1)
        self.assertTrue(first["favorite"])
        self.service.add_favorite(self.reader["id"], 1)
        self.service.add_favorite(self.admin["id"], 1)
        favorites = self.service.list_favorites(self.reader["id"])
        self.assertEqual(len(favorites), 1)
        self.assertTrue(favorites[0]["is_favorite"])
        self.assertTrue(self.service.get_book(1, self.reader["id"])["is_favorite"])
        removed = self.service.remove_favorite(self.reader["id"], 1)
        self.assertFalse(removed["favorite"])
        self.assertEqual(self.service.list_favorites(self.reader["id"]), [])
        self.service.archive_book(2, self.admin)
        self.expect_error(409, "BOOK_ARCHIVED", self.service.add_favorite, self.reader["id"], 2)

    def test_admin_statistics_and_all_loans(self):
        loan = self.service.borrow_book(self.reader["id"], 1)
        self.service.renew_loan(loan["id"], self.reader["id"])
        self.service.borrow_book(self.admin["id"], 2)
        stats = self.service.stats(self.admin)
        self.assertEqual(stats["active_loans"], 2)
        self.assertEqual(stats["total_loans"], 2)
        self.assertEqual(stats["active_borrowers"], 2)
        self.assertEqual(stats["overdue_loans"], 0)
        all_loans = self.service.list_all_loans(self.admin)
        self.assertEqual(len(all_loans), 2)
        self.assertEqual({row["user_student_id"] for row in all_loans}, {"2024214372", "2024000001"})
        self.clock.advance(days=46)
        self.assertEqual(self.service.stats(self.admin)["overdue_loans"], 2)

    def test_data_survives_service_restart_without_reseeding(self):
        registered = self.service.register(
            {"student_id": "2024214088", "name": "持久化读者", "password": "Study@2026"}
        )
        loan = self.service.borrow_book(registered["id"], 1)
        restarted = LibraryService(self.db, self.clock.now)
        self.assertEqual(restarted.overview()["title_count"], 16)
        self.assertEqual(restarted.login("2024214088", "Study@2026")["id"], registered["id"])
        self.assertEqual(restarted.list_my_loans(registered["id"])[0]["id"], loan["id"])
        self.assertEqual(restarted.get_book(1)["available_copies"], 3)


if __name__ == "__main__":
    unittest.main()
