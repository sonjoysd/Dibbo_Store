import base64
import os
import tempfile
import unittest
from unittest.mock import patch

import app as store


class OwnerInviteTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_path = store.DB_PATH
        store.DB_PATH = os.path.join(self.temp_dir.name, "test.db")
        store.app.config.update(TESTING=True)
        public_url = patch.dict(os.environ, {"DIBBO_PUBLIC_URL": "https://store.example"})
        public_url.start()
        self.addCleanup(public_url.stop)
        with store.app.app_context():
            store.seed_if_empty()
        self.client = store.app.test_client()
        response = self.client.post("/api/login", json={
            "email": "owner@dibbostore.com",
            "password": "dibbo1234",
        })
        self.assertEqual(response.status_code, 200)

    def tearDown(self):
        store.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def create_invite(self):
        response = self.client.post("/api/admin/owner-invites", json={})
        self.assertEqual(response.status_code, 200)
        return response.get_json()

    def test_owner_invite_qr_contains_one_time_signup_link(self):
        invite = self.create_invite()

        svg = base64.b64decode(invite["qr_data_url"].split(",", 1)[1])
        self.assertIn(b"<svg", svg)
        self.assertIn("#owner_invite=", invite["invite_url"])
        self.assertTrue(invite["expires_at"])

    def test_email_verification_creates_owner_and_consumes_invite(self):
        invite = self.create_invite()
        delivered = {}

        def capture_code(email, code):
            delivered.update(email=email, code=code)

        with patch.object(store, "send_owner_verification_email", side_effect=capture_code):
            response = self.client.post("/api/owner-invites/request-code", json={
                "token": invite["invite_url"].split("#owner_invite=", 1)[1],
                "email": "new-owner@example.com",
            })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(delivered["email"], "new-owner@example.com")

        token = invite["invite_url"].split("#owner_invite=", 1)[1]
        response = self.client.post("/api/owner-invites/redeem", json={
            "token": token,
            "email": delivered["email"],
            "code": delivered["code"],
            "name": "New Owner",
            "password": "safe-password",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["user"]["role"], "owner")

        response = self.client.post("/api/owner-invites/redeem", json={
            "token": token,
            "email": delivered["email"],
            "code": delivered["code"],
            "name": "New Owner",
            "password": "safe-password",
        })
        self.assertEqual(response.status_code, 400)

    def test_customer_cannot_create_owner_invites(self):
        self.client.post("/api/logout")
        response = self.client.post("/api/register", json={
            "name": "Customer",
            "email": "customer@example.com",
            "password": "safe-password",
        })
        self.assertEqual(response.status_code, 200)

        response = self.client.post("/api/admin/owner-invites", json={})
        self.assertEqual(response.status_code, 403)

    def test_email_setup_failure_is_reported_without_creating_a_code(self):
        invite = self.create_invite()
        token = invite["invite_url"].split("#owner_invite=", 1)[1]
        smtp_settings = {
            "DIBBO_SMTP_HOST": "",
            "DIBBO_SMTP_FROM": "",
            "DIBBO_SMTP_USER": "",
            "DIBBO_SMTP_PASSWORD": "",
        }
        with patch.dict(os.environ, smtp_settings):
            response = self.client.post("/api/owner-invites/request-code", json={
                "token": token,
                "email": "new-owner@example.com",
            })
        self.assertEqual(response.status_code, 503)
        with store.app.app_context():
            self.assertIsNone(store.query("SELECT invite_id FROM owner_verifications", one=True))

    def test_incorrect_verification_codes_are_limited(self):
        invite = self.create_invite()
        token = invite["invite_url"].split("#owner_invite=", 1)[1]
        delivered = {}
        with patch.object(
            store, "send_owner_verification_email",
            side_effect=lambda email, code: delivered.update(email=email, code=code),
        ):
            response = self.client.post("/api/owner-invites/request-code", json={
                "token": token,
                "email": "new-owner@example.com",
            })
        self.assertEqual(response.status_code, 200)
        wrong_code = "000000" if delivered["code"] != "000000" else "000001"
        payload = {
            "token": token,
            "email": delivered["email"],
            "code": wrong_code,
            "name": "New Owner",
            "password": "safe-password",
        }
        for _ in range(store.OWNER_CODE_MAX_ATTEMPTS):
            response = self.client.post("/api/owner-invites/redeem", json=payload)
            self.assertEqual(response.status_code, 400)
        response = self.client.post("/api/owner-invites/redeem", json=payload)
        self.assertEqual(response.status_code, 429)
        with store.app.app_context():
            self.assertIsNone(store.query(
                "SELECT id FROM users WHERE email = ?", ("new-owner@example.com",), one=True,
            ))


if __name__ == "__main__":
    unittest.main()
