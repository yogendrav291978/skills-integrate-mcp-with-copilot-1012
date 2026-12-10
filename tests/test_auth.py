import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from starlette.requests import Request

from src import app, auth


def make_request(cookie: str | None = None) -> Request:
    headers = []
    if cookie is not None:
        headers.append((b"cookie", f"teacher_session={cookie}".encode("ascii")))
    return Request(
        {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "GET",
            "scheme": "http",
            "path": "/",
            "raw_path": b"/",
            "query_string": b"",
            "headers": headers,
            "client": ("testclient", 123),
            "server": ("testserver", 80),
        }
    )


class TeacherAuthenticationTests(unittest.TestCase):
    def test_password_hash_verifies_only_the_original_password(self):
        password_hash = auth.hash_password("correct horse battery staple")

        self.assertTrue(auth.verify_password("correct horse battery staple", password_hash))
        self.assertFalse(auth.verify_password("different password", password_hash))
        self.assertFalse(auth.verify_password("password", "invalid-hash"))

    def test_load_teacher_accounts_reads_hashed_credentials_from_json(self):
        password_hash = auth.hash_password("teacher-password")
        with tempfile.TemporaryDirectory() as temporary_directory:
            teachers_file = Path(temporary_directory) / "teachers.json"
            teachers_file.write_text(
                json.dumps(
                    {
                        "teachers": [
                            {
                                "username": "teacher1",
                                "password_hash": password_hash,
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )

            with patch.object(auth, "TEACHERS_FILE", teachers_file):
                accounts = auth.load_teacher_accounts()

        self.assertEqual(accounts, {"teacher1": password_hash})

    def test_teacher_sessions_expire_and_can_be_revoked(self):
        token = auth.create_teacher_session("teacher1")
        self.assertEqual(auth.get_session_teacher(token), "teacher1")

        expires_at = auth._sessions[token][1]
        with patch("src.auth.time.time", return_value=expires_at + 1):
            self.assertIsNone(auth.get_session_teacher(token))

        token = auth.create_teacher_session("teacher1")
        auth.delete_teacher_session(token)
        self.assertIsNone(auth.get_session_teacher(token))

    def test_registration_routes_require_an_authenticated_teacher(self):
        with self.assertRaises(HTTPException) as error:
            app.require_teacher(make_request())
        self.assertEqual(error.exception.status_code, 401)

        token = auth.create_teacher_session("teacher1")
        self.assertEqual(app.require_teacher(make_request(token)), "teacher1")
        auth.delete_teacher_session(token)

    def test_malformed_teacher_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            teachers_file = Path(temporary_directory) / "teachers.json"
            teachers_file.write_text('{"teachers": "not-a-list"}', encoding="utf-8")

            with patch.object(auth, "TEACHERS_FILE", teachers_file):
                with self.assertRaises(ValueError):
                    auth.load_teacher_accounts()


if __name__ == "__main__":
    unittest.main()
