# /skills — Skills 和 MCP 管理

查看、管理和编辑项目中的所有 Skills 和 MCP Servers。

参数：`[operation] [target]`

---

## 使用方法

```bash
/skills [operation] [target]
```

## 可用操作

### 查看列表
```bash
/skills                  # 列出所有 Skills 和 MCP Servers
/skills list             # 同上
/skills mcp              # 仅列出 MCP Servers
```

### 查看详情
```bash
/skills show <名称>      # 查看 Skill 或 MCP 的详细信息
/skills info <名称>      # 同上
```

### 编辑
```bash
/skills edit <名称>      # 编辑 Skill 或 MCP
/skills new <名称>       # 创建新的 Skill
```

### 状态检查
```bash
/skills check            # 检查所有 Skills 和 MCP 的状态
/skills doctor           # 诊断问题
```

---

## 实现逻辑

### 1. 列出所有资源

扫描以下目录：
- `.claude/skills/*/SKILL.md` - Skills
- `.claude/mcp/*/index.js` - MCP Servers

输出格式：
```
📦 BKFlow Skills & MCP 管理

✅ Skills (3)
  1. startup - BKFlow 服务管理
     路径: .claude/skills/startup/SKILL.md
     
  2. git - Git 智能管理
     路径: .claude/skills/git/SKILL.md
     
  3. skills - Skills 和 MCP 管理
     路径: .claude/skills/skills/SKILL.md

🔌 MCP Servers (1)
  1. bkflow-manager - BKFlow 服务管理 MCP
     路径: .claude/mcp/bkflow-manager/index.js
     状态: ✅ 已连接
     
总计: 3 Skills, 1 MCP Server
```

---

### 2. 查看详情

读取并显示 Skill 或 MCP 的完整信息：

**对于 Skill:**
```bash
/skills show startup
```

输出：
```
📄 Skill: startup

路径: .claude/skills/startup/SKILL.md

描述: BKFlow 服务管理 - 快速启动和管理 BKFlow 项目的各种服务

可用命令:
  /startup status              # 查看服务状态
  /startup <service>           # 启动服务
  /startup stop <service>      # 停止服务
  /startup all                 # 启动所有服务
  /startup close               # 关闭所有服务

依赖:
  - MCP Server: bkflow-manager
  - 启动脚本: scripts/start-*.ps1

相关文档:
  - [[bkflow-startup-guide]]

[查看完整文档] [编辑]
```

**对于 MCP:**
```bash
/skills show bkflow-manager
```

输出：
```
🔌 MCP Server: bkflow-manager

路径: .claude/mcp/bkflow-manager/index.js
状态: ✅ 已连接
PID: 12345

提供的工具 (4):
  1. get_service_status - 获取服务运行状态
  2. start_service - 启动指定服务
  3. start_all_services - 启动所有服务
  4. stop_service - 停止服务

配置:
  项目路径: D:\program\project\BKFlow
  
使用方:
  - Skill: startup

[查看代码] [重启] [编辑]
```

---

### 3. 编辑功能

```bash
/skills edit startup
```

操作：
1. 读取 `.claude/skills/startup/SKILL.md`
2. 使用 Read 工具显示内容
3. 提供编辑建议
4. 使用 Edit 工具修改

---

### 4. 创建新 Skill

```bash
/skills new ports
```

操作：
1. 创建目录 `.claude/skills/ports/`
2. 生成 `SKILL.md` 模板
3. 提供编辑指导

模板：
```markdown
# /ports — 端口检查和管理

描述这个 Skill 的功能。

参数：`[operation] [target]`

---

## 使用方法

\`\`\`bash
/ports [operation] [target]
\`\`\`

## 可用操作

### 操作 1
\`\`\`bash
/ports check
\`\`\`

描述操作功能...

---

## 实现逻辑

描述如何实现...

---

## 依赖

- 工具/MCP
- 相关文档

---

## 示例

示例场景...
```

---

### 5. 状态检查

```bash
/skills check
```

检查项：
- ✅ Skill 文件存在且格式正确
- ✅ MCP Server 进程运行中
- ✅ MCP 配置文件正确
- ⚠️ Skill 引用的 MCP 是否存在
- ⚠️ MCP 是否有 Skill 使用

输出：
```
🔍 Skills & MCP 健康检查

✅ Skills 检查
  ✅ startup - 正常
  ✅ git - 正常
  ✅ skills - 正常 (当前)

🔌 MCP Servers 检查
  ✅ bkflow-manager - 运行中 (PID: 12345)
  
🔗 依赖关系检查
  ✅ startup → bkflow-manager (正常)
  
📊 总结
  Skills: 3 个，全部正常
  MCP: 1 个，全部运行中
  依赖: 1 个，全部正常
  
🎉 所有检查通过！
```

---

### 6. 诊断问题

```bash
/skills doctor
```

深度检查：
1. 检查 Skill 文件格式
2. 检查 MCP 配置
3. 检查依赖关系
4. 检查文件权限
5. 检查路径正确性

发现问题时提供修复建议。

---

## 实现细节

### 扫描 Skills

```bash
# 使用 Glob 查找所有 Skill
find .claude/skills -name "SKILL.md"
```

返回：
```
.claude/skills/startup/SKILL.md
.claude/skills/git/SKILL.md
.claude/skills/skills/SKILL.md
```

### 扫描 MCP Servers

