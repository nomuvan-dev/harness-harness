---
name: patrol-docs
description: |
  Claude Code・Codex CLIの公式ドキュメントとスキルエコシステムを巡回し、specs/・kb/を最新化するスキル。
  変更があればcommit→push→PR作成（→自動マージ）まで実行。
  スキルエコシステム（公式スキル、推薦スキル、トレンド）も巡回対象。
  「巡回して」「公式ドキュメント巡回」「patrol」「specs更新して」で起動。
  定期実行はlaunchd-scheduleスキルと組み合わせて実現。
---

# patrol-docs スキル

Claude Code・Codex CLIの公式ドキュメントとスキルエコシステムを巡回し、harness-harnessのspecs/・kb/を最新化する。

## 引数

- `--auto-merge` (デフォルト: true): PRを自動マージする。`false`指定でPR作成のみ
- `--skip-cache`: キャッシュを無視して全URL巡回

## 処理フロー

### Phase 0: 前回導入した仕組みを動かして検算する（2026-12-21 巡回で導入。最優先）

> **「構造で担保した」と記録した仕組みは、次の回に実際に動かして検算するまで担保されていない（2026-12-21 巡回の最大の反省）**: 前回は未追跡数百件の再掲問題を `excluded`（パターン＋理由）で解決したと記録した。**今回それを実行したところ、248 件の未追跡が 248 件のまま素通りした。1件も除外されなかった。** 原因は書式とコードの不一致2点——記録されたパターンは `https://` 省略形なのに判定コードは完全 URL に `fnmatch` していた、かつパターンは `{a,b}` のブレース展開を使うが **`fnmatch` はブレース展開を解釈しない**。
>
> 前回の反省は「散文の TODO は機能しないからデータ構造にする」だった。それは正しく、`reconciled` フラグは機能した。**しかしデータ構造にしても、それを読むコードが散文（スキルに貼ったスニペット）のままなら同じことが起きる。** `reconciled` が機能したのは判定が1行で書き間違えようがなかったからで、`excluded` は判定が複雑だったので壊れた。しかも **0 件一致は「除外対象が無かった」と見分けがつかず黙って素通りする。**
>
> この失敗は過去3回と同じ骨格を持つ（受動的規則 → 網羅性なし / ソースを名指しした bash → 別ソースに穴 / 書式未検証のパターン → 1件も当たらず）。**共通するのは「仕組みを記録した時点で解決したことにした」こと。記録と検算は別の作業で、検算は次の回の冒頭にしか実施できない。**

**手順**: 巡回の最初に、前回の巡回で導入・変更した仕組みを**まず実行して出力を確かめる**。期待と違ったら、データではなく**自分の判定コードを先に疑う**。

```bash
python3 scripts/patrol-triage.py selftest     # excluded / claims / recent / probes の検算。FAIL なら先に直す
```

> **2026-12-23 巡回時点で Phase 0 は2回連続「前回直したものが今回も動く」を確認できている**（`selftest` PASS、`excluded` が 248 → 10 件）。**この手順は通算3回、自分のバグを捕まえた**（`content_md5` のキー名誤り / `excluded` の不発 / `claims` の `import io` 漏れ）。スキルにスニペットを貼らずスクリプトに置く方針は維持すること。
>
> **`selftest` が検算する機構は4つに増えた**（`excluded` / `claims` / `recent` / `probes`）。**`probes` の回帰ケースは追加したその場で MISS を出し、自分の新しいバグ（スラッシュコマンドと CLI フラグを識別子として拾えていなかった）をその回のうちに捕まえた**——**回帰ケースを「それが防ぐはずだった実際の失敗」で固定すると、こうして即座に効く**。**3つとも「0 件一致が、対象が無かったのか抽出が壊れているのか区別できず黙って素通りする」という同じ失敗モードを持つ**ため、いずれも**実在する既知サンプルで件数の下限を毎回検査する**形にしてある。新しい判定機構を足すときは、必ずこの形で `selftest` に回帰ケースを固定すること。

**スキルにスニペットを貼るのではなく、判定ロジックは `scripts/patrol-triage.py` に置く。** 複雑な判定をスキル本文のサンプルコードとして持つと、実データの書式を満たしているかを誰も確かめない。

### Phase 0.5: 前回収載した事実を読み直す（2026-12-23 巡回で導入。Phase 1 のハッシュ比較と並行して行う）

> **「公式に収載された事実」は翌日に撤回されうる（2026-12-23 巡回の最大の反省）**: 2026-12-22 に収載した「一発スケジュールタスクの前倒し幅の拡大」は**翌日の本文で元に戻されており**、2026-12-20 に「訂正した」と記録した「`SubagentStop` で `SubagentHandback` 経由のレポートが読める」は **v2.1.354 の `Reverted` で撤回されていた**。
>
> **2026-12-16 巡回に既に「specs にバージョン注記付きで書いた事実は反転し得る」と書いてあった。** それ自体は正しかったが、**そのときの実例（`InstructionsLoaded`）が数ヶ月単位の反転だったため「たまに起きること」として扱っていた**。**反転は次の回に起きうる。** しかも片方は**自分が前回収載したばかりの行**、もう片方は**前回「訂正した」と誇らしく記録した行**だった。
>
> **「訂正済み」「収載済み」「確認済み」というラベルは、次の回には何の保証にもならない。** これは Phase 0 の反省（「構造で担保した」仕組みは次の回に動かすまで担保されていない）と**完全に同じ骨格**で、対象が「仕組み」から「事実」に変わっただけである。
>
> **今回気づけたのは `.patrol-cache/md/` との `diff` を取ったからだが、運の要素が大きい**。64 件の変化ページを読む過程でたまたま目に入っただけで、**「前回収載した事実を確認する」という手順は存在しなかった**。変化ページが 200 件ある回なら見落としていた。

