# 自己評価: 2026-12-15 公式ドキュメント巡回（patrol-docs）

## 対象

- スキル: `patrol-docs`
- 成果: PR #199（specs/claude 2ファイル、specs/codex 2ファイル、mapping 1ファイル、kb/update-history.md）
- 前提: 前回巡回（2026-12-14）の翌日。両プラットフォームとも新バージョンなし

## うまくいった点

1. **「新バージョンなし」の回でも成果を出せた**。Claude Code v2.1.346 / Codex 0.177.4 から動きがなく、changelog 更新は不要だったが、ドキュメント本文の突合で**specs 未収載の事実を5点**反映できた。巡回の価値がバージョン更新の有無に依存しないことを実証した。
2. **ハッシュ差分の偽陽性を正しく切り分けた**。変化 16 件のうち 12 件が HTML のビルドIDノイズであることを特定し、`.md` 版本文での突合に切り替えた。
3. **積み残し TODO を消化した**。`/eval-builder` は 2026-11-19 / 2026-12-13 の2回 TODO として記録されながら未着手だった。新バージョンがない回を消化に充てる判断は正しかった。
4. **mapping の整合まで確認した**。Codex の `async` / `additionalContextLimit` が Claude 側に相当なしである含意を `mapping/codex-to-claude.md` に反映した。

## 反省点・学び

1. **前回巡回の判定ミスを翌日に発見した（最大の学び）**。2026-12-14 巡回は hooks / build-plugins を「ビルドID・ナビノイズのみで実質変更なし」と判定したが、`.md` 版本文を読むと **specs 未収載の事実が3点**あった。**ハッシュが動く理由をノイズと特定することと、本文に未反映事実がないことは別問題**である。ハッシュ差分は「見るべきページの絞り込み」には使えるが、「見なくてよいページの確定」には使えない。
2. **`.patrol-cache/pages/` を差分根拠にしようとして時間を浪費した**。pages/ の内容は `url-metadata.json` のハッシュに追従しておらず、`code-review-local.md` の cache は v2.1.333 以前の内容だった。危うく「新しい仕様が削除された」と誤読するところだった（frontmatter の有無から stale と気づいた）。**キャッシュの一貫性を前提にしない**こと。
3. **changelog 非掲載の仕様変更という盲点**。`--include-nits` は v2.1.339 で追加されながらリリースノートに記載がなかった。しかも**既定の挙動変更（nit / pre-existing の非表示）を伴う**ため、ハーネス運用上は「レビューが静かになった」原因として真っ先に疑うべき種類の変更だった。changelog 追従だけでは取りこぼす。
4. **app-server.md（約 130KB）を精査せず次回送りにした**。hooks / build-plugins を優先した判断自体は妥当だが、`Skills` / `Apps (connectors)` / `Approvals` セクションに未収載事実がある可能性は残る。TODO に明記した。

## スキルへの反映（実施済み）

`.claude/skills/patrol-docs/SKILL.md` を更新:

- Phase 1 に **手順4「ハッシュ差分の解釈」** を新設 — `.md` を返すページはハッシュ安定／HTML ページはノイズで毎回動く、という分類を明記。ノイズ群の `.md` 版取得先（`learn.chatgpt.com/docs/<page>.md` は可、`developers.openai.com/codex/<page>.md` は 404）も記載。**「HTML だからノイズのみ」と結論してはならない**と 2026-12-14 の実例付きで警告
- Phase 1 に **手順5「`.patrol-cache/pages/` は差分の根拠にしない」** を新設
- Phase 2 冒頭に **「changelog に載らない事実がある」** と **「llms.txt と specs のカバレッジ突合で積み残しを消化する」** を追記

## 次回への申し送り

1. `approvals-*` / `pr-steward-*` / `ship-command*` の specs 収載判断（3回目の持ち越し。**次に新バージョンがない回が来たら必ず着手する**）
2. `learn.chatgpt.com/docs/app-server.md` の本文精査
3. Phase 3.5 は `kb/skills/_index.md` の `last_patrol` が 2026-12-13 のため、**2026-12-20 以降の巡回で実施対象**になる
