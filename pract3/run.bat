@echo off
chcp 65001 >nul
setlocal

if "%~1"=="" goto usage
if /I "%~1"=="test" goto run_tests
if /I "%~1"=="asm" goto run_asm

:usage
echo Использование:
echo   run.bat test
echo   run.bat asm tests\spec_sample.asm build\out.bin [--test]
exit /b 1

:run_tests
python -m unittest discover -s tests -v
exit /b %errorlevel%

:run_asm
shift
python -m src.cli %1 %2 %3 %4
exit /b %errorlevel%