> **確認作業そのものを手書きの `grep` でやらないこと（2026-12-24 巡回の最大の反省）**: 前回 `recent` をスクリプトに置いたのは正しかったが、**その出力を使う側の作業を散文（「挙がった行を `diff` で確認する」）のままにしていた**。結果、26 行の再確認を**ファイル名と検索文字列をその場で手打ちした `grep -c` 15 本**でやり、**2本が偽の `0` を返した**——原因は事実の撤回ではなく**自分のファイル名の推測ミス**（`/big-bets` を `slash-commands.md` に、PR Steward の設定を `pr-steward.md` に探した。実際は `commands.md` と `pr-steward-setup.md`）。
>
> **これはこのスキルが3回直してきた失敗モードそのもの**（`excluded` の不発 / `claims` の完全一致 / `recent` のマーカー漏れ）で、**対象が「貼られたスニペット」から「その場で書く使い捨てのコマンド」に変わっただけ**である。**使い捨てだからこそ誰も検算しない。** 助かったのは 0 を「おかしい」と思って引き直したからにすぎず、**26 件が 60 件ある回なら1本の偽 0 を「撤回された」と誤読して廃止注記を書いていた。**

**手順**: 前回の巡回日を渡して実行する。`recent` は列挙だけでなく **`.patrol-cache/md/` 全体への照合**まで行い、行から設定キー・環境変数・ツール名・スラッシュコマンド・CLI フラグを抽出して、**本文に1つも見つからない行を `GONE` として出す**。

```bash
python3 scripts/patrol-triage.py recent 2026-12-23   # ← 前回の巡回日
```

- **`GONE` の行だけを調査対象にする**。`OK` は識別子が本文に残っていることを機械的に確認済み
- **`GONE` を見ても、撤回を疑う前にまず識別子の綴りと本文キャッシュの鮮度を疑う**（偽の 0 を実際に出したことがある）
- **`KEY?`（照合キーを抽出できなかった行）は人手で確認する**。日本語の要約だけで英字の識別子を持たない行がこれに当たるので、**収載時はキー名・フラグ名をバッククォートで必ず書く**

- **とくに「反転した」「訂正した」と書いた行を優先する**。一度反転した箇所は再反転しやすい
- **撤回は diff の `-` 側に現れる**（行の置換、または一文まるごとの削除）。2026-12-18 の反省「機能の削除は `-` 側に現れる」と同じ読み方を、**自分の前回の収載に対して**適用する
- **収載するときは必ず日付マーカー `YYYY-MM-DD 巡回で収載` を書くこと。** これが `recent` の索引になる——**マーカーを省いた収載は、次の回に読み直す対象から漏れる**

### Phase 1: 変更検出

> **回の重さは changelog ではなく `.md` の変化件数で測る（2026-12-22 巡回の反省2）**: 「新リリースなし」の回は前2回とも `.md` の実変更が1〜9件で実際に軽かった。**2026-12-22 も changelog ページはバイト単位で同一だったが、`.md` は 68 件が変化していた。** しかもその回に検出した**セキュリティ直結の2件（auto モードの拒否ルール可読性、MCP 互換モードによる OAuth 検証スキップ）はどちらも changelog に一切現れていない**。スキルには既に「changelog に載らない事実がある」と書いてあったが、それは「変更を見落とすな」の意であって「**回の規模を見誤るな**」とは読んでいなかった。**ハッシュ比較を終えるまで、その回に割く時間を見積もらないこと。**

キャッシュ（`.patrol-cache/url-metadata.json`、gitignored）を活用し、変更があったURLのみを特定する。

1. **巡回起点の取得**: 以下からURLを柔軟に収集
   - Claude Code: `https://code.claude.com/docs/llms.txt` からドキュメント一覧を取得
   - Codex: `https://developers.openai.com/codex/changelog` を起点に関連ページを辿る
   - 前回のキャッシュに記録されたURLも対象

   > **`llms.txt` との突合を毎回やる（2026-12-18 巡回の最大の反省。必須手順）**: 「`llms.txt` から一覧を取得」と書いてあっても、実際には**前回キャッシュの URL セットをそのまま再取得していただけ**で一覧との突合をしておらず、**230 ページ中 74 件しか巡回対象になっていなかった**。未追跡だったのは `permissions.md` / `permission-modes.md` / `ship-command.md` / `approvals*.md` / `pr-steward.md` / `worktrees.md` / `sessions.md` / `headless.md` / `statusline.md` / `sandbox-*.md` / `plugins/*.md` / `claude-directory.md` / `hooks-guide.md` といった**ハーネス設計の中核ページ**である。**積み残し TODO が3回消化されなかった根因もこれ**（ページが巡回対象に入っていないので、TODO を読んで思い出すしかなかった）。前回追記した「発見した URL を追加する」は受動的な規則にすぎず、網羅性は担保しない。**Phase 1 の最初に必ず機械的に突合し、未追跡ページを列挙して、ハーネス設計に効くものを対象に加えること。**

