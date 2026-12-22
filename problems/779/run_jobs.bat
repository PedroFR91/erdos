@echo off
rem Overnight search for Erdos #779 (resumes from results/search.jsonl).
rem ECPP certificate generation was stopped at n=576 (see RESEARCH.md); to resume it run ecpp_certify.py manually.
rem Launch with: powershell -File start_jobs.ps1 (detached from the terminal session)
cd /d "%~dp0"
start "779-search" /belownormal /b python -u search.py 5301 5600 results/search.jsonl 10 >> results\search.log 2>> results\search.err
