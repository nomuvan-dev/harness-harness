# Codex CLI 変更一覧

公式changelogを端的にまとめたもの。マイナーバグ修正は省略。
公式: https://learn.chatgpt.com/docs/changelog
（2026-08-15 時点で `https://developers.openai.com/codex/changelog` は上記へ 308 恒久リダイレクト）

最終更新: 2027-01-02（**安定版 CLI は 0.180.0（2026-12-23）のまま**。GitHub プレリリースも **0.181.0-alpha.34** で進捗なし（タグ一覧は前回と完全一致）。**`learn.chatgpt.com/docs/*.md` の実変更は 0 件で8回連続のゼロ**（`llms.txt` も同一、索引 449 件に増減なし）。**したがって今回の Codex 側の成果は、`specs/codex/mcp.md` の Claude 比較表に 10 日以上残っていた誤り2件の訂正**である。**(1) 【ツールフィルタリング】「Claude はサーバー単位での有効/無効のみ」は誤り** — Claude 側も `permissions.deny` / `ask` の `mcp__<server>__<tool>` ルール、`--allowedTools` / `--disallowedTools`、サブエージェントの `tools` / `disallowedTools` でツール単位に絞れる（v2.1.352+ は `mcp__<server>__<tool>(param:value)` でパラメータ単位まで）。**ただし口が違う** — Codex はサーバー設定エントリ内の allowlist / denylist、Claude は権限ルールなので、**deny ルールのツールはカタログには載る**（モデルへの見え方が違う）。**(2) 【タイムアウト】「Claude は設定なし（固定タイムアウト）」は誤り** — 公式 `mcp` ページに3層（サーバーエントリの `timeout` ／ `MCP_TOOL_TIMEOUT` ／ `CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT`）が明記されており、粒度はどちらもサーバー単位なので **`tool_timeout_sec` は直接対応**。**注意点は既定値の桁違い** — Codex は 60 秒、Claude は `MCP_TOOL_TIMEOUT` 未設定で**約 28 時間**。**この2件は `mapping/codex-to-claude.md` にも同じ誤りが対になって存在した**（`enabled_tools` / `disabled_tools` と `tool_timeout_sec` がどちらも「対応なし」）。あわせて `/apps`（→ Claude の claude.ai コネクタと `/mcp`）、`/sandbox-add-read-dir`（→ `/add-dir`。追加ディレクトリはサンドボックス既定の書き込み可能パスに含まれる）、`/ps`（→ `/tasks`。`/agents` は定義の管理であって実行中プロセスの一覧ではない）の3件も訂正した。**計5件すべて、反証は外部取得なしに自リポジトリの `specs/claude/` 内で取れた**。以下は 2027-01-01 巡回時の記録。（**安定版 CLI は 0.180.0（2026-12-23）のまま**。GitHub プレリリースも **0.181.0-alpha.34** で進捗なし。**追跡 239 URL のうちハッシュが動いたのは 12 件で、その 12 件すべてが HTML / API ホストの churn。`.md` の実変更は 0 件で7回連続のゼロ**（`llms.txt` も同一、索引 449 件に増減なし。`api.github.com/.../releases` のタグ一覧も前回と完全一致）。**成果はすべて未突合在庫の消化・断定行検査・自リポジトリの訂正**で、**未突合の「誤りの在庫」仮説は6回連続で成立**した。**(1) 【既定が素通し。ハーネス設計に直結】`[shell_environment_policy]` の `ignore_default_excludes` は既定 `true` で、これは `KEY` / `SECRET` / `TOKEN` を名前に含む変数を Codex が自動除去「しない」ことを意味する**（`false` にして初めて自動除外が働く二重否定の命名）。`inherit` の既定も `all`（全継承）なので、**何も書かなければ API キー類はシェルコマンドから読める**。適用順は 自動除外 → `exclude` → `set` → `include` allowlist で、**`set` は除外の後に走るため除外済みの変数を復活させうる**。また**旧 `exclude` / `include_only` 配列と現行 `[shell_environment_policy.filters]` テーブルを同一レイヤで併記してはならない**（旧配列自体は既存設定向けに引き続きサポート）。**(2) `workspace-write` は既定で `/tmp` と `$TMPDIR` に書ける** — `exclude_slash_tmp` / `exclude_tmpdir_env_var` はいずれも既定 `false`。「ワークスペースだけに書ける」は誤読で、`/tmp` にスクリプトを置いて実行する経路は既定で通る。あわせて `writable_roots` を収載。**(3) MCP / アプリのツール承認は4層＋ヒント制御** — `default_tools_approval_mode`（`auto` / `prompt` / `writes` / `approve`。**`writes` は「read-only と宣言されていないツールだけ尋ねる」ので `readOnlyHint` の正しさに安全性が依存する**）を全体既定・アプリ／サーバー単位・ツール単位の順に上書きでき、さらに `destructive_enabled` / `open_world_enabled` が `destructive_hint` / `open_world_hint` 付きツールを一括制御する。**Claude の `permissions.allow` / `deny` に構造が対応するのはここ**。`startup_readiness = "catalog"` と `tools.<name>.output_token_limit` の配置も確定。**(4) 【死んだキー名】`[features] smart_approvals` は公式 239 ページ全文に1件も存在しない** — 現行は `features.guardian_approval`、ポリシー本文は `[auto_review].policy` / `guardian_policy_config`、監査は `otel.log_guardian_assessments`（既定 `false`。**レビュー理由は機微情報を含みうる**ため既定で出さない。1件 64 KiB 上限）。対照として `guardian` は 10 ページで健在なので、概念ではなくキー名が変わっただけ。以下は 2026-12-31 巡回時の記録。（**安定版 CLI は 0.180.0（2026-12-23）のまま**。GitHub プレリリースも **0.181.0-alpha.34** で前回から進捗なし。**追跡 239 URL のうちハッシュが動いたのは 19 件で、その 19 件すべてが HTML / API ホストの churn。`.md` の実変更は 0 件で6回連続のゼロ**（`llms.txt` も同一、索引 449 件に増減なし。`api.github.com/.../releases` もタグ一覧は前回と完全一致）。**したがって今回の成果はすべて未突合在庫の消化と自リポジトリの訂正**であり、**未突合の「誤りの在庫」仮説はこれで5回連続して成立した**。**(1) 【この回の最重要。自リポジトリの沈黙する権限昇格】`[profiles.<name>]` テーブルは 0.134.0 以降読まれていない** — 現行の記法は**プロファイル1つにつき `~/.codex/<name>.config.toml` 1ファイル**で、トップレベル `profile =` セレクタも廃止。**本リポジトリの `.codex/config.toml` は `[profiles.safe]` / `[profiles.author]` / `[profiles.review]` / `[profiles.ci]` の4テーブルを抱えており、`codex --profile safe` / `--profile review` は read-only にならずベース設定の `sandbox_mode = "workspace-write"` のまま動いていた。** しかも **`specs/codex/configuration.md` は §3.3 に「legacy `[profiles]` は 0.134.0 で拒否される」と正しく書いたまま、10 行手前の §3.1「定義方法」が旧記法を現役として提示し続けていた**（同一ファイルの隣接2節での自己矛盾）。さらに **`~/.codex/profiles.d/` と `--profile-v2` は現行の公式本文に1件も存在しない**（239 ページ全文に対し 0 件。対照として `profile-name.config.toml` は4ページで一致）。**(2) 【設定優先順位の順序が逆だった】プロジェクト設定はプロファイルファイルより強い** — 公式は「the profile file is a layer above your base user config and **below project and CLI config**」。従来 specs は「プロファイル → プロジェクト設定」の順に書いており、**「`--profile` を渡せばプロジェクト設定を上書きできる」という誤った読みを生んでいた**。あわせて**クラウド管理 `config.toml` 既定値の層が丸ごと欠落**していたので7層に修正。**(3) 【権限プロファイルが5行のスタブだった】一次定義ページの 22 エントリ全文を §5.3 として収載** — ビルトイン3種（`:read-only` / `:workspace` / `:danger-full-access`）、`extends` の継承規則、`glob_scan_max_depth`、ドメインパターン構文、プラットフォーム別の強制（macOS Seatbelt は**強制できないとき黙って非サンドボックス実行せず拒否する**、Linux は Landlock 拒否、Windows `unelevated` は非対応ポリシーを拒否）、管理側 `allowed_permission_profiles` の省略＝拒否セマンティクス。**最重要の2点**: ①**`default_permissions` を `sandbox_mode` / `[sandbox_workspace_write]` と併用してはならない**（公式が明示。権限プロファイルはレガシー系の置き換えで、排他な2系統）、②**`network.enabled = true` はプロキシを起動しないため、`[features] network_proxy = true` が無いとドメイン allowlist は一切効かず直接接続できる**（逆にプロキシ稼働下で `allow` が1件も無ければ全ブロック）。**(4) 【untrusted の射程が「設定」だけではなかった】プロジェクトを untrusted にすると `.codex/` レイヤ全体が無視され、プロジェクトローカルの hooks と rules も読まれなくなる**（ユーザー／システム層は読まれる）。**`.codex/rules` を安全の担保として同梱するハーネスは、untrusted 化で丸ごと無効になる。** **(5) Auto-review が走る条件は3つ**（対話的承認ポリシー ＋ `approvals_reviewer = "auto_review"` ＋ 強制可能なサンドボックス境界）で、**Full Access はその境界自体を取り除く**。また**ネットワーク allowlist 済みの宛先は Auto-review を自動起動しない**ため、`prefix_rule(decision = "prompt")` の明示が要る。**(6) `personality = "friendly"` / `"pragmatic"` の非推奨が repo 4箇所に残っていた** — specs には正しく書いてあったが、**注記が値だけをバッククォートで並べた形だったため `values` 機構から見えず**、`docs/codex-plan.md` の推奨と自身の `.codex/config.toml` の実設定が生き残っていた。注記を `key = "value"` の組の形に直して機構の射程に入れた。**(7) プロジェクトローカル `.codex/config.toml` では 10 キーが無視され起動時警告のみ**（`profiles` を含む。**プロファイルは原理的にプロジェクトスコープにできない**）。以下は 2026-12-30 巡回時の記録。）

前回: 2026-12-30（**安定版 CLI は 0.180.0（2026-12-23）のまま**。GitHub プレリリースは **0.181.0-alpha.34** で前回から進捗なし。`learn.chatgpt.com/docs/*.md` の**実変更は5回連続でゼロ**。**したがって今回の成果もすべて積み残しの消化と自リポジトリの訂正**だが、**5回据え置かれていた疑義を3件まとめて決着させた**。**(1) 【5回据え置きの決着】`--web-search <MODE>` は `--search` の別名ではなく、4値を呼び出し単位で指定する新フラグ** — **PR 本体の本文**（`gh api repos/openai/codex/pulls/68944`）に `disabled` / `cached` / `indexed` / `live` の4値を受けると明記されていた。対象はローカルのプロンプト・`resume`・`fork` で、**full access は `cached` を `live` に格上げしうる**。プロンプトなしの `fork`、および cloud / remote / review の各コマンドでは**拒否**される。**(2) 【5回据え置きの決着】メモリ読み取りの呼び出し単位制御は `--read-memories` / `--no-read-memories`**（#68947）。プロファイルのメモリ読み取り設定を新規ローカルプロンプト / `review` に限って上書きし、**生成側は変えない**。**managed ポリシーは設定ロードのたびに再チェックされ、ポリシーが読み取りを要求していれば `--no-read-memories` は拒否される**。**(3) 【3回据え置きの決着】managed settings の host feature policy の実体は `requirements.toml` の `[features]` テーブル** — 一次は `enterprise/managed-configuration.md` の **Pin feature flags** 節。**ローカルランタイムは機能をピンに合わせて正規化し、`config.toml` やプロファイルへの矛盾する書き込みを拒否する**（＝「設定レイヤーのマージ前にポリシーが適用される」の実体）。`unified_exec = false` は**コマンド実行は残すが再開可能プロセスと `write_stdin` を無効化し、ユーザー設定で戻せない**。**(4) 【自リポジトリの訂正。前回の修正が不完全だった】`untrusted` 廃止の移行先に但し書きが3つあることを見落としていた** — ①**`approval_policy = "on-request"` を明示すると `trust_level` が効かない**（プロジェクト由来ポリシーを上書きするため）。**前回 `specs/codex/best-practices.md` の表と `mapping/shared-concepts.md` に書いた「`on-request` ＋ `trust_level = "untrusted"`」は互いに打ち消し合う組み合わせだった**、②**managed `allowed_approval_policies` に `untrusted` が含まれていなければこの経路は許可されない**、③**この経路はプロジェクトローカル設定を無効化する**（＝プロジェクトに `.codex/config.toml` を配るハーネスとは両立しない）。**前回は `sandboxing.md` の廃止警告だけを読んで移行先を書き、一次情報 `agent-approvals-security.md` の移行節を最後まで読んでいなかった。** **手順上の最大の発見**: 上記 (1)(2) は **一次情報が「changelog 要約 → リリース本体の PR 一覧 → PR 本体の本文」の三層**になっており、**過去5回はそれぞれ、前の回が名指しした層だけを見て打ち切っていた**。とくに前回は「正準なオプション表に本当に無い」ことを確定させた達成感がその先を探す動機を消しており、**ドキュメント本文に無いことの確定は調査の終点ではなく実装側の一次情報へ移る合図**だと分かった。以下は 2026-12-29 巡回時の記録。）

前回: 2026-12-29（**安定版 CLI は 0.180.0（2026-12-23）のまま**。GitHub プレリリースは **0.181.0-alpha.30 → alpha.34**（2026-12-28）まで進んだが安定版の新リリースはなし。`learn.chatgpt.com/docs/*.md` の**実変更は4回連続でゼロ**（追跡中の全 `.md` がバイト単位で前回と同一、`llms.txt` も同一で索引 449 件に増減なし）。**したがって今回の Codex 側の成果もすべて積み残しの消化と既存記述の訂正**である。**(1) 【Windows 対応の前提が丸ごと欠けていた】Windows サンドボックスの実装は3つあり、推奨は従来 specs に無かった `mxc`** — 積み残しだった `windows/windows-sandbox.md` を突合し §「Windows 固有設定」を全面改訂した。従来この節は `elevated` / `unelevated` の2値しか載せず **`elevated` を「推奨」と誤記**していたが、公式の推奨は **MXC（Microsoft Execution Containers。管理者承認のセットアップ・追加アカウント・ファイアウォール規則が不要。Windows 11 24H2 build 26100.9278 / 25H2 build 26200.9278 以降）**で、`[features] prefer_mxc = true` で有効化する。**最も重要なのは `unelevated` の制約** — **ネットワーク分離が `elevated` より弱く、かつ「読み取り拒否パス」（deny-read）に非対応**。**deny-read を安全の担保にしているハーネスは、管理者承認が取れず `unelevated` に落ちた Windows 端末では担保がまるごと消える**。あわせて **deny-read グロブは各サンドボックスプロセスの起動時点のマッチで固定される**（後から作られたファイルは実行中プロセスからは読める。長時間動くウォッチャー・開発サーバーは自分の寿命の間ずっとそのスナップショットを持つ）、**MXC はフォアグラウンドのコマンド終了で残りの子プロセスも止まる**（デタッチした開発サーバー依存のワークフローは要検証）、組織側は `requirements.toml` の `[windows] allow_mxc = false` / `allowed_sandbox_implementations` で強制できる、Windows 10 は best effort で 1809 以降が実質必要、といった前提条件も収載した。**(2) 【自リポジトリ内の矛盾。向きまで逆だった】`mapping/` の「Claude はサンドボックス内ネットワーク制御の細かい設定なし」を訂正** — 実際には `specs/claude/configuration.md` に **`sandbox.network.*` が9キー**（`allowedDomains` / `deniedDomains` / `strictAllowlist` / `allowLocalPorts` / `allowLocalBinding` / `allowUnixSockets` / `allowAllUnixSockets` / `allowMachLookup` / `tlsTerminate`）書かれており、**Codex の `network_access` は on/off の粗いブール**。**「Codex の方が細かい」という評価は逆**で、正しくは「層が違う」（Claude はサンドボックス設定に集約、Codex は権限プロファイル／`[network_proxy]` に分散）。以下は 2026-12-28 巡回時の記録。）

前回: 2026-12-28（**安定版 CLI は 0.180.0（2026-12-23）のまま**。GitHub プレリリースは **0.181.0-alpha.24 → alpha.30** まで進んだが安定版の新リリースはなし。`learn.chatgpt.com/docs/*.md` の**実変更は3回連続でゼロ**（追跡中の全 `.md` がバイト単位で前回と同一、`llms.txt` も同一で索引 449 件に増減なし。`developers.openai.com/codex/changelog` と `learn.chatgpt.com/docs/changelog` の本文も抽出後の `diff` が空＝ビルド ID のみの揺れ）。**したがって今回の成果もすべて積み残しの消化と既存記述の訂正**である。**(1) 【破壊的変更。この回の最重要】`approval_policy = "untrusted"` は廃止された** — 公式 `sandboxing.md` が「no longer support `untrusted` as a selectable approval policy」と明記し、`agent-approvals-security.md` の移行節は**「廃止された設定はクライアントの起動自体を妨げうる」**と警告している。**本リポジトリは specs / mapping / docs の計6ファイル9箇所で `untrusted` を推奨しており、しかも自身の `.codex/config.toml` の `profiles.review` に実際に設定していた**（＝ harness-harness 自身の Codex ハーネスが起動不能になりうる状態だった）。移行先は①`sandbox_mode = "read-only"` ＋ `approval_policy = "on-request"`、または②`approval_policy` を明示せず `[projects."<path>"] trust_level = "untrusted"`。**`untrusted` は「選べる承認ポリシー」から「プロジェクトの信頼レベル」へ移った**。**(2) 環境変数の節（§4）を一次情報 `config-file/environment-variables.md` で全面改訂** — `CODEX_SQLITE_HOME` / `CODEX_CA_CERTIFICATE`（`SSL_CERT_FILE` より優先）/ `CODEX_ACCESS_TOKEN` / ワークロード ID 3種 / インストーラ変数2種 / `RUST_LOG` を新規収載。あわせて**従来書いていた `CODEX_DISABLE_PROJECT_DOC` / `CODEX_QUIET_MODE` / `DEBUG` / `GEMINI_API_KEY` / `GROQ_API_KEY` が公式本文に1件も存在しない**ことを確認し、「依存禁止」に格下げした（削除の主張ではない。公式一覧自身が内部変数を載せないと断っているため）。`CODEX_HOME` は**事前にディレクトリが存在している必要がある**ことも新規収載。**(3) 【権限設計に直結】`codex exec --ignore-rules` を新規収載** — その実行に限り execpolicy `.rules` を読み込まない。**`.rules` を安全の最終防衛線として配るハーネスは、`--ignore-rules` / `--ignore-user-config` / `--yolo` を起動側で塞ぐ前提でなければ担保にならない**。`--thread-source` も新規収載。**(4) 【Linux/WSL2 の前提条件】`bubblewrap` は手動インストールが必要で、`bwrap` 不在時は起動時警告が出るだけでサンドボックスは成立しない** — Windows 側の WSL2 経路に効く。AppArmor の `bwrap-userns-restrict` プロファイル対処も収載。**(5) `--search` の定義を補強** — 4値モードの指定フラグではなく `cached` → `live` の一段上げに固定されたスイッチ。**`--web-search` ほか 0.180.0 の4フラグは4回目の本文未収載を確認**し、今回 `codex-manual.md` に `codex exec` の展開済みオプション表（25 行）を見つけて全行照合した結果、**正準なオプション表に存在しないことが確定**した。以下は 2026-12-27 巡回時の記録。）

前回: 2026-12-27（**安定版 CLI は 0.180.0（2026-12-23）のまま**。GitHub プレリリースは **0.181.0-alpha.18 → alpha.23** まで進んだが安定版の新リリースはなく、**alpha.22 / alpha.23 のリリース本体は本文が空**（PR 一覧なし）。`learn.chatgpt.com/docs/*.md` の**実変更は2回連続でゼロ**（追跡中の全 `.md` がバイト単位で前回と同一、`llms.txt` も同一）。**したがって今回の Codex 側の成果もすべて積み残しの消化と既存記述の訂正**である。**(1) 【訂正。ハーネス保守に直結】`[features] web_search` は非推奨のレガシートグルだった** — 公式 `config-reference` が "Deprecated legacy toggle; prefer the top-level `web_search` setting." と明記しており、**`specs/codex/configuration.md` と `specs/codex/best-practices.md` の `[features]` サンプル2箇所、および `mapping/codex-to-claude.md` が非推奨キーを現行キーとして提示していた**。同様に `features.web_search_cached`（→ `"cached"`）/ `features.web_search_request`（→ `"live"`）も非推奨で、**いずれもトップレベル `web_search` が未設定のときに限りマップされる**。**(2) `--search` ＝ `web_search = "live"` を決着**（`codex-manual.md` と `developer-commands.md` の2ページが一致。3回据え置かれていた疑義）。**`--web-search`（0.180.0 で追加）との関係は依然本文未収載**で、字面が当たるのは changelog 3本のみ。**(3) 【セキュリティ直結】`--yolo`（`--dangerously-bypass-approvals-and-sandbox`）など full access サンドボックス設定下では `web_search` の既定が `"cached"` ではなく `"live"` になる** — ライブページ由来のプロンプトインジェクションに露出するため、**full access を使うハーネスは `web_search` を明示指定すること**。**(4) 各モードの定義を収載** — `"cached"` は OpenAI が維持する Web 結果インデックスから返し**ライブページを取得しない**（公式は「Web 結果は untrusted として扱え」と明記）、`"indexed"` は**検索インデックスがリクエストをゲートするときに限り**外部アクセスを許す。**(5) `tools.web_search` を新規収載** — オブジェクト形式で `context_size` / `allowed_domains` / `location` を取るが、**`allowed_domains` は検索結果のドメインフィルタであって、サンドボックス化コマンドのネットワークドメイン規則とは別物であり、コネクタや MCP サーバーを制限しない**。以下は 2026-12-26 巡回時の記録。）

前回: 2026-12-26（**安定版 CLI は 0.180.0（2026-12-23）のまま**。GitHub プレリリースは **0.181.0-alpha.17 → alpha.22** まで進んだが安定版の新リリースはなし。`learn.chatgpt.com/docs/*.md` の**実変更はゼロ**（追跡中の全 `.md` がバイト単位で前回と同一、`llms.txt` も同一）。**したがって今回の Codex 側の成果はすべて積み残しの消化と既存記述の訂正**である。

**(1) グローバルフラグの未収載 4 件を収載**（`codex-manual.md` 本文より）— **`--strict-config`**（`config.toml` に**そのバージョンが認識しないフィールド**があればエラーにする。既定は黙って無視。**specs が追う「キーの新設・改名・削除」をハーネス側で検出する唯一の公式手段**で、Claude Code 側に同等のフラグはない）／**`--local-provider <lmstudio|ollama>`**（`--oss` のプロバイダ選択。**未指定だと対話的に尋ねられるため非対話の `codex exec` では必須**）／**`--worktree`**（管理 worktree での開始。`resume` / `review` / `--ephemeral` / `--ignore-user-config` と併用不可、ローカル実行必須）／**`--approve-for-me` の別名 `--not-so-yolo`**。あわせて `--oss` の「（Ollama）」という断定を訂正し（実際は LM Studio と Ollama の2択）、`--approve-for-me` の実体が **`on-request` 承認 ＋ `workspace-write` サンドボックスの組み合わせで `--sandbox` / `--yolo` と競合する**ことを収載した。**このフラグが明示的オプトインとして存在すること自体が、2026-12-25 の「自動承認レビューは既定」撤回の裏付けになる。**

**(2) 管理された worktree の実体を収載し、3回据え置かれていた検証観点を決着**（`environments/git-worktrees.md`）— 作成場所は **`$CODEX_HOME/worktrees`**（リポジトリ外なので本リポジトリの `../<repo>-wt-<branch>/` 規約と衝突しない）、**detached HEAD**（起点は選択ブランチの `HEAD`。未コミット変更も適用される）、**同一ブランチの二重チェックアウト不可**（公式の案内は Handoff で Local に移すこと）、**`.worktreeinclude`**（`.gitignore` された設定ファイルを管理 worktree にコピーさせるリポジトリルートのファイル。`AGENTS.override.md` は書かなくても自動コピー）、**既定で最新 15 個を保持し、アーカイブ時と上限超過時に自動削除。削除前にスナップショットを保存し復元できる**。**残る未決は submodule（`private/`）の初期化のみで、本文に記述がない**＝`git submodule update --init --recursive` は引き続き必要と見ておく。詳細は specs/codex/configuration.md §8.1.1

**(3) スラッシュコマンド `/config` と `/app` を新規収載**（従来 specs・mapping のどちらにも存在しなかった）。`/config` はターミナル環境設定（変更は自動保存。**Sessions > Collapse turn details** で完了済みアクティビティを折り畳める）、`/app` は現在のセッションを ChatGPT デスクトップアプリで開き直す（**既収載の `/apps`＝コネクタ閲覧とは別物**）

**(4) 機能成熟度ラベルの5段階を収載**（`feature-maturity.md`）— Under development / Experimental / Beta / Stable / Deprecated。`developer-commands.md` の Maturity 列の読み方であり、**docs/philosophy.md の「実験的機能は積極利用」が Under development を含まないことの公式な根拠**になる。specs/codex/commands.md §2.3.1

**(5) `[tui]` の未収載キー群を収載**（`tui.theme` / `tui.fullscreen_transcript` / `tui.vim_mode_default` / `tui.raw_output_mode` / `tui.collapse_turn_details` ほか。**いずれも対話 TUI 専用で `codex exec` には効かない**ため、詳細は config-reference 参照に留めた）

**(6) 積み残しの確認結果** — `--web-search` は**今回も公式本文に未収載**（グローバルフラグ表にあるのは `--search` のみ）。**host feature policy のキー名も本文に未収載**（`config-reference.md` に `feature_policy` / `host_feature` / `release_stage` を含むキーは存在せず、あるのは `features.*` の個別トグルのみ。次回は `enterprise/managed-configuration.md` を当たる）

以下は 2026-12-25 巡回時の記録。）

前回: 2026-12-25（**安定版 CLI は 0.180.0（2026-12-23）のまま**。GitHub プレリリースは **0.181.0-alpha.14 → alpha.17（2026-12-24）** まで進んだが安定版の新リリースはなし。`learn.chatgpt.com/docs/*.md` の**実変更はゼロ**（追跡中の全 `.md` がバイト単位で前回と同一、`llms.txt` も同一）。`changelog` の HTML はハッシュが動いたがビルド ID 等のノイズのみ（`.md` 版は両 URL とも 404 を再確認）。**今回の Codex 側の成果は新着ではなく、前回の収載の撤回と積み残しの消化である。**

**(1)【撤回】2026-12-24 に収載した「eligible な `workspace-write` セッションが automatic approval review を既定にする」は、CLI には当てはまらない。** 公式本文2ページが一致して **CLI の既定は手動レビュー（`approvals_reviewer = "user"`）のまま**だと明言している（`config-reference.md`: 「The CLI uses `user` unless configuration or policy overrides it. On desktop, Codex defaults to `auto_review`」／`auto-review.md`: 「The CLI asks you to review requests unless your configuration or a managed policy selects another reviewer」）。**#68884 が変えたのはデスクトップ側の既定。** 前回は同じ行に「本文と changelog が真正面から食い違っている（次回要確認）」と自分で書き添えながら、**本文2ページではなく changelog 1行の側を採用して「既存の非対話ハーネスの承認の通り方が変わりうる」という誤った警告まで出していた**。**既存ハーネスへの影響はない。**

**(2) 0.180.0 の新規 `codex exec` フラグ名を特定** — `--service-tier`（#68914）／`--approvals-reviewer`（#68935）／`--web-search`（#68944）。前回は「フラグ名は changelog に記載がない」と記録して1行に畳んだが、**同じ GitHub リリース本体の PR 一覧セクションにフラグ名がそのまま書かれていた**（要約セクションだけ読んで打ち切っていた）。メモリ読み取りの呼び出し単位制御（#68947）だけは PR 一覧にも名前が出ず未特定。いずれも**公式ドキュメント本文は未収載＝changelog 先行のまま**。なかでも **`--approvals-reviewer` は非対話ハーネスにとって重要** — 自動レビューの有無を設定ファイルやプロファイルではなく**呼び出し単位のフラグ**で決められるようになった。

