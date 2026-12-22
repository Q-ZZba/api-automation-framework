from __future__ import annotations

from typing import Any

import allure
import pymysql
from pymysql.cursors import DictCursor

from common.logger import get_logger

logger = get_logger("mysql")


class MySQLClient:
    """MySQL 客户端，用于接口后置数据校验。"""

    def __init__(self, host: str, port: int, user: str, password: str, database: str, charset: str = "utf8mb4"):
        self.conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset=charset,
            cursorclass=DictCursor,
            autocommit=True,
        )

    @allure.step("执行 SQL 查询")
    def fetch_one(self, sql: str, args: tuple | list | None = None) -> dict[str, Any] | None:
        logger.info("SQL: %s | args=%s", sql, args)
        with self.conn.cursor() as cursor:
            cursor.execute(sql, args)
            row = cursor.fetchone()
            allure.attach(str(row), name="db_row", attachment_type=allure.attachment_type.TEXT)
            return row

    @allure.step("执行 SQL 更新")
    def execute(self, sql: str, args: tuple | list | None = None) -> int:
        logger.info("SQL: %s | args=%s", sql, args)
        with self.conn.cursor() as cursor:
            affected = cursor.execute(sql, args)
            return affected

    def close(self) -> None:
        if self.conn:
            self.conn.close()
