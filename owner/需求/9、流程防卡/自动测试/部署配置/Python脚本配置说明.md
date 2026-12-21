# Python 脚本路径配置说明

## 需要修改的脚本

所有测试脚本中都包含项目根目录路径，需要修改：

### 1. 主测试脚本

**文件**: `run_all_tests.py`

**位置**: 约第 8 行

```python
# 原始:
project_root = r'D:\program\project\BAK1\BKFLOW-KMS\BKFlow'

# 修改为:
project_root = r'你的项目路径'
```

### 2. 各类型测试脚本

**文件**: 
- `S1/create_s1_test_flow.py`
- `S2/create_s2_test_flow.py`
- `S3/create_s3_test_flow.py`
- `S4/create_s4_test_flow.py`
- `S5/create_s5_test_flow.py`
- `S6/create_s6_test_flow.py`

**位置**: 约第 15 行

```python
# 原始:
project_root = r'D:\program\project\BAK1\BKFLOW-KMS\BKFlow'

# 修改为:
project_root = r'你的项目路径'
```

### 3. 辅助脚本

**文件**: `S1/fix_process_time.py`

**位置**: 约第 12 行

```python
# 原始:
project_root = r'D:\program\project\BAK1\BKFLOW-KMS\BKFlow'

# 修改为:
project_root = r'你的项目路径'
```

## 批量修改方法

### 方法 1: 使用配置向导（推荐）

```powershell
python 部署配置\环境配置向导.py
```

会生成配置文件：`部署配置/生成的脚本/config.py`

然后在测试脚本中导入：
```python
from 部署配置.生成的脚本.config import PROJECT_ROOT
project_root = PROJECT_ROOT
```

### 方法 2: PowerShell 批量替换

```powershell
# 替换所有 .py 文件中的路径
$oldPath = 'F:\\project\\tencent\\BAK\\BKFlow'
$newPath = '你的项目路径'

$files = Get-ChildItem -Path . -Filter "*.py" -Recurse
foreach ($file in $files) {
    (Get-Content $file.FullName) -replace [regex]::Escape($oldPath), $newPath | 
    Set-Content $file.FullName
}

Write-Host "批量替换完成！"
```

### 方法 3: 使用文本编辑器

使用 VS Code 或其他编辑器的"在文件中查找和替换"功能：

1. 打开自动测试目录
2. Ctrl+Shift+H（查找和替换）
3. 查找: `D:\program\project\BAK1\BKFLOW-KMS\BKFlow`
4. 替换为: `你的项目路径`
5. 替换所有

## 路径格式说明

### Windows 路径

```python
# 方式 1: 原始字符串（推荐）
project_root = r'C:\Projects\BKFlow'

# 方式 2: 转义反斜杠
project_root = 'C:\\Projects\\BKFlow'

# 方式 3: 正斜杠（也可以）
project_root = 'C:/Projects/BKFlow'
```

### Linux/Mac 路径

```python
project_root = '/home/user/bkflow'
# 或
project_root = r'/home/user/bkflow'
```

## 验证修改

修改后运行验证：

```python
python 部署配置\验证脚本.py
```

如果显示"✅ 项目根目录"检查通过，说明路径配置正确。

## 注意事项

1. **使用原始字符串**: `r'path'` 避免转义问题
2. **不要有空格**: 路径中避免空格或使用引号
3. **检查大小写**: Windows 不区分，Linux/Mac 区分
4. **测试验证**: 修改后务必运行验证脚本
