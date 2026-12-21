# BKFlow 与外部应用对接泳道图（多租户场景，不区分 system 与一般租户）

**编写时间**: 2026-12-16（2026-12-17 重画为时序泳道：按用户类型拆为「个人用户（空间管理员）」「平台用户」「授权用户」；iframe 属于开发集成方式，不作为流程步骤）
**范围**: `ENABLE_MULTI_TENANT_MODE=True` 下的**单租户空间**交互，**不含全租户空间**。
**说明**: 本图**不区分 system 租户与一般租户**——两者在各自租户空间内的权限模型完全一致；同时按参与方拆为**个人用户（空间管理员）**、**平台用户**、**授权用户**。

![泳道图](./7-BKFlow与外部应用对接泳道图-不区分租户.svg)

> 术语：
> - **个人用户（空间管理员）**：在 bkflow Web 登录后直接使用的用户；Web 建空间时创建者自动成为该空间管理员（`superusers`），走管理员权限，不需要 token。
> - **平台用户**：外部应用平台里的用户；平台后端以应用身份调 API（创建空间 / 流程 / 任务 / 签发授权）。`apply_token` 签给当前已认证的平台用户本人；`apply_token_by_app` 可在请求体 `user` 指定签给其他人。
> - **授权用户**：token 的 `user` 字段对应的人，可能不是平台用户本人；他打开 BKFlow 页面并查看 / 操作被授权的资源。后端要求当前登录用户 `request.user.username` 必须等于 token 的 `user`。
> 读图方式：泳道是参与方，**纵轴自上而下是按时间发生的步骤**；箭头表示调用或动作方向，节点副标题写返回值或校验口径。
> 说明：**iframe 是平台开发时嵌入页面的集成方式**，不是运行流程中的一个步骤，因此图中不出现「嵌入 iframe」节点。

---

## 平台用户与授权用户的区别

| 概念 | 是什么 | 怎么来的 | 对应接口 / 校验 |
|---|---|---|---|
| **平台用户** | 外部应用平台上的用户；平台后端以应用身份调 API，完成建空间、建流程、建任务、签发授权 | 登录平台的身份 | `apply_token` 用网关 JWT 里的已认证用户；`apply_token_by_app` 由应用在请求体 `user` 指定目标用户 |
| **授权用户** | token 指定的 `user`，持有并使用 token 打开 BKFlow 页面、操作任务 | 平台签发 token 时确定（可以是平台用户本人，也可以是其他用户） | `get_valid_token(token, request.user.username, ...)`：登录用户必须等于 `Token.user`（`bkflow/permission/services.py:133-159`） |

---

## 平台创建空间后：空间管理员说明

平台调 `create_space` 创建空间时（`bkflow/apigw/views/create_space.py:54-79`）：

- 普通应用调用时 `app_code` 会被强制写成调用方应用（`request.app.bk_app_code`），即**空间自动绑定调用方应用**；只有 `APP_WHITE_LIST` 内的应用可以指定其它 `app_code`。
- 创建后默认 `superusers = [request.user.username]`；如果请求体带了 `config`，会用 `config.superusers` 覆盖默认值（`default_config.update(config)`）。也就是说**调用时的请求用户（或 `config.superusers` 显式指定的人）成为该空间的空间管理员**，不是「因为他是管理员才能调 `create_space`」，而是调完后他成了管理员。
- 成为空间管理员后：
  - **可登录 bkflow Web**，管理该空间（流程、任务、空间配置、凭证、插件等），走 `SpaceSuperuserPermission`，不需要 token。
  - **可在空间配置的 `superusers` 里给其他用户添加空间管理员身份**（`bkflow/space/configs.py:660-671`；保存接口 `SpaceConfigViewSet` 权限为 `AdminPermission | SpaceSuperuserPermission`，`bkflow/space/views.py:549-552`）。限制：前端成员搜索按当前登录用户的租户查询（`MemberSelect.vue` 的 `tenant-id` 来自当前请求租户），只能搜到同租户用户；后端 `validate` 只校验非空列表、至少 1 人，不校验成员租户；跨租户成员在当前租户过滤下不生效。
  - **在 iframe 页面里看不到流程 / 任务列表**：iframe 模式下前端不调用 `loadInit()`，`isAdmin` / `isSpaceSuperuser` 保持 `false`，`/bkflow_engine_admin/` 的路由守卫（`frontend/src/views/admin/index.vue:31-39`）会把他重定向回 home，且 iframe 隐藏了导航（`frontend/src/App.vue:7,104-108`）。列表只能在 bkflow Web 看，或由平台自己写列表页调 `get_template_list` / `get_task_list` 等 API。
  - 空间管理员是 **Web 管理权限名单**，不是 token 授权名单；给普通平台用户授权仍由平台调 `apply_token` / `apply_token_by_app` 签发 token。

---

## 两类使用路径

