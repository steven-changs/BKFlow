---
skill: 12-cleanup-test
description: 清理多余的测试代码和临时文件
---

# 12. 清理测试代码

## 技能目标
- 删除临时测试文件
- 清理调试代码
- 保留有价值的测试用例
- 确保提交内容干净

## 执行步骤

### 12.1 识别需要清理的内容

#### 需要删除的文件类型
```powershell
# 查找临时测试文件
Get-ChildItem -Recurse -Filter "test_*.py" | Where-Object {
    $_.Name -match "test_debug|test_tmp|test_manual"
}

# 查找临时脚本
Get-ChildItem -Filter "*.ps1" | Where-Object {
    $_.Name -match "test-|debug-|tmp-"
}

# 查找其他临时文件
Get-ChildItem -Recurse -Include "*.bak","*.tmp","*.log"
```

#### 需要保留的测试文件
- ✅ `bkflow/<module>/tests/test_*.py` - 正式的单元测试
- ✅ 项目根目录的测试脚本(如果在 `.gitignore` 中)
- ❌ 临时的、一次性的测试文件

### 12.2 清理调试代码

#### Python 调试代码
```python
# 需要删除:
print("debug:", variable)
import pdb; pdb.set_trace()
# TODO: remove this
logger.debug("temporary debug log")

# 可以保留:
logger.info("Important operation completed")
logger.error("Error occurred", exc_info=True)
```

搜索并删除:
```powershell
# 搜索 print 语句(排除正常的日志输出)
Select-String -Path "bkflow/**/*.py" -Pattern "print\(" -Exclude "*test*.py"

# 搜索 pdb/breakpoint
Select-String -Path "bkflow/**/*.py" -Pattern "pdb|breakpoint"

# 搜索 console.log
Select-String -Path "frontend/src/**/*.{js,vue}" -Pattern "console\.(log|debug)"
```

#### JavaScript/Vue 调试代码
```javascript
// 需要删除:
console.log('debug:', data)
console.debug('temp log')
debugger;
// TODO: remove

// 可以保留:
console.error('Error:', error)
console.warn('Warning:', message)
```

### 12.3 清理注释掉的代码

#### 搜索被注释的代码块
```powershell
# Python
Select-String -Path "bkflow/**/*.py" -Pattern "^(\s*)#\s*[a-z_]+\s*=|^(\s*)#\s*def "

# JavaScript
Select-String -Path "frontend/src/**/*.js" -Pattern "^(\s*)//\s*function |^(\s*)//\s*const "
```

**原则**:
- ❌ 删除被注释的旧实现
- ✅ 保留有价值的说明性注释
- ✅ 保留临时禁用的功能(需要标注原因)

### 12.4 清理临时配置

#### 检查配置文件
```powershell
# 检查是否有临时修改
git diff config/dev.py
git diff .env
git diff local_settings.py
```

**确认**:
- [ ] `config/dev.py` - 只包含必要的配置变更
- [ ] `.env` - 无临时的环境变量
- [ ] `local_settings.py` - 仍然不在版本控制中

### 12.5 清理测试数据

#### 数据库测试数据
```powershell
# 如果创建了测试数据,考虑是否需要清理
python manage.py shell
>>> from bkflow.<module>.models import *
>>> # 删除测试数据
>>> MyModel.objects.filter(name__startswith="test_").delete()
```

#### Redis 测试数据
```powershell
# 清理测试队列(谨慎操作)
redis-cli
> DEL test_queue
> DEL test_key_*
```

### 12.6 清理文档文件

#### 项目根目录文档
```powershell
# 列出根目录的文档文件
Get-ChildItem -Filter "*.md" | Select-Object Name

# 决定哪些保留、哪些删除
```

**策略**:
- ✅ 保留: 正式的开发文档、测试报告
- ✅ 移动到 `docs/`: 有价值但不常用的文档
- ❌ 删除: 临时的、过时的文档

#### 整理文档
```powershell
# 创建 docs 目录(如果不存在)
if (-not (Test-Path "docs/<feature-name>")) {
    New-Item -ItemType Directory -Path "docs/<feature-name>"
}

# 移动文档
Move-Item "<FEATURE>_DEV_DOC.md" "docs/<feature-name>/"
Move-Item "<FEATURE>_TEST_REPORT.md" "docs/<feature-name>/"
```

### 12.7 检查 .gitignore

确认临时文件不会被提交:
```powershell
# 查看 .gitignore
Get-Content .gitignore

# 添加遗漏的模式(如果需要)
Add-Content .gitignore @"
# Temporary test files
test_*.ps1
test_manual_*.py
*_debug.py
*_tmp.*
"@
```

### 12.8 执行清理

#### 删除临时文件
```powershell
# 删除临时测试脚本
Remove-Item test_*.ps1
Remove-Item test_manual_*.py

# 删除临时文档
Remove-Item *_DRAFT.md
Remove-Item *_TMP.md

# 删除备份文件
Remove-Item *.bak
Remove-Item *.backup
```

#### 验证清理结果
```powershell
# 查看 git 状态
git status

# 确认只包含有意义的修改
git diff

# 查看未跟踪的文件
git status -u
```

### 12.9 清理检查清单

- [ ] 删除了临时测试文件
- [ ] 删除了调试代码(print/console.log)
- [ ] 删除了注释掉的代码
- [ ] 删除了临时配置
- [ ] 清理了测试数据(如需要)
- [ ] 整理了文档文件
- [ ] 更新了 .gitignore
- [ ] git status 输出干净

### 12.10 生成清理报告

```markdown
# 清理报告

**清理日期**: 2024-XX-XX

## 已删除文件
- `test_manual_xxx.py` - 临时手动测试
- `debug_xxx.ps1` - 调试脚本
- `DRAFT_*.md` - 草稿文档

## 已删除代码
- 删除了 XX 处 print 调试语句
- 删除了 XX 处 console.log 调试语句
- 删除了 XX 行注释掉的旧代码

## 保留文件
- `bkflow/<module>/tests/test_<feature>.py` - 正式单元测试
- `docs/<feature>/DEV_DOC.md` - 开发文档
- `docs/<feature>/TEST_REPORT.md` - 测试报告

## 提交前状态
```
git status
<输出>
```

## 清理结论
✅ 代码库已清理,可以开始提交
```

## 预期输出
- ✅ 临时文件已删除
- ✅ 调试代码已清理
- ✅ 文档已整理
- ✅ 工作区干净整洁

## 下一步
执行 `/13-commit-prepare` 准备提交代码
