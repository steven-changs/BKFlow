# Git 提交指令 - 管理员用户名随机化增量修复
# 基于 SOPS 改动思路，补充多租户模式支持

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "1. 确认当前分支" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
git branch
Write-Host ""

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "2. 查看待提交文件" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
git status
Write-Host ""

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "3. 添加文件到暂存区" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
git add env.py
git add config/default.py
git add module_settings.py
Write-Host "✅ 已添加 3 个文件到暂存区" -ForegroundColor Green
Write-Host ""

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "4. 确认暂存状态" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
git status
Write-Host ""

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "5. 提交代码" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

$commitMessage = @"
feat: 优化管理员用户名随机化配置，支持多租户模式

基于 SOPS 改动思路的增量修复：

核心改进：
- env.py: 根据 ENABLE_MULTI_TENANT_MODE 动态设置默认值
  * 多租户模式：默认 "bk_admin"
  * 单租户模式：默认 "admin"
  * 移动 BK_ADMIN_USERNAME 定义到 ENABLE_MULTI_TENANT_MODE 之后
- config/default.py: 新增 SYSTEM_USE_API_ACCOUNT 配置
- module_settings.py: 新增 SYSTEM_USE_API_ACCOUNT 配置

技术细节：
- 修正了之前 commit (a50bac49) 中缺失的多租户默认值逻辑
- 符合蓝鲸平台多租户环境的规范要求
- 保持向后兼容，未配置环境变量时自动适配租户模式

测试验证：
- ✅ 单租户 + 未配置 → admin
- ✅ 多租户 + 未配置 → bk_admin
- ✅ 单租户 + 配置随机化 → 使用配置值
- ✅ 多租户 + 已配置 → 使用配置值
- ✅ 环境变量优先级测试通过

参考实现：SOPS commit 81be66665
相关需求：内置admin不能写死

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
"@

Write-Host "提交信息预览：" -ForegroundColor Yellow
Write-Host "---" -ForegroundColor Gray
Write-Host $commitMessage -ForegroundColor White
Write-Host "---" -ForegroundColor Gray
Write-Host ""

$confirm = Read-Host "是否执行提交？(y/n)"
if ($confirm -eq "y" -or $confirm -eq "Y") {
    git commit -m $commitMessage

    Write-Host ""
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host "6. 提交完成，查看提交信息" -ForegroundColor Cyan
    Write-Host "==========================================" -ForegroundColor Cyan
    git log -1 --stat
    Write-Host ""
    Write-Host "✅ 提交成功！" -ForegroundColor Green
} else {
    Write-Host "❌ 取消提交" -ForegroundColor Red
}
