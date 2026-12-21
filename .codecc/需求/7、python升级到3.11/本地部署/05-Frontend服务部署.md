# Frontend 服务本地部署指南

**模块**: Frontend (Vue.js 前端界面)  
**端口**: 9007  
**技术栈**: Vue.js + Node.js  
**启动脚本**: `scripts/start-frontend.ps1`

---

## 📋 问题列表

### 问题 1: 端口被占用

**症状**：
```
Error: listen EADDRINUSE: address already in use ::1:9007
```

**根本原因**：
- 9007 端口已被其他进程占用
- 可能是之前的 Frontend 服务未正常关闭

**解决方案**：

**停止占用端口的进程**：
```powershell
# 查找占用 9007 端口的进程
Get-NetTCPConnection -LocalPort 9007 -State Listen -ErrorAction SilentlyContinue | Select-Object OwningProcess

# 停止该进程
$pid = (Get-NetTCPConnection -LocalPort 9007 -State Listen -ErrorAction SilentlyContinue).OwningProcess
if ($pid) {
    Stop-Process -Id $pid -Force
    Write-Host "已停止占用 9007 端口的进程 (PID: $pid)" -ForegroundColor Green
}

# 重新启动
.\scripts\start-frontend.ps1
```

---

### 问题 2: Node.js 版本不兼容

**症状**：
```
Error: The engine "node" is incompatible with this module.
```

**根本原因**：
- 项目要求特定版本的 Node.js
- 当前安装的 Node.js 版本不符合要求

**解决方案**：

**检查 Node.js 版本**：
```powershell
node --version
# 应该显示 v24.x.x 或项目要求的版本
```

**检查 package.json 中的要求**：
```json
{
  "engines": {
    "node": ">=18.0.0"
  }
}
```

如果版本不符，需要安装正确的 Node.js 版本。

---

### 问题 3: 依赖未安装或过期

**症状**：
```
Error: Cannot find module 'xxx'
```

**根本原因**：
- `node_modules` 目录不存在或不完整
- 依赖版本过期

**解决方案**：

```powershell
# 进入 frontend 目录
cd frontend

# 删除旧的依赖（可选）
Remove-Item node_modules -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item package-lock.json -ErrorAction SilentlyContinue

# 重新安装依赖
npm install

# 启动服务
npm run dev
```

---

### 问题 4: 后端 API 连接问题

**症状**：
- 前端启动成功，但无法获取数据
- 浏览器控制台显示 CORS 错误或 404 错误

**根本原因**：
- Interface 服务 (8000) 未启动
- 前端配置的 API 地址不正确

**解决方案**：

1. **确保 Interface 服务已启动**：
```powershell
Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
```

2. **检查前端配置**（`frontend/.env.development` 或类似文件）：
```bash
VUE_APP_API_URL=http://localhost:8000
```

3. **测试 API 连接**：
```powershell
curl http://localhost:8000/api/
```

---

### 问题 5: HTTPS 证书警告

**症状**：
- 浏览器显示"您的连接不是私密连接"
- 访问 `https://localhost:9007` 时出现证书错误

**根本原因**：
- 开发环境使用自签名证书
- 浏览器不信任该证书

**解决方案**：

这是**正常现象**，开发环境可以安全忽略：

1. 在 Chrome/Edge 中点击"高级"
2. 点击"继续前往 localhost (不安全)"

或者使用 HTTP 访问（如果支持）：
```
http://localhost:9007
```

---

## 🚀 启动步骤

### 前置条件

1. ✅ Node.js 已安装（v18+ 或 v24+）
2. ✅ npm 已安装
3. ✅ 前端依赖已安装（`npm install`）
4. ✅ Interface 服务 (8000) 已启动

### 方式 1: 使用启动脚本在新窗口（推荐）

```powershell
# 在项目根目录执行
cd D:\program\project\BAK1\BKFlow

# 在新窗口启动
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd D:\program\project\BAK1\BKFlow; .\scripts\start-frontend.ps1"
```

### 方式 2: 直接执行脚本

```powershell
cd D:\program\project\BAK1\BKFlow
.\scripts\start-frontend.ps1
```

### 方式 3: 手动启动（用于调试）

```powershell
cd D:\program\project\BAK1\BKFlow\frontend
npm run dev
```

---

## ✅ 验证服务状态

### 检查端口是否监听

```powershell
Get-NetTCPConnection -LocalPort 9007 -State Listen -ErrorAction SilentlyContinue
```

预期输出：
```
LocalAddress  LocalPort  RemoteAddress  RemotePort  State
------------  ---------  -------------  ----------  -----
::1           9007       ::            0           Listen
```

### 访问前端界面

在浏览器中打开：
```
https://localhost:9007
```

或（如果配置了 HTTP）：
```
http://localhost:9007
```

### 检查启动日志

