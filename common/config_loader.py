from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv

from common.yaml_util import read_yaml

load_dotenv()


def get_env_name() -> str:
    return os.getenv("ENV", "test").strip().lower()


def load_config(env: str | None = None) -> dict[str, Any]:
    env_name = env or get_env_name()
    config = read_yaml(f"config/env/{env_name}.yaml")

    # 环境变量优先，方便 CI / 本地覆盖
    config["base_url"] = os.getenv("BASE_URL", config.get("base_url"))
    mysql = config.setdefault("mysql", {})
    mysql["host"] = os.getenv("MYSQL_HOST", mysql.get("host"))
    mysql["port"] = int(os.getenv("MYSQL_PORT", mysql.get("port", 3306)))
    mysql["user"] = os.getenv("MYSQL_USER", mysql.get("user"))
    mysql["password"] = os.getenv("MYSQL_PASSWORD", mysql.get("password"))
    mysql["database"] = os.getenv("MYSQL_DB", mysql.get("database"))
    return config
