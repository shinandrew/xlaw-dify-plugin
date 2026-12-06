from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.xlaw_client import call, count, lines


class SearchCasesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        key = self.runtime.credentials["api_key"]
        q = str(tool_parameters.get("query") or "").strip()
        if not q:
            raise ValueError("query is required")
        r = call(key, "POST", "/v1/search/cases", {"query": q[:1000], "k": count(tool_parameters.get("k"))})
        text = lines(r.get("hits") or [], lambda h: f"【{h.get('id')}】\n{h.get('text')}")
        yield self.create_text_message(text + (f"\n\n出典：{r['source']}" if r.get("source") else ""))
        yield self.create_json_message(r)
