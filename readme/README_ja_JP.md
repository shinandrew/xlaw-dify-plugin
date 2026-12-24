# X-Law Agent（日本の法律）Dify プラグイン

Dify のアプリやエージェントから、[X-Law Agent](https://x-law.jp) の開発者向けAPIを通じて、日本の法令・判例・自治体の例規・特許公報を利用できます。

| ツール | できること | 1回あたり（税込） |
|---|---|---|
| 日本の法律について質問する | 質問に、根拠の条文つきで回答します（日本語・英語・中国語・韓国語） | 10円（小型モデル X-Law JP 4B は3円） |
| 法令を検索する | 現行の法令の条文（e-Gov 法令データ） | 5円 |
| 裁判例を検索する | 裁判所ウェブサイトの判示事項・裁判要旨 | 5円 |
| 自治体の例規を検索する | 自治体の条例・規則。自治体を指定できます | 20円 |
| 特許文献を検索する（BETA） | 概ね2006〜2020年発行の特許公報 | 30円 |

検索結果は日本語の原文です。最新の料金は `GET https://api.x-law.jp/v1/pricing` で確認できます。

質問ツールでは X-Law JP（既定）か、小型の公開モデル X-Law JP 4B（Apache 2.0、[Hugging Face で公開](https://huggingface.co/X-LawJapan/xlaw-jp-4b)）を選べます。4B は高速・低価格ですが精度は下がります。
4B を自分のマシンで動かす場合は、Dify の Ollama モデルプロバイダに追加してください（`ollama pull hf.co/X-LawJapan/xlaw-jp-4b-GGUF:Q4_K_M`）。法令検索ツールで関係する条文を渡すと、よりよく答えます。

## はじめかた

1. https://x-law.jp にログインし、マイページで二要素認証を設定して、APIキー（`xlaw_sk_...`）を発行します。料金は1回ごとにチャージ残高から支払われ、成功した呼び出しだけが課金されます。はじめてキーを発行すると、お試し用の残高が付きます（金額は[APIの説明ページ](https://x-law.jp/api.html)をご覧ください）。
2. Dify の [Marketplace](https://marketplace.dify.ai/plugin/x-law/xlaw) から **X-Law Agent (Japanese law)** をインストールし（プラグイン → インストール → Marketplace）、**X-Law APIキー** にキーを貼り付けます。
3. エージェント・チャットフロー・ワークフローにツールを追加します。

## テンプレート

`templates/japanese-law-qa-chatbot.yml` は、そのまま使えるチャットフローです。利用者の質問を「日本の法律について質問する」ツールに渡し、回答を参照した資料・注意書きつきで返します。LLM ノードを使わないので、モデルプロバイダーの設定は不要です。Dify の「スタジオ」→「作成」→「アプリをインポート」でファイルを選び、プラグインに X-Law APIキーを設定してください。

## ご注意

- 結果は参考情報であり、**法的助言ではありません**。回答を利用者に見せるときは、その旨を表示してください（JSON 出力の `disclaimer` をそのまま表示できます）。
- 回答は数秒から数十秒かかります。検索は通常1〜2秒です。
- 呼び出しの上限は、キー1つにつき1分あたり60回です。
- 特許検索は公報の記載のみを返します。特許性・有効性・侵害についての判断は含みません。

## リンク

- APIの説明・料金・ご利用条件：https://x-law.jp/api.html
- OpenAPI：https://x-law.jp/openapi.json
- MCP サーバー：`https://api.x-law.jp/v1/mcp`
- ソースコード：https://github.com/shinandrew/xlaw-dify-plugin
- お問い合わせ：info@x-law.jp（X-Law Inc.）