> **突合は「索引を持つ全ソース」に対して行う（2026-12-19 巡回の最大の反省）**: 前回この手順を入れたとき、**`code.claude.com/docs/llms.txt` を名指しした形で書いてしまった**ため、**Codex 側には同じ穴がそのまま残った**。`learn.chatgpt.com/llms.txt` が列挙する 210 ページのうち追跡は5本だけで、**`config-file/config-reference.md`（157KB、Codex 設定の一次情報）/ `agent-configuration/rules.md` / `permissions.md` / `sandboxing.md` / `reference/commands.md` が丸ごと未追跡**だった。結果、**Codex の権限ルール機構（`.rules` / `prefix_rule()`）という設計の中心が specs に無く、`mapping/` には「`permissions.deny` は Codex に対応なし」という誤った変換ルールが載っていた**。**反省を特定のソースに紐づけて書くと、同じ穴を別のソースに残す。** 下表のソースすべてについて毎回突合すること。

| ソース | 索引 URL | 備考 |
|:--|:--|:--|
| Claude Code | `https://code.claude.com/docs/llms.txt` | `https://code.claude.com/docs/en/*.md` を抽出（約 230 ページ） |
| Codex / ChatGPT | `https://learn.chatgpt.com/llms.txt` | `https://learn.chatgpt.com/docs/*` を抽出し `.md` を付けて取得（約 210 ページ） |
| Agent Skills 標準 | `https://agentskills.io/llms.txt` | 11 ページ。各ページの `.md` 版あり。**`https://agentskills.io/.well-known/search?q={query}` でサイト横断検索を Markdown で返す**ので、クロールより検索が速い（2026-12-20 巡回で発見） |

```bash
# ① Claude Code
curl -sL https://code.claude.com/docs/llms.txt -o "$W/pages/code.claude.com_docs_llms.txt"
grep -oE 'https://code\.claude\.com/docs/en/[a-zA-Z0-9/_-]+\.md' "$W/pages/code.claude.com_docs_llms.txt" | sort -u > "$W/index_urls.txt"

# ② Codex / ChatGPT（.md を付けて取得する）
curl -sL https://learn.chatgpt.com/llms.txt -o "$W/pages/learn.chatgpt.com_llms.txt"
grep -oE 'https://learn\.chatgpt\.com/docs/[a-z0-9/-]+' "$W/pages/learn.chatgpt.com_llms.txt" | sort -u | sed 's|$|.md|' >> "$W/index_urls.txt"

sort -u "$W/index_urls.txt" -o "$W/index_urls.txt"
python3 -c "import json;print('\n'.join(json.load(open('.patrol-cache/url-metadata.json'))['urls']))" | sort -u > "$W/tracked.txt"
comm -23 "$W/index_urls.txt" "$W/tracked.txt"   # ← 未追跡ページ
```

2. **キャッシュとの比較**: 各URLのページ内容を取得し、前回キャッシュのMD5ハッシュと比較
   - 変更なし → スキップ
   - 変更あり or 新規 → Phase 2の対象に追加

3. **キャッシュ更新**: 今回のハッシュを `.patrol-cache/url-metadata.json` に保存

4. **ハッシュ差分の解釈（2026-12-15 巡回の知見。重要）**: 「変更あり」は実変更を意味しない。
   - **`.md` を返すページ（`code.claude.com/docs/en/*.md`、`llms.txt`）はハッシュが安定**しており、差分＝実変更とみなしてよい
   - **HTML を返すページはビルドID等で毎回ハッシュが動く**。`learn.chatgpt.com/docs/*`、`developers.openai.com/codex/*`、GitHub の HTML ページ、`claude.com/plugins`、`skills.sh/`、`agentskills.io/` が該当。**これらは「変更あり」と出ても実変更の根拠にならない**
   - HTML ノイズ群の本文判定は **`.md` 版を取得して行う**: `https://learn.chatgpt.com/docs/<page>.md` は取得可能（`hooks` / `build-plugins` / `app-server` 等）。`changelog` は `.md` が無いため HTML から本文抽出する
   - **（2026-12-17 巡回で訂正。重要）「`.md` が 404 だから本文は取れない」と結論する前に、必ず `curl -sIL` でリダイレクト先まで追うこと**。過去2回の巡回は「`developers.openai.com/codex/<page>.md` は 404」「`learn.chatgpt.com/docs/skills.md` も 404」で止まり、**Codex スキル仕様の本文を2回分取りこぼして specs の誤りを放置した**。実際には `https://developers.openai.com/codex/skills.md` は **308 恒久リダイレクトで `https://learn.chatgpt.com/docs/build-skills.md` に到達できる**（ページ名が `skills` → `build-skills` に変わっていた）。**ステータスコード単体を結論の根拠にしない**

