# Claude Code 変更一覧

公式changelogを端的にまとめたもの。マイナーバグ修正は省略。
公式: https://code.claude.com/docs/en/changelog

最終更新: 2027-01-02（**新リリースなし。v2.1.358（2026-12-24）のまま**。追跡 239 URL のうちハッシュが動いたのは 21 件で、**16 件は HTML / API ホストの churn、3 件は画像 CDN のビルドハッシュのみ**、`code.claude.com/docs/en/*.md` の**実変更は 2 件**（`llms.txt` も同一、索引 449 件に増減なし）。**(1) 【唯一の実変更】claude.ai の managed settings エディタは「スキーマエラー」を出しても保存してよい** — 保存ボタンのラベルが **`Update with errors` / `Add with errors` の2種から `Save with errors` 1本に置き換えられ**、判断条件が明文化された（下線部が正規の[設定値](https://code.claude.com/docs/en/settings-reference.md#all-settings)または[フックイベント](https://code.claude.com/docs/en/hooks.md#hook-events)で、かつキーの重複でないなら保存してよい。検証は Claude Code 側がロード時に行う）。`Errors detected in schema. Settings may not work as expected.` が `errors` ページの一覧にも追加された。**エディタのスキーマ遅延と本当の設定ミスは、エディタの表示では区別できない**点がハーネス運用上の肝。**残りの成果はすべて未突合在庫（50 → 45 件）の消化と断定行検査**で、**「未突合＝誤りの在庫」仮説は7回連続で成立**した。**(2) 【specs に1文字も無かった機構】スタンドアロンサンドボックスランタイム `srt`（`@anthropic-ai/sandbox-runtime`）を新規収載** — Claude Code 自体を外側からサンドボックスに入れて起動する別パッケージで、単体 MCP サーバーの隔離にも使える。**最重要の2点**: ①**`~/.srt-settings.json` が存在せず `--settings` も渡さないとき、ランタイムは止まらずに起動する**（ネットワーク遮断・書き込みは組み込みパスのみ。公式が「きれいに起動したことを設定が読まれた証拠と取るな」と明記。**一方、ファイルが存在して空・不正なら起動を拒否する**という非対称）、②**Linux / WSL2 の必須 deny リストは起動時に1回だけ構築され、セッションが後から作ったもの（`git init` / `git clone` / スキャフォールディング）を一切カバーしない**（macOS は書き込み時判定なのでカバーする）。**＝ Linux / WSL2 の無人実行では、セッション中に作った新リポジトリの `.git/hooks` や `.claude/` が書き込み可能になりうる**。**(3) 【沈黙する権限昇格の検出法】サンドボックスが起動に失敗していてもシェルコマンドは走る** — 合図は **`/sandbox` が Dependencies タブしか出さない**か **`/status` に `Sandbox not running`** が出ること。**`sandbox.failIfUnavailable` を設定していない無人セッションは、サンドボックスが落ちたまま完走しうる**。あわせて Linux / WSL2 で消え残る 0 バイトのマスクファイルが**後のセッションでも同名ファイルの作成を失敗させ続ける**ことを収載。**(4) 【公式 3 層・specs は 1 層しか持っていなかった】MCP ツール呼び出しの時間制限** — サーバーエントリの `timeout`（1000 以上。**進捗報告中でも打ち切り**、`MCP_TOOL_TIMEOUT` を上書き）／ `MCP_TOOL_TIMEOUT`（サーバー横断。**未設定なら約 28 時間**）／ `CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT`（`0` で無制限）。**既存記述の「アイドル既定は5分」は誤りで、正しくは stdio 30 分・HTTP / SSE / WebSocket / claude.ai コネクタ 5 分**（IDE / SDK のインプロセスサーバーは上限なし）。**(5) Claude Approvals を切る順番を誤ると、必須チェックが残ってマージをブロックする** — GitHub App の停止・アンインストール・組織リンク解除を**先にやってはいけない**。あわせてカスタム分類器の `budget` キーと、**`Claude Code Review` 行が上限なしで始まりうる**ことを収載。以下は 2027-01-01 巡回時の記録。（**新リリースなし。v2.1.358（2026-12-24）のまま**。**追跡 239 URL のうちハッシュが動いたのは 12 件で、その全件が HTML / API ホストの churn。`code.claude.com/docs/en/*.md` の実変更は 0 件**（`llms.txt` も同一、索引 449 件に増減なし）。**Claude Code 側の仕様変更はこの回もゼロ**だが、**mapping/ に書かれていた「Claude 側にはない」という断定3件が誤りと判明し、その反証はいずれも `specs/claude/` に既に収載済みだった**（＝外部取得は不要だった）: **①OpenTelemetry**（`OTEL_EXPORTER_OTLP_*` / `OTEL_LOG_*` 等 12 キー以上と `otelHeadersHelper` が `specs/claude/configuration.md` にある）、**②サブプロセスの環境変数制御**（`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` と `sandbox.credentials.envVars`。**Claude は変数名だけでなく値の形でも認証情報を判定し、`GITHUB_TOKEN` / `GH_TOKEN` は `gh` を壊さないため意図的に残す**。Linux では Bash subprocess を独立 PID 名前空間で動かすため `ps` / `pgrep` / `kill` がホストのプロセスを見られなくなり、Linux / WSL2 ではサンドボックスの既定の認証情報隠蔽が無効化される）、**③ガーディアン相当のレビュー機構**（Auto Mode のサーバーサイド分類器と `autoMode` の `soft_deny` / `hard_deny`）。**④クラウド実行**も「Claude にはなし」としていたが、クラウドセッション／クラウド環境があり制約の形が違うだけだった。以下は 2026-12-31 巡回時の記録。（**新リリースなし。v2.1.358（2026-12-24）のまま**。**追跡 239 URL のうちハッシュが動いたのは 19 件で、その全件が HTML / API ホストの churn。`code.claude.com/docs/en/*.md` の実変更は 0 件**（`llms.txt` も同一、索引 449 件に増減なし）。**Claude Code 側の仕様変更はこの回ゼロ**で、成果はすべて Codex 側（specs/codex/changelog.md 参照）と自リポジトリの訂正に向かった。**手順面の収穫が1点**: `noise` 機構が **19 件を「全件 REAL」と報告し、同時に「ノイズ 0 件。正規化が効いていない可能性を疑え」と自分で警告を出した**。2026-12-21 の「比率が 0% / 100% に振り切れたら自分の判定コードを読む」に従って読んだところ、**コードは正しく、`noise` は2回の巡回を通じて *HTML / API ホストの churn というノイズの形を一度も知らなかった*** ことが分かった（2026-12-30 の「ノイズの形は回ごとに変わる」の2例目）。**ただしこれを自動でノイズ扱いにしてはならない** — `api.github.com/.../releases` には新リリースという実変更も現れるため、**`HTML?` という別バケットに分けて「本文で判定せよ」と言わせるに留めた**（回帰ケース9件を固定し、`.md` 版は churn 扱いしないことも併せて固定）。あわせて**「ノイズ 0 件」警告は `.md` が動いた回にだけ出す**よう条件を絞った（churn だけの回には分母がなく、警告が狼少年になる）。以下は 2026-12-30 巡回時の記録。）

前回: 2026-12-30（**新リリースなし。v2.1.358（2026-12-24）のまま**。追跡 239 URL 中ハッシュが動いたのは 42 件で、**うち 19 件は HTML / API のノイズ源、3 件は画像 CDN のビルドハッシュのみ**、実質的な変更のある `.md` は **20 件**。**この回のノイズは前回と形が違った** — 前回のアンカーリンク正規化に対し、今回は **①画像 CDN のビルドハッシュ一斉更新、②「Requires Claude Code v2.1.xxx or later」というバージョン注記の全サイト的な削除、③プラグイン導入手順の `plugins/troubleshooting.md` への集約**という3種の編集作業だった。**前回の形に合わせた正規化は今回の形を1件も落とさない**ため、`noise` の正規化に CDN ハッシュを追加した（回帰ケースも同時固定）。**なお②のバージョン注記削除は見かけ上の削除行が多いが、公式が古い下限を畳んだだけで、記録した下限が無効になったわけではない**（specs からは消さない）。ハーネス観点の収穫は **(1) 【セキュリティ直結】Claude Approvals の `reuse: false` は「push のたびに承認を取り直す」ことを保証しない** — `approvals-policy.md` に **What can still count after a push** 節が新設され、**`reuse` を省略しても `false` にしても**、どのルールにも一致しないファイルだけの push や、**diff が承認時点のバージョンに戻った**場合は過去の承認・分類器回答が数えられると明文化された。あわせて **`reuse: <condition>` の射程が「ルールが読む分類器」から「`advisory` に列挙した分類器」まで広がり**（`advisory` は判定に使わないつもりのキーなので直感に反する）、オーバーライドでの解除書式が **`reuse: unset`** と明記された、**(2) 【データ保持方針に直結・射程の縮小】`desktopSessionCleanupPeriodDays` の対象は Claude Desktop の「Code タブ」のみで Cowork は対象外** — `claude-directory.md` が2節に分割され、**閉じたローカル Cowork セッションのトランスクリプトはどれだけ古くても Claude Code が削除しない**ことが明記された（本 specs の旧記述「Desktop / Cowork」は誤りだったので訂正）、**(3) 【Mac/Windows 両対応に直結】公式のステータスラインのキャッシュ例が `/tmp` 直書きから `tempfile.gettempdir()` / `os.tmpdir()` に差し替えられた** — ネイティブ Windows に `/tmp` は無い。**この指摘を自リポジトリに当てたところ、自分のスキル3本（research-kb / diagnose-harness / init-project）が Codex への指示に `/tmp/` を直書きしていた**ため、あわせて修正した、**(4) チャンネル連携に必須ステップが増えた** — `--channels` で再起動した後に **`/mcp reconnect plugin:telegram:telegram`** 等でプラグインの MCP サーバーをトークン付きで起動する必要がある（含めないとボットが無反応）。**本文から消えた2件**（`/reload-plugins --force` の案内、クラウドセッションの他組織キー許可をオフにしたときの遅延）は**いずれも健在**で、前者は5ページに、後者は同一ページ内に残っていた（「削除を見たら一次定義ページまで読む」が4回目も機能）。以下は 2026-12-29 巡回時の記録。）

前回: 2026-12-29（**新リリースなし。v2.1.358（2026-12-24）のまま**。changelog ページ自体はバイト単位で前回と同一。**にもかかわらず追跡 239 URL 中 93 件でハッシュが動いた**——**この回の大半は公式サイト全体のアンカーリンク正規化**（`…/cli-reference` → `…/cli-reference#cli-flags` のように本文中のリンクに節フラグメントが付与された）で、**差分行の大部分は意味を持たない**。そこで今回は**リンクのフラグメント差のみの行を機械的に落としてから読む**ようにし、93 件中**実質的な変更のある 50 件**に絞って精読した（フィルタは使い捨てではなくスクリプト化。2026-12-24 の「使い捨ての grep が偽の 0 を返す」の反省の延長）。**回の重さは changelog でもハッシュ件数でもなく、ノイズを落とした後の差分で測るべき**という知見が1つ増えた。ハーネス観点の収穫は **(1) 【偽の「0 件」の原因】Claude のシェル内の `grep` は組み込み `ugrep` で、再帰検索からバイナリと gitignore 済みファイルを除外する** — 回避は `command grep -ra`。**このスキル自身が3回「偽の 0」で誤った結論を出しかけた原因の一端がこれで説明できる**（`specs/claude/tools.md` §3.4 に収載）、**(2) 【Mac/Windows 両対応に直結】`auto` モードの分類器が「事前に対象を確認できない削除」（`rm -rf "$DIR"/*` 等）を判断できる環境は限定で、ネイティブ Windows の Git Bash は v2.1.358+ でようやく対象**（それ以前は分類器が一切関与しない。`specs/claude/best-practices.md`）、**(3) `ConfigChange` は skill / command / agent のファイルがまとめて変わると全体で1回だけ発火しうる**（ブランチ切り替え時。`file_path` は**ファイル1つ、またはそれらを含むフォルダ**を指すため、`file_path` を単一ファイル前提で処理するフックは落ちる）、**(4) `CLAUDE_CODE_SKIP_PROMPT_HISTORY` を specs に新規収載**（公式の記述が「すべてのモード」から「対話 / `-p` / Agent SDK」へ絞られ、**抑止しても一部のセッションファイルは残る**ことも明記された）、**(5) 実行中ターンへの `/fast` の効き方が ON / OFF で非対称**（OFF は実行中のサブエージェント・チームメイトにも次リクエストから波及。v2.1.354 以前は波及しなかった）、**(6) プラグインをアンインストールしても MCP のサインイントークンは残り失効もされない**、**(7) Code Review / PR Steward にリポジトリ単位の月次支出上限**（**上限到達時の挙動が非対称** — Code Review は1回分に足りなくなるとスキップ、**PR Steward は停止前に上限を超えて消費しうる**）、**(8) mods の `tool.call` matcher には `Bash` と `Monitor` の両方が要る**（settings hooks の `Bash` matcher は Monitor 由来のシェルコマンドでも発火するのに対し、**mods はツール名一致なので自動では被らない**。権限ルールは自動で効く——**三者三様の非対称**）、**(9) Desktop の Code タブのローカルセッションは、テレメトリ属性を managed 設定の `env` からしか受け取らない**。なお**本文から消えた3件**（`otelHeadersHelper` 失敗の通知経路 / `CLAUDE_CODE_SKIP_PROMPT_HISTORY` の「全モード」記述 / Glob の NUL バイト検査）は**いずれも一次定義ページに健在**で、機能削除ではなく記述の集約だった（2026-12-25 に確立した「削除を見たら一次定義ページまで読む」手順が3件とも機能した）。以下は 2026-12-28 巡回時の記録。）

前回: 2026-12-28（**新リリースなし。v2.1.358（2026-12-24）のまま**。**追跡 239 URL 中ハッシュが動いたのは 12 件で、その全件が HTML / API のノイズ源**（GitHub の HTML・`api.github.com`・`claude.com/plugins`・`skills.sh`・両 changelog）であり、**`.md` 本文の実変更はゼロ**。changelog ページは本文抽出後の `diff` も空。**3回連続の軽い回**で、`llms.txt` も両ソースとも同一（索引 449 件・未追跡 236 件・`excluded` 差引後 0 件に増減なし）。**したがってこの回の成果はすべて Codex 側の積み残し消化と自リポジトリの訂正**であり、Claude Code 側の新規事実はない。**この回の最重要は破壊的変更の検出**: **Codex の `approval_policy = "untrusted"` が廃止され、公式が「廃止された設定はクライアントの起動自体を妨げうる」と警告している**にもかかわらず、**本リポジトリは specs / mapping / docs の計6ファイル9箇所でこれを推奨し、自身の `.codex/config.toml` にも設定していた**。詳細は specs/codex/changelog.md を参照。**手順上の発見**: この事実は `specs/codex/configuration.md` の `allowed_approval_policies` 行に「`approval_policy` で直接選ぶことはできない」として**すでに書かれていた**のに、推奨側の9箇所に反映されていなかった。**2026-12-22 の反省「訂正は1ファイルで閉じない」が、「訂正ではなく、別の行に書いた新事実を既存の推奨に反映しなかった」という形で再発した**もので、`claims` / `selfcheck` はどちらもこれを捕まえられていない（`untrusted` は「対応なし」でも「〜固有」でもない**肯定形の推奨**だったため）。以下は 2026-12-27 巡回時の記録。）

前回: 2026-12-27（**新リリースなし。v2.1.358（2026-12-24）のまま**。changelog ページ自体はバイト単位で前回と同一だが、**実変更のある `.md` は7件あり、いずれも changelog に一切現れない**（「回の重さは changelog ではなく `.md` の変化件数で測る」が今回も成立）。**この回の目玉は MCP 経由のファイルアクセスという権限設計の穴が公式に明文化されたこと**。**(1) 【セキュリティ直結・新設】`permissions` 本文に Limit file access through MCP servers 節**— **`Read` / `Edit` の deny ルールも `permissions.blockReadsOutsideWorkingDirectories` も、MCP サーバーがサーバー側プロセスで自ら開くファイルには効かない**。`.env` や認証情報を `Read` deny で塞いだハーネスでも、**ファイル読み取りツールを持つ MCP サーバーが1つ入っていれば素通りする**。公式の対策は ①`mcp__*__read_file` のように**サーバー名を書かない** deny ルール（サーバー名を名指しするとリネームでマッチしなくなる）、②`ReadMcpResourceTool` の deny、③PreToolUse の command フックでパスを検査し **`"onFailure": "block"`** を付ける（ただし**フォルダ全体の検索などパスを名指ししない呼び出しは依然通る**）。`blockReadsOutsideWorkingDirectories` の本文にも「このキーは MCP サーバーが開くファイルを制限しない」の但し書きが追加され、`managed-settings` / `server-managed-settings` の本文も「`Read` ルールだけではスクリプトや MCP サーバーが当該ファイルを開ける」ため **managed MCP allowlist と併用せよ**と改められた。**(2) `deniedMcpServers` の `serverCommand` は「そのコマンドだけ」を塞ぐ**ことが明記 — 同じサーバーが別のコマンド表記で依然ロードされる。確実に限定するには**ローカルは `serverCommand`・リモートは `serverUrl` で `allowedMcpServers` に列挙し、allowlist を managed settings 限定にする**。あわせて **allowlist の適用外経路3つ**（allowlist チェックを飛ばすサーバー / **デスクトップアプリのローカル・SSH セッションでは claude.ai コネクタをフィルタしない** / **クラウドセッションではコネクタの URL が `serverUrl` と一致しない別 URL になりうる**）が列挙された。**(3) 【反転系】デスクトップアプリの worktree セッションの設定ルートが断定から「例外あり」に緩和** — `worktrees` 本文に **Worktree sessions from the desktop app** 見出しが新設され、「メインチェックアウト側（settings / hooks / skills / agents / commands / `.mcp.json`、フック実行、`${CLAUDE_PROJECT_DIR}`）」「worktree 側（`CLAUDE.md` / `.claude/rules/`、フックは `cwd` から辿る）」の2系統に整理されたうえで、**「一部のセッション（リポジトリのサブフォルダで開いた SSH セッション等）はメインチェックアウトではなく worktree 側で設定を読み、フックコマンドも worktree で実行し、`${CLAUDE_PROJECT_DIR}` も worktree を指す」**という例外が追加された。連動して `plugins/loading` も「メインチェックアウトの `.claude/skills/` からロードされる」→「ロードされる**ことがある**（may）」に弱められた。**ハーネス観点: `${CLAUDE_PROJECT_DIR}` と `cwd` が一致しない前提でフックを書くこと**。**(4) Codex 側は実変更ゼロ**（安定版 0.180.0 のまま、プレリリースは 0.181.0-alpha.23 まで進行。`learn.chatgpt.com/docs/*.md` は全件バイト単位で前回と同一）。**成果はすべて積み残しの消化と自リポジトリの訂正**で、**`[features] web_search` が非推奨のレガシートグルであることを突き止め、specs のサンプル2箇所と `mapping/codex-to-claude.md` が非推奨キーを現行キーとして提示していたのを訂正**した。あわせて **`--search` ＝ `web_search = "live"`** を2ページ一致で確認して3回据え置かれていた疑義を決着させ、**`--yolo` など full access サンドボックス下では `web_search` の既定が `cached` ではなく `live` に変わる**（セキュリティ直結）ことと、各モードの定義、`tools.web_search.allowed_domains` が検索結果のフィルタであってコネクタ / MCP サーバーを制限しないことを新規収載した。Phase 3.5 を実施し、agentskills.io 仕様の `name` 制約2点（**親ディレクトリ名と一致必須 / 連続ハイフン不可**）を追補。以下は 2026-12-26 巡回時の記録。）

前回: 2026-12-26（**新リリースなし。v2.1.358（2026-12-24）のまま**。**2回連続の軽い回** — 追跡 239 URL 中ハッシュが動いたのは 21 件だが、**実変更のある `.md` は `claude-projects` と `remote-control` の2件だけ**で、changelog ページはバイト単位で前回と同一（`llms.txt` も両ソースとも同一＝索引への増減なし）。**(1) プロジェクト間の読み取りアクセスが新設**（`claude-projects`）— 自分のプロジェクトの1つで **Project settings > General > Let Claude access this project from elsewhere** をオンにすると、**自分の他の全プロジェクトの Claude が、そのプロジェクトの会話・スレッド・ファイル・指示を読め、場合によってはプロジェクトメモリも読める**。スレッドの停止・リネーム・アーカイブ・復元もできる。**既定はプロジェクトごとにオフ**で、Pro / Max / Ultra のみ。会話中にプロジェクト名を挙げると Claude がアクセスを求め、**Always allow を選ぶとその設定自体がオンになる**（以後その設定をオフにするまで他の全プロジェクトから恒久的にアクセスできる）。Claude Duet でアクセスを許可した場合も他プロジェクトから読めるようになり、Duet の **Access all my projects** をオンにすると**全プロジェクトが相互に開く**（あとでオフに戻しても、それで開いたプロジェクトは開いたまま）。**ハーネス設定（`settings.json`）の口ではなく claude.ai / デスクトップ側のプロダクト設定**だが、**プロジェクトを機密の境界として使っている場合はデータ境界が変わる**ので記録する。あわせて「プロジェクト間のメッセージ送受信」をオフにしたときクリアされる Always allow は**メッセージ分だけ**であると明確化された（読み取りアクセスの Always allow はクリアされない）。**(2) Remote Control のデバイス登録フローの明確化** — 18 時間を過ぎた再認証は「生体認証で即時リフレッシュ」ではなく**再サインインか生体認証のどちらか**で、**ブラウザとデスクトップアプリでは当該デバイスで使えるパスキーがアカウントに必要**（なければ再サインイン）。**デバイス登録は明示的な確認なしに起きうる**（デスクトップ / モバイルはサインイン時、ブラウザはサインイン後数分以内に Remote Control セッションを開いたとき）。登録時に `Security alert: new trusted device added to your Claude account` という件名のメールが届く（device-bound sign-in の一部ブラウザでは届かない）。**「登録されていないデバイスからは Remote Control を閲覧・操作できない」という旧記述は削除された**。**この回の主たる成果は新着ではなく積み残しの消化**で、Codex 側で **`--strict-config` / `--local-provider` / `--worktree` / `/config` / `/app` / `.worktreeinclude` / `[tui]` キー群 / 機能成熟度ラベル**を新規収載し、**3回据え置かれていた「管理された worktree」の検証観点2点を決着**させた。以下は 2026-12-25 巡回時の記録。）

前回: 2026-12-25（**v2.1.358（2026-12-24）を反映**。**今回は軽い回** — 追跡 239 URL 中ハッシュが動いたのは 21 件で、**そのうち実変更のある `.md` は changelog と `desktop-ios-simulator` の2件だけ**（`llms.txt` は両ソースともバイト単位で同一＝索引への増減なし）。v2.1.358 の内容は **Windows の auto モードが、Git Bash で対象を書き出さない `rm`（例: `cd out && rm -rf *`）を、確認や拒否ではなく**検査**するよう改善**の1件のみ。`desktop-ios-simulator` には**デバイスへのアクセスを許可すると Claude がスクリーンショットに加えて「画面上の要素のテキストなどのアプリのデバッグデータ」を受け取る**という一文が追加された（`disableMobileSimulatorTools` の項に収載）。**この回の主たる成果は新着ではなく、未突合の積み残しと自リポジトリ内の矛盾の解消**で、`mapping/` の誤り **9 件を訂正**し（`/copy` / `/statusline` / `/export` / `/btw` / `/feedback` / `mcp_tool` ハンドラ / `async` / プラグインシステム / `$ARGUMENTS`）、**うち 5 件は外部取得なしで `specs/` 内だけで反証できた**。あわせて **2026-12-24 に収載した Codex の「`workspace-write` セッションが自動承認レビューを既定にする」を撤回**し（CLI の既定は手動のまま）、**2026-12-24 に「機能削除の疑い」とした MCP の自動再試行は機構が健在であると決着**させた。以下は 2026-12-24 巡回時の記録。）

前回: 2026-12-24（**v2.1.356（2026-12-22）と v2.1.357（2026-12-23）を反映。両者とも changelog 上は "Bug fixes and reliability improvements" のみ**だが、**公式ドキュメント本文は 45 ページが変化した大型改訂回**（`llms.txt` は前回とバイト単位で同一＝索引へのページ追加・削除はなし）。**この回は「changelog の軽さで回の重さを見誤るな」の3回目の実例**で、**今回の最重要事項はどちらのリリースノートにも1行も現れていない**。ハーネス観点の目玉は **(1)【最重要・再反転】MCP ツールのパラメータ指定 deny / ask ルールは設定ファイルに書ける**（`permissions` 本文に `Match a parameter on an MCP tool` 節が新設。**2026-12-20 巡回で「設定ファイルには書けず `--disallowedTools` 専用」と訂正したのは誤りだった**。v2.1.352+ で `"deny": ["mcp__github__create_pull_request(repo:acme-private*)"]` が有効。**MCP 側の一致はビルトインより緩く、大文字小文字無視・リストは1要素一致・オブジェクト値は値を照合せず適用**。読み飛ばされるのは**サーバー全体指定 / ツールパターン / 括弧付き allow** のみ）、**(2)【意味が反転】`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` の 10 分は「連続アイドル時間」ではなく「Claude の直近ターンからの経過時間」に戻った**（2026-08-31 に「連続アイドル」と明確化されたと収載した内容の反転＝通算2回目。**進捗が出続けていても直近ターンから 10 分で打ち切られ部分結果は破棄される**。例外は `/loop` wakeup 保留中とメイン会話のバックグラウンドコマンド実行中）、**(3)【機能削除の疑い】`errors` 本文から「サーバーが安全と宣言したツールは Claude Code が自動で1回再試行する」の一文が削除された**（`idempotentHint` / `readOnlyHint` の自動再試行が公式から保証されなくなった可能性。**`mcp` ページ側は未変更で2ページ間が食い違っている**ため次回要再確認）、**(4) セッションのアーカイブが新設**（ピッカーで `Ctrl+E` / 表示切替 `Ctrl+S`。要 feature flag。**`claude --continue` はアーカイブ済みをスキップする**ため「直前セッションに必ず戻る」前提の自動化が別セッションを拾う。**トランスクリプトは保持期間スイープで消えるので長期保存にはならない**）、**(5) `--strict-mcp-config` は組み込み `claude-artifacts` サーバーを排除しない**（`managed-mcp.json` denylist でも `Artifact` ツール経由で公開されうるのと同根。**MCP を絞ればアーティファクト公開も塞げるという前提は不成立**。組織単位の artifacts 無効化が必要）、**(6) `sandbox.allowUnsandboxedCommands: false` の効き方がソース依存に**（user / `--settings` / managed 由来では無視が確定、**project / local 由来は「既定では」同様という留保付き**）、**(7) `sandbox.excludedCommands` が「runs unsandboxed」→「can run unsandboxed」に弱められた**（セキュリティ境界でない旨は従来どおり明記）、**(8) `/sandbox` から「No sandbox」が消える条件が明記**（managed `allowManagedDomainsOnly` ＋ user 設定の `sandbox.enabled` の両立時。**戻すには user 設定から `sandbox.enabled` を消すしかなく、他プロジェクトにも波及する**）、**(9) 分類器レビューの `false` はクラウドセッションで無視されうる**（user / local ファイル由来の場合）、**(10) `worktree` 型に `location` が正式収載**（**スコープ `Any file` の例外＝project / local では効かない**）、**(11) `EndConversation` の提供外リストから VS Code 拡張パネルが削除**（条件全体が「In the CLI」に限定され、Desktop の可否は本文から読めなくなった）、**(12) 未読ファイルの上書きに但し書き**（作業ディレクトリ外は条件を満たしても先に Read が要る場合がある）、**(13) auto モードで `updatedInput` のみ返した場合の拒否が「サーバー審査が変更後入力をカバーしていないとき」に限定**、**(14) mods に `bg-title-bar` 色**（Desktop の独立ウィンドウのタイトルバー着色。v19.28495.1+、サードパーティプロバイダでは v19.56994.1+）、**(15) GitHub Actions のリポジトリ横断シークレットは「作成者が退職しても生きる」サービスアカウントキー推奨に変更**。あわせて **Codex CLI 0.180.0（2026-12-23）がリリース**され、**`codex exec` / `codex review` に `--effort` / `--verbosity` / `--reasoning-summary` が追加**、**eligible な `workspace-write` セッションが自動承認レビューを既定にする**（公式本文は逆の記述のまま＝changelog と食い違い）、**長時間 MCP タスクの追跡と進捗表示**、**Linux サンドボックスのシンボリックリンク / バインドマウント越え修正**、**managed settings の host feature policy 強制**を収載。`mapping/` は `/effort`・MCP プッシュ通知・推論レベルの3行を更新し、**`specs/codex/commands.md` の `--output-schema` の説明が誤り**（「ツール出力を検証」ではなく「最終応答を JSON Schema に適合させる」）だったのを訂正した。スキルエコシステム巡回（Phase 3.5）は前回 2026-12-20 から7日以内のためスキップ。以下は 2026-12-23 巡回時の記録。）

前回: 2026-12-23（**v2.1.354（2026-12-21）と v2.1.355（2026-12-22）を反映。改善6件・バグ修正99件の大型リリース回**。ハーネス観点の目玉は **(1) 【最重要】Opus 5.6 / Sonnet 5.6 が追加され、ほとんどのプラン・プロバイダで既定モデルになった**（いずれも 1M コンテキスト。Opus 5.6 は $4/$20、Sonnet 5.6 は $2/$10 per Mtok。**Enterprise だけは Opus 5.5 のままで管理者許可が要る**）。**ハーネスに直接効くのは3点** — ①**保存済み effort / オートコンパクトウィンドウが引き継がれない**（5.6 は `medium` から始まる。モデル別 `modelSettings` に effort を固定している設計は指定が外れる）、②**既定 Opus がデータ保持を要求するモデルに変わった**（ZDR 組織で確認されていなければ。留まるには `ANTHROPIC_DEFAULT_OPUS_MODEL`）、③**（破壊的）`CLAUDE_CODE_EXTRA_BODY` で thinking を `disabled` / `between_tools` にしていると Sonnet 5.6 はエラー**。**(2) 【セキュリティ】`allowManagedPermissionRulesOnly` が「managed が権限ルールの唯一の供給源」ではないことが明記された** — サンドボックス有効時、開発者の `Edit` allow ルールと `WebFetch(domain:...)` allow ルールは**シェルコマンドの書き込み先・接続先を依然として広げうる**。後者は `allowManagedDomainsOnly` で塞げるが、**`Edit` ルールは user 設定 / `--settings` にあるものを締め出せないと公式が明記**した。**(3) 【セキュリティ】`enforceAvailableModels` の失敗モードが「強制スキップ」から「allowlist 迂回」に反転**（公式 WARNING 化。全メンバーが使えるモデルを必ず1つ残す）。**(4) 【セキュリティ】auto モードではコネクタツールを Needs approval にしていても確認なしに使われる** — 止めるのは Claude Code 側の権限設定ではなく**コネクタ側の Always ask**。あわせて **`ask` のツールはクラウドスケジュールタスク実行中、承認を待たずに「そのツール抜きで」実行されうる**。**(5) 【セキュリティ】PR Steward の `Skip reviews of Steward's own pushes` は未レビューマージを許す** — 必須チェックの Claude Code Review が通ってしまうため、ブランチルールでの承認必須化が前提。**(6) 【撤回】`SubagentStop` が `SubagentHandback` 経由のレポートを読める / ブロックできる挙動（v2.1.353）が revert された** — **2026-12-20 巡回で「回避策は不要」と収載した記述は2日で無効になった**。レポートは `PreToolUse` / `PostToolUse` の `tool_input.message` で読むのが恒久手段。**(7) 【反転】一発スケジュールタスクの前倒し幅が「`:00` / `:30` に最大 90 秒」へ戻された** — 2026-12-22 巡回で収載した「0/15/30/45 分に最大 5 分」への拡大は**1日で撤回**された。**(8) `sandbox.filesystem.ask` 新設**（承認するまでサンドボックスからのアクセスを止めるパス。**`claude -p` と Admin Console / 親設定由来のエントリではプロンプトが出ずブロックされる**）。**(9) `mcp_tool` フックがブロックではなくリトライするようになり2回走りうる**（冪等でないフックは二重実行。ブロックさせるには `"onFailure": "block"`）。**(10) effort のキーボードショートカット `Shift+Up` / `Shift+Down`・`Ctrl+X =` / `-` 追加**（セッション限り。`chat:increaseEffort` / `chat:decreaseEffort`）。**(11) オートメモリ `MEMORY.md` のロード上限（200 行 / 25KB）超過を起動時と `/status` で警告するように**。**(12) worktree の破壊的バグ3件修正**（セッション削除時に別セッションの未コミット変更ごと消す / 自前 worktree を持つバックグラウンドサブエージェントがメインのチェックアウトを編集する / 同時終了時の残骸）。**(13) `claude -p` のバックグラウンド作業の取りこぼしが多数修正**（スケジュール済み wakeup があるのに 10 分で打ち切る問題等）。**(14) npm 由来プラグインが npm 7+ 必須に**。**(15) 新環境変数** — `VERTEX_REGION_CLAUDE_5_6_OPUS` / `_SONNET`、`CLAUDE_AX_ANNOUNCEMENT_HOLD_MS`、`CLAUDE_CODE_EMIT_STARTUP_TIMING`、`CLAUDE_CODE_CERT_STORE`、`CLAUDE_CODE_HORIZONTAL_SCROLL`。**(16) 新ツール4種を収載** — `ListConnectors` / `SearchMcpRegistry` / `SuggestConnectors`（クラウドセッション限定）と `ReadNotifications`。**(17) `agent-teams` から「チームメイトのモデルと fast mode はスポーン時に固定」の一文が削除された**（保証が公式から失われた）。**(18) Opus 5.6 は Anthropic API で fast mode 一般提供外** — fast mode ON の新規セッションは Opus 5.5 で始まり、自分で Opus 5.6 を選ぶと `/fast` は ON 表示のまま標準速度になる。Codex CLI は**安定版 0.179.0 のまま**（プレリリースは 0.180.0-alpha.28 まで進行）で、`.md` ページの実変更はゼロだった。）

前回: 2026-12-22（**新リリースなし。v2.1.353 のまま**（公式 changelog ページはバイト単位で前回と同一）。**しかし公式ドキュメントは大規模な改訂回で、`.md` ページ 68 件が変化した**（`llms.txt` は3ページの説明文が縮んだだけで、索引へのページ追加・削除はなし）。changelog に出ない仕様・既定の変更が多数あり、ハーネス設計に直接効くものは次のとおり: **(1) 【最重要・セキュリティ】auto モードでは Claude が拒否ルールを読める** — `auto-mode-config` に「Claude can read your deny rules」節が新設。`autoMode.hard_deny` / `soft_deny`（user / managed）と `permissions.deny`（user / project / managed）が**モデルに渡り、応答中で引用されうる**。**公式が「ルール文にシークレットを書くな」と明記**。managed 設定に置いても見える。**(2) 【最重要】MCP の v1 ランタイムが廃止され `MCP_SDK_GENERATION=v1` は「互換モード」になった**（v2.1.323+）。互換モードは**MCP OAuth の issuer 検証をスキップし、`localhost` 以外の平文 `http://` トークンエンドポイントを許す**。公式 WARNING は「**認可サーバーのミックスアップ攻撃中でもサインインが完了しうる／資格情報が平文で流れうる**」。MCP タスクも無効化される。判定は `claude --debug-file` の `mcp runtime arm` 行末が `(source: env_v1_compat)` か。**(3) フック共通入力に `model` と `context_window` が追加**（v2.1.345+。サブエージェント内では当該サブエージェントのモデル。`context_window.context_window_size` は 200000 / 1000000 等で auto-compact ウィンドウはこれより小さい）。**(4) `claude -p` は終了コード 0 でもバックグラウンド作業を打ち切っていることがある** — stderr の `Background tasks still running` 行がそれで、既定 10 分の待機上限（`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS`）に達したことを示す。**終了コードだけで成否を見る CI は静かに取りこぼす**。あわせて `earlier_results`（v2.1.353）の読み方が本文収載された。**(5) `CLAUDE_CODE_ENABLE_CFC` はプロジェクト設定に書いても無視される** — 「チェックアウトしたリポジトリが Claude をブラウザに接続できてはならない」ため。**(6) 新環境変数 `CLAUDE_CODE_DISABLE_IN_PROCESS_SHELL_READS`**（v2.1.333+）— Windows の読み取り専用 Bash コマンドは**既定でプロセスを起動せず Claude Code 内部で処理される**ため、プロセス監査に穴が開く。**(7) `fileCheckpointingEnabled` は対話ターミナルにしか効かない** — VS Code / Desktop の Code タブで止めるには環境変数の方を使う。**(8) サブエージェント同時実行の既定 64 / 32 が公式3ページに追随**し、例外の扱いが変わった（`/subtask` フォークと再開サブエージェントは**カウントされる**がブロックされない、ワークフロー / チームメイトは**カウントされない**）。**(9) worktree の project スコーププラグイン継承に条件が付いた**（worktree の `.claude/settings.json` が有効化していること）。**(10) 一発スケジュールタスクの前倒し幅が「`:00`/`:30` に最大 90 秒」から「0/15/30/45 分に最大 5 分」へ拡大**。**(11) `claude plugin validate --profile directory`**（v2.1.305+）でディレクトリ提出の不合格要因を終了コードに反映できる。**(12) Code Review が `AGENTS.md` も読むようになった**。**(13) Approvals に `@claude approvals rerun <classifier>`（分類器単体の再実行）が追加**され、`bot:claude` がクラウドセッションの署名コミットにマッチしうる旨と、**「書き込み権限がある者は誰でもクラウドセッションに任意のコードをコミットさせられ、それが `bot:claude` にマッチする」という公式 WARNING** が付いた。**(14) MCP 購読はユーザーからのメッセージなしに 20 回応答すると停止する**（従来記載の「Remote Control オン時は最大 30 分」は削除）。**(15) ピン止めモデル ID のコンテキストウィンドウ既定が3分類に整理され、「どのモデルにもマッチしない ID」は 1M 既定**（v2.1.323 より前は 200K）。**(16) Sonnet 4.6 が Pro / Max / Ultra のモデル一覧から除外（2026-12-17）** — `--model claude-sonnet-4-6` では使えるが、**user 設定の保存値が `sonnet` エイリアスに書き換えられることがある**。

前回: 2026-12-21（**新リリースなし。v2.1.353 のまま**（公式 changelog ページは前回からバイト単位で同一）。**ドキュメント本文側で実質的な改訂が1件あり、ハーネス設計に直接効く**: **パススコープルール（`paths:`）の発火条件の明確化**。`memory` ページに **「Claude が `sed -i` のようなシェルコマンドで対象ファイルを変更した場合、パススコープルールはロードされない」**という一文が追加され、あわせて `claude-directory` / `glossary` / `large-codebases` / `context-window` の4ページで従来の「Claude がマッチするファイルを読み書き・編集したとき」という表現が「**オンデマンドで（Read / Write / Edit ツールを使ったときなど）**」に統一された。**トリガはファイルの変化ではなく Read / Write / Edit ツールの呼び出しである**ため、`sed` / スクリプトでコードを書き換える運用では規約ルールが一度もロードされない。あわせて `context-window` はコンパクション対策の推奨を「**プロジェクトルートの `.claude/rules/`（`paths:` なし）かプロジェクトルートの `CLAUDE.md` に置く**」に改訂した。その他の本文改訂は3点: **(1) `claude-projects` に「Move a local session from the desktop app」節が新設**（デスクトップアプリのローカルセッションをプロジェクトのスレッドとして移動可能に。従来の「自分のマシンで始めたセッションはプロジェクトに追加できない」という一文は削除。**移動後はプロジェクトのスレッドになるため `.claude/settings.json` の権限ルール・hooks・`env` が効かなくなる**）、**(2) `chrome` の bypass permissions モードの但し書き削除**（「auto モードが使えないセッションでは確認しうる」→「ほとんどのブラウザ操作を確認なしに実行できる」に単純化）、**(3) `remote-control` の Require trusted devices の記述が再構成**され、**実行中セッションが Remote Control から切断されうる**（`Trusted devices now required` メッセージ）ことが明記された。Codex CLI は**安定版 0.179.0 のまま**。今回は未突合 131 件の消化回とし、`checkpointing` / `server-managed-settings` / Codex の `reference/commands.md` 等を突合した（詳細は kb/update-history.md）。以下は 2026-12-20 巡回時の記録。）

前回: 2026-12-20（**v2.1.353**（2026-12-18）を反映。改善8件・バグ修正90件の大型リリース。ハーネス観点の目玉は **(1) advisor ツールが非推奨化し2027年1月に停止**（サブスク / Console は 2027-01-05、Claude Platform on AWS / GCP は 2027-01-20。延命は `CLAUDE_CODE_ENABLE_DEPRECATED_ADVISOR=1`。**公式推奨は「`/model` で単一の強いモデルを選ぶ」**）、**(2) `disableAllHooks` / `disableSkillShellExecution` / `"skipWebFetchPreflight": false` が user settings > project `.claude/settings.json` に逆転**（`settings.local.json` には負ける。**配布ハーネスがプロジェクト側で緩められなくなる**）、**(3) `mcp_tool` フックがサーバー接続喪失時に守っているアクションをブロックしうる**（通したいなら `"onFailure": "continue"` を明示）、**(4) `SubagentStop` が `SubagentHandback` 経由のサブエージェントもブロック可能になり `last_assistant_message` にレポート本文が入るようになった**（v2.1.352 以前の挙動から反転。specs の回避策記述を訂正）、**(5) auto モードが Claude に `permissions.deny` / `autoMode.soft_deny` / `autoMode.hard_deny` のブロックルールを見せるようになった**（全プロバイダ。ルールに当たる頻度が下がる）、**(6) フォルダ信頼ダイアログがルール / フック / 設定ファイル一覧の表示をやめ、フォルダ名＋警告1つに簡素化**（あわせて `permissions` 本文に「信頼したフォルダのファイルはフックや `apiKeyHelper` 経由でコマンドを実行できる。自分が書いていないリポジトリは `.claude/` と `.mcp.json` を全部読んでから信頼せよ」という警告が追加）、**(7) MCP サーバー由来スキルが GA**（Desktop の段階ロールアウト但し書きも削除）、**(8) `skipAutoPermissionPrompt` が無効化**（キーは受理されるが何もしない）、**(9) Code Review がコンパイラ / 型チェッカの捕まえるエラーを探さなくなった**（実行時に出るバグに集中。**型エラー検出を `/code-review` に期待する設計は不成立**）、**(10) mods に `BesidePrompt` render site を収載**（v2.1.331+。プロンプト横の常駐ステータス。要フルスクリーン）、**(11) `find` の `-prune` ＋ `-delete` 併用が拒否**、**(12) 2027-02-16 の auto モード大変更が予告**（`CLAUDE_CODE_AUTO_MODE_SERVER=0` がクラウド外で無視される / プランモードで権限プロンプトに切り替わる条件 / **シークレットを足すフックはアクションを走らせられなくなりうる** / サブエージェントのスキーマは 4,096 文字以内）。あわせて **v2.1.352 で「設定ファイルに MCP ツールのパラメータ指定 deny ルールが書ける」と記録したのは誤りだったことを訂正**（`--disallowedTools` フラグ専用で、設定ファイルの括弧付き `mcp__` ルールは読み飛ばされる）。以下は 2026-12-19 巡回時の記録。）

前回: 2026-12-19（**v2.1.352**（2026-12-17）を反映。改善6件・バグ修正73件の大型リリース。ハーネス観点の目玉は **(1) ~~`deny` / `ask` ルールが MCP ツールの個別パラメータを対象にできるようになった~~**（`mcp__github__create_pull_request(repo:acme*)`。**→ 2026-12-20 巡回で訂正: これは `--disallowedTools` フラグ専用で設定ファイルには書けない。設定ファイルの括弧付き `mcp__` ルールは読み飛ばされる**）、**(2) サブエージェントからメッセージが届くと1分以上動いているコマンドがバックグラウンドへ移り、`PostToolUse` フックが「出力なしの成功」を受け取る**（Bedrock / Vertex / Foundry またはテレメトリオフ時。v2.1.349 の `sleep` の件と同根で、**コマンド出力をフックで検査する設計は引き続き不成立**）、**(3) `/code-review` が `claude -p` / VS Code でも Opus 5.5 / Fable の max 未満 effort で軽微な finding を隠すようになった**（`--include-nits` / `--include-pre-existing`。CI の件数閾値に影響）、**(4) `/code-review --stack` 追加**（積み上げブランチをまとめてレビューし finding をブランチ別に投稿）、**(5)（破壊的）セルフホストランナーで workspace trust 有効時の `EnterWorktree` がサブモジュール / セッション開始時以外のリポジトリを拒否**、**(6) managed settings の `PreToolUse` フックが `updatedInput` にツール未定義のフィールドを返すとビルトインツールが拒否される問題を修正**、**(7) `pluginRedirects`（managed）/ `sandbox.network.allowLocalPorts`（macOS）/ `OTEL_LOG_TOOL_NAMES` 追加**、**(8) `CLAUDE_CODE_ENABLE_XAA` 系の実験的 MCP サインインを削除**、**(9) `CLAUDE_CONFIG_DIR` が `~` 始まりだと展開されずプロジェクトごとに別 config になる旨の起動時警告**、**(10) worktree 削除が内部マウントのファイルを消す / `claude purge` が似たパスの別プロジェクトを消す重大バグを修正**。あわせて **MCP スキルが public beta を脱し、2027-01-21 に Team / Enterprise で既定オンになる**（[mcp.md](mcp.md) 参照）、**Claude Ship Admin 権限による Code Review / PR Steward / Claude Approvals の管理委譲**も収載。以下は 2026-12-18 巡回時の記録。）

前回: 2026-12-18（**v2.1.349**（2026-12-16）を反映。改善5件・バグ修正58件の大型リリース（v2.1.350 / v2.1.351 は同日のバグ修正のみ）。ハーネス観点の目玉は **(1) サンドボックスのシェル起動ファイルが空フォルダで実行されるようになった（macOS / Linux）** — **プロジェクト限定のエイリアス・関数が読み込まれない**（Claude Desktop では変数も。settings の `env` を使う）。あわせて**ネットワーク未許可サイトへのコマンドは即失敗してターン後にカードで許可を尋ねる**方式に変わり、`.zshenv` 等を毎コマンド読むシェルでは**変数を設定する Bash コマンドがサンドボックス外で走る前に確認を求める**（`claude -p` では拒否）、**(2) `ConfigChange` の `skills` matcher が `.claude/commands/` と `.claude/agents/` の Markdown 変更でも発火するようになった** — スキルだけを対象にしたいフックは matcher では絞れない、**(3) `sleep` を含むコマンドがブロックされず実行されるようになった（全プロバイダ）** — タイムアウト時またはユーザーのメッセージ送信時にバックグラウンドへ移るが、**`PostToolUse` フックは出力をほとんど / 全く受け取らない**ので `sleep` 待機の結果をフックで検査する設計は不成立（待機は `Monitor` へ）、**(4) `permissionDecision: "defer"` の複数同時 defer が挙動変更** — pending は最大1件、残りは拒否されて Claude に再呼び出しが促される（フックは再試行時に再度走る）。**対話セッションのメイン会話で `defer` を返すと通常の権限フローに流れる**、**(5) プラグインの自動取得が止まった（ハーネス配布に影響）** — プロジェクトの `extraKnownMarketplaces` がある場合は未インストールの `enabledPlugins` をロードせず、マーケットプレイスをプロジェクトだけが宣言している / プロジェクトがカスタム環境変数を設定している場合は自分の `enabledPlugins` もダウンロードしない（`claude plugin install` / `/reload-plugins` が必要）、**(6) 同時実行サブエージェントの既定上限が 20 → 64 に（メモリ 4 GB 以下は 32）**、**(7) MCP サーバーのイベント購読が Pro / Max / Ultra のオプトイン beta として追加**（`CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1`。[mcp.md §8.2.1](mcp.md) に新規収載）、**(8) `CLAUDE_CODE_WEB_SEARCH_MODEL` 追加**（WebSearch の検索実行・要約を担うモデルを指定。`inherit` 可）、**(9) `/design consent` / `/design revoke` / `/design-login` が削除**（スタンドアロン Claude Design 閉鎖。`/design-sync` は Design System artifact にのみ公開）、**(10) `git status` / `diff` / `log` が先に確認を求めるようになった** — 例外は auto モード。リポジトリ内の一部フォルダだけを信頼している場合は**最上位フォルダを信頼する**か、ホームディレクトリなら `--add-dir ~` を使う、**(11) セルフホストランナーで `--trust-workspace false` のとき、ビルトイン名（`Explore` 等）の project サブエージェントが無視される（破壊的）**。あわせて **2026-12-07 に削除された Claude 起草フィードバック**（`SendFeedback` ツール / `feedbackDrafts` / `CLAUDE_CODE_SEND_FEEDBACK`）と、新ツール **`CodeHost`**、`/ship` / `/steward` の GitLab / Bitbucket / Azure DevOps 対応を specs に反映した）

前回: 2026-12-17（**v2.1.348**（2026-12-15）を反映。改善7件・バグ修正72件の大型リリース。ハーネス観点の目玉は **(1) `UserPromptSubmit` フックに `attachments` 入力が追加**（v2.1.348+。プロンプトに添付された画像・ドキュメントの配列。各要素は `type` が `image` / `document`、`media_type` と画像の保存先 `file_path` を持ちうる。**`@` 等でパス参照しただけのファイルは含まれない**。添付の有無でプロンプトを選別するフックが書けるようになった）、**(2) `/plan` のサイドバー表示が既定化し `ExitPlanMode` を呼ばなくなった** — サイドバーで計画を出す場合 Claude は `ExitPlanMode` を**呼ばずに**実行へ進む。**セッション開始時に設定ファイルやプラグインの `hooks/hooks.json` の `matcher` に `ExitPlanMode` が含まれていれば `/plan` は従来のプラン モードに入る**（`*` matcher や `ExitPlanMode` の権限ルールでも同様）。**`ExitPlanMode` フックで計画承認ゲートを作っているハーネスは意図せず挙動が変わる / 逆にサイドバーが無効化されることに注意**、**(3) オートメモリ `MEMORY.md` が「厳守すべき指示」としては提示されなくなった** — 厳格なルールは `CLAUDE.md` に書くこと。**メモリに運用ルールを書かせる設計は要見直し**、**(4) `/code-review` の nit / pre-existing 非表示がクラウドにも適用**（Opus 5.5 / Fable で max 未満の effort。`--include-nits` / `--include-pre-existing` で復帰。あわせて**「見逃したバグを探す」挙動**が追加）、**(5) `claude -p` / パイプ実行でスキル・コマンドの `!` シェル行の扱いが変更（破壊的）** — パイプ引数を使う `!` 行は、1語の素の引数を超えるものは**実行されず Claude に委ねられる**。信頼する引数はプロンプトで渡す。**インライン `!` シェル行で動的コンテキストを注入するスキルは `claude -p` で沈黙して壊れうる**、**(6) 新環境変数2種** — `CLAUDE_CODE_MAX_TOOL_USE_CONCURRENCY`（1返信あたり同時実行ツール呼び出しの上限。未設定なら無制限。従来効いていなかったバグも修正）、`CLAUDE_CODE_RESTORE_CONFIG_FROM_BACKUP`（`claude -p` が破損した `~/.claude.json` を最新の正常バックアップから復元して継続。**バックアップ以降の変更は失われる**。settings の `env` ブロックでは無視される）、**(7) フルスクリーンで会話テキストを選択・リンクを開くキー**（空プロンプトで `Shift+Left` がカーソルを表示、`Ctrl+]` でその下のリンクを開く。`selection:openLink` として keybindings に収載）、**(8) OpenTelemetry のコスト / トークン / API リクエストデータがサードパーティプラグインとそのスキル名を含むように**（除外は `OTEL_LOG_TOOL_DETAILS=0`）、**(9) `claude -p` で managed hook が実行不可・タイムアウト・不正 JSON でも続行した場合に stderr へ警告**（Windows ではターミナルのテキスト出力時のみ）、**(10) 重要なバグ修正** — `/cd` 後にサブエージェントが新フォルダの `CLAUDE.md` を受け取らず **`InstructionsLoaded` フックもそのフォルダの `CLAUDE.md` / `AGENTS.md` / rules について発火しなかった問題が修正**、`parallel() expects an array of functions, not promises` で即失敗する workflow の問題、停止した背景コマンド / エージェント / Monitor / MCP 呼び出しがアプリ再起動やセッション再開で**勝手に再実行される問題**、v2.1.341〜346 で**ユーザーが覚えさせたパスワード・コードを Claude がオートメモリから消してしまう問題**、auto モードが `PreToolUse` / `PermissionRequest` フックで `package.json` 等に言及しているだけで最初の編集を拒否する問題（v2.1.346 の回帰）。Codex 側は**安定版 0.178.0（2026-12-15）がリリース**。）

前回: 2026-12-16（**v2.1.347**（2026-12-14）を反映。ハーネス観点の目玉は **(1) `CLAUDE_CONFIG_DIR` の破壊的変更** — 設定すると **`~/.claude` の指示（CLAUDE.md / rules）が読み込まれなくなる**。残したい場合は新 config dir の `CLAUDE.md` に `@~/.claude/CLAUDE.md` を書き、`rules` を `~/.claude/rules` へリンクする（**グローバル指示を前提にした複数アカウント運用ハーネスは要修正**。memory.md ページは本巡回時点で未追随＝changelog 先行）、**(2) Bash 許可ルールの破壊的変更** — `Bash(rm *)` / `Bash(sed *)` 等の allow ルールが **`xargs` 経由で実行される同名コマンドをカバーしなくなった**（確認プロンプトになり `claude -p` では拒否）。あわせて **Agent SDK / GitHub Actions では、`$` やブラケット等のシェル構文を含む read-only Bash コマンドにもアプリの許可または `Bash` allow ルールが必要**になった、**(3) `rm` ガード新設** — macOS / Linux / WSL で**ホームディレクトリ・ディスク全体・トップレベルのシステムディレクトリの `rm` をスクリプト内からでも拒否**（セルフホストランナーと一時 config dir では無効）。Bazel 8 以前がユーザー権限で再ビルドする構成では `--action_env=PATH=<your PATH>` / `--host_action_env=PATH=<your PATH>` の設定が必要、**(4) MCP サーバー由来スキルがクラウドプロバイダに対応**（Bedrock / Claude Platform on AWS / Google Cloud Agent Platform / Claude Models on Google Cloud / Microsoft Foundry。管理者が managed settings で `disableDirectMcpSkills: false` を設定。`claude -p` では依然非対応。**今回あわせて specs/claude/mcp.md に §8.15 として MCP スキルの本格収載を実施**）、**(5) MCP タスクの適用範囲拡大**（フォーク内・VS Code / Desktop のサブエージェント内・両アプリの Bedrock / Vertex / Foundry）、**(6) `/code-review` の指摘ラベル変更** — セキュリティと `REVIEW.md` 由来の指摘にラベルが付き、**「Important」ラベルは廃止**（ラベルなし＝重要、という整理）。ターゲット省略時は Graphite / git-town スタックの**現在のブランチのみ**をレビュー、**(7) スキル / コマンドの `$N` 展開ルール変更** — **`$N` は1桁のみ**になり 10 番目以降は `$ARGUMENTS[10]` を使う（`$20` のような価格表記が引数で上書きされる問題の修正）。**大文字1〜2文字の直後の `$N`（例: `ID$1`）はリテラルのまま残る**、**(8) auto モードのブロック解除プロンプト新設**（Claude が停止したときに表示。ターミナルのコマンドは `ctrl+x y` で常に許可、`ctrl+x o` で1回だけ許可）、**(9) サブエージェント関連の重要修正** — **`report` / `summary` / `findings` / `analysis` で始まる `.md` ファイルをサブエージェントが書けなかった問題が修正**（調査レポートを書かせるハーネスの既知の落とし穴が解消）、`SessionStart` フックが `CLAUDE_ENV_FILE` へ追記する際に resume / compaction のたびに同じ行を重複追加し全 Bash コマンドが失敗し得た問題、`/clear` 後に `SessionStart` フックメッセージが出ない問題、プラグインの `InstructionsLoaded` フックが `claude -p` 起動時に走らない問題、`WebFetch` allow ルールがサブエージェント経由のページ取得をカバーせず auto モードが毎回レビューしていた問題、フックの `watchPaths` に巨大ディレクトリを指定すると入力が数秒固まる問題。ドキュメント側では **`InstructionsLoaded` が v2.1.346 以降 AGENTS.md の直接読み込みでも発火するよう変更**されていたため specs/claude/hooks.md の「発火しない」記述を訂正。Codex CLI は**新安定版なし**（0.177.4 のまま。プレリリースは 0.179.0-alpha.4〔2026-12-15〕まで進行）。前回2026-12-15の巡回要約は下記参照。）

前回: 2026-12-15（**新バージョンなし。最新安定版は v2.1.346 のまま**（公式 changelog ページ・GitHub CHANGELOG.md とも先頭エントリは 2.1.346〔2026-12-11〕）。**巡回対象 69 URL のうち code.claude.com 配下で変化したのは `code-review-local.md` の1件のみ**（他は全件バイト単位で同一）。この1ページから **specs 未反映の事実を2点確認し specs/claude/skills-and-commands.md に反映**: **(1) `/code-review --include-nits` / `--include-pre-existing`（v2.1.339）** — **Claude Opus 5.5 と Fable では `max` 未満の effort で nit と pre-existing バグが既定で非表示**になっており、既定非表示はターミナルに加え **v2.1.347 以降は `claude -p` / Agent SDK にも適用**される。ただしセキュリティ問題または `REVIEW.md` 違反と判定された指摘は常に表示され、`claude -p` 出力では `category` が `security` / `review-md` になる。**ハーネス観点では「レビューが静かになった」原因がこの既定変更である可能性を疑うべき**で、網羅的なレビューを回す CI / スクリプトは両フラグの明示付与を検討する、**(2) `/eval-builder`（public beta、v2.1.346+）** — 過去の PR から「バグ混入→後日修正」を抽出してテストセット化し、`/code-review` の取りこぼしを可視化して `REVIEW.md` ルールをチューニングするコマンド。**kb/update-history.md で2回 TODO として積み残されていた領域**を今回収載（要 Claude サブスクリプション／API キー不可、テレメトリ有効、フルクローン、Opus 5 以外のモデル、HIPAA 組織は不可）。あわせて **ローカルレビューの `REVIEW.md` 参照のバージョン要件**（ルートは v2.1.333+、サブディレクトリは v2.1.334+）を同ファイルに明記。**Claude Code 本体の changelog 更新は不要**（両事実とも既存バージョンのドキュメント追補であり新リリースではない）。前回2026-12-14の巡回要約は下記参照。）

前回: 2026-12-14（**新バージョンなし。最新安定版は v2.1.346 のまま**。GitHub の `anthropics/claude-code` CHANGELOG.md の先頭エントリも 2.1.346 で変わらず。**巡回対象の公式ドキュメント 69 URL のうち code.claude.com 配下は全件がバイト単位で前回と同一**（llms.txt / changelog / settings / settings-reference / skills / hooks / mcp / agent-teams / best-practices / sub-agents / tools-reference / plugins 配下 / mods 配下 / code-review 配下 / cloud-environments / claude-security ほか）。**specs/claude/ の更新は不要**。変更が出たのは Codex 側（learn.chatgpt.com）と GitHub / スキルディレクトリの各ページのみ。前回2026-12-13の巡回要約は下記参照。）

前回: 2026-12-13（**v2.1.331〜v2.1.346**（2026-11-23〜12-11、公開12バージョン。2.1.338 / 342〜344 は未公開）を一括反映。3週間分のため影響の大きい変更を厳選。ハーネス観点の目玉は **(1) 新フックイベント2種** — **`PreSkillShellCommand`**（v2.1.332。スキル / コマンドのインライン shell コマンドをロード時に拒否できる。**v2.1.331 以前では設定ファイルに書くと起動時にダイアログが出る**ため導入は全端末更新後に）と **`Interrupt`**（v2.1.335。ターンが中断されたときに発火し、人 / 他セッション / システムのどれが止めたかを報告）、**(2) MCP サーバー由来スキル（beta）**（v2.1.332。`/` メニューに `server:skill` 形式で表示。既存スキルの名前は不変）、**(3) スキルのバックグラウンド実行**（v2.1.337。Desktop / クラウド / Remote Control で実行中スキルを「Run in background」へ。frontmatter `background: false` で会話内に固定）、**(4) mods API の大規模拡張**（v2.1.333 で `$.session.load` / `$.ui.render` / `$.ui.key` / `$.http.stream` / `$.fs.remove`・`rename`・`copy` / `$.store` の compare-and-set / `$.tool.register` の traits / `lasts: "transcript"` な `$.state` ほか数十項目。v2.1.339 で `$.model.complete` / `$.model.stream` に messages・tools・`from` 追加）、**(5) サンドボックス既定の硬化**（v2.1.341: サンドボックス化コマンドが SSH / クラウド等の保存済み credential を**既定で読めなくなった** — `sandbox.filesystem.allowRead` で個別許可、`sandbox.credentials.preset: "none"` で全許可。v2.1.346: Claude Code 自身のプログラムを read-only 化、macOS で `sandbox.allowNewRepositories`）、**(6) auto モードの判定強化**（v2.1.340: MCP のブラウザ / シミュレータ操作をルール許可でもブロック可能に。v2.1.345: スキル / コマンド / エージェントのフック由来の approve を無視、サンドボックス化 Bash も通常どおり検査〔`sandbox.autoAllowBashIfSandboxed` は承認しなくなった〕。v2.1.346: `PreToolUse` / `PermissionRequest` フックが走らせるスクリプトへの Claude の編集も検査）、**(7) プラグイン / スキルの frontmatter 64KB 上限**（v2.1.340。超過するとロードされず `/status` がファイル名を表示）、**(8) `/code-review` の REVIEW.md 対応**（v2.1.333 でリポジトリ既定ブランチのルート REVIEW.md、v2.1.334 でフォルダ階層の REVIEW.md も参照）、**(9) `/release-notes` → `/changelog` 改名**（v2.1.345。旧名も有効）、**(10) 新しい managed / 一般設定**（`lockedEffortLevel` / `customHeadersHelper` / `permissions.webFetchAllowRulesSkipAsk` / `sandbox.allowManagedExcludedCommandsOnly` / `allowedAdminConsoleOrgUUIDs` / `disableWindowsBashCommandSplit` / `BASH_DEFAULT_BACKGROUND_TIMEOUT_MS` / `OTEL_LOG_SYSTEM_PROMPTS` 等。specs/claude/configuration.md に反映）、**(11) フック入力の追加フィールド**（v2.1.337: MCP サーバー詳細に `built_in`。v2.1.345: ツール / 権限 / Stop フックに `model` と `context_window.context_window_size`）、**(12) 組み込みプラグイン化の進行**（v2.1.333 で `/stickers`・`/radio`・spinner tips・タブタイトルのビジーマーク等が `/plugin` でオフにできる組み込みプラグインへ）、**(13) Windows の Bash バックスラッシュ扱い変更**（v2.1.340 で Git Bash 準拠へ。**2重バックスラッシュを入れる `PreToolUse` フックは削除すべき** — v2.1.341 以降そうしたフックの結果はほとんど拒否され、`rm` が誤ったファイルを削除し得る）、**(14) auto-compact の既定が 1M モデルで約 400K へ**（v2.1.334）、**(15) `claude mcp get` が秘密ヘッダ / 環境変数値を `[REDACTED]` 表示**（v2.1.346。値を読むスクリプトは要修正）、**(16) `--allowedTools` / `--tools` をスペース区切り複数値で渡すと起動失敗**（v2.1.333。`--allowedTools "Read,Edit,Write"` の形に）、**(17) バイナリの AOT コンパイル化**（v2.1.339。`BUN_INSPECT` / 多くの `BUN_OPTIONS` を無視、Linux / macOS で 540KB 以上のスタック上限が必要）、**(18) VS Code 拡張の new look**（v2.1.333 で `claudeCode.newLook` 導入 → v2.1.339 で新規インストールの既定に）。モデル面では **Haiku 5.5 が Bedrock / Vertex / Foundry の `/model` に追加**（v2.1.339）、**Foundry 既定が Sonnet 5.5 へ**（v2.1.332）、**cryptanalysis 判定で Fable 5.2→5.1 / Opus 5.5→Opus 5 への自動切替**（v2.1.345）。Claude Tag（Slack）が **Team / Enterprise で GA**（v2.1.345））

前回: 2026-11-22（**v2.1.330**（2026-11-20）を反映。改善14件・バグ修正98件の大規模リリース。ハーネス観点の目玉は **(1) Enterprise Admin Console サインイン対応** — `claude auth login` 後に組織の設定・クラウドプロバイダ / ゲートウェイを適用。managed settings に新キー **`enforceAnthropicSignIn`**（v2.1.329+。claude.ai ログインまたは Admin Console サインインを強制。specs/claude/configuration.md に反映）、**(2) 組み込み mod「easel」** — チャート描画ツールと MCP 時系列結果下の自動チャート（`cc-plugin-easel`。Pro / Max / 一部 Team・Enterprise、macOS / Linux。`/config` の Auto charts でオフ、`/plugin` で無効化可）、**(3) スケジュールタスク・`/loop` の実行期間が 7 日→30 日に延長**（本リリース以前作成のタスクは 7 日のまま）、**(4) ルート / ホーム / トップレベルフォルダ / 作業フォルダ宛の `rm` の承認要求拡大**（無人なら拒否）、**(5) `deniedMcpServers` の name エントリが同一 URL の他コネクタを隠さなくなった**（全部ブロックするには URL を deny）、**(6) スキルの `model` 設定の波及縮小** — `context: fork` 以外のスキルではサブエージェント・フォーク・コンパクション・`/recap` はセッションモデルのまま、**(7) prompt フックの `model` フィールドがモデルエイリアス（`haiku` 等）を受理**、**(8) 2.1.329 の `max_tokens` 自動リトライ削除を撤回**（リトライ復活）、**(9) 認識されないモデル名に "sonnet" / "haiku" を含む場合も短いシステムプロンプトを使用**（`CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT=0` で全モデルにフルプロンプト）、**(10) `CLAUDE_CODE_FULL_SIGN_IN_LINK=1`**（短縮サインインリンクでなくフル URL を表示）、**(11) 重要修正: `ExitWorktree` が別の実行中セッションの worktree を削除し得る問題 / 複数プロセス同時保存での user settings 喪失 / WebFetch の数分フリーズ・空結果 / コンパクション直後の数分フリーズ / 不正スキーマ MCP ツール多数での「JSON schema is invalid」とセッションファイル肥大 / `/rewind` が古いファイル版を復元し得る問題 / サブエージェント宣言 MCP サーバーの早期シャットダウン**。ドキュメント側の実質改訂: **tools-reference の WebFetch 節全面改稿＋「web-fetch サブエージェント」節新設**（v2.1.287+ で claude.ai サインイン時は組み込み `web-fetch` サブエージェントがページを読む。メイン会話・フォーク・teammates は WebFetch ツール自体を持たない。既定 Haiku で実行。`Agent(web-fetch)` の deny ルールでオフ。SubagentStart / SubagentStop フックは managed settings のもののみ実行、他は `WebFetch` マッチの PreToolUse / PostToolUse で代替。LLM ゲートウェイ経由は v2.1.330+ でサブエージェントオフ。specs/claude/tools.md に反映）、**Claude プロジェクトのクラウドスレッドがリポジトリの skills / agents / commands をロードするように**（従来「ロードされない」から大転換。例外: 2026-10-01 以前開始のスレッド・ドット始まりリポジトリ名・self-hosted 環境。`.mcp.json` サーバーと `.claude/settings.json` の hooks / permission rules / `env` は引き続き非ロード。specs/claude/skills-and-commands.md に反映）、**MCP タスクのクラウドセッション対応**（アカウント / 組織単位で Anthropic が有効化。設定での確認・切替不可。specs/claude/mcp.md に反映）＋ MCP タスクサーバー実装者向け `ttlMs` / `pollIntervalMs` 推奨値の新節、**スキルフックのライフサイクル明文化**（スキル起動前は実行されず、exit や `/clear` / `/resume` で解除。specs/claude/hooks.md に反映）、**PostToolUse が managed settings 由来ならメイン会話で一部の失敗呼び出し後にも実行**（`tool_response` は文字列のエラーテキスト）、**code-mode のフック失敗挙動の v2.1.329+ 明文化**（`the hook did not finish`〔タイムアウト / agent フック無裁定〕以外のフック失敗はコードからの呼び出しが既定で実行される。ガード用フックは `onFailure: "block"` 必須）、**mods の v2.1.326+ 機能の docs 収載**（`tool.judge` / `tool.run` / `session.stop` イベント、`$.wasm.compile`、`$.process.hookEnv`、`$.session.info`、`AgentRow` 要素、`$.fs.read` の offset / length 部分読み、`$.clock` API）、**subagent の auto モード最終レポート審査の明文化**（Agent ツール起動のサブエージェント終了時、classifier が作業と最終レポートを審査してから配信。agent team teammate は対象外）、goal の評価トークンは「メインターン支出に加えて課金」に表現変更。Codex CLI は新安定版なし（0.171.0 のまま。プレリリースは 0.173.0-alpha.4〔2026-11-21〕まで進行。公式 changelog ページは 0.171.0 まで収載に追いつき、過去版 0.143〜0.144 系の詳細もバックフィル。docs 側の実質差分なし）。スキルエコシステム巡回（Phase 3.5）は前回 2026-11-17 から7日以内のためスキップ。前回2026-11-21の巡回要約は下記参照。）

前回: 2026-11-21（**v2.1.329**（2026-11-19）を反映。改善10件・バグ修正91件を含む大規模リリース。ハーネス観点の目玉は **(1) `/code-review` のターゲット変更** — ターゲット無指定時はほとんどのモデルでブランチ全体をデフォルトブランチと比較してレビュー（マルチコミットブランチで diff を失うバグも修正。PR 番号 / URL 指定時は `gh pr diff` 失敗でレビューせず停止）、**(2) スケジュールタスクの保存仕様変更** — 新しいサインイン済みセッションでは旧バージョン保存のタスクの多くが再登録必要（自セッションの `--resume` では従来通り実行）。「Exit and stop tasks」がスケジュールタスクも終了し resume 後に走らなくなった、**(3) Code Mode の挙動変更多数** — エラーになった PreToolUse フックが既定でスクリプトのツール呼び出しを拒否しなくなった（拒否必須のフックは `onFailure: "block"` を設定。Code Mode 外と同じ fail-open に統一）/ テレメトリ・nonessential traffic・feature flags オフでも起動可（managed settings でオフ維持可）/ OTel イベント・メトリクスと併用可 / 256 MiB 超の行レンジ読み取り拒否 / `log`・`preview`・`sleep` を自前宣言するスクリプトも実行可 / 暴走ループをメモリ上限で停止 / 4,096 ツール超セッションでの `tools` アクセス喪失修正、**(4) auto モードの `git status` 実行頻度削減**（大規模リポジトリでの待ち時間減。作業ツリー未確認の間は変更破棄系 git コマンドがブロックされうる）、**(5) `/tasks` の拡充** — スケジュールタスク・`/loop` wakeup・goal・会話のフォークを一覧し x で停止可。ヘッダ / フッタのバックグラウンド数がシェル・モニター・MCP 呼び出し・エージェント・ワークフロー・スケジュールタスクを合算した1つの数字に、**(6) Stop / SubagentStop フックの `background_tasks` で Monitor のスクリプトが `shell` でなく `monitor` として列挙**、**(7) 2.1.326 の `max_tokens` エラー時自動リトライを撤回**（出力トークンが少ないゲートウェイ配下は `CLAUDE_CODE_MAX_OUTPUT_TOKENS` で対応）、**(8) macOS computer use の安全ルール更新**（一部アクション拒否・一部アプリのアクセス縮小）、**(9) 重要修正: `~/.claude.json` がネットワーク停滞・ファイルロックで既定値にリセットされる問題 / macOS Keychain 書き込み不可時の繰り返しサインアウト / `/terminal-setup` の VS Code 設定破壊 / IDE diff 受理ファイルの最終改行・BOM 喪失 / ステータスライン無限出力のフリーズ / バックグラウンドシェル・Remote Control の旧会話メモリ保持 / Agent ツール `effort` パラメータの named teammates 無視 / `--add-dir` が作業ディレクトリ・ホーム起動時に新規 skills / commands / agents フォルダを見落とす問題 / pre-warmed プロセス起動セッションの `autoCompactWindow` 無視**。ドキュメント側の実質改訂: **サブエージェント effort の解決順序を明文化**（`CLAUDE_CODE_EFFORT_LEVEL` → 起動元サブエージェントの `effort` / ターン限定レベル〔スキルの `effort` 等〕→ `CLAUDE_CODE_SUBAGENT_EFFORT` → セッションレベル〔メイン会話と同一モデル時のみ〕。fork / forked skill / teammate は対象外。specs/claude/configuration.md に反映）、**claude.ai カタログ系ツール7種を tools-reference に収載**（`ListPlugins` / `ListSkills` / `SearchPlugins` / `SearchSkills` / `SuggestPluginInstall` / `SuggestSkills` / `propose_skills`。バックグラウンドサブエージェントも List* / Search* 系を保持。specs/claude/tools.md に反映）、**終了済みサブエージェントのトランスクリプト再表示**（v2.1.319+。`/tasks` →「Earlier in this session」。`CLAUDE_CODE_SUBAGENT_HISTORY=0` で行を非表示）、**`onFailure: "block"` の MCP failure 定義**（サーバー未接続またはツールのエラー応答。PreToolUse / UserPromptSubmit 等では `{}` か `reason` 以外のフック出力フィールドを設定する JSON を除く非空応答も失敗扱い。specs/claude/hooks.md に反映）、**UserPromptSubmit の Code Mode コード出力発火は v2.1.328 より前のみ**（以後は PostToolUse の `updatedToolOutput` でリダクション）、**不正スキーマ MCP ツールの除外が feature flag 取得オフでも実行**（v2.1.328+。specs/claude/mcp.md に反映）、**sandbox の `objects` / `refs` フォルダ保護が削除からリネームに**（v2.1.315+。`<name>.claude-sandbox-quarantine-<hex>` に隔離、内容は保持）、**code-mode ページに「Require approval for a command」「Approve each piece of code first」節**（auto / bypass でもプロンプトさせたいコマンドは `ask` ルール、コード自体の事前承認は `REPL` への `ask` ルール）、**cli-reference に `--correlation-id` / `--metadata`**（v2.1.328+。`--environment` 用）と **`claude auth status` の `loginExpiresAt`**（v2.1.318+）、**`--settings` はリスト設定がファイル側とマージされる旨明記**、**skills の `paths` 相対基準明文化**（メイン会話では同一 worktree 内の `cd` 後も primary working directory 基準。specs/claude/skills-and-commands.md に反映）。前回2026-11-20の巡回要約は下記参照。）

前回: 2026-11-20（**v2.1.328**（2026-11-19）を反映。改善19件・バグ修正91件を含む大規模リリース。ハーネス観点の目玉は **(1) サードパーティプロバイダへの auto モード展開** — Bedrock / Google Cloud Agent Platform / Microsoft Foundry / Claude apps gateway の Opus 4.6・Sonnet 4.6 で auto モード追加。モード未設定の対話セッションは auto で開始し、plan mode / Bash プロンプトも auto を使用・提案（`disableAutoMode` で両方オフ）、**(2) `mcp_tool` フックの `onFailure: "block"` 対応**（command / HTTP と同様、フック呼び出し失敗でアクションをブロック可能に。specs/claude/hooks.md に反映）、**(3) `/code-review` のレビュー方針変更** — ほとんどのモデルでバグと CLAUDE.md 違反のみ報告（クリーンアップは `/simplify` へ）、指摘に Important / Pre-existing / Nit の重要度付与、サマリ末尾に修正案（specs/claude/skills-and-commands.md に反映）、**(4) Code Mode の改善多数** — UserPromptSubmit フック（managed 含む）がスクリプト出力に走らなくなった（リダクションは PostToolUse の `updatedToolOutput` で）/ auto・bypass モードで 0.75 秒ポーズ削除 / MCP サーバー接続中・サーバー一覧変化の通知 / 実行中コマンドと出力の表示 / 失敗時に実行中だったツール呼び出しを通知ほか修正多数、**(5) `deniedMcpServers` の `claude.ai <name>` 形式がクラウド / self-hosted runner セッションにも適用**、**(6) managed PostToolUse フックが実行前拒否の呼び出しで発火しなくなった**（ログ・書き換え・ブロックなし。PostToolBatch には届く）、**(7) PermissionRequest フックで sandbox 除外コマンドに書き換えられたシェルコマンドはサンドボックス外で実行**、**(8) `CLAUDE_CODE_DISABLE_DEFERRED_TOOL_RESUME` 追加**（`claude -p --resume` / `--continue` がフック保留のツール呼び出しを実行するのを停止）、**(9) 重要修正: zsh の `=` で始まる語での Bash 失敗（`echo ====` 等）/ 自動コンパクションが古いシステムプロンプトを再利用 / スケジュールタスクファイル読めず他のタスクを消す / `anyOf` 始まりスキーマの MCP ツール消失 / トークンカウントの二重計上**。ドキュメント側の実質改訂: **MCP 切断通知の2種分化**（`still retrying`＝最長約1日バックグラウンドリトライ継続。specs/claude/mcp.md に反映）、**`autoCompactWindow` の上限 1M 記載撤廃**（「100000 以上」に。settings-reference / sub-agents / env-vars / model-config 一斉改訂。specs/claude/configuration.md ほかに反映）、**サブエージェント `autoCompactWindow` と環境変数併設時は最小値を使用**（v2.1.312+ の挙動を明文化）、**`CLAUDE_CODE_DISABLE_PROXY_SCHEME_REPAIR`**（v2.1.327+）と **`OTEL_RESOURCE_INCLUDE_HOST`** の env-vars / settings-reference 収載、**`/tui` の `classic` 正式名化**（v2.1.327+）、PermissionRequest の `behavior: "allow"` は deny ルールを上書きできないが **mod は上書きし得る**旨の明文化。スキルエコシステム巡回（Phase 3.5）は前回 2026-11-17 から7日以内のためスキップ。Codex CLI は新安定版なし（0.170.0 のまま。プレリリースは 0.172.0-alpha.2〔2026-11-19〕まで進行。docs 側の実質差分なし）。前回2026-11-19の巡回要約は下記参照。）

前回: 2026-11-19（**v2.1.327**（2026-11-17）を反映。改善26件・バグ修正100件を含む品質リリース。ハーネス観点の目玉は **(1) 権限・パスチェックの継続硬化** — 一部シンボリックリンクをパスチェックが拒否 / 「作業ディレクトリ内」の判定変更で一部パスが確認要求に / `permissions.blockReadsOutsideWorkingDirectories` が bypass・auto モードでもより多くの Bash コマンドを確認（auto では一部拒否）＋ Read / Edit deny ルール該当パスを名指しする Bash コマンドの拒否拡大 / auto モードが `Bash(pnpm dlx *)` 等のパッケージ実行系 allow ルールとそのパス・バージョン形（`/usr/bin/npm run:*`）も無視 / 変数展開で非常に長くなるコマンドは拒否 / PowerShell ツールはルール名指しでももう1段確認、**(2) `ExitWorktree` が未保存作業を持ち得る worktree の削除前に確認**（don't-ask モード・無人では allow ルール / auto / bypass がない限り拒否）、**(3) サブエージェントの挙動変更** — 兄弟のメッセージで再開されたサブエージェントはセッションの権限設定に従う / モデル未指定サブエージェントは `/model` 後の再開でも開始時モデルを維持 / Bedrock・Vertex・Foundry の進捗サマリは短いノートから生成（トークン大幅削減）、**(4) MCP 関連** — `claude mcp add-json <name> -` で stdin から JSON 読込（トークンをコマンドラインに残さない）/ `claude mcp add --scope project` が `mcpServers` キーなしの `.mcp.json` を上書きせず停止 / `mcp add`・`mcp remove` が `.mcp.json` の他のトップレベルキーを消すバグ修正 / MCP サーバーログは elicitation の mode・action・フィールド名のみ記録（中身は記録しない）、**(5) auto モードの classifier フォールバック課金の廃止予告**（今後のリリースで削除。チェック対象アクションは確認要求または拒否に）、**(6) `/status` に壊れた agent / skill / command / output style ファイル・keybinding エラー・利用不可 sandbox・無視された権限設定・マッチしないフックマッチャの一覧**、**(7) Code Mode がツール呼び出しをフックする mod と共存可能に**（起動拒否を解消）、**(8) 最初の Bash コマンド高速化**（承認前にシェル起動ファイルを先行実行。`CLAUDE_CODE_DISABLE_SHELL_HEAD_START=1` でオフ）、**(9) 重要修正: 出力トークン上限カット直後のコンパクションがツール呼び出しを失う / `--agents` のエージェントがプラグインロードで消える / コンパクション後の既読全文ファイルで Edit が「File has not been read yet」/ 異モデル teammates が lead のコンテキスト上限・モデルでコンパクション / Remote Control worktree モードの停止が実行中セッションの `.env` 等 git-ignored ファイルを削除**。ドキュメント側の実質改訂: **mods API の `$.agent` に `call` / `limits` 追加**（v2.1.326+。specs/claude/skills-and-commands.md に反映）＋ **mod コマンドの `{ text, isTextDisplayOnly: true }`**（v2.1.326+。`next` を呼ばないフックから返すと Claude に読ませずテキスト表示）、**HTTP フック allowlist の managed settings 適用方法変更の明文化**（specs/claude/hooks.md に反映）、settings-reference の `requiredVersionRange` に Desktop アプリ同梱 Claude Code は上限を超え得る旨の注記、sub-agents の `memory` フィールド説明がコードベースパターンから「ユーザーの好み・訂正・プロジェクト決定」中心に改訂。スキルエコシステム巡回（Phase 3.5）は前回 2026-11-17 から7日以内のためスキップ。Codex CLI は**安定版 0.169.1（2026-11-17）と 0.170.0（2026-11-18）がリリース**（0.170.0 の目玉は TUI の realtime 音声通話 WebRTC 対応・OTLP HTTP エクスポータの認証ヘッダ自動更新・環境をまたぐ同名 MCP サーバーの実験的対応。specs/codex/changelog.md 参照）。前回2026-11-18の巡回要約は下記参照。）

前回: 2026-11-18（**v2.1.326**（2026-11-16）を反映。改善59件・バグ修正233件を含む大規模な品質・堅牢化リリース。ハーネス観点の目玉は **(1) Code Mode が agent teams と併用可能に**（v2.1.326+。チームメイトは既定の in-process 表示モードで Code Mode 実行、split pane は Code Mode なしで開始）、**(2) 権限・サンドボックス硬化の大波** — auto モードが従来実行していた一部シェルコマンドを停止 / macOS の一部 Bash コマンドが確認要求または拒否に / フックの `"decision": "block"` がより多くのケースで維持（常に block を出すフックは従来素通りだった呼び出しもブロックし始める）/ sandboxed コマンドが機微なホームフォルダへ既定で書き込み不可（`sandbox.filesystem.allowWrite` で個別許可。user / managed settings のみ）/ Bash サンドボックスが `/sandbox`・`/cd` まで状態を保持 / `cp`・`mv` の一部が確認要求に / bypassPermissions モードでも一部ツール呼び出しが確認要求・無人なら拒否に / auto モードがプログラム名なし・`$HOME` 始まり等のワイルドカード allow ルールを無視、**(3) サインインファイル保護**（ファイルツールが `.credentials.json` 等 Claude Code のサインインファイルへの書き込みを拒否、Bash 権限チェックも到達前に確認）、**(4) worktree 隔離サブエージェントが共有ブランチを書き換え得る git コマンドを全リポジトリで拒否**＋`ExitWorktree` はバックグラウンドサブエージェント / シェル実行中の worktree 削除を拒否（`discard_changes` 指定時を除く）、**(5) auto モード既定化の拡大**（モード未設定のターミナル / VS Code セッションは Manual でなく auto で開始〔組織ポリシー未ロード時〕。HIPAA 構成組織も auto 既定・`disableAutoMode` でオフ）、**(6) 不正な `--allowedTools` / `--disallowedTools` / `--tools` 値への起動時警告**、**(7) プラグイン変更**（malformed な `plugin.json` 表示フィールドで拒否されていたプラグインがフック・MCP サーバー込みでロードされるように〔管理者はデプロイ済みプラグイン要確認〕/ アンインストールが MCP バンドル展開ファイルも削除）、**(8) plan mode の自動コンパクションが応答モデル（opusplan なら Opus）を使用**（コスト増に注意）、**(9) self-hosted runner に built-in `gh api`**（Linux / macOS で `gh` なし時に Anthropic 経由で既定提供。`--use-anthropic-gh false` でオフ）、**(10) `/update-config` のコンテキスト使用を 93K→13K トークンに削減**、**(11) `OTEL_RESOURCE_INCLUDE_HOST`**（`host.name` / `host.id` を OTel リソース属性に追加。既定オフ）。ドキュメント側の改訂: hooks の `StopFailure` エラータイプから **`overloaded` が削除**＋ **exit code 2 と JSON の優先順位を明文化**（`continue: false` を含む JSON は `Stop` / `SubagentStop` 等で exit 2 に優先しターン終了。`PreToolUse` はフィールド有無に関わらずブロック維持）、code-mode の対応外アカウントに Claude Models on Google Cloud (Anthropic managed) 追加、model-config のレジューム時モデル復元節が削除（整理）、sub-agents の @-mention 表現緩和（「実行を保証」→「実行を指示」）、desktop-ios-simulator に iPhone Duo フォルダブル対応（Xcode 27.1+）。スキルエコシステム巡回（Phase 3.5）は前回 2026-11-17 から7日以内のためスキップ。Codex CLI は新安定版なし（0.169.0 のまま。プレリリースは 0.171.0-alpha.12〔2026-11-17〕まで進行。docs 側は hooks の **`hooks.json` 探索スコープ表の明文化**〔System `/etc/codex/hooks.json`・Windows `%ProgramData%\OpenAI\Codex\hooks.json`・User `$CODEX_HOME/hooks.json`・trusted project `.codex/hooks.json`。specs/codex/configuration.md に反映〕と app-server の stdio トランスポート例追加、ナビの「Using GPT-6」→「Using GPT-6.2 Astra」差し替え）。前回2026-11-17の巡回要約は下記参照。）

前回: 2026-11-17（**新リリースなし。v2.1.325 のまま**（公式 changelog ページも前回から変更なし）。ドキュメント側の差分は hooks.md の1点のみ: elicitation フック検証手順のデバッグログ確認文言を緩和（「`Elicitation resolved by hook: {"action":"accept",...}` で終わる行」→「`Elicitation resolved by hook:` と `accept` を含む行」）で仕様変更なし。追跡対象の他の docs ページ・llms.txt はすべて不変。**スキルエコシステム巡回（Phase 3.5）を実施**（前回 2026-11-10 から7日経過）: claude.com/plugins に **Anthropic verified「Code Review」プラグイン新掲載**（複数専門エージェント＋確信度スコアリングの PR 自動レビュー。計 532 プラグイン）、anthropics/skills はスキル追加なし（Office 系スキルの保守更新のみ）、skills.sh は design-mobile-apps が 7 位 1.5M で継続性確認（Tier B 追加）。詳細は kb/skills/_index.md・recommended.md 参照。Codex CLI は新安定版なし（0.169.0 のまま。プレリリースは 0.171.0-alpha.8〔2026-11-16〕まで進行。app-server docs に `model/list` の `modelProvider` と gateway OAuth のプロバイダ別サインインを追記。specs/codex/changelog.md 参照）。前回2026-11-16の巡回要約は下記参照。）

前回: 2026-11-16（**v2.1.325**（2026-11-13）を反映（2026-11-15 巡回で検出・本巡回で確定。2026-11-16 時点で公式 changelog に新エントリなし）。ハーネス観点の目玉は **(1) sandboxed Bash コマンドが既定で通常の権限フローに従うように変更**（従来のプロンプトなし実行は `sandbox.autoAllowBashIfSandboxed: true` で opt-in。managed settings でサンドボックス有効化する組織は最上位 managed ソースに同キー設定が必要）、**(2) read-only git コマンドも信頼外リポジトリでは確認を要求**（プロンプトなしは `--add-dir` で名指し。`additionalDirectories` 設定では不可）、**(3) スケジュールタスク / `/loop` が `allowed-tools` やフックを宣言するスキルの実行前に確認を要求**（無人実行には `Skill(name)` を `permissions.allow` に追加）、**(4) `pluginDigests` 非推奨・無視**（managed の `prependPlugins` / `appendPlugins` 宣言プラグインは組織のものとして扱う）、**(5) VSCode のプロンプトサジェスト**（Tab 受諾。`promptSuggestionEnabled: false` で無効化）、**(6) セキュリティ修正多数**（zstd 圧縮レスポンスのデコード問題、Bash 権限チェックの隙〔複合コマンドの確認なし実行・allow ルールの別プログラム実行〕、相対 deny/ask ルールの `cd` 後カバー漏れ、プラグイン MCP ルールの大文字小文字すり抜け等。88 修正）。詳細は下記 v2.1.325 セクション参照。llms.txt はインデックス再編のみ（plugins.md が plugins/* 配下再編で索引から削除。ページ自体は存続）で新規ドキュメントなし。スキルエコシステム巡回（Phase 3.5）は前回 2026-11-10 から7日以内のためスキップ。Codex CLI は新安定版なし（0.169.0 のまま。specs/codex/changelog.md 参照）。前回2026-11-14の巡回要約は下記参照。）

前回: 2026-11-14（**v2.1.323**（2026-11-12）を反映。大型リリース。ハーネス観点の目玉は **(1) Code Mode（実験的 opt-in。Claude が JavaScript を書いてツールを呼ぶ。docs/en/code-mode で有効化・組織単位の無効化。ページ自体は本巡回時点で404＝未公開）**、**(2) `plugin.json` に `engines["claude-code"]`（バージョン範囲外のプラグインはインストール・更新・ロードされず、インストール/更新は範囲に合う最新版を選ぶ）**、**(3) `subagentStatusLine` 設定の削除**と**プラグイン `agent` 設定の非推奨化**、**(4) `claude plugin validate` の強化（TypeScript フックモジュールの型チェック〔警告、`--strict` で fail〕、mod の `engine.create` が足す/除く `$` 名詞の表示）**、**(5) セッション間メッセージ上限が約20→100,000 に大幅緩和**、**(6) 未知モデルIDのコンテキストウィンドウ既定が 200K→1M に変更（`CLAUDE_CODE_DISABLE_1M_CONTEXT=1` で 200K 維持）**、**(7) 権限・サンドボックス硬化多数（sudo/env ラッパー経由の deny/ask すり抜け修正、`Bash(ls*)` 型 allow ルールの抜け修正、symlink 経由の書き込み許可無効化、worktree の git 操作制限、秘密らしき allow ルールはセッション限り等）**、**(8) PreToolUse が allow 後に権限チェックが失敗した場合は「フック未回答」として再判定、PermissionRequest の書き換え入力での失敗は再確認**、**(9) managed プラグインの PreModelSwitch フックロード失敗時は切替拒否→許可に変更**。ドキュメント側も追随（subagentStatusLine 削除、components の Default settings 節削除、ConfigChange の発火しない変更の明文化、sandbox denyWrite の Linux/WSL2 未存在パス無効、keybindings に `ctrl+x =` 系チャットチョード追加等）。スキルエコシステム巡回（Phase 3.5）は前回 2026-11-10 から7日以内のためスキップ。Codex CLI は **0.168.0 / 0.169.0 安定版**（ともに 2026-11-13。specs/codex/changelog.md 参照）。前回2026-11-13の巡回要約は下記参照。）

前回: 2026-11-13（**Claude Code 本体の新バージョンなし。v2.1.322 まで反映済みのまま**（公式 changelog ページも前回から変更なし）。ドキュメント側の実質的差分は skills / commands ページの1点のみ: **`/claude-api` に新サブコマンド `latency-optimize`**（v2.1.319+。既存の Claude API コードのどこで時間を消費しているかを特定し、待ち時間を減らす変更を提案。specs/claude/skills-and-commands.md に反映）。スキルエコシステム巡回（Phase 3.5）は前回から7日以内のためスキップ。Codex CLI は **0.167.2 安定版**（2026-11-11。specs/codex/changelog.md 参照）。前回2026-11-12の巡回要約は下記参照。）

前回: 2026-11-12（**Claude Code 本体の新バージョンなし。v2.1.322 まで反映済みのまま**。一方で**ドキュメント側の更新多数** — model-config（`claude-fable-5` プレフィックスが 5.2 を含む旨を明記、Mantle model IDs 節、Fable usage credits の同意フロー）、cloud-environments（API credentials → **Network secrets** 改名・全プラン対応、リソース / 時間上限）、memory（**MEMORY.md 25KB 上限**）、tools-reference（**非 UTF-8 ファイルの Edit / Write 挙動**）、hooks（shell 既定値・workspace trust 等）、mods reference（**Text の typography props**、`bold` prop 非推奨）。**/code-review ドキュメントが6ページに分割**（code-review-setup / -local / -pull-requests / -customize / -costs / -troubleshooting）、claude-tag docs は claude.com/docs/claude-tag/ へ移設、whats-new/* ページ群は llms.txt から消滅。詳細は各 specs ファイルに反映。Codex CLI は **0.167.1 安定版**（2026-11-10。specs/codex/changelog.md 参照）。前回2026-11-11の巡回要約は下記参照。）

前回: 2026-11-11（**v2.1.321**（2026-11-09）と **v2.1.322**（2026-11-10）を反映。ハーネス観点の目玉は **(1) Claude Fable 5.2 追加**（`claude-fable-5-2`。1Mコンテキスト・$8/$40 per Mtok・キャッシュ読み $0.20/Mtok。`fable` エイリアスの既定解決先に〔gateway セッションは Fable 5 のまま〕、保存済み Fable 5.1 選択は `fable` へ自動移行〔Pro/Max 即時・Team/Enterprise は組織許可後。戻すには `/model claude-fable-5-1`〕、fast mode 対応〔保存済み `fastMode: true` の自動 ON は Fable 5.2 使用中に `/fast` した場合のみ〕、advisor ペアに追加〔Fable 5.2 メインは Fable 5.2 のみ〕、`best` エイリアスは `opus` と同じ解決に変更）、**(2) mods の権限挙動変更**（Claude が書いた mod は auto / bypass モードで確認なしに有効化〔managed `allowUnsandboxedCommands: false` / `allowManagedDomainsOnly` 下でも。`dontAsk` ではロードされない〕＋ mod 自身のツール呼び出し `$.tool.call` / `$.mcp.call` は ask ルール・`dontAsk`・`-p` でも権限プロンプトを出さない〔deny ルールと組織ポリシーは引き続き適用〕＋ `breakPromptCache: true` で実行中会話のシステムプロンプトセクション / ツール説明を変更可能に）、**(3) `claude remote-control` に `--settings <file>`**（起動する全セッションに設定ファイル適用。ファイル変更時は再起動まで新セッション開始せず）、**(4) セキュリティ修正多数**（MCP OAuth リダイレクトで refresh token 等が別ホストへ送られる問題、読み取り専用 Bash コマンドのサンドボックス外実行、`cp`/`mv` のディレクトリ書き込み先への deny ルール / protected-file プロンプト不適用等）、**(5) ネストスキルのロード変更**（`~/.claude/plugins` 内の `.claude/skills` は非ロード・headless セッションは `.claude/skills` の変更を再読込〔`CLAUDE_CODE_PLUGIN_DIR_WATCH=0` でオフ〕）、**(6) v2.1.322 で Vertex の fast mode**（global/us/eu。拒否時は標準速度にフォールバック）。ドキュメント側の改訂: settings-reference に `permissions.denyInsteadOfPrompting` 正式収載（User or managed。managed の `false` より user の `true` が優先）＋ fast mode 対応モデルに Fable 5.2、hooks に MCP ツール巨大結果の「verdict なし」挙動（PreToolUse は呼び出し拒否・他イベントは非ブロッキング。16MiB 超の答えはスキップ→拒否に修正）と長時間プログラムのバックグラウンド起動ガイド、model-config の fable/best エイリアス刷新、advisor ペア表に Fable 5.2、workflows の usage-limit 一時停止が Desktop Code タブ対応＋「Failed at a usage limit」(v2.1.318+) の再実行細則、interactive-mode に Ctrl+R のペースト内容検索（v2.1.314+）、cli-reference に `claude rc` エイリアス、sandboxing にサブディレクトリ起動時の `index.lock` エラー対処、mods/reference に `breakPromptCache`。specs/claude/configuration.md・hooks.md・skills-and-commands.md に反映。Codex CLI は新安定版なし（0.167.0 のまま。プレリリースは 0.169.0-alpha.7〔2026-11-09〕＋ 0.167.0-alpha.4.1 まで進行。公式 changelog ページ・hooks / build-plugins / app-server ドキュメントの差分は特集記事差し替えのみ）。前回2026-11-10の巡回要約は下記参照。）

前回: 2026-11-10（**新リリースなし。v2.1.319 のまま**（公式 changelog ページも前回から変更なし）。ドキュメント側の実質的改訂は settings-reference のみ: **sandbox の詳細キー 9 件の収載を確認し specs/claude/configuration.md に反映** — `sandbox.network.allowUnixSockets` / `allowAllUnixSockets` / `allowLocalBinding` / `tlsTerminate`（実験的 TLS 終端。`mask` の前提）、`sandbox.credentials.allowPlaintextInject`、`sandbox.ignoreViolations`、`sandbox.enableWeakerNestedSandbox` / `enableWeakerNetworkIsolation`、`sandbox.filesystem.allowManagedReadPathsOnly`。commands / claude-tag ページの変更はノイズのみ。Codex CLI も新安定版なし（0.167.0 のまま、プレリリースは 0.169.0-alpha.3〔2026-11-07〕から進行なし。公式 changelog ページ・hooks / build-plugins / app-server ドキュメントとも実質差分なし）。前回2026-11-09の巡回要約は下記参照。）

前回: 2026-11-09（**v2.1.319**（2026-11-06）を反映。ハーネス観点の目玉は **(1) MCPタスクのターミナル対応**（タスク実行のツール呼び出しを即バックグラウンド化・完了時に結果通知。feature-flag 取得なしでも動作＝Bedrock / Vertex / Foundry / LLM gateway / `DISABLE_TELEMETRY` 下でも有効。`CLAUDE_CODE_DISABLE_MCP_TASK_BACKGROUND=1` で待機、`CLAUDE_CODE_DISABLE_MCP_TASKS=1` で無効化）、**(2) `permissions.denyInsteadOfPrompting`**（権限プロンプト待ちになる呼び出しを拒否してターン継続。ターミナル・サブエージェント・チームメイト）、**(3) auto モードのサーバーチェック厳格化**（テレメトリ / フラグオフ時はローカル分類器へのフォールバックなし＝確認か拒否。`CLAUDE_CODE_AUTO_MODE_SERVER=0` で旧挙動。プロジェクト settings / プラグインからの再有効化不可）、**(4) セキュリティ修正多数**（Bash 権限バイパス〔環境変数プレフィックスでコマンド隠蔽〕、worktree 作成時サンドボックス脱出、`sed` の権限チェックスキップ、quoted words の deny/ask ルールすり抜け、`/rewind` の symlink 越し復元等）、**(5) 自己ペース `/loop` の終了挙動変更**（再スケジュールなしのターン終了でループ終了。`CLAUDE_CODE_LOOP_KEEPALIVE=1` で旧挙動）、**(6) `CLAUDE_CODE_DISABLE_FEATURE_FLAGS`**（テレメトリを切らずフラグ取得のみ停止）。ドキュメント側の改訂: **(a) hooks（実質差分11件を反映）** — PostToolUse の割り込み後実行（10秒猶予・timeout 無視で kill・async 回避、v2.1.319 新設節）、deferred ツール利用不能時の挙動変更（pending 中はプロンプト不達・exit 1。破棄は `CLAUDE_CODE_DROP_UNAVAILABLE_DEFERRED_TOOL=1`。旧記述は陳腐化していたため修正）、PermissionRequest の decision 制御表（`interrupt`・allow は deny ルールを上書き不可・`updatedInput` 再評価）＋プロンプト不可セッションでの発火とデフォルト deny＋permission update エントリ型6種 / destination 4値表、ユーザー操作必須ツール（AskUserQuestion / ExitPlanMode は allow+`updatedInput` 必須、`requiresUserInteraction` ツールはフック allow でスキップ不可）、`if` 単一セグメントパターンは cwd 直下のみ、PostToolUse の `Edit|Write` matcher は Bash / 外部書き換えで非発火（FileChanged を使う）、Stop はユーザー割り込みで非発火、timeout 既定30秒対象に PostModelSwitch 追加、**(b) configuration / mcp / tools** — 上記 (1)(2)(3)(5)(6) の変数・設定キーを反映＋`CLAUDE_CODE_CONFIG_LOCK_WAIT_MS`、MCP タスクの時間制限と `outcome unknown.`（再呼び出しで二重実行リスク）、`/context` テーブル短縮、`CLAUDE_CODE_AUTO_MODE_SERVER` の版数を公式記載（v2.1.271+ / direct API v2.1.281+）に整合。desktop-ios-simulator はデスクトップ UI 挙動2点（同意拒否時はデバイス非アタッチ・非起動に変更、ペイン最小化 / クローズの新セクション）のみで specs 本文反映不要、commands / claude-tag ページはノイズのみ。**Codex 側も公式 hooks ドキュメント拡充を反映**: 新イベント `PreModelRequest` / `PostModelRequest`（12→14種）、PreToolUse `updatedInput`、PermissionRequest 出力契約（deny 優先・fail closed）、共通入力 `permission_mode`、SessionStart `fork` ソース、SessionEnd 発火条件（30分アイドル等・同期3秒上限）、async 同時実行上限8、code mode への適用表、app-server のリモート TUI / WS 認証 / `networkApprovalContext`（specs/codex/configuration.md・commands.md に反映）。Codex CLI は新安定版なし（0.167.0 のまま、プレリリースは 0.169.0-alpha.3〔2026-11-07〕まで進行）。前回2026-11-07の巡回要約は下記参照。）

前回: 2026-11-07（**新リリースなし。v2.1.318 のまま**（公式 changelog ページも前回から変更なし）。ドキュメント側の実質的改訂は3点: **(1) hooks に「Match Monitor commands」新設**（v2.1.314+。`Bash` matcher の PreToolUse / PermissionRequest は Monitor ツールのシェルコマンドでも発火するが `allow` / `updatedInput` は無効〔deny / ask は可〕。allow・書き換えには `Bash|Monitor` 等 Monitor を含む matcher へ切り替え、`if` では `Monitor(tail *)` と名指しする。WebSocket watch・PostToolUse は対象外）＋ Notification タイプ **`auth_storage_failure`** 追加（サインイン完了後に credential storage へ保存できなかったとき。v2.1.288+）＋**「PreCompact output」新設**（exit 0 でブロックしない場合の stdout はコンパクション要約への指示になる。フックあたり 10,000 文字上限・超過はカット＋マーカー。大出力のファイル退避の対象外）、**(2) model-config に「Subagents switch or fail without asking」新設**（v2.1.318 の挙動明文化。Agent ツール起動のサブエージェント内で flagged されたリクエストは確認なしに、「自動切替」ならフォールバックモデルで再実行〔セッションのモデル不変〕、「Ask each time」なら `Agent terminated early due to an API error` で失敗。フォールバックなしならどちらも失敗。v2.1.318 以前は常にフォールバック再実行）、**(3) settings-reference — fast mode の対応モデルを Opus 5.5 / Opus 5 / Opus 4.8 と明記**（他モデルからの `/fast` は Opus へ切替、非対応モデルへの切替で OFF。specs は既反映）＋ `autoInstallIdeExtension` が VS Code / JetBrains ターミナル内では `/config` の **Auto-install IDE extension** に表示される旨追記。その他は文言調整のみ（env-vars の `CLAUDE_CODE_EXTRA_BODY` は会話外リクエスト〔`/model` チェック等〕には非適用の明確化、desktop-ios-simulator のセッション別シミュレータ廃止〔プロンプトで指定なければ起動中のものを使用〕、cloud-environments のシークレット UI 文言、claude-projects に Auto-continue when usage limits reset 設定行、agent-teams 微修正）。specs/claude/hooks.md・configuration.md に反映。Codex CLI は **0.167.0 安定版**（2026-11-06）リリース（specs/codex/changelog.md 参照）。前回2026-11-06の巡回要約は下記参照。）

前回: 2026-11-06（**新リリースなし。v2.1.318 のまま**（公式 changelog ページも前回から変更なし）。ドキュメント側の実質的改訂は小粒で3点: **(1) env-vars に `CLAUDE_CODE_DISABLE_BG_STABLE_PATH` 収載**（macOS ネイティブインストーラでバックグラウンドセッションのホストプロセスを `~/.local/share/claude/ClaudeCode.app` でなくインストール済みバイナリから起動。v2.1.295+、user/managed settings か MDM の `env` ブロックに設定）、**(2) best-practices — `--settings` で渡した hooks は `--bare` 下では実行されない**旨の注記追加、**(3) settings-reference — Anthropic が server-managed settings を必須指定でき、その場合 `forceRemoteSettingsRefresh` 未設定でも取得まで起動ブロック**の明文化（specs/claude/configuration.md・best-practices.md に反映）。その他は文言調整のみ: settings の `~/.claude.json` 破損時挙動の記述整理（`-p` はファイル無変更で終了・空ファイル＋バックアップなしは既定設定で起動）、settings-reference の `defaultMode` が「開始モード」→「新規セッションの既定モード」表現に、desktop-ios-simulator でアプリのインストール・起動が one-time consent でなく permission mode 対象に（2→3アクション）、claude-projects のトラブルシュート手順更新（修正後は同作業の新スレッド開始を依頼）、skills の `effort` に別モデル fork 時の解決順リンク追加。Codex CLI は新バージョンなし（0.166.0 のまま、プレリリースは 0.168.0-alpha.3〔2026-11-05〕まで進行。公式 changelog ページの実質変更なし）。前回2026-11-05の巡回要約は下記参照。）

前回: 2026-11-05（**v2.1.318**（2026-11-04）を反映。ハーネス観点の目玉は **(1) サブエージェント実行の安定化**（「Switch models when a message is flagged」=「Ask each time」時はモデル切替でなく停止 / バックグラウンドサブエージェントのシェルコマンドを全プロバイダで3分後にバックグラウンド化〔プロンプトキャッシュ失効防止〕/ Bedrock・Vertex・Foundry・テレメトリオフの進捗サマリはコールドキャッシュ時に最大5分待機）、**(2) mod の `$.model.fork` に `effort` オプション**（軽い副作業を low 等で実行。mods/api docs は型定義へのポインタのみ＝changelog 先行）＋ mod が `prompt.submit` でアタッチする内容は system メッセージでなくユーザーターン内に留まる変更、**(3) `deniedMcpServers` の URL エントリが upstream URL 一致の Anthropic 提供サーバー・クラウド/self-hosted runner のコネクタもブロック**、**(4) 認証期限の可視化**（`claude auth status` に `loginExpiresAt`、`claude -p` JSON に `credential_expires_at`、期限10日前からテキスト出力の stderr に警告）、**(5) 共有ネットワークホームディレクトリの堅牢化**（`~/.claude.json`・settings・保存済みログインの保存時消失/空化/巻き戻りの抑止、非 JSON `~/.claude.json` をデフォルトで置換せず起動失敗＋復元案内に変更等、関連修正多数）、**(6) 重要修正: `--continue` が不正ツール呼び出しのリトライ切れ後に会話を失う（2.1.314 リグレッション）、macOS で大量 Bash 実行中のストール/メモリ増、メッセージ送信直後のキー入力が権限プロンプトに回答、idle compaction が非サマリ返信で会話置換、workflows が usage limit 後の resume で完了エージェント再実行、`NODE_EXTRA_CA_CERTS` 破損時の全接続失敗**。ドキュメント側の改訂: **(a) hooks（大幅差分を反映）** — FileChanged 入力は `event`（`change`/`add`/`unlink`）、CwdChanged は `old_cwd`/`new_cwd`、WorktreeCreate 入力は `name` のみ、PreCompact はブロック可、HTTP フックの 2xx テキストボディは非ブロッキングエラー、`suppressOutput` は効果なし、Setup フックの `CLAUDE_ENV_FILE`（v2.1.318 でクラウドセッションのバグ修正）、auto モード下の `updatedInput` 挙動、matcher の3分類ルール＋プラグイン同梱 MCP のスコープ付きツール名 `mcp__plugin_<plugin>_<server>__<tool>`、terminalSequence の allowlist、`team_name` 非推奨化・`agent_id` 追加等、**(b) agent-teams / sub-agents** — チーム config（`session-`+セッションID先頭8文字、手編集不可）とメールボックス `inboxes/*.json` の検証仕様、`-p`/SDK ではチームメイト不可（通常サブエージェント化）、計画自動承認は「スポーン後に権限モード未変更」の場合のみ（実行中に plan へ切替時はリードがレビュー）、チームメイト定義に `disallowedTools`/`effort`/`autoCompactWindow`、split-pane への `--disallowedTools`/`--tools` 伝播（v2.1.309+）等、**(c) configuration 系** — `FORCE_HYPERLINK` の挙動反転（v2.1.314 以前は `false`/`no`/`off` が有効化だった）、memory のサイズ上限と警告（4 MiB 超スキップ・オンデマンド読み込みファイルの文字数上限 v2.1.309+）、`deniedMcpServers` の詳細（managed-mcp.json / コネクタも対象、allowlist より優先）、`CLAUDE_CODE_SUBAGENT_EFFORT`（セッション effort の継承は同一モデル実行時のみ）、**(d) commands** — `/code-review ultra` が推奨呼称に（`/ultrareview` はエイリアス。Pro/Max/Ultra は 3 回無料後 usage credits）、`/clear [name]`（直前会話にラベル付与）、`/simplify [target]`、`/commit-push-pr` は2日連続で収載なし＝削除と判断、**(e) best-practices** — `/context all`、`/batch` の計画承認→PR フロー、クラウドスケジュールの GitHub イベント / API トリガー追補。v2.1.318 の auth 期限表示・`CLAUDE_CODE_DISABLE_NESTED_SESSION_ID`、v2.1.316 の 3 env 変数（`DISABLE_ULTRATHINK` 等)は依然 docs 未収載＝changelog 先行。Codex CLI は新バージョンなし（0.166.0 のまま、プレリリースは 0.168.0-alpha.1〔2026-11-04〕まで進行。公式 changelog ページの実質変更なし）。前回2026-11-04の巡回要約は下記参照。）

前回: 2026-11-04（**v2.1.317**（2026-11-03）を反映。ハーネス観点の目玉は **(1) Agent SDK フックコールバックに `onFailure: "block"`**（失敗したコールバックがアクションを素通しせずブロック＝command / HTTP フック〔v2.1.295〕と同等の fail-closed 化が SDK でも可能に）、**(2) アカウントメール送信前の確認**（web / シェルツール呼び出しがアカウントのメールアドレスをネットワークへ送る前に確認を挟むチェックを追加）、**(3) `CLAUDE_CODE_DISABLE_NESTED_SESSION_ID`**（self-hosted runner 上でセッション内から起動した `claude -p` に親セッションの ID / トランスクリプトを共有させる旧挙動へ戻す。既定は分離＝「`claude -p` が親トランスクリプトへ書き込み・誤 resume」の修正とセット）、**(4) SendMessage の改善**（実行中バックグラウンドエージェントへのメッセージは実行中コマンドを停止せずバックグラウンド化して早く届く）＋**メインと異なるモデルのサブエージェント / チームメイトはそのモデルの保存済み effort（または既定）を使う**（従来はセッションの effort を継承）、**(5) OTel に `anthropic.plan` / `seat_type` / `provider` / `custom_base_url` 属性追加**＋gateway 管理 API にコスト レポート `GET /v1/organizations/analytics/cost`（期間指定で総額・開発者別・日別・IdP グループ別）、**(6) 重要修正: Claude Desktop の一部セッションで project / local MCP サーバーが初ターン後に切断、gateway ベース URL の server-side 安全チェックが 403/422 を返すと auto モードが毎ターン失敗、巨大 CLAUDE.md 変更後の自動 compaction 直後に "Prompt is too long"、compaction がリクエスト短縮時に過去サマリを喪失、Grep / Glob のタイムアウト時に部分結果を完全結果として扱う、Ctrl+C（プロンプトの入力クリア）で全バックグラウンドエージェント停止、`DISABLE_PROMPT_CACHING_OPUS` / `_SONNET` が `[1m]` 等の別表記モデルに無効、`--from-pr` が大量セッションのプロジェクトで "No conversations found"**。ドキュメント側の改訂: **(a) mcp** — OAuth 401 時の再接続が二分化（refresh token ありはリフレッシュ＋1回リトライ / なしはトークンなしで接続し応答すればサインアウト状態でツール継続＋拒否トークン削除）、クラウドセッションの elicitation カード（Form / URL モード・Decline）収載、**(b) interactive-mode** — `/btw` がサブエージェントのトランスクリプトを開いていればそこから回答（v2.1.314+。チームメイトのトランスクリプトはメイン会話から回答）、usage limit 自動継続は 3 回連続で停止し `/rate-limit-options` へ誘導、**(c) settings / managed-settings** — `useAutoModeDuringPlan` は user / local / `--settings` のいずれかの `false` でオフ（`--setting-sources` で除外したファイルは効かない）、`blockReadsOutsideWorkingDirectories` のセッション途中削除はブロック継続（解除は全設定ファイルから削除＋各セッション再起動）、**(d) sandboxing / settings-reference** — `sandbox.network.allowMachLookup` の挙動詳細（列挙したサービスへはサンドボックス外到達可・サービスの動作は無制限。値は末尾 `*` プレフィックス / `"*"` 全許可）、**(e) memory** — rules の `paths` glob 意味論を明確化（パターンはベースディレクトリ基準でどこでもマッチ、`/*.md` のように先頭 `/` でルート直下限定）（specs/claude/configuration.md・mcp.md・skills-and-commands.md に反映）。Codex CLI は新バージョンなし（0.166.0 のまま、プレリリースは 0.167.0-alpha.4〔2026-11-03〕まで進行）。前回2026-11-03の巡回要約は下記参照。）

前回: 2026-11-03（**新リリースなし。v2.1.316 のまま**（公式 changelog ページも前回から変更なし）。一方で**ドキュメント側の改訂が大規模**: **(1) settings / settings-reference** — `permissions.blockWritesOutsideWorkingDirectories` が settings-reference に正式収載（スコープ・例外・fail-closed 挙動の詳細付き。従来は changelog 先行）、新キー `worktree.location`（Desktop SSH セッションのリモート worktree 配置先）、`crossSessionInbound` / `remoteControlAtStartup` の設定解決順の明文化、`/config key=value` ショートハンド・壊れた設定ファイルの `~/.claude/backups/` 自動バックアップ復旧・クラウドセッションが読む設定の整理（specs/claude/configuration.md に反映）、**(2) tools-reference** — 権限ルール specifier 形式の体系化（`Bash(...)` は Monitor にも適用、`Read(...)` は LSP にも適用、`Edit(...)` allow は同パス Read も付与）、Edit の「読了後にディスク変更されたファイルも一意マッチなら編集可」等（specs/claude/tools.md に反映）、**(3) commands** — `/import` に Cursor 追加（v2.1.265+）、**Claude Design スタンドアロンサイト閉鎖予告（2026-12-14）**、`/review` が `/code-review` の完全エイリアスである旨の明記、`/commit-push-pr` が公式リファレンスから消失（削除か整理か不明。次回巡回で要確認）（specs/claude/skills-and-commands.md に反映）、**(4) best-practices の再全面改訂** — 「デフォルトで十分、設定するのは Claude に見えないものだけ」枠組み・決定論的 vs 非決定論的指示の対比・検証の4段階ラダー・無人実行前の5つの質問等（specs/claude/best-practices.md に反映）。Codex CLI は新バージョンなし（0.166.0 のまま、プレリリースは 0.167.0-alpha.3 まで進行）。前回2026-11-01の巡回要約は下記参照。）

前回: 2026-11-01（**v2.1.316**（2026-10-31）を反映（2.1.315 は公開リリースなし）。ハーネス観点の目玉は **(1) 新環境変数 3 つ**（`CLAUDE_CODE_DISABLE_ULTRATHINK`＝`ultrathink` キーワードの無効化、`CLAUDE_CODE_SUBAGENT_EFFORT`＝明示指定のないサブエージェントの effort レベル既定（従来はセッションの effort を継承）、`CLAUDE_CODE_DISABLE_LOOPED_CROSS_CERT_DROP`＝ループ相互認証のシステムクロス証明書を保持。いずれも env-vars ページ未収載＝changelog 先行）、**(2) Opus 4.8 の fast mode 非推奨化**（2026-10-30 付。2026-11-30 に削除、削除後はエラーで標準 Opus 4.8 へのフォールバックなし。スピードアップ継続には Opus 5.5 へ移行）、**(3) Team / Enterprise の server-managed settings が承認プロンプトなしで適用に**（検証できない保存コピーは拒否）、**(4) gateway 機能追加**（`pooled_budget`＝グループ共有の月次予算、`managed.policy_mode: layered`＝マッチした全ポリシーをマージ適用、Bedrock upstream の `guardrail.input_tagging`＝prompt attacks フィルタ用入力タグ付与）、**(5) 重要修正: Claude Code 自己終了時に macOS / Linux でシェルコマンドが残留、`SHELLOPTS` export 時に Bash スクリプトが最初のコマンドで停止、親サブエージェントのモデルを継承したサブエージェントが wake 時にメインモデルへ移動、`--restricted` セッションが Read allow ルール経由で作業ディレクトリ外ファイルをアップロード、Vertex / Bedrock の `sonnet` / `opus` / `haiku` エイリアスが未提供時にエラー（旧モデルへ切替に修正）、PowerShell フックが型キャスト / `param` / `using` / 属性開始コマンドで exit code 2 ブロック不能、`CLAUDE_CODE_AUTO_MODE_SERVER=1` がプロキシ / gateway 背後のホストアプリ起動セッションで無視**。ドキュメント側は docs ページのレンダリング形式変更（タブ→`[tab]`・アコーディオン→`[accordion]` マーカー）のみで実質的な仕様変更なし。Codex CLI は新バージョンなし（0.166.0 のまま）。前回2026-10-31の巡回要約は下記参照。）

前回: 2026-10-31（**v2.1.314**（2026-10-30）を反映（2.1.313 は公開リリースなし）。ハーネス観点の目玉は **(1) `permissions.blockWritesOutsideWorkingDirectories`**（Write / Edit / NotebookEdit がワーキングディレクトリ外パスを全権限モードで拒否。settings-reference は未収載＝changelog 先行）、**(2) アイドルコンパクションの拡大**（VS Code / Claude Desktop の Code タブに追加＋テレメトリ無効のサブスクライバーと 1 時間キャッシュ有効の Bedrock / Vertex / Foundry / LLM gateway でも実行）、**(3) フック `if` 条件が Monitor ツールのシェルコマンドにもマッチ**（`Bash(tail *)` が Monitor 起動のコマンドに適用。あわせて Bash マッチのフックが Monitor 起動コマンドで実行されるように修正 — block / ask は可、approve / rewrite は不可）、**(4) auto モード（Cowork cloud）でフックの MCP ツール allow が「無回答」扱いに**（分類器または権限プロンプトが判定）、**(5) 重要修正: 組織の effort キャップで "Invalid effort level" が毎ターン失敗→レベルを下げてリトライ、`claude -p` 起動失敗時に exit 0 無出力→エラー表示で exit 1、`claude -p --resume` / `--continue` で入った worktree にサンドボックス保護が未適用、`--setting-sources` で除外した設定ファイルから auto mode ルール・保存済み権限 consent が漏れる、PreCompact フックの巨大出力で compaction 失敗（出力を 10,000 字で切断）、ドット表記モデル ID（`claude-opus-4.8` 等）が gateway 経由で旧モデル扱い、gateway が beta ヘッダーを名指しで拒否した際のヘッダー外しリトライ**。ドキュメント改訂が大規模: **新プランティア「Ultra」が全ドキュメントに追加**（Pro / Max / Ultra 並記。cloud sessions・Artifact・Projects・ultrareview 無料 3 回等すべて対象）、**effort 解決順が 5 段階に細分化**（env var → セッション中の選択 → `--effort` → 設定 → モデル既定）、**スキル `effort` の適用範囲明確化**（ターンの残り / `context: fork` はフォーク先）、**hooks に「auto モードでの PreToolUse ask」節新設**（分類器が拒否のみ可能なケース＋`SubagentHandback` の deny 時リトライ仕様）、**WebSearch の `mode` フィールド収載**（standard / extended。v2.1.282+）、**`/restart`（エイリアス `/update`）コマンド収載**（v2.1.288+。Pro / Max / Ultra のネイティブ macOS / Linux）、sandboxing に `denyWrite` glob の symlink 解決注記、Projects のスレッド上限 200→500/日。Codex CLI は **0.166.0 安定版**（2026-10-29。specs/codex/changelog.md 参照）。前回2026-10-29の巡回要約は下記参照。）

前回: 2026-10-29（**v2.1.312**（2026-10-27）を反映。ハーネス観点の目玉は **(1) prompt / agent フックの同時実行上限**（サブエージェント含むセッションあたり最大 24 並列＋イベントのタイムアウトを超えて待ったものは最大 12。`timeout` の 1 秒未満指定は 1 秒扱い）、**(2) サブエージェントの `autoCompactWindow` が `CLAUDE_CODE_AUTO_COMPACT_WINDOW` のウィンドウを下げられるように**（従来は環境変数設定時は無効。引き上げは不可。※公式 sub-agents ページは本巡回時点で旧挙動の記述のまま＝changelog 先行）、**(3) Bedrock / Vertex / Foundry / Mantle の未認識モデル名（カスタムデプロイ名・inference profile ARN 等）が Sonnet / Haiku のフロントでも短縮システムプロンプトに**（`CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT=0` でフル維持）、**(4) 安全性分類器フラグ時の自動モデル切替が未認識モデル名もカバー**（`CLAUDE_CODE_DISABLE_REFUSAL_FALLBACK=1` で無効化）、**(5) gateway に `oidc.user_id_claim`**（Entra ID の `oid` 等 `sub` 以外の id_token クレームでユーザー識別）、**(6) OTel の `claude_code.safety_event` 送信停止＋公式マーケットプレイスプラグインの固定 URL リモート MCP サーバーが `mcp_server.name` に実名報告**、**(7) 重要修正: 冒頭しか読んでいない巨大 CLAUDE.md / rules / @-include ファイルの Write 上書き（全読みか Edit を要求するように）、git リポジトリ深部への Bash `cd` 後に per-directory / `paths:` スキルが見つからない問題、不正な名前のコマンド 1 つで全コマンドがロードされず `claude -p` が無出力になる問題、VS Code サインイン後の managed settings / 組織ポリシー未取得**。ドキュメント改訂: env-vars に `CLAUDE_CODE_EVEN_MORE_DANGEROUSLY_SKIP_PERMISSIONS`（v2.1.311。bypassPermissions モードの critical-path 削除プロンプト省略）が収載、model-config に `ultrathink` の xhigh 昇格が収載（v2.1.311 の changelog 先行が解消）。Codex CLI は **0.165.0 安定版**（2026-10-27。specs/codex/changelog.md 参照）。前回2026-10-28の巡回要約は下記参照。）

前回: 2026-10-28（**v2.1.311**（2026-10-26）を反映。ハーネス観点の目玉は **(1) `ultrathink` が対話端末で xhigh effort 実行に**（Opus 5.5 / Sonnet 5.5 / Haiku 5.5 / Fable 5.1、Anthropic API 経由。応答中の入力でそのターンの残りも引き上げ）、**(2) モデル名・ID の `[1m]` サフィックス廃止**（効果のないモデルで。指定は引き続き受理）、**(3) `DISABLE_COMPACT` の片方向化**（オフにする方向のみ。再有効化不可）、**(4) Bedrock / Mantle / Vertex / Foundry のモデル設定が downloads.claude.ai の署名付きファイル由来に**（`CLAUDE_CODE_MODEL_CATALOG=off` で無効化）、**(5) 重要修正: `SubagentStop` フックの毎分 2 回誤発火、サブエージェントが起動後接続の MCP ツールを使えない問題、compaction 直後の MEMORY.md / CLAUDE.md 古い内容参照、`/code-review` 等サブエージェント実行スキルのセッション再起動時二重実行、サブエージェント worktree の早期削除**。`--output-format json` / `stream-json` の制御文字 `\uXXXX` エスケープ化、`CLAUDE_CODE_SYNC_SKILLS` のスキル一覧マシン内再利用（10 分）も）

前回: 2026-10-26（**v2.1.299〜v2.1.310**（2026-10-14〜10-23）を一括反映（12 バージョン。10/11 以降巡回が止まっていたため）。ハーネス観点の目玉は **(1) アイドルコンパクション**（200K+ トークンの会話を約54分放置すると 1 時間プロンプトキャッシュ失効前に自動 compact。`CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS` / `"idleCompaction": false` / `/config` 行で制御。v2.1.299〜302）、**(2) `/auto-mode-setup`**（プロジェクトと直近セッションを読んで auto mode に環境を学習させるガイド付きセットアップ。v2.1.304）、**(3) fork サブエージェントが `claude -p` / SDK / Desktop / VS Code でも既定有効化＋Desktop / VS Code のメイン会話サブエージェントは常にバックグラウンド実行に**（v2.1.302）、**(4) `claude -p` / SDK がサードパーティプロバイダ・テレメトリ無効・新規インストールで既定 `default` permission mode 開始に変更**（従来 auto。`--permission-mode auto` で維持。v2.1.302）、**(5) MCP allow ルールの厳格化**（`mcp__a` が `a__b` 等に波及しない。サーバー名に `__` を含む場合は `mcp__<正規化名>__*` と書く。agent `tools:` リストも同様。v2.1.299）、**(6) `UserPromptSubmit` フックがスキル / カスタムコマンド展開前に実行**（ブロックで埋め込みシェルも停止。v2.1.299）、**(7) compaction 後にスキル一覧を再送＋`/reload-skills` は差分のみ送信**（v2.1.304）、**(8) スキルフックの上限**（ソースごとに 1,024 フック / 16,384 matcher 文字。v2.1.304）、**(9) `sandbox.allowNestedUserNamespaces`**（Linux で Chromium / rootless podman 用にユーザー名前空間作成を許可＝ファイル保護を迂回し得る。v2.1.305）、**(10) Code Review のレビューレベル**（Quick / Standard / Deep を組織・リポジトリ単位で設定＋組織全リポジトリ一括対象化＋`@claude review stop`。v2.1.304/307）、**(11) `claude ultrareview` が workspace trust 必須に**（スクリプトは `--trust-workspace`。v2.1.309）、**(12) `sed -i` が編集プレビューでなく標準 Bash プロンプトで実行され `/rewind` 対象外に**（v2.1.309）、**(13) 重要修正: plan mode が PreToolUse / mod `tool.check` の allow した書き込みを実行してしまう問題、サンドボックス Bash がシェル起動ファイルをサンドボックス外で実行する問題、`--mcp-config` ファイルへのサンドボックス内変更、`--worktree` 終了時の未 push コミット喪失、Bash 権限チェックの `cd` ラップ / リダイレクト失敗変数 / サブシェル付き `Edit(path)` deny 迂回**。環境変数の追加: `CLAUDE_CODE_DISABLE_FILE_MENTIONS` / `CLAUDE_CODE_AUTO_MODE_MODEL` / `CLAUDE_CODE_RETRY_WATCHDOG_MAX_USAGE_LIMIT_WAIT_MS` / `..._USAGE_LIMIT_RECHECK_MS` / `CLAUDE_CODE_GZIP_REQUEST_BODIES`。ドキュメント改訂: 前回「changelog 先行」とした項目が収載済みに — sub-agents の `autoCompactWindow`、tools-reference の Read `allow_large`、mcp の 4,096 文字上限、env-vars の新変数群（`CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL` のみ未収載）、settings-reference に `idleCompaction` / `allowNestedUserNamespaces` / `allowedMcpServers`。Codex CLI は **0.163.0**（2026-10-15）/ **0.164.0**（2026-10-23）の 2 安定版（specs/codex/changelog.md 参照）。前回2026-10-11の巡回要約は下記参照。）

前回: 2026-10-11（**v2.1.296**（2026-10-09）を反映。ハーネス観点では **(1) サブエージェント frontmatter / `--agents` 定義に `autoCompactWindow`（サブエージェントをメイン会話より早く auto-compact させる）**、**(2) `CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL`（全ワークフローエージェントを 1 モデルで実行。他のサブエージェントは各自のモデル維持）**、**(3) `CLAUDE_CODE_OVERLOADED_RETRY_MAX_DELAY_MS`（529 リトライのバックオフ最大遅延を延長）**、**(4) Read ツールに `allow_large` オプション（コンテキスト残量があれば既定上限超えのテキストファイルを 1 回で全読み）**、**(5) 最初からプロンプトに載る MCP ツール説明・サーバー指示の既定上限が 2,048→4,096 文字に拡大**、**(6) Claude apps gateway の `managed.policies[]` に `code` キー（`cli` と同じ設定を Claude Desktop の Code タブにも適用。`desktop` と並べると Desktop の gateway モードが有効化）**、**(7) 重要修正: managed settings の `PreToolUse` フックの `"continue": false` deny / managed `prompt` フックのブロックが呼び出し拒否のみでターンを終了させない問題、managed の PostToolUse `updatedMCPToolOutput` 未適用、ヘッドレスセッションがフォルダで無効化済みの `.mcp.json` / プラグイン MCP サーバーを起動する問題、`forceLoginMethod: "gateway"`＋`forceLoginGatewayUrl` なしで保存済み gateway サインインが無視される 2.1.295 リグレッション、プラグインヒントタグ様のテキストを含むフック出力の改変、`BASH_ARGV0` 代入による Bash 権限チェックの自動承認すり抜け、非 UTF-8 ファイル（Shift-JIS / GBK 等）への Edit が非 ASCII 文字を全破壊する問題（拒否に変更）、Windows の 1 KB 超 PowerShell コマンドが常に権限プロンプトになる問題（32 KB まで allow ルール適用）**。Changed: Sonnet 5.5 のキャッシュ読みが $0.10/Mtok に値下げ（`/cost` / status line / `--max-budget-usd` / SDK へ反映）、`←` でバックグラウンド化した際の進行中ターン / `!` コマンドは完走でなく停止に。ドキュメント改訂: hooks ページに `onFailure` が「Block the action when a hook fails」節として正式収載（2.1.295 の changelog 先行が解消）、tools-reference に Read `allow_large` の「Large files」節が収載。env-vars の新 2 変数・sub-agents の `autoCompactWindow`・mcp の 4,096 上限・gateway の `code` キーは本巡回時点で未収載＝changelog 先行。Codex CLI は **0.162.1 安定版**（2026-10-09。TUI クラッシュ / バックグラウンドサーバー互換チェックの 2 修正のみの小規模パッチ）。前回2026-10-10の巡回要約は下記参照。）

前回: 2026-10-10（**v2.1.295**（2026-10-08）を反映。ハーネス観点では **(1) command / HTTP フックに `onFailure: "block"` 追加（フックが起動不可・タイムアウト・想定外 exit code の場合にアクションを通さずブロック＝ポリシーフックの fail-closed 化が可能に。従来は非ブロッキング扱いで素通り）**、**(2) サブエージェントの `skills` フィールドからのプリロードが最大32スキル・各1回に制限（Skill ツールがあれば残りは呼び出し可能）**、**(3) tool search 経由でモデルがロードする MCP ツール説明の切り詰めが 2,048→16,384 文字に拡大**、**(4) `CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS`（永続リトライ時の 429/529 待機の上限）**、**(5) `forceLoginMethod: "gateway"` / `forceLoginGatewayUrl` が managed settings なしのユーザー settings でも設定可能に**、**(6) OSC 7501（Program Status Protocol）対応（対応端末に作業中/入力待ち/完了を表示）**、**(7) 重要修正: `[1m]` モデルで context-1m beta を拒否するゲートウェイ/Bedrock/Vertex/Foundry 宛リクエストが全失敗する問題（beta なしで再送）、`claude -p` のテキスト出力がバックグラウンド作業による別ターン開始時に前のレスポンスを落とす問題、スキルの `allowed-tools` / `effort` が `-p` で落ちて Bash が拒否される問題、リモート MCP の長時間断後の未再接続/タイトループ再接続（バックオフ化・最大30秒）、Edit が mtime 不変のまま内容が変わったファイルを既読扱いする問題、複数行 JSON を出力する async フックの出力無視、Grep の `-l`/`-c`/`-r` フラグ付き呼び出し失敗**。Ctrl+C（アタッチ済みバックグラウンドセッションのアイドルプロンプト）は保留 `/loop` wakeup を残し2度押しでデタッチ・Esc で停止に変更。ドキュメント改訂: env-vars に `CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS` 収載（hooks ページの `onFailure` は本巡回時点で未収載＝changelog 先行）。Codex CLI は **0.162.0 安定版**（2026-10-08。managed worktree ツール、Command Center タスクピン留め、`/copy` トランスクリプトコピー、カスタムプロバイダの capability オーバーライド等。下記 specs/codex/changelog.md 参照）。前回2026-10-09の巡回要約は下記参照。）


---

## v2.1.358 (2026-12-24)

### 変更（ハーネス設計に効くもの）

- **Windows: auto モードが Git Bash の「対象を書き出さない `rm`」を検査するようになった**: `cd out && rm -rf *` のように**削除対象がコマンド行に literal として現れない `rm`** について、従来は**確認を求めるか拒否していた**のを、**auto モードの分類器が内容を検査する**よう改善された。`cd` でディレクトリを移ってからワイルドカードで消す形は Windows + Git Bash のスクリプトで頻出するため、**Windows の auto モードで `rm` 絡みの確認プロンプトが減る**。裏を返すと、**従来は拒否されて止まっていた削除が通りうる**ということでもあるので、Windows ハーネスで `rm` を `permissions.deny` で止めている場合はその前提が変わらないことを確認すること（deny ルールは分類器より前に効くため、明示的な deny は従来どおり優先される）

---

## v2.1.356 (2026-12-22) / v2.1.357 (2026-12-23)

changelog 上はいずれも "Bug fixes and reliability improvements" のみ。**ただしドキュメント本文は 45 ページが変化した大型改訂回**で、ハーネス観点の重要事項はすべて本文側にある（2026-12-24 巡回で収載。詳細は上記「最終更新」および各 specs ファイルを参照）。

---

## v2.1.355 (2026-12-22)

バグ修正・信頼性改善のみ（公式記載もその1行）。specs 更新なし。

---

## v2.1.354 (2026-12-21)

**Opus 5.6 / Sonnet 5.6 を追加した大型リリース。改善6件・バグ修正99件。**

### 追加

- **（最重要）Claude Opus 5.6（`claude-opus-5-6`）/ Claude Sonnet 5.6（`claude-sonnet-5-6`）** — いずれも 1M コンテキスト。**Opus 5.6 は $4/$20 per Mtok、Sonnet 5.6 は $2/$10 per Mtok**。**ほとんどのプラン・プロバイダで既定モデルに**（詳細とハーネスへの影響は `specs/claude/configuration.md` の「プラン別の既定モデル」直前のブロックを参照）
- **`sandbox.filesystem.ask`** — サンドボックス化コマンドがそのパスを使う前に承認を求めるパスのリスト。`path` / `access` / `reason` / `yesLasts` を持つオブジェクトも書ける。**`claude -p` や Admin Console / 親設定由来のエントリではプロンプトが出ずブロックされる**（`specs/claude/configuration.md` に収載）
- **effort のキーボードショートカット `Shift+Up` / `Shift+Down`（および `Ctrl+X` → `=` / `-`）** — 1段ずつ上下。**当該セッション限り**で、確認を承諾するとプロンプトキャッシュミスが起きる。`chat:increaseEffort` / `chat:decreaseEffort` としてリバインド可能。**クラウドプロバイダでは v2.1.354+ かつ 5.5 以降のモデルが必要、Claude apps gateway では利用不可**
- **コネクタとのファイル送受信** — コネクタが対応していればローカルファイルを送れる（ターミナル / VS Code / Desktop。**`-p` は不可**）。各コネクタへの初回送信前に Claude が確認する。コネクタが提供するファイルは **`~/.claude/projects` 配下の `connector-downloads`** に保存される。**Team / Enterprise では Owner が File transfers を有効化する必要がある**
- **オートメモリ `MEMORY.md` がロード上限（200 行 / 25KB）を超えたときの起動時警告と `/status` 行** — **上限超過でロードされなくなる**ため、インデックスが肥大したメモリ運用はここで気づける
- `/big-bets [area or idea]`（段階的ロールアウト）、横スクロール（`CLAUDE_CODE_HORIZONTAL_SCROLL=0` で折り返しに戻す）、iTerm2 3.7.9+ の画像サムネイル、VS Code の `claudeCode.systemNotifications` と `DISABLE_PROMPT_CACHING` 警告、Code Review のリポジトリ単位の月次 spend limit

### 変更（ハーネス設計に効くもの）

- **（破壊的）`CLAUDE_CODE_EXTRA_BODY` で thinking を `disabled` / `between_tools` にしていると Sonnet 5.6 がエラーになる** — 設定を外すか Sonnet 5.5 にピン止めする
- **（撤回）`SubagentStop` フックが構造化出力をブロックできる / `last_assistant_message` で読める挙動（v2.1.353 で追加）が revert された** — **`SubagentHandback` 経由のレポートを読む方法は `PreToolUse` / `PostToolUse` の `tool_input.message` に戻った**。構造化出力をブロックしたいなら `StructuredOutput` への `PreToolUse` フックを使う。**2026-12-20 巡回で「回避策は不要になった」と収載した記述は2日で無効化された**（`specs/claude/hooks.md` を再訂正済み）
- **`mcp_tool` フックがブロックではなくリトライするようになった** — サーバー再起動中や接続断が続く場合、**フックが2回走りうる**。リトライも失敗したときにブロックさせたいなら `"onFailure": "block"` を明示する。**冪等でない `mcp_tool` フック（チケット起票・通知送信等）は二重実行する**
- **managed の `PostToolUse` フックが失敗したツール呼び出しを成功に変えられなくなった** — 出力を書き換えてもエラーのまま
- **`enforceAvailableModels` の失敗モードが反転** — 従来は「どのエントリも解決できなければ強制をスキップ」だったが、**公式 WARNING で「既定の prefix マッチのもとでは Default を使うメンバーがリスト外のモデルを実行しうる」と明記**された。あわせて、**リストが新バージョンを許さず旧バージョンを許す場合は「先頭エントリ」ではなく従来の既定モデルを維持する**よう変更
- **npm 由来プラグインは npm 7 以降が必須に** — `npm` のラッパは `NODE_OPTIONS` を引き継ぎ同じフォルダに留まる必要がある
- **`@` メンションがプロジェクト外へ出る一部の symlink を除外するようになった** — 添付するにはリンク先ファイルへの `Read` allow ルールを足す
- `forceLoginOrgUUID` ＋ `forceRemoteSettingsRefresh` で別組織ログインのセッションが起動しなくなる（`claude auth logout` → `login`）、`/rewind` が resume / `/branch` 前のプロンプトを選んでも現在の権限モードを維持、Bedrock のリトライ待機が最大15分（`CLAUDE_CODE_RETRY_WATCHDOG` / `CLAUDE_STREAM_IDLE_TIMEOUT_MS=300000` で調整）、`OTEL_LOG_ASSISTANT_RESPONSES=0` が `response.model_output` も落とす、予約名（`workspace` 等）のコネクタがクラウド / Remote Control でスキップされる、Windows でネットワーク共有のプロジェクトエージェント / コマンド / `.mcp.json` がフォルダ信頼後にロードされる

### 修正（ハーネス設計に効くもの）

- **`claude -p` 周りのバックグラウンド作業の取りこぼしが多数修正** — バックグラウンドサブエージェントの報告前の終了、**スケジュール済み wakeup が実行を継続させているのに 10 分で打ち切る問題**、バックグラウンド作業終了後も開いたままになる問題、SIGTERM / Ctrl+C で応答を出さない問題、利用上限の更新が結果の後に来ると `No messages returned from query` で exit 1 する問題
- **worktree 関連の破壊的バグ修正3件** — バックグラウンドセッション削除時に**別の停止済みセッションの未コミット変更ごと worktree を消す**問題、**自分の worktree を持つバックグラウンドサブエージェントが（まだ何も変更していない状態で利用上限 / ターン上限から再開されると）メインのチェックアウトを編集する**問題、同時終了時に worktree / ブランチが残る問題。Remote Control でも**起動失敗時に復帰セッションの worktree と未 push コミットを消す**問題が修正（`WorktreeCreate` フック由来のフォルダは残る）
- **sshfs 上の保存でファイルが空になる / 壊れる問題** — 保存が失敗して旧ファイルを残すように変更
- **`~/.claude/projects` の壊れたリンクやファイルで会話が保存できないときの警告が遅い / 出ない問題** — 最初の保存失敗時にフォルダ名付きで出るように
- **auto モードの修正多数** — Read / Grep / Glob に限定したサブエージェントに最近のメッセージが渡っていた問題（v2.1.347 の回帰）、作業ディレクトリ外へのシンボリックリンク越しの読み取りだけで確認を求める問題、**追跡ブランチが多いリポジトリでツール呼び出しごとにメモリが増える問題**、Windows で worktree が数百あると `EMFILE` になる問題
- **`CLAUDE.md` の import がプロジェクト外へのリンク越しだと黙って除外されていた問題**
- `/usage` Stats のトークン合計が2〜3倍に膨らんでいた問題（**過去の数値も補正されるため合計が下がる**）、Workflow エージェントと 100MB 超トランスクリプトのセッション開始分が抜けていた問題
- `NODE_OPTIONS=--use-system-ca` で Mac が接続できない問題（**全 OS で組み込み証明書を保持するように変更。`CLAUDE_CODE_CERT_STORE=system` で従来挙動**）
- Windows で約 30,000 文字超の Bash / 約 32,000 文字超の PowerShell コマンドが拒否・起動失敗する問題

---

## v2.1.353 (2026-12-18)

改善8件・バグ修正90件の大型リリース。

### 非推奨化・廃止

- **（最重要）advisor ツールが非推奨化し2027年1月に停止**: ドキュメント上の位置づけが `experimental` → `deprecated` に変わった。**停止日** — Claude サブスクリプション / Anthropic Console アカウントは **2027-01-05 UTC**（AWS Marketplace 経由請求の Enterprise 組織は 2027-01-20 UTC）、Claude Platform on AWS / Claude Models on Google Cloud (Anthropic managed) は **2027-01-20 UTC**（v2.1.353+。それ以前のバージョンでは自分でオフにする）。**公式見解は「Claude Code は advisor なしで動くよう最適化済みなので `/model` で単一の強いモデルを選ぶことを推奨」**。停止後も使うには **`CLAUDE_CODE_ENABLE_DEPRECATED_ADVISOR=1`**（v2.1.353+。シェル / user / managed settings のみ。project / local の `env` では無視）。`/advisor` / `--advisor` / `advisorModel` の全経路に非推奨表記が入った
- **`skipAutoPermissionPrompt` が何もしなくなった**: v2.1.353 で Auto Mode 初回切替時の長い告知そのものが削除されたため。キー自体は受理され続けるので設定に残しても害はない
- Claude Opus 4.1 のリタイア警告を追加（Bedrock で 2027-01-08、Vertex では 2026-09-14 にリタイア済み）
- **\[Claude Code on the web] DSA / オリジナル Diffie-Hellman のみを解する MCP サーバーへの接続が非推奨**: 2027-01-04 以降にクラウドセッションからの接続が終了する

### 追加

- **`earlier_results`**（`claude -p --output-format json`）: バックグラウンド作業が別ターンを起こした場合の、**それ以前のターンの回答**を格納する。`-p` を機械的にパースするハーネスは、1回の実行が複数ターンに分かれうる前提で読む必要がある
- **`ctrl+x d`**: ブロックされたサイト / コマンドを拒否して次のプロンプトへ進む
- **Mods: `$.mcp.call` に `{ asApp: true }` オプション**: `_meta.ui.visibility: ["app"]` が付いたアプリ専用 MCP ツール（モデルからは隠されたまま）を mod から呼べる
- **セルフホストランナー**: `claude self-hosted-agent-proxy`（public beta、Linux）が Claude Tag 構成に対応、`--hide-token-from-sandbox`（Windows 以外）でサンドボックス内コマンドにセッショントークンの代替値を渡す。CLI リファレンスに `claude self-hosted-agent-proxy`（`run` / `download` / `status` / `doctor`。v2.1.352+、Linux、public beta）が収載された
- **\[VSCode] `/plugin install <plugin>@<marketplace>`**、`/plugin install <plugin> --marketplace <source>` でそのプラグインのインストール手順を直接開く
- **\[Claude Code on the web] `with-network-secrets`**: クラウド環境のセットアップスクリプトでコマンドの前に置くと、環境のネットワークシークレット（社内レジストリ等）を使える
- **\[Code Review] コスト CSV に「Pull request」選択肢**: 指定期間にレビューした PR ごとに1行（レビュー回数とコスト付き）
- 不可視文字の `U+` コード表示 / ダイアログ背後の暗転 / フルスクリーンの画像サムネイル・リンクツールチップ・ボタン上のハンドカーソルが**既定オン**になった（それぞれ `CLAUDE_CODE_SHOW_HIDDEN_CHARACTERS=0` / `CLAUDE_CODE_DIM_BEHIND_DIALOGS=0` / `CLAUDE_CODE_IMAGE_THUMBNAILS=0` でオフ。サードパーティプロバイダでは無効）
- `claude doctor` に Claude in Chrome セクション（組織ポリシーで無効化されている場合にポリシーキー名を表示）と、macOS / Linux での**Windows 形式のサンドボックスパス**・**managed `sandbox.enabled: false` が自分の設定を打ち消していること**への警告
- macOS の Reduce Motion 設定オン時にほとんどのアニメーションが静止（戻すには `/config` の "Reduce motion" をオフ）

### 変更

- **（ハーネス影響大）`disableAllHooks` / `disableSkillShellExecution` / `"skipWebFetchPreflight": false` が user settings > project `.claude/settings.json` に逆転**: ただし `settings.local.json` には勝たない。**クローンしたリポジトリがユーザーの安全設定を緩められない**ようにする変更。**配布するプロジェクトハーネスが `disableSkillShellExecution: false` を前提にしている場合、ユーザー側が `true` ならプロジェクトでは戻せない**
- **（ハーネス影響大）`mcp_tool` フックが、サーバーの接続またはセッションが失われた場合に守っているアクションをブロックするケースが生じるようになった**: アクションを通したいなら **`"onFailure": "continue"` を明示**する。通知・ロギング目的の `mcp_tool` フックは、MCP サーバーが落ちるとツール呼び出しごと止まりうる
- **（ハーネス影響大。v2.1.352 以前から反転）`SubagentStop` フックが `SubagentHandback` でレポートするサブエージェントもブロックできるようになり、`last_assistant_message` がそのレポート本文を持つようになった**（`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` 回まで）。**`PreToolUse` / `PostToolUse` の `tool_input.message` から読む回避策は不要になった**
- **auto モードが Claude に設定ファイルのブロックルールを見せるようになった**（`permissions.deny` / `autoMode.soft_deny` / `autoMode.hard_deny`。全プロバイダ）。Claude がルールに当たる頻度が下がる
- **フォルダ信頼ダイアログが簡素化**: 信頼対象のフォルダ / リポジトリ名と警告1つとドキュメントリンクのみを表示し、**ルール・フック・設定ファイルの一覧表示をやめた**。あわせて `permissions` 本文に「**一度信頼するとそのフォルダのファイルはフックや `apiKeyHelper` 経由でコマンドを実行できる。自分が書いていないリポジトリはサブディレクトリを含む全ての `.claude/` と `.mcp.json` を読んでから信頼せよ**」という警告が追加された
- **MCP サーバー由来のスキルが GA**（`generally available`）。公式 mcp ページから「claude.ai コネクタ由来のスキルはローカル Desktop セッションで段階的にロールアウト中」の但し書きも削除された
- **\[Code Review] コンパイラや型チェッカが捕まえるエラーを探すのをやめた**: 指摘を「実行時に表面化するバグ」に集中させる。**型エラー・構文エラーの検出を `/code-review` に期待する設計は成立しない**
- **`x-api-key` の送出条件が変更**: `ANTHROPIC_AUTH_TOKEN` ＋ カスタム `ANTHROPIC_BASE_URL` のリクエストでは、**`ANTHROPIC_API_KEY` / `apiKeyHelper` / カスタムヘッダのいずれかだけ**が `x-api-key` を設定する。プロキシが 401 を返すなら上記のどれかを設定する
- **MCP サインインのフローが変更**: Claude が出したリンクからのサインイン後、ブラウザでの完了後に **Claude Code が確認を求める（既定の選択は No）**。確認できないセッションは `/mcp` に回される
- **サンドボックスのネットワーク関連 UX が変更**: ブロックされたサイトのプロンプトはブロックされた呼び出しの下に2行で表示（許可したサイトは緑行で確認）。サンドボックスのサイトの「always allow」は `/permissions` でルールを消した時点で再起動なしに終了（フォアグラウンドセッション）。`/background` は、動作中のサンドボックス化コマンドがネットワークアクセスを失う場合に先に確認するようになった
- **`claude plugin disable --all` が既定オンのビルトインプラグインを対象外に**: 以前の実行でオフにしてしまった場合は `claude plugin enable cc-plugin-<name>@builtin` で戻す
- **プラグインのアンインストール時のデータ保持の文言が整理**: 「最後のスコープ」→「**最後に残ったインストール**」。別スコープ / 別プロジェクトにまだ入っていればオプション・シークレット・`~/.claude/plugins/data/<id>/` は保持される。`/plugin` に **「Yes, uninstall and keep its data」** 選択肢が加わった。**`--json` の `keptData: false` は「削除した場合」と「他のインストールが残っているから残った場合」の両方で返る**点に注意
- **ネイティブインストールのバージョン固定（2027-01-06 以降）**: リリースチャンネルが v2.1.353 より前のリリースに巻き戻った場合、ネイティブインストールはそのバージョンに留まる（`claude install <version>` での明示インストールは可能）
- **セルフホストランナー（破壊的）**: workspace trust なしの git 読み取りが **split index で失敗**するようになり（`git update-index --no-split-index` で解消）、**サブモジュールの検索を拒否**するようになった
- **web fetch の表示が単一ツール呼び出しに**: プロンプト下のサブエージェント行も「Message from @web-fetch」行も出なくなった
- **デスクトップ通知**（大半の claude.ai アカウント）がセッション名と Claude の返答の冒頭を表示するように（`/config` の "Show previews in local notifications" でオフ）
- **定期タスクの期限の文言が明確化**: 作成から 30 日で期限切れ。**セッションがまだ動いていれば**最後に1回発火してから自分を削除する（v2.1.330 より前は7日）

### 2027-02-16 に予告されている auto モードの大変更（v2.1.353 で告知。ハーネス設計上の最重要事項）

- **`CLAUDE_CODE_AUTO_MODE_SERVER=0` が無視される**: 2027-02-16 18:00 UTC 以降、v2.1.345+ はどのプロバイダでも自前の分類器リクエストを送らなくなり、**クラウドセッション以外では `0` 自体が無視されてサーバー審査を要求する**。Anthropic API 直結では `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` でもサーバーチェックが残る
- **auto モードを維持する手順**: (1) 全ての Claude Code を v2.1.345+ に更新、(2) ゲートウェイ側で承認プロンプト / 拒否が出ない設定、(3) `llm-gateway-protocol` の Debug auto mode checks で疎通確認
- **プランモードで権限プロンプトに切り替わる条件**（v2.1.348+）: ①クラウドプロバイダ / Claude apps gateway のセッション、②リポジトリの設定ファイル外の環境変数で feature flag 取得を切っているセッション、③VS Code のテレメトリ設定オフのセッション。**`dontAsk` モードからプランモードに入った場合は承認が必要なコマンドが拒否される**
- **（ハーネス影響大）シークレットを足すフックはアクションを走らせられなくなりうる**: フラグ・ヘッダ・URL にシークレットを埋める形は不可。**コマンド先頭の変数代入形式（`GH_TOKEN=<token> gh pr list`）に書き換える**か、auto モード以外を使う
- **ワークフローのサブエージェントは schema を 4,096 文字以内に**（説明文を除く）。超えると呼び出しが `null` に解決される

### 主要なバグ修正（ハーネス観点）

- **managed `sandbox` に不正値（`false` 等）を置くとサンドボックスがオンになり macOS で全サイトがブロックされる問題を修正**（v2.1.352 の回帰）
- **`FileChanged` フックが、Bash コマンドがプロジェクト外のフォルダで終了した後に `matcher` 指定ファイルに対して発火しなくなる問題を修正**（`cd` を多用するハーネスでは v2.1.352 以前は黙って沈黙しうる）
- **サブエージェントに `memory` と `isolation: worktree` を併用すると親セッションのディレクトリに空のメモリフォルダが残る問題を修正**
- **`find` の `-prune` ＋ `-delete` 併用がプルーン対象フォルダ内のファイルを削除する問題**: 該当コマンドは**拒否されるようになった**（macOS / Linux）
- **`--tools ""` で全ツールをオフにすると Claude が架空のツール呼び出しとテスト結果を書く問題を修正**
- **キューに入れたツール呼び出しのうち1つを拒否すると全部拒否したと Claude に伝わる問題を修正**（アプリ / VS Code では実行中の呼び出しについても）
- **短い `sleep` や Playwright の `browser_wait_for` の後に置いたツール呼び出しが待機終了前に走る問題を修正**（v2.1.349 で導入された `sleep` 挙動の続き。古いページ / ファイルを Claude が見る可能性があった）
- **`claude plugin validate --strict`** が、拡張子のせいでロードされない `commands` / `outputStyles` / `workflows` ファイルを通してしまう問題を修正
- **`claude purge` が似た名前のプロジェクトと共有しているメモリ等を削除する問題を修正**（残して一覧表示するようになった）、一部サブフォルダのセッションを飛ばす問題も修正
- `/rewind` 系の重大な修正3件（前の会話だけが編集したファイルの上書き / 削除、コンパクション済みセッション再開後の誤テキスト復元、取り消したプロンプトで変更されたファイルのスキップ）
- **@ メンションで他の行を参照した後に Claude が小さいファイルの保存済み編集を上書きする問題**と、**Claude の読み取り中に保存した Jupyter ノートブックを上書きする問題**を修正
- **`SessionStart` フックと MCP サーバーが、ログイン期限切れ後の VS Code で最短1分おきに起動され続ける問題を修正**
- `/plugin` 系で Enter 長押しが誤ってプラグインをインストール / 別のものをオン・オフする問題、Git LFS 設定下で `git-lfs` 不在だとマーケットプレース / プラグインのインストールが失敗する問題
- MCP の接続・再接続まわりの修正多数（通知ストリームだけが切れた場合の "transport dropped mid-call"、"Invalid session ID" 後の再接続不能、HTTP サーバーが資格情報を拒否した後のツール二重実行、stdio サーバーの stderr がデバッグログに出ない、ツール一覧変更の取りこぼし）
- **アイドルコンパクションが、ツールや指示ファイルの多いセッションでほとんど解放しないまま毎回のポーズで繰り返される問題を修正**
- `ultrathink` がプロンプト先頭のファイルパスで無視される問題、`CLAUDE_CONFIG_DIR` を自分の設定に書くと macOS で保存済みログインが拾われない問題
- Bash のログインファイルが `exec` で別シェルを起動する環境でコマンドが走らない問題、`module load` / `spack load` の "command not found"

---

## v2.1.352 (2026-12-17)

改善6件・バグ修正73件の大型リリース。

### 追加

- **`/code-review --stack`**: ブランチとその積み上げ元（stacked branches）を1回のレビューでまとめて見て、**findings をブランチ単位でグルーピング**する。`--comment` と併用すると各 finding はそれぞれのブランチの PR に投稿される
- **（ハーネス影響大。2026-12-20 巡回で訂正）MCP ツールの個別パラメータを対象にする deny ルールは `--disallowedTools` フラグ専用で、設定ファイルには書けない**: `mcp__github__create_pull_request(repo:acme*)` のようなパラメータ指定は **CLI フラグ `--disallowedTools` でのみ有効**。**設定ファイルをロードする際、Claude Code は括弧を含む `mcp__` ルールを読み飛ばす**（対話セッション開始時の invalid-settings ダイアログと `claude doctor` の出力に読み飛ばしたルールが列挙される）。前回巡回は changelog の文面だけを根拠に「設定ファイルに書ける」と記録したが、**`permissions` ページ本文（2026-12-20 取得）の `Match by input parameter` 節がこれを否定している**。`.claude/settings.json` に書いたハーネスは**ルールが黙って無効化され、保護が一切かからない**
- **`pluginRedirects`（managed 設定）**: 組織がユーザーを、あるプラグインから自組織が管理するマーケットプレイスの検証済みコピーへ移行させられる。**有効状態と（シークレット以外の）オプションは引き継がれる**（※changelog 先行）
- `/diff` にセッション内リポジトリ（`/add-dir` で足したもの等）のタブが付き、複数リポジトリを含むフォルダで開始したセッションでも `/diff` が使えるようになった
- **`sandbox.network.allowLocalPorts`（macOS）**: サンドボックス化コマンドが **localhost の特定ポートにのみ**接続できるようにする。従来の `sandbox.network.allowLocalBinding` は localhost 任意ポートを開けるため、ポート単位に絞りたい場合はこちらを使う（※changelog 先行）
- **`OTEL_LOG_TOOL_NAMES`**: OpenTelemetry の tool / `skill_activated` / `plugin_loaded` イベントに **MCP・スキル・プラグイン名を記録**する（**ツール入力は含めない**）。どのスキルが実際に使われているかの計測に使える
- `/claude-api` スキルに Rust 対応（Rust プロジェクトでは cURL ではなく Anthropic Rust SDK を提示する）
- **`CLAUDE_CONFIG_DIR` が `~` で始まるときの起動時警告**: `~` は展開されないため**プロジェクトごとに別の config フォルダができてしまう**。絶対パスで書くこと
- `/doctor` / `claude doctor` に、macOS のファイル監視サービスのメモリ過消費と、起動ファイルなしでもシェル起動が遅い場合の警告
- セルフホストランナー: 壊れた `managed-mcp.json`、不正な managed 設定、**`settings.json` 内の `mcpServers`（そこでは無視される）**、失敗またはサインインが必要なホストの MCP サーバーについてログ警告
- \[Claude Tag] Slack で `!effort xhigh` のようにメンションしてスレッド単位の effort を指定できる

### 変更

- **`/code-review` が `claude -p` / VS Code でも、Opus 5.5 / Fable の max 未満の effort では「見落としたバグを探す」挙動になり、軽微な finding を隠す**。`--include-nits` / `--include-pre-existing` で表示（対話端末では v2.1.339 から同挙動。**ヘッドレスのレビュー結果件数が変わるので CI での閾値判定に注意**）
- **auto モードは、安全性チェックが危険と判断した再帰削除を `ask` ルールが覆っていてもブロックする**ようになった（ブロック後にユーザーが許可すると、その時点で `ask` ルールのプロンプトが出る）
- **（ハーネス影響大）サブエージェントからメッセージが届くと、1分以上動いているコマンドがバックグラウンドへ移される**（Bedrock / Vertex / Foundry、またはテレメトリオフ時。`claude -p` とセルフホストランナーは対象外）
- **この移動が起きたコマンドについて `PostToolUse` フックは「出力なしの成功」を受け取る**。`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` で回避できるが**バックグラウンドタスク全体が無効になる**（v2.1.349 の `sleep` の件と同根。**コマンド出力をフックで検査する設計は引き続き成立しない**）
- **fullscreen のスクロール加速が Terminal.app / Ghostty / Rex で既定オフに**。戻すには `wheelScrollAccelerationEnabled: true`
- Pro / Max / Ultra でカスタム証明書・TLS 設定を使うセッションは、一部のモデルリクエストが `/v1/messages/` 配下のパスを使うようになった。**プロキシのルールは `/v1/messages` プレフィックスにマッチさせる**こと。**2027-01-05 以降は全有料サブスクリプションが対象**になる予定
- MCP サーバーのイベント購読が Remote Control / VS Code / Claude Desktop セッションで **30 分で切れなくなった**
- `claude remote-control` / `claude ultrareview` のフォルダ信頼の問いがメニュー化され **No から始まる**ようになった
- `claude plugin list --json` が `.mcpb` / `.dxt` サーバーについても `${user_config.*}` プレースホルダを表示するようになった
- Artifact ツールが公開できるページ / ファイルの上限が **23 MiB → 32 MiB**
- Claude Desktop の Claude タブ（サードパーティプロバイダ）の auto-compact が Sonnet 5.5 / Haiku 5.5 で **1M → 500K** に。管理者は `autoCompactWindow` で変更可
- **削除**: 実験的な MCP サインイン `CLAUDE_CODE_ENABLE_XAA`（`claude mcp xaa` / `--xaa` / `oauth.xaa` / `xaaIdp`）。これらのサーバーは `/mcp` の通常 OAuth サインインを使う
- **（破壊的）セルフホストランナー**: ログ文言が変更。`may be severed` / `NOT reaching the child` は廃止、`NOT delivered` / `never acked` を含む `WARNING` 行を見ること（**アラート定義の更新が必要**）
- **（破壊的）セルフホストランナー**: **workspace trust 有効時、`EnterWorktree` はサブモジュールやセッション開始時のリポジトリ以外を拒否する**。`cd` を使うか、ラッパーで `--add-dir <path>` を足す（**worktree 運用をハーネスに組み込んでいる場合は要確認**）
- \[Claude Code on the web] 組織が無効化したモデルのスケジュールタスクは、Opus へ切り替わるのではなく**同系列の最新許可モデル**で動くようになった

### 改善（6件）

- auto モード（Bedrock / Vertex / Foundry / ゲートウェイ）の**サブエージェント動作の安全性チェックが直近のユーザーメッセージを読む**ようになった
- `/mcp` がプロジェクトの `.mcp.json` のうち**承認待ち / 拒否済みのサーバーも対処法付きで一覧**するようになった
- macOS / Linux サンドボックスで Node の `fetch` / `https` が許可ホストに到達できない場合、`NODE_USE_ENV_PROXY=1` での再試行を Claude に伝えるようになった（**sandbox auto-allow がこの再試行を受理する**）
- Windows: Grep / Glob が検索プロセスを使い回して高速化。**オプトアウトは `USE_BUILTIN_RIPGREP=0`＋`PATH` 上の `rg`**
- macOS: ターミナルへのペーストでセッションが終了させられる問題の信頼性改善
- `/model` が Claude apps gateway の提供する Opus / Sonnet / Haiku のバージョンを表示するように

### 主要なバグ修正（ハーネス観点）

- **managed settings の `PreToolUse` フックが `updatedInput` にツールの持たないフィールドを返すと、ビルトインツール呼び出しが拒否される問題を修正**（フックで入力を書き換えるハーネスは、返すキーをツールのスキーマに合わせること）
- **シェル変数を設定する Bash コマンド（`X=1; ls` 等）がセッション序盤に一瞬確認を求める / `-p` では拒否される問題を修正**（v2.1.333 の回帰）
- **ヘッドレス / SDK / クラウドセッションが resume で直前の会話を失う問題を修正**（空メッセージやバックグラウンドジョブの報告のあと）
- **ワークフローエージェントが使用量上限リセット後や resume 後に最初からやり直す問題を修正**（止まった地点から継続するように）
- **`claude -p` の結果が応答の最後の一部しか持たない / 応答が thinking で終わると空になる問題を修正**
- **worktree の削除が、その中にマウントされたディスク / フォルダのファイルを消す問題を修正**（Linux / WSL）
- **`claude purge` が似たパスの別プロジェクトのセッション（`my-app` の purge で `my_app`）を消す問題を修正**（両者が共有するメモリは依然として消える）
- Esc をコマンド / 編集の開始後に押すと「拒否された」と Claude に伝わり**同じ作業を二度やる**問題を修正
- 非常に長いセッションのトランスクリプトが、compaction のたびに全ツール呼び出しリストを保存して**数 GB 規模に膨らみ resume が遅くなる**問題を修正
- **Claude Desktop セッションが `~/.claude.json` のサインイン済みアカウントを上書きし、同一マシンのターミナル / VS Code セッションを別アカウント・別組織へ切り替えてしまう問題を修正**
- claude.ai 同期のスキルが別セッションのログイン更新後に "Unknown skill" で失敗する問題、2アカウント / 2組織にサインインしたマシンで同期プラグインが消える問題を修正
- **server-managed 設定で有効化されたプラグインが、設定がキャッシュされていないと MCP サーバー / スキル / エージェントなしでロードされる問題を修正**（VS Code / デスクトップアプリ）
- **server-managed の `autoCompactWindow` がキャッシュなし起動のセッションで無視される問題を修正**（実行中セッションも managed ウィンドウの変更に追従するように）
- **Claude が自分でスケジュールした wake-up が、誰も開始していない `/loop` として走ることが多い問題を修正**
- `/goal` のターン上限（「20 ターンで止まる」等）を超える / 手前で止まる問題、plan モードが空の計画の承認を求める問題、"clear context" で承認した計画が作業ディレクトリ・モデル・ツール・エージェント・スキルを知らされずに始まる問題を修正
- **`claude --agent` が `model: opus` 等を利用できないときに失敗する問題を修正**（古いモデルへフォールバックするように）
- `CLAUDE_CODE_EXTRA_BODY` が thinking を許可するモデルでオフにすると全プロンプトが失敗する問題を修正
- 停止させたサブエージェントの起動プログラムが生き残る / 結果が失われる問題、停止させたチームメイトがキュー済みツール呼び出しを実行し続ける問題を修正
- `/reload-plugins` が起動失敗したプラグインのローカル MCP サーバーを再起動しない問題、`--settings` でサンドボックスを有効化したときに `/sandbox exclude` が拒否される問題を修正
- **`CLAUDE_CODE_DISABLE_AUTO_MEMORY` / `--safe-mode` でオートメモリをオフにした会話を resume すると、なおメモリが保存される問題を修正**
- `/` メニューが日本語・中国語・韓国語・キリル文字・アクセント付き文字のコマンド名入力で閉じる問題を修正
- Windows: ウイルス対策 / バックアップ / 同期ソフトがトランスクリプトを一時ロックすると会話履歴がメッセージを失う問題、`src/*.ts` のようなパターンで Glob / Grep が作業ディレクトリ配下を何も見つけない問題を修正

---

## v2.1.351 / v2.1.350 (2026-12-16)

- バグ修正・信頼性改善のみ（仕様影響なし）

---

## v2.1.349 (2026-12-16)

改善5件・バグ修正58件の大型リリース。

### 追加

- **MCP サーバーのイベント購読**（Pro / Max / Ultra のオプトイン beta）。`CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1` で有効化。要件とセキュリティ上の注意は [mcp.md §8.2.1](mcp.md) 参照
- **Claude Platform ビルトインプラグイン**: ビルド中に Claude API ドキュメントを検索する。Pro / Max / Ultra の対話ターミナルセッション。`/plugin` でオフにできる
- MCP サーバーまたは claude.ai コネクタがツール呼び出し中に認証を要求したときのサインインプロンプト
- **`CLAUDE_CODE_WEB_SEARCH_MODEL`**: Web 検索の実行と結果要約を担うモデルを指定（エイリアス / 完全な ID / `inherit`）。`availableModels` でブロックされるモデルは無視される
- \[VSCode] `claudeCode.transcriptWidth` に `full`。`CLAUDE_CONFIG_DIR` 設定で `~/.claude/CLAUDE.md` がロードされなくなった旨の一度きりの通知

### 変更

- **（ハーネス影響大）サンドボックスのネットワークプロンプト**: 未許可サイトへのコマンドは**即座に失敗**し、ターン終了後にカードで許可を尋ねる。`Ctrl+X O` = このセッションのみ、`Ctrl+X Y` = 常に許可（許可後 Claude が再試行）
- **（ハーネス影響大、macOS / Linux）サンドボックス化セッションはシェル起動ファイルを空のフォルダで実行する**: **プロジェクト限定のエイリアス・関数が読み込まれない**。Claude Desktop では変数も読み込まれない（settings の `env` を使う）
- **サンドボックス化セッションは、`.zshenv` 等を毎コマンド読むシェルの場合、変数を設定する Bash コマンドがサンドボックス外で走る前に確認を求める**（`claude -p` では拒否）
- **末尾が空白のサンドボックスパス**（macOS / Linux / WSL）: `allowRead` / `allowWrite` はその正確な名前のみを開く。設定値から末尾の余計な空白を取り除くこと
- **同時実行サブエージェントの既定上限が 20 → 64**（メモリ 4 GB 以下の環境では 32）。`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` で変更可
- **長い `sleep` を含むコマンドがブロックされず実行されるようになった（全プロバイダ）**: タイムアウト時、またはユーザーがメッセージを送った時点でバックグラウンドへ移る
- **バックグラウンドへ移った `sleep` 入りコマンドに対し `PostToolUse` フックは出力をほとんど / 全く受け取らない**。`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` で回避できるが**バックグラウンドタスク全体が無効になる**
- **（ハーネス配布に影響）プラグインの自動取得が止まった**: ①対話セッションは、プロジェクトの `extraKnownMarketplaces` が設定されていると、そのプロジェクトの `enabledPlugins` にある**未インストールのプラグインをロードしない**（`claude plugin install` または `/reload-plugins`）。②起動時に、マーケットプレイスをプロジェクトだけが宣言している場合、またはプロジェクトがカスタム環境変数を設定している場合、**自分の `enabledPlugins` にあるプラグインもダウンロードしない**（`claude plugin install` が必要）
- **プロンプト提案**: クラウドセッション / デスクトップアプリ / VS Code で、バックグラウンドタスク起点のターンが8回連続した後は出にくくなる
- **`/design-sync` は Design System artifact にのみ公開するようになった**（スタンドアロン Claude Design 閉鎖のため）
- **`git status` / `diff` / `log` が先に確認を求めるようになった**。例外は auto モード。**リポジトリ内の一部フォルダだけを信頼している場合は、最上位フォルダを信頼する**か、ホームディレクトリなら `--add-dir ~` を使う
- Windows: `git` が Cygwin / MSYS2 由来の場合、auto モードは**未コミットの作業があるものとみなす**。チェックさせるには Git for Windows を `PATH` の先頭に置く
- **削除**: `/design-login` / `/design consent` / `/design revoke`
- **（破壊的）セルフホストランナー**: ワークスペース信頼のないセッションでは、**ビルトイン名（`Explore` 等）を持つリポジトリのエージェントとそのツール上限・ターン上限が無視される**。リネームすること
- セルフホストランナー: `--release-idle-session-min` が**ネストされたサブエージェントの権限プロンプトで待機中のセッションも解放**するようになった。未コミットの変更は `post-session` フックで保存する
- \[VSCode] 既定で有効な Claude in Chrome がセッションの権限モードに従うようになった（auto / bypass ではブラウザ操作の確認が出ない）

### 改善（5件）

- auto モード（Anthropic API 直結時）が、**サブエージェント内でブロックしたコマンドについてもサブエージェント終了後にユーザーへ確認する**ように
- クラウド / `-p` / Agent SDK セッションで、バックグラウンドコマンドが2時間の上限に達した場合に Claude が待機継続または再開できるように
- メモリ不足で停止されたバックグラウンドコマンドを Claude が再起動できるように
- Windows: 再起動後の起動が高速化（x64）
- \[VSCode] Autosave が `cat` / `head` 等の単純なシェルコマンドによる読み取り前と一部の `sed` 編集前にも保存するように

### 主要なバグ修正（ハーネス観点）

- **引用ヒアドキュメント（コミットメッセージ等）が `deny` / `ask` ルールのコマンド名に言及していると、10,000 文字超の Bash コマンドがブロック / 確認対象になる問題を修正**（v2.1.347 の回帰）
- **auto モード / plan モードで `permissions.blockReadsOutsideWorkingDirectories` が有効なとき、通常のシェルコマンドにまで確認が出る問題を修正**。auto モードの分類器が判定するようになった（`Read` は引き続き作業ディレクトリ外を拒否）
- **Claude Code がクラッシュ / kill された後に resume したセッションで、コマンドや編集が再実行される問題を修正**（Claude に「既に実行済みかもしれない」と伝えるようになった）
- **書かれた unicode エスケープ（`\u00e9` 等）がファイル・編集・コマンドで実際の文字に変換される問題を修正**
- `PreToolUse` フックが1応答で複数の呼び出しを defer した場合に、最初の1件だけ pending にして残りを実行しなかった問題を修正（詳細は [hooks.md](hooks.md) の defer 節）
- `claude -p --resume` で、フックが defer した呼び出しに対し結果ではなくエラーを Claude に渡していた問題を修正
- **`permissions.additionalDirectories` を `.claude/settings.local.json` に書いた信頼済みフォルダからスキル / エージェントがロードされない問題を修正**
- `context: fork` のスキルが最後のテキストでなく "Skill execution completed" を返す問題（`-p` / SDK / VS Code / デスクトップ / クラウド）を修正
- **サブエージェントが非常に大きな開始プロンプトを auto-compaction で失う問題**、`/login` で別アカウントに切り替えると 400K の auto-compact ウィンドウが 1M にリセットされる問題を修正
- サブエージェントが自分で開始したバックグラウンドエージェントを停止できない問題、同時取得した Web ページの事実を取り違える問題を修正
- **MCP サーバーのツールが1つでも不正だと全ツールを失う問題を修正**（Bedrock / Vertex / Foundry、API キー、最新 MCP プロトコル）
- MCP サインインがサーバーの要求するスコープを求めず、サーバーに拒否されるトークンを得ていた問題を修正
- プラグインの `.mcpb` / `.dxt` MCP サーバーがマニフェストに `args` を持たないと起動しない問題を修正
- **`claude plugin test` が長いレポートの末尾（合計値）を失う問題**、`claude plugin validate` が `hooks` をファイルパス / 配列で書いた（＝ロードされない）マーケットプレイスエントリを警告しない問題を修正
- `sandbox.autoAllowBashIfSandboxed` 有効時に `Monitor` ツールのコマンドが常に権限プロンプトになる問題を修正（Bash の権限ルールに従うようになった）
- `/web-setup` が更新不能な GitHub CLI トークンをアップロードする問題を修正（GitHub 接続用の Web ページを開くようになった）
- `/code-review` が `--fixx` のような誤記フラグについて何も言わない問題を修正（フラグ名と有効な一覧を表示するように）
- OpenTelemetry: 停止 / 再試行された応答・課金対象の auto モードチェック・バックグラウンドリクエスト・起動時チェックで `api_request` イベントが欠落する問題、`cost_usd` が過去の試行分を含む問題（試行ごとに個別イベント化）、メトリクスがバックグラウンドリクエストを除外する問題を修正
- macOS: ホームフォルダのプログラムをブロックする管理 Mac で `rm` の権限ダイアログが繰り返し出る問題（v2.1.347 の回帰）、蓋を閉じた MacBook が短い wake のたびに同じ長いリクエストを送り夜間に使用量を消費する問題を修正
- Linux: Claude Code がシステムの inotify watch を使い切り dev サーバーが `No space left on device` で止まる問題、`pgrep --ignore-ancestors` を持つ環境で `pgrep -f X` ループが終わらない / `kill $(pgrep -f X)` が Claude Code を終了させる問題を修正

---

## v2.1.348 (2026-12-15)

改善7件・バグ修正72件。

### 新機能

- **`UserPromptSubmit` フックの `attachments` 入力**: プロンプトとともに送られた画像・ドキュメントの配列。各要素は `type`（`image` / `document`）、`media_type`、画像の場合は保存先 `file_path` を持ちうる。**`@` 等でパス参照しただけのファイルは列挙されない**
- **フルスクリーンでのテキスト選択とリンク起動**: 空プロンプトで `Shift+Left` を押すと会話内にカーソルが出て、矢印キーで移動・`Shift+矢印` で選択できる。`Ctrl+]`（`selection:openLink`）でカーソル下のリンクを開く
- **`CLAUDE_CODE_RESTORE_CONFIG_FROM_BACKUP`**: 設定すると `claude -p` が破損した `~/.claude.json` を最新の正常バックアップから復元して継続する（従来は終了）。**バックアップ以降の変更は失われる**。settings ファイルの `env` ブロックでは無視される
- **`CLAUDE_CODE_MAX_TOOL_USE_CONCURRENCY`**: Claude の1返信内で同時に走るツール呼び出し数の上限。未設定なら無制限
- `claude -p` が managed hook の実行失敗・タイムアウト・不正 JSON にもかかわらず続行した場合、stderr に警告を出す（Windows ではターミナルのテキスト出力時のみ）
- スクリーンリーダーモードの権限プロンプトにメモ欄を追加（選択肢を選んでから Tab）
- Windows: Git Bash で直接打った**ホームフォルダの `rm` を拒否**するチェックを追加（スクリプト内・`bash -c`・PowerShell 経由は対象外）
- セルフホストランナー: `spawn-runner` フックのスロットが全て埋まったことを示すオーケストレータメトリクスと、Anthropic へ報告できなかった失敗を追加
- \[VS Code] auto / bypass permissions モードで Bash コマンド経由に変更されたファイルを Review Session Changes に追加（Git リポジトリのみ）
- \[Claude Code on the web] 一部のクラウド / Remote Control セッションに「Copy conversation」ボタン、`/memory`（セッションが読み込んだ `CLAUDE.md` を表示）を追加

### 変更

- **`/plan` のサイドバー表示**: サイドバーで計画を出す場合、Claude は `ExitPlanMode` を**呼ばずに**計画を実行する。**セッション開始時に設定ファイルまたはプラグインの `hooks/hooks.json` の `matcher` に `ExitPlanMode` が含まれていると、`/plan` は代わりに従来のプラン モードに入る**。別の方法（スキルのフック、`*` matcher、`ExitPlanMode` の権限ルール）で計画をレビューしているならサイドバーを切る
- **（要注意）オートメモリの位置づけ変更**: `MEMORY.md` は**「厳密に従うべき指示」として Claude に提示されなくなった**。厳格なルールは `CLAUDE.md` に書く
- **`/code-review` の既定挙動**: ターミナルとクラウドの両方で、Opus 5.5 / Fable の max 未満 effort では**見逃したバグを探しつつ軽微な指摘を隠す**。`--include-nits` / `--include-pre-existing` で表示を戻す
- **（破壊的）`claude -p` / パイプ実行での `!` シェル行**: スキル・コマンド内でパイプ引数を使う `!` 行は、**素の1語を超えるものは実行されず Claude に委ねられる**。信頼する引数はプロンプトで渡すこと
- VS Code と `claude -p` は、Console API キー上で Claude の計画のチャットを継続しようとすると停止する。続けるには VS Code では `/fork`、`claude -p` では `--fork-session` か `--allow-account-switch`
- OpenTelemetry のコスト / トークン / API リクエストデータが、claude.ai サインイン時に**サードパーティプラグインとそのスキル名を含む**ようになった。名前を出したくなければ `OTEL_LOG_TOOL_DETAILS=0`
- `.credentials.json` をマウントしたコンテナでのサインアウトが、**ホスト側のサインアウトと保存済みプラグインシークレットの消去も行う**ように
- サンドボックス / クラウド / Remote Control セッションの diff は、リポジトリ自身の git filter（`nbstripout` 下のノートブック等）が変更するファイルの内容を表示しない
- `Artifact` ツールの上限が **23 MiB** に（従来はページ・テキスト 16 MiB、その他 15 MiB）
- Mods: `ui.offer` がプロンプト候補の生成前にも発火し、mod 側で拒否できるように。トーストだけを購読するには `place: "toast"` にマッチさせる
- セルフホストランナー: **（破壊的）** `--nested-model-access` が 2.1.346 と同じ挙動に戻る / workspace trust なしの git 読み取りがクローンのほとんどの filter をスキップする（diff が失敗したり誤った編集を表示しうる。partial clone は full fetch が要る場合あり）/ 同読み取りが `.git/index`・`.git/objects` の symlink エントリで失敗し、`git ls-remote` は事前確認を求める / 自前の `git` ラッパーには `--exec-path`・`rev-parse`・`config` の許可と `PATH`・`GIT_*` の引き渡しが必要
- \[VS Code] サインアウトが開いているチャットの Remote Control も無効化（`/remote-control` で再有効化）。新デザインではユーザーのメッセージが右側のバブルになり、選択コード・ターミナル出力・ブラウザタブはその中のチップとして表示

### 改善（7件、抜粋）

- auto モードがコマンドをブロックした後のプロンプトで、**パイプや `&&` を含むコマンドもセッション中許可できる**ように（従来は1回限りのみ）
- `claude -p` / `dontAsk` モードで、**権限ルールがプログラムを許可しているが `xargs` 経由を許可していない場合に、Claude がプログラムを直接実行する**ように（v2.1.347 の破壊的変更の実害を緩和）
- プラグインスキルが多いセッションの起動時間を改善（特に低速ディスク）
- Windows: Git Bash の起動に10秒以上かかる低速 PC での Bash コマンド速度を改善（**そこでの `ssh` はパスフレーズ付き鍵に SSH agent が必要になった**）

### 主なバグ修正（ハーネス観点）

- **`/cd` 後にサブエージェントが新フォルダの `CLAUDE.md` を受け取らず、`InstructionsLoaded` フックもそのフォルダの `CLAUDE.md` / `AGENTS.md` / rules について発火しなかった問題**
- **停止した背景コマンド・エージェント・Monitor・MCP 呼び出しが、アプリ再起動やセッション再開で勝手に再実行される問題**
- **v2.1.341〜346 で開始した会話で、ユーザーが覚えさせたパスワード・コードを Claude がオートメモリから削除してしまう問題**
- auto モードが `PreToolUse` / `PermissionRequest` フックで `package.json` 等の共通プロジェクトファイルに**言及しているだけ**で最初の編集を拒否する問題（v2.1.346 の回帰）
- auto モードがターミナル / VS Code / Desktop で**承認直後の計画のステップをブロック**する問題、削除を行わない一部 Bash コマンドを危険な削除として拒否する問題
- **背景サブエージェントの完了後に続けるよう指示すると Claude が無限に待つ問題**
- workflow が `parallel() expects an array of functions, not promises` で即失敗する問題
- `/branch` 後やセッションを別アカウントへコピーした後に、以前のサブエージェントへメッセージすると `No transcript found for agent ID` になる問題
- `~/.claude` のカスタムエージェント / コマンド / 出力スタイルが、再読み込みに3秒以上かかると**実行中セッションから消える**問題
- `.bash_profile` 等のシェル起動ファイルがディレクトリを変える場合に Bash コマンドが誤ったフォルダで走る問題
- macOS / Linux で**サンドボックスコマンド後に symlink の `.git/hooks` や設定ファイルが削除されることがあった**問題（リネームに変更され Claude が通知する）
- macOS / Linux で status line・フック・シェルコマンドの停止が**同じ PID を割り当てられた無関係なプロセスを終了させる**ことがあった問題
- `CLAUDE_CODE_MAX_TOOL_USE_CONCURRENCY` が同時ツール呼び出し数を制限しない問題
- Read ツールが BOM なし UTF-16 ファイルを文字化けして表示する問題
- `/permissions` / `/config` が、設定ファイルを書けなかったのに変更したと表示する問題
- `claude purge` がプロジェクトフォルダ外の git worktree のトランスクリプトを黙って残す問題（警告を出すように）
- 新しい GitHub CLI のクラウドセッションで `/code-review <number>` が当該 PR ではなくチェックアウト中のブランチをレビューする問題
- HTTP MCP サーバーが短いネットワーク断でツールを失う問題（v2.1.347 の回帰）、新しいモデルでゲートウェイ / クラウドプロキシが beta ヘッダを 403 で拒否し全メッセージが失敗する問題（同）
- MCP サーバー由来のフォームの取りこぼし（サインイン / 再接続でキャンセルされる、サーバーがキャンセルしても開いたまま、開いている間 HTTP ツール呼び出しが60秒でタイムアウト）
- `gh` 2.103+ のトークン更新中の呼び出しを停止すると **GitHub CLI からサインアウトされる**問題（Linux で `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` 使用時は `gh` 2.104+ も必要）
- Linux: `pkill -f` がそれを実行した Bash コマンド自身を終了させ、`pgrep -f` が自分のシェルを拾う問題。`~/.claude.json` がフォルダ読み取り専用のサンドボックスで保存されず初回セットアップが繰り返される問題

## v2.1.347 (2026-12-14)

改善7件・バグ修正62件。

### 新機能

- **`/eval-builder`**（paid Claude プランの beta）: 過去の PR で `/code-review` をテストし、`REVIEW.md` の変更が効くか確認する（v2.1.346 で追加、本バージョンで changelog に収載）
- **auto モードがブロックしたアクションの解除プロンプト**: Claude がアクションなしで停止したときに表示。ターミナルのコマンドは `ctrl+x y` で常に許可、`ctrl+x o` で1回だけ許可
- VS Code / バックグラウンドセッションで、会話を開始時と別のアカウント・組織で継続しようとした場合の確認プロンプト（段階的ロールアウト）
- **macOS / Linux / WSL で `rm` のガード新設**: ホームディレクトリ・ディスク全体・トップレベルのシステムディレクトリの削除を**スクリプト内からでも拒否**。セルフホストランナーと一時 config dir では無効
- API キー / Console アカウントでサインインしている場合も `/desktop` と `claude --desktop` が使えるように（`/desktop` はセッションを Claude Desktop にコピーする前に確認）
- **デバイス管理経由の会社サインイン**: managed settings に `inferenceIdpOidc` と `ANTHROPIC_BASE_URL` を設定すると、`apiKeyHelper` スクリプトなしで IdP 経由サインインが可能
- **MCP サーバー由来スキル（beta）がクラウドプロバイダに対応**: Bedrock / Vertex / Foundry 等で、管理者が managed settings の `disableDirectMcpSkills` を `false` にすると利用可（**`claude -p` では依然非対応**）
- **MCP タスク（長時間実行ツール呼び出し）の適用範囲拡大**: フォーク内、VS Code / Claude Desktop のサブエージェント内、両アプリの Bedrock / Vertex / Foundry。`CLAUDE_CODE_DISABLE_MCP_TASKS=1` で無効化
- Enterprise Admin Console のサインイン期限切れ7日前からの警告（起動時 / `claude -p` は stderr / `claude auth status` に日付表示）
- OpenTelemetry の HTTP エクスポートにコレクタ到達不能時のリトライ追加。エンドポイントの IPv6 アドレスと `user:password@` もサポート
- Claude の Artifact ツールにタイトル検索を追加
- プラグインマーケットプレイス削除時 / `claude plugin prune` 実行時に、プラグインの保存済みオプション・シークレットを削除できない場合の警告
- `/logout` / `claude auth logout` で、失効させられなかった MCP サーバーのログインを名指しする警告
- Self-hosted runner: 再起動なしのシークレットローテーション（`--environment-secret-file` から新シークレットを取得）、Linux のメモリ逼迫警告と `/metrics` ゲージ2種、`GET /healthz` の `connected` / `last_error`
- \[VSCode] 圧縮済み / 超長セッションで過去メッセージを戻す「Show older messages」ボタン、`claudeCode.transcriptWidth` 設定（narrow / medium / wide）、セッション履歴の Delete ボタン、プロンプトキャッシュの残り時間表示
- \[Claude Code on the web] Team / Enterprise の Owner が個人のクラウド環境を無効化できる設定（組織共有環境でのみ新規セッション可）、複数ファイル一括送信時の「Download all」ボタン

### 変更

- **（破壊的）`CLAUDE_CONFIG_DIR` を設定すると `~/.claude` の指示が読み込まれなくなった**。残すには新 config dir の `CLAUDE.md` に `@~/.claude/CLAUDE.md` を書き、`rules` を `~/.claude/rules` へリンクする。**グローバル CLAUDE.md を前提にした複数アカウント運用ハーネスは要修正**
- **（破壊的）TLS**: CA としてマークされていない、または別用途に限定された信頼ルート / 中間証明書を拒否するように。再発行して古いコピーを削除する
- **（破壊的）`Bash(rm *)` / `Bash(sed *)` 等の allow ルールが `xargs` 経由で実行される同名コマンドをカバーしなくなった**（確認プロンプトになり `claude -p` では拒否）
- **（破壊的）Agent SDK アプリと Claude Code GitHub Actions**: `$` やブラケット等のシェル構文を含む read-only Bash コマンドにも、アプリの許可または `Bash` allow ルールが必要に
- プランモードが、意図が不明瞭な場合により頻繁に計画前の確認を取るように
- `/remote-control <message>` が Remote Control を有効化してメッセージを送信するように（セッション名の変更は `/rename`）。無効化は `/remote-control off`
- `claude remote-control --only-plugins claude-science`: root でも `--dangerously-skip-sandbox` 付きで使用可、ジョブスケジューラ環境では GPU について確認、ほとんどの更新で確認を求めなくなった
- **大文字1〜2文字の直後に書かれた `$N`（例: `ID$1`）は、スキル / コマンド内でリテラルのまま残るように**。インデックス参照には `$ARGUMENTS[1]` を使う
- `/logout` / `claude auth logout` が、可能な場合に最近使用したログインの失効を MCP サーバーへ要求（サーバーによっては他端末でもサインアウトされる）
- **`/code-review`（ターゲット省略時）が Graphite / git-town スタックの現在のブランチのみをレビュー**するように。全体を見るには `/code-review origin/main...HEAD plus uncommitted changes`
- **`/code-review` の指摘: セキュリティ / `REVIEW.md` 由来のものにラベルが付き、「Important」ラベルは廃止**（ラベルなしの指摘はすべて重要、という整理）
- ゲートウェイ背後・Bedrock / Vertex / Foundry での原因不明な 400 エラーからの回復: 1回リトライ後、`/clear` までオプショナルな API 機能を無効化
- Bedrock / Google Cloud / Claude apps gateway へのリクエストが beta ヘッダを1つ追加。プロキシが拒否する場合は通すか、`CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` で全て落とす
- カスタム base URL / ゲートウェイ / Bedrock / Vertex / Foundry の初回応答待ちが 5〜6 分から **5 分ちょうど**に。延ばすには `CLAUDE_STREAM_IDLE_TIMEOUT_MS` を引き上げる
- Claude がコネクタ / Web から保存するファイル: サインイン時、macOS / Linux では本人のみ読取可、macOS / Windows ではダウンロード済みマークが付く
- 新しい `rm` チェックのため Claude の `PATH` を変更。Bazel 8 以前がユーザー権限で再ビルドする構成では `--action_env=PATH=<your PATH>` / `--host_action_env=PATH=<your PATH>` を設定
- OpenTelemetry の `claude_code.llm_request` スパン: `gen_ai.request.model` から `[1m]` タグが外れ、`gen_ai.response.id` がメッセージ ID に（失敗リクエストでは欠落）
- ゲートウェイヒントヘッダ: tmux / iTerm2 ペインのチームメイトが `x-claude-code-request-class: main` ではなく `subagent` を送るように
- mods のロード / リロード等のルーチン行をトランスクリプトに出さないように（失敗は引き続き表示）
- Self-hosted runner: **（破壊的）** `--nested-model-access` とサーバー管理設定を使うセッション内で古い Claude Code を起動すると拒否される

### 改善（抜粋）

- `/effort` と `ultrathink` の Bedrock / Google Cloud / Claude apps gateway 対応改善: 新しいモデルでは effort 変更でプロンプトキャッシュを維持、`ultrathink` はそのターンを xhigh で実行
- Bedrock / Vertex / Foundry およびテレメトリオフ時の読み取り改善: @-mention した短い PDF を開き、長いものは先頭10ページを読み、一度に最大500ファイルを検索
- Bedrock / Vertex / Foundry およびテレメトリオフ時の compaction 改善: どのスキルが途中で切られたかを Claude に伝え、再ロードできるように
- フルスクリーンモードのマウス操作、スクリーンリーダーモード（見出し / 引用の種別読み上げ、`/` `@` の候補数読み上げ）の改善
- Windows: マップされたネットワークドライブ上のプロジェクトの起動時間を改善

### バグ修正（抜粋）

- **`report` / `summary` / `findings` / `analysis` で始まる名前の `.md` ファイルをサブエージェントが書けなかった問題を修正**（調査レポート生成ハーネスの既知の落とし穴が解消）
- **`SessionStart` フックが `CLAUDE_ENV_FILE` に追記する際、resume / compaction のたびに同じ行を重複追加し、全 Bash コマンドが失敗し得た問題を修正**
- `/clear` 後に `SessionStart` フックメッセージが表示されない問題、`mcp_tool` フックのプレーンテキスト出力が Claude に届かない問題、プラグインの `InstructionsLoaded` フックが `claude -p` 起動時に走らない問題を修正
- **フックの `watchPaths` に巨大ディレクトリを指定すると入力が数秒固まる問題**（および非常に大きい keybindings ファイルでの起動時フリーズ）を修正
- **`WebFetch` allow ルールがサブエージェント経由で読むページをカバーしない問題を修正**（auto モードが毎回レビューし、`Agent` への `ask` ルールがあると確認待ち、`claude -p` では失敗していた）
- `/compact` 後、または新しいプロンプト直前の compaction 時に、Claude が「直前のタスクを続行し質問するな」と指示されていた問題を修正
- auto モードがユーザーの発言を許可判断に反映しない問題（実行中サブエージェント宛、プロンプト / プランを拒否した場合、ゲートウェイ背後での Claude の質問への回答）を修正
- **スキル / コマンド内の `$20` のような価格表記が引数で上書きされる問題を修正。`$N` は1桁のみになったため、10番目以降の引数には `$ARGUMENTS[10]` を使う**
- 自分の `enabledPlugins` 設定にあるプラグインが未インストール時にロードされない問題、claude.ai プラグインが短い `claude -p` 実行でロードされない問題を修正
- 管理者が `disableSideloadFlags` をサーバー管理設定から外した後も `--plugin-dir` / `--mcp-config` / `--agents` が拒否され続ける問題を修正
- Claude が未読の保存済みメモリや、別セッションが `MEMORY.md` に追記した行を上書きする問題、セル ID のない Jupyter notebook で誤ったセルを削除 / 上書きする問題を修正
- `/rewind` が削除済みメッセージの起動したエージェントを残す問題、使えるバックアップがないことを伝えない問題（`--rewind-files` は復元対象ゼロなら exit 1）を修正
- 停止したサブエージェントが Claude アプリからの遅延メッセージで再起動する問題、サブエージェント / ツールが作業中に送った画像を開けない問題を修正
- `/mcp` の Re-authenticate が一部サーバーでサインアウトを招く問題、HTTP サーバーの初回ツール一覧が切れた場合にセッション中ずっとツールが欠落する問題を修正
- Esc で `/ultrareview` の起動をキャンセルしたはずが実際には実行・課金され得た問題を修正（停止するか、停止できなかった旨を表示）
- ファイアウォール / プロキシ / 組織ポリシーによる 403 で `/login` を促していた問題、自動更新失敗の赤い行が残り続ける問題、`claude purge` が残すメモリを削除すると表示する問題を修正
- Claude Code が worktree を作成した後、`core.hooksPath` が `~` 始まりだとリポジトリの git hooks が動かなくなる問題を修正
- macOS: ワイルドカードの `Read` deny ルール設定時、ネットワーク / クラウドドライブでサンドボックスコマンドの起動に数分かかる問題（v2.1.346 のリグレッション）を修正
- Linux: seccomp プロファイルが `personality` システムコールをブロックする環境での起動クラッシュを修正
- Windows: Astrill VPN インストール時の起動クラッシュ、不可視の Explorer ウィンドウでフォルダ / リンクが開く問題を修正
- \[VSCode] 提案 diff への編集が保存直後 / ファイル変更時に失われる問題、rewind でタイプ済み未保存テキストが消える問題、サブエージェントが fork / rewind 後に「No transcript found」になる問題など多数

---

## v2.1.346 (2026-12-11)

改善5件・バグ修正58件。

### 新機能

- **`sandbox.allowNewRepositories`（macOS）**: オンにするとサンドボックス化コマンドがプロジェクト内で git リポジトリの clone / 作成を行える
- `claude plugin uninstall` / `/plugin` に、プラグインの保存済みオプション / シークレットが削除されていない可能性がある場合の警告と対処を追加
- **`OTEL_LOG_SYSTEM_PROMPTS`**: カスタム / 追記システムプロンプトを OpenTelemetry トレーススパンに載せる（ターミナル / SDK。既定オフ）
- OpenTelemetry スパンに `error.type` / リクエスト設定 / ツール名を追加。**失敗ターンのステータスが `error` になる**ためこれを数えるダッシュボード / アラートは要確認
- LLM ゲートウェイ経由リクエストの `metadata.user_id` に `cc_entrypoint`（使用中の Claude Code アプリ名）を追加（`CLAUDE_CODE_ATTRIBUTION_HEADER=0` で除外）
- Self-hosted runner: 環境シークレット失効 30 日前からの日次ログ警告と失効時刻メトリクス、`claude_code_self_hosted_runner_session_queue_wait_seconds`、git credential 不在時の対処ログ

### 変更

- **auto モードが、`PreToolUse` / `PermissionRequest` フックが実行するスクリプトへの Claude の編集も検査するように**
- `claude -p`（text / JSON 出力）で**スキル / カスタムコマンドがプロンプトを組み立てられない場合**（埋め込み shell コマンド失敗等）の終了コードが 0→**1**
- **`claude mcp get` が秘密ヘッダ / 環境変数値（`Authorization` トークン等）を隠す**（`[REDACTED]`）。値を読むスクリプトは要修正
- **バックグラウンド MCP ツールの 50,000 文字超の結果はファイルに保存**（コンテキスト節約）。サーバー側で `anthropic/maxResultSizeChars` により引き上げ可
- **macOS / Linux のサンドボックスが Claude Code 自身のプログラムを read-only に**。プロジェクトが Claude Code / Agent SDK をインストールする場合は `npm ci` 等をサンドボックス外で実行
- `OTEL_LOG_TOOL_DETAILS` がモデルに提示されたツール名もトレーススパンに載せる
- `claude plugin validate` が `bin/` 配下のファイルを警告ではなく注記として報告（`--strict` で落ちなくなった）
- Linux: **（破壊的）**サンドボックスが `PATH` 優先順位より先にシステムの `bwrap` / `socat` を使用。managed `sandbox.bwrapPath` / `sandbox.socatPath` で別指定可

### 改善・バグ修正（抜粋）

- npm 12 で install script がスキップされた場合、エラーが修正コマンドを提示し `claude` が exit 126
- macOS: ホームフォルダ検索で組み込み `rg` が `~/Library/Containers` / `~/Library/Group Containers` をスキップ（「他アプリのデータへのアクセス」プロンプト削減）
- Windows: Bedrock / Vertex / Foundry・テレメトリオフ時の PowerShell 起動高速化（`CLAUDE_CODE_DISABLE_SHELL_HEAD_START=1` で無効化）
- **大きな `CLAUDE.md` 変更後に長い会話が "Prompt is too long" で失敗**した問題、要約が出力上限で切れる問題を修正
- **`claude agents` でのバックグラウンドセッション削除が、他セッションが使う worktree を未コミット変更ごと削除**した問題を修正
- **`/cd` 後にフォルダの `AGENTS.md` が読まれない / サブフォルダの `AGENTS.md` で `InstructionsLoaded` が発火しない**問題を修正
- `context: fork` スキルが `maxTurns` 到達時・エージェント未ロードで `general-purpose` が走った時に成功のみ報告した問題を修正
- 組織の effort 上限（`low` / `medium`）が `CLAUDE_CODE_EFFORT_LEVEL=auto` / `unset` / 数値時に適用されなかった問題を修正
- Grep が CRLF ファイルの行末マッチを取りこぼす問題、Jupyter notebook の一部が読めない問題を修正
- `/login` 等の組み込みコマンドを `/` メニューから選ぶと同名スキルが走る問題、`/plan` / `/goal` が `UserPromptSubmit` フック中断時に2回走る問題を修正
- サブエージェントが Monitor 開始後に結果なしで早期終了する問題、resume でタスクを失う問題を修正
- `timeout` 10分超のコマンドが `claude -p` / Agent SDK / クラウドで早期停止する問題を修正
- MCP サーバーが `tools.listChanged` を宣言しない場合、再接続までツール変更が反映されない問題を修正

---

## v2.1.345 (2026-12-10)

改善11件・バグ修正52件を含む大規模リリース。

### 新機能

- **ワークフローの再開**: 失敗 / 停止したワークフローを `/workflows` で `p` キーから再開（完了済みエージェントは再実行しない）
- フルスクリーンモードで Shift+クリックによるテキスト選択（ドラッグ不要）
- **cryptanalysis と判定されたメッセージの自動モデル切替**: Fable 5.2 → Fable 5.1、Opus 5.5 → Opus 5
- Workforce Identity（Vertex AI）/ Microsoft Entra ID（Foundry）サインインを `/login` に追加（Enterprise Admin Console 管理組織向け。gcloud / az を置換）
- **`permissions.webFetchAllowRulesSkipAsk`（managed settings）**: 許可サイトを ask ルールがあっても確認なしで fetch
- **`sandbox.allowManagedExcludedCommandsOnly`（managed settings）**: サンドボックス除外コマンドを管理者のみが指定可能に
- **ツール / 権限 / Stop フックの入力に `model` と `context_window.context_window_size` を追加**
- OpenTelemetry に `canonical_model`（プロバイダ横断の統一モデル名）、リクエストごとのコスト・コンテキストウィンドウサイズ、プラグインロード失敗イベントを追加
- [VSCode] **Claude が最近のターミナルコマンドとその出力を見る / 開いているタブを一覧するツール**を追加（権限ルールで ask / 無効化可）

### 変更

- **plan モードの扱い変更**: Explore / Plan エージェントを使うかは Claude が判断し、アプローチが不明な場合のみ plan モードを提案
- **Claude が質問した後、同じ返信で計画していた他のアクションは実行されなくなった**（回答を得てから再判断）
- **auto memory**: 「commit したら必ず push」のようにユーザーが記憶を指示した go-ahead に対し、毎回確認せず再び実行できるように
- **`/release-notes` → `/changelog` に改名**（前回更新以降の変更を表示・検索可。旧名も有効）
- `claude login` / `claude logout` はセッションを開始せず `claude auth login` / `claude auth logout` を案内
- **auto モードがスキル / コマンド / エージェントのフック由来の approve を無視**（settings / plugins のフックは従来どおり approve 可）
- **auto モードがサンドボックス化 Bash コマンドも通常どおり検査**（`sandbox.autoAllowBashIfSandboxed` は承認しなくなり、`Bash` 全体の ask ルールも適用される）
- macOS managed preferences profile: `Settings` 配下の `cleanupPeriodDays` / `desktopSessionCleanupPeriodDays` は**再び無視される**（2.1.341 以前の挙動に戻った）。`Settings` の外に置くこと
- サンドボックスが `@anthropic-ai/sandbox-runtime` を PATH から探すように（Java ツールがネットワークを失う場合は `--prefix ~/.npm-global` で再インストール）
- **（破壊的、2.1.283 以降）不正値を持つ managed `sandbox` 設定は無視されなくなった** — コマンド制限や起動停止を招く。`claude doctor` で大半を検出可
- Self-hosted runner: **（破壊的）**git に渡す内容の変更（独自 `git` ラッパーが未知の引数をブロックするとセッション / プラグインインストールが失敗）、`--system-prompt` / `--append-system-prompt` のテキストがサーバープロンプトに追記される挙動（置換には `-file` 形式）、`--push-outcome-on-release` の遅い push で最大15分セッション保持
- **[Claude Tag] Slack の Claude Tag が beta → Team / Enterprise プランで GA**

### 改善・バグ修正（抜粋）

- 起動が最大2秒高速化。スクリーンリーダーモードの大幅改善（MCP 質問 / フォーム / タブ / `/diff` の読み上げ、`/` `@` 候補の上下移動）
- **Node.js 18 / 20 の `npm install` が 6月版の 2.1.197 を入れていた問題を修正**（バージョン未指定で現行版が入る）
- MCP ツールが1リクエストに収まらない場合に "Prompt is too long" で詰まる問題を修正
- **worktree セッション / サブエージェントが通常の Bash コマンド（ループ・`source`）を拒否**する問題を修正
- **スケジュールタスクのサブエージェントがタスク全体を受け取り全部やってしまう**問題を修正
- **auto memory オフ後も記憶を保存し続ける**問題、**既存 skills フォルダに Write / Edit したスキルで "Unknown skill"** になる問題を修正
- hooks が project settings で `/cd` 後に誤った `$CLAUDE_PROJECT_DIR` を受け取る問題、`SessionStart` フックが作った CLAUDE.md が読まれない問題を修正
- `~/.claude/rules` が読めないリンクを含むと無視される問題を修正
- **非同期フックの失敗が無言だった問題を修正**（失敗が表示され、exit 2 の `async` フックのメッセージが Claude に届く）
- `/code-review` がブランチ / コミット未チェックアウト時に毎回読み取り権限を要求する問題を修正

---

## v2.1.341 (2026-12-09)

改善10件・バグ修正56件を含む大規模リリース。**サンドボックスの credential 既定が大きく変わった重要リリース**。

### 新機能

- **`customHeadersHelper`**: モデルリクエストに HTTP ヘッダを追加するコマンドを指定する設定（短命トークンが必要なゲートウェイ向け）
- Self-hosted runner: `--health-host 127.0.0.1`、orchestrator の `/readyz`、拒否リクエスト / セッション解放のメトリクス、実行できないフック・読めない host config の起動時警告
- [Claude Tag] github.com リポジトリの read-only レベル（Slack から読めるが push / コメント不可）

### 変更

- **サンドボックス化コマンドが SSH / クラウド等の保存済みログインを既定で読めなくなった** — `sandbox.filesystem.allowRead` で個別許可、`sandbox.credentials.preset: "none"` で全許可。**Claude Desktop では当面この隠蔽は一時停止**（テレメトリオフ時・サードパーティプロバイダで Claude Code 側設定がサンドボックスをオンにする場合を除く）
- Claude Desktop 管理者向け: アクセスを維持するには managed settings で `sandbox.credentials.preset: "none"`。**`parentSettingsBehavior: "merge"` がないと、managed settings に何か設定するだけでサンドボックスがオフになる**
- デモモード（`IS_DEMO`）とバックグラウンドセッションもフォルダ信頼を要求（スキップするには `~/.claude.json` の `projects["<path>"].hasTrustDialogAccepted` を `true`。Windows パスは `/` 区切り）
- **信頼していない別リポジトリの worktree（submodule 等）を使う前に確認**するように
- `claude -p` が別アカウント / API キーのセッション継続前に停止（段階展開中。`--allow-account-switch` / `CLAUDE_CODE_DISABLE_ACCOUNT_DIALOG=1` で継続）
- auto モードが「自分が起動したプログラムのみ停止するよう」Claude に指示（明示依頼時を除く）
- 組織が制限する claude.ai コネクタで、個別設定のないツールは毎回確認するように
- MCP サインインのローカルポート選択方式変更（単一ポートのみ受け付けるプロバイダは `--callback-port` で指定）
- ダイアログのキーヒントを小文字化（`enter to confirm` 等）。**旧テキストを探すスクリプトは要修正**
- **Windows: `PreToolUse` フックがバックスラッシュを2重化したコマンドの大半を Bash が拒否するように。そうしたフックは削除すべき**（v2.1.340 以降不要で、`rm` が誤ったファイルを削除し得る）
- Windows: Bash コマンドがショートカット（`.lnk`）/ システムファイルの書き込み・移動・削除前に確認
- Self-hosted runner: セッション開始時の git コマンド追加（ラッパーは `symbolic-ref` / `for-each-ref` / `version` / `refs/worktree/` へのフェッチを許可する必要）、長いツールリストを持つセッションのため `--session-args-file` / `--sdk-url` / `CLAUDE_CONFIG_DIR` の受け渡しが必須

### 改善・バグ修正（抜粋）

- コンパクション高速化（`/compact` / 自動 / `/rewind` が下書きなしで要約を直接作成）
- プラグイン多数時のロード高速化（特に Windows）、agents view でエージェントが4時間 ready を維持
- **`"defaultMode": "default"` が managed / user settings のトップレベルにあるとき auto モードで起動していた問題を修正**（manual で起動）
- `DISABLE_TELEMETRY` / `DO_NOT_TRACK` 時に claude.ai 由来のプラグイン / スキルが同期されない問題を修正
- **MDM / `managed-settings.json` のルールがサーバー設定に有効値がないと無視される**問題を修正（起動停止も可能に。`sandbox.failIfUnavailable`）
- macOS managed preferences profile の `Settings` キー配下の設定が無視される問題を修正
- 大きなファイルの多数編集でメモリが 1GB 以上増える問題、巨大 diff 展開時のフリーズを修正
- `claude doctor` / `claude update` / `/status` / プラグインインストールが npm / git 無応答時に最大10分ハングする問題を修正
- `/code-review` がクラウドセッションでリポジトリの REVIEW.md に従わない問題を修正

---

## v2.1.340 (2026-12-08)

改善9件・バグ修正44件。

### 新機能

- **`lockedEffortLevel`（managed settings）**: 組織の effort レベルを固定
- Vertex AI 利用の Enterprise Admin Console 管理組織向け Google サインインを `/login` に追加
- 組織が用意したプラグインがインストールできないとき、`claude -p` が transcript を保存できないときの警告
- Gateway: `managed.require_loaded_settings`（組織設定をロードしていない Claude Code のリクエストを拒否）、サインイン / IP / User-Agent を監査イベントに追加

### 変更

- **accept edits モードがすべての `mv` 前に確認するように**。headless / バックグラウンド / スケジュール実行では `Bash(mv *)` 等の allow ルールが必要
- **auto モードが、安全性チェックが flag した MCP サーバーのブラウザ / シミュレータ操作（Playwright クリック等）をルール許可でもブロック**
- macOS 15+ の computer use がバックグラウンドで動作（Mac を使い続けられる。戻すには `/config` の「How Claude uses the apps you allow」）
- Team / Enterprise ログイン失効時は保存済み Console サインインで継続せず通常は停止
- サードパーティマーケットプレイスのプラグイン: マーケットプレイス掲載情報の編集は新バージョン / 再インストール時のみ反映
- **プロジェクト / プラグイン由来のスキル・コマンド・エージェントは frontmatter が 64KB を超えるとロードされない**（`/status` がファイル名を表示）
- **Windows: Bash コマンドのバックスラッシュ扱いを Git Bash 準拠に変更**。2重バックスラッシュを使うスキル / 指示は要確認
- Self-hosted runner: **（破壊的）**`managed-settings.json` のクラウドプロバイダとサインインコマンドを使用（自社クラウド課金）。更新前に不要な記述を削除すること

### 改善・バグ修正（抜粋）

- Apple silicon Mac の Intel（x64）Linux コンテナでクラッシュする問題を修正
- git 無応答時のハング（終了 / resume / worktree 使用時）を修正
- **auto モードが、フックが変更した多数のアクションを拒否する**問題を修正
- MCP ツールがリモートサーバーの遅延後に使用不能になる問題、不正応答後にハングする問題を修正
- `localhost` の HTTP フックが一部マシンで拒否される問題、デスクトップアプリで過去メッセージ編集後に SessionStart フック出力が届かない問題を修正
- Code Mode がファイル読み書きに20秒超かかると停止する問題を修正（最大5分待つように）
- 一部プラグインが更新でオフになる問題（v2.1.339 のリグレッション）を修正
- managed settings の `maxEffortLevel` / `forceLoginMethod` のタイプミスが無警告で無視される問題を修正
- `~/.claude.json` に不正値があるとクラッシュする問題、`NODE_OPTIONS` に `--inspect` があると起動しない問題を修正

---

## v2.1.339 (2026-12-07)

改善10件。**全プラットフォームのバイナリが AOT コンパイルに移行した基盤リリース**。

### 新機能

- **Haiku 5.5 を Bedrock / Vertex / Foundry の `/model` に追加**
- 会話が開始時と別アカウント / 組織で継続される前にターミナルで確認（終了 / ログイン変更 / コピーで継続）。「don't ask again」と `CLAUDE_CODE_DISABLE_ACCOUNT_DIALOG=1` も追加
- **Code Mode に Remote Control / `/background` / `/fork` を追加**
- **auto モードの組み込み安全性チェックが終了する旨の警告**（Anthropic 直結 / ゲートウェイ経由でサーバー側チェックを受けないセッション）。**ツール入力を編集するフックへの影響についての警告も追加**
- **Mods: `$.model.complete` / `$.model.stream` に messages・tools・`from` オプションを追加**（`from` はキャッシュ済みプレフィックスから会話を継続）
- **`/code-review --include-nits` / `--include-pre-existing`**: 既定で非表示になる nit（軽微な指摘）と pre-existing バグを表示するフラグ（片方または両方を指定）。**Claude Opus 5.5 / Fable では `max` 未満の effort で両者が既定非表示**（2026-12-15 巡回で code-review-local ドキュメントから反映。リリース時の changelog には未掲載）
- [VSCode] new look に suggested tasks / Find（Ctrl+F）/ Claude によるセッション改名 / MCP 入力フォーム / セッション前後移動コマンド

### 変更

- **（破壊的基盤変更）全プラットフォームのバイナリを AOT コンパイル化**。`BUN_INSPECT` と大半の `BUN_OPTIONS` を無視し、Linux / macOS では 540KB 以上のスタック上限が必要
- Linux: `vm.overcommit_memory=2`、7GB 未満の一部 `ulimit -d` 値、Rosetta 下の x64＋キャッシュ有効で起動しない可能性
- **未送信メッセージがあると権限プロンプト / 質問が待機**（送信・クリア・stash〔Ctrl+S〕して回答）
- **Remote Control が既定オンになる前にターミナルで確認**（管理者は `remoteControlAtStartup` で強制可）。`disableRemoteControl: true` を設定ファイルから削除すれば Remote Control が戻る
- **auto モードは安全性チェックが実行できない場合、拒否ではなく確認するケースが増えた**（アクション・サンドボックスコマンドの新規ホスト到達）
- ローカルマーケットプレイスフォルダからロードしたプラグインへの編集は default / accept edits モードで確認するように
- **`/plugin install <name>@<marketplace>` が詳細画面を開かず即 user scope にインストール**
- **開いているセッションが新規インストールしたプラグインを自動ロード**（`/reload-plugins` 不要）
- macOS: computer use が macOS 14 以降を要求、デスクトップアプリの denied apps リストのアプリを拒否
- Windows: `%TEMP%` が短縮（8.3）名の場合に長い名前を使用。**ショートパスを指定するフック / 権限ルールは長い名前も併記すべき**
- Mods: mod 自身のコードが JIT なしで実行されるため重い計算は遅くなる
- **auto モードの「作業ディレクトリ外の初回読み取り前の一度きりの質問」を削除**（`permissions.blockReadsOutsideWorkingDirectories` は引き続き有効）
- Claude の質問からオプションプレビューと「Chat about this」行を削除
- [VSCode] **新規インストールが new look で起動**（`claudeCode.newLook` オフで旧来に戻る）

### 改善（抜粋）

- **サブエージェント起動時に、セッションより高コストなモデルを無指示で選ぶ可能性が低下**
- フォルダに非常に多くのファイルがある場合（ホームフォルダ等）のメモリ使用改善
- Claude の選択式質問で任意の選択肢の上でタイプして自分の言葉で回答可能に
- Vertex / Foundry でサーバーエラーが応答を切った場合のリカバリ改善（`claude -p` / サブエージェントがリトライ上限まで待機付きで再試行）

---

## v2.1.337 (2026-12-04)

改善12件。

### 新機能

- **スキルのバックグラウンド実行**: Desktop / クラウド / Remote Control セッションで実行中スキルに「Run in background」（サードパーティプロバイダを除く）。frontmatter の **`background: false`** で会話内に固定
- **フックが受け取る MCP サーバー詳細に `built_in` を追加**（Claude Desktop が自前サーバーに設定。コマンド実行やコンピュータ操作を行うものもある）
- `/plugin install <git アドレス>`: `git@` / `https://` / `owner/repo` アドレスを打つ / 貼ってプラグインを即インストール
- Mods: pane の `overflowY="scroll"`、`ui.key` の未バインド chord、実行中 `Progress` のスピナー、Markdown 内のクリック可能ファイルパス、`Box` と `Image` を1コントロールにまとめる画像カード Button

### 変更

- **会話内の警告 / エラー / 注意の大半が `∷` マークで始まるように**（Claude の返信と区別しやすく）
- `claude plugin configure` / `claude plugin install --config` / `/plugin install` が組織のブロック対象プラグインのオプションを拒否
- **`claude -p` / SDK 実行が、auto モードがアクションを検査できなかった場合 `is_error: true` ＋ exit 1 で終了**（`CLAUDE_CODE_DISABLE_UNCHECKED_ACTIONS_ERROR=1` でオプトアウト）
- **`allowedMcpServers` が Claude Code 自身の Artifacts サーバーをブロックしなくなった**（`deniedMcpServers` と組織の Artifacts 設定では引き続きブロック可）
- `←` が空プロンプト / 履歴移動直後の初回押下で agent view を開く（2回押し不要）
- Self-hosted runner が、host が別モデルプロバイダを要求する / plan・accept edits を既定にする / managed settings で auto モードを禁じる場合に Anthropic のサービスへ通知
- [VSCode] 提案 diff の保存がクリックなしで編集を承認するように、権限リクエストが最大20秒遅れずメニュー操作終了後すぐ表示

### 改善（抜粋）

- ターミナル / デスクトップ / VS Code セッションと `claude -p` のメモリ使用改善
- **auto モードのゲートウェイ / クラウドプロバイダ / self-hosted runner 対応改善**: 安全性チェックが拒否される / ブロックされ得る場合、Claude またはエラーがその旨と対処者を明示
- ストリーミング応答の破損検出改善（不完全な入力でツール呼び出しが走りにくくなった）
- **サードパーティプロバイダ / テレメトリ・フィーチャーフラグオフ時のコンパクション後 MCP ツール呼び出し改善**（ロード済みツールを把握して再ロード可能に）
- `claude plugin install` を別ターミナルや SessionStart フックで実行した場合、開いているセッションが `/reload-plugins` なしでロード可能に

---

## v2.1.336 (2026-12-03)

改善30件。

### 新機能

- **Enterprise Admin Console 管理組織の適用設定に hooks と status line を追加**（コンソールに保存済みのフックも含む）
- Enterprise Admin Console 管理組織で Amazon Bedrock / Mantle / Google Cloud Agent Platform / Microsoft Foundry 接続のベース URL をサポート
- `/status` に Enterprise Admin Console 管理組織向けの行を追加（選択された AWS プロファイル、自前 `ANTHROPIC_BASE_URL` との関係）
- **インプロセスのエージェントチームのチームメイトの権限プロンプトに Remote Control から回答可能に**
- `/help` のコマンド一覧に検索を追加。検索フィールドを1行に
- **Mods: `$.process.open`（長命な子プロセスを保持）と `view.isScrolledBack`**
- **`claude plugin validate` が `bin/` 配下にファイルを持つプラグインを警告**（claude.ai が拒否するため。`--strict` で失敗）
- 自動コンパクションが諦めたことを示す行を追加
- Artifact ツールの一覧に最終オープン時刻を追加
- **`CLAUDE_CODE_RETRY_WATCHDOG_MAX_SUBAGENT_MODEL_LIMIT_WAIT_MS`**（無人リトライモードでサブエージェントの上限待機を打ち切る）
- **`BASH_DEFAULT_BACKGROUND_TIMEOUT_MS`**（Agent SDK / クラウドセッションのバックグラウンドシェルコマンドの既定時間上限を延長。フォアグラウンドには影響しない）
- **`allowedAdminConsoleOrgUUIDs`（managed settings）**: サインイン後に Enterprise Admin Console 組織の設定を適用。`forceLoginOrgUUID` と違い API キー / トークンも引き続き許可

### 変更

- **組み込み dataviz スキルを更新**: 架空の値から描いたチャートをチャート上で「simulated」と明示、バー末端ラベルを1数値に
- computer use（macOS）を新しい安全性ルールに更新（拒否されるクリックが増え、一部アプリは閲覧のみ）
- **auto モードが Bash / PowerShell コマンドをより多く検査するように**
- `/model` が引退モデルを（使用中のものを除き）除外
- Windows: v2.1.335 の長コマンド / パスヒント / 作業フォルダ修正を Team / Enterprise / API キーにも適用（`disableWindowsBashCommandSplit` でコマンド分割をオフ）
- Claude のドラフトフィードバックを、コストのかからないミスについては提示頻度を下げた

### 改善（抜粋）

- **resume されたターミナルセッション、MCP サーバー多数 / Remote Control オンのセッション、長い `claude -p` / Agent SDK セッション、コンパクション済み会話、`/usage` のメモリ使用改善**
- **大規模リポジトリの Glob 高速化**: `src/**/*.ts` のようにフォルダを名指すパターンはそのフォルダのみ検索
- **WebFetch が無データ時 30 秒で諦めるように**（従来は1分以上）。`CLAUDE_CODE_WEBFETCH_SILENCE_MS` で変更可（0 でオフ）
- `/plugin` が、唯一の選択肢が既定値であるプラグインオプションの Configure を提示しなくなった

---

## v2.1.335 (2026-12-03)

改善7件。**`Interrupt` フックイベントが追加された重要リリース**。

### 新機能

- **`Interrupt` フックイベント**: ターンが中断されたときに発火し、**人 / 他セッション / システムのどれが止めたか**を報告
- **`claude mcp add --web`**: リモート MCP サーバーを claude.ai コネクタとしてターミナルから追加（有料プラン）
- `/model` / `/effort` / `/mcp` / `/advisor` / `/tui` / `/color` の引数に Tab 補完。これらと `/plugin` / `/config` メニューでは、行を矢印で選ばない限り Enter が打った内容を実行
- **click to view**: VS Code 外のフルスクリーン・git リポジトリ・110 列以上の幅で、返信やツール行のファイルパスをクリックして該当行をチャット横に表示
- **クラウドセッションがリポジトリの `.claude/skills` 配下のプラグイン / mods をロード**。**`../` でプラグインフォルダ外へ出るフックはそこで失敗し、シェルコマンドをブロックし得る**
- `/login` から組織のゲートウェイの ID プロバイダ経由サインインを完了（SSH 越し / ディスプレイなしの Linux でも）
- Linux: `/desktop` と `claude --desktop`
- **`/claude-api harness-audit`**: 旧モデル向けに書かれたエージェントハーネスコード（ループ上限、サブエージェント、コンテキスト管理、注入リマインダー、session-start コード）を検出し修正を diff 提案
- **Mods: `session.start` フック内での `on()` 呼び出しをサポート**（fetch / MCP 呼び出しの結果に応じてフックを登録できる）、`session.stop` イベントに `source` / `via` を追加
- `claude plugin list --json` に `requiredByOrganization` を追加
- `/access`（claude.ai アカウントが参加している検証プログラムを表示）
- Windows: **`disableWindowsBashCommandSplit`（managed settings）** — Pro / Max で `true` にすると Bash コマンドを1引数に保つ（コマンドライン照合ツール向け。長いコマンドは失敗し得る。v2.1.319+）

### 変更

- computer use（macOS）を新しい安全性ルールに更新（拒否されるアクション増加、アクセスが減るアプリ増加）
- `/claude-api managed-agents-onboard` の Bug hunter テンプレートを最大同時20エージェントに（Claude Console に合わせ）
- **`/claude-api` スキルを SDK のエラーコード / ストリームエラーで更新**、リトライガイダンスを簡素化、レート制限ヘッダ名と C# 例外クラスを修正
- Enterprise Admin Console 管理組織で「Allow local MCP servers」オフ時、管理者の allowlist が名指ししない限りローカル MCP サーバーを停止
- **computer use の承認が「computer use なしで2時間」（クリップボード / システムショートカットは30分）、承認から常に24時間で失効**
- `ssh.bitbucket.org` を Bitbucket Cloud として扱うように（セッションのソースは bitbucket.org と報告）
- **Read の PDF ページ画像は、呼び出しと待機中の `PostToolUse` フックが走っている間に読むべき**（後からでは読めない）
- `/status` の Telemetry 行が「送信設定内容」を示す表現に（到達は判定できないため）
- `/mcp enable` / `/mcp disable` のサーバー名省略で MCP 画面を開く（全サーバー変更は `all`）

### 改善（抜粋）

- **`/claude-api prompt-audit` 改善**: 広すぎる ask-first ルール、always-delegate 指示、「過去の回答を done とみなす」行を検出し、モデルに必要な stop-early ガイダンスは保持
- **「Autocompact is thrashing」エラーが、CLAUDE.md 等の指示ファイルがコンテキストを最も占めている場合にそれを名指し**
- ホストアプリが切断されたセッションで、アプリのツールが実行不能であることを Claude に伝達（各ツールの再試行をやめる）

---

## v2.1.334 (2026-12-01)

改善34件。

### 新機能

- `/model` のリストが25モデルを超える場合に検索ボックスを追加（名前・モデル ID 照合）
- Windows: Arm マシンで `/desktop` / `claude --desktop`
- `/config` に Auto-compact window 行（`/autocompact` の設定値を確認・変更）
- **Mods: `placement: "full"` と `Client` の `autoFocus`**（フルスクリーンで Esc まで pane がターミナル全体を占有、`Client` が最初からキーを受ける）
- **`modelPricing` に `cacheWrite5m` / `cacheWrite1h` と（Haiku 5.5 向け）`longPrompt`**、ゲートウェイ `pricing.overrides` に `cache_write_5m` / `cache_write_1h` / `long_prompt`（旧キーも有効）
- **`/code-review` のフォルダ階層 REVIEW.md サポート**: ローカルレビューもコミット変更の上位フォルダの REVIEW.md に従う
- Gateway: `claude gateway --config <file> --check config`（起動せず設定ファイルを検証）

### 変更

- **auto-compact の per-model auto 設定が、大半の現行 1M モデルで約 400K に**（`-p` / SDK 実行も対象。段階展開中。サードパーティプロバイダ / テレメトリオフでは既に有効）。`/autocompact` 参照
- **Grep が一部セッションで適用する ignore ファイルを減らした**（従来隠れていたファイルが見えるように）
- **managed `PostToolUse` フック: ツールが rewrite を使えない場合、その旨のエラーが Claude に渡るように**。rewrite を維持するにはツール自身の出力形を返すこと
- `--system-prompt` に `__SYSTEM_PROMPT_DYNAMIC_BOUNDARY__` 行がある場合（Bedrock / Agent Platform / Foundry / ゲートウェイ / 実験的 beta オフ）、境界より上のテキストが独自のキャッシュブレークポイントを持つ
- `/design-sync` がパブリッシュできない理由を説明するように（テレメトリオフでもパブリッシュ可）
- [Claude Code on the web] Git providers 設定（既定オフ。Team / Enterprise Owner が組織にリンク可能な GitHub 組織 / 個人アカウントを制限）、New scheduled task に One-time / Custom（cron）を追加

### 改善（抜粋）

- Claude apps gateway のログ改善、アカウントメールチェック改善（git メールもクライアント ID として拒否）
- クラウドスケジュールタスクへの GitHub イベント追加改善（リクエストのフィールド / イベントを Claude が把握し失敗が減少）
- [VSCode] new look の失敗表示 / working line / agents 表示 / 権限カード / モデルメニューの大幅改善

---

## v2.1.333 (2026-11-30)

改善32件。**mods API が一気に拡張された最重要リリース**（追加 API 数十項目）。

### 新機能（mods 以外）

- **`/code-review` の REVIEW.md サポート**: ローカルレビューがリポジトリ既定ブランチのルート REVIEW.md に従う
- **Claude がワークフローの実行中エージェント1つを停止できるように**（他は継続）
- Gateway: ユーザーの spend limit 到達時の 429 に `error.details.error_code: spend_limit_reached`
- `CLAUDE_CODE_DISABLE_POWERSHELL_PARSER_OVERLAP=1`（遅い PowerShell パーサをリトライ開始前に停止し二重実行を防ぐ）
- 他セッションからの保留メッセージが未回答で失効したときの通知
- **`claude plugin validate` に `Runs` リスト**（プラグイン / マーケットプレイスのファイルが名指すコマンドとサーバー）
- **`/plugin` に Built-in タブ**（組み込みプラグインをグループ別に平易名で列挙。組織設定でオン / オフ固定されているものも表示）

### 新機能（mods API）

- **`$.session.load`**: ターン間に会話の resume / clear / branch / rewind を実行
- **`session.load` イベント**（`/resume` / `/clear` / `/branch` / `/rewind`）を mod が veto 可。`*` / `session.*` フックも受信
- **`session.state` イベント**（busy / waiting / idle）と `$.session.info()` の `state`
- **`$.ui.render`**: 他の mod がラップ / 再スタイル / 置換できるコンポーネントを描画
- **`ui.key` イベント**: プロンプト / pane / プロンプト上のキー入力を受け渡し・取得・編集操作への差し替え
- **`$.ui.toast` に `place` / `key` / `priority`**（通知バーの1行を保持・置換・削除）、`$.ui.open` に `wait`
- **`Ask` render site**（ツールの権限プロンプトの上に説明を描画）と `AskUserQuestion` render props の `tool_use_id`、`Placeholder` render site、`CommandRow`
- **`$.fs.remove` / `$.fs.rename` / `$.fs.copy`、`$.fs.write` のバイト書き込み、`$.fs.stat` の `version` と `ifVersion` による compare-and-set**
- **`$.store` の compare-and-set**（バージョン付き読み取り→`ifVersion` 付き `set` / `delete`）
- **`$.state` に `lasts: "transcript"`**（resume / fork で復帰、rewind に追従、コンパクションを生き残る）。`plugin: "engine"` 配下に read-only の権限モード / ルール / MCP サーバー / ターミナルフォーカス / ロード済みプラグイン
- **`$.tool.register` の traits**（read-only / 並行安全 / 破壊的 / コード実行 / 検索ヒント / when-to-use 行 / 表示タイトル）、`tool.run` 応答の `content` と `isEnd`
- **`$.http.stream`**（応答ボディの逐次読み取り）、`$.http.fetch` の `{ base64 }` ボディ・`timeoutMs`（最大10分）・`redirect: "manual"`
- **`$.process` の `terminal` / `sandbox` オプション**、`$.session.waitUntil`（`claude -p` / SDK 実行が終了時に最大30秒待つ）
- **`$.model.complete` の `schema` / `thinking`**（JSON 応答・extended thinking。結果に応答モデル名）
- **`$.session.append` の `name` / `data`**（`$.session.messages({ name })` で読み戻し）、`$.session.messages({ id })` で別の保存済みセッションや最終コンパクション以降の行を読む
- **mod から OpenTelemetry collector へ独自レコード送信**（`claude_code.plugin_event`）
- **`$.prompt.submit` の `consent` / `next.origin.isByPerson` / `wait: false`**、`$.session.usage()` と `session.measure` の `promptCache`、`$.command.register` 等の戻り値に `dispose()`
- `session.end` が Claude Code の自己再起動時（`/tui` 等）と、新 reason `unload`（mod のプラグインがオフ / アンインストール）で発火
- [VSCode] **`claudeCode.newLook` 設定**（パネルの新しい見た目。リロードで適用）、他セッションからの保留メッセージ用 Deny / Deliver / Always deliver ボタン

### 変更

- **SDK セッションが、ホスト消失かつサブエージェント不在でバックグラウンドコマンド / monitor / wakeup を終了**（`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` でオプトアウト。stream-json に `keep_alive` 行が追加）
- **`--allowedTools` / `--tools` を複数値として渡すと起動が停止**。`--allowedTools "Read,Edit,Write"` のように1値にまとめること
- **コンパクション後、アップロードファイル / ダウンロード / 保存済みツール結果が再添付されなくなった**（Claude は必要時に再読み取り）
- Code Mode が OpenTelemetry トレーシング有効セッションでも使用可能に（コードが行う各ツール呼び出しが独自のスパンを持つ）
- macOS: Claude の `find` / `grep`、デスクトップアプリ Code タブの Grep / Glob が、上位から検索する際 `~/Library/Containers` / `~/Library/Group Containers` をスキップ
- **組み込みプラグイン化の進行**: ターミナルのプログレスバー / タブのビジーステータス / `/radio` / spinner tips / タブタイトルのビジーマークが `/plugin` でオフにできる組み込みプラグインへ。`/stickers` / `/radio` / 同梱 spinner tips / example prompts / タブタイトルのマークは**対応する組み込みプラグインの実行が必要**（`spinnerTipsOverride` / `spinnerVerbs` は従来どおり有効）
- **`/compact` の出力が door `compaction` で `session.append` に届くように**（door `command` で `/compact` 出力を照合する mod は破壊的変更）
- `prompt.attachment` フックの rewrite / 除外を resume 時に再確認せず再利用（新しい mod がフックするか `$.ui.invalidate('prompt.attachment')` 呼び出し時を除く）

### 改善（抜粋）

- **mods ロード時のパフォーマンス改善**（matcher が一致しないフックが呼び出し / 行 / リクエストを遅くしない、タイピングも同様）
- 多数フック設定の長いセッションでの入力応答性改善
- 大規模 git リポジトリでの Bash edit diff 待機時間改善（8回失敗でそのセッションでは試行停止）
- **Artifact ツールのアセットアップロード上限 20 MiB → 32 MiB**
- `claude plugin validate` が `ui.key` フックでプロンプト内 Enter を取り得る mod を列挙

---

## v2.1.332 (2026-11-25)

改善19件。**`PreSkillShellCommand` フックと MCP サーバー由来スキル（beta）が追加された重要リリース**。

### 新機能

- **MCP サーバー由来のスキル（beta）**: `/` メニューに **`server:skill`** 形式で表示（他のスキルの名前は不変）
- **`PreSkillShellCommand` フックイベント**: スキル / コマンドのインライン shell コマンドをロード時に拒否できる。**v2.1.331 以前では設定ファイルにこのイベントを書くと起動時にダイアログが出る**ため、導入は全端末の更新後に行うこと
- 他セッションからの保留メッセージのプロンプトに「Always deliver」
- flag されたメッセージでセッションが別モデルになっている間、`/model` で選ぶまで残るフッター行
- OpenTelemetry の `assistant_response` イベント（SendUserMessage / Cowork のメッセージツール経由のテキスト。応答ログ有効時）
- セッションの一部が保存できなかったときの VS Code / Desktop Code タブ警告（`/compact` での保存方法を提示）
- claude.ai アカウントサインイン時、起動ヘッダのモデル名横に Cyber Verification Program のアクセス tier

### 変更

- computer use（macOS）を新しい安全性ルールに更新（一部アクションが拒否され、タイピングが遅くなり得る）
- Bedrock Mantle / Agent Platform / Foundry で Sonnet 5 / 5.5 に移ったターミナル / VS Code セッションは、モード未設定なら auto モードで開始（`disableAutoMode: "disable"` で停止）
- **Agent Platform / Foundry の `sonnet` エイリアスが Sonnet 5.5、Foundry の `opus` が Opus 5.5 へ**（Bedrock の `sonnet` は Sonnet 4.5 のまま）
- **Microsoft Foundry の既定モデルが Sonnet 5.5 へ**（`claude-sonnet-5-5` をデプロイするか `ANTHROPIC_DEFAULT_SONNET_MODEL` を指定）
- `--model default` / Default 選択が、そのモデルが使えない場合エラーで止まらず旧モデルへ移行（auto モードでは auto モードが受け入れるモデルのみ）
- Claude apps gateway の組み込みモデルリストで Sonnet 5.5 が Sonnet 4.5 を置換
- **SDK / `claude -p` のターン中メッセージが、フィーチャーフラグ未取得環境（クラウド / テレメトリオフ）で Opus 4.8 以降ユーザー発として扱われる**。中継テキストは `isSynthetic: true` を付けること
- **computer use オンの Mac では `computer-use` が予約スキル名に**（同名の自作スキル / コマンドはロードされず、起動時に改名を促す通知）
- **デスクトップ Code タブセッションの既定 OpenTelemetry `service.name` が `claude-code-desktop` へ**（`claude-code` を前提としたフィルタは要修正。`OTEL_SERVICE_NAME` で旧名維持可）
- OpenTelemetry の `tool_input` が SendUserMessage / Cowork メッセージツール経由テキストの長さのみ表示（応答ログ有効時を除く。`OTEL_LOG_ASSISTANT_RESPONSES=1`）
- Self-hosted runner: **`CLAUDE_CODE_OAUTH_TOKEN` のプレフィックスが `oat02-` でも終わり得る**（`oat01-` を照合するプロキシルール / ログスクラバは要修正。値全体をマスクすること）
- **`/schedule` / 権限プロンプト / `/loop` のクラウド提示が「routine」「cloud schedule」ではなく「cloud scheduled task」と表記**（`/routines` は引き続き有効）
- `awsCredentialExport` が無限待機せず10分でタイムアウト

### 改善（抜粋）

- computer use のセットアップ改善（Screen Recording 権限プロンプトから Claude Code を再起動してチャット再開可）、使用前のコンテキスト消費を削減
- **`/permissions` が次回起動時にスキップされるルール（ツール名なしの `rm -rf` 等）を理由付きで拒否**
- Code Mode の resume で「以前のスクリプト変数は失われている」ことを Claude に事前通知。worktree 変更の破棄前確認、artifact はパブリッシュ前にファイルを読む / 既存 artifact を更新するよう改善
- 長い会話のプロキシ / ゲートウェイ配下でのリカバリ改善（全メッセージと `/compact` が 413 で失敗していた問題）
- Windows: 6 コア以上のマシンでローカルフォルダの Glob 高速化（並列走査）

---

## v2.1.331 (2026-11-23)

改善18件。

### 新機能

- **Code Mode を Amazon Bedrock / Google Cloud Agent Platform / Microsoft Foundry / Claude Platform on AWS のターミナルセッションでサポート**
- Claude apps gateway に `oidc.groups_jsonpath`（オブジェクトリストの一致エントリからグループを読む。RFC 9535 の小サブセット）
- **`claude doctor` に API 接続性セクション**（API 到達可否を HTTP ステータス / エラー付きで報告、未テスト時は理由を表示）
- `CLAUDE_CODE_DISABLE_RESPONSE_COMPRESSION`（圧縮応答を切るプロキシ配下で非圧縮応答を要求。self-hosted runner / Remote Control では非推奨）
- `claude_code.llm_request` トレーススパンに `gen_ai.usage.*` / `gen_ai.response.model` / `gen_ai.operation.name`（`gen_ai.usage.input_tokens` はプロンプトキャッシュトークンを含む）
- **プラグインマニフェストに `optionalDependencies`**（列挙元プラグインと一緒にインストールされ、個別に無効化 / アンインストール可能なプラグイン）
- [VSCode] ノートブックセル menu の「Add Cell to Chat」、エラー / 警告 / 失敗テストへの「Fix with Claude Code」quick fix、Source Control 変更ファイルの「Add to Chat」、マージコンフリクトの「Resolve Merge Conflicts」

### 変更

- `/ide` の auto-connect 停止確認、サブエージェント view での `/clear` / `/compact` / `/rewind` 確認が Yes を先頭に（開始位置は No のままなので Down→Enter が No に）
- **`PermissionDenied` フックの `retry: true` の意味を変更**: 拒否された呼び出しを再実行するのは**その呼び出しを依頼した場合のみ**
- **2026-11-30 以降のリリースで、managed `extraKnownMarketplaces` のプラグインマーケットプレイスが既定で自動更新される予定**（個別オプトアウトは該当エントリに `"autoUpdate": false`）
- Windows: レジストリの managed settings での起動変更（**`HKLM` ポリシーが `managed-settings.json` より優先**し、不正値で起動が止まり得る。アップグレード前に確認）
- [VSCode] 提案 diff の保存は、提案側（右）でクリック / タイプした後のみ承認。`allowManagedPermissionRulesOnly` 設定時、allow ルールを提示するはずの権限カードは Yes / No のみ表示（キー 2 は No）

### 改善（抜粋）

- スクリーンリーダーモードのタイピング速度改善（特に長いセッション）
- **起動時間改善**: 直後に開始したセッションがモデルリスト取得を待たない、`.claude/settings.local.json` のない git 外セッションが git を待たない
- プラグイン自動更新通知が、依存として新規インストールするプラグインを更新分と分けて表示
- Code Mode のツール検索で MCP ツール説明をより多く（上限 / 形式 / 既定値付きで）表示
- Claude の artifact 一覧で Web ページをマーク（Claude Docs コネクタで開こうとしにくくなった）

---

## v2.1.330 (2026-11-20)

改善14件・バグ修正98件を含む大規模リリース。

### 新機能

- **Enterprise Admin Console 管理組織へのサインイン**: `claude auth login` 後に組織の設定を適用し、組織のクラウドプロバイダ / ゲートウェイを使用
- **easel（組み込み mod）**: 依頼時と MCP メトリクス結果の下にチャートを描画。Pro / Max と一部の Team / Enterprise、macOS / Linux。自動チャートは `/config` でオフ
- `CLAUDE_CODE_FULL_SIGN_IN_LINK=1`: 短縮サインインリンクでエラーが出る場合やスクリプトが URL から値を読む場合にフルリンクを表示
- `claude plugin install --json` の結果に `commandPrinted` / `commandFailed` を追加
- Self-hosted runner: `--start-dir` / `SELF_HOSTED_RUNNER_START_DIR`（リポジトリ内の指定フォルダで作業開始。settings / hooks のロードは従来どおり）、orchestrator メトリクス2種追加ほか
- [VSCode] `/fork`（最後の返信後からの会話フォーク）、`/workflows`（実行中ワークフローのエージェントマップ）、`escapeStopsClaude` / `pinPrompt` / `contextUsageThreshold` 設定

### 変更

- **2.1.329 の `max_tokens` 上限超過時自動リトライ削除を撤回**（リトライ復活）
- **定期スケジュールタスクと `/loop` がセッション継続中は 7 日→30 日実行**（終了時に通知。本リリース以前作成のタスクは 7 日のまま）
- **ルート / ホーム / トップレベルフォルダ / 作業フォルダ宛のより多くの `rm` コマンドが承認要求に**（誰も答えられない場では拒否）
- **`deniedMcpServers` の name エントリは名指しの claude.ai コネクタのみ隠す**（同一 URL の他コネクタは隠さない。全部ブロックするには正確な URL を deny）
- `claude --teleport` が一部セットアップでブランチ切替の git コマンドを実行せず表示に（`-p` では切替まで exit 1）
- **認識されないモデル名に "sonnet" / "haiku" を含む場合も短いシステムプロンプトを使用**（他の未認識名と同様。`CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT=0` で全モデルにフルプロンプト）
- **`model` 設定を持つスキル（`context: fork` 以外)の実行でも、サブエージェント・フォーク・コンパクション・`/recap` はセッションのモデルのまま**
- サブエージェントのモデルフォールバックが引き継がれる（モデル未指定のエージェントとその後のフォークはフォールバックで実行、起動されたエージェントは同じ Bedrock リージョンを使用）
- prompt フックの `model` フィールドがモデルエイリアス（`haiku` / `sonnet` 等）を受理
- サードパーティゲートウェイ配下ターミナルセッションのサブエージェント進捗サマリを短いノートから生成（トークン大幅削減）
- Self-hosted runner: `spawn-runner` フックの並行実行（`--hook-concurrency`、既定4）、Bash の不要なファイル diff スキップ（`bashEditDiffEnabled` で全 diff 復活）、checkout フック exit 108 で他 runner を試さず即停止

### 改善（抜粋・14件）

- claude.ai サインインリンクの大幅短縮
- Windows: ローカルパスの Grep / Glob 高速化（ripgrep ごとのコンソールホスト起動を廃止）
- ファイル diff の高速化
- `/config` 検索の改善（前方一致優先、"effort"→Model、"dark"/"light"→Theme）
- `/resume`: 画面を開いただけのセッションを一覧から除外
- Code Mode: 画像 / PDF の読み方を Claude に指示、Esc 後の表示改善、大量ツール呼び出し後のフリーズ軽減

### バグ修正（抜粋・98件）

- **`ExitWorktree` / worktree 終了ダイアログが別の実行中セッションの worktree を削除し得た**
- **複数の Claude Code プロセスが同時保存すると user settings の変更が失われた**
- **WebFetch が一部ページで数分フリーズ・空結果を返した**
- **非常に長い会話のコンパクション直後に数分フリーズした**
- **API が拒否する入力スキーマの MCP ツール多数で「JSON schema is invalid」ターン失敗・セッションファイル数 MB 肥大**
- `/rewind` が直前ターンでファイルを変更した場合に古い版を復元し得た（キュー済みプロンプト / スタックされたスキルの同時実行時）
- サブエージェント宣言の MCP サーバーが、他のサブエージェントやセッションが使用中でも 1 つの終了でシャットダウンされた
- `--continue` / `--resume` が最後の保存メッセージのタイムスタンプ不正で空セッションを開く / 失敗する問題
- claude.ai コネクタが同一サーバー URL を共有すると別名コネクタが脱落した
- 複数 `claude plugin` コマンド同時実行でインストール済み一覧からプラグインが消えた / タスクの依存関係・メタデータが同時更新で失われた
- SessionStart フックが書いた環境変数が `claude -p --continue` で失われた
- `/mcp` でプラグインサーバーが built-in と表示された（「Plugin MCPs」に分類、サーバーページにプラグイン名表示）
- Grep が複数行モードなしの改行入りパターンで「no matches」を返した（パターン拒否を報告するように）
- 読み終えた Monitor が終了まで旧会話をメモリに保持した
- [VSCode] 多数（コードブロックコピーの末尾改行で貼り付け時実行、Enter 長押しでの誤送信、Cmd+A/C/V/X/Z 不能ほか）

---

## v2.1.329 (2026-11-19)

改善10件・バグ修正91件を含む大規模リリース（詳細は上記 2026-11-21 巡回要約を参照）。

### 主な変更

- **`/code-review` ターゲット無指定時はブランチ全体をデフォルトブランチと比較**（従来の「現在の diff」から変更）
- **スケジュールタスクの保存仕様変更**: 新しいサインイン済みセッションでは旧バージョン保存タスクの多くが要再登録。「Exit and stop tasks」がスケジュールタスクも終了
- **Code Mode**: エラーになった PreToolUse フックが既定で拒否しなくなり `onFailure: "block"` で制御 / テレメトリ等オフでも起動 / OTel 併用可
- auto モードの `git status` 実行頻度削減
- `/tasks` 拡充（スケジュールタスク・`/loop` wakeup・goal・フォークを一覧）
- Stop / SubagentStop フックの `background_tasks` で Monitor が `monitor` として列挙
- 2.1.326 の `max_tokens` 自動リトライ撤回（2.1.330 で再撤回＝復活）
- `enforceAnthropicSignIn`（managed settings キー）はこのバージョンから有効

---

## v2.1.328 (2026-11-19)

改善19件・バグ修正91件を含む大規模リリース。

### 新機能

- **サードパーティプロバイダの auto モード**: Bedrock / Google Cloud Agent Platform / Microsoft Foundry / Claude apps gateway の Opus 4.6・Sonnet 4.6 に auto モード追加。モード未設定の対話セッションは auto で開始。plan mode / Bash プロンプトも auto を使用・提案（`disableAutoMode` で両方オフ）
- **`mcp_tool` フックの `onFailure: "block"`**: command / HTTP フックと同様、フック呼び出しが失敗したらアクションをブロックできるように
- 権限プロンプトをスキップするセッションからのメッセージがクラウドセッションに保留・破棄され得る場合の警告
- `/status`・`claude doctor` に OpenTelemetry エクスポータのエンドポイント未設定（データ消失見込み）の通知
- `CLAUDE_CODE_DISABLE_DEFERRED_TOOL_RESUME`: ホストが `claude -p --resume` / `--continue` によるフック保留ツール呼び出しの実行を停止できる
- Claude Code 組込アプリがポリシープラグインの `allowManagedModsOnly` を有効化可能に（管理者の managed settings が優先）
- Claude apps gateway: ポリシーの `maxEffortLevel` が不正な effort レベルのとき起動時警告
- Self-hosted runner: `--repository-folder`（`--capacity 1` でリポジトリ用フォルダを名指し）/ `--hook-label`（`spawn-runner` フックへのセッションラベル）/ `claude --environment --metadata key=value` / orchestrator メトリクス2種追加ほか

### 変更

- **`/code-review` のレビュー方針変更**: ほとんどのモデルでバグと CLAUDE.md 違反のみ報告（reuse / simplification / efficiency のクリーンアップは `/simplify` へ）。指摘に Important / Pre-existing / Nit の重要度、サマリ末尾に修正案。クリーン時は「Code review found no issues.」
- **Code Mode が UserPromptSubmit フック（managed 含む）をスクリプト出力に実行しなくなった**（出力のリダクションは PostToolUse の `updatedToolOutput` で）
- `deniedMcpServers` の `claude.ai <name>` 形式がクラウド / self-hosted runner セッションのコネクタにも適用
- **managed `PostToolUse` フックが実行前に拒否された呼び出しで発火しなくなった**（ログ・書き換え・ブロック・停止なし。`PostToolBatch` にはほぼ届くが refused マークなし）
- `/bug` が送信前に Yes / No 確認（Enter 連打での誤送信防止）
- `CLAUDE_CODE_FORK_SUBAGENT=0` 時のサブエージェント待機挙動の整理（`claude -p` / SDK / desktop / VS Code で自前のサブエージェントを既定で待機。10分待機上限は `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` で延長）
- **PermissionRequest フックが sandbox 除外コマンドに書き換えたシェルコマンドはサンドボックス外で実行**
- サンドボックス起動不能時の報告方法変更: 次の sandboxed Bash コマンドが拒否され「セッション中サンドボックスはオフ」と通知（`sandbox.failIfUnavailable` 設定時を除く）
- `/list-agents` の一覧表示はユーザーのみに（Claude は必要時に自分でセッションを列挙）
- Self-hosted runner: settings がツール名で GitHub ツールをガードする場合、built-in `gh api` は既定オフ（`--use-anthropic-gh true` でオン）

### 改善（抜粋・19件）

- 大規模セッションのレジューム時間・メモリ使用の改善
- Code Mode: auto / bypass モードのスクリプト後 0.75 秒ポーズ削除、MCP サーバー接続中・一覧変化の通知、短いツール説明でトークン削減、実行中コマンドと出力の表示、失敗時に実行中だったツール呼び出しの通知、無変更 Edit でスクリプトが止まらない、dev サーバーはバックグラウンドタスク推奨の指示
- 複数 in-process teammates の同時起動で「Lock file is already being held」失敗が大幅減
- computer use 承認ダイアログにアプリごとのアクセスレベル表示
- `claude -p` で他セッションからのメッセージ保留・破棄を stderr に通知

### バグ修正（抜粋・91件）

- **zsh で `=` で始まる語（`echo ====`・`[ a == b ]` 等）の Bash コマンドが「not found」で停止**
- **自動コンパクションが `/compact` と異なりセッション開始時の古いシステムプロンプトを再利用していた**
- スケジュールタスクファイルが読めないときの保存が他のタスクを消す / タイポのあるタスクが次の保存で削除される
- スピナー・サブエージェントのトークンカウント二重計上・未ストリーム分の欠落
- `anyOf` / `oneOf` / `allOf` 始まりの入力スキーマを持つ MCP ツールの消失（サードパーティプロバイダ / テレメトリオフ時）
- Code Mode 多数（権限プロンプト10分でスクリプト停止 / 接続済みサーバー呼び出し失敗 / `{` 始まり・`await`+`return` スクリプト拒否 / read-only サブエージェントへの `write()`/`edit()` 提供等）
- Remote Control / クラウドセッションの多数修正（rewind + `/clear` 後のレジューム / ドロップしたストリーム再試行後のツール呼び出し喪失等）
- Self-hosted runner 多数（プロキシの HTTP 200 空ボディ応答で全セッション停止 / 一時ディスクエラー後の kept clone のオブジェクト削除等）

---

## v2.1.327 (2026-11-17)

改善26件・バグ修正100件を含む品質リリース。

### 新機能

- `claude mcp add-json <name> -`: サーバーの JSON を stdin から読み込み（トークンをコマンドラインに残さない。Claude Code セッション内では利用不可）
- `/status` に壊れた agent / skill / command / output style ファイル、keybinding エラー、利用不可 sandbox、無視された権限設定、マッチしないフックマッチャの一覧を表示
- `/config` に他の設定が行をオーバーライドしている旨の注記
- `/install-github-app` がリポジトリを変更する前に確認を表示
- `attributionProject` 設定でセッションの billing group に名前を付与（`admin.billing_group_tag` を設定する Claude apps gateway 向け）
- gateway hint ヘッダに `x-claude-code-managed-settings-checksum` 追加（`CLAUDE_CODE_GATEWAY_HINT_HEADERS=1` 時）
- `/tui classic`: 非フルスクリーンレンダラの新名称（`/tui default` も継続）
- [VSCode] Explorer 右クリックに「Claude Code: Add to Chat」（選択ファイル / フォルダを @-mention）

### 変更（権限・サンドボックス硬化）

- **一部シンボリックリンクをパスチェックが拒否**。「作業ディレクトリ内」の判定が変更され一部パスが確認要求に
- **`permissions.blockReadsOutsideWorkingDirectories` の強化**: bypass / auto モードでもより多くの Bash コマンドを確認（auto では一部拒否）。Read / Edit deny ルール該当パスを名指しする Bash コマンドの拒否拡大（従来は確認）
- **auto モードが `Bash(pnpm dlx *)` 等の任意パッケージ実行系 allow ルールとそのパス・バージョン形（`/usr/bin/npm run:*`）も無視**（安全チェックが判定）
- 変数展開で非常に長いテキストになる Bash コマンドは拒否（短い値かファイルを使うようメッセージ）
- PowerShell ツールはルール名指しでももう1段確認（無人なら whole-tool ルール / auto / bypass がない限り拒否）
- **`ExitWorktree` が未保存作業を持ち得る worktree の削除前に確認**（don't-ask モード・無人では allow ルール / auto / bypass がない限り拒否）
- **兄弟のメッセージで再開されたサブエージェントはセッションの権限設定に従う**（確認が発生し得る。無人では拒否され得る）
- auto モードの classifier フォールバック課金について、今後のリリースで削除する旨の予告を表示（チェック対象アクションは確認要求または拒否に）
- Claude in Chrome が一部クレデンシャルファイルのアップロードを拒否
- 矢印キーが権限プロンプトで No で停止（ラップアラウンド廃止）。最後の選択肢より大きい数字は No へ

### 変更（その他）

- `claude mcp add --scope project` が、`.mcp.json` が `mcpServers` キーなしでトップレベルにサーバーを列挙している場合に上書きせず停止
- MCP サーバーログは elicitation リクエスト / フック応答の mode・action・フィールド名のみ記録（中身は記録しない）
- **Code Mode がツール呼び出しをフックする mod インストール時も起動拒否しない**（managed settings でのオフは継続可）
- モデル未指定サブエージェントは `/model` 後の再開でも開始時モデルを維持
- モデル初回のサブエージェントは Anthropic からのモデル設定を最大1.5秒（`claude -p` は10秒）待機
- Bedrock / Vertex / Foundry のターミナルセッションのサブエージェント進捗サマリを短いノートから生成（トークン大幅削減）
- `claude plugin eval` がプラグインの permission フックより deny ルールを優先維持し、フックが通した呼び出しをフラグ
- Anthropic ホストのクラウドセッションはリポジトリの flag / プラグイン配信設定をより無視（`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` は最大でも `DISABLE_TELEMETRY` 扱い）
- 非対話（`-p`）モードは最初のリクエスト前の git コマンド実行を削減

### 改善（抜粋・26件）

- **セッション最初の Bash コマンド高速化**: 承認前にシェル起動ファイルを先行実行（拒否されても実行）。`CLAUDE_CODE_DISABLE_SHELL_HEAD_START=1` でオフ
- 新しめのモデル・PowerShell でのコミット時、シークレットを含みそうなファイルをコミットしないよう Claude に指示
- 未認識モデルで 32,000 出力トークンでカットされた応答は 128,000 上限で継続
- 出力トークン上限に2回達したサブエージェント応答は、完全な形か「部分的」と明示して返る
- トランスクリプト検索が編集・書き込みファイル内のテキストもヒット
- コンパクション後にエージェント出力ファイルを読めない場合、`SendMessage` で尋ねるようリマインド
- [VSCode] `rg` があれば大規模ワークスペースの @-mention ファイル検索が高速化

### バグ修正（抜粋・100件）

- **出力トークン上限カット直後のコンパクションがそのツール呼び出しと結果を失う問題**
- **`--agents` で渡したエージェントがプラグインの（再）ロードで消える問題**＋ resume ピッカーからの再開でプラグインのエージェントが落ちる問題
- **コンパクション後、プロジェクト外の既読全文ファイルへの Edit が「File has not been read yet」で拒否される問題**
- **異モデルの in-process teammates が lead のコンテキスト上限・モデルでコンパクションする問題**（自モデルの上限・レートを使用）
- **Remote Control worktree モードのサーバー停止が実行中セッションの git-ignored ファイル（`.env` 等）を削除する問題**
- `claude mcp add` / `remove`（project スコープ）が `.mcp.json` の他のトップレベルキー（`$schema` 等）を削除する問題
- `/export` が既存ファイルを確認なしで上書きする問題
- Grep の `head_limit` + `offset` ページングで結果が重複・欠落する問題（ファイルパスでソート）
- headless セッションがプロセス kill 後の同一 UUID 再送でメッセージを失う問題
- 長時間 WebFetch URL・大量未閉タグのコンパクション応答のストール（WebFetch は 2,000 文字超 URL を事前拒否）
- メッセージ中の数千個の @ mention によるストール（先頭100件のみファイル解決）
- リモート MCP サーバーが長時間障害（VPN 切断等）後も切断のままになる問題（約1日バックグラウンド再試行）

### ドキュメント改訂（2026-11-19 巡回で検出）

- **mods API: `$.agent` に `call` / `limits` 追加**（v2.1.326+。specs/claude/skills-and-commands.md に反映）
- **mod コマンドの `{ text, isTextDisplayOnly: true }`**（v2.1.326+）: `next` を呼ばないフックから返し `immediate` を付けない登録で、コマンドのテキストを Claude に読ませず表示のみにできる
- HTTP フック allowlist（`allowedHttpHookUrls` / `httpHookAllowedEnvVars`）の managed settings 適用方法変更の明文化（specs/claude/hooks.md に反映）
- settings-reference: `requiredVersionRange` の上限は native / npm インストールに適用。Desktop アプリ同梱の Claude Code は上限を超え得る（Code タブのローカルセッションが起動しなくなる。macOS / Windows は Desktop の自動更新をオフに）
- sub-agents: `memory` フィールドの説明がコードベースパターン中心から「ユーザーの好み・訂正・プロジェクト決定」中心に改訂
- tools-reference: 作業ディレクトリ外でもプロンプトされない例外として「Claude Code 自身が必要とするファイル」を明記

## v2.1.326 (2026-11-16)

改善59件・バグ修正233件を含む大規模な品質・堅牢化リリース。

### 新機能

- **Code Mode と agent teams の併用対応**: teams 有効時も Code Mode をオンにできる（既にオンならチーム有効セッションは Code Mode で開始。チームメイトは in-process 表示モードで Code Mode 実行、split pane は Code Mode なしで開始）
- `--allowedTools` / `--disallowedTools` / `--tools` に完全なルールに見えない値があると起動時に警告
- セッション中に管理者が `managed-mcp.json` を追加した際、MCP サーバーがロードされなくなる理由を表示（適用は次回チェック時。完全適用には再起動）
- `/status` に、プロバイダや `DISABLE_TELEMETRY` 等の環境変数が機能をオフにしている旨を表示する行を追加
- `/plugin` / `claude plugin list` に、malformed な `plugin.json` フィールド（`author` / `homepage` 等)が無視された旨の注記
- Ctrl+O で非表示の起動時通知を表示
- `OTEL_RESOURCE_INCLUDE_HOST`: OTel リソース属性に `host.name` / `host.id` を追加（既定オフ）
- mod の `Box` に `overflowX="scroll"`、`Text` に `maxLines` / `wrap="clip"`
- [VSCode] `claudeCode.promptSuggestions` 設定でプロンプトサジェストをオフに

### 変更（権限・サンドボックス硬化）

- **auto モードが従来実行していた一部シェルコマンドを停止**。macOS では従来実行されていた一部 Bash コマンドが確認要求または拒否に
- **フックの `"decision": "block"` がより多くのケースで維持**: 常に block を出力するフックは従来素通りだった呼び出しもブロックし始める
- **sandboxed コマンドが機微なホームフォルダへ既定で書き込み不可に**（macOS / Linux / WSL。`sandbox.filesystem.allowWrite`〔user / managed settings〕で個別許可）＋ Bash サンドボックスがセッション中 `/sandbox` / `/cd` まで状態を保持（Bash が先に確認する場合あり）＋ `.git` フォルダ内の想定外エントリをコマンド後に退避
- **ファイルツールが Claude Code のサインインファイル（`.credentials.json` 等）への書き込みを拒否**。Bash 権限チェックも到達前により多く確認
- 一部の `cp` / `mv` コマンドが確認要求に。bypassPermissions モードでも一部ツール呼び出しが確認要求（無人環境では拒否）に
- 権限チェックを完了できない非常に長い値を持つコマンドは確認要求（deny ルール該当の可能性・無人なら拒否）
- **auto モードがプログラム名なし・`$HOME` 始まり等のワイルドカード shell allow ルールを無視**（安全チェックが判定）。Windows バックスラッシュパスのワイルドカード allow も判定対象に（exact ルールは維持。`.\` 始まりは復旧予定）
- **worktree 隔離サブエージェントが、共有ブランチを書き換え得る git コマンドを全リポジトリで拒否**（セッション本体は対象外）
- **`ExitWorktree` がバックグラウンドサブエージェント / シェルコマンド実行中の worktree 削除を拒否**（`discard_changes` 指定時を除く）
- PowerShell ツールの確認対象拡大（bypassPermissions でも一部確認・一部拒否。malformed コマンドは拒否。built-in と同名の関数定義は改名要求）
- 権限フック / SDK ホストが承認時に書き換えたコマンドは、元がサンドボックス済みチェックならサンドボックス内に留まる（`dangerouslyDisableSandbox: true` で解除可）
- サンドボックス有効時の `/rewind` は一部ファイルを触らずスキップとして報告
- 環境変数を設定する行の一部は auto-allow オフ時に確認要求（無人実行では拒否され得る）

### 変更（モード・設定・プラグイン）

- **モード未設定のターミナル / VS Code セッションは組織ポリシー未ロード時に Manual でなく auto モードで開始**。HIPAA 構成（Claude Code + Cowork）組織も auto 既定（`disableAutoMode` でオフ）。設定ロード後は server-managed `defaultMode` を採用
- **malformed な `plugin.json` 表示フィールドで拒否されていた有効プラグインがロードされるように**（フック・MCP サーバー込み。管理者はデプロイ済みプラグインの確認を推奨）
- プラグインアンインストールが MCP バンドル（`.mcpb` / `.dxt`）展開ファイルも削除（他プラグインが同バンドル使用時を除く)
- 一部 worktree セッションはプラグイン設定の一部をスキップ（通知あり）
- **plan mode の自動コンパクションが応答モデルを使用**（`opusplan` なら Opus = コスト増の可能性）
- HTTP フックが `headers` 設定の `Content-Length` / `Transfer-Encoding` を無視。`allowedHttpHookUrls` / `httpHookAllowedEnvVars` の managed settings への適用方法変更
- `claude mcp serve` が `sandbox.excludedCommands` を無視
- `--add-dir` / `/add-dir` が未信頼フォルダに信頼プロンプトを表示（`claude --bg` は拒否）
- 別マシンのセッションへのメッセージ送信は、保存済み claude.ai ログイン以外（API キー / トークン / プロファイル等）では拒否
- 自動コンパクションの改善: `/compact` 後最初のメッセージの応答時間改善等
- Self-hosted runner: Linux / macOS で `gh` なし時に built-in `gh api` を Anthropic 経由で既定提供（GitHub サインインを付加。`--use-anthropic-gh false` でオフ）
- `/claude-api` スキルが Managed Agents でのエージェント構築を既定に
- 初回セットアップのテーマ既定が Dark →「Auto (match terminal)」に

### 改善・修正（抜粋）

- **`/update-config` のコンテキスト使用が約 93,000 → 13,000 トークンに削減**
- PreToolUse フックの `updatedInput` が複数フック回答時もより多くのケースで適用。exit 127 時は「チェック未実行の可能性」を明示。フックの失敗 / ブロック / タイムアウトをトランスクリプトで色分け表示（失敗=赤・停止=黄・理由表示）
- 長セッションでの入力・ストリーミング・リサイズ応答性改善、アイドル時 CPU 削減、20+ サブエージェント実行時の CPU 改善
- 修正: `find -delete` / `cat a > b` / `sort -o` 等の削除・上書きコマンドが「検索 / 読み取り」として要約されていた問題、managed settings の PreToolUse フック拒否時に OTel `tool_decision` イベントが残らない問題、Code Mode で mod が `$.tool.call` 経由で Bash / Read 等を使えない問題、並列 MCP ツール呼び出しの結果取り違え（同一ミリ秒着信時）、tool search の同名別サーバーツール誤ロード、resumed セッションのクラッシュ後ターン喪失・メモリ不足時の履歴喪失、compaction が要約でなく返信を生成する問題（Bedrock / Vertex / Foundry / テレメトリオフ）等 233 件

## v2.1.325 (2026-11-13)

### 新機能

- [VSCode] **プロンプトサジェスト**: ターミナルと同様の次プロンプト提案を表示（Tab で受諾）。`promptSuggestionEnabled: false` で無効化
- [VSCode] API キーを作成しない Console サインイン
- [VSCode] SSH / WSL / コンテナウィンドウで MCP サーバーサインイン時にリダイレクト URL を貼り付ける欄を追加
- sandboxed な `git checkout` / `git stash` / autostash pull が `.claude` 等の保護ファイルを更新できない場合、Claude にその旨を通知

### 変更

- **sandboxed Bash コマンドが既定で通常の権限フローに従うように**: 従来のプロンプトなし実行を維持するには `sandbox.autoAllowBashIfSandboxed: true`。managed settings でサンドボックスを有効化する組織は最上位 managed ソースに同キーを設定
- **read-only git コマンドも信頼外リポジトリでは確認を要求**: プロジェクト外・未信頼のリポジトリが対象。プロンプトなしで実行するには `--add-dir` で名指し（`additionalDirectories` 設定では不可）
- **スケジュールタスク / `/loop` が `allowed-tools` やフックを宣言するスキルの実行前に確認を要求**: 無人実行には `Skill(name)` を `permissions.allow` に追加
- **`pluginDigests` は非推奨・無視**: managed settings が `prependPlugins` / `appendPlugins` で宣言・有効化・列挙するリモートマーケットプレイスのプラグインは組織のものとして扱われる
- **ネストスキルのロード変更**: `--plugin-dir` プラグイン内の `.claude/skills` は上位ディレクトリから開始したセッションではロードされない（プラグインフォルダ内で起動する）
- 「Always allow」（Desktop / IDE / SDK ホスト）: ルール保存がそのコマンドを再許可する場合のみルール単独を提示（ルール頼みのスケジュールタスクは待機しうる）
- サンドボックスが追加ディレクトリの `.claude` settings / skills / agents / commands / hooks への sandboxed 書き込みを拒否（起動フォルダと同様）
- worktree 分離: 分離 worktree セッション / エージェントは `git bisect run`・`git maintenance register|start`・`scalar` のセットアップコマンドを拒否
- プラグイン MCP バンドル（`.mcpb` / `.dxt`）は plugins ディレクトリ配下に展開（読み取り専用プラグインフォルダでもロード可能に）
- プラグインロードが一部の unsafe なパス / リンクをスキップし、`claude plugin validate` が報告
- EnterWorktree が `WorktreeCreate` フックのプロジェクト内 symlink 経由パスを拒否（フックは実体パスを返すこと）
- `CLAUDE_CODE_MAX_CONTEXT_TOKENS` が `claude-` で始まる未知モデル ID（gateway の `claude-sonnet-latest` 等）のコンテキストウィンドウも設定
- tmux / iTerm2 チームメイトと agents ビュー（←）からの新セッションは、シェルの最終 cd 先でなくセッションのフォルダで開始
- `/login` がプライバシー設定の変更前に許可を要求
- `/cost` / `$.session.usage()` / `--max-budget-usd` / コスト・トークンメトリクスが mod の `$.model.complete` / `$.model.classify` 呼び出しをカウント
- Claude Code 自身が使うプログラム（ネットワークブリッジ等）をサインイントークン・API キーなしの環境で実行。ripgrep / ローカル git / サンドボックスヘルパーから mTLS クライアントキーのパスフレーズも除去
- Remote Control: `/resume` / `/teleport` は接続先セッションに共有リンクがある（または確認できない）場合、先に切断
- クラウドセッション（web / cloud scheduled / Cowork）は `sandbox.failIfUnavailable` でも起動（ホストコンテナにコマンドサンドボックスなし）
- クラウド / self-hosted セッション接続経由の settings・権限ルール・フック・ステータス情報のリクエストは縮小または拒否
- marketplace `ref` がブランチ / タグ上の任意コミットのフル ID を受理（この版より前のクライアントはそうピンされたマーケットプレイスをロード不可）
- `ALL_PROXY` 単独設定時、マーケットプレイス / プラグインのダウンロードは CONNECT トンネルを使用
- `-p` / SDK のコンテナにマウントされた worktree / submodule では、フォルダ信頼後にのみ `.claude/settings.local.json` の allow ルールを適用
- self-hosted runner はセッションフォルダ / リポジトリパスが symlink のセッションを拒否

### 改善（抜粋）

- 出力トークン上限で切れたサブエージェントに、末尾だけ返す代わりに全回答を簡潔に再要求
- アカウントメールのチェックを拡大: コマンドが実行するスクリプト・ファイル書き込み・WebFetch・MCP 呼び出しでもクライアント識別子としてのメール送信を拒否
- マーケットプレイス追加確認・プラグイン推薦・インストール警告に「プラグインはファイル・シェルにアクセスしてコードを実行できる」旨を明記
- `claude remote-control` が自己停止時 exit 4・登録不可時 exit 69（サービスマネージャの再起動判定用）
- MCP タスクが回答待ちのとき Claude に通知され `/tasks` へ誘導可能

### セキュリティ・重要修正（抜粋、88 修正から）

- **zstd 圧縮レスポンスのデコードに関するセキュリティ問題を修正**
- **Bash 権限チェックの隙を修正**: 一部の複合コマンドが確認なしで実行できた問題、allow ルールが名指しと別のプログラムを実行しうるケース
- 相対 deny / ask ルール（`Read(./.env)` 等）が `cd` 後にプロジェクトをカバーしなくなる問題を修正（added directories にも適用）
- `mcp__plugin_*_` で始まる deny / ask ルールが別の大文字小文字表記のプラグイン MCP サーバー / ツールを見逃す問題を修正
- コミットされた `.claude/settings.local.json` がリポジトリの特定サブフォルダ起動時にユーザー自身のものとして扱われるケースを修正
- サンドボックスが worktree の settings / hooks、linked worktree の共有 git フォルダを完全に保護しないケースを修正
- 独自モデルを持つサブエージェントが `opusplan` / `haiku` 設定で plan-mode モデルへ移動する問題、別モデルのサブエージェントがメインモデル基準でファイル読み / MCP 結果をサイズ判定する問題を修正
- サードパーティ gateway / Foundry でコンパクションせず毎ターンコンテキスト長エラーになる問題を修正
- 不完全終了後の resume で直近ターンが消えることがある問題を修正
- 保存済み `sonnet[1m]` モデル設定が新規インストールで API が拒否する ID に書き換わる問題を修正
- Code Mode の修正多数: EnterWorktree の worktree 無視・`~` パスのプロジェクト書き込み・スクリプト中断セッションの resume 時に勝手に作業開始・権限ダイアログの Yes に添えた言葉が届かない等
- スラッシュコマンドの `allowed-tools` 付与がターン中 / 後に起きたバックグラウンドエージェントに適用される問題を修正
- バックグラウンドセッションが起動元シェルの API キー / トークンで実行（課金）される問題、別サインインへの移動を修正（移動は拒否しメッセージ表示に）
- Bedrock のトークンカウントが `allowedProviders` 不許可でも会話を Bedrock へ送る問題を修正
- サブエージェントの計画承認後にセッションが以前の権限モードへ戻ることがある問題を修正

## v2.1.323 (2026-11-12)

### 新機能

- **Code Mode（実験的 opt-in）**: Claude が JavaScript を書いてツールを呼ぶモード。組織単位での無効化も可能（docs ページは公開準備中）
- **`plugin.json` の `engines["claude-code"]`**: 宣言した Claude Code バージョン範囲外ではプラグインをインストール・更新・ロードしない。インストール/更新は範囲に合う最新版を選択
- **`claude plugin validate` 強化**: プラグインの TypeScript フックモジュールを型チェック（警告。`--strict` で fail）。mod の `engine.create` フックが追加・保留・置換する `$` 名詞も表示
- `CLAUDE_CODE_AUTO_MODE_MODEL` が managed settings でサードパーティプロバイダ上の Claude Desktop セッションに対応
- `claude -p` / SDK セッションでフックが長時間走る間、30秒ごとの進捗ハートビートを送出（ホストがターンをハング扱いしない）
- `CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES=1`（v2.1.318+）: サブエージェント進捗サマリーとその生成リクエストを無効化
- `CLAUDE_CODE_RESUME_HINT_COMMAND`: 起動元プログラムが終了ヒントの resume コマンド名を差し替え可能
- Artifact ツールのアセットアップロードが `.docx` に対応
- `Bash(PORT=* npm run dev)` のような変数値 `*` を含む allow ルールに起動時警告
- [VSCode] 未信頼フォルダで初回セッション前に信頼プロンプト（拒否するとフォルダの settings / MCP サーバーは不使用）

### 変更

- **`subagentStatusLine` 設定を削除**: サブエージェント行は常に既定表示。キーが残る設定ファイルは従来どおりロードされる
- **プラグインの `agent` 設定を非推奨化**: 引き続き適用されるが、起動時・`claude plugin list`・`claude plugin validate` で警告
- **セッション間メッセージ上限を約20→100,000 に緩和**（同一マシンのセッション間、Claude Desktop Code タブも同様）
- **未知モデルIDのコンテキストウィンドウ既定を 200K→1M に変更**: `/autocompact` で早めに圧縮、または `CLAUDE_CODE_DISABLE_1M_CONTEXT=1` で 200K 維持。小さいウィンドウの他ベンダーモデルでは満杯後 `/clear` まで毎ターン失敗しうるため事前設定を推奨
- `/security-review` は実行前に確認を取るように。スキルのインライン git コマンドは bare-repository worktree 等で許可まで停止（auto / bypass 以外）
- `MCP_SDK_GENERATION=v1` は v2 MCP クライアントの互換モードに（v1 クライアントは削除）
- MCP サーバーサインイン完了ツールは bypass / auto モードでも確認を要求（`dontAsk` 等では `/mcp` を使用）
- Artifact 更新は組織外に見えるページ（または確認不能時）では allow ルール下でも確認を要求
- 「don't ask again」: 秘密を含むらしき allow ルール、git 管理下の `settings.local.json` に保存されるルールはセッション限りで保存しない
- macOS / Linux サンドボックス: `git worktree add` / `move` / `remove` は read-only 失敗に。セッション開始時のものでない worktree でのコミットも同様
- 書き込み可能フォルダ内の symlink 経由で他所に向く書き込み許可を無視（実体パスを許可すること）
- `PreToolUse` が allow を返した後に権限チェックがエラーで失敗 → フック未回答として再判定。`PermissionRequest` の書き換え入力で失敗 → 再確認（確認不能環境では拒否）
- mods: `engine.create` への `*` / namespace / 否定フックは観察のみに。`$` 名詞の追加・保留は名前指定フックで
- マーケットプレイス / プラグインインストール: git submodule が記録コミットと不一致なら失敗
- `.mcp.json` の MCP サーバー承認はサーバー名の完全一致に（別表記の承認エントリは再確認）
- `tool.list` プラグインフックの追加・削除ツールがモデルと全エージェントに適用
- split-pane の agent teammate はリクエスト元がチームリードか検証。`/clear` / `/resume` 後はプラン承認の再送が必要
- `--settings` ファイルが不正 JSON で `sandbox` キーを含む場合は起動を停止
- `CLAUDE_CODE_OVERLOADED_RETRY_MAX_DELAY_MS` の上限が 64000→300000 に
- `/logout` がバックグラウンドセッションでも全セッションサインアウト・MCP ログイン / プラグインシークレット削除・セッション終了を実行
- self-hosted runner: 作業が superseded されたオンデマンドランナーの exit code を 1 に戻す（2.1.321 / 322 は 0 だった）

### セキュリティ・重要修正（抜粋、195 修正から）

- **Bash deny / ask ルールが `sudo` / `env` 等のラッパー経由コマンドを見逃す問題を修正**。結合 `sudo` フラグの allow ルールすり抜けも修正
- **`Bash(ls*)` のような接尾ワイルドカード allow ルールが一部ケースで権限プロンプトをスキップする問題を修正**（`Bash(NODE_ENV*)` のような変数名ルールは確認するように）
- **`sandbox.excludedCommands` が指名しないコマンドをサンドボックス外で実行しうる問題を修正**
- Write / Edit が `Read` deny ルール対象パスに書き込めるケースを修正
- `rm` の判定フォルダ誤りで危険削除プロンプトがスキップされる問題（bypass / allow ルール下）を修正
- サンドボックスがセッション中にオフに切り替わるケース、zsh の非既定シェルオプションでプロンプトなし実行されるケースを修正
- Claude Code 自身の ripgrep・内部 git コマンドからサインイントークン / API キーの大半を除去（credential helper やフックから見えない）
- 組織設定・ポリシーリクエストが `ALL_PROXY` 単独設定のプロキシを使わないように（必要なら `HTTPS_PROXY`）
- プロジェクト設定が symlink 経由で別フォルダから読まれるケース、`plansDirectory` でプラン外部書き込みのケースを修正
- `/compact` の再実行が未回答メッセージを要約で消す問題、resume 時の旧中断メッセージ結合、巨大ファイル変更後のメモリスパイクを修正
- バックグラウンドセッションのサインイン混線（別プロファイルへの移動・資格情報残留）を多数修正
- Windows: `.exe` の隣の `.cmd` / `.bat` ラッパーを実行してしまう問題、ワイルドカード付きファイル読みコマンドのプロンプトなし実行を修正
- `PreCompact` / `PostCompact` / 圧縮後 `SessionStart` フックにサブエージェント圧縮時の `agent_id` / `agent_type` が渡らない問題を修正

## v2.1.322 (2026-11-10)

- **Vertex で fast mode が利用可能に**: global / us / eu リージョン。Vertex が拒否した場合は標準速度へフォールバック

## v2.1.321 (2026-11-09)

**Claude Fable 5.2 追加（`fable` エイリアスの既定解決先に）・mods の権限挙動変更（auto/bypass で自動有効化・mod のツール呼び出しは権限プロンプトなし・`breakPromptCache`）・`claude remote-control --settings`・セキュリティ修正多数（MCP OAuth トークン流出・サンドボックス外実行・`cp`/`mv` の deny 迂回）**

### 新機能

- **Claude Fable 5.2（`claude-fable-5-2`）**: Fable の新既定モデル。1M コンテキスト、$8/$40 per Mtok、キャッシュ読み $0.20/Mtok
- **`claude remote-control --settings <file>`**: 起動する全セッションに設定ファイルを適用。ファイルが変更されると `claude remote-control` を再起動するまで新セッションを開始しない
- [VSCode] auth token と API キーが両方設定されている場合、プロンプト欄上に警告を表示（ターミナルの起動時警告と同等）

### 変更

- **保存済みの Fable 5.1 モデル選択は `fable` エイリアスへ移行**: Pro / Max は即時、Team / Enterprise は組織の許可後。Fable 5.1 に戻すには `/model claude-fable-5-1`
- **Claude が書いた mod は auto / bypass モードで確認なしに有効化**（managed `allowUnsandboxedCommands: false` / `allowManagedDomainsOnly` 下でも）。`dontAsk` モードではロードされない
- **mod 自身のツール呼び出し（`$.tool.call` / `$.mcp.call`）は権限プロンプトを出さない**: 自分の ask ルール下・`dontAsk`・`-p` 実行でも。deny ルールと組織ポリシーは引き続き適用
- **ネストスキルのロード変更**: `~/.claude/plugins` 内の `.claude/skills` フォルダは、そこで作業していてもロードされない。headless セッションは `.claude/skills` のファイル変更で mod を再読込（`CLAUDE_CODE_PLUGIN_DIR_WATCH=0` でオフ）
- `/fast`・`/config`・`/model` の fast mode ラベルが現在のモデル名を表示（対応モデル時）。VS Code の「(Opus only)」表記を削除
- managed `extraKnownMarketplaces`: 宣言された名前は他ソースから追加不可・他所由来のエントリは非表示・宣言マーケットプレースのプラグインはそこから再インストール。未宣言ソースによる乗っ取りは保存データを `cleanupPeriodDays` の間退避（`claude plugin restore-set-aside` で復元）
- `AskUserQuestion` の `claude -p` / SDK セッションで、ホストの権限回答が未文書化の `afkTimeoutMs` 入力フィールドを設定する場合は拒否
- Claude in Chrome ツールをホストアプリ（Desktop の Code タブ等）が提供する場合も組織の Claude in Chrome ポリシーに従う
- バックグラウンドコマンド通知と TaskStop 結果は 1,000 文字超のコマンドを先頭と末尾のみ表示（コンテキスト節約）
- アカウントメールのチェックは「メールアドレスを含み User-Agent を名指しするシェルコマンド」のみを確認なしで拒否する形に変更（他のコマンド・スケジュール実行がプロンプトで止まらなくなった）
- Remote Control セッションは開始フォルダを維持（接続クライアントから別フォルダへの移動不可）
- Cowork クラウドセッション: PostToolUse フックが AskUserQuestion の回答や ExitPlanMode の計画を差し替え不可に（Claude は原本を読む）
- `/model` ピッカー: 「More models」は全行の下の無番号行になり、旧モデルを開いても他の番号が振り直されない

### セキュリティ・重要修正

- **MCP OAuth リクエストがリダイレクト時に refresh token 等のシークレットを別ホストへ送っていた問題**
- **読み取り専用 Bash コマンドが権限プロンプトなしでサンドボックス外実行されるケース**、**Bash 権限チェックが誤ったフォルダ基準でファイル書き込みを判定しプロンプトを出さないケース**
- **`cp` / `mv` のディレクトリへの書き込み先ファイルに deny ルール / protected-file プロンプトが適用されない問題**（パス表記の `/bin/cp` 等も同じチェック対象に）
- fallback モデルが最初のモデルのブロック時に拒否や「停止した応答」への言及を返すことがある問題
- `--continue` 系: 大型ファイルの単一行読み込み繰り返しによる長セッションの高メモリ使用、TLS ハンドシェイク途中断での「API Error: EPROTO」ターン終了（部分返信保持 / リトライに修正）
- fast mode がレート制限・過負荷時に返信喪失・モデル切替・数分リトライしていた問題（同一モデルの標準速度を先に試行）
- Bash コマンドが複数同時送信時に誤ったフォルダで実行されることがある問題（先行コマンドの `cd` の影響）
- `PreToolUse` `mcp_tool` フック: stdio / HTTP MCP サーバーで答えが 16 MiB 超のときスキップされていた問題（ツール呼び出し拒否に修正）
- 起動時 git status が失敗時に「クリーン」と読める問題（「利用不可」表示に修正）、最初のファイルが未ステージでもステージ済みと表示される問題

## v2.1.319 (2026-11-06)

**MCPタスクのターミナル対応・`permissions.denyInsteadOfPrompting`・auto モードのサーバーチェック厳格化・セキュリティ修正多数（Bash権限バイパス・worktree作成時サンドボックス脱出等）**

### 新機能

- **MCPタスクのターミナル対応**: MCPサーバーがツール呼び出しをタスクとして実行する場合、即座にバックグラウンド化し完了時に結果をClaudeへ通知。feature-flag取得なしでも動作（Bedrock / Vertex / Foundry / LLM gateway / `DISABLE_TELEMETRY` 下でも有効）。`CLAUDE_CODE_DISABLE_MCP_TASK_BACKGROUND=1` でツール呼び出し内での待機に戻す、`CLAUDE_CODE_DISABLE_MCP_TASKS=1` で機能ごと無効化
- **`permissions.denyInsteadOfPrompting` 設定**: 権限プロンプトで待つはずのツール呼び出しを拒否してターンを継続（ターミナルセッション・サブエージェント・チームメイトで有効）
- **`CLAUDE_CODE_DISABLE_FEATURE_FLAGS`**: テレメトリを切らずに feature-flag 取得だけ停止（全フラグが組み込みデフォルトに）
- `/claude-api latency-optimize`: Claude API コードの待ち時間ボトルネックを特定し高速設定を eval で検証
- `/tasks` に「Earlier in this session」行: 終了済みサブエージェントを一覧から消えた後や再起動後も再度開いてメッセージ可能
- `ant auth login` のサインインで継続する際の警告と課金先 Console organization 名の起動時表示
- gateway: `login_notice`（検証ページ・サインイン画面へのオペレーターメッセージ）、`CLAUDE_GATEWAY_LOG_FORMAT=json`、pooled budget の優先順設定（`admin.pooled_conflict_rule` / `admin.pooled_priority_order`）、`/usage` に日/週/月の spend 表示等

### 変更

- **auto モードのサーバーチェック厳格化**: テレメトリ / feature flag オフ時（LLM gateway 含む）、サーバーが確認できない呼び出しは確認プロンプトか拒否になり、組み込み分類器へのフォールバックなし。`CLAUDE_CODE_AUTO_MODE_SERVER=0` で旧挙動（Bedrock / Vertex / Foundry は変更なし）。`=1` は `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` 下でもサーバーチェックを有効化（managed settings で後者を設定するなら `1` も明示要）。プロジェクトの settings / プラグインは、プロジェクト外で切ったサーバーチェックを再有効化できない
- **Monitor の WebSocket watch が全 Bash ルールに従う**: deny ルールは拒否、ask ルール下では Monitor の allow・bypass モード・auto モードでもプロンプトをスキップしない
- **自己ペース `/loop` はターンが再スケジュールせず終了したらループ終了**（従来はフォールバック wakeup をスケジュール）。`CLAUDE_CODE_LOOP_KEEPALIVE=1` で旧挙動
- PostToolUse フックは新メッセージの割り込み後に完了したツール呼び出しでも実行される（最大10秒）
- セッションの Bash / PowerShell の exact ask ルールは、より広い deny ルールがカバーする場合は確認でなく拒否
- Bash ツールは lookup/display 以外のフラグ付き `which` に権限確認
- `--add-dir` ディレクトリのプラグインマーケットプレース登録はそのディレクトリの trust ダイアログ承諾後のみ
- Bash サンドボックス有効時、開始フォルダより下の `.claude/skills` のネストスキルは、そこで起動するか `/cd` した場合のみロード
- safeguards がサブエージェントを停止した後の指示変更: 自分で作業を引き取るのでなく、狭いプロンプトで再試行かユーザーへ報告
- Chrome 組み込みツールから `shortcuts_list` / `shortcuts_execute` を削除
- `CLAUDE_CODE_PROXY_RESOLVES_HOSTS` はホスト管理ネットワーク下では settings ファイルから設定不可（プロセス環境で設定）

### 改善（抜粋）

- Windows の config 保存が他プログラムの開いているファイルを長めに待機（kill 時の `~/.claude.json` 空化リスク減）
- `/context` のテーブルを短縮（各リスト上位10行・オンデマンドMCPツールはサーバー毎に1行）＋ `/context` がフルの視覚グリッドを毎ターンClaudeに送らない修正
- `/model` ピッカーで旧モデルは「More models」行にグループ化
- Claude in Chrome: 短い切断後にセッション自身のブラウザを最大6秒待つ、`javascript_tool` 結果は60,000文字まで会話内に保持

### セキュリティ・重要修正

- **Bash 権限バイパス修正**: 細工された環境変数プレフィックスでコマンドの一部を権限チェックから隠せた問題
- **worktree 作成時のサンドボックス脱出を修正**
- `sed` コマンドが accept-edits / auto モードで権限チェックをスキップし得る問題、quoted words で書かれたコマンドを Bash deny / ask ルールが見逃す問題
- `/rewind` がディレクトリ symlink 越しにファイルを復元・削除し得る問題
- 401 が続くリクエストがリトライ毎にログインをリフレッシュし他セッションに 401 を波及させる問題
- `claude -p` が auto モードで安全チェック不可により拒否されても exit 0 だった問題（text / JSON 出力は exit 1 に）
- 旧ハンドシェイクの MCP サーバーが接続失敗・空結果になる問題、claude.ai コネクタの長時間 MCP ツール呼び出しが `--resume` 後に結果を報告しない問題
- `HEAD` という名前のファイル / フォルダがあると diff が読めない問題（claude.ai / モバイル / `/diff`）
- 設定ファイルを Claude Code の書き込み直後数秒以内に編集すると無視される問題、レガシー名の config ファイルが設定を無言で隠す問題（stderr で警告）
- plain `timeout DURATION` でラップされた読み取り専用コマンドへの不要な権限プロンプト
- self-hosted runner: `--trust-workspace false` がリポジトリ settings のフックとスキルの実行も停止するように



**サブエージェント実行の安定化（flagged 時は停止・シェルコマンド3分でバックグラウンド化）・mod `$.model.fork` に `effort`・`deniedMcpServers` の URL ブロック拡大・認証期限の可視化・共有ネットワークホームの堅牢化**

### 新機能

- **mod の `$.model.fork` に `effort` オプション**: セッションの effort に関わらず軽い副作業を `low` 等で実行可能（結果に送信 effort を報告）
- **`claude auth status` に `loginExpiresAt`**: 保存済み claude.ai サインインの期限日を表示。`claude -p` の JSON 結果にも `credential_expires_at` を追加、テキスト出力には期限10日前から stderr に1行警告
- セッション内で Claude Code が書いた mod の有効化を尋ねた際の回答を記録
- gateway: `mantle` upstream に `assume_role`（別 AWS アカウントのロール利用・開発者別 AWS コスト配賦）、federation（`external_account`）クレデンシャルの Google アクセストークン期限切れ間近のログ警告
- self-hosted runner: orchestrator の spawn-runner フック環境に `CLAUDE_RUNNER_SPAWN_REASON`（Anthropic がリクエストを送った理由。例 `runner_lost` / `resumed`）
- [Cloud sessions] リポジトリなしでクラウドセッションを開始できる「No repository」オプション、内蔵 Chromium を `google-chrome` / `CHROME_PATH` で発見可能に（Playwright 以外のツールでも利用可）

### 変更

- **サブエージェントは「Switch models when a message is flagged」が「Ask each time」のときモデル切替でなく停止**
- **バックグラウンドサブエージェントは全プロバイダでシェルコマンドを3分後にバックグラウンドへ移動**（実行中のプロンプトキャッシュ失効を防止）。Bedrock / Vertex / Foundry・テレメトリオフ時のサブエージェント進捗サマリは、コールドキャッシュ時に保留レスポンスを最大5分待機
- **`deniedMcpServers` の URL エントリが upstream URL の一致する Anthropic 提供サーバーもブロック**。クラウドセッション / self-hosted runner のコネクタ（セッションにコネクタ自身の URL が渡る場合）も対象。それ以外のコネクタは名前で deny
- mod が `prompt.submit` でアタッチする内容は system メッセージでなくユーザーターン内に留まる
- IDE ターミナル内で起動した Claude Code は IDE 拡張のインストール / 更新をしない（外側のターミナルで `/ide` か、エディタの拡張ビューを使用）
- `/permissions` のルール詳細・組み込みルール・削除確認ビューを標準ダイアログ化（Ctrl+C 二度押しは終了でなく戻る / キャンセル）
- `/claude-api managed-agents-onboard` は新規エージェントの組み込みツール・クイックスタートテンプレートの MCP ツールに既定で `auto` 権限ポリシーを付与（Console と同じ。「run without asking」でオプトアウト）
- 2.1.288 の「2.1.286 以前に開始した会話の resume 時に以前の thinking を保持する」修正を削除（thinking は破棄され得る）

### 改善（抜粋）

- **共有ネットワークホームディレクトリの堅牢化**: `~/.claude.json`・settings・保存済みログインが保存時に削除・空化・古いコピーで置換されにくく。設定ファイルが誤って「存在しない」と報告された際の再確認も追加
- 未ロードの MCP ツールを呼んだ際に入力スキーマを返す
- macOS 内蔵 `/bin/bash` 使用時の git commit / PR 作成の信頼性向上
- 無人実行（`claude -p` / SDK）が変更のない `~/.claude.json` を毎回書き換えない

### 重要修正

- `--continue` が不正なツール呼び出しのリトライ切れ後に以前の会話を失うことがある問題（2.1.314 リグレッション）
- macOS で多数の Bash コマンド実行中にセッションがストールしメモリが増加する問題
- メッセージ送信直後・遅い権限プロンプト表示前のキー入力が権限プロンプトに回答してしまう問題
- 共有ネットワークホームで設定ファイル更新に失敗しても `/logout` / `claude auth logout` / `claude mcp remove` が成功と報告、trust / consent / MCP 設定の変更が無言で消失する問題
- idle compaction がサマリでない返信で会話を置換する問題
- `NODE_EXTRA_CA_CERTS` ファイルが空・非 PEM・先頭破損のとき全接続が失敗する問題（読める証明書を使用し stderr に警告）
- workflows が usage limit 後の resume で完了済みエージェントを再実行する問題
- 非対話起動が JSON として不正な `~/.claude.json` をデフォルトで置換する問題（起動を失敗させ復元方法を提示、ファイルは保持。anthropics/claude-code#87551）
- バージョンクリーンアップが別ユーザー所有の実行中プロセス（`sudo claude` の残り等）を死んだものと扱いバイナリを削除し得る問題、更新後に remote-control ホスト / デーモン / self-hosted runner が新セッションを起動できない（`spawn ENOENT`）問題
- self-hosted runner / クラウドセッション再起動後に承認されたシェルコマンドが依頼されたフォルダでなくセッション開始フォルダで実行される問題

## v2.1.317 (2026-11-03)

**SDK フックの fail-closed 化（`onFailure: "block"`）・メールアドレス送信前チェック・ネストセッション ID 分離・OTel 属性拡充・gateway コストレポート API**

### 新機能

- **Agent SDK フックコールバックに `onFailure: "block"`**: コールバック失敗時にアクションを実行させずブロック（command / HTTP フックの同名オプションと同等の fail-closed 化）
- **アカウントメール送信前チェック**: web / シェルツール呼び出しがアカウントのメールアドレスをネットワークへ送る前に確認を求める
- **`CLAUDE_CODE_DISABLE_NESTED_SESSION_ID`**: `1` で self-hosted runner 上のセッション内 `claude -p` が親セッションの ID / トランスクリプトを使う旧挙動に戻す（既定は分離）
- `/schedule`: 新規クラウドスケジュールタスクに依頼していないコネクタが付いた場合に警告＋外し方を提示
- OTel の metrics / events / spans に `anthropic.plan` / `anthropic.seat_type` / `anthropic.provider` / `anthropic.custom_base_url` を追加
- gateway 管理 API にコストレポート `GET /v1/organizations/analytics/cost`（期間指定で総額・開発者別・日別・IdP グループ別。`admin:` 設定時は各開発者の IdP グループを日次記録、保持期間は `admin.identity_retention_days`）
- auto モードのチェックがサブエージェントのツール呼び出しに無回答だった際の通知を追加（従来はメインビューに何も出なかった）
- [Cloud sessions] MCP サーバーが開かせたいリンクをカードで表示（開く / 拒否を選択可能。従来はリクエストが見えないままだった）

### 変更

- **SendMessage**: 実行中バックグラウンドエージェントへのメッセージは、実行中コマンドを停止せずバックグラウンドへ移して早く届ける
- **メイン会話と異なるモデルのサブエージェント / チームメイトは、そのモデルの保存済み effort レベル（または既定）を使用**（従来はセッションの effort を継承）
- exit 時の「Background work is running」プロンプトをプラグインモニターではスキップ
- Read ツールの「前回 Read から未変更」スタブを廃止（未変更ファイルの再読は内容を返す）
- [Claude Tag] Slack に貼られたアーティファクトリンクは Open ボタン付きのシンプルカード表示に

### 重要修正

- Claude Desktop の一部セッションで project / local MCP サーバーが初ターン後に切断される問題
- gateway ベース URL の server-side 安全チェックが 403 / 422 を返すと auto モードが毎ターン失敗する問題
- 巨大 CLAUDE.md が変更された後の自動 compaction 直後に "Prompt is too long" になる問題
- 非常に長い会話で compaction が自身のリクエストを短縮した際に過去サマリを失う問題
- Grep / Glob がタイムアウトで打ち切られた部分結果を完全結果として扱う問題
- プロンプトの入力テキストをクリアする Ctrl+C が全バックグラウンドエージェントを停止させる問題
- `DISABLE_PROMPT_CACHING_OPUS` / `_SONNET` が `[1m]`・別リージョン・日付なし表記の既定モデルに効かない問題
- `claude --from-pr` がセッション数の多いプロジェクトで "No conversations found" になる問題
- `claude auth status` が遅いトークンリフレッシュの保存前に終了し、次回実行でサインアウトされ得る問題
- セッション内から実行した `claude -p` が親セッションの ID / トランスクリプトを共有し、再起動時に誤った会話を resume し得る問題
- プロジェクトの `effortLevel` 設定がアプリ事前起動セッション（Desktop の Code タブ等）で無視される問題
- 停止したシェルコマンドの子プロセスに SIGTERM が二重送信され、クリーンアップがスキップされ得る問題
- Windows: 一部ボリュームでネイティブパス解決の失敗により全ツール呼び出しが拒否される問題（フォルダ同一性で比較するよう修正）
- [VSCode] フォーク会話のメッセージ喪失（並列ツール呼び出しの 1 つしか保持されない・compaction が残した末尾メッセージの喪失）

---

## v2.1.316 (2026-10-31)

**新環境変数 3 つ（ultrathink 無効化・サブエージェント effort 既定・クロス証明書保持）・Opus 4.8 fast mode 非推奨化・managed settings の無承認適用**

※2.1.315 は公開リリースなし

### 新機能

- **`CLAUDE_CODE_DISABLE_ULTRATHINK`**: `ultrathink` キーワードを無効化
- **`CLAUDE_CODE_SUBAGENT_EFFORT`**: 他で指定のないサブエージェントの実行 effort レベルを設定（従来はセッションの effort を継承）
- **`CLAUDE_CODE_DISABLE_LOOPED_CROSS_CERT_DROP`**: ループ状に相互認証するシステムクロス証明書を保持（プライベート CA がそれを必要とするサーバー向け）
- Claude apps gateway: `pooled_budget`（spend limits admin API。グループメンバーが共有する月次予算を各自の上限に加えて設定）、`managed.policy_mode: layered`（開発者にマッチした全ポリシーを下位から順にマージして適用。従来は最初の 1 つのみ）、Bedrock upstream の `guardrail.input_tagging`（Bedrock guardrail の prompt attacks フィルタが必要とする入力タグでプロンプトをラップ。`all_messages_and_system` はシステムプロンプトにもタグ付け）
- [VSCode] チャットパネルから gateway にサインイン可能に（ターミナル不要）
- [Cloud sessions] MCP サーバーが要求するフォームに応答できるフォームカード＋復帰時の「Catching up…」表示
- [Code Review] アナリティクスページに重要度別 findings カード

### 変更

- **Opus 4.8 の fast mode を非推奨化（2026-10-30 付）**: 2026-11-30 に削除。削除後、Opus 4.8 での fast mode リクエストはエラーになり標準 Opus 4.8 へのフォールバックなし。スピードアップの継続には Opus 5.5 へ移行
- **Team / Enterprise ログインの server-managed settings が承認プロンプトなしで適用に**（Anthropic API から取得した設定。検証できない保存コピーは拒否）
- auto モード: `"$defaults"` なしの `autoMode.allow` リストがスケジュールタスクプロンプトの組み込みルールを除去しなくなった
- [VSCode] `ultrathink` がターンを `xhigh` effort で実行し、端末同様チャットボックスでレインボー表示
- [Cloud sessions] Enterprise メンバーが自分のクラウド環境の network secrets を追加・削除可能に（従来は閲覧のみ）
- [Claude Tag] チャンネルの「Respond automatically」スイッチが「How Claude participates」選択に変更

### 修正（ハーネス観点の重要なもの）

- **Claude Code の自己終了時（認証拒否・クラウドセッションのアーカイブ等）に macOS / Linux でシェルコマンドが実行されたまま残る問題**
- **`SHELLOPTS` が export されていると Bash ツール起動のスクリプトが最初のコマンドで停止する問題**＋値に改行を含む bash エイリアス / ダッシュ始まりの関数名が破損・喪失する問題（Git Bash 除く）
- **PowerShell フックが型キャスト・`param`・`using`・属性で始まるコマンドで exit code 2 ブロックできない問題**
- **親サブエージェントのモデルを継承したサブエージェントが、バックグラウンドジョブやメッセージで wake した際にメインモデルへ移動する問題**
- **`--restricted` セッションが Read allow ルールのカバー範囲で作業ディレクトリ外のファイルをアップロードする問題**
- Vertex / Bedrock で `sonnet` / `opus` / `haiku` の最新モデルがアカウント / リージョン未提供の場合、セッション途中エラーでなく旧モデルへ切替
- gateway がリクエスト中の全モデル名を `availableModels` / `deniedModels` / `models` と照合していなかった問題（ブロック対象モデルを名指すリクエストはフィールド名入りの 400 に）
- `claude auth login` が managed settings で gateway 必須の環境で実行拒否されていた問題（端末では gateway サインインを表示）
- `CLAUDE_CODE_AUTO_MODE_SERVER=1` が、experimental betas 無効のプロキシ / LLM gateway 背後でホストアプリ（Claude Desktop 等）起動セッションで無視される問題
- managed の `"$defaults"` なし `autoMode.allow` が、ホストアプリの `--settings` / `/permissions` の初回ルール追加 / `/auto-mode-setup` で組み込み例外を取り戻す問題
- auto モードがサーバーの safety verdict 無応答でターンを停止した際、クラウドセッション / クラウドスケジュールタスクが failed にマークされない問題＋`claude -p` のテキスト出力が停止理由を表示しない問題
- 不可視文字を含むプロンプトが送信に Enter 2 回必要だった問題（プレーンなプロンプトはクリーンして 1 回で送信、コマンドはレビュー待ち維持）
- プラグイン MCP の `headersHelper` スクリプトが、認証情報風の名前の環境変数がスイッチ値（`1` 等）のときに破損した `CLAUDE_PLUGIN_ROOT` / サーバー URL を受け取る問題
- SDK の `register_repo_root` が作業ディレクトリ外の CLAUDE.md をロードしない問題（`CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` 時）
- `/model <id>` が本バージョン未認識のモデルで「auto-compact は 200K ウィンドウを仮定する」警告を出さない問題
- Grep / Glob が検索プロセスをタイムアウトで kill しても exit しない場合に戻らない問題（Windows で発生）
- `/clear` / `/resume` が会話保存中に実行された場合、resume で plan が復元されないことがある問題
- [VSCode] `opus[1m]` 等 `[1m]` タグ付きモデル設定で Effort スライダー / Ultracode スイッチ / モデル名が消える問題
- Windows: rc ファイルが errexit / pipefail を設定し winpty エイリアスのみ（または無し）の Git Bash でエイリアス / 関数が失われる問題

### ドキュメント

- docs ページのレンダリング形式変更（タブ→`[tab]`・アコーディオン→`[accordion]` マーカー化）のみで実質的な仕様変更なし。新環境変数 3 つは env-vars ページ未収載＝changelog 先行

---

## v2.1.314 (2026-10-30)

**`permissions.blockWritesOutsideWorkingDirectories`・アイドルコンパクション拡大・フック `if` の Monitor コマンド対応**

※2.1.313 は公開リリースなし

### 新機能

- **`permissions.blockWritesOutsideWorkingDirectories`**: Write / Edit / NotebookEdit がワーキングディレクトリ外のパスを**全権限モードで**拒否
- **アイドルコンパクションが VS Code / Claude Desktop の Code タブにも**: 200K+ トークンの会話を放置すると要約し、キャッシュ失効後の次メッセージで使用
- Claude apps gateway: upstream に `groups`（列挙した IdP グループのメンバーのみそのupstreamへルーティング。フェイルオーバー時も）、Bedrock upstream に `guardrail_trace`（発火した Bedrock guardrail フィルタをログ。マッチしたテキストは含まない）

### 変更

- **フック `if` 条件（`Monitor(tail *)` 等）が Monitor ツールのシェルコマンドにマッチ**（Bash の `Bash(tail *)` と同様）
- **auto モード（Cowork cloud セッション）でフックの MCP ツール allow が「無回答」扱いに**（分類器または権限プロンプトが判定する）
- アイドルコンパクションがテレメトリ無効のサブスクライバーでも実行＋1 時間プロンプトキャッシュ有効の Bedrock / Vertex / Foundry / LLM gateway でも実行
- Bash ツールのシェルが継承した `which` エイリアス / 関数をクリアし、exported `which` / `unsetenv` 関数をコマンドに渡さない
- `FORCE_HYPERLINK=false`（`no` / `off` も）がハイパーリンクを**オフ**にする（従来は逆にオンだった）
- ファイルツールが組織の server-managed settings のローカルコピー編集前に確認を取る
- 安全性分類器フラグ時、`ANTHROPIC_DEFAULT_OPUS_MODEL` / `availableModels` / `deniedModels` で旧 Opus しか残らない場合も refusal でなく別モデルでリトライ
- macOS: Claude が実行する大半のコマンドの `git grep` を C ロケールで実行（非 UTF-8 ファイルでの macOS regex ライブラリのメモリリーク回避）
- [VSCode] `CLAUDE_CODE_DISABLE_CFC_PROMPT` が Claude in Chrome 指示のメッセージ注入も停止（ブラウザツール自体は利用可能なまま）

### 修正（ハーネス観点の重要なもの）

- **組織 admin のモデル effort キャップで "Invalid effort level" が毎ターン失敗**: レベルを下げてリトライし、使用レベルを表示するように
- **`claude -p` が起動失敗時に exit 0・無出力で終了**: エラーを表示して exit 1 に
- **`claude -p --resume` / `--continue` で入った worktree にサンドボックス保護が適用されない問題**
- **Bash にマッチするフックが Monitor ツール起動のシェルコマンドで実行されない問題**（block / ask は可能、approve / rewrite は不可）
- **`--setting-sources` で除外した設定ファイルが auto mode ルールや保存済み権限 consent を供給してしまう問題**
- **PreCompact フックの巨大出力で compaction が失敗・反復する問題**（各フック出力を 10,000 字で切断）
- ドット表記モデル ID（LLM gateway 背後の `claude-opus-4.8` 等）が旧モデル扱いになり context window / 出力上限 / effort / thinking / コストが誤る問題
- gateway / クラウドプロバイダが beta ヘッダーを名指しで拒否した場合、そのヘッダー無しで再送
- tool search の `tool_reference` ブロックを受け付けない gateway でのリフューズ連発（tool search 無しで再送＋セッションが記憶）
- Bedrock: 画像の多いセッションが毎ターン "400 Input is too long." で失敗（古い画像を除去して compact）
- Foundry: 既定 Sonnet / Opus / Haiku のデプロイが無いリソースで同ファミリーの旧モデルへフォールバック
- auto モード / deny ルール / PreToolUse フックがブロックした呼び出しが折りたたみツールグループで「実行された」ように読める問題
- サンドボックスの `sandbox.excludedCommands` 説明文を修正（呼び出し内の全コマンドがエントリにマッチする必要がある）
- 「Continue automatically at usage limit」がタスク自己再起動（/goal チェックイン・バックグラウンド / スケジュールタスク）を挟むと 3 回を超えて無確認継続する問題
- バックグラウンド diff 更新がリポジトリの index lock を一瞬取得し、同時の git コマンドが `index.lock: File exists` で失敗しうる問題
- ほか TLS / MCP サインイン / managed settings / TUI / vim モード / トランスクリプト表示など多数（バグ修正は計 81 件）

### ドキュメント改訂（本巡回で検出）

- **新プランティア「Ultra」が全ドキュメントに追加**: Pro / Max / Ultra 並記に（cloud sessions / Artifact / RemoteTrigger / Projects / `/privacy-settings` / `/auto-mode-setup` / ultrareview 無料 3 回 / iOS Simulator / ANTHROPIC_API_KEY 説明等）
- **effort 解決順が 5 段階に細分化**（model-config）: ①`CLAUDE_CODE_EFFORT_LEVEL` → ②セッション中の選択（`/effort`・`/model` ピッカー・`applyFlagSettings()`）→ ③`--effort` → ④設定ファイル → ⑤モデル既定。`/model` スライダの新レベルは「遅くとも次メッセージから」で、それまで旧レベルで動作しうる
- **スキル / サブエージェント `effort` の適用範囲明確化**（model-config / skills）: スキルはターンの残り（`context: fork` はフォーク先サブエージェント）、サブエージェントは実行中
- **hooks に「PreToolUse `ask` decisions in auto mode」節新設**: 通常はプロンプト直行（分類器は判定しない）。例外は Claude Code 自身のチェックにも引っかかる呼び出し（分類器が拒否のみ可能）と `SubagentHandback`（プロンプト無しで実行。deny で最大 3 回リトライ→未納品終了）
- **hooks に WebSearch の `mode` フィールド収載**（`standard` / `extended`。v2.1.282+）
- **commands に `/restart`（エイリアス `/update`）収載**（v2.1.288+。再起動＋同セッション再開でアップデート適用。Pro / Max / Ultra のネイティブ macOS / Linux、WSL 不可）
- sandboxing: `denyWrite` の glob エントリ（`*` / `?` / `[` を含む）は最初のワイルドカード前のフォルダが symlink の場合も実パス側をカバー
- claude-projects: スレッド上限 200→500/日
- hooks: effort フィールドの記述刷新（スキル / サブエージェント / ultrathink のレベルも反映、適用開始前のレベルが見えうる）

---

## v2.1.312 (2026-10-27)

**フック同時実行上限・サブエージェント `autoCompactWindow` の環境変数ウィンドウ引き下げ・未認識モデル名の短縮プロンプト化**

### 新機能

- **Claude apps gateway に `oidc.user_id_claim`**: Microsoft Entra ID の `oid` など `sub` 以外の id_token クレームでユーザーを識別
- フルスクリーンでキュー済みメッセージ下の「to send now」ヒントをクリックすると即時送信
- [Cloud sessions] クラウド実行ルーチンの作成・編集時のモデルピッカーに effort レベル、環境設定のセットアップスクリプト欄に色・行番号・Copy ボタン付き Bash エディタ

### 変更

- **prompt / agent フックの同時実行がセッションあたり最大 24（サブエージェント含む）＋イベントのタイムアウトを超えて待機したものは最大 12 に制限**。`timeout` の 1 秒未満指定は 1 秒として扱われる
- **サブエージェントの `autoCompactWindow` が `CLAUDE_CODE_AUTO_COMPACT_WINDOW` の設定ウィンドウを引き下げられるように**(従来は環境変数設定時は無効)。引き上げは従来どおり不可
- **Bedrock / Vertex / Foundry / Mantle で Claude Code が認識しないモデル名（カスタムデプロイ名・inference profile ARN 等）は Sonnet / Haiku のフロントでも短縮システムプロンプトを使用**。`CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT=0` でフルプロンプト維持
- **安全性分類器フラグ後の自動モデル切替が未認識モデル名もカバー**。`CLAUDE_CODE_DISABLE_REFUSAL_FALLBACK=1` で無効化
- 使用量上限メッセージが 5 時間ウィンドウを「session limit」でなく「5-hour limit」と表記（VS Code はリセット時刻も表示）
- CLI から開始したクラウドセッションの名前・ブランチ名をサーバーが決定
- OTel の `mcp_server.name` が公式 Anthropic マーケットプレイスプラグイン宣言の固定 URL リモート MCP サーバーで `custom` でなく実名を報告
- **OTel の `claude_code.safety_event` イベント送信を停止**

### 修正（主要）

- VS Code 拡張からのサインイン後、セッションの残りで managed settings / 組織ポリシーが取得されない問題
- **冒頭しか見ていない巨大 CLAUDE.md / rules / @-include ファイルを Write が上書きする問題**（全読みまたは Edit を要求するように）
- **git リポジトリ深部への Bash `cd` 後に per-directory / `paths:` スキルが見つからない問題**
- 不正な名前のコマンド 1 つで全コマンドのロードが止まり `claude -p` が無出力になり得る問題
- ターミナルでの resume 直後の最初の返信が次回 resume 時に欠落し得る問題
- スピナー / OTel `effort` 値 / トランスクリプトがタスク中に選んだ新 effort レベルを適用前に表示する問題（実効レベルを表示）
- [Code Review] GitHub の push イベント遅配時に古いコミットをレビュー（または未レビュー）になる問題（PR の現在コミットをレビュー）
- [Claude Tag] ネットワークアクセス None の環境のチャンネルで返信しない問題、別スレッド回答中のファイル誤投稿、旧プライベートチャンネルの公開化で ID が変わると設定がワークスペース既定に落ちる問題

## v2.1.311 (2026-10-26)

**`ultrathink` が xhigh effort 実行に・`[1m]` サフィックス廃止・`DISABLE_COMPACT` の片方向化**

### 新機能

- `self-hosted-runner` に `--hold-idle-file` / `--max-hold-min` を追加（ホストが残存プロセスを報告する間アイドルセッションを保持）
- [VSCode] 応答内コードブロックのシンタックスハイライト、遅い UserPromptSubmit フックのスピナー表示＋スクリーンリーダー通知
- [Claude Tag] アナリティクスに Skills ビュー（Slack チャンネルでの各スキル実行頻度・未使用スキルの可視化）

### 変更

- **`ultrathink` が対話端末で Opus 5.5 / Sonnet 5.5 / Haiku 5.5 / Fable 5.1（Anthropic API 経由）のターンを xhigh effort で実行**。応答中に入力するとそのターンの残りを引き上げ。レインボー表示は effort を実際に上げられる場面のみ（引用・ファイルパス内は対象外）
- **モデル名・ID から効果のないモデルの `[1m]` サフィックスとラベルを廃止**（サフィックス指定は引き続き受理）
- **`DISABLE_COMPACT`（settings / mod の `$.env.set`）が compaction を無効化する方向のみに**（再有効化には使えない）
- **Bedrock / Mantle / Vertex / Foundry のモデル設定を downloads.claude.ai の署名付きファイルから読み込むように**（`CLAUDE_CODE_MODEL_CATALOG=off` で無効化）
- `--output-format json` / `stream-json` が DEL・C1 制御文字・Unicode 書式文字を `\uXXXX` エスケープで出力（パース後の値は不変）
- `CLAUDE_CODE_SYNC_SKILLS` 設定時（feature-flag 取得オフ）に同一マシン上の他セッションが取得した 10 分以内の claude.ai スキル一覧を再利用
- settings の権限ルール起動時警告がルール変更まで 1 ユーザー 1 回表示に
- agent ビューの Ctrl+D が空入力で 2 回押し終了に統一

### 改善

- Pro / Max アカウントの起動高速化（直近 1 時間以内の起動でネットワークリクエスト 2 件をスキップ）
- compaction でモデル応答にサマリがない場合、会話を置き換える前にサマリを再要求
- タイムアウトに達したシェルコマンドが途中出力を表示し、バックグラウンド継続中であることを明示
- [Code Review] 一時的なサーバー障害でセッション起動に失敗したレビューを 1 回自動リトライ

### 修正

- CLAUDE.md に非常に長いリスト項目があると起動・ファイル読み書き後に長時間フリーズする問題
- **`SubagentStop` フックが実行中サブエージェントごとに毎分 2 回程度実行される問題**（完了時 1 回に）
- **サブエージェントが起動後に接続完了した MCP サーバーのツールを使えない問題**
- **自動 compaction 直後に編集済み MEMORY.md / CLAUDE.md の古い内容が見える問題**
- 標準コンテキストのセッションがリクエスト 200K トークン超過時に「Usage credits required for 1M context」で停止する問題（compact して継続）
- `claude -p` / SDK セッションのトランスクリプト保存順序・取り消し済みメッセージの残存
- 数千行規模の Write / Edit 後の最大 5 秒ストール＋「0 lines changed」誤報告
- サブエージェントの isolated worktree が、起動したバックグラウンドサブエージェント作業中に削除される問題
- auto mode のバックグラウンドエージェントが自シェル待機のたびに新メインターンを開始する問題
- API が再試行不可とマークしたリクエストのリトライでターンが長時間保留される問題（`CLAUDE_CODE_RETRY_WATCHDOG` では無期限）
- `/code-review` 等サブエージェント実行スキルがクラウド / バックグラウンドセッション再起動時に二重実行される問題
- Linux: `--plugin-dir` フォルダが追加ディレクトリでもあり `permissions.blockReadsOutsideWorkingDirectories` 有効時に sandboxed Bash が `bwrap: Can't create file` で失敗する問題

## v2.1.310 (2026-10-23)

**Monitor ツール / プラグインモニターが Bedrock・Vertex・Foundry でも利用可能に**

### 新機能

- **Monitor ツールとプラグインモニターが Bedrock / Vertex / Foundry、テレメトリ・非必須通信無効時にも利用可能に**。長時間フォアグラウンド sleep のブロックも同環境へ拡大
- [Cloud sessions] Enterprise カスタムロールに Cloud sessions / Remote Control 権限を追加（Owner がロール別にアクセス制御可能）

### 変更

- 非対話セッションで MCP ツール呼び出しが elicitation 未回答のままタイムアウトした際のエラーを改善（回答が来なかったこと・再呼び出し不要であることをモデルに伝える）

### 修正

- `effort-2025-11-24` beta 値や会話途中 system メッセージを拒否するゲートウェイ配下でリクエストが失敗する問題（これら抜きでリトライ）
- `cleanupPeriodDays` が極端に大きい値の際にバックグラウンドクリーンアップが貼り付け画像等の新しいファイルを削除する問題
- 「Prompt is too long」後の compaction が base64 / SVG 等の高密度テキストを残しすぎて再失敗する問題
- Windows: Git Bash 不在時に引用符のみの PreToolUse / PermissionRequest フックコマンドがツール呼び出しを素通しする問題

## v2.1.309 (2026-10-22)

**`sed -i` の編集プレビュー廃止・`claude ultrareview` の workspace trust 必須化・bypass mode の危険 `rm` 即時拒否**

### 変更

- **`sed -i` が標準 Bash プロンプトで書かれた通りに実行される**（ファイル編集プレビューのシミュレーション廃止）。他の Bash 編集同様 `/rewind` の復元対象外に
- **`claude ultrareview` が workspace trust を必須化**: 端末では確認、非対話では拒否。スクリプトは `--trust-workspace`（値なし）または `CLAUDE_CODE_DISABLE_ULTRAREVIEW_TRUST_CHECK=1`
- **Desktop / VS Code の bypass permissions mode で危険な `rm` / `rmdir` を書き換えヒント付きで即時拒否**（無人セッションを止めないため）
- サンドボックス除外コマンドが、サンドボックス有効だが起動不可の際に write-list パスへの書き込み前に確認するように（サンドボックスなしフォールバックは拒否）
- worktree の作成・再利用で git がオンデマンドのオブジェクト取得をしないように（partial clone は先に取得）
- dataviz スキルが APCA をテキストコントラスト指標として受理（AA 準拠必須箇所は WCAG 2 維持）
- `/claude-api` スキルが Managed Agents サブエージェントチームを `multiagent_20261001`（dynamic workflows 既定有効）で構築するように

### 修正（62件から抜粋）

- **macOS / Linux のサンドボックス Bash がシェル起動ファイルを各コマンド前にサンドボックス外で実行していた問題**
- **サンドボックスコマンド・自動承認編集が `--mcp-config` で渡した MCP 設定ファイルを変更できた問題**
- macOS サンドボックス `denyWrite` glob が symlink 経由の実パスに適用されない問題
- 無効化済み MCP サーバーが print / SDK セッションで後続の権限プロンプトにより再接続される問題
- リダイレクトの open 失敗があり得るコマンドが設定した変数を Bash 権限チェックが信用する問題
- `cd` がラップ・プレフィックスされた複合コマンドの git 実行で権限プロンプトが出ない問題
- サブシェルを含むコマンドで `Edit(path)` deny ルールが Bash リダイレクトをブロックしない問題
- 巨大なネスト CLAUDE.md 配下のファイル読みで compaction が繰り返される問題（サイズ上限超の nested CLAUDE.md は先頭のみロード）

## v2.1.308 (2026-10-22)

- バグ修正と信頼性改善のみ

## v2.1.307 (2026-10-21)

**`/claude-api api-version`・OTel `safety_event`・`@claude review stop`**

### 新機能

- **`/claude-api api-version`**: Claude API コードを API version `2026-10-21` へ移行
- **OpenTelemetry `claude_code.safety_event`**: 権限ルール / auto mode / 安全チェック / フック / サンドボックスが停止・確認・差し戻したツール呼び出しごとに記録
- [Code Review] **`@claude review stop`**（`off` / `pause` も可）: PR の `@claude review always` 購読を解除

### 変更

- `axScreenReader` 設定と `CLAUDE_AX_SCREEN_READER` が user / managed / `--settings` からのみ適用に（2.1.305 から）
- WebSearch 予算切れ時の通知に「ブラウザ / computer use でも検索エンジンに問い合わせないこと」を追記

### 改善・修正（26件から抜粋）

- **パース不能なツール呼び出しを最大2回リトライ**してからターンをエラー終了するように
- **同時起動した fork サブエージェントに各自の起動がどれかを伝える**ように（他 fork の作業を始めてしまう問題を大幅軽減）
- HTTP MCP ツール呼び出しが接続断で二重送信される問題(読み取り専用・冪等ツールのみリトライに)
- `CLAUDE_CODE_DISABLE_1M_CONTEXT` 設定時に `opus[1m]` 等のエイリアスで model-not-found になる問題

## v2.1.306 (2026-10-21)

- `claude -p` が cloud セッション内で環境変数なし起動時に「Not logged in」になる問題と、多数の MCP ツールを持つセッションで API エラーが「prompt is too long」に化ける問題の2修正のみ

## v2.1.305 (2026-10-20)

**`sandbox.allowNestedUserNamespaces`・`allowedMcpServers` のフィルタ変更**

### 新機能

- **`sandbox.allowNestedUserNamespaces`**: Linux のサンドボックスコマンドにユーザー名前空間作成を許可（Chromium / rootless podman 用）。**サンドボックスのファイル保護を迂回し得る**点に注意
- `CLAUDE_CODE_RETRY_WATCHDOG_USAGE_LIMIT_RECHECK_MS`: 無人リトライモードがリセット前に解除された usage limit に気づく間隔

### 変更

- **`allowedMcpServers` が `env` のみに `${VAR}` を使う `managed-mcp.json` stdio サーバーをフィルタしなくなった**（allowlist 外のものがアップグレードでロードされる。止めるには `deniedMcpServers`）
- 組織の managed settings が `allowManagedPermissionRulesOnly` の場合、Claude Desktop がパスマウントするプラグインの `allowed-tools` を保持しないように
- `/usage` の警告が発生源を名指す1行の修正提案になり `f` で適用可能に（VS Code / `/doctor` にも表示）

### 修正（22件から抜粋）

- **tool search を拒否するエンドポイント / ゲートウェイ配下（Vertex / Bedrock 等）で全リクエストが失敗する 2.1.304 リグレッション**（tool search なしでリトライ）
- bare リポジトリの新規 worktree がローカル HEAD から開始されることがある問題＋未変更サブエージェント worktree の未クリーンアップ
- cloud セッション / SDK の `setMcpServers` で渡した MCP サーバーが同名の自前設定サーバーに置き換わる問題
- Workflow resume が完了済み `pipeline()` / `parallel()` エージェントをジャーナルから返さず再実行する問題

## v2.1.304 (2026-10-19)

**`/auto-mode-setup`・Code Review レビューレベル・compaction 後のスキル一覧再送・tool search がカスタムゲートウェイでも既定有効**

### 新機能

- **`/auto-mode-setup`**: プロジェクトと直近セッションを読んで auto mode に環境を教えるガイド付きセットアップ（Bedrock / Vertex / Foundry / gateway / テレメトリ無効でも利用可）
- **`/claude-api managed-agents-secure`**: Managed Agents エージェント設定を Anthropic の security guide と突合（変更なし）
- mod の `tool.check` 回答に `decider: "person"`（権限ダイアログ / ホストコールバックのみが承認可能）、イベントに `e.isReadOnly`
- Pro / Max プランで非アクティブ会話の resume が 5 時間 usage limit の大きな割合を消費する場合の警告
- [Code Review] **レビューレベル（Quick / Standard / Deep）を組織・リポジトリ単位で設定可能に**＋GitHub 組織の全リポジトリ（後から追加されたものも含む）を一括レビュー対象化するオプション

### 変更

- **tool search がカスタム `ANTHROPIC_BASE_URL` 配下でも既定有効に**（400 / 422 は tool search なしでリトライ）
- **compaction 後にスキル一覧をモデルへ再送。`/reload-skills` は新規・変更スキルのみ送信**
- **スキルフックの上限: 1 ソース（リポジトリ / 自分のフォルダ / プラグイン）あたり 1,024 フック・16,384 matcher 文字 / セッション**
- mod の `settings.read` フックが各設定レイヤを受け取りマージ済み設定を書き換え可能に（managed mod で組織設定を上限化できる）
- plugins-only フックポリシー下でフックが除外されたスキルは `allowed-tools` も付与されない

### 修正（43件から抜粋）

- **`claude --worktree` が detached HEAD / 別ブランチ時に確認なしで worktree とブランチを削除しコミットを失い得た問題**
- プラグインがサブエージェント起動により headless 実行を `--max-turns` / Stop / 入力終了後も継続できた問題
- LLM ゲートウェイ配下の `context_management: Extra inputs are not permitted` エラー（フィールドなしで再送）
- `/rewind` 後にスキルがモデルに列挙されなくなる問題
- 自己ペース `/loop` の 1 時間上限 wakeup がプロンプトキャッシュ失効直後に発火する問題

## v2.1.303 (2026-10-18)

- バグ修正と信頼性改善のみ

## v2.1.302 (2026-10-16)

**fork サブエージェント全面既定化・`claude -p` / SDK の既定 permission mode 変更・`CLAUDE_CODE_AUTO_MODE_MODEL`**

### 新機能

- **`CLAUDE_CODE_AUTO_MODE_MODEL`**: クライアント側 auto mode 分類器のモデルを選択（サーバー側には影響しない）
- `/config` に **Idle compaction** 行（アイドルコンパクションのオン / オフ）
- `/design-sync` / `/design-login` に standalone Claude Design（claude.ai/design）が 2026-12-14 に終了する旨の通知

### 変更

- **`claude -p` / Agent SDK が permission mode 未指定時、サードパーティプロバイダ・テレメトリ無効・新規インストールでは `default` モード開始に**（`--permission-mode auto` で従来動作）
- **fork サブエージェント（`subagent_type: "fork"`）が `claude -p` / SDK / Desktop / VS Code でも既定有効に**（`CLAUDE_CODE_FORK_SUBAGENT=0` で無効。`claude mcp serve` は非提供）
- **Desktop / VS Code のメイン会話サブエージェントは常にバックグラウンド実行に**（端末と同様）。サブエージェント自身の Agent 呼び出しは `-p` / SDK / Desktop / VS Code で既定フォアグラウンドに
- prompt / agent フックは同一イベント最大 12 並列に（残りは待機）
- 多数プラグイン有効時の起動時間を改善（特に Windows）

### 修正（43件から抜粋）

- ターン停止時に compaction 中だと「Prompt is too long」になる問題
- Read ツールが任意サイズの画像・画像名のパイプ / デバイスを全量メモリロードする問題（128 MB 超の画像ソースは拒否）
- mid-session 追加ツールの ToolSearch / compaction 後再ロードでプロンプトキャッシュミスする問題
- API が MCP ツールの入力スキーマを拒否すると全ターン 400 になる問題（以後そのツールをパラメータなしで送信）

## v2.1.301 (2026-10-15)

**unattended リトライの usage limit 上限・vim `%` モーション・OTel `tool_decision` 拡充**

### 新機能

- **`CLAUDE_CODE_RETRY_WATCHDOG_MAX_USAGE_LIMIT_WAIT_MS`**: 無人リトライモードがリセットの遠すぎる usage limit で待たずにリクエストを終了
- vim mode に `%` モーション（対応括弧ジャンプ。d/c/y と組み合わせ可）
- OTel `tool_decision` イベントに `classifier_verdict` / `permission_mode` / `classifier_category`（auto mode 分類器の判定を権限ルールと区別可能に）
- mod の `Input` に `rows`（複数行テキストフィールド）
- [VSCode] LaTeX 数式レンダリング（`$$` / `\[…\]` / インライン `$…$`）

### 改善・修正（37件から抜粋）

- **コンテキストウィンドウの小さいモデルへの切替時、長すぎる会話を前モデルで先に要約**するように
- `fable`（`best`）エイリアスが組織に最新 Fable 非提供時にエラーになる問題（前世代 Fable で 1 回リトライ）
- `WorktreeCreate` フック作成の worktree が未 push コミット保持の可能性があっても終了時に確認なしで削除される問題
- plan mode が PreToolUse / mod `tool.check` フックの allow した書き込み（MCP ツール / ファイル / シェル）を実行してしまう問題 ※changelog 上は 2.1.299 掲載
- 引数名が非常に多い / 長いスキル・コマンドの起動が数秒止まる問題（先頭 64 個・各 64 文字まで充填）

## v2.1.300 (2026-10-14)

**`/advisor` が Claude Platform on AWS に・OTel GenAI 属性・トランスクリプトへのリクエスト全記録**

### 新機能

- **`/advisor` が Claude Platform on AWS で利用可能に**（`/advisor` / `advisorModel` / `--advisor` で選択。`CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` で無効）
- OTel トレーススパンに GenAI semantic-convention 属性（`gen_ai.provider.name` / `gen_ai.conversation.id` / `gen_ai.tool.name` / `error.type` 等）
- `api_request` イベントに `cache_creation_5m_tokens` / `cache_creation_1h_tokens`（キャッシュ書き込みを lifetime 別に分割）
- mod: prompt decorations の `virtualText`、`$.ui.view({ agentId })`（エージェントのトランスクリプトをメインビュー表示）、`agent.spawn` フックでワークフローエージェントの `prompt` / `model` 書き換え、`prompt.change` フック
- [Claude Tag] Slack Connect チャンネル対応（既定オフ）・コネクタ承認の Allow once / Deny プライベートカード・Slack ボイスクリップのトランスクリプト読み取り

### 変更

- **ローカルセッショントランスクリプトに各 API リクエストの system prompt・ツール・パラメータも記録**（共有トランスクリプトでリクエストを正確に再現可能に）
- api.anthropic.com への大型リクエストはテレメトリ無効でも gzip 圧縮（`CLAUDE_CODE_GZIP_REQUEST_BODIES=0` で無効）
- フックの `updatedInput`（PreToolUse / PermissionRequest）がモデル入力と同様に検証されるように（未知キーは除去、ツールが拒否する入力は呼び出し拒否）
- `claude remote-control` の `--sandbox` / `--no-sandbox` フラグ削除（無効だった。settings の `sandbox.enabled` を使用）
- 終了時にバックグラウンドコマンドが停止要求後 1.5 秒で強制 kill されるように

### 修正（59件から抜粋）

- サンドボックスシェルコマンドが `--plugin-dir` フォルダ（サンドボックス外で再ロード・実行されるコード）へ書き込めた問題
- スクリプト内で実行時組み立てされる `rm` への過剰プロンプト（`CLAUDE_CODE_STRICT_INLINE_SHELL_RM_PROMPT=1` で従来動作）
- エージェントフックが `model` を無視する問題（エイリアス解決・サブエージェントモデルによる上書き排除・利用不可モデルは呼び出し元へフォールバック）
- reftable リポジトリでの `--worktree` 失敗・ブランチ「.invalid」表示

## v2.1.299 (2026-10-14)

**アイドルコンパクション・MCP allow ルール厳格化・`UserPromptSubmit` フックのスキル展開前実行・131 バグ修正**

### 新機能

- **アイドルコンパクション**: 200K+ トークンの会話を約 54 分放置すると 1 時間プロンプトキャッシュ失効前に自動 compact。`CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS` で閾値変更、settings.json の `"idleCompaction": false` で無効（v2.1.290+ が必要）
- **`CLAUDE_CODE_DISABLE_FILE_MENTIONS`**: `@` ファイルメンションを内容でなくパスとして渡す（モデルがファイルツールで読む）
- `/usage` に max effort / workflows / always-on context / 大型ツール結果の警告
- `/effort` / `/fast` を agent view から新規セッションの既定として設定可能に
- `claude plugin eval` に `--disallow-tools` / `disallowed_tools`（Agent 等の組み込みツールを eval から除外）
- bypass permissions が利用可能な際に plan mode がほとんどの編集・コマンドを確認しない旨の初回通知
- mod: `$.prompt.media`（managed mod がプロンプト添付画像 / 文書のバイト列を読める）、`$.session.identity()`、`Text` の `size` / `weight` / `mono` / `tabular`、`session.append` の `queue` ドア

### 変更

- **MCP allow ルールが名指ししたサーバーのみに適用**: `mcp__a` は `a__b` / `a_` を許可しない。サーバー名に `__` を含む場合は `mcp__<正規化名>__*` と書く。**agent `tools:` リストも同様**
- **`UserPromptSubmit` フックがスキル / カスタムコマンド展開前に実行**（プロンプトをブロックすると埋め込みシェルコマンドも停止）。スキル自身の frontmatter `UserPromptSubmit` フックは起動プロンプトの次から
- **ファイル / フォルダ名に不可視文字・方向転換文字・`<` `>` を含むスキル・コマンドはリネームまで非提供に**
- Anthropic 第一者 MCP サーバー（api.anthropic.com）のツール説明・サーバー指示が 4,096 文字で切られず全文到達
- cloud / Remote Control の MCP コネクタが MCP protocol 2026-07-28 を既定ネゴシエート（`MCP_PROTOCOL_NEGOTIATION=legacy` でオプトアウト）
- プラグインフックがブロック可能なアクションは、フックへの受け渡し・回答返却が不可能な場合に素通りでなく拒否に
- 終了時に表示される resume コマンドがセッション名でなく ID を使用（セッション名由来のコマンド実行を防止）
- `turn.start` mod フックがサブエージェント・チームメイトのターンも対象に（`e.agentId` で区別）
- auto mode の Cowork cloud セッションで `PermissionRequest` フックによるシェルコマンド / サブエージェント承認が不可に

### 修正（131件から抜粋）

- **plan mode が PreToolUse / mod `tool.check` フックの allow した書き込みを実行する問題**
- **`SendMessage` が CLI 再起動・セッション resume 後にサブエージェントを名前で見つけられない問題**
- 第三者ゲートウェイ（`ANTHROPIC_BASE_URL`）の API キーが feature flag / 起動 / fast mode / プロフィール / フィードバックリクエストに載る問題
- `__proto__` キー除去により mod の `tool.check` ガードがすり抜けられる問題
- macOS サンドボックスが symlink 経由で denied パスを実パスで読み書きできる問題
- UTF-16LE（BOM 付き）の Read 文字化け、Write の BOM 欠落・Shift-JIS / GBK / Windows-1252 / UTF-16BE の暗黙 UTF-8 変換（拒否に変更）
- 出力トークン上限で切れた応答が非ストリーミングフォールバック後に無言でターン終了する問題

## v2.1.296 (2026-10-09)

**サブエージェントの `autoCompactWindow`・Read `allow_large`・ワークフロー専用サブエージェントモデル・MCP 説明既定上限 4,096 文字**

### 新機能

- **サブエージェント frontmatter / `--agents` 定義に `autoCompactWindow`**: サブエージェントをメイン会話のウィンドウより早く auto-compact させられる
- **`CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL`**: Workflow ツールの全エージェントを 1 つのモデルで実行（ワークフロー外のサブエージェントは各自のモデル維持）
- **`CLAUDE_CODE_OVERLOADED_RETRY_MAX_DELAY_MS`**: overloaded（529）リトライのバックオフ最大遅延を延長（v2.1.292 の `..._BASE_DELAY_MS` と対）
- **Read ツールに `allow_large` オプション**: コンテキストに残量があれば、既定上限（25,000 トークン / 256 KB）超えのテキストファイルを 1 回で全読みできる。サイズ判定はコンテキストウィンドウ残量に対して行われる。画像・PDF・ノートブックは対象外
- **Claude apps gateway の `managed.policies[]` に `code` キー**: `cli` と同じ設定を Claude Desktop の Code タブにも適用。`desktop` と並べると Desktop の gateway モードが有効化される
- `/plugin` に、同名の他プラグインによってフックが除外されたプラグインへの注記を追加
- [Cloud sessions] self-hosted 環境の Activity タブの Sessions / Runners 一覧に複数選択可のステータスフィルタ
- [Claude Tag] Claude Tag Admin 権限者が Activity ページの Memory タブでワークスペース / チャンネルメモリファイルを作成・編集・削除可能に

### 変更

- **最初からプロンプトに載る MCP ツール説明・サーバー指示の既定上限が 2,048→4,096 文字に拡大**（tool search 経由の 16,384 文字は v2.1.295 から）
- **Sonnet 5.5 のキャッシュ読みを $0.10/Mtok に値下げ**（従来 $0.20。`/cost`・status line・`--max-budget-usd`・SDK のコスト値に反映）
- `←` でセッションをバックグラウンドに移す際、進行中のターン / `!` コマンドは見えないまま完走せず停止するように
- [VSCode] `@browser` 接続セッションを含む全セッションで Claude in Chrome がブラウザ操作前に確認するように（サイトのセッション許可で再確認は止まる）
- バンドル dataviz スキル更新（ライトモード第7系列の紫を明るく、ダークモードのプライマリテキストを柔らかく、y 軸ラベルの 1K 形式）

### 重要な修正

- **managed settings の `PreToolUse` フックが `"continue": false` で deny / managed `prompt` フックがブロックした際、呼び出し拒否のみでターンが終了しない問題**
- **managed settings の PostToolUse フックの `updatedMCPToolOutput` が一部セッションで未適用の問題**
- **ヘッドレスセッションが、ディレクトリ変更やプラグインリロード後に、そのフォルダで無効化済みの `.mcp.json` / プラグイン MCP サーバーを起動する問題**
- `forceLoginMethod: "gateway"`（`forceLoginGatewayUrl` なし）の managed settings 下で保存済み gateway サインインが無視される問題（2.1.295 リグレッション）、および `allowedProviders` に `"gateway"` を返す gateway がユーザー settings でその gateway を指定するマシンを締め出す問題
- **`BASH_ARGV0` シェル変数を代入して使うコマンドが Bash 権限チェックで自動承認される問題**（承認プロンプトを出すように）
- **非 UTF-8 ファイル（Windows-1252 / Shift-JIS / GBK）への Edit / NotebookEdit が非 ASCII 文字を全て置き換えてしまう問題**（当該編集は拒否に変更）
- プラグインヒントタグに似たテキストを含むフック出力が改変される問題
- 共有トランスクリプト / デバッグログのシークレット redaction が、値なしキーに続く値（シェル文字列内の JSON 含む）を見逃す問題
- Esc / 割り込みが `UserPromptSubmit` フックや mod の `prompt.submit` フック中に、ヘッドレスセッションを終了・入力済みプロンプトを消去・未チェックのプロンプトを通過させる問題
- Haiku 5.5 等 adaptive thinking 専用モデルのトークンカウントが一部 gateway 背後で失敗 / 他所で budget thinking として計上される問題
- resume したサブエージェントに、セッションシャットダウンで中断されたツール呼び出しを「ユーザーが拒否した」と伝える問題
- ワークフロースクリプトの深いネスト値の暗黙切り詰め、`$` served メソッドの作業ディレクトリ誤り、`$.agent.register` のリロード済み mod からの受理等の mods / workflow 修正
- Windows: 約 1 KB 超の PowerShell コマンドが常に権限プロンプトになる問題（allow ルール・read-only 判定が 32 KB まで適用）、stdio MCP サーバーのシャットダウン時 force-kill（stdin close→300ms 待ち→kill に）、GitHub `owner/repo` プラグインの SSH 鍵なしマシンでの install 失敗（HTTPS リトライ）、Git Bash の `rm -rf /c/Users/<name>` が bypass permissions モードで確認なしの問題
- [Claude Tag] 括弧入り URL のリンク切れ、hex 色に見える 6 桁数字への色スウォッチ、プラグイン確認カードの ID 表示、self-hosted runner 移動時の返信消失等
- [Code Review] PR のチェックが完了後も「in progress」のままになる問題

## v2.1.295 (2026-10-08)

**フックの fail-closed 化（`onFailure: "block"`）・サブエージェントのスキルプリロード上限・tool search の MCP 説明上限拡大**

### 新機能

- **command / HTTP フックに `onFailure: "block"`**: フックが起動できない・タイムアウトした・想定外の exit code で終わった場合に、アクションを通さずブロックする。ポリシーフックの fail-closed 化が可能に（従来は非ブロッキングエラー扱いで素通りだった）
- **OSC 7501（Program Status Protocol）対応**: 対応端末が Claude Code の状態（作業中 / 入力待ち / 完了）を表示できる
- **`CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS`**: 無人リトライモード（`CLAUDE_CODE_RETRY_WATCHDOG`）が 429 / 529 を待つ時間の上限
- **`forceLoginMethod: "gateway"` / `forceLoginGatewayUrl`**: managed settings のないマシンでもユーザー settings で設定でき、`/login` が指定の Claude apps gateway を開く
- `claude -p` が最終ターン後も開いたままのとき、何を待っているかを stderr（端末時のみ）に表示
- `claude plugin install` / `enable` / `disable` / `marketplace add` が書き込み先 settings ファイルのロード不能を警告。`plugin validate` は README にインストール行がない場合に貼り付け用の行を提示（exit code は不変）
- mods: `$.ui.notify`（ネイティブ通知）、`Button` が子要素（文字列・`Text`）を受け付け
- ゲートウェイ系: upstream ごとの `models` リスト（ワイルドカード `*` 可）、`timeouts.upstream_ttfb_ms`（ストリーム開始までの上限）、`inference` 監査イベントに `upstream_request_id`、成功レスポンスに `request-id` ヘッダ

### 変更

- **tool search 経由でモデルがロードする MCP ツール説明の切り詰めが 2,048 → 16,384 文字に拡大**
- **サブエージェントの `skills` フィールドからのプリロードは最大32スキル・各1回に制限**（Skill ツールを持つサブエージェントは残りも呼び出し可能）
- アタッチ済みバックグラウンドセッションのアイドルプロンプトでの Ctrl+C は保留中の `/loop` wakeup を残す（2度押しでデタッチしループ継続。停止は Esc）
- claude.ai コネクタが既定で MCP プロトコル 2026-07-28 をネゴシエート（`MCP_PROTOCOL_NEGOTIATION=legacy` でオプトアウト）
- WebSocket（`ws`）MCP サーバー: 16 MiB 超のメッセージはパースせず接続を閉じる（他トランスポートと同じ上限に）
- mods がツール実行後に結果を拒否した場合、「ツールは実行されプラグインが結果を保留した」と表示されるように

### 修正（ハーネス観点の主要分）

- **`[1m]` モデル: ゲートウェイ / Bedrock / Vertex / Foundry が context-1m beta を拒否すると全リクエストが失敗していた問題（beta なしで再送するように)**
- **`claude -p` のテキスト出力が、バックグラウンド作業による別ターン開始時に前のターンのレスポンスを落とす問題（各ターンの応答をターン終了時に出力）**
- **スキルの `allowed-tools` / `effort` が応答ストリーム終了前に Skill ツールが完了すると落ち、`-p` でスキルの Bash コマンドが拒否される問題**
- **リモート MCP: 15秒超の断から再接続しない / 接続直後に切るサーバーへタイトループ再接続する問題（バックオフ化・最大30秒）**。サーバーのエラー応答にネットワークエラー名が含まれると切断される問題、ページネーションカーソル繰り返しサーバーへの同一ページ20回要求も修正
- **Edit が mtime 不変のまま内容が変わったファイルを「既読」と扱う問題**
- **複数行で JSON を出力する async フックの出力が無視される問題**
- Grep の `-l` / `-c` / `-r` フラグ付き呼び出しが失敗する問題、Bash ツールが `description` でなく `command_description` を渡されると失敗する問題
- `--tools` / `--restricted` が起動後に登録されるビルトインツールに適用されない問題
- MCP ツールが返す CSS / JS / XML が .bin 保存され Read 拒否される問題
- 圧縮直前の `/rewind` 後プロンプト喪失・削除ターン復活、スケジュールタスクの rewind / Esc 後の復活・喪失
- `/plugin` の Errors タブがロード失敗マーケットプレースを確認なしで削除しプラグインをアンインストールする問題
- Claude in Chrome: `host:80` で書いた site deny ルールが plain `http://` ページに適用されない問題
- 長大行・大量空行・未閉鎖文字列のシンタックスハイライトで端末が数秒〜数分フリーズする問題
- xhigh / max effort で Web 検索と `agent` フック評価が大幅に遅くなる問題

## v2.1.294 (2026-10-08)

**指示文で書いた prompt / agent フックの判定修正**

- **`prompt` / `agent` フックを指示文で書いた場合（「〜なコマンドをブロック」等）に、ブロックすべきものを許してしまう問題を修正**
- Stop / SubagentStop の指示文 `prompt` フック（「ビルドが壊れていたら続行」等）の判定を改善し、Claude が早期に停止しにくくなった

## v2.1.293 (2026-10-07)

**Claude Haiku 5.5 追加・subagentStatusLine の agentType・mods isDeferred・ルールロード/圧縮まわりの重要修正**

### 新機能

- **Claude Haiku 5.5（`claude-haiku-5-5`）追加**: Anthropic API の既定 Haiku モデルに。1M コンテキスト、$0.10/$0.50 per Mtok（100K 超プロンプトは $0.50/$2.50）
- **`subagentStatusLine` ペイロードに `agentType`**: ステータスラインスクリプトがカスタムサブエージェント種別を判別可能に
- **mods: `$.tool.register` に `isDeferred`**: `false` を指定するとツールスキーマが tool search の裏ではなく最初からプロンプトに掲載される

### 修正（重要）

- **path-scoped rules・ネストした CLAUDE.md が、Claude が Read ツールでなく Bash の単一ファイル cat / head / tail / sed -n / grep でファイルを見たときにロードされない問題を修正**
- **コンテキスト圧縮直前の自分の最終アクションを圧縮後に完了済み扱いし、完了済みの作業を取り消し・やり直すことがある問題を修正**
- HTTP MCP 接続が送信済みリクエストをクローズまで保持し続けるメモリリークを修正
- `claude agents` が bypass permissions を提案しながら、同意が `.claude/settings.local.json` / `--settings` ファイルのみに保存されているとバックグラウンドセッションがそれを無視していた問題を修正（先に同意を求め、bypass を無視するセッションには常時表示の注記）
- mod の `classic.*` イベントフックが plugin hooks worker の再起動中にスキップされ、settings フックのみで応答していた問題を修正
- `claude plugin test` が `$.session.append` を呼ぶ mods で失敗する問題を修正。テストは新設の `mock.session` で追記行を読み戻せる
- `claude plugin eval` が Docker Desktop のある Mac（`~/.docker/bin` 配下のリンク）で Bash 付与ランを全拒否する問題を修正。拒否時は credential store のどの部分がリンクを保持していたかを表示
- ホスト・権限ルール・`--tools` で `SendMessage` が外されたセッション（再開セッション含む）で、サブエージェントへの継続・メッセージ送信を案内してしまう問題を修正。サブエージェント / `--agent` セッションが自分のツールリスト外というだけで「セッション全体で無効」と案内される問題も修正
- claude.ai 同期スキルの編集済み description が新しい会話 / `/clear` までモデルに届かないことがある問題を修正
- Windows: ステータスライン・フック・シェルコマンドの停止が、同じプロセス ID を再割り当てされた無関係プロセスを終了させることがある問題を修正
- `claude purge` が削除できないファイルで黙って止まる問題を修正（残りを削除し、削除できなかったものを列挙して exit 1）

### 変更・取り消し

- **auto モードの拒否メッセージ変更（2.1.281 の「拒否はコマンド単体でなく結果に及ぶ」通知）を取り消し**
- 2.1.290 の「コンテナ再起動で `/loop` wakeup・スケジュールタスクを失ったクラウドセッションへの通知」修正を取り消し（セッションはスリープしたまま）
- claude.ai スキル同期のチェック間隔: セッション未使用時は約10分→約40分に
- モデルに通知するエージェント一覧・MCP サーバー一覧の順序: 非 ASCII 文字を含む名前が ASCII 名の後に
- OpenTelemetry `claude_code.at_mention` ログをプロンプト読み取りごとにエージェント100件・MCP リソース100件までに制限
- アーティファクト: ライブラリのバージョンピンを「2週間以上前の正確なバージョン」に

### Claude Tag / Code Review

- [Claude Tag] Enterprise Grid の共有チャンネルでの「ワークスペース未設定」誤表示、チャンネル設定変更中のタスク中断、ルーチンの別ラン起動、Google コネクタ表示などを修正。チャンネルルール上限が各ワークスペース / 組織全体ページとも 20→50 に
- [Code Review] Add a repository ダイアログが追加できなかったリポジトリと理由（GitHub write 権限不足等）を列挙するように

## v2.1.292 (2026-10-06)

**plugin install の --marketplace・Agent ツール effort パラメータ・mods API 拡張・権限セキュリティ修正多数**

### 新機能

- **`claude plugin install --marketplace <source>`**: 必要ならマーケットプレースを追加（`claude plugin marketplace add` と同じポリシーチェック下）してからそのマーケットプレースのプラグインをインストール
- **Agent ツールに `effort` パラメータ**: 呼び出し側が指定した effort レベルでサブエージェントを実行
- **`CLAUDE_CODE_OVERLOADED_RETRY_BASE_DELAY_MS`**: overloaded（529）リトライのバックオフ基準遅延を延長する環境変数
- **mods API 拡張**: ①`prompt.autocomplete` イベント（プロンプト欄のオートコンプリート一覧に mod 独自の行を追加）、②`$.model.complete` がプロンプトキャッシュ対応（`prompt` / `system` がテキストブロックの配列を受け、ブロックに `cache: true` を付けるとそこまでのリクエストをキャッシュ）、③`agent.spawn` フックにワークフローエージェントが run・index 付きで渡り、mod が拒否可能に
- Artifact ツールのリスト改善: 公開アーティファクトの総数が見え、一度に最大 200 件リスト可能（従来 50 件）

### 修正（セキュリティ・権限）

- **ネットワーク（UNC）パスのファイル読み取りで PreToolUse フック承認・auto モードが権限プロンプトをバイパスしていた問題**
- sandbox 化されたコマンドが `/ultrareview` アップロードのステージングコピー（`~/.claude/seed-admin`）を読めた問題
- managed sandbox の read-deny パス（とその横のユーザー deny パス）がセッション中に出現・付け替えされた場合に、内側のプロジェクト grant が落ちず、カバー対象ファイルからの credential injection が止まらなかった問題
- macOS / Windows の notebook / PDF 読み取りで、読み取り中の link 差し替えにより承認外ファイルが返り得た問題
- サーバー管理設定のオンディスクキャッシュ改ざんにより、設定フェッチ失敗中にビルトインポリシープラグインを無効化・差し替えできた問題
- Windows の 8.3 短縮名などの別表記によるホームフォルダ / ドライブへの `rm -rf` が削除として扱われなかった問題
- `permissionMode: auto` のサブエージェント定義が auto モード利用不可時（設定・サーキットブレーカー・非対応モデル）でも auto モードに入っていた問題
- スキル / スラッシュコマンドの `allowed-tools` ルールが、ターン途中で auto / plan モードを抜けた後のターンに復活していた問題

### 修正（その他主要）

- `NO_PROXY` が `HTTPS_PROXY` 設定時に Claude Code 自身の API リクエスト（サインイン・ポリシー・フィードバック・アーティファクト）で無視されていた問題
- one-shot `claude -p` / Agent SDK ランが最終結果の 5 秒後にバックグラウンドコマンドを停止し、scheduled wakeup を落としていた問題（完了まで待つように）
- plan モードが `claude --resume` セッションピッカー / `/resume` からの再開で復元されない問題
- `/resume`・`/branch`・`/clear` 後に作成した保存スケジュールタスクが発火しない問題、タスクファイルへのミリ秒差の 2 連続書き込み後に作成・削除が無視される問題
- バックグラウンドセッションの `/loop` がプロセス再起動後に静かに止まる問題（pending wakeup の喪失）
- mods / プラグインの権限・安定性修正多数: hooks worker 再起動中のツール呼び出しがプラグイン権限フックなしで応答されていた問題、`tool.check` フックの allow 回答がダイアログ必須ツール（質問・プラン承認）をダイアログなしで実行できた問題、4,096 字超の理由を持つ prompt drop / setting deny が無視される問題、組織プラグインがユーザー mod と `$` 名衝突した際に組織側がアンロードされる問題（mod 側をアンロードするよう変更）等

### 改善

- `claude -p` / SDK セッションの起動高速化: 初ターンが HTTP / SSE MCP サーバーの `resources/list` 応答を待たなくなった
- フック出力中の `<system-reminder>` タグをエスケープしてから Claude に渡すように
- strict sandbox モード時、`FOO=bar python3 app.py` のような環境変数プレフィックス付きインタープリタコマンドをプロンプトなしで実行
- 長い箇条書き / 番号付き応答のストリーム・リサイズ・トランスクリプト再表示が大幅高速化
- Ctrl+C ドラフト復元の改善（スラッシュコマンドや送信後もクリアされたプロンプトに Up で戻れる）
- Grep が `path` の代わりに `file_path` を受理、Write / WebFetch / Read が一部の迷子パラメータを失敗にせず無視

ほかに Claude Tag（`!fork` 継続スレッドの出所カード化、`@Claude !status` の説明改善、Enterprise 管理の Allowed domains 編集ボタン等）・Code Review（analytics の期間合計＋リポジトリ別内訳、base ブランチ変更時の再キュー、CLAUDE.md を編集する PR でのベースブランチ版使用）・Remote Control / クラウドセッションの修正多数。

## v2.1.291 (2026-10-06)

**リグレッション修正のみの小規模リリース**

- 2.1.290 でクラウドセッションが権限プロンプトへの回答を取りこぼすことがあった問題を修正
- 2.1.288 で終了時にセッション末尾のメッセージが失われることがあった問題を修正

## v2.1.290 (2026-10-05)

**大型リリース。mods / plugins API 拡張・権限セキュリティ修正多数・WebSearch 予算の時間回復制・Chrome のプロジェクト settings 有効化廃止**

### 新機能

- **mods / plugins API 拡張**: `turn.step` フック結果に `serverToolUses`（API 自身が実行したツール呼び出し＝advisor。id・name・input・開始/終了時刻付き）、プラグインフックの `tool.check` イベントに `agentId`（サブエージェントの権限チェックをメインセッションと区別可能）、mods の `tool.check` が読む question / verdict に `ceiling`（組織が要求する承認レベル）、typings に `ThemeKey` / `Color` 型
- **`claude plugin validate`**: mod がゲーティングサイトに登録する各フックを `.catch` の有無付きで一覧（`--json` では `gatingHooks`）
- **`claude attach <name>` / `claude logs <name>`**: セッション名の一部でも id の代わりに指定可能
- **`/claude-api managed-agents-onboard <url>|<quickstart-name>`**: Managed Agents パターンのセットアップや Console クイックスタートテンプレートの構築
- managed settings がユーザー設定の sandbox allowRead パス・許可ドメインを無視する場合の /status・doctor 警告、managed settings ファイルが管理フォルダ外への link の場合の警告

### 修正（主要・セキュリティ）

- **PreToolUse フックがツール入力を書き換えた後の呼び出しに、一部の権限ルール・安全チェックが適用されなかった問題**
- **`declare` / `typeset` / `export` / `readonly` のプレフィックス変数代入経由の名前で deny / ask ルールがすり抜ける問題**
- **read-only コマンド（`rg`・`git grep` 等）の引数がシェルのワイルドカード展開を伴う場合や、zsh が bash と異なって解釈する変数名を持つコマンドの自動承認を廃止（承認プロンプトに変更）**
- **heredoc をパイプするサンドボックスコマンド（`cat <<EOF | python3`）・sandbox auto-allow 下の Monitor ツールコマンドの権限チェックすり抜け修正**
- **symlink の読み取り中差し替えで承認外ファイルを返せた問題（macOS / Windows の画像読み取り、read ブロック・`--restricted` 下の @メンション）**
- **`permissions.blockReadsOutsideWorkingDirectories` / `Read` deny 下で、作業ディレクトリ外へ symlink されたプロジェクト CLAUDE.md・rule・AGENTS.md がロードされた問題**
- Read deny ルールがペースト / ドラッグされた画像パスや @メンションフォルダのファイル一覧に適用されなかった問題
- `pyright` を read-only コマンド扱いから除外（実行前に承認を要求）
- `disableClaudeAiConnectors` / `allowedMcpServers` の URL ルールが `.mcp.json`・プラグイン・エージェント宣言の一部 MCP エントリに適用されなかった問題
- ユーザーインストール mod が組織プラグインをアンロードさせたり組織ガードのチェックをスキップさせたりできた問題（当該 mod 側をアンロードするよう変更）
- バックグラウンドワーカーが bypass-permissions 免責事項の同意なしに respawn 時 `--allow-dangerously-skip-permissions` を適用していた問題

### 修正（その他の主要）

- compaction 後に `/loop`・リマインダー等のスケジュールタスクが resume で復活しない問題、フォアグラウンド設定タスクがバックグラウンド移行後に発火しない問題
- WebFetch が 100,000 字超のページテキストを黙って切り捨てていた問題（未読量を通知し `offset` で続き読み可能に）
- 非英語名フォルダのスキルが SKILL.md 内の名前で見つからない問題（スキル一覧に両方の名前を表示）
- resume されたサブエージェント・チームメイトが実行中メッセージ受信後に thinking とプロンプトキャッシュを失う問題

### 変更

- **インタラクティブセッションの WebSearch 予算を時間回復制に**（100回/時。`CLAUDE_CODE_WEB_SEARCH_REFILLS_PER_HOUR` でレート設定、0 で無効。従来は 200 回で打ち切り）
- **Claude in Chrome をプロジェクトの settings ファイルからは有効化不可に**（`--chrome` / `/chrome` / ユーザー settings を使用）
- `CLAUDE_CODE_DISABLE_ATTACHMENTS` をリポジトリの `.claude/settings.json` / `.local.json` からは設定不可に（シェル・ユーザー・managed settings は可）
- `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` が起動時の接続ウォームアップもスキップするように
- `/code-review` medium effort がチューニング済みレビュー設定のないモデル（Opus 5.5 / Sonnet 5.5 含む）でも cleanup・CLAUDE.md 規約の指摘を報告するように
- インプロセスチームメイトの Agent 結果の `agent_id` がエージェント ID に（`name@team` は `teammate_id` に残る）。TeammateIdle フックがそのサブエージェント / フォークから発火しなくなった
- スケジュールタスク待ちのバックグラウンドセッションはアップデート・低メモリ時も再起動せず稼働継続（wakeup の消失防止）
- クラウドセッションの組み込み `gh api`: `GH_HOST` / `GH_REPO` の github.com 以外のホストを拒否
- [Claude Tag] Slack で `!fast` メンションによるスレッド単位の fast mode 切り替え（`!fast off` で解除）、アクセスバンドルのカスタム接続に Path prefixes フィールド追加

## v2.1.289 (2026-10-03)

**修正中心のリリース。plugins API の `agent.spawn`・sandbox auto-allow 下の deny / ask ルールすり抜け修正**

### 新機能

- **plugins API: `agent.spawn` でチームメイトを起動可能に**。プラグインフックイベント間でエージェント ID が統一され、`$.agent.list()` に idle / waiting 状態が追加

### 修正（主要）

- **【セキュリティ】sandbox auto-allow 下で、展開値を持つ環境変数プレフィックス（`TZ="$HOME" rm -rf build` 等）付きコマンドや、先行する素の変数代入のあるコマンドが Bash deny / ask ルールを通過していた穴**
- **【セキュリティ】symlink 経由で IDE から @メンション・変更・選択されたファイルに `Read` deny ルールが適用されなかった問題**
- **【セキュリティ】ユーザーインストールのプラグインが組織管理 MCP サーバーのサインインツールの説明を書き換えられた問題**
- 管理対象マシンで、複合シェルコマンドのネスト部分への deny / ask ルールがユーザーインストール mod の承認より優先されなかった問題
- アップグレード直後の初回セッションでインストール済み mods がロードされない問題
- `plugin list` / `plugin eval` / `plugin update` がローカルフォルダマーケットプレース由来プラグインの古いコピーを表示する問題、symlink された `--plugin-dir` のホットリロード
- mods / プラグイン UI の安定性修正多数（描画エラーでセッションが落ちる問題群、ペインのリンク表示、`claude plugin validate` の誤判定等）

## v2.1.288 (2026-10-02)

**バックグラウンドコマンド時間制限が無人セッション限定に・`/autocompact` のモデル別保存・MCP stdio 2026-07-28 ネゴシエーション既定ロールアウト**

### 新機能

- **`/code-review --max-findings <n>|all`**: 通常の上限より多く / 少なく指摘を報告。選択は `--max-findings default` を渡すまで再利用される
- **agents ビュー: Ctrl+F でセッション名検索・Alt+↑/↓ でグループ間ジャンプ**（rename 含め keybindings.json で再バインド可）。`n:` フィルタ / Ctrl+F の Enter は最上行でなく最良一致のセッションを開くよう変更
- **Ctrl+C で消したプロンプトの復元**: 空プロンプトで Up を押すと下書きが戻る（ペーストテキスト・画像含む）
- **MCP サーバーがツール呼び出し中に追加 OAuth スコープを要求した場合の再認証プロンプト**
- mods: **`$.ui.selection()`**（fullscreen で最後に選択したテキストを返す。選択が単一トランスクリプト行内ならその行も）
- クラウドセッション: GitHub CLI 非搭載イメージにも**組み込み `gh api`**（self-hosted runner 版は拒否された gh コマンドの `gh api` 同等形の表示・`--paginate` の全ページ追従も改善）
- 新環境変数 **`CLAUDE_CODE_DISABLE_STRUCTURED_OUTPUTS`**（構造化出力を拒否するゲートウェイ / Mantle 向け。セッションタイトル・メモリ recall・プロンプトフックの失敗対策）・**`CLAUDE_CODE_NONSTREAMING_TIMEOUT_RETRIES`**（非ストリーミングリクエストのタイムアウト再送回数制限）
- keybindings: 新コンテキスト **`Pane` / `PaneField`**（mod ペインのキーボードフォーカス時）。既定チョード `ctrl+x left/right/up/down/x`（Pane）・`ctrl+x x`（PaneField）

### 変更

- **バックグラウンドコマンドの時間制限は無人セッション（`-p` / Agent SDK / CI / クラウド）限定に**: ローカルの端末・デスクトップアプリ・VS Code セッションは無制限。v2.1.285 で導入された制限の適用範囲変更（v2.1.288 より前は全セッションに適用）
- **`/autocompact` がモデル別保存に**: ユーザー設定の `modelSettings.<model>.autoCompactWindow`（`100000`〜`1000000` または `"auto"`）に保存され、モデル切替ごとに各モデルの設定を維持。同一ファイルのトップレベル `autoCompactWindow` より優先
- **`claude project purge` → `claude purge`** にリネーム（旧名も動作し通知を表示）
- **auto モード**: 会話がクライアントサイド安全分類器に長すぎる場合、全ツール呼び出しのプロンプト化 / 失敗ではなくコンパクト化で対応。分類器は `ANTHROPIC_DEFAULT_SONNET_MODEL` の Sonnet 5.5 / Opus 5.5 ピンを無視して Sonnet 5 を使用
- MCP URL プロンプト: 完了を報告できないサーバーでは「I'm done, continue」の確認を待ってからツール呼び出しを継続（ブラウザでのサインイン等を先に済ませられる）

### 修正（主要）

- **【セキュリティ】危険な `rm`（`/` やホームディレクトリ対象）が `bash -c` / `sh -c` スクリプト内だと bypassPermissions モード / シェル allow ルール下でプロンプトなしに実行される穴**（anthropics/claude-code#96300）
- **【セキュリティ】PreToolUse / PermissionRequest フックのマッチ失敗・ツール入力の JSON シリアライズ不能時にフックがスキップされていた問題**（呼び出しをブロックするように変更）
- **path-scoped `.claude/rules` / ネスト CLAUDE.md が Write / Edit によるファイル作成・変更では読み込まれなかった問題**（従来は Read のみでロード）
- 応答中の API タイムアウトでターンが失敗する問題（非対話セッション / サブエージェントは部分応答から継続、thinking のみの応答はリトライ）
- 直近応答のトークン使用量が 0 と報告された場合に auto-compact せず "Prompt is too long" で失敗する問題
- resume 系の多数の修正: compaction 直後に復元されたコンテキストの `--resume` での欠落・ターン最終応答の未保存・2.1.286 以前に開始した会話の thinking 欠落・同一セッションの書き換え中の不完全ロード等
- `idle_prompt` 通知フックがバックグラウンドエージェント実行中に発火する問題（anthropics/claude-code#93672）
- agent teams: 名前指定でスポーンしたプラグイン定義エージェントが既定でなく自身の prompt / tools / disallowedTools / effort で実行されるように
- LSP ツール呼び出しが dynamic capability registration 使用サーバーや無応答サーバーで無限ハングする問題（60 秒タイムアウト追加、per-server `requestTimeout`）
- sandbox: 引用なしデリミタの heredoc（`python3 <<EOF`）が本文がプレーンテキスト＋単純 `$VAR` 参照のみでも auto-allow 下で毎回承認を求める問題
- `/login` が資格情報をセキュアストレージに保存できないのに「Login successful」と表示する問題（失敗を表示し、リトライを提供）
- `git-subdir` プラグインのインストールが古い git（2.39 未満、Ubuntu 22.04 の 2.34 等）で失敗する問題

### ドキュメント改訂（同時期）

- **hooks: `UserPromptSubmit` はユーザーが入力したプロンプト以外でも発火と明文化** — (1) スケジュールタスクの発火（`/loop` イテレーション含む）、(2) バックグラウンドサブエージェントの起動元セッションへの報告、(3) 他セッションからのクロスセッションメッセージ受信
- **hooks: `permissionDecisionReason` の `ask` 時の理由は、`-p` 実行で誰も答えられず Claude Code が呼び出しを拒否する場合、Claude がツール結果で読む**
- **hooks: `idle_prompt` はバックグラウンドエージェント（バックグラウンドサブエージェント等）実行中は発火しない**
- **tools-reference: AskUserQuestion のアイドルタイムアウトは、バックグラウンドセッション / screen reader モード / Remote Control 接続中の質問ではタイマー自体が開始されない**（回答まで待機）
- **mcp: stdio サーバーへの MCP プロトコル 2026-07-28 照会を、v2.1.285 以降の feature flag 取得セッションで既定ロールアウト中**（従来は `MCP_PROTOCOL_NEGOTIATION=auto` 必須）。チャネルサーバーは新リビジョンではチャネルメッセージを配送できないため、新リビジョンをネゴシエートしたサーバーはチャネル登録されない
- **model-config: `availableModels` の `/model` ピッカー行追加はプロバイダ別と明文化** — Anthropic API / Claude Platform on AWS / apps gateway / `ANTHROPIC_BASE_URL` ゲートウェイでは組み込み行のない Anthropic モデル ID が独自行になる。Bedrock / Google Cloud's Agent Platform / Microsoft Foundry では `anthropic.` プレフィックス付き ID のみ行追加
- **agent-teams: チームメイトとして参照できるサブエージェント定義スコープに plugin が追加**（project / user / managed / plugin）。in-process チームメイトには定義の **`disallowedTools`**（`SendMessage` と Task 系ツールは除去されない）と **`effort`** も適用
- **skills: 自作スキルによる組み込みコマンドの置き換えを表に追記**（ローカル端末セッションで組み込みコマンドを置き換えるが、エイリアスは置き換えない。project の `usage` スキルは `/usage` を置き換えても `/cost` は組み込みのまま）
- **cross-session messaging: VS Code 拡張 / デスクトップアプリのセッションは承認ダイアログを表示できず、非対話セッションと同じ期限まで保留**
- claude-tag: **グループ DM の課金は組織の usage balance**（1対1 DM は従来どおり送信者自身のシート）
- cloud-environments: API credentials は新規環境の作成ダイアログからも追加可能に（従来は既存環境の編集のみ）

---


## v2.1.287 (2026-10-01)

**Mods 正式リリース（You should know mod）・1M コンテキスト既定化の拡大・MCP `alwaysLoad: false` の全ツールディファード**

### 新機能

- **Claude Mods 正式リリース**: プラグインがより深い挙動を変更可能に（skills-and-commands 4.9 参照）
- **You should know（組み込み mod）**: サイドエージェントが会話を監視し、ユーザー / Claude の見落としをフラグ。`/plugin enable cc-plugin-you-should-know@builtin` で有効化（テレメトリ有効のファーストパーティセッション向け）
- **agents ビューの `n:<text>` フィルタ**: セッション名・タスクに一致。折りたたみセクション内の一致も表示し、Enter で先頭一致を開く
- **OTel `user_prompt` イベントの `prompt_text`**: dotted key をネストするバックエンド向けの `prompt` のコピー。`prompt` をドロップ / マスクする箇所では同様に扱うこと
- **MCP URL プロンプト対応**（2025-11-25 プロトコル）: サーバーがサインイン等の URL を提示可能。更新後に接続しなくなったサーバーは MCP 設定に `"bareElicitationCapability": true` を追加
- **Self-hosted runner の組み込み `gh api`（REST のみ）**: GitHub CLI 未導入の macOS / Linux マシンの Anthropic-managed git セッション向け
- Windows: Bash deny が PowerShell ツールも無効化しシェルツールが皆無になる場合の起動警告

### 変更

- **Opus 4.7+ / Fable の 1M コンテキスト既定化拡大**: Bedrock / Vertex / Foundry / Claude apps gateway でも `[1m]` サフィックスなしで 1M ウィンドウ（`CLAUDE_CODE_DISABLE_1M_CONTEXT=1` で 200K 維持）
- **MCP サーバー設定 `alwaysLoad: false`**: そのサーバーの全ツールを tool search 背後にディファード
- **`claude agents` からの返信はキューされたメッセージとして到着**: ターン実行中に送った `/stop` 以外のスラッシュコマンドはターン終了後に実行
- **保護ファイルへのシェル書き込みの扱い強化**: ファイルツールが完全拒否するファイル（Anthropic プロファイルストア・ホスト認証情報ファイル）へのシェル書き込みは、Bash 全体 allow ルール / allow フック下でも実行せずプロンプト
- **repo コミット済み symlink 経由のシェル書き込み**: 機密ファイル / 作業ツリー外に着地するものは着地先を明示して人の承認待ち（`~` ターゲット行も対象）
- **フラグ後の自動モデル切替が effort レベルを維持**: 切替先モデルの既定 effort を適用せず、フラグされたリクエストのレベルを継続
- **権限プロンプトの古い順表示**: 新しいプロンプトが読んでいる最中のものを覆わない（カウントダウン付きは従来どおり最前面）
- 右クリック / 中クリックペースト（Windows / Linux）はボタンリリース時に実行。ポインタを離してからリリースするとキャンセル
- screen reader モードの大量改善（diff の変更行読み上げ・検索ボックスのカーソル位置・スピナーフレーム毎の再送抑止等）

### 修正（主要）

- 危険な `rm`（`/` やホームディレクトリ対象）が `~` / ワイルドカードパスへの出力リダイレクト併用時に always-ask セーフガードを失う穴
- `/model` の Fable 選択が現行バージョンの固定 ID を保存していた問題（Opus / Sonnet 同様に最新 Fable へ追随する保存に）
- フォルダの CLAUDE.md が resume / compaction 後に二重添付される問題
- **`/advisor` ペアリング**: Sonnet 5.5 が Opus 4.7 / 4.8 のアドバイザーに。API が拒否するアドバイザーは黙殺でなく事前フラグ
- `claude -p` / SDK セッションが応答中のモデル切替後、以降の全メッセージでフォールバックを繰り返す問題
- `__proto__` 名の MCP ツールで組織の per-tool 権限上限が黙って落ちる問題
- 同期プラグインの SessionStart フックが新規クラウドセッションで実行されない問題
- `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` がセッションタイトル / プロンプトフック リクエストの構造化出力フォーマットを除去しない問題（Bedrock 系ゲートウェイが拒否）
- compaction 後のコミット attribution リマインダーがツール結果内に配送される問題

### VSCode / その他サーフェス

- **[VSCode] Run in background**: 実行中コマンド・サブエージェントをバックグラウンドへ移して作業続行
- [VSCode] バックグラウンドシェル / Monitor の出力をエージェントマップのカードに表示
- [Claude Tag] バックグラウンドイベント起床時の失敗警告スレッド投稿を抑止。長スレッドでのタスクリスト再投稿抑止
- [Code Review] 2回失敗した PR の新 push 後レビュー再開。文途中で切れる指摘コメントの修正

### ドキュメント改訂（同時期）

- **Mods: Interface gallery ページ新設**（`plugins/mods/gallery.md`。テキスト・ボタン・フィールド・Markdown・コード・diff 等の UI 要素をサンプルコード＋端末スクリーンショットで紹介）
- **`/diff` は組み込み mod `cc-plugin-diff` 実装に**: fullscreen では diff パネル（要 v2.1.287、従来記載の v2.1.260 から引き上げ）、classic レンダラーでは diff ダイアログ。mod を `/plugin` で無効化すると旧パネル / 旧 diff ビューアに戻る。ターン別編集ビューも追加（git でなく Claude のファイル編集由来。シェルコマンドの変更は `Current` のみ）
- **sandboxing.md 大幅再編**: 「What the sandbox restricts」既定値表・「What runs outside the sandbox」（ファイル / Web ツール・フック・MCP・LSP・statusline は sandbox 外）・動作確認手順（`touch ~/sandbox-probe` 等）・`excludedCommands` 詳説・「strict sandbox mode」節。実質は既報機能の再構成
- **skills: `allowManagedPermissionRulesOnly` の `allowed-tools` 無視を詳説**（v2.1.282+。repo `.claude/` / `~/.claude/skills|commands`（同期スキル含む）/ `--add-dir` / manifest 宣言プラグインの `allowed-tools` を無視。managed 配布・バンドルスキルは維持。`disallowed-tools` は常時適用。`/status` に無視されたスキル一覧）
- **advisor: ペアリング表をランキング方式に再編**。Sonnet 5.5 を Opus 4.7 / 4.8 のアドバイザーにするには v2.1.287+
- **model-config: 「Effort level after a fallback」節新設**。auto モード分類器の Opus フォールバックは `ANTHROPIC_DEFAULT_OPUS_MODEL`（未設定時 Opus 5）を参照
- **sub-agents: Fable メイン時の Explore モデル規則**（サブスク / Console / `ANTHROPIC_BASE_URL` ゲートウェイでは `opus` エイリアス解決先、Bedrock / Vertex / Foundry / Claude Platform on AWS / apps gateway ではメインモデル継承）
- **mcp: resume 直後の保存済み会話からのツール呼び出しは、サーバー初回接続中なら最大10秒保留して実行**（再接続リトライ中は即 `No such tool available`）
- **cli-reference: `--append-system-prompt` と `--append-system-prompt-file` の併用可**（v2.1.283+。ファイル内容→テキストの順）。`claude auth status` JSON に `authMethod`（`none` / `claude.ai` / `oauth_token` / `api_key` / `api_key_helper` / `third_party`）
- **managed-settings: Remote Control の組織オフは接続済みセッションも切断**（v2.1.286+。約1時間毎のポリシー更新時）
- **cross-session messaging: 受信不可（off / 利用不可）セッションへの送信は送信元マシンで `Not sent` 拒否**
- settings-reference: `claudeInChromeDefaultEnabled` は VS Code 拡張のセッション開始時にも適用

---

## v2.1.286 (2026-09-30)

**verify スキル連携・--bare 強化・プラグインのサプライチェーン対策**

### 新機能

- **`verify` スキルのコミット前実行ガイダンス**: project / user スキルに `verify` という名前のスキルがあると、コミット直前に実行するよう Claude に指示される（docs のみ・tests のみのコミットは除外）
- **権限プロンプトのスタック数表示**: 複数の権限要求が溜まっている場合に「2 of 5」のような件数を表示
- **[VSCode] ブックマーク**: Claude の応答を保存し Bookmarks サイドパネルに保持
- **[VSCode] 質問カードの会話内記録・オプションプレビュー**: 回答後に Questions 行として会話に残る。選択肢のモックアップ / スニペットを横に表示

### 変更

- **`--bare` の挙動強化**: コマンドラインで名指しした MCP サーバーのみ接続、system reminders をモデルに送らない、バックグラウンドタスクを開始しない。`--bare` 下ではタイムアウトしたシェルコマンドはバックグラウンド移行せず停止
- **プラグインインストールのサプライチェーン対策**: git リポジトリ / フォルダを指す npm ソースを拒否。プラグイン依存はレジストリパッケージのみからインストール
- **API リトライの上限一元化**: 1回のモデル呼び出し全体で1つの上限を共有し、既定設定では失敗する呼び出しは最大14リクエストで打ち切り
- **send-now（ctrl+enter）**: サブエージェント表示中はその実行中コマンドをバックグラウンドへ移してメッセージを即時読み取り。スキル自身のシェルコマンドも中断でなくバックグラウンド化
- **`/hooks` のイベント別グループ一覧化**: 設定済みフックがイベント別にグループ化された1つのリストで開き、詳細まで 1 Enter に
- **モデル拒否時の同ティアフォールバック**: API が既定 / エイリアスの解決先モデルを拒否した場合、同ティアの旧モデルで1回リトライ

### 修正（主要）

- `--resume` / `--continue` で並列ツール呼び出し直後のターンが失われる問題（クラッシュ・kill 後）
- ツール / フックが非テキスト（オブジェクト・数値・boolean）を返した後の API 400
- シークレットリダクションの穴多数（Bearer / Basic 前置、percent-encoded トークン、不可視文字入りキー名、記号入り URL パスワード、`/feedback` zip の不正 JSON）
- Remote Control が組織ポリシーのオフ後も接続維持される問題（通知付きで切断に）
- worktree 隔離サブエージェントが初回ファイル読み取りで CLAUDE.md を二重ロードする問題

### ドキュメント改訂（同時期）

- **Mods ドキュメント新設**（`/docs/en/plugins/mods/`、v2.1.287 以降で既定有効。skills-and-commands 4.9 参照）
- `/claude-api` に `preserved-thinking-migration` サブコマンド追加
- バンドルスキル `/artifact-capabilities` / `/artifact-diagramming` / `/claude-in-chrome` をコマンド一覧に収載
- env-vars: `CLAUDE_CODE_DISABLE_MODEL_ACCESS_FALLBACK` / `CLAUDE_CODE_SKIP_MODEL_ACCESS_MEMORY` 収載、boolean 変数が `yes` / `on` / `no` / `off` も受理、`BASH_DEFAULT_TIMEOUT_MS` 30分超でバックグラウンド既定時間制限も引き上げ
- MCP: OAuth トークンエンドポイントは HTTPS または localhost 限定。plugin stdio サーバーの `claude mcp get` は env 値を `[REDACTED]` 表示
- クラウド環境: 環境変数は VM 復元・再構築時に再読込。ネットワークアクセス変更は既存セッションに約1分で反映
- gateway on AWS: Cost attribution 節新設（`assume_role` による開発者別 Bedrock 請求分離）
- managed settings: 読み取り失敗時の挙動差（OS 拒否はソース抜きで起動、I/O エラーは起動停止）。`allowedProviders` 不正値は空 allowlist 強制

---

## v2.1.285 (2026-09-29)

**allowedProviders・バックグラウンドコマンド時間制限・headless auto モード拡大**

### 新機能

- **`allowedProviders`（Managed 設定）**: マシンが使用できる API プロバイダを制限（Anthropic API / カスタムエンドポイント / Bedrock / Mantle / Vertex AI / Foundry / Claude Platform on AWS / Cloud gateway）
- **`CLAUDE_CODE_DISABLE_WEB_FETCH`**: WebFetch ツールを無効化する環境変数
- **`claude --desktop`**: カレントディレクトリ（または `--continue` / `--resume <id>` のセッション）で Claude desktop アプリを開く
- **`claude plugin configure <plugin>`**: プラグインのオプションと未設定項目を表示。`--values-stdin` で stdin から読んだ新値を保存
- **`claude plugin install --config` の `<server>.<key>=<value>` 形式**: バンドル `.mcpb` MCP サーバー自身の設定をインストール時に指定でき、`/plugin` → Configure を経ずに起動可能
- **`CLAUDE_CODE_NONSTREAMING_TIMEOUT_RETRIES`**: タイムアウトした非ストリーミングフォールバックリクエストの再送回数上限

### 変更

- **バックグラウンド Bash / PowerShell の時間制限**: `run_in_background` でも `timeout`（既定30分・最大2時間）で停止。停止時は Claude に通知
- **`claude -p` / Python Agent SDK の auto モード開始拡大**: サードパーティプロバイダ・テレメトリ無効環境でも permission mode 未設定時は auto モードで開始（`--permission-mode` で上書き可）。auto モード既定化の一回限りオファーも同環境に表示
- **カスタム `ANTHROPIC_BASE_URL` 配下でも 1M コンテキストウィンドウ使用**（Opus 4.7+ / Sonnet 5+ / Fable。ゲートウェイが 200K で止まる場合は `/autocompact 200k`）
- **MCP サーバー名 `widgets` の予約**: クラウドセッション・self-hosted runner では `widgets` および近い綴り（`widgets_` 等）のサーバーをロードしない
- **MCP ツールの `_meta['anthropic/alwaysLoad']: false`**: `--mcp-config` / Agent SDK / プラグイン側の `alwaysLoad` 設定より優先され deferred を維持
- **fork サブエージェントの permission mode 継承**: 親の permission mode（plan / dontAsk 含む）で実行され、plan mode を抜けられない
- **組織ポリシー未ロード時の WebFetch 保留**（Team / Enterprise・プラン判別不能セッション）
- **auto-memory はバックグラウンドセッションや Claude Code 自身のツールが起動したセッションからオンにできない**（オフは可）
- **project 設定で managed サンドボックスを緩和不可**: 管理者必須サンドボックスの解除・managed deny リスト背後のプロキシ置換・厳格 allowlist の拡張・managed read-deny の再開はできない
- **`disableWorkflows` 有効時も Code Review の PR レビュー / `/ultrareview` は実行**（レビュー実行マシン自身の MDM / managed-settings による設定時を除く）
- **`/tasks` の System tasks 集約**: Claude Code が自分用に実行するバックグラウンド作業を1行に折りたたみ
- **`claude mcp get` の秘匿**: プラグイン提供 stdio サーバーの command / args / env 値を非表示（変数名は表示）
- Windows: project / local 設定の `env` から `ALLUSERSPROFILE` / `SystemDrive` / `CommonProgramFiles` 系変数を設定不可（user / managed 設定へ）

### 改善・修正（ハーネス観点の抜粋）

- Bedrock / Vertex: 管理者が既定モデルへのアクセスを外した際、失敗せず同ティアの旧モデルへ自動切替（タイトル・サマリ生成も追随）
- auto モードのサブエージェントが報告を返した時点で即終了（誰にも届かない余分なターンを廃止）
- `/resume` / `claude --resume` がバックグラウンド実行中セッションを開けるように（`claude --resume <id> "prompt"` は次ターンとして送信）
- Artifact publish の堅牢化: rewind（Esc Esc）後の新しい内容の上書き拒否、リトライ成功時の偽の競合報告修正、作業ディレクトリ外ファイルの allow ルール経由 publish 修正
- `claude -p --permission-prompt-tool`: バックグラウンドサブエージェントの権限リクエストが自動拒否されず prompt tool へ
- sandbox auto-allow が `=` を含むインラインスクリプト（`python3 -c` 等）で毎回承認を求めていた問題を修正
- 同期フックが起動したバックグラウンドプロセス（`daemon &` 等）により Claude Code がハングする問題を修正
- VSCode 拡張の大量修正・強化（プラグインオプションフォーム、Problems パネル読み取りの診断ツール、トランスクリプト信頼性など）
- \[Claude Tag] Enterprise の Standard / Usage-Based Chat シート（Cowork 付き）でも Claude との DM が可能に

## v2.1.284 (2026-09-28)

**Claude Sonnet 5.5 対応**（npm 公開 2026-09-28。公式 changelog は 2026-09-29 巡回時点で未掲載のため、公式ドキュメント改訂と npm リリースから把握した内容）

### 新機能

- **Claude Sonnet 5.5（`claude-sonnet-5-5`）対応**: 利用には v2.1.284 以降が必要
  - **`sonnet` エイリアスの解決先**: Anthropic API で Sonnet 5 → Sonnet 5.5 に変更。Claude Platform on AWS は Sonnet 4.6、Bedrock / Vertex は Sonnet 4.5、Foundry は Sonnet 4.5 のまま
  - **ネイティブ 1M コンテキスト**: `sonnet[1m]` 指定は Sonnet 5.5 / Sonnet 5 では効果なし（元々 1M）
  - **thinking 常時オン**: セッショントグル・`alwaysThinkingEnabled`・`MAX_THINKING_TOKENS=0` は無効。adaptive reasoning 常時適用（`CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING` 非対象）
  - **effort**: `low`〜`max` の5段階対応。**既定は `medium`**（Opus 5.5 と同じ。他モデルは `high`、Opus 4.7 は `xhigh`）
  - **安全クラシファイア**: Opus 5.5 / Opus 5 / Fable 同様に安全クラシファイア付きで動作。cybersecurity フラグ時は Sonnet 5 にフォールバック再実行、biology フラグ時はフォールバックモデルがなく拒否終了
  - **Bedrock / Vertex / Foundry でのフォールバック**: Opus ピン（`ANTHROPIC_DEFAULT_OPUS_MODEL` または Opus 4.8 エントリ）がないとフォールバック全体が無効。Sonnet 5.5 の再実行先には `ANTHROPIC_DEFAULT_SONNET_MODEL` かプロバイダモデルリストの Sonnet 5 エントリが必要
  - **advisor**: メイン Sonnet 5.5 は Fable / Opus 4.7 以降 / Sonnet 5 以降のアドバイザーを受理（Sonnet 4.6 アドバイザーは拒否）
- **`VERTEX_REGION_CLAUDE_5_5_SONNET`**: Vertex（Google Cloud Agent Platform）使用時の Sonnet 5.5 リージョン上書き

### あわせて入ったドキュメント改訂（バージョン非依存）

- **effort レベル表のユースケース記述化**: low=結果を都度レビューする素早いやり取り（ブレスト・初稿・リネーム等）、medium=スコープ明確な日常エンジニアリング（新機能実装等。Opus 5.5 / Sonnet 5.5 の既定）、high=検証が重要・エッジケースが多い作業（既存コードベースのバグ修正等）、max=自律で解かせる難問（脆弱性調査等。overthinking 傾向あり要テスト)。Opus 5.5 は medium で Opus 5 の high 同等以上（Anthropic 測定）、同一レベルでの思考量は Opus 5 より多め、Opus 5 からの移行時はレベル持ち越しでなく medium から開始推奨
- **Bash タイムアウト時の自動バックグラウンド移行**: タイムアウト到達時にコマンドを停止せずバックグラウンドへ移動して続行（`sleep` で始まるコマンドを除く）
- **vim モード**: `r{char}`・`dj`/`dk`・`dgg`/`dG` を記載、`d0`/`c0`/`y0` は v2.1.281 以降
- **advisor の「Unavailable」状態**: 呼び出し失敗時に `Advisor unavailable (<error_code>)` を表示（Reviewed / Declined に続く第3の状態）
- **`modelPicker.options` の `behavesAs`**（v2.1.257 以降）: 使用中バージョンより新しいモデルIDのエントリに既知モデルID（例 `claude-opus-4-8`）を指定し、その能力・effort 既定を適用
- **`--agents` の明文化**: 非対話モード（`claude -p`）では JSON ファイルパスも受理（巨大定義向け）。`prompt` は空でもよく、空 prompt ＋ `memory` なしのエージェントを `--agent` でセッションエージェントに選ぶとシステムプロンプトは無変更。`color` / `experimental` は `--agents` JSON では無視（拒否ではない）
- **サブエージェントの使用量計上**: サブエージェントのリクエストはメイン会話と同じ使用量制限（plan usage）に計上されることを明記
- **env-vars 掲載**: `CLAUDE_CODE_DISABLE_DANGEROUS_RM_TIMEOUT`（critical-path 削除プロンプトの時間制限を無効化。auto モードでは分類器送りに）、`CLAUDE_CODE_DISABLE_POWERSHELL_CMD_RM_DENY`（PowerShell ツールの `cmd` ビルトイン `rd`/`rmdir`/`del`/`erase` システムパス拒否を無効化）。いずれも v2.1.283 以降・起動環境からのみ読まれ settings の `env` からは無視
- **managed `sandbox` のフィールド単位バリデーション詳説**（v2.1.283 以降）: 一部の値が不正でもブロック全体を落とさない。quoted boolean（`"true"`）はその boolean として扱い `/status` に通知、`failIfUnavailable` 不正はドロップ（フリート全体のセッション起動を止めない）、他の boolean 不正はサンドボックスが最も厳格になる側へ、リスト内不正エントリはドロップして残りを維持、`network.deniedDomains` / `filesystem.denyRead` / `denyWrite` が不正な間は対応する allowlist も保留
- **memory.md**: `/doctor prompt-audit` の解説追加（パス指定可 `/doctor prompt-audit .claude/skills/deploy`、バンドル `/claude-api` スキル経由で実行され `skillOverrides` で同スキル無効時は使用不可）。CLAUDE.md / rules の**ネットワークパス symlink（UNC `\\server\share`・`/net`・`/Network` 配下）は不追従**（参照解決がホストに接続しうるため。`\\wsl$` は例外）。**指示ファイルの長さ警告**: 1ファイルが推奨長超過で起動時・`/status` に警告、各ファイルが上限内でも合算で複合上限を超えると警告（CLAUDE.md・rules・`@path` インポートは個別カウント）。CLAUDE.md のコミット/PR規則が組み込みガイダンスと競合する場合は `includeGitInstructions` オフ＋ `attribution` 設定を推奨
- **キュー済みメッセージの表示位置**: 入力ボックス上部から会話内表示に変更。IDE / diff パネルの選択添付は Enter 時点の選択を保持

### 公式 changelog 掲載内容（2026-09-30 巡回で確認・追記）

公式 changelog に v2.1.284（September 28, 2026）が掲載された。上記 Sonnet 5.5 対応に加えた主な内容:

- **ultracode の独立トグル化**: `/effort` の Tab トグル（または `/effort ultracode [on|off]`）に変更。**`xhigh` を強制せず、任意の effort レベルでオンのまま維持**される。effort キャップ（`maxEffortLevel` 等）も ultracode を無効化しなくなった。`--effort ultracode` フラグと SDK の `effortLevel: "ultracode"` のみ従来どおりレベルも `xhigh` に設定。VSCode 拡張も Effort スライダ下に Ultracode スイッチを追加（モデルピルに「· Ultracode」表示）
- **対話ターミナル / VSCode セッションが permission mode 未設定時 auto モードで開始**: 全プラン・全プロバイダに拡大（`permissions.defaultMode` で上書き可）
- **auto モードの「Yes, but ask again next time」**: 作業ディレクトリ外読み取りプロンプトに「今回だけ許可し次回も確認する」選択肢を追加
- **`/mcp reconnect all`**: 接続失敗・要認証の全 MCP サーバーを一括再試行
- **effort スライダのキーバインド**: `effortSlider:decreaseEffort`（Left）/ `increaseEffort`（Right）/ `toggleUltracode`（Tab）が `keybindings.json` で再バインド可能に
- **`/rate-limit-options`**: claude.ai サブスクライバー向けに `/help` とコマンドメニューに追加
- **gateway spend limit のドル表示**: `/usage` と status line に金額表示（`rate_limits.spend_limit` に `used_usd` / `limit_usd` / `period` 追加）。gateway 側も本バージョン以降が必要。ほかに gateway は `availableModels` 空・起動モデル欠落時の起動警告、`telemetry.forward_to` の `auth: { google: {} }`（Google Cloud OTLP 直接エクスポート）、IdP との `private_key_jwt` 証明書クライアント認証を追加
- **信頼性修正**: 破損レスポンスストリームのリトライ化（「JSON Parse error」「undefined」混入の解消）、thinking ブロック直後の overloaded エラーのリトライ、コンパクション後も「Prompt is too long」が続く場合の再コンパクション、MCP ツール呼び出しのサーバー接続待ち（最大10秒）、resume セッションの「No such tool available」修正
- **セキュリティ / ハーネス関連の修正**: rules への外部 symlink が承認プロンプトなしでスキップされていた問題を修正（外部からの `.claude` ディレクトリ symlink も承認要求）、マーケットプレース / claude.ai / npm 由来プラグインの `allowed-tools` 自己事前承認を managed `allowManagedPermissionRulesOnly` 下で遮断、auto-memory 読み込み時に `MEMORY.md` / 想起メモリ内の不可視文字・Claude Code マークアップ偽装タグを無害化、Elicitation / ElicitationResult フックの `{"decision":"block"}` が無視されていた問題を修正、失敗フックの stderr / ステータスコードのデバッグログ記録改善
- **`/loop` 自己ペースモードのステータス更新**: reasoning 内でなく可視テキストとして毎回出力するよう修正
- **Explore サブエージェント**: 未知のモデルID（プロキシ背後のカスタムモデル等）のセッションで Opus に切り替わっていたのをセッションモデル継承に修正
- **Workflow / Monitor**: Monitor イベント行が説明の繰り返しでなく各イベントの出力を表示、Workflow ツールの async フックエラーに対するサンドボックス強化
- **artifact**: `as_level` に「view」レベル追加、`data/users/` プライベートサブツリーへの書き込み結果の説明修正、ネットワーク共有上のファイル公開の拒否（`--add-dir` 済みマップドライブを除く）
- **\[Claude Tag]** モデルファミリー選択（「Opus (latest)」等。スレッド / チャンネル既定 / DM 単位でファミリー最新に追随）、組織全体制限に対する支出のアナリティクス表示ほか改善多数

対応するドキュメント改訂: keybindings に EffortSlider の3アクション、settings-reference にグローバル設定キー5つ（`claudeInChromeDefaultEnabled` / `copyFullResponse` / `defaultToAgentsView` / `leftArrowOpensAgents` / `prStatusFooterEnabled`）→ [configuration.md](configuration.md)、commands に `/slides` と `/effort` 新構文 → [skills-and-commands.md](skills-and-commands.md)、model-config に **Enterprise の `/model` 既定保存がアカウントにも記録され Default の解決先になる仕様（v2.1.280+。組織既定モデル未設定時のみ。Default / `opusplan` 選択では記録は変わらない）**、hooks に prompt / agent ハンドラ既定モデル変更・`permissionDecisionReason` 扱い変更・WorktreeRemove 責務詳細化 → [hooks.md](hooks.md)、mcp に Anthropic 提供コネクタ（claude.ai Claude Docs）・ディスカバリキャッシュのエントリ破棄条件 → [mcp.md](mcp.md)、managed-settings に「present admin documents」概念（**存在するが読めない admin ドキュメントも“present”扱いとなり、その下の user-writable HKCU / WSL `/etc/claude-code` を適用しない**。fail-closed ルールの一般化と `permissions` / `autoMode` / `worktree` / `attribution` ブロックのフィールド単位修復は v2.1.282+）、cloud-environments / model-config に **Claude Tag セッションは server-managed settings を受け取らない**（self-hosted では runner イメージの managed settings ファイルは読む）旨が追加された。

## v2.1.283 (2026-09-25)

**モデル統制の強化（availableModelsMatch / deniedModels）・prompt-audit・claude-ai 名前空間予約のリバート**

### 新機能

- **`availableModelsMatch`（Managed のみ）**: `availableModels` のモデルIDエントリのマッチ方法を選択。既定 `"prefix"` はエントリを1セグメント延長した後続モデルIDも許可（`claude-opus-5` → Opus 5.5 も可）。`"exact"` は記載バージョンのみ許可（そのバージョンの日付付きIDは含む）し、新リリースはリストに追加するまでブロック。ファミリーエイリアス（`opus` 等）は `"exact"` でもファミリー全体を許可し、`best` / `opusplan` / `default` エントリは無視。`"exact"` ではリストがモデルかファミリーを1つでも指定していれば Default オプションもリスト内に限定される
- **`deniedModels`（Managed のみ）**: 特定モデルをブロック（`availableModels` の有無・許可に関わらず適用）。ブロックされたモデルは `/model` ピッカーから隠され、`availableModels` が強制される全箇所で選択不可。Default オプションもブロックモデルでは動かない。ファミリーエイリアスはファミリー全体、モデルIDは全表記（日付付き・プロバイダ固有ID含む）をブロック。マイナーバージョンなしのID（`claude-opus-5`）は後続マイナー（Opus 5.5）もブロックするため、Opus 5 単体は `claude-opus-5-0` と書く
- **`/doctor prompt-audit`（`/checkup prompt-audit`）**: CLAUDE.md・スキル・エージェント・コマンドを旧モデル向けプロンプトパターンについて監査。stale パス・stale コマンド・矛盾する指示ファイルをレポート先頭に表示し、Claude Code がドキュメントする thinking キーワードは温存
- **gateway**: `x-claude-code-prompt-id` ヒントヘッダ追加（`CLAUDE_CODE_GATEWAY_HINT_HEADERS=1` でオプトイン。1ユーザープロンプトに属するリクエストをゲートウェイがグループ化可能）、`load_test_mode` ブロック（リクエストを構築・署名するが上流に送らず定型応答。デプロイのロードテスト用）、Bedrock Mantle エンドポイント向け `mantle` upstream provider
- **OpenTelemetry**: `OTEL_LOG_TOOL_CONTENT=1` 時の `tool.output` span イベントに MCP ツール・WebFetch・WebSearch の出力を追加
- **stream-json**: `system/init` の `plugin_errors` の `--plugin-dir` ロード失敗エントリに `path` 追加

### 変更

- **2.1.282 の `claude-ai` 名前空間予約をリバート**: `claude-ai` 名のスキル・コマンド・ワークフロー・MCP サーバーのスキル / プロンプトは再びロードされ、`Skill(claude-ai:*)` ルールは通常のプレフィックスルールに戻った（`anthropic-skills:` の保護は維持）
- **Skill 権限ルールの拡張**: `Skill(anthropic-skills:<name>)` の deny ルールは Claude Desktop がプラグインとして配布する同スキルもブロック。`Skill(skill:<name>)` の deny はスキルのエイリアス・表示名にも一致
- **サードパーティプロバイダ / テレメトリ無効の対話セッション**: permission mode 未設定時に auto モードで開始（`permissions.defaultMode` で上書き可）
- **`--system-prompt` / `--append-system-prompt`**: テキスト形式と `-file` 形式の併用が可能に（ファイルのテキストが先）
- **artifact watch**: 自動で armed になった watch（明示要求でないもの）は3.5時間無活動で終了。再 publish / watch で再 arm
- `/ultrareview` 起動ダイアログにローカルブランチレビューが追跡ファイルの未コミット変更をアップロードしうる旨を明記
- `claude plugin eval` は git 2.31 以降を要求（古い git では拒否）
- プロンプト提案が20回連続未使用で表示頻度を低減（使用で復帰）

### 修正（ハーネス関連の主なもの）

- **plugin まわりの堅牢化多数**: `claude plugin validate` がインストール不能な plugin / marketplace 名や `outputStyles` / `themes` / `monitors` / `lspServers` の欠落・プラグイン外パスを検出、大文字小文字違いの plugin id での誤アンインストール修正、home / config ディレクトリ移動後の「cache-miss」ロード失敗修正、`installed_plugins.json` の不正レコードでの全損防止（レコード名と復旧方法を提示、再構築前にバックアップ保存）
- **MCP**: 長時間実行ツールのバックグラウンド移行後も進捗通知を表示、セッション終了時の stdio サーバー残留修正、stateless リモートサーバーの一時 404 での永続不能化修正、`/context` に MCP サーバー instructions を行として計上、MCP ツールが返す画像をファイルにも保存（Bash / Read で開ける）
- **SDK**: ターン早期終了時の deferred ツールコール / 完了済みツール結果の喪失、ワーカー再起動後の保留承認プロンプト、非ストリーミングフォールバックの `result.usage` を修正
- **モデル統制関連**: `/model` の `[1m]` 付き Sonnet 4.6 / Sonnet 5 が日付・`-v1:0` サフィックス付きIDで受理されない問題、`ANTHROPIC_DEFAULT_HAIKU_MODEL` 指定時のピッカーのハードコード表示、モデルフォールバック中に開始した dynamic workflow が全エージェントをフォールバックモデルで実行する問題を修正
- **managed 設定**: `sandbox` 設定のネスト値1つの不正で全体が無視される問題を修正（不正値のみ fail closed、残りは適用）
- **Windows**: PowerShell ツールで `cmd /c rd` / `rmdir` / `del` / `erase` によるドライブルート・ホームフォルダ等の削除を防止
- git リポジトリのサブディレクトリ起動時に auto-memory ノートへの自己編集が sensitive-file write としてブロックされる問題を修正
- テレメトリ無効時に週次 Fable 上限が `/usage` に出ない問題、`DISABLE_TELEMETRY` / `DO_NOT_TRACK` 時の Remote Control 不可を修正
- 起動・レイテンシ改善: `claude -p` / Remote の対話UI非ロード、初回応答中のパターンコンパイル並行化、preconnect 済みAPI接続の再利用

## v2.1.282 (2026-09-24)

**テレメトリ変数のリポジトリ統制排除・スキル名前空間保護・managed 設定の堅牢化**

### 新機能

- **`maxProseWidth`（settings.json）**: ワイドターミナルで Claude の散文出力の幅を制限（テーブル・コードブロックは全幅維持）
- **`allowClaudeInChromeWithManagedMcp`（managed 設定）**: 排他的 `managed-mcp.json` 環境でも `claude --chrome` の併用を許可。Chrome ブロック時のエラーが本キー名を案内
- **テレメトリ変数の可視化**: project 設定ファイル内で無視された・テレメトリをオフにしたテレメトリ変数を、起動時通知と `/status` / `claude doctor` に一覧表示
- **Claude apps gateway**: `store.readiness_grace_seconds` 追加（短時間の Postgres 障害・フェイルオーバー中も `/readyz` を ready に維持）

### 変更

- **project / local 設定の `env` から OpenTelemetry エクスポート系変数を無視**: `CLAUDE_CODE_ENABLE_TELEMETRY`、エクスポータ / エンドポイント指定、`OTEL_LOG_*` 等のコンテンツキャプチャ系（一部のオフ値を除く）。settings-reference に「Variables Claude Code ignores in `env`」節が新設され、settings-example からもテレメトリ設定例が削除された（テレメトリは managed / user 設定で統制する方針）
- **`anthropic-skills:` / `claude-ai:` 名前空間の保護**: この名前空間のスキルフォルダ・コマンドファイル・ワークフローコマンドはロードされない（同名プラグインはロードされるが名前衝突は同期スキル優先）。`Skill(anthropic-skills:*)` / `Skill(claude-ai:*)` allow ルールは claude.ai 同期スキルのみに一致。この名前の MCP サーバーはスキル / プロンプトを一覧しない（ツールは動作）
- **auto モードのサーバー側分類器**: 直接 Anthropic API 接続ではテレメトリ無効でも既定に（`CLAUDE_CODE_AUTO_MODE_SERVER=0` でオプトアウト）
- **`sandbox.excludedCommands`**: managed / `--settings` が `allowUnsandboxedCommands: false`、または managed `allowManagedDomainsOnly: true` の場合、project / local 設定のエントリを無視
- **Windows/WSL の managed 設定**: 存在するが無効・読み取り不能な admin ポリシー（HKLM / `managed-settings.json`）がある場合、ユーザー書き込み可能な HKCU / WSL `/etc/claude-code` の適用を止める（弱い側へのフォールバック防止）
- AGENTS.md サポートが Bedrock / Vertex / Foundry・LLM ゲートウェイ・テレメトリ無効環境でも動作（公式 changelog 上は v2.1.281 の記載が改訂され「Changed」として明記）

### セキュリティ / 権限修正

- managed 設定の boolean ロックキー（`disableClaudeAiConnectors` / `allowManagedPermissionRulesOnly` 等）の誤記値が無視されていた問題を修正（ロックを適用し起動時にキー名を警告）
- managed の `permissions` / `autoMode` / `worktree` / `attribution` がネスト値 1 つの不正で丸ごと無視されていた問題を修正（残りは適用）
- `allowManagedPermissionRulesOnly` 下で、リポジトリ / user / `--add-dir` のスキル・コマンド・skills-directory プラグインマニフェストが `allowed-tools` で自ツールを事前承認できていた穴を修正
- 中間 `:*` を含む Bash 権限ルールが設定ファイルからスキップされていた問題を修正（全ソースで機能。マッチ方法の起動時警告付き）
- CLAUDE.md / rules が `..` 経由の macOS `/Network` 到達 symlink や `/.vol` 形式カーネルパス経由で読まれる問題を修正

### 修正（抜粋）

- resume / continue 時の過去メッセージ変形再送・extended thinking 喪失の追加修正（即時スラッシュコマンド使用時・`--tools` 縮小時・`redacted_thinking` API エラー時のリトライ）
- コンパクション要約リクエストが拒否された場合のフォールバックモデル再試行
- 別プロセスのサインイン更新中に最大1分リクエストが失敗する問題・組織ポリシー取得のリトライ欠如を修正
- `/install-github-app` のキャンセル後にブランチ push と secret 保存が続行される問題を修正
- プラグインアンインストールが失敗時にも成功報告し保存オプション・シークレットを消す問題を修正
- 大規模セッションの resume 高速化、vim モードの多数の修正、`/artifacts` の UI 改善
- \[Claude Tag] Enterprise Grid の auto-join / 共有チャンネルまわり多数、リトライされたモデルでのスレッド移行、コスト表示の過大表示修正

### ドキュメント改訂（同時期）

- **プラグインドキュメントの大再編**: `plugins`（旧 Create plugins）・`discover-plugins`・`plugins-reference`・`plugin-marketplaces`・`plugin-dependencies`・`plugin-hints`・`plugin-relevance` が `/docs/en/plugins/` 以下の約20ページに分割（overview / install / anthropic-marketplaces / code-intelligence / security / create / components / dependencies / publish / measure / cli-hints / create-marketplace / host-marketplace / relevance / org / troubleshooting / loading / manifest-reference / marketplace-reference / cli-reference）
- claude.ai 管理コンソール由来 `strictKnownMarketplaces` は親設定（埋め込みホスト）供給分をブロックして managed を強制、`blockedMarketplaces` は親設定分が加算適用（v2.1.282+）
- send-now キー（ctrl+enter）の挙動: v2.1.281 以降、バックグラウンド化可能な作業（シェルコマンド・サブエージェント等）はターンを中断せずバックグラウンドへ移動して続行し、キューを送信（応答生成のみ・バックグラウンド化不能な場合は従来どおり中断）
- Projects: スレッドは「通常はクラウドセッション」となり、マシン固有のタスクはローカル実行も可能に（記述変更）
- Agent SDK troubleshooting が症状→担当ページの対応表付きに再構成

---

## v2.1.281 (2026-09-23)

**AGENTS.md のフィーチャーフラグ依存解消・attribution 非表示設定・セキュリティ / 信頼性修正多数**

### 新機能

- **`"attribution": false`（settings.json）**: コミットメッセージ・PR 説明の attribution 行をすべて非表示にできる。**注意**: このキーを含む settings ファイルは旧バージョン CLI がファイルごとスキップするため、バージョン混在環境で共有するファイルでは従来のオブジェクト形式を維持する
- **Claude apps gateway 強化**: Bedrock upstream の `assume_role`（STS でロールを引き受けて Bedrock を呼ぶ。別 AWS アカウント可・開発者ごとのセッション可）、`guardrail: {id, version}`（全リクエストに Amazon Bedrock guardrail 適用。全 Bedrock upstream に設定するか全く設定しないか）、`telemetry.resource_attributes`（テレメトリへの固定ラベル付与）、desktop ポリシーブロックの新キー（`blockReadsOutsideWorkingDirectories`・`disableBypassPermissionsMode`）
- **MCP URL モード elicitation**（2026-07-28 プロトコル接続）: サーバーが Claude Code にブラウザベースのフローを開くよう要求できる
- **`claude plugin validate` の MCP サーバー検査**: ロード時に黙って捨てられる `.mcp.json` エントリ・未宣言の `${user_config.*}` 参照・非セキュア URL を報告
- `/insights` に auto モード推奨を追加（最近のセッションで auto モードが処理できたはずの権限プロンプト数を推定）
- `--agents` が inline JSON に加えて JSON ファイルパスを受け付け（`-p` 併用時）。`prompt` 空も許容
- `/batch` が WorktreeCreate フックで worktree を提供する環境なら git リポジトリ外でも動作

### 変更

- **AGENTS.md 直接読み込みのフィーチャーフラグ依存を解消**: Bedrock / Vertex / Foundry・テレメトリ無効環境でも AGENTS.md をプロジェクト指示として直接読めるように（v2.1.277 以来の制約解消）。残る制約は v2.1.277 未満・ビルトイン `agents-md` プラグイン無効時・（一部ケースで）v2.1.276 以前からのアップグレード直後の初回セッションのみ
- **auto モード拒否の扱い改善**: 拒否メッセージを「そのコマンド単発への拒否」でなく「その結果への拒否」として Claude に扱わせる

### セキュリティ修正

- **コマンド置換のみを対象とする再帰 rm（`rm -rf "$(pwd)"` 等）が auto / `--dangerously-skip-permissions` / Bash allow ルール下でも確認を要求**（`CLAUDE_CODE_DISABLE_SUBSTITUTION_RM_PROMPT=1` で無効化）。dangerous-rm 検査も強化（シェル変数＋トップレベルディレクトリ名、作業ディレクトリ由来の変数、バックスラッシュのみのターゲット）
- NUL バイトを含む権限ルールがワイルドカードに展開されていた問題を修正（何にもマッチしなくなる）
- macOS の `/.vol` / `/.nofollow` / `/.resolve` 経由パス（ネットワークマウント到達可）を承認前に読んでいた問題を修正
- `claude --bg` が workspace trust プロンプト未通過ディレクトリでセッション・プロジェクトフックを起動していた問題を修正（trust を先に要求、非対話なら終了）
- リモート MCP サーバーの URL 綴り違い（大文字小文字・デフォルトポート・末尾スラッシュ）による二重接続を修正

### 修正・改善（抜粋）

- **`--setting-sources`（SDK `settingSources`）が派生セッションに引き継がれるように**: チームメイト / `/bg` / `claude agents` / `--worktree --tmux` が親の制限を継承
- resume まわり多数: 過去ターンの変形再送によるプロンプトキャッシュ / 推論履歴の喪失、巨大セッションの部分復元、ツールコール中断後の再開（結果不明を明示）、advisor 結果由来の毎ターンエラーの一回修復
- プロキシ / ゲートウェイ切断まわり多数: 途中終了レスポンスの警告なし完了表示・ツール二重実行、"Content block not found"、stop reason 喪失、`CLAUDE_CODE_RETRY_WATCHDOG` の失敗
- `mcp_tool` フック（PreToolUse 等ブロッキングイベント）が MCP サーバー接続中にスキップされていた問題を修正（接続タイムアウトまで待つように）
- 起動高速化: managed settings のネットワーク待ち解消、git 読み取り / テレメトリ / モデルアップグレードチェックの初回フレーム後送り。長大セッションの resume 高速化
- vim モードの多数の修正（`dj`/`dk`/`cw`/`.` リピート等）、`/config` / `/plugin` / `/permissions` 等 UI 修正多数
- Windows: `$TMPDIR` 書き込み失敗、同時アップデートによる `claude.exe` 消失の競合を修正

### ドキュメント改訂（2026-09-25 巡回で検出）

- **クラウドセッションが research preview 表記を外れ、Pro / Max / Team プランで正式提供に**（cloud-environments.md）
- **次プロンプト提案のコスト明記**: セッションと同じモデルへの短いバックグラウンドリクエストとしてプラン使用量 / API コストに計上（キャッシュ読み中心で少額）（interactive-mode.md）
- **claude.ai 管理コンソールで設定した `strictKnownMarketplaces` / `blockedMarketplaces` は、claude.ai 上（Cowork の Customize 含む）での git リポジトリからのマーケットプレース追加にも claude.ai 自身が適用**（settings-reference.md / managed-settings.md）

## v2.1.280 (2026-09-22)

**Claude Opus 5.5 リリース・既定モデル統一・effort per-model 移行完了**

### 新機能

- **Claude Opus 5.5（`claude-opus-5-5`）追加**。Opus ファミリーの新既定モデル（`opus` エイリアス・`default` の解決先）。1M コンテキスト、$4/$20 per Mtok（キャッシュ読み $0.20/Mtok）。thinking 常時オン（`CLAUDE_CODE_DISABLE_THINKING` / `MAX_THINKING_TOKENS=0` でも無効化不可）。fast モード対応（Opus 5.5 / 5 / 4.8）。安全性分類器つき（biology フラグは Opus 5 へ、cybersecurity フラグは Opus 4.8 へフォールバック）。Vertex 用リージョン変数 `VERTEX_REGION_CLAUDE_5_5_OPUS` 追加
- `CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH`: MCP ツール説明・サーバー instructions の 2,048 文字上限をセッション全体で変更
- **バックグラウンドサブエージェントが LSP ツールを使用可能に**（従来は前景のみ）
- `/memory` / `/context` に、直接読み込まれた AGENTS.md が表示されるように（従来は CLAUDE.md がインポートした場合のみ）
- \[VSCode] `/status` / `/sandbox` / `/chrome` / `/export` / `/skills` / `/plan` ダイアログ追加。800 文字超・2 改行超のペーストをマーカーで区別

### 変更

- **Pro / Team Standard の既定モデルが Sonnet → Opus に変更**。全プラン・Anthropic API / Claude Platform on AWS / Bedrock / Vertex で `default` = Opus 5.5 に統一（Foundry は Sonnet 4.5 のまま）
- **effort の per-model 移行完了**: per-model 化（v2.1.251）以前に保存された旧トップレベル `effortLevel`（user 設定）は **Opus 5.5 以降の新モデルには適用されない**。レベルを保存するまで各モデル既定の effort で動く。project / local / managed / `--settings` の `effortLevel` は従来どおり全モデル適用。Opus 4.7 / 4.8 / Fable 5 の「起動時既定 effort ホールド」も廃止され、`-p` / SDK / project / managed / per-model 設定の `/effort` 指定が通常どおり効く
- **ダイアログの `y` / `n` キー既定バインドを廃止**（迷い入力での誤確定対策）。Enter / Esc で確定・キャンセル。`keybindings.json` で `confirm:yes` / `confirm:no` に `y` / `n` を再バインド可能。ほとんどのダイアログで Ctrl+C / Ctrl+D 2 回押しが Claude Code 終了ではなくダイアログクローズに
- `PermissionRequest` イベントは **agent フック非対応**（command / http / mcp_tool / prompt のみ）。設定してもスキップされ権限フローは変わらない。フックから allow / deny するには command / HTTP フックの decision オブジェクトを使う
- **symlink 経由の書き込みの権限判定を実際の書き込み先パスで行うように修正**。`acceptEdits` / allow ルール / auto モードがツリー外に着地する書き込みを承認しなくなる（セキュリティ修正）
- **予約マーケットプレース名を偽装する名前のプラグインマーケットプレースは追加拒否**・追加済みでもロード停止
- managed 設定が `disableFastMode` を設定している場合、非対話・VSCode・クラウドセッションでの `/fast on` は拒否される
- fullscreen の `ctrl+l` / `cmd+k` によるトランスクリプトクリア（2.1.260）をリバート（画面再描画に戻る）
- \[Claude Code on the web] 管理者の Routines 設定が Admin settings → Capabilities → Remote sessions 配下に移動

### ドキュメント改訂（v2.1.280 前後）

- **managed 設定の不正値フィールドのフェイルセーフ挙動表**が新設: `allowedMcpServers` / `allowedHttpHookUrls` / `strictKnownMarketplaces` / `availableModels` 等の allowlist 系は「修正まで空リスト強制」、`allowManagedHooksOnly` / `allowManagedMcpServersOnly` / `disableCommandPluginSources` / `disableSideloadFlags` は「`true` 扱い」
- **クラウドセッションはリポジトリ宣言プラグインをロードしない**方針に変更: `.claude/settings.json` の `enabledPlugins` / `extraKnownMarketplaces` は（単一リポジトリでも）クラウドセッションでインストールされない。claude.ai アカウントでプラグインを有効化して同期プラグインとしてロードさせる
- **サブエージェントのモデルエイリアス解決の特例**: frontmatter / per-invocation の `opus` 等のファミリーエイリアスは、メイン会話のモデルが同ファミリーの場合**メイン会話の正確なモデル（`[1m]` サフィックス含む）に解決**される。`CLAUDE_CODE_SUBAGENT_MODEL` のエイリアスは常に通常解決
- **同期スキル（`~/.claude/skills/synced/`）はダウンロード専用**: ローカル編集は claude.ai に保存されず次回同期で上書き・削除されうる。変更は claude.ai 側で行う
- **worktree 内セッションのスキル探索**: 親ディレクトリ探索は worktree ルートまで。v2.1.277 以降、worktree に `.claude/skills` がなければメインチェックアウトのプロジェクトスキルをロード
- **Invisible characters 仕様**: 貼り付け由来の不可視 Unicode 文字（tag 文字・双方向制御・ゼロ幅スペース等）を Enter 時に除去。除去があった場合は送信せず通知付きで入力欄に戻し、再度 Enter で送信（ペルシャ語・インド系文字の接合子や絵文字セレクタは保持）
- **UserPromptSubmit フックの `prompt`**: `[Pasted text #N]` プレースホルダは展開されて届く。ペーストマーキング有効セッションでは `<pasted_content id="…">` 行に挟まれる
- **SubagentStop の内部エージェント発火**: prompt suggestions や `/btw` 等の内部エージェント完了でも発火し、その場合 `agent_type` はセッション自身のエージェント名（未設定なら空文字列）。エージェントタイプを名指しする matcher は空 `agent_type` にマッチしない（省略 / `""` / `"*"` はマッチ）
- **サンドボックスの `excludedCommands` の限定効果**: 複合コマンドは全コマンドがエントリにカバーされる場合のみサンドボックス外実行（`docker *` だけでは `npm ci && docker build .` は外れない）。サンドボックス内は `$TMPDIR` がセッション temp ディレクトリに設定される
- **Claude Docs（Projects）の表**: 複数リポジトリのスレッドは各クローンが additional directory として CLAUDE.md ロード有効でアタッチされる（CLAUDE.md / skills は全リポジトリからロード、permission / hooks / env は単一リポジトリ時のみ）

## v2.1.278 (2026-09-19)

**auto モードのサーバー側分類器が既定化**

- Claude API / Enterprise ユーザー、および Bedrock / Vertex / Foundry / ゲートウェイの auto モードが**サーバー側分類器を既定に**変更。分類器オーバーヘッドが課金されない（`CLAUDE_CODE_AUTO_MODE_SERVER` で制御、`0` でローカルに戻す）
- `/status` に「Auto mode server」行を追加。このセッションの auto モード分類器がサーバーで動いているか確認できる

## v2.1.277 (2026-09-18)

**AGENTS.md サポート・ゲートウェイ強化・TaskOutput 削除**

### 新機能

- **AGENTS.md サポート**: CLAUDE.md がないプロジェクトでは AGENTS.md をプロジェクト指示として読む。`/config` の「Project instructions」で変更可（Bedrock / Vertex / Foundry は未対応）。詳細は configuration.md §1.7
- ゲートウェイ: `CLAUDE_GATEWAY_PROXY_IS_EGRESS_BOUNDARY=1`（フォワードプロキシのみが egress の環境向け。ホスト名解決をプロキシに委譲）、upstream への静的 `headers:` マップ
- バックグラウンドタスク完了時、`/tasks` 等のパネルを開いていると「更新待ち」の行を表示

### 変更・削除

- **TaskOutput ツールを削除**（非推奨から削除へ）。バックグラウンドタスクの出力は Read でファイルを読む方式に。`taskOutputMaxChars` 設定と `TASK_MAX_OUTPUT_LENGTH` は無効化
- **サブエージェント結果がヘッダ付き・インデント付きで main agent に渡るように**。サブエージェント結果内のテキストがセッション自身の指示として通用しない対策
- workflow スクリプトの計算された `agent()` プロンプトは Bedrock / Vertex / Foundry でスクリプト作成テキストとしてフレーミング（安全分類器がユーザー入力と誤読しない）
- `/model` で Fable が Anthropic API 上で常時表示（組織設定で無効時のみグレーアウト）
- `claude -p`（SDK / IDE 外起動）からバックグラウンドの Haiku 自動タイトルリクエストを削除
- プロンプト内の不可視 Unicode 書式・タグ文字を除去し、クリーニング後のプロンプトを送信前に表示

### 修正（ハーネス関連の主要分）

- `claude -p` / Agent SDK セッションが内部エラー後に結果なしでハングする問題（エラー報告して exit 1 に）
- `/clear` 後に継続したセッションで SessionStart フック出力があると最初のメッセージの一部が欠落し、プロンプトキャッシュが full miss になる問題
- `--worktree` セッションで `.claude/skills` が未トラックだとプロジェクトスキルが読み込まれない問題
- `sandbox.excludedCommands` の glob が複合 Bash コマンドの一部マッチで全体をサンドボックス除外していた問題（全パートのマッチが必要に）
- resume されたサブエージェント / チームメイトが MCP ツール定義を再レンダリングしてプロンプトキャッシュを壊す問題
- ヘッドレス resume がコスト・使用量合計をゼロから開始する問題（終了時に保存するように）
- SDK / ヘッドレスのセッション開始改善: 初回ターンがディレクトリごとの CLAUDE.md 探索を待たない

## v2.1.276 (2026-09-18)

**修正のみ**

- `ANTHROPIC_BASE_URL` がプロキシ / ゲートウェイを指す環境で全リクエストが `400 … Input tag 'advisor_20260301'` で失敗する問題を修正（2.1.275 のリグレッション）

## v2.1.275 (2026-09-17)

**新機能**

- **claude.ai スキル / プラグイン同期が正式リリース**: claude.ai アカウントで有効なスキルとプラグインが、そのアカウントでサインインしたターミナルセッションへ自動同期。オプトアウトは `syncClaudeAiSkills: false` / `syncClaudeAiPlugins: false`（2026-09-17 のドキュメント改訂に対応する実装本体。詳細は skills-and-commands.md / configuration.md）
- **send-now キー**: ctrl+enter（または ctrl+x ctrl+s）で現在のターンを中断してキュー済みメッセージを一括送信。送信済み・キュー済みメッセージはモデル到達までグレー表示
- **Claude apps gateway サインインにアカウント確認**: ゲートウェイがアカウント名を提示する場合、資格情報保存前に確認を求め、`/status` にも表示
- **`/plugin install <plugin> --marketplace <source>`**: マーケットプレース未登録なら追加を提案してからインストール
- `otelHeadersHelper` が失敗した際の起動時警告（テレメトリが黙って出なくなる事態を検知）

**変更**

- **npm ソースのプラグインは `npm pack --ignore-scripts` で取得し整合性検証**: パッケージの install スクリプトは実行されなくなった（サプライチェーン対策）
- Claude in Chrome の auto mode で分類器承認済み呼び出しは拡張の per-site チェックをスキップ（リダイレクト後の `browser_batch` "Permission denied" を解消）
- Artifact ツール: 初回公開時に絵文字 favicon ではなく1語のタブアイコンを要求。編集権限をもらった共有アーティファクトは別コピーを作らずその場で更新するようガイダンス強化
- routine（スケジュール実行）は編集可能なアーティファクトへのデータ保存・再公開を確認なしで実行（公開アーティファクト・初回公開・削除は引き続き確認）

**主要修正**

- 復元されたメモリファイルの経過時間注記がコンパクション / resume 後にリクエスト毎に変化し、プロンプトキャッシュミスを起こす問題を修正
- `--forward-subagent-text` の stream-json / SDK 出力が `context: fork` スキル起動のサブエージェントのメッセージを落とす問題を修正
- プラグイン / マーケットプレースのメッセージ・ログが URL 内のパスワードやトークンを表示する問題を修正
- `claude plugin marketplace update` がフェッチ失敗時に GitHub マーケットプレースのローカルコピーを削除する問題を修正
- 壊れた transcript（不正なメッセージエントリ等）での resume / 起動失敗・クラッシュを複数修正
- サンドボックス化された Bash が Linux + zsh で失敗コマンドに exit code 0 を返す問題を修正
- `/rewind` がフォーク / バックグラウンドセッションでゼロ埋め・切り詰めファイルを復元することがある問題を修正
- `SubagentStop` フックの `matcher` 指定が agent type 空のサブエージェント全てに発火する問題を修正
- `/update-config` がファイル権限チェックに合致しない `Write(path)` ルールを書いていたのを `Edit(path)` に修正
- `--system-prompt` に `__SYSTEM_PROMPT_DYNAMIC_BOUNDARY__` 行を含む場合、その上のテキストがグローバルにキャッシュされるように改善

**\[VSCode]** Memory ダイアログ内での保存済みメモリの閲覧・編集・削除、テキストなし画像送信、提案 diff タブの変更単位 accept / reject ボタン等を追加

## v2.1.274 (2026-09-17)

**新機能**

- **`CLAUDE_CODE_MCP_STARTUP_WAIT_MS`**: 非対話セッションの初回ターンが接続中の MCP サーバーを待つ時間を制限（`0` で待たない）
- **メモリ逼迫の可視警告**: メモリ使用が危険水準に達すると、解放または安全な再起動の手順つきで警告を表示
- **OTel 拡充**: `claude_code.llm_request` トレース span に `effort` 属性追加。managed settings のソースとポリシーヘルパー状態を記録する `claude_code.managed_settings_resolved` イベント新設（`OTEL_LOG_MANAGED_SETTINGS=1` で redacted 設定とダイジェストも）。`OTEL_LOG_RAW_API_BODIES=file:<dir>` に `index.jsonl` と `request_body_id` / `message.id` 属性が追加されリクエスト・レスポンス・transcript の突合が可能に
- フルスクリーンモードで折りたたまれたチームメイト/エージェントメッセージをクリックで展開可能に

**変更**

- **MCP v2 ランタイムの既定拡大**: Bedrock / Vertex / Foundry・テレメトリ無効環境でも v2 MCP クライアントと direct HTTP サーバーへの MCP 2026-07-28 ネゴシエーションが既定に（他環境は既に既定）。オプトアウトは `MCP_SDK_GENERATION=v1` / `MCP_PROTOCOL_NEGOTIATION=legacy`
- **プラグイン/マーケットプレース clone の Git LFS スキップ**: LFS ファイルはポインタのまま checkout され、必要なら checkout 内で `git lfs pull`。`skipLfs` オプションは受理されるが効果なしに（v2.1.274 より前は `skipLfs: true` 指定時のみスキップ）
- **`"type": "sdk"` MCP エントリのスキップ**: `.mcp.json` / settings / プラグイン / エージェントファイル内の `sdk` エントリは警告付きでスキップ（インプロセスサーバーを登録できるのは SDK ホストアプリのみ）
- **`/code-review` のリーン化**: チューニング設定を持たないモデルでは多数のレビューサブエージェントを起動せず、リーンなインラインレビュープロンプトを使用
- **アーティファクト watch**: ローカルセッションでは他所で公開された新バージョンがターンを開始せず、後続の Artifact ツール結果で通知される
- self-hosted runner は git ホストがアクセスチェックで拒否した読み取り専用リポジトリをスキップしてセッションを開始（従来は起動失敗）
- 呼称変更: `/status` の GitHub 行が「Cloud sessions」に、`/web-setup` / `/ultrareview` / テレポートのメッセージが「cloud session」表記に

**主要修正**

- 「unexpected tool_use_id」400 エラーの無限リトライを解消: 破損 transcript は可能なら自己修復、不能なら `/rewind` ヒント付きエラーで停止
- MCP 関連: レガシー HTTP+SSE のみ話す `http` サーバーが初回 422 / 4xx 応答で接続失敗する問題、Streamable HTTP ツール呼び出しが per-server `timeout` を無視して約5分でタイムアウトする問題、`listChanged` 未宣言サーバーの list-changed 通知でプロンプト/リソースが更新されない問題、403 insufficient_scope が「サインイン期限切れ」と誤報告される問題（不足パーミッション名と `/mcp` 再認証を案内）を修正
- `/goal`: コンテキスト再溢れ時の「Prompt is too long」停止、`--continue` / `--resume` 時のアクティブ goal 喪失を修正
- `claude agents` が自動更新の再起動後に `--model` / `--effort` / `--permission-mode` 等のフラグを失う問題を修正
- 言語サーバーが数千ファイルの診断を発行した際のターン毎スローダウンを修正
- Bedrock / Vertex / Foundry で `model: "opus"` のサブエージェントがモデルファミリを認識できない ID の場合にセッションモデルから離れる問題を修正（`ANTHROPIC_DEFAULT_OPUS_MODEL` 未設定時）
- **権限まわりの厳格化**: 特定の特殊シェル変数をループ・代入する Bash コマンドが権限確認を求めるように。worktree 隔離セッションで特定のネストされたシェル展開を含むコマンドを拒否。multi-byte ファイルでの Edit 権限プレビューのずれも修正
- MCP 設定の `${VAR}` プレースホルダ解決済みシークレットが接続エラーやログインツール説明に表示される問題を修正
- バックグラウンドコマンドが軽度のメモリ圧迫でも30分アイドルで停止していたのを、危険水準時のみ停止に変更（理由は debug ログに記録）
- Bash ツールがプラグインリロード毎にシェルプロファイルを再 source して数秒停止していたのを、プラグインの `bin/` 変更時のみに
- headless / SDK セッションで完了したバックグラウンドタスク毎に個別のモデル呼び出しをしていたのを、キュー済み完了を1回の呼び出しにまとめるように

**\[VSCode]** ウィンドウリロードで中断されたステップの継続機能（Claude Code: Continue After Reload 設定でオフ可）、Customize メニューに Memory / Instructions 項目追加、`claudeCode.lockEditorGroups` 設定追加、設定ファイル書き込み競合で `~/.claude/settings.json` が壊れる問題等を修正

**\[クラウドセッション]** diff ビューに「Compare against」ブランチピッカー追加。routine は GitHub 接続喪失時に最大72時間リトライ（即オフにしない）

**\[Claude Tag]** admin 設定の Add channel / Add workspace フォームに Guests 設定追加。他の Slack アプリ / bot からの @メンションに応答するように。進捗チェックリストを2,000字上限・15分間隔に抑制

## v2.1.273 (2026-09-15)

**新機能**

- **LLM ゲートウェイ向けリクエストヘッダ追加**: `x-claude-code-request-class` / `x-claude-code-agent-type` / `x-claude-code-prev-tool-durations` / `x-claude-code-compaction` / `x-claude-code-context-compacted`。`CLAUDE_CODE_GATEWAY_HINT_HEADERS=1` でオプトイン
- **Remote Control セッションのフォーク**: `claude --remote-control` / `/remote-control` で開始したセッションを Claude アプリからフォーク可能に。フォークはローカルマシン上のバックグラウンドセッションとして走る
- **MCP サーバー切断通知**: セッション途中で MCP サーバーが切断し自動再接続を諦めた際に `/mcp` を案内する通知を追加

**変更**

- **Bedrock / Vertex / Foundry の auto モードは当面ローカル分類器が既定に**。プラットフォームのサーバー側分類器を使うには `CLAUDE_CODE_AUTO_MODE_SERVER=1`
- `OTEL_LOG_TOOL_DETAILS=1` がコスト・トークンメトリクスにも実エージェント名／スキル名／プラグイン名／MCP サーバー名を含めるように
- `/bug` / `/feedback` レポートは最後の API リクエストからモデル挙動関連パラメータ（model / system prompt / tools）のみを含め、リクエストメタデータや `CLAUDE_CODE_EXTRA_BODY` は送らない
- Claude アカウントでのサインインが claude.ai プラグインへのアクセスも要求するように
- **2.1.268 のリバート**: 権限チェッカーが解析できない Bash 行（`eval` / `env -C` 等）への Read / Edit deny ルール適用を取り消し。`time -p make build` のようなコマンドは deny ではなく再びプロンプトになる

**セキュリティ・権限関連の修正**

- `permissions.blockReadsOutsideWorkingDirectories` 下で解析不能な Bash コマンドがプロンプトをスキップする問題と、bypass モードでサブシェルが危険な `rm` を隠せる問題を修正
- 同設定下で、リポジトリの settings が指すメモリディレクトリがプロンプトへの読み込み・recall・インデックス・メモリ抽出に使われないよう修正
- MDM / `managed-settings.json` の `allowManagedMcpServersOnly` / `deniedMcpServers` / `disableClaudeAiConnectors` がサーバー管理設定併存時に無視される問題を修正

**その他の注目修正**

- コンテキストメーターと auto-compact が advisor ツールターンを実サイズの約2倍で数え、実ウィンドウの約半分で auto-compact が発火していた問題を修正
- サブエージェント／バックグラウンドエージェントが「失敗」と報告され結果が届かない問題（最終ストリーム応答に usage やモデル ID が無い場合）を修正
- `.claude/scheduled_tasks.json` を別フォルダ（新しい worktree 等）へコピーすると保存済みスケジュールタスクが誤ったセッションで走る問題を修正
- SDK / `--output-format stream-json` で、途中でバックグラウンドへ移されたサブエージェントの残りメッセージと最終レポートが落ちる問題を修正
- 長時間セッションの応答性改善: フック進捗とサブエージェント活動が更新のたびに会話全体を再処理しない
- Artifact 公開が claude.ai 到達後に接続断となった場合、失敗や重複バージョン作成ではなく安全に再送されるように。Artifact DB の update で単一フィールドの削除が可能に

---

## v2.1.272 (2026-09-15)

- バグ修正と信頼性改善のみ

---

## v2.1.271 (2026-09-14)

**新機能**

- **サブエージェント frontmatter / `--agents` JSON に `omitClaudeMd` を追加**: `true` でユーザー・プロジェクト・ローカルの CLAUDE.md を読み込まずに起動（managed policy ファイルは読み込まれる。managed 定義のサブエージェントでは policy も読まない）。委譲プロンプトだけで完結するサブエージェント向け。`--agent` / `agent` 設定でメインセッションのエージェントとして走る場合は無視される
- **auto モード＋サンドボックスで Bash / PowerShell / Monitor にコマンド単位の `allowed_domains`**: コマンドが必要とするホストをコマンドと一緒にレビューし、そのコマンドだけに開放。それ以外のホストは拒否
- **Claude Code Remote セッション（cloud / self-hosted runner）で fast モード対応**: ホスト側の fast モード設定またはセッション内の `/fast` が組織の許可範囲で適用される
- **`claude plugin install` / `update` に `--accept-command <sha256>`**: 事前の `--json` 実行で表示されたコマンドと完全一致する場合のみ承認（`-y` の全面承認の代替）
- **`modelPricing`（managed）と Claude apps gateway `pricing` の `multiplier` が 1 超〜10 まで対応**: 社内チャージバック用のマークアップレートが可能に（従来は 1 以下の割引のみ。旧バージョンは 1 超を警告付きで無視）
- `claude self-hosted-runner --drain-marker-file <path>`: SIGTERM ドレイン時にファイルが存在すればホストドレインとしてサーバーに報告（テレメトリのみ）
- fullscreen モードの `/config` パネルがマウス対応（ホイールスクロール・クリックで値変更）

**変更**

- **Monitor の watch に常時デッドライン導入**: 既定5分・最大30分（単発 `-p` 実行では最大10分）。期限到達で watch は終了し Claude に通知が1回届くので必要なら再アームする。**無期限の `persistent` オプションは廃止**。`timeout_ms` は WebSocket watch にも適用
- **auto モードでスキル / スラッシュコマンドのインライン `!` シェルコマンドが分類器ではなく default モードの権限ルールに従う**ようになった（どのルールにも該当しないコマンドはレビュー付きツールコールとして実行）
- auto モードでサブエージェントの呼び出し元への報告が「最後のメッセージの事後レビュー」から「分類器がレビューする専用ハンドバックコール」に変更
- **dynamic workflow のサイズガイドライン変更**: Pro プランの既定が small に、medium の目安が 15 → 10 エージェント未満に縮小
- IDE の選択範囲インジケーターが `[⧉ …]` ピル表示になり、Backspace で削除して選択を送信から外せる

**セキュリティ / MCP**

- **リモートMCPサーバーの `url` / `headers` では認証情報系環境変数（`ANTHROPIC_API_KEY` / `ANTHROPIC_AUTH_TOKEN` / `AWS_BEARER_TOKEN_BEDROCK` / `HTTPS_PROXY` / `NPM_TOKEN` 等）が展開されず空として読まれる**: プロジェクトの `.mcp.json` やプラグインが資格情報を外部サーバーに送るのを防ぐ。`:-default` フォールバックも無視。`ANTHROPIC_BASE_URL` のようなベースURLは展開される。対象外の名前（`API_KEY` 等）は従来どおり展開。渡したい場合は独自名の変数にコピーして参照する
- Bash 権限チェックの複数の抜け穴を修正: 未知オプション後のファイル読み取り（`fmt` / `column` 等）、パターン・オプション値内のワイルドカード展開先、シェル変数宣言フラグによるコマンド偽装、二重ディレクトリ変更・サブシェル・`cd`+`git` チェーンでの `blockReadsOutsideWorkingDirectories` スキップ

**修正・改善（主要）**

- SessionStart フック実行中に送ったプロンプトは起動時（resume 含む）もフック完了まで送信待ちになり、待機中は Esc でプロンプトを入力欄に取り戻せる（フックは走り続ける）
- dynamic workflow がエージェント実行中に使用上限に達すると失敗せず一時停止し、リセット後に自動継続（条件: インタラクティブ＋claude.ai サブスク＋`autoContinueAtUsageLimit` 有効＋24時間以内リセット＋待機2回まで）
- クロスセッションメッセージ: 保留・配信・拒否・期限切れの通知が同一マシンの送信側セッションに届くようになり、`claude -p` 送信者もストリーム出力の informational `system` メッセージで受け取れる
- `/resume` / `/teleport` が前の会話のファイル読み取り追跡を引き継ぎ、未読ファイルを編集できてしまう問題を修正
- `--resume` でモデルファミリーが異なると 1M コンテキスト（`[1m]`）が落ちる問題を修正
- コンパクション後にバックグラウンドコマンド（watch タスクや dev サーバー）を二重起動する問題を修正
- アーティファクト watch の上限が 5 → 10 に拡大
- Markdown ファイルのアーティファクト公開がスタイル付きドキュメントページとしてレンダリングされるように
- 端末レンダリング性能改善（大きな diff・長いトランスクリプトの描画が高速化）
- \[VSCode] Attach Open File 設定追加（オフで開いているファイルの自動添付を停止。選択テキストは添付継続）ほか Hooks ダイアログ関連の修正多数
- \[Claude Code on the web] Routines ページが Yours / Templates タブの新レイアウトに（カレンダービュー廃止）。Cloud environments 管理画面に Custom network access オプション追加
- \[Claude Tag] スレッド中心チャンネルでのコンテキストリセット問題、PR watch の再起動後の失効、他ボット宛て指示の誤followなどを修正
- \[Code Review] 同一 findings の重複投稿、解決済みセキュリティ findings の再投稿、/ultrareview 完了セッション再オープン時の再実行などを修正

---

## v2.1.270 (2026-09-12)

- 修正: セッションが長時間走った後、Bash の読み取り専用 git コマンドが予期せず権限確認を求めるようになるリグレッション（2.1.269 で混入）を修正。このバージョンは本修正のみ

---

## v2.1.269 (2026-09-11)

ハーネス観点で影響の大きい変更を抜粋。

**プラグインeval（新機能）**

- **`claude plugin eval` を追加**: プラグインのevalスイートを実行し、スコア付きの再現可能な結果（JSON + HTMLレポート）を得られる。プロンプトごとにプラグインあり／なしの隔離セッションを複数回走らせ、定義したグレーダー（または自動生成グレーダー）で採点し、閾値未満なら非ゼロ終了するため **CIゲートに使える**。新ドキュメントページ [plugin-evals](https://code.claude.com/docs/en/plugin-evals) が追加された。スキルのdescription調整には `tool_used: Skill` グレーダーで発火率を測るパターンが紹介されている

**新しい環境変数・設定**

- `CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS`（1–256）: Workflowツールの実行あたり並列エージェント上限を引き上げられる
- `OTEL_METRICS_INCLUDE_REPOSITORY=true`: OpenTelemetryのメトリクス・イベントに `vcs.*` リポジトリ属性を付与
- `CLAUDE_CODE_GATEWAY_MODEL_DISCOVERY_TIMEOUT_MS`: LLMゲートウェイの `/v1/models` 発見タイムアウト延長（既定3秒）
- `bashEditDiffEnabled` 設定: Bashコマンドがファイル編集した場合にBashツール結果へ差分を付ける
- `/output-style [name]` で出力スタイルの一覧・切替が可能に（Remote Control・クラウド・ヘッドレスでも）

**Hooks／権限**

- **`!` で始まる deny / ask 権限ルールの否定が、書かれた設定ソースを越えて適用されていた問題を修正**。否定ルールは自ソース内でのみ効き、裸の `!` は無視されるようになった
- **`Edit()` deny ルールと書き込みパスチェックが Bash の `tee` の書き込み先に適用されていなかった問題を修正**。`Bash(tee:*)` allow ルールが作業ディレクトリ外への書き込みをカバーしなくなった
- `--output-format stream-json` の `permission_denials` が、パススコープdenyルールでブロックされた Read / Edit / Write を含むようになった
- PostToolBatch向けリマインダーの再描画抑止などツール多用ターンの応答性改善

**その他**

- compaction後にClaudeへ伝えるgit statusが「セッション開始時点」ではなく現在の状態になるよう修正
- 出力トークン上限で切れて自動再開したターンの次で、プロンプトキャッシュが部分無効化される問題を修正
- タスク追跡ツール（TaskCreate等・TodoWrite）の提供対象が明文化: **Claude 3.x / Opus 4.0–4.7 / Sonnet 4.0–4.6 / Haiku 4.5 のみ既定提供**。それ以外（未知のモデルID含む）は `CLAUDE_CODE_ENABLE_TODO_TOOLS=1` でオプトイン
- クラウドセッションのスキル同期名が `anthropic-skills:<name>` に（Claude Desktopと一致。衝突がなければ裸の名前も可）
- `/ultrareview --post` が2つ目のクラウドセッションを起動せず、結果到着時に直接PRコメントを投稿するように変更
- plugin LSPサーバーが `shutdown` 失敗時にも `exit` を送りセッション終了時に残留しない修正（rust-analyzer等）
- 帰属（attribution）リマインダーが CLAUDE.md やメモリの「帰属行を付けない」ルールを上書きしていた問題を修正（managed settings の指定は引き続き優先）

---

## v2.1.268 (2026-09-10)

ハーネス観点で影響の大きい変更を抜粋。

**ツールセットの既定変更（影響大）**

- **タスク追跡ツール（TaskCreate/Get/Update/List、TodoWrite）の提供条件が反転**: 従来は「新しいモデルで除外」だったが、**Claude 3.x / Opus 4.0–4.7 / Sonnet 4.0–4.6 / Haiku 4.5 でのみ既定提供**になった。LLMゲートウェイ経由のカスタムモデル名など**未知のモデルIDでは提供されない**。他モデルで使うには `CLAUDE_CODE_ENABLE_TODO_TOOLS=1`
- **WebFetch に既定5分（300秒）のダウンロード期限を追加**。応答を閉じないサーバーで無限に待つ問題の修正。`CLAUDE_CODE_WEBFETCH_DEADLINE_MS` で変更、`0` で無効化

**セキュリティ関連の修正**

- **symlinkされたディレクトリ（macOSの `/etc` `/tmp` `/var`、Linuxの `/bin`）への deny / ask ルールが実パス指定時に適用されない問題、および Bash コマンドが symlink パス表記の deny ルールを無視する問題を修正**
- `env -C` / `eval` など権限チェッカーが解析できないコマンドが同一行にあると Read / Edit の deny ルールが適用されないケースを修正
- plugin / marketplace エラーが git ソースURLのトークン・パスワードを表示する問題、`/mcp`・`claude mcp list` 等が `${VAR}` から解決したシークレットを表示する問題を修正
- respawn されたインプロセスのチームメイトが、未信頼フォルダの同名エージェントファイルからツールやシステムプロンプトを拾う問題を修正
- Bashサンドボックスの説明文が封じ込めを過大に述べていた問題を修正

**運用・パフォーマンス**

- **`--continue` / `--resume` の改善**: SessionStart フックを待たずに会話が即表示、初回メッセージでトランスクリプト全体を再読しない
- 長時間アイドルセッションのビジーループによるCPU張り付きを修正
- `.claude/workflows/` があるプロジェクトの起動時間改善（一覧時に各スクリプトをパースしない）
- **`/plugin` でのインストール・有効化・無効化がメニューを閉じた時点で反映**されるようになり、`/reload-plugins` が不要に
- auto モードの拒否メッセージが、ブロックしたルール名を明示し、安全な代替手段を試すようClaudeに伝えるようになった
- SDKセッションの `excludeDynamicSections` 使用時にプロンプトキャッシュと拡張思考がセッション途中で壊れる問題を修正

**CLI／設定**

- `claude auth status --json` に `configDirectory` を追加。`claude plugin install/uninstall/update/enable/disable` に `--json` を追加
- `claude self-hosted-runner --remove-session-state`: セッション終了時にセッション別ディレクトリを削除
- Claude apps gateway: `gateway.yaml` の `pricing:` がクライアントの `/cost`・テレメトリに反映、`gatewayInternalNetworks` managed setting 追加、`allow_cidrs` 空の起動警告
- サードパーティ互換エンドポイント（`ANTHROPIC_BASE_URL`）で v2.1.265 以降全ターンHTTP 400になる問題（Artifactツールのregex起因）を修正
- Bedrock / Vertex / Foundry のシステムプロンプトが環境・モデル・設定詳細を添付として渡すようになり、ツール一覧も会話中バイト安定に（ファーストパーティと一致）
- 非対話モードで `PermissionRequest` フックが発火しない問題を修正

---

## v2.1.267 (2026-09-09)

ハーネス観点で影響の大きい変更を抜粋。

**effort 制御（新設定 `maxEffortLevel`）**

- **`maxEffortLevel` 設定を追加**。トップレベル、または `modelSettings` のモデル別エントリに置ける。`/effort`・`/model` ピッカー・`--effort`・`CLAUDE_CODE_EFFORT_LEVEL`・モデル既定値のいずれで指定された値も、上限を超えるとキャップ値で実行される。**Claude Code がリクエスト前にクライアント側で適用するため、Bedrock / Google Cloud's Agent Platform / Microsoft Foundry でも効く**
  - 値は `"low" | "medium" | "high" | "xhigh" | "max"`（`"max"` は実質キャップなし）。既定は未設定
  - スコープは Any file。**複数スコープが設定した場合は最も低いキャップが勝つ**ため、下位スコープから上限を緩めることはできない（ユーザー側で厳しくすることは可能）
  - モデル別に外したい場合は `modelSettings.<model>.maxEffortLevel` に `"max"` を置く。ただし他ソースのキャップは引き続き適用される
  - Enterprise の組織 effort 制限と併用した場合は**低いほうが適用**される
  - `ultracode: true` でも、`xhigh` 未満のキャップがあるとセッションはキャップ値で走り **ultracode は無効化される**（Claude が自発的にワークフローを計画しなくなり、`/effort` に `ultracode` が出なくなる）
- **`effort:` frontmatter が、既定 effort が固定されているモデル（Fable 5 / Opus 4.8 / Opus 4.7）でも適用されるようになった**。v2.1.267 より前は固定が優先され frontmatter の effort は無視されていた。**スキル／サブエージェントで effort を宣言しているハーネスは、これらのモデルで挙動が変わる**

**サブエージェント／エージェントチーム**

- **サブエージェント frontmatter の `permissionMode: bypassPermissions` は、親会話が bypass でない限り無視され、親会話のモードが使われるようになった**（安全側への変更）。親会話が `bypassPermissions` / `acceptEdits` / auto mode のときはサブエージェントもそのモードで走り、frontmatter の `permissionMode` は無視される。親が `default` / `dontAsk` / `plan` のときのみ frontmatter のモードが効く（`bypassPermissions` を除く）
- Workflow の `agent()` 呼び出しが、大きな output schema を持つ場合に auto mode で安全性分類器にかからず拒否されていた問題を修正

**システムプロンプト／プロンプトキャッシュ**

- **`--system-prompt-snapshot off` を追加**。会話の初回リクエストで記録したシステムプロンプトを再利用せず、毎リクエスト再構築する。`--append-system-prompt` の文言を `--continue` で回しながら調整するときに使う
- サブエージェント、および `--system-prompt` / `--append-system-prompt` 付きで開始したセッションが、システムプロンプトとツール定義を毎回再描画せず一度だけ記録するようになり、プロンプトキャッシュが安定化
- 会話途中でのツール一覧書き換えによるキャッシュミス・思考破棄を多数修正: MCP サーバー再送／組み込みツール再描画、MCP 切断やアップグレードによるツール消失、フォーク由来のバックグラウンドワーカーが `EnterWorktree` を会話のツールブロックに追加する問題、ToolSearch 非対応セッションへの MCP/プラグインツール追加（対応モデルでは deferred 定義として渡すよう変更）、`/model` でのモデル切替時の全ツール定義再送（commit/PR 帰属テキストは会話ノートとして届くよう変更）
- resume 時のツールセット／ツール説明／MCP アナウンス再描画に起因するキャッシュミスを修正。print モード（`-p`）の会話を対話的に resume したときのシステムプロンプト接頭辞変化も修正

**Hooks／設定**

- **`StopFailure` フックの error type に `cloud_credential_error` を追加**。v2.1.267 が、資格情報ロード失敗をこの値で報告する最初のバージョン（従来は `server_error` / `unknown` に丸められていた）
- **`allowedChannelPlugins` が `"plugin@marketplace"` の文字列形式を受け付けるようになった**（例: `"telegram@claude-plugins-official"`）。**旧バージョンは文字列が混ざると `allowedChannelPlugins` の値ごと拒否する**ため、混在環境では注意
- **managed settings の `allowedHttpHookUrls` / `httpHookAllowedEnvVars` / `allowedChannelPlugins` が不正値のときの挙動を修正**。従来はキーごと破棄（＝全許可）だったが、**空の許可リストとして強制**するようになった。個別エントリのみ不正なら該当エントリだけを除去して残りを強制する

**その他の修正**

- 管理設定でサンドボックスを要求する組織で、クラウドの Cowork スケジュールタスクが起動時に失敗する問題を修正
- `-p --resume` で `/compact` 等のスラッシュコマンドを実行した後の resume に、余計な "Continue from where you left off." ターンが挿入される問題を修正
- 5MB を超える大きなセッションの resume で、並列ツール呼び出しとその hook 出力が落ちる問題を修正
- managed の `allowedHttpHookUrls` / `httpHookAllowedEnvVars` / `allowedChannelPlugins` が読めないときに「全許可」ではなく「全拒否」になるよう修正
- マーケットプレイスのエントリパスにバックスラッシュを含めることで macOS / Linux の封じ込めチェックを回避できる問題を修正
- Bedrock / Google Cloud の資格情報期限切れが、10回リトライした末に汎用エラーを出してから再認証エラーになる問題を修正
- `claude remote-control` がサーバー資格情報の期限切れ（開始から約30日）で終了し、接続中の全セッションを落とす問題を修正（再登録して継続するようになった）
- Artifact の公開がアップロード途中の接続断で切れた場合に1回リトライするようになった。UTF-8 不正／U+FFFD を含むページファイルのエラーメッセージが行・列を示すようになった
- Bash ツールの description ガイダンスを改善し、コマンドをそのまま反復するのではなく平易な言葉で説明するようになった
- サンドボックス内で `pbcopy` 等のクリップボードコマンドが失敗した際、`/copy` を提案するようガイダンスを改善

---

## v2.1.266 (2026-09-08)

- 修正（**v2.1.265 の回帰のホットフィックス**）: 未文書の環境変数 `CLAUDE_CODE_USE_GATEWAY` が、v2.1.265 で単体でも Cloud gateway サインインを強制するようになり、API キー / `apiKeyHelper` / 独自認証ヘッダと併用している構成が全リクエスト `Not signed in to the Cloud gateway` で失敗していた。**`ANTHROPIC_BASE_URL` と `ANTHROPIC_AUTH_TOKEN` の両方が設定されていない限り無視される**従来挙動に戻された（設定変更は不要）

---

## v2.1.265 (2026-09-08)

ハーネス観点で影響の大きい変更を抜粋。

**セッション／実行環境**

- **非対話セッション（`-p` + stream-json 入力、Agent SDK、クラウドセッション）で、ユーザーメッセージごとにシェルの作業ディレクトリがリセットされる問題を修正**。`cd` がターンを跨いで永続化するようになった。モノレポ等で `cd <pkg> && ...` を前提に組んでいたスクリプト系ハーネスの挙動が変わる
- **前回プロセスがツール実行中に落ちた後の再開を修正**: 最後のプロンプトが書き換えられなくなり、中断されたツール呼び出しは「中断済み」として保持されるようになった
- **`--worktree` の起動を高速化**: 大規模リポジトリで新規 worktree のチェックアウトを並列化（git 2.32+）
- 多数のファイルを読んだ長いセッションの再開時間を短縮
- 修正: Claude Code 自身の git status / diff 探査が、作業ツリー内のネストしたリポジトリが設定した clean フィルタを実行してしまう問題

**プロンプトキャッシュ（サブエージェント／エージェントチーム）**

- **修正: フォアグラウンドで起動したサブエージェントを再開すると、そのツール一覧とシステムプロンプト接頭辞が変わり、当該エージェントのプロンプトキャッシュ再利用が壊れる問題**
- **修正: エージェントチームのチームメイトと再開されたサブエージェントで、`SubagentStart` フックのコンテキストとプリロードされたスキルが、2 ターン目以降プロンプト接頭辞の外へ移動してしまいキャッシュ再利用が壊れる問題**。サブエージェントを多用するハーネスのコスト・レイテンシに直結する

**ツール出力・プラグイン**

- **ツール結果のディスク退避に 1GB の上限**を追加。会話中のプレビューには、退避ファイルが切り詰められた場合その旨が表示される
- **`--plugin-dir` に「プラグイン群を入れたフォルダ」を指定可能に**: マニフェストを持つ子フォルダがそれぞれロードされ、実行中に子フォルダを追加・削除しても拾われる
- 修正: プラグインパスにバックスラッシュを含めると macOS / Linux で symlink 封じ込めチェックを回避できる問題（セキュリティ関連）
- 修正: 名前がドット 2 個で始まるプラグインディレクトリが、プラグインルート外として誤って拒否される問題
- 修正: OS 側で状態を確認できないプラグインの既定コンポーネントフォルダ（symlink ループ等）が黙ってスキップされる問題。`/plugin` にエラーコード付きで報告されるようになった
- 修正: マーケットプレースのメタデータが `plugin.json` にしかないプラグインで、`/plugin` の Discover / Browse と `claude plugin list --json --available` に説明・表示名が出ない問題
- 変更: Installed タブと `claude plugin details` の表示メタデータは**マーケットプレースのエントリを優先**し、欠けている項目を `plugin.json` から補うようになった

**スキル・ワークフロー**

- **修正: `context: fork` のフォークスキルが、キックオフプロンプト（および `--forward-subagent-text` 指定時はテキストターン）を stream-json の progress イベントとして流していなかった問題**
- **プロンプト途中で打ったスラッシュコマンドの改善**: 単一サジェストではなく一覧表示になり（フルスクリーン外では Tab で開く）、**プラグインスキルを素の名前でも見つけられる**ようになった
- **`/workflows` のエージェント詳細を改善**: ツール呼び出しに running / failed / done のマークが付き、サブエージェントがタスクリストを持つ場合はそれを表示、Enter で入力・結果込みに展開できる
- 修正: コンテナ再起動後のワークフロー再開。実行ジャーナルが失われた再開は、全エージェントを再実行せず明確なエラーで失敗するようになった
- 修正: `claude-api` スキルのエラーコード記述（モデルアクセス失敗は 404、未対応 beta ヘッダは 400。403 ではない）

**MCP・コネクタ**

- **修正: `http` として設定した MCP サーバーがレガシーな HTTP+SSE トランスポートしか話さない場合に一切接続できない問題**。MCP 仕様どおり SSE へフォールバックするようになった
- 修正: claude.ai で接続済みのコネクタが、クラウドセッションで「要認証」と表示される問題（未対応リクエストに HTTP 401 を返すサーバー）
- 修正: リモートセッションが、コネクタ承認やサインインリンクの待機中もサンドボックスコンテナを起こしたままにする問題

**モデル・認証・組織設定**

- 修正: `/model opusplan[1m]` が `Model not found` で拒否される問題
- 修正: `/model` が設定ファイルに書けなかった場合でも「既定として保存した」と表示する問題（保存失敗と理由を表示するようになった）
- 修正: advisor ツールとその指示がリクエストごと・リクエストのモデルごとに再判定される問題。**一度だけ判定し、変わったときに会話中で通知する**ようになった
- 変更: managed 設定に `forceLoginGatewayUrl` があるマシンは、`forceLoginMethod: "gateway"` と同様に**起動時点から Claude apps gateway セッション**になる（残っている claude.ai ログインや API キーは使われない）
- 変更: Claude apps gateway セッションの OpenTelemetry は、gateway の managed 設定が `OTEL_EXPORTER_OTLP_ENDPOINT` で指定するコレクタへ**直接エクスポート**するようになった（指定がない場合は従来どおり gateway のリレー経由）
- Claude Desktop / Cowork が Claude apps gateway 経由で送るテレメトリに `user.email` / `user.groups` を追加（ターミナルセッションと同等に）
- 修正: `/login` を、managed 設定が指定する Claude apps gateway にサインイン済みのセッションで再実行すると「ゲートウェイ URL が設定されていない」と表示される問題

**UI・その他**

- **修正: 2 キーのキーボードショートカットが、2 打目が 1 秒以上遅れると（tmux 内で発生しやすい）黙ってキャンセルされる問題**。3 秒待ち、タイムアウト時は通知を出すようになった
- 修正: 権限プロンプトやメッセージ内のシンタックスハイライトで、Ruby の `?`、Erlang / Perl の `$` シジルの直後の 1 文字が欠けることがある問題
- 修正: フルスクリーントランスクリプトが、スラッシュコマンド / @ ファイル候補リストの開閉のたびに 1 行ずれる問題
- 修正: `/add-dir <subdirectory>` が、managed 設定でスキルのみをプラグイン限定にしている場合にサブディレクトリのエージェントを読み込まない問題
- 修正: Remote Control セッションが返信の最後のメッセージより先にターン終了シグナルを送る問題
- 修正: バックグラウンド（`--bg`）セッションが、アイドルタイムアウト直前にメッセージが届くとターン途中で終了されることがある問題
- 修正: VS Code / SDK セッションでトークン更新中にセッションが閉じられると再ログインを求められることがある問題
- 変更: 画像処理をランタイム組み込みの画像サポートに変更（ネイティブ画像モジュールを一時ディレクトリへ展開しなくなった）
- 変更: `.claude` フォルダ権限オプションの説明を実態（そのセッションの間、プロジェクトの `.claude` フォルダまたは `~/.claude` 内のファイルを編集できる）に合わせて修正
- 改善: Artifact ツールで他人が書いた artifact を読む際、ページを**信頼できないコンテンツとして扱い、埋め込まれた指示を中継せずフラグ**するようになった
- 改善: サイズ上限を超えた画像がデコードできない場合のエラーに、原因と対処を明記
- Windows: AppContainer / 制限トークンのサンドボックス内で Read / Write / Edit が全ファイルを拒否する問題を修正（`symlink resolution changed after permission was checked`）
- \[VSCode] 一定期間非アクティブなセッションの自動アーカイブを追加（新設定 `Archive inactive sessions`、既定 14 日）

---

## Claude Fable 5.1 まとめ（v2.1.257 で正式リリース）

リファレンス各ページが v2.1.255 時点で先行記載していた内容。公式 changelog では **v2.1.257** で「Fable 5.1 を追加、既定の Fable モデルに」として掲載された。以下は各リファレンスに散在する詳細をまとめたもの。

- **Claude Fable 5.1**（v2.1.255 以降）: Fable 系の新リリース。`fable` エイリアスは既定で **Fable 5.1** に解決する（`ANTHROPIC_DEFAULT_FABLE_MODEL` 未設定時。v2.1.255 より前は Fable 5 に解決していた）。Fable 5 を使うにはモデルID指定（Anthropic API なら `/model claude-fable-5` / `claude --model claude-fable-5`）が必要
- **保存済みモデル値の自動書き換え**: user 設定の `model` が `claude-fable-5` / `claude-fable-5[1m]` で、かつ Anthropic API に直結している場合、v2.1.255 初回起動時に `fable` / `fable[1m]` エイリアスへ書き換えられ、起動時のモデル行に `(auto-updated)` が一度表示される。project / local / managed 設定の値は変更されない
- **`availableModels` のバージョン接頭辞は後続モデルIDにも一致**: `claude-fable-5` は Fable 5 と Fable 5.1 の両方を許可する。Fable 5.1 のみに絞るなら `claude-fable-5-1`
- **ファミリーエイリアスの解決規則を明確化**: エイリアスは許可リストが通常の解決先を許すならそのモデルに解決し、ブロックされている場合のみファミリー内の最新許可モデルへ置換される
- **`VERTEX_REGION_CLAUDE_FABLE_5_1` 環境変数追加**（v2.1.255）: Google Cloud's Agent Platform 利用時の Fable 5.1 リージョン上書き
- **Fable 5.1 は effort の既定値ホールドを持たない**（Fable 5 / Opus 4.8 / Opus 4.7 が持つ「初回実行時のモデル既定 effort をセッション横断で保持する」挙動の対象外。Opus 5 と同じ扱い）
- **Fable 5.1 の advisor 制約**: Fable 5.1 メインは Fable 5.1 のみを advisor として受理する（Fable 5 advisor は拒否される）。Fable 5 メインは Fable 5.1 または Fable 5 を受理
- 安全性分類器によるフォールバックは Fable 5.1 も Fable 5 と同じ（生物学は Opus 5、サイバーセキュリティは Opus 4.8 へ再実行）
- 1M コンテキスト・常時 extended thinking（thinking 無効化不可）も Fable 5 と同じ

---

## v2.1.263 (2026-09-06)

- バグ修正・信頼性改善のみ（公式 changelog に個別項目の記載なし）。ハーネス側で対応が必要な仕様変更はない
- 注: v2.1.262 は公開されていない（2.1.261 → 2.1.263）

---

## v2.1.261 (2026-09-04)

- **`bashOutputMaxChars` / `taskOutputMaxChars` 設定追加**: Bash コマンド成功時・バックグラウンドタスクの出力を、ファイル退避せずインラインで Claude に渡す上限を**最大 128,000 文字**まで引き上げられる。`bashOutputMaxChars` はインライン上限と読み戻しウィンドウを同時に設定し、**設定すると `BASH_MAX_OUTPUT_LENGTH` は無視される**（従来の環境変数は読み戻し量のみを変え、インライン上限（約 30,000 文字）は変えられなかった）。テストログやビルドログをファイル経由にせず直接読ませたいハーネスで有効
- **`--append-subagent-system-prompt-file` 追加**: サブエージェントのシステムプロンプト追記テキストを**ファイルから読む**フラグ。コマンドラインに載らない長文用。`--append-subagent-system-prompt` との併用は不可。`-p` の非対話モードのみ有効
- **`/skill-doctor` 追加**: 読み込まれているスキルのうち**使われていないもの**と、それぞれのコンテキストコスト・呼び出し頻度を表示する。対話セッションでは `/plugin` マネージャの **Stats** タブに開き、`-p` の非対話モードではテキスト出力。バンドルスキルとエンタープライズスキルは対象外。最近使っていないプラグインも一覧化する。v2.1.252 以降＋feature flag 取得が必要で、Remote Control 経由では利用不可（`Skill usage reports are not available on this connection.`）
- **組織ポリシーの読み込み状況を可視化**: `/status` と `claude doctor` に `Organization policy` 行を追加。プロキシがエンドポイントを通していない等、**組織ポリシーを読み込めなかった理由**を表示する
- 修正: 高速入力・キーリピート時に文字が入れ替わる／落ちる問題
- 修正: セッション再開時に並列ツール呼び出し周辺のフック出力やコンテキストが失われ、再開後のリクエストが変わってしまう問題
- 修正: `claude -p --resume <file>` がトランスクリプト内の不正なセッション ID を引き継ぐ問題（新しいセッション ID で再開するようになった）
- 修正: バックグラウンドエージェントを再開できないとき、ウェイクアップがタイトループで再試行され CPU を使い続ける問題
- 修正: 新しいバージョン向けの feature flag が、同一マシン上の古い Claude Code に適用されることがある問題
- \[VSCode] モデルピッカーを**全モデルのフラットな一覧**に変更（旧表記のモデル行は末尾に残す）。その他 VSCode 拡張の修正多数

---

## v2.1.260 (2026-09-03)

- **`/diff` の diff パネル追加**: フルスクリーンレンダリング時、`/diff` が会話の横に diff パネルを開き、Claude の編集に追随して更新され続ける（開いたまま作業を継続できる）。クラシックレンダラでは従来どおりプロンプト位置に diff ビューアが開く
  - 必要条件: フルスクリーンレンダリング / git リポジトリ / 端末幅 110 桁以上 / v2.1.260 以降。開けない場合は diff ビューアにフォールバックするか理由を表示
  - 端末幅 **144 桁以上**なら Claude がファイル編集を始めた時点で自動的に開く。一度 `/diff` で自分で開くと、以降のセッションでは幅が足りる端末で編集開始時に自動で開くようになる。閉じた状態はそのセッションで維持される
  - パネル内で: 行をマウス選択すると次のプロンプトに添付される / テスト・生成ファイルは折りたたまれ、当セッション以前の変更は末尾 1 行に集約（クリックで展開）/ `Ctrl+X B` で比較基準を「今セッションの変更 → 未コミット全体 → 既定ブランチからの分岐点以降」と巡回（プロジェクトごとに記憶）
  - 新キーバインドコンテキスト **`DiffPanel`** と `app:toggleReplTab` / `app:cycleDiffBase`（既定 `Ctrl+X B`）/ `app:diffFileListUp` / `app:diffFileListDown` / `app:toggleDiffNoiseFilter` / `app:toggleDiffPreSession` を追加
- **`permissions.blockReadsOutsideWorkingDirectories` が正式な設定として settings リファレンスに収載**: auto モード限定ではなく、**`bypassPermissions` を含む全権限モード**で Read / Grep / Glob / LSP による作業ディレクトリ外の読み取りをブロックする。`cat` 等の認識済みファイルコマンド経由の Bash 読み取りは auto / `bypassPermissions` でも確認プロンプトが出る
  - **スコープは `Any file`**: いずれかの設定ソースが `true` なら有効。リポジトリのコミット済み設定でプロジェクト単位に有効化できるが、既に有効なブロックを解除することはできない
  - サンドボックス有効時は、サンドボックスコマンドからのホームディレクトリ・マウントボリュームルートの読み取りも拒否する。`~/.claude/` 配下の skills / plugins / rules / agents / commands / `CLAUDE.md` は読める。リンクされた git worktree では共通 `.git` ディレクトリは読み書き可能なまま
- **`/cost` とステータスラインの `prompt_cache` にキャッシュミスの推定原因を表示**（ツール定義やシステムプロンプトの変更、TTL 超過のアイドル等）
- **`/advisor` のテキスト形式追加**: `/advisor` / `/advisor <model>` / `/advisor off` をデスクトップアプリ・Remote Control・ヘッドレス（`-p` / Agent SDK）でも使える
- **`/reload-plugins` をヘッドレスセッションに追加**（Claude Code Desktop / SDK のコマンド一覧に出る）
- **Claude apps gateway**: `oidc.scope_on_refresh` 追加（リフレッシュ時に `openid` を再要求しないと id_token を返さない IdP 向け）。`desktop` ポリシーブロックで `userPluginMarketplacesEnabled` / `userPluginUploadsEnabled` に対応
- **サブエージェントの応答が途中で切れたときの継続**: 部分応答にテキストがあってツール呼び出しが無い場合、実行を終了せずサブエージェントに継続を促す（対話セッションでも同様）
- 主な修正:
  - **v2.1.259 で入った「`Read()` deny ルールを Bash 引数に適用する」変更を巻き戻し**: `Read(./**/build/**)` ルール下で `npm run build` が全モードで拒否され、`cd … && grep` が auto モードでもプロンプトを出す問題があったため
  - パスに括弧を含む `Edit` / `Write` / `Read` 権限ルールが不正扱いで破棄され、Bash サンドボックスからも無視されて「読み取り専用」フォルダが書き込み可能になる
  - コンパイル不能なパターン（閉じない `[` 等）を持つファイル権限ルールが 1 つあるだけで全ファイル編集が `Invalid regular expression` で失敗する
  - zsh の `REPORTTIME` / `REPORTMEMORY` / `DIRSTACKSIZE` 代入にコマンド置換を隠したコマンドが自動承認される
  - Bedrock のモデル探索・トークンカウント・AWS SSO/STS 認証が、企業ルート CA が OS 証明書ストアにしか無い環境で失敗する
  - macOS の `permissions.blockReadsOutsideWorkingDirectories` がサンドボックス化された git からユーザーの git config を隠し、worktree 隔離サブエージェント自身のチェックアウトも隠す
  - `/login` の残存 API キーがある claude.ai Enterprise / Team ユーザーで managed 設定が読み込まれない。`/status` が claude.ai アカウントと API キーの両方を有効なように表示する（使われていない方に印が付く）
  - バンドルスキルのエイリアス（`/doctor` に対する `checkup` 等）をキーにした managed `skillOverrides` が効かない。`Skill(name)` deny ルールが `<dir>:name` 形式のネストスキルをカバーしない
  - `model: fable` のエージェントが `ANTHROPIC_DEFAULT_FABLE_MODEL` ピンの `[1m]` タグを無視して 200K コンテキストで動く
  - `/model` ピッカーに Fable 5.1 が出ない（`/model claude-fable-5-1` と打つ必要があった）。Fable 5.1 でツール結果後のコンテキストがプロンプトキャッシュに乗らない
  - プラグインフック読み込み失敗・組織管理プラグインのマーケットプレイス読み込み失敗で、以降そのセッションのモデル切り替えがブロックされ続ける
  - `/rewind` が、チェックポイントのバックアップファイルが無く実際には何も復元していないのに成功と報告する。巻き戻した先のターンのファイル読み取り追跡が残る
  - SendMessage で別エージェントを resume したサブエージェントが、そのエージェントの完了で起こされない（通知がメイン会話へ行っていた）

## v2.1.259 (2026-09-02)

- **managed 設定 `managedMcpServers` 追加**: 組織が HTTP / SSE の MCP サーバーを全ユーザーへ配布できる。エントリの形は `.mcp.json` と同じで、**ローカルコマンドを起動する `command` 形式のエントリはスキップされる**（配布経路でのコマンド実行を避けるため）。2026-09-04 時点で公式 settings / MCP リファレンスには未記載（changelog のみ）
- **`allowedMcpServers` のスコープ変更（破壊的）**: **ユーザーが追加したサーバーのみを対象**とするようになった。従来 allowlist で除外できていた `managed-mcp.json` 由来のサーバーは、アップグレード後は allowlist に載っていなくてもロードされる。止めたい場合は `deniedMcpServers` を使う
- **`--permission-prompts none` 追加**: 無人のヘッドレス環境向け。プロンプトが出るはずの操作を自動的に拒否する。アクティブな権限モード（auto モードを含む）の判定自体は従来どおり働く
- **GitLab MR コマンドの認識拡張**: `glab mr create/merge/close/reopen/note/update` を認識し、折りたたみツールサマリに `MR !N` として表示、フッターの MR バッジも即時更新する
- **`claude plugin validate --json` 追加**: 機械可読な検証レポートを出力
- **フッター PR / MR バッジの認証情報要件を明確化**（公式 interactive-mode ドキュメント側の記述も更新）: GitHub PR ステータスには GitHub トークンが必要で、リモートのホストに応じて探索される
  - github.com: `GH_TOKEN` / `GITHUB_TOKEN`、または `gh auth login` が保存したトークン。無い場合フッターに `install gh for PR status`（gh 未インストール時）/ `gh auth login for PR status`（インストール済み時）を表示
  - `GH_HOST` に設定した GitHub Enterprise ホスト: `GH_ENTERPRISE_TOKEN` / `GITHUB_ENTERPRISE_TOKEN`、または `gh auth login --hostname <host>` のトークン
  - その他の GitHub ホスト: `gh auth login --hostname <host>` のトークンのみ。無い場合はバッジもヒントも出ない
  - `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` を設定すると PR / MR ステータスのチェック自体を行わない。従来ドキュメントにあった「アクティブ時 90 秒 / それ以外 60 秒」等の更新間隔の記述は削除された
- 主な修正:
  - 多数の同時セッションが互いの `~/.claude.json` 変更を silently 巻き戻し、ワークスペース信頼のリセットや MCP / プロジェクト状態の消失を起こす
  - 一度 thinking が拒否された会話が以降の全ターンで拒否され続ける
  - Bash の `Read()` deny ルールがオプション値として渡されたファイル（`--ignore-revs-file=.env` / `-f.env` / `@file`）、`git diff` / `git grep` のファイルオペランド、`cd DIR && cat FILE` の複合コマンドをカバーしない。denied ファイルを含むディレクトリへの `grep -r` / `cp -r` は確認を求めるようになった
  - テレメトリ無効セッションで OAuth トークン更新時にプロンプトキャッシュが無効化される
  - コマンド / スキルの frontmatter `model:` が対話セッションで無視される。また auto モードが frontmatter で指定された非対応モデルでターンを実行してしまう（セッションのモデルを維持するよう修正）
  - `CLAUDE_CODE_MAX_CONTEXT_TOKENS` が Vertex 形式のモデルID（`@YYYYMMDD` サフィックス）で無視される
  - managed 設定ファイル・drop-in・MDM plist・HKLM 値がパースできないとき managed 設定が silently 無効化される → **起動を拒否し、原因のソース名を表示するようになった**
  - managed `forceRemoteSettingsRefresh` が、MDM / managed settings で設定された policy helper が既に実行済みの場合に起動時無視される
  - `--resume` / `--continue` が、ペイロードの無い添付エントリを含む保存済みセッションで失敗する
  - リモートコントロールセッションで Stop がバックグラウンドエージェント / ワークフローを実際には停止しない。停止済みタスクの resume 中に前の実行が残っていてエージェントが二重起動する
  - ブロッキング Stop フックがブロック後のターンで推論を失わせ、プロンプトキャッシュを外す
  - ワークツリー隔離が、フック生成のワークツリーや、メインチェックアウトに到達できない Bash ループ・xargs パイプライン・ランチャ経由コマンドを拒否する
  - MCP サーバーが起動時のツール一覧取得中に切断すると「接続済み・ツール0件」と表示される（エラーを報告するよう修正）
  - クラウドセッション由来の OpenTelemetry メトリクス / イベントに `user.email` / `organization.id` / `user.account_uuid` 属性が欠落
  - マーケットプレイス repo URL 末尾のスラッシュや空の `?` / `#` が不正な `.git` clone URL を生む
  - フルスクリーンモードで数百ツール呼び出しの長いターン後に会話が空白表示になる
  - 実行中シェルコマンドのライブ出力プレビューで、途中の行が折り返されると最新行が隠れる
- 改善:
  - 長い応答での端末リサイズ・初回レンダリング性能（テキスト計測の再利用）
  - `/workflows` のエージェント詳細: JSON の結果を色付き整形＋改行表示し、長い結果は展開トグルで折りたたむ
  - ヘッドレス / SDK のセッション開始が最大 50ms 短縮
  - `/install-github-app` が GitLab リポジトリ内で実行されたとき GitHub 専用である旨と GitLab CI/CD ドキュメントを案内
  - ネストしたバックグラウンドサブエージェントの結果を親サブエージェントのトランスクリプトに保存（resume 後も保持、共有トランスクリプトにも表示）
  - \[VSCode] セッション一覧サイドバーに Active クイックフィルタとステータスフィルタメニュー（Needs input / Working / Completed）を追加

---

## v2.1.258 (2026-09-01)

- 修正のみ:
  - macOS 12 (Monterey) で Claude Code が起動しない（v2.1.255 で混入したリグレッション）
  - 再送された権限承認が適用できず、リモート／スケジュール実行セッションが `user messages must have non-empty content` で失敗する

---

## v2.1.257 (2026-09-01)

- **Claude Fable 5.1 (`claude-fable-5-1`) 追加**: 既定の Fable モデルになった。1M コンテキスト、$10/$50 per Mtok（キャッシュ読み取り $0.25/Mtok）。詳細は本ファイル冒頭「Claude Fable 5.1 まとめ」
- **時刻表示設定 `timeFormat` / `timeZone` 追加**: ターン終了時の時刻表示とトランスクリプトビューのタイムスタンプを 12時間 / 24時間 / 24時間UTC / strftime パターンで指定できる。`timeZone` は IANA タイムゾーン名。`/config` の **Time format** から プリセット選択可。詳細は `specs/claude/configuration.md`
- **auto モードに Containment Escape ルール追加**: クラウドのメタデータ認証情報取得、egress 回避、テナント跨ぎのアクセスは、環境側で「想定内」と明示しない限り自動承認されなくなった
- **`CLAUDE_CODE_SUBAGENT_MODEL_FORCE` 追加**: `1` にすると `CLAUDE_CODE_SUBAGENT_MODEL`（未設定ならメインモデル）を、サブエージェント定義・呼び出し時のモデル指定を無視して全サブエージェント／チームメイト／ワークフローエージェントに強制適用する。組み込みの Explore / Plan にも適用される
- **`/effort` に `s`（セッション限定変更）追加**: `/model` と同様、現在のセッションのみ effort を変更できる
- **auto モードでの作業ディレクトリ外ファイル読み取りに初回確認プロンプト追加**: 併せて `permissions.blockReadsOutsideWorkingDirectories` で読み取り自体をブロックできる
- **`permissions.defaultMode` の scope 変更（破壊的）**: `auto` に加えて **`bypassPermissions` も project / local 設定からは有効にならなくなった**。user / managed 設定に置くか `--permission-mode` を使う。v2.1.257 より前は `bypassPermissions` は任意の設定ファイルから有効だった
- **`permissionExplainerEnabled` 設定と `Ctrl+E` コマンド解説を削除**: 権限プロンプト上の `confirm:toggleExplanation` キーバインドも廃止
- **`allowManagedPermissionRulesOnly` の挙動明確化・改善**: 「設定ファイル由来の権限ルールを managed のみに限定する」ものであり、`--disallowedTools` とセッション中の `deny` / `ask` ルールは（設定リロード後も）引き続き有効になった。v2.1.257 より前は最初の設定リロードでこれらが失われていた
- **`/doctor` に警告追加**: 強制終了されたセッションが残したサンドボックスマスクファイルを検出
- **ゲートウェイ由来 `/model` エントリの `description` 対応**（`CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY`）: description が無いエントリは従来通り "From gateway" 表示
- **`claude agents` のキーバインド `Agents` コンテキスト追加**: Ctrl+S / Ctrl+T を `keybindings.json` で再割り当てできるようになった（Ctrl+G の再割り当てが無視される不具合も修正）
- 主な修正:
  - 起動後に作成された `.claude/` フォルダの設定が再起動まで読まれない
  - `/add-dir` が現在の作業ディレクトリ配下を拒否していた（`--add-dir` と同様に skills / commands / agents を読み込むようになった）
  - プラグインが宣言したコンポーネントパスの symlink 経由で自ディレクトリ外のファイルを読めた（エラーで拒否するよう修正）
  - auto モードで複合コマンド・サブシェル内のコマンドに `permissions.ask` ルールが適用されず確認なしで実行された
  - Bash の `Read()` / `Edit()` deny ルールが `< file` リダイレクトや `tac` / `egrep` に適用されなかった
  - 末尾にドットが付くサンドボックスネットワークホスト（`example.com.`）が `deniedDomains` でブロックされない
  - Remote Control の同意プロンプトを Esc / `n` で閉じると同意扱いになっていた
  - `--disallowedTools` とセッション deny ルールが `allowManagedPermissionRulesOnly` 有効時に設定リロードで失われる
  - `strictPluginOnlyCustomization` / managed MCP allow-deny リストが起動後に読まれた場合に `/mcp` の再接続・有効化がブロックされない
  - `policyHelper` の `timeoutMs` / `refreshIntervalMs` がタイマー最大値 (2147483647) を超えると失敗または毎ミリ秒再実行される（クランプするよう修正）
  - 応答がストリーム途中で切れた際にサブエージェントが停止する（自動継続するよう修正）
  - サブエージェントのトランスクリプトが 5MB を超えると resume / メッセージ送信が "No transcript found" で失敗する
  - `claude -p` が Monitor 実行中でも最終結果の約5秒後に終了する
  - advisor モデル設定時にバックグラウンドリクエスト（compaction / `/recap` / プロンプト提案）がプロンプトキャッシュを外す

---

## v2.1.252 (2026-08-31)

- 修正のみ:
  - 一部 Mac で Bash コマンドが `task output swap refused (tasks dir moved or linked)` で失敗する
  - `.claude/settings.local.json` がまだ無いプロジェクトで「always allow」が保存されない
  - Claude Desktop / VS Code がホストする Remote Control セッションが、claude.ai への接続が劣化しているとツール完了後に数分停止する
  - 失敗出力が非常に大きいバックグラウンドタスク通知（ディスクフル時の git エラー等）で会話が API リクエストサイズ上限を超える

---

## v2.1.251 (2026-08-28)

- **`PreModelSwitch` / `PostModelSwitch` フック（新イベント）**: モデル切替をブロック・確認要求・注釈できる。matcher は切替先モデルの正規名（`[1m]` 接尾辞は無視）に対して評価される。詳細は `specs/claude/hooks.md` §2.6
- **`SessionStart` の resume 系入力フィールド追加**: `seconds_since_last_response` / `context_tokens` / `prompt_cache_likely_expired` / `estimated_cache_write_usd`。停止していた会話の再開コストを最初のリクエスト前に提示できる（`source` が `resume` / `fork` で、かつトランスクリプトに Claude の応答が1件以上ある場合のみ）
- **フォアグラウンドサブエージェントのツール呼び出し／結果を Remote Control クライアントへライブ配信**（既定のバックグラウンドサブエージェントは従来通りステータスのみ）
- **`/usage` に Spend limit バー**、ステータスライン向けに `rate_limits.spend_limit` フィールドを追加（Claude apps gateway 配下で spend limit がある場合）
- **`/cost` にセッション単位のプロンプトキャッシュ行**（ヒット率・ミス・再キャッシュしたトークン数・warm/cold）、ステータスラインスクリプト向けに `prompt_cache` オブジェクトを追加
- **`claude --help` に `attach` / `logs` / `stop` / `respawn` / `rm` を収載**。実行中バックグラウンドセッションへの `--resume` メッセージが `claude attach <id>` を明示するようになった
- **`CLAUDE_CODE_SUBAGENT_MODEL` の意味変更**: 「すべてを上書き」から「サブエージェントの既定モデルを設定」へ。**エージェント定義の `model:` と spawn 時の明示指定が優先される**（2026-09-01 に公式 sub-agents / agent-teams / workflows ドキュメントが新順序へ追随。あわせて**チームメイト定義の `model:` が split-pane モードでも使われる**ようになったことが明文化された）
- **`/effort` がモデルごとに既定の effort レベルを保存**するようになり、モデルを切り替えても各モデルの設定が保持される。保存先は新設の設定キー **`modelSettings`**（user 設定。`{ "claude-opus-5": { "effortLevel": "medium" } }` 形式）で、`effortLevel` は「保存済みレベルを持たないモデルの既定値」に降格した。`/effort auto` は使用中モデルのエントリのみクリアする（2026-09-01 の公式ドキュメント改訂で明文化）
- **project / local 設定の `env` から「リポジトリに委ねるべきでない変数」を設定できなくなった**。`CLAUDE_CONFIG_DIR` / `CLAUDE_CODE_TMPDIR` / `HOME` / `TMPDIR` / `TMP` / `TEMP` / `XDG_*`、`OTEL_LOG_RAW_API_BODIES` と詳細ベータトレーシングの `ENABLE_BETA_TRACING_DETAILED` / `BETA_TRACING_ENDPOINT`、および起動・同期系（`CLAUDE_CODE_PROCESS_WRAPPER` / `CLAUDE_CODE_SYNC_SKILLS` / `CLAUDE_CODE_SYNC_PLUGINS` / `CLAUDE_CODE_PLUGIN_CACHE_DIR` / `CLAUDE_CODE_PLUGIN_SEED_DIR`）が対象。落とした変数は `claude --debug` に警告が出る。シェル・user 設定・managed 設定で設定する（2026-09-01 の改訂で対象範囲が明文化）
- **承認が必要になった managed / project 設定**: サンドボックス TLS 終端、サンドボックストラフィックの自前プロキシ経由、認証情報の注入、サンドボックス隔離を弱める server-managed 設定は適用前に承認を要求。`ANTHROPIC_CUSTOM_HEADERS` も managed / project 設定由来で認証・組織/テナント・ルーティング・API 挙動系ヘッダ（`Authorization` / `Host` 等）を設定する場合は承認が必要
- **既定コミットトレーラーの変更**: アクティブモデルが既知の Claude モデルでない場合（カスタム `ANTHROPIC_BASE_URL` 配下のサードパーティモデル等）は `Co-Authored-By: Claude Code` になる
- **シート課金の Enterprise サブスクリプションの既定モデルが Opus 5** に変更（他の上位プランと同じ）
- **`/radio` が Bedrock / Vertex AI / Foundry / Claude Platform on AWS、およびテレメトリ無効時でも利用可能に**
- **Claude in Chrome のブラウザ操作が常に Claude Code の権限チェックを経由**するようになった（テレメトリ無効セッションを含む。従来は Chrome 拡張自身のプロンプトを使用）
- **フッター PR バッジの取得方法変更**: Bedrock / Vertex / Foundry およびテレメトリ無効時は `gh pr view` ではなく GitHub API を直接呼ぶ（`gh auth token` / `GH_TOKEN` / `GITHUB_TOKEN` を使用）
- **サンドボックス内 Bash の出力ファイルの生成・読み戻し方法を変更**し、サンドボックス化されたコマンドがそれをリダイレクト・置換できないようにした
- **プラグイン / LSP のインストール提案と auto mode 既定化のオファーが、入力中のテキストを送信・クリアするまで表示されなくなった**（プロンプト送信の Enter が誤って回答してしまうのを防ぐ）
- **シンタックスハイライトから 6 言語を削除**（1c, gml, isbl, mathematica, maxima, sqf）。バイナリが 2.5MB 減。ネイティブバイナリ全体では約 5MB 減
- **分析（analytics）の挙動変更**: managed 設定がゲートウェイログインを強制する（または設定が読めない）だけを理由にサインイン前にオフになることはなくなった。ゲートウェイへサインイン後、または `DISABLE_TELEMETRY` でオフになる
- セキュリティ修正: ファイルツール（Read / Write / Edit）の権限チェック後にワーキングディレクトリ内でシンボリックリンクが差し替えられると承認範囲外を読み書きできた問題、マーケットプレイスエントリで宣言されたプラグインコマンドがプラグインディレクトリ外を指せた問題（パストラバーサルとして拒否）、project 設定が詳細ベータトレーシング／生APIボディログを有効化できた問題、Workflow ツールが権限チェック前にセッションの読取許可外の `scriptPath` を読んでいた問題、Grep / Glob がシンボリックリンク経由の探索パスに `Read(...)` deny ルールを適用していなかった問題、Bash 権限チェックが整数シェル変数への算術式代入（`OPTIND=1/0` 等）を自動承認していた問題
- 修正: thinking のみを出力したターンの後に「text content blocks must be non-empty」で会話が停止する、Opus 5 で effort が xhigh/max かつ thinking 無効時に「effort … is not supported when thinking is disabled」で失敗する（この場合 effort を `high` として送るよう修正）、managed 設定の `disableAutoMode` がセッション途中に届いても実行中の auto mode セッションが default モードへ戻らない、エージェントチームでチームメイトの最終回答がリードへ届かない、バックグラウンドセッションとそのサブエージェントが `git worktree add` で作った worktree 内のファイルを編集できない、`--input-format stream-json` でメッセージID無しのクライアント注入ツール呼び出しがマージされ結果が失われる、ディレクトリ移動によりセッションのトランスクリプトが同一IDの既存ファイルを上書きする、SDK / クラウドセッションが SDK MCP サーバーのハンドシェイク応答喪失で無限に停止する（70秒でタイムアウト）、ほか

---

## v2.1.250 (2026-08-28)

- バグ修正・信頼性改善のみ

---

## v2.1.248 (2026-08-27)

- **`--restricted` / `CLAUDE_CODE_RESTRICTED=1`（制限モード）**: 共有マシン上で評価ハーネスが `claude` を駆動する用途向け。コマンド・コードを実行する組み込みツールと `WebFetch` を削除（`--tools` で個別指定した場合のみ復活。`default` プリセット経由では復活しない）、組み込みファイルツールをワーキングディレクトリ内に閉じ込め、user / project / local の設定ファイルを読まず managed 設定と `--settings` のみを読み、`bypassPermissions` を拒否する。環境変数は起動環境からのみ読まれ、設定ファイルの `env` ブロックでは無視される
- **`experimental.cacheTtl`（エージェント frontmatter）**: `"5m"` / `"1h"`。サブエージェント TTL 設定が未構成のときに使われるエージェント単位のプロンプトキャッシュ TTL
- **`claude self-hosted-runner --client-label <label>` / `SELF_HOSTED_RUNNER_CLIENT_LABEL`**: ランナーが登録するラベルを上書き（既定はホスト名）
- **server-managed settings の診断**: 読み込み失敗時の起動警告と、失敗理由・未取得理由（Bedrock / Vertex / サードパーティプロバイダ、カスタム `ANTHROPIC_BASE_URL`）を示す `/doctor`・`/status` の行を追加
- **`/usage-credits`**: AWS Marketplace 経由課金・セルフサーブ Enterprise・Enterprise トライアルの組織で、メンバーが管理者に上限引き上げを申請できる
- **セッション間メッセージの提供範囲拡大**: 同一マシン上のセッション間の `SendMessage` / `ListAgents` が Bedrock・Vertex・Foundry でも、またテレメトリ無効時（feature-flag 取得オフ）でも利用可能に。同一マシンの配送はマシン上のセッション単位ソケットのみを使い Anthropic サーバを経由しない
- **`crossSessionInbound` の不正値**: 従来は黙って無視されていたが、警告を出したうえで user / project / local / `--settings` では `hold`（保留）、managed 設定では `refuse` として扱う
- **ソケットディレクトリのフォールバック**: 既定ディレクトリを使えない場合（他ユーザー所有等）はユーザー専用の `/tmp/cc-socks-<uid>` を使う。どこも使えない場合は受信箱なしで起動し、`/status` の `Peer address` 行に `unavailable` と理由が出る
- **`/loop` の常時提供化**: セルフペース（dynamic）モードとプロンプト無しの自律既定モードが Bedrock / Vertex / Foundry を含め常に利用可能に
- **Workflow ツールのプロンプト削減**: ツール説明が約 5.7k → 約 1k トークンに縮小。スクリプト作成リファレンスは同梱スキル `workflow-authoring` に移動
- **`desktopSessionCleanupPeriodDays`**: Claude Desktop / Cowork のセッションが 30 日で消えていた問題の修正に伴い追加。デスクトップ由来セッションの保持除外に上限を設ける
- `/ultrareview` とローカル起点のクラウドセッションが `prod.env` 系・`*.tfvars`・認証ファイルのエディタ swap / temp / backup コピーをアップロードしていた問題を修正
- managed 設定: クライアント側タイムアウト・MCP 起動モード・ストリーム watchdog 系の環境変数が設定承認プロンプトを起こさなくなった

---

## v2.1.247 (2026-08-26)

- **`SendFeedback` ツール（Claude 起草フィードバック）**: セッション中に問題が起きたとき、Claude が Claude Code へのフィードバックレポートを起草し、ローカル（`~/.claude/feedback/drafts/`）にキューする。ユーザーが `/feedback` で確認・編集して送信するまで Anthropic へは何も送られない。`feedbackDrafts` 設定（`notify` / `quiet` / `off`）と `CLAUDE_CODE_SEND_FEEDBACK` 環境変数で制御。詳細は specs/claude/tools.md §6
- **`spinnerTipsOverride` の拡張**: `tips` に `{id, text, cooldownSessions, priority}` のオブジェクト形式、`tipsFile`（外部 JSON ファイル）、`label`（接頭辞）を追加。組織が独自 Tips を組み込みTipsと同じローテーションに混ぜられる。project / local 設定からは**プレーン文字列の tips のみ**読まれる（オブジェクト・`tipsFile`・`label`・`excludeDefault` は user / `--settings` / managed のみ）
- **`chat:queueSubmit` キーバインド（既定 `Ctrl+X Enter`）**: 送信メッセージを「順番待ち」としてマークして送る。Claude が作業中でもターンに割り込まずキューされる。オートコンプリート候補が開いていても送信される
- **リスト操作キーバインドの追加**: `select:pageUp` / `select:pageDown` / `select:first` / `select:last`（PageUp / PageDown / Home / End）。適用されるのは `/skills` メニューで、`/model` ピッカー等では既定の PageUp / PageDown が使われ Home / End は無視される
- **非 Latin キーボードレイアウトでの Ctrl ショートカット修正**: Kitty キーボードプロトコル対応端末（Ghostty / Kitty / WezTerm / iTerm2）で、キリル文字等のレイアウト使用時に Ctrl ショートカットが発火しなかった問題を修正。US 配列の物理位置でマッチする（AZERTY 等の Latin 系再配置レイアウトでは「そのキーが打つ文字」でマッチ）
- **セッション間メッセージの表示変更**: 到着メッセージは全文ではなく**1 行のプレビュー**（`› Message from @api-worker: ... (ctrl+o to expand)`）で表示される。全文は `Ctrl+O` のトランスクリプトビューアか `--verbose` セッションで見る。Claude 側は常に全文を読む
- **`/skills` メニューの操作拡張**: name だけでなく description / source でも絞り込み可能に。`Space` に加え `Enter` でも可視性をサイクル、`Esc` で保存して閉じる。プラグインスキル・`disable-model-invocation: true`・managed の `skillOverrides` 対象はサイクル不可
- **`claude mcp list` / `get` のステータス整理**: `⏸ Pending approval` / `✘ Rejected` / `⊘ Disabled for this project` の 3 種を接続せずに表示。MCP 設定警告に「複数スコープでの同名サーバー定義」「未設定の `${VAR}` 参照」が追加
- **プラグインスキル名のプレフィックス二重付与を修正**: frontmatter の `name` が既にプラグイン接頭辞を含む場合（`name: my-plugin:fancy`）、v2.1.246 以降は接頭辞を重ねない。v2.1.216〜v2.1.245 は二重化していた
- **`/claude-api cost-optimize`**: 既存プロジェクトの Claude API 支出をプロファイルし、キャッシュ / トークン衛生 / バッチ / effort / モデル選択のコストレバーを 1 つずつ計測しながら潰す。`/claude-api` スキルに Admin API（組織メンバー・招待・ワークスペース・API キー・レートリミットレポート・workload identity federation・CMEK）のカバレッジを追加
- **Bash 権限プロンプトに auto mode 案内**: ワンキーで「Yes, and switch to auto mode」を選べる
- 修正: サブエージェントが初回呼び出しのモデル 404 で死ぬ問題（セッションのフォールバックモデル連鎖を使い、親へのエラーに error type / status / request id / model を含める）
- 修正: フックやバックグラウンドエージェントが数 MB のエラー出力を吐くと会話が溢れ「Prompt is too long」でセッションが固まる
- 修正: 履歴検索・`/config`・`/mcp`・`/skills`・バックグラウンドタスク・`/model` で、高速な矢印キー + Enter が 1 行上の項目に作用する
- 修正: Bash サンドボックスの後処理が、dotfile 管理（nix/home-manager, stow）の `~/.claude/settings.json` シンボリックリンクを削除する
- 修正: kitty プロトコル端末でマウスレポートが分割到着すると `<35;150;7M` のような文字列がプロンプトへ挿入される
- 変更: Claude apps gateway のサインイン要求が Claude Code を名乗るようになった（`surface=claude_code` パラメータと `claude-code/<version>` User-Agent）
- 変更: 管理者の managed settings が読めない場合、host 供給設定や per-user Windows レジストリ設定があっても起動時に終了する

---

## v2.1.246 (2026-08-25)

- **`/permissions` に Auto mode タブ**: Auto mode 分類器ルールの閲覧・編集をダイアログから直接行えるようになった
- **Bash allow ルールの起動時警告**: サブコマンドの前にワイルドカードを置いた allow ルール（例 `Bash(git * main)`）は、サブコマンド前に挿入されたオプションにもマッチしてしまうため、起動時に警告を表示
- **`/goal` のアイドルチェックイン上限**: 長時間のバックグラウンド作業に対するアイドルセッションからの自動チェックインは、ユーザーのプロンプト間で **1 ゴールあたり最大 3 回**まで。3 回目でチェックインを一時停止する旨を通知し、次のユーザーメッセージでさらに 3 回分が許可される（v2.1.245 以前は無制限）
- **`/code-review` の自律起動を拡大**: Bedrock / Vertex AI / Foundry、Claude apps gateway 経由、テレメトリ / 非必須トラフィック無効時でも Claude 自身がレビューを開始できるようになった
- **`/cd` の設定即時反映**: 移動先ディレクトリのプロジェクト設定・hooks・`.mcp.json` サーバー（通常の承認プロンプト経由）・skills・agents が `--resume` を待たずに移動直後から有効化
- **サブエージェントの部分結果**: `maxTurns` 上限で停止したサブエージェントが、完了扱いではなく「部分的な出力」として結果を返し、`SendMessage` での継続を促すヒントを付けるようになった
- **非対話セッションの自動継続**: `-p` / SDK / クラウドセッションで、サーバーエラー・接続断・ストール により応答が途中で切れた場合、エラー終了せず自動的に継続
- **`keybindings.json` の不正アクション**: 未知のアクション名を指定したバインドがそのキーを黙って無効化していた問題を修正。該当バインドはスキップされ既定バインドが生き残り、`--debug` で警告が出る
- ターン終了時の所要時間行に完了時刻を追加（例 `✻ Sautéed for 23s · done 6:05 PM`）
- 修正: サンドボックスの「Network request outside of sandbox」権限プロンプト待機中に `Notification` フックが発火しない
- 修正: Bash 権限チェックで、末尾に `&&` / `||` がぶら下がった不正コマンドが常に承認を要求するように
- 修正: `--strict-mcp-config` セッションが、読み込むはずのない `.mcp.json` サーバーの承認を求めてバックグラウンドセッションを起動時に待たせる
- 修正: サードパーティゲートウェイ（`ANTHROPIC_BASE_URL`）向けの API キーがテレメトリ / メトリクス送信に付与されていた（認証情報は自ホストにのみ送信）
- 修正: `apiKeyHelper` が短命 JWT を返す構成で、アイドル後の初回プロンプトが API エラーになる（期限切れトークンを送信前に更新し、401/403 は静かにリトライ）
- 修正: プラグイン系の不具合多数（キャッシュの SHA 重複ディレクトリ、`<plugin>:` プレフィックスの二重表示、bare name での `claude plugin update` 失敗、BOM 付き `plugin.json`、`/reload-plugins` が `skills/*/SKILL.md` を 0 件と報告、フックエラーの `${CLAUDE_PLUGIN_ROOT}` 未解決表示）
- 修正: 動的ワークフロー中に ← / `/background` を押すと完了済みサブエージェントが再起動する（再起動対象数を提示して確認するように）
- 修正: バックグラウンドの保持期間スイープが、自分で作った `.claude/worktrees/` 配下の git worktree を削除する
- 修正: MCP ツール呼び出しの割り込みが「出力なしで完了」と報告される / スキーマが空 `{}` のパラメータが JSON 文字列として送信される
- 修正: 巨大ファイル上書き後に Write ツールが "Out of memory" を報告 / フリーズする
- 修正: プラン モードで終了したセッションが VS Code 拡張・`claude -p --continue`/`--resume` でプランモード外で再開する
- 改善: フルスクリーン / Ctrl+O トランスクリプト表示のメモリ使用量（各行がトランスクリプト全体のツールルックアップを保持しない）

---

## v2.1.245 (2026-08-25)

- glibc 2.44 系ディストリビューション（Arch Linux / CachyOS / Fedora Rawhide 等）での起動クラッシュを修正

---

## v2.1.243 (2026-08-25)

- **`/usage` に Loops 内訳**: ループ単位の実行回数・総トークン・1 実行あたりトークン・最終実行時刻を表示し、暴走した / 過剰な `/loop` タスクを特定しやすくした
- **`modelPicker` 設定**: `/model` ピッカーに並べるモデルを順序付き・ラベル付きのリストで指定できる（Vertex / Bedrock 形式を含む任意のID表記）。組み込みラインナップへの追記も、置き換えも可能
- **`promptCacheTtl` / `subagentPromptCacheTtl` 設定**: API キー / クラウドプロバイダ利用者が、メイン会話は 1 時間キャッシュ、サブエージェントは 5 分といった使い分けを設定できる
- **`modelPricing`（Managed）**: 組織の契約単価・割引倍率を `/cost`・ステータスライン・テレメトリのコスト表示に反映（定価の代わり）
- **キーレスサインイン**: `/login` → Anthropic Console に「Sign in with your Console account」（推奨）が追加され、API キーを許可していない組織でもサインイン可能に
- **`/status` の拡充**: 上位の managed ソースが有効なため適用されない managed 設定ソースを `Skipped sources` 行に列挙。Claude Code on the web 向けの GitHub 接続状況行も追加（未接続時は `/web-setup` を案内）
- **`managed` マーカー**: 組織が認証を管理する claude.ai コネクタを `/mcp`・`/plugins` に `managed` 表示
- **`/tasks` にモデル / effort 表示**: 各サブエージェントが動いたモデルと effort レベルを一覧・詳細ダイアログに表示
- 修正: 非対話（`-p`）/ SDK セッションでリモート MCP サーバーが切断後に復帰しない問題（自動再接続または failed 報告へ）
- 修正: デスクトップアプリから開始した MCP サインインが、client ID metadata document 対応サーバー（Linear 等）で "Invalid redirect URI" になる問題
- 修正: フック `if` 条件（`Bash(cat *)` 等）が、コマンド置換 `$()` / バッククォートに続けて引数がある場合に無関係な Bash コマンドで発火する問題
- 修正: `--agents` が不正 JSON / 不正なエージェント定義を黙って無視していた（`--mcp-config` と同様に明確なエラーで終了）
- 修正: `--plugin-dir` で同時ロードしたプラグイン間の `marketplace` フィールド依存が解決されない
- 修正: `/reload-plugins` が最後の LSP プラグイン無効化後も LSP ツールを残す問題（会話を読み直す LSP 変更前に警告も出す）
- 修正: API がレスポンスを開始しない場合にセッションが 10 分以上無反応になる問題（約 3 分でタイムアウト → 1 回リトライ → `API Error: No response from API`）
- 修正: バックグラウンドサブエージェントが最後のバックグラウンド Bash タスク完了時に起きない
- 修正: `~/.claude/history.jsonl` に不正エントリがあると `Ctrl+R` 履歴検索と上矢印履歴が壊れる
- 修正: サンドボックスのネットワーク違反詳細が、ブロックされたコマンドが exit 0 の場合に Bash 結果から落ちる
- 修正: `claude --teleport <session>` が未コミット変更で終了していた（stash して継続を提案するように）
- 修正: Chrome の Claude が自動更新後に Claude Code との接続を失う（ネイティブホストが安定した `claude` ランチャー経由で起動）
- 改善: 起動時間（サンドボックス / MCP 立ち上げが初回フレームをブロックしない等）、ネイティブインストール / 自動更新のダウンロードサイズ（zstd 圧縮で Linux x64 は約 340MB → 約 75MB）、ネイティブビルドのメモリ使用量（オンデマンドロードでセッションあたり約 40〜70MB 削減）
- 改善: effort `xhigh` / `max` を thinking 無効で使った際のエラーが、レベル名・無効化している設定・`/effort high` という解決策を示すように
- 改善: `/loop` で「やることがない」連続ウェイクアップを 1 行に折り畳んで表示
- 変更: サンドボックス Bash ツールのプロンプトが許可ホスト一覧を提示しなくなり、Claude が実際にリクエストを試みる（＝未掲載ホストも承認可能）ように
- 変更: `/model` ピッカーと同梱 `claude-api` スキルで、Sonnet 5 の $2/$10 per Mtok を期間限定プロモではなく標準の定価として表示
- 変更: macOS の computer use で、デスクトップ / Dock / Finder ウィンドウのクリックにも Finder のアクセス許可が必要に
- 変更: `/model`・`/fast`・`/effort` が Bedrock / Vertex / Foundry およびテレメトリ無効時もターン終了を待たず即時実行されるように
- 変更: セッション間メッセージの受信箱ソケットが 30 秒以内に完全な 1 行を送らない接続を切断（投稿スクリプトはデータ準備後に接続すること）

---

## v2.1.241 (2026-08-23)

- バグ修正・安定性改善のみ（公式 changelog に個別項目の記載なし）

---

## v2.1.240 (2026-08-22)

- バグ修正・安定性改善のみ（公式 changelog に個別項目の記載なし）

---

## v2.1.239 (2026-08-21)

- **Windows でセッション間メッセージが利用可能に**: `SendMessage` / `ListAgents` によるマシンをまたいだセッション間通信が macOS / Linux 同様に Windows でも動作するようになった
- **`ListAgents` の改善**: 自セッション名（ピアが宛先に使う名前）を返すようになり、自分宛の `SendMessage` は「そのセッションは自分自身」と明示される。さらに `ListAgents` / `/list-agents` がライブのチームメイトも列挙するようになった（従来はサブエージェントと他セッションのみで、到達可能なチームメイトが不在に見えた）
- **`keybindingFlavor: "readline"` の拡張**: 単語系キーも Bash 準拠になった。Alt+F / Ctrl・Option+→ は単語末で停止、Alt+D は単語末まで削除（Ctrl+Y で貼り戻し）、句読点が単語区切りとして扱われる
- **`/goal` の改善**: 長時間バックグラウンド作業の再チェックインが 30 分固定から段階的バックオフ（30 分 → 1 時間 → 以降 2 時間毎）に変更。`claude --resume` のピッカーから再開したセッションでアクティブなゴールが復元されるようになった
- **`/claude-api upgrade` 追加**: Python プロジェクトを `anthropic` 0.x → 1.x へ移行するコマンド。スキルの Python リファレンスも 1.x 準拠に更新（タイムアウトは `httpx.Timeout` ではなく `anthropic.Timeout`）
- **クラウドセッションのプラグイン同期**: claude.ai から同期されたプラグインは `name@synced` として表示され、`claude plugin enable/disable <name>@synced` で操作できる。自分でインストールした同名プラグインを上書きしない
- **コスト表示にデータレジデンシー割増を反映**: `/cost`・ステータスライン・`--max-budget-usd` が US-only inference の 1.1 倍プレミアムを含むようになった
- **フルスクリーンレンダラの提供拡大**: Bedrock / Vertex / Foundry 等これまで除外されていた環境でも一度きりの利用提案が表示され、新規インストールはフルスクリーンで開始する
- **Claude Code on the web のプロキシ経路拡大**: Bash 等から非 API の anthropic.com ホスト（www, docs 等）へのリクエストもセッションのネットワークプロキシを通るようになり、環境の許可ドメイン設定が適用される
- **セルフホスト / リモートの安定性**: リモートセッションは長時間の `SessionStart` / `Setup` フック実行中も keep-alive を送り続け、フック途中でアイドル回収されなくなった
- **`CLAUDE_CODE_RETRY_WATCHDOG`（永続リトライ）**: 組織の支出上限超過・クレジット切れエラーでは無限待機せず即座に失敗するようになった
- **Claude in Chrome**: `/clear` でセッションの Chrome タブグループを閉じる。空グループは `/resume` 時と Claude Code 終了時にも閉じられる
- 修正: `.worktreeinclude` の `**/` 始まりパターンが、対象が gitignore 済みディレクトリ配下にあると何もマッチしなかった問題
- 修正: エージェント・スキル・コマンドの `.md` が UTF-8 BOM で始まると黙って無視される問題
- 修正: マーケットプレースの `metadata.pluginRoot` が効かず、素のプラグインソース名がドキュメント通りに解決されなかった問題
- 修正: `claudeMdExcludes` が、rules ディレクトリまたはシンボリックリンク自体を指定した場合に symlink 化された `.claude/rules` を除外できなかった問題
- 修正: `PreToolUse` フックで遅延させたツール実行が新しいトレースを開始してしまう OpenTelemetry のトレース分断
- 修正: 作業ディレクトリ削除後にフックが "posix_spawn ENOENT" で失敗する問題（プロジェクトルートまたはホームディレクトリから実行するよう変更）
- 修正: Linux サンドボックスで存在しない `.git/config.worktree` が読めず、`extensions.worktreeConfig` 設定済みリポジトリのサンドボックス git コマンドが全滅する問題
- 修正: `/` 始まりのタイトルを持つセッションが `SendMessage` で宛先指定できず `ListAgents` に "(untitled)" と表示される問題
- 修正: 2 プロセスが 1 つのバックグラウンドジョブ状態を共有した際の Remote Control へのセッションタイトル同期暴走（v2.1.232 リグレッション）
- 修正: WebFetch が期限切れページ内容を意図した 15 分ではなくセッション中ずっとメモリ保持していた問題
- 修正: Bedrock で Content-Type ヘッダを剥がすプロキシ配下だとストリーミングが黙って毎ターン非ストリーミング再実行され API 課金が倍増していた問題
- 修正: プロンプトキュー中の Esc 押下で、Claude が作業中なのにセッションがアイドル化し、後の再送信で同じ操作が繰り返されうるレース

---

## v2.1.238 (2026-08-20)

- **`keybindingFlavor` 設定追加**: `"readline"` を指定するとプロンプト内の Ctrl+W が Bash と同様に「直前の空白まで削除」になる。既定の `"classic"` は従来動作のまま
- **プラグインマーケットプレースの `headersHelper`**: url マーケットプレース定義またはカタログエントリに `headersHelper` を指定すると、カタログ取得および同一オリジンのアーカイブ取得用の HTTP ヘッダ（短命トークン等）をコマンドで動的に生成できる
  - カタログエントリの `headersHelper` は当該プラグインの install / update 時のみ実行され、実行前にコマンド内容が表示される。`claude plugin install/update` は `[y/N]` で確認する（`-y` で省略可）
- **`claude self-hosted-runner --defer-shutdown-max-min <minutes>`**: SIGTERM 受信後もアタッチ中セッションを指定分数まで処理し続け、残りを park してから終了する
- **`claude self-hosted-runner --proxy-authorization-command` / `--proxy-authorization-file`**: 接続ごとに新しい `Proxy-Authorization` ヘッダを要求する egress プロキシに対応
- 修正: 長時間の対話セッションでのメモリ増加（サブエージェントのツール結果を表示ウィンドウ外に出た時点で解放）
- 修正: カスタム / プロジェクト / プラグインの output style がセッション途中で既定の語り口に戻る問題
- 修正: worktree 隔離の Bash 拒否メッセージが、リダイレクトの無いコマンドに対して「リダイレクトを外せ」と表示する問題
- 修正: stdio MCP サーバーが `initialize` 前に `server/discover` を受け取り、遅延起動サーバーがセッション開始のたびにバックエンドを起動していた問題
- 修正: Remote Control 関連の多数の不具合（ミッドターン送信メッセージの消失、モデル選択の未反映、ネットワーク瞬断での「login expired」切断、`claude remote-control` 実行セッションでの `ListAgents`/`SendMessage` の「未接続」誤報 ほか）

---

## v2.1.237 (2026-08-20)

- **組み込み出力スタイル「Concise」追加**: 前置きやナレーションを省いて結果から書き出す出力スタイル。作業の徹底度は変えずに応答だけを簡潔にする。`/config` の Output style から選択（`outputStyle` 設定キーでも指定可）
- 修正: LLM ゲートウェイまたはカスタム base URL を使うセッションでプロンプトキャッシュが効かない問題

---

## v2.1.236 (2026-08-19)

- **`ANTHROPIC_DEFAULT_MODEL` 環境変数追加**: 新規セッションが開始するモデルの既定値を指定する。`--model` フラグ / `ANTHROPIC_MODEL` / 設定ファイルの `model`（`/model` で保存した選択を含む） / 組織既定モデルのいずれも指定がない場合のみ適用される。`/model` で保存した選択は次回以降も本変数より優先される（`ANTHROPIC_MODEL` は逆に毎回変数側へ戻る）点が違い。`/model` ピッカーの Default 行には「Set by ANTHROPIC_DEFAULT_MODEL」ラベルが表示される。`default` / `inherit` / `opusplan` / `haiku` を指定した場合、`enforceAvailableModels` 有効時、`availableModels` や組織のモデル制限で除外される場合、アカウントで利用できないモデルの場合は無視される。`--resume` / `--continue` / `/resume` での再開時も（本変数が効く条件下では）トランスクリプト保存モデルではなく本変数のモデルで開始
- **`SendMessage` に `notify_when_idle` 追加**: 同一マシン上の他 Claude Code セッションに対し「次にアイドルになったとき一度だけ通知して」と依頼できるオプトイン・ワンショットの通知（ポーリング不要）。macOS / Linux 対応
- **サンドボックス（macOS）のワイルドカード read-deny 強化**: `**/.env` のようなワイルドカード read-deny ルールが許可済み read 領域の内部でも優先されるようになり、マッチしたディレクトリの配下も対象に含まれ、拒否対象ファイルのリネームによる回避もできなくなった
- **auto モードでの `Monitor` 権限の扱い**: auto モード実行中は `Monitor` の allow ルールを一時的に無効化し、`Monitor` コマンドを Bash コマンドと同じ基準で審査するように
- **auto モードの分類器を Bedrock / Vertex AI / Foundry・テレメトリ無効時にも改善**: Claude API と同じ既定（重大度スコア付き分類を含む）を使用。また `status.showUntrackedFiles=no` を設定したリポジトリで git 状態チェックが「クリーン」と誤判定されないように
- **スラッシュコマンドのタイポ時に曖昧マッチしない**: 存在しないコマンドやこのセッションで使えないコマンドで Enter を押すと、最も近いコマンドを勝手に実行せずその旨を報告する（プレフィックスとエイリアスは従来通り実行）
- **`SendMessage` のバースト事前拒否**: 短時間の連投が受信側インボックスの受容量を超える場合、以降のメッセージを「送信済み」と報告してから破棄するのではなく、送信前に拒否する
- **`/goal` の自動チェックイン**: 長時間のバックグラウンド作業の背後でゴールが停滞しているアイドルセッションが、ユーザーの復帰を待たず 30 分後（以降 1h・2h）に自動でチェックインする
- **Remote Control のオフライン検出高速化**: CLI 終了や端末クローズを数秒でオフラインとして反映
- **`/usage`**: Team / Enterprise メンバーにも usage-credits の消費行を表示（未消費時は 0% の行を表示）
- **print / SDK モードの SIGTERM**: 終了前に中断ターンや合成ツール拒否を記録しなくなった（実行中コマンドの終了と終了コード 143 は従来通り）
- **起動パフォーマンス改善**: セッションカウンタの書き込みをバックグラウンド化
- **\[VSCode] スクリーンリーダー対応**: トランスクリプトの応答・権限リクエスト・エラー・状態変化のライブ読み上げと、ターン単位の見出しナビゲーションを追加
- 主な修正: セッションが切り替えた先のディレクトリが削除された後にクリップボードコピー / バックグラウンド処理 / バックグラウンドセッション / ローカル MCP ログが壊れる問題（2.1.229 以降）、フルスクリーンレンダラが一度起動に失敗すると以後毎回終了する問題（クラシックレンダラにフォールバック）、`/model` ピッカーが端末より高く描画される問題、閉じタグ不正でメッセージ本文が summary に入ると `SendMessage` が拒否される問題、WSL で Windows interop 無効時の `powershell.exe` などサブプロセス起動失敗による未処理 promise rejection（2.1.234 のリグレッション）、フルスクリーンモードの再描画・空白帯の問題、managed 設定の承認プロンプトが表示されないまま最初のキー入力を承認として拾う問題、tmux（iTerm 統合）でターミナルタブタイトルが 960ms ごとにアニメーションする問題、`~/.claude.json` のゲストパス報酬が壊れているとスピナー Tips が出なくなる問題、作業ディレクトリ削除後のセッションでスキル hot-reload がエラーになる問題（2.1.229 以降）、セルフホストランナーのセッションが post-session フック完了前に別ランナーで再開される問題、セッションリキャップ（`/recap` 含む）の暴走（400 文字・語境界で打ち切り）

---

## v2.1.235 (2026-08-18)

- **`spellcheck` 設定追加**: プロンプト入力欄の誤字を入力中に下線表示する任意設定。外部スペルチェッカー（`aspell` / `hunspell` / `ispell` の順に PATH から検出）を利用し、既定は無効。ユーザー設定 / `--settings` / Managed 設定からのみ読み込まれ、プロジェクトの `.claude/settings.json` は無視される
- **クラウドセッションのメモリ/CPU 改善**: `/ultrareview` や `/autofix-pr` などがバックグラウンド実行中、イベントストリームを更新のたびに再走査・再描画しなくなった
- **権限ダイアログの整合性向上**: 表示テキストと「二度と確認しない」の対象範囲が実際の付与内容と常に一致するようになり、内容を完全表示できない場合は「二度と確認しない」を提示しなくなった
- **組み込み `grep` の改善**（ネイティブ macOS/Linux ビルド）: 病的なパターンがメモリを食い潰さず即座に失敗するようになり、`-m N` と `-A/-C` の併用で正しいコンテキストを出力
- **コンテキスト上限エラーの改善**: auto-compact が無効な場合はその旨と `/config` からの再有効化を案内
- **`SendMessage` の事前拒否**: セッション間配送に対して大きすぎるメッセージを、黙って破棄せず送信前に拒否
- **Remote Control**: `claude rc` がインタラクティブ起動と同じエンタープライズゲートウェイ可用性チェックを適用
- Vim モード: 詳細トランスクリプト（ctrl+o）のトグルやパネルを閉じた際に NORMAL モードとカーソル位置を保持
- 主な修正: 言語サーバーがセッション中に切断/再接続するとプロンプトキャッシュ全体が無効化される問題、深さ3以上のネストしたマークダウンリストのずれ（折り返し行のぶら下げインデントも追加）、複数行プロンプトでスラッシュコマンド/キーワード/メンションのハイライトが数文字ずれる問題、権限プロンプトのコメント欄での Shift+Tab が編集を承認しセッション全体の編集権限を付与してしまう問題、general-purpose エージェントが使えないセッションで Agent ツールが既定として宣伝していた問題（`subagent_type` 省略時に利用可能エージェント一覧付きのエラーを返すよう変更）、ノートブックやセルを読めない場合に承認ダイアログが既存セル内容を黙って省略していた問題、Claude 応答中に実行したスラッシュコマンドが HTML エンティティで表示される問題、バックグラウンド自動更新後にフッターへ再起動通知が出ない問題、未完了タスクが残るセッションの再開時に展開済みタスク一覧（`ctrl+t`）が常に折りたたみ状態で始まる問題、ダイアログで矢印キーと Enter を素早く連続入力すると直前のハイライト項目が選ばれる問題、\[VSCode] 複数の Claude パネルを持つウィンドウの復元/リロード時にタブ間でフォーカスが勝手に移動する問題

## v2.1.234 (2026-08-17)

- **`teammateDefaultModel` 削除**: 設定キーが削除され、残存値は無視される。チームメイトのモデルはプロンプトで明示するか `CLAUDE_CODE_SUBAGENT_MODEL` で指定する
- **`SessionEnd` の `bypass_permissions_disabled` 廃止**: Claude Code は当該 reason を送出しなくなった。既存フックの matcher から削除が必要
- **`CLAUDE_CODE_GOAL_CHECKIN_MINUTES` 追加**: `/goal` 実行中にバックグラウンド作業がゴール評価を待たせ続けたとき、Claude に状況確認を促す間隔（デフォルト 30 分、`0` で無効、最大 10080 分）
- **`CLAUDE_CODE_PROJECT_DIR_NAME` 追加**: セッションごとに独自 config ディレクトリを持つホストが、プロジェクト単位トランスクリプトディレクトリに短い名前を指定できる
- **`selection:clear` キーバインドアクション追加**: アプリ内テキスト選択の解除をキーに割り当て可能（既定は未バインド）。agents ビューでも動作
- **フッター/ステータスラインの GitLab MR バッジ**: GitLab リモート＋認証済み `glab` CLI のリポジトリで、オープンな MR を `MR !N` として表示（draft / pending / green の状態別表示）
- **使用量上限リセット時の自動継続**: claude.ai の使用量上限がリセットされるとセッションを自動再開。`/config` の「Continue automatically at usage limit」で無効化可能
- **アカウントメールの取り扱い明確化**: Claude はアカウントメールを本人識別にのみ使用し、ユーザーの指示なく無関係なサービスに送信しないよう指示される
- **セキュリティ（NTLM 資格情報漏洩対策の仕上げ）**: リモートファイル読み込み・セッション復元・CLAUDE.md インポート・ワークフロースクリプト・ファイルアップロードが Windows NT 名前空間（`\??\`）パスを拒否するようになり、事前承認前のファイルアクセス経路を全面的に塞いだ
- 主な修正: 長時間セッションでコンパクション後に auto モードがサンドボックスコマンドのネットワークアクセスを再確認・拒否し続ける問題、バックグラウンドサブエージェントの権限プロンプト応答時にセッションスコープの回答（拒否含む）が破棄される問題、非ストリーミングフォールバック経路（サードパーティゲートウェイ経由が典型）で thinking / text フィールド欠落のブロックを受け取るとクラッシュする問題、`ListAgents` からコピーした 200 文字上限・絵文字多用のセッション名を `SendMessage` が拒否する問題、MCP 診断が解決済みシークレットを表示していた問題（スコープ競合警告は `${VAR}` 形式、接続失敗詳細はサーバーオリジンのみ表示）、`strictKnownMarketplaces` が git が実際に接続するホストと異なる SCP 形式の git マーケットプレースソースを受理する問題

## v2.1.233 (2026-08-14)

- **Todo / タスク追跡ツールの既定提供終了**: `TaskCreate` / `TaskGet` / `TaskUpdate` / `TaskList` / `TodoWrite` が Opus 4.8・Sonnet 5・Fable 5・Mythos 5 以降のモデルで提供されなくなった。`CLAUDE_CODE_ENABLE_TODO_TOOLS=1` で復活可能
- **`CLAUDE_CODE_TOOL_MEMORY_LIMIT`**: Linux で Bash ツールコマンドに memory cgroup を適用するオプトイン。暴走ビルドによるセッション停止を防ぐ
- **`CLAUDE_CODE_WEBFETCH_CACHE_TTL_MS`**: WebFetch のセッション内 URL キャッシュ TTL を設定（デフォルトは従来通り15分）
- **`--worktree` の GitLab 対応**: `--worktree` フラグと `claude agents` ビューが GitLab マージリクエスト URL をサポート（MR は `!N` 形式で表示）
- **ゲートウェイ `forward_user_identity`**: Anthropic アップストリームでサインイン中ユーザーのアイデンティティを署名付きヘッダで送るオプトイン設定。ゲートウェイ背後のプロキシがユーザー単位で利用額を按分できる
- **`claude self-hosted-runner` の起動高速化**: セッションブランチを作業ツリーを書き換えずに作成し、サーバーへの2往復がエージェント起動をブロックしなくなった
- **`claude plugin validate` 改善**: 素の `.claude/skills` ディレクトリを検査し、フロントマターのパースに失敗する SKILL.md を報告
- **print モード診断**: Claude Code が認識しないモデル ID へのリクエスト時に stderr へ `[claude-code:unrecognized_model]` 行を出力。`modelOverrides` でマッピングすれば抑止される
- **スクリーンリーダーモード改善**: `/effort` セレクタが番号付きリスト＋番号入力プロンプトとして描画され、ヒント・ダイアログのテキストが見切れなくなった
- **セキュリティ修正**: NT デバイスプレフィックス `\??\` 付きの Windows パスが UNC パス検証を回避する問題（NTLM 認証情報漏洩経路）を修正
- **修正**: 権限プロンプト待機中に環境が停止したクラウドセッションが lost 扱いになる問題、長時間ストリームを固定タイムアウトで切るサーバー（サーバーレス等）に対し MCP v2 が `subscriptions/listen` を無限に張り直す問題、Claude Desktop / VS Code 配下で権限プロンプト時に Notification フックが発火しない問題、Linux でサンドボックス有効時にアイドルセッションが CPU 1コアを100%占有する問題、ユーザー/プロジェクトのスキルがバンドルスキルを shadow した際に `/checkup` `/review` 等のエイリアスが `-p` モードやプラグイン/MCP 読み込み時に "Unknown command" になる問題、スキル/コマンドの引数値がテンプレートマーカーとして再展開される問題
- **ゲートウェイのエラー転送改善**: Vertex / Foundry / Claude Platform on AWS アップストリームからの 400 / 413 がアップストリーム自身のメッセージを保持するように（ゲートウェイでの auto-compact 不具合も解消）
- **GitHub App セットアップのヒント抑制**: origin リモートが gitlab.com / bitbucket.org のリポジトリでは表示されなくなり、代わりに非 GitHub 内部 git ホスト向けにエンタープライズマーケットプレースのヒントが出る
- **Windows 修正**: 通常の `cd <dir> && <command> > file` 形式の Bash コマンドで auto モードが繰り返し手動承認を求める v2.1.232 のリグレッションを修正
- **v2.1.232 の一部を revert**: Windows の Cygwin 形式シンボリックリンクおよび入力リダイレクト（`< file`）に対する Bash 権限変更を差し戻し。より限定的な版が後のリリースで再導入予定

## v2.1.232 (2026-08-13)

- **サブエージェント fork がデフォルト有効化**: `subagent_type: "fork"` のサブエージェントが会話全体とプロンプトキャッシュを継承。対話セッションでのチームメイト以外のエージェントスポーンは既定でバックグラウンド実行に
- **`@` メンションによるセッション間メッセージ**: プロンプトで `@` を入力して他の Claude セッションを名前で指名すると、Claude が `SendMessage` で直接そのセッションに到達
- **`SendMessage` の名前解決簡素化**: 生の名前が1つの稼働中セッションと完全一致する場合、ref による確認を求めず直接配送
- **セッション名の一意化**: 同一マシン上の対話セッションで既存の稼働中セッションと同名を指定すると `name-word-word` のバリアントが自動付与され通知される
- **`/config` の新規行**: 「Dialog expiry」と「Messages from your other sessions」（セッション間受信の accept/hold/refuse）
- **GitLab トークンのシークレット秘匿**: `glrt-` / `gloas-` / `glptt-` / `glagent-` / `glimt-` / `glsoat-` / `glcbt-` / `glft-` / `glffct-` 系を秘匿、routable な `glpat-` / `gldt-` は完全秘匿。`glab` CLI の config store も `gh` と同等のサンドボックス・認証情報パス保護対象に
- **プラグインマーケットプレースの GitLab 対応**: 素の `gitlab.com` リポジトリ URL（ネストしたサブグループ含む）を `github.com` と同様に clone。clone 認証失敗時のヒントは実際の git ホスト名を表示
- **設定エイリアス追加**: `additionalMarketplaces` / `allowedMarketplaces` が `extraKnownMarketplaces` / `strictKnownMarketplaces` の別名として受理される
- **Enterprise ポリシー**: 素のリポジトリ URL に対する url 型 `blockedMarketplaces` エントリが、CLI が git clone と分類した場合にもブロックを継続
- **ゲートウェイ**: `desktop:` オーバーレイがリリース済み Desktop 設定を全て受理（従来は手書き11キーのみ）。Desktop 自身のスキーマで起動時検証し、未知・不正キーは起動失敗に
- **ゲートウェイ**: `managed.policies[].match.groups` / `admin.admin_groups` の空エントリ、不正な `email_domain`（空・`@`・空白・カンマを含む）を起動時に失敗させる（従来は誰にもマッチしない、または admin 権限を黙って付与）
- **Fable 5 の `/advisor` 復帰**: Fable アクセスのある組織で advisor として再提供。利用クレジット同意は `/model fable` 経由
- **セキュリティ修正**: PowerShell の権限バイパス（変数書き込みパラメータによる `$PSDefaultParameterValues` 上書き）、Windows の Git Bash が Cygwin 形式シンボリックリンクを辿る権限バイパス、ネストした git リポジトリが親ディレクトリの信頼を継承する問題（各リポジトリで個別に信頼確認が必要に）を修正
- **`sandbox.ripgrep` のスコープ制限**: user / managed / `--settings` 由来のみ有効に。プロジェクト設定からサンドボックスの ripgrep バイナリを上書き不可
- **managed settings 承認ダイアログ改善**: エンドポイント URL 表示、テレメトリのみの変更の文言明確化、定型 OpenTelemetry オプションのスキップ、サーバー管理のサンドボックスバイナリ上書き（`sandbox.bwrapPath` / `sandbox.socatPath` / `sandbox.ripgrep`）に承認を必須化
- **`/code-review`**: high / xhigh / max エフォートも他レベル同様バックグラウンドエージェントで実行
- **`/plugin install plugin@marketplace`**: 先にマーケットプレースを更新するため、新規公開プラグインを手動更新なしでインストール可能
- **Remote Control 改善**: ネットワーク断後 約30分間再接続を継続、他の Claude Code から Remote Control を黙って奪わない（移すには当該側で `/remote-control`）、テイクオーバー/他アプリでの終了/削除の区別を端末に表示。クラウドセッション内ブリッジのトランスクリプト・認証情報継承、Desktop/IDE 由来セッションの重複表示、アイドル時の到達不能表示、ワーカー再起動時の履歴復元を修正
- **その他修正**: MCP のプロトコルバージョン探索で無応答・不正応答時に30秒タイムアウトまでハングする問題、mTLS クライアント証明書ローテーションに再起動が必要だった問題、不正な AWS / Vertex リージョン値、Bedrock / Vertex / ゲートウェイでのストリームアイドルタイムアウト、`/update`・`/tui` が再起動を拒否する問題
- **セキュリティ強化**: 共有 `/tmp` 上のセッション間メッセージング用ソケットディレクトリ（事前設置シンボリックリンク・他ユーザーのディレクトリを拒否）、Linux ファイルシステムサンドボックスの保護パスバイパス、Bash の入力リダイレクト（`< file`）を全プラットフォームで権限チェック対象に
- **Cowork セッション**: user スコープのメモリファイルから外部 `@`-import をインライン展開しないように
- **削除**: カスタムサブエージェント作成を勧める起動時 tip と `/powerup` ツアーの該当ナッジ

## v2.1.231 (2026-08-13)

- **修正**: 事前登録 OAuth クライアントを使う MCP サーバー（Slack 等）で redirect URI 不一致によりサインインが失敗する問題を修正

## v2.1.229 (2026-08-12)

- **プラグインマーケットプレイスの `command` ソース**: ローカルコマンド（IDE 等）がプラグインディレクトリを出力し、毎セッション再解決してリスタート不要で適用。`mode: "link"` でその場参照
- **`claude remote-control --continue`**: 直近の Remote Control セッションを再開するオプションを文書化
- **セルフホストランナーのサーバー供給フック**: マネージド環境同様、サーバーから Claude Code フックを供給可能に
- **ゲートウェイ SSE keepalive ping**: 長い thinking 中のアイドルタイムアウト切断を防止（Vertex/Bedrock upstream）
- **`ListAgents` のステータス表示**: 切断済み Remote Control セッションを `offline`、クラウドセッションを `cloud` として表示
- **`/commit-push-pr` の安全化**: `--force`/`--amend`/`--no-verify` 等の危険フラグを含む git/gh コマンドを自動承認しないよう変更
- **ワークフロー fan-out の prefix stagger**: 同一 prefix の兄弟エージェントを時間差起動し、後続がキャッシュ済み prompt prefix を再利用（`CLAUDE_CODE_WORKFLOW_PREFIX_STAGGER_MS=0` で無効化）
- **セルフホストランナー Windows**: 起動に明示的な `--base-dir` を必須化（Windows に既定チェックアウト先なし）
- サンドボックス: ネットワークドメインリストの IPv6 リテラルをブラケット表記（`[::1]:443`）、曖昧な綴りは fail-closed で `/doctor` が警告
- CPU 制限コンテナ内の動的ワークフローがホストのコア数を使う問題を修正

## v2.1.228 (2026-08-11)

- **Write ツールの挙動変更**: 新しいモデルは当該セッションで未読のファイルでも上書き可能に（Edit ツールと同じルール）。旧モデルは従来どおり事前読み取りが必要
- **claude.ai 同期スキルのハードニング**: ローカルコマンド/MCP プロンプトをシャドウしなくなり、説明文はサニタイズ・ラベル付与。ローカルマシン上ではスキル本体が `!` コマンド実行や `@` ファイル展開を行わない
- **クロスセッションメッセージ改善**: 送信者と本文をインライン表示（従来は折りたたみ行）。別マシンの Remote Control セッション宛では送信者に自分の Remote Control セッション名を表示
- **修正**: 内部レイアウトエラー後に対話セッションが再描画停止する問題、Windows で親フォルダから起動時に git/Git Bash が見つからない問題、セッションクリーンアップがプロジェクトの memory フォルダ内を削除する問題、`self-hosted-runner` 関連の複数の問題を修正
- Vertex AI の資格情報処理改善（期限切れ/欠落時に数分リトライせず数秒で失敗）、コンパクション進捗表示の改善

## v2.1.227 (2026-08-10)

- **スラッシュコマンドメニュー改善**: 選択行のみを青でマーク、マッチした文字を太字表示、絵文字・アクセント付き名も字形を保持
- **修正**: 期限切れログイントークンでセッション開始時にサブスクリプション階層なしで機能フラグが評価される問題、GitHub-hosted runner 上で `allowed_non_write_users` 指定時に `claude-code-action` 下の全 Bash コマンドが失敗する問題、`/tui` が最初のメッセージ以前まで巻き戻された会話を復元してしまう問題を修正
- パフォーマンス改善（file-not-found サジェストと at-mention サイズチェックのイベントループ停滞を軽減）

## v2.1.226 (2026-08-08)

- バグ修正・信頼性改善のみ

## v2.1.225 (2026-08-08)

- **ゲートウェイ支出上限**: 使用量警告にゲートウェイの支出上限（spend-limit）サポートを追加。上限到達メッセージに上限額・リセット時刻・オペレーターのメッセージを表示（ゲートウェイ 2.1.225 以降が必要）
- **`claude agents` の信頼プロンプト**: 未信頼ディレクトリに対してワークスペース信頼プロンプトを表示（`claude` と同じ挙動に）
- **SendMessage の Remote Control 対応**: 別マシンの Remote Control セッションに対し、名前を指定して会話を開始できるように。確認済みの相手は同名の別セッションと入れ替わらない
- **修正**: 短命な保存ログイントークンが長命な `CLAUDE_CODE_OAUTH_TOKEN` を置き換えヘッドレスセッションを壊す問題、macOS で MCP OAuth サーバーが keychain タイムアウト後に 401 を連発する問題、auto モードが自身の権限チェックに対する安全フィルタ拒否を連続ブロック数に数える問題、大規模会話コンパクション後の Remote Control 再開で会話履歴が壊れる問題を修正
- Remote Control を改善（Claude アプリ添付写真を直接提示、コンパクション進捗表示など）

## v2.1.224 (2026-08-07)

- **セルフホスト環境**: `claude self-hosted-runner` を追加（Team / Enterprise プラン向け）
- **`archive` プラグインソース**: HTTPS 経由の zip からプラグインをインストール。任意で SHA-256 ハッシュピン止めによる完全性検証に対応
- **セッション間メッセージ**: Claude Code セッション同士が `SendMessage` で相互にメッセージ送信可能に。`crossSessionInbound` / `dialogExpiry` 設定を追加
- **サンドボックス認証情報マスキング拡充**: `extract`（抽出範囲）・`decode: "jwt"`（JWT デコード）・`awsPairs` / `sigv4`（AWS 認証情報・SigV4 署名）オプションを追加
- **修正**: 長いプロジェクトパスが別プロジェクトのセッションディレクトリに解決される問題、`SendMessage` が書き込み失敗時に成功と報告する問題、末尾スラッシュ付きサンドボックス deny エントリのバイパス問題を修正
- フルスクリーンモードの履歴保持と Remote Control 機能を改善

## v2.1.223 (2026-08-06)

- **マーケットプレース managed settings**: オーナーワイルドカードエントリ（`"owner/*"`）を追加
- **ワークフローエージェント警告**: 制限された要求サブエージェントモデルを持つワークフローエージェントに警告を表示
- **`/teleport` ヒント**: クラウドセッションをローカルで継続する際のヒントを追加
- **セキュリティ修正**: 細工された Bash コマンドによる権限バイパス、隠し Unicode 文字を含む権限プロンプト、動的 `import()` を使うワークフロースクリプトがサンドボックス外で実行される問題を修正
- **修正**: `modelOverrides` が非 Anthropic ID を正規モデル ID として扱う問題を修正

## v2.1.222 (2026-08-04)

- **ultraplan 機能削除**: `/ultraplan` によるクラウドプランニング（リサーチプレビュー）を廃止
- **セキュリティ修正**: worktree 隔離セッションとそのサブエージェントがメインチェックアウトに対して破壊的 git コマンドを実行できた問題を修正（隔離が全セッション種別のファイル編集・Bash に適用）。バックグラウンドエージェントタスク（要約・コンパクション・リネーム）で PreToolUse 自動許可フックがツール制限をバイパスする問題も修正
- **auto モード安全性向上**: `SendMessage` で他エージェントセッションへ送るメッセージを、送信前に権限クラシファイアで評価
- **`disable-model-invocation` スキルの拒否改善**: Claude がスキルを呼べない場合、ワークフローを自前で再現せずユーザーに実行を依頼するよう指示
- **Remote Control 自動起動の変更**: リポジトリローカル設定（`.claude/settings.json` / `.claude/settings.local.json`）からは有効化不可に（無効化は可能）。有効化はユーザースコープの `/config` から
- **diff 表示の変更**: `/diff`・Remote Control のワークスペース diff・web セッションのファイル編集 diff が raw git blob を使用（diff driver / textconv を無視）
- **モデルフォールバック修正**: 組織制限下の `model: opus` 系ファミリーエイリアスが親モデルに落ちる代わりに、組織で許可された同ファミリー最新モデルへ正しくステップダウン
- 修正多数: HTTPS プロキシ背後の起動時接続チェックのハング、`/usage` の MCP サーバー使用量過大計上、push 後作成された PR とセッションのリンク切れ、`ANTHROPIC_BASE_URL` ゲートウェイでのストリームアイドルタイムアウト誤発火、`SendMessage` の長いサマリ拒否（切り詰めに変更）等

## v2.1.221 (2026-08-04)

- **[VSCode] Focus view 追加**: ツール実行の詳細を折りたたみ、ターン毎サマリと実行中ツールインジケータのみ表示するチャットメニュートグル。`Ctrl+Alt+F` または「Claude Code: Toggle Focus view」コマンドで切替
- **サンドボックス認証情報の `mode: "mask"` 追加**（Linux/WSL）: サンドボックスコマンドにはセンチネル値のコピーを読ませ、egress 時にサンドボックスプロキシが実値へ置換。ファイル全体または `extract` 正規表現でキャプチャした範囲のみマスク可。macOS では `deny` にフォールバック
- **`claude plugin validate` の警告追加**: marketplace / plugin 名が Claude Desktop の managed marketplace 同期で拒否される場合に警告
- **`claude-api` スキルに `prompt-audit` サブコマンド追加**: 旧モデル向けに書かれたプロンプト・ツール記述のパターンを監査
- **セキュリティ修正**: zsh の `[[ ]]` 正規表現条件内に隠しコマンドを仕込める Bash ツール権限チェックのバイパスを修正（該当コマンドは権限プロンプトを表示）。Windows で引用符を含むパスの PowerShell 権限チェック不備も修正
- **`/fork` の挙動変更**: fork したセッションは元セッションのチェックアウトを共有せず、自前の新しい worktree を作成
- **`/status` にセッション種別表示**: `interactive`、またはバックグラウンドジョブの `attached` / `unattended` を表示
- **プラグイン改善**: `/plugin install` は stale な marketplace カタログを更新してリトライ。`/plugin` からのインストールは安全な場合 `/reload-plugins` 不要で即時有効化。`skills` パスに `"."`（プラグインルート）を指定可能に
- **バックグラウンドセッションの挙動変更**: commit・push で作業を保全し、必要な場合のみ draft PR を作成。CLAUDE.md の git 指示に従い、最後に成果物の場所を必ず報告
- **Stats パネル改善**: キャッシュトークンを合計に含め、input / output / cache read / cache write の内訳を表示
- **auto mode 改善**: 並列ツールコールの権限チェックがキャッシュ効率化され、プロンプトキャッシュの会話プレフィックス再利用でコスト削減
- その他: 絵文字補完が `:thumbsup:` 等の別名ショートコードに対応、Claude in Chrome が不要になったタブを自動クローズ、fast mode のクレジット枯渇をストリーム上で通知、Vertex AI で Claude 4.5 世代以降のツール検索を再有効化

## v2.1.220 (2026-07-25)

- バグ修正・信頼性改善のみ

## v2.1.219 (2026-07-24)

- **Claude Opus 5 追加**: `claude-opus-5` がデフォルトの Opus モデルに。1M コンテキスト、fast mode は $10/$50 per Mtok
- **`sandbox.network.strictAllowlist` 設定**: サンドボックスコマンドで許可リスト外ホストをプロンプトなしで拒否
- **`DirectoryAdded` フック追加**: `/add-dir` または SDK の `register_repo_root` でセッション途中に作業ディレクトリが登録された後に発火
- **ネストサブエージェントのデフォルト復活**: サブエージェントは既定で深度3までネスト起動可能に（v2.1.217 の既定無効化から変更）。`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` で無効化
- **`workflowSizeGuideline` 設定キー**: Dynamic workflow のサイズガイドラインを任意の settings ファイルから設定可能に。Dynamic workflows のデフォルトが medium ガイドライン（15エージェント未満目安）に変更
- **stream-json のネストサブエージェント転送**: `--forward-subagent-text` 時に深度2以上のサブエージェントも、スポーン元 Agent `tool_use` id をキーに出力される
- **headless の `mcp_server_errors`**: stream-json init イベントに、設定バリデーションでスキップされた `--mcp-config` エントリの一覧を追加。ターミナル実行では起動時警告
- **fast mode の対象変更**: Opus 4.7 が fast mode から除外され、`/fast` は Opus 5 と Opus 4.8 に適用
- **MCP 接続エラーの詳細化**: `claude mcp list` / `/mcp` に HTTP ステータスとエラーテキストを表示。設定値の前後空白警告も追加
- そのほか: `claude -p` がミッドストリーム API エラー時に生成済み回答を落とす問題の修正、managed MCP 許可/拒否リストの `${VAR}` が起動時環境変数から解決されるよう変更、`--teleport` のリポジトリ不一致表示改善

## v2.1.218 (2026-07-22)

- **`/code-review` がバックグラウンドサブエージェント化**: レビュー作業が会話コンテキストを消費しなくなった。スタックされたスラッシュコマンドをレビュー対象として保持
- **`context: fork` スキルのデフォルトバックグラウンド化**: fork コンテキストのスキルは既定でバックグラウンド実行。スキルごとに `background: false` でオプトアウト
- **フロントマター真偽値の許容値拡大**: スキル・プラグインのフロントマターで `yes`/`no`/`on`/`off`/`1`/`0`（大文字小文字不問）を `true`/`false` と同様に受理
- **エージェント名の `:` 禁止**: プラグイン名前空間予約のため、`:` を含むエージェント名を拒否
- **`/deep-research` の手動起動限定化**: Claude が自律的に起動しなくなった
- **auto モード・プランモードの権限判定改善**: dangerous-rm / バックグラウンド `&` / 疑わしい Windows パスのチェックが権限ダイアログではなく auto モード分類器で裁定されるように。プランモード + auto でも静的解析で読み取り専用と証明できない Bash コマンドを分類器が判定
- **エージェントフロントマターフックの信頼要件**: エージェントファイルのあるフォルダ自体のワークスペース信頼承認が必要に（未信頼フォルダからのフック実行を修正）
- そのほか: `/ultrareview` が「review my auth changes」のような記述的引数を受理、非対話セッションの `/code-review ultra` がクラウドレビューを正しく起動、server-managed settings の無害なトグルが承認プロンプトを出さないよう変更

## v2.1.217 (2026-07-21)

- **サブエージェント並列実行の上限**: 1メッセージからの無制限なバックグラウンドエージェント fan-out を防ぐため、同時実行サブエージェント数を上限化（デフォルト 20、`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` で変更可）
- **ネストサブエージェントのデフォルト無効化**: サブエージェントは既定でネスト起動しなくなった。`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` で深いネストを許可
- **`--max-budget-usd` がバックグラウンドサブエージェントにも適用**: 上限到達後は新規スポーン拒否＋実行中のバックグラウンドエージェントを停止
- **絵文字ショートコード補完**: プロンプト入力で `:heart:` → ❤️ の補完。`:hea` でサジェスト表示。`emojiCompletionEnabled` 設定で無効化可
- **トランスクリプト書き込み失敗の警告**: ディスクフル等で書き込みが失敗している場合や、継承環境変数によりセッション保存が無効の場合に、黙って失われる代わりに警告を表示
- **MCP 出力のメモリリーク修正**: 切り詰められた MCP ツール出力が、切り詰め前の全結果をセッション終了まで保持していた問題を修正
- **バックグラウンドセッション隔離の symlink 対応**: 作業ディレクトリの symlink を正規化せず、セッションがワークスペース外に逸脱できた問題を修正
- **フッター PR バッジのハイパーリンク改善**: ssh/tmux 等で端末サポートを検出できない場合もクリック可能に。`FORCE_HYPERLINK=0` でオプトアウト
- そのほか: Windows 自動更新失敗で `claude.exe` が消える問題の修正、Bedrock の Opus 4.8 で auto-compact が発動しない問題の修正、ログイン失効警告を5日前→3日前に変更、`CLAUDE.md`/`SKILL.md` の paths フロントマターの brace 展開を予算制限化（起動時 OOM/ストール対策）

## v2.1.216 (2026-07-20)

バグ修正中心のリリース。

- **`sandbox.filesystem.disabled` 追加**: ファイルシステム分離のみスキップし、ネットワーク egress 制御は維持する設定
- **セキュリティ修正（worktree/symlink 関連）**: worktree 隔離サブエージェントが `git -C` / `--git-dir` / `GIT_DIR` 環境変数で共有チェックアウトへ git 操作をリダイレクトできた問題、`.claude` の symlink 経由でワークフロー保存・スケジュールタスク書き込みがプロジェクト外へ逸脱できた問題を修正。`/rewind` も symlink / ハードリンク越しの復元・削除をしなくなり、スキップしたパス数を報告
- **長時間セッションの高速化**: メッセージ正規化コストがターン数に対し二次関数的に増大し、数秒のストールや resume 遅延を起こしていた問題を修正
- **auto mode の OAuth 失効対応**: トークン失効・ローテーション後に分類器が HTTP 401 でコマンドを拒否し続ける問題を修正
- **改善多数**: `/fork` 確認を1行化（セッション名と `claude attach` id 表示）、`/ultrareview` の diff 超過エラーに設定上限・実測サイズ・上位ファイルを表示、`/context` がコンテキストウィンドウ超過を明示警告、バックグラウンドセッションの `/mcp`・`/install-github-app` が「要入力」リクエストを agent view に退避

## v2.1.215 (2026-07-19)

- **`/verify` と `/code-review` の自動実行を廃止**: Claude が自己判断でこれらのスキルを起動しなくなった。実行したい場合はユーザーが `/verify` / `/code-review` を明示的に呼び出す

## v2.1.214 (2026-07-18)

permission チェックの堅牢化を中心としたリリース（v2.1.213 は欠番）。

- **EndConversation ツール追加**: 高度に虐待的なユーザーや jailbreak 試行に対して Claude がセッションを終了できる（claude.ai では 2025 年から提供済みの機能）
- **permission チェック堅牢化（多数）**: 単一セグメント `dir/**` 許可ルール（`Edit(src/**)` 等）がツリー内任意の同名ディレクトリに誤マッチする問題、Windows PowerShell 5.1 でのバイパス、ファイルディスクリプタリダイレクト形式、10,000 文字超コマンド、zsh 変数添字、`help`/`man` 経由の危険オプション実行などを修正（fail closed 化）
- **破壊的変更: hook `if:` 条件の単一セグメント `dir/**` は `<cwd>/dir` のみにマッチ**: 任意深度でマッチさせたい場合は `**/dir/**` と書く。`deny`/`ask` permission ルールは従来通り任意深度マッチを維持
- **`docker` コマンドのデーモンリダイレクトフラグに許可プロンプト追加**: `--url` / `--connection` / `--identity` / Podman リモートモードが対象（従来はプロンプトなしで実行）
- **長時間ツール呼び出しに定期進捗ハートビート追加**: 従来は無音になっていた
- **`CLAUDE_CODE_OTEL_CONTENT_MAX_LENGTH` 追加**: OpenTelemetry コンテンツ属性の 60KB 切り詰め上限を設定可能。OTel ログイベントに `message.uuid` / `client_request_id` / `tool_source` 属性も追加
- **`subagentStatusLine` ペイロードに reasoning effort 追加**: カスタムエージェント行でモデルと effort を表示可能
- **メモリファイルのフロントマターに ISO `modified` タイムスタンプ追加**
- **SessionStart hook の source に `"fork"` 追加**: フォークとして開始したセッションは `"resume"` ではなく `"fork"` を報告
- **`file` コマンドの `-m`/`--magic-file`・`-f`/`--files-from` が要許可に変更**（従来は読み取り専用として自動許可）
- バックグラウンドセッション関連の修正多数: 放置セッションによるデーモン常駐、`claude rm` で削除不能、非 git フォルダ発のセッション削除不能、停止セッション再開失敗など
- Windows PowerShell ツールの修正多数: stdin 待ちハング、非 UTF-8 データの UnicodeDecodeError、`>` リダイレクトの UTF-16LE 問題など
- スケジュールタスクが自身の設定プロンプトを untrusted input として拒否する問題を修正
- `--settings` 経由で有効化したプラグインが読み込まれない問題を修正（v2.1.181 からのリグレッション）
- hook の exit code 2 が stdout JSON のスキーマ検証失敗時にブロックしない問題を修正

---

## v2.1.212 (2026-07-17)

- **`/fork` の挙動変更**: 会話を新しいバックグラウンドセッション（`claude agents` に独立した行として表示）にコピーするようになった。従来のセッション内サブエージェント起動は `/subtask` に改名
- **`claude auto-mode reset` 追加**: auto-mode 設定をデフォルトに復元（確認プロンプトあり、`--yes` でスキップ）
- **WebSearch のセッション上限追加**: デフォルト 200 回。`CLAUDE_CODE_MAX_WEB_SEARCHES_PER_SESSION` で調整可（暴走検索ループ対策）
- **サブエージェントスポーンのセッション上限追加**: デフォルト 200。`CLAUDE_CODE_MAX_SUBAGENTS_PER_SESSION` で上書き可、`/clear` でリセット（暴走委譲ループ対策）
- **MCP ツール呼び出しの自動バックグラウンド化**: 2 分超で自動的にバックグラウンドへ移行しセッションを維持。閾値変更・無効化は `CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS`
- **agent view での `/resume`**: 過去セッション（一覧から削除済み含む）のピッカーを開き、選択したセッションをバックグラウンドセッションとして再開
- **セキュリティ修正**: plan mode がファイル変更系 Bash コマンド（`touch`, `rm` 等）を許可プロンプトなしで自動実行する問題、worktree 作成が `.claude/worktrees` のコミット済み symlink を辿ってリポジトリ外にファイルを作成し得る問題を修正
- print/SDK モードで Bash 実行中の SIGTERM がプロセスツリーを孤児化する問題を修正（ターン中断・ツリー kill・exit 143）
- hook の `continue:false` による停止がツール失敗・ストリーム途中完了時に落ちる問題、hook インフラエラーがユーザー拒否と誤報告される問題を修正

---

## v2.1.211 (2026-07-15)

- **`--forward-subagent-text` フラグ / `CLAUDE_CODE_FORWARD_SUBAGENT_TEXT` 環境変数を追加**: stream-json 出力にサブエージェントのテキスト・思考を含められる
- **セキュリティ強化**: チャットチャネルに中継される permission プレビューで bidi 制御文字・ゼロ幅文字・紛らわしい引用符を無害化（ツール入力が承認メッセージを視覚的に偽装できる問題を修正）
- **auto mode が PreToolUse hook の `ask` 決定を上書きしないよう修正**: 非サンドボックス Bash に対する hook の `ask` は必ずプロンプト表示に floor される
- **"always allow" permission ルールの保存先をリポジトリルートに変更**: worktree で許可した承認がセッション・worktree 間で持続するように
- **prompt-caching 回帰を修正**: Bedrock / Vertex / Mantle / Foundry で末尾の system context ブロックが毎リクエスト新規入力トークンとして課金されていた
- **サブエージェントの model override が resume / フォローアップで親モデルに戻る問題を修正**
- **nested `.claude/rules/*.md` が設定ソースからプロジェクト設定を除外していても読み込まれる問題を修正**
- **バックグラウンドエージェントの結果報告を改善**: 実行中エージェントは状態を報告し実際の完了を待つ（結果の捏造をしない）。ユーザーが kill したエージェントの自動再スポーン・古いプロンプト再実行も修正
- **`/loop` 使用後にセッションが `/resume` から消える問題、`/clear` がコストカウンターをリセットしない問題を修正**
- **`/usage-credits` が組織管理者へのリクエスト送信前に確認を求めるように変更**
- 整数系環境変数（タイムアウト・トークンバジェット・リトライ回数）が `1e6` / `64_000` 形式の表記を受理

---

## v2.1.210 (2026-07-14)

バグ修正中心のリリース。主要な変更のみ記載。

- **permission ルールの起動時警告追加**: `Write(path)` / `NotebookEdit(path)` / `Glob(path)` 形式のルールに対して警告を表示。代わりに `Edit(path)` / `Read(path)` を使用すべき
- **auto mode 改善**: permission 分類器が外部セッションで Sonnet 5 をデフォルトに（セッション初回リクエストで検証しセッション中ピン留め）
- **安全性強化**: Agent ツールをサブエージェントが読んだコンテンツ経由の間接プロンプトインジェクションに対して強化。`ultracode` キーワードが webhook ペイロード・転送 PR コメント等の非人間入力で発火する問題も修正
- **`isolation: 'worktree'` サブエージェントの隔離不備を修正**: main リポジトリの checkout に対して git 変更コマンドを実行できてしまう問題
- **hook コールバックのタイムアウト誤報告を修正**: ユーザー拒否として誤ってモデルに伝わり、無人セッションが停止・待機してしまう問題
- **skills / commands の未マッチ `$1`/`$2` プレースホルダを verbatim 保持に修正**（従来は黙って除去）
- **MEMORY.md インデックスが読み取り上限を超過する書き込みは silent truncation ではなく明示エラーに**
- UI 改善: 折りたたみツールサマリ行に経過時間カウンター、agents フッターに入力待ちエージェント数表示、スクリーンリーダーモードで Shift+Tab の permission mode 変更を読み上げ
- タイムアウトで自動バックグラウンド化されたコマンドのツールメッセージを改善（ハングと明示的バックグラウンド要求を区別可能に）

---

## v2.1.209 (2026-07-14)

- `claude agents` バックグラウンドセッションで `/model` 等のダイアログがブロックされる問題を修正（v2.1.208 の過剰なガードのリバート）

---

## v2.1.208 (2026-07-14)

- **スクリーンリーダーモード追加**: プレーンテキスト描画へのオプトイン。`claude --ax-screen-reader` / 環境変数 `CLAUDE_AX_SCREEN_READER=1` / settings `"axScreenReader": true` のいずれかで有効化
- **`vimInsertModeRemaps` 設定追加**: vim モードのインサートモードで `jj` → Escape のような 2 キーシーケンスをマップ可能
- **`CLAUDE_CODE_PROCESS_WRAPPER` 追加**: agent view とバックグラウンドサービスの全自己スポーンを、指定した企業ランチャー（ラッパー実行ファイル）経由で起動
- **フルスクリーンモードのマルチセレクトメニューと「Other」入力行がマウスクリック対応**
- **安全性強化**: `$(…)`・バッククォート・`<(…)` を含むコマンド内の破壊的削除（`rm -rf ~` 等）が、プレーン形式と同様に `--dangerously-skip-permissions` / auto mode でも確認プロンプトを出すように
- **長時間セッションのメモリリーク・肥大化修正多数**: MCP stdio stderr のサーバー毎最大 64MB 蓄積、LSP ドキュメントの無期限保持（LRU 50 件上限に）、ファイル編集キャッシュを 16MB に制限、編集多用セッションのトランスクリプトを最大 79 分の 1 に削減＋チェックポイントのディスク使用量を有界化
- **パフォーマンス改善**: permission deny/ask ルール多数時のターン毎複数秒遅延を解消（ルールマッチャーのコンパイル1回化＋キャッシュ）、print/SDK セッションのツールプール組み立てキャッシュで MCP ツール多数時に最大 7 倍高速化、タスクリスト更新時の全 UI 再描画を廃止
- **`/release-notes` の「Show all」が changelog 全文を以後の全リクエストのコンテキストに注入していた問題を修正**
- 完了したバックグラウンドエージェントがクリーンアップまで `/tasks` に残るように（従来は完了直後に消滅）
- `/usage` がレート制限時にエラー画面ではなく最終既知の使用量バーを「as of」注記付きで表示
- fast mode 対応モデルへ切り替え戻した際、settings で有効なら fast mode が自動復元されるように修正
- CLI 自動更新後にコンテキストウィンドウ表示が 200k にリセットされ、長コンテキストセッション再開時に誤って「100% 使用」となる問題を修正
- `CLAUDE_CODE_MAX_OUTPUT_TOKENS` 等が科学記法値（`1e6`）の仮数部だけを読む問題を修正
- Bedrock: `sso_region` が Bedrock リージョンと異なる AWS SSO プロファイルの認証失敗を修正（v2.1.207 リグレッション）
- agent view: Ctrl+X がリネーム済みブランチの worktree を削除可能に。未 push コミットは破壊しない

---

## v2.1.207 (2026-07-11)

- **Bedrock / Vertex AI / Foundry で auto mode が GA**: `CLAUDE_CODE_ENABLE_AUTO_MODE` のオプトイン不要に。無効化は settings の `disableAutoMode`
- **Bedrock / Vertex / Claude Platform on AWS のデフォルトモデルが Claude Opus 4.8 に変更**
- **auto mode 設定の読み取り元変更**: リポジトリ内の `.claude/settings.local.json` の `autoMode` を読まなくなった。`~/.claude/settings.json` を使用すること
- **セキュリティ: plugin の shell-injection 修正**: hooks / monitors / MCP headersHelper のシェル形式コマンド中の `${user_config.*}` を拒否。hooks は exec 形式（`args` 配列）または `$CLAUDE_PLUGIN_OPTION_<KEY>` を使用
- **セキュリティ: plugin オプション値（`pluginConfigs`）をプロジェクトレベル `.claude/settings.json` から読まなくなった**: user / `--settings` / managed settings のみ有効
- **セキュリティ: 非対話実行（`claude -p` / SDK）でリモート managed settings がセキュリティ同意ダイアログなしに consented 記録される問題を修正**
- **`/usage-credits` の金額入力検証強化**: 不正値は digits へのサイレント切り詰めではなくエラーに。$1,000 超は typed confirmation 必須
- 長いリスト/テーブル/コードブロックのストリーミング中に端末がフリーズ・キー入力が遅延する問題を修正

---

## v2.1.206 (2026-07-09)

- **`EnterWorktree` の外部 worktree 確認**: プロジェクトの `.claude/worktrees/` 外の git worktree に入る前に確認を求めるように
- **`/doctor` に CLAUDE.md トリミング提案チェック追加**: コードベースから導出可能な内容の削減を提案
- **`/commit-push-pr` が push remote への `git push` を自動許可**: origin に加え `remote.pushDefault`（remote が 1 つだけならその remote）も対象
- **`/cd` にディレクトリパス補完追加**（`/add-dir` と同じ挙動）
- **Gateway: `/login` が Anthropic 運営のパブリックゲートウェイエンドポイントに対応**
- **バックグラウンドエージェントの即時バージョン更新**: Claude Code 更新直後にバックグラウンドで新バージョンへアップグレード。アタッチ時の遅い stale-session アップグレード待ちを解消

---

## v2.1.205 (2026-07-08)

- **`/doctor` が統合セットアップチェックアップに**: 問題の診断だけでなく修正まで実行。`/checkup` はそのエイリアス
- **auto mode 強化**: セッショントランスクリプトファイルの改ざんをブロックするルールを追加。コンテキストから解決できない変数への `rm -rf` は実行前に確認
- **バックグラウンドタスク通知の偽装承認対策**: 通知に「人間の入力は発生していない」ことを明記し、トランスクリプト内に捏造された承認が実行されるのを防止
- **agent view 改善**: 行に色付き状態ワード+分類器生成の見出しを表示。既存 PR への編集/マージ/コメント/push もリンク表示。blocked セッションの peek は質問内容を先頭表示
- **「Claude Browser」MCP サーバー名を予約**: 「Claude Preview」に加えて予約（Claude Desktop ペインのリネームに先行）。ユーザー設定 MCP は両名称で登録不可に
- auto-update のダウンロードをディスクストリーミング化（ピークメモリ約 400MB 削減）

---

## v2.1.204 (2026-07-08)

- バグ修正のみ（headless セッションの SessionStart hook 中に hook イベントがストリーミングされずリモートワーカーが idle-reap される問題の修正）

---

## v2.1.203 (2026-07-07)

- **ログイン期限切れ間近の警告追加**: バックグラウンドセッションが中断される前に再認証可能に
- **manual permission mode の常時表示**: フッターにグレーの ⏸ バッジを表示
- **MCP `roots/list` にセッションの追加作業ディレクトリを反映**: セット変更時は `notifications/roots/list_changed` を送出
- **サブエージェントの再委譲抑制**: タスク全体を別のサブエージェントに丸投げしにくくなった
- **左矢印でバックグラウンドタスク / diff / workflow 詳細ビューを閉じなくなった**: Esc を使用
- バックグラウンドエージェントの安定性修正多数（macOS の 15〜20 秒 stall、stale な `PATH` 継承、shell-exported `ANTHROPIC_BASE_URL` のドロップによる 401 等）
- バイナリサイズ約 7MB・起動メモリ約 7MB 削減、ストリーミング中の応答性改善

---

## v2.1.202 (2026-07-06)

- **「Dynamic workflow size」設定を `/config` に追加**: 動的ワークフローのエージェント数規模（small / medium / large）の目安を指定。強制上限ではなく助言的ガイドライン
- **workflow の OTel 属性追加**: `workflow.run_id` / `workflow.name` をワークフロー生成エージェントのテレメトリに付与。OTel データからワークフロー実行を再構成可能に
- **`/review <pr>` が高速シングルパスレビューに回帰**: 多エージェントレビューは `/code-review <level> <pr#>` を使用
- ロード済みスキルの再呼び出しで指示が重複追加される問題、多数の git worktree があるリポジトリでの resume が数分かかる問題を修正

---

## v2.1.201 (2026-07-03)

- **Claude Sonnet 5 セッションがハーネスリマインダーに mid-conversation system role を使用しなくなった**

---

## v2.1.200 (2026-07-03)

- **`AskUserQuestion` の自動継続を廃止**: ダイアログがデフォルトで auto-continue しなくなった。idle タイムアウトは `/config` でオプトイン
- **「default」パーミッションモードを「Manual」に改名**: CLI / `--help` / VS Code / JetBrains 全体で変更。`--permission-mode manual` / `"defaultMode": "manual"` を `default` と併せて受理
- バックグラウンドエージェントデーモンの安定性修正多数（stale `daemon.lock`、古いビルドによるデーモン乗っ取り防止、roster 破損等）
- スクリーンリーダー出力の改善（装飾グリフ非表示、ネストテーブルの読み上げ改善）

---

## v2.1.199 (2026-07-02)

- **スタック型スキル呼び出し対応**: `/skill-a /skill-b do XYZ` で先頭のスキルを最大 5 個まで全てロード（従来は最初の 1 個のみ）
- **一時的レート制限（429）の自動リトライ**: 使用量上限と無関係なサーバー側 429 をサブスクライバー向けにバックオフ付きで自動リトライ
- **`CLAUDE_CODE_RETRY_WATCHDOG` 強化**: 非容量系一時エラーのデフォルトリトライ回数を 300 に引き上げ、`CLAUDE_CODE_MAX_RETRIES` の上限 15 を撤廃
- **サブエージェントの部分結果保全**: レート制限/サーバーエラーで切られたサブエージェントが部分成果を親に返すように。API エラーを成功結果として誤報告する問題も修正
- SSL 証明書エラーはリトライを浪費せず即座に対処ヒント付きで失敗、mid-stream エラー時は部分レスポンスを保持

---

## v2.1.198 (2026-07-01)

- **サブエージェントがデフォルトでバックグラウンド実行に**: 実行中も Claude が作業を継続し、完了時に通知される（段階的ロールアウトが全面化）
- **Claude in Chrome が GA（一般提供）に**
- **`/dataviz` スキル追加**: チャート・ダッシュボード設計ガイダンス+実行可能なカラーパレットバリデータ
- **`claude agents` のバックグラウンドエージェント通知**: 入力待ち/完了時に `Notification` hook（`agent_needs_input` / `agent_completed`）が発火
- **worktree 完了時の自動 commit → push → draft PR**: `claude agents` から起動したバックグラウンドエージェントがコード作業完了時に確認なしで実行
- **Explore エージェントがメインセッションのモデルを継承**（opus 上限。従来は haiku 固定）
- **サブエージェント・コンパクションが extended thinking 設定を継承**: 委譲タスクの品質向上
- **`/agents` ウィザード削除**: Claude に依頼するか `.claude/agents/` を直接編集
- **Gateway: Claude Platform on AWS（anthropicAws）をアップストリームプロバイダに追加**: model-not-found でフェイルオーバーチェーンを進行
- サブエージェントは起動元エージェントのメッセージを通常のタスク指示として扱う（ただしユーザーの承認としては決して扱わない）

---

## v2.1.197 (2026-06-30)

- **Claude Sonnet 5 登場**: Claude Code のデフォルトモデルに。ネイティブ 1M トークンコンテキストウィンドウ、2026-08-31 までのプロモ価格 $2/$10 per Mtok

---

## v2.1.196 (2026-06-29)

- **組織デフォルトモデル対応**: 管理者が org console で設定。自分で未選択の場合 `/model` に「Org default」（または「Role default」）と表示
- **セキュリティ: MCP 自己承認の穴を修正**: `claude mcp list`/`get` が、コミット済み `.claude/settings.json` でリポジトリが自己承認した `.mcp.json` サーバーを起動しなくなった。未信頼ワークスペースは `⏸ Pending approval` 表示
- **ストリーミング idle watchdog が全プロバイダでデフォルト有効に**: 5 分間イベントのないストリームを中断してリトライ。`CLAUDE_ENABLE_STREAM_WATCHDOG=0` で無効化
- **Remote Control を非 Anthropic ホストの `ANTHROPIC_BASE_URL` で無効化**（Bedrock/Vertex/Foundry と同じ扱い）
- **セッション開始時に可読なデフォルト名を付与**: 識別・メッセージ送信が容易に
- `/code-review` のクリーンアップファインダー 5 個を統合しトークン約 25% 削減、バックグラウンドセッションの耐久性改善（プロセスの停止/再起動/更新をまたいで長時間コマンドが生存。Windows 含む）

---

## v2.1.195 (2026-06-26)

- **破壊的変更: hook マッチャーのハイフン付き識別子が完全一致に**: `code-reviewer` や `mcp__brave-search` 等が substring マッチしなくなった。ハイフン付き MCP サーバーの全ツールにマッチさせるには `mcp__brave-search__.*` を使用
- **`CLAUDE_CODE_DISABLE_MOUSE_CLICKS` 追加**: fullscreen でクリック/ドラッグ/ホバーを無効化しつつホイールスクロールは維持
- **音声入力の auto-submit がスペースなし言語（日本語・中国語・タイ語）で発火しない問題を修正**
- プロジェクト `.claude/settings.json` のみで有効化された外部プラグインに、全ロードパスで明示的なインストール同意を必須化

---

## v2.1.193 (2026-06-25)

- **`autoMode.classifyAllShell` 設定追加**: 全 Bash/PowerShell コマンドを auto-mode classifier に通す（従来は任意コード実行パターンのみ）
- **auto mode の拒否理由表示**: トランスクリプト、拒否トースト、`/permissions` の recent denials に理由を表示
- **OTEL `claude_code.assistant_response` ログイベント追加（プライバシー注意）**: モデルの応答テキストを含む。`OTEL_LOG_ASSISTANT_RESPONSES=1` で有効。未設定時は `OTEL_LOG_USER_PROMPTS` に従うため、プロンプト内容を既にログしているデプロイはアップグレード後に応答内容も受信し始める — prompts-only を維持するには `OTEL_LOG_ASSISTANT_RESPONSES=0` を設定
- **bash モード（`!`）にライブファイルパス補完追加**
- アイドルバックグラウンドシェルのメモリ圧力自動回収（`CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP=1` で無効化）
- MCP `headersHelper` 認証が 401/403 時に自動再実行・再接続、plugin の marketplace `renames` マップ自動追従

---

## v2.1.191 (2026-06-24)

- **`/rewind` が `/clear` 実行前からの会話再開に対応**
- **サンドボックスのネットワーク許可をセッション内で記憶**: 一度「Yes」で許可したホストは接続のたびに再プロンプトされない
- **カンマ区切り hook マッチャー（例 `"Bash,PowerShell"`）が silently 発火しない問題を修正**
- MCP 信頼性改善: capability discovery と OAuth の一時エラーリトライ、headless 環境では browser popup をスキップして URL ペーストプロンプトへ
- ストリーミング中の CPU 使用率約 37% 削減（テキスト更新を 100ms に coalesce）

---

## v2.1.190 (2026-06-24)

- バグ修正・信頼性改善のみ（公式 changelog 記載）。ユーザー向け新機能なし

---

## v2.1.187 (2026-06-23)

- **`sandbox.credentials` 設定追加**: サンドボックス内コマンドによる認証情報ファイル・シークレット環境変数の読み取りをブロック
- **組織設定のモデル制限に対応**: model picker / `--model` / `/model` / `ANTHROPIC_MODEL` に適用され、制限モデル選択時は「restricted by your organization's settings」と表示
- **fullscreen の選択メニュー（パーミッションプロンプト、`/model`、`/config` 等）でマウスクリック対応**
- **リモート MCP ツール呼び出しの 5 分アイドルタイムアウト**: 無応答ハングを中断（`CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT` で変更可）
- サブエージェント深度トラッキング修正: 再開時に元の spawn 深度を復元、fork したサブエージェントも深度上限にカウント
- `/install-github-app` で GitHub App のみのインストールが可能に（workflow/secret 手順のスキップ可）

---

## v2.1.186 (2026-06-22)

- **`claude mcp login <name>` / `claude mcp logout <name>` 追加**: 対話的 `/mcp` メニューを開かず CLI から MCP サーバー認証。SSH 越しの完了用に `--no-browser` の stdin リダイレクト対応
- **`!` bash コマンドの出力に Claude が自動応答するように**: 従来のコンテキスト追加のみの挙動に戻すには settings.json で `"respondToBashCommands": false`
- **バックグラウンドサブエージェントのパーミッションプロンプトをメインセッションに表示**: 自動 deny から変更。どのエージェントの要求かを表示し、Esc でそのツールのみ拒否
- **`/review <pr>` が `/code-review medium` と同じレビューエンジンを使用するように**
- **`CLAUDE_CODE_MAX_RETRIES` に上限 15 を設定**: 無人セッションは `CLAUDE_CODE_RETRY_WATCHDOG` を使用
- **`Agent(type)` deny ルール / `Agent(x,y)` 許可型制限が named サブエージェント spawn にも強制されるように修正**
- `teammateMode: "iterm2"` 設定追加、`/plugin` Installed タブに Skills セクション追加、skill frontmatter キーが kebab-case / snake_case / camelCase を受理

---

## v2.1.185 (2026-06-20)

- ストリーム停滞ヒントの文言・タイミング調整のみ（「Waiting for API response · will retry in …」表記に変更、発火を 10 秒→20 秒に）

---

## v2.1.183 (2026-06-19)

- **auto mode の破壊的 git コマンドブロック**: ユーザーがローカル作業の破棄を求めていない場合の `git reset --hard` / `git checkout -- .` / `git clean -fd` / `git stash drop` をブロック。このセッションでエージェントが作成していないコミットへの `git commit --amend`、特定スタックの指示がない `terraform destroy` / `pulumi destroy` / `cdk destroy` もブロック
- **非推奨/自動更新モデルの警告追加**: print モード（`-p`）では stderr に表示。agent frontmatter で設定されたモデルもカバー
- **`attribution.sessionUrl` 設定追加**: web / Remote Control セッションのコミット・PR から claude.ai セッションリンクを除外可能
- **`/config --help` 追加**: `/config key=value` で使える shorthand キーの一覧表示
- WebSearch がサブエージェントで空結果を返す問題を修正、`/config` トグルは Esc で保存して閉じる挙動に変更

---

## v2.1.181 (2026-06-17)

- **`/config key=value` 構文追加**: 任意の設定をプロンプトから直接変更可能（例 `/config thinking=false`）。インタラクティブ / `-p` / Remote Control で動作
- **`sandbox.allowAppleEvents` 設定追加**: サンドボックス内コマンドの Apple Events 送信をオプトイン許可（macOS）
- **`CLAUDE_CLIENT_PRESENCE_FILE` 環境変数追加**: マーカーファイルを指定すると在席中のモバイルプッシュ通知を抑制
- **バンドル Bun ランタイムを 1.4 にアップグレード**
- **foreground サブエージェントにも 5 階層の深度制限を適用**: 無制限のネストチェーン spawn を修正
- fullscreen の URL オープンが Cmd+クリック（macOS）/ Ctrl+クリック必須に、長い段落のストリーミングを行単位表示に改善
- 起動リグレッション修正（2.1.169 起因の約 120ms）、ネットワークドライブ/クラウド同期フォルダでの Write/Edit 0 バイト生成修正

---

## v2.1.179 (2026-06-16)

- バグ修正・信頼性改善のみ（mid-stream 切断時の部分レスポンス保持、WSL2 のマウスホイールスクロール修正等）

---

## v2.1.178 (2026-06-15)

- **agent teams 刷新: `TeamCreate` / `TeamDelete` ツールを削除**: `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` 設定下では全セッションが暗黙の 1 チームを持つように。Agent ツールの `name` パラメータで直接チームメイトを spawn（セットアップ手順不要）。`team_name` パラメータは受理されるが無視される
- **`Tool(param:value)` パーミッションルール構文追加**: ツールの入力パラメータにマッチ（`*` ワイルドカード対応）。例: `Agent(model:opus)` で Opus サブエージェントをブロック
- **ネストされた `.claude/skills` ディレクトリのロード対応**: 配下ファイルの作業時にロードされ、名前衝突時は `<dir>:<name>` として両方利用可能
- **ネストされた `.claude/` の優先順位**: agent / workflow / output-style は名前衝突時に作業ディレクトリに最も近いものが優先
- **auto mode がサブエージェント spawn を起動前に classifier で評価**: サブエージェントがレビューなしでブロック対象アクションを要求できるギャップを閉鎖
- workflow プロンプトキーワードは「run a workflow」等の明示的フレーズのみでトリガーするよう変更

---

## v2.1.176 (2026-06-12)

- **セッションタイトルが会話の言語で生成されるように**（`language` 設定で特定言語に固定可）
- **`footerLinksRegexes` 設定追加**: フッター行に正規表現マッチのリンクバッジを表示（user / managed settings で設定）
- **`availableModels` 強制の強化**: `ANTHROPIC_DEFAULT_*_MODEL` 環境変数経由でブロック済みモデルにリダイレクト不可に。`/fast` も allowlist 外モデルへの切替を拒否
- Bedrock: `awsCredentialExport` の認証情報を固定 1 時間ではなく `Expiration` までキャッシュ
- hook `if` 条件の Read/Edit/Write パスパターン（`Edit(src/**)`、`Read(.env)` 等）が正しくマッチするよう修正

---

## v2.1.175 (2026-06-12)

- **`enforceAvailableModels` managed setting 追加**: 有効時、`availableModels` allowlist が Default モデルも制約（不許可モデルに解決される Default は最初の許可モデルへフォールバック）。user / project 設定で managed の `availableModels` リストを広げることも不可に

---

## v2.1.174 (2026-06-12)

- **`wheelScrollAccelerationEnabled` 設定追加**: fullscreen のマウスホイールスクロール加速を無効化可能
- `/model` ピッカーが Default の解決先モデルファミリを独立行で表示するよう修正
- [VSCode] `/usage` に使用量アトリビューション追加: cache miss、long context、サブエージェント、skill/agent/plugin/MCP 別の直近 24h/7d 内訳

---

## v2.1.173 (2026-06-11)

- バグ修正のみ（Fable 5 のモデル名 `[1m]` サフィックス正規化 — Fable 5 は 1M コンテキストが標準のため自動除去 — 等）

---

## v2.1.172 (2026-06-10)

- **サブエージェントのネスト対応**: サブエージェントが自身のサブエージェントを spawn 可能に（最大 5 階層）
- **Bedrock が `~/.aws` 設定ファイルから AWS リージョンを読むように**: `AWS_REGION` 未設定時。AWS SDK と同じ優先順位で、`/status` にリージョンの出所を表示
- **`/plugin` のマーケットプレイス閲覧に検索バー追加**
- 1M コンテキスト使用中にクレジット切れでセッションが恒久スタックする問題を修正（標準コンテキスト上限まで自動コンパクト）
- `availableModels` 制限のサブエージェントモデルオーバーライド / dispatch ピッカー / advisor への適用漏れを修正
- `WebFetch(domain:*.example.com)` ワイルドカードがサブドメインにマッチしない問題、途中ワイルドカードのファイル権限ルール拒否を修正
- 長い会話・並列サブエージェント時のパフォーマンスとアイドル CPU 使用率を改善

---

## v2.1.170 (2026-06-09)

- **Claude Fable 5 導入**: Mythos クラスのモデルを一般利用向けに安全化したもので、一般提供されたモデルとして過去最高の能力。v2.1.170 以降で利用可能
- VS Code 統合ターミナル等（Claude Code 環境変数を継承したシェル）からの起動でトランスクリプトが保存されず `--resume` に出ない問題を修正

---

## v2.1.169 (2026-06-08)

- **`--safe-mode` フラグ / `CLAUDE_CODE_SAFE_MODE` 追加**: 全カスタマイズ（CLAUDE.md、plugins、skills、hooks、MCP サーバー）を無効化して起動。トラブルシューティング用
- **`/cd` コマンド追加**: プロンプトキャッシュを壊さずにセッションの作業ディレクトリを移動
- **`disableBundledSkills` 設定 / `CLAUDE_CODE_DISABLE_BUNDLED_SKILLS` 追加**: バンドルスキル・ワークフロー・組み込みスラッシュコマンドをモデルから隠す
- **Self-hosted runner: `post-session` ライフサイクル hook 追加**: セッション終了後・ワークスペース削除前に実行（未コミット作業のスナップショットやログエクスポート用）。子プロセスの SIGTERM→SIGKILL 猶予も設定可能に（デフォルト 5 秒）
- **セキュリティ: 未信頼プロジェクト設定が信頼確認なしに OTEL クライアント証明書パスを設定できる問題を修正**
- enterprise managed MCP ポリシー（`allowedMcpServers`/`deniedMcpServers`）の強制漏れ（reconnect / IDE 設定 / インストール直後の `--mcp-config` 等）を修正
- `claude agents --json` に `--all` オプションと `id` / `state` フィールド追加、「CLAUDE.md is too long」警告閾値がモデルのコンテキストウィンドウに応じてスケール

---

## v2.1.168 (2026-06-06)

- バグ修正・信頼性改善のみ（公式 changelog 記載）。ユーザー向け新機能なし

---

## v2.1.167 (2026-06-06)

- バグ修正・信頼性改善のみ（公式 changelog 記載）。ユーザー向け新機能なし

---

## v2.1.166 (2026-06-06)

- **`fallbackModel` 設定の追加**: プライマリモデルが overloaded / unavailable のときに順番に試行する fallback モデルを最大 3 つまで設定可能。`--fallback-model` フラグもインタラクティブセッションに適用されるようになった
- **deny ルールのツール名位置で glob パターンをサポート**: `permissions.deny` のツール名位置で `"*"` 等の glob 指定が可能（`"*"` は全ツールを deny）。allow ルール側は MCP 以外の glob を拒否、deny ルール内の未知ツール名は起動時に警告
- **クロスセッション `SendMessage` のセキュリティ強化**: 他の Claude セッションから `SendMessage` で中継されたメッセージはユーザー権限を持たないものとして扱われる。受信側は中継経由の権限リクエストを拒否し、auto mode は該当をブロック
- **`MAX_THINKING_TOKENS=0` / `--thinking disabled` / per-model thinking トグルが thinking 既定モデルを無効化**: Claude API 経由でデフォルト thinking のモデルでも上記指定で thinking を無効化可能に（3P プロバイダの挙動は変更なし）
- **fallback モデルでのターン自動再試行**: API が予期せぬ非リトライエラーを返した場合、ターンを fallback モデルで一度だけ自動再試行。auth / rate-limit / request-size / transport エラーは即時返却
- **`claude update` のターゲットバージョン事前告知**: ダウンロード開始前に更新先バージョンを表示。サイレント実行が解消
- **`claude agents`: URL によるセッションフィルタ**: 一覧で URL を入力すると、最初のプロンプトにその URL を含むセッションに絞り込み
- **画像処理エラー修正**: 処理不能な画像を含むセッションでの「image could not be processed」連続エラーと余分なトークン消費を修正
- **起動時 worker registration 中断時のリモートセッション復旧**: バックエンド一時切断中に worker registration が失敗するとリモートセッションが永久に詰まる問題を修正
- **JetBrains IDE ターミナル (2026.1+) のチラつき解消**: synchronized output を有効化（IntelliJ / PyCharm / WebStorm 等）
- **Kitty keyboard protocol 上での Shift+非 ASCII キー修正**: WezTerm / Ghostty / kitty で `Shift+ä → Ä` 等が drop される問題を修正
- **Windows PowerShell コマンド検証のハング修正**: 子プロセスが出力パイプを保持したまま親プロセスが kill されると検証が時間予算を超えてハングする問題を修正
- **macOS の orphan `claude --bg-pty-host` プロセス修正**: デーモン死亡時に 100% CPU で回り続ける問題を修正
- **音声モード `/login` 修正**: `/voice` トグル後に stale な auth check を `/login` 無しでクリア
- **Managed settings の堅牢化**: invalid なエントリ一つで残りの valid policy 全てが silently 無効化される問題を修正
- **`allowedMcpServers` / `deniedMcpServers` の `${VAR}` 参照修正**: 述語に変数参照を使うとマッチしない問題を修正
- **`claude agents` worktree 再オープン修正**: git worktree に入ったバックグラウンドエージェントセッションが "No conversation found" でクラッシュループする問題を修正
- **Ctrl+O トランスクリプトでの thinking 二重描画修正**
- **`/doctor` のリモートセッション内表示修正**: リモートセッション内で「Not inside a remote session」のような矛盾チェックが表示される問題を修正
- **`claude agents` dispatch/reply 入力のマルチライン修正**: 複数行プロンプト入力時にカーソルが一行目末尾に貼り付く問題を修正
- **Unicode 非対応端末でのタスク一覧表示修正**

---

## v2.1.165 (2026-06-05)

- バグ修正・信頼性改善のみ（公式 changelog 記載）。ユーザー向け新機能なし

---

## v2.1.163 (2026-06-04)

- **`requiredMinimumVersion` / `requiredMaximumVersion` managed setting 追加**: Claude Code のバージョンが許容範囲外なら起動を拒否し、承認済みバージョンへ案内する。Managed Policy でのバージョン pin が可能に
- **`/plugin list` コマンド追加**: インストール済みプラグイン一覧を表示。`--enabled` / `--disabled` フィルタ対応
- **`/btw` に「c でコピー」ショートカット追加**: 生 Markdown 回答をクリップボードへコピーし、書式を保ったまま貼り付け可能
- **Hooks: `Stop` / `SubagentStop` で `hookSpecificOutput.additionalContext` をサポート**: Claude にフィードバックを返してターンを継続させられる。hook エラー扱いではない通常応答として返るように
- **Skills: `\$` エスケープ構文**: コマンド本文中で数字の前にリテラル `$` を書く場合の新エスケープ
- **`--resume` 時の stdio MCP サーバーへの `CLAUDE_CODE_SESSION_ID` 共有**: hooks / Bash と同じ session ID を `--resume` でも stdio MCP サーバーに渡すように（v2.1.154 で導入されたサブプロセス環境変数が `--resume` パスでも一貫して渡る）
- **Background agent の version 更新挙動改善**: バックグラウンドエージェントセッションが新バージョンへバックグラウンド更新するようになり、Claude Code 更新後にセッションを開いてもコールド再起動を待たされない
- **`/` メニューの説明文整理**: 組み込みコマンド・スキルの説明をより明確化
- **`claude agents` のディレクトリ継承**: state-grouped view から dispatch するとエージェントビューを開いたディレクトリでセッションを開始する
- **サブスクリプション切替の案内位置変更**: トースト通知から起動アナウンス枠に移動
- **`claude -p` ハング修正**: バックグラウンドで起動したコマンドが終了しない場合に `claude -p` が最終結果後にハングする問題を修正（stdin クローズ後 5 秒でバックグラウンドシェルを停止）
- **`claude -p` の Bedrock/Vertex/Foundry 認証修正**: `CI=true` で Anthropic API キー未設定の場合に「ANTHROPIC_API_KEY required」で失敗する問題を修正
- **`$TMPDIR` 上書き範囲修正**: v2.1.154 のリグレッションで全コマンドが `/tmp/claude-{uid}` に上書きされていた問題を修正（サンドボックスコマンドのみに限定）。Bazel / EDR 保護 Go 環境での Bash 失敗が解消
- **Windows OneDrive / 読み取り専用属性での session-env 修正**: Windows でセッション環境ディレクトリが read-only 属性 or OneDrive 配下にあると「EEXIST: file already exists」で Bash が失敗する問題を修正
- **組織 managed 権限ルールの初期セッション修正**: fresh config ディレクトリで起動中に managed settings 取得が完了すると、組織 managed 権限ルールが全セッションに適用されない問題を修正
- **`claude agents` バックグラウンドタスク継続性**: 再アタッチ時にバックグラウンドタスクが失われる問題を修正
- **`claude agents` 終了時のターミナル整列修正**: Esc でエージェントビューを抜けた際の表示崩れと数秒のハングを修正
- **デスクトップアプリ Stop ボタン修正**: バックグラウンドタスクチップで Stop を押した際、プロセスが既に消えていてもチップが残る問題を修正
- **ペースト直後のキー応答不能修正**: ペースト終端マーカーがターミナルでドロップされるとキー入力が永久に止まる問題を修正
- **Hook `if: "Bash(...)"` 条件の改善**: `$()` や `$VAR` を含む全 Bash コマンドで誤発火していた問題を修正。サブシェル/バッククォート内のコマンドにもマッチするように
- **`Read(~/...)` deny ルールの Bash 連携修正**: ホームディレクトリパスの deny ルール（例 `Read(~/Desktop/**)`）が `$HOME` 経由で参照する Bash コマンドをブロックしない問題を修正
- **トランスクリプトの「(no content)」削除**: `/mcp` / `/plugins` 等のパネル閉じた後に残る空行を除去

---

## v2.1.162 (2026-06-03)

- **`claude agents --json` に `waitingFor` フィールド追加**: 待機中セッションが何を待っているかを構造化出力に含める
- **ネイティブビルドでの Grep/Glob 提供**: `--tools` で明示的に列挙された場合、ネイティブ build (embedded search) でも Grep / Glob を提供
- **`/effort` 永続化確認**: 選択したレベルが新規セッションのデフォルトとして保存される旨を確認表示
- **スラッシュコマンドのオートコンプリート挙動変更**: 補完候補は即実行せずプロンプトに挿入。Enter で実行
- **Remote Control 表示形式変更**: 起動時メッセージではなく永続フッターピルとして表示
- **`Windsurf` → `Devin Desktop` リネーム**: CLI 全体で名称統一
- **起動時の出力削減**: 通知をグループ化、セッション情報を圧縮表示。「Claude in Chrome enabled」「marketplace installed」起動メッセージを削除
- **Launch-prompt 警告の挙動変更**: 入力欄下部に対応されるまでピン留め
- **失敗ターン表示**: 複数行エラーブロックではなくコンパクトな警告表示
- **`claude update` の起動検証強化**: バックグラウンドサービス開始フローを改善
- **セキュリティ**: `WebFetch` パーミッションルールが事前承認ドメイン (preapproved domains) に対して適用されない問題を修正。明示的ルールが事前承認に優先するように
- **セキュリティ**: Windows でバックスラッシュ / 大文字小文字違いを含むパーミッションルールがマッチしない問題を修正。`Read` deny ルールが Glob/Grep からも該当ファイルを隠すように
- **割り込み修正**: ターン開始時の Esc 割り込みが `stream-json` / SDK セッションで silently drop される問題を修正
- **API エラー修正**: 切り詰め境界付近の絵文字を含む classifier クエリで `no low surrogate` API 400 エラーを修正
- **MCP timeout 修正**: 1000ms 未満の MCP `timeout` が 1 秒の watchdog に floor される問題を修正（無視して env/default にフォールバック）
- **LSP `workspaceSymbol` 修正**: 結果が空になる問題を修正。`query` パラメータを受け付けるように
- **`claude agents` 表示修正**: 60〜120 columns でステータステキストが切られる問題を修正（フル幅利用）。40 columns でセッション名が切られる問題を修正。Ctrl+V 画像ペーストが反応しない問題を修正
- **バックグラウンドセッション修正**: サービス起動失敗時に会話を無音で失う問題を修正。エージェントビューで失敗した返信を queue するように修正。深い `CLAUDE_CODE_TMPDIR` でクロスセッション `SendMessage` が壊れる問題を修正。実行中のバックグラウンドセッションを開く際の 5 秒 stall を修正

---

## v2.1.161 (2026-06-02)

- **`OTEL_RESOURCE_ATTRIBUTES` をメトリクスのラベル化**: `OTEL_RESOURCE_ATTRIBUTES` で渡した属性（team, repo 等）をメトリクスデータポイントのラベルとして添付。Team / Repo 別カスタムディメンションでのスライス分析が可能
- **`claude agents` ビュー改善**: 行表示で `done/total`（fan-out された作業の進捗）を詳細より前に表示。peek は最長実行中の項目を表示
- **`/mcp` で未使用 connector 折りたたみ**: 未使用 claude.ai connectors を「Show unused connectors」の下に折りたたみ、表示を整理
- **並列ツール実行の独立化**: 同一バッチ内の Bash コマンドが失敗しても他の並列ツール呼び出しがキャンセルされず、それぞれ独立して結果を返すように
- **Linux fullscreen クリップボード強化**: `wl-copy` / `xclip` / `xsel` が利用可能なら使用。クリップボードと PRIMARY selection の両方にコピーし、ミドルクリック貼り付けに対応。「hold `{key}` for native selection」ヒントをターミナル別に正しく表示
- **アクセシビリティ「Reduce motion」遵守**: `/effort` ダイアログ、ワークフロー アニメーション、プロンプトキーワード shimmer がいずれも「Reduce motion」設定を尊重するよう修正
- **セキュリティ**: `claude mcp list` / `get` / `add` がシークレットを出力する問題を修正 — `${VAR}` 参照は展開せず、認証ヘッダーや URL 中のシークレットを redact
- **Managed settings 修正**: `forceLoginOrgUUID` / `forceLoginMethod` が組織 pin と並んで Bedrock / Vertex / Foundry / Mantle のサードパーティプロバイダセッションをブロックしていた問題（v2.1.146 のリグレッション）を修正
- **`/usage-credits` 修正**: Team / Enterprise admin に対して再ログインを開始する代わりに、組織 usage settings ページへ案内するように
- **`/autofix-pr` worktree 対応**: git worktree 内で「cannot run on default branch」が誤報告される問題を修正
- **`--resume` ピッカー修正**: カレントディレクトリが git worktree でない場合にセッションが表示されなかった問題を修正
- **Workflow worktree 隔離修正**: `isolation: "worktree"` 指定の Workflow エージェントが、バックグラウンドセッションで worktree ファイルの編集をブロックされていた問題を修正
- **バックグラウンドセッション**: デーモン環境のモデルではなく `settings.json` のモデルを使うように修正。`.claude/worktrees/` 配下の 30 日保持スイープで残るオーファン worktree を修正。`--output-format text` / `json` 利用時に `claude -p` の stdout がサブエージェント出力で汚染される問題を修正
- **Windows hooks 修正**: `/usr/bin/bash script.sh` のように bash を明示する Windows hooks が「command not found」で失敗する問題を修正
- **OpenTelemetry 修正**: テレメトリ初期化前の `user_prompt` / `api_request` / `tool_result` / `tool_decision` ログイベントが silently drop される問題を修正
- **パフォーマンス**: ターミナルレンダリングのレイアウトエンジン JIT プロファイル安定化、大きなファイル書き込み時の描画性能改善
- **VS Code 統合**: garbled glyph 対策としてターミナル GPU acceleration 無効化のヒントを追加

---

## v2.1.160 (2026-06-02)

- **シェル起動ファイル書き込み時のセキュリティプロンプト追加**: `.zshenv` / `.zlogin` / `.bash_login` および `~/.config/git/` への書き込み前に確認を求める
- **`acceptEdits` モードのビルドツール設定ファイル保護拡張**: コード実行を許可しうる設定ファイル (`.npmrc`, `.yarnrc*`, `bunfig.toml`, `.bazelrc`, `.pre-commit-config.yaml`, `.devcontainer/` 等) への書き込み前にプロンプト
- **Dynamic workflow トリガーキーワード変更**: `workflow` → `ultracode` にリネーム。`/config` の Workflow keyword trigger 設定も `ultracode` ベースに
- **`CLAUDE_CODE_OPUS_4_6_FAST_MODE_OVERRIDE` 環境変数を削除**: no-op 化（v2.1.154 で非推奨化済み）。Opus 4.6 で fast mode を使うには `/model claude-opus-4-6[1m]` → `/fast on`
- **Edit の read-before-edit 制約を緩和**: 単一ファイルに対する `grep` / `egrep` / `fgrep` コマンドが read 済みとみなされ、別途 `Read` が不要に
- **WSL クリップボード修正**: copy-on-select が Windows クリップボードへ書き込まれない問題を修正（OSC 52 ではなく PowerShell interop を使用）
- **`claude agents` セッション復元修正**: 完了済みセッションの復元時にチャット履歴が失われ元プロンプトが再実行される問題を修正
- **バックグラウンドセッション再アタッチ修正**: 夜間 retire 後の再アタッチで会話が失われる問題を修正
- バックグラウンドデーモン、agents 一覧、ターミナル応答性の各種安定化修正

---

## v2.1.159 (2026-05-31)

- 内部インフラ改善のみ（ユーザー向け変更なし）

---

## v2.1.158 (2026-05-30)

- **Auto mode が Bedrock / Vertex / Foundry 対応**: Opus 4.7 / 4.8 で `CLAUDE_CODE_ENABLE_AUTO_MODE=1` を設定して opt-in

---

## v2.1.157 (2026-05-29)

- **`.claude/skills/` 配下のプラグイン自動ロード**: マーケットプレース不要で `.claude/skills` 内プラグインを自動認識
- **`claude plugin init <name>`**: `.claude/skills` 配下に新規プラグインの雛形を生成
- **`/plugin` 引数の autocomplete 強化**: サブコマンド、インストール済みプラグイン名、既知マーケットプレース上のプラグインを補完
- **`claude agents` の `agent` 設定参照**: `settings.json` の `agent` フィールドが dispatched セッションで尊重される。`--agent <name>` で上書き可能
- **`EnterWorktree` で Claude 管理 worktree 間を切替**: セッション途中で別の管理 worktree に切り替え可能
- **`tool_decision` テレメトリ拡張**: `OTEL_LOG_TOOL_DETAILS=1` で `tool_parameters`（bash コマンド、MCP/skill 名等）を含める
- **Claude 管理 worktree のロック解除**: エージェント終了時に worktree をアンロックし、`git worktree remove`/`prune` でクリーンアップ可能に
- **Workflow キーワードトリガー設定**: `/config` から「Workflow keyword trigger」を OFF にすると、プロンプト中の "workflow" がワークフロー要求を発動しなくなる
- **Backspace でワークフロー要求を解除**: トリガーキーワード直後の Backspace で文字削除ではなくワークフロー要求を解除（`alt+w` と同等）
- **`/terminal-setup` で VS Code/Cursor/Windsurf の GPU acceleration 無効化**: ターミナル garbled text を防止
- **`claude agents` の slash command autocomplete が substring 一致**: 部分一致でマッチ
- **長尺・再開会話のレンダリング性能改善**: 冗長な再計算を排除
- **Feature of the Week 通知**: クレジット請求ステータスをプロンプト上の行ではなく status area の通知として表示
- **起動バナーの整理**: sandbox banner と `/ide for …` ヒントを除去（sandbox 状態は `/status` とブロック時に確認可能）
- 多数のバグ修正: 画像処理クラッシュ、`claude agents` のセッションリタイヤ/ESC/Tmuxクリップボード、`--resume` でのバックグラウンドサブエージェント表示、`--worktree` での canonical root 復帰、`/model` ピッカーの "Newer version" 誤表示、fullscreen での markdown 文字残留、managed-settings ダイアログ承認後フリーズ、WSL 画像貼り付け、VS Code/Cursor/Windsurf 統合ターミナルでの右クリック paste 重複、background session の日時通知、サブエージェントのバックグラウンドシェルリーク、起動時の sandbox network 権限プロンプト等

---

## v2.1.156 (2026-05-29)

- **Opus 4.8 の thinking blocks 修正**: thinking block 改変による API エラーを修正

> v2.1.155 は欠番（公式 changelog で v2.1.154 から v2.1.156 へ）

---

## v2.1.154 (2026-05-28)

- **Opus 4.8 リリース**: モデルID `claude-opus-4-8`。デフォルトで high effort。最難タスク向けは `/effort xhigh`
- **Dynamic workflows**: 「ワークフローを作って」と依頼すると、バックグラウンドで数十〜数百のエージェントを跨いだ作業をオーケストレーション。`/workflows` で実行状況を表示
- **Opus 4.8 の Fast mode が大幅値下げ**: 標準レートの2倍で2.5倍の速度
- **Lean system prompt がデフォルト化**: Haiku、Sonnet、Opus 4.7以前を除く全モデルでデフォルト
- **多肢選択プロンプトの濫用抑制**: 既にコンテキストで判断可能な場面では選択肢を出さず、本当に判断できないときだけ表示
- **`/simplify` の挙動変更**: 旧来の `/code-review --fix`（バグハンティング含むレビュー）ではなく、クリーンアップ専用レビュー（reuse / simplification / efficiency / altitude）を実行して fix を適用
- **`/effort` スライダのラベル変更**: 「Speed」/「Intelligence」→「Faster」/「Smarter」
- **`claude agents` でバックグラウンドシェルセッション**: `! <command>` で起動・アタッチ・デタッチ可能。`claude --bg --exec '<command>'` でも同等
- **`claude agents` の `/logout` 修正**: バックグラウンドセッション送信ではなく実際にサインアウト
- **`←←` で agents view を開く動作の拡張**: Bedrock / Vertex / Foundry / テレメトリ無効化環境でも動作
- **Claude in Chrome: ブラウザ選択**: `/chrome` → "Select browser…" または複数ブラウザ接続時のチャット内選択でブラウザを指定可能
- **プラグインの `defaultEnabled: false`**: `plugin.json` またはマーケットプレースエントリで宣言可能。`/plugin` または `claude plugin enable` で有効化。有効化済みプラグインの依存関係は引き続き自動有効化
- **`/plugin` Discover タブのディレクトリ別レコメンド**: 現在のディレクトリにマッチするレレバンスシグナルを持つプラグインを "suggested for this directory" 注釈付きでピン留め
- **ストリーミングツール実行が常時有効化**: テレメトリ無効環境や Bedrock / Vertex / Foundry でも有効（旧フィーチャーフラグ廃止）
- **Stdio MCP サーバーサブプロセスに `CLAUDE_CODE_SESSION_ID` と `CLAUDECODE=1` を渡す**
- **`claude mcp list` / `get` で `⏸ Pending approval` 表示**: パイプ出力時に未承認 `.mcp.json` サーバーを自動承認・接続せず保留状態として表示
- **`/remote-control` の disconnect 補完**: Remote Control 有効時に "Disconnect Remote Control" を補完表示
- **`/claude-api` スキルが Opus 4.8 対応 + 4.7 → 4.8 移行ガイド追加**
- **非推奨**: `CLAUDE_CODE_OPUS_4_6_FAST_MODE_OVERRIDE` 環境変数（2026-06-01 削除予定）。Opus 4.6 で fast mode を使うには `/model claude-opus-4-6[1m]` の後に `/fast on`
- **Auto mode 分類器の改善**: データ流出（特にリポジトリ全体のバルク転送）検知強化
- セキュリティ修正: `HOME` に末尾スラッシュがある場合の `rm -rf $HOME` 危険パスブロック漏れ、サンドボックス内外で `$TMPDIR` が別ディレクトリに解決される問題
- 各種修正: `claude agents` ハイライト行可読性、background-agent 完了通知での1Mコンテキストモデルにおける "out of context" 早期発動、background-session 分類器の `/command` 起動時ゴール喪失、Claude Code 更新後のピン留め background session 毎分再生成、background session の "blocked"/"running"/"working" stuck、background subagent の worktree-isolation 迂回、macOS daemon 終了後の `claude --bg-pty-host` プロセス 100% CPU、option dialog のディバイダ下選択肢への数字キーショートカット不動作、`worktree.baseRef: "head"` がワークツリー内 HEAD ではなくメインチェックアウト HEAD に解決される問題、ターミナル幅と一致する行末以降の折り返し先頭スペース、VS Code でのターミナルレンダリング破損、plan ファイル名に `[Image #N]` / `[Pasted text #N]` プレースホルダ混入、短いANSIカラー行への幻の "ctrl+o to expand" ヒント、`allowedMcpServers` / `deniedMcpServers` の1件無効化で managed-settings ポリシー全廃棄、`CLAUDE_CODE_ALWAYS_ENABLE_EFFORT` 設定モデル非対応時の API 400、Windows `claude.exe` 使用中の更新失敗エラーメッセージ、shortcuts help panel の stale "& for background" ヒント、VSCode Auto mode と bypass-permissions、task panel の余分な "main" 行、`/mcp` tools 一覧のレンダリング、`/model` ピッカーの API（pay-as-you-go）ユーザー fast mode pricing 表示、Auto mode の safety classifier 出力トークン枯渇時の誤ブロック

---

## v2.1.153 (2026-05-28)

- **`skipLfs` プラグインマーケットプレースオプション**: `github`/`git` ソースに `skipLfs: true` を指定すると Git LFS ダウンロードをスキップ可能
- **npm global install 自動更新の警告**: 自動更新できない環境で1回限りの通知を表示
- **ステータスラインに `COLUMNS` / `LINES` 環境変数**: status line スクリプトがターミナルの幅・行数を環境変数経由で参照可能
- **`claude agents` 補完にネイティブスラッシュコマンドとバンドルスキルを含める**: 補完候補が拡張
- **`claude agents` の PR カラム表示形式**: `PR #N` または `N PRs` で表示
- **`claude doctor` が最終アップデート試行結果を表示**: 自動更新の成否がdoctor出力に含まれる
- **MCP サーバー/コネクタの認証通知を統合**: 「認証が必要」通知を1本化
- **macOS バックグラウンドエージェントが "Claude Code" として Privacy & Security に表示**
- 各種修正: MCP サーバー関連、API gateway 認証情報処理、プラグイン MCP サーバー、UI/UX 細部

---

## v2.1.152 (2026-05-27)

- **`/code-review --fix`**: レビュー結果（再利用・簡素化・効率改善）をワーキングツリーに直接適用する `--fix` フラグ追加。旧 `/simplify` は `/code-review --fix` を呼び出すエイリアスに復活
- **`disallowed-tools` フロントマター**: スキル・スラッシュコマンドのフロントマターで指定したツールをスキル有効中の間モデルから取り除ける
- **`/reload-skills` コマンド追加**: セッションを再起動せずにスキルディレクトリを再スキャン
- **`SessionStart` フックが `reloadSkills: true` を返却可能**: フックでインストールしたスキルを同一セッション内で利用可能に
- **`SessionStart` フックがセッションタイトルを設定可能**: `hookSpecificOutput.sessionTitle` で起動・再開時にタイトルを指定
- **`MessageDisplay` フックイベント追加**: アシスタントメッセージ表示時にテキストを変換または非表示にできる
- **`pluginSuggestionMarketplaces` managed setting 追加**: 管理者がコンテキストアウェア tips 経由で suggest 対象とする組織マーケットプレースを allowlist 化
- **`claude plugin marketplace remove` に `--scope user|project|local`**: `marketplace add` / `install` / `uninstall` と対称化
- **`--fallback-model` の自動切替**: プライマリモデルが見つからない場合、リクエスト毎に失敗させるのではなく、設定済み `--fallback-model` でセッション残りを継続
- **Auto mode の opt-in 不要化**: 同意ダイアログなしで Auto mode が利用可能に
- **Vim mode の `/` NORMAL モード**: bash/zsh vi-mode と同様に逆方向履歴検索（Ctrl+R 相当）を開く
- **`/usage` 内訳の large session files 対応**: ストリーム読み込みでメモリ使用量はフラットを維持しつつ大規模セッションファイルも内訳に含める
- **OpenTelemetry: `app.entrypoint` 属性**: セッションエントリポイントをメトリクス属性として記録（`OTEL_METRICS_INCLUDE_ENTRYPOINT=true` で opt-in）
- **Thinking summaries 改善**: 折り畳みグループで最低3秒表示、markdown レンダリング、10行で打ち切り（`Ctrl+O` で完全表示）
- **Fullscreen の "Thinking for Ns" インジケータ**: thinking 中ライブで秒数カウントアップ、途中中断時も値を保持
- **Workflow tool のインライン進捗表示簡素化**: ライブエージェント数はプロンプト下の永続 workflow status 行のみに表示
- **post-response timer**: バックグラウンドエージェント/ワークフロー実行中は "Waiting for N background agents/workflows to finish" を表示、結果処理後に累積時間をレポート
- 各種修正: 長時間セッションでのターミナルスタイル劣化（renderer style プール再利用）、condensed startup mode で sandbox-enabled warning 不表示、loading spinner の "still thinking"/"almost done thinking" 誤表示、focus mode の "N messages hidden" 誤カウント、展開ツール結果内のリンクをクリックすると展開がクローズ、markdown table セル枠線のインラインコード色継承、プラグイン MCP サーバーの環境変数違いでの誤 dedup、stale `enabledPlugins` での `/doctor` 誤レポート、Claude Code Remote セッション + egress proxy 環境での remote MCP 接続失敗、effort 変更確認ダイアログの誤発火、`--bare`/attachments disabled での Agent ツール description、`claude agents` の background worker クラッシュ、`cache_creation_input_tokens` の 0 報告問題、PushNotification の "Mobile push not sent (Remote Control inactive)" 誤レポート、モデル/login 切替後の stale thinking-block signature でセッションが固まる問題、等

> v2.1.151 は欠番（公式 changelog で v2.1.152 が直接続く）

---

## v2.1.150 (2026-05-23)

- 内部インフラ改善のみ（ユーザー向け変更なし）

---

## v2.1.149 (2026-05-22)

- **`/usage` カテゴリ別内訳**: 制限使用量を駆動している要因（skills / subagents / plugins / MCPサーバー単位のコスト）を内訳表示
- **`/diff` 詳細ビューのキーボードスクロール**: 矢印キー / `j` / `k` / `PgUp` / `PgDn` / `Space` / `Home` / `End` で詳細ビューをスクロール可能
- **Markdown 出力で GFM タスクリストのチェックボックスをレンダリング**: `- [ ] todo` / `- [x] done` をプレーン箇条書きではなくチェックボックスとして描画
- **Enterprise: `allowAllClaudeAiMcps` managed setting 追加**: `managed-mcp.json` に並んで claude.ai クラウド MCP コネクタを一括ロード
- **`/feedback` レポート改善**: コンテキスト圧縮以前の会話も含めるようになり、長時間セッション序盤に発生した問題のトリアージが容易に
- **セキュリティ修正（PowerShell 権限バイパス）**: ビルトイン `cd` 関数（`cd..`, `cd\`, `cd~`, `X:`）が作業ディレクトリを検出されずに変更し、後続コマンドがワークスペース外を読めていた問題を修正
- **セキュリティ修正（sandbox 書き込み許可リスト）**: git worktree でメインリポルート全体が書き込み許可になっていた問題を修正（共有 `.git` ディレクトリのみ許可、`hooks/` と `config` は拒否）
- **PowerShell の prefix/wildcard ルール修正**: `PowerShell(dotnet.exe build *)` 等のルールがネイティブ実行可能ファイルやスクリプトを事前承認しなかった問題
- **PowerShell 権限解析の `cd`/`pushd`/`popd` 追跡修正**: パーサが `PWD`/`OLDPWD`/`DIRSTACK` の古い変数追跡値を信用していた問題
- **`find` の macOS vnode テーブル枯渇修正**: Bash ツールで大規模ディレクトリツリーに `find` を実行するとシステムの file/vnode テーブルを使い切ってホストごとクラッシュする問題
- **managed-settings 承認ダイアログ修正**: 起動時に承認した直後にターミナルがフリーズする問題
- **`/ultraplan` とリモートセッション作成修正**: 作業ツリーに実質的な変更がない場合の `Could not capture uncommitted changes` 失敗
- **`otelHeadersHelper` 修正**: スクリプトパスに空白が含まれる場合にサイレント失敗していた問題。ヘルパー失敗は `/doctor` とデバッグログに報告されるようになった
- 各種 UI/UX 修正（thinking スピナーの色遷移、Ctrl+O トランスクリプトのテイリング、`/config` 退出サマリーの誤検知、`/insights` のキャッシュ欠損クラッシュ、リコールしたプロンプト編集の喪失、`/effort` 適用レベル表示、引数ヒントの末尾クリッピング、貼り付けテキストのプレースホルダ化、Remote Control セッション名同期、Jump to bottom ピル等）

---

## v2.1.148 (2026-05-22)

- **Bash ツール exit code 127 リグレッション修正**: v2.1.147 で導入されたリグレッションにより、一部ユーザーで全コマンドが exit code 127 を返す問題

---

## v2.1.147 (2026-05-21)

- **`/simplify` → `/code-review` にリネーム**: オプションの effort level 引数を受け付ける（例: `/code-review high`）。バンドルスキルの命名を「コード品質レビュー＋修正」という実態に合わせた。既存の `/simplify` 呼び出し箇所は移行が必要
- **Auto mode が `AskUserQuestion` を不要に抑制しなくなった**: ユーザーまたはスキルが明示的に依拠する場合は質問を発火させる
- **MCP リスト系のページネーション修正**: `resources/list` / `resources/templates/list` / `prompts/list` がページ 1 以降の項目を取りこぼしていた問題
- **`/background` の入力判定修正**: タイプ済み入力がスキルまたはカスタムスラッシュコマンドのみだったセッションを拒否していた問題
- **バックグラウンドセッションの権限再プロンプト修正**: 「もう聞かない」で許可済みのツール権限が再プロンプトされる問題
- **`forceLoginOrgUUID` / `forceLoginMethod` managed-settings の強制適用修正**: third-party-provider セッション・API キーセッションに対して enforcement されていなかった
- **`CLAUDE_CODE_SUBAGENT_MODEL` の子プロセス継承修正**: multi-agent セッションで子プロセスに転送されていなかった
- **Windows PowerShell ツール修正**: `pwsh` を winget / Microsoft Store 経由で導入した場合に "command line is invalid" で失敗していた問題（v2.1.124 のリグレッション）
- **Windows: バックグラウンドジョブ worktree 削除で NTFS junction を本リポに follow しない**
- **`/theme` の Esc 対応**: カラーエディタと「New custom theme」ダイアログが Esc に反応しない問題
- **Agent SDK 経由のストリーミング終端で uncaught exception 修正**
- **GNOME Terminal の右クリック / ミドルクリック貼り付け修正**
- **Windows Terminal でバックグラウンドセッション attach 中のフルスクリーン strobing 修正**
- **auto-updater 改善**: ネイティブバージョン確認・ダウンロードが即時失敗ではなく一過性ネットワーク障害をリトライ。更新失敗時もステータスラインに現バージョンを表示
- **大規模ファイル編集の diff 描画性能向上**

---

## v2.1.145 (2026-05-19)

- **`claude agents --json` 追加**: ライブセッション一覧を JSON で出力。tmux-resurrect / ステータスバー / セッションピッカー等の自動化向け
- **OTEL: `agent_id` / `parent_agent_id` 属性追加**: `claude_code.tool` スパンにエージェント識別子を付加。バックグラウンドサブエージェントスパンが dispatch 元の Agent ツールスパン配下にネストするようトレース親子関係を修正
- **ステータスライン JSON 入力に GitHub repo/PR 情報**: 検出時に GitHub リポジトリと PR 情報を含めて渡す
- **`/plugin` Discover/Browse 画面の事前プレビュー**: インストール前にプラグインが提供する commands / agents / skills / hooks / MCP/LSP サーバーを一覧表示
- **`claude agents` ターミナルタブタイトルに awaiting-input 件数**: alt-tab 中の別ウィンドウでもエージェントの注意要求が分かる
- **スラッシュコマンド/@-メンション候補のマウス対応**: フルスクリーンモードでホバー＆クリックに応答
- **Stop / SubagentStop hook 入力拡張**: `background_tasks` と `session_crons` フィールドを追加
- **権限プロンプトバイパスのセキュリティ修正**: Bash コマンド内で許可リストにない環境変数への裸の代入が自動承認されていた問題を修正
- **MCP prompt スラッシュコマンドのエラー改善**: 必須引数欠落時に raw な server validation エラーではなく、不足引数名と期待される使い方を表示
- **ターミナル描画修正**: リサイズや再フォーカス後にキー入力までスピナーと経過時間表示がフリーズする問題
- **Windows PowerShell 5.1 修正**: クロスプロジェクト resume ヒントが `;` をコマンドセパレータとして使うように
- **agent view リペインの voice push-to-talk 修正**
- **タスクリストの並び順修正**: 複数タスクを同時作成すると順序がランダムになっていた問題
- **`/review` の GraphQL 修正**: deprecated な `projectCards` クエリを使用しており Classic Projects のリポで失敗していた問題
- **`claude plugin validate` の検出強化**: `skills:` エントリがディレクトリではなくファイルを指している場合にフラグし、親ディレクトリを示すヒントを表示
- **`context: fork` スキルの無限ループ修正**: 実行されず自己再呼び出しを繰り返す問題
- **Read tool の堅牢化**: 全体読み取りがトークン上限を超えた場合に hard error ではなく "PARTIAL view" 通知付きで先頭ページを返す
- **その他**: Anthropic マーケットプレース二重インストール banner の修正、`gh pr create` 等実行後のフッター PR バッジ即時更新、Agent Teams で非ASCII名チームメイトの API ヘッダエンコーディング修正

## v2.1.144 (2026-05-19)

- **`/resume` がバックグラウンドセッションに対応**: `claude --bg` や agent view から起動したセッションも、インタラクティブセッションと並んで `bg` タグ付きで `/resume` ピッカーに表示される
- **`/model` のスコープが現在セッション限定に**: `/model` で選んだモデルは現セッションにだけ適用される。新規セッションのデフォルトを変更するにはモデルピッカーで `d` を押す
- **「extra usage」→「usage credits」リネーム**: CLI コピーが usage credits に統一。`/extra-usage` は `/usage-credits` に改名（旧名もエイリアスとして残存）
- **`/plugin` browse/discover ペインに最終更新日表示**: マーケットプレイス画面で各プラグインの last-updated 日付が確認できる
- **バックグラウンドサブエージェント通知に経過時間**: 完了通知に "Agent completed · 3h 2m 5s" のように所要時間を表示
- **起動ハング修正**: `api.anthropic.com` が到達不能（captive portal / firewall / VPN）なときに最大 75 秒固まる問題を修正。side-channel API 呼び出しに 15 秒タイムアウトを導入
- **MCP 重要バグ修正**:
  - paginated な `tools/list` レスポンスが先頭ページのみ返されてツールが silently 欠落する問題
  - SVG など未対応 MIME タイプの画像が会話を破壊する問題（ディスク保存してツール結果から参照する形式に）
- **プラグイン関連バグ修正**:
  - 自分の settings で有効化したプラグインが新規マシンで初回ロード後に "not cached" エラーを返す問題
  - プロジェクト `.claude/settings.json` のみで有効化されたプラグインに `claude plugin install` ヒントが表示されるように
  - `claude mcp list` が `.mcp.json` をパースできないとき（例：VS Code 形式の `"servers"` キー）silently 0 サーバーと報告していた問題（設定エラーを表示するように）
- **ターミナル描画修正**:
  - window-resize イベントを取りこぼした後の garbled output。Ctrl+L 不要で次フレームで自己修復
  - 超長セッションでの progressive display corruption（stale/garbled glyphs。リサイズ/再起動でしか直らなかった）
  - VS Code 上でのスピナーアニメーション色数を削減し描画グリッチ低減
- **ファイル操作の堅牢化**:
  - 画像拡張子だが実体が画像でないファイル（HTML を .png 保存等）読み込み時に会話が unrecoverable になる問題（テキストにフォールバック）
  - `head` / `tail` のファイル閲覧が read-before-edit チェックを満たすように
  - `egrep`/`fgrep`/`git grep`/`git diff` の "no matches"（exit 1）をコマンド失敗と報告しないように
- **バックグラウンドセッション関連の多数の修正**:
  - macOS で Full Disk Access 保護フォルダ配下のプロジェクトを使うと「exit 1 before init」でクラッシュ（v2.1.143 リグレッション）
  - `/branch` が worktree 投入後やバックグラウンドセッションで "No conversation to branch" 失敗
  - スクロール（PgUp/PgDn・マウスホイール・Ctrl+O トランスクリプト）が Windows でアタッチ中に効かない問題
  - アタッチ中のバックグラウンドセッション ターミナル close 時のクラッシュ
  - `! <cmd>` 実行セッションでアタッチ中に Ctrl+C が効かない問題
  - agent view のシェルコマンド行が完了後も Working に残り、Enter で再実行されてしまう問題
  - Windows で `claude agents` の ← 後にリストが入力非応答になる問題
  - `/bg` と ← detach で `/add-dir` 追加ディレクトリが保持されない問題
  - `claude respawn <id>` が停止中バックグラウンドセッションを「running」と表示する問題
  - `claude logs <id>` や agent view からのセッション再開がバックグラウンドサービス無反応時にハング（10s タイムアウト＋復旧ヒント）
- **モデル選択関連バグ修正**:
  - IDE モデルピッカーや `applyFlagSettings` 経由でのモデル変更が起動後に適用されない問題
  - resume 後のセッションが他セッションの `/model` 選択を引き継いでしまう問題
  - Bedrock/Vertex ユーザーが `/model` ピッカーから "Opus (1M context)" を選べない問題（v2.1.129 リグレッション）
- **AskUserQuestion**: notes フィールドで Esc を押すとターンが中断されていた問題（回答選択に戻るように）
- **`/doctor`**: コマンド hook の `command` 欄欠落時に exec 形式の例を表示。スキル一覧の truncation を起動時通知ではなく `/doctor` 内に集約
- **SDK / Headless**: MCP pre-wait が startup と並行実行されるようになり、遅い MCP サーバーで最大 2 秒高速化
- **その他細かい修正**: `/feedback` survey 後の follow-up ヒント文面改善、background side-query が ANTHROPIC_BASE_URL/Bedrock Mantle で Haiku 未使用問題、background daemon spawn の launcher 欠落フォールバック、攻撃的な stream stall 時の一度限り再試行、リモートセッションログイン時の `forceLoginMethod`/`forceLoginOrgUUID` 関連修正、`spinnerVerbs` がポストターン文言を上書きしないように

## v2.1.143 (2026-05-15)

- **プラグイン依存関係の強制**: `claude plugin disable` が他の有効プラグインの依存先を無効化しようとすると拒否し、コピペ可能な disable-chain ヒントを表示。`claude plugin enable` は推移的依存を強制有効化
- **`/plugin` マーケットプレイス: 推定コンテキストコスト表示**: マーケットプレイス browse ペインに projected context cost（ターン当たり・呼び出し当たりのトークン推定）を追加
- **`worktree.bgIsolation: "none"` 設定追加**: バックグラウンドセッションが `EnterWorktree` なしで作業コピーを直接編集可能に。worktree が現実的でないリポジトリ向け
- **PowerShell ツール改善**:
  - PowerShell ツール実行時に `-ExecutionPolicy Bypass` を渡すように。`CLAUDE_CODE_POWERSHELL_RESPECT_EXECUTION_POLICY=1` でオプトアウト
  - Windows の Bedrock/Vertex/Foundry ユーザーでも PowerShell ツールがデフォルト有効に。`CLAUDE_CODE_USE_POWERSHELL_TOOL=0` でオプトアウト
- **バックグラウンドセッション**: アイドルからのウェイク後にモデルと effort レベルを維持
- **`claude agents` 新フラグ拡張**:
  - `--add-dir`, `--settings`, `--mcp-config`, `--plugin-dir` が view 自体および view から dispatch されるバックグラウンドセッションに適用
  - `--permission-mode`, `--model`, `--effort`, `--dangerously-skip-permissions` で view から dispatch されるセッションのデフォルトを指定可能
  - view から起動されるバックグラウンドセッションが `permissions.defaultMode` を尊重（従来は auto モードに上書きされていた）
- **Shift+Tab で auto モードもサイクル対象に**: アタッチ中のエージェントセッションで Shift+Tab のサイクルに auto モードが含まれるように
- **重要バグ修正**:
  - `.credentials.json` の `scopes` 値が非配列で破損していると CLI 起動がハング/OAuth トークン更新がサイレント失敗する問題
  - Windows Terminal/WSL で `claude agents` の右クリックペーストが効かない問題
  - ブロックを繰り返す stop hook が無限ループする問題（8 連続ブロックでターン終了。`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` で上限調整可）
  - Claude がイテレーション間で idle のとき Esc/Ctrl+C が保留中の `/loop` ウェイクをキャンセルしない問題
  - バックグラウンドシェルや delegated subagent 実行中に `/goal` evaluator が発火する問題
  - settings.json の `env` で `NO_COLOR`/`FORCE_COLOR` 指定すると Claude Code 自身の UI 色まで剥がされる問題（サブプロセスにのみ適用されるように修正）
  - エージェント view がセッション一覧時に Windows で PowerShell プロセスを繰り返し spawn する問題
  - `/bg` を引数なしで実行すると fork セッションに "continue" が送られる問題（fork は入力待ちに）
  - `--agent <name>` がプラグイン提供エージェントを `plugin:` プレフィックスなしでは見つけられない問題
  - エージェント view からセッションを削除しても transcript ファイルが残る問題
  - Windows Terminal アタッチ中のバックグラウンドセッションでスクロール時の stale fragment レンダリング
  - host sleep / macOS App Nap 後のバックグラウンドエージェントで worker-stall 誤検知ストーム
  - 5xx エラーメッセージが設定済みゲートウェイ/クラウドプロバイダ名ではなく `status.claude.com` を指す問題
  - macOS で `~/Documents`, `~/Desktop`, `~/Downloads` 配下のファイルがバックグラウンドジョブセッションから「Operation not permitted」になる問題（Full Disk Access 付与済みでも）
  - `/bg` および ← detach で `--mcp-config`, `--settings`, `--add-dir`, `--plugin-dir`, `--strict-mcp-config` が引き継がれず、再 spawn 後に MCP/設定を失う問題
  - 同様に `--fallback-model` が引き継がれず、オーバーロード時にフォールバックできず hard-fail する問題
  - 同様に `--allow-dangerously-skip-permissions` が引き継がれず、fork worker の Shift+Tab サイクルから bypass mode が消える問題
  - `~/.local/bin/claude` launcher が欠落/非実行可能のとき、バックグラウンドデーモンの spawn が現在実行中のバイナリにフォールバックしない問題
  - `claude agents --allow-dangerously-skip-permissions` が dispatch セッションを bypass モードにデフォルト設定してしまう問題（permission サイクルに available にするだけのはずだった）
  - `claude agents` でレスポンスストリーミング中に ← を押すとエージェントリストが入力に応答しなくなる問題
  - `claude --bg --dangerously-skip-permissions` が retire→wake を跨いで永続化しない問題
  - Bedrock/Vertex/Foundry/gateway で `ANTHROPIC_SMALL_FAST_MODEL` 未設定時にバックグラウンドサイドクエリが Haiku ID 送信で失敗する問題（メインループモデルにフォールバック。v2.1.141 の修正の追加対応）
  - Worktree クリーンアップが `git worktree remove` 失敗時に `rm -rf` フォールバックしなくなった（gitignored / in-progress ファイルの喪失を防止）

## v2.1.142 (2026-05-14)

- **`claude agents` 新フラグ追加**: dispatch されるバックグラウンドセッションの設定を制御可能に
  - `--add-dir`, `--settings`, `--mcp-config`, `--plugin-dir`, `--permission-mode`, `--model`, `--effort`, `--dangerously-skip-permissions`
- **Fast mode デフォルトモデル変更**: Opus 4.6 → **Opus 4.7**。Opus 4.6 に固定したい場合は `CLAUDE_CODE_OPUS_4_6_FAST_MODE_OVERRIDE=1` を設定
- **プラグインの単一スキル化対応**: ルートレベルに `SKILL.md` を置き `skills/` サブディレクトリがないプラグインは、単一のスキルとして直接サーフェスされるように
- **`/plugin` 詳細ペインに LSP サーバー表示**: `claude plugin details` でもプラグインが提供する LSP サーバー一覧を確認可能
- **`/web-setup` 安全装置**: 既存の GitHub App 接続を置き換える前に警告
- **重要バグ修正**:
  - `MCP_TOOL_TIMEOUT` がリモート HTTP/SSE MCP サーバーの per-request fetch timeout に反映されず、設定値に関わらず 60 秒で打ち切られる問題
  - バックグラウンドセッションが既存 git worktree を認識せず Edit がブロックされ EnterWorktree も重複作成を拒否する問題
  - macOS スリープ/ウェイク後にバックグラウンドセッションが消失しデーモン再接続が失敗する問題（clock jump 検出に変更）
  - バイナリアップグレード（`brew upgrade` 等）後にデーモンがクリーン終了せず、dispatch されたエージェントが crash-loop する問題
  - Claude-in-Chrome 拡張接続時に共有タブがないとバックグラウンドエージェントが crash-loop する問題
  - `claude agents` セッションのリンククリックがアタッチ中もヘッドレスブラウザシムを使ってしまう問題
  - `claude agents` の "v to open in editor" がシェルの `$EDITOR`/`$VISUAL` ではなくデーモンのデフォルトエディタを使う問題
  - Windows でネットワークドライブを作業ディレクトリにすると `claude agents` がデッドロックする問題（起動中 Ctrl+C も効くように）
  - Apple Terminal 等 256色のみの端末から `claude agents` セッションにアタッチ時の背景色ブリード
  - `claude --bg --dangerously-skip-permissions` が retire/wake を跨いで永続化しない問題
  - 最初のメッセージがリンクの場合にセッションタイトルが URL から導出される問題
  - リモートクライアントからの冗長な `set_model` リクエストが transcript に重複 `/model` を注入する問題
  - `skills: ["./"]` を使うプラグインで誤った "path escapes plugin directory" エラー
  - プラグインキャッシュクリーンアップがインストールメタデータ不在時にアクティブプラグインバージョンを削除する問題
  - `/plugin` browse ペインで新規公開プラグインが "0 installs" 表示
  - プラグインアドバイザリが `plugin.json` のデフォルトフォルダを shadow するキーを全て表示しない問題
- **改善**:
  - リアクティブコンパクション: 初回 summarize がオリジナルリクエストのオーバーフローサイズから始まり、ニアフルコンテキストでの無駄なリトライを回避
  - Hook 設定エラー改善: `SessionStart`/`Setup`/`SubagentStart` に prompt/agent タイプの hook を設定すると "use a command-type hook instead" エラーを明示
- 利用ポリシー違反メッセージから古い `/model claude-sonnet-4-20250514` 提案を削除

## v2.1.141 (2026-05-13)

- **Hook JSON 出力に `terminalSequence` フィールド追加**: 制御端末なしでデスクトップ通知・ウィンドウタイトル・ベル等の端末シーケンスを発行可能に（バックグラウンド hooks 等で活用）
- **`CLAUDE_CODE_PLUGIN_PREFER_HTTPS` 環境変数追加**: GitHub プラグインソースを SSH ではなく HTTPS でクローン。SSH 鍵未設定環境向け
- **`ANTHROPIC_WORKSPACE_ID` 環境変数追加**: workload identity federation で発行トークンを特定ワークスペースにスコープ。federation ルールが複数ワークスペースをカバーする場合に有効
- **`claude agents --cwd <path>` 追加**: セッションリストをディレクトリでスコープ
- **`/feedback` 拡張**: 直近 24 時間または 7 日間のセッションを含められるように（現セッションを跨ぐ問題向け）
- **Rewind メニュー「Summarize up to here」追加**: 直近ターンを保持しつつ過去コンテキストを圧縮
- **Auto モード権限ダイアログ改善**: `permissions.ask` ルールが原因でプロンプトが出た場合に理由を明示
- **IDE 連携復元**: ファイル編集 permission プロンプトの「IDE で diff を見る」オプションが復活
- **バックグラウンドエージェント**: `/bg` / `←←` で起動したバックグラウンドエージェントが現在の permission mode を維持（従来は default に戻っていた）
- **`claude agents` 改善**: バックグラウンドシェルが残っているエージェントが Working ではなく Completed に移動
- **スピナーフィードバック改善**: 長い思考期間中、10 秒後にスピナーがアンバー色に温まり継続を示唆
- **重要バグ修正**:
  - Bedrock/Vertex/Foundry/gateway で `ANTHROPIC_SMALL_FAST_MODEL` 未設定時にバックグラウンドサイドクエリが Haiku ID 送信で失敗する問題（メインループモデルにフォールバック）
  - Windows で `claude daemon status` / `/doctor` がデーモンパイプキーファイルロック時に opaque failure する問題
  - `EnterWorktree` で作業ディレクトリ切り替え後、hooks が存在しない `transcript_path` を受け取る問題
  - `/model` 変更が他並列セッションの autocompact 閾値を黙って変更する問題
  - 権限プロンプト中のモード変更が新設定で許可されたツールでもプロンプトを自動 dismiss しない問題
  - 権限プロンプト中の Enter が入力ボックスにも送信される問題
  - markdown テーブルのセルラッピング時に縦型 key-value フォールバックする問題（v2.1.136 リグレッション）
  - vim INSERT/VISUAL モード中の Ctrl+C が turn を中断しない問題
  - 代替 `chat:submit` キーバインド（`meta+enter` 等）が `enter` 再バインド時に効かない問題
  - `spinnerVerbs` 設定が turn-completion メッセージで尊重されない問題
  - light-ansi テーマで diff コンテキスト行が白で不可視になる問題
  - Bedrock の `awsCredentialExport` が ambient AWS credentials 解決時にスキップされ、クロスアカウントアクセス auth が失敗する問題
  - SDK で Linux glibc/musl 両プラットフォームパッケージインストール時に "native binary not found" エラー
  - MCP 関連: HTTP/SSE サーバー 403 が "failed" 表示（"needs auth" が正しい）、POSIX shell パラメータ展開（`${var%pattern}`）が未設定変数として誤検出、`.mcp.json` 経由の MCP サーバーが 0 表示
  - Remote Control: 401 後のループ再 enroll を停止、worker session token rotation 時の 401 修正
- VSCode 拡張: マイクが silence しか拾わない時の "No audio detected" 表示、WSLg 向け `sox libsox-fmt-pulse` 案内
- daemon: `←` から残った空 idle バックグラウンドセッションを 5 分後に自動退避

## v2.1.140 (2026-05-12)

- **Agent ツール `subagent_type` マッチが大文字小文字・区切り文字非依存に**: `"Code Reviewer"` が `code-reviewer` に正しく解決されるようになり、メイン会話とサブエージェント仕様間の表記揺れを許容
- **`/goal` 改善**: `disableAllHooks` / `allowManagedHooksOnly` が有効な時にハングする問題を修正し、明確なメッセージを表示
- **設定ホットリロード**: シンボリックリンクされた設定ファイル編集の変更イベント誤帰属を修正（spurious な `ConfigChange` hook 発火を抑制）
- **`claude --bg` 安定化**: "connection dropped mid-request" で失敗する問題を修正。エンタープライズエンドポイントセキュリティ環境での起動猶予を延長
- **リモート管理設定**: 401 応答時にトークン強制リフレッシュで一度リトライ
- **Managed Settings 永続化**: `extraKnownMarketplaces` の auto-update ポリシーを `known_marketplaces.json` に永続化
- **プラグイン警告**: `plugin.json` 設定でデフォルトのコンポーネントフォルダ（skills/ 等）が暗黙的に無視される際に警告を出力
- **Loop スケジューリング最適化**: バックグラウンドタスクの冗長な wakeup を削減
- **Read ツール**: `offset` が空白パディング・`+` 接頭辞付き文字列の場合のバリデーション失敗を修正
- **Windows イベントループ**: 不在実行ファイルチェックが同期 `where.exe` 再起動を発火させて停止する問題を修正
- **エージェントカラーパレット更新**
- ターミナルカーソル位置・プラグイン更新・サブエージェントカラー等のマイナーUI修正

## v2.1.139 (2026-05-11)

- **Agent View (Research Preview) 追加**: `claude agents` で実行中・ユーザー入力待ち・完了済みの全 Claude Code セッションを一画面で確認。公式: https://code.claude.com/docs/en/agent-view
- **`/goal` コマンド追加**: 完了条件を設定すると、達成まで複数ターンに渡り Claude が継続動作。インタラクティブ / `-p` / Remote Control で利用可。経過時間・ターン数・消費トークンをライブオーバーレイ表示
- **`/scroll-speed` コマンド追加**: マウスホイールスクロール速度をライブプレビュー付きで調整
- **`claude plugin details <name>` 追加**: プラグインのコンポーネント一覧とセッション毎の予測トークンコストを表示
- **Transcript View ナビゲーション拡張**: `?` でショートカット一覧、`{`/`}` でユーザープロンプト間ジャンプ、`v` でパネルトグル
- **Hook `args: string[]` 配列フォーム（exec form）追加**: shell 解釈なしで直接コマンドを起動。パスプレースホルダーのクォート不要に
- **`PostToolUse` Hook `continueOnBlock` オプション追加**: 拒否理由を Claude に戻してターン継続（従来はブロック）
- **MCP stdio サーバーに `CLAUDE_PROJECT_DIR` を環境変数として渡す**: hooks と同じ挙動。プラグイン設定の commands で `${CLAUDE_PROJECT_DIR}` を参照可能に
- **Compaction プロンプト強化**: 会話圧縮中にユーザーのセンシティブな指示を保持するようモデルへ依頼
- **`/mcp` 再接続改善**: 再起動なしで `.mcp.json` 編集を取り込み、再接続失敗時に HTTP ステータスと URL を表示
- **`/context all` トークン推定**: スキル単位の推定値がモデルのトークナイザーを考慮し、丸めて表示
- **`claude plugin install <name>@<marketplace>` 強化**: マーケットプレース自動リフレッシュとリトライを行い、見つからないと報告する前に再試行
- **API キー認証時の機能制限**: `ANTHROPIC_API_KEY` / `apiKeyHelper` / `ANTHROPIC_AUTH_TOKEN` 設定時、Remote Control・`/schedule`・claude.ai MCP コネクタ・通知設定を無効化（Claude.ai ログイン併存でも API キーを優先）
- **設定ホットリロード**: シンボリックリンクされた `~/.claude/settings.json` の編集を検出可能に
- **Skill 権限ワイルドカード修正**: `Skill(name *)` がプレフィックス一致として正しく動作（`Bash(ls *)` と同じ挙動）
- **OTEL 拡張**: サブエージェントの API リクエストに `x-claude-code-agent-id` / `x-claude-code-parent-agent-id` ヘッダーを追加。`claude_code.llm_request` スパンに `agent_id` / `parent_agent_id` 属性を追加
- **VSCode 拡張**: Cmd/Ctrl+Shift+T で直近クローズしたセッションタブを再オープン（`claudeCode.enableReopenClosedSessionShortcut` で設定）
- **重要バグ修正**:
  - 期限切れクレデンシャル × `forceRemoteSettingsRefresh` ポリシーで `claude auth login/logout/status` がデッドロックする問題
  - `autoAllowBashIfSandboxed` が `$VAR`/`$(cmd)` を含むコマンドを自動承認しない問題
  - Hook が端末書き込みでインタラクティブプロンプトを破壊する問題（hooks は端末アクセスなしで実行に変更）
  - HTTP/SSE MCP サーバーがプロトコル外データをストリームした際の無制限メモリ増（SSE フレームあたり 16MB に制限）
  - `/model` ピッカーの "Default" 行が `ANTHROPIC_DEFAULT_OPUS_MODEL` / `ANTHROPIC_DEFAULT_SONNET_MODEL` オーバーライドを反映しない問題
  - ストリーム終了 5 分後に発生する偽の "stream idle timeout" エラー
  - MCP サーバー 10 個以上かつキャッシュディレクトリ書き込み不可時の silent `exit 1`
  - 複数画像のペースト/ドロップで最後の 1 つしか挿入されない問題
  - ダークテーマでハイパーリンクが読めない濃紺になる問題
  - Cursor / VS Code 1.92–1.104 でマウスホイールスクロール速度が乱れる問題
  - 切断済み MCP サーバーのリソースが `@server:` オートコンプリートに残る問題
  - Grep 結果が Windows ドライブレターパスを相対化しない問題、count モードが単一ファイルパスで誤った総数を報告する問題
  - スキル引数名に正規表現メタ文字を含むと引数置換が壊れる問題
  - `--print` モードで `claude_code.active_time.total` OTEL メトリックが発信されない問題
  - `claude plugin update` がマーケットプレース内のクロスプラグインシンボリックリンクを保持しない問題

## v2.1.138 (2026-05-09)

- 内部修正のみ

## v2.1.137 (2026-05-09)

- [VSCode] Windows で拡張がアクティベートに失敗する問題を修正

## v2.1.136 (2026-05-08)

- **`CLAUDE_CODE_ENABLE_FEEDBACK_SURVEY_FOR_OTEL` 環境変数追加**: OpenTelemetry 経由で応答収集する企業向けに、セッション品質サーベイを再有効化
- **`settings.autoMode.hard_deny` 追加**: Auto Mode の分類器ルールで、ユーザー意図や allow 例外に関わらず無条件にマッチアクションをブロックする規則を定義可能。広範な allow があっても自動実行すべきでないアクション向け
- スラッシュコマンドダイアログのフッターヒント、ダイアログ間隔、矢印キースタイルを統一して視覚的一貫性を改善
- 新しい `--worktree` が既存/陳腐化したワークツリーと衝突した時のエラーメッセージを改善
- プラグインマーケットプレース削除キーを `r`（リトライと衝突）から他箇所と一致する `d` に変更
- **重要バグ修正**:
  - `.mcp.json`、プラグイン、claude.ai connector で構成された MCP サーバーが VS Code 拡張・JetBrains プラグイン・Agent SDK で `/clear` 後に静かに消失する問題
  - 並列クレデンシャル書き込みが新規ローテートされた OAuth トークンを上書きし再ログインを強制する稀なログインループ
  - 複数 MCP サーバーが同時にリフレッシュした際、MCP OAuth リフレッシュトークンが消失する問題
  - 拡張思考がツール呼び出し後に redacted thinking ブロックを発行した場合の API エラー (400)
  - プロジェクトパスにアンダースコアを含む場合、`--resume` / `--continue` がセッションを発見できない問題
  - マッチする `Edit(...)` allow ルールが存在する時、プランモードが書き込みをブロックしない問題
  - WSL2: xclip/wl-paste が画像データを読めない場合に PowerShell フォールバックで Windows クリップボードからの画像ペーストが動作するように
  - キャッシュクリーンアップが実行中セッションが使用するバージョンを削除した時、プラグインの `Stop`/`UserPromptSubmit` フックが失敗する問題
  - ツールエラー truncation マーカーが surrogate-pair 文字列で負のカウントを表示する問題
  - SessionStart フックの `CLAUDE_ENV_FILE` から取得した env vars が `/resume` や `/clear` 後に陳腐化する問題
  - `plugin.json` の `skills` エントリがプラグインのデフォルト `skills/` ディレクトリを隠す問題
  - `AskUserQuestion` が複数選択回答を配列で受けた時にドロップする問題
  - `CronList` 出力に修飾子とスケジュールされたプロンプトが欠落する問題
  - `@` ファイルピッカーがディレクトリ内 100 件超エントリでファイルを発見できない問題、およびセッション中盤に作成されたファイルを小規模 non-git ディレクトリでマッチしない問題
  - サブエージェントの `Skill` ツール経由のスキル発見不全（v2.1.133 で部分修正の続報）
  - `keybindings.json` でリバインドしたキーがキーボードショートカットヒントに反映されない問題
  - フルスクリーンモードでツールエラー出力が truncate された場合、失敗したツール呼び出しが click-to-expand されない問題
  - Indic 連結子・ZWJ 絵文字・CJK 端末でのカラム計算・bracketed paste・wide markdown table 等のレンダリング不整合
  - `/insights` がツール呼び出しに malformed input を含むセッション履歴でクラッシュする問題

## v2.1.133 (2026-05-07)

- **`worktree.baseRef` 設定追加** (`fresh` | `head`): `--worktree`、`EnterWorktree`、エージェント隔離ワークツリーが `origin/<default>` から切るか、ローカル `HEAD` から切るかを選択可能に
  - **重要**: デフォルト `fresh` により `EnterWorktree` のベースが `origin/<default>` に戻る（v2.1.128 以降は `HEAD` だった）。未push コミットを新ワークツリーに引き継ぎたい場合は `worktree.baseRef: "head"` を設定
- **`sandbox.bwrapPath` / `sandbox.socatPath` Managed 設定追加**（Linux/WSL）: bubblewrap と socat バイナリのカスタムパス指定
- **`parentSettingsBehavior` 設定（admin tier）追加** (`'first-wins' | 'merge'`): 管理者が SDK `managedSettings`（parent tier）をポリシーマージ対象に含めるかを制御
- **Hooks で effort level 取得可能に**: JSON 入力に `effort.level` フィールドが追加され、`$CLAUDE_EFFORT` 環境変数も hooks と Bash ツールサブプロセスから参照可能
- フォーカスモードの挙動改善
- メモリ圧迫時に warm-spare バックグラウンドワーカーを解放してメモリ使用量を改善
- **重要バグ修正**:
  - リフレッシュトークン競合で共有資格情報が消去され、並列セッションが全て 401 で死ぬ問題
  - ドライブルート（`C:\`）/ POSIX `/` をスコープにした `Edit`/`Write` 許可ルールが誤マッチして毎回プロンプトが出る問題
  - 履歴/セッションログのファイルロックがクロックスキューや遅いディスクで侵害された際の uncaught rejection (`ECOMPROMISED`)
  - 会話 compaction 中に Esc を押すと「Error compacting conversation」誤通知が出る問題
  - MCP OAuth フロー全体（discovery、dynamic client registration、token exchange、token refresh）で `HTTP(S)_PROXY` / `NO_PROXY` / mTLS が尊重されない問題
  - `--add-dir` / SDK `additionalDirectories` で渡したマップ済みネットワークドライブで Read/Write/Edit が拒否される問題
  - claude.ai からの Remote Control 停止/中断がローカル Esc と同じ完全なキャンセルにならず、スタックしたツール/プロンプトを中断後にキューメッセージが進まない問題
  - 単一セッションの `/effort` 変更が他の並列セッションに波及する問題、および IDE からの effort 変更が無音でドロップされる関連問題
  - サブエージェントが Skill ツール経由でプロジェクト/ユーザー/プラグインスキルを発見できない問題
  - VSCode 拡張: 拡張ビルドが Claude バイナリをバンドルしない場合に `claudeCode.claudeProcessWrapper` が「Unsupported platform」で失敗する問題
- `claude --help` に `--remote-control` を表示（既存の `--remote-control-session-name-prefix` と並列）

## v2.1.132 (2026-05-06)

- **`CLAUDE_CODE_SESSION_ID` 環境変数を Bash ツールサブプロセスに追加**: hooks に渡される `session_id` と一致
- **`CLAUDE_CODE_DISABLE_ALTERNATE_SCREEN=1` 環境変数追加**: フルスクリーン alternate-screen レンダラーをオプトアウトし、会話を端末のネイティブスクロールバックに残す
- **Ctrl+V 画像ペースト中に「Pasting…」フッターヒント**: クリップボードから読み取り中の状態表示
- **重要バグ修正**:
  - 外部 SIGINT（IDE 停止ボタン、`kill -INT`）で graceful shutdown が実行されない問題（端末モード復元と `--resume` ヒント表示が動作）
  - ネイティブビルドでセッション中に端末を閉じる/SSH 切断時の uncaught exception
  - `--resume` がツールエラー truncation で絵文字が分割された際 `no low surrogate in string` で失敗する問題（破損済みセッションは読込時に sanitize）
  - `-p --continue`/`--resume` でプランモードセッション再開時に `--permission-mode` フラグが無視される問題、および同一セッション内 `ExitPlanMode` 後にプランモードが再適用されない問題
  - フルスクリーンモードでラップトップスリープ復帰や Ctrl+Z/`fg` 後に次のキー入力/ストリーム出力まで画面が空白化する問題
  - Indic 連結子や ZWJ 絵文字が行を跨いでラップする際、Ctrl+E/A/K/U/矢印キーでカーソルが grapheme 中間に着地する問題
  - vim オペレーターが decomposed (NFD) アクセント文字を含むテキストを破損する問題
  - `/` で始まるテキストペーストで入力が無音で飲まれる/未知コマンド応答が発火する問題
  - フォーカスイベント/マウストラッキングレポートが bracketed paste に混ざるとプロンプトに stray escape sequence がダンプされる問題
  - Cursor / VS Code 1.92–1.104 でマウスホイールスクロールが速すぎる問題（上流 xterm.js バグ）
  - JetBrains IDE 2025.2 端末でスクロールホイール処理（誤った矢印キー、逆方向、暴走加速）の問題
  - `/usage` の Ctrl+S スクリーンショットコピーが Linux/X11 でハングする問題
  - `/terminal-setup` が Windows Terminal で矛盾するエラーを表示する問題（Shift+Enter はネイティブサポート）
  - `/effort` ピッカーが `CLAUDE_CODE_EFFORT_LEVEL` 環境変数オーバーライドを反映しない問題
  - `/status` が一部ユーザーで誤ったデフォルトモデルを表示する問題
  - スラッシュコマンド autocomplete ポップアップが約 3〜5 件で頭打ちになり端末高さに合わせてスケールしない問題
  - ステータスライン `context_window` トークン数が現在のコンテキスト使用量ではなくセッション累計を反映していた問題
  - macOS 端末（iTerm2、Terminal.app デフォルト）で「Option as Meta」未有効時に Alt+T（thinking トグル）が動作しない問題
  - Windows で `claude agents` バックグラウンドセッション再開後にキーボード入力が反応しない問題
  - stdio MCP サーバーが非プロトコルデータを stdout に書き込むと unbounded メモリ成長（10GB+ RSS）する問題
  - 接続成功するが `tools/list` で失敗する MCP サーバーが無音で 0 ツール表示される問題（1 回リトライ後 `/mcp` で「connected · tools fetch failed」表示）
  - 認証されていない claude.ai MCP コネクタが「failed」と表示される問題（「needs auth」表示に修正）、および headless `-p` モードが非一時的 4xx 接続失敗をリトライする問題
  - Bedrock / Vertex で `ENABLE_PROMPT_CACHING_1H` 設定時に 400 エラーが発生する問題

## v2.1.131 (2026-05-06)

- **VS Code 拡張: Windows でアクティブ化失敗を修正**: バンドル SDK のハードコードされたビルドパス（`createRequire` polyfill バグ）が原因
- **Mantle エンドポイント認証修正**: `x-api-key` ヘッダ欠落の問題を修正

## v2.1.129 (2026-05-06)

- **`--plugin-url <url>` 追加**: URL から `.zip` プラグインアーカイブを取得して当該セッションに読み込む
- **`CLAUDE_CODE_FORCE_SYNC_OUTPUT=1` 追加**: 自動検出が外す端末（例: Emacs `eat`）で同期出力を強制有効化
- **`CLAUDE_CODE_PACKAGE_MANAGER_AUTO_UPDATE` 追加**: Homebrew/WinGet インストールでバックグラウンドアップグレード→再起動プロンプトを実行
- **プラグインマニフェスト**: `themes` と `monitors` は `"experimental": { ... }` 配下宣言が推奨に変更。トップレベル宣言は `claude plugin validate` で警告
- **ゲートウェイ `/v1/models` 探索がオプトイン化**: `CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY=1` で有効化（v2.1.126〜v2.1.128 は自動）
- **`Ctrl+R` 履歴ピッカーのデフォルトを全プロジェクト横断検索に戻す**: pre-2.1.124 の挙動。`Ctrl+S` で現プロジェクト/セッションに絞り込み
- **3P デプロイメントでスピナーチップから 1P 案内を除去**: Bedrock/Vertex/Foundry/`ANTHROPIC_BASE_URL` ゲートウェイ利用時
- **`skillOverrides` 設定が機能するように修正**: `off` でモデルと `/` から非表示、`user-invocable-only` でモデルから非表示、`name-only` で説明を圧縮
- **`claude_code.pull_request.count` OTel メトリック**: シェルコマンドだけでなく MCP ツール経由 PR/MR 作成もカウント
- **ポリシー拒否エラーメッセージに API Request ID 付与**: サポートデバッグ容易化
- **重要バグ修正**:
  - 認識できない 400 ステータスコードで生 JSON が表示される問題（実エラーメッセージを表示）
  - `/clear` 後に端末タブタイトルがリセットされない問題
  - `/rename` のセッションタイトルチップが権限ダイアログ表示中に消える問題
  - サブエージェント実行中にプロンプト下のエージェントパネルが隠れる問題（v2.1.122 リグレッション）
  - 外部エディタハンドオフ（Ctrl+G）でプロンプト上の会話履歴が空白化する問題
  - `/context` がレンダリング ASCII グリッドを会話に投入し約 1.6k トークン浪費する問題
  - `/agents` Library のリスト矢印キー操作で選択項目がビューポート外に出る問題
  - `/branch` 成功メッセージに新ブランチセッション ID（`/resume` 用）が含まれていない問題
  - 太字ヘッダー内の keycap/ZWJ/skin-tone 絵文字が末尾文字を欠落する問題（フルスクリーンモード）
  - エンタープライズ/チームユーザーの保存 OAuth 資格情報に `user:inference` スコープが欠落していると server-managed settings ポリシーが適用されない問題
  - スリープ復帰後の OAuth リフレッシュ競合で全実行中セッションがログアウトされ得る問題
  - 1 時間プロンプトキャッシュ TTL が黙って 5 分にダウングレードされる問題
  - `/clear` やコンパクション後に `/effort`/`/model` を変更するとキャッシュミス警告が誤発出する問題
  - `Bash(mkdir *)`、`Bash(touch *)` 等の許可ルールがプロジェクト内パスで尊重されない問題
  - `deniedMcpServers` の `*://` スキームワイルドカードが大文字小文字混在ホスト名にマッチしない問題
  - voice モード `--debug` で無害な WebSocket 警告がエラーログ化する問題
  - [VSCode] `/clear` が会話コンテキストとトランスクリプト表示をクリアしない問題

## v2.1.128 (2026-05-04)

- **`/mcp` がツール数を表示**: 接続済みサーバーのツール数を表示し、0 ツールで接続したサーバーを警告マーク
- **`--plugin-dir` が `.zip` 受理**: ディレクトリに加えて zip プラグインアーカイブも読み込み可能
- **`--channels` が console (API キー) 認証で利用可能に**: 管理設定を持つ console org は `channelsEnabled: true` で有効化
- **`/model` ピッカー整理**: Opus 4.7 重複エントリを統合、現行 Opus を「Opus」と表示
- **サブプロセスへの `OTEL_*` 継承を停止**: Bash/hooks/MCP/LSP サブプロセスが CLI の OTLP エンドポイントを誤って継承しないように
- **MCP `workspace` が予約サーバー名に**: 同名の既存サーバーは警告とともにスキップ
- **MCP 再接続時のツール一覧再公開を要約化**: 再接続毎に全ツール名を吐かず、サーバープレフィックスごとに集約
- **SDK ホスト向け `localSettings` サジェスト**: Bash 権限プロンプトで「Always allow」が `.claude/settings.local.json` に書き込まれるよう永続提案
- **`EnterWorktree` が local HEAD 起点に**: ドキュメント通り local HEAD から新ブランチを作成（従来は `origin/<default-branch>` 起点で未 push コミットが落ちていた）
- **オートモード: 分類器エラーにヒント追加**: 評価不能時に retry / `/compact` / `--debug` 起動の提案を表示
- **`/color` 引数なしでランダム色**: セッション色をランダム選択
- **重要バグ修正**:
  - 大入力（>10MB）を `claude -p` に stdin パイプするとクラッシュループする問題
  - 1M コンテキストモデルで autocompact ウィンドウが小さい場合に実 API 制限到達前に「Prompt is too long」で誤ブロックされる問題
  - 並列シェルツール呼び出し: read-only コマンド（grep/git diff/ls）が失敗すると兄弟呼び出しまでキャンセルされる問題
  - サブエージェントの進捗サマリがプロンプトキャッシュを取りこぼし `cache_creation` が約3倍になっていた問題
  - サブエージェントサマリがトランスクリプト静止中も繰り返し発火し、idle サブエージェントの最悪トークンコストが青天井だった問題
  - MCP stdio サーバー: `CLAUDE_CODE_SHELL_PREFIX` 設定時に空白/シェルメタ文字入り引数が破損する問題
  - MCP ツール結果: サーバーが structured content と content blocks の両方を返すと画像が落ちる問題
  - `/plugin update` が npm ソースプラグインの新バージョンを検出しない問題
  - `/plugin` Components パネルが `--plugin-dir` 経由ロードのプラグインで「Marketplace 'inline' not found」を表示する問題
  - `installed_plugins.json` の死んだキャッシュディレクトリエントリが PATH を汚染する問題
  - Bedrock デフォルトモデルがリージョン適切なプレフィックスではなく `global.*` に解決される問題
  - 3P プロバイダーで `/fast` が無関係スキルにファジーマッチする問題（「利用不可」を表示するように）
  - Remote Control: rate limit 時に空の "Opening your options…" 表示（実行可能なアップセル選択肢を表示）
  - 古い「remote-control is active」ステータスラインが `--resume`/`--continue` 後も残る問題
  - Kitty 等の OSC 9 通知解釈ターミナルで `/exit` 毎に "4;0;" デスクトップ通知が出る問題
  - 画像ドラッグ＆ドロップでファイル読み込み失敗時に「Pasting text…」でハングする問題
  - フルスクリーンモードで折り返し表示の長い URL が各行クリック不可だった問題
  - フォーカスモードで新プロンプト送信時に直前応答が一瞬暗くなる問題
  - OSC 8 非対応ターミナルで markdown リンクラベルが失われる問題（`label (url)` 形式で表示）
  - リスト項目内 fenced code block コピー時の先頭空白混入
  - `/config` タブナビゲーションがフォーカスを失う問題
  - vim モード NORMAL: `Space` でカーソル右移動（標準 vi/vim 互換）
  - ターミナル進捗インジケータ（OSC 9;4）がツール呼び出し間で点滅消失する問題
  - `/rename` 引数なしで compact 境界終端の resume セッションが失敗する問題
  - エフォート非対応モデルでバナーに「with X effort」と誤表示する問題
  - Headless `--output-format stream-json`: `init.plugin_errors` に `--plugin-dir` ロード失敗が含まれるように

> 注: v2.1.127 はステーブル未リリース（バージョンスキップ）。v2.1.126 → v2.1.128 へ。

## v2.1.126 (2026-05-01)

- **`/model` ピッカーがゲートウェイの `/v1/models` から取得**: `ANTHROPIC_BASE_URL` が Anthropic 互換ゲートウェイを指す場合、`/model` がそのゲートウェイの利用可能モデル一覧を表示
- **`claude project purge [path]` 追加**: プロジェクトの Claude Code 状態（トランスクリプト、タスク、ファイル履歴、設定エントリ）を一括削除。`--dry-run`、`-y/--yes`、`-i/--interactive`、`--all` オプション対応
- **`--dangerously-skip-permissions` の保護解除拡張**: `.claude/`、`.git/`、`.vscode/`、シェル設定ファイル等の従来保護パスへの書き込みプロンプトを抑制（破滅的削除コマンドは引き続き安全網として確認）
- **`claude auth login` の OAuth コードペースト対応**: ブラウザコールバックが localhost に到達できない環境（WSL2、SSH、コンテナ）で、ターミナルにペーストしたコードを受理
- **OpenTelemetry**: `claude_code.skill_activated` イベントがユーザー入力スラッシュコマンドでも発火するように。新属性 `invocation_trigger`（`"user-slash"` / `"claude-proactive"` / `"nested-skill"`）を追加
- **オートモードのスピナー赤色化**: 権限チェックが停滞しているときスピナーが赤くなり、ツール実行中と区別可能に
- **ホスト管理デプロイ**: `CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST` 設定時でも Bedrock/Vertex/Foundry のアナリティクスが自動無効化されないように
- **Windows: PowerShell 7 検出範囲拡大**: Microsoft Store からのインストール、PATH 未設定 MSI、`.NET global tool` 経由の PowerShell も検出
- **Windows: PowerShell をプライマリシェルに**: PowerShell ツール有効時、Bash ではなく PowerShell が主シェルとして扱われる
- **Read ツール**: ファイル毎のマルウェア評価リマインダーを削除（誤拒否や「これはマルウェアではない」コメンタリーの原因を解消）
- **重要セキュリティ修正**: `allowManagedDomainsOnly` / `allowManagedReadPathsOnly` が、優先度の高い managed-settings ソースに `sandbox` ブロックがないとき無視される問題
- **重要バグ修正**:
  - 2000px 超の画像ペーストでセッションが破壊される問題（ペースト時に縮小、履歴内の超過画像は自動削除しリトライ）
  - 「OAuth not allowed for organization」エラーで誤ってログイン画面が表示される問題（管理者連絡を案内）
  - 低速/プロキシ接続、IPv6-only devcontainer、ブラウザコールバックが localhost に到達不能なケースでの OAuth ログインタイムアウト
  - 並行する認証情報書き込みが有効な OAuth refresh token を稀に消失させる競合
  - API リトライカウントダウンが「0s」で固まる問題
  - Mac スリープ復帰直後の「Stream idle timeout」エラー
  - 長時間モデル思考中にバックグラウンド/リモートセッションが「Stream idle timeout」で誤って中止される問題
  - 空ターン連発後にアシスタントが思考完了しても出力が表示されないハング
  - Cursor / VS Code 1.92–1.104 統合ターミナルでのトラックパッド過剰スクロール
  - needs-auth で停滞した手動 MCP サーバーが claude.ai MCP コネクタを抑制する問題
  - Windows no-flicker モードで日本語/韓国語/中国語が文字化けする問題
  - `Ctrl+L` がプロンプト入力をクリアしてしまう問題（readline 同様、画面再描画のみに）
  - `context: fork` スキルや他サブエージェントの初回ターンで deferred ツール（WebSearch、WebFetch 等）が利用不可
  - `--channels` 起動の対話セッションでプランモードツールが利用不可
  - `/plugin` Uninstall 後に "Enabled" と誤表示される問題
  - リンタが多数ファイルを変更したときのファイル変更リマインダーの総サイズ制限
  - `/remote-control` リトライが「connecting…」で停滞表示される問題（各リトライ結果を表示）
  - リモートコントロール初期接続失敗時に通知にエラー理由が含まれない問題
  - Windows: クリップボード書き込みでコピー内容がプロセスコマンドライン引数経由で EDR/SIEM テレメトリに露出する問題（22KB 超の選択もクリップボードに到達）
  - PowerShell ツール: 単独 `--`（例 `git diff -- file`）が `--%` パース停止トークンと誤認される問題
  - Agent SDK: 並列ツール呼び出しバッチでモデルが不正なツール名を出した際のハング

> 注: v2.1.124 / v2.1.125 はステーブル未リリース（バージョンスキップ）。v2.1.123 → v2.1.126 へ。

## v2.1.123 (2026-04-29)

- `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` 設定時の OAuth 認証 401 リトライループを修正

## v2.1.122 (2026-04-28)

- **`ANTHROPIC_BEDROCK_SERVICE_TIER` 環境変数追加**: Bedrock サービスティア（`default` / `flex` / `priority`）を選択し、`X-Amzn-Bedrock-Service-Tier` ヘッダで送信
- **`/resume` 検索ボックスに PR URL ペースト対応**: その PR を作成したセッションを検索（GitHub / GitHub Enterprise / GitLab / Bitbucket）
- **`/mcp`**: 同一 URL の手動追加サーバーで隠れた claude.ai connector を表示し、重複削除のヒントを出す
- **OAuth サインイン後も未認可の MCP サーバー**に表示するメッセージを明確化
- **OpenTelemetry**: `api_request` / `api_error` の数値属性が文字列ではなく数値として送出されるように
- **OpenTelemetry**: `@`-mention 解決用に `claude_code.at_mention` ログイベントを追加
- **重要バグ修正**:
  - rewound タイムラインのエントリを含むセッションから `/branch` でフォークすると `tool_use ids were found without tool_result blocks` で失敗する問題
  - Bedrock application inference profile ARN で `/model` の Effort オプションが表示されない、`output_config.effort` が送られない問題
  - Vertex AI / Bedrock のセッションタイトル生成等の構造化出力で `invalid_request_error: output_config: Extra inputs are not permitted` が返る問題
  - プロキシゲートウェイ越しの Vertex AI `count_tokens` エンドポイントで 400 エラー
  - `spinnerTipsOverride.excludeDefault` で時間ベースのスピナーチップが抑制されない問題
  - nonblocking モードでセッション開始後に接続した MCP サーバーのツールを ToolSearch が見つけられない問題
  - bash モードでの `!exit` / `!quit` が CLI を終了させてしまう問題（シェルコマンドとして実行されるよう修正）
  - 新モデル送信画像が 2576px ではなく正しい 2000px 上限にリサイズされるように修正
  - Remote Control セッションの idle status が秒2回再描画され `tmux -CC` 制御パイプを溢れさせる問題
  - 古いビュー設定によりアシスタントメッセージが空表示になる問題
  - `settings.json` 内の hooks エントリが不正な形式でも全体が無効化されないように
  - Voice mode: Caps Lock にバインドしたキーバインドはターミナルがキーイベントを送らないためエラー表示

## v2.1.121 (2026-04-28)

- **MCP `alwaysLoad` オプション**: `true` を指定するとそのサーバーのツールが tool-search のディファード化対象から外れ常時ロードされる
- **`claude plugin prune` 追加**: 孤立した自動インストール済みプラグイン依存を削除。`plugin uninstall --prune` でカスケード削除
- **`/skills` に type-to-filter 検索ボックス**: 長いスキル一覧をスクロールせず即座に絞り込み可能
- **`PostToolUse` フックが全ツールの出力を置換可能に**: `hookSpecificOutput.updatedToolOutput`（従来は MCP 限定）
- **フルスクリーンモード**: スクロール上方で読書中のプロンプト入力で最下部へ戻らないように
- **オーバーフローダイアログがスクロール可能に**: 矢印・PgUp/PgDn・Home/End・マウスホイール対応（フル/非フル両対応）
- **SDK / `claude -p`**: `CLAUDE_CODE_FORK_SUBAGENT=1` が非インタラクティブセッションでも有効
- **`--dangerously-skip-permissions`**: `.claude/skills/`, `.claude/agents/`, `.claude/commands/` への書き込みでプロンプトを出さない
- **`/terminal-setup`**: iTerm2 の "Applications in terminal may access clipboard" を有効化（tmux 経由の `/copy` 対応）
- **MCP サーバー起動時の transient error は最大3回自動リトライ**（従来は接続失敗で停止）
- **ターミナルタブのセッションタイトルが `language` 設定に従って生成される**
- **Claude.ai connector の同一上流URLは重複排除**（重複表示の解消）
- **Vertex AI**: X.509 証明書ベースの Workload Identity Federation（mTLS ADC）対応
- 起動高速化: リリースノートスプラッシュから Recent Activity パネル削除
- LSP 診断サマリーがクリック / Ctrl+O で展開可能、展開ヒントを表示
- **SDK**: `mcp_authenticate` が `redirectUri` 対応（カスタムスキーム / claude.ai connector）
- **OpenTelemetry**: LLM リクエストスパンに `stop_reason`、`gen_ai.response.finish_reasons`、`user_system_prompt`（`OTEL_LOG_USER_PROMPTS` 有効時のみ）追加
- VSCode: 音声ディクテーションが Claude Code 言語未設定時 `accessibility.voice.speechLanguage` を尊重
- VSCode: `/context` がネイティブのトークン使用量ダイアログを開く
- **重要バグ修正**:
  - 多数の画像処理時の RSS 数 GB のメモリ無制限増大
  - 大規模トランスクリプト履歴での `/usage` の最大 ~2GB メモリリーク
  - 進捗イベントを発行しない長時間ツールでのメモリリーク
  - セッション中に開始ディレクトリが削除/移動された場合の Bash ツール永続不能
  - 外部ビルドでの `--resume` 起動時クラッシュ
  - 大規模セッションで unclean shutdown による破損行のスキップ機能（従来は `--resume` 失敗）
  - Bedrock application inference profile ARN での `thinking.type.enabled is not supported` エラー
  - Microsoft 365 MCP OAuth の重複/未対応 `prompt` パラメータ問題
  - tmux/GNOME Terminal/Windows Terminal/Konsole で Ctrl+L 時のスクロールバック重複
  - 起動時 connector-list fetch のtransient auth error で claude.ai MCP connector が消失
  - リモートセッションのビルトインツール "Always allow" がワーカー再起動で失われる
  - native build で `managed-settings.json` 経由 `NO_PROXY` が一部 HTTP クライアントで尊重されない
  - managed settings 承認プロンプトが受諾でもセッション終了する問題
  - stale OAuth token 後の `/usage` rate limit エラー（自動リフレッシュに）
  - レガシーenum値 1 つで `settings.json` 全体が無効化される問題
  - no-flicker 無効時の `/usage` ダイアログのクリッピング
  - フルスクリーンレンダラー無効時の `/focus` "Unknown command"（有効化方法を案内）
  - 実行中バイナリ削除中の grep/find/rg ラッパー失敗（インストール済みツールへフォールバック）
- 大規模ディレクトリツリーでの `find` のピーク FD 使用量削減

## v2.1.120 (2026-04-28)

- **Windows: Git Bash 不要に**: 未インストール時は PowerShell をシェルツールにフォールバック
- **`claude ultrareview [target]` 非インタラクティブサブコマンド**: CI / スクリプトから `/ultrareview` を実行。stdout に findings 出力（`--json` で raw）、終了コード 0/1
- **スキルが `${CLAUDE_EFFORT}` 参照可能**: スキル本文で現在の effort level を埋め込める
- **`AI_AGENT` 環境変数をサブプロセスに伝播**: `gh` などが Claude Code トラフィックを識別可能に
- スピナーのおすすめ表示はインストール済み機能（デスクトップアプリ・スキル・エージェント）に対しては非表示
- 矢印キーがスクロールイベント未発行のターミナルで「PgUp/PgDn でスクロール」ヒントを表示
- 多数の claude.ai connector を未認可で持つ場合のセッション開始高速化
- auto モードの拒否メッセージが設定ドキュメントへリンク
- **`claude plugin validate`**: `marketplace.json` トップレベルの `$schema`/`version`/`description` と `plugin.json` の `$schema` を受理
- auto モードの auto-compact 表示を `auto`（小文字、トークン数なし）に変更（誤解を招くトークン値の表示廃止）
- VSCode: `/usage` がネイティブの Account & Usage ダイアログを開く
- VSCode: 音声ディクテーションが `~/.claude/settings.json` の `language` 設定を尊重
- **重要バグ修正**:
  - Esc キーで stdio MCP ツール呼び出し中のサーバー接続全体が閉じる回帰（v2.1.105 起因）
  - `claude --resume` 起動後の `/rewind` など対話オーバーレイがキー入力に反応しない問題
  - 非フルスクリーンモードでのターミナルスクロールバック重複（リサイズ・ダイアログ・長セッション）
  - `DISABLE_TELEMETRY` / `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` が API/Enterprise ユーザーで使用量メトリクステレメトリを抑制しない問題
  - auto モードでパイプ＋リダイレクト含むマルチラインbashコマンドの "Dangerous rm operation" 誤検知
  - フルスクリーンモードで長い選択メニューがターミナル下部にクリップされる問題（フォーカス項目を画面に保持）
  - `find` ツールが大規模ディレクトリツリーで FD 枯渇しホスト全体クラッシュ（macOS/Linux ネイティブビルド）

## v2.1.119 (2026-04-23)

- **`/config` 設定の永続化**: theme、editor mode、verbose 等が `~/.claude/settings.json` に保存され、project/local/policy のオーバーライド優先順位に従う
- **`prUrlTemplate` 設定追加**: フッターの PR バッジを github.com 以外のカスタムコードレビュー URL に向けられる
- **`CLAUDE_CODE_HIDE_CWD` 環境変数**: 起動ロゴでの作業ディレクトリ表示を隠す
- **`--from-pr` 拡張**: GitLab merge-request、Bitbucket pull-request、GitHub Enterprise PR URL を受け付ける
- **`--print` モードがエージェントの `tools:` / `disallowedTools:` フロントマターを尊重**（インタラクティブモードと一致）
- **`--agent <name>` がビルトインエージェントの `permissionMode` を尊重**
- **PowerShell ツールの permission モード自動承認**: Bash と同じ扱いに
- **Hooks: `PostToolUse` / `PostToolUseFailure` に `duration_ms` 追加**（ツール実行時間。権限プロンプトと PreToolUse フックの時間は除く）
- サブエージェントと SDK MCP サーバーの再設定が並列接続に
- 別プラグインのバージョン制約でピン止めされたプラグインが、最上位の満たす git タグへ自動更新
- **Vim モード**: INSERT 中の Esc がキューされたメッセージを入力に戻さず、再度 Esc で中断
- `owner/repo#N` 省略リンクが github.com 固定ではなく git remote のホストを使用
- **セキュリティ**: `blockedMarketplaces` の `hostPattern` / `pathPattern` が正しく強制適用されるように
- **OpenTelemetry**: `tool_result` / `tool_decision` に `tool_use_id` 追加、`tool_result` に `tool_input_size_bytes` 追加
- ステータスライン stdin JSON に `effort.level` と `thinking.enabled` 追加
- **重要バグ修正**:
  - ネイティブ macOS/Linux ビルドで Bash が permissions で拒否されたときに Glob/Grep ツールが消える問題
  - フルスクリーンモードで上スクロール中にツール完了毎に最下部にスナップ戻りする問題
  - 非 JSON OAuth discovery レスポンスによる MCP HTTP 接続の "Invalid OAuth error response" 失敗
  - `async PostToolUse` フックが応答ペイロード無しの時にセッショントランスクリプトへ空エントリを書き込む問題
  - auto モードがプランモードを "Execute immediately" 指示で上書きする問題
  - Vertex AI でのツール検索デフォルト無効化（`ENABLE_TOOL_SEARCH` でオプトイン）
  - HTTP/SSE/WebSocket MCP サーバーの `headers` 内 `${ENV_VAR}` プレースホルダ未置換
  - `/skills` Enter キーがダイアログ閉じる代わりに `/<skill-name>` をプロンプトに pre-fill
  - `Agent` ツール `isolation: "worktree"` が前セッションの stale worktree を再利用
  - `/export` が会話で実際に使ったモデルではなく現在のデフォルトモデルを表示
  - verbose 出力設定が再起動後に永続化されない
  - `/plan` と `/plan open` がプランモード入時に既存プランに作用しない
  - auto-compaction 前に起動されたスキルが次のユーザーメッセージに対して再実行される
  - git worktree で作業中に PR がセッションに紐付かない

## v2.1.118 (2026-04-23)

- **vim ビジュアルモード**: `v`（visual）/`V`（visual-line）で選択、オペレータ適用、ビジュアルフィードバックを備えたビジュアルモード追加
- **`/cost` と `/stats` が `/usage` に統合**: 両コマンドはタイピングショートカットとして残り、対応タブを開く
- **カスタムテーマ機能**: `/theme` から名前付きカスタムテーマの作成・切替可能に。`~/.claude/themes/` で JSON 直接編集も可。プラグインも `themes/` ディレクトリでテーマを提供可能
- **フックが MCP ツールを直接呼び出し可能**: `type: "mcp_tool"` 新設
- **`DISABLE_UPDATES` 環境変数**: 手動 `claude update` 含む全更新パスをブロック（`DISABLE_AUTOUPDATER` より厳格）
- **WSL 管理設定継承**: `wslInheritsWindowsSettings` ポリシーキーで WSL on Windows が Windows 側 managed settings を継承可能
- **Auto mode `"$defaults"`**: `autoMode.allow` / `soft_deny` / `environment` に `"$defaults"` を含めることで組み込みルールを置換せずカスタムルールを追加
- Auto mode オプトインプロンプトに "Don't ask again" オプション追加
- **`claude plugin tag` 追加**: バージョンバリデーション付きでプラグインのリリース git タグを作成
- `--continue` / `--resume` が `/add-dir` で追加されたディレクトリを持つセッションも検索対象に
- `/color` がリモートコントロール接続時にセッションのアクセント色を claude.ai/code に同期
- `/model` ピッカーが `ANTHROPIC_BASE_URL` ゲートウェイ使用時の `ANTHROPIC_DEFAULT_*_MODEL_NAME` / `_DESCRIPTION` オーバーライドを尊重
- プラグイン自動更新が別プラグインのバージョン制約でスキップされた場合、`/doctor` と `/plugin` Errors タブに表示
- **重要バグ修正**:
  - `/mcp` メニューが `headersHelper` 設定サーバーの OAuth Authenticate/Re-authenticate アクションを隠す問題、HTTP/SSE MCP サーバーがカスタムヘッダーで 401 後に "needs authentication" 状態に固まる問題
  - MCP サーバーの OAuth トークンレスポンスが `expires_in` を省略すると毎時再認証を要求される問題
  - macOS キーチェーンレースで並行 MCP トークンリフレッシュが新鮮な OAuth トークンを上書きし "Please run /login" を誘発する問題
  - Linux/Windows でクレデンシャル保存クラッシュが `~/.claude/.credentials.json` を破損させる問題
  - `/login` が `CLAUDE_CODE_OAUTH_TOKEN` 起動セッションで無効化される問題（env トークンをクリアしディスククレデンシャルを有効化）
  - エージェントタイプフックが `Stop` / `SubagentStop` 以外のイベントで "Messages are required for agent hooks" で失敗する問題
  - `/fork` が fork 毎に親会話全体をディスクに書き込む問題（ポインタ方式に変更）
  - リモートセッション接続時に `~/.claude/settings.json` の `model` 設定が上書きされる問題
  - `plugin install` が不正バージョンインストール済み依存の再解決に失敗する問題

## v2.1.117 (2026-04-22)

- **ネイティブビルド Glob/Grep ツール廃止**: macOS/Linux ネイティブビルドで `Glob`/`Grep` ツールが廃止され、組み込み `bfs`/`ugrep` を Bash ツール経由で使用（ツール呼び出しラウンドトリップ削減で高速化）。Windows・npm インストール版は従来通り
- **外部ビルドでのフォークサブエージェント有効化**: `CLAUDE_CODE_FORK_SUBAGENT=1` でサードパーティビルドでもフォークサブエージェント利用可能に
- **エージェント `mcpServers` メインスレッド対応**: フロントマターの `mcpServers:` が `--agent` 経由のメインスレッド起動でも読み込まれる
- **`/model` 永続化**: 選択モデルが再起動後も維持される（プロジェクトが別モデルをピン止めしていても）。起動ヘッダにプロジェクト/managed-settings ピン止めの出典を表示
- **`/resume` 大規模セッション要約**: stale な大規模セッション再読み込み前に要約を提案（`--resume` 既存動作に整合）
- **MCP 起動高速化**: ローカル + claude.ai MCP サーバー両方設定時の並列接続がデフォルトに
- **Pro/Max デフォルト effort 変更**: Opus 4.6 / Sonnet 4.6 で `high` がデフォルトに（`medium` から昇格）
- **プラグイン依存自動解決**: `plugin install` 済みプラグインに対しても不足依存をインストール。`marketplace add` が設定済みマーケットプレースから不足依存を自動解決
- **Managed-settings 強制**: `blockedMarketplaces` と `strictKnownMarketplaces` がプラグイン install/update/refresh/autoupdate でも強制適用
- **Advisor Tool (experimental)**: "experimental" ラベル、learn-more リンク、起動時通知を追加。プロンプト毎に "Advisor tool result content could not be processed" で固まる問題を修正
- **`cleanupPeriodDays` 対象拡張**: `~/.claude/tasks/`、`~/.claude/shell-snapshots/`、`~/.claude/backups/` も保持期間スイープ対象に
- **OpenTelemetry 強化**:
  - `user_prompt` イベントに `command_name` / `command_source` 追加（スラッシュコマンド用）
  - `cost.usage` / `token.usage` / `api_request` / `api_error` に `effort` 属性追加（effort レベル対応モデル）
  - カスタム/MCP コマンド名は `OTEL_LOG_TOOL_DETAILS=1` 設定がない限り redact
- **Windows 起動高速化**: `where.exe` 実行ファイル検索をプロセス毎にキャッシュ
- **重要バグ修正**:
  - Plain-CLI OAuth セッションがアクセストークン期限切れで "Please run /login" で終了する問題を修正（401 で reactive refresh）
  - `WebFetch` が超大規模 HTML ページでハングする問題（HTML→markdown 変換前に truncate）
  - プロキシが HTTP 204 No Content を返す際の `TypeError` クラッシュ
  - `CLAUDE_CODE_OAUTH_TOKEN` で起動後トークン期限切れ時に `/login` が無効化される問題
  - Opus 4.7 セッションの `/context` 値が膨張し早期 autocompact される問題（200K コンテキスト前提の計算を 1M ネイティブに修正）
  - メイン/サブエージェントで異モデル実行時にファイル読み取りが malware 警告される問題
  - Bedrock application-inference-profile が Opus 4.7 + thinking 無効で 400 エラーを返す問題
  - プロンプト入力 undo (`Ctrl+_`) が入力直後に動作せず状態をスキップする問題
  - `NO_PROXY` が Bun 実行時に remote API リクエストで無視される問題
  - バックグラウンドタスク存在時の idle 再描画ループ（Linux でのメモリ増加）
  - MCP `elicitation/create` が print/SDK モードで接続完了と同時に自動キャンセルされる問題

## v2.1.116 (2026-04-20)

- **`/resume` 高速化**: 40MB 超の大規模セッションで最大67%高速化、dead-fork エントリを含むセッションの処理効率改善
- **MCP 起動高速化**: 複数 stdio サーバー設定時の起動が高速化。`resources/templates/list` は最初の `@` メンションまで遅延実行
- **フルスクリーンスクロール改善**: VS Code/Cursor/Windsurf ターミナルでスムーズに。`/terminal-setup` がエディタのスクロール感度を設定
- Thinking スピナーが進捗をインライン表示（"still thinking" → "thinking more" → "almost done thinking"）
- `/config` 検索がオプション値にもマッチ（例: "vim" で Editor mode 設定がヒット）
- `/doctor` が応答中でも起動可能に
- `/reload-plugins` とバックグラウンドプラグイン自動更新が、追加済みマーケットプレースから不足プラグイン依存を自動インストール
- Bash ツールが `gh` コマンドの GitHub API レート制限ヒット時にヒントを表示（エージェントがバックオフ可能）
- Settings の Usage タブが 5時間・週次使用量を即時表示、レート制限時もフェイル回避
- Agent フロントマターの `hooks:` が `--agent` 経由のメインスレッド実行でも発火
- **セキュリティ**: サンドボックス自動許可が `rm`/`rmdir` の `/`, `$HOME` 等重要ディレクトリ対象時の危険パスチェックをバイパスしないよう修正
- Devanagari 等インド系文字のターミナル列整列修正、Kitty キーボードプロトコル下での `Ctrl+-`（undo）・`Cmd+←/→` 修正
- npx/bun run 等ラッパー経由起動時の `Ctrl+Z` ハング修正、インラインモードのスクロールバック重複修正
- `/branch` が 50MB 超トランスクリプトを拒否する問題、`/resume` が大規模セッションで空会話を表示する問題修正
- `/update` と `/tui` が worktree 投入後に動作しない問題修正

## v2.1.114 (2026-04-18)

- エージェントチームのチームメイトがツール権限リクエスト時の権限ダイアログクラッシュを修正

## v2.1.113 (2026-04-17)

- **ネイティブバイナリ化**: bundled JavaScript ではなくネイティブ Claude Code バイナリを直接起動（起動高速化）
- `sandbox.network.deniedDomains` 設定追加（特定ドメインのブロック。allow/deny の併用可）
- フルスクリーンモード改善: `Shift+↑/↓` でスクロール、`Ctrl+A/E` で行頭・行末移動
- Windows: `Ctrl+Backspace` で直前単語削除
- `/loop` 改善: `Esc` で pending wakeup キャンセル
- `/extra-usage` が Remote Control クライアントから利用可能に
- `/ultrareview` 改善: 起動高速化、並列チェック、diffstat 表示
- Bash ツール・権限ルールのセキュリティハードニング
- MCP・UI/UX 各種改善

## v2.1.112 (2026-04-16)

- "claude-opus-4-7 is temporarily unavailable" エラー（Auto mode）修正

## v2.1.111 (2026-04-16)

- **Claude Opus 4.7 xhigh 利用可能** （`/effort` で段階調整）
- Max サブスクライバー向け Auto mode が Opus 4.7 対応
- `/effort` が矢印キーのインタラクティブスライダーに
- "Auto (match terminal)" テーマ追加
- `/less-permission-prompts` スキル追加
- `/ultrareview` コマンド追加（クラウドベースの包括的コードレビュー）
- Windows: PowerShell ツール段階展開（opt-in）
- Auto mode に `--enable-auto-mode` フラグ不要化
- プランファイル名がプロンプト由来に（例: `fix-auth-race-snug-otter.md`）
- グロブ付き読み取り専用 bash コマンドが権限プロンプトをトリガーしないように
- `/skills` メニューにトークン数ソート追加

## v2.1.110 (2026-04-15)

- `/tui` コマンド追加（フリッカーフリー・フルスクリーン描画）
- Remote Control 向け push notification ツール追加
- `Ctrl+O` を normal/verbose トランスクリプトビュー切り替えに変更
- `/focus` コマンド追加
- `/plugin` Installed タブ改善（favorites、注意インジケーター）
- `/doctor` の MCP サーバー警告改善
- `--resume`/`--continue` が未失効のスケジュールタスクを復元
- MCP・権限各種修正

## v2.1.109 (2026-04-15)

- 拡張思考インジケーター改善（回転式プログレスヒント）

## v2.1.108 (2026-04-14)

- `ENABLE_PROMPT_CACHING_1H` 環境変数追加（プロンプトキャッシュTTL 1時間化）
- recap 機能追加（セッション復帰時のおさらい。`/config` で設定可）
- モデルが Skill ツール経由で組み込みスラッシュコマンドを発見・実行可能に
- `/undo` を `/rewind` のエイリアスとして追加
- `/model` がセッション中の切り替え前に警告
- `/resume` ピッカーが現在ディレクトリのセッション優先に
- オンデマンド文法ロードでメモリフットプリント削減

## v2.1.107 (2026-04-14)

- 長時間処理中に thinking ヒントを早めに表示

## v2.1.105 (2026-04-13)

- `EnterWorktree` ツールに `path` パラメータ追加
- **PreCompact フック対応**（コンパクト前のフック実行）
- プラグインのバックグラウンドモニター対応
- `/proactive` を `/loop` のエイリアスとして追加
- API ストリーム停滞処理改善（5分タイムアウト）
- WebFetch 改善（`<style>`・`<script>` タグを除去）
- プラグイン・スキル・MCP 各種修正

## v2.1.101 (2026-04-10)

- `/team-onboarding` コマンド追加
- OS の CA 証明書ストアをデフォルトで信頼
- `/ultraplan` がクラウド環境を自動作成
- brief・focus モード改善
- Bash ツール権限バイパス修正（セキュリティ）
- レート制限リトライメッセージ修正
- 設定回復性改善

## v2.1.98 (2026-04-09)

- Google Vertex AI インタラクティブセットアップウィザード追加
- `CLAUDE_CODE_PERFORCE_MODE` 環境変数追加
- **Monitor ツール追加**（バックグラウンドイベントのストリーミング）
- Linux: サブプロセスサンドボックスで PID namespace 分離
- Bash ツール権限バイパス修正（セキュリティ）
- ストリーミング応答停滞時のフォールバックモード修正

## v2.1.92 (2026-04-04)

- `forceRemoteSettingsRefresh` ポリシー設定追加（リモート設定取得をfail-closed化。取得失敗時にセッション起動をブロック）
- Bedrock インタラクティブセットアップウィザード追加（ログイン画面から直接起動可能）
- `/cost` にモデル別・キャッシュヒット内訳を追加（サブスクリプションユーザー向け）
- `/release-notes` がインタラクティブバージョンピッカーに変更
- Remote Control セッション名のデフォルトプレフィックスがホスト名に変更（`CLAUDE_REMOTE_CONTROL_SESSION_NAME_PREFIX` でカスタマイズ）
- Pro ユーザーにプロンプトキャッシュ有効期限のフッターヒント表示
- `Write` ツールの差分計算が大規模ファイルで60%高速化
- `/tag` コマンド削除
- `/vim` コマンド削除（`/config` → Editor mode に統合）
- Linux サンドボックスに `apply-seccomp` ヘルパー追加（unix-socketブロッキング）
- サブエージェント起動時の "Could not determine pane count" エラー修正
- prompt-type Stop フック、ツール入力バリデーション、拡張思考ホワイトスペースAPI 400等のバグ修正
- プラグインMCPサーバーが "connecting" で停止する問題修正

## v2.1.91 (2026-04-02)

- MCP ツール結果の永続化上限をサーバー側から指定可能に（`_meta["anthropic/maxResultSizeChars"]` アノテーション、最大500K。DBスキーマ等の大規模結果の切り詰め防止）
- `disableSkillShellExecution` 設定追加（スキル・カスタムコマンド・プラグインコマンド内のインラインシェル実行 `` !`cmd` `` を無効化）
- `claude-cli://open?q=` ディープリンクで複数行プロンプト対応（`%0A` エンコード改行）
- プラグインが `bin/` 配下に実行ファイルを同梱し、Bash ツールから直接呼び出し可能に
- `--resume` でのトランスクリプトチェーン断裂修正（非同期書き込み失敗時の会話履歴喪失）
- リモートセッションでのプランモード修正（コンテナ再起動後にプランファイルを見失い、権限プロンプトが表示される問題）
- `permissions.defaultMode: "auto"` の JSON スキーマ検証修正
- `/feedback` が利用不可時に理由を表示（メニューから消えるのではなく）
- `/claude-api` スキルのエージェント設計パターンガイダンス改善（ツール選定・コンテキスト管理・キャッシュ戦略）
- Edit ツールが短い `old_string` アンカーを使用し出力トークン削減
- パフォーマンス改善: Bun環境で `stripAnsi` を `Bun.stripANSI` にルーティング

## v2.1.90 (2026-04-01)

- `/powerup` コマンド追加（Claude Code機能のインタラクティブレッスン＋アニメーションデモ）
- `CLAUDE_CODE_PLUGIN_KEEP_MARKETPLACE_ON_FAILURE` 環境変数追加（`git pull` 失敗時にマーケットプレースキャッシュを保持。オフライン環境向け）
- `.husky` を保護ディレクトリに追加（acceptEditsモード）
- レート制限オプションダイアログの無限ループ修正（自動再表示→クラッシュの問題）
- `--resume` のプロンプトキャッシュミス修正（deferred tools/MCP/カスタムエージェント使用時。v2.1.69からのリグレッション）
- Edit/Write ツールの "File content has changed" エラー修正（PostToolUse format-on-save フックによるファイル書き換え時）
- `PreToolUse` フックの exit code 2 + JSON stdout が正しくツールコールをブロックするように修正
- Auto Mode がユーザーの明示的境界（"don't push", "wait for X before Y"）を尊重するように修正
- PowerShell ツールの脆弱性修正（`&` バックグラウンドジョブバイパス、デバッガーハング、アーカイブ展開TOCTOU、パース失敗フォールバック）
- パフォーマンス改善（MCPツールスキーマのper-turn JSON.stringify廃止、SSEトランスポート線形時間化、SDK長会話最適化）
- `/resume` が全プロジェクトセッションを並列ロードに改善
- DNSキャッシュコマンドを自動許可リストから削除（プライバシー）

## v2.1.89 (2026-04-01)

- `PreToolUse` フックに `"defer"` permission decision 追加（ヘッドレスセッションがツールコールで一時停止、`-p --resume` で再評価）
- `PermissionDenied` フックイベント追加（Auto Mode分類器の拒否後に発火。`{retry: true}` で再試行指示可能）
- `CLAUDE_CODE_NO_FLICKER=1` 環境変数追加（フリッカーフリーのalt-screen描画、仮想スクロールバック）
- `MCP_CONNECTION_NONBLOCKING=true` 環境変数（`-p` モードでMCP接続待機スキップ。`--mcp-config` サーバー接続は5秒上限）
- 名前付きサブエージェントが `@` メンションタイプアヘッドに表示
- Auto Mode: 拒否コマンドが通知表示、`/permissions` → Recent タブで `r` キーでリトライ可能
- `Edit` ツールが `Bash` の `sed -n` / `cat` で閲覧したファイルに対しても `Read` 不要で動作
- フック出力50K文字超がディスク保存（ファイルパス+プレビューをコンテキストに注入）
- `cleanupPeriodDays: 0` が検証エラーで拒否されるように変更（以前はトランスクリプト永続化が無効化）
- thinking summaries がインタラクティブセッションでデフォルト非生成に変更（`showThinkingSummaries: true` で復元）
- `Edit(//path/**)`/`Read(//path/**)` の allow ルールがシンボリックリンクの解決先をチェックするよう修正
- autocompact スラッシュループ検出（3回連続で即座にリフィルした場合にエラー停止）
- プロンプトキャッシュミス修正（ツールスキーマバイト変更によるセッション中のミス）
- ネストされた CLAUDE.md の重複再注入修正（長セッションで数十回再注入される問題）
- `StructuredOutput` スキーマキャッシュバグ修正（複数スキーマ使用時の50%失敗率）
- フック `if` 条件が複合コマンド（`ls && git push`）や環境変数プレフィックス付きコマンドにマッチするよう修正
- `-p --resume` のハング修正（64KB超ツール入力、deferred マーカー不在時）
- CJK・絵文字・デーヴァナーガリーテキストの切り詰め/ドロップ修正
- Windows: Edit/Write の CRLF 二重化修正、PowerShell stderr 偽エラー修正
- macOS: 音声モードマイク権限修正（Apple Silicon）
- `/stats` がサブエージェント使用量を含むよう修正
- `/env` が PowerShell ツールコマンドにも適用
- `/buddy` エイプリルフール機能

## v2.1.87 (2026-03-29)

- Cowork Dispatch のメッセージ未配信バグ修正

## v2.1.86 (2026-03-27)

- `X-Claude-Code-Session-Id` ヘッダーをAPIリクエストに追加（プロキシのセッション集約用）
- `.jj`（Jujutsu）、`.sl`（Sapling）をVCSディレクトリ除外リストに追加
- `@` メンションファイル内容のJSON エスケープ廃止（トークンオーバーヘッド削減）
- スキル説明文の上限を250文字に制限（コンテキスト使用量削減）
- `/skills` メニューがアルファベット順ソートに
- Read ツールがコンパクトな行番号形式に変更、未変更の再読み込みを重複排除
- Bedrock/Vertex/Foundry のプロンプトキャッシュヒット率改善

## v2.1.85 (2026-03-26)

- Hooks に `if` 条件フィールド追加（permission rule構文でツールイベントをフィルタリング）
- `CLAUDE_CODE_MCP_SERVER_NAME`, `CLAUDE_CODE_MCP_SERVER_URL` 環境変数（MCP `headersHelper` スクリプト用）
- MCP OAuth が RFC 9728 Protected Resource Metadata ディスカバリに対応
- `PreToolUse` フックで `AskUserQuestion` の `updatedInput` 返却が可能に
- スケジュールタスク（`/loop`, `CronCreate`）のトランスクリプトにタイムスタンプマーカー
- deep link クエリが5,000文字まで対応
- 組織ポリシーでブロックされたプラグインがマーケットプレースから非表示に
- `@` メンションファイル補完のパフォーマンス改善
- WASM yoga-layout を Pure TypeScript に置換（スクロールパフォーマンス改善）

## v2.1.84 (2026-03-26)

- PowerShellツール（Windows、opt-inプレビュー）
- `TaskCreated` hookイベント追加
- `WorktreeCreate` hookが `type: "http"` 対応（`hookSpecificOutput.worktreePath`）
- `allowedChannelPlugins` managed設定
- `CLAUDE_STREAM_IDLE_TIMEOUT_MS` 環境変数
- `ANTHROPIC_DEFAULT_{OPUS,SONNET,HAIKU}_MODEL_SUPPORTS` 環境変数
- `paths:` フロントマターがYAMLリスト形式のglobを受け付けるように
- MCPツール説明文・サーバー指示の上限2KB
- ローカル/claude.aiコネクタ間のMCPサーバー重複排除
- 75分以上アイドル後のプロンプト復帰機能
- deep link (`claude-cli://`) が優先ターミナルで開くように
- トークン表示 1M以上は「1.5m」形式に

## v2.1.83 (2026-03-25)

- `managed-settings.d/` ドロップインディレクトリでポリシー分割管理
- `CwdChanged`, `FileChanged` hookイベント追加
- `sandbox.failIfUnavailable` 設定
- `disableDeepLinkRegistration` 設定
- `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` 環境変数
- `CLAUDE_CODE_DISABLE_NONSTREAMING_FALLBACK` 環境変数
- トランスクリプト検索（`/`キー、`Ctrl+O` でトランスクリプトモード内）
- エージェントが `initialPrompt` フロントマターを宣言可能に
- 画像ペースト時に `[Image #N]` チップ挿入
- `chat:killAgents`, `chat:fastMode` キーバインド再設定可能
- `TaskOutput` 非推奨化（`Read` でタスク出力ファイルを直接読む方式へ）
- MEMORY.md インデックスが25KB/200行で切り詰め

## v2.1.81 (2026-03-20)

- `--bare` フラグ（スクリプト用最小モード。hooks/LSP/pluginsスキップ）
- `--channels` パーミッションリレー（リサーチプレビュー）

## v2.1.80 (2026-03-19)

- ステータスラインにレート制限情報（5時間/7日ウィンドウ）
- skills/slashコマンドに `effort` フロントマター対応
- `--channels` リサーチプレビュー

## v2.1.79 (2026-03-18)

- `claude auth login --console` でAnthropic Console認証
- ターン所要時間表示トグル（`/config`）
- `SessionEnd` フックが対話型 `/resume` で発火するように修正

## v2.1.78 (2026-03-17)

- `StopFailure` hookイベント（APIエラー時）
- `${CLAUDE_PLUGIN_DATA}` 変数（プラグイン永続ステート）
- `effort`, `maxTurns`, `disallowedTools` フロントマター対応

## v2.1.77 (2026-03-17)

- Opus 4.6の出力トークン上限拡張（デフォルト64k、上限128k）
- `allowRead` サンドボックスファイルシステム設定

## v2.1.76 (2026-03-14)

- MCP elicitation（構造化入力のインタラクティブダイアログ）
- `Elicitation`, `ElicitationResult` hook
- `-n` / `--name` フラグでセッション表示名
- `worktree.sparsePaths` 設定（大規模monorepo向け）
- `PostCompact` hook
- `/effort` slashコマンド

## v2.1.75 (2026-03-13)

- **Opus 4.6で1Mコンテキストウィンドウ**（Max/Team/Enterprise）
- `/color` コマンド（プロンプトバーの色変更）
- メモリファイルに最終更新タイムスタンプ

## v2.1.74 (2026-03-12)

- `autoMemoryDirectory` 設定（オートメモリ保存先変更）
- `/context` コマンドに改善提案表示

## v2.1.73 (2026-03-11)

- `modelOverrides` 設定（カスタムモデルIDマッピング）
- Bedrock/Vertex/Foundryのデフォルト Opus を 4.6 に変更
- `/output-style` コマンド非推奨化

## v2.1.72 (2026-03-10)

- `/copy` で `w` キーでファイル直接書き出し
- `/plan` にオプション説明引数
- `ExitWorktree` ツール
- `CLAUDE_CODE_DISABLE_CRON` 環境変数

## v2.1.71 (2026-03-07)

- **`/loop` コマンド**（定期実行プロンプト/コマンド）
- cronスケジューリングツール

## v2.1.69 (2026-03-05)

- `/claude-api` スキル（Claude API開発支援）
- 音声STT 10言語追加（計20言語）

## v2.1.68 (2026-03-04)

- **Opus 4.6のデフォルト effort が medium に変更**
- "ultrathink" キーワードでhigh effort

## v2.1.63 (2026-02-28)

- **`/simplify` と `/batch` バンドルslashコマンド**
- HTTP hooks（URLにPOST JSON）
- claude.aiからMCPサーバー利用可能

## v2.1.59 (2026-02-26)

- **auto-memory機能**（Claudeが自動でコンテキストを `/memory` に保存）
- `/copy` コマンド（インタラクティブピッカー）

## v2.1.51 (2026-02-24)

- `claude remote-control` サブコマンド
- ツール結果50K超をディスクに永続化

## v2.1.50 (2026-02-20)

- `WorktreeCreate`, `WorktreeRemove` hookイベント
- エージェント `isolation: worktree` サポート
- `claude agents` CLIコマンド
- `--worktree` (`-w`) フラグ

## v2.1.49 (2026-02-19)

- MCP OAuth step-up auth
- `--worktree` (`-w`) フラグ（git worktree分離）
- エージェント `background: true` サポート
- プラグインが `settings.json` を同梱可能

## v2.1.45 (2026-02-17)

- **Claude Sonnet 4.6 サポート**

## v2.1.33 (2026-02-06)

- `TeammateIdle`, `TaskCompleted` hook
- エージェント `tools`, `memory` フロントマター

## v2.1.32 (2026-02-05)

- **Claude Opus 4.6 リリース**
- **Agent Teams機能**（マルチエージェント協調）
- auto-memory記録・呼び出し
- スキル自動発見（`--add-dir` から）

## v2.1.30 (2026-02-03)

- ReadツールのPDF `pages` パラメータ
- MCP OAuth事前設定クライアント
- `/debug` コマンド
