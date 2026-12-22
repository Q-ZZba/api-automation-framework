$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
$env:MYSQL_ENABLE = if ($env:MYSQL_ENABLE) { $env:MYSQL_ENABLE } else { "0" }
python mock_api/app.py