```bash
# 404 と断じる前にこれを実行する
curl -sIL "$url" | grep -iE '^(HTTP|location)'
```

   - それでも本文が取れないページだけ、HTML から本文抽出する
   - **「HTML ページだからノイズのみ」と結論してはならない**。2026-12-14 巡回は hooks / build-plugins をノイズ判定したが、翌日 `.md` 版本文を精査したところ **specs 未収載の事実が3点見つかった**（`async` バックグラウンドフック、`additionalContextLimit`、プラグインのビジュアルエディタ）。**ノイズ群は最低でも見出し一覧を specs と突合する**

5. **本文キャッシュ `.patrol-cache/md/` で真の差分を取る（2026-12-16 巡回で導入。最優先の手段）**: 取得した `.md` 本文（および `llms.txt`）を `.patrol-cache/md/<host>_<path>` として毎回保存する。**次回巡回では `diff` で実変更箇所だけを特定できる**ため、「変化ページが多い回に全部精読するか見出しだけで諦めるか」の二択に陥らずに済む。巡回のたびに必ず上書き保存すること（gitignored）。

```bash
# 取得 → 保存の流れ（ファイル名は URL から機械的に導出）
f=$(echo "$url" | sed 's|https://||; s|/|_|g')
curl -sL --max-time 30 "$url" -o "$W/pages/$f"
# specs 反映が済んだら（★ cp ではなく /bin/cp -f を使う）
/bin/cp -f "$W/pages/$f" ".patrol-cache/md/$f"
```

> **`cp` ではなく `/bin/cp -f` を使う（2026-12-17 巡回の事故から）**: ユーザー環境の `cp` は `cp -i` 相当のため、一括上書きが確認プロンプトで停止して**コマンドが120秒タイムアウトしバックグラウンド送りになった**。巡回スクリプトは**シェルのエイリアス・関数の影響を受けない絶対パス＋明示フラグ**で書くこと。

> **取得は並列化する（2026-12-17 巡回の反省）**: 70URL 超を逐次 `curl` すると Phase 1 だけで数分かかる。`xargs -P 8` 等で並列化すること。

**取得スクリプトは一度ファイルに書き出してから `xargs` に渡す**（2026-12-18 巡回の事故から）。`sh -c` の中にクォート結合で `$W` を埋める形は **`xargs: command line cannot be assembled, too long` で 74 件中 3 件しか取得できなかった**。**スキルに載せるコマンドは、その回に実際に通った形で載せること。**

```bash
cat > "$W/fetch.sh" <<'EOF'
#!/bin/sh
W="$1"; url="$2"
f=$(echo "$url" | sed 's|https://||; s|/|_|g')
curl -sL --max-time 40 "$url" -o "$W/pages/$f"
EOF
chmod +x "$W/fetch.sh"
xargs -P 10 -I{} "$W/fetch.sh" "$W" {} < "$W/urls.txt"
```

6. **旧 `.patrol-cache/pages/` は差分の根拠にしない。むしろ削除してよい**（2026-12-17 巡回で確認: 91MB が残っており `md/`〔5MB〕との二重構造で毎回「どちらを見るか」の判断が要る。**使わないと決めたキャッシュは消して `md/` に一本化する**）。理由は、更新が追従しておらず、`url-metadata.json` のハッシュより古い内容が残っている（HTML ページはクライアント側描画のため本文を含まないこともある）。**差分の正は `url-metadata.json` のハッシュ**で、本文の真の差分は上記 `.patrol-cache/md/` との `diff`、それが無いページは「今回取得した `.md` 版 vs specs/ の記述」の突合で行う

7. **巡回中に発見した URL は `url-metadata.json` に追加して次回の巡回対象にする**（2026-12-17 巡回で追加）。リダイレクト追跡や llms.txt の突合で新しい取得経路を見つけても、メタデータに登録しなければ次回に継承されず、同じ発見をやり直すことになる。

8. **未突合ページは `reconciled: false` で持ち越す（2026-12-19 巡回で導入。散文の TODO では2回続けて機能しなかったため、データ構造で担保する）**: 巡回対象を広げた回は、**追加したページの大半を specs と突合しないまま本文キャッシュに保存する**ことになる。このままだと次回それらは `unchanged` と判定されて **Phase 2 の対象から外れ、「一度も読んでいないのに永久に読まれないページ」になる**（2026-12-18 巡回で追加した 28 ページ、2026-12-19 巡回で追加した 74 ページの両方でこれが起きかけた）。

   `url-metadata.json` の各エントリに **`reconciled: true|false`** を持たせ、**Phase 2 の対象は「`status == changed` または `reconciled == false`」**とする。specs との突合を終えたページだけ `reconciled: true` に更新する。TODO の文章に頼らないこと。

```bash
python3 scripts/patrol-triage.py targets   # changed または reconciled == false
```

