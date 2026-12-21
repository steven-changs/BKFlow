# 虚拟环境创建与依赖安装记录

## 会话时间
2025-01-XX

## 任务概述
创建新的 Python 3.11.10 虚拟环境并安装项目依赖（不包含 KMS SDK）

---

## 1. 虚拟环境创建

### 目标配置
- **虚拟环境路径**: `D:\program\env\bkflow_env_py_3.11.10`
- **Python 版本**: 3.11.10
- **Python 标识**: `Astral/CPython3.11.10`

### 创建命令
```powershell
py -V:Astral/CPython3.11.10 -m venv D:\program\env\bkflow_env_py_3.11.10
```

### 激活命令
```powershell
D:\program\env\bkflow_env_py_3.11.10\Scripts\Activate.ps1
```

---

## 2. 依赖安装问题与解决

### 问题 1: django-bkvision 不存在于 PyPI
**错误信息**:
```
ERROR: Could not find a version that satisfies the requirement django-bkvision==1.2.0
```

**解决方案**:
使用腾讯镜像源可以找到该包
```powershell
pip install django-bkvision==1.2.0 -i https://mirrors.tencent.com/pypi/simple/
```

### 问题 2: bk-crypto-python-sdk 版本冲突
**错误信息**:
```
ERROR: Cannot install bk-crypto-python-sdk==2.0.1 and bk-kms-sdk because these package versions have conflicting dependencies.

The conflict is caused by:
    The user requested bk-crypto-python-sdk==2.0.1
    bk-kms-sdk 1.0.0 depends on bk-crypto-python-sdk==4.1.1
```

**冲突分析**:
- `requirements.txt` 要求: `bk-crypto-python-sdk==2.0.1`
- `bk-kms-sdk==1.0.0` 依赖: `bk-crypto-python-sdk==4.1.1`
- 两个版本无法共存

**解决方案**:
按照项目当前无 KMS 版本的需求，排除 `bk-kms-sdk` 进行安装

---

## 3. 最终安装方案

### 创建临时 requirements 文件
```bash
grep -v "bk-kms-sdk" requirements.txt > requirements_no_kms.txt
```

### 安装命令
```powershell
& D:\program\env\bkflow_env_py_3.11.10\Scripts\Activate.ps1
pip install -r requirements_no_kms.txt -i https://mirrors.tencent.com/pypi/simple/
```

### 安装结果
✅ **安装成功**

---

## 4. 已安装关键包版本

| 包名 | 版本 | 状态 |
|------|------|------|
| Django | 4.2.30 | ✓ |
| celery | 5.3.6 | ✓ |
| redis | 4.6.0 | ✓ |
| bk-crypto-python-sdk | 2.0.1 | ✓ |
| django-bkvision | 1.2.0 | ✓ |
| django-celery-beat | 2.7.0 | ✓ |
| django-celery-results | 2.5.1 | ✓ |
| djangorestframework | 3.15.2 | ✓ |
| bamboo-pipeline | 4.0.6 | ✓ |
| bamboo-engine | 3.0.7 | ✓ |
| bk-notice-sdk | 1.4.2 | ✓ |

**未安装**: `bk-kms-sdk` (按需求排除)

---

## 5. 重要注意事项

### 依赖源配置
- **推荐使用**: 腾讯镜像源 `https://mirrors.tencent.com/pypi/simple/`
- **原因**: 
  - 某些内部包（如 django-bkvision）在 PyPI 官方源不存在
  - 腾讯镜像源包含蓝鲸生态的包

### KMS SDK 说明
- 当前项目版本**不包含 KMS 功能**
- `bk-kms-sdk` 与 `bk-crypto-python-sdk==2.0.1` 存在版本冲突
- 如需后续集成 KMS，需要：
  - 升级 `bk-crypto-python-sdk` 到 4.1.1
  - 或使用兼容的 `bk-kms-sdk` 版本

### Python 版本
- 使用 Python 3.11.10（非系统默认 Python）
- 通过 `py -V:Astral/CPython3.11.10` 调用
- 项目原本使用 Python 3.11.15，降级到 3.11.10 可能需要验证兼容性

---

## 6. 后续步骤建议

1. **验证环境**
   ```powershell
   & D:\program\env\bkflow_env_py_3.11.10\Scripts\Activate.ps1
   python manage.py check
   ```

2. **运行数据库迁移**
   ```powershell
   python manage.py migrate
   ```

3. **测试服务启动**
   参考 `.claude/memory/bkflow-startup-guide.md`

4. **清理临时文件**
   ```bash
   rm requirements_no_kms.txt
   ```

---

## 7. 相关文件

- 原始依赖文件: `requirements.txt`
- 临时依赖文件: `requirements_no_kms.txt` (可删除)
- 虚拟环境路径: `D:\program\env\bkflow_env_py_3.11.10`

---

## 8. 问题排查

如果遇到导入错误或运行问题：

1. **确认虚拟环境已激活**
   ```powershell
   python -c "import sys; print(sys.executable)"
   # 应输出: D:\program\env\bkflow_env_py_3.11.10\Scripts\python.exe
   ```

2. **检查包是否安装**
   ```powershell
   pip list | grep <package-name>
   ```

3. **重新安装特定包**
   ```powershell
   pip install <package-name> -i https://mirrors.tencent.com/pypi/simple/
   ```
