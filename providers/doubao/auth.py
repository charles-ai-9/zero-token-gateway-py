from __future__ import annotations
from rich.prompt import Prompt
from config.models import ProviderCredentials
from auth.store import save_credentials
import time

PROVIDER = "doubao"


def capture_credentials_manual(on_progress=print) -> ProviderCredentials:
    """
    豆包采用手动粘贴 Cookie 方式认证：
    用户在浏览器 F12 → Application → Cookies → doubao.com → 复制 sessionid
    """
    on_progress("Please open doubao.com in Chrome, press F12 → Application → Cookies → doubao.com")
    on_progress("Copy the value of 'sessionid' cookie.")

    session_id = Prompt.ask("Paste sessionid here").strip()
    if not session_id:
        raise ValueError("sessionid cannot be empty")

    creds = ProviderCredentials(
        session_id=session_id,
        captured_at=int(time.time()),
    )
    save_credentials(PROVIDER, creds)
    on_progress("Doubao credentials saved.")
    return creds

