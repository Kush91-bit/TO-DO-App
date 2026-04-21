"""
auth.py - User authentication: signup, login, password hashing.
"""

import hashlib
import sqlite3
from db import get_connection
from utils import (
    prompt, prompt_password,
    is_valid_email, is_valid_mobile, is_strong_password,
    success, error, info, header, divider
)

MAX_LOGIN_ATTEMPTS = 3


# ─────────────────────────────────────────────
# Password Hashing
# ─────────────────────────────────────────────

def hash_password(password: str) -> str:
    """Returns SHA-256 hex digest of the password."""
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(plain: str, hashed: str) -> bool:
    return hash_password(plain) == hashed


# ─────────────────────────────────────────────
# Sign Up
# ─────────────────────────────────────────────

def sign_up() -> bool:
    """
    Collects user details, validates them, and inserts into the database.
    Returns True on success, False if the user cancelled or an error occurred.
    """
    header("Create New Account")

    # ── Username ──────────────────────────────
    username = prompt("Username")
    if not username:
        error("Username cannot be empty.")
        return False

    # ── Email ─────────────────────────────────
    email = prompt("Email")
    if not is_valid_email(email):
        error("Invalid email address.")
        return False

    # ── Mobile ────────────────────────────────
    mobile = prompt("Mobile number")
    if not is_valid_mobile(mobile):
        error("Invalid mobile number. Use 10–15 digits (e.g. 9876543210).")
        return False

    # ── Password ──────────────────────────────
    password = prompt_password("Password (min 6 chars, 1 letter + 1 digit)")
    if not is_strong_password(password):
        error("Weak password. Must be ≥ 6 characters with at least one letter and one digit.")
        return False

    confirm = prompt_password("Confirm Password")
    if password != confirm:
        error("Passwords do not match.")
        return False

    # ── Insert into DB ────────────────────────
    try:
        conn = get_connection()
        conn.execute(
            "INSERT INTO users (username, email, mobile, password) VALUES (?, ?, ?, ?)",
            (username, email, mobile, hash_password(password))
        )
        conn.commit()
        conn.close()
        success(f"Account created for '{username}'. You can now log in.")
        return True
    except sqlite3.IntegrityError as e:
        msg = str(e)
        if "username" in msg:
            error("Username already taken.")
        elif "email" in msg:
            error("Email already registered.")
        elif "mobile" in msg:
            error("Mobile number already registered.")
        else:
            error(f"Registration failed: {e}")
        return False


# ─────────────────────────────────────────────
# Login
# ─────────────────────────────────────────────

def login() -> dict | None:
    """
    Prompts for credentials (username or email + password).
    Allows up to MAX_LOGIN_ATTEMPTS.
    Returns the user row dict on success, or None on failure/lockout.
    """
    header("Login")

    for attempt in range(1, MAX_LOGIN_ATTEMPTS + 1):
        identifier = prompt("Username or Email")
        password   = prompt_password()

        if not identifier or not password:
            error("Fields cannot be empty.")
            continue

        user = _fetch_user(identifier)

        if user and verify_password(password, user["password"]):
            success(f"Welcome back, {user['username']}!")
            return dict(user)
        else:
            remaining = MAX_LOGIN_ATTEMPTS - attempt
            if remaining > 0:
                error(f"Invalid credentials. {remaining} attempt(s) remaining.")
            else:
                error("Too many failed attempts. Exiting for security.")

    return None  # caller should exit


def _fetch_user(identifier: str) -> sqlite3.Row | None:
    """Looks up a user by username or email."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM users WHERE username = ? OR email = ?",
        (identifier, identifier)
    )
    user = cursor.fetchone()
    conn.close()
    return user


# ─────────────────────────────────────────────
# Delete Account
# ─────────────────────────────────────────────

def delete_account(user_id: int) -> bool:
    """
    Confirms password then permanently deletes the user and all their tasks.
    Returns True if deletion was successful.
    """
    info("This will permanently delete your account and ALL your tasks.")
    password = prompt_password("Enter your password to confirm")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()

    if not row or not verify_password(password, row["password"]):
        conn.close()
        error("Incorrect password. Account not deleted.")
        return False

    try:
        cursor.execute("DELETE FROM tasks WHERE user_id = ?", (user_id,))
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        success("Account and all associated tasks have been permanently deleted.")
        return True
    except Exception as e:
        error(f"Deletion failed: {e}")
        return False
    finally:
        conn.close()