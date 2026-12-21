# BKFlow 全租户空间逻辑泳道图

**编写时间**: 2026-12-17
**关联文档**: `7-BKFlow与外部应用对接泳道图-不区分租户.md`（单租户空间与外部应用对接）
**范围**: `ENABLE_MULTI_TENANT_MODE=True` 下的**全租户空间**（`tenant_mode="global"`）；`ENABLE_MULTI_TENANT_MODE=False` 时行为与现状完全一致。
**与 `7-...` 的区别**: 7 说明**单租户空间**与外部应用对接；本图说明**全租户空间**的创建、可见性、任务租户、插件与凭证口径。

![泳道图](./8-BKFlow全租户空间逻辑泳道图.svg)

> 术语：
> - **全租户空间**：`tenant_mode="global"` 且 `tenant_id="system"` 的空间（2026-12-16 修订，原为 `tenant_id=""`）。
> - **单租户空间**：`tenant_mode="single"` 的空间，行为不变。
> - **system 租户**：`tenant_id="system"`，平台级内置租户；只有它能创建全租户空间、任超管。
> - **其他租户**：如 `test` 租户；通过绑定的应用调 API，或通过平台签 token 后的 iframe 页面使用全租户空间。
> 读图方式：泳道是参与方，**纵轴自上而下是按时间发生的步骤**；箭头表示调用或动作方向，节点副标题写返回值或校验口径。

---

## 核心规则

| 维度 | 全租户空间口径 |
|---|---|
| 创建与归属 | **Web**：仅 system 租户用户在 bkflow Web 创建；**API**：仅 system 创建的全租户应用（`app.tenant_mode="global"`、`app.tenant_id=""`）可创建，system 单租户应用与其他租户应用不可创建全租户空间（A1 已确认，API 创建路径见 `9-BKFlow全租户空间逻辑泳道图-平台API创建对比方案.md`）；`tenant_mode="global"` 必须与 `tenant_id="system"` 同时成立（两个建空间序列化器都要做一致性校验）；**判断是否全租户只能用 `tenant_mode`，不能用 `tenant_id=="system"`**（system 租户也能建单租户空间）；创建者自动写入 `superusers`；空间绑定 `app_code` 应用 |
| 流程 | **可见** = system 租户创建的流程 + 当前请求租户创建的流程（列表新增「租户 id」列）；**写隔离** = 只能改本租户创建的流程，system 流程对其他租户只读 |
| 任务 | 创建任务可用模板 = **本租户模板或 system 模板**；**任务租户**：手动 = 发起用户租户，定时 = 流程创建者租户；**列表 / 详情 / 操作只限本租户任务**，跨租户任务一律拒绝 |
| 插件 | 口径 = **请求租户 + system**（编辑期与执行期统一）；需改 `for_space` 及其 6 个调用点，并把各租户数据纳入 `BK_PLUGIN_SYNC_TENANTS` |
| 凭证 | **仅空间管理员可读写**（加密入库、出参脱敏）；不额外开放请求租户只读 |
| 租户放宽范围 | 只放宽「空间归属」这一层（`tenant_mode="global"` 的空间）；缺租户 / 归属不一致一律拒绝、**不回退 system**；同租户不同空间仍隔离；插件 `code` 全局唯一 |
| 空间管理员 | 空间管理员名单配置不校验成员租户；全租户空间是「其他租户用户担任空间管理员」配置能生效的场景（需同步放宽 `TenantScopeMixin` / `tenant_space_ids` / `ensure_space_tenant` 对 global 空间的租户过滤） |

---

## 流程步骤

| 步骤 | 发起方 → 目标方 | 做什么 | 关键点 / 校验 |
|---|---|---|---|
| 1 | system 租户 · 空间管理员（Web）→ BKFlow | 创建全租户空间 | 仅 system 租户用户可建（空间租户 == 当前用户租户）；`tenant_mode="global"`、`tenant_id="system"`、绑定 `app_code`；创建者写入 `superusers` |
| 2 | system 租户 · 空间管理员（Web）→ BKFlow | 配置空间管理员、凭证、空间配置 | 凭证仅空间管理员可读写，入库加密、出参脱敏；空间租户固定为 `system` |
| 3 | 其他租户（平台 API）→ BKFlow | 调 `create_template` 建流程 | 流程租户 = 创建者租户（如 test）；流程可见 = system + 本租户；写：只能改本租户创建的流程；列表加「租户 id」列 |
| 4 | 其他租户（平台 API）→ BKFlow | 调 `create_task` 建任务 | 模板只能是本租户或 system；手动任务租户 = 发起用户租户；定时任务租户 = 流程创建者租户；任务列表 / 详情 / 操作只限本租户任务 |
| 5 | 其他租户（iframe）→ BKFlow 前端 / 接口 | 平台签 token 后查看 / 操作任务 | 平台调 `apply_token` / `apply_token_by_app` 签发 token（绑定 用户 + 资源 + 操作）；请求带 `Bkflow-TOKEN`，校验 token + 按请求租户过滤；只能访问被授权的具体资源；任务租户 ≠ 请求租户则拒绝 |
| 6 | BKFlow 执行引擎 → 插件服务 | 任务运行时调用插件 | 执行引擎按任务租户异步执行、结果回写任务；插件编辑期取「请求租户 + system」，执行期取「任务租户 + system」 |

