from __future__ import annotations

import json
from typing import Any

import allure
import requests

from common.logger import get_logger

logger = get_logger("http")


class HttpClient:
    """基于 requests.Session 的轻量封装，统一日志与 Allure 附件。"""

    def __init__(self, base_url: str, timeout: int = 10, headers: dict | None = None):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        if headers:
            self.session.headers.update(headers)

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        json_data: dict | None = None,
        data: Any = None,
        headers: dict | None = None,
        files: Any = None,
    ) -> requests.Response:
        url = path if path.startswith("http") else f"{self.base_url}{path}"
        method = method.upper()

        with allure.step(f"{method} {url}"):
            allure.attach(
                json.dumps(
                    {
                        "method": method,
                        "url": url,
                        "params": params,
                        "json": json_data,
                        "data": data,
                        "headers": headers,
                    },
                    ensure_ascii=False,
                    indent=2,
                    default=str,
                ),
                name="request",
                attachment_type=allure.attachment_type.JSON,
            )

            logger.info(">>> %s %s", method, url)
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                json=json_data,
                data=data,
                headers=headers,
                files=files,
                timeout=self.timeout,
            )

            body_preview = response.text[:2000]
            logger.info("<<< %s | %sms | %s", response.status_code, int(response.elapsed.total_seconds() * 1000), body_preview)
            allure.attach(
                json.dumps(
                    {
                        "status_code": response.status_code,
                        "elapsed_ms": int(response.elapsed.total_seconds() * 1000),
                        "headers": dict(response.headers),
                        "body": _safe_json(response),
                    },
                    ensure_ascii=False,
                    indent=2,
                    default=str,
                ),
                name="response",
                attachment_type=allure.attachment_type.JSON,
            )
            return response

    def close(self) -> None:
        self.session.close()


def _safe_json(response: requests.Response) -> Any:
    try:
        return response.json()
    except Exception:
        return response.text
