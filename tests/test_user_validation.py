
import pytest
from finance_manager import UserValidator, ValidationError


# REG-01: Valid registration
def test_register_valid():
    result = UserValidator.validate_register(
        "testuser", "pass123", "pass123"
    )
    assert result == ("testuser", "pass123")


# REG-02: Empty username
def test_register_empty_username():
    with pytest.raises(ValidationError):
        UserValidator.validate_register(
            "", "pass123", "pass123"
        )


# REG-06: Password below minimum length
def test_register_password_below_boundary():
    with pytest.raises(
        ValidationError,
        match="Password must be at least 6 characters."
    ):
        UserValidator.validate_register(
            "testuser", "12345", "12345"
        )


# REG-07: Password at minimum length
def test_register_password_at_boundary():
    result = UserValidator.validate_register(
        "testuser", "123456", "123456"
    )
    assert result == ("testuser", "123456")


# REG-08: Password above minimum length
def test_register_password_above_boundary():
    result = UserValidator.validate_register(
        "testuser", "1234567", "1234567"
    )
    assert result == ("testuser", "1234567")


# REG-03: Empty password
def test_register_empty_password():
    with pytest.raises(ValidationError):
        UserValidator.validate_register(
            "testuser", "", "pass123"
        )


# REG-04: Empty confirmation
def test_register_empty_confirmation():
    with pytest.raises(ValidationError):
        UserValidator.validate_register(
            "testuser", "pass123", ""
        )


# REG-05: Password mismatch
def test_register_password_mismatch():
    with pytest.raises(
        ValidationError,
        match="Passwords do not match."
    ):
        UserValidator.validate_register(
            "testuser", "pass123", "pass456"
        )


# REG-09: Whitespace-only username
def test_register_whitespace_username():
    with pytest.raises(ValidationError):
        UserValidator.validate_register(
            "   ", "pass123", "pass123"
        )


# REG-10: Input normalization
def test_register_trim_whitespace():
    result = UserValidator.validate_register(
        "  testuser  ", "  pass123  ", "  pass123  "
    )
    assert result == ("testuser", "pass123")


# LOGIN-01: Valid login input
def test_login_valid():
    result = UserValidator.validate_login(
        "testuser", "pass123"
    )
    assert result == ("testuser", "pass123")


# LOGIN-02: Empty username
def test_login_empty_username():
    with pytest.raises(ValidationError):
        UserValidator.validate_login("", "pass123")


# LOGIN-03: Empty password
def test_login_empty_password():
    with pytest.raises(ValidationError):
        UserValidator.validate_login("testuser", "")


# LOGIN-04: Whitespace-only input
def test_login_whitespace_input():
    with pytest.raises(ValidationError):
        UserValidator.validate_login("   ", "   ")


# LOGIN-05: Input normalization
def test_login_trim_whitespace():
    result = UserValidator.validate_login(
        "  testuser  ", "  pass123  "
    )
    assert result == ("testuser", "pass123")