9. **「changelog 先行」と注記したキーは次回に本文収載を確認する（2026-12-19 巡回で導入）**: 公式ドキュメント本文に未収載のまま changelog だけで告知されるキーが、1リリースで4件まとめて出ることがある（v2.1.352 の `pluginRedirects` / `sandbox.network.allowLocalPorts` / `OTEL_LOG_TOOL_NAMES` / MCP ツールのパラメータ指定ルール）。注記して収載するのは正しいが、**本文が追いついたときに注記を外す仕組みがなく、過去に `onFailure` / `autoCompactWindow` で注記が残り続けた**。**changelog 先行として収載したキーは `kb/update-history.md` の TODO に列挙し、次回 `grep -rl` で本文入りを確認して注記を外すこと。**

10. **新規追加件数は、その回に突合した件数を超えてはならない（2026-12-20 巡回で導入。数値ルール）**: 未突合件数は **2026-12-19 に 89 件、2026-12-20 に 131 件**と2回連続で増えた（それぞれ「74 ページ追加 / 3 件突合」「51 ページ追加 / 36 件突合」）。`reconciled` フラグは**赤字を可視化はするが解消しない**。「次回は消化に充てる」と散文で書くのは前回も試して機能しなかった。

   - **その回に `url-metadata.json` へ追加する新規ページ数 ≤ その回の未突合件数の「正味の減り」**。超える分は次回に回す

   > **計測対象を「立てたフラグの数」にしてはならない（2026-12-24 巡回の反省2）**: 当初この規則は「`reconciled: true` にした件数」で測っていた。2026-12-24 に 29 件へフラグを立てたが、**うち 22 件は既に `true` で、正味の減りは 86 → 79 の7件だった**。**「29 件突合した」と報告すれば規則上は合格してしまう**。2026-12-20 に「`reconciled` フラグは赤字を可視化はするが解消しない」と書いたのと同じ問題が、**今度は計測の仕方の側に出た**。`targets` が前回値との差を出すので、それを見ること。巡回の終わりに `url-metadata.json` の `unreconciled_at_last_patrol` を今回値へ更新する。
   >
   > **未突合は「まだ読んでいないページ」ではなく「誤りを抱えている可能性が高いページの在庫」**として扱う。**3回連続で、積み残しを1枚めくるたびに specs の誤りが出ている**（2026-12-22 サブエージェント3件 / 2026-12-23 `/fast`・`/effort` / 2026-12-24 `--output-schema`）。
   - **未突合が 100 件を超えている回は、新規追加をゼロにして消化に専念する**（索引突合は実施し、未追跡ページの列挙と `excluded` へのトリアージだけ行う）

11. **索引に載るがハーネス設計に効かないページは `excluded` に理由付きで記録する（2026-12-20 巡回で導入）**: 索引突合をすると毎回**未追跡が数百件**列挙される（2026-12-20 時点で 291 件）。このままでは**「まだ見ていない」と「見たうえで不要と判断した」が区別できず、同じトリアージを毎回やり直す**ことになる。

   `url-metadata.json` に **`excluded`**（`groups`: パターン＋`reason` の配列）を持たせ、**未追跡リストから除外して再掲しない**。判断を覆したくなったらリストから外す。セルフホスト / ゲートウェイ構築手順、クラウドプロバイダ個別の接続手順、クライアント UI、ChatGPT 消費者向け機能、Codex Security（別製品）等が対象。

```bash
# 未追跡から excluded を差し引く（判定は必ずこのスクリプト経由で行う）
python3 scripts/patrol-triage.py untracked "$W/index_urls.txt"
```

> **この判定をスキル本文のスニペットとして持たないこと。** 2026-12-20 に貼られた4行の `fnmatch` サンプルは、`https://` 省略とブレース展開という実データの書式を満たしておらず、**1件も除外しないまま1回分の巡回を素通りさせた**。パターン書式を変えたら `selftest` のサンプルも増やす。

> **「excluded 差引後 0 件」は安心材料ではない（2026-12-24 巡回の反省3）**: 2026-12-24 は未追跡 236 件が**差引後 0 件**になった。比率が 100% に振り切れたので規則どおり自分の判定コードを読み、パターン別の吸収内訳を出して over-broad なものがないことを確認した——**今回は初めて「コードは正しかった」という結論**になり、偽陽性にも耐える手順だと確認できた。**ただしそれは規則を覚えていたからで、出力自体は「0」としか言わなかった。** 索引が増えて設計中核ページが既存の広いパターン（`learn.chatgpt.com/docs/enterprise/*` 等）に吸収されても、**出力はまったく同じ見た目になる。** そこで `untracked` は**常にパターン別の吸収内訳を出す**ようにした。**判断を人間の記憶に依存させないこと。**

キャッシュファイル:
```
.patrol-cache/
├── url-metadata.json   ← URL, content_hash, checked_at, status, reconciled, notes, excluded
└── md/                 ← 取得した `.md` 本文（次回の diff 基準。毎回上書き保存する）
```

> 旧 `pages/` ディレクトリは 2026-12-17 巡回で削除した。本文キャッシュは `md/` に一本化する。

### Phase 2: 仕様書更新

**`status == changed` のURL、および `reconciled == false`（まだ一度も specs と突合していない）URL** の内容を読み取り、対応するspecs/ファイルと比較して更新判断する。突合が済んだら `reconciled: true` に更新する。

