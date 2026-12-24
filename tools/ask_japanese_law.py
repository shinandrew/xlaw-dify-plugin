from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.xlaw_client import call


class AskJapaneseLawTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        key = self.runtime.credentials["api_key"]
        q = str(tool_parameters.get("question") or "").strip()
        if not q:
            raise ValueError("question is required")
        mode = "deep" if tool_parameters.get("mode") == "deep" else "standard"
        model = "xlaw-jp-4b" if tool_parameters.get("model") == "xlaw-jp-4b" else "xlaw-jp"
        lang = tool_parameters.get("lang") or ""   # "auto" = the question's own language
        r = call(key, "POST", "/v1/answer", {"question": q[:6000], "mode": mode, "lang": lang if lang in ("ja", "en", "zh", "ko") else "",
                                              "model": model},
                 timeout=280)
        src = "\n".join(f"- {s.get('title')}" + (f" {s['url']}" if s.get("url") else "") for s in (r.get("sources") or [])[:12])
        text = (r.get("answer", "") + (f"\n\n{r['notice']}" if r.get("notice") else "")
                + (f"\n\n参照した資料 / Sources:\n{src}" if src else "") + f"\n\n{r.get('disclaimer', '')} (X-Law Agent, https://x-law.jp)")
        yield self.create_text_message(text)
        yield self.create_json_message(r)
