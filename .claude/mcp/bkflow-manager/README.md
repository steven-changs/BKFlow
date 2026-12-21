# BKFlow Service Manager MCP

BKFlow 项目服务管理的 Model Context Protocol (MCP) Server。

## 功能

提供以下工具用于管理 BKFlow 服务：

- `start_service` - 启动指定服务
- `stop_service` - 停止指定服务
- `get_service_status` - 获取服务运行状态
- `start_all_services` - 启动所有服务

## 支持的服务

- `celery-worker` - Celery Worker
- `celery-beat` - Celery Beat 调度器
- `engine` - BKFlow Engine
- `frontend` - 前端服务
- `interface` - Interface 服务

## 安装

```bash
cd D:\program\project\BKFlow\.claude\mcp\bkflow-manager
npm install
```

## 配置

在 Claude Desktop 配置文件中添加：

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "bkflow-manager": {
      "command": "node",
      "args": ["D:\\program\\project\\BKFlow\\.claude\\mcp\\bkflow-manager\\index.js"]
    }
  }
}
```

## 使用示例

通过 Claude Code 调用：

```javascript
// 启动 Celery Worker
await tools.start_service({ service: 'celery-worker' });

// 查看所有服务状态
await tools.get_service_status({});

// 停止所有服务
await tools.stop_service({ service: 'all' });
```

## 技术栈

- Node.js (ES Modules)
- @modelcontextprotocol/sdk
- PowerShell (用于执行启动脚本)

## 注意事项

- 需要 Node.js 环境
- 依赖项目中的 PowerShell 启动脚本
- 进程检查基于进程名称和路径过滤
