# BKFlow 项目说明

## 会话初始化指令

**重要**：每次新会话开始时，必须首先读取以下文件：

1. `.claude/memory/MEMORY.md` - 项目记忆索引
2. `.claude/memory/bkflow-startup-guide.md` - 服务启动指南
3. `.claude/memory/bkflow-technical-guide.md` - 技术文档
4. `.claude/memory/bkflow-celery-worker-fix.md` - 重要修复记录

这些文件包含项目的核心配置、启动流程、已知问题和解决方案。

## 项目信息

- **项目名称**：BKFlow
- **项目路径**：`D:\program\project\BKFlow`
- **虚拟环境**：`D:\program\env\bkflow_env`
- **Python 版本**：3.11.15

## 核心原则

1. **文档是标准答案**：项目中的技术文档和启动手册是经过验证的，与之不一致时以文档为准
2. **配置的关键性**：Celery Worker 必须使用 `gevent -c 100`，不能使用 `eventlet`
3. **启动顺序很重要**：按照启动手册的顺序启动服务

## 快速操作

### 启动所有服务
参考 `.claude/memory/bkflow-startup-guide.md` 或 `BKFlow服务启动操作手册.md`

### 排查问题
参考 `.claude/memory/bkflow-technical-guide.md`
