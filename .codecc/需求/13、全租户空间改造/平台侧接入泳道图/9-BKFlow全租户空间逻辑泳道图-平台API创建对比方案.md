# BKFlow 全租户空间逻辑泳道图 —— 平台 API 创建对比方案

**编写时间**: 2026-12-17
**关联文档**:
- `8-BKFlow全租户空间逻辑泳道图.md`（Web 创建主流程与全租户空间规则）
- `7-BKFlow与外部应用对接泳道图-不区分租户.md`（单租户空间与外部应用对接）

> **定位**：本图是 A1 已确认后的 **API 创建路径方案**，用于与 `8-` 的 Web 创建路径做对比。
> **A1 已确认口径**：仅 **system 在开发者中心创建的全租户应用**（`app.tenant_mode="global"`、`app.tenant_id=""`）可通过 API 创建全租户空间；system 单租户应用与其他租户应用不可创建全租户空间。
> 除第 1 步创建路径外，第 2 步空间配置与第 3-6 步流程 / 任务 / token / 插件规则均与 `8-` 一致。
> **当前代码尚未实现**：`CreateSpaceSerializer` 的 `tenant_mode` 仍只允许 `single`，开发前仍按 `8-` 仅 Web 创建。

![泳道图](./9-BKFlow全租户空间逻辑泳道图-平台API创建对比方案.svg)

---

## 与 `8-` Web 创建路径的差异

| 维度 | `8-` Web 创建路径 | `9-` API 创建路径（A1 已确认） |
|---|---|---|
| 创建发起方 | system 租户个人用户（Web 空间管理员） | system 创建的全租户应用（`app.tenant_mode="global"`、`app.tenant_id=""`） |
| 创建入口 | Web 创建空间弹窗新增「全租户空间」入口 | 网关 `create_space` 接口 |
| 调用标识 | 登录身份 + 当前用户租户 == `system` | 全租户应用身份 + `app.tenant_mode == "global"` + `X-Bk-Tenant-Id: system` + 网关资源权限 |
| 现状支持 | 需放开 Web 序列化器 `tenant_mode` 并加一致性校验 | **当前不支持**：`CreateSpaceSerializer` 仅允许 `single`，`api-resources.yml` 的 `tenant_mode` 枚举仅 `[single]` |
| 调用方校验 | `SpaceViewSet.create` 校验用户租户一致，非超管需是 `app_code` 应用开发者 | 当前 `create_space` 只校验「空间租户 == 应用本次请求租户」；**必须新增 `app.tenant_mode == "global"` 校验**，不能只按请求租户 == `system` 判断 |
| 不可创建方 | — | system 单租户应用（`app.tenant_mode="single"`、`app.tenant_id="system"`）与其他租户应用 |
| 管理员来源 | 创建者自动写入 `superusers` | 默认取 `request.user.username`，请求体 `config` 可覆盖；无已验证用户 / `creator` 为空时需拒绝，不回退 `system` |
| 创建后步骤 | 配置空间管理员 / 凭证 → 其他租户建流程 / 任务 / token / 插件 | 与 `8-` 相同 |
| 网关文档 | 需同步 | 必须同步 `api-resources.yml` 与 `apigw-docs.zip` |

---

## A1 已确认后的实现要求

1. **调用方限制**：创建 `tenant_mode="global"` 空间时，检查 `request.app.tenant_mode == "global"`（全租户应用，system 在开发者中心创建，`app.tenant_id=""`）。system 租户的单租户应用（`app.tenant_mode="single"`、`app.tenant_id="system"`）也必须拒绝。
2. **租户口径**：全租户应用通过 `X-Bk-Tenant-Id: system` 指定本次请求租户；请求体 `tenant_mode="global"`、`tenant_id="system"`，并强制 `tenant_mode="global"` ⟺ `tenant_id="system"` 一致性校验。
3. **单租户空间不变**：`tenant_mode="single"` 保持现有逻辑，所有租户（含 system 的单租户应用）仍只能在本租户创建单租户空间。
4. **管理员归属**：明确 `superusers` 默认值、`config` 是否允许覆盖；无已验证用户 / `creator` 为空时拒绝，不回退 `system`。
5. **文档同步**：同步更新 `api-resources.yml`（放开 `tenant_mode` 枚举并写清「仅全租户应用可建全租户空间」）与 `apigw-docs.zip`。

---

## 风险说明

- `create_space` 当前 `userVerifiedRequired: false`，只依赖应用身份与网关资源权限。若只按「请求租户 == system」放行，system 租户下的单租户应用也会通过（其 `app.tenant_id="system"`），无法限制为「仅全租户应用」，因此必须以 `app.tenant_mode == "global"` 作为判断条件。
- `create_space` 默认把 `request.user.username` 写入 `superusers`，且请求体 `config` 可以覆盖；在没有已验证用户身份时，空间管理员归属不可控。
- `bkflow/apigw/serializers/space.py:40` 的 `CreateSpaceSerializer` 被 Web 建空间复用；放开 `global` 与增加校验时需要同时评估 Web 侧行为。

---

## 结论

A1 已确认：**仅全租户应用（`app.tenant_mode="global"`）可以通过 API 创建全租户空间**，按本方案补齐校验后落地；Web 创建入口仍保留给 system 租户个人用户。当前代码尚未实现，开发完成前保持 `8-` 现有行为（API 仅 `single`）。