**(3) カスタムプロンプト（`~/.codex/prompts/`）を新規収載し、あわせて非推奨であることを明記**（`specs/codex/commands.md` §1.8）。積み残しの `custom-prompts.md` を突合した結果、**この機構が specs にも mapping にも1行も無かった**一方で、`mapping/` は Claude の `$ARGUMENTS` を「Codex に対応なし」と断定していた。実際には **Claude のカスタムスラッシュコマンドの正しい対応先はスキルではなくカスタムプロンプトで、引数機能はむしろ Codex の方が広い**（`$1`〜`$9` / `$ARGUMENTS` / 名前付き `$KEY` / リテラル `$$` / `argument-hint`）。**ただし公式は非推奨としスキルへの移行を案内している**（明示呼び出し必須・リポジトリ共有不可が理由）ため、新規ハーネスの変換先はスキルを選ぶこと。これにより `mapping/` の `$ARGUMENTS`「対応なし」と、`allowed-tools` / `context: fork` / 動的コンテキストの「未確認」3件も決着した。以下は 2026-12-24 巡回時の記録。）

前回: 2026-12-24（**安定版 CLI 0.180.0（2026-12-23）がリリース**。ハーネス観点の目玉は **(1)【最重要】`codex exec` / `codex review` に `--effort` が追加**（#68370, #68374, #68378）— **従来、非対話実行での推論レベル指定は `-c model_reasoning_effort=...` の設定上書きかプロファイル切替しかなかった**ため、**Claude Code の `--agents` の `effort` / `CLAUDE_CODE_SUBAGENT_EFFORT` に相当する調整口がようやく CLI フラグとして揃った**。ローカル実行に限り `--verbosity` / `--reasoning-summary` も使える、**(2)【既定挙動の変更。要注意】eligible な `workspace-write` セッションが automatic approval review を既定にする**（#68884）— **`-s workspace-write` で回している既存の非対話ハーネスは、フラグを変えなくても承認の通り方が変わりうる**。明示的なレビュアー選択と managed ポリシーは尊重されるので、止めるなら `approvals_reviewer = "user"` か `allowed_approvals_reviewers`。**ただし `sandboxing/auto-review.md` 本文は「CLI の既定は手動レビューで、`approvals_reviewer = "auto_review"` を明示して初めて Auto-review になる」と逆のことを書いており、changelog と公式本文が真正面から食い違っている**（次回要確認）、**(3) 長時間 MCP タスクの追跡と進捗表示**（#68372, #68972）— タスクを返す MCP ツール呼び出しを完了まで追跡し TUI / `codex exec` にライブ進捗を出す。**Claude の MCP events（サーバー発・購読型）とは別機構**で、こちらは自分が呼んだツールの進捗表示にとどまる。`mapping/` の「Codex はプッシュ通知非対応」を限定表現に訂正した、**(4) Linux サンドボックスのシンボリックリンク / バインドマウント越えの権限適用を修正**（#68890, #68907）— 0.179.0 で macOS 側に入った同種の穴塞ぎ（#68036）が Linux にも及んだ。**`allowRead` 制限をシンボリックリンクで迂回できた構成は 0.180.0 未満では塞がっていない**。並行サンドボックス実行が使用中マウントポイントを消す問題も修正、**(5) managed settings の host feature policy 強制**（#68404, #68422, #68431, #68436）— ホスト権限が機能のリリース段階から分離され、**設定レイヤーのマージ前にポリシーが適用される**。`--enable` / `--disable` やプロファイルで実験的機能を開けるハーネスは管理下の組織で設定の重ね合わせ以前に弾かれうる、**(6) 実行中にセッション開始 / 名前・ID でのスレッド再開 / 設定を開く**（#68939）、**(7) 自動コンパクションがターン開始前に入力プロンプト分を勘定に入れるように**（#68618。コンテキスト溢れの低減）、**(8) `/export` が履歴の部分ロード時にメッセージを黙って落とす不具合を修正**（#68976）。**(1)〜(5) はいずれも公式ドキュメント本文に未収載＝changelog 先行**で、フラグ名・キー名は次回巡回で本文入りを確認すること（`reference/commands.md` / `config-file/config-reference.md` / `agent-approvals-security.md` / `app-server.md` は今回いずれもハッシュ一致＝実変更なし）。**Codex 系 `.md` で実変更があったのは `codex-manual.md` 1件のみ**で、内容は **dots の会議メモ機能（Mac のマイク / PC 音声を OpenAI に送って文字起こし。Business は既定オン、Enterprise はプレビュー中オフ）、Enterprise メール体験の更新、プラグイン公開フローの MCP ステージング化（サーバー origin の変更が従来「新規プラグイン作成が必要」だったのが既存プラグイン上でステージ可能に）、Daybreak Red Team の手順刷新**。いずれも **Codex CLI のハーネス設計には効かない**ため specs/codex への反映はなし。あわせて**積み残しの `non-interactive-mode.md` を突合し、`commands.md` の `--output-schema` の説明が誤りだったのを訂正**した — **「ツール出力を検証する JSON Schema」ではなく「最終応答を JSON Schema に適合させる」**（生成の制約であって検証ではなく、対象はツール出力ではない）。**Claude Code 側に相当フラグはない**。以下は 2026-12-23 巡回時の記録。）

前回: 2026-12-23（**安定版 CLI は 0.179.0（2026-12-17）のまま**。GitHub プレリリースは **0.180.0-alpha.16 → 0.180.0-alpha.28（2026-12-22）** まで進んだが安定版の新リリースはなし。**今回は `learn.chatgpt.com/docs/*.md` の実変更がゼロ**（追跡中の全 `.md` ページがバイト単位で前回と同一。`learn.chatgpt.com/llms.txt` も同一で索引へのページ追加・削除なし）。`learn.chatgpt.com/docs/changelog` と `developers.openai.com/codex/changelog` の HTML はハッシュが動いたが、**両者は同一ページ（308 リダイレクト）で差分はビルド ID 等のノイズのみ**。**specs/codex への反映なし。** なお Claude 側のマッピング誤り2件を今回訂正しており、いずれも Codex 側の事実は `specs/codex/` 内で裏が取れた — ①`/fast` は **Codex・Claude の双方にある**（従来 `mapping/codex-to-claude.md` は「Claude に Fast モード切替なし」と誤記）、②`/effort` 相当は **Codex では `/model` がモデルと推論レベルを同じピッカーで扱う**（従来「対応なし」と誤記）。詳細は `mapping/` を参照。）

前回: 2026-12-22（**安定版 CLI は 0.179.0（2026-12-17）のまま**。公式 changelog ページの本文も前回から変化なし。GitHub プレリリースは **0.180.0-alpha.8 → 0.180.0-alpha.16（2026-12-21）**まで進んだが安定版の新リリースはなし。**`.md` 本文で実変更があったのは `codex-manual.md` の1件のみ**で、内容は **ChatGPT Enterprise の「Unified Chat and Work (Beta)」プレビュー管理手順と、iPhone 向け dots プラグイン名の変更（`Contacts` → `Apple Contacts` 等）**。いずれも **Codex CLI のハーネス設計には効かない**ため specs/codex への反映はなし。**一方、changelog とは無関係に、未突合だった `agent-configuration/subagents.md` を突合した結果、`specs/codex/configuration.md` に §1.5「サブエージェント（カスタムエージェント）」を新規収載した** — **`~/.codex/agents/*.toml` / `.codex/agents/*.toml` によるカスタムエージェント、`model` / `model_reasoning_effort` のエージェント単位指定、`[agents]` の5キー、組み込みエージェント `default` / `worker` / `explorer`**。これにより `mapping/` の「カスタムサブエージェントは対応なし」「サブエージェントのモデル指定は対応なし」「サブエージェントは実験的機能」という**3件の誤りを訂正した**。なお**最大の非対称は、Codex のエージェントファイルが `sandbox_mode` / `approval_policy` / `model_provider` / `mcp_servers` を上書きできない**点で、**Claude の `tools: Read, Grep` 相当の読み取り専用レビュアーは Codex では作れない**（親セッションの `sandbox_mode` で担保するしかない）。

前回: 2026-12-21（**安定版 CLI は 0.179.0（2026-12-17）のまま**。公式 changelog ページの本文も前回から変化なし（HTML のハッシュは動くがビルド ID のみの差で、本文・バージョン一覧は同一）。GitHub プレリリースも **0.180.0-alpha.8（2026-12-18）**から進んでいない。**CLI 側に仕様反映すべき変更はなし**。Codex 系 `.md` ドキュメントで実変更があったのは `codex-manual.md` 1件のみで、内容は **MCP ツール結果の `content` フィールドの型が `string または Content[]`（任意）から `ContentBlock[]`（**必須**。無いときは `[]`）に改められた**ことと、参照先が MCP 仕様の tools ページからスキーマ定義へ変わったこと。該当箇所は codex-manual の MCP **コンポーネント / アプリ**作成ガイドの「Tool results」節で、**Codex 向けに MCP サーバーを自作するハーネスは、`content` を省略している実装が仕様違反になる**（モデルとコンポーネントの双方がこのブロック列を受け取る）。あわせて今回は積み残し TODO の消化回とし、**`model_providers.*`（35 キー）を [configuration.md](configuration.md) §1.4.8 として新規収載**（3回分の最優先 TODO を決着）、**`reference/commands.md` / `developer-commands.md` との突合で未収載だったスラッシュコマンド 29 件を [commands.md](commands.md) §1.7 として収載**（こちらも3回分の積み残しを決着）、**`AGENTS.md` のネスト階層が Claude の `paths:` ルールに部分対応することを mapping に反映**（従来「対応なし」としていた誤りの訂正）。以下は 2026-12-20 巡回時の記録。）

前回: 2026-12-20（**安定版 CLI は 0.179.0（2026-12-17）のまま**。公式 changelog ページの先頭エントリも 0.179.0 で変わらず、GitHub プレリリースは **0.180.0-alpha.8（2026-12-18）**まで進行したが安定版の新リリースはなし。**CLI 側に仕様反映すべき変更はなし**。**Codex 系の `.md` ドキュメントは今回も全件バイト単位で同一**（`config-file/config-reference.md` / `agent-configuration/rules.md` / `permissions.md` / `sandboxing.md` / `reference/commands.md` / `hooks.md` / `build-plugins.md` / `build-skills.md` / `app-server.md`）。`learn.chatgpt.com/llms.txt` の差分も Skydive の説明文が「Mac」→「Mac または Windows PC」に変わった1行のみ。以下は 2026-12-19 巡回時の記録。）

前回: 2026-12-19（**安定版 CLI 0.179.0（2026-12-17）がリリース**。TUI 中心だが、ハーネス観点では **(1) サンドボックス化コマンドを「サンドボックス制限なし」で再試行する際に別途の承認が必要になった**（#67933。**承認1回で通る前提の無人運用はここで止まりうる**）、**(2) 読み取り専用のサンドボックス制限がシンボリックリンク経由のディレクトリアクセスでも維持されるようになった**（#68036。`allowRead` 制限の迂回穴が塞がれた）の2点が重要。**(3) `/mcp login` のサーバー名補完**、**(4) Linux ARM64 向け静的リンク ripgrep 同梱（Alpine 対応）**も。あわせて**今回の巡回で `learn.chatgpt.com` 側の未追跡ページ 32 件を新規取得**し、**`.rules` / `prefix_rule()`（Starlark による実行ポリシー）を [configuration.md](configuration.md) §5.5 として新規収載**（3回分の積み残し TODO を決着）、**権限モード（Approve for me / Ask for approval）を §5.6 として収載**、**`SKILL.json` と `agents/openai.yaml` の優先関係の TODO を決着**（公式スキルドキュメントは `SKILL.md` ＋ `agents/openai.yaml` のみを規定。`SKILL.json` は app-server リファレンス限定の経路）。以下は 2026-12-18 巡回時の記録。）

前回: 2026-12-18（**安定版 CLI は 0.178.0（2026-12-15）のまま**。公式 changelog ページの先頭エントリも 0.178.0 で変わらず、GitHub プレリリースは 0.179.0-alpha.5.1 / 0.180.0-alpha.2（2026-12-16〜17）まで進行したが安定版の新リリースなし。**CLI 側に仕様反映すべき変更はなし**。Codex 系の `.md` ドキュメント（`hooks.md` / `build-plugins.md` / `app-server.md` / `build-skills.md`）は**今回いずれもハッシュ一致＝実変更なし**だった。以下は 2026-12-17 巡回時の記録。）

前回: 2026-12-17（**安定版 CLI 0.178.0（2026-12-15）がリリース**。ハーネス観点の目玉は **(1) `codex exec --json` の出力拡充** — 従来欠けていた**ツール呼び出し・フックのプロンプト・サブエージェントの活動**を報告し、**警告にラベルが付いてスクリプト側でエラーと区別できる**ようになった（#66906）。**非対話 Codex をハーネスから叩いて進捗や承認要求を機械判読する設計が初めて成立する**、**(2) `codex exec resume` / `codex exec fork` が保存済みのモデル・プロバイダ・reasoning effort を引き継ぐ**（明示上書きがない限り）。**両者ともパイプ入力を明示プロンプトに追記する**ようになった（#66960 / #67523）。従来は resume のたびに既定モデルへ戻る前提で `--model` を毎回渡していたハーネスは簡素化できる、**(3) `/goal` と `/persistent`** — `/goal` を単体実行してからタスクを送る運用、`/persistent` で Persistent モードのトグル、`Tab` で現在のターンをステアリング（sleep 中でも可）（#67312〜67315）、**(4) Cloud チャットで `$` によるスキル選択**（アップロード済みスキル / 組み込み ChatGPT スキル / インストール済みプラグインのスキル）。Windows でも実験的 `/agents` 統合から Cloud チャットを開けるように、**(5) `/statusline` のカスタム MCP フッターが実験設定・再起動なしで選べるように**（#66774）、**(6) `/status` が対応プロバイダ / ゲートウェイの月次支出を表示**し、上限の 70% / 85% で警告（#66752 ほか）、**(7) 重要な修正** — **チャットの切替 / resume / fork で各チャットの権限とワークスペースフォルダが保持される**ようになり、再接続後に権限変更を確認できない場合はキュー済みプロンプトを保留する（#67507〜67519）。`codex exec` はアクティブな goal のフォローアップターンを待ってから最終回答を返す（#66928）。Unix でローカル MCP サーバーが残した子プロセスをシャットダウン時 / 起動失敗後に停止するように（#66779）、**(8) exec server の既定同時実行が1接続あたり 32 リクエスト**に（ファイル変更と各プロセス標準入力への書き込みは順序保持。#66666 ほか）。GitHub プレリリースは 0.180.0-alpha.2（2026-12-16）まで進行。**あわせて、従来 `.md` が取得できず本文を精査できていなかった Codex スキルドキュメントが `learn.chatgpt.com/docs/build-skills.md` で取得可能になり**（`developers.openai.com/codex/skills.md` が 308 でそこへリダイレクトする）、**specs の重大な誤りを1点訂正した** — **暗黙マッチングの根拠は 0.176.0 以降、既定では `description` ではなく `name`**（初期スキルリストが name / location のみになったため）。`[features] omit_skill_descriptions = false` で description を戻せる。**Codex のスキルは「何をするか」が読める名前にしないと暗黙起動されない**。あわせて同名スキルが**マージされず両方セレクタに出る**こと、**シンボリックリンクされたスキルフォルダに対応**することを §6.4.3 に収載。）

前回: 2026-12-16（**安定版 CLI は 0.177.4（2026-12-12）のまま**。公式 changelog ページの先頭エントリも 0.177.4 で変わらず、GitHub プレリリースは **0.179.0-alpha.4（2026-12-15）**まで進行したが安定版の新リリースなし（0.178.0-alpha.7 も併走）。**CLI 側に仕様反映すべき新機能はなし**。Codex 系の HTML ページ（hooks / build-plugins / app-server / changelog）は例によってビルド ID 等でハッシュが毎回動くため `.md` 版で本文を精査し、**プラグイン同梱フックについて specs 未収載の事実を2点発見して specs/codex/configuration.md に反映**: **(1) プラグイン更新で同梱スクリプトの中身が変われば、フック定義が同一でも再レビューが要求される**（スクリプト差し替えによる無言のポリシー変更を防ぐ設計。ハーネス側でプラグイン更新を自動化する場合、更新後にフックが無効化されたまま走り続けないようレビュー導線を確保すること）、**(2) マニフェストの `hooks` エントリの受理形式**（`./` 始まりのパス / パス配列 / インライン hooks オブジェクト / その配列）と、**定義時は既定の `hooks/hooks.json` が使われなくなる**挙動。なお `learn.chatgpt.com/docs/skills.md` と `config.md` は **404**（`.md` 版が存在しないページがあるため、HTML からの本文抽出が必要）。**app-server.md（約 132KB）の本文精査は今回も未実施で TODO に残置**。前回2026-12-15の巡回要約は下記参照。）

前回: 2026-12-15（**安定版 CLI は 0.177.4（2026-12-12）のまま**。公式 changelog ページの先頭エントリも 0.177.4 で変わらず、GitHub プレリリースは 0.178.0-alpha.6（2026-12-14）まで進行したが安定版の新リリースなし。**CLI 側に仕様反映すべき変更はなし**。巡回で「変化あり」と出た Codex 系の HTML ページ（hooks / build-plugins / app-server / codex-skills）は**ビルド ID 等のノイズで毎回ハッシュが動く**ため、今回は `.md` 版を取得して本文を精査した結果、**前回「ノイズのみ」と判定した hooks / build-plugins に specs 未収載の事実を3点発見し specs/codex/configuration.md に反映**（新規変更ではなく積み残しの解消）: **(1) フックのバックグラウンド実行 `async = true`** — command ハンドラを待たずに処理続行。**同時実行は1セッション8件まで**、開始順と終了順は不一致、セッション終了時に未完了分はキャンセル＆未配送出力は破棄、**`SessionEnd` は常に同期**。**バックグラウンドフックはブロック・承認・書き換えが一切できない**ため、ツールポリシーや権限判断は同期フックで書く必要がある（Claude Code に同等機構はなく Codex 固有）、**(2) 大容量フック出力の spilling と `additionalContextLimit`** — モデルに見せるフック出力は**1件約 2,500 トークン**が上限で、超過分は `<temp_dir>/hook_outputs/<session_id>/<uuid>.txt` に全文保存されモデルには先頭・末尾プレビュー＋パスのみ渡る。`additionalContextLimit`（既定 2500、`0` で無制限）はハンドラごとに独立評価。**ディスクに書かれるためフック出力にシークレットを載せないこと**、`0` は1つのフックがコンテキストを食い尽くし得るので避ける、**(3) プラグインのビジュアルエディタ** — 名前 / 説明の更新・**同梱スキルの追加削除**・スキル instructions とファイルの編集が GUI で可能に。**保存＝アクセス権保有者全員への即時公開**。共有には `Share plugins`、ワークスペース掲載には `Publish plugins to workspace` 権限が必要で、**共有とインストールは別物**。前回2026-12-14の巡回要約は下記参照。）

前回: 2026-12-14（**安定版 CLI 0.177.4（2026-12-12）がリリース。ただしリリースノートなしのパッチ**（GitHub リリース本文は `rust-v0.177.3...rust-v0.177.4` の compare リンクのみ、公式 changelog ページの掲載も「View details」＋ Full Changelog のみで新機能・修正の記載なし）。**仕様に反映すべき CLI 側の変更はなし**。GitHub プレリリースは 0.178.0-alpha.5（2026-12-12）まで進行。あわせて **Codex app 26.1209**（2026-12-10、デスクトップアプリ。サイドバーの Projects メニューから「Collapse all projects」等）が掲載されたが CLI 仕様の対象外。サイト共通ナビは「Using GPT-6.2」→「**Using GPT-6.3**」に差し替わり（GPT-6.3 Astra のバンドルカタログ既定化は 0.177.3 で反映済み）。**docs 側では skills ページに実質的な新事実を3点確認し specs/codex/configuration.md に反映**: **(1) `skills.max_context_tokens`** — 初期スキルリストのコンテキスト予算（既定はコンテキストウィンドウの 2%、不明時 8,000 文字、設定上限 10,000 トークン）。超過時は **description を短縮 → それでも足りなければスキルを初期リストから省略して警告**という挙動で、**スキルの入れすぎが暗黙マッチング候補からの脱落を招く**（Claude Code に同等設定はなく Codex 固有の制約）、**(2) `[skills.bundled] enabled = false`**（信頼済みプロジェクトの `.codex/config.toml` で同梱システムスキルを一括無効化）と `[[skills.config]]` のセレクタ規則（1エントリ1セレクタ、`path` は絶対パスで1ファイル・`name` は同名全スキル、**last match wins**）、**(3) Record & Replay スキルレコーダー**（ChatGPT デスクトップアプリ側の機能。実演からスキルを起草。**Codex CLI 単体では使えない**）。あわせて **同梱スキル表を訂正**: SYSTEM スコープは `skill-creator` / `skill-installer` の2つのみで、`openai-docs` は同梱ではなく `$skill-installer` 導入の Personal スキル。hooks / build-plugins / app-server ページはビルド ID・ナビノイズのみで実質変更なし。前回2026-12-13の巡回要約は下記参照。）

前回: 2026-12-13（**安定版 CLI 0.172.0〜0.177.3**（2026-11-24〜12-11）を一括反映。3週間分のため影響の大きい変更を厳選。**最新安定版は 0.177.3（2026-12-11）**。0.176.1 / 0.177.1 はリリースノートなしのパッチ、0.176.0 は安定版として公開されず。ハーネス観点の目玉は **(1) Cloud の CLI 統合**（0.174.0: `codex --cloud` で Cloud チャット開始・`codex resume --cloud` で再開・`--env <ENV_ID>` で環境指定。0.175.0: **`codex exec --cloud`** でスクリプトから Cloud タスク実行・既存 Cloud スレッド resume・JSON ストリーム出力。**0.175.0 でレガシー `codex cloud` / `codex apply` コマンドを削除**）、**(2) 同期フックの `onFailure: block`**（0.173.0。対応するコマンド / MCP ツールフックで `block` を指定すると `PreToolUse` 検査の失敗がツール実行を止める。**Claude Code の `PreToolUse` ブロックに相当する機構が Codex 側にも揃った**）、**(3) Agent Plugins が `plugin.json` でフックを宣言可能に**（0.175.0。既存のフック承認フローを使用）、**(4) `-c` / `--config` の非推奨化**（0.175.0。レガシー設定キーに限定。他は専用フラグか `config.toml` を使う。**既存スクリプトは要修正**）、**(5) `/status` のタブ化レポート**（0.174.0。ライブ使用量・レート制限・アクティブチャットの確定済み権限。個別フィールド / 全体のコピー可。0.175.0 でカスタムプロバイダのレート制限も表示）、**(6) `/diff` の強化**（0.174.0: チャット横表示とファイル引用の全行ハイライト。0.175.0: サブディレクトリからでも worktree 全体の staged / unstaged / untracked 変更を表示）、**(7) サンドボックスの symlink / junction 対応**（0.174.0。Linux / Windows で同一ディレクトリが symlink / junction 経由で到達可能な場合もファイルシステム制限を強制。read-only チャットの制限が resume をまたいで保持）、**(8) `codex exec` の承認整合**（0.174.0。新規チャットで設定済み approvals を尊重、resume / fork で保存済みポリシーと reviewer を継承。人間 reviewer 必須時は警告し、対話承認が必要なリクエストは拒否）、**(9) リモートプラグインの署名検証**（0.174.0。インストール / 更新時に署名付きアーカイブの digest と署名を展開前に検証）、**(10) MCP 接続の共有が既定に**（0.173.0。`initialize` を最初のリクエストとして要求する旧ローカルサーバーもサポート）、**(11) 管理者によるデーモン更新のブロック**（0.173.0。managed `requirements.toml` / ローカル MDM ポリシーの `features.daemon_updates = false` でスケジュール更新・手動更新の双方を禁止）、**(12) config server の OAuth エンドポイント自動発見**（0.173.0。`config_server.oauth` 省略時）、**(13) 承認 reviewer の個別設定**（0.172.0。connected app ツールごとに `config.toml` で指定）、**(14) Tab によるスラッシュコマンド引数補完**（0.172.0。`/mcp lo` → `/mcp login`）、**(15) `tui.max_conversation_width`**（0.175.0。広い端末で会話とプロンプトボックスの幅を制限）、**(16) カスタムステータスラインの配置制御**（0.173.0。左 / 中央 / 右寄せ・端末幅への均等配置）、**(17) Code Mode の gRPC 移行完了**（0.172.0。`code_mode_host_grpc` 設定は非推奨）、**(18) 同梱 ripgrep が 16.0.0 へ**（0.174.0）。モデル面では **GPT-6.3 Astra がバンドルカタログの既定モデルに**（0.177.3。Amazon Bedrock / Google Vertex AI でも利用可）、**ChatGPT プラグインの `/plugins` 検索と autocomplete メンション**（0.177.0）、**OpenTelemetry シグナルの managed gateway 経由エクスポート**（0.177.0）、**Vim モードの数値カウント（`3w` / `2dd`）と `P` / `X` / `S` バインド**（0.177.0））

前回: 2026-11-21（**安定版 CLI 0.171.0（2026-11-20）がリリース**。目玉は **(1) モデルカタログに GPT-6.2 Sol / Astra 追加**（Sol がカタログ既定に。#62106）、**(2) TUI workspace が既定で有効化**（検索可能なドキュメントプレビュー・画像プレビュー・サブエージェントトランスクリプトをメイン会話の横に表示。#61352 ほか）、**(3) `codex exec --remote <ADDR>`**（既存 app server 上で非対話セッションを開始・再開）、**(4) `/rc` / `/remote`**（TUI からローカル remote control 管理とデバイスペアリングコード表示）、**(5) 非 Vim コンポーザーの undo / redo ショートカット**（添付・大型ペーストの復元含む）、**(6) `/statusline` によるカスタム MCP ステータスライン選択・作成**（`tui_extensions_statusline` 有効時）。修正は、セッション切替・再開時のドラフト / キュー済みフォローアップ / 中断入力の元スレッド維持（#61216）、作業ディレクトリ変更時の permission profile 維持（#61195）、遅延完了イベントが新ターンの承認をキャンセルする問題（#61801）、ターン steering 時の aggregate diff の先行編集保持（#61820）、refresh token なしの ID トークンを発行する IdP での enterprise MCP サインイン（#62129）、スクロール時の文字混入・コンポーザーのカーソルジャンプ・古い端末寸法での再描画（#62139 ほか）。Chores で Rust 1.99.1 へ更新。公式 changelog ページは 0.167 系までで GitHub リリースが先行（本バージョンは GitHub releases 起点で検出）。GitHub プレリリースは 0.173.0-alpha.1（2026-11-20）まで進行。hooks / build-plugins / app-server / codex-plugin-cc ページはサイト JS・tooltip ID のノイズのみで実質変更なし。前回2026-11-19の巡回要約は下記参照。）

前回: 2026-11-19（**安定版 CLI 0.169.1（2026-11-17）と 0.170.0（2026-11-18）がリリース**。**0.169.1** はリリースハイライトなしのメンテナンスリリース（公式 changelog 記載も「No verified release highlights available」のみ）。**0.170.0** の目玉は **(1) TUI の realtime 音声通話に WebRTC ネゴシエーション対応**（#61172）、**(2) OpenTelemetry HTTP エクスポータの認証ヘッダ自動リフレッシュ**（#61028）、**(3) 環境をまたいで同名の MCP サーバーを使う実験的対応**（#60905）。修正は、過大 WebSocket リクエストの HTTP への即時フォールバック（不要リトライ削減。#60840/#60841）、MCP OAuth クレデンシャルのキャンセル・ログイン・ログアウト時の競合修正（#60849/#60981）、Cloud 会話の自動再接続改善とクライアント再接続時のアクティブ recovery turn 維持（#60969/#61014）、Windows のファイル置換・サンドボックス権限維持・ランタイム登録復旧（#60872/#60943/#60944）、権限更新と子スレッドが既存サンドボックス制約を失う問題（#60936/#61134）、ファイル検索の重複結果除去と空白含みクエリのスレッド検索スニペット修正（#60845/#60846）。docs では sandbox ドキュメントが permission profiles とファイルシステムルールの説明に更新（#61133）。GitHub プレリリースは 0.172.0-alpha.1 / 0.171.0-alpha.13 まで進行。hooks / build-plugins / app-server / skills ページはナビノイズのみ（「Using GPT-6.2 Astra」→「Using GPT-6.2」、ナビに Google Cloud 追加）。前回2026-11-18の巡回要約は下記参照。）

