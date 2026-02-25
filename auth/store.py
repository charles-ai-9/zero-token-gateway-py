from __future__ import annotations
import json
import os
from pathlib import Path
from config.models import ProviderCredentials
from config.settings import settings


def _cred_path(provider: str) -> Path:
    p = Path(settings.state_dir) / "credentials" / f"{provider}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def save_credentials(provider: str, creds: ProviderCredentials) -> None:
    path = _cred_path(provider)
    path.write_text(creds.model_dump_json(indent=2), encoding="utf-8")


def load_credentials(provider: str) -> ProviderCredentials | None:
    path = _cred_path(provider)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return ProviderCredentials(**data)
    except Exception:
        return None


def credentials_exist(provider: str) -> bool:
    creds = load_credentials(provider)
    return creds is not None and (bool(creds.bearer) or bool(creds.session_id))

