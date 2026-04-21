"""
utils.py - Helper functions for input validation, display formatting, and UI.
"""

import re
from datetime import datetime


# ─────────────────────────────────────────────
# Display / UI Helpers
# ─────────────────────────────────────────────

def clear_line():
    print()


def divider(char="─", width=60):
    print(char * width)


def header(title: str, width: int = 60):
    divider("═", width)
    print(f"  {title.upper()}")
    divider("═", width)


def success(msg: str):
    print(f"\n  ✅  {msg}")


def error(msg: str):
    print(f"\n  ❌  {msg}")


def info(msg: str):
    print(f"\n  ℹ️   {msg}")


def prompt(label: str) -> str:
    return input(f"  ▶  {label}: ").strip()


def prompt_password(label: str = "Password") -> str:
    return input(f"  ▶  {label}: ").strip()


# ─────────────────────────────────────────────
# Validation Helpers
# ─────────────────────────────────────────────

def is_valid_email(email: str) -> bool:
    pattern = r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def is_valid_mobile(mobile: str) -> bool:
    """Accepts 10-digit mobile numbers, optionally prefixed with +country code."""
    pattern = r"^\+?\d{10,15}$"
    return bool(re.match(pattern, mobile))


def is_valid_date(date_str: str) -> bool:
    """Checks if string is a valid YYYY-MM-DD date."""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def is_strong_password(password: str) -> bool:
    """
    Password must be at least 6 characters, contain one letter and one digit.
    """
    if len(password) < 6:
        return False
    has_letter = any(c.isalpha() for c in password)
    has_digit  = any(c.isdigit() for c in password)
    return has_letter and has_digit


def get_menu_choice(options: list[str]) -> int:
    """
    Displays a numbered menu and returns the user's validated integer choice.
    Keeps asking until a valid option is entered.
    """
    for i, option in enumerate(options, start=1):
        print(f"  [{i}] {option}")
    print()
    while True:
        raw = prompt("Enter choice")
        if raw.isdigit():
            choice = int(raw)
            if 1 <= choice <= len(options):
                return choice
        error(f"Please enter a number between 1 and {len(options)}.")


# ─────────────────────────────────────────────
# Task Table Formatter
# ─────────────────────────────────────────────

def format_task_table(tasks) -> None:
    """Pretty-prints a list of task rows in a table format."""
    if not tasks:
        info("No tasks found.")
        return

    # Column widths
    col_id      = 4
    col_title   = 28
    col_status  = 9
    col_created = 12
    col_due     = 12

    row_fmt = (
        f"  {{:<{col_id}}}  {{:<{col_title}}}  {{:<{col_status}}}"
        f"  {{:<{col_created}}}  {{:<{col_due}}}"
    )

    border = "─" * 76
    print(f"\n  {border}")
    print(row_fmt.format("ID", "TITLE", "STATUS", "CREATED", "DUE DATE"))
    print(f"  {border}")

    for task in tasks:
        task_id   = str(task["id"])
        title     = task["title"][:col_title]            # truncate if too long
        status    = task["status"].upper()
        created   = str(task["created_at"])[:10]
        due       = str(task["due_date"])[:10] if task["due_date"] else "—"

        # Highlight done tasks with a checkmark prefix
        status_display = f"✔ {status}" if status == "DONE" else f"○ {status}"

        print(row_fmt.format(task_id, title, status_display, created, due))

    print(f"  {border}")
    print(f"  Total: {len(tasks)} task(s)\n")