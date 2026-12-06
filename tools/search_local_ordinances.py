from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.xlaw_client import call, count, lines


class SearchLocalOrdinancesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        key = self.runtime.credentials["api_key"]
        q = str(tool_parameters.get("query") or "").strip()
        if not q:
            raise ValueError("query is required")
        raw = str(tool_parameters.get("municipalities") or "")
        munis = [m.strip() for m in raw.replace("、", ",").replace("，", ",").split(",") if m.strip()][:10]
        r = call(key, "POST", "/v1/reiki/search", {"query": q[:500], "municipalities": munis, "k": count(tool_parameters.get("k"))})
        yield self.create_text_message(lines(r.get("hits") or [], lambda h: (
            f"【{h.get('municipality')} {h.get('law_title')} {h.get('article')}{h.get('caption') or ''}】\n{h.get('text')}"
            + (f"\n{h['url']}" if h.get("url") else ""))))
        yield self.create_json_message(r)
