
import pytest
from finance_manager import CategoryValidator, ValidationError


# CAT-V01: Valid income category
def test_valid_income_category():
    result = CategoryValidator.validate("Salary", "income")
    assert result == ("Salary", "income")


# CAT-V02: Valid expense category
def test_valid_expense_category():
    result = CategoryValidator.validate("Food", "expense")
    assert result == ("Food", "expense")


# CAT-V03: Empty category name
def test_empty_category_name():
    with pytest.raises(
        ValidationError,
        match="Category name cannot be empty."
    ):
        CategoryValidator.validate("", "income")


# CAT-V04: Empty category type
def test_empty_category_type():
    with pytest.raises(
        ValidationError,
        match="Category type must be selected."
    ):
        CategoryValidator.validate("Food", "")


# CAT-V05: Invalid category type
def test_invalid_category_type():
    with pytest.raises(
        ValidationError,
        match="Category type must be income or expense."
    ):
        CategoryValidator.validate("Food", "invalid")


# CAT-V06: Input normalization
def test_category_trim_whitespace():
    result = CategoryValidator.validate(
        "  Food  ", " expense "
    )
    assert result == ("Food", "expense")
