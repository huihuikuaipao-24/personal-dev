from __future__ import annotations

import pytest

from api_test_framework.src.client import CostCenterClient
from api_test_framework.src.settings import load_settings


@pytest.fixture(scope="session")
def runtime_settings():
    return load_settings()


@pytest.fixture(scope="session")
def api_client(runtime_settings):
    if not runtime_settings.api_key:
        pytest.skip("No COSTCENTER_API_KEY configured. Live API tests are skipped.")
    return CostCenterClient(base_url=runtime_settings.base_url, api_key=runtime_settings.api_key)
