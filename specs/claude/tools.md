# Claude Code ツール仕様書

最終更新: 2026-12-19（巡回更新。**v2.1.352 を反映**: ①**サブエージェントからメッセージが届くと1分以上動いているコマンドがバックグラウンドへ移され、`PostToolUse` フックが「出力なしの成功」を受け取る**（§3.1。v2.1.349 の `sleep` の件が `sleep` 以外にも広がった形。**サブエージェント並走ハーネスではコマンド出力のフック検査が成立しない**）、②**（破壊的）セルフホストランナーで workspace trust 有効時、`EnterWorktree` はサブモジュールやセッション開始時以外のリポジトリを拒否する**（§ワークツリー系ツール参照。`cd` を使うかラッパーで `--add-dir <path>` を足す）、③`Artifact` の公開上限が 23 MiB → 32 MiB。以下は 2026-12-18 巡回時の記録。）

前回: 2026-12-18（巡回更新。**新ツール `CodeHost`（v2.1.348+）を収載**し、**`SendFeedback` は 2026-12-07 に削除されたため §6 を廃止注記に差し替え**（`feedbackDrafts` / `CLAUDE_CODE_SEND_FEEDBACK` も同時削除）。`Artifact` は HTML のみ（Markdown が外れた）に訂正。**v2.1.349 で `sleep` を含むコマンドがブロックされず実行されバックグラウンドへ移るようになった一方、`PostToolUse` フックが出力をほとんど受け取らない**点を §3.1 に反映（`sleep` 待機の結果をフックで検査する設計は不成立。待機は `Monitor` へ）。以下は 2026-12-16 巡回時の記録。）

前回: 2026-12-16（巡回更新。**v2.1.347 の Bash 権限まわりの破壊的変更2点と `rm` ガード新設を §3.1 に反映**: ①`xargs` 経由で実行されるコマンドが `Bash(rm *)` 等の allow ルールの対象外に、②Agent SDK / GitHub Actions ではシェル構文を含む read-only Bash コマンドにも許可が必要に、③macOS / Linux / WSL でホーム・ディスク全体・トップレベルシステムディレクトリの `rm` をスクリプト内からでも拒否。あわせて **`WebFetch` allow ルールがサブエージェント経由のページ取得をカバーしない問題が修正**（従来は auto モードが毎回レビューし、`Agent` への `ask` ルールで確認待ち・`claude -p` では失敗していた）。以前の記録: 2026-11-22 v2.1.330 時点の tools-reference WebFetch 節全面改稿に伴う「web-fetch サブエージェント」新設反映）

公式ドキュメント: https://code.claude.com/docs/en/tools-reference

---

## 1. 概要

Claude Code の組み込みツール一覧。**ここに書かれたツール名は文字列として完全一致で使われる**——
`permissions.allow` / `deny` / `ask` の権限ルール、サブエージェント定義の `tools` / `disallowedTools`、
フックの `matcher`、`--allowedTools` / `--tools` フラグはすべてこの名前を参照する。
ハーネス設計で権限ルールやフックを書く際の正である。

- カスタムツールの追加は MCP サーバー経由。**スキルは新しいツールを増やさず** 既存の `Skill` ツールを通して動く
- Pro / Max / Team プランでは既定で Auto Mode で開始するため、下表の「権限」列が Yes でも分類器が判断を代行することが多い
- 実セッションのツール構成はプロバイダ・プラットフォーム・設定で変わる。確認は Claude に「What tools do you have access to?」と聞く（MCP の正確なツール名は `/mcp`）
- **Advisor はサーバーツール**（API 側が実行）であり Claude Code が実装するツールではない。権限ルールで参照できる名前を持たない

### 1.1 権限ルールの specifier 形式（2026-11-03 ドキュメント改訂で「Configure tools」節として体系化）

`ToolName(specifier)` 形式を複数ツールが共有する:

| ルール形式 | 適用対象 | 備考 |
|:--|:--|:--|
| `Bash(npm run *)` | **Bash, Monitor** | コマンドパターン。Monitor のコマンドにも適用される |
| `PowerShell(Get-ChildItem *)` | PowerShell | コマンドパターン |
| `Read(~/secrets/**)` | **Read, Grep, Glob, LSP** | パスパターン。LSP も対象 |
| `Edit(/src/**)` | Edit, Write, NotebookEdit | パスパターン |
| `Skill(deploy *)` | Skill | スキル名 |
| `Agent(Explore)` | Agent | サブエージェントタイプ |
| `WebFetch(domain:example.com)` | WebFetch | ドメイン |
| `WebSearch` | WebSearch | specifier なし |

- 上記以外（`ExitPlanMode` / `ShareOnboardingGuide` 等）は裸のツール名のみ
- **`Edit(...)` の allow ルールは同パスへの Read アクセスも付与する**（対応する `Read(...)` allow は不要）。逆に `Read(...)` の deny は同パスの Edit / Write（新規作成含む）も塞ぐ（Write への適用は v2.1.228+）
- フックの `matcher` は裸のツール名（括弧付きルール形式は不可）。一方フックの **`if` 条件**は上記ルール形式を受け付ける

---

## 2. ツール一覧

「権限」= 既定で権限プロンプトが出るか。

