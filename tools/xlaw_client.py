"""The HTTP side of every tool: one call to https://api.x-law.jp, errors as XLawError."""
from typing import Any

import requests

BASE = "https://api.x-law.jp"
UA = "xlaw-dify-plugin/0.1.0"
DOCS = "https://x-law.jp/api.html"


class XLawError(Exception):
    pass


def call(key: str, method: str, path: str, body: dict | None = None, timeout: int = 60) -> dict:
    try:
        r = requests.request(method, BASE + path, json=body, timeout=timeout,
                             headers={"Authorization": f"Bearer {key.strip()}", "User-Agent": UA})
    except requests.Timeout as e:
        raise XLawError("X-Law API: the request timed out. Please try again.") from e
    except requests.RequestException as e:
        raise XLawError(f"X-Law API: could not connect ({type(e).__name__}).") from e
    try:
        data = r.json()
    except ValueError:
        data = {}
    if r.status_code != 200:
        err = data.get("error") if isinstance(data, dict) else None
        if isinstance(err, dict):
            raise XLawError(f"X-Law API {r.status_code} {err.get('code')}: {err.get('message')} ({DOCS})")
        detail = data.get("detail") if isinstance(data, dict) else None
        raise XLawError(f"X-Law API {r.status_code}: {detail or 'request failed'} ({DOCS})")
    return data


def count(v: Any, default: int = 5) -> int:
    try:
        return max(1, min(int(v), 20))
    except (TypeError, ValueError):
        return default


def year(v: Any) -> int | None:
    try:
        y = int(v)
    except (TypeError, ValueError):
        return None
    return y if 1900 < y < 2200 else None


def lines(hits: list[dict], fmt) -> str:
    return "\n\n".join(fmt(h) for h in hits) or "該当する結果はありませんでした。 / No results."
