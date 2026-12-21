# BKFlow 全租户空间改造方案

需求 13 · 首期设计 · 2026-12-17 · 代码基线 `feature/full-tenant-space-refactor` / `b095c07a`

**目标**　平台用一个全租户应用接入一个共享空间。system 维护公共流程，业务租户可以复用公共流程、编排自己的流程、运行和管理自己的任务。任何租户，包括 system，都不能因拥有空间或模板而查看其他租户的任务。

**状态**　本文定义开发目标，取代 8、9 号泳道图中与本文不一致的描述。当前 Web 和 API 都只能创建 `single` 空间。仅改造新建的 `global` 空间，保留现有单租户空间、关闭多租户时的协议及权限行为。

## 1. 用一个例子看清归属

全租户应用 A（`flow-platform`）绑定空间 G（ID 100）。system 管理员发布流程 S（ID 200），业务租户 test 和 other 都接入该平台。表中每行都假定操作者已获得相应业务权限。

| 操作 | 流程租户 | 新任务租户 | 谁能看这次任务 | 插件执行上下文 |
| --- | --- | --- | --- | --- |
| test 用户从 S 手动发起任务 301 | system | test | test 内获授权的用户或平台 | test |
| other 用户从 S 手动发起任务 302 | system | other | other 内获授权的用户或平台 | other |
| S 自带的定时器触发任务 303 | system | system | system 内获授权的用户或平台 | system |
| test 复制 S 为 T，在 T 上设置定时器 | test | test | test 内获授权的用户或平台 | test |
| 任务 301 调用 system 发布的子流程 | system | test | 沿用父任务租户并检查子任务授权 | test |

**验收重点**　test 能从同一份 S 创建任务，却不能修改 S、查看 302 或 303。system 管理员能发布 S、管理 G 的配置和凭证，却看不到 301 或 302。若 test 需要自己的定时计划，应在 T 上配置。

### 首期选择

- 一个空间绑定一个全租户应用。由该平台负责租户开通和用户业务授权，BKFlow 独立核对应用、请求租户、资源归属和动作。暂不提供各业务租户自行绑定应用的能力。
- system 用户创建空间，system 空间管理员负责 Web 管理。业务租户通过平台 API 和 iframe 使用，列表由平台展示。沿用现有授权机制，不恢复应用开发者名单快照与定时刷新。
- 仅共享 system 已发布的流程定义。其他租户可以查看、引用、复制、创建普通任务。草稿、调试状态、凭证和业务运行数据各自隔离。
- 先部署归属与权限检查，再启用新建。首期不支持把存量 single 空间原地改为 global，也不提供模式切换或应用换绑。

## 2. 入口与身份

### 2.1 四类租户和本次请求

| 字段 | 取值及生命周期 |
| --- | --- |
| `Space.tenant_id` | 空间所有者。global 固定为 system。system 也可持有 single 空间 |
| `Template.tenant_id` | 流程创建时的可信租户。复制生成新归属，普通修改、发布、回滚不改变归属 |
| `TaskInstance.tenant_id` | 本次运行的租户。手动按发起人，定时按模板，子任务按父任务。创建后固定 |
| `Token.tenant_id` | 票据签发时的请求租户。续期不变，消费时与登录租户比对 |
| 请求租户 R | 每次由后端解析。Web / iframe 取可信登录身份，网关取已认证应用本次选择的租户。SDK 同时核对已认证用户和应用的请求租户 |

应用自身的 `app.tenant_id=""` 与空间记录的 `Space.tenant_id="system"` 分属不同对象。应用身份由网关提供，空间模式和租户是请求体中的创建参数。应用头 `X-Bk-Tenant-Id` 只选择本次请求范围，不能证明应用类型、用户身份或资源权限。

### 2.2 空间创建

**单向约束**　`Space.tenant_mode == "global" ⇒ Space.tenant_id == "system"`。先读取模式，再校验组合。`single/system` 合法。仅当多租户开启并且模式为 global 时才走新分支。

