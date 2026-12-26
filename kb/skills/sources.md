---
title: スキルエコシステム参照先
last_checked: "2026-12-20"
---

# スキルエコシステム参照先

巡回対象の公式・コミュニティサイト。信頼度と役割を整理。

## Anthropic公式

| サイト | URL | 役割 | 巡回優先度 |
|--------|-----|------|----------|
| claude.com/plugins | https://claude.com/plugins | 公式プラグインディレクトリ。72+件、24カテゴリ | 高 |
| anthropics/skills (GitHub) | https://github.com/anthropics/skills | 公式スキル実装例。source-available（**209.8K stars、最終更新 2026-12-17**。2026-12-20 確認） | 高 |
| anthropics/claude-plugins-official (GitHub) | https://github.com/anthropics/claude-plugins-official | 高品質プラグインディレクトリ | 中 |
| Claude Code Skills Docs | https://code.claude.com/docs/en/skills | スキル仕様・ベストプラクティス | 高 |

## OpenAI公式

| サイト | URL | 役割 | 巡回優先度 |
|--------|-----|------|----------|
| Codex Skills Docs | https://developers.openai.com/codex/skills | Skills = authoring format の仕様。**learn.chatgpt.com/docs/build-skills へ308恒久リダイレクト（2026-11-03 再確認）**。仕様変更なし: 必須は frontmatter の name/description、任意メタデータは `agents/openai.yaml`（UI 表示・`allow_implicit_invocation`・MCP ツール依存宣言）。agentskills.io 標準の上に構築と明記 | 高 |
| Codex Plugins Docs | https://developers.openai.com/codex/plugins | Plugins = installable distribution unit。作成手順の実体は learn.chatgpt.com/docs/build-plugins | 高 |
| openai/plugins (GitHub) | https://github.com/openai/plugins | **2026-10-06 に archive 解除（復活）を確認**。7,309 stars、最終更新 2026-09-28。Codex プラグイン実例の現役キュレーションカタログ（`plugins/<name>/` + `.codex-plugin/plugin.json`、figma / notion / build-ios-apps / build-macos-apps / build-web-apps / expo / netlify / remotion / google-slides）。マーケットプレイスは `.agents/plugins/marketplace.json`（API キーログイン用は `api_marketplace.json`） | 高（復活） |
| openai/skills (GitHub) | https://github.com/openai/skills | **deprecated 継続**（28,468 stars、2026-11-03 確認。デフォルトブランチにコミット増なし）。README が 2026-09-08 更新で後継として「復活した openai/plugins」＋ build-plugins ガイドを案内。`$skill-installer` の手順記載は維持 | 低（凍結） |
| openai/codex-plugin-cc (GitHub) | https://github.com/openai/codex-plugin-cc | **Claude Code から Codex を使う公式プラグイン**（**36.0K stars、ただし `pushed_at` は 2026-07-08 で約5ヶ月更新なし**。2026-12-20 確認。スター数は伸びているがコード更新は止まっており、**参照先としては「公式が案内している移行先」以上の意味を持たせない**のが安全）。2026-08-24 の公式 changelog が `codex mcp-server` 非推奨の移行先として案内。OpenAI が GitHub 上で現役維持している数少ないカタログ | 高 |
| Codex app server Docs | https://learn.chatgpt.com/docs/app-server | `codex app-server`（JSON-RPC 2.0）の一次情報。`codex mcp-server` の後継 | 中 |

## オープン標準

| サイト | URL | 役割 | 巡回優先度 |
|--------|-----|------|----------|
| agentskills.io | https://agentskills.io/ | Agent Skills仕様。**46プラットフォーム採用**（2026-10-06 実カウント。以降 clients ページは `.md` 版でもJSレンダリングのため実カウント不能で据え置き。2026-12-20 再確認）。SKILL.mdフォーマット、3段階の段階的開示（Discovery / Activation / Execution）。**仕様バージョンは 1.0 のまま（2026-12-27 再確認。`specification.md` 本文に版数の明示なし）**。frontmatter は必須が `name`（最大64文字・小文字英数とハイフン・先頭末尾ハイフン不可）/ `description`（最大1024文字）、任意が `license` / `compatibility`（最大500文字）/ `metadata` / `allowed-tools`（**Experimental 表記**）。**2026-12-27 巡回で `name` の制約2点を追補**（`specification.md` 本文より）: **①ディレクトリ名と一致必須**（`SKILL.md` の親ディレクトリ名と `name` が一致していなければならない）、**②連続ハイフン不可**（`pdf--processing` は不正）。**ハーネス生成時の要点**: スキルを別名にリネームするときは**フォルダ名と frontmatter の `name` を必ず同時に変える**こと。`metadata` は**文字列キー→文字列値のマップに限る**（任意構造ではない）。**2026-12-20 巡回で取得経路が改善**: `https://agentskills.io/llms.txt`（11ページの索引）と各ページの `.md` 版が公開され、さらに **`https://agentskills.io/.well-known/search?q={query}`（Cloudflare AI Search）でサイト横断検索を Markdown で返す**ようになった。クロールせず検索で済ませられる。公式 Discord も開設された | 中 |

## コミュニティ

| サイト | URL | 役割 | 巡回優先度 |
|--------|-----|------|----------|
| skills.sh | https://skills.sh/ | コミュニティディレクトリ。90K+スキル登録。リーダーボード | 中 |
| awesome-claude-skills | https://github.com/travisvn/awesome-claude-skills | キュレーション済みリスト | 低 |

## 重要な区別

- **skills.shはAnthropicの公式サイトではない**。コミュニティ運営のディレクトリとして扱う
- **agentskills.ioはディレクトリではなく仕様サイト**。スキル一覧はここにはない
- **OpenAI側: Skills = authoring format、Plugins = distribution unit**。ChatGPT と Codex は単一の共通プラグインディレクトリを共有する
- **openai/plugins は 2026-09-28 頃に archive 解除されて復活した**（2026-10-06 確認）。openai/skills は deprecated のままだが README が openai/plugins を現役後継として案内。**作成手順の一次情報は引き続き learn.chatgpt.com/docs/build-skills・build-plugins と `@plugin-creator`（Codex では `$plugin-creator`）**だが、**実例参照は openai/plugins を使ってよい**（「GitHub リポジトリを参照先に書かない」ルールは失効）
  - **openai/codex-plugin-cc** は Claude Code 向けの実プラグインで、2026-08-24 の公式 changelog が `codex mcp-server` の正式な移行先として案内しているため引き続き参照先として有効
- **Agent Skills標準（SKILL.md）は46プラットフォームで共通**。Claude/Codex間でスキルファイル自体は変換不要
