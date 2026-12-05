
import pytest


@pytest.fixture
def transaction_data(db):
    db.save_user("transactionuser", "pass123")
    uid = db.get_user("transactionuser", "pass123")[0]

    db.save_category(uid, "Salary", "income")
    db.save_category(uid, "Food", "expense")

    income_cid = db.category_exists(
        uid, "Salary", "income"
    )[0]

    expense_cid = db.category_exists(
        uid, "Food", "expense"
    )[0]

    return uid, income_cid, expense_cid


# INC-01: Create income
def test_create_income(db, transaction_data):
    uid, cid, _ = transaction_data

    db.save_income(uid, cid, 1500.0, "2026-12-01", "Salary")

    records = db.get_income(uid)

    assert len(records) == 1
    assert records[0][1:] == (
        "Salary", 1500.0, "2026-12-01", "Salary"
    )


# INC-02: Retrieve multiple incomes
def test_get_multiple_incomes(db, transaction_data):
    uid, cid, _ = transaction_data

    db.save_income(uid, cid, 1500.0, "2026-12-01", "Salary")
    db.save_income(uid, cid, 500.0, "2026-12-02", "Bonus")

    records = db.get_income(uid)

    assert len(records) == 2
    assert {r[2] for r in records} == {1500.0, 500.0}


# INC-03: Update income
def test_update_income(db, transaction_data):
    uid, cid, _ = transaction_data

    db.save_income(uid, cid, 1500.0, "2026-12-01", "Salary")

    iid = db.get_income(uid)[0][0]

    db.update_income(
        iid, cid, 2000.0, "2026-12-02", "Updated salary"
    )

    records = db.get_income(uid)

    assert len(records) == 1
    assert records[0] == (
        iid, "Salary", 2000.0,
        "2026-12-02", "Updated salary"
    )


# INC-04: Delete income
def test_delete_income(db, transaction_data):
    uid, cid, _ = transaction_data

    db.save_income(uid, cid, 1500.0, "2026-12-01", "Salary")

    iid = db.get_income(uid)[0][0]
    db.delete_income(iid)

    assert db.get_income(uid) == []


# INC-05: Empty income list
def test_empty_income_list(db, transaction_data):
    uid, _, _ = transaction_data

    assert db.get_income(uid) == []


# EXP-01: Create expense
def test_create_expense(db, transaction_data):
    uid, _, cid = transaction_data

    db.save_expense(uid, cid, 250.0, "2026-12-01", "Lunch")

    records = db.get_expenses(uid)

    assert len(records) == 1
    assert records[0][1:] == (
        "Food", 250.0, "2026-12-01", "Lunch"
    )


# EXP-02: Retrieve multiple expenses
def test_get_multiple_expenses(db, transaction_data):
    uid, _, cid = transaction_data

    db.save_expense(uid, cid, 250.0, "2026-12-01", "Lunch")
    db.save_expense(uid, cid, 100.0, "2026-12-02", "Coffee")

    records = db.get_expenses(uid)

    assert len(records) == 2
    assert {r[2] for r in records} == {250.0, 100.0}


# EXP-03: Update expense
def test_update_expense(db, transaction_data):
    uid, _, cid = transaction_data

    db.save_expense(uid, cid, 250.0, "2026-12-01", "Lunch")

    eid = db.get_expenses(uid)[0][0]

    db.update_expense(
        eid, cid, 300.0, "2026-12-02", "Updated lunch"
    )

    records = db.get_expenses(uid)

    assert len(records) == 1
    assert records[0] == (
        eid, "Food", 300.0,
        "2026-12-02", "Updated lunch"
    )


# EXP-04: Delete expense
def test_delete_expense(db, transaction_data):
    uid, _, cid = transaction_data

    db.save_expense(uid, cid, 250.0, "2026-12-01", "Lunch")

    eid = db.get_expenses(uid)[0][0]
    db.delete_expense(eid)

    assert db.get_expenses(uid) == []


# EXP-05: Empty expense list
def test_empty_expense_list(db, transaction_data):
    uid, _, _ = transaction_data

    assert db.get_expenses(uid) == []
