from __future__ import annotations

import os
from pathlib import Path

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel


ROOT_DIR = Path(__file__).resolve().parents[1]
CONFIG_FILE = ROOT_DIR / "config" / "environments.yaml"


class RuntimeSettings(BaseModel):
    environment: str
    base_url: str
    api_key: str | None
    test_login_id: str | None
    test_email: str | None
    not_found_login_id: str
    not_found_email: str



def load_settings() -> RuntimeSettings:
    load_dotenv(ROOT_DIR / ".env", override=False)

    env_name = os.getenv("COSTCENTER_ENV", "dev").lower()
    config_data = yaml.safe_load(CONFIG_FILE.read_text(encoding="utf-8"))

    if env_name not in config_data:
        raise ValueError(f"Unsupported COSTCENTER_ENV: {env_name}")

    base_url = os.getenv("COSTCENTER_BASE_URL") or config_data[env_name]["base_url"]

    return RuntimeSettings(
        environment=env_name,
        base_url=base_url.rstrip("/"),
        api_key=os.getenv("COSTCENTER_API_KEY"),
        test_login_id=os.getenv("COSTCENTER_TEST_LOGIN_ID"),
        test_email=os.getenv("COSTCENTER_TEST_EMAIL"),
        not_found_login_id=os.getenv("COSTCENTER_NOT_FOUND_LOGIN_ID", "non-existing-user"),
        not_found_email=os.getenv("COSTCENTER_NOT_FOUND_EMAIL", "non-existing.user@example.com"),
    )
