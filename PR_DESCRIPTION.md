# Pull Request: 接入蓝鲸 KMS 敏感变量加密服务

## 概述

按照蓝鲸 PaaS 平台 KMS 规范，为 BKFlow 项目接入敏感变量加密服务。

## 改动内容

### 新增文件 (8个)

| 文件 | 说明 | 行数 |
|------|------|------|
| `bkflow/contrib/kms.py` | KMS 解密核心模块 | 123 |
| `bkflow/contrib/kms_example.py` | 各入口使用示例 | 125 |
| `docs/KMS_PAAS_INTEGRATION.md` | 完整集成文档 | 346 |
| `docs/KMS_FINAL_SUMMARY.md` | 集成总结文档 | 278 |
| `test_kms_paas.py` | 集成测试脚本 | 240 |
| `requirements.txt` | 添加 bk-kms-sdk[gm] | +1 |
| `config/dev.py` | 开发配置更新 | +3 |
| `.gitignore` | 忽略文件更新 | +1 |

**总计**: 1117 行新增代码

## 功能特性

### 1. 符合 PaaS 平台规范

✅ 从 `/etc/secrets/envelope` 读取加密信封  
✅ 从 `/etc/secrets/private-key` 读取私钥  
✅ 检查 `BKPAAS_KMS_ENABLED` 环境变量  
✅ 解密后将变量写回 `os.environ`  

### 2. 支持加密算法

- RSA + AES (标准)
- SM2 + SM4 (国密，通过 `[gm]` 扩展)

### 3. 自动检测与容错

- KMS 未启用时自动跳过，不影响本地开发
- 解密失败时抛出清晰的异常信息
- 日志只记录变量名，不记录变量值

## 使用方法

### 在应用入口调用

```python
from bkflow.contrib.kms import decrypt_kms_secrets

# 在读取配置之前调用
decrypt_kms_secrets()
```

### 需要添加的入口

- ✅ `wsgi.py` (Web 入口)
- ✅ Celery Worker 启动脚本
- ✅ `manage.py` (管理命令)
- ✅ 自定义脚本和运维工具

## 测试验证

### 测试结果

```
✓ PASS: KMS 模块导入
✓ PASS: bk-kms-sdk 可用性
✓ PASS: KMS 未启用行为
✓ PASS: KMS 启用但无文件
✓ PASS: requirements.txt
通过: 5/5
```

### 运行测试

```bash
python test_kms_paas.py
```

## 依赖更新

### requirements.txt

```diff
+ bk-kms-sdk[gm]==1.0.0  # gm 为国密依赖
```

**Python 要求**: >=3.11, <3.15

## 平台配置步骤

### 1. 平台侧

- 平台运维开启 `PAAS_SAAS_KMS_ENABLED`
- 为应用开启「加密运行环境敏感变量」特性

### 2. 应用侧

- 在环境变量页面勾选变量为「敏感」
- 完整部署应用（必须重新部署，重启无效）

### 3. 验证

进入容器执行：
```bash
env | grep BKPAAS_KMS_ENABLED
ls /etc/secrets
```

## 注意事项

### ✅ 必须做

- 在所有启动入口调用 `decrypt_kms_secrets()`
- 改了敏感变量后完整部署
- 在页面上勾选变量为「敏感」

### ❌ 不要做

- 不要自己定义 `BKPAAS_KMS_ENABLED`
- 不要占用 `/etc/secrets` 路径
- 不要在 `app_desc.yaml` 中定义敏感变量
- 不要期望「重启」或「静默发布」生效

## 文档

### 完整文档

- 📖 **集成文档**: `docs/KMS_PAAS_INTEGRATION.md`
- 📖 **完成总结**: `docs/KMS_FINAL_SUMMARY.md`

### 使用示例

- 💻 **代码示例**: `bkflow/contrib/kms_example.py`

包含 7 个典型场景：
1. Django 入口 (wsgi.py)
2. Celery Worker 入口
3. 自定义管理脚本
4. local_settings.py 中使用
5. 条件调用
6. 异常处理
7. `__init__.py` 自动加载

## 向后兼容

- ✅ 本地开发环境无影响（KMS 未启用时自动跳过）
- ✅ 不影响现有配置和部署流程
- ✅ 平台未开启 KMS 时仍可正常运行

## 安全性

### 增强

- 部署记录中不再出现明文敏感变量
- 进程定义中不再出现明文
- 平台日志中不再出现明文

### 注意

- 容器访问权限仍需单独管控
- 应用不要将敏感配置打印到日志

## S-Mart 应用支持

完全支持 S-Mart 应用，需要注意：

1. 敏感变量配在页面上，不写进 `app_desc.yaml`
2. 安装包要带上依赖
3. 检查 `processes` 和 `pre_release_hook` 中的所有命令

## 相关文档

- 参考 PDF: `Python+SaaS+接入+KMS：blueapps+与+bk-kms-sdk.pdf`

---

**目标分支**: `refactor/python311-bamboo-lts`  
**关联 Story**: KMS 接入  
**测试状态**: ✅ 已测试通过

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
