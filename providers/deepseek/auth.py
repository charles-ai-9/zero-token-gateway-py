from __future__ import annotations
import time
from playwright.async_api import async_playwright
from config.models import ProviderCredentials
from auth.store import save_credentials


TARGET_URL = "https://chat.deepseek.com"
PROVIDER = "deepseek"


async def capture_credentials(on_progress=print) -> ProviderCredentials:
    """
    启动有头 Chrome，等待用户登录 DeepSeek，
    自动捕获 Bearer Token 和 Cookie，持久化保存。
    """
    captured_bearer: list[str] = []

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        user_agent = await page.evaluate("navigator.userAgent")

        async def intercept(route):
            headers = route.request.headers
            auth = headers.get("authorization", "")
            if auth.startswith("Bearer ") and not captured_bearer:
                captured_bearer.append(auth[7:])
            await route.continue_()

        await page.route("**/api/**", intercept)

        on_progress("Browser opened. Please login to DeepSeek...")
        await page.goto(TARGET_URL)

        await page.wait_for_function(
            "() => document.cookie.includes('sessionid') || document.cookie.length > 50",
            timeout=120_000,
        )

        cookies = await context.cookies()
        cookie_str = "; ".join(f"{c['name']}={c['value']}" for c in cookies)

        creds = ProviderCredentials(
            cookie=cookie_str,
            bearer=captured_bearer[0] if captured_bearer else "",
            user_agent=user_agent,
            captured_at=int(time.time()),
        )

        save_credentials(PROVIDER, creds)
        on_progress("DeepSeek credentials saved.")
        await browser.close()
        return creds

