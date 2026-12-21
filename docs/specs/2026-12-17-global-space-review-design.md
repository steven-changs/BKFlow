# BKFlow 全租户空间方案评审

2026-12-17 · 分支 `feature/full-tenant-space-refactor` · 代码基线 `b095c07a`

评审对象为需求 13 的 7、8、9 号 Markdown、对应泳道图和补充说明。本文区分已确认需求、仓库现状和评审建议。结论来自静态核对，网关实际下发的身份字段、用户目录能力和存量数据分布仍需在目标环境验证。

**建议保留 A1，修订后再开放创建入口。** 同一空间内，租户 `test` 可以用 `system` 发布的模板创建任务。模板仍归 `system`，任务、执行人和插件调用上下文归 `test`。另一租户即便用了同一应用、同一模板、同一业务作用域，也只能看到自己的任务。这个例子应贯穿创建、授权、执行和回调验收。

建议按以下顺序评审和实施。

1. 先改双向条件与现状描述，敲定第三节的应用绑定、管理员身份、共享内容和凭证使用范围。
2. 再补模板及票据归属、执行人核验、Engine 的业务租户约束。保持 global 创建关闭，先用同一空间内的多租户测试数据验证隔离。
3. 各资源通过第五节验收后，再启用 Web 与 API 创建入口。尚未定义共享范围的功能在 global 下明确拒绝，保留原有 single 行为。

## 一、先改正原稿中的表述

