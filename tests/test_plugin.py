"""Offline check of the plugin: Dify's SDK loads the manifest and every tool, and each tool turns an API response
into messages. No network: requests.request is replaced.   Run from the plugin directory:
    python tests/test_plugin.py        (needs `pip install -r requirements.txt`)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import requests  # noqa: E402
from dify_plugin import DifyPluginEnv  # noqa: E402
from dify_plugin.core.plugin_registration import PluginRegistration  # noqa: E402
from dify_plugin.errors.tool import ToolProviderCredentialValidationError  # noqa: E402

reg = PluginRegistration(DifyPluginEnv())
sent = []
USAGE = {"yen": 5, "balance_yen": 95}
REPLY = {
    "/v1/balance": {"balance_yen": 100, "next_expiry": None},
    "/v1/answer": {"id": "ans_1", "answer": "敷金は返還されます。", "sources": [{"title": "民法 第622条の2", "url": None}], "notice": None,
                   "lang": "ja", "disclaimer": "参考情報です。", "usage": USAGE},
    "/v1/search/statutes": {"hits": [{"law": "民法", "article": "622_2", "text": "賃貸人は…"}], "usage": USAGE},
    "/v1/search/cases": {"hits": [{"id": "最判H1", "text": "要旨", "date": "1989-01-01", "trial_type": "判決"}], "source": "裁判所", "usage": USAGE},
    "/v1/reiki/search": {"hits": [{"municipality": "世田谷区", "law_title": "世田谷区ポイ捨て防止条例", "article": "第3条", "caption": "（責務）",
                                    "text": "区民は…", "url": "https://example.jp/x"}], "usage": USAGE},
    "/v1/patent/search": {"hits": [{"id": "JP1B", "number": "特許第1号", "kind": "特許公報", "year": 2010, "subject": "装置", "abstract": "要約",
                                     "claim1": "請求項", "link": "https://example.jp/p", "status": {"label": "権利存続中", "as_of": "2026-11-01"}}],
                          "usage": USAGE, "disclaimer": "BETA", "source": "JPO"},
}


class R:
    def __init__(self, status, data):
        self.status_code, self._d = status, data

    def json(self):
        return self._d


def fake(method, url, json=None, timeout=None, headers=None):
    path = url.replace("https://api.x-law.jp", "")
    sent.append((method, path, json, headers))
    if headers["Authorization"] != "Bearer xlaw_sk_good":
        return R(401, {"error": {"code": "invalid_key", "message": "APIキーが正しくありません。"}})
    return R(200, REPLY[path])


requests.request = fake
n = 0


def ok(cond, what):
    global n
    n += 1
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        sys.exit(1)


prov = reg.get_tool_provider_cls("xlaw")
ok(prov is not None, "provider class found")
prov().validate_credentials({"api_key": "xlaw_sk_good"})
ok(sent[-1][:2] == ("GET", "/v1/balance"), "a good key is checked with the free balance call")
for bad in ({"api_key": "xlaw_sk_bad"}, {"api_key": ""}):
    try:
        prov().validate_credentials(bad)
        ok(False, "bad key rejected")
    except ToolProviderCredentialValidationError as e:
        ok(True, f"bad key rejected: {str(e)[:50]}")

CASES = [("ask_japanese_law", {"question": "敷金は返ってきますか", "mode": "deep", "lang": "auto"}, "/v1/answer",
          {"question": "敷金は返ってきますか", "mode": "deep", "lang": "", "model": "xlaw-jp"}, "敷金は返還されます。"),
         ("ask_japanese_law", {"question": "敷金は返ってきますか", "model": "xlaw-jp-4b", "lang": "en"}, "/v1/answer",
          {"question": "敷金は返ってきますか", "mode": "standard", "lang": "en", "model": "xlaw-jp-4b"}, "敷金は返還されます。"),
         ("search_statutes", {"query": "敷金", "k": 3}, "/v1/search/statutes", {"query": "敷金", "k": 3}, "【民法 第622_2条】"),
         ("search_cases", {"query": "敷金"}, "/v1/search/cases", {"query": "敷金", "k": 5}, "出典：裁判所"),
         ("search_local_ordinances", {"query": "ポイ捨て", "municipalities": "世田谷区、横浜市, ", "k": "50"}, "/v1/reiki/search",
          {"query": "ポイ捨て", "municipalities": ["世田谷区", "横浜市"], "k": 20}, "https://example.jp/x"),
         ("search_patents", {"query": "回転する刃を備えた草刈り装置", "year_from": 2010, "year_to": ""}, "/v1/patent/search",
          {"query": "回転する刃を備えた草刈り装置", "k": 5, "year_from": 2010, "year_to": None}, "権利存続中（2026-11-01時点）")]
for name, params, path, body, expect in CASES:
    cls = reg.get_tool_cls("xlaw", name)
    ok(cls is not None, f"{name}: class found")
    msgs = list(cls.from_credentials({"api_key": "xlaw_sk_good"}).invoke(tool_parameters=params))
    ok(sent[-1][1] == path and sent[-1][2] == body, f"{name}: request body {sent[-1][2]}")
    text = msgs[0].message.text
    ok(expect in text, f"{name}: text has {expect!r}")
    ok(msgs[1].message.json_object == REPLY[path], f"{name}: JSON passed through")
try:
    list(reg.get_tool_cls("xlaw", "search_patents").from_credentials({"api_key": "xlaw_sk_good"}).invoke(tool_parameters={"query": "短い"}))
    ok(False, "short patent query refused")
except ValueError:
    ok(True, "short patent query refused before any call")
try:
    list(reg.get_tool_cls("xlaw", "search_statutes").from_credentials({"api_key": "xlaw_sk_bad"}).invoke(tool_parameters={"query": "x"}))
    ok(False, "API error raised")
except Exception as e:
    ok("invalid_key" in str(e), f"API error raised: {str(e)[:60]}")
print(n, "checks passed")
