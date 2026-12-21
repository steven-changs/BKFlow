---
name: mcp-frontend-detection-fix
description: MCP bkflow-manager 前端服务检测问题修复记录
metadata:
  type: feedback
  date: 2026-10-09
---

# MCP 前端服务检测问题修复

## 🐛 问题描述

**症状：** 
- `/startup status` 显示 frontend 服务未运行
- 实际上前端服务正在运行（端口 9007，PID: 29536）

**复现：**
```bash
/startup status
# 输出：❌ frontend: Not running
# 实际：前端服务正常运行在 9007 端口
```

---

## 🔍 根本原因

### 原因 1: 进程路径过滤问题

旧代码使用进程路径过滤：
```javascript
Get-Process node -ErrorAction SilentlyContinue | Where-Object {$_.Path -like '*BKFlow*'}
```

**问题：** 
- 前端服务是 `node.exe`，路径是 `C:\Program Files\nodejs\node.exe`
- 路径中不包含 `BKFlow`，被过滤掉了

### 原因 2: JSON 解析复杂

使用 `ConvertTo-Json` 然后解析，容易出错。

---

## ✅ 修复方案

### 改用端口检测

**文件：** `.claude/mcp/bkflow-manager/index.js`

**修改：**
1. 使用端口检测代替进程名检测（对于有固定端口的服务）
2. 使用 `-ExpandProperty` 代替 `ConvertTo-Json`
3. 简化输出解析

**关键代码：**
```javascript
const checkPort = async (port) => {
  const { stdout } = await execAsync(
    `powershell -Command "Get-NetTCPConnection -LocalPort ${port} -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess"`
  );
  if (!stdout.trim()) return null;
  return stdout.trim().split('\n').map(pid => parseInt(pid.trim())).filter(pid => !isNaN(pid));
};

const portMap = {
  'interface': 8000,
  'engine': 8001,
  'frontend': 9007,      // ← 使用端口检测
  'celery-worker': null,  // Celery 用进程检测
  'celery-beat': null
};
```

---

## 🧪 验证

### 测试脚本验证

创建测试脚本 `.claude/mcp/bkflow-manager/test-port.mjs`：

```bash
$ node test-port.mjs
stdout: 29536
stdout trimmed: 29536
stderr: 
PIDs: [ 29536 ]
```

**结果：** ✅ 代码逻辑正确，可以检测到端口 9007

### 代码已更新确认

```bash
$ grep "Select-Object -ExpandProperty OwningProcess" index.js
236: `powershell -Command "Get-NetTCPConnection -LocalPort ${port}...`
```

**结果：** ✅ 代码已更新

---

## ⚠️ 待验证

**问题：** MCP 进程可能缓存了旧代码

**原因：** 
- MCP Server 是持久运行的进程
- `claude mcp remove/add` 可能没有完全重启进程

**解决方案：**
1. **完全重启 Claude Code** 
2. 重新测试 `/startup status`
3. 验证前端服务能否正确检测

---

## 📋 验证清单

重启 Claude Code 后执行：

```bash
# 1. 确认前端服务在运行
! Get-NetTCPConnection -LocalPort 9007 -State Listen

# 2. 测试 MCP 检测
/startup status

# 3. 期望输出
# ✅ frontend: Running (PID: xxxxx)
```

---

## 💡 经验教训

### 1. MCP 需要完全重启才能加载新代码
- `claude mcp remove/add` 不够
- 需要重启整个 Claude Code 应用

### 2. 端口检测比进程名检测更可靠
- 前端/后端服务有固定端口 → 用端口检测
- Celery 没有固定端口 → 用进程检测

### 3. 简化输出解析
- 避免 JSON 解析的复杂性
- 使用 `-ExpandProperty` 直接获取值

---

## 🔗 相关资源

- MCP 代码：`.claude/mcp/bkflow-manager/index.js`
- 测试脚本：`.claude/mcp/bkflow-manager/test-port.mjs`
- Skill：`.claude/skills/startup/SKILL.md`

**Why:** MCP 检测逻辑需要适配不同类型的服务（有端口 vs 无端口）

**How to apply:** 
- 重启 Claude Code 后验证修复
- 如果还有问题，检查 MCP 进程是否真的重启了
- 记录最终结果到这个文档