> **カバレッジ確認は `grep -rl`（ヒットしたファイル名のみ）を使う**。`grep -rc` はファイルごとに `path:0` を並べるため、非ゼロが埋もれて読み違えやすい（2026-12-19 巡回の反省4）。

> **「対応なし」は未検証の主張として毎回検査する（2026-12-20 巡回の最大の反省。必須手順）**: 2026-12-19 に `permissions.deny` → 「Codex に対応なし」の誤りを訂正したが、**2026-12-20 に同じ原因の誤りがさらに3件見つかった**——「Codex にメモリシステムなし」（実際は `[features] memories = true` で動く。6箇所）、「Web 検索は Codex 固有、Claude 側はなし」（実際は `WebSearch` がある）、「プラグインは Claude 固有」（実際は Codex にもマーケットプレイスがある）。
>
> **なぜ索引突合の手順では防げなかったか**: 索引突合は**新しい事実を取りこぼさない**ための手順であって、**既に書いてある誤った断定を見つけ直す**手順ではない。`customization/memories.md` は 2026-12-19 の突合対象に入っていたのに、誰も `mapping/` の「メモリなし」と突き合わせなかった。**ページを巡回対象に入れても、その記述を読み返す動機がなければ訂正されない。**
>
> **「Web 検索は Claude 側になし」に至っては外部情報すら不要だった**——`specs/claude/tools.md` に `WebSearch` が3箇所書いてある。**自分のリポジトリ内で矛盾していたのに照合していなかった。**
>
> **手順**:
>
> 1. **`python3 scripts/patrol-triage.py claims [主題の語...]` で主張を列挙する**（2026-12-22 時点で断定行 102 件）。素の `grep` ではなくこちらを使う理由は下記
>
>    > **訂正は1ファイルで閉じない。訂正の前後に必ず `claims <主題>` を回す（2026-12-22 巡回の最大の反省。必須手順）**: 2026-12-20 に「Web 検索は Claude 側になし」を訂正したと記録したが、**実際に直したのは `mapping/shared-concepts.md` の1行だけで、`mapping/codex-to-claude.md` の同じ主張は2回の巡回を素通りした**。派生して `web_search` の段階数が `claude-to-codex.md`（3段階）と `shared-concepts.md`（4段階）で食い違い、**`specs/codex/configuration.md` 自体も §1.3 と §1.4 で自己矛盾していた**。
>    >
>    > **これは 2026-12-19 の反省（`llms.txt` 突合を `code.claude.com` 名指しで書き、Codex 側に同じ穴を残した）とまったく同じ骨格**で、**今回は外部ソースではなく自分のリポジトリ内の3ファイルで起きた**。主題の表記は3ファイルで揺れる（`[features] web_search = true` / `Web 検索` / `Web検索`）ため、**記憶にも素朴な `grep` にも頼れない**。
>    >
>    > `claims` は**主題セルの完全一致ではなく行全体のキーワード一致**で突き合わせる。**最初は完全一致で実装して 102 行中2件しか挙がらず、自分の抽出コードを疑って書き直した**（比率の異常で自分のコードを疑う手順が、0%/100% 以外の形でも機能した例）。`selftest` には**この回帰ケース「検索」が固定されている** — 仕組みの正しさを、それが防ぐはずだった実際の失敗で固定すること。
>
>    **対になる概念までキーワードに含めること（2026-12-23 巡回の反省2）**: 今回 `claims` が捕まえた2件は **`/fast`**（Codex→Claude 方向で「Claude に Fast モード切替なし」）と **`/effort`**（Claude→Codex 方向で「対応なし」）で、**推論の深さ・速さを調整するという同じ目的の対になる機能が、両方向で「相手にはない」と書かれていた**。前回の反省「訂正は1ファイルで閉じない」の裏返しで、**同じ主題が「対になる別の行」として存在し、片方を見ても他方に辿り着かない**（キーワードが違うため）。`claims fast effort 速度 推論` のように広げて渡す。
>
>    ```bash
>    python3 scripts/patrol-triage.py claims web_search 検索   # 訂正の前に実行する
>    python3 scripts/patrol-triage.py claims                    # 断定行の全件列挙
>    ```
>
>    > **断定形も検査対象に含める（2026-12-21 巡回で拡張）**: 今回見つかった最も明白な誤り——`CODEX_HOME` → **「`~/.claude/` 固定。Claude はホームディレクトリ変更不可」**——は「対応なし」でも「〜固有」でもない**断定形**だったため、前回入れた `grep "対応なし\|固有"` では引っかからなかった。`CLAUDE_CONFIG_DIR` は `specs/claude/configuration.md` の §1.1 / §4.3 に破壊的変更まで含めて厚く書かれており、**自リポジトリ内で真正面から矛盾していた**。残り続けた理由は、その行が**当たり障りのない注記が並ぶ表の中**にあり、裏付けが specs 側の**別の文脈**に書かれていたため突き合わされなかったこと。**「〜は対応なし」と同じ重みで「〜は不可」「〜のみ」を疑うこと。**
> 2. **そのうち、その回に本文を取得したページが扱う領域のものだけ**を突き合わせる（全件を毎回やる必要はない）
> 3. **まず `specs/` 内で裏が取れないかを先に見る**。外部取得より安く、今回の「Web 検索」はこれで足りた

