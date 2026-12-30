# OpenAI Codex CLI ベストプラクティス

最終更新: 2026-03-23

---

## 1. AGENTS.md 作成のベストプラクティス

### 1.1 階層設計の原則

```
~/.codex/AGENTS.md                    # グローバル: 全プロジェクト共通の指示
<repo-root>/AGENTS.md                 # プロジェクト: リポジトリ全体の規約
<repo-root>/src/AGENTS.md             # ディレクトリ: 特定モジュールの指示
<repo-root>/services/payments/AGENTS.override.md  # override: 特殊な上書き
```

- **グローバル**（`~/.codex/AGENTS.md`）: 全プロジェクトで共通の個人設定を配置（コーディングスタイルの好み、言語設定等）
- **プロジェクトルート**: リポジトリ全体のコーディング規約、使用技術スタック、テスト方針を記述
- **サブディレクトリ**: 専門領域のみに限定した指示を記述（例: `services/payments/` にはセキュリティ要件を追記）
- **override**: 本当に必要な場合のみ使用。親の指示を完全に置換するため、慎重に

### 1.2 記述のガイドライン

- 簡潔かつ具体的に記述する（32 KiB のサイズ制限あり）
- 肯定的な指示を優先する（「～しないでください」より「～してください」）
- 実行可能な指示を書く（抽象的な理念より具体的なルール）
- 検証可能な記述にする

```markdown
# プロジェクト規約

## コーディングスタイル
- TypeScript を使用し、`any` 型の使用を避ける
- 関数には JSDoc コメントを付与する
- エラーハンドリングには Result 型パターンを使用する

## テスト方針
- 新規関数には必ずユニットテストを作成する
- テストフレームワークは Vitest を使用する
- テストファイルは `__tests__/` ディレクトリに配置する

## Git 規約
- コミットメッセージは Conventional Commits 形式で記述する
- 明示的に指示されない限り、`git push` を実行しない
```

### 1.3 `/init` による雛形生成

```bash
# カレントディレクトリに AGENTS.md の雛形を生成
/init
```

### 1.4 確認とデバッグ

```bash
# 現在有効な指示を確認
codex --ask-for-approval never "現在読み込まれている指示ファイルをすべて列挙してください"

# ログで読み込まれたファイルを監査
# ~/.codex/log/codex-tui.log を確認
```

