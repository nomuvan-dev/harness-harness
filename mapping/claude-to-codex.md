# Claude Code → Codex CLI 変換ルール

最終更新: 2026-12-19（巡回更新。**§3 の権限対応表を訂正**: Codex の `.rules` / `prefix_rule()` により `permissions.allow` / `deny` / `ask` が対応付くようになった。従来「`permissions.deny` は対応なし。AGENTS.md に書け」としていたのは誤り）

前回: 2026-03-24

本ドキュメントは Claude Code の各機能が Codex CLI でどのように対応するかを定義する。対応なしの場合は代替策を記載する。

---

## 1. 設定ファイル

| Claude Code | Codex CLI | 備考 |
|:--|:--|:--|
| `CLAUDE.md` | `AGENTS.md` | 指示ファイル名が異なる。内容は Markdown で共通 |
| `.claude/CLAUDE.md` | `AGENTS.md`（プロジェクトルート） | Codex は `.codex/` 配下ではなくディレクトリ直下に配置 |
| `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` | グローバルスコープの指示 |
| `settings.json` | `config.toml` | JSON → TOML 形式変換が必要 |
| `~/.claude/settings.json` | `~/.codex/config.toml` | ユーザーレベル設定 |
| `.claude/settings.json` | `.codex/config.toml` | プロジェクトレベル設定 |
| `.claude/settings.local.json` | **対応なし** | **2026-12-31 巡回で訂正**（従来「`.codex/config.toml` をプロファイルで分離し `.gitignore` に追加」としていたが、**この手は成立しない**）。**`profiles` はプロジェクトローカル `.codex/config.toml` の無視キー**なので、プロジェクト側にプロファイルは定義できない。代替は **①`.codex/config.toml` 自体を `.gitignore` して各自に置かせる**、または **②個人差分はユーザーレベル `~/.codex/<name>.config.toml`（`--profile` で選択）に寄せる**。ただし**プロジェクト設定のほうが優先順位が高い**ため、②で上書きできるのはプロジェクト設定が書いていないキーに限られる |
| `~/.claude.json` | `~/.codex/config.toml` | Codex は全設定を `config.toml` に集約 |
| `.mcp.json` | `.codex/config.toml` の `[mcp_servers]` | MCP設定はメイン設定ファイルに統合 |

### 1.1 変換ガイド: CLAUDE.md → AGENTS.md

- ファイル名を `CLAUDE.md` から `AGENTS.md` に変更する
- `@path/to/import` インポート構文は Codex に存在しない。インポート先の内容を直接記述するか、AGENTS.md にまとめる
- `.claude/rules/` のパススコープルール（YAML フロントマター `paths:`）に**グロブ単位で対応する機構はない**が、**ディレクトリ単位なら `AGENTS.md` のネスト階層が部分的に対応する**（§3.2 の対応表を参照。2026-12-21 訂正）。glob でしか表せない条件は AGENTS.md 本文に条件付き指示として記述する
- サイズ制限: Claude は200行目安、Codex は32 KiB（`project_doc_max_bytes` で変更可能）

### 1.2 変換ガイド: settings.json → config.toml

```
# Claude Code (JSON)
{
  "model": "sonnet",
  "permissions.allow": ["Bash(npm test)"],
  "effortLevel": "high"
}

# Codex CLI (TOML)
model = "o4-mini"
approval_policy = "on-request"
model_reasoning_effort = "high"
```

---

## 2. 指示ファイルの階層構造

| Claude Code | Codex CLI | 備考 |
|:--|:--|:--|
| Managed Policy CLAUDE.md | **対応なし** | 代替: `/etc/codex/config.toml` のシステム設定で部分的に代替 |
| Project CLAUDE.md | `AGENTS.md`（Git ルート〜CWD の各階層） | 同等。Codex もディレクトリ走査で読み込む |
| User CLAUDE.md | `~/.codex/AGENTS.md` | 同等 |
| `.claude/rules/*.md`（`paths:` なし） | **`AGENTS.md`（必要なら `project_doc_fallback_filenames` で複数ファイル名）** | Codex は**1ディレクトリにつき1ファイルまで**しか取り込まないため、ルールをファイル分割する設計はそのままでは移せない。AGENTS.md 内にセクション分けして記述する。合計サイズは `project_doc_max_bytes`（既定 32 KiB）で頭打ち |
| パススコープルール（`paths:` フロントマター） | **△ ネストした `AGENTS.md` / `AGENTS.override.md`**（ディレクトリスコープ） | **2026-12-21 訂正（従来「対応なし」としていたが、ディレクトリ単位では対応機構がある）**。ただし**発火条件が本質的に異なる**: Claude の `paths:` は **Read / Write / Edit ツールがマッチするファイルに触れたときオンデマンドで**ロードされる（glob 指定）。Codex は**セッション開始時に、プロジェクトルートから現在の作業ディレクトリまでを降りながら**各ディレクトリの `AGENTS.override.md` → `AGENTS.md` → フォールバック名の順に1ファイルずつ連結する（**CWD で決まり、ルート側が先・CWD に近い側が後で上書き**）。したがって **(1) glob（`**/*.ts` のような拡張子条件）は表現できない**、**(2) 作業中に別ディレクトリのファイルを触っても追加ロードされない**、**(3) 逆にコンパクションで消える心配はない**。`codex --cd subdir --ask-for-approval never "Show which instruction files are active."` で実際のチェーンを確認できる |
| `AGENTS.override.md` | Claude に対応なし → **Codex 固有** | Codex のみの機能。override が必要な場合は Codex のみに設定 |
| `claudeMdExcludes` | **対応なし** | 代替: ディレクトリ構成で回避 |

---

## 3. 権限・サンドボックス

