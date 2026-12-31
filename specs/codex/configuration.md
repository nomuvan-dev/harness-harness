# OpenAI Codex CLI 設定仕様

最終更新: 2026-12-20（巡回更新。**一次情報 `config-file/config-reference.md`（157KB）と本ファイルのキー単位突合を初めて実施**し、**同リファレンスが列挙する 515 キー / トップレベル 103 ルートのうち、53 ルートが specs/codex/ 全体に一度も現れていない**ことを測定した（キー単位では 468 件が未収載）。**specs/codex 側は Claude 側ほど一次情報と照合されていない**という従来の推測が定量的に裏付けられた形。今回はそのうち**ハーネス設計に直結する 40 キー強を §1.4 として新規収載**（指示注入系 `developer_instructions` / `additional_developer_instructions` / `model_instructions_file` / `compact_prompt`、**自動レビュー `auto_review.*` と `guardian_policy_config` / `approvals_reviewer`**、コンパクション `model_auto_compact_token_limit*` / `model_post_turn_compact_threshold_percent`、**管理者による選択肢制限 `allowed_*` 群**、**メモリ `memories.*`**、**マーケットプレイス統制 `marketplaces.allowed_sources` / `restrict_to_allowed_sources`** 等）。残りは §1.4 末尾に未収載ルートの一覧として明示した。以下は 2026-12-19 巡回時の記録。）

前回: 2026-12-19（巡回更新。**`learn.chatgpt.com` 側の未追跡ページ 32 件を新規に巡回対象へ加え、Codex ハーネス設計の中核仕様を3点収載**: ①**§5.5 `.rules` ファイルと `prefix_rule()`** — Starlark による実行ポリシー（`allow` / `prompt` / `forbidden`、最も厳しい決定が勝つ、`match` / `not_match` のインラインテスト、`codex execpolicy check` での検証）。**最重要はシェルラッパーの扱い**で、プレーンな線形チェーン（`&&` / `||` / `;` / `|`）は個別コマンドに分割評価されるが、**リダイレクト・コマンド置換・変数代入・ワイルドカード・制御構文を含むと `bash -lc` 全体として判定され、個別コマンドの allow ルールが効かない**。従来「app-server README 待ち」としていた TODO をこれで決着、②**§5.6 権限モード**（Approve for me = Auto-review 行き / Ask for approval = 人が各要求をレビュー。CLI では `/permissions`。**モードの存在をハーネスが前提にしない**）、③**`SKILL.json` と `agents/openai.yaml` の優先関係の TODO を決着**（§6.5。公式スキルドキュメントは `SKILL.md` ＋ `agents/openai.yaml` のみを規定し `SKILL.json` に言及しない。`SKILL.json` は app-server リファレンス限定の経路なので、ハーネスが書く側として従うのは `agents/openai.yaml` のみ。以後再掲しない）。あわせて CLI 0.179.0（2026-12-17）で**サンドボックス外での再試行に別途承認が必要**・**読み取り専用制限が symlink 経由でも維持**（[changelog.md](changelog.md)）。以下は 2026-12-16 巡回時の記録。）

前回: 2026-12-16（巡回更新。**プラグイン同梱フックの2点を追補**（公式 hooks ドキュメント本文と突合）: ①**プラグイン更新で同梱スクリプトの中身が変われば、フック定義が同一でも再レビューが要求される**、②マニフェストの `hooks` エントリは `./` 始まりのパス / パス配列 / インライン hooks オブジェクト / その配列のいずれでもよく、**定義した場合は既定の `hooks/hooks.json` ではなくマニフェストのエントリが使われる**。Codex CLI の新安定版はなし（0.177.4 のまま）。以下は 2026-12-13 巡回時の記録。0.172.0〜0.177.3 を反映: **同期フックの `onFailure: block`（0.173.0）**、**Agent Plugins が `plugin.json` でフックを宣言可能に（0.175.0）**、**`features.daemon_updates = false` による管理者のデーモン更新ブロック（0.173.0）**、**`tui.max_conversation_width`（0.175.0）**、**`config_server.oauth` の自動発見（0.173.0）**、**connected app ツールごとの承認 reviewer（0.172.0）**、**`code_mode_host_grpc` の非推奨化（0.172.0）**、MCP 接続共有の既定化（0.173.0）。**破壊的: `-c` / `--config` の非推奨化（0.175.0）** は commands.md 参照）

**2026-12-26 巡回**: **§8.1.1 管理された worktree の実体**（`$CODEX_HOME/worktrees` / detached HEAD / `.worktreeinclude` / 15 個保持と自動削除 / ブランチ二重チェックアウト制限）と **§8.1.2 `[tui]` の未収載キー群**を新設。§8.1 に3回据え置かれていた検証観点のうち2点が決着し、**残るは submodule の初期化のみ**。

前回: 2026-09-24（巡回更新。0.156.0 の worktree サポートのデフォルト有効化と `friendly` / `pragmatic` personality 設定の非推奨明文化を反映）

---

## 1. config.toml

Codex CLI の設定は TOML 形式で管理される。複数レベルの設定ファイルがマージされ、より近いスコープが優先される。

### 1.1 設定ファイルの配置場所

| レベル | パス | 用途 |
|--------|------|------|
| システム | `/etc/codex/config.toml` | 全ユーザー共通（任意） |
| ユーザー | `~/.codex/config.toml` | 個人のデフォルト設定 |
| プロジェクト | `.codex/config.toml`（リポジトリルートから CWD まで複数可） | プロジェクト固有の設定（信頼済みプロジェクトのみ読み込み） |

### 1.2 設定の優先順位（高い順）

> **【2026-12-31 巡回で訂正。従来の記述は順序が逆転し、1層が欠落していた】** 従来この specs は「2. プロファイル値 → 3. プロジェクト設定」と書いていたが、**公式は逆で、プロジェクト設定がプロファイルファイルより強い**。`config-file/config-advanced.md` の Profiles 節が「**the profile file is a layer above your base user config and below project and CLI config**」と明記し、`config-basic.md` の優先順位リストも同じ順である。**`--profile` を渡せばプロジェクト設定を上書きできる、という読みは誤り**（`.codex/config.toml` を配るハーネスでは、プロファイルで安全側に寄せようとしても**プロジェクト設定に負ける**）。あわせて**クラウド管理 `config.toml` 既定値の層が丸ごと抜けていた**。

1. CLI フラグ / `--config` (`-c`) による上書き
2. **プロジェクト設定 `.codex/config.toml`**（プロジェクトルートから CWD に向かって辿り、**CWD に最も近いファイルが優先**。**信頼済みプロジェクトのみ**）
3. **プロファイルファイル**（`--profile <name>` で選択。実体は **`~/.codex/<name>.config.toml`**。§3.1 参照）
4. ユーザー設定（`~/.codex/config.toml`）
5. **クラウド管理 `config.toml` 既定値**（サインイン中のワークスペースに配信された場合。**2026-12-31 巡回で新規収載**）
6. システム設定（`/etc/codex/config.toml`）
7. ビルトインデフォルト

> **【2026-12-31 巡回で新規収載。`.codex/config.toml` を配るハーネスに直結】プロジェクトローカル設定では無視されるキーが 10 個ある**: `openai_base_url` / `chatgpt_base_url` / `apps_mcp_product_sku` / `model_provider` / `model_providers` / `notify` / `profile` / `profiles` / `experimental_realtime_ws_base_url` / `otel`。**書いても無視され、起動時に警告が出るだけ**（資格情報のリダイレクト、プロバイダ認証の変更、プロファイル選択、マシンローカルな通知／テレメトリコマンドの実行を、プロジェクト側から奪えないようにする設計）。**プロバイダ・通知・テレメトリはユーザーレベル `~/.codex/config.toml` に置き、プロファイルは `--profile` ＋ `~/.codex/<name>.config.toml` で選ぶこと。**
>
> **とくに `profiles` が無視対象である点は重要**: **プロファイルはプロジェクトスコープにできない**。§3.1 の注記とあわせて読むこと。
>
> なお**プロジェクト設定内の相対パス**（`model_instructions_file` 等）は、**その `config.toml` を含む `.codex/` フォルダ基準**で解決される。

### 1.3 主要キー一覧

#### コア設定

| キー | 型 | デフォルト | 説明 |
|------|------|-----------|------|
| `model` | string | 版により異なる（従来 `"o4-mini"`、**0.153.4 以降はバンドル既定が `GPT-6-Astra`**） | 使用する AI モデル。0.153.1 でカタログがバックポートされ API 経由で明示指定できるようになり、0.153.3 で Amazon Bedrock カタログ（Mantle / Runtime の global・US ルート）に追加、**0.153.4 でモデルピッカーに露出し、`model` を明示していない場合のバンドル既定モデルになった**。Fast ティアは「2x speed, increased usage」（0.153.2 で表示文言を 1.5x から修正）。**ハーネスで使用モデルを固定したい場合は `model` を明示すること**（未指定だと更新で既定が動く）。2026-09-22 発表の **GPT-6 Sol（`gpt-6-sol`。複雑なコーディング・エージェント向け）/ GPT-6 Luna（`gpt-6-luna`。大量処理タスク向け）** も `/model` や `codex --model` で選択可（ロールアウト・ワークスペース設定依存、Enterprise は管理者有効化必須） |
| `model_provider` | string | `"openai"` | モデルプロバイダー ID。組み込みプロバイダに **`amazon-bedrock-runtime`**（0.148.0+）が追加された（下記「Amazon Bedrock Runtime プロバイダ」参照） |
| `approval_policy` | string | `"on-request"` | 承認ポリシー（後述） |
| `sandbox_mode` | string | `"workspace-write"` | サンドボックスモード（後述） |
| `personality` | string | `"friendly"` | 応答スタイル。**`personality = "friendly"` と `personality = "pragmatic"` は 0.156.0 で非推奨**となり、応答スタイルを選択しなくなったことが明文化され、TUI からの personality 選択も削除された。**値は受理されるため起動は妨げないが、黙って無視される**（公式サンプルも "Legacy friendly and pragmatic values are accepted but no longer select a style"）。ハーネスでこのキーに依存した挙動を期待しないこと。**2026-12-31 巡回で注記を `key = "value"` の組の形に書き直した** — 従来は値だけをバッククォートで並べていたため `values` 機構から見えず、**その隙に `docs/codex-plan.md` と自身の `.codex/config.toml` に推奨が残り続けていた** |
| `service_tier` | string | - | パフォーマンス層（`flex` / `fast`） |
| `web_search` | string | `"cached"` | Web 検索動作（`disabled` / `cached` / **`indexed`** / `live`）。**2026-12-22 巡回で `indexed` を追加**（§1.4 の `allowed_web_search_modes` は4値を列挙しており、本行が3値のままで自リポジトリ内が矛盾していた）。**2026-12-27 巡回で各値の定義と既定の例外を収載**: `"cached"` は **OpenAI が維持する Web 結果インデックス**から返すモードで、**ライブページを取得しない**＝任意のライブコンテンツ由来のプロンプトインジェクションへの露出を減らす（ただし**Web 結果は untrusted として扱え**と公式が明記）。`"indexed"` は**検索インデックスがリクエストをゲートするときに限り**外部 Web アクセスを許す。`"live"` は無制限のライブ取得で **`--search` フラグと同義**。`"disabled"` はツール自体を外す。**【セキュリティ直結】`--yolo`（`--dangerously-bypass-approvals-and-sandbox`）など full access サンドボックス設定を使っている場合、既定は `"cached"` ではなく `"live"` になる** |
| `model_reasoning_effort` | string | `"high"` | 推論レベル（`minimal` 〜 `xhigh`。上位に `max` / `ultra` あり。0.149.0 で SDK からも `max` / `ultra` を選択可能に） |
| `model_reasoning_summary` | string | `"auto"` | 推論サマリー（`auto` / `concise` / `detailed` / `none`） |
| `log_dir` | string | - | ログ出力先ディレクトリ |
| `model_context_window` | integer | - | 利用可能なコンテキストトークン数 |
| `forced_login_method` | string | - | 認証方式の制限（ChatGPT / API） |
| `forced_chatgpt_workspace_id` | string | - | 特定ワークスペースへのログイン制限 |
| `cli_auth_credentials_store` | string | - | 認証情報ストア（`file` / OS keychain） |
| `default_permissions` | string | - | デフォルト権限プロファイル名 |
| `file_opener` | string | - | citation用URIスキーム（`vscode`, `cursor`, `windsurf` 等） |
| `check_for_update_on_startup` | bool | `true` | 起動時アップデートチェック |
| `allow_login_shell` | bool | `true` | ログインシェルセマンティクス許可 |

#### プロジェクトドキュメント設定

| キー | 型 | デフォルト | 説明 |
|------|------|-----------|------|
| `project_doc_max_bytes` | integer | `32768` | AGENTS.md の最大読み込みサイズ（バイト） |
| `project_doc_fallback_filenames` | array | - | フォールバックファイル名（例: `["TEAM_GUIDE.md", ".agents.md"]`） |
| `project_root_markers` | array | `[".git", ".hg"]` | プロジェクトルート検出マーカー |

#### 履歴設定

```toml
[history]
persistence = "default"   # "default" / "none"
max_bytes = 1048576       # 最大サイズ（バイト）、超過時は自動コンパクション
```

#### 機能フラグ

```toml
[features]
shell_snapshot = true                    # コマンド実行の高速化
guardian_approval = false                # ガーディアン（自動承認レビュー）の可否。**2027-01-01 巡回で訂正: 従来ここに書いていた `smart_approvals` は現行の公式本文 239 ページ全文に1件も存在しない死んだキー名**（`guardian` 自体は 10 ページで健在なので、概念ではなくキー名が変わった）。管理側で可否をピン留めする用途。関連: `[auto_review].policy` / `guardian_policy_config`（管理 Markdown。ローカルの `[auto_review].policy` より優先）/ `otel.log_guardian_assessments`（既定 `false`。**レビューの判断理由は機微情報を含みうるため既定で出さない**。1件 64 KiB 上限）
multi_agent = true                       # サブエージェント機能（0.168.0+ で明示設定に警告。無効化は `agents.enabled` へ移行）
tui_workspace = false                    # terminal workspace（0.168.0+ opt-in。メインチャット横のサイド会話。0.169.0 で複数サイドチャットタブ対応）
image_generation_animation = false       # アニメGIF生成・編集（0.168.0+ opt-in。フレーム数・タイミング制御）
unified_exec = true                      # PTY実行（stable、Windows除く）
undo = false                             # Undo 機能
# web_search = true                      # 【2026-12-27 巡回で訂正】非推奨のレガシートグル。現行キーはトップレベルの `web_search`（文字列。§1.1 参照）
skill_mcp_dependency_install = true      # スキル依存MCPサーバーの自動インストール（stable）
hooks = true                             # Hooks システム（0.124.0+ デフォルト有効。`features.codex_hooks` は非推奨エイリアス）
plugin_hooks = true                      # プラグインバンドル hooks（0.131.0+ デフォルト有効）
network_proxy = false                    # ネットワークプロキシ（0.131.0+ 段階的ロールアウト）。**`[network_proxy]` テーブル自体に9設定がある。§5.9 参照（2026-12-28 巡回で収載）**
daemon_updates = true                    # デーモン更新の許可（0.173.0+、2026-12-13 巡回で反映）。**managed `requirements.toml` またはローカル MDM ポリシーで `false` にすると、スケジュール更新・手動更新の双方がブロックされる**（管理者がバージョンを固定したい場合に使う）
code_mode_host_grpc = true               # **0.172.0 で非推奨**（2026-12-13 巡回で反映）。Code Mode が全ホスト接続に gRPC を使うようになったため設定不要

[features.context_management]
experimental_mode = false                # 実験的コンテキスト管理（0.153.0+、既定無効）
```

> `features.context_management.experimental_mode`（0.153.0+）: 有効化すると **トークンバジェット方式のコンテキスト管理・history notes・`new_context` ツール**が使えるようになる。対象は **Codex バックエンドを使う ChatGPT Plus / Pro / Pro Lite セッションのうち適格なもの**に限られ、**API キーセッション・カスタムプロバイダ・一時的な structured thread は対象外**。長時間セッションのコンテキスト運用を検証するハーネスでは試す価値があるが、既定無効かつ対象限定のため常用前提にはしないこと。

> 0.131.0+: 設定スキーマ外フィールドは **strict config parsing** により拒否される。旧来 unknown フィールドが警告だった挙動から変更されている点に注意。

#### ツール有効化（`[tools]`）

```toml
[tools]
update_plan.enabled = true   # プランニングツール。0.152.0 で既定 false に変更されたため明示有効化が必要
```

> **0.152.0 の破壊的既定変更**: プランニングツール（`update_plan`）が既定で無効になった。プラン提示を前提にした AGENTS.md の運用ルールやハーネスは、`tools.update_plan.enabled = true` を設定するか、プラン非依存の記述へ改めること。


#### Agent 管理

```toml
[agents]
enabled = true               # サブエージェントツールの有効/無効（0.168.0+ はこちらが正。`features.multi_agent` の明示設定は警告が出る）
max_threads = 6              # 最大同時エージェントスレッド数
max_depth = 3                # エージェントネスト最大深度

[agents.code-reviewer]
description = "コードレビュー担当"   # ロールガイダンス
```

#### UI 設定

```toml
[tui]
theme = "monokai"            # シンタックスハイライトテーマ
animations = true            # ターミナルアニメーション
notifications = true         # 通知の有効化
status_line = ["model", "context", "git"]  # フッターステータスライン項目
auto_recap = false           # 自動リキャップを無効化（0.153.0+。手動 `/recap` は引き続き使える）
disable_paste_burst = true   # ペーストバースト検出の無効化（0.153.0 でトップレベル設定から `[tui]` 配下へ移動。旧トップレベルキーもフォールバックとして有効）
notification_method = "osc777"  # ターミナル通知方式（0.168.0+。承認通知は長いコマンドプレビュー付きでターミナル入力とネットワークアクセス要求を区別）
max_conversation_width = 120    # **0.175.0 で追加**（2026-12-13 巡回で反映）。広い端末で会話とプロンプトボックスの幅を制限する
status_line_align = "spread"    # **0.173.0 で追加**（2026-12-13 巡回で反映）。カスタムステータスラインの項目を左 / 中央 / 右寄せ、または端末幅へ均等配置
```

#### 承認粒度（Granular Approval）

```toml
[approval_policy]
granular.sandbox_approval = true        # サンドボックスエスカレーション表示
granular.rules = true                   # execpolicy プロンプトトリガー承認
granular.mcp_elicitations = true        # MCP elicitation プロンプト表示
granular.request_permissions = true     # request_permissions ツール承認
granular.skill_approval = true          # スキルスクリプト承認
```

#### Windows 固有設定（2026-12-29 巡回で全面改訂。一次情報は `windows/windows-sandbox.md`）

**Windows のサンドボックス実装は3つあり、推奨は従来 specs に無かった `mxc`**（従来この節は `elevated` / `unelevated` の2値しか載せておらず、`elevated` を「推奨」と書いていた）。

```toml
[features]
prefer_mxc = true          # 対応デバイス・ポリシーなら MXC を使う（非対応なら従来の選択・セットアップにフォールバック）

[windows]
sandbox = "elevated"       # レガシーのフォールバック指定。"elevated" / "unelevated" / "mxc"（明示選択）
```

| 実装 | 位置づけ | ハーネス設計上の含意 |
|:--|:--|:--|
| `mxc` | **対応デバイスでの推奨**。ネイティブのプロセス分離を使い、**管理者承認のセットアップ・追加 Windows アカウント・ローカルファイアウォール規則が不要** | **Microsoft Execution Containers が要る**: Windows 11 **24H2（build 26100.9278）/ 25H2（build 26200.9278）以降**。非対応／ポリシー禁止の環境で `windows.sandbox = "mxc"` を明示すると**失敗する** |
| `elevated` | MXC が使えない／無効化されているときの**優先レガシー**。管理者承認のセットアップが必要（専用の低権限サンドボックスユーザー・ファイアウォール規則・ローカルポリシー変更）。コマンド自体は管理者権限なしで走る | 管理端末ではセットアップ手順自体がブロックされることがある |
| `unelevated` | 管理者承認が組織ポリシーで取れないときの**二次フォールバック**。現在のユーザー由来の制限トークン＋ACL 境界、ファイアウォールではなく環境レベルのオフライン制御 | **【重要】ネットワーク分離が `elevated` より弱く、かつ「読み取り拒否パス」（deny-read）に非対応**。**deny-read を安全の担保にしているハーネスは、`unelevated` に落ちた Windows 端末では担保がまるごと消える** |

- **MXC 対応確認は1コマンドで試せる**（0.162.0+。保存済みの選択を変えずに検証できる）:
  `codex -c windows.sandbox=mxc sandbox --include-managed-config --permission-profile :workspace -- cmd.exe /d /c echo MXC_OK`（`MXC_OK` と終了コード `0` が期待値）
