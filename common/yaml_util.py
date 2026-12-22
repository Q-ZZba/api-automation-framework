from __future__ import annotations

import os
from typing import Any

import yaml

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_yaml(relative_path: str) -> Any:
    """读取项目内 YAML 文件，relative_path 相对项目根目录。"""
    full_path = os.path.join(PROJECT_ROOT, relative_path)
    if not os.path.exists(full_path):
        raise FileNotFoundError(f"YAML 文件不存在: {full_path}")
    with open(full_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_cases(relative_path: str) -> list[dict]:
    """加载用例文件，统一返回 list[dict]。"""
    data = read_yaml(relative_path) or {}
    cases = data.get("cases", data if isinstance(data, list) else [])
    if not isinstance(cases, list):
        raise ValueError(f"用例格式错误，期望 list，实际: {type(cases)}")
    return cases


def case_ids(cases: list[dict]) -> list[str]:
    return [str(case.get("case_id", f"case_{i}")) for i, case in enumerate(cases)]