> **中間結果が「まったく変化しない」場合も、同じくコードを疑う（2026-12-21 巡回で拡張）**: この検算手順は 2026-12-21 巡回で**2回発火し、2回とも自分のバグを捕まえた**。①ハッシュ比較で「229 件中 229 件が changed」と出た時点で止まり、メタデータのキー名が `content_hash` ではなく **`content_md5`** だという自分の誤りを発見した（検算せず進めば「全ページ変更あり」として全件精読か見出し比較かの無駄な二択に入っていた）。②`excluded` の差引が「248 → 248」と出た時点で止まり、Phase 0 の反省につながった。**「桁違いに少ない」だけでなく「全件が該当する」「1件も該当しない」も同じ危険信号。** 比率が 0% か 100% に振り切れたら、まず自分の判定コードを読む。

> **抽出件数が想定と桁違いなら、データではなく抽出コードを疑う（2026-12-20 巡回の反省2）**: `config-file/config-reference.md`（157KB）からキーを抽出する際、Markdown テーブル記法（`| \`key\``）を仮定して **7 キーしか取れず**、「specs/codex は概ね収載済み」と誤判定する一歩手前だった。実際は `<ConfigTable options={[{key: "...", ...}]}>` という JSX ブロックで、正しく抽出すると **515 キー**あった。**157KB から 7 キーは明らかにおかしい。** 「ステータスコード単体を結論の根拠にしない」（2026-12-17）と同型で、**中間結果を一度も検算せずに結論へ進まないこと**。

```bash
# 公式ドキュメントのキー表は Markdown テーブルとは限らない。まず構造を見る
grep -nE '^#|<ConfigTable|^\| `' "$f" | head -30
grep -oE 'key: "[^"]+"' "$f" | sed 's/key: "//; s/"//' | sort -u   # ConfigTable 形式
```

**AIエージェントとして柔軟に判断する。スクリプト的な固定処理ではない。**

> **changelog に載らない事実がある（2026-12-15 巡回の知見）**: 公式 changelog には現れず**ドキュメント本文にのみ追記される仕様変更**が存在する。例: `/code-review --include-nits` / `--include-pre-existing`（v2.1.339 で追加されたがリリースノートに記載なし。Opus 5.5 / Fable では nit と pre-existing バグが**既定で非表示**という挙動変更を伴う）。**「changelog に新バージョンがない＝specs 更新不要」と結論しないこと**。変更が検出されたドキュメントは必ず本文を specs と突合する。

> **llms.txt に載っているが specs 未収載のページを拾う**: 新バージョンがない回は、`llms.txt` の掲載ページと specs/ のカバレッジを突合して積み残しを消化する好機。`kb/update-history.md` の「次回以降の TODO」も毎回確認すること。

> **変化ページが多い回（大型リリース回）の進め方（2026-12-16 巡回の知見）**: v2.1.347 のような大型リリースの直後は、`.md` ページが 20 件以上まとめて変化する。
>
> 1. **第一手段は `.patrol-cache/md/` との `diff`**。実変更の行だけを見れば済むので、件数が多くても精読量は小さい
> 2. **本文 diff が取れない場合**（キャッシュ未保存・新規ページ）は、**破壊的変更 > 既定挙動の変更 > 新機能 > 文言の整理**の順に追う。changelog の `Changed (breaking)` と `Changed` を先に読み、そこで名前が挙がったページから当たると効率がよい
> 3. **「見出しに新設セクションがない」は深掘り見送りの根拠にならない**。2026-12-16 巡回は7ページ（`workflows` / `agent-teams` / `sandboxing` / `plugins` / `model-config` / `tools-reference` / `code-mode`）を見出し比較だけで見送った。見出し突合は**ノイズ群に対する最低ライン**であって、**実変更が確定しているページには不十分**である。見送る場合は必ず TODO に残し、次回 diff で最優先に確認する

> **積み残し TODO は「収載する」か「価値がないという判断を specs に書いて閉じる」かで決着させる（2026-12-17 巡回で確立）**: `app-server.md`（約132KB）は3回連続で TODO に積まれ、積むだけでは消化されないことが実証された。4回目の今回は**精査したうえで「クライアント実装者向け RPC リファレンスでハーネス設計には効かない」という判断と、収載価値のある4事実だけを specs に書き、以後再掲しないと明記**して閉じた。**TODO を次回に送るのは「まだ読んでいない」場合だけ**にし、読んだなら結論（収載 or 不要の理由）を必ず specs かここに残すこと。読まずに3回送ったら、次回は他を後回しにしてでも着手する。

> **「機能の削除」は diff の `-` 側に現れる（2026-12-18 巡回の反省）**: `SendFeedback`（Claude 起草フィードバック）は **2026-12-07 に削除**されていたのに、**11 日間 specs に機能解説として1節まるごと残っていた**。削除は changelog の `Removed` に出ないことがあり、ドキュメント本文では **「表の行が WARNING ブロックに置き換わる」「節の本文が丸ごと消えて1段落になる」**形で現れる。diff を読むとき `+` 側（追加）に目が行きがちで、`-` 側の大量削除を「文言整理」と見做してしまった。**diff の `-` 側に 10 行以上の塊があったら、文言整理ではなく機能削除を疑い、specs の該当節を探して廃止注記に差し替えること。** 設定キーや環境変数が1つ消えただけでも、それを managed settings や `env` に書いているハーネスは無効キーを抱える。

> **specs にバージョン注記付きで書いた事実は反転し得る（2026-12-16 巡回の知見）**: `InstructionsLoaded` は「Project instructions 設定経由の AGENTS.md 直接読み込みでは発火しない（v2.1.277+）」と specs に書いてあったが、**v2.1.346 で発火するよう変更**されていた。バージョン注記があると「確認済みの確定事実」に見えてしまい、再確認の対象から外れやすい。**変更が検出されたページでは、specs の既存記述が今も正しいかを逆向きに検証する**こと。

判断基準:
- 新機能の追加 → specs/の該当セクションに追記
- 既存機能の変更 → specs/の該当部分を修正
- 非推奨化 → specs/に「非推奨」を明記
- マイナーバグ修正のみ → specs/更新不要

更新対象の対応関係（目安。公式サイトリニューアルで変わる場合はエージェントが柔軟に追随）:

| 公式ドキュメント | specs/ファイル |
|----------------|--------------|
| Claude Code settings | specs/claude/configuration.md |
| Claude Code skills | specs/claude/skills-and-commands.md |
| Claude Code hooks | specs/claude/hooks.md |
| Claude Code MCP | specs/claude/mcp.md |
| Claude Code agent-teams | specs/claude/agent-teams.md |
| Claude Code best-practices | specs/claude/best-practices.md |
| Claude Code changelog | specs/claude/changelog.md |
| Codex config | specs/codex/configuration.md |
| Codex commands | specs/codex/commands.md |
| Codex changelog | specs/codex/changelog.md |

### Phase 3: 変更一覧（changelog）更新

各プラットフォームのバージョン変更履歴を更新する。

- `specs/claude/changelog.md` — Claude Codeのバージョン別変更一覧
- `specs/codex/changelog.md` — Codex CLIのバージョン別変更一覧

変更一覧の方針:
- 新機能・重要な変更・非推奨化を記載
- マイナーなバグ修正は省略
- 各バージョンの日付を記載
- 分かりやすい日本語で簡潔に

changelog元データの取得先（公式サイトリニューアルで変わっても追随）:
- Claude Code: `https://code.claude.com/docs/en/changelog` または GitHub CHANGELOG.md
- Codex: `https://developers.openai.com/codex/changelog`

