
import pytest
import sqlite3


# AUTH-01: Save and retrieve a new user
def test_save_user(db):
    db.save_user("testuser", "pass123")

    user = db.get_user("testuser", "pass123")

    assert user is not None
    assert user[1] == "testuser"


# AUTH-02: Correct login credentials
def test_authentication_valid(db):
    db.save_user("testuser", "pass123")

    result = db.get_user("testuser", "pass123")

    assert result is not None


# AUTH-03: Incorrect password
def test_authentication_wrong_password(db):
    db.save_user("testuser", "pass123")

    result = db.get_user("testuser", "wrongpass")

    assert result is None


# AUTH-04: Nonexistent username
def test_authentication_unknown_user(db):
    result = db.get_user("unknownuser", "pass123")

    assert result is None


# AUTH-05: Existing username
def test_username_exists(db):
    db.save_user("testuser", "pass123")

    assert db.username_exists("testuser") is not None
    assert db.username_exists("unknownuser") is None


# AUTH-06: Duplicate username
def test_duplicate_username(db):
    db.save_user("testuser", "pass123")

    with pytest.raises(sqlite3.IntegrityError):
        db.save_user("testuser", "pass456")
