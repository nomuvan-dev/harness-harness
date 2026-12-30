# 共通概念対照表

最終更新: 2026-12-19（巡回更新。**§4 権限管理の対照表を訂正**: Codex の `prefix_rule()` により個別許可・個別拒否が対応付く。ルールの CI 検証（`codex execpolicy check`）は Codex 固有の強みとして追加）

前回: 2026-08-20

Claude Code と Codex CLI が共有する概念の対照表。harness-harness による抽象化レイヤー設計の基盤とする。

---

## 1. 指示ファイル

両プラットフォームとも、Markdown ベースの指示ファイルでエージェントの振る舞いを制御する。

| 概念 | Claude Code | Codex CLI | 抽象化の方針 |
|:--|:--|:--|:--|
| **指示ファイル名** | `CLAUDE.md`（v2.1.277+ は `AGENTS.md` も直接読める） | `AGENTS.md` | `AGENTS.md` 単一ファイルで両対応が可能に。Claude 固有機能が必要な場合のみ両方を生成 |
| **ファイル形式** | Markdown | Markdown | 共通 |
| **プロジェクトスコープ** | `./CLAUDE.md`, `.claude/CLAUDE.md` | `./AGENTS.md` | 各プラットフォームの規約に従い配置 |
| **ユーザースコープ** | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` | ホームディレクトリの違いを吸収 |
| **ディレクトリ走査** | ルートから CWD へ、各階層を走査 | Git ルートから CWD へ、各階層を走査 | 同等の動作 |
| **サイズ目安** | 200行以下 | 32 KiB 以下 | 制約の厳しい方（200行）に合わせる |
| **インポート構文** | `@path/to/file` | なし | Claude 向けのみインポートを使用 |
| **上書きファイル** | なし | `AGENTS.override.md` | Codex 向けのみ override を使用 |
| **無効化** | `claudeMdExcludes` 設定 | `--no-project-doc` / `CODEX_DISABLE_PROJECT_DOC=1` | プラットフォーム別の無効化方法を提供 |
| **自動生成** | `/init` | `/init` | 共通のベースから各形式を生成 |

### 1.1 指示ファイル共通テンプレート戦略

```
project-root/
├── CLAUDE.md          # Claude 向け（@docs/shared-instructions.md をインポート）
├── AGENTS.md          # Codex 向け（内容を直接記述）
└── docs/
    └── shared-instructions.md  # 共通指示（両方の元ネタ）
```

共通指示を単一ソースに保持し、各プラットフォーム向けファイルを生成または同期するワークフローを推奨する。

> **v2.1.277 以降の新しい選択肢**: Claude Code は CLAUDE.md がないプロジェクトで `AGENTS.md` をプロジェクト指示として直接読むようになった（v2.1.281 以降は Bedrock / Vertex / Foundry・テレメトリ無効環境でも利用可）。シンプルなプロジェクトでは **`AGENTS.md` 1ファイルだけで Claude / Codex 両対応**が成立する。ただし注意点：
> - `CLAUDE.local.md` を置くと AGENTS.md が読まれなくなる（`claude-md-and-agents-md` 設定で両立可）
> - Claude は `AGENTS.override.md` / `AGENTS.local.md` を読まない（Codex 固有）
> - Claude 固有機能（`@` インポートの承認フロー、`.claude/rules/` 等）を使い込む場合は従来どおり CLAUDE.md 併用が有利
> - 多様性は善：単一ファイル運用と二重ファイル運用の両方を選択肢として残す

---

## 2. 設定ファイル

| 概念 | Claude Code | Codex CLI | 抽象化の方針 |
|:--|:--|:--|:--|
| **形式** | JSON (`settings.json`) | TOML (`config.toml`) | 抽象設定スキーマから各形式を生成 |
| **ユーザースコープ** | `~/.claude/settings.json` | `~/.codex/config.toml` | パスとフォーマットを変換 |
| **プロジェクトスコープ** | `.claude/settings.json` | `.codex/config.toml` | パスとフォーマットを変換 |
| **ローカルスコープ** | `.claude/settings.local.json` | なし | Claude 固有 |
| **システムスコープ** | Managed Policy | `/etc/codex/config.toml` | 各プラットフォームの管理方式に従う |
| **優先順位** | Managed > CLI > Local > Project > User | CLI > Profile > Project > User > System | 概念は同等。マージ戦略は異なる |
| **配列マージ** | 結合・重複排除 | 上書き | 挙動が異なる点に注意 |

---

## 3. MCP（Model Context Protocol）

両プラットフォームとも MCP をサポートし、外部ツール統合の主要手段として位置づけている。

| 概念 | Claude Code | Codex CLI | 抽象化の方針 |
|:--|:--|:--|:--|
| **プロトコルバージョン** | MCP 標準 | MCP 標準 | 共通 |
| **設定形式** | JSON (`.mcp.json` / `settings.json`) | TOML (`config.toml` の `[mcp_servers]`) | 同じサーバー定義を各形式に変換 |
| **STDIO トランスポート** | サポート | サポート | 共通。`command` + `args` は互換 |
| **HTTP トランスポート** | `--transport http` | `--url` / `url =` | 構文が異なるが概念は同等 |
| **SSE トランスポート** | サポート（非推奨） | 非サポート | HTTP に統一を推奨 |
| **WebSocket トランスポート** | サポート (`ws`) | 非サポート | Claude 固有 |
| **環境変数展開** | `${VAR}`, `${VAR:-default}` | TOML 内の `env` セクション | 記法が異なる |
| **CLI 管理** | `claude mcp add/list/get/remove` | `codex mcp add/list/get/remove` | コマンド構造が同等 |
| **TUI 確認** | `/mcp` | `/mcp` | 同等 |
| **OAuth 認証** | `/mcp` 経由 | `codex mcp login` | UI が異なるが機能は同等 |
| **サーバーモード** | 非サポート | `codex mcp-server`（0.149.1 で非推奨）→ `codex app-server` | Codex 固有。Claude Code から Codex を呼ぶ場合は公式プラグイン [codex-plugin-cc](https://github.com/openai/codex-plugin-cc) |

### 3.1 MCP サーバー定義の共通スキーマ

抽象化レイヤーで以下の共通スキーマを定義し、各プラットフォーム向けに変換する:

```yaml
# 共通 MCP サーバー定義（harness-harness 抽象スキーマ）
servers:
  github:
    transport: http
    url: "https://api.githubcopilot.com/mcp/"
    auth:
      type: bearer
      env_var: GITHUB_TOKEN
  playwright:
    transport: stdio
    command: npx
    args: ["-y", "@playwright/mcp@latest"]