| Claude Code | Codex CLI | 備考 |
|:--|:--|:--|
| `permissions.allow` | `approval_policy` ＋ **`.rules` の `prefix_rule(decision="allow")`** | **2026-12-19 訂正**: Codex もコマンドプレフィックス単位の許可を宣言できる（`~/.codex/rules/default.rules` 等。[specs/codex/configuration.md](../specs/codex/configuration.md) §5.5）。粒度は「ツール単位」vs「コマンドプレフィックス単位」で異なる |
| `permissions.deny` | **`prefix_rule(decision="forbidden")`** | **2026-12-19 訂正（従来「対応なし」としていた）**: `forbidden` は確認なしでブロックし、複数ルールが当たると最も厳しい決定が勝つ（`forbidden` > `prompt` > `allow`）。`justification` に代替コマンドを書くのが公式推奨 |
| `permissions.ask` | `approval_policy = "on-request"` ／ **`prefix_rule(decision="prompt")`** | 全体方針は `approval_policy`、コマンド単位は `prompt` ルールで表現する |
| `permissions.defaultMode` | `approval_policy` | 直接対応 |
| `bypassPermissions` モード | `--yolo` フラグ | 両方とも非推奨の全バイパス |
| サンドボックス設定 (`sandbox.*`) | `sandbox_mode` | Claude は詳細設定、Codex は3段階モード |

### 3.1 権限モード対応表

| Claude Code | Codex CLI | 説明 |
|:--|:--|:--|
| `permissions.allow: ["Bash(*)"]` | `approval_policy = "never"` | 全コマンド許可（危険） |
| `permissions.allow: ["Bash(npm test)"]` | `prefix_rule(pattern = ["npm", "test"], decision = "allow")` | **2026-12-19 更新**: `.rules` ファイル（Starlark）で宣言する。`match` / `not_match` にインラインのユニットテストを書け、`codex execpolicy check` で CI 検証できる |
| デフォルト（確認あり） | `approval_policy = "on-request"` | 標準的な動作 |
| `permissions.deny: ["Bash(rm *)"]` | `prefix_rule(pattern = ["rm"], decision = "forbidden", justification = "...")` | **2026-12-19 訂正（従来「対応なし。AGENTS.md に書け」としていたが誤り）**。ただし**両プラットフォーム共通の落とし穴**として、`rm` を含む複合コマンドが**リダイレクト・コマンド置換・変数代入・ワイルドカード・制御構文を含むと Codex は分割評価せず `bash -lc` 全体として判定する**ため、個別ルールが効かない（Claude 側で `xargs` 経由が allow ルールの対象外になった件と同性質）。**ハーネスのスクリプトは単純な線形チェーンに保つこと** |

### 3.1.1 auto モード ↔ 自動レビュー（`auto_review` / `approvals_reviewer`）（2026-12-20 巡回で新規収載）

**Claude Code の auto モード（サーバー側分類器）に、Codex 側は `approvals_reviewer = "auto_review"` が対応する。**従来この対応は mapping に無かった。

| Claude Code | Codex CLI | 備考 |
|:--|:--|:--|
| auto モード（`defaultMode: "auto"`） | **`approvals_reviewer = "auto_review"`** | 「対象リクエストを人ではなく自動レビュアーが審査する」という同じ役割。**CLI の既定は `user`、デスクトップの既定は `auto_review`** という差に注意。**このキーはサンドボックスを変えない**（Claude の auto モードも同様） |
| （分類器のポリシーは Anthropic 側。ユーザーは変更不可） | **`auto_review.policy` / `guardian_policy_config`（Markdown テキスト）** | **Codex 固有の強み**。自動レビューの判断基準そのものを Markdown で差し替えられる。`guardian_policy_config`（管理）がローカルの `auto_review.policy` に優先。空値は無視 |
| `autoMode.soft_deny` / `hard_deny` | `prefix_rule(decision="prompt" / "forbidden")` ＋ `auto_review.ignore_rules` | **`ignore_rules` は指定モデルについて `allow` プレフィックスルールを無視させる**（deny とネットワークルールは効き続ける）。完全モデル slug（プロバイダ名前空間込み）の一致が必要 |
| （auto モードを必須化する設定はない） | **`auto_review.required_on_models`** | **管理側が「このモデルでは自動レビュー必須」を強制できる**。slug はプロバイダ名前空間を**省く**（`ignore_rules` と規則が逆なので注意）。複数の要件ソースのリストは合成される |
| （なし） | `allowed_approvals_reviewers` | 管理側が `approvals_reviewer` に許す値を制限 |

> **ハーネス設計上の含意**: 無人運用を Codex で組む場合、**Claude のように「分類器に任せる」だけでなく「分類器に何を基準に判断させるか」をハーネスが書ける**。一方で 2027-02-16 以降の Claude 側 auto モード変更（サーバーチェック必須化）に相当する動きは Codex 側には今のところ告知がない。

### 3.2 サンドボックスモード対応表

| Claude Code | Codex CLI |
|:--|:--|
| サンドボックス無効 | `sandbox_mode = "danger-full-access"` |
| 読み取り専用 | `sandbox_mode = "read-only"` |
| ワークスペース書き込み可 | `sandbox_mode = "workspace-write"` |

---

## 4. Skills / Commands

