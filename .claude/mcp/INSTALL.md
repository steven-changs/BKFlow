# BKFlow MCP + Skill 安装指南

## ✅ 已完成的步骤

1. ✅ 创建 MCP Server 代码和配置
2. ✅ 创建 Skill 定义
3. ✅ 安装 npm 依赖
4. ✅ 创建 `.mcp.json` 配置文件（项目根目录）

## 📋 Claude Code CLI 配置方式

你使用的是 **Claude Code CLI**，配置方式有两种：

### 方式 1：使用 `.mcp.json`（推荐，已完成）

项目根目录下的 `.mcp.json` 文件会自动加载：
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

✅ 此文件已创建在：`D:\program\project\BKFlow\.mcp.json`

### 方式 2：使用 `--mcp-config` 参数

也可以通过命令行参数加载：
```bash
claude --mcp-config .mcp.json
```

### 3. 验证安装

重启后，在 Claude Code 中测试：

```bash
# 方式 1：使用 Skill（推荐）
/startup status

# 方式 2：直接请求
"查看 BKFlow 服务状态"
```

如果看到类似以下输出，说明安装成功：
```
📊 BKFlow Services Status:

❌ celery-worker: Not running
❌ celery-beat: Not running
...
```

### 4. 使用示例

```bash
# 查看服务状态
/startup status

# 启动 Celery Worker
/startup celery-worker

# 启动所有服务
/startup all

# 停止指定服务
/startup stop celery-worker

# 停止所有服务
/startup stop all
```

## 🔧 故障排查

### MCP Server 未加载

**症状**：使用 `/startup` 时提示未找到该 Skill

**解决方法**：
1. 检查配置文件路径是否正确
2. 确认 JSON 格式正确（使用 JSON 验证器）
3. 重启 Claude Desktop
4. 查看 Claude Desktop 日志

### 服务启动失败

**症状**：命令执行但服务未启动

**可能原因**：
1. 虚拟环境未激活
2. PowerShell 脚本路径错误
3. 端口被占用

**解决方法**：
- 检查 `.claude/mcp/bkflow-manager/index.js` 中的 `PROJECT_ROOT` 路径
- 手动运行对应的 PowerShell 脚本验证

### Node.js 版本问题

**要求**：Node.js 14+ (推荐 16+)

**检查版本**：
```bash
node --version
```

## 📝 文件结构

```
BKFlow/
├── .claude/
│   ├── mcp/
│   │   ├── config.json                          # MCP 配置（参考）
│   │   └── bkflow-manager/
│   │       ├── package.json                     # npm 配置
│   │       ├── index.js                         # MCP Server 主程序
│   │       ├── README.md                        # 文档
│   │       └── node_modules/                    # 依赖包
│   └── skills/
│       └── startup.md                           # Startup Skill 定义
└── scripts/                                     # 原有启动脚本
```

## 🎯 下一步优化

未来可以扩展的功能：

1. **日志查看工具**
   - `view_logs` - 实时查看服务日志
   - `search_logs` - 搜索错误日志

2. **数据库工具**
   - `query_database` - 快速查询数据
   - `migration_status` - 检查迁移状态

3. **开发辅助**
   - `run_tests` - 运行测试
   - `code_template` - 生成代码模板

## 📞 需要帮助？

- 查看 `.claude/memory/bkflow-startup-guide.md` - 启动指南
- 查看 `.claude/memory/bkflow-technical-guide.md` - 技术文档
- 询问我进行排查
