---
name: blueking-paas-saas-architecture
description: 蓝鲸 PaaS 和 SaaS 架构全面解析 - 帮助理解平台、应用、部署的关系
metadata:
  type: reference
  created: 2026-10-15
---

# 蓝鲸 PaaS 和 SaaS 架构全面解析

## 📚 核心概念

### 1. 什么是 PaaS（Platform as a Service）

**定义**：平台即服务，提供应用运行所需的基础设施和服务。

**类比**：
- PaaS = 购物中心
- SaaS = 购物中心里的商铺
- 开发者 = 商铺老板

**PaaS 提供什么**：
- ✅ 运行环境（K8s 集群）
- ✅ 数据库、缓存服务
- ✅ 应用部署能力
- ✅ 监控、日志系统
- ✅ 统一的用户认证
- ✅ API 网关

**开发者不需要管什么**：
- ❌ 不需要买服务器
- ❌ 不需要配置 K8s 集群
- ❌ 不需要搭建监控系统
- ❌ 不需要管理负载均衡

---

### 2. 什么是 SaaS（Software as a Service）

**定义**：软件即服务，运行在 PaaS 平台上的应用程序。

**BKFlow 就是一个 SaaS 应用**：
- ✅ 提供流程编排功能
- ✅ 部署在蓝鲸 PaaS 平台上
- ✅ 使用 PaaS 提供的基础能力
- ✅ 用户通过 Web 界面访问

**其他 SaaS 例子**：
- 作业平台（JOB）
- 配置平台（CMDB）
- 标准运维（SOPS）
- 监控平台（BK-Monitor）

---

## 🏗️ 蓝鲸体系中的 PaaS 和 SaaS

### 完整架构图

```
┌─────────────────────────────────────────────────────────┐
│                    用户（浏览器）                        │
└─────────────────────────────────────────────────────────┘
                           ↓ 访问
┌─────────────────────────────────────────────────────────┐
│              蓝鲸开发者中心（Web 界面）                  │
│                                                         │
│  - 应用管理                                             │
│  - 部署管理                                             │
│  - 环境变量配置                                         │
│  - 日志查看                                             │
│  - KMS 配置（新功能）                                   │
└─────────────────────────────────────────────────────────┘
                           ↓ 调用
┌─────────────────────────────────────────────────────────┐
│               蓝鲸 PaaS 平台（后端服务）                 │
│                                                         │
│  ┌───────────────────────────────────────────────┐    │
│  │ 应用引擎                                      │    │
│  │  - S-mart 包处理                              │    │
│  │  - 应用部署（生成 K8s 资源）                  │    │
│  │  - 环境变量注入                               │    │
│  │  - KMS 集成（自动挂载信封和私钥）             │    │
│  └───────────────────────────────────────────────┘    │
│                                                         │
│  ┌───────────────────────────────────────────────┐    │
│  │ K8s 集群（应用运行环境）                      │    │
│  │                                               │    │
│  │  ┌─────────────────────────────────────┐     │    │
│  │  │ BKFlow SaaS 应用                    │     │    │
│  │  │  - Interface (8000)                 │     │    │
│  │  │  - Engine (8001)                    │     │    │
│  │  │  - Celery Worker                    │     │    │
│  │  │  - Frontend (9007)                  │     │    │
│  │  └─────────────────────────────────────┘     │    │
│  │                                               │    │
│  │  ┌─────────────────────────────────────┐     │    │
│  │  │ 其他 SaaS 应用                      │     │    │
│  │  │  - JOB、CMDB、SOPS...               │     │    │
│  │  └─────────────────────────────────────┘     │    │
│  └───────────────────────────────────────────────┘    │
│                                                         │
│  ┌───────────────────────────────────────────────┐    │
│  │ 基础服务                                      │    │
│  │  - MySQL、Redis                               │    │
│  │  - KMS（密钥管理）                            │    │
│  │  - 监控、日志                                 │    │
│  └───────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

### 关键理解

**蓝鲸开发者中心 = PaaS 平台的 Web 界面**
- ✅ 就是同一个东西
- ✅ 你在开发者中心配置的，都是 PaaS 的功能
- ✅ 你通过开发者中心部署应用，实际是 PaaS 在部署

**BKFlow = 运行在 PaaS 上的 SaaS 应用**
- ✅ BKFlow 不是 PaaS
- ✅ BKFlow 是使用 PaaS 能力的应用
- ✅ 用户访问 BKFlow，不是访问 PaaS

---

## 🚀 S-mart 包部署流程

### 什么是 S-mart 包

**定义**：蓝鲸 PaaS 平台的标准应用部署包格式。

**包含内容**：
```
bkflow-V1.11.15.tar.gz
├── app_desc.yaml           # 应用描述文件
├── templates/              # Helm Chart 模板
│   ├── deployment.yaml
│   ├── service.yaml
│   └── ...
├── values.yaml             # 默认配置
└── src/                    # 应用代码（可选）
```

---

### 完整的部署流程

#### 阶段 1：开发和构建

```
开发者本地
├── 编写代码（Python/Django）
├── 提交到 Git
└── 触发 CI/CD 流水线
     ↓