| Claude Code | Codex CLI | 備考 |
|:--|:--|:--|
| Skills (`SKILL.md`) | Skills (`SKILL.md`) | **直接対応**。SKILL.md フロントマター形式は同一 |
| `.claude/skills/<name>/SKILL.md` | `.agents/skills/<name>/SKILL.md` | ディレクトリ名が異なる（`.claude/skills/` → `.agents/skills/`）。**2026-03更新**: Codex は `.codex/skills/` から `.agents/skills/` に移行 |
| `~/.claude/skills/` | `$HOME/.agents/skills/` | グローバルスキルのパスも変更 |
| `/skills` コマンド | `/skills` コマンド | 同等。スキル一覧表示と選択 |
| `$` メンションでスキル参照 | `$` メンションでスキル参照 | 同等 |
| `$ARGUMENTS` 変数展開（カスタムスラッシュコマンド） | **`$ARGUMENTS` ＋ `$1`〜`$9` ＋ 名前付き `$KEY`**（カスタムプロンプト。**ただし非推奨**） | **2026-12-25 巡回で訂正（従来「対応なし」としていたが誤り）**: この行は長らく Claude の**スキル**と Codex の**スキル**を比べていたが、`$ARGUMENTS` は Claude 側では**カスタムスラッシュコマンド**（`.claude/commands/*.md`）の機能であり、対応するのは Codex の**カスタムプロンプト**（`~/.codex/prompts/*.md`、`/prompts:<name>` で起動）である。Codex 側はむしろ**機能が広い** — 位置指定 `$1`〜`$9`（`$ARGUMENTS` は全部入り）、`KEY=value` 形式の名前付き `$FILE` / `$TICKET_ID`、リテラル `$` の `$$`、`argument-hint: KEY=<value>` フロントマター。**ただし公式はカスタムプロンプトを非推奨とし、スキルへの移行を案内している**ため、新規ハーネスの変換先にはスキルを選ぶこと。詳細は `specs/codex/commands.md` §カスタムプロンプト |
| `context: fork` サブエージェント実行 | サブエージェント機能（実験的） | `[features] multi_agent = true` で有効化 |
| `allowed-tools` フロントマター | **対応なし** | 代替: `approval_policy` / サンドボックス / `features.*` で全体制御。**2026-12-25 巡回で裏取り済み**: Codex のカスタムプロンプトのフロントマターは `description` と `argument-hint` の2キーのみで、スキル側にもツール制限の口はない（`specs/codex/commands.md` §1.8）。**この行は正しい**ので、`selfcheck` が `allowed-tools` を疑いとして挙げても再調査不要 |
| 動的コンテキスト注入 (`` !`command` ``) | **対応なし** | 代替: シェルスクリプトで事前にコンテキストを生成し、プロンプトに含める |
| バンドルスキル多数 | **バンドル2種**（`skill-creator`, `skill-installer`） | **2026-12-14 訂正**: 従来「3種（+`openai-docs`）」としていたが、公式が SYSTEM スコープとして挙げるのは2種のみ。`openai-docs` は `$skill-installer` で導入する Personal スキル。Claude の方がバンドルスキルは豊富 |
| 初期スキルリストのコンテキスト予算 **なし**（明示的な設定キーは存在しない） | **`skills.max_context_tokens`**（既定: コンテキストウィンドウの 2% / 不明時 8,000 文字、上限 10,000 トークン） | **2026-12-14 巡回で追加。変換時の最重要注意点**。Codex は予算超過時に **description を短縮 → さらにスキルを初期リストから省略して警告**するため、**Claude 側で問題なく動いていた大量スキル構成をそのまま Codex に移すと、一部スキルが暗黙マッチングの候補から消える**。移行時は (a) `skills.max_context_tokens = 10000` に引き上げ、(b) スキル数を絞る、(c) description を短縮しトリガー語を先頭に寄せる、のいずれか／組み合わせを行い、`/skills` で全スキルが初期リストに載っているか警告の有無を確認すること |
| スキルの個別無効化（設定ファイルから削除 / ディレクトリ移動） | `[[skills.config]]`（`path` or `name` + `enabled = false`、**last match wins**） / `[skills.bundled] enabled = false` | **2026-12-14 巡回で追加**。Codex は削除せず設定で無効化できる。`[skills.bundled]` は**信頼済みプロジェクトの `.codex/config.toml`** でのみ有効 |
| Record & Replay 相当 **なし** | **Record & Replay**（ただし **ChatGPT デスクトップアプリ限定、Codex CLI 単体では不可**） | **2026-12-14 巡回で追加**。CLI 中心のハーネスでは変換先として当てにしないこと |

---

## 5. コマンド（Slash Commands）

| Claude Code | Codex CLI | 備考 |
|:--|:--|:--|
| `/clear` | `/clear`, `/new` | 同等 |
| `/compact` | `/compact` | 同等 |
| `/resume` | `/resume` | 同等。Codex は CLI サブコマンドとしても利用可能 |
| `/branch` (`/fork`) | `/fork` | 同等 |
| `/diff` | `/diff` | 同等 |
| `/model` | `/model` | 同等 |
| `/config` | `/debug-config` | Codex は診断寄り |
| `/permissions` | `/permissions` | 同等 |
| `/mcp` | `/mcp` | 同等 |
| `/status` | `/status` | 同等 |
| `/init` | `/init` | Claude は CLAUDE.md 生成、Codex は AGENTS.md 生成 |
| `/plan` | `/plan` | 同等 |
| `/export` | **`/export`（0.148.0+）** | **2026-12-25 巡回で訂正（従来「対応なし」としていたが誤り）**: Codex にも同名の `/export` があり、**会話全体を Markdown へエクスポート**してクリップボードコピーか新規ファイル保存を選べる（`specs/codex/commands.md` に以前から収載済みで、**mapping 側だけが取り残されていた**）。なお 0.180.0 で**履歴の部分ロード時にメッセージを黙って落とす不具合が修正**されている（#68976）ため、長い会話の書き出しに使うなら 0.180.0 以降を前提にすること |
| `/memory` | **`/memories`** | **2026-12-20 巡回で訂正**。現在のチャットについて「既存メモリを使うか」「このチャットを将来のメモリ生成に使うか」を制御（§9 参照） |
| `/effort` | **`/model`（推論レベルの選択を含む）＋ `config.toml` の `model_reasoning_effort`＋ `codex exec --effort` / `codex review --effort`（0.180.0+）** | **2026-12-23 巡回で訂正（従来「対応なし」としていたが誤り）**: Codex の `/model` は**モデルと推論レベルを同じピッカーで選択・変更する**（`specs/codex/commands.md`）。レベルは `minimal`〜`xhigh` に加え `max` / `ultra`（`specs/codex/configuration.md`）。**自リポジトリ内で裏が取れた**。なお Claude 側は v2.1.354 で **`Shift+Up` / `Shift+Down`（および `Ctrl+X =` / `Ctrl+X -`）のキーボードショートカット**が加わり、`/effort` を開かずに1段ずつ上下できるようになった（`chat:increaseEffort` / `chat:decreaseEffort` でリバインド可能）。Codex に同等のショートカットは無い |
| `/cost` | `/status` | Codex の `/status` にトークン使用量が含まれる |
| `/context` | `/status` | 同上 |
| `/pr-comments` | **対応なし** | 代替: GitHub MCP サーバー経由でPRコメントを取得 |
| `/security-review` | `/review` | Codex の `/review` はセキュリティ含む汎用レビュー |
| `/sandbox` | **対応なし** | 代替: `--sandbox` CLI フラグ |
| `/add-dir` | `--add-dir` CLI フラグ | Claude はコマンド、Codex はフラグのみ |
| `/agents` | `/agent` | 同等（名称が微妙に異なる） |
| `/skills` | `/skills` | 同等。両方ともスキル一覧を表示 |
| `/batch` | **対応なし** | 代替: `codex exec` をシェルスクリプトで並列実行 |
| `/btw` | **`/btw`（同名・同趣旨）** | **2026-12-25 巡回で訂正（従来「対応なし」としていたが誤り）**: Codex にも `/btw` があり、**サイドチャットを開く**（`specs/codex/commands.md` に「Claude Code の `/btw` と同名・同趣旨」と以前から明記されており、**mapping 側だけが取り残されていた**）。Codex 側には `/side` もある |
| `/rewind` | **対応なし** | Codex にチェックポイント機能なし |
| `/voice` | **対応なし** | Codex に音声入力なし |