- **MXC の互換上の注意**: ①managed ネットワークは実質 `allow_local_binding = true` を要し、**ホストの loopback 上のサービスへの双方向接続を許す**（プロキシのドメイン規則は効くが、プロキシ側の追加のプライベートネットワーク宛先チェックは外れる）、②**フォアグラウンドのコマンドが終わると残りの子プロセスも停止する**（**デタッチした開発サーバーに依存するワークフローは要検証**）
- **deny-read グロブの評価タイミング（MXC / `elevated` 共通。Linux / WSL と同じ）**: **各サンドボックスプロセスの起動時点でマッチしたファイル**が対象。**後から作られたファイルは、その実行中プロセスからは読める**。長時間動くシェル・スクリプト・ウォッチャー・開発サーバーは**自分の寿命の間ずっと起動時スナップショットを持ち続ける**（Codex セッション全体ではない）
- **組織側の強制**（`requirements.toml`）: `[windows] allow_mxc = false` で MXC を自動選択・明示選択ともに禁止。`[windows] allowed_sandbox_implementations = ["elevated"]` で `unelevated` へのフォールバックを禁止（**`mxc` は制限しない**。両レガシーを許すなら両方列挙し、未選択時は `elevated` が優先される）。`features.prefer_mxc = true` は既定配布・要件強制のどちらでも配れるが、**いずれもレガシーフォールバックは許す**
- **Windows バージョン前提**: Windows 11 が推奨。**Windows 10 は best effort で 1809 以降が実質必要**（ConPTY 等のモダンコンソール対応に依存）。`winget` が使える前提
- ネイティブ Windows サンドボックスを既定とし、**Linux ネイティブのツールチェーンが要る／既に WSL2 に寄っている／ネイティブ実装が要件を満たさない場合に WSL** を選ぶ（公式の指針）

#### 0.140〜0.144 の注目デフォルト変更・設定関連機能（2026-06〜07）

- **MCP tool search がデフォルト化（0.142.2 / 0.143.0）**: 対応モデルでは MCP ツールが tool search 経由でオンデマンド発見される（旧モデル・プロバイダとの互換性は維持）
- **リモートプラグインがデフォルト有効化（0.143.0）**: npm マーケットプレースソース、リモート/ローカルバージョン表示付きカタログ
- **システムプロキシ対応（0.142.1 / 0.142.2 / 0.143.0）**: 認証・Responses API トラフィックが macOS / Windows のシステムプロキシ（PAC / WPAD 含む）を経由可能（`respect_system_proxy`）
- **rollout token budgets（0.142.0）**: エージェントスレッド横断のトークン予算を設定可能。残量リマインダーと枯渇時のターン中断
- **multi-agent delegation の3段階制御（0.142.0）**: app-server クライアントがスレッド/ターン単位で disabled / explicit-request-only / proactive を設定
- **writes app-approval mode（0.144.0）**: 宣言済み read-only アクションは許可し書き込みのみ承認を求めるアプリ承認モード
- **【2026-12-24 巡回で収載 → 2026-12-25 巡回で撤回】`workspace-write` セッションが自動承認レビューを既定にする（CLI には当てはまらない）**: 0.180.0 の changelog に「Eligible `workspace-write` sessions now default to automatic approval review」（#68884）とあるのを、**前回は CLI の既定挙動の変更として収載し、「`-s workspace-write` で回している既存の非対話ハーネスは承認の通り方が変わりうる」と警告まで書いた。これは誤りだったので撤回する。** 公式本文は**2ページとも CLI の既定が手動レビューのままであると明言**している — `config-file/config-reference.md` の `approvals_reviewer` の説明は「**The CLI uses `user` unless configuration or policy overrides it. On desktop, Codex defaults to `auto_review`**」、`sandboxing/auto-review.md` も「**The CLI asks you to review requests unless your configuration or a managed policy selects another reviewer**」。**つまり #68884 が変えたのはデスクトップ（ChatGPT アプリ）側の既定であって、CLI の既定ではない。** CLI で自動レビューを使うには従来どおり `approvals_reviewer = "auto_review"` を**明示**し、かつ `approval_policy = "on-request"` 等の対話的承認ポリシー（または granular ポリシー）が要る（`approval_policy = "never"` では承認要求自体が送られないので自動レビューも働かない）。**既存の非対話ハーネスに影響はない。**

  > **教訓（Phase 0.5 の射程を広げる必要がある）**: 前回は同じ行に「`sandboxing/auto-review.md` 本文は逆のことを書いており changelog と真正面から食い違っている（次回要確認）」と**自分で疑義を書き添えたうえで、警告の側を本文として採用していた**。公式本文2ページが一致していて changelog 1行だけが食い違うなら、**本文を採るべきだった**。また、この誤りは Phase 0.5 の `recent` で **`OK` と判定された** — `approvals_reviewer` という識別子は本文に存在するからである。**`recent` の照合は「識別子がまだ本文にあるか」しか見ておらず、「主張の向きが反転していないか」は見ていない。** 識別子の生存確認は撤回検出の下限であって上限ではない。**自分で「要確認」と書いた行は、識別子照合が `OK` でも必ず本文を読み直すこと。**
- **【2026-12-24 巡回で収載。0.180.0 / changelog 先行】長時間 MCP タスクの追跡と進捗表示**: Codex が**タスクを返す MCP ツール呼び出し**（long-running task）を完了まで追跡し、**TUI と `codex exec` の双方でライブ進捗を表示**するようになった（#68372, #68972）。app-server クライアントが進捗更新を受け取る方法も changelog 上はドキュメント化されたとされるが、**`app-server.md` 本文は今回バイト単位で変化していない**（サイト未反映）。**Claude Code の MCP events（サーバー発のイベント購読、v2.1.345+ public beta）とは別の機構**で、こちらは「自分が呼んだツールの進捗」であってサーバー発の購読チャネルではない。`mapping/` の対応表はこの区別を保つこと
- **【2026-12-24 巡回で収載。0.180.0】Linux サンドボックスのシンボリックリンク / バインドマウント越え修正**: Linux サンドボックスの権限適用が**シンボリックリンクとバインドマウントを跨いでも効く**ように修正され、**並行するサンドボックス実行が使用中のマウントポイントを削除する問題**も修正された（#68890, #68907）。0.179.0 で macOS 側（#68036）に入った同種の穴塞ぎが Linux にも及んだ形で、**`allowRead` 制限をシンボリックリンクで迂回できた構成は 0.180.0 未満では塞がっていない**
- **【2026-12-24 巡回で収載。0.180.0】managed settings の host feature policy**: **ホスト権限が機能のリリース段階（release stage）から分離**され、**managed settings と機能リストで host feature policy が強制される**ようになった（#68404, #68422, #68431, #68436）。**設定レイヤーのマージ前にポリシーが適用される**ため、`--enable` / `--disable` やプロファイルで実験的機能を有効化するハーネスは、**管理下の組織では設定の重ね合わせ以前に弾かれうる**。キー名は changelog に記載なし＝次回確認 → **2026-12-26 巡回でも本文にキー名は未収載**（`config-file/config-reference.md` に `feature_policy` / `host_feature` / `release_stage` のいずれを含むキーも存在せず、あるのは `features.*` の個別トグル群のみ。`enterprise/managed-configuration.md` 側は未突合＝次回はそちらを当たること）→ **2026-12-30 巡回で決着（3回据え置きの終了）。機構は `config.toml` のキーではなく `requirements.toml` の `[features]` テーブルだった**: 一次は `enterprise/managed-configuration.md` の **Pin feature flags** 節で、Global の `requirements.toml`（または対応するローカル requirements ソース）に次のように書く。

  ```toml
  [features]
  hooks = true
  unified_exec = false
  # サーフェス別の無効化
  browser_use = false
  browser_use_full_cdp_access = false
  browser_use_external = false
  in_app_browser = false
  in_app_updates = false
  computer_use = false
  ```

  - **ランタイム機能のキーは `config.toml` の `[features]` テーブルの正準キーをそのまま使う**
  - **【ハーネス設計に直結】ローカルランタイムは認識済みの機能をこのピンに合わせて正規化し、`config.toml` やプロファイルファイルへの矛盾する書き込みを拒否する**（＝ changelog の「設定レイヤーのマージ前にポリシーが適用される」の実体。`--enable` / `--disable` やプロファイルでの実験的機能の有効化は、管理下では**書き込み自体が拒否される**）
  - **`unified_exec = false` を managed で与えてもコマンド実行自体は残るが、再開可能プロセスと `write_stdin` ツールが無効になる**。**この機能はユーザー設定で無効化し直せない**
  - GUI 側（**Global > Requirements > Desktop feature availability**）で設定できるのは **In-app browser / Browser use / External browser use / Computer use** の **Force off** と、**Full CDP access** の **Block user opt-in** のみ。それ以外の機能フラグは **Edit as TOML** から書く
  - **機能を「許可」しても、製品・プラットフォーム・ロールアウト上の可用性までは上書きしない**

  > **なぜ3回も据え置かれたか（手順上の反省）**: 2026-12-26 の探索は **`config-file/config-reference.md` に `feature_policy` / `host_feature` / `release_stage` を `grep` して 0 件**だったことを根拠に「本文未収載」と記録した。**綴りもページの役割も間違っていなかったが、機構が別のファイル形式（`requirements.toml`）に属していた**ため、`config.toml` のキー表を何度引いても当たらなかった。**2026-12-26 の「0 件のときはそのページが本当にその種類の情報を持つかを疑う」の3例目で、今回は「設定ファイルそのものが別物」という形だった。** しかも**当時の自分が「次回は `enterprise/managed-configuration.md` を当たれ」と正しく書き残していた**。**当初この据え置きを「`excluded` の `learn.chatgpt.com/docs/enterprise/*` に吸収されて巡回対象外だったせい」と書いたが、これは誤りで、2026-12-30 巡回中に自分で撤回した**——同ページは **2026-12-22 から `url-metadata.json` に追跡済み**で（`status: unchanged` / `reconciled: false`）、**`targets` は毎回これを Phase 2 対象として挙げていた**。つまり**機構は正しく指差していたのに、未突合の在庫（60 件）を消化しなかっただけ**である。**「仕組みが悪かった」という筋書きの方が、「挙がっていたのに読まなかった」より先に思い浮かんだ**点が、この回で最も警戒すべき傾向だった。（誤りに気づけたのは、この回に追加した `promises` 検査の出力が「宛先が巡回対象外 1 件」と**少なすぎた**ため、2026-12-21 の「比率が振り切れたら自分の判定コードを読む」に従って追跡状況を直接確かめたから。**検算の習慣が、自分に都合のよい診断を否定した**）→ **2026-12-20 の「未突合は誤りを抱えている可能性が高いページの在庫」が、これで4回連続で成立した**
- **MCP 対話型認証の標準化（0.144.0）**: MCP ツールが実験的オプトインなしに対話的な認証を要求可能
- **認証情報の暗号化ローカル保存（0.140.0）**: CLI / MCP OAuth 認証情報の暗号化保存、managed Amazon Bedrock APIキー認証
- **Ultra reasoning 選択時の警告（0.144.0）**: multi-agent 並列度が高い場合に使用量急増を警告
- **SDK の config オーバーライド（0.149.0）**: SDK から CLI の config オーバーライドをそのまま渡せるようになり、推論努力度 `max` / `ultra` も選択可能
- **スキルカタログのトークンバジェット（0.149.0）**: スキル一覧がコンテキストを圧迫しないよう、カタログのトークンバジェットを設定可能

