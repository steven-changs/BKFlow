# Assets Directory

> 资源文件和文档模板

---

## 📂 目录结构

```
assets/
├── templates/        # 文档模板
├── screenshots/      # 截图和图片
├── exports/          # 导出文件
└── README.md         # 本文档
```

---

## 🎯 目录说明

### templates/ - 文档模板
**用途**: 存放各类文档模板

**已有模板**:
```
templates/
├── adr-template.md              # 架构决策记录模板
├── lesson-template.md           # 经验教训模板
├── feature-requirement.md       # 功能需求模板
├── bug-report.md               # Bug 报告模板
├── module-design.md            # 模块设计模板
└── session-archive.md          # 会话归档模板
```

**使用方法**:
```bash
# 复制模板到目标位置
cp .codecc/assets/templates/adr-template.md .codecc/architecture/adr/001-my-decision.md
```

**当前状态**: ✅ 部分已创建

---

### screenshots/ - 截图和图片
**用途**: 存放文档中使用的截图和图片

**建议分类**:
```
screenshots/
├── architecture/    # 架构图
├── ui/             # 界面截图
├── errors/         # 错误截图
└── workflows/      # 流程图
```

**命名规范**:
- 使用描述性名称: `celery-worker-status.png`
- 包含日期: `2024-12-02-login-page.png`
- 使用 kebab-case: `user-preference-settings.png`

**Git 管理**:
- 建议不提交到 Git（文件较大）
- 或使用 Git LFS
- 在 `.gitignore` 中配置

**当前状态**: 📝 待补充

---

### exports/ - 导出文件
**用途**: 存放各类导出的数据和报告

**建议分类**:
```
exports/
├── reports/        # 分析报告
├── data/          # 数据导出
├── configs/       # 配置导出
└── logs/          # 日志导出
```

**使用场景**:
- 数据库查询结果导出
- 系统配置备份
- 分析报告生成
- 日志归档

**Git 管理**:
- 不提交到 Git
- 在 `.gitignore` 中配置

**当前状态**: 📝 待补充

---

## 📝 使用指南

### 使用文档模板

#### 方法1: 直接复制
```bash
# 复制 ADR 模板
cp .codecc/assets/templates/adr-template.md .codecc/architecture/adr/001-my-decision.md

# 复制 Lesson 模板
cp .codecc/assets/templates/lesson-template.md .codecc/knowledge/lessons/001-my-lesson.md
```

#### 方法2: 使用脚本（待开发）
```bash
# 创建新的 ADR
.codecc/scripts/config/create-adr.ps1 -Title "Use Redis as Broker"

# 创建新的 Lesson
.codecc/scripts/config/create-lesson.ps1 -Title "Celery Worker Issue"
```

---

### 添加截图

#### 截图流程
1. **截取图片**
   - 使用截图工具
   - 确保清晰度

2. **处理图片**
   - 裁剪无关内容
   - 添加必要标注
   - 压缩大小（< 500KB）

3. **保存图片**
   ```bash
   # 保存到对应分类
   .codecc/assets/screenshots/architecture/system-overview.png
   ```

4. **在文档中引用**
   ```markdown
   ![系统架构](../../assets/screenshots/architecture/system-overview.png)
   ```

---

### 导出数据

#### 数据库导出示例
```bash
# 导出到 exports/data/
mysqldump -u root -p bkflow > .codecc/assets/exports/data/bkflow-backup-2024-12-02.sql
```

#### 配置导出示例
```bash
# 导出配置到 exports/configs/
cp config/dev.py .codecc/assets/exports/configs/dev-config-2024-12-02.py
```

---

## 🔗 模板说明

### ADR 模板
**位置**: `templates/adr-template.md`  
**用途**: 创建架构决策记录  
**目标位置**: `architecture/adr/`

### Lesson 模板
**位置**: `templates/lesson-template.md`  
**用途**: 记录经验教训  
**目标位置**: `knowledge/lessons/`

### 功能需求模板
**位置**: `templates/feature-requirement.md`  
**用途**: 编写功能需求文档  
**目标位置**: `requirements/features/`

### Bug 报告模板
**位置**: `templates/bug-report.md`  
**用途**: 记录 Bug 信息  
**目标位置**: `requirements/bugs/`

### 模块设计模板
**位置**: `templates/module-design.md`  
**用途**: 编写模块设计文档  
**目标位置**: `architecture/modules/`

---

## 📊 当前状态

**已有内容**:
- ✅ templates/ - 2个模板已创建
- ✅ 目录结构已创建

**待补充内容**:
- [ ] 补充其他文档模板
- [ ] 添加截图（按需）
- [ ] 配置 .gitignore

**建议优先级**:
1. P1: 补充常用模板（功能需求、Bug 报告）
2. P2: 按需添加截图
3. P3: 建立导出文件管理规范

---

## 💡 最佳实践

### 模板管理
- ✅ 保持模板简洁明了
- ✅ 定期更新模板
- ✅ 提供使用示例
- ❌ 不要让模板过于复杂

### 截图管理
- ✅ 使用描述性文件名
- ✅ 压缩图片大小
- ✅ 添加必要标注
- ❌ 不要截取敏感信息

### 导出文件管理
- ✅ 按日期归档
- ✅ 定期清理旧文件
- ✅ 不提交到 Git
- ❌ 不要存储敏感数据

---

## 🔒 安全注意事项

### 敏感信息
- ❌ 不要截图包含密码、密钥
- ❌ 不要导出包含真实用户数据
- ❌ 不要上传敏感配置

### Git 配置
建议在 `.gitignore` 添加：
```gitignore
# Assets
.codecc/assets/screenshots/
.codecc/assets/exports/

# 但保留模板
!.codecc/assets/templates/
```

---

**快速导航**: [返回 .codecc](..) | [查看模板列表](./templates/)