---

## 6. Hooks

> **2026-03-24 更新**: Codex CLI が Hooks を実験的にサポート開始。
> **2026-05-21 更新（Codex 0.133.0）**: `SubagentStart` / `SubagentStop` / compact `SessionStart` / `MITM` を追加し対応イベントは 6 種に拡張。
> **2026-09-03 更新（Codex 0.150.0 / 0.153.0）**: `Interrupt` が加わり対応イベントは **12 種**。0.153.0 で公式 hooks ドキュメントに収載された。
>
> **2026-11-09 更新**: 診断専用の `PreModelRequest` / `PostModelRequest`（モデルリクエスト試行ごとに発火・ブロック不可・matcher 非対応）が加わり対応イベントは **14 種**。Claude Code 側に直接の対応イベントはない（最も近いのは `PostModelSwitch` だが意味が異なる）。
> **2026-08-20 更新（Codex 0.148.0）**: 対応イベントが **11 種**に拡張され、`PreToolUse` / `PostToolUse` / `PermissionRequest` / `PreCompact` / `PostCompact` / `SessionEnd` が**直接対応**に昇格。ハンドラも `mcp_tool` が追加され、`command` は `async` 実行に対応。変換可能性が大きく改善したため、以下の代替パターンの多くは不要になった。

| Claude Code | Codex CLI | 備考 |
|:--|:--|:--|
| Hooks システム全体 | **概ね対応** | 0.124.0+ デフォルト有効。`~/.codex/hooks.json` / `<repo>/.codex/hooks.json` または `config.toml` の `[[hooks.<Event>]]` で設定 |
| `SessionStart` | `SessionStart` | **直接対応**。matcher で `startup` / `resume` / `clear` / `compact` を切り分け可能 |
| `SessionEnd` | `SessionEnd`（0.148.0+） | **直接対応**。既定タイムアウトが 1 秒と短く、`async` 指定と `mcp_tool` ハンドラは非対応 |
| `Stop` フック | `Stop` | **直接対応** |
| `UserPromptSubmit` | `UserPromptSubmit` | **直接対応**。終了コード 2 でブロック可能 |
| `PreToolUse` | `PreToolUse`（0.148.0+） | **直接対応**。matcher はツール名の正規表現。ツール名が両者で異なる点に注意（変換表は §3 参照） |
| `PostToolUse` | `PostToolUse`（0.148.0+） | **直接対応**。matcher はツール名の正規表現 |
| `PreCompact` | `PreCompact`（0.148.0+） | **直接対応**。matcher は `manual` / `auto` |
| （Claude は `SessionStart` の compact source で代替） | `PostCompact`（0.148.0+） | Codex 独自の明示イベント |
| `SubagentStop` | `SubagentStop`（0.133.0+） | **直接対応** |
| （Claude にはない） | `SubagentStart`（0.133.0+） | Codex 独自。サブエージェント起動契機での前処理に利用 |
| `PermissionRequest` | `PermissionRequest`（0.148.0+） | **直接対応**（2026-12-13 巡回で訂正: Claude Code 側にも存在する）。Claude 側は `hookSpecificOutput.decision` で allow / deny に加え `updatedInput` / `updatedPermissions` まで返せるため、権限ルールの動的付与は Claude 側のみ可能 |
| `Interrupt`（**v2.1.335+**。2026-12-13 巡回で Claude 側にも追加されたことを反映） | `Interrupt`（0.150.0+、2026-09-03 に公式ドキュメント収載） | **直接対応になった**（従来は Codex 独自）。メインスレッドのターン中断時に走る。**アイドルスレッドとサブエージェントでは走らず `matcher` は無視**。入力に `turn_id` / `permission_mode` を含む。既定タイムアウト 1 秒・上限 3 秒で、中断の阻止やターン再開はできない。出力は終了コード 0 の無出力か `systemMessage` を含む JSON のみ（プレーンテキストは不正）。Claude 側は Esc 中断を捕捉するイベントを持たないため、変換時は Codex 側限定の機能として残す |
| `PreSkillShellCommand`（v2.1.332+） | **対応なし** | **2026-12-13 巡回で追加**。Claude 側はスキル / コマンドのインライン shell コマンドを**ロード時**に拒否できる。Codex 側の代替は `PreToolUse` ＋ `onFailure = "block"`（0.173.0+）で**ツール実行時**に止めること（ロード前の検査にはならない） |
| `Notification` 他の UI 系イベント | **対応なし** | Claude は 17+ イベント。残差は主に通知・UI 系 |
| HTTP ハンドラ | **対応なし** | 代替: `mcp_tool` ハンドラ（0.148.0+）で MCP サーバー経由の外部連携、または command ハンドラ内で `curl` |
| Prompt ハンドラ | **設定は受理されるが未実装** | `type = "prompt"` はパースされるがスキップ警告が出る。代替: AGENTS.md に判断基準を記述 |
| Agent ハンドラ | **設定は受理されるが未実装** | `type = "agent"` も同様にスキップ。代替: サブエージェント機能で部分的に代替 |
| （Claude にはない） | `mcp_tool` ハンドラ（0.148.0+） | Codex 独自。`server` / `tool` / `input` を指定してフックから MCP ツールを直接呼ぶ |
| （Claude にはない） | `async = true`（0.148.0+） | Codex 独自。バックグラウンド実行。**起動元の操作を制御できない**ため、ガード用途には使わない |

