@echo off
REM Bybit 定时交易系统 - 快速启动脚本（Windows）

echo.
echo ============================================================
echo Bybit 定时量化交易系统
echo ============================================================
echo.
echo 选择运行模式：
echo [1] 单次交易执行 (main.py) - 用于测试
echo [2] 定时交易模式 (main_scheduled.py) - 推荐，24/7自动交易
echo [0] 退出
echo.

set /p choice="请选择 [0-2]: "

if "%choice%"=="1" (
    echo.
    echo 启动单次交易模式...
    echo 日志将保存到 logs/ 文件夹
    echo.
    python main.py
    pause
) else if "%choice%"=="2" (
    echo.
    echo 启动定时交易模式...
    echo 按 Ctrl+C 停止程序
    echo 日志将保存到 logs/ 文件夹
    echo.
    python main_scheduled.py
    pause
) else if "%choice%"=="0" (
    echo 退出程序
    exit /b 0
) else (
    echo 无效选择
    pause
)
