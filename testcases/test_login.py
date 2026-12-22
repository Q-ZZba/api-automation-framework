import allure
import pytest

from common.yaml_util import case_ids, load_cases
from testcases.case_runner import run_api_case

CASES = load_cases("data/cases/login.yaml")


@allure.epic("接口自动化")
@allure.feature("登录模块")
@pytest.mark.parametrize("case", CASES, ids=case_ids(CASES))
def test_login(http_client, login_token, db, case):
    run_api_case(http_client, login_token, db, case)
