@echo off
REM Windows CMD 测试运行脚本
REM 用法: run_test.bat [env] [country] [options]

setlocal enabledelayedexpansion

REM 默认值
set ENV=testing
set VISA_COUNTRY=
set HEADLESS=
set SKIP_UPLOAD=0
set SKIP_STEP6=0
set PDF_DIR=

REM 解析命令行参数
if not "%1"=="" set ENV=%1
if not "%2"=="" set VISA_COUNTRY=%2
if not "%3"=="" set HEADLESS=%3

echo.
echo ============================================
echo   小希留学平台自动化测试
echo ============================================
echo.
echo 环境: %ENV%
if not "!VISA_COUNTRY!"=="" echo 国家: !VISA_COUNTRY!
if not "!HEADLESS!"=="" echo 无头模式: !HEADLESS!
echo.
echo 开始运行测试...
echo ============================================
echo.

REM 设置环境变量并运行测试
set ENV=%ENV%
if not "!VISA_COUNTRY!"=="" set VISA_COUNTRY=!VISA_COUNTRY!

pytest test_case/test_student.py::test_connect_browser -v -s

echo.
echo ============================================
echo 测试完成！
echo ============================================
