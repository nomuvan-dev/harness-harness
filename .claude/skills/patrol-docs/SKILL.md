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

### Phase 1: 変更検出

キャッシュ（`.patrol-cache/url-metadata.json`、gitignored）を活用し、変更があったURLのみを特定する。

1. **巡回起点の取得**: 以下からURLを柔軟に収集
   - Claude Code: `https://code.claude.com/docs/llms.txt` からドキュメント一覧を取得
   - Codex: `https://developers.openai.com/codex/changelog` を起点に関連ページを辿る
   - 前回のキャッシュに記録されたURLも対象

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

```bash
# 並列取得の例
cat "$W/urls.txt" | xargs -P 8 -I{} sh -c 'f=$(echo "{}" | sed "s|https://||; s|/|_|g"); curl -sL --max-time 30 "{}" -o "'"$W"'/pages/$f"'
```

6. **旧 `.patrol-cache/pages/` は差分の根拠にしない。むしろ削除してよい**（2026-12-17 巡回で確認: 91MB が残っており `md/`〔5MB〕との二重構造で毎回「どちらを見るか」の判断が要る。**使わないと決めたキャッシュは消して `md/` に一本化する**）。理由は、更新が追従しておらず、`url-metadata.json` のハッシュより古い内容が残っている（HTML ページはクライアント側描画のため本文を含まないこともある）。**差分の正は `url-metadata.json` のハッシュ**で、本文の真の差分は上記 `.patrol-cache/md/` との `diff`、それが無いページは「今回取得した `.md` 版 vs specs/ の記述」の突合で行う

7. **巡回中に発見した URL は `url-metadata.json` に追加して次回の巡回対象にする**（2026-12-17 巡回で追加）。リダイレクト追跡や llms.txt の突合で新しい取得経路を見つけても、メタデータに登録しなければ次回に継承されず、同じ発見をやり直すことになる。

キャッシュファイル:
```
.patrol-cache/
├── url-metadata.json   ← URL, content_hash, checked_at, status, notes
└── md/                 ← 取得した `.md` 本文（次回の diff 基準。毎回上書き保存する）
```

> 旧 `pages/` ディレクトリは 2026-12-17 巡回で削除した。本文キャッシュは `md/` に一本化する。

### Phase 2: 仕様書更新

変更が検出されたURLの内容を読み取り、対応するspecs/ファイルと比較して更新判断する。

**AIエージェントとして柔軟に判断する。スクリプト的な固定処理ではない。**

> **changelog に載らない事実がある（2026-12-15 巡回の知見）**: 公式 changelog には現れず**ドキュメント本文にのみ追記される仕様変更**が存在する。例: `/code-review --include-nits` / `--include-pre-existing`（v2.1.339 で追加されたがリリースノートに記載なし。Opus 5.5 / Fable では nit と pre-existing バグが**既定で非表示**という挙動変更を伴う）。**「changelog に新バージョンがない＝specs 更新不要」と結論しないこと**。変更が検出されたドキュメントは必ず本文を specs と突合する。

> **llms.txt に載っているが specs 未収載のページを拾う**: 新バージョンがない回は、`llms.txt` の掲載ページと specs/ のカバレッジを突合して積み残しを消化する好機。`kb/update-history.md` の「次回以降の TODO」も毎回確認すること。

> **変化ページが多い回（大型リリース回）の進め方（2026-12-16 巡回の知見）**: v2.1.347 のような大型リリースの直後は、`.md` ページが 20 件以上まとめて変化する。
>
> 1. **第一手段は `.patrol-cache/md/` との `diff`**。実変更の行だけを見れば済むので、件数が多くても精読量は小さい
> 2. **本文 diff が取れない場合**（キャッシュ未保存・新規ページ）は、**破壊的変更 > 既定挙動の変更 > 新機能 > 文言の整理**の順に追う。changelog の `Changed (breaking)` と `Changed` を先に読み、そこで名前が挙がったページから当たると効率がよい
> 3. **「見出しに新設セクションがない」は深掘り見送りの根拠にならない**。2026-12-16 巡回は7ページ（`workflows` / `agent-teams` / `sandboxing` / `plugins` / `model-config` / `tools-reference` / `code-mode`）を見出し比較だけで見送った。見出し突合は**ノイズ群に対する最低ライン**であって、**実変更が確定しているページには不十分**である。見送る場合は必ず TODO に残し、次回 diff で最優先に確認する

> **積み残し TODO は「収載する」か「価値がないという判断を specs に書いて閉じる」かで決着させる（2026-12-17 巡回で確立）**: `app-server.md`（約132KB）は3回連続で TODO に積まれ、積むだけでは消化されないことが実証された。4回目の今回は**精査したうえで「クライアント実装者向け RPC リファレンスでハーネス設計には効かない」という判断と、収載価値のある4事実だけを specs に書き、以後再掲しないと明記**して閉じた。**TODO を次回に送るのは「まだ読んでいない」場合だけ**にし、読んだなら結論（収載 or 不要の理由）を必ず specs かここに残すこと。読まずに3回送ったら、次回は他を後回しにしてでも着手する。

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
