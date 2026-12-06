from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.xlaw_client import call, count, lines, year


class SearchPatentsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        key = self.runtime.credentials["api_key"]
        q = str(tool_parameters.get("query") or "").strip()
        if len(q) < 10:
            raise ValueError("query: describe the invention or the claim in sentences (10 characters or more)")
        r = call(key, "POST", "/v1/patent/search", {"query": q[:3000], "k": count(tool_parameters.get("k")),
                                                    "year_from": year(tool_parameters.get("year_from")),
                                                    "year_to": year(tool_parameters.get("year_to"))})
        text = lines(r.get("hits") or [], lambda h: (
            f"【{h.get('number')}（{h.get('kind')}、{h.get('year')}年）{h.get('subject')}】"
            + (f" {h['status'].get('label')}（{h['status'].get('as_of')}時点）" if h.get("status") else "")
            + f"\n要約：{h.get('abstract')}\n請求項1：{h.get('claim1')}\n{h.get('link')}"))
        yield self.create_text_message(text + f"\n\n{r.get('disclaimer', '')}\n出典：{r.get('source', '')}")
        yield self.create_json_message(r)