---

## 已确认事项

### A1（已确认）：全租户空间的 API 创建入口只允许全租户应用

- **结论**：允许通过 API 创建全租户空间，但**仅限 system 在开发者中心创建的全租户应用**（`app.tenant_mode="global"`、`app.tenant_id=""`）。system 租户的单租户应用（`app.tenant_mode="single"`、`app.tenant_id="system"`）和其他租户的单租户应用都**不允许**通过 API 创建全租户空间。Web 创建入口仍保留给 system 租户个人用户。
- **API 创建校验口径**：
  1. 调用方必须是全租户应用：`request.app.tenant_mode == "global"`，不能只靠「请求租户 == system」判断（system 单租户应用的请求租户同样是 system）。
  2. 全租户应用必须通过请求头 `X-Bk-Tenant-Id: system` 指定本次请求租户；请求体 `tenant_mode="global"`、`tenant_id="system"`，且必须满足 `tenant_mode="global"` ⟺ `tenant_id="system"`。
  3. `tenant_mode="single"` 保持现有逻辑：所有租户的应用（含 system 的单租户应用）仍只能在本租户创建单租户空间。
  4. `superusers` / `creator`：当前默认取 `request.user.username`，请求体 `config` 可覆盖；需明确无已验证用户 / `creator` 为空时的拒绝规则，不回退 `system`。
  5. 同步更新 `api-resources.yml` 与 `apigw-docs.zip`（放开 `tenant_mode` 枚举并写清「仅全租户应用可建全租户空间」）。
- **现状**：当前代码未实现，`bkflow/apigw/serializers/space.py:40` 的 `tenant_mode` 仍只允许 `single`，`api-resources.yml` 枚举也只有 `[single]`；开发前仍保持仅 Web 创建。
- **API 创建路径泳道图**：`9-BKFlow全租户空间逻辑泳道图-平台API创建对比方案.md` / `.svg`。

---

## 待落地点 / 风险提醒

- **定时任务租户**：`PeriodicTriggerHandler.create / update`（`template/models.py:592,612`）与引擎兜底（`task/celery/tasks.py:303-309`）两处都要改为 `template.tenant_id`；D2 改为 `tenant_id="system"` 后漏改会**静默以 system 身份执行定时任务**，违反 R1。
- **任务租户兜底**：`creator` 为空时拒绝，不回退 system；Web 与 API 建任务各落点都要改为写入「发起方租户」而不是空间租户。
- **API 侧必须与 Web 同步改**：`check_apigw_space_tenant` 对 `tenant_mode="global"` 的空间放行租户等值校验（保留 app_code 校验）；`get_template_list` 返回 `tenant_id`；`get_task_list` 按任务租户过滤（服务端覆盖参数）；`apply_token_by_app` 在全租户空间是否限制只能为本请求租户用户签发待确认（A6）。
- **插件口径变更**：从「空间租户 + system」改为「请求租户 + system」，需改 `for_space` 及其 6 个调用点（`plugin_schema_service.py`、`plugin_detail.py`、`handlers.py`），并要求租户数据进入 `BK_PLUGIN_SYNC_TENANTS`。
- **跨租户空间管理员**：空间配置接口当前不校验成员租户，但 `TenantScopeMixin` / `tenant_space_ids` / `ensure_space_tenant` 仍按 `tenant_id == 请求租户` 过滤，需对 `global` 空间放开才能让跨租户管理员配置生效；同时前端成员搜索按当前登录用户租户查询，跨租户成员需要前端支持。
- **接口变更同步**：任何网关接口变更都必须同步 `api-resources.yml` 与 `apigw-docs.zip`。

![](C:\Users\12202\AppData\Roaming\Typora\typora-user-images\image-20261217171409060.png)
