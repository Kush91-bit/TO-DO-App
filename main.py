"""
main.py - Entry point for the multi-user CLI To-Do application.

Run:
    python main.py
"""

import sys
from db import initialize_db
from auth import login, sign_up, delete_account
from operations import (
    add_task,
    view_tasks,
    mark_task_done,
    delete_task,
    search_tasks,
    reset_all_tasks,
)
from utils import header, divider, info, get_menu_choice, clear_line


# ─────────────────────────────────────────────
# Auth Menu
# ─────────────────────────────────────────────

def auth_menu() -> dict | None:
    """
    Shows the login / signup menu.
    Returns the logged-in user dict, or None to exit.
    """
    while True:
        header("📝  To-Do App  —  Multi-User")
        choice = get_menu_choice(["Login", "Sign Up", "Exit"])

        if choice == 1:
            user = login()
            if user is None:
                # Exceeded login attempts
                sys.exit(0)
            return user

        elif choice == 2:
            sign_up()
            # After signup, loop back so user can log in

        elif choice == 3:
            info("Goodbye! 👋")
            sys.exit(0)


# ─────────────────────────────────────────────
# Main Menu (after login)
# ─────────────────────────────────────────────

MAIN_MENU_OPTIONS = [
    "Add Task",
    "View All Tasks",
    "Mark Task as Done",
    "Delete Task",
    "Search Tasks",
    "Reset All Tasks",
    "Delete Account",
    "Logout",
]


def main_menu(user: dict) -> bool:
    """
    Shows the main task-management menu for the logged-in user.
    Returns False when the user logs out (to return to auth menu).
    Returns True when account is deleted (to exit the app).
    """
    user_id   = user["id"]
    username  = user["username"]

    while True:
        clear_line()
        header(f"Hello, {username}  |  Main Menu")
        choice = get_menu_choice(MAIN_MENU_OPTIONS)

        if choice == 1:
            add_task(user_id)

        elif choice == 2:
            view_tasks(user_id)

        elif choice == 3:
            mark_task_done(user_id)

        elif choice == 4:
            delete_task(user_id)

        elif choice == 5:
            search_tasks(user_id)

        elif choice == 6:
            reset_all_tasks(user_id)

        elif choice == 7:
            deleted = delete_account(user_id)
            if deleted:
                return True   # account gone → exit app
            # if password was wrong, stay in menu

        elif choice == 8:
            info(f"Logged out. See you soon, {username}! 👋")
            return False   # go back to auth menu

        # Pause so user can read the output before the menu redraws
        input("\n  Press Enter to continue...")


# ─────────────────────────────────────────────
# Application Loop
# ─────────────────────────────────────────────

def run():
    initialize_db()

    while True:
        user = auth_menu()
        if user is None:
            break

        should_exit = main_menu(user)
        if should_exit:
            info("Your account has been deleted. Goodbye!")
            break


if __name__ == "__main__":
    run()