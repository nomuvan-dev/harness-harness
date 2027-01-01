# Codex CLI → Claude Code 変換ルール

最終更新: 2026-08-20

本ドキュメントは Codex CLI の各機能が Claude Code でどのように対応するかを定義する。

---

## 1. 設定ファイル

| Codex CLI | Claude Code | 備考 |
|:--|:--|:--|
| `config.toml` | `settings.json` | TOML → JSON 形式変換が必要 |
| `~/.codex/config.toml` | `~/.claude/settings.json` | ユーザーレベル設定 |
| `.codex/config.toml` | `.claude/settings.json` | プロジェクトレベル設定 |
| `/etc/codex/config.toml` | Managed Policy settings | システムレベル設定 |
| `AGENTS.md` | `CLAUDE.md`（v2.1.277+ は変換不要: CLAUDE.md がなければ `AGENTS.md` を直接読む） | 指示ファイル。v2.1.281 以降は Bedrock / Vertex / Foundry・テレメトリ無効環境でも直接読み込み可（v2.1.280 以前のそれら環境では変換 or インポートが必要） |
| `~/.codex/AGENTS.md` | `~/.claude/CLAUDE.md` | グローバル指示 |
| `AGENTS.override.md` | **対応なし** | 代替: CLAUDE.md の階層構造で優先度を制御。より具体的なスコープの CLAUDE.md が優先される |
| `project_doc_fallback_filenames` | **対応なし** | Claude は `CLAUDE.md` 固定。フォールバック名の設定なし |

### 1.1 変換ガイド: AGENTS.md → CLAUDE.md

> **v2.1.277+ ではまず「変換しない」選択肢を検討する**: Claude Code は CLAUDE.md がないプロジェクトで AGENTS.md をそのまま読む。AGENTS.md 単一運用で足りるなら変換不要。以下は Claude 固有機能を活用したい場合や、AGENTS.md 直接読み込みが使えない環境（v2.1.280 以前の Bedrock / Vertex / Foundry・テレメトリ無効環境、v2.1.277 未満）向けの手順。

- ファイル名を `AGENTS.md` から `CLAUDE.md` に変更する
- Claude は `@path/to/file` インポート構文をサポートするため、大きな AGENTS.md は分割して `@` で参照可能
- Claude の `.claude/rules/` ディレクトリを活用し、トピック別にルールファイルを分離できる
- サイズ制限: Codex は 32 KiB、Claude は 200行目安（ただしハード制限ではない）

### 1.2 変換ガイド: config.toml → settings.json

```
# Codex CLI (TOML)
model = "o4-mini"
approval_policy = "on-request"
model_reasoning_effort = "high"

# Claude Code (JSON)
{
  "model": "sonnet",
  "permissions.defaultMode": "default",
  "effortLevel": "high"
}
```

### 1.3 AGENTS.override.md の移行

Codex の `AGENTS.override.md` は同一ディレクトリの `AGENTS.md` を完全に上書きする機能。Claude Code には直接対応がないため:

1. override の内容を CLAUDE.md に統合する
2. `.claude/rules/` のパススコープルールで条件付き上書きを実現する
3. `.claude/settings.local.json` で個人レベルの上書きを行う

---

## 2. プロファイル

| Codex CLI | Claude Code | 備考 |
|:--|:--|:--|
| ~~`[profiles.*]` セクション~~ → **`~/.codex/<name>.config.toml`** | **直接対応なし** | 代替: 複数の `settings.local.json` を切り替えるスクリプト、または CLI フラグで個別指定。**2026-12-31 巡回で訂正: Codex 側の `[profiles.*]` テーブル自体が 0.134.0 で廃止**され、現行はプロファイル1つにつきファイル1つ（`--profile <name>`）。**ユーザーレベル専用でプロジェクトには同梱できず、プロジェクト設定に負ける**ため、ハーネス移植の観点では「Claude 側に対応なし」以前に**Codex 側もプロジェクト単位の仕組みではない** |
| `--profile fast` | `--model <model>` + 個別フラグ | Claude は個別パラメータをフラグで指定 |
| ~~`profile = "default"`~~ | **対応なし** | **2026-12-31 巡回で訂正: トップレベルの `profile = "<name>"` セレクタは 0.134.0 でサポートされなくなった**（Codex 側にも現存しない）。既定を固定したいなら起動側で `--profile <name>` を渡す。Claude はデフォルトプロファイル概念なし |

### 2.1 プロファイルの代替策

Claude Code にはプロファイル機能がないため、以下で代替する:

```bash
# シェルエイリアスで疑似プロファイルを実現
alias claude-fast="ANTHROPIC_MODEL=haiku claude"
alias claude-careful="claude"  # デフォルト設定を使用

# または settings.local.json を切り替えるスクリプト
#!/bin/bash
cp .claude/profiles/$1.json .claude/settings.local.json
echo "プロファイル '$1' を有効化しました"
```

---

## 3. 承認ポリシー・権限

