@echo off
chcp 65001 >nul
setlocal

if "%~1"=="" goto usage
if /I "%~1"=="test" goto run_tests
if /I "%~1"=="asm" goto run_asm
if /I "%~1"=="vm" goto run_vm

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

:run_vm
shift
python -m src.vm_cli %1 %2 %3
exit /b %errorlevel%