# OpenAI Codex CLI MCP（Model Context Protocol）仕様

最終更新: 2026-05-28

---

## 1. 概要

MCP（Model Context Protocol）は、外部ツールやサービスを Codex CLI に統合するためのプロトコル。MCP サーバーを登録することで、Codex エージェントがビルトインツール以外の機能にアクセスできるようになる。

設定は `config.toml` の `[mcp_servers]` セクションに記述し、CLI と IDE 拡張で共有される。

> 公式ドキュメント: [MCP](https://developers.openai.com/codex/mcp)

---

## 2. サポートされるトランスポート

### 2.1 STDIO（ローカルプロセス）

ローカルでプロセスを起動し、標準入出力で通信する方式。

```toml
[mcp_servers.context7]
command = "npx"
args = ["-y", "@upstash/context7-mcp"]

[mcp_servers.context7.env]
MY_ENV_VAR = "MY_ENV_VALUE"
```

### 2.2 Streamable HTTP（リモートアクセス）

HTTP エンドポイントに接続する方式。Bearer トークン認証や OAuth をサポート。

```toml
[mcp_servers.figma]
url = "https://mcp.figma.com/mcp"
bearer_token_env_var = "FIGMA_OAUTH_TOKEN"
http_headers = { "X-Figma-Region" = "us-east-1" }
```

---

## 3. サーバー登録

### 3.1 config.toml による登録

#### STDIO サーバー

```toml
[mcp_servers.<サーバー名>]
command = "コマンド名"
args = ["引数1", "引数2"]
# cwd = "/path/to/working/dir"    # 作業ディレクトリ（任意）

[mcp_servers.<サーバー名>.env]
API_KEY = "your-key"
```

#### HTTP サーバー

```toml
[mcp_servers.<サーバー名>]
url = "https://example.com/mcp"
bearer_token_env_var = "ENV_VAR_NAME"       # 環境変数からトークン取得

# 静的 HTTP ヘッダー
http_headers = { "X-Custom-Header" = "value" }

# 環境変数から取得する HTTP ヘッダー
env_http_headers = { "Authorization" = "AUTH_TOKEN_ENV" }
```

### 3.2 CLI コマンドによる登録

```bash
# STDIO サーバーの追加
codex mcp add my-server -- npx -y @example/mcp-server

# HTTP サーバーの追加
codex mcp add my-remote-server --url https://example.com/mcp

# Streamable HTTP サーバーの OAuth options 指定（0.134.0）
codex mcp add my-oauth-server --url https://example.com/mcp \
  --oauth-scopes "read,write" --oauth-callback-port 8765
```

**0.134.0 追加**:

- **per-server environment targeting**: `mcp servers` を明示的な環境にルーティング
- **streamable HTTP MCP の OAuth options**: `codex mcp add` 経由で OAuth scope / callback 設定を指定可能
- **`readOnlyHint` 付きツールの並列実行**: ツールが `readOnlyHint` annotation を持つ場合、Codex は MCP 呼び出しを並列実行する
- **connector tool schemas**: ローカル `$ref` / `$defs` を保持。過大スキーマは best-effort で圧縮してから公開

### 3.3 オプションパラメータ

| パラメータ | デフォルト | 説明 |
|-----------|-----------|------|
| `startup_timeout_sec` | `10` | サーバー起動タイムアウト（秒） |
| `tool_timeout_sec` | `60` | ツール呼び出しタイムアウト（秒） |
| `enabled` | `true` | サーバーの有効/無効 |
| `required` | `false` | `true` の場合、サーバー起動失敗時に Codex も起動失敗 |
| `enabled_tools` | 全ツール | 使用可能なツールのホワイトリスト |
| `disabled_tools` | なし | 無効化するツールのブラックリスト |
| `mcp_oauth_callback_port` | 自動 | OAuth コールバックポート |
| `mcp_oauth_callback_url` | 自動 | OAuth コールバック URL |
| `output_token_limit` | なし | **ツール単位**の出力トークン上限（0.152.0+）。セッション再開をまたいでも truncation が一貫する。**2027-01-01 巡回で配置を確認**: `mcp_servers.<id>.tools.<name>.output_token_limit` として公式リファレンスに収載済み（正の整数。標準の 20% シリアライズ余裕分の前。そのツールについてモデル既定の出力打ち切り予算を上書きする） |
| `default_tools_approval_mode` | なし | **2027-01-01 巡回で新規収載。このサーバーのツール既定の承認挙動**。`auto` / `prompt` / `writes` / `approve` の4値。**`writes` は「read-only と宣言されていないツールだけプロンプトを出す」** という意味で、MCP の `readOnlyHint` に依存する |
| `tools.<name>.approval_mode` | なし | **2027-01-01 巡回で新規収載。ツール単位の承認挙動の上書き**（上記4値） |
| `startup_readiness` | なし | **2027-01-01 巡回で新規収載。`"catalog"` を設定すると、有効なツールカタログのキャッシュがあれば起動要件を満たしたと見なす**（オプションの stdio サーバーの遅延起動に関係）。**ツール呼び出し自体は生きた接続を必要とする**点に注意 |

> **【2027-01-01 巡回で新規収載。承認の粒度は4層あり、Claude の `permissions` に構造が対応する】** Codex の承認挙動は **①全体既定（`apps._default.default_tools_approval_mode`）→ ②アプリ／サーバー単位（`apps.<id>` / `mcp_servers.<id>` / `plugins.<plugin>.mcp_servers.<server>` の `default_tools_approval_mode`）→ ③ツール単位（`tools.<name>.approval_mode`）** の順に細かくなる。さらに **MCP のヒントに基づく一括制御**として `destructive_enabled`（`destructive_hint = true` のツールを許可／拒否）と `open_world_enabled`（`open_world_hint = true` のツール）があり、`_default` とアプリ単位の両方に書ける。
>
> **ハーネス設計への含意**: **Claude Code の `permissions.allow` / `deny` に構造が対応するのはこちら**であって、`sandbox_mode` ではない。とくに `mcp__<server>__<tool>` 単位で `deny` を書く Claude 側の運用は、Codex では **②＋③の組み合わせ**に写る。`writes` モードは Claude 側に直接の対応物がなく、**サーバーが `readOnlyHint` を正しく付けているかに安全性が依存する**ため、信頼できないサーバーに対して `writes` を既定にしないこと。

> **サーバー名の使用可能文字（0.152.0+）**: `mcp_servers.<サーバー名>` の名前に `:` `@` `/` `.` を使えるようになり、`@scope/pkg` のようなパッケージ形式の名前を CLI コマンド・認証まわり全体で扱える。

### 3.4 設定ファイルの配置

| スコープ | パス | 用途 |
|---------|------|------|
| グローバル | `~/.codex/config.toml` | 全プロジェクト共通の MCP サーバー |
| プロジェクト | `.codex/config.toml` | プロジェクト固有の MCP サーバー（信頼済みプロジェクトのみ） |

---

## 4. MCP サーバー管理コマンド

```bash
# サーバー一覧
codex mcp list
codex mcp list --json

# サーバー情報の取得
codex mcp get <name>
codex mcp get <name> --json

# サーバーの追加
codex mcp add <name> -- <command> [args...]
codex mcp add <name> --url <https://...>

# OAuth ログイン（HTTP サーバー向け）
codex mcp login <name> --scopes <scope1,scope2>

# OAuth ログアウト
codex mcp logout <name>

# サーバーの削除
codex mcp remove <name>
```

TUI 内では `/mcp` スラッシュコマンドで設定済みサーバーとツール一覧を確認可能。

---

## 5. MCP サーバーモード（`codex mcp-server` は 0.149.1 で非推奨）

Codex 自体を MCP サーバーとして起動し、他のエージェントから利用する方式。

```bash
codex mcp-server   # 0.149.1 (2026-08-24) で非推奨
```

**非推奨**: 2026-08-24 の公式 changelog で `codex mcp-server` は非推奨となった。移行先は用途によって 2 つある。

### 5.1 移行先 A: Codex app server（プロダクト組み込み向け）

```bash
codex app-server                              # stdio（既定、改行区切り JSON）
codex app-server --listen ws://127.0.0.1:4500 # WebSocket
codex app-server --listen unix://<path>       # Unix ソケット
```

- プロトコルは **JSON-RPC 2.0**（双方向。`method` / `params` / `id`、応答は `result` または `error`）
- 主なメソッド: `thread/start`・`thread/resume`・`thread/fork`・`thread/list`・`thread/archive`、`turn/start`・`turn/steer`・`turn/interrupt`、`model/list`、`command/exec`、`fs/readFile`・`fs/writeFile`
- MCP と違い、認証・会話履歴・承認フロー・ストリーミングされるエージェントイベントまで扱える。自前プロダクトへの深い組み込みが想定用途
- **認証ガイダンス（2026-10 に公式ドキュメントへ追加）**: app-server 認証を使う既存のローカル/OSS アプリは継続利用可能だが、**Sign in with ChatGPT への移行が推奨**される（利用状況の可視性・制御向上のため）。**商用・ホスト型サービスでの app-server 認証は従来から不許可**で、その用途は Sign in with ChatGPT（パートナー waitlist あり）を使う
- 公式ドキュメントの例示モデルは `gpt-6.1-sol` に更新された。利用可能なモデル・reasoning effort はクライアントとアカウント次第のため、例をハードコードせず `model/list` の返却値を使うこと
- 公式: https://learn.chatgpt.com/docs/app-server

### 5.2 移行先 B: Codex plugin for Claude Code（Claude Code から使う場合）

Claude Code から Codex を呼びたいだけなら、公式プラグイン [openai/codex-plugin-cc](https://github.com/openai/codex-plugin-cc) を使うことが公式に推奨されている。app server を自前で叩く必要はない。

```bash
/plugin marketplace add openai/codex-plugin-cc
/plugin install codex@openai-codex
/reload-plugins
/codex:setup
```

提供されるもの:

| 種別 | 名前 | 用途 |
|------|------|------|
| コマンド | `/codex:review` | 通常の read-only な Codex レビュー（Codex 内の `/review` と同等品質） |
| コマンド | `/codex:adversarial-review` | 観点を指定できる敵対的レビュー |
| コマンド | `/codex:rescue` / `/codex:transfer` | Codex への作業委譲・セッション引き渡し |
| コマンド | `/codex:status` / `/codex:result` / `/codex:cancel` | バックグラウンドジョブの管理 |
| サブエージェント | `codex:codex-rescue` | `/agents` から利用可能 |

要件: ChatGPT サブスクリプション（Free 含む）または OpenAI API キー、Node.js 18.18 以上。使用量は Codex の利用上限に計上される。

> harness-harness の Claude⇔Codex クロスレビュー運用では、`--background` 実行（`/codex:review --background` → `/codex:status` → `/codex:result`）が Claude 側の作業をブロックせずレビューを回せるため有力。

---

## 6. Claude Code との主な違い

| 項目 | Codex CLI | Claude Code |
|------|-----------|-------------|
| **設定形式** | TOML（`config.toml` 内 `[mcp_servers]`） | JSON（`~/.claude/claude_desktop_config.json` 内 `mcpServers`） |
| **設定スコープ** | グローバル + プロジェクトレベル（`.codex/config.toml`）。IDE と CLI で設定共有 | グローバル設定のみ（`~/.claude/`）。プロジェクトレベルは `.mcp.json` で別管理 |
| **トランスポート** | STDIO + Streamable HTTP | STDIO + SSE（Server-Sent Events） |
| **認証** | Bearer トークン（環境変数）+ OAuth（`codex mcp login`） | 環境変数による API キー設定が主 |
| **ツールフィルタリング** | `enabled_tools` / `disabled_tools` で制御可能（サーバー設定エントリ内） | **ツール単位で制御可能だが口が違う**（**2027-01-02 巡回で訂正。従来「サーバー単位での有効/無効のみ」としていたのは誤り**）: `permissions.deny` / `ask` の `mcp__<server>__<tool>` ルール、`--allowedTools` / `--disallowedTools`、サブエージェントの `tools` / `disallowedTools`。v2.1.352+ は `mcp__<server>__<tool>(param:value)` でパラメータ単位まで絞れる |
| **タイムアウト設定** | `startup_timeout_sec` / `tool_timeout_sec` で個別設定（既定 60 秒） | **3層ある**（**2027-01-02 巡回で訂正。従来「設定なし（固定タイムアウト）」としていたのは誤り**）: サーバーエントリの `timeout`（ミリ秒、1000 以上。進捗報告中でも打ち切る）／ `MCP_TOOL_TIMEOUT`（サーバー横断。**未設定なら約 28 時間**）／ `CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT`（アイドル。既定 stdio 30 分・HTTP 系 5 分、`0` で無制限）。起動側は `MCP_TIMEOUT` |
| **CLI 管理** | `codex mcp add/remove/list/get` コマンド | 手動で JSON 編集、または `claude mcp add` |
| **サーバーモード** | `codex mcp-server` は 0.149.1 で**非推奨**。後継は `codex app-server`（JSON-RPC 2.0） | 非対応。Codex 側から Claude Code に入るには公式プラグイン [codex-plugin-cc](https://github.com/openai/codex-plugin-cc) を使う |
| **必須指定** | `required = true` でサーバー起動失敗時に CLI も失敗させる設定が可能 | 非対応 |

### 6.1 移行のポイント

Claude Code から Codex CLI に MCP 設定を移行する場合:

1. JSON 形式の `mcpServers` を TOML 形式の `[mcp_servers]` に変換
2. `command` / `args` はそのまま移行可能
3. `env` セクションも同様の構造で移行可能
4. SSE トランスポートを使用している場合は Streamable HTTP に対応しているか確認
5. プロジェクト固有の設定は `.codex/config.toml` に配置

> 公式ドキュメント: [MCP](https://developers.openai.com/codex/mcp)