| Codex CLI | Claude Code | 備考 |
|:--|:--|:--|
| `approval_policy = "on-request"` | `permissions.defaultMode` + `permissions.ask` | デフォルトの確認付き実行 |
| `approval_policy = "never"` | `bypassPermissions` モード | 両方とも非推奨 |
| ~~`approval_policy = "untrusted"`~~ → `[projects."<path>"] trust_level = "untrusted"` | `permissions.allow`（安全なもののみ） + `permissions.deny`（危険なもの） | Claude の方が細粒度で制御可能。**2026-12-28 巡回で訂正: `approval_policy = "untrusted"` は廃止**。`~/.codex/config.toml` の `[projects."<path>"] trust_level = "untrusted"` へ移行（`approval_policy` は明示しない）。**2026-12-30 巡回で追補: この移行先には但し書き3点がある**（①`approval_policy` を明示すると `trust_level` が効かない ②managed `allowed_approval_policies` に `untrusted` が要る ③プロジェクトローカル設定が無効化される（**2026-12-31 巡回で射程を特定: `.codex/config.toml` だけでなくプロジェクトローカルの hooks と rules も読まれなくなる**。ユーザー／システム層は引き続き読まれる））。詳細は specs/codex/configuration.md §5.2 |
| `--full-auto`（0.147.0 で削除） | **対応なし** | Codex 側は `--sandbox workspace-write` へ移行。Claude 代替: `permissions.allow` で必要なツールを個別許可 |
| `--approve-for-me`（0.147.0+） | `permissions.allow` + auto mode | 自動レビュー済み承認。Claude では allowlist と auto モードで近似 |
| `--yolo` | `bypassPermissions` | 両方とも全バイパス（非推奨） |
| `/permissions` | `/permissions` | 同等 |

### 3.1 承認ポリシー詳細変換

| Codex CLI | Claude Code 設定 |
|:--|:--|
| ~~`approval_policy = "untrusted"`~~ → `[projects."<path>"] trust_level = "untrusted"` | `"permissions.allow": ["Read", "Grep", "Glob"]` で安全なツールのみ許可。**2026-12-28 巡回で訂正: `approval_policy = "untrusted"` は廃止**。`~/.codex/config.toml` の `[projects."<path>"] trust_level = "untrusted"` へ移行（`approval_policy` は明示しない）。**2026-12-30 巡回で追補: この移行先には但し書き3点がある**（①`approval_policy` を明示すると `trust_level` が効かない ②managed `allowed_approval_policies` に `untrusted` が要る ③プロジェクトローカル設定が無効化される（**2026-12-31 巡回で射程を特定: `.codex/config.toml` だけでなくプロジェクトローカルの hooks と rules も読まれなくなる**。ユーザー／システム層は引き続き読まれる））。詳細は specs/codex/configuration.md §5.2 |
| `approval_policy = "on-request"` | デフォルト動作。必要に応じて `"permissions.allow": ["Bash(npm test)"]` で個別許可 |
| `approval_policy = "never"` | `"permissions.allow": ["Bash(*)", "Edit(*)", "Write(*)"]` で全許可（非推奨） |

---

## 4. サンドボックス

| Codex CLI | Claude Code | 備考 |
|:--|:--|:--|
| `sandbox_mode = "read-only"` | `sandbox.*` 設定 | Claude もサンドボックスをサポート |
| `sandbox_mode = "workspace-write"` | デフォルト動作 | Claude はプロジェクトディレクトリへの書き込みをデフォルト許可 |
| `sandbox_mode = "danger-full-access"` | `/sandbox` でサンドボックス無効化 | 両方とも非推奨 |
| `[sandbox_workspace_write] network_access = true` | **`sandbox.network.*`（9キー）** | **2026-12-29 巡回で訂正（従来「対応なし。Claude は細かい設定なし」は誤り。しかも向きが逆だった）**: Claude 側は `sandbox.network.allowedDomains` / `deniedDomains` / `strictAllowlist` / `allowLocalPorts` / `allowLocalBinding` / `allowUnixSockets` / `allowAllUnixSockets` / `allowMachLookup` / `tlsTerminate` を持つ。**Codex の `network_access` はサンドボックス内ネットワークの on/off を決める粗いブール**であり、**ドメイン単位の許可・拒否まで入れると細粒度は Claude 側が上**（Codex 側でドメインを絞るのは権限プロファイルのネットワークルールや `[network_proxy]`）。変換は `network_access = true` → 必要なドメインだけ `allowedDomains` に列挙するのが素直 |
| macOS: Apple Seatbelt | macOS: Apple Seatbelt | 同じ OS 機構を使用 |
| Linux: bubblewrap + seccomp | Linux: 同様のサンドボックス | プラットフォーム依存 |

---

## 5. Skills

> **2026-03-24 追加**: Codex CLI が Skills を正式サポート（stable）。