> **公式ツールリファレンスから「Permission required」列が削除された（2026-12-17 巡回で確認）**
>
> 公式 tools-reference ページは、ツール一覧表から **`Permission required` 列と、auto モード / 作業ディレクトリ外アクセス / `Bash` の read-only コマンド例外を説明していた NOTE ブロックを丸ごと削除**し、ページの位置づけも「権限要件（permission requirements）のリファレンス」→「**権限ルールの書式（permission rule formats）**のリファレンス」に改めた。本 specs は列を維持するが、**「No と書いてあるから無条件にプロンプトが出ない」と読まないこと** — auto モードでは分類器が大半のプロンプトを代行し、`Read` / `Grep` / `Glob` 等も[作業ディレクトリ](https://code.claude.com/docs/en/permissions.md#working-directories)外のパスではプロンプトが出る（`Read` の行には「Manual モードでは作業ディレクトリ外のほとんどのファイルで確認する」と個別に明記された）。`Bash` は Yes だが組み込みの read-only コマンド集合はプロンプトなしで走る。


| ツール | 権限 | 説明 |
|:--|:--|:--|
| `Agent` | No | サブエージェントを独立コンテキストで起動。Agent Teams 有効時、`name` 付き呼び出しはチームメイトを起動しうる |
| `Artifact` | Yes | **HTML ファイル**を claude.ai 上の非公開インタラクティブページ（Artifact）として公開（2026-12-18 巡回で訂正: 公式記述から Markdown が外れ HTML のみになった）。**v2.1.352 で公開できるページ / ファイルの上限が 23 MiB → 32 MiB に拡大** |
| `CodeHost` | Yes | **v2.1.348+**。GitLab / Bitbucket / Azure DevOps 上で、**ユーザー名義で**コメント投稿・スレッド解決・失敗チェックの再実行を行う。`/ship` / `/steward` のウォッチ中のみ提供（limited watch では提供されない）。2026-12-18 巡回で収載 |
| `AskUserQuestion` | No | 選択式の質問。既定では回答するまで開いたまま（`askUserQuestionTimeout` で自動継続可）。**バックグラウンドセッション / screen reader モード / Remote Control 接続中の質問ではタイマー自体が開始されない**（2026-10 ドキュメント改訂で明文化）。端末がフォーカス報告に対応していてウィンドウがフォーカス中の間はカウントダウンが進まない。**自由入力で答えると Claude Code が中立的な言い回しでリレーする**ため「先に説明して」等の指示にも従う（2026-11-03 ドキュメント改訂で確認） |
| `Bash` | Yes | シェルコマンド実行 |
| `PowerShell` | Yes | PowerShell をネイティブ実行 |
| `CronCreate` / `CronDelete` / `CronList` | No | セッションスコープの定期・単発プロンプトのスケジュール。`--resume` / `--continue` で未期限のものは復元される。**定期タスクは作成から 30 日で期限切れ**になり、**セッションがまだ動いていれば**最後に1回発火してから自分を削除する（v2.1.330 より前は7日。その頃に作られた定期タスクは7日のまま。2026-12-20 巡回で文言を反映）。**継続させるには期限前に cancel → 再作成するか、クラウドスケジュールタスク / Desktop スケジュールタスクを使う**。**ハーネス観点: 長期巡回を `CronCreate` に任せると 30 日で黙って止まる。launchd / cron 等の OS 側スケジューラかクラウドスケジュールタスクに寄せること** |
| `Edit` | Yes | ファイルの部分編集（完全一致文字列置換） |
| `Write` | Yes | ファイル新規作成・全上書き（追記・マージはしない） |
| `Read` | No | ファイル読み取り |
| `NotebookEdit` | Yes | Jupyter ノートブックのセル編集 |
| `Glob` | No | ファイル名パターン検索。**v2.1.268 以降 macOS / Linux / WSL では既定セットに含まれない**（§3.4 参照） |
| `Grep` | No | ファイル内容検索（ripgrep ベース）。**v2.1.268 以降 macOS / Linux / WSL では既定セットに含まれない**（§3.4 参照） |
| `LSP` | No | 言語サーバー経由のコードインテリジェンス（定義ジャンプ・参照検索・型エラー報告等） |
| `Monitor` | Yes | バックグラウンドでコマンドを走らせ出力行ごとに Claude へ返す。WebSocket を開いて各メッセージをイベント扱いすることも可能。**v2.1.271 以降、watch には常にデッドラインがある**: 既定5分・最大30分（単発 `-p` 実行では最大10分）。期限で watch は終了し Claude に通知が1回届くので必要なら再アームする。無期限の `persistent` オプションは廃止。`timeout_ms` は WebSocket watch にも適用され、`TaskStop` で早期キャンセル可。**権限は Bash と同じルールを使う**が、auto モード中は `Monitor` 自体を名指しする allow ルールは脇に置かれ、分類器が Bash コマンドと同じ基準で審査する。**Bedrock / Claude Platform on AWS / Vertex / Foundry、または `DISABLE_TELEMETRY` / `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` 設定時（= feature-flag fetching オフ）は v2.1.310+ が必要**。Windows は Git Bash 必須。**プラグインはアクティブ時に自動起動する monitor を宣言できる**。WebSocket は private / link-local / クラウドメタデータアドレス（解決先がそれらのホスト名含む）と `sandbox.network.deniedDomains` のホストを拒否し、`allowManagedDomainsOnly` 設定時は managed allowlist 外も拒否（2026-11-03 ドキュメント改訂で確認）。**プロキシ背後では Claude Code はプロキシの解決先アドレスを検査しない**（プロキシ側でブロックしない限り private 等へ到達しうる）。プロキシ背後の watch が `could not resolve <host>` で失敗する場合は `CLAUDE_CODE_PROXY_RESOLVES_HOSTS=1` でプロキシにホスト名解決させる（v2.1.319+）。**`Bash` / `Bash(*)` の deny・ask ルールは WebSocket watch にも及ぶ**（v2.1.319+）: deny はセッション開始時なら Monitor ツール自体を外し、セッション中の追加なら次の呼び出しを拒否（`Permission to use Monitor has been denied: it runs code as Bash does, and a rule denies Bash.`）。ask はユーザー承認必須で、allow ルール / `PreToolUse` フック / bypassPermissions / auto 分類器では代替できず（`PermissionRequest` フックのみ可）、`dontAsk` 等で誰も答えられない場合は拒否される。回避するには `Bash(rm *)` のようにルールを狭める（2026-11-15 巡回で確認） |
| `EnterPlanMode` | No | プランモードへ移行 |
| `ExitPlanMode` | Yes | プランを提示して承認を求め、プランモードを抜ける |
| `EnterWorktree` | Yes | 隔離 git worktree を作成して移動。`path` 指定で既存 worktree に入る。**（破壊的、v2.1.352。2026-12-19 巡回で反映）セルフホストランナーでは workspace trust 有効時に、サブモジュールやセッション開始時のリポジトリ以外を対象にすると拒否される** — 回避は `cd` を使うか、ランナーのラッパーで `--add-dir <path>` を足すこと。**複数リポジトリ / サブモジュールにまたがる worktree 運用をハーネスに組み込んでいる場合は、セルフホストランナー上で無言で失敗する** |
| `ExitWorktree` | No | worktree セッションを抜けて元ディレクトリへ戻る。`isolation: worktree` 等で既に自前の作業ディレクトリを持つサブエージェントには提供されない。**`permissions.blockWritesOutsideWorkingDirectories` 有効時は `EnterWorktree` とともに除去（または呼び出し拒否）される** |
| `Skill` | 一部のスキル | メイン会話内でスキルを実行。**`allowed-tools` / `disallowed-tools` / `hooks` を宣言するスキルは実行前に確認プロンプトが出うる**（v2.1.325。スケジュールタスクや `/loop` からの無人実行は `Skill(name)` の allow ルールで事前承認する — 2026-11-15 巡回で公式ツール一覧の権限列が「Some skills」に変更されたことを確認） |
| `Workflow` | Yes | 動的ワークフロー（多数のサブエージェントをバックグラウンドで統率し統合結果を返すスクリプト）を実行。**v2.1.248 でツール説明が約 5.7k → 約 1k トークンに縮小**され、スクリプト作成リファレンスは同梱スキル `workflow-authoring` へ移動 |
| `TaskCreate` / `TaskGet` / `TaskList` / `TaskUpdate` | No | タスクリストの作成・取得・列挙・更新。**モデルによっては既定で非提供**（§4 参照） |
| `TodoWrite` | No | セッションのタスクチェックリスト。`TaskCreate` 系に置き換えられ既定で無効。`CLAUDE_CODE_ENABLE_TASKS=0` で復帰 |
| `TaskOutput` | No | **v2.1.277 で削除**。バックグラウンドタスクの出力はタスクの出力ファイルパスを `Read` で読む（`taskOutputMaxChars` / `TASK_MAX_OUTPUT_LENGTH` も無効化） |
| `TaskStop` | No | バックグラウンドタスクを ID で停止。v2.1.198 以降はチームメイトや名前付きバックグラウンドエージェントも受け付ける |
| `ListAgents` | No | `SendMessage` の宛先になりうるエージェント一覧（セッション内サブエージェント、チームメイト、他のローカルセッション、Remote Control 接続中は他マシン／クラウドのセッション） |
| `SendMessage` | No | 他エージェント（チームメイト、agent ID / 名前で再開するサブエージェント、自分の他セッション）へメッセージ送信 |
| `ListConnectors` | — | **2026-12-23 巡回で収載（v2.1.354 の公式ツール一覧に追加）**。インストール済みの claude.ai コネクタを列挙する。**クラウドセッション限定** |
| `SearchMcpRegistry` | — | **2026-12-23 巡回で収載**。claude.ai コネクタをキーワード検索する。**クラウドセッション限定** |
| `SuggestConnectors` | — | **2026-12-23 巡回で収載**。`SearchMcpRegistry` の結果からコネクタを提案する。**クラウドセッション限定** |
| `ReadNotifications` | — | **2026-12-23 巡回で収載**。[MCP イベント](https://code.claude.com/docs/en/mcp.md#mcp-events)と、**クラウドセッション / Remote Control セッション**にキューイングされた通知を読む |
| `SubagentHandback` | No | **v2.1.271+**。サブエージェントの最終レポートを親会話へ納品するツール。**auto モード限定**で、Agent ツールがローカル実行する非フォークのサブエージェントに提供される（`tools` から外しても `disallowedTools` に入れても付与される）。このツール経由の納品では親の `tool_response.content` はレポートではなく短い注記になる。レポート本文はフック（`PreToolUse` / `PostToolUse` を `SubagentHandback` にマッチ）の `tool_input.message` で読める。端末 CLI / IDE 拡張 / クラウドセッション / **Agent SDK** で利用可。**納品前に auto モードの分類器がレポートをレビューする**（2026-11-03 ドキュメント改訂で確認） |
| `ListPlugins` / `SearchPlugins` | No | claude.ai アカウントで有効なプラグインの一覧 / プラグインカタログ検索。**クラウドセッションまたはデスクトップアプリが必要**（サードパーティプロバイダでは非提供）。2026-11-21 巡回で tools-reference 収載を確認 |
| `ListSkills` / `SearchSkills` | No | claude.ai アカウントで有効なスキルの一覧 / claude.ai スキル検索。提供条件は `ListPlugins` と同じ |
| `SuggestPluginInstall` / `SuggestSkills` | No | 追加可能なプラグイン / スキルの提案カードを表示。提供条件は `ListPlugins` と同じ |
| `propose_skills` | No | 提案スキルのカードを表示し、ユーザーがレビューして claude.ai アカウントに保存できる。クラウド Cowork セッション等の一部クラウドセッションで提供 |
| `SendUserFile` | No | セッションからユーザーへファイル送信（任意のキャプション付き）。v2.1.196 以降 `display` パラメータあり |
| `PushNotification` | No | デスクトップ通知（Remote Control 接続時はスマートフォンへのプッシュも）を送る |
| `ScheduleWakeup` | No | 自己ペースの `/loop` の次イテレーション時刻を 1 分〜1 時間の範囲で再スケジュール。**v2.1.319 以降、ターンが再スケジュールせずに終了したらループ終了**（従来はフォールバック wakeup をスケジュール。`CLAUDE_CODE_LOOP_KEEPALIVE=1` で旧挙動） |
| `RemoteTrigger` | No | claude.ai 上の Routines の作成・更新・実行・列挙。`/schedule` コマンドの実体 |
| `SendFeedback` | No | Claude Code へのフィードバックレポート（製品不具合／Claude 自身の挙動）を起草し、ローカルにキューする。送信はユーザーの操作を待つ。v2.1.238+（§6 参照） |
| `ReportFindings` | No | コードレビュー指摘を構造化リスト（file / summary / failure scenario）として報告し、Claude Code 側でレンダリングさせる |
| `ShareOnboardingGuide` | Yes | `ONBOARDING.md` をアップロードし、チームメイトが Claude Code で開ける共有リンクを返す。`/team-onboarding` から呼ばれる |
| `WebFetch` | Yes | URL の取得と抽出 |
| `WebSearch` | Yes | Web 検索 |
| `ToolSearch` | No | tool search 有効時にディファードツールを検索・ロード |
| `WaitForMcpServers` | No | バックグラウンドで接続中の MCP サーバーを待つ（セッション再起動なしにツールを使えるようにする） |
| `ListMcpResourcesTool` / `ReadMcpResourceTool` | No | MCP リソースの列挙 / URI 指定読み取り。列挙は MCP Apps の UI リソース（`ui://` 等、ホストアプリが描画するページ）を除外する |
| `EndConversation` | No | セッションを終了（§5 参照） |

---

## 3. ハーネス設計で押さえるべき挙動

### 3.1 Bash

- コマンドごとに別プロセス。**環境変数は持ち越されない**（`export` は次のコマンドに効かない）。永続化は `CLAUDE_ENV_FILE` か SessionStart フックで行う
- `cd` はプロジェクトディレクトリまたは追加作業ディレクトリの内側にいる限り持ち越される。**この持ち越しはユーザーの後続メッセージに対して実行するコマンドにも及ぶ**（ターンを跨いで永続。公式ドキュメント明文化）。**サブエージェントのセッションは作業ディレクトリ変更を持ち越さない**。外に出ると自動リセットされ結果に `Shell cwd was reset to <dir>` が付く。`CLAUDE_BASH_MAINTAIN_PROJECT_WORKING_DIR=1` で持ち越し自体を無効化
- シェル起動ファイル（`~/.zshrc` / `~/.bashrc` / `~/.profile`）のエイリアス・関数はセッション開始時にキャプチャされ利用可能
- タイムアウト: `BASH_DEFAULT_TIMEOUT_MS`（既定 2 分）と `BASH_MAX_TIMEOUT_MS`（既定 10 分の上限）。**per-command のタイムアウトは Claude が `timeout` 引数で指定する**ものでユーザーが個別設定するものではない
- 出力: 実行中は作業ファイルへストリーム。**5 GB 超で kill**。成功時はおよそ 30,000 文字までインライン、超過分はセッションディレクトリのファイルパス（64 MiB で切り詰め）+ 冒頭プレビュー。失敗時はおよそ 10,000 文字までインライン。`BASH_MAX_OUTPUT_LENGTH` で読み戻し量を変更可（既定 30,000、上限 150,000）。**v2.1.261 以降は `bashOutputMaxChars` 設定（最大 128,000 文字）でインライン上限そのものを引き上げられる**（インライン上限と読み戻しウィンドウを同時に設定し、設定すると `BASH_MAX_OUTPUT_LENGTH` は無視される）。バックグラウンドタスクの出力は `taskOutputMaxChars`（同じく最大 128,000 文字）で設定する
- **終了コード 1 が「正常な否定」として扱われるコマンド**: `grep`, `rg`, `egrep`, `fgrep`, `find`, `diff`, `test`, `[`, `git diff`, `git grep`。**このリスト外は exit 1 が情報的な否定でも失敗扱い**（`pgrep` / `jq -e` の no match、`cmp` のファイル相違等。2026-11-03 ドキュメント改訂で明文化）
- バックグラウンド化: `run_in_background: true`。タイムアウトに達したコマンドも自動でバックグラウンドへ移される。**（v2.1.349 で変更。2026-12-18 巡回で反映）長い `sleep` を含むコマンドもブロックされずに実行されるようになり、タイムアウト時またはユーザーがメッセージを送った時点でバックグラウンドへ移る**（全プロバイダ）。ただし**バックグラウンドへ移った `sleep` 入りコマンドに対しては `PostToolUse` フックが出力をほとんど / 全く受け取らない**。`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` で回避できるが**バックグラウンドタスク全体が無効になる**。**`sleep` を使う待機コマンドの結果を `PostToolUse` フックで検査するハーネスは成立しなくなるので、待機は `Monitor` ツールに寄せること**。**（v2.1.352 で範囲が拡大。2026-12-19 巡回で反映）`sleep` に限らず、サブエージェントからメッセージが届いた時点で1分以上動いているコマンドがバックグラウンドへ移される**（Bedrock / Vertex / Foundry、またはテレメトリオフ時。`claude -p` とセルフホストランナーは対象外）。**この経路で移されたコマンドについて `PostToolUse` フックは「出力なしの成功」を受け取る**ため、**サブエージェントを並走させるハーネスでは、1分を超える任意のコマンドの出力がフックから見えなくなりうる**。〔以下は v2.1.349 より前の記述〕ただし **`sleep` 始まりのコマンド**は自動バックグラウンド化されず停止される（2026-09-13 時点のリファレンス改訂で、以前記載されていた「`git` を含む」「完全にパースできない複合コマンド」の除外条件は削除され、`sleep` のみになった）。**v2.1.285 以降はバックグラウンドコマンドにも時間制限が適用**され、`timeout`（既定30分・最大2時間）に達すると停止し Claude に通知される（Bash / PowerShell 共通）。**v2.1.288 以降、この時間制限は無人セッション（`-p` / Agent SDK / CI / クラウド）限定**になり、ローカルの端末・デスクトップアプリ・VS Code セッションには制限がない（v2.1.288 より前は全セッションに適用）。制限はバックグラウンドに入った時点から起算され、フォアグラウンドから移行したコマンド（タイムアウト移行等）は移行時点から30分。`BASH_DEFAULT_TIMEOUT_MS` を 1800000（30分）超に設定すると既定を、`BASH_MAX_TIMEOUT_MS` を 7200000（2時間）超に設定すると最大を引き上げられる（どちらも短縮は不可。2026-10-02 巡回で tools-reference に詳細節化を確認）。`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` または bare モードで自動バックグラウンド化自体を無効化できる（タイムアウト到達コマンドは停止）。テキストプロンプトの `-p` 実行では既定・移行時とも**10分**（`--input-format stream-json` なら30分）。バックグラウンドへ移されたコマンド内の `cd` / `pushd` / `popd` / `chdir` は**持ち越されず**、結果に `Session cwd remains <dir>` が明記される（2026-11-03 ドキュメント改訂で確認）
- Linux / WSL では `CLAUDE_CODE_TOOL_MEMORY_LIMIT`（例 `4G`）で Bash / PowerShell、および **v2.1.246 以降は Monitor** ツールコマンド全体のメモリ上限を cgroup で設定できる。**セッション内の全コマンド合算**で、値変更の反映には再起動が必要（v2.1.246 より前は Monitor は上限外）
- v2.1.246 以降、`CLAUDE_CODE_TOOL_MEMORY_CGROUP_EXCLUDE` で Claude Code が起動する他種別のプロセス（`mcp` / `lsp` / `hooks` / `plugin` / `helper` / `agent`）も同じ上限の対象にできる。列挙した種別が**除外**され、それ以外は上限対象。`none` で全種別対象、`all-new` で Bash / PowerShell / Monitor のみ対象。未設定時の対象集合はサーバー配信の構成に従って変動する。権限ゲート系フック（およびそれが呼ぶ MCP サーバー）は常に除外される

- **（破壊的、v2.1.347、2026-12-16 巡回で反映）`xargs` 経由で実行されるコマンドは allow ルールの対象外になった**: `Bash(rm *)` / `Bash(sed *)` のような allow ルールは、`xargs` がそのコマンドを起動する場合をカバーしなくなり、**確認プロンプトになる（`claude -p` では拒否）**。パイプラインで一括処理させる前提の allow ルールは機能しなくなるため、ハーネス側では `xargs` を使わない形に書き換えるか、`Bash(xargs *)` 側を明示的に扱う設計へ見直す
- **（破壊的、v2.1.347）Agent SDK アプリと Claude Code GitHub Actions では、`$` やブラケット等のシェル構文を含む read-only Bash コマンドにも、アプリの許可または `Bash` allow ルールが必要**になった。従来 read-only 判定で素通りしていた `grep "$(...)"` 形式のコマンドが止まり得る
- **（v2.1.347）`rm` のガード新設**: macOS / Linux / WSL で、**ホームディレクトリ・ディスク全体・トップレベルのシステムディレクトリを対象とする `rm` を、スクリプト内から実行された場合でも拒否**する。セルフホストランナーと一時 config dir 使用時は無効
- **（v2.1.353）`find` の `-prune` ＋ `-delete` 併用が拒否されるようになった**（macOS / Linux。2026-12-20 巡回で反映）。`find` は `-prune` で除外したつもりのフォルダ内のファイルも `-delete` で消してしまうため（`-delete` が `-depth` を暗黙に有効化し `-prune` を無効化するという古典的な罠）、**両方を含む `find` コマンドは実行前に拒否される**。**ハーネス観点: クリーンアップ用スクリプトで `find . -path ./node_modules -prune -o -name '*.tmp' -delete` のような形を使っているハーネスは、`-exec rm {} +` 形式に書き換える必要がある**。このチェックのため Claude の `PATH` が変更されており、**Bazel 8 以前がユーザー権限で再ビルドする構成では `--action_env=PATH=<your PATH>` と `--host_action_env=PATH=<your PATH>` の設定が必要**

### 3.2 PowerShell

- 有効化条件: **Windows で Git Bash 無し** → 自動有効。**Windows で Git Bash 有り** → claude.ai / Console アカウントは既定 ON、Bedrock / Vertex / Foundry は `CLAUDE_CODE_USE_POWERSHELL_TOOL=1` が必要。**Linux / macOS / WSL** → オプトイン（PowerShell 7+ の `pwsh` が PATH に必要）
- **フックでシェルコマンドを検査する場合は `Bash|PowerShell` でマッチすること。`Bash` だけでは不十分**
- 関連設定は 3 系統: `defaultShell: "powershell"`（`!` コマンド）、コマンドフックの `shell: "powershell"`（ツール有効化に依存せず動く）、スキルフロントマターの `shell: powershell`（`` !`cmd` `` ブロック）
- プレビュー中の制限: PowerShell プロファイルは読み込まれない / Windows ではサンドボックス非対応
- PowerShell ツールの exit 1 正常扱いコマンド: `grep`, `rg`, `egrep`, `fgrep`, **`findstr`**, `git grep`, `git diff`（Bash 側のリストとは異なる）。`rg foo | Out-Null` のように複合すると `Error: Exit code 1` が表示されうるが失敗ではない。`where.exe` の no match、`fc.exe` / `diff.exe` の相違、`robocopy` の exit 1–7 も同様に失敗ではない
- **v2.1.296 以降、フックが `CLAUDE_ENV_FILE` で永続化した環境変数を PowerShell コマンドも受け取る**（2026-11-03 ドキュメント改訂で確認）
- **Bash の deny ルールは PowerShell ツールも無効化する（2026-10 ドキュメント改訂で明文化）**: Windows + Git Bash 環境では、設定ファイルや `--disallowedTools` の Bash deny ルール（`Bash(git push *)` のようなスコープ付きも、素の `Bash` も）が**セッションの PowerShell ツール自体を警告なしでオフにする**（`Bash` ルールは PowerShell ツールを制限しないため、deny の迂回を防ぐ措置）。PowerShell を残したまま Bash deny ルールを使うには、①`CLAUDE_CODE_USE_POWERSHELL_TOOL=1` を設定、または ②`PowerShell(git push *)` のようなスコープ付き `PowerShell` ルールを設定ファイルに追加する。ツール全体を外す Bash deny はセッションからシェルツールを失わせる

### 3.3 Read / Edit / Write

- Read は行番号付きで返す。トークン上限超過時は `PARTIAL view` 通知付きで先頭ページのみ返り、`offset` / `limit` で続きを読む。**`PARTIAL view` の読みは read-before-edit を満たさない**
- Read は画像（視覚コンテンツとして返る）・PDF（10 ページ超は `pages` で範囲指定、1 回 20 ページまで）・`.ipynb`（全セル + 出力、100 MB 超は拒否）に対応。**ディレクトリは読めない**。**PDF のページ範囲読みは poppler-utils の `pdftoppm` が必要**（macOS は `brew install poppler`、Debian / Ubuntu は `apt-get install poppler-utils`。無いと `pdftoppm is not installed` で失敗。2026-10 ドキュメント改訂で明文化）
- **`allow_large: true`（v2.1.296+）**: 既定の上限（1 回 25,000 トークン / ファイル全体 256 KB 拒否）を超えるテキストファイルを、`offset` / `limit` のページングなしで 1 回で読める。サイズはコンテキストウィンドウの残量に対して判定される。画像・PDF・ノートブックは従来の上限のまま（公式 tools-reference の「Large files」節に収載済み）
- Edit は正規表現でもファジーでもない**完全一致置換**。`old_string` はファイル内に**ちょうど 1 回**出現する必要がある（複数なら文脈を足すか `replace_all: true`）
- read-before-edit: Opus 4.6 / Haiku 4.5 以前は常に必須。新しいモデルは「読んでも権限プロンプトが不要」かつ「Read ツールが使える」場合に限り未読ファイルの上書きが可能（v2.1.228 以降。ノートブックと `PARTIAL view` は全モデルで必須）。**【2026-12-24 巡回で但し書きを収載】作業ディレクトリ外のファイルは、この条件を満たしても先に Read が必要な場合がある**（公式表現が「Newer models can overwrite a file they never read」から「Other models can overwrite an unread file ... Claude might still need to read a file outside your working directories first」に変わった）。**未読上書きを前提に `additionalDirectories` 外のパスを編集させる設計は成立しない**
- **読んだ後にディスク上で変更されたファイルも、`old_string` が現在の内容に完全・一意にマッチし、かつプロンプトなしで読めるなら編集できる**（2026-11-03 ドキュメント改訂で明文化）。結果に「ファイルには他の変更がある」旨の注記が付くので、周辺内容に依存する後続編集の前に再読する。stale な `old_string` や `replace_all` なしの複数マッチは従来どおり再読が必要
- **非 UTF-8 ファイル（2026-11-12 tools-reference 改訂で明文化）**: NotebookEdit は非 UTF-8 ファイルを編集できない。Edit も不可（例外: 先頭が little-endian UTF-16 BOM のファイル）。拒否対象は Windows-1252 / Shift-JIS 等のレガシーエンコーディング、バイナリ、不正バイト列入りの UTF-8（保存時に UTF-8 で書き戻すため U+FFFD 置換が起きる）。エラーは「エンコーディングを保つシェルコマンドで編集するか、UTF-8 変換をユーザーに確認せよ」と案内する。**Write での置換は可能**だが、新内容に U+FFFD が含まれる場合は拒否される（Read が表示した文字化けの書き戻し防止）。Write を実行すると UTF-8 で保存され**元のエンコーディングは失われる**
- Read は空ファイル・最終行超えの `offset` に対して通知を返す。**128 MB 超の画像は拒否**（リサイズして読み直す）。バイナリ扱いの拡張子（`.xlsx`, `.parquet`, `.heic`, `.zip` 等）は拒否し、対応スキルやシェルコマンドを提案する。`@` メンションされた拒否ファイルはパスのみ渡る
- **Bash での閲覧も read-before-edit を満たす**: `cat`, `nl`, `bat`, `batcat`, `head`, `tail`, `sed -n 'X,Yp'`, `grep`, `egrep`, `fgrep`, `rg` を単一ファイルにパイプ・リダイレクトなしで使った場合
- **`Read` の deny ルールにマッチするパスは Edit / Write も拒否される**（そこへの新規ファイル作成も含む）。Read / Edit の deny ルールは Claude Code が認識する Bash のファイルコマンド（`cat`, `head`, `tail`, `sed` 等）にも適用される。**2026-09-06 時点のリファレンスで `> file` / `< file` 等 Bash のリダイレクト先にも適用されることが明記された**。任意のサブプロセスには適用されないため、OS レベルで強制するにはサンドボックスを有効化する

### 3.4 Glob / Grep

- **v2.1.268 以降、macOS / Linux / WSL では Glob / Grep は既定ツールセットに含まれない**（Windows では従来どおり既定提供）。Claude は代わりに Bash ツールの `find` / `grep` で探索し、Claude のシェル内ではこの2コマンドは組み込みの **`bfs` / `ugrep`** として実行される。これらの探索もフック・権限ルールの対象になる
- macOS / Linux / WSL で Glob / Grep が復活する条件:
  - 起動時に `--tools` / `--allowedTools`（または Agent SDK の同等オプション）で `Glob` / `Grep` を指名する。`--allowedTools` はどちらか一方の指名で**両方**戻る。**設定ファイルの allow ルールにはこの効果はない**
  - deny ルール / `--disallowedTools` / `--restricted` でセッションから `Bash` が除去されている
  - サブエージェントが `tools` フィールドに `Glob` / `Grep` を列挙し `Bash` を持たない（そのサブエージェントのみ。`--agent` でメインセッションとして走る場合はセッション全体）
- Glob は更新時刻順、**100 件で打ち切り**（切り詰めフラグが Claude に見える）。**既定で `.gitignore` を尊重しない**。変更用の環境変数は `CLAUDE_CODE_GLOB_NO_IGNORE`（`false` で `.gitignore` 尊重）と `CLAUDE_CODE_GLOB_HIDDEN`（`false` でドットファイル除外）。いずれも `@` 補完・Grep・Read には影響しない
- Grep は ripgrep ベースで **POSIX grep ではなく ripgrep の正規表現構文**。`.gitignore` を尊重する（gitignore されたファイルはパスを直接指定すれば読める）
- **【2026-12-29 巡回で新規収載。偽の「0 件」の原因になる】Claude のシェル内の `grep`（組み込み `ugrep`）は、再帰検索からバイナリファイルと gitignore 済みファイルを除外する**（macOS / Linux / WSL の既定）。**「あるはずの文字列が 0 件」になったらまずこれを疑うこと**。それらも含めて検索させるには **`command grep -ra`**（システムの `grep` を実行）を使う。**`Grep` ツール（ripgrep）の gitignore 尊重とは別経路の除外**で、こちらはバイナリ除外も伴う点が異なる
- 出力モード: `files_with_matches`（既定） / `content` / `count`。`content` でマッチありパターンの最終マッチを超える `offset` を指定すると `No entries at this offset` が返る（「マッチなし」と誤読しない）。`count` は**ファイルごとのマッチ行数**とその合計（2026-12-17 巡回で訂正: 公式の記述が「match count per file」→「**number of matching lines** per file」に変わった。**改行にマッチしうる `multiline` パターンのときだけマッチ数を数える**）。合計は `head_limit` / `offset` による切り詰めに関係なく全件を数える（2026-11-03 ドキュメント改訂で確認）
- **権限判定は探索ディレクトリの存在確認より前に行われる**（Glob / Grep 共通、公式ドキュメント明文化）。[作業ディレクトリ](https://code.claude.com/docs/en/permissions#working-directories)外の存在しない `path` に対しても読み取り権限チェックは走るため、**パスに対して権限プロンプトが出たことはそのパスが存在する証拠にはならない**（情報漏洩を避けるための挙動）
- `pattern` / `path` に NUL バイトが含まれる場合はエラーを返し、Claude に除去を求める

### 3.5 WebFetch / WebSearch

- WebFetch は取得したページを小型・高速モデルで抽出プロンプトに対して処理する。**設計上ロッシー**——「ページに書かれていない」という結果は「プロンプトが聞かなかっただけ」の可能性がある
- **`localhost` やドットを含まないホスト名（イントラネットの裸の名前等）はリクエスト前に拒否**され、Bash の `curl` を案内するエラーが返る。1 回の呼び出しで読むのは**ページ内容の最大 100,000 文字**（v2.1.290 以降、超過時は未読量が結果に示され続きを取得できる）。`User-Agent` は `Claude-User` で始まり、`Accept` ヘッダーは Markdown を優先する（2026-11-03 ドキュメント改訂で確認）
- HTTP は HTTPS に自動昇格。**別ホストへのリダイレクトは追わず**、元 URL とリダイレクト先を返すので Claude が 2 回目の呼び出しをする
- レスポンスは既定 15 分キャッシュ（v2.1.233 以降 `CLAUDE_CODE_WEBFETCH_CACHE_TTL_MS` で変更可）
- **v2.1.268 以降、ダウンロードに既定 5 分（300 秒）の期限**がある（リダイレクト追跡込み）。期限内に完了しないと deadline エラーで失敗する。`CLAUDE_CODE_WEBFETCH_DEADLINE_MS` で変更、`0` で無効化（数字のみ受け付け、それ以外の表記は既定値のまま）
- Manual（`default`）/ `acceptEdits` モードでは取得前にプロンプトが出るが、権限ルールが既に allow / deny しているドメインと**組み込みの事前承認ドキュメントドメイン集合**はプロンプトなしで処理される。明示的な `WebFetch(domain:...)` ルール（deny / ask / allow）は事前承認集合より優先する。ルールが何を許可していても、取得は先に **WebFetch ドメイン安全性チェック**を通る
- プロンプトの選択肢は 3 つ: **Yes**（今回限り。同一ドメインでも次回また聞かれる）/ **Yes, and don't ask again for `<domain>`**（そのリポジトリの `.claude/settings.local.json` に `WebFetch(domain:...)` allow ルールを保存。`allowManagedPermissionRulesOnly` が有効な組織ではこの選択肢は非表示）/ **No, and tell Claude what to do differently**
- 事前に許可するには allow ルール `WebFetch(domain:example.com)`。`WebFetch(domain:*)` で全ドメイン許可。`auto` / `bypassPermissions` モードはプロンプトをスキップするが、明示的な `ask` ルールに合致するドメインは例外
- **サンドボックスは組み込みの事前承認ドキュメントドメイン集合を継承しない**。サンドボックスコマンドからプロンプトなしで到達させたいドメインは `sandbox.network.allowedDomains` に追加するか `WebFetch(domain:...)` ルールで許可する（サンドボックスは後者も尊重する）。逆方向は成立せず、WebFetch はサンドボックスの allowlist を読まない
- サンドボックスが解釈する `WebFetch(domain:...)` のワイルドカードは先頭 `*.`（`*.example.com`）と裸の `*`（v2.1.186 以降）の 2 形式のみ。`example.*` のような他の位置のワイルドカードは WebFetch 自体にはマッチするがサンドボックスには効かない
- WebSearch は結果のタイトルと URL のみ返し**ページ本文は取得しない**。1 回の呼び出しで最大 8 回のバックエンド検索を行いうる。`allowed_domains` / `blocked_domains` は併用不可
- **セッションあたり最大 200 回**（メイン会話と全サブエージェント合算）。`CLAUDE_CODE_MAX_WEB_SEARCHES_PER_SESSION` で引き上げ可能だが**無効化はできない**。**v2.1.290 以降、対話ターミナルセッションでは約100回/時で回復**（`CLAUDE_CODE_WEB_SEARCH_REFILLS_PER_HOUR` で回復レート変更可。2026-10-09 ドキュメント改訂で tools-reference に正式収載）。`/clear` でもリセットされるが、サブエージェントを生めるワークフロー等が clear を生き残る場合はカウント持ち越し
- WebSearch の権限ルールは specifier を取らない。`allow` / `deny` に裸の `WebSearch` を書く形のみ
- WebSearch の入力に **`mode` フィールド**（v2.1.282+、2026-10-30 hooks リファレンス改訂で収載）: `"standard"` で軽量検索、`"extended"`（既定）でフル検索。`mode` を送らないセッションもあり、その場合はフル検索
- **WebFetch の可用性（2026-10 ドキュメント改訂で「WebFetch availability」節新設）**: v2.1.285 以降 `CLAUDE_CODE_DISABLE_WEB_FETCH=1` でオフにできる。Team / Enterprise の claude.ai アカウントで LLM ゲートウェイを経由しないセッション（およびプランを判別できないセッション）では、セッション開始時に `api.anthropic.com` から取得する**組織ポリシー**にも依存し、ポリシーが読めるまで WebFetch は保留される。欠けている場合は `/status` の `Organization policy` 行を確認（セッション外では `claude doctor`）。許可ポリシーがロードされ次第、再起動なしでツールが戻る
- **WebFetch と artifact リンク**: URL が claude.ai の artifact リンクの場合、artifact 自体を読む承認を求めることがある

#### web-fetch サブエージェント（2026-11-22 tools-reference 全面改稿で新設収載）

- **v2.1.287 以降、claude.ai アカウントでサインインしたセッションでは、組み込みの `web-fetch` サブエージェントがページを読む**。Claude は Agent ツールで `web-fetch` に URL と質問を渡し、サブエージェントが WebFetch を呼んでページを読み、答えを返す
- このモードでは**メイン会話・フォーク・agent teams の teammates は `WebFetch` ツール自体を持たない**（Agent ツールで起動した他のサブエージェントは WebFetch を呼べる）。`system/init` イベントでは `agents` に `web-fetch` が載り `tools` に `WebFetch` が載らない
- **実行モデルは既定で `haiku` エイリアスの指すモデル**。使えない場合（`availableModels` で除外等）は起動元会話と同じモデル。`availableModels` のフォールバック順序ルールの対象外
- サブエージェントが読むのは**約 48,000 文字まで全文**（Claude 自身が WebFetch を呼ぶ場合は先頭 100,000 文字）
- **オフになる構成**: `Agent(web-fetch)` の deny ルールで明示オフ / **LLM ゲートウェイ経由（v2.1.330+）** / feature flags を取得しない構成（Bedrock、`DISABLE_TELEMETRY` 等）。オフ時は Claude 自身が WebFetch を呼び、バックグラウンドタスク用モデルがページを読む
- **ハーネス設計上の注意**:
  - `WebFetch` の権限ルールと `WebFetch` マッチの `PreToolUse` / `PostToolUse` フックはサブエージェント経由の取得にも適用される
  - **`SubagentStart` / `SubagentStop` フックは managed settings のもののみ実行**。それ以外の場所のフックは `WebFetch` マッチの `PreToolUse` / `PostToolUse` で代替する
  - サブエージェントは **CLAUDE.md（managed 含む）なしで起動**。取得先の制限は CLAUDE.md 指示でなく `WebFetch` 権限ルールで行う
  - `PostToolUse` で `WebFetch` 結果をパースするフックは、**サブエージェント経由だと結果がページ本文、Claude 直呼びだと質問への回答**になるため両対応が必要
  - `Agent` 呼び出しを一律ブロックする `PreToolUse` フックがあるとページが取得されない → サブエージェントをオフにする
  - ターミナルでは権限プロンプトのタイトルが `Fetch · from the web-fetch agent`、`Received` 行はサイズのみ表示

### 3.6 Agent（サブエージェント）

- `tools` / `disallowedTools` の解決順: 両方未設定 → サブエージェントに提供されうる全ツールを継承 / `tools` のみ → 列挙されたものだけ / `disallowedTools` のみ → 親のツールから除外 / **両方設定 → `disallowedTools` が優先**
- **`disallowedTools` に specifier 付きエントリ（例 `Bash(git push *)`）を書いても、マッチするコマンドだけでなくツール全体が除去される**（2026-09-13 リファレンス改訂で明文化）。Bash を残して特定コマンドだけ塞ぎたい場合は settings の `permissions.deny` に Bash deny ルールを書く（メイン会話とサブエージェント双方に適用される）
- いずれの場合も「サブエージェントに提供されうるツール」の範囲に制限される。`tools` に書いても提供対象外のツールは付与されない
- **`tools` リストの全エントリが使用可能なツールにマッチしない場合、Agent ツールはサブエージェントを起動せずエントリ名入りのエラーを返す**（errors.md「Agent would be spawned with zero tools」参照。2026-11-03 ドキュメント改訂で確認）
- **Agent 呼び出し自体は権限プロンプトを出さない**。サブエージェント側の個々のツール呼び出しが権限ルールで判定される
- v2.1.186 以降、バックグラウンドサブエージェントの権限プロンプトもメインセッションに出る。どのサブエージェントの要求かが表示され、Esc はそのツール呼び出しだけを拒否する（サブエージェントは止まらない）。全停止ショートカット `Ctrl+X Ctrl+K`（3 秒以内に 2 回押しで確定）は、バックグラウンドサブエージェントの権限プロンプト表示中でも押せる（2026-10-06 ドキュメント改訂で明文化）
- ターン数上限はサブエージェント定義の `maxTurns`
- **v2.1.292 以降、Agent ツールの入力に `effort` パラメータ**があり、呼び出し側（Claude）が指定した effort レベルでサブエージェントを実行できる（サブエージェント定義 frontmatter の `effort` とは別経路。定義側の指定は従来どおり有効）

### 3.7 LSP

- **言語用の code intelligence プラグインをインストールするまで非アクティブ**。設定は Claude Code ではなくプラグインから取得する。**Windows では Git Bash がインストールされている場合のみ利用可能**（2026-10 ドキュメント改訂で明文化）
- ファイル編集ごとに型エラー・警告を自動報告するため、別途ビルドを走らせずに Claude が修正できる
- セッション中に一度でも言語サーバーが使えた場合、そのセッションの残りではツールはアクティブなまま。起動できないファイルへの LSP 呼び出しは個別にエラー結果を返す
- **v2.1.280 以降、バックグラウンドサブエージェントも LSP を使用可能**（バックグラウンドサブエージェントが保持する組み込みツールリストに LSP が追加された）
- 2026-11-21 の sub-agents ページ改訂で、バックグラウンドサブエージェントが保持する組み込みツールに **`ListPlugins` / `ListSkills` / `SearchPlugins` / `SearchSkills`** が追加された（保持リスト: Read, Grep, Glob, LSP, Bash, PowerShell, Edit, Write, NotebookEdit, WebFetch, WebSearch, TodoWrite, Skill, ToolSearch, EnterWorktree, ExitWorktree, Monitor, TaskStop, SendMessage, Artifact ＋これら4種。MCP ツールは全保持、`SubagentHandback` は報告経路なら保持）。また tools-reference 改訂で **`tools` のみ指定のサブエージェントでも `memory` 有効時は Read / Write / Edit が自動付与**されることが明文化された

---

## 4. Task 系ツールの提供条件

**v2.1.268 で提供条件が「除外リスト」から「提供リスト」に反転した**:
`TodoWrite`, `TaskCreate`, `TaskGet`, `TaskUpdate`, `TaskList` は
**Claude 3.x / Opus 4.0–4.7 / Sonnet 4.0–4.6 / Haiku 4.5 でのみ既定提供**される。
それ以外のモデル——Opus 4.8 / Sonnet 5 / Fable 5 / Mythos 5 系に加え、
**LLM ゲートウェイ経由のカスタムモデル名など Claude Code が認識しないモデル ID も含む**——では
オプトインしない限り提供されない
（v2.1.233〜2.1.267 は「Opus 4.8 / Sonnet 5 / Fable 5 / Mythos 5 以降で除外」という除外リスト方式だった）。

オプトイン方法:

- 起動前に `CLAUDE_CODE_ENABLE_TODO_TOOLS=1` を export（全モデル・全プロバイダで提供される）
- `--allowedTools` にツール名を挙げる（例 `claude --allowedTools TaskCreate`）
- `--tools` に列挙する（セッションの組み込みツールを列挙したものだけに制限する点に注意）
- Agent SDK では `allowedTools` / `tools` オプションが同様に働く

例外: **バックグラウンドセッションと Claude Code on the web では、モデルに関わらず常に提供される**。

サブエージェントには**親セッションが持っている場合にのみ**提供される（サブエージェントが別モデルでも同じ）。
インプロセスのチームメイトも親セッションに追随するが、独立ペインで動くチームメイトは自身のモデルの規則に従う。

---

## 4.4 動的ワークフロー（`Workflow`）の権限と再開（ドキュメント改訂）

**起動時の権限**:

| 権限モード | プロンプトのタイミング |
|:--|:--|
| Auto | 初回起動のみ。**Yes** はユーザー設定に同意を記録し以降はプロンプトなし。ultracode 有効時は完全にスキップ |
| Manual / accept edits | 毎回（そのプロジェクトのそのワークフローに **Yes, and don't ask again** を選んだ場合を除く） |
| Bypass permissions | プロンプトなしで即実行 |
| `claude -p` / Agent SDK | プロンプトを出さない |

- **Yes, and don't ask again for `<name>` in `<path>`** は、同梱 / 保存済み / プラグインのワークフローを名前で実行したときだけ提示される（Claude がその場で書いたスクリプトには出ない）
- `claude -p` / Agent SDK では Workflow ツール呼び出しがセッションの通常の権限評価を通るため、deny ルール・ask ルール・`dontAsk` モードがそのまま適用される。起動を許可する手段は次のいずれか: allow ルールの `Workflow`（全ワークフロー）または `Workflow(<name>)`（保存済みワークフローを名前指定） / auto モードの分類器 / bypass permissions モード / `allow` を返す `PreToolUse` フック / `--permission-prompt-tool`（SDK では `canUseTool` コールバックか `PermissionRequest` フック）
- **ワークフローが起動するサブエージェントは、ユーザーの権限ルールを使い、権限モードは[サブエージェントの権限モード決定規則](https://code.claude.com/docs/en/sub-agents#permission-modes)に従う**（従来記載の「常に `acceptEdits` で動く」は現行仕様ではない）。長時間実行でプロンプトを避けたい場合は、エージェントが必要とするツールを事前に allow ルールへ入れる

**`ultracode` キーワードの有効範囲（2026-10 ドキュメント改訂で「Where the keyword works」節新設）**: `ultracode` キーワード（および "use a workflow" / "run a workflow" 等の自然言語での直接依頼）がオプトインになるのは**ユーザーが自分でタイプしたプロンプトのみ** — 対話プロンプト・IDE 拡張パネル・Remote Control クライアント・キーボード入力の `origin` を `{kind: "human"}` とスタンプする Agent SDK アプリ。以下の経路ではワークフローを起動**しない**: `-p` で渡したプロンプト、human スタンプなしの SDK プロンプト、スケジュールタスクのプロンプト、webhook ペイロードや PR コメントのリレー。誤ってトリガーした場合は macOS で `Option+W`（Windows / Linux は `Alt+W`）、またはハイライトされたキーワード直後にカーソルがある状態で backspace を押して解除。キーワードトリガー自体を止めるには `/config` の「Ultracode keyword trigger」をオフにする。

**ランタイム制約（2026-11-15 巡回で収載）**:

- 同時実行エージェント数の既定は **16**（CPU の少ない環境・コンテナではさらに減る。`CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS` で 1〜256 に変更）
- `parallel()` / `pipeline()` は 1 コールあたり **4,096 件**まで（超過はエラー）。1 ランの合計エージェント数は **1,000** まで
- **`Large workflow` 警告の発火条件**: 25 エージェント超、または予測トークン 150 万超（サイズガイドラインを自分で選ぶとそのエージェント数が 25 の閾値を置き換える。ultracode 有効時は警告なし）
- **スクリプト内で `Date.now()` / `Math.random()` / 引数なし `new Date()` は throw する**（再開時の再現性担保。タイムスタンプ等は `args` 経由で渡す）
- **エージェントのストール自動再起動**: 出力が止まったエージェントはアテンプトを打ち切り同一プロンプトで再実行される（進捗ビューに `(retry 1)` 等と表示、**最大5回再起動**。6回とも失敗すると `agent stalled on all 6 attempts` 等のエラー）。判定時間は `agent(prompt, { stallMs })` か `CLAUDE_ASYNC_AGENT_STALL_TIMEOUT_MS`（ワークフロー外のサブエージェントにも適用）で延長できる
- `agent()` は auto mode 分類器のブロックに加え、**停止操作・回復不能な API エラーでも `null` を返す**
- **利用上限でランごと一時停止し、リセット後に自動再開する**（v2.1.271+、Desktop の Code タブは v2.1.319+。`autoContinueAtUsageLimit` に従う）。一時停止しないケース: `-p` / SDK / バックグラウンドセッション / Remote Control / agent team teammate / スケジュールタスク、`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` 設定時、リセットまで 24 時間超の場合。3 回目の上限到達でランは失敗する
- **再開時、利用上限で失敗したエージェント（v2.1.318+）**は「失敗」と別扱いで、完了済みエージェントは保存結果を返し後続の全再実行を引き起こさない（失敗後に別エージェントが結果を返していた場合を除く）

**保存と配布**: `/workflows` でランを選択して `s` を押すと保存ダイアログが開く（Tab で保存先切替）:

- **プロジェクト**: `.claude/workflows/`（リポジトリをクローンした全員と共有）
- **パーソナル**: `~/.claude/workflows/`（全プロジェクトで自分だけ利用可。`CLAUDE_CONFIG_DIR` 設定時はそのパス配下の `workflows/`。ダイアログに解決済みパスを表示）

保存後は両配置とも以後のセッションで `/<name>` として実行できる。**symlink チェック**: 保存先に symlink があると書き込まずエラー表示。プロジェクト配置は `.claude`・`.claude/workflows`・対象ファイルのいずれかが symlink なら拒否。パーソナル配置は対象ファイル自身が symlink の場合のみ拒否（dotfiles ツール管理の `~/.claude` ディレクトリは許容）。v2.1.216 より前はリンクを辿って選択外の場所に書き込みうるバグがあった。**モノレポ**: プロジェクト保存は作業ディレクトリからリポジトリルートまでの間で**既存の最も近い** `.claude/workflows/` に書き込む（1つもなければルートに作成）。ロードもそのパス上の全 `.claude/workflows/` から行われ、同名は作業ディレクトリに最も近いものが勝ち、プロジェクトとパーソナルの同名はプロジェクトが勝つ。**プラグイン配布**: プラグインルートの `workflows/` ディレクトリ（またはマニフェストの `workflows` フィールドで別パス指定）に置くと `/<plugin>:<name>` の名前空間付きで実行できる。

**保存済みワークフローへの入力（`args`）**: 保存済みワークフローは `args` パラメータで入力を受け取れ、スクリプト内では **`args` という名前のグローバル**として読める。Claude は構造化データとして渡すため、配列 / オブジェクトのメソッドをパースなしで直接呼べる（例: `Run /triage-issues on issues 1024, 1025, and 1030` → リストが渡る）。省略時は `undefined`。

**停止したランの再開**:

- 一時停止したランは `/workflows` で選択して `p`。停止したランは同じスクリプトでの再起動を Claude に依頼する。エージェント開始順にリプレイされ、各エージェントは以下のいずれかになる:
  - **完了済み**: 保存結果を返す。ただし前回とプロンプトが異なる最初のエージェント（スクリプト編集や先行エージェントの結果変化による）は再実行され、**それ以降のエージェントは完了済みでも全て再実行**される
  - **停止時に実行中だったもの**: 最初からやり直し（ラン全体の停止は「失敗」扱いにならない）
  - **失敗したもの**: 再実行され、それ以降に開始したエージェントも完了済みを含め再実行。`/workflows` で個別エージェントを選んで `x` で止めた場合は「失敗」扱い
- fan-out の途中で失敗すると、完了済みの作業まで再実行される（A・B・C・D の順で開始し B が失敗すると、A はキャッシュ、B・C・D は再実行）
- **`schema` を渡した `agent()` の検証**（公式ドキュメント明文化）: Claude Code はサブエージェント起動前にスキーマを検査し、**自己矛盾を証明できる場合は起動せずエラー**にする（例: `additionalProperties: false` が排除しているキーを `required` に含める）。出力が 5 回試行しても検証を通らない場合は最後の検証失敗を含むエラーで失敗する。試行回数は `MAX_STRUCTURED_OUTPUT_RETRIES`（既定 5 = 初回 + 4 リトライ）で変更できる
- **Auto Mode では分類器が `agent()` 呼び出しをサブエージェント起動前にブロックできる**。ブロックされた呼び出しは `null` を返し、理由がランの進捗ビューに表示される（`pipeline()` は各 `null` を結果配列に残すので `.filter(Boolean)` が必要）。また auto モードでは、スクリプトが `agent()` に渡すプロンプトは「スクリプトが計算したテキスト」としてマークされ、分類器のレビューで**ユーザーからの依頼としては扱われない**（2026-10 ドキュメント改訂で明文化）

**ultracode 有効時の緩和（2026-10 ドキュメント改訂で明文化）**: ultracode をオンにすること自体が大規模ランへのオプトインであるため、①`Large workflow` 警告は出ない、②Agent ツールで起動するサブエージェントに同時実行サブエージェント上限が適用されない、③auto モードでの初回ワークフロー起動承認もスキップされる。サブスクリプションプランではワークフローのトークンが利用上限を消費するため、ultracode オンのセッションは同じ作業でもセッション / 週次上限に早く到達する。

**ワークフロー無効化と ultracode（2026-10 ドキュメント改訂）**: ワークフローを無効化すると ultracode も利用不可になり、`/effort` から **Ultracode** トグルが消える（進行中のランは継続）。ultracode 単体を禁止する managed 設定は存在せず、組織の effort キャップは ultracode セッションの effort レベルを下げるだけで ultracode 自体はオフにしない。
- **停止したランの再起動制限**: 停止したランのエージェントプロセスがまだ終了していない場合、Claude Code は再起動を拒否する（同じエージェントの二重実行を防ぐため）。停止したランはプロセスが残っている間タスクパネルに残り、再度停止するとプロセスに再シグナルされる
- **クラウドセッション**: ランの結果はセッションの会話履歴とともに保存され、VM が回収されても残る。セッションを再度開いてワークフローの再起動を依頼すれば、完了済みエージェントは保存結果を返す。ローカル・クラウドいずれでも、**保存結果が全く見つからない場合の再起動は勝手にやり直さず `nothing to resume` エラーで失敗する**
- 再開できるのは**同一 Claude Code セッション内**。セッションをバックグラウンド化した場合は背景セッションで同様にリプレイして継続する。ワークフロー実行中に Claude Code を終了する場合、agent view が有効なら終了ダイアログに `Move to background and exit` が出て同様に引き継がれる。`Exit and stop tasks` を選ぶ／選択肢が出ない場合はセッションと共に停止するが、保存結果は `~/.claude/projects/` 配下のセッションディレクトリに残るため、`claude --resume` で再開したセッションからワークフロー再起動を依頼すればリプレイできる（新規セッションはリプレイ対象がなく最初から実行）

---

## 4.5 制限モード（`--restricted` / `CLAUDE_CODE_RESTRICTED=1`）

v2.1.248 以降。共有マシン上で評価ハーネスが `claude` を駆動し、そのマシンのコマンド実行やユーザー／プロジェクト設定の読み取りをさせたくない用途向け。

制限内容:

- **コマンド・コードを実行する組み込みツールと `WebFetch` を削除**。`--tools` で**個別に名指し**した場合のみ復活し、`default` プリセット経由では復活しない
- 組み込みファイルツールを[ワーキングディレクトリ](https://code.claude.com/docs/en/permissions#working-directories)内に閉じ込める
- **managed 設定と `--settings` のみ**を読み、user / project / local の設定ファイルは読まない
- `bypassPermissions` を拒否する（`setMode` による `bypassPermissions` への切り替えも no-op になる）

`CLAUDE_CODE_RESTRICTED` は**起動環境からのみ**読まれ、設定ファイルの `env` ブロックでは無視される。

---

## 5. `EndConversation`

Claude がこのツールを使うのは 2 つの場合のみ:

- 継続的な暴言的入力に対する最終手段（会話の方向転換を試み、事前のメッセージで明確に警告した後）
- ユーザーが明示的にデモを求め、セッション終了に同意した場合

一般的な苛立ち・罵倒・タスクの難航は該当しない。有害コンテンツの要求も該当せず、その場合は Claude は**拒否する**のであって会話を終了しない。

終了後、対話セッションはロックされ、`/clear` / `/resume` / `/help` / `/exit` / `/feedback` 以外は
`Claude ended this conversation. Start a new session (or /clear) to continue.` を返す。
`-p` の非対話モードで終了済みセッションを resume するとエラーで exit code 1 になる（スクリプトが成功と誤読しないため）。

**ハーネス設計上の注意**: このツールは権限プロンプトを出さず、`PreToolUse` フックも走らない。
他にツールが 1 つでも残っている限り **deny / ask ルールでブロックすることもできない**。
例外: deny ルールが**他の全ツールを除去し、かつ `EndConversation` にもマッチする場合**（`"*"` 等）は、
allow ルールで `EndConversation` を明示しない限りこのツールも除去される
（他の全ツールを除去しても `EndConversation` にマッチしない deny はツールを残す。2026-11-03 ドキュメント改訂で明文化）。
サブエージェントには決して提供されない。メイン会話のツールリストを共有するバックグラウンドタスクからは見えるが、
そこで呼んでも何も終了しない。

提供条件（すべて満たす場合のみ出現）: v2.1.213 以降 / モデルが Opus 4.8・Sonnet 5・Fable 5 かそれ以降の同系統 /
対話ターミナルセッション（IDE 統合ターミナル内の `claude` を含む） / `--bare` でない /
Bedrock・Claude Platform on AWS・Vertex・Foundry・**クラウドゲートウェイ経由サインインのセッション**ではない（2026-11-03 ドキュメント改訂でゲートウェイ除外を確認）。
非対話 `-p`、Agent SDK、GitHub Actions、Claude Code on the web では提供されない。**【2026-12-24 巡回で変更を検出】提供外リストから「VS Code 拡張パネル（自前の CLI を同梱）」が削除された**ため、**VS Code 拡張パネルでは提供されうる**。あわせて条件全体が「In the CLI, ...」という前置きで囲われたため、**この条件表はあくまで CLI についてのもの**で、Desktop アプリの可否は本文から読み取れなくなった。

---

## 6. `SendFeedback`（Claude 起草フィードバック）— **2026-12-07 に廃止**

> **（2026-12-18 巡回で反映）本機能は 2026-12-07 に削除された。**
>
> `SendFeedback` ツール、ドラフトカード、`/feedback` のドラフトキューがすべて廃止され、設定キー `feedbackDrafts` と環境変数 `CLAUDE_CODE_SEND_FEEDBACK` も同時に削除された（公式ドキュメントは該当節を WARNING ブロックに置き換え）。フィードバックは `/feedback` でユーザー自身が書いて送る形のみになった。
>
> **未送信のドラフトは `~/.claude/feedback/drafts/` に JSON として残る**。最終保存から 30 日（`cleanupPeriodDays` がそれより短ければその期間）で自動クリーンアップの対象になる。
>
> **ハーネス観点**: `feedbackDrafts` / `CLAUDE_CODE_SEND_FEEDBACK` を managed settings や `env` ブロックに書いているハーネスは**無効キーを抱えている**状態なので削除すること。`SendFeedback` を対象にした権限ルールやフック matcher も同様に無効。

## 参考リンク

- Tools reference: https://code.claude.com/docs/en/tools-reference
- 権限ルール: https://code.claude.com/docs/en/permissions
- サブエージェント: https://code.claude.com/docs/en/sub-agents
- Hooks: https://code.claude.com/docs/en/hooks
