# 上传文件说明

**目录**：`D:\program\project\BAK1\BKFlow\.codecc\需求\10、全局变量配置\上传文件`

---

## 📦 已准备的文件清单

| 文件 | 大小 | 来源 | 说明 |
|------|------|------|------|
| favicon.ico | 2.4 KB | frontend/favicon.ico | 网站图标（32x32） |
| logo.png | 31.9 KB | static/core/images/bkflow.png | BKFlow Logo |
| brand.png | 31.9 KB | static/core/images/bkflow.png | 品牌图（复用logo） |
| base.js | - | 新创建 | 全局配置文件（路径：bk_flow_engine） |

---

## 📋 文件说明

### 1. favicon.ico
- **用途**：网站图标
- **格式**：ICO
- **尺寸**：32x32
- **URL路径**：`{bkRepoUrl}/bk_flow/favicon.ico`

### 2. logo.png
- **用途**：产品Logo
- **格式**：PNG
- **尺寸**：约200x50
- **URL路径**：`{bkRepoUrl}/bk_flow/logo.png`

### 3. brand.png
- **用途**：品牌图
- **格式**：PNG
- **说明**：当前复用了logo.png（项目中没有独立的brand图）
- **URL路径**：`{bkRepoUrl}/bk_flow/brand.png`

### 4. base.js
- **用途**：全局配置文件
- **格式**：JavaScript
- **内容**：
  - 产品名称：蓝鲸流程服务 / BK Flow
  - 品牌名称：蓝鲸智云
  - 版本号：1.11.15
  - 页脚链接：社区风格（技术支持、社区论坛、产品官网）
  - 国际化：中英文双语
- **URL路径**：`{bkRepoUrl}/bk_flow/base.js`

---

## 🎯 上传目标路径

### bk-dev 环境（开发测试）
```
http://bkrepo.bk-dev.woa.com/generic/blueking/bk-config/bk_flow_engine/
├── favicon.ico
├── logo.png
├── brand.png
└── base.js
```

### stage 环境（预发布）
```
https://bkrepo.woa.com/generic/bkee/bk-stage-config/bk_flow_engine/
├── favicon.ico
├── logo.png
├── brand.png
└── base.js
```

**注意**：stage 环境需要修改 base.js 中的配置：
- brandName 改为：`蓝鲸`（简称）
- footerLinks 改为企微链接

### 生产环境
```
https://staticfile.woa.com/bk-config/bk_flow_engine/
├── favicon.ico
├── logo.png
├── brand.png
└── base.js
```

**注意**：生产环境配置同 stage

---

## 📞 联系上传

### 负责人
- **配置准备**：herazhang
- **上云环境**：alickchen（stage、生产）
- **其他环境**：v_ljiawenli（bk-dev 等）

### 上传流程
1. 将此目录打包发送给对应负责人
2. 说明目标环境和路径
3. 确认上传完成后测试访问

---

## ✅ 验证方法

上传完成后，在容器内验证：

```bash
# 设置环境变量（根据实际环境）
export BK_PAAS_SHARED_RES_URL="http://bkrepo.bk-dev.woa.com"

# 测试配置文件
curl -I "${BK_PAAS_SHARED_RES_URL}/generic/blueking/bk-config/bk_flow_engine/base.js"

# 查看配置内容
curl -s "${BK_PAAS_SHARED_RES_URL}/generic/blueking/bk-config/bk_flow_engine/base.js"

# 测试图片资源
curl -I "${BK_PAAS_SHARED_RES_URL}/generic/blueking/bk-config/bk_flow_engine/favicon.ico"
curl -I "${BK_PAAS_SHARED_RES_URL}/generic/blueking/bk-config/bk_flow_engine/logo.png"
```

预期结果：所有文件返回 `HTTP/1.1 200 OK`

---

## 📝 注意事项

1. **版本号**：当前使用 `1.11.15`（来自 app_desc.yaml），如需修改请编辑 base.js
2. **品牌名称**：开发环境使用"蓝鲸智云"，上云环境使用"蓝鲸"
3. **页脚链接**：开发环境使用社区链接，上云环境使用企微链接
4. **路径确认**：✅ 使用 `bk_flow_engine`（与 app_code 一致）

---

## 🔄 后续更新

如需修改配置：
1. 编辑 `base.js` 文件
2. 重新上传到 bkrepo
3. 前端无需重新部署（刷新页面即可）

---

**准备完成时间**：2026-11-11  
**状态**：✅ 已就绪，等待上传
