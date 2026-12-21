@echo off
rem Overnight jobs for Erdos #779. All three resume from their result files.
rem Launch with: powershell -File start_jobs.ps1 (detached from the terminal session)
cd /d "%~dp0"
start "779-search" /belownormal /b python -u search.py 5301 5600 results/search.jsonl 6 >> results\search.log 2>> results\search.err
start "779-ecpp-even" /belownormal /b python -u ecpp_certify.py 2 700 2 data/b005235.txt results/ecpp.jsonl >> results\ecpp_even.log 2>> results\ecpp_even.err
start "779-ecpp-odd" /belownormal /b python -u ecpp_certify.py 3 700 2 data/b005235.txt results/ecpp_odd.jsonl >> results\ecpp_odd.log 2>> results\ecpp_odd.err
