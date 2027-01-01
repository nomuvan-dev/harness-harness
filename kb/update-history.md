# harness-harness 更新履歴

## 2027-01-02 — 巡回の自己評価

### 機能したもの

- **2026-12-29 が「原理的に検査できない行型」として残し、2027-01-01 が実装した盲点が、2回連続で誤りを産出した。** 今回の5件はすべて `selfcheck` の「照合されないまま落ちる否定行 37 件」から出ている。**この行型は機械では判定できないと分かっているので、出力が「37 件ある」としか言わない。** それでも機能したのは、**一覧が毎回目の前に出ること自体が、数件ずつ潰す動機になった**から。**判定できない問題でも、列挙しておくことに意味がある**という例
- **「0 件を見たら自分を疑う」が、まったく新しい原因で発火した。** `grep --include=*.md` を6語ぶん回して**6件とも空**が返ったとき、内容ではなく**実行系**を疑って引き直した（zsh が未クォートの `*.md` を展開できず失敗していた。`grep` は1件も走っていなかった）。過去3回の偽 0 の原因は**ファイル名の推測ミス / ページの役割の推測ミス / ugrep の除外**で、**シェルのグロブ展開は4つ目の原因**。**「6語とも 0 はおかしい」という件数の違和感だけが手がかりだった**
- **`selftest` PASS と `recent` の `GONE` 0 件**。前回の `cell_negates` 回帰ケースは今回も保持されている
- **未突合在庫が7回連続で誤り・欠落を産出**（今回は `srt` ランタイムが specs に1文字も無かったこと）

### 機能しなかったもの — **`HTML?` バケットを 16 件中 1 件しか開かなかった**

**最大の反省**: `noise` は changed 21 件を「実質変更 2 / 整形ノイズ 3 / **HTML churn 16**」に分類し、**`HTML?` は「`.md` 版の本文か API の中身で判定せよ」と明示的に指示する設計**になっている（2026-12-31 に「実変更も現れる経路だから自動でノイズ扱いにしてはならない」としてわざわざ分けたバケット）。**今回その 16 件のうち、実際に中身を比べたのは `api.github.com/.../releases` の1件だけである。**

残り 15 件（`github.com/anthropics/skills`、`skills.sh/`、`claude.com/plugins`、`agentskills.io/` とその配下5ページ等）は **Phase 3.5 のスキップ判定（`last_patrol` が7日以内）を理由に開かなかった**。スキップ判定自体は規則どおりで、**Phase 3.5 の対象サイトと `HTML?` の中身がほぼ一致しているので、結果的に大きな取りこぼしではない可能性が高い。**

**問題は、そう判断した形跡が自分の中にないこと**である。**「Phase 3.5 はスキップ」と決めた時点で、`noise` が明示的に出した指示を読まなくなった。** `agentskills.io/skill-creation/*` の5ページは**未突合 45 件の中にも入っている**のだから、Phase 3.5 のスキップとは独立に開く理由があった。

**これはこのスキルが何度も記録してきた「記録した時点で解決したことにした」の変種で、対象が*自分が作った正当なスキップ規則*である。** 2026-12-30 は「機構の不備を疑う習慣それ自体が、怠慢の言い訳として機能しうる」と書いた。**今回は「正当なスキップ規則が、別の機構の指示を読まない口実として機能した」。** 規則が正しいこととそれが他の手順を免除することは別である。

**次回の歯止め**: **`HTML?` に入った URL は、Phase 3.5 をスキップする回でも「未突合かどうか」だけは必ず確認する。** 未突合なら Phase 3.5 とは別に開く。

### もう1つ — 「5 件消化」の内実を正直に書いておく

未突合は 50 → 45 の**正味 5 件減**で、2026-12-24 に定めた数値ルール（立てたフラグの数ではなく正味の減りで測る）は満たしている。**ただし 5 件のうち 2 件（`security.md` / `share-sessions.md`）は、何も収載せず「ハーネス設計に効かない」という判断を書いて閉じたもの**である。これは 2026-12-17 に確立した TODO の閉じ方として正当だが、**「5 件消化」という数字だけを見ると、5 ページ分の実質があったように読める。**

**実質があったのは 3 件**（`sandbox-environments` / `sandbox-troubleshooting` / `approvals-setup`）。**次回以降、消化件数を報告するときは「収載あり / 判断して閉じた」の内訳を分けて書くこと。**

### 今回の誤り5件が見つかった経路について

**5件とも `selfcheck` 経由で、未突合在庫の消化からは1件も出ていない。** そして**そのうち最も重いもの（MCP の時間制限3層とアイドル既定値の誤り）は、`specs/claude/mcp.md` という `reconciled: true` かつ今回 `unchanged` だったページに書かれている事実だった。**

**2026-12-27 の「`reconciled: true` は正しさの保証書ではない」が、4 回目も成立した。** 今回それを捕まえたのは、`mapping/` の「Claude にツール個別タイムアウトなし」という断定を疑って**公式本文を引き直した**からで、**未突合の消化をいくら進めてもこの行には辿り着かなかった。** 2026-12-27 に書いた「誤りを見つける主経路は断定行検査であって未突合の消化ではない」は、**今回の比率（5 対 0）で改めて裏付けられた。**

## 2027-01-02 — 公式ドキュメント巡回

### 検出した変更

- **Claude Code: 新リリースなし**（v2.1.358 / 2026-12-24 のまま）。追跡 239 URL 中ハッシュが動いたのは 21 件で、**16 件が HTML / API ホストの churn、3 件が画像 CDN のビルドハッシュのみ、実変更は `.md` 2 件**
- **Codex CLI: 安定版 0.180.0 のまま**。プレリリースも 0.181.0-alpha.34 で進捗なし。**`.md` の実変更は 8 回連続のゼロ**
- 索引 449 件に増減なし。未追跡 236 件は `excluded` 差引後 0 件（吸収内訳を確認し、設計中核ページの飲み込みなし）
- **Phase 3.5（スキルエコシステム巡回）はスキップ**（`kb/skills/_index.md` の `last_patrol` が 2026-12-27 で7日以内）

### 今回の実変更（公式 2 件）

- **`server-managed-settings.md`**: claude.ai の managed settings エディタの「スキーマエラー」節が全面改稿。保存ボタンのラベルが **`Update with errors` / `Add with errors` → `Save with errors` 1本**に、判断条件が明文化
- **`errors.md`**: `Errors detected in schema.` のエラー行が一覧に追加（上記への誘導）

### 未突合在庫の消化（50 → 45 件）で見つかった specs の欠落

- **スタンドアロンサンドボックスランタイム `srt` が specs に1文字も無かった**（`sandbox-environments.md`）。無設定時に**止まらず起動する**非対称、Linux / WSL2 の必須 deny リストが**セッション後に作られたものを一切カバーしない**ことを収載
- **サンドボックス未起動の検出2合図**（`/sandbox` が Dependencies タブのみ / `/status` の `Sandbox not running`）と `sandbox.failIfUnavailable` の位置づけ、Linux / WSL2 の**消え残る 0 バイトマスクファイル**を収載
- **MCP ツール呼び出しの時間制限が3層ある**のに specs は1層しか持っておらず、**そのアイドル既定値が誤っていた**（「5分」一律 → stdio 30 分 / HTTP 系 5 分）。`MCP_TOOL_TIMEOUT` は未収載だった
- **Claude Approvals を切る順番**（GitHub App を先に止めると必須チェックが残ってマージをブロックする）、分類器の `budget` キー、`Claude Code Review` 行が上限なしで始まりうること

### 断定行検査で訂正した誤り（5 件。**反証はすべて自リポジトリ内で取れた**）

| 箇所 | 誤り | 実際 |
|:--|:--|:--|
| `mapping/codex-to-claude.md` ＋ `specs/codex/mcp.md` | `enabled_tools` / `disabled_tools` に「対応なし。Claude はサーバー単位の有効/無効のみ」 | `permissions.deny` / `ask` の `mcp__<server>__<tool>` ルール等でツール単位に絞れる（**口が違うだけ**） |
| `mapping/codex-to-claude.md` ＋ `specs/codex/mcp.md` | `tool_timeout_sec` に「対応なし。Claude は設定なし（固定タイムアウト）」 | 3層あり粒度も同じ。**直接対応**（既定値だけ 60 秒 vs 約 28 時間と桁違い） |
| `mapping/codex-to-claude.md` | `/apps` に「Claude にアプリ/コネクタ概念なし」 | claude.ai コネクタがあり `/mcp` が管理する（`specs/claude/mcp.md` に 10 箇所以上） |
| `mapping/codex-to-claude.md` | `/sandbox-add-read-dir` に「Claude に動的サンドボックスディレクトリ追加なし」 | `/add-dir` があり、**追加先はサンドボックス既定の書き込み可能パスに含まれる** |
| `mapping/codex-to-claude.md` | `/ps` の代替を `/agents` としていた | 実行中の一覧・停止は **`/tasks`**（`/agents` は定義の管理） |

### 更新ファイル

- `specs/claude/configuration.md` — managed settings エディタのスキーマエラー節、`srt` ランタイム節、サンドボックス未起動の検出節、`MCP_TOOL_TIMEOUT` 収載と `CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT` の既定値訂正
- `specs/claude/mcp.md` — 「MCP ツール呼び出しの時間制限」節を新設、v2.1.187 の記述を訂正
- `specs/claude/skills-and-commands.md` — Claude Approvals の無効化手順と費用上限
- `specs/codex/mcp.md` — Claude 比較表のツールフィルタリング / タイムアウト行を訂正
- `mapping/codex-to-claude.md` — 上表の5件
- `specs/claude/changelog.md` / `specs/codex/changelog.md` — 巡回要約

### 次回以降の TODO

- **未突合 45 件**。残るうち設計に効きそうなのは `agents.md` / `common-workflows.md` / `plugins/*`（7 ページ）/ `agent-sdk/*`（6 ページ）/ `analytics.md` / `costs.md` / `pr-steward-security.md`。**`agentskills.io/skill-creation/*`（5 ページ）は Phase 3.5 と合わせて消化する**
- **`selfcheck` の「照合されないまま落ちる否定行」は 37 件のうち5件を今回消化した（残り 32 件）。** この行型は機械では判定できないので、毎回数件ずつ反対側 specs を読んで潰す
- **`claims` の走査対象は `mapping/*.md` のみ**という射程の狭さは未解決（2027-01-01 の申し送り）。今回は `grep -rn` を `specs/ mapping/ docs/ .claude/skills/ templates/ .codex/` に回して補ったが、**生成側スキル（`create-harness` / `sync-harness` / `switch-harness`）専用の検査を足すかどうかは持ち越し**

## 2027-01-01 — 巡回の自己評価

### 機能したもの

- **「回帰ケースは live データではなく合成行で判定関数を試す」（2026-12-25）が、通算最大の成果を出した。** `cell_negates()` の合成行を書いた**その瞬間に MISS が出て**、7回分死んでいた `NEGATION_RE` のバックスペース混入が露見した。**live データに対する件数チェックでは絶対に見つからなかった**（「疑い 5 件」というそれらしい値を返し続けていたので）。**判定器を足すときに合成行の回帰ケースを必ず置く、という規約の価値がこれで確定した**
- **「0% / 100% に振り切れたら自分の判定コードを読む」の派生が機能した。** `selftest` の新規ケースが2件 MISS を出したとき、**期待値を緩めず原因を2つに切り分けた**（片方は正規表現の制御文字、片方は分類の設計不足）。**「回帰ケースが落ちたら期待値を直す」という最も安易な逃げ道を取らなかった**ことが、本体のバグ発見につながった
- **2026-12-29 が「次回の宿題」として明示的に残した構造的盲点を、実際に実装して消化した。** しかも**実装した直後に誤り4件を産出**した。**宿題を散文で残すのではなく「この行型は原理的に検査できない」と射程の言葉で書いてあったため、実装すべきものが一意に決まった**
- **未突合在庫の消化が6回連続で誤りを産出**（今回は `config-sample.md` から `ignore_default_excludes` ほか）

### 機能しなかったもの — **「片方は正しかった」が検算を止めた**

**最大の反省**: 2026-12-29 は、`claims` が裸の「なし」を取りこぼした事実を正しく突き止めたうえで、**「`selfcheck` 側の `NEGATION_RE` には最初から裸の「なし」が入っていた」と書き、「2つの判定器が否定の語彙について食い違っていた」と結論した。** この診断は**半分しか正しくなかった**——実際は**両方が同じ盲点を持っていた**。

**なぜ検算しなかったか**: 「弱いほうが主経路だった」という筋書きが**きれいに閉じてしまった**。**弱い側（`claims`）を直せば解決する**という構図が得られた時点で、**強いはずの側（`selfcheck`）を実際に動かして確かめる動機が消えた。** `selfcheck` のパターンは**ソースを読めば裸の「なし」が入っているように見える**ので、目視で「確認した」つもりになれた。

**これは 2026-12-30 の反省（「機構の不備」という筋書きが怠慢の言い訳として機能しうる）の鏡像**である。あちらは**機構を疑いすぎて自分の怠慢を見逃しかけた**。今回は**機構の一方を信頼しすぎて、そちらのバグを7回見逃した**。**共通するのは「最初に思い浮かんだ筋書きで調査を打ち切ったこと」。**

**今回スキルに書いた歯止め**: 判定器を直したら**その正規表現の `pattern` を `repr()` で見る**こと（見た目のソースを信じない）。`\x08` の非混入は `selftest` の `assert` で表明済み。

### もう1つの反省 — 機構の射程が訂正の射程より狭いことに、2回続けて気づかなかった

2026-12-31 の自己評価は「`claims` を回すべき場面で `grep` を使った」と反省し、**次回は `claims` の実行を強制する形を検討せよ**と申し送った。今回その指示に従って `claims` を3主題ぶん回し、出力を作業ログに残した（指示自体は守れた）。

**しかし `claims` を回しても、前回の訂正漏れ4箇所は見つからなかった**——**`claims` は `mapping/*.md` しか走査しない**からである。しかも漏れていたのは **`create-harness` / `sync-harness` というハーネスを生成する側のスキル**で、**新規ハーネスを作るたびに沈黙する権限昇格を再生産する指示**だった。**訂正漏れとしては最も影響範囲が広い場所**に残っていた。

**前回の反省が「どの道具を使うか」に閉じていて、「その道具が何を見るか」に及んでいなかった。** 機構を1つ持つと、その射程の外が見えなくなる。

### 正直に残した積み残し

- **`selfcheck` の未照合 37 件（`SAME-SIDE?` / `KEY?`）は今回4件しか調べていない。** 残りは「どちらの specs にも識別子が無い」等で優先度を下げたが、**今回の4件が全部誤りだったことを踏まえると、在庫として扱うべき**
- **未突合 50 件**（正味 −1 にとどまった。`config-sample.md` の 1,364 行は今回ほぼ全体を機械的に走査したが、Codex 側の設定・環境まわりの一次情報は依然 26 件残る）
- **`claims` の走査対象を広げるか、生成側スキル専用の検査を足すか**は、検討すると書いただけで実装していない。**「記録した時点で解決したことにした」の再発になりうる**ので、次回の Phase 0 で必ず着手すること

---


## 2027-01-01 — 巡回: `selfcheck` の「なし」判定がリテラルのバックスペースで7回分死んでいた／その修理が即座に誤り4件を産出

### 回の規模

追跡 239 URL のうちハッシュが動いたのは **12 件**。**その 12 件すべてが HTML / API ホストの churn**（`noise` が `HTML?` に分類。中身を直接比較してノイズと確定）。**`.md` の実変更は 0 件**（`llms.txt` も3ソースとも同一、索引 449 件に増減なし）。

- **Claude Code**: 新リリースなし（v2.1.358 のまま）。`.md` 実変更ゼロ
- **Codex**: 安定版 0.180.0 のまま。プレリリースも `alpha.34` で進捗なし。タグ一覧も完全一致。**`.md` 実変更は7回連続でゼロ**

未突合は **51 → 50**（正味 −1。`config-reference.md` と `codex-manual.md` は既に `true` だったため、実際に読んだ3ページのうち新たに落ちたのは `config-sample.md` の1件）。新規追加は**ゼロ**（規則10を満たす）。Phase 3.5 は `last_patrol: 2026-12-27` が5日以内のためスキップ。

### Phase 0: 検算 — PASS（8機構すべて）

### Phase 0.5: 前回収載 27 行の再読 — `GONE` 0 件 / `KEY?` 4 件

`KEY?` の4件はいずれも**節見出し**（「2.3 プロファイルによる使い分け」等）で、実質の主張は隣接する `OK` 行が担保していた。前回の最重要事実（`[profiles.*]` の廃止）は `configuration.md:619` / `:631` で健在。

### この回の最大の発見 — **判定器の正規表現に、表示されない制御文字が埋まっていた**

`selfcheck` の `NEGATION_RE` は、ソース上は `r"対応なし|相当なし|機能なし|なし|不可|存在しない"` に見える。**実際のパターンは `なし\x08` で、`\b`（単語境界）のつもりで書かれたものがリテラルのバックスペース文字として埋まっていた。** その結果、**裸の「なし」セルは一度も一致したことがなく**、`selfcheck` は 2026-12-25 の導入から 2027-01-01 まで**7回の巡回にわたって半分死んだまま動いていた**。

**なぜ7回も気づかなかったか**: バックスペースは `grep` / `sed` / エディタの表示に現れない。**目視では発見不可能**で、`selftest` も「現在の疑い 5 件」という*それらしい件数*を返し続けていた（2026-12-31 が「それらしい件数が返ったときが最も危ない」と書いたことの、文字どおりの再現）。発見できたのは、**`cell_negates()` を合成行で試す回帰ケースを書いた瞬間に MISS が出た**から——**2026-12-25 に確立した「回帰ケースは live データではなく合成行で判定関数を試す」が、ここで効いた**。

**さらに重いのは、2026-12-29 の診断が誤りだったと判明したこと**: その回は「`claims` は裸の『なし』を知らなかったが、**`selfcheck` 側の `NEGATION_RE` には最初から裸の「なし」が入っていた**」と記録し、**2つの判定器が食い違っていたと結論した**。実際は**両方とも同じ盲点を持っていた**。**「片方は正しかった」という安心が、正しいはずの側を検算する動機を消した。** 対策として否定語彙を `cell_negates()` に一本化し、`NEGATION_COMPOUND_RE` に `\x08` が混入していないことを `selftest` で表明（`assert`）するようにした。

### 2026-12-29 の宿題（selfcheck の構造的盲点）を実装し、即座に誤り4件が出た

2026-12-29 は「**主題セルの識別子が A 側のキーなのに、否定しているのは B 側の能力**だと、照合キーがそもそも主題セルになく、この行型は原理的に検査できない」と書いて次回に残していた。今回これを実装した。

- **`KEY?`** — 主題セルに照合キーが無い（日本語の概念語だけ）
- **`SAME-SIDE?`** — 主題セルの識別子が**自分側**のキーで、反対側 specs には無い

従来 `negated_ident` はこれらに `None` を返して**黙って落としていた**。可視化したところ **40 件**が挙がり、**そのうち4件が誤りだった**。**4件とも反証は自リポジトリの `specs/` 内にあり、外部取得は一切不要だった**（2026-12-20 の「Web 検索は Claude 側になし」と同じ構図の、通算7例目）。

| 誤り | 実際 | 反証の在処 |
|:--|:--|:--|
| 「シェル環境ポリシーは Claude にはなし → Codex 固有」（2ファイル） | `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` と `sandbox.credentials.envVars` がある | `specs/claude/configuration.md:843` ほか |
| 「OpenTelemetry 監視は Claude にはなし → Codex 固有」 | `OTEL_*` が 12 キー以上 ＋ `otelHeadersHelper` | `specs/claude/configuration.md` |
| 「Codex Cloud は Claude にはなし」 | クラウドセッション／クラウド環境がある（**制約の形が違うだけ**） | `specs/claude/` 8 ファイル |
| 「Claude にガーディアンレビュアー概念なし」＋ **キー名 `smart_approvals` が死んでいた** | Auto Mode のサーバーサイド分類器（`soft_deny` / `hard_deny`）。現行キーは `features.guardian_approval` | `specs/claude/configuration.md:244` ほか／**同じ mapping の `claude-to-codex.md:91` が「分類器のポリシーは Anthropic 側」と自分で認めており、2ファイル間で自己矛盾していた** |

### Phase 2: 収載した新事実（すべて Codex 側）

1. **【既定が素通し】`ignore_default_excludes` の既定は `true`** ＝ `KEY` / `SECRET` / `TOKEN` を名前に含む変数を**自動除去しない**（`false` にして初めて働く二重否定の命名）。`inherit` の既定も `all`。**何も書かなければ API キー類はシェルコマンドから読める。** 公式3箇所が同じ向きを明記。適用順は 自動除外 → `exclude` → `set` → `include` allowlist で、**`set` は除外の後に走るため除外済みの変数を復活させうる**
2. **旧 `exclude` / `include_only` 配列と現行 `[shell_environment_policy.filters]` を同一レイヤで併記してはならない**（旧配列自体は既存設定向けに引き続きサポート＝**移行必須ではなく併記禁止**）。**`specs` §4.3 は旧配列だけを現役の記法として例示していた**——2026-12-31 の `[profiles]` と同じ「正しい注記と古い例示の同居」の再発
3. **`workspace-write` は既定で `/tmp` と `$TMPDIR` に書ける**（`exclude_slash_tmp` / `exclude_tmpdir_env_var` とも既定 `false`）。`writable_roots` も収載
4. **MCP / アプリのツール承認は4層＋ヒント制御**: `default_tools_approval_mode`（`auto` / `prompt` / `writes` / `approve`）を全体既定→アプリ／サーバー単位→ツール単位で上書き。**`writes` は「read-only と宣言されていないツールだけ尋ねる」ので `readOnlyHint` の正しさに安全性が依存する**。`destructive_enabled` / `open_world_enabled` がヒント付きツールを一括制御。**Claude の `permissions.allow` / `deny` に構造が対応するのはここ**。`startup_readiness = "catalog"` と `tools.<name>.output_token_limit` の配置も確定
5. **`features.guardian_approval`** ほかガーディアン系3キー（上表参照）

### 前回の訂正が4箇所に残っていた — **`claims` は `mapping/` しか見ない**

2026-12-31 が `[profiles.*]` の廃止を訂正した際、**ハーネスを生成する側のスキルに残った指示を消し忘れていた**。

- `.claude/skills/create-harness/SKILL.md:163` — 「.codex/config.toml: **プロファイル4種（safe/author/review/ci）**」。**新規ハーネスを作るたびに、前回発見した沈黙する権限昇格を再生産する指示だった**
- 同 `:119`、`.claude/skills/sync-harness/SKILL.md:64`、`docs/conventions.md:76` — `--profile author` 等

前回は自己評価で「`grep` でなく `claims` を回せ」と反省したが、**`claims` を回しても今回は見つからなかった**——**`claims` は `mapping/*.md` しか走査しない**。訂正の対象面は specs / docs / skills / templates / 自分の設定ファイルに広がっており、**機構の射程が訂正の射程より狭い**。これが次回への申し送り。

### 更新したファイル

- `scripts/patrol-triage.py` — **`NEGATION_RE` のバックスペース混入を修正**し否定語彙を `cell_negates()` に一本化、**`SAME-SIDE?` / `KEY?` の分類を追加**（回帰ケース 10 件追加、合計9機構）
- `specs/codex/configuration.md` — §4.3 シェル環境ポリシーを全面改訂、`[sandbox_workspace_write]` に `exclude_*` / `writable_roots`、`workspace-write` の既定書込先、`smart_approvals` → `guardian_approval`
- `specs/codex/mcp.md` — ツール承認4層とヒント制御、`startup_readiness`、`output_token_limit` の配置確定
- `mapping/claude-to-codex.md` — Codex Cloud / OpenTelemetry / シェル環境ポリシーの3行を訂正し、**環境変数の渡し方の比較表を新設**
- `mapping/codex-to-claude.md` — §12.3 を全面改訂、ガーディアン行を訂正
- `.claude/skills/create-harness/SKILL.md`, `.claude/skills/sync-harness/SKILL.md`, `docs/conventions.md` — 死んだプロファイル記法の指示を削除
- `.codex/config.toml` — `ignore_default_excludes = false` を明示（多層防御）＋記法の制約を注記
- `specs/claude/changelog.md`, `specs/codex/changelog.md` — この回の記録

---


## 2026-12-31 — 巡回の自己評価

### 機能したもの

- **「比率が 0% / 100% に振り切れたら自分の判定コードを読む」が通算9回目の発火で、また自分のバグを捕まえた。** ハッシュ比較が「239 件中 239 件 changed」と出た時点で止まり、**`url-metadata.json` に `entries` キーは存在せず `urls` 自体がエントリ辞書**だという自分の誤りを見つけた。検算せず進めば「全ページ変更あり」として無駄な精読に入っていた
- **`noise` の自己警告が機能した。** 「ノイズ 0 件」の警告を読んでコードを疑い、**コードは正しく、ノイズの形（HTML churn）を知らなかっただけ**と突き止められた
- **0 件を全本文に引き直す手順（2026-12-26）が機能した。** `profiles.d` / `profile-v2` の 0 件に対し、**`profile-name.config.toml` が4ページで一致する対照実験**を置いてから「非実在」と結論した
- **未突合在庫の消化が5回連続で誤りを産出した。** 今回めくった `config-basic.md` / `config-advanced.md` / `permissions.md` / `cyber-safety` の4枚から、優先順位の逆転・権限プロファイルのスタブ・untrusted の射程・Auto-review の3条件が出た

### 機能しなかったもの — **スキルが明示している手順を、自分で破った**

**最大の反省**: `[profiles.*]` の残存箇所を洗うのに、**スキルが「訂正の前後に必ず `claims <主題>` を回せ」と明記しているのに、その場で書いた `grep -rn '\[profiles\.'` で済ませた。** 結果、**PR をマージしたあとで `claims profile プロファイル personality` を回したところ、見落とし3件が出た**:

| 見落とし | なぜ `grep` では当たらなかったか |
|:--|:--|
| `mapping/claude-to-codex.md:21` 「`.codex/config.toml` を**プロファイルで分離**し `.gitignore` に追加」 | 文字列 `[profiles.` を含まない。**しかもこれは今回「原理的に不可能」と確定した手を推奨する行**で、最も実害が大きい |
| `mapping/codex-to-claude.md:63` `profile = "default"` | 同上。**トップレベルセレクタの廃止そのもの**を扱う行 |
| `mapping/shared-concepts.md:349` 「プロファイル / なし / サポート」 | 同上。**Codex 固有の強みとして提示し続けていた** |

**これは 2026-12-24 の「使い捨ての `grep` が偽の 0 を返す」の3例目**だが、**前2回の原因がファイル名・ページ役割の推測ミスだったのに対し、今回は「主題の表記揺れ」**——つまり **`claims` が解決するために作られた、まさにその問題**である。**機構は存在し、`selftest` で検算までされていて、スキル本文に「必ず回せ」と書いてあった。それでも回さなかった。**

**なぜ回さなかったか**: `grep '\[profiles\.'` が**7ファイルという多めの件数を返したため、「網羅した」感覚が得られてしまった**。**0 件なら疑ったが、7件は疑わなかった。** 2026-12-21 の規則は「0% / 100% に振り切れたら疑う」であり、**中間の件数に対する検算の動機を与えていない**。2026-12-22 に `claims` を完全一致から全体一致へ書き直したのも「102 行中2件」という**少なすぎる**比率がきっかけだった。**「それらしい件数」が返ったときが最も危ない。**

### 今回スキルに反映した規則

- **値を直すときは、その値を書く「入れ物」がまだ生きているかを先に確かめる**（`values` の射程の限界。キーも値も生きていて入れ物だけ死ぬ失敗モード）
- **自リポジトリの設定ファイルを specs と同じ重みで検査対象にする**
- **同一ファイル内の自己矛盾を疑う**（節を足すときは同主題の既存節を読み直す）
- **ノイズ判定を足すときは「その経路に実変更が現れうるか」を先に問う**（現れるなら抑止ではなく分類）
- **次回への申し送り**: 上記の「それらしい件数」問題。**`claims` を回すべき場面で `grep` を使ったことを検出する手立てがない。** 現状の歯止めは散文の「必ず回せ」だけで、**それが今回まさに破られた**——2026-12-25 の「散文で書いた照合手順は機能しない」の6例目である。次回は**訂正作業の着手時に `claims <主題>` の実行を強制する形**（たとえば `claims` の出力をコミットメッセージか作業ログに貼ることを要求する）を検討すること

### 正直に残した積み残し

- **`config-file/config-sample.md`（37KB）は冒頭約110行しか読んでいない**ので `reconciled: false` のまま残した。**本ページ固有の価値は「既定値と非推奨の注記」**で、`config-reference.md` にはこれが無い（`personality` の非推奨はここから出た）。**「読んだことにして閉じる」誘惑があったが、注記目当てで残りを読む価値があるため在庫に戻した**
- 未突合 51 件のうち Codex 側 26 件は依然として設定・環境まわりの一次情報を含む

---

## 2026-12-31 — 巡回: 自リポジトリの `--profile safe` が read-only になっていなかった／specs が同一ファイルの隣接2節で自己矛盾／`noise` が HTML churn を知らなかった

### 回の規模

追跡 239 URL のうちハッシュが動いたのは **19 件**。**その 19 件すべてが HTML / API ホストの churn** で、**`.md` の実変更は 0 件**（`llms.txt` も同一、索引 449 件に増減なし）。

- **Claude Code**: 新リリースなし（v2.1.358 のまま）。**`.md` 実変更ゼロ**
- **Codex**: 安定版 0.180.0 のまま。プレリリースも `alpha.34` で進捗なし。`api.github.com/.../releases` もタグ一覧が前回と完全一致。**`.md` 実変更は6回連続でゼロ**

未突合は **56 → 51**（正味 −5）、新規追加は**ゼロ**（規則10を満たす）。Phase 3.5 は `last_patrol: 2026-12-27` が7日以内のためスキップ。

**したがって今回の成果はすべて未突合在庫の消化と自リポジトリの訂正**であり、**2026-12-20 の「未突合は誤りを抱えている可能性が高いページの在庫」はこれで5回連続して成立した**。

### Phase 0: 検算 — PASS（8機構すべて）

### Phase 0.5: 前回収載 20 行の再読 — `GONE` 0 件 / `KEY?` 0 件

### この回の最大の反省 — 「値を直したが、その値を書く場所ごと死んでいた」

2026-12-28 に `[profiles.review]` の `approval_policy = "untrusted"` という**値**を廃止対応として直し、2026-12-30 にその但し書き3点を追補した。**どちらの回も、そのテーブル自体が 0.134.0 以降一度も読まれていないことには気づかなかった。**

**実害**: 本リポジトリの `.codex/config.toml` は `[profiles.safe]` / `[profiles.author]` / `[profiles.review]` / `[profiles.ci]` の4テーブルを持っていたが、**`codex --profile safe` / `--profile review` は read-only にならず、ベース設定の `sandbox_mode = "workspace-write"` のまま動いていた**。**「読み取り専用のつもりのプロファイルが書き込み可能で動く」という、沈黙する権限昇格**である。

**しかも `specs/codex/configuration.md` は §3.3 に「legacy `[profiles]` テーブル（v1）は 0.134.0 で plumbing が撤去され、設定すると拒否される」と正しく書いていた。その 10 行手前の §3.1「定義方法」が、旧記法を現役の書き方として提示し続けていた。** 2026-12-28 の「片方は但し書き、他方は推奨」が、**今回は同一ファイルの隣接する2節**で再発した。

**機構の射程についての知見**: `values` は「廃止された**値**が推奨文脈に残っていないか」を見るが、**「そのキーを書く**場所**ごと無効になっていないか」は見ない**。キーの字面も値の字面も生きていて、**それを収める入れ物だけが死ぬ**という失敗モードは、既存のどの機構にも引っかからなかった。

### Phase 2: 検出した訂正（すべて Codex 側 ＋ 自リポジトリ）

1. **【沈黙する権限昇格】`[profiles.<name>]` は 0.134.0 以降読まれない** — 現行は**プロファイル1つにつき `~/.codex/<name>.config.toml` 1ファイル**。トップレベル `profile =` セレクタも廃止。**`~/.codex/profiles.d/` と `--profile-v2` は現行本文に1件も存在しない**（239 ページ全文に 0 件。対照実験として `profile-name.config.toml` は4ページで一致 — 2026-12-26 の「0 件のときは全本文に引き直す」に従った）
2. **【優先順位が逆だった】プロジェクト設定 > プロファイルファイル** — 公式は「the profile file is a layer above your base user config and **below project and CLI config**」。従来 specs は逆順で、**「`--profile` を渡せばプロジェクト設定を上書きできる」という誤読を生んでいた**。あわせて**クラウド管理 `config.toml` 既定値の層が欠落**していたので7層に修正
3. **【5行のスタブ → 22 エントリ】権限プロファイル §5.3 を一次定義ページから全面収載** — ビルトイン3種、`extends` の継承規則（`:danger-full-access` は継承不可、循環拒否、`description` は非継承）、`glob_scan_max_depth`、ドメインパターン構文と正規化、プラットフォーム別の強制（**macOS Seatbelt は強制できないとき黙って非サンドボックス実行せず拒否する**／Linux は Landlock を FS 制限ポリシーで拒否／Windows `unelevated` は非対応ポリシーを拒否）、管理側 `allowed_permission_profiles` の省略＝拒否。**最重要の2点**:
   - **`default_permissions` を `sandbox_mode` / `[sandbox_workspace_write]` と併用してはならない**（排他な2系統。公式が両ページで明示）
   - **`network.enabled = true` はプロキシを起動しない** — `[features] network_proxy = true` が無いと**ドメイン allowlist は一切効かず直接接続できる**。逆にプロキシ稼働下で `allow` が1件も無ければ**全ブロック**
4. **【untrusted の射程】プロジェクトを untrusted にすると `.codex/` レイヤ全体が無視され、プロジェクトローカルの hooks と rules も読まれなくなる**（ユーザー／システム層は読まれる）。**`.codex/rules` を安全の担保として同梱するハーネスは untrusted 化で丸ごと無効になる。** 前回「プロジェクトローカル設定が無効化される」と書いたときは `config.toml` のことだと読んでいた
5. **Auto-review が走る条件は3つ**（対話的承認ポリシー ＋ `approvals_reviewer = "auto_review"` ＋ 強制可能なサンドボックス境界）。**Full Access はその境界自体を取り除く**。**ネットワーク allowlist 済みの宛先は Auto-review を自動起動しない**ため `prefix_rule(decision = "prompt")` の明示が要る（追加後は再起動が必要）
6. **`personality = "friendly"` / `"pragmatic"` の非推奨が repo 4箇所に残っていた** — specs には正しく書いてあったが、**注記が値だけをバッククォートで並べた形だったため `values` 機構から見えず**、`docs/codex-plan.md` の推奨と自身の `.codex/config.toml` の実設定が生き残った。**注記を `key = "value"` の組の形に書き直して機構の射程に入れた**（2026-12-28 に自分で定めた収載規約を、自分が守れていなかった）
7. **プロジェクトローカル `.codex/config.toml` では 10 キーが無視され起動時警告のみ** — `openai_base_url` / `chatgpt_base_url` / `apps_mcp_product_sku` / `model_provider` / `model_providers` / `notify` / `profile` / `profiles` / `experimental_realtime_ws_base_url` / `otel`。**`profiles` が含まれるため、プロファイルは原理的にプロジェクトスコープにできない**
8. **mapping に「ファイルパス単位の許可／拒否」行を新設** — 従来 Codex 側のファイルパス権限は `sandbox_mode` としか対応付けておらず、**Claude の `permissions.allow` / `deny` に構造が対応するのは権限プロファイルのほう**であることが書かれていなかった（`deny` が広い許可に勝つ点まで共通）

### 手順面 — `noise` が HTML churn というノイズの形を知らなかった

`noise` は 19 件を**全件 REAL** と報告し、同時に「ノイズ 0 件。正規化が効いていない可能性を疑え」と**自分で警告を出した**。2026-12-21 の規則に従って判定コードを読んだところ、**コードは正しく、`noise` は2回の巡回を通じて HTML / API ホストの churn を一度も知らなかった**（2026-12-30 の「ノイズの形は回ごとに変わる」の2例目）。

**ただし自動でノイズ扱いにしてはならない**: `api.github.com/.../releases` には**新リリースという実変更も現れる**。そこで **`HTML?` という別バケット**に分け、「`.md` 版の本文か API の中身で判定せよ」と言わせるに留めた。回帰ケース9件を固定し、**`.md` 版は churn 扱いしない**ことも併せて固定した。あわせて「ノイズ 0 件」警告は **`.md` が動いた回にだけ出す**よう条件を絞った（churn だけの回には分母がなく、警告が狼少年になる）。

### 更新したファイル

- `specs/codex/configuration.md` — §1.2 優先順位の訂正＋プロジェクトローカル無視キー10件、§3.1 プロファイル記法の全面訂正、§3.3 `profiles.d` の非実在、**§5.3 権限プロファイルを5行→22エントリ全文**、Auto-review の3条件、untrusted の射程、`personality` 注記の書式修正
- `specs/codex/best-practices.md` — §2.3 プロファイル例の全面訂正、untrusted の射程
- `specs/codex/commands.md` — untrusted の射程
- `mapping/shared-concepts.md` — ファイルパス権限行を新設、排他な2系統の変換指針、ネットワークの非対称、untrusted の射程
- `mapping/claude-to-codex.md`, `mapping/codex-to-claude.md` — プロファイル行の訂正、`personality` の非推奨
- `docs/codex-plan.md` — `profiles.*` と `personality` の訂正
- `.codex/config.toml` — **死んだ `[profiles.*]` 4テーブルを削除**し、制約を注記。`personality` を削除
- `.claude/skills/switch-harness/SKILL.md` — **「Codex 側はプロファイルを推奨」を撤回**（プロジェクトに同梱できず、プロジェクト設定に負けるため、目的別ハーネスの切替手段にならない）
- `scripts/patrol-triage.py` — `noise` に `HTML?` バケットを追加（回帰ケース9件。合計16件）
- `specs/claude/changelog.md`, `specs/codex/changelog.md` — この回の記録

---

## 2026-12-30 — 巡回: 前回「スクリプトに置く」と記録したノイズフィルタが書かれていなかった／据え置き3件を PR 本体で決着／「機構の不備」という診断が怠慢の言い訳になりかけた

### 回の規模

追跡 239 URL のうちハッシュが動いたのは **42 件**。うち **19 件は HTML / API のノイズ源**、**3 件は画像 CDN のビルドハッシュのみ**で、実質的な変更のある `.md` は **20 件**。

- **Claude Code**: 新リリースなし（v2.1.358 のまま）。ただし **`.md` の実変更 20 件は changelog に一切現れない**
- **Codex**: 安定版 0.180.0 のまま。プレリリースも `alpha.34` で進捗なし。**`.md` 実変更は5回連続でゼロ**

未突合は **60 → 56**（正味 −4）、新規追加は**ゼロ**（規則10を満たす）。Phase 3.5 は `last_patrol: 2026-12-27` が7日以内のためスキップ。

### Phase 0: 前回導入した仕組みの検算 — PASS、ただし**前回の約束そのものが未実装だった**

`selftest` の6機構はすべて PASS。**しかし 2026-12-29 が「アンカーフラグメント差の落とし方を**スクリプトに置く**」と記録したフィルタは、一度も書かれていなかった**（`patrol-triage.py` 内の「正規化」は `excluded` のパターン正規化で別物）。**「記録した時点で解決したことにした」の通算6例目で、しかもその骨格を自分で書いた回の直後に、同じ形で再発した。**

今回 `noise` として実装。走らせると **42 件中ノイズ 0 件**と出て、規則どおり自分のコードを疑ったが、**今回はコードが正しく、この回のノイズが別の形だった**——**①画像 CDN のビルドハッシュ、②「Requires Claude Code v2.1.xxx or later」の全サイト的削除、③プラグイン導入手順の `plugins/troubleshooting.md` への集約**。①を正規化に足して **3 件がノイズのみ**に落ちた。**知見: ノイズの形は回ごとに変わるので、前回の形に合わせた正規化は今回の形を1件も落とさない。**

②については、**削除行が多く見えても specs からは消さない**と決めた（公式が古い下限を畳んだだけで、ピン留め運用には依然必要）。③は 2026-12-25 の「削除を見たら一次定義ページまで読む」で裏を取り、**`/reload-plugins --force` が5ページに健在**＝集約と判明（同手順の4回目の成功）。

### Phase 0.5: 前回収載 15 行の再読 — `GONE` 0 件 / `KEY?` 2 件

### この回の最大の反省 — 「機構の不備」という診断が、怠慢の言い訳として機能しかけた

3回据え置かれた `enterprise/managed-configuration.md` について、**当初「`excluded` の `enterprise/*` に吸収されて巡回対象外だった」と診断し、specs にそう書いた。これは誤りだった。** 同ページは **2026-12-22 から追跡済み**（`status: unchanged` / `reconciled: false`）で、**`targets` は毎回これを Phase 2 対象として挙げていた**。実際には**未突合の在庫を消化しなかっただけ**である。

**「仕組みが悪かった」という筋書きが、「挙がっていたのに読まなかった」より先に思い浮かんだ**——このスキルは機構の不備を疑う習慣を9回かけて育ててきたが、**その習慣それ自体が言い訳として機能しうる**ことが分かった。気づけたのは、この回に追加した `promises` 検査の出力が「宛先が巡回対象外 1 件」と**少なすぎた**ため、2026-12-21 の「比率が振り切れたら自分の判定コードを読む」に従って追跡状況を直接確かめたから。**検算の習慣が、自分に都合のよい診断を否定した。**

新機構 **`promises`**: specs / mapping / docs から「次回」「未突合」「当たること」等と同じ行に書かれたページ名を抜き、追跡されていない宛先を `EXCLUDED` / `UNTRACKED` / `NOT-IN-INDEX` に分けて出す（回帰ケースを実際の失敗で固定）。

### Phase 2: 検出した変更と訂正

**Claude Code 側（公式の変更）**

1. **【セキュリティ直結】Claude Approvals の `reuse: false` は「push のたびに承認を取り直す」ことを保証しない** — `approvals-policy.md` に **What can still count after a push** 節が新設。`reuse` を省略しても `false` にしても、**どのルールにも一致しないファイルだけの push**や、**diff が承認時点のバージョンに戻った**場合は過去の承認・分類器回答が数えられる。あわせて **`reuse: <condition>` の射程が `advisory` に列挙した分類器まで広がり**（判定に使わないつもりのキーなので直感に反する）、解除書式が **`reuse: unset`** と明記
2. **【データ保持方針に直結・射程の縮小】`desktopSessionCleanupPeriodDays` の対象は Claude Desktop の「Code タブ」のみで Cowork は対象外** — **閉じたローカル Cowork セッションのトランスクリプトはどれだけ古くても Claude Code が削除しない**。本 specs の旧記述「Desktop / Cowork」は誤りだったので訂正
3. **【Mac/Windows 両対応に直結】公式のステータスラインのキャッシュ例が `/tmp` 直書きから `tempfile.gettempdir()` / `os.tmpdir()` に差し替えられた** — ネイティブ Windows に `/tmp` は無い
4. **チャンネル連携に必須ステップが増えた** — `--channels` で再起動した後に **`/mcp reconnect plugin:telegram:telegram`** 等が必要（含めないとボットが無反応）

**Codex 側（据え置きの決着。いずれも PR 本体の本文で判明）**

5. **【5回据え置き】`--web-search <MODE>` は `--search` の別名ではなく4値指定の新フラグ** — `disabled` / `cached` / `indexed` / `live`。full access は `cached` を `live` に格上げしうる。プロンプトなし `fork` と cloud / remote / review では拒否
6. **【5回据え置き】メモリ読み取り制御は `--read-memories` / `--no-read-memories`** — 生成側は変えない。**managed ポリシーが読み取りを要求していれば `--no-read-memories` は拒否**
7. **【3回据え置き】host feature policy の実体は `requirements.toml` の `[features]` テーブル** — ローカルランタイムは**ピンに合わせて正規化し、`config.toml` やプロファイルへの矛盾する書き込みを拒否**。`unified_exec = false` は再開可能プロセスと `write_stdin` を無効化し**ユーザー設定で戻せない**

**自リポジトリの訂正**

8. **前回の `untrusted` 廃止対応が不完全だった** — 移行先2の但し書き3点を見落としていた。①**`approval_policy = "on-request"` を明示すると `trust_level` が効かない**（＝前回 `specs/codex/best-practices.md` の表と `mapping/shared-concepts.md` に書いた「`on-request` ＋ `trust_level = "untrusted"`」は**互いに打ち消し合う組み合わせ**だった）、②**managed `allowed_approval_policies` に `untrusted` が要る**、③**プロジェクトローカル設定が無効化される**（プロジェクトに `.codex/config.toml` を配るハーネスとは両立しない）。**前回は `sandboxing.md` の廃止警告だけを読み、一次の移行節を最後まで読んでいなかった**
9. **上記3の指摘を自リポジトリに当てたところ、自分のスキル3本（research-kb / diagnose-harness / init-project）が Codex への指示に `/tmp/` を直書きしていた**ため修正（ネイティブ Windows で失敗する）

### 手順上の最大の発見 — 一次情報は三層ある

5と6は **changelog 要約 → リリース本体の PR 一覧（2026-12-25 に学習）→ PR 本体の本文（今回）** の三層のうち、**過去5回がそれぞれ「前の回が名指しした層」だけを見て打ち切っていた**。とくに前回は「正準なオプション表に本当に無い」ことを確定させており、**その達成感がその先を探す動機を消した**。**ドキュメント本文に無いことの確定は、調査の終点ではなく実装側の一次情報へ移る合図である。** changelog が PR 番号を書いているなら `gh api repos/<owner>/<repo>/pulls/<番号>` を引くこと（安定版リリースを待つ理由はない。今回も答えは 0.180.0 の PR にあった）。

### 更新したファイル

- `scripts/patrol-triage.py` — `noise`（整形ノイズ分類）と `promises`（宿題の宛先検査）を追加。`selftest` の検算機構は6→8
- `specs/claude/configuration.md` — `desktopSessionCleanupPeriodDays` の射程訂正、`statusLine` の一時ディレクトリ、`channelsEnabled` の reconnect 必須ステップ
- `specs/claude/skills-and-commands.md` — Approvals の `reuse` 意味変更3点と構文規則2点
- `specs/codex/commands.md` — `--web-search` / `--read-memories` を決着、一次情報三層の手順
- `specs/codex/configuration.md` — `requirements.toml` の `[features]` ピン、`untrusted` 移行の但し書き3点、据え置きの原因分析
- `specs/codex/best-practices.md` — 推奨表の打ち消し合う組み合わせを訂正、但し書き3点
- `mapping/shared-concepts.md`, `mapping/codex-to-claude.md` — 同上の波及
- `specs/claude/changelog.md`, `specs/codex/changelog.md` — この回の記録
- `.claude/skills/patrol-docs/SKILL.md` — ノイズの形は回ごとに変わる／一次情報三層／`promises`／「機構の不備」診断の危うさ
- `.claude/skills/{research-kb,diagnose-harness,init-project}/SKILL.md` — `/tmp` 直書きを OS 非依存に

---

## 2026-12-29 — 巡回: 公式サイト全体のアンカー正規化で「93 件変化」が水増しされた回／`claims` が裸の「なし」セルを一度も見ていなかった

### 回の規模

追跡 239 URL のうちハッシュが動いたのは **93 件**。**しかしこの回の大半は公式サイト全体のアンカーリンク正規化**（本文中のリンクに `#cli-flags` のような節フラグメントが付与された）で、**差分行の大部分は意味を持たない**。

- **Claude Code**: 新リリースなし（v2.1.358 のまま）。changelog ページ自体はバイト単位で同一
- **Codex**: 安定版 0.180.0 のまま。GitHub プレリリースは `alpha.30` → `alpha.34`。**`.md` 実変更は4回連続でゼロ**

未突合は **63 → 60**（正味 −3）、新規追加は**ゼロ**（規則10を満たす）。Phase 3.5 は `last_patrol: 2026-12-27` が7日以内のためスキップ。

> **【この回の手順上の知見】回の重さは「ハッシュが動いた件数」でも測れない。** 2026-12-22 に「changelog ではなく `.md` の変化件数で測る」と書いたが、**今回それに従うと「93 件＝大型回」と見積もって精読量を誤る**。リンクのフラグメント差だけの行を機械的に落とすと、**実質的な変更があるのは 50 件**だった。**正しい尺度は「ノイズを落とした後の差分」**である。あわせて、このフィルタは**使い捨てのワンライナーで書かず**スクリプト化した（2026-12-24 の「使い捨てだからこそ誰も検算しない」の延長）。

### Phase 0: 前回導入した仕組みの検算 — PASS（通算7回連続）

`selftest` の6機構（`excluded` / `claims` / `recent` / `probes` / `selfcheck` / `values`）がすべて PASS。**前回導入した `values` を実際に動かし、2026-12-28 に9箇所直した `approval_policy = "untrusted"` の推奨が 0 件に戻っていることを確認した**（＝前回の修理そのものの検算が済んだ）。

### Phase 0.5: 前回収載した 30 件の再読 — `GONE` 0 件

`recent 2026-12-28 <W>/pages` で 21 行が `OK`、`KEY?` 9 件（自分で付けた日本語の節見出しで英字識別子を持たないもの）。規則どおり、`OK` でも疑義を書き添えた行は本文を読み直した（`CODEX_DISABLE_PROJECT_DOC` は今回も全本文に字面なし＝「依存禁止」の格下げは維持。`--web-search` も正準なオプション表に不在のまま）。

### この回の最重要: 自分の判定器が「最も圧縮された断定」を一度も見ていなかった

`claims` が `mapping/codex-to-claude.md` の「Claude はサンドボックス内ネットワーク制御の細かい設定なし」を挙げた。**裏を取ると誤りで、しかも向きが逆だった** — `specs/claude/configuration.md` には **`sandbox.network.*` が9キー**書かれており、**Codex の `network_access` のほうが on/off の粗いブール**である。

**問題はここから。** 同じ主張が `mapping/shared-concepts.md:149` にも `| **ネットワーク制御** | なし | ... |` という形であったのに、**`claims` はそれを挙げなかった**。原因は `CLAIM_RE` が `対応なし` / `設定なし` のような**複合形しか見ておらず、表セルが裸の「なし」1語**という**最も圧縮された断定を取りこぼしていた**こと。**`selfcheck` 側の `NEGATION_RE` には最初から裸の「なし」が入っており、2つの判定器が食い違ったまま9日間動いていた。**

- **これは「訂正は1ファイルで閉じない」（2026-12-22）の6例目だが、原因が新しい**。これまでの素通りは*表記の揺れ*（`web_search` / `Web 検索` / `Web検索`）が原因だったが、**今回は判定器が片方の文型を知らなかった**。揺れに強くしても、**文型を知らなければ同じ穴が空く。**
- **検出器を2つ持つなら、否定の語彙は共有させること。** 別々に育てた結果、弱いほうが主経路（`claims`）だった。
- 対処: `BARE_NONE_CELL_RE`（**セル全体が「なし」**であることを要求。散文中の「代替なし」「制限なしで使える」は拾わない）を追加し、`is_claim_line()` に集約。断定行は **99 → 104 件**に増え、**うち5件は一度も検査されたことがない行**だった。
- **回帰ケースは実際の失敗で固定した**（`| **ネットワーク制御** | なし | ... |` が挙がること＋散文の「なし」を拾わないこと、計6ケースを合成行で）。`selftest` に追加して PASS を確認。

### specs / mapping への反映

**Claude Code 側**

- `specs/claude/tools.md` §3.4: **Claude のシェル内の `grep`（組み込み `ugrep`）は再帰検索からバイナリと gitignore 済みファイルを除外する**。回避は **`command grep -ra`**。**このスキル自身が繰り返してきた「偽の 0 件」の一因がこれで説明できる**
- `specs/claude/best-practices.md`: **`auto` モードの分類器が「事前に対象を確認できない削除」を判断できる環境は限定**。**ネイティブ Windows の Git Bash は v2.1.358+ でようやく対象**（それ以前は分類器が一切関与しない）
- `specs/claude/hooks.md`: **`ConfigChange` は skill / command / agent のファイルがまとめて変わると全体で1回だけ発火しうる**。`file_path` は**ファイル1つ、またはそれらを含むフォルダ**
- `specs/claude/configuration.md`: **`CLAUDE_CODE_SKIP_PROMPT_HISTORY` を新規収載**（対象は対話 / `-p` / Agent SDK。**抑止しても一部のセッションファイルは残る**）、**実行中ターンへの `/fast` は ON / OFF で非対称**、**`OTEL_METRICS_INCLUDE_RESOURCE_ATTRIBUTES`** と **Desktop ローカルセッションのテレメトリ属性は managed 設定の `env` からしか入らない**
- `specs/claude/skills-and-commands.md`: **mods の `tool.call` matcher には `Bash` と `Monitor` の両方が要る**（**settings hooks の `Bash` matcher は Monitor 由来のシェルコマンドでも発火し、権限ルールも自動で効くのに、mods だけ明示が要るという三者三様の非対称**）、**プラグインをアンインストールしても MCP のサインイントークンは残り失効もされない**、**Code Review / PR Steward のリポジトリ単位の月次支出上限**（**Code Review は足りなくなるとスキップ／PR Steward は停止前に超過しうる**）
- `specs/claude/mcp.md`: **Clear authentication は認可サーバーが対応していれば失効も要求するが、非対応なら有効なまま残る**

**Codex 側**

- `specs/codex/configuration.md` §Windows 固有設定を**全面改訂**。従来 `elevated` / `unelevated` の2値しか載せず **`elevated` を「推奨」と誤記**していたが、公式の推奨は **`mxc`**。**`unelevated` はネットワーク分離が弱く deny-read 非対応**で、**deny-read を担保にしたハーネスは `unelevated` に落ちた端末で担保を失う**。deny-read グロブの**起動時スナップショット**、MXC の**子プロセス一括停止**、`requirements.toml` による強制、Windows 10 の前提も収載
- `mapping/codex-to-claude.md` / `mapping/shared-concepts.md`: **ネットワーク制御の「Claude 側になし」「Codex の方が細かい」を訂正**（2ファイル同時）

### 本文から消えた3件はいずれも機能削除ではなかった

`otelHeadersHelper` 失敗の通知経路 / `CLAUDE_CODE_SKIP_PROMPT_HISTORY` の「全モード」記述 / Glob の NUL バイト検査が `-` 側に出たが、**3件とも一次定義ページ（`errors.md` / `env-vars.md` ほか）に健在**で、記述の集約だった。**2026-12-25 に確立した「削除を見たら一次定義ページまで読む」手順が3件連続で機能した。**

### 次回以降の TODO

- **未突合 60 件の消化**（とくに Codex 側の `config-file/config-advanced.md` / `reference/settings.md` / `cyber-safety/recommended-configuration.md`。**`reconciled: true` は正しさの保証ではない**ので、断定行検査と併走させる）
- **`selfcheck` の構造的な盲点**: 今回の誤りは `selfcheck` では原理的に拾えなかった。主題セルの識別子が **Codex 側のキー（`network_access`）なのに、否定しているのは Claude 側の能力**だったため、反対側 specs を引く設計では照合キーが主題セルに存在しない。**「主題は A 側のキー、否定は B 側の能力」という行の検査方法**を次回考えること

## 2026-12-28 — 巡回: 自リポジトリが「起動を妨げうる」廃止設定を9箇所で推奨し、自分の `.codex/config.toml` にも書いていた

### 回の規模

追跡 239 URL のうちハッシュが動いたのは **12 件で、その全件が HTML / API のノイズ源**（GitHub の HTML 2本・`api.github.com` 3本・`claude.com/plugins`・`skills.sh`・`developers.openai.com/codex/changelog`・`learn.chatgpt.com/docs/changelog`・`developers.openai.com/codex/skills`・`github.com/openai/plugins`）。**追跡中の `.md` 本文の実変更はゼロ**で、両 changelog はタグ除去後の `diff` も空（ビルド ID のみの揺れ）。索引 449 件・未追跡 236 件・`excluded` 差引後 0 件に増減なし。

- **Claude Code**: 新リリースなし（v2.1.358 のまま）。`.md` 実変更ゼロ
- **Codex**: 安定版 0.180.0 のまま。GitHub プレリリースは `rust-v0.181.0-alpha.24` → `alpha.30` まで進行。**`.md` 実変更は3回連続でゼロ**

未突合は **66 → 63**（正味 −3）、新規追加は**ゼロ**（規則10を満たす）。Phase 3.5 は `last_patrol: 2026-12-27` が7日以内のためスキップ。

**新着がゼロの回だったので、成果はすべて積み残しの消化と自リポジトリの訂正である。** そしてその消化から、この1ヶ月でもっとも実害の大きい誤りが出た。

### Phase 0: 前回導入した仕組みの検算 — PASS（通算6回連続）

`selftest` の5機構（`excluded` / `claims` / `recent` / `probes` / `selfcheck`）がすべて PASS。specs / mapping を広範に書き換えたあとに再実行しても PASS のままで、**2026-12-25 に確立した「回帰ケースは live なデータではなく合成行で固定する」が効いていることを確認した**（`selfcheck` の判定関数の回帰4件は今回の `mapping/` 書き換えの影響を受けなかった）。`selfcheck` の疑い5件は既知の偽陽性で据え置き。

### Phase 0.5: 前回収載した 15 件の再読 — `GONE` 0 件

`recent 2026-12-27 <W>/pages` で 13 行が `OK`、`KEY?` 2 件（自分で付けた日本語の節見出しで識別子を持たないもの）。規則どおり、**`OK` でも「次回確認」と書き添えた行は本文を読み直した**:

- **`--web-search`（4回目の未収載確認）**: `--web-search` の字面は今回も changelog 3本にしか現れず、`learn.chatgpt.com/docs/**.md` の本文には1件もない。**ただし今回は「探せていないのか、本当に無いのか」を決着させた**（下記の手順上の発見を参照）。
- **`specs/claude/mcp.md` の見出しラベル**: 2026-12-27 の反省「決着させたら見出しのラベルも下げる」が**実行済みであることを確認**（`重大な変更を検出` の字面はもう無い）。**反省が次の回に実際に効いた初めてのケース。**

### この回の最重要: `approval_policy = "untrusted"` は廃止されていた

公式 `sandboxing.md` が **「Codex and ChatGPT no longer support `untrusted` as a selectable approval policy」** と明記し、`agent-approvals-security.md` の移行節は **「廃止された設定はクライアントの起動自体を妨げうる（can prevent either client from starting）」** と警告している。

**本リポジトリの状態**:

| 場所 | 内容 |
|------|------|
| `specs/codex/best-practices.md` | 「信頼済みタスクの自動化」の推奨値として `untrusted`、さらに段階的緩和の第3段として「`untrusted` を検討」 |
| `specs/codex/configuration.md` §5.2 | 承認ポリシー表の第1行、および CLI 例 `codex --ask-for-approval untrusted` |
| `specs/codex/commands.md` | `--ask-for-approval` の値として列挙 |
| `mapping/shared-concepts.md` | 「読み取り専用」「`strict`」の Codex 側対応値として2箇所 |
| `mapping/codex-to-claude.md` | 変換元として2箇所 |
| `docs/codex-plan.md` | `verify` プロファイルの推奨値 |
| **`.codex/config.toml`** | **`[profiles.review]` に実際に設定されていた** |

**最後の1行が致命的**で、harness-harness 自身の Codex ハーネスが `--profile review` で起動不能になりうる状態だった。**「ハーネスを作り、育て、壊して作り直すハーネスの母艦」が、自分のハーネスを壊れた設定のまま運用していた。**

移行先（公式が示す2通り）:

1. 対話的な読み取り専用運用 → `sandbox_mode = "read-only"` ＋ `approval_policy = "on-request"`。**ただし `on-request` はサンドボックスが許す範囲のコマンドを承認なしに走らせる**ため `untrusted` と等価ではない
2. 「状態変更コマンドだけ承認」を保つ → **`approval_policy` を明示せず**、`~/.codex/config.toml` に `[projects."<path>"] trust_level = "untrusted"`

**つまり `untrusted` は「選べる承認ポリシー」から「プロジェクトの信頼レベル」へ移った。**

### なぜ既存の検査機構が捕まえられなかったか（この回の反省）

**この事実は `specs/codex/configuration.md` の `allowed_approval_policies` の行に「（`approval_policy` で直接選ぶことはできない）」として、すでに書かれていた。** 過去の巡回のどこかで一次情報から拾っていながら、**推奨側の9箇所に反映しなかった。**

これは 2026-12-22 の反省「訂正は1ファイルで閉じない」と同じ骨格だが、**形が1つずれている**:

- 2026-12-22 は「**訂正したつもりが1ファイルしか直っていなかった**」
- 今回は「**訂正ですらなく、別の行に書いた新事実を、既存の推奨に反映しなかった**」

**`claims` も `selfcheck` もこれを捕まえられない。** どちらも「相手側になし」「〜のみ」「〜不可」といった**否定・断定の形**を検査する機構で、`untrusted` は **肯定形の推奨**（「`untrusted` を検討」「推奨値: `untrusted`」）だったため、検査対象の文型に一度も当たらなかった。

**2026-12-27 の反省「`reconciled: true` はそのページに誤りがないことの保証ではない」は正しかったが、今回はさらに一段深い**: **誤りは外部ページとの突合漏れですらなく、自リポジトリ内の2つの行の間に存在していた**。片方は正しく、片方は古い。両者は**同じ識別子 `untrusted` を共有している**のに、一方は注記の括弧内、他方は推奨表の値セルにあり、**文型が違うので既存のどの機構にも引っかからなかった**。

**次回への申し送り（散文で閉じない）**: 「設定キーの**値**が廃止・改名されたとき、その値を**推奨として書いている行**を洗う」検査が無い。`claims` / `selfcheck` を補う3つ目として、**`values` 検査**（specs の設定値表で「廃止」「非推奨」「不可」と注記された値の字面を、repo 全体の推奨文脈・サンプル・`.toml` から探す）を `scripts/patrol-triage.py` に追加すべきである。**今回は追加していない。追加したら、この `untrusted` の実例を回帰ケースとして固定すること**（2026-12-23 以来「仕組みの正しさは、それが防ぐはずだった実際の失敗で固定する」が通算6回機能している）。

### Phase 2: その他の収載・訂正

**(1) 環境変数の節（§4）を一次情報で全面改訂**（`config-file/environment-variables.md`）

- 新規収載: `CODEX_SQLITE_HOME`（`sqlite_home` 設定のほうが優先。相対パスは cwd から解決）/ `CODEX_CA_CERTIFICATE`（**`SSL_CERT_FILE` より優先**。企業 TLS 傍受環境向け）/ `SSL_CERT_FILE` / `CODEX_ACCESS_TOKEN` / ワークロード ID 3種 / インストーラ変数2種（`CODEX_NON_INTERACTIVE` / `CODEX_INSTALL_DIR`）/ `RUST_LOG`
- `CODEX_HOME` に **「設定するならそのディレクトリが事前に存在していなければならない」** を追記（ハーネスのセットアップは `mkdir -p` を先に）
- `CODEX_API_KEY` の公式注記 **「リポジトリ側が管理するコードを動かすときはジョブ全体ではなく実行単位で渡せ」** を収載
- **従来書いていた `CODEX_DISABLE_PROJECT_DOC` / `CODEX_QUIET_MODE` / `DEBUG` / `GEMINI_API_KEY` / `GROQ_API_KEY` が公式本文に1件も存在しないことを確認**し、§4.4 として「依存禁止」に格下げ。**「削除された」とは書いていない** — 公式一覧自身が「内部開発用・テスト用の変数は載せない」と断っているため、動く可能性は残る。**公式が安定した公開インターフェースとして保証していない以上ハーネスが依存してはならない、という表明に留めた**（2026-12-23 以来の「ラベルは保証ではない」の系）
- プロバイダー別 API キー名は `model_providers.<id>.env_key` でハーネス側が決めるもので、**Codex が名前を固定して読む変数ではない**ことを明記

**(2) `--ignore-rules` / `--thread-source` を新規収載**（権限設計に直結）

`codex exec --ignore-rules` は**その実行に限り execpolicy `.rules` を読み込まない**。**`.rules` は Codex 側の権限機構の中核（2026-12-19 巡回で収載）だが、呼び出し側がこのフラグ1つで丸ごと無効化できる。** `.rules` を安全の最終防衛線として配るハーネスは、`--ignore-rules` / `--ignore-user-config` / `--dangerously-bypass-approvals-and-sandbox` を**起動側（CI のジョブ定義・ラッパースクリプト）で塞ぐ前提**でなければ担保にならない。`mapping/shared-concepts.md` の「ルールの検証は Codex 固有の強み」の行にもこの限定を追記した。なお同名の設定キー `auto_review.ignore_rules` は**別概念**（自動レビューの除外ルール配列）。

**(3) 書き込み可能ルート内の保護パス（§5.7 新設）**

既定の `workspace-write` でも `<writable_root>/.git`（**ポインタファイルなら解決先も**）/ `.agents` / `.codex` / `.aws` が**再帰的に読み取り専用**。**ハーネス観点としては「エージェントにハーネス自身の設定（`.codex/`）を書き換えさせることはサンドボックス下ではできない」**ことを意味し、自己改善ワークフローの設計に直接効く。**本リポジトリのように `.codex/` をリポジトリ内に持つ構成ではとくに効く。**

**(4) サンドボックスの事前検証（§5.8 新設）**

`codex sandbox macos|linux|windows`（**別名 `codex debug`**、プラットフォーム別名 `codex sandbox seatbelt` / `codex sandbox landlock`）で、タスクを走らせずに**サンドボックス境界の実挙動**を確認できる。macOS は `--log-denials` で拒否を出せる。**§5.5 の `codex execpolicy check`（ルール定義の静的検証）と合わせて二段構え**になることを `mapping/` にも反映した。

**(5) `[network_proxy]` の9設定（§5.9 新設）**

従来は `[features] network_proxy = false` というトグルしか記録していなかったが、テーブル自体に `enabled` / `domains`（**allowlist 方式。`deny` が常に勝つ**）/ `unix_sockets` / `allow_local_binding` / `enable_socks5` / `enable_socks5_udp` / `allow_upstream_proxy` / `dangerously_allow_non_loopback_proxy` / `dangerously_allow_all_unix_sockets` の9設定がある。あわせて **DNS リバインディング対策が best-effort であること**（解決失敗・非パブリックアドレスはブロックするが、**公式は「リスクを下げるだけでなくすわけではない」と明記**し、下層での egress 制御を求める）を収載。**ハーネスが `domains` allowlist だけで安心しないこと。**

**(6) Linux / WSL2 のサンドボックス前提条件**

**`bubblewrap` はパッケージマネージャで手動インストールが必要で、`bwrap` 不在時 / user namespace を作れないときは起動時警告が出るだけ**。**「`sandbox_mode = workspace-write` と書いたからサンドボックスされている」という仮定は Linux/WSL2 では危険**で、本リポジトリの Mac/Windows 両対応方針における **Windows 側経路は WSL2 なのでこの条件が効く**。AppArmor の `bwrap-userns-restrict` プロファイル対処（Ubuntu 25.04 は同梱 / 24.04 は追加プロファイル）も収載。**最後の手段の `kernel.apparmor_restrict_unprivileged_userns=0` はホスト全体の防御を下げるのでハーネスの標準手順に入れない**と明記。

**(7) `--search` の定義を補強**

4値モードの指定フラグではなく、**`cached` → `live` の一段上げに固定されたスイッチ**（`disabled` / `indexed` はフラグでは指定できず `config.toml` か `-c` が要る）。

### 手順上の発見: JSX 参照で読めない表は `codex-manual.md` に展開済みで載っている

2026-12-26 巡回は「`codex exec` 固有のオプションは `developer-commands.md` の `<ConfigTable client:load options={execOptions} />` という **JSX 参照なので `.md` には展開されない**」と記録して閉じていた。**これは正しいが、回避路を探していなかった。**

**`codex-manual.md`（5万行超の全ページ連結版）には同じ表が展開済み Markdown テーブルとして載っている。** `grep -n '^| \`--'` を当てればコマンド別のオプション表が素直に取れる。

これによって今回2つのことができた:

1. **`codex exec` の 25 行のオプション表を全行照合し、未収載だった `--ignore-rules` / `--thread-source` を発見した**
2. **`--web-search` / `--service-tier` / `--approvals-reviewer` / メモリ読み取りフラグの4件が、`codex exec` の正準なオプション表に存在しないことを確定させた** — 4回据え置いてきた「本文未収載」が、ようやく**「探せていない」ではなく「本当に無い」**になった

**「取得できない」で打ち切った記録は、`GONE` と同じ扱いをすべきだった** — 前回は取得経路の不在を結論として記録し、次の回に疑わせる仕掛けを残さなかった。2026-12-17 の「ステータスコード単体を結論の根拠にしない」と同型である。

### 次回以降の TODO

- **`values` 検査を `scripts/patrol-triage.py` に追加する**（上記「なぜ既存の検査機構が捕まえられなかったか」参照）。`untrusted` を回帰ケースとして固定する。**今回の最大の申し送りはこれ**
- **`--web-search` ほか 0.180.0 の4フラグ**: 0.181.0 安定版が出たら、そのリリースノート本体の PR 一覧を見る（現時点は alpha のみ）。それまで**ハーネスから使わない**
- **未突合 63 件の消化**（Claude 側 30 / Codex 側 28 / agentskills.io 5）。今回3件めくって**破壊的変更1件＋新規収載5群**が出た。「未突合は誤りの在庫」が**4回連続で成立**している
- **`kb/research/2026-03-26-multi-harness-best-practices.md` の `untrusted` 記載**は日付入りの調査アーカイブなので歴史的記録として残置した。参照時は本巡回の訂正を優先すること

## 2026-12-27 — 巡回: MCP サーバーが両プラットフォームの権限境界の外にあることが公式に明文化された

### 回の規模

追跡 239 URL のうちハッシュが動いたのは 26 件。**うち実変更のある `.md` は7件すべて Claude Code 側**（`permissions` / `managed-mcp` / `managed-settings` / `server-managed-settings` / `mcp` / `worktrees` / `plugins/loading`）で、**Codex 側は2回連続で実変更ゼロ**（`learn.chatgpt.com/docs/*.md` が全件バイト単位で前回と同一）。索引は 420 → 449 に増えたが**未追跡 236 件は差引後 0 件**で、設計中核ページの吸収はなし（パターン別内訳を確認）。

**changelog ページはバイト単位で前回と同一なのに、実変更7件は1つも changelog に現れていない。**「回の重さは changelog ではなく `.md` の変化件数で測る」が今回も成立した。

未突合は **69 → 66**（正味 −3）、新規追加は**ゼロ**。Phase 3.5 を実施（前回 2026-12-20 から7日）。

### Phase 0: 前回導入した仕組みの検算 — PASS（通算5回連続）

`selftest` の5機構（`excluded` / `claims` / `recent` / `probes` / `selfcheck`）がすべて PASS。`selfcheck` の疑い5件は**前回記録済みの既知の偽陽性**で据え置き。

### Phase 0.5: 前回収載した 16 件の再読 — `GONE` 0 件

`recent 2026-12-26 <W>/pages` で 13 行が `OK`、`KEY?` 3 件（いずれも自分で付けた日本語の節見出しで、識別子を持たないもの）。規則どおり、**`OK` でも「要確認」「次回確認」と自分で書き添えた2行は本文を読み直した**:

| 自分で書いた疑義 | 今回の決着 |
|:--|:--|
| `specs/claude/mcp.md` 「`errors` ページから再試行の一文が削除された。**要注意**」（2026-12-24 検出、2026-12-25 に決着済みと追記） | **`mcp` ページの「Mark tools that are safe to call twice」節が健在であることを再確認**。注記の先頭が【**重大な変更を検出。要注意**】のままで警報として読めたため、【**2026-12-24 巡回で検出 → 2026-12-25 巡回で決着済み。機能は失われていない**】に書き換えた。**決着した疑義のラベルを下げ忘れると、毎回 Phase 0.5 の再読対象として同じ調査を呼び戻す** |
| `specs/codex/commands.md` 「`--web-search` と `--search` の関係は本文未収載のため**次回確認**」（3回連続で据え置き） | **`--search` 側を決着させた** — `codex-manual.md` と `developer-commands.md` の2ページが一致して **`--search` ＝ `web_search = "live"`** と明記。`--web-search` 自体は**字面が changelog 3本にしか当たらず本文未収載を再確認**したので、次回の確認先を「本文」から **「0.181.0 安定版リリース本体の PR 一覧（`api.github.com/.../releases` の `body`）」**へ切り替えると specs に明記した |

### 今回の最大の成果: MCP サーバーが両プラットフォームの権限境界の外にある

**Claude Code の `permissions` 本文に `Limit file access through MCP servers` 節が新設された**。**`Read` / `Edit` の deny ルールも `permissions.blockReadsOutsideWorkingDirectories` も、MCP サーバーがサーバー側プロセスで自ら開くファイルには効かない**。`.env` や認証情報を `Read` deny で塞いだハーネスでも、**ファイル読み取りツールを持つ MCP サーバーが1つ入っていれば素通りする**。公式の対策3つ（`mcp__*__<tool>` の deny〔**サーバー名を書かない**〕/ `ReadMcpResourceTool` の deny / PreToolUse フック＋`"onFailure": "block"`〔**パスを名指ししない呼び出しは依然通る**〕）を表で収載した。

**これを受けて積み残しから Codex の `permissions.md` を引いたところ、同じ構造の穴が独立に明文化されていた**:

- **権限プロファイルが支配するのは「自マシンで動くサンドボックス化コマンド」のみ**。コネクタ・MCP サーバー・ブラウザ / Computer Use・Codex cloud は「それぞれ独自の制御」を使う
- **ネットワークプロキシはサンドボックス内のローカルコマンドの通信しかフィルタしない**。**ローカル / リモートどちらの MCP サーバーも自前のプロセス / トランスポートを使うため、プロファイルのドメイン allowlist が適用されない**

**片方の癖ではなく MCP というアーキテクチャに由来する共通の穴**なので、`mapping/shared-concepts.md` §4 に対比表として収載した。**ハーネス設計への含意は「`.env` を Read deny / denyRead で塞いだから機密は守られている」はどちらのプラットフォームでも成り立たない**こと。

### 【反転系】デスクトップアプリの worktree セッションの設定ルートが「断定」から「例外あり」に緩和

`worktrees` 本文に **Worktree sessions from the desktop app** 見出しが新設され、2系統（メインチェックアウト側＝settings / hooks / skills / agents / commands / `.mcp.json`・フック実行・`${CLAUDE_PROJECT_DIR}` / worktree 側＝`CLAUDE.md` / `.claude/rules/`）に整理されたうえで、**「一部のセッション（リポジトリのサブフォルダで開いた SSH セッション等）はメインチェックアウトではなく worktree 側で設定を読み、フックコマンドも worktree で実行し、`${CLAUDE_PROJECT_DIR}` も worktree を指す」**という例外が追加された。連動して `plugins/loading` も「ロードされる」→「**ロードされることがある**（may）」に弱められた。

**ハーネス観点**: `${CLAUDE_PROJECT_DIR}` がメインチェックアウトを指す前提で絶対パスを組むフックは、**同じデスクトップアプリの worktree セッションでも SSH 経由だと別のルートを指す**。**両者が一致しない前提で書くこと**（フックは `cwd` を読む側に寄せる）。前回 #222 で「管理された worktree」の検証観点を決着させた直後に、**その隣の断定が公式側から緩和された**。

### 積み残しの消化で見つかった自リポジトリの誤り（Codex 側）

| 誤り | 訂正 |
|:--|:--|
| **`[features] web_search = true` を現行キーとして提示**（`specs/codex/configuration.md` と `specs/codex/best-practices.md` の `[features]` サンプル2箇所、`mapping/codex-to-claude.md`） | 公式 `config-reference` は "**Deprecated legacy toggle**; prefer the top-level `web_search` setting." と明記。トップレベルの文字列キーへ移行する旨を注記し、サンプルを書き換えた。`features.web_search_cached`（→ `"cached"`）/ `features.web_search_request`（→ `"live"`）も非推奨で、**いずれもトップレベル `web_search` が未設定のときに限りマップされる**ことを新規収載 |
| **`web_search` の既定を無条件に `"cached"` と書いていた** | **`--yolo` など full access サンドボックス設定下では既定が `"live"` になる**（セキュリティ直結）。full access を使うハーネスは明示指定が必要 |
| 各モードの定義が未収載（値の列挙のみ） | `"cached"` は OpenAI 維持のインデックスから返し**ライブページを取得しない**（公式は「Web 結果は untrusted として扱え」と明記）、`"indexed"` は**検索インデックスがゲートするときに限り**外部アクセスを許す、`"live"` は `--search` と同義 |
| `tools.web_search` が未収載 | `context_size` / `allowed_domains` / `location` を取る。**`allowed_domains` は検索結果のドメインフィルタであって、サンドボックスのネットワークドメイン規則ともコネクタ / MCP サーバーの制限とも別物** |

### 今回の最大の反省: `reconciled: true` は「そのページに誤りがない」ことを意味しない

上の Codex 側の誤り4件はすべて `codex-manual.md` と `config-file/config-reference.md` から出た。**どちらも `reconciled: true` が立っていたページである。**

スキルは未突合を「**誤りを抱えている可能性が高いページの在庫**」と定義しており、それは正しい。しかし**その裏返しとして「突合済みのページは済んだもの」として扱っていた**。実際には、突合はそのとき立てた問い（「このページに新しい事実はあるか」）に対して済んだだけで、**今回の問い（「このキーは何型か、非推奨ではないか」）は一度も立てていなかった**。

**これは Phase 0.5 の反省（「訂正済み」「収載済み」というラベルは次の回には何の保証にもならない）と完全に同じ骨格で、対象が「事実」から「ページ単位の突合ラベル」に変わっただけ**である。`reconciled` は**巡回の網羅性を測るための台帳**であって、**正しさの保証書ではない**。

**手順への反映**: 訂正のきっかけは「ページを読み直したこと」ではなく **`claims` が `mapping/codex-to-claude.md:328` の `[features] web_search = true` を挙げたこと**だった。つまり**誤りを見つける主経路は `reconciled` の消化ではなく `claims` / `selfcheck` の断定行検査**である。`reconciled` が 0 になっても `claims` は回し続けること。

### 併せて機能した検算（2回連続）

**「新規追加件数 ≤ 未突合の正味の減り」を立てたフラグ数ではなく正味差で測る規則（2026-12-24 導入）が、今回も自分を捕まえた。** 最初に突合済みとしてフラグを立てた13ページは**13件すべてが既に `true`** で、**正味の減りは 0** だった。規則が立てた数（13）で測る形のままだったら「13 件消化した」と報告して合格していた。そこから実際に在庫を3件（Codex `permissions.md` / `extend/mcp.md` / agentskills `quickstart`）消化して **69 → 66** にした。

### Phase 3.5: スキルエコシステム巡回（前回 2026-12-20）

- **anthropics/skills**: 212.5K stars（+5.1K）、**最終 push 2026-12-22**。`contents/skills` を実カウントして **19 スキル据え置き**を確認（＝push は既存スキルの改訂のみ）
- **openai/codex-plugin-cc**: 36.2K stars（+0.3K）、最終 push は 2026-07-08 のまま約5.5ヶ月停滞
- **agentskills.io**: 仕様バージョンは **1.0 のまま**（`specification.md` 本文に版数の明示なし）。**`name` の制約2点を追補** — **①`SKILL.md` の親ディレクトリ名と一致必須**、**②連続ハイフン不可**（`pdf--processing` は不正）。`metadata` は**文字列キー→文字列値のマップに限る**（任意構造ではない）。**ハーネス生成時の要点: スキルをリネームするときはフォルダ名と frontmatter の `name` を必ず同時に変える**

### 更新ファイル

- `specs/claude/mcp.md` — MCP 経由のファイルアクセス節を新設、`deniedMcpServers` の `serverCommand` の限界と allowlist の適用外経路3つを収載、決着済み疑義のラベルを引き下げ
- `specs/claude/configuration.md` — `blockReadsOutsideWorkingDirectories` に「MCP サーバーが開くファイルは制限しない」を追記
- `specs/claude/best-practices.md` — デスクトップ worktree セッションの設定ルート（例外あり）を収載
- `specs/claude/changelog.md` / `specs/codex/changelog.md` — 最終更新を 2026-12-27 に
- `specs/codex/configuration.md` — `web_search` の各モード定義と full access 下の既定、`tools.web_search`、`features.web_search*` 3件の非推奨、権限プロファイル / ネットワークプロキシが MCP に届かないこと
- `specs/codex/best-practices.md` — `[features] web_search = false` サンプルの訂正
- `specs/codex/commands.md` — `--search` ＝ `web_search = "live"` の決着と、`--web-search` の次回確認先の切り替え
- `mapping/shared-concepts.md` — §4 に両プラットフォーム共通の MCP 権限境界の対比表、Web 検索の full access 既定
- `mapping/codex-to-claude.md` — `[features] web_search` の非推奨を反映
- `kb/skills/_index.md` / `kb/skills/sources.md` — Phase 3.5 の結果
- `.claude/skills/patrol-docs/SKILL.md` — 今回の反省（`reconciled` は正しさの保証書ではない）

### 次回以降の TODO

- **`--web-search` の用法**: 本文ではなく **0.181.0 安定版リリース本体の PR 一覧**を見る（3回連続で本文未収載）
- **未突合 66 件**: Agent SDK 系8ページと `plugins/mods` 系が手付かず。**消化そのものより `claims` / `selfcheck` の断定行検査を優先する**（今回の反省）


## 2026-12-26 — 巡回: 新着ほぼゼロ。3回据え置かれた「管理された worktree」の検証観点を決着

### 回の規模

追跡 239 URL のうちハッシュが動いたのは 21 件（前回と**同数だが集合は異なる**。同数を見た時点で「中間結果がまったく変化しない場合もコードを疑う」規則に従い前回の `changed` 集合と突き合わせ、別物であることを確認した）。**実変更のある `.md` は `claude-projects.md` と `remote-control.md` の2件だけ**で、残り 19 件は HTML / GitHub API のノイズ。`llms.txt` は両ソースともバイト単位で同一（索引 449 / 未追跡 236 / `excluded` 差引後 **0**。パターン別の吸収内訳も確認し、設計中核ページの飲み込みなし）。**新リリースは両プラットフォームともなし**（Claude Code v2.1.358、Codex 安定版 0.180.0 のまま。Codex プレリリースは 0.181.0-alpha.22 まで進行）。**2回連続で新着が最も軽い回。**

**そのぶんを積み残しの消化に充てた。** 未突合は **75 → 69**（正味 −6）、新規追加は**ゼロ**。

### Phase 0: 前回導入した仕組みの検算 — PASS（通算4回連続）

`selftest` の4機構（`excluded` / `claims` / `recent` / `probes`）＋前回追加した `selfcheck` がすべて PASS。`selfcheck` の疑い5件はいずれも**前回記録済みの既知の偽陽性**で、再調査不要の判断が実際に機能した（出力に既知分を列挙しておく方式が効いた初めての回）。

### Phase 0.5: 前回収載した 27 件の再読 — `GONE` 0 件

`recent 2026-12-25 <W>/pages` で 27 行すべてが `OK`、`KEY?` 1 件（日本語見出しのため識別子なし）。**前回の反省に従い、`OK` でも「要確認」「次回確認」と自分で書き添えた行は本文を読み直した**（下記）。

### 自分で書いた「次回確認」の決着

| 項目 | 結果 |
|:--|:--|
| `--web-search` と既存 `--search` の関係 | **今回も本文未収載**。`codex-manual.md` のグローバルフラグ表にあるのは `--search` のみ（`web_search = "live"` と同義である旨まで記載）。**推測は specs に書かない**方針で注記のみ更新 |
| host feature policy のキー名 | **今回も本文未収載**。`config-reference.md` に `feature_policy` / `host_feature` / `release_stage` を含むキーは存在せず、あるのは `features.*` の個別トグル群のみ。次回は `enterprise/managed-configuration.md` を当たる |
| MCP 自動再試行の「機能削除の疑い」 | 2026-12-25 に取り下げ済み。今回も両ページに変化なし。**specs/claude/mcp.md の警報文に「以降この件を未決として扱わない」と明記して閉じた** |
| `/commit-push-pr` の削除（2026-11-03 の「次回巡回で要確認」。**7回分積まれていた**） | **削除で決着**。今回取得した全 239 本文のうち字面を含むのは `changelog.md` の過去リリース行3件のみで、`.well-known/search` のサイト横断検索でも changelog 以外に当たらない。specs/claude/skills-and-commands.md に「以降未決として扱わない」と明記 |

### 今回の最大の成果: 3回据え置かれた §8.1「検証観点」の決着

`specs/codex/configuration.md` §8.1 は 0.156.0 の worktree デフォルト有効化を受けて **「外側運用を既定とする従来方針は要再検証」** と書いたまま3回の巡回を越えていた。**積み残しを1枚めくるたびに成果が出るという4回連続の経験**に従って `environments/git-worktrees.md` を開いたところ、検証観点3点のうち2点が本文で決着した。

- **パス命名規約との衝突: なし**。管理 worktree は **`$CODEX_HOME/worktrees`**（リポジトリ外のホーム配下）に作られるので、本リポジトリの `../<repo>-wt-<branch>/` 規約と同居できる
- **後片付けの責任: Codex 側**。既定で最新 15 個を保持し、**チャットのアーカイブ時と上限超過時に自動削除**。削除前にスナップショットを保存するので復元できる。ピン留めチャットと進行中チャットは保護される
- **残る未決は submodule（`private/`）の初期化のみ** — 本文に記述がない。素の `git worktree` の挙動に従うなら未初期化のはずで、`docs/conventions.md` の `git submodule update --init --recursive` は引き続き必要と見ておく（**未検証であることを specs に明記した**）

あわせて **detached HEAD**（起点は選択ブランチの `HEAD`。未コミット変更も適用される）、**同一ブランチの二重チェックアウト不可**（公式の案内は Handoff で Local に移すこと）、**`.worktreeinclude`**（`.gitignore` された設定ファイルを管理 worktree にコピーさせるリポジトリルートのファイル。`AGENTS.override.md` は書かなくても自動コピーされる）を収載した。

### その他の収載・訂正

- **グローバルフラグ4件を新規収載**: `--strict-config`（**`config.toml` の未知フィールドをエラーにする。specs が追う「キーの新設・改名・削除」をハーネス側で検出する唯一の公式手段**で、Claude Code 側に同等物はない）/ `--local-provider`（**未指定だと対話的に尋ねられるため非対話実行では必須**）/ `--worktree` / `--not-so-yolo`（`--approve-for-me` の別名）
- **`--oss` の「（Ollama）」という断定を訂正**（実際は LM Studio と Ollama の2択）
- **`--approve-for-me` の実体を収載**（`on-request` ＋ `workspace-write` の組み合わせ、`--sandbox` / `--yolo` と競合）。**このフラグが明示的オプトインとして存在すること自体が、2026-12-25 の「自動承認レビューは既定」撤回の裏付けになる**
- **スラッシュコマンド `/config` / `/app` を新規収載**（従来 specs・mapping のどちらにもなかった。`/app` は既収載の `/apps`＝コネクタ閲覧とは別物）
- **機能成熟度ラベル5段階を新設**（specs/codex/commands.md §2.3.1）。`docs/philosophy.md` の「実験的機能は積極利用」が **Under development を含まない**ことの公式な根拠になる
- **`[tui]` の未収載キー群を収載**（specs/codex/configuration.md §8.1.2）。いずれも対話 TUI 専用で `codex exec` には効かないため、詳細は config-reference 参照に留めた
- **Claude 側の実変更2件**: `claude-projects` に**プロジェクト間の読み取りアクセス**が新設（既定オフ、Pro / Max / Ultra。**Always allow を選ぶと設定自体が恒久的にオンになる**。プロジェクトを機密の境界として使っている場合はデータ境界が変わる）／`remote-control` のデバイス登録フローの明確化（**登録は明示的な確認なしに起きうる**、18 時間後の再認証はパスキーが無ければ再サインイン、「未登録デバイスからは閲覧・操作できない」という旧記述は削除）

### 今回の反省: 0 件を見たとき、綴りの次に疑うべきは「ページの役割」

`--web-search` の裏取りで `learn.chatgpt.com/docs/reference/commands.md` を引いたところ **`--search` すら1件も当たらなかった**。ファイル名は正しく（`ls` で確認した）、ページも取得できていた。**原因はページの役割の思い込み**で、同ページは TUI のコマンド検索・タスク検索を扱うページであり **CLI フラグ表を一切持たない**。

**2026-12-24 の「使い捨ての `grep` が偽の 0 を返す」の2例目**だが、前回の原因が**ファイル名**の推測ミスだったのに対し、今回は**ページの役割**の推測ミスで、**`ls` でファイルの存在を確かめても検出できない**。助かったのは 0 を「おかしい」と思って同じ語をホスト全体に引き直したからにすぎない。

→ スキルに反映: **0 件のときは同じ語をそのホストの全本文に `grep -rln` で引き直す**（どのファイルにも無ければ本当に未収載、別ファイルに当たれば自分がページを取り違えている）。あわせて **`<ConfigTable client:load options={...} />` の JSX 参照は `.md` に展開されない**ため、**表が見当たらないのは表が無いのではなく JSX 参照のせいかもしれない**ことも記録した（Codex の `developer-commands.md` の `codex exec` オプション表がこれ）。

### 第4の取得経路を発見: Claude Code docs のサイト横断検索

`https://code.claude.com/docs/.well-known/search?q={query}` が**サイト横断検索を Markdown で返す**（各ページ冒頭の frontmatter 内 `agent.endpoint` に書かれている）。2026-12-20 に `agentskills.io` で見つけたのと同じ Cloudflare AI Search で、**`llms.txt` の索引を持つソースのうち Claude Code 側にもあると今まで気づいていなかった**。`learn.chatgpt.com` 側に同等のエンドポイントはない（404 を確認）。

**「どのページに書いてあるか分からない事実」の裏取りがクロールより速くなるだけでなく、上記の偽 0 問題を独立に検算する手段になる**（実際 `/commit-push-pr` の決着に使った）。スキルのソース表に記録。

### 更新ファイル

- `specs/codex/commands.md` — グローバルフラグ4件の新規収載、`--oss` の訂正、`--approve-for-me` の詳細、`/config` / `/app`、§2.3.1 機能成熟度ラベル、`reference/commands.md` に CLI フラグ表がない旨の手順注記
- `specs/codex/configuration.md` — §8.1.1 管理された worktree の実体、§8.1.2 `[tui]` の未収載キー、host feature policy のキー名が今回も未収載である旨
- `specs/codex/changelog.md` — 2026-12-26 の回の要約
- `specs/claude/changelog.md` — 2026-12-26 の回の要約（`claude-projects` / `remote-control` の実変更2件）
- `specs/claude/mcp.md` — MCP 自動再試行の警報を「以降未決として扱わない」と明記して閉じた
- `specs/claude/skills-and-commands.md` — `/commit-push-pr` の削除を決着
- `.claude/skills/patrol-docs/SKILL.md` — 0 件時にページの役割を疑う手順、JSX 参照の注意、Claude Code docs の検索エンドポイント
- `kb/update-history.md` — 本記録

### 次回以降の TODO

- **未突合 69 件の消化を継続**（100 件未満なので新規追加は正味の減りの範囲で可）。優先は `learn.chatgpt.com/docs/permissions.md` / `sandboxing.md` / `reference/settings.md` / `config-file/config-basic.md` / `config-file/environment-variables.md` / `agent-approvals-security.md`、Claude 側は `approvals-setup.md` / `agents.md` / `plugins/relevance.md`
- **host feature policy のキー名**を `enterprise/managed-configuration.md` で確認する
- **管理された worktree と submodule の関係**（本文に記述が現れるか、または実機検証）
- `--web-search` の本文収載を引き続き確認する

---

## 2026-12-25 — 巡回の自己評価

`logs/evaluations/2026-12-25-patrol-docs-feedback.md` に記録。**今回の反省の中心は「`recent` の `OK` を決着の根拠にしてしまう構造」**で、これまでの検算がすべて「0 件一致を疑う」形だったのに対し、**今回の失敗モードは照合が通ってしまう側**にあった。あわせて「まず `specs/` 内で裏を取る」を散文で書いたため5回素通りした件（→ `selfcheck` としてコード化）、一次情報を要約セクションだけで打ち切った件、削除を疑ったあとの決着手順が無かった件を記録。反省はいずれも `.claude/skills/patrol-docs/SKILL.md` に反映済み。

---

## 2026-12-25 — 巡回: 前回収載した Codex の既定挙動を撤回。mapping/ の誤り 11 件を訂正

### 回の規模

追跡 239 URL のうちハッシュが動いたのは 21 件、**そのうち実変更のある `.md` は2件だけ**（`code.claude.com/docs/en/changelog.md` と `desktop-ios-simulator.md`）。`llms.txt` は**両ソースともバイト単位で同一**で索引への増減なし（索引 449 / 未追跡 236 / `excluded` 差引後 **0**）。Codex 側は `.md` の実変更ゼロ、安定版も 0.180.0 のまま。**新着としては通算でもっとも軽い回**。

**そのぶんを積み残しの消化と自リポジトリ内の矛盾の解消に充てた。** 未突合は **79 → 75**（正味 −4）。

### Phase 0: 前回導入した仕組みの検算 — PASS（通算3回連続）

`selftest` が検算する機構は4つ（`excluded` / `claims` / `recent` / `probes`）とも PASS。`excluded` は 236 件の未追跡を全吸収し、パターン別の内訳も確認して設計中核ページを飲み込んでいないことを確かめた。

**`recent` に本文ディレクトリ引数を追加した。** 既定の `.patrol-cache/md/` は**前回巡回時点の本文**なので、撤回の判定に使うと「前回も今回も載っている」しか言えない。巡回中は今回取得した `pages/` を渡す（`recent 2026-12-24 <W>/pages`）。

### Phase 0.5: 前回収載した 21 件の再読 — 識別子照合では 0 件、しかし実際には1件が誤りだった

`recent 2026-12-24` は **21 行すべてを `OK`**（`GONE` 0 件 / `KEY?` 1 件）と判定した。`KEY?` の1件（`EndConversation` の提供条件から VS Code 拡張パネルが外れた件）は人手で確認し、現行本文でも維持されていた。

**しかし `OK` のうち1件は、主張の向きが誤っていた。** → 下記「最大の反省」。

### 今回の最大の反省: `recent` の識別子照合は「撤回検出の下限」であって「主張の正しさ」を見ていない

**撤回した事実**: 2026-12-24 に `specs/codex/configuration.md` へ「**eligible な `workspace-write` セッションが automatic approval review を既定にする**（0.180.0 / #68884）」を収載し、「**`-s workspace-write` で回している既存の非対話ハーネスは、フラグを変えていなくても承認の通り方が変わりうる**」という警告まで書いた。**これは CLI には当てはまらない。**

公式本文は**2ページが一致して CLI の既定は手動レビューのままだと明言**している:

- `config-file/config-reference.md` の `approvals_reviewer`: 「**The CLI uses `user` unless configuration or policy overrides it. On desktop, Codex defaults to `auto_review`**」
- `sandboxing/auto-review.md`: 「**The CLI asks you to review requests unless your configuration or a managed policy selects another reviewer**」

#68884 が変えたのは**デスクトップ（ChatGPT アプリ）側の既定**である。

> **学び①（判断の誤り）**: 前回は**同じ行に「本文は逆のことを書いており changelog と真正面から食い違っている（次回要確認）」と自分で疑義を書き添えたうえで、changelog 1行の側を本文として採用した**。**公式本文2ページが一致していて changelog の要約1行だけが食い違うなら、本文を採る。** changelog の要約は製品横断で書かれており、CLI / デスクトップの区別が落ちる。

> **学び②（仕組みの限界）**: この誤りは `recent` で **`OK`** と判定された。`approvals_reviewer` という識別子は本文に存在するからである。**識別子の生存確認は「節ごと消えた」ことしか捕まえられず、「主張の向きが反転した」ことは捕まえられない。** 0 件一致を疑う手順を4回積み上げてきたが、**今回の失敗モードは「照合が通ってしまう」側**だった。→ **自分で「要確認」と書き添えた行は、識別子照合が `OK` でも必ず本文を読み直す**ことを Phase 0.5 の手順に加えた。

### 反省2: 「specs/ 内だけで反証できる誤り」が5回の巡回を素通りしていた → 判定をコードに移した

2026-12-20 に「Web 検索は Claude 側になし」という誤りを見つけたとき、反証は `specs/claude/tools.md` に3箇所あり**外部取得は一切不要だった**。そこで「**まず `specs/` 内で裏が取れないかを先に見る**」という手順を書いたが、**散文のままだったため機能せず、今回同じ原因の誤りが5件まとめて出た**（`/copy` / `/statusline` / `/export` / `/btw` / `mcp_tool` ハンドラ / `async`）。

> **学び**: これは `excluded` の不発 / `claims` の完全一致 / `recent` のマーカー漏れ / 使い捨て `grep` の偽 0 と**同じ失敗モードの5例目**で、**対象が「散文で書いた照合手順」であることまで前回と同じ**。スキルに「〜を先に見る」と書いた時点で解決したことにしていた。

→ **`scripts/patrol-triage.py selfcheck` を追加した。** `mapping/` の「相手側になし」断定行について、主題セルのバッククォート識別子が**反対側の `specs/` に載っていないか**を機械的に照合する。

**この機構も、追加した直後に2度 MISS を出して自分のバグを捕まえた**:

1. `probes()` が先頭の `/` を剥がすことを忘れ、回帰ケースを `/copy` の形で書いていた
2. 最初の実装は剥がした形での部分一致だったため、`codex` / `command` / `sandbox` / `memory` のような一般語がどこにでも当たり**24 件中 10 件以上が偽陽性**になった → バッククォートごとの完全な字面に変更して 10 件に圧縮

**さらに回帰ケース自体を作り直した。** 当初は「live な `mapping/` に `/copy` 行が残っていれば挙がること」で固定したが、**その行を訂正した瞬間に MISS になった**。**直したら壊れる回帰ケースは回帰ケースではない** — データではなく**判定関数を合成行で試す**形に変えた（反証ありで挙がる / 反証なしで挙げない / 否定していない行は対象外、の4ケース）。

### 訂正した `mapping/` の誤り 11 件

| 行 | 従来 | 実際 | 反証の在処 |
|:--|:--|:--|:--|
| `claude-to-codex:368` プラグインシステム | 対応なし（概念なし） | **あり**。ChatGPT と Codex が単一の universal plugin directory を共有し、**Codex CLI にもプラグインブラウザがある**（IDE 拡張のみ非対応） | 外部（`plugins.md`）＋ 自リポジトリが既に `codex-plugin-cc` を参照 |
| `claude-to-codex:117` `$ARGUMENTS` | 対応なし | **あり、かつ Codex の方が広い**（`$1`〜`$9` / `$ARGUMENTS` / 名前付き `$KEY` / `$$` / `argument-hint`）。対応先はスキルではなく**カスタムプロンプト** | 外部（`custom-prompts.md`） |
| `claude-to-codex:144` `/export` | 対応なし | **あり**（0.148.0+。会話全体を Markdown へ） | **`specs/codex/commands.md` に収載済みだった** |
| `claude-to-codex:156` `/btw` | 対応なし | **あり** | **`specs/codex/commands.md` に「Claude Code の `/btw` と同名・同趣旨」と明記されていた** |
| `codex-to-claude:222` `/copy` | 対応なし | **あり**（＋ `copyFullResponse` 設定） | **`specs/claude/configuration.md`** |
| `codex-to-claude:235` `/statusline` | 対応なし | **あり**（自然言語で構成。`statusline-setup` サブエージェント） | **`specs/claude/skills-and-commands.md`** |
| `codex-to-claude:239` `/feedback` | Claude にフィードバック送信機能なし | **言い過ぎ**。削除されたのは `SendFeedback` ツールとドラフトキューで、**ユーザー起点の送信は `/bug`（エイリアス `/share`）として存続** | **`specs/claude/tools.md`** |
| `codex-to-claude:166` + `shared-concepts:246` `mcp_tool` ハンドラ | 相当なし / Codex 固有 | **共通**。Claude も `type: "mcp_tool"` を持つ（5種のハンドラの1つ） | **`specs/claude/hooks.md`** |
| `codex-to-claude:167` + `shared-concepts:249` `async` | 相当なし / Codex 固有 | **共通**。Claude も `"async": true`（command 限定）。**ガード用途に使えない制約まで同じ** | **`specs/claude/hooks.md`** |
| `shared-concepts:204-206` `allowed-tools` / `context: fork` / 動的コンテキスト | **未確認** ×3 | **いずれも Codex 側になし**と確定（カスタムプロンプトのフロントマターは `description` と `argument-hint` の2キーのみ） | 外部（`custom-prompts.md`） |
| `codex-to-claude` `/fast` | — | **補足**: Codex には `/ultrafast` もあり**こちらは Claude 側に相当なし** | 外部（`speed.md`） |

**11 件中 6 件は外部取得が一切不要で、自リポジトリ内で真正面から矛盾していた。**

### 新規収載

- **Codex のカスタムプロンプト（`specs/codex/commands.md` §1.8）** — `~/.codex/prompts/<name>.md`、`/prompts:<name>` で起動、`description` / `argument-hint` フロントマター、`$1`〜`$9` / `$ARGUMENTS` / 名前付き `$KEY` / `$$`、**トップレベルの `.md` のみ走査**、**反映に再起動が必要**。**公式は非推奨としスキルへの移行を案内**（明示呼び出し必須・リポジトリ共有不可が理由）。**この機構は specs にも mapping にも1行も無かった**一方で、mapping は `$ARGUMENTS` を「対応なし」と断定していた
- **`/ultrafast`（`specs/codex/commands.md`）** — GPT-6.2 Astra / 対応版 Sol、**Standard の最大 4.5 倍**。あわせて `/fast` の記載を訂正（従来の「`/fast [on|off|status]`」「GPT-5.4」はどちらも裏が取れず陳腐化。実際は**同じコマンドを再度打つと Standard に戻り、選択は CLI が保存される**）
- **0.180.0 の新規 `codex exec` フラグ名** — `--service-tier`（#68914）/ `--approvals-reviewer`（#68935）/ `--web-search`（#68944）。**前回は「フラグ名は changelog に記載がない」と記録して1行に畳んでいたが、同じ GitHub リリース本体の PR 一覧セクションに名前がそのまま書かれていた**（要約セクションだけ読んで打ち切った＝2026-12-17 の「ステータスコード単体を結論の根拠にしない」と同型）。メモリ読み取り制御（#68947）だけは PR 一覧にも名前がなく未特定
- **v2.1.358（2026-12-24）** — Windows の auto モードが Git Bash の「対象を書き出さない `rm`」（`cd out && rm -rf *`）を確認・拒否ではなく検査するよう改善
- **iOS Simulator のデバイスアクセスで渡るデータ** — 「スクリーンショットに加えて**画面上の要素のテキストなどのアプリのデバッグデータ**」が Claude に渡るという一文が追加。`disableMobileSimulatorTools` の項に収載

### 決着させた前回の警報: MCP の自動再試行は機構が健在

2026-12-24 に「`errors` ページから『安全と宣言されたツールは自動で1回再試行する』の一文が削除された＝**機能削除の疑い**」として記録し、次回の両ページ再確認を TODO にしていた。**今回決着した: 機構は失われていない。** `mcp` ページの「Mark tools that are safe to call twice」節は健在で「Claude Code can repeat such a call ... once, on a new connection」と明記しており、`errors` 側の記述は**再試行されなかった場合のエラー説明**なので**両者は矛盾していない**。削除された一文は因果のクロスリファレンスであって機構の宣言ではなかった。**`idempotentHint` / `readOnlyHint` を付けた前提は維持してよい。**

> **手順上の教訓**: 前回は `errors` ページの `-` 側だけを見て結論した。**削除された一文が「機能の宣言」か「他ページへの説明的な言及」かは、その機能を一次に定義しているページを読まないと決まらない。** 削除を検出したら、一次定義ページの特定と読解までを1セットにすること。

### 次回以降の TODO

- **changelog 先行のまま本文未収載**（毎回 `grep -rl` で本文入りを確認し、入ったら注記を外す）: Codex 0.180.0 の `--effort` / `--verbosity` / `--reasoning-summary` / `--service-tier` / `--approvals-reviewer` / `--web-search`、メモリ読み取り制御（#68947、**フラグ名自体が未特定**）、host feature policy のキー名
- **Phase 0.5 で優先的に読み直す行**: 今回「撤回」「決着」「訂正」と書いた行すべて。**とくに `specs/codex/configuration.md` の auto-review 撤回注記**（一度反転した箇所は再反転しやすい）
- **未突合 75 件の消化**。3回連続で「積み残しを1枚めくるたびに specs の誤りが出る」状態が続いており、今回も4枚めくって**11 件の訂正と2件の新規収載**が出た。**新規ページ追加はゼロに保ち消化に専念する**（索引突合は実施済み、`excluded` 差引後 0 件）
- `--web-search` と既存の `--search` の関係（本文未収載）

---

## 2026-12-24 — 巡回の自己評価と patrol-docs スキルへの反映

`logs/evaluations/2026-12-24-patrol-docs-feedback.md` に自己評価を記録し、`.claude/skills/patrol-docs/SKILL.md` と `scripts/patrol-triage.py` に反映した。

### 今回の最大の学び: 「仕組みをスクリプトに置いた」だけでは足りず、その出力を使う側の作業も検算が要る

前回 `recent` をスクリプトに置いたのは正しかった。**しかしその出力を使う側の作業を散文（「挙がった行を `diff` で確認する」）のままにしていた。** 結果、26 行の再確認を**その場で手打ちした `grep -c` 15 本**でやり、**2本が偽の `0` を返した**——原因は事実の撤回ではなく**自分のファイル名の推測ミス**だった。

> **学び**: これは `excluded` の不発 / `claims` の完全一致 / `recent` のマーカー漏れと**同じ失敗モード**で、**対象が「貼られたスニペット」から「その場で書く使い捨てのコマンド」に変わっただけ**。**使い捨てだからこそ誰も検算しない。**

→ **`recent` を「列挙」から「照合」に拡張**。行から設定キー・環境変数・ツール名・スラッシュコマンド・CLI フラグを抽出し、`.patrol-cache/md/` 全体に照合して**本文に1つも見つからない行を `GONE` として出す**。ファイル名を人間が推測する余地をなくした。

**`selftest` に `probes` の回帰ケースを固定したところ、追加したその場で MISS を出し、自分の新しいバグ（スラッシュコマンドと CLI フラグを識別子として拾えていなかった）をその回のうちに捕まえた。** 回帰ケースを「それが防ぐはずだった実際の失敗」で固定する方針が、導入と同時に効いた実例。**`selftest` が検算する機構は4つになった**（`excluded` / `claims` / `recent` / `probes`）。

### 反映した反省2: 数値ルールの計測対象を「立てたフラグの数」から「正味の減り」へ

未突合の数値ルールを「`reconciled: true` にした件数」で測っていたため、**29 件にフラグを立てたうち 22 件は既に `true`、正味の減りは7件**という空振りに気づかないまま「29 件突合した」と報告しかけた。**ルールが守らせたいのは赤字の解消なのに、報告だけで合格してしまう形になっていた。**

→ `targets` が `unreconciled_at_last_patrol` との差を出すようにし、**規則の計測対象を未突合件数の前後差に変更**。

### 反映した反省3: 「excluded 差引後 0 件」という出力は危険信号として機能しない

今回は規則に従って内訳を掘り、**初めて「コードは正しかった」という結論**になった（偽陽性にも耐える手順だと確認できた）。**ただし出力自体は「0」としか言わず、掘れたのは規則を覚えていたから**にすぎない。

→ **`untracked` が常にパターン別の吸収内訳を出す**ようにした。

### 積み残しの自己評価

- **`mapping/` の断定 102 件の棚卸しが4回連続で未着手**。通算15件の誤りが出続けており、残りにも誤りがあると見るのが自然
- **2027-01〜02 の期限棚卸しも4回連続の持ち越し。advisor 停止（2027-01-05）まで2週間を切った**
- **未突合 79 件**。「積み残しを1枚めくるたびに specs の誤りが出る」が3回連続しており、**在庫そのものがリスク**

### 更新ファイル

- `.claude/skills/patrol-docs/SKILL.md`（Phase 0.5 の手順、数値ルール #10、`untracked` の注記、`selftest` の説明）
- `scripts/patrol-triage.py`（`recent` の照合化、`probes()` 新設、`untracked` の内訳出力、`targets` の前後差表示、`selftest` の回帰ケース追加）
- `.patrol-cache/url-metadata.json`（`unreconciled_at_last_patrol` を新設。gitignored）
- `logs/evaluations/2026-12-24-patrol-docs-feedback.md`

## 2026-12-24 — 公式ドキュメント巡回（Claude Code v2.1.356 / v2.1.357、Codex CLI 0.180.0）

### Phase 0: 前回導入した仕組みの検算 — 3回連続 PASS

`python3 scripts/patrol-triage.py selftest` → **PASS**（`excluded` 126 パターン全一致 / `claims` 断定行 102 件・回帰ケース「検索」2 ファイル / `recent 2026-12-22` 20 行・6 ファイル）。
**`recent` は今回が初の実戦投入**で、Phase 0.5 として機能した（下記）。

### Phase 0.5: 前回収載した事実の読み直し — 26 件中 1 件が再反転

`recent 2026-12-23` が挙げた 26 行を今回取得した `.md` と突合した。**25 件は現行本文でも正しい**ことを確認（`sandbox.filesystem.ask` / `fastMode` / `cryptanalysis` / effort ショートカット / `ListConnectors` ほか新ツール4件 / 一発タスクの 90 秒 / `enforceAvailableModels` / PR Steward の未レビューマージ / 環境変数2件、および「agent-teams のモデル固定保証が削除された」ことの再確認）。

**1 件が反転していた**: **MCP ツールのパラメータ指定 deny / ask ルールは、設定ファイルに書ける**。
2026-12-20 巡回で「設定ファイルには書けず `--disallowedTools` 専用」と**訂正したと記録した内容そのものが誤り**で、今回 `permissions` 本文に `Match a parameter on an MCP tool` 節が新設された。

> **学び**: **一度反転した箇所は再反転する**という Phase 0.5 の前提が、導入の翌回に実証された。しかも反転したのは**「訂正した」と記録した行**で、これは 2026-12-23 の反省とまったく同じ骨格である。**「訂正済み」ラベルの無保証性は、2回続けて同じ形で現れた。**

### Phase 1: 回の重さは changelog では測れない（3回目の実例）

- **索引**: Claude 側 `llms.txt` は前回とバイト単位で同一。Codex 側は1ページ追加・1行改稿のみ。**未追跡 236 件は `excluded` 差引後 0 件**（100% 除外のため、スキルの規則に従い**まず自分の判定コードを読んで**各パターンの吸収内訳を確認し、over-broad なパターンがないことを検証した）
- **changelog**: v2.1.356 / v2.1.357 とも **"Bug fixes and reliability improvements" のみ**
- **しかし `.md` は 45 ページが変化**し、**今回の最重要事項（MCP パラメータルールの再反転、背景待ちタイムアウトの意味反転、MCP 自動再試行の記述削除）はどれも changelog に1行も現れていない**

> **学び**: 「`.md` の変化件数で測る」は 2026-12-22 に入れた規則で、**今回で3回連続その通りになった**。changelog が1行でも本文は 45 ページ動く。

### Phase 2: 収載・訂正した事実

**Claude Code（specs/claude/）**

| 事実 | 性質 | ファイル |
|:--|:--|:--|
| MCP ツールのパラメータ指定 deny / ask は**設定ファイルに書ける**（v2.1.352+）。一致は**大文字小文字無視・リストは1要素一致・オブジェクト値は値を照合せず適用**。読み飛ばしは**サーバー全体 / ツールパターン / 括弧付き allow** のみ | **再反転** | configuration.md |
| `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` の 10 分は**「直近ターンからの経過」**（「連続アイドル」ではない） | **意味の反転（通算2回目）** | configuration.md |
| `errors` 本文から「安全と宣言したツールは自動で1回再試行する」の一文が削除。**`mcp` ページ側は未変更で食い違い** | **機能削除の疑い** | mcp.md |
| セッションのアーカイブ（`Ctrl+E` / `Ctrl+S`）。**`--continue` はアーカイブ済みをスキップ**。保持期間スイープは適用される | 新機能 | best-practices.md |
| `--strict-mcp-config` は**組み込み `claude-artifacts` を排除しない** | 新規収載 | mcp.md |
| `sandbox.allowUnsandboxedCommands: false` の効き方が**値のソース依存**に | 限定 | configuration.md |
| `sandbox.excludedCommands` が「runs」→「**can** run unsandboxed」に | 弱化 | configuration.md |
| `/sandbox` から「No sandbox」が消える条件（managed `allowManagedDomainsOnly` ＋ user の `sandbox.enabled`）。**戻すと全プロジェクトに波及** | 新規収載 | configuration.md |
| 分類器レビューの `false` は**クラウドセッションで無視されうる** | 新規収載 | configuration.md |
| `worktree` 型に `location`。**スコープ `Any file` の例外** | 新規収載 | configuration.md |
| `EndConversation` の提供外から**VS Code 拡張パネルが削除**。条件全体が「In the CLI」に限定 | 挙動変更 | tools.md |
| 未読ファイル上書きに**作業ディレクトリ外の但し書き** | 限定 | tools.md |
| auto モードの `updatedInput` 単独返却の拒否が「**サーバー審査が変更後入力をカバーしていないとき**」に限定 | 限定 | hooks.md |

**Codex CLI（specs/codex/）** — 0.180.0 の5点はいずれも**changelog 先行**（公式本文は未収載、または逆の記述）

| 事実 | 備考 |
|:--|:--|
| `codex exec` / `codex review` に **`--effort`**（ローカル限定で `--verbosity` / `--reasoning-summary`） | 非対話の推論レベル指定が初めてフラグ化 |
| eligible な `workspace-write` が**自動承認レビューを既定に** | **`sandboxing/auto-review.md` 本文は逆のことを書いている** |
| 長時間 MCP タスクの追跡と進捗表示 | Claude の MCP events とは別機構 |
| Linux サンドボックスのシンボリックリンク / バインドマウント越え修正 | **0.180.0 未満では `allowRead` 迂回が塞がっていない** |
| managed settings の host feature policy 強制 | 設定レイヤーのマージ前に適用 |
| **`--output-schema` の説明が誤りだった**（「ツール出力を検証」→「**最終応答を JSON Schema に適合させる**」） | 積み残し `non-interactive-mode.md` の突合で発見。**Claude 側に相当なし** |

**mapping/** — 訂正の前後に `claims` を実行（スキルの必須手順）。`claims effort 推論 reasoning` と `claims mcp パラメータ disallowedTools` を回して3行を更新。

- `claude-to-codex.md:146` `/effort` → `codex exec --effort` / `codex review --effort`（0.180.0+）を追記
- `claude-to-codex.md:261` 「Codex はプッシュ通知非対応」→ **限定**。Claude の MCP events（サーバー発・購読型・作業の起点）と Codex の進捗表示（自分が呼んだツールの進捗のみ）を区別して記述
- `shared-concepts.md:145` 推論レベル行に非対話フラグを追記

### Phase 3.5: スキップ

`kb/skills/_index.md` の `last_patrol: 2026-12-20` が7日以内のため。

### 次回以降の TODO

1. **【最優先】MCP 自動再試行の2ページ食い違いを決着させる**: `errors` は一文削除、`mcp` は `idempotentHint` の節が残存。どちらが現行挙動か
2. **【最優先】Codex 0.180.0 の changelog 先行5件の本文入りを確認**: `reference/commands.md`（`--effort` / `--verbosity` / `--reasoning-summary` とサービスティア等4フラグの名前）、`agent-approvals-security.md` と `config-file/config-reference.md`（`workspace-write` の自動承認レビュー既定化と「eligible」の条件）、`app-server.md`（MCP タスク進捗）、managed configuration（host feature policy のキー名）
3. **`mapping/` の断定 102 件の棚卸しが4回連続で未着手**。「取得した領域に絞る」方式で通算15件の誤りが出続けており、残りにも誤りがあると見るのが自然
4. **2027-01〜02 の期限棚卸しが4回連続の持ち越し。最初の期限（advisor 停止 2027-01-05）まで2週間を切った**
5. **未突合 79 件**（前回 86 件）。今回は新規追加ゼロ・29 件突合で規則は満たしたが、**正味の減りは7件**にとどまった

### 更新ファイル

- `specs/claude/configuration.md`（6箇所）、`specs/claude/mcp.md`（2箇所）、`specs/claude/tools.md`（2箇所）、`specs/claude/hooks.md`、`specs/claude/best-practices.md`、`specs/claude/changelog.md`
- `specs/codex/configuration.md`（4箇所）、`specs/codex/commands.md`（2箇所）、`specs/codex/changelog.md`
- `mapping/claude-to-codex.md`、`mapping/shared-concepts.md`
- `kb/update-history.md`

## 2026-12-23 — 巡回の自己評価と patrol-docs スキルへの反映

`logs/evaluations/2026-12-23-patrol-docs-feedback.md` に自己評価を記録し、`.claude/skills/patrol-docs/SKILL.md` と `scripts/patrol-triage.py` に反映した。

### 今回の最大の学び: 「公式に収載された事実」は翌日に撤回されうる

前回・前々回に収載した事実のうち**2件が 1〜2 日で反転していた**。片方は**自分が前回収載したばかりの行**（一発スケジュールタスクの前倒し幅の拡大が翌日に撤回）、もう片方は**前回「訂正した」と誇らしく記録した行**（v2.1.353 の `SubagentStop` 変更が v2.1.354 で `Reverted`）。

**2026-12-16 巡回に既に「specs にバージョン注記付きで書いた事実は反転し得る」と書いてあった。** 正しい反省だったが、**そのときの実例が数ヶ月単位の反転だったため「たまに起きること」として扱っていた**。**反転は次の回に起きうる。**

> **学び**: 「訂正済み」「収載済み」「確認済み」というラベルは、次の回には何の保証にもならない。**これは Phase 0 の反省（「構造で担保した」仕組みは次の回に動かすまで担保されていない）と完全に同じ骨格**で、**対象が「仕組み」から「事実」に変わっただけ**である。
>
> 今回気づけたのは `md/` キャッシュとの `diff` を取ったからだが、**運の要素が大きい**。64 件の変化ページを読む過程でたまたま目に入っただけで、**手順としては存在しなかった**。変化ページが 200 件ある回なら見落としていた。

→ **`scripts/patrol-triage.py` に `recent <YYYY-MM-DD>` サブコマンドを追加**し、**スキルに Phase 0.5「前回収載した事実を読み直す」を新設**した。specs / mapping から「`<日付> 巡回`」マーカーの付いた行を列挙する。**収載時に日付マーカーを書く慣習が既にあったため、それがそのまま「その日に収載した事実の索引」として使えることに気づいたのが設計上の収穫。** 実行すると 2026-12-22 分は **20 件 / 6 ファイル**が挙がり、**撤回された行が先頭付近に出た**。

**`selftest` に回帰ケースを固定**: `recent 2026-12-22` が5行以上・2ファイル以上から挙がらなければ FAIL。**`selftest` が検算する機構は3つに増えた（`excluded` / `claims` / `recent`）が、3つとも「0 件一致が、対象が無かったのか抽出が壊れているのか区別できず黙って素通りする」という同じ失敗モードを持つ**ため、いずれも実在サンプルで件数の下限を検査する形にしてある。

### 反映した反省2: 「対になる概念」の片方しか見ていなかった

`claims` が捕まえた2件は **`/fast`** と **`/effort`** で、**推論の深さ・速さを調整するという同じ目的の対になる機能が、両方向のマッピングで「相手にはない」と書かれていた**。前回の反省「訂正は1ファイルで閉じない」の裏返しで、**同じ主題が「対になる別の行」として存在し、キーワードが違うため片方を見ても他方に辿り着かない**。→ `claims` に対になる概念までキーワードを広げて渡すことをスキルに追記した。

### 積み残しの自己評価

- **`mapping/` の断定 102 件の棚卸しが3回連続で未着手**。「取得した領域に絞る」方式で毎回1〜5件（通算12件）の誤りが出続けており、**残り 102 件にまだ誤りがあると考えるのが自然**。この方式は**誤りの発見を「たまたまその領域のページが変化するか」に依存させている**
- **2027-01〜02 の期限棚卸しも3回連続の持ち越しで、最初の期限まで2週間を切った**。さらに今回**「Opus 5.6 への移行で保存済み effort 指定が外れる」という、期限ではなく既に効いている変更**が加わった

### 更新ファイル

- `scripts/patrol-triage.py` — **`recent` サブコマンドを追加**（日付マーカー付きの収載行を列挙）。`selftest` に回帰ケースを固定
- `.claude/skills/patrol-docs/SKILL.md` — **Phase 0.5 を新設**、Phase 0 の記述を更新（検算機構が3つに増えたことと共通の失敗モード）、Phase 2 の `claims` 手順に「対になる概念まで含める」を追記、**収載時の日付マーカーを必須化**
- `logs/evaluations/2026-12-23-patrol-docs-feedback.md` — 自己評価
- `kb/update-history.md` — 本エントリ

---

## 2026-12-23 — 公式ドキュメント巡回

### 巡回の前提

前回巡回（2026-12-22）からの差分巡回。取得 229 URL。**v2.1.354（2026-12-21）という Opus 5.6 / Sonnet 5.6 を追加した大型リリース回**で、`.md` は 64 件が変化（HTML ノイズ群のハッシュ変動を含む）、無変更 165 件。

**索引突合**: Claude `llms.txt`・Codex `learn.chatgpt.com/llms.txt`・`agentskills.io/llms.txt` の**3索引ともバイト単位で前回と同一**（索引 457 ページ / 追跡 229 / 未追跡 248 → `excluded` 差引後 10）。

**バージョン**: Claude Code **v2.1.354（2026-12-21）＋ v2.1.355（2026-12-22）**、Codex **安定版 0.179.0 のまま**（プレリリースは 0.180.0-alpha.28 まで）。**Codex は `.md` の実変更がゼロ**。

### Phase 0（前回導入した仕組みの検算）: `selftest` は PASS

冒頭で `scripts/patrol-triage.py selftest` を実行し **PASS**（展開後パターン 126 件、既知サンプル6件すべて除外、`claims` の回帰ケース「検索」も2ファイルから一致）。**Phase 0 が「前回直したものが今回も動く」を確認できたのは2回連続**、スクリプトが自分のバグを捕まえた回数は通算3回のまま（今回は新規バグなし）。**判定ロジックをスキルのスニペットではなくスクリプトに置く方針は維持**。

**数値ルールの遵守**: 未突合 96 件（100 件未満）だったため、前回 TODO 1 で解禁した**未追跡 10 件を追跡対象に追加**。今回 `reconciled: true` にしたのは 20 件なので **新規追加 10 ≤ 突合 20 で規則を満たす**。結果 **未突合 96 → 86 件**（3回連続の減少）。

### 今回の最大の学び: 「公式に収載された事実」は翌日に撤回されうる

**2026-12-22 巡回で収載した事実のうち2件が、1〜2日で反転していた。**

| 収載した日 | 収載内容 | 今回判明したこと |
|:--|:--|:--|
| 2026-12-22 | 一発スケジュールタスクの前倒し幅が「`:00`/`:30` に最大 90 秒」→**「0/15/30/45 分に最大 5 分」へ拡大**された | **翌日の本文で元の「`:00`/`:30` に最大 90 秒」に戻されていた**。拡大は1日で撤回 |
| 2026-12-20 | v2.1.353 で `SubagentStop` が `SubagentHandback` 経由のレポートを読め・ブロックできるようになったので**「`tool_input.message` で読む回避策は不要」** | **v2.1.354 の `Reverted` で撤回**。回避策は不要どころか**恒久的な正式手段**だった。specs に2日間、誤った「不要」が残っていた |

> **学び**: 2026-12-16 巡回に **「specs にバージョン注記付きで書いた事実は反転し得る」** という反省を既に書いていた。そのときの例（`InstructionsLoaded`）は**数ヶ月単位**での反転だったため、「たまに起きること」として扱っていた。**今回わかったのは、反転は次の回に起きうるということ**である。しかも**片方は自分が前回収載したばかりの行**で、**もう片方は前回「訂正した」と誇らしく記録した行**だった。
>
> **なぜ気づけたか**: `.patrol-cache/md/` との `diff` を取ったため。**撤回は `-` 側に現れる**（`best-practices` では行の置換、`agent-teams` では一文の削除）。2026-12-18 巡回の反省「**機能の削除は diff の `-` 側に現れる**」が、今回は「**自分の前回の収載の撤回**」という形で効いた。
>
> → **「前回の巡回で収載した事実」は、次の回に最優先で diff 確認する対象である。** 新機能を追うのと同じ重みで、**自分が先週書いた行が今も正しいか**を見ること。Phase 0 が「前回導入した仕組みを動かす」なら、これは「**前回収載した事実を読み直す**」に相当する。

### 「対応なし」「断定形」の検査（必須手順）: 2件の誤りを訂正

**TODO 3 に従い、訂正作業の前に `claims` を実行した記録を残す**（前回「追加したが使われていない」ことを反省した手順）。実行したのは `claims managed 権限 permissions` / `claims model モデル effort` / 訂正後の `claims fast Fast`。

| 箇所 | 従来の記述 | 実際 |
|:--|:--|:--|
| `mapping/codex-to-claude.md:218` | `/fast` → **「対応なし。Claude に Fast モード切替なし。`/effort` で推論レベルを調整」** | **Claude Code にも `/fast` がある**（`fastMode` 設定を書き換える）。`specs/claude/configuration.md` に詳細が収載済みで**自リポジトリ内で矛盾していた**。ただし対応モデルは限られ、**Opus 5.6 は Anthropic API では fast mode 一般提供外** |
| `mapping/claude-to-codex.md:146` | `/effort` → **「対応なし。代替: `config.toml` の `model_reasoning_effort`」** | **Codex の `/model` がモデルと推論レベルを同じピッカーで扱う**（`specs/codex/commands.md`）。レベルは `minimal`〜`xhigh` ＋ `max` / `ultra`。「設定ファイルでしか変えられない」は誤り |

**2件とも外部取得なしで `specs/` 内の突合だけで判明した**（「まず specs 内で裏を取る」手順が4回連続で機能）。また**どちらも `/fast` と `/effort` という対になる概念**で、**前回の反省「訂正は1ファイルで閉じない」の裏返し——「対になる概念の片方だけ見ていた」**という形の穴だった。訂正後に `claims fast` を回し、残る断定行が訂正済みの1件だけであることを確認した。

### 検出した変更（ハーネス設計に効くもの）

**セキュリティに直結する4件を最優先で収載した。**

1. **（最重要）Opus 5.6 / Sonnet 5.6 が既定モデルに** — 1M コンテキスト、Opus 5.6 は $4/$20、Sonnet 5.6 は $2/$10 per Mtok。**Enterprise だけは Opus 5.5 のまま**で管理者許可が要る。**ハーネスに直接効くのは3点**: ①**保存済み effort / オートコンパクトウィンドウが引き継がれない**（5.6 は `medium` 開始。**モデル別 `modelSettings` に effort を固定している設計は指定が外れる**）、②**既定 Opus がデータ保持を要求するモデルに変わった**（ZDR 組織で未確認なら。留まるには `ANTHROPIC_DEFAULT_OPUS_MODEL`）、③**（破壊的）`CLAUDE_CODE_EXTRA_BODY` の thinking `disabled` / `between_tools` は Sonnet 5.6 でエラー**
2. **（最重要・セキュリティ）`allowManagedPermissionRulesOnly` は「managed が権限ルールの唯一の供給源」ではない** — 公式の表現が「唯一の供給源になる」から「**どの権限ルールが適用されるかを限定する**」に弱められ、**サンドボックス有効時、開発者の `Edit` allow ルールと `WebFetch(domain:...)` allow ルールはシェルコマンドの書き込み先・接続先を依然として広げうる**と明記。後者は `allowManagedDomainsOnly` で塞げるが、**`Edit` ルールは user 設定 / `--settings` にあるものを締め出せない**（公式が "you can't lock out" と明記）。**2026-12-22 の「managed は『ユーザーが変えられない』統制であって『モデルに見えない』統制ではない」と同型の弱体化が、今度は権限ルールそのものに見つかった**
3. **（最重要・セキュリティ）`enforceAvailableModels` の失敗モードが反転** — 従来「どのエントリも解決できなければ**強制がスキップ**され警告は `--debug` のみ」→ **公式 WARNING「既定の prefix マッチのもとでは Default を使うメンバーが allowlist 外のモデルを実行しうる」**。設定ミス時の結果が「効かない」から「**迂回される**」に変わった。あわせて**リストが新バージョンを許さず旧バージョンを許す場合は「先頭エントリ」ではなく従来の既定モデルを維持する**よう変更
4. **（最重要・セキュリティ）auto モードではコネクタツールを Needs approval にしていても確認なしに使われる** — 止めるのは Claude Code 側の権限設定ではなく**コネクタ側の Always ask**。あわせて **`ask` のツールはクラウドスケジュールタスク実行中、承認を待たず「そのツール抜きで」実行されうる**（無人実行では必須ツールを `allow` にしないと暗黙にスキップされる）
5. **（セキュリティ）PR Steward の `Skip reviews of Steward's own pushes` は未レビューマージを許す** — 必須チェックの **Claude Code Review が通ってしまう**ため。有効化前にブランチルールで push ごとの承認を要求すること。Claude Approvals 側の反応は「過去のレビュー結果を `reuse` で流用」「自分で課金レビューを起動」「チェックを失敗させる」のいずれにもなりうる
6. **`sandbox.filesystem.ask` 新設**（v2.1.354）— 承認するまでサンドボックスからのアクセスを止めるパス。`path` / `access` / `reason` / `yesLasts` のオブジェクト形式も可。**`claude -p` 実行と Admin Console / 親設定由来のエントリではプロンプトが出ずブロックされる**（無人実行では実質 deny）
7. **`mcp_tool` フックがブロックではなくリトライするようになり2回走りうる** — **冪等でないフック（チケット起票・通知送信等）は二重実行する**。ブロックさせたいなら `"onFailure": "block"` を明示。あわせて**managed の `PostToolUse` フックは失敗したツール呼び出しを成功に変えられなくなった**
8. **フックの `ExitPlanMode` 制約と Desktop での `setMode` 無視** — 計画を書き換えるには **`planFilePath` のファイルに書く**（`updatedInput` の `plan` / `planFilePath` は無視される）。また **Claude Desktop v5.1231.0+ のローカル / SSH セッションでは `PermissionRequest` フックの `setMode` が無視される**ため、権限モードをフックで自動遷移させる設計は Desktop で機能しない
9. **effort のキーボードショートカット** `Shift+Up` / `Shift+Down`・`Ctrl+X =` / `-`（セッション限り。`chat:increaseEffort` / `chat:decreaseEffort` でリバインド。**クラウドプロバイダは v2.1.354+ かつ 5.5 以降のモデル、Claude apps gateway では利用不可**）
10. **オートメモリ `MEMORY.md` のロード上限（200 行 / 25KB）超過を起動時と `/status` で警告するように** — 超過すると**ロードされなくなる**ため、インデックスが肥大したメモリ運用はここで気づける
11. **auto モードの分類器モデル制約が一般化** — **Opus 5 以降・Sonnet 5.5 以降は分類器として受け付けられない**（= Opus 5.6 / Sonnet 5.6 も不可）。**プロバイダが提供できないモデルを指定すると分類器チェックが失敗し、チェック対象の各アクションが拒否される**
12. **worktree の破壊的バグ3件修正** — セッション削除時に**別の停止済みセッションの未コミット変更ごと worktree を消す**問題、**自前 worktree を持つバックグラウンドサブエージェントがメインのチェックアウトを編集する**問題、同時終了時の残骸。Remote Control でも起動失敗時に未 push コミットを消す問題が修正
13. **`claude -p` のバックグラウンド作業の取りこぼしが多数修正** — とくに**スケジュール済み wakeup が実行を継続させているのに 10 分で打ち切る**問題。2026-12-22 に収載した「終了コード 0 でもバックグラウンド作業を打ち切っていることがある」はこの修正で緩和された
14. **`CLAUDE.md` の import がプロジェクト外へのリンク越しだと黙って除外されていた問題を修正**。あわせて **`@` メンションはプロジェクト外へ出る一部の symlink を除外する**ようになった（添付にはリンク先への `Read` allow ルールが要る）
15. **新ツール4種を収載** — `ListConnectors` / `SearchMcpRegistry` / `SuggestConnectors`（**クラウドセッション限定**）と `ReadNotifications`
16. **`agent-teams` から「チームメイトのモデルと fast mode はスポーン時に固定」の一文が削除された** — **保証が公式から失われた**。スポーン後に変わらない前提の設計は根拠を失っている
17. **tool search の `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` に Desktop の例外** — Desktop の Code タブでは自分で変数を設定しても Claude アカウントでサインインしていれば tool search が有効のままになりうる（確実に止めるには `ENABLE_TOOL_SEARCH=false` も設定）。あわせて「HIPAA 構成では必ずオフ」という断定が本文から外れた
18. **新環境変数** — `VERTEX_REGION_CLAUDE_5_6_OPUS` / `_SONNET`、`CLAUDE_AX_ANNOUNCEMENT_HOLD_MS`、**`CLAUDE_CODE_EMIT_STARTUP_TIMING`**（起動フェーズ別所要時間。**ハーネスの起動が遅い原因〔フック / プラグイン / MCP 起動〕の切り分けに使える**）、`CLAUDE_CODE_CERT_STORE`、`CLAUDE_CODE_HORIZONTAL_SCROLL`
19. **npm 由来プラグインが npm 7 以降必須に**、`/big-bets` 追加、**プロジェクト間メッセージング**（Pro / Max / Ultra。初回は確認が入る。`Project settings > General` で無効化可）、**プロジェクトへ移動した元セッションは最短14日後に自動削除される**（クラウドセッションは14日以内に unarchive すれば残せるがチャットは止められない）

**Codex 側**: `.md` の実変更ゼロ、索引も同一、安定版据え置き。**specs/codex への反映なし**（収載不要の判断を changelog に明記して以後再掲しない）。

### 積み残し TODO の決着

- **（決着）TODO 1「未追跡 10 件の追跡対象化」** — 解禁条件（未突合 100 件未満）を満たしたので `agentskills.io` のスキル作成ガイド5ページ＋`client-implementation` 1ページ、`agent-sdk` の4ページを `url-metadata.json` に追加。**数値ルール（新規追加 10 ≤ 突合 20）も満たした**
- **（決着）TODO 3「`claims` を訂正作業の前後で必ず回す」** — **訂正前に3回、訂正後に1回実行した記録を本エントリに残した**。前回「追加したが使われていない」ことを反省した手順が、今回は実際に使われ、かつ**2件の誤りを捕まえた**
- **（部分消化）TODO 2「未突合 96 件の消化」** — 20 件を突合済みにし **96 → 86 件**。大型リリース回だったため、消化より v2.1.354 の精読を優先した
- **（未着手）TODO 4「`mapping/` の未検証の断定 100 件の棚卸し」** — 今回も「今回取得した領域」に絞った検査に留めた。**領域を決めて計画的に潰す回が依然として必要**
- **（未着手）TODO 5 / 6** — `cc-plugin-plan` mod の実挙動確認、2027-01〜02 の期限棚卸し。**期限まで2週間を切ったままで、今回も着手できなかった**

### 更新ファイル

- `specs/claude/configuration.md` — **Opus 5.6 / Sonnet 5.6 のブロックを新規収載**（既定モデル表 / effort とウィンドウの非継承 / ZDR / `CLAUDE_CODE_EXTRA_BODY` の破壊的変更 / gateway 据え置き / サードパーティ注意点 / **安全クラシファイアのフォールバック表刷新〔`cryptanalysis` と `frontier_llm` を追加〕** / effort ショートカット）、**`sandbox.filesystem.ask` 新規収載**、**`allowManagedPermissionRulesOnly` のサンドボックス抜け穴2件を収載**、**`enforceAvailableModels` の失敗モード反転を収載**、`CLAUDE_CODE_AUTO_MODE_MODEL` の分類器モデル制約、`fastMode` の Opus 5.6 例外、新環境変数4件
- `specs/claude/hooks.md` — **`SubagentStop` / `SubagentHandback` の記述を再訂正**（v2.1.353 の変更が v2.1.354 で撤回されたため）、**`ExitPlanMode` の `planFilePath` 経由の書き換え制約**と **Desktop での `setMode` 無視**を新規収載
- `specs/claude/mcp.md` — **auto モードでコネクタツールが確認なしに使われる件**と**`ask` ツールがスケジュールタスクでスキップされる件**を収載、tool search の Desktop 例外
- `specs/claude/best-practices.md` — **一発スケジュールタスクの前倒し幅が「`:00`/`:30` に最大 90 秒」へ戻されたことを収載**（前回の収載を撤回）
- `specs/claude/agent-teams.md` — **「チームメイトのモデルと fast mode はスポーン時に固定」の削除を収載**
- `specs/claude/tools.md` — **新ツール4種**（`ListConnectors` / `SearchMcpRegistry` / `SuggestConnectors` / `ReadNotifications`）
- `specs/claude/skills-and-commands.md` — **PR Steward の `Skip reviews of Steward's own pushes` のセキュリティ注意を新規収載**、`/big-bets`
- `specs/claude/changelog.md` — **v2.1.354 / v2.1.355 のエントリを新規追加**、ヘッダ要約を更新
- `specs/codex/changelog.md` — 2026-12-23 巡回記録（**`.md` 実変更ゼロ**。収載不要の判断を明記）
- `mapping/codex-to-claude.md` — **`/fast` →「Claude に Fast モード切替なし」を訂正**
- `mapping/claude-to-codex.md` — **`/effort` →「対応なし」を訂正**
- `kb/update-history.md` — 本エントリ

### 次回以降の TODO

1. **（最優先・新設）前回収載した事実を diff で読み直す** — 今回**2件の撤回**を捕まえた。新機能を追うのと同じ重みで、**`kb/update-history.md` の前回エントリ「検出した変更」に挙げた各項目が、今回の `.md` 本文でまだ正しいか**を `diff` で確認すること。とくに**「反転した」「訂正した」と書いた行**は、次の回に再反転していないかを見る
2. **TODO 4「`mapping/` の未検証の断定 100 件の棚卸し」を専用の回でやる** — 3回連続で「今回取得領域に絞った検査」に留まっている。`claims` で機械的に列挙できるようになったのだから、**領域を決めて（例: MCP / サンドボックス / プラグイン）一気に潰す回**を設ける
3. **未突合 86 件の消化を続ける** — Claude 側は `agents.md` / `how-claude-code-works.md` / `sandbox-environments.md` / `claude-ship.md` / `plugins/*` の残り、**今回追加した `agent-sdk/*` 4ページと `agentskills.io` 6ページ**、Codex 側は `enterprise/*` 3ページが優先
4. **2027-01〜02 の期限の棚卸し**（3回連続の持ち越し。**残り2週間を切っている**） — advisor 停止（1/5・1/20）、MCP スキル既定オン（1/21）、ネイティブインストールのバージョン固定（1/6）、auto モード大変更（2/16）。**今回新たに「Opus 5.6 への移行で effort 指定が外れる」が加わったため、テンプレート / 既存ハーネスへの影響を洗い出す回の優先度が上がった**
5. **`cc-plugin-plan` mod とサイドバー計画の実挙動確認**（持ち越し）

## 2026-12-22 — 公式ドキュメント巡回

### 巡回の前提

前回巡回（2026-12-21）からの差分巡回。取得 229 URL（**新規追加ゼロ**）。**新リリースのない回だが、Claude Code の公式ドキュメントは `.md` ページ 68 件が変化する大規模改訂回**だった。HTML ノイズ群のハッシュ変動 13 件、無変更 147 件。

**索引突合**: Claude `llms.txt`（238 ページ）・Codex `learn.chatgpt.com/llms.txt`（210 ページ）・`agentskills.io/llms.txt`（11 ページ）。Codex と agentskills はバイト単位で同一。**Claude の `llms.txt` は3ページの説明文が縮んだだけで、索引へのページ追加・削除はなし**（うち `agent-teams` の説明から「shared tasks」が落ちたのは後述の実変更と対応している）。

**バージョン**: Claude Code **v2.1.353 のまま**（changelog ページもバイト単位で同一）、Codex **安定版 0.179.0 のまま**（プレリリースは 0.180.0-alpha.8 → alpha.16 まで進行）。

### Phase 0（前回導入した仕組みの検算）: `selftest` は PASS

前回導入した `scripts/patrol-triage.py selftest` を冒頭で実行し **PASS**。`excluded` 差引も実際に機能し、**未追跡 248 件 → 10 件**（前回の修正が今回も効いていることを確認）。残る 10 件は前回と同じ（`agentskills.io` のスキル作成ガイド5ページ＋`client-implementation` 1ページ、`agent-sdk` の4ページ）。

**数値ルールの遵守**: 未突合が 121 件（100 件超）だったため**新規追加をゼロ**にして消化に専念。結果 **未突合 121 → 96 件**（2回連続の減少。初めて 100 件を切った）。

### 今回の最大の学び: 誤りの訂正は1ファイルで閉じない

**2026-12-20 巡回で「Web 検索は Claude 側になし」という誤りを訂正したはずだったが、今回 `mapping/codex-to-claude.md:328` に同じ主張がそのまま残っていた。** 訂正が入ったのは `mapping/shared-concepts.md` の1行だけで、**他の2ファイルは手つかずのまま2回の巡回を素通りした**。

同じ回に `mapping/claude-to-codex.md` の「Codex の `web_search` は3段階」も `shared-concepts.md` の「4段階（`indexed` を含む）」と矛盾したまま残っており、**`specs/codex/configuration.md` 自体も §1.3 で3値・§1.4 で4値と自己矛盾していた**。

> **学び**: これは 2026-12-19 の反省（**「`llms.txt` 突合」を `code.claude.com` 名指しで書いたため Codex 側に同じ穴が残った**）と**まったく同じ骨格**である。あのときは外部ソースの話だったが、**今回は自分のリポジトリ内の3ファイルで同じことが起きた**。主題の表記が3ファイルで揺れる（`[features] web_search = true` / `Web 検索` / `Web検索`）ため、**人間の記憶にも `grep` の素朴な一致にも頼れない。**
>
> → **`scripts/patrol-triage.py` に `claims` サブコマンドを追加**した。`mapping/*.md` の断定行（102 件）を横断し、**行全体のキーワード一致**で同一主題の主張を並べる。主題セルの完全一致では**この回帰ケースを拾えなかった**（最初にそう実装して2件しか挙がらず、自分の抽出コードを疑って書き直した）。**`selftest` に回帰ケース「検索」を固定**し、複数ファイルから挙がらなければ FAIL するようにした。

**さらに、この `claims` の実装でも Phase 0 の規律が1回発火した**: 最初の実装は `import io` 漏れで `selftest` が `NameError` で落ち、そこで捕まえた。**スクリプトに置いて毎回 `selftest` を走らせる方式が、スキルに貼ったスニペットより強いことの3回目の実証。**

### 「対応なし」「断定形」の検査（必須手順）: 5件の誤りを訂正

今回取得した領域（MCP ランタイム、サブエージェント、worktree、Bash / Windows、拒否ルール）に絞って突き合わせた。**最大の収穫は、3回以上 TODO に積まれていた `agent-configuration/subagents.md` の突合によるサブエージェント関連3件の訂正**である。

| 箇所 | 従来の記述 | 実際 |
|:--|:--|:--|
| `mapping/claude-to-codex.md` / `shared-concepts.md` | カスタムサブエージェント (`.claude/agents/`) → **「対応なし。代替: AGENTS.md に役割別セクションを記述」** | **`~/.codex/agents/*.toml` / `.codex/agents/*.toml` がある**。必須フィールドは `name` / `description` / `developer_instructions`。**個人 / プロジェクトのスコープ分けも `.claude/agents/` と同型** |
| 同上 | サブエージェントのモデル指定 → **「対応なし。Codex はセッション全体で単一モデル」** | **エージェントごとに `model` / `model_reasoning_effort` を指定できる**。`[agents].default_subagent_model` / `_reasoning_effort` の既定値もある。解決順は **spawn 明示値 → `[agents]` 既定 → 親継承**で、**エージェントファイルが最優先** |
| 同上 | サブエージェント機能全体 → **「実験的機能 (`multi_agent = true`)」** | **`agents.enabled` は既定 `true` の正式機能**。`features.multi_agent` の明示設定は **0.168.0+ で警告が出る旧キー**。組み込みエージェント `default` / `worker` / `explorer` もある |
| `mapping/codex-to-claude.md` | `[features] web_search = true` → **「対応なし。Claude Code に Web 検索機能なし」** | **`WebSearch` がある**。`specs/claude/tools.md` に3箇所書かれており**自リポジトリ内で矛盾**。**2026-12-20 に `shared-concepts.md` の同じ誤りだけ訂正して本ファイルを取り残していた** |
| `mapping/claude-to-codex.md` | `MAX_MCP_OUTPUT_TOKENS` → **「対応なし。Codex に相当設定なし」** | **`tool_output_token_limit` が部分対応**（MCP 専用ではなく全ツール出力が対象）。これも `specs/codex/configuration.md` 内で裏が取れた |

**5件のうち4件は外部取得なしで `specs/` 内の突合だけで判明した**（「まず specs 内で裏を取る」手順が3回連続で機能）。

### 検出した変更（ハーネス設計に効くもの）

**セキュリティに直結する2件を最優先で収載した。**

1. **（最重要）auto モードでは Claude が拒否ルールを読める＝ルール文は秘匿情報ではない** — `auto-mode-config` に **「Claude can read your deny rules」** 節が新設。対象は `autoMode.hard_deny` / `soft_deny`（user / managed）と `permissions.deny`（user / project / managed）。**公式が「Claude は応答中でルールを引用しうるのでルール文にシークレットを書くな」と明記**。**managed 設定に置いても Claude からは読める**＝managed は「ユーザーが変えられない」統制であって「モデルに見えない」統制ではない。**本番ホスト名・内部 URL・バケット名を deny ルールに直書きする設計は要修正**
2. **（最重要）MCP の v1 ランタイム廃止と「互換モード」化** — v2.1.323 以降、接続は v2 ランタイムのみ。**`MCP_SDK_GENERATION=v1` は v2 ランタイムの互換モードを意味するようになり、①全サーバーが旧ハンドシェイク、②ツール呼び出しが MCP タスクにならない、③MCP OAuth の issuer 検証をスキップ、④`localhost` 以外の平文 `http://` トークンエンドポイントを許す**。公式 WARNING は「**認可サーバーのミックスアップ攻撃中でもサインインが完了しうる／資格情報が暗号化されずに流れうる**」。**`env` ブロックに「古いサーバー対策」として置いたまま忘れると、ハーネス全体の MCP 認証が弱い状態で固定される**。判定は `claude --debug-file` の `mcp runtime arm` 行末が `(source: env_v1_compat)` か
3. **フック共通入力に `model` / `context_window` が追加**（v2.1.345+） — モデル別・ウィンドウ別にフックの挙動を変えられるようになった。**サブエージェント内ではそのサブエージェントのモデル**。全イベントで届くわけではないのでキー欠損のフォールバックは必須
4. **`claude -p` は終了コード 0 でもバックグラウンド作業を打ち切っていることがある** — stderr の `Background tasks still running` 行がそれ（既定 10 分の `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` に到達）。**終了コードだけで成否を判定する CI は静かに取りこぼす**。あわせて `earlier_results`（v2.1.353）の読み方が本文収載された（`jq -r '.earlier_results[]?, .result'`）
5. **`CLAUDE_CODE_ENABLE_CFC` はプロジェクト設定で無視される** — 「チェックアウトしたリポジトリが Claude をブラウザに接続できてはならない」ため。**プロジェクト設定に書いても効かない env キーが存在する**という一般則の実例
6. **新環境変数 `CLAUDE_CODE_DISABLE_IN_PROCESS_SHELL_READS`**（v2.1.333+） — Windows の読み取り専用 Bash コマンドは**既定でプログラムのプロセスを起動せず Claude Code 内部で処理される**。**プロセス起動を前提にした監査 / EDR には穴が開く**（`PreToolUse` フックには影響しない）
7. **`fileCheckpointingEnabled` は対話ターミナルにしか効かない** — VS Code 拡張のチャットパネルと Desktop の Code タブでスナップショットを止めるには `CLAUDE_CODE_DISABLE_FILE_CHECKPOINTING` 環境変数の方を使う
8. **サブエージェント同時実行の例外が変わった** — 既定 64 / メモリ 4GB 以下 32 は**公式3ページ（`env-vars` / `sub-agents` / `agent-sdk/subagents`）すべてが追随**（2026-12-18 巡回時点では changelog 先行だった）。**`/subtask` フォークと再開サブエージェントはカウントされるがブロックされない／ワークフローエージェントとチームメイトはカウントされない**に整理
9. **worktree の変更3件** — ①**project スコーププラグインの継承に「worktree の `.claude/settings.json` が有効化していること」という条件が付いた**（`settings.local.json` だけで運用しているリポジトリでは worktree でプラグインが落ちる）、②**`worktree.baseRef: "head"` の「サブエージェント隔離に使う」という推奨用途が削除された**、③`claude -p --worktree` でも `--restricted` 併用時は信頼チェックが要る
10. **一発スケジュールタスクの前倒し幅が拡大** — 「`:00` / `:30` に最大 90 秒」→ **「0 / 15 / 30 / 45 分に最大 5 分」**。タイムゾーンも「ローカル」→「**Claude Code を実行するマシンまたはコンテナの**タイムゾーン」に明確化
11. **ピン止めモデル ID のコンテキストウィンドウ既定が3分類に整理** — **「どのモデルにもマッチしない ID」は 1M 既定**（v2.1.323 より前は 200K）。ゲートウェイ独自 ID をピン止めする配備は `CLAUDE_CODE_MAX_CONTEXT_TOKENS` の明示が必須
12. **`modelPicker.replaceBuiltInOptions` の主用途が明文化** — Bedrock / Vertex では**ピン止めより古いバージョンがピッカーに並ぶ**（プロバイダ側で有効化していないものも含む）。隠すには `options` にエイリアスとプロバイダ ID を列挙するが、**フォールバック先の ID も加えないと自動モデルフォールバックが壊れる**
13. **Sonnet 4.6 が Pro / Max / Ultra のモデル一覧から除外（2026-12-17）** — `--model claude-sonnet-4-6` では使えるが、**user 設定の保存値が `sonnet` エイリアスに書き換えられることがある**
14. **MCP 購読はユーザーのメッセージなしに 20 回応答すると停止する**（従来記載の「Remote Control オン時は最大 30 分」は削除）。**無人のイベント駆動運用は 20 イベントで静かに止まる**
15. **通知ストリームの再接続しきい値（10 秒 / 3 回 / 1 時間 5 回 / 6 時間）が公式から削除**され「閉じ続けるなら約6時間待つか試行をやめることがある」だけになった。**しきい値に依存した設計は公式の保証を失った**
16. **`claude plugin validate --profile directory`**（v2.1.305+）— ディレクトリ提出で不合格になる問題を終了コードとして出せる。JSON レポートに `directory` フィールド、eval の JSON に `pluginHookApprovals`（v2.1.327+）が追加
17. **Code Review が `AGENTS.md` も読むようになった**（`CLAUDE.md` と同じディレクトリに置ける）
18. **Approvals に `@claude approvals rerun <classifier>` が追加** — 分類器単体の再実行。**`bot:claude` がクラウドセッションの署名コミットにマッチしうる**旨と、**「書き込み権限がある者は誰でもクラウドセッションに任意のコードをコミットさせられ、それが `bot:claude` にマッチする。Approvals は誰のクラウドセッションかを判別できない」という公式 WARNING** が付いた
19. **`agent-teams` の共有タスクリストが「Task ツールを持つエージェント」限定に** — `llms.txt` の説明文からも「shared tasks」が落ちた。「タスク要求はファイルロックで競合を防ぐ」の一文も削除

**Codex 側**: `.md` の実変更は `codex-manual.md` の1件のみで、内容は ChatGPT Enterprise の「Unified Chat and Work (Beta)」管理手順と iPhone 向け dots プラグイン名の変更。**Codex CLI のハーネス設計には効かない**ため specs/codex への反映なし（収載しない判断を changelog に明記して以後再掲しない）。

### 積み残し TODO の決着

- **（決着）TODO 4「changelog 先行注記の本文収載確認」** — **前回は「Claude に新リリースがなく該当ページも無変更」として確認を見送った**が、今回は `settings-reference` / `env-vars` / `sandbox-reference` / `plugins/loading` がいずれも変化した回なので `grep` で検査した。結果 **`pluginRedirects` / `sandbox.network.allowLocalPorts` / `OTEL_LOG_TOOL_NAMES` / `CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL` の4件とも依然として本文未収載**＝注記は正しいまま維持。**「見送った」ではなく「検査して据え置いた」という状態にできた**
- **（決着）TODO 1 の Codex 側優先ページ `agent-configuration/subagents.md`** — 突合して `specs/codex/configuration.md` §1.5 を新規収載し、`mapping/` の誤り3件を訂正した（上記）
- **（部分消化）TODO 1「未突合の消化」** — 69 ページを突合済みにし、**未突合 121 → 96 件**。**初めて 100 件を切ったので、次回は TODO 2（未追跡 10 件の追跡対象化）を解禁できる**
- **（決着）TODO 3「断定形も検査対象に」** — 前回スキルに反映済み。今回その拡張パターンが実際に5件の誤りを捕まえた

### 更新ファイル

- `scripts/patrol-triage.py` — **`claims` サブコマンドを追加**（`mapping/*.md` の断定行をキーワードで横断検索）。`selftest` に**回帰ケース「検索」を固定**し、複数ファイルから挙がらなければ FAIL するようにした
- `specs/claude/configuration.md` — **auto モードの拒否ルール可読性**（§2.3 `autoMode` 行）、**`fileCheckpointingEnabled` の適用範囲**、**`CLAUDE_CODE_DISABLE_IN_PROCESS_SHELL_READS` / `CLAUDE_CODE_ENABLE_CFC` を新規収載**、サブエージェント同時実行の例外整理、**ピン止め ID のウィンドウ既定3分類 / `modelPicker` の旧バージョン隠蔽 / Sonnet 4.6 除外**、`managed_settings.sources` テレメトリ属性、`allowedAdminConsoleOrgUUIDs` の承認スキップ条件
- `specs/claude/mcp.md` — **v1 ランタイム廃止と互換モードを全面改訂収載**（セキュリティ上の4点の緩和と公式 WARNING、`env_v1_compat` による判定）、通知ストリームのしきい値削除、**購読の 20 回応答上限**
- `specs/claude/hooks.md` — **共通入力に `model` / `context_window` を収載**
- `specs/claude/best-practices.md` — **worktree の変更3件**、**スケジュールタスクの実行時刻のずれ方**（繰り返しは遅延 / 一発は前倒し、タイムゾーンの明確化）
- `specs/claude/skills-and-commands.md` — **§6.3 にバックグラウンド作業が別ターンを起こしたときの読み方を新規収載**（`earlier_results` / `Background tasks still running` / 待機上限）
- `specs/claude/changelog.md` — 2026-12-22 巡回記録（新リリースなし。本文改訂 16 点）
- `specs/codex/configuration.md` — **§1.5「サブエージェント（カスタムエージェント）」を新規収載**（組み込み3種 / 配置場所 / ファイルスキーマ / 能力削減キー / 上書き不可な設定 / モデル解決順 / `[agents]` 5キー / 承認の継承）、`web_search` の値に `indexed` を追加
- `specs/codex/changelog.md` — 2026-12-22 巡回記録（安定版据え置き。`codex-manual.md` は収載不要と判断して閉じた）
- `mapping/claude-to-codex.md` — **サブエージェント関連3行を訂正し、ツール/権限制限・同時実行数の2行を新設**。`MAX_MCP_OUTPUT_TOKENS` と `web_search` の段階数を訂正
- `mapping/shared-concepts.md` — **サブエージェント対照表の5行を訂正**（サポート状況 / 組み込み / カスタム定義 / モデル指定 / ツール制限）
- `mapping/codex-to-claude.md` — **`web_search` →「Claude に Web 検索機能なし」を訂正**（2026-12-20 の訂正が本ファイルに及んでいなかった）
- `kb/update-history.md` — 本エントリ

### 次回以降の TODO

1. **（最優先・解禁）未追跡 10 件を追跡対象に加える** — 未突合が 96 件と 100 件を切ったため、前回保留した `agentskills.io` のスキル作成ガイド5ページ（`best-practices` / `evaluating-skills` / `optimizing-descriptions` / `quickstart` / `using-scripts`）＋`client-implementation` と、`agent-sdk` の `agent-loop` / `configuration` / `modifying-system-prompts` / `tool-search` を追加する。**数値ルール（新規追加 ≤ 突合件数）を守ること**
2. **未突合 96 件の消化を続ける** — Claude 側は `agents.md` / `how-claude-code-works.md` / `sandbox-environments.md` / `claude-ship.md` / `plugins/*` の残り、Codex 側は `app-server.md` 以外の `enterprise/*` 3ページが優先
3. **`claims` を訂正作業の前後で必ず回す** — 今回追加したが、**「追加した」と「使われている」は別**（これが過去4回の反省の共通骨格）。次回は**何らかの主張を訂正する前に `claims <主題>` を実行した記録を残すこと**。回せなかったなら、それ自体が次の反省材料
4. **`mapping/` に残る未検証の断定 100 件の棚卸し** — `claims` が断定行 102 件を機械的に列挙できるようになった。今回検査したのは今回取得領域に関わる一部のみ。**領域を決めて計画的に潰す回を設ける**
5. **`cc-plugin-plan` mod とサイドバー計画の実挙動確認**（前回からの持ち越し）
6. **2027-01〜02 の期限の棚卸し**（前回からの持ち越し。**残り2週間を切った**） — advisor 停止（1/5・1/20）、MCP スキル既定オン（1/21）、ネイティブインストールのバージョン固定（1/6）、auto モード大変更（2/16）。**テンプレート / 既存ハーネスへの影響を洗い出す専用の回を設ける**

---

## 2026-12-21 — 巡回の自己評価と patrol-docs スキルへの反映

`logs/evaluations/2026-12-21-patrol-docs-feedback.md` に自己評価を記録し、`.claude/skills/patrol-docs/SKILL.md` に反映した。

### 今回の最大の学び: 「構造で担保した」と記録した仕組みは、次の回に動かして検算するまで担保されていない

前回の反省（散文の TODO ではなくデータ構造で担保する）は正しく、`reconciled` フラグは機能した。**しかし同じ回に導入した `excluded` 機構は、今回実行したところ 248 件の未追跡を 248 件のまま素通りさせた。1件も除外されなかった。**

原因は書式とコードの不一致2点（パターンが `https://` 省略形なのに判定は完全 URL に `fnmatch`、かつブレース展開を `fnmatch` が解釈しない）。**データ構造にしても、それを読むコードが散文——スキルに貼られたスニペット——のままなら同じことが起きる。** `reconciled` が機能したのは判定が1行で書き間違えようがなかったからで、`excluded` は判定が複雑だったので壊れた。しかも **0 件一致は「除外対象が無かった」と見分けがつかず黙って素通りする**。

過去3回の反省と同じ骨格である:

| 回 | 導入したもの | 次の回に起きたこと |
|:--|:--|:--|
| 2026-12-18 | 「発見した URL を追加する」受動的規則 | 230 中 74 件しか巡回対象にならなかった |
| 2026-12-19 | `llms.txt` 突合（`code.claude.com` を名指しした bash） | Codex 側に同じ穴が残った |
| 2026-12-20 | `excluded` グループ（パターン書式を未検証） | 1件も除外されなかった |

**共通するのは「仕組みを記録した時点で解決したことにした」こと。記録と検算は別の作業で、検算は次の回の冒頭にしか実施できない。**

→ **Phase 0「前回導入した仕組みを動かして検算する」をスキルに新設**。判定ロジックは `scripts/patrol-triage.py` に置き、**`selftest` サブコマンド**で既知サンプル6件の除外を毎回検証する。**スキルに複雑な判定スニペットを貼る方式はやめる**（実データの書式を満たしているか誰も確かめないため）。

### 反映した反省2: 断定形の誤りは「対応なし」検査で捕まらない

今回最も明白な誤り（`CODEX_HOME` →「`~/.claude/` 固定。変更不可」）は「対応なし」でも「〜固有」でもない**断定形**だったため、前回入れた検査パターンに引っかからなかった。`CLAUDE_CONFIG_DIR` は specs に厚く書かれており、**自リポジトリ内で矛盾していた**。

→ 検査パターンを `grep -nE "対応なし|固有|変更不可|のみサポート|のみ対応|できない|固定"` に拡張。

### 機能が実証された手順（維持）

- **中間結果の検算が2回発火し、2回とも自分のバグを捕まえた**（`content_md5` のキー名誤り、`excluded` の不発）。→ スキルに「**比率が 0% か 100% に振り切れたら、まず自分の判定コードを読む**」を追記（従来は「桁違いに少ない場合」のみ想定していた）
- **数値ルール「未突合 100 件超の回は新規追加ゼロ」** — 前回まで散文で2回連続失敗していたが、**初めて未突合が減少に転じた**（131 → 121）
- **「まず `specs/` 内で裏を取る」** — 今回訂正した4件のうち3件は外部取得が不要だった

### 更新ファイル

- `logs/evaluations/2026-12-21-patrol-docs-feedback.md` — 新規
- `.claude/skills/patrol-docs/SKILL.md` — Phase 0 新設、判定スニペットのスクリプト化、検査パターン拡張、検算手順の拡張
- `kb/update-history.md` — 本エントリ

---

## 2026-12-21 — 公式ドキュメント巡回

### 巡回の前提

前回巡回（2026-12-20）からの差分巡回。取得 229 URL（新規追加ゼロ）。**未突合が 131 件＝100 件超だったため、スキルの数値ルールに従い新規追加をゼロにして消化に専念した回**。`.md` ページで実変更があったのは9件、HTML ノイズ群のハッシュ変動が 13 件、無変更 207 件。

**索引突合**: Claude 側 `llms.txt`（238 ページ）・Codex 側 `learn.chatgpt.com/llms.txt`（210 ページ）・`agentskills.io/llms.txt`（11 ページ）を突合。**両 `llms.txt` は前回からバイト単位で同一**＝索引に新規ページなし。

**バージョン**: Claude Code **v2.1.353 のまま**（changelog ページもバイト単位で同一）、Codex **安定版 0.179.0 のまま**（プレリリースも 0.180.0-alpha.8 から進まず）。**新リリースなしの回**。

### 今回の最大の発見: 前回導入した `excluded` 機構が一度も動いていなかった

前回巡回は「未追跡 291 件を毎回トリアージし直す問題」を `excluded`（パターン＋理由）で構造的に解決したと記録した。**しかし今回それを実行したところ、248 件の未追跡が 248 件のまま素通りした（1件も除外されなかった）。**

原因は2つで、どちらも**書式とコードの不一致**:

1. 記録されたパターンは `code.claude.com/docs/en/...` と **`https://` を省いた形**なのに、スキルに載っていた判定コードは**完全 URL に対して `fnmatch`** していた
2. パターンは `{amazon-bedrock,google-vertex-ai,...}` という**ブレース展開**を使っているが、**`fnmatch` はブレース展開を解釈しない**

> **学び: 「構造で担保した」と記録した仕組みは、次の回に実際に動かして検算するまで担保されていない。** 前回の反省は「散文の TODO は機能しないからデータ構造にする」だったが、**データ構造にしても、それを読むコードが散文（スキルに貼られた bash/python スニペット）のままなら同じことが起きる**。`reconciled` フラグが機能したのは判定が1行（`status == changed or not reconciled`）で書き間違えようがなかったからで、`excluded` は判定が複雑だったので壊れた。
>
> → **判定ロジックをリポジトリ内の実行可能なスクリプト `scripts/patrol-triage.py` に移し、`selftest` サブコマンドを付けた**。既知の除外対象サンプル6件が実際に除外されるかを毎回検証する。スキルにスニペットを貼る方式はやめる。

修正後、**未追跡 248 件 → 10 件**になった（さらに今回のトリアージで agent-sdk の実装者向け 21 ページ等を `excluded` に追加）。残る 10 件は `agentskills.io` のスキル作成ガイド5ページ＋`client-implementation` 1ページ、`agent-sdk` の `agent-loop` / `configuration` / `modifying-system-prompts` / `tool-search` で、**いずれも追跡の価値はあるが、数値ルール（新規追加 ≤ 突合件数、かつ未突合 100 件超の回は新規追加ゼロ）に従って次回送り**とした。

### 検出した変更

**ドキュメント本文側の実質改訂（Claude Code）**: changelog に現れない仕様変更が1件あり、**ハーネス設計に直接効く**。

1. **（最重要）パススコープルールの発火条件が明確化された** — `memory` ページに **「Claude が `sed -i` のようなシェルコマンドで対象ファイルを変更した場合、パススコープルールはロードされない」** という一文が追加。あわせて `claude-directory` / `glossary` / `large-codebases` / `context-window` の4ページで、従来の「Claude がマッチするファイルを読み書き・編集したとき」が「**オンデマンドで（Read / Write / Edit ツールを使ったときなど）**」に統一された。**トリガは「ファイルが変わったこと」ではなく「Read / Write / Edit ツールが呼ばれたこと」**であり、`sed` / `awk` / パッチ適用スクリプトでコードを書き換える運用では**規約ルールが一度もロードされないままコードが書き換わる**。`context-window` はコンパクション対策の推奨も「プロジェクトルートの `.claude/rules/`（`paths:` なし）かプロジェクトルートの `CLAUDE.md`」に改訂
2. **`claude-projects` に「Move a local session from the desktop app」節が新設** — デスクトップアプリのローカルセッションをプロジェクトのスレッドとして移動できるようになった（従来の「自分のマシンで始めたセッションはプロジェクトに追加できない」の一文は削除）。**移動後はプロジェクトのスレッドになるため `.claude/settings.json` の権限ルール・hooks・`env` が効かなくなる**
3. **`chrome` の bypass permissions モードの但し書き削除** — 「auto モードが使えないセッションでは確認しうる」→「ほとんどのブラウザ操作を確認なしに実行できる」
4. **`remote-control` の Require trusted devices が再構成** — **実行中セッションが Remote Control から切断されうる**（`Trusted devices now required`）ことが明記

**Codex**: `.md` で実変更があったのは `codex-manual.md` 1件のみ。MCP コンポーネント / アプリの「Tool results」節で、**ツール結果の `content` が `string または Content[]`（任意）から `ContentBlock[]`（必須。無いときは `[]`）に改められた**。Codex 向け MCP サーバーを自作するハーネスは、`content` 省略の実装が仕様違反になる。

### 積み残し TODO の決着（3件とも3回以上積まれていたもの）

- **（決着）`model_providers.*` の収載**（前回の最優先 TODO） → `specs/codex/configuration.md` **§1.4.8 として 35 キーを新規収載**。接続 / モデル探索・認証4方式（`auth.command` は Claude の `apiKeyHelper` 相当だが `args` / `cwd` / タイムアウト / 更新間隔まで分離）・**ブラウザなし環境向けゲートウェイ OAuth**・トランスポートとリトライ・ケイパビリティ宣言・Bedrock / GCP 固有キー。**最重要の落とし穴として、管理設定側の `model_providers` は同一 ID のユーザー定義を「フィールド単位でマージせず丸ごと置き換える」**ことを明記（1フィールドだけ上書きするつもりで書くと `base_url` や認証設定が消える）
- **（決着）`specs/codex/commands.md` と `reference/commands.md` / `developer-commands.md` の突合**（3回持ち越し） → **未収載 29 コマンドを §1.7 として収載**。ハーネスに効くのは `/hooks` / `/skills` / `/subagents` / `/agents` / `/memories` / **`/approve`（自動レビュー拒否の1回リトライ承認）** / `/worktree` / `/presets` / `/warnings` / `/setup-default-sandbox`。**既収載の `/agent` は公式一次リファレンスでは `/subagents` が正式名**であることも明記
- **（決着）未突合ページの消化** → **18 件を突合済みにし、新規追加をゼロに抑えたことで未突合が 131 → 121 件と初めて減少に転じた**

### 「対応なし」の検査（前回導入した必須手順）

今回取得した領域（プロバイダ / ゲートウェイ、ルールとメモリ、設定ディレクトリ）に絞って `mapping/` の未検証主張を突き合わせ、**4件の誤りを訂正した**。うち**3件は `specs/` 内で裏が取れた＝外部取得が不要だった**（前回の「まず specs 内で裏を取る」手順が機能した）。

| 箇所 | 従来の記述 | 実際 |
|:--|:--|:--|
| `mapping/codex-to-claude.md` 環境変数表 | `CODEX_HOME` → **「`~/.claude/` 固定。Claude はホームディレクトリ変更不可」** | **`CLAUDE_CONFIG_DIR` が存在する**。specs/claude/configuration.md は §1.1 / §4.3 で詳細に扱っており（v2.1.347 の破壊的変更まで記載）、**自リポジトリ内で矛盾していた** |
| 同上 | `OPENROUTER_API_KEY` 等 → **「対応なし。Claude は Anthropic API / Bedrock / Vertex のみ」** | **Claude Code は LLM ゲートウェイ経由の接続を正式サポート**（`ANTHROPIC_BASE_URL` ＋ `ANTHROPIC_AUTH_TOKEN` / `apiKeyHelper`、`CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY`、`inferenceIdpOidc`）。プロバイダも **Microsoft Foundry** を含む。これも specs 内に根拠があった |
| 同上 | `DEBUG` → **「デバッグモード環境変数なし。`/debug` スキルを使用」** | 環境変数がない点は正しいが、正しい代替は **`claude --debug` フラグ**（設定の破棄警告・ルールのパースエラー等はこれで出る） |
| `mapping/claude-to-codex.md` §3.2 ほか3箇所 | パススコープルール（`paths:`）→ **「対応なし」** | **ディレクトリ単位なら `AGENTS.md` / `AGENTS.override.md` のネスト階層が部分対応する**。ただし**発火条件が本質的に異なる**: Codex は**セッション開始時にプロジェクトルートから CWD まで降りながら各ディレクトリ1ファイルずつ連結**（CWD で決まる）。したがって glob は表現できず、作業中に別ディレクトリを触っても追加ロードされない一方、**コンパクションで消える心配はない** |

> **なぜ `CODEX_HOME` の誤りが残り続けたか**: この行は「プロバイダが異なる」「クラウドプロバイダー経由」といった**当たり障りのない注記が並ぶ表の中**にあり、`CLAUDE_CONFIG_DIR` は specs 側で**別の文脈（v2.1.347 の破壊的変更）として厚く書かれていた**ため、両者が突き合わされなかった。**「対応なし」だけでなく「〜は変更不可」「〜のみサポート」という断定形も同じ検査対象にすべき**。

### その他の収載

- **`checkpointing` ページを突合し、チェックポイントの制約5件を `specs/claude/best-practices.md` §2.6 に収載** — 既収載は「Bash 経由の変更は復元されない」のみだった。追加したのは **(1) サブエージェントの編集はフォアグラウンドの `context: fork` スキルしか復元されない**（**既定は `background: true` なのでほとんどのフォークは対象外**。バックグラウンドの `/code-review --fix` も同様）、**(2) シンボリックリンク / ハードリンクのパスはスキップされる**（**`.claude/rules/` を `ln -s` で共有する公式パターンがそのまま該当する**。スキップ先は `~/.claude/debug/<session-id>.txt`）、**(3) 他セッション / 手編集の変更が巻き添えで破棄されうる**（agent-teams・並列 worktree 運用で危険）、**(4) ターン途中送信メッセージは自身のチェックポイントを持たない**
  - **なお (1) の Bash 制約は、今回の最重要発見（`paths:` ルールが Bash 変更で発火しない）と同根**。**「Bash でファイルを編集する」設計は、ルールの適用とロールバックの安全網を同時に失う**という形で `specs/claude/configuration.md` §4.2 と相互参照させた
- **`server-managed-settings` ページを突合し、キー単位の例外の詳細を `specs/claude/configuration.md` に追記** — **`policyHelper` 導入時は横断チェックがその出力しか読まなくなる**、**`env` のテレメトリ単位**（`OTEL_EXPORTER_OTLP_*` / `OTEL_LOG_*` 等は一括で最上位ソースに従い、`otelHeadersHelper` を配信するが選択されなかったソースは**1つも寄与しないまま下位の穴埋めもブロックする**＝テレメトリが無言で止まる典型）、**マシンの `apiKeyHelper` が無効化されプロンプトが拒否される条件**（v2.1.314+）、`allowedProviders` の合成

### Phase 3.5（スキルエコシステム）

`kb/skills/_index.md` の `last_patrol` が 2026-12-20 で7日以内のためスキップ。参考までに今回取得した GitHub API では `anthropics/skills` が 209.8K → 210.2K stars、`openai/codex-plugin-cc` は 36.0K stars・`pushed_at` 2026-07-08 で**いずれも実質変化なし**。

### 更新ファイル

- `scripts/patrol-triage.py` — **新規**。索引突合・`excluded` 判定・Phase 2 対象決定を実行可能にした。`selftest` で除外パターンの書式を検算する
- `specs/claude/configuration.md` — **§4.2 にパススコープルールのシェルコマンド非発火とコンパクション消失を収載**、§2.3 managed ソース合成に**キー単位例外の詳細**を追記、クラウド設定節に**ローカルセッションのプロジェクト移動**を収載
- `specs/claude/best-practices.md` — **§2.6 にチェックポイントの制約5件の表を新規収載**
- `specs/claude/changelog.md` — 2026-12-21 巡回記録（新リリースなし。本文改訂4点）
- `specs/codex/configuration.md` — **§1.4.8 に `model_providers.*` 35 キーを新規収載**（§1.4.9 に繰り下げた未収載ルート一覧から当該行を削除）
- `specs/codex/commands.md` — **§1.7 に未収載スラッシュコマンド 29 件を新規収載**
- `specs/codex/changelog.md` — 2026-12-21 巡回記録（安定版据え置き。`codex-manual.md` の MCP `content` 必須化）
- `mapping/codex-to-claude.md` — **環境変数表の誤り3件を訂正**（`CODEX_HOME` / `OPENROUTER_API_KEY` / `DEBUG`）
- `mapping/claude-to-codex.md` — **パススコープルール「対応なし」を訂正**（ネスト `AGENTS.md` による部分対応と発火条件の差異）
- `.patrol-cache/url-metadata.json` — `excluded` に4グループ追加＋パターン書式の注記、`reconciled` 18 件を更新、ハッシュ更新
- `kb/update-history.md` — 本エントリ

### 次回以降の TODO

1. **（最優先）未突合 121 件の消化を続ける** — 今回初めて減少に転じた（131 → 121）。**新規追加 ≤ 突合件数のルールを守れば単調に減る**。Claude 側は `agents.md` / `how-claude-code-works.md` / `sandbox-environments.md` / `claude-ship.md` / `plugins/*`（約 25 ページ）、Codex 側は `agent-configuration/subagents.md` / `app-server.md` 以外の `enterprise/*` 3ページが優先
2. **未追跡 10 件の追跡対象化** — 未突合が 100 件を切ったら `agentskills.io` のスキル作成ガイド5ページ（`best-practices` / `evaluating-skills` / `optimizing-descriptions` / `quickstart` / `using-scripts`）と `agent-sdk` の `agent-loop` / `configuration` / `modifying-system-prompts` / `tool-search` を追加する。**スキル作成ガイドは `kb/skills/` の充実に直結する**
3. **「〜は変更不可」「〜のみサポート」という断定形も検査対象に加える** — 今回の `CODEX_HOME` の誤りは「対応なし」でも「〜固有」でもない断定形だったため、前回入れた `grep -n "対応なし\|固有"` では引っかからなかった。検査パターンの拡張が要る
4. **`changelog` 先行注記の本文収載確認** — `pluginRedirects` / `sandbox.network.allowLocalPorts` / `OTEL_LOG_TOOL_NAMES` / `CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL` の4件は前回時点で changelog のみ。**今回は Claude 側に新リリースがなく本文も該当ページが無変更だったため確認を見送った**。次回 `grep -rl` で確認する
5. **`cc-plugin-plan` mod とサイドバー計画の実挙動確認**（前回からの持ち越し）
6. **2027-01〜02 の期限が集中している点の棚卸し** — advisor 停止（1/5・1/20）、MCP スキル既定オン（1/21）、ネイティブインストールのバージョン固定（1/6）、auto モード大変更（2/16）。**残り2週間を切るので、テンプレート / 既存ハーネスへの影響を洗い出す専用の回を設ける**

---

## 2026-12-20 — 巡回の自己評価と patrol-docs スキルへの反映

`logs/evaluations/2026-12-20-patrol-docs-feedback.md` に自己評価を記録し、`.claude/skills/patrol-docs/SKILL.md` に反映した。

### 今回の最大の学び: 「対応なし」は未検証の主張であり、専用の検査手順が要る

前回の反省（索引突合を一般形に書き換える）は正しく機能した——Codex 側の索引も突合でき、第3の索引ソース `agentskills.io/llms.txt` も発見できた。**しかし同じ原因（一次情報と突合せずに「知らない＝対応なし」と書いた）による誤りが3件も残っていた。**

**索引突合は「新しい事実を取りこぼさない」手順であって、「既に書いてある誤った断定を見つけ直す」手順ではない。** `customization/memories.md` は前回の突合対象に入っていたのに、誰も `mapping/` の「メモリなし」と突き合わせなかった。さらに「Web 検索は Claude 側になし」に至っては、**`specs/claude/tools.md` に `WebSearch` が3箇所あるのに自リポジトリ内で矛盾していた**。

→ Phase 2 に **`grep -n "対応なし\|固有" mapping/*.md` で未検証主張を列挙し、その回に取得した領域のものを突き合わせる**手順を追加。**まず `specs/` 内で裏が取れないかを先に見る**ことも明記（外部取得より安い）。訂正後も「対応なし」73 件・「〜固有」39 件が未検証で残っている。

### 構造で担保した反省2: 「広げる」と「消化する」の収支が2回連続で赤字

未突合は 2026-12-19 に 89 件、今回 131 件と増え続けている。`reconciled` フラグは**赤字を可視化はするが解消しない**。「次回は消化に充てる」と散文で書くのは前回試して機能しなかった。

→ **新規追加件数 ≤ その回に突合した件数**という数値ルールを導入。**未突合が 100 件を超えている回は新規追加をゼロにして消化に専念する**。

### その他の反映

- **`excluded` グループ**: 索引突合で毎回列挙される未追跡数百件を、パターン＋理由で「見たうえで不要と判断した」側に落として再掲しない仕組み
- **抽出件数が想定と桁違いなら抽出コードを疑う**: 157KB のページから 7 キーしか取れなかったとき、危うく「収載済み」と誤判定するところだった（実際は 515 キー）。**中間結果を検算せずに結論へ進まない**
- ソース表に `agentskills.io` と検索 API を追加

### 更新ファイル

- `logs/evaluations/2026-12-20-patrol-docs-feedback.md` — 新規
- `.claude/skills/patrol-docs/SKILL.md` — 上記を反映
- `kb/update-history.md` — 本エントリ

---

## 2026-12-20 — 公式ドキュメント巡回

### 巡回の前提

前回巡回（2026-12-19）からの差分巡回。取得 228 URL（既存追跡 177＋新規 51）。`.md` ページで実変更があったのは 31 件、HTML ノイズ群のハッシュ変動が 16 件、新規 51 件、無変更 130 件。

**索引突合**: Claude 側 `llms.txt`（238 ページに増加。`self-hosted-agent-proxy` 系 8 ページが新設された）と Codex 側 `learn.chatgpt.com/llms.txt`（210 ページ）を突合し、**未追跡 291 件**を検出。全件を追うのではなく**明示的にトリアージ**し、ハーネス設計に効く 51 件を追跡対象に加え、**残りを `url-metadata.json` の `excluded` に理由付きで記録**した。

> **今回の構造的改善**: 「未追跡 291 件」は毎回再計算され、そのたびに「まだ見ていないのか、見たうえで不要と判断したのか」が区別できなかった。**`excluded` グループ（パターン＋理由）を持たせたことで、次回の未追跡リストは「本当に新しいページ」だけになる**。判断を覆したくなったらリストから外す。

**第3の索引ソースを発見**: `agentskills.io` が `/llms.txt`（11 ページ）と各ページの `.md` 版、さらに **`/.well-known/search?q={query}`（Cloudflare AI Search）によるサイト横断検索**を公開していた。前回まで「JS レンダリングで実カウント不能」としていたページ群のうち仕様本文は取得できるようになった（clients ページは `.md` でも JS レンダリングのままで、採用プラットフォーム数の実カウントは引き続き不能）。

### 検出した変更

**Claude Code: v2.1.353（2026-12-18）**。改善8件・バグ修正90件の大型リリース。

1. **（最重要）advisor ツールが非推奨化し2027年1月に停止** — `experimental` → `deprecated`。停止日はサブスク / Console が 2027-01-05、Claude Platform on AWS / GCP が 2027-01-20。延命は新環境変数 `CLAUDE_CODE_ENABLE_DEPRECATED_ADVISOR=1`。**公式推奨は「`/model` で単一の強いモデルを選ぶ」**。`/advisor` / `--advisor` / `advisorModel` の全経路に非推奨表記が入った
2. **設定の優先順位に例外が追加（ハーネス影響大）** — `disableAllHooks` / `disableSkillShellExecution` / `"skipWebFetchPreflight": false` は **user settings がプロジェクトの `.claude/settings.json` に勝つ**（`settings.local.json` には負ける）。**配布ハーネスがプロジェクト側で緩められなくなった**
3. **`mcp_tool` フックがサーバー接続喪失時にアクションをブロックしうる** — 通したいなら `"onFailure": "continue"` を明示
4. **`SubagentStop` × `SubagentHandback` の挙動が反転** — `last_assistant_message` がレポート本文を持つようになり、ブロックも可能に。**specs に書いてあった回避策が不要になった**
5. **フォルダ信頼ダイアログが簡素化** — ルール / フック / 設定ファイルの一覧表示をやめた。あわせて `permissions` 本文に「信頼したフォルダのファイルはフックや `apiKeyHelper` 経由でコマンドを実行できる。自分が書いていないリポジトリは `.claude/` と `.mcp.json` を全部読んでから信頼せよ」という警告が追加
6. **MCP サーバー由来スキルが GA**、`skipAutoPermissionPrompt` が無効化、**Code Review がコンパイラ / 型チェッカの捕まえるエラーを探さなくなった**
7. **2027-02-16 の auto モード大変更が予告** — `CLAUDE_CODE_AUTO_MODE_SERVER=0` がクラウド外で無視される / プランモードで権限プロンプトに切り替わる条件 / **シークレットを足すフックはアクションを走らせられなくなりうる** / ワークフローのサブエージェントは schema 4,096 文字以内
8. mods の **`BesidePrompt`** render site（v2.1.331+。プロンプト横の常駐ステータス。要フルスクリーン）を specs 未収載だったため収載

**Codex: 安定版 0.179.0 のまま**（プレリリースは 0.180.0-alpha.8 まで進行）。**Codex 系 `.md` ドキュメントは全件バイト単位で同一**。

### 今回の最大の成果: 誤った「対応なし」を3件訂正した

前回巡回は `permissions.deny` → 「Codex に対応なし」という誤りを訂正した。**今回、同じ原因（一次情報と突合せずに「知らない＝対応なし」と書いた）による誤りがさらに3件見つかった。**

| 箇所 | 従来の記述 | 実際 |
|:--|:--|:--|
| `mapping/claude-to-codex.md` §9、`shared-concepts.md` §12 | **「Codex にメモリシステムなし」**（6箇所） | **`[features] memories = true` でローカルメモリ機構が動く**。`memories.*` 14 キー、`/memories` コマンド、`$CODEX_HOME/memories_v2/`。公式ページ `customization/memories` が一次情報 |
| `mapping/shared-concepts.md` §12 | **「Web 検索は Codex 固有、Claude 側はなし」** | **Claude には `WebSearch` / `WebFetch` がある**。Codex 側は `web_search` の4モード（`disabled`/`cached`/`indexed`/`live`）で、**段階を選べる**のが差分 |
| `mapping/shared-concepts.md` §12 | **「プラグインは Claude 固有、Codex 側はなし」** | **Codex にもマーケットプレイス機構がある**（`codex plugin marketplace`、`marketplaces.*`、`plugins.<plugin>.*`、`/plugins`）。管理統制キーまで対応する（`pluginRedirects` ↔ `restrict_to_allowed_sources`） |

**さらに前回巡回が収載した事実そのものを1件訂正した**: v2.1.352 の「`deny` / `ask` ルールが MCP ツールの個別パラメータを対象にできるようになった」は、**changelog の文面だけを根拠にした誤り**。`permissions` ページ本文（今回取得）の `Match by input parameter` 節は、**パラメータ指定は `--disallowedTools` フラグ専用で、設定ファイルをロードする際は括弧を含む `mcp__` ルールを読み飛ばす**と明記している（invalid-settings ダイアログと `claude doctor` に列挙される）。`.claude/settings.json` に書いたハーネスは**ルールが黙って無効化され保護が一切かからない**。

### 積み残し TODO の決着

- **（決着）`specs/codex/configuration.md` と `config-file/config-reference.md` の全キー突合**（TODO 2） → 実施。**515 キー / トップレベル 103 ルートのうち 53 ルートが specs/codex/ 全体に一度も現れていない**（キー単位 468 件未収載）ことを測定し、**ハーネス設計に直結する 40 キー強を §1.4 として新規収載**（指示注入系・自動レビュー・コンパクション・`allowed_*` 群・メモリ・マーケットプレイス統制）。残りの未収載ルートは §1.4.8 に一覧化し、**`model_providers.*` を次回最優先**、`browser_use` / `computer_use` は採用時に深掘り、`application` / `desktop` / `in_app_browser` / `notice` / `analytics` は**ハーネス設計に効かないので以後積み直さない**と判断を明記した
- **（決着）「changelog 先行」注記の本文収載確認**（前回導入した手順） → `grep -rl` で確認し、**`CLAUDE_CODE_DISABLE_ULTRATHINK` / `CLAUDE_CODE_DISABLE_LOOPED_CROSS_CERT_DROP` / MCP 説明文 4,096 文字の3件は本文収載済み**だったため注記を解除。**`pluginRedirects` / `sandbox.network.allowLocalPorts` / `OTEL_LOG_TOOL_NAMES` / `CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL` の4件は依然 changelog のみ**なので注記を維持
- **（部分消化）未突合ページの解消**（TODO 1） → `reconciled` フラグにより、今回 Phase 2 の対象が機械的に決まった。36 ページを突合済みにしたが、**新規 51 件を加えたため未突合は 89 → 131 に増えた**（下記 TODO 参照）

### 次回以降の TODO

1. **（最優先）`model_providers.*`（約35サブキー）の収載** — Bedrock / GCP / ゲートウェイ構成に直結。specs/codex に一度も現れていない
2. **未突合 131 件の消化** — `reconciled == false` で機械的に列挙できる。**Claude 側 `agents.md` / `checkpointing.md` / `how-claude-code-works.md` / `sandbox-environments.md` / `server-managed-settings.md` / `claude-ship.md` / `plugins/*`、Codex 側 `developer-commands.md`（64KB）/ `agent-configuration/subagents.md` / `reference/commands.md`** が優先。**今回のように「新規追加＞突合」のペースを続けると差は開く一方なので、次回は新規追加を絞って消化に充てる**
3. **`specs/codex/commands.md` と `reference/commands.md` / `developer-commands.md` の突合**（270 行 vs 26KB＋64KB。前回からの持ち越し）
4. **Claude 側 `agent-sdk/*`（今回 6 ページを追跡対象に追加、未突合）** — `hooks` / `permissions` / `plugins` / `skills` / `subagents` / `claude-code-features` は CLI と仕様を共有しうる
5. **`cc-plugin-plan` mod とサイドバー計画の実挙動確認**（前回からの持ち越し。`ExitPlanMode` フックによる計画承認ゲートを持つハーネスでの影響をドッグフーディングで確かめる）
6. **2027-01〜02 の期限が集中している点の棚卸し** — advisor 停止（1/5・1/20）、MCP スキル既定オン（1/21）、ネイティブインストールのバージョン固定（1/6）、auto モード大変更（2/16）。**テンプレート / 既存ハーネスへの影響を期限前に洗い出す専用の回を設ける価値がある**

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.353 セクション新設（非推奨化 / 追加 / 変更 / 2027-02-16 予告 / 主要バグ修正）、2026-12-20 巡回記録、**v2.1.352 の MCP パラメータ記述の訂正**
- `specs/claude/configuration.md` — **advisor 非推奨化**、`CLAUDE_CODE_ENABLE_DEPRECATED_ADVISOR` 新設、`skipAutoPermissionPrompt` の無効化、**§2.2 に user > project の例外3キーを追記**、`CLAUDE_CODE_AUTO_MODE_SERVER` / `useAutoModeDuringPlan` に 2027-02-16 の変更、**MCP パラメータ指定 deny ルールの訂正**、changelog 先行注記の解除2件
- `specs/claude/hooks.md` — **`SubagentHandback` の挙動反転を訂正**、`mcp_tool` フックの接続喪失時ブロックと `onFailure: "continue"`、**§4.4 に信頼ダイアログ簡素化と `apiKeyHelper` 警告**、`FileChanged` の修正、**シークレットを足すフックの 2027-02-16 問題**
- `specs/claude/mcp.md` — **§8.15 を GA 表記に**（Desktop 段階ロールアウトの但し書き削除）、4,096 文字の changelog 先行注記を解除
- `specs/claude/skills-and-commands.md` — `/advisor` 非推奨、**`/code-review` のレビュー範囲縮小**、**`BesidePrompt` render site を新規収載**、`/ship` の資格情報保存先とマージブロックの文言
- `specs/claude/tools.md` — `CronCreate` の 30 日期限、**`find` の `-prune` ＋ `-delete` 拒否**
- `specs/codex/changelog.md` — 2026-12-20 巡回記録（安定版据え置き）
- `specs/codex/configuration.md` — **§1.4 を新規収載**（一次リファレンス突合で判明した未収載キー 40 件強＋未収載ルート一覧と優先度判断）
- `mapping/claude-to-codex.md` — **§9 メモリシステムを全面訂正**、**§3.1.1 に auto モード ↔ 自動レビューの対応を新規収載**、`/memory` ↔ `/memories`、`CLAUDE_CODE_DISABLE_AUTO_MEMORY` の訂正
- `mapping/shared-concepts.md` — **§12 の「Web 検索」「メモリシステム」「プラグイン」3行を訂正**、§永続メモリの備考を明確化
- `kb/skills/sources.md` — agentskills.io の取得経路改善（`llms.txt` / `.md` / 検索 API）と仕様 1.0 据え置き、GitHub スター数更新、**`openai/codex-plugin-cc` が約5ヶ月更新停止している事実**
- `kb/skills/_index.md` — `last_patrol` を 2026-12-20 に更新
- `.patrol-cache/url-metadata.json` — **`excluded` グループを新設**（未追跡 291 件のトリアージ結果を理由付きで永続化）、冗長な HTML 版 3 URL を削除、`reconciled` を更新
- `kb/update-history.md` — 本エントリ

---

## 2026-12-19 — 巡回の自己評価と patrol-docs スキルへの反映

`logs/evaluations/2026-12-19-patrol-docs-feedback.md` に自己評価を記録し、`.claude/skills/patrol-docs/SKILL.md` に反映した。

### 今回の最大の学び: 反省をソースに紐づけて書くと、同じ穴を別のソースに残す

前回の反省を受けて入れた `llms.txt` 突合手順は、**`code.claude.com/docs/llms.txt` を名指しした bash スニペット**として書かれていた。そのため**Codex 側には同じ穴がそのまま残り**、`learn.chatgpt.com/llms.txt` の 210 ページ中5本しか追跡していなかった。結果として **Codex の権限ルール機構（`.rules` / `prefix_rule()`）が specs に存在せず、`mapping/` には「`permissions.deny` は Codex に対応なし。AGENTS.md に書け」という誤った変換ルールが載っていた**。

→ Phase 1 を「**巡回対象の全ドキュメントソースについて、その索引と `url-metadata.json` を突合する**」という一般形に書き換え、**索引を持つソースの一覧表**をスキルに置いた。

### 構造で担保した反省2: 未突合ページが `unchanged` で素通りする

巡回対象を広げた回は追加ページの大半を specs と突合しないまま本文キャッシュに保存するため、**次回それらは `unchanged` 判定で Phase 2 から外れ、「一度も読んでいないのに永久に読まれないページ」になる**。前回（28 ページ）と今回（74 ページ）で2回続けて起きかけ、**散文の TODO は2回とも機能しなかった**。

→ `url-metadata.json` に **`reconciled: true|false`** を導入し、**Phase 2 の対象を「`changed` または `reconciled == false`」**とした。TODO の文章ではなくデータ構造で担保する。今回の時点で `reconciled: false` は 89 件。

### その他の反映

- **「changelog 先行」と注記したキーは次回に本文収載を確認する手順**（v2.1.352 で4件まとめて発生。過去に `onFailure` / `autoCompactWindow` で注記が残り続けた）
- カバレッジ確認は `grep -rc` ではなく **`grep -rl`** を使う（`path:0` が並んで非ゼロが埋もれる）

### 更新ファイル

- `logs/evaluations/2026-12-19-patrol-docs-feedback.md` — 新規
- `.claude/skills/patrol-docs/SKILL.md` — 上記4点を反映
- `kb/update-history.md` — 本エントリ

---

## 2026-12-19 — 公式ドキュメント巡回

### 巡回の前提

前回巡回（2026-12-18）からの差分巡回。**Phase 1 で `llms.txt` との機械的突合を実施**し、Claude Code 側は 230 ページ中 102 件しか追跡していなかった状態から、ハーネス設計に効く 42 ページを追加した。

**さらに今回は Codex 側の同じ穴を塞いだ**。前回まで Codex 側の追跡は changelog / `hooks.md` / `build-plugins.md` / `app-server.md` / `build-skills.md` の5本だけで、**`learn.chatgpt.com/llms.txt` が列挙する 210 ページのうち `config-file/config-reference.md` / `agent-configuration/rules.md` / `permissions.md` / `sandboxing.md` / `reference/commands.md` といった中核ページが丸ごと未追跡**だった。`specs/codex/configuration.md` は過去の巡回で得た断片と app-server リファレンス由来の記述で組み上がっており、**一次情報である設定リファレンスと突合されていなかった**。今回 32 ページを追加取得した。

取得は計 177 URL（Claude 側 144＋Codex 側 32＋`learn.chatgpt.com/llms.txt`）。`kb/skills/_index.md` の `last_patrol` が 2026-12-13（6日前）のため、**Phase 3.5（スキルエコシステム巡回）はスキップ**した。

### 検出した変更

**Claude Code: v2.1.352（2026-12-17）**。改善6件・バグ修正73件の大型リリース。ハーネス観点の目玉:

1. **`deny` / `ask` ルールが MCP ツールの個別パラメータを対象にできるようになった** — `mcp__github__create_pull_request(repo:acme*)`。「この MCP ツールは特定リポジトリに対してのみ禁止」が書けるようになった。**settings-reference / permissions ページには未収載＝changelog 先行**
2. **サブエージェントからメッセージが届くと、1分以上動いているコマンドがバックグラウンドへ移され、`PostToolUse` フックが「出力なしの成功」を受け取る**（Bedrock / Vertex / Foundry またはテレメトリオフ時）。v2.1.349 の `sleep` の件が `sleep` 以外へ広がった形で、**サブエージェントを並走させるハーネスでは任意の長時間コマンドの出力がフックから見えなくなる**
3. **`/code-review` の nit / pre-existing 既定非表示と「見逃したバグを探す」挙動が `claude -p` / VS Code にも適用**（Opus 5.5 / Fable の max 未満 effort）。**CI で件数を閾値判定しているハーネスは挙動が変わる**
4. **`/code-review --stack`** — 積み上げブランチをまとめてレビューし findings をブランチ別にグルーピング、`--comment` で各ブランチの PR に投稿
5. **（破壊的）セルフホストランナーで workspace trust 有効時、`EnterWorktree` がサブモジュールやセッション開始時以外のリポジトリを拒否**
6. **managed settings の `PreToolUse` フックが `updatedInput` にツール未定義のフィールドを返すとビルトインツールが拒否される問題を修正** — managed でフックを配るハーネスは返すキーをツールのスキーマに厳密に合わせること
7. 新キー **`pluginRedirects`**（Managed。プラグインを組織管理の検証済みコピーへ移行、有効状態とオプションを引き継ぐ）/ **`sandbox.network.allowLocalPorts`**（macOS。localhost の特定ポートのみ許可）/ **`OTEL_LOG_TOOL_NAMES`**（MCP・スキル・プラグイン名をテレメトリへ。**スキル棚卸しに使える**）。いずれも changelog 先行
8. **削除**: `CLAUDE_CODE_ENABLE_XAA` 系の実験的 MCP サインイン（`claude mcp xaa` / `--xaa` / `oauth.xaa` / `xaaIdp`）。specs には元から未収載だったため訂正は不要だった
9. **`CLAUDE_CONFIG_DIR` が `~` 始まりだと展開されず、プロジェクトごとに別の config フォルダができる**旨の起動時警告
10. 重大バグ修正: **worktree 削除が内部にマウントされたディスク / フォルダのファイルを消す（Linux / WSL）**、**`claude purge` が似たパスの別プロジェクト（`my-app` の purge で `my_app`）のセッションを消す**

**ドキュメント本文のみの変更（changelog に出ない）**:

- **Skills over MCP の public beta 表記が外れ、2027-01-21 に Team / Enterprise で既定オンになることが告知された**。オフのままにするには**コネクタ側の「Keep disabled」と managed settings の `disableDirectMcpSkills: true` の両方**を 1/21 までに設定する。**`Skill(mcp__<server>__*)` の deny ルールを持たないハーネスは、1/21 を境に未検査のスキルがスキル一覧に混ざる**
- コネクタ由来スキルは **v2.1.347 以降が必要**。Enterprise のカスタムロールには Roles 側で「Skills over MCP」権限が別途必要
- ZDR / CMEK 組織でのスキャン例外と可否条件の整理が変わった（旧記述は誤りになっていたため訂正）
- **Claude Ship Admin 権限による管理委譲**（Enterprise）。Owner 以外が Code Review / PR Steward / Claude Approvals を設定できる。**管理ページ URL も `admin-settings/claude-code#code-review` → `admin-settings/claude-ship#code-review` へ移動**
- settings-reference: `modelPricing` の `overrides` は5単価すべてが必要（レガシー `cacheWrite` が未設定分を埋める）、Haiku 5.5 の `longPrompt` は `abovePromptTokens: 100000` を含む。`attributionProject` の優先順位にクラウドセッション / Remote Control の規則とサブフォルダ規則が追加

**Codex CLI: 0.179.0（2026-12-17）**。TUI 中心だが2点が効く:

- **サンドボックス化コマンドを「サンドボックス制限なし」で再試行する際に、別途の承認を要求する**ようになった（#67933）。**承認1回で通る前提の無人運用はここで止まりうる**
- **読み取り専用のサンドボックス制限がシンボリックリンク経由のディレクトリアクセスでも維持される**（#68036）。`allowRead` 制限の迂回穴が塞がれた
- ほか `/mcp login` のサーバー名補完、Linux ARM64 向け静的リンク ripgrep 同梱（Alpine 対応）

**Codex ドキュメント（新規追跡で判明した未収載仕様）**:

- **`.rules` ファイルと `prefix_rule()`** — Starlark による実行ポリシー。`specs/codex/` に `rules` の言及が1箇所（`granular.rules` の行）しかなく、**Codex 側の権限ルール機構そのものが未収載だった**。最重要はシェルラッパーの扱いで、**プレーンな線形チェーンは個別コマンドに分割評価されるが、リダイレクト・コマンド置換・変数代入・ワイルドカード・制御構文を含むと `bash -lc` 全体として判定され、個別コマンドの allow ルールが効かない**
- **権限モード（Approve for me / Ask for approval）** — `permission-modes` ページ自体が未追跡だった

### 積み残し TODO の決着

- **（決着）`[permissions.<name>.network]` の managed 制約と execpolicy ルールを app-server README 待ちにしていた件** → 公式ドキュメント `agent-configuration/rules` を取得できたので `specs/codex/configuration.md` §5.5 として収載
- **（決着）`SKILL.json` と `agents/openai.yaml` の優先関係**（3回積み残し） → 公式スキルドキュメントは `SKILL.md` ＋ `agents/openai.yaml` のみを規定し **`SKILL.json` に一切言及していない**。`SKILL.json` が現れるのは app-server リファレンス（クライアント実装者向け RPC 仕様）だけなので、**ハーネスが書く側として従うのは `agents/openai.yaml` のみ**と結論し、§6.5 に明記して以後再掲しないこととした

### 次回以降の TODO

1. **（最優先）今回新規追加した 74 ページ（Claude 42＋Codex 32）のうち、specs と突合したのは Codex 側の `agent-configuration/rules.md` / `permission-modes.md` / `build-skills.md` の3件のみ**。残りは**ハッシュと本文を `.patrol-cache/md/` に保存しただけ**なので、次回は「unchanged だから見なくてよい」と判断してはならない。**未突合のまま本文キャッシュに入れたページは、差分が出なくても一度は specs とカバレッジ突合する必要がある**。特に harness 設計に効くのは Claude 側 `agents.md` / `checkpointing.md` / `how-claude-code-works.md` / `sandbox-environments.md` / `server-managed-settings.md` / `claude-ship.md` / `plugins/*`、Codex 側 `config-file/config-reference.md`（157KB）/ `developer-commands.md`（64KB）/ `permissions.md` / `sandboxing.md` / `agent-configuration/subagents.md` / `reference/commands.md`
2. **`specs/codex/configuration.md` と `config-file/config-reference.md` の全キー突合** — 今回 157KB の一次情報を初めて取得したが、`.rules` / 権限モード以外のキーは突合していない。**specs/codex 側は Claude 側ほど一次情報と照合されていない**ため、専用の回を設ける価値がある
3. **`specs/codex/commands.md` と `reference/commands.md` / `developer-commands.md` の突合**（270 行 vs 26KB＋64KB。カバレッジに差がある可能性が高い）
4. **Claude 側の未追跡で残っているページ**: `agent-sdk/*`（34 ページ）/ `self-hosted-environments-*` / `claude-apps-gateway-*` / `llm-gateway-*` / `desktop-ssh-*` / `vs-code-*`。Agent SDK は CLI ハーネスとは別製品だが、`agent-sdk/hooks.md` / `plugins.md` / `skills.md` / `permissions.md` は仕様が CLI と共有されうるので次回判断する
5. **`cc-plugin-plan` mod とサイドバー計画の実挙動確認**（前回からの持ち越し。`ExitPlanMode` フックによる計画承認ゲートを持つハーネスでの影響をドッグフーディングで確かめる）

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.352 セクション新設、2026-12-19 巡回記録
- `specs/claude/configuration.md` — `deny` / `ask` の MCP パラメータ指定、新キー `pluginRedirects` / `sandbox.network.allowLocalPorts`、新環境変数 `OTEL_LOG_TOOL_NAMES` と未収載だった `USE_BUILTIN_RIPGREP`、`CLAUDE_CONFIG_DIR` の `~` 警告、`wheelScrollAccelerationEnabled` 既定変更、`modelPricing` の補足、バックグラウンド化と `PostToolUse`
- `specs/claude/mcp.md` — **§8.15 に 2027-01-21 の既定オン化の警告ブロックを新設**、public beta 表記の削除、コネクタスキルの v2.1.347 要件、カスタムロール権限、ZDR / CMEK の可否条件とスキャン例外の訂正
- `specs/claude/skills-and-commands.md` — `/code-review --stack` と `-p` / VS Code への nit 非表示適用、**§2.7.2 に Claude Ship Admin 委譲の注記**と管理ページ URL 移動
- `specs/claude/hooks.md` — managed `PreToolUse` の `updatedInput` 未定義フィールド問題の修正を追記
- `specs/claude/tools.md` — バックグラウンド化の範囲拡大、**`EnterWorktree` の破壊的変更**、`Artifact` 上限 32 MiB
- `specs/codex/changelog.md` — CLI 0.179.0 セクション新設、2026-12-19 巡回記録
- `specs/codex/configuration.md` — **§5.5 `.rules` / `prefix_rule()` を新規収載**、**§5.6 権限モードを新規収載**、§6.5 に `SKILL.json` との優先関係の決着を明記
- `mapping/claude-to-codex.md` — **§3 権限対応表の訂正**（`permissions.deny` は `prefix_rule(decision="forbidden")` に対応。従来「対応なし。AGENTS.md に書け」としていたのは誤り）
- `mapping/shared-concepts.md` — **§4 権限管理の対照表の訂正**（個別許可・個別拒否が対応付く。`codex execpolicy check` によるルールの CI 検証を Codex 固有の強みとして追加）
- `kb/update-history.md` — 本エントリ

---

## 2026-12-18 — 巡回の自己評価と patrol-docs スキルへの反映

`logs/evaluations/2026-12-18-patrol-docs-feedback.md` に自己評価を記録し、`.claude/skills/patrol-docs/SKILL.md` に反映した。

### 今回の最大の学び: 巡回対象 URL が `llms.txt` の 1/3 しかなかった

スキルは「`llms.txt` からドキュメント一覧を取得」と書いていたが、**実際には前回キャッシュの URL セットをそのまま再取得していただけ**で、一覧との突合をしていなかった。結果、**230 ページ中 74 件しか巡回対象になっておらず**、`permissions.md` / `permission-modes.md` / `ship-command.md` / `approvals*.md` / `pr-steward.md` / `worktrees.md` / `sessions.md` / `headless.md` / `sandbox-*.md` / `plugins/*.md` といった**ハーネス設計の中核ページが丸ごと未追跡**だった。

**積み残し TODO #1 が3回消化されなかった根因もこれ**である。ページが巡回対象に入っていないので、「TODO に書いてあるから思い出す」以外に当たる経路が無かった。前回追記した「巡回中に発見した URL は追加する」は**偶然の発見を拾う受動的な規則**にすぎず、網羅性を担保しない。

→ スキルの Phase 1 冒頭に **「`llms.txt` と `url-metadata.json` を `comm` で機械的に突合し、未追跡ページを列挙する」** を必須手順として明記した。今回この突合で 28 URL を追加し、対象は 74 → 102 になった。

### その他のスキル反映

- **取得スクリプトは一度ファイルに書き出してから `xargs` に渡す** — 前回スキルに書いた並列取得ワンライナー（`sh -c` にクォート結合で `$W` を埋める形）は **`xargs: command line cannot be assembled, too long` で 74 件中 3 件しか取得できなかった**。**スキルに載せるコマンドは、その回に実際に通った形で載せること**
- **「機能の削除」は diff の `-` 側に現れる** — `SendFeedback` は 2026-12-07 に削除されていたのに 11 日間 specs に1節まるごと残っていた。削除は changelog の `Removed` に出ないことがあり、本文では「表の行が WARNING に置き換わる」「節が丸ごと消えて1段落になる」形で現れる。**diff の `-` 側に 10 行以上の塊があったら文言整理ではなく機能削除を疑う**

### 構造的に機能し続けているもの

- `.patrol-cache/md/` の本文キャッシュ（3回連続）
- 「積み残し TODO は収載するか価値がないという判断を書いて閉じる」方式（2回目。今回 `ship-command*` / `approvals*` / `pr-steward*` を決着）
- 「変更が検出されたページでは specs の既存記述を逆向きに検証する」（今回5点の訂正を生んだ）

### 更新ファイル

- `logs/evaluations/2026-12-18-patrol-docs-feedback.md` — 自己評価（新規）
- `.claude/skills/patrol-docs/SKILL.md` — Phase 1 に `llms.txt` 突合の必須手順、並列取得スニペットの修正、Phase 2 に削除検出ルール
- `kb/update-history.md` — 本エントリ

---

## 2026-12-18 — 公式ドキュメント巡回

### 巡回の前提

前回巡回（2026-12-17）からの差分巡回。巡回対象 74 URL を全件並列再取得（失敗0・空0）。**変化 49 / 一致 25**。`kb/skills/_index.md` の `last_patrol` が 2026-12-13（5日前）のため、**Phase 3.5（スキルエコシステム巡回）はスキップ**した。

`.patrol-cache/md/` との `diff` で、code.claude.com 配下の実変更 33 ページを行単位で特定できた（最大 120 行、22 ページは 10 行以下）。**前回に続き本文キャッシュが機能し、精読量を実変更分に絞れた**。

**今回の最大の収穫は巡回対象 URL の拡張**である。`llms.txt` に載る 230 ページのうち**巡回対象は 74 件しかなく、`permissions.md` / `permission-modes.md` / `ship-command.md` / `approvals*.md` / `pr-steward.md` / `worktrees.md` / `sessions.md` / `headless.md` / `statusline.md` / `sandbox-*.md` / `plugins/*.md` といったハーネス設計の中核ページが未追跡だった**。今回 28 URL を追加取得し、積み残し TODO #1 を決着させた。

### Claude Code: v2.1.349（2026-12-16）を反映

改善5件・バグ修正58件の大型リリース（v2.1.350 / v2.1.351 は同日のバグ修正のみ）。ハーネス観点で影響が大きいもの:

1. **（最重要）サンドボックス化セッションがシェル起動ファイルを空のフォルダで実行する（macOS / Linux）** — **プロジェクト限定のエイリアス・関数が読み込まれない**。Claude Desktop では変数も読み込まれない（settings の `env` を使う）。あわせて**ネットワーク未許可サイトへのコマンドは即座に失敗し、ターン終了後にカードで許可を尋ねる**方式に変わった（`Ctrl+X O` / `Ctrl+X Y`）。`.zshenv` 等を毎コマンド読むシェルでは、変数を設定する Bash コマンドがサンドボックス外で走る前に確認を求める（`claude -p` では拒否）。`allowRead` / `allowWrite` の**末尾が空白のパス**はその正確な名前のみを開くようになった
2. **`ConfigChange` の `skills` matcher が対象拡大** — `.claude/skills/` だけでなく **user / project の `.claude/commands/` と `.claude/agents/` の Markdown 変更でも発火する**。**「スキルだけを対象にしたい」フックは matcher では絞れなくなった**ので入力のパスで判定する
3. **`sleep` を含むコマンドがブロックされず実行されるようになった（全プロバイダ）** — タイムアウト時またはユーザーのメッセージ送信時にバックグラウンドへ移るが、**`PostToolUse` フックは出力をほとんど / 全く受け取らない**。`sleep` 待機の結果をフックで検査するハーネスは成立しないので、待機は `Monitor` ツールへ寄せる
4. **`permissionDecision: "defer"` の複数同時 defer が挙動変更** — pending は最大1件（フックが最初に defer したもの）で、**残りは拒否されて Claude に再呼び出しが促される**（フックは再試行時に再度走る）。ストリーミングなし再試行では全件拒否。**対話ターミナルのメイン会話で `defer` を返すと通常の権限フローに流れる**と文言が改訂された
5. **（ハーネス配布に影響）プラグインの自動取得が止まった** — プロジェクトの `extraKnownMarketplaces` がある場合は未インストールの `enabledPlugins` をロードせず、マーケットプレイスをプロジェクトだけが宣言している / プロジェクトがカスタム環境変数を設定している場合は自分の `enabledPlugins` もダウンロードしない。**`claude plugin install` / `/reload-plugins` をセットアップ手順に明記する必要がある**
6. **同時実行サブエージェントの既定上限が 20 → 64**（メモリ 4 GB 以下の環境では 32）
7. **MCP サーバーのイベント購読**が Pro / Max / Ultra のオプトイン beta として告知（`CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1`）。**specs 未収載だったので `mcp.md §8.2.1` として新規収載**
8. **`git status` / `diff` / `log` が先に確認を求めるようになった**（例外は auto モード）。リポジトリ内の一部フォルダだけを信頼している場合は**最上位フォルダを信頼する**か、ホームなら `--add-dir ~`
9. **（破壊的）セルフホストランナーで `--trust-workspace false` のとき、ビルトイン名（`Explore` 等）を持つ project サブエージェントが無視される**。リネームが必要
10. **フックが継承しない環境変数に `CLAUDE_CODE_OAUTH_TOKEN` が明記された** — **フックや Bash コマンドの中から `claude -p` を起動する設計は `Not logged in` で失敗しうる**ので、そのフック内で `ANTHROPIC_API_KEY` 等を明示設定する
11. `/design consent` / `/design revoke` / `/design-login` を削除。`CLAUDE_CODE_WEB_SEARCH_MODEL` 新設（WebSearch の検索実行・要約モデルを指定、`inherit` 可）。Claude Platform ビルトインプラグイン追加

### specs の既存記述の訂正・意味変更（5点）

1. **Claude 起草フィードバックは 2026-12-07 に削除されていた** — `SendFeedback` ツール・ドラフトカード・`/feedback` キュー・設定キー `feedbackDrafts`・環境変数 `CLAUDE_CODE_SEND_FEEDBACK` がすべて廃止。specs は丸ごと1節（tools.md §6）を機能解説として持っていた。**managed settings や `env` に `feedbackDrafts` を書いているハーネスは無効キーを抱えている**
2. **`CLAUDE_PLUGIN_ROOT` / `CLAUDE_PLUGIN_DATA` を読めるのはプラグインのフックスクリプトだけ** — 従来 specs は「exec / shell 両形式とも3変数すべてをエクスポートする」と書いていた
3. **`theme` の既定は `"dark"` 固定ではない** — 初回セットアップ完了までは `"auto"`、セットアップで選んだテーマが保存され、以後は未設定なら `"dark"`
4. **`idleCompaction: false` は resume 時の自動要約も止める** — `Resumed from a summary to save usage` が出たら resume したセッションがコンパクトされている
5. **`Artifact` ツールは HTML のみ** — 公式記述から Markdown が外れた

### 積み残し TODO #1 の決着: `/ship` / `/steward` と Claude Ship エージェント群を収載

3回連続で積まれていた `approvals-*` / `pr-steward-*` / `ship-command*` を精査し、**`specs/claude/skills-and-commands.md` に §2.7 として収載**した。運用手順の網羅ではなく「ウォッチ中に何が自動で起き、何がハーネスの前提を壊すか」に絞っている。要点:

- **`/ship` / `/steward` はユーザーのセッション内・ユーザー名義・ユーザーの使用量**で動き、**Claude Ship の3エージェント（Code Review / PR Steward / Claude Approvals）は Claude GitHub App として組織課金で動く**。ハーネスからは後者を起動できないので、**同じ PR に両方が働きうる前提で設計する**
- **ウォッチが終わる条件が広い**: 別ブランチへの checkout、`git push -u` / `git branch -u` による git 設定変更、`/clear` / `/resume` / `/branch`、別のウォッチや `/loop` の開始、ターミナルでの `Esc` 1回（確認なし）。**ハーネスの定型作業がウォッチを黙って終わらせうる**
- **リポジトリにウォッチ指示を置ける**: `.claude/skills/steward/SKILL.md`（PR Steward も同じファイルを読む）。ただし**ウォッチ中に自分で編集するとウォッチが終了する**
- **「先に確認して」はハーネスで強制できない**と公式が明記。承認ゲートが要るならウォッチを使わず `/code-review` + 手動プッシュにする
- **Claude Approvals の落とし穴**: **ポリシーファイルを置くと、その配下のファイルだけを変更する PR では自動 Code Review が止まる**（observe モードでも）。維持するにはルールの `advisory` に `claude/code_review` を列挙する。`seats: 0` は人のレビュー無しのマージを許す

### Codex CLI: 変更なし

安定版 CLI は **0.178.0（2026-12-15）のまま**。公式 changelog ページの先頭エントリも 0.178.0 で変わらず、GitHub プレリリースは 0.179.0-alpha.5.1 / 0.180.0-alpha.2（2026-12-16〜17）まで進行したが安定版の新リリースなし。**Codex 系の `.md` ドキュメント（`hooks.md` / `build-plugins.md` / `app-server.md` / `build-skills.md`）は今回いずれもハッシュ一致＝実変更なし**だった（HTML 版は例によってビルド ID でハッシュが動いた）。

### 次回以降の TODO

1. **巡回対象 URL をさらに広げる**: 今回追加した 28 件を `url-metadata.json` に登録済み。残る未追跡で harness 設計に効きうるページは `channels-reference.md` / `agent-sdk/*`（34 ページ）/ `self-hosted-environments-*` / `monitoring-usage.md` / `errors.md` / `claude-code-on-the-web.md`。**`llms.txt` 230 ページ中の未追跡を毎回機械的に突合する手順をスキルに入れる**
2. **今回追加取得した 28 ページのうち、精読したのは `permissions.md` / `permission-modes.md` / `ship-command.md` / `approvals.md` / `pr-steward.md` の5件のみ**。残り（`worktrees.md` / `sessions.md` / `headless.md` / `statusline.md` / `sandbox-setup.md` / `sandbox-reference.md` / `plugins/*` / `claude-directory.md` / `context-window.md` / `hooks-guide.md` / `plugin-evals.md` / `code-review.md` / `scheduled-tasks.md` / `channels.md` / `agent-view.md`）は**次回 `diff` 基準として `md/` に保存済み**なので、次回は specs とのカバレッジ突合を行う
3. **`SKILL.json` と `agents/openai.yaml` の優先関係を確認する**（Codex。前回からの持ち越し）
4. **`cc-plugin-plan` mod とサイドバー計画の実挙動確認**（前回からの持ち越し。`ExitPlanMode` フックによる計画承認ゲートを持つハーネスでの影響をドッグフーディングで確かめる）

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.349 / v2.1.350 / v2.1.351 セクション新設、2026-12-18 巡回記録
- `specs/claude/hooks.md` — `ConfigChange` の `skills` matcher 拡大、`defer` の複数同時 defer と対話セッションでの扱い、フックが継承しない環境変数（`CLAUDE_CODE_OAUTH_TOKEN`・入れ子 `claude -p`）、`CLAUDE_PLUGIN_ROOT` / `CLAUDE_PLUGIN_DATA` の訂正、`StopFailure` の Azure 注記、`PermissionRequest` の mcp_tool 決定
- `specs/claude/configuration.md` — v2.1.349 サンドボックス変更ブロック新設、`enabledPlugins` の自動取得停止、`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` 既定変更、新環境変数9件、新設定キー2件、`feedbackDrafts` / `CLAUDE_CODE_SEND_FEEDBACK` 廃止、`theme` / `idleCompaction` の訂正
- `specs/claude/skills-and-commands.md` — **§2.7 `/ship` / `/steward` と Claude Ship エージェント群を新規収載**、`/design*` 削除、`/notifications` / `/project` / `/plan open` 収載、サブエージェント同時実行既定とセルフホストランナーのビルトイン名無視
- `specs/claude/tools.md` — `CodeHost` 収載、`SendFeedback` 節を廃止注記に差し替え、`Artifact` を HTML のみに訂正、`sleep` コマンドのバックグラウンド化と `PostToolUse` 出力欠落
- `specs/claude/mcp.md` — **§8.2.1 MCP イベントの購読を新規収載**、サーバーごとの `discoveryCache` キー
- `specs/codex/changelog.md` — 2026-12-18 巡回記録（変更なし）
- `kb/update-history.md` — 本エントリ

---

## 2026-12-17 — 巡回の自己評価と patrol-docs スキルへの反映

`logs/evaluations/2026-12-17-patrol-docs-feedback.md` に自己評価を記録し、`.claude/skills/patrol-docs/SKILL.md` に反映した。

### 今回の最大の学び: 「404 だから取れない」の結論を2回引き継いでいた

2026-12-15 / 12-16 の巡回はいずれも「Codex スキルページの `.md` は 404」で止まり、**本文を精査しないまま specs の誤り（暗黙マッチングの根拠が `description` だという記述）を2回分放置**していた。実際には `developers.openai.com/codex/skills.md` は **308 恒久リダイレクトで `learn.chatgpt.com/docs/build-skills.md` に到達できた**（ページ名が `skills` → `build-skills` に変わっていた）。

→ スキルに **「`404` の結論は `curl -sIL` でリダイレクト先まで確認してから出す」** を明記。**ステータスコード単体を結論の根拠にしない**。

### 構造的に解消した前回の反省

前回の最大の反省（大型リリース回に「全部精読か見出しだけで諦めるか」の二択に陥った）は、前回導入した `.patrol-cache/md/` の本文キャッシュによって**構造的に解消した**。今回は変化 46 件のうち HTML ノイズを除く 34 件を `diff` で実変更行だけ特定でき、前回見送った7ページも行レベルで確認済みにできた。**キャッシュへの投資が1回の巡回で回収された**事例として記録する。

### その他のスキル反映

- **`cp` ではなく `/bin/cp -f` を使う** — ユーザー環境の `cp -i` エイリアスで一括上書きが確認プロンプトに入り、**コマンドが120秒タイムアウトしてバックグラウンド送りになった**。巡回スクリプトはシェルのエイリアス・関数の影響を受けない形で書く
- **取得を `xargs -P 8` で並列化する** — 73 URL の逐次 `curl` で Phase 1 に数分かかっていた
- **巡回中に発見した URL は `url-metadata.json` に追加して次回対象にする**（発見が次回に継承されないリスクの解消）
- **`.patrol-cache/pages/`（91MB）を削除し `md/`（5MB）に一本化**。使わないと決めたキャッシュは消す
- **積み残し TODO は「収載する」か「価値がないという判断を specs に書いて閉じる」かで決着させる** — `app-server.md` を3回積んだ末に、4回目で精査して判断を書き、再掲しないと明記して閉じた方式を一般化した

### 更新ファイル

- `logs/evaluations/2026-12-17-patrol-docs-feedback.md` — 自己評価（新規）
- `.claude/skills/patrol-docs/SKILL.md` — Phase 1 にリダイレクト追跡・`/bin/cp -f`・並列取得・URL 追加手順・`pages/` 廃止、Phase 2 に TODO 決着ルール
- `kb/update-history.md` — 本エントリ

---

## 2026-12-17 — 公式ドキュメント巡回

### 巡回の前提

前回巡回（2026-12-16）からの差分巡回。巡回対象 73 URL を全件再取得（失敗0・新規0）。**変化 46 / 一致 27**。`kb/skills/_index.md` の `last_patrol` が 2026-12-13（4日前）のため、**Phase 3.5（スキルエコシステム巡回）はスキップ**した。

**今回は `.patrol-cache/md/` の本文キャッシュが初めて有効に機能した回**である。変化 46 件のうち HTML ノイズ群（`learn.chatgpt.com/docs/*`、GitHub HTML、`claude.com/plugins`、`skills.sh/`、`agentskills.io/`、`developers.openai.com/codex/*`）を除く **code.claude.com 配下 34 件について `diff` で実変更行だけを特定**でき、22 ページは 2〜16 行の差分に収まった。前回巡回で「見出し比較だけで見送った」7ページ（`workflows` / `agent-teams` / `sandboxing` / `plugins` / `model-config` / `tools-reference` / `code-mode`）も、今回は行レベルで確認済みである。

### Claude Code: v2.1.348（2026-12-15）を反映

改善7件・バグ修正72件の大型リリース。ハーネス観点で影響が大きいもの:

1. **（最重要）`/plan` のサイドバー表示が既定化し、`ExitPlanMode` を呼ばなくなった** — サイドバーで計画を出す場合 Claude は `ExitPlanMode` を**呼ばずに**実行へ進む。ただし**セッション開始時点で設定ファイルまたはプラグインの `hooks/hooks.json` のフック `matcher` に `ExitPlanMode`（`*` を含む）が入っていると、`/plan` は従来のプラン モードに入る**。判定はセッション開始時の静的なもの。**`matcher: "*"` の全ツールフックを置いているハーネスは、意図せずサイドバーを無効化している**
2. **オートメモリ `MEMORY.md` が「厳守すべき指示」として提示されなくなった** — 公式の案内は「厳格なルールは `CLAUDE.md` に書け」。**運用ルール・禁止事項をオートメモリに書かせて効かせる設計は成立しない**
3. **`UserPromptSubmit` フックに `attachments` 入力が追加**（v2.1.348+）— 画像・ドキュメントの配列。`type`（`image` / `document`）、`media_type`、画像の `file_path`。**`@` でパス参照しただけのファイルは含まれない**
4. **（破壊的）`claude -p` / パイプ実行で、パイプ引数を使うスキル / コマンドの `!` シェル行は、素の1語を超えるものが実行されず Claude に委ねられる** — インライン `!` で動的コンテキストを注入するスキルは `claude -p` で沈黙して壊れうる
5. **新環境変数2種** — `CLAUDE_CODE_MAX_TOOL_USE_CONCURRENCY`（1返信あたり同時ツール呼び出しの上限。未設定なら無制限。効いていなかった不具合も同時修正）、`CLAUDE_CODE_RESTORE_CONFIG_FROM_BACKUP`（`claude -p` が破損した `~/.claude.json` をバックアップから復元して継続。**settings の `env` ブロックでは無視される**）
6. **`/cd` 後にサブエージェントが新フォルダの `CLAUDE.md` を受け取らず、`InstructionsLoaded` フックもそのフォルダの `CLAUDE.md` / `AGENTS.md` / rules について発火しなかった問題が修正**
7. **auto モードが `PreToolUse` / `PermissionRequest` フックで `package.json` 等に言及しているだけで最初の編集を拒否する問題が修正**（v2.1.346 の回帰）。承認直後の計画ステップをブロックする問題も修正
8. **`xargs` 許可問題の緩和** — v2.1.347 の破壊的変更（allow ルールが `xargs` 経由をカバーしない）に対し、`claude -p` / `dontAsk` では **Claude がプログラムを直接実行して回避する**ようになった
9. 停止した背景コマンド・エージェント・Monitor・MCP 呼び出しが再起動 / 再開で勝手に再実行される問題、`parallel() expects an array of functions, not promises` で workflow が即失敗する問題、`~/.claude` のカスタムエージェント / コマンドが再読み込み3秒超で実行中セッションから消える問題、macOS / Linux でサンドボックスコマンド後に symlink の `.git/hooks` が削除される問題を修正

### specs の既存記述の訂正・意味変更（4点）

前回巡回の教訓「変更が検出されたページでは specs の既存記述が今も正しいかを逆向きに検証する」を適用した結果:

1. **`${CLAUDE_PROJECT_DIR}` は「プロジェクトルート」ではない** — 公式が skills / plugins-components の両ページで「**通常はセッションを開始したディレクトリ**」に書き換えた。`/cd` 後やサブディレクトリ起動ではリポジトリルートとは限らず、**`${CLAUDE_PROJECT_DIR}/.claude/hooks/*.sh` をルート前提で参照するハーネスはサブディレクトリ起動で壊れうる**
2. **`disallowed-tools` は「プールから取り除く」ではなく「呼び出しを拒否する」** — 適用範囲も「`context: fork` なしならスキル起動後に Claude が行う呼び出しに対し、そのターンの残りの間」と明確化。**ツールが見えなくなるのではなく、呼ばれて拒否される往復が発生する**
3. **`disableAllHooks` が止める範囲が後退** — 公式の文言が「user / project / local / plugin を無効化」→「project と local、**そして多くの場合は** user と plugin」に変わった。**安全弁として前提にしている設計は、ユーザー / プラグインフックが残りうる前提で組む必要がある**
4. **Grep の `count` はファイルごとの「マッチ行数」** — 「マッチ数」から訂正。改行にマッチしうる `multiline` パターンのときだけマッチ数を数える

### その他のドキュメント改訂（specs 反映済み）

- **`CLAUDE_CONFIG_DIR` に公式 memory ページが追随** — v2.1.347 の破壊的変更について、個人ルールは `$CLAUDE_CONFIG_DIR/rules/` に置く（既存を使うならそのフォルダを `~/.claude/rules` への symlink にする）、ユーザー指示は `$CLAUDE_CONFIG_DIR/CLAUDE.md` と明記された
- **Windows では CLAUDE.md のインポートパスをスラッシュで書く**（`@C:/Users/...`）。**バックスラッシュ区切りだとファイルがロードされない**
- **Agent Teams の Windows split-pane は WSL 内で実行する必要がある**。計画させるチームメイトの手順も「セッション中に `Shift+Tab`」→「**`--permission-mode plan` フラグ付きでリードを起動**」に改訂
- **`/code-review` のターゲット省略時の比較対象が「ブランチの upstream」→「`origin` リモートの既定ブランチ」に変更**。あわせてプロジェクトのレビュー規則は `CLAUDE.md` ではなく **`REVIEW.md`** に書くよう案内が変わり、nit / pre-existing の非表示が**クラウドレビューにも適用**された
- **公式ツールリファレンスから `Permission required` 列が削除**され、ページの位置づけが「権限要件」→「**権限ルールの書式**」に。ツール名の増減はなし（見出しの増減もなし）
- 新 mod **`cc-plugin-plan`**（`/plan` を乗っ取ってサイドバーに計画を出す）が mods 一覧に追加。新 managed 設定 `allowNestedModelAccessUnderForceLogin`
- 新規収載を確認した環境変数: `CLAUDE_CODE_IMAGE_THUMBNAILS`（v2.1.346+）、`CLAUDE_CODE_DISABLE_EARLY_KEY_GUARD`、`CLAUDE_CODE_NEW_RENDERER` / `NEW_PAINTER` / `NEW_VIRTUAL_LIST`、`CLAUDE_GATEWAY_KEY_EXCHANGES`
- `code-mode` の要件から **zero data retention が外れた**（HIPAA 構成のみが阻害要因に）
- `cloud-environments` / `hipaa-setup` は管理者向け運用手順の改訂が中心（「**Allow API keys and sign-ins from other organizations**」設定の新設など）で、CLI ハーネス仕様への影響なしと判断

### Codex CLI: 安定版 0.178.0（2026-12-15）を反映

1. **`codex exec --json` の出力拡充** — 従来欠けていた**ツール呼び出し・フックのプロンプト・サブエージェントの活動**を報告し、**警告にラベルが付いてスクリプトがエラーと区別できる**ようになった。**非対話 Codex をハーネスから監視・自動化する設計の前提が変わる**
2. **`codex exec resume` / `fork` が保存済みのモデル・プロバイダ・reasoning effort を引き継ぐ**（明示上書きがない限り）。両者ともパイプ入力を明示プロンプトに追記するように
3. **チャットの切替 / resume / fork で各チャットの権限とワークスペースフォルダが保持される**。再接続後に権限変更を確認できない場合はキュー済みプロンプトを保留
4. `/goal` / `/persistent`（`Tab` でターンをステアリング）、Cloud チャットの `$` スキル選択、`/statusline` のカスタム MCP フッターが実験設定・再起動なしに、`/status` の月次支出表示と 70% / 85% 警告
5. Unix でローカル MCP サーバーの残留子プロセスをシャットダウン時 / 起動失敗後に停止。exec server の既定同時実行が1接続あたり 32 リクエストに（ファイル変更と標準入力書き込みは順序保持）

### 積み残しの解消2点

**(1) Codex スキルドキュメントの本文精査（`.md` 取得経路の発見）** — 従来 `learn.chatgpt.com/docs/skills.md` と `developers.openai.com/codex/skills.md` がいずれも取得不能で本文を精査できていなかったが、**`developers.openai.com/codex/skills.md` が `learn.chatgpt.com/docs/build-skills.md` へ 308 リダイレクトする**ことを確認した。本文精査の結果、**specs の重大な誤りを1点訂正**:

- **暗黙マッチングの根拠は 0.176.0 以降、既定では `description` ではなく `name`** — 0.175.0 は初期スキルリストに name / location / description を含めていたが、**0.176.0 以降は name と location のみ**が既定。公式の指示は「タスクが description にしか書かれていないなら、明示的に呼ぶか、**タスクを説明する名前に改名しろ**」（`release` → `write-release-notes`）。`[features] omit_skill_descriptions = false` で description を戻せる。**Claude Code は description ベースのままなので、同一 SKILL.md を両プラットフォームで共有する場合、名前と description の両方をトリガーとして書く必要がある**
- あわせて、**同名スキルはマージされず両方がセレクタに出る**こと、**シンボリックリンクされたスキルフォルダに対応しリンク先を辿る**ことを §6.4.3 として収載（symlink 保証は cross-project-copy / switch-harness 系スキルの前提になる）

**(2) `app-server.md` の本文精査（3回積み残し）** — 精査の結論として、本ページは **App Server プロトコルのクライアント実装者向けリファレンス**であり、ハーネスの書き方に効く内容はほぼない。スキル関連で残す価値のある事実4点（`skill` 入力アイテム併送の推奨とレイテンシ、`skills/list` の `cwds` / `perCwdExtraUserRoots` / キャッシュ、**`SKILL.json` からの `interface` / `dependencies` 読み取り**、`skills/changed` 通知と `skills/config/write`）を §6.4.4 に収載し、**以後この TODO は再掲しない**と明記した。

### 次回以降の TODO

1. **`approvals-*` / `pr-steward-*` / `ship-command*` を specs/ に取り込むか判断する**（3回連続の積み残し。Claude Approvals は PR ゲーティングの新プロダクト領域でハーネス設計に影響し得る）
2. **`SKILL.json` と `agents/openai.yaml` の優先関係を確認する** — Codex のスキルメタデータに2つの供給経路があり、公式はどちらが優先かを明記していない
3. **`cc-plugin-plan` mod とサイドバー計画の実挙動確認** — `ExitPlanMode` フックによる計画承認ゲートを持つハーネス（harness-harness 自身を含む）で、サイドバー無効化が意図どおりかをドッグフーディングで確かめる

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.348 セクション新設、2026-12-17 巡回記録
- `specs/claude/hooks.md` — `UserPromptSubmit` の `attachments` と VS Code の `prompt` 前置き、§5 に `ExitPlanMode` matcher と `/plan` サイドバーの注意ブロック新設、`disableAllHooks` の範囲後退
- `specs/claude/configuration.md` — Windows インポートパス、オートメモリ `MEMORY.md` の位置づけ変更、`CLAUDE_CONFIG_DIR` 下の rules / CLAUDE.md パス、新環境変数6件
- `specs/claude/skills-and-commands.md` — `disallowed-tools` の意味変更、`${CLAUDE_PROJECT_DIR}` の訂正、`/code-review` のターゲット変更と `REVIEW.md` 案内、`/plan` のサイドバー挙動
- `specs/claude/agent-teams.md` — Windows split-pane の WSL 要件、計画チームメイトの `--permission-mode plan` 手順、resume 制限の文言更新
- `specs/claude/tools.md` — `Permission required` 列削除の注意ブロック、Grep `count` の訂正
- `specs/codex/configuration.md` — §6.4 の暗黙マッチング訂正（`name` ベース・`omit_skill_descriptions`）、§6.4.3 スキル配置の補足、§6.4.4 App Server から見たスキル
- `specs/codex/changelog.md` — CLI 0.178.0 セクション新設、2026-12-17 巡回記録
- `kb/update-history.md` — 本エントリ

---

## 2026-12-16 — 公式ドキュメント巡回

### 巡回の前提

前回巡回（2026-12-15）からの差分巡回。Claude Code 側 57 URL ＋ Codex 側 `.md` 4 URL ＋ GitHub リリース API を取得。`kb/skills/_index.md` の `last_patrol` が 2026-12-13（3日前）のため、**Phase 3.5（スキルエコシステム巡回）はスキップ**した。

**今回は前回までと違い、`.md` を返す code.claude.com 配下で実変更が大量に出た回**（`changelog.md` / `llms.txt` / `settings-reference.md` / `skills.md` / `mcp.md` / `commands.md` / `env-vars.md` / `managed-settings.md` / `model-config.md` / `plugins.md` / `sandboxing.md` / `tools-reference.md` / `workflows.md` / `agent-teams.md` ほか計 22 件）。原因は **v2.1.347（2026-12-14）のリリース**で、changelog に 62 件のバグ修正を含む大型リリースだった。

### Claude Code: v2.1.347（2026-12-14）を反映

ハーネス観点で影響が大きいもの:

1. **（破壊的）`CLAUDE_CONFIG_DIR` 設定時に `~/.claude` の指示が読み込まれなくなった** — 残すには新 config dir の `CLAUDE.md` に `@~/.claude/CLAUDE.md` を書き、`rules` を `~/.claude/rules` にリンクする。**グローバル CLAUDE.md（思想・行動規則）が暗黙に効くことを前提にした複数アカウント / 複数プロファイル運用は無言で指示が欠落する**。公式 memory.md ページは本巡回時点で未追随＝changelog 先行
2. **（破壊的）`Bash(rm *)` / `Bash(sed *)` 等の allow ルールが `xargs` 経由実行をカバーしなくなった**（確認プロンプト化、`claude -p` では拒否）。あわせて **Agent SDK / GitHub Actions ではシェル構文（`$`・ブラケット等）を含む read-only Bash コマンドにも許可が必要**に
3. **`rm` ガード新設** — macOS / Linux / WSL でホーム・ディスク全体・トップレベルシステムディレクトリの `rm` をスクリプト内からでも拒否。Bazel 8 以前の構成では `--action_env=PATH=` / `--host_action_env=PATH=` の設定が必要
4. **MCP サーバー由来スキルがクラウドプロバイダ対応**（管理者が `disableDirectMcpSkills: false`）。`claude -p` / GitHub Actions / Agent SDK は依然非対応
5. **`/code-review` の指摘ラベル変更** — セキュリティ / `REVIEW.md` 由来にラベル、**「Important」ラベル廃止**。ターゲット省略時は Graphite / git-town スタックの**現在のブランチのみ**
6. **`$N` 展開ルール変更** — **1桁のみ**になり 10 番目以降は `$ARGUMENTS[10]`。**大文字1〜2文字直後の `$N`（`ID$1` 等）はリテラル**。`$20` 等の価格表記が引数で上書きされる問題の修正に伴う
7. **サブエージェントが `report` / `summary` / `findings` / `analysis` で始まる `.md` を書けなかった問題が修正** — 調査レポート生成ハーネスの既知の落とし穴が解消
8. **`SessionStart` フックが `CLAUDE_ENV_FILE` へ追記する際、resume / compaction のたびに同じ行を重複追加し全 Bash コマンドが失敗し得た問題が修正**。フックの `watchPaths` に巨大ディレクトリを指定すると入力が数秒固まる問題も修正
9. **`WebFetch` allow ルールがサブエージェント経由のページ取得をカバーしない問題が修正**

### 積み残しの解消: MCP サーバー由来スキルの本格収載

v2.1.347 のクラウドプロバイダ対応を機に、**これまで specs/claude/mcp.md に1行しかなかった「Skills over MCP」を §8.15 として本格収載**した（名前解決、承認と権限ルール表、セキュリティスキャンの対象 / 非対象とサイズ制限、利用可否と**非対応構成の一覧**、組織での有効化手順、**MCP スキルで無視されるフロントマター一覧**、プラグインスキルとの使い分け、トラブルシュート表）。`claude -p` / GitHub Actions / Agent SDK 非対応は、CI でスキル配信に依存する設計の可否に直結する。

### 訂正1点

- **`InstructionsLoaded` フックは v2.1.346 以降、Project instructions 設定経由の AGENTS.md 直接読み込みでも発火する**。specs/claude/hooks.md は「発火しない（v2.1.277+）」と記載していたため訂正した

### Codex CLI

**新安定版なし（0.177.4 のまま）**。プレリリースは 0.179.0-alpha.4（2026-12-15）まで進行。`.md` 版で hooks / build-plugins を精査し、**プラグイン同梱フックについて specs 未収載の事実2点**を反映（プラグイン更新でスクリプト内容が変わると再レビュー要求、マニフェスト `hooks` エントリの受理形式と既定 `hooks/hooks.json` の上書き）。

### 方法論メモ

- **`.md` が存在しないページがある**: `learn.chatgpt.com/docs/skills.md` と `config.md` は 404（hooks / build-plugins / app-server は取得可）。HTML からの本文抽出が必要
- **`.patrol-cache/pages/` は引き続き差分の根拠にできない**（更新が追従しておらず、HTML ページはクライアント描画で本文を含まない）。差分の正は `url-metadata.json` のハッシュ、本文判断は「今回取得した `.md` 版 vs specs/ の記述」

### 次回以降の TODO

1. **`learn.chatgpt.com/docs/app-server.md`（約 132KB、Codex App Server プロトコル）の本文精査** — 2回連続で後回しにしている。`Skills` / `Apps (connectors)` / `Approvals` セクションに specs 未収載の事実がある可能性
2. **`approvals-*` / `pr-steward-*` / `ship-command*` を specs/ に取り込むか判断する**（Claude Approvals は PR ゲーティングの新プロダクト領域でハーネス設計に影響し得る）
3. **今回ハッシュが動いた残りのページの精査** — `workflows.md` / `agent-teams.md` / `sandboxing.md` / `plugins.md` / `model-config.md` / `tools-reference.md` / `code-mode.md` は v2.1.347 由来の小改訂と推定して深掘りを見送った。見出し一覧に新設セクションがないことは確認済み

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.347 セクション新設、2026-12-16 巡回記録
- `specs/claude/mcp.md` — §8.15「MCP サーバー由来のスキル（Skills over MCP）」を新設
- `specs/claude/configuration.md` — §1.1 に `CLAUDE_CONFIG_DIR` 破壊的変更の警告ブロック、§2.3 に `disableDirectMcpSkills` / `inferenceIdpOidc`
- `specs/claude/tools.md` — §3.1 に `xargs` / Agent SDK の Bash 許可変更と `rm` ガード
- `specs/claude/skills-and-commands.md` — `$N` 展開ルール、リテラル `$` のエスケープ、`/code-review` のラベル / スタック挙動、MCP スキルで無視される機能
- `specs/claude/hooks.md` — `InstructionsLoaded` の AGENTS.md 挙動を訂正
- `specs/codex/configuration.md` — プラグイン同梱フックの再レビューとマニフェスト `hooks` 形式
- `specs/codex/changelog.md` — 2026-12-16 巡回記録
- `kb/update-history.md` — 本エントリ

## 2026-12-15 — 公式ドキュメント巡回

### 巡回の前提

前回巡回（2026-12-14）からの差分巡回。巡回対象 69 URL を全件再取得し、ハッシュ一致分をスキップした（一致 53 / 変化 16 / 失敗 0）。

`kb/skills/_index.md` の `last_patrol` が 2026-12-13 で7日以内のため、**Phase 3.5（スキルエコシステム巡回）はスキップ**した。

**今回の方法論上の収穫**: 「変化あり」と出た 16 件のうち **12 件は HTML ページでビルド ID 等により毎回ハッシュが動くノイズ**だった（`learn.chatgpt.com/docs/*`、GitHub の HTML ページ、`claude.com/plugins`、`skills.sh` 等）。これらは**ハッシュ差分では実変更を判定できない**ため、今回は `learn.chatgpt.com/docs/<page>.md` の **`.md` 版を取得して本文を精査**した。その結果、**前回「ノイズのみ」と判定した hooks / build-plugins に specs 未収載の事実が3点見つかった**。以後、これらのノイズページは `.md` 版本文での突合を前提とする（`developers.openai.com/codex/changelog.md` は 404 のため `learn.chatgpt.com` 側を使う）。

### 検出結果

**Claude Code: 新バージョンなし。** 最新安定版は **v2.1.346**（2026-12-11）のままで、公式 changelog ページ・GitHub CHANGELOG.md とも先頭エントリは変わらず。**code.claude.com 配下で変化したのは `code-review-local.md` の1件のみ**（他は全件バイト単位で同一）。ただしこの1ページから specs 未反映の事実が2点出た（下記）。

**Codex CLI: 安定版 0.177.4（2026-12-12）のまま、新リリースなし。** GitHub プレリリースは 0.178.0-alpha.6（2026-12-14）まで進行したが安定版の動きはない。**CLI 側に仕様反映すべき変更はなし**。

### 更新1: Claude `/code-review` の既定変更と `/eval-builder` 収載

`code-review-local.md` の差分から、`specs/claude/skills-and-commands.md` と `specs/claude/changelog.md` を更新した。

1. **`--include-nits` / `--include-pre-existing`（v2.1.339）** — **Claude Opus 5.5 と Fable モデルでは `max` 未満の effort で nit（軽微な指摘）と pre-existing バグが既定で非表示**になっており、これらのフラグで表示を戻す。既定の非表示はターミナルで有効、**v2.1.347 以降は `claude -p` と Agent SDK にも適用**。ただし **Claude がセキュリティ問題または `REVIEW.md` 違反と判定した指摘は常に表示**され、`claude -p` のテキスト / JSON 出力では `category` が `security` / `review-md` になる。**ハーネス観点では「レビューの指摘数が減った」原因としてこの既定変更をまず疑うべき**で、網羅性を要求する CI / スクリプトは両フラグの明示付与を検討する。リリース時の公式 changelog には記載がなく、ドキュメント側にのみ現れた事実である点に注意。
2. **`/eval-builder`（public beta、v2.1.346+）を新規収載** — リポジトリの Git 履歴から「バグを混入させ後日修正した PR」を抽出してテストセット化し、**マージ当時の状態で `/code-review` を走らせて取りこぼしを可視化**、漏れたバグに `REVIEW.md` ルールを書いて再テストする3ステップを対話で進める。Claude Approvals のカスタム分類器のテストにも使える。要件は Claude サブスクリプション（**API キー不可**。`ANTHROPIC_API_KEY` があれば起動前に外す）、テレメトリ有効、バグ修正 / revert を含む履歴の**フルクローン**、コードレビュー eval では **Opus 5 以外のセッションモデル**、ネイティブ Windows では Git Bash。**HIPAA 有効組織では利用不可**。これは **2026-11-19 / 2026-12-13 の巡回で2回 TODO として積み残していた領域**であり、今回その一部を解消した（`approvals-*` / `pr-steward-*` / `ship-command*` は引き続き未収載）。

あわせて、ローカルレビューの **`REVIEW.md` 参照のバージョン要件**（ルートは v2.1.333+、サブディレクトリは v2.1.334+）と、`--max-findings` が findings ツール経由では 32 件上限である点を同ファイルに明記した。

### 更新2: Codex hooks / plugins の未収載事実3点

`.md` 版本文の精査により、`specs/codex/configuration.md` の §6.9 と §7.3 相当部分を更新した。いずれも**新規変更ではなく積み残しの解消**である。

1. **フックのバックグラウンド実行 `async = true`（§7 に追記）** — command ハンドラの完了を待たずに処理を続行する。入力・matcher・trust review・timeout・大容量出力の扱いは同期フックと同一（`timeout` は秒で既定 600、`Interrupt` のみ 1 秒 / 上限 3 秒で async でも同じ）。完了後の出力は**会話の次の安全な地点**で配送される（ターン進行中なら同ターンの次リクエスト、ターンが無ければ次のユーザーターンまで待ち、フック完了が新ターンを開始することはない）。制約は **1セッションあたり同時8件まで**、開始順と終了順は不一致、**セッション終了時に未完了分はキャンセルされ未配送の出力は破棄**、**`SessionEnd` は常に同期**。最重要の設計上の含意は、**バックグラウンドフックはブロック・承認・書き換えが一切できない**こと — ツールポリシー・権限判断・プロンプト拒否・ターン継続は必ず同期フックで書く。**Claude Code に同等の仕組みはなく Codex 固有**。
2. **大容量フック出力の spilling と `additionalContextLimit`（§7 に追記）** — モデルに見せるフック出力は**1件あたり約 2,500 トークン**が上限で、超過すると全文が `<temp_dir>/hook_outputs/<session_id>/<uuid>.txt` に保存され、モデルには**先頭と末尾のプレビュー＋保存先パス**のみが渡る（この挙動が **spilling**）。`additionalContextLimit`（既定 2500、正の整数で変更、`0` で全文直渡し）は**マッチしたハンドラごとに独立評価**され、適用対象は `additionalContext` のみ（ツールフィードバックと継続プロンプトは既定のまま）。ハーネス設計上は、**複数フック / プラグインのコンテキストが積み上がってモデル性能を劣化させる**点と、**`0` は1つのフックがコンテキストウィンドウを食い尽くし得る**点が重要。また**出力がディスクに書かれるため、フック出力にシークレットや機微情報を返してはならない**。
3. **プラグインのビジュアルエディタ（§6.9 に「既存プラグインの編集」を新設）** — 編集権限を持つ個人 / ワークスペースプラグイン（**退役した Custom GPTs からの移行分を含む**）を GUI で編集できる: 名前 / 説明の更新、**同梱スキルの追加・削除**、スキル instructions とファイルの編集。**保存＝アクセス権保有者全員への即時公開**である点が運用上の要注意事項で、共有プラグインは保存前にレビューし、保存後は意図した変更の反映と**残すつもりだったファイルが無傷であること**を確認する。会話による編集も併存。共有には `Share plugins`、ワークスペースディレクトリ掲載には `Publish plugins to workspace` 権限が必要で、**共有とインストールは別物**（受け手は管理者の代理インストールがなければ自分でインストールが要る）。不具合時は**インストール状況・プラグイン利用権限・app アクセスを別々に切り分ける**。

### 次回以降の TODO

1. **`approvals-*` / `pr-steward-*` / `ship-command*` を specs/ に取り込むか判断する**（`eval-builder` は今回収載済み。Claude Approvals は PR ゲーティングの新プロダクト領域でハーネス設計に影響し得る）
2. `learn.chatgpt.com/docs/app-server.md`（約 130KB、Codex App Server プロトコル）の本文精査 — 今回は hooks / build-plugins を優先したため未実施。`Skills` / `Apps (connectors)` / `Approvals` セクションに specs 未収載の事実がある可能性がある

### 更新ファイル

- `specs/claude/skills-and-commands.md` — `/code-review` 行に `--include-nits` / `--include-pre-existing` と `REVIEW.md` バージョン要件を追記、`/eval-builder` 行を新設
- `specs/claude/changelog.md` — v2.1.339 セクションにフラグ追加を追記、2026-12-15 巡回記録
- `specs/codex/configuration.md` — §6.9 に「既存プラグインの編集」新設、§7 に `async` バックグラウンドフックと `additionalContextLimit` / spilling を追記
- `specs/codex/changelog.md` — 2026-12-15 巡回記録
- `kb/update-history.md` — 本エントリ

---

## 2026-12-14 — 公式ドキュメント巡回

### 巡回の前提

前回巡回（2026-12-13）からの差分巡回。前回からハッシュを curl の raw レスポンスに統一したため、**今回は初めてキャッシュ差分検出が正しく機能した**。巡回対象 69 URL を全件再取得し、ハッシュ一致分をスキップ対象として扱った。

`kb/skills/_index.md` の `last_patrol` が 2026-12-13 で7日以内のため、**Phase 3.5（スキルエコシステム巡回）はスキップ**した。

### 検出結果

**Claude Code: 更新なし。** 最新安定版は **v2.1.346** のままで、GitHub `anthropics/claude-code` CHANGELOG.md の先頭エントリも変わらず。**code.claude.com 配下の巡回 URL は全件がバイト単位で前回と同一**（llms.txt / changelog / settings / settings-reference / skills / hooks / mcp / agent-teams / best-practices / sub-agents / tools-reference / plugins 配下・mods 配下・code-review 配下 / cloud-environments / claude-security ほか）。`specs/claude/` の実体更新は不要で、changelog の巡回記録のみ追記した。

**Codex CLI: 安定版 0.177.4（2026-12-12）がリリース。ただしリリースノートなしのパッチ。** GitHub リリース本文は `rust-v0.177.3...rust-v0.177.4` の compare リンクのみ、公式 changelog ページの掲載も Full Changelog のみで新機能・修正の記載がない。**仕様に反映すべき CLI 側の変更はなし**。GitHub プレリリースは 0.178.0-alpha.5（2026-12-12）まで進行。あわせて **Codex app 26.1209**（2026-12-10、デスクトップアプリ）が掲載されたが CLI 仕様の対象外。サイト共通ナビは「Using GPT-6.2」→「**Using GPT-6.3**」に差し替わった（GPT-6.3 Astra のバンドルカタログ既定化自体は 0.177.3 で反映済み）。

### 更新（docs 側に実質的な新事実3点＋訂正1点）

CLI のリリースには何もなかった一方、**Codex の skills ドキュメントにハーネス設計上重要な事実が複数未反映だったことが判明**し、`specs/codex/configuration.md` の §6 を更新した。

1. **`skills.max_context_tokens`（新規追記 §6.4.2）** — 初期スキルリストのコンテキスト予算。既定は**モデルのコンテキストウィンドウの 2%**、ウィンドウ不明時は **8,000 文字**、設定上限は **10,000 トークン**。超過時の挙動は **(a) まず各スキルの description を短縮 → (b) それでも収まらなければスキルを初期リストから丸ごと省略して警告**。つまり**スキルを入れすぎると、入れたスキルが暗黙マッチングの候補にすら上がらなくなる**。Claude Code には同等の明示的予算設定がないため **Codex 固有の制約**であり、推薦スキルを大量に積む設計では予算引き上げ・スキル数の絞り込み・description の短縮とトリガー語の front-load のいずれか／組み合わせが必要。
2. **`[skills.bundled] enabled = false` と `[[skills.config]]` のセレクタ規則（§6.7 を拡充）** — 前者は**信頼済みプロジェクトの `.codex/config.toml`** で同梱システムスキルを一括無効化する。後者は **1エントリにつきセレクタ1つ**、`path` は絶対パスで `SKILL.md` 1ファイルのみ、`name` は**同名の全スキル**にマッチ、**複数マッチ時は last match wins**。
3. **Record & Replay スキルレコーダー（新規追記 §6.4.1）** — 実演からスキルを起草するレコーダー。**ChatGPT デスクトップアプリ側の機能で Codex CLI 単体からは使えない**ため、CLI 中心のハーネスは `$skill-creator` か手動作成を前提にする。
4. **訂正: 同梱スキル表（§6.3）** — SYSTEM スコープ（Codex 同梱・既定で有効）は **`skill-creator` / `skill-installer` の2つのみ**。従来本表に載せていた `openai-docs` は同梱ではなく **`$skill-installer` で導入する Personal スコープのスキル**だった。ハーネス生成時に「Codex なら openai-docs が最初から使える」と仮定しないこと。

あわせて §6.4 に、暗黙マッチングが `description` のみを根拠にすること、および公式が **トリガー語の front-load を明示的に推奨**していることを追記した（上記1の短縮挙動と直結するため）。

hooks / build-plugins / app-server ページはビルド ID・ナビノイズのみで実質変更なし（フックイベント一覧は既反映の内容と一致）。

### 更新ファイル

- `specs/codex/configuration.md` — §6.3 訂正、§6.4 追記、§6.4.1 / §6.4.2 新設、§6.7 拡充
- `specs/codex/changelog.md` — 2026-12-14 巡回記録（0.177.4、docs 側の新事実）
- `specs/claude/changelog.md` — 2026-12-14 巡回記録（更新なしの明示）
- `kb/update-history.md` — 本エントリ

---

## 2026-12-13 — 公式ドキュメント巡回（3週間分の一括キャッチアップ）

### 巡回の前提

前回巡回（2026-11-22）から約3週間空いたため、巡回対象 69 URL を全件再取得した。なお `.patrol-cache/url-metadata.json` の `content_md5` は過去の巡回とは異なる抽出方式（WebFetch 由来の正規化テキスト）で作られていたため、今回の raw 取得ハッシュとは全件不一致となり**キャッシュ差分検出は機能しなかった**。今回からハッシュは curl の raw レスポンスに対して記録し、次回以降は差分検出が効くようにした。

### 検出・更新

**Claude Code**: **v2.1.331〜v2.1.346**（2026-11-23〜12-11、公開12バージョン。2.1.338 / 342〜344 は未公開）を一括反映。ハーネス観点の目玉:

1. **新フックイベント2種** — `PreSkillShellCommand`（v2.1.332。スキル / コマンドのインライン shell コマンドをロード時に拒否。**v2.1.331 以前では設定ファイルに書くと起動時にダイアログが出る**ため全端末更新後に導入）と `Interrupt`（v2.1.335。中断の発生元が人 / 他セッション / システムのどれかを報告）
2. **MCP サーバー由来スキル（beta）**（v2.1.332。`/` メニューに `server:skill` 形式）
3. **スキルのバックグラウンド実行**（v2.1.337。frontmatter `background: false` で会話内に固定）
4. **mods API の大規模拡張**（v2.1.333 で `$.session.load` / `$.ui.render` / `$.ui.key` / `$.http.stream` / `$.fs.*` / `$.store` の compare-and-set / `$.tool.register` の traits 等数十項目。v2.1.339 で `$.model.*` に messages・tools・`from`）
5. **サンドボックス既定の硬化** — v2.1.341 でサンドボックス化コマンドが保存済み credential を**既定で読めなくなった**、v2.1.346 で Claude Code 自身を read-only 化＋`sandbox.allowNewRepositories`
6. **auto モードの判定強化** — v2.1.340 で MCP のブラウザ / シミュレータ操作をルール許可でもブロック可能に、v2.1.345 でスキル / コマンド / エージェントのフック由来 approve を無視＋`sandbox.autoAllowBashIfSandboxed` が検査を免除しなくなった、v2.1.346 でフックが走らせるスクリプトへの編集も検査
7. **プラグイン / スキルの frontmatter 64KB 上限**（v2.1.340）
8. **`/release-notes` → `/changelog` 改名**（v2.1.345。旧名も有効）
9. **破壊的変更に注意すべきもの** — `--allowedTools` / `--tools` の複数値渡しで起動失敗（v2.1.333）、Windows の Bash バックスラッシュ扱いが Git Bash 準拠へ（v2.1.340。**2重バックスラッシュを入れる `PreToolUse` フックは削除すべき**）、`claude mcp get` の秘密値 redact（v2.1.346）、バイナリの AOT コンパイル化（v2.1.339）、auto-compact 既定が 1M モデルで約 400K へ（v2.1.334）
10. **新設定キー** — `lockedEffortLevel` / `customHeadersHelper` / `permissions.webFetchAllowRulesSkipAsk` / `sandbox.allowManagedExcludedCommandsOnly` / `sandbox.allowNewRepositories` / `sandbox.credentials.preset` / `allowedAdminConsoleOrgUUIDs` / `disableWindowsBashCommandSplit` ほか、環境変数 11 種

**Codex CLI**: **安定版 0.172.0〜0.177.3**（2026-11-24〜12-11）を一括反映。最新安定版は **0.177.3**（0.176.1 / 0.177.1 はノートなしパッチ、0.176.0 は安定版として未公開）。ハーネス観点の目玉:

1. **同期フックの `onFailure: block`**（0.173.0）— `PreToolUse` 検査の失敗でツール実行を止められるようになり、**Claude Code の `PreToolUse` ブロックに相当する機構が Codex 側にも揃った**（mapping を更新）
2. **Cloud の CLI 統合**（0.174.0 の `codex --cloud` / `codex resume --cloud`、0.175.0 の `codex exec --cloud`）と**レガシー `codex cloud` / `codex apply` の削除**（0.175.0）
3. **`-c` / `--config` の非推奨化**（0.175.0。レガシー設定キー限定。**既存 CI スクリプトは要修正**）
4. **Agent Plugins が `plugin.json` でフックを宣言可能に**（0.175.0）＋リモートプラグインの署名検証（0.174.0）
5. **サンドボックスの symlink / junction 対応**（0.174.0。従来抜けられていた経路が塞がれた）
6. **管理者によるデーモン更新ブロック**（0.173.0。`features.daemon_updates = false`）
7. **GPT-6.3 Astra がバンドルカタログの既定モデルに**（0.177.3）

**mapping の整合性修正**: 今回の変更に伴い、以下を更新・訂正した。

- `Interrupt` を「Codex 独自」→「**両者対応**」へ（Claude v2.1.335 で追加）
- `onFailure = "block"` を Codex 側のブロック手段として追加（従来「ブロックは Claude のみ」としていた記述を更新）
- `PreSkillShellCommand` を Claude 固有イベントとして追加（Codex 側代替は `PreToolUse` + `onFailure = "block"`。ただしロード前検査にはならない）
- **既存の誤りを訂正**: `PermissionRequest` と `SubagentStart` を「Codex 独自 / Claude に相当なし」と記載していたが、いずれも Claude Code に存在する

**スキルエコシステム（Phase 3.5）**: 前回 2026-11-17 から7日超のため実施。

- claude.com/plugins が **532 → 671 プラグイン**（約3週間で +139）と急増
- anthropics/skills は **207.4K stars**（+11.5K）、最終 push 2026-12-04、**19 スキル据え置き**（追加・削除なし）
- openai/skills は 29.5K stars・最終 push 2026-10-28 から進展なし（deprecated 継続）
- openai/codex-plugin-cc は 35.9K stars だが**最終 push 2026-07-08 から約5ヶ月更新なし** — 推薦時に伝えること
- skills.sh: find-skills 4.8M で首位継続、**agent-browser 2.0M で2位・design-mobile-apps 2.0M で3位に急伸**
- **新規追跡2件（ともに Tier B）**: **mattpocock/skills クラスタ**（開発ワークフロー、合計 6.7M。ルーブリック 9 点で機械的には Tier A 相当だが初観測かつ内容未精査のため Tier B 開始。**精査前に推薦しないこと**）、**heygen-com/hyperframes クラスタ**（メディア生成、上位4枠を占有。外部 SaaS 課金リスクあり）
- **方針の再確認**: skills.sh 上位をベンダークラスタ（open.feishu.cn 18.7M、heygen-com、101-skills/superpowers 等）が占める傾向が強まったため、**installs 順位だけを採用シグナルとして使わない**
- design-mobile-apps は3巡回連続で上位維持・installs 伸長を確認したが、**関連性 1 が据え置きのため Tier A 昇格は見送り**

**公式ドキュメントの構造変化**: `llms.txt` の掲載ページを前回スナップショットと比較した結果、`plugins/*`（`overview` / `create` / `install` / `manifest-reference` / `mods/*` 等）、`sandbox-*`、`code-review-*`、`pr-steward-*`、`ship-command*`、`approvals-*`、`vs-code-*` への**大規模なページ分割**が進んでいた。旧 `plugins.md` / `plugins-reference.md` / `plugin-*.md` と `whats-new/*` は削除。`approvals-*`（Claude Approvals）・`pr-steward-*`（`/steward`）・`ship-command*`（`/ship`）・`eval-builder` は specs/ でまだ扱っていない領域であり、**次回以降の巡回で specs への取り込みを検討する**。

### 更新ファイル

- `specs/claude/changelog.md`（v2.1.331〜v2.1.346 の12セクション追加＋ヘッダ更新）
- `specs/claude/hooks.md`（`PreSkillShellCommand` / `Interrupt` をイベント表に追加、ツール / 権限 / Stop フック入力の `model`・`context_window.context_window_size`、`mcp_server.built_in`）
- `specs/claude/configuration.md`（新設定キー6種＋環境変数11種、サンドボックス credential 既定変更の明記）
- `specs/claude/skills-and-commands.md`（MCP サーバー由来スキル、バックグラウンド実行、frontmatter 64KB 上限、`computer-use` 予約名、`/changelog` 改名）
- `specs/claude/mcp.md`（MCP 由来スキル、`claude mcp add --web`、`claude mcp get` redact、結果 50,000 文字超のファイル退避、`built_in`）
- `specs/codex/changelog.md`（0.172.0〜0.177.3 の6セクション追加＋ヘッダ更新）
- `specs/codex/configuration.md`（`onFailure: block`、Agent Plugins のフック宣言、`features.daemon_updates`、`tui.max_conversation_width` / `status_line_align`、ツール単位 reviewer、symlink / junction 対応、`config_server.oauth` 自動発見）
- `specs/codex/commands.md`（`--cloud` / `--env`、`codex cloud` / `codex apply` 削除、`-c` 非推奨化、`/plugins`、`/status` タブ化、`/diff` 強化）
- `mapping/shared-concepts.md` / `mapping/claude-to-codex.md` / `mapping/codex-to-claude.md`（上記の整合性修正）
- `kb/skills/_index.md` / `kb/skills/recommended.md`（Phase 3.5 の結果）
- `kb/update-history.md`（本記録）

### 次回への申し送り

1. **`approvals-*` / `pr-steward-*` / `ship-command*` / `eval-builder` を specs/ に取り込むか判断する**（Claude Approvals は PR ゲーティングの新プロダクト領域で、ハーネス設計に影響し得る）
2. **mattpocock/skills クラスタの SKILL.md を精査**し、Tier A 昇格の可否を判断する
3. `.patrol-cache` のハッシュ方式を raw レスポンス基準に統一したので、次回は差分検出が効くかを確認する
4. Codex specs（`configuration.md` / `commands.md`）は本巡回前まで 2026-09-24 時点のままだった。changelog に蓄積された 0.157〜0.171 の内容が未反映の可能性があるため、**Codex specs の棚卸しを別途行う**

## 2026-11-22 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.330**（2026-11-20）リリースを検出・反映。改善14件・バグ修正98件の大規模リリース。ハーネス観点の目玉: (1) Enterprise Admin Console サインイン対応＋managed settings 新キー `enforceAnthropicSignIn`（v2.1.329+）、(2) 組み込み mod「easel」（チャート描画、`cc-plugin-easel`）、(3) スケジュールタスク・`/loop` の実行期間 7日→30日、(4) ルート / ホーム等宛 `rm` の承認要求拡大、(5) `deniedMcpServers` name エントリの適用範囲縮小（名指しコネクタのみ）、(6) スキル `model` 設定の波及縮小（サブエージェント・フォーク・コンパクション・`/recap` はセッションモデル維持）、(7) 2.1.329 の `max_tokens` 自動リトライ撤回を再撤回（復活）、(8) `CLAUDE_CODE_FULL_SIGN_IN_LINK`、(9) 重要修正多数（`ExitWorktree` の他セッション worktree 削除、user settings 同時保存喪失、WebFetch フリーズ等）。docs 側の大物: **tools-reference の WebFetch 節全面改稿＋ web-fetch サブエージェント新設収載**（v2.1.287+ で claude.ai サインイン時はメイン会話が WebFetch ツールを持たず組み込みサブエージェントが読む。`Agent(web-fetch)` deny でオフ、SubagentStart/Stop は managed のみ）、**Claude プロジェクトのクラウドスレッドがリポジトリの skills / agents / commands をロードする大転換**（例外: 2026-10-01 以前のスレッド・ドット始まりリポジトリ名・self-hosted。`.mcp.json` と settings.json の hooks / permissions / env は引き続き非ロード）、MCP タスクのクラウドセッション対応（アカウント / 組織単位有効化）＋サーバー実装者向け ttlMs / pollIntervalMs 推奨の新節、スキルフックのライフサイクル明文化（起動前は実行されず `/clear` / `/resume` で解除）、managed PostToolUse の失敗呼び出し後実行、code-mode のフック失敗挙動（v2.1.329+ は fail-open 既定）、auto モードのサブエージェント最終レポート審査、mods の v2.1.326+ 機能収載（`tool.judge` / `tool.run` / `session.stop`、`$.wasm.compile`、`AgentRow` 等）。前回巡回で `## v2.1.329` セクションが changelog 本文に追加漏れしていたため今回補完。

**Codex CLI**: 新安定版なし（0.171.0 のまま。プレリリースは 0.173.0-alpha.4〔2026-11-21〕まで進行）。公式 changelog ページは 0.171.0 まで収載に追いつき、過去版（0.143〜0.144 系）の詳細をバックフィル。hooks / build-plugins / app-server ページはノイズのみで docs 側の実質差分なし。

**スキルエコシステム（Phase 3.5）**: 前回 2026-11-17 から7日以内のためスキップ。

### 更新ファイル

- specs/claude/changelog.md（v2.1.330 セクション追加＋v2.1.329 セクション補完、最終更新ヘッダを 2026-11-22 に更新）
- specs/claude/tools.md（web-fetch サブエージェント節新設）
- specs/claude/hooks.md（スキルフックのライフサイクル、managed PostToolUse の失敗後実行、web-fetch の SubagentStart/Stop 制限）
- specs/claude/mcp.md（MCP タスクのクラウドセッション対応、ttlMs / pollIntervalMs 推奨値）
- specs/claude/configuration.md（`enforceAnthropicSignIn`、`CLAUDE_CODE_FULL_SIGN_IN_LINK`）
- specs/claude/skills-and-commands.md（クラウドスレッドの skills / agents / commands ロード、スキル `model` 波及縮小、auto モード最終レポート審査）
- kb/update-history.md（本記録）

## 2026-11-21 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.329**（2026-11-19）リリースを検出・反映。改善10件・バグ修正91件の大規模リリース。ハーネス観点の目玉: (1) `/code-review` ターゲット無指定時はブランチ全体をデフォルトブランチと比較、(2) スケジュールタスクの保存仕様変更（新しいサインイン済みセッションでは旧バージョン保存タスクの多くが要再登録。「Exit and stop tasks」がスケジュールタスクも終了）、(3) Code Mode の挙動変更多数（エラーになった PreToolUse フックが既定で拒否しなくなり `onFailure: "block"` で制御・テレメトリ等オフでも起動・OTel 併用可）、(4) auto モードの `git status` 実行頻度削減、(5) `/tasks` 拡充（スケジュールタスク・`/loop` wakeup・goal・フォークを一覧）、(6) background_tasks で Monitor が `monitor` として列挙、(7) 2.1.326 の `max_tokens` 自動リトライ撤回。docs 側: サブエージェント effort 解決順序の明文化、claude.ai カタログ系ツール7種収載（ListPlugins / ListSkills / SearchPlugins / SearchSkills / SuggestPluginInstall / SuggestSkills / propose_skills）、終了済みサブエージェントのトランスクリプト再表示（v2.1.319+）、`onFailure: "block"` の MCP failure 定義、不正スキーマ MCP ツール除外が flag 取得オフでも実行（v2.1.328+）、sandbox の objects / refs 保護が削除→quarantine リネームに（v2.1.315+）、`CLAUDE_CODE_SUBAGENT_EFFORT` / `CLAUDE_CODE_SUBAGENT_HISTORY` / `CLAUDE_CODE_DISABLE_DEFERRED_TOOL_RESUME` の env-vars 収載、skills `paths` の相対基準明文化。

**Codex CLI**: **安定版 0.171.0（2026-11-20）リリースを検出・反映**。目玉: GPT-6.2 Sol / Astra のカタログ追加（Sol が既定）、TUI workspace の既定有効化、`codex exec --remote`、`/rc` / `/remote`、コンポーザー undo / redo、`/statusline`。公式 changelog ページは 0.167 系までで GitHub releases が先行。プレリリースは 0.173.0-alpha.1 まで進行。hooks / build-plugins / app-server / codex-plugin-cc ページはノイズのみ。

**スキルエコシステム（Phase 3.5）**: 前回 2026-11-17 から7日以内のためスキップ。

### 更新ファイル

- specs/claude/changelog.md（v2.1.329 セクション追加、最終更新ヘッダを 2026-11-21 に更新）
- specs/claude/hooks.md（UserPromptSubmit の Code Mode 出力発火は v2.1.328 より前のみ、background_tasks の monitor 列挙、`onFailure: "block"` の MCP failure 定義）
- specs/claude/configuration.md（`CLAUDE_CODE_SUBAGENT_EFFORT` の解決順序と正式収載、`CLAUDE_CODE_SUBAGENT_HISTORY`・`CLAUDE_CODE_DISABLE_DEFERRED_TOOL_RESUME` 追加）
- specs/claude/tools.md（claude.ai カタログ系ツール7種、バックグラウンドサブエージェントの保持ツール追加、`memory` 時の Read/Write/Edit 自動付与）
- specs/claude/mcp.md（不正スキーマツール除外の v2.1.328 挙動変更）
- specs/claude/skills-and-commands.md（`/code-review` ターゲット変更、`paths` の相対基準）
- specs/codex/changelog.md（0.171.0 セクション追加、最終更新ヘッダを 2026-11-21 に更新）
- kb/update-history.md（本記録）

## 2026-11-20 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.328**（2026-11-19）リリースを検出・反映。改善19件・バグ修正91件の大規模リリース。ハーネス観点の目玉: (1) サードパーティプロバイダ（Bedrock / Agent Platform / Foundry / apps gateway）の Opus 4.6・Sonnet 4.6 に auto モード展開＋plan mode / Bash プロンプトも auto 使用（`disableAutoMode` でオフ）、(2) `mcp_tool` フックの `onFailure: "block"` 対応、(3) `/code-review` のレビュー方針変更（バグ＋CLAUDE.md 違反のみ報告・Important/Pre-existing/Nit の重要度付与・クリーンアップは `/simplify` へ分離）、(4) Code Mode 改善多数（UserPromptSubmit フックがスクリプト出力に走らない・0.75秒ポーズ削除・MCP 接続状態通知等）、(5) `deniedMcpServers` の `claude.ai <name>` 形式がクラウド / runner セッションにも適用、(6) managed PostToolUse が実行前拒否で発火しない、(7) `CLAUDE_CODE_DISABLE_DEFERRED_TOOL_RESUME` 追加。重要修正: zsh の `=` 始まり語での Bash 失敗、自動コンパクションの古いシステムプロンプト再利用、`anyOf` 始まりスキーマの MCP ツール消失。docs 側: MCP 切断通知の2種分化（`still retrying`＝最長約1日リトライ）、`autoCompactWindow` の上限 1M 記載撤廃（100000 以上に）、サブエージェント `autoCompactWindow` と環境変数併設時は最小値使用の明文化、`CLAUDE_CODE_DISABLE_PROXY_SCHEME_REPAIR`・`OTEL_RESOURCE_INCLUDE_HOST` 収載、`/tui classic` 正式名化、PermissionRequest `allow` と deny ルール・mod の優先順位明文化。

**Codex CLI**: 新安定版なし（0.170.0 のまま。プレリリースは 0.172.0-alpha.2〔2026-11-19〕まで進行）。changelog ページに ChatGPT for iOS 1.2026.314 の Codex タスク関連項目（side chats のペアリング先保存、プロジェクトピッカー等）が追加されたが CLI 仕様への影響なし。hooks / build-plugins / app-server / codex-plugin-cc ページは行番号・Star 数等のノイズのみ。

**スキルエコシステム（Phase 3.5）**: 前回 2026-11-17 から7日以内のためスキップ。

### 更新ファイル

- specs/claude/changelog.md（v2.1.328 セクション追加、最終更新ヘッダを 2026-11-20 に更新）
- specs/claude/mcp.md（MCP 切断通知の2種分化・バックグラウンドリトライ最長約1日を反映）
- specs/claude/hooks.md（`mcp_tool` フックの `onFailure: "block"`〔v2.1.328+〕、PermissionRequest と mod の優先順位を反映）
- specs/claude/configuration.md（`autoCompactWindow` 上限撤廃、`CLAUDE_CODE_DISABLE_PROXY_SCHEME_REPAIR` 追加）
- specs/claude/skills-and-commands.md（`/code-review` 方針変更、`/tui classic`、サブエージェント `autoCompactWindow` の最小値ルール）
- kb/update-history.md（本記録）

## 2026-11-19 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.327**（2026-11-17）リリースを検出・反映。改善26件・バグ修正100件の品質リリース。ハーネス観点の目玉: (1) 権限・パスチェックの継続硬化（シンボリックリンク拒否、`blockReadsOutsideWorkingDirectories` 強化、auto モードがパッケージ実行系 allow ルール〔`pnpm dlx` 等〕も無視、PowerShell の追加確認）、(2) `ExitWorktree` が未保存作業を持ち得る worktree の削除前に確認、(3) サブエージェント挙動変更（兄弟メッセージでの再開がセッション権限設定に従う、`/model` 後も開始時モデル維持、Bedrock/Vertex/Foundry の進捗サマリ軽量化）、(4) `claude mcp add-json <name> -`（stdin 読込）＋ `.mcp.json` 保護強化、(5) auto モード classifier フォールバック課金の廃止予告、(6) `/status` の壊れた設定ファイル一覧、(7) Code Mode が mod のツールフックと共存可能に、(8) Bash 初回コマンド高速化（shell head start）。重要修正: 出力上限カット直後のコンパクションのツール呼び出し喪失、`--agents` エージェントのプラグインロード時喪失、コンパクション後 Edit の「File has not been read yet」、異モデル teammates のコンパクション誤動作、Remote Control worktree 停止時の `.env` 削除。docs 側: mods `$.agent` に `call`/`limits`（v2.1.326+）、mod コマンドの `isTextDisplayOnly`（v2.1.326+）、HTTP フック allowlist の managed settings 適用方法変更、`requiredVersionRange` と Desktop アプリの注記、sub-agents `memory` 説明改訂。

**Codex CLI**: **安定版 0.169.1（2026-11-17）と 0.170.0（2026-11-18）リリースを検出・反映**。0.169.1 はハイライトなしのメンテナンス。0.170.0 の目玉: TUI realtime 音声通話の WebRTC 対応、OTLP HTTP エクスポータの認証ヘッダ自動リフレッシュ、環境をまたぐ同名 MCP サーバーの実験的対応。修正は WebSocket→HTTP 即時フォールバック、MCP OAuth 競合、Cloud 会話再接続、Windows サンドボックス関連等。docs は sandbox ページが permission profiles 説明に更新。プレリリースは 0.172.0-alpha.1 まで進行。hooks / build-plugins / app-server / skills ページはナビノイズのみ。

**スキルエコシステム（Phase 3.5）**: 前回 2026-11-17 から7日以内のためスキップ。

### 更新ファイル

- specs/claude/changelog.md（v2.1.327 セクション追加、最終更新ヘッダを 2026-11-19 に更新）
- specs/claude/hooks.md（HTTP フック allowlist の managed settings 適用方法変更を反映）
- specs/claude/skills-and-commands.md（mods API `$.agent` に `call`/`limits` 追加〔v2.1.326+〕）
- specs/codex/changelog.md（0.169.1 / 0.170.0 を反映、最終更新ヘッダを 2026-11-19 に更新）
- kb/update-history.md（本記録）

## 2026-11-18 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.326**（2026-11-16）リリースを検出・反映。改善59件・バグ修正233件の大規模な品質・堅牢化リリース。ハーネス観点の目玉: (1) Code Mode と agent teams の併用対応、(2) 権限・サンドボックス硬化の大波（auto モードの一部シェルコマンド停止、`"decision": "block"` の維持強化、sandboxed コマンドの機微ホームフォルダ書き込み不可、`cp`/`mv` の確認、ワイルドカード allow ルールの無視等）、(3) サインインファイル（`.credentials.json`）保護、(4) worktree 隔離サブエージェントの git ブランチ書き換え拒否＋`ExitWorktree` の実行中削除拒否、(5) auto モード既定化の拡大、(6) malformed `plugin.json` プラグインがロードされるように（管理者要確認）、(7) plan mode コンパクションが応答モデル使用（コスト注意）、(8) `/update-config` の 93K→13K トークン削減。docs 側: hooks の `StopFailure` から `overloaded` 削除＋exit 2 と `continue: false` の優先順位明文化、code-mode の対応外アカウント追加、iPhone Duo シミュレータ対応。

**Codex CLI**: 新安定版なし（0.169.0 のまま。プレリリースは 0.171.0-alpha.12〔2026-11-17〕まで進行）。docs 側の実質更新: hooks ページの `hooks.json` 探索スコープ表の明文化（System `/etc/codex/hooks.json` / Windows `%ProgramData%` / User `$CODEX_HOME` / trusted project の4スコープ、standalone 発見、trusted のみロード、linked worktree の扱い）→ specs/codex/configuration.md に反映。app-server に stdio コード例追加。サイトナビが「Using GPT-6.2 Astra」に差し替え（新モデル案内の模様）。

**スキルエコシステム（Phase 3.5）**: 前回 2026-11-17 から7日以内のためスキップ。

### 更新ファイル

- specs/claude/changelog.md（v2.1.326 セクション追加、最終更新ヘッダを 2026-11-18 に更新）
- specs/claude/hooks.md（StopFailure の `overloaded` 削除、exit 2 × `continue: false` の優先順位、判定マトリクス更新）
- specs/claude/configuration.md（Code Mode: agent teams 併用可〔v2.1.326+〕、対応外アカウントに Google Cloud Anthropic managed 追加）
- specs/codex/configuration.md（hooks.json 探索スコープ表を4スコープに拡充＋探索詳細の注記）
- specs/codex/changelog.md（最終更新ヘッダを 2026-11-18 に更新）
- kb/update-history.md（本記録）

## 2026-11-17 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: 新バージョンなし（公式 changelog は v2.1.325 が最新のまま）。docs 側の差分は hooks.md の1点のみ: elicitation フック検証手順のデバッグログ確認文言の緩和（仕様変更なし）。他の追跡 docs ページ・llms.txt は不変。

**Codex CLI**: 新安定版なし（0.169.0 のまま。公式 changelog ページの差分はサイト共通ナビの変更のみ）。GitHub プレリリースは 0.171.0-alpha.8（2026-11-16）まで進行。**app-server ドキュメントに実質更新**: `model/list` の `modelProvider` パラメータ（未設定プロバイダは `-32600` + `modelProviderNotConfigured`）と、gateway OAuth のプロバイダ別サインイン（`capabilities.explicitGatewayOauth`、`account/gatewayOAuth/read` / `login`（`deviceAuth`）/ `changed` のフロー）→ specs/codex/changelog.md に反映。

**スキルエコシステム（Phase 3.5、前回 2026-11-10 から7日経過で実施）**:
- claude.com/plugins: 532 プラグイン（+2）。**Anthropic verified「Code Review」プラグイン新掲載**（複数専門エージェント＋確信度スコアリングの PR 自動レビュー）。組み込み `/code-review` と機能重複のため推薦には載せず追跡のみ
- anthropics/skills: 195.9K stars、スキル追加・削除なし。Office 系スキル（docx/pptx/xlsx/pdf）の保守更新のみ（#2217 / #2221）
- skills.sh: find-skills 4.4M トップ継続。hyperframes-cli 1.6M で 2 位に浮上。**design-mobile-apps 1.5M で 7 位 — 継続性確認につき Tier B 追加**（recommended.md、ルーブリック 8 点・観測 2 回のため Tier B 開始）
- openai/skills・openai/plugins・codex-plugin-cc・agentskills.io: 実質変化なし（stars / PR 数のノイズのみ）

### 更新ファイル

- specs/claude/changelog.md（最終更新ヘッダを 2026-11-17 に更新）
- specs/codex/changelog.md（最終更新ヘッダを 2026-11-17 に更新。app-server の modelProvider / gateway OAuth を記録）
- kb/skills/_index.md（last_patrol 2026-11-17、各参照先の観測値更新）
- kb/skills/recommended.md（design-mobile-apps を Tier B 追加、installs / stars 更新、分野カバレッジ表更新）
- kb/update-history.md（本記録）

## 2026-11-16 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: 新バージョンなし（公式 changelog は v2.1.325 が最新のまま。11-15 巡回検出分を本巡回の PR で確定）。追跡対象の docs ページ 51 件はすべて不変。llms.txt の差分はインデックス再編のみ（`plugins.md` が索引から削除。ページ自体は 200 で存続、内容も不変。plugins/* 配下への再編の続き）で新規ドキュメントなし。

**Codex CLI**: 新安定版なし（0.169.0 のまま。公式 changelog ページ不変）。GitHub プレリリースも 0.171.0-alpha.5（2026-11-14）から進行なし。releases API のハッシュ変化はダウンロード数等のノイズのみ。

**スキルエコシステム（Phase 3.5）**: 前回巡回 2026-11-10 から7日以内のためスキップ（github skills / claude.com/plugins / skills.sh / agentskills.io のハッシュ変化はキャッシュのみ更新）。

**巡回メモ**: 11-15 巡回は specs 更新まで完了していたが commit / PR が未了だったため、本巡回で 11-15 分（v2.1.325、Codex 新リリースなし確認、.codex/config.toml の model gpt-5.4→gpt-5.6、private registry 更新）を合流して 1 PR で確定。

### 更新ファイル

- specs/claude/changelog.md（最終更新ヘッダを 2026-11-16 に更新）
- specs/codex/changelog.md（最終更新ヘッダを 2026-11-16 に更新）
- kb/update-history.md（本記録と 11-15 分の記録を追加）

## 2026-11-15 — 公式ドキュメント巡回（記録は 11-16 に追記）

### 検出・更新

**Claude Code**: **v2.1.325**（2026-11-13）リリース（大型・88 修正）。目玉: sandboxed Bash が既定で通常の権限フローに従うように（opt-out は `sandbox.autoAllowBashIfSandboxed: true`）、read-only git も信頼外リポジトリで確認要求、スケジュールタスク / `/loop` の `allowed-tools`・フック宣言スキル実行前確認（無人実行は `permissions.allow` に `Skill(name)`）、`pluginDigests` 非推奨、VSCode プロンプトサジェスト、ネストスキルのロード変更、zstd デコード・Bash 権限チェックの隙等のセキュリティ修正。

**Codex CLI**: 新安定版なし（0.169.0 のまま）。プレリリースは 0.171.0-alpha.5（2026-11-14）まで進行。

### 更新ファイル

- specs/claude/changelog.md（v2.1.325 エントリ追加）
- specs/claude/configuration.md / hooks.md / mcp.md / skills-and-commands.md / tools.md / best-practices.md（v2.1.325 と docs 差分を反映）
- specs/codex/changelog.md（新リリースなしの巡回結果を反映）
- .codex/config.toml（model を gpt-5.6 に更新）
- private（registry: voice-server 追加のポインタ更新）

## 2026-11-14 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.323**（2026-11-12）リリース（大型）。目玉: Code Mode（実験的 opt-in、docs ページは未公開404のため次回巡回対象に登録）、`plugin.json` の `engines["claude-code"]`、`subagentStatusLine` 設定削除＋プラグイン `agent` 設定の非推奨化、`claude plugin validate` の TS フック型チェック、セッション間メッセージ上限 20→100,000、未知モデルIDのコンテキスト既定 200K→1M、権限・サンドボックス硬化多数（sudo/env ラッパー迂回修正等）、PreToolUse allow 後の権限チェック失敗時の再判定、managed プラグインの PreModelSwitch ロード失敗時は拒否→許可に変更。ドキュメント側も追随（ConfigChange の発火しない変更の明文化、components の Default settings 節削除、sandbox denyWrite の Linux/WSL2 未存在パス無効等）。

**Codex CLI**: **安定版 0.168.0 / 0.169.0 が同日リリース**（2026-11-13）。0.168.0: `features.tui_workspace`（サイド会話）、モデルプロバイダ閲覧・既定選択、録音添付、`features.image_generation_animation`、`tui.notification_method = "osc777"`、`features.multi_agent` 明示設定に警告（`agents.enabled` へ移行）。0.169.0: 複数サイドチャットタブ、command center タスク検索、Collapse turn details、ターミナルからのカスタムプロバイダ追加、`codex exec` の未信頼ディレクトリ硬化と `--trust` フラグ。プレリリースは 0.171.0-alpha.2 まで進行。

**スキルエコシステム（Phase 3.5）**: 前回巡回 2026-11-10 から7日以内のためスキップ。

**巡回メモ**: llms.txt の全URL（約155件）を巡回対象に自動登録してしまったため登録を取り消し、従来の選別スコープ（69件）に復元。llms.txt 本文の実差分は説明文の文言調整のみで新規ページなし。learn.chatgpt.com 系と codex-plugin-cc のハッシュ変化はビルドID・feature flag のノイズのみ。

### 更新ファイル

- specs/claude/changelog.md（v2.1.323 エントリ追加・巡回ヘッダ更新）
- specs/claude/configuration.md（subagentStatusLine 削除、denyWrite の Linux/WSL2 注記）
- specs/claude/skills-and-commands.md（プラグイン settings.json の agent 非推奨化）
- specs/claude/hooks.md（ConfigChange 発火条件、PreModelSwitch managed 失敗時挙動、権限チェック失敗時のフック再判定）
- specs/codex/changelog.md（0.168.0 / 0.169.0 反映）
- specs/codex/configuration.md（tui_workspace / image_generation_animation / agents.enabled / notification_method）
- specs/codex/commands.md（codex exec --trust と未信頼ディレクトリ挙動）
- kb/update-history.md（本記録）

## 2026-11-13 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: 本体の新リリースなし（v2.1.322 のまま、changelog ページも変更なし）。ドキュメント側の実質差分は skills / commands ページの1点のみ: **`/claude-api` に新サブコマンド `latency-optimize`**（v2.1.319+。既存の Claude API コードの時間消費箇所を特定し、待ち時間を減らす変更を提案）。前回巡回で登録した新規ページ群（code-review-* 6ページ、plugins/mods/* 5ページ、claude-tag、auto-mode-classifier-billing、hipaa-setup）はハッシュ不一致を示したが、前回はページ本体未保存（fetch 経路差）で、本体保存済みの34ページが全一致していることから false positive と判断。今回ページ本体を保存し次回から差分検出可能に。

**Codex CLI**: **安定版 0.167.2**（2026-11-11）リリース。内容は Google Cloud Vertex AI でのツール更新インクリメンタル送信の既定有効化1件のみ（opt-out: `[features]` の `incremental_tools_legacy_gcp = false`）。ChatGPT for iOS 1.2026.307（2026-11-10）も changelog 掲載。プレリリースは 0.170.0-alpha.2（2026-11-12）まで進行。

**スキルエコシステム（Phase 3.5）**: 前回巡回 2026-11-10 から7日以内のためスキップ。

### 更新ファイル

- specs/claude/skills-and-commands.md（/claude-api に latency-optimize 追加）
- specs/claude/changelog.md（巡回ヘッダ更新）
- specs/codex/changelog.md（0.167.2 反映）
- kb/update-history.md（本記録）

## 2026-11-12 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: 本体の新リリースなし（v2.1.322 のまま、changelog ページも変更なし）。代わりにドキュメント側の実質改訂が広範囲に検出され、矛盾3件を修正＋積み残し多数を反映。(1) **model-config**: `claude-fable-5` プレフィックスが Fable 5.2 も許可（specs は 5/5.1 のみで矛盾→修正）、**Mantle model IDs** 節新設、**Fable usage credits 同意フロー**（Remote Control/バックグラウンド/チームメイトでは dialogExpiry まで保留、`-p`/SDK は無確認課金）、Fable 5.1→`fable` 自動移行の詳細（Ultra 含む対象プラン・`(auto-updated)` 表示・effort リセット・適用除外）、組織 effort 上限の警告出力先（対話セッションは debug log 行き。specs が逆で矛盾→修正）、Foundry の opus→Opus 4.6 解決。(2) **cloud-environments**: 「API credentials」が **Network secrets** に改名され Pro/Max/Ultra/Team/Enterprise 全プラン対応（specs は Pro/Max 限定で矛盾→修正）、Secret type 拡張・`Not sent` マーカー、リソース上限（4 vCPU/16GB/30GB）と時間上限の整理。(3) **memory**: MEMORY.md 読み込み上限が「200行または25KBの早い方」に、オートメモリ frontmatter（`type` 4種・`modified` 自動記録）、rules symlink の外部インポート承認とネットワークパス（UNC 等）拒否、rule frontmatter は `paths` のみ解釈。(4) **tools-reference**: 非 UTF-8 ファイルの Edit/NotebookEdit 不可・Write の U+FFFD 拒否挙動。(5) **hooks**: `shell` 既定値の Windows 例外（Git Bash 無→powershell）、Notification の約6秒ゲートがターミナルにも適用、**ワークスペース信頼**（-p/SDK はダイアログなしで未信頼リポジトリのフックが走る）、MessageDisplay の入出力仕様、Agent 完了時 tool_response テレメトリ、permission update の rules エントリ型、exec form の Windows .cmd/.bat 制約ほか14件。(6) **sandbox/managed 積み残し**: `sandbox.credentials.envVars`・`filesystem.denyWrite` キー収載、`filesystem.disabled` のソース制限と残存保護、managed fail-closed 細則、managed-settings.d/ マージ規則、auto モードのコマンド単位許可ドメイン（v2.1.271+）、ローカルアドレス解決拒否・Seatbelt 等の実挙動。(7) **mods reference**: `Text` の typography props 4種（v2.1.299+）と `bold` 非推奨。(8) **docs 構造変化**: /code-review が6ページに分割、claude-tag が claude.com/docs/claude-tag/ へ移設、whats-new/* が llms.txt から消滅、新規ページ（auto-mode-classifier-billing、hipaa-setup 等）13件を次回巡回対象に登録。

**Codex CLI**: **安定版 0.167.1**(2026-11-10) リリース。差分はコミット2件のみ（通常の OpenAI Responses への opt-in incremental tools 追加 #59832、レガシー incremental tools の Bedrock 限定化 #60040）。プレリリースは 0.169.0-alpha.11（2026-11-11）まで進行。hooks ドキュメントはクラウドオーケストレーション節の見出し再構成のみで新事実なし、build-plugins / app-server / codex-plugin-cc はノイズ。

**スキルエコシステム（Phase 3.5）**: 前回巡回 2026-11-10 から7日以内のためスキップ。

### 更新ファイル

- specs/claude/configuration.md（矛盾3件修正、Mantle/usage credits/クラウド環境上限/オートメモリ/rules symlink/sandbox・managed 積み残し）
- specs/claude/hooks.md（shell 既定値、Notification 6秒ゲート、ワークスペース信頼、MessageDisplay ほか）
- specs/claude/tools.md（非 UTF-8 ファイルの Edit/Write 挙動）
- specs/claude/skills-and-commands.md（mods Text typography props、/code-review 6ページ分割注記）
- specs/claude/changelog.md（巡回ヘッダ更新）
- specs/codex/changelog.md（0.167.1 反映）
- kb/update-history.md（本記録）

## 2026-11-11 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.321**（2026-11-09）・**v2.1.322**（2026-11-10）の2リリースを反映。目玉は (1) **Claude Fable 5.2 追加**（`fable` エイリアスの新既定解決先。1Mコンテキスト・$8/$40 per Mtok。保存済み Fable 5.1 選択の自動移行、fast mode 対応、advisor ペア追加、`best` エイリアスは `opus` 解決に変更）、(2) **mods の権限挙動変更**（auto/bypass で Claude 作成 mod の自動有効化、mod ツール呼び出しの権限プロンプト省略、`breakPromptCache` による実行中会話のシステムプロンプト/ツール説明変更）、(3) `claude remote-control --settings`、(4) セキュリティ修正多数（MCP OAuth トークン流出・サンドボックス外実行・`cp`/`mv` の deny 迂回）、(5) v2.1.322 で Vertex の fast mode。ドキュメント側: settings-reference に `permissions.denyInsteadOfPrompting` 正式収載、hooks に MCP ツール巨大結果の「verdict なし」挙動＋長時間プログラムのバックグラウンド起動ガイド、model-config の fable/best エイリアス刷新、advisor 表に Fable 5.2、workflows の usage-limit 一時停止の Desktop Code タブ対応、interactive-mode の Ctrl+R ペースト内容検索、cli-reference の `claude rc` エイリアス、sandboxing の `index.lock` 対処、mods/reference の `breakPromptCache`。claude-tag ページは SPA シェル化によるノイズのみ。

**Codex CLI**: 安定版・SDK とも新リリースなし（0.167.0 のまま。プレリリースは 0.169.0-alpha.7 / 0.167.0-alpha.4.1〔いずれも 2026-11-09〕まで進行）。changelog / hooks / build-plugins / app-server ページの差分は特集記事差し替えのみ。

**スキルエコシステム（Phase 3.5）**: 前回巡回 2026-11-10 から7日以内のためスキップ。

### 更新ファイル

- specs/claude/changelog.md（v2.1.321 / v2.1.322 セクション追加・巡回ヘッダ更新）
- specs/claude/configuration.md（denyInsteadOfPrompting 正式収載、fable/best エイリアス解決、fastMode の Fable 5.2 / Vertex 対応、advisor ペア表）
- specs/claude/hooks.md（MCP ツール巨大結果の verdict なし挙動、長時間プログラムのバックグラウンド起動ガイド）
- specs/claude/skills-and-commands.md（mods の `breakPromptCache`）
- specs/codex/changelog.md（巡回ヘッダ更新）
- kb/update-history.md（本記録）

## 2026-11-10 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: 新リリースなし（v2.1.319 のまま、公式 changelog ページも変更なし）。ドキュメント側の実質改訂は **settings-reference のみ**: sandbox の詳細キー 9 件の収載を確認し specs/claude/configuration.md の sandbox テーブルに追記 — `sandbox.network.allowUnixSockets` / `allowAllUnixSockets`（WSL2 では Windows interop ソケットも再開通する点に注意）/ `allowLocalBinding` / `tlsTerminate`（実験的 TLS 終端。`mask` 認証情報置換の前提。User or managed のみ）、`sandbox.credentials.allowPlaintextInject`、`sandbox.ignoreViolations`（違反レポートのみ抑止、ブロックは維持）、`sandbox.enableWeakerNestedSandbox`（非特権 Docker 内 bubblewrap 用）、`sandbox.enableWeakerNetworkIsolation`（macOS trustd 到達許可）、`sandbox.filesystem.allowManagedReadPathsOnly`（Managed のみ）。commands / claude-tag ページの差分は HTML 配信ノイズのみ。

**Codex CLI**: 安定版・SDK とも新リリースなし（0.167.0 のまま、プレリリースも 0.169.0-alpha.3〔2026-11-07〕から進行なし）。hooks / build-plugins / app-server / changelog ページのハッシュ変化はビルド ID 等のノイズで、hooks の 14 イベント構成・Plain-text aliases 等は 2026-11-09 反映済みの内容と一致。codex-plugin-cc も push なし（stars 35.0K に増のみ）。

**スキルエコシステム（Phase 3.5、前回 2026-11-03 から7日経過で実施）**:
- anthropics/skills: 190.6K stars（+3.9K）。スキル追加・削除なし（19 据え置き）。#2146（2026-11-06）で **Office 系スキルのライセンスが Apache 2.0 に変更**（ハーネスへの組み込み配布がしやすくなった）
- openai/skills: コミットなし（deprecated 継続）
- claude.com/plugins: 530 プラグイン（前回 528）
- skills.sh: find-skills 4.3M でトップ継続。**新顔 design-mobile-apps（designed-by-ai/skills）1.3M で 7 位初観測**（継続性未確認のため推薦見送り、次回巡回で推移確認）。agent-browser 1.4M で 5 位安定（Tier A 維持）
- agentskills.io: 仕様変更なし

### 更新ファイル

- specs/claude/changelog.md（巡回ヘッダ更新）
- specs/claude/configuration.md（sandbox 詳細キー 9 件追記）
- specs/codex/changelog.md（新リリースなしの記録）
- kb/skills/_index.md（last_patrol 2026-11-10、stars / トレンド / ライセンス変更反映）

## 2026-11-09 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.319**（2026-11-06）リリースを反映。目玉は MCPタスクのターミナル対応（即バックグラウンド化・feature-flag 不要化。`CLAUDE_CODE_DISABLE_MCP_TASK_BACKGROUND` / `CLAUDE_CODE_DISABLE_MCP_TASKS`）、`permissions.denyInsteadOfPrompting`、auto モードのサーバーチェック厳格化（ローカル分類器フォールバック廃止。`CLAUDE_CODE_AUTO_MODE_SERVER=0` で旧挙動）、セキュリティ修正多数（Bash 権限バイパス、worktree 作成時サンドボックス脱出、`sed` 権限スキップ等）、自己ペース `/loop` の終了挙動変更（`CLAUDE_CODE_LOOP_KEEPALIVE`）、`CLAUDE_CODE_DISABLE_FEATURE_FLAGS`。

ドキュメント側の実質改訂:
- **hooks（実質差分11件）**: PostToolUse の割り込み後実行（10秒猶予・timeout 無視で kill、v2.1.319 新設節）、deferred ツール利用不能時の挙動変更（specs の旧挙動記述を修正。`CLAUDE_CODE_DROP_UNAVAILABLE_DEFERRED_TOOL`）、PermissionRequest の decision 制御表・プロンプト不可セッションでのデフォルト deny・permission update エントリ型表、ユーザー操作必須ツール（AskUserQuestion / ExitPlanMode は allow+updatedInput 必須）、`if` 単一セグメントパターンは cwd 直下のみ、PostToolUse matcher の Bash / 外部書き換え非発火、Stop の割り込み非発火、timeout 30秒対象に PostModelSwitch
- **mcp / configuration / tools**: MCP タスクの時間制限と `outcome unknown.` の二重実行リスク、新環境変数5点収載、`CLAUDE_CODE_AUTO_MODE_SERVER` の版数整合（v2.1.271+ / v2.1.281+）、ScheduleWakeup の終了挙動

ノイズ / specs 反映不要: commands・claude-tag ページ（HTML 配信化の見かけ差分のみ）、desktop-ios-simulator のデスクトップ UI 挙動2点（同意拒否時はデバイス非アタッチ・非起動に変更、ペイン最小化 / クローズ新セクション — CLI ハーネス非影響のため記録のみ）。

**Codex CLI**: 新安定版なし（0.167.0 のまま、プレリリースは 0.169.0-alpha.3〔2026-11-07〕まで進行）。公式 hooks ドキュメントの拡充を反映: 新イベント `PreModelRequest` / `PostModelRequest`（12→14種）、PreToolUse `updatedInput` によるツール書き換え、PermissionRequest 出力契約（deny 優先・fail closed）、共通入力 `permission_mode`、SessionStart `fork`、SessionEnd 発火条件（30分アイドル・同期3秒上限）、async 同時実行上限8、code mode 適用表。app-server ページからリモート TUI 接続・WS 認証・`networkApprovalContext`（承認の宛先単位グルーピング）を反映。`[permissions.network]` / `prompt-user` は GitHub README が根拠のため次回巡回で README 取得後に反映予定。

**スキルエコシステム（Phase 3.5）**: last_patrol 2026-11-03 が7日以内のためスキップ。

### 更新ファイル

- specs/claude/changelog.md（v2.1.319）
- specs/claude/hooks.md（11件反映）
- specs/claude/configuration.md（新設定キー・環境変数、`requireCoworkFullVmSandbox` 補記）
- specs/claude/mcp.md（MCP タスク条件更新・時間制限・requiresUserInteraction とフックの関係）
- specs/claude/tools.md（ScheduleWakeup）
- specs/codex/changelog.md（新リリースなしの記録）
- specs/codex/configuration.md（hooks 14種化ほか）
- specs/codex/commands.md（app-server 加筆）

## 2026-11-07 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: 新リリースなし（v2.1.318 のまま、公式 changelog ページも変更なし）。ドキュメント側の実質的改訂は3点:
- **hooks**: 新セクション「Match Monitor commands」（v2.1.314+。`Bash` matcher の PreToolUse / PermissionRequest は Monitor コマンドでも発火するが allow / updatedInput 無効。allow・書き換えには `Bash|Monitor` 等へ切り替え）、Notification タイプ `auth_storage_failure` 追加（v2.1.288+）、新セクション「PreCompact output」（exit 0 時の stdout がコンパクション要約への指示になる。10,000 文字上限、ファイル退避の対象外）
- **model-config**: 新セクション「Subagents switch or fail without asking」（v2.1.318。サブエージェント内の flagged リクエストは確認なしでフォールバック再実行 or `Agent terminated early due to an API error` で失敗）
- **settings-reference**: fast mode の対応モデルを Opus 5.5 / Opus 5 / Opus 4.8 と明記、`/fast` を他モデルから実行すると Opus に切替（specs は反映済みだった）、`autoInstallIdeExtension` が VS Code / JetBrains ターミナル内では `/config` に表示

文言調整のみ（specs 反映不要と判断）: env-vars の `CLAUDE_CODE_EXTRA_BODY` 適用範囲明確化（会話外リクエストには非適用）、cloud-environments のシークレット UI 文言、claude-projects の Auto-continue 設定行追加（Projects は specs 対象外）、desktop-ios-simulator のセッション別シミュレータ廃止、agent-teams 微修正。`commands`（.md なし）と `claude-tag.md` は非 .md パスが HTML SPA シェルを返すようになっただけで実質変更なし。

**Codex CLI**: **0.167.0 安定版**（2026-11-06）リリースを反映: `codex agents --no-daemon`、バックエンド切り替え（ドラフト保持）、ローカル画像添付プレビュー、`gcp_setup_wizard`（Vertex AI セットアップ）、`/experimental` のシステムプロキシオプトイン、承認中のパッチ詳細展開ほか。hooks ドキュメントは「Hooks with cloud orchestration」「Managed hooks in local Codex」に再構成されたが内容は specs 反映済みの範囲内。

**スキルエコシステム（Phase 3.5）**: last_patrol 2026-11-03 が7日以内のためスキップ。

### 更新ファイル

- specs/claude/hooks.md（5.4 Monitor マッチング新設、`auth_storage_failure`、PreCompact stdout 仕様）
- specs/claude/configuration.md（`switchModelsOnFlag` のサブエージェント挙動 v2.1.318）
- specs/codex/changelog.md（0.167.0 安定版）

## 2026-11-06 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: 新リリースなし（v2.1.318 のまま、公式 changelog ページも変更なし）。ドキュメント側の実質的改訂は小粒で3点:
- **env-vars**: `CLAUDE_CODE_DISABLE_BG_STABLE_PATH` 収載（macOS ネイティブインストーラのバックグラウンドセッションのホストプロセスを `ClaudeCode.app` でなくインストール済みバイナリから起動。v2.1.295+、settings / MDM の `env` ブロックに設定）
- **best-practices**: `--settings` で渡した hooks は `--bare` 下では実行されない旨の注記
- **settings-reference**: Anthropic が server-managed settings を必須指定でき、その場合 `forceRemoteSettingsRefresh` 未設定でも取得まで起動ブロック

文言調整のみ（specs 反映不要と判断）: settings の `~/.claude.json` 破損時挙動の記述整理、`defaultMode` の表現変更、desktop-ios-simulator のアプリ起動が permission mode 対象に、claude-projects トラブルシュート手順、skills の `effort` リンク追加。

**Codex CLI**: 安定版・SDK とも新リリースなし（0.166.0 のまま、プレリリースは 0.168.0-alpha.3〔2026-11-05〕まで進行。公式 changelog ページも実質変更なし）。

**スキルエコシステム（Phase 3.5）**: last_patrol 2026-11-03 が7日以内のためスキップ。

### 更新ファイル

- specs/claude/configuration.md（env var 1件追加、`forceRemoteSettingsRefresh` 注記）
- specs/claude/best-practices.md（`--bare` × hooks 注記）
- specs/claude/changelog.md（2026-11-06 巡回ヘッダ）
- specs/codex/changelog.md（2026-11-06 巡回ヘッダ）

## 2026-11-05 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.318**（2026-11-04）リリースを反映:
- **サブエージェント実行の安定化**: flagged メッセージの「Ask each time」設定時はモデル切替でなく停止、バックグラウンドサブエージェントのシェルコマンドを全プロバイダで3分後にバックグラウンド化（プロンプトキャッシュ失効防止）、Bedrock/Vertex/Foundry・テレメトリオフ時の進捗サマリはコールドキャッシュで最大5分待機
- **mod の `$.model.fork` に `effort` オプション**（changelog 先行）、`prompt.submit` のアタッチ内容はユーザーターン内に留まる変更
- **`deniedMcpServers` の URL エントリが Anthropic 提供サーバー・クラウド/self-hosted runner のコネクタもブロック**
- 認証期限の可視化（`claude auth status` の `loginExpiresAt`、`claude -p` JSON の `credential_expires_at`、期限10日前 stderr 警告）
- 共有ネットワークホームの堅牢化（settings / ログイン保存、非 JSON `~/.claude.json` の扱い変更）ほか改善15件・修正47件

**ドキュメント改訂**（`.prev` キャッシュ不在のため全文突合。一部は本日以前の改訂分を含む）:
- **hooks（大幅差分）**: FileChanged 入力は `event`（change/add/unlink）、CwdChanged は `old_cwd`/`new_cwd`、WorktreeCreate 入力は `name` のみ、PreCompact はブロック可、HTTP フック 2xx テキストボディは非ブロッキングエラー、`suppressOutput` 効果なし、Setup×`CLAUDE_ENV_FILE`、auto モード下の `updatedInput`、matcher 3分類＋プラグイン MCP スコープ付きツール名、terminalSequence allowlist、`team_name` 非推奨化等
- **agent-teams / sub-agents**: チーム config・メールボックスの保存場所と検証仕様、`-p`/SDK ではチームメイト不可、計画自動承認の条件化（スポーン後に権限モード未変更の場合のみ）、チームメイト定義の `disallowedTools`/`effort`/`autoCompactWindow`、split-pane への `--disallowedTools` 伝播等
- **env-vars / model-config / memory / settings-reference**: `FORCE_HYPERLINK` の挙動反転（v2.1.314）、CLAUDE.md のサイズ上限と警告（4 MiB スキップ・オンデマンドファイル文字数上限）、`deniedMcpServers` 詳細、`CLAUDE_CODE_SUBAGENT_EFFORT`（別モデルにはセッション effort 不適用）
- **commands**: `/code-review ultra` が推奨呼称（`/ultrareview` はエイリアス、Pro/Max/Ultra 3回無料）、`/clear [name]`、`/simplify [target]`、**`/commit-push-pr` は2日連続収載なし＝削除と判断**（前回巡回の宿題を解消）
- **best-practices**: `/context all`、`/batch` の計画承認→PR フロー、クラウドスケジュールの GitHub/API トリガー
- **mods/reference**: `prompt.submit` の `next({...e, context})`、`agent.spawn` の resume 発火（v2.1.299+）

**Codex CLI**: 安定版・SDK とも新リリースなし（0.166.0 のまま、プレリリースは 0.168.0-alpha.1〔2026-11-04〕まで進行）。公式 changelog の掲載内容に変化なし。

**Phase 3.5 スキルエコシステム**: `last_patrol: 2026-11-03` が 7 日以内のためスキップ。

**巡回対象の追加**: `plugins/mods/api.md` をキャッシュに追加（mods の `$.model` API 収載ページ）。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.318 エントリ追加＋巡回ノート
- `specs/claude/hooks.md` — docs 大幅差分の反映（入力スキーマ修正・新規事項多数）
- `specs/claude/agent-teams.md` — config/メールボックス仕様、計画承認条件、チームメイト定義フィールド等
- `specs/claude/configuration.md` — `FORCE_HYPERLINK` / memory サイズ上限 / `deniedMcpServers` / `CLAUDE_CODE_SUBAGENT_EFFORT`
- `specs/claude/skills-and-commands.md` — `/code-review ultra` 等コマンド改訂、mods reference 差分、`/commit-push-pr` 削除判断
- `specs/claude/best-practices.md` — 小規模追補3点
- `specs/codex/changelog.md` — 巡回ノート（新リリースなし）

## 2026-11-04 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.317**（2026-11-03）リリースを反映:
- **Agent SDK フックコールバックに `onFailure: "block"`**（SDK フックの fail-closed 化）、アカウントメール送信前チェック、`CLAUDE_CODE_DISABLE_NESTED_SESSION_ID`（self-hosted runner のネストセッション ID 分離の旧挙動復帰用）
- SendMessage が実行中コマンドを停止せずバックグラウンド化して早く届くように。メインと異なるモデルのサブエージェント / チームメイトはそのモデルの保存済み effort を使用（セッション effort 継承をやめた）
- OTel に `anthropic.plan` / `seat_type` / `provider` / `custom_base_url`、gateway 管理 API にコストレポート `GET /v1/organizations/analytics/cost`
- Read の「未変更スタブ」廃止、Ctrl+C での全バックグラウンドエージェント停止の修正、Grep/Glob タイムアウト部分結果の扱い修正ほか 62 件の修正

**ドキュメント改訂**:
- **mcp**: OAuth 401 時の再接続が refresh token の有無で二分化（なしの場合はトークンなし接続でサインアウト状態のままツール継続）、クラウドセッションの elicitation カード（Form / URL / Decline）収載
- **interactive-mode / sub-agents**: `/btw` がサブエージェントのトランスクリプトを開いていればそこから回答（v2.1.314+）、usage limit 自動継続は 3 回連続で停止
- **settings / managed-settings**: `useAutoModeDuringPlan` の `false` 適用元の明文化（`--setting-sources` 除外ファイルは効かない）、`blockReadsOutsideWorkingDirectories` のセッション途中削除はブロック継続
- **sandboxing / settings-reference**: `sandbox.network.allowMachLookup` の挙動詳細（サンドボックス外到達・末尾 `*` プレフィックス・`"*"` 全許可）
- **memory**: rules の `paths` glob 意味論を明確化（ベースディレクトリ基準でどこでもマッチ、先頭 `/` でルート直下限定）

**Codex CLI**: 安定版・SDK とも新リリースなし（0.166.0 のまま、プレリリースは 0.167.0-alpha.4〔2026-11-03〕まで進行）。公式 changelog の掲載バージョンに変化なし。

**Phase 3.5 スキルエコシステム**: `last_patrol: 2026-11-03` が 7 日以内のためスキップ。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.317 エントリ追加＋巡回ノート
- `specs/claude/mcp.md` — OAuth 401 再接続の二分化、クラウドセッション elicitation カード
- `specs/claude/configuration.md` — `useAutoModeDuringPlan` / `blockReadsOutsideWorkingDirectories` / `sandbox.network.allowMachLookup` / rules `paths` glob 意味論
- `specs/claude/skills-and-commands.md` — `/btw` サブエージェントトランスクリプト回答、`/rate-limit-options` 自動継続 3 回制限
- `specs/codex/changelog.md` — 巡回ノート（新リリースなし）

## 2026-11-03 — 公式ドキュメント巡回＋スキルエコシステム巡回

### 検出・更新

**Claude Code**: 新リリースなし（v2.1.316 のまま）。一方でドキュメント側の改訂が大規模:
- **settings / settings-reference**: `permissions.blockWritesOutsideWorkingDirectories` が正式収載（スコープ・例外・fail-closed 挙動の詳細付き）、新キー `worktree.location`（Desktop SSH のリモート worktree 配置先）、`crossSessionInbound` / `remoteControlAtStartup` の解決順明文化、`/config key=value` ショートハンド・壊れた設定の `~/.claude/backups/` 自動復旧・クラウドセッションが読む設定の整理
- **tools-reference**: 権限ルール specifier 形式の体系化（`Bash(...)` は Monitor にも、`Read(...)` は LSP にも適用、`Edit(...)` allow は同パス Read も付与）、Edit の「読了後にディスク変更されたファイルも一意マッチなら編集可」等
- **commands**: `/import` に Cursor 追加（v2.1.265+）、**Claude Design スタンドアロンサイト閉鎖予告（2026-12-14）**、`/review` は `/code-review` の完全エイリアス、`/commit-push-pr` が公式リファレンスから消失（次回巡回で要確認）
- **best-practices の再全面改訂**: 「デフォルトで十分、設定するのは Claude に見えないものだけ」枠組み、決定論的 vs 非決定論的指示の対比、検証の4段階ラダー、無人実行前の5つの質問等
- claude-apps-gateway-on-aws: エンタープライズ AWS デプロイ手順のみでハーネス設計に関わる内容なし（spec 対応不要）

**Codex CLI**: 安定版・SDK とも新リリースなし（0.166.0 のまま、プレリリースは 0.167.0-alpha.3 まで進行）。公式 changelog・アナウンスとも新着なし。

### Phase 3.5 スキルエコシステム

- **anthropics/skills**: スキル増減なし（19 スキル据え置き）。186.7K stars（+3.0K）。2026-10-28 の #2087 で **mcp-builder が MCP TypeScript SDK v2 対応に改訂**（v1/v2 選択ガイド・移行 codemod・self-check スクリプト。v1 はバグ/セキュリティ修正のみ）
- **claude.com/plugins**: 528 プラグイン（前回 549 から微減、掲載整理とみられる）。上位の顔ぶれ変化なし
- **openai/skills**: deprecated 継続、デフォルトブランチにコミット増なし（28.5K stars）
- **Codex Skills Docs**: 308 リダイレクト・仕様とも変更なし（`agents/openai.yaml` のメタデータ構成を sources.md に追記）
- **agentskills.io**: 仕様変更なし。clients.md は JS レンダリングで実カウント不能のため 46 プラットフォーム据え置き
- **skills.sh**: find-skills 4.2M でトップ継続。**agent-browser 1.3M / 5 位** — 前回予告どおりルーブリック採点し **Tier A 昇格**（関連性 2 + 互換性 3 + 採用 2 + 鮮度 2 + リスク -1 = 8 点）。reddit-automation 1.2M / 9 位で継続性確認（リスク -2 のため Tier B 据え置き）

### 更新ファイル

- `specs/claude/changelog.md` — 2026-11-03 巡回ノート（リリースなし・ドキュメント改訂の要約）
- `specs/claude/configuration.md` — `blockWritesOutsideWorkingDirectories` 正式収載反映、`worktree.location` 追加、設定解決順・バックアップ復旧等
- `specs/claude/tools.md` — 権限ルール specifier 体系、Monitor / Edit / WebFetch / EndConversation 等の挙動詳細
- `specs/claude/skills-and-commands.md` — `/import` Cursor、Claude Design 閉鎖予告、`/review` エイリアス等
- `specs/claude/best-practices.md` — 新ページ構成を反映（+164 行）
- `specs/codex/changelog.md` — 2026-11-03 巡回ノート（リリースなし）
- `kb/skills/_index.md` — last_patrol 2026-11-03、各参照先の最新状況、Tier A/B 一覧（12/10）
- `kb/skills/recommended.md` — agent-browser を Tier A へ昇格、分野カバレッジ表更新、installs 更新
- `kb/skills/sources.md` — last_checked、openai/skills stars、Codex Skills 仕様注記、agentskills.io 注記

## 2026-11-01 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.316（2026-10-31）を反映**（2.1.315 は公開リリースなし）。ハーネス観点の目玉:
- **新環境変数 3 つ**: `CLAUDE_CODE_DISABLE_ULTRATHINK`（`ultrathink` キーワード無効化）、`CLAUDE_CODE_SUBAGENT_EFFORT`（指定のないサブエージェントの effort 既定。従来はセッションの effort を継承）、`CLAUDE_CODE_DISABLE_LOOPED_CROSS_CERT_DROP`（ループ相互認証のクロス証明書保持）。いずれも env-vars ページ未収載＝changelog 先行
- **Opus 4.8 の fast mode 非推奨化**（2026-10-30 付、2026-11-30 削除。削除後はエラーでフォールバックなし。Opus 5.5 へ移行）
- **Team / Enterprise の server-managed settings が承認プロンプトなしで適用に**（検証できない保存コピーは拒否）
- gateway: `pooled_budget`（グループ共有月次予算）、`managed.policy_mode: layered`、Bedrock upstream の `guardrail.input_tagging`
- 重要修正: 自己終了時のシェルコマンド残留（macOS / Linux）、`SHELLOPTS` export 時の Bash スクリプト停止、継承モデルのサブエージェントが wake でメインモデル化、`--restricted` の Read allow 経由ディレクトリ外アップロード、PowerShell フックの exit 2 ブロック不能ケース

ドキュメント側: docs ページのレンダリング形式変更（タブ→`[tab]`・アコーディオン→`[accordion]` マーカー化）のみで実質的な仕様変更なし。claude-tag.md は HTML 配信に変わったが内容は同一（claude.com/docs/claude-tag/overview へ正規化）。

**Codex CLI**: 新バージョンなし（0.166.0 のまま。changelog・GitHub releases とも変化なし）。

**Phase 3.5 スキルエコシステム巡回**: スキップ（前回 2026-10-26 から 7 日以内）。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.316 追加
- `specs/claude/configuration.md` — 新環境変数 3 つ追加、`fastMode` に Opus 4.8 非推奨化注記

## 2026-10-31 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.314（2026-10-30）を反映**（2.1.313 は公開リリースなし）。ハーネス観点の目玉:
- **`permissions.blockWritesOutsideWorkingDirectories`**（Write / Edit / NotebookEdit がワーキングディレクトリ外を全権限モードで拒否。settings-reference 未収載＝changelog 先行）
- **フック `if` 条件が Monitor ツールのシェルコマンドにマッチ**＋Bash マッチのフックが Monitor 起動コマンドでも実行（block / ask のみ）
- **アイドルコンパクション拡大**（VS Code / Desktop Code タブ、テレメトリ無効サブスクライバー、1 時間キャッシュ有効の Bedrock / Vertex / Foundry / gateway）
- 重要修正: effort キャップの "Invalid effort level" 連続失敗、`claude -p` 起動失敗の exit 0 無出力、`-p --resume` worktree のサンドボックス未保護、`--setting-sources` 除外ファイルからの設定漏れ、PreCompact フック巨大出力の compaction 失敗（10,000 字切断）

ドキュメント実質改訂（大規模）:
- **新プランティア「Ultra」が全ドキュメントに追加**（Pro / Max / Ultra 並記）
- **effort 解決順が 5 段階に細分化**（env var → セッション中の選択 → `--effort` → 設定 → モデル既定）＋スキル `effort` はターンの残り（`context: fork` はフォーク先）と明確化
- **hooks に「PreToolUse ask decisions in auto mode」節新設**（分類器が拒否のみ可能なケース、`SubagentHandback` の deny 時最大 3 回リトライ）
- **WebSearch の `mode` フィールド収載**（standard / extended、v2.1.282+）、**`/restart`（`/update`）コマンド収載**（v2.1.288+）
- sandboxing: `denyWrite` glob の symlink 解決注記。claude-projects: スレッド上限 200→500/日

**Codex CLI**: **0.166.0 安定版（2026-10-29）を反映**。キーボード駆動トランスクリプト選択、GPT-6.1 Terra の Vertex AI / Bedrock カタログ追加、`codex queue --resume`、`codex doctor --network-only`、resume / fork の承認設定・reasoning トークン集計保持等。hooks / build-plugins / app-server / skills / codex-plugin-cc 各ページはノイズのみ。

**Phase 3.5 スキルエコシステム巡回**: スキップ（前回 2026-10-26 から 7 日以内）。GitHub スキルリポジトリ群・skills.sh・claude.com/plugins はカウンタ変動のみで実質変更なし。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.314 追加
- `specs/codex/changelog.md` — CLI 0.166.0 追加
- `specs/claude/configuration.md` — `permissions.blockWritesOutsideWorkingDirectories` 追加、effort 解決順 5 段階化・スキル / サブエージェント effort 適用範囲の改訂
- `specs/claude/hooks.md` — effort フィールド記述刷新、auto モードでの PreToolUse ask 節追加
- `specs/claude/tools.md` — WebSearch `mode` フィールド追加
- `specs/claude/skills-and-commands.md` — スキル `effort` 適用範囲改訂、`/restart` 追加、`/privacy-settings` の Ultra 追記

## 2026-10-30 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: 新バージョンなし（changelog.md ハッシュ不変、v2.1.312 のまま）。ドキュメント実質改訂を反映:
- **mcp.md**: `claude mcp remove` はローカルの OAuth トークンを消すが認可サーバー側で失効させない → 失効したい場合は先に `claude mcp logout <name>`。新ステータス `✘ Blocked by enterprise managed policy`（managed MCP のallowlist/denylistブロックは非表示になる点と区別）。環境変数の**空文字列は「設定済み」扱い**で `${VAR:-default}` が空に展開される注意
- **env-vars / model-config**: `CLAUDE_CODE_EFFORT_LEVEL=auto|unset` で「**effort レベルを送信しない**」が可能に（API 既定が適用。`/effort status` で確認、v2.1.304 より前は表示バグ）。`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS` とは別に**バックグラウンドセッション停止は `CLAUDE_CODE_DISABLE_AGENT_VIEW=1`** と明記
- **settings-reference / managed-settings**: アイドルコンパクションの対象が VS Code 拡張 / デスクトップ Code タブ（ローカル or SSH 実行セッション）に拡大（「Anthropic 選定アカウント」条件が消滅）、アイドル時間は約54分→約1時間表記に。**ログインキー（`forceLoginOrgUUID` / `forceLoginMethod`）の供給元ルール新設**: MDM ポリシー / managed ファイルがリモート設定（admin コンソール）に優先
- **skills.md**: description 内の山括弧が `&lt;` / `&gt;` 表示になる件と回避策（角括弧 or `argument-hint`）
- plugins 系: `claude-code-plugins` の「demo マーケットプレイス」呼称が削除（文言のみ、specs 更新不要）

**Codex CLI**: 新安定版なし（0.165.0 のまま。GitHub タグは 0.166.0-alpha.6 まで進行）。learn.chatgpt.com はナビ改編のみ（enterprise/plugin-management が「Import and sync plugins from GitHub」に改題、API credits ページ追加 — いずれも CLI 仕様に影響なし）。codex-plugin-cc は push なし（Stars 34,672→34,706）。

**Phase 3.5 スキルエコシステム巡回**: スキップ（前回 2026-10-26 から 7 日以内）。

### 更新ファイル

- `specs/claude/mcp.md` — mcp logout による失効手順、enterprise policy ブロック表示、空文字列展開の注意
- `specs/claude/configuration.md` — `CLAUDE_CODE_EFFORT_LEVEL` 行追加（auto/unset = 未送信）、`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS` 詳細化、idleCompaction 条件改訂、`forceLoginOrgUUID` ログインキー供給元ルール
- `specs/claude/skills-and-commands.md` — description の山括弧エスケープ表示と回避策

## 2026-10-29 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.312（2026-10-27）を反映**。ハーネス観点の目玉:
- **prompt / agent フックの同時実行上限**（セッションあたり最大 24 並列、タイムアウト超え待機は最大 12。`timeout` の 1 秒未満指定は 1 秒扱い。公式 hooks ページ未収載＝changelog 先行）
- **サブエージェント `autoCompactWindow` が `CLAUDE_CODE_AUTO_COMPACT_WINDOW` のウィンドウを引き下げ可能に**（公式 sub-agents ページは旧挙動のまま＝changelog 先行）
- **Bedrock / Vertex / Foundry / Mantle の未認識モデル名が既定で短縮システムプロンプトに**（`CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT=0` でフル維持）＋安全性分類器フラグ時の自動モデル切替が未認識モデル名もカバー
- gateway `oidc.user_id_claim`、OTel `claude_code.safety_event` 送信停止
- **重要修正**: 冒頭しか読んでいない巨大 CLAUDE.md / rules / @-include の Write 上書き、git 深部 `cd` 後の per-directory / `paths:` スキル不発見、不正名コマンド 1 つで `claude -p` 無出力

**ドキュメント改訂**: env-vars に `CLAUDE_CODE_EVEN_MORE_DANGEROUSLY_SKIP_PERMISSIONS`（v2.1.311）収載、model-config に `ultrathink` xhigh 昇格収載（changelog 先行解消）。

**Codex CLI**: **0.165.0 安定版（2026-10-27）を反映**。Vertex AI 組み込みプロバイダ（`model_provider = "gcp"`）、GPT-6.1 Terra カタログ追加、会話中 reasoning effort 変更の既定有効化、memory v2 既定化＋外部エージェントメモリインポート、マーケットプレイス URL 検証のセキュリティ修正。GitHub タグは 0.166.0-alpha.5 まで進行。iOS は 1.2026.286 のまま。

**Phase 3.5 スキルエコシステム巡回**: スキップ（前回 2026-10-26 から 7 日以内）。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.312 追加
- `specs/claude/configuration.md` — `CLAUDE_CODE_EVEN_MORE_DANGEROUSLY_SKIP_PERMISSIONS` 追加、`CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT` / `CLAUDE_CODE_DISABLE_REFUSAL_FALLBACK` の v2.1.312 挙動追記
- `specs/claude/hooks.md` — prompt / agent フック同時実行上限（v2.1.312）
- `specs/claude/skills-and-commands.md` — `autoCompactWindow` の陳腐化注記を更新
- `specs/codex/changelog.md` — 0.165.0 追加

## 2026-10-28 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.311（2026-10-26）を反映**。ハーネス観点の目玉:
- **`ultrathink` が対話端末で xhigh effort 実行に**（Opus 5.5 / Sonnet 5.5 / Haiku 5.5 / Fable 5.1、Anthropic API のみ。レインボー表示は effort を上げられる場面のみ）
- **モデル名・ID の `[1m]` サフィックス廃止**（効果のないモデル。指定は引き続き受理）
- **`DISABLE_COMPACT` の片方向化**（オフ方向のみ）、Bedrock / Mantle / Vertex / Foundry のモデル設定が署名付きファイル由来に（`CLAUDE_CODE_MODEL_CATALOG=off`）
- **重要修正**: `SubagentStop` フック毎分2回誤発火、サブエージェントが起動後接続の MCP ツールを使えない問題、compaction 直後の MEMORY.md / CLAUDE.md 古い内容参照、`/code-review` 等のセッション再起動時二重実行

**ドキュメント実質差分の一括反映**（docs ページ再生成に伴う未収載分を精査）:
- hooks: UserPromptSubmit のタイムアウト挙動（出力破棄 vs SDK コールバックはブロック）、プロンプトチェック中 Esc、`permissionDecision: "defer"` の全メカニクス
- mcp: **MCPタスク（サーバー側実行、public beta、v2.1.304+）**、`anthropic/requiresUserInteraction`、`idempotentHint` / `readOnlyHint`、`--callback-port`、ツール名128字上限
- best-practices: **公式ページ全面改稿を反映** — 強調（IMPORTANT/YOU MUST）推奨の撤回、「やめてよいこと」テーブル（コンテキスト保全目的のサブエージェント等の廃止）、effort 中心のデフォルト変更指針
- agent-teams: `--setting-sources` のチームメイト伝播、auto-mode クラシファイアの全エージェント間メッセージ審査、in-process チームメイトのバックグラウンドサブエージェント不可
- skills-and-commands: `/claude-api` サブコマンド追補、`/doctor` 使用量チェック（v2.1.305+）、`/workflow-authoring`、コマンドメニューマッチング、claude-security スキャン effort、mods イベントカタログ（`settings.read` / `prompt.mention` 追加等）
- configuration: `ultrathink` キーワード仕様、Haiku 5.5（`claude-haiku-5-5`）、`sshHostCommands`、compaction 系環境変数群（`DISABLE_COMPACT` / `CLAUDE_CODE_MAX_CONTEXT_TOKENS` の依存関係等）、`CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT`
- tools: workflows の `ultracode` キーワード有効範囲・保存と配布・`args`

**Codex CLI**: 安定版・SDK とも新リリースなし（安定版 0.164.0 のまま、GitHub タグは 0.166.0-alpha.2 まで進行）。公式 changelog 新着は **ChatGPT for iOS 1.2026.286**（2026-10-22）のみ。hooks / build-plugins / app-server / codex-plugin-cc はノイズのみ。

**Phase 3.5 スキルエコシステム巡回**: スキップ（前回 2026-10-26 から 7 日以内）。

**次回以降の宿題**: llms.txt に specs/ 未カバーの新ページ（`routines.md`、`auto-mode-config.md` / `auto-mode-classifier-billing.md`、`context-window.md`、`debug-your-config.md`、`deep-links.md`、`desktop-scheduled-tasks.md` 等）。claude-tag.md / claude-projects.md はプロダクト面ドキュメントのため specs/ スコープ外と判断（要スコープ判断）。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.311 追加
- `specs/claude/configuration.md` — ultrathink / Haiku 5.5 / `sshHostCommands` / 環境変数 9 件追加
- `specs/claude/hooks.md` — UserPromptSubmit タイムアウト・Esc、`defer` メカニクス
- `specs/claude/mcp.md` — MCPタスク、`requiresUserInteraction`、ツールアノテーション等
- `specs/claude/best-practices.md` — 公式全面改稿の反映（§1.4 撤回、§8 / §9 新設）
- `specs/claude/agent-teams.md` — 4 件追補
- `specs/claude/skills-and-commands.md` — 6 件追補
- `specs/claude/tools.md` — workflows 3 件追補
- `specs/codex/changelog.md` — 2026-10-28 巡回エントリ（iOS 1.2026.286）

## 2026-10-27 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: 巡回対象の全ドキュメント（changelog.md 含む）に変更なし。前回巡回（2026-10-26）の v2.1.310 から新バージョンなし。

**Codex CLI**: 安定版・SDK とも新リリースなし（安定版 0.164.0 のまま、GitHub タグも 0.165.0-alpha.1 から進行なし）。**アナウンス（2026-10-26）: GPT-6.1 Terra が ChatGPT Work / Codex に追加** — 強力な画像理解と精密な computer use を両立した高速・高効率モデル。hooks / build-plugins / app-server / codex-plugin-cc 各ページはビルド ID・スター数等のノイズのみ。

**Phase 3.5 スキルエコシステム巡回**: スキップ（前回 2026-10-26 から 7 日以内）。

### 更新ファイル

- `specs/codex/changelog.md` — 2026-10-27 巡回エントリ追加（GPT-6.1 Terra アナウンス）

## 2026-10-26 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.299〜v2.1.310（2026-10-14〜10-23）を一括反映**（10/11 以降巡回停止のため 12 バージョン）。ハーネス観点の目玉:
- **アイドルコンパクション**（200K+ トークン・約54分放置で自動 compact。`CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS` / `"idleCompaction": false`。v2.1.299〜302）
- **`/auto-mode-setup`**（auto mode に環境を学習させるガイド付きセットアップ。v2.1.304）
- **fork サブエージェントが `-p` / SDK / Desktop / VS Code でも既定有効化**＋Desktop / VS Code のサブエージェント常時バックグラウンド化（v2.1.302）
- **`claude -p` / SDK の既定 permission mode がサードパーティプロバイダ等で `default` に変更**（v2.1.302）
- **MCP allow ルール厳格化**（`mcp__a` の波及廃止。`__` 含有名は `mcp__<正規化名>__*`。agent `tools:` も同様。v2.1.299）
- **`UserPromptSubmit` フックのスキル / コマンド展開前実行**（v2.1.299）、compaction 後スキル一覧再送＋`/reload-skills` 差分化（v2.1.304）、スキルフック上限 1,024 / 16,384（v2.1.304）、prompt / agent フック最大 12 並列（v2.1.302）
- `sandbox.allowNestedUserNamespaces`（v2.1.305）、Code Review レビューレベル（v2.1.304）、`claude ultrareview` の workspace trust 必須化・`sed -i` のプレビュー廃止（v2.1.309）、Monitor ツールの Bedrock / Vertex / Foundry 対応（v2.1.310）
- **重要修正**: plan mode が PreToolUse / `tool.check` の allow した書き込みを実行、サンドボックス Bash のシェル起動ファイル外部実行、`--mcp-config` ファイルのサンドボックス内改変、`--worktree` 終了時のコミット喪失、各種 Bash 権限チェック迂回

**ドキュメント改訂**: 前回「changelog 先行」の項目が収載済みに（sub-agents `autoCompactWindow`、tools-reference `allow_large`、mcp 4,096 上限、env-vars 新変数群、settings-reference `idleCompaction` / `allowNestedUserNamespaces`）。`CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL` のみ未収載。

**Codex CLI**: **0.163.0（2026-10-15）/ 0.164.0（2026-10-23）の 2 安定版を反映**。0.163.0: ミッドターンステアリング、`/config` 検索 UI、`/keymap` リーダーキー、読み取り専用ツール並列実行、Daybreak 既定有効化、バンドル zsh 廃止。0.164.0: `/presets`、`/model` / `/permissions` インライン引数、enterprise MCP 認証、credential マスキング、画像プレビュー。**アナウンス: GPT-5.5 が 2026-10-14 に ChatGPT サインインの Codex から退役**（`gpt-6.1-sol` へ移行）。GitHub タグは 0.165.0-alpha.1 まで進行。

**Phase 3.5 スキルエコシステム巡回**: 実施（前回 2026-10-06 から 7 日超）。anthropics/skills は 183.7K stars（+3.9K）・**skills/ 配下を直接確認し 19 スキルで増減なし**（前回巡回の宿題を解消）。claude.com/plugins は Claude Code 向け 549 プラグイン・上位の顔ぶれ変化なし。skills.sh は find-skills 4.0M でトップ継続、agent-browser が 3 位に上昇、frontend-design は 13 位に後退。openai/skills 28.3K stars（deprecated 継続）、codex-plugin-cc 34.6K stars（最終 push 2026-07-08 のまま）。推薦スキルの昇格・降格なし。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.299〜v2.1.310 追加
- `specs/claude/configuration.md` — 新環境変数 8 件・`idleCompaction`・`sandbox.allowNestedUserNamespaces` 追加
- `specs/claude/hooks.md` — `UserPromptSubmit` 展開前実行・`updatedInput` 検証・実行上限 / fail-closed 化の節追加
- `specs/claude/mcp.md` — MCP 権限ルール厳格マッチングの節追加
- `specs/codex/changelog.md` — CLI 0.163.0 / 0.164.0 追加
- `kb/skills/_index.md` — last_patrol 更新・各サイト計測値更新・anthropics/skills 19 スキル確認

## 2026-10-11 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.296（2026-10-09）を反映**。ハーネス観点の目玉:
- **サブエージェント frontmatter / `--agents` に `autoCompactWindow`**（メイン会話より早い auto-compact）
- **`CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL`**（全ワークフローエージェントを 1 モデルで実行）、**`CLAUDE_CODE_OVERLOADED_RETRY_MAX_DELAY_MS`**（529 バックオフ最大遅延）
- **Read に `allow_large`**（コンテキスト残量内で既定上限超えファイルを 1 回で全読み）
- **最初からプロンプトに載る MCP ツール説明・サーバー指示の既定上限 2,048→4,096 文字**
- **gateway `managed.policies[]` に `code` キー**（Claude Desktop の Code タブにも cli 設定を適用）
- Sonnet 5.5 キャッシュ読み $0.10/Mtok に値下げ
- **重要修正**: managed PreToolUse `"continue": false` / managed `prompt` ブロックがターンを終了させない問題、無効化済み `.mcp.json` サーバーのヘッドレス起動、`BASH_ARGV0` による権限チェックすり抜け、非 UTF-8 ファイル（Shift-JIS 等）への Edit の文字破壊（拒否に変更）、Windows の 1 KB 超 PowerShell 常時プロンプト

**ドキュメント改訂**: hooks ページに `onFailure` が「Block the action when a hook fails」節として正式収載（v2.1.295 の changelog 先行が解消）、tools-reference に Read `allow_large` の「Large files」節が収載。env-vars の新 2 変数・sub-agents の `autoCompactWindow`・mcp の 4,096 上限・gateway の `code` キーは未収載（changelog 先行として注記付きで specs に反映）。

**Codex CLI**: **0.162.1 安定版（2026-10-09）を反映**。TUI の複数行非同期質問クラッシュ修正＋バックグラウンドサーバー feature 互換チェック修正のみの小規模パッチ。GitHub タグは 0.163.0-alpha.5（2026-10-10）まで進行。

**Phase 3.5 スキルエコシステム巡回**: スキップ（前回 2026-10-06 から7日未満）。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.296 追加
- `specs/claude/hooks.md` — `onFailure` の正式収載を反映（changelog 先行注記を解消）
- `specs/claude/tools.md` — Read `allow_large` 追加
- `specs/claude/configuration.md` — `CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL` / `CLAUDE_CODE_OVERLOADED_RETRY_MAX_DELAY_MS` 追加
- `specs/claude/mcp.md` — 既定上限 4,096 文字への拡大を追記
- `specs/claude/skills-and-commands.md` — サブエージェント frontmatter / `--agents` に `autoCompactWindow` 追加
- `specs/codex/changelog.md` — CLI 0.162.1 追加

## 2026-10-10 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.295（2026-10-08）を反映**。ハーネス観点の目玉:
- **command / HTTP フックに `onFailure: "block"`**: フック起動不可・タイムアウト・想定外 exit code でアクションをブロック＝ポリシーフックの fail-closed 化が可能に（従来は素通り）
- **サブエージェント `skills` プリロードが最大32スキル・各1回に**（Skill ツールがあれば残りは呼び出し可能）
- **tool search 経由の MCP ツール説明の切り詰めが 2,048→16,384 文字に拡大**
- **`CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS`**（永続リトライの 429/529 待機上限）、`forceLoginMethod: "gateway"` / `forceLoginGatewayUrl` がユーザー settings でも可、OSC 7501（Program Status Protocol）対応
- **重要修正**: `[1m]` モデルで context-1m beta 拒否アップストリーム宛が全失敗する問題、`claude -p` のテキスト出力が前ターンのレスポンスを落とす問題、スキルの `allowed-tools` / `effort` が `-p` で落ちる問題、リモート MCP の再接続（バックオフ化）、Edit の mtime 不変ファイル既読扱い、複数行 JSON async フック出力無視、Grep `-l`/`-c`/`-r` 失敗

**ドキュメント改訂**: env-vars に `CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS` 収載。hooks ページの `onFailure` は本巡回時点で未収載（changelog 先行のため specs には changelog を根拠に注記付きで反映）。

**Codex CLI**: **0.162.0 安定版（2026-10-08）を反映**。managed Git worktree 作成・一覧ツール（TUI）、Command Center タスクピン留め（`p`）、`/copy` トランスクリプトコピー＋`Ctrl+Insert`＋`tui.mouse_scroll_speed`、承認ヘッダ等の URL クリック可能化、カスタム Responses 互換プロバイダの capability オーバーライド（live web access / remote compaction）、Code Mode の opt-in ランク付き tool search。修正は `apply_patch` の CRLF 保持、`Retry-After` 尊重、Linux / Windows サンドボックス修正等。GitHub タグは 0.163.0-alpha.4（2026-10-09）まで進行。

**Phase 3.5 スキルエコシステム巡回**: スキップ（前回 2026-10-06 から7日未満）。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.295 追加
- `specs/claude/hooks.md` — 共通フィールドに `onFailure` 追加
- `specs/claude/configuration.md` — `CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS` 追加
- `specs/claude/mcp.md` — tool search 経由のツール説明上限 16,384 文字を追記
- `specs/codex/changelog.md` — CLI 0.162.0 追加

## 2026-10-09 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.293（2026-10-07）・v2.1.294（2026-10-08）を反映**。ハーネス観点の目玉:
- **Claude Haiku 5.5（`claude-haiku-5-5`）追加**: Anthropic API の既定 Haiku に。1M コンテキスト、$0.10/$0.50 per Mtok
- **`subagentStatusLine` ペイロードに `agentType`**、**mods `$.tool.register` に `isDeferred`**（`false` でスキーマを最初からプロンプト掲載）
- **重要修正**: path-scoped rules / ネスト CLAUDE.md が Bash の単一ファイル cat / head / tail / sed -n / grep 読みでロードされない問題、コンテキスト圧縮直前のアクションを圧縮後に完了扱いする問題、指示文で書いた `prompt` / `agent` フックがブロックすべきものを許す問題（v2.1.294）
- **取り消し**: auto モード拒否メッセージ変更（2.1.281）、クラウドセッションの wakeup 喪失通知（2.1.290）
- claude.ai スキル同期チェックがアイドル時約40分毎に

**ドキュメント改訂**: MCP stdio サーバーへの新リビジョン照会が既定動作として確定、WebSearch 上限の時間回復（約100回/時、`CLAUDE_CODE_WEB_SEARCH_REFILLS_PER_HOUR`）が tools-reference / env-vars に正式収載、keybindings に AbovePrompt / Pane コンテキストと `abovePrompt:*` / `pane:*` アクション群（mods の band / pane 操作）新設、skills ページに「Check your setup with `/doctor`」節新設（commands から移設・集約）、`blockReadsOutsideWorkingDirectories` / `autoMode.classifyAllShell` が managed `false` より優先される旨を settings に明文化、`CLAUDE_CODE_FORCE_TERMINAL_IMAGES` 追加。

**Codex CLI**: 新安定版なし（0.161.0 のまま。GitHub タグは 0.162.0-alpha.20 まで進行）。**アナウンス（2026-10-08）: GPT-6.1 Sol Ultrafast が Codex / ChatGPT Work に追加**（Pro $500・対象 Enterprise / Edu。Enterprise は既定オフ）。hooks / build-plugins / app-server / skills 各ページは実質的変更なし。

**Phase 3.5 スキルエコシステム巡回**: スキップ（前回 2026-10-06 から7日未満）。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.293 / v2.1.294 追加
- `specs/claude/tools.md` — WebSearch 上限の時間回復を正式反映
- `specs/claude/configuration.md` — `CLAUDE_CODE_WEB_SEARCH_REFILLS_PER_HOUR` / `CLAUDE_CODE_FORCE_TERMINAL_IMAGES`、`blockReadsOutsideWorkingDirectories` / `autoMode.classifyAllShell` の優先規則
- `specs/claude/mcp.md` — stdio プロトコル照会の既定化
- `specs/claude/skills-and-commands.md` — claude.ai スキル同期のチェック間隔（作業中10分 / アイドル40分）
- `specs/codex/changelog.md` — 2026-10-09 巡回エントリ（GPT-6.1 Sol Ultrafast）

## 2026-10-08 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.292（2026-10-06）を反映**。ハーネス観点の目玉:
- **`claude plugin install --marketplace <source>`**: マーケットプレース追加（`marketplace add` と同じポリシーチェック下）＋インストールを一括実行
- **Agent ツールに `effort` パラメータ**: 呼び出し側がサブエージェントの effort レベルを指定可能（定義 frontmatter の `effort` とは別経路）
- **mods API 拡張**: `prompt.autocomplete` イベント、`$.model.complete` のプロンプトキャッシュ対応（`cache: true` ブロック）、`agent.spawn` フックへのワークフローエージェント（run・index 付き、拒否可能）
- **権限セキュリティ修正多数**: UNC パス読み取りの PreToolUse 承認 / auto モードによるプロンプトバイパス、notebook/PDF 読み取り中の link 差し替え、managed sandbox read-deny パスのセッション中出現への追随、managed settings キャッシュ改ざんによるポリシープラグイン無効化、Windows 8.3 短縮名の rm -rf 検出漏れ
- `CLAUDE_CODE_OVERLOADED_RETRY_BASE_DELAY_MS` 追加、one-shot `claude -p` のバックグラウンドコマンド/wakeup 待機修正、`claude -p`/SDK 起動高速化

なお v2.1.292 の mods 新機能（`prompt.autocomplete` 等）は changelog 先行で、mods/reference ドキュメントには本巡回時点で未掲載（env-vars / cli-reference の新項目も同様）。

**Codex CLI**: **新安定版 CLI 0.161.0（2026-10-07）を反映**。目玉は **GPT-6.1 Sol のバンドル / Bedrock カタログ既定モデル化**、**Bedrock の multi-agent V2・Ultra reasoning 対応**、**`/mcp login <name>`**、**音声会話のデバイス選択**、**Daybreak の opt-in 制化**（`--enable cli_daybreak` / `features.cli_daybreak=true` 必須）、**`codex exec --cyber-access-program` / TS SDK `cyberAccessProgram`**。修正は filesystem escalation の制限保持付き拡張・launch permissions の再接続維持・SQLite 破損の早期検出等。同日 ChatGPT for iOS 1.2026.272（ページプレビューインライン、Codex タスクリンク、Plugins 統合エントリ）。GitHub タグは 0.162.0-alpha.18 まで進行。

**Phase 3.5 スキルエコシステム巡回**: スキップ（前回 2026-10-06 から7日未満）。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.292 追加
- `specs/claude/tools.md` — Agent ツール `effort` パラメータ
- `specs/claude/configuration.md` — `CLAUDE_CODE_OVERLOADED_RETRY_BASE_DELAY_MS`
- `specs/claude/skills-and-commands.md` — `plugin install --marketplace`、mods（`prompt.autocomplete` / `$.model.complete` キャッシュ / `agent.spawn` ワークフローエージェント）
- `specs/codex/changelog.md` — CLI 0.161.0 追加

## 2026-10-07 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: **v2.1.290（2026-10-05、大型）・v2.1.291（2026-10-06、リグレッション修正のみ）を反映**。v2.1.290 のハーネス観点の目玉:
- **mods / plugins API 拡張**: `turn.step` に `serverToolUses`、`tool.check` に `agentId`・`ceiling`、typings に `ThemeKey` / `Color`、`claude plugin validate` の gatingHooks 一覧
- **権限セキュリティ修正多数**: PreToolUse フックの入力書き換え後にルール・安全チェックが一部適用されない問題、`declare`/`export` プレフィックス変数代入の deny/ask すり抜け、read-only コマンドのワイルドカード展開・zsh 変数解釈差の自動承認廃止、heredoc パイプ・Monitor の sandbox auto-allow すり抜け、symlink 差し替え読み取り、`pyright` の read-only 扱い廃止
- **WebSearch 予算が時間回復制に**（100回/時、`CLAUDE_CODE_WEB_SEARCH_REFILLS_PER_HOUR`）、WebFetch の 100,000 字超通知＋ `offset` 続き読み
- **Claude in Chrome をプロジェクト settings からは有効化不可に**

**ドキュメント再編（重要）**: plugins 配下が大幅拡張され、**Mods 専用ドキュメント群が新設**（docs/en/plugins/mods/ 配下に overview / create / reference / interface / gallery / events / api / test / troubleshoot / admin の10ページ。plugins 本体も overview / install / security / components / dependencies / publish / org 等17ページに分割）。specs/claude/skills-and-commands.md §4.9 の Mods 節を reference.md ベースで大幅増強（イベントカタログ、API 名前空間、render sites、制限値、管理設定 `prependPlugins` / `appendPlugins` / `allowManagedModsOnly` 等）。新設ページ4本を巡回キャッシュに追加登録。

**docs 改訂の反映（9月中旬ベースライン以降の未反映分の取り込み）**: skills の `name` 衝突規則・スタック上限6・クラウドセッションでの repo 宣言プラグイン非ロード化、`/update-config`・`/plugin-authoring`・`/doctor prompt-audit` 等の新コマンド、MCP の画像ツール結果ファイル保存・ツール説明 2,048 字上限・Elicitation URL モード、Windows の Bash deny → PowerShell ツール無効化、auto mode が全プラン既定開始モードに、hooks の `suppressOriginalPrompt`・`session_title`・`PermissionRequest` 並走規則、環境変数8件（`CLAUDE_CODE_GZIP_REQUEST_BODIES` 等）、attribution 設定の拡充、オートメモリのセルフホスト既定オフ。claude-tag ページは claude.com/docs/claude-tag/ への本格ドキュメント化を検出（Claude Code specs 管轄外、kb/ 独立調査候補）。

**Codex CLI**: **新安定版 CLI 0.160.1（2026-10-05）を反映**（remote stdio MCP の `SYSTEMROOT`/`TEMP`/`TMP` 保持バックポートのみの小規模パッチ。GitHub タグは 0.162.0-alpha.16 まで進行）。ドキュメント側: hooks ページに Work Cloud 向け **managed remote MCP hooks** 節が追加（クラウドオーケストレーションでは command/prompt/agent ハンドラ・ローカル hooks 非対応）、app-server ページに認証ガイダンス（商用・ホスト型での app-server 認証不許可、Sign in with ChatGPT 推奨）、**build-plugins ページが Plugin Creator によるノーコード作成ガイドへ全面改稿**（ChatGPT Enterprise の Custom GPTs 退役・プラグイン移行を明記）。

**Phase 3.5 スキルエコシステム巡回**: スキップ（前回 2026-10-06 から7日未満）。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.290 / v2.1.291 追加
- `specs/claude/skills-and-commands.md` — Mods 節大幅増強、skills/コマンド/サブエージェント改訂反映
- `specs/claude/configuration.md` — `prependPlugins`/`appendPlugins`、attribution 拡充、環境変数8件、オートメモリ制約
- `specs/claude/hooks.md` — `suppressOriginalPrompt`、`session_title`、PermissionRequest 並走、Notification 条件
- `specs/claude/mcp.md` — 画像結果ファイル保存、説明上限、Elicitation、OAuth 制約
- `specs/claude/tools.md` — Windows deny→PowerShell、WebFetch 可用性、ultracode 緩和3点
- `specs/claude/best-practices.md` — auto mode 既定化、スキル一覧バジェット訂正、/batch ファンアウト
- `specs/codex/changelog.md` — CLI 0.160.1 追加
- `specs/codex/configuration.md` — managed remote MCP hooks 制約、build-plugins 改稿注記
- `specs/codex/mcp.md` — app-server 認証ガイダンス

## 2026-10-06 — 公式ドキュメント巡回

### 検出・更新

**Claude Code**: 新バージョンなし（changelog は v2.1.289 のまま変更なし）。ドキュメント改訂のみ検出:
- **hooks**: HIPAA 構成セッションではフック環境から Anthropic 資格情報も除去。Stop フックの8連続継続キャップの連続カウントはツール呼び出しごとにリセットされると明文化
- **MCP 出力上限の詳細化**: `anthropic/maxResultSizeChars` 非宣言ツールの成功テキスト結果は 50,000 文字超で `MAX_MCP_OUTPUT_TOKENS` に関係なくファイル保存。エラー結果（`isError: true`）は約 11,000 文字超で先頭/末尾 5,000 文字のみ保持。自動バックグラウンド化された呼び出しはタスク通知経由で結果報告
- **tools**: SendFeedback が ZDR に加え **HIPAA 構成適用組織でも非提供**。バックグラウンドサブエージェントの権限プロンプト表示中でも `Ctrl+X Ctrl+K`（全サブエージェント停止）が有効
- settings-reference / claude-tag / commands ページはノイズまたは表現変更のみで specs 更新不要

**Codex CLI**: 新安定版なし（0.160.0 のまま。GitHub タグは 0.162.0-alpha.15 までプレリリースのみ進行）。公式 changelog ページから **0.155.1（2026-09-18）エントリが削除された**（GitHub リリースには存在。0.159.3 も引き続き未掲載）。hooks / build-plugins / app-server / skills / codex-plugin-cc の各ページは実質変更なし。

**Phase 3.5 スキルエコシステム巡回**（前回 2026-09-29 から7日経過のため実施）:
- **openai/plugins が archive 解除で復活**（最終更新 2026-09-28、6.7K→7.3K stars）。figma / notion / build-ios-apps 等の Codex プラグイン実例の現役カタログとして再始動。openai/skills は deprecated 継続だが README が openai/plugins を後継案内 → 従来の「二重の行き止まり」認識は失効
- anthropics/skills: 177.4K→179.8K stars。push が 2026-10-05 に再開（差分内容は次回巡回で skills/ 配下を直接確認）
- skills.sh トレンド: find-skills 3.7M 首位継続、agent-browser 1.0M で5位に上昇、**新顔 reddit-automation**（794.9K、週間 114.3K はリーダーボード最速）→ Tier B に追加（ルーブリック6点、Reddit 規約リスク明示の条件付き）
- claude.com/plugins・codex skills docs・agentskills.io（仕様バージョン）は変化なし

### 更新ファイル

- `specs/claude/hooks.md` — HIPAA 資格情報除去、Stop フック連続カウントのリセット明文化
- `specs/claude/mcp.md` — MCP 出力上限の詳細（50,000 文字ファイル保存・エラー切り詰め・バックグラウンド化通知）、`MAX_MCP_OUTPUT_TOKENS` の既定値修正
- `specs/claude/tools.md` — SendFeedback の HIPAA 非提供、権限プロンプト中の Ctrl+X Ctrl+K
- `specs/claude/configuration.md` — `MAX_MCP_OUTPUT_TOKENS` 注記
- `specs/codex/changelog.md` — 2026-10-06 巡回エントリ（新リリースなし・0.155.1 エントリ削除の注記）
- `specs/codex/configuration.md` — openai/plugins 復活の反映（§6 注意書き）
- `kb/skills/_index.md` — last_patrol 2026-10-06、openai/plugins 復活・トレンド刷新・巡回時の注意追記
- `kb/skills/recommended.md` — reddit-automation を Tier B 追加、stars/トレンド数値更新、agent-browser の Tier A 昇格候補注記
- `kb/skills/sources.md` — openai/plugins を「高（復活）」に変更、失効ルールの修正
- `kb/update-history.md` — 本記録

**Codex クロスレビュー（gpt-6-sol）指摘の修正 3 件**: (1) `anthropic/maxResultSizeChars` の設定箇所を「ツール結果の `_meta`」→「`tools/list` 応答のツール定義エントリの `_meta`」に修正（JSON 例もツール定義形式に差し替え）、(2) reddit-automation の機能説明を「投稿・エンゲージメント自動化」→「調査と返信ドラフト作成（自動投稿はせず人が確認して投稿）」に修正、(3) _index.md の「§6 要見直し」注記を「反映済み」に更新（本巡回で specs/codex/configuration.md §6 を同時更新したため）。

## 2026-10-05 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.289（2026-10-03）**: 修正中心のリリース。ハーネス観点では (1) **plugins API に `agent.spawn`（チームメイト起動）追加・プラグインフックイベント間のエージェントID統一・`$.agent.list()` に idle / waiting 状態**、(2) **sandbox auto-allow 下で環境変数プレフィックスの展開値（`TZ="$HOME" rm -rf build` 等）や先行する素の変数代入により Bash deny / ask ルールがすり抜ける穴の修正**、(3) **symlink 経由で IDE から @メンション・変更・選択されたファイルに `Read` deny ルールが効かない問題の修正**。ほかにユーザーインストールのプラグインが組織管理 MCP サーバーのサインインツール説明を書き換えられた穴の修正、アップグレード直後の初回セッションの mods 未ロード修正、mods / プラグイン UI の安定性修正多数。

**ドキュメント突合（サブエージェント2体による specs/ 全面照合）で検出した矛盾・誤記の修正**:
- `CLAUDE_CODE_AUTO_BACKGROUND_WORKER_CHECKIN_SECONDS` は **v2.1.283 で削除済み** → `CLAUDE_CODE_WORKER_CHECKIN_SCHEDULE`（カンマ区切り複数値）に置換
- `CLAUDE_CODE_GLOB_RESPECT_GITIGNORE` は公式に存在しない誤記 → 正しくは `CLAUDE_CODE_GLOB_NO_IGNORE` / `CLAUDE_CODE_GLOB_HIDDEN`
- diff パネルの要件バージョン: v2.1.260 → **v2.1.287**（公式が引き上げ）
- cross-session messaging の `@` メンション: 「新ターン開始時は受信側ファイルが添付される」→ **一切添付されない**に公式が改訂
- `Setup` フックの発火条件: 「セッション開始時」→ **`--init-only` 起動または `-p` での `--init` / `--maintenance` 時のみ**

**ドキュメント突合で検出した未反映仕様の追記**: admin-required sandbox とロック規則（v2.1.285）、managed 設定不正値の fail-closed 規則（v2.1.282/283）、`wslInheritsWindowsSettings` の Windows ポリシーチェーン仕様（v2.1.282）、新環境変数4件（`DISABLE_AUTH_REFRESH_LOCK` / `TRANSCRIPT_LOCAL_GC` / `DISABLE_INLINE_SHELL_RM_PROMPT` / `BRIDGE_SESSION_ID`）、スキルコンテンツのライフサイクル（コンパクション後は各スキル先頭 5,000 トークン・合計 25,000 トークン予算）、注入コマンドの実行・失敗規則、`verify` / `simplify` スキルのコミット前チェック自動指示（v2.1.286）、サブエージェント出力の指示形パターンスキャン（v2.1.210）、hooks の `classifierContext`（v2.1.236）・`PermissionDenied` の `retry`・`if` の Bash マッチング規則。

**積み残し（別途専用更新を推奨）**: `specs/claude/best-practices.md` が 2026-03-23 から未更新で半年分の乖離（`/goal` 条件・`Stop` フックゲート・`/batch`・auto mode 既定化・敵対的レビュー工程等）→ **全面改訂相当**。ほかに model-config の Surface coverage 表、keybindings 仕様の受け皿新設、Monitor WebSocket 詳細、sub-agents のロード失敗条件・ヘルパーエージェント、skills の `skillOverrides` エイリアス適用・`.trash/` 復元、cloud-environments の Setup scripts / Resource limits、`sandbox.*` キー網羅、cross-session の Windows 名前付きパイプ・`notify_when_idle` 12時間制限。

**Codex CLI**: 新安定版なし（0.160.0 のまま。0.162.0-alpha.13 まで進行）。公式 changelog の October セクションは 0.160.0 のみで既報。llms.txt の変更は whats-new 週次ページ追加によるもので新規ドキュメントなし。

**Phase 3.5 スキルエコシステム巡回**: 前回 2026-09-29 から7日未満のためスキップ。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.289 エントリ追加
- `specs/claude/configuration.md` — 環境変数の置換・追加、admin-required sandbox、fail-closed 規則、`wslInheritsWindowsSettings`
- `specs/claude/tools.md` — Glob 環境変数の誤記修正
- `specs/claude/agent-teams.md` — `@` メンション添付仕様の修正
- `specs/claude/hooks.md` — `Setup` 発火条件修正、`PermissionDenied` retry、`if` 規則、`classifierContext`
- `specs/claude/skills-and-commands.md` — diff パネル版数修正、スキルライフサイクル・注入コマンド・コミット前チェック・サブエージェント出力スキャンの節追加
- `kb/update-history.md` — 本記録

## 2026-10-04 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.288（2026-10-02）**: ハーネス観点の目玉は (1) **バックグラウンドコマンドの時間制限が無人セッション（`-p` / SDK / CI / クラウド）限定に**（ローカルの端末 / デスクトップ / VS Code は無制限。v2.1.285 導入の制限の適用範囲変更）、(2) **`/autocompact` のモデル別保存**（`modelSettings.<model>.autoCompactWindow`。トップレベルキーより優先）、(3) **`UserPromptSubmit` フックがユーザー入力以外でも発火と明文化**（スケジュールタスク / `/loop`、バックグラウンドサブエージェントの報告、クロスセッションメッセージ）。ほかに `/code-review --max-findings`、agents ビュー Ctrl+F 検索・Alt+↑/↓、Ctrl+C 消去プロンプトの Up 復元、`claude purge` リネーム、`CLAUDE_CODE_DISABLE_STRUCTURED_OUTPUTS` / `CLAUDE_CODE_NONSTREAMING_TIMEOUT_RETRIES`、keybindings の `Pane` / `PaneField` コンテキスト、mods `$.ui.selection()`。セキュリティ修正: `bash -c` 内の危険 `rm` 無プロンプト実行の穴、PreToolUse / PermissionRequest フックのマッチ失敗時スキップ（→ブロック化）。挙動修正: path-scoped rules / ネスト CLAUDE.md が Write / Edit でもロード。

**ドキュメント改訂**: MCP stdio への 2026-07-28 プロトコル照会の既定ロールアウト（v2.1.285+）、AskUserQuestion タイマーがバックグラウンド / screen reader / Remote Control では開始されない、agent-teams のチームメイト参照スコープに plugin 追加＋`disallowedTools` / `effort` 適用、`availableModels` のピッカー行追加のプロバイダ別規則、cross-session messaging の VS Code / デスクトップでのダイアログ非表示、claude-tag のグループ DM 課金（組織 usage balance）。

**Codex CLI**: 新安定版なし（0.160.0 のまま。0.162.0-alpha.10 まで進行）。公式 changelog ページも実質変更なし。

**Phase 3.5 スキルエコシステム巡回**: 前回 2026-09-29 から7日未満のためスキップ。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.288 エントリ追加
- `specs/claude/hooks.md` — UserPromptSubmit の自己起動ターン発火を明記
- `specs/claude/mcp.md` — stdio 2026-07-28 照会の既定ロールアウト・チャネルサーバー非登録の注意
- `specs/claude/tools.md` — バックグラウンド時間制限の無人セッション限定化、AskUserQuestion タイマー非開始条件
- `specs/claude/configuration.md` — `modelSettings.autoCompactWindow`、`autoCompactWindow` の優先関係更新、新環境変数2件
- `specs/claude/agent-teams.md` — チームメイト参照スコープに plugin、`disallowedTools` / `effort` 適用
- `specs/claude/skills-and-commands.md` — `/code-review --max-findings`
- `kb/update-history.md` — 本記録

## 2026-10-03 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.287（2026-10-01）**: ハーネス観点の目玉は (1) **Claude Mods 正式リリース**（既定有効。組み込み mod **You should know** 追加 — サイドエージェントが会話を監視し見落としをフラグ、`/plugin enable cc-plugin-you-should-know@builtin`。`/diff` も組み込み mod `cc-plugin-diff` 実装に）、(2) **Opus 4.7+ / Fable の 1M コンテキスト既定化が Bedrock / Vertex / Foundry / Claude apps gateway に拡大**（`CLAUDE_CODE_DISABLE_1M_CONTEXT=1` で 200K 維持）、(3) **MCP サーバー設定 `alwaysLoad: false` が全ツールを tool search 背後にディファード**。ほかに agents ビューの `n:<text>` フィルタ、OTel `user_prompt` の `prompt_text`、MCP URL プロンプト（2025-11-25 プロトコル）、self-hosted runner の組み込み `gh api`、保護ファイルへのシェル書き込み・symlink 経由書き込みの承認強化、フラグ後モデル切替の effort 維持、Sonnet 5.5 → Opus 4.7/4.8 アドバイザー対応等。

**ドキュメント改訂**: Mods に **Interface gallery** ページ新設（計約10ページに）、**sandboxing.md 大幅再編**（restricts 表 / sandbox 外で動くもの / 動作確認手順 / excludedCommands 詳説 / strict sandbox mode 節。実質は既報機能の再構成）、skills の `allowManagedPermissionRulesOnly` による `allowed-tools` 無視詳説（v2.1.282+）、advisor ペアリング表のランキング方式再編、model-config「Effort level after a fallback」節、sub-agents の Fable メイン時 Explore モデル規則、mcp の resume 直後ツール呼び出し10秒保留、cli-reference の `--append-system-prompt` ＋ `-file` 併用（v2.1.283+）・`claude auth status` の `authMethod`。

**Codex CLI 0.160.0 安定版（2026-10-01）**: Guardian レビューの opt-in 拡張（過去ユーザー指示取得・ハンドオフコンテキスト）、プロジェクト外セッションの workspace 既定起動＋resume 時の権限復元、agent command center「Show more」、Windows サンドボックス修正群、SQLite ストール防止、プラグインロード高速化。公式 changelog ページにも掲載。GitHub リリースタグは 0.162.0-alpha.7（2026-10-02）まで進行。

**Phase 3.5 スキルエコシステム巡回**: 前回 2026-09-29 から7日未満のためスキップ。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.287 エントリ追加
- `specs/claude/configuration.md` — advisorModel のペアリング更新（Sonnet 5.5 → Opus 4.7/4.8、ランキング方式）
- `specs/claude/mcp.md` — `alwaysLoad: false` の全ツールディファード、resume 直後の10秒保留
- `specs/claude/skills-and-commands.md` — 4.9 Mods に正式リリース・You should know・gallery ページを追記
- `specs/codex/changelog.md` — 0.160.0 エントリ追加
- `kb/update-history.md` — 本記録

## 2026-10-02 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.286（2026-09-30）**: ハーネス観点の目玉は (1) **`verify` スキルのコミット前実行ガイダンス**（project / user スキルに `verify` という名前のスキルがあるとコミット直前に実行するよう Claude に指示。docs / tests のみのコミットは除外）、(2) **`--bare` の挙動強化**（名指しした MCP のみ接続・system reminders なし・バックグラウンドタスクなし・タイムアウトで停止）、(3) **プラグインインストールのサプライチェーン対策**（git リポジトリ / フォルダの npm ソース拒否、依存はレジストリのみ）。ほかにモデル拒否時の同ティア旧モデル1回リトライ、権限プロンプトのスタック数表示、`/hooks` のイベント別グループ化、シークレットリダクションの穴修正多数、VSCode ブックマーク等。

**Mods ドキュメント新設（最大の検出事項）**: `/docs/en/plugins/mods/` 配下に約9ページが新設。プラグイン内の JavaScript / TypeScript 関数フック（hooks module）を Claude Code プロセス内で実行し、イベントの observe / rewrite / answer、ペイン等の UI 描画、独自 `/command`、モデル呼び出しまで可能。**v2.1.287 以降で既定有効**。`/diff` / AGENTS.md ロード等は組み込み mod としてソース公開。managed `appendPlugins` / `prependPlugins` で組織 mod 配置。Codex に相当機能なし（mapping/ では変換不可扱い）。

**その他ドキュメント改訂**: `/claude-api` に `preserved-thinking-migration` サブコマンド、バンドルスキル `/artifact-capabilities` / `/artifact-diagramming` / `/claude-in-chrome` の一覧収載、env-vars 2件追加＋boolean 変数の `yes`/`on`/`no`/`off` 受理、バックグラウンド時間制限の詳細節化（`BASH_DEFAULT_TIMEOUT_MS` / `BASH_MAX_TIMEOUT_MS` による引き上げ）、MCP OAuth トークンエンドポイントの HTTPS 限定、クラウド環境の env 再読込仕様、gateway on AWS の Cost attribution 節、managed settings 読み取り失敗時の挙動差、`allowedProviders` 不正値の空 allowlist 強制。

**Codex CLI 0.159.3 安定版（2026-09-30）**: ChatGPT サインインセッションへのアカウントセキュリティ設定リマインダー追加のみの小規模リリース（公式 changelog ページ未掲載、GitHub リリースのみ）。GitHub リリースタグは 0.161.0-alpha.13（2026-10-01）まで進行。

**Phase 3.5 スキルエコシステム巡回**: 前回 2026-09-29 から7日未満のためスキップ。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.286 エントリ追加
- `specs/claude/skills-and-commands.md` — 4.9 Mods セクション新設、バンドルスキル一覧更新（`/claude-api` サブコマンド・artifact 系・claude-in-chrome）
- `specs/claude/hooks.md` — 概要に mod（関数フック）と settings hook の用語整理を追記
- `specs/claude/tools.md` — バックグラウンド時間制限の詳細（起算点・引き上げ方法）を追記
- `specs/claude/configuration.md` — env vars 2件追加、boolean 変数の受理値明文化
- `specs/codex/changelog.md` — CLI 0.159.3 エントリ追加

## 2026-10-01 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.285（2026-09-29）**: ハーネス観点の目玉は (1) **`allowedProviders` managed 設定**（使用可能 API プロバイダの制限）、(2) **バックグラウンド Bash / PowerShell の時間制限導入**（`run_in_background` でも `timeout`（既定30分・最大2時間）で停止し Claude に通知）、(3) **`claude -p` / Python Agent SDK のサードパーティプロバイダ・テレメトリ無効環境での auto モード開始拡大**。ほかに `CLAUDE_CODE_DISABLE_WEB_FETCH` / `CLAUDE_CODE_NONSTREAMING_TIMEOUT_RETRIES` 環境変数、`claude --desktop`、`claude plugin configure`（`--values-stdin`）、`plugin install --config` の `<server>.<key>=<value>` 形式、カスタム `ANTHROPIC_BASE_URL` 配下の 1M コンテキスト使用、MCP サーバー名 `widgets` のクラウド予約、fork サブエージェントの permission mode 継承、project 設定による managed サンドボックス緩和の禁止、`disableWorkflows` 下でも Code Review / ultrareview 実行、Bedrock / Vertex の既定モデル除去時の同ティアフォールバックなど。

**Codex CLI 0.159.1 / 0.159.2 安定版（ともに 2026-09-29）**: 0.159.1 は **GPT-6.1 Sol をバンドルカタログ・Amazon Bedrock Mantle / Runtime カタログの既定モデルに設定**。0.159.2 は Windows のコンソールウィンドウ点滅抑止のみ。公式 changelog にも GPT-6.1 Sol のエントリ（`gpt-6.1-sol`、Astra に近い性能を低コストで）が掲載。GitHub リリースタグは 0.161.0-alpha.4（2026-09-30）まで進行。

**Phase 3.5 スキルエコシステム巡回**: 前回 2026-09-29 から7日未満のためスキップ。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.285 エントリ追加
- `specs/claude/configuration.md` — `allowedProviders` managed 設定、`CLAUDE_CODE_DISABLE_WEB_FETCH` / `CLAUDE_CODE_NONSTREAMING_TIMEOUT_RETRIES` 環境変数を追加
- `specs/claude/tools.md` — バックグラウンドコマンドの時間制限（v2.1.285）を追記
- `specs/claude/skills-and-commands.md` — `claude plugin configure` / `plugin install --config` の `<server>.<key>=<value>` 形式を追加
- `specs/codex/changelog.md` — CLI 0.159.1 / 0.159.2 エントリ追加

## 2026-09-30 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.284 の公式 changelog 掲載を確認し、前日の npm ベース記載に正式内容を補完。** ハーネス観点の追加トピックは3点: (1) **ultracode の独立トグル化**（`xhigh` 強制廃止・任意 effort レベルで維持・`/effort ultracode [on|off]`・スライダ Tab トグル・`effortSlider:*` キーバインド3種追加・effort キャップによる無効化廃止）、(2) **対話ターミナル / VSCode の permission mode 未設定時 auto モード開始が全プラン・全プロバイダに拡大**、(3) **`/mcp reconnect all`**。ほかに「Yes, but ask again next time」、`/rate-limit-options`、gateway spend limit ドル表示、prompt/agent フック既定モデルの変更（Haiku→バックグラウンド機能用モデル）、`permissionDecisionReason` の `"allow"` デバッグログ化、auto-memory の不可視文字無害化、rules 外部 symlink 承認修正など。ドキュメント改訂でグローバル設定キー5つ（`claudeInChromeDefaultEnabled` / `copyFullResponse` / `defaultToAgentsView` / `leftArrowOpensAgents` / `prStatusFooterEnabled`）、`/slides` コマンド、Anthropic 提供コネクタ（claude.ai Claude Docs）、Enterprise の `/model` アカウント記録（v2.1.280+）、WorktreeRemove クリーンアップ責務、managed-settings の「present admin documents」概念、Claude Tag セッションの server-managed settings 非受領を収載。

**Codex CLI 0.159.0 安定版（2026-09-29）**: opt-in `instant_interrupt`（応答中の即時ステアリング）、新ウェルカム画面＋ヒント表示、warnings viewer 改善、プラン判断中のトランスクリプトスクロール、Mermaid flowchart 対応拡大、app-server 履歴ページネーション。**`tui.prompt_suggestions` 設定とバンドル `plugin-creator` スキルを削除**。`.aws` ディレクトリの既定保護、Windows コンソールウィンドウ抑止、macOS TLS 修正など。**同日アナウンス: GPT-6.1 Sol（`gpt-6.1-sol`）が Codex / ChatGPT Work に追加**（Astra に近い性能を低コストで）。GPT-5.5 退役の移行ガイダンスも「利用可能な代替を選択」に変更。

**Phase 3.5 スキルエコシステム巡回**: 前回 2026-09-29 から7日未満のためスキップ。

- `specs/claude/changelog.md` — v2.1.284 エントリに公式 changelog 掲載内容を追記
- `specs/claude/configuration.md` — `ultracode` キー新設（独立トグル化）、`maxEffortLevel` の ultracode 関係更新、グローバル設定キー5つ追加
- `specs/claude/skills-and-commands.md` — `/effort` 新構文、`/model` ピッカーの ultracode 位置廃止、`/slides` 追加、`${CLAUDE_EFFORT}` 注記、EffortSlider キーバインド3種
- `specs/claude/hooks.md` — prompt/agent ハンドラ既定モデル、`permissionDecisionReason` 扱い、WorktreeRemove クリーンアップ責務
- `specs/claude/mcp.md` — Anthropic 提供コネクタ（claude.ai Claude Docs）、`/mcp reconnect all`、ディスカバリキャッシュのエントリ破棄条件
- `specs/codex/changelog.md` — CLI 0.159.0 エントリ追加＋GPT-6.1 Sol アナウンス

### 変更なし・ノイズ判定

- code.claude.com の全 .md ページで Markdown テーブル整形（パディング除去）による全面ハッシュ変化が発生。空白正規化で実質 diff を抽出して対応（agent-teams / goal / sub-agents / claude-projects / interactive-mode / tools-reference は実質変更なし）
- learn.chatgpt.com 系ページの diff はビルドハッシュ・検索プロバイダ切替（algolia 追加）等のサイト実装変更が主
- managed-settings / settings-reference の細部（fail-closed 一般化・present admin documents）は changelog エントリ内の要約に留め、詳細は必要時に公式参照

## 2026-09-29 — 公式ドキュメント巡回＋スキルエコシステム巡回

### 検出・更新

**Claude Code v2.1.284（2026-09-28 npm 公開、公式 changelog 未掲載）: Claude Sonnet 5.5（`claude-sonnet-5-5`）対応が最大トピック。** Anthropic API で `sonnet` エイリアスが Sonnet 5 → Sonnet 5.5 に（AWS/Bedrock/Vertex は従来どおり）。ネイティブ 1M・thinking 常時オン・effort 既定 `medium`・安全クラシファイア付き（cyber→Sonnet 5 フォールバック、bio→拒否）。`VERTEX_REGION_CLAUDE_5_5_SONNET` 追加。あわせて公式ドキュメント改訂多数: effort レベル表のユースケース記述化、Bash タイムアウトの自動バックグラウンド移行、vim `d0`/`c0`/`y0`（v2.1.281）、advisor「Unavailable」状態、`modelPicker.options.behavesAs`（v2.1.257）、`--agents` の headless JSON ファイルパス・空 prompt 明文化、`CLAUDE_CODE_DISABLE_DANGEROUS_RM_TIMEOUT` / `CLAUDE_CODE_DISABLE_POWERSHELL_CMD_RM_DENY`（v2.1.283）、managed `sandbox` のフィールド単位バリデーション詳説、CLAUDE.md のネットワークパス symlink 不追従・長さ警告、`/doctor prompt-audit` の memory.md 解説。

**Codex CLI 0.158.0 安定版（2026-09-28）**: フルスクリーン TUI の copy-on-select / 右クリックペースト設定、`codex mcp add --oauth-client-secret`、exec-server WebSocket ベアラートークン認証、画像生成の透過背景指定、昇格権限コマンドの terminal input approval デフォルト有効化。GitHub タグは 0.159.0-alpha.13 まで進行。

**Phase 3.5 スキルエコシステム巡回（前回 2026-09-22 から7日経過のため実施）**: 実質変化なし。anthropics/skills は claude-api スキルのリンク修正コミットのみ（Stars 178.2k→178.8k）、openai/skills は新規コミットなし（27.8k）、claude.com/plugins・agentskills.io・skills.sh・Codex Skills Docs はテキストレベル変更なし。recommended.md の変更なし、`_index.md` の last_patrol のみ更新。

- `specs/claude/changelog.md` — v2.1.284 エントリ追加
- `specs/claude/configuration.md` — Sonnet 5.5（エイリアス解決・effort 既定 medium）、`VERTEX_REGION_CLAUDE_5_5_SONNET`、`modelPicker.options.behavesAs`、advisor の Sonnet 5.5 ペア・Unavailable 状態
- `specs/codex/changelog.md` — CLI 0.158.0 エントリ追加
- `kb/skills/_index.md` — last_patrol を 2026-09-29 に更新

### 変更なし・ノイズ判定

- code.claude.com/docs/en/changelog.md・llms.txt は不変（v2.1.284 は公式 changelog 未掲載。次回巡回で公式記載を確認して差分があれば補完する）
- claude-tag.md の差分は Cloudflare チャレンジページ（フェッチ失敗）によるもので実質変更なし
- hooks.md・agent-sdk/troubleshooting.md の差分は glossary リンク追加・文分割のみ
- claude-apps-gateway-on-aws.md の差分は `readiness_grace_seconds`（v2.1.282 反映済み）の説明追記のみ
- learn.chatgpt.com（hooks / build-plugins / app-server）・developers.openai.com/codex/skills はテキストレベル変更なし

## 2026-09-28 — 公式ドキュメント巡回

### 検出・更新

**新バージョンリリースなし（Claude Code changelog / llms.txt は前回から不変、Codex CLI は 0.157.1 が最新安定版のまま。0.159.0-alpha 系が進行中）。実質的な仕様変更は hooks リファレンスの `mcp_tool` フック改訂のみ: 従来の「サーバーは接続済みでなければならない」制約が「接続中のサーバーを待つ」動作に変更された。ブロック可能イベント（PreToolUse / Stop 等）では `MCP_TIMEOUT` かつフック自身の `timeout` の範囲内で接続を待ち、観測系イベント（Notification / SessionEnd 等）では待たない。`cached` ステータスのサーバーは呼び出し時点で接続される。OAuth フローを開始しない点は従来どおり。Phase 3.5 スキルエコシステム巡回は 2026-09-22 実施済みのためスキップ（7日ルール）。**

- `specs/claude/hooks.md` — mcp_tool ハンドラに「結果の読み取り」「サーバー接続待機」の項を追加

### 変更なし・ノイズ判定

- hooks.md のその他の差分は既存仕様の再編集（`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` は specs 反映済み、scratchpad_dir のリンク追加、deferred セッションの plan mode 復帰注記の文言調整）
- developers.openai.com/codex/changelog の差分は 0.157.1（反映済み）の掲出とページ末尾の旧エントリのスクロールアウトのみ
- api.github.com/repos/openai/codex/releases は 0.159.0-alpha.1〜9 の追加のみ（alpha はスキップ対象）
- docs/en/commands は空白のみの差分、learn.chatgpt.com 各ページはテキストレベルで差分なし
- github.com/openai/codex-plugin-cc は Star / Watcher 数の動的差分のみ
- claude-tag.md は Cloudflare チャレンジで取得不可（キャッシュのハッシュを維持。次回巡回で再試行）

## 2026-09-27 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.283（2026-09-25）と Codex CLI 0.157.1 安定版（2026-09-26）を反映。Claude 側の目玉は `availableModelsMatch` / `deniedModels` managed 設定（モデル許可リストの exact マッチ化と個別モデルブロック）、`/doctor prompt-audit`（CLAUDE.md・スキル・エージェント・コマンドの旧モデル向けプロンプトパターン監査。ハーネス保守に直結）、2.1.282 の `claude-ai` 名前空間予約のリバート（`anthropic-skills:` の保護は維持、deny ルールは拡張）、サードパーティプロバイダ / テレメトリ無効の対話セッションの auto モード既定化。Codex 側は 0.157.1 が Chores のみのパッチ（実質変更なし）。Phase 3.5 スキルエコシステム巡回は 2026-09-22 実施済みのためスキップ（7日ルール）。**

- `specs/claude/changelog.md` — v2.1.283 セクション追加、最終更新行書き換え
- `specs/claude/configuration.md` — `availableModelsMatch` / `deniedModels` の行を managed キー表に追加
- `specs/claude/skills-and-commands.md` — 名前空間保護の注記を更新（`claude-ai:` リバート・deny ルール拡張を反映）
- `specs/codex/changelog.md` — CLI 0.157.1 セクション追加、最終更新行書き換え

### 変更なし・ノイズ判定

- Claude docs の大半のページ（33 URL）でハッシュ変化を検出したが、changelog 由来の実質変更（settings-reference の新 managed キー、model-config の Block specific models 節）以外は動的ノイズ・軽微改訂と判定
- Codex（learn.chatgpt.com）docs は 0.157.1 エントリ追加のみ

## 2026-09-26 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.282（2026-09-24）と Codex CLI 0.157.0 安定版（2026-09-25）を反映。Claude 側の目玉は project / local 設定の `env` からの OpenTelemetry エクスポート系変数の無視化（テレメトリのリポジトリ統制排除。無視分は起動時通知・`/status`・`claude doctor` に表示）、`anthropic-skills:` / `claude-ai:` 名前空間の保護（同期スキルなりすまし防止）、`maxProseWidth`、`allowClaudeInChromeWithManagedMcp`、managed 設定の堅牢化修正多数。あわせてプラグインドキュメントの大再編（単一ページ群→ `/docs/en/plugins/` 以下の約20ページ）を検出し、specs 内の旧 URL 参照（discover-plugins 等）を更新。Codex 側は GPT-6 Sol / Luna の CLI 正式対応（Bedrock サポート付き）、フルスクリーントランスクリプト既定化、バックグラウンドサーバー自動起動、`f` フォークショートカット、`/import` 拡大。Phase 3.5 スキルエコシステム巡回は 2026-09-22 実施済みのためスキップ（7日ルール）。**

- `specs/claude/changelog.md` — v2.1.282 セクション追加、最終更新行書き換え
- `specs/claude/configuration.md` — `env`（テレメトリ変数無視）・`maxProseWidth`・`allowClaudeInChromeWithManagedMcp`・`strictKnownMarketplaces` / `blockedMarketplaces`（親設定の扱い）・`sandbox.excludedCommands`（厳格サンドボックス下の project / local 無視）を更新
- `specs/claude/skills-and-commands.md` — 名前空間保護の注記追加、プラグインドキュメント再編に伴う URL 更新
- `specs/codex/changelog.md` — CLI 0.157.0 セクション追加、最終更新行書き換え

### 変更なし・ノイズ判定

- code.claude.com の多数ページ（hooks / skills / mcp / sub-agents / commands / settings-reference 等）の差分は大半がプラグインドキュメント再編に伴うリンク張り替えとテーブル再フォーマット（実質的な仕様変更は上記に集約）
- env-vars.md の745行差分はテーブル列幅の再フォーマットのみ（変数の追加・削除なし）
- GitHub リポジトリページ（anthropics/skills 等）は Star 数等の動的差分のみ
- claude-tag.md は 403 で取得不可（一時的な可能性。次回巡回で再試行）

## 2026-09-25 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.281（2026-09-23）リリースを反映。ハーネス観点の最大の目玉は AGENTS.md 直接読み込みのフィーチャーフラグ依存解消（Bedrock / Vertex / Foundry・テレメトリ無効環境でも利用可に。mapping/ の変換要否判断に影響）。ほかに settings.json の `"attribution": false`（旧バージョン CLI はこのキーを含むファイルをスキップするため共有ファイルは要注意）、コマンド置換のみを対象とする再帰 rm の auto / skip-permissions 下での確認要求、`--setting-sources` の派生セッション引き継ぎ、`claude plugin validate` の MCP 検査、apps gateway の Bedrock `assume_role` / `guardrail`、resume / プロキシまわりの大量の信頼性修正。あわせてドキュメント改訂で、クラウドセッションの research preview 表記撤廃（Pro / Max / Team 正式提供）、次プロンプト提案のコスト明記、claude.ai 管理コンソールのマーケットプレース制限が claude.ai 上の追加にも適用されることを検出。Codex CLI 側は新安定版なし（0.156.1 のまま。0.158.0-alpha 系が進行中）。Phase 3.5 スキルエコシステム巡回は 2026-09-22 実施済みのためスキップ（7日ルール）。**

- `specs/claude/changelog.md` — v2.1.281 セクション追加、最終更新行書き換え
- `specs/claude/configuration.md` — §1.7 AGENTS.md の利用不可環境を更新（v2.1.281 で Bedrock / Vertex / Foundry・テレメトリ無効環境の制約解消）
- `mapping/shared-concepts.md` / `mapping/codex-to-claude.md` — AGENTS.md 単一運用の適用範囲拡大を反映（Bedrock 系注記の更新）

### 変更なし・ノイズ判定

- Codex changelog / learn.chatgpt.com の hooks / build-plugins / app-server（テキスト同一。マークアップの動的差分のみ）
- openai/codex-plugin-cc（Issue 数の増減のみ）、/docs/en/commands・GitHub 系ページ（動的 HTML ノイズ）
- settings-reference.md / managed-settings.md の差分は claude.ai 側適用の明文化のみで specs 本文は changelog 記載で対応

## 2026-09-24 — 公式ドキュメント巡回

### 検出・更新

**Codex CLI 0.156.0 安定版（2026-09-22）/ 0.156.1（2026-09-23）リリースを反映（昨日の巡回時点では「新リリースなし」と判定していたが安定版タグを見落としていたため訂正）。0.156.0 の目玉は `/tui` フルスクリーンUI（transcript 検索・マウス選択・右クリックコピー）、音声会話デフォルト有効（F8 トグル・`/voice settings`）、`/usage` アナリティクスダッシュボード、worktree サポートのデフォルト有効化＋agent command center からの worktree セッション作成、`/daemon` / `--no-daemon`、新テーマ6種＋Mermaid/数式レンダリング。0.156.1 は GPT-6 Sol / Luna のモデルピッカー追加。Claude Code 側は新バージョンなし（v2.1.280 のまま）だが、ドキュメント改訂を検出: `CLAUDE_CODE_PLUGIN_DIRS` 環境変数新設、コミュニティマーケットプレース（`claude-plugins-community`）、スキル frontmatter の追加フィールド（`when_to_use` / `arguments` / `metadata` 等）、プラグイン同梱 settings.json、WebSocket MCP サーバーの追加手順明文化。Phase 3.5 スキルエコシステム巡回は 2026-09-22 実施済みのためスキップ（7日ルール）。**

- `specs/codex/changelog.md` — CLI 0.156.0 / 0.156.1 セクション追加、最終更新行書き換え、2026-09-23 巡回メモに訂正注記
- `specs/codex/commands.md` — `/tui` / `/voice settings` / `/daemon` 追加、`/usage` 拡張、`--no-daemon` フラグ、`codex agents` のステータスフィルタ・worktree セッション作成、`/personality` 非推奨明文化
- `specs/codex/configuration.md` — worktree デフォルト有効化（外側 worktree 運用方針は要再検証と注記）、`personality` 非推奨
- `specs/claude/configuration.md` — `CLAUDE_CODE_PLUGIN_DIRS` 追加、`TASK_MAX_OUTPUT_LENGTH` の no-op 化、`outputStyle` 拡充（`force-for-plugin` 等）、`skillOverrides` の広告一覧非表示
- `specs/claude/skills-and-commands.md` — スキル frontmatter 5 フィールド追加、変数展開表拡充、コミュニティマーケットプレース節・プラグイン同梱 settings.json 節新設、skill-creator eval 追記
- `specs/claude/mcp.md` — WebSocket サーバー追加手順（`.mcp.json` / `add-json` のみ）、動的ツール更新のリフレッシュ失敗時挙動・通知ストリーム再オープン制限

### 変更なし・ノイズ判定

- Claude Code changelog（新バージョンなし）、llms.txt（新規ページなし）、/docs/en/commands（HTML ビルドノイズ）
- learn.chatgpt.com の hooks / build-plugins / app-server（specs 既存記述と一致）、openai/codex-plugin-cc（コード変更なし）

## 2026-09-23 — 公式ドキュメント巡回

### 検出・更新

**両陣営でモデルリリースの大きな一日。Claude Code は v2.1.280（2026-09-22）リリース: Claude Opus 5.5（`claude-opus-5-5`）追加が最大の目玉で、`opus` / `default` の解決先が Opus 5.5 に（1M コンテキスト、$4/$20 per Mtok、キャッシュ読み $0.20/Mtok、thinking 常時オン）。Pro / Team Standard の既定も Sonnet → Opus に統一。per-model effort への移行完了（旧トップレベル `effortLevel`（user 設定）は Opus 5.5 以降の新モデルに非適用）。ほかに PermissionRequest の agent フック非対応明文化、バックグラウンドサブエージェントの LSP 解禁、symlink 書き込み権限判定修正、ダイアログ y/n キー廃止、クラウドセッションのリポジトリ宣言プラグイン非ロード化。Codex 側は安定版 0.155.1 のまま（プレリリースは 0.157.0-alpha.9 まで進行）だが、changelog に GPT-6 Sol / GPT-6 Luna 発表（2026-09-22）: GPT-5.6 世代の後継で Sol はコーディング・エージェント向け、Luna は大量処理向け、単価は前世代より低い。Phase 3.5 スキルエコシステム巡回は 2026-09-22 実施済みのためスキップ（7日ルール）。**

- `specs/claude/changelog.md` — v2.1.280 セクション追加（Opus 5.5、既定モデル統一、effort per-model 移行完了、ドキュメント改訂まとめ）
- `specs/claude/configuration.md` — 既定モデル表更新（全プラン Opus 5.5）、`effortLevel` の新モデル非適用、`modelSettings` 例、`fastMode` 対応モデル、advisor ペアリング表、`CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH` / `VERTEX_REGION_CLAUDE_5_5_OPUS` 追加
- `specs/claude/hooks.md` — UserPromptSubmit の `pasted_content` 展開、PermissionRequest の agent フック非対応、SubagentStop の内部エージェント発火と空 `agent_type` の matcher 挙動
- `specs/claude/tools.md` — TaskOutput 削除（v2.1.277）反映、バックグラウンドサブエージェントの LSP 解禁（v2.1.280）
- `specs/claude/skills-and-commands.md` — 同期スキルのダウンロード専用性、worktree 内スキル探索、frontmatter 寛容パース
- `specs/codex/changelog.md` — 2026-09-23 巡回注記（GPT-6 Sol / Luna 発表、alpha.9 まで進行）
- `specs/codex/configuration.md` — `model` 行に gpt-6-sol / gpt-6-luna 追記

## 2026-09-22 — 公式ドキュメント巡回

### 検出・更新

**Claude Code・Codex CLI とも新バージョンなしの静かな一日。Claude Code は v2.1.278 のまま（changelog 最新エントリに変化なし、llms.txt も変更なし。docs .md 群のハッシュ差分は動的再生成由来と判断——env-vars / settings-reference の内容は specs 反映済みを確認）。Codex は安定版 0.155.1 のまま、プレリリースが 0.156.0-alpha.16（2026-09-21）まで進行。Phase 3.5 スキルエコシステム巡回を実施（前回 2026-09-15 から7日経過）: anthropics/skills は 177.4K stars・最終 push 2026-09-10 のまま 19 スキル増減なし。skills.sh は find-skills 3.5M でトップ継続、新顔 genmedia-labs/skills（video-edit 599.7K、クラスタ計 3.0M）が浮上。推薦 Tier の変更なし。**

- `specs/codex/changelog.md` — 2026-09-22 巡回注記（新リリースなし、alpha.16 まで進行）
- `kb/skills/_index.md` — last_patrol 2026-09-22、skills.sh トレンド数値更新、genmedia-labs/skills 新顔記録

## 2026-09-21 — 公式ドキュメント巡回

### 検出・更新

**Claude Code・Codex CLI とも新バージョンなしの静かな一日。Claude Code は changelog.md / llms.txt とも変更なし（v2.1.278 のまま）。Codex は安定版 0.155.1 のまま、プレリリースが 0.156.0-alpha.9（2026-09-20）まで進行。唯一の実質更新は公式 changelog の GPT-5.3-Codex-Spark 廃止アナウンス（2026-09-14 付、research preview がデスクトップアプリ / CLI / IDE 拡張から利用不可）の反映。Codex hooks / app-server / build-plugins ページの差分は動的ビルド由来のノイズで、内容は specs 反映済みを確認（app-server の thread/rollback 非推奨・dynamicTools は 0.155.x 系でプロトコル詳細のため specs 粒度対象外）。Phase 3.5 スキルエコシステム巡回は前回（2026-09-15）から7日以内のためスキップ。**

- `specs/codex/changelog.md` — 2026-09-21 巡回注記（新リリースなし、GPT-5.3-Codex-Spark 廃止アナウンス）

## 2026-09-20 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.277（2026-09-18）/ v2.1.278（2026-09-19）と Codex CLI 0.155.1 安定版（2026-09-18）を反映。最大の目玉は v2.1.277 の AGENTS.md ネイティブサポート（CLAUDE.md なしのプロジェクトで AGENTS.md を直接読む。ハーネス設計上、AGENTS.md 単一ファイルで Claude / Codex 両対応が可能に）。ほかに TaskOutput ツール削除、サブエージェント結果のヘッダ付きフレーミング、v2.1.278 の auto モードサーバー側分類器既定化。ドキュメント側では Projects（claude-projects.md、Pro/Max パブリックベータ。1会話で複数クラウドセッションを Claude が調整）が新設。Codex 0.155.1 は reasoning サマリ既定の修正のみ。Phase 3.5 スキルエコシステム巡回は前回（2026-09-15）から7日以内のためスキップ。**

- `specs/claude/changelog.md` — v2.1.277 / v2.1.278 追加
- `specs/claude/configuration.md` — §1.7 AGENTS.md サポート新設（デフォルト動作・`agents-md@builtin` の `instructionFiles` 設定・利用不可環境）、`CLAUDE_CODE_AUTO_MODE_SERVER` の既定変更を反映
- `specs/claude/hooks.md` — InstructionsLoaded が AGENTS.md 直接読み込みでは発火しない注記
- `specs/codex/changelog.md` — CLI 0.155.1（reasoning サマリ既定 `none` 復元、#46467）
- `mapping/shared-concepts.md` / `mapping/codex-to-claude.md` — AGENTS.md 単一ファイル運用の新選択肢と注意点（CLAUDE.local.md の干渉、AGENTS.override.md 非対応、Bedrock 等未対応）を追記

## 2026-09-19 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.275（2026-09-17）/ v2.1.276（2026-09-18）と Codex CLI 0.155.0 安定版（2026-09-17）を反映。2.1.275 は claude.ai スキル/プラグイン自動同期の実装本体・npm プラグインの `--ignore-scripts` 取得・send-now キー等。2.1.276 はゲートウェイ環境の 400 リグレッション修正のみ。あわせてドキュメント改訂でフック入力の `mcp_server` オブジェクト、フック出力上限の詳細、MCP insufficient_scope 再認証フロー、組織 Skills 無効化時の同期スキル削除、チームメイト自動復帰と信頼要件、autoMemoryDirectory のリポジトリ由来ブロックを反映。Phase 3.5 スキルエコシステム巡回は前回（2026-09-15）から7日以内のためスキップ。**

- `specs/claude/changelog.md` — v2.1.275 / v2.1.276 追加
- `specs/claude/hooks.md` — MCP ツールのフック入力に `mcp_server` オブジェクト（`name` + `source`、信頼判断は `source` で。v2.1.274+）、出力上限 10,000 字の詳細（文字列ごと計測・先頭 2,000 字プレビュー・引き上げ設定なし・`initialUserMessage` も対象）
- `specs/claude/mcp.md` — サーバー failed 時の disconnected 通知、403 insufficient_scope 時の pinned `oauth.scopes` 再認証フロー
- `specs/claude/skills-and-commands.md` — 同期実装本体の v2.1.275 リリース、組織が Skills を無効化した場合の `.trash/` 退避と再有効化時の再ダウンロード
- `specs/claude/agent-teams.md` — 停止済みインプロセスチームメイトの自動復帰と、定義再適用のフォルダ信頼要件
- `specs/claude/configuration.md` — `autoMemoryDirectory` がリポジトリ供給の場合のロード/保存ブロック
- `specs/codex/changelog.md` — CLI 0.155.0 安定版（`/voice`、agents overview 管理、Touch ID 検証、デーモン更新スケジュール、Bedrock 認証コマンド、WSL エスケープブロック等）

env-vars / settings-reference / managed-settings / cloud-environments の差分は既存記述の詳細化・バージョン注記整理が主で、`allowManagedMcpServersOnly` のクロスソース化（v2.1.273）等 enterprise 管理系の深掘りは specs の対象範囲外として見送り。

## 2026-09-18 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.274（2026-09-17）を反映。あわせて公式ドキュメント改訂で claude.ai スキル同期の自動化（サインイン済みターミナルセッションでバックグラウンド同期・約10分毎の変更反映）と `syncClaudeAiPlugins` 設定の新設を反映。Codex は安定版 0.154.0 のまま（0.155.0-alpha.16 まで進行、プレリリースのみ）。Phase 3.5 スキルエコシステム巡回は前回（2026-09-15）から7日以内のためスキップ。**

- `specs/claude/changelog.md` — v2.1.274 追加（MCP v2 ランタイム既定の Bedrock / Vertex / Foundry・テレメトリ無効環境への拡大、プラグイン clone の Git LFS 既定スキップ、`CLAUDE_CODE_MCP_STARTUP_WAIT_MS`、`"type": "sdk"` MCP エントリのスキップ、`/code-review` リーン化等）
- `specs/claude/skills-and-commands.md` — claude.ai スキル自動同期の詳細（同期対象・除外セッション・`CLAUDE_CODE_SYNC_SKILLS` の位置づけ変更）を追記
- `specs/claude/configuration.md` — `syncClaudeAiSkills` 更新、`syncClaudeAiPlugins` 新設、`skipLfs` の無効化（v2.1.274）を反映
- `specs/claude/mcp.md` — MCP クライアントランタイム（v1/v2）の既定と `MCP_SDK_GENERATION` / `MCP_PROTOCOL_NEGOTIATION` を整理して追記
- `specs/codex/changelog.md` — 2026-09-18 巡回記録（新リリースなし）

その他の公式ドキュメント差分（cloud-environments / settings / hooks）は「複数リポジトリのクラウドセッションはリポジトリの `.claude/settings.json` の hooks / permission を読まない（プラグイン宣言のみ読む）」「プロジェクトのスレッドはプロジェクト設定の環境を使う」という明文化で、changelog の最終更新注記に集約した。

## 2026-09-17 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.273（2026-09-15）を反映。Codex は安定版 0.154.0 のまま（0.155.0-alpha.11 まで進行、プレリリースのみ）だが、GPT-5.5 の Codex からの退役アナウンス（2026-10-14）を記録。Phase 3.5 スキルエコシステム巡回は前回（2026-09-15）から7日以内のためスキップ。**

**Claude Code 側の主要変更:**

1. **v2.1.273**: LLM ゲートウェイ向けヒントヘッダ（`CLAUDE_CODE_GATEWAY_HINT_HEADERS=1`）、Remote Control セッションのアプリからのフォーク、Bedrock/Vertex/Foundry の auto モードがローカル分類器既定に、2.1.268 の「解析不能 Bash 行への Read/Edit deny 適用」リバート → specs/claude/changelog.md
2. **ドキュメント改訂: Bash の `bashEditDiff`（v2.1.269+ ベータ）の詳細仕様**（記録条件・`changedFiles`/`files`/`moreFiles`/`unavailable`/`skipped`/`shared` フィールド・PostToolUse フックでの受け取り） → specs/claude/hooks.md、specs/claude/configuration.md（`bashEditDiffEnabled` 拡充＋`CLAUDE_CODE_BASH_EDIT_DIFF`）
3. **ドキュメント改訂: `SubagentHandback` ツール（v2.1.271+）**。auto モードのローカル非フォークサブエージェントはレポートをこのツールで納品し、親の `tool_response.content` は注記のみ。本文はフックの `tool_input.message` で読む → specs/claude/tools.md、specs/claude/hooks.md
4. **`gatewayInternalNetworks`（v2.1.268+、Managed のみ）**: 組織内部のパブリック IPv4 ブロックからの cloud gateway `/login` 許可 → specs/claude/configuration.md
5. **SessionStart フックのバックグラウンド実行が起動時・`--continue`/`--resume` にも拡大**（セッション内 `/resume` 切り替えは逆に完了を待つ）、**SessionEnd タイムアウトの `CLAUDE_CODE_SESSIONEND_HOOKS_TIMEOUT_MS` が個別フックにも適用** → specs/claude/hooks.md
6. **スキル注入コマンドの権限チェックが auto モードでは中断しない**（「先に実行せよ」指示付きロードに変わる） → specs/claude/skills-and-commands.md
7. **呼称変更**: 公式ドキュメント全体で「Claude Code on the web」→「cloud sessions（クラウドセッション）」。llms.txt 新規ページは agent-sdk/configuration のみ

**Codex 側:**

- 安定版・SDK とも新リリースなし。**GPT-5.5 が 2026-10-14 に ChatGPT / Codex から退役、`gpt-5.6-sol` へ移行案内**（OpenAI API は対象外） → specs/codex/changelog.md

### 更新ファイル

- specs/claude/changelog.md（v2.1.273 追加、ヘッダー更新）
- specs/claude/hooks.md（bashEditDiff / SubagentHandback / SessionStart / SessionEnd）
- specs/claude/tools.md（SubagentHandback 追加）
- specs/claude/configuration.md（bashEditDiffEnabled 拡充、gatewayInternalNetworks、CLAUDE_CODE_BASH_EDIT_DIFF）
- specs/claude/skills-and-commands.md（注入コマンドの権限チェック注記）
- specs/codex/changelog.md（2026-09-17 巡回ノート＋GPT-5.5 退役）

## 2026-09-16 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.271（2026-09-14）/ v2.1.272（2026-09-15）を反映。Codex は安定版 0.154.0 のまま（0.155.0-alpha.6 まで進行中、プレリリースのみ）。Phase 3.5 スキルエコシステム巡回は前回（2026-09-15）から7日以内のためスキップ。**

**v2.1.271 のハーネス観点の主要変更:**

1. **サブエージェント frontmatter `omitClaudeMd`**（CLAUDE.md なしで起動するサブエージェント定義） → specs/claude/skills-and-commands.md の frontmatter 表に追加
2. **Monitor watch の常時デッドライン化**（既定5分・最大30分、`persistent` 廃止） → specs/claude/tools.md
3. **リモートMCPサーバーへの認証情報環境変数の展開遮断**（`${ANTHROPIC_API_KEY}` 等は空として読まれる） → specs/claude/mcp.md 環境変数展開の項に追記
4. **SessionStart フックの起動時待機と Esc でのプロンプト取り戻し** → specs/claude/hooks.md
5. **`modelPricing` multiplier の 1超〜10 対応（マークアップ）**、**workflowSizeGuideline medium 15→10・Pro 既定 small** → specs/claude/configuration.md
6. auto モードの `!` インラインコマンドの権限評価変更、コマンド単位 `allowed_domains`、dynamic workflow の使用上限一時停止など → specs/claude/changelog.md に記録

### 更新ファイル

- specs/claude/changelog.md（v2.1.271 / v2.1.272 追加）
- specs/claude/skills-and-commands.md（`omitClaudeMd`）
- specs/claude/tools.md（Monitor デッドライン）
- specs/claude/mcp.md（認証情報変数の展開遮断）
- specs/claude/hooks.md（SessionStart 起動時待機）
- specs/claude/configuration.md（modelPricing / workflowSizeGuideline）
- specs/codex/changelog.md（alpha 進行の注記のみ）

## 2026-09-15 — 公式ドキュメント巡回 + スキルエコシステム巡回

### 検出・更新

**Claude Code / Codex とも新バージョンなし（Claude changelog は v2.1.270 のまま、Codex は 0.155.0-alpha.4 まで進行中で安定版 0.154.0 のまま）。リファレンス側の実質差分 3 点を specs/ に反映。Phase 3.5 スキルエコシステム巡回を実施（前回 2026-09-08 から 7 日経過）。**

**1) Claude Code skills リファレンス — 同期スキルの `/anthropic-skills:<name>` 名前空間を明文化**

- claude.ai 同期スキルは完全名 `/anthropic-skills:<name>` と短縮名 `/<name>` の両方を持ち、短縮名が他コマンドと衝突しても完全名では常に呼べる（v2.1.269 以降。以前は短縮名のみで、衝突時は完全スキップ）
- specs/claude/skills-and-commands.md の同名解決表と呼び出し名の項を更新

**2) Claude Code advisor リファレンス — ペアリング検証が2段階に**

- ペアリング表が更新され、クライアント側の「rejected」（アドバイザーを付けずに送信）に加えて **API 側で失敗する組み合わせ**（Sonnet 5 + Opus 4.6、Opus 5 + Opus 4.7/4.8、Fable 5.1 + Fable 5 など）が明記された
- Opus 5 / Fable 5.1 の行が追加。specs/claude/configuration.md の `advisorModel` 行を更新

**3) Claude Code goal リファレンス — 一時的エラー後の自動リトライ / 一時停止（v2.1.269）**

- 対話セッションでは、自然解消しがちな失敗は `Goal still active` 表示で最大 3 回自動リトライ→以降一時停止。レート制限・利用上限・hook 起因の失敗は `Goal paused` で待機し、利用上限リセット待ちなら自動再開
- `CLAUDE_CODE_GOAL_CHECKIN_MINUTES=0` は自動リトライも無効化。specs/claude/skills-and-commands.md の `/goal` 節と specs/claude/configuration.md の env 行を更新

**4) Phase 3.5 — スキルエコシステム**

- anthropics/skills: 176.3K stars、19 スキル増減なし。2026-09-10 push で claude-api スキルに Managed Agents `auto` permission policy / `ant beta:sessions connect` を反映
- skills.sh: find-skills 3.4M でトップ継続。**grill-me（mattpocock/skills）が 1.1M で 2 位に浮上**。新顔に heygen-com/hyperframes（〜548K）と remotion-best-practices（524K）。クラスタは open.feishu.cn 16.5M / azure-skills 8.7M / mattpocock 合計 7.1M
- claude.com/plugins: Frontend Design 1.134M / Superpowers 1.009M で変動なし。agentskills.io は 46 プラットフォーム据え置き
- Tier 変更なし（新規昇格・降格に該当する動きなし）。kb/skills/_index.md と recommended.md の数値を更新

### 更新ファイル

- specs/claude/skills-and-commands.md
- specs/claude/configuration.md
- kb/skills/_index.md
- kb/skills/recommended.md
- kb/update-history.md

## 2026-09-14 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.270（2026-09-12、リグレッション修正のみ）と Codex Python SDK 0.154.0（2026-09-10）を反映。CLI 安定版は 0.154.0 のまま（GitHub タグは 0.155.0-alpha.3.10 まで進行）。スキルエコシステム巡回（Phase 3.5）は前回 2026-09-08 のため 7 日ルールでスキップ。**

**1) Claude Code — v2.1.270**

- 2.1.269 で混入した「長時間セッションで読み取り専用 git コマンドが権限確認を求める」リグレッションの修正のみ。specs/claude/changelog.md に追記

**2) Codex — Python SDK 0.154.0（2026-09-10）**

- reasoning-effort に `max` / `ultra`、`ExternalMessage`（ツール級権限・ユーザー認可なしの外部コンテンツ注入）、resume/fork の `include_turns`、`turn_service_tier` を追加
- 破壊的変更: `HookMetadata` が `.root` ラップ、通知ペイロードの型付き化、ターンハンドルのイベント受信がアタッチ時点以降のみに
- specs/codex/changelog.md に新エントリ追加

**3) Codex build-plugins ドキュメント — 手動作成例が portable Agent Plugins 形式に変更**

- 手動最小構成が `.codex-plugin/plugin.json` からルート直下 `plugin.json`（`$schema: agent-plugins.org/schemas/1.0.0`、`skills/` 自動発見）に変わった。`@plugin-creator` の scaffold（`.codex-plugin/` 互換マニフェスト）とは別形式であることが明示された
- specs/codex/configuration.md §6.9 を更新

**4) Codex hooks — specs 未収載だった仕様を補完（ドキュメント自体の実質差分はなし）**

- matcher のツール名正規形とエイリアス（シェル=`Bash`、`apply_patch`=`apply_patch`/`Edit`/`Write`、MCP=`mcp__<server>__<tool>`、`spawn_agent`=`Agent`、ホスト側ツールは対象外）と tool coverage 表を specs/codex/configuration.md §7 に追加
- プラグインフックの環境変数 `PLUGIN_ROOT` / `PLUGIN_DATA` と Claude 互換の `CLAUDE_PLUGIN_ROOT` / `CLAUDE_PLUGIN_DATA` を収載
- mapping/claude-to-codex.md の matcher 変換注記を現行仕様（主要 matcher は無変換で持ち込める）に修正。「Codex にプラグインシステムなし」という陳腐化した MCP 行も訂正

### 更新ファイル

- specs/claude/changelog.md
- specs/codex/changelog.md
- specs/codex/configuration.md
- mapping/claude-to-codex.md
- kb/update-history.md

## 2026-09-13 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.268（2026-09-10）／v2.1.269（2026-09-11）を反映。Codex CLI は安定版 0.154.0 のまま（0.155.0 は alpha 進行中）で更新なし。スキルエコシステム巡回（Phase 3.5）は前回 2026-09-08 のため 7 日ルールでスキップ。**

**1) Claude Code — v2.1.268 / v2.1.269**

ハーネス観点で影響の大きいもの:

- **`claude plugin eval` 新設（v2.1.269）**: プラグインのeval スイートをプラグインあり／なしの隔離セッションで複数回実行し、グレーダーで採点、閾値未満で非ゼロ終了（CIゲート可）。新ドキュメントページ plugin-evals 追加。スキル description の発火率測定（`tool_used: Skill` グレーダー）はハーネス品質保証に直結
- **タスク追跡ツールの既定提供が「提供リスト」方式に反転（v2.1.268）**: Claude 3.x / Opus 4.0–4.7 / Sonnet 4.0–4.6 / Haiku 4.5 のみ既定提供。**LLMゲートウェイ経由のカスタムモデル名など未知のモデルIDも非提供**になった点が要注意
- **macOS / Linux / WSL で Glob / Grep が既定ツールセットから外れた（v2.1.268）**: Bash の `find` / `grep`（実体は組み込み `bfs` / `ugrep`）で代替。`--tools` / `--allowedTools` での指名、Bash 除去、サブエージェントの `tools` 列挙で復活
- **WebFetch に既定5分のダウンロード期限（v2.1.268）**: `CLAUDE_CODE_WEBFETCH_DEADLINE_MS` で変更・無効化
- **セキュリティ修正多数（v2.1.268）**: symlink ディレクトリの deny ルール不適用、`tee` の書き込み先チェック漏れ（`Bash(tee:*)` allow が作業ディレクトリ外をカバーしなくなった）、`${VAR}` 解決シークレットの表示、未信頼フォルダのエージェントファイル読み込み
- **`!` 否定権限ルールが設定ソースを越えて適用されていた問題を修正（v2.1.269）**
- **hooks リファレンス改訂**: `WorktreeRemove` が非ゼロ終了コードで削除をブロック可能に（従来は決定制御なし）、`mcp_tool` フックの SessionStart／Setup での発火タイミング制約を明文化、`PermissionDenied` の `reason` がマッチしたルール名を角括弧で示す形式に、CwdChanged が `CLAUDE_ENV_FILE` の変数をクリアする挙動を明文化
- **プラグイン変更の即時反映（v2.1.268）**: `/plugin` の操作がメニューを閉じた時点で反映、`/reload-plugins` は原則不要に
- **`.claude/commands/` サブディレクトリの命名規則明文化**: `commands/frontend/component.md` → `/frontend:component`
- **`context: fork` の注意書き追加**: 会話フォークではなく履歴なしのサブエージェント起動である旨が公式に明記
- **agent teams**: fork / `isolation` 指定はチームメイト化されない例外の明文化、`dontAsk` モードは非継承、参照可能スコープは project / user / managed
- 新設定・環境変数: `copyOnSelect`、`bashEditDiffEnabled`、`CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS`、`OTEL_METRICS_INCLUDE_REPOSITORY`、`CLAUDE_CODE_GATEWAY_MODEL_DISCOVERY_TIMEOUT_MS`、`CLAUDE_CODE_BG_TASKS_REPORT_RUNNING`
- Bash 自動バックグラウンド化の除外条件が「`sleep` 始まりのみ」に簡素化（`git` 含有・パース不能複合コマンドの除外記載が削除）

**2) Codex CLI — 更新なし**

GitHub リリースは 0.155.0-alpha.3.x まで進行中だが安定版は 0.154.0 のまま。specs/codex/ は現状維持。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.268 / v2.1.269 追加
- `specs/claude/tools.md` — Glob/Grep 既定除外、Task系ツール提供条件反転、WebFetch期限、自動バックグラウンド化条件、`disallowedTools` specifier挙動
- `specs/claude/hooks.md` — WorktreeRemove ブロック可能化、mcp_tool 発火制約、PermissionDenied reason 形式、CwdChanged の env クリア
- `specs/claude/configuration.md` — 新設定・環境変数6件、`CLAUDE_CODE_ENABLE_TODO_TOOLS` 説明更新、maxEffortLevel の frontmatter 適用
- `specs/claude/skills-and-commands.md` — plugin eval 新セクション、プラグイン即時反映、commands サブディレクトリ命名、context: fork 注意書き
- `specs/claude/agent-teams.md` — チームメイト化の例外、dontAsk 非継承、参照スコープ
- `specs/claude/mcp.md` — クライアントシークレット設定タイミング、シークレット表示抑止

---

## 2026-09-11 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.267（2026-09-09）と Codex CLI 0.154.0（2026-09-09、新しい安定版）を反映。スキルエコシステム巡回（Phase 3.5）は前回 2026-09-08 のため 7 日ルールでスキップ。**

**1) Claude Code — v2.1.267**

ハーネス観点で影響の大きいもの:

- **`maxEffortLevel` 設定を新設**。トップレベル、または `modelSettings` のモデル別エントリに置ける effort の上限。`/effort`・`/model`・`--effort`・`CLAUDE_CODE_EFFORT_LEVEL`・モデル既定値のすべてに優先してキャップする。**クライアント側適用なので Bedrock / Google Cloud's Agent Platform / Microsoft Foundry でも効く**。複数スコープでは最も低いキャップが勝ち、緩める方向には働かない。`ultracode: true` でも `xhigh` 未満のキャップがあれば ultracode は無効化される
- **サブエージェント frontmatter の `permissionMode: bypassPermissions` は、メイン会話が bypass でない限り無視されるようになった**（安全側への変更）。`permissionMode: bypassPermissions` を宣言していたサブエージェント定義は通常の権限プロンプトを受けるようになるため、自律実行はメイン会話側のモードで担保する設計に切り替える必要がある
- **`effort:` frontmatter が、既定 effort 固定モデル（Fable 5 / Opus 4.8 / Opus 4.7）でも適用されるようになった**。スキル／サブエージェントで effort を宣言しているハーネスはこれらのモデルで挙動が変わる
- **`--system-prompt-snapshot off` を追加**。会話初回に記録したシステムプロンプトを再利用せず毎リクエスト再構築する。`--append-system-prompt` の文言を `--continue` で回しながら調整する用途
- **`StopFailure` フックの error type に `cloud_credential_error` を追加**（従来は `server_error` / `unknown` に丸められていた）
- **`allowedChannelPlugins` が `"plugin@marketplace"` 文字列形式に対応**。ただし v2.1.266 以前は文字列混在で値ごと拒否するため、旧バージョン混在環境ではオブジェクト形式を使う
- **managed の `allowedHttpHookUrls` / `httpHookAllowedEnvVars` / `allowedChannelPlugins` が不正値のとき、キーごと破棄（＝全許可）ではなく空の許可リストとして強制**されるようになった（fail-closed 化）
- プロンプトキャッシュ再利用の破れを多数修正（MCP/プラグインツールの途中追加、`/model` 切替時の全ツール定義再送、resume 時のツール一覧・説明再描画、print モード会話の対話 resume など）

**2) Claude Code — リファレンス側の明文化（v2.1.267 以外のバージョン由来を含む）**

- hooks: 共通入力に `scratchpad_dir`（v2.1.257 以降、無い場合はキーごと不在）。`SubagentStart` は**resume 時とエージェントチームのチームメイトが新メッセージを処理するたびにも発火**。`/clear` 時の `SessionStart` はバックグラウンド実行で、実行中に再度 `/clear` / `/resume` するとキャンセル・出力破棄。`additionalContext` が 10,000 文字超ならファイル退避 + プレビュー。agent ハンドラは既定タイムアウト 60 秒で `continueOnBlock` を持たない
- settings: セッション途中で新規作成した設定ファイルも、フォルダがセッション開始時に存在していればロードされる（プロジェクトの `.claude/` はフォルダごと作成しても可）。`managedSourcesBehavior` に「値を丸ごと採用」種別（`sandbox.credentials.awsPairs` / `sandbox.ripgrep`、v2.1.257 以降）。`forceLoginGatewayUrl` と `forceLoginMethod: "gateway"` はマシン上の managed ソースからのみ読まれる
- skills: **deny ルールはエイリアス・非修飾名にもマッチする**（v2.1.260 以降。`Skill(review)` が `/code-review` を、`Skill(deploy)` が `apps/web:deploy` をブロック）。**allow ルールは逆でスキル自身の名前にしかマッチしない**。`skillOverrides` は managed / `--settings` でのみエイリアスキーが背後のスキルに適用され、制限を強める方向にしか働かない
- MCP: **v2.1.265 以降は SSE 専用エンドポイントも `--transport http` で追加できる**（HTTP を試して受け付けなければ SSE へ自動切替）
- CLI: `claude rm --discard-unpushed`（v2.1.260 以降）、`claude ultrareview --timeout` の**既定が 45 分**（従来記載の 30 分から改訂）、`/advisor` が非対話・Remote Control でも動作（v2.1.260 以降）
- env: `CLAUDE_CODE_NONBLOCKING_STDOUT`（v2.1.261 以降）、`CLAUDE_JOB_DIR`（バックグラウンドセッションに自動設定）
- tools: Bash の `cd` 持ち越しは**ユーザーの後続メッセージにも及ぶ**（サブエージェントは持ち越さない）。Glob / Grep は**権限判定が存在確認より前**で、権限プロンプトはパス存在の証拠にならない。Workflow の `schema` 検証（自己矛盾は起動前にエラー、5 回で失敗、`MAX_STRUCTURED_OUTPUT_RETRIES`）、Auto Mode の分類器による `agent()` ブロック、停止ラン再起動の二重実行防止、クラウドセッションでの結果保存と `nothing to resume`

**3) Codex CLI — 0.154.0（新しい安定版）**

- **実験的な worktree サポート**: 新規／フォークセッション用の隔離チェックアウト。harness-harness の worktree 運用と直接噛み合うが、実験的扱いのため**当面は外側運用（`git worktree add` → `codex exec --cd`）を既定のまま**とし、検証後に採否を判断する
- **作業継続中のインライン回答**（選択肢＋自由入力）
- **Windows のバックグラウンド Codex サーバー共有**とデーモンライフサイクル制御コマンド
- **起動時に信頼確立前のワークスペース制御ヘルパーを実行しないよう修正**（セキュリティ）。信頼していないリポジトリを扱うなら 0.154.0 以降を使う
- Vim の `R` 置換モード、`/copy` の書式保持・ステータス出力コピー

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.267 追加、最終更新見出し更新
- `specs/claude/configuration.md` — `maxEffortLevel` 新設、`modelSettings` / `allowedChannelPlugins` / `skillOverrides` / `managedSourcesBehavior` 更新、設定ファイルのホットリロード節を追加、環境変数 2 件追加
- `specs/claude/hooks.md` — `cloud_credential_error`、`scratchpad_dir`、`SubagentStart` 発火条件、`/clear` 時の `SessionStart`、`additionalContext` の複数フック・長大値、agent ハンドラ
- `specs/claude/skills-and-commands.md` — スキル deny/allow のエイリアス挙動、`effort` / `model` frontmatter、サブエージェント `permissionMode` の解決規則、`--system-prompt-snapshot` と resume 時のシステムプロンプト、`/advisor` / `claude ultrareview`
- `specs/claude/mcp.md` — HTTP→SSE 自動フォールバック
- `specs/claude/agent-teams.md` — `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` の優先順位明文化
- `specs/claude/tools.md` — Bash `cd` 持ち越し、Glob / Grep の権限判定順、Workflow の schema 検証・再開規則
- `specs/codex/changelog.md` — 0.154.0 追加、最終更新見出し更新
- `specs/codex/configuration.md` — 「8. 実験的機能」節を新設（worktree / Windows バックグラウンドサーバー / 起動時ヘルパー修正）
- `specs/codex/commands.md` — `/copy` の 0.154.0 改善
- `mapping/claude-to-codex.md` — ワークツリー隔離の対応状況を「対応なし」→「実験的サポートあり（0.154.0〜）」に更新

## 2026-09-10 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.265 / v2.1.266（ともに 2026-09-08）を反映。Codex は 0.153.4 据え置きで変更なし。スキルエコシステム巡回（Phase 3.5）は前回 2026-09-08 のため 7 日ルールでスキップ。**

**1) Claude Code — v2.1.265（大型リリース）**

ハーネス観点で影響の大きいもの:

- **非対話セッション（`-p` + stream-json 入力 / Agent SDK / クラウドセッション）で、ユーザーメッセージごとにシェルの作業ディレクトリがリセットされる問題を修正**。`cd` がターンを跨いで永続化する
- **サブエージェント／エージェントチームのプロンプトキャッシュ再利用が壊れていた 2 件を修正**（フォアグラウンド起動サブエージェント再開時のツール一覧・システムプロンプト接頭辞の変化、および `SubagentStart` フックのコンテキストとプリロードスキルが 2 ターン目以降に接頭辞外へ移動する問題）。サブエージェント多用ハーネスのコスト・レイテンシに直結
- **`--plugin-dir` が「プラグイン群を入れたフォルダ」を受け付けるように**（実行中の子フォルダ追加・削除も反映）
- **ツール結果のディスク退避に 1GB 上限**、切り詰め時はプレビューに表示
- **`type: "http"` の MCP サーバーがレガシー HTTP+SSE しか話さない場合に SSE へフォールバック**するようになった
- `context: fork` のフォークスキルが stream-json に progress を流していなかった問題を修正、`/workflows` のエージェント詳細強化、ワークフロー再開のジャーナル欠損時の明確なエラー化
- 2 キーショートカットの猶予が 1 秒 → 3 秒（tmux 環境で取りこぼしていた問題）
- managed 設定 `forceLoginGatewayUrl` は起動時点から gateway セッション扱いに変更

**2) Claude Code — v2.1.266（ホットフィックス）**

v2.1.265 の回帰を修正。未文書の環境変数 `CLAUDE_CODE_USE_GATEWAY` が単体で Cloud gateway サインインを強制するようになり、API キー / `apiKeyHelper` / 独自認証ヘッダ併用の構成が全リクエスト失敗していた。`ANTHROPIC_BASE_URL` + `ANTHROPIC_AUTH_TOKEN` 両方がない限り無視される従来挙動へ戻された。

**3) 公式リファレンス側の変更（changelog に載らないもの）**

- **skills ページの再構成**: 配置場所の表に Nested / Additional directory / claude.ai アカウントが明示。`synced` が予約フォルダ名であること、symlink は 1 回だけロードされること、スキルフォルダのプラグイン化を整理。同名スキルの解決も表形式に
- **バンドルスキル `build-eval` / `hillclimb` を追加**（v2.1.259 以降）
- **`/code-review` が GitLab のマージリクエストにも投稿可能**（v2.1.257 以降）
- **キーバインドコンテキスト `EffortSlider` / `Agents` を追加**（v2.1.257 以降）。エージェントビュー表示中は `Agents` バインドが `Chat` / `Global` に優先し、`Ctrl+S` は `chat:stash` ではなくグルーピング切替になる
- **`managedMcpServers` が公式リファレンスに正式収載**（従来は changelog のみ）。優先度・managed ソース間の合成規則・allowlist 免除が明文化
- **`outputStyle` の切り替えが v2.1.251 以降セッション中に効く**（次のメッセージから適用。従来は `/clear` か再起動が必要）
- **`CLAUDE_SUBAGENT_BG_SHELL_MAX_MS` は v2.1.260 で削除され no-op**
- **`fable` エイリアスは Claude apps gateway セッションでは Fable 5 に解決**（他プロバイダは Fable 5.1）。Fable 5.1 の要求バージョンは v2.1.255 → **v2.1.257** に訂正されている

**4) Codex CLI — 変更なし**

npm `latest` = **0.153.4**（2026-09-04）で据え置き。公式 changelog にも新規安定版の追記なし。GitHub のリリースタグは 0.154.0-alpha.6〜alpha.11（2026-09-07〜09-09）まで進行中だがすべて prerelease。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.265 / v2.1.266 を追加、冒頭サマリ更新
- `specs/claude/skills-and-commands.md` — 配置場所表の再構成、同名解決表、`build-eval` / `hillclimb`、`/code-review` の GitLab 対応、`EffortSlider` / `Agents` キーバインドコンテキスト、`--plugin-dir` のフォルダ指定
- `specs/claude/configuration.md` — `outputStyle` のセッション中反映、`managedMcpServers` の正式収載、`CLAUDE_SUBAGENT_BG_SHELL_MAX_MS` の削除、`fable` エイリアスのゲートウェイ差
- `specs/claude/mcp.md` — `managedMcpServers` の優先度・合成規則、HTTP→SSE フォールバック、コネクタ一覧の取得リトライ
- `kb/update-history.md` — 本記録

## 2026-09-09 — 公式ドキュメント巡回

### 検出・更新

**新バージョンなし（Claude Code v2.1.263 / Codex 0.153.4 据え置き）。公式リファレンス側の記述変更を 3 点反映した。**

**1) Claude Code — バージョンは据え置き、リファレンスに実質変更あり**

npm `latest` = **2.1.263**（2026-09-06）、公式 changelog も MD5 一致で追記なし。一方でドキュメント本文には以下の実質的な変更があった（v2.1.261 で入った `/skill-doctor`・`bashOutputMaxChars` / `taskOutputMaxChars`・`--append-subagent-system-prompt-file`・組織ポリシー可視化・`keybindingFlavor` 非推奨・strict sandbox のシェルモード適用範囲変更は前回巡回で反映済みのため差分から除外）。

- **`TASK_MAX_OUTPUT_LENGTH` の意味が変わった**: 従来の「サブエージェント出力の切り詰め上限」から、「**バックグラウンドタスク**の出力のうち `TaskOutput` ツールが保持する文字数」（既定 32,000 / 最大 160,000、長い場合は末尾側が残る）へ。**`taskOutputMaxChars` 設定を入れるとこの変数は無視される**。→ `specs/claude/configuration.md` の環境変数表に追加
- **`/model` ピッカーのピンモデル表示名の既定が変わった**: `ANTHROPIC_DEFAULT_{OPUS,SONNET,HAIKU,FABLE}_MODEL_NAME` / `ANTHROPIC_CUSTOM_MODEL_OPTION_NAME` 未設定時、Claude Code が ID を認識できれば**モデル名**（例 `us.anthropic.claude-sonnet-4-5-20250929-v1:0` → `Sonnet 4.5`）を表示するようになった（従来は常に ID）。Foundry のデプロイ名や推論プロファイル ARN は通常認識されない。`_DESCRIPTION` 未設定時は `Custom Opus model` 等で始まる既定文言で、名前表示の行では説明にピン留め ID が入る。→ `specs/claude/configuration.md`
- **クラウド環境の許可リストで `*.frame.claudeusercontent.com` が原則不要に**: Artifacts の内容は Anthropic への接続経由で読むため。許可リストに要るのは (a) 他組織の公開 artifact を開く場合、(b) ローカル CLI / セルフホスト runner の許可リストの場合の 2 ケースのみ。→ `specs/claude/configuration.md`
- そのほか `BASH_MAX_OUTPUT_LENGTH` が `bashOutputMaxChars` に無視される旨の明記、`settings.md` / `settings-reference.md` のページ名変更（「Settings files and precedence」「All settings」）、`sandboxing` の `pbcopy` / `xclip` トラブルシュート追記など、既に specs に取り込み済み or 表記のみの変更を確認

**2) Codex CLI — 変更なし**

公式 changelog（`learn.chatgpt.com/docs/changelog`）本文・hooks ドキュメントともにテキスト差分ゼロ。安定版は **0.153.4**（2026-09-04）で据え置き。GitHub リリースタグは 0.154.0-alpha.6（2026-09-07）/ alpha.7（2026-09-08）まで進んでいるが、いずれも alpha のため specs には反映しない。

**3) スキルエコシステム（Phase 3.5）— スキップ**

`kb/skills/_index.md` の `last_patrol` が 2026-09-08 で 7 日以内のためスキップ。

### 更新ファイル

- `specs/claude/configuration.md` — `TASK_MAX_OUTPUT_LENGTH` 追加、ピンモデル表示名の規則追加、クラウド環境の許可リストと Artifacts の節を追加
- `specs/claude/changelog.md` — 最終更新行を 2026-09-09 に更新（新バージョンなし、リファレンス側の変更を要約）
- `specs/codex/changelog.md` — 最終更新行を 2026-09-09 に更新（安定版据え置き、alpha 進行を記録）
- `kb/update-history.md` — 本エントリ

---

## 2026-09-08 — 公式ドキュメント巡回

### 検出・更新

**Claude Code / Codex CLI ともに仕様変更ゼロ。今回の実質的な更新は Phase 3.5（スキルエコシステム）のみ。**

**1) Claude Code — 変更なし**

追跡中の Claude Code ドキュメント（llms.txt、changelog、settings、hooks、skills、mcp、agent-teams、best-practices ほか）の MD5 が**全件で前回巡回と一致**。npm レジストリ側も `latest` = **2.1.263**（2026-09-06 公開）で、前回巡回で反映済みのバージョンから進んでいない。`specs/claude/` の更新は不要。

**2) Codex CLI — 変更なし**

`learn.chatgpt.com/docs/changelog`（`developers.openai.com/codex/changelog` からの 308 リダイレクト先）の MD5 が前回と一致。GitHub Releases も安定版 **0.153.4**（2026-09-04）、プレリリース **0.154.0-alpha.3**（2026-09-04）が最新のままで、新規タグなし。`specs/codex/` の更新は不要。

**3) Phase 3.5 スキルエコシステム — 実質的な変更あり（前回巡回 2026-09-01 から 7 日経過のため実施）**

- **anthropics/skills**: 172.8K → **175.0K stars**。最終 push が 2026-08-21 → **2026-09-03** に更新。`skills/` 配下は **19 スキルで増減なし**。前回巡回以降のコミットは 2 件:
  - #1704（2026-09-01）claude-api スキルに **Claude Fable 5.1 / Mythos 5.1、Managed Agents の更新、cost-optimize** を反映
  - #1713（2026-09-03）frontend-design スキルを **「汎用的なデザイン既定値に流れない」方向へ改訂**
- **skills.sh**: find-skills **3.3M**（トップ継続）。frontend-design 838.9K → **863.4K**（5 位）、agent-browser 760.2K → **804.0K**（7 位）。top10 に **vercel-react-best-practices**（695.3K、9 位）と **lark-doc**（open.feishu.cn、666.3K、10 位）が新規ランクイン。ベンダー公式クラスタは open.feishu.cn 15.3M 据え置き、microsoft/azure-skills 7.8M → **7.4M**（微減）、**larksuite/cli 6.0M を新規確認**。
- **agentskills.io**: 仕様変更なし。Client Showcase の掲載プラットフォームを実カウントし **46 で据え置き**を確認。
- **claude.com/plugins**: Frontend Design 1.134M / Superpowers 1.009M で首位・2 位とも変化なし。
- **openai/skills**（deprecated）/ **openai/plugins**（archive）: 最終 push 2026-07-14 のまま。**openai/codex-plugin-cc** は 32.6K → **32.9K stars** で現役維持。

### Tier 判定の更新

**discernment-nudge の Tier A 昇格を見送り、Tier B 据え置きとした。** 2026-08-17 の追加時は「ルーブリック 7 点相当だが採用シグナル未確定」として次回巡回での再評価を保留していたが、今回 skills.sh で実測したところ **4.0K installs** にとどまり、同じ anthropics/skills 内の frontend-design（863.4K）・skill-creator（374.8K）と 2 桁違いだった。「採用・評判シグナル」を 0 点として合計 5 点＝Tier B。内容自体は診断系ハーネスと相性が良いため削除はせず追跡を継続する。

### 巡回で得た知見

anthropics/skills の **claude-api スキルが、Anthropic API 側の「学習時点の知識で書くと壊れる箇所」の一次情報源**として機能していることを確認した。ハーネス生成時にモデルIDや API パラメータを書き込む場合は記憶に頼らず同スキルの `shared/models.md` を参照する運用とし、`kb/skills/_index.md` に注意書きを追加した。特に注意が必要なのは以下:

- `thinking.budget_tokens` は **Fable 5/5.1・Sonnet 5・Opus 5/4.8/4.7 で 400 エラー**（`{type: "adaptive"}` を使う）
- **Files API / Skills は beta 卒業**（`client.files.*` / `client.skills.*`、beta ヘッダ不要）
- **Claude Mythos 5.1**（`claude-mythos-5-1`）は Fable 5.1 と同一モデルの Project Glasswing 限定提供枠

ただしこれは **Anthropic API の話であり Claude Code CLI の仕様ではない**ため、`specs/claude/` には取り込まず claude-api スキルへのポインタに留めた（段階的開示）。

### 更新ファイル

- `kb/skills/_index.md` — last_patrol 更新、anthropics/skills・skills.sh・agentskills.io・codex-plugin-cc の各行を最新化、2026-09-08 の注意書きを追加
- `kb/skills/recommended.md` — last_checked 更新、frontend-design / find-skills / agent-browser / codex-plugin-cc / microsoft/azure-skills / academy-guide の数値と注記を更新、discernment-nudge の Tier 判定を確定
- `kb/update-history.md` — 本エントリ
- `specs/` — **更新なし**（Claude Code・Codex ともに仕様変更なし）

---

## 2026-09-07 — 公式ドキュメント巡回

### 検出・更新

Claude Code は **v2.1.263**（2026-09-06）へ更新。Codex CLI は安定版 **0.153.4**（2026-09-04）、プレリリース **0.154.0-alpha.3** のままで新規リリースなし。追跡中 49 URL のうち Phase 3.5 対象（スキルエコシステム系 7 URL）を除く 42 URL のハッシュを比較し、9 件の変更を検出したが、実質的な仕様変更は **Claude Code v2.1.263 の 1 件のみ**。

**1) Claude Code v2.1.263 — バグ修正のみ**

公式 changelog の記載は「Bug fixes and reliability improvements」の 1 行だけで、新機能・設定追加・非推奨化はない。ハーネス側で対応が必要な変更なし。なお **v2.1.262 は公開されていない**（2.1.261 → 2.1.263）。`specs/claude/changelog.md` に該当エントリを追加した。

**2) Codex CLI — 変更なし**

GitHub Releases API のハッシュは変化したが、これはダウンロード数等のメタデータ差分で、タグは 0.153.4 / 0.154.0-alpha.3 が最新のまま。`developers.openai.com/codex/changelog` に掲載されているバージョンも 0.153.4 が先頭で前回巡回時と同一。specs/codex/ の更新は不要。

**3) ハッシュは変化したが実質変更なしだったページ**

- `learn.chatgpt.com` の hooks / app-server / build-plugins: HTML から本文を抽出して比較したところ、差分はサイト共通ナビゲーションとブログ記事一覧（「Architectural visualization with Astra」等の新着記事、API 側ナビへの Mid-turn steering / Async tool calling 追加）だけで、Codex CLI の hooks 仕様本文は同一
- `code.claude.com/docs/en/commands`（HTML 版）: キャッシュしていた HTML スナップショットが古かっただけで、同ページの `.md` 版はハッシュ一致。`/skill-doctor` と `/add-dir` のネットワークパス制限はいずれも前回巡回で specs に反映済み
- `github.com/openai/codex-plugin-cc`: GitHub の動的要素の差分のみ

**4) 新規ドキュメントページの有無**

`llms.txt` はハッシュ一致で、掲載 202 URL に新規ページなし。`whats-new/` の最新は 2026-w34 のままで w35 以降は未公開。

**5) Phase 3.5（スキルエコシステム巡回）**

`kb/skills/_index.md` の `last_patrol` が 2026-09-01 で 7 日以内のためスキップ。次回は 2026-09-08 以降の巡回で実施する。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.263 を追加、最終更新行を更新

## 2026-09-06 — 公式ドキュメント巡回

### 検出・更新

Claude Code は **v2.1.261**（2026-09-04）、Codex CLI は安定版 **0.153.4**（2026-09-04）へ更新。追跡中 49 URL のハッシュ比較で 30 件の変更を検出したが、GitHub / skills.sh / agentskills.io 等の HTML ページは動的要素の差分が大半で、実質的な中身は Claude Code v2.1.261 と Codex 0.153.3 / 0.153.4、およびリファレンス側の挙動変更 3 件に集中している。スキルエコシステム巡回（Phase 3.5）は前回巡回が 2026-09-01 で 7 日以内のためスキップ。

**1) Claude Code v2.1.261 — 出力インライン上限の設定化とスキルの棚卸し導線**

- **`bashOutputMaxChars` / `taskOutputMaxChars` 追加**: これまで Bash 成功時の出力は約 30,000 文字を超えるとファイルパス + プレビューに退避され、`BASH_MAX_OUTPUT_LENGTH` では読み戻し量しか変えられなかった。新設定は**インライン上限そのものを最大 128,000 文字まで引き上げ**、設定すると `BASH_MAX_OUTPUT_LENGTH` は無視される。テストログ・ビルドログを毎回ファイル経由で読み直させていたハーネスは、往復を 1 回減らせる。副作用としてコンテキスト消費は直に増えるため、上げるなら用途を絞る
- **`/skill-doctor` 追加**: スキル単位のコンテキストコストと呼び出し回数を出し、**一度も呼ばれていないスキル**を名指しする。スキル一覧のコンテキストバジェット（specs/claude/skills-and-commands.md §7）に対して、これまで `/doctor` の推定値しかなかった判断材料が実測ベースになる。v2.1.252 以降＋feature flag 取得が必要で、Remote Control 経由では使えない
- **`--append-subagent-system-prompt-file` 追加**: サブエージェント向け追記プロンプトをファイルから読む。コマンドラインに載らない長文の共通ルールを `-p` のバッチ実行に流し込める
- **組織ポリシーの読み込み状況が可視化**: `/status` と `claude doctor` に `Organization policy` 行。プロキシがエンドポイントを通していない等、**managed 設定が届かなかった理由**が出るようになった

**2) リファレンス側の挙動変更（changelog に載らない 3 件）**

- **`keybindingFlavor` が非推奨化**: 「効果なし」と明記され、単語系の編集ショートカットは**常に readline 流儀**になった。`Ctrl+W` は直前の空白まで削除（パスや `--flag=value` を一括削除）、`Alt+D` は単語末まで削除、単語境界は英数字の連なりで `_` `.` `/` が区切り。設定で `"classic"` に戻していたハーネスは、その指定が無効になった点を前提に置き直す必要がある
- **strict sandbox mode の適用範囲が縮小（v2.1.260 以降）**: `sandbox.allowUnsandboxedCommands: false` は **Claude が実行するコマンド**にのみ効き、ユーザーが `!` シェルモードで自分で打ったコマンドは既定でサンドボックス外で動く。シェルモードも covered なのは (a) バックグラウンドセッション、(b) `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` を設定した Linux セッション の 2 ケースのみ。**「strict sandbox にしておけばそのセッションの全コマンドが隔離される」という前提は成り立たない**
- **Read / Edit の deny ルールが Bash のリダイレクト先にも適用**: `> file` / `< file` の対象パスも deny ルールの判定に入るようになった。任意のサブプロセスには依然として効かないため、OS レベルの強制はサンドボックス側で組む

その他: ネストされた `.claude/skills/` は `/add-dir <サブディレクトリ>` で先読みできる（v2.1.257 以降）。リモート MCP サーバーを削除すると保存済み OAuth トークンとクライアント登録も削除される。`--add-dir` は `\\server\share` 等のネットワークパスを追加できない。クラウド環境の許可リストから `*.frame.claudeusercontent.com` を外してもアーティファクトは読める（他組織の公開アーティファクトを開く場合とローカル CLI / セルフホストランナーの設定時のみ必要）。

**3) Codex CLI 0.153.3 / 0.153.4 — GPT-6-Astra がバンドル既定モデルに**

- 0.153.1 の時点では「既定モデルを変えず、モデルピッカーにも出さないまま API 経由で設定できる」だったが、**0.153.4 で方針転換**し、Astra がモデルピッカーに露出し、**`model` を明示していない場合のバンドル既定モデル**になった。0.153.3 では Amazon Bedrock カタログ（Mantle / Runtime の global・US ルート）にも追加されている
- **ハーネス上の含意**: `config.toml` に `model` を書いていない Codex プロジェクトは、CLI を更新するだけで使用モデルが変わる。モデルを固定したいハーネスは `model` の明示を必須にする。前回巡回で「既定の挙動には影響しない」と記録した位置づけは**取り消し**

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.261 を追加
- `specs/claude/configuration.md` — `bashOutputMaxChars` / `taskOutputMaxChars` / `sandbox.allowUnsandboxedCommands` / `sandbox.excludedCommands` を追加、`keybindingFlavor` を非推奨として書き換え
- `specs/claude/skills-and-commands.md` — `/skill-doctor` を組み込みコマンドと §7 の診断・対処表に追加、ネストスキルの `/add-dir` 先読み、`--append-subagent-system-prompt(-file)` を追加
- `specs/claude/tools.md` — Bash 出力上限に `bashOutputMaxChars` / `taskOutputMaxChars`、deny ルールのリダイレクト適用を追記
- `specs/claude/mcp.md` — サーバー削除時の OAuth トークン・クライアント登録削除を追記
- `specs/codex/changelog.md` — 0.153.3 / 0.153.4 を追加
- `specs/codex/configuration.md` — `model` の既定を 0.153.4 のバンドル既定変更に合わせて書き換え
- `kb/update-history.md` — 本エントリ

## 2026-09-05 — 公式ドキュメント巡回

### 検出・更新

Claude Code は **v2.1.260**（2026-09-03）、Codex CLI は安定版 **0.153.2**（2026-09-03）へ更新。追跡中 49 URL のハッシュ比較で 31 件の変更を検出したが、GitHub / skills.sh / claude.com/plugins 等の HTML ページは動的要素の差分が大半で、実質的な中身は Claude Code v2.1.260 と Codex 0.153.1 / 0.153.2 に集中している。スキルエコシステム巡回（Phase 3.5）は前回巡回が 2026-09-01 で 7 日以内のためスキップ。

**1) Claude Code v2.1.260 — `/diff` の diff パネルと読み取りブロックの正式化**

- **`/diff` が diff パネルになった**: フルスクリーンレンダリング時、会話の横にパネルが開き Claude の編集に追随して更新され続ける。要件はフルスクリーン・git リポジトリ・端末幅 110 桁以上・v2.1.260 以降。**幅 144 桁以上なら Claude が編集を始めた時点で自動的に開く**ため、ワイド端末を使うハーネスでは何もしなくても差分が常時可視になる。パネル内の行をマウス選択すると次のプロンプトに添付される（「この行について」と聞く導線が短くなった）。新キーバインドコンテキスト `DiffPanel` と `app:cycleDiffBase`（既定 `Ctrl+X B`）ほか 5 アクションが追加
- **`permissions.blockReadsOutsideWorkingDirectories` が settings リファレンスに正式収載**: v2.1.257 で auto モード向けに入った設定が、**`bypassPermissions` を含む全権限モード**で効く正式な設定として文書化された。スコープが `Any file`（どれか 1 つのソースが `true` なら有効・解除不能）なので、**リポジトリのコミット済み設定でプロジェクト単位に読み取り範囲を締められる**。サンドボックス有効時はホームディレクトリ・マウントボリュームの読み取りも塞ぐため、`sandbox.filesystem.denyRead` にパスを列挙する運用の代替になる
- **v2.1.259 の「`Read()` deny ルールを Bash 引数へ適用」が巻き戻された**: `Read(./**/build/**)` 下で `npm run build` が全モードで拒否され、`cd … && grep` が auto モードでもプロンプトを出す実害があったため。前回巡回で「秘密ファイルを deny で守るハーネスの実効性が上がった」と記録した項目は**取り消し**。秘密ファイルの保護は `blockReadsOutsideWorkingDirectories` や sandbox の `denyRead` 側で組むのが妥当
- **managed 設定のパース失敗条件が細分化**: パースできない managed ソース（ファイル / drop-in / MDM plist / HKLM）は**他の admin ソースがポリシーを供給していても起動を拒否**する。一方、①ソース不在、②空ファイル（`{}` 扱い）、③HKCU の不正値（`/status` と `claude doctor` に注意表示のみ）は起動をブロックしない。`policyHelper` の `managedSettings` はさらに厳しく、修復後もスキーマ違反が残ればヘルパー実行全体が失敗扱いになる
- **ヘッドレスの機能追加**: `/advisor` のテキスト形式（`/advisor` / `/advisor <model>` / `/advisor off`）と `/reload-plugins` がヘッドレス（`-p` / Agent SDK）・デスクトップ・Remote Control で使えるようになった。**`-p` 実行のハーネスから advisor を切り替えられる**
- **サブエージェントの途中切れ継続**: 応答がストリーム途中で切れ、部分応答にテキストがありツール呼び出しが無い場合、実行を終了せず継続を促すようになった。長時間サブエージェントの取りこぼしが減る
- **`/cost` とステータスラインにプロンプトキャッシュミスの推定原因を表示**: ツール定義やシステムプロンプトの変更、TTL 超過のアイドル等。ハーネスの CLAUDE.md / MCP 定義を頻繁に書き換えるとキャッシュが飛ぶことを、実測で確認できるようになった

**2) クラウド環境の API クレデンシャルは Pro / Max 限定だった**

- 2026-08-31 巡回で記録した「クラウド環境に API クレデンシャルを保存できる」機能は、公式記述の更新で **Pro / Max プランのみ**であることが明示された。**Team / Enterprise では未提供**で、環境ダイアログに **API credentials** セクション自体が出ない
- 共有環境（Team / Enterprise）では引き続き秘密情報を置く先が環境変数しかなく、**利用者全員が読める**。「クラウド環境にシークレットストアができた」という前回の前提は、対象プランを限定して読み替える必要がある

**3) Codex CLI 0.153.1 / 0.153.2 — GPT-6-Astra**

- **0.153.1**: **GPT-6-Astra のモデルカタログをバックポート**。既定モデルを変えずモデルピッカーにも出さないまま、API 経由で明示指定すれば使える。ハーネス側で `model` を明示すれば試せるが、既定挙動には影響しない
- **0.153.2**: GPT-6-Astra の Fast ティア説明を「1.5x speed」から「**2x speed, increased usage**」へ修正。表示文言のみ
- 0.154.0 は alpha.3 まで進行（リリースノート本文は未公開）

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.260 を追加
- `specs/claude/configuration.md` — `permissions.blockReadsOutsideWorkingDirectories` の全権限モード化、`--permission-prompts` の CLI リファレンス収載、managed 設定パース失敗条件の細分化、クラウド環境 API クレデンシャルの Pro / Max 限定、`sandbox.filesystem.denyRead` からの相互参照
- `specs/claude/skills-and-commands.md` — `/diff` の diff パネル
- `specs/claude/hooks.md` — `PermissionRequest` の `permission_suggestions` と `updatedPermissions` の関係を明確化
- `specs/claude/agent-teams.md` — 停止させたサブエージェントの resume 規則、応答途中切れ時の継続
- `specs/codex/changelog.md` — 0.153.1 / 0.153.2 を追加
- `specs/codex/configuration.md` — `model` に GPT-6-Astra を追記

---

## 2026-09-04 — 公式ドキュメント巡回

### 検出・更新

Claude Code は **v2.1.259**（2026-09-02）、Codex CLI は安定版 **0.153.0**（2026-09-03）へ更新。追跡中 49 URL のハッシュ比較で 23 件の変更を検出。うち GitHub / skills.sh / claude.com/plugins 等の HTML ページはナビゲーション・動的要素の差分が大半で、実質的な中身は Claude Code v2.1.259 と Codex 0.153.0 に集中している。

**1) Claude Code v2.1.259 — MCP のガバナンス構造が変わった**

- **`allowedMcpServers` のスコープ変更（破壊的）**: **ユーザーが自分で追加したサーバーのみが対象**になった。従来 allowlist に載せないことで落としていた `managed-mcp.json` 由来のサーバーは、アップグレード後は allowlist 非掲載でもロードされる。**managed サーバーを止めるには `deniedMcpServers` へ移す必要がある**。組織配布ハーネスで allowlist を絞り込み手段として使っている場合は要見直し
- **managed 設定 `managedMcpServers` 追加**: 組織が HTTP / SSE の MCP サーバーを全ユーザーへ配布できる。エントリ形式は `.mcp.json` と同じだが、**ローカルコマンドを起動する `command` 形式はスキップされる**（配布経路でのコマンド実行を避ける設計）。`managed-mcp.json` をファイルで配る代わりに managed settings 経由で配れるようになった。2026-09-04 時点で公式 settings / MCP リファレンス未記載（changelog のみ）
- **`--permission-prompts none` 追加**: 無人ヘッドレスホスト向け。プロンプトが出るはずの操作を自動拒否する。アクティブな権限モード（auto を含む）の判定自体は従来どおり働くため、「auto で通るものは通し、迷ったら止める」CI 運用が組める。**`--dangerously-skip-permissions` を CI で使っているハーネスの、より安全な代替候補**
- **managed 設定のパース失敗が fail-closed に**: managed-settings ファイル・drop-in・MDM plist・HKLM 値がパースできない場合、従来は silently 無効化されていたが、**起動を拒否して原因のソース名を表示する**ようになった。managed 設定を配布する側は、壊れた JSON が全社の起動を止め得る点に注意
- **Bash の `Read()` deny ルール強化**: オプション値として渡されたファイル（`--ignore-revs-file=.env` / `-f.env` / `@file`）、`git diff` / `git grep` のファイルオペランド、`cd DIR && cat FILE` の複合コマンドをカバー。denied ファイルを含むディレクトリへの `grep -r` / `cp -r` は確認を求める。**秘密ファイルを deny で守るハーネスの実効性が上がった**
- **frontmatter `model:` の無視バグ修正**: コマンド / スキルの `model:` が対話セッションで無視されていた。モデル指定付きスキルを配るハーネスは v2.1.259 以降で意図どおり動く
- 同時セッションが互いの `~/.claude.json` を silently 巻き戻す問題を修正（ワークスペース信頼のリセット・MCP 状態消失）。複数 worktree 並列運用での地味な事故が減る
- **フッター PR / MR バッジの認証要件が明文化**: github.com は `GH_TOKEN` / `GITHUB_TOKEN` か `gh auth login` のトークン、GitHub Enterprise（`GH_HOST`）は `GH_ENTERPRISE_TOKEN` / `GITHUB_ENTERPRISE_TOKEN`、その他ホストは `gh auth login --hostname` のみ。`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` 設定時はステータスを一切チェックしない。従来ドキュメントにあった更新間隔（90秒/60秒）の記述は削除された
- `glab mr create/merge/close/reopen/note/update` を認識し折りたたみツールサマリに `MR !N` 表示。`claude plugin validate --json` 追加

**2) 公式 `sub-agents` ドキュメントに「Run every subagent on one model」節が新設**

v2.1.257 で追加された `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` の記述が独立節になり、**これまで specs/ に書いていた理解の一部が不正確だったことが判明**したため訂正した。

- `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` **のみ**を設定（`CLAUDE_CODE_SUBAGENT_MODEL` 未設定）した場合、サブエージェントはメイン会話のモデルで走り、**組み込み Explore の「Claude API では Opus 上限」は維持される**。上限まで上書きされるのは**両方を設定したとき**
- fork と `model: inherit` のサブエージェント実行スキルは、FORCE が有効でも常にメイン会話のモデルで動く
- 効いているかの確認方法は、サブエージェント実行中に `/tasks` を開いて各行のモデル名を見る

**3) Codex CLI 0.153.0 — プラグイン配布とコンテキスト管理**

- **プラグイン CLI がリモートマーケットプレイスに対応**（`list` / `install` / `remove`）。Claude Code の `claude plugin` + マーケットプレイスに相当する配布導線が Codex 側にも揃った。**両プラットフォームでプラグインを配るハーネス戦略が現実的になった転換点**
- **`features.context_management.experimental_mode`（既定無効）**: トークンバジェット方式のコンテキスト管理・history notes・`new_context` ツールが使えるようになる。ただし **Codex バックエンドを使う適格な ChatGPT Plus / Pro / Pro Lite セッション限定**で、**API キーセッション・カスタムプロバイダ・一時的な structured thread は除外**。常用前提にはできないが、長時間セッションの検証には価値がある
- **`tui.auto_recap = false`**: 自動リキャップを止めつつ手動 `/recap` を残せる。自動要約による文脈の作り替えを嫌うハーネスで有効
- **`tui.disable_paste_burst`**: トップレベル設定から `[tui]` 配下へ移動（旧キーもフォールバックとして有効）
- Vim モードの undo / redo（`u` / `Ctrl+R`）、TUI 履歴でのパッチ全体・完了コマンド個別表示
- Guardian 周りの整理: Full Access は確認のみのアクションでレビューをスキップ、User approval モードはバックグラウンドのスコアリングと prewarming をスキップ。レビュー履歴は compaction・再起動・fork をまたいで維持

**4) Codex `Interrupt` フックが公式 hooks ドキュメントへ収載**

0.150.0 で追加されリリースノートのみだった `Interrupt` の正式仕様が判明したため、specs/ と mapping/ を実仕様で埋めた。

- メインスレッドのアクティブターン中断時に走る。**アイドルスレッドとサブエージェントでは走らない**。`matcher` を書いても無視される
- 共通入力フィールドに加え `turn_id`（中断されたターンのID）と `permission_mode` を受け取る
- **既定タイムアウト 1 秒・設定可能範囲 1〜3 秒**（他イベントの既定 600 秒と大きく異なる）。async 実行時も同じ
- **中断の阻止やターン再開はできない**。出力は「終了コード 0 かつ無出力」か「任意の `systemMessage` を含む JSON」のみで、**プレーンテキスト出力は不正**
- 用途は中断の記録と、フックが始めた作業の後始末に限られる。Claude Code に対応イベントは無く、変換時は Codex 側限定機能として残す

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.259 追加
- `specs/claude/configuration.md` — `managedMcpServers` / `allowedMcpServers` スコープ変更 / `--permission-prompts none` / PR バッジ認証要件 / `prUrlTemplate` 文言 / GitLab MR コマンド認識 / `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` の Explore 上限に関する訂正
- `specs/claude/mcp.md` — `allowedMcpServers` スコープ変更と `managedMcpServers`
- `specs/claude/skills-and-commands.md` — FORCE 単独指定時の挙動を訂正
- `specs/claude/agent-teams.md` — FORCE の確認方法（`/tasks`）を追記
- `specs/codex/changelog.md` — 0.153.0 追加
- `specs/codex/configuration.md` — `Interrupt` の実仕様 / `tui.auto_recap` / `tui.disable_paste_burst` / `features.context_management.experimental_mode`
- `mapping/claude-to-codex.md` — `Interrupt` 行追加、対応イベント 12 種へ更新
- `mapping/shared-concepts.md` — `Interrupt` 行追加、フックイベント数を 12 へ更新

### スキルエコシステム巡回

`kb/skills/_index.md` の `last_patrol` が 2026-09-01（3日以内）のため Phase 3.5 はスキップ。

---

## 2026-09-03 — 公式ドキュメント巡回

### 検出・更新

Claude Code は **v2.1.257 / v2.1.258**（ともに 2026-09-01）、Codex CLI は安定版 **0.152.1**（2026-09-01、修正のみ）へ更新。追跡中 49 URL のハッシュ比較で 30 件の変更を検出したが、GitHub / skills.sh / learn.chatgpt.com 等の HTML ページはナビゲーション項目（`ChatGPT Work` 追加）の差分が大半で、実質的な中身は Claude Code v2.1.257 に集中している。

**1) v2.1.257 は今年でも屈指の「ハーネス影響が大きい」リリース**

- **`permissions.defaultMode` の scope 変更（破壊的）**: `auto` に加えて **`bypassPermissions` も project / local 設定からは有効にならなくなった**。`.claude/settings.json` に `bypassPermissions` を書いて配布していたハーネスは無効化される。user / managed 設定に置くか `--permission-mode` で渡す
- **`permissionExplainerEnabled` 設定と `Ctrl+E` コマンド解説を削除**。キーバインド `confirm:toggleExplanation` も同時に廃止。設定ファイルに残っていても無視される
- **`CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` 追加**: v2.1.251 で「すべてを上書き」から「既定値」へ弱まった `CLAUDE_CODE_SUBAGENT_MODEL` を、再び全サブエージェント・チームメイト・ワークフローエージェントへ**強制適用**できる。組み込みの Explore / Plan にも効き、Explore の「Claude API では Opus 上限」制約も上書きされる。**サブエージェントを安価なモデルへ寄せたいハーネスの決定打**
- **`permissions.blockReadsOutsideWorkingDirectories` 追加** + auto モードでの作業ディレクトリ外読み取りに初回確認プロンプト。auto モードに **Containment Escape ルール**（クラウドのメタデータ認証情報取得・egress 回避・テナント跨ぎは既定で自動承認しない）
- **`timeFormat` / `timeZone` 設定追加**: ターン終了時刻とトランスクリプトのタイムスタンプを 12/24時間・UTC・strftime パターンで制御。ログ突合を UTC 揃えしたいチームに有用
- **`allowManagedPermissionRulesOnly` の意味を明確化**: 「**設定ファイル由来**の権限ルールを managed に限定」であり、`--disallowedTools` とセッション中の `deny` / `ask` は設定リロード後も生き続けるようになった（従来は初回リロードで失われる不具合）
- **`/effort` に `s`（セッション限定）**、`claude agents` のキーバインド `Agents` コンテキスト追加、`/doctor` にサンドボックスマスク残骸の警告
- セキュリティ修正が厚い: プラグインが symlink 経由で自ディレクトリ外を読めた件、auto モードで複合コマンド／サブシェル内に `permissions.ask` が効かなかった件、Bash の `Read()`/`Edit()` deny が `< file` リダイレクトや `tac`/`egrep` に効かなかった件、Remote Control の同意プロンプトを Esc で閉じると同意扱いになっていた件

**2) Claude Fable 5.1 が正式リリース（v2.1.257）**

2026-09-02 巡回で「リファレンス先行記載」として記録していた内容が公式 changelog に掲載され、**Fable 5.1（`claude-fable-5-1`）が既定の Fable モデル**になった。1M コンテキスト、$10/$50 per Mtok（キャッシュ読み $0.25/Mtok）。`specs/claude/changelog.md` の該当節は「先行記載」から通常のまとめ節へ格上げ済み。`fable` エイリアス固定のハーネスは意図せず 5.1 に乗り換わる点は前回記載のとおり。

**3) hooks の `setMode` 制約を specs に追記**

公式 hooks ドキュメントが `setMode` の `bypassPermissions` について「**`destination` の指定に関わらず `defaultMode` として永続化されない**」を明記。併せて有効化条件（起動時に bypass が使える状態だったか）を `specs/claude/hooks.md` §6.3 に新規記載した。

**4) Codex は静か**

0.152.1 は Guardian（自動承認レビュー）がモデルメタデータ経由の Node REPL ポリシーを尊重する修正のみ。0.153.0 は alpha.6 まで進行中だがリリースノート本文が空でスペック反映対象なし。`learn.chatgpt.com/docs/hooks` はナビゲーション以外の差分ゼロ。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.257 / v2.1.258 追加、Fable 5.1 節を「先行記載」から格上げ
- `specs/claude/configuration.md` — `timeFormat` / `timeZone` / `permissions.blockReadsOutsideWorkingDirectories` / `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` / `CLAUDE_CODE_DISABLE_CFC_PROMPT` 追加、`permissions.defaultMode` の scope 変更、`permissionExplainerEnabled` 削除、`allowManagedPermissionRulesOnly` 改訂
- `specs/claude/hooks.md` — `setMode` の制約と `bypassPermissions` 非永続化を追記
- `specs/claude/skills-and-commands.md` — サブエージェントモデル優先順位に `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` を追記
- `specs/claude/agent-teams.md` — チームメイトにも `FORCE` が効くことを追記
- `specs/codex/changelog.md` — 0.152.1 追加

### スキルエコシステム巡回

`kb/skills/_index.md` の `last_patrol` が 2026-09-01 で 7 日以内のため Phase 3.5 はスキップ。

---

## 2026-09-02 — 公式ドキュメント巡回

### 検出・更新

Claude Code は **v2.1.252**（2026-08-31、修正のみ）、Codex CLI は安定版 **0.152.0**（2026-09-01）へ更新。追跡中 49 URL のハッシュ比較で 29 件の変更を検出したが、GitHub / skills.sh / learn.chatgpt.com 等の HTML ページはナビゲーション項目（`User lifecycle management` 追加）と Stars・installs の動的差分が大半。実質的な中身は下記 3 点。

**1) Claude Fable 5.1 と v2.1.255 がリファレンスに先行記載された — 今回最大の変更**

公式 changelog は v2.1.252 までだが、model-config / advisor / env-vars / cli-reference / claude-security / interactive-mode の各ページが **未リリースの v2.1.255 と Claude Fable 5.1** を前提に一斉改訂された。文面も「Fable 5」から「Fable models」へ横断的に一般化されている。

- **`fable` エイリアスの解決先が Fable 5.1 に変わる**（`ANTHROPIC_DEFAULT_FABLE_MODEL` 未設定時）。Fable 5 を使い続けるにはモデルID指定（`/model claude-fable-5` 等）が必要
- **user 設定の `model` 値が自動書き換えされる**: `claude-fable-5` / `claude-fable-5[1m]` かつ Anthropic API 直結なら、v2.1.255 初回起動時に `fable` / `fable[1m]` へ書き換えられ、起動時モデル行に `(auto-updated)` が一度出る。project / local / managed の値は不変
- **`availableModels` のバージョン接頭辞は後続モデルIDにも一致**する。`claude-fable-5` は Fable 5.1 も許可してしまうため、**Fable 5 だけに絞りたい組織は許可リストの見直しが必要**（Fable 5.1 のみなら `claude-fable-5-1`）
- ファミリーエイリアスの解決規則も改訂: 「常に最新版へ解決」ではなく「**許可リストが通常の解決先を許すならそのモデル、ブロック時のみ最新許可版へ置換**」
- `VERTEX_REGION_CLAUDE_FABLE_5_1`（v2.1.255）追加。Fable 5.1 は effort の既定値ホールドを持たない（Opus 5 と同じ）。advisor は Fable 5.1 メインなら Fable 5.1 のみ受理
- ハーネス影響: **モデルを `fable` エイリアスで固定しているハーネスは、意図せず Fable 5.1 に乗り換わる**。バージョンを固定したいならモデルIDで書く

**2) Codex 0.152.0 でプランニングツールが既定オフに — 破壊的既定変更**

`update_plan` ツールが既定で無効化され、`tools.update_plan.enabled = true` を明示しないと使えなくなった（#41744）。**プラン提示を運用ルールに組み込んだ AGENTS.md / Codex ハーネスは要見直し**。他に MCP ツール単位の `output_token_limit`（#41421）、MCP サーバー名に `:` `@` `/` `.` を許可（#41700）、app-server の `thread/shellCommand` タイムアウト設定（#41384）、Vim モードの `/` `?` 検索（#41586）。

**3) 細部の明文化**

- `StopFailure` フックの error 値に **`account_on_hold`** が追加（specs/claude/hooks.md の一覧は `overloaded` / `oauth_org_not_allowed` / `model_not_found` も欠落していたため併せて補完）
- `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` の除去対象が「Anthropic / クラウドプロバイダの認証情報」から「**Claude Code が認証情報と認識する任意の変数＋パッケージレジストリ URL に埋め込まれた認証情報**」へ拡大明記
- `autoCompactWindow` / `CLAUDE_CODE_AUTO_COMPACT_WINDOW` の実効値が**モデルのコンテキストウィンドウでも頭打ち**になることを明記
- `/tasks` のモデル・effort 表示要件は v2.1.243 ではなく **v2.1.242 以降**（effort は定義側が `effort` を設定している場合のみ併記）
- サンドボックスの `mask` / `network.tlsTerminate` / `credentials.allowPlaintextInject` が server-managed 設定経由なら承認対象、という記述が sandboxing 側にも追記（specs 側は v2.1.251 の記述で既にカバー済み）

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.252 追加、「ドキュメント先行記載（v2.1.255 / Fable 5.1）」節を新設
- `specs/claude/configuration.md` — `availableModels` / `autoCompactWindow` / `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB`
- `specs/claude/hooks.md` — `StopFailure` の error 値一覧を補完
- `specs/claude/skills-and-commands.md` — `/tasks` のモデル・effort 表示要件を修正
- `specs/codex/changelog.md` — CLI 0.152.0 追加
- `specs/codex/configuration.md` — `[tools]` セクション新設（`update_plan.enabled`）
- `specs/codex/mcp.md` — `output_token_limit`、サーバー名の使用可能文字

### スキルエコシステム巡回

`kb/skills/_index.md` の `last_patrol` が 2026-09-01 で 7 日以内のため Phase 3.5 はスキップ。

---

## 2026-09-01 — 公式ドキュメント巡回

### 検出・更新

Claude Code は **v2.1.251 のまま**、Codex CLI も安定版 **0.151.0** で据え置き（`0.152.0-alpha.7` まで進行中。リリースノート本文は依然として空）。追跡中 49 URL のハッシュ比較で 26 件の変更を検出したが、GitHub / skills.sh / learn.chatgpt.com 等の HTML ページの多くはナビゲーション改定と Stars・installs 表示の動的差分。**バージョンを伴わないドキュメント側の改訂**が今回の中身で、v2.1.251 で入っていたが未文書化だった挙動が一斉に明文化された。`llms.txt` と Claude / Codex の changelog ページはいずれもハッシュ変化なし。

**1) `modelSettings` 設定キーが正式収載された（settings-reference.md）— 今回最大の変更**

v2.1.251 の「`/effort` がモデルごとに effort を保存する」挙動の**保存先**が判明した。新設キー `modelSettings` は「モデル正規名 → `{ "effortLevel": ... }`」のオブジェクトで、`/effort low|medium|high|xhigh` や `/model` ピッカーの effort スライダ操作時に **user 設定へ自動で書き込まれる**。

- `effortLevel` は「保存済みレベルを持たないモデルに対する既定値」へ降格。同一ファイル内ではモデル別エントリが `effortLevel` より優先
- **ファイル間の解決はモデル単位**。「そのモデルのエントリまたは `effortLevel` を設定している最上位ファイル」が決めるため、managed の `effortLevel` は user 設定の保存済みレベルに勝つ
- キーはエイリアス・日付サフィックス・`[1m]`・プロバイダ固有 ID をすべて同じエントリに解決する。`/effort auto` は使用中モデルのエントリのみクリア
- ハーネス影響: **managed 設定で effort を統制している組織は挙動が変わらない**（`effortLevel` が引き続き勝つ）。一方、user 設定に `effortLevel` を書いて全モデル共通の既定にしていた運用は、`/effort` を一度使うとそのモデルだけ `modelSettings` に固定される

**2) サブエージェント／チームメイト／ワークフローエージェントのモデル優先順位が新順序で明文化された**

前回巡回で「changelog にのみ記載、公式ドキュメント未追随」と注記していた v2.1.251 の順序変更が、sub-agents / agent-teams / workflows / env-vars の 4 ページに反映された。新順序は **①呼び出し時の明示指定 → ②定義の `model:`（`inherit` は継承） → ③`CLAUDE_CODE_SUBAGENT_MODEL` → ④親のモデル**。

- あわせて**チームメイト定義の `model:` が split-pane モードでも使われる**ようになったことが明記された（従来は in-process 限定で split-pane は無視）。これはドキュメント上の初出
- `CLAUDE_CODE_SUBAGENT_MODEL` を設定しても**ビルトインの Explore / Plan は影響を受けない**
- `availableModels` でブロックされた場合のフォールバックは「選ばれたモデル」に対して行われ、`CLAUDE_CODE_SUBAGENT_MODEL` があれば同じ規則でまずそれが試される
- ハーネス影響: 環境変数で全サブエージェントを安価なモデルに寄せる運用は、**エージェント定義に `model:` を書いていると効かなくなる**。定義側の `model:` を意図的に外すか、明示指定に切り替える必要がある

**3) project / local 設定の `env` で禁止される変数が拡大した**

v2.1.251 の変更として changelog には 5 変数だけ挙がっていたが、実際の禁止対象は 3 カテゴリに整理されて公開された。①ファイル配置系（`CLAUDE_CONFIG_DIR` / `CLAUDE_CODE_TMPDIR` / `HOME` / `TMPDIR` / `TMP` / `TEMP` / `XDG_*`）、②セッション内容の書き出し系（`OTEL_LOG_RAW_API_BODIES` / `ENABLE_BETA_TRACING_DETAILED` / `BETA_TRACING_ENDPOINT`）、③起動・同期系（`CLAUDE_CODE_PROCESS_WRAPPER` / `CLAUDE_CODE_SYNC_SKILLS` / `CLAUDE_CODE_SYNC_PLUGINS` / `CLAUDE_CODE_PLUGIN_CACHE_DIR` / `CLAUDE_CODE_PLUGIN_SEED_DIR`）。落とされた変数は `claude --debug` に警告が出る。

- ハーネス影響: **リポジトリにコミットする `.claude/settings.json` の `env` にこれらを書いても黙って無視される**。テンプレート側でこれらを使っていないか確認済み（該当なし）

**4) 新規環境変数 3 つ**

- `CLAUDE_CODE_AUTO_BACKGROUND_WORKER_CHECKIN_SECONDS`（v2.1.248+）: バックグラウンドサブエージェントの確認リマインダー間隔。`1`〜`86400` の素の整数のみ受理し、それ以外は未設定扱い。未設定ならリマインダーなし
- `BETA_TRACING_ENDPOINT` / `ENABLE_BETA_TRACING_DETAILED`: 詳細ベータトレーシング。内容を含むスパン属性と `claude_code.hook` スパンを出す。project / local 設定では無視

**5) hooks の `updatedInput` が権限判定にも使われることが明文化された**

`PreToolUse` フックが返した `updatedInput` は、**権限ルールの評価と Bash の自動バックグラウンド化の可否判定にも使われる**（Claude が送った元の入力ではなく）。フックで書き換えた結果が権限ルールにマッチするかどうかを設計時に考える必要がある。あわせて `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` が hooks プロセスの環境からも変数を除去することが明記された。

**6) その他の細かい確定事項**

- **MCP の不正スキーマ除外は機能フラグ制**: 「リモート構成」という曖昧な表現が「Anthropic から取得する機能フラグ」と明記された。フラグ取得オフ／エアギャップ環境では除外が効かず 400 エラーになる。ルートレベル combinator の書き換えは別系統で従来どおり
- **`apiKeyHelper` の再実行条件**: キャッシュ寿命（既定 5 分）経過に加え、**API リクエストが `401` / `403` で失敗したとき**にも再実行される
- **managed 設定が読めない場合**: 他の admin ソースがポリシーを供給していなければ、claude.ai / Console 認証のセッションは起動時に終了する
- **Bash 自動バックグラウンド化**: パラメータ展開（`${VAR}`）を含む複合コマンドはパース不能扱いになり、末尾が `; exit "${PIPESTATUS[0]}"` のコマンドはタイムアウトで停止する
- **クラウド環境の権限**: Team / Enterprise では admin ロールを **Owner のみが保有し Admin は持たない**（前回巡回で「Admin / Owner」と記載していた箇所を訂正）
- **プラン別既定モデル**: Max / Team Premium / Enterprise / Anthropic API は Opus 5、Pro / Team Standard は Sonnet 5。従量課金 Enterprise という区別が消えた
- **`/design`** が公式 commands リファレンスに収載（必要バージョンは v2.1.233 ではなく **v2.1.234**）
- **Claude Security プラグイン**の Python 要件が 3.9.6 → **3.9** に訂正

**7) Codex: `mcp_tool` フックの実行・ライフサイクル仕様が公式収載された**

harness-harness は 0.148.0 のリリースノートから先行して `mcp_tool` を specs に収載していたが、今回公式 hooks ドキュメントが追いつき、実行時の挙動が確定した。既存の MCP 接続を使う（起動・再接続はしない）／エラー・サーバー不在・ツール利用不可では**ブロックしない**／同期実行でツール承認を要求せず他フックを誘発しない／タイムアウトはフックとサーバーの短い方／elicitation 待ちは算入しない／`SessionStart` は MCP 準備前に走りうるがセッションをブロックしない／**`SessionEnd` は非対応**。

**8) スキルエコシステム巡回（Phase 3.5、前回 2026-08-25 から 7 日経過）**

- anthropics/skills: **19 スキルで増減なし**、最終 push も 2026-08-21 のまま（172.8K stars）。openai/skills（deprecated）・openai/plugins（archive）も状況変化なし
- claude.com/plugins・agentskills.io は**ハッシュ変化なし**（仕様バージョン・採用 46 プラットフォームとも据え置き）
- skills.sh: find-skills 3.2M でトップ継続。**ベンダー公式スキルクラスタが台頭**し、open.feishu.cn が 24 スキル計 15.3M、microsoft/azure-skills が 14 スキル計 7.8M。個別スキルでは mattpocock 系が優勢だが組織単位の合計では逆転
- **microsoft/azure-skills を Tier B に新規追加**（分野カバレッジで空白だった「クラウド基盤」を埋める）。ただしベンダー固有色が強いため、Azure を使うプロジェクトのハーネス作成時にのみ提案する方針を `_index.md` に明記

### 更新ファイル

- `specs/claude/configuration.md` — `modelSettings` 新設、`effortLevel` の位置づけ変更、`env` 禁止変数の 3 カテゴリ整理、`apiKeyHelper` 再実行条件、新規環境変数 3 つ、managed 設定読み込み失敗時の挙動、`requiredMinimumVersion` の fail open、クラウド環境の権限（Owner のみ）、プラン別既定モデル
- `specs/claude/skills-and-commands.md` — サブエージェントのモデル優先順位を新設、`model` frontmatter の既定挙動、ビルトイン `claude` エージェント追加、`statusline-setup`/`claude-code-guide` の固定モデル明記、`/effort auto` と `/model` ピッカーの effort スライダ、`/design` の収載確認とバージョン訂正、Python 要件訂正
- `specs/claude/agent-teams.md` — チームメイトのモデル優先順位を新順序へ、定義の `model:` が split-pane でも有効に、`availableModels` フォールバックの記述更新
- `specs/claude/hooks.md` — `updatedInput` が権限判定・自動バックグラウンド判定にも使われること、`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` と hooks 環境
- `specs/claude/mcp.md` — 不正スキーマ除外の機能フラグ制を明記
- `specs/claude/tools.md` — パラメータ展開を含むコマンドの自動バックグラウンド化不可
- `specs/claude/changelog.md` — 最終更新日と v2.1.251 エントリ 3 件の追記
- `specs/codex/configuration.md` — `mcp_tool` ハンドラの実行・ライフサイクル仕様、`input` プレースホルダ展開規則
- `specs/codex/changelog.md` — 最終更新日
- `kb/skills/_index.md` — 巡回日、Stars / installs 更新、ベンダー公式クラスタ台頭の注記
- `kb/skills/recommended.md` — microsoft/azure-skills を Tier B に追加、分野カバレッジに「クラウド基盤」追加、agent-browser の installs 更新

---

## 2026-08-31 — 公式ドキュメント巡回

### 検出・更新

Claude Code は **v2.1.251 のまま**（changelog ページのハッシュ変化なし）、Codex CLI も安定版 **0.151.0** で据え置き（`0.152.0-alpha.4` まで進行中だがリリースノート本文は空）。追跡中 49 URL のハッシュ比較で 16 件の変更を検出したが、GitHub / skills.sh 等の HTML ページは動的差分（Stars・installs 表示）で実質変更なし。**バージョンを伴わないドキュメント側の改訂が今回の中身**で、実質 4 系統。`llms.txt` と Claude / Codex の changelog ページはいずれもハッシュ変化なし。スキルエコシステム巡回（Phase 3.5）は前回（2026-08-25）から 7 日以内のためスキップ。

**1) クラウド環境に API クレデンシャルが追加された（cloud-environments.md）— 今回最大の変更**

Anthropic ホスト型のクラウド環境に API キー / トークンを保存し、**Claude に値を渡さないまま**外部 API を呼べるようになった。Anthropic の agent proxy が、セッションの VM を出た後のリクエストに対して、登録ホスト向けにだけヘッダを付与する。鍵はセッションの環境変数にもファイルにも現れない。

- 従来の「クラウド環境には専用のシークレットストアが無いので秘密情報を置くな」という前提が変わった。ドキュメント側でも「What carries over from your setup」表の *Static API tokens and credentials → No* 行が *API keys and tokens for services Claude calls → Yes, as API credentials* に置き換わっている
- 前提条件が 4 つある: claude.ai 組織の admin ロール（Admin / Owner）／**既存の** Anthropic ホスト型環境（セルフホスト環境は非対応、新規作成ダイアログにも出ない）／API がインターネット到達可能／CMEK 未使用
- 登録は環境編集ダイアログの **API credentials** から 1 件ずつ。**編集不可**（変更は削除→再追加）、保存後は値を再表示できない。既定は `Bearer` 型で、`X-Api-Key` のようなヘッダ名・prefix なしにも変更可
- ネットワーク許可より優先される: クレデンシャルに列挙したホストは、環境の network access level が本来許可しない場合でも到達できる
- **クレデンシャルが付かないリクエスト**が明記された: GitHub（GitHub プロキシが認証）／`api.anthropic.com` と公開パッケージレジストリ 7 ホスト／**セットアップスクリプトからのリクエスト**（Claude Code が agent proxy に接続するのは setup script 実行後のため）
- 環境をアーカイブしても実行中セッションにはクレデンシャルが付いたまま残る

ハーネス設計上は「`curl` 等で当該ホストを叩く形」に限って有効で、鍵の値をスクリプト内で参照する用途には使えない。→ `specs/claude/configuration.md` §2.3 に新規サブセクション

**2) `permissions.additionalDirectories` がサンドボックスの書き込み可能パスに含まれることが明文化（settings-reference.md / sandbox.md）**

サンドボックス既定の書き込み可能範囲が「作業ディレクトリ＋`--add-dir` / `/add-dir`＋セッション一時ディレクトリ」から、**`permissions.additionalDirectories` を含む**形に改訂された。挙動変更なのか記述漏れの修正なのかは changelog に記載がないため判別できないが、`settings.json` にディレクトリを足すだけでサンドボックスの書き込み境界も広がる点はハーネス設計上見落としやすい。`sandbox.filesystem.allowWrite` を明示していないハーネスでは、`additionalDirectories` が実質的な書き込み許可になる。→ `specs/claude/configuration.md`

**3) `policyHelper` の失敗条件と失敗時挙動が明文化（settings-reference.md / managed-settings.md）**

「Helper failures」節が新設され、これまで曖昧だった失敗時の扱いが確定した。

- 失敗条件は 5 種: `path` の規則違反／`path` に通常ファイルが無い（**存在確認も `timeoutMs` の予算内**で行うため、応答しないネットワークマウントでも失敗する）／非ゼロ終了・タイムアウト・実行権限なし／stdout か stderr へ **1 MiB** 超（従来「1 MB」と書かれていた上限が MiB に訂正）／stdout が単一 JSON でない・修復不能なスキーマ違反
- **起動時の実行に失敗すると Claude Code は起動を拒否する**。対話セッション・`claude -p`・Agent SDK・バックグラウンドセッション・大半のサブコマンドが対象。これは意図的な設計と明記されたので、障害耐性が要るヘルパーは自前キャッシュから応答して `0` で終了させる必要がある
- バックグラウンド更新の失敗時は直前に成功したポリシーを維持。`policyHelper` の値自体が不正（裸のパス文字列、`timeoutMs` が最小値未満）ならドロップ扱いで、ヘルパーを実行せず残りの managed 設定で起動する
- `path` の型が「Windows ではドライブレターまたは UNC かつ `.exe` 終端」と厳密化された

→ `specs/claude/configuration.md`

**4) `agent_needs_input` 通知の発火条件拡大（hooks.md）**

`Notification` の `agent_needs_input` matcher が、agent view でのバックグラウンドセッション入力待ちに加え、**agent team のチームメイト用ターミナル設定の質問**でも（一定時間ユーザーが入力しないと）発火するようになった。**v2.1.248 以降**。agent teams を使うハーネスで、この通知をバックグラウンドエージェント専用として扱っていると誤検知する。→ `specs/claude/hooks.md` §2.3

**5) 環境変数 2 件を新規収載（env-vars.md）**

- `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS`: 記述が「最終ターン後の待機時間の上限」から「**連続アイドル待機時間**の上限」へ改訂された（デフォルト `600000`）。合計待機時間の上限ではないため、進捗が続く限り 10 分を超えて待つ。`-p` でバックグラウンドサブエージェント／ワークフローの結果を出力に含めるハーネスに効く
- `CLAUDE_CODE_DISABLE_BEDROCK_CONTENT_TYPE_GUARD`: 併せて収載

→ `specs/claude/configuration.md` §6

### 更新なしと判断したもの

- `commands.md` / `managed-settings.md`: 他ページへの相互リンク追加のみ
- `github.com/anthropics/skills`・`openai/skills`・`openai/plugins`・`skills.sh`・`agentskills.io`・`codex-plugin-cc`: Stars / installs 表示の動的差分のみ。Phase 3.5 はスキップ期間内
- Codex `0.152.0-alpha.1` / `alpha.4`: リリースノート本文が「Release 0.152.0-alpha.N」のみで内容不明。安定版昇格時に再確認する

### 更新ファイル

- `specs/claude/configuration.md`（クラウド環境 API クレデンシャル新設、`permissions.additionalDirectories`、`policyHelper`、環境変数 2 件）
- `specs/claude/hooks.md`（`agent_needs_input`）
- `specs/claude/changelog.md`・`specs/codex/changelog.md`（最終更新日）
- `kb/update-history.md`（本エントリ）

## 2026-08-30 — 公式ドキュメント巡回

### 検出・更新

Claude Code に **v2.1.251**（2026-08-28）がリリースされ、Codex CLI は安定版が **0.151.0**（2026-08-29）へ上がった。追跡中 49 URL のハッシュ比較で 39 件の変更を検出したが、うち大半は前回巡回（2026-08-29）でページキャッシュを更新しなかったことによる既反映分と、HTML ページの動的差分。実質的な新規変更は Claude Code のモデル切替フック導入と Codex 0.151.0 の 2 系統。`llms.txt` は見出し階層の再編のみでページ一覧に増減なし。スキルエコシステム巡回（Phase 3.5）は前回（2026-08-25）から 7 日以内のためスキップ。

**1) `PreModelSwitch` / `PostModelSwitch` フック新設（v2.1.251）— 今回最大の変更**

モデル切替をブロック・確認要求・注釈できる 2 イベントが追加された。設計上の特徴が 3 点ある。

- **matcher の評価対象が他イベントと異なる**。他は stdin JSON のフィールド（ツールイベントなら `tool_name`）だが、本イベントは `to_model` から導出した**正規名**に対して評価する。`opus` 等のエイリアス・日付付きID・Bedrock 等のプロバイダ固有IDはすべて同一の正規名へ解決されるため `claude-opus-5` 一つで全表記をカバーできる。正規名を判定できない場合（ゲートウェイ固有ID等）は matcher に関わらず全フックが走るため、ブロックするフックは `to_model` を必ず自前で確認する必要がある
- **タイムアウトの挙動が `PreToolUse` と逆**。`PreToolUse` はタイムアウトしたコマンドフックがツール実行を通すのに対し、`PreModelSwitch` はタイムアウトすると切替を**ブロック**する。既定タイムアウトは 30 秒で、`command` / `http` / `mcp_tool` ハンドラのみ利用できる（`prompt` / `agent` は不可）
- **切替コストが入力に載る**。`context_tokens` / `prompt_cache_warm` / `cache_ttl` / `estimated_cache_write_usd` / `pricing` により、切替前に再キャッシュコストを提示できる。`"ask"` を返せる（＝確認プロンプトを出せる）のは**対話セッションの `/model` のみ**で、`-p` / `/config` / `set_model` では拒否として扱われる

`PostModelSwitch` はブロックできない代わりに、切替後の次リクエストへ `additionalContext` を注入でき、CLAUDE.md を編集せずにモデル固有のガイダンスを与える用途に向く。ただし**次のプロンプト送信から 5 秒以内に完了しないと当該リクエストには載らない**。自動フォールバックやセッション再開時のモデル復元は `PostModelSwitch` にのみ届く（`PreModelSwitch` は発火しない）。→ `specs/claude/hooks.md` §2.6 新設、§6.2 入力フィールド表

**2) `SessionStart` に再開コストのフィールド追加（v2.1.251）**

`source` が `resume` / `fork` かつトランスクリプトに Claude の応答が 1 件以上ある場合に限り、`seconds_since_last_response` / `context_tokens` / `prompt_cache_likely_expired` / `estimated_cache_write_usd` が入力に加わる。放置していた会話を再開する際のコストを最初のリクエスト前に `systemMessage` で提示するフックが書けるようになった。→ `specs/claude/hooks.md` §6.2

**3) `CLAUDE_CODE_SUBAGENT_MODEL` の意味変更（v2.1.251）— ハーネス影響あり**

「すべてを上書き」から「サブエージェントの**既定**モデルを設定」へ変わり、**エージェント定義の `model:` と spawn 時の明示指定が本変数より優先される**ようになった。本変数でチームメイト／サブエージェントのモデルを一括固定していたハーネスは、エージェント定義の `model:` が意図せず勝つようになる。公式 agent-teams ドキュメントの優先順位表は 2026-08-30 時点で旧順序のままで未追随（changelog のみに記載）。→ `specs/claude/agent-teams.md`

**4) 設定・承認まわりの引き締め（v2.1.251）**

- project `.claude/settings.json` の `env` から `CLAUDE_CONFIG_DIR` / `CLAUDE_CODE_TMPDIR` / `TMPDIR` / `TMP` / `TEMP` を設定できなくなった
- サンドボックス TLS 終端・自前プロキシ経由・認証情報注入・サンドボックス隔離を弱める server-managed 設定、および managed / project 由来で認証系ヘッダを設定する `ANTHROPIC_CUSTOM_HEADERS` は、適用前にユーザー承認を要求する
- managed 設定の承認ダイアログは前回承認時からの差分だけを列挙するようになった
- セキュリティ修正が多い版でもある（権限チェック後のシンボリックリンク差し替え、プラグインコマンドのパストラバーサル、Grep / Glob がシンボリックリンク経由で `Read(...)` deny を適用しない、Bash 権限チェックが整数変数への算術式代入を自動承認、Workflow の `scriptPath` 事前読み込み）。→ `specs/claude/configuration.md`

**5) `/effort` のモデル別保存・`/cost` のキャッシュ行・`/usage` の Spend limit（v2.1.251）**

`/effort` が**モデルごとに**既定 effort を保存するようになり、モデル切替後も各モデルの設定が保持される。`/cost` にセッション単位のプロンプトキャッシュ行（ヒット率・ミス・再キャッシュトークン数・warm/cold）が加わり、同じ情報が `prompt_cache` オブジェクトとしてステータスラインスクリプトへ提供される。`/usage` には Spend limit バーと `rate_limits.spend_limit` フィールドが追加。`/radio` は Bedrock / Vertex / Foundry / AWS 上の Claude Platform とテレメトリ無効時でも使えるようになった。→ `specs/claude/skills-and-commands.md`

**6) Codex CLI 0.151.0（2026-08-29）**

オプション MCP サーバーのツール検出猶予期間が設定可能になった（設定キー名は公式 config reference に未収載）。**拡張が MCP ツールの結果をモデルに届く前に検査・置換できる**ようになり、Claude Code の `PostToolUse` に相当する介入点が MCP 結果に対して開いた。プラグインカタログがリポジトリ単位設定を合成し、不正な project marketplace があっても有効なプラグインを隠さなくなった。修正側では、`/cd` がサンドボックス制限を弱めない・モデル切替／フォールバック時にツール可否と reasoning effort が保たれる・ネストしたサブエージェントのトークンがルートゴール予算に算入される、が実務上効く。→ `specs/codex/changelog.md`

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.251 追加
- `specs/claude/hooks.md` — §2.6「モデル切替イベント」新設、§6.2 入力フィールド表（`SessionStart` の resume 系 4 フィールド、モデル切替イベント）、§3.1 ハンドラの作業ディレクトリのフォールバックと `$CLAUDE_MODEL` 不在の明記、stdout の JSON / プレーンテキスト判定規則、`timeout` 既定の引き下げ対象に `PreModelSwitch` を追加
- `specs/claude/configuration.md` — `env` キーの制限、managed 設定の承認要件
- `specs/claude/agent-teams.md` — `CLAUDE_CODE_SUBAGENT_MODEL` の優先順位変更
- `specs/claude/skills-and-commands.md` — `/effort` / `/cost` / `/usage` / `/radio`
- `specs/codex/changelog.md` — CLI 0.151.0 追加

### 変更なし

`specs/claude/mcp.md`（再接続・リトライ、不正スキーマ除外は前回巡回で反映済み）、`specs/claude/tools.md`、`specs/claude/best-practices.md`、`specs/codex/configuration.md` / `commands.md` / `mcp.md` / `best-practices.md`、`kb/skills/`（Phase 3.5 スキップ）、`mapping/`

---

## 2026-08-29 — 公式ドキュメント巡回

### 検出・更新

Claude Code に **v2.1.248**（2026-08-27）/ **v2.1.250**（2026-08-28）がリリースされた。Codex CLI は安定版が **0.150.1** のままで、GitHub 上に `0.151.0-alpha.7`〜`alpha.10` のプレリリースのみ（`specs/codex/` は更新不要）。追跡中 36 URL のハッシュ比較で 29 件の変更を検出し、うち実質的な仕様変更を含む 17 件を specs に反映。スキルエコシステム巡回（Phase 3.5）は前回（2026-08-25）から 7 日以内のためスキップ。`llms.txt` は見出し階層が再編されただけで、ページ一覧 202 件に増減なし。

**1) 制限モード `--restricted` / `CLAUDE_CODE_RESTRICTED`（v2.1.248）**

共有マシン上で評価ハーネスが `claude` を駆動する用途向けの新モード。コマンド・コードを実行する組み込みツールと `WebFetch` を削除し（`--tools` で個別に名指しした場合のみ復活、`default` プリセット経由では復活しない）、組み込みファイルツールをワーキングディレクトリ内に閉じ込め、managed 設定と `--settings` だけを読み、`bypassPermissions` を拒否する。環境変数は起動環境からのみ読まれ設定ファイルの `env` では無視される。→ `specs/claude/tools.md` §4.5 新設、`specs/claude/configuration.md` 環境変数表

**2) managed ソースの合成 `managedSourcesBehavior`（v2.1.242）**

公式ドキュメントが「Which managed source Claude Code uses」から「How Claude Code combines managed sources」へ改題され、`"first-wins"`（既定・従来挙動）と `"merge"` の 2 モードが明文化された。`"merge"` ではリストは結合、ロックは最も厳しい値、制限リスト（`availableModels` / `allowedMcpServers` 等）は最上位ソースの内容を丸ごと、最上位ソース限定キー（`apiKeyHelper` / `modelPicker` / `permissions.defaultMode` 等）は最上位のみ、という種類別の合成規則が適用される。self-hosted 環境ランナーイメージ内 managed ファイルの扱いもこの規則に一本化された。→ `specs/claude/configuration.md` §2.2・§2.3

**3) Artifact ツールのオン／オフ設計の変更（v2.1.242）**

`enableArtifact` がスコープ `User or managed` から **`Any file` のオフ専用ロック**に変わり、どのファイルの `false` でもオフにでき `true` はどこからもオンに戻せない。`disableArtifact` は非推奨となり `true` のみ尊重される。→ `specs/claude/configuration.md`

**4) `modelPricing` の正式収載（v2.1.242）**

これまで changelog のみだった managed 専用キーが settings リファレンスに収載。`multiplier`（0 超 1 以下）と `overrides`（モデルID → `input`/`output`/`cacheRead`/`cacheWrite`）を持ち、適用先は `/usage`・ステータスライン・SDK の `total_cost_usd`・`--max-budget-usd`・OTel コストメトリクス。組み込みモデルIDをキーにした行はそのモデルの全スナップショット／プロバイダ固有IDに適用される。→ `specs/claude/configuration.md`

**5) セッション間メッセージの可用性が「同一マシン」と「マシンまたぎ」で分離（v2.1.248）**

同一マシン内の `SendMessage` / `ListAgents` が Bedrock / AWS / Agent Platform / Foundry でも、機能フラグ取得オフでも使えるようになった（v2.1.248 以降が必要）。マシンをまたぐ相手は従来どおり Remote Control 接続＋claude.ai サインインが前提。あわせてソケットディレクトリの `/tmp/cc-socks-<uid>` フォールバック、`@` メンションによる受信側ファイル／MCP リソースの添付、サブエージェント発メッセージの返信先、Remote Control 接続時の `/list-agents` 秘匿、`crossSessionInbound` 不正値の警告＋`hold`/`refuse` 扱いが明文化。→ `specs/claude/agent-teams.md`、`specs/claude/configuration.md`

**6) エージェントチーム: 計画承認が「リードによるレビュー」ではなくなった**

発動条件が「プロンプトで計画承認を要求」から「**リードが plan モードのときに spawn されたチームメイト**」に変わり、承認は**リクエスト到着と同時に自動**で行われる。「テストカバレッジを含む計画のみ承認」といったプロンプトによる判断基準の制御は現行仕様では効かない。あわせてチームメイトのモデル決定順（`CLAUDE_CODE_SUBAGENT_MODEL` → spawn プロンプト → in-process なら定義の `model` → リードのモデル）と、サブエージェント定義のどの部分が表示モード別に適用されるかの対応表が明文化された（`model` は split-pane では使われない、body は in-process では追記・split-pane では置換、`mcpServers` は split-pane でのみ適用など）。→ `specs/claude/agent-teams.md`

**7) `Setup` フックの出力が破棄される仕様に**

`Setup` フックは決定制御なしのイベントへ移動し、**どの終了コードでも JSON 出力フィールド（`systemMessage` / `continue` / `additionalContext`）が破棄される**。従来ドキュメントは `additionalContext` でコンテキストに情報を渡せるとしていたが、現在は渡せない。`-p` では `--output-format stream-json --verbose` 時に `hook_response` イベントとしてのみ現れる。あわせて `once` が「初回の**成功**実行後に削除」（失敗・exit 2・タイムアウトなら残る）に、`async: true` の command フックには `timeout` が適用されない旨、`PreToolUse` の matcher が `EndConversation` 以外の全ツール（`Workflow` を含む）である旨、`ask` 時の出所ラベルが `[settings]` / `[plugin:<name>]` / `[skill]` に変わった旨が明文化。→ `specs/claude/hooks.md`

**8) MCP: claude.ai コネクタの配送経路と、入力スキーマ不正ツールの除外**

「How connectors reach Claude Code」が新設され、ターミナル／IDE／SDK（Claude Code 自身が取得）・クラウドセッション（リモートホストが渡す）・Desktop のローカル／SSH セッション（アプリがインプロセス `type: "sdk"` で配る）の 3 経路で効く制御が異なることが明文化。`disableClaudeAiConnectors` 等は 1 経路目にしか効かない。また入力スキーマが API の検査に落ちる MCP ツールを Claude Code 側で除外する仕組み（プロパティ名・JSON Schema draft 2020-12 の 2 検査）が追加された。再接続／リトライ規則も「切断後の再接続（最大 5 回）」「初回接続失敗（最大 3 回、WebSocket と認証エラーは除外）」「discovery リクエスト（最大 3 回）」に整理された。→ `specs/claude/mcp.md`

**9) 動的ワークフローの権限モデルと再開規則の全面改訂**

`claude -p` / Agent SDK では Workflow ツール呼び出しが通常の権限評価を通り、`Workflow` / `Workflow(<name>)` の allow ルール・auto モード分類器・bypass・`PreToolUse` フック・`--permission-prompt-tool` のいずれかで許可する必要がある。**「ワークフローのサブエージェントは常に `acceptEdits` で動く」という従来記述は撤回**され、サブエージェントの権限モード決定規則に従う。再開についても「完了済み／停止時実行中／失敗」の 3 分類と、失敗以降の全エージェント再実行、セッション終了時の引き継ぎ（`Move to background and exit`、`~/.claude/projects/` の保存結果と `claude --resume`）が明文化。あわせて Workflow ツール説明が約 5.7k → 約 1k トークンに縮小され、スクリプト作成リファレンスが同梱スキル `workflow-authoring` へ移動（v2.1.248）。→ `specs/claude/tools.md` §4.4 新設

**10) スキル: `--add-dir` 読み込みの前提条件と `$ARGUMENTS` の判定**

追加ディレクトリからの skills / commands / subagents の読み込みには `project` 設定ソースが有効であることが必要で、`--safe-mode` では 3 種とも読まれない。`strictPluginOnlyCustomization` と bare モードでは 3 種の扱いが異なる（commands は skills ロックでオフ・bare でも読まれない、subagents はポリシーの `agents` エントリでオフ・bare では全 `.claude/agents/` をスキップ）。`ARGUMENTS: <value>` の自動追記条件も「`$ARGUMENTS` が無い場合」から「**どのプレースホルダも引数を受け取らなかった場合**」に精密化され、引数値に含まれる `$1` / `$ARGUMENTS` はリテラル挿入される点も明記された。`claude plugin validate .claude/skills` で壊れた frontmatter を検出できる。→ `specs/claude/skills-and-commands.md`

**11) サブエージェント: description のトークン上限警告とフォールバックチェーン**

組み込み以外のサブエージェントの `description` 合計が 15,000 トークンを超えると起動時に警告が出る。`maxTurns` 到達時は出力が partial とマークされ resume で継続できる（v2.1.246）。`fallbackModel` チェーンがサブエージェントにも適用され、対象障害でチェーン順に切り替えて継続する（v2.1.247。従来はサブエージェントが終了していた）。→ `specs/claude/skills-and-commands.md`

**12) その他の v2.1.248 変更**

`experimental.cacheTtl`（エージェント frontmatter のプロンプトキャッシュ TTL）、`claude self-hosted-runner --client-label`、server-managed settings の読み込み失敗診断（`/doctor`・`/status`）、`/usage-credits`、`desktopSessionCleanupPeriodDays`、`/loop` のセルフペース／自律モードの常時提供化、`CLAUDE_CODE_TOOL_MEMORY_CGROUP_EXCLUDE` と Monitor のメモリ上限対象化（v2.1.246）、`--setting-sources` 除外時のサンドボックス構成の扱い（v2.1.246）、`settings.local.json` の worktree での配置（main チェックアウトのルート）と `/cd` による project 設定の再読込（v2.1.246）。→ `specs/claude/configuration.md`、`specs/claude/tools.md`、`specs/claude/skills-and-commands.md`

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.248 / v2.1.250 を追加
- `specs/claude/configuration.md` — `managedSourcesBehavior` / `desktopSessionCleanupPeriodDays` 追加、`modelPricing` / `enableArtifact` / `disableArtifact` / `crossSessionInbound` / `sandbox.*` 改訂、`CLAUDE_CODE_RESTRICTED` / `CLAUDE_CODE_TOOL_MEMORY_CGROUP_EXCLUDE` 追加、managed ソース合成と `settings.local.json` 配置規則を追記
- `specs/claude/tools.md` — §4.4 ワークフローの権限・再開、§4.5 制限モードを新設、メモリ上限の記述を更新
- `specs/claude/hooks.md` — `Setup` イベント追加と出力破棄、`once` / `timeout` / `PreToolUse` matcher / `ask` ラベルを改訂
- `specs/claude/agent-teams.md` — 計画承認、チームメイトのモデル決定順、定義の適用範囲表、セッション間メッセージの可用性を改訂
- `specs/claude/mcp.md` — 接続堅牢性の整理、入力スキーマ不正ツールの除外（§3.7）、コネクタ配送経路（§8.9.1）を追加
- `specs/claude/skills-and-commands.md` — `--add-dir` 読み込み条件、`$ARGUMENTS` 判定、サブエージェントの description 上限 / partial / フォールバック、`/cd` ほかコマンド行を更新
- `kb/update-history.md` — 本エントリ

## 2026-08-28 — 公式ドキュメント巡回

### 検出・更新

Claude Code に **v2.1.247**（2026-08-26）、Codex CLI に **0.150.0**（2026-08-26）/ **0.150.1**（2026-08-27）がリリースされた。公式ドキュメント 35 ページのハッシュ比較で 12 ページの変更を検出し、うち 9 ページ分を specs に反映。スキルエコシステム巡回は前回（2026-08-25）から 7 日以内のためスキップ。

**1) `SendFeedback` ツール / Claude 起草フィードバック（v2.1.247、ツール自体は v2.1.238+）**

Claude が Claude Code へのフィードバックレポートを起草し、**ローカルの `~/.claude/feedback/drafts/`** にキューする。ツールが呼ばれた時点では何も送信されず、ユーザーが `/feedback` のキューでレビューして送信を選ぶまで Anthropic には届かない。起草の契機は「ツールが繰り返し失敗した」「依頼に対応できなかった」「ミスを指摘された／自分で気づいた」「ユーザーがフィードバック提出を求めた」。

ハーネス設計上の含意は 2 つ。ひとつは**カードによる会話フローへの割り込み**で、既定 `notify` は 1 セッション最大 3 枚のカードをプロンプト上部に出す。自動化・無人ワーカーでは `feedbackDrafts: "quiet"` か `"off"` を選ぶのが素直。もうひとつは**トランスクリプト送信のトグル**で、キューからの送信では既定 `yes`（会話全体が Anthropic へ行く）、カードからの送信では常に含まれない。機密プロジェクトでは `feedbackDrafts: "off"` を managed settings で固定するのが安全側。

`feedbackDrafts` は user / managed のみ有効で、**project / local 設定からは読まれない**点に注意（プロジェクト側でリポジトリに置いても効かない）。非対話 `-p` / Agent SDK / クラウドセッション / Bedrock・AWS・Vertex・Foundry / ZDR 組織では、そもそもツールが提供されない。

**2) `spinnerTipsOverride` の構造化（v2.1.247）**

`tips` にオブジェクト形式（`id` / `text` / `cooldownSessions` / `priority`）と、外部 JSON を指す `tipsFile`、接頭辞 `label` が加わった。組織独自の Tips を組み込み Tips と同じローテーションに混ぜられる。スコープの扱いが独特で、**project / local 設定からはプレーン文字列の tips しか読まれない**（オブジェクト・`tipsFile`・`label`・`excludeDefault` は user / `--settings` / managed のみ）。チーム共通のリマインダをリポジトリにコミットする使い方だと、文字列形式に落とすか managed 配布に切り替える判断が要る。

**3) セッション間メッセージの表示がプレビュー化（v2.1.247）**

到着メッセージが会話に全文表示されなくなり、`› Message from @api-worker: ... (ctrl+o to expand)` の 1 行プレビューになった。**Claude 側は従来どおり全文を読む**ので挙動は変わらないが、人間がログを追う運用（マルチセッション協調のデバッグ等）では `Ctrl+O` か `--verbose` が必要になる。あわせて、外部からソケットへ投函する場合は **30 秒以内に完全な 1 行を送らないと切断される**ことが明記された。遅いコマンドの出力を投げるなら「先に取得してから接続」が正しい順序。

**4) キーバインドの追加と非 Latin レイアウト修正（v2.1.247）**

`chat:queueSubmit`（既定 `Ctrl+X Enter`）は「割り込まずキューに積む送信」で、Claude 作業中の追加指示をターン中断なしに渡せる。リスト操作に `select:pageUp` / `pageDown` / `first` / `last` が追加されたが、実際に効くのは `/skills` メニューのみ。また、Kitty キーボードプロトコル対応端末（Ghostty / Kitty / WezTerm / iTerm2）でキリル等の非 Latin レイアウト使用時に Ctrl ショートカットが発火しなかった問題が修正され、US 配列の物理位置でマッチするようになった。

**5) MCP のステータス表示と警告の整理（v2.1.238〜v2.1.247）**

`claude mcp list` / `get` の「接続を試みずに出る設定ステータス」が 3 種（`⏸ Pending approval` / `✘ Rejected` / `⊘ Disabled for this project`）に整理された。v2.1.238 より前は無効化済みサーバーにもヘルスチェック接続していた。設定警告に「複数スコープでの同名サーバー定義」（OAuth サインインがエンドポイント単位で保存されるため、プロジェクトごとに再サインインが要る）と「未設定の `${VAR}` 参照」（警告した上で未展開のままロードされる）が加わった。

`--strict-mcp-config` の挙動も明確になった。**v2.1.246 以降はロードしないプロジェクトスコープサーバーの承認待ちをスキップする**。それ以前は strict セッションでも承認待ちになり、バックグラウンドセッションが起動時に固まっていた。無人セッションのハーネスでは v2.1.246 を下限に置くのが安全。

**6) プラグインスキル名の接頭辞二重付与（v2.1.246 で修正）**

frontmatter の `name` が既にプラグイン接頭辞を含む場合（`name: my-plugin:fancy`）、v2.1.216〜v2.1.245 は `/my-plugin:my-plugin:fancy` のように二重化していた。v2.1.246 以降は重ねない。自作プラグインで接頭辞込みの `name` を書いている場合、対応バージョン幅によって表示が変わる。

**7) Codex `Interrupt` フック（0.150.0）**

アクティブなトップレベルターンが中断されたときに command / MCP ハンドラを実行できる新イベント。Codex のフックイベントは 0.133.0 で 6 → 0.148.0 で 11 → 0.150.0 で 12 に増えた。**公式 hooks ドキュメントには 2026-08-28 時点で未記載**で、根拠はリリースノート（#40511）のみ。中断時のクリーンアップ（ロック解放、一時ファイル削除、ステータス更新）をハーネスに組み込む余地ができた。あわせて、機能フラグの現行キーが `features.hooks` で `features.codex_hooks` は非推奨エイリアスであることを反映。

**8) Codex 0.150.0 のその他**

タスクの `@` メンション（他タスクの読み取り・作成・メッセージ送信をエージェントに依頼できる）、無名タスクの自動命名と `/rename` のタイトル提案、`/copy` のピッカー、`tui.keymap` による権限モードサイクルのバインド。**未信頼プロジェクトではプロジェクトレベルの `AGENTS.md` 指示が供給されなくなった**のはハーネス側の前提に関わる変更で、信頼していないリポジトリでは AGENTS.md が効かない。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.247 追加
- `specs/claude/tools.md` — `SendFeedback` をツール一覧に追加、§6 として詳細節を新設
- `specs/claude/configuration.md` — `feedbackDrafts`、`spinnerTipsOverride` の構造化、`CLAUDE_CODE_SEND_FEEDBACK`、機能フラグ note
- `specs/claude/skills-and-commands.md` — `/skills` の操作拡張、`/feedback` のドラフトキュー、`/keybindings` の追加バインドと非 Latin レイアウト、プラグインスキル `name` の接頭辞規則
- `specs/claude/mcp.md` — 設定ステータス 3 種、警告 4 種、認証失敗時のオリジン表示、`--strict-mcp-config`、Anthropic ホスト型コネクタ
- `specs/claude/agent-teams.md` — 到着メッセージのプレビュー表示、`/rename` の共有記録、ソケット投函の 30 秒制約
- `specs/codex/changelog.md` — 0.150.0 / 0.150.1 追加
- `specs/codex/configuration.md` — `Interrupt` フック（12 イベント）、`features.hooks` へのキー名更新、`tui.keymap` 節を新設

---

## 2026-08-27 — 公式ドキュメント巡回

### 検出・更新

Claude Code に **v2.1.246**（2026-08-25）がリリースされた。公式ドキュメント 34 ページのハッシュ比較で 12 ページの変更を検出し、うち 7 ページ分を specs に反映。Codex CLI は安定版 0.149.1 のまま更新なし（0.150.0 は alpha.13 まで進行中だがリリースノート本文が空）。スキルエコシステム巡回は前回（2026-08-25）から 7 日以内のためスキップ。

**1) `/goal` のアイドルチェックインに上限（v2.1.246）**

バックグラウンド作業がゴール評価を待たせている間、アイドルセッションから自動的に始まるチェックインが **ユーザーのプロンプト間で 1 ゴールあたり最大 3 回**に制限された。3 回目で「次のプロンプトまで停止する」旨を告知し、次のユーザーメッセージでさらに 3 回分が許可される。v2.1.236 で導入されたアイドルチェックインは上限がなく、無人セッションでの `/goal` は理論上永久にチェックインし続けたため、長時間の自律ループを設計するハーネスは**チェックイン頼みの継続が 3 回で止まる**前提に変える必要がある。

**2) `/permissions` に Auto mode タブ（v2.1.246）**

Auto mode 分類器ルールの閲覧・編集がダイアログから直接できるようになった。従来は拒否履歴のレビューのみで、ルール自体は設定ファイル経由だった。

**3) `disableDesktopLocalSessions`（Managed、v2.1.246）**

Desktop アプリでデバイス上の Code セッションを禁止し、SSH 越しのリモートホスト / クラウドのみに限定する管理者向けキー。**Claude Desktop 由来のポリシー（egress allowlist・ファイルシステムサンドボックス・MCP 制限）は admin ソースが存在すると Claude Code から無視される**ため、admin ソースが無かったデバイスに本キーを配布すると Desktop 由来ポリシーが効かなくなるという副作用がある。サードパーティ配備で要注意。

**4) サンドボックスのネットワーク許可プロンプトと hooks**

`PermissionRequest` フックは**サンドボックスコマンドのネットワークリクエスト**の権限プロンプトでは発火しない（ツール使用の権限要求のみ）。ネットワーク側のシグナルが必要なら `Notification` の `permission_prompt` タイプを使う（約 6 秒待機後に発火、ターミナルセッションでは v2.1.246 以降）。あわせて v2.1.246 で「Network request outside of sandbox」プロンプト待機中に `Notification` が発火しない不具合が修正された。

**5) 機能フラグ取得がクラウドプロバイダで既定オフ**

`DISABLE_GROWTHBOOK` 等の明示設定に加え、**Claude apps gateway 経由では常にオフ**、**Bedrock / Claude Platform on AWS / Google Cloud Agent Platform / Microsoft Foundry でも既定オフ**（ホストが `CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST` を設定した場合のみオン）と明文化された。一方 v2.1.246 で `/code-review` はこの制約から外れ、これらの環境でも Claude 自身がレビューを開始できるようになった。

**6) `keybindings.json` の仕様変更**

キー名が**大文字小文字非依存**になり、`K` は `k` と同一（Shift 併用は `shift+k` と明記が必要）。`wheelup` / `wheeldown` がマウスホイールイベントとして指定でき、既定で `scroll:lineUp` / `scroll:lineDown` にバインドされている。未知のアクション名のバインドはスキップされ既定バインドが維持される（従来はそのキーが黙って無効化されていた）。

**7) その他 specs 反映**

- `CLAUDE_CODE_DISABLE_BEDROCK_CONTENT_TYPE_DEFAULT`（Bedrock ストリーミングの `Content-Type` 欠落時のバイナリ解釈を止める）
- サブエージェントが `maxTurns` 上限で止まった場合、完了扱いではなく部分出力として返し `SendMessage` での継続を促す
- `/cd` 移動先のプロジェクト設定・hooks・`.mcp.json`・skills・agents が `--resume` を待たず即時反映

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.246 を追加
- `specs/claude/configuration.md` — `disableDesktopLocalSessions`、`CLAUDE_CODE_DISABLE_BEDROCK_CONTENT_TYPE_DEFAULT`、機能フラグ取得と初回セッションの注記
- `specs/claude/hooks.md` — `PermissionRequest` のサンドボックスネットワーク例外、`permission_prompt` の対象拡大
- `specs/claude/skills-and-commands.md` — `/permissions` の Auto mode タブ、`/goal` のアイドルチェックイン上限、`/keybindings` の仕様
- `specs/codex/changelog.md` — 最終更新日と巡回状況の注記

### specs 更新不要と判断したもの

- `skills.md` / `best-practices.md` / `workflows.md` — サンプルコードの文言変更のみ（React→Vue の例が JavaScript→TypeScript に差し替え）
- `llms.txt` — `_llms/` 配下に 11 言語版インデックスが追加されただけで、英語ドキュメントページの新規追加はなし
- `managed-settings.md` — managed-only キー一覧に Desktop local-session が加わった旨のみで `settings-reference` 側でカバー
- Codex 公式 changelog の 2026-08-25 エントリ — ブラウザ拡張 / Site tools (WebMCP) / クラウドブラウザサインインで ChatGPT 製品側の更新。CLI 仕様への影響なし

## 2026-08-26 — 公式ドキュメント巡回

### 検出・更新

Claude Code に **v2.1.243 / v2.1.245** がリリースされ、設定キー 4 種（`modelPicker` / `promptCacheTtl` / `subagentPromptCacheTtl` / `modelPricing`）とプロンプトキャッシュ TTL 系の環境変数 3 種が追加された。あわせて公式ドキュメント 32 ページのハッシュ比較で 13 ページの変更を検出し、突合の結果 **v2.1.234 で入っていた「利用上限リセット後の自動継続」（`autoContinueAtUsageLimit` / `/rate-limit-options`）が specs 未収載だった網羅性ギャップ**も解消した。Codex CLI は安定版 0.149.1 のまま更新なし。スキルエコシステム巡回は前回（2026-08-25）から 7 日以内のためスキップ。

**1) プロンプトキャッシュ TTL の設定分離（v2.1.242 以降）**

メイン会話とサブエージェント / ワークフローで TTL を別々に選べるようになった。サブエージェント・ワークフローエージェント・エージェントチームの in-process メイトはメイン会話とは別の TTL バケットに入るため、**Claude サブスクリプションでも既定は 5 分**という点が実務上のポイント。優先順位は `FORCE_PROMPT_CACHING_5M` > `CLAUDE_CODE_(SUBAGENT_)PROMPT_CACHE_TTL` > 設定キー > `ENABLE_PROMPT_CACHING_1H`。

**2) `modelPicker`（v2.1.242）**

`/model` ピッカーの行を自前の順序・ラベルで構成でき、`replaceBuiltInOptions: true` で組み込みラインナップを置き換えられる。スコープは `User or managed` で、**project / local では無視され、ラインナップのマージも行われない**。設定マージ規則の例外がこれで 3 キー（`fallbackModel` / `modelPicker` / `availableModels`）になった。

**3) 利用上限の自動継続（網羅性ギャップの解消）**

`autoContinueAtUsageLimit`（既定 `true`）と `/rate-limit-options` を specs に追加。本キーは `User or managed` スコープでありながら、user / `--settings` / managed のいずれも指定していない場合に限り project / local の指定が「オフ」として効く特殊な扱いを持つ。`Notification` フックの matcher にも `quota_auto_resume_fired` / `_stale` / `_disabled` が追加されている。

**4) WebFetch とサンドボックスのドメイン扱いの明確化**

サンドボックスは WebFetch の組み込み事前承認ドキュメントドメイン集合を継承しない（逆に WebFetch はサンドボックスの allowlist を読まない）。サンドボックスが解釈する `WebFetch(domain:...)` のワイルドカードは先頭 `*.` と裸の `*` のみ。

**5) `disableCommandPluginSources` の適用範囲拡大**

マーケットプレースの `headersHelper` コマンドも、本キーが明示的に `false` でない限りブロックされるようになった（managed 設定自身が宣言したマーケットプレースは例外）。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.243 / v2.1.245 を追加
- `specs/claude/configuration.md` — `modelPicker` / `promptCacheTtl` / `subagentPromptCacheTtl` / `autoContinueAtUsageLimit` / `modelPricing` を追加、キャッシュ TTL 系環境変数 3 種を追加、設定マージ例外の記述を刷新、`disableCommandPluginSources` の説明を更新
- `specs/claude/skills-and-commands.md` — `/rate-limit-options` を追加、`/usage`・`/status`・`/tasks` の説明を更新
- `specs/claude/hooks.md` — `Notification` matcher に `quota_auto_resume_*` 系と elicitation 系を追加
- `specs/claude/tools.md` — WebFetch の権限プロンプト選択肢とサンドボックスのドメイン扱いを刷新
- `specs/claude/agent-teams.md` — in-process チームメイトのプロンプトキャッシュ TTL を追記
- `specs/codex/changelog.md` — 巡回日と alpha 進行状況を更新

## 2026-08-25 — 公式ドキュメント巡回

### 検出・更新

**Claude Code は前回巡回（2026-08-24）以降まったく更新なし。** 最新版は v2.1.241 のまま（stable は 2.1.231）、公式ドキュメント 30 ページのコンテンツハッシュも全て一致した。一方 **Codex CLI は安定版 0.149.1 (2026-08-24) がリリースされ、`codex mcp-server` が非推奨**という harness-harness の Claude⇔Codex 連携方針に直接影響する変更が入った。あわせてスキルエコシステム巡回（前回 2026-08-18、7 日経過）を実施した。

**1) `codex mcp-server` の非推奨化（Codex CLI 0.149.1）**

公式 changelog の記載は「`codex mcp-server` は非推奨。Codex app server を使うこと。Claude Code から Codex を使う場合は Codex plugin for Claude Code を使うこと」。移行先が用途別に 2 つある点が重要:

- **`codex app-server`**: JSON-RPC 2.0。`--listen stdio://`（既定、改行区切り JSON）/ `ws://` / `unix://`。`thread/start`・`thread/resume`・`thread/fork`・`thread/list`・`thread/archive`、`turn/start`・`turn/steer`・`turn/interrupt`、`model/list`、`command/exec`、`fs/readFile`・`fs/writeFile` などを提供。認証・会話履歴・承認・ストリーミングイベントまで扱える、プロダクト組み込み向けの深い統合インタフェース
- **[openai/codex-plugin-cc](https://github.com/openai/codex-plugin-cc)**: Claude Code 利用者向けの公式プラグイン（32.2K stars）。`/codex:review`・`/codex:adversarial-review`・`/codex:rescue`・`/codex:transfer`・`/codex:status`・`/codex:result`・`/codex:cancel` と `codex:codex-rescue` サブエージェントを提供

これまで `docs/codex-plan.md` / `mapping/codex-to-claude.md` は `codex mcp-server` を「Claude から Codex を呼ぶブリッジ候補」として扱っていたが、その前提が崩れた。**クロスレビュー運用の第一候補を codex-plugin-cc に変更**した（`/codex:review --background` → `/codex:status` → `/codex:result` なら Claude 側の作業をブロックせずレビューを回せる）。

**2) スキルエコシステム巡回（Phase 3.5）**

| 対象 | 変化 |
|------|------|
| anthropics/skills | 169.9K → **171.3K stars**。19 スキルで増減なし。2026-08-18 に `claude-academy-guide` → **`academy-guide`** へリネーム（#1605）、2026-08-21 に claude-api スキルへ **Python SDK 0.x → 1.x アップグレードガイド**追加（#1623） |
| claude.com/plugins | 変化なし（Frontend Design 1.134M / Superpowers 1.009M で首位・2 位継続） |
| skills.sh | find-skills 3.0M → **3.1M**、agent-browser 689.0K → **721.0K**。mattpocock 系 6 本の top10 占有継続で顔ぶれ変動なし |
| agentskills.io | 46 プラットフォームで据え置き。仕様変更なし |
| openai/skills, openai/plugins | 凍結状態のまま変化なし |
| **openai/codex-plugin-cc** | **新規追跡開始**。Tier A に追加 |

`recommended.md` の Tier B にあった `claude-academy-guide` を `academy-guide` にリネーム、Tier A に `codex-plugin-cc` を追加（分野カバレッジに「エージェント間連携」を新設）。

### 更新ファイル

| ファイル | 内容 |
|----------|------|
| `specs/codex/changelog.md` | CLI 0.149.1 (2026-08-24) を追加。最終更新日を更新 |
| `specs/codex/mcp.md` | §5 を全面改稿。`codex mcp-server` 非推奨の明記と、移行先 A（`codex app-server`）/ 移行先 B（codex-plugin-cc）を追記。§6 比較表のサーバーモード行を更新 |
| `specs/codex/commands.md` | `codex mcp-server` 行に非推奨を明記、`codex app-server` 行を新規追加 |
| `mapping/codex-to-claude.md` | §7 MCP 対応表と §12.5 を更新。Claude→Codex は codex-plugin-cc、Codex→Claude は `claude -p` ラッパー / カスタム MCP、と方向別に整理 |
| `mapping/shared-concepts.md` | §3 MCP 比較表のサーバーモード行を更新 |
| `kb/skills/_index.md` | 巡回日・各サイトの数値更新。codex-plugin-cc を参照先に追加。Claude⇔Codex 連携の入口変更を「巡回時の注意」に追記 |
| `kb/skills/recommended.md` | Tier A に codex-plugin-cc 追加、`academy-guide` にリネーム、分野カバレッジ更新 |
| `kb/skills/sources.md` | codex-plugin-cc と Codex app server Docs を参照先に追加 |

### 更新不要と判断したもの

- **Claude Code 全般**: v2.1.241 から更新なし。llms.txt・settings・hooks・skills・mcp・agent-teams・best-practices・commands・sub-agents・tools-reference・env-vars・cli-reference・plugins・workflows・interactive-mode・model-config・output-styles・sandboxing・settings-reference・managed-settings の全ハッシュが前回と一致
- **Codex 0.150.0 系**: alpha.7 まで進行中だがリリースノート本文が空で公式 changelog にも未掲載。収載対象なし

---

## 2026-08-24 — 公式ドキュメント巡回

### 検出・更新

**Claude Code は v2.1.240 / v2.1.241 がリリースされたがいずれも「バグ修正・安定性改善のみ」で新機能なし。** 一方、公式ドキュメント側で `model-config.md` / `output-styles.md` / `sandboxing.md` が更新され、これまで changelog 経由でしか裏取りできていなかった内容がドキュメント本体に反映された。この機会に specs 側の effort 関連の記述精度を上げ、未収載だった `/design` スキルを追加した。Codex CLI は安定版 0.149.0 のままで更新なし。

**1) Claude Code v2.1.240 / v2.1.241**

公式 changelog の記載は両版とも `Bug fixes and reliability improvements` の一行のみ。個別項目の記載がないため、その旨を明記して収載した。

**2) `effortLevel` の記述精度向上（specs/claude/configuration.md）**

従来 `low` / `medium` / `high` の3段階としか書いていなかったが、`model-config.md` の更新版と `settings-reference.md` の突合で以下が判明したため全面的に書き直した:

- 設定ファイルで指定できるのは `low` / `medium` / `high` / `xhigh` の4段階。`max` はセッション限定（`CLAUDE_CODE_EFFORT_LEVEL` 経由を除く）、`ultracode` は別キー
- 優先順位は `CLAUDE_CODE_EFFORT_LEVEL` > 設定 > モデル既定。スキル / サブエージェント frontmatter の `effort` はセッションレベルのみ上書きし環境変数は上書きしない
- Managed 設定に置いても強制ではなく既定値にすぎない（ハーネス設計上の重要な注意点）
- モデル別対応レベルの差（Opus 4.6 / Sonnet 4.6 は `xhigh` なし。未対応レベルは直下にフォールバック）

**3) 組織 effort 上限（v2.1.195）を新規収載**

Enterprise の admin コンソールからカスタムロール単位・モデル単位に最大 effort レベルを設定できる機能。設定キーではないため settings-reference の突合では検出できず、今回のドキュメント更新で発見した。`json` / `stream-json` 出力やバックグラウンドエージェントでは**無警告で丸められる**点は自動化ハーネスにとって重要。

**4) `/design` スキルを収載（specs/claude/skills-and-commands.md）**

Claude Design のアートボードワークフローを CLI / Desktop に持ち込むバンドルスキル（リサーチプレビュー、v2.1.233 以降）。公式 commands リファレンスには未収載で、whats-new Week 34 が一次情報。従来 specs には `/design-sync` と `/design-login` しかなく、本体スキルが抜けていた。

**5) 差分なしを確認したページ**

`output-styles.md`（Concise は v2.1.237 収載済み）、`sandboxing.md`（ワイルドカード read-deny は v2.1.236 収載済み）、`llms.txt`（whats-new の週次エントリ追加のみで新規ドキュメントページなし）、および settings / hooks / skills / mcp / agent-teams / commands / sub-agents / tools-reference / env-vars / cli-reference / plugins / workflows / interactive-mode / cross-session-messaging / managed-settings（MD5 一致）。

**6) Codex CLI**

公式 changelog（learn.chatgpt.com/docs/changelog）は MD5 一致で更新なし。GitHub リリースは安定版 rust-v0.149.0（2026-08-20）のままで、0.150.0 は alpha.7 まで進行中だがリリースノート本文が空のため収載対象なし。

**7) Phase 3.5（スキルエコシステム巡回）はスキップ**

`kb/skills/_index.md` の `last_patrol` が 2026-08-18 で7日以内のため、スキル定義通りスキップした。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.241 / v2.1.240 を追加
- `specs/claude/configuration.md` — `effortLevel` を全面改訂、組織 effort 上限を追加
- `specs/claude/skills-and-commands.md` — `/design` を追加
- `specs/codex/changelog.md` — 最終更新日と 0.150.0 の進行状況を更新
- `kb/update-history.md` — 本エントリ

## 2026-08-23 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.239（2026-08-21）の収載に加え、公式設定ドキュメントの再編を機に settings キーの網羅性ギャップ 44 件を解消し、未収載だったツールリファレンスを新規作成した。** Codex CLI は安定版 0.149.0 のままで更新なし。

**1) 公式設定ドキュメントの 3 分割（2026-08-22 頃）**

`settings.md` が「設定の変え方・スコープの選び方・値の解決順」のガイドに絞られ、以下が分離された:

- `settings-reference.md` — 全 210 キーの網羅リファレンス（**以後キー網羅性の正はここ**）
- `settings-example.md` — 開発者 / チーム / 組織向けの貼り付け用サンプル
- `managed-settings.md` — OS 別の配布手順と適用確認

この網羅リファレンスと `specs/claude/configuration.md` を全キー突合した結果、**44 キーが未収載**であることが判明したため全て追加した。UI 系（`theme` / `tui` / `viewMode` / `verbose` / `autoScrollEnabled` / `syntaxHighlightingDisabled` / `diffTool` / `externalEditorContext` / `awaySummaryEnabled` / `terminalTitleFromRename`）、通知・Remote Control 系（`preferredNotifChannel` / `inputNeededNotifEnabled` / `agentPushNotifEnabled` / `remoteControlAtStartup` / `disableRemoteControl` / `disableAgentView`）、プラグイン系（`enabledPlugins` / `pluginConfigs`）、そして**ハーネス統制に直結する Managed 系**（`strictPluginOnlyCustomization` / `disableSideloadFlags` / `disableCommandPluginSources` / `policyHelper` / `processWrapper` / `forceLoginGatewayUrl` / `sshConfigs` / `sshHostAllowlist` / `browserExternalPageTools` / `disableBrowserExternalNavigation`）が含まれる。

**2) 未収載のフックイベント 2 件**

`specs/claude/hooks.md` に `UserPromptExpansion` と `PostToolBatch` が欠けていた。

- `UserPromptExpansion` — ユーザーが `/skillname` と**直接タイプした**コマンドの展開直前に発火。`PreToolUse` の `Skill` matcher は Claude がツールを呼んだ時にしか発火しないため、**直接入力の経路はこのイベントでしか捕まえられない**。特定コマンドの直接起動をブロックする、特定スキルにコンテキストを注入する、といったハーネス設計に直結する
- `PostToolBatch` — 並列ツール呼び出しのバッチ全体が解決した後に**正確に 1 回**発火。`PostToolUse` は並列時に同時多発するため、バッチ単位で 1 度だけ検証・コンテキスト注入したい場合はこちらが正しい。`tool_response` の形が `PostToolUse` と異なる点（モデルが見る `tool_result` のシリアライズ）に注意

**3) `specs/claude/tools.md` を新規作成**

`tools-reference.md` の内容が specs/ に一切収載されていなかった。**ツール名は権限ルール・サブエージェント定義の `tools`/`disallowedTools`・フックの matcher・`--allowedTools`/`--tools` で完全一致文字列として使われる**ため、ハーネス設計の基礎資料として欠かせない。全 44 ツールの一覧（権限プロンプトの要否付き）に加え、以下の落とし穴を収載した:

- **フックでシェルコマンドを検査する際は `Bash|PowerShell` でマッチする必要がある**（`Bash` だけでは不十分）
- `Read` の deny ルールにマッチするパスは Edit / Write も拒否され、Bash のファイルコマンド（`cat`/`head`/`tail`/`sed` 等）にも適用される
- Bash での閲覧（`cat`/`head`/`sed -n`/`rg` 等を単一ファイルにパイプなしで）は read-before-edit を満たす
- 終了コード 1 が「正常な否定」として扱われるコマンド一覧
- 自動バックグラウンド化されないコマンド（`sleep` 始まり / `git` を含む / パース不能な複合コマンド）
- Task 系ツールが Opus 4.8 / Sonnet 5 / Fable 5 以降で既定非提供（`CLAUDE_CODE_ENABLE_TODO_TOOLS=1` 等でオプトイン）
- WebSearch のセッション上限 200 回（サブエージェント合算、無効化不可）
- `EndConversation` は権限プロンプトも `PreToolUse` フックも走らず、**deny/ask ルールでブロックできない**

**4) v2.1.239 の主な変更**

Windows でセッション間メッセージが利用可能に。`ListAgents` が自セッション名を返しライブのチームメイトも列挙するようになった（従来は到達可能なチームメイトが不在に見えた）。`keybindingFlavor: "readline"` が単語系キー（Alt+F / Alt+D / Ctrl・Option+→）も Bash 準拠に拡張。`/goal` の長時間バックグラウンド作業チェックインが 30 分固定から段階的バックオフに。エージェント・スキル・コマンドの `.md` が UTF-8 BOM で始まると黙って無視される問題、`claudeMdExcludes` が symlink 化された `.claude/rules` を除外できない問題、`PreToolUse` で遅延させたツール実行が OpenTelemetry のトレースを分断する問題などを修正。

**5) 未収載だったスラッシュコマンド 2 件**

`/artifacts`（Artifact 一覧・添付・リンクコピー、v2.1.208+）と `/auto-mode-setup`（プロジェクトと直近セッションから `autoMode.environment` を生成、Pro/Max/Team かつ v2.1.228+）を追加。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.239 追加
- `specs/claude/configuration.md` — settings キー 44 件追加、公式ドキュメント 3 分割の注記
- `specs/claude/hooks.md` — `UserPromptExpansion` / `PostToolBatch` をイベント一覧・入力フィールド表・詳細セクションに追加
- `specs/claude/skills-and-commands.md` — `/artifacts` / `/auto-mode-setup` 追加
- `specs/claude/tools.md` — **新規作成**
- `kb/update-history.md` — 本エントリ

### スキップ

- Phase 3.5（スキルエコシステム巡回）: `kb/skills/_index.md` の `last_patrol` が 2026-08-18 で 7 日以内のためスキップ
- Codex CLI: 安定版は 0.149.0（2026-08-20）のまま。0.150.0 系は alpha のみで未反映。`learn.chatgpt.com/docs/changelog` にも新規安定版なし

---

## 2026-08-22 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.238（2026-08-20）と Codex CLI 安定版 0.149.0（2026-08-20）を収載。**

Claude Code v2.1.238 でハーネス設計に効く追加は 2 点。

- **`keybindingFlavor`**: `"readline"` で Ctrl+W が Bash 同様「直前の空白まで削除」になる。既定 `"classic"` は従来動作。テンプレートの既定は変更せず、ユーザー好みの設定項目として configuration.md に収載
- **プラグインマーケットプレースの `headersHelper`**: url マーケットプレース／カタログエントリで、カタログ・同一オリジンアーカイブ取得用の HTTP ヘッダをコマンドで動的生成できる。カタログエントリ側は install / update 時のみ実行され、実行前にコマンドが表示され `[y/N]` 確認が入る。社内マーケットプレースを短命トークンで保護する構成が組めるようになった

加えて `claude self-hosted-runner` に `--defer-shutdown-max-min`（SIGTERM 後もアタッチ中セッションを指定分数まで処理）と `--proxy-authorization-command` / `--proxy-authorization-file`（接続ごとに新規発行の `Proxy-Authorization` を要する egress プロキシ対応）が追加された。

**`/goal` のクリア条件を specs に明文化。** llms.txt の説明文変更を追って `goal.md` を突合したところ、specs 未収載の挙動が判明した。ゴールは①条件達成、②評価モデルが達成不能と判断、③**ユーザーが直さない限り解消しないエラー**でのターン失敗、④`/goal clear` でクリアされる。③に該当するのは認証失敗（Claude Code 自身が認証情報を管理している場合のみ。Desktop / VS Code 拡張 / クラウドセッションはホストが復旧するためゴール維持）・クレジット枯渇・auto-compaction でも解消できないコンテキストあふれ・利用不可モデルの 4 種のみで、レート制限やサーバー過負荷ではクリアされない。`/goal` を長時間の自律ループに使うハーネスでは、この 4 条件が実質的な停止点になるため skills-and-commands.md に収載した。

**Codex CLI 0.149.0（安定版）。** 前回巡回時は alpha のみだったが安定版が出た。

- **`codex agents`**: タスクの検索・開始・オープン・リネーム・停止を行う対話的ダッシュボード。ショートカット設定可
- **`codex queue`**: 既存のローカル / リモートセッションへメッセージを送り込む。アイドルセッションを確実に起こし、名前重複時は最新セッションを優先。Claude Code の `SendMessage`／セッション間メッセージングに相当する機能が Codex 側にも揃った
- TUI に `/cd`・`/pwd`・`/cwd`、Vim 編集に文字置換と `cw` / `c$` / `cc`
- `codex doctor` がエンドポイント保護・ネットワーク/プロキシ障害・デスクトップアプリ状態・アップデート接続性・Windows サンドボックスまで診断
- SDK から CLI config オーバーライドをそのまま渡せるようになり、推論努力度 `max` / `ultra` を選択可能に。スキルカタログのトークンバジェットも設定可能化
- 修正: resume / fork したスレッドが現在の既定へ暗黙にフォールバックせず、元のアクティブな権限プロファイルを復元するようになった（権限プロファイル前提のハーネスでは挙動が変わる）

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.238 追加
- `specs/claude/configuration.md` — `keybindingFlavor`、`<marketplace>.headersHelper`、self-hosted-runner の新フラグ 2 件
- `specs/claude/skills-and-commands.md` — `/goal` のクリア条件を明文化
- `specs/codex/changelog.md` — 0.149.0 追加
- `specs/codex/commands.md` — `codex agents` / `codex queue` / `/cd` / `/pwd` / `/cwd`、`codex doctor` の診断拡張
- `specs/codex/configuration.md` — `model_reasoning_effort` の `max` / `ultra`、SDK config オーバーライド、スキルカタログのトークンバジェット

### 更新なし

- スキルエコシステム巡回（Phase 3.5）は `kb/skills/_index.md` の `last_patrol: 2026-08-18` が 7 日以内のためスキップ
- llms.txt の差分は大半がページ説明文のリライトと `whats-new` 週次ページ（w30 / w32）の遡及追加で、specs 影響なし
- Codex の 0.150.0-alpha 系はプレリリースのため specs 未反映

---

## 2026-08-21 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.236（2026-08-19）/ v2.1.237（2026-08-20）を収載。**

v2.1.236 でハーネス設計に効く追加は 3 点。

- **`ANTHROPIC_DEFAULT_MODEL`**: 新規セッションの既定モデルを指定する環境変数。既存の `ANTHROPIC_MODEL` との違いは「`/model` で保存した選択が本変数より優先され続ける」点で、`ANTHROPIC_MODEL` は起動のたびに変数側へ引き戻す。**組織や個人の既定を決めつつユーザーの上書きを尊重したい場合はこちら**を使う。`enforceAvailableModels` 有効時や `availableModels` で除外されるモデル、`default` / `inherit` / `opusplan` / `haiku` 指定時は無視される
- **`SendMessage` の `notify_when_idle`**: 同一マシン上の他セッションに「次にアイドルになったら一度だけ通知して」と頼めるワンショット通知（macOS / Linux）。**セッション間協調でポーリングループを書く必要がなくなる**ため、並列 worktree 運用と相性が良い
- **サンドボックス（macOS）のワイルドカード read-deny 強化**: `**/.env` 形式の deny が許可済み read 領域の内部でも優先され、ディレクトリ配下も対象になり、リネーム回避も塞がれた。**シークレット保護を allow の広さに関係なく効かせられる**ようになったので、`sandbox.filesystem.denyRead` にワイルドカードでシークレットを列挙する運用が現実的になった

運用面では、auto モード中は `Monitor` の allow ルールが一時無効化され Bash と同じ基準で審査されるようになった（**`Monitor` を allowlist に入れたハーネスは auto モードでの挙動が変わる**）。またスラッシュコマンドのタイポが最近似コマンドへファジーマッチせず報告のみになり、`/goal` は停滞時 30 分（以降 1h・2h）で自動チェックインするようになった。

v2.1.237 は組み込み出力スタイル **Concise** の追加が中心。前置き・ナレーションを省いて結果から書き出すスタイルで、作業の徹底度は変えない。`outputStyle` キーで指定できるため、**ハーネステンプレートで既定の応答スタイルを選べる選択肢が 1 つ増えた**（Default / Proactive / Explanatory / Learning / Concise）。公式 output-styles ページはまだ Concise 未記載で、changelog が唯一の一次情報。

**突合で発見した specs の網羅性ギャップを補完。** 公式 commands リファレンス（106 コマンド）と `specs/claude/skills-and-commands.md` を機械的に突合したところ、**35 コマンドが未収載**だった（`/goal`, `/recap`, `/background`, `/stop`, `/advisor`, `/autocompact`, `/deep-research`, `/run`, `/run-skill-generator`, `/design-sync`, `/fewer-permission-prompts`, `/import` 等）。「機能ラインナップは省略せず網羅的に保持」という設計原則に反する状態だったため、§2.6 として一括収載し、削除済みの `/pr-comments`（v2.1.91）・`/vim`（v2.1.92）・`/ultraplan` も履歴として明記した。

**Codex CLI は安定版更新なし。** `rust-v0.148.0`（2026-08-18）のまま。`rust-v0.149.0-alpha.1`〜`alpha.4`（2026-08-19〜20）はプレリリースのため specs 未反映。公式 changelog 側では 2026-08-19 に **GitLab support in Codex cloud（Beta）**、2026-08-20 に Apple Messages プラグインとローカル Codex スレッドの読み取り専用共有スナップショットが追加されたが、いずれもクラウド / デスクトップ領域で CLI 仕様への影響はない。

**スキルエコシステム巡回（Phase 3.5）はスキップ。** `kb/skills/_index.md` の `last_patrol` が 2026-08-18 で 7 日以内。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.236 / v2.1.237 を追加
- `specs/claude/configuration.md` — `ANTHROPIC_DEFAULT_MODEL`、`outputStyle` の Concise、`sandbox.filesystem.denyRead`、`CLAUDE_CODE_GOAL_CHECKIN_MINUTES` のチェックイン段階化
- `specs/claude/agent-teams.md` — `notify_when_idle`、過大メッセージ / バーストの事前拒否
- `specs/claude/skills-and-commands.md` — §2.6 その他の組み込みコマンド（35 件）と削除済みコマンド表、`/usage` の usage-credits 行、タイポ時のファジーマッチ廃止
- `kb/update-history.md` — 本エントリ

---

## 2026-08-20 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.235（2026-08-18）を収載。** 新機能は `spellcheck` 設定のみ。プロンプト入力欄の誤字を入力中に下線表示する任意機能で、外部スペルチェッカー（`aspell` → `hunspell` → `ispell` の順に PATH から検出）に依存する。**ハーネス設計上の注意点として、プロジェクトの `.claude/settings.json` からは読み込まれない**（user 設定 / `--settings` / Managed 設定のみ）。つまりリポジトリにコミットして配布できないため、組織で強制するなら Managed 設定を使う。`specs/claude/configuration.md` にキー行と専用サブセクション（前提・スキップ対象・停止条件・デバッグ手順）を追加した。

そのほかは修正・改善が中心。ハーネス運用に効くものとしては、クラウドセッション（`/ultrareview`・`/autofix-pr`）バックグラウンド実行時のメモリ/CPU 改善、権限ダイアログの表示テキストと「二度と確認しない」の対象範囲の整合、`SendMessage` の過大メッセージ事前拒否（従来は黙って破棄）がある。

**Codex CLI 0.148.0（2026-08-18）を収載。安定版として 0.147.0 から更新。** 今回の巡回で最も影響が大きかったのはここで、**Hooks が大きく前進した**:

- **対応イベントが 6 → 11 種**に拡張（`PreToolUse` / `PermissionRequest` / `PostToolUse` / `PreCompact` / `PostCompact` / `SessionEnd` が追加）
- **`mcp_tool` ハンドラ**を実行対応（`server` / `tool` / `input` / `timeout` / `statusMessage`。`SessionEnd` と MCP 呼び出し非対応ランタイムは警告付きスキップ）
- **`async = true`** による command hook のバックグラウンド実行（起動元操作の制御は不可。結果は安全なターン境界で注入）

あわせて、`specs/codex/configuration.md` §7 の記載が実態と乖離していたことが判明したため全面的に書き直した。旧記載は `[[hooks]] event = "..."` というフラットな形式・6 イベント・command ハンドラのみとしていたが、実際は **イベント名 → `matcher` グループ → ハンドラ配列の3階層構造**で、`~/.codex/hooks.json` / `<repo>/.codex/hooks.json` / `config.toml` / プラグイン / Managed の各レイヤーが合成される。`matcher` はイベントごとに対象が異なる（ツール名 / `manual`・`auto` / `startup`・`resume`・`clear`・`compact`）。根拠は公式 hooks ドキュメントと `codex-rs/config/src/hook_config.rs`（rust-v0.148.0）の両方で確認した。

Codex のその他の追加: `/export`（会話全体を Markdown へ書き出し）、`codex exec fork`（非対話モードでのセッション分岐）、resume ピッカーからのアーカイブ / 復元、`/status` のスレッド単位クレジット・USD コスト表示（対象 Business / Enterprise ワークスペース）、組み込みプロバイダ `amazon-bedrock-runtime`（AWS プロファイル / リージョン上書き、GPT-5.6 の global / US クロスリージョン版、Web 検索は非対応）。

**mapping/ を3ファイルとも更新。** Hooks の変換可能性が根本的に変わったため、これまで「Claude 固有・Codex 側は AGENTS.md やラッパースクリプトで代替」としていた `PreToolUse` / `PostToolUse` / `PreCompact` / `SessionEnd` を**直接対応**に格上げした。`shared-concepts.md` の互換性サマリでも Hooks を「低」→「**高**」に変更。構造が同型になったため `hooks.json` 同士ならイベント名と matcher のツール名を差し替えるだけで移行できる。逆に Codex 固有として新たに残差になったのは `mcp_tool` ハンドラ・`async` 実行・`PermissionRequest` / `PostCompact` / `SubagentStart` イベント。

**ドキュメント構成の変更**: `code.claude.com/docs/en/agent-sdk/slash-commands.md` が廃止され `agent-sdk/skills.md` に統合された（llms.txt 上のページ数 186 → 185）。SDK 側の話で specs の対象外のため specs 更新は不要。

**Phase 3.5（スキルエコシステム巡回）: スキップ。** `kb/skills/_index.md` の `last_patrol` が 2026-08-18 で 7 日以内。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.235 を追加
- `specs/claude/configuration.md` — `spellcheck` キーと専用サブセクションを追加
- `specs/codex/changelog.md` — CLI 0.148.0 を追加
- `specs/codex/configuration.md` — §7 Hooks を全面改訂、Amazon Bedrock Runtime プロバイダを追加
- `specs/codex/commands.md` — `/export`、`codex exec fork`、resume ピッカーのアーカイブ/復元、`/status` のクレジット表示を追加
- `mapping/claude-to-codex.md` — Hooks 対応表・設定形式・代替パターンを改訂
- `mapping/codex-to-claude.md` — Hooks 対応表・移行ガイドを改訂
- `mapping/shared-concepts.md` — Hooks 抽象化方針と互換性サマリを改訂

---

## 2026-08-19 — 公式ドキュメント巡回

### 検出・更新

**Claude Code v2.1.234（2026-08-17）を収載。** npm `latest` が 2.1.233 → 2.1.234 に更新（`stable` は 2.1.224 → 2.1.226）。今回は「機能の削除」が2件含まれており、既存ハーネスの破壊的変更に該当する:

- **`teammateDefaultModel` 削除**: 残存値は無視される。チームメイトのモデル指定はプロンプト明示か `CLAUDE_CODE_SUBAGENT_MODEL` に移行が必要
- **`SessionEnd` の `bypass_permissions_disabled` reason 廃止**: 当該 reason を matcher に持つフックは条件が発火しなくなるため削除が必要

追加機能は `CLAUDE_CODE_GOAL_CHECKIN_MINUTES`（`/goal` のバックグラウンド作業チェックイン間隔）、`CLAUDE_CODE_PROJECT_DIR_NAME`、`selection:clear` キーバインドアクション、フッター/ステータスラインの GitLab MR バッジ（`glab` CLI 認証が前提）、使用量上限リセット時の自動継続。セキュリティ面では Windows NT 名前空間（`\??\`）パスの拒否が、リモートファイル読み込み・セッション復元・CLAUDE.md インポート・ワークフロースクリプト・ファイルアップロードにも拡大され、NTLM 資格情報漏洩ベクタの事前承認前アクセス経路が塞がれた。

**Codex: 変更なし。** 安定版 0.147.0（2026-08-07）据え置きで、GitHub リリースは rust-v0.148.0-alpha.22（2026-08-18）までプレリリースのみ。公式 changelog の最新項目も 2026-08-13 のまま。

**Phase 3.5（スキルエコシステム巡回）: スキップ。** `kb/skills/_index.md` の `last_patrol` が 2026-08-18 で 7 日以内。

### 突合で判明した既存の網羅漏れ（今回あわせて解消）

今回 `settings.md` の設定キー 195 件を specs と機械的に突合したところ、v2.1.234 とは無関係の未収載キーが複数見つかったため補完した。特に **スキル一覧のコンテキストバジェット**（`skillListingBudgetFraction` / `skillListingMaxDescChars`）はハーネス設計に直接効く制約で、スキルを大量に同梱する構成では説明が切り詰められてトリガー語が落ちる。`specs/claude/skills-and-commands.md` に §7 を新設し、対処の選択肢を pros/cons つきの表で整理した。

そのほか補完したキー: `autoCompactEnabled`, `autoCompactWindow`, `workflowKeywordTriggerEnabled`, `disableWorkflows`, `askUserQuestionTimeout`, `promptSuggestionEnabled`, `enableArtifact` / `disableArtifact`, `subagentStatusLine`。

なお `llms.txt` の md5 は変化したが、差分は `permission-modes` と `goal` の説明文リライトのみで、新規/削除ページはなかった。`slash-commands.md` は `skills.md` と完全に同一内容（エイリアス）であることも確認済み。

### 更新ファイル

- `specs/claude/changelog.md` — v2.1.234 を追加、最終更新日を更新
- `specs/claude/configuration.md` — 設定キー 11 件・環境変数 2 件を追加、`prUrlTemplate` に GitLab MR バッジの注記を追加
- `specs/claude/hooks.md` — `SessionEnd` の reason 一覧から `bypass_permissions_disabled` を廃止扱いに
- `specs/claude/agent-teams.md` — 「チームメイトのモデル指定」節を新設（`teammateDefaultModel` 廃止と `availableModels` 突合時の代替挙動）
- `specs/claude/skills-and-commands.md` — §7「スキル一覧のコンテキストバジェット」を新設

---

## 2026-08-18 — 公式ドキュメント巡回

### 検出・更新

**Phase 1〜3（仕様書・changelog）: 変更なし**

- **Claude Code**: 最新は v2.1.233（2026-08-14）据え置き（npm `latest` も 2.1.233、`stable` は 2.1.224）。`llms.txt` の md5 は前回と完全一致（`1d4fc9e4…`、193行）で新規/削除ページなし。ベースライン記録済みの 6 ページ（settings / hooks / skills / mcp / agent-teams / best-practices）も md5 が全て一致 → specs 更新不要
- **Codex**: 安定版 0.147.0（2026-08-07）据え置き。GitHub リリースは rust-v0.148.0-alpha.20（2026-08-16）までプレリリースのみ。公式 changelog（learn.chatgpt.com/docs/changelog）の最新項目は 2026-08-13 Computer History で、8/10 以降はいずれも ChatGPT アプリ側の話題（Daybreak Blue/Red、Linux デスクトッププレビュー、iOS 更新）につき CLI 仕様への影響なし → changelog 収載見送り

**Phase 3.5（スキルエコシステム巡回）: 実施（前回 2026-08-11 から 7 日経過）**

最も影響が大きいのは **OpenAI の公開サンプルカタログが GitHub 上で完全に停止した**こと。`openai/skills` は 2026-06-22 に deprecated で、その README は後継として `openai/plugins` を案内していたが、その `openai/plugins` 自身が **2026-08-16 に archive（read-only）**された（5,110 stars、最終 push 2026-07-14）。つまり後継リンクを辿ると行き止まりになる。Codex 側のスキル/プラグイン作成手順の一次情報は今後 `learn.chatgpt.com/docs/build-skills` / `build-plugins` と `@plugin-creator`（Codex では `$plugin-creator`）に一本化される。この突合の過程で **specs/codex に skill-only プラグインのマニフェスト仕様（`.codex-plugin/plugin.json` + `skills/` 構成）が未収載**であることが判明したため、`specs/codex/configuration.md` に §6.9 を新設して収載した。

その他の検出:
- **anthropics/skills**: 17 → **19 スキル**（169,926 stars、前回 167K+）。2026-08-17 に `claude-academy-guide`（#1554）と `discernment-nudge`（#1553）を新規追加。2026-08-13 に claude-api スキルへ prompt-audit サブコマンドを追記
- **agentskills.io**: 仕様（SKILL.md、3段階の段階的開示）に変更なし。採用プラットフォームは 44 → **46**（Pulumi Neo, Hermes Agent, OpenClaw 等が showcase に追加）
- **claude.com/plugins**: Frontend Design 1.134M installs で首位継続、Superpowers 1.009M で 2 位。順位変動なし
- **skills.sh**: find-skills が 2.9M → **3.0M** installs でトップ継続。mattpocock 系 6 本の top10 占有、handoff / agent-browser / vercel-react-best-practices も継続で顔ぶれの変動なし

新規 2 スキルの扱い（多様性は善: 単一の正解に絞らず条件付きで残す）:
- `discernment-nudge` — 実行可能な回答の直後にフォローアップ質問を付ける汎用スキル。診断・提案系ハーネスと相性が良く昇格ルーブリックでは 7 点相当（Tier A 圏）だが、公開 1 日で採用シグナルが未確定のため **Tier B に据え置き、次回巡回で再評価**
- `claude-academy-guide` — Claude Academy のコース推薦。ハーネス構築への寄与は小さいので **Tier B（条件: Claude 製品の社内展開・教育コンテンツを扱うプロジェクト）**

### 更新ファイル
- `specs/codex/configuration.md`（§6.9「スキルのみのプラグイン化（skill-only plugin）」を新設。`@plugin-creator` 経由と手動作成の両手順、`.codex-plugin/plugin.json` の最小マニフェスト、スキル/プラグインの使い分け基準、GitHub カタログ停止の注記）
- `kb/skills/_index.md`（`last_patrol` / `standard`（46 platforms）/ `tracked_skills` 更新、参照先テーブルに build-plugins と openai/plugins の行を追加、巡回時の注意セクションを新設）
- `kb/skills/sources.md`（openai/plugins を「低（凍結）」に降格し archive を明記、agentskills.io を 46 プラットフォームに更新、「重要な区別」に GitHub カタログ停止と一次情報の所在を追記）
- `kb/skills/recommended.md`（installs 数値更新、Tier B に `discernment-nudge` / `claude-academy-guide` を追加、分野カバレッジテーブルに 2 分野追加）

### 未解決・次回確認事項
- `discernment-nudge` の採用実績（skills.sh / claude.com/plugins の installs）を次回巡回で確認し Tier A 昇格を判断する
- Codex 0.148.0 は alpha.20 まで進行中。安定版が出たら changelog 収載する

---

## 2026-08-16 — 公式ドキュメント巡回

### 検出・更新
- **Claude Code**: v2.1.233（2026-08-14）を検出 → `specs/claude/changelog.md` に追加。ハーネス設計に直結する最重要変更は **Todo / タスク追跡ツール（`TaskCreate` / `TaskGet` / `TaskUpdate` / `TaskList` / `TodoWrite`）が Opus 4.8・Sonnet 5・Fable 5・Mythos 5 以降のモデルで既定提供終了**（`CLAUDE_CODE_ENABLE_TODO_TOOLS=1` で復活）。これらのツールを前提にしたハーネス・スキルは要見直し。他に (1) `CLAUDE_CODE_TOOL_MEMORY_LIMIT`（Linux で Bash ツールに memory cgroup、暴走ビルド対策）、(2) `CLAUDE_CODE_WEBFETCH_CACHE_TTL_MS`（WebFetch キャッシュ TTL）、(3) `--worktree` / `claude agents` の GitLab MR URL 対応、(4) `claude plugin validate` が素の `.claude/skills` を検査、(5) print モードの `[claude-code:unrecognized_model]` 診断、(6) Windows NT デバイスプレフィックス `\??\` による UNC パス検証回避（NTLM 認証情報漏洩経路）の修正、(7) v2.1.232 の Windows Cygwin シンボリックリンク・入力リダイレクト権限変更を revert
- **llms.txt の突合で未収載領域を発見**: 新規ページ `cross-session-messaging.md`（セッション間メッセージの専用ドキュメント）が specs に未反映だったため、`specs/claude/agent-teams.md` に専用セクションを新設。従来 specs は `crossSessionInbound` / `dialogExpiry` の1行説明のみで、**可用性の前提条件**（macOS / Linux のみ・ネイティブ Windows 不可、Bedrock / Claude Platform on AWS / Google Cloud's Agent Platform / Microsoft Foundry で利用不可、テレメトリ無効化系の環境変数で機能ごと無効化）や **`crossSessionInbound` 未設定時の権限モードクラスによる既定判定**、`isolatePeerMachines`、`CLAUDE_CODE_MESSAGING_SOCKET` / `CLAUDE_CODE_MESSAGING_TOKEN`、`/list-agents`（= `/peers`）、コンテナとホスト間で相互到達不可という制約、`SendMessage` の deny がサブエージェント・チームメイトへのメッセージも巻き添えにする点が欠落していた
- **Codex**: 安定版 0.147.0（2026-08-07）据え置き。新規は rust-v0.148.0-alpha.12〜19（プレリリースにつき収載対象外）。公式 changelog の 8/10 以降の追記（Daybreak アクセスティア、Linux デスクトップアプリプレビュー、Computer History）はいずれも ChatGPT アプリ側の項目で CLI 仕様への影響なし → 収載見送り
- **スキルエコシステム巡回**: 前回 2026-08-11 実施済み（7 日以内）のため Phase 3.5 スキップ

### 更新ファイル
- `specs/claude/changelog.md`（v2.1.233 追加）
- `specs/claude/agent-teams.md`（「セッション間メッセージ（Cross-session messaging）」セクション新設）
- `specs/claude/configuration.md`（`isolatePeerMachines` 追加、`crossSessionInbound` の値と既定判定を詳細化、環境変数に `CLAUDE_CODE_MESSAGING_SOCKET` / `CLAUDE_CODE_MESSAGING_TOKEN` / `CLAUDE_CODE_TOOL_MEMORY_LIMIT` / `CLAUDE_CODE_WEBFETCH_CACHE_TTL_MS` / `CLAUDE_CODE_ENABLE_TODO_TOOLS` を追加）
- `specs/claude/skills-and-commands.md`（`/list-agents`（`/peers`）を追加、`/status` の `Peer address` 行を追記）
- `specs/codex/changelog.md`（巡回日と据え置き根拠を更新）

## 2026-08-15 — 公式ドキュメント巡回

### 検出・更新
- **Claude Code**: v2.1.232（2026-08-13）を検出 → `specs/claude/changelog.md` に追加。ハーネス設計に直結する変更が多い大型リリース: (1) **サブエージェント fork がデフォルト有効化**（`subagent_type: "fork"` が会話全体とプロンプトキャッシュを継承、対話セッションでのチームメイト以外のスポーンは既定バックグラウンド）、(2) **`@` メンションによるセッション間メッセージ**（`SendMessage` で他セッションに直接到達）＋ 生の名前での配送・セッション名の自動一意化、(3) `/config` に「Dialog expiry」「Messages from your other sessions」行、(4) **プラグインマーケットプレースの GitLab 対応**＋ `additionalMarketplaces` / `allowedMarketplaces` エイリアス、(5) `sandbox.ripgrep` がプロジェクト設定から上書き不可に、(6) `/plugin install plugin@marketplace` が事前にマーケットプレースを更新、(7) `/code-review` の high/xhigh/max もバックグラウンドエージェント実行に、(8) 複数のセキュリティ修正（PowerShell 権限バイパス、Git Bash シンボリックリンク、ネスト git リポジトリの信頼継承）
- **Codex**: 安定版 0.147.0（2026-08-07）据え置き → changelog 更新不要。ただし `developers.openai.com/codex/changelog` が `learn.chatgpt.com/docs/changelog` へ **308 恒久リダイレクト** していることを確認し、`specs/codex/changelog.md` の公式 URL を差し替え
- **スキルエコシステム巡回**: 前回 2026-08-11 実施済み（7 日以内）のため Phase 3.5 スキップ

### 更新ファイル
- `specs/claude/changelog.md`（v2.1.232 追加）
- `specs/claude/agent-teams.md`（`@` メンション・生の名前配送・セッション名一意化・受信制御、サブエージェント fork デフォルト有効のセクション追加）
- `specs/claude/configuration.md`（`extraKnownMarketplaces` / `sandbox.ripgrep` 行を追加、`strictKnownMarketplaces` / `blockedMarketplaces` / `dialogExpiry` に v2.1.232 の変更を追記）
- `specs/claude/skills-and-commands.md`（マーケットプレースの GitLab 対応、`/plugin install` の事前更新を追記）
- `specs/codex/changelog.md`（公式 URL を learn.chatgpt.com へ差し替え）

## 2026-08-14 — 公式ドキュメント巡回

### 検出・更新
- **Claude Code**: v2.1.229（2026-08-12）・v2.1.231（2026-08-13）を検出 → `specs/claude/changelog.md` に追加。収載価値あり: (1) プラグインマーケットプレイスの `command` ソース（IDE 等がプラグインディレクトリを出力、毎セッション再解決）、(2) `/commit-push-pr` が危険 git/gh フラグ（`--force`/`--amend`/`--no-verify` 等）を自動承認しないよう変更、(3) ワークフロー fan-out の prefix stagger（`CLAUDE_CODE_WORKFLOW_PREFIX_STAGGER_MS`）、(4) `claude remote-control --continue` の文書化、(5) `ListAgents` の offline/cloud ステータス表示
- **Codex**: 安定版 0.147.0（2026-08-07）据え置き。新規は rust-v0.148.0-alpha.6〜12（プレリリースにつき収載対象外）→ 更新不要
- **スキルエコシステム巡回**: 前回 2026-08-11 実施済み（7 日以内）のため Phase 3.5 スキップ

### 更新ファイル
- `specs/claude/changelog.md`（v2.1.229・v2.1.231 追加）
- `specs/claude/skills-and-commands.md`（`/commit-push-pr` の危険フラグ非自動承認を追記）
- `specs/claude/configuration.md`（`CLAUDE_CODE_WORKFLOW_PREFIX_STAGGER_MS` を環境変数表に追加）

## 2026-08-13 — 公式ドキュメント巡回

### 検出・更新
- **Claude Code**: v2.1.228（2026-08-11）を検出 → `specs/claude/changelog.md` に追加。主にバグ修正だが (1) Write ツールが新モデルで未読ファイルを上書き可能に（Edit と同ルール）、(2) claude.ai 同期スキルのハードニング、(3) クロスセッションメッセージのインライン表示 が収載価値あり → 新規 API/設定項目はなく configuration/hooks/skills/mcp の specs 更新は不要
- **Codex**: 安定版 0.147.0（2026-08-07）据え置き。新規は rust-v0.148.0-alpha.7〜9（プレリリースにつき収載対象外）→ 更新不要
- **スキルエコシステム巡回**: 前回 2026-08-11 実施済み（7 日以内）のため Phase 3.5 スキップ

### 更新ファイル
- `specs/claude/changelog.md`（v2.1.228 追加）

## 2026-08-12 — 公式ドキュメント巡回

### 検出・更新
- **Claude Code**: v2.1.227（2026-08-10）を検出 → `specs/claude/changelog.md` に追加。内容はスラッシュコマンドメニュー改善・バグ修正・パフォーマンス改善のみで新機能なし → configuration/hooks/skills/mcp 等の specs 更新は不要
- **Codex**: 安定版 0.147.0（2026-08-07）据え置き。新規は rust-v0.148.0-alpha.7（2026-08-11）のみ（プレリリースにつき収載対象外）→ 更新不要
- **スキルエコシステム巡回**: 前回 2026-08-11 実施済み（7 日以内）のため Phase 3.5 スキップ

### 更新ファイル
- `specs/claude/changelog.md`（v2.1.227 追加）

## 2026-08-11 — 公式ドキュメント巡回 + スキルエコシステム巡回

### 検出（specs 対象は変更なし）
- **Claude Code**: v2.1.226（2026-08-08）が最新のまま。新規バージョンなし → changelog/specs 更新不要
- **Codex**: 安定版 0.147.0（2026-08-07）据え置き。新規プレリリース rust-v0.148.0-alpha.6（2026-08-10）を検出したが、方針どおりプレリリースは specs 収載対象外 → 更新不要
- **llms.txt**: 191 行のまま（MD5 は変化したが既存ページの説明文微修正のみ）。whats-new は Week 29 が最新のまま。specs 対象の新規ページ・新機能なし → 更新不要

### スキルエコシステム巡回（前回 2026-08-03、7 日超のため実施）
- **anthropics/skills**: 167K+ stars（165K→167K）。スキル数・新規 push に変化なし
- **skills.sh**: find-skills 2.9M installs で首位継続。mattpocock 系が top10 に 6 本へ占有拡大、handoff が新規 top10 入り、ai-video-generation は圏外へ。多様性の観点から handoff は追跡リストには追加せずトレンド注記に留めた
- **claude.com/plugins**: Superpowers が 100万 installs を突破し 2 位へ浮上。Frontend Design 1.13M は首位維持
- **agentskills.io**: 仕様変更なし（44 プラットフォーム採用継続）

### 更新ファイル
- `kb/skills/_index.md` — last_patrol を 2026-08-11 に更新、各ソースのメトリクス・トレンド注記を最新化
- `kb/skills/recommended.md` — last_checked を 2026-08-11 に更新、find-skills（2.9M）/agent-browser（651.1K）の installs 数を最新化

---

## 2026-08-09 — 公式ドキュメント巡回

PR: https://github.com/nomuvan-dev/harness-harness/pull/111

### 検出
- **Claude Code**: v2.1.225 / v2.1.226（いずれも 2026-08-08）が新規
  - v2.1.225: ゲートウェイ支出上限の使用量警告への反映、`claude agents` の未信頼ディレクトリ信頼プロンプト、SendMessage による別マシン Remote Control セッションへの名前指定会話開始、OAuth/keychain 関連の修正
  - v2.1.226: バグ修正・信頼性改善のみ
- **Codex**: 安定版 0.147.0（2026-08-07）据え置き。プレリリースは 0.148.0-alpha.5 まで進行。specs 更新不要
- **llms.txt**: 新規ドキュメントページの追加なし（self-hosted 群は前回反映済み）
- Phase 3.5（スキルエコシステム巡回）は前回巡回（2026-08-03）から7日以内のためスキップ

### 更新内容
- **specs/claude/changelog.md**: v2.1.225 / v2.1.226 エントリを追加。configuration.md は新規設定キーの追加がないため更新不要（支出上限はゲートウェイ側機能、`crossSessionInbound`/`dialogExpiry` は前回反映済み）

---

## 2026-08-08 — 公式ドキュメント巡回（2回目・llms.txt 差分追随）

PR: https://github.com/nomuvan-dev/harness-harness/pull/110

### 検出
- 安定版リリースは新規なし（Claude Code 2.1.224 / Codex 0.147.0 で据え置き。Codex は 0.148.0-alpha.1/2 のプレリリースが進行）
- **llms.txt のハッシュ変化**（181→189行）: `self-hosted-environments-*.md` 7ページが新規追加（v2.1.224 の `claude self-hosted-runner` 機能のドキュメント群）

### 更新内容
- **specs/claude/configuration.md**: 「セルフホスト環境（self-hosted-runner）」サブセクションを追加。段階的開示でハーネス設計に直接関わるガードのみ記載（`--confine-repo-settings`、`--trust-workspace`、`orchestrator` サブコマンド、`SELF_HOSTED_RUNNER_*` 環境変数）

---

## 2026-08-08 — 公式ドキュメント巡回

PR: https://github.com/nomuvan-dev/harness-harness/pull/109

### 巡回対象URL
- Claude Code: changelog — **v2.1.223（2026-08-06）・v2.1.224（2026-08-07）が新規リリース**
- Codex CLI: GitHub Releases — **安定版 0.147.0（2026-08-07）が新規リリース**（前回はプレリリース段階だった 0.147.0 が GA 化）
- スキルエコシステム: last_patrol 2026-08-03 から7日以内 → Phase 3.5 スキップ

### 検出された変更と更新内容

#### specs/claude/changelog.md
- v2.1.224 追加: セルフホスト環境（`claude self-hosted-runner`）、`archive` プラグインソース（HTTPS zip + SHA-256 ピン止め）、セッション間 `SendMessage`（`crossSessionInbound` / `dialogExpiry`）、サンドボックス認証情報マスキング拡充（`extract` / `decode:"jwt"` / `awsPairs` / `sigv4`）
- v2.1.223 追加: マーケットプレース managed settings のオーナーワイルドカード（`"owner/*"`）、ワークフローエージェントの制限モデル警告、`/teleport` ヒント、Bash 権限バイパス等のセキュリティ修正

#### specs/claude/configuration.md
- `crossSessionInbound` / `dialogExpiry` を追加（v2.1.224）
- `sandbox.credentials` マスキングオプション拡充（v2.1.224）を追記
- `archive` プラグインソース + `owner/*` ワイルドカードを追記（v2.1.223/224）

#### specs/codex/changelog.md
- CLI 0.147.0 追加: ポータブル Agent Plugins、会話セクション、`--approve-for-me`、Cursor スキルインポート、MCP 2026-07-28 対応、Bedrock キャッシュ Web 検索/リモートコンパクション、**`codex exec --full-auto` 削除**、依存更新（MCP SDK 3.0.0 / Ratatui 0.30.2 / V8 150.4.0）

#### specs/codex/commands.md
- `--full-auto` を削除表記に変更し `--approve-for-me` を追加
- `codex plugin marketplace` にポータブル Agent Plugins のカタログ横断検索を追記

#### mapping/codex-to-claude.md
- `--full-auto` 削除を反映、`--approve-for-me` の Claude 代替を追加

---

## 2026-08-06 — 公式ドキュメント巡回

PR: https://github.com/nomuvan-dev/harness-harness/pull/108

### 巡回対象URL
- Claude Code: changelog — **v2.1.222（2026-08-04）が新規リリース**
- Claude Code: llms.txt — MD5変化（180→181行）。新規ページ2件（Agent SDK Troubleshooting, Claude Tag）、ultraplan ページ削除
- Codex CLI: GitHub Releases — **安定版 0.146.1（2026-08-05）が新規リリース**。プレリリースは 0.147.0-alpha.11（2026-08-05）まで進行
- スキルエコシステム: last_patrol 2026-08-03 から7日以内 → Phase 3.5 スキップ

### 検出された変更と更新内容

#### specs/claude/changelog.md
- v2.1.222 エントリを追加: ultraplan 機能削除、worktree 隔離のセキュリティ修正（メインチェックアウトへの破壊的 git コマンド防止）、PreToolUse 自動許可のバックグラウンドタスクでのバイパス修正、auto モードでの `SendMessage` 権限クラシファイア評価、Remote Control 自動起動のリポジトリローカル設定からの有効化不可 等

#### specs/claude/skills-and-commands.md
- `/ultraplan` コマンド行を削除（v2.1.222 で機能廃止）

#### specs/codex/changelog.md
- CLI 0.146.1 エントリを追加: cyber-capable モデル向け safer automatic-review defaults のバックポート

#### specs 更新不要と判断した新規ページ
- `agent-sdk/troubleshooting.md`: Agent SDK のエラー別トラブルシューティング。SDK 領域のため specs 収載対象外
- `claude-tag.md`: Claude Tag（Slack 統合、Team/Enterprise 向け）。claude.com 側ドキュメントへのポインタページで、CLI 仕様への影響なし

## 2026-08-05 — 公式ドキュメント巡回

PR: https://github.com/nomuvan-dev/harness-harness/pull/107

### 巡回対象URL
- Claude Code: changelog — **v2.1.221（2026-08-04）が新規リリース**
- Claude Code: llms.txt — MD5一致（180行）。ページ構成の変化なし
- Codex CLI: GitHub Releases — 安定版 0.146.0（2026-07-29）のまま。プレリリースは 0.147.0-alpha.7（2026-08-04）まで進行
- スキルエコシステム: last_patrol 2026-08-03 から7日以内 → Phase 3.5 スキップ

### 検出された変更と更新内容

#### specs/claude/changelog.md
- v2.1.221 エントリを追加: VSCode Focus view、サンドボックス認証情報 `mode: "mask"`（Linux/WSL）、`claude plugin validate` 警告、`prompt-audit` サブコマンド、zsh `[[ ]]` 権限バイパス修正、`/fork` の自前 worktree 化、`/status` セッション種別表示、プラグイン即時有効化、バックグラウンドセッションの commit/push 保全 等

#### specs/claude/configuration.md
- `sandbox.credentials` に v2.1.221 の `mode: "mask"` を追記

#### specs/claude/skills-and-commands.md
- `/fork`: v2.1.221 から自前 worktree を作成する旨を追記
- `/status`: セッション種別表示を追記
- `/reload-plugins`: `/plugin` 経由インストールの即時有効化を追記

#### specs/codex — 変更なし
- 安定版リリースなしのため更新なし

## 2026-08-03 — 公式ドキュメント巡回 + スキルエコシステム巡回

PR: https://github.com/nomuvan-dev/harness-harness/pull/106

### 巡回対象URL
- Claude Code: changelog — 最新は **v2.1.220**（2026-07-25）のまま。新バージョンなし
- Claude Code: llms.txt — MD5一致（180行）。ページ構成の変化なし
- Codex CLI: GitHub Releases — **安定版 0.146.0**（2026-07-29）のまま。プレリリースは 0.147.0-alpha.4（2026-07-31）まで進行
- スキルエコシステム: last_patrol 2026-07-27 から7日経過 → Phase 3.5 実施

### 検出された変更と更新内容

#### specs — 変更なし
Claude Code / Codex CLI とも新バージョンなし。specs/ 更新不要。

#### スキルエコシステム
- **agent-browser**（vercel-labs、612.9K installs）が skills.sh top10 に新規入り。未カバー分野「ブラウザ自動化」に該当するため `kb/skills/recommended.md` の Tier B に追加（分野カバレッジテーブルにも行追加）
- skills.sh top10 変動: vercel-react-best-practices（599.4K）、ai-video-generation（101-skills、539.6K）も新規入り。microsoft-foundry は圏外へ。find-skills は 2.8M でトップ継続
- claude.com/plugins: Frontend Design 1.13M で首位継続。上位構成に変化なし
- anthropics/skills: 165,789 stars（+1,495）。2026-07-24 以降 push なし、17 スキルで増減なし
- openai/skills: deprecated 継続。openai/plugins も 07-14 以降 push なし
- agentskills.io: 44 プラットフォームで変化なし。仕様変更なし

### 更新ファイル
- `kb/skills/_index.md`
- `kb/skills/recommended.md`
- `kb/update-history.md`

## 2026-07-30 — 公式ドキュメント巡回

PR: https://github.com/nomuvan-dev/harness-harness/pull/105

### 巡回対象URL
- Claude Code: changelog — 最新は **v2.1.220**（2026-07-25）のまま。新バージョンなし
- Claude Code: llms.txt — **MD5変化あり**（179行→180行）。新規ページ `claude-apps-gateway-on-aws.md` を検出
- Codex CLI: GitHub Releases — **安定版 0.146.0**（2026-07-29）を検出。プレリリースは 0.147.0-alpha.1 まで進行
- スキルエコシステム: last_patrol 2026-07-27 から7日以内 → Phase 3.5 スキップ

### 検出された変更と更新内容

#### Codex CLI 0.146.0 安定版リリース
- `specs/codex/changelog.md` に 0.146.0 エントリを追加（セッション命名・ピン留め、Agent Plugins マニフェスト、スレッドフォーク強化、リモート Code Mode、スタンドアロン Web 検索、executor 提供スキル、プロキシ/MCP 信頼性改善）
- `specs/codex/commands.md` — `/new` `/clear` のセッション命名対応、`/fork` のページネーション付き履歴・一時フォーク対応（いずれも 0.146.0+）を追記
- 新規設定キーはなし（挙動拡張のみ）→ `specs/codex/configuration.md` 更新不要

#### Claude Code ドキュメント新ページ — claude-apps-gateway-on-aws.md
- Claude apps gateway の AWS 配備の worked example（ECS Fargate / EKS、RDS for PostgreSQL、Secrets Manager、IAM ロール認証で Bedrock 接続）
- 既存の GCP 版（`claude-apps-gateway-on-gcp.md`）と同種のエンタープライズ配備ガイドで、specs はゲートウェイ配備例を収載対象としていないため specs 更新不要

### 更新ファイル
- `specs/codex/changelog.md`
- `specs/codex/commands.md`
- `kb/update-history.md`

## 2026-07-29 — 公式ドキュメント巡回

PR: https://github.com/nomuvan-dev/harness-harness/pull/104

### 巡回対象URL
- Claude Code: changelog — 最新は **v2.1.220**（2026-07-25）のまま。新バージョンなし
- Claude Code: llms.txt — **MD5変化あり**（178行→179行）。新規ページ `cloud-environments.md` を検出
- Codex CLI: GitHub Releases — 安定版は **0.145.0** のまま変化なし。プレリリースは 0.146.0-alpha.14（2026-07-28）まで進行
- スキルエコシステム: last_patrol 2026-07-27 から7日以内 → Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code ドキュメント再編 — cloud-environments.md 新設
- `claude-code-on-the-web.md` からクラウド環境設定（ネットワークアクセスレベル、環境変数、セットアップスクリプト、環境キャッシュ）が独立ページ `cloud-environments.md` に分離
- web 側ページの説明が「セッション管理・共有、PR の Auto-fix」中心に改訂
- ドキュメント再編自体は新機能ではないが、突合の結果 specs 未収載の CLI 接点を検出:
  - `/autofix-pr [prompt]`・`/teleport` (`/tp`)・`/tasks` (`/bashes`)・`/web-setup`・`/remote-env` → `specs/claude/skills-and-commands.md` §2.3/§2.4 に追加
  - 設定キー `remote.defaultEnvironmentId` → `specs/claude/configuration.md` §2.3 に追加

#### Codex CLI
- 安定版変化なし → specs/codex 更新不要

### 更新ファイル一覧
- specs/claude/skills-and-commands.md
- specs/claude/configuration.md
- kb/update-history.md

## 2026-07-27 — 公式ドキュメント巡回 + スキルエコシステム巡回

PR: https://github.com/nomuvan-dev/harness-harness/pull/103

### 巡回対象URL
- Claude Code: changelog — **v2.1.218**（2026-07-22）/ **v2.1.219**（2026-07-24）/ **v2.1.220**（2026-07-25）を検出
- Claude Code: llms.txt — MD5変化なし（178行）。新規ドキュメントページなし
- Codex CLI: GitHub Releases — 安定版は **0.145.0** のまま変化なし。プレリリースは 0.146.0-alpha.10.1（2026-07-25）まで進行
- スキルエコシステム: last_patrol 2026-07-20 から7日経過 → Phase 3.5 実行

### 検出された変更と更新内容

#### Claude Code v2.1.219（2026-07-24）— 大型リリース
- **Claude Opus 5**（`claude-opus-5`）追加。デフォルト Opus に。1M コンテキスト、fast mode $10/$50 per Mtok。Opus 4.7 は fast mode から除外
- `sandbox.network.strictAllowlist` 設定、`DirectoryAdded` フック、`workflowSizeGuideline` 設定キー追加
- ネストサブエージェントが既定深度3で復活（v2.1.217 の既定無効化から反転）。`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` で無効化
- → `specs/claude/changelog.md` にエントリ追加、`specs/claude/configuration.md`（設定キー2件・環境変数説明更新）、`specs/claude/hooks.md`（DirectoryAdded を §2.3 に追加）

#### Claude Code v2.1.218（2026-07-22）
- `/code-review` のバックグラウンドサブエージェント化、`context: fork` スキルの既定バックグラウンド実行（`background: false` でオプトアウト）、フロントマター真偽値の許容値拡大（yes/no/on/off/1/0）、エージェント名の `:` 禁止
- → `specs/claude/changelog.md` にエントリ追加、`specs/claude/skills-and-commands.md`（フロントマター表・§1.7 に反映）

#### Claude Code v2.1.220（2026-07-25）
- バグ修正・信頼性改善のみ → changelog エントリのみ

#### スキルエコシステム（Phase 3.5）
- anthropics/skills: 新スキルなし。claude-api スキルが Opus 5 / Managed Agents 対応に更新（07-22, 07-24）。Stars 164K+
- openai/skills: 2026-07-14 以降 push なし（deprecated 継続）
- skills.sh: find-skills 2.7M installs で首位継続。mattpocock 系 4 本 top10 継続。microsoft-foundry (microsoft/azure-skills, 482K) が新規 top10 入り
- claude.com/plugins: Frontend Design 1.11M installs 首位。言語別 LSP プラグイン群の台頭、Anthropic 検証バッジ導入を確認
- agentskills.io: 仕様変更なし。44 プラットフォーム採用継続
- Tier A/B の昇降格なし
- → `kb/skills/_index.md`（トレンド・last_patrol 更新、Tier 概要を recommended.md と整合するよう修正）、`kb/skills/sources.md`（44プラットフォームに更新）、`kb/skills/recommended.md`（last_checked 更新）

### 更新ファイル一覧
- specs/claude/changelog.md
- specs/claude/configuration.md
- specs/claude/hooks.md
- specs/claude/skills-and-commands.md
- kb/skills/_index.md
- kb/skills/recommended.md
- kb/skills/sources.md
- kb/update-history.md

## 2026-07-23 — 公式ドキュメント巡回

PR: https://github.com/nomuvan-dev/harness-harness/pull/102

### 巡回対象URL
- Claude Code: changelog — **v2.1.217**（2026-07-21）を検出
- Claude Code: llms.txt — MD5変化（176行→178行）。新規ページ2件: `claude-security.md`、`desktop-ios-simulator.md`
- Codex CLI: GitHub Releases — 安定版 **0.145.0**（2026-07-21）を検出（前回 0.144.6）
- スキルエコシステム: last_patrol 2026-07-20（7日以内） → Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.217（2026-07-21）
- サブエージェント並列上限（デフォルト 20、`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`）、ネストサブエージェントのデフォルト無効化（`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`）、`--max-budget-usd` のバックグラウンドサブエージェント適用
- 絵文字ショートコード補完（`emojiCompletionEnabled`）、トランスクリプト書き込み失敗警告、`FORCE_HYPERLINK` 等
- → `specs/claude/changelog.md` に v2.1.217 エントリ追加、`specs/claude/configuration.md` に設定キー・環境変数を追記

#### 新規ドキュメントページ（Claude Code）
- **claude-security プラグイン**: セッション内マルチエージェント脆弱性スキャン（`/claude-security`）。オンデマンド・ディープスキャン層として security-guidance / `/security-review` / Code Review と多層防御を構成
  - → `specs/claude/skills-and-commands.md` に §4.8 として追加
- **iOS Simulator ペイン**: Claude Code Desktop (macOS) のパブリックベータ。セッションごとの simulator でアプリをビルド・実行・検証。managed 設定 `disableMobileSimulatorTools` でブロック可
  - → `specs/claude/configuration.md` に managed 設定キーを追記（Desktop 機能のため詳細は公式ページ参照に留めた）

#### Codex CLI 0.145.0（2026-07-21）
- `/import` の大幅拡張（Cursor 対応＋設定・MCP・プラグイン・セッション・コマンド・メモリ）、スレッド履歴ページネーション（実験的）、マルチエージェント V2 安定化、Bedrock ログイン（実験的）、音声入出力、インライン可視化リンク
- → `specs/codex/changelog.md` に 0.145.0 エントリ追加、`specs/codex/commands.md` の `/import` 行を更新

### 更新ファイル
- `specs/claude/changelog.md`
- `specs/claude/configuration.md`
- `specs/claude/skills-and-commands.md`
- `specs/codex/changelog.md`
- `specs/codex/commands.md`
- `kb/update-history.md`

## 2026-07-22 — 公式ドキュメント巡回

PR: https://github.com/nomuvan-dev/harness-harness/pull/101

### 巡回対象URL
- Claude Code: changelog — **v2.1.216**（2026-07-20）を検出
- Claude Code: llms.txt — MD5一致（176行、変更なし。ページ構成の変化なし）
- Codex CLI: GitHub Releases — 安定版は **0.144.6** のまま変更なし。プレリリースは 0.145.0-alpha.29（2026-07-21）まで進行
- スキルエコシステム: last_patrol 2026-07-20（7日以内） → Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.216（2026-07-20）
- **specs/claude/changelog.md** — v2.1.216 のエントリを追加。バグ修正中心のリリース。新設定 `sandbox.filesystem.disabled`、worktree/symlink 関連のセキュリティ修正、長時間セッションの二次関数的スローダウン修正、auto mode の OAuth 失効対応など
- **specs/claude/configuration.md** — 設定テーブルに `sandbox.filesystem.disabled` を追加

#### Codex CLI
- 安定版に変更なし。specs/codex/ 更新なし

## 2026-07-20 — 公式ドキュメント巡回 + スキルエコシステム週次巡回

PR: https://github.com/nomuvan-dev/harness-harness/pull/100

### 巡回対象URL
- Claude Code: changelog — **v2.1.215**（2026-07-19）を検出。変更は1件のみ
- Claude Code: llms.txt — MD5一致（176行、変更なし）
- Codex CLI: GitHub Releases — 安定版は **0.144.6** のまま変更なし。プレリリースは 0.145.0-alpha.24 まで進行
- スキルエコシステム: last_patrol 2026-07-13（7日経過、月曜） → Phase 3.5 実施

### 検出された変更と更新内容

#### Claude Code v2.1.215（2026-07-19）
- **specs/claude/changelog.md** — v2.1.215 のエントリを追加。`/verify` と `/code-review` の自動実行が廃止され、ユーザーの明示的な呼び出しのみに
- **specs/claude/skills-and-commands.md** — `/code-review` 行に v2.1.215 の自動起動廃止を追記。未記載だった `/verify` スキルの行を新規追加

#### スキルエコシステム巡回（Phase 3.5）
- **anthropics/skills**: 162,664 stars（前回 160,537）。2026-07-17 に docx/pptx/xlsx スキル更新（#1447）。スキル数 17 で増減なし
- **openai/plugins**: 4,614 stars（前回 4,496）。Figma plugin skills v2.2.76、codex-security 0.1.11 等の更新
- **claude.com/plugins**: Frontend Design 1,081,079 installs が首位（前回 1,050,956）。Top10 の顔ぶれ変化なし。4ページ構成継続
- **skills.sh**: find-skills 2.6M で首位（前回 2.5M）。**mattpocock 系が top10 に 4 本**（grill-me #3 596.9K・grill-with-docs 505.2K・improve-codebase-architecture 492.8K・tdd 473.0K）と台頭。Tier 昇格は今回も見送り（プロンプト批評系はharness-harnessとの関連性が中程度、引き続き候補ウォッチ）
- **agentskills.io**: 44 プラットフォームで前回と同数。仕様変更なし（name/description 必須）。クライアントに Gemini CLI・GitHub Copilot・VS Code・Junie 等の大手を確認
- 更新ファイル: kb/skills/_index.md（last_patrol、参照先テーブルの数値）、kb/skills/recommended.md（last_checked、installs数値）

### 更新ファイル一覧
- specs/claude/changelog.md
- specs/claude/skills-and-commands.md
- kb/skills/_index.md
- kb/skills/recommended.md
- kb/update-history.md（本エントリ）

## 2026-07-19 — 公式ドキュメント巡回（前回から1日、Claude Code・Codex両方に新版あり）

### 巡回対象URL
- Claude Code: changelog — **v2.1.214**（2026-07-18）を検出（v2.1.213 は欠番）。permission チェック堅牢化中心＋EndConversation ツール追加
- Claude Code: llms.txt — MD5変化（174行→176行）。新規ページ: `advisor.md`（Advisor ツール、実験的）と `whats-new/2026-w29.md`（内容は v2.1.207-212 の既報分）
- Codex CLI: GitHub Releases — 安定版 **0.144.6**（2026-07-18）を検出。プレリリースは 0.145.0-alpha.23 まで進行（リリースノート本文なし）
- スキルエコシステム: last_patrol 2026-07-13（6日前）→ Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.214（2026-07-18）
- **specs/claude/changelog.md** — v2.1.214 のエントリを追加。主要: EndConversation ツール、permission チェック堅牢化多数（単一セグメント `dir/**` 誤マッチ・PowerShell 5.1 バイパス・fd リダイレクト・10,000文字超コマンド等の fail closed 化）、hook `if:` 条件の単一セグメント `dir/**` が `<cwd>/dir` のみマッチに変更（破壊的変更）、docker デーモンリダイレクトフラグの許可プロンプト、長時間ツール呼び出しの進捗ハートビート、`CLAUDE_CODE_OTEL_CONTENT_MAX_LENGTH`、SessionStart source `"fork"`
- **specs/claude/configuration.md** — `advisorModel` 設定キーを追加（新ドキュメントページ advisor.md 対応）、`CLAUDE_CODE_OTEL_CONTENT_MAX_LENGTH` を環境変数テーブルに追加、`permissions.allow` に v2.1.214 の単一セグメント `dir/**` マッチ修正を追記
- **specs/claude/hooks.md** — SessionStart の matcher 値に `fork` を追加

#### 新規ドキュメントページ: Advisor ツール（実験的）
- メインモデルより強力なモデルを「アドバイザー」として併用し、方針決定・エラー行き詰まり・完了宣言前などの要所で Claude が相談するサーバーサイドツール
- `/advisor` コマンド / `advisorModel` 設定 / `--advisor` フラグで有効化。Anthropic API 専用（Bedrock / Vertex / Foundry 不可）
- アドバイザーはメインモデル以上の能力が必要（ペアリング検証あり）。specs/claude/configuration.md に設定キーとして反映

#### Codex CLI 0.144.6（2026-07-18）
- **specs/codex/changelog.md** — 0.144.6 のエントリを追加。GPT-5.6 Sol / Terra / Luna のバンドル instructions リフレッシュとコンテキストウィンドウ 272,000 トークンへの修正

### PR
- https://github.com/nomuvan-dev/harness-harness/pull/99

## 2026-07-18 — 公式ドキュメント巡回（前回から1日、Claude Code新版あり）

### 巡回対象URL
- Claude Code: changelog — **v2.1.212**（2026-07-17）を検出。`/fork` 挙動変更・セッション上限系の新環境変数3件・MCP自動バックグラウンド化
- Claude Code: llms.txt — MD5一致で変更なし（174行、新規ドキュメントページなし）
- Codex CLI: GitHub Releases — 安定版は 0.144.5 のまま変更なし。プレリリースは 0.145.0-alpha.22（2026-07-17）まで進行（リリースノート本文なし）
- スキルエコシステム: last_patrol 2026-07-13（5日前）→ Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.212（2026-07-17）
- **specs/claude/changelog.md** — v2.1.212 のエントリを追加。主要: `/fork` がバックグラウンドセッションへのコピーに変更（旧挙動は `/subtask` に改名）、`claude auto-mode reset` 追加、WebSearch・サブエージェントスポーンのセッション上限（各デフォルト200）、MCPツール呼び出しの2分超自動バックグラウンド化、plan mode のファイル変更系Bash自動実行修正・worktree symlink 経由のリポジトリ外書き込み修正（セキュリティ）
- **specs/claude/configuration.md** — 新環境変数3件（`CLAUDE_CODE_MAX_WEB_SEARCHES_PER_SESSION` / `CLAUDE_CODE_MAX_SUBAGENTS_PER_SESSION` / `CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS`）を追加
- **specs/claude/skills-and-commands.md** — `/fork` の挙動変更を追記、`/subtask` を新規追加
- **specs/claude/mcp.md** — MCP環境変数テーブルに `CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS` を追加

#### Codex CLI
- 安定版リリースなし → specs/codex/changelog.md 更新なし

### PR
- https://github.com/nomuvan-dev/harness-harness/pull/98

## 2026-07-17 — 公式ドキュメント巡回（前回から1日、小規模差分）

### 巡回対象URL
- Claude Code: changelog — **v2.1.211**（2026-07-15）を検出。新フラグ1件＋セキュリティ・バグ修正中心
- Claude Code: llms.txt — 新規ドキュメントページなし（whats-new は w28 まで、前回確認済み範囲と同一）
- Codex CLI: GitHub Releases — **安定版 0.144.5**（2026-07-16）を検出。dangerous-command 検出改善のパッチ。プレリリースは 0.145.0-alpha.16 まで進行
- スキルエコシステム: last_patrol 2026-07-13（4日前）→ Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.211（2026-07-15）
- **specs/claude/changelog.md** — v2.1.211 のエントリを追加。主要: `--forward-subagent-text` フラグ / `CLAUDE_CODE_FORWARD_SUBAGENT_TEXT` 環境変数（stream-json にサブエージェント出力を含める）、permission プレビューの bidi/ゼロ幅文字無害化、auto mode が hook の `ask` を上書きしない修正、"always allow" ルールのリポジトリルート保存化（worktree 間で承認持続）、Bedrock/Vertex 等の prompt-caching 課金回帰修正
- **specs/claude/configuration.md** — 新環境変数1件（`CLAUDE_CODE_FORWARD_SUBAGENT_TEXT`）を追加

#### Codex CLI 0.144.5（2026-07-16）
- **specs/codex/changelog.md** — 0.144.5 のエントリを追加（dangerous-command 検出改善: 強制 `rm` 変種の検出拡大、拒否理由の明確化）

### PR
- https://github.com/nomuvan-dev/harness-harness/pull/97

## 2026-07-16 — 公式ドキュメント巡回（前回から1日、小規模差分）

### 巡回対象URL
- Claude Code: changelog — **v2.1.210**（2026-07-14）を検出。バグ修正中心のリリース
- Claude Code: llms.txt — 新規ドキュメントページなし（whats-new は w28 まで、前回確認済み範囲と同一）
- Codex CLI: GitHub Releases — 安定版は 0.144.4 のまま変更なし。プレリリースは 0.145.0-alpha.13（2026-07-15）まで進行（リリースノート本文なし）
- スキルエコシステム: last_patrol 2026-07-13（3日前）→ Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.210（2026-07-14）
- **specs/claude/changelog.md** — v2.1.210 のエントリを追加。主要: permission ルール `Write(path)`/`NotebookEdit(path)`/`Glob(path)` への起動時警告（`Edit(path)`/`Read(path)` を推奨）、auto mode 分類器の外部セッション Sonnet 5 デフォルト化、Agent ツールの間接プロンプトインジェクション対策強化、`isolation: 'worktree'` サブエージェントの隔離不備修正、hook タイムアウトのユーザー拒否誤報告修正、skills/commands の `$1`/`$2` プレースホルダ verbatim 保持化
- specs/claude/configuration.md — 更新なし（v2.1.210 に新設定キー・環境変数の追加なし）

#### Codex CLI
- 安定版リリースなし → specs/codex/changelog.md 更新なし

### PR
- https://github.com/nomuvan-dev/harness-harness/pull/96

## 2026-07-15 — 公式ドキュメント巡回（前回から1日、中規模差分）

### 巡回対象URL
- Claude Code: changelog — **v2.1.208 / v2.1.209**（2026-07-14）を検出。v2.1.208 は大型メンテナンスリリース
- Claude Code: llms.txt — 新規ドキュメントページなし（whats-new は w28 まで、前回確認済み範囲と同一）
- Codex CLI: GitHub Releases — **安定版 0.144.4**（2026-07-14、ユーザー向け変更なしのパッチ）。最新プレリリースは 0.145.0-alpha.11
- スキルエコシステム: last_patrol 2026-07-13（2日前）→ Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.208 / v2.1.209（2026-07-14）
- **specs/claude/changelog.md** — 2バージョン分のエントリを追加。主要: スクリーンリーダーモード（`--ax-screen-reader`）、`vimInsertModeRemaps`、`CLAUDE_CODE_PROCESS_WRAPPER`（企業ラッパー経由スポーン）、`$(…)`/バッククォート内の破壊的削除も skip-permissions / auto mode で確認プロンプト化、長時間セッションのメモリリーク修正多数（トランスクリプト最大79分の1削減等）、permission ルール多数時の遅延解消
- **specs/claude/configuration.md** — 新設定キー2件（`axScreenReader`, `vimInsertModeRemaps`）、新環境変数2件（`CLAUDE_AX_SCREEN_READER`, `CLAUDE_CODE_PROCESS_WRAPPER`）を追加

#### Codex CLI 0.144.4（2026-07-14）
- **specs/codex/changelog.md** — 0.144.4 のエントリを追加（ユーザー向け変更なしのパッチリリース）

### PR
- https://github.com/nomuvan-dev/harness-harness/pull/95

## 2026-07-14 — 公式ドキュメント巡回（前回から1日、小規模差分）

### 巡回対象URL
- Claude Code: changelog — **新バージョンなし**（最新は v2.1.207、2026-07-11 のまま）
- Claude Code: llms.txt — whats-new が w28 まで公開済みであることを確認（内容は前日反映済みの v2.1.169-207 と同範囲）。新規ドキュメントページなし
- Codex CLI: GitHub Releases — **安定版 0.144.2 / 0.144.3**（2026-07-13）を検出。最新プレリリースは 0.145.0-alpha.7
- スキルエコシステム: last_patrol 2026-07-13（1日前）→ Phase 3.5 スキップ

### 検出された変更と更新内容
- **specs/codex/changelog.md** — 0.144.2（Guardian auto-review のプロンプト回帰リバート）/ 0.144.3（バージョンのみ）の合同エントリを追加

### PR
- https://github.com/nomuvan-dev/harness-harness/pull/94（マージ済み）

## 2026-07-13 — 公式ドキュメント巡回（前回から34日、大型差分）

### 巡回対象URL
- Claude Code: changelog（**v2.1.169 → v2.1.207、30バージョン分の新版**）
- Codex CLI: GitHub Releases（**安定版 0.138.0 → 0.144.1、8リリース**）
- スキルエコシステム: 前回 2026-06-09 から34日経過 → Phase 3.5 実行（全6ソース取得成功）

### 検出された変更と更新内容

#### Claude Code v2.1.169〜v2.1.207（2026-06-08〜07-11）
- **specs/claude/changelog.md** — 30バージョン分のエントリを追加。最重要: **Claude Fable 5 導入**（v2.1.170、Mythosクラス）、**Claude Sonnet 5 デフォルトモデル化**（v2.1.197、ネイティブ1Mコンテキスト・8/31までプロモ価格）、**サブエージェントのバックグラウンドデフォルト化・Claude in Chrome GA**（v2.1.198）、**agent teams 刷新**（v2.1.178、TeamCreate/TeamDelete 削除→暗黙チーム化）、**サブエージェントの5階層ネスト**（v2.1.172）、**hookマッチャーのハイフン識別子完全一致化（破壊的変更）**（v2.1.195）、auto mode の破壊的gitコマンドブロック（v2.1.183）と Bedrock/Vertex/Foundry GA（v2.1.207）、セキュリティ修正多数（MCP自己承認の穴 v2.1.196、plugin shell-injection v2.1.207）
- **specs/claude/configuration.md** — 新設定キー11件（`disableBundledSkills`, `enforceAvailableModels`, `sandbox.credentials`, `autoMode.classifyAllShell`, `respondToBashCommands`, `footerLinksRegexes` 等）、新環境変数11件（`CLAUDE_CODE_SAFE_MODE`, `OTEL_LOG_ASSISTANT_RESPONSES`, `CLAUDE_ENABLE_STREAM_WATCHDOG` 等）、`Tool(param:value)` 権限構文、Manual モード改名
- **specs/claude/hooks.md** — matcher のカンマ区切り修正・ハイフン完全一致化、`Notification` の `agent_needs_input`/`agent_completed`、plugin `${user_config.*}` シェルインジェクション対策
- **specs/claude/skills-and-commands.md** — 新コマンド（`/cd`, `/doctor`(`/checkup`), `/config key=value`, `/dataviz`, `/commit-push-pr`）、`/agents` ウィザード削除、ネストされた `.claude/skills`、スキルのスタック呼び出し、Explore のモデル継承、サブエージェントのバックグラウンドデフォルト・ネスト仕様
- **specs/claude/mcp.md** — `claude mcp login/logout`、ツールアイドルタイムアウト、`roots/list`、v2.1.196 セキュリティ修正
- **specs/claude/agent-teams.md** — v2.1.178 の暗黙チーム化を反映、`teammateMode: "iterm2"` 追加

#### Codex CLI 0.138.0〜0.144.1（2026-06-08〜07-09）
- **specs/codex/changelog.md** — 安定版8リリース分を追加。alpha.7 由来の暫定エントリは公式リリースノート準拠の 0.138.0 / 0.139.0 エントリに再統合。最重要: **/import（Claude Code からの設定・チャットインポート）**・`codex delete`・Bedrock APIキー認証＋認証情報暗号化保存（0.140）、Noise relay E2E 暗号化（0.141）、**rollout token budgets**・multi-agent delegation 3段階制御・indexed web-search（0.142）、**リモートプラグインデフォルト有効化**・システムプロキシ PAC/WPAD・Bedrock GPT-5.6（0.143）、**writes app-approval mode**・MCP対話型認証標準化（0.144）
- **specs/codex/commands.md** — `/delete`, `/import`, `/usage` を追加
- **specs/codex/configuration.md** — 0.140〜0.144 の注目デフォルト変更（MCP tool search / リモートプラグイン / システムプロキシ / token budgets 等）を追記

#### スキルエコシステム巡回（Phase 3.5）
- **kb/skills/_index.md** — `last_patrol` 2026-07-13。anthropics/skills 148K → 160.5K stars、claude.com/plugins 4ページ化（Frontend Design 1.05M installs 首位）、find-skills 2.5M installs、agentskills.io 44プラットフォーム
- **kb/skills/sources.md** — **openai/skills が 2026-06-22 に deprecated（#496）**。後継 openai/plugins（180件）を巡回対象に追加、旧リポジトリは優先度「低（凍結）」に降格。developers.openai.com/codex/skills の learn.chatgpt.com への308リダイレクトを注記
- **kb/skills/recommended.md** — インストール数更新のみ、**Tier 変動なし**（mattpocock 系 grill-me / grill-with-docs と Microsoft Azure 系の top10 定着を確認したが需要不明のため候補記録に留める）

### PR
- https://github.com/nomuvan-dev/harness-harness/pull/93 — merged 2026-07-13

---

## 2026-06-09 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**変更なし**。最新は v2.1.168（2026-06-06）で前回巡回時点から進展なし）/ `whats-new/2026-w23` 未公開（404 継続）
- Codex CLI: GitHub Releases（**新版あり**。`rust-v0.138.0-alpha.7` が 2026-06-08 14:47 UTC 公開）
- スキルエコシステム: 前回 2026-06-01 から 8 日経過 → Phase 3.5 実行

### 検出された変更と更新内容

#### Codex 0.138.0-alpha.7（2026-06-08）
- **specs/codex/changelog.md** — 0.138.0-alpha.7 セクション新設。GitHub Releases 本文は空のため、`rust-v0.138.0-alpha.6` 以降の `main` コミット 14 件から主要変更点を整理。最終更新日を 2026-06-09 に更新
  - 主要変更: **MAv2 residency LRU**（アイドル v2 サブエージェントを `ThreadManager` から退去、論理識別と residency を分離）、**MAv2 並列実行カウント方式変更**（論理エージェント数 → アクティブ非 root v2 ターン数、`/goal` のアイドル継続は除外）、**MAv2 ツール `close_agent` → `interrupt_agent` リネーム（v2 のみ）**（`Op::Interrupt` を送出、対象は registered のまま維持、root/self ターゲット拒否、v1 サーフェスは変更なし）、**code mode で standalone web search 有効化**（`/v1/alpha/search` プレーンテキスト出力対応）、**unified exec で approval/sandbox 決定保持**（zsh-fork ランタイム経由のバグ修正、`WithAdditionalPermissions` は bounded 経路）、**TUI MCP startup をスレッドスコープ化**（`mcpServer/startupStatus/updated` に nullable `threadId` 追加、サブエージェント由来失敗を親トランスクリプトから隔離）、**TUI `resume --last` / `fork --last` でプロンプト位置引数を受理**、**remote-control 汎用 404 で enrollment 維持**、core-plugins SKU 送信、`rusty_v8` 149.2.0、Bazel BuildBuddy シークレット

#### スキルエコシステム巡回（Phase 3.5）
- **kb/skills/_index.md** — `last_patrol` を 2026-06-09 に更新。claude.com/plugins 件数 72+ → 147+、anthropics/skills stars 140K+ → 148K+、openai/skills stars 15K+ → 21.7K+、find-skills installs 1.8M → 1.9M に更新
- **kb/skills/recommended.md** — `last_checked` を 2026-06-09 に更新。frontend-design installs 334K → 516K、find-skills installs 1.8M → 1.9M
- **Tier 変動なし**: Vercel surge（vercel-react-best-practices #3、agent-browser #4 が skills.sh top 10 に新規ランクイン）は確認したが、harness-harness 内の Vercel 需要が明確化するまで Tier B 追加は保留。Microsoft Azure 系も同様

### PR
- https://github.com/nomuvan-dev/harness-harness/pull/92 — merged 2026-06-09

---

## 2026-06-08 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**新版あり**。v2.1.168 が 2026-06-06 公開、バグ修正・信頼性改善のみ）/ `whats-new/2026-w23` 未公開（404 継続。w23 は 2026-06-01〜05 範囲を想定）
- Codex CLI: GitHub Releases（**変更なし**。最新は 0.138.0-alpha.6（2026-06-06）で前回巡回時点から進展なし）
- スキルエコシステム: 前回 2026-06-01 から 7 日 → Phase 3.5 スキップ（7 日以内）

### 検出された変更と更新内容

#### Claude Code v2.1.168（2026-06-06）
- **specs/claude/changelog.md** — v2.1.168 セクション新設（バグ修正・信頼性改善のみ。ユーザー向け新機能なし）。最終更新日を 2026-06-08 に更新

### PR
- https://github.com/nomuvan-dev/harness-harness/pull/91 — merged 2026-06-08

---

## 2026-06-07 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**新版あり**。v2.1.166 が 2026-06-06 公開、v2.1.167 が同日公開）/ `whats-new/2026-w23` 未公開（404 継続）
- Codex CLI: GitHub Releases（**新版あり**。0.138.0-alpha.5 が 2026-06-05、0.138.0-alpha.6 が 2026-06-06 公開）
- スキルエコシステム: 前回 2026-06-01 から 6 日 → Phase 3.5 スキップ（7 日未満）

### 検出された変更と更新内容

#### Claude Code v2.1.166（2026-06-06）
- **specs/claude/changelog.md** — v2.1.166 セクション新設。最終更新日を 2026-06-07 に更新
  - 主要新機能: `fallbackModel` 設定（最大 3 つの fallback モデル）、`--fallback-model` のインタラクティブセッション適用、`permissions.deny` ツール名位置の glob サポート（`"*"` で全 deny、`permissions.allow` は MCP 以外の glob 拒否）、クロスセッション `SendMessage` のセキュリティ強化（中継メッセージはユーザー権限を持たない）、`MAX_THINKING_TOKENS=0` / `--thinking disabled` / per-model toggle が Claude API 経由の thinking 既定モデルを無効化、fallback モデルでのターン自動再試行、`claude update` のターゲットバージョン事前告知、`claude agents` の URL によるセッションフィルタ
  - 主要修正: 画像処理連続エラーと余分トークン消費、worker registration 中断時のリモートセッション復旧、JetBrains 2026.1+ ターミナルチラつき、Kitty keyboard protocol 上の `Shift+非ASCII`、Windows PowerShell コマンド検証ハング、macOS orphan `claude --bg-pty-host`、音声モード `/login` 修正、Managed settings の invalid エントリで全 policy silently 無効化、`allowedMcpServers` / `deniedMcpServers` の `${VAR}` 参照、`claude agents` 内 worktree 再オープン時のクラッシュループ、Ctrl+O トランスクリプトの thinking 二重描画
- **specs/claude/configuration.md** — `fallbackModel` を model 群に追加。`permissions.allow` / `permissions.deny` 行に v2.1.166 の glob ルール挙動を追記。env vars 表に `MAX_THINKING_TOKENS` の挙動変更を追加。settings 表末尾に Managed settings invalid エントリ堅牢化と `${VAR}` 参照修正の補足を追加。最終更新日を 2026-06-07 に更新
- **specs/claude/agent-teams.md** — `SendMessage` セクションにクロスセッション中継のセキュリティ強化（v2.1.166）を追記

#### Claude Code v2.1.167（2026-06-06）
- **specs/claude/changelog.md** — v2.1.167 セクション新設（バグ修正・信頼性改善のみ。ユーザー向け新機能なし）

#### Codex 0.138.0-alpha.5 / .6（2026-06-05〜06）
- **specs/codex/changelog.md** — 0.138.0-alpha.5 / .6 セクション新設。GitHub Releases 本文は空のため、`rust-v0.138.0-alpha.4` 以降の `main` コミット 57 件から主要変更点を整理。最終更新日を 2026-06-07 に更新
  - 主要変更: Responses Lite の override / standalone ツール / 専用トランスポートヘッダ、プラグイン `plugin` JSON 出力 / `plugin read` のリモート MCP 公開 / `plugin detail` で利用不可テンプレ公開 / TUI 起動高速化、MAv2 ペイロード暗号化 / v2 PAT サポート / Goal 拡張のコア挙動アラインメント完遂 (1/2, 2/2)、マネージドパーミッションプロファイル allowlist 強制 / exec policy ファイルシステム由来化 / Linux サンドボックスでの `socketpair` 許可（proxy 経路）、AGENTS.md discovery の論理パス維持、`resume --last` の state DB 優先、TUI 細部修正（コメントディレクティブ描画、ストリーミング空行抑制、キャンセル時カーソル復元、Windows composer 背景）、remote-control ペアリング状態 RPC / transport、app-server account token 使用量公開 (1/2)、`/usr/bin/bash` シェルフォールバック、Bazel 起動オプション安定化

### PR
- https://github.com/nomuvan-dev/harness-harness/pull/90 — merged 2026-06-07

---

## 2026-06-06 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**新版あり**。v2.1.163 が 2026-06-04 公開、v2.1.165 が 2026-06-05 公開。v2.1.164 は公式 changelog で欠番）/ `whats-new/2026-w23` 未公開（404 継続。w23 は 2026-06-01〜05 範囲）
- Codex CLI: GitHub Releases（**新版あり**。0.138.0-alpha.3 と alpha.4 が 2026-06-04 公開）
- スキルエコシステム: 前回 2026-06-01 から 5 日 → Phase 3.5 スキップ（7 日未満）

### 検出された変更と更新内容

#### Claude Code v2.1.163（2026-06-04）
- **specs/claude/changelog.md** — v2.1.163 セクション新設。最終更新日を 2026-06-06 に更新
  - 主要新機能: `requiredMinimumVersion` / `requiredMaximumVersion` managed settings（許容バージョン外なら起動拒否）、`/plugin list` コマンド（`--enabled`/`--disabled` フィルタ）、`/btw` の「c でコピー」ショートカット、Hooks の `Stop` / `SubagentStop` で `hookSpecificOutput.additionalContext` をサポート（hook エラー扱いではない通常応答）、Skills の `\$` エスケープ構文、`--resume` 時の stdio MCP サーバーへの `CLAUDE_CODE_SESSION_ID` 共有、バックグラウンドエージェントセッションのバックグラウンド更新（コールド再起動を待たない）
  - 主要修正: `claude -p` ハング修正（バックグラウンドコマンド未終了時 5 秒で SIGTERM）、Bedrock/Vertex/Foundry + `CI=true` の `claude -p` 認証エラー、v2.1.154 リグレッションの `$TMPDIR` 上書き範囲修正（サンドボックスコマンドのみに限定、Bazel/EDR Go 問題解消）、Windows 読み取り専用/OneDrive での session-env EEXIST、fresh config 起動中の組織 managed 権限ルール未適用、`claude agents` 再アタッチ時のバックグラウンドタスク喪失、`claude agents` Esc 不整列・数秒ハング、Hook `if: "Bash(...)"` 条件のサブシェル/`$()`誤発火、`Read(~/...)` deny の `$HOME` 経由 Bash 未ブロック
- **specs/claude/configuration.md** — settings table に `requiredMinimumVersion` / `requiredMaximumVersion` を追加。最終更新日を 2026-06-06 に更新
- **specs/claude/hooks.md** — section 6.4 Stop に `hookSpecificOutput.additionalContext` サポート（v2.1.163+）の説明と JSON 例を追加。最終更新日を 2026-06-06 に更新
- **specs/claude/skills-and-commands.md** — `/btw` 行に `c` キーでクリップボードコピー追記、`/plugin list` 行を新規追加。最終更新日を 2026-06-06 に更新
- **specs/claude/mcp.md** — v2.1.154 段落に `--resume` パスでも `CLAUDE_CODE_SESSION_ID` が stdio MCP サーバーに渡る旨を追記

#### Claude Code v2.1.165（2026-06-05）
- **specs/claude/changelog.md** — v2.1.165 セクション新設（バグ修正・信頼性改善のみ。ユーザー向け新機能なし）

#### Codex 0.138.0-alpha.3 / .4（2026-06-04）
- **specs/codex/changelog.md** — 0.138.0-alpha.3 / .4 セクション新設。GitHub Releases 本文は空のため、`rust-v0.138.0-alpha.2` 以降の `main` コミットから主要変更点を整理
  - 主要変更: Code mode からのツール名前空間除外、standalone 画像生成の保存パスヒント、モデル定義 reasoning effort のサポートと順序、`plugin list` JSON 出力へのマーケットプレースソース追加、`app-server -c` config 上書き、External agent セッション検知の境界整理、External agent migration の異種 MCP transport 混在ガード、AGENTS.md ロードを environment filesystem 経由に集約、`experimentalFeature/enablement/set` 整理、`response.processed` websocket リクエスト削除、`codex-analytics` 初期化時 forked thread id 発行、ThinLTO リリースバイナリ、Azure artifact 署名環境シークレット

### Phase 3.5（スキルエコシステム）スキップ
- `kb/skills/_index.md` の `last_patrol: 2026-06-01` から 5 日経過 → 7 日未満のためスキップ
- 次回スキル巡回は 2026-06-08 以降

### 結論
- Claude Code v2.1.163（2026-06-04）と v2.1.165（2026-06-05）、Codex 0.138.0-alpha.3/.4（2026-06-04）が前回巡回（2026-06-05）以降に公開されており、いずれも specs/ に反映済み
- v2.1.163 は managed settings の新キー 2 つ、`/plugin list` 新規コマンド、Hooks の `Stop`/`SubagentStop` の `additionalContext` 取り扱い拡張、Skills の `\$` エスケープ、stdio MCP への `--resume` 時 session ID 共有など、機能性変更が多くコマンド・hooks・settings の各 spec を横断更新
- v2.1.164 は公式 changelog で欠番（おそらく内部リリースのみ）。changelog.md にはそれが分かるよう v2.1.165 → v2.1.163 の順で記載
- mapping/ への影響なし

---

## 2026-06-05 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**新版あり**。v2.1.162 が 2026-06-03 公開）/ `whats-new/2026-w23` 未公開（404 継続。w23 は 2026-06-01〜05 範囲）
- Codex CLI: GitHub Releases（**新版あり**。0.137.0 stable が 2026-06-04 公開、0.138.0-alpha.1 と alpha.2 が同 2026-06-04 公開）
- スキルエコシステム: 前回 2026-06-01 から 4 日 → Phase 3.5 スキップ（7 日未満）

### 検出された変更と更新内容

#### Claude Code v2.1.162（2026-06-03）
- **specs/claude/changelog.md** — v2.1.162 セクション新設。最終更新日を 2026-06-05 に更新
  - 主要新機能・改善: `claude agents --json` に `waitingFor` フィールド追加、ネイティブビルドで `--tools` 指定時に Grep / Glob 提供、`/effort` 永続化確認、スラッシュコマンド補完が即実行ではなくプロンプト挿入になる挙動変更、Remote Control が起動メッセージから永続フッターピルへ、`Windsurf` → `Devin Desktop` リネーム、起動出力削減、launch-prompt 警告のピン留め、失敗ターンのコンパクト警告化、`claude update` 起動検証強化
  - 主要セキュリティ修正: `WebFetch` パーミッションルールが事前承認ドメインに適用されない問題（明示ルールが事前承認に優先するように）、Windows でバックスラッシュ / 大文字小文字違いのパーミッションルールがマッチしない問題（`Read` deny ルールが Glob/Grep からもファイルを隠すように）
  - その他主要修正: ターン開始時の Esc 割り込みが stream-json / SDK セッションで silently drop される問題、絵文字含む classifier クエリでの API 400、MCP `timeout` <1000ms の watchdog floor 問題、LSP `workspaceSymbol` の空結果問題、`claude agents` の表示幅・画像ペースト・session 名切り詰め問題、バックグラウンドセッションのサービス起動失敗時会話喪失、深い `CLAUDE_CODE_TMPDIR` でクロスセッション `SendMessage` が壊れる問題、実行中バックグラウンドセッション 5 秒 stall

#### Codex 0.137.0 stable（2026-06-04）
- **specs/codex/changelog.md** — 0.137.0 stable セクション新設。リリースノートは空で内容は 0.137.0-alpha.5 と同等のため、既存 alpha.4/.5 節への参照誘導を追記

#### Codex 0.138.0-alpha.1 / .2（2026-06-04）
- **specs/codex/changelog.md** — 0.138.0-alpha.1 / .2 セクション新設。GitHub Releases 本文は空のため、`rust-v0.137.0` 以降の `main` コミットから主要変更点を整理
  - 主要変更: Code mode でローカル画像パスをモデルに公開（Windows カバレッジ復元）、Codex worktree への Bazel 設定コピー、MAv2 設定のカタログ化（`feat: catalog multi-agent v2 config`）と MAv2 プロンプト微調整、リモートプラグインのデフォルトプロンプト保持、`/goal edit` 複数行ペースト再修正、app-server account session protocol（profile-switcher の 1/2）、コア `exec` 経路から `SandboxPolicy` を排除、リモート圧縮時のオーバーサイズ tool output 書き換え、`/diff` 等の git enrichment ガード、`codex-pr-body` で confidential references 回避、forked スレッド名継承修正

### Phase 3.5（スキルエコシステム）スキップ
- `kb/skills/_index.md` の `last_patrol: 2026-06-01` から 4 日経過 → 7 日未満のためスキップ
- 次回スキル巡回は 2026-06-08 以降

### 結論
- Claude Code v2.1.162（2026-06-03）、Codex 0.137.0 stable + 0.138.0-alpha.1/.2（2026-06-04）が前回巡回（2026-06-04）以降に公開されており、いずれも specs/claude/changelog.md と specs/codex/changelog.md に反映済み
- v2.1.162 のセキュリティ修正（WebFetch ルール / Windows パーミッション）は configuration.md にバックスラッシュや事前承認ドメインに関する既存セクションが無いため、changelog の記述のみで完結
- mapping/ への影響なし

---

## 2026-06-04 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**新版あり**。v2.1.161 が 2026-06-02 公開）/ `whats-new/2026-w23` 未公開（404 継続）
- Codex CLI: GitHub Releases（**新版あり**。0.137.0-alpha.4 と alpha.5 が 2026-06-03 公開、0.136.0 stable 以降のプレリリース系列）
- スキルエコシステム: 前回 2026-06-01 から 3 日 → Phase 3.5 スキップ（7 日未満）

### 検出された変更と更新内容

#### Claude Code v2.1.161（2026-06-02）
- **specs/claude/changelog.md** — v2.1.161 セクション新設。最終更新日を 2026-06-04 に更新
  - 主要新機能・変更: `OTEL_RESOURCE_ATTRIBUTES` をメトリクスのラベル化（Team/Repo スライス）、`claude agents` 行で `done/total` 表示・peek で最長実行中表示、`/mcp` 未使用 claude.ai connector 折りたたみ、並列ツール実行の独立化（Bash 失敗が他をキャンセルしない）、Linux fullscreen クリップボード `wl-copy`/`xclip`/`xsel` + PRIMARY、`/effort` ダイアログ・ワークフローアニメーション・プロンプトキーワード shimmer の Reduce motion 遵守
  - 主要セキュリティ修正: `claude mcp list`/`get`/`add` がシークレットを出力する問題を修正（`${VAR}` 非展開・認証ヘッダー/URL 内シークレット redact）
  - 主要バグ修正: `forceLoginOrgUUID`/`forceLoginMethod` のサードパーティプロバイダブロック（v2.1.146 リグレッション）、`/usage-credits` の Team/Enterprise admin 再ログイン誤動作、`/autofix-pr` の git worktree 内誤検知、`--resume` ピッカーの非 worktree 環境表示、Workflow `isolation: "worktree"` のバックグラウンドセッション編集ブロック、Windows hooks の `/usr/bin/bash` 明示失敗、OTEL ログイベント初期化前の silent drop、バックグラウンドセッションの stale モデル、`.claude/worktrees/` オーファンスイープ
- **specs/claude/configuration.md** — `OTEL_RESOURCE_ATTRIBUTES` をメトリクスラベル用途として行追加。`forceLoginOrgUUID` / `forceLoginMethod` 行に v2.1.146〜v2.1.160 リグレッション修正注記
- **specs/claude/mcp.md** — §3.2 に v2.1.161 シークレット redaction（`claude mcp list`/`get`/`add`）と `/mcp` connector 折りたたみを記録。最終更新日を 2026-06-04 に更新
- **specs/claude/skills-and-commands.md** — `/effort` 行に Reduce motion 遵守、`/mcp` 行に connector 折りたたみ、`/usage-credits` 行に Team/Enterprise admin 修正を追記。最終更新日を 2026-06-04 に更新

#### Codex CLI 0.137.0-alpha.4 / alpha.5（2026-06-03、プレリリース）
- **specs/codex/changelog.md** — 0.137.0-alpha.4 / alpha.5 セクションを新設（リリースノートが空のため `main` ブランチコミットから整理）。最終更新日を 2026-06-04 に更新
  - 主要新機能（3 大テーマ）: **v1 Skills 拡張**（per-turn カタログ解決、プロンプト注入、scaffold、manifest 検証）、**Multi-Agent v2（MAv2）dogfood デフォルト化**（`assign_task`→`followup_task` 改名、`close_agent` 自己ターゲット拒否、`hide_spawn_agent_metadata` デフォルト `true`、per-thread runtime metadata）、**Cloud config bundle 大規模リファクタ**（EDU 取得、MITM CA trust 子環境伝達、runtime 切替）
  - その他: Goal 拡張（idle continuation、GoalApi、`/goal edit` 複数行ペースト修正、ステアリングテンプレ化）、remote-control RPCs + pairing start + `environmentId`、TUI F1〜F24 キーマップ、検索可能セレクションメニューでペースト許可、standalone 画像生成を Code Mode で公開、並列 standalone web search、コールド rollout 圧縮 + counters/histograms + スニペット再利用、Windows BuildBuddy Bazel wrapper・UAC マニフェスト・PDB staging・thread resume パス修正
  - 補足: 公式リリースノートは空、安定版 0.137.0 リリース時に内容を再確認・統合する旨を specs に明記

#### スキルエコシステム（Phase 3.5）
- スキップ（`kb/skills/_index.md` の `last_patrol: 2026-06-01` から 3 日経過のみ、7 日未満）

#### キャッシュ
- **.patrol-cache/url-metadata.json** — `last_patrol` を 2026-06-04 に更新。Claude Code changelog / Codex Releases / settings.md / env-vars / commands / mcp.md の `status` を `changed` へ遷移し、v2.1.161 と 0.137.0-alpha 検出要点を `notes` に記録

### 注記
- v2.1.161 はテレメトリ強化（OTEL_RESOURCE_ATTRIBUTES）、アクセシビリティ向上（Reduce motion 遵守）、セキュリティ修正（mcp コマンドのシークレット redact）、リグレッション修正（v2.1.146 Bedrock/Vertex/Foundry/Mantle ブロック）が主軸の堅実なリリース
- 0.137.0-alpha 系は Codex CLI の構造的進化（Skills 拡張による per-turn カタログ注入、MAv2 dogfood デフォルト化、cloud config bundle への基盤移行）が同時進行する大型シリーズ。安定版 0.137.0 リリース時に specs/codex/changelog.md を再整理する余地あり
- mapping/ への影響は限定的: Codex の Skills 拡張は Claude Code の `.claude/skills/` plugin autoload（v2.1.157）と概念的に近接。MAv2 は Claude Code の Dynamic workflows（v2.1.154）と用途が重なる。両者の対応関係は安定版 0.137.0 確定後に整理予定

---

## 2026-06-03 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**新版あり**。v2.1.160 が 2026-06-02 公開）/ `whats-new/2026-w23` 未公開（404 継続）
- Codex CLI: GitHub Releases（**新版なし**。0.136.0 stable 2026-06-01 が最新のまま）
- スキルエコシステム: 前回 2026-06-01 から 2 日 → Phase 3.5 スキップ（7 日未満）

### 検出された変更と更新内容

#### Claude Code v2.1.160（2026-06-02）
- **specs/claude/changelog.md** — v2.1.160 セクション新設。最終更新日を 2026-06-03 に更新
  - 主要新機能・変更: シェル起動ファイル (`.zshenv` / `.zlogin` / `.bash_login`) と `~/.config/git/` への書き込みプロンプト追加、`acceptEdits` モードでビルドツール設定ファイル (`.npmrc`, `.yarnrc*`, `bunfig.toml`, `.bazelrc`, `.pre-commit-config.yaml`, `.devcontainer/` 等) プロンプト追加、Dynamic workflow トリガーキーワード `workflow` → `ultracode` リネーム、`CLAUDE_CODE_OPUS_4_6_FAST_MODE_OVERRIDE` 環境変数削除、Edit の read-before-edit を単一ファイル `grep`/`egrep`/`fgrep` でも満たすよう緩和
  - 主要バグ修正: WSL の copy-on-select クリップボード（PowerShell interop 化）、`claude agents` セッション復元時の履歴喪失、バックグラウンドセッション夜間 retire 再アタッチ
- **specs/claude/configuration.md** — `CLAUDE_CODE_OPUS_4_6_FAST_MODE_OVERRIDE` を v2.1.160 削除（no-op）として注記。Workflow キーワードトリガー注記に `workflow` → `ultracode` リネーム追記
- **specs/claude/skills-and-commands.md** — `/workflows` 行にトリガーキーワード `ultracode` リネーム追記

#### Codex CLI
- 変更なし（0.136.0 stable 2026-06-01 が最新のまま、0.137.x の alpha 等はまだ未公開）

#### スキルエコシステム（Phase 3.5）
- スキップ（`kb/skills/_index.md` の `last_patrol: 2026-06-01` から 2 日経過のみ、7 日未満）

#### キャッシュ
- **.patrol-cache/url-metadata.json** — `last_patrol` を 2026-06-03 に更新。Claude Code changelog の `status` を `changed` へ遷移し、v2.1.160 検出要点を `notes` に記録。Codex Releases は `no_change` で notes 更新のみ

### 注記
- v2.1.160 はセキュリティ・体験改善が中心の比較的大きなリリース。`workflow` キーワードのリネームは既存ユーザーの筋肉記憶に影響するため、specs 3 箇所（changelog / configuration / skills-and-commands）で明記
- mapping/ への影響なし（Codex 側に対応概念がないため）

---

## 2026-06-02 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**新版あり**。v2.1.159 が 2026-05-31 公開）/ `whats-new/2026-w23` 未公開（404 継続）
- Codex CLI: GitHub Releases（**新版あり**。0.136.0 stable が 2026-06-01 公開、0.135.0 → 0.136.0）
- スキルエコシステム: 前回 2026-06-01 から 1 日 → Phase 3.5 スキップ（7 日未満）

### 検出された変更と更新内容

#### Claude Code v2.1.159（2026-05-31）
- **specs/claude/changelog.md** — v2.1.159 を 1 行で追記（内部インフラ改善のみ、ユーザー向け変更なし）。最終更新日を 2026-06-02 に更新

#### Codex CLI 0.136.0 stable（2026-06-01、0.136.0-alpha.1 → stable）
- **specs/codex/changelog.md** — 0.136.0 stable セクションを新設。0.136.0-alpha.1 は履歴目的で残置し stable への参照リンクを追加。最終更新日を 2026-06-02 に更新
  - 主要新機能: セッションアーカイブ（`/archive` / `codex archive` / `codex unarchive`）、TUI Markdown 強化（OSC 8 リンク・key/value テーブル）、`codex app-server --stdio`、`CODEX_API_KEY` リモート登録、Windows `codex sandbox setup --elevated`（alpha）、feature-gated standalone 画像生成 ext、Bedrock GPT-5.5 + API キー region フォールバック、`experimental_request_user_input` トグル
  - 主要セキュリティ修正: `/diff` でリポジトリ提供 Git ヘルパー実行を防止、PowerShell パーサ実行を非 Windows で回避、exec-server websocket Origin ヘッダ拒否、sandbox deny-read を safe-command / approval-bypass 経路でも維持
  - 認証: ChatGPT access token を 5 分 expiry 前に refresh、`refresh_token_reused` を relogin-required として扱う
- **specs/codex/commands.md** — `/archive` を 1.4 セッション管理表に追加（CLI 等価 `codex archive` / `codex unarchive` を併記）。最終更新日を 2026-06-02 に更新

#### スキルエコシステム（Phase 3.5）
- スキップ（`kb/skills/_index.md` の `last_patrol: 2026-06-01` から 1 日経過のみ、7 日未満）

#### キャッシュ
- **.patrol-cache/url-metadata.json** — `last_patrol` を 2026-06-02 に更新。Claude Code changelog と Codex Releases の `status` を `changed` へ遷移し、検出した新版の要点を `notes` に記録

### 注記
- Codex 0.136.0 は alpha.1 から stable への昇格で、安定版変更点が公開された。`/archive` という新規ユーザー機能が増えたため commands.md へも反映
- Claude Code v2.1.159 は内部のみで仕様反映なし（changelog 1 行のみ）。w23 ダイジェスト未公開のためレビュー対象なし
- mapping/ への影響なし（Codex 側の `/archive` は Claude Code に直接対応する機能がなく、変換ルール変更不要）

---

## 2026-06-01 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**新版なし**。v2.1.158 が依然最新）/ `whats-new/2026-w21` / `whats-new/2026-w22` 公開（前回は 404）
- Codex CLI: GitHub Releases（**新版なし**。0.136.0-alpha.1 / 安定版 0.135.0 のまま）
- スキルエコシステム: 前回 2026-05-24 から 8 日 → Phase 3.5 実行

### 検出された変更と更新内容

#### Claude Code: security-guidance プラグインの追記（w22 featured）
- **specs/claude/skills-and-commands.md** — §4.7「security-guidance プラグイン（公式 / 2026-w22 featured）」を追加。3 段階レビュー（per-edit パターン / end-of-turn diff / commit·push agentic）、`.claude/claude-security-guidance.md` と `.claude/security-patterns.yaml` のカスタムルール、`ENABLE_*` 環境変数によるレイヤー別無効化、登録される hook 構成を記録。要 v2.1.144 以降、Python 3.8 以降。`SessionStart/UserPromptSubmit/PostToolUse(Edit·Write·NotebookEdit, Bash filtered to git commit/push)/Stop` のみで実装されており、harness-harness 側のフック実装の参考になる

#### Claude Code 週次ダイジェスト確認（情報のみ。仕様反映済）
- `2026-w21`（v2.1.143–149）: Auto mode の Pro / Sonnet 4.6 拡大、`/usage` のカテゴリ別内訳、`/code-review` 導入 — いずれも既に specs/claude/changelog.md 該当バージョン項に反映済み
- `2026-w22`（v2.1.150–157）: Opus 4.8、dynamic workflows、security-guidance、fast mode on Opus 4.8 — security-guidance のみ未反映だったため §4.7 として今回追記

#### スキルエコシステム（Phase 3.5）
- **kb/skills/_index.md** — `last_patrol: 2026-06-01` に更新。skills.sh のトップ install 数を 1.5M → 1.8M に更新
- **kb/skills/recommended.md** — `last_checked: 2026-06-01` に更新。`find-skills` の installs 表記を 1.4M → 1.8M に更新
- 観測: skills.sh トップ 10 の半数近くを Microsoft Azure 系（microsoft-foundry, azure-ai, azure-hosted-copilot-sdk, azure-compute）が占める。Tier B 入りは harness-harness の Azure 関連需要が出てから検討（今回は据え置き）
- 観測: `anthropics/skills` リポは 8 日で 140K → 145K stars（+5K）。トップレベル構成変更なし

#### キャッシュ
- **.patrol-cache/url-metadata.json** — w21 / w22 を `published` へ遷移、security-guidance ドキュメント URL を新規登録、スキルエコシステム URL を 2026-06-01 で更新

### 注記
- 今巡回は新バージョンなし。直近の週次ダイジェスト 2 本（w21 / w22）が遅れて公開されたことで、changelog 項目に対応する「公式が featured とした機能」を再確認できた。security-guidance だけが specs/未反映だったため §4.7 で補完
- security-guidance プラグインは hook-only 構成のため、harness-harness の create-harness / diagnose-harness フローでフックレビュー機構の reference 実装として参照可能

---

## 2026-05-31 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.156 / 2.1.157 / 2.1.158** リリース。前回比 3 版増。v2.1.155 は欠番）
- Codex CLI: GitHub Releases（**0.136.0-alpha.1** がプレリリース公開、安定版は 0.135.0 のまま）
- スキルエコシステム: 前回 2026-05-24 から 7 日 → 7日以内のため Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.156 / v2.1.157 / v2.1.158 追記
- **specs/claude/changelog.md** — v2.1.158（Auto mode の Bedrock/Vertex/Foundry 対応）、v2.1.157（`.claude/skills/` 配下プラグイン自動ロード、`claude plugin init`、`/plugin` autocomplete、`agent` 設定参照、`EnterWorktree` 切替、`OTEL_LOG_TOOL_DETAILS` 拡張、Workflow キーワードトリガー設定、起動バナー整理ほか）、v2.1.156（Opus 4.8 thinking blocks API エラー修正）、v2.1.155 欠番注記
- **specs/claude/configuration.md** — `CLAUDE_CODE_ENABLE_AUTO_MODE` 環境変数追加（v2.1.158）、`OTEL_LOG_TOOL_DETAILS` の `tool_decision.tool_parameters` 拡張注記、Workflow キーワードトリガー設定注記
- **specs/claude/skills-and-commands.md** — `.claude/skills/` 配下のプラグイン自動ロードと `claude plugin init` を「4.2.1」として追記、`/plugin` 引数 autocomplete 注記、`claude agents` の `agent` 設定参照を v2.1.157 注記

#### Codex CLI 0.136.0-alpha.1 追記
- **specs/codex/changelog.md** — プレリリース版エントリ追加（変更点は安定版公開時に追記）

#### キャッシュ
- **.patrol-cache/url-metadata.json** — v2.1.158 観測、0.136.0-alpha.1 観測、関連 URL ハッシュ更新

### 注記
- `.claude/skills/` 配下のプラグイン自動ロード（v2.1.157）はマーケットプレースなしでローカルプラグインを実験できる重要パス。harness-harness 内のスキル開発フローと相性が良い
- `EnterWorktree` の管理 worktree 間切替（v2.1.157）は worktree 運用を簡素化する。docs/conventions.md の worktree 規約に追記の余地あり（別タスク）
- Workflow キーワードトリガー設定（v2.1.157）は v2.1.154 の Dynamic workflows 暴発抑止策。skill/コマンド名に "workflow" を含む場合の影響を要確認
- 0.136.0-alpha.1 はプレリリース。安定版公開まで harness 推奨は 0.135.0 のまま

---


### 巡回対象URL
- Claude Code: changelog（**v2.1.154 リリース 2026-05-28** — Opus 4.8 メジャーリリース）
- Claude Code: llms.txt / w21-w23 digest（依然未公開 — w21 は 12 日超遅延）
- Codex CLI: GitHub Releases（0.135.0 stable のまま、新版なし）
- スキルエコシステム: 前回 2026-05-24 から 6 日 → 7 日以内のため Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.154 追記（Opus 4.8 メジャーリリース）
- **specs/claude/changelog.md** — v2.1.154（2026-05-28）エントリ追加。Opus 4.8、Dynamic workflows、Lean system prompt デフォルト化、`/simplify` クリーンアップ専用化、`/effort` ラベル変更、`/chrome` ブラウザ選択、プラグイン `defaultEnabled` など
- **specs/claude/configuration.md** — `<plugin>.defaultEnabled` 設定追加、`CLAUDE_CODE_OPUS_4_6_FAST_MODE_OVERRIDE` 非推奨注記（2026-06-01 削除予定）
- **specs/claude/skills-and-commands.md** — `/simplify` v2.1.154 でクリーンアップ専用に変更、`/workflows` 追加、`/effort` ラベル変更注記、`/chrome` ブラウザ選択注記
- **specs/claude/mcp.md** — `claude mcp list/get` のパイプ出力時 `⏸ Pending approval` 表示、Stdio MCP サーバーへの `CLAUDE_CODE_SESSION_ID` / `CLAUDECODE=1` 注記

#### キャッシュ
- **.patrol-cache/url-metadata.json** — v2.1.154 観測、関連ページのハッシュ更新

### 注記
- v2.1.154 は Opus 4.8 を伴うメジャーリリース。Lean system prompt のデフォルト化と多肢選択プロンプト抑制は CLAUDE.md / philosophy.md の前提に直接影響しないが、AI挙動への影響として認識
- Dynamic workflows（`/workflows`）は数十〜数百エージェント並列のメカニズム。ハーネス側の長時間ワークフロー設計に新たな選択肢
- `/simplify` の挙動変更で `simplify` スキル（ローカル）と公式 `/simplify` の意味が再び乖離。kb/skills/recommended.md 側のスキル説明見直しは別タスクで検討
- Opus 4.6 fast mode override 環境変数の削除予定（2026-06-01）→ 関連ハーネスで使用がないか確認推奨
- 公式 settings ドキュメントは v2.1.154 反映が遅延。changelog 元データから補完

---

## 2026-05-29 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.153 リリース 2026-05-28** — 小規模リリース）
- Claude Code: llms.txt / w21-w23 digest（依然未公開 — Fri 2026-05-29、w21 は 11 日超遅延）
- Codex CLI: GitHub Releases（**0.135.0 stable リリース 2026-05-28** — alpha.1〜2 を経て同日 stable 昇格）
- スキルエコシステム: 前回 2026-05-24 から 5 日 → 7 日以内のため Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.153 追記（minor feature + fix release）
- **specs/claude/changelog.md** — v2.1.153（2026-05-28）エントリ追加。最終更新日を 2026-05-29 に
- **specs/claude/configuration.md** — `statusLine` に `COLUMNS` / `LINES` 環境変数注記、プラグインマーケットプレース `skipLfs` オプション追加

#### Codex 0.135.0 追記（stable）
- **specs/codex/changelog.md** — 0.135.0（2026-05-28）エントリ追加。`codex doctor` 拡張診断、`/status` リモート接続情報、Vim text-object、`/permissions` named profile、bundled zsh helper、Python SDK Sandbox プリセットなど
- **specs/codex/commands.md** — `/permissions` named profile、`/status` リモート情報、`codex doctor` 拡張診断を該当行に追記

#### キャッシュ
- **.patrol-cache/url-metadata.json** — v2.1.153、Codex 0.135.0 stable 観測、w21/w22/w23 digest 未公開状態を反映

### 注記
- v2.1.153 は minor release（major feature なし）。`statusLine` に端末サイズ環境変数が渡るようになったのは status line スクリプト設計に影響あり
- Codex 0.135.0 で `/permissions` が named permission profile に対応 → ハーネス側で profile プリセット集約パターンを検討余地あり
- w21 digest 未公開が 11 日継続 → llms.txt 公開ペースの恒常的変化の可能性、要観察

---

## 2026-05-28 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.152 リリース 2026-05-27** — v2.1.151 は欠番、changelog 上 v2.1.150 → v2.1.152 に直接ジャンプ）
- Claude Code: llms.txt / w21-w22 digest（依然未公開 — Thu 2026-05-28、w21 は 9 日超遅延）
- Codex CLI: GitHub Releases（**0.134.0 stable リリース 2026-05-26** — alpha.1〜3 を経て stable 昇格）
- スキルエコシステム: 前回 2026-05-24 から 4 日 → 7 日以内のため Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.152 追記（major feature release）
- **specs/claude/changelog.md** — v2.1.152（2026-05-27）エントリ追加。v2.1.151 欠番の注記も付与。最終更新日を 2026-05-28 に
- **specs/claude/skills-and-commands.md** — `disallowed-tools` フロントマター追加、`/code-review --fix` 説明追加、`/simplify` 復活（`/code-review --fix` エイリアス）、`/reload-skills` 新規コマンド追加
- **specs/claude/hooks.md** — `MessageDisplay` フックイベント追加、`SessionStart` フックの `reloadSkills` / `sessionTitle` 機能追加
- **specs/claude/configuration.md** — Managed setting `pluginSuggestionMarketplaces` 追加、環境変数 `OTEL_METRICS_INCLUDE_ENTRYPOINT` 追加

#### Codex 0.134.0 追記（stable）
- **specs/codex/changelog.md** — 0.134.0（2026-05-26）エントリ追加。会話履歴検索、`--profile` 統一、MCP per-server env / OAuth、`readOnlyHint` 並列、Windows TUI VT 修正など
- **specs/codex/configuration.md** — `--profile-v2` → `--profile` への統合と legacy `[profiles]` 拒否を反映
- **specs/codex/mcp.md** — OAuth options、per-server env targeting、`readOnlyHint` 並列実行、connector schema 圧縮を追記
- **specs/codex/commands.md** — セッションピッカーでのローカル会話履歴検索（rollout-backed）を resume 節に追記

#### キャッシュ
- **.patrol-cache/url-metadata.json** — v2.1.152、Codex 0.134.0 stable 観測、w21/w22 digest 未公開状態を反映

### 注記
- v2.1.151 は欠番（公式 changelog で v2.1.150 → v2.1.152 に直接続く）
- v2.1.152 は major feature release。特に `MessageDisplay` フックと `SessionStart.reloadSkills` はハーネスのスキル動的注入パターンを大きく変える可能性あり
- Codex 0.134.0 で `--profile` がプライマリ昇格、legacy v1 `[profiles]` 拒否は **破壊的変更**。既存設定の移行が必要
- mapping/ への波及: `SessionStart.reloadSkills` は Codex 側の SessionStart hook で類似挙動が可能か要追加調査（次回タスク化候補）

---

## 2026-05-24 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.149 リリース 2026-05-22** + **v2.1.150 リリース 2026-05-23**。v2.1.149 は `/usage` カテゴリ別内訳・`/diff` キーボードスクロール・GFM タスクリスト・Enterprise `allowAllClaudeAiMcps` managed setting・`/feedback` の圧縮前文脈包含・複数の PowerShell 権限バイパス＆sandbox セキュリティ修正。v2.1.150 は内部インフラ改善のみ）
- Claude Code: llms.txt / w21 digest（依然未公開 — 巡回時点）
- Codex CLI: GitHub Releases（**0.133.0 stable のまま**。0.134.0 系は alpha.1〜3 が 2026-05-22〜23 にタグ付けされたが alpha 段階のため spec 未反映）
- スキルエコシステム: 前回 2026-05-16 から 8 日 → 7 日超のため Phase 3.5 実施

### 検出された変更と更新内容

#### Claude Code v2.1.149 / v2.1.150 追記
- **specs/claude/changelog.md** — v2.1.149（2026-05-22）と v2.1.150（2026-05-23）エントリ追加。最終更新日を 2026-05-24 に
- **specs/claude/configuration.md** — `allowAllClaudeAiMcps` Managed setting（Enterprise）を v2.1.149 として追加
- **specs/claude/skills-and-commands.md** — `/usage` の説明に v2.1.149 のカテゴリ別内訳（skills / subagents / plugins / MCPサーバー単位コスト）追記

#### スキルエコシステム巡回（Phase 3.5）
- **anthropics/skills** — 140K stars（前回 135K から増加）。`skills/` 配下のカテゴリ構造に変化なし。Tier 昇格対象なし
- **skills.sh** — find-skills 1.5M installs 横ばい。Top-10 構成不変（vercel-labs / anthropics / microsoft Azure 寡占）。新規昇格対象なし
- **kb/skills/_index.md** — `last_patrol: "2026-05-24"`、anthropics/skills の stars 表記を 140K+ に更新

#### キャッシュ
- **.patrol-cache/url-metadata.json** — v2.1.149/150、Codex 0.134.0-alpha 観測、skills.sh / anthropics/skills 巡回結果を反映

### 注記
- v2.1.149 にはセキュリティ修正が複数（PowerShell 権限バイパス、sandbox 書き込み許可リスト、PWD/OLDPWD/DIRSTACK 追跡）含まれる。本変更一覧でも明記
- Codex 0.134.0 系は alpha 段階のため spec/changelog 未反映。stable 昇格時に追記する
- mapping/ への波及なし（新機能はいずれも Claude Code 専有または既存対応の延長）

---

## 2026-05-23 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.147 リリース 2026-05-21** + **v2.1.148 リリース 2026-05-22** — 前回 2026-05-22 巡回時に v2.1.147 の内容を誤って v2.1.146 と記録していた。公式 changelog 上 v2.1.146 は存在せず、2.1.145 → 2.1.147 に直接ジャンプしている）
- Claude Code: llms.txt / w21 digest（依然未公開 — Sat 2026-05-23）
- Codex CLI: GitHub Releases（**0.133.0 stable のまま** — 新規リリースなし。alpha タグも 0.133.0 系のみ）
- スキルエコシステム: 前回 2026-05-16 から 7 日 → 7 日以内のため Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code バージョン番号訂正
- **specs/claude/changelog.md** — `## v2.1.146 (2026-05-21)` セクションを `## v2.1.147 (2026-05-21)` にリネーム。本文は変更なし（公式 v2.1.147 と一致）
- **specs/claude/skills-and-commands.md** — `/code-review` バンドルスキル説明のリネーム経緯注記を `v2.1.146` → `v2.1.147` に訂正

#### Claude Code v2.1.148 追記
- **specs/claude/changelog.md** — v2.1.148（2026-05-22）エントリ追加。内容は Bash ツール exit code 127 リグレッション修正のみ（v2.1.147 起因の hotfix）。最終更新日を 2026-05-23 に

#### キャッシュ
- **.patrol-cache/url-metadata.json** — 巡回キャッシュ更新（v2.1.147 / v2.1.148 / 0.133.0 / w21 依然未公開）

### 注記
- 前回パトロール（PR #77）で v2.1.146 と記録した内容は実体としては v2.1.147 だった。公式 changelog ページが当時のドラフト状態だった可能性が高いが、再取得で v2.1.146 が存在しないことを確認。バージョン番号のみ訂正
- v2.1.148 は v2.1.147 の Bash exit code 127 リグレッションを修正する hotfix のみ。spec 構造に影響なし
- Codex 側は引き続き 0.133.0 が最新。MITM hook 等の新機構の周辺ドキュメントは前回更新で十分

---

## 2026-05-22 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.146 リリース 2026-05-21** — `/simplify` を `/code-review` にリネーム + effort level 引数化 + MCP リスト系ページネーション修正 + `forceLoginOrgUUID`/`forceLoginMethod` enforcement 修正 + Windows PowerShell（winget/Store）の v2.1.124 リグレッション修正）
- Claude Code: llms.txt（w21 digest 依然未公開 — Fri 2026-05-22）
- Codex CLI: GitHub Releases（**0.133.0 stable リリース 2026-05-21** — Goals デフォルト有効化 + `codex remote-control` フォアグラウンド化 + permission profile の inheritance/managed `requirements.toml` + SubagentStart/SubagentStop/MITM hook + compact SessionStart + プラグイン discovery 強化）
- スキルエコシステム: 前回 2026-05-16 から 6 日 → 7 日以内のため Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.146
- **specs/claude/changelog.md** — v2.1.146 エントリ追記、最終更新日を 2026-05-22 に
- **specs/claude/skills-and-commands.md** — バンドルスキル表の `/simplify` を `/code-review [effort]` に置換（リネーム経緯を注記）

#### Codex CLI 0.133.0
- **specs/codex/changelog.md** — 0.133.0 エントリ追記、最終更新日を 2026-05-22 に
- **specs/codex/configuration.md** — 対応イベント表に `SubagentStart` / `SubagentStop` / `MITM` を追加。`SessionStart` に compact 後発火対応を注記。Claude との比較も「6 イベント」に更新

#### mapping/
- **mapping/claude-to-codex.md** — Hooks 比較表を 0.133.0 反映。`SubagentStop`/`SubagentStart` の直接対応、`PreToolUse` の MITM hook による部分代替、未対応イベント数を 14+ → 11+ に修正

#### キャッシュ
- **.patrol-cache/url-metadata.json** — 巡回キャッシュ更新（v2.1.146 / 0.133.0 / w21 依然未公開）

### 注記
- ハーネス内 `.claude/skills/simplify/` などローカルにバンドルスキル参照がある場合は名称変更（Claude Code 内バンドルの `/simplify` → `/code-review`）の影響を受けないが、ドキュメント・チュートリアル類は表現更新を検討
- Codex 0.133.0 の MITM hook は Claude の `PreToolUse` 相当の介入を可能にする初の機構。クロスプラットフォーム対応スキル/フックの設計時に再評価する価値あり
- Codex 0.133.0 でファイルシステム permission entry のデフォルトが `deny` 側へ統一された点は、既存設定の挙動に影響しうる（明示 `allow` していない箇所が拒否される可能性）

---

## 2026-05-21 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.145 リリース 2026-05-19** — 前回巡回時にはまだ追記されていなかった。`claude agents --json` + OTEL agent_id/parent_agent_id + Stop/SubagentStop に `background_tasks`/`session_crons` 追加 + 権限プロンプトバイパスのセキュリティ修正 等）
- Claude Code: llms.txt（w21 digest 依然未公開）
- Codex CLI: GitHub Releases（**0.132.0 stable リリース 2026-05-20** — Python SDK 認証一級化 + `codex exec resume --output-schema` + Goal 継続ループ停止条件 + Windows インストール強化）
- スキルエコシステム: 前回 2026-05-16 から 5 日 → 7 日以内のため Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.145
- **specs/claude/changelog.md** — v2.1.145 エントリ追記、最終更新日を 2026-05-21 に
- **specs/claude/hooks.md** — Stop / SubagentStop の JSON 入力フィールドに `background_tasks` / `session_crons`（v2.1.145+）を追記
- **specs/claude/skills-and-commands.md** — `/plugin` Discover/Browse の事前プレビュー機能（v2.1.145）を追記

#### Codex CLI 0.132.0
- **specs/codex/changelog.md** — 0.132.0 エントリ追記、最終更新日を 2026-05-21 に

#### キャッシュ
- **.patrol-cache/url-metadata.json** — 巡回キャッシュ更新（v2.1.145 / 0.132.0 / w21 依然未公開）

### 注記
- v2.1.145 のセキュリティ修正（Bash の裸の変数代入による権限プロンプトバイパス）は重要。ハーネス側で `PreToolUse` フックを使ったコマンド検査を行っている場合は、新挙動と整合しているか確認推奨
- Codex 0.132.0 は Python SDK 中心のリリースで、CLI コマンド/設定スキーマの変更は最小限。configuration.md / commands.md は変更不要
- mapping/ への影響なし（互換性に影響するシンタクス変更は今回なし）

---

## 2026-05-20 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.144 リリース 2026-05-19** — `/resume` bg対応 + 現セッション専用 `/model` + `/usage-credits` リネーム + 多数のバグ修正）
- Claude Code: whats-new/2026-w20 が公開（v2.1.139-v2.1.142 カバー）
- Codex CLI: GitHub Releases（**変更なし** — 0.131.0 が依然最新）
- スキルエコシステム: 前回 2026-05-16 から 4 日 → 7 日以内のため Phase 3.5 スキップ

### 検出された変更と更新内容
- `specs/claude/changelog.md` — v2.1.144 エントリ追加、最終更新日を 2026-05-20 に更新
- `specs/claude/skills-and-commands.md` — `/extra-usage` → `/usage-credits` リネーム反映、`/model` の現セッション専用化（v2.1.144）を注記
- `.patrol-cache/url-metadata.json` — 巡回キャッシュ更新（v2.1.144、w20 公開、w21 未公開）

### 注記
- v2.1.144 は主にバグ修正リリース。設定（settings）・フック（hooks）まわりに新項目はなく、configuration.md / hooks.md は変更不要
- w20 digest は v2.1.139-v2.1.142 を扱うため、v2.1.143 と並行して 5/19 に公開された形。本巡回では digest 内容は changelog 既存記載で十分カバー済み
- mapping/ への影響なし（v2.1.144 の機能は Codex 互換性に影響しないバグ修正中心）

---

## 2026-05-19 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**変更なし** — v2.1.143 が依然最新。w20 digest 未公開）
- Codex CLI: GitHub Releases（**0.131.0 stable リリース 2026-05-18** — 大型機能追加多数）
- スキルエコシステム: 前回 2026-05-16 から 3 日 → 7 日以内のため Phase 3.5 スキップ

### 検出された変更と更新内容

#### Codex CLI 0.131.0（2026-05-18）— 大型リリース

- **specs/codex/changelog.md** — 0.131.0 エントリ追記、最終更新日を 2026-05-19 に
- **specs/codex/commands.md**:
  - `/goal` に `edit` サブコマンド追加
  - `@` 統合メンション（ファイル / ディレクトリ / プラグイン / スキル）追加
  - グローバルフラグに `--dangerously-bypass-hook-trust` / `--profile-v2` 追加
  - その他サブコマンド表に `codex doctor` / `codex remote-control`（漏れていた）/ `codex plugin marketplace ...` を追加
- **specs/codex/configuration.md**:
  - `[features]` 表を更新: `codex_hooks = true` (default)、新規 `plugin_hooks` / `network_proxy` 追加
  - strict config parsing への変更を注記
  - 新セクション「3.3 profile-v2（レイヤー化プロファイル）」追加
  - Hooks セクションに「7.6 Windows hook command overrides」「7.7 Hook trust の意図的バイパス」「7.8 プラグイン Hooks（デフォルト有効）」追加
- 主な機能:
  - **`codex doctor`**: 診断 CLI（runtime / auth / terminal / network / config / state を横断）
  - **`codex remote-control` の daemon 化**: ライフサイクル管理、ランタイム enable/disable API、registry-backed 環境
  - **プラグインマーケットプレース CLI**: share / share checkout / version 対応
  - **プラグイン Hooks デフォルト有効化**
  - **統一 `@` メンション**: ファイル / ディレクトリ / プラグイン / スキルを単一ピッカーで検索
  - **TUI 強化**: blended token count、権限/承認モード表示、レスポンシブ Markdown table、effective workspace roots
  - **Python SDK リネーム** `openai-codex` / `openai_codex` + 承認モード API
  - **`--profile-v2`** レイヤー化プロファイル
  - **strict config parsing**
  - **`--dangerously-bypass-hook-trust`**
  - **Windows hook command overrides**
  - **削除**: `/collab`、組み込み MCP、`experimental_use_freeform_apply_patch`、`windows_wsl_setup_acknowledged`、`tools.view_image`、レガシー after-tool-use hooks、Issue labeler 非推奨化

#### Claude Code（変更なし）

- v2.1.143 が依然最新。次バージョン未公開
- whats-new w20 digest 未公開（Tue 2026-05-19 時点でも 404）

#### スキルエコシステム

- 前回巡回 2026-05-16 から 7 日以内のため Phase 3.5 スキップ

### 影響なし

- mapping/: `codex doctor` / `codex remote-control` は Claude 側に対応コマンドなし。マッピング対象外
- templates/: profile-v2 はテンプレート化対象ではない（個別プロジェクトの判断に委ねる）

---

## 2026-05-18 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.143 / 2026-05-15 検出** — プラグイン依存強制 + worktree.bgIsolation + PowerShell 改善 + 多数のバグ修正）
- Codex CLI: GitHub Releases（0.130.0 stable のまま。alpha トラックは 0.131.0-alpha.16 → alpha.22 と進行、2026-05-15）
- whats-new w20: **未公開**（Mon 2026-05-18 時点でも 404）
- スキルエコシステム: 前回 2026-05-16 から 2 日 → 7 日以内のため Phase 3.5 スキップ

### 検出された変更と更新内容

#### Claude Code v2.1.143（2026-05-15）— プラグイン依存強制 + worktree.bgIsolation + PowerShell

- **specs/claude/changelog.md** — v2.1.143 エントリ追記、最終更新日を 2026-05-18 に
- **specs/claude/configuration.md**:
  - 設定キー表に `worktree.bgIsolation` を追加（`"none"` でバックグラウンドセッションが作業コピー直接編集）
  - 環境変数表に 3 件追加: `CLAUDE_CODE_POWERSHELL_RESPECT_EXECUTION_POLICY` / `CLAUDE_CODE_USE_POWERSHELL_TOOL` / `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`
- **specs/claude/skills-and-commands.md** — `/plugin` 行に projected context cost 表示を追記、`claude plugin enable/disable` の依存関係強制を新規追加
- **specs/claude/hooks.md** — Stop hook セクションに「8 連続ブロックで自動終了 + `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` 上限調整可」を追記
- 主な変更:
  - **プラグイン依存関係の強制**: `claude plugin disable` は依存先を拒否 + disable-chain ヒント。`enable` は推移的依存を強制有効化
  - **`worktree.bgIsolation: "none"`**: バックグラウンドセッションが `EnterWorktree` なしで作業コピー直接編集
  - **PowerShell ツール改善**: `-ExecutionPolicy Bypass` がデフォルトで付与、Windows の Bedrock/Vertex/Foundry でデフォルト有効化
  - **`/plugin` projected context cost**: マーケットプレース browse ペインにトークン推定表示
  - **stop hook 安全装置**: 8 連続ブロックでターン終了
  - **`/bg` / ← detach の引数永続化**: `--mcp-config`, `--settings`, `--add-dir`, `--plugin-dir`, `--strict-mcp-config`, `--fallback-model`, `--allow-dangerously-skip-permissions` がバックグラウンド化後も保持されるように
  - **macOS Documents/Desktop/Downloads アクセス修正**: Full Disk Access 付与済みでも「Operation not permitted」になる問題を解消
  - **Shift+Tab に auto モード追加**: アタッチ中のエージェントセッションでのサイクル対象に
  - Worktree クリーンアップが `git worktree remove` 失敗時に `rm -rf` フォールバックを廃止（ファイル喪失防止）

#### Codex CLI（stable 変更なし）

- 0.130.0 stable のまま。alpha は alpha.16 → alpha.22（2026-05-15）と進行。stable 昇格は次回以降フォロー

#### スキルエコシステム

- 前回巡回 2026-05-16 から 7 日以内のため Phase 3.5 スキップ

### 影響なし
- mapping/: Claude/Codex 互換性に影響する変更なし
- agent-teams.md: `claude agents` view（CLI ダッシュボード）は Agent Teams 機能と別物。changelog エントリで吸収済み

---

## 2026-05-16 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.142 / 2026-05-14 検出** — 機能追加 + バグ修正）
- Codex CLI: GitHub Releases（0.130.0 stable のまま。0.131.0-alpha.19 が 2026-05-15 公開、alpha 継続）
- whats-new w20: 未公開（404、Sat 2026-05-16 時点）
- スキルエコシステム: 前回 2026-05-09 から 7 日経過 → 軽巡回実施

### 検出された変更と更新内容

#### Claude Code v2.1.142（2026-05-14）— `claude agents` 拡張 + Fast mode = Opus 4.7

- **specs/claude/changelog.md** — v2.1.142 エントリ追記
- **specs/claude/configuration.md** — 環境変数表に `CLAUDE_CODE_OPUS_4_6_FAST_MODE_OVERRIDE` を追加（Fast mode を Opus 4.6 に固定）
- **specs/claude/skills-and-commands.md** — プラグイン配置表に「単一スキル形式」(`<plugin>/SKILL.md`) 追記
- 主な変更:
  - **`claude agents` 新フラグ**: `--add-dir`, `--settings`, `--mcp-config`, `--plugin-dir`, `--permission-mode`, `--model`, `--effort`, `--dangerously-skip-permissions` で dispatch 設定可能
  - **Fast mode デフォルト**: Opus 4.6 → **Opus 4.7**（`CLAUDE_CODE_OPUS_4_6_FAST_MODE_OVERRIDE=1` で旧版固定）
  - **プラグイン単一スキル化**: ルートレベル `SKILL.md` のみのプラグインを単一スキルとして直接サーフェス
  - `/plugin` 詳細ペインに LSP サーバー表示
  - `/web-setup` が既存 GitHub App 接続を置き換える前に警告
  - 多数のバグ修正（`MCP_TOOL_TIMEOUT` リモート反映、macOS sleep/wake デーモン、`brew upgrade` 後 crash-loop、Windows ネットワークドライブデッドロック、リアクティブコンパクション改善等）

#### Codex CLI（stable 変更なし）

- 0.130.0 stable のまま。0.131.0-alpha.19 が 2026-05-15 公開（alpha.16 → alpha.19 と進行）。stable 昇格は次回以降フォロー

#### スキルエコシステム（軽巡回）

- **kb/skills/_index.md** — last_patrol を 2026-05-16 に更新
  - anthropics/skills: 130K → **135K** stars
  - skills.sh: find-skills が 1.4M → **1.5M** installs
  - Tier 昇格・降格に値する新規スキルなし

### 影響なし
- mapping/: Claude/Codex 互換性に影響する変更なし
- スキルカテゴリ構造、agentskills.io 仕様: 変更なし

---

## 2026-05-15 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.141 / 2026-05-13 検出** — 機能追加 + バグ修正）
- Codex CLI: GitHub Releases（0.130.0 stable のまま。0.131.0-alpha.16 が 2026-05-14 公開、alpha 継続）
- whats-new w20: 未公開（404、週末公開待ち）
- スキルエコシステム: 前回 2026-05-09 から 6 日経過 → Phase 3.5 スキップ（7 日以内）

### 検出された変更と更新内容

#### Claude Code v2.1.141（2026-05-13）— Hook 機能拡張 + 環境変数追加

- **specs/claude/changelog.md** — v2.1.141 エントリ追記
- **specs/claude/hooks.md** — JSON 出力フォーマットに `terminalSequence` フィールド追加（v2.1.141+）
- **specs/claude/configuration.md** — 環境変数表に以下を追加:
  - `CLAUDE_CODE_PLUGIN_PREFER_HTTPS`: GitHub プラグインソースを HTTPS クローン
  - `ANTHROPIC_WORKSPACE_ID`: workload identity federation のワークスペーススコープ
- 主な変更:
  - **Hook `terminalSequence` 出力**: 制御端末なし hook からデスクトップ通知・ウィンドウタイトル・ベル発行
  - **`claude agents --cwd <path>`**: セッションリストを指定ディレクトリにスコープ
  - **`/feedback` 拡張**: 24h/7d セッションを含められる
  - **Rewind「Summarize up to here」**: 過去コンテキスト圧縮
  - **`/bg` バックグラウンドエージェント**: permission mode 維持
  - 多数のバグ修正（権限ダイアログ、autocompact 閾値、vim Ctrl+C、Bedrock auth、MCP 403 表示、Remote Control 401 ループ、light-ansi テーマ等）

#### Codex CLI（stable 変更なし）

- 0.130.0 stable のまま。0.131.0-alpha.16 が 2026-05-14 公開（alpha.9 → alpha.16 と進行）。stable 昇格は次回以降フォロー

---

## 2026-05-14 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.140 / 2026-05-12 検出** — バグ修正中心のマイナーリリース）
- Codex CLI: GitHub Releases（0.130.0 stable のまま。0.131.0-alpha.9 は alpha 継続、stable 昇格なし）
- whats-new w20: 未公開（404、週末公開待ち）
- スキルエコシステム: 前回 2026-05-09 から 5 日経過 → Phase 3.5 スキップ（7 日以内）

### 検出された変更と更新内容

#### Claude Code v2.1.140（2026-05-12）— バグ修正中心
- **specs/claude/changelog.md** — v2.1.140 エントリ追記
- 主な変更:
  - **Agent `subagent_type` マッチが大文字小文字・区切り非依存**: `"Code Reviewer"` → `code-reviewer` 自動解決
  - **`/goal` ハング修正**: `disableAllHooks` / `allowManagedHooksOnly` 有効時のメッセージ表示改善
  - **設定ホットリロード**: シンボリックリンク設定の変更イベント誤帰属修正（spurious `ConfigChange` hook 抑制）
  - **`claude --bg` 安定化**: connection dropped 修正・起動猶予延長
  - **Loop スケジューリング**: バックグラウンドタスクの冗長 wakeup 削減
  - **プラグイン警告**: `plugin.json` 設定で暗黙的に skills/ 等が無視される際の警告
  - **Read ツール**: `offset` 文字列バリデーション緩和
  - **Windows**: `where.exe` 再起動による停止修正
- 大半は内部修正・UI 微調整。specs の hooks / mcp / agent-teams 等への構造的変更なし

#### Codex CLI（変更なし）
- 0.130.0 stable のまま。0.131.0-alpha.9 が 2026-05-12 公開済みだが alpha 継続。次回巡回でフォロー

---

## 2026-05-13 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.139 / 2026-05-11 検出** — 大型リリース）
- Codex CLI: GitHub Releases（0.130.0 stable のまま、0.131.0-alpha.9 まで出ているが stable 昇格なし）
- whats-new w18: 公開済み（前回 404 だった — Apr 27 – May 1 / v2.1.120–126 をカバー）
- whats-new w20: 未公開（404）
- スキルエコシステム: 前回 2026-05-09 から 4 日経過 → Phase 3.5 スキップ（7 日以内）

### 検出された変更と更新内容

#### Claude Code v2.1.139（2026-05-11）— 大型機能追加リリース
- **specs/claude/changelog.md** — v2.1.139 エントリ追記
- **specs/claude/hooks.md**:
  - 3.1 Command ハンドラに `args: string[]`（exec form）追記
  - 6.4 PostToolUse に `continueOnBlock` を追記
- **specs/claude/mcp.md**:
  - 10. 環境変数表に `CLAUDE_PROJECT_DIR`（stdio MCP サーバー向け）を追記
- 主要新機能:
  - **Agent View (Research Preview)**: `claude agents` で全セッション統合表示
  - **`/goal` コマンド**: 完了条件達成までターン継続。`-p`/Remote Control 対応
  - **`/scroll-speed`**: マウスホイール速度ライブ調整
  - **`claude plugin details <name>`**: コンポーネント一覧とトークンコスト推定
  - **Transcript View**: `?`/`{`/`}`/`v` でナビゲーション
  - **Hook `args: string[]` exec form**: シェル解釈なしでコマンド起動
  - **PostToolUse `continueOnBlock`**: ブロック後もターン継続可
  - **MCP stdio に `CLAUDE_PROJECT_DIR`**: hooks と同じ環境変数を渡す
  - **API キー認証時の機能制限**: Remote Control / `/schedule` / claude.ai MCP コネクタ / 通知を無効化
  - **設定ホットリロード**: シンボリックリンク `~/.claude/settings.json` 編集検出
  - **Skill 権限ワイルドカード**: `Skill(name *)` がプレフィックス一致に修正
- 重要バグ修正: クレデンシャル × `forceRemoteSettingsRefresh` デッドロック、`autoAllowBashIfSandboxed` のシェル展開、Hook 端末書き込みによるプロンプト破壊、HTTP/SSE MCP メモリ無制限増、`/model` ピッカーのデフォルト表示、stream idle timeout 偽エラー、複数画像ペースト等

#### Codex CLI（変更なし）
- 0.130.0 stable のまま。0.131.0 は alpha.9 まで進行中だが stable 昇格なし。次回巡回でフォロー

#### whats-new w18 公開
- 前回 404 だった Week 18（Apr 27 – May 1）が公開（出版が w17 → w19 と飛んだ後にバックフィル）
- カバー範囲は v2.1.120-126（既に changelog 反映済み）。仕様更新不要

#### スキルエコシステム（Phase 3.5 スキップ）
- 前回 2026-05-09 から 4 日のため今回はスキップ

---

## 2026-05-10 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.136 / 2026-05-08、v2.1.137 / 2026-05-09、v2.1.138 / 2026-05-09 検出**）
- Codex CLI: GitHub Releases（**0.130.0 / 2026-05-08 ステーブル昇格** — 前回 alpha のみだったが今回 stable 公開）
- whats-new w19: 公開済み（v2.1.128–v2.1.136 をカバー、5月4–8日の週次ダイジェスト）
- スキルエコシステム: 前回 2026-05-09 から 1 日経過 → Phase 3.5 スキップ（7 日以内）

### 検出された変更と更新内容

#### Claude Code v2.1.136（2026-05-08）— 主要変更
- **specs/claude/changelog.md** — v2.1.136 / v2.1.137 / v2.1.138 を追記
- **specs/claude/configuration.md**:
  - `autoMode.hard_deny` 追加: ユーザー意図や allow 例外に関わらず無条件にマッチアクションをブロック
  - `CLAUDE_CODE_ENABLE_FEEDBACK_SURVEY_FOR_OTEL` 環境変数を追加（OpenTelemetry 経由のセッション品質サーベイ再有効化）
- 重要バグ修正多数: MCP サーバーが `/clear` で消失する問題、並列クレデンシャル書き込みのログインループ、複数 MCP OAuth リフレッシュトークンの消失、`@` ファイルピッカーの 100 件超対応、`AskUserQuestion` 配列回答ドロップ、`CronList` 出力欠落、wide markdown table・CJK・bracketed paste のレンダリング不整合等
- プラグインマーケットプレース削除キー: `r`（リトライと衝突）→ `d` に変更（破壊的変更）

#### Claude Code v2.1.137 / v2.1.138（2026-05-09）
- v2.1.137: VSCode Windows でのアクティベート失敗修正
- v2.1.138: 内部修正のみ

#### Codex CLI 0.130.0（2026-05-08）— ステーブル昇格
- **specs/codex/changelog.md** — 0.130.0 を追記（前回 alpha のみだった）
- 主要変更:
  - `codex remote-control` コマンド追加（ヘッドレス・リモート制御 app-server エントリポイント）
  - プラグイン詳細にバンドル hooks 表示、共有でリンクメタデータと discoverability コントロール公開
  - App-server: 大規模スレッドの unloaded/summary/full ターン項目ビューでページング対応
  - Bedrock auth が `aws login` profile credentials を利用可能
  - `view_image` がマルチ環境で選択環境経由でファイル解決
- 重要バグ修正: ライブスレッドの設定再読込、`apply_patch` 部分失敗のターン差分保持、ThreadStore 経由のサマリ・resume・fork 改善、Windows サンドボックスでデスクトップランタイムバイナリキャッシュアクセス

#### スキルエコシステム（Phase 3.5 スキップ）
- 前回巡回 2026-05-09 から 1 日のため今回はスキップ

---

## 2026-05-09 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.133 / 2026-05-07 検出**）
- Codex CLI: GitHub Releases（0.130.0-alpha.7 / 2026-05-08 — alpha のみのため見送り）
- whats-new w18: 未公開（404 継続。w13-w17 のみ llms.txt に掲載）
- スキルエコシステム: 前回 2026-05-02 から 7 日経過 → Phase 3.5 実施

### 検出された変更と更新内容

#### Claude Code v2.1.133（2026-05-07）
- **specs/claude/changelog.md** — v2.1.133 を追記
- **specs/claude/configuration.md** — 設定キー 4 件を追加
  - `worktree.baseRef`（`fresh` | `head`）: ワークツリーのベース参照を選択。デフォルトが `fresh`（=`origin/<default>`）に戻り、v2.1.128 以降の `HEAD` 挙動から変更
  - `sandbox.bwrapPath` / `sandbox.socatPath`（Linux/WSL Managed 設定）: バイナリのカスタムパス指定
  - `parentSettingsBehavior`（admin tier）: SDK `managedSettings` のポリシーマージ制御
- **specs/claude/hooks.md** — hooks 入力 JSON に `effort.level` フィールドを追加。`$CLAUDE_EFFORT` 環境変数も hooks コマンドと Bash サブプロセスから参照可能と明記
- 重要バグ修正: 並列セッション 401 デッドエンド、MCP OAuth フローの proxy 尊重、Remote Control 中断、サブエージェントのスキル発見等

#### Codex CLI（変更なし）
- 0.130.0-alpha.7 が 2026-05-08 公開されたが alpha のため specs 反映は見送り

#### スキルエコシステム（Phase 3.5 実施）
- **kb/skills/_index.md** — `last_patrol` を 2026-05-09 に更新。anthropics/skills を 127K→130K stars、agentskills.io を 37+→38+ platforms、find-skills 1.3M→1.4M installs へ追随
- **kb/skills/recommended.md** — find-skills の installs 表記を 1.4M に更新
- 推薦スキル昇格/降格は今回なし。leaderboard 上位構成（vercel-labs、anthropics、microsoft Azure）は不変

---

## 2026-05-08 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.132 / 2026-05-06 検出**。前回巡回時点で未確認）
- Codex CLI: GitHub Releases（**0.129.0 / 2026-05-07 ステーブル昇格** — 前回 alpha のみだったが今日 stable 公開）
- whats-new w18: 未公開（404 継続）
- スキルエコシステム: 前回 2026-05-02 から 6 日経過 → Phase 3.5 スキップ（7 日以内）

### 検出された変更と更新内容

#### Claude Code v2.1.132（2026-05-06）
- **specs/claude/changelog.md** — v2.1.132 を追記（新規エントリ）
  - **`CLAUDE_CODE_SESSION_ID`**: Bash サブプロセスに自動設定。hooks の `session_id` と一致
  - **`CLAUDE_CODE_DISABLE_ALTERNATE_SCREEN=1`**: フルスクリーンレンダラーをオプトアウト
  - **「Pasting…」フッターヒント**: Ctrl+V 画像ペースト中の状態表示
  - 重要バグ修正多数（外部 SIGINT graceful shutdown、`--resume` 絵文字 truncation、プランモード再開時の `--permission-mode` 無視、Cursor/VS Code/JetBrains マウススクロール、stdio MCP メモリリーク 10GB+、Bedrock/Vertex 1h プロンプトキャッシュ 400 エラー等）
- **specs/claude/configuration.md** — 環境変数 2 件を追加（`CLAUDE_CODE_SESSION_ID`、`CLAUDE_CODE_DISABLE_ALTERNATE_SCREEN`）

#### Codex CLI 0.129.0（2026-05-07）
- **specs/codex/changelog.md** — 0.129.0 を追記（新規エントリ）
  - **TUI Vim モーダル編集**: `/vim` コマンド対応
  - **ワークフロー再開ピッカー刷新**
  - **Raw scrollback モード** / **ワークスペース対応 `/diff`** / **ステータスラインのテーマ対応**
  - **プラグイン管理拡張**（ワークスペース共有、アクセス制御等）
  - **実験的 Goals 機能**: 検出可能化と一時停止状態の永続化
  - **Linux サンドボックス強化**: スタンドアロン `bwrap` フォールバック、Bubblewrap 0.11.2 vendoring

---

## 2026-05-07 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.129 / 2026-05-06、v2.1.131 / 2026-05-06 検出**）
- Codex CLI: GitHub Releases（0.129.0-alpha.9 / 2026-05-06、ステーブル未公開のため見送り）
- whats-new w18: 未公開（404 継続）
- スキルエコシステム: 前回 2026-05-02 から 5 日経過 → Phase 3.5 スキップ（7 日以内）

### 検出された変更と更新内容

#### Claude Code v2.1.129（2026-05-06）
- **specs/claude/changelog.md** — v2.1.129 を追記
  - **`--plugin-url <url>` 追加**: URL から `.zip` プラグインアーカイブを取得
  - **`CLAUDE_CODE_FORCE_SYNC_OUTPUT=1` 追加**: 同期出力を強制有効化（Emacs `eat` 等向け）
  - **`CLAUDE_CODE_PACKAGE_MANAGER_AUTO_UPDATE` 追加**: Homebrew/WinGet で BG アップグレード→再起動プロンプト
  - **プラグインマニフェスト**: `themes`/`monitors` は `experimental` 配下が推奨に
  - **ゲートウェイ `/v1/models` 探索オプトイン化**: `CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY=1`（v2.1.126〜128 は自動）
  - **`Ctrl+R` 履歴ピッカー全プロジェクト検索デフォルトに復帰**（pre-2.1.124 挙動）
  - **3P デプロイメントでスピナーチップから 1P 案内除去**
  - **`skillOverrides` 設定の修正**: 実装が機能するように（`off`/`user-invocable-only`/`name-only`）
  - **`claude_code.pull_request.count` OTel メトリック**: MCP ツール経由 PR 作成もカウント
  - **ポリシー拒否エラーに API Request ID 付与**
  - 重要バグ修正多数（400 エラー誤表示、`/clear` 後タブタイトル、`/agents` 矢印キー、`/branch` セッション ID 欠落、OAuth リフレッシュ競合、1h プロンプトキャッシュ TTL ダウングレード、`Bash(mkdir *)` 等の許可ルール、VSCode `/clear` 等）
- **specs/claude/configuration.md** — `skillOverrides` 設定キーと新環境変数 3 件を追加
- **specs/claude/skills-and-commands.md** — `--plugin-url` フラグを追加

#### Claude Code v2.1.131（2026-05-06）
- **specs/claude/changelog.md** — v2.1.131 を追記
  - VS Code 拡張: Windows でアクティブ化失敗を修正（`createRequire` polyfill バグ）
  - Mantle エンドポイント認証修正（`x-api-key` ヘッダ欠落）
- 注: v2.1.130 はステーブル未リリース（バージョンスキップ）

#### Codex CLI（変更なし、ステーブル未公開）
- 0.129.0-alpha.9（2026-05-06）が GitHub Releases に出ているが、alpha のため specs/codex/changelog.md には未反映
- ステーブル昇格時に再評価

---

## 2026-05-06 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.128 検出 / 2026-05-04**）
- Codex CLI: GitHub Releases（0.129.0-alpha.6 / 2026-05-05、ステーブル未公開のため見送り）
- whats-new w18: 未公開（404 継続、v2.1.120-128 期間がカバーされていない状態が続く）
- スキルエコシステム: 前回 2026-05-02 から 4 日経過 → Phase 3.5 スキップ（7 日以内）

### 検出された変更と更新内容

#### Claude Code v2.1.128（2026-05-04）
- **specs/claude/changelog.md** — v2.1.128 を追記。最終更新日を 2026-05-06 に更新
  - **`/mcp` がツール数表示**（0 ツール接続のサーバーを警告マーク）
  - **`--plugin-dir` が `.zip` 受理**（プラグインアーカイブ直接ロード）
  - **`--channels` が console API キー認証で動作**（managed settings の `channelsEnabled: true`）
  - **`/model` ピッカー整理**（Opus 4.7 重複統合、表示を「Opus」に）
  - **サブプロセスへの `OTEL_*` 継承を停止**（OTLP エンドポイント誤継承を解消）
  - **MCP `workspace` が予約サーバー名に**
  - **MCP 再接続のツール再公開を要約化**（サーバープレフィックスごとに集約）
  - **SDK ホスト向け `localSettings` サジェスト永続化**（Bash 権限の Always allow が `.claude/settings.local.json` へ）
  - **`EnterWorktree` が local HEAD 起点**（未 push コミット欠落を修正）
  - **オートモード分類器エラーにヒント追加**
  - 重要バグ修正多数（>10MB 入力 stdin クラッシュループ、1M コンテキスト autocompact 誤ブロック、並列シェルツールのキャンセル波及、サブエージェントサマリのキャッシュ取りこぼし＆idle 連発、MCP stdio 引数破損 等）
- 注: v2.1.127 はステーブル未リリース（バージョンスキップ）

#### Codex CLI（変更なし、ステーブル未公開）
- 0.129.0-alpha.6（2026-05-05）が GitHub Releases に出ているが、alpha のため specs/codex/changelog.md には未反映
- ステーブル昇格時に再評価

#### スキルエコシステム（Phase 3.5 スキップ）
- 前回 2026-05-02 から 4 日経過、7 日以内のため Phase 3.5 全体をスキップ
- 次回巡回（2026-05-09 以降）で再評価

### スキップ理由
- **specs/claude/configuration.md** — v2.1.128 で MCP `workspace` 予約サーバー名や `--plugin-dir` の zip 受理など個別仕様変更はあるが、いずれも changelog に集約。設定キー一覧自体に新キーの追加はないため見送り
- **specs/claude/mcp.md** — `workspace` 予約名・再接続時ツール要約は MCP の実装挙動変更で、specs としては「予約サーバー名」「再接続挙動」を別途まとめる価値はあるが、今回は changelog で十分。次回大幅変更があれば統合検討
- **specs/codex/*** — 0.128.0 以降のステーブル未リリース
- **kb/skills/*** — 7 日以内のため Phase 3.5 スキップ

---

## 2026-05-02 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.126 検出 / 2026-05-01**）
- Codex CLI: GitHub Releases（0.129.0-alpha.2 のみ、ステーブル未公開のため見送り）
- whats-new w18: 未公開（404 継続）
- スキルエコシステム: 前回 2026-04-25 から 7 日経過 → Phase 3.5 実施

### 検出された変更と更新内容

#### Claude Code v2.1.126（2026-05-01）
- **specs/claude/changelog.md** — v2.1.126 を追記。最終更新日を 2026-05-02 に更新
  - **`/model` ピッカーがゲートウェイの `/v1/models` から取得**（`ANTHROPIC_BASE_URL` が Anthropic 互換ゲートウェイ時）
  - **`claude project purge [path]` 追加**（プロジェクト状態の一括削除、`--dry-run` / `-y` / `-i` / `--all` 対応）
  - **`--dangerously-skip-permissions` の保護解除拡張**（`.claude/`、`.git/`、`.vscode/`、シェル設定ファイル等）
  - **`claude auth login` の OAuth コードペースト対応**（WSL2/SSH/コンテナ向け）
  - **OpenTelemetry**: `claude_code.skill_activated` がユーザー入力スラッシュコマンドでも発火、新属性 `invocation_trigger`
  - **オートモードのスピナー赤色化**（権限チェック停滞の可視化）
  - **Windows: PowerShell 7 検出範囲拡大**（Microsoft Store / PATH 未設定 MSI / .NET global tool）
  - **Windows: PowerShell をプライマリシェルに**（PowerShell ツール有効時、Bash ではなく PowerShell 主シェル）
  - **重要セキュリティ修正**: `allowManagedDomainsOnly` / `allowManagedReadPathsOnly` が高優先度 managed-settings ソースで無視される問題
- 注: v2.1.124 / v2.1.125 はステーブル未リリース（バージョンスキップ）

#### Codex CLI（変更なし、ステーブル未公開）
- 0.129.0-alpha.2（2026-05-01）が GitHub Releases に出ているが、alpha のため specs/codex/changelog.md には未反映
- ステーブル昇格時に再評価

#### スキルエコシステム（Phase 3.5）
- **kb/skills/_index.md** — `last_patrol` を 2026-05-02 に、anthropics/skills の Stars を 127K+、skills.sh トップ find-skills を 1.3M installs に更新
- 顕著な新興スキルなし（find-skills が引き続き圧倒的トップ、Tier 変更不要）
- agentskills.io 確認プラットフォーム数は 37+ で横ばい

### スキップ理由
- **specs/claude/configuration.md** — v2.1.126 で OpenTelemetry イベント仕様変更（新属性 `invocation_trigger`）はあるが、本ファイルは設定キー一覧のため詳細イベント仕様は changelog に集約。今回は更新見送り
- **specs/codex/*** — 0.128.0 以降のステーブル未リリース
- **kb/skills/recommended.md** — Tier 変更を伴う動きなし

---

## 2026-05-01 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（v2.1.123 のまま変更なし）
- Codex CLI: GitHub Releases（**0.128.0 検出 / 2026-04-30**）
- whats-new w18: 未公開（404）
- スキルエコシステム: 前回 2026-04-25 から 6 日のため Phase 3.5 はスキップ（次回 2026-05-02 以降）

### 検出された変更と更新内容

#### Codex CLI 0.128.0（2026-04-30）
- **specs/codex/changelog.md** — 0.128.0 を追記。最終更新日を 2026-05-01 に更新
  - **`/goal` 永続化ワークフロー**（create/pause/resume/clear、app-server API・モデルツール統合）
  - **`codex update` コマンド**（CLI 自身のアップグレード）
  - **TUI キーマップ設定可能化**、プランモードナッジ強化、Action-required ターミナルタイトル
  - **アクティブターン中の `/statusline` / `/title` 編集**
  - **権限プロファイル拡張**（ビルトインデフォルト・サンドボックス CLI プロファイル選択・cwd 制御）
  - **プラグインワークフロー強化**（マーケットプレースインストール、リモートバンドルキャッシュ、プラグインバンドル hooks）
  - **外部エージェントセッションインポート**、MultiAgentV2 設定明示化
- **specs/codex/commands.md** — `/goal` と `/title` を 1.4 セッション管理セクションに追加、`codex update` をセクション 4 に追加
- 注: 0.126.0 / 0.127.0 はステーブル未リリース（alpha のみ）。0.125.0 → 0.128.0 にバージョンスキップ

### スキップ理由
- **specs/codex/configuration.md** — 0.128.0 で言及された権限プロファイルの「ビルトインデフォルト」は既存の `default_permissions` キーで概ねカバーされており、新規キーの明確化情報がリリースノートにないため今回は更新見送り
- **specs/claude/*** — v2.1.123 から進展なし（前回巡回でカバー済み）
- **kb/skills/*** — 7日ルール内のためスキップ

---

## 2026-04-30 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.122 / v2.1.123 検出**）
- Codex CLI: changelog（0.125.0 のまま変更なし）
- whats-new w18: 未公開（404）
- スキルエコシステム: 前回 2026-04-25 から 5 日のため Phase 3.5 はスキップ（次回 2026-05-02 以降）

### 検出された変更と更新内容

#### Claude Code v2.1.123（2026-04-29）
- **specs/claude/changelog.md** — v2.1.123 を追記
  - `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` 設定時の OAuth 401 リトライループを修正（単発バグ修正）

#### Claude Code v2.1.122（2026-04-28）
- **specs/claude/changelog.md** — v2.1.122 を追記
  - **`ANTHROPIC_BEDROCK_SERVICE_TIER` 環境変数追加**（Bedrock のサービスティア `default` / `flex` / `priority` を選択し `X-Amzn-Bedrock-Service-Tier` ヘッダ送信）
  - **`/resume` の検索ボックスで PR URL ペースト → 該当セッション検索**（GitHub / GitHub Enterprise / GitLab / Bitbucket）
  - **`/mcp`**: 同一 URL 手動登録サーバーで隠れた claude.ai connector を表示し、重複削除のヒントを出す
  - **OpenTelemetry**: `api_request` / `api_error` の数値属性を文字列ではなく数値で出力／`@`-mention 解決の `claude_code.at_mention` イベント追加
  - rewound タイムライン由来の `/branch` フォーク失敗、Bedrock ARN の `/model` Effort、Vertex AI 構造化出力エラー、`count_tokens` 400、画像リサイズの 2000px 制限不具合などを修正
- **specs/claude/configuration.md** — 環境変数表に `ANTHROPIC_BEDROCK_SERVICE_TIER` を追加

### スキップ理由
- **specs/claude/hooks.md / mcp.md / skills-and-commands.md** — v2.1.122 / v2.1.123 では仕様面で言及すべき新規追加なし（バグ修正・OpenTelemetry 微調整中心）
- **Codex CLI specs** — 0.125.0 から進展なし
- **kb/skills/*** — 7日ルール内のためスキップ

### 引き続きウォッチ対象
- whats-new w18 ダイジェスト（v2.1.120-123 をカバー予定、現時点 404）
- Codex 0.126.0 のリリース
- スキルエコシステム週次巡回（次回 2026-05-02 以降）

---

## 2026-04-29 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（**v2.1.120 / v2.1.121 検出**）、llms.txt（**w16・w17 ダイジェスト公開済み**）
- Codex CLI: changelog（0.125.0 のまま変更なし）
- スキルエコシステム: 前回 2026-04-25 から 4 日のため Phase 3.5 はスキップ（次回 2026-05-02 以降）

### 検出された変更と更新内容

#### Claude Code v2.1.121（2026-04-28）
- **specs/claude/changelog.md** — v2.1.121 を追記
  - **MCP `alwaysLoad` オプション**（tool-search ディファード化を回避し常時ロード）
  - **`claude plugin prune` / `plugin uninstall --prune`**（孤立した自動インストール依存の削除）
  - **`/skills` の type-to-filter 検索ボックス**（長いスキル一覧の絞り込み）
  - **`PostToolUse` フックの `hookSpecificOutput.updatedToolOutput` が全ツール対応**（従来は MCP のみ）
  - フルスクリーンモードのスクロール戻り防止、オーバーフローダイアログのスクロール対応
  - `CLAUDE_CODE_FORK_SUBAGENT=1` が SDK / `claude -p` の非インタラクティブセッションでも有効
  - `--dangerously-skip-permissions` で `.claude/skills/`, `.claude/agents/`, `.claude/commands/` を承認スキップ
  - **MCP サーバー起動時の transient error は最大 3 回自動リトライ**（従来は接続不能で停止）
  - `mcp_authenticate` SDK が `redirectUri` 対応
  - **OpenTelemetry**: LLM スパンに `stop_reason` / `gen_ai.response.finish_reasons` / `user_system_prompt`（`OTEL_LOG_USER_PROMPTS` 有効時）追加
  - 多数の重要メモリリーク・回帰修正（画像処理・`/usage`・`--resume`・Bash ツールの worktree 削除耐性 等）
- **specs/claude/configuration.md** — `mcpServers.<name>.alwaysLoad` と `OTEL_LOG_USER_PROMPTS` 環境変数を追加
- **specs/claude/hooks.md** — `PostToolUse` 出力例（`updatedToolOutput`）を追加
- **specs/claude/mcp.md** — 「3.5 サーバーごとの追加オプション」（`alwaysLoad`）と「3.6 接続の堅牢性」（自動リトライ・`redirectUri`）を追加
- **specs/claude/skills-and-commands.md** — `/skills` と `/plugin` の説明に v2.1.121 機能を追記

#### Claude Code v2.1.120（2026-04-28）
- **specs/claude/changelog.md** — v2.1.120 を追記
  - **Windows: Git Bash 不要**（PowerShell フォールバック）
  - **`claude ultrareview [target]` 非インタラクティブサブコマンド**（CI / スクリプトから `/ultrareview` 実行、`--json` 対応）
  - **スキルの `${CLAUDE_EFFORT}` 変数展開**（現在の effort level を埋め込み）
  - **`AI_AGENT` 環境変数**（サブプロセスへ伝播。`gh` などが Claude Code を識別可能に）
  - `claude plugin validate` が marketplace.json/plugin.json の `$schema`/`version`/`description` を受理
  - auto モードの auto-compact 表示を `auto` に変更（誤解を招くトークン値廃止）
  - VSCode: `/usage` がネイティブ Account & Usage ダイアログを開く
  - 非フルスクリーンモードのスクロールバック重複や Esc / `/rewind` 系の対話オーバーレイ修正
- **specs/claude/configuration.md** — `AI_AGENT` 環境変数を追加
- **specs/claude/skills-and-commands.md** — `${CLAUDE_EFFORT}` を変数展開表に、`/ultrareview` に非インタラクティブモードを追記

#### Codex CLI（変更なし）
- 0.125.0（2026-04-24）が依然最新。specs/codex/* の更新は不要

### llms.txt の追従
- whats-new w16（4/13–17）、w17（4/20–24）が公開
- w16: Opus 4.7 / xhigh effort、Routines、`/usage` breakdown、`/ultrareview`、ネイティブバイナリ
- w17: `/ultrareview` 研究プレビュー、自動セッションリキャップ、カスタムカラーテーマ、claude.ai/code リデザイン
- いずれも v2.1.105〜v2.1.119 の範囲で既に specs に反映済み（追加更新は不要と判断）

## 2026-04-26 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（v2.1.119 のまま変更なし）、llms.txt（whats-new は依然 w13/w14/w15、w16 はまだ未公開）
- Codex CLI: changelog（**0.125.0 検出**）
- スキルエコシステム: 前回 2026-04-25 から 1 日のため Phase 3.5 はスキップ

### 検出された変更と更新内容

#### Codex CLI（0.125.0、4月24日）
- **specs/codex/changelog.md** — 0.125.0 を追記
  - App-server 統合の拡張（Unix socket、ページネーション対応 resume/fork、固定環境、リモートスレッド設定）
  - **権限プロファイルの永続化**（TUI セッション・ユーザーターン・MCP サンドボックス・shell エスカレーション・app-server API を横断）
  - リモートプラグインインストール / マーケットプレースアップグレード対応
  - AWS / Bedrock アカウント状態を含むモデル検出
  - `codex exec --json` に reasoning-token 報告追加
  - ロールアウトトレーシング（マルチエージェント関係を記録するデバッグリデューサー）
  - 設定スキーマ強化: MultiAgentV2 スレッド制限競合検出、相対エージェント設定パス解決、MCP bearer-token 非対応フィールド隠蔽、`js_repl` 無効 MIME 型拒否
  - WebSocket 切断軽減、TUI `/review` 中断時のフリーズ修正、Windows サンドボックス互換性向上
- **specs/codex/configuration.md** — 5.3 権限プロファイルセクションに 0.125.0 での永続化挙動を追記

#### Claude Code（変更なし）
- v2.1.119 が依然最新。w16 weekly digest はまだ公開されていない
- specs/claude/* の更新は不要

## 2026-04-25 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（v2.1.119 検出）、llms.txt（whats-new は依然 w13-w15）
- Codex CLI: changelog（0.124.0 検出）
- スキルエコシステム: 前回2026-04-18から7日経過のため巡回実施

### 検出された変更と更新内容

#### Claude Code（v2.1.119、4月23日）
- **specs/claude/changelog.md** — v2.1.119 を追記
  - `/config` 設定（theme, editor mode, verbose 等）が `~/.claude/settings.json` に永続化
  - `prUrlTemplate` 設定追加（github.com 以外のカスタムPRレビューURL）
  - `CLAUDE_CODE_HIDE_CWD` 環境変数追加（起動ロゴの cwd 非表示）
  - `--from-pr` が GitLab/Bitbucket/GitHub Enterprise URL を受付
  - `--print` がエージェントの `tools:` / `disallowedTools:` フロントマターを尊重
  - PowerShell ツールの permission モード自動承認
  - Hooks: `PostToolUse`/`PostToolUseFailure` に `duration_ms` 追加
  - Vim INSERT 中の Esc 挙動改善、`owner/repo#N` ショートハンドの動的ホスト対応
  - OpenTelemetry: `tool_result`/`tool_decision` に `tool_use_id`、`tool_result` に `tool_input_size_bytes`
  - MCP OAuth discovery の非JSON応答、fullscreen スクロールスナップ戻り、Vertex AI ツール検索デフォルト無効化等の修正
- **specs/claude/configuration.md** — `prUrlTemplate` と `CLAUDE_CODE_HIDE_CWD` を追加
- **specs/claude/hooks.md** — `PostToolUse` / `PostToolUseFailure` 入力に `duration_ms` 追記

#### Codex CLI（0.124.0、4月23日）
- **specs/codex/changelog.md** — 0.124.0 を追記
  - TUI 推論コントロールのクイック操作（`Alt+,` / `Alt+.`）
  - app-server が複数環境を管理（ターンごとに環境選択）
  - **Amazon Bedrock ファーストクラス対応**（OpenAI互換プロバイダーとして AWS SigV4 署名込み）
  - リモートプラグインマーケットプレースの一覧・読み取り対応
  - **Hooks が正式化（stable）**、`config.toml` インライン設定と managed `requirements.toml` 対応
  - 対象 ChatGPT プランで Fast サービスティアがデフォルト
- **specs/codex/configuration.md** — セクション 7 を「Hooks（実験的機能）」から「Hooks」に変更、0.124.0 での正式化と `requirements.toml` 対応を記載

#### スキルエコシステム
- **kb/skills/_index.md** — last_patrol を 2026-04-25 に更新、anthropics/skills stars を 123K+ に、find-skills installs を 1.2M に更新
- **kb/skills/recommended.md** — last_checked を 2026-04-25 に、frontend-design installs を 334K に、find-skills installs を 1.2M に更新
- skills.sh トレンド観測: vercel-react-best-practices（346K）、remotion-best-practices（264K）、microsoft-foundry（247K）が台頭。いずれもベンダー/フレームワーク特化のため Tier A/B 昇格は見送り
- agentskills.io: 37 プラットフォーム（fast-agent, Google AI Edge Gallery, nanobot 等を確認）

#### その他
- `whats-new/2026-w16` は依然未公開

---

## 2026-04-24 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（v2.1.118 検出）、llms.txt（whats-new は w13-w15 のまま）
- Codex CLI: changelog（0.123.0 検出）
- スキルエコシステム: 前回巡回(2026-04-18)から6日経過のためスキップ（7日ルール）

### 検出された変更と更新内容

#### Claude Code（v2.1.118、4月23日）
- **specs/claude/changelog.md** — v2.1.118 を追記
  - vim ビジュアルモード（`v`/`V`）追加
  - `/cost` と `/stats` が `/usage` に統合（両コマンドはタイピングショートカットとして残存）
  - カスタムテーマ機能（`/theme` で作成・切替、`~/.claude/themes/` 直接編集、プラグインの `themes/` 提供）
  - **フックが MCP ツールを直接呼び出し可能**（`type: "mcp_tool"` 新設）
  - `DISABLE_UPDATES` 環境変数追加（`DISABLE_AUTOUPDATER` より厳格）
  - `wslInheritsWindowsSettings` ポリシーキーで WSL が Windows 側 managed settings を継承
  - Auto mode `"$defaults"` で組み込みルールを置換せずカスタム追加可能
  - `claude plugin tag` コマンド追加（バージョンバリデーション付きリリースタグ作成）
  - `--continue`/`--resume` が `/add-dir` で追加したディレクトリを持つセッションも検索
  - OAuth（`expires_in` 省略、keychain レース、`.credentials.json` 破損）等の重要修正
- **specs/claude/configuration.md** — `DISABLE_UPDATES` と `wslInheritsWindowsSettings` を追加、`autoMode` の `$defaults` 記法を注記
- **specs/claude/hooks.md** — セクション 3.5 に MCP Tool ハンドラ（`type: "mcp_tool"`）を追加
- **specs/claude/skills-and-commands.md** — `/cost`/`/stats` を `/usage` のショートカットに変更

#### Codex CLI（0.123.0、4月23日）
- **specs/codex/changelog.md** — 0.123.0 を追記
  - Amazon Bedrock プロバイダー対応
  - `/mcp verbose` 診断コマンドで MCP 接続状態とツール一覧を詳細出力
  - バックグラウンドエージェントの Realtime ハンドオフ強化
  - `/copy` のロールバック後動作、VS Code WSL の Unicode 入力修正

#### その他
- `whats-new/2026-w16` は依然未公開

---

## 2026-04-23 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog（v2.1.117 検出）、llms.txt（whats-new は w13-w15 のまま）
- Codex CLI: changelog（0.122.0 のまま、変更なし）
- スキルエコシステム: 前回巡回(2026-04-18)から5日経過のためスキップ（7日ルール）

### 検出された変更と更新内容

#### Claude Code（v2.1.117、4月22日）
- **specs/claude/changelog.md** — v2.1.117 を追記
  - ネイティブビルドで `Glob`/`Grep` ツール廃止、`bfs`/`ugrep` を Bash 経由で使用（macOS/Linux のみ）
  - `CLAUDE_CODE_FORK_SUBAGENT=1` で外部ビルドのフォークサブエージェント解禁
  - エージェント `mcpServers:` フロントマターがメインスレッド `--agent` でも有効
  - `/model` 選択が再起動後も永続化、`/resume` が stale 大規模セッションを要約提案
  - Pro/Max の Opus 4.6 / Sonnet 4.6 デフォルト effort が `high` に昇格
  - `blockedMarketplaces` / `strictKnownMarketplaces` がプラグイン操作全般で強制適用
  - `cleanupPeriodDays` 対象に `tasks/`、`shell-snapshots/`、`backups/` を追加
  - OpenTelemetry に `command_name` / `command_source` / `effort` 属性追加（`OTEL_LOG_TOOL_DETAILS=1` で redact 解除）
  - Opus 4.7 `/context` を 1M コンテキスト前提に修正（早期 autocompact 解消）
  - OAuth/WebFetch/プロキシ/Bedrock 等の重要バグ修正
- **specs/claude/configuration.md** — `CLAUDE_CODE_FORK_SUBAGENT`、`OTEL_LOG_TOOL_DETAILS` を環境変数表に追加、`cleanupPeriodDays` の対象拡張を注記

#### Codex CLI
- 新バージョンなし（0.122.0 のまま）

#### その他
- `whats-new/2026-w16` は依然未公開

### 更新ファイル
- specs/claude/changelog.md
- specs/claude/configuration.md

---

## 2026-04-22 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog, llms.txt（settings/hooks/skills/mcp/agent-teams/best-practices はキャッシュ比較で変更なし）
- Codex CLI: changelog
- スキルエコシステム: 前回巡回(2026-04-18)から4日経過のためスキップ（7日ルール）

### 検出された変更と更新内容

#### Claude Code（v2.1.116、4月20日）
- **specs/claude/changelog.md** — v2.1.116 を追記
  - `/resume` 大規模セッション高速化（最大67%）、MCP 起動高速化、フルスクリーンスクロール改善
  - Thinking スピナーのインライン進捗表示
  - Agent フロントマター `hooks:` がメインスレッド `--agent` 実行で発火
  - サンドボックス危険パスチェックの修正（`rm`/`rmdir` `/`, `$HOME` 対象時）
  - ターミナル互換性の多数の修正（Kitty プロトコル、インラインモードスクロールバック等）
- v2.1.115 は公開changelogに記載なし（スキップ）

#### Codex CLI（0.122.0、4月20日）
- **specs/codex/changelog.md** — 0.122.0 を追記
- **specs/codex/commands.md** — `/side` コマンド（サイド会話）を1.4 セッション管理に追加
- **specs/codex/configuration.md** — 5.3 権限プロファイルに deny-read グロブ、隔離 exec の注記追加

#### その他
- `whats-new/2026-w16` は未公開
- agent-teams/best-practices/hooks/mcp/settings/skills いずれも差分なし

### 更新ファイル
- specs/claude/changelog.md
- specs/codex/changelog.md
- specs/codex/commands.md
- specs/codex/configuration.md
- .patrol-cache/url-metadata.json

---

## 2026-04-19 — 公式ドキュメント巡回（差分のみ）

### 巡回対象URL
- Claude Code: changelog, settings, hooks, llms.txt
- Codex CLI: changelog
- スキルエコシステム: 前回巡回(2026-04-18)から1日経過のためスキップ（7日ルール）

### 検出された変更と更新内容

#### Claude Code（v2.1.114、4月18日）
- **specs/claude/changelog.md** — v2.1.114 を追記
  - エージェントチームのチームメイトがツール権限リクエスト時の権限ダイアログクラッシュを修正（バグ修正のみ）

#### Codex CLI
- 変更なし（0.121.0 が引き続き最新）

#### その他
- `whats-new/2026-w16` は未公開
- settings/hooks/skills/mcp/agent-teams/best-practices いずれも変更なし

### 更新ファイル
- specs/claude/changelog.md

---

## 2026-04-18 — 公式ドキュメント巡回

### 巡回対象URL
- Claude Code: llms.txt（96ページ、16増）、changelog、settings、commands、hooks
- Codex CLI: changelog
- スキルエコシステム: anthropics/skills, openai/skills, agentskills.io, skills.sh

### 検出された変更と更新内容

#### Claude Code（v2.1.98〜v2.1.113 の10バージョン、4月9〜17日）
- **specs/claude/changelog.md** — 新バージョン10件を追記
  - v2.1.113: ネイティブバイナリ化、`sandbox.network.deniedDomains`、フルスクリーン操作拡張、`/ultrareview` 改善
  - v2.1.111: **Claude Opus 4.7 xhigh**、`/effort` スライダー、`/ultrareview` 追加、`/less-permission-prompts` スキル
  - v2.1.110: `/tui`、`/focus`、push notification ツール
  - v2.1.108: `ENABLE_PROMPT_CACHING_1H`、recap 機能、`/undo` エイリアス、Skill ツール経由の組み込みコマンド呼び出し
  - v2.1.105: **PreCompact フック対応**、`EnterWorktree.path` パラメータ、`/proactive` エイリアス
  - v2.1.101: `/team-onboarding`、OS CA 証明書信頼、`/ultraplan` クラウド環境自動作成
  - v2.1.98: Vertex AI セットアップウィザード、`CLAUDE_CODE_PERFORCE_MODE`、**Monitor ツール**
- **specs/claude/configuration.md** — `sandbox.network.deniedDomains`、`CLAUDE_CODE_PERFORCE_MODE`、`ENABLE_PROMPT_CACHING_1H` 追加
- **specs/claude/skills-and-commands.md** — `/ultrareview`、`/tui`、`/focus`、`/team-onboarding`、`/less-permission-prompts`、`/undo`、`/proactive`、`/extra-usage` 追加

#### 新規ドキュメントページ検出
- `ultrareview.md`（新規コマンド）、`whats-new/2026-w13.md`、`whats-new/2026-w15.md`（週次ダイジェスト）

#### Codex CLI（3バージョン、4月10〜15日）
- **specs/codex/changelog.md** — 新バージョン3件を追記
  - CLI 0.121.0: マーケットプレースインストール（GitHub/git URL/ローカル）、`Ctrl+R` 逆検索、MCP Apps 並列コール、bubblewrap devcontainer
  - CLI 0.120.0: Realtime V2 進捗ストリーミング、MCP `outputSchema`、`/clear` 用 SessionStart フック区別
  - CLI 0.119.0: Realtime 音声 v2 WebRTC デフォルト化、Remote workflow、`/resume` ID ジャンプ

### スキルエコシステム巡回
- anthropics/skills: **120K+ stars**（115K→120K）
- agentskills.io: 対応プラットフォーム **37+** に増加（33→37）。新規: TRAE, Spring AI, VT Code, Qodo, Emdash, Snowflake Cortex Code, nanobot
- skills.sh: find-skills が **1.1M installs** でトップ（788K→1.1M）、frontend-design 310K、vercel-react-best-practices 328K
- 推薦スキル: Tier A/B 据え置き。find-skills と frontend-design のインストール数更新

### 更新ファイル
- `specs/claude/changelog.md`
- `specs/claude/configuration.md`
- `specs/claude/skills-and-commands.md`
- `specs/codex/changelog.md`
- `kb/skills/_index.md`
- `kb/skills/sources.md`
- `kb/skills/recommended.md`
- `kb/update-history.md`

---

## 2026-04-06 — 公式ドキュメント巡回（04-05巡回を統合）

### 巡回対象URL
- Claude Code: llms.txt（80ページ）、changelog, settings, commands, env-vars, whats-new/2026-w14, ultraplan, fast-mode, checkpointing, remote-control
- Codex CLI: changelog
- スキルエコシステム: anthropics/skills, openai/skills, skills.sh, agentskills.io

### 検出された変更と更新内容

#### Claude Code
- **specs/claude/changelog.md** — v2.1.92 追加（`forceRemoteSettingsRefresh`、Bedrockウィザード、`/cost` モデル別内訳、`/release-notes` ピッカー化、Write差分60%高速化、`/tag`・`/vim` 削除、Linux seccomp）、v2.1.90 追加（`/powerup` コマンド）
- **specs/claude/configuration.md** — `forceRemoteSettingsRefresh` 設定追加、`CLAUDE_CODE_DISABLE_FAST_MODE`・`CLAUDE_REMOTE_CONTROL_SESSION_NAME_PREFIX` 環境変数追加
- **specs/claude/skills-and-commands.md** — `/ultraplan` コマンド追加、`/release-notes` 説明更新、`/pr-comments` 廃止反映

#### 新規ドキュメントページ検出（specs未反映・参考情報）
- `ultraplan.md` — クラウドプランニング機能（リサーチプレビュー）
- `fast-mode.md` — Fastモード詳細（$30/150 MTok、2.5x高速）
- `checkpointing.md` — チェックポイント/巻き戻し機能詳細
- `remote-control.md` — Remote Control詳細（server mode、spawn、capacity）
- `computer-use.md` — CLI内Computer Use（リサーチプレビュー）

#### Codex CLI
- 変更なし（CLI 0.118.0 が最新のまま）

### スキルエコシステム巡回
- anthropics/skills: 110K+ stars。新規コミットなし
- openai/skills: 16K+ stars、45スキル。新規コミットなし
- skills.sh: 91.5K件（+1.5K）。find-skills 774K installs
- agentskills.io: 対応プラットフォーム33に増加。新規: Kiro, Mistral Vibe, Snowflake Cortex Code, Databricks Genie Code等
- 推薦スキル変更なし（Tier A/B据え置き）

---

## 2026-04-04 — 公式ドキュメント巡回

### 巡回対象URL
- Claude Code: llms.txt（75ページ）、changelog, hooks, settings, env-vars, commands, mcp
- Codex CLI: changelog
- スキルエコシステム: anthropics/skills, skills.sh

### 検出された変更と更新内容

#### Claude Code
- **specs/claude/changelog.md** — v2.1.91 追加（MCP `_meta["anthropic/maxResultSizeChars"]` 500K上限オーバーライド、`disableSkillShellExecution` 設定、プラグイン `bin/` 実行ファイル同梱、ディープリンク複数行対応、Edit ツール短アンカー化、各種修正）
- **specs/claude/configuration.md** — `disableSkillShellExecution` 設定追加、`CLAUDE_CODE_PLUGIN_KEEP_MARKETPLACE_ON_FAILURE` 環境変数追加
- **specs/claude/hooks.md** — `PermissionDenied` の matcher 修正（matcherなし→ツール名）
- **specs/claude/mcp.md** — §8.8 ツール結果サイズのサーバー側オーバーライド機能を追加、セクション番号再整理

#### Codex CLI
- 変更なし（CLI 0.118.0 が最新のまま）

### スキルエコシステム巡回
- anthropics/skills: 105K→110K stars。構造的変更なし
- skills.sh: find-skills 750K→788K installs、frontend-design 211K→222K installs
- 推薦スキル変更なし（Tier A/B据え置き）
- kb/skills/_index.md, recommended.md のインストール数・stars数更新

---

## 2026-04-03 — 公式ドキュメント巡回

### 巡回対象URL
- Claude Code: llms.txt（75ページ）、changelog, hooks, settings, env-vars, commands
- Codex CLI: changelog

### 検出された変更と更新内容

#### Claude Code
- **specs/claude/changelog.md** — v2.1.90 追加（/powerup コマンド、PLUGIN_KEEP_MARKETPLACE_ON_FAILURE env var、.husky保護、Auto Mode境界尊重、PostToolUse format-on-save修正、PowerShell脆弱性修正、パフォーマンス改善）
- **specs/claude/skills-and-commands.md** — `/powerup`, `/fast`, `/release-notes`, `/stats`, `/insights` コマンド追加
- **specs/claude/configuration.md** — `CLAUDE_CODE_PLUGIN_KEEP_MARKETPLACE_ON_FAILURE` 環境変数追加
- **specs/claude/hooks.md** — `PermissionDenied` 入力フィールド修正（`tool_use_id`, `reason`）

#### Codex CLI
- 変更なし（CLI 0.118.0 が最新のまま）

### スキルエコシステム巡回
- スキップ（last_patrol: 2026-03-28、7日以内→4月5日以降に実施予定）

---

## 2026-04-02 — 公式ドキュメント巡回

### 巡回対象URL
- Claude Code: llms.txt（81ページ、前回75→6ページ増）、changelog, hooks, settings, mcp, scheduled-tasks, web-scheduled-tasks, discover-plugins
- Codex CLI: changelog

### 検出された変更と更新内容

#### Claude Code
- **specs/claude/hooks.md** — `CwdChanged`, `FileChanged`, `TaskCreated`, `WorktreeCreate` の入力フィールド修正（公式ドキュメントとの不整合解消）
- **specs/claude/skills-and-commands.md** — スケジュールタスク（セクション3: Cloud/Desktop/`/loop`比較、CronCreate/CronList/CronDelete）、プラグインマーケットプレース（セクション4: 公式マーケット、コードインテリジェンス11言語LSP、外部インテグレーション）追加。`/schedule`, `/reload-plugins` コマンド追加
- **specs/claude/mcp.md** — `MCP_CONNECTION_NONBLOCKING` 環境変数をMCPセクションに追記

#### Codex CLI
- 新バージョンなし（0.118.0 が最新、前回キャプチャ済み）

### スキルエコシステム巡回
- スキップ（last_patrol: 2026-03-28、5日前→7日以内のためスキップ。4月4日以降に実施予定）

### llms.txt ページ数変化（75→81）
- 6ページ増。新規ドキュメント: scheduled-tasks, web-scheduled-tasks, discover-plugins, plugin-marketplaces, plugins-reference, channels-reference

---

## 2026-04-01 — 公式ドキュメント巡回

### 巡回対象URL
- Claude Code: llms.txt（75ページ、前回73→2ページ増）、changelog, hooks, settings, env-vars, skills
- Codex CLI: changelog

### 検出された変更と更新内容

#### Claude Code
- **specs/claude/changelog.md** — v2.1.89 追加（大規模アップデート: defer permission, PermissionDenied hook, NO_FLICKER env, autocompact thrash検出, thinking summaries デフォルト無効化 他多数）
- **specs/claude/hooks.md** — `PermissionDenied` イベント追加、`PreToolUse` に `defer` permission decision 追加
- **specs/claude/configuration.md** — `showThinkingSummaries`, `cleanupPeriodDays` 動作変更注記追加。`CLAUDE_CODE_NO_FLICKER`, `MCP_CONNECTION_NONBLOCKING` 環境変数追加

#### Codex CLI
- **specs/codex/changelog.md** — CLI 0.118.0 追加（Windows sandbox proxy networking, device code flow, codex exec stdin, dynamic bearer tokens）

### スキルエコシステム巡回
- スキップ（last_patrol: 2026-03-28、7日以内→4月4日以降に実施予定）

### llms.txt ページ数変化（73→75）
- 2ページ増。新規ドキュメントの追加を示唆

---

## 2026-03-31 — 公式ドキュメント巡回

### 巡回対象URL
- Claude Code: llms.txt（73ページ、前回76→3ページ減）、settings, hooks, skills, mcp, changelog, env-vars
- Codex CLI: changelog

### 検出された変更と更新内容

#### Claude Code
- **specs/claude/changelog.md** — v2.1.87 追加（Cowork Dispatch メッセージ未配信修正のみ）
- **specs/claude/skills-and-commands.md** — `effort` フロントマターの `max` オプションに「Opus 4.6のみ」注記追加

#### Codex CLI
- 変更なし（CLI 0.117.0、App 26.323 が最新のまま）

### スキルエコシステム巡回
- スキップ（last_patrol: 2026-03-28、7日以内）

### llms.txt ページ数変化（76→73）
- 3ページ減。ページ統合の可能性（前回巡回でも79→76の減少傾向あり）

---

## 2026-03-30 — 公式ドキュメント巡回

### 巡回対象URL
- Claude Code: llms.txt（76ページ、前回79→3ページ減、再編成の可能性）、settings, hooks, skills, mcp, changelog
- Codex CLI: changelog

### 検出された変更と更新内容

#### Claude Code
- 新バージョンなし（v2.1.86が最新のまま）

1. **specs/claude/configuration.md** — 設定キー5件補完（前回以前の巡回で取りこぼし）
   - `autoMode`: Auto Mode分類器設定（`environment`, `allow`, `soft_deny`）
   - `disableAutoMode`: Auto Mode有効化の阻止（`"disable"`）
   - `useAutoModeDuringPlan`: プランモードでのAuto Modeセマンティクス（デフォルト`true`）
   - `defaultShell`: `!`コマンドのデフォルトシェル（`bash` / `powershell`）
   - `otelHeadersHelper`: 動的OpenTelemetryヘッダー生成スクリプト
   - `attribution` の重複エントリ修正

#### Codex CLI
- 変更なし（CLI 0.117.0、App 26.323 が最新のまま）

### スキルエコシステム巡回
- スキップ（last_patrol: 2026-03-28、7日以内）

### llms.txt ページ数変化（79→76）
- 3ページ減。ページ統合・リネームの可能性（詳細は次回以降に追跡）

---

## 2026-03-29 — 公式ドキュメント巡回

### 巡回対象URL
- Claude Code: llms.txt（79ページ、前回75→4ページ増）、changelog
- Codex CLI: changelog（変更なし）

### 検出された変更と更新内容

#### Claude Code (v2.1.86)

1. **specs/claude/changelog.md** — v2.1.86 追加
   - `X-Claude-Code-Session-Id` APIヘッダー
   - `.jj`/`.sl` VCS除外
   - `@` メンションのトークンオーバーヘッド削減
   - スキル説明文250文字上限
   - Read ツールのコンパクト行番号形式

2. **specs/claude/skills-and-commands.md** — 1件更新
   - `description` フロントマターに250文字上限の注記追加

#### Codex CLI
- 変更なし（CLI 0.117.0、App 26.323 が最新のまま）

### スキルエコシステム巡回
- スキップ（last_patrol: 2026-03-28、7日以内）

### llms.txt ページ数変化（75→79）
- 新規ページ: extended-thinking 等（4ページ追加確認）

---

## 2026-03-28 — スキルエコシステム巡回（初回動作確認）

### 巡回結果
- skills.shトレンド上位10件を確認（find-skills 750K, frontend-design 211K等）
- anthropics/skills: 104,564 stars（安定）
- openai/skills: 15,530 stars（安定）
- agentskills.io: 32プラットフォーム確認（Claude Code, Codex, Gemini CLI, Cursor, VS Code, GitHub Copilot, Kiro, Roo Code, JetBrains Junie, Databricks, Snowflake等）

### 更新ファイル
- kb/skills/_index.md: プラットフォーム数を修正（33→32）

### 知見
- skills.shトレンドはVercel系（find-skills, react-best-practices）とMicrosoft Azure系が上位を占める
- anthropics/skillsの公式スキルは安定。新規追加なし
- Tier A推薦スキル（obra/superpowers系）は引き続き有効

---

## 2026-03-28 — 公式ドキュメント巡回

### 巡回対象URL
- Claude Code: llms.txt（75ページ一覧取得、前回67→8ページ増）、settings, hooks, skills, mcp, plugins, channels, changelog
- Codex CLI: changelog

### 検出された変更と更新内容

#### Claude Code (v2.1.85)

1. **specs/claude/changelog.md** — v2.1.85 追加
   - Hooks `if` 条件フィールド（permission rule構文）
   - MCP OAuth RFC 9728 対応
   - `CLAUDE_CODE_MCP_SERVER_NAME`, `CLAUDE_CODE_MCP_SERVER_URL` 環境変数
   - deep link 5,000文字対応
   - スケジュールタスクのタイムスタンプマーカー

2. **specs/claude/hooks.md** — 2件更新
   - `if` 条件フィールドの仕様追加（v2.1.85）: ツールイベント専用、permission rule構文
   - `TaskCreated` がブロック可能（Yes）に修正

3. **specs/claude/configuration.md** — 環境変数2件追加
   - `CLAUDE_CODE_MCP_SERVER_NAME`, `CLAUDE_CODE_MCP_SERVER_URL`

4. **specs/claude/skills-and-commands.md** — フロントマター1件追加
   - `paths` フィールド: glob パターンでスキル自動適用を限定

5. **specs/claude/mcp.md** — OAuth 1件追加
   - RFC 9728 Protected Resource Metadata ディスカバリ対応

#### Codex CLI

6. **specs/codex/changelog.md** — 2エントリ追加
   - CLI 0.117.0（2026-03-26）: プラグインのファーストクラスワークフロー化、サブエージェントパスベースアドレス等
   - Plugin Support Released（2026-03-25）: プラグインバンドル導入

### llms.txt ページ数変化（67→75）
新規ドキュメントページ検出: channels, channels-reference, checkpointing, chrome, claude-code-on-the-web, discover-plugins, fast-mode, features-overview, keybindings, microsoft-foundry, output-styles, plugin-marketplaces, plugins, plugins-reference, remote-control, scheduled-tasks, server-managed-settings, statusline, voice-dictation, web-scheduled-tasks 等（一部は既存ページのリネーム/リオーガナイズの可能性あり）

### 変更なし（差分なし確認済み）
- specs/claude/agent-teams.md — 公式ドキュメントとの大きな差分なし
- specs/claude/best-practices.md — 公式ドキュメントとの大きな差分なし

---

## 2026-03-27 — AiToEarn 再調査（業務ドメイン深掘り込み）

### 書き直しファイル
- `kb/external/aitoearn/analysis.md` — AiToEarn徹底調査レポート（再調査版）。frontmatter追加、libs/16モジュール詳細分析、CLAUDE.md未成熟事例評価、Docker Compose構成分析、業界トレンド対比
- `kb/external/aitoearn/takeaways.md` — 採用判断（再調査版）。frontmatter追加、法規制リスク（日本/EU/米国）追加、前回調査との差分表追加

### 新規ファイル
- `kb/domains/content-monetization/overview.md` — コンテンツ収益化業務ドメイン深掘り（新規ドメイン）。市場動向（$43.5億→$128.5億）、CPS/CPE/CPM収益モデル、8ステップパイプライン、プラットフォーム別戦略（YouTube/TikTok/Instagram/X/LinkedIn/Threads/ブログ/Substack）、法規制（日本ステマ規制/EU AI Act/米国各州法）、AIエージェント活用指針、ハーネス設計への示唆

### 更新ファイル
- `kb/external/_index.md` — AiToEarnの最終確認日を2026-03-27に更新、説明を拡充
- `kb/domains/_index.md` — content-monetizationドメインを追加

### 主な知見（前回からの追加分）
- AiToEarnのCLAUDE.mdはNx公式テンプレートのまま（未成熟事例）→ 二層構造（公式テンプレート+カスタマイズ層）の推奨に変更
- libs/nest-mcpモジュールが「既存Web APIのMCP化」の具体実装として最も有用なパターン
- コンテンツ収益化市場は2025年$43.5億→2029年$128.5億（CAGR 31.4%）の急成長
- 2026年のトレンド: ハイブリッド（AI+人間）がAI onlyより信頼度+33%、エンゲージメント+23%上回る
- 法規制が急速に整備中: EU AI Act Article 50（2026年8月）、カリフォルニアAI透明性法（2026年1月）、日本ステマ規制（2023年10月施行済み）
- Hub-and-Spokeモデル（1本のハブコンテンツ→10+バリエーション）でリーチ+35%
- 総合評価をC+からB-に上方修正（業務ドメイン知見の価値を考慮）

---

## 2026-03-26 — claude-peers-mcp 調査

### 追加ファイル
- `kb/external/claude-peers/analysis.md` — claude-peers-mcp徹底調査レポート（基本情報、アーキテクチャ、MCPツール4種、セキュリティ評価、公式Agent Teams比較、類似ツール5件比較）
- `kb/external/claude-peers/takeaways.md` — 採用判断（Brokerデーモンパターン、スコープ付きピア発見、自動コンテキストサマリーの3パターン抽出）

### 更新ファイル
- `kb/external/_index.md` — claude-peers-mcpをレジストリに追加（ステータス: reference）
- `kb/update-history.md` — 本エントリを追加

### 主な知見
- Louis Arge作のClaude Code P2Pメッセージング MCPサーバー。GitHub 1,249スター、TypeScript/Bun、ライセンス未明示
- Broker (localhost:7899) + SQLite + MCPチャネルプロトコルによるリアルタイム配信アーキテクチャ
- 公式Agent Teams（実験的）と補完関係にあるが、機能重複が大きい。ライセンス未明示・成熟度不足（Issue 16件中0件クローズ、メッセージロスト問題複数）により統合は不採用
- 設計パターン3件を抽出: (1) Brokerデーモン自動起動パターン、(2) スコープ付きピア発見（machine/directory/repo）、(3) 自動コンテキストサマリー
- マルチエージェント協調の3層分類を整理: ビルトイン層（Agent Teams）/ MCP拡張層（claude-peers等）/ 外部管理層（claude-squad等）。harness-harnessはビルトイン層基本+パターン抽出方針

---

## 2026-03-26 — AiToEarn 調査

### 追加ファイル
- `kb/external/aitoearn/analysis.md` — AiToEarn徹底調査レポート（基本情報、技術アーキテクチャ、MCP対応、収益化モデル、類似ツール比較、harness-harness適用評価）
- `kb/external/aitoearn/takeaways.md` — 採用判断（MCP HTTP公開パターン、Nxモノレポ向けCLAUDE.md等）

### 更新ファイル
- `kb/external/_index.md` — AiToEarnをレジストリに追加（ステータス: reference）

### 主な知見
- AiToEarnはAI活用SNSコンテンツマーケティングの全自動化プラットフォーム（Monetize/Publish/Engage/Createの4Agent構成）
- GitHub 12,431スター、MIT License、TypeScript 92.6%、NestJS+Nx+Electron構成
- MCP HTTP公開パターン（`"type": "http"`でWeb APIをMCPサーバー化）がharness-harnessテンプレートとして有用
- NxモノレポのCLAUDE.md配置パターンが参考になる
- ツール自体の統合・定期監視は不要（ドメイン特化度が高いため）

---

## 2026-03-26 — DeerFlow 2.0 調査（research-kbスキル実行）

### 追加ファイル
- `kb/external/deerflow/analysis.md` — ByteDance製SuperAgentハーネスの深掘り分析
- `kb/external/deerflow/takeaways.md` — 採用判断（Harness/App分離、Progressive Skill Loading等）

### 主な知見
- Harness/App分離（`Harness must never import App`）がharness-harnessの設計原則と完全合致
- Progressive Skill Loading = 段階的開示の具体実装
- skills/public + skills/custom の二層構造 = templates/ + プロジェクト固有の対応
- メモリの信頼度スコア+タイムスタンプはkb/知見管理に応用可能
- LangGraph依存やServer-first構成は不採用（パターンのみ抽出）

---

## 2026-03-26 — マルチハーネスベストプラクティス調査

### 追加ファイル
- `kb/research/2026-03-26-multi-harness-best-practices.md` — 1プロジェクト複数AIハーネスのベストプラクティス調査

### 調査トピック（5分野）
1. Claude Code の目的別ハーネス設計（CLAUDE.md スコープ、rules paths、agents、skills）
2. Codex CLI のプロファイル活用（config.toml profiles、AGENTS.md 階層マージ）
3. モノレポでの AI 設定パターン（Cursor .mdc、Copilot instructions、Windsurf rules）
4. マルチエージェント協調パターン（サブエージェント、Agent Teams、ペルソナ設計）
5. 非技術ドメインのハーネス設計（マーケティング、分析、自律学習）

### 主な知見
- Claude Code は rules(paths指定) + agents/ + skills(paths指定) の3層で目的別ハーネスを最も細かく制御可能
- Codex CLI は profiles で設定セット切替、AGENTS.md 階層マージでディレクトリ別指示を実現
- AGENTS.md がクロスツール標準化（Codex, Copilot, Cursor, Windsurf, Amp, Devin が読み取り）
- Agent Teams（実験的）で複数エージェントが共有タスクリスト+メールボックスで協調可能
- 非技術ドメインもエージェント定義 + 永続メモリで対応可能（data-scientist 公式例あり）

---

## 2026-03-26 — autoresearch調査（research-kbスキル初回実行）

### 追加ファイル
- `kb/external/autoresearch/analysis.md` — Karpathy autoresearchの深掘り分析
- `kb/external/autoresearch/takeaways.md` — 採用判断（Claude/Codexクロスレビュー統合版）

### 調査方法
- Phase 1: Claude徹底調査（GitHub, Web, ソースコード）
- Phase 2: Codex独自調査（codex exec, 325kトークン使用）
- Phase 3: クロスレビュー統合

### 主な知見
- 「bounded autoresearch pattern」: 固定評価器+単一可変面+予算+台帳の6要素をテンプレート化候補
- ML訓練基盤そのものは不採用（GPU依存）。設計パターンのみ取り込む
- 派生プロジェクト`autoimprove-cc`がCLAUDE.md自動改善を既に実装

## 2026-03-26 — 公式ドキュメント巡回（自律巡回）

### 巡回対象URL
- Claude Code: llms.txt（67ページ一覧取得）、settings, hooks, skills, mcp, agent-teams, best-practices, changelog
- Codex CLI: changelog

### 検出された変更と更新内容

#### Claude Code (v2.1.83〜v2.1.84)

1. **specs/claude/hooks.md** — 新hookイベント3件、フィールド追加
   - `CwdChanged` イベント（v2.1.83）: ワーキングディレクトリ変更時に発火
   - `FileChanged` イベント（v2.1.83）: 監視ファイルのディスク変更時に発火（matcher: ファイル名）
   - `TaskCreated` イベント（v2.1.84）: TaskCreate でタスク作成時に発火
   - Command ハンドラに `shell` フィールド追加（`"bash"` / `"powershell"`）
   - WorktreeCreate の HTTP フック対応（`hookSpecificOutput.worktreePath`）
   - SessionEnd matcher に `bypass_permissions_disabled` 追加
   - StopFailure matcher に `invalid_request` 追加
   - InstructionsLoaded 入力に `parent_file_path` 追加
   - 共通入力に `worktree` フィールド追加

2. **specs/claude/configuration.md** — 新設定キー・環境変数
   - `managed-settings.d/` ドロップインディレクトリ（v2.1.83）
   - `sandbox.failIfUnavailable`, `disableDeepLinkRegistration` 設定（v2.1.83）
   - `allowedChannelPlugins` managed設定（v2.1.84）
   - 環境変数4件: `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB`, `CLAUDE_CODE_DISABLE_NONSTREAMING_FALLBACK`, `CLAUDE_STREAM_IDLE_TIMEOUT_MS`, `ANTHROPIC_DEFAULT_{OPUS,SONNET,HAIKU}_MODEL_SUPPORTS`

3. **specs/claude/skills-and-commands.md** — フロントマター・コマンド追加
   - スキル `shell` フロントマター（`powershell` 対応）
   - エージェント `initialPrompt` フロントマター（v2.1.83）
   - `/color`, `/copy [N]` コマンド追加

4. **specs/claude/mcp.md** — 上限・重複排除
   - MCPツール説明・サーバー指示の2KB上限（v2.1.84）
   - ローカル/claude.aiコネクタ間のMCPサーバー重複排除（v2.1.84）

5. **specs/claude/changelog.md** — 不足バージョン追記
   - v2.1.84, v2.1.83 の詳細追記
   - v2.1.79, v2.1.74, v2.1.73 を新規追加

#### Codex CLI

6. **specs/codex/changelog.md** — 不足エントリ追記
   - アプリ 26.318, 26.317拡充, 26.316, 26.311 を追加

### 変更なし（差分なし確認済み）
- specs/claude/agent-teams.md — 公式ドキュメントとの大きな差分なし
- specs/claude/best-practices.md — 公式ドキュメントとの大きな差分なし
- specs/codex/configuration.md — 新規公式変更なし

---

## 2026-03-23 — 公式ドキュメント巡回（自律巡回）

### 巡回対象URL
- Claude Code: settings, skills, hooks, mcp, agent-teams, best-practices, sub-agents, headless（全8ページ）
- Codex CLI: config-reference, slash-commands, skills, changelog（全4ページ）

### 検出された変更と更新内容

#### Claude Code

1. **specs/claude/configuration.md** — 新設定キー15件追加
   - `respectGitignore`, `includeGitInstructions`, `channelsEnabled`, `allowManagedPermissionRulesOnly`
   - `strictKnownMarketplaces`, `blockedMarketplaces`, `pluginTrustMessage`
   - `awsAuthRefresh`, `awsCredentialExport`, `voiceEnabled`
   - `spinnerTipsEnabled`, `spinnerTipsOverride`, `prefersReducedMotion`
   - `fastModePerSessionOptIn`, `teammateMode`, `feedbackSurveyRate`, `showClearContextOnPlanAccept`
   - `includeCoAuthoredBy` の非推奨化を記録

2. **specs/claude/mcp.md** — 新機能5件追加
   - MCP Tool Search（`ENABLE_TOOL_SEARCH`）
   - MCP Resources（`@` メンション参照）
   - MCP Elicitation（Form/URL モード）
   - `claude mcp serve`（Claude Code を MCP サーバーとして使用）
   - OAuth 詳細（固定コールバックポート、事前設定認証情報、メタデータディスカバリ）
   - Managed MCP の Policy-based Control（`serverName`/`serverCommand`/`serverUrl` マッチング）

3. **specs/claude/skills-and-commands.md** — 3件更新
   - ビルトインサブエージェント追加: `statusline-setup`, `Claude Code Guide`
   - ヘッドレスモード（非対話モード）セクション新規追加: `--bare`, `--output-format`, `--json-schema`, `--allowedTools`, `--continue`/`--resume`

#### Codex CLI

4. **specs/codex/configuration.md** — 大規模更新
   - 新設定キー9件追加: `model_context_window`, `forced_login_method`, `forced_chatgpt_workspace_id`, `cli_auth_credentials_store`, `default_permissions`, `file_opener`, `check_for_update_on_startup`, `allow_login_shell`
   - 新機能フラグ2件: `unified_exec`（stable）, `undo`
   - Agent管理セクション新規追加: `agents.max_threads`, `agents.max_depth`, `agents.<name>.description`
   - UI設定セクション新規追加: `tui.theme`, `tui.animations`, `tui.notifications`, `tui.status_line`
   - 承認粒度セクション新規追加: `approval_policy.granular.*`
   - **Skills パス変更**: `.codex/skills/` → `.agents/skills/`（CWD/親/ルート/ユーザー/管理者/システムの6レベル）
   - `agents/openai.yaml` メタデータ追加: UI設定、`allow_implicit_invocation`ポリシー、ツール依存定義
   - スキルインストーラー（`$skill-installer`）の追加
   - スキル有効化/無効化設定の追加

5. **specs/codex/commands.md** — `/send-feedback` コマンド追加

6. **Codex Changelog 主要項目**:
   - CLI 0.116.0（2026-03-19）: `userpromptsubmit` フック、Realtime セッション改善
   - GPT-5.4 mini（2026-03-17）: 新モデル追加
   - CLI 0.115.0（2026-03-16）: `view_image`, Smart Approvals, Python SDK
   - CLI 0.114.0（2026-03-11）: 実験的Hooks（SessionStart, Stop）、Code Mode

#### Mapping 更新

7. **mapping/claude-to-codex.md** — Skills パスを `.codex/skills/` → `.agents/skills/` に更新
8. **mapping/codex-to-claude.md** — 同上 + 移行ガイド更新
9. **mapping/shared-concepts.md** — Skills パス更新 + `agents/openai.yaml` メタデータ拡張を追記

### 変更なし（差分なし確認済み）
- specs/claude/hooks.md — 既存仕様書が最新の公式ドキュメントと一致
- specs/claude/agent-teams.md — 既存仕様書が最新の公式ドキュメントと一致
- specs/claude/best-practices.md — 軽微な追加（Chrome拡張、プラグイン言及）のみ。仕様影響なし

### 要確認事項
- Codex Skills の `.codex/skills/` → `.agents/skills/` パス変更が正式な移行なのか、並行サポートなのかは公式アナウンスで確認が必要
- Codex CLI 0.116.0 の `userpromptsubmit` フックが Hooks 仕様の正式イベント追加なのか要確認

## 2026-03-23 — 外部プロジェクト初期調査

### 追加ファイル
- `kb/external/_index.md` — 外部プロジェクト調査レジストリ
- `kb/external/openclaw/analysis.md` — OpenClaw深掘り分析
- `kb/external/openclaw/takeaways.md` — OpenClawからの知見と採用判断
- `kb/external/gstack/analysis.md` — gstack深掘り分析
- `kb/external/gstack/takeaways.md` — gstackからの知見と採用判断
- `kb/external/superpowers/analysis.md` — superpowers深掘り分析
- `kb/external/superpowers/takeaways.md` — superpowersからの知見と採用判断

### 削除ファイル
- `kb/external/openclaw/.gitkeep`
- `kb/external/gstack/.gitkeep`
- `kb/external/superpowers/.gitkeep`

### 調査概要

3つの主要な外部プロジェクトを調査:

1. **OpenClaw** (Peter Steinberger) — ローカルファーストの自律AIエージェント。20+チャネル統合、53+バンドルスキル、180,000+ GitHub Stars。パーソナルAIアシスタントとしての方向性はharness-harnessと異なるが、SKILL.mdフォーマット標準・3層スキル優先順位・ゲーティング機構を採用。

2. **gstack** (Garry Tan) — ロールベースの仮想開発チームワークフロー。28スキル、構造化スプリントプロセス。安全ガードレール（/careful, /freeze, /guard）・2層テスティング・グローバル/ローカルインストールモデルを採用。

3. **superpowers** (Jesse Vincent) — マルチプラットフォームスキルフレームワーク。Claude Code/Codex/Cursor/OpenCode対応。SKILL.mdフロントマター標準の策定者。マルチプラットフォームディレクトリ構造・Hookベース初期化・CSO概念を採用。

### 横断的な主要判断

| 判断 | 項目 |
|------|------|
| 採用（高優先度） | SKILL.mdフロントマター標準、マルチプラットフォームディレクトリ構造、安全ガードレール、構造化プロセステンプレート、Hookベース初期化、グローバル/ローカルインストール |
| 採用（中優先度） | 3層スキル優先順位、ゲーティング機構、CSO、2層テスティング、クロスモデル対応 |
| 検討 | シンボリックリンク戦略、ロールベース設計、ワークフロー選択肢、Git Worktree、自己修正型エージェント |
| 不採用 | マルチチャネル統合（範囲外）、常駐デーモンモデル（過剰） |

## 2026-03-23 — project-alpha初回dogfoodingフィードバック

### 追加ファイル
- `logs/evaluations/2026-03-23-project-alpha-diagnosis.md` — project-alphaハーネス診断レポート
- `logs/evaluations/2026-03-23-project-alpha-improvement-proposal.md` — 改善提案書
- `logs/evaluations/2026-03-23-project-alpha-feedback.md` — 改善実施後のフィードバック
- `docs/decisions/ADR-001-harness-improvement-process.md` — 作業プロセス標準化

### 主な学び
- セキュリティhookに `|| true` は禁物（テンプレートに反映要）
- hookのJSONパースはjq必須（テンプレートの前提条件に追加要）
- 診断は推測ではなくファイル内容を実際にパースして判定すべき
- gitignored設定の改善はPR対応不可（手動推奨として別セクション化要）
- claude-pr-reviewの指摘品質が高い（ワークフローテンプレート化候補）

## 2026-03-24 — Codex CLI Skills/Hooks サポート発見・仕様反映

### 発見内容

Codex CLI が以下の機能をサポートしていることを確認:

1. **Skills（stable）**: SKILL.md フロントマター形式で Claude Code と完全互換。`.codex/skills/`（プロジェクト）、`~/.codex/skills/`（グローバル）に配置。バンドルスキル 3 種（`skill-creator`, `skill-installer`, `openai-docs`）。`/skills` コマンド、`$` メンション、暗黙マッチングで起動。`skill_mcp_dependency_install` フラグは stable。

2. **Hooks（実験的）**: `codex_hooks` フラグで有効化（デフォルト無効）。対応イベントは `SessionStart`, `Stop`, `UserPromptSubmit` の 3 種のみ（Claude Code は 17+）。ハンドラは `command` のみ（Claude は command/HTTP/Prompt/Agent の 4 種）。`config.toml` の `[[hooks]]` テーブル配列で設定。終了コード 2 でブロック可能（`UserPromptSubmit`）。

### 更新ファイル

- `specs/codex/configuration.md` — Skills（セクション 6）と Hooks（セクション 7）を追加
- `mapping/claude-to-codex.md` — Skills セクションを「対応なし」→「直接対応」に更新。Hooks セクションを「対応なし」→「部分対応（実験的）」に更新
- `mapping/codex-to-claude.md` — Skills（セクション 5）と Hooks（セクション 6）を新規セクションとして追加。以降のセクション番号を繰り下げ
- `mapping/shared-concepts.md` — Skills（セクション 9）を共通概念として追加。Hooks（セクション 10）を「なし」→「実験的サポート」に更新。機能対応サマリー表を更新
- `docs/codex-plan.md` — 「Hooks 不在はラッパースクリプトで埋める」→「Hooks はネイティブ + ラッパースクリプトの併用で埋める」に更新。Claude 先行領域の記述を修正
- `kb/changelog.md` — 本エントリを追加

### 影響と方針変更

- **Skills は完全な共通概念に昇格**: `.claude/skills/` と `.codex/skills/` で SKILL.md を共有可能。harness-harness のスキルテンプレート戦略を共通化できる
- **Hooks は部分的共通概念**: 3 イベント（SessionStart, Stop, UserPromptSubmit）は両プラットフォームで利用可能。残りは引き続き Claude 固有
- **codex-plan.md の方針修正**: Hooks 代替のラッパースクリプトは引き続き必要だが、共通 3 イベントについてはネイティブ Hooks を優先利用する方針に変更
