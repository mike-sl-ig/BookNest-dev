"""真实本地 HTTP 往返测试。作者：王家浩　学号：2024214372。"""
from __future__ import annotations

import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path

from app.server import create_server


class HttpApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        static = root / "static"
        static.mkdir()
        (static / "index.html").write_text("<!doctype html><title>BookNest</title>", encoding="utf-8")
        self.server = create_server("127.0.0.1", 0, root / "http-test.db", static)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.temp.cleanup()

    def request(self, method, path, body=None, cookie=None, raw=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        headers = {}
        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if raw is not None:
            data = raw
            headers["Content-Type"] = "application/json"
        if cookie:
            headers["Cookie"] = cookie
        conn.request(method, path, body=data, headers=headers)
        response = conn.getresponse()
        payload = response.read()
        result_headers = dict(response.getheaders())
        status = response.status
        conn.close()
        try:
            parsed = json.loads(payload.decode("utf-8")) if payload else None
        except (UnicodeDecodeError, json.JSONDecodeError):
            parsed = payload
        return status, parsed, result_headers

    @staticmethod
    def cookie_from(headers):
        return headers["Set-Cookie"].split(";", 1)[0]

    def login(self, student_id, password):
        status, payload, headers = self.request(
            "POST", "/api/auth/login", {"student_id": student_id, "password": password}
        )
        self.assertEqual(status, 200, payload)
        return self.cookie_from(headers), payload["user"]

    def test_health_static_and_security_headers(self):
        status, payload, headers = self.request("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["service"], "BookNest")
        self.assertEqual(headers["Cache-Control"], "no-store")
        status, payload, headers = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(b"BookNest", payload)
        self.assertEqual(headers["X-Frame-Options"], "DENY")

    def test_invalid_json_and_path_traversal_are_rejected(self):
        status, payload, _ = self.request("POST", "/api/auth/login", raw=b"{not-json")
        self.assertEqual(status, 400)
        self.assertEqual(payload["error"]["code"], "INVALID_JSON")
        status, _, _ = self.request("GET", "/api/not-an-endpoint")
        self.assertEqual(status, 404)

    def test_login_wrong_password_and_auth_me(self):
        status, payload, headers = self.request(
            "POST", "/api/auth/login", {"student_id": "2024214372", "password": "oops"}
        )
        self.assertEqual(status, 401)
        self.assertEqual(payload["error"]["code"], "INVALID_CREDENTIALS")
        self.assertNotIn("Set-Cookie", headers)
        cookie, user = self.login("2024214372", "BookNest@2026")
        self.assertEqual(user["name"], "王家浩")
        self.assertEqual(user["role"], "admin")
        status, payload, _ = self.request("GET", "/api/auth/me", cookie=cookie)
        self.assertEqual(payload["user"]["student_id"], "2024214372")
        self.assertEqual(self.request("GET", "/api/auth/me")[1]["user"], None)

    def test_register_auto_login_duplicate_and_logout(self):
        status, payload, headers = self.request(
            "POST",
            "/api/auth/register",
            {"student_id": "2024214777", "name": "接口读者", "password": "Http@2026"},
        )
        self.assertEqual(status, 201, payload)
        self.assertTrue(payload["registered"])
        self.assertEqual(payload["user"]["role"], "reader")
        cookie = self.cookie_from(headers)
        self.assertTrue(cookie.startswith("booknest_session="))
        self.assertEqual(self.request("GET", "/api/auth/me", cookie=cookie)[1]["user"]["name"], "接口读者")
        duplicate = self.request(
            "POST", "/api/auth/register",
            {"student_id": "2024214777", "name": "接口读者", "password": "Http@2026"},
        )
        self.assertEqual(duplicate[0], 409)
        status, _, headers = self.request("POST", "/api/auth/logout", {}, cookie=cookie)
        self.assertEqual(status, 200)
        self.assertIn("Max-Age=0", headers["Set-Cookie"])
        self.assertIsNone(self.request("GET", "/api/auth/me", cookie=cookie)[1]["user"])

    def test_unauthenticated_and_role_authorization(self):
        status, payload, _ = self.request("GET", "/api/loans/my")
        self.assertEqual(status, 401)
        self.assertEqual(payload["error"]["code"], "UNAUTHORIZED")
        cookie, _ = self.login("2024000001", "Reader@2026")
        status, payload, _ = self.request("GET", "/api/admin/stats", cookie=cookie)
        self.assertEqual(status, 403)
        self.assertEqual(payload["error"]["code"], "FORBIDDEN")
        status, payload, _ = self.request("POST", "/api/loans", {"book_id": 1})
        self.assertEqual(status, 401)
        self.assertEqual(payload["error"]["code"], "UNAUTHORIZED")

    def test_catalog_filters_search_and_overview(self):
        status, payload, _ = self.request("GET", "/api/overview")
        self.assertEqual(status, 200)
        self.assertEqual(payload["overview"]["title_count"], 16)
        self.assertEqual(payload["policy"]["loan_days"], 30)
        status, payload, _ = self.request("GET", "/api/categories")
        self.assertEqual(len(payload["categories"]), 6)
        status, payload, _ = self.request("GET", "/api/books?q=%E7%AE%97%E6%B3%95")
        self.assertEqual(payload["count"], 1)
        self.assertEqual(payload["books"][0]["title"], "算法导论（原书第3版）")
        status, payload, _ = self.request("GET", "/api/books?category=3")
        self.assertEqual(payload["count"], 3)
        status, payload, _ = self.request("GET", "/api/books?availability=unavailable")
        self.assertEqual(payload["count"], 0)

    def test_borrow_renew_return_over_real_http(self):
        cookie, _ = self.login("2024000001", "Reader@2026")
        status, payload, _ = self.request("POST", "/api/loans", {"book_id": 1}, cookie=cookie)
        self.assertEqual(status, 201, payload)
        loan = payload["loan"]
        self.assertEqual(loan["state"], "borrowed")
        status, payload, _ = self.request("GET", "/api/loans/my", cookie=cookie)
        self.assertEqual(payload["loans"][0]["id"], loan["id"])
        status, payload, _ = self.request("GET", "/api/books/1", cookie=cookie)
        self.assertEqual(payload["book"]["available_copies"], 3)
        self.assertTrue(payload["book"]["is_borrowed"])
        status, payload, _ = self.request("POST", f"/api/loans/{loan['id']}/renew", {}, cookie=cookie)
        self.assertEqual(status, 200)
        self.assertEqual(payload["loan"]["state"], "renewed")
        status, payload, _ = self.request("POST", f"/api/loans/{loan['id']}/renew", {}, cookie=cookie)
        self.assertEqual(status, 409)
        self.assertEqual(payload["error"]["code"], "RENEW_NOT_ALLOWED")
        status, payload, _ = self.request("POST", f"/api/loans/{loan['id']}/return", {}, cookie=cookie)
        self.assertEqual(status, 200)
        self.assertEqual(payload["loan"]["state"], "returned")
        status, payload, _ = self.request("GET", "/api/books/1", cookie=cookie)
        self.assertEqual(payload["book"]["available_copies"], 4)

    def test_admin_catalog_mutation_and_favorites_via_http(self):
        admin_cookie, admin = self.login("2024214372", "BookNest@2026")
        reader_cookie, _ = self.login("2024000001", "Reader@2026")
        payload = {
            "title": "HTTP测试图书", "author": "王接口", "isbn": "9780000000019",
            "category_id": 3, "publisher": "测试社", "publish_year": 2026,
            "total_copies": 2, "cover_tone": "jade", "description": "通过真实 HTTP 创建。",
        }
        status, body, _ = self.request("POST", "/api/books", payload, cookie=reader_cookie)
        self.assertEqual(status, 403)
        status, body, _ = self.request("POST", "/api/books", payload, cookie=admin_cookie)
        self.assertEqual(status, 201, body)
        book_id = body["book"]["id"]
        status, body, _ = self.request("DELETE", f"/api/books/{book_id}", cookie=admin_cookie)
        self.assertEqual(status, 200)
        self.assertTrue(body["book"]["is_archived"])
        status, body, _ = self.request("GET", "/api/books", cookie=admin_cookie)
        self.assertNotIn(book_id, [b["id"] for b in body["books"]])
        status, body, _ = self.request("GET", "/api/books?include_archived=1", cookie=admin_cookie)
        self.assertIn(book_id, [b["id"] for b in body["books"]])
        status, body, _ = self.request("POST", f"/api/books/{book_id}/restore", {}, cookie=admin_cookie)
        self.assertEqual(status, 200)
        status, body, _ = self.request("POST", "/api/favorites/1", {}, cookie=reader_cookie)
        self.assertEqual(status, 200)
        self.assertTrue(body["favorite"])
        status, body, _ = self.request("GET", "/api/favorites", cookie=reader_cookie)
        self.assertEqual([b["id"] for b in body["books"]], [1])
        status, body, _ = self.request("DELETE", "/api/favorites/1", cookie=reader_cookie)
        self.assertFalse(body["favorite"])
        status, body, _ = self.request("GET", "/api/admin/stats", cookie=admin_cookie)
        self.assertEqual(status, 200)
        self.assertEqual(body["stats"]["title_count"], 17)


if __name__ == "__main__":
    unittest.main()