前回: 2026-11-18（**新安定版なし。0.169.0 のまま**（公式 changelog ページの掲載エントリに変化なし）。GitHub プレリリースは 0.171.0-alpha.12（2026-11-17）＋ 0.170.0-alpha.4.1 まで進行。docs 側の実質更新は2点: **(1) hooks ページに `hooks.json` 探索スコープ表の明文化** — System（macOS / Linux `/etc/codex/hooks.json`、Windows `%ProgramData%\OpenAI\Codex\hooks.json`）/ User（`$CODEX_HOME/hooks.json`）/ trusted project（`.codex/hooks.json`）の4スコープ。standalone `hooks.json` は `config.toml` 併設なしでも発見され、プロジェクトレイヤーは trusted のみロード（user / system は untrusted でも有効）、linked git worktree はメインチェックアウト側から読める（specs/codex/configuration.md に反映）、**(2) app-server ページに stdio トランスポートのコード例追加**（会話開始の TypeScript 例等。仕様変更なし）。サイト共通ナビの「Using GPT-6」が「**Using GPT-6.2 Astra**」に差し替わっており、新モデル GPT-6.2 Astra の案内ページが追加された模様（CLI の安定版リリースとは独立）。前回2026-11-17の巡回要約は下記参照。）

前回: 2026-11-17（**新安定版なし。0.169.0 のまま**（公式 changelog ページの掲載エントリに変化なし。差分はサイト共通ナビの変更〔モデル一覧への CSAM classifier 追加、スキルカタログのカテゴリ再編「Explore / Collections」→「Home / All + 12 カテゴリ」〕のみ）。GitHub プレリリースは 0.171.0-alpha.8（2026-11-16）まで進行。**app-server ドキュメントに実質更新**: `model/list` に `modelProvider` パラメータ（省略時はサーバー起動時に選択された既定プロバイダ。未設定プロバイダ指定は `-32600` + `data.type: modelProviderNotConfigured`）、**設定済み gateway へのプロバイダ別サインイン**（クライアントが初期化時に `capabilities.explicitGatewayOauth: true` を宣言→接続ごとに認証付きリクエスト送信前に `account/gatewayOAuth/read` を成功させる。デバイスコードサインインは read が `supportsDeviceAuth: true` を返すことを確認後、同じ `modelProvider` で `account/gatewayOAuth/login` に `deviceAuth: true`。`prompt` が null ならサーバーが資格情報を再利用/更新済み、そうでなければ `prompt.verificationUrl` / `prompt.userCode` を表示し、同一 `loginId` の `account/gatewayOAuth/changed` で成否通知を待つ）。hooks / build-plugins ページはナビノイズのみ。前回2026-11-16の巡回要約は下記参照。）

前回: 2026-11-16（**新安定版なし。0.169.0 のまま**（2026-11-15 / 11-16 両巡回とも公式 changelog ページに 2026-11-13 の 0.168.0 / 0.169.0 より新しいエントリなし）。GitHub プレリリースも 0.171.0-alpha.5（2026-11-14）のまま進行なし。GitHub releases API のハッシュ変化はダウンロード数等のノイズのみ。前回2026-11-14の巡回要約は下記参照。）

前回: 2026-11-14（**安定版 CLI 0.168.0 と 0.169.0 が同日リリース**（ともに 2026-11-13）。**0.168.0** の目玉は **`features.tui_workspace`**（メインチャットの横にサイド会話を表示。divider でリサイズ、`leader z` でズーム）、**Sessions → Model providers からモデルプロバイダを閲覧し新規チャットの既定を選択**、**音声対応モデルでの録音添付**、**`features.image_generation_animation`**（アニメGIF生成・編集。フレーム数・タイミング制御付き）、**`tui.notification_method = "osc777"`**（ターミナル通知。承認通知は長いコマンドプレビュー付きでターミナル入力とネットワークアクセス要求を区別）、tmux（Ghostty / Kitty + `allow-passthrough all`）での画像プレビュー。Chores で **`features.multi_agent` の明示設定に警告が出るようになり、サブエージェントツールの無効化は `agents.enabled` に移行**。**0.169.0** の目玉は **terminal workspace の複数サイドチャットタブ**（キーボード / マウスで切替、再起動後に保存済みローカルサイドチャットを再開）、**agent command center のタスク検索**（名前・プロンプトプレビュー・作業ディレクトリ）、**フルスクリーントランスクリプトの Collapse turn details**、**ターミナルからのカスタムモデルプロバイダ追加・編集**（SSH / ブラウザなし環境向けのデバイスコード対応）、**opt-in Cloud 接続の強化**（macOS / Linux で画像送信・モデル / effort 選択・Cloud 会話のアーカイブ / 復元）、`Ctrl+S` での診断 ZIP ローカル保存。重要修正: **`codex exec` が未信頼ディレクトリでプロジェクト設定と MCP サーバーを `--sandbox workspace-write` でも無効のまま維持**（信頼を保存するには `codex exec` / `codex review` に `--trust`）、「Yes, clear context and implement」が承認済みプラン全体を新セッションに引き継ぐように。SQLite 3.54 更新、プラグインマーケットプレイスのアップグレードがディスク上の Git オブジェクトを再利用。公式 changelog ページにも 0.168.0 / 0.169.0 掲載済み。GitHub プレリリースは 0.171.0-alpha.2（2026-11-13）まで進行。learn.chatgpt.com の hooks / build-plugins / app-server ページはビルドIDノイズのみ。前回2026-11-13の巡回要約は下記参照。）

前回: 2026-11-13（**安定版 CLI 0.167.2**（2026-11-11）リリース。内容は1件のみ: **Google Cloud Vertex AI でツール更新のインクリメンタル送信が既定有効に**（opt-out は `config.toml` の `[features]` に `incremental_tools_legacy_gcp = false`。#60617 / #60848）。公式 changelog ページにも 0.167.2 掲載済み。あわせて **ChatGPT for iOS 1.2026.307**（2026-11-10）掲載: フルスクリーンコンポーザーへの画像・ファイルのペースト、送信済みプロンプトからのファイル添付オープン、Windows ホストのフォルダピッカーでのドライブ切り替え、注釈メモの音声入力、iPhone Duo でタスクリスト非表示のまま現在タスク継続等。GitHub プレリリースは 0.170.0-alpha.2（2026-11-12）まで進行。前回2026-11-12の巡回要約は下記参照。）

前回: 2026-11-12（**安定版 CLI 0.167.1**（2026-11-10）リリース。差分はコミット2件のみ: 通常の OpenAI Responses への opt-in incremental tools 追加（#59832）とレガシー incremental tools の Amazon Bedrock プロバイダ限定化（#60040）。GitHub リリースノート本文は空（compare リンクのみ）、公式 changelog ページには 0.167.1 掲載済み（記載は「bug fixes and improvements」のみ）。GitHub プレリリースは 0.169.0-alpha.11（2026-11-11）まで進行。hooks ドキュメントはクラウドオーケストレーション節の見出し再構成（Hooks with cloud orchestration / Managed hooks in local Codex に分割、ハンドラは workspace admin が Agent Security で設定という表現追加）のみで新事実なし、build-plugins / app-server / codex-plugin-cc はノイズ。前回2026-11-11の巡回要約は下記参照。）

前回: 2026-11-11（安定版・SDK とも新リリースなし。安定版 CLI は 0.167.0 のまま、GitHub リリースタグは 0.169.0-alpha.7（2026-11-09）と 0.167.0-alpha.4.1（2026-11-09）までプレリリースのみ進行。公式 changelog ページ・hooks / build-plugins / app-server ドキュメントの差分は特集記事の差し替え（Astra → ModRetro Chromatic）のみで実質変更なし。前回2026-11-10の巡回要約は下記参照。）

前回: 2026-11-10（安定版・SDK とも新リリースなし。安定版 CLI は 0.167.0 のまま、GitHub リリースタグも 0.169.0-alpha.3（2026-11-07）から進行なし。公式 changelog ページの最新エントリも 0.167.0（2026-11-06）で変わらず。hooks / build-plugins / app-server ドキュメントのハッシュ変化はビルド ID 等のノイズのみ（hooks の 14 イベント・Plain-text aliases 等は 2026-11-09 反映済み内容と一致）。前回2026-11-09の巡回要約は下記参照。）

前回: 2026-11-09（安定版・SDK とも新リリースなし。安定版 CLI は 0.167.0 のまま、GitHub リリースタグは 0.169.0-alpha.3（2026-11-07）までプレリリースのみ進行。公式 changelog ページの最新エントリも 0.167.0（2026-11-06）から変わらず（ビルド ID 等のノイズのみ）。前回2026-11-07の巡回要約は下記参照。）

前回: 2026-11-07（**CLI 0.167.0 安定版**（2026-11-06）を反映。目玉は **`codex agents --no-daemon`**（デーモンなしで agent command center を起動。command center とセッションピッカーに未読結果マークも追加）、**ターミナルセッションピッカーからの接続済みバックエンド切り替え**（切り替え時にドラフト保持）、**作文中のローカル画像添付プレビュー**（対応端末。transcript のクリック可能パスから閲覧済みローカル画像も開ける）、**`gcp_setup_wizard`**（「Sign in another way」配下に API キー・クラウドプロバイダ選択肢を集約。有効化すると Google Cloud Vertex AI を Application Default Credentials または credential ファイルでセットアップ）、**`/experimental` からの macOS / Windows システムプロキシ設定オプトイン**、**承認プロンプト表示中の transcript 内パッチ詳細展開**。修正はモデルプロバイダ切り替え後も保存チャットが表示され続ける（resume 不可チャットは transcript 閲覧＋編集可能プロンプトで新チャット継続）、`Ctrl+L` が表示クリアのみで履歴は `Ctrl+T` から参照可、先頭 `!` が露出するテキスト削除でもチャットモードの通常ドラフト維持、ネットワーク承認プロンプトのリクエスト終了時クローズ＋同一エンドポイントへの並行リクエストの逐次プロンプト化、長時間 realtime V3 会話の完了済み音声のチャット履歴保存、自動コンパクションが失敗レスポンスの保持出力・トークン使用量欠損レスポンスを考慮。docs は app-server README に `[permissions.network]` の managed ネットワーク制約と fresh human approval を要する `prompt-user` コマンドルールを記載。GitHub リリースタグは 0.168.0-alpha.7（2026-11-05）まで進行。公式 changelog ページにも 0.167.0 掲載済み。前回2026-11-06の巡回要約は下記参照。）

前回: 2026-11-06（安定版・SDK とも新リリースなし。安定版 CLI は 0.166.0 のまま、GitHub リリースタグは 0.168.0-alpha.3（2026-11-05）までプレリリースのみ進行。公式 changelog ページの最新エントリも 0.166.0（2026-10-29）から変わらず（ビルド ID 等のノイズのみ）。前回2026-11-05の巡回要約は下記参照。）

前回: 2026-11-05（安定版・SDK とも新リリースなし。安定版 CLI は 0.166.0 のまま、GitHub リリースタグは 0.168.0-alpha.1（2026-11-04）までプレリリースのみ進行。公式 changelog ページの最新エントリも 0.166.0（2026-10-29）から変わらず（サイトのテーマトグル追加等の chrome 変更のみで掲載内容に変化なし）。前回2026-11-04の巡回要約は下記参照。）

前回: 2026-11-04（安定版・SDK とも新リリースなし。安定版 CLI は 0.166.0 のまま、GitHub リリースタグは 0.167.0-alpha.4（2026-11-03）までプレリリースのみ進行。公式 changelog ページの最新エントリも 0.166.0（2026-10-29）から変わらず（掲載バージョン一覧に変化なし、ビルド ID 等のノイズのみ）。前回2026-11-03の巡回要約は下記参照。）

前回: 2026-11-03（安定版・SDK とも新リリースなし。安定版 CLI は 0.166.0 のまま、GitHub リリースタグは 0.167.0-alpha.3（2026-11-01）までプレリリースのみ進行。公式 changelog ページの最新エントリも 0.166.0（2026-10-29）から変わらず、アナウンスの新着なし。codex-plugin-cc はスター数等のノイズのみ（最終 push は 2026-07-08 のまま）。前回2026-10-31の巡回要約は下記参照。）

前回: 2026-10-31（**CLI 0.166.0 安定版**（2026-10-29）を反映。目玉は **キーボード駆動のトランスクリプト選択**（単語・行・ページ単位の移動、検索統合、ショートカット設定可）、**GPT-6.1 Terra がバンドル / Vertex AI / Amazon Bedrock のモデルカタログに追加**（0.165.0 ではバンドルのみだった）、**`codex queue --resume`**（メッセージキュー後のアンロード済みスレッド再開）、**TUI の safety-block 説明の明確化＋選択可能な安全な後続プロンプト提案**、**`codex doctor --network-only`**（設定・接続・WebSocket に絞った診断）、非同期の質問・選択肢・回答・トランスクリプト返信での Markdown レンダリング統一。修正は resume / fork 時の承認・権限設定の保持、kill された composer テキスト復元時のローカル画像添付保持、親スレッド unarchive 時の子孫スレッド復元、app-server スレッドの起動・終了レース、TUI 再接続リカバリ（オフライン時の `/quit` / `/exit` 含む）、**resume / fork をまたぐ reasoning トークン集計の保持**（早すぎる compaction を防止）。Chores で **standalone executor を正規の CLI / app-server リリースパッケージに同梱**、ビルドを Node.js 24.22.1 / Rust 1.95.0 に統一。公式 changelog ページにも 0.166.0 掲載済み。ChatGPT for iOS は 1.2026.286 のまま、その他アナウンスの新着なし。hooks / build-plugins / app-server / skills / codex-plugin-cc 各ページはビルド ID・スター数等のノイズのみで実質的変更なし。前回2026-10-29の巡回要約は下記参照。）

前回: 2026-10-29（**CLI 0.165.0 安定版**（2026-10-27）を反映。目玉は **組み込み Google Cloud Vertex AI プロバイダ**（`model_provider = "gcp"`）、**GPT-6.1 Terra のモデルカタログ追加**（2026-10-26 アナウンスの画像理解・computer use 特化モデル）、**会話中の reasoning effort 変更が対応モデルで既定有効に**、**memory v2 が新規プロファイルで既定有効＋外部エージェントのメモリインポート対応**、**セッションピッカーのリポジトリフィルタ＋agent command center のディレクトリグルーピング**（リンク済み worktree 横断のナビゲーション改善）、**app-server API に実験的 attached thread forks**。修正は新規 TUI セッションのサーバー既定 approval reviewer 尊重、実行設定が不正でも TUI 設定の編集・即時適用維持、ローカル response future 破棄時のリモート MCP ツールリクエストキャンセル、割り込み / Plan モード切替後にキュー済みエージェントメッセージが作業を再開してしまう問題、プロバイダの model-not-found エラーのリトライ停止（エラーメッセージ保持）、**マーケットプレイス URL 検証の抜け穴**（許可パターンと照合したホストと別ホストに Git が接続し得た。セキュリティ修正）。GitHub リリースタグは 0.166.0-alpha.5（2026-10-28）まで進行。公式 changelog ページにも 0.165.0 掲載済み。ChatGPT for iOS は 1.2026.286 のまま新着なし。前回2026-10-28の巡回要約は下記参照。）

前回: 2026-10-28（安定版・SDK とも新リリースなし。安定版 CLI は 0.164.0 のまま、GitHub リリースタグは 0.166.0-alpha.2（2026-10-27）までプレリリースのみ進行。公式 changelog の新着は **ChatGPT for iOS 1.2026.286**（2026-10-22）のみ: composer 上部のバックグラウンドコマンドピル（対応リモートホストで実行中コマンドの閲覧・停止）、`@` による他の接続ホストのチャット参照、未回答の質問がターン後・チャット再オープン後も保持、使用量上限の説明とリセット時刻のチャット内表示、レスポンスタイムアウト後にプロンプトが失敗したように見える問題の修正等。hooks / build-plugins / app-server / codex-plugin-cc 各ページはビルド ID・スター数等のノイズのみで実質的変更なし（codex-plugin-cc の最終 push は 2026-07-08 のまま））

前回: 2026-10-26（**CLI 0.163.0 安定版**（2026-10-15）と **CLI 0.164.0 安定版**（2026-10-23）を反映（10/11 以降巡回が止まっていたため 2 リリース一括）。0.163.0 の目玉は **ミッドターンステアリング**（応答中のフォローアップ送信で即時誘導。ターン中断は実行中 Code Mode セルとネストされたツール呼び出しも停止）、**`/config` の検索可能な設定 UI**（カテゴリ横断検索・即時変更・再起動要否表示）、**`/keymap` のリーダーキー設定**（既定 `Ctrl+X`。音声ミュートは `F9` へ移動）、**独立した読み取り専用ツールの並列実行**（skill / memory / 会話履歴ルックアップ含む）、**`/daemon` からの managed バックグラウンドサーバー再起動**、**Daybreak が対象アカウントで既定有効に**（`codex exec` は OpenAI API キーでも選択可）。Chores で **バンドルのパッチ済み `zsh` を廃止し標準シェル executor へ**（旧シェルフラグ使用時は移行通知）。修正は保存スレッド resume の権限・ネットワーク承認復元、ネットワークプロキシの DNS ルックアップ前権限チェック＋重複 `Host` ヘッダ拒否＋credential エイリアスによる inspection hook 迂回防止、`/side` でのサイド会話復帰、Windows の `Ctrl+V` / `Shift+Insert` テキストペースト等。docs は GPT-6 ファミリー移行ガイダンス拡充・Linux サンドボックスの bubblewrap（ファイルシステム分離）/ seccomp（syscall フィルタ）明記。0.164.0 の目玉は **`/presets`**（再利用プロンプト / スラッシュコマンドを 10 個の番号付きスロットに保存・キーボードメニュー）、**`/model` / `/permissions` のインライン引数**（モデル・reasoning effort・速度・権限プロファイルを直接設定）、**フルスクリーントランスクリプトの画像プレビュー**（Kitty / Sixel 対応端末）、**enterprise MCP 接続の Codex アカウントグラント / 専用サインイン認証**（シークレット必須 OAuth クライアント含む）、**リモート Bash / Zsh スナップショットセッションでの credential マスキング**（カスタムプロバイダ由来含む）、**Amazon Bedrock セットアップウィザードの既定有効化**。修正は compaction 失敗時の部分サマリ混入防止＋バックグラウンド compaction 失敗のフォールバック、圧縮済み履歴の resume 検出＋保存スレッド設定の復元、Windows プロキシ認証（Negotiate / NTLM）、複数サブコマンドレベルの `-c` / `--config` 保持、キュー済みプロンプトの権限選択待ち、サンドボックス強化（macOS の大文字小文字違いメタデータパス・実行ファイル解決の差し替え可能 symlink）。**アナウンス: GPT-5.5 が 2026-10-14 に ChatGPT サインインの Codex から退役**（API キー認証は影響なし。`gpt-6.1-sol` へ移行）、**Composer predictions**（2026-10-09。デスクトップアプリの次メッセージ自動補完提案。Pro プラン 18 歳以上ベータ）、**Codex app 26.1007**（2026-10-08）。GitHub リリースタグは 0.165.0-alpha.1（2026-10-23）まで進行。前回: 2026-10-11（**CLI 0.162.1 安定版**（2026-10-09）を反映。バグ修正のみの小規模パッチ: ①非同期の質問が複数行を含むと TUI がクラッシュする問題の修正（改行と完全なハイパーリンク先を保持）、②実行中バックグラウンドサーバーの feature 設定と CLI 既定値の差異による起動失敗の修正（互換性チェックは明示的なコマンドライン feature オーバーライドにのみ適用）。GitHub リリースタグは 0.163.0-alpha.5（2026-10-10）まで進行。前回: 2026-10-10（**CLI 0.162.0 安定版**（2026-10-08）を反映。目玉は **managed Git worktree の作成・一覧ツール**（信頼済みローカルプロジェクト、worktrees 機能有効時。TUI から利用可）、**agent Command Center のタスクピン留め**（`p` キー。サーバー対応時は共有 Pinned グループに保持）、**`/copy` によるトランスクリプトブロックのナビゲート＋コピー・`Ctrl+Insert` での選択コピー・`tui.mouse_scroll_speed`**、**承認ヘッダ・質問・MCP プロンプト・警告・バナー等の URL クリック可能化**（行またぎのリンク含む）、**カスタム Responses 互換プロバイダの capability オーバーライド**（live web access・remote compaction の設定可能化）、**Code Mode の opt-in ランク付き tool search ＋ promise 結果を解決順にストリームする JS ヘルパー**。修正はサーバー側モデル / reasoning-summary 既定の新規 TUI スレッドへの適用（明示的な起動オーバーライドは維持）、`apply_patch` の既存 CRLF 行末のオプトイン不要な保持、Linux サンドボックス起動（複数 denied files）＋書き込み可能な sandbox-construction 実行ファイルの拒否＋ripgrep 設定による deny-glob マスク弱体化防止、Windows 10 の通常ドライブレターアクセス復旧＋サンドボックス temp 権限の子プロセス環境一致、Responses / WebSocket リトライの `Retry-After` 尊重、PowerShell 7 モジュールパス存在時の Windows PowerShell インストールのチェックサム検証。Chores で Windows リリースに署名付き PowerShell インストーラ同梱、旧安定版 / プレリリースが新しい安定版のダウンロードターゲット / インストーラエイリアスを置き換えない保全。GitHub リリースタグは 0.163.0-alpha.4（2026-10-09）まで進行。前回: 2026-10-08（**CLI 0.161.0 安定版**（2026-10-07）を反映。目玉は **GPT-6.1 Sol がバンドル / Amazon Bedrock カタログの既定モデルに**、**Bedrock の multi-agent V2・Ultra reasoning 対応（Mantle は AWS GovCloud リージョンも受理）**、**`/mcp login <name>`**（アクティブな端末セッションから MCP サーバーへサインイン）、**音声会話のマイク / スピーカー / 入力チャンネル選択**（設定はローカル保存）、**Daybreak の opt-in 制化**（`--enable cli_daybreak` または `features.cli_daybreak=true` が必須。`daybreak=true` 単独では不十分。既定ではコントロール・インジケータ非表示、`/daybreak` 不可、保存済み Daybreak スレッドでも自動 Cyber ルーティングなし。opt-in ルーティングには対象 ChatGPT サインイン・OpenAI プロバイダ・モデル / プログラムのサポートが必要）、**`codex exec --cyber-access-program` / TS SDK `cyberAccessProgram`**（ターン単位の Cyber アクセスプログラム選択。`cli_daybreak` 無効でも exec の明示オーバーライドは可能で保存済み選択は変更しない）。修正は承認済み filesystem escalation が denied reads / ネットワーク制限を保持したまま広い書き込みを付与可能に＋バックグラウンドタスクの起点ターン権限保持、明示的 launch permissions の端末再接続・新セッション維持（implicit なクライアント設定がサーバー / 保存スレッドの web-search 設定を上書きしない）、ペースト検出期限切れ後の Enter 送信（Vim insert モード含む）、thread resume の最新コミット済み履歴反映＋SQLite 破損の早期検出とバックアップ保全、Responses リトライ / WebSocket→HTTP フォールバックのサーバーリトライガイダンス尊重、昇格 Windows 端末セッションの embedded サーバー起動＋sandboxed PowerShell の保護ユーザープロファイル下相対パス保持。docs は認証ガイダンスが keyring ストレージを考慮する記述に（credential が常に `auth.json` にある前提を廃止）。同日 **ChatGPT for iOS 1.2026.272**（ページプレビューのインライン表示、Codex タスクリンクの iOS 直接オープン、composer のプラスメニューに Plugins 統合エントリ、承認ピッカー再設計等）。GitHub リリースタグは 0.162.0-alpha.18（2026-10-07）まで進行。前回: 2026-10-07（**CLI 0.160.1 安定版**（2026-10-05）を反映。明示的に remote 環境変数を設定した remote stdio MCP サーバー起動時に `SYSTEMROOT` / `TEMP` / `TMP` を保持する Windows 向けバックポート修正（Unix ホストが Windows executor の起動環境を維持）のみの小規模パッチ。公式 changelog ページにも 0.160.1 と ChatGPT for iOS 1.2026.267（2026-10-02。ホーム画面/ロック画面ウィジェットでのタスク・使用量表示、キーボード維持設定、worktree 作成のストレージ設定尊重等）が掲載。GitHub リリースタグは 0.162.0-alpha.16（2026-10-05）＋0.161.0-alpha.13.1（2026-10-06、0.161 系バックポート）まで進行。ドキュメントの実質的変更: **hooks ページに managed remote MCP hooks の節を追加**（Work Cloud（ローカルアクセスあり）等はクラウドオーケストレーター上の admin 管理リモート MCP hooks を使用。command/prompt/agent ハンドラ・ローカル定義 hooks・SessionEnd MCP hooks はクラウドオーケストレーションでは非対応。PreToolUse コールバックのエラー/タイムアウトはツールをブロックせず hook 失敗になる点、MCP hooks は Compliance API の完全な監査証跡ではない点を明記）、**app-server ページに認証ガイダンス追加**（app-server 認証は商用・ホスト型サービスでは従来から不許可。Sign in with ChatGPT への移行を推奨）＋例示モデルを `gpt-6.1-sol` へ更新（model/list の返却値を使いハードコードしない旨も追記）、**build-plugins ページが Plugin Creator によるノーコード作成ガイドへ全面改稿**（プラグイン＝apps・skills またはその両方。**ChatGPT Enterprise の Custom GPTs は退役しプラグインへ移行**）。前回: 2026-10-03（**CLI 0.160.0 安定版**（2026-10-01）を反映。目玉は **Guardian レビューの opt-in 機能拡張**（過去のユーザー指示の取得・エージェントハンドオフのコンテキスト取り込み）、**プロジェクト外セッションの workspace 既定起動**（ポリシー許可時）＋**resume 時の保存済み権限の復元**、**agent command center の「Show more」**（過去タスクのキーボード操作可能な遡り閲覧）、Linux X11 フルスクリーンの中クリックペースト。修正は再接続後の未送信キューメッセージ再開（重複送信防止）、TUI のプロバイダ / reasoning-summary / verbosity 設定保持と resume / fork 履歴の正確化、Windows サンドボックスの PowerShell フォールバック・長パス ACL 修復・コンソールウィンドウ抑止、起動中環境のサブエージェント保持、SQLite ストール防止と初期化エラーの表面化、明示的プロバイダモデルカタログの不要バンドルモデル除去。Chores としてプラグインマニフェストのパースキャッシュ＋リモートプラグインの HTTP 接続再利用、ログ DB 未使用領域のバックグラウンド回収。ドキュメントではプロバイダ認証情報のストレージバックエンド利用と `env_key` の明確化。公式 changelog ページにも 0.160.0 が掲載済み（0.159.3 は引き続き未掲載）。GitHub リリースタグは 0.162.0-alpha.7（2026-10-02）まで進行。前回: 2026-10-02（**CLI 0.159.3 安定版**（2026-09-30）を反映。ChatGPT サインインの対象ローカルセッションにアカウントセキュリティ設定（security setup）完了を促すオプションのリマインダー表示を追加するのみの小規模リリース。公式 changelog ページは本巡回時点で 0.159.2 が最新のまま（0.159.3 未掲載）。GitHub リリースタグは 0.161.0-alpha.13（2026-10-01）まで進行。前回: 2026-10-01（**CLI 0.159.1 / 0.159.2 安定版**（ともに 2026-09-29）を反映。0.159.1 は **GPT-6.1 Sol をバンドルカタログおよび Amazon Bedrock Mantle / Runtime カタログの既定モデルに設定**。0.159.2 は Windows でバックグラウンドプロセス・サンドボックスコマンド起動時にコンソールウィンドウが点滅する問題の抑止のみ。公式 changelog にも両リリースと **GPT-6.1 Sol のエントリ**（Astra に近い性能を低コストで。コード・アプリ・ドキュメント横断の反復的・長時間作業向け、識別子 `gpt-6.1-sol`）が掲載された。GitHub リリースタグは 0.161.0-alpha.4（2026-09-30）まで進行。前回: 2026-09-30（**CLI 0.159.0 安定版**（2026-09-29）を反映。目玉は **opt-in `instant_interrupt`**（モデル応答中・長時間 code-mode 呼び出し中でも新規入力で即座にステアリング可能）、**新規セッションのコンパクトなウェルカム画面＋一貫したヘッダ＋ターン中/後のヒント表示**、**warnings viewer の改善**（閉じると閲覧済み警告を消化、`k` で個別保持）、**プラン実装判断中のトランスクリプトスクロール**、**ネイティブ Mermaid レンダリングの flowchart 対応拡大**、**app-server のスレッド履歴ページネーション（特定アイテム起点）**。廃止: **自動フォローアッププロンプト提案と `tui.prompt_suggestions` 設定を削除**、**バンドル `plugin-creator` スキルを削除**。修正は Windows の MCP サーバー / code-mode ホスト / パイプ子プロセスの迷いコンソールウィンドウ抑止（制限付きランチャーでは embedded モードへフォールバック）、トランスクリプト選択コピーの Markdown テーブル・書式・空白保持＋対応端末での自動コピー拡大、空セッションのドラフト保持＋初ターン前のスレッドアーカイブ、ChatGPT ブラウザサインインの信頼性、承認済みコマンドの明示的ファイルシステム拒否維持＋書き込み可能ルート下の **`.aws` ディレクトリの既定保護**、ネットワーク有効サンドボックス / プロキシ必須リモート環境での macOS TLS 修正など。**同日アナウンス（2026-09-29）: GPT-6.1 Sol（`gpt-6.1-sol`）が Codex / ChatGPT Work に追加** — Astra に近い性能をより低コストで提供し、コード・アプリ・ドキュメント横断の反復的・長時間作業向け（プラン・クライアント・ワークスペース設定により利用可否が異なる）。また GPT-5.5 退役（2026-10-14）の移行ガイダンスが「`gpt-5.6-sol` へ切り替え」から「プランとクライアントで利用可能な代替を選択（Models の GPT-5.5 retirement 参照）」に変更された。前回: **CLI 0.158.0 安定版**（2026-09-28）を反映。目玉は **フルスクリーン TUI の copy-on-select / 右クリックペースト設定**（コピーしたトランスクリプト選択は Markdown 書式を保持）、**`codex mcp add --oauth-client-secret`**（事前登録 OAuth クライアントシークレットが必要な MCP サーバーへの接続対応）、**exec-server 直結 WebSocket のベアラートークン認証**（app-server 経由設定含む）、**画像生成・編集の透過背景明示指定＋ファイルベース会話画像の編集受理**、**昇格権限で実行するコマンドの terminal input approval デフォルト有効化**（runtime-only グラントによる不要レビューは解消）。修正は Windows サンドボックス（通常の Windows 10 パス・保存済み認証情報拒否・大型権限ポリシー）、Linux サンドボックス起動（ネスト書き込み可能ルート）と Git メタデータ保護維持、macOS パッチ操作のシステムパスエイリアス承認認識、**承認レビューが新規ユーザー入力到着時にリトライされ状態質問で保留アクションが自動中断されなくなる修正**、Mermaid の引用ラベル・アンパサンド対応など。GitHub リリースタグは 0.159.0-alpha.13（2026-09-28）まで進行。前回: **CLI 0.157.1 安定版**（2026-09-26）を反映。Chores のみのパッチリリースで、公式リリースノートにも実質的な変更記載なし（「Release highlights could not be determined」表記）。GitHub リリースタグは 0.159.0-alpha.5（2026-09-26）まで進行。前回: **CLI 0.157.0 安定版**（2026-09-25）を反映。目玉は **GPT-6 Sol / Luna の CLI 正式対応（Amazon Bedrock サポート・旧モデルからの移行プロンプト付き）**、**フルスクリーントランスクリプトのデフォルト有効化＋Shift クリックでのテキスト選択拡張**、**対象インタラクティブセッションでのバックグラウンドサーバー自動起動**（サーバー設定非互換時のリカバリ選択肢付き。0.156.0 の `/daemon` の既定化方向）、**`f` ショートカットで別アプリで開いている会話をフォーク**（ドラフト・キュー済みプロンプト保持）、**`/import` がリモートセッション・ローカルバックグラウンドサーバーセッションでも利用可能に**、端末レンダリング改善（Unicode 箇条書き・チェックボックス・数式整列）。修正はネットワーク制限のリダイレクト・継続 HTTP / WebSocket 通信への適用強化（ポリシー変更時のキャンセル含む）、プロキシルーティング、音声会話のスレッド切替時維持など。GitHub リリースタグは 0.158.0-alpha.15（2026-09-25）まで進行。前回: **CLI 0.156.0 安定版**（2026-09-22）と **CLI 0.156.1 ホットフィックス**（2026-09-23）を反映。目玉は **`/tui` フルスクリーン UI**、**音声会話のデフォルト有効化（F8 / `/voice settings`）**、**`/usage` アナリティクスダッシュボード**、**worktree サポートのデフォルト有効化＋agent command center からの worktree セッション作成**、**`/daemon` / `--no-daemon`**、**`friendly` / `pragmatic` personality 設定の非推奨明文化**。0.156.1 で GPT-6 Sol / Luna がモデルピッカーに追加された。※2026-09-23 巡回では「安定版 0.155.1 のまま」と判定していたが、rust-v0.156.0 / 0.156.1 は安定版としてリリース済みだった（タグ見落とし、または巡回後の安定版マーク）。前回: **CLI 0.155.1 安定版**（2026-09-18）を反映。バグ修正のみのパッチリリース：新規ローカル TUI セッションで reasoning サマリを既定無効（`none`）に戻し、reasoning サマリ非対応プロバイダでのリクエスト拒否を修正（#46467）。明示的な reasoning-summary 設定は維持される。GitHub リリースタグは 0.156.0-alpha.8（2026-09-19）まで進行。前回: **CLI 0.155.0 安定版**（2026-09-17）を反映。ハーネス観点の目玉は **agents overview のタスク管理＋managed worktree の確認付き削除**（0.154.0 の実験的 worktree サポートの管理面強化）、**MCP リクエストの Touch ID 検証**（Mac）、**デーモン更新スケジュール設定と再起動後のスレッド/goal 復旧**、**WSL サンドボックスエスケープのブロック**。SDK/ランタイム公開が安定版 CLI と同一バージョンで揃う運用に変更。GitHub リリースタグは 0.156.0-alpha.2（2026-09-18）まで進行。前回: **Python SDK 0.154.0**（2026-09-10）を反映: `max` / `ultra` の reasoning-effort 値、`ExternalMessage`（ツール級権限で外部コンテンツをターンに注入。ユーザー認可は付与しない）、resume/fork の `include_turns`・単発ターンの `turn_service_tier` が追加され、`HookMetadata` のアクセスが `.root` 経由に変わる破壊的変更あり。CLI 安定版は **0.154.0**（2026-09-09）のまま。GitHub リリースタグは 0.155.0-alpha.6（2026-09-15）まで進行中）））））

