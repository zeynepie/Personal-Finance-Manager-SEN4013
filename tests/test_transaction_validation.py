
import pytest
from finance_manager import TransactionValidator, ValidationError


# TR-V01: Valid transaction
def test_valid_transaction():
    result = TransactionValidator.validate(
        "150.50", 1, "2026-12-03", "Salary"
    )
    assert result == (150.50, 1, "2026-12-03", "Salary")


# TR-V02: Empty amount
def test_empty_amount():
    with pytest.raises(ValidationError):
        TransactionValidator.validate(
            "", 1, "2026-12-03", "Salary"
        )


# TR-V03: Empty category
def test_empty_category():
    with pytest.raises(ValidationError):
        TransactionValidator.validate(
            "150", "", "2026-12-03", "Salary"
        )


# TR-V04: Empty date
def test_empty_date():
    with pytest.raises(ValidationError):
        TransactionValidator.validate(
            "150", 1, "", "Salary"
        )


# TR-V05: Non-numeric amount
def test_non_numeric_amount():
    with pytest.raises(
        ValidationError,
        match="Amount must be a valid number."
    ):
        TransactionValidator.validate(
            "abc", 1, "2026-12-03", "Salary"
        )


# TR-V06: Negative amount
def test_negative_amount():
    with pytest.raises(ValidationError):
        TransactionValidator.validate(
            "-0.01", 1, "2026-12-03", "Salary"
        )


# TR-V07: Zero amount
def test_zero_amount():
    with pytest.raises(ValidationError):
        TransactionValidator.validate(
            "0", 1, "2026-12-03", "Salary"
        )


# TR-V08: Small positive amount
def test_small_positive_amount():
    result = TransactionValidator.validate(
        "0.01", 1, "2026-12-03", "Salary"
    )
    assert result[0] == 0.01


# TR-V09: Invalid category ID
def test_invalid_category_id():
    with pytest.raises(
        ValidationError,
        match="Category must be selected."
    ):
        TransactionValidator.validate(
            "150", "abc", "2026-12-03", "Salary"
        )


# TR-V10: Invalid date format
def test_invalid_date_format():
    with pytest.raises(ValidationError):
        TransactionValidator.validate(
            "150", 1, "03/12/2026", "Salary"
        )


# TR-V11: Nonexistent calendar date
def test_nonexistent_date():
    with pytest.raises(ValidationError):
        TransactionValidator.validate(
            "150", 1, "2026-02-30", "Salary"
        )


# TR-V12: Optional description
def test_empty_description():
    result = TransactionValidator.validate(
        "150", 1, "2026-12-03", ""
    )
    assert result == (150.0, 1, "2026-12-03", "")


# TR-V13: Input normalization
def test_transaction_trim_whitespace():
    result = TransactionValidator.validate(
        " 150.50 ", " 1 ", " 2026-12-03 ", " Salary "
    )
    assert result == (150.50, 1, "2026-12-03", "Salary")


# TR-V14: NaN amount
def test_nan_amount():
    with pytest.raises(ValidationError):
        TransactionValidator.validate(
            "NaN", 1, "2026-12-03", "Salary"
        )


# TR-V15: Infinite amount
def test_infinite_amount():
    with pytest.raises(ValidationError):
        TransactionValidator.validate(
            "inf", 1, "2026-12-03", "Salary"
        )
