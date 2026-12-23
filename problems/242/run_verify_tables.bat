@echo off
cd /d "%~dp0"
start "242-verify-tables" /belownormal /b python -u verify_tables.py > results\verify_tables.log 2>&1