### 6.1 設定形式の違い

Claude Code の JSON 構造（イベント → matcher グループ → ハンドラ配列）は、Codex 0.148.0 でほぼそのまま写せるようになった。`~/.codex/hooks.json` を使えば構造は同型で、トップレベルキーが `hooks` である点も同じ。

```jsonc
// Claude Code (.claude/settings.json)
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Bash", "hooks": [{ "type": "command", "command": "python3 guard.py" }] }
    ]
  }
}

// Codex CLI (.codex/hooks.json) — ほぼ同型
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Bash", "hooks": [{ "type": "command", "command": "python3 guard.py" }] }
    ]
  }
}
```

`config.toml` にインラインで書く場合は array-of-tables を使う:

```toml
[[hooks.PreToolUse]]
matcher = "Bash"

  [[hooks.PreToolUse.hooks]]
  type = "command"
  command = "python3 guard.py"
  timeout = 30
```

変換時の主な注意点:

- **matcher のツール名は主要どころがそのまま通る**: Codex はシェルコマンドを `Bash` でマッチし、`apply_patch` 経由のファイル編集は `apply_patch` / `Edit` / `Write` のいずれでもマッチする（フック入力の `tool_name` は `"apply_patch"`）。MCP ツールは `mcp__<server>__<tool>` 形式で共通。**Claude の主要 matcher（`Bash` / `Edit` / `Write`）は無変換で持ち込める**。ホスト側ツール（`WebSearch` 等）は Codex ではフック対象外
- **プラグインフックの環境変数互換**: Codex はプラグインフックに `PLUGIN_ROOT` / `PLUGIN_DATA` に加えて **`CLAUDE_PLUGIN_ROOT` / `CLAUDE_PLUGIN_DATA` も設定する**ため、`${CLAUDE_PLUGIN_ROOT}` 参照のフックスクリプトはそのまま動く余地がある
- **Windows 分岐**: Codex は `commandWindows`（`command_windows`）でプラットフォーム別コマンドを指定できる。Claude にはこの機構がないため、逆変換ではラッパースクリプトに寄せる
- **タイムアウト既定値**: Codex は 600 秒、`SessionEnd` は 1 秒、`Interrupt` は 1 秒（上限 3 秒）
- **Managed 制約**: Codex は `requirements.toml` の `allow_managed_hooks_only = true` が Claude の `allowManagedHooksOnly` に対応する（`config.toml` に書いても効かない点に注意）

### 6.2 Hooks の代替パターン（残る非対応イベント向け）

0.148.0 で直接対応が大幅に増えたため、代替が必要なのは主に通知系・UI 系イベントとハンドラ種別:

1. **Notification 系の外部通知** → `mcp_tool` ハンドラで MCP サーバーを呼ぶ、または command ハンドラ内で Webhook 送信
2. **Prompt / Agent ハンドラ相当の判断** → AGENTS.md に判断基準を記述、またはサブエージェントで代替
3. **ブロック用途と非同期用途の使い分け** → 実行を止めたいガードは同期（`async` を付けない）、通知・計測・ログ送信は `async = true`

---

## 7. MCP

| Claude Code | Codex CLI | 備考 |
|:--|:--|:--|
| `.mcp.json` | `.codex/config.toml` の `[mcp_servers]` | JSON → TOML 変換が必要 |
| `claude mcp add` | `codex mcp add` | ほぼ同等の CLI |
| `--transport http` | `--url` | HTTP サーバーの追加方法が異なる |
| `--transport sse` | **対応なし** | Codex は SSE 非サポート。Streamable HTTP に移行 |
| `--transport stdio` | デフォルト | Codex のデフォルトは stdio |
| `--scope local/project/user` | グローバル or プロジェクト | Codex は2スコープのみ |
| `enableAllProjectMcpServers` | プロジェクト信頼設定 | Codex は信頼済みプロジェクトのみ読み込み |
| `allowManagedMcpServersOnly` | **対応なし** | Codex に Managed MCP 概念なし |
| Managed MCP (`managed-mcp.json`) | **対応なし** | 代替: `/etc/codex/config.toml` のシステム設定 |
| MCPチャンネル（プッシュメッセージ） | **対応なし（ただし「進捗通知」は 0.180.0 で部分的に成立）** | **2026-12-24 巡回で限定**: Claude 側の MCP events（v2.1.345+ public beta）は**サーバー発のイベントを購読して、届いたら作業を始める**機構で、これに相当するものは Codex になく、その意味では「対応なし」のまま。ただし **0.180.0 で Codex は「タスクを返す MCP ツール呼び出し」を完了まで追跡し、TUI と `codex exec` にライブ進捗を表示する**ようになった（#68372, #68972）ため、**「Codex はプッシュ通知非対応」という断定は行き過ぎ**。**区別**: Claude の MCP events＝**サーバー発・購読型・作業の起点になる**／Codex の進捗＝**自分が呼んだツールの進捗・表示のみ**。**長時間ジョブの完了をトリガに次の処理を始める設計は、Codex 側では依然として自前のポーリングが要る**。Codex 側は changelog 先行（`app-server.md` 本文は未反映） |
| プラグイン提供 MCP | プラグインに MCP サーバーを同梱可 | Codex のプラグインは skill / MCP サーバー / 両方を含められる（specs/codex/configuration.md §6.9 参照） |