```

---

## 4. 権限管理

| 概念 | Claude Code | Codex CLI | 抽象化の方針 |
|:--|:--|:--|:--|
| **権限モデル** | ツール単位の細粒度制御 | **ポリシーベースの段階制御 ＋ コマンドプレフィックス単位の `.rules`** | 抽象レイヤーでは「安全度レベル」として統一。**2026-12-19 更新**: Codex の `prefix_rule()`（[specs/codex/configuration.md](../specs/codex/configuration.md) §5.5）により、個別許可・個別拒否も表現できるようになった（従来「粒度が異なる」で片付けていた部分が対応付く） |
| **デフォルト動作** | 確認あり | `on-request`（確認あり） | 同等 |
| **全許可** | `permissions.allow: ["Bash(*)"]` 等 | `approval_policy = "never"` | 概念は同等。非推奨 |
| **全バイパス** | `bypassPermissions` | `--yolo` | 両方とも非推奨 |
| **読み取り専用** | `permissions.allow: ["Read", "Grep", "Glob"]` | `sandbox_mode = "read-only"` ＋ `approval_policy = "on-request"` | 近い動作。**2026-12-28 巡回で訂正: `approval_policy = "untrusted"` は廃止**。`~/.codex/config.toml` の `[projects."<path>"] trust_level = "untrusted"` へ移行（`approval_policy` は明示しない）。**2026-12-30 巡回で追補: この移行先には但し書き3点がある**（①`approval_policy` を明示すると `trust_level` が効かない ②managed `allowed_approval_policies` に `untrusted` が要る ③プロジェクトローカル設定が無効化される（**2026-12-31 巡回で射程を特定: `.codex/config.toml` だけでなくプロジェクトローカルの hooks と rules も読まれなくなる**。ユーザー／システム層は引き続き読まれる））。詳細は specs/codex/configuration.md §5.2 |
| **個別許可** | `permissions.allow: ["Bash(npm test)"]` | `prefix_rule(pattern = ["npm","test"], decision = "allow")`（`/permissions` の TUI 許可も `~/.codex/rules/default.rules` へ書き込まれる） | **2026-12-19 更新**: 対応付く。Claude は「ツール名＋入力パターン」、Codex は「`execvp` 引数リストのプレフィックス」が単位 |
| **個別拒否** | `permissions.deny: [...]` | `prefix_rule(..., decision = "forbidden")` | **2026-12-19 訂正（従来「なし。Claude 固有」としていた）**。最も厳しい決定が勝つ（`forbidden` > `prompt` > `allow`） |
| **ルールの検証** | **部分的にあり**（2026-12-28 巡回で訂正。従来「なし」は言いすぎだった）: `claude doctor` が **settings から拒否されたエントリを列挙**するので**書式・キー名の妥当性までは検証できる**。ただし**「このコマンドが許可されるか」という実挙動の判定を事前に試す公式コマンドはなく**、そこは `/permissions` 等で実際に動かして確かめるしかない | **`codex execpolicy check --rules <file> -- <cmd>`** ＋ ルール内の `match` / `not_match` | **Codex 固有の強み**。ハーネスが配る権限ルールを CI で回帰テストできる。**さらに 2026-12-28 巡回で `codex sandbox <platform>`（別名 `codex debug`。`codex sandbox seatbelt` / `codex sandbox landlock`）を収載** — ルール定義の静的検証（`execpolicy check`）に加えて**サンドボックス境界の実挙動**を、タスクを走らせずに検証できる（macOS は `--log-denials` で拒否を出せる）。Claude Code 側にこの二段構えに相当するものはない。**ただし 2026-12-28 巡回で判明した重要な限定**: `codex exec --ignore-rules` を付けると**その実行に限り `.rules` を一切読み込まない**ため、**CI で回帰テストした `.rules` は呼び出し側が1フラグで無効化できる**。`.rules` の検証可能性は「配った内容が意図どおりか」を保証するだけで、「実行時に必ず適用される」ことは保証しない（`--ignore-user-config` / `--dangerously-bypass-approvals-and-sandbox` も同様）。**Codex の強みを設計に織り込むときは、フラグを起動側で塞ぐ前提とセットにすること** |
| **TUI 設定** | `/permissions` | `/permissions` | 同等 |
| **ファイルパス単位の許可／拒否** | `permissions.allow` / `deny` の `Read(...)` / `Edit(...)` ルール、`permissions.blockReadsOutsideWorkingDirectories` | **権限プロファイル `[permissions.<name>.filesystem]`**（パス → `read` / `write` / `deny`、サブパスマップ、`:workspace_roots`） | **2026-12-31 巡回で新規追加。従来この行は存在せず、Codex 側のファイルパス権限は `sandbox_mode` としか対応付けていなかった**。**構造的には権限プロファイルのほうが Claude の `permissions` に近い**（どちらも「パス／対象 → 許可・拒否」の宣言で、**より狭い `deny` が広い許可に勝つ**点まで共通）。Codex 側は 22 エントリの完全な仕様を持つ（specs/codex/configuration.md §5.3） |

> **【2026-12-31 巡回で新規収載。Codex 側には排他な2系統があり、混ぜてはならない】** Codex のローカル権限には **①レガシーの `sandbox_mode` ＋ `[sandbox_workspace_write]`** と **②権限プロファイル（`default_permissions` ＋ `[permissions.<name>]`）** の2系統があり、**公式は「どちらか一方を使い、両方は使うな」と明記している**（`config-reference.md` の `default_permissions`: *"Don't combine with `sandbox_mode` or `[sandbox_workspace_write]`"*）。
>
> **この mapping は長く①だけを Claude の `permissions` 対応物として書いてきた**が、**Claude の `permissions.allow` / `deny` に構造が対応するのは②のほう**である。変換するときは:
>
> - **Claude の `permissions` が「ツール単位の粗い許可」で足りるなら** → Codex は①（`sandbox_mode`）で足りる。既存の記述どおり
> - **Claude の `permissions` が「パス単位の deny」を含むなら**（`.env` の読み取り禁止など） → Codex は②の `[permissions.<name>.filesystem]` に写すこと。①には**パス単位の deny を表現する手段がない**
> - **両方を書いた `config.toml` を生成してはならない**

> **【同じく 2026-12-31 巡回で収載。ネットワーク側の罠】** Codex のドメイン allowlist は **`[features] network_proxy = true` が無いと一切効かない**。`permissions.<name>.network.enabled = true` は**プロキシを起動しないため、プロキシ不在ならコマンドはドメイン制限なしに直接接続できる**。逆にプロキシ稼働下で `allow` エントリが1つも無ければ**全ドメインがブロックされる**。**Claude 側の `sandbox.network.allowedDomains` は「サンドボックス設定を書けば効く」のに対し、Codex 側は「プロキシ機能の有効化」という別のスイッチとセット**という非対称がある（specs/codex/configuration.md §5.3.3）。

> **【2026-12-27 巡回で新規収載。両プラットフォーム共通の構造的な穴】ファイル権限は「エージェントのツール / サンドボックス化コマンド」までしか届かず、MCP サーバーは両方で境界の外にある**
>
> 今回、**Claude Code と Codex CLI の公式本文が、それぞれ独立に同じ限界を明文化していることが確認できた**。これは片方の癖ではなく**MCP というアーキテクチャに由来する共通の穴**なので、両ハーネスに同じ対策を入れる必要がある。
>
> | | Claude Code | Codex CLI |
> |:--|:--|:--|
> | **効かない範囲** | `Read` / `Edit` の deny ルールと `permissions.blockReadsOutsideWorkingDirectories` は、**MCP サーバーがサーバー側プロセスで自ら開くファイル**には効かない（`permissions` 本文 §Limit file access through MCP servers） | 権限プロファイルが支配するのは**自マシンで動くサンドボックス化コマンド**のみ。**MCP サーバー・コネクタ・ブラウザ / Computer Use・Codex cloud は「それぞれ独自の制御」を使う**と明記（`permissions` 本文 §What profiles control） |
> | **ネットワーク側も同様** | — | **ネットワークプロキシはサンドボックス内のローカルコマンドの通信しかフィルタしない**。**MCP サーバー（ローカル・リモートとも）は自前のプロセス / トランスポートを使うため、プロファイルのドメイン allowlist が適用されない**（§What the network proxy does not control） |
> | **公式が示す統制点** | ①`mcp__*__<tool>` の deny（**サーバー名を書かない**）②`ReadMcpResourceTool` の deny ③PreToolUse の command フック＋`"onFailure": "block"` ④managed MCP allowlist | `mcp_servers` 設定と**管理側のサーバー allowlist** |
>
> **ハーネス設計への含意**: 「`.env` を `Read` deny / `denyRead` で塞いだから機密は守られている」は**どちらのプラットフォームでも成り立たない**。**MCP サーバーを1つでも入れるハーネスは、ファイル権限ルールとは別に「どのサーバーを動かすか」を allowlist で閉じること**が、両プラットフォーム共通の必須手当てになる。詳細は [specs/claude/mcp.md](../specs/claude/mcp.md) の該当節と [specs/codex/configuration.md](../specs/codex/configuration.md) を参照。
>
> なお Codex 側は **`tools.web_search.allowed_domains` も「検索結果のフィルタであってコマンドのネットワークアクセスではない」**と同じ節で明記しており、**「ドメインを書く設定」が3種類（権限プロファイルのネットワークルール / `tools.web_search.allowed_domains` / コネクタ側設定）あって互いに無関係**である点も混同しやすい。

### 4.1 安全度レベルの統一マッピング

| 抽象レベル | Claude Code | Codex CLI | 説明 |
|:--|:--|:--|:--|
| `strict` | `permissions.allow: ["Read", "Grep", "Glob"]` | `sandbox_mode = "read-only"` ＋ `approval_policy = "on-request"`（**2026-12-30 巡回で訂正: 従来ここに併記していた「より厳しくするなら `trust_level = "untrusted"`」は削除。`on-request` の明示がプロジェクト由来ポリシーを上書きするため打ち消し合う**） | 読み取りのみ自動、他は全て確認。**2026-12-28 巡回で訂正: `approval_policy = "untrusted"` は廃止**。`~/.codex/config.toml` の `[projects."<path>"] trust_level = "untrusted"` へ移行（`approval_policy` は明示しない）。**2026-12-30 巡回で追補: この移行先には但し書き3点がある**（①`approval_policy` を明示すると `trust_level` が効かない ②managed `allowed_approval_policies` に `untrusted` が要る ③プロジェクトローカル設定が無効化される（**2026-12-31 巡回で射程を特定: `.codex/config.toml` だけでなくプロジェクトローカルの hooks と rules も読まれなくなる**。ユーザー／システム層は引き続き読まれる））。詳細は specs/codex/configuration.md §5.2 |
| `standard` | デフォルト | `approval_policy = "on-request"` | 書き込み・コマンド実行に確認 |
| `permissive` | 主要ツールを `allow` に追加 | `approval_policy = "never"` + サンドボックス | 確認なし（サンドボックスで保護） |
| `unrestricted` | `bypassPermissions` | `--yolo` | 全制限解除（非推奨） |

---

## 5. サンドボックス

| 概念 | Claude Code | Codex CLI | 抽象化の方針 |
|:--|:--|:--|:--|
| **読み取り専用** | サンドボックス設定 | `sandbox_mode = "read-only"` | 同等 |
| **ワークスペース書き込み** | デフォルト動作 | `sandbox_mode = "workspace-write"` | 同等 |
| **無制限** | サンドボックス無効化 | `sandbox_mode = "danger-full-access"` | 同等（非推奨） |
| **macOS 実装** | Apple Seatbelt | Apple Seatbelt | 同じ OS 機構 |
| **Linux 実装** | サンドボックス | bubblewrap + seccomp | OS レベルは異なる可能性あり |
| **ネットワーク制御** | **`sandbox.network.*`（9キー）** | `network_access = true/false` ＋ 権限プロファイルのネットワークルール / `[network_proxy]` | **2026-12-29 巡回で訂正（従来「Claude: なし / Codex の方が細かい」は二重に誤り）**: Claude は `allowedDomains` / `deniedDomains` / `strictAllowlist` / `allowLocalPorts` / `allowLocalBinding` / `allowUnixSockets` / `allowAllUnixSockets` / `allowMachLookup` / `tlsTerminate` を持つ。**`network_access` 単体との比較ならドメイン粒度を持つ Claude 側が細かい**。ただし **Codex は `[network_proxy]`（9設定）と権限プロファイルのネットワークルールを併せ持つ**ので、「どちらが細かい」ではなく**層が違う**（Claude はサンドボックス設定に集約、Codex は権限プロファイル／プロキシに分散）と読むこと。**`sandbox.network.*` は macOS 限定のキーを多く含む点にも注意**（`allowUnixSockets` / `allowLocalBinding` / `allowLocalPorts` 等は Linux / WSL2 で無効または別キー） |
| **保護対象** | プロジェクト外ファイル | `.git`, `.agents/`, `.codex/` + プロジェクト外 | 保護範囲が若干異なる |

---

## 6. モデル設定

| 概念 | Claude Code | Codex CLI | 抽象化の方針 |
|:--|:--|:--|:--|
| **モデル指定** | `model` 設定 / `ANTHROPIC_MODEL` / `/model` | `model` 設定 / `--model` / `/model` | キー名は同じ。値は異なる |
| **推論レベル** | `effortLevel`（`low`/`medium`/`high`/`xhigh`）＋ **v2.1.251 以降はモデル別の `modelSettings`**（`/effort` の保存先。同一ファイル内では `effortLevel` より優先） | `model_reasoning_effort` (`minimal`〜`xhigh`)＋**非対話では `codex exec --effort` / `codex review --effort`（0.180.0+）** | レベル名の変換が必要。Codex にはモデル別保存の相当機能が無いため、変換時は `effortLevel`（全モデル共通の既定）側を写像元にする。**2026-12-24 巡回で追記**: **非対話実行での1回限りの推論レベル指定は、0.180.0 までは `-c model_reasoning_effort=...` の設定上書きかプロファイル切替しか手段がなかったが、`--effort` フラグが入って両者が揃った**。Claude 側の対応物は `--agents` JSON の `effort` と `CLAUDE_CODE_SUBAGENT_EFFORT`。**ただし Codex の `--verbosity` / `--reasoning-summary` はローカル実行限定**で、Claude 側に直接の相当物はない |
| **プロバイダー** | Anthropic / Bedrock / Vertex | OpenAI / Azure / OpenRouter / Gemini / 他 | プロバイダーごとの認証設定が異なる |
| **拡張思考** | `alwaysThinkingEnabled` | `model_reasoning_summary` | 概念は近いが制御方法が異なる |

### 6.1 推論レベル対応表

| 抽象レベル | Claude Code | Codex CLI |
|:--|:--|:--|
| 最小 | `effortLevel: "low"` | `model_reasoning_effort = "minimal"` |
| 低 | `effortLevel: "low"` | `model_reasoning_effort = "low"` |
| 中 | `effortLevel: "medium"` | `model_reasoning_effort = "medium"` |
| 高 | `effortLevel: "high"` | `model_reasoning_effort = "high"` |
| 最大 | `effortLevel: "high"` + `alwaysThinkingEnabled: true` | `model_reasoning_effort = "xhigh"` |

---

## 7. セッション管理

| 概念 | Claude Code | Codex CLI | 抽象化の方針 |
|:--|:--|:--|:--|
| **セッション再開** | `/resume`, `claude --resume` | `/resume`, `codex resume` | 同等 |
| **セッション分岐** | `/branch` (`/fork`) | `/fork`, `codex fork` | 同等 |
| **新規セッション** | `/clear` (`/new`) | `/new`, `/clear` | 同等 |
| **コンパクション** | `/compact` | `/compact` | 同等 |
| **非対話実行** | `claude -p "タスク"` | `codex exec "タスク"` | コマンド構文が異なる |
| **履歴永続化** | デフォルト有効（`cleanupPeriodDays` で保持期間制御） | `[history] persistence` (`default`/`none`) | Codex の方が明示的に無効化可能 |
| **エフェメラル実行** | なし | `--ephemeral` | Codex 固有 |
| **差分表示** | `/diff` | `/diff` | 同等 |

---

## 8. サブエージェント / マルチエージェント

| 概念 | Claude Code | Codex CLI | 抽象化の方針 |
|:--|:--|:--|:--|
| **サポート状況** | 正式機能 | **正式機能（`agents.enabled` は既定 `true`）** | **2026-12-22 訂正（従来「実験的機能 (`multi_agent = true`)」としていた）**。`features.multi_agent` の明示設定は 0.168.0+ で警告が出る旧キー |
| **ビルトインエージェント** | Explore, Plan, general-purpose, Bash | **`default` / `worker` / `explorer`** | **2026-12-22 訂正（従来「なし（実験的）」としていた）**。Claude の方が種類は多いが「組み込みエージェントが無い」のは誤り |
| **カスタム定義** | `.claude/agents/*.md` | **`~/.codex/agents/*.toml` / `.codex/agents/*.toml`** | **2026-12-22 訂正（従来「なし。Claude 固有」としていたが誤り）**。必須は `name` / `description` / `developer_instructions`。個人 / プロジェクトのスコープ分けも同型 |
| **モデル指定** | エージェントごとに設定可能 | **エージェントごとに設定可能**（`model` / `model_reasoning_effort` ＋ `[agents]` の既定値） | **2026-12-22 訂正（従来「不可。Claude 固有」としていたが誤り）**。解決順は spawn 明示値 → `[agents]` 既定 → 親継承で、エージェントファイルが最優先 |
| **ツール制限** | `tools` / `disallowedTools` フロントマター | **部分対応**（`features.*` の `false` 化と `skills.config`。**`sandbox_mode` / `approval_policy` / `mcp_servers` は上書き不可**） | **2026-12-22 訂正（従来「不可。Claude 固有」）**。**能力の削減はできるが、読み取り専用サンドボックスの付与はできない**のが本質的な差。Codex では親セッションの `sandbox_mode` で担保する |
| **バックグラウンド実行** | `background: true` / `Ctrl+B` | 実験的 (`/ps`) | 両方ある程度サポート |
| **永続メモリ** | `memory` フロントマター | なし | Claude 固有（**サブエージェント単位の**メモリ。Codex にもメモリ機構自体はあるがスレッド単位。2026-12-20 巡回で備考を明確化） |

---

## 9. Skills

> **2026-03-24 追加**: Codex CLI が Skills を正式サポート（stable）。両プラットフォームで SKILL.md フォーマットが共通となり、Skills は完全な共通概念となった。

| 概念 | Claude Code | Codex CLI | 抽象化の方針 |
|:--|:--|:--|:--|
| **スキルシステム** | 正式機能 | 正式機能（stable） | **共通** |
| **フォーマット** | SKILL.md（YAML フロントマター） | SKILL.md（YAML フロントマター） | 同一フォーマット。変換不要 |
| **プロジェクトスコープ** | `.claude/skills/` | `.agents/skills/`（**2026-03更新**: `.codex/skills/` から移行） | ディレクトリ名が異なる |
| **ユーザースコープ** | `~/.claude/skills/` | `$HOME/.agents/skills/`（**2026-03更新**: `~/.codex/skills/` から移行） | ディレクトリ名が異なる |
| **起動: コマンド** | `/skills` | `/skills` | 同等 |
| **起動: メンション** | `$` メンション | `$` メンション | 同等 |
| **起動: 暗黙マッチング** | サポート | サポート | 同等 |
| **`$ARGUMENTS` 変数** | サポート | **未確認** | Claude では確実にサポート |
| **`allowed-tools` フロントマター** | サポート | **なし** | **2026-12-25 巡回で確定（従来「未確認」）**: Codex のカスタムプロンプトのフロントマターは `description` と `argument-hint` のみで、ツール制限の口はない。Codex 側は `approval_policy` / サンドボックスで全体制御するしかない |
| **`context: fork` フロントマター** | サポート | **なし**（別機構のサブエージェントはある） | **2026-12-25 巡回で確定（従来「未確認」）**: カスタムプロンプトにフォーク実行の指定はない。Codex でサブエージェントに投げたい場合は `~/.codex/agents/*.toml` のカスタムエージェント（§サブエージェント）を使う別経路になる |
| **動的コンテキスト** | `` !`command` `` | **なし** | **2026-12-25 巡回で確定（従来「未確認」）**: Codex のカスタムプロンプトが解決するのはプレースホルダ（`$1`〜`$9` / `$ARGUMENTS` / 名前付き `$KEY` / `$$`）だけで、コマンド実行結果の埋め込みはない。事前にシェルスクリプトでコンテキストを生成して引数で渡すこと |
| **MCP 依存自動インストール** | デフォルト有効 | `skill_mcp_dependency_install = true`（stable） | 同等 |

### 9.1 Skills の抽象化方針

Skills は両プラットフォームで最も互換性の高い概念の一つ:

1. **SKILL.md の共有**: 同一の SKILL.md ファイルを `.claude/skills/` と `.agents/skills/` の両方に配置可能
2. **ディレクトリ名変換のみ**: 唯一の違いは親ディレクトリ名（`.claude/skills/` vs `.agents/skills/`）
3. **共通テンプレート**: `templates/shared/skills/` にスキルテンプレートを配置し、両プラットフォーム向けにコピーするだけで利用可能
4. **Codex のメタデータ拡張**: Codex は `agents/openai.yaml` で UI 表示設定・暗黙呼び出しポリシー・ツール依存を追加定義可能（Claude 側には対応なし）

---

## 10. Hooks / ライフサイクル制御

> **2026-03-24 更新**: Codex CLI が Hooks を実験的サポート開始。3 イベント・command ハンドラのみだが、共通概念として扱えるようになった。
> **2026-09-03 更新（Codex 0.153.0）**: `Interrupt` が公式 hooks ドキュメントに収載され、Codex の対応イベントは 12 種になった。
>
> **2026-11-09 更新**: Codex に診断専用の `PreModelRequest` / `PostModelRequest` が加わり 14 種に（Claude Code に対応イベントなし）。
> **2026-08-20 更新（Codex 0.148.0）**: Codex が 11 イベント・`mcp_tool` ハンドラ・非同期実行に対応。イベント構造（イベント → matcher グループ → ハンドラ配列）も Claude と同型になり、**Hooks は「Claude 固有」から「ほぼ共通概念」へ格上げ**された。

| 概念 | Claude Code | Codex CLI | 抽象化の方針 |
|:--|:--|:--|:--|
| **フックシステム** | 包括的なイベント駆動フック（17+ イベント） | 12 イベント（0.150.0+） | 共通イベントを抽象化。差分は通知系・UI 系のみ |
| **設定形式** | JSON (`"hooks"` オブジェクト) | JSON (`.codex/hooks.json`) または TOML (`[[hooks.<Event>]]`) | `hooks.json` 同士なら構造は同型。TOML 側のみ形式変換 |
| **構造** | イベント → matcher グループ → ハンドラ配列 | 同一（0.148.0+） | **共通**。3階層構造をそのまま抽象スキーマにできる |
| **有効化** | デフォルト有効 | デフォルト有効（0.124.0+） | **共通**（0.123.0 以前は `codex_hooks` フラグが必要） |
| **SessionStart / Stop / UserPromptSubmit** | サポート | サポート | **共通** |
| **SessionEnd** | サポート | サポート（0.148.0+） | **共通**。Codex は既定タイムアウト 1 秒 |
| **PreToolUse / PostToolUse** | サポート | サポート（0.148.0+） | **共通**。matcher のツール名変換が必要 |
| **PreCompact** | サポート | サポート（0.148.0+） | **共通**。matcher は `manual` / `auto` |
| **PostCompact** | なし（`SessionStart` の compact source） | サポート（0.148.0+） | Codex 固有。Claude 側は compact 後の `SessionStart` に写す |
| **SubagentStart** | なし | サポート（0.133.0+） | Codex 固有 |
| **SubagentStop** | サポート | サポート（0.133.0+） | **共通** |
| **PermissionRequest** | サポート | サポート（0.148.0+） | **共通**（2026-12-13 巡回で訂正: Claude Code 側にも `PermissionRequest` は存在する。Claude 側は `hookSpecificOutput.decision` で allow / deny と `updatedInput` / `updatedPermissions` まで返せる点が差分） |
| **Interrupt** | サポート（v2.1.335+） | サポート（0.150.0+） | **共通**（2026-12-13 巡回で更新: Claude Code v2.1.335 で `Interrupt` が追加され、両者で中断を捕捉できるようになった）。入力で**人 / 他セッション / システムのどれが停止させたか**が分かる。Codex 側は既定タイムアウト 1 秒・上限 3 秒で、どちらも中断の阻止はできない |
| **PreSkillShellCommand** | サポート（v2.1.332+） | なし | **Claude 固有**（2026-12-13 巡回で追加）。スキル / コマンドのインライン shell コマンドをロード時に拒否する。Codex 側の代替は `PreToolUse` ＋ `onFailure = "block"`（0.173.0+）でツール実行段階で止めること |
| **Notification 等の UI 系** | サポート | なし | Claude 固有 |
| **ハンドラ: Command** | サポート | サポート | **共通**。Codex は `commandWindows` で OS 分岐可 |
| **ハンドラ: mcp_tool** | **サポート** | サポート（0.148.0+） | **2026-12-25 巡回で訂正（従来「Claude はなし。Codex 固有」としていたが誤り）**: Claude Code も `type: "mcp_tool"` を持つ（`command` / `http` / `mcp_tool` / `prompt` / `agent` の5種のうちの1つ）。**共通**。ただし Claude 側は `SessionStart` / `Setup` が MCP サーバー利用可能化より前に発火するため、その回はスキップされる |
| **ハンドラ: HTTP** | サポート | なし | Claude 固有。Codex は `mcp_tool` または command + `curl` |
| **ハンドラ: Prompt / Agent** | サポート | 設定は受理されるが未実装 | Claude 固有 |
| **非同期実行** | **`"async": true`（command のみ）** | `async = true`（0.148.0+） | **2026-12-25 巡回で訂正（従来「Claude はなし（同期のみ）。Codex 固有」としていたが誤り）**: **共通**。どちらも async では決定・ブロック・書き換えができず（Claude は `decision` / `permissionDecision` / `continue` が無効、`Interrupt` では `async` 自体が無視）、**ガード用途に使えないという制約まで同じ**。Claude 側の完了後 `additionalContext` / `systemMessage` は次の会話ターンに届く |
| **ブロッキング制御** | 終了コード 2 でブロック | 終了コード 2 でブロック | **共通** |
| **Managed 限定化** | `allowManagedHooksOnly` | `requirements.toml` の `allow_managed_hooks_only` | **共通**。Codex は `config.toml` では効かない |

### 9.1 Hooks の抽象化方針

Hooks は Claude が先行し Codex が部分的に追随した領域。harness-harness の抽象化では:

1. **共通イベント活用**: `SessionStart` / `SessionEnd` / `Stop` / `UserPromptSubmit` / `PreToolUse` / `PostToolUse` / `PreCompact` / `SubagentStop` の 8 イベントが両プラットフォームで利用可能。抽象スキーマから各形式（JSON / TOML）に変換する
2. **ツール名の変換表を持つ**: `PreToolUse` / `PostToolUse` の `matcher` は両者でツール名が異なるため、抽象スキーマ側は論理名で持ち、変換時に実名へ展開する
3. **MCP 連携パターン**: 外部通知やバリデーションは MCP サーバーとして実装し、両プラットフォームから利用
4. **段階的移行**: Codex の Hooks が成熟するにつれ、ラッパースクリプトから Hooks ネイティブに移行する計画を持つ

### 9.2 Hooks 共通スキーマ例

```yaml
# harness-harness 抽象スキーマ
hooks:
  - event: SessionStart
    handler: command
    command: "python3 scripts/preflight.py"
  - event: UserPromptSubmit
    handler: command
    command: "python3 scripts/validate-prompt.py"
  - event: Stop
    handler: command
    command: "python3 scripts/postflight.py"
```

---

## 11. 非対話実行（CI/CD 統合）

| 概念 | Claude Code | Codex CLI | 抽象化の方針 |
|:--|:--|:--|:--|
| **基本コマンド** | `claude -p "タスク"` | `codex exec "タスク"` | 統一ラッパーで吸収 |
| **JSON 出力** | `--output-format json` | `--json` / `--experimental-json` | フラグ名が異なる |
| **stdin 入力** | `claude -p -` | `codex exec -` | 同等 |
| **セッションなし実行** | なし | `--ephemeral` | Codex 固有 |
| **出力保存** | リダイレクト | `--output-last-message <path>` | Codex の方が組み込みサポート |
| **Git リポジトリ外実行** | 可能 | `--skip-git-repo-check` | Codex はフラグが必要 |
| **画像添付** | サポート | `--image <path>` | 両方サポート |

### 10.1 CI/CD 統一パターン

```bash
#!/bin/bash
# harness-harness 統一実行ラッパー例
PLATFORM="${HARNESS_PLATFORM:-claude}"  # "claude" or "codex"
TASK="$1"

if [ "$PLATFORM" = "claude" ]; then
    claude -p "$TASK"
elif [ "$PLATFORM" = "codex" ]; then
    codex exec -a never -s workspace-write "$TASK"
fi
```

---

## 12. 機能対応サマリー

各概念の対応状況を一覧する。

| 共通概念 | Claude Code | Codex CLI | 互換性 |
|:--|:--|:--|:--|
| 指示ファイル | CLAUDE.md | AGENTS.md | 高（内容互換、名前変換のみ） |
| 設定ファイル | settings.json (JSON) | config.toml (TOML) | 中（形式変換 + キー名マッピング必要） |
| MCP | 包括的サポート | 基本サポート | 高（STDIO/HTTP は互換、スコープが異なる） |
| 権限管理 | 細粒度 | ポリシーベース | 低（抽象レベルでの統一が必要） |
| サンドボックス | サポート | サポート | 高（3段階モデルで統一可能） |
| セッション管理 | 包括的 | 包括的 | 高（コマンド名は異なるが機能は同等） |
| Hooks | 包括的（17+ イベント） | 11 イベント（0.148.0+） | **高**（構造が同型。共通 8 イベント。差分は通知系と Prompt/Agent ハンドラ） |
| サブエージェント | 正式機能 | 実験的 | 低（機能差が大きい） |
| Skills | 包括的 | 正式サポート（stable） | 高（SKILL.md フォーマット共通、ディレクトリ名変換のみ） |
| プロファイル | なし | **サポート（ただしユーザーレベル専用）** | **2026-12-31 巡回で限定を追記**。Codex 固有ではあるが、**`~/.codex/<name>.config.toml` にしか置けず**（`profiles` はプロジェクトローカルの無視キー）、**プロジェクト設定より優先順位が低い**。**「ハーネスが配れる仕組み」ではない**ため、Claude 側の欠如を埋める必要は薄い。Claude 側はエイリアスで代替 |
| 非対話実行 | サポート | 包括的 | 高（フラグ名変換で対応可能） |
| Web 検索 | **`WebSearch` ツール** | **`web_search`（`disabled` / `cached` / `indexed` / `live`）** | **高**（**2026-12-20 巡回で訂正。従来「Claude 側はなし」としていたのは誤り**）。Claude は `WebSearch` / `WebFetch` ツールと `permissions` の `WebFetch(domain:...)` ルールで制御。Codex は `web_search` の4モードと管理側の `allowed_web_search_modes`（`disabled` は常に許可）で制御。**Codex 側はキャッシュ利用 / インデックス利用 / ライブ取得を段階で選べる**のが差分。**2026-12-27 巡回で追補**: Codex 側は **`--yolo` など full access サンドボックス設定を使っていると既定が `cached` ではなく `live` に変わる**（＝ライブページ由来のプロンプトインジェクションに露出する）。**full access を使うハーネスは `web_search` を明示指定すること**。なお `tools.web_search.allowed_domains` は**検索結果のドメインフィルタ**であって、サンドボックスのネットワークドメイン規則ともコネクタ / MCP サーバーの制限とも別物 |
| メモリシステム | オートメモリ（既定オン、人が編集する前提） | **`[features] memories = true`（既定オフ、generated state 扱い）** | **中**（**2026-12-20 巡回で訂正。従来「Codex 側はなし」としていたのは誤り**）。双方に機構があるがファイル構造も編集方針も非互換。[claude-to-codex.md §9](claude-to-codex.md) 参照 |
| プラグイン | サポート（マーケットプレイス / `plugin.json`） | **サポート**（`codex plugin marketplace`、`marketplaces.*`、`plugins.<plugin>.*`、`/plugins`） | **中**（**2026-12-20 巡回で訂正。従来「Codex 側はなし」としていたのは誤り**）。双方にマーケットプレイス機構があり、**管理側の統制キーも対応する**（Claude の `pluginRedirects` ↔ Codex の `marketplaces.restrict_to_allowed_sources` / `allowed_sources`）。マニフェスト形式は非互換 |
