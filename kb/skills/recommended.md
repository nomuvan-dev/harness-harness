---
title: 推薦スキル一覧
last_checked: "2026-12-13"
tier_a_count: 12
tier_b_count: 13
policy: 特定分野に偏らず、多様な分野からバランスよく推薦する
---

# 推薦スキル一覧

harness-harness各機能で活用可能なスキル。分野の偏りを避け、多様なプロジェクト種別に対応できるよう選定。段階的開示: この一覧で概要把握→詳細は公式サイト参照。

## Tier A: 管理対象（積極活用）

| スキル名 | 分野 | 出典 | 活用先 | 概要 |
|----------|------|------|--------|------|
| **skill-creator** | メタ/全般 | anthropics/skills | create-harness, 全般 | スキル作成・改善・評価の起点 |
| **systematic-debugging** | デバッグ | obra/superpowers | diagnose-harness | 仮説→証拠→根本原因の体系的デバッグ |
| **test-driven-development** | テスト | コミュニティ上位 | create-harness, diagnose-harness | Red-Green-Refactorサイクルの強制 |
| **frontend-design** | UI/UX | anthropics/skills (claude.com/plugins 1.134M installs、首位 / skills.sh 956.4K で 7 位) | create-harness | 50+視覚スタイル、本番品質UI生成。**2026-09-03 改訂（#1713）で「汎用的なデザイン既定値に流れない」方向へ強化**——UI 系ハーネスに組み込む際は改訂後版を取得すること |
| **security-scan** | セキュリティ | コミュニティ | diagnose-harness | OWASP Top10ベースの脆弱性スキャン |
| **pdf/pptx/xlsx/docx** | ドキュメント | anthropics/skills (公式) | 全般 | Office系ドキュメント生成・解析 |
| **dispatching-parallel-agents** | エージェント協調 | obra/superpowers | research-kb, create-harness | 並列調査・クロスレビューの設計パターン |
| **using-git-worktrees** | Git運用 | obra/superpowers | 全般 | worktree日常運用のベストプラクティス |
| **postgres-best-practices** | データベース | コミュニティ | create-harness | インデックス、クエリ最適化、接続プール |
| **find-skills** | ディスカバリー | vercel-labs (**4.8M** installs、skills.sh トップ継続。2026-12-13 確認) | create-harness, patrol-docs | スキル検索・発見ユーティリティ |
| **agent-browser** | ブラウザ自動化 | vercel-labs/agent-browser (**2.0M** installs、skills.sh **2 位に浮上**。2026-12-13 確認) | create-harness, diagnose-harness | エージェントからのブラウザ操作 CLI（開く・クリック・入力・スクリーンショット）。**2026-11-03 に Tier A 昇格**: ルーブリック = 関連性 2 + 互換性 3 + 採用シグナル 2 + 鮮度 2 + リスク -1（ブラウザ操作・外部 CLI 依存）= **8 点**。3 巡回連続で installs 伸長・上位維持を確認。E2E 検証・Web 操作を伴うプロジェクトのハーネスに推薦 |
| **codex-plugin-cc** | エージェント間連携 | [openai/codex-plugin-cc](https://github.com/openai/codex-plugin-cc)（OpenAI 公式、**35.9K stars**。2026-12-13 確認。**最終 push は 2026-07-08 のままで約 5 ヶ月更新なし** — 推薦時はこの点を伝えること） | 全般（Claude⇔Codex クロスレビュー） | Claude Code から Codex を呼ぶ公式プラグイン。`/codex:review`・`/codex:adversarial-review`・`/codex:rescue`・`/codex:transfer`・`/codex:status`・`/codex:result`・`/codex:cancel` と `codex:codex-rescue` サブエージェント。2026-08-24 の Codex 公式 changelog が `codex mcp-server` 非推奨の移行先として明示 |

## Tier B: ウォッチリスト（条件付き推薦）

| スキル名 | 分野 | 出典 | 概要 | 条件 |
|----------|------|------|------|------|
| **docker-optimize** | DevOps/インフラ | コミュニティ | Dockerfile最適化（サイズ、キャッシュ、セキュリティ） | コンテナ利用プロジェクト |
| **data-pipeline** | データ分析 | コミュニティ | ETL/ELTアーキテクチャ、ソースコネクタ | データ処理プロジェクト |
| **Context7** | ドキュメント追従 | claude.com/plugins上位 | 公式ドキュメント最新版追従 | ドキュメント追従重要なプロジェクト |
| **landing-page-guide** | マーケティング | コミュニティ | 高CVランディングページ、CRO原則 | Webマーケティング系 |
| **deploy-checklist** | DevOps | コミュニティ | デプロイ前検証（環境変数、ロールバック計画） | 本番デプロイがあるプロジェクト |
| **brainstorming** | 企画/設計 | コミュニティ上位 | 構造化アイデーション、制約・エッジケース洗い出し | 設計フェーズ重視 |
| **discernment-nudge** | 回答品質/検証 | anthropics/skills（2026-08-17 追加） | 実行可能な回答・ドラフト・見積り・分析の直後に、根拠確認/前提の吟味/欠落文脈を突く短いフォローアップ質問を2〜3個付ける（会話あたり1回まで） | 診断・提案系ハーネス（diagnose-harness 等）でユーザーが結果を鵜呑みにするリスクを下げたい場合。**2026-09-08 巡回で採用シグナルを実測: 4.0K installs（anthropics/skills 内で最下位級。frontend-design 863.4K・skill-creator 374.8K と 2 桁違い）**。ルーブリックの「採用・評判シグナル」は 0 点相当で合計 5 点となり、**Tier A 昇格は見送り・Tier B 据え置き**とする。内容自体は診断系ハーネスと相性が良いため削除はせず、次回以降も installs を追跡する |
| **microsoft/azure-skills** | クラウド基盤 | microsoft/azure-skills（skills.sh、表示分 17 スキル合計 **7.6M** installs。2026-10-06 に増勢へ回復） | Azure 各サービス（Foundry / messaging ほか）のベストプラクティスをスキル化したベンダー公式クラスタ | **2026-09-01 巡回で新規追跡、2026-09-08 に合計 installs 微減を確認**。分野カバレッジで空白だった「クラウド基盤」を埋める候補。ベンダー固有色が強く harness-harness 本体への寄与は限定的なため、Azure を使うプロジェクトのハーネス作成時にのみ提案する。個別スキルの精査は未実施 |
| **academy-guide** | 教育/オンボーディング | anthropics/skills（2026-08-17 追加、2026-08-18 に `claude-academy-guide` からリネーム。**3.7K installs**） | Claude 製品の使い方を尋ねられた際に Claude Academy（academy.claude.com）の該当コース/チュートリアルを推薦 | Claude 製品の社内展開・教育コンテンツを扱うプロジェクト。ハーネス構築そのものへの寄与は小さいため Tier B 据え置き |
| **design-mobile-apps** | UI/UX（モバイル） | designed-by-ai/skills（skills.sh **2.0M** installs で **3 位に急伸**。2026-11-10 初観測→2026-11-17→2026-12-13 と 3 巡回連続で確認） | モバイルアプリの UI/UX 設計をガイドするデザインスキル（frontend-design の Web 中心に対しモバイル特化） | **2026-11-17 巡回で新規追跡（Tier B）**。ルーブリック: 関連性 1（harness-harness 本体への寄与は小、モバイル系プロジェクトのハーネス作成時に提案）+ 互換性 3 + 採用シグナル 2（2 巡回連続トップ 10）+ 鮮度 2 + リスク 0 = **8 点だが観測 2 回のみのため Tier B 開始**。モバイルアプリ系プロジェクトでのみ提案。内容の精査は未実施のため、提案前に SKILL.md を確認すること。**2026-12-13 巡回: installs 1.5M→2.0M、順位 7 位→3 位と伸長し 3 巡回連続で上位維持を確認したが、関連性 1（harness-harness 本体への寄与が小）が据え置きのため Tier A 昇格は見送り・Tier B 継続**とする。採用シグナルだけで昇格させない方針 |
| **reddit-automation** | マーケティング/SNS自動化 | flowkit-labs/skills（skills.sh **1.7M** installs で 7 位。2026-12-13 確認） | Reddit の調査と返信ドラフト作成を支援（SKILL.md は自動投稿を行わず、人が確認して投稿する運用を明記） | **2026-10-06 巡回で新規追跡（Tier B）**。ルーブリック: 関連性 1 + 互換性 3 + 採用シグナル 2 + 鮮度 2 + リスク -2（Reddit 規約・スパム判定リスク、運用は自己責任）= **6 点で Tier B 据え置き**。SNS マーケティングを扱うプロジェクトでのみ提案し、提案時は必ず規約リスクを明示する。リスク -2 が効いており installs が伸びても機械的には昇格しない |

| **mattpocock/skills クラスタ** | 開発ワークフロー | mattpocock/skills（skills.sh でクラスタ合計 **6.7M** installs。grill-me 1.7M で 7 位、grill-with-docs 1.4M で 10 位、handoff / prototype / triage / domain-modeling / codebase-design / teach / diagnosing-bugs / code-review / implement / ask-matt が 1.0〜1.2M 帯に多数ランクイン。2026-12-13 確認） | 開発ワークフロー全般をスキル化した個人メンテナのクラスタ（設計・レビュー・デバッグ・引き継ぎ・教育） | **2026-12-13 巡回で新規追跡（Tier B）**。ルーブリック: 関連性 3（code-review / diagnosing-bugs / handoff / codebase-design は diagnose-harness・create-harness と直接噛み合う）+ 互換性 3 + 採用シグナル 2 + 鮮度 2 + リスク -1（個人メンテナ単独、バス係数 1）= **9 点で機械的には Tier A 相当だが、初観測かつ内容未精査のため Tier B から開始**。次回巡回で継続性を確認し、SKILL.md を精査した上で昇格を判断する。**精査前に推薦してはならない** |
| **heygen-com/hyperframes クラスタ** | メディア生成 | heygen-com/hyperframes（skills.sh の 4〜6 位と 9 位を占有: hyperframes-cli 1.9M / hyperframes 1.9M / media-use 1.8M / hyperframes-registry 1.7M、hyperframes-animation 1.0M / hyperframes-core 931.7K / hyperframes-creative 917.8K。2026-12-13 確認） | 動画・メディア生成を行うベンダー（HeyGen）公式スキルクラスタ | **2026-12-13 巡回で新規追跡（Tier B）**。ルーブリック: 関連性 1（ハーネス構築への寄与は小）+ 互換性 3 + 採用シグナル 2 + 鮮度 2 + リスク -1（外部 SaaS 依存・課金発生の可能性）= **7 点だが関連性が低いため Tier B**。**メディア生成を扱うプロジェクトのハーネス作成時のみ提案し、外部 SaaS 課金リスクを必ず明示する**。skills.sh 上位をベンダークラスタが占める傾向（open.feishu.cn 18.7M、101-skills/superpowers 4.6M 等も同様）が強まっているため、**installs 順位だけを採用シグナルとして使わない**ことをあらためて確認した |

## 分野カバレッジ

巡回更新時は以下の分野バランスを意識する。特定分野に偏りすぎないこと。

| 分野 | Tier A | Tier B | 計 |
|------|--------|--------|----|
| メタ/全般 | 2 | 0 | 2 |
| テスト/デバッグ | 2 | 0 | 2 |
| UI/UX | 1 | 2 | 3 |
| 開発ワークフロー | 0 | 1 | 1 |
| セキュリティ | 1 | 0 | 1 |
| ドキュメント | 1 | 1 | 2 |
| エージェント協調 | 1 | 0 | 1 |
| Git運用 | 1 | 0 | 1 |
| データベース | 1 | 1 | 2 |
| DevOps/インフラ | 0 | 2 | 2 |
| マーケティング/SNS自動化 | 0 | 2 | 2 |
| ブラウザ自動化 | 1 | 0 | 1 |
| 回答品質/検証 | 0 | 1 | 1 |
| 教育/オンボーディング | 0 | 1 | 1 |
| エージェント間連携 | 1 | 0 | 1 |
| クラウド基盤 | 0 | 1 | 1 |
| メディア生成 | 0 | 1 | 1 |

## 昇格/降格ルール

簡易ルーブリック:

| 項目 | スコア |
|------|--------|
| harness-harnessとの関連性 | 0-3 |
| Claude/Codex互換性 | 0-3 |
| 採用・評判シグナル | 0-2 |
| メンテナンス鮮度 | 0-2 |
| セキュリティ/依存リスク | -2〜0 |

- 7点以上: Tier A
- 5-6点: Tier B
- 4点以下: archive or rejected

**巡回時の追加ルール**: 分野カバレッジテーブルを確認し、カバーされていない分野で有力スキルがあれば優先的に検討する。

## harness-harness各機能での参照

| 機能 | 参照タイミング | 参照方法 |
|------|-------------|---------|
| create-harness | Phase 2（方針決定時） | プロジェクト種別に応じてTier A/Bから推薦 |
| diagnose-harness | Phase 1（診断時） | 既存スキル構成とTier A/Bを照合し不足を報告 |
| sync-harness | Phase 3（同期実行時） | SKILL.mdは共通フォーマットなのでそのまま共有可能 |
| research-kb | Phase 1（調査時） | skills.shトレンドで新しい有用スキルを発見 |
| cross-project-copy | Step 3（汎用性判定時） | Tier Aスキルは★★★★★（そのままコピー可） |
