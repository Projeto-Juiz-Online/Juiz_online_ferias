import re
import unittest

from app import create_app
from app.service.database import db


class AuthAndSecurityTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(
            {
                "TESTING": True,
                "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
                "SECRET_KEY": "unit-test-secret-key",
                "WTF_CSRF_ENABLED": True,
            }
        )
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def _extract_csrf(self, html: str) -> str:
        match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
        self.assertIsNotNone(match, "CSRF token deveria estar injetado no form")
        return match.group(1)

    def test_security_headers_present(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(resp.headers.get("X-Frame-Options"), "SAMEORIGIN")
        self.assertEqual(
            resp.headers.get("Referrer-Policy"), "strict-origin-when-cross-origin"
        )

    def test_post_without_csrf_is_rejected(self):
        resp = self.client.post(
            "/login",
            data={"username": "alice", "password": "secret"},
        )
        self.assertEqual(resp.status_code, 400)

    def test_register_and_login_with_csrf(self):
        reg_page = self.client.get("/register")
        csrf_reg = self._extract_csrf(reg_page.get_data(as_text=True))

        reg_resp = self.client.post(
            "/register",
            data={
                "username": "tester",
                "password": "StrongPassword123!",
                "confirm_password": "StrongPassword123!",
                "csrf_token": csrf_reg,
            },
            follow_redirects=False,
        )
        self.assertEqual(reg_resp.status_code, 302)

        login_page = self.client.get("/login")
        csrf_login = self._extract_csrf(login_page.get_data(as_text=True))
        login_resp = self.client.post(
            "/login",
            data={
                "username": "tester",
                "password": "StrongPassword123!",
                "csrf_token": csrf_login,
            },
            follow_redirects=False,
        )
        self.assertEqual(login_resp.status_code, 302)


if __name__ == "__main__":
    unittest.main()
