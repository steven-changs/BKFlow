# Load environment variables and run migrations

# Activate virtual environment
$env:Path = "D:\program\env\bkflow_env_py311\Scripts;" + $env:Path

# Load .env file
if (Test-Path ".env") {
    Write-Host "Loading .env file..." -ForegroundColor Green
    Get-Content .env | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
            $name = $matches[1].Trim()
            $value = $matches[2].Trim()
            [Environment]::SetEnvironmentVariable($name, $value, "Process")
        }
    }
}

# Set Django settings
$env:DJANGO_SETTINGS_MODULE = "config.dev"

Write-Host "Running migrations..." -ForegroundColor Yellow
python manage.py migrate
