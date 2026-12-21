@echo off
REM 简化版测试执行脚本
echo ================================================================================
echo   开始运行 S2-S6 测试
echo ================================================================================
echo.

call D:\program\env\bkflow_env\Scripts\activate.bat
cd /d D:\program\project\BAK1\BKFLOW-KMS\BKFlow

echo.
echo [1/5] 运行 S2 测试...
python "owner\需求\4、流程防卡\自动测试\S2\create_s2_test_flow.py"
echo.

echo [2/5] 运行 S3 测试...
python "owner\需求\4、流程防卡\自动测试\S3\create_s3_test_flow.py"
echo.

echo [3/5] 运行 S4 测试...
python "owner\需求\4、流程防卡\自动测试\S4\create_s4_test_flow.py"
echo.

echo [4/5] 运行 S5 测试...
python "owner\需求\4、流程防卡\自动测试\S5\create_s5_test_flow.py"
echo.

echo [5/5] 运行 S6 测试...
python "owner\需求\4、流程防卡\自动测试\S6\create_s6_test_flow.py"
echo.

echo ================================================================================
echo   所有测试执行完成
echo ================================================================================
pause