| 位置 | 核对结果 | 建议替换 |
| --- | --- | --- |
| 8 号第 53–54 行、9 号第 36–37 行及 9 号 SVG 第 160 行 | 双向等价会拒绝合法的 `single/system`，与单租户空间保持不变冲突 | **仅单向约束** `Space.tenant_mode == "global" ⇒ Space.tenant_id == "system"`。反向不成立 |
| 8 号第 57 行、9 号第 11、53 行及 9 号 SVG 末尾 | “开发前仅 Web 创建”容易被理解为已有 Web 全租户入口 | 当前 Web、API 均只支持创建 `single`。8、9 都是目标方案 |
| 8 号第 26、42、67 行及两张全租户图 | 总表称编辑与执行都取请求租户，步骤和图片已区分二者 | 编辑按请求租户选目录，执行按任务租户选择可用插件，二者都可用 system 共享插件 |
| 8 号第 23、29、37、68 行及补充说明 | “只有 system 管理员可进 Web”与“其他租户管理员配置生效”缺少统一的权限定义 | 创建资格、空间治理权、业务资源操作权分别定义，见第三节 |
| 8 号第 55 行、9 号第 27、38 行及补充说明 | 9 号文档已写“无已验证用户时拒绝”，其他材料仍列为待定。当前 API 的 config 合并只影响 superusers 等配置，不能覆盖 Space.creator | 单独确认是否支持纯应用代建，区分调用应用、创建人和初始管理员。A1 已确认的是应用资格 |
| 8 号第 41 行及 8、9 号图的授权节点 | 票据图示缺空间和签发租户 | 建议标为“空间 + 签发租户 + 用户 + 授权明细”，消费时再次核对目标资源 |
| 7 号第 60、74–76、109–120 行及 SVG | Web 常规建任务在 [AdminTemplateViewSet](../../bkflow/template/views/template.py#L229)。[SCOPE 的 MOCK 也可满足操作判断](../../bkflow/interface/task/permissions.py#L92)，MOCK 任务另有专门分支 | 普通任务推荐授予 OPERATE，单独说明现有 MOCK 语义。iframe 缺少管理导航属于界面行为，实际权限由后端判定 |

### 创建条件表

下表假设已开启多租户，原有身份、应用绑定资格、网关资源权限等检查均通过。省略空间模式仍默认 `single`。

| 入口与身份 | 本次请求租户 | 目标空间模式 / 租户 | 结论 |
| --- | --- | --- | --- |
| API，已认证全租户应用 A | system | global / system | A1 允许，另需满足初始管理员规则 |
| API，system 的单租户应用 | system | global / system | 拒绝 |
| API，其他单租户应用，或 A 选 test | test | global / system 或 global / test | 拒绝 |
| API，A 未提供租户头 | 缺失 | 任意 | 拒绝 |
| API，system 单租户应用或 A 选 system | system | single / system | 保留原有能力 |
| API，test 单租户应用或 A 选 test | test | single / test | 保留原有能力 |
| Web，符合原建空间条件的 system 用户 | system | global / system 或 single / system | 两种均允许 |
| Web，其他租户用户 | test | global / system 或 global / test | 拒绝，仍可按现行规则创建 single / test |

关闭多租户时保持旧请求、省略字段、空字符串兼容和返回协议，继续拒绝新建 `global`。多租户下检查模式后再核对归属，遇到 `global/test` 等异常记录拒绝使用并要求修复。禁止通过普通空间编辑切换模式、转移租户或随意更换绑定应用。

## 二、开发前必须补齐的设计

### 1. 创建身份和后续调用身份分开定义

- **已确认的 A1**。仅 API 创建全租户空间时，要求已认证的 `app.tenant_mode=global`、按约定 `app.tenant_id=""`、请求头选择 system、请求体为 `global/system`。应用字段来自网关可信身份。现有[请求租户解析](../../bkflow/utils/tenant.py#L46)已区分应用模式、检查请求头及已验证用户租户，但 global 分支没有校验应用自身租户为空。请联调确认空串与字段缺失的区别，不把缺失当作已证实的空串。
- **建议首期一个空间绑定一个全租户应用 A**。A 用 system 建空间，用 test 为 test 办理业务。平台后端根据已授权的租户上下文选租户。若 A 可选择任意租户，必须明确由平台负责哪些租户有权接入，或由 BKFlow 增设空间准入名单。普通租户应用 B 不自动获得权限。多应用需求另设显式授权关系。
- **两条创建路径都约束最终绑定**。API 的[白名单代填逻辑](../../bkflow/apigw/views/create_space.py#L51)在 global 分支建议固定绑定调用方。Web [现有开发者校验](../../bkflow/space/views.py#L262)仍保留，另核实被绑定应用确为全租户应用，否则 A 无法按预期切换业务租户。此项属于使用模型建议，A1 本身只规定 API 创建者。无需恢复已取消的 D7。
- **核对两套应用授权**。普通空间 API 校验 [Space.app_code](../../bkflow/apigw/decorators.py#L110)，`*_by_app` 走 [Template.bk_app_code](../../bkflow/apigw/decorators.py#L134) 和[任务关联模板](../../bkflow/apigw/decorators.py#L250)。若采用单应用方案，global 下后者也必须符合空间绑定，并保留各接口自己的模板授权要求。明确模板未绑定、绑定其他应用、默认引擎定位任务的处理。鉴权豁免不应改变 global 的租户范围。
- **初始化管理员**。建议 global 创建要求可验证的 system 用户作为创建人和首位管理员，明确拒绝用 `config.superusers` 替换首位管理员，后续再由管理员授权。创建空间和写初始配置应原子完成。现有 [create_space](../../bkflow/apigw/views/create_space.py#L63) 直接读取用户名并合并配置，[网关资源](../../bkflow/apigw/management/commands/data/api-resources.yml#L72)不强制验证用户。先联调该资源是否能传递已验证用户。若不能，可单设强制用户认证的创建资源，或明确允许应用代建并通过可信用户目录核实首位 system 管理员，审计分别记录应用和管理员。直接将共享资源一律改为强制用户认证会改变 single 协议。
- **Web 两阶段处理**。[CreateSpaceSerializer](../../bkflow/apigw/serializers/space.py#L29)用于两端预校验，Web 再经过 [SpaceSerializer](../../bkflow/space/serializers.py#L39)，后者目前会写回 single。共用模式与字段校验，分别验证用户态和应用态。建空间前用户尚未成为该空间管理员，前端应保留首次申请入口。

### 2. 先给模板建立稳定归属

[Template](../../bkflow/template/models.py#L116) 和 [CommonModel](../../bkflow/utils/models.py#L32) 均无 `tenant_id`。原稿中的 `template.tenant_id` 依赖新增字段和迁移。建议归属取创建时经验证的租户，后续只读，不能从当前用户名、可变的创建人字符串或空间所有者动态推断。

| 路径 | 应补充的规则 |
| --- | --- |
| [Web](../../bkflow/template/views/template.py#L201)、[模板序列化器](../../bkflow/template/serializers/template.py#L201)、[API](../../bkflow/apigw/views/create_template.py#L102)、[A2Flow](../../bkflow/apigw/views/create_template_with_a2flow.py#L174) | 统一写入可信归属，禁止客户端改写。显式列字段的 [Web 列表](../../bkflow/template/serializers/template.py#L78)和 [API 输出](../../bkflow/template/models.py#L144)都补租户字段，按开关保持兼容 |
| [模板复制](../../bkflow/template/models.py#L52)、API 的 source_template_id | 若允许复制共享模板，源必须可读，新模板归复制方。现有复制通过清空主键保存，新增租户字段后需主动重置，递归复制同理 |
| 列表、详情、预览、历史版本 | 在指定空间内读取本租户和 system 模板。建议对外仅共享已发布版本，草稿、自动保存、触发参数和调试数据不随之开放。原需求尚未细分版本可见性 |
| 更新、标签、保存草稿、发布、回滚、删除、触发器、决策表 | 按所属模板限制为本租户可写。创建任务读取共享模板，不应按 HTTP POST 一律判断为修改模板 |
| [嵌套引用](../../bkflow/template/tenant.py#L8)、[运行时拉取子流程](../../bkflow/pipeline_plugins/components/collections/subprocess_plugin/v1_0_0.py#L48) | 同空间是前提。模板依赖限其归属租户和 system，system 模板只能依赖可共享的 system 资源。运行时按父任务租户再校验，子任务保持[继承父任务](../../bkflow/pipeline_plugins/components/collections/base.py#L398) |

### 3. 把任务归属、实际执行人、操作人分别校验

[普通 API 建任务](../../bkflow/apigw/serializers/task.py#L105)接收请求体 creator，[操作接口](../../bkflow/apigw/serializers/task.py#L243)接收 operator。[启动时](../../bkflow/task/operations.py#L411)会把 operator 写入 executor，[执行上下文](../../bkflow/utils/context.py#L34)同时使用 executor 和任务租户。因此仅校验 creator 非空、仅设置任务租户，两者都不足以证明执行身份合法。

- 手动任务取发起用户的已验证租户。若无用户态且允许应用代办，必须核实被代理人的身份、租户及代办授权。无法证明时拒绝。启动、重试、节点操作等分别验证当次操作者属于任务租户，允许有权限的同租户其他用户操作。租户上下文由服务端写入，扩展字段不能覆盖。
- 网关要覆盖 [常规](../../bkflow/apigw/views/create_task.py#L103)、[by_app](../../bkflow/apigw/views/create_task_by_app.py#L96)、[Mock](../../bkflow/apigw/views/create_mock_task.py#L120)、[无模板](../../bkflow/apigw/views/create_task_without_template.py#L48) 四个取空间租户的入口。无模板任务没有模板可继承，按发起身份定租户，额外校验流程树引用。Web、Mock 和 [调试](../../bkflow/template/debug/service.py#L593)调用的 [ensure_space_tenant](../../bkflow/space/tenant.py#L21) 实际返回请求用户租户，调整准入条件时应保留该返回语义。
- 定时任务从 [触发器创建与更新](../../bkflow/template/models.py#L580)写入模板归属。[Engine 已获取模板数据](../../bkflow/task/celery/tasks.py#L282)，应通过内部接口取得可信的模板归属，对照周期配置，并核实 [periodic_task.creator](../../bkflow/task/celery/tasks.py#L346) 仍是合法执行人。global 缺失或冲突时停止并告警，包括配置已有错误的非空 system 值。旧 single 的可证明回填兼容单独保留。Engine 不直连 Interface 数据库。
- 由业务租户手动执行共享模板时任务归业务租户。按既定规则，system 模板自带的定时器只产生 system 任务。若业务租户需要自己的定时器，可在允许复制的前提下先创建本租户副本。两种场景应分开画。

### 4. Interface 和 Engine 都要执行资源范围限制

建议分开计算“可管理的空间”“已授权请求可以进入的空间”“本次可读或可写的具体资源”。[tenant_space_ids 和 scope_queryset](../../bkflow/space/tenant.py#L11)被多个模块复用。直接把全部 global 空间并入这个集合，会同时改变空间列表、资源列表、快照和统计的语义。保留租户校验在管理员或 Token 权限分支之前，显式空间、实际资源空间及授权空间必须一致。没有明确共享规则的资源不自动开放。

| 处理位置 | 现状与实施要求 |
| --- | --- |
| [任务客户端](../../bkflow/contrib/api/collections/task.py#L43) 和 [EngineTenantScopeMixin](../../bkflow/utils/tenant.py#L90) | 目前内部边界以空间为主。Interface 经认证的模块调用需传递有效业务租户，Engine 对任务按空间和任务租户、对周期任务按配置中的空间和租户共同约束。默认路由 `space_id=0` 只用于必要定位，返回业务数据和操作前必须核实实际归属 |
| [模板列表](../../bkflow/apigw/views/get_template_list.py#L80)、[任务列表](../../bkflow/apigw/views/get_task_list.py#L44) 和 [Engine 过滤器](../../bkflow/task/views.py#L91) | 权限条件由服务端确定，外部参数最多缩小范围。先过滤再统计和分页。当前 Engine 过滤器没有 tenant_id，仅给请求加一个查询参数无法实现约束 |
| [模板批删](../../bkflow/template/views/template.py#L356)、[关联触发器](../../bkflow/template/models.py#L663)、[任务批删](../../bkflow/task/views.py#L307) | “全部”限本租户可写集合，关联触发器、周期任务、标签关系及 Webhook 清理都使用同一批已校验 ID。禁止下游再按整个空间展开。显式混合租户批量写建议整批拒绝 |
| [任务状态批查](../../bkflow/task/views.py#L407)、[流程树及输出](../../bkflow/task/views.py#L545)、[详情二次补充](../../bkflow/apigw/views/get_task_detail.py#L36) | 直接 ORM 查询也要复用租户条件。覆盖详情、操作、日志、任务树、父子关系、操作记录、回调历史和节点数据。用本租户任务的归属判断，不能用所引用模板的租户替代 |

错误语义建议沿用本项目的 [PermissionDenied → HTTP 403](../../bkflow/apigw/decorators.py#L47)。明确跨租户、身份不一致和越权操作统一拒绝，消息不附带其他租户资源信息。合法范围内确实不存在的资源沿用接口已有约定，新接口可用 404。需验证代理转发结果，[get_task_detail](../../bkflow/apigw/views/get_task_detail.py#L39) 当前会把下游失败包装为业务码 500，不能只断言响应正文中的 code。

### 5. 签发时固定 Token 租户，消费时重新核对

**A6 建议只允许为本次请求租户的已核实用户签发**。A 选择 test 为 test 用户签发，允许同租户代签。即使目标是 system 模板，这张票的租户仍为 test。`apply_token` 取已认证本人，`apply_token_by_app` 需要可信的目标用户归属证明。若暂时无法核实，global 下先只开放本人签发。

- [Token 主表](../../bkflow/permission/models.py#L112)当前没有租户字段。[get_valid_token](../../bkflow/permission/services.py#L133)还检查有效期、可选空间及授权集合完整性，补充说明中“只校验所属用户”不准确。建议主票据增加签发租户，一张组合票据中的所有授权使用同一租户上下文。
- [签发校验](../../bkflow/apigw/serializers/token.py#L34)应覆盖目标资源所在空间、可用租户与申请动作。对共享模板只发允许的读取授权。SCOPE 的授权不得扩大模板写范围或任务读写范围。组合中的任一明细不符合规则则整体拒绝。
- [签发复用、续期、撤销、缓存和授权汇总](../../bkflow/permission/services.py#L65)都纳入租户条件，相应更新复用查询索引。消费时比对登录用户、登录租户和签发租户，再按实际资源检查动作，包括 [SCOPE 和父子任务匹配](../../bkflow/permission/resource_matching.py#L40)。同名作用域不得跨租户合并。管理员权限仍受同一资源范围约束。

## 三、需要业务确认的边界和首期建议

以下是建议值，不覆盖原有已确认决策。

| 待定项 | 建议首期口径 | 若需要其他行为 |
| --- | --- | --- |
| 谁调 API | 同一个已绑定的全租户应用 A，按获准的租户选择请求上下文 | 每租户独立应用需显式授权关系，区分空间管理和业务操作 |
| 谁可管理空间 | 保留 system 管理 Web 的约束。其他租户通过平台 API 或 iframe + Token 操作本租户资源，不自动获得免票据管理权 | 若必须让跨租户管理员生效，定义其可用入口和具体管理动作。可单独授权本租户业务管理，不自动授予全空间配置和凭证。若授予完整管理权，则须同步修订 Web 准入和凭证范围 |
| 谁是初始管理员 | 已验证的 system 创建人，始终保留至少一位有效 system 管理员 | 纯应用代建需有独立的管理员核实途径，单独记录真实调用应用 |
| system 流程共享哪些内容 | 已发布定义可读、可创建本租户任务。草稿、调试状态、触发器参数、Mock 数据及运行结果不默认共享 | 若需要跨租户调试，先按租户拆分上下文、历史、清理和运行控制 |
| 共享模板能使用哪些凭证 | 管理、查看可选项、运行时使用分别授权。仅空间管理员可读写管理数据，未明确授权的跨租户运行时引用默认拒绝 | 明确允许共享执行的凭证、租户、模板及作用域，验证 system 模板被 test 执行时采用的身份 |

管理员实现需注意 [Web 身份初始化](../../bkflow/interface/views.py#L62)、[空间列表额外过滤](../../bkflow/space/views.py#L301)、[管理权限判断](../../bkflow/space/permissions.py#L44)与[管理员配置校验](../../bkflow/space/configs.py#L664)要一致。已确认的“可登记其他租户成员”与“登记后授予什么权”要分开验收。不应让无效配置在扩大空间范围后自动获得完整权限。若启用跨租户成员，应使用可信的成员身份和租户标识，联动[选人组件](../../frontend/src/components/common/Individualization/MemberSelect.vue#L90)和[管理命令](../../bkflow/contrib/operation_record/management/commands/grant_space_admin.py#L29)。single 是否加强成员校验另行评估兼容性。

## 四、容易遗漏的资源

| 资源 | 当前依据和建议 |
| --- | --- |
| 空间配置和凭证管理 | [Web 凭证管理](../../bkflow/space/views.py#L92)包含平台管理员分支。按“仅空间管理员”字面要求，平台管理员未被显式列入本空间时也不能仅凭平台身份管理凭证。网关[建凭证](../../bkflow/apigw/views/create_credential.py#L32)、[更新视图](../../bkflow/apigw/views/update_credential.py#L35)、[读配置](../../bkflow/apigw/views/get_space_configs.py#L37)、[改配置](../../bkflow/apigw/views/renew_space_config.py#L44)分别定义 global 的可用身份。无管理员证明的应用请求不能直接获得管理能力。画布需要的控制项按字段开放 |
| 凭证选取与使用 | [模板可用凭证](../../bkflow/template/views/template.py#L916)、[作用域](../../bkflow/space/models.py#L389)、[运行时解析](../../bkflow/space/credential/resolver.py#L53)和[空间默认凭证](../../bkflow/space/views.py#L349)是不同路径。加密、脱敏保留。对相同 scope、ALL、默认凭证、任务自带凭证分别明确使用条件，不额外开放普通用户的凭证列表 |
| 快照、调试、决策表 | 快照沿模板归属判断。[详情](../../bkflow/apigw/views/get_template_detail.py#L100)还可附带 Mock 和触发器信息。[DebugContext](../../bkflow/template/models.py#L779)按模板唯一，建议共享模板只允许归属租户调试。决策表按所属模板取读写范围，同时校验实际目标及相应授权，缺少模板关联时不推断为共享。按 [ViewSet 实际动作](../../bkflow/decision_table/views.py#L129)核对[动作授权表](../../bkflow/decision_table/permissions.py#L32)，删除动作统一使用 DRF 的 `destroy` 名称 |
| 标签、变量 | [标签](../../bkflow/label/models.py#L108)保留默认标签只读语义。建议空间共享字典由明确的管理员维护，业务方只操作本租户资源的关联。若允许私有标签或变量，需将租户纳入唯一性、查询和引用计数。[变量键](../../bkflow/variable_manager/models.py#L36)当前按空间唯一，[运行时](../../bkflow/task/operations.py#L434)按空间注入，需决定共享白名单 |
| Webhook、通知和统计 | [空间订阅](../../bkflow/apigw/views/apply_webhook_configs.py#L69)和[事件分发](../../bkflow/space/views.py#L335)要区分配置管理权与事件接收范围。按任务实际租户路由事件和通知，避免共享模板将业务任务内容发往其他租户。[统计汇总键](../../bkflow/statistics/models.py#L214)缺租户，已有跨租户汇总无法靠查询时过滤还原，需按租户聚合或暂不提供 global 的相关报表 |
| 插件 | 已核对 `for_space` 的 6 处调用。还要改[租户解析](../../bkflow/bk_plugin/tenant.py#L8)、[远程 schema 请求与缓存](../../bkflow/plugin/services/plugin_schema_service.py#L266)、[详情请求](../../bkflow/plugin/services/plugin_detail.py#L232)及调用上下文。对租户相关结果将租户纳入缓存键。[PluginTokenPermissions](../../bkflow/plugin/permissions.py#L28)只验证用户和空间的有效票据，涉及具体模板的请求还需核对目标和动作。运行期[已有任务租户传递](../../bkflow/pipeline_plugins/components/collections/remote_plugin/v1_0_0.py#L79)，共享插件被 test 使用时执行身份保持 test |

## 五、兼容、发布与验收

1. 先盘点历史空模式、异常 global、未确认租户的空间和任务。对可证明归属的旧 single 模板按空间回填，历史票据仅在归属明确时兼容，无法确认的重新签发。现有[按空间回填命令](../../bkflow/contrib/init_tenant/management/commands/backfill_tenant_ids.py#L48)不能将共享空间内所有任务统一写成 system。首期建议仅新建 global，存量转换单独设计。按仓库规则分离模型迁移和数据回填。
2. 先部署能够识别模板和任务租户的 Interface、全部 Engine 与 worker，再开放 global 创建。关闭多租户仅用于原有单租户部署的兼容验证，不作为已经产生混合数据后的回滚手段。回退时应停止新建与相关调度，保留归属检查。
3. [插件同步](../../bkflow/bk_plugin/tasks.py#L42)自动纳入 system，`BK_PLUGIN_SYNC_TENANTS` 补齐需要私有插件的业务租户。[同 code 冲突](../../bkflow/bk_plugin/models.py#L129)已有整轮事务保护，建议保持原目录、告警并协调归属，修复后重试。实际租户名单由部署数据确定。
4. 接口改动按仓库规则同步 [api-resources.yml](../../bkflow/apigw/management/commands/data/api-resources.yml#L54)、[中文源文档](../../bkflow/apigw/docs/zh/create_space.md)和由 [scripts/apigw_docs.sh](../../scripts/apigw_docs.sh) 生成的压缩包。基线中 YAML 有 110 处“必须与资源空间租户一致”，99 份中文文档包含“同一个全租户应用应在各租户分别创建空间”。逐资源区分 single、global 和管理接口，不能仅改创建枚举。同步更新[现有租户约定](2026-09-15-tenant-boundaries.md)及项目权限规则。
5. 顺带修正[空间数量错误提示](../../bkflow/apigw/serializers/space.py#L60)引用的不存在常量。实际名称是 [MAX_SPACE_NUM_PER_APP](../../bkflow/space/models.py#L46)，现判断为 `count > limit`。若定义为创建后不可超过上限，应在创建前按 `>=` 判断，并确认软删除记录是否计数。这是独立既有问题。

### 最小验收集

用同一全租户空间 G、另一个空间 H、应用 A 和租户 system、test、other。让 test 与 other 共用一个业务 scope 值，在 G 中使用同一份 system 正式模板 S。以下为拟新增用例，未在本次静态评审中执行。

| 场景 | 预期结果 |
| --- | --- |
| 执行第一节创建条件表，加验应用租户字段异常、首位管理员、白名单绑定和编辑模式 | 合法 single 组合仍可建。无效 global 请求不留下空间或配置 |
| test 读 S、发布自己的模板、复制 S、尝试修改 S 和 other 模板 | 按确认范围只读 S，副本归 test。不可写 S，不可见 other，其他空间 H 的引用同样拒绝 |
| test、other 分别从 S 发起任务，system 查看任务 | 两方分别只见自己的任务，system 也不能因拥有模板而查看这两份任务。列表数量、分页、详情、操作、节点输出和日志一致 |
| 手动、Mock、调试、无模板、by_app、子任务及操作人不匹配 | 逐项核对任务租户、实际执行人和插件租户。身份缺失或归属不符时无执行副作用 |
| test 模板定时触发，配置分别正确、缺失、错误写为 system | 正常任务归 test。异常配置拒绝并告警。S 自身定时器按 system 执行 |
| 同 scope 的两租户签发、复用、续期、撤销、组合票据、父子任务授权 | 签发与消费租户一致，票据和授权汇总互不影响。授权不扩大只读模板的写权限 |
| 批量状态、全量删除、跨租户混合批次和引用冲突提示 | 仅影响合法集合，其他租户的任务、触发器、标签关联、Webhook 均保持不变，错误消息不返回其他租户详情 |
| Web 管理、iframe、普通应用、平台管理员访问配置和凭证 | 按确认后的管理矩阵执行，实际使用凭证另做校验。iframe 导航隐藏不参与后端授权判断 |
| 两租户共用插件、变量名、同名标签、统计维度和回调事件 | 共享项按声明共享，私有数据、计数和消息互不混用。插件同 code 冲突保留上轮目录 |
| 关闭多租户、开启多租户但使用旧 single、历史空模式、旧周期配置 | 分别回归旧请求、已有授权和在途任务。归属无法确认时不推断为 system |

可从 [Interface 租户测试](../../tests/interface/test_tenant_boundaries.py)、[Engine 边界测试](../../tests/engine/task/test_tenant_boundaries.py)和[历史兼容测试](../../tests/engine/task/test_tenant_compatibility.py)扩展，重点增加“同空间、不同任务租户”和“同模板、不同任务租户”两类数据。
