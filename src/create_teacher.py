import getpass
import json
import os
import tempfile
from pathlib import Path

from auth import TEACHERS_FILE, hash_password, load_teacher_accounts


def main() -> None:
    username = input("Teacher username: ").strip()
    if not username:
        raise SystemExit("Username must not be empty.")

    password = getpass.getpass("Teacher password: ")
    confirmation = getpass.getpass("Confirm password: ")
    if not password:
        raise SystemExit("Password must not be empty.")
    if password != confirmation:
        raise SystemExit("Passwords do not match.")

    try:
        accounts = load_teacher_accounts()
    except FileNotFoundError:
        accounts = {}
    except (OSError, ValueError) as error:
        raise SystemExit(f"Could not read {TEACHERS_FILE}: {error}") from error

    if username in accounts:
        raise SystemExit(f"Teacher account '{username}' already exists.")

    teachers = [
        {"username": current_username, "password_hash": password_hash}
        for current_username, password_hash in accounts.items()
    ]
    teachers.append({"username": username, "password_hash": hash_password(password)})

    TEACHERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=TEACHERS_FILE.parent,
        delete=False,
    ) as temporary_file:
        json.dump({"teachers": teachers}, temporary_file, indent=2)
        temporary_file.write("\n")
        temporary_path = Path(temporary_file.name)

    os.chmod(temporary_path, 0o600)
    temporary_path.replace(TEACHERS_FILE)
    print(f"Teacher account '{username}' added to {TEACHERS_FILE}.")


if __name__ == "__main__":
    main()