（2026-10-27 巡回: 安定版・SDK とも新リリースなし。安定版 CLI は 0.164.0 のまま、GitHub リリースタグも 0.165.0-alpha.1（2026-10-23）から進行なし。**アナウンス（2026-10-26）: GPT-6.1 Terra が ChatGPT Work / Codex に追加** — 高速・高効率な業務向けモデルで、**強力な画像理解と精密な computer use を両立**。画像や画面を推論してブラウザ・デスクトップ・アプリ横断で操作できる。結果を先に示す明快で直接的な文章生成も特徴。ChatGPT デスクトップアプリまたは ChatGPT Work（web）のモデルリスト Advanced から選択（Work はモバイルも対応）。Plus / Pro / Business / Enterprise / Edu プランで利用可（Chat は不可、UAE inference residency 非対応、Enterprise はワークスペース設定・管理者制御に依存）。hooks / build-plugins / app-server / codex-plugin-cc 各ページはビルド ID・スター数等のノイズのみで実質的変更なし（codex-plugin-cc の最終 push は 2026-07-08 のまま））

（2026-10-09 巡回: 安定版・SDK とも新リリースなし。安定版 CLI は 0.161.0 のまま、GitHub リリースタグは 0.162.0-alpha.20（2026-10-08）までプレリリースのみ進行。**アナウンス（2026-10-08）: GPT-6.1 Sol Ultrafast が Codex / ChatGPT Work に追加** — GPT-6.1 Sol のトークン生成を高速化する Ultrafast モード。Pro $500 と対象の Enterprise / Edu プランで利用可（Enterprise は既定オフでワークスペースオーナーの有効化が必要）。inference residency は米国と欧州（EEA + スイス）に対応。hooks / build-plugins / app-server / skills / codex-plugin-cc 各ページはビルド ID 等のノイズのみで実質的変更なし）

（2026-10-06 巡回: 安定版・SDK とも新リリースなし。安定版 CLI は 0.160.0 のまま、GitHub リリースタグは 0.162.0-alpha.15（2026-10-05）までプレリリースのみ進行。公式 changelog ページから **0.155.1（2026-09-18）のエントリが削除**された（GitHub リリースには引き続き存在。0.159.3 も引き続き未掲載）。hooks / build-plugins / app-server / skills / codex-plugin-cc 各ページはビルドID・スター数等のノイズのみで実質的変更なし）

（2026-09-23 巡回: 安定版・SDK とも新リリースなし（※2026-09-24 訂正: rust-v0.156.0（2026-09-22）/ 0.156.1（2026-09-23）は安定版としてリリース済みだった。次エントリ参照）。安定版 CLI は 0.155.1 のまま、GitHub リリースタグは 0.157.0-alpha.9（2026-09-22）までプレリリースのみ進行。**アナウンス（2026-09-22）: 新モデル GPT-6 Sol / GPT-6 Luna 発表**。GPT-5.6 世代の後継で、**Sol は複雑なコーディング・エージェントワークフロー向け、Luna は焦点を絞った大量処理タスク向け**。トークン単価は GPT-5.6 世代より低い。Plus / Pro / Business / Enterprise / Edu にロールアウト中（Free / Go はデスクトップアプリで Luna のみ。Enterprise は管理者による有効化が必要。ChatGPT では Work と Codex で利用可、Chat は不可）。CLI では `/model` または `codex --model gpt-6-sol` / `codex --model gpt-6-luna` で選択）

（2026-09-22 巡回: 安定版・SDK とも新リリースなし。安定版 CLI は 0.155.1 のまま、GitHub リリースタグは 0.156.0-alpha.16（2026-09-21）までプレリリースのみ進行。公式 changelog の最新エントリも 2026-09-18（0.155.1 / ChatGPT for iOS 1.2026.251）から変わらず）

（2026-09-21 巡回: 安定版・SDK とも新リリースなし。安定版 CLI は 0.155.1 のまま、GitHub リリースタグは 0.156.0-alpha.9（2026-09-20）までプレリリースのみ進行。**アナウンス: GPT-5.3-Codex-Spark（research preview）が 2026-09-14 付で廃止**。ChatGPT デスクトップアプリ / Codex CLI / IDE 拡張で利用不可となり、推奨モデルのいずれかへ切り替えること。`gpt-5.3-codex-spark` を参照する保存済み設定・カスタムエージェント・スクリプトも要更新）

（2026-09-18 巡回: 安定版・SDK とも新リリースなし。安定版 CLI は 0.154.0 のまま、GitHub リリースタグは 0.155.0-alpha.16（2026-09-17）までプレリリースのみ進行。公式 changelog の最新エントリも GPT-5.5 退役アナウンス（2026-09-14）のまま変わらず）

（2026-09-17 巡回: 安定版・SDK とも新リリースなし。0.155.0-alpha.11（2026-09-16）までプレリリースのみ進行。**重要アナウンス（2026-09-14）: GPT-5.5 が 2026-10-14 に ChatGPT / ChatGPT Work / Codex から退役**。ChatGPT サインインの Codex では退役日までに `gpt-5.5` → `gpt-5.6-sol`（GPT-5.6 Sol）へ切り替えること。ワークスペース既定・保存済みモデル設定・managed 設定・カスタムエージェント・スケジュールタスク・スクリプトの `gpt-5.5` 指定も要更新。OpenAI API には適用されない）

（2026-09-16 巡回: 安定版・SDK とも新リリースなし。0.155.0-alpha.4〜6 のプレリリースのみ進行）

---

## CLI 0.179.0 (2026-12-17)

TUI 中心のリリース。ハーネス設計に効くのはサンドボックス承認まわりの2修正。

### 新機能

- `Ctrl+X` → `o` で両サイドバーを隠し、下書きを失わずに会話へ集中できる（#68006）
- トランスクリプトの select モードで **Vim 風の yank モーション**、`Enter` でリンクを開く（#67780 / #67667）
- agents overview で Cloud タスクをピン留め（共有セクションが使えない場合はデバイスローカルのピン）（#68016 / #68029）
- TUI サイドバーから **macOS / Linux のファイルマネージャでファイルを開く / 表示する**（#68082 / #68294）
- グループ化されたトランスクリプトエントリ内の個々のコマンドを展開できる（#68270）
- **`/mcp login` で MCP サーバー名を補完**（#67641）

### バグ修正（ハーネス観点）

- **サンドボックス化コマンドをサンドボックス制限なしで再試行する際に、別途の承認を要求する**ようになった（#67933）。従来は一度の承認が「サンドボックス外での再実行」まで通ってしまい得た。**承認を1回で済ませる前提の無人運用は、ここで止まりうる**
- **読み取り専用のサンドボックス制限を、シンボリックリンク経由のディレクトリアクセスでも維持する**ようになった（#68036）。`allowRead` 相当の制限をシンボリックリンクで迂回できる穴が塞がれた
- HTTP 起動が一時的に失敗した MCP サーバーのツールを、次ターン以降に復旧する（#67948）
- TUI の mouse capture が無効でもホイールスクロールが効くように（#67596）
- WSL で PNG のみのクリップボード画像を貼り付けられるように（#67665）
- Cloud スレッド再接続後の返信重複・不完全表示を防止（#67796 / #68277）

### その他

- Linux ARM64 向けに**静的リンクの ripgrep を同梱**（Alpine Linux でもファイル検索が動く）（#68001）
- Linux のアクセシビリティチェックを起動と並行化し、冗長な Git 操作を省いて起動オーバーヘッドを削減（#67550 / #67583 / #67700）
- モデルリクエスト間で HTTP 接続を再利用（#68026〜68028）
- `$openai-docs` スキルのモデル移行・プロンプティングガイダンスを刷新（reasoning / Fast モード設定の更新方法を含む）（#67984）

## CLI 0.178.0 (2026-12-15)

### 新機能

- **`codex exec --json` の出力拡充（#66906）**: 従来報告されていなかった**ツール呼び出し・フックのプロンプト・サブエージェントの活動**を報告する。あわせて**警告にラベルが付き、スクリプトがエラーと区別できる**ようになった。非対話実行をハーネスから監視・自動化する設計の前提が変わる
- **`/goal` / `/persistent`（#67312〜67315）**: 対応チャットで `/goal` を単体で実行してからタスクを送れる。`/persistent` で Persistent モードをトグル、`Tab` で現在のターンをステアリング（ターンが sleep 中でも可）
- **Cloud チャットのスキル選択（#66826 ほか）**: Cloud チャットで `$` を打つと、アップロード済みスキル・組み込み ChatGPT スキル・インストール済みプラグインのスキルから選べる。Windows ユーザーも実験的 `/agents` 統合経由で Cloud チャットを開けるように
- **`/statusline` のカスタム MCP フッター（#66774）**: ローカルチャットで実験的設定の有効化や再起動なしに選択できるように
- **`/status` の月次支出表示（#66752 ほか）**: 対応プロバイダ / ゲートウェイの月次支出を表示し、支出上限の 70% / 85% で警告
- 新規チャットは、モデル未設定の対象コンシューマ / ビジネスアカウントで **GPT-6.3 Astra** を既定にする。**Try in this thread** で保存済み既定を変えずに切り替え可能

### バグ修正（ハーネス観点）

- **チャットの切替 / resume / fork で、各チャットの権限とワークスペースフォルダが保持される**ようになった（#67507〜67519）。再接続後に権限変更を確認できない場合、Codex はキュー済みプロンプトを保留する
- **`codex exec resume` / `codex exec fork` が保存済みのモデル・プロバイダ・reasoning effort を引き継ぐ**（明示的に上書きした場合を除く）。**両者ともパイプ入力を明示プロンプトに追記する**ようになった（#66960 / #67523）
- `codex exec` が、アクティブな goal のフォローアップターンを待ってから最終回答を返すように（#66928）
- Cloud への再接続で取りこぼした返信を復旧し、下書きを編集可能なまま保つ。配信されたか判定できない場合はメッセージをレビュー待ちにする（#67295 / #67361）
- Linux / macOS のサンドボックスが、書き込み可能フォルダが重なる場合も保護対象のワークスペースメタデータを読み取り専用に保つ（#66733 ほか）
- **Unix で、ローカル MCP サーバーが残した子プロセスをシャットダウン時・起動失敗後に停止する**ように（#66779）

### その他

- exec server の既定同時実行が**1接続あたり 32 リクエスト**に（#66666 ほか）。**ファイル変更と各プロセスの標準入力への書き込みは引き続き順序保持**
- Linux x86-64 musl ビルドが AVX / BMI2 を持たない旧 CPU でも動作
- ドキュメント: カスタムステータスラインガイドに「Codex クライアントがどの UI 要素に対応しているかの確認方法と旧クライアントの扱い」を追記（#66773）。app-server リファレンスにチャット履歴読み取り時の画像・ツール出力の遅延ロード方法を追記（#66785 / #67260）

## CLI 0.177.3 (2026-12-11)

**GPT-6.3 Astra が既定モデルへ**

### 新機能

- **GPT-6.3 Astra がバンドルカタログの既定モデルに**。Amazon Bedrock / Google Vertex AI でも利用可（#67276）

### 修正

- Bedrock / Vertex AI で非対応の Persistent reasoning オプション、Vertex AI の Fast モードを非表示に（#67276）

> 0.177.1（2026-12-11）/ 0.176.1（2026-12-11）はリリースノートなしのパッチ。0.176.0 は安定版として公開されなかった。

---

## CLI 0.177.0 (2026-12-11)

**ChatGPT プラグインの `/plugins` 検索・会話間切替・managed gateway 経由 OTel**

### 新機能

- **`/plugins`**: Cloud でインストール済み ChatGPT プラグインを検索し、autocomplete でメンション（#66558, #66567, #66589）
- **会話 / サイドチャット / Command Center タスク間の切替**でライブ出力とエディタ状態を保持（#66555, #66565, #66586, #66599）
- **Vim モードの数値カウント**（`3w` / `2dd`）と新しい `P` / `X` / `S` バインド（#66562, #66588）
- Dot 会話で automation レビューカードとタスクステータスを表示（#66536）
- **OpenTelemetry シグナルを managed gateway 経由で既存の credential を使ってエクスポート**（#66513）

### 修正

- **自動コンパクション中に送られたステアリングメッセージが次のモデルリクエストに届くように**（#66531）
- プロンプトの呼び出し / 編集 / 再送信でプラグインメンションを保持（#66559）
- **プロジェクト指示のロードに5分を許容**（遅い環境での早すぎるタイムアウトを防止）（#66604）
- **フック制御の shell / patch 引数がモデルメタデータへ漏れる問題を修正**（#66517）
- worker の resume 時に workspace メタデータのサンドボックス保護を維持（#66576）
- OpenBSD でクリップボード内容が消える問題を修正（#66545）

---

## CLI 0.175.0 (2026-12-09)

**`codex exec --cloud`・Agent Plugins のフック宣言・`-c` / `--config` 非推奨化**

### 新機能

- **`codex exec --cloud`**: スクリプトから Cloud タスクを実行し、既存 Cloud スレッドを resume、結果を JSON でストリーム（#65586）
- **`/diff` がサブディレクトリからでも worktree 全体の staged / unstaged / untracked 変更を表示**（#65094, #65211）
- **`tui.max_conversation_width`**（`config.toml`）: 広い端末で会話とプロンプトボックスの幅を制限（#65216）
- Unicode キーボードショートカットの設定、shortcut guide での修飾キー組み合わせ / アクションラベル探索（#65112, #65176）
- **カスタムモデルプロバイダが報告するレート制限を `/status` で表示**（#65091）
- **Agent Plugins が `plugin.json` でフックを宣言可能に**（既存のフック承認フローを使用）（#65316）

### 修正

- 画像プレビューのロード中 / WSL での Windows クリップボード画像貼り付け中も TUI が応答（#65079, #65083, #65362)
- 非 ASCII キーボードレイアウトでの Ctrl+C / Ctrl+D を復旧（#65162）
- **`--add-dir` で与えたディレクトリをローカル会話開始時に保持**し、他クライアントの workspace 変更を尊重（#65084, #65087）
- **`--approve-for-me` が `/new` / `/resume` で開いた後続の会話に引き継がれないように**（#65563）
- 出力パイプがブロックされていてもローカル `codex exec` 実行を中断可能に（Unix）（#65099）

### Chores

- **（破壊的）`-c` / `--config` を非推奨化しレガシー設定キーに限定**。他の設定は専用フラグまたは `config.toml` を使うこと（#65357）
- **（破壊的）レガシー `codex cloud` / `codex apply` コマンドを削除**。非対話の Cloud 実行は `codex exec --cloud` へ（#65173, #65586）

---

## CLI 0.174.0 (2026-12-04)

**Cloud チャットの CLI 統合・Agent Command Center のワークスペース化・サンドボックスの symlink 対応**

### 新機能

- **`codex --cloud` で Cloud チャットを開始、`codex resume --cloud` で再開**。`--env <ENV_ID>` で新規チャットの環境を選択。端末はプロジェクトごとに選んだ環境を記憶（#65063, #65033）
- **Agent Command Center でローカルタスクと接続 Cloud タスクを一覧**。`features.tui_workspace` 有効時は広い端末でフルスクリーン会話の横にタスクリストをドック・リサイズ可（#64930, #62986, #62990）
- **`/diff` をチャット横でレビュー**し、ファイル引用を引用行範囲全体ハイライトで開く。対応端末ではローカル Markdown 画像を返信内で直接プレビュー（#64258, #64211, #64254）
- 新規チャットの reasoning サマリを `/config` の **Sessions** で Auto / Concise / Detailed / None から選択（OpenAI モデルは端末で Auto 既定）（#62904, #62905）
- **端末サインインが Google Cloud Vertex AI とカスタムゲートウェイのガイド付きセットアップを既定で提供**。互換 HTTPS ゲートウェイは `/models` エンドポイントからモデルピッカーを埋められる（#64795, #64791, #63807）
- **`/status` がタブ化レポートを開く**: ライブ使用量・レート制限・アクティブチャットの確定済み権限。個別フィールド / レポート全体のコピー可（#64772, #64396）

### 修正

- Cloud 切断後、長いチャットでも取りこぼした返信を回復し、ドラフトを保持し、履歴が追いつくまでキュー済みメッセージの送信を待機（自動再接続失敗時は `Ctrl+R`）（#64770, #64932, #63599）
- **read-only チャットの制限が resume を繰り返しても保持される。Linux / Windows サンドボックスが、同一ディレクトリが symlink / junction 経由で到達可能な場合もファイルシステム制限を強制**（#64829, #64415, #64416）
- **`codex exec` が新規チャットで設定済み approvals を尊重**し、resume / fork で保存済みポリシーと reviewer を継承。人間 reviewer 必須時は警告し、対話承認が必要なリクエストは拒否（#63515）
- 起動中のターン中断で受理済みプロンプトを履歴に保持し、起動中だった resumable shell コマンドを停止（#63523, #64753）
- ペーストをキー入力として送る端末で複数行ペーストの改行とインデントを保持（改行での早期送信を防止）（#63785）
- コード / URL / 数値混在のアラビア語・ヘブライ語テキストを正しい読み順で表示（#63844, #63845）

### Chores

- **リモートプラグインのインストール / 更新が、署名付きアーカイブの digest と署名を展開前に検証**（#63487, #63489）
- 長いチャットの復元で履歴ページと端末書き込みをバッチ化（#64005, #64204）
- **同梱 ripgrep を 16.0.0 へ**（#63811）

---

## CLI 0.173.0 (2026-12-02)

**同期フックの `onFailure: block`・MCP 接続共有の既定化・デーモン更新ブロック**

### 新機能

- カスタムステータスラインのアイテムを左 / 中央 / 右寄せ、または端末幅に均等配置（#62569, #62637）
- 端末 Markdown が Mermaid flowchart の複数行矢印ラベル、display 数式の labeled underbrace、1文字への `\widetilde` をレンダリング（#62550, #62554, #62577）
- **Codex が MCP 接続を既定で共有**し、`initialize` を最初のリクエストとして要求する旧ローカルサーバーもサポート（#62552）
- **対応する同期コマンド / MCP ツールフックが `onFailure` に `block` を設定可能に**。`PreToolUse` 検査が失敗するとツールの実行が止まる（#62831）
- **管理者がスケジュール更新・手動更新の双方のデーモン更新をブロック可能に**: managed `requirements.toml` またはローカル MDM ポリシーで `features.daemon_updates = false`（#62690）
- **`config_server.oauth` 省略時、config server が公開する OAuth エンドポイントを自動発見**（#62824）

### 修正

- 開いているサイドバープレビューが、エディタが保存時にファイルを置き換える場合もディスク上の変更で更新（#62583）
- 画像パスのペーストがプライベートコピーを作成（送信前に元ファイルを移動 / 削除しても添付が残る）（#62687）
- Agents overview が他クライアントの変更時に Cloud スレッド名・ステータス・未読インジケータを更新（#62858）
- タスクメンションピッカーが表示タイトルにファジーマッチし、最近のスレッドを結果に保持（#62691）
- 実行中スレッドが、設定リロード / サインイン / サインアウト時に更新された承認要件と Guardian ポリシーを取得（#62585, #62614）

### Chores

- npm パッケージの小型化でインストール / 更新時のダウンロードサイズを削減（#62643）

---

## CLI 0.172.0 (2026-11-24)

**スレッドリンク追跡・スラッシュコマンド引数の Tab 補完・ツール単位の承認 reviewer**

### 新機能

- **検索結果やトランスクリプトのスレッドリンクを辿って、保存済み会話とネストされたエージェントを端末で開く**（#62332）
- **`Tab` で対応スラッシュコマンドの引数を補完**（例: `/mcp lo` → `/mcp login`）（#62343）
- agent command center で `Shift+Up` / `Shift+Down` によるタスクグループ間ジャンプ（#62200）
- **ツールリストをキャッシュしたオプショナル stdio MCP サーバーが、既定で最初のツール呼び出し時に起動**（#62366）
- **connected app ツールごとに承認 reviewer を `config.toml` で設定**（#62360）
- app-server クライアントがセットアップ / サインイン時に Amazon Bedrock Runtime を選択可（#62222）

### 修正

- **`codex exec resume` が保存済みサンドボックス権限・作業ディレクトリ・workspace root を復元**（明示オーバーライド時を除く）（#62194）
- クライアントとサーバーの OS が異なる場合もリモートセッションが作業ディレクトリ・workspace root・書き込み可能パスを保持（#62375, #62376, #62377）
- プロバイダのエラーを応答ストリーム到着時点で報告し、どの API spend limit に達したかを特定（#62329, #62356）
- 親ターンの中断で子エージェントのキュー済み返信を次のターンに保持（#62348）

### Documentation

- 同梱 `openai-docs` スキルが GPT-6.2 Astra / Sol への移行（エンドポイント選択・ツール呼び出し要件）をカバー（#62447）

