from __future__ import annotations

from typing import Any

import allure
from jsonpath_ng import parse


class AssertUtil:
    """接口断言工具：状态码 / 字段 / JSONPath / 包含关系。"""

    @staticmethod
    @allure.step("断言状态码")
    def eq_status(response, expected: int) -> None:
        actual = response.status_code
        assert actual == expected, f"status_code 期望 {expected}，实际 {actual}"

    @staticmethod
    @allure.step("断言响应体字段")
    def eq_json(response, expected: dict) -> None:
        body = response.json()
        for key, value in expected.items():
            assert key in body, f"响应缺少字段: {key}"
            assert body[key] == value, f"字段 {key} 期望 {value!r}，实际 {body[key]!r}"

    @staticmethod
    @allure.step("断言 JSONPath")
    def eq_jsonpath(response, expression: str, expected: Any) -> None:
        body = response.json()
        matches = [m.value for m in parse(expression).find(body)]
        assert matches, f"JSONPath 无匹配: {expression}"
        assert matches[0] == expected, f"{expression} 期望 {expected!r}，实际 {matches[0]!r}"

    @staticmethod
    @allure.step("断言包含文本")
    def contains_text(response, text: str) -> None:
        assert text in response.text, f"响应未包含: {text}"

    @staticmethod
    @allure.step("断言数据库记录")
    def eq_db_row(actual_row: dict | None, expected: dict) -> None:
        assert actual_row is not None, "数据库未查到记录"
        for key, value in expected.items():
            assert key in actual_row, f"数据库缺少字段: {key}"
            assert actual_row[key] == value, (
                f"DB.{key} 期望 {value!r}，实际 {actual_row[key]!r}"
            )
