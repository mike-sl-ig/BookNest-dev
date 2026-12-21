"""密码与会话安全测试。作者：王家浩　学号：2024214372。"""
from __future__ import annotations

import unittest

from app.security import (
    hash_password,
    new_session_token,
    session_digest,
    verify_password,
)


class SecurityTests(unittest.TestCase):
    def test_hash_is_salted_and_not_plaintext(self):
        first = hash_password("BookNest@2026")
        second = hash_password("BookNest@2026")
        self.assertNotEqual(first, second)
        self.assertNotIn("BookNest@2026", first)
        self.assertTrue(first.startswith("pbkdf2_sha256$"))

    def test_correct_password_verifies_and_wrong_password_fails(self):
        encoded = hash_password("Reader@2026")
        self.assertTrue(verify_password("Reader@2026", encoded))
        self.assertFalse(verify_password("reader@2026", encoded))
        self.assertFalse(verify_password("Reader@2026", "broken"))

    def test_session_tokens_are_random_and_digested(self):
        a, b = new_session_token(), new_session_token()
        self.assertGreaterEqual(len(a), 43)
        self.assertNotEqual(a, b)
        self.assertEqual(len(session_digest(a)), 64)
        self.assertNotEqual(session_digest(a), session_digest(b))


if __name__ == "__main__":
    unittest.main()