| Codex CLI | Claude Code | 備考 |
|:--|:--|:--|
| Skills (`SKILL.md`) | Skills (`SKILL.md`) | **直接対応**。フロントマター形式は同一 |
| `.agents/skills/<name>/SKILL.md`（**2026-03更新**: 旧 `.codex/skills/`） | `.claude/skills/<name>/SKILL.md` | ディレクトリ名が異なる |
| `$HOME/.agents/skills/`（**2026-03更新**: 旧 `~/.codex/skills/`） | `~/.claude/skills/` | グローバルスキルのパスも異なる |
| `/skills` コマンド | `/skills` コマンド | 同等 |
| `$` メンションでスキル参照 | `$` メンションでスキル参照 | 同等 |
| 暗黙マッチング | 暗黙マッチング | 同等 |
| バンドル: `skill-creator` | バンドル: `skill-creator` 相当 | 両方ともスキル作成を支援 |
| バンドル: `skill-installer` | バンドル: `skill-installer` 相当 | 両方ともスキルインストールを支援 |
| バンドル: `openai-docs` | **対応なし** | Codex 固有。代替: MCP 経由でドキュメント参照 |
| `skill_mcp_dependency_install` フラグ | デフォルト有効 | Claude はスキル依存 MCP の自動インストールがデフォルト |
| `skills.max_context_tokens`（初期リスト予算。既定 2% / 8,000 文字、上限 10,000 トークン） | **対応する設定キーなし** | **2026-12-14 巡回で追加**。Claude 側には初期スキルリストの明示的な予算設定がないため、**この設定は移行先で不要になる（捨ててよい）**。逆に Codex 側で予算のためにスキル数を絞っていた場合、Claude 側ではその制約が外れるので推薦スキルを増やす余地がある |
| `[[skills.config]]` / `[skills.bundled]` による無効化 | **対応する設定キーなし** | **2026-12-14 巡回で追加**。Claude 側の代替は該当スキルディレクトリの削除・移動、またはプラグイン単位での無効化（`/plugin`）。設定ファイル1行での個別 disable には相当しない |
| Record & Replay（ChatGPT デスクトップアプリ限定） | **対応なし** | **2026-12-14 巡回で追加**。Codex CLI 単体でも使えない機能なので、CLI ハーネスの変換では考慮不要 |

### 5.1 Skills 移行ガイド

Codex と Claude の Skills は SKILL.md フォーマットが共通のため、移行は容易:

1. `.agents/skills/`（旧 `.codex/skills/`）を `.claude/skills/` にコピー
2. `$ARGUMENTS` 変数展開は Claude でもサポート
3. Claude は `allowed-tools`, `context: fork`, 動的コンテキスト注入 (`` !`command` ``) など追加機能あり

---

## 6. Hooks

> **2026-03-24 追加**: Codex CLI が Hooks を実験的サポート開始。
> **2026-08-20 更新（Codex 0.148.0）**: 対応イベント 11 種・`mcp_tool` ハンドラ・`async` 実行に対応し、Claude との差が大きく縮まった。

