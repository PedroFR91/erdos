@echo off
rem Erdős #242 sieve up to 10^18 (resumable: finished chunks are skipped).
cd /d "%~dp0"
set OMP_NUM_THREADS=8
start "242-sieve" /belownormal /b sieve.exe tables.bin 1000000000000000000 120 results\sieve_1e18 >> results\sieve_1e18.log 2>&1
