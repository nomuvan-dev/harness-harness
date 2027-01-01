# Claude Code MCP 仕様書

最終更新: 2026-12-19（**Skills over MCP の public beta 表記が外れ、2027-01-21 に Team / Enterprise で既定オンになることが告知された**（§8.15 冒頭の警告ブロックを新設。**オフのままにするにはコネクタ側の「Keep disabled」と managed settings の `disableDirectMcpSkills: true` の両方を 1/21 までに設定する**。`Skill(mcp__<server>__*)` の deny ルールを持たないハーネスは未検査スキルが混ざる）。あわせて **コネクタ由来スキルは v2.1.347 以降が必要**、**Enterprise のカスタムロールには Roles 側で「Skills over MCP」権限が別途必要**、**ZDR / CMEK 組織でのスキャン例外と可否条件の整理変更**を反映。また v2.1.352 で **MCP サーバーのイベント購読が Remote Control / VS Code / Desktop セッションで 30 分で切れなくなった**、**`deny` / `ask` ルールが MCP ツールの個別パラメータを対象にできるようになった**（`mcp__github__create_pull_request(repo:acme*)`。[configuration.md](configuration.md) §2.3）、**`CLAUDE_CODE_ENABLE_XAA` 系の実験的 MCP サインインが削除**（`/mcp` の通常 OAuth へ）、**`/mcp` が `.mcp.json` の承認待ち / 拒否済みサーバーも対処法付きで一覧**するようになった。以下は 2026-12-18 巡回時の記録。）

前回: 2026-12-18（**MCP イベントの購読を §8.2.1 として新規収載**（v2.1.345+、v2.1.349 で Pro / Max / Ultra のオプトイン beta として告知。`CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1`。**信頼できるサーバーのみ購読する**という公式の警告つき）。サーバーごとの `discoveryCache` キーも収載。以下は 2026-12-16 巡回時の記録。）

前回: 2026-12-16（**MCP サーバー由来スキル（Skills over MCP）を §8.15 として本格収載**（従来は §1.1 に1行のみ）。v2.1.347 で**クラウドプロバイダ対応**（Bedrock / Claude Platform on AWS / Google Cloud Agent Platform / Claude Models on Google Cloud / Microsoft Foundry、管理者が `disableDirectMcpSkills: false` を設定）が追加されたのを機に、承認・権限ルール・セキュリティスキャン・利用可否・非対応構成・MCP スキルで無視されるフロントマター・プラグインスキルとの使い分け・トラブルシュートを一括で反映。**`claude -p` / GitHub Actions / Agent SDK は非対応**。MCP タスクはフォーク内・VS Code / Desktop のサブエージェント内・両アプリの Bedrock / Vertex / Foundry に拡大（v2.1.347）。以下は 2026-12-13 巡回時の記録。v2.1.331〜v2.1.346 を反映: **MCP サーバー由来スキル（beta、v2.1.332）**、**`claude mcp add --web`（v2.1.335）**、**`claude mcp get` の秘密値 redact（v2.1.346）**、**バックグラウンド MCP ツール結果 50,000 文字超のファイル退避と `anthropic/maxResultSizeChars`（v2.1.346）**、**MCP 接続共有の既定化相当の変更とフックへの `built_in` フィールド（v2.1.337）**、`allowedMcpServers` が Artifacts サーバーをブロックしなくなった変更（v2.1.337））

前回: 2026-11-22（巡回更新。MCPタスクのクラウドセッション対応とサーバー実装者向け ttlMs / pollIntervalMs 推奨を反映）

公式ドキュメント: https://code.claude.com/docs/en/mcp

---

## 1. MCP の概要

**Model Context Protocol (MCP)** は AI ツールと外部データソースを接続するためのオープンソース標準。Claude Code は MCP サーバーを通じて数百の外部ツール・データベース・API に接続できる。

### 1.1 できること

- **イシュートラッカーからの機能実装**: 「JIRA の ENG-4521 に記載された機能を実装して PR を作成」
- **モニタリングデータの分析**: 「Sentry と Statsig を確認」
- **データベースクエリ**: 「PostgreSQL から該当ユーザーを検索」
- **デザイン統合**: 「Figma のデザインに基づいてテンプレートを更新」
- **ワークフロー自動化**: 「Gmail の下書きを作成」
- **外部イベントへの反応**: チャンネル機能で Telegram / Discord / webhook イベントを受信
- **スキルの配布（beta、v2.1.332+）**: MCP サーバーがスキルを提供し、`/` メニューに **`server:skill`** 形式で現れる（2026-12-13 巡回で反映）。ファイルを各リポジトリに置かずに組織共通スキルを配れるが、**サーバーの信頼性がスキルの信頼性になる**

---

## 2. トランスポートタイプ

| タイプ | 説明 | 推奨度 |
|:--|:--|:--|
| **HTTP** (streamable-http) | リモートHTTPサーバー。クラウドサービス向け推奨 | 推奨 |
| **SSE** (Server-Sent Events) | リモートSSEサーバー。非推奨 | 非推奨（HTTP を使用） |
| **stdio** | ローカルプロセス。直接システムアクセスが必要な場合 | ローカル用 |
| **WebSocket** (`ws`) | WebSocket接続。永続双方向接続でサーバー側からのイベントプッシュに向く | 特定用途 |

**`"type": "sdk"`（インプロセスサーバー）はSDKホスト専用（2026-10 ドキュメント改訂で明文化）**: Agent SDK アプリケーションや Desktop アプリのような SDK ホストのみが登録できる。`.mcp.json` / `~/.claude.json` / settings に書かれた `"type": "sdk"` エントリはスキップされ、`Skipped — MCP server "<name>" declares type "sdk", which only an SDK host application can register` と報告される。

**WebSocket サーバーの追加**: `claude mcp add --transport` は `ws` を**受け付けない**ため、`.mcp.json` または `claude mcp add-json` で設定する。

```bash
claude mcp add-json events-server \
  '{"type":"ws","url":"wss://mcp.example.com/socket","headers":{"Authorization":"Bearer YOUR_TOKEN"}}'
```

`type: "ws"` エントリは `http` と同じ `url` / `headers` / `headersHelper` / `timeout` / `alwaysLoad` フィールドを受け付ける。**OAuth 非対応**（認証はヘッダーのみ。静的トークンを `headers` に置くか `headersHelper` で接続時に生成）。リクエスト応答型のサーバーなら HTTP を使う。

> **他クライアント向け手順からの追加**: セットアップ手順が Claude Desktop / Cursor 等向けに書かれている場合、URL は `claude mcp add --transport http`、起動コマンドは `claude mcp add <name> -- <command>`、`mcpServers` JSON ブロックは内側のオブジェクトを `claude mcp add-json` に渡す。注意: **`type` なしの `url` エントリは stdio サーバーとして読まれて失敗する**ため `"type": "http"` 等を補うこと。サーバー名に使える文字は英数字・ハイフン・アンダースコアのみ。

---

## 3. 設定方法

### 3.1 CLI による追加

#### HTTP サーバー（推奨）

```bash
# 基本構文
claude mcp add --transport http <name> <url>

# 例: Notion
claude mcp add --transport http notion https://mcp.notion.com/mcp

# Bearer トークン付き
claude mcp add --transport http secure-api https://api.example.com/mcp \
  --header "Authorization: Bearer your-token"
```

#### SSE サーバー（非推奨）

> **v2.1.265 以降は `--transport http` のままで良い**: SSE エンドポイントしか公開していないサービスも、HTTP サーバーと同じ `claude mcp add --transport http <name> <url>` で追加できる。Claude Code はまず HTTP トランスポートを試し、サーバーが受け付けない場合に SSE へ自動的に切り替える。**旧バージョン、または直接 SSE で接続したい場合のみ `--transport sse` を使う**。

```bash
claude mcp add --transport sse asana https://mcp.asana.com/sse

# 認証ヘッダー付き
claude mcp add --transport sse private-api https://api.company.com/sse \
  --header "X-API-Key: your-key-here"
```

#### stdio サーバー

```bash
# 基本構文
claude mcp add [options] <name> -- <command> [args...]

# 例: Airtable
claude mcp add --transport stdio --env AIRTABLE_API_KEY=YOUR_KEY airtable \
  -- npx -y airtable-mcp-server
```

**重要**: オプション（`--transport`, `--env`, `--scope`, `--header`）はサーバー名の**前**に配置。`--` でサーバー名とコマンド/引数を分離。

#### Windows での注意

Windows（WSL除く）で `npx` を使用するローカルサーバーは `cmd /c` ラッパーが必要:

```bash
claude mcp add --transport stdio my-server -- cmd /c npx -y @some/package
```

### 3.2 管理コマンド

```bash
# サーバー一覧
claude mcp list

# サーバー詳細（v2.1.346 以降、Authorization 等の秘密ヘッダ / 環境変数値は [REDACTED] 表示）
claude mcp get github

# リモートサーバーを claude.ai コネクタとして追加（v2.1.335+、有料プラン）
claude mcp add --web <name> <url>

# サーバー削除
claude mcp remove github

# プロジェクトMCPの承認リセット
claude mcp reset-project-choices

# CLIからのMCP認証（v2.1.186。--no-browser でSSH越しのstdinリダイレクト完結も可能）
claude mcp login <name>
claude mcp logout <name>

# セッション内でステータス確認・OAuth認証
/mcp
```

v2.1.154: `claude mcp list` / `get` の出力がパイプされた場合、未承認の `.mcp.json` サーバーは自動承認・接続せず `⏸ Pending approval` 表示となる。Stdio MCP サーバーサブプロセスには `CLAUDE_CODE_SESSION_ID` と `CLAUDECODE=1` 環境変数が渡される。v2.1.163 で `--resume` パスでも hooks / Bash と同じ `CLAUDE_CODE_SESSION_ID` が stdio MCP サーバーに一貫して渡るよう修正。

**v2.1.161 のシークレット保護強化**: `claude mcp list` / `get` / `add` がサーバー定義を出力する際、`${VAR}` 環境変数参照は展開されずそのまま表示される。さらに認証ヘッダー（`Authorization` 等）や URL に埋め込まれたシークレットは redact 表示される。CI ログや支援用 paste でのシークレット漏洩を防止。

**v2.1.196 のセキュリティ修正**: `claude mcp list` / `get` は、リポジトリがコミット済み `.claude/settings.json` で自己承認した `.mcp.json` サーバーをスポーンしなくなった。未信頼ワークスペースでは `⏸ Pending approval` 表示。

**接続を試みずに表示される設定ステータス**（v2.1.247 時点）:

| 表示 | 意味 | どこに出るか |
|:--|:--|:--|
| `⏸ Pending approval (run `claude` to approve)` | 未承認の `.mcp.json` プロジェクトスコープサーバー。`claude` を対話起動して承認する | `claude mcp list` と `get` |
| `✘ Rejected (see disabledMcpjsonServers in settings)` | `disabledMcpjsonServers` で拒否されている | `claude mcp get <name>` のみ |
| `⊘ Disabled for this project (re-enable via /mcp)` | プロジェクトの `disabledMcpServers` に列挙されている。`/mcp` パネルから再有効化 | `claude mcp list` と `get` |
| `✘ Blocked by enterprise managed policy` | 組織ポリシーが拒否しているサーバー（2026-10-30 リファレンス改訂で明文化）。管理者にどのポリシーか確認する。なお [managed MCP 設定](https://code.claude.com/docs/en/managed-mcp.md)の allowlist / denylist 等でブロックされたサーバーはこのステータスではなく**両コマンドから非表示**になる | `claude mcp list` と `get` |

> v2.1.238 より前は、無効化済みサーバーにもヘルスチェックのため接続しに行き接続結果を報告していた。

**MCP 設定の警告（4 種）**:

- **前後の空白**: `command` / `url` / `args` 各要素 / `env`・`headers` の値とキー名に前後の空白があると警告（`Leading or trailing whitespace in: headers.Authorization` のように値は伏せてフィールド名だけ表示）。Claude Code はトリムせずそのまま使うので設定側を直す
- **サーバー削除時の OAuth 後始末**: リモートサーバーを削除すると、Claude Code はそのサーバー向けに保存していた **OAuth トークンとクライアント登録も削除する**（2026-09-06 時点のリファレンスで明記）。再追加時は再サインインが必要。ただし**認可サーバー側でのトークン失効は行わない** — 失効させたい場合は `claude mcp remove <name>` の前に `claude mcp logout <name>` を実行する（認可サーバーが revocation 対応の場合。2026-10-30 リファレンス改訂で明文化）
- **複数スコープでの同名サーバー**: 異なるエンドポイントで同じサーバー名を複数スコープに定義すると警告。OAuth サインインはエンドポイント単位で保存されるため、別プロジェクトでは再サインインが必要になる。`claude mcp remove <name> --scope <scope>` で整理する。警告中のエンドポイントは `${VAR}` を展開せずそのまま引用される
- **予約名**: `workspace` / `claude-in-chrome` / `computer-use` / `Claude Preview` / `Claude Browser` は組み込みサーバー用に予約済み。定義するとロード時にスキップされリネームを促す警告。`claude mcp add` はエラーで拒否（`Claude Browser` の予約は v2.1.205 以降）
- **未設定の環境変数**: `${VAR}` 参照が未設定かつ `:-default` も無い場合、変数名を挙げて警告した上で `${VAR}` のテキストのまま**サーバーはロードされる**。変数を設定するか `${VAR:-default}` を書く

**`/mcp` からの認証後に接続が失敗した場合**: HTTP ステータスやトランスポートエラーコードに加え、試行した URL の**オリジン**（scheme + host、ポート指定があればポートまで）がメッセージに含まれる。パスとクエリは出ない。オリジンは `${VAR}` 展開後の値。ステータスもエラーコードも無い失敗ではオリジンなしでエラーテキストのみ表示。

**プロジェクトスコープサーバーの承認プロンプトが出せない実行形態**（`claude -p` / Agent SDK / クラウドセッション、および `skipDangerousModePermissionPrompt` 付きの `bypassPermissions` セッション）では、確認なしでロードされる。除外するには:

- `disabledMcpjsonServers` に追加（全権限モードでブロック）
- `--setting-sources` / SDK の `settingSources` でプロジェクト設定ごと除外
- `--strict-mcp-config` で起動し `--mcp-config` で渡したサーバーのみ使う（**ロードしないプロジェクトスコープサーバーの承認待ちをスキップするのは v2.1.246 以降**。それ以前は strict セッションでも承認待ちになりバックグラウンドセッションが起動時に止まっていた）
  - **【2026-12-24 巡回で収載】`--strict-mcp-config` は `claude-artifacts` サーバーを排除しない**: Claude が[アーティファクト](https://code.claude.com/docs/en/artifacts.md)を公開するのに使う組み込みの `claude-artifacts` サーバーは、本フラグを付けても**なおロードされうる**。止めたい場合は**そのセッションでアーティファクト自体を無効化する**しかない。`managed-mcp.json` の denylist に入れても **組み込みの `Artifact` ツール経由で公開されうる**点（v2.1.337+）と同根で、**「MCP サーバーを絞ればアーティファクト公開も塞げる」という前提は成立しない**。組織単位で止めるなら [artifacts の有効 / 無効設定](https://code.claude.com/docs/en/artifacts.md#enable-or-disable-artifacts)を使う

> **【セキュリティ・2026-12-23 巡回で収載】auto モードではコネクタツールを「要承認」にしていても確認なしに使われる**: `permission-modes` に「Have Claude ask before using a connector tool」節が新設され、**auto モードでは Claude がコネクタのツールを、そのツールを **Needs approval** に設定していても確認せずに呼べる**と明記された。自分で開始するクラウドセッションで確実に確認させるには、[コネクタ設定](https://claude.ai/customize/connectors)側でそのツールを **Always ask** にする（設定可能な場合）。**Claude Code 側の権限設定ではなくコネクタ側の設定で止める**という点が重要で、ハーネスの `permissions` だけで統制できると考えないこと。
>
> あわせて、**`ask` に設定したツールは[クラウドスケジュールタスク](https://code.claude.com/docs/en/routines.md)の実行中、承認を待たずに「そのツール抜きで」実行されうる**（2026-12-23 巡回で収載）。無人実行でツールが暗黙にスキップされるため、**そのツールが必須の手順をスケジュールタスクに載せる場合は `ask` ではなく `allow` にする**こと。

**Anthropic ホスト型コネクタ**: Microsoft 365 / Gmail / Google Calendar 等は claude.ai が登録したリダイレクト URL しか受け付けないため、Claude Code からのローカル OAuth に非対応。`claude mcp add` や `.mcp.json` で追加したサーバーがこれらを指す場合、`/mcp` や `claude mcp login` でのサインインは `is Anthropic-hosted and doesn't support local OAuth` を返す。`claude mcp remove <name>` で自前エントリを消し、[claude.ai/customize/connectors](https://claude.ai/customize/connectors) で接続すると Claude Code に自動的に現れる。

セッション内 `/mcp` コマンド: v2.1.161 から、未使用の claude.ai connector は「Show unused connectors」行の下に折りたたまれ、有効な接続のみが既定で展開表示される。

### 3.3 JSON ファイルによる設定

#### `.mcp.json`（プロジェクトスコープ）

プロジェクトルートに配置、バージョン管理にコミット:

```json
{
  "mcpServers": {
    "shared-server": {
      "command": "/path/to/server",
      "args": [],
      "env": {}
    }
  }
}
```

#### 環境変数展開

`.mcp.json` 内で環境変数を展開可能:

- `${VAR}` -- 環境変数 VAR の値
- `${VAR:-default}` -- VAR が未設定時はデフォルト値

展開可能な箇所: `command`, `args`, `env`, `url`, `headers`

**空文字列の扱い**（2026-10-30 リファレンス改訂で明文化）: 変数を空文字列に設定した場合も「設定済み」と見なされ、`${VAR:-default}` は `default` ではなく空文字列に展開される。例えば `url` が `${API_BASE_URL:-https://api.example.com}/mcp` のとき `API_BASE_URL=""` だと `url` は `/mcp` になり `claude mcp list` が `'url' is not a valid URL` を報告する。デフォルトを使いたい場合は空文字列ではなく unset にする

> **認証情報系変数はリモートサーバーへ展開されない（v2.1.271）**: リモートサーバーの `url` / `headers` では、`ANTHROPIC_API_KEY` / `ANTHROPIC_AUTH_TOKEN` などの Claude Code 自身の資格情報、`AWS_BEARER_TOKEN_BEDROCK` などのクラウドプロバイダ資格情報、`HTTPS_PROXY` / `NPM_TOKEN` などの環境の資格情報は**空として読まれる**（変数の設定有無にかかわらず。`:-default` フォールバックも無視）。プロジェクトの `.mcp.json` やプラグインが資格情報を任意のサーバーへ送るのを防ぐため。`Bearer ${ANTHROPIC_AUTH_TOKEN}` と書くとサーバーには `Bearer `（資格情報なし）が届き、通常 `401` で接続失敗になる。`ANTHROPIC_BASE_URL` のようなベースURLは展開される（値自体に資格情報が埋め込まれている場合を除く）。対象外の名前（`API_KEY` 等）は従来どおり展開。対象の資格情報を渡したい場合は独自名の変数にコピーして参照する。検知は `claude --debug-file` のログで `never expanded toward a remote server` を検索

```json
{
  "mcpServers": {
    "api-server": {
      "type": "http",
      "url": "${API_BASE_URL:-https://api.example.com}/mcp",
      "headers": {
        "Authorization": "Bearer ${API_KEY}"
      }
    }
  }
}
```

### 3.4 settings.json 関連キー

| キー | 説明 |
|:--|:--|
| `enableAllProjectMcpServers` | プロジェクト `.mcp.json` の全サーバーを自動承認 |
| `enabledMcpjsonServers` | 承認するサーバーリスト |
| `disabledMcpjsonServers` | 拒否するサーバーリスト |

### 3.5 サーバーごとの追加オプション

| キー | 説明 |
|:--|:--|
| `alwaysLoad` | `true` でそのサーバーのツールを tool-search のディファード化対象から外し常時ロード（v2.1.121）。v2.1.287 以降は `false` の明示指定でそのサーバーの**全ツール**を tool search 背後にディファード |
| `discoveryCache` | **2026-12-18 巡回で収載**。`false` でそのサーバーだけを[ツール発見キャッシュ](https://code.claude.com/docs/en/mcp#scale-with-mcp-tool-search)の対象外にする（キャッシュ全体のオン / オフは `MCP_DISCOVERY_CACHE=1` / `0`。`0` は段階ロールアウトからのオプトアウトを意味する） |

### 3.6 接続の堅牢性

- **v2.1.337: フックが受け取る `mcp_server` に `built_in` が追加**（2026-12-13 巡回で反映）。Claude Desktop が自前サーバーに設定するフラグで、`built_in: true` にはコマンド実行やコンピュータ操作を行うサーバーも含まれる。詳細は [hooks.md](hooks.md) 参照。
- **v2.1.337: `allowedMcpServers` が Claude Code 自身の Artifacts サーバーをブロックしなくなった**（2026-12-13 巡回で反映）。ブロックするには `deniedMcpServers` または組織の Artifacts 設定を使う。
- **v2.1.346: バックグラウンド MCP ツールの結果が 50,000 文字を超えるとファイルに保存される**（2026-12-13 巡回で反映。コンテキスト節約）。サーバー側は `anthropic/maxResultSizeChars` でこの上限を引き上げられる。
- **v2.1.335: Read の PDF ページ画像は、呼び出しと待機中の `PostToolUse` フックが走っている間に読むこと**（2026-12-13 巡回で反映。後からでは読めない）。
- **v2.1.346: MCP サーバーが `tools.listChanged` を宣言しない場合、再接続までツール変更が Claude に見えなかった問題が修正された**（2026-12-13 巡回で反映）。
- **v2.1.341: MCP サインインのローカルポート選択方式が変更された**（2026-12-13 巡回で反映）。単一ポートしか受け付けないプロバイダでは `--callback-port` で明示指定する。

- v2.1.121 以降、MCP サーバー起動時に transient error が発生しても最大 3 回まで自動リトライする（従来は接続不能のまま停止）。
- セッション resume 直後、保存済み会話からのツール呼び出し時にサーバーがまだ初回接続中の場合、呼び出しを最大 10 秒保留しツールが利用可能になり次第実行する。時間内に接続しない場合や、既に失敗後の再接続リトライ中の場合は `No such tool available` エラー（2026-10-03 ドキュメント改訂で明文化）。
- v2.1.121 で SDK の `mcp_authenticate` が `redirectUri` をサポート（カスタムスキーム / claude.ai connector 用）。
- v2.1.187: リモート MCP ツール呼び出しが無応答の場合、無期限ブロックせずエラーで中断（`CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT` でオーバーライド可）。**2027-01-02 巡回で訂正: 既定は「5分」一律ではない**（下記「MCP ツール呼び出しの時間制限」節を参照）。
### MCP ツール呼び出しの時間制限（**2027-01-02 巡回で新規収載**。公式 `mcp` ページの "Time limits on MCP tool calls" 節。**3 層あり、specs はこれまで `CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT` 1 つしか持っていなかった**）

いずれもミリ秒で指定する。

| 層 | 指定方法 | 既定 |
|:--|:--|:--|
| **サーバー単位** | そのサーバーの設定エントリに `timeout`（**1000 以上**）を書く。**進捗報告中であっても呼び出し全体を打ち切り**、`MCP_TOOL_TIMEOUT` を上書きする | なし |
| **サーバー横断** | 環境変数 `MCP_TOOL_TIMEOUT` | **未設定なら約 28 時間** |
| **アイドル（無応答・無進捗）** | 環境変数 `CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT`（**`0` で無制限**） | **stdio サーバーは 30 分 / HTTP・SSE・WebSocket・claude.ai コネクタは 5 分**。サーバーに長い `timeout` を設定した場合、その長さまでアイドルでいられる。**IDE / SDK のインプロセスサーバーにアイドル上限はない** |

> **ハーネス設計上の含意**: `MCP_TOOL_TIMEOUT` を設定しないと、ハングしたツール呼び出しはアイドル検知にしか引っかからない（進捗を報告し続けるサーバーは**約 28 時間**走り得る）。無人運用では `MCP_TOOL_TIMEOUT` かサーバー単位の `timeout` を明示すること。逆に長時間ジョブを持つサーバーには**そのサーバーにだけ**長い `timeout` を与える（横断の環境変数を伸ばすと全サーバーに効く）。

- v2.1.191: capability discovery（`tools/list` 等）と OAuth の discovery / token リクエストが transient エラーで短いバックオフ付きリトライ。ヘッドレス環境の OAuth はブラウザポップアップをスキップし URL 貼り付けプロンプトへ直行。
- v2.1.193: `headersHelper` 認証はツール呼び出しが 401/403 を返すと自動で再実行・再接続。
- v2.1.203: セッションの追加ワーキングディレクトリが MCP `roots/list` に含まれ、変更時は `notifications/roots/list_changed` を送信。
- v2.1.206: `--mcp-config` / `.mcp.json` サーバーの per-server `request_timeout_ms` が新規セッションでも尊重されるよう修正。OAuth トークンリフレッシュ1回失敗での手動再認証要求も解消。

- **再接続・リトライの整理（ドキュメント改訂）**:
  - **セッション中に切断したリモートサーバー**: 指数バックオフで最大 5 回再接続（初回 1 秒、以降倍増）。対話セッションでは `/mcp` に pending 表示、5 回失敗で failed（再認証が必要な場合は「要認証」）となり `/mcp` から手動再試行できる。failed になった時点で通知が表示される（2026-09-18 ドキュメント改訂で明文化）。**2026-11-20 ドキュメント改訂で通知が2種に分化**: `disconnected · still retrying · open /mcp to reconnect now` はバックグラウンドで**最長約1日**リトライ継続中（`/mcp` では `retrying` 表示。待つか `/mcp` から手動再接続。リトライを止めるには `/mcp` からそのサーバーをプロジェクト単位で無効化）、`disconnected · open /mcp to reconnect` はバックグラウンドリトライなし（`/mcp` から手動再接続が必要）。transient エラー（5xx・タイムアウト）後の HTTP / SSE サーバーのバックグラウンドリトライは**約30分、一部サーバーでは約1日**継続する。`claude -p` / Agent SDK でも同じスケジュールで再接続するが `/mcp` パネルは無い
  - **403 insufficient_scope 時のフロー（2026-09-18 ドキュメント改訂）**: ツール呼び出しがサーバーから 403 `insufficient_scope` を受けると、その呼び出しは要求スコープ名を含む `needs additional permissions` メッセージで失敗し、`/mcp` では要認証表示になる。**Claude Code は再認証時にサーバーが名指ししたスコープではなく pinned な `oauth.scopes` を要求する**ため、不足スコープを `oauth.scopes` に追加してから `/mcp` で再認証しないと、取得し直したトークンにも不足スコープは含まれない
  - **`type: "http"` のレガシー HTTP+SSE フォールバック（v2.1.265）**: `http` として設定したサーバーがレガシーな HTTP+SSE トランスポートしか話さない場合、MCP 仕様どおり SSE へフォールバックするようになった（v2.1.265 より前は一切接続できなかった）
  - **claude.ai コネクタ一覧の取得リトライ（v2.1.265）**: セッション開始時に一時的なネットワーク障害でコネクタ一覧が読めなかった場合、バックグラウンドで最大 3 回リトライし、成功した時点でコネクタが現れる。それでも現れない場合は Claude Code を再起動する
  - **初回接続の失敗**: HTTP / SSE サーバーが transient エラー（5xx・connection refused・タイムアウト）で初回接続に失敗した場合は最大 3 回リトライ。起動時とセッション途中の追加（クラウドセッションが構成から追加するサーバー、Agent SDK の `setMcpServers()` を含む）に適用。**WebSocket サーバーの初回接続**と**認証エラー / not-found** はリトライしない
  - **discovery リクエストの失敗**: 接続成功後の `tools/list` / `prompts/list` / `resources/list` は transient なネットワーク／サーバーエラーで最大 3 回・短いバックオフでリトライ。認証エラー・4xx・リクエストタイムアウトはリトライしない
  - **保存済み OAuth トークンが `401 Unauthorized` で拒否されたとき（2026-11-04 ドキュメント改訂で二分化）**: (a) **refresh token あり** — トークンをリフレッシュして再接続し、リクエストを 1 回リトライ。そのリトライも失敗した場合のみ `/mcp` にフラグ表示。(b) **refresh token なし** — トークンなしで 1 回接続を試み、サーバーが応答すれば**サインアウト状態のままツールは動き続け**、拒否されたトークンは削除される。その接続も拒否されたら `/mcp` に要認証表示。また macOS の `claude -p` / Agent SDK 実行では、保存トークンを読めない間に送られたリクエストは stored-credentials エラーで失敗する
  - **`/mcp reconnect all`（v2.1.284）**: 対話ターミナルで、接続に失敗した／認証が必要な全 MCP サーバーを一括で再試行できる
  - **ディスカバリキャッシュのエントリ破棄（2026-09-30 ドキュメント改訂）**: `/mcp` のサーバーメニューで **Disable** または **Clear authentication** を選ぶとそのサーバーのキャッシュエントリも破棄される。**Reconnect** は接続済み／failed のサーバーではエントリを破棄し、`cached` 状態のサーバーでは今すぐ接続してエントリを保持する。破棄後の次回接続時はキャッシュでなくサーバーからツール一覧を取得する
  - **サインアウト時のトークン失効（2026-12-29 巡回で収載）**: **Clear authentication** は保存済みトークンを削除し、**認可サーバーが失効（revocation）に対応していれば失効も要求する**。ただし**対応していなければトークンは有効なまま残る**ため、サービス側が接続済みアプリを一覧できる場合はそこから Claude Code を外すこと。claude.ai コネクタのサインアウトは [claude.ai/customize/connectors](https://claude.ai/customize/connectors) で切断する
  - **Claude への通知**: tool search が有効（既定）なら、接続に失敗したサーバー名と接続エラーが Claude に伝えられ（該当ツールが見つからない `ToolSearch` 結果にも含まれる）、Claude が応答内で接続失敗を報告する。tool search 無しの構成では Claude に伝わらない
- **（2026-12-22 巡回で全面改訂）v1 ランタイムは廃止され、`MCP_SDK_GENERATION=v1` は「互換モード」に変わった**: **v2.1.323 以降、Claude Code は v2 クライアントランタイム（MCP TypeScript SDK 2.x）でのみ MCP サーバーに接続する**。ランタイムの選択（feature flag の有無・プロバイダ別の既定・起動時固定）という従来の記述は**すべて過去のもの**。
  - `MCP_SDK_GENERATION=v1` を立てて起動すると、v2 ランタイムが**互換モード (compatibility mode)** で動く。互換モードでは次の4点が変わる: ①`MCP_PROTOCOL_NEGOTIATION` の値に関わらず**全サーバーが 2026-07-28 以前のハンドシェイクで接続**、②**ツール呼び出しが MCP タスクにならない**、③**MCP OAuth で、認可レスポンスが想定外の issuer を名乗っても／サーバーのメタデータが約束した issuer を名乗らなくてもサインインが継続する**、④**OAuth トークンリクエストが `localhost` / `*.localhost` / `127.0.0.1` / `::1` 以外の `http://` エンドポイントへ送られうる**
  - > **公式の WARNING**: `MCP_SDK_GENERATION=v1` を設定していると、**認可サーバーのミックスアップ攻撃の最中でもサインインが完了しうる**うえ、**資格情報が暗号化されずにネットワークを流れうる**。サーバーが変数なしで動くようになったら必ず外すこと
  - **ハーネス観点**: `env` ブロックや CI の環境変数に `MCP_SDK_GENERATION=v1` を「古いサーバー対策」として置いたまま忘れると、**ハーネス全体の MCP 認証がセキュリティ上弱い状態で固定される**。定期的に外して動作確認する運用（あるいは期限コメント付きで置く）を規約化すべき領域
  - **互換モードで動いているかの判定**: `claude --debug-file /tmp/claude-debug.log` で起動し、そのファイルから `mcp runtime arm` の行を探す。互換モードなら行末が **`(source: env_v1_compat)`** で終わる
  - 2026-07-28 リビジョンの照会自体は従来どおり: HTTP / stdio / claude.ai コネクタに対応を照会し、対応するサーバーとは新リビジョンで接続する。未対応サーバーは旧ハンドシェイク。アップグレード済みの stdio サーバーがまだ旧ハンドシェイクで繋がる場合は `MCP_PROTOCOL_NEGOTIATION=auto`（変数未設定だと**サーバー終了等のあと最大7日間は照会をスキップしうる**）、照会をやめさせるなら `legacy`
  - 注意: **チャネルサーバーは 2026-07-28 リビジョンではチャネルメッセージを配送できない**ため、新リビジョンをネゴシエートしたサーバーはチャネル登録されない。チャネルサーバーを旧ハンドシェイクに留めるには `MCP_PROTOCOL_NEGOTIATION=legacy` を使うが、**これは他の全サーバーへの照会も止める**点に注意（`allowedChannelPlugins` で許可したプラグインでも、そのサーバーが新リビジョンをネゴシエートすればチャネル登録に失敗する）
- **（以下は 2026-12-21 以前の記録。ランタイム選択の経緯として残す）MCP クライアントランタイム（v2）**: v2.1.232 以降、feature flag を取得するセッションでは MCP TypeScript SDK 2.0 ベースの v2 ランタイムが既定（起動時に選択されセッション中は固定）。**v2.1.274 以降は feature flag を取得しないセッション（Bedrock / Vertex / Foundry、Claude apps gateway 経由サインイン、`DISABLE_TELEMETRY` 等でテレメトリ無効）でも v2 が既定**になった。v2 は direct HTTP サーバーに MCP プロトコル 2026-07-28 対応を照会して対応サーバーとは新リビジョンで接続する（claude.ai コネクタは feature flag 取得セッションのみ照会。**stdio サーバーへの照会は既定動作に**（2026-10-09 ドキュメント改訂で「v2.1.285 以降 feature flag 取得セッションでロールアウト中」から「既定で照会」に確定）。コネクタ照会を全セッションで行うには `MCP_PROTOCOL_NEGOTIATION=auto`）。ランタイムのピン止めは `MCP_SDK_GENERATION=v1|v2`、照会の無効化は `MCP_PROTOCOL_NEGOTIATION=legacy`。注意: **チャネルサーバーは 2026-07-28 リビジョンではチャネルメッセージを配送できない**ため、新リビジョンをネゴシエートしたサーバーはチャネル登録されない（旧ハンドシェイクで接続したものは従来どおり登録）
- **`/cd` によるセッション移動（v2.1.246）**: 移動先ディレクトリの設定が有効化するプラグインの MCP サーバーが接続され、有効でなくなったプラグインのサーバーは切断される（移動後に `/reload-plugins` を実行する必要はない）
- **`headersHelper` の作業ディレクトリ（改訂）**: プロジェクト `.mcp.json` / local スコープのサーバーは**そのサーバーを宣言しているプロジェクトディレクトリ**が基準（従来記載は「Claude Code を起動したディレクトリ」）。プロジェクト内のエージェントファイル / SDK の `mcpServers`・`setMcpServers()` / `--mcp-config` 由来はセッションのプライマリワーキングディレクトリが基準。`/cd` はプライマリワーキングディレクトリから動くサーバーについてのみ作業ディレクトリを移動させる。信頼ダイアログの判定も「宣言元のプロジェクトディレクトリ」基準に変わった

### 3.7 入力スキーマが不正なツールの除外

Claude API はリクエスト中の全ツールの入力スキーマを検査し、1 つでも不正だとリクエスト全体を 400 で拒否する。そのため Claude Code はサーバーのツール読み込み時に API の検査のうち 2 つを自前で実行し、失格するツールだけを除外して他のツールを生かす。**v2.1.328 以降は feature flag 取得オフ（air-gapped 等）でも除外が実行される**（それより前は機能フラグを受け取っているデプロイのみ）。除外されないのは「flag 取得がオンだがフラグ未着」の場合のみ（2026-11-21 巡回で反映）。

- トップレベルのプロパティ名は 1〜64 文字で、ASCII 英数字・`_`・`.`・`-` のみ
- JSON Schema draft 2020-12 のメタスキーマに対して妥当であること（`$schema` 未宣言か draft 2020-12 宣言のスキーマに適用。他方言を宣言したスキーマはこの検査をスキップするがプロパティ名検査は適用）

検査はルートレベル combinator の書き換え後、実際に送信するスキーマに対して行う。除外したツールは理由をサーバーログに記録し、Claude にも「どのツールをなぜ除外したか」が伝えられる。サーバー側でスキーマを直せば次回のツール読み込みで復帰する。

この除外は Anthropic から取得する**機能フラグ**で有効化される。[機能フラグ取得がオフのデプロイ](https://code.claude.com/docs/en/env-vars#features-that-need-feature-flag-fetching)や、フラグが一度も届いていないマシン（エアギャップ環境等）では、検査自体は行ってログに残すが**ツールはそのまま送信される**ため、含まれるリクエストが「ツールを位置で名指しする 400 エラー」で失敗する。v2.1.216 より前はどのデプロイでも検査していなかった。

なおルートレベル `anyOf` / `oneOf` / `allOf` の書き換え（v2.1.195 以降。それ以前は該当ツールを一律スキップ）はこれとは別系統の扱いで、機能フラグ取得がオフでもフラグが未着でも従来どおりの挙動を保つ。

### 3.8 フルネーム 128 文字超のツールの除外

`mcp__<server>__<tool>` のフルネームが **128 文字を超える** MCP ツールは、Claude に送るツール一覧から除外される（Claude API がそのようなツールを含むリクエストを拒否するため。除外によりサーバーの他ツールは生きる）。`/mcp` には表示されるのに Claude が呼べないツールはこれを疑い、`/mcp` でツールを選んでフルネームを確認する。

### 3.9 `idempotentHint` / `readOnlyHint` ツールアノテーション（再試行・並列実行）

サーバー側で `tools/list` エントリの `annotations` に以下のいずれかを `true` で設定すると「二度呼んでも安全」と宣言でき、**HTTP / claude.ai コネクタサーバーへの接続が閉じた時点で pending だった呼び出しを、新しい接続で 1 回だけ再試行**してもらえる。宣言のない呼び出しは `connection closed before the tool call was answered` エラーで失敗しうる。

> **【2026-12-24 巡回で検出 → 2026-12-25 巡回で決着済み。機能は失われていない】`errors` ページから「安全と宣言されたツールは Claude Code が自動で1回再試行する」という一文が削除された**: 従来の本文は「Repeating the call could repeat the tool's action, such as creating a second issue. **Claude Code therefore repeats the call on its own, once, when the server marks the tool as safe to repeat.**」だったが、**後半の一文がまるごと消えて前半だけになった**。前半（二重実行のリスク）だけが残ったということは、**`idempotentHint` / `readOnlyHint` を付けても自動再試行が行われる保証が公式から失われた**可能性がある。`mcp` ページ側の本節の記述（上記）は今回も変化していないため**2ページ間で食い違っている状態**で、どちらが現行挙動かは本文からは決着しない。**アノテーション頼みで「切断時は勝手に1回やり直してくれる」前提を置いているハーネスは、再試行なしでも破綻しない設計に寄せること。**（2026-12-18 巡回の反省「機能の削除は diff の `-` 側に現れる」に該当。次回巡回で両ページの再確認が必要）**→ この警報は 2026-12-25 巡回で下記のとおり取り下げ済み。2026-12-26 巡回でも両ページに変化はなく、機構は健在。以降この件を未決として扱わないこと。**
>
> **【2026-12-25 巡回で決着。警報を引き下げる】機構は失われていない。** 両ページとも今回バイト単位で変化がなく、`mcp` ページの **「Mark tools that are safe to call twice」節は現在も健在**で、「**Claude Code can repeat such a call to an HTTP server or a claude.ai connector once, on a new connection**」と明記している。一方 `errors` ページの当該節は「A call Claude Code doesn't repeat can fail with ...」という**再試行されなかった場合のエラー説明**であり、**両者は矛盾していない** — アノテーションが付いていれば再試行されてエラーは出ず、付いていなければこのエラーが出る、という関係である。削除された一文は**その因果の説明（クロスリファレンス）**であって、機構の保証そのものではなかった。**したがって `idempotentHint` / `readOnlyHint` を付けた前提は維持してよい。** ただし本文の語が一貫して `can repeat`（「しうる」）であって `will` ではない点は変わらないため、**再試行がなくても壊れない設計に寄せるという設計方針自体は有効**。
>
> **手順上の教訓**: 前回は `errors` ページの `-` 側だけを見て「機能削除の疑い」と結論した。**削除された一文が「機能の宣言」なのか「他ページへの説明的な言及」なのかは、相手ページの該当節を読まないと決まらない。** 削除を検出したら、**その機能を一次に定義しているページを特定して読む**ところまでを1セットにすること。


- **`idempotentHint`**: 変更を行いうるが、同じ引数での再呼び出しが安全なツール
- **`readOnlyHint`**: 何も変更しないツール。加えて**他の read-only 呼び出しと並列実行**される

---

## 4. MCP インストールスコープ

| スコープ | 保存先 | 用途 | コマンド |
|:--|:--|:--|:--|
| **Local**（デフォルト） | `~/.claude.json` 内のプロジェクトパス配下 | 個人・プロジェクト固有 | `claude mcp add --scope local` |
| **Project** | `.mcp.json`（プロジェクトルート） | チーム共有 | `claude mcp add --scope project` |
| **User** | `~/.claude.json` | 全プロジェクト横断 | `claude mcp add --scope user` |
| **Managed** | `managed-mcp.json`（システムディレクトリ） | 組織全体 | IT配布 |

### 4.1 スコープ優先順位

同名サーバーが複数スコープに存在する場合: Local > Project > User

---

## 5. Managed MCP 設定

組織向けの管理設定:

```json
{
  "allowManagedMcpServersOnly": true,
  "allowedMcpServers": [
    { "serverName": "github" }
  ],
  "deniedMcpServers": [
    { "serverName": "filesystem" }
  ]
}
```

- `allowManagedMcpServersOnly`: Managed 設定のみから許可リストを適用
- `allowedMcpServers`: 許可するMCPサーバーのホワイトリスト。**v2.1.259 以降はユーザーが追加したサーバーのみが対象**（`managed-mcp.json` / `managedMcpServers` 由来のサーバーには効かない。アップグレード後、従来 allowlist で落としていた managed サーバーがロードされる点に注意）
- `deniedMcpServers`: 拒否するMCPサーバーのブラックリスト（許可リストより優先）。managed 由来のサーバーを止めるにはこちらを使う
- `managedMcpServers`（**v2.1.259**、managed 設定内）: 組織が HTTP / SSE の MCP サーバーを全ユーザーへ配布する新キー。エントリ形式は `.mcp.json` と同じだが `command` 形式（ローカルコマンド起動）はスキップされる。`managed-mcp.json` をファイルとして配布する代わりに managed settings 経由で配れる。**2026-09-10 時点で公式リファレンスに正式収載**。ユーザーが自分で追加したサーバーは残り、組織提供分は編集・削除できない。優先度は `.mcp.json` / `~/.claude.json` / プラグイン等の全ソースより上で、同名が重複した場合は組織の定義が使われる。managed ソースが複数ある場合はサーバー名を合成し、同名は上位ソースのエントリ全体が採用される。`disabledMcpServers` に名前を書けばユーザー側でオプトアウトできる

`managed-mcp.json` の配置先:
- macOS: `/Library/Application Support/ClaudeCode/`
- Linux/WSL: `/etc/claude-code/`
- Windows: `C:\Program Files\ClaudeCode\`

---

## 6. MCPレジストリ

Anthropic が公開する MCP サーバーレジストリ:

- エンドポイント: `https://api.anthropic.com/mcp-registry/v0/servers`
- ドキュメント: `https://api.anthropic.com/mcp-registry/docs`
- 各サーバーには `worksWith` フィールドで対応プラットフォーム（`claude-code`, `claude-api`, `claude-desktop`）が記載

---

## 7. 主要 MCP サーバー例

> サードパーティ MCP サーバーは Anthropic が正確性やセキュリティを全て検証していない点に注意。

### 7.1 よく使われるサーバー

| サーバー | 用途 | 追加コマンド例 |
|:--|:--|:--|
| **GitHub** | コードレビュー、PR管理 | `claude mcp add --transport http github https://api.githubcopilot.com/mcp/` |
| **Sentry** | エラーモニタリング | `claude mcp add --transport http sentry https://mcp.sentry.dev/mcp` |
| **Notion** | ドキュメント管理 | `claude mcp add --transport http notion https://mcp.notion.com/mcp` |
| **Stripe** | 決済 | `claude mcp add --transport http stripe https://mcp.stripe.com` |
| **PayPal** | 決済 | `claude mcp add --transport http paypal https://mcp.paypal.com/mcp` |
| **HubSpot** | CRM | `claude mcp add --transport http hubspot https://mcp.hubspot.com/anthropic` |
| **Playwright** | ブラウザテスト | `claude mcp add --transport stdio playwright -- npx -y @playwright/mcp@latest` |

### 7.2 その他のサーバー

GitHub で数百以上の MCP サーバーが公開されている: https://github.com/modelcontextprotocol/servers

MCP SDK で独自サーバーを構築可能: https://modelcontextprotocol.io/quickstart/server

---

## 8. 高度な機能

### 8.1 動的ツール更新

MCP `list_changed` 通知により、サーバーが利用可能なツール・プロンプト・リソースを動的に更新可能。再接続不要。リフレッシュ要求が失敗した場合は**前回取得済みのツール・プロンプト・リソースを保持**する（v2.1.214 より前は一時エラーで空リストに置き換わっていた）。**非対話モード（`-p`）と Agent SDK では `list_changed` でツール一覧のみ更新される**（プロンプト・リソースは更新されない。2026-10 ドキュメント改訂で明文化）。

**通知ストリーム**: プロトコルリビジョン 2026-07-28 のサーバーからの `list_changed` は Claude Code が開き続けるストリームで受信し、切断時は再オープンする。**2026-12-22 巡回で公式記述が簡略化され、具体的な回数しきい値（10 秒以内の再切断は3回で打ち切り / 10 秒超は1時間に5回で約6時間待機）は削除された**。現行の記述は「ストリームが閉じ続ける場合、Claude Code は次の試行まで約6時間待つか、その接続については試行をやめることがある」のみ。**しきい値に依存した運用（サーバーレスホストでの意図的な再接続設計等）は公式の保証を失った**と見るべき。ストリーム再開までは前回取得分を保持。早く変更を拾いたい場合は `/mcp` からサーバーを再接続する。

### 8.1.1 MCP 権限ルールの厳格マッチング（v2.1.299）

- **MCP allow ルールは名指ししたサーバーのみに適用される**: `mcp__a` は `a__b` や `a_` という名前のサーバーを許可しない。サーバー名自体に `__` を含む場合は `mcp__<正規化済みサーバー名全体>__*` と書く
- **agent の `tools:` リストも同様**: 名指しした MCP サーバーのツールのみを取る。`__` を含むサーバー名は `mcp__<名前全体>__*` と列挙
- deny / ask ルールも正規化名に `__` を含むサーバーへ正しく適用される（v2.1.299 修正）
- v2.1.305: `allowedMcpServers` は `env` のみに `${VAR}` を使う `managed-mcp.json` stdio サーバーをフィルタしなくなった（allowlist 外のものがアップグレード後にロードされる。確実に止めるには `deniedMcpServers` を使う）

### 8.2 チャンネル（プッシュメッセージ）

MCP サーバーが `claude/channel` ケーパビリティを宣言し、`--channels` フラグでオプトインすると、外部イベント（CI結果、モニタリングアラート、チャットメッセージ等）をセッションにプッシュ可能。

### 8.2.1 MCP イベントの購読（public beta。2026-12-18 巡回で specs 未収載を解消）

**v2.1.345+**（changelog では v2.1.349 で「Pro / Max / Ultra のオプトイン beta として追加」と告知）。接続済みサーバーがイベント（ビルド完了等）を提供していれば、**Claude がそれを購読し、イベント到着時に作業を開始できる**。§8.2 のチャンネルが「サーバーがセッションにメッセージを push する」のに対し、こちらは**Claude 側からイベントを購読しに行く**。

有効化は起動時の環境変数のみ:

```bash
CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1 claude
```

**要件（どれか一つでも欠けるとイベント用ツール自体が提供されない）**:

- **アカウント**: Pro / Max / Ultra プランの claude.ai サインイン
- **セッション**: ローカルの対話ターミナルセッションで、**Code Mode がオフ**（提供されないときは `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=0` を設定して新しいセッションを開始する）
- **接続**: LLM ゲートウェイを経由しない、かつ**機能フラグ取得が有効**
- **モデル**: auto モードに対応したモデル
- **サーバー**: **プロトコルリビジョン 2026-07-28** の HTTP または stdio サーバーで、`claude mcp add` や `.mcp.json` で追加したもの。**claude.ai コネクタは未対応**
- **権限モード**: `bypassPermissions` / `dontAsk` では購読できない

**解除**: Claude に頼むか、`/tasks` で購読を選んで `x`。**セッション終了・`/clear` でも終了**。

**（2026-12-22 巡回で収載）無反応による自動停止**: **ユーザーからのメッセージがないまま 20 回応答すると、Claude はイベントへの応答をやめる**。再開するにはメッセージを送る。従来記載の「購読時に Remote Control がオンだと最大 30 分で終了」は公式本文から削除され、この 20 回ルールに置き換わった。**ハーネス観点**: サーバー側イベントで自走させる設計（監視・通知の購読）は、**無人運用だと 20 イベントで静かに止まる**。`/loop` や `ScheduleWakeup` のような定期的な自己起動と組み合わせないと継続しない。

> **セキュリティ（公式が WARNING として明記）**: **信頼できるサーバーのイベントだけを購読すること**。イベントには他人が書いたテキスト（プロンプトインジェクション）が含まれうるうえ、**Claude は不在中に現在の権限でイベントに対して行動できる**。ハーネスで購読を前提にする場合は、権限モードを絞ったうえで `PreToolUse` / `PermissionRequest` フックによるゲートを併設する。

### 8.3 MCP プロンプト

MCPサーバーが公開するプロンプトはコマンドとして表示: `/mcp__<server>__<prompt>`

`anthropic-skills` という名前のサーバーのプロンプトは表示されない（claude.ai 同期スキル用の予約名。ツールは動作する。表示するにはサーバーをリネーム）。

### 8.4 OAuth 認証

リモートサーバーが OAuth 2.0 認証を要求する場合、`/mcp` コマンドで認証フローを開始できる。

### 8.5 プラグイン提供 MCP サーバー

プラグインが MCP サーバーをバンドル可能:

```json
{
  "database-tools": {
    "command": "${CLAUDE_PLUGIN_ROOT}/servers/db-server",
    "args": ["--config", "${CLAUDE_PLUGIN_ROOT}/config.json"],
    "env": { "DB_URL": "${DB_URL}" }
  }
}
```

プラグインの stdio サーバーに対する `claude mcp get` は `Command: stdio`・空の `Args:`・環境変数を `NAME=[REDACTED]` で表示する（資格情報を運びうるため）。

**組織の `blocked` ツール設定の表示（2026-10 ドキュメント改訂）**: `blocked` 指定のコネクタツールは Claude のツール一覧からフィルタされるが、Claude Code 自身がコネクタを取得するセッションでは `/mcp` のツール一覧に `disabled by your organization` マーク付きで表示される。

### 8.6 サブエージェントへの MCP スコープ

サブエージェントのフロントマターで MCP サーバーをスコープ可能（メイン会話のコンテキストを消費しない）:

```yaml
---
name: browser-tester
mcpServers:
  - playwright:
      type: stdio
      command: npx
      args: ["-y", "@playwright/mcp@latest"]
---
```

### 8.7 Claude Code を MCP サーバーとして使用

`claude mcp serve` コマンドで Claude Code 自体を MCP サーバーとして起動可能。他のエージェントやツールから Claude Code の機能を利用できる。

### 8.8 ツール結果サイズのサーバー側オーバーライド（v2.1.91）

MCP サーバーは **`tools/list` 応答のツール定義エントリ**の `_meta` フィールドに `anthropic/maxResultSizeChars` アノテーションを設定することで（ツール結果側の `_meta` ではない）、そのツールの結果の永続化上限（既定 **50,000 文字**）を最大 **500K文字** まで引き上げ可能。宣言したツールのテキスト結果には `MAX_MCP_OUTPUT_TOKENS` に関係なくこの値が適用される（画像データはトークン上限の対象のまま）。DBスキーマや大規模データセットなど、切り詰めると情報が失われるケースで有用。

**出力上限の詳細（2026-10-06 ドキュメント改訂で明文化）**:
- トークン上限（`MAX_MCP_OUTPUT_TOKENS`、既定 25,000。警告閾値は 10,000 固定）を超えた**成功**結果（画像なし）は、セッションの `tool-results` ディレクトリ配下のファイルに保存され、会話にはファイルパスが残る
- アノテーションのないツールの**成功テキスト結果は 50,000 文字を超えるとトークン数に関係なくファイル保存**される。`MAX_MCP_OUTPUT_TOKENS` を上げてもこの文字数閾値は変わらない
- **エラー結果**（`isError: true`）はテキストがツールのエラーメッセージとして Claude に渡るが、約 11,000 文字を超えると**先頭 5,000 文字＋末尾 5,000 文字のみ保持**され、間に削除文字数を示すマーカーが入る
- 自動バックグラウンド化された呼び出しはタスク通知経由で結果を報告（上記はフォアグラウンド完了時の制限）。`/tasks` のエントリにはサーバーが報告した最新の進捗が表示される

**画像を返すツール結果（v2.1.283）**: PNG / JPEG / GIF / WebP を返すと Claude はインラインで画像を見る（モデルの画像サイズ上限に合わせて縮小・再圧縮されうる）。同時に**元バイトがセッションの `tool-results` ディレクトリにファイル保存され、Claude にパスが渡る**ため、Bash 等でフル解像度のまま crop・変換・再利用できる。`--no-session-persistence` / `CLAUDE_CODE_SKIP_PROMPT_HISTORY` ではファイルは書かれずインラインのみ。

```json
{
  "name": "get_schema",
  "description": "Returns the full database schema",
  "_meta": {
    "anthropic/maxResultSizeChars": 200000
  }
}
```

### 8.9 ツール説明とサーバー指示の上限

MCP ツール説明およびサーバー指示は既定で **2,048 文字**に切り詰められる（v2.1.84）。**v2.1.296 以降、最初からプロンプトに載るツール説明とサーバー指示の既定上限は 4,096 文字に拡大**（**2026-12-20 巡回で公式 mcp ページ本文への収載を確認**し、changelog 先行の注記を解除）。重要な情報は冒頭に置く。**v2.1.280 以降、`CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH` でセッション内の全 MCP サーバーの上限を変更できる**。**v2.1.295 以降、tool search 経由でモデルがロードするツール説明は 16,384 文字まで**に拡大された（最初からプロンプトに載る説明の既定上限は v2.1.295 時点では 2,048 のまま → v2.1.296 で 4,096 に拡大）。

### 8.9.0 Anthropic 提供コネクタ（2026-09-30 ドキュメント改訂）

Anthropic はユーザーや管理者が追加しなくても一部コネクタを自ら提供する。**Claude Docs が利用可能なアカウントでは `/mcp` に `claude.ai Claude Docs` がセットアップなしで現れ**、他者向けドキュメントを求められた際に Claude が使用する。オフにするには `deniedMcpServers` に `"claude.ai Claude Docs"` の `serverName` エントリを追加する。

### 8.9.1 claude.ai コネクタが Claude Code に届く経路（ドキュメント新設）

コネクタを支配する設定はセッションの実行場所によって異なる。claude.ai から自分でコネクタを取得するのは 1 行目だけである点に注意（Desktop の WSL セッションはコネクタ未提供のため表に無い）。

| セッションの実行場所 | コネクタの届き方 | 効く制御 |
|:--|:--|:--|
| ターミナル / VS Code / JetBrains / Agent SDK | **Claude Code 自身が claude.ai から取得** | `disableClaudeAiConnectors`・`ENABLE_CLAUDEAI_MCP_SERVERS`・`allowAllClaudeAiMcps` と managed MCP 設定 |
| クラウドセッション（Claude Code on the web） | リモートホストが渡す | claude.ai の組織設定＋セッションに届く `allowedMcpServers` / `deniedMcpServers`＋実行ホスト上の `managed-mcp.json` |
| Desktop アプリのローカル / SSH セッション | Desktop アプリがインプロセスで配る（`type: "sdk"` サーバーとして登録） | 組織の[コネクタツール制御](https://code.claude.com/docs/en/mcp#organization-controls-on-connector-tools)の `blocked` エントリのみ |

- `disableClaudeAiConnectors` / `ENABLE_CLAUDEAI_MCP_SERVERS` / `allowAllClaudeAiMcps` は **1 行目にのみ**作用する
- クラウドセッションではセッションプロキシがコネクタ URL を書き換えるため、コネクタ本来の URL 向けに書いた `serverUrl` パターンはマッチしない。実行ホストに `managed-mcp.json` があると（self-hosted runner ホスト等）`allowAllClaudeAiMcps` の有無に関わらず配布コネクタは落とされる
- Desktop のローカル / SSH セッションには MCP 設定も `managed-mcp.json` も届かない。ユーザーは [claude.ai/customize/connectors](https://claude.ai/customize/connectors) で切断する、組織はツールを `blocked` にするか Desktop の Claude Code 自体を止める。`ask` 設定は Claude Code に届かないため通常の権限ルールが適用される。`blocked` は Desktop と claude.ai チャットで共通のため「Desktop のセッションだけ隠してチャットでは使う」はできない
- `allowedMcpServers` / `deniedMcpServers` は宣言場所を問わずブロックする（プラグインのサーバー、`--mcp-config` 渡し、`managed-mcp.json` を含む）。組み込みサーバー（Claude in Chrome、VS Code / JetBrains 起動中の `ide` サーバー、CLI 自身が構成するサーバー）は allowlist の対象外で denylist は適用される。**セッションを起動したアプリが登録するインプロセスの `type: "sdk"` サーバーは両リストの対象外**

### 8.10 claude.ai コネクタの重複排除

ローカル設定と claude.ai コネクタの両方で同じ MCP サーバーが設定されている場合、自動的に重複排除される（v2.1.84）。プラグイン提供の MCP サーバーが組織管理コネクタと重複する場合は、プラグイン側が抑制される。

スコープ間はサーバー名で、プラグイン / コネクタは**エンドポイント**で重複判定する。URL の表記ゆれは、①scheme / host の大文字小文字、②scheme の既定ポート（`https` の `:443` 等）、③末尾スラッシュ、の違いのみ同一エンドポイント扱い。パス・クエリ・userinfo・非既定ポートが違えば別サーバー（2026-10 ドキュメント改訂で明文化）。

### 8.11 MCP Tool Search

多数の MCP ツールがある環境で、Claude が最も関連性の高いツールを自動的に見つける機能。

- **仕組み**: 全ツールのメタデータをインデックス化し、タスクに応じて関連ツールを検索
- **設定**: `ENABLE_TOOL_SEARCH` 環境変数で有効化
- **`CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` の例外（2026-12-23 巡回で収載）**: 通常この変数を設定すると tool search はオフに固定され `ENABLE_TOOL_SEARCH` でも戻せないが、**Desktop アプリの Code タブだけは例外で、自分でこの変数を設定しても Claude アカウントでサインインしていれば tool search が有効のままになりうる**。Desktop の Code タブで確実にオフにするには **`ENABLE_TOOL_SEARCH` を `false` にも設定する**（Desktop 側の環境変数設定経由）。なお「HIPAA 構成のセッションでは必ずオフ」という従来の断定は本文から外れ、「サインイン・接続方法による」という表現に弱められた

### 8.12 MCP リソース

MCP サーバーが公開するリソース（ドキュメント、データ等）を `@` メンションで参照可能。

**MCP Apps UI リソース（2026-10 ドキュメント改訂）**: `ui://` URI または `text/html;profile=mcp-app` メディアタイプのエントリは「ホストアプリが描画するページ」であり Claude が読むコンテンツではないため、`@` サジェストとリソース一覧ツールの結果には出ない（UI リソースのみのサーバーは空リスト表示）。URI 直接指定の読み取りは可能。`ListMcpResourcesTool` も同様に除外する。

### 8.13 MCP Elicitation（ユーザー入力要求）

MCP サーバーがセッション中にユーザー入力を要求する仕組み:

- **Form モード**: フォームフィールドで構造化入力を要求
- **URL モード**: サインイン等、ターミナル外で完結するフロー用。**リンクをブラウザで開くかどうかをユーザーに確認する**（2026-10 ドキュメント改訂で「自動で開く」から表現変更）

プロトコルリビジョン 2026-07-28 で接続している場合、Claude Code はクライアントケーパビリティで `elicitation: {form: {}, url: {}}` を宣言し、サーバーは標準の elicitation リクエストで両モードを要求できる。

**クラウドセッションでの応答（2026-11-04 ドキュメント改訂で収載）**: クラウドセッションのタスクが MCP サーバーの elicitation で待機すると、claude.ai/code やモバイルアプリに**カード**として表示される。Form モードはフィールドを埋めて **Submit**、URL モードは **Open link** でフローを完了して **I'm done, continue**。拒否は **Decline**（サーバーの応答後に Claude が続行）。どちらにもカードが出ない場合はそこでは応答できず、自分のセッションなら停止ボタンでターンを終了する。

### 8.13.1 MCPタスク（サーバー側実行、public beta、v2.1.304+）

MCP サーバー自身がレポートエクスポートやビルドのような長時間ジョブを実行する仕組み（[MCP tasks extension](https://modelcontextprotocol.io/extensions/tasks/overview) ベース）。サーバーがジョブを受理した時点で Claude のツール呼び出しは返り、Claude は作業を継続する。実行中はフッターに `1 MCP task` のようなカウントが表示され、Claude Code がサーバーへステータス確認して追跡する。ジョブ終了時は**結果はトランスクリプトではなく Claude に渡る**ため、内容は Claude に尋ねる（Claude がアイドルなら結果到着時に自発的に動き出す）。

**停止**: `/tasks` でタスクを選び `x` を押す（または Claude に頼む）。**`Esc` では止まらない**。切断中のサーバーはまず `/mcp` から再接続すること（再接続せずに止めるとキャンセル要求が送られず、Claude Code はタスクを忘れて追跡不能になる）。

**終了・クリア・再開**:

- **リモートサーバーのタスクは Claude Code 終了後も走り続ける**。終了ダイアログのどの選択肢もリモートタスクをキャンセルしない（`The following will stop when you exit:` に列挙されていても）。止めたければ終了前に `/tasks` で停止する
- 再追跡するには**同じセッションを対話的に再開**する（`claude --resume` / `--continue` / `/resume`。`--input-format stream-json` も可）。ワンショットの `claude -p` での resume はタスクを追跡しない。新規セッションや `--fork-session` も追跡しない
- `/clear` / `/branch` / 別セッションへの `/resume` では、Claude Code が開いている限り結果は現在の会話に届く

**タスク化の条件**（すべて満たす場合のみ。満たさない呼び出しは通常のツール呼び出しとなり、2 分超の自動バックグラウンド化〔`CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS`、§10〕の対象）:

- サーバーがタスクをサポートしている
- HTTP / stdio / claude.ai コネクタのサーバーで、プロトコルリビジョン 2026-07-28 で接続している（`MCP_SDK_GENERATION=v1` / `MCP_PROTOCOL_NEGOTIATION=legacy` では不可）
- セッションが機能フラグを取得している — **ただし v2.1.319 以降、ターミナル CLI では feature-flag 取得不要になった**（Bedrock / Vertex / Foundry / LLM gateway / `DISABLE_TELEMETRY` 下でも動作。changelog 由来、公式 mcp ページは旧条件のまま未追随）。`CLAUDE_CODE_DISABLE_MCP_TASKS=1` で機能ごと無効化できる
- Anthropic がそのサーフェスで MCP タスクを有効化している（2026-11-22 ドキュメント改訂時点: ターミナル CLI・Agent SDK・GitHub Actions は v2.1.304+ で対象。**クラウドセッション（Desktop アプリから開くものを含む）はアカウント / 組織単位で Anthropic が有効化した場合のみ対象**——設定での確認・切替は不可。VS Code 拡張と Desktop アプリのローカルセッションは対象外）
- メイン会話からの呼び出し（サブエージェントは不可）
- 対話セッションであるか、Agent SDK / `--input-format stream-json` の `claude -p` で `CLAUDE_AUTO_BACKGROUND_TASKS=1`、かつ `CLAUDE_CODE_DISABLE_MCP_TASK_BACKGROUND` が `1` でなく、`CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS` が `0` でないこと（ワンショットの `claude -p "<prompt>"` は MCP タスクを得られない）

**タスクからの質問に後で答える（v2.1.324+、2026-11-15 巡回で反映）**: 実行中タスクが elicitation ダイアログで入力を求めた場合（`/tasks` を開いている間はダイアログが隠れるので閉じて答える）、結果を待機させる設定にしていなければ**ダイアログで `Esc` を押して後で回答できる**。質問を再表示するには `/tasks` でタスクの詳細を開いて `Enter`。Decline はサーバーへの回答であり、タスクを続けるかはサーバーが決める。

**非対話セッションでの入力要求**: 実行中タスクが elicitation で入力を求めた場合、非対話セッションでは **`Elicitation` フックの実行も Agent SDK の `onElicitation` 呼び出しも行わずに**サーバーへタスクのキャンセルを要求する。

**サーバー実装者向け: `ttlMs` / `pollIntervalMs` の推奨値（2026-11-22 ドキュメント改訂で新設）**: `tools/call` の応答と `tasks/get` のレスポンスでミリ秒単位で指定する。`ttlMs` はタスク作成時点から数えてサーバーがタスクを保持する時間を報告する——最長実行時間＋結果保持時間（例: 30分ジョブ＋1時間保持なら `5400000`）、無期限保持なら `null`。**完了結果は最低1時間は保持すること**（ユーザーがセッションを抜けて後で resume したとき、サーバーがタスクを覚えていないと Claude は結果を得られない）。`pollIntervalMs` は1分超のジョブなら 10000〜30000（ステータス確認を減らす）、短いジョブなら 2000（結果を早く受け取る）。公式サンプルの推奨値は 10000 に改訂された（従来 5000）。

**時間制限とステータス（2026-11-09 巡回で反映)**: バックグラウンド化したタスクに Claude Code 側の時間制限はない（待機時はツール呼び出しの制限が全期間に適用される）。切断時は `reconnecting…` → 300 秒以内に再接続できなければ `did not reconnect within 300s` 等のステータスで報告され、**`outcome unknown.` で終わったタスクは再呼び出しすると二重実行のリスク**がある点に注意。

**待機させたい場合**: `CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS=0`（全 MCP ツール呼び出しを待つ）、または `CLAUDE_CODE_DISABLE_MCP_TASK_BACKGROUND=1`（タスク結果を待つ。自動バックグラウンド化が有効なら 2 分で通常のバックグラウンド呼び出しに移行し、その場合セッション終了を生き延びない）。待機中の `Esc` やタイムアウト到達は呼び出しを終了させ、サーバーへキャンセルを要求する。

### 8.13.2 `anthropic/requiresUserInteraction` アノテーション（毎回承認を要求）

サーバー側で、ツールの `tools/list` エントリの `_meta["anthropic/requiresUserInteraction"]` に **JSON の Boolean `true`** を設定すると（他の値は無視）、そのツールは**毎回明示的な承認が必要**になる。**PreToolUse フックの `allow` では承認プロンプトをスキップできない**（`updatedInput` の有無を問わず。2026-11-09 巡回で反映）。同意取得やアクセス付与のように「権限プロンプト自体が目的」のツール向け。

- `acceptEdits` / `auto` / `bypassPermissions` の各権限モードでも**毎回プロンプトが出る**。「don't ask again」の選択肢は提示されず、マッチする allow ルールでもプロンプトはスキップされない
- プロンプトを出せない `dontAsk` モードでは呼び出しは**拒否**される
- 非対話モードの `--permission-prompt-tool` が返す `allow` は `MCP tool requires user interaction; not supported via --permission-prompt-tool` のメッセージ付きで **deny に変換**される（プロンプトは人間に届く必要があるため）
- Agent SDK の `canUseTool` コールバックは**承認できる**（SDK アプリがユーザーに提示する前提）
- Remote Control や Agent SDK 上のサーフェスで普段使えるワンタップ承認は、このアノテーション付きツールでは**提供されず**、完全な権限プロンプトが表示される

### 8.14 OAuth 認証の詳細

- **固定コールバックポート**: `claude mcp add --callback-port <n>` で OAuth コールバックを `http://localhost:PORT/callback` 形式の事前登録リダイレクト URI に固定できる（既定はランダムポート）。単独（dynamic client registration）でも `--client-id`（事前設定クレデンシャル）との併用でも使える
- **事前設定 OAuth 認証情報**: `.mcp.json` にクライアントID/シークレットを記載可能
- **OAuth メタデータディスカバリのオーバーライド**: カスタムメタデータURLの指定
- **RFC 9728 対応**: Protected Resource Metadata ディスカバリに対応（v2.1.85）
- **トークンエンドポイントの HTTPS 必須（2026-10 ドキュメント改訂で明文化）**: OAuth 資格情報は HTTPS、または `localhost` / `127.0.0.1` / `::1` のトークンエンドポイントにのみ送信される。LAN 上のデバイス等、それ以外の平文 `http://` エンドポイントへのサインインは `Refusing to send credentials to non-https token endpoint` で失敗する
- **クライアントシークレットはサーバー追加時にのみ設定可能**（2026-09-13 リファレンス改訂で明文化）: `claude mcp login` や `/mcp` からの認証時は保存済みシークレットが使われ、プロンプトも `MCP_CLIENT_SECRET` の読み取りも行われない。後からシークレットを追加・変更するには `claude mcp remove <name>` してから `--client-secret` と同じ `--scope` で再追加する
- **エラーメッセージの `${VAR}` 展開抑止（v2.1.268）**: `/mcp`・`claude mcp list`/`get`・ログインエラーが `${VAR}` から解決したシークレットを表示しないようになった。接続失敗メッセージに付くオリジンも、local / project / user / managed スコープでは設定に書かれたままのホスト表記（`${VAR}` 未展開）で表示される

### 8.15 MCP サーバー由来のスキル（Skills over MCP、v2.1.331+。**v2.1.353 で GA**）

> **v2.1.353（2026-12-18）の changelog で `Skills from MCP servers are now generally available` と明記され GA 化（2026-12-20 巡回で反映）**。あわせて公式 mcp ページから **「claude.ai コネクタ由来のスキルはローカル Desktop セッションで段階的にロールアウト中。まだ無ければターミナルセッションを使うこと」**という但し書きが削除された＝**Desktop でもコネクタスキルが揃った**とみなしてよい。下記 2027-01-21 の既定オン化はこの GA 化とセットで進行している。

**2026-12-16 巡回で本格収載**（それまで §1.1 に1行の言及のみだった）。MCP サーバーがツールと並べて[スキル](https://code.claude.com/docs/en/skills)を配信できる仕組み。claude.ai コネクタ・自分で追加したサーバー・プラグイン提供サーバーのいずれでも動作する。サーバー側は MCP の [Skills extension](https://modelcontextprotocol.io/extensions/skills/overview) を実装する。

> **⚠️ 2027-01-21 に Team / Enterprise で既定オンになる（2026-12-19 巡回で反映。最重要）**
>
> `/login` でサインインする **Team / Enterprise メンバーでは、2027-01-21 から MCP スキルが既定オン**になる（HIPAA / zero data retention / 顧客管理暗号鍵のいずれかを持つ組織は既定オフのまま）。**オフのままにしたい組織は 1/21 より前に次の両方**を設定する:
>
> - **コネクタ**: Owner が **Organization settings > Connectors** の **Skills over MCP** で **Keep disabled** を選ぶ（このボタンが見えない組織はコネクタスキルの扱いが 1/21 に変わらない）
> - **その他のサーバー（プラグインサーバー含む）**: 既に使っている managed settings ソースで `disableDirectMcpSkills: true` を設定する。**未設定のままだと、v2.1.347 以降のターミナル / VS Code / ローカル Desktop セッションでこれらのサーバーのスキルがオンになる**
>
> さらに、**1/21 以降に組織の「Plugins and skills」設定をオンにすると、Skills over MCP も一緒にオンになりうる**ため、その際は改めてオフを確認する。
>
> **ハーネス観点**: 「MCP サーバーはツールだけを提供する」前提で組んだハーネス（ツール名ベースの allow / deny ルールのみ、`Skill()` ルール未整備）は、**1/21 を境に未検査のスキルがスキル一覧に混ざる**。`Skill(mcp__<server>__*)` の deny ルールを先に用意しておくか、managed settings で明示的にオフにすること。

**ハーネス観点の要点**: ファイルを各リポジトリに置かずに組織共通スキルを配れる一方、**サーバーの信頼性がそのままスキルの信頼性になる**（スキルは Claude にコードを実行させ得るうえ、サーバーはいつでもスキルを差し替えられる）。信頼できるサーバーだけを追加すること。

#### 8.15.1 名前と呼び出し

- スキル名は **`<server>:<skill>`**。`/` メニュー（ターミナル / VS Code / Desktop の Code タブ）や `/skills` に現れ、`/docs:pdf report.pdf` のようにコマンドとして直接実行できる
- コネクタ / プラグイン由来はプレフィックスが付く（コネクタ `Docs` → `claude_ai_Docs:pdf`、`my-plugin` の `docs` サーバー → `plugin_my-plugin_docs:pdf`）。`<server>` 部分では `-` 以外の記号とスペースが `_` に変換される

#### 8.15.2 承認と権限ルール

- **auto モード**: 分類器がスキルを読まずに判断し、ほとんどのプロンプトを置き換える。**Manual / `acceptEdits` モードではプロンプトが出る**。ターミナルでは **Allow this version** を選ぶと、スキルのファイルが変わるまでプロンプトと分類器をスキップ（取り消しは `/permissions` で該当ルールを削除）
- `ask` ルールまたは組織設定の **Restrict to Always ask** がある場合、**auto / plan / `bypassPermissions` モードでも毎回承認が必要**になる
- ローカルセッションでユーザーが自分でスキルのコマンドを打つ場合は承認不要（Remote Control 経由は対応構成の確認が必要。v2.1.332+ ではコマンド送信も可能で、その場合は Claude がロードする場合と同じ承認が要る）

権限ルール例（サーバー名 `docs`）:

| 目的 | 追加先 | ルール |
|:--|:--|:--|
| そのサーバーのスキルを全ブロック（打鍵コマンド含む） | `deny` | `Skill(mcp__docs__*)` |
| `pdf` スキルのみブロック | `deny` | `Skill(docs:pdf)` |
| スキルもツールもブロック | `deny` | `mcp__docs` |
| ロードのたびに確認 | `ask` | `Skill(mcp__docs__*)` |
| 全バージョンを事前承認 | `allow` | `Skill(mcp__docs__*)` |

- **`allow` ルールは user / managed settings に置く**。user / local スコープで追加したサーバーと managed サーバーには効くが、**コネクタ・`.mcp.json` サーバー・プラグインサーバーには効かない**。`Skill(mcp__docs__*)` 形式は v2.1.331+
- `deny` ルールがあっても通常の[リソース読み取り](#812-mcp-リソース)は許可される。許可済みスキルの補助ファイル読み取りも含めて止めるには `ReadMcpResourceTool` を deny する

> **【2026-12-27 巡回で新規収載。ハーネスの権限設計に直結する重大な穴】`Read` / `Edit` ルールは MCP サーバーが自ら開くファイルをカバーしない**: 公式 `permissions` 本文に **Limit file access through MCP servers** 節が新設され、**`Read` / `Edit` の deny ルールも `permissions.blockReadsOutsideWorkingDirectories` も、MCP サーバーがサーバー側のプロセスで開くファイルには一切効かない**ことが明文化された。`.env` や認証情報を `Read` deny で塞いだつもりのハーネスでも、**ファイル読み取りツールを持つ MCP サーバーが1つ入っているだけで素通りする**。公式が挙げる対策は3つ:
>
> | 対策 | 書き方 | 限界 |
> |:--|:--|:--|
> | **MCP のファイルツールを deny** | ツール名が `read_file` なら `mcp__*__read_file` を deny（**全サーバーに効かせるためサーバー名を書かない**。[サーバー名を名指しするルール](#mcp)はサーバーがリネームされるとマッチしなくなる） | ツール名をハーネス側で把握している必要がある |
> | **リソース読み取りを deny** | `ReadMcpResourceTool` を deny（サーバーは[リソース](#812-mcp-リソース)としてもファイルを提供でき、MCP スキルの補助ファイル読み取りもこの経路） | 許可済みスキルの補助ファイルも読めなくなる |
> | **呼び出しごとにパスを検査** | [PreToolUse の command フック](https://code.claude.com/docs/en/hooks.md#match-mcp-tools)で、解決後のパスが deny 対象なら拒否する。**`"onFailure": "block"` を必ず付ける**（フック自身が失敗したときも fail-closed にする） | **パスを名指ししない呼び出し（フォルダ全体の検索など）は依然通る** |
>
> あわせて `permissions.blockReadsOutsideWorkingDirectories` の本文にも「**このキーは MCP サーバーが開くファイルを制限しない**」という但し書きが追加された（`specs/claude/configuration.md` の同キーの行にも反映済み）。managed settings / server-managed settings の本文も同様に、「`Read` ルールだけでは[スクリプト](https://code.claude.com/docs/en/permissions.md#what-read-and-edit-rules-cover)や MCP サーバーが当該ファイルを開ける」ため **managed MCP allowlist と併用せよ**と改められた。

#### 8.15.3 セキュリティスキャン

Anthropic がスキャンするのは一部コネクタのみで、スキャン通過後にバージョンがロードされる:

- claude.ai で追加したサードパーティ [Directory](https://claude.ai/directory) コネクタ
- カスタムコネクタ（Enterprise 組織が **Plugin security scanning** / **Skill and plugin security scanning** を有効にしている間）

**それ以外のコネクタ・サーバー（`claude mcp add` で追加した Directory サーバーを含む）はスキャンされない。**

スキャン対象スキルの制限: **16 MiB / 512 ファイル**、`.zip` アーカイブや `.DS_Store` 等のシステムファイルを含むスキルはロードされない、コンパイル済み / minify されたコードや開けないアーカイブがあるとスキャンに落ちることがある。画像 / フォント / 音声動画 / 一般的な lock ファイルはスキャンをスキップ可能。**1サーバーあたり最大100スキル**。

#### 8.15.4 利用可否（ハーネス設計時の確認事項）

- **オン**: Pro / Max / Ultra プランの `/login`、API キー、Console ログイン、Pro〜Enterprise の long-lived token（ただしこれらのサインインでは claude.ai コネクタがロードされないため、使えるのは他の MCP サーバーのスキルのみ）
- **組織が有効化するまでオフ**: Team / Enterprise プランの `/login`、クラウドプロバイダ
- 必要モデル: Fable 系、または Claude Opus 4.8 / Sonnet 5 / Haiku 5.5 以降
- クラウドプロバイダ利用時を除き、**Anthropic への直接接続と feature flag 取得の有効化が必要**
- **非対応構成**:
  - セッション: **`claude -p`**、`claude remote-control` サーバーモード、**GitHub Actions**、**Agent SDK**
  - クラウドセッション: `claude --cloud` / Slack 起動、スケジュールタスク、claude.ai プロジェクトスレッド、セルフホスト環境
  - Desktop のサーバー: クラウドセッション外の claude.ai コネクタ、Desktop 拡張、`claude_desktop_config.json` 由来サーバー
  - 接続: カスタム `ANTHROPIC_BASE_URL`、`apiKeyHelper`、`ANTHROPIC_AUTH_TOKEN`
  - コンプライアンス設定（**2026-12-19 巡回で整理が変わったため訂正**）: **HIPAA 有効の組織**と、**zero data retention 組織のクラウドセッション**はオフ。**顧客管理暗号鍵（CMEK）等の一部組織では、コネクタスキルが Desktop アプリ / クラウドセッションで非対応**（ターミナル等では動く）。API キー / Console / long-lived token では、**zero data retention または CMEK でオフ**になり、加えて product feedback 無効もオフ条件
  - **スキャンの例外（2026-12-19 巡回で追加）**: zero data retention / CMEK を含む一部の組織では、Owner が **Skills over MCP** をオンにすると**コネクタスキルはスキャンを経ずにロードされる**（通常は一部コネクタについてスキャン完了までロードされず、スキャン不合格はブロックされる）
- 対応サーフェス: VS Code 拡張、Desktop で起動したローカルセッション、ターミナル（JetBrains IDE 内を含む）、claude.ai/code / Desktop / モバイルから起動したクラウドセッション

#### 8.15.5 組織での有効化

- **コネクタ**: Owner が **Organization settings > Connectors** の **Skills over MCP** を有効化（組織の **Plugins and skills** 設定もオンである必要）。**コネクタ由来のスキルには Claude Code v2.1.347 以降が必要**（それ以前のバージョンではコネクタがツールだけを表示しスキルが出ない。2026-12-19 巡回で反映）。**Enterprise でカスタムロールを使っている場合は、Organization settings > Roles で該当ロールにも「Skills over MCP」権限を付与する**（これを忘れるとロール所属メンバーだけスキルが出ない）
- **その他のサーバー（プラグインサーバー含む）**: managed settings の [`disableDirectMcpSkills`](https://code.claude.com/docs/en/settings-reference#disabledirectmcpskills) を、使用している**最上位の admin ソース**で `false` にする。クラウドセッション向けにはサーバー管理設定に置く。HKCU レジストリの `false` は無視される
- **クラウドプロバイダ（v2.1.347+、2026-12-16 巡回で反映）**: 対応は **Amazon Bedrock / Claude Platform on AWS / Google Cloud Agent Platform / Claude Models on Google Cloud（Anthropic managed）/ Microsoft Foundry**。クラウドプロバイダセッションに届く最上位 admin ソースで `disableDirectMcpSkills: false` を設定する（Team / Enterprise 向けに既に `false` ならクラウドプロバイダでも有効になる）。注意点:
  - **エンドポイント**: Claude apps gateway 経由、または `ANTHROPIC_BEDROCK_BASE_URL` 等がプロキシ / LLM gateway を指す場合は**スキルはオフのまま**
  - **コンプライアンス**: クラウドプロバイダ上では Claude Code は Anthropic 組織側のコンプライアンス設定をチェックしない（HIPAA / ZDR 要件の可否は管理者判断）
- **制限する場合**: コネクタ単位では **Default restriction for unconfigured tools** を **Restrict to Always ask** / **Restrict to Blocked** に変更（未設定ツールも同時に制限される。per-tool 制御はスキルに効かない）。管理デバイスで個人プラン / API キー / token サインインされる可能性があるため、オフにしたい場合は managed settings / MDM で `disableDirectMcpSkills: true` と `disableClaudeAiConnectors: true` を設定する

#### 8.15.6 MCP スキルで使えない機能（プラグインスキルとの使い分け）

サーバーがコンテンツを供給するため、ローカルスキルの次の機能は**無視される**:

- フロントマター: `allowed-tools` / `disallowed-tools` / `hooks` / `model` / `effort` / `context` / `agent` / `background` / `shell` / `paths` / `metadata`
- `` !`command` `` による動的コンテキスト注入、`@` ファイル参照、`${CLAUDE_PROJECT_DIR}` / `${CLAUDE_SESSION_ID}` の置換

**使い分け**: 全ユーザーで同一内容のスキルは**プラグイン**に、ユーザーのアカウント（組織 / ロール / 設定）に依存して内容が変わるスキルは**サーバー**に置く。**両方に同じスキルを置くと二重に現れる**（`my-plugin:pdf` と `docs:pdf`）ので、どちらか一方にする。スキルの補助ファイルは MCP リソースとして読まれ、サーバーは各ファイルを SHA-256 ダイジェスト付きで列挙する必要がある。

#### 8.15.7 トラブルシュート

| 症状 | 対処 |
|:--|:--|
| `/status` の **Features** 行に `DISABLE_TELEMETRY` 等の変数名が出る | その変数を解除して feature flag 取得を有効化し再起動 |
| `Unknown command`、またはコマンドがテキスト扱いされる | もう一度送信する |
| `Claude Code could not read whether your organization limits this connector` | Claude Code を再起動 |
| `scan of this skill has no result yet` | 1分後・15分後に再試行。なお出る場合は `.zip` 同梱等をコネクタ提供者に確認 |
| `scan stopped this version` | コネクタ提供者に連絡 |
| ツールは出るがスキルが出ない | 提供者に Claude Code へスキルを配信しているか確認（beta 期間中、Anthropic が一部コネクタでスキルをオフにしている） |
| `/mcp` に **Protocol** 行が出ない | MCP revision **2026-07-28 以降**を HTTP / stdio で満たしているか確認。stdio サーバーの起動が3秒超なら `npx` をやめて実体コマンドにし **Reconnect** |
| v2.1.331 で **Protocol** 行はあるが **View skills** がない | v2.1.332 以降に更新 |

> 参考: `anthropic-skills` という名前のサーバーのプロンプトは表示されない（claude.ai 同期スキル用の予約名。§8.3 参照）。

---

## 9. Managed MCP の Policy-based Control

サーバー名だけでなく、コマンドやURLでのマッチングも可能:

```json
{
  "allowedMcpServers": [
    { "serverName": "github" },
    { "serverCommand": "npx @company/*" },
    { "serverUrl": "https://*.company.com/*" }
  ],
  "deniedMcpServers": [
    { "serverName": "filesystem" }
  ]
}
```

マッチングフィールド: `serverName`, `serverCommand`, `serverUrl`

> **【2026-12-27 巡回で新規収載。セキュリティ直結】`deniedMcpServers` の `serverCommand` は「そのコマンドだけ」を塞ぐ**: `deniedMcpServers` に `serverCommand` エントリを書いても、**列挙したコマンドと完全に一致するものしかブロックされない**ため、**同じサーバーが別のコマンド表記で依然ロードされる**。どのサーバーが動くかを本当に限定したいなら、**ローカルサーバーは `serverCommand`、リモートサーバーは `serverUrl` で `allowedMcpServers` に1つずつ列挙し、そのうえで allowlist を managed settings 限定にする**（`allowManagedMcpServersOnly`）。
>
> **`serverName` エントリは一貫してセキュリティ制御ではない**（本文も 2026-12-27 の改訂で「A user can name any server `github`」と簡潔化された）。名前はユーザーが `claude mcp add` や設定ファイル編集で付けるラベルにすぎず、claude.ai コネクタでは claude.ai が返す表示名で、**表示名は変わりうる**。
>
> **allowlist には適用外の経路がある**: ①[allowlist チェックを飛ばすサーバー](#セクション-9)（組み込みサーバー等）、②**デスクトップアプリのローカルセッション / SSH セッションでは allowlist が claude.ai コネクタをフィルタしない**、③**クラウドセッションではコネクタの URL が `serverUrl` エントリと一致しない別の URL になりうる**。

---

## 10. 環境変数

| 変数 | 説明 |
|:--|:--|
| `MCP_TIMEOUT` | MCPサーバー起動タイムアウト（ms）。例: `MCP_TIMEOUT=10000` |
| `MAX_MCP_OUTPUT_TOKENS` | MCPツール出力のトークン上限（既定 25,000。警告閾値は 10,000 固定）。なお `anthropic/maxResultSizeChars` 非宣言ツールの成功テキスト結果は 50,000 文字超でこの変数に関係なくファイル保存される |
| `ENABLE_TOOL_SEARCH` | MCP Tool Search 機能の有効化 |
| `MCP_CONNECTION_NONBLOCKING` | `true` で `-p` モードのMCP接続待機スキップ。`--mcp-config` サーバー接続は5秒上限（v2.1.89） |
| `CLAUDE_PROJECT_DIR` | stdio MCP サーバーに渡される環境変数（v2.1.139+）。プロジェクトルートの絶対パス。プラグイン設定の `command` 内で `${CLAUDE_PROJECT_DIR}` として参照可能 |
| `CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS` | 2 分超の MCP ツール呼び出しは自動でバックグラウンドに移行しセッションを維持（v2.1.212）。この変数で閾値変更・無効化 |

---

## 参考リンク

- MCP: https://code.claude.com/docs/en/mcp
- MCP プロトコル仕様: https://modelcontextprotocol.io/introduction
- MCP サーバー一覧: https://github.com/modelcontextprotocol/servers
- チャンネル: https://code.claude.com/docs/en/channels
- Managed MCP: https://code.claude.com/docs/en/permissions#managed-only-settings