> 公式ドキュメント: [AGENTS.md Guide](https://developers.openai.com/codex/guides/agents-md)

---

## 2. 承認ポリシー設計

### 2.1 用途別の推奨設定

| ユースケース | `approval_policy` | `sandbox_mode` | 備考 |
|-------------|-------------------|----------------|------|
| 初回導入・評価段階 | `on-request` | `read-only` | 全操作を確認して挙動を把握 |
| 日常的な開発作業 | `on-request` | `workspace-write` | ファイル編集・コマンドの承認を都度判断 |
| 信頼済みタスクの自動化 | `on-request` | `workspace-write` | 安全な操作は自動実行、状態変更のみ承認。**2026-12-28 巡回で訂正: 従来ここに書いていた `approval_policy = "untrusted"` は廃止済みで、起動を妨げうる**（下記警告を参照）。**2026-12-30 巡回で再訂正: 前回ここに併記した `[projects."<path>"] trust_level = "untrusted"` は削除した——`on-request` を明示すると**プロジェクト由来のポリシーを上書きする**ため、両者を併記すると `trust_level` が効かない**（打ち消し合う組み合わせだった）。より厳しくしたいなら下記警告の移行先2（`approval_policy` を書かない）を、但し書き3点ごと参照すること |
| CI/CD パイプライン | `never` | `workspace-write` | 非対話環境向け。サンドボックスで安全性を担保 |
| 完全自律実行 | `never` | `danger-full-access` | 隔離された VM/コンテナ内でのみ使用 |

> **【2026-12-28 巡回で検出。破壊的変更。ハーネス保守の最優先事項】`approval_policy = "untrusted"` は廃止された**: 公式 `sandboxing.md` は「Codex and ChatGPT no longer support `untrusted` as a selectable approval policy」と明記し、`agent-approvals-security.md` の移行節は **「廃止された設定はクライアントの起動自体を妨げうる（can prevent either client from starting）」** と警告している。**ユーザー設定・プロジェクト設定・プロファイル・起動スクリプト・managed defaults のすべてから取り除くこと。**
>
> **移行先**（公式が示す2通り）:
>
> 1. **対話的な読み取り専用運用**にしたいなら `sandbox_mode = "read-only"` ＋ `approval_policy = "on-request"`（CLI なら `codex --sandbox read-only --ask-for-approval on-request`）。ただし **`on-request` ではサンドボックスが許す範囲のコマンドは承認なしに走り、読める範囲のファイルを読み、ネットワークが有効なら使う**ため、`untrusted` と等価ではない
> 2. **「状態変更コマンドだけ承認」という厳しめの挙動を保ちたいなら、`approval_policy` を明示せず**、ユーザーレベルの `~/.codex/config.toml` に**プロジェクトエントリ**を書く:
>
> ```toml
> [projects."/path/to/project"]
> trust_level = "untrusted"
> ```
>
> つまり **`untrusted` は「選べる承認ポリシー」から「プロジェクトの信頼レベル」へ移った**。`allowed_approval_policies` に `untrusted` を含める用法（§3 参照）もこの新しい意味で読むこと。
>
> **【2026-12-30 巡回で追補。移行先2には但し書きが3つあり、前回はそのどれも書いていなかった】**: 前回は `sandboxing.md` の廃止警告だけを読んで移行先を2通り書いたが、**一次情報 `agent-approvals-security.md` の移行節を最後まで読むと、移行先2は3つの条件に縛られている**。
>
> 1. **`approval_policy = "on-request"` を明示すると、プロジェクト由来のポリシーを上書きする**（Explicitly setting `on-request` overrides the project-derived policy）。**移行先2は「`approval_policy` を書かないこと」自体が条件**であって、`on-request` と併記した時点で `trust_level` は効かない。**前回この表の「信頼済みタスクの自動化」行に `on-request` ＋ `trust_level = "untrusted"` と書いたのは、互いに打ち消し合う組み合わせだった**（2026-12-30 巡回で訂正済み）
> 2. **managed `allowed_approval_policies` に `untrusted` が含まれていなければ、この経路は許可されない**（managed `allowed_approval_policies` must include `untrusted` to permit it）。**管理下の組織では移行先2が使えないことがある**ため、ハーネス側は移行先1にフォールバックできる形で書くこと
> 3. **移行先2はプロジェクトローカル設定を無効化する**（This also disables project-local configuration）。**プロジェクトに `.codex/config.toml` を配るハーネス（本リポジトリ自身を含む）は、この経路と両立しない。** 承認が外れるのは execution-policy ルール（`.rules`）が許すコマンドのみ
>
>    > **【2026-12-31 巡回で射程を特定。「設定」だけの話ではなかった】** `config-file/config-basic.md` と `config-advanced.md` が揃って明記している: **プロジェクトを untrusted にすると、Codex はプロジェクトスコープの `.codex/` レイヤ全体を無視する——`.codex/config.toml` だけでなく、プロジェクトローカルの hooks と rules も含めて**。**ユーザー／システム層は別扱いで引き続き読まれる**（ユーザー／グローバルの hooks と rules も有効のまま）。
>    >
>    > **ハーネス設計への含意は重い**: `.codex/hooks` や `.codex/rules` を**安全の担保として同梱するハーネスは、プロジェクトが untrusted になった瞬間に丸ごと無効になる**。前回「プロジェクトローカル設定が無効化される」と書いたときは `config.toml` のことだと読んでいたが、**実際には同梱した安全機構そのものが落ちる**。untrusted 運用を想定するなら、**安全機構はユーザー層（`~/.codex/rules/`・`~/.codex/hooks.json`）かシステム層に置く**必要がある
>
> **本巡回での反省**: この事実は specs/codex/configuration.md の `allowed_approval_policies` 行に「（`approval_policy` で直接選ぶことはできない）」として**すでに書かれていた**のに、**`untrusted` を推奨する記述が specs/mapping の計5ファイル8箇所にそのまま残っていた**。2026-12-22 巡回の反省「訂正は1ファイルで閉じない」が、**今回は「訂正ではなく、別の行に書いた新事実を既存の推奨に反映しなかった」という形で再発した**。

### 2.2 段階的な緩和アプローチ

1. `on-request` + `read-only` から開始
2. Codex の挙動に慣れたら `workspace-write` に緩和
3. 信頼できるタスクパターンが確立されたら、**`approval_policy` を明示せず `[projects."<path>"] trust_level = "untrusted"`** を検討（**2026-12-28 巡回で訂正: `approval_policy = "untrusted"` は廃止**）。**2026-12-30 巡回で追補: この経路はプロジェクトローカル設定を無効化し、managed `allowed_approval_policies` に `untrusted` が要る。プロジェクトに `.codex/config.toml` を配るハーネスでは採れない**（上記警告の但し書き3点を参照）
4. `never` は CI/CD またはサンドボックス環境でのみ使用

### 2.3 プロファイルによる使い分け（**2026-12-31 巡回で全面訂正。記法が 0.134.0 で廃止されていた**）

**プロファイル1つにつきファイル1つ**。`[profiles.<name>]` テーブルはもう読まれない（specs/codex/configuration.md §3.1）。

```toml
# ~/.codex/safe.config.toml   ← `codex --profile safe` で読まれる
approval_policy = "on-request"
sandbox_mode = "read-only"
```

```toml
# ~/.codex/ci.config.toml     ← `codex --profile ci`
approval_policy = "never"
sandbox_mode = "workspace-write"
```

> **【ハーネス設計上の2つの制約。どちらも 2026-12-31 巡回で判明】**
>
> 1. **プロファイルはリポジトリに同梱できない。** `profiles` はプロジェクトローカル `.codex/config.toml` の無視キーに含まれるため、**プロファイル定義はユーザーの `~/.codex/` にしか置けない**。ハーネスが配れるのは「こういうファイルを作ってください」という手順だけである
> 2. **プロファイルはプロジェクト設定に負ける。** 優先順位は**プロジェクト設定 > プロファイルファイル**なので、`.codex/config.toml` が `sandbox_mode` を定めていると、**`--profile safe` を渡してもそのキーは上書きされない**
>
> **したがって「安全側のプロファイルを渡して読み取り専用にする」という運用は、プロジェクト設定が同じキーを握っている限り成立しない。** リポジトリ側で権限を固定したいなら**権限プロファイル（configuration.md §5.3）か `.rules`（§5.5）**を使うこと。**本リポジトリ自身がこの誤解で4つの死んだプロファイルを抱えており、`--profile safe` / `--profile review` が read-only にならないまま運用されていた。**

```bash
codex -p safe "このコードベースを分析して"
codex -p dev "リファクタリングして"
codex -p ci "テストを実行して修正して"
```

### 2.4 避けるべきパターン

- `--yolo`（`--dangerously-bypass-approvals-and-sandbox`）の日常的な使用
- `--full-auto` + `danger-full-access` のサンドボックス外での使用
- `approval_policy = "never"` をサンドボックスなしで使用

---

## 3. セキュリティ設定

### 3.1 サンドボックスの活用

#### macOS（Seatbelt）

macOS 12+ では自動的に Apple Seatbelt を使用。`workspace-write` モードの保護対象:

- `.git` ディレクトリ: 読み取り専用（直接の Git 操作を防止）
- `.agents/` ディレクトリ: 読み取り専用
- `.codex/` ディレクトリ: 読み取り専用
- ネットワーク: デフォルト無効

#### Linux（bubblewrap + seccomp）

```bash
# Docker コンテナ内での推奨実行
# iptables/ipset ファイアウォールで OpenAI API 以外の通信を遮断
./run_in_container.sh
```

#### サンドボックス内でのコマンド実行

```bash
# 任意のコマンドをサンドボックス内で実行
codex sandbox -- npm test
codex sandbox --full-auto -- make build
```

### 3.2 ネットワークアクセスの制御

```toml
# デフォルトではネットワーク無効
# 必要な場合のみ選択的に有効化
[sandbox_workspace_write]
network_access = true
```

Web 検索はデフォルトで `cached` モード（インジェクションリスク低減）。

### 3.3 シェル環境の保護

```toml
[shell_environment_policy]
inherit = "core"                    # 最小限の環境変数のみ継承
exclude = ["*_SECRET", "*_TOKEN"]   # 秘匿情報を除外（glob 対応）
set = { NODE_ENV = "development" }  # 固定値を設定
```

### 3.4 履歴データの保護

```toml
[history]
persistence = "none"    # 機密プロジェクトではセッション保存を無効化

# または秘匿パターンを設定
sensitive_patterns = ["password", "secret", "token", "api_key"]
```

### 3.5 認証情報の管理

```bash
# キーリングを使用（推奨）
# config.toml で設定
# credential_storage = "keyring"

# ログイン状態の確認
codex login status

# API キーでのログイン（stdin から読み込み）
echo $OPENAI_API_KEY | codex login --with-api-key
```

### 3.6 監視（OpenTelemetry）

```toml
[otel]
environment = "production"
exporter = "otlp-http"
log_user_prompt = false    # プロンプト内容はログに含めない
```

追跡可能なイベント:
- API リクエスト / レスポンス
- ツールの呼び出しと承認
- ユーザープロンプト（リダクト済み）
- セッションのライフサイクル

### 3.7 分析データの無効化

```toml
[analytics]
enabled = false

[feedback]
enabled = false
```

---

## 4. チーム運用

### 4.1 プロジェクト設定の共有

チームで統一した Codex 体験を提供するため、以下をリポジトリにコミットする:

```
.codex/
  config.toml       # プロジェクト共通設定
AGENTS.md            # プロジェクト規約
```

```toml
# .codex/config.toml（プロジェクトレベル）
model = "gpt-5.4"
approval_policy = "on-request"
sandbox_mode = "workspace-write"

[features]
multi_agent = true

# 【2026-12-27 巡回で訂正】Web 検索の無効化はトップレベルの `web_search` で書く。
# 旧来の `[features] web_search = false` は非推奨のレガシートグル。
web_search = "disabled"     # 社内プロジェクトでは無効化（`cached` / `indexed` / `live` / `disabled`）
```

> **注意**: 上の `web_search` は `[features]` ブロックの外（トップレベル）に置くこと。TOML ではテーブル見出し以降の行がそのテーブルに属するため、`[features]` の直後に書くと `features.web_search`（非推奨キー）になってしまう。

### 4.2 AGENTS.md のチーム規約

```markdown
# プロジェクト規約（AGENTS.md）

## 技術スタック
- 言語: TypeScript 5.x
- フレームワーク: Next.js 15
- テスト: Vitest + Playwright
- パッケージマネージャー: pnpm

## コーディング規約
- ESLint / Prettier の設定に従う
- 新規ファイルは既存のディレクトリ構造に合わせて配置する
- データベースのマイグレーションは手動で承認してから実行する

## 禁止事項
- 本番環境への直接デプロイ操作
- .env ファイルや認証情報の変更
- package.json の依存関係の大幅な変更（事前確認が必要）
```

### 4.3 CI/CD 統合

```yaml
# GitHub Actions の例
- name: Codex による自動修正
  run: |
    codex exec --ephemeral \
      --ask-for-approval never \
      --sandbox workspace-write \
      --json \
      --output-last-message result.md \
      "lint エラーを修正して"
```

ポイント:
- `--ephemeral` でセッションファイルを残さない
- `--json` でマシンリーダブルな出力
- `--output-last-message` で結果をファイルに保存
- サンドボックスを必ず設定

### 4.4 Git ワークフローとの統合

- Codex 実行前に **git status をクリーンに保つ**（パッチの分離が容易）
- `/diff` や `/review` を活用して変更内容を確認してからコミット
- AGENTS.md に Git の規約（ブランチ戦略、コミットメッセージ形式）を明記

### 4.5 コスト管理

- `service_tier = "flex"` で低コスト実行
- `model_reasoning_effort` を用途に応じて調整（軽微なタスクには `"low"`）
- `/compact` で会話を圧縮しトークン消費を抑制
- サブエージェント（`multi_agent`）はトークン消費が増えるため、必要に応じて無効化

### 4.6 トラブルシューティング

| 問題 | 対処法 |
|------|--------|
| AGENTS.md が読み込まれない | `/debug-config` で設定レイヤーを確認。`~/.codex/log/codex-tui.log` を監査 |
| MCP サーバーが起動しない | `codex mcp list` で状態確認。`startup_timeout_sec` を増加 |
| サンドボックスでコマンドが失敗 | `--add-dir` で追加ディレクトリを付与、または `/sandbox-add-read-dir` を使用 |
| トークン上限に達する | `/compact` で履歴圧縮。`model_reasoning_effort` を下げる |
| 設定が反映されない | `--config` フラグで直接上書きし動作確認。優先順位を確認 |

> 公式ドキュメント: [Codex CLI](https://developers.openai.com/codex/cli) / [Agent Approvals & Security](https://developers.openai.com/codex/agent-approvals-security) / [AGENTS.md Guide](https://developers.openai.com/codex/guides/agents-md)
