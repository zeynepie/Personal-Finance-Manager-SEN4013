
import pytest
from finance_manager import FinanceDatabase


@pytest.fixture
def db(tmp_path):
    database_path = tmp_path / "test_finance.db"

    database = FinanceDatabase(str(database_path))
    database.create_tables()

    return database