> 公式ドキュメント: [Config Basics](https://developers.openai.com/codex/config-basic) / [Config Reference](https://developers.openai.com/codex/config-reference) / [Sample Config](https://developers.openai.com/codex/config-sample)

---

#### TUI キーバインド（`tui.keymap`）

`tui.keymap.<context>.<action>` で TUI アクションのショートカットを再バインドできる。
サポートされるコンテキスト: `global` / `chat` / `composer` / `editor` / `vim_normal` / `vim_operator` / `vim_text_object` / `pager` / `list` / `approval`。
composer の一部アクションは `tui.keymap.global` のバインドにフォールバックし、コンテキスト固有のバインドが優先される。

- `tui.keymap.<context>.<action> = []` でそのコンテキストのアクションをアンバインド
- キー名は `ctrl-a` / `shift-enter` / `page-down` / `minus` のような正規化文字列
- **0.150.0**: 権限モードをサイクルするアクションにショートカットをバインドできるようになった。Vim モードでは `.` が直前の編集の繰り返しに対応

---

#### Amazon Bedrock Runtime プロバイダ（0.148.0+）

`model_provider = "amazon-bedrock-runtime"` で、リージョン別 `bedrock-runtime` の OpenAI 互換エンドポイントを組み込みプロバイダとして利用できる。

- 認証はベアラートークンを維持しつつ、エンドポイント固有の SigV4 サービス設定を使用
- AWS プロファイル / リージョン / トランスポートはプロバイダ単位で上書き可能
- GPT-5.6 は **global 版**と **US クロスリージョン版**を提供。フォールバックおよびバックグラウンドタスクは global ルーティングを優先
- 当プロバイダでは **Web 検索は非対応**（`web_search` 設定に関わらず送信されない）

> 0.147.0 で入った Bedrock 向けのキャッシュ済み Web 検索・リモート会話コンパクションは、managed Bedrock APIキー認証（0.140.0）経路の話であり、本組み込みプロバイダとは別枠。

---


### 1.4 一次リファレンスとの突合で判明した未収載キー（2026-12-20 巡回で新規収載）

一次情報は `https://learn.chatgpt.com/docs/config-file/config-reference.md`（`<ConfigTable>` JSX ブロックに 515 キーを列挙）。
以下はそのうち**ハーネス設計に直結するもの**。`requirements.toml`（管理者が配る要件ファイル）由来のキーは「管理」と注記した。

#### 1.4.1 指示の注入・置換（ハーネスの中核）

| キー | 型 | 説明 |
|------|-----|------|
| `developer_instructions` | string | セッションに注入する**追加の developer instructions**。Claude 側の「追加指示」に相当 |
| `additional_developer_instructions` | string | **管理**。別個の developer メッセージとして追加される管理者指示。**コンテキストマーカー込みで推定 10,000 トークンを超えると Codex は拒否する**（上限あり。長大な組織ポリシーは分割か外部ファイル参照にする） |
| `model_instructions_file` | string (path) | **`AGENTS.md` の代わりに、組み込み指示そのものを置き換えるファイル**。**`AGENTS.md` 階層を前提にしたハーネスはこのキーが設定されていると土台ごと変わる**ため、配布時は未設定であることを確認する |
| `compact_prompt` | string | 履歴コンパクション用プロンプトのインライン上書き |
| `experimental_compact_prompt_file` | string (path) | 同上をファイルから読む（experimental） |

> **ハーネス観点**: Claude Code の `CLAUDE.md` ＋ `rules` に相当する層が、Codex では **`AGENTS.md`（§2）／ `developer_instructions` ／ `model_instructions_file`** の3経路に分かれている。`model_instructions_file` だけは**置換**なので、他2つと性質が違う。

#### 1.4.2 自動レビュー（`auto_review`）と承認レビュアー

| キー | 型 | 説明 |
|------|-----|------|
| `auto_review` | table | **管理**。自動レビュー要件 |
| `auto_review.policy` | string | 既定の Auto-review ポリシーを置き換える Markdown テキスト。**管理 `guardian_policy_config` が優先**。空値は無視 |
| `auto_review.ignore_rules` | array\<string\> | **指定モデルについて実行ポリシーの `allow` プレフィックスルールを無視する**完全モデル slug 配列。**プロバイダ名前空間まで含めた完全一致が必要**（`required_on_models` と違い名前空間省略形は不可）。**deny ルールとネットワークルールは引き続き効く** |
| `auto_review.required_on_models` | array\<string\> | 自動レビューを必須にするモデル slug。**プロバイダ名前空間は省く**こと・空文字と前後空白は不可。複数の要件ソースのリストは合成される |
| `approvals_reviewer` | `user` \| `auto_review` | `on-request` / granular ポリシー下で**誰が対象リクエストをレビューするか**。**CLI の既定は `user`**、**デスクトップの既定は `auto_review`**（設定やワークスペースの承認ポリシーがなければ）。**このキーはサンドボックスを変えない** |
| `allowed_approvals_reviewers` | array\<string\> | **管理**。`approvals_reviewer` に許す値 |

> **【2026-12-31 巡回で新規収載。Auto-review が実際に走る条件は3つあり、1つでも欠けると黙って素通りする】** `cyber-safety/recommended-configuration.md` が明示している。
>
> 1. **`approval_policy = "on-request"` のような対話的承認ポリシーを使う**
> 2. **`approvals_reviewer = "auto_review"` を設定する**
> 3. **強制可能なサンドボックス境界か権限プロファイル境界を保つ**
>
> **Auto-review は「承認を要するアクション」しか評価しない。** したがって **`approval_policy = "never"` や Full Access では、機微なアクションが承認要求なしに進みうる**。とくに **Full Access は Auto-review が依存しているサンドボックス境界そのものを取り除く**ため、「Auto-review を入れたから安全」という設計は Full Access 下では成り立たない。**サイバーセキュリティ用途では `:danger-full-access` と `--yolo` を避けること**が公式の推奨。
>
> **【さらに見落としやすい】ネットワーク allowlist に載っている宛先へのリクエストは、ネットワーク境界の内側に留まるため Auto-review を自動では起動しない。** allowlist 済みの宛先であっても機微なコマンドをレビューさせたいなら、`~/.codex/rules/` に**明示的なコマンドルール**を置く必要がある（§5.5）。
>
> ```python
> prefix_rule(
>     pattern = ["curl"],
>     decision = "prompt",
>     justification = "Review requests to the approved cybersecurity target.",
> )
> ```
>
> **ルール追加後は Codex の再起動が必要**。MCP ツール個別には `approval_mode = "prompt"` も使える。**人の判断を要するアクションは、Auto-review を通したうえでなお明示的な人間の承認が要る。**
| `guardian_policy_config` | string | **管理**。既定の Auto-review ポリシーを置き換える Markdown。**ローカルの `[auto_review].policy` に優先する** |

> **ハーネス観点（重要）**: **Codex には「承認をユーザーではなく自動レビュアーに委ねる」という層が設定キーとして存在する**。Claude Code の auto モード（サーバー側分類器）と役割が似るが、**Codex 側はポリシー本文を Markdown で差し替えられる**点が大きく違う（`auto_review.policy` / `guardian_policy_config`）。無人運用ハーネスを Codex で組む場合、`approvals_reviewer = "auto_review"` ＋ ポリシー Markdown が中心的な設計手段になる。

#### 1.4.3 コンパクション

| キー | 型 | 説明 |
|------|-----|------|
| `model_auto_compact_token_limit` | number | 自動コンパクションを発火させるトークン閾値（未設定ならモデル既定） |
| `model_auto_compact_token_limit_scope` | `total` \| `body_after_prefix` | 閾値を**アクティブコンテキスト全体**（`total`、既定）で数えるか、**持ち越されたコンパクションウィンドウ接頭辞より後の増分だけ**（`body_after_prefix`）で数えるか |
| `model_post_turn_compact_threshold_percent` | integer (0–100) | **最終応答の後**に、アクティブコンテキストが使用可能ウィンドウのこの割合に達していたらコンパクションする。省略または `0` でターン終端コンパクション無効。通常の自動コンパクション上限は引き続き適用 |
| `tool_output_token_limit` | number | 個々のツール / 関数出力を履歴に保存する際のトークン予算 |

#### 1.4.4 管理者による選択肢の制限（`allowed_*` 群。すべて**管理**）

| キー | 型 | 説明 |
|------|-----|------|
| `allowed_approval_policies` | array\<string\> | 許可する承認ポリシー（`on-request` / `never` / `granular` 等）。**`untrusted` を含めると「untrusted プロジェクト由来のより厳しいポリシー」を許可できる**（`approval_policy` で直接選ぶことはできない） |
| `allowed_sandbox_modes` | array\<string\> | `sandbox_mode` に許す値 |
| `allowed_permission_profiles` | table\<boolean\> | **許可する権限プロファイルの完全なリスト**。`true` のものだけ許可され、**省略または `false` のものは拒否される（将来のバージョンで追加されるプロファイルも含む）**。要件ソース合成時はプロファイル名で突き合わせる |
| `allowed_login_methods` | array\<string\> | `chatgpt` / `api` のいずれかまたは両方。省略ならログイン方法を制限しない。設定するなら最低1つ必要。`api` は Amazon Bedrock を含む API 認証を許可。**ローカルの system requirements ファイルまたは macOS MDM 経由のみ。クラウド管理値は無視される** |
| `allowed_web_search_modes` | array\<string\> | `web_search` に許す値（`disabled` / `cached` / `indexed` / `live`）。**`disabled` は常に許可**され、空リストは実質 `disabled` のみ許可 |
| `tools.web_search` | boolean \| object | **2026-12-27 巡回で新規収載**。Web 検索ツールの任意設定。オブジェクト形式では `context_size`（`low`/`medium`/`high`）・`allowed_domains`（検索ドメインの絞り込み）・`location`（`country` / `region` / `city` / `timezone` の概算ユーザー位置）を指定できる。**`allowed_domains` は検索結果のフィルタであって、サンドボックス化コマンドのネットワークドメイン規則とは別物**であり、**コネクタや MCP サーバーを制限しない**（公式が明記） |
| `features.web_search` | boolean | **2026-12-27 巡回で新規収載。非推奨のレガシートグル**。公式リファレンスは「Deprecated legacy toggle; prefer the top-level `web_search` setting.」と明記。**ハーネス保守の要点**: 既存の `config.toml` が `[features] web_search = true/false` を持っている場合、**トップレベルの `web_search` 文字列へ移行する** |
| `features.web_search_cached` | boolean | **2026-12-27 巡回で新規収載。非推奨のレガシートグル**。**トップレベル `web_search` が未設定のときに限り**、`true` が `web_search = "cached"` にマップされる |
| `features.web_search_request` | boolean | **2026-12-27 巡回で新規収載。非推奨のレガシートグル**。**トップレベル `web_search` が未設定のときに限り**、`true` が `web_search = "live"` にマップされる |


> **【2026-12-27 巡回で新規収載。権限設計の前提】権限プロファイルとネットワークプロキシは MCP サーバーに届かない**（公式 `permissions` 本文）:
>
> - **権限プロファイルが支配するのは「自マシンで動くサンドボックス化コマンド」のみ**。**コネクタ・MCP サーバー・ブラウザ / Computer Use のサーフェス・Codex cloud の環境設定・承認済みエスカレーションは、それぞれ独自の制御を使う**
> - **ネットワークプロキシはサンドボックス内のローカルコマンドの通信しかフィルタしない**。**ローカル / リモートどちらの MCP サーバーも自前のプロセス / トランスポートを使うため、プロファイルのドメイン allowlist が適用されない** → 統制は **`mcp_servers` 設定と管理側のサーバー allowlist** で行う
> - 同節は **`tools.web_search.allowed_domains` が「検索結果のフィルタであってコマンドのネットワークアクセスではない」**ことも明記している
> - **書き込み可能なプロファイルの注意点**も明文化: スクリプト / ビルドステップ / パッケージマネージャのフック / シェル起動ファイル / 共有ディレクトリへの書き込みは、**後続のツールやユーザーが元のサンドボックス文脈の外でそれを実行しうる**ため機微として扱う
> - **ローカルサービス**: ネットワークプロキシが有効な間はローカル / プライベートネットワーク宛が既定でブロックされる。`localhost` / プライベート IP / Unix ソケットの allowlist 化や **`allow_local_binding = true`** は、明示的にローカルサービスへの口を開ける
>
> **これは Claude Code 側とまったく同じ構造の穴**で、両者の対比は [mapping/shared-concepts.md](../../mapping/shared-concepts.md) §4 を参照。| `allowed_chatgpt_workspaces` | array\<string\> | ChatGPT ログイン（Codex アクセストークン含む）を列挙したワークスペース ID に限定。**空リストで ChatGPT ログインを無効化**（許可されていれば API 認証は残る）。ローカル requirements または macOS MDM 経由のみ |
| `remote_sandbox_config` | array\<table\> | ホスト別のサンドボックス要件。`hostname_patterns` が解決後のホスト名にマッチした**最初のエントリ**が、そのソースのトップレベル `allowed_sandbox_modes` を上書きする。**現状オーバーライドできるのはサンドボックスモードのみ** |
| `enforce_residency` | string | Codex サービストラフィックに対応データレジデンシーを強制。**現状受け付ける値は `us` のみ** |

> **ハーネス観点**: **`allowed_permission_profiles` は「省略＝拒否」セマンティクス**なので、将来の Codex が新しい権限プロファイルを足しても自動では許可されない。これは Claude Code の `permissions.allow`（マージ方式）とは逆の設計で、**管理側がホワイトリストを明示的に更新し続ける前提**になっている。

#### 1.4.5 メモリ（`memories.*`）

| キー | 型 | 説明 |
|------|-----|------|
| `memories.use_memories` | boolean | `false` で**既存メモリを以後のセッションに注入しない**。既定 `true` |
| `memories.generate_memories` | boolean | `false` で**新規スレッドをメモリ生成の入力として保存しない**。既定 `true` |
| `memories.version` | `v1` \| `v2` | ローカルメモリストアの選択。メモリ有効時、**新規ホームでは `v2`、`$CODEX_HOME/memories/` が既存なら `v1`** が既定。`dual_write = false` を明示すると既定は `v1` のまま |
| `memories.disable_on_external_context` | boolean | `true` で、**MCP ツール呼び出し・Web 検索・ツール検索など外部コンテキストを使ったスレッドをメモリ生成から除外**する。既定 `false`。旧名 `memories.no_memories_if_mcp_or_web_search` |

その他: `memories.consolidation_model` / `consolidation_service_tier` / `extract_model` / `dual_write` / `max_raw_memories_for_consolidation` / `max_rollout_age_days` / `max_rollouts_per_startup` / `max_unused_days` / `min_rate_limit_remaining_percent` / `min_rollout_idle_hours`。

> **ハーネス観点**: Claude Code のオートメモリ（`MEMORY.md`）が **v2.1.348 で「厳守すべき指示としては提示されない」** に変わったのと対照的に、Codex 側は**メモリ生成そのものを設定で細かく制御する**方向。**外部コンテキストを使ったセッションを除外する `disable_on_external_context` は、MCP 多用ハーネスでメモリ汚染を防ぐ実用的なスイッチ**。

#### 1.4.6 マーケットプレイス統制（プラグイン配布）

| キー | 型 | 説明 |
|------|-----|------|
| `marketplaces.restrict_to_allowed_sources` | boolean | `true` で、**マーケットプレイスの追加・プラグインインストール・リフレッシュ・ランタイムロードのすべてで、設定済みマーケットプレイスソースが `allowed_sources` にマッチすることを要求**する。**OpenAI キュレーションの Git カタログ（API キー用カタログ含む）もこの allowlist に合致する必要がある**。バンドル済みプラグインとリモートインストールされたワークスペースプラグインは、このキュレーション Git ソースポリシーとは別扱い |
| `marketplaces.allowed_sources` | table | 管理者が付けたルール名をキーとする許可マーケットプレイスソース。**異なる名前は要件レイヤーをまたいで累積**し、同じ名前の下のフィールドは通常のレイヤー優先順位に従う。各エントリは `host_pattern` / `path` / `ref` / `source` / `url` を持つ |
| `marketplaces.<name>.source` / `.source_type` / `.ref` / `.sparse_paths` | - | マーケットプレイス定義本体 |

> **ハーネス観点**: harness-harness のようにハーネスをプラグインとして配る運用では、**受け手の組織が `restrict_to_allowed_sources = true` を設定していると `allowed_sources` に自分のソースを登録してもらわない限りロードすらされない**。Claude Code 側の `pluginRedirects`（managed）と並ぶ、配布側が意識すべき統制キー。

#### 1.4.7 その他のハーネス関連キー

| キー | 型 | 説明 |
|------|-----|------|
| `plan_mode_reasoning_effort` | string | **プランモード専用の reasoning effort 上書き**。未設定ならプランモード組み込みのプリセット既定 |
| `review_model` | string | **`/review` が使うモデルの上書き**（既定は現在のセッションモデル） |
| `model_verbosity` | `low`/`medium`/`high` | GPT-5 Responses API の verbosity 上書き |
| `hide_agent_reasoning` | boolean | **TUI と `codex exec` の両方**で reasoning イベントを抑止 |
| `show_raw_agent_reasoning` | boolean | モデルが出す場合に生の reasoning を表示 |
| `notify` | array\<string\> | **通知時に起動されるコマンド**。Codex から JSON ペイロードを受け取る（ハーネスから通知連携を組む入口） |
| `background_terminal_max_timeout` | number (ms) | 空の `write_stdin` ポーリングの最大ポーリング窓。既定 `300000`（5分）。**旧キー `background_terminal_timeout` の置き換え** |
| `thread_unload_delay_secs` | integer | app server が購読者のいない非アクティブスレッドをアンロードするまでの秒数。`0` で条件成立次第アンロード。既定 `60` |
| `mcp_optional_startup_grace_ms` | integer (ms) | 初期ツールカタログ構築時に**オプショナル MCP サーバーを待つ共通の待ち時間**。既定 `1000`。`0` にすると各サーバーの `startup_timeout_sec` を待つ |
| `mcp_oauth_credentials_store` | `auto`/`file`/`keyring` | MCP OAuth 資格情報の保存先 |
| `oss_provider` | `lmstudio` \| `ollama` | `--oss` 実行時の既定ローカルプロバイダ（未設定なら都度プロンプト） |
| `sqlite_home` | string (path) | **管理**。Codex が SQLite ベースのランタイム状態を置くディレクトリを強制 |
| `allow_symlinked_codex_home` | boolean | macOS で、`$CODEX_HOME` 配下の書き込み可能サンドボックスルートがシンボリックリンクを辿ることを許可。**起動時に実行ホストの `$CODEX_HOME/config.toml` からのみ読む**。有効化は「そのディレクトリ外のターゲット」「コマンド間で変わるターゲット」を信頼することを意味する。**追加の書き込みルートは与えない**。既定 `false` |
| `allow_remote_control` / `allow_appshots` / `allow_browser_and_computer_use` | boolean | **管理**。`false` でそれぞれ Remote Control / Appshots / （Browser Use と Computer Use の両方）を無効化。**`true` や省略は機能を有効化するわけではない**（残りの機能・ポリシー・承認チェックは引き続き適用） |
| `suppress_unstable_features_warning` | boolean | 開発中の feature flag 有効時に出る警告を抑止 |
| `experimental_use_unified_exec_tool` | boolean | unified exec を有効化する**旧名**。`[features].unified_exec` または `codex --enable unified_exec` を使うこと |

#### 1.4.8 モデルプロバイダ（`model_providers.*`。2026-12-21 巡回で新規収載）

前回の最優先 TODO。**エンタープライズのプロバイダ / LLM ゲートウェイ構成に直結する 35 キー**。`openai` / `ollama` / `lmstudio` の**3 ID は予約済みで上書き不可**。

**接続とモデル探索**

| キー | 型 | 説明 |
|:--|:--|:--|
| `model_providers.<id>.name` | string | 表示名 |
| `model_providers.<id>.base_url` | string | API ベース URL |
| `model_providers.<id>.model_catalog_url` | string | Codex ネイティブのモデルカタログの完全 URL。**`base_url` とスキーム / ホスト / ポートが一致する場合は既存のゲートウェイ OAuth 資格情報で取得できる**。省略でプロバイダ既定のモデル探索 |
| `model_providers.<id>.wire_api` | `responses` | **`responses` のみサポート**（既定）。かつての `chat` 系は選べない |

**認証（4 方式が排他）**

| キー | 型 | 説明 |
|:--|:--|:--|
| `model_providers.<id>.env_key` | string | API キーを供給する環境変数名（**推奨**） |
| `model_providers.<id>.env_key_instructions` | string | キー設定手順の案内文 |
| `model_providers.<id>.experimental_bearer_token` | string | ベアラトークン直書き（**非推奨**。`env_key` を使う） |
| `model_providers.<id>.requires_openai_auth` | boolean | OpenAI 認証を使う（既定 `false`） |
| `model_providers.<id>.auth` | table | **コマンドでベアラトークンを得る方式**。`env_key` / `experimental_bearer_token` / `requires_openai_auth` との併用不可 |
| `model_providers.<id>.auth.command` | string | トークンを **stdout に印字する**実行ファイル |
| `model_providers.<id>.auth.args` | array\<string> | 引数 |
| `model_providers.<id>.auth.timeout_ms` | number | 実行タイムアウト（既定 `5000`） |
| `model_providers.<id>.auth.refresh_interval_ms` | number | 先回り更新間隔（既定 `300000`）。**`0` で認証リトライ後のみ更新** |
| `model_providers.<id>.auth.cwd` | string (path) | 作業ディレクトリ |

> **Claude Code の `apiKeyHelper` に相当する機構**。Claude 側は `apiKeyHelper` 単体だが、Codex は `command` / `args` / `cwd` / タイムアウト / 更新間隔まで分離して指定する。信頼フォルダのファイルがコマンドを実行しうる点（Claude 側 §4.4 の警告）は Codex の `auth.command` にも同じく当てはまる。

**ゲートウェイ OAuth（ブラウザなし環境を含む）**

| キー | 型 | 説明 |
|:--|:--|:--|
| `model_providers.<id>.gateway_oauth.device_authorization_url` | string | **SSH 越し / ブラウザのない端末**からゲートウェイにサインインするデバイス認可エンドポイント |
| `model_providers.<id>.gateway_oauth.credential_export` | table | **コマンドを資格情報ソースにする**。`command`（アクセストークンを1つ印字）＋任意の `args` / `timeout_ms`（既定 `30000`）。この表を使うときは OAuth クライアント ID / エンドポイント設定を省く |
| `model_providers.<id>.gateway_oauth.openai_delivery` | table | （一次リファレンスに説明文なし） |

**トランスポートとリトライ**

| キー | 型 | 既定 | 説明 |
|:--|:--|:--|:--|
| `model_providers.<id>.query_params` | map\<string,string> | — | リクエストに付けるクエリパラメータ |
| `model_providers.<id>.http_headers` | map\<string,string> | — | 静的 HTTP ヘッダ |
| `model_providers.<id>.env_http_headers` | map\<string,string> | — | **環境変数から値を埋める** HTTP ヘッダ（存在するものだけ） |
| `model_providers.<id>.request_max_retries` | number | `4` | HTTP リクエストのリトライ回数 |
| `model_providers.<id>.stream_max_retries` | number | `5` | SSE ストリーム中断のリトライ回数 |
| `model_providers.<id>.stream_idle_timeout_ms` | number | `300000` | SSE アイドルタイムアウト |
| `model_providers.<id>.supports_websockets` | boolean | — | Responses API の WebSocket トランスポート対応 |

**ケイパビリティ宣言**

| キー | 型 | 説明 |
|:--|:--|:--|
| `model_providers.<id>.capabilities.external_web_access` | boolean | **プロバイダのホスト型 Web 検索が実ウェブに出られるか**。省略でプロバイダ既定。モデル / ターン設定がさらに制限しうる |
| `model_providers.<id>.capabilities.remote_compaction` | `unsupported` \| `v2` | **コンパクションのプロトコル**。`unsupported` はローカルコンパクション、`v2` は Responses 経由でコンパクショントリガを送る |
| `model_providers.<id>.supports_standalone_web_search` | boolean | 独立 Web 検索エンドポイント対応の宣言（既定 `false`）。**同検索は開発中で既定オフ。プロバイダ対応の宣言だけでは有効にならない** |

**組み込みプロバイダ固有**

| キー | 説明 |
|:--|:--|
| `model_providers.gcp.base_url` | Vertex AI エンドポイントの上書き。省略時は project ID と location から組み立てる |
| `model_providers.gcp.project_id` | **`GOOGLE_CLOUD_PROJECT` より優先** |
| `model_providers.gcp.location` | **`GOOGLE_CLOUD_LOCATION` より優先**。既定 `global` |
| `model_providers.gcp.credential_file` | ADC ファイルの絶対パス。**`GOOGLE_APPLICATION_CREDENTIALS` を上書きするのはプロバイダの認証コマンドに対してのみ** |
| `model_providers.amazon-bedrock.aws.profile` | 組み込み `amazon-bedrock` プロバイダが使う AWS プロファイル名 |
| `model_providers.amazon-bedrock.aws.region` | 同リージョン |

> **管理設定側の `model_providers` はマージされない（重要）**: 管理（managed）側の `model_providers` も同じフィールドを取るが、**同一 ID のエントリはユーザー定義の該当プロバイダを「完全に置き換える」**（フィールド単位のマージをしない）。別 ID のプロバイダはそのまま残る。**管理側で1フィールドだけ上書きするつもりで書くと、ユーザー側の `base_url` や認証設定が丸ごと消える。**

#### 1.4.9 未収載のまま残っているトップレベルルート（次回以降の対象）

一次リファレンスのトップレベル 103 ルートのうち、本節の収載後も specs/codex/ に記述がないもの:

`allow_local` / `analytics` / `application`（`.network.*` / `.storage.*`）/ `browser_use`（約20サブキー）/ `chatgpt_base_url` / `computer_use`（約15サブキー）/ `desktop.custom_file_handlers` / `in_app_browser` / `model_catalog_json` / `notice.*` / `openai_base_url` / `tool_suggest` / `unsafe_enforce_sqlite_journal_mode`

**優先度の判断**: `model_providers.*` は **2026-12-21 巡回で §1.4.8 として収載済み**。`browser_use` / `computer_use` は**ハーネスが Codex にブラウザ・デスクトップ操作をさせる設計を採る場合にのみ必要**なので、採用時に深掘りする。`application` / `desktop` / `in_app_browser` / `notice` / `analytics` は**デスクトップアプリ UI 寄りでハーネス設計には効かない**と判断（この判断自体をここに記録し、以後 TODO に積み直さない）。

### 1.5 サブエージェント（カスタムエージェント）— 2026-12-22 巡回で新規収載

一次情報: `https://learn.chatgpt.com/docs/agent-configuration/subagents.md`

> **この節は `mapping/` の誤りを3件訂正するために起こした。** 従来 `mapping/claude-to-codex.md` は「カスタムサブエージェント (`.claude/agents/`) → **対応なし**（代替: AGENTS.md に役割別セクション）」「サブエージェントのモデル指定 → **対応なし**（Codex はセッション全体で単一モデル）」と書いていたが、**いずれも誤り**。Codex には**スタンドアロン TOML ファイルによるカスタムエージェント機構があり、エージェントごとにモデルと推論努力度を指定できる**。

#### 1.5.1 組み込みエージェント

| 名前 | 役割 |
|:--|:--|
| `default` | 汎用フォールバック |
| `worker` | 実装・修正に特化した実行型 |
| `explorer` | 読み取り中心のコードベース探索型 |

**カスタムエージェントの `name` が組み込みと一致する場合、カスタム側が優先する**（`explorer` を自前の定義で差し替えられる）。

#### 1.5.2 配置場所

| パス | スコープ | Claude 相当 |
|:--|:--|:--|
| `~/.codex/agents/*.toml` | 個人 | `~/.claude/agents/*.md` |
| `.codex/agents/*.toml` | プロジェクト | `.claude/agents/*.md` |

1ファイル1エージェント。**Codex はファイル名ではなく `name` フィールドでエージェントを識別する**（ファイル名を `name` に合わせるのは慣例にすぎない）。

#### 1.5.3 カスタムエージェントファイルのスキーマ

| フィールド | 型 | 必須 | 用途 |
|:--|:--|:--:|:--|
| `name` | string | **必須** | spawn / 参照時の名前 |
| `description` | string | **必須** | どんなときに使うかの人間向け説明 |
| `developer_instructions` | string | **必須** | エージェントの振る舞いを定義する中核指示 |
| `model` / `model_reasoning_effort` / `model_reasoning_summary` / `model_verbosity` | string | 任意 | モデル挙動のカスタマイズ |

**能力の削減**（`false` を設定して無効化できるキー）: `features.shell_tool` / `features.apps` / `features.plugins` / `features.memories` / `features.request_permissions_tool`。スキルは `skills.config` で個別に、バンドルスキルは `skills.bundled.enabled = false` で無効化。`skills.include_instructions = false` で自動挿入されるスキル指示ブロックを省略できる。**管理側（managed）の要件は引き続き適用される。**

> **（最重要の落とし穴）カスタムエージェントファイルでは上書きできない設定がある**: **`sandbox_mode` / `approval_policy` / `model_provider` / `mcp_servers` をカスタムエージェントファイルに書いても親セッションの設定を上書きしない**。サービスティアもルートセッションの設定に従う。**MCP サーバーは親セッション側で設定しないとエージェントから使えない。**
>
> つまり **Codex のカスタムエージェントは「読み取り専用サンドボックスで動くレビュー専用エージェント」を作れない**。公式も「カスタムエージェントの指示で編集を避けるよう頼むことはできるが、**別個の読み取り専用サンドボックスは作られない**」と明記している。**Claude の `.claude/agents/` が `tools` でツール面を絞れるのとはここが決定的に異なる**（Claude 側の `tools: Read, Grep` 相当の隔離は Codex では**親セッションの `sandbox_mode` でしか実現できない**）。

#### 1.5.4 モデルと推論努力度の解決順

カスタムエージェントファイルに `model` / `model_reasoning_effort` があれば**ファイルの値が最優先**。ファイルを適用する前に、Codex は各設定を次の順に解決する:

1. 明示的な spawn 時の値
2. 対応する `[agents]` の既定値
3. 親エージェントの値

- **どちらも設定しなければ、サブエージェントは親のモデルと推論努力度を継承する。**
- 明示 spawn 値または `[agents]` 既定が**モデルだけ**を選び努力度を伴わない場合、**そのモデルの既定努力度**が使われる。
- **ファイルが `model` だけを設定した場合、それ以前に解決済みの努力度が保持される**。選んだモデルがその努力度に対応していない／別の値にしたいなら、ファイルに `model_reasoning_effort` も書くこと。

#### 1.5.5 `[agents]` グローバル設定

| キー | 型 | 既定 | 用途 |
|:--|:--|:--|:--|
| `agents.enabled` | boolean | `true` | マルチエージェントツールの有効 / 無効。**`false` で無効化**（旧 `features.multi_agent` の明示設定は 0.168.0+ で警告） |
| `agents.max_concurrent_threads_per_session` | number | Codex が選択 | **同時に開けるスポーン済みエージェントスレッド数の上限**（プライマリは除く）。**旧名 `agents.max_threads` もレガシーエイリアスとして引き続き使える** |
| `agents.default_subagent_model` | string | — | スポーンされるエージェントの既定モデル |
| `agents.default_subagent_reasoning_effort` | string | — | スポーンされるエージェントの既定推論努力度 |
| `agents.interrupt_message` | boolean | `true` | エージェントのターンが中断されたときに**モデルから見えるメッセージを記録**する。`false` でエージェントのコンテキストから省く |

明示的な spawn 値は `default_subagent_model` / `default_subagent_reasoning_effort` を上書きする。

#### 1.5.6 オーケストレーションと承認

- オーケストレーション（スポーン・追加指示のルーティング・結果待ち・スレッドクローズ）は **ChatGPT / Codex 側が行う**。**多数のエージェントが走っているとき、Codex は要求された結果が全部揃うまで待ってから統合レスポンスを返す**
- ローカル Codex（app / CLI / IDE）は**直接の要求、またはプロジェクト / スキルの指示があったとき**にエージェントをスポーンする（Web の Ultra のみ、並列作業が有用なときに**自発的に委譲**する）
- CLI での管理は **`/subagents`** でアクティブなエージェントスレッドを切り替え・確認する。停止・ステアリング・完了スレッドのクローズは **Codex に直接頼む**
- **承認**: サブエージェントは**親ターンの現在のサンドボックス / 承認設定を継承する**（`/permissions` や `--yolo` による変更も含む）。**対話 CLI では、メインスレッドを見ている最中に非アクティブなエージェントスレッドから承認要求が浮上しうる**。承認オーバーレイには発生元スレッドのラベルが出て、**`o` でそのスレッドを開いてから**承認・拒否・回答できる
- **非対話フロー、または新規の承認を提示できない実行では、新しい承認を要する操作は失敗し、Codex はエラーを親ワークフローに返す**。**ハーネス観点**: `codex exec` で複数エージェントを使う設計は、**親セッション側で必要な権限を事前に全部開けておかないと、サブエージェントが承認待ちで失敗する**

---

## 2. AGENTS.md

Codex CLI に対するカスタム指示を Markdown 形式で記述するファイル。

### 2.1 3レベル階層と検索順序

1. **グローバルスコープ**（`~/.codex/`）
   - `AGENTS.override.md` → `AGENTS.md` の順に検索
2. **プロジェクトスコープ**（Git ルート → CWD まで各ディレクトリ）
   - 各ディレクトリで `AGENTS.override.md` → `AGENTS.md` → フォールバックファイル名の順に検索
3. **マージ順序**: ルートから CWD に向かって連結。より近いファイルが先の指示を上書き

### 2.2 override の動作

- 同一ディレクトリでは `AGENTS.override.md` が `AGENTS.md` より優先
- ネストされた override はより広いスコープのルールを置換
- グローバル override はグローバルベースファイルを完全に抑制
- `CODEX_HOME` 環境変数でホームディレクトリをリダイレクト可能

### 2.3 サイズ制限

- **デフォルト最大サイズ**: 32 KiB（`project_doc_max_bytes` で変更可能）
- 上限に達した時点でファイルの追加読み込みを停止
- **1ディレクトリにつき最大1ファイル**
- 空ファイルは自動スキップ

### 2.4 無効化

```bash
codex --no-project-doc "タスク"
# または
CODEX_DISABLE_PROJECT_DOC=1 codex "タスク"
```

### 2.5 確認コマンド

```bash
# 現在読み込まれている指示を確認
codex --ask-for-approval never "現在の指示をまとめてください"

# サブディレクトリで有効なファイルを確認
codex --cd subdir --ask-for-approval never "有効な指示ファイルを表示"
```

> 公式ドキュメント: [AGENTS.md Guide](https://developers.openai.com/codex/guides/agents-md)

---

## 3. プロファイル

名前付きの設定セットを定義し、ワークフローに応じて切り替え可能。

### 3.1 定義方法（**2026-12-31 巡回で全面訂正。従来の記法は 0.134.0 で読まれなくなっている**）

> **【この specs 自身が 10 行先の §3.3 と矛盾していた】**: §3.3 には以前から「legacy `[profiles]` テーブル（v1）は 0.134.0 で plumbing が撤去され、設定すると拒否される」と**正しく書かれていた**のに、**その直前の §3.1「定義方法」は `[profiles.default]` ＋ `profile = "default"` を現役の書き方として提示し続けていた**。2026-12-28 巡回の「片方は但し書き、他方は推奨」と同じ形が、**同一ファイルの隣接する2節**で起きていた。

**現行の書き方は「プロファイル1つにつき TOML ファイル1つ」**。`--profile <name>` を渡すと、Codex は `~/.codex/config.toml` を読んだうえに **`~/.codex/<name>.config.toml`** を重ねる。**プロファイルファイル内のキーはトップレベルに書く**（`[profiles.<name>]` の下にネストしない）。プロファイル名に使えるのは英数字・ハイフン・アンダースコア。

```toml
# ~/.codex/deep-review.config.toml  ← ファイル名がそのままプロファイル名
model = "gpt-6.1-sol"
model_reasoning_effort = "medium"
approval_policy = "on-request"
```

```bash
codex --profile deep-review
codex exec --profile deep-review "review this change"
```

**0.134.0 以降で廃止されたもの**:

- **`[profiles.<name>]` テーブル** — `--profile` はもう読まない。移行は「`~/.codex/<name>.config.toml` に中身を移し、`config.toml` から該当テーブルを削除する」
- **トップレベルの `profile = "<name>"` セレクタ** — サポートされない

> **【ハーネス設計上の罠。本リポジトリ自身が踏んでいた】`[profiles.*]` は書いても *エラーにならず黙って無視される*ことがある**: 本リポジトリの `.codex/config.toml` は `[profiles.safe]` / `[profiles.author]` / `[profiles.review]` / `[profiles.ci]` の4テーブルを持っていたが、**0.134.0 以降これらは一切読まれない**。結果、`codex --profile safe` / `--profile review` は**ベース設定（`sandbox_mode = "workspace-write"`）のまま動き、意図した read-only にならなかった**。**「読み取り専用のつもりのプロファイルが書き込み可能で動く」という、沈黙する権限昇格**である（2026-12-31 巡回で検出・修正）。
>
> **さらに `profiles` は §1.2 のプロジェクトローカル無視キーにも含まれる**ため、**プロジェクトの `.codex/config.toml` にプロファイルを定義することは、記法を新しくしても原理的にできない**。プロファイルはユーザーレベル（`~/.codex/<name>.config.toml`）の仕組みであり、**ハーネスがリポジトリに同梱して配れるものではない**。プロジェクト単位で権限を固定したいなら**権限プロファイル（§5.3）か `.rules`（§5.5）を使う**こと。
>
> **2026-12-28 巡回との関係**: 前回は `[profiles.review]` の `approval_policy = "untrusted"` という**値**を廃止対応として直したが、**そのテーブル自体が無視されている**ことには気づかなかった。`values` 機構は「廃止された値が推奨文脈に残っていないか」を見るが、**「そのキーを書く場所ごと無効になっていないか」は見ない**。

### 3.3 profile-v2（レイヤー化プロファイル, 0.131.0+ / 0.134.0 で `--profile` に統一）

複数の TOML ファイルを重ね合わせて適用するレイヤー化プロファイル。

**0.134.0 以降**: `--profile <name>` がプライマリプロファイルセレクタとして CLI / TUI permissions / sandbox / mcp / app-server 全体で正式採用。`codex sandbox --profile`、`codex mcp --profile` も指定可能。legacy `[profiles]` テーブル（v1）は migration guidance 付きで拒否される。

> **【2026-12-31 巡回で訂正】`~/.codex/profiles.d/` と数値プレフィックスによる重ね順制御、および `--profile-v2` フラグは、現行の公式本文に1件も存在しない。** 追跡中の 239 ページ全文（`codex-manual.md` の全ページ連結版を含む）に対して `grep` したところ **`profiles.d` と `profile-v2` はいずれも 0 件**で、一方 `profile-name.config.toml` は `config-advanced.md` / `config-basic.md` / `config-reference.md` / `codex-manual.md` の**4ページで一致した**（偽の 0 を疑うための対照実験。2026-12-26 巡回の「0 件のときは同じ語をそのホストの全本文に引き直す」に従った）。
>
> **現行の重ね合わせは「ユーザー設定 `~/.codex/config.toml` の上にプロファイルファイル1枚」の2層だけ**で、`profiles.d/` のような多段ディレクトリ機構はない（0.131.0〜0.133.0 の移行期の形が、統合後も specs に残っていたものと見られる）。**ディレクトリに複数ファイルを置いて順に重ねる前提のハーネスは成立しない。**

- 0.131.0〜0.133.0 では `--profile-v2 <name>` フラグだったが、0.134.0 で `--profile` に統合（**現行本文に `--profile-v2` の記載はない**）
- 旧来の `[profiles]` テーブル（v1）は 0.134.0 で plumbing が撤去され、設定すると拒否される（§3.1 の注記を参照。**本リポジトリ自身が4テーブル残していた**）
- 主用途: チーム共有プロファイル（ベース）+ 個人オーバーレイ（チューニング）の階層管理

### 3.2 使用方法

```bash
codex --profile fast "コードをリファクタリングして"
codex -p autonomous "テストを全部実行して修正して"
```

---

## 4. 環境変数

> **【2026-12-28 巡回で全面改訂】一次情報は `config-file/environment-variables.md`**: このページは「**Codex が直接読む、安定した公開環境変数**」だけを列挙し、**内部開発用・テスト用の変数は意図的に載せない**と明言している。従来この §4 に書いていた一覧は一次情報との突合を経ておらず、下記 4.4 のとおり**公式一覧に存在しない項目を4件抱えていた**。

### 4.1 認証・ネットワーク

| 環境変数 | 読む主体 | 説明 |
|----------|---------|------|
| `CODEX_API_KEY` | exec / review / TypeScript SDK / リモート exec-server | **非対話 Codex プロセスに API キーを渡す**。公式は「**リポジトリ側が管理するコードを動かすときはジョブ全体ではなく実行単位（inline）で渡せ**」と明記 — ハーネスの CI 設定で `env:` にジョブ全体で置かない |
| `CODEX_ACCESS_TOKEN` | CLI / app-server / 信頼された自動化 | ChatGPT・Codex のアクセストークン。**永続ログインにするなら `codex login --with-access-token` にパイプする** |
| `OPENAI_FEDERATION_RULE_ID` | ワークロード ID | そのワークロード向けに構成されたフェデレーションルールを選択 |
| `OPENAI_IDENTITY_TOKEN_FILE` | ワークロード ID | 現在の OIDC トークン / SPIFFE JWT-SVID を含むファイルの**絶対パス** |
| `OPENAI_WORKLOAD_IDENTITY_CONTEXT` | ワークロード ID | 監査帰属用の JSON 識別子（任意）。**認証・認可には影響しない** |
| `CODEX_CA_CERTIFICATE` | HTTPS / login / WebSocket クライアント | PEM の CA バンドルを指す。**企業の TLS 傍受・プライベートルート証明書環境向け**。**`SSL_CERT_FILE` より優先される** |
| `SSL_CERT_FILE` | 同上 | `CODEX_CA_CERTIFICATE` 未設定時のフォールバック |

> **プロバイダー別の API キー名は固定の環境変数ではない**（2026-12-28 巡回で訂正）。従来この表に並べていた `GEMINI_API_KEY` / `GROQ_API_KEY` 等は、**`model_providers.<id>.env_key` でハーネス側が名前を決める**もので、Codex が名前を固定して読む変数ではない（§3 のモデルプロバイダー設定を参照）。公式本文は `AZURE_OPENAI_API_KEY` / `OPENROUTER_API_KEY` / `OPENAI_API_KEY` を**設定例の中で**使うが、環境変数リファレンスには載せていない。

### 4.2 ホーム・状態の位置

| 環境変数 | 既定 | 説明 |
|----------|------|------|
| `CODEX_HOME` | `~/.codex` | 設定・認証・ログ・セッション・スキル・standalone パッケージメタデータの**ルート**。CLI / IDE 拡張 / app-server / インストーラが読む。**設定するならそのディレクトリが事前に存在していなければならない**（2026-12-28 巡回で新規収載。ハーネスのセットアップスクリプトは `mkdir -p` を先に入れること） |
| `CODEX_SQLITE_HOME` | `CODEX_HOME` | SQLite ベースの状態の置き場所。**設定キー `sqlite_home` のほうが優先される**。相対パスは**カレントディレクトリ**から解決される |

### 4.2.1 インストーラ変数（2026-12-28 巡回で新規収載）

`https://chatgpt.com/codex/install.sh` / `install.ps1` の standalone インストールスクリプトだけが読む。

| 環境変数 | 既定 | 説明 |
|----------|------|------|
| `CODEX_NON_INTERACTIVE` | `false` | `1` / `true` / `yes` でインストーラのプロンプトを飛ばす。**プロンプトは既定値で応答される**ため、公式は「スクリプト化したインストール・更新向けであって、初回セットアップ向けではない」と注記 |
| `CODEX_INSTALL_DIR` | macOS/Linux `~/.local/bin`、Windows `%LOCALAPPDATA%\Programs\OpenAI\Codex\bin` | `codex` コマンドの設置先。**standalone パッケージキャッシュは `CODEX_HOME/packages/standalone` のまま動かない** |

### 4.2.2 診断（2026-12-28 巡回で新規収載）

| 環境変数 | 説明 |
|----------|------|
| `RUST_LOG` | Rust のログフィルタと詳細度。`error` / `warn` / `info` / `debug` / `trace` のほか `codex_core=debug,codex_tui=debug` のような**ターゲット指定フィルタ**も受ける。**`codex exec` は既定で `error` 出力**で、より詳細にするには明示設定が要る |

> **プレーンテキストの `codex-tui.log` はオプトイン**（2026-12-28 巡回で収載）: 対話 CLI は既定では診断を**上限付きのローカルストア**に記録し、プレーンテキストのログファイルは作らない。トラブルシュートでファイルが要るときは `log_dir` を明示する（例: `RUST_LOG=debug codex -c log_dir=./.codex-log` → `tail -F ./.codex-log/codex-tui.log`）。**非対話の `codex exec` は TUI ログファイルを別に書かず、メッセージをインラインに出す**。

### 4.4 公式一覧に存在しない従来記載（2026-12-28 巡回で要注意扱いに格下げ）

以下は従来この specs が「動作制御」として断定していたが、**今回 `learn.chatgpt.com/docs/**.md` の全本文に対して引き直しても1件も当たらなかった**（2026-12-26 巡回で確立した「0 件はホスト全本文に引き直す」手順を適用）。

| 従来の記載 | 今回の確認結果 |
|-----------|--------------|
| `CODEX_DISABLE_PROJECT_DOC`（`1` で AGENTS.md 無効化） | **公式本文に字面なし**。AGENTS.md の無効化は `--ignore-user-config` や `[projects]` 側の設定で行う |
| `CODEX_QUIET_MODE`（パイプライン向けサイレント） | **公式本文に字面なし**。非対話の静音化は `codex exec` の既定（`RUST_LOG` が `error`）と `--json` が担う |
| `DEBUG`（`true` で詳細ログ） | **公式本文に字面なし**。詳細ログの公式口は `RUST_LOG` |
| `GEMINI_API_KEY` / `GROQ_API_KEY` | **公式本文に字面なし**（§4.1 の注記参照） |

> **「公式一覧にない」＝「バイナリが読まない」ではない。** 環境変数リファレンス自身が「内部開発用・テスト用の変数は載せない」と断っているため、これらが今も動く可能性は残る。**しかし公式が安定した公開インターフェースとして保証していない以上、ハーネスはこれらに依存してはならない。** この格下げは「削除された」という主張ではなく、**依存禁止の表明**である（2026-12-23 巡回以来の「収載済みラベルは保証ではない」の系）。

### 4.3 シェル環境ポリシー（**2027-01-01 巡回で全面改訂。既定が「素通し」であることと、現行の記法が抜けていた**）

サブプロセスに渡す環境変数を制御する。

> **【最重要。既定では機微な環境変数がそのまま子プロセスに渡る】`ignore_default_excludes` の既定は `true`** で、これは **`KEY` / `SECRET` / `TOKEN` を名前に含む変数を Codex が自動的に除去「しない」** ことを意味する。**`false` にして初めて自動除外が働く**（名前が二重否定で紛らわしく、既定値の向きを読み違えやすい）。`inherit` の既定も **`all`**（全継承）なので、**何も書かなければ API キー類はシェルコマンドから読める**。公式本文（`codex-manual.md` の2箇所と `config-sample.md`）が揃って同じ向きを明記している。

```toml
[shell_environment_policy]
inherit = "all"                  # "all"（既定）/ "core" / "none"
ignore_default_excludes = false  # ★ false にして初めて KEY/SECRET/TOKEN の自動除外が働く
set = { NODE_ENV = "development" }   # 明示上書き。include フィルタで消えることはある
experimental_use_profile = false     # ユーザーのシェルプロファイル経由で実行（既定 false）

# 現行の記法。大文字小文字を区別しないパターン。
[shell_environment_policy.filters]
"AWS_*" = "exclude"
"AZURE_*" = "exclude"
"PATH" = "include"               # include を1つでも書くと allowlist になる
```

**適用順**: ①自動除外（`ignore_default_excludes = false` のとき）→ ②`filters` の `exclude` → ③`set` の値 → ④`include` の allowlist。**`set` は除外の後に走るので、いったん除外された変数を復活させられる**（公式: "Because `set` runs after exclusions, it can restore an excluded variable"）。**ただし `include` の allowlist はその復活させた値をさらに取り除ける。** 一方で **`include` 自身は、既に除外された変数を復活させない。** `filters` のキーは設定レイヤ間で大文字小文字を無視してマージされる。

> **`set` で機微な値を入れている場合は、`exclude` で守ったつもりでも `set` が上書きして渡しうる**点に注意（除外 → `set` の順なので）。

> **【記法が2系統あり、混ぜてはならない】** 旧来の **`exclude` / `include_only` の配列**（本 specs が長らく例示していた形）と、現行の **`[shell_environment_policy.filters]` テーブル**は別系統で、公式は **"Don't combine filters with legacy `exclude` or `include_only` arrays in the same configuration layer"** と明記している。**同一レイヤで併記しないこと。** なお**旧配列は「既存設定のために引き続きサポートされる」**（"remain supported for existing configurations"）ので、配列だけで書かれた既存のハーネスは壊れていない——**移行が必須なのではなく、併記が禁止**である。 これは 2026-12-31 巡回で判明した `default_permissions` と `sandbox_mode` の排他、`[profiles.*]` の廃止と**同じ形の罠**（＝「正しい注記」と「古い例示」が同居する）なので、**ハーネスはどちらの系を使うかを1つ決める**。

**Claude Code 側の対応物**: `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` と `sandbox.credentials.envVars`。**判定方法が違う**（Claude は変数名＋値の形、Codex は名前パターンのみ）ため単純な置換はできない。詳細は `mapping/claude-to-codex.md` の「シェル環境ポリシー」行の比較表を参照。

---

## 5. サンドボックスと承認ポリシー

Codex CLI は **OS レベルのサンドボックス** と **承認ポリシー** の2層で安全性を確保する。

### 5.1 サンドボックスモード (`sandbox_mode`)

| モード | ファイルシステム | ネットワーク |
|--------|-----------------|-------------|
| `read-only` | 読み取りのみ | 無効 |
| `workspace-write` | CWD + `/tmp` + **`$TMPDIR`** に書き込み可。`.git`, `.agents/`, `.codex/` は読み取り専用のまま保護 | デフォルト無効 |
| `danger-full-access` | 制限なし | 制限なし |

OS ごとの実装:
- **macOS**: Apple Seatbelt (`sandbox-exec`)。**追加インストール不要で動く**
- **Linux / WSL2**: bubblewrap + seccomp。**`bubblewrap` はパッケージマネージャで自分で入れる必要がある**（`sudo apt install bubblewrap` / `sudo dnf install bubblewrap`）
- **Windows**: PowerShell で動かすときは**ネイティブの Windows サンドボックス**、WSL2 で動かすときは **Linux サンドボックス実装**（2026-12-28 巡回で明確化。従来「WSL またはネイティブサンドボックス」と曖昧だった）

> **【2026-12-28 巡回で新規収載。ハーネスの前提条件に直結】Linux / WSL2 では `bwrap` が無いとサンドボックスが成立しない**: Codex は **`bwrap` が見つからないとき、または helper が必要な user namespace を作れないときに起動時警告を出す**。**ハーネスが「`sandbox_mode = workspace-write` を書いたからサンドボックスされている」と仮定するのは Linux/WSL2 では危険**で、セットアップ手順に `bubblewrap` の導入確認を入れること。本リポジトリの Mac/Windows 両対応方針における Windows 側経路は WSL2 なので、**この条件は Windows 側に効く**。
>
> **AppArmor で user namespace を制限するディストリビューションでの対処**（公式が推奨する順）:
>
> 1. **`bwrap` の AppArmor プロファイルを読み込む**（制限をグローバルに外さずに済むので第一選択）。**Ubuntu 25.04 では `apparmor` パッケージに `bwrap-userns-restrict` プロファイルが同梱**され、リポジトリの `bubblewrap` を入れれば追加設定なしで動く（`/etc/apparmor.d/bwrap-userns-restrict`）
> 2. **Ubuntu 24.04 では `bubblewrap` を入れてもなお「user namespace を作れない」と警告が出ることがある**。追加プロファイルを入れて読み込む:
>    ```bash
>    sudo apt install apparmor-profiles apparmor-utils
>    sudo install -m 0644 /usr/share/apparmor/extra-profiles/bwrap-userns-restrict /etc/apparmor.d/bwrap-userns-restrict
>    sudo apparmor_parser -r /etc/apparmor.d/bwrap-userns-restrict   # 再起動なしでカーネルに読み込む
>    ```
> 3. **最後の手段**として `sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0` で制限自体を外す。**ホスト全体の防御を下げるので、ハーネスの標準手順には入れないこと**

`[sandbox_workspace_write]` の主なキー（**2027-01-01 巡回で `exclude_*` / `writable_roots` を収載**）:

```toml
[sandbox_workspace_write]
network_access = false          # 送信ネットワークのオプトイン（既定 false）
writable_roots = ["/Users/YOU/.pyenv/shims"]   # 追加で書き込みを許すパス
exclude_tmpdir_env_var = false  # 既定 false = $TMPDIR は書き込み可のまま
exclude_slash_tmp = false       # 既定 false = /tmp は書き込み可のまま
```

> **【ハーネス設計上の注意】`exclude_tmpdir_env_var` と `exclude_slash_tmp` はどちらも既定 `false`**、すなわち **`workspace-write` は既定で `/tmp` と `$TMPDIR` への書き込みを許す**。「ワークスペースだけに書ける」という素朴な読み方は正しくない。**エージェントが `/tmp` にスクリプトを置いてから実行する経路は既定で通る**ため、ワークスペース外への書き込みを本当に塞ぐなら両方を `true` にすること。
>
> なお本節はレガシー系（`sandbox_mode` ＋ `[sandbox_workspace_write]`）の説明である。**権限プロファイル（`default_permissions` ＋ `[permissions.<name>]`）と併用してはならない**（§5.3 を参照）。

### 5.2 承認ポリシー (`approval_policy`)

| ポリシー | 動作 |
|----------|------|
| ~~`untrusted`~~ | **廃止（2026-12-28 巡回で検出）。選択可能な承認ポリシーではなくなった**。書き残すと**起動を妨げうる**。移行は下記警告を参照 |
| `on-request` | ファイル書き込みとシェルコマンドに承認が必要（デフォルト）。**サンドボックスが許す範囲のコマンドは承認なしに走る** |
| `never` | 承認プロンプトなし（危険） |

CLI フラグでの指定:

```bash
# codex --ask-for-approval untrusted "タスク"   # 【2026-12-28 巡回】廃止。指定不可
codex --sandbox read-only --ask-for-approval on-request "タスク"   # 読み取り専用運用の移行先
codex -a never "タスク"
codex --full-auto "タスク"                # on-request + 低摩擦モード
codex --yolo "タスク"                     # 承認・サンドボックス完全バイパス（非推奨）
```

> **【2026-12-28 巡回で検出。破壊的変更。ハーネス保守の最優先事項】`approval_policy = "untrusted"` は廃止された**: 公式 `sandboxing.md` は「Codex and ChatGPT no longer support `untrusted` as a selectable approval policy」と明記し、`agent-approvals-security.md` の移行節は **「廃止された設定はクライアントの起動自体を妨げうる（can prevent either client from starting）」** と警告している。**ユーザー設定・プロジェクト設定・プロファイル・起動スクリプト・managed defaults のすべてから取り除くこと。**
>
> **移行先**（公式が示す2通り）:
>
> 1. **対話的な読み取り専用運用**にしたいなら `sandbox_mode = "read-only"` ＋ `approval_policy = "on-request"`（CLI なら `codex --sandbox read-only --ask-for-approval on-request`）。ただし **`on-request` ではサンドボックスが許す範囲のコマンドは承認なしに走り、読める範囲のファイルを読み、ネットワークが有効なら使う**ため、`untrusted` と等価ではない
> 2. **「状態変更コマンドだけ承認」という厳しめの挙動を保ちたいなら、`approval_policy` を明示せず**、ユーザーレベルの `~/.codex/config.toml` に**プロジェクトエントリ**を書く:
>
> ```toml
> [projects."/path/to/project"]
> trust_level = "untrusted"
> ```
>
> つまり **`untrusted` は「選べる承認ポリシー」から「プロジェクトの信頼レベル」へ移った**。`allowed_approval_policies` に `untrusted` を含める用法（§3 参照）もこの新しい意味で読むこと。
>
> **【2026-12-30 巡回で追補。移行先2には但し書きが3つあり、前回はそのどれも書いていなかった】**: 前回は `sandboxing.md` の廃止警告だけを読んで移行先を2通り書いたが、**一次情報 `agent-approvals-security.md` の移行節を最後まで読むと、移行先2は3つの条件に縛られている**。
>
> 1. **`approval_policy = "on-request"` を明示すると、プロジェクト由来のポリシーを上書きする**（Explicitly setting `on-request` overrides the project-derived policy）。**移行先2は「`approval_policy` を書かないこと」自体が条件**であって、`on-request` と併記した時点で `trust_level` は効かない。**前回この表の「信頼済みタスクの自動化」行に `on-request` ＋ `trust_level = "untrusted"` と書いたのは、互いに打ち消し合う組み合わせだった**（2026-12-30 巡回で訂正済み）
> 2. **managed `allowed_approval_policies` に `untrusted` が含まれていなければ、この経路は許可されない**（managed `allowed_approval_policies` must include `untrusted` to permit it）。**管理下の組織では移行先2が使えないことがある**ため、ハーネス側は移行先1にフォールバックできる形で書くこと
> 3. **移行先2はプロジェクトローカル設定を無効化する**（This also disables project-local configuration）。**プロジェクトに `.codex/config.toml` を配るハーネス（本リポジトリ自身を含む）は、この経路と両立しない。** 承認が外れるのは execution-policy ルール（`.rules`）が許すコマンドのみ
>
>    > **【2026-12-31 巡回で射程を特定。「設定」だけの話ではなかった】** `config-file/config-basic.md` と `config-advanced.md` が揃って明記している: **プロジェクトを untrusted にすると、Codex はプロジェクトスコープの `.codex/` レイヤ全体を無視する——`.codex/config.toml` だけでなく、プロジェクトローカルの hooks と rules も含めて**。**ユーザー／システム層は別扱いで引き続き読まれる**（ユーザー／グローバルの hooks と rules も有効のまま）。
>    >
>    > **ハーネス設計への含意は重い**: `.codex/hooks` や `.codex/rules` を**安全の担保として同梱するハーネスは、プロジェクトが untrusted になった瞬間に丸ごと無効になる**。前回「プロジェクトローカル設定が無効化される」と書いたときは `config.toml` のことだと読んでいたが、**実際には同梱した安全機構そのものが落ちる**。untrusted 運用を想定するなら、**安全機構はユーザー層（`~/.codex/rules/`・`~/.codex/hooks.json`）かシステム層に置く**必要がある
>
> **本巡回での反省**: この事実は specs/codex/configuration.md の `allowed_approval_policies` 行に「（`approval_policy` で直接選ぶことはできない）」として**すでに書かれていた**のに、**`untrusted` を推奨する記述が specs/mapping の計5ファイル8箇所にそのまま残っていた**。2026-12-22 巡回の反省「訂正は1ファイルで閉じない」が、**今回は「訂正ではなく、別の行に書いた新事実を既存の推奨に反映しなかった」という形で再発した**。

### 5.3 権限プロファイル（**2026-12-31 巡回で全面拡充。従来は5行のスタブだった**）

> **【この節が未突合の在庫から出てきた最大の収穫】** 従来この specs は「名前付きのファイルシステム・ネットワークアクセスプロファイルを定義可能」という1文と 4 行のコメント付き TOML しか持っていなかった。**一次定義ページ `learn.chatgpt.com/docs/permissions.md`（約 39KB）には 22 エントリの完全な Configuration spec があり**、`config-file/config-reference.md` でも裏が取れる。**権限プロファイルは Claude Code の `permissions.allow` / `deny` に構造上もっとも近い Codex 側の機構**であり、ここが空白だったことは mapping の対応付けにも影響していた（§5.3 末尾と mapping/shared-concepts.md §4 参照）。

#### 5.3.1 ビルトインプロファイルと選択

Codex は**3つのビルトイン権限プロファイル**を持つ。

| プロファイル | 内容 |
|:--|:--|
| `:read-only` | ローカルコマンド実行を読み取り専用に保つ |
| `:workspace` | **アクティブなワークスペースルートとシステム一時ディレクトリ**への書き込みを許可 |
| `:danger-full-access` | ローカルサンドボックスの制限を解除。**広いアクセスを意図した場合のみ** |

`[permissions.<name>]` でカスタムプロファイルを定義し、トップレベルの **`default_permissions`** にプロファイル名かビルトイン名を設定して選ぶ。

> **【最重要。ハーネス設計に直結】`default_permissions` を `sandbox_mode` / `[sandbox_workspace_write]` と併用してはならない。** `config-file/config-reference.md` の `default_permissions` の説明が **"Don't combine with `sandbox_mode` or `[sandbox_workspace_write]`"** と明記し、`permissions.md` の移行節も **"Use one system or the other for a session, not both"** と書いている。**権限プロファイルは `sandbox_mode` ＋ `sandbox_workspace_write` の置き換え**であって、併記は未定義動作の作り込みになる。
>
> **本 specs / mapping は長らく `sandbox_mode = "read-only"` を「読み取り専用」の対応物として推奨してきた**（レガシー側として今も有効ではある）。**どちらの系を使うかをハーネスごとに1つ決め、混ぜないこと。** 公式が示す移行の出発点は次のとおり。
>
> | ワークフロー | 推奨 |
> |:--|:--|
> | 読み取り専用 | ビルトイン `:read-only`、または必要な箇所だけ read を与えるカスタムプロファイル |
> | ワークスペース編集 | ビルトイン `:workspace`、または `:workspace_roots` 経由で書き、必要な temp / cache パスだけ足すカスタムプロファイル |
> | 無制限ローカル実行 | `:danger-full-access`（**意図的に最も広いアクセスを選ぶときだけ**） |

#### 5.3.2 `extends` による継承

```toml
default_permissions = "project-edit"

[features]
network_proxy = true

[permissions.project-edit]
description = "Project editing with OpenAI API access."
extends = ":workspace"

[permissions.project-edit.filesystem.":workspace_roots"]
"**/*.env" = "deny"

[permissions.project-edit.network]
enabled = true

[permissions.project-edit.network.domains]
"api.openai.com" = "allow"
```

- **ビルトインからの継承が推奨される**（ベースラインの保護が引き継がれるため）。**`:workspace` を継承すると、ワークスペースルート内の `.git` / `.agents` / `.codex` / `.aws` が read-only に保たれる**（明示的に上書きしない限り）
- 継承元にできるのは **`:read-only` / `:workspace` / 他の名前付きプロファイル**。**`:danger-full-access` は継承不可**で、未知の親と継承の循環も拒否される
- **`description` は `extends` で継承されない**
- プロファイルは通常の設定レイヤーモデルにも従い、**上位レイヤーが同名プロファイルのエントリを、プロファイル全体を書き直さずに追加・置換できる**（組織レベルと個人レベルが同じプロファイル名に別々のワークスペースルートを足せる）

#### 5.3.3 Configuration spec（全 22 エントリ）

| エントリ | 型 / 値 | 既定 | 内容 |
|:--|:--|:--|:--|
| `default_permissions` | プロファイル名 | なし | 既定で適用するプロファイル。`[permissions]` 配下かビルトインに一致が必要。**予測可能な挙動のため明示すること** |
| `[permissions.<name>]` | テーブル | なし | 名前付きプロファイルの定義 |
| `permissions.<name>.description` | 文字列 | なし | 人間向け説明。**`extends` で継承されない** |
| `permissions.<name>.extends` | プロファイル名 | なし | 継承元。`:danger-full-access` / 未知の親 / 循環は拒否 |
| `[permissions.<name>.workspace_roots]` | テーブル | なし | プロファイル定義のワークスペースルートを追加（セッションのランタイムルートと併存） |
| `permissions.<name>.workspace_roots."<path>"` | boolean | `false` | `true` でそのパスをルート集合に追加。`false` は非活性 |
| `[permissions.<name>.filesystem]` | テーブル | なし | パス → アクセス値 / スコープ付きサブパスマップ。**テーブルが無い・空の場合はアクセス制限のまま起動時警告が出る** |
| `permissions.<name>.filesystem.glob_scan_max_depth` | 数値 | なし | **Linux / WSL / ネイティブ Windows** で deny-read グロブの事前展開深度を制限。`**` の無制限パターンを事前展開する必要があるときは **1 以上**。大きいほど起動時のスキャンが重い |
| `[permissions.<name>.filesystem]."<path>"` | `read` / `write` / `deny` | なし | 直接アクセスの付与。**`deny` は同じ具体度の `write` / `read` に勝つ**。ランタイムが強制できない直接 write ルールは拒否される |
| `[permissions.<name>.filesystem."<path>"]."<subpath>"` | `read` / `write` / `deny` | なし | `<path>` の子孫へのアクセス。基底パスは `.`。他のサブパスは相対の子孫のみで `.` / `..` 成分は不可 |
| `[permissions.<name>.network]` | テーブル | なし | コマンドのネットワークアクセスと、**稼働中のネットワークプロキシが強制するポリシー**。管理側のネットワーク要件がプロキシを起動しない限り **`features.network_proxy` を有効化すること** |
| `permissions.<name>.network.enabled` | boolean | `false` | プロファイル内のコマンドにネットワークアクセスを許可。**プロキシは起動しない** |
| `[permissions.<name>.network.domains]` | テーブル | なし | ホストパターン → `allow` / `deny`。**ルールはプロキシ稼働時のみ適用**。**`allow` エントリが1つも無ければプロキシは全ドメインをブロック**。`deny` が `allow` を上書き |
| `permissions.<name>.network.domains."<pattern>"` | `allow` / `deny` | なし | 完全一致ホスト / `*.example.com`（サブドメイン）/ `**.example.com`（apex ＋ サブドメイン）/ `*`（**allow 専用**のグローバルワイルドカード）。パターンは trim・小文字化・末尾ドット除去・ポート／角括弧除去で正規化される |
| `[permissions.<name>.network.unix_sockets]` | テーブル | なし | Unix ソケット allowlist の上書き。**Docker 等のローカル統合にのみ使う** |
| `permissions.<name>.network.unix_sockets."<path>"` | `allow` / `deny` | なし | 絶対パスを allowlist に追加／拒否 |
| `permissions.<name>.network.proxy_url` | URL | `http://127.0.0.1:3128` | `HTTP_PROXY` / `HTTPS_PROXY` / WebSocket プロキシ変数等に使われる HTTP プロキシリスナ |
| `permissions.<name>.network.enable_socks5` | boolean | `true` | `ALL_PROXY` / FTP プロキシ変数用の SOCKS5 リスナ |
| `permissions.<name>.network.socks_url` | URL | `http://127.0.0.1:8081` | SOCKS5 リスナのアドレス |
| `permissions.<name>.network.enable_socks5_udp` | boolean | `true` | SOCKS5 リスナ有効時の UDP サポート |
| `permissions.<name>.network.allow_upstream_proxy` | boolean | `true` | 上流の `HTTP(S)_PROXY` / `ALL_PROXY` を尊重 |
| `permissions.<name>.network.allow_local_binding` | boolean | `false` | `true` で**ローカル／プライベートネットワークのガードを解除**。`false` のときは `localhost` / `127.0.0.1` 等の**完全一致リテラルを明示 allowlist する必要があり、ローカル／プライベート IP に解決されるホスト名はブロックされ続ける** |
| `permissions.<name>.network.dangerously_allow_non_loopback_proxy` | boolean | `false` | プロキシリスナの非ループバックバインドを許可。通常のローカル開発では未設定のまま |
| `permissions.<name>.network.dangerously_allow_all_unix_sockets` | boolean | `false` | Unix ソケット allowlist をバイパスする**広いローカル脱出口** |

> **【セキュリティ直結。もっとも誤解しやすい点】`network.enabled = true` だけではドメイン allowlist は効かない。** `enabled` は**プロキシを起動しない**ため、**プロキシが稼働していないとコマンドはドメイン制限なしに直接接続できる**。`cyber-safety/recommended-configuration.md` も **「`network_proxy` フィーチャが承認済みドメインを強制する。これが無いと `network.enabled = true` は直接のネットワークアクセスを許し、ラボの allowlist は宛先を制限しない」**と念を押している。**`[features] network_proxy = true` とセットで書くこと。**
>
> **逆向きの罠**: プロキシが稼働していて **`allow` エントリが1つも無い**場合は**全ドメインがブロックされる**。「書かなければ素通し」ではない。

#### 5.3.4 強制の仕組み（プラットフォーム別）

| OS | 実装 | 注意 |
|:--|:--|:--|
| macOS | **Seatbelt** サンドボックスプロファイル | **選択したポリシーをプラットフォームのサンドボックスが強制できない場合、Codex は黙って非サンドボックスで実行せず、コマンドの実行を拒否する**（fail closed） |
| Linux / WSL | **bubblewrap** ＋ **seccomp** | **レガシーの Landlock は app-server の Unix ソケットを隔離できず、ファイルシステム制限ポリシーに対しては拒否される。アップグレード時は `features.use_legacy_landlock` を無効化すること。** 必要な bubblewrap 操作をブロックするホストではこれらのポリシーを実行できない |
| Windows | **MXC** のプロセス隔離 | 有効化前に MXC 互換性を確認（§1 の MXC 注意を参照）。レガシーの `elevated` は低権限サンドボックスユーザー＋ファイルシステム境界＋ファイアウォール規則を使う。**`unelevated` はネットワーク隔離が弱く、read/write の分割カーブアウトを全ては強制できないため、サポートされないポリシーは拒否される。Linux のサンドボックスモデルが要るなら WSL を使う** |

#### 5.3.5 管理側（`requirements.toml`）からの制約

- **`allowed_permission_profiles`** は**「省略＝拒否」セマンティクス**（`true` のものだけ許可。省略・`false` は拒否で、**将来の Codex が追加するプロファイルも自動では許可されない**）。要件ソースを合成するときはプロファイル名で突合し、**上位の要件ソースが `false` で下位の許可を取り消せる**
- 管理側の **`default_permissions` は `allowed_permission_profiles` で許可されたプロファイルでなければならない**。**省略した場合、`:workspace` と `:read-only` の両方が明示的に許可されているときに限り `:workspace` が既定になる**
- 管理組織は **`:danger-full-access` と `--yolo` を除外**し、承認ポリシーを制限し、Auto-review を必須化できる

#### 5.3.6 権限プロファイルが支配しない範囲

**権限プロファイルが支配するのは「自マシンで動くサンドボックス化コマンド」だけ**。次はそれぞれ別の制御を使う（mapping/shared-concepts.md §4 の「両プラットフォーム共通の構造的な穴」も参照）。

- **Web 検索**: ホスト側の検索ツールが独自のアクセス設定を使う。`web_search` と、管理クライアントでは `allowed_web_search_modes` で制御する。**`tools.web_search.allowed_domains` は検索結果のフィルタであって、コマンドのネットワークアクセスではない**
- **アプリ / コネクタ**: サービス側接続・ワークスペース権限・アプリ／ツール設定
- **MCP サーバー**: ローカル・リモートとも自前のプロセス／トランスポート。`mcp_servers` 設定と管理側のサーバー allowlist で制御
- **ブラウザ / Computer Use**: それぞれのフィーチャーと承認制御
- **Codex サービストラフィック**: モデル・認証等はクライアント側の HTTP / システムプロキシ設定
- **Codex Cloud**: 環境側のネットワーク設定

**書き込みの危険性についての公式の注意**: 書き込み可能なプロファイルは永続的な変更を作れる。**スクリプト / ビルドステップ / パッケージマネージャのフック / シェル起動ファイル / 共有ディレクトリへの書き込みは、後続のツールやユーザーが元のサンドボックス文脈の外で実行しうるため、機微な操作として扱うこと。**

#### 5.3.7 既存の収載事項

- deny-read グロブで秘密情報を含むパスを読み取り禁止に指定可能（0.122.0+）。管理対象 deny-read は強制要件として設定可能
- **アクティブなプロファイル内では、広いパスが read / write でも、より狭い deny ルールが効き続ける**（ワークスペースルートを書き込み可能にしつつ `.env` を `deny` にできる）

隔離 `codex exec` 実行時はユーザー設定の permission プロファイルをバイパスし、ジョブ固有のサンドボックス境界のみ適用される（0.122.0+）。

0.125.0 以降、permission プロファイルは TUI セッション、ユーザーターン、MCP サンドボックス状態、シェルエスカレーション、app-server API を横断して永続化される（プロセスや接続をまたいで設定が保持される）。

managed ネットワーク制約下の承認は app-server のワイヤ仕様で `item/commandExecution/requestApproval` に `networkApprovalContext` が付き（v2 スキーマは対象 host / protocol を公開。`command` をシェルプレビューとして使わない指針）、**承認プロンプトは宛先（host・protocol・port）単位でグルーピング**され同一宛先の複数リクエストを1プロンプトで解除できる（0.167.0 の並行リクエスト逐次プロンプト化修正の仕様側裏付け。2026-11-09 巡回で反映）。`[permissions.<name>.network]` の managed 制約と execpolicy のルールについては、**2026-12-19 巡回で公式ドキュメント（`learn.chatgpt.com/docs/agent-configuration/rules`）を取得できたため §5.5 として収載した**（README 待ちの TODO はこれで決着）。

**ツール単位の承認 reviewer（0.172.0+、2026-12-13 巡回で反映）**: connected app ツールごとに承認 reviewer を `config.toml` で設定できる。全ツール一律ではなく、リスクの高いツールだけ人間 reviewer を要求する運用が組める。あわせて **0.174.0 で `codex exec` の承認整合が修正**され、新規チャットで設定済み approvals を尊重し、resume / fork では保存済みポリシーと reviewer を継承する。**人間 reviewer が必須のとき `codex exec` は警告を出し、対話承認が必要なリクエストを拒否する**ため、CI では reviewer 設定を無人実行可能な形にしておくこと。

**サンドボックスの symlink / junction 対応（0.174.0+、2026-12-13 巡回で反映）**: Linux / Windows のサンドボックスが、**同一ディレクトリが symlink / junction 経由で到達可能な場合もファイルシステム制限を強制**するようになった。また read-only チャットの制限が resume を繰り返しても保持される。従来 symlink 経由で抜けられていたハーネスは挙動が変わる。

**`config_server.oauth` の自動発見（0.173.0+、2026-12-13 巡回で反映）**: `config_server.oauth` を省略すると、config server が公開する OAuth エンドポイントを Codex が自動発見する。

### 5.4 OpenTelemetry 監視（オプトイン）

```toml
[otel]
environment = "staging"
exporter = "otlp-http"       # "otlp-http" / "otlp-grpc" / "none"
log_user_prompt = false       # プロンプトのログ記録（デフォルト無効）
```

追跡対象イベント: API リクエスト、ツール呼び出し、ユーザープロンプト（リダクト済み）、承認操作

> 公式ドキュメント: [Agent Approvals & Security](https://developers.openai.com/codex/agent-approvals-security) / [Config Advanced](https://developers.openai.com/codex/config-advanced)

### 5.5 `.rules` ファイルと `prefix_rule()`（実行ポリシー。2026-12-19 巡回で新規収載）

> 公式: [Rules](https://learn.chatgpt.com/docs/agent-configuration/rules)。**公式は experimental と明記しており変わりうる**。

**Claude Code の `permissions.allow` / `deny` / `ask` に相当する、Codex 側の「どのコマンドをサンドボックス外で実行してよいか」の宣言的ポリシー**。`sandbox_mode` / `approval_policy`（§5.1 / §5.2）が「全体の方針」を決めるのに対し、`.rules` は**コマンドのプレフィックス単位**で決める。

#### 5.5.1 配置と読み込み

- ファイルは**アクティブな config レイヤの隣の `rules/` フォルダ**に置く（例: `~/.codex/rules/default.rules`）。拡張子は `.rules`
- Codex は**起動時にアクティブな全 config レイヤの `rules/` を走査**する（Team Config のロケーション、ユーザーレイヤ `~/.codex/rules/` を含む）。**プロジェクトローカルの `<repo>/.codex/rules/` は、そのプロジェクトの `.codex/` レイヤが trusted のときだけ読まれる**
- 編集後は **Codex の再起動が必要**
- **TUI で「allow list に追加」を選ぶと、Codex は `~/.codex/rules/default.rules`（ユーザーレイヤ）に書き込む**。つまり**ユーザーの手動許可はユーザーレイヤに溜まる** — リポジトリに配るハーネスのルールとは別レイヤになる
- **Smart approvals（既定オン）が有効だと、エスカレーション要求のときに Codex が `prefix_rule` を提案してくる**。提案されたプレフィックスは**鵜呑みにせず範囲を確認する**こと（広すぎるプレフィックスを受け入れると以後無確認になる）
- 管理者は [`requirements.toml`](https://learn.chatgpt.com/docs/enterprise/managed-configuration) から制限的な `prefix_rule` を強制できる

#### 5.5.2 `prefix_rule()` のフィールド

`.rules` の文法は **Starlark**（Python 風だが副作用なしで安全に評価できる言語）。

```python
prefix_rule(
    pattern = ["gh", "pr", "view"],      # 必須: マッチさせるコマンドプレフィックス
    decision = "prompt",                  # allow / prompt / forbidden（既定 allow）
    justification = "Viewing PRs is allowed with approval",
    match = ["gh pr view 7888", "gh pr view --repo openai/codex"],
    not_match = ["gh pr --repo openai/codex view 7888"],  # プレフィックスは完全一致なので非マッチ
)
```

| フィールド | 内容 |
|:--|:--|
| `pattern`（必須） | 空でないリスト。各要素は**リテラル文字列**（`"pr"`）か、その位置の**候補の union**（`["view", "list"]`）。コマンドは `execvp(3)` が受け取る引数リストとして比較される |
| `decision` | `allow`（サンドボックス外でプロンプトなし実行）/ `prompt`（毎回確認）/ `forbidden`（確認なしでブロック）。**複数ルールがマッチしたら最も厳しい決定が勝つ**（`forbidden` > `prompt` > `allow`）。既定 `allow` |
| `justification` | 承認プロンプトや拒否メッセージに表示されうる理由。**`forbidden` のときは代替手段を書く**のが公式の推奨（例: `"Use \`rg\` instead of \`grep\`."`） |
| `match` / `not_match` | **ルールファイルのロード時に検証されるインラインのユニットテスト**。ハーネスにルールを同梱する場合は、意図しない過剰マッチを防ぐため必ず書く |

#### 5.5.3 シェルラッパーと複合コマンド（ハーネス設計上の最重要点）

`["bash", "-lc", "git add . && rm -rf /"]` のように1つの呼び出しへ複数コマンドを詰められるため、Codex は `bash -lc` / `bash -c` と `zsh` / `sh` の同等形を特別扱いする。

- **分割できる場合**: スクリプトが「プレーンな単語（変数展開・`VAR=...`・`$FOO`・`*` なし）」を「`&&` / `||` / `;` / `|`」でつないだ線形チェーンなら、**tree-sitter でパースして個別コマンドに分割**してからルールを適用し、**最も厳しい結果を採る**。上の例は `git add .` と `rm -rf /` の2コマンドとして評価されるので、**`pattern=["git","add"]` を allow していても `git add . && rm -rf /` は自動許可されない**
- **分割しない場合**: リダイレクト（`>` `>>` `<`）・コマンド置換（`$(...)`）・環境変数代入（`FOO=bar`）・ワイルドカード（`*` `?`）・制御構文（`if` / `for` 等）を含むと**パースせず、`["bash","-lc","<スクリプト全文>"]` という単一呼び出しとしてルールを適用する**

> **ハーネス観点**: 後者に当たるコマンド（リダイレクトやワイルドカードを含むワンライナー）は、**個別コマンドの allow ルールが一切効かず `bash -lc` 全体として判定される**。つまり「`git` 系は allow 済みだから通る」つもりのスクリプトが、`>` を1つ足した途端にプロンプト行きになる。**ハーネスのスクリプトは、ルールを効かせたいなら単純な線形チェーンに保つ**こと（Claude Code 側で `xargs` 経由が allow ルールの対象外になった件〔[configuration.md](../claude/configuration.md) §2.3〕と同じ性質の落とし穴）。

#### 5.5.4 ルールのテスト

```shell
codex execpolicy check --pretty \
  --rules ~/.codex/rules/default.rules \
  -- gh pr view 7888 --json title,body,comments
```

最も厳しい決定とマッチしたルール（`justification` 込み）を JSON で出力する。`--rules` は複数指定で合成でき、`--pretty` で整形される。**CI でハーネスのルールを回帰テストできる**ので、`.rules` を配布するハーネスは本コマンドをテストに組み込むとよい。

### 5.6 権限モード（Approve for me / Ask for approval。2026-12-19 巡回で新規収載）

> 公式: [Permission modes](https://learn.chatgpt.com/docs/permission-modes)

ChatGPT デスクトップアプリ / IDE 拡張 / CLI で共通の「ローカル操作（ファイル編集・コマンド実行・インターネット利用）をどう扱うか」のモード。**CLI では `/permissions` で確認・変更する**（デスクトップ / IDE ではコンポーザ下の権限コントロール）。

| モード | 挙動 |
|:--|:--|
| **Approve for me** | 対象となる要求を [Auto-review](https://learn.chatgpt.com/docs/sandboxing/auto-review) へ送り、**別の AI レビュアー**がユーザーの指示とワークスペースポリシーに照らしてチェックする。**ChatGPT デスクトップアプリでは、承認設定が未選択でワークスペースポリシーも適用されない場合の既定** |
| **Ask for approval** | ユーザー自身が各要求をレビューする |

- **サンドボックスと承認は別軸**: サンドボックスが「どのファイル・ネットワークへ届くか」、承認が「いつ止まるか / 自動レビューへ送るか」を決める。**標準のワークスペース設定では両モードとも同じサンドボックスを使う**ため、カスタム権限プロファイル（§5.3）を使っている場合はその file / network ルールを別途確認する
- **利用可能なモードはアプリのバージョン・実行環境・ローカル設定・組織の要件で変わる**（モードが無効化・非表示になることがあり、managed requirements は **Ask for approval** の方も制限しうる）。**ハーネスが特定モードの存在を前提にしないこと**

---

### 5.7 書き込み可能ルート内の保護パス（2026-12-28 巡回で新規収載。ハーネス設計の前提）

既定の `workspace-write` ポリシーでは、**書き込み可能ルートの中にも読み取り専用で保護されるパスがある**。保護は**再帰的**で、配下すべてが読み取り専用になる。

| パス | 条件 |
|------|------|
| `<writable_root>/.git` | **ディレクトリでもファイルでも**読み取り専用。**ポインタファイル（`gitdir: ...`）の場合は、解決先の Git ディレクトリも読み取り専用**（＝ worktree 運用でも保護される） |
| `<writable_root>/.agents` | ディレクトリとして存在するとき読み取り専用 |
| `<writable_root>/.codex` | ディレクトリとして存在するとき読み取り専用 |
| `<writable_root>/.aws` | ディレクトリとして存在するとき読み取り専用 |

> **ハーネス観点**: **エージェントにハーネス自身の設定（`.codex/` 配下）を書き換えさせることはサンドボックス下ではできない**。「ハーネスを自己改善させる」ワークフローを組むなら、`workspace-write` のままでは成立せず、**承認を通すか、書き込み対象を `.codex/` の外に置く設計**が要る。本リポジトリのように `.codex/` をリポジトリ内に持つ構成では**とくに効く**。
> **`.git` 保護は「エージェントが履歴を書き換えられない」ことを意味する**（`git` コマンド自体は承認を経て走るが、ファイルとしての直接改変は塞がれる）。

### 5.8 サンドボックスの事前検証（2026-12-28 巡回で新規収載）

**コマンドがサンドボックス下でどう扱われるかを、実際のタスクを走らせずに確かめる公式コマンドがある**。

```bash
codex sandbox macos   [--permissions-profile <name>] [--log-denials] [COMMAND]...
codex sandbox linux   [--permissions-profile <name>] [COMMAND]...
codex sandbox windows [--permissions-profile <name>] [COMMAND]...
```

- **`codex debug` は `codex sandbox` の別名**。プラットフォームヘルパーにも別名があり、**`codex sandbox seatbelt`（macOS）/ `codex sandbox landlock`（Linux）**で呼べる
- **`--log-denials`（macOS）で拒否されたアクセスを出せる**ため、`writable_roots` や保護パスの調整時に効く
- **`--permissions-profile <name>` で特定の権限プロファイルを指定して検証できる**

> **ハーネス観点**: §5.5 の `codex execpolicy check` が**ルール定義の静的検証**であるのに対し、こちらは**サンドボックス境界の実挙動の検証**である。両者は補完関係で、ハーネスが配る権限設定の CI 回帰テストは「`execpolicy check` でルールを、`codex sandbox` で境界を」の二段で組める。**ただし §5.5 の注記のとおり、`--ignore-rules` 等で呼び出し側が無効化できる点は変わらない。**

### 5.9 `[network_proxy]` — サンドボックス化ネットワークの詳細設定（2026-12-28 巡回で新規収載）

従来この specs は `[features] network_proxy = false` というトグルだけを記録していたが、**`[network_proxy]` テーブル自体に9つの設定がある**。**既定は off** で、有効化してもコマンドのネットワークアクセスが既に有効でなければ起動しない。

| 設定 | 既定 | 挙動 |
|------|------|------|
| `enabled` | `false` | **コマンドのネットワークアクセスが既に有効なときに限り**サンドボックス化ネットワークを開始する |
| `domains` | 未設定 | **allowlist 方式**。`allow` ルールを足すまで外部宛先は一切許可されない。完全一致ホスト・スコープ付きワイルドカード・グローバル `*` を書ける。**`deny` が常に勝つ** |
| `unix_sockets` | 未設定 | 明示的な `allow` を足すまで Unix ソケット宛先は許可されない |
| `allow_local_binding` | `false` | **ローカル・プライベートネットワーク宛先をブロック**。ローカル IP リテラルか `localhost` の allow を明示するか、より広いローカル／プライベートアクセスに明示的にオプトインしない限り通らない |
| `enable_socks5` | `true` | ポリシーが許すとき SOCKS5 を公開 |
| `enable_socks5_udp` | `true` | SOCKS5 が使えるとき UDP over SOCKS5 を許可 |
| `allow_upstream_proxy` | `true` | 環境変数由来の上流プロキシを尊重させる |
| `dangerously_allow_non_loopback_proxy` | `false` | **危険**。プロキシリスナを loopback の外に露出しうる |
| `dangerously_allow_all_unix_sockets` | `false` | **危険**。Unix ソケット allowlist をバイパスする |

> **`dangerously_*` の2つは意図的に信頼境界を広げる設定**で、公式は「厳密に統制された環境でのみ使え」としている。**ただし Unix ソケットプロキシを有効にしているとき、非 loopback バインドを要求してもリスナは loopback のみに留まる**ため、サンドボックス化ネットワークがローカルデーモンへのリモートブリッジにはならない。
>
> **DNS リバインディング対策（best-effort）**: ホスト名を許可する前に DNS と IP の分類チェックを行う。**①解決の失敗・タイムアウトはブロック、②非パブリックアドレスに解決されるホスト名はブロック。** ただし公式は**「リバインディングのリスクを下げるだけで、なくすわけではない」**と明記しており（完全な防止には transport 層での解決済み IP ピン留めが要る）、**敵対的 DNS が脅威モデルに入るなら、より下層でも egress 制御を掛けること**を求めている。**ハーネスが `domains` allowlist だけで安心しないこと。**

## 6. Skills

Codex CLI は Skills システムをサポートする（stable）。Claude Code の Skills と同じ SKILL.md フォーマットを採用している。

### 6.1 Skills の配置場所

> **重要**: Skills のパスが `.codex/skills/` から `.agents/skills/` に変更された（2026-03時点）。

| レベル | パス | 用途 |
|--------|------|------|
| プロジェクト (CWD) | `$CWD/.agents/skills/` | ワーキングフォルダのチームスキル |
| プロジェクト (親) | `$CWD/../.agents/skills/` | リポジトリ内ネストフォルダスキル |
| プロジェクト (ルート) | `$REPO_ROOT/.agents/skills/` | リポジトリルートの組織スキル |
| ユーザー | `$HOME/.agents/skills/` | 全リポジトリ横断の個人スキル |
| 管理者 | `/etc/codex/skills/` | マシン/コンテナ用システムスキル |
| システム | バンドル | デフォルトOpenAIスキル |

CWD からリポジトリルートまで走査。同名スキルは両方表示（マージなし）。シンボリックリンク対応。

### 6.2 SKILL.md フォーマット

Claude Code と同一の SKILL.md フロントマター形式を使用する。YAML フロントマターでメタデータを定義し、本文に指示を記述する。

### 6.3 バンドルスキル

Codex CLI には以下のスキルが組み込まれている:

| スキル名 | 説明 |
|----------|------|
| `skill-creator` | 新しいスキルの作成を支援 |
| `skill-installer` | 外部スキルのインストール（`openai/skills` 等のキュレーション済みスキルを取得） |

> **2026-12-14 巡回で訂正**: 公式ドキュメントが SYSTEM スコープ（Codex 同梱・既定で有効）として挙げるのは **`skill-creator` と `skill-installer` の2つのみ**。以前本表に記載していた `openai-docs`（OpenAI Docs MCP 参照スキル）は**同梱ではなく `$skill-installer` で導入する Personal スコープのスキル**であることが公式のスキル一覧表示で確認できたため、表から外した。ハーネス生成時に「Codex なら openai-docs が最初から使える」と仮定しないこと。

### 6.4 スキルの起動方法

- `/skills` コマンドでスキル一覧を表示・選択
- `$` メンションで直接スキルを参照（ChatGPT 側は `@` メンション）
- 暗黙マッチング（プロンプト内容に基づき自動選択）

> **⚠️ 訂正（2026-12-17 巡回）: 暗黙マッチングは 0.176.0 以降、既定では `name` を根拠に行われる**
>
> 本節は従来「暗黙マッチングは `description` だけを根拠に行われる」と記載していたが、**これは 0.175.0 までの挙動**である。公式スキルドキュメント（`learn.chatgpt.com/docs/build-skills.md`。従来 `.md` が取得できず本文を精査できていなかったページ）に次の記述がある:
>
> - **0.175.0**: モデルへの初期スキルリストに、各スキルの **name / location / description** を既定で含めていた
> - **0.176.0 以降**: 初期リストは既定で **name と location のみ**。初期プロンプトを短く保ち、無関係な description によるスキル誤発火を防ぐため
>
> したがって**暗黙マッチングの既定の根拠はスキル名**であり、公式の指示は明確に「**タスクが description にしか書かれていないなら、明示的に呼ぶか、タスクを説明する名前に変えろ**」である（例: リリースノートを書く `release` は `write-release-notes` に改名する）。
>
> **ハーネス設計への含意（Claude Code との差分として重要）**:
>
> - **Codex のスキル名は「何をするか」が読み取れる動詞句にする**。`patrol-docs` / `write-release-notes` のような命名は良く、`release` / `helper` のような名前は暗黙起動されない
> - Claude Code は description ベースのマッチングを続けているため、**同一の SKILL.md を両プラットフォームで共有する場合、名前と description の両方がトリガーとして機能するよう書く**必要がある
> - description を初期リストに戻したい場合は `~/.codex/config.toml` の `[features]` に **`omit_skill_descriptions = false`** を設定して Codex を再起動する
>
> ```toml
> [features]
> omit_skill_descriptions = false
> ```
>
> なお `description` 自体は必須で、**選択後のスキルピッカー表示や、short description を持たないスキルの表示テキスト**として使われる。「いつ使い、いつ使わないか」を簡潔に書くこと。初期リスト予算（§6.4.2）で description が短縮されうる点も引き続き有効なので、front-load の原則は description を有効化する場合に守る。

### 6.4.1 スキルの作成手段（2026-12-14 巡回で追記）

公式が挙げる作成手段は3つ:

| 手段 | 呼び出し | 用途 |
|------|---------|------|
| **Record & Replay**（レコーダー） | ChatGPT デスクトップアプリ | **説明するより実演した方が早いワークフロー向け**。レコーダーが操作を記録・ステップを解析し、実演から再利用可能なスキルを起草する |
| 組み込みクリエーター | Codex: `$skill-creator` / ChatGPT Work: `@skill-creator` | 「何をするか・いつ発火するか・instruction-only かスクリプト同梱か」を対話で聞いた上で生成。**instruction-only が既定** |
| 手動作成 | `SKILL.md` を含むフォルダを自作 | 最小構成は frontmatter の `name` / `description` + 本文 |

> **Record & Replay は現状 ChatGPT デスクトップアプリ側の機能**であり、Codex CLI 単体からは使えない。CLI 中心のハーネスでは `$skill-creator` か手動作成を前提にすること。

### 6.4.2 初期スキルリストのコンテキスト予算 `skills.max_context_tokens`（2026-12-14 巡回で追記）

スキルは**段階的開示（progressive disclosure）**で動く。ChatGPT / Codex はまず各スキルの **name と description のみ**をコンテキストに載せ、使うと判断した時点で `SKILL.md` 本文を読み込む。Codex ではこの初期リストに**各スキルのファイルパスも含まれる**。

| 項目 | 既定値 |
|------|--------|
| 初期リストの予算 | モデルのコンテキストウィンドウの **2%**。コンテキストウィンドウが不明な場合は **8,000 文字** |
| 設定キー | `skills.max_context_tokens` |
| 設定可能な上限 | **10,000 トークン** |

```toml
[skills]
max_context_tokens = 10000
```

予算を超えたときの Codex の挙動（**ハーネス設計上の重要事項**）:

1. まず**各スキルの description を短縮**する
2. それでも収まらない大規模スキルセットでは、**一部のスキルを初期リストから丸ごと省略し、警告を表示**する

つまり**スキルを入れすぎると、入れたスキルが暗黙マッチングの候補にすら上がらなくなる**。harness-harness が推薦スキルを大量に積む設計を取る場合は、(a) 予算を 10,000 トークンまで引き上げる、(b) 推薦スキル数を絞る、(c) description を短く・トリガー語を先頭に寄せる、のいずれか／組み合わせが必要。Claude Code 側には同等の明示的予算設定がないため、**この制約は Codex 固有**であり mapping/ でもネイティブ差分として扱う。

> この予算は初期リストにのみ適用される。Codex がスキルを選択した後は、そのスキルの `SKILL.md` 全文を通常どおり読み込む。

### 6.4.3 スキル配置の補足（2026-12-17 巡回で `build-skills.md` 本文から確認）

- **同名スキルはマージされない**: `name` が重複しても Codex は統合せず、**両方がスキルセレクタに出る**（Claude Code のスコープ上書きとは挙動が異なる）
- **シンボリックリンクされたスキルフォルダに対応**し、スキャン時にリンク先を辿る。**複数プロジェクト間でスキルを symlink 共有するハーネス（cross-project-copy / switch-harness 系）はこの保証に乗れる**
- 公式は、素の `.agents/skills/` 配置を**ローカル作成とリポジトリスコープのワークフロー向け**、プラグイン化を**再利用可能な配布・複数スキルの束ね・コネクタ同梱向け**と整理している

### 6.4.4 App Server から見たスキル（2026-12-17 巡回で精査。3回積み残していた TODO の消化）

`learn.chatgpt.com/docs/app-server.md`（約 1.1MB の HTML / `.md` 版で約 132KB）は **Codex App Server プロトコルのクライアント実装者向けリファレンス**であり、ハーネス（`.codex/` 設定・AGENTS.md・skills・hooks）の書き方に直接効く内容はほぼない。**精査の結論として、スキル関連で specs に残す価値のある事実は以下の4点のみ**:

| 事実 | ハーネス観点での意味 |
|:--|:--|
| スキル呼び出しは `$<skill-name>` をユーザー入力テキストに含める。**`skill` 入力アイテム（`name` + `SKILL.md` の絶対 `path`）を併せて渡すのが推奨** | `skill` アイテムを省くとモデルが `$<skill-name>` マーカーを自力で解決しようとし**レイテンシが増える**。Codex をプログラム駆動するハーネスはスキル名とパスを併せて渡す |
| `skills/list` は `cwds` でスコープでき、`perCwdExtraUserRoots` で**追加の絶対パスを `user` スコープとしてスキャン**できる。結果は **`cwd` ごとにキャッシュ**され、`forceReload: true` でディスクから再読み込み | `.agents/skills/` 以外の場所に置いたスキル群を、設定ファイルを触らずにクライアント側から見せられる |
| **`SKILL.json` が存在する場合、サーバーはそこから `interface` と `dependencies` を読む** | §6.5 の `agents/openai.yaml` とは**別の供給経路**。両方が存在しうる点に注意（公式はどちらが優先かを明記していない） |
| ローカルスキルファイルの変更時に **`skills/changed` 通知**が飛ぶ。`skills/config/write` でパス指定の有効 / 無効を切り替えられる | §6.7 の `[[skills.config]]` と同じ操作をプロトコル経由で行える |

残りの Approvals / Apps (connectors) / Auth セクションは、承認フロー・コネクタ・認証をクライアントが実装するための RPC 定義であり、**ハーネス設計の判断材料にはならない**と判断した。以後この TODO は再掲しない。

### 6.5 `agents/openai.yaml` メタデータ（任意）

スキルディレクトリに `agents/openai.yaml` を配置して UI 表示やポリシーを設定可能:

```yaml
interface:
  display_name: "表示名"
  short_description: "ユーザー向け説明"
  icon_small: "./assets/small-logo.svg"
  icon_large: "./assets/large-logo.png"
  brand_color: "#3B82F6"
  default_prompt: "デフォルトプロンプト"

policy:
  allow_implicit_invocation: false  # false で明示的 $skill 呼び出しのみに制限

dependencies:
  tools:
    - type: "mcp"
      value: "openaiDeveloperDocs"
      description: "OpenAI Docs MCP server"
      transport: "streamable_http"
      url: "https://developers.openai.com/mcp"
```

> **`SKILL.json` との優先関係（2026-12-19 巡回で決着。3回積み残していた TODO）**
>
> 「`SKILL.json` と `agents/openai.yaml` のどちらが優先か」を3回の巡回で持ち越していたが、**公式のスキル作成ドキュメント（`learn.chatgpt.com/docs/build-skills.md`、2026-12-19 時点）はスキルのディレクトリ構成として `SKILL.md`（必須）・`scripts/`・`references/`・`assets/`・`agents/openai.yaml`（任意）のみを規定しており、`SKILL.json` に一切言及していない**。
>
> `SKILL.json` が現れるのは **app-server リファレンス（クライアント実装者向けの RPC 仕様）だけ**で、そちらは「サーバーは `SKILL.json` があればそこから `interface` と `dependencies` を読む」と述べている（§6.4.4）。したがって:
>
> - **ハーネスがスキルを書く側として従うべきは `agents/openai.yaml` のみ**。`SKILL.json` をハーネスの生成物に含める理由はない
> - `SKILL.json` は app-server のホスト実装が内部的に扱う形式とみなし、**この TODO は以後再掲しない**
>
> `allow_implicit_invocation` の既定は **`true`**。`false` にすると**プロンプト内容による暗黙起動はされなくなるが、明示的な `$skill` 呼び出しは引き続き動く**（§6.4 の暗黙マッチングが名前ベースである件とあわせて、「名前が曖昧なスキルは `false` にして明示起動専用にする」という設計が取れる）。

### 6.6 スキルインストーラー

```
$skill-installer linear
```

外部リポジトリからスキルをダウンロード。自動検出されるが、反映されない場合は再起動。

### 6.7 スキルの有効化/無効化

削除せずに個別のスキルを無効化するには、`~/.codex/config.toml` に `[[skills.config]]` エントリを置く:

```toml
[[skills.config]]
path = "/path/to/skill/SKILL.md"
enabled = false
```

**セレクタの規則（2026-12-14 巡回で追記）**:

| 規則 | 内容 |
|------|------|
| セレクタは1エントリにつき1つだけ | `path` と `name` を同一エントリに併記しない |
| `path` | **絶対パス**。`SKILL.md` ファイル1個だけにマッチ |
| `name` | **その名前を持つ全スキル**にマッチ（同名スキルはマージされず複数存在しうるため、まとめて効く） |
| 複数エントリがマッチした場合 | **最後にマッチしたエントリが勝つ**（last match wins） |

**同梱システムスキルの一括無効化（2026-12-14 巡回で追記）**: プロジェクト単位で `skill-creator` / `skill-installer` を含むバンドルスキルを全部切るには、その**信頼済み** `.codex/config.toml` に以下を置く:

```toml
[skills.bundled]
enabled = false
```

> 設定変更後は Codex の再起動が必要。`[skills.bundled]` は**信頼済みプロジェクトの `.codex/config.toml` でのみ**有効な点に注意（未信頼プロジェクトではプロジェクト設定自体がロードされない）。

### 6.8 関連する機能フラグ

```toml
[features]
skill_mcp_dependency_install = true   # stable — スキルが依存するMCPサーバーの自動インストール
```

### 6.9 スキルのみのプラグイン化（skill-only plugin）

スキルを個人利用を超えて配布したくなった段階で、**プラグイン**にパッケージする。プラグインは skill / MCP サーバー / その両方を含む配布単位で、ChatGPT と Codex は**単一の共通プラグインディレクトリ**を共有する（公開すれば両製品から発見可能）。

使い分けの目安（公式ガイダンス）:

| 状況 | 選択 |
|------|------|
| 個人ワークフローを試行錯誤中 | 素のスキル（`.agents/skills/`）のまま |
| チーム共有・関連スキルの束ね・外部サービス接続・安定した機能の配布 | プラグイン化 |

#### `@plugin-creator` を使う方法（推奨）

ChatGPT Work モードでは `@plugin-creator`、Codex では `$plugin-creator` を呼ぶ。`.codex-plugin/plugin.json` マニフェストの生成、フォルダ構成、ローカルマーケットプレースへの登録までを代行する。

生成後の確認手順:
1. `.codex-plugin/plugin.json` をレビュー
2. `skills/` 配下の各スキルを確認
3. ChatGPT / Codex を再読み込みし、ローカルマーケットプレースソースからインストール
4. 新規会話で代表的なリクエストを投げてテスト

MCP サーバーを含む場合は、先にサーバーを構築・テストし、登録済みの接続情報を `@plugin-creator` に渡す。

#### 手動で作る最小構成（portable Agent Plugins 形式）

> 2026-09 に公式の手動作成例が **portable Agent Plugins パッケージ**（ルート直下の `plugin.json` + agent-plugins.org スキーマ）に変わった。`@plugin-creator` が生成するのは従来どおり `.codex-plugin/plugin.json` の**互換マニフェスト**であり、この2つはレイアウトが異なる（公式ドキュメントも明示的に「scaffold differs from the portable root plugin.json format」と注記）。

```text
meeting-follow-up/
├── plugin.json
└── skills/
    └── meeting-follow-up/
        └── SKILL.md
```

ルートの `plugin.json`:

```json
{
  "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
  "name": "meeting-follow-up",
  "version": "1.0.0",
  "description": "Turn meeting notes into decisions and next steps"
}
```

- portable パッケージは `skills/` 配下のスキルを**自動発見**する（`skills` フィールドの明示は不要）
- プラグイン名は**安定した kebab-case** を使う
- スキルの `description` は、ChatGPT / Codex がワークフロー該当を判定できる程度に具体的に書く
- 開発中は**ローカルマーケットプレース**でテストしてから共通ディレクトリへ提出する

#### 既存プラグインの編集（2026-12-15 巡回で追記）

編集権限を持つ個人 / ワークスペースプラグイン（**退役した Custom GPTs から移行したものを含む**）は、**ビジュアルエディタ**と**会話による編集**の2経路で更新できる。

**ビジュアルエディタ**（`Plugins` → 対象プラグイン → 右上の三点メニュー → `Edit`）でできること:

- プラグインの名前・説明の更新
- **同梱スキルの追加・削除**
- 同梱スキルの instructions とファイルの編集

> **保存＝即時公開**: 保存した時点でアクセス権を持つ全員に更新版が現行として配布される（キャンセルで未保存の編集は破棄）。共有プラグインは保存前にレビューすること。保存後はプラグインを開き直し、意図した変更が入っていること**かつ残すつもりだった instructions / ファイルが無傷であること**を確認する。

**会話による編集**はビジュアルエディタと併存する（エディタのメニューから chat 編集を選ぶか、会話で Plugin Creator をメンションして対象プラグインを指定）。良い編集プロンプトは「**更新対象の挙動 / 参照ファイル名・望む変更・保持すべきもの**」を明示し、期待とずれた結果はその結果ごと添えて説明する。再利用される instructions を直したいのか単一の結果を直したいのかを区別して書く。

**共有とインストールは別物**: 共有には `Share plugins` 権限、ワークスペースディレクトリへの掲載には `Publish plugins to workspace` 権限が必要。受け取った側は、管理者が代理インストール済みでない限り**自分でインストールする必要がある**。app を使うワークフローでは各人に app アクセスと必要なアカウント接続も要る。チームメイトが開けるのに使えない場合は、**プラグインのインストール状況・プラグイン利用のワークスペース権限・必要な app へのアクセスを別々に切り分けて確認**する。

> 公式: [Build plugins](https://learn.chatgpt.com/docs/build-plugins) / 完全な builder ドキュメントは [developers.openai.com/plugins](https://developers.openai.com/plugins)
>
> 2026-10 に learn.chatgpt.com の Build plugins ページは、開発者向け「Build and submit a plugin」から **ChatGPT 上で Plugin Creator（`@` メンション）と対話して作るノーコード作成ガイドへ全面改稿**された。新ページではプラグインを「**apps（サービス接続）・skills（作業手順）またはその両方**を含む再利用パッケージ」と定義し、**ChatGPT Enterprise の Custom GPTs は退役してプラグインへ移行**することが明記された（移行ガイドあり）。作成→テスト→編集→共有のフローと、app を含めてもワークスペースのアクセス権限は拡張されない点が中心。開発者向け（MCP サーバー構築・パッケージング・提出）の一次情報は developers.openai.com/plugins 側に残る。
>
> 注意: GitHub の公開サンプルカタログのうち [openai/skills](https://github.com/openai/skills) は deprecated のまま。一方 [openai/plugins](https://github.com/openai/plugins) は一時 archive（2026-08-16）ののち **2026-09 に archive 解除され、Codex プラグイン実例の現役カタログとして更新再開**（figma / notion / build-ios-apps 等。マーケットプレースは `.agents/plugins/marketplace.json`）。作成手順の一次情報は引き続き上記ドキュメントと `@plugin-creator` を参照する。

---

## 7. Hooks

Codex CLI の Hooks は **0.124.0 で正式化（stable）** され、0.148.0 で**非同期実行**と **MCP ツールハンドラ**に対応した。イベント数・ハンドラ種別ともに Claude Code へ大きく近づいている。

### 7.1 有効化

0.124.0 以降はデフォルトで有効。旧バージョン（0.123.0 以前）では以下のフィーチャーフラグが必要:

```bash
# 0.123.0 以前のみ必要
codex --enable codex_hooks
# または（現行キーは features.hooks。codex_hooks は非推奨エイリアス）
[features]
hooks = true
```

### 7.2 定義場所

以下の各レイヤーが**合成**される（上位が下位を置き換えるのではなく足し合わせ）:

| レイヤー | ファイル |
|----------|----------|
| System（macOS / Linux） | `/etc/codex/hooks.json`（2026-11-18 巡回で公式スコープ表の明文化を確認） |
| System（Windows） | `%ProgramData%\OpenAI\Codex\hooks.json` |
| ユーザー | `$CODEX_HOME/hooks.json`（未設定時 `~/.codex/hooks.json`、Windows は `%USERPROFILE%\.codex\hooks.json`）または `config.toml` |
| プロジェクト（trusted のみ） | `<repo>/.codex/hooks.json` または `<repo>/.codex/config.toml` |
| プラグイン | プラグイン同梱の `hooks/hooks.json` またはマニフェストのエントリ |
| Managed | `requirements.toml` / managed config レイヤー（`managed_dir` / `windows_managed_dir` で配置先指定可） |

> 同一ディレクトリに `hooks.json` と `config.toml` の両方の hooks 定義があると警告が出る。どちらか一方に寄せること。
>
> 探索の詳細（2026-11-18 巡回で公式 hooks ドキュメントの明文化を確認）: **standalone の `hooks.json` は隣に `config.toml` や `requirements.toml` の参照がなくても発見される**。system ファイルを移動・削除すると次回ロード時にそのソースはスキップされる（編集権限はファイル / ディレクトリのパーミッションで制御。管理者は `requirements.toml` に直接宣言も可）。プロジェクトの `.codex` ディレクトリは**プロジェクトルートから作業ディレクトリまで**チェックされ、**trusted なプロジェクトレイヤーからのみロード**される（user / system hooks は untrusted プロジェクトでもロードされる）。linked git worktree ではプロジェクトレイヤーがメインチェックアウト側の対応ディレクトリから hooks を読める。
>
> Managed のみ: `requirements.toml` に `allow_managed_hooks_only = true` を置くと、user / project / session の hook 設定を無視し managed hooks のみを実行する。**`config.toml` に書いても効かない**。
>
> クラウドオーケストレーション時の managed remote MCP hooks（2026-10 に公式 hooks ドキュメントへ追加）: managed policy とリモート hooks が有効な場合、**Work Cloud（ローカルアクセスあり）等はクラウドオーケストレーター上の admin 管理リモート MCP hooks を使用**する（グローバル `requirements.toml` の `mcp_tool` ハンドラで設定。ローカルアクセスなしの Work Cloud・個人アカウントは対象外）。制約: command/shell・prompt・agent ハンドラ、ローカル設定/プラグイン/ローカルディレクトリ由来の hooks、環境スコープ hooks、SessionEnd の MCP hooks は、**ツールがローカル実行でもクラウドオーケストレーションでは非対応**。オーケストレーションと実行がともにローカルなら既存の対応 hooks は従来どおり動作する。注意点として、明示的な拒否応答はアクションをブロックできるが、**PreToolUse コールバックのエラー・タイムアウト・不正応答はツールをブロックせず hook 失敗扱い**になる。また MCP hooks は Compliance API の完全な監査証跡にはならない。

### 7.3 設定形式

イベント名 → マッチャーグループ配列 → ハンドラ配列、という3階層構造。JSON 形式:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "shell",
        "hooks": [
          { "type": "command", "command": "python3 scripts/guard.py", "timeout": 30 }
        ]
      }
    ]
  }
}
```

TOML 形式（`config.toml`）では同じ構造を array-of-tables で書く:

```toml
[[hooks.PreToolUse]]
matcher = "shell"

  [[hooks.PreToolUse.hooks]]
  type = "command"
  command = "python3 scripts/guard.py"
  timeout = 30

[[hooks.SessionStart]]

  [[hooks.SessionStart.hooks]]
  type = "command"
  command = "bash scripts/preflight.sh"
  command_windows = "powershell -ExecutionPolicy Bypass -File scripts/preflight.ps1"
```

`matcher` は正規表現文字列。省略または `"*"` で全件マッチ。マッチ対象はイベントによって異なる:

- ツール系イベント（`PreToolUse` / `PostToolUse` / `PermissionRequest`）: ツール名と**マッチャーエイリアス**
- `PreCompact` / `PostCompact`: 発動契機（`manual` / `auto`）
- `SessionStart`: セッションの起点（`startup` / `resume` / `clear` / `compact` / **`fork`**（2026-11-09 巡回で反映））
- `SessionEnd`: `reason`（現状 `other` のみ）
- `SubagentStart` / `SubagentStop`: `agent_type`
- `UserPromptSubmit` / `Stop` / `Interrupt`: matcher は無視される。`PreModelRequest` / `PostModelRequest`: matcher 非対応

**ツール名の正規形とエイリアス（tool coverage）**:

| ツール経路 | matcher の書き方 | 備考 |
|-----------|-----------------|------|
| シェルコマンド / unified exec (`exec_command`) | `Bash` | `write_stdin` は既存 unified-exec セッションへの transport 扱いで `PreToolUse` を再発火しない |
| `apply_patch`（ファイル編集） | `apply_patch` / `Edit` / `Write` のいずれでも可 | フック入力の `tool_name` は常に `"apply_patch"` |
| MCP ツール | `mcp__<server>__<tool>`（例: `mcp__filesystem__read_file`） | |
| その他のローカル function tool | その関数ツール名（例: `update_plan`）。`spawn_agent` は `Agent` にもマッチ | |
| ホスト側ツール（`WebSearch` 等） | **フック対象外** | ローカル function-tool のフック経路を通らない |

> 一部の特殊ツール経路は既定のフック経路をオプトアウトできるため、公式はツールフックを「ガードレールであって完全な enforcement 境界ではない」と位置づけている。厳密なワイヤフォーマットは [codex-rs/hooks/schema/generated](https://github.com/openai/codex/tree/main/codex-rs/hooks/schema/generated) の生成スキーマを参照（main ブランチには未リリースのフィールドが含まれうる）。

**プラグインバンドル hooks の環境変数**: プラグイン由来のフックコマンドには `PLUGIN_ROOT`（インストール済みプラグインルート）と `PLUGIN_DATA`（プラグインの書き込み可能データディレクトリ）が渡される。Claude Code のプラグインフックとの互換のため **`CLAUDE_PLUGIN_ROOT` / `CLAUDE_PLUGIN_DATA` も同時に設定される**（Claude⇔Codex でフックスクリプトを共用しやすい）。マニフェストの hooks パスはプラグインルート相対で、ルート外は不可。インストール／有効化しただけではフックは信頼されず、レビューして信頼するまでスキップされる（CLI は `/hooks`、デスクトップアプリは composer の **Review hooks** または **Settings > Hooks**）。**プラグイン更新で同梱スクリプトの中身が変わった場合は、フック定義が同一でも再レビューが要求される**（2026-12-16 巡回で反映）。マニフェストの `hooks` エントリは **`./` 始まりのパス / そのパスの配列 / インラインの hooks オブジェクト / インラインオブジェクトの配列**のいずれでもよく、**`hooks` を定義した場合は既定の `hooks/hooks.json` の代わりにマニフェストのエントリが使われる**。

**`onFailure: "block"`（0.173.0+、2026-12-13 巡回で反映）**: 対応する**同期**のコマンド / MCP ツールハンドラに `onFailure = "block"` を設定すると、**`PreToolUse` 検査が失敗した時点でツールの実行を止められる**。これにより Claude Code の `PreToolUse` ブロックに相当するガード機構が Codex 側にも揃った。既定（`onFailure` 省略時）はフック失敗でもツールを通すため、**ガードを強制したいハーネスでは明示的に `block` を書くこと**。

```toml
[[hooks.PreToolUse]]
matcher = "Bash"

  [[hooks.PreToolUse.hooks]]
  type = "command"
  command = "python3 scripts/guard.py"
  timeout = 30
  onFailure = "block"   # 0.173.0+: 検査失敗でツールを実行させない
```

> ただし公式は引き続きツールフックを「ガードレールであって完全な enforcement 境界ではない」と位置づけている（一部の特殊ツール経路はフック経路をオプトアウトできる）。`onFailure = "block"` も万能ではなく、サンドボックス・承認ポリシーと併用すること。

**Agent Plugins のフック宣言（0.175.0+、2026-12-13 巡回で反映）**: Agent Plugins が `plugin.json` でフックを宣言できるようになった（既存のフック承認フローを使用）。従来のプラグイン同梱 `hooks/hooks.json` に加わる経路で、プラグイン配布だけでフックを配れる。**リモートプラグインは 0.174.0 以降インストール / 更新時に署名付きアーカイブの digest と署名が展開前に検証される**。

**バックグラウンド実行 `async = true`（2026-12-15 巡回で specs 未収載を解消）**: command ハンドラに `async = true`（`hooks.json` では `"async": true`）を付けると、Codex はフックの完了を待たずに処理を続行する。**Claude Code に同等の仕組みはなく Codex 固有**。

```toml
[[hooks.PostToolUse]]
matcher = "Bash"

  [[hooks.PostToolUse.hooks]]
  type = "command"
  command = "python3 ~/.codex/hooks/post_tool_use.py"
  async = true
  timeout = 120
```

- 入力・matcher・trust review・timeout・大容量出力の扱いは同期フックと同一。`timeout` は秒で既定 **600**（`Interrupt` のみ既定 1 秒・上限 3 秒で、async でも同じ）
- 完了後の出力は**会話の次の安全な地点で配送**される。ターンが進行中なら現在のモデルリクエストとツール呼び出しの完了を待って同ターンの次のリクエストに乗り、ターンが無ければ**次のユーザーターンまで待つ**（フック完了が新しいターンを開始することはない）
- 出力 JSON は同期フックと同形式。`additionalContext` はモデルのコンテキストに追加され、`systemMessage` は警告として表示される
- **バックグラウンドフックはブロック・承認・書き換えなど、引き金になった操作の制御が一切できない**。ツールポリシー・権限判断・プロンプト拒否・ターン継続は必ず同期フックで行う
- 制約: **1セッションあたり同時実行は8件まで**（超過分は待機）、マッチした呼び出しごとに独立実行され**開始順と終了順は一致しない**、**セッション終了時に未完了のフックはキャンセルされ未配送の出力は破棄**、**`SessionEnd` は常に同期実行**

**大容量フック出力の spilling と `additionalContextLimit`（2026-12-15 巡回で specs 未収載を解消）**: Codex はモデルに見せるフック出力メッセージを **1件あたり約 2,500 トークン**に制限する。超過分は全文を `<temp_dir>/hook_outputs/<session_id>/<uuid>.txt` に保存し、モデルには**先頭と末尾のプレビュー＋保存先パス**を渡す（この挙動を **spilling** と呼ぶ）。ファイルに書けない場合も切り詰めたプレビューは渡される。

```json
{
  "type": "command",
  "command": "python3 ~/.codex/hooks/session_start.py",
  "additionalContextLimit": 5000
}
```

- `additionalContextLimit` 省略時の閾値は **2500** トークン。正の整数で変更でき、**`0` を指定するとハンドラの additionalContext を丸ごとモデルに渡す**
- 閾値はマッチした**ハンドラごとに独立評価**される。additionalContext を生み出せないイベントでは無視され設定警告が出る
- 適用対象は **`additionalContext` のみ**。ツールフィードバックと継続プロンプトは既定の制限のまま
- **ハーネス設計上の注意**: 複数のフックとプラグインのコンテキストは積み上がりモデル性能を劣化させる。`additionalContextLimit` を上げるほどこのリスクは増し、**`0` はハンドラ側が厳格な出力上限を持つ場合を除き避けるべき**（1つのフックがコンテキストウィンドウを食い尽くし得る）
- **大容量出力はディスクに書かれるため、フック出力にシークレットや機微情報を返さないこと**

### 7.4 対応イベント（2026-11-09 時点で 14 種）

| イベント | スコープ | 説明 |
|----------|----------|------|
| `PreToolUse` | ターン | ツール実行前。ブロック可能 |
| `PermissionRequest` | ターン | 権限確認の発生時 |
| `PostToolUse` | ターン | ツール実行後 |
| `PreCompact` | ターン | コンテキスト要約の前 |
| `PostCompact` | ターン | コンテキスト要約の後 |
| `UserPromptSubmit` | ターン | ユーザーのプロンプト送信時。ブロック可能 |
| `SubagentStop` | ターン | サブエージェント終了時（0.133.0+） |
| `Stop` | ターン | ターン終了時 |
| `SessionStart` | セッション | セッション開始時 |
| `SessionEnd` | セッション | セッション終了時。発火条件は開いている会話の archive / delete、通常終了、**接続クライアントなしで30分アイドル**（`thread/unsubscribe` や会話切替では即終了しない）。matcher は `reason`（現状 `other` のみ）。**常に同期・タイムアウト上限3秒**（2026-11-09 巡回で反映） |
| `PreModelRequest` | ターン | モデルリクエスト試行ごと（リトライ含む）に発火。**診断専用**でコンテキスト変更・ブロック不可。matcher 非対応（2026-11-09 巡回で公式 hooks ドキュメントから反映。収載リリースは未確認） |
| `PostModelRequest` | ターン | モデルリクエスト完了ごとに発火。`status`（`completed` / `failed` / `cancelled`）/ `error` / `token_usage` を受け取る。診断専用・matcher 非対応（同上） |
| `SubagentStart` | セッション | サブエージェント起動時（0.133.0+） |
| `Interrupt` | ターン | **メインスレッドの**アクティブなターンが中断されたとき（**0.150.0+**。2026-09-03 に公式 hooks ドキュメントへ収載）。中断の記録や、フックが始めた作業の後始末に使う。**アイドルスレッドとサブエージェントでは走らない**。`matcher` を書いても無視される。共通入力フィールドに加え `turn_id`（中断されたターンのID）と `permission_mode` を受け取る。**`command` ハンドラの既定タイムアウトは 1 秒、設定可能な範囲は 1〜3 秒**。フック出力で中断を阻止したりターンを再開したりはできない。出力は「終了コード `0` かつ無出力」か「任意の `systemMessage` を含む JSON」のみで、**プレーンテキスト出力は不正**。async 実行時も同じタイムアウトが適用される |

> **比較**: Claude Code は 17 以上のイベントをサポート。Codex は 0.133.0 で 6 → 0.148.0 で 11 → 0.150.0 で 12 → 2026-11 時点で 14 イベント（`PreModelRequest` / `PostModelRequest` 追加）。`Notification` 系や UI 系イベントは引き続き未対応。

**共通入力 `permission_mode`（2026-11-09 巡回で反映）**: `SessionStart` / `PreToolUse` / `PermissionRequest` / `PostToolUse` / `UserPromptSubmit` / `SubagentStart` / `SubagentStop` / `Stop` / `Interrupt` の入力に `permission_mode`（`default` / `acceptEdits` / `plan` / `dontAsk` / `bypassPermissions`）が付く。

**PreToolUse の `updatedInput`（2026-11-09 巡回で反映）**: `permissionDecision: "allow"` ＋ `updatedInput` でツール呼び出しを書き換えられる（Bash / apply_patch は文字列 `command` 必須、MCP / function tool は引数オブジェクトを差し替え）。`permissionDecision: "ask"`・legacy `decision: "approve"`・`continue: false` 等は parsed-but-unsupported で、**フック失敗扱いのままツールは続行**する。

**PermissionRequest の出力契約（2026-11-09 巡回で反映）**: `hookSpecificOutput.decision.behavior: "allow" / "deny"` を返す。複数フック時は **deny 優先**、どのフックも決定しなければ通常の承認フローへ。`updatedInput` / `updatedPermissions` / `interrupt` は予約済みで fail closed。

**SessionStart の `compact` ソース**: ターン途中の自動コンパクション直後、継続リクエストの前に走り、`continue: false` でターンを終了できる。

**code mode（ネスト JS ツール呼び出し）への適用**: PreToolUse の block は promise reject、`updatedInput` は書き換え結果で resolve、PostToolUse の block / exit 2 は実行後に promise reject、`continue: false` はモデル向け結果のみ差し替え。なお `Stop` / `SubagentStop` は **JSON 出力必須（プレーンテキストは不正）**、PostToolUse の `continue: false` はツール結果をフィードバックで置換して継続、`updatedMCPToolOutput` は parsed-but-unsupported。大出力のスピル先は `<temp_dir>/hook_outputs/<session_id>/<uuid>.txt`。プラグイン更新で同梱スクリプトが変わると、フック定義が不変でも再レビューが要求される。
>
> 別枠として `MITM` hook（0.133.0+）がランタイム enforcement 用に存在する（named MITM permissions config と組み合わせて使用）。

### 7.5 ハンドラ種別

| `type` | Codex CLI | Claude Code |
|--------|-----------|-------------|
| `command` | サポート | サポート |
| `mcp_tool` | **0.148.0 でサポート**（`SessionEnd` と MCP 呼び出し非対応ランタイムは起動時警告付きでスキップ） | 相当機能なし |
| `prompt` | 設定は受理されるが**未実装**（スキップ警告） | サポート |
| `agent` | 設定は受理されるが**未実装**（スキップ警告） | サポート |
| HTTP | **非サポート** | サポート |

**`command` ハンドラのフィールド**:

| フィールド | 説明 |
|-----------|------|
| `command` | 実行コマンド（必須） |
| `commandWindows` / `command_windows` | Windows でのみ使う代替コマンド（0.131.0+） |
| `timeout` | タイムアウト秒（既定 600。`SessionEnd` は既定 1。`Interrupt` は既定 1 で上限 3） |
| `async` | `true` でバックグラウンド実行（**0.148.0+**）。詳細は 7.6 |
| `statusMessage` | 実行中に UI へ出す文言 |
| `additionalContextLimit` | `additionalContext` をディスクへ退避する概算トークン閾値（既定 2,500。`0` で退避無効） |

**`mcp_tool` ハンドラのフィールド**（0.148.0+）:

| フィールド | 説明 |
|-----------|------|
| `server` | 呼び出す MCP サーバー名（必須） |
| `tool` | 呼び出すツール名（必須） |
| `input` | ツールへ渡す JSON オブジェクト。フックイベントのプレースホルダがネストしたまま JSON 型を保って展開される。**TOML で表現できない値（`null` 等）は拒否**される（trust hash のため） |
| `timeout` | タイムアウト秒（既定 600） |
| `statusMessage` | 実行中に UI へ出す文言 |

`hooks/list` およびハンドラ名は TUI の hooks ブラウザに `server` / `tool` 付きで表示される。

**実行とライフサイクル**（2026-09-01 に公式 hooks ドキュメントへ収載）:

- **既存の MCP 接続を使う**。フック側でサーバーを起動・再接続することはない
- ツールが blocking decision を返した場合のみ操作をブロックできる。**エラー・サーバー不在・ツール利用不可では操作をブロックしない**
- **同期実行**。ツール承認を要求せず、他のフックを誘発しない
- タイムアウトはフック側とサーバー側の**短い方**が適用される。MCP elicitation の応答待ち時間はタイムアウトに算入されない
- `SessionStart` フックは MCP サーバーの準備完了前に走ることがあるが、その場合もセッションをブロックしない
- **`SessionEnd` は `mcp_tool` 非対応**

`input` のプレースホルダは `${field.nested}` 形式でフックイベントのドット区切りフィールドを読む。値全体を占めるプレースホルダは JSON 型を保ち、文字列の一部に埋め込まれた場合はテキストとして描画される。オブジェクト・配列は再帰的に展開される。

### 7.6 非同期 command hook（0.148.0+）

`async = true` を指定した `command` ハンドラはバックグラウンドで走る。

- セッション単位の同時実行上限は **8**（2026-11-09 巡回で明確化）。完了順序は起動順と異なりうる。セッション終了時に未完了分はキャンセルされ未配送出力は破棄
- **起動元の操作をブロック・停止・書き換え・制御できない**（同期フックのような decision 制御は効かない）
- 警告や `additionalContext` は安全なターン境界で配送される: 実行中のターンにはサンプリング後に注入、アイドル時は次のユーザープロンプトの直前までバッファされる
- 設定リロードをまたいで実行中のフックは維持され、セッション終了時に中断される
- **`SessionEnd` は常に同期**（`async` 指定は無効）

> ハーネス設計上の使い分け: ガード（実行を止めたい）は同期、通知・計測・ログ送信など**結果でセッションを制御しない**用途は `async = true`。

### 7.7 終了コード

| 終了コード | 動作 |
|------------|------|
| `0` | 成功。処理を続行 |
| `2` | ブロック（`UserPromptSubmit` / `PreToolUse` 等のブロック可能イベント）。当該操作をキャンセル |
| その他 | エラーとして扱われる |

### 7.8 Hook trust の意図的バイパス（0.131.0+）

CI 等で hook trust 確認をスキップしたい場合は CLI フラグ `--dangerously-bypass-hook-trust` を使用。インタラクティブな信頼確認をスキップするため、信頼された CI 環境以外では使用しないこと。フックごとの信頼状態は `[hooks.state.<key>]` の `enabled` / `trusted_hash` で保持される。

### 7.9 プラグイン Hooks（0.131.0+ デフォルト有効）

プラグインがバンドルする hooks が、明示的に opt-out しない限りデフォルトで有効化される。プラグインインストール時に hook 一覧が UI に表示され、信頼判断に利用される。

---

## 8. 実験的機能（0.156.0 時点）

### 8.1 worktree サポート（0.156.0 でデフォルト有効化）

CLI 0.154.0 で入った**新規セッションおよびフォークしたセッション用に隔離チェックアウト（worktree）を作成するサポート**が、**0.156.0 で実験的扱いを脱してデフォルト有効化**された。agent command center から worktree セッションの作成も可能（`codex agents` / TUI の agents overview）。

harness-harness の worktree 運用（`docs/conventions.md`）は従来「外側で `git worktree add` → `codex exec --cd <worktree>` で対象化」する前提だったが、Codex 側で完結できるようになった。

- **現時点の方針**: デフォルト有効化を受けて、外側運用を既定とする従来方針は**要再検証**。検証完了までは並列作業のテンプレート・スキルは変更しない
- **検証観点**: 隔離チェックアウトが submodule（`private/`）を初期化するか、worktree のパス命名規約（`../<repo>-wt-<branch>/`）と衝突しないか、後片付けの責任がどちらにあるか

#### 8.1.1 管理された worktree の実体（2026-12-26 巡回で新規収載。`environments/git-worktrees.md` 本文より）

**§8.1 の「検証観点」3点のうち2点が本文で決着した。** 3 回の巡回で「要再検証」のまま据え置かれていた項目なので、ここに事実を確定させる。

- **作成場所は `$CODEX_HOME/worktrees`**（＝既定では `~/.codex/worktrees`）。**`../<repo>-wt-<branch>/` という本リポジトリの命名規約とは衝突しない** — 置き場所がリポジトリの外のホーム配下なので、外側運用（`git worktree add` で `../` に作る）と**同居できる**
- **ブランチとしてチェックアウトされない。detached HEAD 状態**で、起点はチャット開始時に選んだブランチの `HEAD` コミット。選んだブランチに未コミットの変更があれば**その変更も worktree に適用される**。ブランチを汚さずに複数の worktree を作れるようにするための設計
- **ブランチの二重チェックアウト制限**: worktree 上で **Create branch here** で `feature/a` を作ると、ローカルチェックアウト側で `feature/a` を `git checkout` できなくなる（`fatal: 'feature/a' is already used by worktree at '<WORKTREE_PATH>'`）。**同じブランチをローカルでも触りたい場合は、ブランチを共有しようとせず Handoff でチャットを Local に移す**のが公式の案内
- **`.worktreeinclude`（新規キー。ファイル名）**: 管理された worktree は Git チェックアウトから始まるため**追跡ファイルは揃うが、`.gitignore` された設定ファイルは入らない**。リポジトリルートに `.worktreeinclude` を置き、コピーしたい無視パスを `.gitignore` 形式のパターンで列挙する（例: `.env` / `.env.local` / `config/secrets.json`）。**`.worktreeinclude` に一致する無視ファイルだけがコピーされ**、他のローカルファイルはコピーされない。追跡ファイルは書かないこと。**シンボリックリンクの元はスキップされ、新チェックアウトに既に存在するファイルは上書きされない**。対象は**ローカルのデスクトップアプリ管理 worktree のみ**で、リモート worktree や自分で CLI から作った worktree には適用されない
- **`AGENTS.override.md` は `.worktreeinclude` に書かなくても自動でコピーされる**（無視ファイルであっても）。`mapping/` の `AGENTS.override.md` の行（「相手側は読まない」注記）はこの事実と矛盾しないが、**worktree 運用では override が勝手に付いてくる**点はハーネス設計上の前提になる
- **後片付けは Codex 側の責任。既定で最新 15 個の管理 worktree を保持**し、上限の変更と自動削除の停止は設定で可能。**ピン留めしたチャットが紐づく worktree と、進行中のチャットは自動削除されない**。**チャットをアーカイブしたとき**と**上限超過時**に削除される。削除前にスナップショットが保存され、worktree 削除後にチャットを開くと**復元の選択肢が出る**。以前のバージョンで作った **permanent worktree は自動削除から保護されるが、プロジェクトメニューからの新規作成はもうできない**

**残る検証観点は submodule（`private/`）の初期化のみ**: 本文に記述がない。`git worktree` の素の挙動に従うなら submodule は未初期化のはずで、**本リポジトリの `docs/conventions.md` にある `git submodule update --init --recursive` は管理された worktree でも必要**と見ておくこと（未検証。本文に記述が現れたら更新する）。

### 8.1.2 `[tui]` の未収載キー（2026-12-26 巡回で新規収載）

`cli-customization.md` / `developer-settings.md` との突合で、**`config.toml` の `[tui]` セクションに specs 未収載のキーが複数あった**。`tui.max_conversation_width` のみ既収載。

| キー | 説明 |
|:--|:--|
| `tui.theme` | ターミナルのカラーテーマ。`/theme` ピッカーの保存先。**`$CODEX_HOME/themes` に `.tmTheme` を置くとカスタムテーマとして読まれる** |
| `tui.fullscreen_transcript` | `/tui` で選ぶターミナルモード（scrollback / fullscreen）の保存先。**変更には再起動が必要**。`--no-alt-screen` のような起動時の上書きは引き続き効く |
| `tui.vim_mode_default` | `/vim` の既定値（編集モード） |
| `tui.raw_output_mode` | `/raw` の既定値 |
| `tui.collapse_turn_details` | `/config` → Sessions の **Collapse turn details**（既定オフ） |
| `tui.alternate_screen` / `tui.animations` / `tui.disable_paste_burst` / `tui.resume_cwd` / `tui.show_tooltips` / `tui.auto_recap` / `tui.show_server_version_notice` / `tui.status_line` / `tui.terminal_title` / `tui.notifications` / `tui.notification_method` / `tui.notification_condition` / `tui.keymap.<context>.<action>` / `tui.presets.<digit>.input` | `config-file/config-reference.md` に存在を確認（2026-12-26）。**いずれも対話 TUI の表示・入力まわりで、非対話ハーネス（`codex exec`）の挙動には効かない**ため、個別の詳細は収載しない。必要時に config-reference を引くこと |

> **TUI ピッカーと設定キーの対応**（`developer-settings.md`）: `/tui` → `tui.fullscreen_transcript` / `/model` → `model`・`model_reasoning_effort` / `/permissions` → 承認・サンドボックス設定 / `/experimental`・`/memories` → 機能別の `config.toml` キー / `/keymap`・`/statusline`・`/title`・`/theme` → `[tui]` 配下 / `/vim`・`/raw` → `tui.vim_mode_default`・`tui.raw_output_mode`。**ピッカーにはセッション限りのものと、選択の保存を申し出るものがある**ため、**将来のセッションの既定にしたいなら対応する設定キーを書くこと**。

### 8.2 Windows のバックグラウンドサーバー共有（0.154.0）

Windows のセッションが**1つのバックグラウンド Codex サーバーを共有**できるようになり、デーモンのライフサイクル制御コマンドが追加された。Mac/Windows 両対応方針の下で、Windows 側の起動コストを下げられる。

### 8.3 起動時のワークスペース制御ヘルパー実行（0.154.0 で修正）

0.154.0 で、**信頼が確立される前にワークスペース側が用意したヘルパーを起動時に実行しない**よう修正された。信頼していないリポジトリを開いた時点でリポジトリ側のコードが走る余地を塞ぐセキュリティ修正であり、**信頼していないリポジトリを扱う場合は 0.154.0 以降を使う**。

---

