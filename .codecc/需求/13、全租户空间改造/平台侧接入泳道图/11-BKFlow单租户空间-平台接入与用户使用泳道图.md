# BKFlow 单租户空间 · 平台接入与用户使用泳道图

按当前仓库实现绘制。示例中，平台通过 API 创建单租户空间，开启流程版本管理，并在平台内用 iframe 展示 BKFlow 的流程画布和任务页。

[打开矢量图](./11-BKFlow单租户空间-平台接入与用户使用泳道图.svg) · [查看高清 PNG](./11-BKFlow单租户空间-平台接入与用户使用泳道图.png)

![平台绑定空间、管理员管理空间、普通用户编排流程和执行任务](./11-BKFlow单租户空间-平台接入与用户使用泳道图.svg)

## 平台、管理员与空间怎样关联

- **平台应用绑定空间。** 普通应用调用 `create_space` 时，BKFlow 将调用方的应用编码写入 `Space.app_code`。平台保存返回的 `data.space.id`，后续作为 `space_id` 调用 API。已有空间绑定了该应用时，平台可以直接使用该空间 ID。启用多租户后，请求租户需与空间租户一致。
- **平台指定空间管理员。** 建空间时可通过 `config.superusers` 传入管理员账号列表，覆盖默认的建空间用户。平台自己的管理员角色不会自动同步到 BKFlow。名单内人员可登录 BKFlow Web 管理该空间的配置、凭证和流程，无需为这些管理操作申请资源 Token。
- **普通用户从平台进入。** 平台负责业务权限和列表页，可以调用 `get_template_list`、`get_task_list` 取数。用户打开的是平台已嵌入的 BKFlow 详情页。已有流程或任务可直接从相应资源 ID 开始申请票据，跳过新建步骤。

## 用户在 iframe 里能做什么

| 用户操作 | 平台后端 | BKFlow 嵌入页 |
| --- | --- | --- |
| 编排流程 | 用 `template_id` 为用户申请 `TEMPLATE + EDIT` | 打开画布，编辑并发布流程 |
| 执行任务 | 以有正式版本的流程调用 `create_task`，再用 `task_id` 申请 `TASK + OPERATE` | 打开待启动任务，用户点击「执行」后启动并查看结果 |
| 仅查看 | 为对应模板或任务申请 `VIEW` | 查看被授权资源 |

图中由平台后端通过 `apply_token` 为网关认证的当前用户申请票据。已认证的应用也可以通过 `apply_token_by_app` 指定目标用户。BKFlow 校验后签发或复用票据。嵌入页调用 BKFlow 时携带登录态和 `Bkflow-TOKEN`，登录账号须与票据用户一致，所操作的空间、资源和动作也须在授权范围内。模板编辑权限不包含普通任务操作权限。

## 实现依据

- [API 创建空间与设置管理员](../../../bkflow/apigw/views/create_space.py#L51) · [Web 创建空间](../../../bkflow/space/views.py#L262) · [应用与空间校验](../../../bkflow/apigw/decorators.py#L97)
- [平台嵌入指南](../../../docs/guide/system_access.md#L6) · [iframe 页面初始化](../../../frontend/src/App.vue#L102) · [请求携带票据](../../../frontend/src/api/ajax.js#L24)
- [票据申请](../../../bkflow/apigw/views/apply_token.py#L51) · [用户与空间校验](../../../bkflow/permission/services.py#L133) · [模板编辑与发布](../../../bkflow/template/views/template.py#L497)
- [创建任务](../../../bkflow/apigw/views/create_task.py#L49) · [任务页发起执行](../../../frontend/src/views/task/TaskExecute/TaskOperation.vue#L1001)