| | 个人用户（空间管理员） | 平台对接（平台用户 + 授权用户） |
|---|---|---|
| 入口 | bkflow Web 页面 | 外部应用平台页面 + 已嵌入的 BKFlow 页面（iframe） |
| 身份/鉴权 | 登录用户 `request.user` + 空间管理员名单（`SpaceSuperuserPermission`） | 平台调 API：应用身份 + 空间绑定 `app_code`；授权用户页面：登录用户 + `Bkflow-TOKEN` |
| 建空间 / 编排流程 | Web 操作，自动写入 `superusers` | 平台调 API `create_space` / `create_template` |
| 建任务 / 执行任务 | Web 创建任务、在任务页执行/操作，**不需要 token** | 平台调 API `create_task`；授权用户在页面里查看/操作任务，需要 `OPERATE` 授权 |
| 列表页 | Web 自带列表 | 平台自己写页面，调 `get_template_list` / `get_task_list` 等 API 获取数据 |
| token | 不需要 | 平台调 `apply_token` / `apply_token_by_app` 签发（可签给本人或其他用户） |

---

## 流程步骤

| 步骤 | 路径 | 发起方 → 目标方 | 做什么 | 关键点 / 鉴权 |
|---|---|---|---|---|
| 1 | 两条路径 | 个人用户（Web）或 平台用户（API）→ BKFlow | 创建空间并配置空间 | Web：登录身份 + 空间租户 = 当前用户租户，非超管需是 `app_code` 应用的开发者，创建后自动写入 `superusers`；API：应用身份 + 空间租户 = 应用请求租户，`app_code` 默认被改写成调用方应用，调用用户或 `config.superusers` 成为空间管理员，返回 `space_id`；API 没有空间列表接口 |
| 2 | 两条路径 | 个人用户（Web）或 平台用户（API）→ BKFlow | 编排 / 发布流程，或调 `create_template` 创建流程 | Web：空间管理员权限；API：应用身份 + 空间绑定；API 返回 `template_id` |
| 3 | 两条路径 | 个人用户（Web）或 平台用户（API）→ BKFlow | 创建任务并管理 | Web：`TemplateViewSet.create_task`（`template/views/template.py:228`）；API：`create_task`，返回 `task_id`；**任务租户 = 空间租户** |
| 4 | 仅平台对接 | 平台用户（API）→ BKFlow | 调 API 签发授权（`apply_token` / `apply_token_by_app`） | 应用必须是空间绑定的 `app_code`；授权绑定「用户 + 空间 + 资源 + 操作」，可签给本人或其他用户（成为授权用户）；**要执行任务必须授 `OPERATE`**；返回 token |
| 5 | 仅平台对接 | 平台 → 授权用户 | 授权用户打开 BKFlow 详情 / 任务页 | 页面是平台开发时已嵌入的 iframe；URL 带 token，前端打开后存入 cookie `bkflow-token` 并从地址栏移除 |
| 6 | 两条路径 | 个人用户（Web）或 授权用户（iframe）→ BKFlow 前端 / 接口 | 查看 / 执行任务 | Web：管理员身份，免 token；iframe：请求带 `Bkflow-TOKEN`，校验「登录用户 == token 的 user」+ 资源/操作授权 + 租户过滤；执行类操作必须有 `OPERATE` |
| 7 | 两条路径 | BKFlow 执行引擎 → 插件服务 | 任务运行时调用插件 | 前端 / 接口（步骤 6）下发的创建 / 执行 / 操作指令进入执行引擎，任务创建后由引擎按**任务租户**（单租户空间下等于空间租户）异步执行；调用插件服务时带 `X-Bk-Tenant-Id`，只取「任务租户插件 + system 插件」，结果回写任务 |

---

## 授权用户执行任务是否需要 token 授权任务操作权限

**需要。** 授权用户不是超管也不是空间管理员，只能通过 token 授权操作任务：

- 任务接口 `TaskInterfaceViewSet` 的权限类是 OR 组合：`AdminPermission | SpaceSuperuserPermission | TaskTokenPermission | TaskMockTokenPermission | ScopePermission`（`bkflow/interface/task/view.py:150-152`）。
- 空间管理员 / 超管走 `AdminPermission | SpaceSuperuserPermission` 分支，在 Web 页面直接操作任务，不需要 token；授权用户走 token 分支，且登录用户必须等于 token 的 `user`（`bkflow/permission/services.py:133-159`）。
- token 由平台侧调 `apply_token`（网关 JWT 里已认证的平台用户本人）或 `apply_token_by_app`（应用身份调用，请求体 `user` 字段指定目标用户，可非平台用户本人）签发（`bkflow/apigw/views/apply_token.py:51,63`），绑定 `用户 + 空间 + resource_type + resource_id + permission_type`；`Token` 表无租户字段，租户随空间确定。
- 执行 / 操作节点属于 `OPERATE_ABOVE_ACTIONS = ["operate_node", "operate_task"]`（`bkflow/interface/task/view.py:148`）；对这类 action，`TaskTokenPermission` **只认 `TASK` 资源的 `OPERATE`**，`ScopePermission` 认 `SCOPE` 资源的 `OPERATE`（或 `MOCK`）（`bkflow/interface/task/permissions.py:29-61,63-95`），所以授权用户要执行任务，签发 token 时必须授 `permission_type=OPERATE`：要么授到具体任务（`resource_type=TASK` + `resource_id=task_id`），要么授到任务所在作用域（`resource_type=SCOPE` + `resource_id=<scope_type>_<scope_value>`，按任务的 `scope_type/scope_value` 匹配，`bkflow/permission/resource_matching.py:56-85`）。只授 `VIEW` 时执行会被拒。
- 前端链路：页面 URL 带 `token` → `frontend/src/App.vue:66-75` 存入 cookie `bkflow-token` 并清掉地址栏参数 → `frontend/src/api/ajax.js:26` 每次请求带 `Bkflow-TOKEN` 头 → 后端 `get_space_id`（`bkflow/interface/task/view.py:184`）校验 token 有效性并取 `space_id`。
- 注意：token 只在 Web / iframe 内部接口生效；对外 API 网关（`/apigw/...`）认应用身份，不读 `Bkflow-TOKEN`。