CI/CD 流水线
├── 拉取代码
├── 生成 Helm Chart
│   ├── 自动生成 deployment.yaml
│   ├── 自动生成 service.yaml
│   └── 自动生成 app_desc.yaml
├── 打包成 S-mart 包
│   └── bkflow-V1.11.15.tar.gz
└── 上传到制品库
```

#### 阶段 2：上传到开发者中心

```
开发者操作
├── 登录蓝鲸开发者中心
├── 选择"导入应用"或"新建版本"
├── 上传 bkflow-V1.11.15.tar.gz
└── 点击"部署"
```

#### 阶段 3：PaaS 平台自动部署（关键！）

```
蓝鲸 PaaS 平台自动执行
├── 1. 解压 S-mart 包
├── 2. 解析 app_desc.yaml
│    └── 读取应用配置、模块信息、资源需求
│
├── 3. 检测是否需要 KMS ⚠️ 关键
│    ├── 方式A：扫描代码（检测是否导入 KMS SDK）
│    ├── 方式B：app_desc.yaml 声明
│    └── 方式C：开发者中心 Web 界面配置
│
├── 4. 如果需要 KMS，自动创建 K8s 资源
│    ├── 创建 ServiceAccount
│    ├── 创建 SecretStore（指向 KMS/OpenBao）
│    ├── 创建 ExternalSecret（定义需要哪些凭证）
│    ├── ESO 从 KMS 读取凭证（密文）
│    └── 创建 K8s Secret（包含信封和私钥）
│
├── 5. 生成最终的 Deployment
│    ├── 挂载 K8s Secret 到容器
│    │   ├── 私钥 → 环境变量 BK_KMS_PRIVATE_KEY
│    │   └── 信封 → 文件 /vault/secrets/*-envelope
│    ├── 注入环境变量（非敏感配置）
│    └── 配置资源限制、探针等
│
├── 6. 应用到 K8s 集群
│    └── kubectl apply -f ...
│
└── 7. Pod 启动
     ├── 容器启动
     ├── blueapps SDK 自动解密 KMS 凭证
     │   ├── 读取 BK_KMS_PRIVATE_KEY
     │   ├── 读取 /vault/secrets/*-envelope
     │   ├── 调用 bk-kms-sdk 解密
     │   └── 注入到 os.environ（明文，仅内存）
     └── Django/Flask 应用启动
```

### 关键理解

**开发者不需要做的（PaaS 自动处理）**：
- ❌ 不需要手写 ServiceAccount.yaml
- ❌ 不需要手写 SecretStore.yaml
- ❌ 不需要手写 ExternalSecret.yaml
- ❌ 不需要手动配置 K8s Secret 挂载
- ❌ 不需要自己封装 bk-kms-sdk

**开发者需要做的（代码层面）**：
- ✅ 更新 blueapps SDK 版本
- ✅ 调用 `init_kms_credentials()`
- ✅ 提供凭证清单给运维

**开发者可能需要做的（配置层面）**：
- ⚠️ 在开发者中心声明需要 KMS
- ⚠️ 在 app_desc.yaml 声明需要哪些凭证
- ⚠️ 或者完全不需要配置（自动检测）

具体方式等框架完成后会有统一方案。

---

## 🔐 KMS 集成的两种方式

### 方式 A：独立 K8s 项目（如网关）

**适用场景**：
- 不使用蓝鲸 PaaS 平台
- 直接部署到 K8s 集群
- 自己管理 K8s 资源

**开发者需要做的**：
```yaml
# 1. 手写 serviceaccount.yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: bkflow-sa

# 2. 手写 secretstore.yaml
apiVersion: external-secrets.io/v1beta1
kind: SecretStore
metadata:
  name: bkflow-secretstore
spec:
  provider:
    vault:
      server: "https://openbao.example.com"
      path: "kv"
      auth:
        kubernetes:
          serviceAccountRef:
            name: bkflow-sa

# 3. 手写 externalsecret.yaml
apiVersion: external-secrets.io/v1beta1
kind: ExternalSecret
metadata:
  name: bkflow-redis-secret
spec:
  secretStoreRef:
    name: bkflow-secretstore
  data:
    - secretKey: redis-password
      remoteRef:
        key: bkflow/redis/password

# 4. 修改 deployment.yaml
spec:
  template:
    spec:
      serviceAccountName: bkflow-sa
      volumes:
        - name: kms-secrets
          secret:
            secretName: bkflow-redis-secret
      containers:
        - name: bkflow
          volumeMounts:
            - name: kms-secrets
              mountPath: /vault/secrets
```

**特点**：
- ✅ 完全可控
- ⚠️ 需要深入理解 ESO、SecretStore、ExternalSecret
- ⚠️ 配置复杂，工作量大

---

### 方式 B：蓝鲸 PaaS 平台集成（BKFlow 的方式）⭐

**适用场景**：
- 应用部署在蓝鲸 PaaS 平台
- 使用 S-mart 包部署
- **这就是 BKFlow 的情况**

**开发者需要做的**：
```python
# 1. 更新依赖（requirements.txt）
blueapps>=4.x.x  # 支持 KMS 的版本

# 2. 代码改造（config/__init__.py 或 wsgi.py）
from blueapps.utils.kms import init_kms_credentials

# 应用启动时调用
init_kms_credentials()

# 3. 正常使用环境变量（已经是明文了）
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")
```

**PaaS 平台自动做的**：
- ✅ 自动创建 ServiceAccount
- ✅ 自动创建 SecretStore
- ✅ 自动创建 ExternalSecret
- ✅ 自动挂载 Secret 到容器
- ✅ 自动配置环境变量和文件路径

**特点**：
- ✅ 极简，开发者只需几行代码
- ✅ 平台化，自动化程度高
- ✅ 不需要理解 K8s 细节

---

## 🤔 常见混淆点解析

### 混淆点 1：Web 界面配置环境变量 vs KMS 挂载

#### 方式 1：Web 界面手动配置（不安全，现有方式）

```
蓝鲸开发者中心 Web 界面
├── 应用管理 → BKFlow
├── 模块配置 → 环境变量
└── 添加环境变量
     ├── 变量名: REDIS_PASSWORD
     └── 变量值: my_redis_password_123  ← 明文！
```

**流程**：
1. 你在 Web 界面输入明文密码
2. PaaS 平台存储到数据库（明文）⚠️
3. 部署时注入到 K8s Deployment（明文）⚠️
4. 容器环境变量（明文）⚠️
5. 应用读取（明文）

**问题**：
- ❌ 全程明文存储和传输
- ❌ 有权限的人都能看到
- ❌ 不符合安全合规要求

---

#### 方式 2：PaaS 自动从 KMS 挂载（安全，改造后）

```
运维在 KMS 系统录入凭证
├── kmsctl apply -f credential.yaml
└── 凭证: REDIS_PASSWORD = "my_redis_password_123"
     ├── KMS 加密 → 生成信封和私钥
     └── 存储到 OpenBao（密文）
```

**流程**：
1. 运维在 KMS 系统录入密码
2. KMS 加密并存储（密文）✅
3. 部署时 PaaS 自动从 KMS 读取（密文）✅
4. 挂载到容器（信封和私钥，密文）✅
5. 应用用 SDK 解密（明文仅在内存）✅

**优势**：
- ✅ 明文永不落盘
- ✅ Web 界面看不到明文
- ✅ K8s 配置中是密文
- ✅ 符合安全合规要求

---

#### 对比总结

| 特性 | Web 界面配置 | KMS 挂载 |
|------|-------------|----------|
| 配置方式 | 手动在 Web 界面输入 | 运维在 KMS 系统录入 |
| 存储形式 | 明文（PaaS 数据库） | 密文（OpenBao） |
| 注入内容 | 明文密码 | 密文信封+私钥 |
| 应用使用 | 直接读取 | SDK 解密后读取 |
| 安全性 | ❌ 不安全 | ✅ 安全 |
| 是否"PaaS 给 SaaS 挂载" | ✅ 是（但不安全） | ✅ 是（且安全） |

**关键理解**：
- 两种方式都是"PaaS 给 SaaS 挂载环境变量"
- 区别在于：挂载的是什么（明文 vs 密文）
- KMS 改造后，不再通过 Web 界面配置敏感密码

---

### 混淆点 2：信封和私钥的加密状态

#### 三层概念

```
┌─────────────────────────────────────────────┐
│ 第 1 层：真正的秘密（明文密码）              │
│                                             │
│ "my_redis_password_123"                     │
│                                             │
│ 状态：只在应用内存中短暂存在                 │
│ 位置：os.environ["REDIS_PASSWORD"]（解密后） │
└─────────────────────────────────────────────┘
                    ↑ 解密
┌─────────────────────────────────────────────┐
│ 第 2 层：信封（密文结构）                    │
│                                             │
│ {                                           │
│   "encrypted_key": "abc123...",  ← 加密的对称密钥 │
│   "ciphertext": "def456...",     ← 加密的密码     │
│   "tag": "xyz789...",                       │
│   "nonce": "nonce123..."                    │
│ }                                           │
│                                             │
│ 状态：密文（无法直接读取密码）               │
│ 位置：/vault/secrets/*-envelope             │
└─────────────────────────────────────────────┘
                    ↑ 用于解密
┌─────────────────────────────────────────────┐
│ 第 3 层：私钥（解密工具）                    │
│                                             │
│ -----BEGIN PRIVATE KEY-----                 │
│ MIIEvgIBADANBgkqhkiG9w...                   │
│ -----END PRIVATE KEY-----                   │
│                                             │
│ 状态：相对明文（PEM 格式，可直接使用）       │
│ 位置：环境变量 BK_KMS_PRIVATE_KEY           │
└─────────────────────────────────────────────┘
```

#### 类比理解

- **私钥** = 保险箱的钥匙
  - 钥匙是明文形式（你能看到钥匙的形状）
  - 但钥匙不是保险箱里的钱
  
- **信封** = 上锁的保险箱
  - 箱子外表可以看到（JSON 结构）
  - 但里面的钱看不到（被加密了）
  
- **密码** = 保险箱里的钱
  - 只有用钥匙打开箱子才能拿到
  - 拿到后短暂持有（内存中明文）

---

### 混淆点 3：需要等谁开发

#### 你的问题："我需要等 PaaS 那边开发对吗？"

答案：**是的，100% 正确！**

#### 需要等的内容

**1. blueapps SDK 的 KMS 工具函数**
- 负责人：江凯龙
- 状态：开发中，会发 PR 到群里
- 内容：`blueapps.utils.kms` 模块和工具函数

**2. 蓝鲸 PaaS 平台的 KMS 集成**
- 负责人：PaaS 团队
- 状态：开发中
- 内容：
  - 如何检测应用需要 KMS
  - 如何自动创建 K8s 资源
  - 如何挂载信封和私钥
  - S-mart 包部署流程的 KMS 支持

**3. 统一的接入方案**
- 负责人说的："等框架搞完了再整体给方案"
- 内容：完整的接入文档、示例代码、最佳实践

#### 你现在应该做什么

**✅ 可以做的准备**：
1. 整理凭证清单（已完成）
2. 理解 KMS 原理（已完成）
3. 关注 PR 和方案通知

**❌ 暂时不要做的**：
1. 不要开始写代码（等 SDK 完成）
2. 不要手写 K8s YAML（平台自动处理）
3. 不要修改 app_desc.yaml（等方案明确）

**⏸️ 等待阶段**：
- 估计 1-4 周
- 方案出来后 2-3 天完成改造

---

## 📊 知识地图

### 你需要理解的层次

```
Layer 1: 基础概念（必须掌握）✅
├── PaaS vs SaaS
├── 蓝鲸开发者中心 = PaaS Web 界面
├── BKFlow = SaaS 应用
└── S-mart 包 = 部署格式

Layer 2: 部署流程（需要理解）✅
├── S-mart 包构建
├── 上传到开发者中心
├── PaaS 自动部署
└── Pod 启动和运行

Layer 3: KMS 原理（需要理解）✅
├── 信封加密
├── 私钥解密
├── SDK 自动处理
└── 明文仅在内存

Layer 4: K8s 细节（不需要深入）⚠️
├── ServiceAccount（平台自动创建）
├── SecretStore（平台自动创建）
├── ExternalSecret（平台自动创建）
└── ESO 工作原理（了解即可）

Layer 5: 实际改造（等方案后做）⏸️
├── 更新 blueapps SDK
├── 调用 init_kms_credentials()
├── 提供凭证清单
└── 测试验证
```

---

## 🎯 快速参考

### 核心结论

1. **蓝鲸开发者中心就是 PaaS 平台的 Web 界面**
   - 你在开发者中心做的操作 = PaaS 的功能

2. **BKFlow 是运行在 PaaS 上的 SaaS 应用**
   - BKFlow 使用 PaaS 提供的能力
   - BKFlow 不需要管理基础设施

3. **S-mart 包部署 = PaaS 自动化部署**
   - 你上传 S-mart 包
   - PaaS 自动生成 K8s 资源
   - 你不需要手写 K8s YAML

4. **KMS 集成 = PaaS 自动挂载 + SDK 解密**
   - PaaS 自动从 KMS 读取并挂载密文
   - 你只需调用 SDK 解密
   - 明文仅在内存中存在

5. **Web 界面配置环境变量 ≠ KMS 挂载**
   - Web 界面配置 = 手动明文（不安全）
   - KMS 挂载 = 自动密文（安全）

6. **现在需要等 PaaS 团队完成框架开发**
   - 等 blueapps SDK 的 KMS 工具函数
   - 等 PaaS 平台的 KMS 集成方案
   - 等统一的接入文档
   - 估计 1-4 周

---

**Why**: 理解 PaaS 和 SaaS 的关系，以及 S-mart 包部署流程，是理解 KMS 集成方案的基础。

**How to apply**: 
- 遇到概念混淆时，回到本文档查找对应章节
- 与 PaaS 团队沟通时，使用正确的术语
- 等方案出来后，能快速理解并实施