| Codex CLI | Claude Code | 備考 |
|:--|:--|:--|
| `.codex/hooks.json` または `config.toml` の `[[hooks.<Event>]]` | `.claude/settings.json` の `"hooks"` | `hooks.json` を使えば構造は同型。`config.toml` 側は TOML array-of-tables への変換が必要 |
| 0.124.0+ デフォルト有効 | デフォルト有効 | 0.123.0 以前は `codex_hooks` フラグが必要だった |
| イベント → `matcher` グループ → `hooks` 配列 | 同一構造 | 3階層構造は共通 |
| `SessionStart` / `SessionEnd` / `Stop` / `UserPromptSubmit` | 同名イベント | **直接対応**（`SessionEnd` は 0.148.0+） |
| `PreToolUse` / `PostToolUse` / `PreCompact`（0.148.0+） | 同名イベント | **直接対応**。matcher のツール名を Claude 側の名称（`Bash` / `Edit` / `Write` 等）に読み替える |
| `PostCompact`（0.148.0+） | `SessionStart`（source `compact`） | Claude 側は compact 後の `SessionStart` で代替 |
| `SubagentStart` / `SubagentStop`（0.133.0+） | 同名イベント | **直接対応**（2026-12-13 巡回で訂正: Claude Code 側にも `SubagentStart` は存在する）。Claude 側の `SubagentStart` はサブエージェントの resume 時や、インプロセスのエージェントチームのチームメイトが新メッセージを処理するたびにも発火する点が差分 |
| `PermissionRequest`（0.148.0+） | 同名イベント | **直接対応**（2026-12-13 巡回で訂正）。Claude 側は `hookSpecificOutput.decision` で allow / deny に加え `updatedInput` / `updatedPermissions`（権限ルールの動的付与）まで返せる |
| `Interrupt`（0.150.0+） | `Interrupt`（**v2.1.335+**） | **直接対応になった**（2026-12-13 巡回で更新）。Claude 側は入力で**人 / 他セッション / システムのどれが停止させたか**が分かる。Codex 側のタイムアウトは既定 1 秒・上限 3 秒 |
| `onFailure = "block"`（0.173.0+） | `PreToolUse` の exit 2 / `decision: "deny"` | **直接対応になった**（2026-12-13 巡回で追加）。従来 Codex 側はフック失敗でもツールを通していたため「ブロックは Claude のみ」だったが、0.173.0 で同期ハンドラに `onFailure = "block"` が入り、`PreToolUse` 検査失敗でツール実行を止められるようになった。**ただし公式はいずれもガードレールであって完全な enforcement 境界ではないと位置づけている** |
| 11 イベント | 17+ イベント | 差分は主に通知系・UI 系（`Notification` 等） |
| `command` ハンドラ | `command` ハンドラ | 同等。Codex 固有の `commandWindows` は Claude 側ではラッパースクリプトへ寄せる |
| `mcp_tool` ハンドラ（0.148.0+） | **`type: "mcp_tool"`（同名・直接対応）** | **2026-12-25 巡回で訂正（従来「相当なし」としていたが誤り）**: Claude Code のフックにも `type: "mcp_tool"` が第一級のハンドラ種別として存在し（`type` の取りうる値は `command` / `http` / `mcp_tool` / `prompt` / `agent`）、**設定済み MCP サーバーのツールを呼ぶ**。`specs/claude/hooks.md` にも `PreModelSwitch` が `command` / `http` / `mcp_tool` のみを実行する旨が以前から書かれており、**自リポジトリ内で矛盾していた**。移行時の注意は「相当がない」ことではなく**発火タイミング** — `SessionStart`（`--continue` / `--resume` 含む）と全 `Setup` イベントは**セッションの MCP サーバーが使えるようになる前に発火するため、その回の `mcp_tool` フックはスキップされる**。以下は Codex 側の制約: 2026-09-01 に公式仕様が確定し、Codex 側は「エラー・サーバー不在ではブロックしない」「`SessionEnd` 非対応」「同期実行・ツール承認なし」。ブロックを期待する変換をしないこと |
| `async = true`（0.148.0+） | **`"async": true`（command ハンドラのみ）** | **2026-12-25 巡回で訂正（従来「相当なし。Claude のフックは同期実行」としていたが誤り）**: Claude Code にも `async` フィールドがあり、`true` で**ブロックせずバックグラウンド実行**する（`type: "command"` 限定、`Interrupt` では無視）。`specs/claude/hooks.md` の設定キー表にも以前から収載済みで、**自リポジトリ内で矛盾していた**。**両者の制約はよく似ている** — Claude 側も async では決定系フィールド（`decision` / `permissionDecision` / `continue`）が無効で、完了後の `additionalContext` / `systemMessage` は次の会話ターンに届く。したがって**どちらの方向でも、ブロックを伴うフックに `async` を付けてはならない**という原則は共通。以下は Codex 側の制約: **2026-12-15 巡回で制約を補足**: Codex のバックグラウンドフックは**ブロック・承認・書き換えが一切できない**ため、そもそも Claude 側の `PreToolUse` ブロック系フックの移行先にはならない（逆方向に変換する際も、ブロックを伴うフックに `async` を付けてはならない）。**1セッションあたり同時8件まで**、開始順と終了順は不一致、**セッション終了時に未完了分はキャンセルされ未配送出力は破棄**、**`SessionEnd` は常に同期** |
| `additionalContextLimit`（ハンドラ単位） | **相当なし** | **2026-12-15 巡回で追加**。Codex はモデルに見せるフック出力を**1件約 2,500 トークン**で頭打ちにし、超過分はディスクに退避して先頭・末尾プレビュー＋パスに差し替える（spilling）。Claude 側に同等の明示的なトークン予算設定はないため、**Codex → Claude 変換では「フック出力が自動で切り詰められる前提」が外れ、コンテキストを圧迫し得る**点に注意（Claude 側ではフックスクリプト自身で出力量を抑える）。逆方向では、出力がディスクに書かれるため**フック出力にシークレットを載せない**こと |
| HTTP / Prompt / Agent ハンドラなし（`prompt` / `agent` はパースのみ・未実装） | command / HTTP / Prompt / Agent | Claude の方がハンドラ種別が豊富 |
| 終了コード 2 でブロック | 終了コード 2 でブロック | 同等 |
| タイムアウト既定 600 秒（`SessionEnd` は 1 秒） | ハンドラごとに `timeout` 指定 | 既定値の違いに注意 |
| `requirements.toml` の `allow_managed_hooks_only` | `allowManagedHooksOnly` | 対応。Codex は `config.toml` に書いても効かない |

### 6.1 Hooks 移行ガイド

`hooks.json` 同士なら構造がほぼ同型なので、イベント名と matcher のツール名を差し替えるだけで移行できる:

```jsonc
// Codex CLI (.codex/hooks.json)
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "shell", "hooks": [{ "type": "command", "command": "python3 guard.py" }] }
    ]
  }
}

// Claude Code (.claude/settings.json)
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Bash", "hooks": [{ "type": "command", "command": "python3 guard.py" }] }
    ]
  }
}
```

移行時の注意:

- **`mcp_tool` ハンドラ**は Claude に相当がないため、command ハンドラ + MCP クライアント呼び出し、または Agent ハンドラに置き換える
- **`async = true`** のフックは Claude では表現できない。ガード用途でない（結果でセッションを制御しない）ことが確認できているなら、command 側で `&` 起動やジョブ投入に置き換える
- **`commandWindows`** は Claude にないため、`command` を OS 判定するラッパースクリプトに統合する

Claude では以下の追加機能が利用可能:
- HTTP ハンドラで外部サービスとの連携
- Prompt ハンドラで LLM による判断
- Agent ハンドラでサブエージェント起動
- `Notification` 等の UI 系イベント

---

## 7. コマンド（Slash Commands）

