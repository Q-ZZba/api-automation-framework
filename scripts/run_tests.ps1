$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

if (-not (Test-Path ".venv")) {
  python -m venv .venv
}
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

Write-Host "Running pytest..."
pytest

if (Get-Command allure -ErrorAction SilentlyContinue) {
  allure generate reports/allure-results -o reports/allure-report --clean
  Write-Host "Allure report: reports/allure-report/index.html"
  allure open reports/allure-report
} else {
  Write-Host "Allure CLI 未安装。可先执行 pytest 生成 reports/allure-results，再安装 Allure 后生成报告。"
}
