from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError


@dataclass
class ApiResponse:
    status_code: int
    text: str

    def json(self) -> Any:
        return json.loads(self.text)


@dataclass
class CostCenterClient:
    base_url: str
    api_key: str
    timeout_s: int = 15

    def _headers(self) -> dict[str, str]:
        return {
            "x-api-key": self.api_key,
            "accept": "application/json",
        }

    def _get(self, query: dict[str, str]) -> ApiResponse:
        url = f"{self.base_url}?{urlencode(query)}"
        req = Request(url=url, headers=self._headers(), method="GET")
        try:
            with urlopen(req, timeout=self.timeout_s) as response:
                body = response.read().decode("utf-8")
                return ApiResponse(status_code=response.getcode(), text=body)
        except HTTPError as exc:
            body = exc.read().decode("utf-8")
            return ApiResponse(status_code=exc.code, text=body)

    def get_by_login_id(self, login_id: str) -> ApiResponse:
        return self._get({"loginID": login_id})

    def get_by_email(self, email: str) -> ApiResponse:
        return self._get({"email": email})