### 7.1 MCP 設定変換例

```
# Claude Code (.mcp.json)
{
  "mcpServers": {
    "github": {
      "type": "http",
      "url": "https://api.githubcopilot.com/mcp/",
      "headers": {
        "Authorization": "Bearer ${GITHUB_TOKEN}"
      }
    },
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest"]
    }
  }
}

# Codex CLI (config.toml)
[mcp_servers.github]
url = "https://api.githubcopilot.com/mcp/"
bearer_token_env_var = "GITHUB_TOKEN"

[mcp_servers.playwright]
command = "npx"
args = ["-y", "@playwright/mcp@latest"]
```

---

## 8. サブエージェント

| Claude Code | Codex CLI | 備考 |
|:--|:--|:--|
| ビルトインサブエージェント（Explore, Plan, Bash等） | **`default` / `worker` / `explorer`** | **2026-12-22 訂正（従来「対応なし（実験的）」としていた）**: Codex にも組み込みエージェントが3種ある（汎用 / 実装特化 / 読み取り中心の探索）。`agents.enabled` は**既定で `true`**（`features.multi_agent` の明示設定は 0.168.0+ で警告が出る旧キー）。**カスタムエージェントの `name` が組み込みと一致すればカスタム側が優先** |
| カスタムサブエージェント (`.claude/agents/`) | **`~/.codex/agents/*.toml` / `.codex/agents/*.toml`** | **2026-12-22 訂正（従来「対応なし。代替: AGENTS.md に役割別の指示セクションを記述」としていたが誤り）**: Codex にもスタンドアロン TOML によるカスタムエージェント機構がある。必須フィールドは `name` / `description` / `developer_instructions`。**個人スコープ / プロジェクトスコープの対応も `.claude/agents/` と同型**。詳細は `specs/codex/configuration.md` §1.5 |
| サブエージェントのモデル指定 | **`model` / `model_reasoning_effort`（エージェントファイル）＋ `agents.default_subagent_model` / `agents.default_subagent_reasoning_effort`** | **2026-12-22 訂正（従来「対応なし。Codex はセッション全体で単一モデル」としていたが誤り）**: エージェントごとにモデルと推論努力度を指定できる。解決順は **spawn 時の明示値 → `[agents]` 既定 → 親の値** で、**エージェントファイルの値が最優先**。未指定なら親を継承。**`model` だけ書くと解決済みの努力度が保持される**ため、モデルがその努力度に非対応なら `model_reasoning_effort` も書くこと |
| **サブエージェントのツール / 権限制限** | **部分対応（重要な非対称）** | **2026-12-22 追加**。Codex のエージェントファイルは **`features.shell_tool` / `features.apps` / `features.plugins` / `features.memories` / `features.request_permissions_tool` を `false` にして能力を削れる**ほか、`skills.config` / `skills.bundled.enabled` でスキルを個別に切れる。**しかし `sandbox_mode` / `approval_policy` / `model_provider` / `mcp_servers` はエージェントファイルに書いても親セッションを上書きしない**。公式は「指示で編集を避けさせることはできるが**別個の読み取り専用サンドボックスは作られない**」と明記。**Claude の `tools: Read, Grep` による読み取り専用レビュアーは Codex では再現できず、親セッションの `sandbox_mode` で担保するしかない**。また **MCP サーバーは親セッション側で設定しないとサブエージェントから使えない** |
| **サブエージェントの同時実行数** | `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`（既定 64 / メモリ 4GB 以下は 32） | **`agents.max_concurrent_threads_per_session`**（旧名 `agents.max_threads` もエイリアスとして有効。未設定なら Codex が既定を選ぶ） | **2026-12-22 追加**。プライマリスレッドは数に含まれない |
| サブエージェントの永続メモリ | **対応なし** | Codex のメモリはスレッド単位で、サブエージェントごとの独立メモリはない（**メモリ機構自体は存在する**。§9 参照。2026-12-20 巡回で備考を訂正） |
| `background: true` バックグラウンド実行 | `/ps` で確認可能な実験的機能 | Codex もバックグラウンドターミナルを実験的にサポート |
| ワークツリー隔離 (`isolation: worktree`) | **実験的サポートあり（CLI 0.154.0〜）** | Codex 0.154.0 で新規／フォークセッション用の隔離チェックアウトを作れる実験的 worktree サポートが入った。ただし実験的扱いのため、当面の既定は従来どおり別ディレクトリで `codex exec --cd <worktree>` を実行する運用。検証後に採否を判断する |

---

## 9. メモリシステム

> **【2026-12-20 巡回で全面訂正】従来この節は「Codex にメモリシステムなし」としていたが、これは誤り。**
> Codex には **`[features] memories = true` で有効化するローカルメモリ機構**があり、公式ドキュメント `customization/memories` と `config-file/config-reference` の `memories.*`（14 キー）が一次情報。
> 前回巡回の `permissions.deny` → 「対応なし」の誤りと**同じ原因**（一次情報と突合せずに「知らない＝対応なし」と書いた）。

