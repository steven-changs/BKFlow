@echo off
REM 防卡功能完整测试 - 自动执行所有测试
REM 使用方法: 直接双击运行或在 PowerShell 中执行

echo ================================================================================
echo   BKFlow 防卡功能完整自动化测试
echo ================================================================================
echo.

REM 激活虚拟环境
call D:\program\env\bkflow_env\Scripts\activate.bat

REM 切换到项目目录
cd /d D:\program\project\BAK1\BKFLOW-KMS\BKFlow

echo 开始执行测试...
echo.

REM 运行主测试脚本
python "owner\需求\4、流程防卡\自动测试\run_all_tests.py"

echo.
echo ================================================================================
echo   测试完成
echo ================================================================================
echo.
echo 查看详细报告: owner\需求\4、流程防卡\自动测试\完整测试报告.txt
echo.

pause
