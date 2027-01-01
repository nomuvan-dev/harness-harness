# Claude Code 設定仕様書

最終更新: 2026-12-19（巡回更新。**v2.1.352 の設定関連の変更を反映**: ①**`deny` / `ask` ルールが MCP ツールの個別パラメータを対象にできるようになった**（`mcp__github__create_pull_request(repo:acme*)`。§2.3 permissions 参照。changelog 先行）、②新設定キー **`pluginRedirects`**（Managed。プラグインを組織管理の検証済みコピーへ移行）/ **`sandbox.network.allowLocalPorts`**（macOS。localhost の特定ポートのみ許可）、③新環境変数 **`OTEL_LOG_TOOL_NAMES`**（MCP / スキル / プラグイン名をテレメトリに記録。**スキル棚卸しに使える**）と未収載だった **`USE_BUILTIN_RIPGREP`** を収載、④**`CLAUDE_CONFIG_DIR` が `~` 始まりだと展開されずプロジェクトごとに別 config になる**旨の起動時警告（§1.1）、⑤**`wheelScrollAccelerationEnabled` が Terminal.app / Ghostty / Rex で既定オフに**、⑥**サブエージェントのメッセージで1分以上のコマンドがバックグラウンド化し `PostToolUse` が「出力なしの成功」になる**（`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS` の行）、⑦`modelPricing` の `overrides` は5単価すべて必要・Haiku 5.5 の `longPrompt` 詳細を補足。以下は 2026-12-18 巡回時の記録。）

前回: 2026-12-18（巡回更新。**v2.1.349 の設定・サンドボックス・プラグイン関連の変更を反映**: ①**サンドボックス化セッションがシェル起動ファイルを空フォルダで実行する（macOS / Linux）＝プロジェクト限定のエイリアス・関数が読み込まれない**ほか、ネットワークプロンプトの流れ変更・末尾空白パスの扱い（§2.3 の警告ブロック）、②**プラグインの自動取得が止まった**（`enabledPlugins` の行参照。**リポジトリに書けば clone 直後に入る前提のハーネス配布は要手順追加**）、③`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` の既定が 20 → 64（メモリ 4 GB 以下は 32）、④新環境変数9件（`CLAUDE_CODE_WEB_SEARCH_MODEL` ほか）、⑤新設定キー `allowMobileSimulatorToolsOutsideSandbox` / `showNotificationPreviews`、⑥**`feedbackDrafts` と `CLAUDE_CODE_SEND_FEEDBACK` は 2026-12-07 に削除**、⑦`theme` 既定と `idleCompaction` の意味を訂正。以下は 2026-12-16 巡回時の記録。）

前回: 2026-12-16（巡回更新。**v2.1.347 の破壊的変更3点を反映**: ①**`CLAUDE_CONFIG_DIR` 設定時に `~/.claude` の指示が読み込まれなくなった**（§1.1 の警告ブロック参照。グローバル CLAUDE.md 前提の複数プロファイル運用は要修正）、②**`Bash(rm *)` / `Bash(sed *)` 等の allow ルールが `xargs` 経由実行をカバーしなくなった**（§2.3 permissions 参照）、③**Agent SDK / GitHub Actions ではシェル構文を含む read-only Bash コマンドにも許可が必要**に。あわせて managed キー `disableDirectMcpSkills` / `inferenceIdpOidc` と、macOS / Linux / WSL の `rm` ガード新設を収載。以下は 2026-12-13 巡回時の記録。v2.1.331〜v2.1.346 で追加された設定キーを反映: `lockedEffortLevel` / `customHeadersHelper` / `permissions.webFetchAllowRulesSkipAsk` / `sandbox.allowManagedExcludedCommandsOnly` / `sandbox.allowNewRepositories` / `sandbox.credentials.preset` / `allowedAdminConsoleOrgUUIDs` / `disableWindowsBashCommandSplit` / `modelPricing` の新キー、環境変数 `BASH_DEFAULT_BACKGROUND_TIMEOUT_MS` / `OTEL_LOG_SYSTEM_PROMPTS` / `CLAUDE_CODE_RETRY_WATCHDOG_MAX_SUBAGENT_MODEL_LIMIT_WAIT_MS` / `CLAUDE_CODE_DISABLE_RESPONSE_COMPRESSION` / `CLAUDE_CODE_WEBFETCH_SILENCE_MS` / `CLAUDE_CODE_DISABLE_UNCHECKED_ACTIONS_ERROR` / `CLAUDE_CODE_DISABLE_ACCOUNT_DIALOG` / `CLAUDE_CODE_DISABLE_POWERSHELL_PARSER_OVERLAP` / `CLAUDE_CODE_DISABLE_SHELL_HEAD_START` / `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS`。**重要な既定変更**: サンドボックス化コマンドが保存済み credential を既定で読めなくなった〔v2.1.341〕、`sandbox.autoAllowBashIfSandboxed` が auto モードの検査を免除しなくなった〔v2.1.345〕、auto-compact 既定が 1M モデルで約 400K へ〔v2.1.334〕）

前回: 2026-11-22（巡回更新。`enforceAnthropicSignIn`（v2.1.329+）と `CLAUDE_CODE_FULL_SIGN_IN_LINK`（v2.1.330+）を反映）

公式ドキュメント: https://code.claude.com/docs/en/settings / https://code.claude.com/docs/en/memory

