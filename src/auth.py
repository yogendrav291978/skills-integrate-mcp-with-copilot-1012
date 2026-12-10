import hashlib
import hmac
import json
import secrets
import time
from pathlib import Path


TEACHERS_FILE = Path(__file__).with_name("teachers.json")
PASSWORD_HASH_ITERATIONS = 310_000
SESSION_TTL_SECONDS = 60 * 60
_sessions: dict[str, tuple[str, float]] = {}


def hash_password(password: str) -> str:
    if not password:
        raise ValueError("Password must not be empty.")

    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
    )
    return (
        f"pbkdf2_sha256${PASSWORD_HASH_ITERATIONS}"
        f"${salt.hex()}${digest.hex()}"
    )


def verify_password(password: str, password_hash: str) -> bool:
    try:
        algorithm, iteration_count, salt_hex, digest_hex = password_hash.split("$")
        iterations = int(iteration_count)
        salt = bytes.fromhex(salt_hex)
        expected_digest = bytes.fromhex(digest_hex)
    except (AttributeError, ValueError):
        return False

    if (
        algorithm != "pbkdf2_sha256"
        or not 100_000 <= iterations <= 1_000_000
        or len(salt) < 16
        or len(expected_digest) != 32
    ):
        return False

    actual_digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations
    )
    return hmac.compare_digest(actual_digest, expected_digest)


def load_teacher_accounts() -> dict[str, str]:
    with TEACHERS_FILE.open(encoding="utf-8") as teachers_file:
        data = json.load(teachers_file)

    if not isinstance(data, dict) or not isinstance(data.get("teachers"), list):
        raise ValueError("The teachers file must contain a 'teachers' list.")

    accounts: dict[str, str] = {}
    for teacher in data["teachers"]:
        if not isinstance(teacher, dict):
            raise ValueError("Each teacher entry must be an object.")

        username = teacher.get("username")
        password_hash = teacher.get("password_hash")
        if (
            not isinstance(username, str)
            or not username.strip()
            or not isinstance(password_hash, str)
        ):
            raise ValueError("Each teacher needs a username and password hash.")
        if username in accounts:
            raise ValueError("Teacher usernames must be unique.")

        accounts[username] = password_hash

    return accounts


def create_teacher_session(username: str) -> str:
    token = secrets.token_urlsafe(32)
    _sessions[token] = (username, time.time() + SESSION_TTL_SECONDS)
    return token


def get_session_teacher(token: str | None) -> str | None:
    if token is None:
        return None

    session = _sessions.get(token)
    if session is None:
        return None

    username, expires_at = session
    if expires_at <= time.time():
        _sessions.pop(token, None)
        return None

    return username


def delete_teacher_session(token: str | None) -> None:
    if token is not None:
        _sessions.pop(token, None)
