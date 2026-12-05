
import pytest


@pytest.fixture
def report_data(db):
    db.save_user("reportuser", "pass123")
    uid = db.get_user("reportuser", "pass123")[0]

    db.save_category(uid, "Salary", "income")
    db.save_category(uid, "Food", "expense")
    db.save_category(uid, "Transportation", "expense")

    salary_cid = db.category_exists(
        uid, "Salary", "income"
    )[0]

    food_cid = db.category_exists(
        uid, "Food", "expense"
    )[0]

    transport_cid = db.category_exists(
        uid, "Transportation", "expense"
    )[0]

    db.save_income(
        uid, salary_cid, 2000.0, "2026-11-01", "Salary"
    )

    db.save_income(
        uid, salary_cid, 3000.0, "2026-12-01", "Salary"
    )

    db.save_income(
        uid, salary_cid, 500.0, "2026-12-05", "Bonus"
    )

    db.save_expense(
        uid, food_cid, 200.0, "2026-11-10", "Food"
    )

    db.save_expense(
        uid, food_cid, 300.0, "2026-12-10", "Food"
    )

    db.save_expense(
        uid, transport_cid, 100.0,
        "2026-12-15", "Transportation"
    )

    return uid


# REP-01: Total income
def test_total_income(db, report_data):
    assert db.get_total_income(report_data) == 5500.0


# REP-02: Total expenses
def test_total_expenses(db, report_data):
    assert db.get_total_expenses(report_data) == 600.0


# REP-03: Balance calculation
def test_balance(db, report_data):
    assert db.get_balance(report_data) == 4900.0


# REP-04: Expenses grouped by category
def test_expenses_by_category(db, report_data):
    result = dict(
        db.get_expense_by_category(report_data)
    )

    assert result == {
        "Food": 500.0,
        "Transportation": 100.0
    }


# REP-05: Monthly income and expenses
def test_monthly_income_expense(db, report_data):
    income, expenses = db.get_monthly_income_expense(
        report_data
    )

    assert dict(income) == {
        "2026-11": 2000.0,
        "2026-12": 3500.0
    }

    assert dict(expenses) == {
        "2026-11": 200.0,
        "2026-12": 400.0
    }


# REP-06: Reports without transactions
def test_empty_reports(db):
    db.save_user("emptyuser", "pass123")
    uid = db.get_user("emptyuser", "pass123")[0]

    assert db.get_total_income(uid) == 0
    assert db.get_total_expenses(uid) == 0
    assert db.get_balance(uid) == 0
    assert db.get_expense_by_category(uid) == []
    assert db.get_monthly_income_expense(uid) == ([], [])
