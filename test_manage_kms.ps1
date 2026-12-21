# 测试 manage.py 中的 KMS 解密
$env:Path = "D:\program\env\bkflow_env_py311\Scripts;" + $env:Path
Set-Location D:\program\project\BAK1\BKFlow

# 加载 .env
Get-Content .env | ForEach-Object {
    if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
        $name = $matches[1].Trim()
        $value = $matches[2].Trim()
        [Environment]::SetEnvironmentVariable($name, $value, "Process")
    }
}

# 设置测试环境
$env:LOCAL_KMS_TEST = "true"
$env:BKPAAS_KMS_ENABLED = "false"
$env:APP_INTERNAL_TOKEN = "test_token[ENCRYPTED]"
$env:BKFLOW_DEFAULT_CALLBACK_KEY = "test_key[ENCRYPTED]"
$env:BKFLOW_MODULE_TYPE = "interface"

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "测试 manage.py KMS 解密" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "环境变量: LOCAL_KMS_TEST=$env:LOCAL_KMS_TEST" -ForegroundColor Yellow
Write-Host "初始 TOKEN: $env:APP_INTERNAL_TOKEN" -ForegroundColor Yellow
Write-Host ""

# 执行 manage.py check（不启动服务，只检查配置）
python manage.py check --deploy
