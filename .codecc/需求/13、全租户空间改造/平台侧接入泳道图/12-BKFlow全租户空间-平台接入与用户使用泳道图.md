# BKFlow 全租户空间 · 平台接入与用户使用泳道图

**首期改造方案，尚未上线。** 本图沿用[单租户版泳道图](./11-BKFlow单租户空间-平台接入与用户使用泳道图.md)的三段布局，按[第 10 份正式方案](../../../docs/specs/2026-12-17-global-tenant-space-design.md)绘制。示例使用同一个全租户应用 A、同一个空间 G 和两个租户 `system`、`test`。

[打开矢量图](./12-BKFlow全租户空间-平台接入与用户使用泳道图.svg) · [查看高清 PNG](./12-BKFlow全租户空间-平台接入与用户使用泳道图.png)

![system 创建全租户空间并发布流程 S，test 用户可复制为 T 后编排，也可直接从 S 创建本租户任务 301](./12-BKFlow全租户空间-平台接入与用户使用泳道图.svg)

**读图提示**　只想运行公共流程 S 时，在第 02 段的列表里选中 S，直接进入第 03 段。需要修改、调试或设置自己的定时计划时，才需要先复制 S 得到 T。

## 01　平台、管理员与空间怎样关联

- **以 system 创建空间。** 开启多租户后，平台通过 `create_space` 建全租户空间。网关须确认应用 A 是全租户应用（`app.tenant_mode="global"`、`app.tenant_id=""`），且创建人是已验证的 system 用户。system 的单租户应用即使传入相同请求头也无法创建全租户空间。
- **空间归 system，绑定应用 A。** 创建请求带 `X-Bk-Tenant-Id: system`，请求体指定 `tenant_mode="global"`、`tenant_id="system"`。`app_code` 须与 A 一致。平台将响应中的 `data.space.id` 保存为 `space_id`。system 仍可按原逻辑创建单租户空间。
- **创建人是首位空间管理员。** BKFlow 将创建人写入 `superusers`。创建全租户空间时传入 `config.superusers` 会被拒绝。建成后，空间管理员在 BKFlow Web 中维护成员、配置和凭证，新增管理员仅限有效的 system 用户。平台自身的管理员角色不会自动获得该权限。

## 02　业务租户怎样使用流程

system 管理员发布公共流程 S。平台为 test 用户办理业务时，仍用应用 A 和空间 G，改用 `X-Bk-Tenant-Id: test`。平台校验用户业务权限，调用 `get_template_list` 并展示流程所属租户。BKFlow 校验应用绑定和请求租户，只返回 test 自有流程及 system 可共享的正式版。

| test 用户的目标 | 平台后端 | BKFlow 页面与权限 |
| --- | --- | --- |
| 查看公共流程 S | 按 S 的 ID 申请 `TEMPLATE + VIEW` | iframe 只读展示正式版，隐藏草稿和私有调试数据 |
| 修改公共流程的副本 | 用 `create_template` 复制 S，取得 T 的 ID，再为 T 申请 `TEMPLATE + EDIT` | 在 iframe 编辑和发布 T。T 归 test，S 保持不变 |
| 新建自己的流程 | 直接调用 `create_template`，为新流程申请编辑票据 | 新流程归 test，可按授权编排和发布 |
| 直接运行 S | 用 S 的 ID 调用 `create_task`，为新任务 301 申请 `TASK + OPERATE` | 打开任务页，点击「执行」后启动。无需复制 S 或获得 S 的编辑权限 |

图中由平台通过 `apply_token` 为已认证本人申请票据。应用 A 也可以用 `apply_token_by_app` 为经核实的同租户用户代申请。BKFlow 签发的票据绑定空间、请求租户、用户、资源和动作。iframe 请求携带登录态和 `Bkflow-TOKEN`。即使查看的是 system 的 S，test 用户的票据仍归 test。

## 03　任务由谁执行，谁能看结果

| 触发方式 | 使用的流程 | 任务与插件执行租户 | 任务结果可见范围 |
| --- | --- | --- | --- |
| test 手动发起任务 301 | system 的 S | test | 仅 test 内获授权者 |
| other 手动发起任务 302 | system 的 S | other | 仅 other 内获授权者 |
| S 自身的定时器触发任务 303 | system 的 S | system | 仅 system 内获授权者 |
| test 在副本 T 上设置定时器 | test 的 T | test | 仅 test 内获授权者 |

手动任务按已核实的发起人租户归属，定时任务按流程所属租户归属，子任务继承父任务租户。任务列表、详情、日志和操作都按任务自身归属隔离。即使 system 管理员发布了 S，也不能查看 test 的任务 301。





1