### Chores

- **Code Mode が全ホスト接続に gRPC を使用。`code_mode_host_grpc` 設定は非推奨**（#62476）

---

## CLI 0.166.0 (2026-10-29)

**キーボード駆動トランスクリプト選択・`codex queue --resume`・`codex doctor --network-only`**

### 新機能

- **キーボード駆動のトランスクリプト選択**: 単語・行・ページ単位のモーション、検索（Find）統合、ショートカット設定可
- **GPT-6.1 Terra を Vertex AI / Amazon Bedrock のモデルカタログにも追加**（バンドルカタログは 0.165.0 で追加済み）
- **`codex queue --resume`**: メッセージをキューした後、アンロード済みスレッドを再開
- **TUI の safety-block 説明を明確化＋選択可能な安全な後続プロンプト提案**
- **`codex doctor --network-only`**: 設定・接続性・WebSocket に絞った診断
- 非同期の質問・選択肢・回答・トランスクリプト返信で Markdown レンダリングを統一

### 修正

- **resume / fork 時に承認済みの approval / permission 設定を保持**
- **resume / fork をまたいで reasoning トークン集計を保持**（早すぎる compaction を防止）
- kill された composer テキストの復元時にローカル画像添付を保持
- 親スレッドの unarchive 時に spawn された子孫スレッドを復元
- app-server のスレッド起動・終了レースを修正し、完了済みランタイムを即時解放
- TUI 再接続リカバリの改善（オフライン時の `/quit` / `/exit` 処理含む）
- macOS: インストールが使用中・パスに非 ASCII 文字を含む場合の standalone リリースクリーンアップを修正

### Chores

- **standalone executor を正規の CLI / app-server リリースパッケージに同梱**
- ビルドを Node.js 24.22.1 / Rust 1.95.0 に統一、Bazel をソースビルド V8 ＋ネイティブ Windows MSVC アーカイブ対応に

---

## CLI 0.165.0 (2026-10-27)

**Vertex AI 組み込みプロバイダ・GPT-6.1 Terra カタログ追加・memory v2 既定化**

### 新機能

- **組み込み Google Cloud Vertex AI プロバイダ**: `model_provider = "gcp"` で設定
- **GPT-6.1 Terra をモデルカタログに追加**（2026-10-26 アナウンス。画像理解と精密な computer use を両立する業務向けモデル）
- **会話中の reasoning effort 変更を対応モデルで既定有効化**
- **memory v2 を新規プロファイルで既定有効化＋外部エージェントのメモリを v2 にインポート可能に**
- セッションピッカーにリポジトリフィルタ、agent command center にディレクトリグルーピング（リンク済み worktree 横断のセッションナビゲーション改善）
- app-server API に実験的な attached thread forks

### 修正

- 明示オーバーライドのない新規 TUI セッションがサーバー既定の approval reviewer を尊重
- 実行設定が不正でも TUI 設定を編集・即時適用可能に維持
- ローカル response future が破棄されたリモート MCP ツールリクエストをキャンセル
- 割り込み・Plan モード切替後にキュー済みエージェントメッセージが作業を再開してしまう問題
- プロバイダが model not found を報告した場合のリトライを停止（エラーメッセージ保持）
- **セキュリティ: マーケットプレイス URL 検証の抜け穴を封鎖**（許可パターンと照合したホストと異なるホストへ Git が接続し得た。HTTP(S) URL userinfo 内のバックスラッシュ拒否）

## CLI 0.164.0 (2026-10-23)

**`/presets`・`/model` / `/permissions` インライン引数・enterprise MCP 認証・credential マスキング**

### 新機能

- **`/presets`**: 再利用プロンプト / スラッシュコマンドを 10 個の番号付きスロットに保存し、キーボードメニューから即アクセス
- **`/model` / `/permissions` のインライン引数**: モデル・reasoning effort・速度・権限プロファイルを直接指定
- フルスクリーントランスクリプトで閲覧・生成画像をプレビュー（Kitty / Sixel 対応端末）
- **enterprise MCP 接続の認証**: 対象の Codex アカウントグラントまたは専用サインインを利用（シークレット必須の OAuth クライアント含む）
- **credential マスキング**: 対応するリモート Bash コマンド・Zsh スナップショットセッション中に認証情報を隠す（カスタムプロバイダ由来含む）
- Amazon Bedrock セットアップウィザードが既定有効に（認証情報検出時は API キー入力を他の AWS サインイン方法と並べて表示）

### 修正

- compaction 失敗が会話履歴に部分サマリを残す問題＋バックグラウンド compaction 失敗の panic なしフォールバック
- セッション resume が圧縮済み履歴を見つけられず、保存スレッド設定をグローバル既定で置き換える問題
- Windows の HTTPS / WebSocket 接続がプロキシ認証チャレンジ（Negotiate / NTLM）を処理するように
- `-c` / `--config` が複数サブコマンドレベルに現れた際の CLI 設定オーバーライド保持
- キュー済みプロンプトが保留中の権限選択の解決を待ってから続行するように
- サンドボックス強化: macOS の大文字小文字違いメタデータパス・実行ファイル解決に使われる差し替え可能 symlink のチェック

### Chores

- 未使用インストールの削除・放棄された marketplace チェックアウトの清掃・デーモンログの上限化でディスク使用量削減
- 組み込み JavaScript ランタイムを更新（最適化済み `Array.sort` の安全チェック）

## CLI 0.163.0 (2026-10-15)

**ミッドターンステアリング・`/config` 検索 UI・読み取り専用ツール並列実行・Daybreak 既定有効化・バンドル zsh 廃止**

### 新機能

- **ミッドターンステアリング**: Codex の応答中にフォローアップを送って即時に誘導。ターン中断は実行中の Code Mode セルとネストされたツール呼び出しも停止
- **`/config`**: カテゴリ横断で設定を検索し、対応設定は即時変更、再起動が必要な変更は明示
- **`/keymap` のリーダーキー設定**: 既定は `Ctrl+X`。ショートカットヒントは選択 / キャンセルまで表示継続、音声ミュートは `F9` へ
- `/daemon` から managed バックグラウンドサーバーを再起動（中断し得る作業を警告→自動再接続）
- **独立した読み取り専用ツールの並列実行**（skill / memory / 会話履歴ルックアップ含む）
- **Daybreak が対象アカウントで既定有効に**。`codex exec` はサーバーがアクセスを提供すれば OpenAI API キーでも選択可

### 修正

- 保存スレッドの resume が権限・ネットワーク承認を復元（明示オーバーライドと現行 managed policy は尊重）
- ネットワークプロキシが DNS ルックアップ前に権限チェック、重複 `Host` ヘッダ拒否、credential エイリアスによる inspection hook 迂回防止
- スレッド切替後に `/side` で既存サイド会話へ復帰。保留プロンプトへの回答は質問したスレッドに戻る
- Windows: `Ctrl+V` / `Shift+Insert` がテキストもペースト。WSL のクリップボード再利用・コピーのタイムアウト化
- 子プロセスが出力パイプを保持してもローカルコマンドが即時完了。リモートコマンドは遅延出力を最終ポーリングで回収
- `codex exec` が無関係なコマンド後に同じファイル diff を再表示する問題

### ドキュメント

- バンドルの OpenAI Docs ガイダンスを GPT-6 ファミリー移行向けに更新（モデル別 reasoning・ツール使用・データレジデンシ考慮）
- Linux サンドボックスの bubblewrap（ファイルシステム分離）/ seccomp（syscall フィルタ）の役割を明記

### Chores

- **標準シェル executor へ移行しパッチ済み `zsh` のバンドルを廃止**（退役シェルフラグ使用の設定には移行通知）
- Linux / macOS リリースパッケージのシンボル除去によるサイズ削減

## CLI 0.162.1 (2026-10-09)

**バグ修正のみの小規模パッチ**

- 非同期の質問（asynchronous questions）が複数行を含むと TUI がクラッシュする問題を修正。改行と完全なハイパーリンク先を保持するように（#51866）
- 実行中のバックグラウンドサーバーの feature 設定と CLI 既定値の差異による起動失敗を修正。互換性チェックは明示的なコマンドライン feature オーバーライドにのみ適用されるように（#52648）

## CLI 0.162.0 (2026-10-08)

**managed worktree ツール・Command Center タスクピン留め・/copy トランスクリプトコピー・カスタムプロバイダ capability オーバーライド**

### 新機能

- **managed Git worktree の作成・一覧ツール**: 信頼済みローカルプロジェクトで worktrees 機能有効時に TUI から利用可（#50148）
- **agent Command Center のタスクピン留め**: `p` キーでピン留めし、サーバー対応時は共有 Pinned グループに保持（#51500）
- **`/copy` でトランスクリプトブロックをナビゲート・コピー**、`Ctrl+Insert` で選択コピー、`tui.mouse_scroll_speed` でマウスホイールスクロール速度調整（#50434, #50215, #50209）
- **承認ヘッダ・質問・MCP プロンプト・警告・バナー・検証プロンプトの URL がクリック可能に**（行をまたいで折り返すリンクも対応）
- **カスタム Responses 互換モデルプロバイダの capability オーバーライド**: live web access と remote compaction を設定可能（#50459）
- Code Mode: promise 結果を解決順にストリームする JS ヘルパー＋opt-in のランク付き tool search（#51126, #51209）

### 修正

- サーバー側のモデル / reasoning-summary 既定を新規 TUI スレッドに適用（明示的な起動オーバーライドは維持）
- **`apply_patch` が既存の CRLF 行末をオプトインなしで保持**
- Linux サンドボックス起動（複数 denied files 指定時）、書き込み可能な sandbox-construction 実行ファイルの拒否、ripgrep 設定による deny-glob マスク弱体化の防止
- Windows 10 の通常ドライブレターアクセス復旧、Windows サンドボックス temp 権限の子プロセス環境一致
- **Responses / WebSocket のリトライ可能な失敗でサーバーの `Retry-After` を尊重**
- PowerShell 7 モジュールパスが存在する環境での Windows PowerShell インストール時のアーカイブチェックサム検証

### その他

- Windows リリースに署名付き PowerShell インストーラを同梱
- 旧安定版・プレリリースが新しい安定版のダウンロードターゲット / インストーラエイリアスを置き換えないよう保全

## CLI 0.161.0 (2026-10-07)

**GPT-6.1 Sol が既定モデルに・/mcp login・Daybreak の opt-in 制化・Cyber アクセスプログラムのターン単位選択**

### 新機能

- **GPT-6.1 Sol がバンドルカタログ / Amazon Bedrock カタログの既定モデルに**（#49318, #49339）
- **Amazon Bedrock が multi-agent V2・Ultra reasoning に対応**（対応モデルのみ）。Bedrock Mantle は AWS GovCloud リージョンも受理（#49345, #49813）
- **`/mcp login <name>`**: アクティブな端末セッションから MCP サーバーへサインイン（#49290）
- **音声会話のマイク / スピーカー / マイク入力チャンネル選択**。設定はローカル保存（#49437, #49836）
- **Daybreak が opt-in 制に**: `--enable cli_daybreak` または `features.cli_daybreak=true` が必須（`daybreak=true` 単独では不十分）。既定ではコントロール・インジケータ非表示、`/daybreak` 利用不可、保存済み Daybreak スレッドでも自動 Cyber ルーティングなし。保存済み設定は維持。opt-in ルーティングには対象 ChatGPT サインイン・OpenAI プロバイダ・モデル / プログラムのサポート広告が必要（#49856 ほか）
- **`codex exec --cyber-access-program` / TypeScript SDK の `cyberAccessProgram`**: ターン単位で Cyber アクセスプログラムを選択。`cli_daybreak` 無効でも exec の明示オーバーライドは利用可能で、保存済み選択は変更されない（#49939, #51207）

### 修正

- 承認済み filesystem escalation が denied reads・ネットワーク制限を保持したまま、より広い書き込みアクセスを付与できるように。バックグラウンドタスクは起点ターンの権限を保持（#49353, #49880）
- 明示的な launch permissions が端末再接続・新セッションをまたいで維持され、implicit なクライアント設定がサーバー / 保存スレッドの web-search 設定を上書きしないように（#49809, #49799）
- 昇格 Windows 端末セッションの embedded サーバー起動対応、sandboxed PowerShell が保護ユーザープロファイル下の相対パスを保持（#49855, #49690）
- ペースト検出期限切れ後の Enter がバッファ済み入力を正しく送信（Vim insert モード含む。#49810）
- thread resume が最新のコミット済み履歴を含むように。起動時に回復可能な SQLite 破損を早期検出し、破損 DB をバックアップとして保全（#49599, #49701）
- Responses のリトライと WebSocket→HTTP フォールバックがサーバーのリトライガイダンスを尊重し、過負荷時の早期失敗を低減（#49441）

### ドキュメント

- 認証ガイダンスが keyring ストレージを考慮した記述に（credential が常に `auth.json` にある前提を廃止。#49361）

---

## CLI 0.160.1 (2026-10-05)

### 修正

- 明示的に remote 環境変数を設定した remote stdio MCP サーバー起動時に `SYSTEMROOT` / `TEMP` / `TMP` を保持（Unix ホストが Windows executor の起動環境を維持できるようにするバックポート。#51121）

---

## CLI 0.160.0 (2026-10-01)

### 新機能

- **Guardian レビューの opt-in 機能拡張**: 過去のユーザー指示の取得と、エージェントハンドオフからのコンテキスト取り込み
- **プロジェクト外セッションの workspace 既定起動**（ポリシー許可時）。resume 時に保存済み権限を復元
- **agent command center の「Show more」**: 過去タスクをキーボード操作で遡り閲覧
- Linux X11 のフルスクリーンモードで、トランスクリプト選択テキストの中クリックペースト（対応端末）

### 修正

- 再接続後、未確定の送信を解決してから未送信キューメッセージを再開（重複送信防止）
- TUI がサーバーのプロバイダ / reasoning-summary / verbosity 設定を保持し、resume / fork 履歴に正しいセッションを表示
- Windows サンドボックス: PowerShell フォールバック・長パスの ACL 権限修復・バックグラウンドヘルパーのコンソールウィンドウ抑止
- 起動中の環境を持つサブエージェントの保持と、環境構成 / 準備失敗の伝達
- SQLite の接続セットアップ / ログ記録時のストール防止。初期化エラーをタイムアウトとして隠さず表面化
- 明示的プロバイダモデルカタログから非対応バンドルモデルを除外。リフレッシュ失敗後の stale エントリ再利用も修正

### その他

- プラグインマニフェストのパースキャッシュとリモートプラグインの HTTP 接続再利用でロード高速化
- ログ DB の未使用領域をバックグラウンドで回収
- ドキュメント: プロバイダ認証情報が設定済みストレージバックエンドを使うこと・`env_key` が API キー環境変数を指すことを明確化

---

## CLI 0.159.3 (2026-09-30)

- ChatGPT サインインの対象ローカルセッションに、アカウントセキュリティ設定の完了を促すオプションのリマインダー表示を追加（0.159 系へのバックポート）
- 公式 changelog ページには本巡回時点で未掲載（GitHub リリースのみ）

---

## CLI 0.159.2 (2026-09-29)

**Windows コンソールウィンドウ抑止（パッチリリース）**

- Windows でバックグラウンドプロセスやサンドボックスコマンドの起動時にコンソールウィンドウが点滅する問題を抑止（#49385）

## CLI 0.159.1 (2026-09-29)

**GPT-6.1 Sol の既定モデル化（パッチリリース）**

- **GPT-6.1 Sol（`gpt-6.1-sol`）をバンドルカタログの既定モデルに設定**。Amazon Bedrock Mantle / Runtime カタログにも追加（#49323, #49342）
- 公式 changelog にも GPT-6.1 Sol のエントリが掲載: Astra に近い性能をより低コストで提供し、コード・アプリ・ドキュメント横断の反復的・長時間作業向け（利用可否はプラン・クライアント・ワークスペース設定に依存）

## CLI 0.159.0 (2026-09-29)

**instant_interrupt・新ウェルカム画面・prompt_suggestions / plugin-creator スキル削除**

### 新機能

- **`instant_interrupt`（opt-in）**: モデル応答中や長時間の code-mode 呼び出し中でも、新規ユーザー入力で Codex を即座にステアリングできる
- **新規セッション UI**: コンパクトなウェルカム画面と一貫したセッションヘッダ。ターン中・ターン後に時折ヒントを表示
- **warnings viewer**: 閉じると閲覧済み警告を消化（dismiss）。`k` で個別に保持可能（keep-and-next アクション）
- **プラン実装判断中のトランスクリプトスクロール**: プランを実装するか決める間もトランスクリプトをスクロール可能
- **ネイティブ Mermaid 拡大**: flowchart のエッジ・ラベル・ノードグループ対応を拡大。ラベル内の句読点・セミコロンも保持
- **app-server**: `thread/items/list` にアイテムアンカー追加（特定アイテム起点のスレッド履歴ページネーション）

### 廃止・削除

- **自動フォローアッププロンプト提案を削除**: `tui.prompt_suggestions` 設定ごと廃止
- **バンドル `plugin-creator` スキルを削除**

### 修正

- **Windows**: MCP サーバー・code-mode ホスト・パイプ子プロセス起動時の迷いコンソールウィンドウを抑止。制限の強いランチャー下では embedded モードへフォールバック
- **クリップボード**: トランスクリプト選択コピーが Markdown テーブル・書式・意味のある空白を保持。自動コピー（copy-on-select）対応端末を拡大
- **セッション管理**: 空セッションがタスク切替時にドラフトを保持。初ターン前のスレッドもアーカイブ・一覧可能
- **サインイン**: ローカル ChatGPT サインインのブラウザ起動信頼性向上。オンボーディングにログインリンクのコピーショートカット追加
- **サンドボックス**: 承認済みコマンドが明示的なファイルシステム拒否を維持。書き込み可能ルート下の **`.aws` ディレクトリを既定保護**。ネットワーク有効サンドボックス・プロキシ必須リモート環境での macOS TLS 信頼評価を修正

### 同日アナウンス: GPT-6.1 Sol

- **GPT-6.1 Sol（`gpt-6.1-sol`）が Codex / ChatGPT Work に追加**（2026-09-29）: Astra に近い性能をより低コストで提供。コード・アプリ・ドキュメントを横断する反復的・長時間の作業向け。利用可否はプラン・クライアント・ワークスペース設定に依存
- **GPT-5.5 退役（2026-10-14）の移行ガイダンス変更**: 従来の「`gpt-5.6-sol` へ切り替え」から「プランとクライアントで利用可能な代替を選択（Models ページの GPT-5.5 retirement セクション参照）」へ変更

## CLI 0.158.0 (2026-09-28)

**フルスクリーンTUIのコピー設定・MCP OAuthクライアントシークレット・昇格コマンドの入力承認デフォルト化**

### 新機能

- **フルスクリーン TUI の copy-on-select / 右クリックペースト設定**: コピーしたトランスクリプト選択は Markdown 書式を保持（#47639, #47896, #48118）
- **`codex mcp add --oauth-client-secret`**: 事前登録 OAuth クライアントシークレットが必要な MCP サーバーへの接続に対応（#47891）
- **exec-server 直結 WebSocket のベアラートークン認証**: app-server 経由で設定した接続を含む（#47601, #47648）
- **画像生成・編集**: 透過背景の明示指定が可能に。編集がファイルベースの会話画像も受理（#47484, #47956）
- **昇格権限コマンドの terminal input approval デフォルト有効化**: runtime-only グラントによる不要なレビューは発生しなくなった（#47799, #48073）

### 修正

- Windows サンドボックス: 通常の Windows 10 パス・保存済み認証情報の拒否・大型権限ポリシーでの失敗を修正（#47672, #47695, #47919）
- Linux サンドボックス: ネストした書き込み可能ルートでの起動を修正し、Linux / macOS で書き込み可能ルート越しの Git メタデータ保護を維持（#47623, #47974）
- macOS パッチ操作が既存権限でカバーされるシステムパスエイリアスを認識し、不要な承認プロンプトを回避（#47879）
- **承認レビューが新規ユーザー入力到着時にリトライ**され、状態を尋ねる質問で保留中アクションが自動中断されなくなった（#47819）
- Mermaid フローチャートの引用ラベル・アンパサンド描画対応。非対応図はフォールバック理由を説明（#47572, #47678）
- コマンド完了イベントに早期出力を含め、プロセス起動失敗をクライアントに報告（#47529, #47665）

## CLI 0.157.1 (2026-09-26)

**Chores のみのパッチリリース**

- 公式リリースノート・changelog とも実質的な変更記載なし（「Release highlights could not be determined: the supplied PR index is empty, and the GitHub tag comparison returned 404」表記のみ）

## CLI 0.157.0 (2026-09-25)

**GPT-6 Sol / Luna 対応・フルスクリーントランスクリプト既定化・バックグラウンドサーバー自動起動**

### 新機能

- **GPT-6 Sol / Luna 追加**: Amazon Bedrock サポートと旧モデルからの移行プロンプト付き
- **フルスクリーントランスクリプトをデフォルト有効化**、Shift クリックでテキスト選択を拡張
- **バックグラウンドサーバーの自動起動**: 対象のインタラクティブセッションで自動起動。サーバー設定が非互換の場合はリカバリ選択肢を提示
- **`f` ショートカット**: 別アプリで開いている会話をフォーク（ドラフト・キュー済みプロンプトを保持）
- **`/import` の利用範囲拡大**: リモートセッションとローカルバックグラウンドサーバーセッションでも利用可能に
- 端末レンダリング改善: Unicode 箇条書き・チェックボックス・数式の整列・最適化記法

### 修正

- ネットワーク制限をリダイレクト・継続中の HTTP / WebSocket 通信にも強制（ポリシー変更でアクセスが取り消された際のキャンセル含む）
- 設定済みプロキシのルーティング修正（realtime 接続・スタンドアロン Web 検索・検索リダイレクト）
- スレッド切替時にアクティブな音声会話を維持
- ファイルアップロードの一時失敗リトライ追加・タイムアウトを5分に延長
- tmux マウス設定の尊重、SSH 越し Terminal.app のネイティブスクロールバック復元

---

## CLI 0.156.1 (2026-09-23)

`npm install -g @openai/codex@0.156.1`。0.156.0 のホットフィックス。

- **GPT-6 Sol / GPT-6 Luna をモデルカタログに追加し、モデルピッカーから選択可能に**（#47405）。レート制限切替プロンプトは GPT-6 Luna を推奨するようになった（2026-09-22 発表の新モデルへの CLI 側対応）

## CLI 0.156.0 (2026-09-22)

`npm install -g @openai/codex@0.156.0`。ハーネス観点で影響の大きい変更を抜粋。

**新機能**

- **`/tui` によるオプションのフルスクリーン UI**: 次回起動から適用。トランスクリプト検索・マウス選択・右クリックコピーに対応（#46732, #46734, #46883, #46895）
- **音声会話がデフォルト有効化**: F8 トグル、`/voice settings` での音声選択、Linux / Windows 向け音声ランタイム同梱（#44921, #46071, #44622, #44714, #44922）。0.155.0 の実験的 `/voice` が既定機能に昇格
- **`/usage` がアナリティクスダッシュボードに拡張**: アカウント使用量・トークン合計に加え、プラグイン / スキルのアクティビティを閲覧可能（#45764, #45769）
- **worktree サポートがデフォルト有効化**（#44870）: agent command center でステータスによるタスクフィルタと worktree セッション作成が可能に（#46839, #45276）。0.154.0 の実験的サポートが既定化されたため、**「外側で `git worktree add` → `codex exec --cd`」を既定とする従来方針は要再検証**
- **新テーマ 6 種＋Mermaid 図・数式（display equations）のインラインレンダリング**（#46504, #46054, #45612）
- **`/daemon` でローカルバックグラウンドサーバーを更新、`--no-daemon` でデーモンをバイパス**（#45854, #46088）

**修正**

- ターンの失敗・中断・サブエージェント完了イベント受信時に、ストリーム済みの回答とプランを保持（#45549, #46867）
- tmux / SSH セッションのクリップボード転送を修正し、端末が貼り付けを個別キーストロークで送る場合もタブインデントを保持（#45457, #45454）
- セッション再開時に Plan mode を復元し、過去プロンプト編集時にスレッド ID と設定を保持（#45519, #45845）
- **sandbox 隔離ギャップを修正**（セキュリティ、#44639, #45984, #46500）: Windows へのインバウンド接続、Linux / macOS の特権ソケット、macOS の読み取り専用ファイルハンドル経由の書き込みを遮断

**非推奨・ドキュメント**

- **非推奨の `friendly` / `pragmatic` personality 設定が応答スタイルを選択しなくなった**ことを明文化（#45809）。TUI からの personality 選択も削除された（#44935, #44946）
- ネットワークプロキシの allow / deny パターンで `?` は 1 文字にマッチすることを明記（#46027）

---

## CLI 0.155.1 (2026-09-18)

`npm install -g @openai/codex@0.155.1`。バグ修正のみ。
※2026-10-06 巡回時点で公式 changelog ページから本エントリは削除された（GitHub リリースには存在）。

- **新規ローカル TUI セッションの reasoning サマリを既定無効（`none`）に戻した**（#46467）。reasoning サマリ非対応プロバイダ（サードパーティ / セルフホスト等）でのリクエスト拒否リグレッションを修正。明示的な reasoning-summary 設定は従来どおり有効

## CLI 0.155.0 (2026-09-17)

`npm install -g @openai/codex@0.155.0`。ハーネス観点で影響の大きい変更を抜粋。

**新機能**

- **実験的 `/voice` 会話**: 対応ビルドでライブ文字起こしとマイクコントロール付きの音声会話。`/experimental` で有効化（#43581, #43651, #44331）
- **TUI の可視性向上**: ステータス行にライブ reasoning サマリ、成功ターン後に完了タイムスタンプを表示（#43558, #43921）
- **agents overview の管理機能**: タスクの非表示・アーカイブ・削除、worktree の所有者情報表示、クリーンな managed worktree の確認付き削除（#43942, #44424, #44433）。0.154.0 で入った実験的 worktree サポートの管理面が充実
- **ローカル TUI セッションの MCP リクエストに Touch ID 検証**（対応 Mac、#43624, #43712, #43715）
- **デーモン更新スケジュールの設定と `codex app-server daemon update`**: デーモン再起動後も保存済みスレッドとアクティブな goal を復旧可能（#43542, #43562, #44314）
- **Amazon Bedrock の AWS 認証情報をコマンドから取得**: キャッシュ・期限ベースの更新・認証リカバリ付き（#44028）

**修正**

- コンパクションがターン開始前に失敗しても、受理済みプロンプトが保存されるようになった（#44487）
- MCP サーバーが期限切れ OAuth 資格情報を正確に報告し、トークン更新失敗時に再接続ガイダンスを表示（#43947, #44359）
- アカウント切り替え時に、前のアカウントの remote-control セッション・WebSocket キャッシュ・モデルカタログを無効化（セキュリティ、#43906, #44341, #44489）
- **制限付き WSL サンドボックスからの Windows プロセスエスケープをブロック**し、brokered shell スナップショットの資格情報露出を強化（セキュリティ、#44286, #43909, #44040）
- 自動承認レビューの信頼性向上: アクションと認可証跡の完全保持、transient 失敗のリトライ、レビュー失敗と unsafe-action 判定の区別（#44482, #44569, #44570）

**その他**: Python SDK とランタイムの公開を安定版 CLI リリースと同一バージョンで揃える運用に変更（#44067）→ SDK 0.155.0 も追って公開される見込み。

---

## Python SDK 0.154.0 (2026-09-10)

`pip install --upgrade openai-codex==0.154.0`（Python 3.10+、対応ランタイム `openai-codex-cli-bin==0.154.0` 同梱）。

**新機能**

- **reasoning-effort に `max` / `ultra` を追加**（#39662）
- **`ExternalMessage`**: 同期・非同期の `run()` / `turn()` に外部コンテンツを渡せる。外部コンテンツは**ツール級の権限**でターンを開始または進行中のターンに合流できるが、**ユーザー認可は付与しない**。コンシューマーは独立したイベントストリームを受け取る（#44086）
- resume / fork の **`include_turns`**、新規開始ターン単発の **`turn_service_tier`**、source メタデータを追加。履歴選択は返却されるレスポンスを変えるだけでモデルのコンテキストは変えない。省略時は既存デフォルト維持（#44084）

