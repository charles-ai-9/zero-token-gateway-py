from __future__ import annotations
import time
import json
from playwright.async_api import async_playwright
from config.models import ProviderCredentials
from auth.store import save_credentials
from browser.chrome import ChromeManager

PROVIDER = "claude"
CLAUDE_URL = "https://claude.ai"


async def capture_credentials_cdp(on_progress=print) -> ProviderCredentials:
    """
    连接已有的 Chrome 调试实例（需先运行 start-chrome-debug.sh），
    找到已登录的 claude.ai 标签页，提取 cookie，
    绕过 Cloudflare 的方式是直接在浏览器上下文中执行 fetch。
    """
    on_progress("Connecting to Chrome debug instance...")
    browser, context = await ChromeManager.connect_cdp()

    page = await ChromeManager.find_page_by_url(context, "claude.ai")
    if page is None:
        raise RuntimeError("No claude.ai tab found. Please open claude.ai in the debug Chrome instance.")

    cookies = await context.cookies()
    cookie_str = "; ".join(f"{c['name']}={c['value']}" for c in cookies if "claude.ai" in c.get("domain", ""))
    user_agent = await page.evaluate("navigator.userAgent")

    device_id = await page.evaluate("""
        () => {
            try {
                return window.__anthropic_device_id || 
                       localStorage.getItem('anthropic_device_id') || '';
            } catch(e) { return ''; }
        }
    """)

    creds = ProviderCredentials(
        cookie=cookie_str,
        user_agent=user_agent,
        captured_at=int(time.time()),
        extra={"device_id": device_id},
    )
    save_credentials(PROVIDER, creds)
    on_progress("Claude credentials saved.")
    await browser.close()
    return creds