| Claude Code | Codex CLI | 備考 |
|:--|:--|:--|
| オートメモリ | **`[features] memories = true`（既定オフ）** | **Codex にもセッション間学習がある**。有効化すると、Codex は**適格な過去チャットから有用なコンテキストをローカルメモリファイルに変換**する。アクティブ / 短命なセッションはスキップし、**生成されたメモリフィールドからシークレットを秘匿**し、チャット終了直後ではなく**バックグラウンドで更新**する（進行中の作業を要約しないよう十分アイドルになるまで待つ）。**Codex のレート制限残量が閾値を下回るとバックグラウンドパスをスキップ**する点は Claude 側にない挙動 |
| `MEMORY.md`（＋インデックス） | **`$CODEX_HOME/memories_v2/`（新規ホーム既定）/ `$CODEX_HOME/memories/`（v1）** | **ファイル構造は非互換**。Claude 側は「1ファイル1事実＋`MEMORY.md` インデックス」で**人が読み書きする前提**なのに対し、**Codex 側は「生成された状態（generated state）」であり公式が「手で編集することを主たる制御面にするな」と明記**している。トラブルシュート時や Codex ホームを共有する前の点検には読んでよい。移行期は新規プロファイルでも `memories/` から読み `memories_v2/` の両方に書くことがある |
| `/memory` コマンド | **`/memories`** | ChatGPT デスクトップアプリと Codex TUI で**現在のチャットのメモリ挙動を制御**（既存メモリを使うか / このチャットを将来のメモリ生成に使うか）。**チャット単位の選択はグローバル設定を変えない** |
| （設定による無効化） | `memories.use_memories = false` / `memories.generate_memories = false` | 前者は**既存メモリの注入を止める**、後者は**新規スレッドをメモリ生成の入力にしない**。両者は独立 |
| （MCP 利用時の除外） | **`memories.disable_on_external_context = true`** | **Claude 側に相当機能なし**。MCP ツール呼び出し・Web 検索・ツール検索を使ったスレッドをメモリ生成から除外する。**MCP 多用ハーネスでのメモリ汚染対策として Codex 固有の強み** |
| サブエージェントメモリ（`memory` フロントマター） | **対応なし** | Codex のメモリはスレッド単位であり、サブエージェントごとの独立メモリという概念はない |

詳細キー（`memories.version` / `dual_write` / `consolidation_model` 等）は [specs/codex/configuration.md §1.4.5](../specs/codex/configuration.md) を参照。

### 9.1 メモリ運用の設計差

**「メモリがあるか」ではなく「メモリを何として扱うか」が違う**。

| 観点 | Claude Code | Codex CLI |
|:--|:--|:--|
| 既定 | **オン**（`MEMORY.md` 自動生成） | **オフ**（`[features] memories = true` が必要） |
| 人による編集 | **前提**（1ファイル1事実、`MEMORY.md` に索引行） | **非推奨**（generated state 扱い） |
| 指示としての強さ | **v2.1.348 以降「厳守すべき指示としては提示されない」**（厳格なルールは `CLAUDE.md` へ） | ドキュメント上そもそも「指示」ではなく「過去の文脈の持ち越し」 |
| 除外制御 | チャット単位の制御は限定的 | `/memories` でチャット単位、`disable_on_external_context` で外部コンテキスト単位 |

**両者に共通する設計上の結論**: **運用ルール・行動規則をメモリに書かせる設計は、どちらのプラットフォームでも成立しない**。Claude なら `CLAUDE.md` / `rules`、Codex なら `AGENTS.md` / `developer_instructions` に置くこと。

メモリを使わない場合の代替策:

1. `AGENTS.md` にプロジェクト固有の知識・慣習を詳細に記述
2. セッション履歴の `resume` 機能でコンテキストを引き継ぐ
3. `/compact` でコンテキストを圧縮しつつ重要情報を保持

---

## 10. 環境変数

| Claude Code | Codex CLI | 備考 |
|:--|:--|:--|
| `ANTHROPIC_API_KEY` | `OPENAI_API_KEY` | プロバイダーが異なる |
| `ANTHROPIC_MODEL` | `--model` フラグ or `config.toml` | Codex は環境変数でのモデル指定なし |
| `ANTHROPIC_DEFAULT_MODEL` | `config.toml` の `model` | Claude 側は「ユーザーの `/model` 選択を上書きしない既定値」（v2.1.236）。Codex には同等の階層がなく `config.toml` の `model` が最も近い（`--model` フラグで都度上書き） |
| `CLAUDE_CODE_USE_BEDROCK` | `model_provider` 設定 | Codex は `model_provider` で統一管理 |
| `CLAUDE_CODE_DISABLE_AUTO_MEMORY` | **`memories.use_memories = false` / `memories.generate_memories = false`（config.toml）** | **2026-12-20 巡回で訂正**（従来「Codex にメモリなし」としていたのは誤り）。環境変数ではなく TOML 設定。注入の停止と生成の停止が別キーに分かれている分、Codex 側のほうが粒度が細かい |
| `MCP_TIMEOUT` | `startup_timeout_sec` / `tool_timeout_sec` | Codex は TOML 設定で個別制御 |
| `MAX_MCP_OUTPUT_TOKENS` | **`tool_output_token_limit`（部分対応）** | **2026-12-22 訂正（従来「対応なし。Codex に相当設定なし」としていた）**: Codex の `tool_output_token_limit` は**個々のツール / 関数出力を履歴に保存する際のトークン予算**で、MCP 専用ではなく**全ツール出力が対象**。「MCP だけ絞る」はできないが「ツール出力のトークン予算を設ける」という目的は果たせる |

---

## 11. その他の機能

