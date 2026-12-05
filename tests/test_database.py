
import pytest
import sqlite3


# DB-01: Retrieve all users
def test_get_all_users(db):
    db.save_user("alice", "pass123")
    db.save_user("bob", "pass123")

    users = db.get_all_users()
    usernames = [user[1] for user in users]

    assert usernames == ["alice", "bob"]


# DB-02: Delete user
def test_delete_user(db):
    db.save_user("alice", "pass123")
    uid = db.get_user("alice", "pass123")[0]

    db.delete_user(uid)

    assert db.get_user("alice", "pass123") is None
    assert not db.username_exists("alice")


# DB-03: Delete associated records
def test_delete_user_related_records(db):
    db.save_user("alice", "pass123")
    uid = db.get_user("alice", "pass123")[0]

    db.save_category(uid, "Salary", "income")
    db.save_category(uid, "Food", "expense")

    income_cid = db.category_exists(
        uid, "Salary", "income"
    )[0]

    expense_cid = db.category_exists(
        uid, "Food", "expense"
    )[0]

    db.save_income(
        uid, income_cid, 1000.0,
        "2026-12-01", "Salary"
    )

    db.save_expense(
        uid, expense_cid, 100.0,
        "2026-12-02", "Food"
    )

    db.delete_user(uid)

    assert db.get_categories(uid) == []
    assert db.get_income(uid) == []
    assert db.get_expenses(uid) == []
    assert db.get_user("alice", "pass123") is None


# DB-04: User data isolation
def test_user_data_isolation(db):
    db.save_user("alice", "pass123")
    db.save_user("bob", "pass123")

    alice_uid = db.get_user("alice", "pass123")[0]
    bob_uid = db.get_user("bob", "pass123")[0]

    db.save_category(alice_uid, "Salary", "income")
    db.save_category(bob_uid, "Freelance", "income")

    alice_cid = db.category_exists(
        alice_uid, "Salary", "income"
    )[0]

    bob_cid = db.category_exists(
        bob_uid, "Freelance", "income"
    )[0]

    db.save_income(
        alice_uid, alice_cid, 1000.0,
        "2026-12-01", "Salary"
    )

    db.save_income(
        bob_uid, bob_cid, 2000.0,
        "2026-12-01", "Freelance"
    )

    assert len(db.get_income(alice_uid)) == 1
    assert len(db.get_income(bob_uid)) == 1

    assert db.get_total_income(alice_uid) == 1000.0
    assert db.get_total_income(bob_uid) == 2000.0

    assert len(db.get_categories(alice_uid)) == 1
    assert len(db.get_categories(bob_uid)) == 1


# DB-05: Foreign key integrity
def test_foreign_key_integrity(db):
    nonexistent_uid = 999999

    with pytest.raises(sqlite3.IntegrityError):
        db.save_category(
            nonexistent_uid,
            "Invalid Category",
            "expense"
        )


def test_database_connection_closed(db, monkeypatch):
    connection = db.get_connection()

    monkeypatch.setattr(
        db, "get_connection", lambda: connection
    )

    db.get_all_users()

    try:
        with pytest.raises(sqlite3.ProgrammingError):
            connection.execute("SELECT 1")
    finally:
        connection.close()