from __future__ import annotations

from typing import Any

import allure

from common.assert_util import AssertUtil


def run_api_case(http_client, login_token, db, case: dict[str, Any]) -> None:
    allure.dynamic.title(case.get("title", case.get("case_id", "untitled")))
    mark = case.get("mark")
    if mark:
        allure.dynamic.tag(mark)
        allure.dynamic.feature(mark)

    headers = {}
    if case.get("need_login"):
        login = case.get("login") or {}
        token = login_token(login["username"], login["password"])
        headers["Authorization"] = f"Bearer {token}"

    req = case["request"]
    response = http_client.request(
        method=req["method"],
        path=req["path"],
        params=req.get("params"),
        json_data=req.get("json"),
        data=req.get("data"),
        headers=headers or None,
    )

    expect = case.get("expect", {})
    if "status_code" in expect:
        AssertUtil.eq_status(response, expect["status_code"])
    if "json" in expect:
        AssertUtil.eq_json(response, expect["json"])
    for expr, value in (expect.get("jsonpath") or {}).items():
        AssertUtil.eq_jsonpath(response, expr, value)
    for text in expect.get("contains") or []:
        AssertUtil.contains_text(response, text)

    db_check = case.get("db_check")
    if db_check:
        if db is None:
            # 接口断言已通过；无 MySQL 时跳过 DB 校验，避免本地演示整条失败/跳过
            allure.attach(
                "MySQL 不可用，已跳过 db_check",
                name="db_check_skipped",
                attachment_type=allure.attachment_type.TEXT,
            )
            return
        sql = db_check["sql"]
        if db_check.get("use_response_order_id"):
            order_id = response.json()["data"]["order_id"]
            args = [order_id]
        else:
            args = db_check.get("args")
        row = db.fetch_one(sql, args)
        AssertUtil.eq_db_row(row, db_check["expect"])
