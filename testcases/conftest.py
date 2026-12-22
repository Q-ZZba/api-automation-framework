from __future__ import annotations

import allure
import pytest

from common.assert_util import AssertUtil
from common.config_loader import load_config
from common.logger import get_logger
from common.mysql_util import MySQLClient
from common.request_client import HttpClient

logger = get_logger("conftest")


@pytest.fixture(scope="session")
def config():
    return load_config()


@pytest.fixture(scope="session")
def http_client(config):
    client = HttpClient(
        base_url=config["base_url"],
        timeout=config.get("timeout", 10),
        headers=config.get("headers"),
    )
    yield client
    client.close()


@pytest.fixture(scope="session")
def db(config):
    """MySQL 可选：连不上时返回 None，仅 db_check 用例会 skip。"""
    mysql_cfg = config["mysql"]
    client = None
    try:
        client = MySQLClient(**mysql_cfg)
        client.fetch_one("SELECT 1 AS ok")
        logger.info("MySQL 连接成功")
        yield client
    except Exception as exc:  # noqa: BLE001
        logger.warning("MySQL 不可用: %s", exc)
        yield None
    finally:
        if client:
            client.close()


@pytest.fixture
def login_token(http_client):
    def _login(username: str, password: str) -> str:
        resp = http_client.request(
            "POST",
            "/api/login",
            json_data={"username": username, "password": password},
        )
        AssertUtil.eq_status(resp, 200)
        token = resp.json()["data"]["token"]
        allure.attach(token, name="token", attachment_type=allure.attachment_type.TEXT)
        return token

    return _login


def pytest_collection_modifyitems(config, items):
    for item in items:
        case = None
        if hasattr(item, "callspec"):
            case = item.callspec.params.get("case")
        if isinstance(case, dict):
            if case.get("title"):
                item._nodeid = f"{item.nodeid}::{case['title']}"
            mark_name = case.get("mark")
            if mark_name:
                item.add_marker(getattr(pytest.mark, mark_name))
            if case.get("db_check"):
                item.add_marker(pytest.mark.mysql)