```bash
# 查找所有 MCP
find .claude/mcp -name "index.js"
```

返回：
```
.claude/mcp/bkflow-manager/index.js
```

### 读取 MCP 配置

```bash
# 读取全局 MCP 配置
cat ~/.claude.json
```

检查哪些 MCP 已注册。

### 检查 MCP 状态

```bash
# 尝试调用 MCP 工具
# 成功 = 运行中
# 失败 = 未运行或有问题
```

---

## 输出格式

### 列表视图（简洁）

```
📦 Skills & MCP 

Skills (3):
  1. startup     - 服务管理
  2. git         - Git 智能管理  
  3. skills      - Skills 管理

MCP (1):
  1. bkflow-manager ✅
```

### 详细视图

```
📦 BKFlow Skills & MCP 管理

✅ Skills (3)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 1. startup - BKFlow 服务管理
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

快速启动和管理 BKFlow 项目的各种服务。

命令:
  /startup status              查看服务状态
  /startup <service>           启动服务
  /startup all                 启动所有服务
  /startup stop <service>      停止服务
  /startup close               关闭所有服务

路径: .claude/skills/startup/SKILL.md
依赖: bkflow-manager (MCP)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 2. git - Git 智能管理
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

基于项目 Git 画像和决策树，提供智能化的 Git 操作。

命令:
  /git status                  完整状态分析
  /git find <文件>             查找文件
  /git conflicts               分析冲突
  /git sync                    同步分支
  /git commit                  规范提交
  ... (29 个命令)

路径: .claude/skills/git/SKILL.md
依赖: 无

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 3. skills - Skills 和 MCP 管理
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

查看、管理和编辑项目中的所有 Skills 和 MCP。

命令:
  /skills                      列出所有
  /skills show <名称>          查看详情
  /skills edit <名称>          编辑
  /skills check                健康检查

路径: .claude/skills/skills/SKILL.md (当前)
依赖: 无

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔌 MCP Servers (1)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔌 1. bkflow-manager - BKFlow 服务管理
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

状态: ✅ 运行中

提供的工具 (4):
  • get_service_status      获取服务状态
  • start_service           启动服务
  • start_all_services      启动所有服务
  • stop_service            停止服务

路径: .claude/mcp/bkflow-manager/index.js
使用方: startup (Skill)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 总计
  Skills:      3 个
  MCP Servers: 1 个
  健康状态:    ✅ 全部正常
```

---

## 使用场景

### 场景 1: 快速查看所有可用功能

```bash
/skills
```

**用途：** 
- 新会话开始时快速了解有哪些工具
- 忘记命令时查看

---

### 场景 2: 修改现有 Skill

```bash
/skills show startup
/skills edit startup
```

**用途：**
- 查看当前配置
- 修改命令
- 添加新功能

---

### 场景 3: 创建新 Skill

```bash
/skills new ports
```

**用途：**
- 快速搭建新 Skill 框架
- 保持一致的格式

---

### 场景 4: 排查问题

```bash
/skills check
/skills doctor
```

**用途：**
- MCP 没响应
- Skill 不工作
- 依赖关系混乱

---

## 高级功能

### 依赖图谱

```bash
/skills graph
```

显示 Skills 和 MCP 的依赖关系：

```
Skills & MCP 依赖图谱

startup (Skill)
  └─→ bkflow-manager (MCP)
       └─→ scripts/start-*.ps1
       └─→ scripts/stop-all.ps1

git (Skill)
  └─→ [[git-project-profile]] (Memory)
  └─→ [[git-decision-tree]] (Memory)
  └─→ [[git-conflict-resolution-log]] (Memory)

skills (Skill)
  └─→ (无依赖)
```

---

### 统计信息

```bash
/skills stats
```

```
📊 Skills & MCP 统计

创建时间线:
  2026-10-09: startup, bkflow-manager, skills, git

使用频率 (预估):
  🔥 startup - 高频 (每天)
  📅 git - 中频 (每周)
  🔧 skills - 低频 (偶尔)

覆盖领域:
  ✅ 服务管理
  ✅ Git 操作
  ✅ 工具管理
  ⏳ 端口检查 (计划中)
  ⏳ 数据库管理 (计划中)
  ⏳ 日志查看 (计划中)
```

---

## 注意事项

1. **只读取项目内的 Skills** - `.claude/skills/`
2. **只读取项目内的 MCP** - `.claude/mcp/`
3. **检查全局 MCP 配置** - `~/.claude.json`
4. **编辑操作需确认** - 避免误修改

---

## 扩展性

### 支持的资源类型

当前：
- ✅ Skills
- ✅ MCP Servers

未来可扩展：
- Memory 文档
- 配置文件
- 脚本文件

---

## 实现优先级

### Phase 1: 基础功能 (必需)
- `/skills` - 列出所有
- `/skills show <名称>` - 查看详情

### Phase 2: 管理功能 (重要)
- `/skills edit <名称>` - 编辑
- `/skills check` - 健康检查

### Phase 3: 高级功能 (可选)
- `/skills new <名称>` - 创建新 Skill
- `/skills graph` - 依赖图谱
- `/skills stats` - 统计信息
- `/skills doctor` - 深度诊断

---

## 参考

- Skills 位置: `.claude/skills/*/SKILL.md`
- MCP 位置: `.claude/mcp/*/index.js`
- MCP 配置: `~/.claude.json`
