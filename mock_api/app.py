"""本地可运行的 Mock API，便于面试演示与 CI 自测。"""

from __future__ import annotations

import os
import uuid
from datetime import datetime

import pymysql
from flask import Flask, jsonify, request
from pymysql.cursors import DictCursor

app = Flask(__name__)

USERS = {
    "admin": {"password": "Admin@123", "role": "admin", "user_id": 1},
    "tester": {"password": "Test@123", "role": "tester", "user_id": 2},
}
TOKENS: dict[str, dict] = {}
ORDERS: dict[str, dict] = {}


def mysql_enabled() -> bool:
    return os.getenv("MYSQL_ENABLE", "1") == "1"


def get_conn():
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", "root123"),
        database=os.getenv("MYSQL_DB", "api_test"),
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=True,
    )


def upsert_user(username: str, role: str, user_id: int) -> None:
    if not mysql_enabled():
        return
    try:
        with get_conn() as conn, conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO users (id, username, role, status)
                VALUES (%s, %s, %s, 1)
                ON DUPLICATE KEY UPDATE role=VALUES(role), status=1
                """,
                (user_id, username, role),
            )
    except Exception as exc:  # noqa: BLE001 - mock 服务降级，不阻断接口
        app.logger.warning("MySQL upsert user failed: %s", exc)


def insert_order(order: dict) -> None:
    if not mysql_enabled():
        return
    try:
        with get_conn() as conn, conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO orders (order_id, user_id, product_name, amount, status, created_at)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE status=VALUES(status)
                """,
                (
                    order["order_id"],
                    order["user_id"],
                    order["product_name"],
                    order["amount"],
                    order["status"],
                    order["created_at"],
                ),
            )
    except Exception as exc:  # noqa: BLE001
        app.logger.warning("MySQL insert order failed: %s", exc)


def auth_user():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    token = auth.removeprefix("Bearer ").strip()
    return TOKENS.get(token)


@app.get("/health")
def health():
    return jsonify({"code": 0, "msg": "ok", "data": {"service": "mock-api"}})


@app.post("/api/login")
def login():
    payload = request.get_json(silent=True) or {}
    username = payload.get("username")
    password = payload.get("password")
    user = USERS.get(username)
    if not user or user["password"] != password:
        return jsonify({"code": 1001, "msg": "用户名或密码错误", "data": None}), 401

    token = uuid.uuid4().hex
    TOKENS[token] = {"username": username, **user}
    upsert_user(username, user["role"], user["user_id"])
    return jsonify(
        {
            "code": 0,
            "msg": "login success",
            "data": {
                "token": token,
                "user_id": user["user_id"],
                "username": username,
                "role": user["role"],
            },
        }
    )


@app.get("/api/user/profile")
def profile():
    user = auth_user()
    if not user:
        return jsonify({"code": 1002, "msg": "未登录或 token 无效", "data": None}), 401
    return jsonify(
        {
            "code": 0,
            "msg": "ok",
            "data": {
                "user_id": user["user_id"],
                "username": user["username"],
                "role": user["role"],
            },
        }
    )


@app.post("/api/orders")
def create_order():
    user = auth_user()
    if not user:
        return jsonify({"code": 1002, "msg": "未登录或 token 无效", "data": None}), 401

    payload = request.get_json(silent=True) or {}
    product_name = payload.get("product_name")
    amount = payload.get("amount")
    if not product_name or amount is None:
        return jsonify({"code": 1003, "msg": "参数错误", "data": None}), 400

    order_id = f"ORD{uuid.uuid4().hex[:10].upper()}"
    order = {
        "order_id": order_id,
        "user_id": user["user_id"],
        "product_name": product_name,
        "amount": amount,
        "status": "created",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    ORDERS[order_id] = order
    insert_order(order)
    return jsonify({"code": 0, "msg": "order created", "data": order}), 201


@app.get("/api/orders/<order_id>")
def get_order(order_id: str):
    user = auth_user()
    if not user:
        return jsonify({"code": 1002, "msg": "未登录或 token 无效", "data": None}), 401
    order = ORDERS.get(order_id)
    if not order:
        return jsonify({"code": 1004, "msg": "订单不存在", "data": None}), 404
    return jsonify({"code": 0, "msg": "ok", "data": order})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