### Phase 3.5: スキルエコシステム巡回

kb/skills/ のスキルエコシステム情報を巡回・更新する。

**スキップ判定**: `kb/skills/_index.md` の `last_patrol` が7日以内ならPhase 3.5全体をスキップする。

**巡回対象**:

| サイト | URL | 確認内容 |
|--------|-----|---------|
| anthropics/skills | https://github.com/anthropics/skills | 新スキル追加、Stars変動 |
| openai/skills | https://github.com/openai/skills | 新スキル追加、カテゴリ変更 |
| claude.com/plugins | https://claude.com/plugins | 新プラグイン、カテゴリ変更 |
| Codex Skills Docs | https://developers.openai.com/codex/skills | 仕様変更 |
| skills.sh | https://skills.sh/ | トレンドスキル上位10件 |
| agentskills.io | https://agentskills.io/ | 仕様バージョン変更 |

**更新判断**:
- 新しい有力スキルが登場 → `kb/skills/recommended.md` に追加検討（昇格ルーブリックで評価）
- 既存推薦スキルが非推奨・放棄 → Tier降格 or 削除
- Agent Skills仕様変更 → `kb/skills/sources.md` 更新
- トレンドの変化 → `kb/skills/_index.md` の最終巡回日更新

**段階的開示**: 全スキル一覧は不要。推薦に値するものだけ `recommended.md` に記録。詳細は必要時に公式サイトにWebFetchでアクセス。

**分野バランス**: `recommended.md` の分野カバレッジテーブルを確認し、特定分野に偏りすぎないよう注意する。カバーされていない分野で有力スキルがあれば優先的に検討。

### Phase 4: kb/update-history.md記録

巡回結果をkb/update-history.mdに記録:
- 日付
- 巡回で検出した変更の概要
- 更新したファイル一覧

### Phase 5: PR作成

specs/やkb/に変更がある場合のみ実行。変更なしなら何もしない。

1. featureブランチ作成: `patrol/docs-YYYYMMDD`
2. 変更をcommit
3. push
4. PR作成
5. `--auto-merge=true`（デフォルト）なら自動マージ

## 注意事項

- 公式サイトのURL構造が変わっても、llms.txtやchangelogページを起点に柔軟に追随する
- スクリプトによる固定処理ではなく、AIエージェントとして内容を理解して判断する
- キャッシュ（`.patrol-cache/`）はgitignored。ローカルのみ
- mapping/に影響がある変更（新機能のClaude/Codex互換性等）はmapping/も更新する
- プライベートプロジェクト名を公開情報に混入させない
