
import pytest


@pytest.fixture
def uid(db):
    db.save_user("categoryuser", "pass123")
    return db.get_user("categoryuser", "pass123")[0]


# CAT-01: Create category
def test_create_category(db, uid):
    db.save_category(uid, "Salary", "income")

    category = db.category_exists(uid, "Salary", "income")

    assert category is not None
    assert category[1] == uid
    assert category[2] == "Salary"
    assert category[3] == "income"


# CAT-02: Retrieve all categories
def test_get_all_categories(db, uid):
    db.save_category(uid, "Salary", "income")
    db.save_category(uid, "Food", "expense")

    categories = db.get_categories(uid)

    assert len(categories) == 2
    assert {c[2] for c in categories} == {"Salary", "Food"}


# CAT-03: Filter categories by type
def test_filter_categories(db, uid):
    db.save_category(uid, "Salary", "income")
    db.save_category(uid, "Food", "expense")

    income = db.get_categories(uid, "income")
    expenses = db.get_categories(uid, "expense")

    assert len(income) == 1
    assert len(expenses) == 1
    assert income[0][2] == "Salary"
    assert expenses[0][2] == "Food"


# CAT-04: Check category existence
def test_category_exists(db, uid):
    db.save_category(uid, "Food", "expense")

    assert db.category_exists(
        uid, "Food", "expense"
    ) is not None

    assert db.category_exists(
        uid, "Unknown", "expense"
    ) is None


# CAT-05: Update category
def test_update_category(db, uid):
    db.save_category(uid, "Food", "expense")

    category = db.category_exists(uid, "Food", "expense")
    cid = category[0]

    db.update_category(cid, "Groceries", "expense")

    updated = db.category_exists(
        uid, "Groceries", "expense"
    )

    assert updated is not None
    assert updated[0] == cid
    assert db.category_exists(
        uid, "Food", "expense"
    ) is None


# CAT-06: Delete category
def test_delete_category(db, uid):
    db.save_category(uid, "Food", "expense")

    category = db.category_exists(uid, "Food", "expense")
    cid = category[0]

    db.delete_category(cid)

    assert db.category_exists(
        uid, "Food", "expense"
    ) is None

    assert db.get_categories(uid) == []


# CAT-07: Default categories
def test_create_default_categories(db, uid):
    db.create_default_categories(uid)

    categories = db.get_categories(uid)
    income = db.get_categories(uid, "income")
    expenses = db.get_categories(uid, "expense")

    assert len(categories) == 12
    assert len(income) == 4
    assert len(expenses) == 8

    assert {c[2] for c in income} == {
        "Salary", "Scholarship",
        "Freelance", "Investment"
    }

    assert {c[2] for c in expenses} == {
        "Food", "Transportation", "Shopping",
        "Entertainment", "Bills", "Healthcare",
        "Education", "Travel"
    }
