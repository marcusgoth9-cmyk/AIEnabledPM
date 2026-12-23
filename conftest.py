import pytest
from battery_charger_api import load_library

@pytest.fixture(scope="session")
def lib():
    return load_library()