**破壊的変更（アップグレード時の移行ポイント）**

- **`HookMetadata` がハンドラを `.root` でラップ**: `hook.command` → `hook.root.command` に置き換え、handler 固有フィールドを読む前に `hook.root.handler_type` を確認する
- 一部の未知通知に型付きペイロードが付いた。`.params` ではなく名前付きフィールドを読む（未知・不正ペイロードは従来通り `UnknownNotification`）
- 手動構築・途中参加のターンハンドルは**アタッチ時点以降のイベントのみ**受け取る（過去分は再生されない）。完了後のアタッチは `TransportClosedError` になりうる。保存済み履歴は `thread.read(include_turns=True)` を使う
- カスタム `codex_bin` で `ExternalMessage` や新しい履歴／ターン単位オプションを使うには CLI 0.151.0 以上が必要

---

## CLI 0.154.0 (2026-09-09)

ハーネス観点で影響の大きい変更を抜粋。

**新機能**

- **実験的な worktree サポート**: 新規セッションやフォークしたセッション用に隔離チェックアウトを作成できるようになった。harness-harness の worktree 運用（docs/conventions.md）と直接噛み合う機能で、これまで外側から `git worktree add` → `codex exec --cd <worktree>` としていた手順を Codex 側で完結できる可能性がある。**実験的扱いなので当面は外側運用を既定とし、本機能は検証したうえで採否を判断する**
- **作業継続中のインライン回答**: Codex が作業を続けたまま質問に答えられるようになった。提示された選択肢からの選択と自由入力の両方に対応
- **Windows のバックグラウンド Codex サーバー共有**: Windows セッションが1つのバックグラウンド Codex サーバーを共有できるようになり、デーモンのライフサイクル制御コマンドが追加された。Windows 側のハーネス（Mac/Windows 両対応方針）で起動コストを下げられる
- **GPT-6-Astra がモデルピッカーと Amazon Bedrock カタログで利用可能**（0.153.x からの継続的な露出拡大）
- Vim 編集に `R` 置換モードが追加され、undo とドットリピートに対応。Escape の扱いも安定化
- レスポンスのコピーがリッチテキストアプリで書式を保持するようになり、`/copy` でステータス出力もコピーできるようになった

**修正**

- **起動時に信頼が確立される前のワークスペース制御ヘルパーを実行しないよう修正**（セキュリティ）。信頼していないリポジトリを開いた時点で、リポジトリ側が用意したヘルパーが走る余地を塞ぐもの
- 既存セッションが、外部でプラグインを更新した後に新規インストールされたプラグインツールを取り込み、スキルを再読み込みするようになった
- MCP 接続が OAuth トークン更新を協調させ、更新失敗時にログインチャレンジを表示するようになった
- リモートの resume / fork が保存済み権限を維持するよう修正。新規セッションはサーバー側のモデル既定に従う
- 別アプリで開いているセッションを resume した場合、読み取り専用トランスクリプトとリトライ操作が表示されるようになった
- 自動承認レビューがコンパクション越しに認可コンテキストを保持し、無効化された承認を拒否するようになった

---

## CLI 0.153.4 (2026-09-04)

- **GPT-6-Astra がバンドルのモデルピッカーに表示されるようになり、モデルを明示設定していない場合の既定モデルになった**（#42874）。0.153.1〜0.153.3 の「既定は変えずカタログのみ追加」という位置づけからの方針転換。**ハーネス側で `model` を明示していないプロジェクトは、更新するだけで使用モデルが変わる**点に注意
- 修正: Astra の非同期質問ガイダンスを、当該ツールがセッションで使える場合のみ適用するよう限定（#42878）

---

## CLI 0.153.3 (2026-09-04)

- **GPT-6-Astra を Amazon Bedrock のモデルカタログに追加**（#42805）。Mantle / Runtime の global・US ルート向け
- 修正: GPT-6-Astra の非同期の確認質問ガイダンスを、サポートされているツールを使う形に訂正し、テキストのみ受理する点を反映（#42809）

---

## CLI 0.153.2 (2026-09-03)

- GPT-6-Astra の Fast ティア説明を「1.5x speed」から「**2x speed, increased usage**」に修正（#42632）。表示文言のみの変更でリクエストの挙動は変わらない

---

## CLI 0.153.1 (2026-09-03)

- **GPT-6-Astra のモデルカタログをバックポート**（#42605）。既定モデルを変えず、モデルピッカーにも出さないまま、**API 経由で GPT-6-Astra を設定できる**ようになった。ハーネス側で明示的にモデル指定して試すことは可能だが、既定の挙動には影響しない

---

## CLI 0.153.0 (2026-09-03)

- **プラグイン CLI がリモートマーケットプレイスに対応**（#42150）。`list` / `install` / `remove` をリモートマーケットプレイス相手に実行できる。Claude Code の `claude plugin` + マーケットプレイスに相当する導線が Codex 側にも揃った
- **`tui.auto_recap = false` 追加**（#42101）。自動リキャップを止めつつ手動 `/recap` は残せる。長いセッションで自動要約による文脈の作り替えを避けたいハーネスで有効
- **`features.context_management.experimental_mode` 追加（既定無効）**（#42385）。有効化すると**トークンバジェット方式のコンテキスト管理・history notes・`new_context` ツール**が使える。対象は **Codex バックエンドを使う適格な ChatGPT Plus / Pro / Pro Lite セッション**のみで、**API キーセッション・カスタムプロバイダ・一時的な structured thread は除外**
- **`tui.disable_paste_burst` へ移動**（#41976）。従来のトップレベル設定を置き換える（旧キーもフォールバックとして引き続き有効）
- **Vim モードの undo / redo**（#41941, #42140）。`u` / `Ctrl+R`。ペースト内容や添付を含むドラフト全体を保持
- **TUI 履歴の表示改善**（#41893, #42107）。パッチ全体、バックグラウンドターミナルへ送った入力、完了コマンドを個別に表示
- Plus / Team ユーザーに、約5時間の使用量ウィンドウの残りが半分を切った時点で早期警告（#42142）
- **`Interrupt` フックが公式 hooks ドキュメントへ収載**（0.150.0 で追加済み）。メインスレッドのアクティブターン中断時に走り、アイドルスレッドとサブエージェントでは走らない。`matcher` は無視。入力に `turn_id` / `permission_mode` を含む。command ハンドラの既定タイムアウトは **1 秒・上限 3 秒**。中断を阻止・再開はできず、出力は終了コード 0 の無出力か `systemMessage` を含む JSON のみ（プレーンテキストは不正）
- 修正: 外部 app-server 接続断のあと TUI セッションが自動再接続し、ドラフトとトランスクリプトを保持。不確実・キュー済みの送信は確認のため保留される（#41911, #41916, #41918）
- 修正: Full Access では確認のみのアクションで Guardian レビューをスキップ。User approval モードではバックグラウンドの Guardian スコアリングと prewarming をスキップ（機微アクションのチェックとユーザー入力要求は従来どおり）（#42147, #42256）
- 修正: Guardian のレビュー履歴が compaction・再起動・ユーザー作成 fork をまたいで維持され、ロールバック境界を尊重しつつサブエージェント履歴を分離（#41879, #42065）
- 修正: 記憶された MCP ツール承認が選択中のアプリアカウント単位にスコープされ、macOS で MCP 実行ファイルの相対パス起動が安定化（#42133, #42117）
- 修正: rollout 圧縮が共有履歴を含むようになり、`codex exec resume` が作業ディレクトリ選択時に圧縮済み rollout を扱え、symlink されたセッションルートでも thread fork が機能（#42039, #42135）
- API: app-server の thread メタデータに nullable な `model` / `reasoningEffort` を追加。モデルカタログが許可した場合 `request_user_input_async` による構造化非同期質問に対応（#42151, #42178）

---

## CLI 0.152.1 (2026-09-01)

- 修正のみ: Guardian（自動承認レビュー）が、モデルメタデータ経由で渡された Node REPL ポリシーを尊重するようになった

---

## CLI 0.152.0 (2026-09-01)

- **プランニングツール（`update_plan`）が既定で無効化**（#41744）。使うには `tools.update_plan.enabled = true` を明示設定する。**プラン提示を前提にしたハーネス（AGENTS.md の運用ルール等）は要見直し**
- **MCP ツール単位の `output_token_limit` 設定**（#41421）。ツールごとに出力トークン上限を設定でき、セッション再開をまたいでも truncation が一貫する。**設定キーの配置は 2026-09-02 時点で公式 config reference に未収載**
- **MCP サーバー名に `:` `@` `/` `.` を使用可能に**（#41700）。`@scope/pkg` のようなパッケージ形式の名前を CLI コマンド・認証まわり全体で扱える
- **app-server クライアントが `thread/shellCommand` のタイムアウトを設定可能に**（#41384）。1時間超の期限も指定できる
- **Vim モードの検索対応**（#41586）。ドラフト内で `/` `?` 検索、マッチのハイライト、`n` / `N` での反復移動
- **レート制限バナーからのアクション**（#41742）。使用量確認・クレジット管理・制限リセット・プラン管理へ導線
- **認証情報リフレッシュの進捗表示**（#41239）。TUI と `codex exec` の双方。Amazon Bedrock の再認証を含む
- プラグイン推薦の読み込みを起動時に開始し、初回ターンまでの待ちを短縮（#41375）
- 修正: 自動承認レビュー（Guardian）が長いメッセージとより大きなトランスクリプトを保持できるようになり、履歴コンパクション後もユーザー指示・回答・有効な承認を維持（#41931, #41660, #41846, #41852）
- 修正: 再開スレッドが作業ディレクトリ未指定時に保存済みのものを復元し、クライアントメタデータ更新でファイルシステム権限が失われない（#41567, #41464）
- 修正: MCP ツールがキャッシュ更新・リモートプラグイン変更をまたいで利用可能なままになり、認証リトライがヘルパー提供の最新ヘッダを使う（#41336, #41344, #41396, #41400）
- 修正: Windows の Microsoft Store 版 PowerShell でのサンドボックス実行、端末クエリでのサブプロセスハング、旧 JediTerm でのカーソル起因の表示崩れ（#41227, #41436, #41673）
- セキュリティ修正: クラウドタスク要求が信頼できないバックエンド URL を拒否し、リダイレクトを無効化して保存済み認証情報を保護（#41403）
- 修正: Vim 有効なコンポーザーが送信後・スラッシュコマンド実行後も Insert モードで新規ドラフトを開始（#41921）
- 修正: モデルピッカーを開いたときに選択中の項目を失わずに利用可能モデルを再取得（#41467）

---

## CLI 0.151.0 (2026-08-29)

- **オプション MCP サーバーのツール検出猶予期間（grace period）を設定可能に**（#41199）。従来は固定だった「必須でない MCP サーバーの起動待ち」を調整できる。**設定キー名は 2026-08-30 時点で公式 config reference に未収載**（`mcp_servers.<id>.startup_timeout_sec` / `startup_timeout_ms` / `required` は既存キー）
- **拡張（extensions）が MCP ツールの結果をモデルに届く前に検査・置換できるようになった**（#41202）。Claude Code の `PostToolUse` フックに相当する介入点が MCP ツール結果に対して開いた
- **プラグインカタログがリポジトリ単位の設定を合成**するようになり、不正な project marketplace があっても有効なプラグインを隠さずに報告する（#41208）
- 修正: TUI のターンをまたいで復元済み権限プロファイルを保持し、`/cd` がサンドボックス制限を弱めないようにした（#41192）
- 修正: モデル切替時・別モデルへのフォールバック時にツールの利用可否と reasoning effort が正しく保たれるようにした（#41195, #41206。Ultra reasoning のフォールバックがモデル依存に）
- 修正: リモートサンドボックスの強制を、executor の実際のホームディレクトリ・OS・パス規約に基づいて行うようにした（#41196, #41204, #41207, #41209。deny-read の照合も executor のパス意味論に合わせた）
- 修正: app-server 応答で MCP のツール／リソースの構造化エラーを保持（#41196）
- 修正: ネストしたサブエージェントのトークン使用量をルートゴールの予算に算入（#41183）
- 修正: 権限状態が変わった後に古い Guardian 分類結果がアクションを承認してしまう問題（#41196）

---

## CLI 0.150.1 (2026-08-27)

- 修正: リモートコンパクションが保持画像をトークン予算に算入するようになり、必要に応じて古い画像から切り落とす（既定挙動）

---

## CLI 0.150.0 (2026-08-26)

- **`Interrupt` フック（新イベント）**: アクティブなトップレベルターンが中断されたときに command / MCP ハンドラを実行できる。0.148.0 時点の 11 イベントに続く 12 番目（公式 hooks ドキュメントへの記載は 2026-08-28 時点で未反映。リリースノートのみ）
- **タスクの `@` メンション**: 他の Codex タスクを `@` で参照でき、ターミナルからエージェントにタスクの読み取り・作成・メッセージ送信を依頼できる
- **`/copy` のピッカー**: 応答全体・個別コードブロック・引用ブロックを選んでコピー
- **タスクの自動命名**: 無名のターミナルタスクに説明的なタイトルが自動付与され、`/rename` は会話内容から編集可能なタイトルを提案する
- **Markdown リンクのクリック可能表示**: 対応端末ではラベル表示。非対応端末では URL がそのまま残る
- **権限モード切替のキーバインド**: 権限モードをサイクルするショートカットをバインド可能に（`tui.keymap.<context>.<action>`）。Vim モードで `.` による直前編集の繰り返しに対応
- 修正: 未信頼プロジェクトではプロジェクトレベルの `AGENTS.md` 指示を供給しなくなった。権限変更後も managed deny-read ルールが維持される
- 修正: app-server 診断における認証情報の redact 強化（provider / 認証リフレッシュ / attestation フィールド）
- 修正: リモート MCP の bearer トークン解決、必須サーバー起動（旧 executor 互換を維持）
- 修正: Windows の昇格サンドボックス設定と Unicode ユーザーパス配下の起動エイリアス
- 修正: 端末を掴んだままのデタッチプロセスや端末出力バッファ満杯による Unix シャットダウンハング
- 修正: Amazon Bedrock モデルにおける会話コンパクションとマルチエージェント互換性

---

## CLI 0.149.1 (2026-08-24)