---

## 角色对照表

| 角色 | 在哪里操作 | 能做什么 | 靠什么鉴权 |
|---|---|---|---|
| **个人用户（空间管理员）** | bkflow Web 页面 | 创建空间、编排 / 发布流程、创建 / 管理 / 执行任务、空间配置、凭证 | 登录身份 + 空间管理员名单，不需要授权 |
| **平台用户** | 外部应用平台（后端调 API） | 通过 API 创建空间、创建流程、创建任务、签发授权（可签给本人或其他用户） | 应用身份（空间租户 == 应用请求租户 + 空间绑定该应用）；`apply_token` 另需已认证用户 JWT |
| **授权用户** | 平台页面里已嵌入的 BKFlow 页面（iframe） | 查看 / 操作被授权的流程、任务 | 平台签发的 token（用户 + 空间 + 资源 + 操作类型）+ `Bkflow-TOKEN`，且登录用户须等于 token 的 `user` |

---

## 多租户下的三条硬约束

1. **空间按租户隔离**。每个租户只能看到、进入自己租户的空间；租户校验在权限类**之前**执行，跨租户的空间管理员配置不会生效。
2. **任务租户 = 空间租户**。建任务时任务租户直接取空间租户，不看请求方；执行期用任务租户调插件服务。
3. **建空间的租户 = 自己**。Web 侧要求空间租户等于当前登录用户租户；API 侧要求等于应用本次请求租户。

---

## 插件的租户口径

- **编排期**：插件目录按**空间租户**取，即「空间所属租户的插件 + system 插件」。
- **执行期**：插件调用按**任务租户**（单租户空间下 = 空间租户）取，与编排期来源不同。
- system 租户的插件对所有租户可见（默认同步范围也只有 system）。

---

## 三条关键边界

1. **只有空间管理员能进 bkflow Web 页面**。其他用户不直接访问 bkflow，一律在自己的应用里通过 API 或嵌入的 iframe 使用。
2. **没有空间列表能力**。应用必须事先知道空间标识，或在创建空间时拿到。
3. **授权用户只能凭具体标识进详情 / 执行页**，看不到流程列表和任务列表，也进不了空间配置与凭证管理，并且只能操作被 token 授予的具体资源和权限。

---

## 交互要点

- 个人用户（空间管理员）在 bkflow Web 完成「创建空间 → 编排发布流程 → 创建 / 管理 / 执行任务 → 配置空间与凭证」，全程走管理员权限，**不需要 token**；任务创建后由执行引擎异步执行。
- 平台对接 = **API（应用身份）+ 已嵌入的 iframe 页面（授权用户 + token）**：空间 / 流程 / 任务 / 授权 / 列表由平台后端调 API；流程编辑、调试、任务详情 / 执行以 iframe 方式嵌入（开发集成，不在运行流程内）；列表页等管理页面由平台自己实现并调 API 取数。
- 平台可以给 **平台用户本人** 签发 token，也可以给**其他用户（授权用户）**签发 token；token 的 `user` 必须是实际登录 BKFlow 页面的人，否则 `Bkflow-TOKEN` 校验不通过。
- 授权绑定到「用户 + 空间 + 具体资源 + 操作类型」；授权用户执行任务必须具备 `OPERATE` 授权（仅查看只需 `VIEW`）。
- 流程与任务数据统一存在 BKFlow，执行由 BKFlow 引擎驱动，插件调用走外部插件服务。

---

## 补充：system 租户与一般租户的差别

本图把 system 租户与一般租户合并，两者的差别如下：

| 差别 | 说明 |
|---|---|
| 超管身份 | 只有 system 租户用户能任超管（初始化命令强制校验租户） |
| 插件可见性 | system 租户的插件对所有租户可见，一般租户的插件只对自己可见 |
| 全租户空间 | 只有 system 租户可创建（本次改造新增，见 `8-BKFlow全租户空间逻辑泳道图.md`） |
