import pytest
from unittest.mock import Mock, patch
from login import FinanceApp


@pytest.fixture
def app():
    app = FinanceApp.__new__(FinanceApp)
    app.current_user = None
    return app


@pytest.mark.parametrize("screen", [
    "show_add_income_window",
    "show_add_expense_window",
    "show_category_window",
    "show_reports_window"
])
def test_authenticated_access(app, screen):
    app.current_user = (1, "testuser", "testpassword")

    target = Mock()
    setattr(app, screen, target)

    with patch("login.messagebox.showerror") as error:
        app.require_login(getattr(app, screen))

        target.assert_called_once()
        error.assert_not_called()


@pytest.mark.parametrize("screen", [
    "show_add_income_window",
    "show_add_expense_window",
    "show_category_window",
    "show_reports_window"
])
def test_unauthenticated_access(app, screen):
    app.current_user = None

    target = Mock()
    setattr(app, screen, target)

    with patch("login.messagebox.showerror") as error:
        app.require_login(getattr(app, screen))

        target.assert_not_called()
        error.assert_called_once_with(
            "Error",
            "Please login first."
        )