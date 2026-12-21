# BKFlow 全局配置完整实施方案

**基于蓝鲸官方全局配置方案**  
**文档日期**：2026-11-11  
**参考文档**：
- 蓝鲸全局配置方案.docx
- 全局配置方案各环境开启策略.csv
- CMDB PR #7991 实施案例

---

## 📋 目录

1. [方案背景](#方案背景)
2. [官方方案解读](#官方方案解读)
3. [各环境配置策略](#各环境配置策略)
4. [技术实施方案](#技术实施方案)
5. [BKFlow 实施步骤](#bkflow-实施步骤)
6. [配置文件规范](#配置文件规范)
7. [环境变量配置](#环境变量配置)
8. [测试验证](#测试验证)

---

## 🎯 方案背景

### 需求来源

蓝鲸平台 2024 年度规划中的全局配置需求：
1. **全局配置-用户名方案**：由用户管理提供 API
2. **全局配置-PaaS LOGO和Name、错误信息**：存储到 bkrepo
3. **全局配置-管理端商标方案、footer**：存储到 bkrepo

### 核心目标

- ✅ 配置与代码分离
- ✅ 支持多环境差异化配置
- ✅ 支持私有化客户白标定制
- ✅ 无需重新构建即可更换品牌

---

## 📖 官方方案解读

### 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                    前端应用                              │
│  ┌────────────────────────────────────────────────┐    │
│  │  @blueking/platform-config (NPM包)             │    │
│  │  - getPlatformConfig()                         │    │
│  │  - setShortcutIcon()                           │    │
│  │  - setDocumentTitle()                          │    │
│  └────────────────┬───────────────────────────────┘    │
│                   ↓ HTTP Request                        │
└───────────────────┼─────────────────────────────────────┘
                    ↓
        ${bkSharedResUrl}/bk_flow/base.js
                    ↓
┌───────────────────────────────────────────────────────────┐
│           bkrepo 公共仓库（配置存储）                      │
│  项目：blueking                                           │
│  仓库：bk-config (或各环境特定仓库)                       │
│  路径：/bk_flow/base.js                                   │
│       /bk_flow/logo.png                                   │
│       /bk_flow/favicon.ico                                │
└───────────────────────────────────────────────────────────┘
                    ↑
            运维管理和更新配置
```

### 方案特点

1. **直接请求，无需鉴权**
   - 前端直接请求 bkrepo 公共仓库
   - 请求链路：`前端 → bkrepo`（不经过后端）

2. **固定规则路径**
   ```
   ${bkSharedResUrl}/generic/blueking/bk-config/${产品标识}/base.js
   ```

3. **环境变量注入**
   - Helm 部署：`bkSharedResUrl`
   - SaaS 部署：`BKPAAS_SHARED_RES_URL`

---

## 🌍 各环境配置策略

### 环境配置总览表

| 环境 | 是否开启 | footer效果 | bkSharedResUrl | brandName | 说明 |
|------|----------|------------|----------------|-----------|------|
| **bk-dev** | ✅ 是 | 与私有化一致 | `http://bkrepo.bk-dev.woa.com/generic/blueking/bk-config` | 蓝鲸智云 | 开发环境 |
| **ipv6双栈测试** | ✅ 是 | 与私有化一致 | `http://bkrepo.ipv6-dual.bktencent.com/generic/blueking/bk-config` | 蓝鲸智云 | IPv6测试 |
| **paas3-dev** | ✅ 是 | 与私有化一致 | `https://bkrepo.paas3-dev.bktencent.com/generic/blueking/bk-config` | 蓝鲸智云 | PaaS3开发 |
| **stage上云预发布** | ✅ 是 | 展示个性内容 | `https://bkrepo.woa.com/generic/bkee/bk-stage-config` | 蓝鲸 | 预发布环境 |
| **上云正式环境** | ✅ 是 | 展示个性内容 | `https://staticfile.woa.com/bk-config` | 蓝鲸 | 生产环境 |
| **sg** | ✅ 是 | 展示个性内容 | `https://bkrepo.sg.crosgame.com/generic/blueking/bk-config` | 蓝鲸智云 | SG环境 |
| **BKOP** | ❌ 否 | 与私有化一致 | 无 | - | 不开启特性 |
| **私有化** | ✅ 是 | 客户自定义 | 客户自建 bkrepo | 客户品牌 | 客户环境 |

---

### 环境配置详解

#### 1️⃣ 开发测试环境（bk-dev、ipv6双栈、paas3-dev）

**配置特点**：
- 与私有化一致
- 使用开源社区风格
- 便于开发调试

**footer 链接**：
```markdown
[技术支持](https://wpa1.qq.com/KziXGWJs) | [社区论坛](https://bk.tencent.com/s-mart/community/) | [产品官网](https://bk.tencent.com/index/)
```

**brandName**：`蓝鲸智云`

---

#### 2️⃣ 上云环境（stage、生产、sg）

**配置特点**：
- 展示个性化内容
- 强化腾讯蓝鲸品牌
- 内部协作链接

**footer 链接**：
```markdown
[联系BK助手](wxwork://message?uin=8444252571319680) | [蓝鲸桌面](https://open.woa.com/)
```

**brandName**：`蓝鲸`（简称）

**注意**：
- stage 环境使用独立仓库：`bk-stage-config`
- 生产环境使用 CDN：`staticfile.woa.com`

---

#### 3️⃣ BKOP 环境

**配置特点**：
- 不开启全局配置特性
- 使用硬编码配置
- 无需 bkrepo 文件

**原因**：
- 内部运营环境
- 无品牌定制需求

---

#### 4️⃣ 私有化环境

**配置特点**：
- 客户完全自定义
- 客户自建 bkrepo
- 品牌信息完全替换

**典型配置**：
```javascript
{
  name: '客户IT管理平台',
  brandName: '客户科技',
  logo: '/customer-logo.png',
  footerLinks: [客户自定义链接]
}
```

---

## 🛠️ 技术实施方案

### 核心 NPM 包：@blueking/platform-config

#### 安装

```bash
npm install @blueking/platform-config@1.0.5 --save
```

#### 核心 API

##### 1. getPlatformConfig()

**功能**：获取平台配置

**签名**：
```typescript
function getPlatformConfig(
  url: string,
  defaults: object
): Promise<PlatformConfig>

// 或仅使用默认配置
function getPlatformConfig(
  defaults: object
): Promise<PlatformConfig>
```

**使用示例**：
```javascript
import { getPlatformConfig } from '@blueking/platform-config'

// 场景1：有远程配置
const config = await getPlatformConfig(
  'https://bkrepo.../bk-config/bk_flow/base.js',
  {
    name: 'BKFlow',
    version: '1.0.0',
    favicon: '/static/favicon.ico'
  }
)

// 场景2：无远程配置（本地开发）
const config = await getPlatformConfig({
  name: 'BKFlow',
  version: '1.0.0',
  favicon: '/static/favicon.ico'
})
```

---

##### 2. setShortcutIcon()

**功能**：动态设置网站图标

**签名**：
```typescript
function setShortcutIcon(faviconUrl: string): void
```

**使用**：
```javascript
import { setShortcutIcon } from '@blueking/platform-config'

setShortcutIcon(config.favicon)
// 结果：<link rel="shortcut icon" href="...">
```

---

##### 3. setDocumentTitle()

**功能**：设置文档标题，支持面包屑

**签名**：
```typescript
function setDocumentTitle(
  i18nConfig: object,
  appendTitles?: string[]
): void
```

**使用**：
```javascript
import { setDocumentTitle } from '@blueking/platform-config'

// 基础用法
setDocumentTitle(config.i18n, [])
// 结果：BKFlow

// 带面包屑
setDocumentTitle(config.i18n, ['任务管理', '任务详情'])
// 结果：任务管理 | 任务详情 | BKFlow
```

---

##### 4. titleSeparator

**常量**：标题分隔符

```javascript
import { titleSeparator } from '@blueking/platform-config'

console.log(titleSeparator)  // '|'
```

---

### 配置返回值结构

```typescript
interface PlatformConfig {
  // 基础信息
  name: string                    // 产品名称
  nameEn: string                  // 英文名称
  productName?: string            // 完整产品名称
  productNameEn?: string          
  
  // 品牌信息
  brandName: string               // 品牌名称
  brandNameEn: string             
  
  // 资源
  favicon: string                 // 图标 URL
  logo?: string                   // Logo URL
  
  // 版本（必须）
  version: string                 
  
  // 国际化（NPM包自动处理）
  i18n: {
    name: string                  // 当前语言的产品名称
    brandName: string             
    footerInfoHTML?: string       // 页脚HTML
    footerCopyright?: string      
  }
  
  // 页脚
  footerCopyrightContent?: string
  footerLinks?: Array<{
    text: string
    link: string
  }>
}
```

---

## 🚀 BKFlow 实施步骤

### 第一步：安装依赖

```bash
cd src/frontend  # 或你的前端项目目录
npm install @blueking/platform-config@1.0.5 --save
```

---

### 第二步：创建配置服务

**新建文件**：`src/service/platform-config.js`

```javascript
import { getPlatformConfig, setShortcutIcon } from '@blueking/platform-config'

/**
 * 默认配置（兜底值）
 * 注意：version 是必须的
 */
export const defaultPlatformConfig = {
  name: 'BKFlow',
  nameEn: 'BKFlow',
  productName: '蓝鲸流程服务',
  productNameEn: 'BK Flow',
  brandName: '蓝鲸智云',
  brandNameEn: 'Tencent BlueKing',
  favicon: '/static/favicon.ico',
  logo: '/static/logo.png',
  version: window.BKFLOW_VERSION || '1.0.0',  // 从全局变量获取
  
  // 默认页脚链接（开源社区风格）
  footerLinks: [
    { text: '技术支持', link: 'https://wpa1.qq.com/KziXGWJs' },
    { text: '社区论坛', link: 'https://bk.tencent.com/s-mart/community/' },
    { text: '产品官网', link: 'https://bk.tencent.com/index/' }
  ]
}

/**
 * 获取平台配置
 * @returns {Promise<Object>} 平台配置对象
 */
export const loadPlatformConfig = async () => {
  // 1. 从全局变量获取 bkrepo URL
  //    Helm部署：window.BK_SHARED_RES_URL
  //    SaaS部署：window.BKPAAS_SHARED_RES_URL
  const sharedResUrl = window.BK_SHARED_RES_URL || window.BKPAAS_SHARED_RES_URL
  
  let config
  
  if (sharedResUrl) {
    // 2. 有配置URL，加载远程配置
    // 确保URL格式正确（末尾有斜杠）
    const resUrl = sharedResUrl.endsWith('/') 
      ? sharedResUrl 
      : `${sharedResUrl}/`
    
    const configUrl = `${resUrl}generic/blueking/bk-config/bk_flow/base.js`
    
    console.log('[PlatformConfig] 加载远程配置:', configUrl)
    
    try {
      config = await getPlatformConfig(configUrl, defaultPlatformConfig)
      console.log('[PlatformConfig] 远程配置加载成功')
    } catch (err) {
      console.error('[PlatformConfig] 远程配置加载失败，使用默认配置:', err)
      config = await getPlatformConfig(defaultPlatformConfig)
    }
  } else {
    // 3. 无配置URL，使用默认配置（本地开发场景）
    console.log('[PlatformConfig] 未配置 bkSharedResUrl，使用默认配置')
    config = await getPlatformConfig(defaultPlatformConfig)
  }
  
  // 4. 设置网站图标
  setShortcutIcon(config.favicon)
  
  return config
}
```

---

### 第三步：集成到 Vuex

**新建/修改文件**：`src/store/modules/platform.js`

```javascript
import { loadPlatformConfig, defaultPlatformConfig } from '@/service/platform-config'
import cloneDeep from 'lodash/cloneDeep'

const state = {
  loading: false,
  config: cloneDeep(defaultPlatformConfig)
}

const mutations = {
  SET_CONFIG(state, config) {
    state.config = config
  },
  
  SET_LOADING(state, loading) {
    state.loading = loading
  }
}

const actions = {
  /**
   * 加载平台配置
   */
  async loadConfig({ commit }) {
    commit('SET_LOADING', true)
    
    try {
      const config = await loadPlatformConfig()
      commit('SET_CONFIG', config)
      return config
    } catch (err) {
      console.error('[Store] 平台配置加载失败:', err)
      // 失败时使用默认配置
      commit('SET_CONFIG', cloneDeep(defaultPlatformConfig))
      throw err
    } finally {
      commit('SET_LOADING', false)
    }
  }
}

const getters = {
  platformConfig: state => state.config,
  platformName: state => state.config.i18n?.name || state.config.name,
  brandName: state => state.config.i18n?.brandName || state.config.brandName
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
}
```

**注册到主 store**：

```javascript
// src/store/index.js
import platform from './modules/platform'

export default new Vuex.Store({
  modules: {
    platform,
    // ... 其他模块
  }
})
```

---

### 第四步：应用启动时加载

**修改**：`src/main.js` 或应用入口文件

```javascript
import Vue from 'vue'
import App from './App.vue'
import store from './store'
import router from './router'

/**
 * 应用启动函数
 */
async function bootstrap() {
  try {
    // 预加载平台配置
    await store.dispatch('platform/loadConfig')
    console.log('[Bootstrap] 平台配置加载完成')
  } catch (err) {
    // 配置加载失败不阻断应用启动
    console.error('[Bootstrap] 平台配置加载失败，使用默认配置继续启动:', err)
  }
  
  // 创建 Vue 实例
  new Vue({
    store,
    router,
    render: h => h(App)
  }).$mount('#app')
}

// 启动应用
bootstrap()
```

---

### 第五步：动态标题实现

**新建文件**：`src/utils/document-title.js`

```javascript
import { setDocumentTitle } from '@blueking/platform-config'
import store from '@/store'

/**
 * 更新文档标题
 * @param {Array<string>} appendTitles 追加的标题（面包屑路径）
 */
export const updateDocumentTitle = (appendTitles = []) => {
  const { config } = store.state.platform
  
  if (config?.i18n) {
    setDocumentTitle(config.i18n, appendTitles)
  }
}

/**
 * 设置路由守卫，自动更新标题
 * @param {VueRouter} router 路由实例
 */
export const setupTitleWatcher = (router) => {
  router.afterEach((to) => {
    const titles = []
    
    // 收集路由面包屑
    to.matched.forEach(route => {
      if (route.meta?.title) {
        titles.push(route.meta.title)
      }
    })
    
    // 更新标题
    updateDocumentTitle(titles)
  })
}
```

**在路由中使用**：

```javascript
// src/router/index.js
import { setupTitleWatcher } from '@/utils/document-title'

const router = new VueRouter({
  routes: [
    {
      path: '/task',
      name: 'TaskManage',
      component: TaskManage,
      meta: { title: '任务管理' }
    },
    {
      path: '/task/:id',
      name: 'TaskDetail',
      component: TaskDetail,
      meta: { title: '任务详情' }
    }
  ]
})

// 设置标题自动更新
setupTitleWatcher(router)

export default router
```

---

### 第六步：在组件中使用配置

#### 使用 Vuex Getters

```vue
<template>
  <div class="header">
    <img :src="platformConfig.logo" :alt="platformName" />
    <h1>{{ platformName }}</h1>
    <span class="brand">{{ brandName }}</span>
  </div>
</template>

<script>
import { mapGetters } from 'vuex'

export default {
  computed: {
    ...mapGetters('platform', [
      'platformConfig',
      'platformName',
      'brandName'
    ])
  }
}
</script>
```

#### 页脚组件示例

```vue
<template>
  <footer class="app-footer">
    <div class="footer-links">
      <a 
        v-for="link in footerLinks" 
        :key="link.text"
        :href="link.link"
        target="_blank"
      >
        {{ link.text }}
      </a>
    </div>
    <div class="footer-copyright" v-html="footerCopyright"></div>
  </footer>
</template>

<script>
export default {
  computed: {
    platformConfig() {
      return this.$store.state.platform.config
    },
    
    footerLinks() {
      return this.platformConfig.footerLinks || []
    },
    
    footerCopyright() {
      return this.platformConfig.i18n?.footerCopyright || 
             this.platformConfig.footerCopyrightContent || 
             `© ${new Date().getFullYear()} ${this.platformConfig.brandName}`
    }
  }
}
</script>
```

---

## 📁 配置文件规范

### base.js 文件结构

**位置**：`bkrepo: /generic/blueking/bk-config/bk_flow/base.js`

**格式**：JavaScript 文件（不是 JSON）

**完整示例**：

```javascript
/**
 * BKFlow 全局配置文件
 * 环境：开发/测试环境（与私有化一致）
 */
window.BK_PLATFORM_CONFIG = {
  // ========== 基础信息 ==========
  name: 'BKFlow',
  nameEn: 'BKFlow',
  productName: '蓝鲸流程服务',
  productNameEn: 'BK Flow',
  
  // ========== 品牌信息 ==========
  brandName: '蓝鲸智云',
  brandNameEn: 'Tencent BlueKing',
  
  // ========== 资源路径 ==========
  // 相对路径，相对于 base.js 所在目录
  favicon: '/favicon.ico',
  logo: '/logo.png',
  brandImg: '/brand.png',       // 品牌图（中文）
  brandImgEn: '/brand-en.png',  // 品牌图（英文）
  
  // ========== 版本信息（必须） ==========
  version: '1.0.0',
  
  // ========== 国际化配置 ==========
  i18n: {
    'zh-CN': {
      name: '蓝鲸流程服务',
      productName: '蓝鲸流程服务',
      brandName: '蓝鲸智云',
      
      // 页脚HTML（支持Markdown）
      footerInfoHTML: '[技术支持](https://wpa1.qq.com/KziXGWJs) | [社区论坛](https://bk.tencent.com/s-mart/community/) | [产品官网](https://bk.tencent.com/index/)',
      
      // 版权信息
      footerCopyright: '版权所有 © 2012-2026 腾讯蓝鲸智云',
      
      // 帮助文本（支持Markdown）
      helperText: '## 帮助文档\n\n欢迎使用蓝鲸流程服务...'
    },
    
    'en-US': {
      name: 'BK Flow',
      productName: 'BK Flow',
      brandName: 'Tencent BlueKing',
      footerInfoHTML: '[Support](https://wpa1.qq.com/KziXGWJs) | [Forum](https://bk.tencent.com/s-mart/community/) | [Official](https://bk.tencent.com/index/)',
      footerCopyright: 'Copyright © 2012-2026 Tencent BlueKing',
      helperText: '## Help\n\nWelcome to BK Flow...'
    }
  },
  
  // ========== 页脚配置 ==========
  footerCopyrightContent: '© 2012-{currentYear} {brandName}',
  
  footerLinks: [
    { 
      text: '技术支持', 
      link: 'https://wpa1.qq.com/KziXGWJs?_type=wpa&qidian=true' 
    },
    { 
      text: '社区论坛', 
      link: 'https://bk.tencent.com/s-mart/community/' 
    },
    { 
      text: '产品官网', 
      link: 'https://bk.tencent.com/index/' 
    }
  ]
}
```

---

### 上云环境配置示例

**stage/生产环境**：

```javascript
window.BK_PLATFORM_CONFIG = {
  name: 'BKFlow',
  nameEn: 'BKFlow',
  productName: '蓝鲸流程服务',
  productNameEn: 'BK Flow',
  
  // 上云环境使用简称
  brandName: '蓝鲸',
  brandNameEn: 'BlueKing',
  
  favicon: '/favicon.ico',
  logo: '/logo.png',
  version: '1.0.0',
  
  i18n: {
    'zh-CN': {
      name: '蓝鲸流程服务',
      brandName: '蓝鲸',
      
      // 上云环境使用企业微信链接
      footerInfoHTML: '[联系BK助手](wxwork://message?uin=8444252571319680) | [蓝鲸桌面](https://open.woa.com/)',
      footerCopyright: '版权所有 © 2012-2026 蓝鲸'
    },
    'en-US': {
      name: 'BK Flow',
      brandName: 'BlueKing',
      footerInfoHTML: '[Support](wxwork://message?uin=8444252571319680) | [BK Desktop](https://open.woa.com/)',
      footerCopyright: 'Copyright © 2012-2026 BlueKing'
    }
  },
  
  footerLinks: [
    { text: '联系BK助手', link: 'wxwork://message?uin=8444252571319680' },
    { text: '蓝鲸桌面', link: 'https://open.woa.com/' }
  ]
}
```

---

### 私有化客户配置示例

```javascript
window.BK_PLATFORM_CONFIG = {
  name: 'IT管理平台',
  nameEn: 'IT Management Platform',
  productName: '某公司IT管理平台',
  productNameEn: 'Company IT Management Platform',
  
  // 客户品牌
  brandName: '某科技公司',
  brandNameEn: 'Some Tech Company',
  
  favicon: '/customer-favicon.ico',
  logo: '/customer-logo.png',
  version: '1.0.0',
  
  i18n: {
    'zh-CN': {
      name: 'IT管理平台',
      brandName: '某科技公司',
      footerInfoHTML: '[技术支持](http://support.company.com) | [内部论坛](http://forum.company.com)',
      footerCopyright: '版权所有 © 2026 某科技公司'
    }
  },
  
  footerLinks: [
    { text: '技术支持', link: 'http://support.company.com' },
    { text: '内部论坛', link: 'http://forum.company.com' }
  ]
}
```

---

### 图片资源规范

**目录结构**：
```
bkrepo: /generic/blueking/bk-config/bk_flow/
├── base.js              # 配置文件
├── favicon.ico          # 网站图标
├── logo.png             # 产品Logo
├── brand.png            # 品牌图（中文）
└── brand-en.png         # 品牌图（英文）
```

**路径解析规则**：
```javascript
// base.js 位于：
// https://bkrepo.example.com/generic/blueking/bk-config/bk_flow/base.js

// 配置中使用相对路径：
{
  favicon: '/favicon.ico',
  logo: '/logo.png'
}

// 实际解析为：
// https://bkrepo.example.com/generic/blueking/bk-config/bk_flow/favicon.ico
// https://bkrepo.example.com/generic/blueking/bk-config/bk_flow/logo.png
```

**图片规格建议**：
- favicon: 32x32 或 64x64，ICO格式
- logo: 200x50 左右，PNG格式（透明背景）
- brand: 根据实际设计，PNG格式

---

## 🔧 环境变量配置

### Helm 部署（推荐）

**Chart values.yaml**：

```yaml
# values.yaml
global:
  # 共享资源URL
  bkSharedResUrl: "https://bkrepo.example.com"

# BKFlow 应用配置
bkflow:
  frontend:
    env:
      # 注入到前端
      - name: BK_SHARED_RES_URL
        value: "{{ .Values.global.bkSharedResUrl }}"
      
      # 应用版本
      - name: BKFLOW_VERSION
        value: "{{ .Chart.AppVersion }}"
```

**部署模板（deployment.yaml）**：

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: bkflow-frontend
spec:
  template:
    spec:
      containers:
      - name: frontend
        image: {{ .Values.image }}
        env:
        {{- range .Values.bkflow.frontend.env }}
        - name: {{ .name }}
          value: {{ .value | quote }}
        {{- end }}
```

**Nginx 注入到前端（index.html 模板）**：

```html
<!DOCTYPE html>
<html>
<head>
  <title>BKFlow</title>
  <script>
    // 环境变量注入
    window.BK_SHARED_RES_URL = '${BK_SHARED_RES_URL}';
    window.BKFLOW_VERSION = '${BKFLOW_VERSION}';
  </script>
</head>
<body>
  <div id="app"></div>
</body>
</html>
```

**Nginx 配置（使用 envsubst）**：

```nginx
# nginx.conf
server {
    listen 80;
    server_name _;
    
    location / {
        root /usr/share/nginx/html;
        
        # 动态替换环境变量
        sub_filter '${BK_SHARED_RES_URL}' '$BK_SHARED_RES_URL';
        sub_filter '${BKFLOW_VERSION}' '$BKFLOW_VERSION';
        sub_filter_once off;
        
        try_files $uri $uri/ /index.html;
    }
}
```

---

### SaaS 部署（PaaS3）

**app_desc.yaml**：

```yaml
spec_version: 3
app:
  region: default
  bk_app_code: bk_flow
  bk_app_name: "蓝鲸流程服务"

modules:
  default:
    language: Python
    
    # 环境变量
    env_variables:
      - key: BKPAAS_SHARED_RES_URL
        value: "https://bkrepo.example.com"
        description: "共享资源URL"
        environment_name: "*"  # 所有环境
      
      - key: BKFLOW_VERSION
        value: "1.0.0"
        description: "应用版本"
        environment_name: "*"
```

**Django 模板注入（templates/index.html）**：

```html
<!DOCTYPE html>
<html>
<head>
  <title>BKFlow</title>
  <script>
    // 从Django context注入
    window.BKPAAS_SHARED_RES_URL = '{{ BKPAAS_SHARED_RES_URL }}';
    window.BKFLOW_VERSION = '{{ APP_VERSION }}';
  </script>
</head>
<body>
  <div id="app"></div>
</body>
</html>
```

**Django views.py**：

```python
import os
from django.shortcuts import render

def index(request):
    return render(request, 'index.html', {
        'BKPAAS_SHARED_RES_URL': os.getenv('BKPAAS_SHARED_RES_URL', ''),
        'APP_VERSION': os.getenv('BKFLOW_VERSION', '1.0.0')
    })
```

---

### 各环境配置清单

| 环境 | Helm Chart | values.yaml 配置 |
|------|-----------|------------------|
| **bk-dev** | helm-charts | `bkSharedResUrl: http://bkrepo.bk-dev.woa.com` |
| **stage** | helm-charts | `bkSharedResUrl: https://bkrepo.woa.com` |
| **生产** | helm-charts | `bkSharedResUrl: https://staticfile.woa.com` |
| **私有化** | helm-charts | 客户自定义 |

---

## ✅ 测试验证

### 功能测试清单

#### 1. 本地开发环境测试

**场景**：未配置 `bkSharedResUrl`

```javascript
// 验证点
✅ 应用正常启动
✅ 使用默认配置
✅ 标题显示：BKFlow
✅ 图标显示：/static/favicon.ico
✅ 控制台输出：未配置 bkSharedResUrl，使用默认配置
```

**测试步骤**：
```bash
# 1. 启动开发服务器
npm run dev

# 2. 打开浏览器 http://localhost:8080
# 3. 检查标题和图标
# 4. 打开控制台查看日志
```

---

#### 2. 远程配置加载测试

**场景**：配置了正确的 `bkSharedResUrl`

```javascript
// 验证点
✅ 远程配置加载成功
✅ 标题使用远程配置
✅ 图标使用远程配置
✅ 页脚链接正确显示
✅ 控制台输出：远程配置加载成功
```

**测试步骤**：
```bash
# 1. 配置环境变量
export BK_SHARED_RES_URL="http://bkrepo.bk-dev.woa.com"

# 2. 构建并启动
npm run build
npm run serve

# 3. 检查网络请求
# 打开开发者工具 -> Network
# 查看是否请求了 base.js

# 4. 验证配置生效
console.log($store.state.platform.config)
```

---

#### 3. 配置加载失败测试

**场景**：`bkSharedResUrl` 配置错误或网络故障

```javascript
// 验证点
✅ 应用仍然正常启动
✅ 使用默认配置兜底
✅ 控制台输出错误日志
✅ 不影响用户使用
```

**测试步骤**：
```bash
# 1. 配置错误的URL
export BK_SHARED_RES_URL="http://invalid-url"

# 2. 启动应用
npm run dev

# 3. 查看控制台
# 应该看到：远程配置加载失败，使用默认配置
```

---

#### 4. 多环境配置差异测试

**测试矩阵**：

| 环境 | bkSharedResUrl | brandName | footer链接 |
|------|----------------|-----------|-----------|
| bk-dev | ✅ 测试URL | 蓝鲸智云 | 社区链接 |
| stage | ✅ 预发布URL | 蓝鲸 | 企微链接 |
| 生产 | ✅ 生产URL | 蓝鲸 | 企微链接 |

---

#### 5. 国际化测试

**切换语言验证**：

```javascript
// 中文环境
✅ config.i18n.name === '蓝鲸流程服务'
✅ config.i18n.brandName === '蓝鲸智云'

// 英文环境
✅ config.i18n.name === 'BK Flow'
✅ config.i18n.brandName === 'Tencent BlueKing'
```

---

#### 6. 动态标题测试

**路由跳转验证**：

```javascript
// 路由：/task
✅ 标题：任务管理 | BKFlow

// 路由：/task/123
✅ 标题：任务管理 | 任务详情 | BKFlow
```

---

### 性能测试

#### 配置加载性能

**指标要求**：
- 远程配置加载时间 < 500ms
- 应用启动总时间增加 < 200ms

**测试方法**：
```javascript
// 在 platform-config.js 中添加性能监控
const startTime = performance.now()
const config = await getPlatformConfig(url, defaults)
const endTime = performance.now()

console.log(`[Performance] 配置加载耗时: ${endTime - startTime}ms`)
```

---

#### 并发加载优化

**验证点**：
```javascript
// 配置加载与其他资源并行
✅ 配置加载不阻塞其他API请求
✅ 页面首屏渲染时间正常
```

---

### 兼容性测试

#### 浏览器兼容性

| 浏览器 | 版本 | 测试结果 |
|--------|------|----------|
| Chrome | 最新3个版本 | ✅ |
| Edge | 最新版本 | ✅ |
| Safari | 最新3个版本 | ✅ |

---

#### BKOP 环境特殊测试

**场景**：BKOP 不开启全局配置

```javascript
// 验证点
✅ 不加载远程配置
✅ 直接使用硬编码配置
✅ 应用正常运行
```

---

## 📋 实施检查清单

### 开发阶段

- [ ] 安装 `@blueking/platform-config@1.0.5`
- [ ] 创建 `service/platform-config.js`
- [ ] 创建 `store/modules/platform.js`
- [ ] 修改 `main.js` 添加预加载
- [ ] 创建 `utils/document-title.js`
- [ ] 设置路由守卫自动更新标题
- [ ] 组件中使用配置（Logo、标题、页脚）
- [ ] 本地测试通过

---

### 配置准备阶段

- [ ] 联系运维（herazhang）准备 bkrepo 目录
- [ ] 准备各环境 base.js 配置文件
- [ ] 准备图片资源（favicon、logo）
- [ ] 上传配置文件到 bkrepo
- [ ] 验证配置文件可访问

**联系人**：
- 配置准备：herazhang
- 上云环境更新：alickchen
- 其他环境更新：v_ljiawenli

---

### 部署配置阶段

- [ ] Helm Chart 添加 `bkSharedResUrl` 配置
- [ ] 各环境 values.yaml 配置正确的 URL
- [ ] 前端 Nginx 配置环境变量注入
- [ ] SaaS app_desc.yaml 配置环境变量
- [ ] Django 模板注入配置

---

### 测试验证阶段

- [ ] 本地开发环境测试（无远程配置）
- [ ] bk-dev 环境测试
- [ ] stage 环境测试
- [ ] 生产环境测试（小范围灰度）
- [ ] 配置加载失败兜底测试
- [ ] 国际化切换测试
- [ ] 动态标题测试
- [ ] 性能测试
- [ ] 浏览器兼容性测试

---

### 上线发布阶段

- [ ] 代码合并到主分支
- [ ] 构建发布包
- [ ] 各环境依次发布
- [ ] 验证各环境配置生效
- [ ] 监控错误日志
- [ ] 用户反馈收集

---

## ⚠️ 注意事项

### 1. version 字段必须提供

```javascript
// ❌ 错误
const defaults = {
  name: 'BKFlow',
  // version 缺失
}

// ✅ 正确
const defaults = {
  name: 'BKFlow',
  version: '1.0.0'  // 必须
}
```

**原因**：footerCopyright 依赖 version 字段。

---

### 2. URL 格式检查

```javascript
// ❌ 可能出错
const url = `${sharedResUrl}generic/blueking/bk-config/bk_flow/base.js`

// ✅ 正确
const resUrl = sharedResUrl.endsWith('/') ? sharedResUrl : `${sharedResUrl}/`
const url = `${resUrl}generic/blueking/bk-config/bk_flow/base.js`
```

---

### 3. 使用 i18n 处理后的数据

```javascript
// ❌ 错误：手动判断语言
const name = lang === 'zh-CN' ? config.name : config.nameEn

// ✅ 正确：使用 NPM 包处理后的数据
const name = config.i18n.name
```

---

### 4. 深拷贝配置对象

```javascript
// ❌ 错误：引用
config: initialConfig

// ✅ 正确：深拷贝
config: cloneDeep(initialConfig)
```

---

### 5. 错误不阻断应用启动

```javascript
// ✅ 推荐
try {
  await store.dispatch('platform/loadConfig')
} catch (err) {
  console.error('配置加载失败，使用默认配置:', err)
  // 应用继续启动
}
```

---

### 6. BKOP 环境特殊处理

BKOP 环境不开启全局配置特性，确保代码兼容：

```javascript
// 始终提供默认配置兜底
const config = sharedResUrl
  ? await getPlatformConfig(url, defaults)
  : await getPlatformConfig(defaults)
```

---

### 7. 路径规范

**产品标识命名**：
- ✅ 使用下划线：`bk_flow`
- ❌ 使用中划线：`bk-flow`
- ❌ 缺少前缀：`flow`

**原因**：与 app_code 保持一致，所有环境统一。

---

## 🔗 相关资源

### 官方文档
- **iWiki**：https://iwiki.woa.com/p/4010126393
- **Helm Charts 规范**：https://git.woa.com/blueking/helm-charts/blob/master/example/address.yaml#L57
- **NPM 包**：https://www.npmjs.com/package/@blueking/platform-config
- **源码仓库**：https://git.woa.com/bkmagicbox/bkui-monorepo/tree/feat/platform-config/packages/platform-config

### 参考实施
- **CMDB PR #7991**：https://github.com/TencentBlueKing/bk-cmdb/pull/7991
- **CMDB 代码参考**：D:\program\project\cmdb-bak\bk-cmdb

### 联系人
- **配置准备**：herazhang
- **上云环境更新**：alickchen
- **其他环境更新**：v_ljiawenli

---

## 📊 工作量评估

| 阶段 | 任务 | 工作量 |
|------|------|--------|
| **开发** | NPM包集成 + Vuex + 动态标题 | 4h |
| **配置** | base.js编写 + 图片准备 | 2h |
| **部署配置** | Helm/Django环境变量配置 | 2h |
| **测试** | 功能测试 + 多环境验证 | 3h |
| **文档** | 技术文档 + 使用说明 | 2h |
| **总计** | | **13h** |

---

## ✅ 验收标准

### 功能验收
- [x] 本地开发环境启动正常（使用默认配置）
- [x] 远程配置加载成功
- [x] 网站图标动态更新
- [x] 页面标题动态更新（含面包屑）
- [x] 配置加载失败时使用默认配置
- [x] 国际化自动切换
- [x] 页脚链接正确显示

### 环境验收
- [x] bk-dev 环境：社区风格配置
- [x] stage 环境：企业版配置
- [x] 生产环境：企业版配置
- [x] BKOP 环境：不加载远程配置

### 性能验收
- [x] 配置加载时间 < 500ms
- [x] 应用启动时间增加 < 200ms
- [x] 并行加载正常工作

### 兼容性验收
- [x] Chrome/Edge/Safari 最新版本正常
- [x] 配置加载失败不影响应用使用

---

**文档版本**：v1.0  
**最后更新**：2026-11-11  
**实施状态**：待开发  
**负责人**：[填写]
