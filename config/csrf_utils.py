"""
CSRF_TRUSTED_ORIGINS 配置辅助函数
避免硬编码，从环境变量读取
"""
import os


def get_csrf_trusted_origins(default_origins=None):
    """
    从环境变量获取 CSRF_TRUSTED_ORIGINS 配置

    优先级:
    1. BKAPP_CSRF_TRUSTED_ORIGINS - 自定义环境变量（支持逗号分隔多个域名）
    2. BKPAAS_URL - PaaS 平台注入的应用访问地址
    3. default_origins - 默认值（本地开发使用）

    Returns:
        list: CSRF 可信来源列表
    """
    # 优先使用自定义环境变量
    custom_origins = os.getenv("BKAPP_CSRF_TRUSTED_ORIGINS", "").strip()

    if custom_origins:
        # 支持逗号分隔的多个域名
        origins = [origin.strip() for origin in custom_origins.split(",") if origin.strip()]
        return origins

    # 降级：使用 PaaS 平台变量
    bkpaas_url = os.getenv("BKPAAS_URL", "").strip()

    if bkpaas_url:
        # 自动生成 http 和 https 变体
        origins = [bkpaas_url]

        if bkpaas_url.startswith("https://"):
            http_url = bkpaas_url.replace("https://", "http://", 1)
            origins.append(http_url)
        elif bkpaas_url.startswith("http://"):
            https_url = bkpaas_url.replace("http://", "https://", 1)
            origins.append(https_url)

        return origins

    # 最后使用默认值
    return default_origins or []


# 示例用法
if __name__ == "__main__":
    # 测试不同场景
    test_cases = [
        ("", "", ["http://localhost:8000"]),  # 本地开发
        ("https://apps.paas3-dev.bktencent.com", "", None),  # 使用自定义变量
        ("", "https://apps.paas3.bktencent.com", None),  # 使用平台变量
    ]

    for custom, paas, default in test_cases:
        os.environ["BKAPP_CSRF_TRUSTED_ORIGINS"] = custom
        os.environ["BKPAAS_URL"] = paas

        result = get_csrf_trusted_origins(default)
        print(f"Custom: {custom or '(empty)'}")
        print(f"PaaS:   {paas or '(empty)'}")
        print(f"Result: {result}")
        print("-" * 50)