| Claude Code | Codex CLI | 備考 |
|:--|:--|:--|
| プロファイル | プロファイル（**`~/.codex/<name>.config.toml`**。`--profile <name>` で切替） | **2026-12-31 巡回で訂正**（従来「プロファイル (`[profiles.*]`)」＝同等としていた）。**`[profiles.*]` テーブルは 0.134.0 で読まれなくなった。** かつ **Codex 側のプロファイルはユーザーレベル専用**（`profiles` はプロジェクトローカル設定の無視キー）で、**プロジェクト設定より優先順位が低い**。**「ハーネスが配れる設定」としては Claude 側と対応しない** |
| プラグインシステム | **あり（ChatGPT / Codex 共通のプラグインディレクトリ）** | **2026-12-25 巡回で訂正（従来「対応なし。Codex にプラグイン概念なし」としていたが誤り）**: プラグインは**スキルと MCP サーバーをまとめた再利用可能なワークフロー**で、ChatGPT と Codex は**単一の universal plugin directory を共有**する。**Codex CLI にもプラグインブラウザがある**（Codex 環境向け）。**ただし提供面が割れている** — ChatGPT は web / デスクトップ / モバイル、Codex は**ChatGPT デスクトップアプリ**、Codex CLI はプラグインブラウザのみ、**IDE 拡張は非対応**。`Desktop only` 印のプラグインは web で発見できてもインストール・利用にデスクトップアプリが要る。**2026-12-20 巡回で「プラグインは Claude 固有」を誤りと記録しながら、訂正したのは別ファイルだけでこの行は残っていた**（「訂正は1ファイルで閉じない」の4例目） |
| デスクトップアプリ連携 (`/desktop`) | `codex app`（macOS のみ） | 部分的対応 |
| IDE連携 (`/ide`) | IDE拡張（設定共有） | Codex は IDE と設定ファイルを共有 |
| Web検索 | `web_search` 設定 | **2026-12-22 訂正**: Codex は **`disabled` / `cached` / `indexed` / `live` の4段階**（管理側の `allowed_web_search_modes` が許す値も同じ4値。`disabled` は常に許可され、空リストは実質 `disabled` のみ）。従来「3段階」としていたのは誤り |
| `codex exec`（非対話モード） | Claude は `claude -p` | 両方ともパイプライン実行をサポート |
| Codex Cloud | **クラウドセッション／クラウド環境**（claude.ai/code、`/schedule` のクラウドエージェント、Remote Control） | **2027-01-01 巡回で訂正**（従来「Claude にはなし → Codex 固有」としていたが誤り）。Claude Code にもリモート実行の面があり、本 specs の 8 ファイルがクラウドセッションの挙動を扱っている（リポジトリ設定の読み込み範囲が対話セッションと異なる点など）。**ただし同等ではない**: Claude 側のクラウドはセッション単位の実行環境で、`.claude/settings.json` の権限ルール・hooks・`env` が**プロジェクト経由のクラウドスレッドでは適用されない**等の制約がある。「どちらにも無い」ではなく「**制約の形が違う**」として変換すること |
| OpenTelemetry 監視 | **`OTEL_*` 環境変数群 ＋ `otelHeadersHelper`（管理）** | **2027-01-01 巡回で訂正**（従来「Claude にはなし → Codex 固有」としていたが誤り。**反証は `specs/claude/configuration.md` に 12 件以上の `OTEL_*` キーとして載っており、外部取得は不要だった**）。Claude Code は `OTEL_EXPORTER_OTLP_*` / `OTEL_LOGS_EXPORTER` / `OTEL_LOG_SYSTEM_PROMPTS` / `OTEL_LOG_USER_PROMPTS` / `OTEL_LOG_ASSISTANT_RESPONSES` / `OTEL_LOG_TOOL_NAMES` / `OTEL_LOG_TOOL_DETAILS` / `OTEL_LOG_RAW_API_BODIES` / `OTEL_LOG_MANAGED_SETTINGS` / `OTEL_CONTENT_MAX_LENGTH` 等を持つ。**変換の要点は「有無」ではなく設定面の違い**: Claude は**環境変数**中心（`env` ブロックの OTEL エクスポータ変数は project / local 設定からは効かない）、Codex は**`[otel]` テーブル**中心。Codex 側には `otel.log_guardian_assessments`（自動承認レビューの判断理由を OTLP に出す。既定 `false`、1件 64 KiB 上限、**レビュー理由は機微情報を含みうる**）という Claude 側に対応物のないキーがある |
| シェル環境ポリシー | **`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` ＋ `sandbox.credentials.envVars`** | **2027-01-01 巡回で訂正**（従来「Claude にはなし → Codex 固有」としていたが誤り。**反証は `specs/claude/configuration.md:843` と `sandbox.credentials.envVars` の行に載っており、外部取得は不要だった**）。**ただし機構の性格が逆なので、そのままの移植はできない** — 下表を参照 |

> **【2027-01-01 巡回で新規収載。サブプロセスへの環境変数の渡し方は、両者で既定の向きが逆】**
>
> | 観点 | Claude Code | Codex |
> |:--|:--|:--|
> | 既定の挙動 | **素のままでは除去しない。`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` を明示して初めて除去が働く** | **素のままでは除去しない**。`[shell_environment_policy] inherit = "all"`（既定）で全継承し、**`ignore_default_excludes` の既定 `true` が自動フィルタを無効にしている** |
> | 判定方法 | **変数名 ＊および値の形** で認証情報を認識（`DATABASE_URL` のようにパスワードを含む値も除去。`PIP_INDEX_URL` 等は URL を残してユーザー名・パスワードだけ削る） | **変数名のパターンのみ**（`KEY` / `SECRET` / `TOKEN` を含む名前、および `[shell_environment_policy.filters]` の明示パターン） |
> | 意図的な例外 | `GITHUB_TOKEN` / `GH_TOKEN` 等は **`gh` を壊さないため残す**（＝ scrub を有効にしても GitHub トークンは subprocess から読める。狭い `permissions` と併用すること）。`HTTP_PROXY` / `HTTPS_PROXY` も URL 内の認証情報ごと残す | 例外の作り方は `filters` の `include`（allowlist）。ただし **include は既に除外された変数を復活させない** |
> | 粒度の細かい制御 | `sandbox.credentials.envVars`（変数単位に `deny` / `mask`、`injectHosts`、`extract`、`decode: "jwt"` 等） | `filters` のパターン、`set` による明示上書き |
> | 副作用 | Linux では **Bash subprocess を独立 PID 名前空間で動かす**ため `ps` / `pgrep` / `kill` がホストのプロセスを見られなくなる。Linux / WSL2 では**サンドボックスの既定の認証情報隠蔽が無効化される** | `experimental_use_profile = true` でユーザーのシェルプロファイル経由の実行になる（既定 `false`） |
>
> **ハーネス設計上の注意**: **どちらも「何もしなければ機微な環境変数はそのまま子プロセスに渡る」**。Claude 側は `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` を、Codex 側は **`ignore_default_excludes = false`**（名前が二重否定で紛らわしいが、**`false` にして初めて自動除外が働く**）を明示すること。
