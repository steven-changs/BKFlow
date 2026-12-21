# BKFlow 项目记忆索引

## 📚 文档引用

### 架构理解
- [蓝鲸 PaaS 和 SaaS 架构解析](blueking-paas-saas-architecture.md) — PaaS/SaaS 概念、S-mart 包部署流程、KMS 集成方式全面讲解

### 服务启动
- [BKFlow服务启动操作手册](bkflow-startup-guide.md) — 完整的启动流程、Skill 使用方法和常见问题解决方案（推荐使用 /startup Skill）
- [BKFlow技术文档](bkflow-technical-guide.md) — 完整技术文档，包含配置、原理、问题排查
- [Celery Worker修复记录](bkflow-celery-worker-fix.md) — 启动脚本的关键修复和教训（eventlet → gevent）
- [Celery Worker启动脚本修复](celery-worker-startup-fix.md) — 输出重定向问题修复（2026-10-20）
- [MCP前端检测修复](mcp-frontend-detection-fix.md) — MCP 服务检测问题和解决方案

### Git 管理
- [Git项目画像](git-project-profile.md) — BKFlow 项目的 Git 结构、分支策略和提交规范
- [Git决策树](git-decision-tree.md) — Git 问题诊断和处理的标准决策树
- [Git冲突解决日志](git-conflict-resolution-log.md) — 历史 Git 冲突和解决方案记录

### 测试经验
- [S1 执行丢失测试经验](bkflow-s1-test-experience.md) — 消息队列、格式、本地环境限制和解决方案

## 🎯 快速定位

### 需要启动服务？
→ 查看 [[bkflow-startup-guide]]

### 需要排查问题？
→ 查看 [[bkflow-technical-guide]]

### 需要了解修复历史？
→ 查看 [[bkflow-celery-worker-fix]]

## 📝 重要提醒

1. **启动脚本必须使用 `scripts/` 目录下的脚本**，不要手动设置环境变量
2. **Celery Worker 必须使用 gevent 池和 -c 100 并发**，不要使用 eventlet
3. **文档是验证过的标准答案**，实际配置与文档不一致时，以文档为准