| Codex CLI | Claude Code | 備考 |
|:--|:--|:--|
| `/model` | `/model` | 同等 |
| `/plan` | `/plan` | 同等 |
| `/fast` | **`/fast`（＋ `fastMode` 設定）** | **2026-12-23 巡回で訂正（従来「対応なし。Claude に Fast モード切替なし」としていたが誤り）**: Claude Code にも `/fast` があり、`~/.claude/settings.json` の `fastMode: true` を書き換える（`specs/claude/configuration.md` §設定キーに詳細。**自リポジトリ内で矛盾していた**）。ただし**対応モデルが限られる**: Fable 5.2 / Opus 5.5 / Opus 5 / Opus 4.8 で、**Opus 5.6 は Anthropic API では一般提供されていない**（fast mode ON のまま Opus 5.6 を選ぶと `/fast` は ON 表示のまま標準速度で走る。v2.1.354）。Codex の `/fast` は GPT-5.4 向けで、**両者とも「対応モデルでのみ効く」点は共通だが対象モデルが異なる** / **2026-12-25 巡回で補足**: Codex には `/fast` の上に **`/ultrafast`（GPT-6.2 Astra / 対応版 Sol、Standard の最大 4.5 倍）** があり、**こちらは Claude 側に相当なし**（Claude の速度調整は `/fast` の2段階のみ）。したがって Fast は共通だが **Ultrafast は Codex 固有**。両者とも「同じコマンドをもう一度打つと Standard に戻る」「選択を CLI が保存する」挙動 |
| `/personality` | **対応なし** | 代替: CLAUDE.md に応答スタイル指示を記述 |
| `/diff` | `/diff` | 同等 |
| `/review` | `/security-review` | Claude はセキュリティ特化。汎用レビューは手動指示 |
| `/copy` | **`/copy`（＋ `copyFullResponse` 設定）** | **2026-12-25 巡回で訂正（従来「対応なし」としていたが誤り）**: Claude Code にも `/copy` があり、既定はコードブロックのインタラクティブピッカー（`w` キーでファイル直接書き出し）。**`copyFullResponse: true`（2026-09-30 リファレンス収載）でピッカーを介さず常に応答全文コピーになる**。サンドボックス内からは `pbcopy` / `xclip` / `wl-copy` がシステムクリップボードに届かないことがあり、その場合に `/copy` が案内される。**反証は `specs/claude/configuration.md` に書かれており、外部取得なしで気づけたはずの誤り**（2026-12-20 の「Web 検索」と同型） |
| `/mention <path>` | `@file` 構文 | Claude は `@` でファイル参照 |
| `/permissions` | `/permissions` | 同等 |
| `/sandbox-add-read-dir` | **`/add-dir`（部分対応）** | **2027-01-02 巡回で訂正（従来「対応なし。Claude に動的サンドボックスディレクトリ追加なし」としていたが誤り）**: Claude Code はセッション中に `/add-dir` でワーキングディレクトリを追加でき、**追加したディレクトリはサンドボックス既定の書き込み可能パスにも含まれる**（`specs/claude/configuration.md` の `permissions.additionalDirectories` の項に明記）。差異は**粒度**で、Codex 側は「読み取り専用で追加」「Windows サンドボックス向け」なのに対し、Claude 側は読み書き両方のワーキングディレクトリとして追加される（読み取りだけ与える手段はない） |
| `/resume` | `/resume` | 同等 |
| `/fork` | `/branch` (`/fork`) | 同等 |
| `/new` | `/clear` (`/new`) | 同等 |
| `/clear` | `/clear` | 同等 |
| `/compact` | `/compact` | 同等 |
| `/status` | `/status`, `/cost`, `/context` | Claude は情報を複数コマンドに分散 |
| `/debug-config` | `/config` | Claude は設定表示、Codex は診断出力 |
| `/ps` | **`/tasks`（実行中の一覧・停止）** | **2027-01-02 巡回で訂正（従来「対応なし。代替: サブエージェントは `/agents` で管理」としていたが、`/agents` は定義の管理であって実行中プロセスの一覧ではない）**: Claude Code の `/tasks` がバックグラウンドシェル・Monitor・MCP タスク・サブエージェント・ワークフロー・スケジュールタスク・`/loop` wakeup・goal・会話のフォークを一覧し、`x` で停止できる（`specs/claude/` に多数収載）。**定義の管理は `/agents`、実行中の管理は `/tasks`** |
| `/mcp` | `/mcp` | 同等 |
| `/statusline` | **`/statusline`（同名）** | **2026-12-25 巡回で訂正（従来「対応なし。Claude に動的ステータスライン設定なし」としていたが誤り）**: Claude Code にも `/statusline` があり、**自然言語の指示を受け付けて**ステータスラインを構成する（引数なしならシェルプロンプトから自動構成）。専用の `statusline-setup` サブエージェントが担当する。`specs/claude/skills-and-commands.md` にも以前から収載済みで、**自リポジトリ内で矛盾していた** |
| `/agent` | `/agents` | 同等（名称が微妙に異なる） |
| `/apps` | **`/mcp`（コネクタ一覧・接続管理）** | **2027-01-02 巡回で訂正（従来「対応なし。Claude にアプリ/コネクタ概念なし」としていたが誤り）**: Claude Code にも claude.ai コネクタの概念があり、`/mcp` がコネクタを含むサーバーを一覧して接続・サインイン・無効化を扱う（`specs/claude/mcp.md` に「claude.ai コネクタ」が 10 箇所以上。追加は [claude.ai/customize/connectors](https://claude.ai/customize/connectors)、`claude mcp add` 経由の Anthropic ホスト型コネクタはローカル OAuth 非対応）。**ただしプロンプトへの挿入という UI は Claude 側にない**ので、対応するのは「閲覧・管理」の側面のみ |
| `/init` | `/init` | Codex は AGENTS.md 生成、Claude は CLAUDE.md 生成 |
| `/feedback` | **`/bug`（エイリアス `/share`）** | **2026-12-25 巡回で限定（従来「対応なし。Claude にフィードバック送信機能なし」としていたが言い過ぎ）**: 2026-12-07 に削除されたのは **`SendFeedback` ツールとドラフトカード / ドラフトキュー**（および `feedbackDrafts` / `CLAUDE_CODE_SEND_FEEDBACK`）であって、**ユーザー起点のフィードバック送信そのものは `/bug` として残っている**（送信履歴の範囲を選択し同意画面で確認してから送信。v2.1.212 より前は `/feedback` という名前でもあった）。`EndConversation` 後にロックされたセッションでも `/feedback` は使える数少ないコマンドの1つとして挙がっている。**「機能が削除された」と「その機能の自動化系だけが削除された」を混同していた** |
| `/experimental` | **対応なし** | Claude は機能フラグを設定ファイルで管理 |

---

## 8. 非対話モード（codex exec）

| Codex CLI | Claude Code | 備考 |
|:--|:--|:--|
| `codex exec "タスク"` | `claude -p "タスク"` | 非対話実行 |
| `codex exec --json` | `claude -p --output-format json` | JSON 出力 |
| `codex exec --ephemeral` | **対応なし** | Claude はセッションを常に保存 |
| `codex exec --output-last-message result.md` | `claude -p "..." > result.md` | 出力のファイル保存 |
| `codex exec --output-schema <path>` | **対応なし** | Claude に出力スキーマ検証なし |
| `codex exec --skip-git-repo-check` | **対応なし** | Claude は Git リポジトリ外でも動作 |
| `echo "..." \| codex exec -` | `echo "..." \| claude -p -` | stdin からのプロンプト |
| `codex exec resume --last` | `claude --resume` | セッション再開の非対話実行 |

---

## 9. MCP

| Codex CLI | Claude Code | 備考 |
|:--|:--|:--|
| `[mcp_servers.*]` (TOML) | `.mcp.json` または `~/.claude.json` (JSON) | 形式が異なる |
| `codex mcp add` | `claude mcp add` | ほぼ同等 |
| `codex mcp add --url <URL>` | `claude mcp add --transport http <name> <URL>` | HTTP サーバー追加の構文が異なる |
| `bearer_token_env_var` | `--header "Authorization: Bearer ..."` | 認証方法が異なる |
| `enabled_tools` / `disabled_tools` | **`permissions.deny` / `ask` のツール単位ルール、`--allowedTools` / `--disallowedTools`、サブエージェントの `tools` / `disallowedTools`** | **2027-01-02 巡回で訂正（従来「対応なし。Claude はサーバー単位の有効/無効のみ」としていたが誤り）**: Claude 側もツール単位で絞れる。**ただし口が違う**——Codex はサーバー設定エントリ内のホワイトリスト / ブラックリスト、Claude は**権限ルール**（`mcp__<server>__<tool>`。v2.1.352+ は `mcp__<server>__<tool>(param:value)` でパラメータ単位まで。`specs/claude/configuration.md` の `permissions.deny` 参照）。**「サーバー設定で無効化する」のと「権限ルールで拒否する」のはモデルへの見え方が違う**点に注意（deny ルールのツールはカタログには載る） |
| `startup_timeout_sec` | `MCP_TIMEOUT` 環境変数 | Claude は環境変数で制御 |
| `tool_timeout_sec` | **サーバーエントリの `timeout`（ミリ秒、1000 以上）／ `MCP_TOOL_TIMEOUT`（サーバー横断）／ `CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT`（アイドル）** | **2027-01-02 巡回で訂正（従来「対応なし。Claude にツール個別タイムアウトなし」としていたが誤り）**: 公式 `mcp` ページの "Time limits on MCP tool calls" 節に3層が明記されている（`specs/claude/mcp.md`「MCP ツール呼び出しの時間制限」に今回収載）。粒度は**サーバー単位**までで、Codex も `tool_timeout_sec` はサーバー単位なので**直接対応**。注意点は既定値で、**`MCP_TOOL_TIMEOUT` 未設定なら約 28 時間**（Codex の既定 60 秒とは桁が違う） |
| `required = true` | **対応なし** | Claude にサーバー必須指定なし |
| `codex mcp-server` | **対応なし** | 0.149.1 で非推奨（→ `codex app-server`）。Claude 自体を MCP サーバーにする機能もなし |
| `codex mcp login` | `/mcp` で OAuth フロー | Claude は対話 UI 経由 |
| グローバル + プロジェクト | Local + Project + User + Managed | Claude の方がスコープが多い |

### 7.1 MCP 設定変換例

```
# Codex CLI (config.toml)
[mcp_servers.github]
url = "https://api.githubcopilot.com/mcp/"
bearer_token_env_var = "GITHUB_TOKEN"

[mcp_servers.playwright]
command = "npx"
args = ["-y", "@playwright/mcp@latest"]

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
```

---

## 10. セッション管理

| Codex CLI | Claude Code | 備考 |
|:--|:--|:--|
| `codex resume` | `claude --resume` | セッション再開 |
| `codex resume --last` | `claude --resume` で最新を選択 | 同等 |
| `codex resume --all` | `/resume` で全セッション表示 | 同等 |
| `codex fork` | `/branch` | セッション分岐 |
| `codex fork --last` | `/branch` | 同等 |
| `[history] persistence = "none"` | `cleanupPeriodDays` | Claude は保持期間で制御（完全無効化は設定なし） |
| `[history] max_bytes` | `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` | 自動コンパクションの閾値制御 |

---

## 11. 機能フラグ

| Codex CLI | Claude Code | 備考 |
|:--|:--|:--|
| `[features] shell_snapshot = true` | **対応なし** | Claude にシェルスナップショット概念なし |
| ~~`[features] smart_approvals = false`~~ → **`[features] guardian_approval`** | **`autoMode` の分類器**（`allow` / `soft_deny` / `hard_deny`、`autoMode.classifyAllShell`、`useAutoModeDuringPlan`） | **2027-01-01 巡回で2点とも訂正**。①**キー名が死んでいた**: `smart_approvals` は追跡中の公式 239 ページ全文に**1件も存在しない**（対照として `guardian` は 10 ページで一致するので、概念は健在でキー名だけが変わっている）。現行は **`features.guardian_approval`**（管理側で Guardian 承認の可否をピン留め）、ポリシー本文は `[auto_review].policy` / `guardian_policy_config`（管理）、監査は `otel.log_guardian_assessments`。②**「Claude にガーディアンレビュアー概念なし」は誤り**: Claude Code の Auto Mode は**サーバーサイド分類器がシェルコマンドをレビュー**し、`soft_deny` / `hard_deny` で拒否できる（`hard_deny` はユーザー意図や allow 例外に関わらず無条件ブロック）。**同じ mapping の `claude-to-codex.md:91` が「分類器のポリシーは Anthropic 側。ユーザーは変更不可」と自分で認めており、2ファイル間で自己矛盾していた**。**変換上の本質的な差は「有無」ではなく「判断基準を差し替えられるか」**で、そこは Codex 側の強み（Markdown でポリシーを置換可能）という `claude-to-codex.md:91` の記述が正しい |
| `[features] multi_agent = true` | デフォルト有効 | Claude はサブエージェントがデフォルト利用可能 |
| `web_search`（トップレベル・文字列。**旧 `[features] web_search` は非推奨**） | **`WebSearch` ツール** | **2026-12-22 訂正（従来「対応なし。Claude Code に Web 検索機能なし」としていたが誤り）**: Claude Code には `WebSearch` / `WebFetch` ツールがあり、`specs/claude/tools.md` に3箇所書かれていた＝**自リポジトリ内で矛盾していた**。**2026-12-20 巡回で `shared-concepts.md` §Web 検索の同じ誤りを訂正したが、本ファイルの行が取り残されていた**。権限制御は裸の `WebSearch`（specifier 不可）と `WebFetch(domain:...)`。Bedrock では `WebSearch` 非対応 |
| `[features] codex_hooks = true` | デフォルト有効 | Claude は Hooks がデフォルト利用可能。有効化フラグ不要 |
| `[features] skill_mcp_dependency_install = true` | デフォルト有効 | Claude はスキル依存 MCP の自動インストールがデフォルト |
| `codex features list` | **対応なし** | Claude に機能フラグ管理コマンドなし |
| `codex features enable/disable` | 設定ファイルで管理 | Claude は `settings.json` で直接設定 |

---

## 12. Codex 固有機能の移行

以下は Codex 固有の機能で、Claude Code に直接対応がないもの:

### 12.1 Codex Cloud

`codex cloud` はリモート環境でタスクを実行する機能。Claude Code には対応なし。

代替策:
- GitHub Actions と連携し、CI/CD パイプラインで `claude -p` を実行
- リモートサーバーに Claude Code をインストールして SSH 経由で利用

### 12.2 OpenTelemetry 監視

Codex の `[otel]` セクションで設定可能な監視機能。Claude Code には対応なし。

代替策:
- Claude Code の Hooks (`PostToolUse`, `Stop` 等) で外部監視システムに通知を送信
- HTTP ハンドラを使って OpenTelemetry エンドポイントにイベントを送信

### 12.3 シェル環境ポリシー

Codex の `[shell_environment_policy]` はサブプロセスの環境変数を制御する。**2027-01-01 巡回で訂正: 「Claude Code には対応なし」は誤りだった**（反証は `specs/claude/configuration.md:843` と `sandbox.credentials.envVars` の行にあり、**外部取得は不要だった**）。Claude Code 側の対応物は次の2つ。

- **`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1`** — Bash ツール・hooks・stdio MCP サーバーの環境から認証情報を除去する。**変数名だけでなく値の形でも**認証情報を判定し、`DATABASE_URL` のようにパスワードを含む値も落とす。**`GITHUB_TOKEN` / `GH_TOKEN` 等は `gh` を壊さないため意図的に残る**点に注意（残したくなければ `sandbox.credentials` の `deny` を使う）。Linux では Bash subprocess を独立 PID 名前空間で動かす副作用があり、`ps` / `pgrep` / `kill` がホストのプロセスを見られなくなる
- **`sandbox.credentials.envVars`** — 変数単位に `deny` / `mask` を指定する細粒度の制御（`injectHosts` / `extract` / `decode: "jwt"` 等）

**両者は性格が逆なので、そのまま移植してはならない**: Codex は**変数名のパターン**で落とす仕組み（`[shell_environment_policy.filters]`）で、**既定では自動フィルタが無効**（`ignore_default_excludes` の既定が `true` で、`KEY` / `SECRET` / `TOKEN` を含む名前を**除去しない**。`false` にして初めて自動除外が働く）。変換表は `mapping/claude-to-codex.md` の「シェル環境ポリシー」行の比較表を参照。

補助的な代替策:
- `settings.json` の `env` キーで環境変数を設定（**値の除去ではなく設定**なので `[shell_environment_policy] set` 相当）
- Hooks の `SessionStart` でシェル環境をカスタマイズ

### 12.4 応答スタイル（personality）

~~Codex の `personality` 設定（`none`/`friendly`/`pragmatic`）~~ — **2026-12-31 巡回で訂正: `personality = "friendly"` / `personality = "pragmatic"` は 0.156.0 で非推奨となり、応答スタイルを選択しなくなった**（公式サンプル `config-file/config-sample.md` も「Legacy friendly and pragmatic values are accepted but no longer select a style」と明記。TUI からの選択も削除済み）。**値は受理されるのでエラーにならず、黙って無視される。** Claude Code には元々対応がないが、**Codex 側でも現役の機構ではない**ため、変換時に代替を用意する必要はない。応答スタイルは両プラットフォームとも `CLAUDE.md` / `AGENTS.md` の指示で表現する。

代替策:
- CLAUDE.md に応答スタイルの指示を記述（例: 「簡潔で実用的な応答を心がけること」）
- `settings.json` の `outputStyle` で出力スタイルを設定

### 12.5 codex mcp-server / codex app-server

Codex 自体を外部エージェントから呼べるサーバーとして起動する機能。Claude Code に同等機能はない（Claude Code 自体をサーバー化することはできない）。

なお `codex mcp-server` は **0.149.1 (2026-08-24) で非推奨**となり、後継は `codex app-server`（JSON-RPC 2.0 / stdio・ws・unix）。詳細は [specs/codex/mcp.md](../specs/codex/mcp.md) §5 参照。

代替策:
- **Claude Code から Codex を呼びたい場合（こちらが実用上の主用途）**: 公式プラグイン [openai/codex-plugin-cc](https://github.com/openai/codex-plugin-cc) を入れる。`/codex:review`・`/codex:adversarial-review`・`/codex:rescue`・`/codex:transfer` などが使え、`codex app-server` を自前で叩く必要はない。harness-harness の Claude⇔Codex クロスレビュー運用の第一候補
- **Codex から Claude Code を呼びたい場合**: 同等の公式手段はない。`claude -p` を非対話で叩くラッパー、または Claude API をラップしたカスタム MCP サーバーを用意する

---

## 13. 環境変数

| Codex CLI | Claude Code | 備考 |
|:--|:--|:--|
| `OPENAI_API_KEY` | `ANTHROPIC_API_KEY` | プロバイダーが異なる |
| `AZURE_OPENAI_API_KEY` | `CLAUDE_CODE_USE_BEDROCK` / `CLAUDE_CODE_USE_VERTEX` | クラウドプロバイダー経由 |
| `CODEX_HOME` | **`CLAUDE_CONFIG_DIR`** | **2026-12-21 訂正（従来「`~/.claude/` 固定。変更不可」としていたが誤り）**: Claude Code にも設定ディレクトリを移す環境変数がある。ただし **v2.1.347 の破壊的変更で、設定時は `~/.claude` の指示（CLAUDE.md・`rules/`）が読み込まれなくなる**（specs/claude/configuration.md §1.1 / §4.3）。移行時は `$CLAUDE_CONFIG_DIR/CLAUDE.md` に `@~/.claude/CLAUDE.md` を書くか、`rules` フォルダをシンボリックリンクにする |
| `CODEX_DISABLE_PROJECT_DOC` | **対応なし** | Claude に CLAUDE.md 無効化の環境変数なし。`claudeMdExcludes` で除外 |
| `CODEX_QUIET_MODE` | `claude -p` | 非対話モードで静かに実行 |
| `DEBUG` | **`claude --debug` フラグ**（環境変数は対応なし） | 2026-12-21 確認: 環境変数での指定は specs 範囲に存在しない。設定の破棄警告・ルールのパースエラー・`/rename` の失敗原因などは `--debug` で出力される |
| `OPENROUTER_API_KEY` 等（サードパーティゲートウェイ） | **`ANTHROPIC_BASE_URL` ＋ `ANTHROPIC_AUTH_TOKEN` / `apiKeyHelper`** | **2026-12-21 訂正（従来「対応なし。Anthropic API / Bedrock / Vertex のみ」としていたが誤り）**: Claude Code は **LLM ゲートウェイ経由の接続を正式サポート**する（`CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY` でゲートウェイの `/v1/models` 探索、`inferenceIdpOidc` で `apiKeyHelper` なしの自社 IdP サインイン）。プロバイダも **Microsoft Foundry** を含む。**なお v2.1.353 以降、`ANTHROPIC_AUTH_TOKEN` ＋ カスタム `ANTHROPIC_BASE_URL` の組み合わせでは `x-api-key` が自動で付かなくなった**（プロキシが 401 を返す場合は `ANTHROPIC_API_KEY` / `apiKeyHelper` / カスタムヘッダのいずれかを設定する）。Codex 側の対応は `model_providers.*`（specs/codex/configuration.md §1.4.8） |