| 条件 | Web 创建 global | 网关 `create_space` 创建 global（A1） |
| --- | --- | --- |
| 调用身份 | 登录且归属 system 的有效用户 | 通过应用认证和资源授权的全租户应用，`app.tenant_mode="global"`、`app.tenant_id=""` |
| 请求租户 | 取登录用户的 system 身份 | 必须显式携带 `X-Bk-Tenant-Id: system`，已验证用户也属于 system |
| 建空间资格 | 保留原有非超管须为应用开发者的检查，创建前无需是空间管理员 | 必须有可验证的 system 用户，作为创建人。不支持无用户身份直接代建 global |
| 最终绑定 | 在可信应用信息中核实选中的应用是全租户应用，超管也检查应用类型 | `app_code` 必须与调用应用一致，白名单不能代绑其他应用 |
| 请求体 | `tenant_mode="global"`、`tenant_id="system"` | 同 Web。缺字段或归属不一致时拒绝 |
| 成功结果 | `create_type=WEB` | `create_type=API`。按现有视图从 `data.space.id` 取得空间 ID |

共用 [CreateSpaceSerializer](../../bkflow/apigw/serializers/space.py#L29) 校验结构和字段组合。Web [后续保存](../../bkflow/space/serializers.py#L39)不得将已校验模式重写为 single。两端共用创建服务，在同一个事务内写入空间、创建人、初始管理员和默认配置。已验证的创建人写入 `creator`、`updated_by` 和初始 `superusers`。API 在改写 `app_code` 前检查原始值。global 创建请求含 `config.superusers` 时拒绝，创建后通过管理入口增减成员。默认开启流程版本管理，若未启用版本管理，仅共享当前已生效且校验通过的正式快照，草稿仍不可见。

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
| 全租户应用选 test、缺请求头、未验证用户、应用自身租户异常，任一情况请求 global | 拒绝 |
| 任意入口请求 global / test | 拒绝 |
| system 单租户应用或全租户应用选 system，请求 single / system | 走现有 single 规则 |
| test 单租户应用或全租户应用选 test，请求 single / test | 走现有 single 规则 |
| 省略模式 | 默认 single，不按 tenant_id 推断 global |
| 关闭多租户 | 继续拒绝 global，旧请求省略或传空租户的处理保持不变 |

**网关联调前提**　现有 [create_space 资源](../../bkflow/apigw/management/commands/data/api-resources.yml#L72) 设置 `userVerifiedRequired: false`。保留 single 的应用态调用。在 global 分支核验网关已验证用户及其租户，不能只判断用户名非空。若部署的网关在此资源无法提供已验证用户，先停用该 API 的 global 分支，再配置独立的强制用户认证资源复用相同创建服务。不得放宽用户验证或给所有 single 调用增加登录要求。

### 2.3 建成后的调用

1. 平台后端依据已授权的租户会话选择 R。应用 A 为 test 办理业务时使用 `X-Bk-Tenant-Id: test`，空间仍是 G。BKFlow 每次核实 A 的全租户应用身份及空间绑定。应用 B 即使也是全租户应用，也无权调 G 的空间 API。
2. 普通网关资源核对 `Space.app_code`。四个 `*_by_app` 接口还需满足现有 `Template.bk_app_code` 绑定和用户认证。global 模板若指定 `bind_app_code`，只允许 A。未绑定模板不能使用这四个接口，仍可按空间授权走普通接口。
3. 对建流程、建任务、操作任务等有明确操作者的请求，优先使用已验证用户。请求中的 `creator` 或 `operator` 必须与其一致。仅应用态的业务代办由 A 核实用户业务权限，BKFlow 再通过可信用户目录核实指定用户有效且属于 R。无法验证时拒绝。代办规则不适用于创建 global 空间或管理凭证。
4. iframe 通过登录身份与 `Bkflow-TOKEN` 访问具体资源。SDK 保留自身的网关用户认证、应用授权与用户态资源校验。页面隐藏、来源参数和 iframe 标识都不授予权限。
5. 保留应用、请求租户、真实操作人、代办目标、空间、资源、动作、结果和追踪 ID 的审计信息。避免写入票据原文、凭证内容和认证请求头。

## 3. 权限矩阵与查询规则

### 3.1 谁能做什么

下表给出 global 空间内允许的最大范围。用户仍需满足所走入口的业务权限。system 自身也是一个业务租户。

| 操作 | system 空间管理员 | 平台 A 代表 test | test 用户在 iframe 中 |
| --- | --- | --- | --- |
| 进入 BKFlow 空间管理、维护管理员与配置 | 允许 | 禁止 | 禁止 |
| 管理凭证、查看凭证列表 | 允许，内容脱敏 | 禁止 | 禁止 |
| 查看流程 | system 自有流程 | test 自有流程及 system 正式版 | 授权范围内的同一可见集合 |
| 创建、修改、发布、删除流程 | 仅 system 自有流程 | 仅 test 自有流程 | 可按授权编辑本租户已有流程，新建走平台 |
| 使用 system 正式版创建任务 | 任务归 system | 任务归 test | 普通任务由平台发起 |
| 任务列表、详情、操作 | 仅 system 任务 | 仅 test 任务 | 仅获授权的 test 任务，列表由平台展示 |
| 调试、Mock、配置定时器 | 仅 system 自有流程 | 仅 test 自有流程 | 仅本租户且对应动作已授权 |

**管理员口径**　首期将空间治理限于已核实的 system 管理员。保留既有名单数据，外租户姓名即使出现在名单中，也不会获得全空间管理权、凭证权或免 Token 权限。本租户业务管理由平台授权。global 新增管理员只允许有效 system 用户，保存时锁定配置并确保至少保留一位有效 system 管理员。平台超管未被列为该空间管理员时不自动获得凭证权限。成员选取、[管理命令](../../bkflow/contrib/operation_record/management/commands/grant_space_admin.py#L29)、批量配置与 Web 使用相同规则。single 名单行为保持原样。

### 3.2 在哪一层过滤

网关认证 → 中间件解析身份 → 校验空间和资源租户范围 → 现有管理员或 Token 动作授权 → 业务执行。任何 OR 权限分支都不能跳过租户限制。内部模块走单独认证的接口。

| 查询或动作 | 服务端限制 |
| --- | --- |
| 可管理的空间列表 | 保留 `tenant_space_ids` 的管理用途。global 仅返回当前 system 用户有管理权的空间。业务租户通过已绑定平台取得目标空间 ID |
| 指定空间业务访问 | 单独检查有效空间、模式、入口和授权上下文。global 允许 R 与空间所有者不同。保留 `ensure_space_tenant` 返回 R 的语义 |
| 可读流程 | `space_id=G` 且未删除，归属 R，或归属 system 并有对外可读的正式版。R 为 system 时只取 system 自有集合 |
| 可写流程 | `space_id=G` 且 `Template.tenant_id=R`，再判断动作权限。读共享流程来建任务不属于修改流程 |
| 可访问任务 | `space_id=G` 且 `TaskInstance.tenant_id=R`。所有查询和操作都按任务自身归属处理 |
| 关联资源 | 由关联模板或任务反查实际空间和租户。请求路径、查询参数、正文、票据及实际对象的空间必须一致。缺归属或冲突时拒绝 |

[现有 scope_queryset](../../bkflow/space/tenant.py#L33)以空间 ID 为主。按资源分别提供读取、写入和引用查询，供 DRF、函数视图、网关和直接 ORM 路径复用。禁止给所有管理查询统一追加全部 global 空间。列表由服务端强制设置租户范围，忽略客户端传入的同名归属参数。先限制范围，再做搜索、排序、计数、分页和关联信息补充。返回用户可执行动作时取资源范围与原有授权的交集，避免展示无法执行的编辑、调试和管理操作。

**批量语义**　列表查询只返回授权集合。按明确 ID 批查或批写时，任意目标不属于允许范围则整批拒绝。`is_full=true` 表示本次可写集合。触发器、周期任务、标签关系和 Webhook 清理只使用这批已校验 ID，不能再按整个空间展开。跨模块清理需记录失败并按原 ID 集合幂等重试。

## 4. 流程、任务和授权如何配合

### 4.1 手动执行共享流程

```mermaid
sequenceDiagram
    participant U as test 用户
    participant A as 平台应用 A
    participant I as BKFlow Interface
    participant E as Engine
    participant P as 插件服务
    U->>A: 选择公共流程 S
    A->>I: 查询 G 的流程，选择 test
    I-->>A: test 自有流程与 system 已发布流程
    A->>I: 从 S 创建任务，核验 test 发起人
    I->>I: 固定正式快照，校验引用和可用依赖
    I->>E: 传递空间 G、任务租户 test、创建人
    E-->>I: 新任务 301
    I-->>A: 返回任务 301
    A->>I: 为 test 用户申请任务 301 的 OPERATE
    I-->>A: 返回绑定 G 和 test 的票据
    A-->>U: 打开任务详情页
    U->>I: 登录身份与票据，启动任务 301
    I->>E: 校验目标及操作人，按 G 和 test 启动
    E->>P: 用 test 上下文调用可用插件
    P-->>E: 回写任务 301 的结果
```

**平台联调示例**　以下请求均由 A 发出，携带 `X-Bk-Tenant-Id: test`。假设 `alice` 是已核实的 test 用户，流程 S 不要求额外启动参数。任务 ID 301 代表第二步的实际返回值。

| 顺序 | 对外网关请求 | 请求体或查询结果 |
| --- | --- | --- |
| 1 | `GET /space/100/get_template_list/` | 流程 200 返回 `tenant_id="system"`，在平台显示为只读 |
| 2 | `POST /space/100/create_task/` | `{"template_id":200,"creator":"alice"}`。新任务 301 归 test |
| 3 | `POST /space/100/apply_token_by_app/` | `{"user":"alice","resource_type":"TASK","resource_id":"301","permission_type":"OPERATE"}`。票据归 test |
| 4 | `GET /space/100/get_task_list/?template_id=200` | 在第 1 节三条来自 S 的任务中只返回 301。切换到 other 的已授权会话后只返回 302 |

### 4.2 流程版本与复制

- 创建流程时写入 R，覆盖 Web 默认模板、普通网关、A2Flow、序列化器创建及复制。`tenant_id` 只读。`get_template_list`、详情和 Web 列表在 global 下输出流程租户。列表新增“租户 ID”列和共享只读标识。
- system 模板对外只展示发布时确认的定义。正式快照满足所属模板一致、未删除、非草稿、非自动保存。按指定已发布版本或当前生效正式版本读取，使用同一份快照生成详情、复制内容和任务。只有草稿时不展示，不以“存在任一正式版”替代对实际读取快照的验证。
- 共享详情只返回编排和运行所需字段，不带草稿、私有调试输入、历史执行结果、触发器参数、Webhook 配置或凭证内容。发布前检查模板及其依赖可共享，禁止将私有值固化到公共流程。
- test 复制 S 时新建 T，写入 test 和实际复制人。重新生成模板、快照及节点标识，重新校验绑定应用、标签和引用。不继承原触发器、授权、私有凭证、订阅或调试上下文。递归复制时每个新模板都归 test，未复制的引用仍指向允许访问的正式版。保留既有不支持复制的节点限制。
- 解析嵌套子流程、子画布、转换后的子流程插件及决策表时，按**引用方模板归属**检查。test 可引用同一空间的 test 或 system 正式流程，system 发布的流程仅能引用可共享的 system 依赖。保存、发布、复制、调试及运行时加载都检查，不允许同租户跨空间引用。引用阻止删除时只给出本方可见信息。
- 归属租户独占修改、标签、发布、回滚、自动保存、删除、触发器和调试权限。[DebugContext](../../bkflow/template/models.py#L779)继续按模板唯一。业务租户若要调试 S，先复制到 T。决策表按所属模板及实际动作授权，含 `destroy`、`evaluate` 和内部执行读取。

### 4.3 任务与 Engine 内部协议

| 来源 | 租户取值 | 身份和资源检查 |
| --- | --- | --- |
| Web、普通 API、`create_task_by_app` | 已验证发起人租户 R | 模板属于可读集合，存在允许执行的正式版，记录实际模板版本 |
| `create_task_without_template` | 发起人租户 R | 按 R 检查完整流程树、引用、插件、凭证和作用域，无模板也不得取空间租户 |
| Mock、Debug | 发起人租户 R | 关联模板必须归 R，调试历史与任务结果只在 R 内可见 |
| 子流程、子画布 | 继承父任务空间和任务租户 | 内部模板读取带实际空间与父任务租户，自动执行沿用已核实的父任务执行身份 |
| 定时任务 | 模板创建时固化的租户 | 按下一节核对模板、周期配置和实际执行人 |

**模块调用**　扩展 [TaskComponentClient](../../bkflow/contrib/api/collections/task.py#L29)，由 Interface 在认证模块请求中设置现有 `Bkflow-Internal-Space-Id` 和拟新增的 `Bkflow-Internal-Tenant-Id`。内部头只由服务端构造，不能从外部同名请求头复制。多租户任务及周期任务调用在迁移完成后必须携带两者。single 下传递已核实的空间租户，关闭多租户时不新增必填字段。

[EngineTenantScopeMixin](../../bkflow/utils/tenant.py#L90) 校验模块身份及两项归属。任务按 `space_id + tenant_id`，周期任务按 `config.space_id + config.tenant_id` 查询。创建、更新时检查内部上下文与写入值一致。详情、状态批查、列表、父子任务、操作、标签、批删、节点日志、输出、快照、调试记录和操作记录共用该范围。默认引擎路由 `space_id=0` 不能代表业务空间。仅凭任务 ID 的入口先在可信模块内按 R 定位最小归属信息，再校验实际空间与应用绑定并向目标引擎请求。无法唯一定位则拒绝。

**启动与后续操作**　创建人、执行人和本次操作者分别记录。[启动](../../bkflow/task/operations.py#L411)将可信 operator 写为 executor。重试、暂停、恢复、撤销和节点操作均要求当次操作者属于任务租户并有对应权限，允许同租户其他获授权用户操作。保留租户、空间、任务、执行人等上下文字段，禁止扩展上下文覆盖。异步执行及回调从已持久化的任务恢复归属，不依赖浏览器或请求头。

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

[PeriodicTriggerHandler](../../bkflow/template/models.py#L580) 的创建和更新都从模板取得归属及创建人，更新者不接管执行身份。修改定时器要求拥有模板写权限。[定时执行入口](../../bkflow/task/celery/tasks.py#L274)通过内部模板接口核对当前空间、模板、有效正式版本、周期租户和创建人。即使周期租户非空也需比较。global 数据缺失时停止，不得从空间恢复为 system。旧 single 周期任务单独沿用可证明归属的兼容路径。Engine 不直接访问 Interface 数据库。

### 4.5 票据签发与消费（A6）

**只为本次请求租户的用户签发。** `apply_token` 签给已认证本人。`apply_token_by_app` 允许 A 为同租户其他用户申请，需核实目标身份、有效状态和租户。无法取得可信归属时拒绝代签，仍可使用已认证本人签发。为 test 用户查看 S 签发的票据属于 test。

| 授权 | global 的使用边界 |
| --- | --- |
| VIEW | 查看获准的模板正式内容或本租户任务。不能启动、修改或调试 |
| EDIT | 修改本租户模板及其可编辑资源，不授予共享模板写权限 |
| MOCK | 调试本租户模板与相应 Mock 任务。global 的普通任务操作明确要求 OPERATE，保留 single 现有 MOCK 兼容行为 |
| OPERATE | 操作具体的本租户任务或本租户作用域内的任务，不提供模板编辑权 |

签发时逐项核对空间、资源类型、归属、作用域和授权动作。组合票据沿用现有开关、数量限制与完整性检查，一张票只有一个空间、一个租户和一个用户，任一项不合规则整张拒绝。SCOPE 按实际目标类型、租户和作用域匹配。例如 S 的作用域允许 test 用户操作从 S 生成的 test 任务，但不能由此修改 S。

[票据服务](../../bkflow/permission/services.py#L65)复用条件包含空间、签发租户、用户、授权集合和有效期。读取、请求内缓存、续期、撤销、授权汇总、父子任务匹配均使用同一租户。消费时先比对登录用户、登录租户、票据和实际空间，再验证完整授权与目标动作。过期、撤销、主体失效、资源归属变化时拒绝。Token 不替代平台 API 的应用认证。

## 5. 共享资源与运行数据

| 资源 | 首期处理 |
| --- | --- |
| 插件 | 编辑目录为 R 与 system 的并集，任务运行允许任务租户与 system 的插件。执行请求始终使用任务租户，包括调用 system 共享插件时。请求租户为 system 时去重 |
| 凭证 | 仅当前空间有效 system 管理员可管理和列举，内容加密入库、返回脱敏。应用认证、平台超管、模板编辑权和任务票据均不能单独代替管理授权 |
| 标签 | 默认标签保持只读。空间公共标签由空间管理员维护，业务方可为本租户资源关联或解除允许的标签。引用计数和删除检查按可见范围返回 |
| 变量 | 空间变量由管理员维护。仅明确允许共享的非敏感变量可注入业务租户任务，首期不引入同名租户私有变量。未划分共享范围前默认不向业务租户注入空间变量 |
| Webhook 与通知 | 订阅和投递携带可验证的租户范围。任务事件按任务租户分发，模板事件按模板租户分发。不可把 system 模板的订阅和接收人直接沿用到 test 任务。无明确租户的订阅不接收 global 业务事件 |
| 统计 | 任务和节点事实记录按任务租户归集，模板统计按模板租户归集。日报与插件汇总将租户加入分组和唯一键。尚未按租户重算的 global 数据不进入任何租户报表 |

**插件实现范围**　调整 `BKPluginManager.for_space` 和 [schema 服务](../../bkflow/plugin/services/plugin_schema_service.py#L239) 4 处、[详情](../../bkflow/plugin/services/plugin_detail.py#L235) 1 处、[批量处理](../../bkflow/plugin/handlers.py#L126) 1 处。同步传递实际租户至远程详情、表单和插件快照。租户相关缓存按租户区分，读缓存前先授权。插件票据校验要检查目标模板或任务及动作。`BK_PLUGIN_SYNC_TENANTS` 纳入使用私有插件的租户，system 自动同步。code 保持全局唯一，拉取失败或归属冲突时保留上一轮目录、告警并重新同步。

**凭证执行规则**　把管理、查看候选项和运行时使用拆开。首期空间凭证及空间默认凭证限 system 使用，原有 ALL、PART 和相同 scope 都不视作跨租户授权。业务任务可走现有任务级凭证协议提供本次运行所需值。对于必须引用 system 私有凭证的模板，发布前提示依赖不可共享，业务方创建任务时再次检查，无法满足则拒绝。检查覆盖[模板可选项](../../bkflow/template/views/template.py#L916)、[引用解析](../../bkflow/space/credential/resolver.py#L27)以及[空间默认配置](../../bkflow/space/views.py#L349)，内部执行结果和日志保持脱敏。

## 6. 数据与接口变更

### 6.1 数据模型

| 位置 | 变更 | 迁移及校验 |
| --- | --- | --- |
| Interface · [Space](../../bkflow/space/models.py#L53) | 复用 tenant_mode 和 tenant_id，新建默认 single。禁止直接改模式或归属 | 核实历史空模式后归一为 single。异常 global 记录单独核实，不自动纠正或开放 |
| Interface · [Template](../../bkflow/template/models.py#L116) | 新增只读 `tenant_id`，建议 `CharField(max_length=32)`。评估 `(space_id, tenant_id, is_deleted, id)` 索引 | 先允许历史空值，写入新数据时必须赋值。回填已核实 single 模板，校验后收紧非空约束 |
| Interface · [Token](../../bkflow/permission/models.py#L112) | 主表新增 `tenant_id`，长度与模板一致。复用索引加入租户，TokenGrant 仍保存授权明细 | 可证明归属的有效 single 票据沿用。归属不明的票据失效并重新签发，禁止依据使用者首次访问补写 |
| Engine · [TaskInstance](../../bkflow/task/models.py#L156) | 复用 tenant_id，评估 `(space_id, tenant_id, is_deleted, create_time)` 索引 | 逐引擎核对历史任务，保留已核实归属。对无任务租户的历史上下文仅允许从真实任务记录恢复 |
| Engine · [PeriodicTask](../../bkflow/task/models.py#L585) | 复用 config 中的空间、租户与模型中的模板 ID、创建人 | 逐条对照 Interface 返回的模板归属。历史 single 可按已有规则修复，global 不允许按空间批量填 system |
| 统计库与事件 | 统计明细与汇总增加租户维度。事件记录、任务消息和投递选择携带源资源租户 | 从可信源重算。无法确定归属的数据不参与跨租户共享，在途事件不得猜测租户 |

迁移前先检查租户 ID 长度及空值，禁止截断。按模块生成模型迁移，数据回填使用独立迁移或可预演、可重跑的管理命令。每次报告待处理、成功、冲突和跳过数。关闭多租户的旧部署使用原有 default 语义，不改变对外协议。旧 [backfill_tenant_ids](../../bkflow/contrib/init_tenant/management/commands/backfill_tenant_ids.py#L48) 只允许处理已确认的 single 空间。

### 6.2 网关与前端

| 接口组 | global 目标行为 |
| --- | --- |
| `create_space` | 在多租户开启时支持 global。保留 single 默认值和原有应用态协议。应用身份、用户身份和请求体按第 2 节检查 |
| `create_template`、`create_template_with_a2flow`、复制 | 服务端写租户，复制源走可读集合，新模板归调用方。客户端不能写入归属 |
| `get_template_list`、详情、版本与预览 | 按可读集合先过滤后分页，返回模板 `tenant_id`，不同租户只读正式版本。共享详情按字段裁剪 |
| 修改、发布、回滚、标签、删除、定时器 | 只操作归属 R 的资源，关联清理和批量操作使用同一集合 |
| `create_task`、`create_mock_task`、`create_task_without_template`、`create_task_by_app` | 服务端决定任务租户。保留旧版参数结构，按任务来源核实用户与引用 |
| `get_task_list`、详情、批量状态、操作与节点接口 | 服务端固定任务租户。执行前校验对象及操作者，错误沿调用链保留。不得按模板租户过滤任务 |
| `apply_token`、`apply_token_by_app`、`revoke_token` | 票据绑定 R，申请、复用、消费、撤销只作用于 R。仅本人签发入口要求已认证本人，代签另查目标用户 |
| 配置、凭证、变量、空间级订阅 | 仅凭应用身份不开放管理接口。global 通过 system 管理入口维护。画布只返回渲染所需的非敏感控制项 |

**错误约定**　身份缺失、应用不匹配、归属冲突、跨租户动作使用 HTTP 403，返回通用提示，不列出其他租户资源。字段格式错误沿用现有序列化错误协议。已授权范围内资源不存在沿用原接口语义，新接口可用 404。下游明确拒绝时不能包装为业务码 500 或成功响应。写请求校验未通过时不得产生任务、调度、授权或事件。

**页面改动**　多租户开启且当前用户属于 system 时，创建弹窗才展示“全租户空间”，默认仍选单租户。保留首次申请入口。编辑页只读展示模式和归属，避免 [前端提交逻辑](../../frontend/src/store/modules/system.js#L35)覆盖既有归属。空间列表、当前空间身份、路由和管理操作都使用同一有效管理员规则。流程列表展示“租户 ID”，共享行只开放获准的查看、复制和创建任务动作。iframe 支持目标详情、编辑和操作，外部平台负责列表。新增文案同步中英文。

**文档同步**　实施时逐项修订 [api-resources.yml](../../bkflow/apigw/management/commands/data/api-resources.yml)、[对应中文源文档](../../bkflow/apigw/docs/zh)并执行 `bash scripts/apigw_docs.sh` 生成并同步提交 `apigw-docs.zip`。区分 single 的空间等值条件、global 的资源归属条件及管理入口。同步更新[原租户约定](2026-09-15-tenant-boundaries.md)与项目权限规则。单独修正[空间配额提示](../../bkflow/apigw/serializers/space.py#L60)错误常量，按 `MAX_SPACE_NUM_PER_APP` 核对上限和边界用例。

## 7. 实施与发布

| 顺序 | 工作 | 通过条件 |
| --- | --- | --- |
| 1 · 核实外部能力 | 联调应用身份字段、全租户应用空租户表示、可选用户认证、Web 应用类型查询、可信用户归属查询与插件服务 | 有一组可复现的 system 建空间和 test 调用样例。缺少证明的入口保持关闭，不影响 single |
| 2 · 扩展存储 | 生成 Interface、各 Engine、统计库迁移。增加兼容读写，预演并执行存量回填 | 已核实的 single 数据复跑无额外变化。冲突有记录，未确认数据不能进入 global |
| 3 · 传递身份 | 先让 Engine 识别内部租户，再部署 Interface、worker 和调度逻辑，验证各引擎均收到正确范围后启用强校验 | 混合版本期间保持 global 创建关闭。引擎能拒绝同空间跨租户读取与写入 |
| 4 · 资源和页面 | 落实模板、任务、票据、插件、凭证、关联资源策略和前端交互，完成网关定义与文档同步 | 通过下列验收，检查旧 single、关闭多租户、SDK 和 iframe 路径 |
| 5 · 试运行 | 先由指定应用在测试环境创建一个 global 空间，验证 system、test、other，再逐步开放新建 | 创建失败、租户冲突、周期跳过、插件同步和事件投递都有可追踪记录，未出现跨租户结果 |

建议单独设置“允许新建全租户空间”的发布开关，默认关闭，只限制新建，不能控制既有空间的隔离检查。**回退时**先关新建，暂停异常范围内的调度、写入或投递，保留可识别 global 的兼容版本和归属字段。对照任务、票据、事件记录修复并逐步恢复。已经写入共享数据后，不关闭多租户开关，也不直接回退到只认识空间租户的旧版本。

## 8. 验收清单

准备 G 和 H 两个空间，A 和 B 两个全租户应用，system 与 test 各一个单租户应用。test 和 other 使用相同业务 scope 值。S、T 和任务编号沿用第 1 节。除正向用例外，还要核对拒绝后数据库、队列和回调无额外副作用。

| 编号 | 场景 | 必须观察到的结果 |
| --- | --- | --- |
| C01 | 按第 2 节逐行验证 Web、API 创建，含省略模式、白名单代绑和未验证用户 | single / system 仍成功。只有符合全部条件的 global / system 成功，失败不残留空间或初始配置 |
| C02 | A 选 test 访问 G，B 访问 G，模板绑定为空或与 A 不同 | A 仅访问 test 范围。B 被拒绝。四个按模板绑定的接口不能跳过原绑定条件 |
| C03 | test 用户在管理员名单中、平台超管未在名单中、移除最后一位有效 system 管理员 | 外租户无免票管理权限，平台超管不能单独管理凭证，最后一位有效管理员保留 |
| F01 | S 同时有正式版和草稿，另有仅草稿的 system 模板 | test 只看正式内容，列表、详情、复制和建任务读取一致。看不到草稿和调试数据 |
| F02 | test 复制 S，递归复制子流程，引用 H 的模板，尝试修改 S | 合法副本及新子模板归 test，跨空间引用和修改 S 均拒绝 |
| T01 | 按第 1 节创建 301、302、303，按模板 ID 查询、翻页和查看详情 | 三方各自只能访问本租户任务，数量、节点日志、子任务和输出与列表一致 |
| T02 | 混合租户批次、全部删除、跨租户操作者、任务和周期配置的内部租户不符 | 混合批次整批拒绝。全部删除只覆盖本租户，关联触发器与其他租户数据不受影响 |
| T03 | 周期配置正确、缺租户、错误写入 system、创建人失效 | 仅正确配置触发。异常项不创建任务并有告警，旧 single 兼容路径可单独回归 |
| T04 | 普通 API、by_app、无模板、Mock、Debug、父子流程 | 每条路径核对任务租户、实际执行人和插件请求租户，跨租户调试拒绝 |
| P01 | 同一 S、同名 scope 下两租户申请、复用、续期和撤销票据 | 票据互不影响。非本租户代签、混合授权及越权写入拒绝，普通任务仅 VIEW 或 MOCK 不能操作 |
| P02 | 两租户分别使用私有插件和 system 插件，再制造同步归属冲突 | 可用目录及缓存正确，执行保持任务身份，冲突保留上轮目录 |
| R01 | 共享模板含空间凭证、私有变量、同名标签、订阅与消息接收人 | 业务任务不能使用未授权的 system 凭证，不注入私有变量，标签计数、消息、投递和统计无跨租户数据 |
| R02 | 关闭多租户、旧 single、空模式、重复回填、发布中断和关闭新建 | 旧请求与返回协议保持兼容，归属不被重写，已建 global 的隔离始终生效 |

建议扩展 [Interface 租户测试](../../tests/interface/test_tenant_boundaries.py)、[网关建任务测试](../../tests/interface/apigw/test_create_task.py)、[票据测试](../../tests/interface/apigw/test_apply_token.py)、[Engine 边界测试](../../tests/engine/task/test_tenant_boundaries.py)和[存量兼容测试](../../tests/engine/task/test_tenant_compatibility.py)。本表是上线前验收要求，尚未执行。代码核对依据见[方案评审记录](2026-12-17-global-space-review-design.md)。