- **`codex mcp-server` の非推奨化**: Codex 自体を MCP サーバー化する `codex mcp-server` コマンドが非推奨になった。後継は **Codex app server**（`codex app-server`）。JSON-RPC 2.0 ベースで stdio / WebSocket / Unix socket をサポートし、認証・会話履歴・承認・ストリーミングイベントまで含む深い統合を提供する
  - Claude Code から Codex を使う場合は、公式の **[Codex plugin for Claude Code](https://github.com/openai/codex-plugin-cc)** を使うことが公式に推奨された（`/plugin marketplace add openai/codex-plugin-cc` → `/plugin install codex@openai-codex`）
- その他はバグ修正・パフォーマンス改善のみ

---

## CLI 0.149.0 (2026-08-20)

- **`codex agents` ダッシュボード**: タスクの検索・開始・オープン・リネーム・停止を行う対話的ダッシュボード。TUI の agents overview としても利用でき、ショートカットは設定可能
- **`codex queue`**: 既存のローカル / リモートセッションへメッセージを送り込むサブコマンド。アイドルセッションを確実に起こす。名前指定が重複した場合は最新セッションを優先
- **作業ディレクトリ操作コマンド**: TUI セッションで `/cd`・`/pwd`・`/cwd` が使えるようになった
- **Vim 編集の拡張**: 文字置換と `cw` / `c$` / `cc` などの change モーションに対応
- **`codex doctor` の診断拡張**: エンドポイント保護、ネットワーク / プロキシ障害、デスクトップアプリの状態、アップデート接続性を診断（Windows サンドボックス診断も追加）
- **SDK**: CLI config オーバーライドをそのまま渡せるようになり、推論努力度に `max` / `ultra` を選択可能に
- スキルカタログのトークンバジェットを設定可能化
- 修正: resume / fork したスレッドが、現在の既定へ暗黙にフォールバックせず元のアクティブな権限プロファイルを復元するようになった
- 修正: サブエージェント活動の二重表示と、サブエージェント通知 / 承認の TUI ルーティング
- 修正: Windows Terminal のスクロールバックにインライン TUI 履歴が残るようになった
- ドキュメント: secure devcontainer における DNS exfiltration リスクと信頼境界の限界を明記

---

## CLI 0.148.0 (2026-08-18)

- **`/export` によるトランスクリプト書き出し**: TUI の会話全体を Markdown としてクリップボードまたは新規ファイルへエクスポート
- **`codex exec fork`**: 非対話モードでセッションを分岐。TUI の resume ピッカーからはセッションのアーカイブ / 復元が可能に
- **起動中のプロンプト下書き**: TUI 初期化中にプロンプトを入力でき、起動中も resume / fork の進捗が表示される
- **`/status` にスレッド単位のクレジット / コスト表示**: 対象となる Business / Enterprise ワークスペースで、推定クレジット・USD コスト・モデル/推論/速度/トークンの内訳を `/status`・ステータスライン・ターミナルタイトルに表示
- **Amazon Bedrock Runtime を組み込みプロバイダ化**: `amazon-bedrock-runtime` プロバイダを追加。リージョン別 `bedrock-runtime` の OpenAI 互換エンドポイントに対し、プロバイダ単位の AWS プロファイル / リージョン / トランスポート上書きとベアラートークン認証（SigV4 併用）をサポート。GPT-5.6 は global 版と US クロスリージョン版を提供し、フォールバック/バックグラウンドタスクは global ルーティングを優先。当プロバイダでは Web 検索は無効
- **Hooks の非同期実行**: command ハンドラに `async = true` を指定するとバックグラウンド実行される（セッション単位の同時実行上限あり）。非同期フックは起動元の操作をブロック・停止・書き換えできず、結果は安全なターン境界（サンプリング後の現ターン、またはアイドル時は次のユーザープロンプト直前）で注入される。`SessionEnd` は同期のまま
- **Hooks から MCP ツールを呼び出し可能に**: ハンドラ種別 `mcp_tool`（`server` / `tool` / `input` / `timeout` / `statusMessage`）を実行対応。`input` 内のフック変数プレースホルダは JSON 型を保ったまま展開される。`SessionEnd` と MCP 呼び出し非対応ランタイムでは起動時警告を出してスキップ
- **skill-creator の整理**: 同梱 skill-creator ガイドをより絞った内容に変更し、未記入の TODO プレースホルダを検証で拒否するように
- **修正**: モデル切り替え / 設定更新が古い指示を残したり実行中ターンを途中で変更する問題、セッション再開時に保存済み作業ディレクトリと承認ポリシーが復元されない問題、プロバイダの一時障害からのターン再接続、OAuth 再認証後に Codex を再起動せず MCP サーバーが復帰、TUI 起動時にバッファ済み端末入力がプロンプトを誤発火する問題、CRLF 貼り付け / 折り返し空白 / 長い URL の描画、Linux・Windows でサンドボックス制限が拒否パス・読み取り不能パスに対して fail closed になるよう修正

## CLI 0.147.0 (2026-08-07)

- **ポータブル Agent Plugins**: プラグインをポータブル形式でインストールし、local / personal / workspace / remote のプラグインカタログを横断検索
- **会話セクション**: 会話を永続的・手動並び替え可能なセクションに整理し、長いトランスクリプトを段階的に閲覧
- **`--approve-for-me` フラグ**: 自動レビュー済み承認を有効化する新 CLI フラグ
- **Cursor スキルインポート**: Cursor 管理スキルをインポートし、インポート済み Claude / Cursor 会話の変更を重複作成せず同期
- **MCP 2026-07-28 プロトコル対応（オプトイン）**: ページネーション付きディスカバリ、マルチラウンドリクエスト、非ブロッキングサーバー起動をサポート
- **Bedrock 拡張**: キャッシュ済み Web 検索とリモート会話コンパクションを Amazon Bedrock で有効化
- **`codex exec --full-auto` 削除**: 代わりに `--sandbox workspace-write` を使用
- **修正**: 表示コマンド・再生履歴からのシークレット/ベアラートークンのマスキング、フォーカス復帰時のターミナル入力欠落防止、日本語・絵文字・ハイパーリンクの描画/カーソル位置補正、Windows バックグラウンドプロセスの割り込み・パス処理、未知ローカルプロジェクトへの明示的信頼要求
- **依存更新**: MCP SDK 3.0.0 / Ratatui 0.30.2 / V8 150.4.0
- 冗長な Linux バンドルアーカイブの発行を停止（標準 `codex-package-<target>` アーカイブを使用）

## CLI 0.146.1 (2026-08-05)

- **サイバー能力モデルの自動レビュー既定を安全側に変更**: cyber-capable モデル向けの safer automatic-review defaults を適用し、権限変更をターミナル UI で説明表示するように（0.146 系へのバックポート）

## CLI 0.146.0 (2026-07-29)

- **セッション命名・ピン留め**: `/new` / `/clear` で新セッションに名前を付けられるように。重要スレッドのピン留め、サイド会話を閉じずに切り替え可能に
- **Agent Plugins マニフェスト対応**: workspace プラグイン公開、Amazon Bedrock / Claude Code 向けの追加プラグインマーケットプレイスをサポート
- **スレッドフォーク強化**: ページネーション付き履歴でのフォークに対応。スレッド一覧に現れない一時フォークも可能に
- **リモート Code Mode**: app-server から WebSocket 経由でリモート Code Mode ホストに接続可能
- **スタンドアロン Web 検索**: 対応するカスタムモデルプロバイダで単体 Web 検索を有効化
- **executor 提供スキルの発見**: 明示選択されたスキルを含め、executor が提供するスキルと関連リソースを安全に読み取り
- 信頼性改善: プロキシ設定を全経路で尊重（認証・プラグインDL・MCP 認可・リモート実行・WebSocket・LM Studio）、MCP サーバーの自動再接続、タイトなコンテキスト予算下でのスキルカタログ保持改善と切り詰め警告

## CLI 0.145.0 (2026-07-21)

機能追加の大型リリース。

- **`/import` の大幅拡張**: Claude Code に加えて **Cursor からの移行**に対応。設定・MCP サーバー・プラグイン・セッション・コマンド・プロジェクトスコープのメモリまで選択的にインポート可能に
- **ページネーション付きスレッド履歴（実験的）**: 効率的な resume、検索、名前の永続化、サブエージェント対応、メモリ連携
- **マルチエージェント V2 の安定化（opt-in）**: サブエージェントごとのモデル・reasoning レベル・並列度の設定、ロール復元、エージェント間ナビゲーション改善
- **Amazon Bedrock ログイン（実験的）**: カスタムエンドポイント・認証に対応。Bedrock のデフォルトモデルは GPT-5.6 Sol
- **音声入出力**: 一般的なローカル音声フォーマットの入力・ツール出力に対応。ストリーミングのリアルタイム V3 会話を導入
- **ターミナル UI にインライン可視化リンク**: セキュアなクリック可能リンクで可視化を表示
- **プロンプト編集で文脈保持ブランチ**: 過去プロンプトの編集・リトライ時に元の会話・添付・メンションを保持したブランチを作成
- **安全性強化**: 強制 `rm` 検出の改善、full-access 確認の一貫化、ツール間での拒否理由の保持
- そのほか: 長い会話のターミナル応答性改善（インクリメンタル Markdown レンダリング）、MCP 起動タイムアウト強制・OAuth リフレッシュ直列化、Windows のネイティブ exec-server サンドボックス化、同梱 ripgrep を 15.2.0 に更新、バンドルの GPT-5.4 利用を GPT-5.6 Terra / Luna に移行

---

## CLI 0.144.6 (2026-07-18)

- **バンドルモデルメタデータ更新**: GPT-5.6 Sol / Terra / Luna の同梱 instructions をリフレッシュし、コンテキストウィンドウを 272,000 トークンに修正

---

## CLI 0.144.5 (2026-07-16)

- **dangerous-command 検出を改善**: 強制 `rm` の変種をより広く検出し、コマンド拒否時により明確な理由を提示するように

---

## CLI 0.144.4 (2026-07-14)

- パッチリリース。公式リリースノートに「ユーザー向け変更なし」と明記（chores のみ）

---

## CLI 0.144.2 / 0.144.3 (2026-07-13)

0.144.1 のパッチリリース2件。

- **Guardian auto-review のプロンプト回帰をリバート**: auto-review のポリシー・リクエスト形式・ツール挙動を従来版に復元（0.144.2）
- 0.144.3 はバージョン番号のみの更新でコード変更なし

---

## CLI 0.144.1 (2026-07-09)

0.144.0 の同日パッチリリース。インストーラと code mode の信頼性修正のみ。

- **standalone インストール修正**: GitHub がコンパクト/並べ替え済みのリリースメタデータを返すとインストールが失敗する問題を修正
- **macOS パッケージで code-mode host を同梱公開**: `codex` 実行ファイルと並んで code-mode host を配置
- **code mode のフォールバック**: 併設 host バイナリが利用不可でも埋め込みランタイムにフォールバックして動作継続

---

## CLI 0.144.0 (2026-07-09)

- **`writes` app-approval モード追加**: 宣言済みの read-only アクションは許可しつつ、書き込み操作のみ承認を求める中間モード
- **usage-limit reset credits の拡充**: クレジットの種別と有効期限を表示し、どのクレジットを redeem するか選択可能に
- **MCP 対話型認証が標準機能に**: MCP ツールが experimental opt-in なしで対話的に認証を要求可能（auth elicitation デフォルト有効化）
- **app-server ホストのランタイム認証**: ホストが実行時に Codex 認証を提供でき、ログイン成功時に hosted ページへリダイレクト可能
- **Ultra reasoning の同時実行警告**: Ultra 選択時にマルチエージェント並列度が高いと使用量が急増しうる旨を警告
- **pnpm グローバルインストール検出**: 診断と更新が正しいパッケージマネージャを使用
- **修正**:
  - 廃止モデルを参照する compaction を現在選択中のモデルでリトライし、ChatGPT スレッド再開を復旧
  - Intel macOS リリースバイナリでの Code Mode クラッシュ修正
  - Windows sandbox: writable root 内のファイル削除と managed primary runtime へのアクセスを許可
  - ペーストされた端末制御シーケンスによる TUI 描画・履歴破損を防止（サニタイズ）
  - 長時間セッションで `codex_apps` コネクタの期限切れ認証を自動リフレッシュ
  - Responses WebSocket が system proxy / カスタム CA を尊重しつつ低レイテンシトランスポートを維持
- **その他**: device-code ログインのフィッシング警告文を明確化、リモート実行環境でのプラグインスキル読み込み高速化、`/review` ブランチピッカー高速化、Bedrock モデル名を GPT-5.6 ファミリー/バリアントが分かる表記に変更

---

## CLI 0.143.0 (2026-07-08)

- **リモートプラグインをデフォルト有効化**: カタログ行のリッチ化、npm マーケットプレースソース対応、remote/local バージョンの可視化を含む
- **システムプロキシ対応（macOS / Windows）**: 認証と Responses API トラフィックを OS のシステムプロキシ（PAC / WPAD 設定含む）経由でルーティング可能に
- **`codex remote-control pair` 追加**: 稼働中デーモンから手動ペアリングコードを生成
- **Amazon Bedrock GPT-5.6 モデル追加**: Sol / Terra / Luna の 3 モデル。reasoning effort `max` をファーストクラスでサポート
- **MCP tool search をデフォルト化**: MCP ツールはデフォルトで tool search を使用。ChatGPT ホストの MCP サーバーは session 認証を明示利用可能
- **app-server 拡張**: environment 情報の inspection RPC、子孫スレッド一覧、特定ターン経由の履歴 fork（`thread/fork` に `turn_id`）
- **修正**:
  - Windows ConPTY の改行・バックスペース入力処理、sandbox 資格情報リトライのエッジケース
  - 古い TUI 安全確認プロンプトの残留、レビューキャンセル時に MCP startup が busy のままになる問題
  - exec-server 一時オフライン時の復旧改善、remote-control トークンリフレッシュのリトライストーム防止
  - シャットダウン時の realtime transcript 末尾・terminal rollout イベントの保全
  - GitHub API レート制限によるインストーラ失敗を低減（リリースメタデータ再利用）
- **セキュリティ**: OpenSSL / Hono / fast-uri / quick-xml / crossbeam-epoch を脆弱性対応版に更新

---

## CLI 0.142.1 / 0.142.2 (2026-06-25)

0.142.0 への追随パッチ。0.143.0 の一部機能が先行バックポートされた。

- **Windows システムプロキシ対応（0.142.1, opt-in）**: 認証トラフィックで PAC / WPAD / 静的プロキシ / バイパスルールをサポート
- **macOS システムプロキシ対応（0.142.2）**: `respect_system_proxy` 有効時に認証クライアントがシステムプロキシ / PAC / WPAD 設定を尊重
- **MCP tool search をデフォルト化（0.142.2）**: 対応環境で MCP ツールの発見性を改善しつつ、旧モデル・プロバイダとの互換を維持
- **PowerShell AST 安全性強化**: 安全性分類器が検査できない実行可能 AST 領域を含む PowerShell コマンドは承認必須に
- **その他**: プラグインのダークモードロゴ対応、safety-buffering UI メタデータ、Bedrock 期限切れ資格情報の実用的な復旧ガイダンス、リモート画像入力の明示的バリデーションエラー、OpenSSL / esbuild 更新
- **0.142.3〜0.142.5 (2026-06-26〜07-01)**: 保守のみのパッチリリース。0.142.5 は Responses WebSocket リクエストペイロード全文がトレースログに書き込まれる問題の防止をバックポート

---

## CLI 0.142.0 (2026-06-22)

- **`/usage` で usage-limit reset credits を表示・redeem 可能に**: 確認・リトライ・利用可否の更新状態付き
- **`/plugins` のリモートプラグイン整理**: OpenAI Curated / Workspace / Shared with me のセクション分け。適格なターンで関連プラグインの推薦・インストールが可能
- **rollout token budgets（設定可能）**: エージェントスレッド横断でトークン使用量を追跡し、残量リマインダーを提示、枯渇時はターンを中断
- **multi-agent delegation 設定**: app-server クライアントがスレッド/ターンレベルで delegation を disabled / explicit-request-only / proactive に設定可能
- **indexed web-search モード追加**: ライブ検索は許可しつつ、直接のページアクセスはサーバー承認済み URL に制限
- **スケジュールされた UTC 時刻リマインダー**: Codex が定期的な現在時刻リマインダーを受信し、clock ツールで現在時刻を直接照会可能（app-server 提供クロックにも対応）
- **修正**:
  - Linux TUI: `Ctrl+Z` サスペンド→`fg` 復帰後の描画を復旧
  - exec-server プロセスと stdio MCP セッションが一時切断に耐えるように（signed-URL リフレッシュ、リトライ安全な stdin 書き込み）
  - リモート環境で executor ネイティブのパス・シェル・AGENTS.md 探索・sandbox 挙動を OS 横断で維持
  - 親エージェントがサブエージェントの terminal エラーを受け取れるように（空の成功として見えなくなる問題を修正）
  - goal-first スレッドが `thread/list` / `thread/search` に再び出現するよう修正
- **パフォーマンス**: DNS 遅延処理・モデルキャッシュのウォーム化・プラグインスキルのパース再利用等で起動・セッションレイテンシを削減。WebSocket ペイロードの毎イベントログを廃止しログ肥大を抑制

---

## CLI 0.141.0 (2026-06-18)

- **Noise relay による E2E 暗号化**: リモート executor が認証付き・エンドツーエンド暗号化された Noise relay チャネルを使用（デフォルト化）
- **クロスプラットフォームリモート実行の強化**: executor ネイティブの作業ディレクトリ・シェルを維持し、app-server / exec-server 境界でファイルシステム権限パスを保持
- **executor プラグインの stdio MCP をスレッド単位で有効化**: created-by-me マーケットプレースと認証別 curated カタログも追加
- **app-server 拡張**: 直下の子スレッド一覧、外部エージェント import の詳細な結果照合、rate-limit reset credits の読み取り・redeem
- **TUI 入力プロンプトの自動解決**: 一定時間操作がない場合に入力プロンプトを自動解決。カウントダウンは操作で一時停止
- **realtime 制御**: 音声の明示的 append、Codex 応答の会話への入り方の制御、起動時コンテキストの省略
- **修正**:
  - hook trust バイパスが `codex exec` のスレッド開始・resume を通して持続。blocking `PostToolUse` hook が code-mode ツール呼び出しを正しく拒否
  - Windows sandbox の失効資格情報を自動修復、PowerShell コマンドのバックグラウンド化までの猶予を延長
  - 同梱 SQLite を WAL-reset 破損修正入りバージョンにピン
  - エンタープライズプロキシで一般的な P-521 証明書署名の TLS 接続をサポート
- **パフォーマンス**: tool search のキャッシュ、リクエスト/履歴の重複コピー排除により大規模ツールセッションのレイテンシ・メモリを削減

---

## CLI 0.140.0 (2026-06-15)

- **`/import` 追加**: Claude Code からセットアップ・プロジェクト設定・最近のチャットを選択的にインポート
- **セッションの完全削除**: `codex delete` / `/delete` / app-server `thread/delete`。確認セーフガードとサブエージェントのクリーンアップ付き
- **`/usage` 拡充**: 日次・週次・累積のアカウントトークンアクティビティを表示
- **認証の強化**:
  - **Amazon Bedrock API キー認証（managed）** を追加
  - **CLI / MCP OAuth 資格情報の暗号化ローカル保存** に対応
- **`@` で unified mentions メニューをデフォルト化**: ファイル・プラグイン・スキルを統一メニューから参照
- **`/goal` の入力保全**: 巨大テキスト・大きなペースト・画像添付を保持（リモート app-server セッション含む）
- **修正**:
  - 破損した SQLite state DB を自動でバックアップし rollout データから再構築
  - `/review` で guidance キュー中に `Esc` を押すとクラッシュする問題を修正（キャンセル時も guidance を保持）
  - MCP 信頼性向上: 一時的な起動失敗のリトライ、使用不能な OAuth 資格情報を logged out として報告、明示的に無効化したサーバーの維持
  - 非 TTY バックグラウンドコマンドを Ctrl-C で中断可能に（最終出力と exit status は保持）
- **その他**: 大規模リポジトリ・長期セッションの応答性改善（fsmonitor 保持、turn-diff キャッシュ等）。実験的な `/realtime` 音声制御を TUI から削除

---

## CLI 0.139.0 (2026-06-09)

0.138.0-alpha.7 由来の変更（MAv2 residency LRU 等）は本リリースに収録された。

- **Code mode の standalone web search**: code mode から（ネストした JavaScript ツール呼び出し含め）スタンドアロン検索を直接呼び出し、プレーンテキストの検索結果を受領可能に
- **Multi-Agent v2 の容量管理刷新**:
  - **residency LRU**: アイドル状態の v2 サブエージェントを `ThreadManager` から退去可能に（論理識別と読み込み状態を分離）
  - **並列実行のカウント方式変更**: 上限を「アクティブな非 root v2 ターン数」で計測（root / v1 は対象外）
  - **`close_agent` → `interrupt_agent` リネーム（v2 のみ）**: 実際の動作（現在ターンの中断）に合わせた命名。v1 サーフェスは変更なし
- **ツールスキーマ互換性向上**: ツール / コネクタの入力スキーマで `oneOf` / `allOf` を保持。巨大スキーマの圧縮時も浅い構造をより多く維持
- **`codex doctor` 拡張**: ローカルレポートにエディタ・ページャ環境の詳細を含める（JSON 出力では raw 値を redact）
- **プラグインマーケットプレース改善**: `marketplace list --json` にソース情報を追加、plugin list はキャッシュ済みリモートカタログから即応答しバックグラウンドで更新
- **修正**:
  - `codex resume --last "..."` / `codex fork --last "..."` が末尾引数を session ID ではなく初期プロンプトとして解釈
  - サブエージェント由来の MCP startup 警告を当該スレッドにスコープ（親スレッドの重複警告・スピナー残留を解消）
  - 画像編集が会話履歴からの推測ではなく参照された正確なファイルパスを使用
  - `/new` / `/clear` / `/fork` 時に cloud-managed requirements / feature flags が失われない
  - sandbox 実行で承認済み escalation 決定を保持し、proxy-only ネットワーキングをより一貫して強制
- **内部**: リリースビルドでシンボルアーカイブを再度分離出力、`rusty_v8` 149.2.0 更新

---

## CLI 0.138.0 (2026-06-08)

安定版リリース。alpha.1〜.6 の内容が統合された（各 alpha 節は履歴として下方に残置）。

- **`/app` による Codex Desktop へのハンドオフ**: macOS とネイティブ Windows で現在の CLI スレッドを Desktop に引き継ぎ。Windows ワークスペース起動もディープリンクで Desktop を直接開く
- **画像パスのモデル公開**: ローカル画像添付と standalone 画像生成が保存先ファイルパスをモデルに公開し、後続の編集・参照が確実に
- **Reasoning effort 選択の柔軟化**: `Alt` バインドが効かない端末向けの TUI フォールバックショートカット追加。モデル定義の effort レベルをモデルが広告する順序で反映
- **認証 / app-server**: アカウントトークン使用量の読み取り API、v2 personal access token を CLI / app-server フローでサポート
- **プラグイン自動化の構造化出力拡充**: add / remove / marketplace コマンドの `--json` 対応、plugin list JSON にマーケットプレースソース、plugin detail に default prompts・リモート MCP サーバー・利用不可アプリテンプレートを公開
- **修正**:
  - Goal 挙動の安定化: `/goal edit` の複数行ペーストが早期送信されない、idle 自動ターンが Plan mode に入らない、terminal ターン失敗後の自動継続を停止
  - fork したスレッドがユーザーのリネーム済みタイトルを維持
  - TUI: ストリーミング中の余分な空行を解消、キャンセルしたプロンプトをカーソル末尾で再表示、config 書き込み失敗時に原因を表示
  - 起動耐性: `/usr/bin/bash` フォールバック、Linux の長い proxy ソケットパス対応、期限切れ OAuth-backed MCP 資格情報の事前リフレッシュ
  - リモート / シンボリックリンク環境で正しい `AGENTS.md` を一貫して読み込み
- **パフォーマンス**: TUI 起動時のプラグイン discovery 再利用、`resume --last` の state DB 優先解決、memchr による大規模ストリーム処理の高速化

---

## CLI 0.138.0-alpha.5 / .6 (2026-06-05〜06, プレリリース)

GitHub Releases に `rust-v0.138.0-alpha.5`（2026-06-05 23:27 UTC）と `rust-v0.138.0-alpha.6`（2026-06-06 03:23 UTC）が公開。リリースノートは空のため、`rust-v0.138.0-alpha.4` 以降の `main` ブランチコミットから主要なユーザー向け変更点を整理。安定版 0.138.0 (2026-06-08) に統合済み（本節は履歴目的で残置）。

### Code mode / Responses Lite

- **`use_responses_lite` の "override" 制御**: Responses Lite の有効化を override ロジックで切り替え可能に
- **Responses Lite で standalone ツールを使用**: Responses Lite トランスポートに専用のスタンドアロンツールセットを採用
- **Responses Lite トランスポートヘッダーを送信**: API 側でリクエスト経路を識別できるよう専用ヘッダーを付与

### Plugins / App-server

- **`plugin` サブコマンドに JSON 出力を追加**: スクリプト連携が容易に
- **`plugin read` でリモート MCP サーバーを公開**: app-server 経路でリモート MCP サーバー情報を取得可能
- **利用不可なアプリテンプレートを `plugin detail` で公開**: 表示はするがインストール不可なテンプレートを区別
- **プラグインサービスのポーリング頻度を低下**: 起動時負荷を軽減
- **TUI 起動の高速化**: プラグイン discovery を再利用してコールド起動を短縮
- **legacy リモートプラグイン起動同期を削除**

### Multi-Agent v2 / Goal 拡張

- **MAv2 メッセージペイロードの暗号化**: マルチエージェント v2 のメッセージ payload を暗号化
- **v2 agents の delivery 時リロード**: 新着 delivery 時に v2 agents 設定を再読込
- **v2 personal access token のサポート（codex-rs）**
- **`/goal` 制御コマンドの usage テキスト修正**
- **Goal 拡張のコア挙動アラインメント (1/2, 2/2 完了)**: Goal runtime を拡張機能側へ完全移行
- **terminal turn error 後の active goals をブロック**

### Sandbox / Permissions

- **マネージドパーミッションプロファイルの allowlist を強制**: マネージド設定下で profile allowlist が enforce されるように
- **exec policy のファイルシステムポリシーを profile から導出**: profile 設定をベースに exec policy を構築
- **Linux サンドボックスで proxy 経由の `socketpair` を許可**: proxy ルーティング下で `socketpair` システムコールを許可
- **Windows サンドボックスバックエンドを exec policy で尊重**
- **Windows サンドボックスセットアップの診断改善**
- **`/usr/bin/bash` シェルフォールバックを追加**: 環境シェル情報を渡せるように

### TUI

- **コードコメントディレクティブを TUI リプレイで描画**
- **ストリーミング中の二重空行を抑制**
- **キャンセル時に prompt カーソルを末尾に復元**
- **Windows composer 背景の修正**
- **TUI 設定書込エラーの原因を表示**: write エラー時に詳細を露出
- **TUI 内の terminal visualization 指示を gate 化**: 環境に応じて制御

### App-server / Remote Control / Account

- **無効状態でも remote-control のペアリングを許可**
- **remote-control ペアリング状態の transport / RPC を追加**
- **app-server で account token 使用量を公開 (1/2)**
- **`app-server` API で runtime workspace ルートを絶対パス化**
- **`resume --last` を state DB 優先で解決**: 復帰の信頼性向上
- **thread settings で `cwd` を絶対パス必須化**
- **Windows のアプリワークスペースをディープリンクで開く**
- **長い proxy ソケットパスの修正**

### コア / Skills / その他

- **AGENTS.md discovery で論理パスを維持**: シンボリックリンク等でもパスが logical に保たれる
- **Skills load 警告の重複排除**
- **CI 設定変更を push するスキルを追加**
- **`Op` プロトコルから submission 側 serde を削除**: 内部プロトコル整理
- **OAuth トークンを起動前にリフレッシュ（`rmcp`）**: 期限切れ token によるエラーを抑制
- **Bazel 起動オプションをコマンド間で安定化**
- **環境シェル情報を渡す（`/usr/bin/bash` フォールバックと連動）**
- **ターン diff トラッカーをマルチ env 対応化**
- **WSL ローカル curated discovery のバウンド化**
- **turn profiling analytics 追加**
- **sandbox outcome テレメトリイベントを発行**
- **turn moderation メタデータを app-server へ転送**
- **v1 spawn メタデータの可視性を保持**
- **エージェント制御モジュールの分割（リファクタ）**

### ビルド / リリース

- **Winget リリース環境シークレットを使用**
- **Windows クロスビルドの CI 追加**
- **Rust リリースワークフロー整理**

---

## CLI 0.138.0-alpha.3 / .4 (2026-06-04, プレリリース)

`rust-v0.138.0-alpha.3`（2026-06-04 20:18 UTC）と `rust-v0.138.0-alpha.4`（2026-06-04 22:01 UTC）が公開。リリースノートは空のため、`rust-v0.138.0-alpha.2` 以降の `main` ブランチコミットから主要なユーザー向け変更点を整理。安定版 0.138.0 (2026-06-08) に統合済み（本節は履歴目的で残置）。

### Code mode

- **コードモードからツール名前空間を除外可能化** (`core: allow excluding tool namespaces from code mode`): code mode 利用時に特定のツール名前空間をモデルに公開しないよう設定でき、context 圧迫やセキュリティ要件に対応
- **画像生成の保存パスヒント追加**: standalone 画像生成ツールが保存先パスを返すヒントを付与し、ユーザーが生成画像のローカル位置を把握しやすく

### Model / Reasoning

- **モデル定義の reasoning effort をサポート**: モデル側がメタデータで宣言した reasoning effort 値を Codex が読み取り、UI と挙動に反映
- **モデル側 reasoning effort の順序を採用**: effort セレクタの順序もモデル側宣言を優先

### Plugins / App-server

- **`plugin list` JSON 出力にマーケットプレースソースを含める**: プログラム連携時にプラグインの来歴を判別可能
- **`app-server -c` で config 上書きをサポート**: 起動時に CLI と同様の `-c` config override が利用可能
- **External agent セッション検知の境界整理** (`Bound external agent session detection work`): 外部エージェント連携時のセッション識別ロジックを限定
- **External agent migration: 異種 MCP transport の混在を回避**: 外部エージェント移行時に異なる transport の MCP 設定が混ざらないようガード

### AGENTS.md / コア

- **AGENTS.md ロードを environment filesystem 経由に**: AGENTS.md 読み込みを environment 経由ファイルシステム抽象に集約（remote / sandboxed セットアップでの一貫性向上）
- **`experimentalFeature/enablement/set` の整理**: 実験的機能セット用 API/設定を整理し、無効/削除済みエンドポイントを除去
- **`response.processed` websocket リクエストを削除**: 旧プロトコル要素の撤去

### Analytics

- **`codex-analytics`: 初期化時に forked thread id を発行**: 分岐スレッド ID を analytics 初期化時点で発行し、フォーク後のイベント紐付けが安定化

### ビルド / セキュリティ

- **リリースバイナリで ThinLTO を採用**: バイナリサイズ・性能の最適化（リンク時間とのトレードオフ）
- **Azure artifact 署名環境シークレットを使用**: リリース署名フローを Azure 側 secrets に移行
- **Windows サンドボックスビルドスクリプトの lint 修正**

---

## CLI 0.138.0-alpha.1 / .2 (2026-06-04, プレリリース)

GitHub Releases に `rust-v0.138.0-alpha.1`（2026-06-04 05:02 UTC）と `rust-v0.138.0-alpha.2`（2026-06-04 17:26 UTC）が公開。リリースノートは空のため、0.137.0 stable 以降の `main` ブランチコミットから主要なユーザー向け変更点を整理。安定版 0.138.0 (2026-06-08) に統合済み（本節は履歴目的で残置）。

### Code mode

- **ローカル画像パスをモデルに公開**: `code-mode` でモデルがローカル画像パスを参照できるよう公開（Windows 含むカバレッジ復元）
- **Bazel 設定の Codex worktree 内コピー**: ユーザーの Bazel 設定を Codex worktree にコピー（再現性向上）

### Multi-Agent v2

- **MAv2 設定のカタログ化** (`feat: catalog multi-agent v2 config`): MAv2 関連設定をカタログとして管理する仕組みを追加
- **MAv2 プロンプトの微調整** (`nit: small prompt update for MAv2`)

### Plugins / Goal 拡張

- **リモートプラグインのデフォルトプロンプトを保持**: リモート読み込み時に default prompts が消えないよう修正
- **`/goal edit` の複数行ペースト修正**（再修正）

### App-server / Account session

- **app-server account session プロトコル追加 (1/2)**: profile-switcher の前段として account session 切り替え RPC をアプリサーバに導入

### コア / リモート圧縮

- **`SandboxPolicy` を `exec` に通さない**: コア API のシグネチャ整理。`exec` 経路から `SandboxPolicy` を排除
- **リモート圧縮時にオーバーサイズ tool output を書き換え**: cold rollout / リモート圧縮フローで巨大ツール出力を縮約

### その他修正

- **Git enrichment ガード**: `/diff` 等の git enrichment 経路をガードして例外時にハングしないよう保護
- **`codex-pr-body`: 機密参照を回避**: PR 本文生成時に confidential references を含めないよう除外
- **fork スレッド名の継承を修正**

---

## CLI 0.137.0 stable (2026-06-04)

`rust-v0.137.0` stable がリリース (2026-06-04 01:17 UTC)。リリースノート本文は空。直前の `rust-v0.137.0-alpha.5` と内容差は無く、`alpha.4` / `alpha.5` の節で記載した全変更点（v1 Skills 拡張、MAv2 dogfood デフォルト、Goal 拡張、Remote Control、app-server、Cloud config bundle、TUI 改善、Windows BuildBuddy/UAC manifest 等）がそのまま 0.137.0 として安定版化された。詳細は次節（`alpha.4 / .5`）を参照。

---

## CLI 0.137.0-alpha.4 / .5 (2026-06-03, プレリリース)

GitHub Releases に `rust-v0.137.0-alpha.4`（2026-06-03 01:26 UTC）と `rust-v0.137.0-alpha.5`（2026-06-03 17:23 UTC）が公開。リリースノートは空のため、`rust-v0.136.0 stable` (2026-06-01) 以降の `main` ブランチコミットから主要なユーザー向け変更点を整理。安定版 `0.137.0` (2026-06-04) で同内容が確定。

### Skills 拡張機能（新規）

- **v1 Skills 拡張プロンプト注入**: ターン入力コンテキストからスキルカタログを per-turn 解決し、関連スキルの SKILL.md をプロンプトに注入する仕組み（拡張機能ベース）
- **拡張機能 turn-input contributors**: 拡張機能がターン入力に文脈を寄与できる汎用フレームワーク
- **Skills 拡張スキャフォールド** および **拡張機能の context-fragments クレート分離**

### Multi-Agent v2（MAv2、dogfood デフォルト）

- **MAv2 を dogfood デフォルトに設定**
- **`assign_task` を `followup_task` に改名**
- **`close_agent` の自己ターゲット指定を拒否**
- **`hide_spawn_agent_metadata` デフォルトを `true` に変更**: spawn_agent のメタデータ表示を既定で隠す
- **MAv2 runtime metadata**: 種類、永続化、per-thread 解決、selector override 対応
- **Codex turn events に workspace kind を伝搬**

### Goal 拡張

- **idle continuation**: ゴール継続時に idle ターンを注入（Plan-mode ゲート撤廃）
- **GoalApi 追加**
- **goal progress accounting のシリアライズ修正**
- **/goal edit の複数行ペースト修正**
- **goal steering プロンプトをテンプレート化**

### Remote control / app-server / Cloud config bundle

- **remote-control に client management RPCs 追加**（app-server）
- **remote-control ペアリング開始（pairing start）追加**
- **request_permissions に environmentId 追加**、environment 単位での grant key 化
- **app-server: 環境パス参照（environment path refs）追加**
- **app-server: 実験的 `persist_extended_history` bool flag を削除**（汎用化に統合）
- **Cloud config bundle**: 設定をクラウド管理 layer に移行する大規模リファクタ。requirements layer の合成、bundle transport types、サービスモジュール分割、EDU アカウントでも bundle 取得可能
- **runtime を cloud config bundle に切替**
- **app-server: websocket 無効時の startup prewarm をスキップ**

### TUI / コマンド改善

- **検索可能セレクションメニューでペースト許可**
- **TUI: 関数キー F1〜F24 をキーマップで使用可能に**
- **スラッシュポップアップ: フィルタ変更時に選択をリセット**
- **TUI: 中断したプロンプトの出力なし表示を復元**
- **reasoning-only ステータスサーフェスアイテムを追加**
- **TUI: フッターショートカットオーバーレイヒントの文言を明確化**
- **standalone web search 並列実行を有効化**
- **standalone 画像生成を Code Mode で公開**（host finalization md 経由）

### Sandbox / セキュリティ / 認証

- **暗黙の sandbox デフォルトを permission profile から導出**: ビルトイン権限プロファイルを raw policies から派生
- **MITM CA trust を子環境に伝達**（管理 CA 対応）
- **dead profile sandbox fallback を削除**
- **exec-server: バインドされたファイルシステムパスを canonicalize**
- **MAv2 connector レベル Guardian reviewer オーバーライド**
- **EDU アカウントが cloud config bundle を取得可能に**
- **Codex async main を sized stack で実行**: セッション起動・config rebuild のスタック圧迫を軽減

### Plugins / 補助

- **プラグイン skill の base name を検証**
- **インストール済みローカル/リモートのキュレートプラグインを重複排除**
- **リモートプラグインカタログをサジェストのためにキャッシュ**
- **プラグインリストの JSON 出力対応**
- **無効なプラグイン skills manifest フィールドのハンドリング**
- **macOS で codex アプリのパスにディープリンクを使用**

### コールド rollout 圧縮（パフォーマンス）

- **コールドローカル rollout を圧縮**: append 前に materialize し読み取り、並列圧縮、繰り返し走行のスロットル化
- **rollout 圧縮 counters / histograms 追加**
- **圧縮済み rollout の検索スニペット再利用**

### 修正

- **Vim の複数行ペースト** が `/goal edit` で機能しない問題
- **named thread タイトル**が reconciliation で上書きされる問題
- **Windows**: thread resume パス正規化、PDB staging、BuildBuddy Bazel wrapper 実行、setup helper の UAC マニフェスト復元
- **Linux exec-server / app-server**: SQLite intrinsics を Windows x64 で無効化、git CLI 経由の Cargo fetch
- **/diff の git enrichment ガード**
- **codex exec で auto-review approval policy を保持**

### 補足

- 0.137.0-alpha.4 と alpha.5 は同日リリース。alpha.4 〜 alpha.5 間の差分は MAv2 final touches（`close_agent` self-target 拒否、v1 skills 拡張プロンプト注入、ゴール進捗シリアライズ、複数行ペースト、git enrichment ガード等）と内部リファクタが中心
- スキル拡張機能・MAv2 のデフォルト化・cloud config bundle が 0.137.0 系の 3 大テーマ

---

## CLI 0.136.0 (2026-06-01)

- **セッションアーカイブ**: TUI で `/archive`、CLI で `codex archive` / `codex unarchive`。アーカイブ済みセッションは復元するまで resume / fork から保護
- **TUI Markdown 強化**:
  - **OSC 8 web リンク**: rich content で外部リンクをクリック可能に保持
  - **詰まった markdown テーブルを key/value レコード化**: リンクターゲットを保持しつつ可読性を確保
- **App-server 機能拡張**:
  - **thread resume に初回ターンページを含める**: 復帰直後にターン履歴が見える
  - **MCP server status のリッチ化**: `MCP server info` を server status の一部として公開
  - **`codex app-server --stdio` モード**: stdio 起動エイリアス追加
- **リモート実行強化**:
  - **`CODEX_API_KEY` による API キー登録**: 承認済み OpenAI ホスト向けに remote exec-server 登録を許可
  - **Remote-control websocket を短命サーバートークンへ移行**: 旧 ChatGPT access token を廃止し短命 server tokens を使用
- **Windows 改善**:
  - **`codex sandbox setup --elevated`（alpha）**: Windows 管理者向けに sandbox provisioning パスを追加
  - **Windows sandbox requirements の制約強化**: 許可される Windows サンドボックス実装の requirements サポート
- **Bedrock 改善**:
  - **API キー リージョンフォールバック**: 認証時に `AWS_REGION` / `AWS_DEFAULT_REGION` をフォールバック
  - **GPT モデル を default service tier に制限**: サポート外の Bedrock GPT service tier を広告・送信しない
  - **カタログ更新**: GPT-5.5 追加、サポート外 OSS モデルを除去
- **画像生成エクステンション（feature-gated, standalone）**: ネイティブ Codex image artifact completion パイプライン経由で動作
- **`experimental_request_user_input` 設定トグル追加**
- **セキュリティ修正**:
  - **`/diff` でリポジトリ提供 Git ヘルパー / フック実行を防止**
  - **PowerShell パーサ実行を非 Windows ホストで回避**
  - **exec-server websocket: Origin ヘッダ付きリクエストを拒否**（ブラウザ起点を排除）
  - **Sandbox: deny-read 強制を safe-command / approval-bypass 経路でも維持**
- **認証**:
  - **ChatGPT access token を 5 分の expiry 前に refresh**
  - **`refresh_token_reused` 400 を relogin-required として扱う**（汎用エラーに潰さず再ログインを促す）
- **修正**:
  - **Vim normal mode 編集の修正**: 既知の編集挙動不正を解消
  - **複数行 hook 出力を TUI で別行レンダリング**
  - **Resume 時のプロンプト履歴をセッショントランスクリプトから seed**
  - **fs/watch debounce のバッチング修正**（後続バッチが正しく debounce）
  - **standalone web search のアクティビティ表示・復元**
  - **Linux sandbox: 中断時のシェルクリーンアップを保持**
  - **Windows sandbox: ネットワーク拒否時にキャンセル**
- **内部 / 開発**:
  - **MCP 依存を `rmcp` 1.7.0 に更新**
  - **Python SDK ベータの配布パスを `pip install openai-codex` に統一**（クイックスタート / API ref / FAQ / 例を刷新、独立リリース可能化）
  - **Built-in tool schema の説明改善**（shell / Code Mode / MCP / image / goal / plan / multi-agent でデフォルト・オプショナル・境界・enum を明示）
  - **debug-client（stale app-server デバッグクライアント）削除**

---

## CLI 0.136.0-alpha.1 (2026-05-29, プレリリース)

- プレリリース版（GitHub Releases に prerelease タグで公開）。安定版 0.136.0 が 2026-06-01 公開されたため、本項は履歴目的で残置。
- 安定版の主な変更点は 0.136.0 (2026-06-01) 参照。

---

## CLI 0.135.0 (2026-05-28)

- **`codex doctor` 拡張診断**: 環境・Git・ターミナル・app-server・thread inventory のリッチな診断情報を出力（サポートケース用）
- **`/status` がリモート接続情報を表示**: TUI がリモートトランスポートで接続されている場合、接続詳細とサーバーバージョンを表示
- **Vim mode 強化**:
  - text-object 編集対応（vim text object bindings）
  - 単語末尾 / 行末挙動を改善
  - ターン中断 keybind を設定可能化
- **`/permissions` で named permission profile に対応**: プロファイル名指定・カスタムプロファイル表示
- **macOS / Linux で bundled patched zsh helper を発見・利用可能**: パッケージ済み Codex ビルドが対応ターゲットで採用
- **Python SDK に `Sandbox` プリセット API**: thread / turn API でフレンドリーな sandbox preset を公開
- **TUI 表示改善**:
  - Markdown テーブルのカラム配分とアプリスタイル描画
  - 複数行 markdown リストの可読性
  - macOS / Zellij で composer / 生出力の崩れを防止
- **修正**:
  - スラッシュコマンド補完が引数を取るコマンドのドラフトテキストを保持
  - 古い tmux / iTerm control-mode で Ctrl-C が機能しない問題
  - アプリメンションがアクセス不可・無効アプリを除外
  - resume フローが非対話 exec セッションを含め、idle cached thread の cwd override を尊重
- **内部**: メモリランタイム状態を専用 SQLite DB に移動、レスポンス再試行ロジック中央集約、レガシー config-profile consumer 廃止、Rust toolchain ピン更新（1.95.0）

---

## CLI 0.134.0 (2026-05-26)

- **ローカル会話履歴の全文検索**: 大文字小文字非依存のコンテンツマッチ＋結果プレビュー付きで rollout-backed なスレッド検索を提供
- **`--profile` がプライマリプロファイルセレクタに昇格**: CLI / TUI permissions / sandbox フロー全体で正式採用。legacy プロファイル設定は migration guidance 付きで拒否（v1 plumbing 撤去、`--profile` で `codex sandbox` も指定可能、`mcp` 配下でも guidance を表示）
- **MCP セットアップ強化**:
  - per-server environment targeting（`mcp servers` を明示的な環境にルーティング）
  - streamable HTTP MCP サーバーの OAuth options を `codex mcp add` で指定可能
- **Connector tool schemas の信頼性向上**: ローカル `$ref` / `$defs` 構造を保持しつつ、過大スキーマは公開前に best-effort で圧縮
- **`readOnlyHint` 付き MCP ツールの並列実行**: read-only と annotate された MCP ツール呼び出しを並行実行
- **Extension / Hook コンテキスト拡張**:
  - 拡張ツールに会話履歴を公開
  - subagent identity を hook input に追加
- **Goal の予算制限ターン steering**: budget-limited goal extension turns を steering
- **Plugin Hooks 機能フラグ撤去**: opt-in plumbing が完全撤去され default に
- **Workspace usage limit メッセージ**: credit / spend-cap 失敗時にワークスペース固有の usage-limit メッセージをレスポンスヘッダから表示
- **Bedrock Mantle GovCloud リージョン追加**
- **enterprise requirement gate 追加**
- **Windows / リモート信頼性**:
  - Windows TUI レンダリング崩れ修正（描画前に virtual terminal モードを復元）
  - Windows サンドボックスログを rolling files 化
  - 切断した exec-server websocket クライアントを新セッションで再接続
  - auth 復旧直後の remote control 即時リトライ
  - remote compaction v2 stream のリトライ
- **`auto-review` の permission profile override 修正**: runtime 設定同期時にアクティブな permission profile メタデータを保持
- **Node ベースツールの managed network proxy 環境変数尊重**
- **App-server API 拡張**:
  - `TurnStartedEvent` に `trace_id` を追加
  - `codex-api` に typed Images クライアント追加
  - app-server のオプショナル bool アノテーション修正
- **TUI `codex-tui.log` を opt-in 化**
- **CLI が host sandbox backend を自動推論**
- **プラグインスキルが plugin-level の共有アイコン資産を再利用可能に**
- **リリースパッケージング**:
  - macOS x64 zsh アーティファクト追加
  - V8 アーティファクトを使ったリリースビルド
  - DotSlash 実行可能ファイル取得の共通化
  - npm package 旧 artifact synthesis 廃止
- **ドキュメント**: README に curl/PowerShell インストーラ追記、開発者ドキュメントは `cargo test` より `just test` を優先、profile error メッセージに migration ドキュメントへのリンク

## CLI 0.133.0 (2026-05-21)

- **Goals がデフォルト有効化**: 専用ストレージにバックされ、アクティブターン横断で進捗を追跡。実験的フラグから卒業
- **`codex remote-control` がフォアグラウンドコマンド化**: ready 待機・マシンステータス報告を行う通常コマンドとして動作。明示的な daemon 風 `start` / `stop` サブコマンドは引き続き利用可能
- **Permission profiles の大幅強化**:
  - 一覧 API、継承（inheritance）対応
  - `requirements.toml` 経由の managed permission profile サポート
  - ランタイムでのアクティブプロファイル更新
  - Windows サンドボックスとのより強い統合（permission profile を elevated runner に渡す、profile-native elevated API 等）
- **プラグイン discovery の可視化強化**:
  - marketplace-aware な list 出力、インストール済みバージョン表示
  - discovery が考慮する marketplace ルート一覧表示
  - vertical remote plugin collection サポート
  - プラグイン MCP tool metadata / tool call items に plugin id を含める
- **拡張機能（extensions）が観測できるライフサイクルイベントを拡大**:
  - **SubagentStart / SubagentStop hook 追加**
  - **Compact SessionStart hook サポート**
  - ツール実行、ターンメタデータ（turn_id, truncation_policy 含む）の公開
  - 非同期 approval / turn item 処理 contributor 追加
- **MITM hook ランタイム enforcement**: MITM hook config モデルと named MITM permissions config を導入し、ランタイムに組み込み
- **`/btw` の side slash command alias 追加**
- **app-server API 拡張**: `thread/settings/update` API、`codex-app-server --version` フラグ、CUA requirements 用 locked computer use の docs / schema 拡張
- **`codex exec-server` に strict config モード追加**
- **デフォルトの安全側変更**: filesystem permission entry のデフォルトを `deny` 側に統一。承認無効時の read-only fallback を拒否
- **修正**: TUI の起動時カレントディレクトリ誤検出、plan-mode の Shift+Enter 等 modified Enter 誤送信、stale な background terminal poll events、raw code-mode exec 出力の保持、AGENTS.md 読み込みの信頼性向上（無効 UTF-8 警告等）、app-server 起動/シャットダウン競合、realtime v1 websocket 互換性
- **ビルド/配布**: Codex package archive パイプライン導入（installers, npm packages, DotSlash, SDK runtimes が共通レイアウトへ移行）。Linux Python runtime wheel の glibc tag を修正

## CLI 0.132.0 (2026-05-20)

- **Python SDK の認証一級化**: API キーログイン、ChatGPT ブラウザ/デバイスコードフロー、アカウント検査、ログアウト API を SDK 内蔵
- **Python turn API の使い勝手向上**: 入力に素の文字列を直接渡せる。handle-based runs は `TurnResult`（collected items、タイミング、usage data）を返却
- **`codex exec resume --output-schema` 対応**: resume 後の自動化でセッションコンテキストを維持しつつ構造化 JSON 出力を強制可能
- **TUI 起動高速化**: ターミナル capability 探査をバッチ化し、最初の対話フレーム表示までの待ち時間を短縮
- **Remote executor 登録に標準 Codex auth を使用可能**: 別の registry credential フロー不要に
- **App-server で画像詳細度の保持**: ローカル画像のオリジナル解像度をユーザー入力と image-producing tool を通じて維持
- **Goal 継続ループの停止条件追加**: usage limits や繰り返しブロッカーに当たった時点でループ継続を停止（トークン無駄消費の防止）。完了レスポンスの usage 表現も自然に
- **セッションピッカー改善**: リネームされたスレッドは `name (thread-id)` 形式で resume ヒントに表示。検索ボックスにペースト可能
- **マルチセッション TUI 信頼性向上**: 進行中の MCP 呼び出しが replay 中も active 表示維持、elicitation reply が要求元スレッドへ正しくルーティング
- **リモートセッション堅牢化**: websocket keepalive、diff パスを `/tmp/...` プレフィックスではなく repo 相対で表示
- **Windows インストール強化**: `codex doctor` が npm-managed install を正しく検出、MSVC リリースバイナリが別途 VC++ ランタイム DLL に依存しないように
- **TUI 仕上げ**: 終了時の即時シャットダウンフィードバック、非 OpenAI プロバイダで ChatGPT usage リンクを非表示、side-thread resume 後に Fast tier クリア状態が復活しないように
- **メモリ要約のバージョニング**: stored format が古い場合に再生成。長寿命メモリコンテキストをよりリーンに

## CLI 0.131.0 (2026-05-18)

- **`codex doctor` コマンド追加**: runtime, auth, terminal, network, config, ローカル状態を横断するサポート向け診断ツール
- **`codex remote-control` の daemon 化**: daemon ライフサイクル管理、ランタイム enable/disable API、ステータス読み取り、registry-backed 環境を追加
- **プラグインマーケットプレース CLI 追加**: `codex plugin` 配下にマーケットプレース操作コマンドが追加。バージョン対応の share、share checkout、共有ワークスペースの discoverability 区分も導入
- **プラグイン Hooks がデフォルト有効化**: 旧来の opt-in から default-enabled に変更
- **統一 `@` メンション**: ファイル / ディレクトリ / プラグイン / スキルを単一ピッカーで検索（app-server プラグインメタデータ駆動）
- **TUI 表示の刷新**:
  - サービスティアのスラッシュコマンドがデータ駆動に
  - ステータスラインに blended token count・権限・承認モードを表示
  - 有効ワークスペースルートを exec/summary 表示に追加
  - レスポンシブ Markdown テーブルレンダリング
- **Python SDK が `openai-codex` / `openai_codex` にリネーム**: ピン留め runtime-generated types、並行ターンルーティング、承認モード API、app-server 統合ハーネスを追加
- **`/goal edit` コマンド追加**: 既存ゴール内容を TUI から編集可能に
- **`--dangerously-bypass-hook-trust` CLI フラグ追加**: hook trust フローを意図的にバイパス（CI 等向け）
- **`--profile-v2` レイヤー化プロファイル設定**: 複数 TOML を重ねるプロファイル v2。旧 `[profiles]` 併用時は明示拒否
- **strict config parsing**: 設定スキーマ外フィールドの厳格チェック
- **Network proxy feature flag**: ネットワークプロキシ機能の段階的ロールアウト用フラグ
- **Windows hook command overrides**: Windows 上で hook コマンドをプラットフォーム別に差し替え可能
- **Multi-environment `apply_patch` 選択**: 複数環境に跨る apply_patch のターゲット指定
- **Windows サンドボックス強化**: deny-read parity、scoped write root SID、firewall policy が無効な場合の elevated setup 失敗
- **権限永続化の堅牢化**: escalation 中の managed deny-read 維持、workspace-roots と danger-full-access の正規化
- **SQLite/状態起動の安全化**: 破壊的バージョンバンプ廃止、state db オープン失敗時の fail-closed、復旧パス追加
- **`git` 周り改善**: 連結 worktree でルート repo hooks を使用、helper コマンドで repo hook/fsmonitor 設定を無視、login OAuth のローカルコールバック binding、再ログイン時の旧トークン失効
- **ambient terminal pets** (`tui.pets`): TUI にデコラティブなペットを表示（実験的）
- **削除・非推奨**:
  - `/collab` スラッシュコマンドを削除
  - 組み込み MCP を廃止（プラグイン経由で利用）
  - `experimental_use_freeform_apply_patch` / `windows_wsl_setup_acknowledged` / `tools.view_image` / `Feature::CodexGitCommit` 等の設定を削除
  - レガシー after-tool-use hooks を削除
  - Issue labeler を非推奨化
- **主要バグ修正**:
  - TUI: URL 周囲のテキスト wrap、ライトモード選択のコントラスト、tmux 内 Shift+Enter、`/review` MCP 起動表示、`/side` の Esc 抑止
  - exec-server: Windows での `taskkill` 出力抑制、transport timeout 延長
  - 設定: TUI keymap で `minus` を許容

## CLI 0.130.0 (2026-05-08)

- **`codex remote-control` コマンド追加**: ヘッドレス・リモート制御可能な app-server を起動するシンプルなエントリポイント
- **プラグイン共有・詳細表示の拡張**: プラグイン詳細にバンドル済み hooks を表示。プラグイン共有でリンクメタデータと discoverability コントロールを公開
- **App-server: 大規模スレッドのページング対応**: unloaded / summary / full ターン項目ビューで巨大スレッドを段階ロード
- **Bedrock auth が `aws login` プロファイル credentials を利用可能に**: AWS console-login credentials を直接使用
- **`view_image` がマルチ環境セッションで選択環境経由でファイルを解決**
- **重要バグ修正**:
  - ライブ app-server スレッドが再起動なしで設定変更を取り込むように
  - `apply_patch` の部分失敗（ファイル変更済みでも失敗）でターン差分が正確に保たれるように
  - `ThreadStore` 経由のスレッドサマリ・リネーム・resume・fork 経路改善（ローカル rollout パスがないスレッドを含む）
  - リモートコンパクション v2 ストリームで `response.processed` を発行、API キー compact リクエストでの `service_tier` 送信回避
  - Windows サンドボックスでサンドボックスユーザーがデスクトップランタイムバイナリキャッシュにアクセス可能に
  - `codex exec` 起動バナーから陳腐化した「research preview」文言を削除
- **OpenTelemetry 拡張**: トレースメタデータの設定可能化、レビュー/フィードバックアナリティクス強化
- **依存関係衛生**: GitHub Action の完全修飾ピン、Dependabot 7日クールダウン、`cargo-shear` 1.11.2 アップグレード

> 注: 0.126.0 / 0.127.0 / 0.130.0 はステーブル前段で多数の alpha が出たが、`-alpha` を含まないタグが付与されたのは 0.128.0 → 0.130.0 のジャンプで、stable ラインは 0.128.0 → 0.129.0 → 0.130.0 と進行している。

## CLI 0.129.0 (2026-05-07)

- **TUI コンポーザーの Vim モーダル編集対応**: `/vim` コマンドで Vim キーバインドを有効化
- **ワークフロー再開ピッカーを刷新**: より明確なバリデーションとセッション間の再開操作を改善
- **Raw scrollback モード**: 端末ネイティブスクロールバックを活用するレンダリングモード
- **ワークスペース対応の `/diff` コマンド**: 複数ワークスペースを跨いだ差分表示
- **ステータスラインがテーマ対応化**: PR/ブランチ変更サマリ表示のオプション追加
- **プラグイン管理拡張**: ワークスペース共有、アクセス制御、ソースフィルタ、ローカルパストラッキング、マーケットプレース操作を強化
- **実験的 Goals 機能**: 検出可能化、一時停止状態の永続化、再開セッション横断のバリデーション明確化
- **Linux サンドボックス強化**:
  - スタンドアロン `bwrap` フォールバックを Linux リリースに同梱
  - Bubblewrap vendoring を 0.11.2 に更新（上流のセキュリティ変更を取り込み）
  - 古い `bwrap` バージョンと symlink 保護パスでの信頼性向上
- **その他バグ修正**: tmux 互換 `/copy`、Alt+Enter 挙動修正、Windows タイピングレイテンシ低減

## CLI 0.128.0 (2026-04-30)

- **`/goal` 永続化ワークフロー導入**: app-server API・モデルツール・ランタイム継続・TUI コントロール（create / pause / resume / clear）を備えた目標駆動ワークフロー
- **`codex update` コマンド追加**: CLI 自身を最新版にアップグレード
- **TUI キーマップを設定可能に**: ユーザー定義のキーマップ対応
- **プランモードのナッジ強化**: ユーザーへの誘導表示改善
- **Action-required ターミナルタイトル**: 承認待ち等の状態をターミナルタイトルに反映
- **アクティブターン中の `/statusline` / `/title` 編集**: ターン進行中でも変更可能
- **権限プロファイル拡張**: ビルトインデフォルト・サンドボックス CLI プロファイル選択・cwd 制御・アクティブプロファイルメタデータをクライアントに公開
- **プラグインワークフロー強化**: マーケットプレースインストール、リモートバンドルキャッシュ、リモートアンインストール、プラグインバンドル hooks、hook 有効化状態、外部エージェント設定インポート
- **外部エージェントセッションインポート**: バックグラウンドインポートとインポート済みセッションタイトル処理
- **MultiAgentV2 設定の明示化**: スレッド上限、待機時間制御、root/subagent ヒント、v2 固有の depth 処理
- 主要バグ修正:
  - resume / interruption 関連（stale interrupt ハング、永続化プロバイダー復元、巨大リモート resume レスポンス、フィルター済み resume 一覧の遅延）
  - TUI 安定性（リサイズリフロー、Markdown リスト間隔、スラッシュコマンドポップアップレイアウト、シェルモード Esc）
  - Managed network 強化（deferred denials、proxy bypass デフォルト、IPv6 ホスト一致、`git -C` 承認）
  - Windows サンドボックス / PTY エッジケース（pseudoconsole 起動、elevated runner、コアシェル環境継承、名前付きパイプ検証）
  - Bedrock の `apply_patch` / GPT-5.4 reasoning level / GPT-5.4 エンドポイント・モデルメタデータ
  - MCP / プラグイン（stdio サーバークリーンアップ、プラグイン MCP 承認永続化、カスタム MCP メタデータ分離）
- ドキュメント更新: バンドル OpenAI Docs スキルが GPT-5.5 / `gpt-image-2` 対応、アップグレードガイダンス明確化

> 注: 0.126.0 / 0.127.0 はステーブルとしてリリースされず（alpha のみ）、0.125.0 → 0.128.0 にバージョンスキップ。

## CLI 0.125.0 (2026-04-24)

- **App-server 統合の拡張**: Unix socket トランスポート対応、ページネーション対応の resume/fork、固定環境（sticky environments）、リモートスレッド設定/ストア機能を追加
- **権限プロファイルの永続化**: TUI セッション・ユーザーターン・MCP サンドボックス状態・シェルエスカレーション・app-server API を横断して `permission profiles` が保持される
- **リモートプラグインのインストール / マーケットプレースアップグレード**: ローカル外のプラグインを直接インストール・更新可能
- **モデル検出強化**: AWS / Bedrock アカウント状態を含むモデルカタログ検出
- **`codex exec --json` に reasoning-token 報告追加**: プログラマティック利用者向けに reasoning-token の使用量が出力に含まれる
- **ロールアウトトレーシング**: ツール、コードモード、セッション、マルチエージェント関係を記録するデバッグリデューサー機能
- App-server: 明示的に信頼されていないプロジェクト設定の自動永続化を回避
- **設定スキーマ**: MultiAgentV2 のスレッド制限競合検出、相対エージェント設定パスの解決、MCP bearer-token の非対応フィールド隠蔽、`js_repl` 無効 MIME 型の拒否
- TUI: `/review` 中断と終了時にインターフェースが固まる問題を修正
- Exec-server: プロセス終了後のバッファ出力保持、ストリーム完全クローズ待機を修正
- WebSocket: ターンとツール出力通知バースト時の切断問題を軽減
- Windows サンドボックス: 複数 CLI バージョンと設定ディレクトリの互換性向上、PowerShell 表示ウィンドウの非表示化

## CLI 0.124.0 (2026-04-23)

- **TUI 推論コントロールのクイック操作**: `Alt+,` で推論レベル下げ、`Alt+.` で上げ
- **app-server が複数環境を管理**: ターンごとに環境/作業ディレクトリを選択可能
- **Amazon Bedrock ファーストクラス対応**: OpenAI 互換プロバイダーとして AWS SigV4 署名込みで組み込み
- **リモートプラグインマーケットプレース**: 直接一覧・読み取り可能、より大きなページサイズ対応
- **Hooks が正式化（stable）**: `config.toml` にインライン設定可能、managed `requirements.toml` で管理
- **Fast サービスティアがデフォルト**: 対象 ChatGPT プランでは明示オプトアウトしない限り Fast を利用
- Cloudflare Cookie が承認済み ChatGPT ホスト間で保持
- リモート app-server の websocket イベント排出信頼性向上
- `/permissions` 変更時の permission モードドリフト修正
- `wait_agent` がメールボックスに作業がキューされている際に即返却
- ローカル stdio MCP 起動で相対コマンドが動作
- 管理対象 config エッジケースでの起動失敗削減

## CLI 0.123.0 (2026-04-23)

- **Amazon Bedrock プロバイダー対応**: モデルプロバイダーとして Bedrock が利用可能に
- **`/mcp verbose` 診断**: MCP 接続状態とツール一覧の詳細出力でトラブルシュート容易化
- **バックグラウンドエージェント Realtime ハンドオフ強化**: 進捗転送とセッション復帰が改善
- `/copy` がロールバック後も正常動作
- VS Code WSL ターミナルでの Unicode 入力修正

## CLI 0.122.0 (2026-04-20)

- **スタンドアロンインストール改善**: Windows/Intel Mac で `codex app` が Desktop を正しく開く/インストール
- **`/side` コマンド追加**: TUI サイド会話で作業中でもクイック質問可能。キュー入力はスラッシュコマンド・シェルプロンプトに対応
- **プランモード強化**: フレッシュコンテキストで実装開始可能。継続判断前にコンテキスト使用量を表示
- **プラグインワークフロー刷新**: タブブラウジング、インラインの有効/無効トグル、マーケットプレース削除、リモート・クロスリポジトリ・ローカルマーケットプレースソース対応
- **ファイルシステム権限拡張**: deny-read グロブポリシー、管理対象 deny-read 要件、プラットフォームサンドボックス強制、ユーザー設定をバイパスする隔離 `codex exec` 実行
- ツール検出・画像生成がデフォルト有効、MCP と `js_repl` 出力向けの original-detail メタデータ対応
- App-server 承認と MCP elicitation が別クライアント解決時に TUI から消える（stale プロンプト防止）
- リモートコントロール起動が ChatGPT 認証欠如に耐性、MCP 起動キャンセルが app-server セッション経由で動作
- resume/fork された app-server スレッドがトークン使用量を即時リプレイ
- **セキュリティ**: logout が管理対象 ChatGPT トークンを取り消し、プロジェクトフックは信頼済みワークスペースを要求
- sandboxed `apply_patch` が split filesystem ポリシー下で正常動作
- `SECURITY.md` にセキュリティ境界リファレンス追加（サンドボックス、承認、ネットワーク制御）

## CLI 0.121.0 (2026-04-15)

- **マーケットプレースインストール**: GitHub、git URL、ローカルディレクトリからインストール可能に
- TUI 履歴改善: `Ctrl+R` で逆方向検索
- メモリモード制御と削除エンドポイント追加
- MCP Apps のツールコール対応と並列コール対応
- Realtime API 拡張（output modality、transcript events）
- bubblewrap 対応のセキュア devcontainer プロファイル
- macOS sandbox/proxy、Windows パスマッチング、レート制限、Guardian タイムアウトの修正

## CLI 0.120.0 (2026-04-11)

- Realtime V2 のバックグラウンドエージェント進捗ストリーミング
- TUI でのフック実行可視化改善
- MCP `outputSchema` 対応（構造化ツール結果）
- `/clear` セッション向け SessionStart フック区別
- Windows elevated サンドボックスの split policy 処理、symlink writable root、TLS websocket、ツール検索順序、live stop-hook、MCP クリーンアップの修正

## CLI 0.119.0 (2026-04-10)

- **Realtime 音声セッションが v2 WebRTC デフォルト**（transport 設定可）
- MCP Apps のリソース読み取り、ツールコールメタデータ、カスタムサーバーツール検索
- Remote workflow: egress websocket、remote `--cd` 転送、ランタイムリモートコントロール
- TUI `Ctrl+O` で最新エージェント応答をコピー
- `/resume` で ID・名前によるセッションジャンプ
- TUI 起動高速化（async レート制限取得）、resume ピッカー安定化、composer 挙動改善、MCP ノイズ削減

## CLI 0.118.0 (2026-03-31)

- Windows サンドボックスがプロキシ限定ネットワーキング対応（OSレベルのegressルール）
- アプリサーバークライアントがChatGPTデバイスコードフローでサインイン可能に
- `codex exec` がプロンプト+stdin ワークフローに対応
- カスタムモデルプロバイダーが動的ベアラートークン取得に対応

## CLI 0.117.0 (2026-03-26)

- プラグインをファーストクラスワークフローに昇格
- サブエージェントがパスベースアドレスに対応
- ターミナルタイトルピッカー機能
- アプリサーバーのシェルコマンド・ファイルシステム監視機能強化
- 推論サマリー重複、ChatGPTログイン、ターミナル状態復元、サンドボックス信頼性のバグ修正

## Plugin Support Released (2026-03-25)

- プラグインをインストール可能なバンドル（skills + アプリ統合 + MCP設定）として導入
- マニフェストファイル + オプションディレクトリ構造
- ユーザー/リポジトリ単位のインストール対応（キュレーション済みリスト + ローカル開発）

## CLI 0.116.0 (2026-03-19)

- アプリサーバーTUIでChatGPTデバイスコードサインイン対応
- プラグインセットアップの改善（インストールプロンプト、同期機能）
- `userpromptsubmit` hook追加（実行前のプロンプトインターセプト）
- リアルタイムセッションが直近スレッドコンテキストで開始

## アプリ 26.323 (2026-03-24)

- 過去スレッドの検索機能（サイドバーショートカット）
- ローカルプロジェクトスレッドのワンクリックアーカイブ
- アプリとVS Code拡張間の設定同期

## アプリ 26.318 (2026-03-19)

- Skillsが `@` メニューに表示（他のメンションと並列）
- `Cmd/Ctrl+F` 検索が選択テキストから開始

## アプリ 26.317 (2026-03-17)

- **GPT-5.4 mini 利用可能** — 軽量コーディングタスク向け高速モデル
- GPT-5.4の2倍速、利用量上限の30%で動作
- 会話フォーキング（最新ターンだけでなく過去のメッセージから分岐）
- スラッシュコマンドでモデル・推論レベル切り替え

## アプリ 26.316 (2026-03-16)

- 戻る/進むナビゲーションボタン
- スレッドメニューからファイルエクスプローラショートカット

## CLI 0.115.0 (2026-03-16)

- フル解像度画像検査（`view_image`, `codex.emitImage()`）
- リアルタイムWebSocket転写モード（v2ハンドオフ対応）
- ファイルシステムRPC（Python SDK連携）
- Smart Approvals（ガーディアンサブエージェントルーティング）

## アプリ 26.312 (2026-03-12)

- カスタムテーマシステム（色・フォントカスタマイズ）
- オートメーション刷新（ローカル/worktree実行オプション）

## アプリ 26.311 (2026-03-11)

- 統合ターミナル読み取り機能（開発サーバーのステータス確認）

## CLI 0.114.0 (2026-03-11)

- 実験的コードモード（分離ワークフロー）
- **Hooksエンジン**（SessionStart, Stopイベント）
- WebSocketヘルスチェックエンドポイント
