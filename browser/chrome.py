from __future__ import annotations
import time
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from config.settings import settings


class ChromeManager:
    """管理 Chrome 实例：支持启动新实例或连接已有调试端口"""

    _browser: Browser | None = None
    _context: BrowserContext | None = None

    @classmethod
    async def launch_headed(cls) -> tuple[Browser, BrowserContext, Page]:
        pw = await async_playwright().start()
        browser = await pw.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        return browser, context, page

    @classmethod
    async def connect_cdp(cls) -> tuple[Browser, BrowserContext]:
        """连接到已运行的 Chrome 调试实例（用于 Claude Web 绕过 Cloudflare）"""
        ws_url = await _get_chrome_ws_url(
            f"http://127.0.0.1:{settings.chrome_debug_port}"
        )
        pw = await async_playwright().start()
        browser = await pw.chromium.connect_over_cdp(ws_url)
        context = browser.contexts()[0]
        return browser, context

    @classmethod
    async def find_page_by_url(cls, context: BrowserContext, url_fragment: str) -> Page | None:
        for page in context.pages:
            if url_fragment in page.url:
                return page
        return None


async def _get_chrome_ws_url(endpoint: str) -> str:
    import httpx
    async with httpx.AsyncClient() as client:
        for attempt in range(10):
            try:
                resp = await client.get(f"{endpoint}/json/version")
                data = resp.json()
                return data["webSocketDebuggerUrl"]
            except Exception:
                if attempt == 9:
                    raise RuntimeError(
                        f"Cannot connect to Chrome at {endpoint}. "
                        "Please run: ./scripts/start-chrome-debug.sh"
                    )
                time.sleep(1)
    raise RuntimeError("Unreachable")

