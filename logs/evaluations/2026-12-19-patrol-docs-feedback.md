# 2026-12-19 巡回の自己評価

対象: `/patrol-docs`（Claude Code v2.1.352 / Codex CLI 0.179.0 の反映、PR #207）

## 良かった点

- **前回追記した `llms.txt` 突合手順が初回から機能した**。`comm -23` で Claude 側の未追跡 152 件を機械的に列挙でき、そこからハーネス設計に効く 42 件を選んで追加した。前回のように「TODO に書いてあるから思い出す」経路に頼らずに済んだ
- **前回書き直した並列取得スクリプト（ファイルに書き出して `xargs -I{}` で渡す形）が 144 件の取得でそのまま通った**。スキルに載せたコマンドが実際に動く形になっていた
- **本文キャッシュ `.patrol-cache/md/` が4回連続で機能した**。「変更あり」35 件のうち HTML ノイズを除いた実変更は 19 ページで、diff はほとんどが1〜4ハンクに収まった。`changelog.md` の `20a21,148` だけが大きく、そこだけ精読すれば済んだ
- **積み残し TODO の決着方式が3回目も機能した**。`SKILL.json` vs `agents/openai.yaml`（3回積み残し）と「app-server README 待ち」の2件を、いずれも**結論を specs に書いて閉じた**
- **既存記述の逆向き検証が訂正を生んだ**。MCP スキルの ZDR / CMEK 可否条件は整理が変わっており、旧 specs の記述は誤りになっていた。`mapping/` の「`permissions.deny` は Codex に対応なし」も同様

## 最大の反省: `llms.txt` 突合を Claude 側にしか適用していなかった

前回の反省を受けてスキルに書いた突合手順は、**`code.claude.com/docs/llms.txt` を名指しした bash スニペット**だった。そのため**Codex 側には同じ穴がそのまま残っていた**: 追跡 URL は changelog / `hooks.md` / `build-plugins.md` / `app-server.md` / `build-skills.md` の5本だけで、`learn.chatgpt.com/llms.txt` が列挙する 210 ページのうち **`config-file/config-reference.md`（157KB）/ `agent-configuration/rules.md` / `permissions.md` / `permission-modes.md` / `sandboxing.md` / `reference/commands.md` といった中核ページが丸ごと未追跡**だった。

結果として、**Codex 側の権限ルール機構（`.rules` / `prefix_rule()`）という、ハーネス設計の中心に来る仕様が specs に存在しなかった**。`specs/codex/configuration.md` に `rules` の言及は `granular.rules` の1行だけで、`mapping/` に至っては「`permissions.deny` は Codex に対応なし。AGENTS.md に『`rm` を使うな』と書け」という**明確に誤った変換ルール**を載せていた。これは harness-harness の中核成果物（mapping/）の品質に直結する誤りである。

今回これに気づいたのは、`specs/codex/` に対して `grep -ric rules` を走らせて件数が1だったのを不審に思ったからで、**手順ではなく偶然**だった。前回の反省が「Claude 側の llms.txt を突合する」という**具体に寄りすぎた形で固定された**のが原因である。

→ スキルの Phase 1 を **「巡回対象の全ドキュメントソースについて、その索引（`llms.txt` 等）と `url-metadata.json` を突合する」** という一般形に書き換え、Claude 側・Codex 側の両方のコマンドを並べた。**今後ドキュメントソースが増えたときも同じ穴を作らないよう、「索引を持つソースを列挙する表」をスキルに置く**。

## 反省2: 未突合のページを本文キャッシュに保存すると、次回「unchanged」で素通りする

今回追加した 74 ページ（Claude 42＋Codex 32）のうち、**specs と突合したのは3件だけ**で、残りはハッシュと本文を `.patrol-cache/md/` に保存しただけである。このまま次回を迎えると、これらは **`unchanged` と判定されて Phase 2 の対象から外れる** — つまり「一度も読んでいないのに、永久に読まれないページ」になる。

前回も同じ構造が起きていた（前回追加の 28 ページのうち精読は5件で、TODO に「次回カバレッジ突合する」と書いたが、今回それを消化できていない）。**散文の TODO は2回続けて機能しなかった**。

→ スキルに **`url-metadata.json` の各エントリへ `reconciled: true|false` を持たせ、Phase 2 の対象を「`changed` または `reconciled: false`」とする**手順を追加した。これで未突合ページはハッシュが動かなくても毎回 Phase 2 に上がってくる。TODO の文章ではなくデータ構造で担保する。

## 反省3: 「changelog 先行」が4件まとめて出た回の扱い

v2.1.352 で告知された `pluginRedirects` / `sandbox.network.allowLocalPorts` / `OTEL_LOG_TOOL_NAMES` / MCP ツールのパラメータ指定ルールは、**いずれも settings-reference / permissions / env-vars のどこにも載っていなかった**（`grep -rl` で changelog だけがヒットした）。

これ自体は正しく「changelog 先行」と注記して収載できたが、**次回ドキュメント本文が追いついたときに注記を外す仕組みがない**。過去にも `onFailure` や `autoCompactWindow` で「changelog 先行」と書いたまま収載済みになったケースがある。

→ スキルに **「changelog 先行と注記したキーは `kb/update-history.md` の TODO に『本文収載の確認』として列挙し、次回 `grep` で本文入りを確認して注記を外す」** を追加した。

## 反省4: `grep -c` を複数ファイルに対して使って読み違えかけた

specs のカバレッジ確認で `grep -rc -- "$k" specs/codex/*.md` を使ったが、これはファイルごとに `path:count` を返すため、`0` のファイルが並ぶ中に非ゼロが混じる形になり一見して判断しづらかった。カバレッジ確認は **`grep -rl`（ヒットしたファイル名だけ）** の方が読みやすい。実害はなかったが、Claude 側の確認では `grep -rl` を使っていたので揃っていなかった。

## 次回に引き継ぐ最優先事項

**今回追加した 71 ページの specs 突合**。特に `config-file/config-reference.md`（157KB、Codex 設定の一次情報）と `developer-commands.md`（64KB）は、`specs/codex/configuration.md` / `commands.md` が**一次情報と一度も照合されていない**状態なので、専用の回を設ける価値がある。`reconciled: false` フラグで自動的に Phase 2 へ上がるようにしたので、次回は忘れようがないはず。
