# X-Law Agent (Japanese law) for Dify

Give your Dify apps and agents access to Japanese law through the [X-Law Agent](https://x-law.jp) developer API.

| Tool | What it does | Price per call (JPY, tax included) |
|---|---|---|
| Ask about Japanese law | Answers a question with the provisions it relied on (Japanese, English, Chinese, Korean) | 10 (3 with the small X-Law JP 4B model) |
| Search Japanese statutes | Articles of current laws and regulations (e-Gov law data) | 5 |
| Search Japanese court cases | Holdings and summaries from the courts' website | 5 |
| Search Japanese municipal ordinances | Ordinances and rules (reiki) of local governments, optionally by municipality | 20 |
| Search Japanese patent documents (beta) | Patent gazettes issued roughly 2006-2020 | 30 |

Search results are the original Japanese text. Current prices: `GET https://api.x-law.jp/v1/pricing`.

The question tool can use X-Law JP (default) or X-Law JP 4B, a small open model (Apache 2.0,
[weights on Hugging Face](https://huggingface.co/X-LawJapan/xlaw-jp-4b)) that is faster and cheaper but less accurate.
To run X-Law JP 4B yourself, add it to Dify with the Ollama model provider
(`ollama pull hf.co/X-LawJapan/xlaw-jp-4b-GGUF:Q4_K_M`); it answers best when the statute search tools supply the relevant
articles.

## Setup

1. Sign in at https://x-law.jp, open the account page, turn on two-factor sign-in and create an API key
   (`xlaw_sk_...`). X-Law bills API use per call from a prepaid balance on x-law.jp, and only for calls that succeeded. This plugin itself handles no payments.
2. In Dify, install **X-Law Agent (Japanese law)** from the [Marketplace](https://marketplace.dify.ai/plugin/x-law/xlaw) (Plugins → Install → Marketplace) and paste the key under **X-Law API key**.
3. Add the tools to an Agent, Chatflow or Workflow.

## Template

`templates/japanese-law-qa-chatbot.yml` is a ready-made Chatflow: the user's question goes to **Ask about Japanese
law** and the answer comes back with its sources and the disclaimer. No LLM node, so no model provider is needed.
In Dify: Studio → Create → Import App, choose the file, then set your X-Law API key in the plugin.

## Connection requirements

The plugin makes outbound HTTPS requests to one host only, `api.x-law.jp` (port 443). No inbound connection, proxy
or other endpoint is needed. Authentication is the API key, sent as an `Authorization: Bearer` header.

## Notes

- Results are reference information, **not legal advice**. If you show an answer to your own users, tell them so (the
  `disclaimer` text in the JSON output can be shown as it is).
- An answer takes from a few seconds to tens of seconds; searches usually take 1-2 seconds.
- Limit: 60 calls per key per minute.
- The patent search returns facts from the gazettes only: no opinion on patentability, validity or infringement.

## Links

- API documentation, prices and terms (Japanese): https://x-law.jp/api.html
- OpenAPI description: https://x-law.jp/openapi.json
- MCP server: `https://api.x-law.jp/v1/mcp`
- Source: https://github.com/shinandrew/xlaw-dify-plugin
- Contact: info@x-law.jp (X-Law, Inc.)
