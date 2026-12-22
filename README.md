# API Automation Framework

面向求职的接口自动化演示项目：**Python + requests + pytest + YAML 数据驱动 + Allure + MySQL 校验 + JMeter + GitHub Actions**。

项目自带 Mock API，本地 / CI 均可独立运行，不依赖外部业务系统。

## 技术栈

| 能力 | 实现 |
|------|------|
| 接口请求 | `requests.Session` 封装 |
| 测试框架 | `pytest` + 参数化 |
| 用例数据 | YAML 数据驱动 |
| 报告 | Allure（步骤 / 附件 / Feature） |
| 数据库校验 | PyMySQL 查询断言 |
| 性能脚本 | JMeter `.jmx` 非 GUI 压测 |
| CI | GitHub Actions（MySQL Service + pytest + Allure + JMeter） |

## 目录结构

```text
api-automation-framework/
├── .github/workflows/ci.yml   # CI 流水线
├── common/                    # 请求、断言、YAML、MySQL、日志
├── config/env/                # 多环境配置
├── data/cases/                # YAML 用例
├── testcases/                 # pytest 用例入口
├── mock_api/                  # 本地 Mock 服务
├── sql/init.sql               # MySQL 初始化
├── jmeter/login_stress.jmx    # 登录压测脚本
├── reports/                   # Allure 结果/报告
├── scripts/                   # Windows 快捷脚本
├── pytest.ini
└── requirements.txt
```

## 快速开始（Windows）

### 1. 创建虚拟环境并安装依赖

```powershell
cd C:\Users\alan\api-automation-framework
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

### 2. 启动 Mock API

另开一个终端：

```powershell
# 无 MySQL 也可先跑通接口（数据库校验用例会 skip）
$env:MYSQL_ENABLE="0"
python mock_api/app.py
```

若本机有 MySQL，可先执行 `sql/init.sql`，再设 `MYSQL_ENABLE=1`。

### 3. 执行自动化用例

```powershell
pytest
# 或只跑冒烟
pytest -m smoke
```

### 4. 生成 Allure 报告

需先安装 [Allure Commandline](https://docs.qameta.io/allure/#_installing_a_commandline)。

```powershell
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report
```

### 5. 运行 JMeter（可选）

```powershell
# 确保 Mock API 已启动
jmeter -n -t jmeter/login_stress.jmx -l jmeter/results/login.jtl -j jmeter/results/jmeter.log
```

## YAML 用例示例

```yaml
cases:
  - case_id: login_success_admin
    title: 管理员登录成功
    mark: smoke
    request:
      method: POST
      path: /api/login
      json:
        username: admin
        password: Admin@123
    expect:
      status_code: 200
      json:
        code: 0
      jsonpath:
        $.data.username: admin
    db_check:
      sql: SELECT username, role, status FROM users WHERE username=%s
      args: [admin]
      expect:
        username: admin
        role: admin
        status: 1
```

新增业务时通常只需：

1. 在 `data/cases/` 增加 YAML  
2. 在 `testcases/` 增加一个 `parametrize` 入口文件  

## MySQL 校验说明

- 接口成功后，用 `db_check.sql` 查询落库结果  
- 订单类用例通过 `use_response_order_id: true` 绑定动态 `order_id`  
- CI 使用 GitHub Actions `services.mysql` 自动起库并执行 `sql/init.sql`

## CI 做什么

`.github/workflows/ci.yml` 会：

1. 启动 MySQL 8  
2. 初始化表结构  
3. 启动 Mock API  
4. 执行 pytest，产出 Allure 报告 Artifact  
5. 安装 JMeter 并跑登录压测，上传 `.jtl` / 日志

## 面试可讲点

1. **分层设计**：`common` 公共能力 / `data` 数据 / `testcases` 执行入口分离  
2. **数据驱动**：YAML 维护用例，代码只做解析与断言编排  
3. **可观测性**：请求响应自动挂 Allure 附件，失败易定位  
4. **接口 + DB 双校验**：不仅看 HTTP，还验证业务落库  
5. **性能衔接**：功能自动化与 JMeter 脚本同一被测服务  
6. **工程化**：GitHub Actions 一键回归，Artifact 留存报告  

## 测试账号（Mock）

| 用户名 | 密码 | 角色 |
|--------|------|------|
| admin | Admin@123 | admin |
| tester | Test@123 | tester |

## License

MIT（求职作品集可直接放 GitHub）