> **2026-08-22 の公式ドキュメント再編**: `settings.md` が「設定の変え方・スコープの選び方・値の解決順」を扱うガイドに絞られ、全キーの網羅リファレンスが [`settings-reference.md`](https://code.claude.com/docs/en/settings-reference)、貼り付け用サンプルが [`settings-example.md`](https://code.claude.com/docs/en/settings-example)、組織配布手順が [`managed-settings.md`](https://code.claude.com/docs/en/managed-settings) に分離された。以後キーの網羅性は `settings-reference.md` を正とする（本仕様書は 2026-11-03 時点の 248 キー見出しを突合済み）。

---

## 1. CLAUDE.md

CLAUDE.md はセッション開始時にコンテキストウィンドウへ読み込まれるMarkdownファイル。Claude の振る舞いに対する持続的な指示を提供する。

### 1.1 配置場所とスコープ

| スコープ | パス | 用途 | 共有範囲 |
|:--|:--|:--|:--|
| **Managed Policy** | macOS: `/Library/Application Support/ClaudeCode/CLAUDE.md`<br>Linux/WSL: `/etc/claude-code/CLAUDE.md`<br>Windows: `C:\Program Files\ClaudeCode\CLAUDE.md` | 組織全体の指示（IT/DevOps管理） | 組織内全ユーザー |
| **Project** | `./CLAUDE.md` または `./.claude/CLAUDE.md` | チーム共有のプロジェクト指示 | バージョン管理経由でチーム |
| **User** | `~/.claude/CLAUDE.md`、または `CLAUDE_CONFIG_DIR` を設定している場合は `$CLAUDE_CONFIG_DIR/CLAUDE.md`（2026-12-17 巡回で公式 memory ページの追随を確認） | 全プロジェクト共通の個人設定 | 自分のみ |

> **⚠️ 破壊的変更（v2.1.347、2026-12-16 巡回で反映）: `CLAUDE_CONFIG_DIR` を設定すると `~/.claude` の指示が読み込まれなくなった。** 従来は config dir を切り替えてもユーザーレベルの `~/.claude/CLAUDE.md` と `~/.claude/rules/` が読まれていたが、v2.1.347 以降は読まれない。残したい場合は**新しい config dir の `CLAUDE.md` に `@~/.claude/CLAUDE.md` を書き、その `rules` を `~/.claude/rules` へシンボリックリンクする**。
>
> **さらに v2.1.352（2026-12-19 巡回で反映）: `CLAUDE_CONFIG_DIR` が `~` で始まる値だと起動時に警告が出る。** `~` はシェルの外では展開されないため、`CLAUDE_CONFIG_DIR=~/.claude-work` を設定ファイルの `env` や MDM 等シェルを介さない経路で渡すと、**`~/.claude-work` ではなくカレントディレクトリ直下の `./~/.claude-work` が使われ、プロジェクトごとに別の config フォルダができる**。絶対パス（`/Users/<name>/.claude-work`）で書くこと。
>
> **ハーネス観点**: `alias claude-work='CLAUDE_CONFIG_DIR=~/.claude-work claude'` のような複数アカウント / 複数プロファイル運用で、グローバル CLAUDE.md（共通の思想・行動規則）が暗黙に効くことを前提にしていたハーネスは**無言で指示が欠落する**ため要修正。切り替え型ハーネス（switch-harness 等）で config dir を分ける設計にも同じ注意が要る。公式 memory.md ページは本巡回時点で未追随（changelog 先行）。

### 1.2 階層構造と読み込み順

- カレントディレクトリからルートへ向かってディレクトリツリーを走査し、各階層の CLAUDE.md を読み込む
- サブディレクトリの CLAUDE.md は起動時には読み込まれず、Claude がそのディレクトリのファイルを読むときにオンデマンドで読み込まれる
- より具体的なスコープが優先される

### 1.3 インポート構文

`@path/to/import` 構文で外部ファイルをインポートできる。

```markdown
See @README.md for project overview and @package.json for available npm commands.

# Additional Instructions
- Git workflow: @docs/git-instructions.md
- Personal overrides: @~/.claude/my-project-instructions.md
```

- 相対パスはインポート元ファイルからの相対
- 絶対パスも使用可能
- 再帰的インポートは最大5階層まで
- 初回のプロジェクト外インポート時に承認ダイアログが表示される
- **Windows ではインポートパスをスラッシュで書く**（`@C:/Users/me/docs/api-conventions.md`）。**バックスラッシュ区切りにするとファイルがロードされない**（2026-12-17 巡回で公式 memory ページに追記を確認）

### 1.4 CLAUDE.md の書き方ガイドライン

- **サイズ**: 1ファイルあたり200行以下を目標
- **構造**: Markdownの見出しと箇条書きでグループ化
- **具体性**: 検証可能な具体的指示を書く（例: 「2スペースインデント」）
- **一貫性**: 矛盾する指示がないか定期的に見直す

#### サイズ上限と警告（2026-11-05 巡回で memory ページから反映）

- **4 MiB 超のファイルはスキップ**される（読み込まれない）
- 推奨長（200行）超の指示ファイルは起動時と `/status` で警告。各ファイルが推奨長以内でも**合計が上限を超えるとセッション開始時に警告**（CLAUDE.md・rules ファイル・`@path` インポートはそれぞれ別ファイルとして数える）
- **オンデマンド読み込みファイルのファイル単位上限（v2.1.309 以降適用）**: サブディレクトリの `CLAUDE.md` / `CLAUDE.local.md` とその `@path` インポート、サブディレクトリの `.claude/rules/`、パススコープ付き rules（プロジェクト / `~/.claude/rules/`）が対象。上限超過時は**先頭部分のみが Claude に渡り**、末尾に「残りは Read ツールで読め」という注記が付く（Claude が読むまで後半の指示はコンテキストに入らない）。上限はコンテキストウィンドウ依存: **200K = 40,000 文字**、**1M = Opus 4.6 / Sonnet 4.6 は 200,000 文字、以降のモデルは 150,000 文字**。確認は `wc -m <file>`
- `@path` インポートへの分割は整理には有効だがコンテキスト削減にはならない（インポート元と一緒に読み込まれるため）。削減にはパススコープ付き rules を使う
- `/doctor` はコミット済み CLAUDE.md のトリム案を提示する（ディレクトリ構成・依存リスト・アーキテクチャ概要などコードベースから導出可能な内容を削り、落とし穴・理由付け・ツール既定と異なる規約は残す）

### 1.5 CLAUDE.md の除外

大規模モノレポで不要な CLAUDE.md を除外するには `claudeMdExcludes` 設定を使用する。

```json
{
  "claudeMdExcludes": [
    "**/monorepo/CLAUDE.md",
    "/home/user/monorepo/other-team/.claude/rules/**"
  ]
}
```

Managed Policy の CLAUDE.md は除外不可。

### 1.6 `--add-dir` からの読み込み

デフォルトでは `--add-dir` で追加したディレクトリの CLAUDE.md は読み込まれない。環境変数で有効化する:

```bash
CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1 claude --add-dir ../shared-config
```

### 1.7 AGENTS.md サポート（v2.1.277+）

Claude Code は `AGENTS.md` をプロジェクト指示として直接読み込める。他のコーディングエージェント向けに `AGENTS.md` を整備済みのリポジトリなら、`CLAUDE.md` の追加・インポート・設定なしでそのまま動く。

**デフォルト動作（`claude-md-or-agents-md`）**:

| リポジトリの状態 | 読み込まれるもの |
|:--|:--|
| `AGENTS.md` のみ（作業ディレクトリ以上に CLAUDE.md / CLAUDE.local.md なし） | `AGENTS.md` |
| `AGENTS.md` と `CLAUDE.md`（or `CLAUDE.local.md`）が共存 | `CLAUDE.md` 系のみ |
| `CLAUDE.md` が `AGENTS.md` を `@` インポート | `CLAUDE.md`（インポート経由で AGENTS.md も） |

- 「CLAUDE.md あり」の判定に数えるのは作業ディレクトリ以上の `CLAUDE.md` / `.claude/CLAUDE.md` / `CLAUDE.local.md`。`~/.claude/CLAUDE.md`・managed CLAUDE.md・`.claude/rules/` は数えず、AGENTS.md と併存して読み込まれる
- **注意**: `CLAUDE.local.md` を置くだけで AGENTS.md が読まれなくなる。両立したい場合は `claude-md-and-agents-md` を設定
- セッション開始時に作業ディレクトリ以上の `AGENTS.md` / `.claude/AGENTS.md` を読み込み。サブディレクトリの AGENTS.md は Read 時にオンデマンド読み込み（そのディレクトリに CLAUDE.md 系がない場合）
- AGENTS.md 内でも `@path` インポート展開・`claudeMdExcludes` が適用される
- `AGENTS.local.md` / `AGENTS.override.md` / `.agents/` は読まれない（Codex とは異なる）

**設定（Project instructions）**: `/config` の「Project instructions」、または settings の `pluginConfigs` 配下（ビルトイン `agents-md` プラグイン。user / `--settings` / managed のみ有効、project / local settings では無視）:

```json
{
  "pluginConfigs": {
    "agents-md@builtin": {
      "options": { "instructionFiles": "claude-md-and-agents-md" }
    }
  }
}
```

| 値 | 動作 |
|:--|:--|
| `claude-md-or-agents-md` | CLAUDE.md 優先、なければ AGENTS.md（デフォルト） |
| `claude-md-and-agents-md` | 両方読む（各ディレクトリで CLAUDE.md → AGENTS.md の順。重複読み込みはスキップ） |
| `claude-md` | CLAUDE.md のみ（従来動作） |
| `managed-only` | 組織 managed CLAUDE.md と auto memory のみ |

**利用不可の環境**: v2.1.281 以降は Bedrock / Vertex / Foundry・テレメトリ無効環境でも利用可能（v2.1.280 以前はこれらの環境で `CLAUDE.md` のみ読まれるため、`CLAUDE.md` からのインポートで代替）。読まれないのは v2.1.277 未満、ビルトイン `agents-md` プラグイン無効時、（一部ケースで）v2.1.276 以前からのアップグレード直後の初回セッション（次セッションから有効）。

---

## 2. settings.json

### 2.1 スコープ

| スコープ | ファイルパス | 対象 | チーム共有 |
|:--|:--|:--|:--|
| **Managed** | サーバー管理 / plist / レジストリ / `managed-settings.json` / `managed-settings.d/*.json` | マシン上の全ユーザー | Yes（IT配布） |
| **User** | `~/.claude/settings.json` | 全プロジェクトの自分 | No |
| **Project** | `.claude/settings.json` | リポジトリの全コラボレーター | Yes（gitコミット） |
| **Local** | `.claude/settings.local.json` | このリポジトリの自分のみ | No（gitignored） |

### 2.2 優先順位（高い順）

1. **Managed** -- 他の設定で上書き不可
2. **コマンドライン引数** -- セッション単位の一時的上書き
3. **Local** -- Project/User を上書き
4. **Project** -- User を上書き
5. **User** -- 最低優先

配列設定（`permissions.allow` 等）は各スコープから**マージ**（結合・重複排除）される。
ただしモデル一覧を持つ 3 キーは独自ルールに従う:
- `fallbackModel`: 順序に意味がある連鎖のため、定義している最上位ファイルの値を丸ごと採用
- `modelPicker`: 行のマージを一切行わず、managed / `--settings` / user のうち最上位のものを丸ごと採用。project / local では無視（v2.1.242 以降）
- `availableModels`: managed 階層の最上位が定義していればそれをそのまま適用し user / project / local の追加を無視（Claude Code を組み込むアプリが独自リストを供給する場合を除く）。managed 以外のスコープ同士では配列をマージ

また `autoContinueAtUsageLimit` は `User or managed` スコープでありながら、user / `--settings` / managed のいずれも指定していない場合に限り、project / local 設定が指定するとオフとして解釈される。

**v2.1.353 で「安全側に倒すキー」が user > project に逆転した（2026-12-20 巡回で反映。ハーネス影響あり）**: **`disableAllHooks` / `disableSkillShellExecution` / `"skipWebFetchPreflight": false`** の3つは、**user settings の値がプロジェクトの `.claude/settings.json` に勝つ**ようになった（ただし `settings.local.json` には勝たない）。通常の優先順位（Local > Project > User）の例外。**意図は「クローンしたリポジトリがユーザーの安全設定を緩められない」ようにすること**で、`disableAllHooks` と `disableSkillShellExecution` は「無効化する側」、`skipWebFetchPreflight: false` は「チェックを維持する側」が user に書かれていればプロジェクトは覆せない。
- **ハーネス観点**: 配布するプロジェクトハーネスで `disableSkillShellExecution: false`（インラインシェル実行を使う）を前提にしていると、**ユーザーの user settings が `true` の場合にプロジェクト側では戻せない**。スキル内の `` !`cmd` `` に依存する設計は、ユーザー側設定で無効化されうる前提で書くこと（v2.1.348 の `claude -p` 制限と同根の注意点）

#### Managed ソース同士の合成（v2.1.242 で `managedSourcesBehavior` 追加）

managed 階層は単一ではなく、上から **server-managed settings → MDM / OS ポリシー → managed settings ファイル → Windows HKCU レジストリ** の順にランクされる。既定（`managedSourcesBehavior: "first-wins"`）では、**ポリシーキーを 1 つでも持つ最上位のソースだけ**が採用され、残りは「全 admin ソースから読むキー」（サンドボックスのロックと、そのロック対象 allowlist の union、`forceRemoteSettingsRefresh`、`env` の変数単位マージ、`enableArtifact` の `false` 等）を除いて無視される。スキップされたソースは `/status` の `Skipped sources` 行に出る（v2.1.242 以降）。

`managedSourcesBehavior: "merge"` を最上位ソースに置くと、配信された全 admin ソースがキーの種類別に合成される（詳細は §2.3 の当該キーを参照）。HKCU と埋め込みホストの親設定は合成に参加しない。合成が起きた場合 `/status` の `Setting sources` 行は `(remote + file, merged)` のように表示される。

- 「ポリシーキー」とは `wslInheritsWindowsSettings` と `managedSourcesBehavior` 以外の全設定キー。この 2 つだけを含む managed ファイル / MDM ポリシーは「ポリシーを配信していない」と見なされ、次のソースへ進む
- self-hosted 環境のランナーイメージ内 managed settings ファイルも、この規則に従って適用可否が決まる（従来記載の「server-managed settings が何も配信しない場合のみ読む」は `"first-wins"` 時の帰結）
- **全 admin ソースを横断して読むキー**には `env` に加え、v2.1.267 で **`maxEffortLevel`（どの admin ソースであれ最も低いキャップが適用される）** が加わった。開発者が自分の設定や `--settings` でさらに低いキャップを置いた場合はそちらが適用され、**どのソースからもキャップを緩めることはできない**
- `forceLoginGatewayUrl`・`gatewayInternalNetworks`（v2.1.268+）と `forceLoginMethod: "gateway"` は**マシン上の managed ソースからのみ読まれ、server-managed settings に書かれていても無視される**（マシン側の値は server-managed settings が併存していても有効）

**キー単位の例外の詳細（2026-12-21 巡回で `server-managed-settings` ページを突合して追記）**

- **`policyHelper` が managed 設定を供給している場合、横断チェックが読むソースはその出力だけになる**（例外は `forceRemoteSettingsRefresh` で、これは起動時に admin ソースから直接読まれる）。**ロック系キーを MDM / managed ファイル側にも置いている構成は、`policyHelper` 導入で無効化されうる**
- **`env` の「テレメトリ単位」**: `OTEL_EXPORTER_OTLP_*`（エクスポータ）・`OTEL_LOG_*`（内容キャプチャのトグル）・`OTEL_LOGS_EXPORTER`・`ENABLE_BETA_TRACING_DETAILED` / `BETA_TRACING_ENDPOINT` は**変数単位ではなく一括で、いずれか1つでも設定した最上位ソースに従う**。`otelHeadersHelper`（資格情報キー）を配信するソースもこの単位を占有するが、**変数が実際に効くのは自分が選択ソースのときだけ** — 選択されなかったソースは**1つも寄与しないまま下位ソースの穴埋めもブロックする**。結果として**エクスポータのエンドポイントと資格情報が別ソースから組み合わさることは決してない**（テレメトリが無言で止まる典型パターン）
- **資格情報とペアのルーティング変数**: `apiKeyHelper` / `otelHeadersHelper` のような「選択ソースのみ有効」な資格情報キーとペアで置かれたルーティング変数は、**そのソースがスロットを取ったときだけ**寄与する
- **`allowedProviders`**: マシン上のリストと server-managed のリストは**合成される**（v2.1.285+）
- **一次サインインキー** `forceLoginOrgUUID` と `forceLoginMethod` の `"claudeai"` / `"console"` は例外扱い。**全クライアントが v2.1.299 以降になるまでは MDM / managed ファイルと server-managed の両方に置く**
- **マシンの `apiKeyHelper` が効かなくなるケース（v2.1.314+）**: server-managed settings が選択ソースのとき、**マシンの managed ファイル / MDM の `apiKeyHelper` は無効**になる。そのうえで ①マシン側がクラウドプロバイダを有効化しているか、いずれかのソースが Anthropic 以外の API アドレスを設定しており、かつ ②server-managed 側がヘルパーも Anthropic の API アドレスも指定していない、の両方が成り立つと、**保存済み claude.ai ログインを使うセッションでプロンプトが拒否される**。解消にはヘルパーとその API アドレスを有効なままにするか、server-managed に Anthropic の API アドレスを明記するか、マシン側からヘルパーを外す

#### claude.ai の managed settings エディタは「スキーマエラー」を出しても保存してよい（**2027-01-02 巡回で新規収載。本文が全面改稿された箇所**）

claude.ai の managed settings エディタは、保存前に JSON を**公開済みの Claude Code 設定スキーマ**に照合する。このスキーマは**リリースに遅れることがある**ため、`settings-reference` に載っている正規のキー・値や `hooks` のイベント名を書いても `Errors detected in schema. Settings may not work as expected.` が出る。

- **下線が引かれた箇所が、正規の[設定値](https://code.claude.com/docs/en/settings-reference.md#all-settings)または[フックイベント](https://code.claude.com/docs/en/hooks.md#hook-events)であり、かつキーの重複でないなら、`Save with errors` を押してよい**。スキーマ警告は保存をブロックしない
- 実際の検証は **Claude Code 側がロード時に行う**（不正なキー・値はそこで弾かれる）
- 関連するエラーメッセージは `errors` ページの一覧にも収載された（**2027-01-02 巡回で追記**）

> **ハーネス運用上の含意**: 新しいキーを配信する手順書に「エディタがエラーを出したら設定が間違っている」と書かないこと。**エディタのスキーマ遅延と本当の設定ミスは、エディタの表示では区別できない**。判断は `settings-reference` の記載と、配信後の `claude doctor` / invalid-settings ダイアログで行う。
>
> **2027-01-02 巡回の注記**: この節より前の本文には、保存ボタンのラベルが **`Update with errors` / `Add with errors`**（既存設定の有無で変わる）と書かれていたが、**今回の改稿で `Save with errors` 一本に置き換えられた**。specs にラベルを収載していなかったため訂正は不要だったが、**UI 文言を手順書に引き写しているハーネスは差し替えが要る**。

#### 設定ファイルのホットリロード

Claude Code は設定ファイルを監視し、変更を検知するとセッションを再起動せずに反映する（`permissions`・`hooks`・`apiKeyHelper` 等の資格情報ヘルパーを含む）。対象は user / project / local / managed。検知した設定ファイル変更ごとに [`ConfigChange` フック](https://code.claude.com/docs/en/hooks#configchange)が走る（MDM や claude.ai コンソールから届く managed 設定では走らない。それらはスケジュールに従って実行中セッションへ届く）。

**セッション途中で新規作成した設定ファイル**も、そのフォルダがセッション開始時に存在していればロードされる。**プロジェクトの `.claude/` フォルダについては、同一セッション中にフォルダごと作成した場合でもロードされる**。

#### Managed ドロップインディレクトリ

`managed-settings.d/` ディレクトリで複数チームが独立したポリシーフラグメントをデプロイ可能（v2.1.83）:

```
/Library/Application Support/ClaudeCode/     # macOS
├── managed-settings.json                     # メインポリシー
└── managed-settings.d/
    ├── security-team.json                    # セキュリティチームのポリシー
    └── platform-team.json                    # プラットフォームチームのポリシー
```

マージ順序は `managed-settings.json` → ディレクトリ内 `*.json` のアルファベット順（`01-` 等の数値プレフィックスで順序制御可。隠しファイルと `.json` 以外は無視）。キー衝突時の合成ルール（2026-11-12 巡回で収載）: 単一値 = 後勝ち / リスト = 結合＋重複除去 / `env`・`sandbox` 等のネストオブジェクト = キー単位で再帰マージ / `fallbackModel` = チェーン丸ごと置換 / `extraKnownMarketplaces`・`managedMcpServers` = 同名エントリ丸ごと置換 / `modelPicker` = 丸ごと置換。

### 2.3 主要設定キー一覧

| キー | 説明 |
|:--|:--|
| `permissions.allow` | 許可するツール使用ルール配列。**v2.1.166** で MCP 以外の glob 使用は拒否されるようになった。**v2.1.178** で `Tool(param:value)` 構文（`*` ワイルドカード可）によるツール入力パラメータマッチをサポート（例: `Agent(model:opus)`）。**v2.1.214** で単一セグメント `dir/**`（`Edit(src/**)` 等）の allow ルールは `<cwd>/dir` のみにマッチするよう修正（従来はツリー内任意の同名ディレクトリに誤マッチ）。`deny`/`ask` は従来通り任意深度マッチ。**v2.1.325 以降、スケジュールタスク・`/loop` は `allowed-tools` または hooks を宣言するスキルの実行前に確認を求める** — 無人実行させるには `Skill(name)` を本キーに追加する |
| `permissions.deny` | 拒否するツール使用ルール配列。**ビルトインツールは `Tool(param:value)` でトップレベル入力パラメータを対象にできる**（`deny` と `ask` のみ。例: `Agent(model:opus)` / `Agent(isolation:worktree)` / `Bash(run_in_background:true)`。allow ルールは「パラメータ1つが安全でも呼び出し全体が安全とは限らない」ため各ツール固有の specifier 構文のまま）。**MCP ツールのパラメータ指定も設定ファイルに書ける（v2.1.352+。【最重要・2026-12-24 巡回で再反転を検出】2026-12-20 巡回で「設定ファイルには書けず `--disallowedTools` 専用」と訂正したのは誤りで、今回 `permissions` 本文に `Match a parameter on an MCP tool` 節が新設され、`mcp__<server>__<tool>(param:value)` を**設定ファイルの `deny` / `ask` に書けること**が明記された）**: 例 `"deny": ["mcp__github__create_pull_request(repo:acme-private*)"]`。**MCP ツールのパラメータ一致はビルトインツールより緩く、ハーネス設計上は「広く当たる」方向に倒れる**: ①**パラメータ名・値とも大文字小文字を無視**する、②値が**文字列・数値・真偽値のリスト**なら**いずれか1要素が一致すれば適用**、③値が**オブジェクト、またはオブジェクトを含むリスト**なら**書いた値を照合せずに適用される**（＝事実上そのパラメータがオブジェクトである限り無条件ブロック）。**逆にビルトインツール側は v2.1.352 以降も厳格**で、**値が文字列・数値・真偽値のときだけ**パラメータ一致が使え、`*` ワイルドカードを使わない場合は**値全体に一致**する必要がある（`*` は「ほとんどのツール」で使えるという留保付きの表現に変わった）。**読み飛ばされるのは「1ツール＋1パラメータ」の形から外れた場合だけ**で、サーバー全体を指す `mcp__github(repo:x)`、ツールパターンの `mcp__github__*(repo:x)`、および**括弧付きの MCP `allow` ルール**が該当する（invalid-settings ダイアログと `claude doctor` に列挙され、エラーメッセージは `Parentheses in an MCP rule work only in deny and ask rules on one tool`）。allow ルールが各ツール固有の specifier 構文のままなのは、「パラメータ1つが安全でも呼び出し全体が安全とは限らない」ため。 **v2.1.166** でツール名位置の glob パターン（`"*"` で全ツール deny 等）をサポート。未知ツール名は起動時に警告 |
| `permissions.ask` | 確認を求めるツール使用ルール配列。`deny` と同じく **v2.1.352 から MCP ツールのパラメータ指定**（`mcp__<server>__<tool>(param:value*)`）が使える。**v2.1.352 以降、auto モードは安全性チェックが危険と判断した再帰削除を `ask` ルールが覆っていてもブロックする**（ブロック後にユーザーが許可を選ぶと、その時点で `ask` ルールのプロンプトが開く） |
| `permissions.denyInsteadOfPrompting` | **v2.1.319 で追加、2026-11-11 巡回で settings-reference 正式収載を確認**。`true` にすると権限プロンプトで待つはずのツール呼び出しを拒否してターンを継続する（誰も見ていないセッションを止めないため）。ターミナルセッション・サブエージェント・チームメイトで有効。スコープは **User または managed**（`~/.claude/settings.json` か `--settings` の `true` は、managed ソースが `false` を設定していても尊重される） |
| `permissions.defaultMode` | デフォルト権限モード。v2.1.200 で `default` モードの表示名が「Manual」に変更（`"manual"` も `default` と同義で受理）。**v2.1.257 以降、`auto` に加えて `bypassPermissions` も project / local 設定からは有効にならない**（user / managed 設定に置くか `--permission-mode` で指定する。v2.1.257 より前は `bypassPermissions` は任意の設定ファイルから有効だった）。VS Code 拡張が開始する会話では user / managed / `--settings` の値のみ読まれる |
| `permissions.additionalDirectories` | 追加ワーキングディレクトリ。**サンドボックス既定の書き込み可能パスにも含まれる**（2026-08-31 時点の公式ドキュメント改訂で明文化）: 既定では作業ディレクトリ・セッション一時ディレクトリ（`$TMPDIR`）・`--add-dir` / `/add-dir` で追加したディレクトリに加え、本キーのディレクトリにもサンドボックスコマンドが書き込める。ファイルアクセス権のみを与え skills / commands / subagents は読み込まない点は従来通り（`skills-and-commands.md` 参照）。**v2.1.325 以降、read-only な git コマンドも「プロジェクトのリポジトリでも信頼済みでもないリポジトリ」では確認を求める** — プロンプトなしで実行させるには `--add-dir` / `/add-dir` でそのリポジトリを指名する（本キーの `additionalDirectories` 設定では回避できない） |
| `permissions.blockWritesOutsideWorkingDirectories` | **v2.1.314 で追加**（2026-11-03 時点で settings-reference に正式収載）。`true` にすると Write / Edit / NotebookEdit が**全権限モードで**（bypassPermissions 含む）ワーキングディレクトリ外のパスを拒否する。シェルコマンド・MCP ツール・フックが起動するプログラムは制限しない（シェルの書き込み制限はサンドボックスを使う）。有効化すると `EnterWorktree` / `ExitWorktree` ツールも削除または拒否される。**スコープは `Any file`**で、`blockReads` 同様**いずれかのスコープの `true` が managed の `false` より優先**される（リポジトリは自分に対して有効化できるが解除はできない）。Claude Code 自身の一部ファイル（プランファイル・スクラッチパッド・バックグラウンドセッションの `tmp`・当該プロジェクトの auto memory の `.md`）は書き込み可能のまま。逆に**設定ファイルへの書き込みはワーキングディレクトリ内でも拒否**される（設定ファイルがブロック自体を解除できてしまうため。手で編集する）。リポジトリ設定（`.claude/settings.json`、git 追跡されている `settings.local.json`）だけが追加した `additionalDirectories`、ワーキングディレクトリ外に作られた `isolation: worktree` サブエージェントの worktree、リポジトリ設定が指定した `autoMemoryDirectory` への書き込みも拒否。通過させるには `/add-dir` / `--add-dir` / user・managed 設定の `additionalDirectories` でワーキングディレクトリとして追加する（**allow ルールでは通せない**。サブエージェント worktree はリポジトリルートの `.claude/worktrees` を `/add-dir` する）。クラウドセッションではコンテナ自体が境界のため適用されないことがある。managed 設定の `permissions` オブジェクトが読めない場合は fail-closed でブロックが有効になる |
| `permissions.disableBypassPermissionsMode` | `bypassPermissions` モード無効化 |
| `permissions.blockReadsOutsideWorkingDirectories` | （v2.1.257 で追加、**v2.1.260 で settings リファレンスに正式収載**）作業ディレクトリ外のファイル読み取りを **`bypassPermissions` を含む全権限モード**でブロックする（Read / Grep / Glob / LSP）。`cat` 等の認識済みファイルコマンドを使う Bash コマンドは、auto モードや `bypassPermissions` モードでも確認プロンプトが出る。**スコープは `Any file`**（いずれかの設定ソースが `true` なら有効。リポジトリのコミット済み設定でプロジェクト単位に有効化できるが、既に有効なブロックの解除はできない）。auto モードの初回の作業ディレクトリ外読み取りプロンプトで「ブロックする」を選ぶと Claude Code が本キーに `true` を書き込む。サンドボックス有効時は、サンドボックスコマンドからのホームディレクトリ・マウントボリュームルートの読み取りも拒否し、サンドボックス外での再試行は `bypassPermissions` モードでも承認を求める（`sandbox.filesystem.denyRead` にパスを列挙する代わりに使える）。`~/.claude/` 配下の skills / plugins / rules / agents / commands / `CLAUDE.md` は読める。リンクされた git worktree（セッション途中で入ったものを含む）では共通 `.git` ディレクトリは読み書き可能なまま。**いずれかのスコープの `true` は managed ソースの `false` よりも優先される**（2026-10-09 ドキュメント改訂で settings の優先規則表に明文化）。**セッション途中でキーを削除してもファイルツールのブロックは実行中セッションで継続**: 解除するには設定している全設定ファイルからキーを削除し、各実行中セッションを再起動する（2026-11-04 ドキュメント改訂で明文化）。**【2026-12-27 巡回で収載。重要な限界】本キーは MCP サーバーが自ら開くファイルを制限しない**（公式 `permissions` 本文に明記。サーバー側プロセスのファイルアクセスはファイルツールの経路を通らないため。対策は `specs/claude/mcp.md` §「`Read` / `Edit` ルールは MCP サーバーが自ら開くファイルをカバーしない」を参照） |
| `permissions.webFetchAllowRulesSkipAsk` | **v2.1.345 で追加**（Managed設定のみ。2026-12-13 巡回で反映）。`true` にすると、`permissions.allow` で許可した WebFetch 対象サイトを**他の全サイトを ask にするルールがあっても確認なしで fetch** する。「原則確認・許可リストのみ自動」という運用を組織ポリシーで作れる |
| `hooks` | ライフサイクルフック設定 |
| `disableAllHooks` | 全フック無効化 |
| `allowManagedHooksOnly` | Managed フックのみ許可（Managed設定のみ） |
| `allowedHttpHookUrls` | HTTP フック許可URL |
| `httpHookAllowedEnvVars` | HTTP フック許可環境変数 |
| `env` | 環境変数設定。**v2.1.251 以降、project / local 設定の `env` からは「チェックアウトしたリポジトリに委ねるべきでない変数」を設定できない**（該当変数は破棄され `claude --debug` で確認できる警告が出る。シェル・user 設定・managed 設定で設定する）。対象は ①Claude Code が自分のファイルを置く場所を決める変数（`CLAUDE_CONFIG_DIR` / `CLAUDE_CODE_TMPDIR` および `HOME` / `TMPDIR` / `TMP` / `TEMP` / `XDG_*` 系）、②セッション内容を外部へ書き出す変数（`OTEL_LOG_RAW_API_BODIES`、詳細ベータトレーシングの `ENABLE_BETA_TRACING_DETAILED` / `BETA_TRACING_ENDPOINT`）、③起動・同期の挙動を変える変数（`CLAUDE_CODE_PROCESS_WRAPPER` / `CLAUDE_CODE_SYNC_SKILLS` / `CLAUDE_CODE_SYNC_PLUGINS` / `CLAUDE_CODE_PLUGIN_CACHE_DIR` / `CLAUDE_CODE_PLUGIN_SEED_DIR`）。v2.1.251 より前は、`HOME` / `XDG_CONFIG_HOME` と ③ を除きすべて project / local 設定から設定できた。`CLAUDE_CODE_RESTRICTED` は起動環境からのみ読まれ、どの設定ファイルの `env` でも無視される。managed / project 設定由来の `ANTHROPIC_CUSTOM_HEADERS` は、認証・組織/テナント・ルーティング・API 挙動系ヘッダ（`Authorization` / `Host` 等）を設定する場合、v2.1.251 以降は適用前にユーザー承認を要求する。**v2.1.282 以降、project / local 設定の `env` からは OpenTelemetry エクスポートを有効化・設定する変数（`CLAUDE_CODE_ENABLE_TELEMETRY`、エクスポータ / エンドポイント指定、`OTEL_LOG_*` などのコンテンツキャプチャ系）も無視される**（一部のオフ値を除く。テレメトリはリポジトリでなく管理者・ユーザーが統制すべきという整理。無視された変数・テレメトリをオフにした変数は起動時通知と `/status` / `claude doctor` に一覧表示される。公式 settings-reference に「Variables Claude Code ignores in `env`」節が新設）。**Windows 系変数**（`SystemRoot` / `ComSpec` / `ProgramData` / `LOCALAPPDATA` / `PATHEXT` / `PSModulePath` / `ProgramFiles` 系）も project / local からは設定不可（2026-10 ドキュメント改訂で明文化）。また **Claude Desktop アプリやセルフホスト環境のランナーがセッションを起動する場合は、ランナーが組み立てた起動環境が優先**され、起動環境が既に設定している変数はどの設定ファイルの `env` 値でも上書きされない（無視された変数はデバッグログに記録される） |
| `maxProseWidth` | ワイドターミナルで Claude の散文（プローズ）出力の表示幅を制限する（テーブル・コードブロックは全幅を維持）。v2.1.282 以降 |
| `model` | デフォルトモデル上書き |
| `availableModels` | 選択可能モデル制限。エントリはモデルファミリー（`sonnet`）・バージョン接頭辞（`claude-sonnet-4-5`）・完全なモデルID のいずれでも一致する。**バージョン接頭辞は「もう1セグメント伸ばした後続モデルID」にも一致する**ため、`claude-fable-5` は Fable 5 / 5.1 / 5.2 のすべてを許可し、特定バージョンだけに絞るには `claude-fable-5-1` のように書く（2026-09-02 の公式ドキュメント改訂で明文化、2026-11-12 巡回で 5.2 を確認）。ファミリーエイリアス（`opus` / `sonnet` / `haiku` / `fable`）は**許可リストが通常の解決先を許すならそのモデルに解決**し、ブロックされている場合のみ許可リスト内の最新版に置換されて要求モデルと置換モデルを示す通知が出る。なお `fable` エイリアスの解決先は **Claude apps gateway セッションでは Fable 5**、それ以外では **Fable 5.2**（v2.1.321 / 2026-11-09 で Fable 5.1 から変更。`ANTHROPIC_DEFAULT_FABLE_MODEL` で上書き可）。**`best` エイリアスは `opus` と同じモデルに解決**（従来の「Fable 利用可能なら fable の解決先」から 2026-11-11 巡回時点のドキュメントで変更確認）。`claude-fable-5-2` を配信していないゲートウェイは同モデルへのリクエストを拒否するため、配信済みゲートウェイで使う場合は `/model claude-fable-5-2` と明示する。保存済みの Fable 5.1 選択は `fable` エイリアスへ自動移行される（対象は Pro / Max / Ultra / Team / Enterprise。Pro / Max / Ultra は v2.1.321 以降の初回起動時に移行し「(auto-updated)」を一度だけ表示、Team / Enterprise は組織設定待ちで表示なし・次セッションから適用。移行後は Fable 5.2 の既定 effort で開始。Console アカウント・サードパーティプロバイダ・project / local / managed 設定の `claude-fable-5-1` は移行されない。Fable 5.1 に戻すには `/model claude-fable-5-1`。v2.1.321 changelog、2026-11-12 巡回で詳細反映）。Fable 5.2 は v2.1.321 以降で利用可。**Mantle model IDs（2026-11-12 巡回で反映）**: `anthropic.` で始まるエントリは `/model` ピッカーにカスタムオプションとして追加され、Bedrock Mantle エンドポイント有効時は一致するエントリがそこへルーティングされる。Mantle ID はファミリー名を内包するため具体エントリ扱いとなり、同ファミリーのワイルドカード（ファミリー）エントリを無効化する（併記したい場合は version prefix / 完全 ID を別途列挙する） |
| （組織 effort 上限） | 設定キーではなく Enterprise の admin コンソール側の機能（v2.1.195 以降）。カスタムロール単位・モデル単位に最大 effort レベルを設定でき、上限超のレベルは `/effort` ピッカーに出ず、`--effort` / `/effort` で指定しても上限に丸められる。プレーンテキスト `--print` では stderr に警告が出る。対話セッション・`json` / `stream-json` 出力・バックグラウンドエージェントでは警告は debug log に書かれる（2026-11-12 巡回で記述修正）。複数ロールが同一モデルを許可する場合は最も緩い上限が適用。組織のモデル制限と同じ経路で配信される |
| `modelOverrides` | モデルIDマッピング |
| `modelPicker` | `/model` ピッカーに並べるモデルを自前の順序・ラベルで指定（v2.1.242 以降）。`options` 配列（各行に必須 `model` と任意 `label` / `description` / `behavesAs`）と任意の `replaceBuiltInOptions`（既定 `false`）を持つ。`behavesAs`（v2.1.257 以降）は使用中バージョンが知らない新しいモデルIDのエントリに既知モデルID（例 `claude-opus-4-8`）を指定し、そのモデルの能力・effort 既定を適用させる（未知モデル扱いを回避）。`model` は `--model` と同じ表記を受理（エイリアス・Anthropic モデルID・Bedrock / Vertex / Foundry 形式ID）。`replaceBuiltInOptions: true` で組み込みラインナップ・`availableModels` 由来行・ゲートウェイ探索結果・`ANTHROPIC_CUSTOM_MODEL_OPTION` を全て隠し、**Default** と現在使用中モデルの行だけを残す。`false` なら組み込みの後ろに追記。提供不可の行は落とされ、選択不可の行は理由付きでグレーアウト、全行が残らなければ組み込みラインナップに戻る。`availableModels` の許可リストは引き続き適用される。**スコープは User or managed**（managed / `--settings` / user のうち最上位のものが丸ごと採用され、project / local では無視。ラインナップのマージは行われない） |
| `promptCacheTtl` | メイン会話（対話 / `-p` / Agent SDK ターンと、それらにインラインで走るヘルパー）のプロンプトキャッシュ TTL。`"5m"` / `"1h"`。未設定時は各リクエストの既定 TTL。1h はキャッシュ書き込み単価が高くなる。優先順位は `FORCE_PROMPT_CACHING_5M` > `CLAUDE_CODE_PROMPT_CACHE_TTL` > 本キー > `ENABLE_PROMPT_CACHING_1H`。v2.1.242 以降 |
| `subagentPromptCacheTtl` | メイン会話**以外**（サブエージェント、ワークフロー、コンパクションやセッションタイトル等のバックグラウンド / ヘルパーリクエスト）のプロンプトキャッシュ TTL。`"5m"` / `"1h"`。サブエージェント・ワークフローエージェント・エージェントチームのイン・プロセスメイトはメイン会話と別の TTL バケットに入るため、Claude サブスクリプションでも既定は 5 分。`"1h"` で 1 時間保持。優先順位は `FORCE_PROMPT_CACHING_5M` > `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` > 本キー > `ENABLE_PROMPT_CACHING_1H`。v2.1.242 以降 |
| `autoContinueAtUsageLimit` | claude.ai の利用上限で停止した後、セッションを開いたまま待機しリセット後に自動で作業を継続する（既定 `true`、v2.1.234 以降）。**スコープは User or managed**（user / `--settings` / managed のみ読む）だが、それらのいずれも設定していない場合に限り project / local 設定が指定するとオフ扱いになる（無視されない唯一の例外）。`/config` の **Continue automatically at usage limit** はユーザー設定に書き込み、managed / `--settings` が指定している間は行自体が隠れる |
| `fallbackModel` | プライマリモデルが overloaded / unavailable 時に順番に試行する fallback モデルを最大 3 つまで設定。`--fallback-model` フラグは v2.1.166 からインタラクティブセッションにも適用（v2.1.166） |
| `advisorModel` | **【非推奨。2027年1月に停止】**（v2.1.353 で `experimental` → `deprecated` に変更。2026-12-20 巡回で反映）**停止日**: Claude サブスクリプション / Anthropic Console アカウントは **2027-01-05 UTC**（AWS Marketplace 経由請求の Enterprise 組織は 2027-01-20 UTC）、Claude Platform on AWS / Claude Models on Google Cloud (Anthropic managed) は **2027-01-20 UTC**（v2.1.353+）。**公式見解は「Claude Code は advisor なしで動くよう最適化済みなので、`/model` で単一の強いモデルを選ぶことを推奨」**。停止後も使い続けるには `CLAUDE_CODE_ENABLE_DEPRECATED_ADVISOR=1`（v2.1.353+）。**ハーネス観点: `advisorModel` / `/advisor` / `--advisor` を前提にした設定は2027年1月までに撤去し、メインモデルの選択に寄せる。**以下は停止までの仕様。Advisor ツールのモデル設定。メインモデルより強力なモデルをアドバイザーとして併用し、方針決定・エラー行き詰まり・完了宣言前などの要所で Claude が相談する。`/advisor` コマンド / `--advisor` フラグでも設定可。Anthropic API / Claude Platform on AWS / Claude Models on Google Cloud (Anthropic managed) で利用可（後2者は v2.1.300+ が必要で feature flag 取得も不要。2026-11-15 巡回で反映）。Amazon Bedrock / Google Cloud Agent Platform / Microsoft Foundry は不可。アドバイザーはメインモデル以上の能力が必要。**ペアリング検証は2段階（2026-09-15 リファレンス改訂で明文化）**: ①Claude Code がリクエスト前に検証し、表で「rejected」の組み合わせはアドバイザーを付けずに送信（`/advisor` 出力と通知で表示。サブエージェント自身のモデルがペアリングを満たせばそちらでは使われる）、②API 側でも再検証され、クライアントが通す一部の組み合わせ（例: メイン Sonnet 5 + アドバイザー Opus 4.6、メイン Opus 5 + Opus 4.7/4.8、メイン Fable 5.1 + Fable 5）は**全リクエストが API エラーで失敗**する（`/advisor` で変更するまで復旧しない）。主な許容ペア: Opus 5.5 / Opus 5 メインは Fable / Opus 5 以降のみ、Sonnet 5.5 メインは Fable / Opus 5 以降 / Sonnet 5.5、Sonnet 5 / Haiku 5.5 メインは Fable / Opus 4.7 以降 / Sonnet 5 以降 / Haiku 5.5、Haiku 4.5 / Sonnet 4.6 メインは Fable / Opus / Sonnet / Haiku 5.5、Opus 4.7/4.8 メインは Fable / Opus 4.7 以降 / Sonnet 5.5（Sonnet 5.5 アドバイザーは v2.1.287+。Haiku 5.5 のメイン / アドバイザー利用は v2.1.293+。Haiku 4.5 はアドバイザー側には不可。2026-11-15 巡回で反映）、**Fable メインのペア（2026-11-11 巡回で Fable 5.2 追加を確認）**: Fable 5 メインは Fable 5.2 / 5.1 / 5、Fable 5.1 メインは Fable 5.2 / 5.1、Fable 5.2 メインは Fable 5.2 のみ。Fable 5.2 は v2.1.321+、Fable 5.1 は v2.1.257+ が必要（2026-10-03 ドキュメント改訂でペアリング表が能力ランキング方式に再編。詳細表: https://code.claude.com/docs/en/advisor ）。メインモデル未満のランクのアドバイザーを指定してもセッションは起動し、起動時に `cannot advise` 警告を表示（バックグラウンドセッション以外）。呼び出し失敗時は `Advisor unavailable (<error_code>)` と表示される（Reviewed / Declined に続く第3の状態。2026-09-28 ドキュメント改訂）。組織の `availableModels` が除外するモデルの保存済みアドバイザーは呼び出されない。現在のメインモデルが非対応でもアドバイザーは保存され、対応モデルへ `/model` 切替後に有効化される（2026-09-22 ドキュメント改訂）。**Fable advisor は usage credits 課金（2026-11-12 巡回で反映）**: `/model fable` での一度きりの同意を済ませるまでは advisor としては適用されない — `/advisor fable` やピッカーでの選択は保存されず `/model fable` を案内し、`claude --advisor fable` は起動時に終了する。保存済みでも未同意ならリクエストは advisor なしで送信され、対話セッションで通知される |
| `effortLevel` | エフォートレベル。設定ファイルで指定できるのは `low` / `medium` / `high` / `xhigh` の4段階（`max` は設定ファイル不可でセッション限定、`ultracode` は別キー `ultracode` を使う）。**v2.1.251 以降は「保存済みレベルを持たないモデルに対する既定値」という位置づけ**に変わり、`/effort` は本キーではなく `modelSettings` に書き込む。同一設定ファイル内ではモデル別 `modelSettings` エントリが本キーより優先される。スキル / サブエージェントの frontmatter `effort` はセッションレベルを上書きする（環境変数は上書きしない） — **2026-10-30 model-config 改訂で適用範囲が明確化**: スキルの `effort` は**そのターンの終わりまで**（`context: fork` ならフォークされたサブエージェントの実行中）、サブエージェントの `effort` はそのサブエージェント実行中に適用され、起動時・保存済み・セッション中のどのレベル指定よりも優先される（`CLAUDE_CODE_EFFORT_LEVEL` 設定時はそちらが優先）。**effort 解決順も同改訂で 5 段階に細分化**: ①`CLAUDE_CODE_EFFORT_LEVEL` → ②セッション中の選択（`/effort`・`/model` ピッカー・`applyFlagSettings()`）→ ③`--effort` 起動フラグ → ④設定ファイル（モデル別保存値・`effortLevel`）→ ⑤モデル既定（従来は①〜③が一括りだった）。Managed 設定に置いても**強制ではなく既定値**で、`/effort` や `--effort` でセッション単位に変更可能。モデル別対応レベル: Fable 5.1 / Fable 5 / Opus 5.5 / Sonnet 5.5 / Haiku 5.5 / Opus 5 / Sonnet 5 / Opus 4.8 / Opus 4.7 は `low`〜`max`、Opus 4.6 / Sonnet 4.6 は `xhigh` を除く4段階（未対応レベル指定時は直下の対応レベルにフォールバック）。既定は `high`（**Opus 5.5 / Sonnet 5.5 / Haiku 5.5 は `medium`**、Opus 4.7 は `xhigh`。組織が[組織既定モデル](https://code.claude.com/docs/en/model-config#organization-default-model)に既定 effort を設定している場合はそのモデルでその値が既定になる）。**v2.1.280 での適用範囲変更**: user 設定（`~/.claude/settings.json`）の本キーは「per-model 化以前に `/effort` が書いていた旧形式」の扱いとなり、**Opus 5 / Fable 5.1 以前のモデルにのみ適用**される。Opus 5.5 以降の新モデルは本キーを無視し、`/effort` 等で `modelSettings` にレベルが保存されるまで各モデル既定で動く。project / local / managed / `--settings` の本キーは従来どおり全モデルに適用。**`ultrathink` キーワード（v2.1.311 で effort 連動化）**: 対話端末のプロンプトに含めるとそのターンを `xhigh` effort で実行する（Opus 5.5 / Sonnet 5.5 / Haiku 5.5 / Fable 5.1、Anthropic API 経由のみ。Bedrock 等では引き上げ不可。応答中に入力するとターンの残りを引き上げ）。引用符・括弧・ファイルパス・コマンド内や `/` 始まりプロンプトでは無効。`CLAUDE_CODE_EFFORT_LEVEL` / `maxEffortLevel` / 組織 effort 上限が `xhigh` 未満なら適用されない。レインボー表示は実際に effort を上げられる場合のみ。"think" / "think hard" / "think more" はキーワードではない |
| `modelSettings` | **v2.1.251 で追加**。モデルごとに effort レベルを保存するオブジェクト。型は「モデル名 → `effortLevel`（`"low"` / `"medium"` / `"high"` / `"xhigh"`）、`maxEffortLevel`（v2.1.267 で追加。そのモデルの effort 上限）、`autoCompactWindow`（**v2.1.288 で追加**。`100000` 以上（2026-11-20 改訂で上限 1M の記載撤廃）または `"auto"`。`/autocompact` がここに保存し、そのモデルについて同一ファイルのトップレベル `autoCompactWindow` より優先）の任意の組み合わせを持つオブジェクト」。既定は未設定。インタラクティブセッションで `/effort low|medium|high|xhigh` を実行するか `/model` ピッカーの effort スライダを動かすと、Claude Code が**使用中モデルのエントリとして user 設定に自動で書き込む**ため手で編集する機会は少ない。キーは `claude-opus-5-5` のような正規名で書かれ、そのモデルのエイリアス・日付サフィックス付き ID・`[1m]` 付き ID・認識済みプロバイダ固有 ID が同じエントリにマッチする。VSCode 拡張のモデルピッカーでの effort 選択も同様に保存される（v2.1.280 ドキュメント改訂で明文化）。`/effort auto` で使用中モデルのエントリのみクリアされる。**優先順位**: 同一設定ファイル内ではモデル別エントリ > `effortLevel`。ファイル間ではモデルごとに独立して解決され、「そのモデルのエントリまたは `effortLevel` を設定している最上位の設定ファイル」が決める（したがって managed の `effortLevel` は user 設定の保存済みレベルに勝つ）。`ultracode` はこれらすべてに優先する。スコープ: Any file |
| `maxEffortLevel` | **v2.1.267 で追加**。セッションが使える [effort レベル](https://code.claude.com/docs/en/model-config#adjust-effort-level)の**上限**を設定する（下位レベルは引き続き選択可）。上限を超える指定は上限値で実行される — `/effort`・`/model` ピッカー・`--effort`・`CLAUDE_CODE_EFFORT_LEVEL`・モデル既定値に加え、**スキル／サブエージェントの `effort:` frontmatter も対象**（2026-09-13 リファレンス改訂で明文化）。**Claude Code がリクエスト前にクライアント側で適用するため、Amazon Bedrock / Google Cloud's Agent Platform / Microsoft Foundry でも効く**（従来の組織 effort 制限は Enterprise プラン限定だった）。型は `"low"` / `"medium"` / `"high"` / `"xhigh"` / `"max"` の文字列（`"max"` は実質キャップなし）。既定は未設定。スコープ: Any file — managed に置けば組織強制になるが、**複数スコープが設定した場合は最も低いキャップが適用される**ため、ユーザーは自分でさらに厳しくはできても緩めることはできない。モデル別に指定する場合は `modelSettings.<model>.maxEffortLevel` に置く（そのエントリは同一設定ソース内でのみトップレベル値を置き換える。`"max"` を置けばそのソースのキャップから除外できるが、他ソースのキャップは適用される）。組織の effort 制限と併用時は**低いほうが適用**。ultracode との関係は **v2.1.284 で変更**: `xhigh` 未満のキャップがあってもセッションはキャップ値で走り **ultracode は有効のまま**（v2.1.284 より前はキャップで ultracode が無効化され `/effort` からも消えていた） |
| `lockedEffortLevel` | **v2.1.340 で追加**（Managed設定のみ。2026-12-13 巡回で反映）。組織の effort レベルを**固定**する。`maxEffortLevel`（上限キャップ）と違い、ユーザーが上下いずれにも変更できなくなる。**ハーネスで `/effort` やスキル frontmatter の `effort` に依存する場合、この設定下では効かない**点に注意 |
| `ultracode` | セッションを [ultracode](https://code.claude.com/docs/en/workflows#let-claude-decide-with-ultracode)（実質的なタスクごとに Claude が動的ワークフローを自動計画）オンで開始する Boolean。既定は未設定＝オフ。スコープ: Any file。**v2.1.284 で「effort レベルとは独立したトグル」に再定義**: 本キーはセッションの effort レベルを変えず、ultracode はセッションがどのレベルで走っていてもオンにできる（要件は dynamic workflows 有効＋モデルが `xhigh` 対応であること。effort キャップは ultracode を無効化しない）。`/effort ultracode`（オン）/ `/effort ultracode off`（オフ。本キー `true` のセッションでも一時的にオフ可）、`/effort` スライダの **Tab** キーでもトグル可能（いずれも v2.1.284+、セッション限定）。一方 `--effort ultracode` フラグと Agent SDK の `effortLevel: "ultracode"` は**オンにすると同時にレベルを `xhigh` に設定**する（v2.1.203+）。v2.1.284 より前は ultracode オン＝`xhigh` 強制で、別レベルを選ぶとオフになっていた。`disableWorkflows: true`（managed）でワークフローを無効化すると ultracode も使用不可。ultracode 単体を禁止する managed 設定はない（従来の「`xhigh` 未満の effort キャップで実質禁止」も v2.1.284 で不可能になった） |
| `autoMode` | Auto Modeの分類器設定。`environment`, `allow`, `soft_deny`, `hard_deny` 配列で構成。共有プロジェクト設定からは読み込まれない。v2.1.118 で `"$defaults"` を配列に含めることで組み込みルールを置換せず追加可能。v2.1.136 で `hard_deny` 追加: ユーザー意図や allow 例外に関わらず無条件にマッチアクションをブロック |

> **（2026-12-22 巡回で収載。最重要）auto モードでは Claude が拒否ルールを読める＝ルール文は秘匿情報ではない**: 公式 `auto-mode-config` ページに **「Claude can read your deny rules」** 節が新設された。auto モードでは、**ブロックされる操作を避けられるように Claude が設定から拒否ルールを読む**。対象は **`autoMode.hard_deny` / `autoMode.soft_deny`（user および managed 設定）** と **`permissions.deny`（user / project / managed 設定）**。
>
> **Claude は応答の中でルールを引用しうるため、ルール文にシークレットを書いてはならない**（公式の明示）。
>
> **ハーネス観点**: 拒否ルールのパターンに**本番ホスト名・内部 URL・バケット名・認証情報の断片**を書く設計（`Bash(aws s3 cp * s3://acme-prod-secrets/*)` のような実体を含む deny ルール）は、**auto モードのセッションでその文字列がモデルに渡り、応答に現れうる**。秘匿したい識別子はルールに直書きせず、ラッパースクリプト側や `deny` の広いパターン（`Bash(aws s3 cp:*)`）に寄せること。**managed 設定に置いても Claude からは読める**点に注意（managed は「ユーザーが変えられない」統制であって「モデルに見えない」統制ではない）。
>
> あわせて `"$defaults"` の記述が「配列のその位置に組み込みルールが展開される（前後に自分のルールを置ける）」から**「配列のどこに書いてもよい」**に簡略化された。
| （CLI）`--permission-prompts <host\|none>` | **v2.1.259**。print モードで権限プロンプトに誰が答えるかを指定する。既定の `host` は Agent SDK ホストまたは `--permission-prompt-tool` のツールへ転送、`none` は答える者がいない無人ホスト向けでプロンプトが出るはずの操作を自動的に拒否する。アクティブな権限モード（auto モードを含む）の判定自体は従来どおり働く。**2026-09-05 時点で公式 CLI リファレンスに収載済み** |
| `disableAutoMode` | `"disable"` で Auto Mode の有効化を阻止。`Shift+Tab` サイクルから除外し `--permission-mode auto` を拒否。v2.1.207 で Bedrock / Vertex / Foundry の Auto mode がオプトイン不要になったため、無効化はこの設定で行う。同版から `autoMode` はリポジトリ内 `.claude/settings.local.json` から読み込まれなくなった（`~/.claude/settings.json` を使用） |
| `disableWindowsBashCommandSplit` | **v2.1.335 で追加（Windows、Managed設定）**（2026-12-13 巡回で反映）。Pro / Max で `true` にすると Bash コマンドを1引数に保つ（コマンドライン全体を照合するセキュリティツール向け。長いコマンドは失敗し得る。v2.1.319 以降の CLI が必要）。**v2.1.340 で Windows の Bash バックスラッシュ扱いが Git Bash 準拠に変わった**ため、2重バックスラッシュを挿入する `PreToolUse` フックは削除すること（v2.1.341 以降そうしたコマンドの大半は拒否され、`rm` が誤ったファイルを削除し得る） |
| `useAutoModeDuringPlan` | プランモードで Auto Mode セマンティクスを使用（デフォルト: `true`＝auto モードが利用可能なら分類器がプラン中のシェルコマンドをレビュー）。共有プロジェクト設定からは読み込まれない。**managed ソース・`--settings`・`~/.claude/settings.json`・`.claude/settings.local.json` のいずれかの `false` でオフ**（ただし `--setting-sources` 等でその user / local ファイルを除外した場合は効かない。2026-11-04 ドキュメント改訂で明文化、**除外ファイルの無視は v2.1.314 以降**＝2026-11-05 巡回で版数要件を反映）。**【2026-12-24 巡回で収載】ソース別の効き方が3段に分けて明記された**: ①**managed settings / `--settings` の `false` は無条件にオフ**、②**user / local ファイルの `false` もオフにできるが、`--setting-sources` 等でそのファイルを除外すると効かない**、③**クラウドセッションは user / local ファイルの `false` を無視しうる**（＝`~/.claude/settings.json` に `false` を書いて分類器レビューを止める運用は、クラウドセッションでは担保にならない）。**【2027-02-16 以降、プランモードで分類器審査の代わりに権限プロンプトが出る場合がある】（v2.1.353 で告知。2026-12-20 巡回で反映）**: v2.1.348+ で、**①クラウドプロバイダ（Bedrock 等）/ Claude apps gateway のセッション、②リポジトリの設定ファイル外の環境変数で feature flag 取得を切っているセッション、③VS Code のテレメトリ設定オフのセッション**では、分類器が審査していたシェルコマンドに**承認を求めるようになる**。ビルトインの read-only コマンド集合と allow ルールで許可済みのコマンドはプロンプトなしで走る。**`dontAsk` モードからプランモードに入った場合は、承認が必要なコマンドは拒否される**。逆に、auto モードから直接プランモードに入った場合 / `-p`・Agent SDK で誰も承認できない場合 / 参加者のいない Desktop スケジュールタスク / クラウドスケジュールタスクでは（`dontAsk` 経由でない限り）この変更は適用されない |
| `defaultShell` | `!` コマンドのデフォルトシェル。`"bash"`（デフォルト）または `"powershell"`（Windows、`CLAUDE_CODE_USE_POWERSHELL_TOOL=1` 必要） |
| `otelHeadersHelper` | 動的OpenTelemetryヘッダー生成スクリプト。起動時と定期的に実行 |
| `apiKeyHelper` | カスタムAPIキー生成スクリプト。値はキャッシュされ、**①キャッシュ寿命（既定 5 分。`CLAUDE_CODE_API_KEY_HELPER_TTL_MS` で変更）経過後、②Anthropic API（LLM ゲートウェイ経由を含む）へのリクエストが `401` / `403` で失敗したとき**に再実行される。インタラクティブセッションで project / local 設定由来のコマンドは、ワークスペース信頼プロンプトを受け入れるまで実行されない |
| `customHeadersHelper` | **v2.1.341 で追加**（2026-12-13 巡回で反映）。モデルリクエストに HTTP ヘッダを追加するコマンドを指定する。**短命トークンを要求するゲートウェイ**向けで、`apiKeyHelper` が API キーを返すのに対しこちらは任意ヘッダを返す。`ANTHROPIC_CUSTOM_HEADERS` の静的指定では扱えないローテーションに対応できる |
| `autoMemoryEnabled` | オートメモリ有効/無効（デフォルト: true） |
| `autoMemoryDirectory` | オートメモリ保存先ディレクトリ |
| `cleanupPeriodDays` | セッション保持日数（デフォルト: 30）。`0` は全トランスクリプト削除+永続化無効。検証エラーで拒否されなくなった（v2.1.89で `0` の動作変更）。v2.1.117 で `~/.claude/tasks/`、`~/.claude/shell-snapshots/`、`~/.claude/backups/` もスイープ対象に拡張 |
| `idleCompaction` | `false` でアイドルコンパクションと**セッション resume 時の自動要約**を無効化（**2026-12-18 巡回で追記**: `Resumed from a summary to save usage` が出たら resume したセッションがコンパクトされている。`false` は「アイドル中に compact しない」だけでなく「resume 時に自動で要約しない」も意味する）。従来の記述: アイドルコンパクション（200K+ トークンの会話を約1時間放置で自動 compact）を無効化（v2.1.299。`/config` の「Idle compaction」行でも切替可＝v2.1.302。閾値は `CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS`。`DISABLE_AUTO_COMPACT=1` はアイドルコンパクションも無効化する）。**2026-10-30 リファレンス改訂**: 対象セッションが「対話端末、VS Code 拡張チャットパネル、デスクトップアプリ Code タブ（セッションが自分のマシンまたは SSH 経由で実行される場合）」に拡大（従来の VS Code / デスクトップは「Anthropic 選定アカウントのみ」だった）。アイドル時間も「約54分」→「約1時間（その間マシンが起きていること）」に改訂。無効化はセッションが実行されるマシン / WSL ディストリビューション側の `~/.claude/settings.json` に書く |
| `showThinkingSummaries` | thinking summariesの表示（v2.1.89でデフォルト `false` に変更。`true` で復元） |
| `companyAnnouncements` | 起動時通知メッセージ |
| `forceLoginMethod` | ログイン方式強制（`claudeai` / `console`）。v2.1.146〜v2.1.160 で Bedrock / Vertex / Foundry / Mantle のサードパーティプロバイダセッションが組織 pin と並んでブロックされるリグレッションあり。**v2.1.161 で修正済** |
| `forceLoginOrgUUID` | 組織UUID強制選択。同上のリグレッションが v2.1.146〜v2.1.160 にあり、**v2.1.161 で修正済**。**ログインキーの供給元ルール（2026-10-30 managed-settings 改訂で新設）**: MDM ポリシーまたは managed settings ファイルがあるマシンでは、`forceLoginOrgUUID` と `forceLoginMethod`（`"claudeai"` / `"console"`）はリモート設定（claude.ai admin コンソール）が同キーを設定していても MDM ポリシー / ファイル側から読む。両方ある場合は MDM ポリシーを使う（ポリシーが何かポリシーキーを設定していればファイル側のログインキーは `managedSourcesBehavior: "merge"` でも無視）。ポリシー / ファイルがキーを省略していればリモート設定の値が適用される。全クライアントが v2.1.299+ になるまでは server-managed settings 側にも併記を推奨。ゲートウェイログインキーはリモート設定の値を一切使わない |
| `allowedAdminConsoleOrgUUIDs` | **（2026-12-22 巡回で追記）承認ダイアログのスキップ条件にも効く**: v2.1.337 以降、マシンが `forceLoginOrgUUID` を設定していない場合、**本キーが未設定かログインの組織を含むこと**が、server-managed 設定を**承認なしで適用する**条件の一つになった（v2.1.315 以降の「対話セッションでダイアログを出さずに適用する」挙動）。非対話実行（`claude -p` / Agent SDK / VS Code チャットパネル / Desktop の Code タブ）でも、**ゲートウェイが送った設定か、`forceLoginOrgUUID` / `allowedAdminConsoleOrgUUIDs` の条件を満たす組織が送った設定なら、その実行では承認を要する設定が適用される**。<br>**v2.1.336 で追加**（Managed設定のみ。2026-12-13 巡回で反映）。サインイン後に Enterprise Admin Console 組織の設定を適用する。`forceLoginOrgUUID` と違い**API キー / トークンによる利用も引き続き許可**するため、CI と対話利用が混在する環境で使いやすい |
| `enforceAnthropicSignIn` | **Anthropic API 上の claude.ai ログインまたは Enterprise Admin Console サインインを強制**（v2.1.329+、2026-11-22 巡回で settings-reference 収載を確認）。Admin Console サインインは `forceLoginOrgUUID` が自組織を名指しし `policyHelper` 未設定の場合のみ有効と数える。**Managed スコープ専用**: managed settings ファイル（MDM ポリシーがあればそちら）に置く。server-managed settings・HKCU・policy helper 出力では無視される。Claude Desktop のクラウドプロバイダ / ゲートウェイセッションも停止するため、Admin Console ガイドの優先順位を先に確認すること |
| `enableAllProjectMcpServers` | プロジェクトMCPサーバー全自動承認 |
| `enabledMcpjsonServers` | 承認するMCPサーバーリスト |
| `disabledMcpjsonServers` | 拒否するMCPサーバーリスト |
| `allowManagedMcpServersOnly` | Managed MCPサーバーのみ許可 |
| `allowedMcpServers` | MCPサーバー許可リスト。**v2.1.259 以降、ユーザーが自分で追加したサーバーのみを対象とする**（`managed-mcp.json` / `managedMcpServers` 由来のサーバーは allowlist に載っていなくてもロードされる。止めるには `deniedMcpServers` を使う） |
| `deniedMcpServers` | MCPサーバー拒否リスト。定義場所を問わず一致するサーバーのロードを拒否する — プラグインのサーバー、`--mcp-config` で渡したサーバー、`managed-mcp.json` / `managedMcpServers` 由来のサーバー、Claude Code 自身が取得する claude.ai コネクタも対象（イン・プロセス `type: "sdk"` サーバーのみ除外）。エントリは `serverName`（claude.ai コネクタの表示名 `"claude.ai Slack"` 等も可）/ `serverCommand`（コマンド＋引数の完全一致）/ `serverUrl`（`*` ワイルドカード可）のいずれか1キー。全スコープのエントリがマージされ（`allowManagedMcpServersOnly` でも変わらず）、denylist は `allowedMcpServers` より優先。空配列は何もブロックしない（2026-11-05 巡回で settings-reference の記述を反映） |
| `managedMcpServers` | （Managed のみ、**v2.1.259**）組織が HTTP / SSE の MCP サーバーを全ユーザーへ配布する。エントリの形は `.mcp.json` と同じだが、**ローカルコマンドを起動する `command` 形式のエントリはスキップされる**。**2026-09-10 時点で公式 settings リファレンス / managed MCP ページに正式収載**（要 v2.1.259 以降）。スコープは Managed のみ（user / project / local に書くと警告付きで無視される）。ユーザーは自分で追加したサーバーを保持したまま、組織提供分は編集・削除できない。managed ソースが複数ある場合はサーバー名を全ソースから合成し、**同名は上位ソースのエントリ全体**が採用される。`allowedMcpServers` の allowlist からは除外される（`deniedMcpServers` は効く） |
| `statusLine` | カスタムステータスライン設定。v2.1.153 でステータスラインコマンドに `COLUMNS` / `LINES` 環境変数（端末サイズ）が渡されるようになった。**【2026-12-30 巡回で新規収載。Mac / Windows 両対応に直結】公式のキャッシュ付きサンプルが `/tmp` 直書きから OS 非依存の一時ディレクトリ取得に差し替えられた**: Python 例は `f"/tmp/statusline-git-cache-{session_id}"` → `os.path.join(tempfile.gettempdir(), ...)`、Node 例は `` `/tmp/statusline-git-cache-${sessionId}` `` → `path.join(os.tmpdir(), ...)` に変更された。**ネイティブ Windows には `/tmp` が無いため、`/tmp` を直書きしたステータスラインスクリプトはキャッシュ書き込みに失敗する**（ステータスライン自体が無言で壊れるか、毎回キャッシュミスで `git` を叩いて遅くなる）。**本リポジトリが配布するテンプレート / スキルのスクリプトも同様に一時ディレクトリを OS から取得すること** |
| `fileSuggestion` | `@` ファイル補完カスタムコマンド |
| `outputStyle` | 出力スタイル設定。組み込みは Default / Proactive / Explanatory / Learning に加え **Concise**（前置き・ナレーションを省き結果から書き出す。作業の徹底度は変えない。v2.1.237 追加）。`/config` の Output style 行から選択すると `.claude/settings.local.json` に保存される。**v2.1.251 以降、セッション中に切り替えると次のメッセージから新しいスタイルが適用される**（スタイルはシステムプロンプトの一部なので、その 1 回だけプロンプトキャッシュが再構築される）。v2.1.251 より前は `/clear` かセッション再起動が必要だった。なお**ターミナルではスタイルファイルを起動時に読む**ため、セッション中にファイルを新規作成・編集した場合は再起動が必要。切替は `/output-style <style>` コマンドでも可能（v2.1.269 以降は非対話モード・Agent SDK・Remote Control でも動作。Remote Control では組み込みスタイルのみ）。値は**大文字始まりで大文字小文字を区別**（`explanatory` と書くと Default 扱い。`/output-style` コマンド自体は大文字小文字を無視）。カスタムスタイルの frontmatter は `name` / `description` / `keep-coding-instructions`（`true` で Claude Code 組み込みのソフトウェアエンジニアリング指示を維持。**同指示はフルシステムプロンプトにのみ存在するため短縮プロンプトでは効果なし** — `CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT=0` で任意モデルでフルプロンプトを選択可）/ `force-for-plugin`（**プラグイン同梱スタイル専用**。`true` でプラグイン有効時に自動適用され、ユーザーの `outputStyle` 設定を上書き。複数プラグインが設定した場合は最初にロードされたものが勝つ）。プラグインは `output-styles/` ディレクトリでスタイルを同梱できる。置き場所は user `~/.claude/output-styles` / project `.claude/output-styles`（ネスト可。同名は作業ディレクトリに最も近いものが勝つ）/ managed 設定ディレクトリ内 `.claude/output-styles` |
| `agent` | メインスレッドをサブエージェントとして実行 |
| `language` | 応答言語設定 |
| `sandbox.*` | サンドボックス設定。**v2.1.246 以降、`--setting-sources` / SDK `settingSources` で除外したソースの `sandbox.filesystem` エントリ・`Edit` 権限ルール・`Read` deny ルールはサンドボックス構成の組み立て時に無視される**。認証情報系は除外ソースの種類で扱いが分かれる: project / local を除外するとその `sandbox.credentials` エントリは一切適用されない。user 設定を除外した場合は `~/.claude/settings.json` の `deny` エントリとファイル `mask` エントリは「制限」として残る（ただし `mask` が実値への置換を許可する効果は失われる）が、**環境変数の `mask` エントリは落とされる** |
| `attribution` | git commit/PR 帰属表記設定（`commit` / `pr` 文字列と `sessionUrl` Boolean）。**v2.1.281 以降は `attribution: false` で全帰属表記を一括非表示にできる**（それ以前のバージョンは `false` を不正値として settings ファイルごとスキップするため、旧版と共用するファイルでは従来どおり `commit` / `pr` を空文字列・`sessionUrl` を `false` にする）。`commit` / `pr` のどちらかを設定すると非推奨の `includeCoAuthoredBy` は無視される。既定の `Co-Authored-By` トレーラのモデル名は**コミット時点で使用中のモデル**（サブエージェントがコミットした場合はサブエージェントのモデル名）。また Claude Code は「ユーザー自身の帰属表記指示（CLAUDE.md / memory ルール等）はこれらの commit / PR 行に優先する」と Claude に伝える（**managed 設定で設定された行は除く**）（2026-10 ドキュメント改訂） |
| `alwaysThinkingEnabled` | 拡張思考のデフォルト有効化 |
| `plansDirectory` | プランファイル保存先 |
| `spinnerVerbs` | スピナー動詞カスタマイズ |
| `spellcheck` | プロンプト入力欄のスペルチェック（v2.1.235）。既定は無効。**user 設定 / `--settings` / Managed 設定のみ**から読み込まれ、プロジェクトの `.claude/settings.json` / `settings.local.json` は無視される。複数箇所にある場合は Managed → `--settings` → user の順で**1つだけ**採用しフィールドのマージはしない。フィールド: `enabled` / `checker`（`aspell` / `hunspell` / `ispell`、指定時はフォールバックしない）/ `language`（辞書名。パスや空白入りは無視）/ `color`（色名・`#rrggbb`・`rgb()`・`ansi256(n)`・`ansi:<name>`。既定はテーマのエラー色） |
| `emojiCompletionEnabled` | プロンプト入力の絵文字ショートコード補完（`:heart:` → ❤️）の有効/無効（v2.1.217） |
| `workflowSizeGuideline` | Dynamic workflow のサイズガイドライン（advisory）。設定時は `/config` の該当行が非表示（v2.1.219）。`small` = 5未満 / `medium` = 10未満（v2.1.271 で15→10に縮小）/ `large` = 50未満。デフォルトは medium、ただし **Pro プランでは v2.1.271 以降 small** |
| `disableDesktopLocalSessions` | （Managed のみ、Desktop アプリのみ、v2.1.246）デバイス上で動く Code セッションを無効化し、SSH 越しのリモートホスト / クラウド環境のみに限定する。`true`（JSON Boolean のみ有効）で Code タブの **Local** 環境がグレーアウトし選択不可（Windows の WSL エントリも同様。WSL セッション自体の可否は別途 admin-setup で制御）。既存のローカルセッションは一覧に残るが継続できない。文字列 `"true"` や `1` など Boolean 以外は無視され警告ログを出す。`sshConfigs` / `sshHostAllowlist` と併用するのが前提。**注意**: Claude Desktop 由来のポリシー（egress allowlist / ファイルシステムサンドボックス / MCP 制限）は、admin ソース（server-managed 設定・MDM/OS ポリシー・managed 設定ファイル）が存在すると無視されるため、本キーを admin ソース経由で新規配布すると Desktop 由来ポリシーが効かなくなる |
| `disableMobileSimulatorTools`（managed の `requireCoworkFullVmSandbox` 設定時はペイン自体も無効化） | Claude の iOS Simulator ツールをブロック（Managed 設定、Claude Code Desktop / macOS）。Simulator ペイン自体は手動操作用に残る（詳細: https://code.claude.com/docs/en/desktop-ios-simulator ）。`false` でも**組織の別設定でオフにされうる**（2026-12-18 巡回で追記）。**【2026-12-25 巡回で収載】デバイスへのアクセスを許可すると Claude が受け取るもの**: 公式本文に「**Claude can receive screenshots of it and app debugging data, such as the text of the elements on its screen**」という一文が追加された。**画面のスクリーンショットに加えて、画面上の要素のテキストを含むアプリのデバッグデータが Claude に渡る**ということで、**スクリーンショットだけだと思って実機・シミュレータを繋ぐと、画面に映っていない要素のテキストまで含まれうる**。テスト用アカウント以外の資格情報やトークンが画面要素に載るアプリでは、このキーを managed 設定でブロックするか、デバイスを繋ぐ前にアプリ側の状態を確認すること |
| `allowMobileSimulatorToolsOutsideSandbox` | **2026-12-18 巡回で新規収載**。managed settings でサンドボックスを必須化（`sandbox.enabled: true` かつ `sandbox.allowUnsandboxedCommands: false`）していても、デスクトップアプリの iOS Simulator ペン用ツールを使えるようにする。**Boolean の `true` のみ有効で文字列 `"true"` は無視**。Managed スコープのみ、ターミナル CLI は無視。Claude Desktop v5.1231.0+。**このツールで起動するビルド / アプリはサンドボックス外で動く** |
| `showNotificationPreviews` | **2026-12-18 巡回で新規収載**。ターミナルからのデスクトップ通知に会話内容（セッション名と Claude の返信 / 質問の冒頭）をプレビューさせるか。`false` なら `Claude is waiting for your input` のような汎用メッセージのみ。**スコープは Global config（`~/.claude.json`）で `settings.json` では無視される**。既定 `true`、v2.1.348+、段階ロールアウト（`/config` の **Show previews in local notifications** 行）。**画面共有・ペアプロ環境では `false` が安全** |
| `remote.defaultEnvironmentId` | CLI から作成するクラウドセッション（`claude --cloud` 等）のデフォルトクラウド環境。`/remote-env` コマンドのピッカーでユーザー設定に保存される（詳細: https://code.claude.com/docs/en/cloud-environments ） |
| `autoUpdatesChannel` | 更新チャンネル (`stable` / `latest`) |
| `respectGitignore` | `@` ファイルピッカーで `.gitignore` を尊重（デフォルト: `true`） |
| `includeGitInstructions` | 組み込みcommit/PRワークフロー指示の有効化（デフォルト: `true`） |
| `includeCoAuthoredBy` | **非推奨**: `attribution` を使用 |
| `channelsEnabled` | （Managed のみ）Team/Enterprise ユーザーのチャンネル機能。**【2026-12-30 巡回で新規収載。セットアップ手順に必須ステップが増えた】`--channels` で起動し直した後、`/mcp reconnect plugin:<プラグイン名>:<サーバー名>` を実行してプラグインの MCP サーバーをトークン付きで起動する必要がある**（Telegram なら `/mcp reconnect plugin:telegram:telegram`、Discord も同形）。成功時は `Reconnected to plugin:<...>` が出る。**従来の公式手順は「チャンネルフラグ付きで再起動すればポーリングが始まる」と読めたが、現在の本文は再起動を「メッセージがセッションに届くようにする」までの手順とし、MCP サーバーの起動を別ステップとして明記している。****＝チャンネル連携を自動セットアップするハーネスは、この reconnect を手順に含めないとボットが無反応になる** |
| `allowManagedPermissionRulesOnly` | （Managed のみ）**設定ファイル由来**の権限ルールを managed のみに限定する。**【2026-12-23 巡回で重要な訂正。公式の表現が「managed が権限ルールの唯一の供給源になる」から「開発者の設定のうちどの権限ルールが適用されるかを限定する」に弱められ、サンドボックス併用時の抜け穴2件が明記された】**: **サンドボックスが有効なとき、開発者の設定ファイルにある `Edit` allow ルールと `WebFetch(domain:...)` allow ルールは、シェルコマンドの書き込み先・接続先を依然として広げうる**。`WebFetch(domain:...)` 側は `sandbox.network.allowManagedDomainsOnly: true` で塞げるが、**`Edit` ルールは開発者の user 設定や `--settings` にあるものを締め出せない**（公式が「you can't lock out」と明記）。したがって本キーは「**モデルに見えない／開発者が広げられない**」統制ではなく「**設定ファイル由来の権限ルールの大半を無効化する**」統制として設計すること。あわせて `allowManagedMcpServersOnly` との混同も禁物で、本キーは MCP allowlist を強制しない。user / project / local / `--settings` の `allow` / `ask` / `deny` と `--allowedTools` を無視し、権限プロンプトの always-allow 選択肢を隠し、新規ルールの保存も止める。埋め込みホストの親設定は managed 扱いとなり `deny` / `ask` は保持、`allow` と `additionalDirectories` は破棄される。**`--disallowedTools` と当該セッションの `deny` / `ask` ルールは引き続き有効**（設定リロード後も。制限方向にしか働かないため managed の許可を広げることはない）。v2.1.257 より前は最初の設定リロードでこれらが失われる不具合があった。**Cowork での注意（2026-11-12 巡回で反映）**: Cowork セッションでは作業フォルダへの allow ルール（埋め込みホストの親設定が供給）が破棄され、接続フォルダへの書き込みが全ブロックされる。復旧は managed ソースに `"Edit(~/CoworkProjects/**)"` 等を追加する（MDM 管理マシンでは MDM ポリシー側） |
| `pluginRedirects` | **v2.1.352 で追加（Managed のみ）**（2026-12-19 巡回で反映。※settings-reference 未収載＝changelog 先行）。組織がユーザーを、あるプラグインから**自組織が管理するマーケットプレイスの検証済みコピー**へ移行させる。**有効状態と、シークレット以外のオプションは引き継がれる**ため、ユーザー側の再設定なしに差し替えられる。`strictKnownMarketplaces` / `blockedMarketplaces` が「使わせない」統制なのに対し、本キーは「置き換える」統制 |
| `strictKnownMarketplaces` | プラグインマーケットプレース許可リスト。v2.1.232 で `allowedMarketplaces` が別名として受理される。**v2.1.282 以降、埋め込みホストの親設定（parent settings）が供給する本キーはブロックされ、適用中の managed ソースのリストが強制される**（親のリストが適用されるのは managed ソースがどこにも設定していない場合のみ） |
| `wslInheritsWindowsSettings` | （Managed のみ）WSL on Windows が Windows 側の managed settings を継承（v2.1.118）。**v2.1.282 で「Windows ポリシーチェーンを WSL が読む」仕様に拡張**: HKLM / `C:\Program Files\ClaudeCode\` が `/etc/claude-code` より優先され、present admin document（= 存在して読める管理者ポリシー文書）が無い場合のみ `/etc/claude-code` を読む。HKCU は自身も `true` のときだけチェーンに参加（単独ではチェーンを有効化しない）。本キーのみを持つソースはポリシーソースと数えない。`true` / `false` は引用符有無どちらも可、`null` は削除扱い、**それ以外の不正値はチェーン ON の present admin document 扱い**となり `/etc/claude-code` も HKCU も不適用になる |
| `blockedMarketplaces` | （Managed のみ）マーケットプレースブロックリスト。v2.1.232 で素のリポジトリ URL に対する url 型エントリが、CLI が git clone と分類した場合もブロックを継続。**v2.1.282 以降、埋め込みホストの親設定が供給するブロックリストは managed ソースのブロックリストに追加で適用される**（allowlist 系と異なりブロック方向は加算） |
| `pluginTrustMessage` | （Managed のみ）プラグイン信頼警告のカスタムメッセージ |
| `awsAuthRefresh` | AWS認証リフレッシュカスタムスクリプト |
| `awsCredentialExport` | AWS認証情報JSON出力カスタムスクリプト |
| `voiceEnabled` | プッシュトゥトーク音声入力の有効化 |
| `spinnerTipsEnabled` | スピナーヒント表示（デフォルト: `true`） |
| `spinnerTipsOverride` | カスタムスピナーヒント。`tips`（文字列または `{id, text, cooldownSessions, priority}` オブジェクトの配列）／`tipsFile`（絶対 or `~/` パスの JSON、最大 256KB。server-managed settings では不可）／`label`（接頭辞、既定 `Tip`、40 文字まで）／`excludeDefault`（組み込みTipsを隠す）。オブジェクト形式・`tipsFile`・`label` は **v2.1.247+**。project / local 設定からは**プレーン文字列の tips のみ**読まれる（それ以外のフィールドは user / `--settings` / managed のみ）。合計 200 件まで。組み込みTipsと同じローテーション（最も長く未表示のもの優先、cooldown 中はスキップ、同点は priority 順） |
| `prefersReducedMotion` | UIアニメーション削減 |
| `fastModePerSessionOptIn` | セッションごとのFastモードオプトイン要求 |
| `teammateMode` | Agent Teams表示モード（`auto` / `in-process` / `tmux` / `iterm2`〈v2.1.186〉） |
| `feedbackSurveyRate` | セッション品質アンケート確率（0-1） |
| `feedbackDrafts` | **2026-12-07 に削除**（Claude 起草フィードバック本体ごと廃止。2026-12-18 巡回で反映。設定ファイルに残っていても無効なので削除すること）。〔以下は廃止前の仕様〕Claude 起草フィードバック（`SendFeedback` ツール）の制御。`"notify"`（既定・カード表示）/ `"quiet"`（カードなし、フッターに件数）/ `"off"`（ツール自体を提供しない）。**User または Managed のみ**（project / local は無視）。managed が優先。`/config` の **Claude-drafted feedback**。セッション単位の無効化は `CLAUDE_CODE_SEND_FEEDBACK=0`（v2.1.247） |
| `showClearContextOnPlanAccept` | プラン承認画面で「コンテキストクリア」オプション表示 |
| `teammateDefaultModel` | **v2.1.234 で削除**。残存値は無視される。チームメイトのモデルはプロンプトで明示するか `CLAUDE_CODE_SUBAGENT_MODEL` で指定する |
| `autoCompactEnabled` | 自動コンパクション（デフォルト: `true`）。`/config` の **Auto-compact**。環境変数で無効化する場合は `env` に `DISABLE_AUTO_COMPACT`（本キーより優先され、アイドルコンパクションも無効化。`/compact` は維持。全コンパクションを止めるには `DISABLE_COMPACT=1` — 手動 `/compact` も無効化。v2.1.311 以降どちらも「オフにする方向のみ」で再有効化には使えない） |
| `autoCompactWindow` | 自動コンパクション発動時のコンテキスト充填量（トークン、`100000` 以上。**2026-11-20 リファレンス改訂で上限 `1000000` の記載が撤廃**され「100000 以上」に）。未設定時はモデルごとの調整値。`--autocompact` フラグと `CLAUDE_CODE_AUTO_COMPACT_WINDOW` が上書き可。**実効値はモデルのコンテキストウィンドウでも頭打ちになる**（2026-09-02 の改訂で明文化）。**v2.1.288 以降、`/autocompact` コマンドは本キーではなくユーザー設定の `modelSettings.<model>.autoCompactWindow` にモデル別に保存する**（`100000` 以上または `"auto"`。同一ファイル内ではそのモデルについて本キーより優先） |
| `skillListingBudgetFraction` | 毎ターンClaudeに提示するスキル一覧に割り当てるコンテキスト窓の割合（デフォルト: `0.01` = 1%）。超過時は利用頻度の低いスキルの説明が落とされ名前のみになる（呼び出しは可能だが内容が見えない）。`/doctor` が一覧コストを推定表示 |
| `skillListingMaxDescChars` | スキル一覧における1スキルあたりの `description` + `when_to_use` の文字数上限（デフォルト: `1536`）。超過分は切り詰め |
| `workflowKeywordTriggerEnabled` | プロンプト中の `ultracode` キーワードで動的ワークフローを発動するか（デフォルト: `true`）。`/config` の **Ultracode keyword trigger**。v2.1.157 追加、v2.1.160 でキーワードが `workflow` → `ultracode` にリネーム |
| `disableWorkflows` | 動的ワークフローと同梱ワークフローコマンドを無効化（デフォルト: `false`）。`CLAUDE_CODE_DISABLE_WORKFLOWS=1` と同等 |
| `askUserQuestionTimeout` | 未回答の `AskUserQuestion` ダイアログが選択済みの内容で自動続行するまでのアイドル時間（デフォルト: `"never"`。`"60s"` / `"5m"` / `"10m"` / `"never"`）。`/config` の **Question auto-continue timeout** がユーザー設定に書き込む。project / local 設定からは読まれない（v2.1.200 以降） |
| `promptSuggestionEnabled` | プロンプト入力欄のグレー表示予測（プロンプトサジェスト）の表示（デフォルト: `true`）。`CLAUDE_CODE_ENABLE_PROMPT_SUGGESTION` が優先。**v2.1.325 以降 VS Code 拡張にもサジェストが表示される**（ターミナルで表示される箇所と同じ。Tab で次プロンプト候補を受理。`false` で無効化） |
| `enableArtifact` | Artifact ツール（セッション成果を claude.ai の非公開Webページとして公開）の**オフ専用スイッチ**。**v2.1.242 でスコープが `Any file` に変更**され、どのファイルの `false` でも当該セッションのツールをオフにでき、`true` はどこからもオンに戻せない（未設定と同義）。未設定時はアカウントの提供状況に従う。`/config` の **Artifacts** 行をオフにすると user 設定に本キーを書き込み `disableArtifact` を消す。自分の user 設定以外がオフにしている間は `/config` の行自体が隠れる。v2.1.242 より前は project / local では無視され、上位ファイルが下位の off を覆せた |
| `disableArtifact` | **非推奨**（`enableArtifact` に置き換え）。`disableArtifact: true` は `enableArtifact: false` と等価として引き続き尊重されるが、`disableArtifact: false` は無視される。`CLAUDE_CODE_DISABLE_ARTIFACT=1` は一度設定するとどの設定ファイルからもオンに戻せない |
| `subagentStatusLine` | **削除済み（v2.1.323）**。サブエージェントタスク表示の行は常に既定レンダリングとなり、本キーが残っている設定ファイルも従来どおり読み込みは成功する（キーは無視） |
| `worktree.symlinkDirectories` | ワークツリーシンボリックリンク対象 |
| `worktree.sparsePaths` | ワークツリースパースチェックアウト対象 |
| `sandbox.autoAllowBashIfSandboxed` | サンドボックス化された Bash コマンドをプロンプトなしで実行する（auto-allow モード）。**v2.1.324 でデフォルトが `true` → `false` に変更され、既定ではサンドボックスコマンドも通常の権限フロー（allow ルール・権限モード）に従う**ようになった（`/sandbox` の **Mode** タブでは `false` が regular permissions mode、`true` が auto-allow mode と表示）。従来のプロンプトなし実行を維持するには `"sandbox": {"enabled": true, "autoAllowBashIfSandboxed": true}` を設定する。**managed settings でサンドボックスを有効化している組織も同様**で、プロンプトなし実行の維持には最上位の managed ソースの `sandbox` ブロックに本キーを追加する（v2.1.325 changelog）。`true` でも `deny` ルールと内容スコープ付き `ask` ルール（`Bash(git push *)` 等）は引き続き適用される（素の `Bash` ask ルールはスキップ）。サンドボックスで実行できないコマンドは通常の権限フロー行き。`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` 設定時は auto-allow がオフになる。スコープは Any file（リポジトリ設定からも本キーと deny エントリは設定可）。上位の設定レベルが `sandbox.enabled` / 本キー / `allowUnsandboxedCommands` を設定している場合、`/sandbox` はパネルを開かずエラーを表示する。auto-allow モードは権限モード設定と独立に働く（例外は plan モード・per-command allowed domains 付き auto モードコマンド・auto モードのサーバーサイド分類器レビュー） |
| `sandbox.allowNewRepositories` | **v2.1.346 で追加（macOS）**（2026-12-13 巡回で反映）。`true` にするとサンドボックス化コマンドがプロジェクト内で git リポジトリの clone / 作成を行える。既定ではサンドボックスが新規リポジトリ作成を拒否するため、`git clone` / `git init` を使うハーネスでは要検討 |
| `sandbox.credentials.preset` | **v2.1.341 で重要な既定変更**（2026-12-13 巡回で反映）。**v2.1.341 以降、サンドボックス化コマンドは SSH / クラウド等の保存済みログインを既定で読めない**。個別許可は `sandbox.filesystem.allowRead`、全許可は `sandbox.credentials.preset: "none"`。**Claude Desktop では当面この隠蔽は一時停止**（テレメトリオフ時、およびサードパーティプロバイダで Claude Code 側設定がサンドボックスをオンにする場合を除く）。Claude Desktop 管理者がアクセスを維持する場合は managed settings で `"none"` を設定するが、**`parentSettingsBehavior: "merge"` がないと managed settings に何か設定するだけでサンドボックスがオフになる**点に注意 |
| `sandbox.allowManagedExcludedCommandsOnly` | **v2.1.345 で追加**（Managed設定のみ。2026-12-13 巡回で反映）。`true` にするとサンドボックスからのコマンド除外を**管理者のみ**が指定できる（ユーザー / プロジェクト設定による除外を禁止） |
| `sandbox.bwrapPath` / `sandbox.socatPath` | **（Linux、v2.1.346 で破壊的変更）**（2026-12-13 巡回で反映）。v2.1.346 以降サンドボックスは `PATH` の優先順位より先に**システムの `bwrap` / `socat` を使う**。別のバイナリを使わせたい場合は managed settings でこれらのキーにパスを指定する |
| `sandbox.failIfUnavailable` | サンドボックス起動不可時にエラー終了（v2.1.83） |
| `sandbox.allowNestedUserNamespaces` | （Linux）サンドボックスコマンドにユーザー名前空間の作成を許可（Chromium / rootless podman 等が必要とする）。**サンドボックスのファイル保護を迂回し得る**ため注意（v2.1.305） |
| `sandbox.network.deniedDomains` | サンドボックスでブロックするドメイン一覧。`allowedDomains` と併用可（v2.1.113） |
| `sandbox.network.strictAllowlist` | サンドボックスコマンドで許可リスト外ホストをプロンプトなしで拒否（v2.1.219） |
| `sandbox.network.allowMachLookup` | （macOS）サンドボックスがルックアップを許可する追加の XPC / Mach サービス名の配列（iOS Simulator・Playwright 等の XPC 通信ツールに必要）。各要素はサービス名で、**末尾 `*` でプレフィックスマッチ、`"*"` 単独で全サービス許可**。**列挙したサービスへはサンドボックスコマンドがサンドボックス外に到達でき、そのサービスが行う動作をサンドボックスは制限しない**点に注意（2026-11-04 ドキュメント改訂で挙動詳細が収載）。スコープは Any file（admin-required sandbox 下では project / local 設定に制限あり） |
| `sandbox.network.allowUnixSockets` | （macOS）サンドボックスコマンドが接続できる Unix ソケットパスの配列。**Linux/WSL2 では無視される**（seccomp フィルタがソケットパスを検査できないため `allowAllUnixSockets` を使う）。既定は未設定＝macOS サンドボックスは全 Unix ソケットをブロック。`/var/run/docker.sock` の許可は Docker デーモン掌握に等しい等、1 パスで広い権限になり得る点に注意。スコープは Any file（admin-required 下で project / local 制限あり）（2026-11-10 settings-reference 収載確認） |
| `sandbox.network.allowAllUnixSockets` | 全 Unix ソケットへの接続を許可する Boolean。Linux/WSL2 では seccomp フィルタが `socket(AF_UNIX, ...)` をブロックするため、そこで Unix ソケットを許可する唯一の手段（`true` で `AF_VSOCK` も許可。フィルタ不在時〔`/sandbox` の Dependencies タブで確認可〕はそもそもブロックされない）。**WSL2 では `true` にすると `cmd.exe` / `powershell.exe` 等 Windows バイナリを起動する interop ソケットも再開通する**。既定 `false`。スコープは Any file（同上）（2026-11-10 収載確認） |
| `sandbox.network.allowLocalPorts` | **v2.1.352 で追加（macOS）**（2026-12-19 巡回で反映。※settings-reference 未収載＝changelog 先行）。サンドボックス化コマンドが **localhost の特定ポートにのみ**接続できるようにする。`allowLocalBinding` が localhost 任意ポートを開けてしまうのに対し、**dev サーバーやテスト用 DB のポートだけを通したい**ハーネスではこちらで絞る |
| `sandbox.network.allowLocalBinding` | （macOS）サンドボックスコマンドにポート listen（dev サーバー起動等）と localhost 任意ポートへの接続を許可する Boolean。非ループバックアドレスで listen すると他マシンからの接続も受ける点に注意。**Linux/WSL2 では無効**（各サンドボックスコマンドが独自ループバックを持つため。ホスト上のサーバーへの到達は公式トラブルシューティング参照）。既定 `false`。スコープは Any file（同上）（2026-11-10 収載確認） |
| `sandbox.network.tlsTerminate` | **実験的**。サンドボックスプロキシに TLS 終端させ HTTPS リクエスト内容を読めるようにする。`mask` 認証情報置換の前提。`{}` でセッション限りの一時 CA を生成、`caCertPath` / `caKeyPath` で自前 CA を指定。**スコープは User or managed のみ**（リポジトリからは有効化も CA 供給も不可）。複数ソース設定時は managed → `--settings` → user の最優先ソースの値を採用（2026-11-10 収載確認） |
| `sandbox.credentials.allowPlaintextInject` | `mask` 置換を TLS 終端済み HTTPS だけでなく**平文 HTTP にも許可**する Boolean。平文 HTTP では相手の同一性が未検証のまま認証情報が平文で流れるため、信頼できるテストネットワーク以外ではオフのまま推奨。既定 `false`。スコープは User or managed（2026-11-10 収載確認） |
| `sandbox.ignoreViolations` | 想定内の拒否（起動時に `/etc/hosts` を触るツール等）のサンドボックス違反レポートを抑止するマップ。**ブロック自体は維持**され、レポート（Claude に見える違反表示）だけ抑止。キーはコマンドの部分文字列（`*` で全コマンド）、値はそのコマンドで無視する違反の部分文字列（通常パス）の配列。スコープは Any file（admin-required 下で制限あり）（2026-11-10 収載確認） |
| `sandbox.enableWeakerNestedSandbox` | （Linux/WSL2）非特権 Docker コンテナ内で bubblewrap が新規 `/proc` をマウントできない場合に、コンテナの既存 `/proc` を bind-mount して内側サンドボックスを動かす Boolean。**新規マウントなら隠れるプロセス情報が露出しセキュリティ低下**。外側コンテナが必要な隔離を既に提供している場合のみ使う。既定 `false`。スコープは Any file（admin-required 下で制限あり）（2026-11-10 収載確認） |
| `sandbox.enableWeakerNetworkIsolation` | （macOS）サンドボックスコマンドにシステム TLS 信頼サービス `com.apple.trustd.agent` への到達を許可する Boolean。`network.httpProxyPort` + MITM プロキシ + カスタム CA 構成で `gh` / `gcloud` / `terraform` 等 Go 系ツールが TLS 検証に必要とする。**trustd 経由のデータ流出経路になり得るためセキュリティ低下**。MITM プロキシを使わないなら代わりに `excludedCommands` へ列挙する。既定 `false`。スコープは Any file（同上）（2026-11-10 収載確認） |
| `sandbox.filesystem.allowManagedReadPathsOnly` | （Managed のみ）managed settings 由来の `allowRead` エントリだけを尊重し、開発者が組織のブロック済みパスへの読み取りを再開放できないようにする Boolean。`denyRead` は引き続き全スコープからマージされる。既定 `false`（2026-11-10 settings-reference 収載確認。v2.1.3 系の「managed に sandbox ブロックがないと無視される」バグ修正は changelog 参照） |
| `disableDeepLinkRegistration` | `claude-cli://` プロトコルハンドラ登録の無効化（v2.1.83） |
| `allowedChannelPlugins` | （Managed のみ）チャンネルプラグイン許可リスト（v2.1.84）。型は `marketplace` / `plugin` の2フィールドを持つオブジェクトの配列。**v2.1.267 から `"plugin@marketplace"` の文字列形式も受け付ける**（例: `"telegram@claude-plugins-official"`。同等のオブジェクトとして扱われる）。**v2.1.266 以前は文字列が1つでも混ざると `allowedChannelPlugins` の値ごと拒否する**ため、旧バージョンが混在する環境ではオブジェクト形式を使う。不正値のときの挙動は v2.1.267 で変更され、キーごと破棄（＝全許可）ではなく**空の許可リストとして強制**するようになった（個別エントリのみ不正ならそのエントリだけ除去して残りを強制） |
| `disableSkillShellExecution` | スキル・カスタムコマンド・プラグインコマンド内のインラインシェル実行（`` !`cmd` ``）を無効化（v2.1.91） |
| `forceRemoteSettingsRefresh` | （Managed のみ）リモート設定の取得をfail-closed化。取得失敗時にセッション起動をブロック（v2.1.92）。未設定 / `false` でも **Anthropic 側が server-managed settings を必須指定している場合は取得できるまで起動をブロック**（2026-11-06 settings-reference 改訂で明文化） |
| `prUrlTemplate` | フッターの PR バッジを github.com 以外のカスタムコードレビュー URL に向けるテンプレート（v2.1.119）。`{host}` / `{owner}` / `{repo}` / `{number}` / `{url}` を PR URL から置換（v2.1.259 で公式記述から「`gh` が報告した URL」の限定が外れた）。Claude の文中の `#123` 自動リンクと GitLab MR バッジには影響しない |
| （フッター GitHub PR バッジの認証） | PR ステータス取得には GitHub トークンが必要。リモートのホスト別に探索される（v2.1.259 で明文化）: **github.com** = `GH_TOKEN` / `GITHUB_TOKEN` または `gh auth login` 保存トークン（無い場合フッターに `install gh for PR status` / `gh auth login for PR status`）、**`GH_HOST` に設定した GitHub Enterprise** = `GH_ENTERPRISE_TOKEN` / `GITHUB_ENTERPRISE_TOKEN` または `gh auth login --hostname <host>`、**その他の GitHub ホスト** = `gh auth login --hostname <host>` のみ（無い場合バッジもヒントも出ない）。`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` 設定時は PR / MR ステータスを一切チェックしない |
| （フッター GitLab MR バッジ） | v2.1.234 以降、GitLab リモートかつ `glab` CLI 認証済みのリポジトリでオープンな MR があると、GitHub PR リンクと同じフッター枠に `MR !N` バッジを表示。下線色は緑（マージ可能）/ 黄（その他のオープン状態）/ グレー（draft）。MR のマージ・クローズで消える。`glab mr create` や `git push` 成功時に即時更新。v2.1.259 で `glab mr create/merge/close/reopen/note/update` を認識し、折りたたみツールサマリにも `MR !N` として表示されるようになった |
| `mcpServers.<name>.alwaysLoad` | MCP サーバーのツールを tool-search のディファード化対象から外し常時ロード（v2.1.121） |
| `skillOverrides` | スキル単位の表示制御。`off`（モデルと `/` から非表示）/ `user-invocable-only`（モデルから非表示）/ `name-only`（モデルには名前のみ提示し説明を出さない）。列挙されないスキルは `"on"` 扱い。v2.1.129 で実装が修正され機能するように。v2.1.199 以降、`"off"` は端末の `/` メニューに加えて **Remote Control クライアント・Agent SDK に広告されるコマンド一覧からも隠す**（フルネーム指定の呼び出しも `skillOverrides` エラーを返す）。プラグインスキルには適用されない（`/plugin` で管理する）。**エイリアスをキーにした場合の扱い（v2.1.260 以降）**: managed 設定または `--settings` で渡したファイルでは、バンドルスキルのエイリアス（`/doctor` に対する `checkup` 等）をキーにしたエントリが**その背後のスキルに適用される**。ただしエイリアス経由では制限を強める方向にしか働かず、より見えるようにはできない。managed 設定でスキル自身の名前のエントリも設定されている場合はそちらが優先。**user / project / local 設定ではスキル名にのみマッチ**し、`review` のエントリはバンドルの `/code-review` にはエイリアス経由で適用されない |
| `worktree.baseRef` | `--worktree` / `EnterWorktree` / エージェント隔離ワークツリーのベース選択（`fresh` = `origin/<default>`、`head` = ローカル `HEAD`）。v2.1.133 でデフォルト `fresh` に戻った |
| `worktree.bgIsolation` | バックグラウンドセッションの worktree 隔離挙動。`"none"` を指定すると `EnterWorktree` なしで作業コピーを直接編集可能。worktree が現実的でないリポジトリ向け（v2.1.143） |
| `worktree.location` | **新設（2026-11-03 リファレンス収載）**。**2026-12-24 巡回で収載**: `worktree` オブジェクトの型定義に `location` が正式に加わり（`baseRef` / `symlinkDirectories` / `sparsePaths` / `bgIsolation` / **`location`**）、**スコープは `Any file` だが `location` だけが例外**であることが明記された（＝`location` は project / local 設定では効かない）。Desktop アプリの [SSH セッション](https://code.claude.com/docs/en/desktop#ssh-sessions)がリモートマシン上で worktree を作る場所を `<project-root>/.claude/worktrees/` から変更する。**Desktop アプリのみが読む**キーで、`--worktree` / `EnterWorktree` / 隔離サブエージェント / バックグラウンドセッションは無視する。スコープは User（**リモートマシン側**の `~/.claude/settings.json`）。値は絶対パスまたは `~/` 始まりの文字列。Desktop の SSH 接続に設定した **Worktree folder** が本キーより優先。組織がセッションの使用フォルダを制限している場合はプロジェクト内に留まる。Claude Desktop v1.44121.0+ |
| `sandbox.bwrapPath` | （Managed のみ、Linux/WSL）bubblewrap バイナリのカスタムパス指定（v2.1.133） |
| `sandbox.socatPath` | （Managed のみ、Linux/WSL）socat バイナリのカスタムパス指定（v2.1.133） |
| `parentSettingsBehavior` | （Managed のみ、admin tier）SDK `managedSettings`（parent tier）をポリシーマージに含めるか（`first-wins` / `merge`）。v2.1.133 |
| `allowAllClaudeAiMcps` | （Managed のみ、Enterprise）`managed-mcp.json` と並んで claude.ai クラウド MCP コネクタを一括ロード（v2.1.149） |
| `allowClaudeInChromeWithManagedMcp` | （Managed のみ）排他的 `managed-mcp.json` 環境でも `claude --chrome`（Claude in Chrome）の併用を許可する。未設定時に Chrome がブロックされた際のエラーメッセージにも本キー名が案内される（v2.1.282） |
| `pluginSuggestionMarketplaces` | （Managed のみ）コンテキストアウェア tips 経由で suggest 対象とする組織マーケットプレースを allowlist 化（v2.1.152） |
| `keybindingFlavor` | **非推奨（2026-09-06 時点のリファレンスで「効果なし」と明記）**。単語系の編集ショートカットは常に readline 流儀で動作するようになった: `Ctrl+W` は「直前の空白まで削除」（パスや `--flag=value` を一括削除）、`Alt+F` は現在の単語末（単語間なら次の単語末）へ移動、`Alt+D` は単語末まで削除。単語だけを消したい場合は macOS `Option+Delete` / Windows `Ctrl+Backspace`。単語境界は英数字の連なりで、`_` `.` `/` 等の句読点が区切りとして扱われる。v2.1.238 で追加、その後既定挙動へ統合 |
| `bashOutputMaxChars` | Bash コマンド**成功時**の出力を Claude にインラインで渡す上限。**最大 128,000 文字**。インライン上限と読み戻しウィンドウを同時に設定し、**設定すると `BASH_MAX_OUTPUT_LENGTH` は無視される**。v2.1.261 |
| `taskOutputMaxChars` | **バックグラウンドタスク**の出力を Claude にインラインで渡す上限。**最大 128,000 文字**。v2.1.261 |
| `<marketplace>.headersHelper` | url マーケットプレース定義またはカタログエントリに指定すると、カタログ取得・同一オリジンのアーカイブ取得用 HTTP ヘッダ（短命トークン等）をコマンドで動的生成する。カタログエントリ側の `headersHelper` は当該プラグインの install / update 時のみ実行され、実行前にコマンド内容が表示され `[y/N]` 確認が入る（`-y` で省略）。v2.1.238 |
| `<marketplace>.skipLfs` | **v2.1.274 で無効化**: `github` / `git` ソースの clone / 更新時に Git LFS コンテンツは常にダウンロードされなくなった（LFS 追跡ファイルはポインタのまま checkout され、add / update 出力に件数が表示される。必要なら checkout 内で `git lfs pull`）。`skipLfs` フィールドは受理されるが効果なし。v2.1.153〜v2.1.273 は `skipLfs: true` 指定時のみスキップだった |
| `archive` プラグインソース | HTTPS 経由の zip からプラグインをインストールするソースタイプ（v2.1.224）。任意で SHA-256 ハッシュピン止めによる完全性検証に対応。`owner/*` 形式のオーナーワイルドカードをマーケットプレース managed settings に指定可（v2.1.223） |
| `<plugin>.defaultEnabled` | プラグインの `plugin.json` またはマーケットプレースエントリで `defaultEnabled: false` を指定するとインストール後デフォルト無効。`/plugin` または `claude plugin enable` で有効化。依存関係は引き続き自動有効化（v2.1.154） |
| `requiredMinimumVersion` | （Managed のみ）Claude Code の最小許容バージョン。範囲外なら起動を拒否し承認済みバージョンへ案内（v2.1.163）。`requiredMaximumVersion` ともども **fail open** 設計で、不正な値は強制されず破棄される |
| `requiredMaximumVersion` | （Managed のみ）Claude Code の最大許容バージョン。範囲外なら起動を拒否し承認済みバージョンへ案内（v2.1.163） |
| `disableBundledSkills` | バンドルスキル・ワークフロー・組み込みスラッシュコマンドをモデルから隠す（v2.1.169）。環境変数 `CLAUDE_CODE_DISABLE_BUNDLED_SKILLS` でも可 |
| `wheelScrollAccelerationEnabled` | フルスクリーンモードのマウスホイールスクロール加速を無効化（v2.1.174）。**v2.1.352 で Terminal.app / Ghostty / Rex では既定オフに変更**され、加速を使うには本キーを `true` にする必要がある（2026-12-19 巡回で反映） |
| `enforceAvailableModels` | （Managed のみ）`availableModels` 許可リストを Default モデルにも適用。user/project 設定による managed リストの拡張も禁止（v2.1.175）。**【2026-12-23 巡回で重要な挙動反転を収載】リスト内に全メンバーが使えるモデルを最低1つ残すこと。** 従来の本文は「どのエントリも解決できないときは**強制がスキップ**され、警告は `--debug` でしか見えない」だったが、**v2.1.354 の本文では WARNING に格上げされ「既定の prefix マッチのもとでは、Default を使うメンバーが**リスト外のモデルを実行しうる**」と明記された**。つまり設定ミス時の失敗モードは「強制が効かない」ではなく「**allowlist が迂回される**」。あわせて、**リストが新バージョンを許さず旧バージョンを許す場合、Default は「リストの先頭エントリ」ではなく「従来の既定モデル」を維持する**よう変更された（v2.1.354）。`availableModels` と本キーは**配布する managed ソースのうち最上位のものに一緒に置く** |
| `availableModelsMatch` | （Managed のみ、v2.1.283 以降）`availableModels` のモデルIDエントリのマッチ方法。既定 `"prefix"` はエントリを1セグメント延長した後続モデルIDも許可（`claude-opus-5` → Opus 5.5 も可）。`"exact"` は記載バージョンのみ許可（そのバージョンの日付付きIDは含む）し、新リリースはリスト追加までブロック。ファミリーエイリアス（`opus` 等）は `"exact"` でもファミリー全体を許可、`best` / `opusplan` / `default` エントリは無視。`"exact"` ではリストがモデルかファミリーを1つでも指定していれば Default オプションもリスト内モデルに限定。user / project / local / `--settings` では警告付きで無視 |
| `deniedModels` | （Managed のみ、v2.1.283 以降）特定モデルのブロックリスト（エイリアスまたはモデルIDの配列）。`availableModels` の有無・許可に関わらず適用され、ブロックされたモデルは `/model` ピッカーから隠れ、`availableModels` が強制される全箇所で選択不可。Default オプションもブロックモデルでは動かない。ファミリーエイリアスはファミリー全体を、モデルIDは全表記（日付付き・プロバイダ固有ID含む）をブロック。マイナーバージョンなしのID（`claude-opus-5`）は後続マイナー（Opus 5.5）もブロックするため、Opus 5 単体は `claude-opus-5-0` と書く。`best` / `opusplan` / `default` エントリは無視。user / project / local / `--settings` では警告付きで無視 |
| `allowedProviders` | （Managed のみ、v2.1.285 以降）マシンが使用できる API プロバイダを制限する許可リスト。指定可能: Anthropic API / カスタムエンドポイント / Bedrock / Mantle / Vertex AI / Foundry / Claude Platform on AWS / Cloud gateway |
| `footerLinksRegexes` | フッター行に正規表現マッチのリンクバッジを表示（user / managed 設定）（v2.1.176） |
| `sandbox.allowAppleEvents` | サンドボックスコマンドに macOS Apple Events 送信を許可（オプトイン）（v2.1.181） |
| `attribution.sessionUrl` | Web / Remote Control セッションで commit・PR への claude.ai セッションリンク付与を制御（v2.1.183） |
| `respondToBashCommands` | `false` で `!` bashコマンド出力への Claude 自動応答を無効化（v2.1.186 から自動応答がデフォルト） |
| `sandbox.credentials` | サンドボックスコマンドによる認証情報ファイル・シークレット環境変数の読み取りをブロック（v2.1.187）。v2.1.221 で `mode: "mask"` 追加（Linux/WSL）: センチネル値を読ませ egress 時にプロキシが実値へ置換。`extract` 正規表現で範囲指定可。macOS は `deny` にフォールバック。v2.1.224 でマスキングオプション拡充: `extract`（抽出範囲指定）・`decode: "jwt"`（JWT デコード）・`awsPairs` / `sigv4`（AWS 認証情報ペア・SigV4 署名対応） |
| `sandbox.credentials.envVars` | シークレット環境変数単位の制御エントリ（v2.1.229+、2026-11-12 巡回で収載）。フィールドは `name` / `mode`（`deny` / `mask`）/ `injectHosts` / `extract` / `decode` / `maskClaims` / `onExtractNoMatch`。`injectHosts` 省略時は `network.allowedDomains` の全ホストに注入される。IPv6 の表記は非対称: `allowedDomains` は括弧付き `"[::1]"`、`injectHosts` は裸の `"::1"`（不一致は `claude doctor` が警告） |
| `autoMode.classifyAllShell` | 全 Bash/PowerShell コマンドを auto-mode 分類器に通す（デフォルトは任意コード実行パターンのみ）（v2.1.193）。**`~/.claude/settings.json` または `--settings` からの `true` は managed ソースの `false` よりも優先される**（2026-10-09 ドキュメント改訂で明文化） |
| `axScreenReader` | スクリーンリーダー向けプレーンテキスト描画にオプトイン。`claude --ax-screen-reader` / `CLAUDE_AX_SCREEN_READER=1` でも可（v2.1.208） |
| `vimInsertModeRemaps` | vim モードのインサートモードで `jj` → Escape のような 2 キーシーケンスをマップ（v2.1.208） |
| `sandbox.filesystem.disabled` | ファイルシステム分離のみスキップし、ネットワーク egress 制御は維持（v2.1.216）。**設定できるソースは user / managed / `--settings` のみ**（project / local 不可）。managed が `sandbox.filesystem` を設定しているか `credentials.files` に `mode: "deny"` を 1 件でも持つ場合は managed のみ設定可。`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` 設定時は全ソースの値を無視して分離を維持。オフ時も `credentials.envVars` の deny / mask と `credentials.files` の mask は適用され続ける（`filesystem.denyRead` と `credentials.files` の deny は非適用）。`$TMPDIR` はシェル継承に戻る（Linux では `mktemp -d` 推奨）。`autoAllowBashIfSandboxed` を `true` にしていれば auto-allow も有効なまま（v2.1.324 で既定が `false` になった — 同キーの行を参照）（2026-11-12 巡回で詳細反映） |
| `sandbox.filesystem.denyRead` | 読み取り拒否パス（ホームディレクトリやマウントボリュームを丸ごと塞ぐ用途なら、パスルールを書く代わりに `permissions.blockReadsOutsideWorkingDirectories: true` が使える）。ワイルドカードは全プラットフォームで有効（Linux/WSL2 では実パスに展開）。**v2.1.236（macOS）**: `**/.env` のようなワイルドカード read-deny が許可済み read 領域の内部でも優先され、マッチしたディレクトリ配下も対象に含まれ、拒否対象ファイルのリネームによる回避もできなくなった |
| `sandbox.filesystem.denyWrite` | 書き込み拒否パス（2026-11-12 巡回で収載）。`denyRead` と同様のパターンが使える。**Linux / WSL2 では存在しないパスのエントリは効果なし**（先にパスを作成すること。2026-11-14 巡回で収載）。macOS で deny パスが symlink を通る場合の実体パス deny は下記「サンドボックス実挙動の注意点」参照 |
| `sandbox.filesystem.ask` | **v2.1.354 で新規追加（2026-12-23 巡回で収載）**。サンドボックス化コマンドがそのパスを使う前に承認を求めるパスのリスト。**スコープは `Any file`**。型は**パス文字列の配列、またはオブジェクトの配列**で、オブジェクトは `path` 必須＋任意の `access`（`"write"` で書き込みのみブロック）／`reason`（プロンプトに表示する文言。**project / local 設定では無視される**）／`yesLasts`（`"session"` で「今後も許可」の選択肢を消す）。既定は未設定。**承認は当該セッション限り**で、プロンプトが `always` を出した場合のみ `/permissions` で消せる allow ルールとして保存される。**承認が何を許すかは置き場所で変わる**: user / managed / `--settings` なら読み取り＋`allowWrite` 相当の書き込み、project / local なら「そのエントリが無かった場合の権限」まで。**プロンプトが出ないケースに注意** — `claude -p` 実行、Enterprise Admin Console 由来のエントリ、親設定由来のエントリでは**プロンプトなしでブロックされる**（無人実行では実質 deny として働く）。`denyRead` / `denyWrite` や `Read` / `Edit` deny ルールが塞ぐアクセスは**承認しても通らない**。逆に Claude の組み込みファイルツール、サンドボックス外で走るコマンド、適用済み `allowRead` が許す読み取りは**そもそもブロックされない**。Linux / WSL2 ではセッションの起点フォルダ・追加作業ディレクトリが対象パスの内側にあれば読み取り可能なまま。`filesystem.disabled: true` のときは `denyRead` / `denyWrite` と同様に**非適用** |
| `sandbox.allowUnsandboxedCommands` | **【2026-12-24 巡回で重要な限定を収載】`false` が効くのは「その値がどのソースから来たか」に依存する**: 公式本文が「`false` にすると Claude Code は `dangerouslyDisableSandbox` を無視する」から「**user settings / `--settings` / managed settings 由来の値が有効なときに無視する。既定では project / local ファイル由来でも同様**」という条件付きの表現に改められた（「既定では」という留保が付いたため、**project / local の `false` が効かない構成があり得る**）。従来どおり `false` にすると `dangerouslyDisableSandbox` パラメータが無視され、**Claude が実行する**コマンドはすべてサンドボックス内で走るか `sandbox.excludedCommands` に列挙されている必要がある（サンドボックスで失敗したコマンドをサンドボックス外で再試行できなくなる）。`/sandbox` の **Overrides** タブでは **Strict sandbox mode** として表示される。managed settings で厳格サンドボックスを強制する用途。**v2.1.260 で適用範囲が変更**され、ユーザーが `!` シェルモードで自分で打ったコマンドは既定でサンドボックス外で動くようになった（v2.1.260 より前は全セッションでシェルモードもサンドボックス化されていた）。シェルモードもサンドボックス化されるのは **(a) バックグラウンドセッション**、**(b) `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` を設定した Linux セッション** の 2 ケースのみ |
| `sandbox.excludedCommands` | サンドボックス外で実行するコマンドの列挙。**既定は未設定＝除外なし**。`pbcopy` / `xclip` / `wl-copy` はサンドボックス内からシステムクリップボードに届かないことがあるため、クリップボードに渡したい場合は `/copy`（Claude Code プロセス側から書き込む）を使うか、これらを本キーに追加する。**v2.1.282 以降、managed 設定または `--settings` が `allowUnsandboxedCommands: false` を設定している場合、または managed `allowManagedDomainsOnly: true` の場合、project / local 設定由来の本キーのエントリは無視される**（リポジトリが厳格サンドボックスを迂回できないように）。**本キーはセキュリティ境界ではない**（公式明記）: 除外したコマンドは**サンドボックス外で走りうる**（2026-12-24 巡回で「runs unsandboxed」→「**can** run unsandboxed」に弱められた。確実にサンドボックス外になるとは限らない、の意）。書き込み先が決まっているだけなら、除外ではなく `sandbox.filesystem.allowWrite` でサンドボックス内に留めること。**v2.1.285 でこの無視対象が本キーだけでなくリポジトリ設定の緩和方向キー全体に拡大**（下記 admin-required sandbox 参照） |
| `crossSessionInbound` | セッション間メッセージ（`SendMessage`）の受信を制御（v2.1.224）。`accept`（配送） / `hold`（通知のみ・未配送、後で `accept` が適用されれば解放） / `refuse`（黙って破棄）。`/config` の「Messages from your other sessions」行からも設定可（v2.1.232、書き込み先は user 設定。`/config crossSessionInbound=value` ショートハンドは拒否される）。**未設定時は送受信両セッションの権限モードクラスから自動判定**（bypassPermissions 系 vs プロンプト系。詳細は agent-teams.md 参照）。**正常値の解決順（2026-11-03 リファレンス改訂で明文化）**: managed → `--settings` → user の順で最初に見つかった値を採用し、project / local の値は**それより厳しい場合のみ**適用される（厳しさは `accept` < `hold` < `refuse`。信頼ソースがどれも未設定なら project / local の `hold` / `refuse` が per-message 既定を置き換える）。`/config` の行は `--settings` / managed が本キーを設定している間は非表示。**v2.1.248**: 認識できない値を設定すると警告が出る。user / project / local / `--settings` にある間は上位ソースが `accept` でも受信を `hold` し（他ソースの `refuse` は引き続き有効）、managed 設定にある場合は最も厳しい `refuse` として扱われる（v2.1.248 より前は黙って無視） |
| `dialogExpiry` | セッション間メッセージのダイアログ有効期限を設定（v2.1.224）。v2.1.232 で `/config` に「Dialog expiry」「Messages from your other sessions」の行が追加され GUI から設定可能に。Fable の usage credits 同意プロンプトの保留期限にも使われる（下記「Fable と usage credits」参照） |
| `extraKnownMarketplaces` | 既知プラグインマーケットプレースの追加登録。v2.1.232 で `additionalMarketplaces` が別名として受理される |
| `sandbox.ripgrep` | サンドボックスが使う ripgrep バイナリの指定。v2.1.232 で user / managed / `--settings` 由来のみ有効化（プロジェクト設定からの上書き不可）。サーバー管理設定からの上書きは承認必須 |
| `isolatePeerMachines` | `true` でマシン外のセッションへの `SendMessage` 送信前にユーザー承認を必須化。`bypassPermissions` モードでも承認を求める。**いずれかのスコープの `true` が優先**されるため、コミット済みプロジェクト設定で有効化はできても無効化はできない。同一マシン内のメッセージには適用されない |
| `claudeMd` | （Managed のみ）別ファイルを配布せずに CLAUDE.md 相当の指示を組織管理メモリとして注入する。文字列（Markdown、改行は `\n`）で書き、user / project の CLAUDE.md より先に読み込まれる |
| `claudeMdExcludes` | メモリ読み込み時にスキップする CLAUDE.md のパターン配列（glob または絶対パス。**絶対ファイルパスに対してマッチ**）。大規模モノレポで他チームの CLAUDE.md を除外する用途 |
| `verbose` | トランスクリプトでツール呼び出しの入出力を常に全文表示する（既定 `false` = 要約表示 + `Ctrl+O` で展開）。フック・MCP サーバー・長いシェルコマンドのデバッグ向け。`/config` の **Verbose output**。`--verbose` がセッション単位で優先。`viewMode` を設定するとこのキーは上書きされる |
| `voice` | 音声ディクテーションの有効化と入力キーの挙動。`enabled`（Boolean）/ `autoSubmit`（Boolean、hold モードのみ）/ `mode`（`"hold"` = 押している間だけ録音、`"tap"` = 1 回目で録音開始・2 回目で送信）。`/voice` が自動で書き込む。`enabled: true` で `mode` 未指定なら `"hold"` |
| `fastMode` | 利用可能なセッションで Fast モードを有効化（トークン単価は上がるが応答が速い。反復開発・ライブデバッグ向け）。`/fast` が `~/.claude/settings.json` に `fastMode: true` を書き込み、再度実行すると削除する。**Fable 5.2 / Opus 5.5 / Opus 5 / Opus 4.8 でのみ動作**（v2.1.280 で Opus 5.5、2026-11-11 巡回時点のリファレンスで Fable 5.2 追加を確認。**Opus 4.8 の fast mode は 2026-10-30 付で非推奨化、2026-11-30 に削除予定** — 削除後はエラーになり標準 Opus 4.8 へフォールバックしない。v2.1.316 changelog。**Vertex でも fast mode が利用可能に**〔global / us / eu リージョン。Vertex が拒否した場合は標準速度へフォールバック。v2.1.322〕）し、他モデルから ON にすると Opus に切り替わり、非対応モデルに切り替えると OFF になる。**Fable 5.2 では保存済み `fastMode: true` によるセッション開始時の自動 ON は「Fable 5.2 使用中に `/fast` を実行した」場合のみ**（`true` 設定時も Fable 5.2 では追加で `/fast` 実行が必要）。**【2026-12-23 巡回で収載】Opus 5.6 は Anthropic API（サブスクリプション含む）では fast mode が一般提供されていない**: fast mode ON のとき、ターミナル / VS Code / Agent SDK の**新規セッションは Opus 5.6 ではなく Opus 5.5 で開始され fast mode 料金が適用される**（アカウント既定または保存済み `opus` エイリアスが Opus 5.6 を指す場合）。**自分で Opus 5.6 を選ぶと `/fast` は ON 表示のまま標準速度で走る**（戻すには `/model claude-opus-5-5`）。**バックグラウンドセッションは Opus 5.5 に切り替わらない**ため Opus 5.6 が標準速度で走る。Vertex（Agent Platform）と Claude Models on Google Cloud では v2.1.354+ で Opus 5.6 の fast mode が使える（Vertex はリージョンが `global` / `us` / `eu` であること。`VERTEX_REGION_CLAUDE_5_6_OPUS` 参照）。`CLAUDE_CODE_DISABLE_FAST_MODE` が優先。managed 設定が `disableFastMode` を設定している場合、非対話・VSCode・クラウドセッションでの `/fast on` は拒否される（v2.1.280）。**【2026-12-29 巡回で収載】ターン実行中の `/fast` の効き方は ON / OFF で非対称**: **OFF にすると、実行中のターンに加え実行中のサブエージェント・インプロセスのチームメイトも次のモデルリクエストから標準速度になる**（**v2.1.354 より前は実行中のターンとその配下には効かなかった**）。一方 **ON は、標準速度で始まったターンには効かず次のターンから**（fast で始まったターンの途中で OFF→ON と戻した場合のみ、そのターンが次のリクエストから fast に復帰する） |
| `theme` | インターフェースの配色テーマ。`/config` の **Theme**。既定は**初回セットアップ完了までは `"auto"`**、セットアップで選んだテーマが保存され、**以後は値未設定なら `"dark"`**（2026-12-18 巡回で訂正。従来は単に既定 `"dark"` と記載していた）。旧版が `~/.claude.json` に残した値は、どの settings ファイルも指定していない場合に適用される |
| `tui` | 端末 UI レンダラの選択。`"fullscreen"` = 代替画面バッファのちらつきのないレンダラ（仮想スクロールバック付き）、`"default"` = 従来のメイン画面レンダラ。`/tui fullscreen` / `/tui default` が書き込む。未設定時は Claude Code が自動選択。`CLAUDE_CODE_NO_FLICKER` / `CLAUDE_CODE_DISABLE_ALTERNATE_SCREEN` がセッション単位で優先 |
| `viewMode` | 起動時のトランスクリプト表示（`"default"` / `"verbose"` / `"focus"`）。設定すると `/focus` の記憶と `verbose` 設定の両方を上書きする。`--verbose` がセッション単位で優先 |
| `autoScrollEnabled` | フルスクリーンレンダリングで新規出力を追って最下部へ自動スクロール（既定 `true`）。`false` にするとスクロール位置を保持したまま作業が進む（権限プロンプトは引き続き視野に入る） |
| `syntaxHighlightingDisabled` | 端末に表示する diff・コードブロック・ファイルプレビューの言語別シンタックスハイライトを無効化しプレーンテキスト表示にする（既定 `false`）。組み込みハイライタのみを使用し、プラグインや LSP は関与しない |
| `awaySummaryEnabled` | 数分離席して端末に戻った際の 1 行セッションリキャップ表示。`/config` の **Session recap**。未設定時は有効。`CLAUDE_CODE_ENABLE_AWAY_SUMMARY` がセッション単位で双方向に優先 |
| `terminalTitleFromRename` | 端末タブのタイトルに `/rename` / `--name` で付けたセッション名を使うか（既定 `true`）。`false` にすると命名後も自動生成タイトルを表示し続ける。名前自体は有効なままで `/resume <name>` から引ける |
| `externalEditorContext` | `Ctrl+G` で外部エディタを開く際、直前の Claude の応答を `#` コメント行としてバッファ冒頭に入れる（既定 `false`。保存時に自動除去）。`/config` の **Show last response in external editor**。スコープは `~/.claude.json`（Global config） |
| `diffTool` | VS Code / JetBrains 接続時に `Edit` / `Write` の差分をどこに出すか。`"auto"` = IDE の diff ビューア、`"terminal"` = 端末内（既定 `"auto"`）。スコープは Global config。IDE 接続中のみ `/config` の **Diff tool** に出現 |
| `copyOnSelect` | フルスクリーンレンダリング／agent view でマウス選択を終えた時点でクリップボードへ自動コピーする（既定 `true`）。`false` にすると選択してもクリップボードは変わらず、キーボードショートカットでコピーする。`/config` の **Copy on select**（フルスクリーン有効時のみ表示）。スコープは Global config（`~/.claude.json`）。`settings.json` に書いても無視される。2026-09-13 リファレンス収載 |
| `claudeInChromeDefaultEnabled` | **2026-09-30 リファレンス収載**。全インタラクティブ CLI セッションで `--chrome` なしに [Chrome 統合](https://code.claude.com/docs/en/chrome)をオンにする（`claude remote-control` が起動する project スレッドのセッションにも適用。`bypassPermissions` モードを除く）。`/chrome` で **Enabled by default** を選ぶと書き込まれる。`false` で統合オフ＋セットアップ提案も停止。`--chrome` / `--no-chrome` がセッション単位で優先。スコープは Global config（`~/.claude.json`）。`settings.json` では無視 |
| `copyFullResponse` | **2026-09-30 リファレンス収載**。`/copy` をコードブロックピッカーなしで常に応答全文コピーにする（既定 `false`）。ピッカーで **Always copy full response** を選ぶと `true` が書き込まれる。`/config` の **Skip the /copy picker**。スコープは Global config。`settings.json` では無視 |
| `defaultToAgentsView` | **2026-09-30 リファレンス収載**。引数なしの `claude` 起動で新規会話でなく [agent view](https://code.claude.com/docs/en/agent-view) を開く（既定 `false`。`disableAgentView` でオフの場合は無効）。`/config` の **Open agents view by default**。スコープは Global config。`settings.json` では無視 |
| `leftArrowOpensAgents` | **2026-09-30 リファレンス収載**。空プロンプトで `←` を押すとセッションをバックグラウンド化して agent view を開くショートカット（既定 `true`）。`false` でオフ（agent view からアタッチしたセッションの `←` デタッチは残る）。`/config` の **← opens agents**。スコープは Global config。`settings.json` では無視 |
| `prStatusFooterEnabled` | **2026-09-30 リファレンス収載**。プロンプトフッターに現在ブランチのオープン PR / MR バッジ（ステータス色付き下線）を表示する（既定 `true`）。`false` でバッジと背後の PR チェック自体を停止。`/config` の **Show PR status footer**。スコープは Global config。`settings.json` では無視 |
| `bashEditDiffEnabled` | Bash コマンドが Git リポジトリ内のファイルを変更した際の記録（端末に diff 表示＋PostToolUse フックへ `bashEditDiff` を渡す）。`true` で**全権限モード**で記録（`true` はユーザー設定 / `--settings` / managed からのみ有効。リポジトリの `.claude/settings.json` の `true` は無効だが `false` での無効化は可能）。既定は未設定＝auto / `bypassPermissions` モードで Claude Code が Bash 経由編集を指示した場合のみ記録。環境変数 `CLAUDE_CODE_BASH_EDIT_DIFF`（`0`=無効 / `1`=全モード記録）がセッション単位で優先。v2.1.269 で追加、パブリックベータ |
| `permissionExplainerEnabled` | **v2.1.257 で削除**。Bash / PowerShell の権限プロンプトで `Ctrl+E` を押してコマンド解説を出す機能ごと廃止された（キーバインド `confirm:toggleExplanation` も同時に削除） |
| `timeFormat` | （v2.1.257）UI 上の時刻表示形式。ターン終了時の `done 6:05 PM` やトランスクリプトビューのタイムスタンプに適用。`"auto"`（既定・ロケール準拠）/ `"12-hour"` / `"24-hour"` / `"24-hour-utc"`（UTC・`18:05Z` 形式、`timeZone` は無視）/ strftime パターン（`"%H:%M"` 等。`%` を含む値はパターン扱い、プリセット外のその他の値は `"auto"` 扱い）。`/config` の **Time format** はプリセットのみ提供、パターンは設定ファイルに直接書く。トランスクリプトビューではパターンがタイムスタンプ全体を置き換えるため日付も出したい場合は `"%Y-%m-%d %H:%M"` のように書く。スコープは Any file |
| `timeZone` | （v2.1.257）UI 上の時刻を表示するタイムゾーン。IANA タイムゾーン名（`"UTC"` / `"Europe/Dublin"` 等）。`timeFormat` が `"24-hour-utc"` の場合は無視される。認識できない名前ならシステムのタイムゾーンにフォールバック。既定は未設定（システムのタイムゾーン）。スコープは Any file |
| `switchModelsOnFlag` | 安全性分類器がリクエストをフラグした際の挙動。`true`（既定）= フォールバックモデルへ自動切替して継続、`false` = 対話セッションでは一時停止して切替か編集かを選ばせる（`-p` などダイアログを出せない場合はエラー終了）。`/config` の **Switch models when a message is flagged**。**サブエージェント内の挙動（v2.1.318、2026-11-07 巡回で反映）**: Agent ツールで起動したサブエージェント（組み込み・カスタムとも）では確認を出さず、`true`（または未選択）ならフォールバックモデルで再実行（セッションのモデルは不変）、`false` ならサブエージェントが `Agent terminated early due to an API error` で失敗する（拒否メッセージは親の transcript に出る）。フォールバックモデルがない場合はどちらの設定でも同様に失敗。v2.1.318 より前は設定にかかわらずフォールバックで再実行していた。フォールバック後のリクエストの effort はフラグされたリクエストの effort を維持する（2026-11-12 巡回で反映） |
| `enableWorkflows` | 動的ワークフローをユーザー単位で ON/OFF（プランの既定と違う挙動にしたい場合）。`/config` の **Dynamic workflows** がユーザー設定に書き込み、既定へ戻すとキーを削除する。未設定時は Pro プランのみ無効・その他は有効。組織全体で止める場合は `disableWorkflows`（Managed）を使う。`CLAUDE_CODE_DISABLE_WORKFLOWS` が優先 |
| `enabledPlugins` | プラグインの個別有効/無効。キーは `plugin-name@marketplace-name`、値は Boolean。どのスコープにもエントリが無いプラグインは `defaultEnabled` に従う。**（v2.1.349 で挙動変更。2026-12-18 巡回で反映。ハーネス影響大）** ①**対話セッションは、プロジェクトの `extraKnownMarketplaces` が設定されている場合、そのプロジェクトの `enabledPlugins` にある未インストールのプラグインをロードしなくなった**（`claude plugin install` するか `/reload-plugins` を実行する）。②**起動時に、プラグインのマーケットプレイスをプロジェクトだけが宣言している場合、またはプロジェクトがカスタム環境変数を設定している場合、自分の `enabledPlugins` にあるプラグインをダウンロードしなくなった**（`claude plugin install` が必要）。**「リポジトリに `enabledPlugins` を書いておけば clone 直後に自動で入る」前提のハーネス配布は成立しなくなったので、セットアップ手順に `claude plugin install` を明記すること**。`/plugin` や `claude plugin enable` が自動で書き込む |
| `prependPlugins` | **新設（2026-10 リファレンス収載）**。[Mods](https://code.claude.com/docs/en/plugins/mods/admin)（JS 関数フックを登録するプラグイン）のうち、**ユーザーがインストールした全 mod より前に**実行する managed プラグインを `plugin-name@marketplace-name` 配列で列挙する（列挙順に実行）。managed 設定で設定する場合、組み込みガードを維持するには `sec-default@builtin` をリストに含める。managed 設定では「組織のプラグイン」と見なされない id はスキップされる。**v2.1.325 以降、managed settings が宣言・有効化し本キー（または `appendPlugins`）に列挙したリモートマーケットプレースのプラグインは「組織のプラグイン」と見なされるようになり、`pluginDigests` は非推奨化・無視される**。スコープ: User or managed（managed 設定が無いマシンで Team/Enterprise サインインでないユーザーに限り user 設定からも読む。project / local / `--settings` は無視） |
| `appendPlugins` | **新設（2026-10 リファレンス収載）**。ユーザーがインストールした全 mod より**後に**実行する managed プラグインの配列（列挙順に実行）。`prependPlugins` と両方に載った id は prepend 側が優先。スコープ・制約は `prependPlugins` と同じ |
| `pluginConfigs` | プラグインの `userConfig` ダイアログで入力した**非機微**な設定値をプラグイン ID をキーに保存。`options`（オプション名 → string / number / boolean / string 配列）と任意の `mcpServers`（サーバー別ユーザー設定）を持つ。機微なオプションは macOS Keychain（非対応環境は `~/.claude/.credentials.json`）に保存される。スコープは user / managed |
| `fileCheckpointingEnabled` | 編集前にファイルスナップショットを取り `/rewind` で復元可能にする（既定 `true`）。`/config` の **Rewind code (checkpoints)**。`CLAUDE_CODE_DISABLE_FILE_CHECKPOINTING` と「どちらかが OFF なら OFF」。**（2026-12-22 巡回で補足）この設定キーが効くのは対話ターミナルセッションだけ**で、**VS Code 拡張のチャットパネルと Desktop の Code タブでスナップショットを止めるには環境変数 `CLAUDE_CODE_DISABLE_FILE_CHECKPOINTING` を使う**（変数はターミナルでも止める）。公式は**セッションが動くマシンの user 設定の `env` ブロックに置く**ことを推奨。**ハーネス観点**: 「チェックポイントを切る」をプロジェクト設定のキーだけで担保したつもりでも、IDE / Desktop 経由のセッションでは**スナップショットが取られ続ける**（機微ファイルを扱うリポジトリでは実害になりうる） |
| `minimumVersion` | バックグラウンド自動更新と `claude update` がこのバージョン未満をインストールしないようにする。`stable` チャンネルへ切り替える際に新しい `latest` ビルドからダウングレードされるのを防ぐ。`/config` でチャンネル切替時に「現在のバージョンに留まる」を選ぶと自動で書き込まれ、`latest` に戻すと削除される。Managed に置けば組織全体の下限を user/project から下げられなくできる |
| `preferredNotifChannel` | タスク完了・権限待ちのローカル通知方法。`/config` の **Local notifications**。既定 `"auto"`。旧版が `~/.claude.json` に残した値も読む |
| `inputNeededNotifEnabled` | 権限プロンプト・質問待ちの際にスマートフォンへプッシュ通知（既定 `false`）。Remote Control 接続中のみ送信。`/config` の **Push when actions required** |
| `agentPushNotifEnabled` | 長時間タスク完了時など、Claude が送る価値ありと判断した際のスマートフォンへのプッシュ通知（既定 `false`）。アカウントに同期され、Remote Control 接続中に届く。`/config` の **Push when Claude decides** |
| `remoteControlAtStartup` | 対話セッション開始時に Remote Control へ自動接続（`/remote-control` を待たない）。未設定時は組織の admin 既定 → Claude Code の既定の順。`--remote-control` はこのキーが `false` でも 1 セッションだけ有効化する。**project / local 設定の `true` は無視され、`false` は managed の `true` より優先される**（リポジトリは自分のチェックアウトで自動接続をオフにできるがオンにはできない。2026-11-03 時点の settings 優先規則表に明記）。旧版が `~/.claude.json` に残した値も読む |
| `disableRemoteControl` | Remote Control を無効化（既定 `false`）。`claude remote-control`・`--remote-control`・自動起動・セッション内トグルを全て拒否し、組織ポリシーによる無効化である旨を表示。Managed に置けば MDM でデバイス単位に強制できる |
| `disableAgentView` | バックグラウンドエージェントとエージェントビュー（`claude agents`, `--bg`, `/background`, オンデマンドスーパーバイザ）を無効化。`CLAUDE_CODE_DISABLE_AGENT_VIEW` と「どちらかが OFF なら OFF」 |
| `syncClaudeAiSkills` | claude.ai アカウントで有効なスキルのダウンロード・ロードを止める。**2026-09-17 ドキュメント改訂で同期が自動化**: claude.ai アカウントでサインインしたターミナルセッション（対話・非対話とも）と Cowork / クラウドセッションで `~/.claude/skills/synced/` へ自動ダウンロードされる（従来は `-p` + `CLAUDE_CODE_SYNC_SKILLS` 設定時のみ）。`false` でダウンロード停止＋同期済みスキルのロード停止（user / managed 設定なら `~/.claude/skills/.trash/` へ移動）。**`false` のみ有効**で `true` は未設定と同義。スコープは user / local / managed / `--settings`（リポジトリからは無効化できない） |
| `syncClaudeAiPlugins` | **新設（2026-09-17 リファレンス収載）**。claude.ai アカウントで有効なプラグインのダウンロード・ロードを止める。プラグインはサインイン済みターミナルセッション開始時と Cowork / クラウドセッションで `~/.claude/plugins/synced/` へダウンロードされ `<name>@synced` としてロードされる。`false` でダウンロード停止＋同期済みプラグインのロード停止（user / managed なら `~/.claude/plugins/.trash/` へ移動）。**`false` のみ有効**。個別に切るなら `enabledPlugins` に `"<name>@synced": false`。スコープは user / local / managed / `--settings`（リポジトリからは無効化できない。managed の `true` があっても任意ソースの `false` が勝つ deny-only キー） |
| `disableClaudeAiConnectors` | claude.ai の MCP コネクタの取得・接続を停止（既定 `false`）。**いずれかのスコープの `true` が優先**されるため、コミット済みプロジェクト設定でリポジトリ単位のオプトアウトはできても、project の `false` で user/managed の `true` は覆せない。v2.1.182 以降。`ENABLE_CLAUDEAI_MCP_SERVERS=false` と「どちらかが OFF なら OFF」 |
| `disableDirectMcpSkills` | **コネクタ以外の MCP サーバー由来スキル（Skills over MCP）の有効 / 無効**（Managed 設定、2026-12-16 巡回で収載）。**いずれかの admin ソースの `true` が優先**され、オンにするには使用している**最上位 admin ソース**で明示的に `false` を書く（HKCU レジストリの `false` は無視される）。Team / Enterprise では既定オフ、**クラウドプロバイダ（Bedrock / Claude Platform on AWS / Google Cloud Agent Platform / Claude Models on Google Cloud / Microsoft Foundry）でも既定オフ**で、`false` にすると v2.1.347 以降で有効になる。要 v2.1.331+（クラウドプロバイダは v2.1.347+）。詳細は specs/claude/mcp.md §8.15 |
| `inferenceIdpOidc` | **デバイス管理経由の会社アカウントサインイン**（Managed 設定、v2.1.347、2026-12-16 巡回で収載）。`ANTHROPIC_BASE_URL` と併せて managed settings / MDM ポリシーに設定すると、開発者は **`apiKeyHelper` スクリプトなしで自社 IdP 経由で LLM gateway にサインイン**できる。Claude Desktop はこのキーを無視し、自前の設定から同名キーを読む。`CLAUDE_CODE_USE_BEDROCK` 等でクラウドプロバイダを選んでいる場合、Claude Code は `inferenceIdpOidc` を無視する |
| `skipWebFetchPreflight` | WebFetch のドメイン安全性チェック（取得前にホスト名を `api.anthropic.com` へ送る）をスキップ。Bedrock / Vertex / Foundry など Anthropic 宛通信が塞がれた環境向け |
| `skipAutoPermissionPrompt` | **v2.1.353 以降、このキーは何もしない**（2026-12-20 巡回で反映。v2.1.353 で Auto Mode 初回切替時の長い告知そのものが削除されたため）。キー自体は受理され続けるので設定ファイルに残しても害はない。**v2.1.352 以前**では `true` で、自分または組織が Auto Mode を有効にした後に出る一度きりのターミナル告知をスキップ。スコープは user / managed（リポジトリからは設定できない） |
| `skipDangerousModePermissionPrompt` | `--dangerously-skip-permissions` または `defaultMode: "bypassPermissions"` で `bypassPermissions` に入る前の確認ダイアログをスキップ。一度承認するとユーザー設定に `true` が自動で書き込まれる。スコープは user / local / managed（信頼されていないリポジトリからは設定できない） |
| `gcpAuthRefresh` | Google Cloud の Application Default Credentials が期限切れ・読み込み不能になった際に実行する自前のリフレッシュコマンド（`awsAuthRefresh` の GCP 版） |
| `processWrapper` | （macOS / Linux、スコープ user / managed）Claude Code が起動するバックグラウンドプロセスの前段に企業ランチャーコマンドを挟む。ランチャーは自身のコマンドラインに Claude Code のものが追記された形で呼ばれるため、最後に exec する必要がある（[corporate-launcher](https://code.claude.com/docs/en/corporate-launcher) 参照）。v2.1.210 以降。`CLAUDE_CODE_PROCESS_WRAPPER` が優先 |
| `forceLoginGatewayUrl` | （Managed のみ）`/login` の Cloud gateway 画面が接続するゲートウェイ URL を指定。画面には URL 入力欄が無く、未設定だと「IT 管理者に問い合わせ」と表示される。`forceLoginMethod` 未設定時はこのキー単独で Cloud gateway 画面が開く。`forceLoginMethod: "gateway"` はログイン方式ピッカーも消す。`claudeai` / `console` を指定した場合はそちらが優先されるため、両方を整合させて設定する |
| `gatewayInternalNetworks` | （Managed のみ、v2.1.268 以降）組織が内部ネットワークとして使っているパブリック IPv4 ブロックを宣言し、そこにある [cloud gateway](https://code.claude.com/docs/en/claude-apps-gateway) への `/login` を許可する。未設定時 `/login` はプライベートアドレス上のゲートウェイのみ受け付ける。値は IPv4 CIDR 文字列の配列（最大4件、各 `/8`〜`/32`、相互非重複かつプライベート空間と非重複。直接接続のみ・マシン自身のアドレスも同ブロック内であることが必要）。ドキュメント用レンジ・VPN/NAT64 ローカルレンジ・予約空間は拒否。値が不正だと修正まで**そのマシンの新規ゲートウェイサインインを全て拒否**する（既存サインインは継続）。マシン上の managed ソースからのみ読まれ、server-managed settings や HKCU では無視（`forceLoginGatewayUrl` と同じ扱い） |
| `managedSourcesBehavior` | （Managed のみ、v2.1.242 以降）複数の managed ソースが同一マシンに配信されたときの合成方法。`"first-wins"`（既定）は**ポリシーキーを1つでも持つ最上位のソースだけを採用**し、残りは「全 admin ソースから読むキー」を除き無視する。`"merge"` は配信された全 admin ソースを種類別に合成する: リスト（`permissions.allow`・`hooks`・`sandbox.network.allowedDomains`・`deniedMcpServers` 等）は全ソースの要素を結合、ロック（`allowManagedHooksOnly`・`permissions.disableBypassPermissionsMode`・`crossSessionInbound` 等）は最も厳しい値、制限リスト（`availableModels`・`allowedMcpServers`・`strictKnownMarketplaces`・`allowedChannelPlugins`・`fallbackModel` チェーン）はそれを設定する最上位ソースの内容を丸ごと採用、**値を丸ごと採用する種別**（`sandbox.credentials.awsPairs`・`sandbox.ripgrep`。v2.1.257 以降。下位ソースの要素・フィールドを合成せず最上位ソースの値をそのまま使う）、最上位ソース限定キー（`apiKeyHelper`・`awsAuthRefresh`・`awsCredentialExport`・`gcpAuthRefresh`・`otelHeadersHelper`・`proxyAuthHelper`・`forceLoginOrgUUID`・`forceLoginMethod`・`forceLoginGatewayUrl`・`parentSettingsBehavior`・`modelPicker`・`permissions.defaultMode`）は最上位ソースのみ、`env` は変数単位でマージ（両モード共通）、その他は最上位ソースの値。**本キー自身は「本キーかポリシーキーを持つ最上位ソース」からのみ読まれる**ため、下位ソースが自分を merge 対象に引き上げることはできず、server-managed settings が届かないマシンでは MDM プロファイル側にも書く必要がある。Windows HKCU と埋め込みホストの親設定は merge に参加しない。`managed-settings.json` は最下位の admin ソースなので、そこに `"merge"` を書いても合成相手がいない。`"merge"` は最上位より下の全ソースが管理者の統制下にある場合のみ使う（下位ソースの allow ルールが加算されるため）。`/status` の `Setting sources` 行に `(remote + file, merged)` のように表示される |

> **managed 設定ソースが JSON オブジェクトとしてパースできない場合（2026-09-05 時点の公式 managed-settings ドキュメントで細分化）**: managed 設定ファイル・drop-in ファイル・MDM plist・HKLM レジストリ値のいずれかが**存在するのにパースできない**と、Claude Code は**他の admin ソースがポリシーを供給していても起動を拒否**し、原因のソース名を挙げたエラーを表示する。
>
> - **managed 設定ファイル / drop-in ファイル**: JSON として不正、またはトップレベルがオブジェクトでない
> - **MDM plist**: macOS の `plutil` が malformed と報告する、または変換結果が JSON オブジェクトでない
> - **HKLM レジストリ値**: `Settings` 値が文字列でない・空・JSON オブジェクトを保持していない
>
> 一方、次の 3 つは起動拒否にならない: ①ファイル・プロファイル・レジストリ値が**存在しない**（そのソース無しで起動）、②**空の** managed 設定ファイルは `{}` 扱い、③ユーザーが書ける **HKCU** の不正値は起動をブロックせず `/status` と `claude doctor` に注意として表示される。
>
> なお、managed 設定ファイル・drop-in・`managed-settings.d/` が**読めない**（パース以前の I/O 失敗）場合は従来どおり、他の admin ソースがポリシーを供給していなければ claude.ai / Claude Console 認証のセッションが起動時に「管理者に連絡してください」と表示して終了する。
>
> また `policyHelper` が出力する `managedSettings` に対しては通常の managed ソースより厳しく、エントリ単位の修復は同様に行うものの**修復後もスキーマ違反が残ればヘルパー実行全体が失敗扱い**となり、起動時はヘルパーが非ゼロ終了した場合と同じく起動を拒否する。

> **承認が必要になった managed 設定（v2.1.251）**: サンドボックスの TLS を終端する、サンドボックストラフィックを自前のプロキシへ流す、認証情報を注入する、サンドボックス隔離を弱める、といった server-managed 設定は適用前にユーザー承認を要求するようになった。`ANTHROPIC_CUSTOM_HEADERS`（managed / project 設定由来）も同様。あわせて managed 設定の承認ダイアログは、**前回承認時からの差分だけ**を列挙するようになった。同一の Claude apps gateway へ再サインインしても設定が変わっていなければ承認プロンプトは再表示されない。

| `desktopSessionCleanupPeriodDays` | Claude Desktop が書き込んだセッションのトランスクリプト保持除外に上限日数を設ける（v2.1.248）。従来 30 日でクリーンアップされ Desktop / Cowork のセッションが消えていた問題の修正に伴い追加。アプリ内に残っている限り除外されるが、本キーで上限を設定できる（組織ポリシーが保持期間を管理している場合を除く）。**【2026-12-30 巡回で訂正。射程が狭まった。データ保持方針に直結】対象は Claude Desktop の「Code タブ」のトランスクリプトのみで、Cowork は対象外**: `claude-directory.md` が **Code tab transcript retention** と **Cowork transcript retention** の2節に分割され、**Cowork 側には本キーが効かないことが明記された**。**閉じたローカル Cowork セッションのトランスクリプトは、どれだけ古くても Claude Code が削除しない**（削除しうるのは Claude Desktop 側で、例として HIPAA 構成下）。セッションが**開いている間**に限り、managed settings の `cleanupPeriodDays` が効いていればセッションが使わなくなったトランスクリプトを Claude Code が削除することがある。**＝「本キーで Cowork の保持期間も縛れる」という従来の読み（本 specs の旧記述を含む）は誤り。** なお Code タブ側も、managed settings の `cleanupPeriodDays` が効いている場合や HIPAA 構成下では**本キーの上限は無視され `cleanupPeriodDays` で削除される** |
| `policyHelper` | （Managed のみ）起動時に managed settings を計算する実行ファイルを走らせ、その出力をそのセッションの managed settings として扱う。デバイスポスチャ・ID・リモートサービスから動的にポリシーを導出する用途。**macOS plist / Windows HKLM レジストリ / managed settings ファイルのいずれか**（最優先の managed ソース）に置かれた場合のみ実行され、サーバー管理設定・HKCU・親設定由来のものは無視される。`path` / `refreshIntervalMs` / `timeoutMs` を持つ。`path` は正規化済み絶対パス（`.` / `..` セグメント不可）で、Windows ではドライブレター付きパスか UNC パスかつ `.exe` 終端であること。**ヘルパー実行が失敗する条件（2026-08-31 時点で明文化）**: `path` が規則違反 / `path` に通常ファイルが無い（存在確認も `timeoutMs` の予算内で行うため応答しないネットワークマウントでも失敗する） / 非ゼロ終了・`timeoutMs` 超過・実行権限なしで起動しない / stdout または stderr へ 1 MiB 超を出力 / stdout が単一 JSON オブジェクトでない・`managedSettings` に修復不能なスキーマ違反がある。**起動時の実行に失敗すると Claude Code は理由を表示して起動を拒否する**（対話セッション・`claude -p`・Agent SDK・バックグラウンドセッション・大半のサブコマンドが対象。非ゼロ終了／タイムアウト時は stderr も表示）。この拒否は意図的な設計なので、障害耐性が必要なヘルパーは自前キャッシュから応答して `0` で終了させる。バックグラウンド更新の失敗時は直前に成功したポリシーを維持する（`--debug` で毎回の stderr がデバッグログに残る）。`policyHelper` の値自体が不正（裸のパス文字列、`timeoutMs` が最小値未満など）な場合はドロップされたエントリとして報告し、ヘルパーを実行せず残りの managed 設定でセッションを開始する。起動時の `forceRemoteSettingsRefresh` チェックはヘルパーより先に全 admin ソースを読む。`managedSettings` キーを含まない envelope で `0` 終了した場合は managed 設定に何も寄与せず、他ソースが通常どおり適用される。無効化はキーを削除して行う（stdout 上限は 1 MB ではなく 1 MiB） |
| `strictPluginOnlyCustomization` | （Managed のみ）skills / agents / hooks / MCP サーバーを user・project ソースから読み込ませず、プラグインと managed settings 由来のみに限定する。`true` で 4 種すべて、または `["skills","agents","hooks","mcp"]` の配列で個別指定。`strictKnownMarketplaces` と組み合わせるとカスタマイズのサプライチェーン全体を統制できる |
| `disableCommandPluginSources` | （Managed のみ）マーケットプレースが宣言したコマンドをユーザーのマシンで実行してインストールする `command` プラグインソースをブロック。`true` でコマンドを実行せず、command ソースのプラグインを install/update せず、既にインストール済みのものもロードしなくなる。未設定時は `allowManagedHooksOnly` に追随する。マーケットプレースの `headersHelper` コマンド（アーカイブ取得時の認証ヘッダ生成）も、本キーが明示的に `false` でない限りブロックされる（managed 設定自身が宣言したマーケットプレースは例外）。v2.1.229 以降 |
| `modelPricing` | （Managed のみ、v2.1.242 以降）組織の契約単価・割引倍率をコスト表示に反映させ、定価の代わりに使う。適用先は `/usage`・ステータスライン・Agent SDK の `total_cost_usd`・`--max-budget-usd`・OpenTelemetry のコストメトリクス／イベント。単価は管理者が自分で書く（契約や Console からは読まない）。任意の `multiplier`（0 超 10 以下、全コストに乗算。1 未満は割引、1 超はマークアップ＝社内チャージバック用。1 超は v2.1.271 以降で、旧バージョンは警告付きで無視し残りを適用）と任意の `overrides`（モデルID → `input` / `output` / `cacheRead` / `cacheWrite` の百万トークンあたり USD、4 つとも必須、各 0〜10000）を持つ。fast モード加算や US-only 推論単価は加算されない。行のキーが組み込みモデルIDなら、そのモデルの日付付きスナップショットIDやプロバイダ固有IDすべてに適用され、それ以外のキー（ゲートウェイのエイリアス等）はその ID 限定。Bedrock のアプリケーション推論プロファイルは解決後のモデルの行が適用される。パースできない行・`multiplier` は落として残りを使う。user / project / local / `--settings` / Windows HKCU では無視。server-managed settings 経由の場合、そのセッションの設定取得が完了するまでは定価表示。**v2.1.334 で `cacheWrite5m` / `cacheWrite1h` と（Haiku 5.5 向け）`longPrompt` を追加**（ゲートウェイ側 `pricing.overrides` では `cache_write_5m` / `cache_write_1h` / `long_prompt`。旧キーも引き続き有効。2026-12-13 巡回で反映）。**`overrides` の各行は5つの単価すべてを要求する**が、レガシーの `cacheWrite` は未設定のキャッシュ書き込み単価を埋める（v2.1.334 より前は `cacheWrite` が必須）。Haiku 5.5 の長プロンプト単価は行に `longPrompt` オブジェクト（`abovePromptTokens: 100000` ＋ `input` / `output` / `cacheRead` / `cacheWrite5m` / `cacheWrite1h`）を足す。要 v2.1.334+（2026-12-19 巡回で settings-reference の記述を反映） |
| `disableSideloadFlags` | （Managed のみ）`--plugin-dir` / `--plugin-url` / `--agents` / `--mcp-config` を起動時に拒否する（これらは `strictKnownMarketplaces` を単発で回避できてしまうため）。拒否されたフラグ名を挙げてエラー終了し、内部的に CLI をこれらのフラグ付きで起動する経路（現状は Desktop の Cowork ローカルセッション）にも同じチェックを適用する。クラウドセッションではサーバーが `--mcp-config` で渡した MCP サーバー（`type: "sdk"` のインプロセス以外）を落としてセッションを開始する。v2.1.193 以降 |
| `sshConfigs` | （user / managed、Desktop アプリのみ）Desktop の環境ドロップダウンに SSH 接続を追加する。各要素は必須の `id` / `name` / `sshHost` と任意の `sshPort` / `sshIdentityFile`。managed で定義したものは managed 表示となり、ユーザーは選択のみ可能で編集・削除できない |
| `sshHostCommands` | （User or managed、Desktop アプリのみ）ホスト名をコマンド実行で得る SSH 接続を Desktop の環境セレクタに追加。各要素は必須の `id` / `name` / `command` と任意の `sshIdentityFile` / `startDirectory`。コマンドは**シェルを介さず**実行される。managed 設定ファイルまたは MDM ポリシー 1 つからのみ読み、server-managed 設定では無視。Claude Desktop v3.6556.0+（macOS / Linux、Claude アカウント必須）。**v2.1.307 より前の Claude Code では Edit ツールが本キーを `Unrecognized field` として拒否**するため手編集が必要 |
| `sshHostAllowlist` | （Managed のみ、Desktop アプリのみ）Desktop の SSH セッションが接続できるホストを制限。大文字小文字を無視し、`*` は任意ホスト、`*.example.com` は `example.com` とその全サブドメイン、それ以外は `~/.ssh/config` 解決後のホスト名との完全一致。空配列で SSH セッションを無効化 |
| `browserExternalPageTools` | （Managed のみ、Desktop アプリのみ）Desktop の Browser ペインで Claude のツールが外部ページを読んだり操作したりするのを止める（`"disabled"`、Desktop は `"disable"` も受理）。人が外部サイトを開くことは可能で、ローカル開発サーバーのプレビューに対するツール利用も継続する。CLI はこのキーを無視 |
| `disableBrowserExternalNavigation` | （Managed のみ、Desktop アプリのみ）Desktop の Browser ペインの外部ブラウジングを人・Claude 双方に対して無効化（JSON の `true` のみ有効）。localhost の開発サーバープレビューは動作し続ける。CLI はこのキーを無視 |

> 補足: `allowedMcpServers` / `deniedMcpServers` 述語の `${VAR}` 参照は v2.1.166 で正しくマッチするようになった。Managed settings は invalid なエントリが含まれても、v2.1.166 から残りの valid policy は enforce される（従来は silently 全無効化）。

> **v2.1.349 のサンドボックス挙動変更（2026-12-18 巡回で反映。ハーネス影響大）**
>
> - **ネットワークプロンプトの流れが変わった**: 許可していないサイトへのコマンドは**即座に失敗**し、ターン終了後にカードで許可を尋ねる方式になった（`Ctrl+X O` = このセッションのみ許可、`Ctrl+X Y` = 常に許可。許可後 Claude が再試行する）。**「プロンプトで止まって待つ」前提のハーネス手順（ネットワークアクセスを含む初回セットアップ等）は、1 回目が失敗する前提で書くこと**
> - **（macOS / Linux）サンドボックス化セッションはシェル起動ファイルを空のフォルダで実行する**: **プロジェクト限定のエイリアス・関数が読み込まれない**。Claude Desktop では変数も読み込まれない（settings の `env` を使うこと）。**`.zshrc` のプロジェクト用エイリアスに依存するハーネス手順は壊れる**
> - **起動ファイルを毎コマンド読むシェル（`.zshenv` 等）では、変数を設定する Bash コマンドがサンドボックス外で走る前に確認を求める**（`claude -p` では拒否）
> - **末尾が空白のサンドボックスパスの扱いが変わった**（macOS / Linux / WSL）: `allowRead` / `allowWrite` はその正確な名前のみを開くようになったため、**設定値から末尾の余計な空白を取り除くこと**
> - あわせて `sandbox.autoAllowBashIfSandboxed` 有効時に `Monitor` ツールのコマンドが常に権限プロンプトになる不具合が修正され、Bash の権限ルールに従うようになった

> **Managed 設定の不正値は fail-closed（v2.1.282、sandbox は v2.1.283）**: 読めない managed 値は「より制限的な側」に倒される（fail-closed）。主な例 — `permissions` の `deny` / `ask` が読めないと `allow` と `additionalDirectories` を withhold（= 適用を保留して無効化）、`allowedMcpServers` / `allowedProviders` / `allowedHttpHookUrls` / `allowedChannelPlugins` / `availableModels` 等の許可リストが不正だと**空許可リスト強制**（`allowedProviders` の空リストは起動不可）、`availableModelsMatch` 不正は `exact` 扱い、`crossSessionInbound` 不正は `refuse`、`strictPluginOnlyCustomization` 不正は `true`、`deniedMcpServers` / `deniedModels` / `blockedMarketplaces` / `enabledPlugins` は不正エントリのみ除去、不正 `permissions.defaultMode` は `default`、不正 `disableAllHooks` は警告付きドロップ、`gatewayInternalNetworks` は最上位ソース不正時に新規ゲートウェイサインイン全拒否。`sandbox` はフィールド単位検証。**その他の詳細（2026-11-12 巡回で増補）**: `autoMode` の `soft_deny` / `hard_deny` が読めないと `allow` と `environment` を withhold / `permissions`・`autoMode`・`worktree`・`attribution` はフィールド単位で修復 / `null` はキー削除扱い / 引用符付き `"true"` / `"false"` は Boolean として読む / withhold・修復は `/status` が通知 / `sandbox.credentials` の回復可能な不正エントリは `mode: "deny"` へ降格、回復不能なエントリは除去 / `sandbox.failIfUnavailable` の不正値はドロップ / `network.deniedDomains` 不正時は `allowedDomains` も withhold、`filesystem.denyRead` / `denyWrite` 不正時は `allowRead` / `allowWrite` の両方を withhold / `allowedHttpHookUrls`・`httpHookAllowedEnvVars` は managed のリストが空になっても他ファイルのエントリのマージが継続する。

> **【2026-12-24 巡回で収載】`/sandbox` から「No sandbox」の選択肢が消える条件**: **①管理者が `allowManagedDomainsOnly` を有効にしている**、かつ**②ユーザー設定 `~/.claude/settings.json` でサンドボックスをオンにしている**の両方が成立すると、**「No sandbox」オプションが出なくなる**。戻すには**ユーザー設定から `sandbox.enabled` キーを削除する**しかなく、**そのユーザー設定に依存している他プロジェクトでもサンドボックスがオフになる**（副作用が全プロジェクトに及ぶ）。`sandbox.enabled` をユーザー設定に書く運用は、管理下の組織では「個別プロジェクトで外せなくなる」方向に働く点に注意。
>
> **admin-required sandbox（v2.1.285）**: managed settings / `--settings` の `allowUnsandboxedCommands: false`、または managed の `allowManagedDomainsOnly: true` で sandbox が *admin-required* になり、**リポジトリ（project / local）設定のうち sandbox を緩和する方向のキーを無視**する（残るのは deny 系エントリと `autoAllowBashIfSandboxed` のみ）。managed が `allowUnsandboxedCommands: true` を明示している場合、`--settings` の `false` だけでは admin-required にならない。無視の対象はあくまで**リポジトリ由来の sandbox 制御**（と後述ロックの対象パス・ドメイン配下の許可）であり、ロックの及ばない範囲では `Edit` / `WebFetch` などツール自体の許可ルールや `additionalDirectories` は引き続きリポジトリのルールに従う。開発者自身の `~/.claude/settings.json` / `--settings` は managed-only ロックが覆っていない限り有効。さらに admin-required でなくても効くロックがある: **(a)** managed / `--settings` の `network.deniedDomains` または `WebFetch(domain:)` deny → リポジトリの `httpProxyPort` / `socksProxyPort` を無視、**(b)** `network.strictAllowlist`（managed / `--settings` / user）→ プロキシポート・`allowedDomains`・`WebFetch` allow を無視、**(c)** managed / `--settings` の `filesystem.denyRead` / `Read(...)` deny / `credentials.files` → 拒否パス配下の `allowRead` / `allowWrite` / `Edit(...)` allow / `additionalDirectories` を無視。なお `sandbox.network.httpProxyPort` / `socksProxyPort` でローカルプロキシへ委譲するとポート適用後は `allowedDomains` / `deniedDomains` / `strictAllowlist` / 承認プロンプト / local-address チェックが**全停止**する（ポートを設定できるファイルには段階規則あり: `allowManagedDomainsOnly` 時は managed のみ → admin-required / ネットワークロック時は managed・`--settings`・user → それ以外は任意。v2.1.285 以前は任意のファイル可）。また `Bash(dangerouslyDisableSandbox:true)` の **ask ルール**でサンドボックス外再試行をプロンプト化でき、これは auto / `bypassPermissions` モードでも出てマッチする allow ルールより優先される。

> **auto モードのコマンド単位許可ドメイン（v2.1.271+、2026-11-12 巡回で収載）**: auto モード＋サンドボックス有効時、Bash / PowerShell / Monitor コマンドは「そのコマンド限定のホストリスト」を宣言でき、分類器がコマンドとホストを一括審査する（設定ファイルにもセッション許可にも残らない）。ホストを宣言したコマンドは必ず分類器行きになる。ask ルールがあればプロンプトにホストが併記され 1 回の承認で済む。`deniedDomains` は依然ブロックされ、`strictAllowlist` / `allowManagedDomainsOnly` 有効時はコマンド単位リスト自体が拒否される。適用中は未宣言ホストへの接続をプロンプトなしで拒否し、ホスト名をコマンド結果に返す。

#### サンドボックスが「黙って起動していない」ことの検出（**2027-01-02 巡回で新規収載**。`sandbox-troubleshooting` ページ）

> **Bash サンドボックスを有効にしていても、起動に失敗していればシェルコマンドはサンドボックス外で走る。** 検出の合図は2つ——**`/sandbox` が Dependencies タブしか表示しない**、または **`/status` が `Sandbox not running` を挙げる**。どちらも「Bash サンドボックスの起動に失敗し、Claude のシェルコマンドが非サンドボックスで走りうる」ことを意味する（公式の表現）。原因を直して Claude Code を再起動するまで、保護は効いていない。
>
> **ハーネス側の担保は [`sandbox.failIfUnavailable`](#)**（起動不可時にエラー終了）。**これを設定していない無人セッションは、サンドボックスが落ちたまま完走しうる**ので、サンドボックスを前提にした権限設計では必ず併設すること。

**Linux / WSL2: 消え残る 0 バイトのマスクファイル**（同ページ）。サンドボックス化コマンドの実行中、**まだファイルが存在しない deny パス**には 0 バイトの読み取り専用プレースホルダが見えることがある。**バックグラウンドのサンドボックスコマンドが走っている最中にセッションをバックグラウンドへ送る**等で消え残ると、**同名のファイル / フォルダの作成が、後のセッションでも失敗し続ける**。対処は起点フォルダで `claude doctor` を実行し、`errors` ページの "Stale sandbox mask files left by a killed session" の手順で削除する。

#### スタンドアロンサンドボックスランタイム `srt`（**2027-01-02 巡回で新規収載**。`sandbox-environments` ページ。**これまで specs に 1 文字も無かった**）

`@anthropic-ai/sandbox-runtime`（コマンド名 `srt`）は、Claude Code 自体を外側からサンドボックスに入れて起動する別パッケージ。`srt claude` で起動し、**単体の MCP サーバーやヘルパープロセスの隔離にも同じコマンドが使える**。組み込みサンドボックスとは設定ファイルが別で、`~/.srt-settings.json` または `--settings` で渡す（スキーマはパッケージの [README](https://github.com/anthropics/sandbox-runtime)）。

- **依存パッケージ**: Linux / WSL2 は組み込みサンドボックスと同じ `bubblewrap` / `socat` に加えて **`ripgrep` が要る**（Claude Code は同梱しているが、**ランタイムは PATH から解決する**ためディストリのパッケージマネージャで別途入れる）。macOS は追加不要（Seatbelt を使う）
- **最低限 write を許可すべきパス**: プロジェクトディレクトリ／`~/.claude` と `~/.claude.json`／Claude Code のランタイムファイル置き場（`CLAUDE_CODE_TMPDIR` 未設定なら Linux・WSL2 は `/tmp`、macOS は `/private/tmp`。**macOS の `/tmp` は symlink で、Seatbelt は解決後のパスを見る**）
- **最低限 allow すべきドメイン**: `api.anthropic.com`（**サードパーティプロバイダ利用時も残すこと** — WebFetch のドメイン安全性チェックが既定でここを呼ぶ。`skipWebFetchPreflight: true` なら不要）／`claude.ai` と `platform.claude.com`（OAuth サインインとトークン更新）
- **Linux / WSL2 では write grant は「既に存在するパス」にしか効かない**。新規環境では初回起動前に `mkdir -p ~/.claude` と `~/.claude.json` の作成が要る
- **ランタイム自体は、write を許可したどのパスの外側のプレフィックスに入れる**（`npm install -g`）

**設定なしでも無設定では止まらない（ハーネス設計上の要注意点）**

- `~/.srt-settings.json` が**存在せず** `--settings` も渡さない場合、**ランタイムは止まらずに起動する**。ネットワークは遮断され、書き込みは `/tmp/claude`・`~/.npm/_logs`・`~/.claude/debug` 等の組み込みパスに限定される。**公式が「きれいに起動したことを、設定が読まれた証拠と取るな」と明記している**
- 設定ファイルが**存在するが空・読めない・不正**な場合は**起動を拒否**する（`--settings` で渡したファイルが存在しない場合も拒否）

**設定なしで必ず拒否される書き込み（`denyWrite` > `allowWrite`）**

プロジェクトルートの `.git/hooks`、`.mcp.json`、`.claude/commands`、`.claude/agents`、シェル起動ファイル、および **`.git/config`（`filesystem.allowGitConfig: true` を設定しない限り）**。

> **【最重要・プラットフォーム差】Linux / WSL2 の必須 deny リストは起動時に1回だけ構築される**: プロジェクトルートはカバーし、その時点で存在するネストしたコピーは**ベストエフォートの浅いスキャン**（正確な意味論は README の `mandatoryDenySearchDepth` 節）でカバーするが、**セッションが後から作ったものは一切カバーしない**（`git init` / `git clone` / スキャフォールディング）。**macOS は書き込み時に判定する**ため、セッション中に作られたネストしたファイル・リポジトリもカバーされる。
>
> **＝ Linux / WSL2 で無人実行するハーネスは、セッション中に新しいリポジトリを作ると、その `.git/hooks` や `.claude/` が書き込み可能になりうる。** 公式も「無人実行の後は、書き込み可能に残したパスと、**Linux / WSL2 ではセッションが作ったもの**を確認せよ」としている。
>
> あわせて、**Claude Code が設定を読む他のパスも `denyWrite` で塞ぐこと**（公式明記）。サンドボックス内セッションがそれらを書ければ、**次回の非サンドボックス起動で走るフック・権限ルール・MCP サーバーを永続化できる**。

#### サンドボックス実挙動の注意点（2026-11-12 巡回で反映）

- **ローカルアドレス解決の拒否**: プロキシは許可リスト通過後に名前解決し、ループバック / リンクローカル（`169.254.169.254` のクラウドメタデータを含む）/ 自機アドレスのみに解決される名前への接続を拒否する。`localhost`・`*.localhost` は例外で、`10.0.0.0/8` 等のプライベート範囲へは接続可。回避は `allowedDomains` に `"127.0.0.1:8080"` 等を直接追加する。上流の企業プロキシ経由ではこのチェックは省略される
- **IPv6 は括弧表記**（v2.1.229+）: 曖昧な綴りは deny 側では全解釈を拒否、allow 側では破棄されることがある（`claude doctor` が警告）
- **git メタデータの掃除**: サンドボックスコマンド終了後、サンドボックス設定の構築時点に無かった `HEAD`・`objects`・`refs` の新規トップレベルエントリを削除する（`HEAD` が既存だった場合は中身入りの `objects` / `refs` も削除）
- **macOS の symlink deny**: deny パスが symlink を通る場合は実体パスも deny される（メタ文字を含む `denyWrite` も、最初のメタ文字より前が symlink なら実体側も対象）
- **OS プリミティブ**: macOS は Seatbelt、Linux は bubblewrap

#### Fable と usage credits（2026-11-12 巡回で反映）

- `/model` ピッカーの Fable 行には「Requires usage credits」が表示される
- usage credits への同意プロンプトは、Remote Control 接続中・バックグラウンドセッション・エージェントチームのチームメイトセッションでは `dialogExpiry`（既定 5 分）まで保留され、無応答ならリクエスト未送信のままターンが終了しトランスクリプトに通知が残る
- `-p` 非対話や同意 UI を持たない SDK ホストでは確認なしで usage credits に課金される

#### スペルチェック（`spellcheck`）— v2.1.235

プロンプト入力欄のテキストのみを対象とし、Claude の応答やファイルは検査しない。シェルモード（`!`）・`Ctrl+R` 履歴検索・音声入力中、およびスクリーンリーダーモードでは何も検査しない。

- **前提**: `aspell` / `hunspell` / `ispell` のいずれかを PATH に用意する。Claude Code はこの順で最初に見つかった1つを実行する（Windows のパッケージマネージャが置く `.cmd` シムも対象）
- **スキップ対象**: `/help` 等のコマンド、`@` メンション、URL、ファイルパス、`--verbose` 等のフラグ、数字・アンダースコア・2文字目以降の大文字を含む語、バッククォート内テキスト、中国語・日本語・韓国語・タイ語・ラオ語・クメール語・ミャンマー語
- **単語の除外**: Claude Code 自身の単語リストは持たない。チェッカーのパーソナル辞書に追加し、Claude Code を再起動する
- **停止条件**: チェッカー未インストール / `checker` 指定のものが不在 / 連続2回の失敗 / 15秒超のタイムアウトが3回、のいずれかで当該セッションのチェックを停止。原因は `claude --debug` 実行時の `~/.claude/debug/<session-id>.txt` の `[spellcheck]` 行で確認できる

> ハーネス設計上の注意: プロジェクト設定に書いても効かないため、**リポジトリにコミットして配布することはできない**。組織で強制したい場合は Managed 設定を使う。

#### セルフホスト環境（self-hosted-runner）— v2.1.224 で公開ベータ

Team / Enterprise 向けに、クラウドセッションを自社ホスト上で実行する `claude self-hosted-runner` コマンドが追加された（Linux / macOS）。Owner/admin が管理画面で「Allow self-hosted environments」を有効化して利用する。詳細な全フラグは `claude self-hosted-runner --help` および [reference](https://code.claude.com/docs/en/self-hosted-environments-reference) 参照。デプロイインフラ寄りのためここでは**ハーネス設計に直接関わるガードのみ**を段階的開示で記載する:

- `--confine-repo-settings <warn|enforce|off>`（既定 `warn`）: リポジトリにコミットされた `settings.json` がセッション自身のワークスペース外への読み書き付与・環境変数設定・オペレータの sandbox/hooks ポスチャ上書き（例 `sandbox.enabled: false`、`disableAllHooks`）を試みた場合にフラグ立て。`enforce` で拒否
- `--trust-workspace [bool]`（既定 on）: リポジトリコミット済みの `permissions.allow` / `additionalDirectories` を信頼するか。`false` でリポジトリ由来の権限付与を破棄しホスト側 `settings.json` の allow ルールを使用（`sandbox.*` は常に適用され `--confine-repo-settings` の走査対象）
- `--defer-shutdown-max-min <minutes>`（v2.1.238）: SIGTERM 受信後もアタッチ中のセッションを指定分数まで処理し続け、残ったものを park してから終了する（ローリング更新時のセッション断を緩和）
- `--proxy-authorization-command` / `--proxy-authorization-file`（v2.1.238）: 接続ごとに新規発行の `Proxy-Authorization` ヘッダを要求する egress プロキシに対応
- 追加サブコマンド `self-hosted-runner orchestrator`（オンデマンド runner の自動起動）、環境変数は `SELF_HOSTED_RUNNER_*` / `CLAUDE_RUNNER_*` 系

#### クラウド環境の Network secrets（旧称 API credentials。2026-11-12 巡回で改名・全プラン展開を確認）

Anthropic ホスト型のクラウド環境（Claude Code on the web）に **Network secrets** を保存し、Claude が鍵の値を見ないまま外部 API を呼べるようにする仕組み（2026-08-31 に「API credentials」として追加、その後改名）。Anthropic の agent proxy が、セッションの VM を出た後のリクエストに対して、環境に登録されたホスト向けだけヘッダを付与する。鍵はセッションの環境変数にもファイルにも現れない。

- **対象プラン**: **Pro / Max / Ultra / Team / Enterprise の全プラン**で利用可（従来の「Pro / Max のみ、Team / Enterprise は未提供」から変更）
- **前提条件**: **既存の** Anthropic ホスト型クラウド環境（セルフホスト環境は非対応）／API がインターネットから到達可能／組織が顧客管理暗号鍵（CMEK）を使っていないこと
- **ロールと登録方法**: **自分の環境ならどのロールでも追加・削除できる**。[claude.ai/code](https://claude.ai/code) の環境編集ダイアログ「Edit cloud environment」の **Network secrets** 行から1件ずつ追加する。編集は不可（変更するには削除して再追加）。**Secret type** は Bearer 以外も [Claude Tag connections と同じ type リスト](https://code.claude.com/docs/en/cloud-environments)から選択でき、ヘッダ名も変更可。対象ホストを列挙し、先頭 `*.` で全サブドメインにマッチ。保存後は値を再表示できない。**組織 admin ロールを持たない場合は簡易フォーム**になる（1 シークレット = 1 ホスト、`*.` ワイルドカード不可、Secret type は Token / Username and password のみ、ヘッダ名変更は可）
- **動作確認**: 効かないシークレットには一覧に「**Not sent**」マーカーと理由が表示される。ただしホストが部分重複する 2 つのシークレットはマーカーが付かないまま片方のみ送信される点に注意
- **ネットワーク許可との関係**: シークレットに列挙したホストは、環境の network access level が本来許可しない場合でもセッションから到達できる（agent proxy がスキップするホストを除く）。GitHub（専用プロキシ）・MCP コネクタ（Anthropic サーバー経由）も従来どおりセッションの allowlist を通らない
- **シークレットが付かないリクエスト**: ①GitHub（GitHub プロキシが認証）／②`api.anthropic.com` と公開パッケージレジストリ（`registry.npmjs.org`, `jsr.io`, `npm.jsr.io`, `pypi.org`, `files.pythonhosted.org`, `index.crates.io`, `proxy.golang.org`）／③**セットアップスクリプトからのリクエスト**（Claude Code は setup script の実行後に agent proxy へ接続するため）／④**Claude Code のテレメトリエクスポート**（agent proxy を経由しないため。2026-11-12 巡回で追加確認）
- **共有環境**: **Owner が admin settings の Cloud environments ページから管理**する（組織 admin ロールがないメンバーの環境ダイアログには Network secrets セクション自体が出ない）。環境変数とセットアップスクリプトは利用者全員が読めるため秘密情報は Network secrets に置く
- **アーカイブ時**: 環境をアーカイブしても実行中セッションにはシークレットが付いたままになるため、不要なものは事前に削除する

> ハーネス設計上の注意: 全プランに展開されたため「Team / Enterprise は環境変数のみ」という従来の注意は失効。ただし**鍵をコマンドラインやスクリプトで参照する用途には使えない**（Claude に値は渡らず、proxy が付与するだけ）。`curl` 等で当該ホストを叩く形のハーネスに限って有効。

#### クラウド環境のネットワーク許可リストと Artifacts（2026-09-09 時点で記述変更）

- **`*.frame.claudeusercontent.com` は原則不要になった**。組織が [Artifacts](https://code.claude.com/docs/en/artifacts) を使っていても、クラウド環境のセッションは Anthropic への接続経由で artifact の内容を読むため、許可リストに当該ホストが無くても読める（従来は「入れないと読めない」と明記されていた）
- 引き続き許可リストに入れるべきケースは 2 つ: **(a) その環境のセッションが他組織の公開 artifact を開く**（この場合はホストから直接取得する）、**(b) ローカル CLI / セルフホスト runner の許可リストを設定している**
- セットアップスクリプトと `SessionStart` フックの実行順（セットアップスクリプト → Claude Code 起動 → SessionStart）は従来どおりだが、設定場所・実行タイミング・実行環境を比較する表形式の記述に変わった

#### クラウド環境のリソース上限・時間上限（2026-11-12 巡回で反映）

- **リソース**: Anthropic ホスト環境は概算 **4 vCPU / 16GB RAM / 30GB ディスク**
- **Bash**: 前景 2 分・最大 10 分。タイムアウト時は `sleep` 始まりのコマンドを除きバックグラウンドへ移行して最大 30 分継続（`BASH_DEFAULT_TIMEOUT_MS` を 1,800,000 ms 超に設定すると背景上限も延長される）
- **SessionStart の command フック**: 600 秒でキャンセル（`async: true` のフックには非適用）
- **setup script**: 実行が約 5 分を超えるとキャッシュされない
- **アイドル**: 数分で VM が一時停止し、しばらく後に回収される

#### settings ガイドページの改訂（2026-11-03 巡回で反映）

- **`/config key=value` ショートハンド**: メニューを開かず 1 オプションだけ設定できる（例: `/config verbose=true`）。なお `/config` が書き込む先はオプションにより異なる: 大半は `~/.claude/settings.json`、**Show tips** 等一部は `.claude/settings.local.json`、グローバル設定オプションは `~/.claude.json`
- **壊れた設定ファイルの扱い（3 分類）**: ①**Settings Error** = user / project / local ファイルの JSON 不正・スキーマ拒否値。対話セッション開始時に「Claude の助けで修復 / 終了 / 壊れた設定なしで続行」のダイアログを表示。②**Settings Warning** = 個別エントリのみ不正（権限ルールの書式ミス・未知のフックイベント名等）。当該値だけスキップし残りは有効。③**Configuration error** = `~/.claude.json` がパース不能。壊れたファイルを `~/.claude/backups/.claude.json.corrupted.<timestamp>` へ複製し、手動修復かデフォルトへのリセットかを尋ねる（`-p` 実行はエラー表示して終了）。**復旧には `~/.claude/backups/` に保存される直近 5 件の `.claude.json.backup.<timestamp>`**（書き込み前に自動保存）を書き戻す。`-p` 実行はダイアログを出さず壊れたファイル・値をスキップして続行するため、設定が無視されたら `claude doctor` で確認する
- **クラウドセッションで読まれる設定ファイルの整理**: ①[プロジェクト](https://code.claude.com/docs/en/claude-projects)内のクラウドスレッドでは、リポジトリ数に関わらず **`.claude/settings.json` の権限ルール・hooks・`env` は一切適用されない**。②プロジェクト外の単一リポジトリセッションでは clone 内の `.claude/settings.json` を読む（コミットすれば適用される）。③Anthropic ホスト環境の**複数リポジトリセッション**は clone 群の上位で起動し、各リポジトリの `.claude/settings.json` から **`enabledPlugins` と `extraKnownMarketplaces` の 2 キーのみ**読む（しかも宣言されたマーケットプレース / プラグインはクラウドセッションではロードされない）。④user / local 設定は読まれない。⑤デバイス上の `managed-settings.json` / MDM は届かず、server-managed settings（と self-hosted 環境のランナーイメージ内 managed ファイル）のみ届く。⑥claude.ai/code のブラウザでは `/config` は claude.ai の設定ページを開くだけで、設定変更は環境の環境変数（または②の形のコミット）で行う

> **ローカルセッションをプロジェクトに移すとハーネス設定の適用範囲が変わる（2026-12-21 巡回で収載）**
>
> `claude-projects` ページに **「Move a local session from the desktop app」** 節が新設され、**デスクトップアプリのローカルセッションをプロジェクトのスレッドとして移動できる**ようになった（従来は「自分のマシンで始めたセッションはプロジェクトに追加できない」と明記されていた。その一文は削除された）。
>
> ハーネス観点の要点は、**移動後はローカルセッションではなくプロジェクトのスレッドになるため、上記①が適用され `.claude/settings.json` の権限ルール・hooks・`env` が一切効かなくなる**こと。移動時に運ばれるのは会話（メッセージ・返答・タイトル・フォルダパス・リモートホスト名・ツール名）と添付ファイルのみで、**ツール出力とフォルダ内のコード / テキストファイルは運ばれない**。コードを持ち込むにはブランチを push してリポジトリを追加してから移動し、移動後にブランチ名を伝える。元のセッションはアーカイブされる（スレッドやプロジェクトを消しても元は消えない）。worktree を持つセッションは先に未コミット変更の退避手順を踏む必要がある。
- **Cowork セッションの managed settings**: Claude Desktop 上でマシン内実行される Cowork セッションは claude.ai admin コンソールから server-managed settings を**取得せず**、デバイスに配布されたポリシー（MDM / managed ファイル）を読む（組織の Claude Desktop 構成が `requireCoworkFullVmSandbox` を設定している場合を除く）
- **managed `model` はロックではない**: managed 設定の `model` は「開始時の既定」であり、ユーザーの `--model` 等で変更できる。モデルを強制的に制限するのは `availableModels` / `deniedModels`

### 2.4 `~/.claude.json` のグローバル設定

`settings.json` ではなく `~/.claude.json` に格納される設定:

| キー | 説明 |
|:--|:--|
| `autoConnectIde` | IDE自動接続 |
| `autoInstallIdeExtension` | IDE拡張自動インストール |
| `editorMode` | キーバインドモード (`normal` / `vim`) |
| `showTurnDuration` | ターン所要時間表示 |
| `terminalProgressBarEnabled` | ターミナルプログレスバー |

---

## 3. settings.local.json

`.claude/settings.local.json` はプロジェクト固有の個人設定ファイル。

- 作成時に Claude Code が自動で git ignore 設定を行う
- Project設定やUser設定を上書きできる
- チームに共有されない個人的なオーバーライドや実験的設定に使用

**配置場所（ドキュメント改訂）**:

- git リポジトリのサブディレクトリで起動した場合、Claude Code は**リポジトリルート**の `.claude/settings.local.json` を読み書きし、承認をリポジトリ全体に適用する
- **worktree では main チェックアウトのルートのファイル**を使う
- 次の場合はルートではなく `.claude/settings.json` と同じ場所に置かれる: git リポジトリ外、リポジトリルートがホームディレクトリ、Windows、リポジトリルート／その `.git`／`.claude` が自ユーザー所有でない
- **ファイル内のパスはリポジトリルートを基準にしない**。`/` 始まりの権限ルールや相対サンドボックスパスは[セッションのプライマリワーキングディレクトリ](https://code.claude.com/docs/en/permissions#read-and-edit)基準で解決される

**共有 `.claude/settings.json` の読み込み元**: セッションのプライマリワーキングディレクトリ。リポジトリルートにコミットしたファイルを使うにはそこで起動する。**`/cd` でセッションを移動すると（v2.1.246 以降）、移動先ディレクトリの project / local 双方を読むようになる**（local ファイルの配置は上記規則に従う）。

---

## 4. .claude/rules/

プロジェクトの指示を複数ファイルに分割して管理するディレクトリ。

### 4.1 基本構造

```
.claude/
├── CLAUDE.md
└── rules/
    ├── code-style.md
    ├── testing.md
    └── security.md
```

- `.md` ファイルは再帰的に検出される（サブディレクトリ対応）
- `paths` フロントマターなしのルールは起動時に `.claude/CLAUDE.md` と同じ優先度で読み込まれる

### 4.2 パススコープルール

YAML フロントマターの `paths` フィールドで特定ファイルにスコープを限定できる:

```markdown
---
paths:
  - "src/api/**/*.ts"
---

# API開発ルール
- 全APIエンドポイントに入力バリデーション必須
```

パターンは**ベースディレクトリ（ルールファイルの置かれた `.claude/rules/` の親）基準**で解釈され、先頭に `/` を付けない限り**どの階層でもマッチする**（2026-11-04 ドキュメント改訂でセマンティクスが明確化。従来の「`*.md` はプロジェクトルートのみ」という記述は誤りで、実際はどこでもマッチ）:

| パターン例 | マッチ対象 |
|:--|:--|
| `**/*.ts` | ベースディレクトリ配下の全 `.ts` ファイル |
| `src/**/*` | ベースディレクトリの `src/` 配下の全ファイル |
| `*.md` | ベースディレクトリ配下の**どこでも** `.md` ファイル |
| `/*.md` | ベースディレクトリ**直下のみ**の `.md` ファイル（サブフォルダは対象外） |
| `src/components/*.tsx` | `src/components/` **直下のみ**の `.tsx` ファイル（サブフォルダは対象外） |

ブレース展開もサポート: `"src/**/*.{ts,tsx}"`

> **シェルコマンドによるファイル変更では発火しない（2026-12-21 巡回で収載。ハーネス設計上きわめて重要）**
>
> 公式 `memory` ページに **「Claude が `sed -i` のようなシェルコマンドで対象ファイルを変更した場合、パススコープルールはロードされない」** という一文が追加された。あわせて `claude-directory` / `glossary` / `large-codebases` / `context-window` の4ページで、従来の **「Claude がマッチするファイルを読み書き・編集したとき」** という表現が **「オンデマンドで（Read / Write / Edit ツールを使ったときなど）」** に統一された。**トリガは「ファイルが変わったこと」ではなく「Read / Write / Edit ツールが呼ばれたこと」である。**
>
> **影響**: `sed` / `awk` / `cat > file` / パッチ適用スクリプト等でコードを書き換えるエージェント（Bash を優先する運用、bypass permissions 前提のハーネス、整形・一括置換を伴う作業）では、**そのファイルに対する規約ルールが一度もロードされないままコードが書き換わる**。規約の遵守を `paths:` ルールに預けているハーネスは、**Bash 経由の変更に対して無防備**になる。
>
> **対策**: 遵守させたい規約は (1) `paths:` を外して起動時ロードのルールに置く、(2) プロジェクトルートの `CLAUDE.md` に書く、(3) `PreToolUse`/`PostToolUse` フックで Bash 側の変更を検査する、のいずれかを採る。公式も「それらの変更にもルールの指示を効かせたいなら、セッション開始時にロードされるルールに書け」と明記している。
>
> **コンパクションでも消える**: パススコープルールとネストした `CLAUDE.md` は**会話履歴にオンデマンドで載る**ため、**コンパクション時に他の履歴と一緒に要約されて失われうる**（`context-window` ページ）。コンパクションをまたいで効かせたい規約は、上記 (1)(2) と同じく**プロジェクトルートの `.claude/rules/`（`paths:` なし）かプロジェクトルートの `CLAUDE.md`** に置く。長いセッションでは「ロードされたから以後も効く」とは言えない。

**frontmatter の解釈（2026-11-12 巡回で反映）**: rule の frontmatter で Claude Code が読むのは `paths` のみで、他のフィールドはエラーなく無視される。`---` 間の YAML がパースできない場合は frontmatter 全体を無視し、`paths` なしの rule としてロードされる（パースエラーは `claude --debug` で確認）。

### 4.3 ユーザーレベルルール

`~/.claude/rules/` に配置した個人ルールは全プロジェクトに適用される。プロジェクトルールより低い優先度。

> **`CLAUDE_CONFIG_DIR` 設定時は `$CLAUDE_CONFIG_DIR/rules/` に置く（2026-12-17 巡回で公式 memory ページへの追随を確認）**
>
> v2.1.347 の破壊的変更（§1.1）に公式ドキュメントが追随し、**`CLAUDE_CONFIG_DIR` を設定した場合、個人ルールは `~/.claude/rules/` ではなく `$CLAUDE_CONFIG_DIR/rules/` に置く**と明記された。
> 既存のルールを使い続けたい場合は、**そのフォルダを `~/.claude/rules` へのシンボリックリンクにする**（公式が示す回避策）。
> ユーザー指示 `CLAUDE.md` 側も同様で、`$CLAUDE_CONFIG_DIR/CLAUDE.md` に `@~/.claude/CLAUDE.md` を書いてロードを維持する。

### 4.4 シンボリックリンク

`.claude/rules/` はシンボリックリンクをサポートする:

```bash
ln -s ~/shared-claude-rules .claude/rules/shared
ln -s ~/company-standards/security.md .claude/rules/security.md
```

**作業ディレクトリ外への symlink（2026-11-12 巡回で反映）**: `.claude/rules/` の symlink が作業ディレクトリ外を指す場合は外部インポート扱いとなり、承認ダイアログが必須になる。承認後も `paths` frontmatter なしの rule のみロードされる（承認とパススコープの両方を使いたい場合は `~/.claude/rules/` に置いて回避する）。また UNC パス（`\\server\share`）および `/net`・`/Network` 配下を指す symlink は追跡されずロードされない（`\\wsl$` は対象外）。

---

## 5. メモリシステム

### 5.1 CLAUDE.md（手動メモリ）

ユーザーが手動で記述・管理する指示ファイル。詳細は上記セクション1を参照。

### 5.2 オートメモリ

Claude が自動的にセッション間の学習を蓄積する仕組み。v2.1.59以降で利用可能。

#### 保存場所

```
~/.claude/projects/<project>/memory/
├── MEMORY.md          # エントリポイント（毎セッション先頭200行または25KBを読み込み）
├── debugging.md       # トピック別ノート
├── api-conventions.md
└── ...
```

`<project>` パスは git リポジトリから導出。同一リポジトリの全ワークツリー/サブディレクトリで共有。

> **（重要・v2.1.348）`MEMORY.md` は「厳守すべき指示」として提示されなくなった（2026-12-17 巡回で反映）**
>
> v2.1.348 で、オートメモリの `MEMORY.md` が **Claude に対して「exactly に従うべき instructions」としては提示されなくなった**。
> 公式の案内は「**厳格なルールは `CLAUDE.md` に書け**」。
>
> ハーネス設計への含意: **運用ルール・禁止事項・必須手順をオートメモリに書かせて効かせる設計は成立しない**。
> オートメモリは「背景として思い出す事実」の置き場として扱い、行動規則は `CLAUDE.md` / `.claude/rules/` に置くこと。
> （あわせて v2.1.341〜346 で開始した会話では、ユーザーが明示的に覚えさせたパスワード・コードを Claude がオートメモリから削除してしまう不具合があり、v2.1.348 で修正された。）

#### 仕組み

- `MEMORY.md` の先頭 **200 行または 25KB の早い方**まで毎セッション開始時に読み込まれる（2026-11-12 巡回で 25KB 上限を反映）
- 上限超のコンテンツは読み込まれない（Claude が自動的に詳細をトピックファイルへ分離）
- **書き込み後の上限チェック（2026-11-12 巡回で反映）**: Claude が `MEMORY.md` に書き込むたびに 200 行 / 25KB の読み込み上限に対して測定され、上限に近いと短縮（1 エントリ 1 行・詳細はトピックファイルへ・古いエントリの統合/削除）を促す。上限超過時は書き込み自体は成功するが、インデックスの書き直しを求めるエラーが返る（超過分は次回ロードで落ちるため）
- **frontmatter（2026-11-12 巡回で反映）**: オートメモリファイルには `type`（`user` / `feedback` / `project` / `reference` の 4 種）が frontmatter に記録され、YAML frontmatter で始まるメモリファイルへの書き込み時には `modified` フィールド（ISO 8601）が自動記録される
- トピックファイル（`debugging.md` 等）は起動時に読み込まれず、必要時にオンデマンドで読む
- セッション中に Claude がメモリファイルを読み書きする

#### 有効化/無効化

- `/memory` コマンドでトグル
- 設定: `"autoMemoryEnabled": false`
- 環境変数: `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`

**既定値と再有効化の制約（2026-10 ドキュメント改訂で明文化）**:

- ローカルセッションでは既定でオン。**セルフホスト環境のセッションは（Claude Tag セッションを除き）既定でオフ**
- `/memory` のトグルはオフにはできるが、以下のセッションでは**オンに戻せない**（トグル表示は `off · can't be turned on here; use a session started outside Claude Code`）:
  - バックグラウンドセッション（agent view）
  - 別の Claude Code セッションが起動したセッション（Claude が Bash ツールで `claude` を実行した場合など）
- オンに戻すにはターミナルで直接 `claude` を起動し、そのセッションの `/memory` トグルを使う

#### カスタムディレクトリ

```json
{
  "autoMemoryDirectory": "~/my-custom-memory-dir"
}
```

`autoMemoryDirectory` は policy / local / user 設定から受け付ける。Project 設定（`.claude/settings.json`）からは受け付けない（セキュリティ上の理由）。2026-09-18 のドキュメント改訂で挙動が詳細化: 値がプロジェクトの `.claude/settings.json`、または「リポジトリ供給扱い」となる未信頼の `.claude/settings.local.json` 由来の場合、そのディレクトリからオートメモリを**一切ロードせず、保存もしない**。

### 5.3 `/memory` コマンド

- 現在のセッションで読み込まれている CLAUDE.md とルールファイルを一覧表示
- オートメモリの有効/無効トグル
- オートメモリフォルダへのリンク
- ファイル選択でエディタを開く

### 5.4 サブエージェントメモリ

サブエージェントも `memory` フロントマターフィールドで独自のオートメモリを保持できる。スコープ: `user` / `project` / `local`。

---

> **【最重要・2026-12-23 巡回】v2.1.354（2026-12-21）で Opus 5.6 / Sonnet 5.6 が追加され、ほとんどのプラン・プロバイダで既定モデルになった**:
>
> - **Claude Opus 5.6（`claude-opus-5-6`）** — 1M コンテキスト、**$4/$20 per Mtok**（Opus 5.5 と同額）。**Claude Sonnet 5.6（`claude-sonnet-5-6`）** — 1M コンテキスト、**$2/$10 per Mtok**
> - **アカウント種別ごとの既定**: Pro / Max / Ultra / Team / Anthropic API / Claude Platform on AWS / Claude Models on Google Cloud / Vertex は **Opus 5.6**、Bedrock も Opus 5.6（Mantle と旧バージョンを維持するリージョンを除く）、Microsoft Foundry と `claude setup-token` 運用（CI ランナー等）は **Sonnet 5.6**。**Enterprise だけは Opus 5.5 のまま**で、Opus 5.6 / Sonnet 5.6 は**管理者が許可するまでオフ**（許可後は `opus` / `sonnet` と保存済み 5.5 選択がそれらを指すが、既定は当面 Opus 5.5 のまま）
> - **（ハーネス設計に直接効く①）保存済みの effort とオートコンパクトウィンドウが引き継がれない**: Opus 5.6 / Sonnet 5.6 の effort は **`medium` から始まり、Opus 5.5 / Sonnet 5.5 向けに保存したレベルは持ち越されない**。`/effort` / `/autocompact` で設定し直す必要がある。**モデル別 `modelSettings` に effort を固定しているハーネスは、新モデルに切り替わった時点でその指定が外れる**
> - **（ハーネス設計に直接効く②）既定 Opus がデータ保持を要求するモデルに変わった**: 組織がゼロデータ保持（ZDR）で Opus 5.6 の利用を確認されていない限り、**既定 Opus はデータ保持が必要なモデルになる**。Opus 5.5 に留めるには **`ANTHROPIC_DEFAULT_OPUS_MODEL`** を設定する
> - **（ハーネス設計に直接効く③・破壊的）`CLAUDE_CODE_EXTRA_BODY` で thinking を `disabled` / `between_tools` にしていると Sonnet 5.6 はエラーになる**: その設定を外すか、`between_tools` を受け付ける Sonnet 5.5 にピン止めする
> - **Claude apps gateway は 5.5 に据え置き**: `auto_include_builtin_models` は Opus 5.6 / Sonnet 5.6 を含めず、管理者が `models` に列挙するまで拒否される
> - **サードパーティでの注意**: Bedrock は EU / 日本 / 豪州で 5.6 プロファイルが無い間は旧 Opus / Sonnet のまま（`ANTHROPIC_BEDROCK_REGION_PREFIX=global` で全モデルを global プロファイルへ）。Bedrock の多くのリージョンと Claude Platform on AWS では `sonnet` / `opusplan` が Sonnet 5.6 になり **to-do リストがオフになる**（`CLAUDE_CODE_ENABLE_TODO_TOOLS=1` で維持）。Bedrock で Sonnet 5.6 に移ったターミナル / VS Code セッションは**モード未指定なら auto モードで開始する**（止めるには `disableAutoMode: "disable"`）。クォータが無いとリクエストが失敗・ハングするため `ANTHROPIC_DEFAULT_OPUS_MODEL` / `ANTHROPIC_DEFAULT_SONNET_MODEL` の明示が必要
> - **安全クラシファイアのフォールバック表が刷新された**（2026-12-23 巡回で収載）。カテゴリは cybersecurity / biology に加えて **`cryptanalysis`**（広く使われている暗号の解読を狙う研究。拒否メッセージに `` Details: `[cryptanalysis]` `` が出る。**Cyber Verification Program でもこのフラグは解除されない**。v2.1.345+）と **`frontier_llm`（LLM 研究）** の4種。Opus 5.6 は cybersecurity → Opus 4.8 / biology → Opus 5 / cryptanalysis → Opus 5.5 / frontier_llm → Opus 5.5。Sonnet 5.6 は cybersecurity → Sonnet 5 / biology → Sonnet 5.5 / cryptanalysis → Sonnet 5.5 / frontier_llm → Sonnet 5。**Sonnet 5.5 の biology は従来どおりフォールバックなし（拒否終了）**
> - **effort 対応レベルの表記が一般化**: 「Opus 4.7 以降・Sonnet 5 以降・Haiku 5.5」が `low`〜`max` に対応。既定 `medium` は「Fable 5.2 / **Opus 5.5 以降** / **Sonnet 5.5 以降** / Haiku 5.5」。**thinking 無効化不可も「Opus 5.5 以降 / Sonnet 5.5 以降」に一般化**された
> - **（新機能）effort をキーボードショートカットで1段ずつ変更できる**（2026-12-23 巡回で収載）: プロンプト入力で **`Shift+Up` / `Shift+Down`**、または **`Ctrl+X` → `=` / `-`**（`Ctrl+X` の後は Ctrl を離す。Apple Terminal は `Ctrl+=` を送れないため）。**変更は当該セッション限り**。確認ダイアログで承諾すると**プロンプトキャッシュミスにより次の応答が遅く高くなる**。要件は接続方法で異なる — サブスク / API キーは v2.1.311+（`Ctrl+X` 系は v2.1.323+）かつ機能フラグ取得が有効なセッション、**クラウドプロバイダは v2.1.354+ かつ Fable 5.1 以降または Opus / Sonnet / Haiku の 5.5 以降**で `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` 設定時は不可、**Claude apps gateway では利用不可**。Apple Terminal / Git Bash / Konsole は `Shift+Up` / `Shift+Down` を渡さないことがあるので `Ctrl+X` 系を使う。無効化するには `chat:increaseEffort` / `chat:decreaseEffort` のキーを全てアンバインドする

> **プラン別の既定モデル（2026-09-22 / v2.1.280 時点）**: **全プラン（Pro / Max / Team / Enterprise）と Anthropic API / Claude Platform on AWS / Bedrock / Vertex で Opus 5.5**（`claude-opus-5-5`。1M コンテキスト、$4/$20 per Mtok、キャッシュ読み $0.20/Mtok。thinking 常時オンで無効化不可）。Microsoft Foundry のみ Sonnet 4.5。v2.1.280 より前は Pro / Team Standard が Sonnet 5、Max / Team Premium / Enterprise / API が Opus 5 だった。`opus` エイリアスの解決先も v2.1.280 で Opus 5 → Opus 5.5 に変更（ピン留めするには完全 ID `claude-opus-5-5` か `ANTHROPIC_DEFAULT_OPUS_MODEL`）。**v2.1.284（2026-09-28）で Sonnet 5.5（`claude-sonnet-5-5`）対応**: Anthropic API での `sonnet` エイリアスの解決先が Sonnet 5 → Sonnet 5.5 に変更（Claude Platform on AWS は Sonnet 4.6、Bedrock / Vertex / Foundry は Sonnet 4.5 のまま）。Sonnet 5.5 はネイティブ 1M コンテキスト（`sonnet[1m]` は効果なし）・thinking 常時オン（無効化不可・adaptive reasoning）・effort 既定 `medium`・安全クラシファイア付き（cybersecurity フラグは Sonnet 5 にフォールバック、biology フラグは拒否終了）。**Haiku 5.5（`claude-haiku-5-5`、v2.1.293+）**: `haiku` エイリアスの解決先が Anthropic API で Haiku 5.5 に。ネイティブ 1M コンテキスト（`[1m]` サフィックスなし）・effort `low`〜`max` 対応で既定 `medium`・thinking 無効化不可（`alwaysThinkingEnabled: false` / `MAX_THINKING_TOKENS=0` は無効）・100K トークン超プロンプトは高額レート・既定で約 967K で自動コンパクション。**プロバイダ別エイリアス解決（2026-11-12 巡回で反映）**: Microsoft Foundry では `opus` → Opus 4.6 / `sonnet` → Sonnet 4.5 / `haiku` → Haiku 4.5、Claude Platform on AWS では `sonnet` → Sonnet 4.6 に解決される。

## 6. 環境変数

主要な環境変数（`settings.json` の `env` キーまたはシェルで設定）。オン / オフ系の変数は `1` / `true` / `yes` / `on` と `0` / `false` / `no` / `off` を大文字小文字問わず受理する（`yes` / `on` / `no` / `off` は 2026-10-02 巡回で明文化を確認）:

| 変数名 | 用途 |
|:--|:--|
| `ANTHROPIC_API_KEY` | APIキー |
| `ANTHROPIC_MODEL` | モデル指定 |
| `ANTHROPIC_DEFAULT_MODEL` | 新規セッションが開始するモデルの既定値（v2.1.236）。`--model` / `ANTHROPIC_MODEL` / 設定ファイルの `model`（`/model` の保存選択を含む） / 組織既定モデルのいずれも無い場合のみ適用。`/model` の保存選択は次回以降も本変数より優先（`ANTHROPIC_MODEL` は毎回変数側に戻る点が異なる）。`default` / `inherit` / `opusplan` / `haiku` 指定時、`enforceAvailableModels` 有効時、`availableModels`・組織制限で除外される場合、アカウント未提供の場合は無視される。`/model` ピッカーの Default 行に「Set by ANTHROPIC_DEFAULT_MODEL」と表示 |
| `CLAUDE_CODE_USE_BEDROCK` | Amazon Bedrock使用 |
| `CLAUDE_CODE_USE_VERTEX` | Google Vertex AI使用 |
| `CLAUDE_CODE_DISABLE_AUTO_MEMORY` | オートメモリ無効化 |
| `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD` | `--add-dir` からCLAUDE.md読み込み |
| `CLAUDE_CODE_NEW_INIT` | `/init` の新しいインタラクティブフロー有効化 |
| `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS` | `1` でバックグラウンドタスク無効化（Bash / PowerShell / サブエージェントの `run_in_background`、Ctrl+B、フォークスキルのバックグラウンド実行、サブエージェント・長時間 MCP 呼び出し・タイムアウトしたシェルの自動バックグラウンド移行）。MCP tasks と Monitor ツールはバックグラウンドのまま。**v2.1.352 以降、サブエージェントからメッセージが届くと1分以上動いているコマンドがバックグラウンドへ移され（Bedrock / Vertex / Foundry またはテレメトリオフ時。`claude -p` とセルフホストランナーは対象外）、その場合 `PostToolUse` フックは「出力なしの成功」を受け取る**。本変数の `1` で回避できるがバックグラウンドタスク全体が無効になる。**バックグラウンドセッション（agent view）も止めるには `CLAUDE_CODE_DISABLE_AGENT_VIEW=1` を併用**（2026-10-30 env-vars 改訂で明文化） |
| `CLAUDE_CODE_DISABLE_BG_STABLE_PATH` | `1` で macOS ネイティブインストーラ環境のバックグラウンドセッションのホストプロセスを `~/.local/share/claude/ClaudeCode.app` でなくインストール済みバイナリから直接起動（v2.1.295+。2026-11-06 env-vars 収載）。設定すると macOS がフォルダアクセス等の権限を更新ごとに再要求する可能性あり。**シェルでなく user settings / managed settings / MDM ポリシーの `env` ブロックに設定する**。`ClaudeCode.app` の削除は手動 |
| `CLAUDE_CODE_EFFORT_LEVEL` | effort レベルを指定（`low` / `medium` / `high` / `xhigh` / `max`。対応レベルはモデル依存）。`--effort` / `/effort` / `modelSettings` / `effortLevel` より優先、`maxEffortLevel` キャップは適用される。**`auto` または `unset` を指定すると「effort レベルを送信しない」**（API 側のモデル既定が適用。2026-10-30 model-config 改訂で "Send no effort level" として明文化）。送信していない間はヘッダー/フッターに effort 非表示、`/effort status` が `Effort level: auto` と表示（`auto (currently <level>)` なら依然送信中 — `max` 未満の `maxEffortLevel` があると Claude Code 既定レベルをキャップに丸めて送る。v2.1.304 より前は未送信でも `auto (currently high)` と表示されるバグあり） |
| `CLAUDE_CODE_DISABLE_MODEL_ACCESS_FALLBACK` | `1` で Bedrock / Vertex（Agent Platform）でモデルがセッション中に無効化された際の自動フォールバックを停止（2026-10-02 巡回で env-vars 収載を確認） |
| `CLAUDE_CODE_SKIP_MODEL_ACCESS_MEMORY` | Bedrock / Vertex の起動時モデルチェック結果のマシン単位記憶をスキップ（2026-10-02 巡回で env-vars 収載を確認） |
| `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS` | git指示無効化 |
| `CLAUDE_CODE_DISABLE_PROXY_SCHEME_REPAIR` | `1` で、`HTTPS_PROXY` / `https_proxy` がスキームなしの `host:port` 形式のとき、端末なし起動でも自動補修せず起動時に停止させる（v2.1.327+。project / local settings の `env` では無視。2026-11-20 env-vars 収載を確認） |
| `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` | 自動コンパクション閾値（%） |
| `DISABLE_AUTO_COMPACT` | `1` で自動コンパクションとアイドルコンパクションを無効化（`/compact` は維持）。設定キー `autoCompactEnabled` より優先 |
| `DISABLE_COMPACT` | `1` で手動 `/compact` を含む全コンパクションを無効化。**v2.1.311 以降、settings / mod の `$.env.set` 経由ではオフにする方向のみ有効**（再有効化には使えない） |
| `CLAUDE_CODE_MAX_CONTEXT_TOKENS` | コンテキストウィンドウ上限の上書き。**Claude Code が認識するモデルに解決される ID では `DISABLE_COMPACT` の併設時のみ有効**。`[1m]` を含む未認識のプロバイダ / カスタム ID では `CLAUDE_CODE_DISABLE_1M_CONTEXT=1` の併設も必要。`[1m]` なしの未認識 ID には単独で適用され、宣言したウィンドウで事前コンパクションも継続する — **`claude-` で始まる未認識 ID（ゲートウェイの `claude-sonnet-latest` 等）への単独適用は v2.1.324 以降**（それ以前は素の `claude-` 名には併設が必要だった） |
| `CLAUDE_CODE_DISABLE_UNKNOWN_MODEL_WINDOW_ENFORCEMENT` | `1` で未認識モデルのウィンドウ強制を無効化し、API が too-long エラーを返すまでコンパクションを遅延 |

> **（2026-12-22 巡回で収載）サードパーティ配備でピン止めしたモデル ID のコンテキストウィンドウ既定値が3分類に整理された**: 公式 `model_config` ページが「`[1m]` が要るか要らないか」の箇条書きから、**マッチ結果ごとの既定ウィンドウ**という形に書き直された。
>
> | ピン止め ID の種類 | 既定ウィンドウ |
> |:--|:--|
> | ネイティブ 1M のモデルにマッチする ID（Opus 4.8 / Sonnet 5 等。`us.anthropic.claude-opus-4-8` のように Anthropic API ID を含む、または `modelOverrides` でマップされている） | **1M** |
> | それ以外のモデルにマッチする ID | **200K**（Opus 4.6 / Sonnet 4.6 は `[1m]` を付ければ 1M） |
> | **Claude Code がどのモデルにもマッチできない ID** | **1M**（実体が 1M 未満なら `CLAUDE_CODE_MAX_CONTEXT_TOKENS` で実ウィンドウを明示すること。**v2.1.323 より前は既定 200K だった**ので、それ以前のバージョンでは逆に `[1m]` を付ける） |
>
> `[1m]` サフィックスは**変数ごとに読まれる**という旧記述は「**Bedrock / Vertex / Foundry で 1M にするには Opus 4.6 / Sonnet 4.6 を名指しする各変数すべてにサフィックスを付ける**」という手順の形に書き換えられた（挙動は同じ）。
>
> **ハーネス観点**: ゲートウェイ独自 ID（`claude-sonnet-latest` 等）をピン止めしている配備は、**何も書かなければ 1M 扱いになる**。実体が 200K のモデルなら、コンパクションが走らないまま API の too-long エラーに突き当たる。**未認識 ID を使うなら `CLAUDE_CODE_MAX_CONTEXT_TOKENS` の明示をテンプレートの必須項目にすべき**。

> **（2026-12-22 巡回で収載）`modelPicker.replaceBuiltInOptions` の主用途が「ピン止めした旧バージョンを隠す」ものとして明文化された**: Bedrock / Vertex では、`ANTHROPIC_DEFAULT_*_MODEL` でピン止めしても **`/model` ピッカーがそれより古いバージョンを並べうる**（例: Bedrock で `us.anthropic.claude-opus-4-8` をピン止めすると、v2.1.345 以降のユーザーは **Opus 4.7 / Opus 4.6 (1M context) も選べる**。**プロバイダ側で有効化していないバージョンが含まれることもある**）。既定ではピン止めより**新しい**バージョンの行は隠れる（そのバージョンを使用中／そのバージョンで開始したセッションを除く）が、**古い方は隠れない**。
>
> 古い方も隠すには managed 設定に `modelPicker` を置き、`replaceBuiltInOptions: true` と `options` を書く。`options` にはピン止めモデルは**エイリアス**（`opus` 等）で、それ以外はプロバイダのモデル ID で列挙する。**自動モデルフォールバックを残したいモデルについては、フォールバック先のプロバイダ ID も `options` に加える必要がある**（公式例: Opus をピン止めしていないなら Opus 4.8 と Opus 5 を、Sonnet をピン止めしていないなら Sonnet 5 を加える）。隠したモデルも `--model` で ID 指定すれば選べるため、**禁止したいなら `availableModels` で塞ぐこと**（ピッカーから消すのと選べなくするのは別の統制）。

> **（2026-12-22 巡回で収載）Sonnet 4.6 が Pro / Max / Ultra のモデル一覧から外れた（2026-12-17）**: `/model` で選べなくなったが、**`claude --model claude-sonnet-4-6` で起動すれば引き続き使える**（1M は `claude --model 'claude-sonnet-4-6[1m]'`）。**user 設定に Sonnet 4.6 を保存していた場合、Claude Code がその設定を `sonnet` エイリアスに書き換えることがある**（起動時に `Your default is now Sonnet 5.5, as 4.6 left the model list` の通知）。**ハーネス観点**: `settings.json` の `model` に具体バージョンをピン止めする運用は、**モデル一覧からの除外時に設定ファイルを無言で書き換えられる**。バージョン固定が要件ならエイリアスではなく CLI フラグ側に寄せるか、managed 設定で固定すること。
| `CLAUDE_CODE_SYNC_SKILLS_WAIT_TIMEOUT_MS` | 初回クエリが claude.ai スキル一覧の初期取得を待つ上限（既定 `5000`） |
| `CLAUDE_CODE_SYNC_SKILLS_INSTALL_TIMEOUT_MS` | セッション途中の Agent SDK スキルリロードの上限（既定 `30000`）。なお `CLAUDE_CODE_SYNC_SKILLS` 自体が必要なのは `-p` 実行のみ（claude.ai サインイン済みターミナルセッションは設定なしで同期） |
| `CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT` | `0` で任意のモデルでフルシステムプロンプトを選択（短縮プロンプトには出力スタイルの `keep-coding-instructions` が作用する SWE 指示セクションがない）。**v2.1.312 以降、Bedrock / Vertex / Foundry / Mantle の未認識モデル名（カスタムデプロイ名・inference profile ARN 等）は Sonnet / Haiku のフロントでも既定で短縮プロンプトになる**ため、フル維持にはこの `0` 指定が必要 |
| `CLAUDE_CODE_MODEL_CATALOG` | `off` で Bedrock / Mantle / Vertex / Foundry のモデル設定を downloads.claude.ai の署名付きファイルから読む動作（v2.1.311）を無効化（公式 docs 未収載。changelog のみ） |
| `CLAUDE_CODE_SESSIONEND_HOOKS_TIMEOUT_MS` | SessionEndフックタイムアウト（ミリ秒）。設定値は `timeout` 未指定の各フックのタイムアウトにもなる |
| `CLAUDE_CODE_BASH_EDIT_DIFF` | Bash コマンドの変更ファイル記録（`bashEditDiff`）。`0`=無効 / `1`=全権限モードで記録。`bashEditDiffEnabled` 設定より優先。v2.1.269+ |
| `MCP_TIMEOUT` | MCPサーバー起動タイムアウト（ms） |
| `MAX_MCP_OUTPUT_TOKENS` | MCPツール出力トークン上限（既定 25,000）。`anthropic/maxResultSizeChars` 非宣言ツールの成功テキスト結果は 50,000 文字超でこの変数に関係なくファイル保存される（2026-10-06 ドキュメント改訂で明文化） |
| `CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH` | MCP ツール説明・サーバー instructions の文字数上限（既定 2,048）をセッション内の全 MCP サーバーに対して変更（v2.1.280） |
| `VERTEX_REGION_CLAUDE_5_5_OPUS` | Vertex（Google Cloud Agent Platform）使用時の Claude Opus 5.5 のリージョン上書き（v2.1.280） |
| `VERTEX_REGION_CLAUDE_5_5_SONNET` | Vertex（Google Cloud Agent Platform）使用時の Claude Sonnet 5.5 のリージョン上書き（v2.1.284） |
| `VERTEX_REGION_CLAUDE_5_6_OPUS` | Vertex 使用時の Claude **Opus 5.6** のリージョン上書き（**v2.1.354 で追加**）。未設定なら `VERTEX_REGION_CLAUDE_5_5_OPUS` が適用される（ただしそれが `global` かつ `CLOUD_ML_REGION` を設定している場合を除く） |
| `VERTEX_REGION_CLAUDE_5_6_SONNET` | Vertex 使用時の Claude **Sonnet 5.6** のリージョン上書き（**v2.1.354 で追加**）。未設定時の挙動は Opus と同様 |
| `CLAUDE_CODE_PLUGIN_DIRS` | セッションにロードするプラグインディレクトリの列挙（v2.1.280 以降）。各パスは `--plugin-dir` フラグと同じ扱いでロードされ、`--plugin-dir` 指定分に**追加**される。複数パスは Unix `:` / Windows `;` 区切り。**絶対パスまたは `~` 始まりのみ**（相対パスはスキップ）。フラグを渡せない環境（IDE 拡張・ラッパー経由等）でのプラグインロード手段。project / local 設定の `env` からは設定不可 |
| `SLASH_COMMAND_TOOL_CHAR_BUDGET` | スキル説明の文字数バジェット |
| `CLAUDE_CODE_REMOTE` | Webリモート環境で `"true"` |
| `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` | `1` でサブプロセス環境（Bash ツール・hooks・MCP stdio サーバー）から認証情報を除去（v2.1.83）。除去対象は Anthropic / クラウドプロバイダの認証情報に限らず、**Claude Code が認証情報と認識する任意の変数と、パッケージレジストリ URL に埋め込まれた認証情報**まで広がる（2026-09-02 の改訂で明文化）。**hooks プロセスも対象**で、常に除去される `OTEL_*` エクスポータ変数に加えて、本変数が `1` のときは除去対象の変数が hook からも見えなくなる |
| `CLAUDE_CODE_DISABLE_NONSTREAMING_FALLBACK` | 非ストリーミングフォールバック無効化（v2.1.83） |
| `CLAUDE_CODE_NONSTREAMING_TIMEOUT_RETRIES` | タイムアウトした非ストリーミングフォールバックリクエストの再送回数上限（v2.1.285） |
| `CLAUDE_CODE_DISABLE_WEB_FETCH` | WebFetch ツールを無効化（v2.1.285） |
| `CLAUDE_STREAM_IDLE_TIMEOUT_MS` | ストリーミングアイドルウォッチドッグ閾値（デフォルト90秒）（v2.1.84） |
| `ANTHROPIC_DEFAULT_{OPUS,SONNET,HAIKU,FABLE}_MODEL_NAME` / `_DESCRIPTION` | `/model` ピッカーでのピンモデルの表示名・説明。**2026-09-09 時点のリファレンスで既定値の規則が変更**され、未設定時は「Claude Code がそのモデル ID を認識できれば**モデル名**（例: `us.anthropic.claude-sonnet-4-5-20250929-v1:0` → `Sonnet 4.5`）、認識できなければ ID そのもの」を表示する（従来は常に ID）。認識対象は Anthropic API 形式・プロバイダ/ゲートウェイ形式の ID（`[1m]` 付きも可）と、`modelOverrides` でその文字列にマップしたモデル。Microsoft Foundry のデプロイ名やアプリケーション推論プロファイル ARN は通常認識されない。説明は未設定時 `Custom Opus model` 等で始まる既定文言になり、名前が出ている行では説明側にピン留め ID が含まれる。`ANTHROPIC_CUSTOM_MODEL_OPTION_NAME` も同じ規則 |
| `ANTHROPIC_DEFAULT_{OPUS,SONNET,HAIKU}_MODEL_SUPPORTS` | ピンモデルのeffort/thinking検出オーバーライド（v2.1.84） |
| `CLAUDE_CODE_MCP_SERVER_NAME` | MCP `headersHelper` スクリプトに渡されるサーバー名（v2.1.85） |
| `CLAUDE_CODE_MCP_SERVER_URL` | MCP `headersHelper` スクリプトに渡されるサーバーURL（v2.1.85） |
| `CLAUDE_CODE_NO_FLICKER` | `1` でフリッカーフリーのalt-screen描画有効化（リサーチプレビュー）（v2.1.89） |
| `MCP_CONNECTION_NONBLOCKING` | `true` で `-p` モードのMCP接続待機スキップ。`--mcp-config` サーバー接続は5秒上限（v2.1.89） |
| `CLAUDE_CODE_PLUGIN_KEEP_MARKETPLACE_ON_FAILURE` | `1` で `git pull` 失敗時にマーケットプレースキャッシュを保持。オフライン/エアギャップ環境向け（v2.1.90） |
| `CLAUDE_CODE_DISABLE_FAST_MODE` | `1` でFastモードを完全無効化（v2.1.92） |
| `CLAUDE_CODE_PERFORCE_MODE` | Perforce VCS 連携モード（v2.1.98） |
| `ENABLE_PROMPT_CACHING_1H` | `1` でプロンプトキャッシュ TTL を既定の 5 分から 1 時間に要求（v2.1.108）。API キー / Bedrock / Vertex（Google Cloud Agent Platform） / Microsoft Foundry / Claude Platform on AWS 利用者向け。優先順位は最下位で、`CLAUDE_CODE_PROMPT_CACHE_TTL` / `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` / `promptCacheTtl` / `subagentPromptCacheTtl` に負ける |
| `CLAUDE_CODE_PROMPT_CACHE_TTL` | `5m` / `1h` のみ受理。メイン会話（対話 / `-p` / SDK ターン＋インラインヘルパー）のプロンプトキャッシュ TTL を指定。`promptCacheTtl` 設定と `ENABLE_PROMPT_CACHING_1H` より優先（v2.1.242 系） |
| `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` | `5m` / `1h` のみ受理。サブエージェント・ワークフロー・バックグラウンド処理などメイン会話外のリクエストの TTL を指定。`subagentPromptCacheTtl` 設定と `ENABLE_PROMPT_CACHING_1H` より優先（v2.1.242 系） |
| `FORCE_PROMPT_CACHING_5M` | `1` で 1 時間 TTL が適用される状況でも 5 分 TTL を強制。上記 2 変数・`ENABLE_PROMPT_CACHING_1H`・`promptCacheTtl` / `subagentPromptCacheTtl` の全てに優先する最上位（v2.1.242 系） |
| `CLAUDE_REMOTE_CONTROL_SESSION_NAME_PREFIX` | Remote Controlセッション名の自動生成プレフィックス（デフォルト: ホスト名）（v2.1.92） |
| `CLAUDE_CODE_FORK_SUBAGENT` | `1` で外部ビルド（サードパーティ）でもフォークサブエージェントを有効化（v2.1.117） |
| `OTEL_LOG_TOOL_DETAILS` | `1` で OpenTelemetry のカスタム/MCP コマンド名の redact を解除（v2.1.117） |
| `OTEL_LOG_TOOL_NAMES` | **v2.1.352 で追加**（2026-12-19 巡回で反映。※env-vars ページ未収載＝changelog 先行）。OpenTelemetry の tool / `skill_activated` / `plugin_loaded` イベントに **MCP・スキル・プラグインの名前を記録**する（**ツール入力は含めない**）。**どのスキルが実際に発火しているかを計測できる**ので、ハーネスのスキル棚卸し（使われていないスキルの削除判断）に使える。`OTEL_LOG_SYSTEM_PROMPTS` と違いプロンプト本文は流れない |
| `USE_BUILTIN_RIPGREP` | **2026-12-19 巡回で新規収載**（公式 env-vars には以前から掲載）。`0` にすると Claude Code 同梱の `rg` ではなく**システムインストール済みの `rg`** を使う。**v2.1.352 で Windows の Grep / Glob が検索プロセスを使い回して高速化され、そのオプトアウト手段が本変数の `0`＋`PATH` 上の `rg`** になった（Bedrock / Vertex / Foundry 含む）。あわせて v2.1.352 は Alpine 等向けに Linux ARM64 の静的リンク `rg` 同梱も行っている |
| `CLAUDE_CODE_DISABLE_IN_PROCESS_SHELL_READS` | **v2.1.333 で追加（2026-12-22 巡回で新規収載）**。`1` にすると、**Windows で一部の読み取り専用 Bash コマンドを Git Bash で実行する**。既定ではそれらのコマンド（公式例は `cat notes.txt \| grep TODO`）は **Claude Code の内部で処理され、コマンドが名指しするプログラム（`cat` / `grep` 等）のプロセスが起動しない**。**ハーネス観点（重要）**: プロセス起動を前提にした**監査・EDR・セキュリティツールは、既定のままだとこれらの読み取りコマンドを一切観測できない**。「Bash ツールの実行をプロセスレベルで記録する」統制を敷いている組織は、Windows でこの変数を `1` にしないと**監査ログに穴が開く**。逆に、`PreToolUse` フックは内部処理でもコマンド文字列を受け取るため、フックベースの統制には影響しない |
| `CLAUDE_CODE_ENABLE_CFC` | Claude in Chrome（ブラウザ自動化）の有効化。**（2026-12-22 巡回で収載。重要）プロジェクトの `.claude/settings.json` / `.claude/settings.local.json` の `env` ブロックに書いても Claude Code はこのキーを無視する**。公式の理由は「それらのファイルはプロジェクトディレクトリに置かれるため、**チェックアウトしたリポジトリが Claude をあなたのブラウザに接続できてはならない**」。**ハーネス観点（テンプレート設計に直結）**: 「このプロジェクトではブラウザ自動化を既定で有効にする」をプロジェクト設定に書くハーネスは**無言で効かない**。CLI の `--chrome` フラグ、`/chrome` の「既定でオン」設定（CLI と VS Code 拡張で共有）、または user 設定側に置くこと。**プロジェクト設定で有効化できない env キーが存在する**という一般則の実例としても重要 |
| `OTEL_LOG_SYSTEM_PROMPTS` | **v2.1.346 で追加**（2026-12-13 巡回で反映）。`1` でカスタム / 追記システムプロンプトを OpenTelemetry トレーススパンに載せる（ターミナル / SDK セッション。既定オフ）。**プロンプト本文が収集先に流れるため、ハーネスのシステムプロンプトに機密が含まれる場合は有効化しないこと** |
| `BASH_DEFAULT_BACKGROUND_TIMEOUT_MS` | **v2.1.336 で追加**（2026-12-13 巡回で反映）。Agent SDK / クラウドセッションにおける**バックグラウンドシェルコマンド**の既定時間上限を延長する。フォアグラウンドの `BASH_DEFAULT_TIMEOUT_MS` / `BASH_MAX_TIMEOUT_MS` には影響しない |
| `CLAUDE_CODE_WEBFETCH_SILENCE_MS` | **v2.1.336 で追加**（2026-12-13 巡回で反映）。WebFetch がサイトからデータを受け取れないまま諦めるまでの時間（v2.1.336 で既定が 1 分以上 → **30 秒**に短縮された）。`0` で無効化 |
| `CLAUDE_CODE_DISABLE_UNCHECKED_ACTIONS_ERROR` | **v2.1.337 で追加**（2026-12-13 巡回で反映）。`1` で、**auto モードがアクションを検査できなかった場合に `claude -p` / SDK 実行が `is_error: true` ＋ exit 1 で終了する挙動**をオプトアウトする。CI が auto モードで回っている場合、この挙動変更でジョブが落ちるため確認が必要 |
| `CLAUDE_CODE_DISABLE_ACCOUNT_DIALOG` | **v2.1.339 で追加**（2026-12-13 巡回で反映）。`1` で「このセッションは別アカウントのもの」ダイアログを無効化する。v2.1.341 以降 `claude -p` は別アカウント / API キーのセッション継続前に停止するため、**無人実行では本変数または `--allow-account-switch` が必要になる場合がある** |
| `CLAUDE_CODE_DISABLE_RESPONSE_COMPRESSION` | **v2.1.331 で追加**（2026-12-13 巡回で反映）。圧縮応答を切ってしまうプロキシ配下で非圧縮応答を要求する。**self-hosted runner / Remote Control では非推奨** |
| `CLAUDE_CODE_DISABLE_POWERSHELL_PARSER_OVERLAP` | **v2.1.333 で追加**（2026-12-13 巡回で反映）。`1` で遅い PowerShell パーサをリトライ開始前に停止し、二重実行を防ぐ |
| `CLAUDE_CODE_DISABLE_SHELL_HEAD_START` | **v2.1.346 で追加**（Windows。2026-12-13 巡回で反映）。Bedrock / Vertex / Foundry・テレメトリオフ時の PowerShell 事前起動最適化を無効化する |
| `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` | **v2.1.333 で追加**（2026-12-13 巡回で反映）。SDK セッションでホスト消失かつサブエージェント不在時にバックグラウンドコマンド / monitor / wakeup を終了する挙動の待機上限。`0` でオプトアウト（stream-json には `keep_alive` 行が追加される） |
| `CLAUDE_CODE_RETRY_WATCHDOG_MAX_SUBAGENT_MODEL_LIMIT_WAIT_MS` | **v2.1.336 で追加**（2026-12-13 巡回で反映）。無人リトライモードで、一部の利用上限時にサブエージェントの待機をリセットまで寝かせず打ち切る |
| `CLAUDE_CODE_ATTRIBUTION_HEADER` | **v2.1.346 で挙動追記**（2026-12-13 巡回で反映）。`0` にすると、LLM ゲートウェイ経由リクエストの `metadata.user_id` から `cc_entrypoint`（使用中の Claude Code アプリ名）が除外される |
| `DISABLE_UPDATES` | 手動 `claude update` 含む全更新パスをブロック（`DISABLE_AUTOUPDATER` より厳格）（v2.1.118） |
| `CLAUDE_CODE_HIDE_CWD` | 起動ロゴでの作業ディレクトリ表示を隠す（v2.1.119） |
| `AI_AGENT` | Claude Code がサブプロセスに自動設定。`gh` などのツールが Claude Code 由来トラフィックを識別可能に（v2.1.120） |
| `OTEL_LOG_USER_PROMPTS` | `1` で OpenTelemetry の `user_system_prompt` 属性を出力（v2.1.121） |
| `ANTHROPIC_BEDROCK_SERVICE_TIER` | Bedrock サービスティア（`default` / `flex` / `priority`）を選択し `X-Amzn-Bedrock-Service-Tier` ヘッダで送信（v2.1.122） |
| `CLAUDE_CODE_FORCE_SYNC_OUTPUT` | `1` で同期出力を強制有効化。自動検出が外す端末（Emacs `eat` 等）向け（v2.1.129） |
| `CLAUDE_CODE_PACKAGE_MANAGER_AUTO_UPDATE` | Homebrew/WinGet インストールで設定時、バックグラウンドでアップグレードを実行し再起動プロンプトを表示（v2.1.129） |
| `CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY` | `1` で `ANTHROPIC_BASE_URL` ゲートウェイの `/v1/models` 探索を有効化。v2.1.129 でオプトイン化（v2.1.126〜v2.1.128 は自動） |
| `CLAUDE_CODE_SESSION_ID` | Claude Code が Bash ツールサブプロセスに自動設定する現在のセッション ID。hooks に渡される `session_id` と一致（v2.1.132） |
| `CLAUDE_CODE_DISABLE_ALTERNATE_SCREEN` | `1` でフルスクリーン alternate-screen レンダラーをオプトアウトし、会話を端末のネイティブスクロールバックに残す（v2.1.132） |
| `CLAUDE_CODE_ENABLE_FEEDBACK_SURVEY_FOR_OTEL` | OpenTelemetry 経由でセッション品質サーベイ応答を収集する企業向けに、無効化されているセッションフィードバックサーベイを再有効化（v2.1.136） |
| `CLAUDE_CODE_PLUGIN_PREFER_HTTPS` | `1` で GitHub プラグインソースを SSH ではなく HTTPS でクローン。SSH 鍵未設定環境向け（v2.1.141） |
| `ANTHROPIC_WORKSPACE_ID` | workload identity federation で発行トークンを特定ワークスペースにスコープ。federation ルールが複数ワークスペースをカバーする場合に必須（v2.1.141） |
| `CLAUDE_CODE_OPUS_4_6_FAST_MODE_OVERRIDE` | **v2.1.160 で削除（no-op）**。v2.1.142 以降、Fast mode デフォルトは Opus 4.7、v2.1.154 で非推奨化。Opus 4.6 で fast mode を使うには `/model claude-opus-4-6[1m]` の後に `/fast on` |
| `CLAUDE_CODE_POWERSHELL_RESPECT_EXECUTION_POLICY` | `1` で PowerShell ツールが `-ExecutionPolicy Bypass` を渡さなくなる（v2.1.143） |
| `CLAUDE_CODE_USE_POWERSHELL_TOOL` | `0` で Windows の Bedrock/Vertex/Foundry ユーザーでも PowerShell ツールを無効化（v2.1.143 でデフォルト有効化） |
| `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` | stop hook の連続ブロック上限を変更。デフォルト 8 回（v2.1.143） |
| `OTEL_METRICS_INCLUDE_ENTRYPOINT` | `true` でセッションエントリポイントを OpenTelemetry メトリクスに `app.entrypoint` 属性として追加（v2.1.152） |
| `CLAUDE_CODE_ENABLE_AUTO_MODE` | `1` で Bedrock / Vertex / Foundry の Opus 4.7 / 4.8 ユーザーが Auto mode に opt-in（v2.1.158） |
| `CLAUDE_CODE_AUTO_MODE_SERVER` | auto モードのアクション審査をサーバー側分類器で行うか制御。変数自体は v2.1.271+、direct Anthropic API 接続は v2.1.281+（公式 env-vars の記載）。サーバー側が既定（分類器オーバーヘッド非課金）。**v2.1.319 でテレメトリ / feature flag オフ時（LLM gateway 含む）の挙動が厳格化**: サーバーが確認できない呼び出しは確認プロンプトか拒否になり、ローカル分類器へのフォールバックなし。`0` でローカル分類器を使い続ける（Bedrock / Vertex / Foundry は変更なし）。`1` は `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` 下でもサーバーチェックを有効化（managed settings で後者を設定するなら `1` も明示要）。プロジェクトの settings / プラグインは、プロジェクト外で切ったサーバーチェックを再有効化できない。`/status` の「Auto mode server」行で現在の動作を確認可。**【2027-02-16 18:00 UTC で Claude Code 自前の分類器リクエストが終了】（v2.1.353 で告知。2026-12-20 巡回で反映）**: その日以降、`CLAUDE_CODE_AUTO_MODE_SERVER=0` を設定しても **v2.1.345+ はどのプロバイダでも自前の分類器リクエストを送らなくなり、さらにクラウドセッション以外では `0` 自体が無視されてサーバー審査を要求する**。Anthropic API 直結（`ANTHROPIC_BASE_URL` 経由含む）では `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` を設定していても同日以降サーバーチェックが有効のまま。**auto モードを維持するには 2027-02-16 までに (1) 全ての Claude Code を v2.1.345+ に更新、(2) ゲートウェイ側で承認プロンプト / 拒否を止める設定、(3) `llm-gateway-protocol` の Debug auto mode checks で疎通確認**を済ませる。サーバーチェックが成立しないセッション（非 Claude モデル、必要情報を転送しないゲートウェイ、未対応リージョン）では**変更を伴うシェルコマンドに承認プロンプトか拒否が出る**（読み取り専用と作業ディレクトリ内の大半のファイル編集は従来どおり。protected paths は除く）。`-p` / Agent SDK では `dontAsk` モード＋allow ルールで代替する |
| `CLAUDE_CODE_DISABLE_FEATURE_FLAGS` | テレメトリを切らずに feature-flag 取得だけ停止する（全フラグが組み込みデフォルトに）。テレメトリごと止める `DISABLE_TELEMETRY` / `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` との違いに注意（v2.1.319） |
| `CLAUDE_CODE_DISABLE_MCP_TASKS` | `1` で MCP タスク機能ごと無効化（v2.1.319。mcp.md §8.13.1 参照） |
| `CLAUDE_CODE_LOOP_KEEPALIVE` | `1` で自己ペース `/loop` の旧挙動（再スケジュールなしのターン終了時にフォールバック wakeup をスケジュール）に戻す。v2.1.319 以降の既定はターンが再スケジュールせず終了したらループ終了 |
| `CLAUDE_CODE_DROP_UNAVAILABLE_DEFERRED_TOOL` | `1` で `-p` resume 時に提供元ツールが利用不能な deferred ツール呼び出しを破棄する（呼び出しにはエラーが結果として渡る）。未設定時は呼び出しが pending のまま残り、送ったプロンプトは Claude に届かず exit 1（v2.1.319。hooks.md の defer 節参照） |
| `CLAUDE_CODE_CONFIG_LOCK_WAIT_MS` | `claude mcp add` 等の `~/.claude.json` 書き込み時のロック待機時間（v2.1.318） |
| `OTEL_RESOURCE_ATTRIBUTES` | （標準 OTEL 変数）v2.1.161 から、ここで指定した属性（`team=foo,repo=bar` 等）が OpenTelemetry メトリクスデータポイントのラベルとして添付され、Team / Repo 別カスタムディメンションでのスライス分析が可能。**【2026-12-29 巡回で追記】既定ではリソースブロックとデータポイント／イベントの両方に載る**ため、**高カーディナリティ値はメトリクスバックエンドの保存コストを押し上げる**。データポイントから外してリソースブロックだけに載せるには **`OTEL_METRICS_INCLUDE_RESOURCE_ATTRIBUTES=false`**。**カスタムキーが標準属性（`user.id` 等）と衝突した場合は組み込み値が優先されるが、`client.platform` とリポジトリ属性だけはカスタム値で置き換えられる**。書式は**スペース不可・カンマ区切りの `key=value`**で、値に空白を入れるなら `%20`、`=` は `%3D` とパーセントエンコードする（引用符ではエスケープできない） |
| `OTEL_METRICS_INCLUDE_RESOURCE_ATTRIBUTES` | **2026-12-29 巡回で新規収載**。`false` で `OTEL_RESOURCE_ATTRIBUTES` のカスタム属性を**データポイントのラベルから外し、OTLP リソースブロックのみに載せる**（既定は両方）。メトリクスのカーディナリティ削減用 |

> **【2026-12-29 巡回で新規収載】Claude Desktop の Code タブ（ローカルセッション）のテレメトリ属性は managed 設定からしか入らない**: ローカル Code タブセッションに部署名・サービス名を付けたいときは、**MDM ポリシー / managed settings ファイルの `env` ブロック**に `OTEL_RESOURCE_ATTRIBUTES` / `OTEL_SERVICE_NAME` を書く。効くのは **①そのポリシー / ファイルが `policyHelper` キーを設定していない**、**②開発者が Claude Desktop v4.20458.0 以降を Claude アカウントで使っている**の両方を満たすときだけ。**どの managed ソースもこの2変数を設定していない場合、user / project / local の settings ファイルに書いても無視される**（ローカル Code タブでは Desktop 自身が両変数を設定するため）。**＝「ユーザー設定の `env` でテレメトリ属性を配る」ハーネスは Desktop ローカルセッションでは成立しない。**
| `MAX_THINKING_TOKENS` | 拡張思考のトークン上限。**v2.1.166** で `0` を指定すると Claude API 経由の thinking 既定モデルでも thinking を無効化できるようになった（3P プロバイダは挙動変更なし） |
| `CLAUDE_CODE_SAFE_MODE` | `--safe-mode` フラグ相当。CLAUDE.md・プラグイン・スキル・hooks・MCP など全カスタマイズを無効化して起動（トラブルシュート用）（v2.1.169） |
| `CLAUDE_CODE_DISABLE_BUNDLED_SKILLS` | バンドルスキル・組み込みコマンドをモデルから隠す（`disableBundledSkills` 設定と同等）（v2.1.169） |
| `API_FORCE_IDLE_TIMEOUT` | `0` で Vertex / Foundry のストリームアイドルタイムアウト（デフォルト5分）をオプトアウト（v2.1.169） |
| `CLAUDE_CLIENT_PRESENCE_FILE` | マーカーファイルを指定し、マシン在席中のモバイルプッシュ通知を抑制（v2.1.181） |
| `CLAUDE_CODE_MAX_RETRIES` | リトライ回数上限。v2.1.186 で上限 15 にキャップ（無人セッションは `CLAUDE_CODE_RETRY_WATCHDOG` を使用）。v2.1.199 の `CLAUDE_CODE_RETRY_WATCHDOG` 有効時はキャップ解除・非キャパシティ系一時エラーのデフォルトリトライ 300 回 |
| `MCP_TOOL_TIMEOUT` | **2027-01-02 巡回で新規収載**。MCP ツール呼び出し全体の上限（ミリ秒、サーバー横断）。**未設定時は約 28 時間**。サーバー設定エントリの `timeout`（1000 以上）に上書きされる |
| `CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT` | MCP ツール呼び出しの無応答（無進捗）タイムアウトのオーバーライド（v2.1.187。**`0` で無制限**）。**2027-01-02 巡回で訂正: 既定は「5分」一律ではなく、stdio サーバーは 30 分 / HTTP・SSE・WebSocket・claude.ai コネクタは 5 分**（IDE / SDK のインプロセスサーバーはアイドル上限なし）。詳細は [mcp.md](mcp.md)「MCP ツール呼び出しの時間制限」 |
| `CLAUDE_CODE_OVERLOADED_RETRY_BASE_DELAY_MS` | overloaded（529）リクエストのリトライ時バックオフの基準遅延を延長（v2.1.292） |
| `CLAUDE_CODE_OVERLOADED_RETRY_MAX_DELAY_MS` | overloaded（529）リクエストのリトライ時バックオフの最大遅延を延長（v2.1.296。2026-10-26 巡回で env-vars ページへの収載を確認） |
| `CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS` | `CLAUDE_CODE_RETRY_WATCHDOG` 有効時に各 API リクエストが 429 / 529 を待ち続ける時間の上限（ミリ秒、例 `1800000`=30分）。超過後の同種エラーでリクエストを終了。未設定時は無制限（v2.1.295） |
| `CLAUDE_CODE_RETRY_WATCHDOG_MAX_USAGE_LIMIT_WAIT_MS` | 無人リトライモード（`CLAUDE_CODE_RETRY_WATCHDOG`）がリセットの遠すぎる usage limit で待機せずリクエストを終了する閾値（v2.1.301） |
| `CLAUDE_CODE_RETRY_WATCHDOG_USAGE_LIMIT_RECHECK_MS` | 無人リトライモードがリセット前に解除された usage limit に気づく再チェック間隔（v2.1.305） |
| `CLAUDE_CODE_DISABLE_FILE_MENTIONS` | `@` ファイルメンションをファイル内容でなくパスとしてモデルに渡す（モデルがファイルツールで読む）（v2.1.299） |
| `CLAUDE_CODE_DISABLE_ADVISOR_TOOL` | `1` で advisor ツールを完全無効化。`/advisor` は利用不可になり、設定済み `advisorModel` は無視、`--advisor` フラグは受理されるが無効（既存スクリプトはエラーにならない） |
| `CLAUDE_CODE_ENABLE_DEPRECATED_ADVISOR` | **v2.1.353 で追加**（2026-12-20 巡回で反映）。`1` で、**2027年1月の停止後も非推奨の advisor ツールを使い続ける**。シェル / user settings / managed settings で設定する。**project / local settings の `env` では無視される**（`settings-reference` の「Claude Code が `env` で無視する変数」に該当）。Anthropic API で feature flag なし（`DISABLE_TELEMETRY` 等で取得を止めている）の場合に advisor を使う用途にも使える |
| `CLAUDE_CODE_TASK_LIST_ID` | 複数の Claude Code インスタンスに同じ ID を設定してタスクリストをセッション間で共有（Task ツールがあるセッションのみ） |
| `CLAUDE_ASYNC_AGENT_STALL_TIMEOUT_MS` | サブエージェントのストールタイムアウト（ミリ秒）。v2.1.286+ はワークフローエージェントにも適用。既定 600000（10分）。stream watchdog 有効時に `CLAUDE_STREAM_IDLE_TIMEOUT_MS` を上げると既定も連動して上がる |
| `CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS` | アイドルコンパクション（200K+ トークンの会話を約1時間放置で自動 compact）の発動最小トークン数を変更。settings.json の `"idleCompaction": false` で機能ごと無効化（いずれも v2.1.290+ 必要、機能実装は v2.1.299） |
| `CLAUDE_CODE_AUTO_MODE_MODEL` | クライアント側 auto mode 分類器が使うモデルを選択（サーバー側 auto mode には影響しない）（v2.1.302）。**2026-12-23 巡回で収載**: **Claude Opus 5 以降・Sonnet 5.5 以降は分類器モデルとして受け付けられず**、既定の分類器モデルに差し戻される（従来の本文は「Opus 5 / Sonnet 5.5 / Opus 5.5」と列挙していたが「以降」に一般化された＝**Opus 5.6 / Sonnet 5.6 も不可**）。`ANTHROPIC_DEFAULT_SONNET_MODEL` 側も同様で、その値が Sonnet 5.5 以降または Opus 5.5 以降なら分類器は Sonnet 5 になる。**プロバイダが指定モデルを提供できない場合は分類器チェックが失敗し、Claude Code はチェック対象の各アクションを拒否する**（= 無言で止まるのではなく deny 側に倒れる）。`/status` の **Auto mode server** が **Enabled** ならサーバー側レビューが走るため本変数は使われない |
| `CLAUDE_CODE_GZIP_REQUEST_BODIES` | `0` で api.anthropic.com への大型リクエストの gzip 圧縮（テレメトリ無効時も既定有効）をオフ（v2.1.300） |
| `CLAUDE_CODE_FORK_SUBAGENT` | `0` で fork サブエージェント（`subagent_type: "fork"`）を無効化。v2.1.302 から端末に加え `claude -p` / Agent SDK / Desktop / VS Code でも既定有効（`claude mcp serve` は非提供） |
| `CLAUDE_CODE_DISABLE_STRUCTURED_OUTPUTS` | `1` で構造化出力の `output_config.format` フィールドと対応する `anthropic-beta` 値の送信を停止。構造化出力を拒否するアップストリームを持つ LLM ゲートウェイ / Mantle 向け（セッションタイトル・メモリ recall・プロンプトフックの失敗対策。v2.1.288） |
| `CLAUDE_CODE_NONSTREAMING_TIMEOUT_RETRIES` | 非ストリーミングリクエストがタイムアウトした際の再送回数制限。`0` で初回タイムアウトで失敗。未設定時は `CLAUDE_CODE_MAX_RETRIES` に従う（v2.1.288） |
| `OTEL_LOG_ASSISTANT_RESPONSES` | `1` で `claude_code.assistant_response` OTELログイベント（モデル応答テキスト）を出力。未設定時は `OTEL_LOG_USER_PROMPTS` に追従するため、プロンプト収集済みデプロイは `0` 明示でプロンプトのみ維持（v2.1.193） |
| `CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP` | `1` でアイドルなバックグラウンドシェルのメモリ圧迫時自動回収を無効化（v2.1.193） |
| `CLAUDE_SUBAGENT_BG_SHELL_MAX_MS` | **v2.1.260 で削除され no-op**。従来はサブエージェントが起動したバックグラウンドシェルコマンドの寿命上限（既定 60 分）だった。現在サブエージェント所有のバックグラウンドコマンドに時間制限はなく、フォアグラウンド実行中のサブエージェントが最終応答を返した時点で終了するのみ |
| `CLAUDE_CODE_DISABLE_MOUSE_CLICKS` | フルスクリーンモードのクリック/ドラッグ/ホバーを無効化（ホイールスクロールは維持）（v2.1.195） |
| `CLAUDE_ENABLE_STREAM_WATCHDOG` | `0` でストリーミングアイドルウォッチドッグ（5分無イベントで中断・リトライ、v2.1.196 から全プロバイダでデフォルト有効）を無効化 |
| `CLAUDE_AX_SCREEN_READER` | `1` でスクリーンリーダーモード（プレーンテキスト描画）を有効化。settings `axScreenReader` / `--ax-screen-reader` と同等（v2.1.208） |
| `CLAUDE_AX_ANNOUNCEMENT_HOLD_MS` | スクリーンリーダーモードで、プラン承認後に画面更新を止める時間（ミリ秒）。既定 `1000`、上限は `10000` でクランプされる。**project / local 設定の `env` では無視される**（v2.1.288+。2026-12-23 巡回で収載） |
| `CLAUDE_CODE_EMIT_STARTUP_TIMING` | `1` で最初の `init` メッセージに起動フェーズ別所要時間の `startup_timing` オブジェクトを付加する。**Agent SDK、または `--print` ＋ `--output-format stream-json` ＋ `--verbose` のいずれかが必要**（v2.1.274+。2026-12-23 巡回で収載。**ハーネスの起動が遅い原因〔フック / プラグイン / MCP 起動〕を切り分けるのに使える**） |
| `CLAUDE_CODE_PROCESS_WRAPPER` | agent view とバックグラウンドサービスの全 Claude Code 自己スポーンを、指定した企業ランチャー（ラッパー実行ファイル）経由で起動（v2.1.208） |
| `CLAUDE_CODE_FORWARD_SUBAGENT_TEXT` | stream-json 出力にサブエージェントのテキスト・思考を含める。`--forward-subagent-text` フラグと同等（v2.1.211） |
| `CLAUDE_CODE_MAX_WEB_SEARCHES_PER_SESSION` | WebSearch ツール呼び出しのセッション上限（デフォルト 200）。暴走検索ループ対策（v2.1.212） |
| `CLAUDE_CODE_WEB_SEARCH_REFILLS_PER_HOUR` | 対話ターミナルセッションの WebSearch 上限の時間回復レート（デフォルト約100回/時。v2.1.290、2026-10-09 ドキュメント改訂で env-vars に正式収載） |
| `CLAUDE_CODE_FORCE_TERMINAL_IMAGES` | `1` で mods の `Image` 要素を画像として描画（kitty graphics protocol + Unicode placeholder 対応だが自動検出されない端末向け。tmux / screen 内では効果なし）（2026-10-09 ドキュメント改訂） |
| `CLAUDE_CODE_MAX_SUBAGENTS_PER_SESSION` | サブエージェントスポーンのセッション上限（デフォルト 200）。`/clear` でリセット（v2.1.212） |
| `CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS` | MCP ツール呼び出しの自動バックグラウンド化閾値（デフォルト 2 分）の変更・無効化（v2.1.212） |
| `CLAUDE_CODE_OTEL_CONTENT_MAX_LENGTH` | OpenTelemetry コンテンツ属性の切り詰め上限（デフォルト 60KB）を設定（v2.1.214） |
| `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` | 同時実行サブエージェント数の上限。**v2.1.349 で既定が 20 → 64 に引き上げられた（メモリ 4 GB 以下の環境では 32）**。**2026-12-22 巡回で公式 `env-vars` / `sub-agents` / `agent-sdk/subagents` の3ページすべてが「64、メモリ 4 GB 以下なら 32。v2.1.349 より前は 20 まで下がりえた」に追随したことを確認**（2026-12-18 巡回時点では changelog 先行で、公式表は「at least 20」のままだった）。1メッセージからの無制限 fan-out 対策（v2.1.217）。**あわせて例外の扱いが変わった**: 従来「`/subtask` フォークと再開サブエージェントは上限を消費するがブロックされない／チェックもされない」「ワークフローエージェントとエージェントチームのチームメイトは各自の上限に従う」だったのが、**「`/subtask` フォークと再開サブエージェントは上限にカウントされるがブロックはされない」「ワークフローエージェントとチームメイトは上限にカウントされない」**に整理された。ultracode セッションは従来どおり上限免除 |
| `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` | サブエージェントのネスト起動深度。v2.1.217 で既定無効化 → v2.1.219 で既定深度3に変更。`=1` でネスト無効化 |
| `FORCE_HYPERLINK` | `1` で、端末が OSC 8 ハイパーリンク対応なのに自動検出されない場合にクリック可能リンクを有効化（未設定時は端末サポート検出時のみ大半をリンク化。フッター PR / MR バッジと長いサインイン URL は検出に関わらず常にリンク）。`0` / `false` / `no` / `off` で全てプレーンテキスト表示。**v2.1.314 で挙動変更**: それ以前は `false` / `no` / `off` が逆にハイパーリンクを有効化していた（2026-11-05 巡回で env-vars ページの記述刷新を反映。初出 v2.1.217） |
| `CLAUDE_CODE_WORKFLOW_PREFIX_STAGGER_MS` | ワークフロー fan-out で同一 prompt prefix の兄弟エージェントを時間差起動し、後続がキャッシュ済み prefix を再利用してコストを削減。`0` で無効化（v2.1.229） |
| `CLAUDE_CODE_MESSAGING_SOCKET` | Claude Code が各セッションの受信箱 Unix ドメインソケットのパスを hooks / Bash コマンドに自動エクスポート。`SessionStart` を含む全 hook より前に設定される（機能フラグ取得前に起動したセッションでは取得完了後に設定されるため、それ以前に起動したプロセスでは未設定）。各セッションは自身のソケットのみをエクスポートし、親セッションから継承しない |
| `CLAUDE_CODE_MESSAGING_TOKEN` | 上記ソケットへ投函するスクリプト用のセッション単位トークン。接続の最初の行に `{"type":"auth","token":"<token>"}` を送ることで「自セッションの子プロセスからの投函」として検証される（macOS でプロセス終了後、および Claude Code が PID 1 のコンテナでは、プロセス証跡が取れないためこのトークンが唯一の検証手段） |
| `CLAUDE_CODE_TOOL_MEMORY_LIMIT` | （Linux / WSL、オプトイン）Bash / PowerShell、および **v2.1.246 以降は Monitor** ツールコマンドに memory cgroup を適用し、暴走ビルドによるセッション停止を防ぐ（v2.1.233）。`4G` のようにプレーンな数値＋`K`/`M`/`G`/`T` 接尾辞、`0` / `off` で無効。**Claude Code が最初に起動したプロセス**が有効／無効を確定した後は、値を変えても次回 `claude` 起動時まで反映されない |
| `CLAUDE_CODE_TOOL_MEMORY_CGROUP_EXCLUDE` | （Linux / WSL、v2.1.246 以降）上記メモリ上限の対象から外すプロセス種別をカンマ区切りで指定。指定できるのは `mcp`（ローカル MCP サーバー） / `lsp`（言語サーバー） / `hooks`（フックコマンド） / `plugin`（プラグインが実行するコマンド） / `helper`（`git` 等 Claude Code 自身のヘルパー） / `agent`（エージェントチームメイト等の子 Claude Code プロセス）。`none` で全種別を上限対象、`all-new` で Bash / PowerShell / Monitor のみを対象。Bash / PowerShell / Monitor は何を指定しても常に上限対象。未知の名前は無視。**未設定時の対象集合は Anthropic がサーバーから配信する構成に従い変動する**ため、固定したい場合は明示設定する。アクションをブロック・変更しうる権限ゲート系フックと、そのフックが呼ぶ MCP サーバーは、全種別を上限対象にしても除外される（カーネルによる kill がブロックを解除してしまうのを防ぐため） |
| `CLAUDE_CODE_RESTRICTED` | `1` で制限モード（`--restricted` と同等）で起動（v2.1.248）。**起動環境からのみ読まれ、設定ファイルの `env` ブロックでは無視される** |
| `CLAUDE_CODE_GOAL_CHECKIN_MINUTES` | `/goal` 実行中、バックグラウンド作業がゴール評価を待たせ続けたときに Claude へ状況確認を促すまでの分数（デフォルト `30`、`0` で無効、最大 `10080`＝1週間。プレーンな整数以外は未設定扱い）。Claude Code は実行中タスクを列挙し、出力の確認・進捗中なら待機継続・停滞中なら修正か停止を依頼する（v2.1.234）。v2.1.236 でアイドルセッションのゴールがバックグラウンド作業の背後で停滞している場合、ユーザーの復帰を待たず 30 分後（以降 1h・2h）に自動チェックインするよう拡張。**`0` は v2.1.269 で追加された一時的エラー後のゴール自動リトライも無効化する** |
| `CLAUDE_CODE_PROJECT_DIR_NAME` | セッションごとに独自の config ディレクトリを与えるホスト向けに、プロジェクト単位のトランスクリプトディレクトリ名を短い名前で指定（v2.1.234。changelog 記載、公式 env-vars リファレンス未収載） |
| `CLAUDE_CODE_WEBFETCH_CACHE_TTL_MS` | WebFetch のセッション内 URL キャッシュ TTL を設定（デフォルトは従来通り 15 分）（v2.1.233） |
| `CLAUDE_CODE_DISABLE_BEDROCK_CONTENT_TYPE_DEFAULT` | `1` で、`Content-Type` ヘッダが欠落 / 空の Amazon Bedrock ストリーミング応答をバイナリ `application/vnd.amazon.eventstream` 形式として扱う既定挙動を止める。Bedrock は常に当該ヘッダを送るため、欠落＝プロキシによる除去とみなして既定ではバイナリ解釈するが、プロキシがヘッダを除去した上で本文を SSE として再送出する場合のみ本変数を設定する（v2.1.246 系） |
| `CLAUDE_CODE_SEND_FEEDBACK` | **2026-12-07 に削除**（制御対象の Claude 起草フィードバックごと廃止。2026-12-18 巡回で反映）。〔以下は廃止前の仕様〕`0` でそのセッションの Claude 起草フィードバック（`SendFeedback` ツール）を無効化。`1` は「アカウントが既に利用可能な場合に有効化」であって提供権限を付与するものではない。`DISABLE_FEEDBACK_COMMAND` や `feedbackDrafts: "off"` 等、他の無効化スイッチは引き続き効く（v2.1.247） |
| `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` | 非対話モード（`-p`）で、出力に含まれるバックグラウンド作業の完了を待つ上限（ms、デフォルト `600000`＝10分）。**【2026-12-24 巡回で意味が反転。要注意】起点は「Claude の直近のターンから」に戻った**: 公式本文が「10 minutes of **continuous idle waiting**」（連続アイドル時間の上限）から「stops background work 10 minutes **after Claude's most recent turn**」（直近ターンからの経過時間）に書き換えられた。**2026-08-31 の改訂で「合計ではなく連続アイドル時間」と明確化されたと収載した内容が、今回逆向きに戻っている**（通算2回目の反転）。進捗が出続けていても**直近ターンから 10 分で打ち切られ、部分結果は破棄される**前提で設計すること。`0` で上限なし。例外として、**①自己ペースの `/loop` wakeup が保留中、②メイン会話が起動したバックグラウンドコマンドが実行中**の間は 10 分を超えて継続しうる。**`/loop` wakeup 保留中に他のバックグラウンド作業だけ打ち切りたい場合は、本変数を明示的に指定する**（例 `600000`）。wakeup 自体はループが終わるまで 10 分の上限を超えて待たれる（ただしプロンプトを `--input-format text`〔既定〕で渡した場合。`stream-json` では待たれない） |
| `CLAUDE_CODE_DISABLE_BEDROCK_CONTENT_TYPE_GUARD` | `1` で、Amazon Bedrock ストリーミング応答が `application/vnd.amazon.eventstream` content-type を持つかの検査をスキップする。未設定時、異なる content-type の応答はエラーになる |
| `CLAUDE_CODE_ENABLE_TODO_TOOLS` | `1` で Todo / タスク追跡ツール（`TaskCreate` / `TaskGet` / `TaskUpdate` / `TaskList` / `TodoWrite`）を全モデルで提供する。**v2.1.268 で提供条件が反転し、既定提供は Claude 3.x / Opus 4.0–4.7 / Sonnet 4.0–4.6 / Haiku 4.5 のみ**になった（LLM ゲートウェイ経由のカスタムモデル名など未知のモデル ID も非提供側）。これらのツールに依存するハーネスは明示設定が必要 |
| `CLAUDE_CODE_WEBFETCH_DEADLINE_MS` | WebFetch のページダウンロード期限（ms、リダイレクト追跡込み）。既定 `300000`（5分）、`0` で無効化。素の数字のみ受理。v2.1.268 以降 |
| `CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS` | Workflow ツールの実行あたり並列エージェント上限を引き上げる（`1`〜`256`）。推論律速のファンアウト向け。v2.1.269 以降 |
| `CLAUDE_CODE_GATEWAY_MODEL_DISCOVERY_TIMEOUT_MS` | LLM ゲートウェイの `/v1/models` 発見タイムアウトを延長（既定 3 秒）。v2.1.269 以降 |
| `OTEL_METRICS_INCLUDE_REPOSITORY` | `true` で OpenTelemetry のメトリクス・イベントに `vcs.*` リポジトリ属性を付与（既定は除外）。`OTEL_LOG_TOOL_DETAILS` 併用時、コミットイベントに `vcs.ref.head.*` が付く。v2.1.269 以降 |
| `CLAUDE_CODE_BG_TASKS_REPORT_RUNNING` | `0` で、リモート／ヘッドレスセッションがバックグラウンドエージェント実行中でも「入力待ち」を報告する旧挙動へ戻す（v2.1.269 で既定挙動が修正された） |
| `CLAUDE_CODE_WORKER_CHECKIN_SCHEDULE` | `CLAUDE_AUTO_BACKGROUND_TASKS` 有効時に、実行中のバックグラウンドサブエージェントを確認するよう Claude へ促すリマインダーのスケジュール。**カンマ区切りの複数値**（例 `600,1800,3600`。各値は `1`〜`86400` の素の整数、最後の値がその後繰り返される）。未設定時はリマインダーなし。**v2.1.283 で旧 `CLAUDE_CODE_AUTO_BACKGROUND_WORKER_CHECKIN_SECONDS`（v2.1.248 で導入、単一値）を置換** |
| `CLAUDE_CODE_DISABLE_AUTH_REFRESH_LOCK` | `1` で、他プロセスが実行中の `gcpAuthRefresh` / `awsAuthRefresh` の完了を待たず自分でリフレッシュを実行する（v2.1.286 以降） |
| `CLAUDE_CODE_TRANSCRIPT_LOCAL_GC` | `1` で、長時間の `-p` / Agent SDK セッションのトランスクリプトを各コンパクション後・5MB 超過時に前方履歴から削除する。**起動環境からのみ有効**（settings の `env` ブロックでは不可）。v2.1.287 以降 |
| `CLAUDE_CODE_SKIP_PROMPT_HISTORY` | **2026-12-29 巡回で新規収載**。`1` でトランスクリプトとプロンプト履歴の書き込みを抑止する。**対象は対話セッション・`-p`・Agent SDK セッション**（**従来 specs に無かったキーだが、公式本文も 2026-12-29 の改訂で「すべてのモード」から「対話 / `-p` / Agent SDK」へ記述が絞られた**）。**抑止しても一部のセッションファイルはディスクに残る**（デバッグログ有効時のログ等）。`-p` だけで足りるなら `--no-session-persistence`、TypeScript Agent SDK なら `persistSession: false` が同等。**「これを設定すればディスクに何も残らない」と読んではならない** |
| `CLAUDE_CODE_DISABLE_INLINE_SHELL_RM_PROMPT` | `1` で、`bash -c 'rm -rf ~'` のようなインラインシェルスクリプト内の critical-path 削除検査（v2.1.288 のセキュリティ修正で導入）を無効化する。**起動環境からのみ有効**。v2.1.288 以降 |
| `CLAUDE_CODE_DISABLE_DANGEROUS_RM_TIMEOUT` | `1` で critical-path 削除プロンプトの時間制限を無効化。auto モードではこれらの削除が分類器に送られ、`bypassPermissions` モードではプロンプトが応答を待ち続ける。**起動環境からのみ有効**（settings の `env` ブロックは無視）。v2.1.281 以降 |
| `CLAUDE_CODE_DISABLE_SUBSTITUTION_RM_PROMPT` | `1` で、ターゲット全体がコマンド置換の出力である再帰 `rm`（例 `rm -rf "$(pwd)"`）の critical-path 検査を無効化（他の critical-path 検査は継続）。**起動環境からのみ有効**。v2.1.281 以降 |
| `CLAUDE_CODE_DISABLE_POWERSHELL_CMD_RM_DENY` | `1` で、PowerShell ツールが `cmd` ビルトイン（`rd` / `rmdir` / `del` / `erase`）によるシステムパス（ドライブルート・ホームディレクトリ等）削除を拒否する検査を無効化。settings の `env` ブロックでは無視される。v2.1.283 以降 |
| `CLAUDE_CODE_DISABLE_REFUSAL_FALLBACK` | `1` で、安全性分類器がリクエストをフラグした際の自動モデル切替（`switchModelsOnFlag` 設定が制御する挙動）を無効化。v2.1.312 以降は切替対象にカスタムデプロイ名等の未認識モデル名も含まれる |
| `CLAUDE_CODE_EVEN_MORE_DANGEROUSLY_SKIP_PERMISSIONS` | `1` で、`bypassPermissions` モードにおける危険な `rm`（critical-path 削除）の確認プロンプトを省略して無確認実行。**起動環境からのみ有効**（settings の `env` ブロックでは無視）。v2.1.311 以降 |
| `CLAUDE_CODE_GZIP_REQUEST_BODIES` | `0` で `api.anthropic.com` への Claude API・テレメトリ・artifact 公開リクエストボディの gzip 圧縮を無効化。既定では直接接続時に大きなボディを圧縮し、プロキシ経由・クライアント証明書設定時・`NODE_EXTRA_CA_CERTS` 設定時は圧縮しない。検出できない TLS 検査プロキシが圧縮リクエストを壊す場合に `0` を使う |
| `CLAUDE_CODE_DISABLE_ULTRATHINK` | `ultrathink` キーワードを無効化（v2.1.316。**2026-12-20 巡回で env-vars / model-config ページへの本文収載を確認**し、changelog 先行の注記を解除） |
| `CLAUDE_CODE_SUBAGENT_EFFORT` | サブエージェント・workflow エージェントの既定 effort レベル（`low` / `medium` / `high` / `xhigh` / `max`）。**fork / forked skill / teammate には適用されない**。v2.1.315 以降（2026-11-21 巡回で env-vars ページへの正式収載を確認）。**解決順序**（2026-11-21 の sub-agents ページ改訂で明文化）: ① `CLAUDE_CODE_EFFORT_LEVEL` → ② 起動元サブエージェントの `effort` またはターン限定レベル（スキルの `effort` 等）→ ③ 本変数 → ④ いずれもなければ、メイン会話と同一モデルのサブエージェントはセッション選択（`/effort` / `--effort`）のレベルで実行。別モデルではそのレベルは適用されない（レベルを与えるには定義側の `effort` を使う） |
| `CLAUDE_CODE_SUBAGENT_HISTORY` | `0` で `/tasks` の「Earlier in this session」行（終了済みサブエージェントのトランスクリプト再表示。v2.1.319+）を非表示にする（2026-11-21 巡回で反映） |
| `CLAUDE_CODE_DISABLE_DEFERRED_TOOL_RESUME` | `1` で `-p` の resume / continue 時に deferred ツール呼び出しをスキップする（Claude は呼び出しを繰り返し可能）。settings の `env` ブロックでは無視される。v2.1.328 以降（2026-11-21 巡回で env-vars 収載を確認） |
| `CLAUDE_CODE_FULL_SIGN_IN_LINK` | `1` で短縮版でなくフルの claude.ai ログイン URL を表示する。短縮 URL でエラーが出る場合や、スクリプトが URL から値を読む場合に使用。シェルまたは user settings で設定。v2.1.330 以降（2026-11-22 巡回で反映） |
| `CLAUDE_CODE_DISABLE_LOOPED_CROSS_CERT_DROP` | ループ状に相互認証するシステムクロス証明書の除去を無効化して保持。プライベート CA がそれを必要とするサーバー向け（v2.1.316。**2026-12-20 巡回で env-vars ページへの本文収載を確認**し、changelog 先行の注記を解除） |
| `CLAUDE_CODE_GATEWAY_HINT_HEADERS` | `1` でゲートウェイヒントヘッダ（`x-claude-code-request-class` / `x-claude-code-compaction` 等）をカスタムプロキシや Bedrock / Claude Platform on AWS などサードパーティプロバイダにも送信。`0` で（既定で送信する Anthropic API 直結を含め）全接続で送信を停止。v2.1.273 以降 |
| `CLAUDE_CODE_EMIT_SESSION_STATE_EVENTS` | `1` でセッション状態を運ぶ `session_state_changed` メッセージをメッセージストリームに追加。Agent SDK か、`--print` ＋ `--output-format stream-json` ＋ `--verbose` が必要 |
| `OTEL_LOG_MANAGED_SETTINGS` | `1` で `managed_settings_resolved` OTEL ログイベントに redact 済み managed 設定と redact 前設定の SHA-256 ダイジェストを付加。既定は無効。シェル・user 設定・managed 設定で設定する（project / local では有効化できない）。v2.1.274 以降 |
| （テレメトリ属性）`managed_settings.sources` | **2026-12-22 巡回で収載**。**ポリシーキーを1つ以上配信した managed ソース**を優先度の高い順に並べた配列（**`first-wins` で実際には効いていないソースも含む**）。**制御キーしか持たないソース、および Claude Code が読めなかったソースは載らない**。値は `"remote"`（server-managed / ゲートウェイ配信）/ `"plist"`・`"hklm"`（MDM・OS レベルポリシー）/ `"file"`（managed 設定ファイルとドロップイン）/ `"parent"`（埋め込みホストが供給した設定）/ `"hkcu"`（Windows HKCU レジストリ値。Claude Code がそれを採用したとき）。**ハーネス観点**: `managedSourcesBehavior` が `first-wins` か `merge` かで実効設定が変わるため、**「配信した」と「効いた」の差分をフリート全体で検知できる唯一の手段**。MDM 配信漏れの機械的な検出に使える |
| `CLAUDE_CODE_BRIDGE_SESSION_ID` | **Claude Code が自動設定**。Remote Control 接続中のセッション ID をフックに渡す（v2.1.199 以降） |
| `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` | `1` で `CLAUDE_CODE_SUBAGENT_MODEL`（未設定ならメインの会話モデル）を、エージェント定義や呼び出し時のモデル指定を**無視して**全サブエージェント・チームメイト・ワークフローエージェントに強制適用する。組み込みの Explore / Plan の `model` フィールドも無視される。**ただし本変数のみを設定し `CLAUDE_CODE_SUBAGENT_MODEL` を設定しない場合、Explore は「Claude API では Opus 上限」を維持する**（両方設定したときのみ上限も上書きされる）。除外されるのは fork と `model: inherit` のサブエージェント実行スキルで、これらは常にメイン会話のモデルで動く。v2.1.257 以降 |
| `CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL` | Workflow ツールが起動する全ワークフローエージェントを 1 つのモデルで実行する。ワークフロー外のサブエージェントのモデルには影響しない（v2.1.296。※env-vars ページは巡回時点で未収載＝changelog 先行） |
| `TASK_MAX_OUTPUT_LENGTH` | **v2.1.277 で TaskOutput ツールとともに削除され no-op**。以前は**バックグラウンドタスク**の出力のうち `TaskOutput` ツールが保持する文字数（既定 32,000、最大 160,000）を設定していた。現在はタスクの出力ファイルを `Read` で読む方式 |
| `CLAUDE_CODE_DISABLE_CFC_PROMPT` | `1` で Claude in Chrome のブラウザツールは使えるまま、システムプロンプトの Chrome セクションと `/claude-in-chrome` バンドルスキルを省略する。Claude Code を埋め込むホスト向け |
| `CLAUDE_CODE_NONBLOCKING_STDOUT` | **v2.1.261 以降**。`1` でターミナル出力を2つ目のノンブロッキング FD 経由で書く。読み取りを止めたターミナル（一時停止した tmux control-mode ペイン、ストールした SSH 接続など）が Claude Code をセッション途中でフリーズさせるのを防ぐ。stdout がターミナルの場合の macOS / Linux / WSL で有効 |
| `CLAUDE_JOB_DIR` | **Claude Code が各バックグラウンドセッションに自動設定する**変数（`~/.claude/jobs/<id>`）。当該セッションが実行するシェルコマンドに継承される。スクラッチファイルは `$CLAUDE_JOB_DIR/tmp` に置く（Claude の `Write` / `Edit` はそこでは権限プロンプトを出さず、セッション削除時にディレクトリごと消える） |
| `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE` | `1` で Code Mode（実験的）を有効化（下記「7. Code Mode」参照）。シェルまたは user settings の `env` に設定する（**project / local 設定の `env` からは無視される**ためクローンしたリポジトリは有効化できない）。`0` を managed settings に置くと組織全体でブロックできる（managed からオンにはできない）。どこかに `0` があれば他所の `1` より優先 |
| `BETA_TRACING_ENDPOINT` | [詳細ベータトレーシング](https://code.claude.com/docs/en/monitoring-usage#traces-beta)の OTLP エンドポイント。`ENABLE_BETA_TRACING_DETAILED=1` と併用するとログ・トレースが構成済みエクスポータではなくこちらへ送られる。シェル・user 設定・managed 設定でのみ設定可（project / local 設定では無視） |
| `ENABLE_BETA_TRACING_DETAILED` | `1` かつ `BETA_TRACING_ENDPOINT` 設定時に詳細ベータトレーシングを有効化。内容を含むスパン属性と `claude_code.hook` スパンが追加される。インタラクティブ CLI セッションでは組織がベータの許可リストに入っている必要がある。project / local 設定では無視 |

| `CLAUDE_CODE_MAX_TOOL_USE_CONCURRENCY` | **v2.1.348+**。Claude の1返信から同時に走るツール呼び出し数の上限。未設定なら上限なし（v2.1.348 で、設定しても効いていなかった不具合も修正された）。並列ツール実行でレート制限・ローカルリソースを食い潰すハーネスの抑制に使える |
| `CLAUDE_CODE_RESTORE_CONFIG_FROM_BACKUP` | **v2.1.348+**。`1` で `claude -p` が破損した `~/.claude.json` を**最新の正常バックアップから復元して継続**する（従来は終了）。**バックアップ以降の変更は失われる**。**settings ファイルの `env` ブロックでは無視される**（シェル側で設定する必要がある）。無人実行の CI ハーネスで設定破損による停止を避けたい場合に |
| `CLAUDE_CODE_IMAGE_THUMBNAILS` | **v2.1.346+**（2026-12-17 巡回で env-vars 収載を確認）。Ghostty / Kitty の[フルスクリーン描画](https://code.claude.com/docs/en/fullscreen.md)で画像サムネイルを `0` で非表示、`1` で表示 |
| `CLAUDE_CODE_DISABLE_EARLY_KEY_GUARD` | mod のペインが端末を占有しているとき、その上に重なる質問プロンプトは入力が止まるまでほとんどのキーを無視する（スクリーンリーダーモードを除く）。`1` でこの待機を無効化。**プロジェクト / ローカル設定では無視される** |
| `CLAUDE_CODE_NEW_RENDERER` / `CLAUDE_CODE_NEW_PAINTER` / `CLAUDE_CODE_NEW_VIRTUAL_LIST` | 段階的ロールアウト中の新ターミナルレンダラ関連のオプトイン / アウト（それぞれ v2.1.326+ / v2.1.341+ / v2.1.341+）。表示崩れの切り分け用。ハーネス仕様には影響しないが、TUI 由来の不具合報告時の切り分け手段として把握しておく |
| `CLAUDE_GATEWAY_KEY_EXCHANGES` | Claude apps gateway ホストで、gateway が外部接続時に提示する TLS 鍵交換のコロン区切りリスト（優先順。例 `X25519MLKEM768:P-384:P-256:X25519`）。**いずれも受理しないサーバーは接続を拒否し、未知の名前を書くと gateway が起動しない** |

> 補足: `OTEL_LOG_TOOL_DETAILS=1` は v2.1.157 で `tool_decision` イベントに `tool_parameters`（bash コマンド、MCP/skill 名等）を追加する効果も併せ持つようになった。

> Workflow キーワードトリガー: v2.1.157 から `/config` の「Workflow keyword trigger」設定で、プロンプト中のトリガーキーワードがワークフロー要求を発動するかをユーザー設定できる。**v2.1.160 でトリガーキーワードが `workflow` → `ultracode` にリネーム**。

> 機能フラグ取得（feature flag fetching）: `DISABLE_GROWTHBOOK` / `DISABLE_TELEMETRY` / `DO_NOT_TRACK` / `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` のいずれかを設定するとオフになるほか、**Claude apps gateway 経由の接続では常にオフ**、**Bedrock / Claude Platform on AWS / Google Cloud Agent Platform / Microsoft Foundry でも既定でオフ**（Claude Code を埋め込むホストプラットフォームが `CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST` を設定した場合のみオン）。取得オフ時はフラグ制御下の機能が使えない。なお v2.1.246 で `/code-review` は Claude 自身の自律起動を含めこの制約から外れた。

> Claude 起草フィードバック（`SendFeedback`）も機能フラグ取得下の機能。`DISABLE_FEEDBACK_COMMAND=1` / `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`（非空値）でも一括で無効化される。

> インストール / アップグレード直後の初回セッション: フラグ取得が有効でも、フラグ制御下の機能が初回セッションでは欠けることがあり、通常は auto mode で始まるプランでも Manual モードで開始することがある（次回セッションからは正常）。新規インストール直後の非対話セッション（`claude -p` / Agent SDK / VS Code 拡張）は、開始権限モードの決定前にフラグを取得できる場合がある。

> **2026-12-18 巡回で新規収載した環境変数**
>
> | 変数名 | 用途 |
> |:--|:--|
> | `CLAUDE_CODE_WEB_SEARCH_MODEL` | ローカルセッションで WebSearch の検索実行と結果要約を担うモデル。エイリアス（`sonnet` 等）/ 完全なモデル ID / `inherit`（検索を要求したモデルと同じ）。`availableModels` でブロックされるモデルは無視される。**v2.1.349+**。検索を安価なモデルに逃がしてコストを抑えるハーネス設定が可能になった |
> | `CLAUDE_CODE_AUTO_BACKGROUND_TIMEOUT_MS` | メイン会話のフォアグラウンド Bash / PowerShell コマンドをバックグラウンドへ移すまでの ms（コマンド自身のタイムアウトより短い場合に適用）。既定は未設定、最小 `2000` |
> | `CLAUDE_CODE_MCP_TOOL_DISCOVERY` | `1` で、tool search / Code Mode が有効であることを `tools/list` リクエストの `_meta`（`com.anthropic/tool-search` / `com.anthropic/code-mode`）で MCP サーバーに伝える。`0` で省略（既定でも送られうる）。project / local 設定では無視される。v2.1.333+ |
> | `CLAUDE_CODE_DISABLE_NESTED_SESSION_ID` | セルフホストランナー環境で `1` にすると、セッション内から起動した `claude -p` が自前の ID / トランスクリプトではなく**親セッションの ID とトランスクリプト**を使う。v2.1.317+ |
> | `CLAUDE_CODE_SHOW_HIDDEN_CHARACTERS` | `1` で Claude の応答とコマンド出力中の不可視文字を `<U+200B>` のようなコードとして表示。v2.1.326+ |
> | `CLAUDE_CODE_DIM_BEHIND_DIALOGS` | フルスクリーン描画で `/model` 等のダイアログ背後の会話を暗くするかどうか（`0` で暗くしない、`1` で `CLAUDE_CODE_ACCESSIBILITY=1` でない限り暗くする）。v2.1.346+ |
> | `CLAUDE_CODE_GOOGLE_CREDENTIAL_HOSTS` | Google Cloud 資格情報ファイルで受理するホスト（Google 以外）をカンマ区切りで追加。自社のトークンサービスの場合のみ追加する。v2.1.341+ |
> | `CLAUDE_CODE_DISABLE_LOOPED_CROSS_CERT_DROP` | `1` で、相互に署名し合うクロス証明書をシステムストアから落とす挙動を停止（その証明書を必要とするプライベート CA 向け）。v2.1.316+ |
> | `ANTHROPIC_CONFIG_DIR` | Anthropic プロファイル / フェデレーション資格情報を置く Anthropic 設定ディレクトリのパスを上書き。**`CLAUDE_CONFIG_DIR` とは別物**なので混同しないこと |

完全な環境変数リファレンス: https://code.claude.com/docs/en/env-vars

---

## 7. Code Mode（実験的、2026-11-15 巡回で公式ページ公開を確認）

Claude がツール呼び出し（Bash / Read / Edit 等）を 1 件ずつ要求する代わりに、**複数のツール呼び出しを行う JavaScript を書き、Claude Code がそれをセッション内で実行する**実験的機能。1 つのコードで並列実行・結果の受け渡し・出力のフィルタリングができ、Claude が読むのは最後に返した部分だけになる。会話にはコードではなくツール呼び出し（diff 等）が表示され、コード自体は `Ctrl+O` のトランスクリプトビューアに折りたたみ **Code** 行として現れる。実験的機能のため任意のリリースで変更・削除され得る。

### 有効化と無効化

- 有効化: `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1`（シェル、または `~/.claude/settings.json` の `env`。project 設定からは無視される）。初回はセッション開始時に確認プロンプトが出て、承認すると再起動し `Code Mode (experimental) is on` がセッション冒頭に表示される
- 無効化: 変数を削除するか `0` に変更（片方に `0` があればもう片方の `1` より優先）
- 組織でのブロック: managed settings の `env` に `"CLAUDE_CODE_EXPERIMENTAL_CODE_MODE": "0"`（進行中のセッションは終了まで継続。managed からオンにはできない）

### 要件

- **バージョン**: v2.1.323 以降（release channel は不問）＋**ネイティブビルド**。Windows は Git for Windows 必須
- **アカウント**: Claude サブスクリプションまたは Console。**ゲートウェイ / Bedrock / Claude Platform on AWS / Google Cloud Agent Platform / Foundry / Claude Models on Google Cloud (Anthropic managed) では不可**（2026-11-18 巡回で最後の1つ追加）。HIPAA 構成・zero data retention の組織も不可
- **モデル**: Opus 5.5 / Sonnet 5.5 / Haiku 5.5 / Fable 5.2
- **サーフェス**: ターミナルの対話 `claude` セッションのみ（`-p` / Agent SDK / VS Code パネル / Desktop / クラウドセッション不可）
- 併用不可の設定: `apiKeyHelper`（`ANTHROPIC_AUTH_TOKEN` や `ANTHROPIC_CUSTOM_HEADERS` の認証ヘッダ含む）、OpenTelemetry エクスポート、機能フラグ取得を止める変数（`DISABLE_TELEMETRY` 等）、ツール呼び出しを検査する mod、`--restricted` / `REPL` を外した `--tools` / `REPL` の deny ルール。起動できなかった場合は `Code Mode (experimental) isn't available` の行と `/status` に理由が表示される
- **agent teams との併用は v2.1.326 から可能に**（それ以前は併用不可）: チームメイトは既定の in-process 表示モードで Code Mode 実行、split pane のチームメイトは Code Mode なしで開始（2026-11-18 巡回で反映）

### 制限

- Code Mode セッションのレジュームは「Code Mode オンのターミナル」でのみ可能（変数を保ったまま `--continue` / `--resume`。オフだと拒否される。逆にオフで開始したセッションは変数があってもオフのままレジューム）
- Remote Control / Claude in Chrome / computer use は使用不可。セッションの Desktop 移動・バックグラウンドセッション化・`/fork` のバックグラウンドコピーも不可
- 長時間コード: フォアグラウンドでは完了まで待ち 10 分で停止（権限プロンプト中の時間も含む）。auto / `bypassPermissions` モードで開始したセッションではバックグラウンド実行になり最大 2 時間、実行中も会話を継続できる

### 権限・フック

- コードが行う各ツール呼び出しは従来どおり `deny` / `ask` 権限ルールと `PreToolUse` フックを通る（ルールやマッチャーの変更は不要）
- **auto モードでは分類器が「ツール呼び出しごと」ではなくコード単位でレビュー**する。実行時に計算される値（検索結果から取ったパス等）は見えないため、確実に統制したい呼び出しにはルール / フックを維持する。その他の権限モードではコードはレビューなしで開始し、そのモードでプロンプトが出るツール呼び出しごとに確認される
- コード自体を検査するには、コードを実行するツール `REPL` にマッチする `PreToolUse` フックを書き `tool_input.code` を読む
- `PreToolUse` フックが起動不能 / タイムアウトで判定を返さないと、`onFailure` 未設定でも呼び出しが拒否される（`"onFailure": "continue"` で通せる）。バックグラウンド実行時は `UserPromptSubmit` の `command` / `http` / `mcp_tool` フックがコード出力にも走るため、`source: "poll_event"` の入力ではブロックしないようにする
- auto モードで実行中コードがある間に新しいコードが開始すると、先行コードは分類器レビューを失い、残りの呼び出しについてカウントダウン付きプロンプト（既定 2 分で自動ブロック）が出る

公式: https://code.claude.com/docs/en/code-mode

---

## 参考リンク

- 設定: https://code.claude.com/docs/en/settings
- メモリ: https://code.claude.com/docs/en/memory
- 環境変数: https://code.claude.com/docs/en/env-vars
- 権限: https://code.claude.com/docs/en/permissions
- サンドボックス: https://code.claude.com/docs/en/sandboxing