启动成功后应看到：
```
====================================
BKFlow Frontend Service
====================================

[OK] Port: 9007

Starting Frontend service...

  VITE v5.x.x  ready in xxx ms

  ➜  Local:   https://localhost:9007/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

**关键检查点**：
- ✅ `ready in xxx ms` - 表示构建成功
- ✅ `Local: https://localhost:9007/` - 显示访问地址
- ✅ 没有报错信息

---

## 🐛 常见问题排查

### 问题: 端口冲突

**症状**: `EADDRINUSE: address already in use`

**解决方案**:
```powershell
# 停止占用 9007 端口的进程
$pid = (Get-NetTCPConnection -LocalPort 9007 -State Listen -ErrorAction SilentlyContinue).OwningProcess
if ($pid) { Stop-Process -Id $pid -Force }
```

### 问题: 依赖安装失败

**症状**: `npm install` 报错

**解决方案**:
```powershell
# 清除 npm 缓存
npm cache clean --force

# 使用淘宝镜像（如果网络问题）
npm install --registry=https://registry.npmmirror.com

# 或者使用 cnpm
npm install -g cnpm --registry=https://registry.npmmirror.com
cnpm install
```

### 问题: 热更新不工作

**症状**: 修改代码后浏览器不自动刷新

**原因**: Vite/Webpack 的热更新配置问题

**解决方案**:
1. 检查 `vite.config.js` 或 `vue.config.js`
2. 确保 HMR (Hot Module Replacement) 已启用
3. 重启开发服务器

### 问题: 页面白屏

**可能原因**:
1. JavaScript 报错（检查浏览器控制台）
2. API 请求失败（检查 Network 面板）
3. 路由配置错误

**排查步骤**:
1. 打开浏览器开发者工具（F12）
2. 查看 Console 是否有错误
3. 查看 Network 面板的请求状态
4. 确认 Interface 服务 (8000) 正常运行

---

## 📁 相关文件

### 核心配置文件

| 文件 | 作用 | 位置 |
|------|------|------|
| `package.json` | 项目依赖和脚本 | `frontend/` |
| `vite.config.js` | Vite 配置 | `frontend/` |
| `.env.development` | 开发环境变量 | `frontend/` |
| `.env.production` | 生产环境变量 | `frontend/` |

### 启动脚本

| 脚本 | 位置 | 说明 |
|------|------|------|
| `start-frontend.ps1` | `scripts/` | Frontend 服务启动脚本 |

---

## 📝 启动脚本完整内容

参见：`本地部署/scripts/start-frontend.ps1`

---

## 🔗 参考文档

- `.claude/memory/bkflow-startup-guide.md` - 服务启动操作手册
- `本地部署/01-Interface服务部署.md` - Interface 部署（Frontend 依赖 Interface）

---

## ⚠️ 注意事项

1. **必须先启动 Interface 服务**：Frontend 依赖后端 API
2. **端口不要冲突**：确保 9007 端口未被占用
3. **Node.js 版本**：确保使用项目要求的 Node.js 版本
4. **HTTPS 证书警告**：开发环境可以忽略
5. **热更新**：修改代码后浏览器会自动刷新（如果配置正确）
6. **本地开发无需登录**：Interface 已配置 `DisableLoginMiddleware`

---

## 🔄 与其他服务的关系

### Frontend 依赖的服务

- **Interface (8000)**: 后端 API（必需）
- **Engine (8001)**: 流程引擎 API（部分功能需要）

### 建议启动顺序

1. **Interface** (8000) ← 先启动后端
2. Engine (8001)
3. Celery Worker
4. Celery Beat
5. **Frontend** (9007) ← 最后启动前端

---

## 💡 开发技巧

### 查看 npm 脚本

```powershell
cd frontend
npm run
```

常用脚本：
- `npm run dev` - 启动开发服务器
- `npm run build` - 构建生产版本
- `npm run lint` - 代码检查
- `npm run test` - 运行测试

### 修改开发端口

如果需要修改端口（例如改为 8080），编辑 `vite.config.js`：
```javascript
export default {
  server: {
    port: 8080,  // 修改端口
    host: true   // 允许外部访问
  }
}
```

### 查看构建分析

```powershell
npm run build -- --report
```

---

## 🌐 访问地址

### 本地访问

- **HTTPS**: https://localhost:9007
- **HTTP**: http://localhost:9007 (如果支持)

### 局域网访问

如果需要在局域网内其他设备访问：

1. 修改 `vite.config.js`：
```javascript
server: {
  host: '0.0.0.0',  // 允许外部访问
  port: 9007
}
```

2. 重启服务

3. 使用本机 IP 访问：
```
https://192.168.x.x:9007
```

---

**最后更新**: 2026-10-20  
**Node.js 版本**: v24.14.1  
**构建工具**: Vite 5.x  
**框架**: Vue.js 3.x
