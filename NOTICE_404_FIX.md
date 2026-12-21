# 通知中心 404 错误解决方案

## 问题说明

启动服务后出现以下错误：

```
ERROR: 获取通知公告异常，异常信息：Error responded by Backend api, 404 Client Error: Not Found
ERROR: Internal Server Error: /notice/announcements/
```

## 原因

本地开发环境调用了蓝鲸通知中心 API (`/api/bk-notice/stage/apigw/v1/announcement/get_current_announcements/`)，但本地没有运行该服务。

## 解决方案

已在 `local_settings.py` 中添加 monkey patch，拦截通知中心 API 调用并返回空列表。

### 修改内容

```python
# 禁用蓝鲸通知中心（本地开发环境没有此服务）
BK_NOTICE_ENABLED = False
ENABLE_BK_NOTICE = False

# Monkey patch: 拦截通知 API 调用
import bk_notice_sdk.utils

def _fake_get_current_announcements(*args, **kwargs):
    """本地开发直接返回空的公告列表，不调用外部 API"""
    return []

bk_notice_sdk.utils.get_current_announcements = _fake_get_current_announcements
```

## 重启服务

### 方法1：在 PyCharm 中重启

1. 点击红色停止按钮 ⏹️ 停止服务
2. 等待服务完全停止
3. 点击绿色运行按钮 ▶️ 重新启动
4. 查看控制台输出

### 方法2：使用快捷键

1. 按 `Ctrl + F2` (Windows) 或 `Cmd + F2` (Mac) 停止
2. 按 `Shift + F10` (Windows) 或 `Ctrl + R` (Mac) 启动

## 验证

### 1. 检查启动日志

重启后应该看到：

```
[local_settings] ✅ 已禁用 bk_notice_sdk.utils.get_current_announcements API 调用
```

### 2. 访问通知接口

访问 http://localhost:8000/notice/announcements/

应该看到：
```
[local_settings] 拦截 get_current_announcements 调用，返回空列表
```

而不是之前的 500 错误。

### 3. 认证验证

确认认证跳过仍然生效：

```bash
curl http://localhost:8000/is_admin_user/
```

应该返回：
```json
{
    "result": true,
    "data": {
        "is_admin": true,
        "is_space_superuser": false
    },
    "message": ""
}
```

## 常见问题

### Q1: 重启后仍然报 404 错误

**原因**：monkey patch 可能没有及时生效

**解决方案**：
1. 完全关闭 PyCharm 中的服务
2. 等待 3-5 秒
3. 重新启动服务
4. 如果还有问题，重启 PyCharm

### Q2: 看到 "无法 patch bk_notice_sdk"

**原因**：导入顺序问题

**解决方案**：
检查 `bk_notice_sdk` 是否已安装：
```bash
pip show bk-notice-sdk
```

如果未安装，安装它：
```bash
pip install bk-notice-sdk
```

### Q3: 其他外部 API 调用失败

如果还有其他外部服务调用失败（如登录服务、权限中心等），可以在 `local_settings.py` 中添加类似的 monkey patch。

## 本地开发环境配置总结

`local_settings.py` 已配置以下本地开发优化：

1. ✅ **Django 4.2 兼容性补丁** - 修复第三方包兼容性问题
2. ✅ **认证跳过** - 所有请求自动使用 admin 用户
3. ✅ **通知中心禁用** - 不调用外部通知服务
4. ✅ **时区 API 禁用** - 不查询用户时区偏好
5. ✅ **CSRF 禁用** - 方便前端调试

这些配置确保本地开发环境可以独立运行，不依赖外部蓝鲸平台服务。

## 下一步

1. **重启 PyCharm 中的服务**
2. **确认日志中没有 ERROR 级别的错误**
3. **访问前端页面测试功能**

如果还有其他 API 调用失败，记录错误信息，我们可以继续添加相应的 mock。
