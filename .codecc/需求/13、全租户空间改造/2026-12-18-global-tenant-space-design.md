# BKFlow 全租户空间改造方案（12 月 18 日修订版）

需求 13 · 首期设计 · 2026-12-18 · 分支 `feature/full-tenant-space-refactor` · 本次核对基线 `d8a76cda`

**全租户空间固定写入 `Space.tenant_mode="global"`、`Space.tenant_id="system"`。** 平台普通用户都能进入平台关联的全租户空间。 进入时不要求用户属于 system，也不另设租户准入名单。进入后，用户能看到哪些流程、能否编排、能操作哪些任务，分别由资源归属和业务授权决定。system 维护公共流程，业务租户复用公共流程、编排自己的流程、运行和管理自己的任务。

本版在 [12 月 17 日方案](2026-12-17-global-tenant-space-design.md)基础上整理了平台接入确认记录、iamv4 开发者中心实测结果及 BKFlow 代码核对结果。开发先读[字段设计](#fields)与[用户票据](#user-tokens)，再按第 7 节分批实施。评审时对照[归属示例](#ownership)和[待办事项](#todo)。测试执行见[自动化与迁移演练](#verification)和[部署后验证及回退](#deployment-checks)。

| 事项 | 结论 | 依据与状态 |
| --- | --- | --- |
| 空间准入 | 平台已登录的普通用户均可进入关联空间，进入不授予空间管理权 | 12 月 17 日与 Danny 确认 |
| 应用与模块 | 应用的 `app_tenant_mode="global"`、`app_tenant_id=""`，默认模块的 `tenant_id="system"` | iamv4 开发者中心完整创建响应已确认，见第 2.1 节。网关下发字段另行联调 |
| 编排授权 | 平台先判断用户能否编辑，调用 `apply_token` 为当前用户申请票据。BKFlow 将票据绑定到具体用户 | 已核对网关配置与签发、消费代码。票据租户字段待新增 |
| 任务执行 | 拟由 Interface 在授权和操作时确认同租户，Engine 不重复查用户目录，仍按空间和任务租户限制资源 | 首期设计，需验证直接 API、代办、定时和回调路径 |

**实施状态**　当前 Web 和 API [只允许创建 single 空间](../../../bkflow/apigw/serializers/space.py#L40)。下文的 global 行为均为开发和验收目标，仅用于新建的全租户空间。除第 2.2.1 节的空间创建配额修正外，保持现有 single 空间和关闭多租户部署的行为。早期 8、9 号泳道图与本版有差异时，以本版为准。

<a id="ownership"></a>

## 1. 用一个例子看清归属

全租户应用 A（`flow-platform`）绑定空间 G（ID 100）。system 管理员发布流程 S（ID 200）。test 租户的 alice 和 bob、other 租户的 carol 都能通过平台进入 G。以下操作均假定已获得相应的业务权限。

| 操作 | 流程租户 | 新任务租户 | 谁能看这次任务 | 插件执行上下文 |
| --- | --- | --- | --- | --- |
| alice 从 S 手动创建任务 301，授权 bob 启动 | system | test | test 内获授权的用户或代表 test 的平台 | test |
| carol 从 S 手动发起任务 302 | system | other | other 内获授权的用户或代表 other 的平台 | other |
| S 自带的定时器触发任务 303 | system | system | system 内获授权的用户或平台 | system |
| alice 复制 S 为 T（ID 201），在 T 上设置定时器 | test | test | test 内获授权的用户或代表 test 的平台 | test |
| 任务 301 调用 system 发布的子流程 | system | test | 沿用父任务租户并检查子任务授权 | test |

**同一个流程可以产生归属不同的任务。** 任务 301 的创建人是 alice，若 bob 启动，执行人就是 bob，任务租户始终为 test。carol 可以进入 G 并运行 S，但不能接收任务 301 的操作授权。system 管理员能发布 S、管理 G 的配置和凭证，也看不到 301 或 302。test 需要自己的定时计划时，应在 T 上配置。

### 首期选择

- 一个空间绑定一个全租户应用。用户通过平台进入该空间时，BKFlow 核对应用绑定和入口身份，不按用户租户筛选准入资格。平台决定用户的业务权限，BKFlow 独立核对请求租户、资源归属和动作。暂不提供各业务租户自行绑定应用的能力。
- system 用户创建空间，system 空间管理员负责 Web 管理。业务租户通过平台 API 和 iframe 使用，列表由平台展示。沿用现有授权机制，不恢复应用开发者名单快照与定时刷新。
- 仅共享 system 已发布的流程定义。其他租户可以查看、引用、复制、创建普通任务。草稿、调试状态、凭证和业务运行数据各自隔离。
- 先部署归属与权限检查，再启用新建。首期不支持把存量 single 空间原地改为 global，也不提供模式切换或应用换绑。

## 2. 入口与身份

### 2.1 应用可用范围、数据归属与请求租户

**iamv4 实测**　开发者中心的完整创建响应中，空串和 `system` 同时出现。空串在应用的 `app_tenant_id` 上，`system` 在默认模块的 `tenant_id` 上。以下节选保留了响应中的字段层级。

```json
{
  "application": {
    "modules": [
      {
        "name": "default",
        "is_default": true,
        "tenant_id": "system"
      }
    ],
    "app_tenant_mode": "global",
    "app_tenant_id": ""
  }
}
```

本次响应没有直接返回 `application.tenant_id`。判断应用的可用范围时，读取应用层的模式与可用租户字段。模块归属不能用于判断应用模式，也不能代替网关的应用身份或本次请求租户。

| 对象与字段 | 全租户示例 | 含义与依据 |
| --- | --- | --- |
| 创建响应 `application.app_tenant_mode`、`application.app_tenant_id` | `global`、`""` | 应用面向所有租户可用，已实测 |
| 创建响应 `application.modules[0].tenant_id` | `system` | 本次返回的默认模块归属 system，已实测 |
| PaaS 数据模型 `Application.tenant_id` | `system` | 应用记录归运营租户所有，依据下方 PaaS 多租户创建逻辑 |
| APIGW 已认证应用 `request.app.tenant_mode`、`request.app.tenant_id` | 预期为 `global`、`""` | 由网关传递，须在 iamv4 分别确认原始已验证字段和中间件解析结果 |
| 本次调用 `X-Bk-Tenant-Id` | 建 G 时为 `system`，为 alice 办理业务时为 `test` | 平台根据当前业务身份选择本次请求范围，不能据此判断应用类型或授予权限 |

PaaS 的[应用模型](https://github.com/TencentBlueKing/blueking-paas/blob/8fe8f61d6bb7ce3b1e1cb3756e2896af0107906f/apiserver/paasng/paasng/platform/applications/models.py#L329-L354)分别定义了数据归属与应用可用范围。[全租户应用赋值](https://github.com/TencentBlueKing/blueking-paas/blob/8fe8f61d6bb7ce3b1e1cb3756e2896af0107906f/apiserver/paasng/paasng/core/tenant/utils.py#L50-L56)使用[运营租户 system](https://github.com/TencentBlueKing/blueking-paas/blob/8fe8f61d6bb7ce3b1e1cb3756e2896af0107906f/apiserver/paasng/paasng/core/tenant/user.py#L25-L30)作为记录归属。

| BKFlow 字段 | 取值及生命周期 |
| --- | --- |
| `Space.tenant_id` | 空间所有者。global 固定为 system。system 也可持有 single 空间 |
| `Template.tenant_id` | 流程创建时的可信租户。复制生成新归属，普通修改、发布、回滚不改变归属 |
| `TaskInstance.tenant_id` | 本次运行的租户。手动按发起人，定时按模板，子任务按父任务。创建后固定 |
| `Token.tenant_id` | 票据签发时的请求租户。续期不变，消费时与登录租户比对 |
| 请求租户 R | 每次由后端解析。Web / iframe 取可信登录身份，网关取已认证应用本次选择的租户。SDK 同时核对已认证用户和应用的请求租户 |

**网关字段核对**　[现有租户解析](../../../bkflow/utils/tenant.py#L57)对已认证的全租户应用取请求头，并检查已认证用户的租户与请求一致。[项目依赖](../../../requirements.txt#L77)中的 `apigw-manager 4.2.0` 在构造 `request.app` 时会将缺失的 `tenant_id` 默认成空串。仅凭解析后的空串无法证明网关显式传值。联调时要区分字段缺失、显式空串与 `system`，只记录脱敏后的字段状态，禁止记录完整 JWT。

### 2.2 空间创建

**单向约束**　`Space.tenant_mode == "global" ⇒ Space.tenant_id == "system"`。先读取模式，再校验组合。`single/system` 合法。仅当多租户开启并且模式为 global 时才走新分支。

| 条件 | Web 创建 global | 网关 `create_space` 创建 global（A1） |
| --- | --- | --- |
| 调用身份 | 登录且归属 system 的有效用户 | 通过应用认证和资源授权的全租户应用，可信应用模式为 `global`。按第 2.1 节联调确认的网关字段判定 |
| 请求租户 | 取登录用户的 system 身份 | 必须显式携带 `X-Bk-Tenant-Id: system`，已验证用户也属于 system |
| 建空间资格 | 保留原有非超管须为应用开发者的检查，创建前无需是空间管理员 | 必须有可验证的 system 用户，作为创建人。不支持无用户身份直接代建 global |
| 最终绑定 | 在可信应用信息中核实选中的应用是全租户应用，超管也检查应用类型 | `app_code` 必须与调用应用一致，白名单不能代绑其他应用 |
| 请求体 | `tenant_mode="global"`、`tenant_id="system"` | 同 Web。缺字段或归属不一致时拒绝 |
| 成功结果 | `create_type=WEB` | `create_type=API`。按现有视图从 `data.space.id` 取得空间 ID |

共用 [CreateSpaceSerializer](../../../bkflow/apigw/serializers/space.py#L29) 校验结构和字段组合。Web [后续保存](../../../bkflow/space/serializers.py#L39)不得将已校验模式重写为 single。两端共用创建服务，在同一个事务内写入空间、创建人、初始管理员和默认配置。已验证的创建人写入 `creator`、`updated_by` 和初始 `superusers`。API 在改写 `app_code` 前检查原始值。global 创建请求含 `config.superusers` 时拒绝，创建后通过管理入口增减成员。默认开启流程版本管理，若未启用版本管理，仅共享当前已生效且校验通过的正式快照，草稿仍不可见。

**API 请求示例**　以下仅展示业务字段。调用方已通过应用认证、网关资源授权及 system 用户身份核验。

```http
POST /create_space
X-Bk-Tenant-Id: system
Content-Type: application/json

{
  "name": "共享流程中心",
  "platform_url": "https://flow.example.com",
  "app_code": "flow-platform",
  "tenant_mode": "global",
  "tenant_id": "system"
}
```

| 输入 | 预期 |
| --- | --- |
| 全租户应用选 system，已验证 system 用户，请求 global / system | 允许 |
| system 的单租户应用，请求 global / system | 拒绝，即使应用和用户都属于 system |
| 全租户应用选 test、缺请求头、未验证用户或无法证明全租户应用身份，任一情况请求 global | 拒绝 |
| 任意入口请求 global / test | 拒绝 |
| system 单租户应用或全租户应用选 system，请求 single / system | 走现有 single 规则 |
| test 单租户应用或全租户应用选 test，请求 single / test | 走现有 single 规则 |
| 省略模式 | 默认 single，不按 tenant_id 推断 global |
| 关闭多租户 | 继续拒绝 global，旧请求省略或传空租户的处理保持不变 |

**网关联调前提**　现有 [create_space 资源](../../../bkflow/apigw/management/commands/data/api-resources.yml#L72) 设置 `userVerifiedRequired: false`。保留 single 的应用态调用。在 global 分支核验网关已验证用户及其租户，不能只判断用户名非空。若部署的网关在此资源无法提供已验证用户，先停用该 API 的 global 分支，再配置独立的强制用户认证资源复用相同创建服务。不得放宽用户验证或给所有 single 调用增加登录要求。

#### 2.2.1 空间配额边界（C05）

**本期修正为 `count >= MAX_SPACE_NUM_PER_APP`。** 配额表示应用最多持有的空间数。检查发生在创建前，达到上限时就要拒绝下一次创建。同步修正 [校验提示](../../../bkflow/apigw/serializers/space.py#L60)，读取 `Space.objects.MAX_SPACE_NUM_PER_APP`，去掉不存在的 `MAX_APP_CODE_LIMIT`。上限来自 [BKAPP_MAX_SPACE_NUM_PER_APP](../../../env.py#L272)，默认 100。

- **统计范围不变。** 沿用 [SpaceManager](../../../bkflow/space/models.py#L46) 对最终绑定的 `app_code` 计数，不按请求租户或空间模式另设配额。当前查询未排除软删除行，本期保留该口径。Web、API、single、global 及关闭多租户时共用同一边界。
- **只限制新增。** 已有 N−1 个时允许创建第 N 个。已有 N 或更多时返回 `app_code` 字段校验错误，提示实际配置上限，不写入空间或配置。存量超额空间继续可用，不清退、不阻断编辑。
- **并发。** `>=` 修正的是顺序请求的边界。若两次创建同时读到 N−1，普通计数仍可能超限。为保证硬上限，Web 与 API 共用创建服务，在同一应用的创建操作间串行执行“重新计数、创建、提交”。锁需跨进程、覆盖提交且对尚无空间的应用有效。仅依赖序列化器预检或 `transaction.atomic()` 不足以保证上限。具体锁实现和并发实测结果随开发交付。

### 2.3 建成后的调用

1. **进入空间。** 平台上已登录的普通用户均可进入应用 A 关联的 G。BKFlow 不要求用户租户等于 G 的所有者 system，也不要求管理员逐租户开通。平台无需先为普通用户授予空间管理员身份。
2. **使用资源。** 用户打开流程列表、编排、创建任务或查看结果时，按可信身份确定 R。为 alice 办理业务时 A 使用 `X-Bk-Tenant-Id: test`，空间仍是 G。存在已认证用户时，其租户必须与 R 一致。缺少可信租户时不能查询或操作业务资源。每次调用空间 API 都要核实 A 的全租户应用身份及空间绑定，其他应用 B 不能因同为全租户应用而调用 G。
3. **区分两类应用绑定。** 普通空间 API 和 `apply_token_by_app` 校验 `Space.app_code`。另有四个业务接口 `get_template_detail_by_app`、`create_task_by_app`、`operate_task_by_app`、`get_task_states_by_app`，还要求已认证用户及 `Template.bk_app_code` 匹配。global 模板若指定 `bind_app_code`，只允许 A。未绑定模板不能使用这四个接口，仍可按空间授权走普通接口。
4. 对建流程、建任务、操作任务等有明确操作者的请求，优先使用已验证用户。请求中的 `creator` 或 `operator` 必须与其一致。仅应用态的业务代办由 A 核实用户业务权限，BKFlow 再通过可信用户目录核实指定用户有效且属于 R。无法验证时拒绝。代办规则不适用于创建 global 空间或管理凭证。
5. iframe 通过登录身份与 `Bkflow-TOKEN` 访问具体资源。SDK 保留自身的网关用户认证、应用授权与用户态资源校验。页面隐藏、来源参数和 iframe 标识都不授予权限。
6. 保留应用、请求租户、真实操作人、代办目标、空间、资源、动作、结果和追踪 ID 的审计信息。避免写入票据原文、凭证内容和认证请求头。

## 3. 权限矩阵与查询规则

### 3.1 谁能做什么

下表给出 global 空间内允许的最大范围。用户仍需满足所走入口的业务权限。system 自身也是一个业务租户。

| 操作 | system 空间管理员 | 平台 A 代表 test | test 用户在 iframe 中 |
| --- | --- | --- | --- |
| 通过平台进入关联空间 G | 作为平台用户可进入 | test 普通用户均可进入 | 打开具体页面仍需满足该页面的授权要求 |
| 进入 BKFlow 空间管理、维护管理员与配置 | 允许 | 禁止 | 禁止 |
| 管理凭证、查看凭证列表 | 允许，内容脱敏 | 禁止 | 禁止 |
| 查看流程 | system 自有流程 | test 自有流程及 system 正式版 | 授权范围内的同一可见集合 |
| 创建、修改、发布、删除流程 | 仅 system 自有流程 | 仅 test 自有流程 | 可按授权编辑本租户已有流程，新建走平台 |
| 使用 system 正式版创建任务 | 任务归 system | 任务归 test | 普通任务由平台发起 |
| 任务列表、详情、操作 | 仅 system 任务 | 仅 test 任务 | 仅获授权的 test 任务，列表由平台展示 |
| 调试、Mock、配置定时器 | 仅 system 自有流程 | 仅 test 自有流程 | 仅本租户且对应动作已授权 |

**管理员口径**　首期将空间治理限于已核实的 system 管理员。保留既有名单数据，外租户姓名即使出现在名单中，也不会获得全空间管理权、凭证权或免 Token 权限。本租户业务管理由平台授权。global 新增管理员只允许有效 system 用户，保存时锁定配置并确保至少保留一位有效 system 管理员。平台超管未被列为该空间管理员时不自动获得凭证权限。成员选取、[管理命令](../../../bkflow/contrib/operation_record/management/commands/grant_space_admin.py#L29)、批量配置与 Web 使用相同规则。single 名单行为保持原样。

### 3.2 在哪一层过滤

网关及中间件解析调用身份，服务端检查入口与资源范围，再按入口核对应用授权、管理员权限或用户票据，最后执行业务操作。任何 OR 权限分支都不能跳过租户限制。内部模块走单独认证的接口。

| 查询或动作 | 服务端限制 |
| --- | --- |
| 可管理的空间列表 | 保留 `tenant_space_ids` 的管理用途。global 仅返回当前 system 用户有管理权的空间。业务租户通过已绑定平台取得目标空间 ID |
| 指定空间业务访问 | 核实有效空间、模式和入口。global 的平台入口不要求 `R == Space.tenant_id`。资源请求保留 R，供后续过滤、授权与归属写入使用。single 仍执行空间租户等值校验 |
| 可读流程 | `space_id=G` 且未删除，归属 R，或归属 system 并有对外可读的正式版。R 为 system 时只取 system 自有集合 |
| 可写流程 | `space_id=G` 且 `Template.tenant_id=R`，再判断动作权限。读共享流程来建任务不属于修改流程 |
| 可访问任务 | `space_id=G` 且 `TaskInstance.tenant_id=R`。所有查询和操作都按任务自身归属处理 |
| 关联资源 | 由关联模板或任务反查实际空间和租户。请求路径、查询参数、正文、票据及实际对象的空间必须一致。缺归属或冲突时拒绝 |

当前 [Web 入口](../../../bkflow/space/tenant.py#L21)与[网关入口](../../../bkflow/apigw/decorators.py#L80)都按空间租户等值检查。改造时分别处理 global 和 single。[现有 scope_queryset](../../../bkflow/space/tenant.py#L33)以空间 ID 为主。按资源分别提供读取、写入和引用查询，供 DRF、函数视图、网关和直接 ORM 路径复用。禁止给所有管理查询统一追加全部 global 空间。列表由服务端强制设置租户范围，忽略客户端传入的同名归属参数。先限制范围，再做搜索、排序、计数、分页和关联信息补充。返回用户可执行动作时取资源范围与原有授权的交集，避免展示无法执行的编辑、调试和管理操作。

**批量语义**　列表查询只返回授权集合。按明确 ID 批查或批写时，任意目标不属于允许范围则整批拒绝。`is_full=true` 表示本次可写集合。触发器、周期任务、标签关系和 Webhook 清理只使用这批已校验 ID，不能再按整个空间展开。跨模块清理需记录失败并按原 ID 集合幂等重试。

## 4. 流程、任务和授权如何配合

### 4.1 手动执行共享流程

```mermaid
sequenceDiagram
    participant U as alice（test）
    participant A as 平台应用 A
    participant I as BKFlow Interface
    participant E as Engine
    participant P as 插件服务
    U->>A: 选择公共流程 S
    A->>A: 核对 alice 发起任务的业务权限
    A->>I: 查询 G 的流程，选择 test
    I-->>A: test 自有流程与 system 已发布流程
    A->>I: 从 S 创建任务，核验 test 发起人
    I->>I: 固定正式快照，校验引用和可用依赖
    I->>E: 传递空间 G、任务租户 test、创建人
    E-->>I: 新任务 301
    I-->>A: 返回任务 301
    A->>A: 核对 alice 操作任务 301 的权限
    A->>I: 经网关认证应用和 alice，调用 apply_token 申请 OPERATE
    I-->>A: 返回绑定 G、test、alice 和任务 301 的用户票据
    A-->>U: 打开任务详情页
    U->>I: 登录身份与票据，启动任务 301
    I->>I: 核对登录用户、票据、任务租户和动作
    I->>E: 传入已核实的操作人 alice、G 和 test
    E->>E: 核对内部调用及任务范围，启动任务 301
    E->>P: 用 test 上下文调用可用插件
    P-->>E: 回写任务 301 的结果
```

**平台联调示例**　A 代表 test 的 alice 调用，均携带 `X-Bk-Tenant-Id: test`。假定 S 无需额外启动参数。第 3 步还须通过网关的当前用户认证。此处演示 alice 本人启动，若由 bob 启动，应为 bob 单独申请票据，见第 4.5 节。

| 顺序 | 对外网关请求 | 请求体或查询结果 |
| --- | --- | --- |
| 1 | `GET /space/100/get_template_list/` | 流程 200 返回 `tenant_id="system"`，在平台显示为只读 |
| 2 | `POST /space/100/create_task/` | `{"template_id":200,"creator":"alice"}`。新任务 301 归 test |
| 3 | `POST /space/100/apply_token/` | `{"resource_type":"TASK","resource_id":"301","permission_type":"OPERATE"}`。申请人由网关认证，返回的 `data.user` 应为 `alice` |
| 4 | `GET /space/100/get_task_list/?template_id=200` | 在第 1 节三条来自 S 的任务中，alice 在 test 仅可见 301。carol 在 other 仅可见 302 |

### 4.2 流程版本与复制

- 创建流程时写入 R，覆盖 Web 默认模板、普通网关、A2Flow、序列化器创建及复制。`tenant_id` 只读。`get_template_list`、详情和 Web 列表在 global 下输出流程租户。列表新增“租户 ID”列和共享只读标识。
- system 模板对外只展示发布时确认的定义。正式快照满足所属模板一致、未删除、非草稿、非自动保存。按指定已发布版本或当前生效正式版本读取，使用同一份快照生成详情、复制内容和任务。只有草稿时不展示，不以“存在任一正式版”替代对实际读取快照的验证。
- 共享详情只返回编排和运行所需字段，不带草稿、私有调试输入、历史执行结果、触发器参数、Webhook 配置或凭证内容。发布前检查模板及其依赖可共享，禁止将私有值固化到公共流程。
- test 经 [create_template](../../../bkflow/apigw/views/create_template.py#L80) 传入 `source_template_id` 复制 S 时新建 T，写入 test 和实际复制人。重新生成模板、快照及节点标识，重新校验绑定应用、标签和引用。不继承原触发器、授权、私有凭证、订阅或调试上下文。递归复制时每个新模板都归 test，未复制的引用仍指向允许访问的正式版。保留既有不支持复制的节点限制。
- 解析嵌套子流程、子画布、转换后的子流程插件及决策表时，按**引用方模板归属**检查。test 可引用同一空间的 test 或 system 正式流程，system 发布的流程仅能引用可共享的 system 依赖。保存、发布、复制、调试及运行时加载都检查，不允许同租户跨空间引用。引用阻止删除时只给出本方可见信息。
- 归属租户独占修改、标签、发布、回滚、自动保存、删除、触发器和调试权限。[DebugContext](../../../bkflow/template/models.py#L779)继续按模板唯一。业务租户若要调试 S，先复制到 T。决策表按所属模板及实际动作授权，含 `destroy`、`evaluate` 和内部执行读取。

### 4.3 任务与 Engine 内部协议

| 来源 | 租户取值 | 身份和资源检查 |
| --- | --- | --- |
| Web、普通 API、`create_task_by_app` | 已验证发起人租户 R | 模板属于可读集合，存在允许执行的正式版，记录实际模板版本 |
| `create_task_without_template` | 发起人租户 R | 按 R 检查完整流程树、引用、插件、凭证和作用域，无模板也不得取空间租户 |
| Mock、Debug | 发起人租户 R | 关联模板必须归 R，调试历史与任务结果只在 R 内可见 |
| 子流程、子画布 | 继承父任务空间和任务租户 | 内部模板读取带实际空间与父任务租户，自动执行沿用已核实的父任务执行身份 |
| 定时任务 | 模板创建时固化的租户 | 按下一节核对模板、周期配置和实际执行人 |

**现状与目标**　[普通建任务 API](../../../bkflow/apigw/views/create_task.py#L103)当前从空间取租户。若沿用这个取值，alice 从 S 发起的任务会被记为 system。global 必须在 Interface 从已验证的发起人确定租户并写入任务。后续操作只读取任务自身归属，禁止根据当前操作人、模板或空间重算任务租户。

**模块调用**　扩展 [TaskComponentClient](../../../bkflow/contrib/api/collections/task.py#L26)，由 Interface 在认证模块请求中设置现有 `Bkflow-Internal-Space-Id` 和拟新增的 `Bkflow-Internal-Tenant-Id`。内部头只由服务端构造，不能从外部同名请求头复制。多租户任务及周期任务调用在迁移完成后必须携带两者。single 下传递已核实的空间租户，关闭多租户时不新增必填字段。

[EngineTenantScopeMixin](../../../bkflow/utils/tenant.py#L104) 校验模块身份及两项归属。任务按 `space_id + tenant_id`，周期任务按 `config.space_id + config.tenant_id` 查询。创建、更新时检查内部上下文与写入值一致。详情、状态批查、列表、父子任务、操作、标签、批删、节点日志、输出、快照、调试记录和操作记录共用该范围。默认引擎路由 `space_id=0` 不能代表业务空间。仅凭任务 ID 的入口先在可信模块内按 R 定位最小归属信息，再校验实际空间与应用绑定并向目标引擎请求。无法唯一定位则拒绝。

**谁核验执行人。** Interface 负责在发出操作请求前确认操作者属于任务租户、具有本次动作权限。Engine 接受已认证的内部调用，校验空间和任务租户后执行，无需再次查询用户目录。该分工要求所有人工操作入口都经过 Interface 核验。直接调用普通操作 API 的请求不经过用户票据签发，必须另行检查。

| 入口 | Interface 如何确定操作者及权限 |
| --- | --- |
| [iframe 操作任务](../../../bkflow/interface/task/view.py#L233) | 从登录身份取操作人。按第 4.5 节核对用户票据、任务归属及动作，不能用请求体替换登录用户 |
| [普通 `operate_task`](../../../bkflow/apigw/views/operate_task.py#L44)、[人工节点操作](../../../bkflow/apigw/views/operate_task_node.py#L57) | 可由应用直接调用，不依赖 iframe 票据。按第 2.3 节核验应用授权及 `operator` 所代表的用户，要求其租户与任务一致。无法核实时拒绝，不能直接转发姓名 |
| [`operate_task_by_app`](../../../bkflow/apigw/views/operate_task_by_app.py#L36) | 从网关已认证用户取操作人，同时检查应用与模板绑定、实际空间、任务租户和动作权限 |
| 定时、子任务与系统回调 | 定时由第 4.4 节核对创建人，子任务沿用父任务上下文。回调走既有回调认证，核对关联任务和节点，按持久化数据恢复租户。系统回调标记不能用作用户身份或任务租户 |

[启动任务](../../../bkflow/task/operations.py#L411)时将核实后的 `operator` 写为 `executor`。创建人、执行人和每次操作人分别记录。bob 启动 alice 创建的任务后，alice 仍是创建人。重试、暂停、恢复、撤销和节点操作分别检查当次操作人。禁止扩展上下文覆盖空间、任务、租户和执行人等字段。

#### 4.3.1 自动操作、回调与人工操作（T07）

**三条路径均保留 `operator="system"` 作为自动操作的审计标记，业务租户从实际任务恢复。** 以 test 任务为例，自动操作前后均保持 `tenant_id="test"` 和原有 `creator`、`executor`。不把 system 当作本次业务用户，也不将自动动作记到原执行人名下。普通用户通过 UI 或 API 发起的撤销、重试、节点操作仍走第 4.3 节的人工授权流程。

| 路径 | 信任依据及处理位置 | 允许的动作和失败处理 |
| --- | --- | --- |
| [调试锁过期回收](../../../bkflow/template/debug/service.py#L452) | Interface 根据已授权的模板和过期的 DebugContext，保存原 `active_task_id`，只在条件更新成功后发起内部撤销。Engine 核对实际空间、租户、模板及 `create_method="DEBUG"` | 仅撤销刚回收的旧调试任务。[级联撤销](../../../bkflow/task/operations.py#L332)也须核实父子关系和每个子任务的空间、租户。竞争失败不撤销，目标不符或撤销失败记告警，不影响新任务 |
| [节点自动重试](../../../bkflow/task/celery/tasks.py#L119) | Engine worker 按[重试策略](../../../bkflow/task/signals/handlers.py#L43)重新加载任务，对照根流程、节点、重试轮次、策略上限和当前状态。由持久化任务恢复空间和租户 | 仅重试对应节点，沿用任务执行上下文，不新建 system 任务。策略失效、关联冲突或重复消息不重复执行。人工重试仍核验当次用户 |
| [开放插件回调入口](../../../bkflow/apigw/views/operate_task_node.py#L47) | 外部回调先经网关应用认证、空间绑定及请求租户检查。Interface 按任务归属转发，由 [Engine 回调处理](../../../bkflow/task/operations.py#L783)校验回调令牌、有效期、任务、节点、运行 ID、请求 ID 与节点版本 | 只允许完成对应运行的回调。出现回调头仅用于选择处理分支，验证通过才允许推进节点。身份或归属冲突时拒绝。有效重复通知沿用幂等处理，不重复推进，也不退回人工操作路径 |

**实现约束。** 由服务端调用点区分人工、调试回收、自动重试和插件回调，审计记录动作来源、真实空间、任务租户和关联 ID。对外传入的 `operator` 文本不提供任何内部权限。经 Interface 的自动请求需使用已认证的内部调用及限定的动作来源，Engine 本地重试由受控 worker 触发。缺少可信租户时停止对应操作并告警。

**另查插件取消链路。** [任务撤销](../../../bkflow/task/operations.py#L519)可能派发异步取消，[现有取消请求](../../../bkflow/task/operations.py#L269)会把 `operator` 传给网关作为用户名。global 自动回收时，取消请求使用任务租户及该租户可用的应用凭证，禁止把审计标记 system 当成真实用户名传出。若插件要求用户身份，只允许使用该租户已明确授权且仍有效的执行身份。无法满足时停止外部取消并告警、记录待补偿项，不将远端状态误报为已取消。

### 4.4 定时任务

```mermaid
sequenceDiagram
    participant I as Interface
    participant E as Engine
    participant W as 定时 worker
    I->>E: 创建或更新周期配置，写入 G、模板 T、test
    W->>E: 读取到期配置
    W->>I: 按 G 和 T 获取正式模板及可信归属
    I-->>W: 返回模板租户、创建人核验结果和正式版本
    alt 模板与周期配置相符，执行人有效
        W->>E: 创建 test 任务并以核实后的身份启动
    else 信息缺失、身份失效或归属冲突
        W->>W: 停止本次触发，记录失败并告警
    end
```

[PeriodicTriggerHandler](../../../bkflow/template/models.py#L573) 的创建和更新都从模板取得归属及创建人，更新者不接管执行身份。修改定时器要求拥有模板写权限。[定时执行入口](../../../bkflow/task/celery/tasks.py#L274)通过内部模板接口核对当前空间、模板、有效正式版本、周期租户和创建人。即使周期租户非空也需比较。global 数据缺失时停止，不得从空间恢复为 system。旧 single 周期任务单独沿用可证明归属的兼容路径。Engine 不直接访问 Interface 数据库。

<a id="user-tokens"></a>

### 4.5 编排流程与用户票据（A6）

**BKFLOW-TOKEN 授权给具体用户。** 应用负责发起申请，票据只能由被授权用户在指定空间、资源和动作范围内使用。同一应用下的两位用户也不能共用一张票据。[接入规范](../../../bkflow/apigw/docs/zh/apply_token.md#L18)要求平台先检查用户业务权限。票据不能替代用户登录、网关应用认证或其他接口要求的调用权限。

#### 4.5.1 本人申请与应用代申请

| 对比项 | [`apply_token`](../../../bkflow/apigw/views/apply_token.py#L51) | [`apply_token_by_app`](../../../bkflow/apigw/views/apply_token.py#L63) |
| --- | --- | --- |
| 网关校验 | [应用、当前用户和接口调用权限](../../../bkflow/apigw/management/commands/data/api-resources.yml#L257) | [应用和接口调用权限](../../../bkflow/apigw/management/commands/data/api-resources.yml#L373)，申请时无需目标用户在线 |
| 票据给谁 | 当前认证用户 `request.user.username`。请求体不能改成其他用户 | 应用在请求体 `user` 中指定的用户 |
| 典型用法 | alice 在平台打开自己的 T，申请编排权限 | 平台为同租户的 bob 单独申请任务 301 的操作权限 |
| global 新增要求 | 认证用户租户与 R 一致，按 R 核对资源及动作 | 通过可信用户目录确认目标用户有效且属于 R。无法核实时拒绝代申请 |
| 票据消费 | alice 登录后使用自己的票据 | bob 登录后使用自己的票据 |

当前两个接口都调用同一套[签发服务](../../../bkflow/permission/services.py#L65)。[Token 主表](../../../bkflow/permission/models.py#L126)已有用户名、空间、过期时间和授权集合摘要，尚无租户字段。[现有测试](../../../tests/interface/apigw/test_apply_token.py#L310)覆盖了代申请的目标用户可用、其他用户不可用。下列租户约束属于本次新增设计。

#### 4.5.2 alice 编排流程 T

1. **平台判定业务权限。** alice 在平台选择编辑 test 自有流程 T。平台确认 alice 对 T 有编辑权限。若只有查看权限，平台不得申请 EDIT。若选择 system 公共流程 S，画布只读。alice 可以直接运行 S，若需修改则先复制为 T，再为 T 申请编辑权限。
2. **网关验证身份。** 平台以绑定应用 A 调用 `apply_token`，同时提供 alice 的用户认证材料。网关校验应用、用户和接口调用权限。仅应用认证通过不能为当前用户走该接口。
3. **BKFlow 签发或复用。** Interface 从已认证身份取得 alice，核对 A 与 G 的绑定、请求租户 test、T 的归属和 EDIT 动作。通过后返回 `data.user="alice"` 和 `data.token`。应用把票据交给 alice 的编排页面。
4. **iframe 消费票据。** [页面请求](../../../frontend/src/api/ajax.js#L26)携带登录态及 `Bkflow-TOKEN`。[票据校验](../../../bkflow/permission/services.py#L133)和[模板权限检查](../../../bkflow/template/permissions.py#L136)核对登录用户、空间、有效期、目标模板和动作。global 再核对登录租户与票据租户。bob 即使也在 test，使用 alice 的票据仍会被拒绝。

以下只展示业务字段，认证材料由网关协议另行传递。为 T 申请编辑票据时无需在正文传用户名。

```http
POST /space/100/apply_token/
X-Bk-Tenant-Id: test
Content-Type: application/json

{
  "resource_type": "TEMPLATE",
  "resource_id": "201",
  "permission_type": "EDIT"
}
```

#### 4.5.3 授权另一位用户启动任务

alice 的模板 EDIT 票据不能用于启动普通任务。平台确认 bob 对任务 301 有操作权限后，可在 bob 登录时以他的认证身份调用 `apply_token`，也可由应用 A 调用以下代申请接口。两条路径都要求 **被授权用户租户 = 请求租户 = 任务租户**。模板 S 归 system 不影响这项判断。

```http
POST /space/100/apply_token_by_app/
X-Bk-Tenant-Id: test
Content-Type: application/json

{
  "user": "bob",
  "resource_type": "TASK",
  "resource_id": "301",
  "permission_type": "OPERATE"
}
```

代申请成功后，只有 bob 能凭此票据启动任务 301。向 other 的 carol 代申请必须拒绝。若平台直接调用操作 API，则按第 4.3 节核验操作者，不依赖此票据。

#### 4.5.4 动作与票据生命周期

| 授权 | global 的使用边界 |
| --- | --- |
| VIEW | 查看获准的模板正式内容或本租户任务。不能启动、修改或调试 |
| EDIT | 修改本租户模板及其可编辑资源，不授予共享模板写权限 |
| MOCK | 调试本租户模板与相应 Mock 任务。global 的普通任务操作明确要求 OPERATE，保留 single 现有 MOCK 兼容行为 |
| OPERATE | 操作具体的本租户任务或本租户作用域内的任务，不提供模板编辑权 |

为 test 用户签发 system 共享流程 S 的 VIEW 时，票据归 test，模板仍归 system。签发时逐项核对空间、资源类型、归属、作用域和授权动作。组合票据沿用现有开关、数量限制与完整性检查，一张票只有一个空间、一个租户和一个用户，任一项不合规则整张拒绝。SCOPE 按实际目标类型、租户和作用域匹配。例如 S 的作用域允许 test 用户操作从 S 生成的 test 任务，但不能由此修改 S。

[票据服务](../../../bkflow/permission/services.py#L65)在 global 下的复用条件包含空间、签发租户、用户、授权集合和有效期。读取、请求内缓存、续期、撤销、授权汇总、父子任务匹配均使用同一租户。消费时先比对登录用户、登录租户、票据和实际空间，再验证完整授权与目标动作。过期、撤销、主体失效、资源归属变化时拒绝。Token 不替代平台 API 的应用认证。

#### 4.5.5 迁移窗口内旧 single 票据（P06）

**先兼容读取，再批量回填，最后关闭兼容。** 新增 `Token.tenant_id` 允许 SQL NULL 到回填验收完成之间，符合下表的旧 single 票据可以继续使用。新版本签发的票据从第一次写入就必须带归属。兼容分支只在升级已有 single 数据的部署中显式启用，全新安装默认关闭。兼容状态不跟随单次请求或 global 新建开关改变。

| 状态 | 读取、授权与复用规则 |
| --- | --- |
| 已有非空 `Token.tenant_id` | 直接核对签发租户与可信请求租户。值冲突时拒绝，不能退回空间推断 |
| 迁移窗口内 SQL NULL，关联空间为已核实的 single | 用票据自身的 `space_id` 找到有效空间，核对目标空间一致、空间归属可信且与请求租户一致。仅在本次校验中以空间租户作为有效签发租户，再校验用户、有效期、完整授权和目标动作 |
| global 票据为 NULL、空串或空白，single 票据为空串或空白，或空间归属不明 | 不授予访问或续期。历史空模式需先明确归一为 single。空间缺失、已删除或存在归属冲突时拒绝，记录待处理项 |
| 窗口关闭后 | 不再推断任何空归属，残留空值拒绝并告警。关闭多租户的旧部署继续按原有 default 语义处理，不要求旧客户端补传新字段 |

- **统一判定。** [消费与请求内缓存](../../../bkflow/permission/services.py#L133)、[授权汇总](../../../bkflow/permission/services.py#L162)、[签发复用](../../../bkflow/permission/services.py#L65)、[续期及撤销](../../../bkflow/permission/services.py#L108)共用上述范围。仅已核实的 single 在窗口期可将 SQL NULL 纳入同空间候选。缓存键带有效租户，锁定后复核归属，撤销覆盖本范围的旧票据。缺少空间参数时先按票据实际关联解析空间，无法确认请求范围的调用不得使用兼容分支。过期、已撤销或授权明细不完整的票据不得恢复。
- **禁止访问时补写。** 读取和复用不改 `tenant_id`。正常续期遵循原有开关，撤销照常生效。只有独立回填任务按核实过的空间关系补租户，不从首次访问者推断。回填只更新仍为空的租户列，不覆盖并发续期、撤销、用户和授权明细。
- **退出条件。** 所有旧写入进程已退出。复跑回填无新增变更，有效未归属票据为 0，冲突项已失效或处理。关兼容后复跑 P06，确认无残留访问，再按第 6.1.4 节收紧数据库约束。若未补齐有效票据，不提前切换到严格读取。

## 5. 共享资源与运行数据

| 资源 | 首期处理 |
| --- | --- |
| 插件 | 编辑目录为 R 与 system 的并集，任务运行允许任务租户与 system 的插件。执行请求始终使用任务租户，包括调用 system 共享插件时。请求租户为 system 时去重 |
| 凭证 | 仅当前空间有效 system 管理员可管理和列举，内容加密入库、返回脱敏。应用认证、平台超管、模板编辑权和任务票据均不能单独代替管理授权 |
| 标签 | 默认标签保持只读。空间公共标签由空间管理员维护，业务方可为本租户资源关联或解除允许的标签。引用计数和删除检查按可见范围返回 |
| 变量 | 空间变量由管理员维护。仅明确允许共享的非敏感变量可注入业务租户任务，首期不引入同名租户私有变量。未划分共享范围前默认不向业务租户注入空间变量 |
| Webhook 与通知 | 订阅和投递携带可验证的租户范围。任务事件按任务租户分发，模板事件按模板租户分发。不可把 system 模板的订阅和接收人直接沿用到 test 任务。无明确租户的订阅不接收 global 业务事件 |
| 统计 | 任务和节点事实记录按任务租户归集，模板统计按模板租户归集。日报与插件汇总将租户加入分组和唯一键。尚未按租户重算的 global 数据不进入任何租户报表 |

**插件实现范围**　调整 `BKPluginManager.for_space` 和 [schema 服务](../../../bkflow/plugin/services/plugin_schema_service.py#L239) 4 处、[详情](../../../bkflow/plugin/services/plugin_detail.py#L235) 1 处、[批量处理](../../../bkflow/plugin/handlers.py#L126) 1 处。同步传递实际租户至远程详情、表单和插件快照。租户相关缓存按租户区分，读缓存前先授权。插件票据校验要检查目标模板或任务及动作。`BK_PLUGIN_SYNC_TENANTS` 纳入使用私有插件的租户，system 自动同步。code 保持全局唯一，拉取失败或归属冲突时保留上一轮目录、告警并重新同步。

**凭证执行规则**　把管理、查看候选项和运行时使用拆开。首期空间凭证及空间默认凭证限 system 使用，原有 ALL、PART 和相同 scope 都不视作跨租户授权。业务任务可走现有任务级凭证协议提供本次运行所需值。对于必须引用 system 私有凭证的模板，发布前提示依赖不可共享，业务方创建任务时再次检查，无法满足则拒绝。检查覆盖[模板可选项](../../../bkflow/template/views/template.py#L946)、[引用解析](../../../bkflow/space/credential/resolver.py#L27)以及[空间默认配置](../../../bkflow/space/views.py#L369)，内部执行结果和日志保持脱敏。

## 6. 数据与接口变更

<a id="fields"></a>

### 6.1 字段设计与写入规则

**全租户空间的落库值固定为 `Space.tenant_mode="global"` 和 `Space.tenant_id="system"`。** 空串只出现在第 2.1 节的 PaaS 应用可用范围。不能把 `app_tenant_id` 复制到空间，也不能把空间的 system 复制到所有子资源。

#### 6.1.1 空间、绑定应用与管理员

[Space](../../../bkflow/space/models.py#L53) 已有两个租户字段及 global 枚举。首期复用现有列，创建服务负责组合校验和显式写入。表中“现有”指基线代码，“目标”指本期要实现的行为。

| 字段 | 现有 Django 定义 | 目标写入、更新和读取规则 |
| --- | --- | --- |
| `Space.tenant_mode` | `CharField(max_length=255, choices=TENANT_MODE, null=True, blank=True)`，模型无默认值 | 新建省略模式时显式写 `single`。全租户必须传 `global`。禁止由租户 ID 反推模式。编辑不改模式 |
| `Space.tenant_id` | `CharField(max_length=255, default="default")`，非空列 | global 仅允许 `"system"`，服务端核对后写入。拒绝缺失、null、空白、`"default"` 和业务租户 ID。原有模型默认值只用于旧兼容语义 |
| `Space.app_code` | `CharField(max_length=32)`，必填 | 创建时写入核实过的全租户应用 A。API 先比较请求原值与认证应用，Web 核实所选应用。global 禁止换绑。一个空间只绑定一个应用，保留现有每应用空间配额 |
| `Space.create_type` | `CharField(max_length=32)`，默认 `API` | 由服务端按入口写 `WEB` 或 `API`，忽略客户端提供的创建方式 |
| `Space.creator`、`updated_by` | 继承 [CommonModel](../../../bkflow/utils/models.py#L32)，均为 `CharField(max_length=32, null=True, blank=True)` | global 创建时均写已验证的 system 用户名。编辑只更新 `updated_by`，不替换创建人 |
| `SpaceConfig` 的 `superusers` | [已有配置](../../../bkflow/space/models.py#L234)，`(space_id, name)` 唯一，`value_type="JSON"`，`json_value` 为用户名数组 | 与空间同事务写 `[创建人用户名]`。拒绝创建时指定 `config.superusers`。后续仅添加有效 system 用户，校验登录租户和名单，保留最后一名有效管理员 |

保留 `name`（最长 32、唯一）、`platform_url`、`desc` 等现有字段及入口校验。创建或编辑成功后重新读取空间详情，模式、归属及应用必须与数据库一致。global 编辑未传上述不可变字段时保持原值，传同值可接受，传不同值拒绝且不落库。

| 多租户开关 | 入口、模式及归属 | 预期持久化 | 必须同时满足 |
| --- | --- | --- | --- |
| 开 | Web 或 API，`global/system` | `global`、`system` | 第 2.2 节的创建资格、认证、应用绑定和初始管理员条件均通过 |
| 开 | `global` 搭配其他值或缺少归属 | 拒绝，空间及初始配置都不产生 | 不自动修正为 system |
| 开 | 明确传 `single` 或省略模式，归属为 `system` 或 `test` | `single`、对应请求租户 | 按原入口校验租户等值，system 也能拥有 single 空间 |
| 关 | 省略模式或传 `single`，租户省略或为空 | `single`、`default` | 保留 [TenantIDField](../../../bkflow/utils/tenant.py#L9) 及旧接口对其余输入的行为 |
| 关 | `global` | 拒绝 | 关闭多租户的部署不能创建全租户空间 |

**写入顺序**　先在 [CreateSpaceSerializer](../../../bkflow/apigw/serializers/space.py#L29) 校验结构和组合，再由 [Web 视图](../../../bkflow/space/views.py#L261) 或 [网关视图](../../../bkflow/apigw/views/create_space.py#L51) 提供可信身份，调用同一创建服务。移除 [Web 二次保存](../../../bkflow/space/serializers.py#L41) 对已验证 global 模式的 single 覆盖。空间、首位管理员、版本配置任一步失败都回滚。不要把 ORM 的 `default="default"` 当作通过身份校验的证据。

#### 6.1.2 模板、票据、任务与周期配置

`R` 表示第 2.1 节解析出的请求租户。新租户字段沿用当前接口 32 字符上限，先核查存量长度。已有 255 或 64 字符的列不缩短。若发现有效租户超过 32 个字符，先统一评估接口、存储与索引长度再迁移，禁止截断。

| 模型及字段 | 变更和存储类型 | 由谁写入 | 后续约束 |
| --- | --- | --- | --- |
| [Template](../../../bkflow/template/models.py#L116)`.tenant_id` | **新增** `CharField(max_length=32, null=True, blank=False)`，过渡期无业务默认值 | Interface 创建时取 R，复制时取复制者的 R。single 从核实过的空间取值，关闭多租户沿用 default 语义 | 列表和详情对 global 输出只读字段。修改、发布、回滚、删除均不转移归属。覆盖 Web、API、A2Flow 和递归复制 |
| [TemplateSnapshot](../../../bkflow/template/models.py#L391)`.template_id`、`draft`、`auto_save`、`is_deleted` | **复用**现有模板关联和状态，不新增独立租户列 | 由实际父模板确定归属 | 验证所读快照确属该模板，已发布且三个布尔标记均为 false。没有合法正式快照时不对外共享 |
| [Token](../../../bkflow/permission/models.py#L126)`.tenant_id` | **新增** `CharField(max_length=32, null=True, blank=False)`，过渡期无业务默认值 | Interface 签发时写 R，并核对被授权人租户。共享模板的 VIEW 也按 R 签发 | 一张票固定一个 `space_id`、租户和 `user`。续期不改变归属。复用查询、缓存、撤销、权限汇总均需带租户 |
| [TokenGrant](../../../bkflow/permission/models.py#L228)`.token_id` | **复用**主票据外键，授权项存资源类型、资源 ID、动作与摘要 | 从主票据继承租户，不重复存储 | 保留 `(token, grant_hash)` 唯一约束与整票完整性校验。租户不混入单项授权摘要 |
| [TaskInstance](../../../bkflow/task/models.py#L156)`.tenant_id` | **复用** `CharField(max_length=255, default="default")` | 手动、无模板、Mock 和调试取已验证发起人租户，定时取模板租户，子任务取父任务租户 | Engine 创建时核实写入值与内部租户一致。固定后不可修改。禁止从共享流程、空间或客户端扩展参数重新推导 |
| `TaskInstance.creator`、`executor` | **复用**两个 `CharField(max_length=32, blank=True)` | 建任务写创建人，启动成功写已验证的实际操作人。后续操作者记入操作记录 | alice 创建、bob 启动时二者分别为 alice、bob，`tenant_id` 始终为 test。无启动记录时不得把创建人当成执行人 |
| [PeriodicTask](../../../bkflow/task/models.py#L585)`.config`、`template_id`、`creator` | **复用** JSON 对象、整数模板 ID、长度 32 的创建人。JSON 中 `space_id` 为整数，`tenant_id` 为字符串 | [创建和更新](../../../bkflow/template/models.py#L580)均从模板写空间和模板租户。创建人取模板创建人，更新者不接管 | 触发前按第 4.4 节再次比对。global 缺失或不一致时跳过并告警。不要新增同义的顶层周期租户列 |
| [BKPlugin](../../../bkflow/bk_plugin/models.py#L159)`.tenant_id` | **复用** `CharField(max_length=64, default="", blank=True, db_index=True)` | 目录同步按可信插件归属写入 | 历史空值不等于 system。插件 code 仍全局唯一。编辑按 R，运行按任务租户，均可使用 system 共享插件 |

**目标数据样例**　示例 ID 用于说明关联。真实测试取本次接口返回的主键，票据原文不进入文档或日志。

| 对象 | 所属空间 | 租户字段 | 身份与关联 |
| --- | --- | --- | --- |
| G | 100 | `Space.tenant_id=system` | `tenant_mode=global`，应用 A，创建人是 system 管理员 |
| S、T | 100 | S 为 system，T 为 test | T 是 alice 从 S 复制的新模板，快照指向各自模板 |
| alice 查看 S 的票据 | 100 | `Token.tenant_id=test` | `user=alice`，授权项 `TEMPLATE / 200 / VIEW` |
| bob 启动 301 的票据 | 100 | `Token.tenant_id=test` | `user=bob`，授权项 `TASK / 301 / OPERATE` |
| 手动任务 301 | 100 | `TaskInstance.tenant_id=test` | `template_id=200`，`creator=alice`，启动后 `executor=bob` |
| T 的周期任务 | 100 | `config.tenant_id=test` | `template_id=201`，`config.space_id=100`，`creator=alice` |

#### 6.1.3 统计、事件和内部调用

- **统计明细。** 在 [statistics 模型](../../../bkflow/statistics/models.py#L35) 增加与模板同规格的 `tenant_id`。`TaskflowStatistics`、`TaskflowExecutedNodeStatistics` 取任务租户。`TemplateStatistics`、`TemplateNodeStatistics` 取模板租户。模板 S 的使用次数按实际任务租户统计，避免将所有调用计入 system。
- **统计汇总。** `DailyStatisticsSummary` 和 `PluginExecutionSummary` 同样新增 `tenant_id`。分组、查询和写入键与唯一约束同时调整，分别为 `(date, space_id, tenant_id, scope_type, scope_value)` 和 `(period_type, period_start, space_id, tenant_id, plugin_source, component_code, version)`。历史汇总按明细重算，不把已有整行归给 system。上线前确认多 Engine 共享统计库时现有 `task_id` 唯一性假设成立。
- **事件与订阅。** 任务和模板事件的内部消息分别携带源对象的 `space_id`、`tenant_id`、`task_id` 或 `template_id`。接收方与重试任务按同一组归属选择订阅。现有 [Webhook 历史查询](../../../bkflow/utils/webhook.py#L59) 只按 delivery ID 查询，需先校验实际任务并限缩历史范围。首期模板订阅沿关联模板认定归属。空间级订阅若无法证明接收租户，不接收 global 业务事件。若需要面向业务租户的空间级订阅，在启用前单独确认订阅与租户的持久化映射，不直接改第三方库表。
- **内部调用。** 在[内部头配置](../../../config/default.py#L102)旁定义拟新增的 `APP_INTERNAL_TENANT_ID_HEADER_KEY = "Bkflow-Internal-Tenant-Id"`。由 [TaskComponentClient](../../../bkflow/contrib/api/collections/task.py#L26) 为任务和周期任务传递可信租户及原有空间头。Engine 先校验模块身份，再用两项归属过滤。`operator` 从已核验的业务参数传入，不从外部同名内部头获取。

#### 6.1.4 索引、存量数据与迁移顺序

| 位置 | 索引或约束目标 | 验证方法 |
| --- | --- | --- |
| Template | 候选 `(space_id, tenant_id, is_deleted, id)` | 用自有流程和 system 正式流程合并后的分页查询检查执行计划，保留已有 scope 索引 |
| Token | 复用索引改为 `(space_id, tenant_id, user, grant_set_hash, expired_time)` | 与 [issue_token](../../../bkflow/permission/services.py#L65) 的查询条件一起改。允许并发生成等价有效票据，不新增集合唯一约束 |
| TaskInstance | 候选 `(space_id, tenant_id, is_deleted, create_time)` | 每种引擎库用实际任务列表和时间排序语句检查执行计划，保留按模板和 scope 的查询能力 |
| 统计汇总 | 第 6.1.3 节两组唯一键 | 同日、同空间、同 scope 或插件的 test 和 other 各有一行，同租户重复汇总不新增重复行 |

1. **盘点。** 按实际数据库和引擎记录基线行数、租户最大长度、空值、模式与归属异常、孤立关联及仍有效的旧票据数量。区分明确的 single、历史空模式、合法 global、冲突项。历史空模式仅在确认来源后归一为 single。
2. **扩展。** 先生成可空列与兼容索引，允许旧进程共存。新代码对新记录必须显式赋值，读写兼容阶段保持 global 创建关闭。按第 4.5.5 节开启旧 single 票据兼容，先升级所有写入者，再进行最终回填。新增列暂时可空不代表 global 运行时允许空值。
3. **回填。** 用独立数据迁移或幂等管理命令按主键分批处理。只从已核实的 single 空间回填模板和可证明归属的票据。归属不明的票据失效并重签，不能靠首次访问补写。对任务和周期配置逐引擎核实，严禁用[旧空间批量回填命令](../../../bkflow/contrib/init_tenant/management/commands/backfill_tenant_ids.py#L48)将 global 数据统一写成 system。统计与事件从可信源恢复，不能证明归属的业务数据隔离待核。
4. **核对。** 每批输出扫描、待更新、成功、跳过和冲突数及可续跑游标，记录不含票据值的异常定位信息。对同一批再跑一次，待更新数应为 0。比对旧任务、票据有效期、资源授权项及历史报表，不得改变已核实的归属。
5. **收紧。** 先按第 4.5.5 节验证并关闭旧票据兼容。有效数据均无空值和冲突、失效历史记录已按保留策略处理后，再以单独迁移将新增列改为 `null=False`。未满足前保留兼容列并阻断异常资源，禁止填入任意默认租户来通过迁移。汇总唯一键调整与写入程序切换须协调，避免旧进程继续按无租户键覆盖新记录。

### 6.2 网关与前端

| 接口组 | global 目标行为 |
| --- | --- |
| `create_space` | 在多租户开启时支持 global。保留 single 默认值和原有应用态协议。应用身份、用户身份和请求体按第 2 节检查 |
| `create_template`、`create_template_with_a2flow`、复制 | 服务端写租户，复制源走可读集合，新模板归调用方。客户端不能写入归属 |
| `get_template_list`、详情、版本与预览 | 按可读集合先过滤后分页，返回模板 `tenant_id`，不同租户只读正式版本。共享详情按字段裁剪 |
| 修改、发布、回滚、标签、删除、定时器 | 只操作归属 R 的资源，关联清理和批量操作使用同一集合 |
| `create_task`、`create_mock_task`、`create_task_without_template`、`create_task_by_app` | 服务端决定任务租户。保留旧版参数结构，按任务来源核实用户与引用 |
| `get_task_list`、详情、批量状态、操作与节点接口 | 服务端固定任务租户。执行前校验对象及操作者，错误沿调用链保留。不得按模板租户过滤任务 |
| `apply_token`、`apply_token_by_app`、`revoke_token` | 两种申请均签给用户，前者取已认证本人，后者核实指定用户。按 R 约束签发、复用、消费、续期及撤销。详见第 4.5 节 |
| 配置、凭证、变量、空间级订阅 | 仅凭应用身份不开放管理接口。global 通过 system 管理入口维护。画布只返回渲染所需的非敏感控制项 |

**错误约定**　创建参数缺失、格式错误、`global` 与非法 `tenant_id` 的组合按字段校验失败处理，组合错误定位到 `tenant_id`。通过字段校验后，BKFlow 对身份缺失、应用不匹配、实际资源归属冲突、跨租户动作返回 HTTP 403，通用提示中不列出其他租户资源。网关在请求到达 BKFlow 前拒绝时，按网关实际认证协议记录状态码与错误码。已授权范围内资源不存在沿用原接口语义，新接口可用 404。下游明确拒绝时不能包装为业务码 500 或成功响应。写请求校验未通过时不得产生任务、调度、授权或事件。

**页面改动**　多租户开启且当前用户属于 system 时，创建弹窗才展示“全租户空间”，默认仍选单租户。保留首次申请入口。编辑页只读展示模式和归属，避免 [前端提交逻辑](../../../frontend/src/store/modules/system.js#L35)覆盖既有归属。空间列表、当前空间身份、路由和管理操作都使用同一有效管理员规则。流程列表展示“租户 ID”，共享行只开放获准的查看、复制和创建任务动作。iframe 支持目标详情、编辑和操作，外部平台负责列表。新增文案同步中英文。

**文档同步**　实施时逐项修订 [api-resources.yml](../../../bkflow/apigw/management/commands/data/api-resources.yml)、[对应中文源文档](../../../bkflow/apigw/docs/zh)并执行 `bash scripts/apigw_docs.sh` 生成并同步提交 `apigw-docs.zip`。区分 single 的空间等值条件、global 的资源归属条件及管理入口。同步更新[原租户约定](../../../docs/specs/2026-09-15-tenant-boundaries.md)与项目权限规则。按第 2.2.1 节同步修正空间配额判断及提示，并在创建接口文档中写明上限。

## 7. 实施与发布

| 顺序 | 工作 | 通过条件 |
| --- | --- | --- |
| 1 · 核实外部能力 | 用 iamv4 实测应用核对网关身份映射、创建空间时的用户认证、Web 应用类型查询、用户归属查询和插件服务 | 保留脱敏的 system 建空间与 test 调用样例。缺少身份依据的入口保持关闭，不影响 single |
| 2 · 扩展存储 | 生成 Interface、各 Engine、统计库迁移。增加兼容读写，预演并执行存量回填 | 已核实的 single 数据复跑无额外变化。冲突有记录，未确认数据不能进入 global |
| 3 · 传递身份 | 先让 Engine 识别内部租户，再部署 Interface、worker 和调度逻辑，验证各引擎均收到正确范围后启用强校验 | 混合版本期间保持 global 创建关闭。引擎能拒绝同空间跨租户读取与写入 |
| 4 · 资源和页面 | 落实模板、任务、票据、插件、凭证、关联资源策略和前端交互，完成网关定义与文档同步 | 通过下列验收，检查旧 single、关闭多租户、SDK 和 iframe 路径 |
| 5 · 试运行 | 先由指定应用在测试环境创建一个 global 空间，验证 system、test、other，再逐步开放新建 | 创建失败、租户冲突、周期跳过、插件同步和事件投递都有可追踪记录，未出现跨租户结果 |

建议单独设置“允许新建全租户空间”的发布开关，默认关闭，只限制新建，不能控制既有空间的隔离检查。**回退时**先关新建，暂停异常范围内的调度、写入或投递，保留可识别 global 的兼容版本和归属字段。对照任务、票据、事件记录修复并逐步恢复。已经写入共享数据后，不关闭多租户开关，也不直接回退到只认识空间租户的旧版本。

## 8. 验收清单

准备 G 和 H 两个空间，A 和 B 两个全租户应用，system 与 test 各一个单租户应用。test 和 other 使用相同业务 scope 值。沿用第 1 节的 alice、bob、carol、S、T 和任务编号。各用例独立准备初始状态。除正向用例外，还要核对拒绝后数据库、队列和回调无额外副作用。

| 编号 | 场景 | 必须观察到的结果 |
| --- | --- | --- |
| C01 | 按第 2 节逐行验证 Web、API 创建，含省略模式、白名单代绑和未验证用户 | single / system 仍成功。只有符合全部条件的 global / system 成功，失败不残留空间或初始配置 |
| C02 | A 选 test 访问 G，B 访问 G，模板绑定为空或与 A 不同 | A 仅访问 test 范围。B 被拒绝。四个按模板绑定的接口不能跳过原绑定条件 |
| C03 | test 用户在管理员名单中、平台超管未在名单中、移除最后一位有效 system 管理员 | 外租户无免票管理权限，平台超管不能单独管理凭证，最后一位有效管理员保留 |
| C04 | 未单独开通租户、未加入空间管理员名单的 alice 和 carol 分别经 A 进入 G | 两人都能进入，无管理权限。进入后分别只看到各自获授权的本租户流程和 system 正式流程，跨租户详情请求被拒绝 |
| C05 | 同一应用分别已有 N−1、N、N+1 个空间，Web 和 API 分别创建并竞争最后一个名额 | N−1 时可新增一个，达到或超过 N 时拒绝，错误提示包含实际 N。混合模式合计，存量不变，并发仅一次成功 |
| F01 | S 同时有正式版和草稿，另有仅草稿的 system 模板 | test 只看正式内容，列表、详情、复制和建任务读取一致。看不到草稿和调试数据 |
| F02 | test 复制 S，递归复制子流程，引用 H 的模板，尝试修改 S | 合法副本及新子模板归 test，跨空间引用和修改 S 均拒绝 |
| T01 | 按第 1 节创建 301、302、303，按模板 ID 查询、翻页和查看详情 | 三方各自只能访问本租户任务，数量、节点日志、子任务和输出与列表一致 |
| T02 | 混合租户批次、全部删除、跨租户操作者、任务和周期配置的内部租户不符 | 混合批次整批拒绝。全部删除只覆盖本租户，关联触发器与其他租户数据不受影响 |
| T03 | 周期配置正确、缺租户、错误写入 system、创建人失效 | 仅正确配置触发。异常项不创建任务并有告警，旧 single 兼容路径可单独回归 |
| T04 | 普通 API、by_app、无模板、Mock、Debug、父子流程 | 每条路径核对任务租户、实际执行人和插件请求租户，跨租户调试拒绝 |
| T05 | alice 创建任务 301，平台为 bob 申请 OPERATE，bob 登录启动，再向 carol 代申请 | 任务归 test、创建人 alice、执行人 bob，插件以 test 执行。向 carol 代申请失败，不产生票据 |
| T06 | 分别经 `operate_task`、`operate_task_by_app` 和人工节点操作直接操作 301 | Interface 放行获授权的 test 操作者，拒绝跨租户或身份不明的操作者。拒绝时不下发执行指令。Engine 无需查用户目录，仍拒绝空间或任务租户不符的内部请求 |
| T07 | test 任务触发调试回收、自动重试、开放插件回调及撤销后的异步取消 | 三条路径按第 4.3.1 节分别核验来源。审计允许 system，执行租户仍为 test。外部取消无虚构用户，错误关联无副作用，重复消息不重复执行 |
| P01 | 同一 S、同名 scope 下两租户申请、复用、续期和撤销票据 | 票据互不影响。非本租户代签、混合授权及越权写入拒绝，普通任务仅 VIEW 或 MOCK 不能操作 |
| P02 | 两租户分别使用私有插件和 system 插件，再制造同步归属冲突 | 可用目录及缓存正确，执行保持任务身份，冲突保留上轮目录 |
| P03 | alice 为 T 申请 EDIT，分别测试仅有应用身份、已认证本人、请求体多传其他 `user`、bob 使用 alice 票据 | 仅应用身份无法调用 `apply_token`。成功票据只签给已认证的 alice，正文不能改变被授权人。alice 可编辑 T，bob 无法使用该票据 |
| P04 | alice 为 S 申请 VIEW 和 EDIT，复制为 T 后申请 EDIT，再尝试用 T 的 EDIT 启动 301 | 仅 S 的 VIEW 和 T 的 EDIT 签发成功。VIEW 票据归 test，S 保持只读。T 的 EDIT 不能启动普通任务 |
| P05 | A 代申请时分别指定同租户有效用户、无法核实的用户和其他租户用户，再测试票据过期与撤销 | 仅为获授权且可核实的同租户用户签发。过期或已撤销票据不能继续使用 |
| P06 | 分别在加列后、回填后、关闭兼容后验证旧 single 票据。另测 global 空值、错租户、撤销与并发续期 | 仅窗口内可信 single 的 SQL NULL 可兼容。首次访问不补写，回填后原票据继续有效。过期、撤销、冲突或 global 空值均不放行 |
| R01 | 共享模板含空间凭证、私有变量、同名标签、订阅与消息接收人 | 业务任务不能使用未授权的 system 凭证，不注入私有变量，标签计数、消息、投递和统计无跨租户数据 |
| R02 | 关闭多租户、旧 single、空模式、重复回填、发布中断和关闭新建 | 旧请求与返回协议保持兼容，归属不被重写，已建 global 的隔离始终生效 |

建议扩展 [Interface 租户测试](../../../tests/interface/test_tenant_boundaries.py)、[网关建任务测试](../../../tests/interface/apigw/test_create_task.py)、[票据测试](../../../tests/interface/apigw/test_apply_token.py)、[Engine 边界测试](../../../tests/engine/task/test_tenant_boundaries.py)和[存量兼容测试](../../../tests/engine/task/test_tenant_compatibility.py)。本表是上线前验收要求，尚未执行。12 月 17 日的静态评审见[方案评审记录](2026-12-17-global-space-review-design.md)。

<a id="todo"></a>

## 9. 待办事项

**本期设计补充**　空间配额在创建前按 `>=` 判断（第 2.2.1 节）。三类系统操作保留审计标记并分别验证来源（第 4.3.1 节）。旧 single 票据在迁移窗口内有条件兼容（第 4.5.5 节）。

**已确认**　平台普通用户可进入关联空间。iamv4 创建响应已确认应用可用范围为全租户（`app_tenant_mode="global"`、`app_tenant_id=""`），默认模块归属 system（`modules[0].tenant_id="system"`）。两种申请接口签发的均为用户票据。以下事项尚未完成，建议先确认第 9.1 节，再按第 7 节实施。

### 9.1 开发前需要确认或联调

- [ ] **平台与产品确认共享范围。** 用 S 的正式版、草稿和 test 副本 T 走一遍第 1 节。确认普通用户只能看到获授权的本租户流程及 system 正式流程，手动任务归发起人租户，定时任务归模板租户。明确共享流程仅可查看、复制、引用和发起普通任务。
- [ ] **网关与 BKFlow 核对 iamv4 身份字段。** 用同一全租户应用分别选择 system、test 发起请求，核对已认证的应用模式、应用租户字段是否存在及取值、请求租户和已认证用户租户。补一组 system 单租户应用对照，确认缺失字段不会被当成显式空串。留存脱敏对照表。
- [ ] **确认两种创建入口的身份来源。** 验证 Web 能否获取所选应用的可信租户模式，并检查现有 `create_space` 能否提供已验证的 system 用户。网关不能提供时，按第 2.2 节验证独立强制用户认证资源，保留 single 应用态协议。
- [ ] **平台与用户管理确认代办依据。** 确认平台能为 `apply_token` 传递当前用户身份，并明确通过什么可信接口核对 `apply_token_by_app` 的目标用户以及普通 API 的 `creator`、`operator`。验证同租户、跨租户、用户停用和查询失败四种结果。缺少依据时关闭对应代办能力。
- [ ] **Interface 与 Engine 确认职责。** 逐个核对 iframe、直接 API、节点操作、定时、子任务和回调的身份来源。只有在人工入口都完成授权及同租户校验后，Engine 才可免去重复查询用户目录。确认内部空间、租户、操作来源和操作人的传递方式及错误返回。联调开放插件取消接口能否使用任务租户下的应用身份，记录需用户身份时的授权来源。

### 9.2 开发与发布

- [ ] **空间与流程。** 分开实现管理列表、平台准入和资源过滤，完成 Web / API 创建、模板归属、正式快照共享及复制。通过 C01–C05、F01–F02。
- [ ] **用户票据。** 补齐租户字段和复用索引，覆盖本人申请、代申请、组合授权、消费、缓存、续期与撤销。平台和 iframe 联调第 4.5 节两个示例，通过 P01、P03–P06。
- [ ] **任务与 Engine。** 写入可信任务租户，覆盖人工、代办及自动触发路径。完成内部调用、查询、批量操作和异步上下文改造，通过 T01–T07。
- [ ] **共享依赖与迁移。** 联调插件、凭证、变量、通知和统计，预演历史数据回填、灰度与回退，核对 single 及关闭多租户时的兼容性。通过 P02、R01–R02。
- [ ] **文档与验收。** 同步网关资源定义、中文接口文档、文档压缩包、权限规则和平台接入泳道图。按第 8 节逐项附上测试结果和脱敏联调记录，验收通过后再开放全租户空间创建。

<a id="verification"></a>

## 10. 开发与自动化验证

按本节完成开发自测，再执行第 11 节的部署验证。第 8 节给出预期结果，第 10、11 节说明如何复现。示例是目标行为的测试草案，**本次仅修订方案，尚未实现 global 或执行这些用例**。

### 10.1 接手工作与测试数据

1. 先记录当前分支、提交 SHA、改动文件和部署拓扑。核对第 6.1 节列出的模型及最新迁移，代码前移时按类名和方法名定位。第 9.1 节没有实测结论的入口保持关闭，独立的数据模型、隔离测试和兼容改造可先做。
2. 按“空间创建 → 模板与快照 → 票据与人工操作 → Engine 与调度 → 插件、事件、统计 → 页面和网关”拆分变更。每一步先加入能暴露当前行为差异的测试，记录失败原因，再实现并回归。发布顺序仍按第 7 节，先让下游兼容内部协议。
3. 使用隔离的 MySQL、Redis、消息队列及模拟插件、回调接收器。Interface 和 Engine 分开启动测试进程。测试库使用唯一前缀，不加载个人开发配置或生产连接。先以相同环境运行未改代码，保存基线失败与跳过项。
4. 建立下表夹具。pytest fixture 负责建数据并返回真实主键，测试互不依赖。常规正例与拒绝例只改变一个条件，先确认有权用户可以访问同一真实对象，再判断拒绝原因。

| 夹具 | 创建内容 | 设计目的 |
| --- | --- | --- |
| 应用与空间 | 全租户应用 A 绑定 G，B 绑定 H，G、H 均为 global/system。另建 system、test 各自的 single 空间及对应单租户应用 | 分别验证应用绑定、同租户不同空间、同空间不同租户和原协议 |
| 身份 | system 空间管理员、未入名单的超管、test 的 alice 与 bob、other 的 carol。单元测试另造两个租户的同名账号 | 分开验证登录身份、管理员资格、票据主体及实际执行人 |
| 流程 | G 下 system 的 S 有正式版 v1 和内容不同的草稿，另有仅草稿的 D。T 归 test，U 归 other，H 再建一个 test 流程 | 设置可断言的版本标记。T 与 U 使用相同的 `scope_type` 和 `scope_value`，让仅靠 scope 匹配的错误可见 |
| 任务 | 从 S 创建 test、other 两条手动任务及 system 定时任务，再从 T 建 test 定时任务。另备未启动任务给每条启动路径 | 比较同模板不同租户、同租户不同模板，避免重复启动导致失败原因混淆 |
| 依赖 | 两个租户各自的私有插件、system 共享插件、只给 system 使用的测试凭证、分别记录事件的测试接收器 | 检查缓存切换、插件调用身份、订阅与汇总。只使用无外部副作用的测试流程 |

### 10.2 测试文件与断言

建议沿用现有测试目录。表内路径均相对仓库根目录。新增测试类命名为 `TestXxx`，测试函数命名为 `test_xxx`，用简短中文 docstring 说明验证目标。每项关联第 8 节的用例编号。

| 编号 | 优先扩展的文件或目录 | 必须断言的结果 |
| --- | --- | --- |
| C01–C03 | [网关创建](../../../tests/interface/apigw/test_create_space.py)、[Web 空间](../../../tests/interface/space/test_space_views.py) | 参数化第 2.2、6.1.1 节。重新查询 Space 和 SpaceConfig，校验模式、归属、绑定应用、创建人与首位管理员。模拟配置写入失败，断言事务回滚。PATCH 同值、异值和省略分别测试 |
| C05 | [空间配额测试](../../../tests/interface/space/test_space_models.py#L41)、Web 与 API 创建测试 | 显式固定上限 N=2，分别准备 1、2、3 条记录。把仅检查 bool 类型的断言改为精确真值。覆盖跨租户同应用、软删除口径、不同应用互不影响。用事务测试和独立数据库连接并发争最后一名 |
| C04、F01–F02 | [租户边界](../../../tests/interface/test_tenant_boundaries.py)、[关联资源](../../../tests/interface/test_tenant_reference_boundaries.py) | 校验列表 ID 集合、count、第二页、详情、实际快照版本、复制后归属。断言草稿、其他租户内容及旧订阅未进入结果 |
| T01–T02、T06 | [建任务](../../../tests/interface/apigw/test_create_task.py)、[Engine 边界](../../../tests/engine/task/test_tenant_boundaries.py) | 捕获客户端传入的空间、租户、操作人和请求体。Engine 实库验证同空间跨租户、跨空间同租户、批量读写、管理标记和缺少内部头。拒绝后主记录及相关记录不变 |
| T03–T05 | [周期任务](../../../tests/engine/task/test_periodic_task.py)、[定时执行](../../../tests/engine/task/test_celery_tasks.py)、[子任务](../../../tests/engine/task/test_tenant_subprocess.py) | 分别覆盖创建、更新、触发、回调与重试。断言成功时 creator、executor、tenant_id、父子关系，失败时任务增量为零且有失败记录 |
| T07 | [过期锁](../../../tests/interface/template/debug/test_stale_lock.py)、[节点重试](../../../tests/engine/task/test_celery_tasks.py)、[回调入口](../../../tests/interface/apigw/test_operate_task_node.py)、[回调及取消](../../../tests/engine/task/test_node_operations.py) | 验证旧锁竞争、其他租户的任务关联、过期重试消息、回调过期与重复。检查发给插件的真实租户和身份。人工操作不能因为 operator 的值是 system 而跳过校验 |
| P01、P03–P05 | [两种签发](../../../tests/interface/apigw/test_apply_token.py)、[组合票据](../../../tests/interface/apigw/test_composite_token.py)、[生命周期与并发](../../../tests/interface/permission/) | 同名用户跨租户不能复用或续期，其他用户无法消费。逐项检查授权，混合非法明细整票拒绝。撤销一方不影响另一方，过期、停用、撤销后重新发请求验证 |
| P06 | [票据迁移](../../../tests/interface/permission/test_unified_migrations.py)、[生命周期](../../../tests/interface/permission/test_lifecycle.py)、[并发](../../../tests/interface/permission/test_mysql_lifecycle.py) | 分开断言 SQL NULL、空串、错租户和合法值。窗口内消费、复用、续期、汇总及撤销走同一范围。回填前后比较票据主键、明细、摘要和有效期，另测并发撤销不会被回填恢复 |
| P02、R01 | [插件目录](../../../tests/interface/bk_plugin/test_tenant_catalog.py)、[Webhook](../../../tests/interface/utils/test_webhook.py)、[统计](../../../tests/interface/statistics/)、[凭证](../../../tests/interface/credential/) | 先 test 再 other 再 test 命中同一资源缓存，逐次断言目录和执行身份。检查凭证候选、运行注入、准确的投递次数、标签计数及统计分组 |
| R02 | [Interface 兼容](../../../tests/interface/test_tenant_compatibility.py)、[Engine 兼容](../../../tests/engine/task/test_tenant_compatibility.py)、[迁移测试](../../../tests/interface/permission/test_unified_migrations.py) | 旧库升级、重复回填、空模式、历史有效票据、关闭多租户与关闭新建分别测试。保留旧请求体和响应字段断言 |

**迁移测试的版本边界。** [现有票据迁移测试](../../../tests/interface/permission/test_unified_migrations.py#L32)将 `LATEST` 固定在 `0007_auto_20260909_1521`，并在测试结束时用它恢复结构。保留原有历史版本之间的断言，另设从 `0007` 到新叶子节点的测试。用 `MigrationExecutor` 的历史模型准备数据，确保清理夹具最终恢复实际最新结构。旧版测试若调用当前 ORM，先将测试库迁到该 ORM 对应的版本，避免后续测试因缺列失败。

**隔离外部依赖。** 使用 pytest 的 `db` 或 `django_db`，在需要真实提交、迁移和并发时用 `transaction=True`。DRF 用户态复用现有 `APIRequestFactory` 和 `force_authenticate`，网关态同时构造已验证应用、用户、请求头和 URL 参数。只替换远程用户目录、PaaS、插件及跨模块网络边界，不替换本次被测的租户过滤、权限校验或票据服务。启用多租户的网关测试显式关闭本地鉴权豁免。真实网关是否执行用户认证留给第 11 节验证。

### 10.3 可改写成项目测试的示例

**示例一 · C01。** 放入 `tests/interface/apigw/test_create_space.py`。本例只检查共用序列化器的字段组合。业务身份及发布开关在创建服务测试中另外覆盖。改造前 global 正例应失败，若所有 global 测试都只断言失败，会漏掉入口始终关闭的问题。

```python
import pytest
from django.test import override_settings

from bkflow.apigw.serializers.space import CreateSpaceSerializer


@pytest.mark.django_db
@override_settings(ENABLE_MULTI_TENANT_MODE=True)
@pytest.mark.parametrize(
    "mode, tenant, expected_mode",
    [
        ("global", "system", "global"),
        ("global", "", None),
        ("global", "test", None),
        ("global", "default", None),
        ("single", "system", "single"),
        (None, "system", "single"),
    ],
)
def test_space_mode_and_owner(mode, tenant, expected_mode):
    """区分全租户空间与 system 所有的单租户空间。"""
    data = {
        "name": "global-space-test",
        "app_code": "flow-platform",
        "platform_url": "https://flow.example.com",
        "tenant_id": tenant,
    }
    if mode is not None:
        data["tenant_mode"] = mode
    serializer = CreateSpaceSerializer(data=data)
    if expected_mode is None:
        assert not serializer.is_valid()
        assert "tenant_id" in serializer.errors
        return
    assert serializer.is_valid(), serializer.errors
    assert serializer.validated_data["tenant_mode"] == expected_mode
    assert serializer.validated_data["tenant_id"] == tenant
```

**示例二 · T02、T03。** 放入 `tests/engine/task/test_tenant_boundaries.py`，复用文件内的导入。这里仅验证新内部租户头驱动的 queryset。另用 `as_view` 走完整权限链，覆盖凭证、头缺失、错误写入以及拒绝后的数据不变。

```python
@pytest.mark.django_db
@override_settings(ENABLE_MULTI_TENANT_MODE=True)
def test_periodic_queryset_filters_space_and_tenant():
    """处于同一空间的周期任务也按租户分开。"""
    for trigger_id, (space_id, tenant) in enumerate([(1, "test"), (1, "other"), (2, "test")], 1):
        PeriodicTask.objects.create(
            name=str(trigger_id),
            trigger_id=trigger_id,
            template_id=trigger_id,
            config={"space_id": space_id, "tenant_id": tenant},
            extra_info={},
        )
    view = PeriodicTaskViewSet()
    view.action = "list"
    view.request = SimpleNamespace(
        headers={settings.APP_INTERNAL_SPACE_ID_HEADER_KEY: "1", "Bkflow-Internal-Tenant-Id": "test"},
        app_internal_token=settings.APP_INTERNAL_TOKEN,
    )
    assert list(view.get_queryset().values_list("trigger_id", flat=True)) == [1]
```

**再写一组用户票据的端到端用例。** 在同一 G 为 alice 申请 T 的 EDIT，断言返回用户为 alice，主表只有一个租户且明细指向 T。分别以 alice、bob、carol 的登录态访问 T，只有 alice 能凭该票编辑。再为 bob 代申请任务 301 的 OPERATE，验证他能启动、alice 的 EDIT 不能启动，向 carol 代申请时主表和明细均不增加。单测要用独立请求验证续期与撤销，避免请求缓存影响结果。

### 10.4 本地和 CI 如何执行

以下命令从仓库根目录执行，使用 Git Bash 或 Linux Bash 及项目虚拟环境。以当前分支 [requirements.txt](../../../requirements.txt) 和 [测试依赖](../../../tests/requirements_test.txt) 为准。先确认测试连接仅指向隔离服务，账号具备创建测试库的权限。[pytest.ini](../../../pytest.ini) 默认使用 `--create-db`。两个模块使用各自的环境文件，按顺序运行，避免覆盖彼此的覆盖率文件。

**第一轮，运行受影响的用例。** 下列命令引用现有路径。若另建测试文件，将路径加到对应模块。保留每次测试的退出码、失败堆栈和跳过原因。

```bash
(
  set -e
  export $(cat tests/interface.env | xargs)
  python -m pytest -q -ra \
    tests/interface/apigw/test_create_space.py tests/interface/space/test_space_views.py \
    tests/interface/test_tenant_boundaries.py tests/interface/test_tenant_reference_boundaries.py \
    tests/interface/apigw/test_create_task.py tests/interface/apigw/test_apply_token.py \
    tests/interface/apigw/test_composite_token.py tests/interface/permission/test_lifecycle.py \
    tests/interface/bk_plugin/test_tenant_catalog.py tests/interface/credential \
    tests/interface/utils/test_webhook.py tests/interface/statistics tests/interface/test_tenant_compatibility.py
)
```

```bash
(
  set -e
  export $(cat tests/engine.env | xargs)
  python -m pytest -q -ra \
    tests/engine/task/test_tenant_boundaries.py tests/engine/task/test_tenant_compatibility.py \
    tests/engine/task/test_tenant_subprocess.py tests/engine/task/test_celery_tasks.py \
    tests/engine/task/test_periodic_task.py tests/engine/task/test_periodic_task_upgrade.py
)
```

**第二轮，全量回归。** 增补 C05、T07、P06 后，按第 10.2 节的路径单独运行涉及的测试文件，再执行全量脚本。使用 [Interface 脚本](../../../scripts/run_interface_unit_test.sh) 和 [Engine 脚本](../../../scripts/run_engine_unit_test.sh)。Interface 脚本先单独执行 MySQL 票据并发和迁移测试。若相关测试被跳过，补齐 MySQL 环境后重跑。前端在已按锁文件安装依赖的环境运行已有兼容性检查与构建，新增 global 场景需另补自动化断言。

```bash
bash scripts/run_interface_unit_test.sh && bash scripts/run_engine_unit_test.sh
(cd frontend && npm run test:tenant && npm run test:release-compatibility && npm run build)
git diff --check
```

若本次实现修改了网关接口，检查资源定义和对应的中文文档，在有 `zip` 的环境执行 `bash scripts/apigw_docs.sh`，再执行 `unzip -t bkflow/apigw/docs/apigw-docs.zip`。确认包内目标文档与源文档一致，三类文件一并交付。

### 10.5 迁移生成与升级演练

1. **生成迁移。** 在开发库修改模型后，Interface 环境运行 `python manage.py makemigrations template permission statistics`，Engine 环境按实际模型变更运行 `python manage.py makemigrations task`。两模块共用的 statistics 迁移只生成一份。未变更的应用无需产生空迁移。禁止手写或修改自动生成的 schema 操作。回填若用数据迁移，单独执行 `makemigrations <app> --empty` 生成后编写 `RunPython`。
2. **检查迁移。** 在 Interface、每种 Engine 配置分别执行下面的检查。核对[统计路由](../../../bkflow/statistics/db_router.py#L49)，有独立统计库时额外执行 `python manage.py migrate --database=statistics --plan`，同一个物理库安排一个迁移执行者。无独立统计库时验证 default 上的统计表。
3. **两种起点。** 空库从零安装一遍。另一套隔离库用线上前一版本迁到原有状态，准备旧 single 空间、空模式、已有模板和任务、单项与组合票据、周期配置及历史汇总。另造一批未知归属或冲突数据，核对报告和隔离行为。参考[升级演练](../../../tests/upgrade/README.md)的进程切换方式，按本次基线调整版本和夹具。原探针不覆盖真实网关和浏览器。
4. **执行演练。** 备份演练库，保存基线计数和旧票据到期时间。在演练环境按第 6.1.4 节分阶段运行 `python manage.py migrate --noinput`，独立统计库另加 `--database=statistics`。记录每次实际应用的迁移名。回填命令由实现阶段提供，交付时写明实际名称、预演和执行参数、批大小、恢复游标与结果样例。禁止将尚未实现的回填步骤标为通过。
5. **验证切换。** 验证旧数据仍可读，已有授权和有效期未改变，重复回填无新增写入，旧周期配置仍能触发。混合版本期间保持 global 创建关闭。升级 worker、beat、各 Engine 与 Interface 后，再验证内部租户头必传和缺失拒绝。分别演练创建首个 global 前后的回退，按第 11.5 节判定。

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py showmigrations --plan
python manage.py migrate --plan
```

迁移完成后再执行 `python manage.py migrate --check`，独立统计库也要针对相应别名检查。以实际表、字段、索引和复跑结果为依据。仅有迁移记录无法证明路由正确或历史数据已处理。

<a id="deployment-checks"></a>

## 11. 部署后验证、放行与回退

### 11.1 环境准备与执行顺序

**预发布环境执行全部 22 项。** 在隔离环境准备第 10.1 节的数据和可控的插件、消息及回调接收器。每次用唯一批次名创建空间、流程和任务，保留真实 ID 对照表。涉及批删、错误数据、用户停用、回填和进程切换的验证只在隔离环境做。生产灰度使用指定测试空间和获授权的测试账号，仅做可控的业务验证，不改真实租户数据。

1. 记录发布 SHA、网关环境及资源版本、各 Engine 的模块代码与数据库、Interface、worker、beat 和前端版本。确认迁移完成、队列可消费、周期调度正常、网关已发布、应用 A 有对应的 API 调用权限。核对多租户已开启，新建 global 的开关仍关闭。新建开关与旧票据迁移兼容控制相互独立，均由实施者补入实际配置名、默认状态、生效方式和切换记录。

   **实施配置记录（2026-12-18）**　允许新建全租户空间：环境变量 `BKAPP_ENABLE_GLOBAL_TENANT_SPACE_CREATE`（settings `ENABLE_GLOBAL_TENANT_SPACE_CREATE`），默认 `false`；旧 single 票据迁移兼容窗口：环境变量 `BKAPP_ENABLE_LEGACY_SINGLE_TOKEN_COMPAT`（settings `ENABLE_LEGACY_SINGLE_TOKEN_COMPAT`），默认 `false`；内部租户头：`APP_INTERNAL_TENANT_ID_HEADER_KEY="Bkflow-Internal-Tenant-Id"`。两个开关相互独立，均通过服务端环境变量配置，修改后随进程启动生效；截至本记录均保持关闭，未执行切换。
2. 在启用创建前跑一遍旧 single 的创建、列表、编辑、建任务和执行，检查新旧接口返回兼容。关闭多租户的兼容测试使用独立部署。禁止在已存在 global 数据的环境关闭多租户来做验证。
3. 用第 9.1 节的应用完成 iamv4 联调，确认 Web 能查到应用模式、API 能识别 system 创建人、用户目录能核实指定用户。分别验证 `apply_token` 与 `apply_token_by_app` 的网关认证开关。若某条路径无法确认，记录阻塞及影响范围，不用本地豁免替代验证。
4. 按发布计划仅向试点范围开放新建。为 system 管理员、alice、bob 和 carol 准备相互隔离的浏览器会话。检查真实平台列表、iframe、BKFlow Web 和网关接口四个入口。全过程只记录脱敏后的环境、角色、资源 ID、响应摘要及 trace ID。

### 11.2 真实网关、平台与 iframe 联调

使用目标环境已批准的网关调用工具及正常登录流程。路径相对网关环境的基础地址。`{G}`、`{S}`、`{T}`、`{301}` 等均用本轮实际返回的 ID 替换，JSON 中的模板 ID 使用整数，票据的资源 ID 使用字符串。每次由 A 选择表中租户，已认证用户须与请求租户一致。下表只列业务参数，不包含认证材料。

| 步骤与编号 | 操作 | 预期及需要留存的证据 |
| --- | --- | --- |
| 1 · C01 | system 管理员用 Web 创建一个 global 空间，再由 A 以 system 调第 2.2 节 `POST /create_space` 创建另一个 G。两次使用不同名称 | API 从 `data.space.id` 取 G，核对返回与持久化均为 `global/system`、绑定 A、首位管理员是创建人，创建来源分别为 WEB、API |
| 2 · C01、C03 | 对照创建 `single/system`。再分别测试 global 空归属、global/test、system 单租户应用请求 global、无已验证用户、应用 B 访问 G、移除最后管理员 | 合法 single 成功，其余不产生目标变更。格式错误按字段协议，身份和越权按第 6.2 节。拒绝时检查无残留空间和初始化配置 |
| 2a · C05 | 在独立预发布环境为测试应用准备 N−1 个空间，让 Web 和 API 同时申请最后一个名额。再尝试一次新增 | 总数为 N，只有一个创建成功。失败请求没有残留配置，提示显示实际配额，旧空间仍能访问 |
| 3 · F01 | system 管理员在 Web 创建 S，编排一个无副作用、结果可识别的流程，发布 v1，再保存不同内容的草稿。另建仅草稿 D | 管理员能区分正式版和草稿。记录正式版本、草稿标记与 S、D 的 ID。正式版不依赖私有凭证 |
| 4 · C04、F01 | alice 和 carol 从平台进入 G。分别调用 `GET /space/{G}/get_template_list/?limit=1&offset=0` 并递增 offset，再调 `GET /space/{G}/template/{S}/get_template_detail/` | 二人都能进入，均只能读取 S 正式版，D 不可见。模板列表检查顶层 `count` 和 `data`，翻完全部页后核对 ID 集合。无空间管理权限 |
| 5 · F02、P04 | alice 以 test 调 `POST /space/{G}/create_template/`，正文含新 `name`、`source_template_id` 为 S 的 ID、`creator="alice"`。从 `data.id` 取 T。对 S、T 分别申请 EDIT | T 归 test，使用 S 正式版，未复制旧授权与触发器。S 的 EDIT 被拒绝，T 的 EDIT 成功。对 H 的引用被拒绝 |
| 5a · C02 | 在 G 另建一个明确设置 `bind_app_code=A` 的流程和一个未绑定模板应用的流程。分别用 A、B 调用第 2.3 节列出的四个业务接口。对任务接口先用普通 API 准备各自的测试任务 | A 通过用户及资源校验后能操作匹配的流程和任务。B 不能访问 G。未绑定的模板不能走这四个接口。另行核对 `apply_token_by_app` 仍按空间绑定检查 |
| 6 · P03–P05 | 平台先确认 alice 编辑权限，按第 4.5.2 节调用 `apply_token`。打开 iframe 编辑 T、保存并发布。用独立会话验证 bob 无法使用 alice 的授权。由 carol 创建并发布 U 后重跑步骤 4 | 当前用户返回 `data.user=alice`。刷新后 T 的修改已保存，S 未变。test 可见 T，other 可见 U，双方不能读取对方的私有流程。只有应用身份时本人申请失败 |
| 7 · T01、T05 | alice 和 carol 分别以 test、other 调 `POST /space/{G}/create_task/`，使用同一 S，正文提供 `template_id`、对应 `creator` 及所需参数 | 从两次 `data.id` 取得 301、302。两条任务关联同一 S，租户分别为 test、other，仍未启动。记录实际使用的正式版本 |
| 8 · P01、T05 | 按第 4.5.3 节先尝试向 carol 代申请 301 的 OPERATE，再为 bob 合法代申请。bob 登录后从平台打开 iframe 启动 301。另用独立任务验证本人申请路径 | 前一次拒绝且无票据新增。bob 的票据仅 bob 可用，301 的创建人为 alice、执行人为 bob、运行租户为 test。仅持有 VIEW 或模板 EDIT 不能启动 |
| 9 · T06 | 每种调用新建一条未启动任务。调 `POST /space/{G}/task/{id}/operate_task/start/`，正文为 `{"operator":"bob"}`。按相同方式验证其他租户和无法核实的操作人。另用已绑定 A 的模板测试 `POST /task/{id}/operate_task_by_app/{operation}/`（operation 选 start）和人工节点操作 | 合法请求只启动一次。无权请求在 Interface 被拒绝，任务仍未启动，未产生执行消息或插件调用。用请求追踪确认所走入口 |
| 10 · T03、T04 | 在 S 和 T 上各创建一次可控的定时计划，等待真实调度，确认首次触发后立即停用。运行含子流程的用例，分别覆盖无模板、调试和 Mock | S 产生 system 任务 303，T 产生 test 任务。子任务与父任务同空间、同租户。检查实际 worker 记录及插件接收方的租户。异常周期配置只在隔离环境验证 |
| 10a · T07 | 在隔离环境分别触发 test 的过期调试锁回收、一次可控的自动重试、一次有效回调及其重复投递。用测试接收器检查取消请求 | 仅目标旧调试任务撤销，节点只重试一次，回调仅推进一次。所有业务上下文仍为 test，实际执行人未被 system 覆盖，取消请求不使用 system 审计标记作为用户名 |
| 11 · T01、T02 | 以三方身份调 `GET /space/{G}/get_task_list/?template_id={S}`，再调 `GET /space/{G}/task/{301}/get_task_detail/`。test 调 `POST /space/{G}/get_tasks_states/` 混合传 301、302 的 `task_ids` | 同一 S 若在步骤 8、9 中又创建了测试任务，计数也要包含本租户的这些任务。对照本轮 S 的实际创建清单，检查 `data.count`、`data.results`、翻页、详情、节点日志与输出。system 看不到 301、302。混合批次整批拒绝。仅在隔离数据集补做批删 |
| 12 · P01、P05 | 为 test、other 分别准备同名 scope 的票据，用 `POST /space/{G}/revoke_token/` 精确撤销本轮一张测试票据，再从新请求消费两张票据 | 被撤销票据立即失败，另一租户的票据仍可用。检查票据自动续期、过期和撤销后不会被复用。不要在验收材料中保存票据原文 |
| 13 · P02、R01 | 切换租户查看插件，运行共享插件流程，检查凭证、变量、标签、事件、通知与统计。在隔离环境跑完一次相关汇总作业 | 插件收到实际任务租户，私有数据不跨租户。逐一检查应该收到和不应收到事件的接收器，汇总与明细对得上，同名 scope 不串数 |
| 14 · R02 | 关闭新建 global 的开关，重复读取已有 G、操作测试任务并尝试再建 global，回归旧 single 与 SDK | 新建被拒绝，已有空间的授权和隔离持续生效。single 及 SDK 原有行为不变，按灰度计划决定是否重新开放 |
| 迁移专项 · P06 | 在第 10.5 节演练中提前保留两张有效 single 旧票。加列后、回填前验证两张都可读且租户列仍为 NULL。撤销其中一张后回填，关兼容后重试 | 未撤销的原票据继续有效，另一张仍不可用。global 空值及错误租户对照组始终拒绝。记录窗口开关状态、有效未归属票据数和复跑结果 |

### 11.3 如何核对持久化结果

具备只读权限时，分别在 Interface 和目标 Engine 环境运行 `python manage.py shell`。以下示例只查询本轮测试 ID。每次新增任务后更新 ID 清单，字段值不要包含空项。通过环境变量设置 `VERIFY_SPACE_ID`、`VERIFY_SYSTEM_TEMPLATE_ID`、`VERIFY_TEST_TEMPLATE_ID` 和逗号分隔的 `VERIFY_TASK_IDS`，不要照抄示例数字。无数据库权限时，使用同等范围的脱敏审计记录与接口结果交叉验证，无法验证的字段标为未验证。

**Interface 查询。** 在步骤 8 之后、撤销测试之前执行。检查 G 的模式和归属、S 与 T 的归属，以及给 bob 的任务票据。检查管理员名单和票据时仅输出必要的关联字段。

```python
import os

from bkflow.permission.models import TokenGrant
from bkflow.space.models import Space, SpaceConfig
from bkflow.template.models import Template

g = int(os.environ["VERIFY_SPACE_ID"])
s = int(os.environ["VERIFY_SYSTEM_TEMPLATE_ID"])
t = int(os.environ["VERIFY_TEST_TEMPLATE_ID"])
task_ids = os.environ["VERIFY_TASK_IDS"].split(",")
print(Space.objects.values("id", "tenant_mode", "tenant_id", "app_code", "create_type", "creator").get(pk=g))
print(SpaceConfig.objects.values("json_value").get(space_id=g, name="superusers"))
print(list(Template.objects.filter(space_id=g, pk__in=[s, t]).values("id", "tenant_id", "snapshot_id")))
grants = TokenGrant.objects.filter(token__space_id=g, resource_type="TASK", resource_id__in=task_ids)
print(list(grants.values("token__tenant_id", "token__user", "resource_id", "permission_type", "token__expired_time")))
```

**Engine 查询。** 在步骤 10 后按实际路由逐引擎执行。检查 301、302、303 和 T 的定时任务。对照第 6.1.2 节，不输出任务参数、回调地址或凭证。

```python
import os

from bkflow.task.models import PeriodicTask, TaskInstance

g = int(os.environ["VERIFY_SPACE_ID"])
s = int(os.environ["VERIFY_SYSTEM_TEMPLATE_ID"])
t = int(os.environ["VERIFY_TEST_TEMPLATE_ID"])
ids = [int(value) for value in os.environ["VERIFY_TASK_IDS"].split(",")]
tasks = TaskInstance.objects.filter(space_id=g, pk__in=ids)
print(list(tasks.values("id", "template_id", "tenant_id", "creator", "executor", "is_started", "is_finished")))
periodic = PeriodicTask.objects.filter(config__space_id=g, template_id__in=[s, t])
print(list(periodic.values("template_id", "config__tenant_id", "creator", "total_run_count")))
```

逐项核对实际返回的 ID，不能只看记录数量。检查周期配置时先停用并保留记录，待核对后再清理。若控制台或审计中的账号需要共享，先替换为本方案的角色别名。

### 11.4 验收记录与放行标准

每个编号保留一行结果。自动化测试、真实网关联调、浏览器验证和数据核对分别记录。未运行、被跳过、缺少权限或缺少外部环境均不能标记通过。

| 用例 | 环境与版本 | 身份与输入 | 预期 | 实际及证据 | 结论 |
| --- | --- | --- | --- | --- | --- |
| T05（填写示例） | 环境、SHA、时间、Engine 模块 | A、test、alice 建任务、bob 启动 | 归 test，创建人与执行人分别为 alice 和 bob | 填真实 ID、脱敏 trace ID、字段核对及插件接收结果 | 未执行 |

- **预发布通过条件。** 第 8 节 22 项均有证据。认证与资源隔离拒绝例、迁移复跑、旧 single 和关闭多租户兼容、回退演练通过。所有应拒绝的写操作均无额外任务、授权、调度或业务事件。外部依赖未确认的能力保持关闭，记录阻塞和影响范围。
- **生产灰度。** 先检查版本、迁移、日志和旧 single 基线，再用指定测试空间完成进入空间、模板查看与编排、用户票据、建任务、启动、详情、隔离及撤销。核对至少一次完整调度和回调周期，检查按租户分组的错误、拒绝、队列积压、周期跳过、插件失败及事件投递情况。与发布前基线和现有告警阈值比较，异常未解释前停止扩大范围。
- **交付给下一位执行者。** 提供实际改动文件、迁移文件和应用顺序、配置键及默认值、运行命令和退出码、22 项结果、失败复现步骤、未验证项及回退版本。禁止把样例数据或计划执行的命令记成实测证据。

### 11.5 失败处理、回退与清理

1. 一旦出现跨租户读写、错误执行身份、越权投递或未授权的凭证使用，立即停止扩大灰度。关闭新建，暂停受影响空间的读写、调度或事件投递，保留必要的脱敏证据。仅关闭新建不能阻止既有空间继续操作。
2. **尚无 global 数据时**，确认旧应用能兼容已扩展的表结构和在途消息，再按演练结果回退应用。**已有 global 数据时**，保留可识别 global 的版本及归属字段，优先前向修复。禁止直接退回只按空间租户鉴权的版本、关闭多租户或执行未经演练的逆向迁移。
3. 修复后先复跑失败场景，再复跑同租户正例、跨租户拒绝、旧 single、票据和定时用例。核对任务及事件是否已执行，避免重复启动、重复投递。恢复前确认所有受影响的 Engine 和 worker 均已更新。
4. 停用本轮周期计划和测试订阅，撤销本轮票据，结束测试任务。按批次清单经正常管理入口清理本轮创建的测试资源，保留验收记录。不得按整个共享空间批量删除。最后确认没有残留调度、队列重试或持续回调。
