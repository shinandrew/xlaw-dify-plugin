# Privacy

This plugin connects Dify to the X-Law Agent developer API (`https://api.x-law.jp`), operated by X-Law, Inc. (Japan).

## What the plugin sends

When a tool runs, the plugin sends to `https://api.x-law.jp` over HTTPS:

- the text you pass to the tool (the question or search query, and the optional settings such as municipalities or years);
- your X-Law API key, in the `Authorization` header.

The plugin sends nothing else and contacts no other service. It stores nothing itself: the API key is kept by Dify as a
secret credential.

## What X-Law does with it

- Questions and queries are processed on X-Law's own servers by X-Law's own model. They are not sent to any external AI
  service and are not used to train models.
- For billing and abuse prevention X-Law records, per call: the time, the key used, the endpoint, the price and the
  response time, and the name of the calling software (for this plugin: `xlaw-dify-plugin`, without any
  information about you or your Dify workspace). Calls are charged to the account that owns the key.
- Please do not send more personal information than the task needs.

Full policy: https://x-law.jp/privacy.html — API terms: https://x-law.jp/api.html#terms — Contact: info@x-law.jp
