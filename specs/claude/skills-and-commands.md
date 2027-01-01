# Claude Code Skills & コマンド仕様書

最終更新: 2026-12-19（巡回更新。**v2.1.352 を反映**: ①**`/code-review --stack` 追加**（積み上げブランチをまとめてレビューし、findings をブランチ別にグルーピング。`--comment` で各ブランチの PR に投稿）、②**nit / pre-existing の既定非表示と「見逃したバグを探す」挙動が `claude -p` / VS Code にも適用**（Opus 5.5 / Fable の max 未満 effort。**CI の件数閾値に影響**）、③**Claude Ship Admin 権限による管理委譲**（Enterprise。Owner 以外が Code Review / PR Steward / Claude Approvals を設定可能に。§2.7.2 の注記。**管理ページ URL も `admin-settings/claude-ship` へ移動**）、④`claude remote-control` / `claude ultrareview` のフォルダ信頼の問いがメニュー化され No から始まるように。以下は 2026-12-18 巡回時の記録。）

前回: 2026-12-18（巡回更新。**§2.7 として `/ship` / `/steward` と Claude Ship エージェント群（Code Review / PR Steward / Claude Approvals）を新規収載**（3回積み残しの TODO を決着）。あわせて **v2.1.349 の変更**: ①`/design consent` / `/design revoke` / `/design-login` の削除、②新コマンド `/notifications` / `/project` と `/plan open`、③`/ship` / `/steward` の GitLab / Bitbucket / Azure DevOps 対応（v2.1.348+）、④同時実行サブエージェント既定 20 → 64、⑤**セルフホストランナーで `--trust-workspace false` のときビルトイン名の project サブエージェントが無視される（破壊的）**。以下は 2026-12-13 巡回時の記録。）

前回: 2026-12-13（巡回更新。v2.1.331〜v2.1.346 を反映: **MCP サーバー由来スキル（beta、v2.1.332）**、**スキルのバックグラウンド実行（v2.1.337、frontmatter `background: false` で固定）**、**`PreSkillShellCommand` フック（v2.1.332、hooks.md に詳細）**、**frontmatter 64KB 上限（v2.1.340）**、**`computer-use` の予約スキル名化（v2.1.332）**、**`/release-notes` → `/changelog` 改名（v2.1.345）**、クラウドセッションが `.claude/skills` 配下の mods をロード（v2.1.335））

前回: 2026-11-22（巡回更新。v2.1.330 時点: Claude プロジェクトのクラウドスレッドがリポジトリの skills / agents / commands をロードする変更、スキル `model` 設定の波及縮小、auto モードのサブエージェント最終レポート審査を反映）

公式ドキュメント: https://code.claude.com/docs/en/skills / https://code.claude.com/docs/en/commands / https://code.claude.com/docs/en/sub-agents / https://code.claude.com/docs/en/scheduled-tasks / https://code.claude.com/docs/en/web-scheduled-tasks / https://code.claude.com/docs/en/plugins/install（2026-09-25 のドキュメント再編で discover-plugins から移動。プラグイン関連は https://code.claude.com/docs/en/plugins/overview 以下の約20ページ構成に分割された）

---

## 1. Skills

Skills は Claude の能力を拡張する仕組み。`SKILL.md` ファイルに指示を記述し、Claude が自動的に関連性を判断して適用するか、ユーザーが `/skill-name` で直接呼び出す。

[Agent Skills](https://agentskills.io) オープンスタンダードに準拠。

### 1.1 配置場所

> **2026-09-10 時点で公式 skills ページが再構成された**。配置場所の表に「Nested」「Additional directory」「claude.ai アカウント」が明示され、名前衝突の解決も表形式に整理された。

| スコープ | パス | ロードされる範囲 |
|:--|:--|:--|
| Enterprise | [Managed settings ディレクトリ](https://code.claude.com/docs/en/managed-settings#delivery-mechanisms)内の `.claude/skills/<skill-name>/SKILL.md` | 組織が配布した全マシン |
| Personal | `~/.claude/skills/<skill-name>/SKILL.md` | そのマシンの全プロジェクト。**Cowork / クラウドセッションでは読まれない**（デスクトップのスケジュールタスクはローカル実行なので読まれる） |
| Project | `.claude/skills/<skill-name>/SKILL.md` | 当該リポジトリのセッション。コミットすればチーム全員に配れる |
| Nested | `<subdir>/.claude/skills/<skill-name>/SKILL.md` | `<subdir>` 以下で開始したセッション。上位で開始した場合は Claude がそのディレクトリのファイルを触った時点でロードされる |
| Additional directory | `--add-dir` で渡したディレクトリ内の `.claude/skills/<skill-name>/SKILL.md` | そのセッションのみ |
| Plugin | `<plugin>/skills/<skill-name>/SKILL.md` | プラグイン有効時。`/plugin-name:skill-name` として露出 |
| Plugin (単一スキル) | `<plugin>/SKILL.md` （`skills/` サブディレクトリなし） | プラグイン全体が単一スキルとしてサーフェスされる（v2.1.142） |
| **MCP サーバー（beta）** | MCP サーバーが提供（ファイル配置ではない） | **v2.1.332+（2026-12-13 巡回で反映）**。`/` メニューに **`server:skill`** 形式で表示される。他のスコープのスキルの名前は変わらない。サーバー側でスキルを配るため、ハーネスにファイルを置かずに組織共通スキルを配布できる一方、**サーバーの信頼性がそのままスキルの信頼性になる**点に注意（信頼判断は `mcp_server.source` に基づくこと。hooks.md 参照） |
| claude.ai アカウント | claude.ai アカウントで有効なスキル | Cowork / クラウドセッションに加え、**そのアカウントでサインインしたターミナルセッションにも自動同期**（2026-09-17 ドキュメント改訂。同期の詳細は後述） |

スキルフォルダの追加ルール:

- **symlink 可**: Enterprise / Personal / Project の `<skill-name>` エントリはディスク上の別ディレクトリへの symlink でよい。Claude Code はリンク先の `SKILL.md` を読み、複数の場所が同じ先を指していても**スキルは 1 回だけ**ロードされる（プラグインスキルの symlink 扱いは別ルール）
- **`synced` は予約名**: 大文字小文字を問わず `synced` という名前のスキルフォルダは作らないこと。`~/.claude/skills/synced/` は claude.ai から同期したスキル用に使われ、同名で自作したスキルは Enterprise / Personal / Project のいずれでもスキップされる
- **claude.ai スキルの自動同期（2026-09-17 ドキュメント改訂で大幅変更）**: claude.ai アカウントでサインインしたターミナルセッションでは、セッション開始時にアカウントで有効なスキル（自作・組織提供・`pdf` / `xlsx` 等の Anthropic 組み込み）が `~/.claude/skills/synced/` へバックグラウンドでダウンロードされ、実行中は claude.ai の変更をチェックして追加・更新・削除を再起動なしで反映する（**作業中は約10分毎、セッションがアイドルの間は約40分毎**。再入力時は前回チェックから間が空いていれば数分以内に再チェック。v2.1.293＋2026-10-09 ドキュメント改訂）。同期は起動を遅らせず、スキル呼び出し時のみダウンロードを待つ。**`CLAUDE_CODE_SYNC_SKILLS=1` は「非対話実行でスキル一覧の到着を待ってからプロンプトに答えさせる」用途に格下げ**（従来はこれが唯一のローカル同期手段だった）。同期しないセッション: API キー / `ANTHROPIC_AUTH_TOKEN` / `CLAUDE_CODE_OAUTH_TOKEN` / `apiKeyHelper` 認証、feature flag 非取得（Bedrock、`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`）、bare モード / `--safe-mode`、managed 設定でスキルがプラグインソース限定、`--setting-sources` に `user` なし。セッション中の `/login` 後は再起動で同期開始。同期済みスキルはオフラインでもロードされる。確認は `/skills` の `claude.ai sync` ラベル。マシン単位で止めるには user 設定に `syncClaudeAiSkills: false`（同期済みは `~/.claude/skills/.trash/` へ移動）。プラグインにも同様の自動同期があり `syncClaudeAiPlugins` で停止（configuration.md 参照）。**実装本体は v2.1.275（2026-09-17）でリリース**。**組織が claude.ai 側で Skills 機能を無効化した場合**（2026-09-18 ドキュメント改訂）、同期済みスキルは削除されロードされなくなる。削除分は `~/.claude/skills/.trash/` へ退避され、retention sweep で消えるまで復旧可能。組織が Skills を再有効化すれば次回同期で再ダウンロードされる。**同期はダウンロード専用**（2026-09-22 ドキュメント改訂で明文化）: `~/.claude/skills/synced/` 配下をローカルで編集しても claude.ai には保存されず、後続の同期で上書き・削除されうる。同期スキルの変更は claude.ai 側で行うこと
- **worktree 内セッションのスキル探索（2026-09-22 ドキュメント改訂で明文化）**: リンクされた git worktree 内のセッションでは、親ディレクトリのスキル探索は worktree ルートで止まる。**v2.1.277 以降、worktree のチェックアウトにルートの `.claude/skills` がない場合はメインチェックアウトのプロジェクトスキルをロードする**
- **frontmatter の寛容なパース（2026-09-22 ドキュメント改訂で明文化）**: フィールド名は表と完全一致が必要（ハイフン含む。`when_to_use` のみアンダースコア）。未知のフィールドはエラーなしで無視される。`---` 間の YAML がパース不能な場合もスキル自体はフィールドなしでロードされる（`claude --debug` でパースエラー確認）。`.claude/commands/` のコマンドファイルは `name` と `paths` を除く同じフィールドを受け付ける
- **同期スキルの呼び出し名（2026-09-15 リファレンス改訂で明文化）**: claude.ai から同期したスキルは `/anthropic-skills:<name>` の完全名と短縮名 `/<name>` の両方で呼べる。短縮名が他のコマンド（組み込み・バンドル・ローカルスキル・プラグイン・`.claude/commands/`・MCP プロンプト。セッションで無効化中の組み込み/バンドル名も予約扱い）と衝突する場合は他方が `/<name>` を取り、同期スキルは完全名のみになる（例: ローカル `deploy` + 同期 `deploy` → `/deploy` はローカル、`/anthropic-skills:deploy` が同期側）。v2.1.269 より前は短縮名しかなかった。名前比較は大文字小文字・空白・不可視文字を無視し全角・ダッシュ類も正規化（v2.1.228 以降。別アルファベットの見た目類似文字は別名扱いで、`claude.ai sync` ラベルで区別）。**`/` メニュー・`/skills`・`/context` では短縮名で表示され、衝突時のみ完全名表示**。`/skills` のリスト下部に短縮名を失った同期スキルごとの説明が出て、原因が自分の `~/.claude/` のスキル / コマンドファイルならリネーム・削除対象も示す（**v2.1.281 以降**。v2.1.269〜280 は常に完全名表示で注記なし）
- **`anthropic-skills:` 名前空間の保護（v2.1.282）**: この名前空間のスキルフォルダ・コマンドファイル・ワークフローコマンドはロードされない（同期スキルへのなりすまし防止）。同名プラグインはロードされるが名前衝突では同期スキルに譲る。`Skill(anthropic-skills:*)` の allow ルールは claude.ai から同期されたスキルのみに一致し、その名前を使うだけのプラグイン等には一致しない。この名前で設定された MCP サーバーはスキル / プロンプトを一覧しない（ツールは動作。一覧に戻すにはサーバーをリネーム）。**v2.1.283 で deny ルールを拡張**: `Skill(anthropic-skills:<name>)` の deny は Claude Desktop がプラグインとして配布する同スキルもブロックし、`Skill(skill:<name>)` の deny はスキルのエイリアス・表示名にも一致する。※v2.1.282 では `claude-ai:` 名前空間も同様に予約されたが、**v2.1.283 でリバート**（`claude-ai` 名のスキル・コマンド・ワークフロー・MCP サーバーのスキル / プロンプトは再びロードされ、`Skill(claude-ai:*)` ルールは通常のプレフィックスルール）
- **`.claude/commands/`**: 旧形式だが引き続き動作する。`name` と `paths` を除き同じフロントマターに対応し、ファイル名で呼び出す。**サブディレクトリに置いたファイルは `commands/` からの相対パスの `/` を `:` に置き換えた名前になる**（例: `.claude/commands/frontend/component.md` → `/frontend:component`。2026-09-13 リファレンス改訂で命名表に明記）。**新規はスキル推奨**（スキルは補助ファイルを持てる）
- **スキルフォルダをプラグイン化**: `.claude-plugin/plugin.json` を置くと `<name>@skills-dir` というプラグインとしてロードされ、agents / hooks / MCP サーバーを同梱できる（プロジェクトの `.claude/skills/` ではワークスペース信頼ダイアログの承認が必要）
- **クラウドセッションへのスキル配布（2026-10 ドキュメント改訂で変更）**: クラウドセッションにスキルを届けるにはリポジトリの `.claude/skills/` にコミットする。**リポジトリの `.claude/settings.json` で宣言したプラグインも、user 設定で有効化したプラグインも、クラウドセッションではロードされない**（従来は repo 宣言プラグインはセッション開始時にインストールされるとされていた）
- **Claude プロジェクトのクラウドスレッドもリポジトリの skills / agents / commands をロードするように（2026-11-22 ドキュメント改訂で大転換）**: 従来「プロジェクトのスレッドではリポジトリコミットの `.claude/skills/` は利用不可」だったが、**全リポジトリから skills・agents・commands がロードされる**ようになった。**例外（スキップされるケース）**: ①2026-10-01 より前に開始したスレッド（新スレッドを開始すれば解消）、②リポジトリ名がドット始まり（`.github` 等。Remote Control セッションとして実行するか、スキルは claude.ai アカウント有効化で代替）、③self-hosted 環境(runner イメージに追加する)。**引き続き非ロード**: `.mcp.json` のサーバーと `.claude/settings.json` の hooks / permission rules / `env`。path-specific rules はスレッド開始時にはロードされない
- **消えた personal スキルの復旧**: `~/.claude/skills/` の自作フォルダが消えた場合は `~/.claude/skills/.trash/` を確認する。v2.1.280 より前は `~/.claude/skills/` 直下に `manifest.json` があると、そこに列挙されたスキルフォルダがタイムスタンプ付きフォルダへ `.trash/` 退避されロードされなくなるバグがあった。retention sweep（既定30日）で消える前にフォルダを戻せば復旧できる

> **プラグインスキルの frontmatter `name`**: `name` はコマンド名の**最終セグメント**（ディレクトリ名）を置き換える。`my-plugin/skills/review/SKILL.md` に `name: fancy` を書くと `/my-plugin:fancy` になり、他が使っていなければ素の `/fancy` でも呼べる。`name` が既にプラグイン接頭辞を含む場合（`name: my-plugin:fancy`）、**v2.1.246 以降は接頭辞を重ねない**（v2.1.216〜v2.1.245 は二重化していた）。v2.1.216 より前は `name` がコマンド名全体を置き換えていた。

**同名スキルの解決**（2026-09-10 の公式改訂で表形式に整理）:

| 同名が存在する組み合わせ | どれが動くか |
|:--|:--|
| Enterprise / Personal / Project のうち 2 つ | Enterprise > Personal > Project。`~/.claude/skills/` とプロジェクトの両方に `deploy` があれば `/deploy` は Personal のもの |
| 上記いずれか + バンドルスキル | 自作スキルがバンドルコマンドを置き換える。ただし**エイリアスは置き換えない**（プロジェクトの `code-review` は `/code-review` を置き換えるが、バンドルのエイリアス `/review` は自作スキルを呼ばない） |
| 上記いずれか + **組み込みコマンド** | ローカルのターミナルセッションでは自作スキルが組み込みコマンドを置き換える。エイリアスは置き換えない（プロジェクトの `usage` スキルは `/usage` を置き換えるが、エイリアス `/cost` は組み込みのまま）（2026-10 ドキュメント改訂で表に追加） |
| スキル + `.claude/commands/` のファイル | スキルが優先 |
| プロジェクトルートのスキル + Nested スキル | 両方ロードされる（後述の修飾名） |
| プラグインスキル + 上記いずれか | 両方ロードされる（`/plugin-name:skill-name` で名前空間が分かれるため） |
| Enterprise / Personal / Project のスキル + 追加ディレクトリ（`--add-dir`）のスキル | Enterprise / Personal / Project 側。追加ディレクトリのスキルはプレフィックス付き名（`/cli:verify` 等）で動く（v2.1.309+、§`--add-dir` からのスキル参照） |
| 追加ディレクトリ同士 | `--add-dir` / `/add-dir` で**先に追加した**ディレクトリのスキル。他方はプレフィックス付き名で動く |
| 上記いずれか + claude.ai 同期スキル | 素の `/<name>` は同期スキル以外が優先。**同期スキルは常に `/anthropic-skills:<name>` の完全名で呼び出せる**（v2.1.269 以降。それ以前は短縮名しか持たず、衝突時は完全にスキップされていた） |

#### サブディレクトリの自動検出

サブディレクトリのファイルを操作中、そのディレクトリの `.claude/skills/` も自動検出される（モノレポ対応）。

v2.1.178 から、ネストされた `.claude/skills/` のスキルは配下のファイル操作時にロードされ、名前衝突時はネスト側が `<dir>:<name>` として表示され両方が利用可能。agent / workflow / output-style もワーキングディレクトリに最も近い `.claude/` が勝つ。

ネストスキルは**起動時にはロードされない**ため、ロード前は補完に出ず名前指定で呼び出すこともできない。**ファイル操作を待たずに先読みさせたい場合は `/add-dir <サブディレクトリのパス>` を実行する**（v2.1.257 以降）。

#### `--add-dir` からのスキル

`--add-dir` で追加したディレクトリの `.claude/skills/` は自動読み込みされ、ライブ変更検出も有効。同ディレクトリの `.claude/commands/` と `.claude/agents/` も読み込まれる（ただし**監視はされない**ため、追加・編集後はセッション再起動が必要）。

**同名スキルのプレフィックス付き呼び出し（v2.1.309+）**: 追加ディレクトリのスキルが enterprise / personal / project、または先に追加したディレクトリのスキルと同名の場合、プレフィックス付きの `/<追加ディレクトリのフォルダ名>:<skill-name>` で呼び出す（例: `--add-dir ../cli` で project と `../cli` の両方に `verify` があるとき、`/verify` は project 側、`/cli:verify` が追加ディレクトリ側）。`/` メニューにもプレフィックス付き名で表示される。追加ディレクトリ同士で同名の場合は**先に追加した方**が素の `/<name>` を取り、もう一方がプレフィックス付きになる（2つの追加ディレクトリのフォルダ名まで同じ場合はプレフィックスが親フォルダ名から始まる）。

この例外は `--add-dir` / `/add-dir` と、**Agent SDK が追加するディレクトリ**（TypeScript の `additionalDirectories` / Python の `add_dirs`。SDK が `--add-dir` として渡す）に適用される。settings.json の `permissions.additionalDirectories` はファイルアクセス権のみを与え、skills / commands / subagents を読み込まない（TypeScript のオプション名が同じでも意味が異なる）。

**読み込みの前提条件（ドキュメント追記）**:

- 追加ディレクトリからの skills / commands / subagents の読み込みは、`project` [設定ソース](https://code.claude.com/docs/en/agent-sdk/claude-code-features#control-filesystem-settings-with-settingsources)が有効な場合のみ（既定は有効）。CLI で `--setting-sources` を渡す場合、SDK で `settingSources` / `setting_sources` を明示する場合は `project` を含めること
- `--safe-mode` では 3 種とも読み込まれない
- `strictPluginOnlyCustomization` と bare モードでは 3 種の扱いが異なる:
  - **skills**（`.claude/skills/`）: skills をロックするポリシーでオフ。bare モードでは読み込まれる
  - **commands**（`.claude/commands/`）: 同じ skills ロックでオフ。bare モードでは読み込まれない
  - **subagents**（`.claude/agents/`）: ポリシーの `agents` エントリでオフ（`skills` エントリではない）。bare モードではプロジェクト自身のものを含め全ての `.claude/agents/` をスキップ
- bare モードではスキルディレクトリの監視自体を行わない
- 追加ディレクトリの `.claude/settings.json` / `.claude/settings.local.json` からは `enabledPlugins` と `extraKnownMarketplaces` のみ読まれる。output style 等その他の `.claude/` 設定は読み込まれない

**`/cd` によるセッション移動（v2.1.246）**: 移動先ディレクトリのプロジェクトスキルが追加される。プロジェクト設定（`.claude/settings.json` / `settings.local.json`）も移動先のものを読むようになる。

**frontmatter が壊れた `SKILL.md` の検出**: `claude plugin validate .claude/skills`（個人スキルなら `~/.claude/skills`）でパースできない `SKILL.md` を洗い出せる（v2.1.233 以降）。

### 1.2 SKILL.md 構造

```
my-skill/
├── SKILL.md           # メイン指示（必須）
├── template.md        # テンプレート（任意）
├── examples/
│   └── sample.md      # 出力例（任意）
└── scripts/
    └── validate.sh    # 実行スクリプト（任意）
```

`SKILL.md` は YAML フロントマター + Markdown 本文で構成される。

### 1.3 フロントマターフィールド

> **frontmatter の 64KB 上限（v2.1.340、2026-12-13 巡回で反映）**: プロジェクト / プラグイン由来のスキル・コマンド・エージェントは、ファイル先頭の frontmatter が **64KB を超えるとロードされない**。`/status` が該当ファイル名を表示する。長い `description` や大量の `allowed-tools` を frontmatter に詰め込むハーネスは要確認（本文側へ移すこと）。

> **`computer-use` は予約スキル名（v2.1.332、2026-12-13 巡回で反映）**: computer use をオンにした Mac では `computer-use` が予約名になり、**同名の自作スキル / コマンドはロードされない**（起動時に改名を促す通知が出る）。

| フィールド | 必須 | 説明 |
|:--|:--|:--|
| `name` | No | **コマンド名**（`/` メニューに表示され、タイプして呼び出す名前）。省略時はディレクトリ名。小文字英数字とハイフンのみ（最大64文字）。**2026-10 ドキュメント改訂で、personal / project のスキルディレクトリでも `name` がコマンド名を設定するようになった**（他のコマンドが同名を使っていない場合。ディレクトリ名でも引き続き呼び出せる。従来は表示ラベルのみでコマンド名はディレクトリ名固定だった）。プラグインスキルでは従来どおり最終セグメントを置き換える |
| `description` | 推奨 | スキルの用途と使用タイミング。Claude が自動適用の判断に使用。省略時は本文の最初の非空行を使用。スキル一覧では `when_to_use` との合算 1,536 文字で切り詰められるため主要ユースケースを冒頭に書く（旧記載の「250文字上限（v2.1.86）」は現行リファレンスから削除済み）。**山括弧は `&lt;` / `&gt;` として表示される**（2026-10-30 リファレンス改訂で明文化）: `<branch>` のようなプレースホルダを見せたい場合は `[branch]`（角括弧）に変えるか、`argument-hint: <branch>` 行に移す（claude.ai / Skills API にもアップロードするスキルは `argument-hint` 受理可否を要確認） |
| `when_to_use` | No | Claude がスキルを呼ぶべきタイミングの補足（トリガーフレーズ・リクエスト例等）。スキル一覧では `description` に連結され、合算 1,536 文字上限の対象。唯一アンダースコア区切りのフィールド |
| `argument-hint` | No | 引数ヒント。例: `[issue-number]` |
| `arguments` | No | 名前付き位置引数の宣言。スペース区切り文字列または YAML リスト。宣言順に引数位置へマップされ、本文の `$name` 置換で参照する |
| `disable-model-invocation` | No | `true` で Claude の自動呼び出しを禁止。手動 `/name` のみ。**サブエージェントへのプリロード（`skills` フィールド）対象からも外れ、セッションスコープのスケジュールタスクがそのスキルをプロンプトとして発火したときも実行されない**（2026-11-15 巡回で確認） |
| `user-invocable` | No | `false` で `/` メニューから非表示。バックグラウンド知識用 |
| `allowed-tools` | No | スキル有効時に許可なしで使えるツール |
| `disallowed-tools` | No | スキル有効時に**呼び出しを拒否**するツール（v2.1.152。スラッシュコマンドのフロントマターでも有効）。スペース / カンマ区切り文字列か YAML リスト。**2026-12-17 巡回で意味が変わった**: 公式の文言が「モデルの利用可能プールから取り除く（remove from the available pool）」→「**呼び出しを拒否する（Claude Code denies）**」に変わり、適用範囲も「`context: fork` なしの場合、スキル起動**後に Claude が行う呼び出し**に対し、そのターンの残りの間」と明確化された（`context: fork` ありならフォークされたサブエージェントの呼び出しに適用）。**ツール自体がモデルから見えなくなるのではなく、呼ばれたら拒否される**モデルなので、「使わせたくないツールは見せない」ことを期待する設計では**Claude が呼んで拒否される往復が発生する**。deny ルール同様、他のツールが残っている限り `EndConversation` はブロックできない |
| `model` | No | スキル有効時のモデル指定。上書きは当該ターンの残りにのみ適用され設定には保存されない（次のプロンプトでセッションのモデルに戻る）。`/model` と同じ値、または `inherit`。組織の `availableModels` 許可リストで除外された値は使われずセッションは現行モデルを維持する。**Auto Mode、および plan モードで分類器がコマンドをレビューする間は、auto mode が非対応のモデルも同様に使われない**（公式ドキュメント明文化）。`context: fork` と併用した場合はフォークされたサブエージェントのモデルを指す。**v2.1.330 以降、（`context: fork` 以外の）`model` 付きスキル実行中でも、サブエージェント・フォーク・コンパクション・`/recap` はセッションのモデルのまま**（スキルのモデルが波及しない） |
| `effort` | No | エフォートレベル (`low` / `medium` / `high` / `xhigh` / `max`。対応レベルはモデル依存)。**現在のターンの残りに適用**され、セッションの effort を上書きする（`CLAUDE_CODE_EFFORT_LEVEL` 環境変数は上書きしない。`context: fork` の場合はフォークされたサブエージェントの effort になる — 2026-10-30 ドキュメント改訂で適用範囲が明確化）。**v2.1.267 以降は Fable 5 / Opus 4.8 / Opus 4.7 のように既定 effort が固定されているモデルでも frontmatter の effort が適用される**（それ以前は固定が優先され frontmatter は無視されていた）。`maxEffortLevel` のキャップは引き続き適用される |
| `context` | No | `fork` でフォークサブエージェントコンテキストで実行。v2.1.218 から fork スキルは既定でバックグラウンド実行 |
| `agent` | No | `context: fork` 時のサブエージェントタイプ指定 |
| `background` | No | `context: fork` スキルのバックグラウンド実行を `false` でオプトアウト（v2.1.218）。**v2.1.337 以降は fork スキルに限らず、Desktop / クラウド / Remote Control セッションで実行中のスキルを「Run in background」でバックグラウンドへ移せる**（サードパーティプロバイダを除く）。`background: false` を書いたスキルは会話内に固定され、この移動を禁止できる（2026-12-13 巡回で反映） |
| `hooks` | No | スキルライフサイクルにスコープされたフック |
| `paths` | No | スキル自動適用を限定するglobパターン。カンマ区切り文字列またはYAMLリスト。パスマッチ時のみ自動読み込み。パターンは Claude のカレント作業ディレクトリ基準で、**メイン会話では同一 git worktree 内のサブディレクトリへ `cd` した後も primary working directory 基準のまま**。基準ディレクトリ外のファイル（`/add-dir` した兄弟 worktree 等）にはマッチしない（2026-11-21 のドキュメント改訂で明文化） |
| `shell` | No | インライン `` !`command` `` と ` ```! ` ブロックのシェル。`bash`（デフォルト）または `powershell`。`powershell` は [PowerShell ツール](tools.md)が有効な場合に機能する（Git Bash なしの Windows では既定 ON、Git Bash ありの Windows は claude.ai / Console アカウントで既定 ON、Bedrock / Vertex / Foundry と macOS / Linux / WSL は `CLAUDE_CODE_USE_POWERSHELL_TOOL=1` が必要。`0` でオフ） |
| `metadata` | No | 自由形式の YAML マップ（エンタイトルメント・カタログ情報等、自前ツーリングが読むためのデータ）。Claude Code は内容に基づく動作をせず、マップでない値は破棄。`paths` 等の既存フィールド名をキーに使わないこと |
| `license` | No | スキルのライセンス表記。[Agent Skills 仕様](https://agentskills.io)由来。Claude Code は受理するが動作には影響しない |
| `compatibility` | No | スキルの環境要件（想定プロダクト・システム前提等、最大500文字の文字列）。Agent Skills 仕様由来。Claude Code は受理するが動作には影響しない |

### 1.4 呼び出し制御

| フロントマター | ユーザー呼び出し | Claude 呼び出し | コンテキスト読み込み |
|:--|:--|:--|:--|
| (デフォルト) | Yes | Yes | 説明は常にコンテキスト内、全文は呼び出し時 |
| `disable-model-invocation: true` | Yes | No | 説明はコンテキスト外、全文はユーザー呼び出し時 |
| `user-invocable: false` | No | Yes | 説明は常にコンテキスト内、全文は呼び出し時 |

- **スタック呼び出し（v2.1.199）**: `/skill-a /skill-b do XYZ` のように先頭に並べたスキルは**最大6つ**（先頭+5つ）まで全てロードされ、末尾テキストが各スキルの `$ARGUMENTS` になる。**端末プロンプト限定**で、Agent SDK / `claude -p` では最初のスキルのみロードされ残りは引数扱い。展開は「インラインのユーザー呼び出し可能スキルでない最初のトークン」で停止する — フォーク実行されるスキル（`/code-review` 等）や引数が別コマンドで始まりうるスキル（`/loop` 等）を挟むとそこで展開が終わり、以降は展開済みスキル全部の引数テキストになる（2026-11-15 巡回で確認）
- **スラッシュ名を書く位置（2026-10 ドキュメント改訂で明文化）**: メッセージ**先頭**の `/name` は直接実行。**文中**に句読点なしの独立した語として書いた `/name`（例: `go ahead and /deploy to staging`）は直接実行されず、「そのメッセージ中で Claude がスキルを実行してよい」という**許可**として扱われる（実行するかは文脈から Claude が判断）。許可も与えたくない場合はスラッシュを付けずに言及する
- **フロントマターキーの表記ゆれ許容（v2.1.186）**: `display-name` / `default-enabled` / `fallback` / `metadata.*` は kebab-case / snake_case / camelCase を受理。YAML フロントマターが壊れている場合も silent fail せず空メタデータで本文をロード

### 1.5 変数展開

| 変数 | 説明 |
|:--|:--|
| `$ARGUMENTS` | スキル呼び出し時に渡された全引数 |
| `$ARGUMENTS[N]` | N番目の引数（0始まり） |
| `$N` | `$ARGUMENTS[N]` の短縮形。**v2.1.347 以降 `N` は1桁のみ**（10番目以降は `$ARGUMENTS[10]` を使う）。**大文字1〜2文字の直後に書いた `$N`（例: `ID$1`）はリテラルのまま残る**（`$20` 等の価格表記が引数で上書きされる問題の修正に伴う変更。2026-12-16 巡回で反映。公式 skills ページは本巡回時点で未追随＝changelog 先行） |
| `$name` | frontmatter `arguments` で宣言した名前付き引数。その位置に引数が無い場合は空文字列に展開される |
| `${CLAUDE_SESSION_ID}` | 現在のセッションID |
| `${CLAUDE_SKILL_DIR}` | スキルの `SKILL.md` があるディレクトリ |
| `${CLAUDE_EFFORT}` | 現在の effort level（low/medium/high/xhigh/max）。スキル本文に埋め込み可能（v2.1.120）。ultracode はレベルではないため現れない（v2.1.284 より前は ultracode 時に `xhigh` と報告されていたが、独立トグル化に伴い「ultracode は xhigh と報告」の注記は公式ドキュメントから削除された） |
| `${CLAUDE_PROJECT_DIR}` | **「通常はセッションを開始したディレクトリ」**（2026-12-17 巡回で訂正。公式の記述が「プロジェクトルート。hooks が受け取る値と同じ」→「usually the directory the session started in」に変わった。プラグインの components ページでも同じ訂正が入っている）。**`/cd` でセッションを移動した場合やサブディレクトリから起動した場合に、リポジトリルートとは限らない**点に注意。リポジトリルート前提で `${CLAUDE_PROJECT_DIR}/.claude/hooks/*.sh` を参照するハーネスは、サブディレクトリ起動で壊れうる |
| `${CLAUDE_PLUGIN_ROOT}` | プラグインのインストールディレクトリ（**プラグインスキルのみ**置換される） |
| `${CLAUDE_PLUGIN_DATA}` | プラグインの永続データディレクトリ（プラグイン更新をまたいで保持。**プラグインスキルのみ**置換される） |

`${CLAUDE_SKILL_DIR}` / `${CLAUDE_PROJECT_DIR}`（プラグインスキルでは `${CLAUDE_PLUGIN_ROOT}` / `${CLAUDE_PLUGIN_DATA}` も）は**本文と `allowed-tools` の Bash ルールの両方**で置換される。両方に同じ変数を使うと、同梱スクリプトを権限プロンプトなしで実行するスキルが書ける。

**プレースホルダが 1 つも引数を受け取らなかった場合**、末尾に `ARGUMENTS: <value>` が追加される（従来記載は「`$ARGUMENTS` が含まれない場合」）。プレースホルダとは `$ARGUMENTS`・`$1` 等のインデックス形式・名前付き引数を指す。インデックス形式でその位置に引数が無い場合はリテラルテキストのまま残り「受け取った」とは数えない。名前付きはその位置に引数が無くても空文字列に展開されるため「受け取った」と数える。

**リテラルの `$` を書く方法**: 数字・`ARGUMENTS`・宣言済み引数名の前の `$` をそのまま出すにはバックスラッシュでエスケープする（`\$1.00`）。それ以外の `$` の前のバックスラッシュはそのまま残る。エスケープは**直前の単一バックスラッシュのみ**有効で、`\\$1` は両方のバックスラッシュが残り `$1` は展開される。このエスケープは引数プレースホルダ専用で、`${CLAUDE_*}` 変数の置換は防げない。

**MCP サーバー由来スキルで無視されるフロントマター / 構文（v2.1.331+、2026-12-16 巡回で反映）**: サーバーがコンテンツを供給するため、`allowed-tools` / `disallowed-tools` / `hooks` / `model` / `effort` / `context` / `agent` / `background` / `shell` / `paths` / `metadata`、`` !`command` ``、`@` ファイル参照、`${CLAUDE_PROJECT_DIR}` / `${CLAUDE_SESSION_ID}` の置換は MCP スキルでは使えない。詳細は specs/claude/mcp.md §8.15 を参照。

**引数の値自体に `$1` / `$ARGUMENTS` のような文字列が含まれていても展開されない**（リテラル挿入）。例: 本文に `Summarize $0` があるスキルを `/summarize "$ARGUMENTS from yesterday"` で呼ぶと Claude には `Summarize $ARGUMENTS from yesterday` が届く。`${CLAUDE_*}` 変数（`${CLAUDE_SKILL_DIR}` 等）は引数を挿入した**後**に置換される。

### 1.6 動的コンテキスト注入

`` !`<command>` `` 構文でシェルコマンドをプリプロセッシングとして実行し、出力をスキルコンテンツに埋め込む:

```yaml
---
name: pr-summary
context: fork
agent: Explore
---

## PRコンテキスト
- PR diff: !`gh pr diff`
- 変更ファイル: !`gh pr diff --name-only`
```

> **注入コマンドの権限チェック（2026-09-17 ドキュメント改訂で明文化）**: 注入コマンドはレンダリング中に権限プロンプトを出さず、先に権限ルールと突合される。deny ルールにマッチすると `Shell command permission check failed for pattern "..."` で起動が中断。**auto モード以外**では、allow 以外の判定（ask ルール含む）でも同じエラーで中断するため、`allowed-tools` で事前承認しておく（deny / ask ルールは `allowed-tools` に関わらず中断）。**auto モードでは中断せず**、スキルは「まずこのコマンドを実行せよ」という指示付きでロードされ、Claude 自身の呼び出しが auto モードの通常チェックを通る（`agent` を設定したフォークスキルでは従来どおり中断）。

### 1.7 サブエージェントでの実行

`context: fork` で隔離されたサブエージェントコンテキストで実行。会話履歴にアクセスしない:

```yaml
---
name: deep-research
context: fork
agent: Explore
---

$ARGUMENTS を徹底的に調査してください。
```

`agent` フィールドで実行環境を指定: `Explore` / `Plan` / `general-purpose` / カスタムサブエージェント名。

v2.1.218 から `context: fork` のスキルは既定でバックグラウンド実行される。フォアグラウンドで実行したい場合はフロントマターに `background: false` を指定する。

**`background: false` を設定しなくても結果を待つケース**（2026-11-15 巡回で確認）:

- 非対話モード（`-p` / Agent SDK）
- `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` 設定時
- 同じフォークスキルの前回起動がまだ実行中のとき
- **セッションスコープのスケジュールタスクがそのスキルをプロンプトとして発火したとき**
- 動的ワークフロー内のエージェントがフォークスキルを呼んだとき（そのエージェントが待って結果を受け取る。**v2.1.295 より前**はバックグラウンド実行時に結果がメイン会話へ流れていた）

バックグラウンドで走るフォークは[バックグラウンドサブエージェントの縮小ツールセット](https://code.claude.com/docs/en/sub-agents#run-subagents-in-foreground-or-background)で動く（会話フォークと違い除外されない）ため、セット外のツールに依存するスキルは `background: false` にする。また、バックグラウンドのフォークスキルの編集はセッションのチェックポイント対象外で、`/rewind` では戻らない（git で戻す）。

> **注意（2026-09-13 リファレンス改訂で明文化）**: 名前に反して `context: fork` は「現在の会話のフォーク」（サブエージェントの fork 機能。会話履歴をすべて引き継ぐ）では**ない**。`agent` で指定したタイプの新規サブエージェントにスキル本文をプロンプトとして渡すだけで、会話履歴は見えない。タスクが会話履歴に依存する場合は `context: fork` ではなく会話のフォークを使う。

> フロントマターの真偽値は v2.1.218 から `true`/`false` に加え `yes`/`no`/`on`/`off`/`1`/`0`（大文字小文字不問）も受理される（スキル・プラグイン共通）。

### 1.8 ツールアクセス制限

```yaml
---
name: safe-reader
allowed-tools: Read, Grep, Glob
---
```

### 1.9 スキルのアクセス制御

- **全スキル無効化**: `/permissions` で `Skill` を deny
- **個別許可/拒否**: `Skill(commit)` / `Skill(deploy *)`
- **個別非表示**: `disable-model-invocation: true`

> **`allowManagedPermissionRulesOnly` とスキルの `allowed-tools`（v2.1.282）**: 組織が managed 設定で `allowManagedPermissionRulesOnly` を設定すると、project / personal スキル等の `allowed-tools` は**無視され**、列挙ツールは組織の managed ルールと通常の権限プロンプトを通る。セッション中に `allowed-tools` を無視されたスキルは `/status` で一覧できる。注入コマンド（`` !`cmd` ``）も managed ルールで allow されない限り通常の中断規則に従う。
>
> **deny ルールはエイリアス・非修飾名にもマッチする（v2.1.260 以降）**: `deny` ルールがスキル自身の名前ではなくエイリアスや非修飾名を指していても Claude Code はブロックする。`Skill(review)` はバンドルスキル `/code-review` をそのエイリアス `/review` 経由でブロックし、`Skill(deploy)` は `apps/web:deploy` として列挙される[ネストスキル](https://code.claude.com/docs/en/skills#where-skills-live)を非修飾名経由でブロックする。v2.1.260 より前は、修飾名で列挙されたネストスキルを非修飾名だけの deny ルールではブロックできなかった。
>
> **`allow` ルールは逆で、スキル自身の名前と Claude の呼び出しに現れた名前にしかマッチしない**。エイリアス経由の許可はできない。

### 1.10 バンドルスキル

Claude Code に同梱されるスキル:

| スキル | 用途 |
|:--|:--|
| `/big-bets [area or idea]` | **v2.1.354 で追加（2026-12-23 巡回で収載）**。クラウドセッションを起動し、**「最も収益を生む／最もコストを削れる仕事」を探索**する。**段階的ロールアウト中**のため `/` メニューに出るかは要確認。機能フラグ取得が有効なセッションが必要 |
| `/batch <instruction>` | コードベース全体の大規模変更を並列オーケストレーション。5〜30ユニットに分解し、ユニットごとに隔離 worktree のバックグラウンドサブエージェントが実装・テスト・変更の公開まで行う（2026-10 ドキュメント改訂で「PRを作成」から「変更を公開（publishes its change）」に表現変更）。git リポジトリ、または worktree を作成する `WorktreeCreate` フックが必要（**git 外での実行は v2.1.281 以降**） |
| `/update-config [request]` | 設定変更を自然言語で依頼すると該当する `settings.json` を Claude が編集する（コマンド許可・環境変数・フック追加等）。テーマ・モデルなどは `/config` を使う（2026-10 巡回でコマンド一覧収載を確認） |
| `/claude-api` | Claude API リファレンス素材の読み込み（Python/TS/Java等）。サブコマンド: `migrate` / `upgrade`（**v2.1.236+**。Anthropic SDK のメジャーバージョン移行、現在は Python `anthropic` 0.x→1.x） / `api-version`（**v2.1.307+**。コードを新しい [API バージョン](https://platform.claude.com/docs/en/api/versioning)向けに更新し、リクエストをそのバージョンへ切り替える） / `managed-agents-onboard`（引数なしは新規 Managed Agent 作成ウィザード。**v2.1.290+ で `<url>`**（そのページが記述する Managed Agent を構築）**と `<quickstart-name>`**（Console のクイックスタートテンプレート名。テンプレート名でない1語を渡すと有効な名前を列挙）を受理） / `managed-agents-secure [<agent-id>]`（**v2.1.304+**。Managed Agent の設定を [secure-deployment ガイド](https://platform.claude.com/docs/en/managed-agents/secure-deployment)と突合して監査。要 `ant` CLI） / `prompt-audit`（v2.1.221+） / `cost-optimize`（v2.1.247+） / `latency-optimize`（**v2.1.319+**。2026-11-13 巡回で確認。既存の Claude API コードのどこで時間を消費しているかを特定し、ユーザーの待ち時間を減らす変更を提案） / `build-eval`・`hillclimb`（v2.1.259+） / `preserved-thinking-migration`（2026-10-02 巡回で確認。preserved thinking ブロックを無効化する統合側の編集を検出・影響測定・修正提案） |
| `/artifact-capabilities` | 公開 artifact が使えるランタイム機能（コネクタ呼び出し等）のリファレンス読み込み（2026-10-02 巡回でコマンド一覧収載を確認） |
| `/artifact-diagramming` | artifact 内のダイアグラム作成ガイダンス読み込み（ライト / ダーク両対応のインライン SVG 等） |
| `/claude-in-chrome [task]` | Claude in Chrome でブラウザタスクを実行（ページテスト・フォーム入力・コンソールログ読み取り等）。Chrome 拡張接続時に利用可 |
| `/debug [description]` | セッションデバッグログの解析 |
| `/loop [interval] [prompt]` (`/proactive`) | プロンプトを定期的に繰り返し実行（v2.1.105 で `/proactive` エイリアス追加）。interval 省略で Claude がイテレーション間隔を自己調整、**prompt も省略すると組み込みのメンテナンスプロンプト（または自作の `loop.md`）を実行**（2026-11-05 commands リファレンスで確認） |
| `/code-review [low〜max\|ultra] [--fix] [--comment] [--stack] [--max-findings n\|all\|default] [--include-nits] [--include-pre-existing] [pr#\|branch\|path]` | 現在の diff、または指定した PR 番号 / ブランチ / パスを正確性バグ中心にレビュー。`/code-review high` のように effort level を指定可能。**`--comment` で GitHub PR / GitLab MR に指摘をコメント投稿**、**`ultra` レベルでクラウドの深層レビュー（ultrareview）を起動**（2026-11-05 commands リファレンスで確認。`/code-review ultra` が推奨呼び出しで `/ultrareview` はそのエイリアス扱いに）。v2.1.147 で `/simplify` からリネーム。v2.1.152 で `--fix` フラグ追加（レビュー結果をワーキングツリーに直接適用）。v2.1.215 で Claude による自動起動が廃止され、ユーザーの明示的な呼び出しのみに。**v2.1.353 でレビュー範囲が縮小（2026-12-20 巡回で反映。ハーネス影響あり）**: **コンパイラや型チェッカが捕まえるエラーを探すのをやめ、「実行時に表面化するバグ」に指摘を絞るようになった**（公式文言: `Changed Code Review to stop looking for errors your compiler or type checker would catch`）。**ハーネス観点: 型エラー・構文エラーの検出を `/code-review` に期待する設計は成立しない。lint / typecheck は CI またはフック（`PostToolUse` での `tsc --noEmit` 等）で別建てにすること**。なお公式 changelog は Claude Ship の Code Review エージェントについて述べているが、**ローカル `/code-review` も同じレビュー方針を共有している**とみなすのが安全側。**GitHub PR に加えて GitLab のマージリクエストにも投稿可能（v2.1.257 以降）**。`--post` で投稿を事前選択（`--post` は v2.1.227 以降）。**v2.1.288 で `--max-findings <n>|all` 追加**（通常上限より多く / 少なく指摘を報告。選択は `--max-findings default` を渡すまで再利用。エイリアス `/review` も同フラグ対応）。**公式ドキュメントが6ページに分割**（code-review-setup / -local / -pull-requests / -customize / -costs / -troubleshooting。2026-11-12 検出）。**v2.1.328 でレビュー方針が変更**: ほとんどのモデルで報告対象がバグと CLAUDE.md 違反のみに絞られ（reuse / simplification / efficiency のクリーンアップは `/simplify` へ分離）、各指摘に Important / Pre-existing / Nit の3段階重要度が付き、サマリ末尾に修正案が付く。クリーンレビュー時は「Code review found no issues.」と表示。**v2.1.329 でターゲット無指定時の挙動変更**: ほとんどのモデルでブランチ全体をデフォルトブランチと比較してレビュー（従来の「現在の diff」から変更。マルチコミットブランチで diff を失うバグも修正）。PR 番号 / URL 指定時は `gh pr diff` が拒否・失敗するとレビューせず停止（チェックアウト中ブランチを黙ってレビューする誤動作を排除）。**v2.1.339 で `--include-nits` / `--include-pre-existing` 追加**（2026-12-15 巡回で code-review-local ドキュメントから反映）: **Claude Opus 5.5 と Fable モデルでは `max` 未満の effort で nit（軽微な指摘）と pre-existing バグが既定で非表示**になり、これらのフラグ（片方または両方）で表示を戻す。既定の非表示はターミナルで有効で、**v2.1.347 以降は `claude -p` と Agent SDK にも適用**される。ただし **Claude がセキュリティ問題または `REVIEW.md` 違反と判定した指摘は nit / pre-existing でも常に表示**され、`claude -p` のテキスト / JSON 出力では `category` が `security` / `review-md` として示される。**ローカルレビューの `REVIEW.md` 参照はバージョン依存**: ルート `REVIEW.md`（`origin` の既定ブランチの最終 fetch 時点）は **v2.1.333 以降**、コミット範囲指定時 / ターゲット無指定時のサブディレクトリ `REVIEW.md` は **v2.1.334 以降**。`--max-findings` の上限は findings ツール経由で報告する場合 32 件。**v2.1.347 の変更（2026-12-16 巡回で反映）**: ①セキュリティ / `REVIEW.md` 由来の指摘にラベルが付き、**「Important」ラベルは廃止**（ラベルのない指摘はすべて重要、という整理）、②**ターゲット省略時は Graphite / git-town スタックの現在のブランチのみ**をレビューするようになった（スタック全体を見るには `/code-review origin/main...HEAD plus uncommitted changes`）。**v2.1.348 / ドキュメント改訂（2026-12-17 巡回で反映）**: ①**ターゲット省略時の比較対象が「ブランチの upstream」から「`origin` リモートの既定ブランチ」に変わった**（＋追跡済みファイルの未コミット変更。Graphite / git-town スタックでは v2.1.347 以降は親ブランチと比較）。**upstream 前提でレビュー範囲を見積もるハーネスは範囲が変わる**、②nit / pre-existing の非表示がターミナルに加え**クラウドレビューにも適用**され、あわせて**「見逃したバグを探す」挙動**が加わった、③**プロジェクトのレビュー規則は `CLAUDE.md` ではなく `REVIEW.md` に書くよう公式の案内が変わった**（従来「全レビューに規則を与えるには CLAUDE.md に書く」→「`REVIEW.md` に書く」）、④`/eval-builder` の Noise 指標は**隠された nit / pre-existing もカウントに含む**。**v2.1.352 の変更（2026-12-19 巡回で反映）**: ①**`--stack` 追加** — ブランチとその積み上げ元（stacked branches）を1回のレビューでまとめて見て **findings をブランチ単位でグルーピング**する。`--comment` と併用すると**各 finding はそれぞれのブランチの PR に投稿**される（v2.1.347 でターゲット省略時がスタックの現在ブランチのみになった件の、明示的な逆方向オプション）、②**nit / pre-existing の既定非表示と「見逃したバグを探す」挙動が `claude -p` / VS Code にも適用**された（Opus 5.5 / Fable の max 未満 effort。**CI でレビュー件数を閾値判定しているハーネスは件数が変わる** — 従来と同じ件数が要るなら `--include-nits --include-pre-existing` を明示する）、③`--fixx` のような誤記フラグに対してフラグ名と有効な一覧を表示するようになった|
| `/verify` | コード変更が実際に意図通り動くかをエンドツーエンドで検証（テストや型チェックだけでなく対象フローを実際に動かす）。v2.1.215 で Claude による自動起動が廃止され、ユーザーの明示的な呼び出しのみに |
| `/simplify [target]` | v2.1.152 で `/code-review --fix` のエイリアスとして復活。v2.1.154 でクリーンアップ専用レビュー（reuse / simplification / efficiency / altitude の**4エージェント並列**）に変更され、`/code-review --fix` のバグハンティングは行わなくなった。パスまたは PR 参照を渡して対象を指定可能（2026-11-05 commands リファレンスで確認） |
| `/eval-builder` | **`/code-review` と Claude Approvals カスタム分類器のテスト / チューニング**（2026-12-15 巡回で specs 未収載を解消。public beta）。リポジトリの Git 履歴から「バグを混入させ後で修正した PR」を探してテストセット化し、**マージ当時の状態で `/code-review` を走らせて取りこぼしを可視化**、漏れたバグに対する `REVIEW.md` ルールを書いて再テストする、という3ステップを対話で進める。2回目以降は保存済みテストセットを再利用。**要件**: Claude サブスクリプション（**API キー不可** — `ANTHROPIC_API_KEY` が設定されていると起動前に外す必要あり）、**v2.1.346 以降**、テレメトリ有効（`DISABLE_TELEMETRY` / `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` 等でオフになる）、バグ修正 / revert を含む履歴を持つ**フルクローン**、コードレビュー eval では **Claude Opus 5 以外のセッションモデル**（Opus 5.5 等）、ネイティブ Windows では Git Bash。**HIPAA 有効組織では利用不可** |
| `/workflows` | Dynamic workflows の実行状況表示（v2.1.154）。Claude にワークフロー作成を依頼するとバックグラウンドで数十〜数百のエージェントを跨いだ作業をオーケストレーション。v2.1.160 でトリガーキーワードが `workflow` → `ultracode` にリネーム |
| `/workflow-authoring` | 動的ワークフロースクリプト作成のリファレンスをロード（スクリプト API・再開挙動・品質パターン・実例）。通常は Claude がスクリプトを書く前に自動ロードするので、手で呼ぶのは保存済みスクリプトを手編集する前など。**動的ワークフローが有効な場合のみ利用可、要 v2.1.248 以降** |
| `/fewer-permission-prompts` | 読み取り専用 bash/MCP 呼び出しをトランスクリプトから検出し、プロジェクト `.claude/settings.json` への優先度付き allowlist 追加を提案（v2.1.111 で `/less-permission-prompts` として導入、現行コマンド名は `/fewer-permission-prompts`） |
| `/team-onboarding` | 新メンバー向けのプロジェクトオンボーディング資料生成（v2.1.101） |
| `/build-eval` | Claude を使ったアプリ向けの eval セットを構築する（**v2.1.259 以降**） |
| `/hillclimb` | 既存の eval に対してアプリを反復的に改善する（**v2.1.259 以降**） |
| `/ultrareview [PR\|branch]` | クラウドベースの包括的コードレビュー。**2026-11-05 commands リファレンスで「推奨呼び出しは `/code-review ultra`、`/ultrareview` はエイリアス」と位置づけが変更**。Pro / Max / Ultra では 3 回まで無料、以降は usage credits が必要。並列チェック・diffstat 表示（v2.1.111、v2.1.113 で改善）。CLI でも `claude ultrareview [target]` 非インタラクティブサブコマンドで CI/スクリプトから実行可能（`--json` 対応、終了コード 0/1、v2.1.120）。`--timeout <分>` で既定値を上書きできる。**既定タイムアウトは 45 分**（公式ドキュメント上、従来記載の 30 分から改訂）。`github.com` の PR をターゲットにした場合は `--post` で結果を PR に単一のプレーンコメントとして自分の GitHub アカウントから投稿できる（既定は `--no-post`。`--post` / `--no-post` は v2.1.227 以降） |

---

### 1.11 スキルコンテンツのライフサイクル（2026-10 ドキュメントで明文化）

- スキルは呼び出し時に**1メッセージとしてコンテキストに入り、以降のターンも残る**。`allowed-tools` の付与だけは次のユーザーメッセージでクリアされる
- **呼び出し済みコンテンツは自動再読込されない**: 呼び出し後に SKILL.md を編集しても、既にコンテキストに入ったコンテンツは後続ターンで自動更新されない（編集後に再呼び出しすれば新しい内容が入る）。コンテキストに残る前提の恒久的な指示として書くべき
- 同一内容の再呼び出しは「既にロード済み」注記のみが入る
- **コンパクション後は各スキルの先頭 5,000 トークンのみ再添付され、スキル全体で合計 25,000 トークンの予算**（新しい順に充当、古いものから落ちる）。**重要な指示は SKILL.md の冒頭に置く**のがハーネス設計上の根拠になる

### 1.12 注入コマンドの実行と失敗（2026-10 ドキュメントで明文化）

- `` !`<command>` `` は `shell` キーと環境により Bash / PowerShell で実行（`shell: bash` 指定で bash 不在だと**スキル起動自体が失敗**）。作業ディレクトリはセッションシェルの cwd（`cd` の影響を受ける）。bash では **stderr が stdout にマージ**される。出力がインライン上限を超えるとファイルパス＋プレビューになる
- **1つの注入コマンドの失敗でスキル起動全体が中断**する（`Shell command failed for pattern "..."` ＋ `[stderr]`）。bash では非ゼロ終了は原則すべて失敗だが、**検索・比較系コマンド（grep / find / diff 等）の exit 1 のみ正常扱い**（2以上は失敗）。PowerShell では対象コマンド集合が異なる（`grep` / `git diff` を含み `find` / `diff` を含まない）。失敗しうるコマンドには `|| true` を付けるのが安全

### 1.13 コミット前チェックの自動指示（v2.1.286+）

`verify` または `simplify` という名前のスキルがセッション開始時に存在すると、組み込みのコミット指示が「docs / tests 以外の変更では各コミット直前にそれを実行せよ」と Claude に伝える。条件: (1) enterprise / personal / project / additional-dir または `.claude/commands/` 由来（バンドル `/verify`・プラグイン・claude.ai 同期は対象外）、(2) Claude が呼び出せる（`disable-model-invocation: true` は対象外）、(3) `includeGitInstructions` をオフにしていない。また `/verify` はレシピ未記録でビルド / 起動した場合に `.claude/skills/verify/SKILL.md` へ手順を自己記録する（v2.1.200+。v2.1.205 以降は誤導箇所のみ更新）。

### 1.14 Claude がスキルに従わなくなった場合（2026-10 ドキュメント改訂でトラブルシュート節新設）

初回応答では従っていたスキルを途中から無視し始めた場合の切り分け:

- **毎回必ず守るべきルールを飛ばした**: ルールをフック（hooks-guide）に移す。スキルと一緒に配りたい場合はスキルの `hooks` フロントマターに定義する（呼び出し時からセッション終了まで有効）
- **判断込みで適用すべきガイダンスを飛ばした**: 「テストを実行」ではなく「**毎回の編集後に**テストを実行」のようにタスク全体へかかる表現にする（スキル本文は呼び出し時に入るだけで再読込されない）
- **コンパクションされた**: 再呼び出しで全文を復元する。コンパクション後は先頭しか残らないため重要指示は SKILL.md の冒頭へ（§1.11 参照）

## 2. 組み込みコマンド（Slash Commands）

`/` を入力して一覧表示。主要なコマンド:

> **タイポ時の挙動（v2.1.236）**: 存在しないコマンド、またはそのセッションで利用できないコマンドで Enter を押しても、最も近いコマンドへのファジーマッチで勝手に実行されることはなくなり、その旨が報告される。プレフィックス入力とエイリアスは従来どおり実行される。
>
> **コマンドメニューのマッチング挙動（2026-10 commands リファレンスで明文化）**:
>
> - **ハイライト**: `/` の後の文字がコマンド名またはエイリアスに、名前の先頭か語の途中の先頭からマッチした場合のみ最上位候補をハイライトする。`:` / `_` / `-` の区切り文字は無視される（`/adddir` → `/add-dir`、エイリアス経由で `/new` → `/clear`）。Enter でハイライト候補を実行（v2.1.236+）
> - **タイポ後**: 何もハイライトされない。近い候補はリストに残り Tab / 矢印キーで選択できるが、Enter は入力をそのまま送信し Unknown command を報告する
> - **利用不可コマンド**: メニューから省略される。何もマッチしない場合は `No commands match "/name"` を表示
> - **隠しコマンド**: `/heapdump` 等は意図的にメニューに出ず、部分一致でも現れない。フルネームをタイプした時のみ一覧表示・実行される

### 2.1 セッション管理

| コマンド | 説明 |
|:--|:--|
| `/clear [name]` (`/reset`, `/new`) | 会話履歴クリア。**名前を渡すと直前の会話に `/resume` ピッカー用のラベルを付けられる**（2026-11-05 commands リファレンスで確認）。同一プロセス内なら rewind メニューの previous-session エントリからも復元可 |
| `/compact [instructions]` | 会話コンパクション |
| `/resume [session]` (`/continue`) | セッション再開。**v2.1.285 以降、実行中のバックグラウンドセッションもピッカー / ID / 名前で resume 可能**: 現在の会話がバックグラウンドへ移り、この端末が実行中セッションにアタッチされる（空プロンプトで `←` を押すと agent view に戻る）。それ以前は実行中セッションの resume は拒否され `claude attach` を案内していた |
| `/rename [name]` | セッション名変更（名前なしで会話履歴から自動生成。`-p` 非対話モードでも利用可）。claude.ai / デスクトップアプリ含む全リネーム経路で制御文字・不可視文字をスペースに置換し 200 文字で打ち切る。不可視文字除去後に空になる名前は拒否（置換・上限は v2.1.221 以降） |
| `/rewind` (`/checkpoint`, `/undo`) | 会話/コードを前の状態に巻き戻し（v2.1.108 で `/undo` エイリアス追加。v2.1.191 で `/clear` 実行前からの会話再開に対応） |
| `/cd <path>` | 会話を保ったままセッションのワーキングディレクトリを移動（v2.1.169）。v2.1.206 でパス補完対応。**v2.1.246 以降、移動と同時に移動先ディレクトリの project / local 設定、プロジェクトスキル、そのディレクトリの設定が有効化するプラグインの MCP サーバーを読み込む**（`/reload-plugins` 不要）。ファイルアクセス権だけを足したい場合は `/add-dir` を使う。`Cd` 権限ルールで移動先を制限・禁止できる |
| `/branch [name]` (`/fork [prompt]`) | 会話のブランチ作成。v2.1.212 で `/fork` は会話を新しいバックグラウンドセッション（`claude agents` に独立表示）へコピーする挙動に変更。v2.1.221 から fork セッションは元のチェックアウトを共有せず自前の worktree を作成。`/fork` にプロンプトを渡すとコピーが即座に作業開始（なしなら agent view で初回プロンプト待ち）。**agent view を無効化している場合は `/fork` が forked サブエージェント（旧 `/subtask` 相当）を起動し、`/subtask` は利用不可になる**（2026-11-05 commands リファレンスで確認） |
| `/subtask` | 会話をコピーしたセッション内サブエージェントを起動（v2.1.212 で旧 `/fork` の挙動から改名） |
| `/export [filename]` | 会話をテキストエクスポート |
| `/exit` (`/quit`) | CLI終了 |
| `/btw [question]` | コンテキストに残らないサイドクエスチョン。回答画面で `c` キーを押すと生 Markdown をクリップボードへコピー（v2.1.163）。**引数なしで実行すると直近のサイドクエスチョンを表示し、過去の回答をブラウズできる**（未質問なら usage 行を表示。2026-11 commands リファレンス改訂で明記）。**サブエージェントのトランスクリプトを開いた状態の `/btw` はそのトランスクリプトから回答する**（v2.1.314+。そこからの後続 `/btw` は自分が尋ねたサイドクエスチョンのみ参照。agent team チームメイトのトランスクリプトからはメイン会話から回答。2026-11-04 ドキュメント改訂で収載）。ツールアクセスはなし |

### 2.2 設定・情報

| コマンド | 説明 |
|:--|:--|
| `/config` (`/settings`) | 設定インターフェース表示。v2.1.181 で `/config key=value` 構文により任意設定をプロンプトから直接変更可能（インタラクティブ / `-p` / Remote Control 対応、例: `/config thinking=false`）。`/config --help` でショートハンドキー一覧（v2.1.183）。v2.1.202 で「Dynamic workflow size」設定（動的ワークフローのエージェント数目安 small/medium/large）追加 |
| `/doctor [prompt-audit [path]]` (`/checkup`) | セットアップの総合チェックアップ。問題の診断と修正まで実行（v2.1.205 で強化・`/checkup` エイリアス追加）。CLAUDE.md の冗長部分の削減提案も（v2.1.206）。**v2.1.283 で `prompt-audit` サブコマンド追加**: チェックアップの代わりに CLAUDE.md・スキル等の設定ファイルを監査し、旧モデル向けの陳腐化した指示や矛盾する指示を洗い出す。**v2.1.305 で usage チェック追加**: Pro / Max / Team / Enterprise プランでは、直近7日間のプラン使用量を下げるために `/usage` が推奨する変更もチェックアップに含まれ、Claude が自分で実行できる変更は提案し、残りは助言（ユーザーが実行すべきコマンド等）として報告する。Remote Control 接続中は usage チェックは省略される。`disableBundledSkills` 有効時も `/doctor` はタイプすれば実行可能で、隠すには環境変数 `DISABLE_DOCTOR_COMMAND` か `skillOverrides` の `"doctor": "off"` を設定する |
| `/permissions` (`/allowed-tools`) | 権限設定。allow / ask / deny ルールをスコープ別に閲覧・追加・削除し、作業ディレクトリ管理と Auto mode の拒否履歴レビューを行う。**v2.1.246 で Auto mode タブが追加**され、Auto mode 分類器ルールの閲覧・編集もダイアログから可能に。応答中に実行するとダイアログが即座に開き、変更は同一ターンの次のツール呼び出しから適用される（v2.1.234 以降） |
| `/fast [on\|off]` | Fastモードトグル |
| `/model [model]` | モデル変更（v2.1.144 から現在セッションにのみ適用。新規セッションのデフォルト変更はピッカーで `d` キー、保存せず切り替えるだけなら `s` キー）。ピッカーの effort スライダを矢印キーで動かして effort を設定でき、低〜`xhigh` を選ぶと `modelSettings` にモデル別で保存される。**v2.1.284 以降、スライダに `ultracode` の位置はなく**（ultracode は `/effort` の独立トグルに移行）、レベル選択は ultracode の状態を変えない |
| `/effort [level\|auto\|status\|ultracode [on\|off]]` | エフォートレベル設定。引数なしで対話スライダ、レベル名で直接設定、`auto` で**現在のモデルの保存済みレベルをクリア**（他モデルのエントリと最上位の `effortLevel` は残る）、`status` で現在値を表示。`max` はセッション限定（設定ファイルには保存されない）。**v2.1.284 で ultracode が独立トグルに変更**: `ultracode` / `ultracode on` で現在の effort レベルのままセッションの ultracode をオン、`ultracode off` でオフ（`ultracode` 設定キーが `true` でもセッション単位でオフ可）。スライダでは **Tab** キーでトグル（`effortSlider:toggleUltracode`）。ultracode はもはや `xhigh` を強制せず、レベル変更でオフにもならない（v2.1.284 より前は ultracode 選択＝`xhigh` 強制・別レベル選択でオフ）。**v2.1.251 でモデルごとに既定 effort レベルを保存**するようになり、保存先は `effortLevel` ではなく設定キー [`modelSettings`](configuration.md)（user 設定）に変わった。モデルを切り替えても各モデルの設定が保持される。Claude の作業中に実行しても即時反映（キュー待ちしない）。v2.1.154 でスライダのラベルが「Speed」/「Intelligence」→「Faster」/「Smarter」に変更。v2.1.161 でダイアログが「Reduce motion」アクセシビリティ設定を尊重 |
| `/skill-doctor` | 読み込まれているスキルの**コンテキストコストと呼び出し頻度**を表示し、一度も呼ばれていないスキルと、その無効化方法を示す。最近使っていないプラグインも一覧化。対話セッションでは `/plugin` マネージャの **Stats** タブに開き、`-p` の非対話モードではテキスト出力。バンドルスキル・エンタープライズスキルは対象外。**v2.1.252 以降＋feature flag 取得が必要**で、feature flag 取得を止めているセッションと Remote Control 経由では利用不可（後者は `Skill usage reports are not available on this connection.` を返すため、セッションが動いているマシンの端末で実行する） |
| `/memory` | CLAUDE.md/オートメモリ管理 |
| `/output-style [style]` | 出力スタイルの一覧表示・切り替え（例: `/output-style concise`）。要 v2.1.269 以降。詳細（組み込みスタイル・カスタムスタイル・保存先）は [configuration.md](configuration.md) の `outputStyle` を参照 |
| `/hooks` | フック設定表示 |
| `/mcp [reconnect (<server>\|all)\|enable\|disable [<server>\|all]]` | MCPサーバー管理。v2.1.161 で未使用 claude.ai connector を「Show unused connectors」の下に折りたたみ表示に変更。**v2.1.284 で `reconnect all` 追加**（接続失敗・要認証の全サーバーを一括再試行） |
| `/status` | ステータス表示。v2.1.221 からセッション種別（`interactive` / バックグラウンドの `attached` / `unattended`）も表示。セッション間メッセージが有効なセッションでは自身の受信箱アドレスを `Peer address` 行（`uds:` プレフィックス）に表示。v2.1.243 で `Skipped sources` 行（`managed-settings.json` 等、存在するが上位の managed ソースが有効なため適用されない managed 設定ソース）と、Claude Code on the web 向けの GitHub 接続状況行（未接続なら `/web-setup` を案内）を追加 |
| `/list-agents` | Claude が到達可能なエージェント一覧（サブエージェント / 同一マシンの他セッション / クラウドセッション / 他マシンの Remote Control セッション）。エイリアス `/peers`。セッション間メッセージ機能の有無を確認する手段でもある（コマンド自体が未認識ならその機能を持たない）。ローカルセッションは作業ディレクトリも表示され、同名セッションの区別が可能 |
| `/context` | コンテキスト使用量の可視化 |
| `/usage` | 使用量・統計を統合表示。**v2.1.251 で Spend limit バーを追加**（Claude apps gateway 配下で spend limit がある開発者向け。ステータスライン用の `rate_limits.spend_limit` フィールドも追加）。（v2.1.118 で `/cost` と `/stats` を `/usage` に統合。両コマンドはタイピングショートカットとして残存、対応タブを開く。v2.1.149 で制限使用量を駆動する要因（skills / subagents / plugins / MCPサーバー単位のコスト）のカテゴリ別内訳を表示。v2.1.243 で Loops 内訳（ループ単位の実行回数・総トークン・1 実行あたりトークン・最終実行時刻）を追加し、暴走した `/loop` を特定しやすくした） |
| `/cost` | `/usage` のトークン使用量タブを開くショートカット。**v2.1.251 でセッション単位のプロンプトキャッシュ行を追加**（ヒット率・ミス・再キャッシュしたトークン数・warm/cold）。同じ情報はステータスラインスクリプト向けに `prompt_cache` オブジェクトとしても提供される |
| `/stats` | `/usage` の日次使用量・セッション履歴タブを開くショートカット |
| `/insights` | セッション分析レポート（プロジェクト領域、操作パターン、摩擦点） |
| `/usage-credits` | 追加使用量情報（v2.1.113 で Remote Control クライアントからも利用可能に。v2.1.144 で `/extra-usage` から改名、旧名もエイリアスとして残存。v2.1.161 で Team / Enterprise admin に再ログインを開始する代わりに組織 usage settings ページへ案内するよう修正。v2.1.236 で `/usage` が Team / Enterprise メンバーにも usage-credits の消費行を表示するようになり、未消費時は 0% の行を表示）。billing 権限のない Team / Enterprise メンバーは、ブラウザで課金設定を開く代わりに CLI から admin へ usage-credits リクエストを送信する（admin に通知される旨をダイアログで確認後）。SSH 等でブラウザを開けない場合は URL をテキスト表示（v2.1.205 以降。それ以前は何も表示されなかった） |
| `/tui [classic\|fullscreen]` | 端末 UI レンダラーを設定し再起動（v2.1.110。`fullscreen` でフリッカーフリーの alt-screen レンダラー）。**v2.1.327 以降は `classic` がクラシックレンダラーの正式名**（`default` も引き続き有効）。引数なしで現在のレンダラーを表示（2026-11-20 commands リファレンス改訂で確認） |
| `/focus` | フォーカスビュー切替（v2.1.110。brief・focus モードは v2.1.101 で改善）。直近プロンプト＋ツール呼び出し1行サマリ（編集 diffstat・ターン内に起動したサブエージェント数・完了済みバックグラウンドタスク通知の集約カウント）＋最終応答のみ表示。選択はセッションをまたいで保持され、settings の `viewMode` で上書き可。フルスクリーン描画時のみ利用可。**Remote Control クライアントからは `/focus [on\|off]` で保存済み選択を変えずに現セッションのみ切替（v2.1.281 以降）**。VS Code 拡張は `viewMode` と独立した拡張設定の Focus ビューを持つ |

### 2.3 開発ワークフロー

| コマンド | 説明 |
|:--|:--|
| `/init` | CLAUDE.md の自動生成。`CLAUDE_CODE_NEW_INIT=1` でスキル・フック・個人メモリファイルも案内するインタラクティブフローに切替。OpenAI Codex / Google Gemini CLI の設定を検出した場合は `/import` での取り込みを提案する |
| `/diff` | ワーキングツリーの変更（Claude の編集を含む）をレビューする。フルスクリーンレンダリング時は会話の横に **diff パネル**を開き、Claude の編集に追随して更新され続ける（`/diff` 再実行かヘッダの `✕` で閉じる）。要件はフルスクリーン・git リポジトリ・端末幅 110 桁以上・**v2.1.287 以降**（v2.1.260 で導入後、公式ドキュメントが要件バージョンを v2.1.287 に引き上げ）で、満たさない場合（classic レンダラ等）は `cc-plugin-diff` mod 由来の **diff ダイアログ**（ソースピッカー・`ask` ボタン・Tab 操作付き）が開く。従来の diff ビューア（プロンプト位置に開き Esc で閉じる）になるのは mod を無効化した場合のみ（2026-11-15 巡回で記述更新）。端末幅 144 桁以上なら Claude がファイル編集を始めた時点で自動的に開く。パネルでは行をマウス選択して次のプロンプトに添付でき、`Ctrl+X B`（`app:cycleDiffBase`）で比較基準を「今セッションの変更 → 未コミット全体 → 既定ブランチからの分岐点以降」と巡回する（プロジェクトごとに記憶）。テスト・生成ファイルと当セッション以前の変更は折りたたまれる |
| `/plan [open\|description]` | Claude に作業前の計画を書かせる。説明を渡すとそのタスクで即座に開始（例: `/plan fix the auth bug`）。**`/plan open`（ローカルターミナルセッション、2026-12-18 巡回で収載）でセッションの計画をサイドバーまたはエディタで開く。エディタで開いた場合は Claude Code がプランモードも有効化する**。**v2.1.348 以降は既定でサイドバーに計画を出し、Claude は `ExitPlanMode` を呼ばずに計画を実行する**（従来は必ずプラン モードに入った）。**セッション開始時に設定ファイルまたはプラグインの `hooks/hooks.json` のフック `matcher` に `ExitPlanMode`（`*` を含む）が入っていると、代わりに従来のプラン モードに入る** — 詳細と含意は [hooks.md §5](hooks.md) 参照。`EnterPlanMode` ツールの説明も「plan mode またはサイドバーで設計させる」に改訂された |
| `/notifications` | **v2.1.348+（段階ロールアウト。2026-12-18 巡回で収載）**。そのセッションの通知（期限切れ間近のログイン、サインインが必要な MCP サーバー等）を一覧する。`/` メニューに出ているかで提供可否を判断する |
| `/project [id\|address\|clear] [--save]` | **v2.1.345+（Enterprise プランの beta、機能フラグ取得が必要。2026-12-18 巡回で収載）**。このセッションの使用量レポートを紐づける claude.ai Project を設定する。引数なしで現在の Project を表示、`--save` 付きで同一フォルダで開始する以後のセッションにも保存（`clear --save` で解除）。設定は Claude Code 再起動までで、v2.1.347+ のバックグラウンドセッションは再起動を跨いで保持。`claude -p` や agent team の split pane には環境変数 `CLAUDE_CODE_ATTRIBUTION_PROJECT` を使う。優先順位は 環境変数 > `/project` > 設定ファイルの `attributionProject` > 組織既定（ただし managed settings が `attributionProject` を設定している場合は `/project` より優先） |
| `/powerup` | Claude Code機能のインタラクティブレッスン＋アニメーションデモ |
| `/security-review` | セキュリティ脆弱性分析 |
| `/review [effort] [flags] [target]` | **v2.1.223 以降は `/code-review` のエイリアス**（同じ effort レベル・フラグ・ターゲットを受け付け、レベル省略時は最後にタイプした low〜max レベルを再利用）。それ以前は独立コマンドで、GitHub PR の単一パス読み取り専用レビュー（引数なしでオープン PR 一覧から選択。v2.1.186〜v2.1.201 は `/code-review medium` と同じマルチエージェントエンジン） |
| `/dataviz` | チャート・ダッシュボード設計ガイダンススキル（カラーパレットバリデータ付き）（v2.1.198） |
| `/commit-push-pr` | **2026-11-05 巡回で再確認: 公式 commands リファレンスに引き続き収載なし**（2026-11-03 に一覧から消失、削除済みコマンド表＝`/pr-comments` / `/vim` / `/ultraplan` にも履歴記載なし。2日連続の不在のため整理ミスではなく削除とみなす）。**2026-12-26 巡回で決着。以降この件を未決として扱わないこと**: 今回取得した全 239 本文のうち `commit-push-pr` の字面を含むのは `changelog.md` の過去リリース行3件だけで（v2.1.20 / v2.1.206 / v2.1.229）、`code.claude.com/docs/.well-known/search` のサイト横断検索でも changelog 以外に当たらなかった。**`specs/claude/changelog.md` の 2026-11-03 の回の要約に残る「削除か整理か不明。次回巡回で要確認」は本行で解決済み**（あちらは過去回の記録なので書き換えない）。commit→push→PR作成。v2.1.206 でリポジトリの push remote（`remote.pushDefault` または唯一のremote）への `git push` を自動許可。v2.1.229 で `--force`/`--amend`/`--no-verify` 等の危険フラグを含む git/gh コマンドは自動承認しないよう変更 |
| `/changelog` | **v2.1.345 で `/release-notes` から改名**（旧名も引き続き有効。2026-12-13 巡回で反映）。**最後の更新以降の変更**を表示し、検索できる（従来はインタラクティブバージョンピッカー付きの変更ログ表示） |
| `/sandbox` | サンドボックスモード切替 |
| `/schedule [description]` | クラウドスケジュールタスク（旧称 routines）の作成・更新・一覧・実行。直近の実行履歴も対話で確認可。エイリアス `/routines`（2026-11-05 commands リファレンスで確認） |
| `/autofix-pr [prompt]` | 現在のブランチのPRを監視するクラウドセッション（Claude Code on the web）を起動し、CI失敗・レビューコメントに自動で修正pushする Auto-fix を有効化。`gh pr view` でPRを検出。プロンプトで対応方針を指定可（例: `/autofix-pr only fix lint and type errors`）。`gh` CLI とweb版アクセスが必要 |

### 2.4 環境・インテグレーション

| コマンド | 説明 |
|:--|:--|
| `/add-dir <path>` | ワーキングディレクトリ追加 |
| `/agents` | ~~サブエージェント管理~~ **v2.1.198 でウィザード削除**。サブエージェントの作成・管理は Claude に依頼するか `.claude/agents/` を直接編集 |
| `/skills` | スキル一覧。type-to-filter 検索ボックスで即座に絞り込み（v2.1.121。v2.1.247 から name だけでなく description / source も検索対象）。`t` でトークン数ソート、`Space` または `Enter`（`Enter` は v2.1.247+）で Claude と `/` メニューに対する可視性をサイクル、`Esc` で保存して閉じる。プラグインスキル・frontmatter に `disable-model-invocation: true` を持つスキル・managed settings や `--settings` の `skillOverrides` 対象のスキルはサイクル不可 |
| `/plugin` | プラグイン管理（マーケットプレース、インストール、有効化/無効化）。`claude plugin prune` で孤立した自動インストール依存を削除、`plugin uninstall --prune` でカスケード削除（v2.1.121）。**【2026-12-29 巡回で収載。アンインストールでは消えないもの】アンインストールしても、そのプラグインの MCP サーバーに対するサインイントークンは手元に残り、失効（revoke）もされない**。サービス側が接続済みアプリを一覧できるなら、そこから Claude Code を削除する必要がある（**プラグインを外せば権限も切れる、と考えてはならない**）。マーケットプレース browse ペインに projected context cost（ターン当たり・呼び出し当たりのトークン推定）を表示（v2.1.143）。Discover/Browse 画面でインストール前にプラグインが提供する commands / agents / skills / hooks / MCP/LSP サーバーをプレビュー（v2.1.145） |
| `/plugin list` | インストール済みプラグイン一覧表示。`--enabled` / `--disabled` フィルタ対応（v2.1.163） |
| `claude plugin enable/disable` | 依存関係を強制。`disable` は他の有効プラグインの依存先を拒否し disable-chain ヒントを表示。`enable` は推移的依存を強制有効化（v2.1.143） |
| `claude plugin configure <plugin>` | プラグインのオプション一覧と未設定項目を表示。`--values-stdin` で stdin から読んだ新値を保存（v2.1.285）。`claude plugin install --config` では `<server>.<key>=<value>` 形式でバンドル `.mcpb` MCP サーバー自身の設定もインストール時に指定可能（`/plugin` → Configure を経ずに起動できる）。**v2.1.292 で `claude plugin install --marketplace <source>` 追加**: 未登録ならマーケットプレースを追加（`claude plugin marketplace add` と同じポリシーチェック下）してからそのプラグインをインストール |
| `/reload-plugins` | プラグイン変更の即時反映（v2.1.221 から `/plugin` 経由のインストールは安全な場合、実行不要で即時有効化）。インストールサマリーの文言は `Run /reload-plugins to apply.` に変更（旧 `to activate.`） |
| `/plugin-authoring` | mod 作成時に Claude が参照するリファレンスをロードする（組み込みプラグイン `cc-plugin-plugin-authoring` のスキル。`/plugin` で無効化可。v2.1.287 以降） |
| `/reload-skills` | スキル / コマンドディレクトリを再スキャン。セッション再起動不要。利用可能スキル数と増減数を報告する |
| `/desktop` (`/app`) | デスクトップアプリでセッション継続 |
| `/remote-control` (`/rc`) | リモートコントロール有効化 |
| `/teleport` (`/tp`) | Claude Code on the web のクラウドセッションをこの端末に引き込む（ピッカー→ブランチfetch＋会話履歴ロード）。claude.ai サブスクリプション認証が必要 |
| `/tasks` (`/bashes`) | 現在セッションのバックグラウンド作業（完了済みサブエージェント含む）の表示・管理。v2.1.242 以降、各サブエージェントが動いたモデルを行に表示し、サブエージェント定義（またはフォーク元スキル）が `effort` を設定している場合は effort レベルも併記する |
| `/web-setup` | ローカルの `gh` CLI 認証情報で GitHub アカウントを Claude Code on the web に接続。**v2.1.248**: `gh` のトークンに `workflow` スコープが無い場合、巨大リポジトリへの push が拒否されうる旨を警告する |
| `/remote-env` | クラウドセッションのデフォルト環境をピッカーで選択（ユーザー設定 `remote.defaultEnvironmentId` に保存） |
| `/ide` | IDE連携管理 |
| `/chrome` | Chrome設定。v2.1.154 で "Select browser…" を選択することで複数接続済みブラウザから使用ブラウザを指定可能（チャット内でも実行時に選択可） |
| `/voice [hold\|tap\|off]` | 音声入力トグル。モード（ホールド / タップ）指定での有効化も可。要 claude.ai アカウント（2026-11-05 commands リファレンスで確認） |
| `/color` | プロンプトバー色変更 |
| `/copy [N]` | レスポンスのコピー（インタラクティブピッカー。Nで直接指定。`w`キーでファイル書き出し） |
| `/login` / `/logout` | 認証 |

### 2.5 MCP プロンプト

MCPサーバーが公開するプロンプトは `/mcp__<server>__<prompt>` 形式でコマンドとして表示される。

### 2.6 その他の組み込みコマンド

2026-08-21 巡回で公式 commands リファレンスと突合し、未収載だったコマンドを補完。

| コマンド | 説明 |
|:--|:--|
| `/goal [condition\|clear]` | ゴールを設定し、条件を満たす（または別の理由でクリアされる）までターンをまたいで作業を継続。引数なしで現在（または直近に達成した）ゴールを表示。クリアは `clear` のほか `stop` / `off` / `reset` / `none` / `cancel` も受理（2026-11-05 commands リファレンスで確認）。`CLAUDE_CODE_GOAL_CHECKIN_MINUTES` で停滞時の自動チェックイン間隔を制御 |

**`/goal` がクリアされる条件**: ①条件達成、②評価モデルが「条件は達成不能」と判断（トランスクリプトに理由付きで failed 記録）、③**ユーザーが直さない限り解消しないエラーでターンが失敗**、④`/goal clear`。③は `Goal cleared after an unrecoverable error` で始まり `Run /goal again to continue` で終わる警告を表示し、以下の4種のみが該当する:

- 認証失敗（Claude Code 自身が認証情報を管理している場合のみ。Desktop / VS Code 拡張 / クラウドセッションなどホスト側が管理する場合はホストが復旧するためゴールは維持される）
- クレジット残高の枯渇
- auto-compaction でも解消できないコンテキストあふれ
- 利用不可のモデル

**アイドルチェックインの上限（v2.1.246）**: バックグラウンド作業がゴール評価を待たせている間、アイドルセッションから自動的に開始されるチェックインは **ユーザーのプロンプト間で 1 ゴールあたり最大 3 回**。3 回目のチェックインで「次のプロンプトまでアイドルチェックインを停止する」旨を告知し、ユーザーが次のメッセージを送るとさらに 3 回分が許可される（v2.1.245 以前は上限なし）。

レート制限・サーバー過負荷などの一時的エラーではゴールはクリアされない。ハーネス設計上、`/goal` を長時間の自律ループに使う場合はこの4条件が実質的な停止点になる。

**一時的エラー後の自動リトライ / 一時停止（v2.1.269、対話セッションのみ）**: 上記4種以外のエラーでターンが失敗した場合、原因を1行表示した上で挙動が分岐する:

- **リトライ**: サーバー過負荷・接続断など自然解消しがちな失敗は `Goal still active` で始まる通知に次回試行までの待ち時間を表示して自動リトライ。**3回の自動リトライ後は一時停止に移行**
- **一時停止**: API レート制限・claude.ai 利用上限・ターンを終了させた hook など、リトライしても繰り返すだけの失敗は `Goal paused` で始まる通知に原因を表示して待機。利用上限リセット待ち（`autoContinueAtUsageLimit`）中ならリセット時にゴール作業を再開

いずれの状態でもユーザーがメッセージを送れば即座に次のターンが開始される。`CLAUDE_CODE_GOAL_CHECKIN_MINUTES=0` はチェックインに加えて**自動リトライも無効化**する。
| `/recap` | 現在のセッションの1行サマリをオンデマンド生成（離席後に自動表示されるリキャップの手動版）。v2.1.236 で 400 文字・語境界で打ち切り |
| `/background [prompt]` | 現在のセッションをバックグラウンドエージェントとしてデタッチし端末を解放。プロンプトを渡すとデタッチ前に最後の指示を送る。エイリアス `/bg`（2026-11-05 commands リファレンスで確認） |
| `/stop` | バックグラウンドセッションを停止（アタッチ中のみ表示）。トランスクリプトと worktree は保持。停止せずデタッチするには `/exit` |
| `/artifacts` | 自分が所有する、または共有された Artifact 一覧を表示し、セッションへの添付・ブラウザで開く・リンクのコピーを行う。Artifact が利用可能な環境でのみ使用可（v2.1.208 以降。`Enter` での添付は v2.1.216 以降） |
| `/auto-mode-setup` | プロジェクトと直近セッションから `autoMode.environment` エントリのドラフトを生成し、レビューしてユーザー設定へ保存する。Pro / Max / Ultra / Team プランかつ v2.1.228 以降（ネイティブ Windows は v2.1.233 以降）。**Enterprise プランまたは Claude Console API キーでは v2.1.283 以降**（2026-11 commands リファレンス改訂で収載） |
| `/advisor [model\|off]` | **【非推奨。2027年1月に停止】**（v2.1.353 で告知。2026-12-20 巡回で反映。停止日と `CLAUDE_CODE_ENABLE_DEPRECATED_ADVISOR` による延命は [configuration.md](configuration.md) の `advisorModel` 参照）。**公式推奨は「`/model` で単一の強いモデルを選ぶ」**。以下は停止までの仕様。Advisor ツール（タスク中の要所で第2のモデルに助言を求める）の有効化 / 無効化。`fable` / `opus` / `sonnet` / 完全なモデル ID を受け付ける。引数なしではピッカーが開く。**v2.1.260 以降はターミナルのピッカーが無い環境でも動作する** — `-p` の非対話モード、Agent SDK、デスクトップアプリ、Remote Control 経由。これらの環境では引数なしの `/advisor` が現在の advisor とエイリアス一覧をテキストで表示し、`/advisor <model>` で設定、`/advisor off` で無効化する。Remote Control クライアントやリモートワーカーに接続したセッションでの選択は**そのセッション限定**で `advisorModel` 設定は書き換えない |
| `/autocompact [auto\|<tokens>]` | 自動コンパクション発動のコンテキスト使用量を設定（例 `500k`、`auto` でモデル既定に戻す） |
| `/deep-research <question>` | **バンドルワークフロー**。Web 検索を fan-out し、ソースを取得・相互検証して引用付きレポートを合成。検証エージェントがレート制限・API エラー等で確認できなかった主張は「反証」ではなく **unverified** として報告される |
| `/run` | **バンドルスキル**。テストだけでなく実アプリを起動・操作して変更の動作を確認 |
| `/run-skill-generator` | **バンドルスキル**。プロジェクト固有のビルド / 起動 / 操作手順をスキルとして生成し、`/run` と `/verify` に教える |
| `/design [brief]` | **バンドルスキル**（リサーチプレビュー、v2.1.234 以降）。Claude Design のアートボードワークフローを CLI / Claude Code Desktop に持ち込み、Artifacts 基盤で編集可能なアートボードのキャンバスを公開する。ブリーフを渡すと UI 案を複数生成し、ユーザーが選んだ案を Claude に実装させる流れ。Pro / Max / Team / Enterprise、かつ [Artifacts が利用可能なセッション](https://code.claude.com/docs/en/artifacts#availability)で利用可。アカウントで保存が有効ならキャンバス上でアートボードを編集して新バージョンを公開でき、無効ならドラフトの閲覧と PNG / PDF エクスポートのみ。2026-09-01 巡回で公式 commands リファレンスに収載されたことを確認。2026-09-30 の commands リファレンス改訂で「Design artifact」の呼称が「**Claude Design** artifact」に変更。**2026-11 commands リファレンス改訂で要件が「v2.1.265 以降＋[Design テンプレートが利用可能なアカウント](https://code.claude.com/docs/en/artifacts#start-from-a-slides-design-or-docs-template)」に変更**: 組織が Design テンプレートをオフにしていると `/design` はデザインを作らない。Artifacts が無い Bedrock / Vertex / Foundry / AWS 上の Claude Platform では利用不可。**サブコマンド `/design consent` / `/design revoke`**: Claude Design へのアクセスを許可 / 取り消す。Claude の応答が `/design consent` の実行を求めてきたら自分でタイプする（2026-11-05 commands リファレンスで確認） |
| `/slides [brief]` | **バンドルスキル**。ブリーフから新規プレゼンテーションを **Claude Slides** [artifact](https://code.claude.com/docs/en/artifacts#make-a-slide-deck) として作成する（例: `/slides a quarterly review of the platform team`）。要 v2.1.265 以降＋Artifacts が利用可能なセッション＋Slides テンプレートが利用可能なアカウント。2026-09-30 巡回で公式 commands リファレンスへの収載を確認 |
| `/design-sync [hint]` | **バンドルスキル**。リポジトリの React デザインシステムを変換して Claude Design にアップロードし、生成デザインに実コンポーネントを使わせる。claude.ai への接続が必要なため Bedrock / Vertex / Foundry / AWS 上の Claude Platform / Claude apps gateway 経由では利用不可。**アップロード先のスタンドアロン claude.ai/design サイトは 2026-12-14 までに閉鎖予定**（2026-11 commands リファレンス改訂で明記。[移行ガイド](https://support.claude.com/en/articles/17440474-migrate-from-standalone-claude-design-to-claude)参照） |
| `/design consent`, `/design revoke`, `/design-login` | **v2.1.349 で削除**（2026-12-18 巡回で反映）。スタンドアロン claude.ai/design が閉鎖したため。**`/design-sync` はこれらを必要としなくなった**（それ以前のバージョンでは `/design-sync` が求めた場合に `/design-login` を実行する）。あわせて `/design-sync` は **Design System artifact へのみ公開**するよう変更された |
| `/fewer-permission-prompts` | **バンドルスキル**。トランスクリプトから頻出の読み取り専用 Bash / MCP 呼び出しを抽出し、プロジェクト `.claude/settings.json` に優先度付き allowlist を追加 |
| `/import [codex\|gemini\|cursor] [--dry-run] [--yes]` | 他のコーディングエージェント（OpenAI Codex / Google Gemini CLI / **Cursor**）の設定（指示ファイル・MCP サーバー・コマンド・サブエージェント・スキル）を Claude Code に取り込む。**Cursor からの取り込みは v2.1.265 以降**（2026-11 commands リファレンス改訂で収載）。`-p` の非対話モードでは検出結果と確認用コマンドを表示する。Bedrock / Vertex / Foundry / AWS 上の Claude Platform / Claude apps gateway 経由、および feature flag 取得を止めたセッションでは利用不可 |
| `/statusline` | ステータスラインの設定。引数なしでシェルプロンプトから自動構成 |
| `/keybindings` | キーボードショートカット設定ファイル（`~/.claude/keybindings.json`）を開く。キー名は**大文字小文字を区別しない**（`K` は `k` と同一。Shift 併用は `shift+k` と明記する必要がある）。`wheelup` / `wheeldown` がマウスホイールイベントとして指定でき、既定で `scroll:lineUp` / `scroll:lineDown` にバインドされている。未知のアクション名を指定したバインドは v2.1.246 からスキップされ（既定バインドが維持され `--debug` で警告）、以前はそのキーが無効化されていた。v2.1.247 で `chat:queueSubmit`（既定 `Ctrl+X Enter`。作業中でも割り込まずキューに積む送信。オートコンプリート表示中でも送信される）と `select:pageUp` / `select:pageDown` / `select:first` / `select:last`（PageUp / PageDown / Home / End。適用は `/skills` メニュー。`/model` 等では既定の PageUp / PageDown が使われ Home / End は無視）を追加。キー名に `pageup` / `pagedown` / `home` / `end` が使えるようになった。`ctrl+x` を単独キーとして奪うには `ctrl+x` で始まる既定チョードを**全て** `null` にする必要がある（現行既定は Chat の `ctrl+x ctrl+k` / `ctrl+x ctrl+e` / `ctrl+x enter` / `ctrl+x ctrl+a` / `ctrl+x ctrl+s` / `ctrl+x tab` / `ctrl+x ctrl+=` / `ctrl+x ctrl+-` / `ctrl+x ctrl+_` / `ctrl+x =` / `ctrl+x -`、Task の `ctrl+x ctrl+b`、DiffPanel の `ctrl+x b`、Pane の `ctrl+x left/right/up/down/x`、PaneField の `ctrl+x x` と増えており、公式 keybindings ページの既定一覧で確認するのが確実。2026-11-15 巡回で更新）。再バインド不可: `Ctrl+C` / `Ctrl+D` / `Ctrl+M`（Enter として届く）/ `Ctrl+[`（Escape として届く）/ `Ctrl+I`（Tab として届く）/ `Ctrl+H`（ASCII backspace）/ Caps Lock。非 Latin レイアウト（キリル等）では Kitty キーボードプロトコル対応端末なら US 配列の物理位置でマッチし、AZERTY 等の Latin 系再配置レイアウトでは「そのキーが打つ文字」でマッチする（v2.1.247 以前は Kitty プロトコル端末の非 Latin レイアウトで Ctrl ショートカットが発火しなかった）。**2026-09-10 時点のリファレンスで 2 つのコンテキストが追加**: `EffortSlider`（`/effort` を引数なしで実行したときのスライダ。`effortSlider:thisSessionOnly`、既定 `s` = 選択中の effort をそのセッションのみに適用。要 v2.1.257 以降。**v2.1.284 で `effortSlider:decreaseEffort`（既定 Left）/ `effortSlider:increaseEffort`（既定 Right）/ `effortSlider:toggleUltracode`（既定 Tab。ultracode が利用可能な場合のセッション単位トグル）が追加され矢印・Tab キーも再バインド可能に**。再バインド不可は Enter / Escape のみとなった）と `Agents`（`claude agents` のエージェントビュー。`agents:switchView` 既定 `Ctrl+S` = セッションのグルーピングを state / directory で切替、`agents:togglePin` 既定 `Ctrl+T` = 選択セッションのピン留め。要 v2.1.257 以降。**エージェントビュー表示中は `Agents` のバインドが `Chat` / `Global` の同一キーより優先**され、例えば `Ctrl+S` は `chat:stash` ではなくグルーピング切替になる。またエージェントビューでは単打のみ発火するため、`chat:externalEditor` の `Ctrl+X Ctrl+E` チョードは効かず `Ctrl+G` を使う） |
| `/theme` | カラーテーマ変更（`auto`・light/dark・色覚多様性対応（daltonized）・ANSI テーマ等）。**`~/.claude/themes/` またはプラグイン由来の[カスタムテーマ](https://code.claude.com/docs/en/terminal-config#create-a-custom-theme)も選択でき、「New custom theme…」から新規作成できる**（2026-11 commands リファレンス改訂で収載） |
| `/scroll-speed` | マウスホイールのスクロール速度をインタラクティブ調整（フルスクリーン描画時） |
| `/terminal-setup` | Shift+Enter 等の端末キーバインド設定（VS Code / Cursor / Alacritty / Zed 等、必要な端末でのみ表示） |
| `/install-github-app` | リポジトリへの Claude GitHub App インストール（GitHub Actions ワークフロー・シークレット設定も任意で実施） |
| `/install-slack-app` | Claude Slack アプリのインストール（ブラウザで OAuth フローを完了）。Slack 内の Claude は「**Claude Tag**」として claude.com/docs/claude-tag/ に本格的なドキュメント群が新設された（2026-10-07 巡回で確認。Claude Code docs の en/claude-tag はそちらへのリダイレクトに変わった） |
| `/setup-bedrock` | Amazon Bedrock の認証・リージョン・モデルピンをウィザードで設定（`CLAUDE_CODE_USE_BEDROCK=1` 時のみ表示） |
| `/setup-vertex` | Google Cloud Agent Platform の認証・プロジェクト・リージョン・モデルピンをウィザードで設定（`CLAUDE_CODE_USE_VERTEX=1` 時のみ表示） |
| `/bug [report]` | バグ報告 / 会話共有。送信履歴の範囲を選択し同意画面で確認してから送信。エイリアス `/share`（v2.1.212 より前は `/bug` / `/share` とも `/feedback` のエイリアスだった）。Anthropic ファーストパーティ認証時は Anthropic へ送信、**サードパーティプロバイダ経由や Anthropic 認証なしの場合は `~/.claude/feedback-bundles/` 配下のローカルアーカイブに書き出し**、ユーザーが自分で転送する。VS Code 拡張では拡張自身のフィードバックダイアログを開く（v2.1.229 以降）。応答中に実行するとダイアログが即座に開く（v2.1.232 より前はターン終了までキュー） |
| `/feedback [report]` | Claude Code へのプロダクトフィードバック送信（`/bug` と同じダイアログ・同意フロー）。Claude 起草フィードバック（`SendFeedback` ツール）が有効なセッションでは、**引数なしの `/feedback` はドラフトキュー**を開き、Claude がキューしたドラフトのレビュー・編集・送信・破棄ができる（`w` で通常ダイアログ）。引数付き `/feedback` と `/bug` は常にダイアログを直接開く（v2.1.247） |
| `/privacy-settings` | プライバシー設定の確認・更新（Pro / Max / Ultra プランのみ） |
| `/restart` (`/update`) | **v2.1.288 で追加（2026-10-30 コマンドリファレンス収載）**。Claude Code を再起動して同セッションを再開する — インストール済みアップデートの適用用（アップデート完了後にフッターが促したときに実行）。Pro / Max / Ultra プラン＋macOS / Linux のネイティブインストールが必要（WSL 不可） |
| `/upgrade` | 上位プランへのアップグレードページをブラウザで開く。ブラウザを開けない環境（SSH 等）ではサインインプロンプトの上にページ URL をテキスト表示する（URL 表示は v2.1.323+） |
| `/rate-limit-options` | claude.ai の利用上限でリクエストが止まった際の選択肢メニュー（リセットまで待って自動継続 / usage credits 追加 / プランのアップグレード）を開く。自分の端末で上限に達した場合は Claude Code 側から自動的に開くこともある。自動継続の ON/OFF は `autoContinueAtUsageLimit` 設定。**自動継続は 3 回連続で停止**し `Automatic continue stopped after repeated usage-limit hits` 通知が表示される（`/rate-limit-options` で次の行動を選択。新しいプロンプト送信かメニューでの待機選択でカウントはリセット。`/goal` / セッションスコープのスケジュールタスクの継続も同じ 3 回制限。2026-11-04 ドキュメント改訂で収載）。待機のキャンセルは空プロンプトで `Esc` / `Ctrl+C`、またはメニューの Don't continue automatically |
| `/passes` | Claude Code の1週間無料パスを友人に共有（対象アカウントのみ表示） |
| `/mobile` | Claude モバイルアプリのダウンロード QR を表示。エイリアス `/ios`・`/android` |
| `/heapdump` | JavaScript ヒープスナップショットとメモリ内訳を `~/Desktop`（Linux では home）に書き出す。メモリ使用量診断用。報告時に添付するのは `-diagnostics.json` のみとし、**`.heapsnapshot` は会話全文と認証情報を含むため共有しない**（2026-11 commands リファレンス改訂で明記） |
| `/help` | ヘルプと利用可能コマンド一覧 |
| `/radio` | Claude FM（lo-fi ラジオ）をブラウザで開く。ブラウザが無い環境ではストリーム URL を表示。**v2.1.251 で Bedrock / Vertex AI / Microsoft Foundry / AWS 上の Claude Platform、およびテレメトリ無効時でも利用可能になった**（従来はこれらで利用不可） |
| `/stickers` | Claude Code ステッカーの注文 |

**削除済みコマンド**（公式リファレンスに履歴として残るもの）:

| コマンド | 状態 |
|:--|:--|
| `/pr-comments [PR]` | v2.1.91 で削除。PR コメントの参照は Claude に直接依頼する |
| `/vim` | v2.1.92 で削除。`/config` → Editor mode でトグルする |
| `/ultraplan <prompt>` | 削除。プランモードを使用する（以前は Claude Code on the web セッションへ計画タスクを送っていた） |

---

## 2.7 `/ship` / `/steward` と Claude Ship エージェント群（2026-12-18 巡回で収載。3回積み残しの TODO を決着）

公式ドキュメント `ship-command*` / `approvals*` / `pr-steward*` 群を精査して収載した。**ハーネス設計に効くのは「ウォッチ中に何が自動で起き、何がハーネスの前提を壊すか」**なので、運用手順の網羅ではなくそこに絞る。

### 2.7.1 `/ship` と `/steward`（セッション内で動く。ユーザー名義・ユーザーの使用量）

| コマンド | 内容 |
|:--|:--|
| `/ship [level] [pr] [+bot]` | **バンドルスキル**。未コミットの変更をコミットし未プッシュのコミットをプッシュ → ブランチに PR が無ければ作成 → **レビュー** → そのままセッション内で**ウォッチ**（レビュー指摘・レビューコメント・失敗チェックに対してコミットをプッシュ）。`/ship stop` でウォッチ終了 |
| `/steward [pr] [+bot]` | **バンドルスキル**。`/ship` のレビューを**省いて**オープン PR のウォッチだけを開始。エイリアス `/ship:steward` |

- **コードホスト**: GitHub は **v2.1.333+**。**GitLab / Bitbucket / Azure DevOps は v2.1.348+**（2026-12-18 巡回で収載。公式コマンド表の文言も「GitHub pull request」→「GitHub, GitLab, Bitbucket, or Azure DevOps」に改訂された）。ただし GitHub 以外は **Claude API キー / HIPAA 対応組織では利用不可**で、Claude apps gateway・Bedrock 等のクラウドプロバイダ経由でも未対応（これらのセッションは**レビューと limited watch のみ**）。GitLab / Bitbucket / Azure DevOps では `CodeHost` ツール（[tools.md](tools.md) §2）経由でコメント・スレッド解決・失敗チェック再実行を行う
- **git 2.38+**。ネイティブ Windows のウォッチは Git for Windows ＋ v2.1.339+
- **コードホストの資格情報の置き場所（v2.1.353 で記述が分離。2026-12-20 巡回で反映）**: **①git のサインイン**は git の[credential helper](https://git-scm.com/docs/gitcredentials)に保存される（`store` helper は**平文でディスクに置く**）。**②サインインダイアログに貼り付けたトークン**は **macOS Keychain または Claude ログインと一緒**に保存される（従来 Bitbucket のみの記述だったが、**GitLab 等でも `Sign in to gitlab.com` のようなダイアログが出る**ようになった）。**Claude Code はコードホストの Web API に、git が保存したパスワード / トークン、または貼り付けたトークンを送る**。これを止めるには `~/.claude.json` の `codeHostReads` を `yes` → `no` にする。**ハーネス観点: 自前ホスト（GitHub Enterprise / 自前 GitLab）を使う組織では、`codeHostReads` の扱いを配布時に明示すること**
- **権限モード**: 無人で動かすなら **auto モード**。Manual / `acceptEdits` では各プロンプトで停止する。**plan モード・`bypassPermissions` モード・バックグラウンドセッションではウォッチが始まらない**
- **auto モードでウォッチが無確認で行うこと**: レビュー指摘への対応、レビュー要約コメント1件の投稿、ブランチへの push、base ブランチのマージ（コンフリクト解消）、失敗チェックへの対応と（多くのホストで）再実行、レビューコメントへの返信・スレッド解決・GitHub では re-request review。**マージは行わない**（ユーザーが行う。**v2.1.353 で公式文言が「Claude の直接の `gh` / `git` コマンド」をブロックすると明確化**＝マージ・承認・auto-merge 有効化・force-push はブロックされるが、**スクリプト等の間接経路までブロックされるとは書かれていない**。2026-12-20 巡回で反映）
- **リポジトリにウォッチ用の指示を置ける**: `.claude/skills/steward/SKILL.md`（リポジトリ最上位）。**PR Steward も同じファイルを読む**。ウォッチ中にこのファイルを自分で編集するとウォッチが終了する
- **ウォッチ中に Claude から拒否されるコマンド**（ユーザーからのメッセージなしに Claude が動く場合）: `git stash` / `git reset` / `git checkout` / `git add -A` / `git commit -a`
- **ウォッチが終わる条件（ハーネス設計上の注意）**: PR のマージ / クローズ / PR Steward によるラベル付与 / 7日経過、ターミナルでの `Esc`・`Ctrl+C`（**確認なしで1回で終わる**）、**別ブランチへの checkout や git 設定変更**（`git push -u` / `git branch -u` を含む）、セッション終了・`/clear`・`/resume`・`/branch`・別のウォッチや `/loop` の開始・次回チェック時に plan モードだったとき、エラー / プロンプト拒否 / 利用上限
- **セキュリティ上の前提**: ウォッチは**base ブランチにマージできる人・自分のブランチに push できる人全員を信頼できる場合にのみ**動かす（彼らはユーザーの資格情報でユーザーのマシン上のプログラムを実行させられる）。`/ship` はファイル**名**しか見ないため、`.env` 以外のファイル内の秘密は自分で確認する。`Read(./notes.txt)` のような deny ルールはコミット対象から外す役には立たない
- **「先に確認して」はハーネスで強制できない**: Claude への依頼メッセージとして伝えることはできるが、**Claude Code が強制する仕組みではない**と公式が明記している。承認ゲートが必要ならウォッチを使わず `/code-review` + 手動プッシュにする

### 2.7.2 Claude Ship の3エージェント（組織課金。セッション外で動く）

`/ship` / `/steward` が**ユーザーのセッション内・ユーザー名義・ユーザーの使用量**で動くのに対し、Claude Ship のエージェントは **Claude GitHub App として動き組織の usage credits に課金**される。ハーネスからは起動できないので、**ハーネス側は「これらが同じ PR に同時に働きうる」前提で設計する**。

> **管理権限が Owner から委譲できるようになった（2026-12-19 巡回で反映）**
>
> **【セキュリティ・2026-12-23 巡回で収載】「Skip reviews of Steward's own pushes」は PR Steward のコミットを未レビューでマージ可能にする**
>
> v2.1.354 の `pr-steward-setup` に **Skip reviews of Steward's own pushes** スイッチが新設された。既定では PR Steward の push ごとに**課金対象のレビュー**が走るが、このスイッチで省ける。**設定場所は Organization settings > Claude Ship**（組織全体は **Steward** スイッチの下、リポジトリ単位は各リポジトリの **Edit**。リポジトリ側の選択が組織設定を上書きする）。
>
> **公式 WARNING**: **レビューを省くと PR Steward のコミットが未レビューのままマージされうる** — 必須チェックの **Claude Code Review** は**通ってしまう**ため。有効化する前に、**ブランチルールで push ごとに承認を要求する**こと。Claude Approvals を使っているなら[人間のレビューなしのマージを許していないか](https://code.claude.com/docs/en/approvals-github-rules.md#merges-without-human-review)も確認する。スキップ時のチェックランのタイトルは **Code review skipped: PR Steward's own push** で、`@claude review` コメントで後追いレビューできる。
>
> **スイッチを入れても課金レビューが走るケース**: ①PR のレビューがキュー中 / 実行中に PR Steward が push した、②他人がコミットしてレビューが終わっていない上に PR Steward が push した。

> **【2026-12-29 巡回で新規収載】リポジトリ単位の月次上限（Monthly spend limit）**
>
> Owner は**リポジトリごとに月次の支出上限**を設定できる。**Code Review と PR Steward は別枠**で、片方だけの設定も可。金額は**米ドル・定価ベース（割引前）**で、組織の他の上限も引き続き効く。設定場所は **Organization settings > Claude Ship** の各リポジトリ **Edit** ダイアログの **Monthly spend limit** 行。**Repositories テーブル下の「Monthly spend limit per repository」で全リポジトリ共通の既定値**を置ける（各リポジトリがそれぞれ満額を持つ。個別設定があればそちらが優先。個別欄を空にすると既定値に戻る）。
>
> **上限到達時の振る舞いが2エージェントで異なる**: **Code Review は1回分に足りなくなった時点で課金レビューをスキップする**（PR には budget メッセージが出る）。**PR Steward は一時停止 / 停止するが、停止前に上限を超えて消費しうる**。**＝無人運用の予算ガードとしては Code Review のほうが硬く、PR Steward は超過を前提に見積もること。**
>
> **Claude Approvals 側の反応は一通りでない**: ポリシーが Code Review の結果を使う条件を持つ場合、スキップされたレビューに対して ①`reuse` キーが保持する過去のレビュー結果を数える（= **Code Review がスキップしたコミットでも Claude Approvals チェックが通りうる**）、②Approvals 自身が課金レビューを起動する、③Claude Approvals チェックを失敗させる（`@claude review` で結果を与え直す）、のいずれにもなりうる。
>
> **【2026-12-30 巡回で新規収載。セキュリティ直結。`reuse: false` は「push のたびに承認を取り直す」ことを保証しない】`approvals.yml` の `reuse` の意味が公式本文で明確化され、`false`／キー省略でも過去の承認・分類器の回答が数えられる例外が明文化された**: `approvals-policy.md` に **What can still count after a push** 節が新設され、**`reuse` キーを省略しても `false` にしても**、次の場合は過去の承認・回答が**引き続き数えられる**と明記された。
>
> - **どのルールにも一致しないファイルだけを変更した push** — 従来の表は `false` を「ルールのファイルが1つでも変われば何も残らない」と書いており、**例外の存在が読み取れなかった**
> - **diff が、承認・レビュー・分類器回答を与えられた時点のバージョンに戻った**場合（承認 / Code Review の pass / `repo/`・`org/` 分類器の回答）
>
> **したがって「`reuse: false` にしておけば push ごとに人間の承認を取り直せる」という前提のブランチ保護設計は成り立たない。** 無人運用（PR Steward・`/ship`）と組み合わせる場合は、**作者を除外する `seats` 条件**（`seats: [{ count: 2, from: [humans, "!pr/authors"] }]`）を併用すること。
>
> あわせて同回で判明した2点:
>
> - **`reuse: <condition>` の射程が広がった**: 従来は「seats と**ルールが読む**分類器」だったが、**ルールが読む分類器に加えて `advisory` に列挙した分類器の過去の回答**も対象になった。**`advisory` は「ルールの判定に使わない」つもりで並べるキーなので、そこに書いた分類器の回答が再利用対象に入る点は直感に反する**（しかも `advisory` の `repo/` 分類器は**実行ごとに課金**され、`claude/code_review` は **Code Review をオフにしていても push ごとに課金されうる**）
> - **オーバーライドで `reuse` 値を外す書式は `reuse: unset`**（従来は `false` の説明文に混ぜて書かれていた）
>
> **【同回】ポリシーファイルの構文規則2点が厳密化**: ①条件の**内側**の `!` 項目は**シングルクォート**、**外側**はダブルクォート（未クォートは Approvals が拒否）、②**1ファイル1 YAML ドキュメント**でなければ拒否、アンカー / エイリアス / `!!` タグは最低でも警告。なお従来あった「スペースでインデントする」の明記は本文から削除された（YAML 一般の規則のため）。

> あわせて、**PR Steward を mute しているとウォッチ開始時の「Claude PR Steward」コメントは出ない**（`claude-pr-steward-watching` ラベルだけが付く）。ウォッチが始まったかの判定は**ラベルで行うこと**。

> Enterprise プランでは、Owner が他のメンバーに **Claude Ship Admin** 権限を与えて **Code Review / PR Steward / Claude Approvals の設定と分析閲覧**を任せられるようになった（usage credits の追加と組織の spend limit 変更はできない）。手順は ①**Organization settings > Roles** でロールを作り **Admin permissions > Claude Ship Admin** を **Can manage** に、②**Groups** でそのロールを持つグループを作ってメンバーを入れる、③**Members**（または IdP）でそのメンバーのロールを **Custom** にする — ③で **User / Admin といったビルトインロールは失われる**点に注意。
>
> あわせて**管理ページの場所が `claude.ai/admin-settings/claude-code#code-review` から `claude.ai/admin-settings/claude-ship#code-review` に変わった**。ドキュメント中の「Owner が〜」という記述は軒並み「Owner または Claude Ship admin が〜」に改訂されている。

| エージェント | 概要 |
|:--|:--|
| **Code Review** | PR を自動レビュー |
| **PR Steward** | PR をウォッチし、失敗チェック・マージコンフリクト・レビューフィードバック・Claude Approvals チェックに対して**確認なしに**コミットを push し返信する。ウォッチ中の PR には `claude-pr-steward-watching` ラベルが付く。開始条件は PR のオープン / 再オープン / draft → ready、または未着手のオープン PR への次の push。**draft・fork からの PR・write 権限の無い人が開いた PR はスキップ**。停止はラベル除去または `@claude stop` コメント。github.com または connected GitHub Enterprise Server（443）、Team / Enterprise プラン。ZDR / HIPAA / CMEK 組織では利用不可 |
| **Claude Approvals** | `.claude/approvals.yml` のポリシーに従い「誰の承認があと何人必要か」を **Claude Approvals チェック**として GitHub PR に報告する。**public beta、Team / Enterprise、github.com（GitHub Enterprise Cloud 含む）**。ZDR / HIPAA / CMEK では利用不可、FERPA / Access Transparency 設定では開始不可 |

**Claude Approvals でハーネス設計上押さえるべき点**:

- ポリシーは `.claude/approvals.yml`（`version` / `mode` / `rules[]`。各ルールは `purpose` / `paths` / `verdict: {claude: comments|approves, seats: N}` / `advisory`）。**デフォルトブランチ上のポリシーが読まれる**
- **`mode: observe` から始める**のが公式手順。observe モードでもチェックは「ポリシーならこう判定する」を表示し、**レビューと分類器の実行は課金される**
- **人のレビュー無しにマージされうるケース**: チェックを required にしていない / `seats: 1`（著者だけで満たせる）/ `seats: 0`（人のレビュー無しでマージ可）/ GitHub のブランチルールが Claude の approve を1件としてカウントする / ルールに `claude: approves` を置いている
- **ポリシーファイルを置くと、その配下のファイルだけを変更する PR では自動 Code Review が止まる**（enforced でも observe でも）。自動レビューを維持するには**ルールの `advisory` に `claude/code_review` を列挙する**。**既存の自動レビュー運用があるリポジトリに approvals.yml を足すと、黙ってレビューが止まる**ので要注意
- ポリシーファイルをデフォルトブランチにマージできる人は誰でも Approvals を有効化できる。組織 Owner は組織全体で無効化でき、その場合はポリシーをマージしてもオフのまま

> **【2027-01-02 巡回で新規収載。`approvals-setup` ページを突合。無効化の「順番」を間違えるとマージが止まる】**
>
> **Approvals を切るときは順番が決まっている。GitHub App の停止・アンインストール・組織のリンク解除を先にやってはいけない** — 必須チェックの **Claude Approvals** が残ったままになり、**マージをブロックする**。さらに GitHub は、オープン中の PR に残った Claude の approving review を**数え続けうる**。公式の順番は ①GitHub 側で **Dismiss stale pull request approvals when new commits are pushed** を有効化 → ②各ブランチ保護ルール / ruleset の必須チェックから **Claude Approvals** を外す → ③Approvals をオフにする → ④Claude が承認済みのオープン PR で、その review を dismiss する。
>
> **オンのままブロックだけ止めたい場合**: デフォルトブランチ以外での必須化を先に解除し、リポジトリ内の**全ポリシーファイルを `mode: observe`** にする。組織ポリシーがあるなら、その config リポジトリで**全組織ルールの `paths` に `"!org:<repository>/**"` を追加**して当該リポジトリを除外する。**チェックは通常ブロックしなくなるが、分類器は走り続け課金も続く**。
>
> **費用面の補足**: カスタム分類器は実行ごとに課金され、**1 回分の上限は分類器側の `budget` キー**で絞る。組織の支出上限は **Organization settings > Usage**（要 Owner）で、`Claude Code Review` 行と Approvals 行に別々に設定する。**`Claude Code Review` 行は上限なしで始まりうる**（ダッシュ表示なら、ポリシー起点の最初の課金レビューで月次上限が自動設定される。Approvals より前から Code Review を使っていた場合は、自分で設定するまで上限なし）。**Code Review が上限に達すると、Claude のレビューを要するチェックが通らなくなる**。

## 3. スケジュールタスク

公式ドキュメント: https://code.claude.com/docs/en/scheduled-tasks / https://code.claude.com/docs/en/web-scheduled-tasks

### 3.1 3つのスケジューリング方式

| | Cloud | Desktop | `/loop` |
|:--|:--|:--|:--|
| 実行環境 | Anthropicクラウド | ローカルマシン | ローカルマシン |
| マシン起動が必要 | No | Yes | Yes |
| セッション不要 | Yes | Yes | No（セッションスコープ） |
| 再起動後の永続性 | Yes | Yes | No |
| ローカルファイルアクセス | No（毎回clone） | Yes | Yes |
| MCPサーバー | タスクごとにコネクタ設定 | 設定ファイル＋コネクタ | セッション継承 |
| 最小間隔 | 1時間 | 1分 | 1分 |

### 3.2 `/loop`（セッション内スケジューリング）

```text
/loop 5m check if the deployment finished
/loop 20m /review-pr 1234
```

- 間隔構文: `30m`, `2h`, `every 2 hours`, 省略時10分
- 単位: `s`（秒→分に丸め）, `m`（分）, `h`（時間）, `d`（日）
- 内部ツール: `CronCreate`, `CronList`, `CronDelete`
- **スキル実行前の確認（v2.1.325）**: スケジュールタスク / `/loop` が `allowed-tools`・`disallowed-tools`・`hooks` を宣言するスキルを実行する前に確認を求めるようになった。無人実行させたい場合は `Skill(name)` の allow ルールを設定しておく。また `disable-model-invocation: true` のスキルは、スケジュールタスクのプロンプトとして発火しても実行されない（§1.3 参照）
- セッションあたり最大50タスク
- 繰り返しタスクは3日で自動期限切れ
- ジッター: 繰り返しタスクは周期の10%（最大15分）遅延、一発タスクは最大90秒早期発火
- 無効化: `CLAUDE_CODE_DISABLE_CRON=1`

### 3.3 クラウドスケジュールタスク

作成方法:
- Web: `claude.ai/code/scheduled` → New scheduled task
- デスクトップアプリ: Schedule → New task → New remote task
- CLI: `/schedule`

設定項目:
- **プロンプト**: 自律実行のため自己完結的に記述
- **リポジトリ**: 1つ以上。毎回デフォルトブランチからclone。`claude/` プレフィックスブランチにpush
- **環境**: ネットワークアクセス、環境変数、セットアップスクリプト
- **頻度**: Hourly / Daily（デフォルト9:00 AM） / Weekdays / Weekly。最小1時間
- **コネクタ**: claude.aiのMCPコネクタ

管理: `/schedule list`, `/schedule update`, `/schedule run`

---

## 4. プラグインマーケットプレース

公式ドキュメント: https://code.claude.com/docs/en/plugins/install

### 4.1 公式マーケットプレース

`claude-plugins-official` は自動利用可能。`/plugin` → Discover タブで閲覧。

```bash
/plugin install github@claude-plugins-official
```

`/plugin` の引数は autocomplete に対応（v2.1.157）。サブコマンド、インストール済みプラグイン名、既知マーケットプレース上のプラグインが補完される。

### 4.1.1 コミュニティマーケットプレース（`claude-plugins-community`）

Anthropic が管理する 2 つ目のパブリックマーケットプレース。サードパーティの投稿が審査を経て掲載される。

```bash
/plugin marketplace add anthropics/claude-plugins-community
/plugin install <name>@claude-community
```

- **投稿方法**: claude.ai の管理画面フォーム（要 Team/Enterprise 組織＋ディレクトリ管理権限）または Console（platform.claude.com/plugins/submit。個人開発者向け）
- 投稿前に `claude plugin validate ./your-plugin` をローカル実行（審査パイプラインも同じチェック＋自動安全スクリーニングを実行）。警告をエラー扱いにするには `--strict`
- 承認プラグインはカタログ（anthropics/claude-plugins-community）に**コミット SHA でピン**され、リポジトリへの push で CI が自動的にピンを更新。公開カタログは審査パイプラインから**夜間同期**（承認から掲載まで遅延あり）
- **公式マーケットプレース（`claude-plugins-official`）は別枠のキュレーション**。応募プロセスはなく、投稿フォームから official には載らない。official 掲載プラグインは自作 CLI から 1 行マーカーを出力してインストールを促せる（plugin-hints）

なお `claude-plugins-official` の自動登録は**初回の対話起動時**に行われる。それ以前に非対話実行した場合やポリシーでブロックされた場合は `claude plugin marketplace add anthropics/claude-plugins-official` で手動登録する。

### 4.2 マーケットプレースの追加

```bash
/plugin marketplace add anthropics/claude-code       # GitHub
/plugin marketplace add https://gitlab.com/company/plugins.git  # Git URL
/plugin marketplace add ./my-marketplace             # ローカル
/plugin marketplace add https://example.com/marketplace.json    # URL
```

**GitLab 対応（v2.1.232）**: 素の `gitlab.com` リポジトリ URL（ネストしたサブグループを含む）が `github.com` URL と同様に clone されるようになった。clone 認証に失敗した場合のヒントは実際の git ホスト名を表示する。

**`/plugin install plugin@marketplace`（v2.1.232）**: インストール前にマーケットプレースを自動更新するため、新規公開されたプラグインを手動の marketplace update なしでインストールできる。

### 4.2.1 `.claude/skills/` 配下のプラグイン自動ロード（v2.1.157）

`.claude/skills/` 配下に置かれたプラグインはマーケットプレース不要で自動ロードされる。雛形は `claude plugin init <name>` で生成可能。

```bash
claude plugin init my-plugin    # .claude/skills/my-plugin/ を生成
```

### 4.2.2 プラグイン同梱の `settings.json`

プラグインルートに `settings.json` を置くと、プラグイン有効時にデフォルト設定を適用できる。かつてサポートされたキーは `agent` と `subagentStatusLine` だったが、**v2.1.323 で `subagentStatusLine` 設定自体が削除され、`agent` は非推奨化**（引き続き適用されるが、起動時・`claude plugin list`・`claude plugin validate` で警告が出る）。`agent` を設定するとプラグイン同梱のカスタムエージェントがメインスレッドとして起動し、そのシステムプロンプト・ツール制限・モデルが適用される。`settings.json` の値は `plugin.json` 内の `settings` 宣言より優先される。公式 docs の components ページからは「Default settings」節自体が削除された（2026-11-14 巡回）。

また、プラグインルートの `bin/` ディレクトリに置いた実行ファイルは、プラグイン有効中 **Bash ツールの `PATH` に追加**される（claude.ai 組織設定経由で配布するプラグインではトップレベル `bin/` は使用不可）。

### 4.3 プラグインカテゴリ

| カテゴリ | 内容 |
|:--|:--|
| **コードインテリジェンス** | LSPプラグイン（11言語: C/C++, C#, Go, Java, Kotlin, Lua, PHP, Python, Rust, Swift, TypeScript）。自動診断＋コードナビゲーション |
| **外部インテグレーション** | github, gitlab, atlassian, asana, linear, notion, figma, vercel, firebase, supabase, slack, sentry |
| **開発ワークフロー** | commit-commands, pr-review-toolkit, agent-sdk-dev, plugin-dev |
| **出力スタイル** | explanatory-output-style, learning-output-style |

### 4.4 インストールスコープ

| スコープ | 対象 |
|:--|:--|
| User（デフォルト） | 全プロジェクトの自分 |
| Project | リポジトリの全コラボレーター |
| Local | このリポジトリの自分のみ |
| Managed | IT管理者による配布（変更不可） |

### 4.5 チームマーケットプレース

`.claude/settings.json` の `extraKnownMarketplaces` でチーム自動インストール設定可能。

### 4.6 自動更新

公式マーケットプレースはデフォルトで自動更新有効。`DISABLE_AUTOUPDATER=1` で全無効化。`FORCE_AUTOUPDATE_PLUGINS=1` でプラグインのみ自動更新維持。

### 4.6.1 プラグイン eval（`claude plugin eval`、v2.1.269+）

公式ドキュメント: https://code.claude.com/docs/en/plugin-evals （2026-09-11 新設ページ）

プラグインのeval スイートを Claude Code に対して実行し、スコア付きの再現可能な結果を得る CLI コマンド。

- 各テストプロンプトを**プラグインあり／なしの隔離セッションで複数回**実行し、定義したグレーダー（または自動生成グレーダー）で採点。ベースライン比較で「プラグインが何を変えたか」を測る
- 出力は JSON + HTML レポート。**スコアが閾値未満なら非ゼロ終了するため CI ゲートに使える**
- スキルの description 調整には `tool_used: Skill` グレーダーで**発火率**を測るパターンが紹介されている（description 変更のたびに実行して回帰検出）
- `--plugin-dir` での動作確認が「動くか」を見るのに対し、eval は「Claude が実際にどれだけ使い、正しい結果を出すか」を測る位置づけ
- **単一スキルの反復改善には skill-creator プラグイン**（`/plugin install skill-creator@claude-plugins-official`）が別の eval ループを提供: スキルディレクトリ内 `evals/evals.json` にテストケースを保存し、テストケースごとにサブエージェントで隔離実行→`grading.json` に採点→`benchmark.json` にスキルあり/なしの合格率・時間・トークンを集計。2 バージョンのブラインド A/B 比較、should-trigger / should-not-trigger プロンプトによる description チューニング、HTML レビュービューアも備える。**`claude plugin eval` とはフォーマット非互換**
- harness-harness 的には、ハーネスに含めるプラグイン／スキルの品質保証と新モデル移行時の回帰検出に直結する機能

### 4.6.2 プラグイン変更の即時反映（v2.1.268+）

`/plugin` メニューでのインストール・有効化・無効化は**メニューを閉じた時点で反映**され、`/reload-plugins` は原則不要になった。インストールサマリーが `Run /reload-plugins to activate.` と報告するケースでも Claude Code が自動でリロードを実行する（リロードが「次のメッセージで会話を再読する」と警告した場合のみ `/reload-plugins --force` を手動実行）。VS Code の Manage plugins ダイアログも開いているセッションに再起動なしで適用される。

### 4.7 security-guidance プラグイン（公式 / 2026-w22 featured）

公式ドキュメント: https://code.claude.com/docs/en/security-guidance

`claude-plugins-official` 配下の公式プラグイン。Claude のコード変更を 3 段階で自動レビューし、同一セッション内で修正させる。要 v2.1.144 以降 + Python 3.8 以降 + git リポジトリ（end-of-turn / commit レビューのみ git 必須、per-edit パターン照合は git 不要）。

**3 段階レビュー**:

| 段階 | 内容 | モデル呼出 |
|:--|:--|:--|
| **per-edit** | `Edit`/`Write`/`NotebookEdit` 後のパターン照合（`eval(`, `new Function`, `pickle`, `dangerouslySetInnerHTML`, `.github/workflows/` 等）| なし（決定的文字列照合）|
| **end-of-turn** | `Stop` フックで working-tree diff を別 Claude セッションでセキュリティレビュー（バックグラウンド実行）| あり（既定 Opus 4.7、`SECURITY_REVIEW_MODEL` で上書き）|
| **commit/push** | Claude が `git commit` / `git push` した際に周辺コードを読む agentic レビュー（rolling hour あたり 20 回まで）| あり（既定 Opus 4.7、`SG_AGENTIC_MODEL` で上書き）|

**インストール**:

```text
/plugin install security-guidance@claude-plugins-official
/reload-plugins
```

cloud / 共有レポでは `.claude/settings.json` の `enabledPlugins` で宣言可能。組織横断有効化は managed-settings 経由。

**カスタムルール**:

| ファイル | 用途 |
|:--|:--|
| `.claude/claude-security-guidance.md` | model-backed レビュー向けの追加ガイダンス（脅威モデル・チェックリストを自然言語で記述）。user/project/project local 配置可、合計 8 KB まで |
| `.claude/security-patterns.yaml` | per-edit パターン照合の追加ルール（`rule_name` / `reminder` / `regex` or `substrings` / `paths` / `exclude_paths`）。最大 50 ルール、`.json` 形式も可 |

**レイヤー別無効化（環境変数）**:

| 変数 | 効果 |
|:--|:--|
| `ENABLE_PATTERN_RULES=0` | per-edit 無効化 |
| `ENABLE_STOP_REVIEW=0` | end-of-turn レビュー無効化 |
| `ENABLE_COMMIT_REVIEW=0` | commit/push レビュー無効化 |
| `ENABLE_CODE_SECURITY_REVIEW=0` | model-backed レビュー全停止 |
| `SECURITY_GUIDANCE_DISABLE=1` | プラグイン全停止 |

**実装**: SessionStart / UserPromptSubmit / PostToolUse（Edit/Write/NotebookEdit, Bash filtered to git commit/push）/ Stop の hook 構成のみ。診断ログは `~/.claude/security/log.txt`。harness-harness 側でフック実装の参考になる。

**位置づけ**: 防御の多層化の最も早い層。PR 時の `/code-review`（Team/Enterprise）、CI の静的解析と組み合わせる。プラグインだけでセキュリティを保証するものではない。

### 4.8 claude-security プラグイン（公式 / 2026-07 新設ドキュメント）

公式ドキュメント: https://code.claude.com/docs/en/claude-security

`claude-plugins-official` 配下の公式プラグイン。セッション内でマルチエージェント脆弱性スキャンを実行するオンデマンド・ディープスキャン層。エージェントチームがアーキテクチャ把握→脅威モデル構築→脆弱性ハント→独立検証エージェントによる全 finding レビュー→レポート作成を行う。

**前提条件**: Claude Code v2.1.154 以降＋有料プラン・Anthropic API アクセス・またはサードパーティプロバイダ（動的ワークフロー必須。Pro は `/config` の Dynamic workflows で有効化）、`python3` 3.9 以降（標準ライブラリのみ使用。2026-09-01 の公式ドキュメント改訂で 3.9.6 → 3.9 に修正）、変更スキャン・パッチ生成には git。

**モデルとプロバイダ（2026-10 ドキュメント改訂で「Models and providers」節新設）**: プラグイン自身はモデル呼び出しを行わず、スキャンは**セッションのモデル**で動く（脆弱性ハント・検証・パッチ作成/レビューのエージェント。変更したい場合はスキャン前に `/model`）。リポジトリマッピング等の補助ステップは `sonnet` エイリアスを使う。**Bedrock / Google Cloud Agent Platform / Microsoft Foundry などサードパーティプロバイダでも実行可能**。サードパーティでは `sonnet` エイリアスの解決先が Anthropic API と異なりうるため、必要なら `ANTHROPIC_DEFAULT_SONNET_MODEL` を含むモデルピンを行う。Fable 系モデルでは cybersecurity 安全分類器がリクエストをフラグすることがあり、automatic model fallback で Opus に再実行される（Bedrock 等ではデプロイ構成次第で拒否メッセージで終わる場合あり）。

**インストール**:

```text
/plugin install claude-security@claude-plugins-official
/reload-plugins
```

**提供コマンド**: `/claude-security` の1つ。メニューから3ジョブを選択（引数・自然言語での直接指定も可）:

| ジョブ | 内容 |
|:--|:--|
| **Scan codebase** | リポジトリ全体 or 選択領域のフルスキャン。バージョン管理外ディレクトリも可 |
| **変更のみスキャン** | ブランチ diff / PR / 単一コミットを対象。コミット済みの変更のみ（要 git） |
| **Suggest patches** | finding を選んでパッチ生成。独立レビューエージェントが検証してから `patches/F<n>.patch` に出力 |

**スキャン effort レベル（2026-10 ドキュメント改訂で「Choose a scan effort」節新設）**: `low` / `medium`（既定）/ `high` の3段階。`low` はクイックな初見チェックで、コードベーススキャン時にアーキテクチャマップと脅威モデルをスキップ。`high` は `medium` の内容に加えて同じコードに対する脆弱性ハントを増やす。**finding の独立検証は全レベルで実施**される。レベルはリクエスト文中で指定する（例: `/claude-security scan my public API code at high`）。大規模リポジトリで期待より finding が少ない場合は、`high` でのスキャン・2回目のスキャン（またはその両方）が、1回の `medium` スキャンでは出ない finding を出すことがある。

**結果出力**: `CLAUDE-SECURITY-<timestamp>/` ディレクトリに `RESULTS.md`（finding ID・severity・confidence 付き）、`RESULTS.jsonl`、`REVISION-<commit>.json`（スキャン対象コミットの記録）。ディレクトリ自身が `.gitignore` を持ち誤コミットを防止。

**パッチは自動適用されない**: `git apply` でユーザー自身が適用。パッチごとに独立 PR 推奨。

**注意点**: スキャンはセッション権限で動き独自の隔離なし。信頼できないリポジトリのスキャンは sandbox-runtime 等でセッションごとサンドボックス化する。スキャンは非決定的（同一コードでも finding が変わりうる）。

**位置づけ（多層防御での役割分担）**: security-guidance（書きながらレビュー）→ `/security-review`（ブランチの単発パス）→ **claude-security（オンデマンド・ディープスキャン）** → Code Review（PR 時）→ Claude Security 管理サービス（Enterprise）→ CI の静的解析。GitLab / Bitbucket などマネージド製品が届かないリポジトリにも使える。

---

### 4.9 Mods（プラグイン内 JavaScript フックモジュール、v2.1.287+）

公式ドキュメント: https://code.claude.com/docs/en/plugins/mods/overview （create / interface / gallery / events / api / test / troubleshoot / admin / reference の計約10ページ。2026-10-02 巡回で新設確認、2026-10-03 巡回で Interface gallery（UI 要素のサンプルコード＋端末スクリーンショット集）追加を確認）

**v2.1.287（2026-10-01）で正式リリース**（既定有効）。同バージョンで組み込み mod **You should know** も追加: サイドエージェントが会話を監視し、ユーザー / Claude の見落としをフラグする。`/plugin enable cc-plugin-you-should-know@builtin` で有効化（テレメトリ有効のファーストパーティセッション向け）。`/diff` も組み込み mod `cc-plugin-diff` の実装になった（fullscreen では diff パネル、classic レンダラーでは diff ダイアログ。`/plugin` で無効化すると旧実装に戻る）。

**Mod** = Claude Code の見た目と挙動を変えるプラグイン。JavaScript / TypeScript のイベントハンドラ（hooks module）で構成され、Claude Code の**プロセス内**で実行される。settings.json で設定する従来のフック（公式用語では "settings hook"）がシェルコマンド / HTTP / プロンプトとして外部で動くのに対し、mod のフックは関数として内部で動く。

**構成ファイル**（最小3ファイル）:

```text
first-mod/
├── .claude-plugin/plugin.json   # プラグインマニフェスト
└── hooks/
    ├── hooks.json               # コードファイルを指す
    └── register.js              # hooks module 本体（export function register(on) {...}）
```

**イベント処理の3択**: フックはイベントごとに **observe**（観察して素通し: `next(e)`）/ **rewrite**（書き換えて続行: `next({...e, ...})`）/ **answer**（自分で処理して既定動作を止める）を選ぶ。同一ファイル内のフックは変数を共有できる（例: `tool.call` でカウント、`ui.render` でスピナー横に表示）。

**mod にしかできないこと**:
- トランスクリプト横のペイン・プロンプト上のバンド・タブ・ボタン・テキストフィールドの描画
- Claude Code 自身の UI 要素（ツール呼び出し行・スピナー・質問ダイアログ等）の置換・再スタイル（ただし**権限プロンプトは変更不可**）
- ツール呼び出しやリクエストへの介入（保留してユーザーに質問、ツールを実行せず応答、別モデルへのリクエスト送信）
- Claude のターンなしで即時実行される独自 `/command`（Claude 作業中でも実行可）
- モデル呼び出し・タイマー実行・セッション間メッセージング（mods API 経由）

**実行環境**: フックはプラグインがロードされる全セッション種別で実行。描画はターミナルと Desktop アプリの Code タブのみ（VSCode 拡張・`claude -p`・SDK・クラウドセッションではフックのみ動作し描画されない）。

**セキュリティ**: mod はユーザー権限で動くコード（ファイル読み書き・プロセス起動・ネットワーク・環境変数のシークレット・セッション全体の閲覧と書き換え・ツール呼び出しの事前承認・プラン使用量の消費まで可能）。フックが外部作用を起こす唯一の経路が mods API であるため、`claude plugin validate ./some-mod` の `hooks:` / `calls:` 行で**インストール前に静的に挙動を列挙できる**。信頼できる作者・マーケットプレースからのみインストールすること。

**有効化・無効化**: v2.1.287 以降で既定有効（早期アクセスの `CLAUDE_CODE_ENABLE_FUNCTION_HOOKS` は廃止・無視）。個別には `/plugin` の Installed タブ、セッション単位は `--safe-mode`、全体は `disableAllHooks: true`（settings hooks・カスタムステータスラインも止まる。組織 managed 分は止まらない）。ロード済み mod は `/plugin` のタブ下に「1 mod active · first-mod」のように表示。

**組み込み mod**: Claude Code 自身の機能の一部が mod として実装されており、ソースが GitHub `anthropics/claude-code` の `mods/` ディレクトリで公開されている:

| 名前 | 役割 |
|:--|:--|
| `cc-plugin-agents-md` | AGENTS.md をプロジェクト指示としてロード |
| `cc-plugin-diff` | `/diff` コマンドとペイン描画 |
| `cc-plugin-plugin-authoring` | mod 作成用 `plugin-authoring` スキルの提供 |
| `cc-plugin-sec-default` | ユーザー mod から managed 設定を保護するガード（無効化不可） |
| `cc-plugin-telemetry` | 組み込み mod のアナリティクス送信。他の mod が呼べるメソッドも追加 |
| `cc-plugin-you-should-know` | サイドエージェントが長時間タスク中の会話を監視し、見落としをプロンプト上の注記でフラグ。**既定で無効**。`/plugin enable cc-plugin-you-should-know@builtin` で有効化（組織で利用可能な場合のみ Installed → Show disabled に表示） |

組み込み mod は `disableAllHooks` / `--bare` / `--safe-mode` では止まらない。Anthropic はサンプル mod も公開している（`anthropics/claude-code-playground` の `claude-code/mods/`: `token-weather`・`blast-radius`・`replay-theater`）。

**組織管理**（詳細は plugins/mods/admin ページ）: managed 設定の **`appendPlugins` / `prependPlugins`**（プラグイン ID のリスト。ユーザー mod の後 / 前に配置）、**`allowManagedModsOnly`**（組織の mod と組み込み mod のみロード。settings hooks は動き続ける）、**`allowModsToOverrideDenyRules`**（ユーザー mod が deny ルールの拒否を覆すのを許可）、**`allowManagedHooksOnly`**（組織以外のフック・インストール mod をブロック）、**`disableSideloadFlags`**（`--plugin-dir` / `--plugin-url` を起動時に拒否）、**`pluginConfigs`**（mod の `userConfig` 値をプラグイン ID で配布）。ポリシー強制 mod の実装例として `sec-default` が参照実装（managed 設定があるマシン、または Team / Enterprise サインインのユーザーで全ユーザー mod より先にロード）。

**イベントカタログ（reference ページの要約。完全版は mod の `.claude-plugin/types/claude-code/index.d.ts`。`--plugin-dir` の対話ロード時や Claude が mod を書いた時に実行中バージョンの型定義一式〔`claude-code-tools` / `claude-code-mcp` / 依存プラグインごとの `index.d.ts`・`tsconfig.json` 含む〕が生成され、ドキュメントと食い違う場合は型定義が正。2026-11-15 巡回で反映）**:

| グループ | 主なイベント |
|:--|:--|
| ツール | `tool.call`（実行前に deny / 結果差し替え可）、`tool.check`（allow / ask / deny 判定の上書き。**v2.1.290+ で `e.agentId`**（サブエージェント / インプロセスのチームメイトの呼び出しで設定され、メイン会話では欠落）**と `e.ceiling`**（組織が ask に設定した connector ツールで `"ask"`）、**v2.1.304+ で `e.isReadOnly`**（ツールがその呼び出しを読み取り専用と報告した場合に `true`。それ以外は `false` ではなく欠落））、`tool.describe`（説明の書き換え・tool search 背後へのディファー指定。**v2.1.321+ で `breakPromptCache: true`**: 実行中の会話でツール説明を変更するには `$.ui.invalidate('tool.describe')` でフックを再実行させ `{ description, breakPromptCache: true }` を返す — 次ターンで変更が届くがプロンプトキャッシュはやり直しになる。フィールドなしでは新規会話かコンパクションまで旧説明が読まれ続ける） |
| プロンプト | `prompt.submit`（`next({...e, text})` で書き換え / **`next({...e, context})` で添付コンテキストを付与** / `{drop: reason}` で破棄。2026-11-05 リファレンス改訂で `context` 返却を明記。v2.1.318 changelog によれば mod が `prompt.submit` でアタッチした内容は system メッセージではなくユーザーターン内に留まる）、`prompt.fill` / `prompt.suggest` / `prompt.edit`、`prompt.compose` / `prompt.section`（システムプロンプトのセクション書き換え・削除。**v2.1.321+ で `breakPromptCache: true`**: 実行中の会話でセクションを変更するには `$.ui.invalidate('prompt.section')` → `{ text, breakPromptCache: true }` を返す。tool.describe と同じキャッシュやり直しコストあり）、`prompt.context`、`prompt.attachment`（リマインダー等の書き換え・抑止）、`skill.prompt`（スキル本文展開の書き換え。**v2.1.299+ で `e.source`**（enterprise / personal / project 配置なら `policySettings` / `userSettings` / `projectSettings`、他は `plugin` / `mcp` / `syncedSkills` / `built-in` 等）**・`e.pluginName`・`e.path`・`e.frontmatter`・`e.frontmatterProblem`**（frontmatter が欠落している理由）を提供。フックは変更した `text` / `frontmatter` を `next` に渡せるが、**それ以外のフィールドを変更するとフック自体が失敗**する）、`attribution.text`（コミット / PR 帰属テキスト）、`prompt.autocomplete`（プロンプト欄のオートコンプリート一覧に mod 独自の行を追加。v2.1.292）、**`prompt.mention`（v2.1.290+）**: プロンプトで @-mention されたファイルを Claude Code が読む直前に発火。`next({...e, path})` で別ファイルへリダイレクト、`{deny: reason}` で拒否可 |
| コマンド・設定 | `command.run` / `command.describe`、`config.set` / `config.describe`、**`settings.read`**: mod が `$.settings.read` を呼んだ時、または Claude Code がセッションのマージ済み設定を構築する時に発火（**後者での発火と `e.layers` は v2.1.304+**）。`e.layers` は設定を持つソースごとの `{source, settings}` オブジェクト（precedence の低い順）。`e.source` は mod が単一ソースを指定して読んだ場合のみ設定される |
| ターン | `turn.start`、`turn.step`（モデル / effort の差し替え。async generator）、`turn.complete`（回答下に1行表示可） |
| セッション | `session.start` / `session.end` / `session.compact`（skip 可）/ `session.receive` / `session.send` / `session.append`（保存行の書き換え）/ `session.attach` / `session.detach` / `session.measure` |
| サブエージェント | `agent.offer`（タイプの提示を抑止）、`agent.spawn`（モデル差し替え / deny。チームメイトは `e.isTeammate`。v2.1.292 からワークフローエージェントも run・index 付きで渡り拒否可能。**v2.1.299+ は完了 / 停止済みサブエージェントの再実行（`SendMessage` による resume 等）でも発火し `e.resume = {agentId}` が設定される**。resume の deny は可能（Claude には `a plugin declined the resume:` ＋理由が返る）だが `model` 等の変更は無視される。サブエージェント数をカウントする hook は `e.resume` 付きイベントをスキップすること） |
| UI | `ui.render`（render site の描画）、`ui.resolve`、`ui.press` / `ui.input` / `ui.select`、`ui.focus` / `ui.scroll` / `ui.close`、`ui.message`、`ui.fault`（v2.1.289+） |
| 他の mod | `plugin.register`（ロード拒否可。`e.uses` に validate と同じ hooks / calls 一覧）、`engine.create`（mods API の加工） |
| テレメトリ | `telemetry.log` / `telemetry.mark`（インストール mod は `{ to: 'collector' }` フィルタ必須） |
| settings hooks | `classic.<Event>`（`classic.Stop` 等。`e` は settings hook の stdin JSON） |

> **【2026-12-29 巡回で新規収載。mod でシェルコマンドを止める設計の前提】`tool.call` / `tool.check` の matcher には `Bash` と `Monitor` の両方を書くこと**: Claude はシェルコマンドを **Bash ツールだけでなく Monitor ツールでも実行できる**ため、`{ tool: 'Bash' }` だけのガードは Monitor 経由を素通りさせる。公式例も `{ tool: ['Bash', 'Monitor'] }` に改められた。**WebSocket を見張る Monitor 呼び出しには `command` が無い**ので `e.command ?? ''`（`tool.check` では `e.input.command?.`）と書く。Windows / PowerShell 経路を塞ぐなら `PowerShell` も足す。
>
> **settings.json 側のフックとは前提が違う点に注意**: settings hooks の `Bash` matcher は **Monitor が起動するシェルコマンドでも発火する**（[hooks.md](hooks.md) §「Monitor コマンドのマッチ」参照）。**mods の `tool.call` はツール名そのものでマッチするため自動では被らない**。権限ルール（`permissions.allow` / `deny` の `Bash(...)`）は Monitor のコマンドにもそのまま適用される——**「権限ルールは自動で効く / settings フックも効く / mods フックだけ明示が要る」という三者三様の非対称**であり、ここを取り違えると塞いだつもりの経路が空く。

mods API の各メソッド（`fs.read` 等）もイベントとして後続 mod の呼び出しをインターセプトできる。フックの実行順は tier（`prepend` → `user` → `append` → `builtin`）で、`next.to(e, tier)` による後続スキップは prepend / append 配置の mod のみ可能。**v2.1.321+ では Claude Code 自身のアクションにも一部のイベントが発火**する（`next.origin.plugin` が `engine` かで判別。拒否する前に確認すること）。特に `http.fetch` イベントは `next.origin` が `{plugin: 'engine', tier: 'core'}` のときモデルリクエスト等 Claude Code 自身のリクエストで、`e.init.compress`（フック後にボディ圧縮。`e.init.body` は非圧縮）や `value.isStreaming`（Claude Code 自身がボディを読むため `value.text` は空。`status` / `headers` を読む）を持つ。組み込みガードがロードされている環境では**組織の mod でない限りこれらのイベントは届かない**（2026-11-15 巡回で反映）。また **`{plugin: '*'}` フィルタは v2.1.323+**（それ以前は `plugin` なしが全 mod にマッチし `{plugin: '*'}` は動かない。両バージョン対応は `ui.press` / `ui.input` / `ui.select` では `{plugin: /./}`、`ui.focus` / `ui.render` では `on('ui.*', hook)` で `next.event` を確認する）。

**mods API（`$`）の名前空間**: `$.plugin`（name / root）、`$.ui`（open / close / toast / notice / ask / status / invalidate 等）、`$.command` / `$.tool` / `$.agent`（register / spawn / call / list / limits。`call` と `limits` は v2.1.326+、2026-11-19 巡回で反映）、`$.model`（complete / fork / classify）、`$.prompt`（submit / fill / suggest 等。`submit({text, asUser: true})` でユーザー発話として送信）、`$.turn.abort`、`$.session`（messages / usage / send / compact 等）、`$.config` / `$.settings` / `$.env`、`$.fs`（read / write / list 等。1ファイル4 MiB）、`$.store`（全セッション共有 KV、合計 4 MiB）、`$.state`（リアクティブ状態）、`$.clock`（sleep / after / every）、`$.http.fetch`、`$.process`（run は既定30秒・最大10分）、`$.mcp`（call / connect）、`$.audio`、`$.telemetry`。

**render site / 要素 / 制限の要点**: 描画先は `Pane`（dock / inline）・`AbovePrompt`（バンド）のほか、`UserMessage` / `AssistantMessage` / `ToolUse` / `Spinner` / `AskUserQuestion` など Claude Code 自身の UI 置換ポイント。要素は `Box` / `Text` / `Button` / `Input` / `Select` / `Markdown` / `Code` / `Link` / `Client` に加え、ターミナル限定の `Raster`（最大 512×256 セル）/ `Image`（2 MiB）、Desktop 限定の `Svg`。**Text の typography props（v2.1.299+）**: `size`（caption / footnote / body / heading / title）/ `weight`（regular / medium / semibold / bold）/ `mono` / `tabular` の 4 種。v2.1.299 より前のバージョンではこれらを設定したツリーは描画されない。端末・VS Code 拡張では無視され、`weight` の semibold / bold のみ太字描画。従来の `bold` prop は `weight` に置換され**非推奨**（動作は継続。`bold: true` ≒ `weight: 'semibold'`、両方設定時は `bold` 無効。2026-11-12 mods リファレンスで確認）。フック実行時間は 1 イベント 10 秒（`prompt.edit` は 50ms）、`$.model.complete` の maxTokens は既定 1024（最大 64,000。v2.1.292 からプロンプトキャッシュ対応: `prompt` / `system` がテキストブロックの配列を受け、ブロックに `cache: true` を付けるとそこまでのリクエストをキャッシュ）、再描画は秒 10 回（可視ペインは 30 回）にスロットル。テストは `*.test.ts(x)` を `claude plugin test <dir>` で実行（1 テスト既定 5 秒）。`CLAUDE_CODE_PLUGIN_DIR_WATCH=1` で長時間の非対話セッションでも `--plugin-dir` mod を保存時リロード。

**`BesidePrompt`（プロンプト横の常駐ステータス。v2.1.331+、2026-12-20 巡回で収載）**: 第3の描画先として、**ターミナル右下・プロンプトの横に短いステータスを常時表示**できる render site。`on('ui.render', { component: 'BesidePrompt' }, ...)` で描く。

- **幅の制約**: `e.props.maxColumns` カラム以内に収める。超える場合は `next(e)` でイベントを後続へ渡す（描かない）
- **要件**: v2.1.331+ に加え、**ターミナルでは[フルスクリーン描画](https://code.claude.com/docs/en/fullscreen.md)が必要**（`/tui fullscreen`）
- `e.props.isWorking` で作業中かどうかを取れる。`$.ui.invalidate('ui.render')` で再描画を促す
- **ハーネス観点**: ハーネスの状態（適用中のハーネス種別、ブランチ、未マージ PR 数等）を**プロンプト横に常駐させる**用途に向く。`AbovePrompt`（バンド）より占有が小さく、statusline と違ってイベント駆動で更新できる。ただし**フルスクリーン必須なので、通常描画のターミナルを使うユーザーには何も出ない**点に注意

**バンドの mod ごと行化と関連 render site（v2.1.323、2026-11-15 巡回で反映）**: v2.1.323 から `AbovePrompt`（バンド）は **mod ごとに自分の行を描く**方式になり（`{ component: 'AbovePrompt' }` でフィルタして自分のツリーを返す。描かないなら `next(e)`）、行のスタックを表す render site **`AbovePromptList`**（`rows` に mod ごとの `{plugin, tree}` リスト）が追加された。v2.1.323 より前は全 mod がバンドの1つの描画を共有し、`next(e)` の結果を `Box` の children に入れないと後続 mod の描画を消していた（両対応にはその書き方を維持。v2.1.323+ ではその child は他 mod の行を描かない）。ほか render site として `Placed`（`$.ui.place` でトランスクリプトに行を配置、ターミナルのみ）と `Backdrop`（Desktop / モバイル。`$.theme.set`/`$.theme.clear` は v2.1.319+、**v2.1.323 で props が `id`→`scene`、`colorScheme`→`overrideColorScheme` に改名**）がある。**バンドの折りたたみ検知 `e.props.isCollapsed` は v2.1.321+**（ユーザーが折りたたんだバンドは mod から展開できず、`/clear` 後も折りたたみ維持・次回起動で展開。回答が必要な UI をバンドだけに置かないこと）。**Desktop アプリ Code タブの配色を変える colors mod は v2.1.324+**（Claude に作らせるか自分で書く。ターミナルの配色は変わらない）。

**テストキットの更新（v2.1.321/323、2026-11-15 巡回で反映）**: `expect` のマッチャ一覧はドキュメント列挙から**ビルドの型定義 `claude-code/index.d.ts` の `type Matchers` を検索する方式**に変更（`.not` / `.resolves` / `.rejects` は従来どおり）。`ui.render` フックが `next(e)` を返す場合、**v2.1.321+ はスタブなしでも mount が成功**し（それ以前は `no implementation for ui.render` で失敗するためスタブ必須）、`next(e)` の返す要素を選ぶにはスタブを登録する。**バンドでは v2.1.323+ でスタブの `on` に `{ plugin: '<mod名>' }` を第2引数として渡さないとスタブが応答しない**。新アサーション **`keepsBeneath()`**（v2.1.321+）: `ui.render` スタブなしのテストで、描画に `next(e)` の結果が含まれれば `true`、フックが落としていれば `false` に解決する（スタブ登録済みのテストでは `find` で確認）。

**実行環境の詳細（overview の表）**: フックは VS Code 拡張チャットパネル・`claude -p`・Agent SDK・Remote Control（ローカル側）・クラウドセッション（プラグインが届く場合）でも動くが、**描画されるのはターミナルと Desktop アプリの Code タブのみ**（Desktop の WSL セッションはプラグイン自体が不可）。mod はサンドボックス対象外（sandbox は Claude の Bash コマンドのみ隔離）。

**使い分け**（公式比較表の要点）: ペイン・バンド・独自コマンド・イベント書き換えが欲しい → mod。既存スクリプトでイベントをブロック / 記録したい → settings hook。同じ指示を繰り返し貼っている → skill。外部システムに繋ぎたい → MCP サーバー。1つのプラグインに4種すべて同梱可能。

**ハーネス設計への影響**: ①settings hooks では不可能だった UI カスタマイズ・イベント書き換え（answer / rewrite）が可能になり、ハーネスの表現力が大きく拡大。②一方で mod はコード実行を伴うため、テンプレートへの導入はレビュー体制（`claude plugin validate`）とセットで。③Codex CLI に相当機能はなく、mapping/ では「変換不可・ネイティブ代替なし」扱い。

---

## 5. Agents / Subagents

### 5.1 概要

サブエージェントは独自のコンテキストウィンドウ、システムプロンプト、ツールアクセスを持つ専門AIアシスタント。メインの会話コンテキストを消費せずにタスクを委譲できる。

### 5.2 ビルトインサブエージェント

| エージェント | モデル | 用途 |
|:--|:--|:--|
| **Explore** | メインセッションのモデルを継承。**メインが Fable のとき**（2026-10 ドキュメント改訂で「Opus 上限」から記述変更）: サブスクリプション / Console / `ANTHROPIC_BASE_URL` の LLM ゲートウェイでは `opus` エイリアスが解決する Opus モデルで実行、Bedrock / Agent Platform / Foundry / Claude Platform on AWS / Claude apps gateway ではメインのモデルのまま | 読み取り専用のコードベース探索。quick/medium/very thorough の3段階 |
| **Plan** | 継承 | プランモード時のリサーチ。読み取り専用 |

> **ビルトインの上書き**: `Explore` という名前の user / project サブエージェントはビルトインを上書きし、自身の `model` フィールドを保持する（`model: haiku` を定義すれば探索を安価なモデルで実行できる）。**ただしセルフホストランナーで `--trust-workspace false` の場合、v2.1.349 以降はビルトイン名を持つ project サブエージェント（`Explore` 等）が無視される**（ツール上限・ターン上限ごと。2026-12-18 巡回で反映。**CI でビルトイン名の上書きに依存するハーネスはリネームが必要**）。全サブエージェントを単一モデルに強制するには `CLAUDE_CODE_SUBAGENT_MODEL` + `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`（§5.5 参照）。

| エージェント | モデル | 用途 |
|:--|:--|:--|
| **general-purpose** | 継承 | 探索と変更の両方が必要な複雑タスク |
| **Bash** | 継承 | 別コンテキストでのターミナルコマンド実行 |
| **statusline-setup** | Sonnet 固定 | ステータスライン設定用の専用エージェント |
| **Claude Code Guide** | Haiku 固定 | Claude Code の使い方ガイド |
| **claude** | 固定モデルを持たず、上記「サブエージェントのモデル優先順位」に従う | 専門エージェントに当てはまらないタスク向けの catch-all。サブエージェントが使える全ツールを持ち、dispatched バックグラウンドセッションの既定エージェントでもある |

### 5.3 カスタムサブエージェントの作成

Markdown ファイル + YAML フロントマターで定義:

```markdown
---
name: code-reviewer
description: コード品質とベストプラクティスのレビュー
tools: Read, Grep, Glob, Bash
model: sonnet
---

あなたはシニアコードレビュアーです。...
```

`description` はメイン会話のコンテキストを常時消費するため短く保つ。**組み込み以外のサブエージェントの `description` 合計が 15,000 トークンを超えると起動時に合計トークン数付きの警告が出る**。詳細は各サブエージェントのシステムプロンプト（そのサブエージェント実行時にのみ読み込まれる）へ移す。

`experimental.cacheTtl`（`"5m"` / `"1h"`、v2.1.248）: サブエージェント TTL 設定（`subagentPromptCacheTtl` / `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL`）が未構成のときに使われる、エージェント単位のプロンプトキャッシュ TTL。

### 5.4 サブエージェントのスコープ

| 場所 | スコープ | 優先度 |
|:--|:--|:--|
| Managed settings（[managed settings ディレクトリ](https://code.claude.com/docs/en/managed-settings#delivery-mechanisms)内の `.claude/agents/`） | 組織全体 | 1（最高） |
| `--agents` CLIフラグ | 現在のセッションのみ | 2 |
| `.claude/agents/` | プロジェクト | 3 |
| `~/.claude/agents/` | 全プロジェクト | 4 |
| プラグインの `agents/` | プラグイン有効時 | 5（最低） |

- **再帰スキャン**: `.claude/agents/` と `~/.claude/agents/` はサブフォルダも再帰的にスキャンされる（`agents/review/` 等で整理可能）。サブディレクトリパスは識別に影響せず、識別子は `name` フィールドのみ。**プラグインの `agents/` のサブフォルダはスコープ識別子の一部になる**（`my-plugin` の `agents/review/security.md` → `my-plugin:review:security`）
- **同名の解決**: 同一ディレクトリ（サブフォルダ含む）内の同名はファイルシステムの読み取り順で 1 つだけロードされる（`/doctor` が検出・リネーム提案）。ネストしたプロジェクトディレクトリ間では作業ディレクトリに最も近い定義が勝つ

**`--agents` の JSON 形式（2026-10 ドキュメント改訂で詳細化）**: トップレベルキーがエージェント名（`-` 始まり不可）、値が定義。`prompt`（システムプロンプト、file-based の本文に相当）＋frontmatter 相当フィールド（`description` / `tools` / `disallowedTools` / `model` / `permissionMode` / `mcpServers` / `hooks` / `maxTurns` / `skills` / `initialPrompt` / `memory` / `effort` / `background` / `omitClaudeMd` / `isolation`、v2.1.296 以降は `autoCompactWindow` も）。`color` / `experimental` は受理されず黙って無視。**v2.1.281 以降**: ①非対話モード（`-p`）では JSON ファイルのパスも渡せる（コマンドラインに載らない大型定義用。対話セッションではファイルパスは拒否）、②`prompt` は空でもよく、空 `prompt`＋`memory` なしのエージェントを `--agent` でセッションエージェントにするとシステムプロンプトは既定のまま変わらない。

### 5.5 フロントマターフィールド

| フィールド | 必須 | 説明 |
|:--|:--|:--|
| `name` | Yes | 一意識別子（`code-reviewer` や `reviewer-v2` のような形式。[SubagentStart フック](hooks.md)に `agent_type` として渡る）。`:` は使用不可（プラグインスコープ識別子用に予約、v2.1.218 以降は含むとロードされない） |
| `description` | Yes | Claude が委譲判断に使用する説明 |
| `tools` | No | 許可ツール。省略時は全ツール継承 |
| `disallowedTools` | No | 拒否ツール |
| `model` | No | `sonnet` / `opus` / `haiku` / `fable` / `inherit` / フルモデルID（`claude-opus-5` 等）。**省略時は下記のサブエージェントモデル優先順位に従う**（v2.1.251 以前は `inherit` が既定扱い） |
| `permissionMode` | No | `default` / `acceptEdits` / **`auto`** / `dontAsk` / `bypassPermissions` / `plan`（`manual` は `default` のエイリアス）。**プラグインサブエージェントでは無視される**（`hooks` / `mcpServers` も同様）。**メイン会話の権限モードによって、この指定が使われるかどうかが決まる**（下記） |

> **サブエージェントの `permissionMode` の解決（v2.1.267 で挙動変更）**
>
> - メイン会話が `bypassPermissions` / `acceptEdits` / **Auto Mode** のとき: サブエージェントも同じモードで走り、**frontmatter の `permissionMode` は無視される**。Auto Mode ではメイン会話の block / allow ルールで分類器がサブエージェントのツール呼び出しを評価する。**加えて、Agent ツールで起動したサブエージェントの終了時には分類器が作業内容と最終レポートを審査してから配信する**（agent team のチームメイトは対象外。2026-11-22 ドキュメント改訂で明文化）
> - メイン会話が **`plan`** のとき: `permissionMode` の指定にかかわらずサブエージェントも plan モードのまま（agent team のチームメイトが[チームの計画ルール](agent-teams.md)で走る場合を除く）。`dontAsk` を指定した場合はプロンプトも出さず、plan モードが確認を求めるはずの操作は拒否される
> - メイン会話が `default` / `dontAsk` のとき: frontmatter で指定したモードで走る。**ただし `bypassPermissions` は例外で、v2.1.267 以降はメイン会話のモードが使われる**（サブエージェントが単独で権限プロンプトを飛ばすことはできなくなった）。また `auto` を指定しても auto mode がサブエージェントに利用不可の場合（`disableAutoMode` 設定、モデル非対応等）はメイン会話のモードを維持する
> - `permissions.disableBypassPermissionsMode` で bypass が無効化されている場合も frontmatter の `bypassPermissions` は無視され、親セッションのモードで走る（v2.1.223 以降）
>
> **ハーネス影響**: `permissionMode: bypassPermissions` を宣言していたサブエージェント定義は、v2.1.267 以降は通常の権限プロンプトを受けるようになる。自律実行を前提にした定義は、メイン会話側のモード（`--dangerously-skip-permissions` や Auto Mode）で担保する設計に切り替える。
| `maxTurns` | No | 最大エージェンティックターン数。**上限に達した場合、Claude Code は出力を「部分的（partial）」とマークして返し、Claude は[サブエージェントの resume](https://code.claude.com/docs/en/sub-agents#resume-subagents) で継続できる**（partial マークは v2.1.246 以降。エージェントIDを返すサブエージェントでは「メッセージを送れば続きから再開できる」旨も結果に付く） |
| `skills` | No | 起動時にプリロードするスキル |
| `autoCompactWindow` | No | サブエージェントがメイン会話のウィンドウより早く auto-compact するためのウィンドウ指定（`100000` 以上。2026-11-20 改訂で上限 1M の記載撤廃。v2.1.296+。`--agents` 定義でも指定可。公式 sub-agents ページに収載済み。**`CLAUDE_CODE_AUTO_COMPACT_WINDOW` 併設時は「本フィールド値・モデルのコンテキストウィンドウ・環境変数のウィンドウ」の最小値が使われる**（v2.1.312 より前は環境変数設定時に本フィールド無効。2026-11-20 公式ページ改訂で明文化） |
| `mcpServers` | No | スコープされたMCPサーバー |
| `hooks` | No | ライフサイクルフック |
| `memory` | No | 永続メモリスコープ (`user` / `project` / `local`) |
| `background` | No | `true` でバックグラウンドタスクとして実行 |
| `effort` | No | エフォートレベル |
| `isolation` | No | `worktree` で一時ワークツリーでの隔離実行 |
| `initialPrompt` | No | 最初のターンで自動送信するプロンプト（v2.1.83） |
| `omitClaudeMd` | No | `true` でユーザー・プロジェクト・ローカルの CLAUDE.md を読み込まずに起動（v2.1.271）。managed policy ファイルは引き続き読み込む（managed settings 由来のサブエージェント定義では policy も読まない）。委譲プロンプトだけで完結するサブエージェント向け。`--agent` / `agent` 設定でメインセッションのエージェントとして走る場合は無視される。`--agents` JSON でも指定可 |

#### サブエージェントのモデル優先順位（v2.1.251〜）

**最初に該当したもの**が使われる:

1. 呼び出しごとの `model` パラメータ（Agent ツール等でメインの Claude が指定した値）
2. サブエージェント定義の `model` frontmatter（`inherit` はメイン会話のモデルを選ぶ）
3. `CLAUDE_CODE_SUBAGENT_MODEL` 環境変数（モデルエイリアスまたはモデルID。`inherit` は未設定と同義）
4. メイン会話のモデル

- **v2.1.251 より前はこの順序の先頭が `CLAUDE_CODE_SUBAGENT_MODEL`** で、呼び出しごとの指定と frontmatter（`model: inherit` を含む）を上書きしていた
- **`CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`（v2.1.257）を設定すると、この優先順位を無視して `CLAUDE_CODE_SUBAGENT_MODEL`（未設定ならメイン会話のモデル）が全サブエージェント・チームメイト・ワークフローエージェントに強制適用される。** ビルトインの Explore / Plan の `model` フィールドも無視される。ただし **`CLAUDE_CODE_SUBAGENT_MODEL` を設定せず本変数だけを `1` にした場合、Explore は「Claude API では Opus 上限」を維持する**。fork と `model: inherit` のサブエージェント実行スキルは常にメイン会話のモデルで動く（公式ドキュメントでは 2026-09-02 に `sub-agents` の「Run every subagent on one model」節として独立）
- （`FORCE` を使わない場合）`CLAUDE_CODE_SUBAGENT_MODEL` を設定するだけでは、ビルトインの Explore / Plan サブエージェントが動くモデルは変わらない
- 組織の `availableModels` 許可リストでブロックされた値は、ファミリーエイリアスなら許可リスト内の最新版に置換され、それ以外は継承モデルへフォールバックする（`CLAUDE_CODE_SUBAGENT_MODEL` を設定している場合は同じ規則の下でまずそのモデルが試される）。インタラクティブセッションでは置換時に要求モデルと置換モデルを示す警告が出る
- **ファミリーエイリアスがメイン会話のモデルに解決される2ケース（2026-10 ドキュメント改訂で明文化）**: ①メイン会話のモデルがそのファミリーに属する場合、サブエージェントは**メイン会話の正確なモデル**（`[1m]` サフィックス込み、つまり拡張コンテキストも同じ）で動く。②サードパーティプロバイダでメイン会話のモデルファミリーを判別できない場合（Bedrock の application inference profile ARN が未解決のとき等。`opus` エイリアスのみ該当し、`ANTHROPIC_DEFAULT_OPUS_MODEL` 設定時は解決先が優先）。`CLAUDE_CODE_SUBAGENT_MODEL` 内のエイリアスは常にエイリアスの指す版に解決される
- **サブエージェントのリクエストはメイン会話と同じ利用上限（usage limits）を消費する**（2026-10 ドキュメント改訂で明文化）

### 5.6 呼び出し方法

- **自然言語**: エージェント名をプロンプトに含める
- **@メンション**: `@"code-reviewer (agent)"` でエージェント指定を保証
- **セッション全体**: `claude --agent code-reviewer` または設定 `"agent": "code-reviewer"`。v2.1.157 から `claude agents` の dispatched セッションでも `settings.json` の `agent` フィールドが尊重される（`--agent <name>` で上書き可能）

### 5.7 フォアグラウンド/バックグラウンド

- **v2.1.198 からサブエージェントはデフォルトでバックグラウンド実行**。Claude は実行中も作業を継続し、完了時に通知を受け取る
- **フォアグラウンド**: メイン会話をブロック。権限プロンプトと質問がパススルー
- **バックグラウンド**: 並行実行。`Ctrl+B` でバックグラウンド化。v2.1.186 から権限プロンプトは自動拒否ではなくメインセッションにサーフェスされる（どのエージェントの要求かを表示、Esc でそのツールのみ拒否）

### 5.7.1 ネスト実行（v2.1.172+）

サブエージェントは自身のサブエージェントをスポーン可能。**既定の深度はメイン会話の下に3階層**（`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` で変更、`1` でネスト無効化。v2.1.219〜）。深度上限に達したサブエージェントからは `Agent` ツールが取り除かれる（**fork は例外でツールは残るが、呼ぶとスポーンせずエラーを返す**）。同時実行は **v2.1.349 で既定 20 → 64 に引き上げ（メモリ 4 GB 以下の環境では 32）**（2026-12-18 巡回で反映。`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` で変更可。ultracode 有効セッションは上限なし。`/subtask` の fork と完了済みサブエージェントの resume はスロットを占有するが上限チェックを受けない）。サブエージェントとコンパクションはセッションの拡張思考設定を継承する（v2.1.198）。

### 5.8 サブエージェントの再開

完了したサブエージェントは `SendMessage` ツールで再開可能。会話履歴が保持される（スポーンした子サブエージェントが届けた結果も含む。**v2.1.304 より前**は、完了直後にメッセージ / resume すると直近の作業を忘れることがあった）。再開されたランは**最初に走った場所のツールセット**を保持し、元のランが温めたプロンプトキャッシュを引き続き読める。**再起動後の名前指定（v2.1.299+）**: メイン会話の最後のコンパクション以降に付けた名前は `--resume` 後も有効。それ以前の名前はエージェントIDで1回メッセージを送れば再び名前で届く（IDは `~/.claude/projects/{project}/{sessionId}/subagents/` の `agent-{agentId}.meta.json` で探せる）。

- 完了時に Claude はエージェントIDを受け取る。組み込みの Explore / Plan は one-shot でエージェントIDを返さないため再開できない（継続が必要なら `general-purpose` かカスタムサブエージェントを使う）
- **`maxTurns` の上限で停止した場合**、Claude Code は返却出力を「部分的（partial）」とマークする（v2.1.246 以降）。エージェントIDを返すサブエージェントでは「メッセージを送れば停止地点から継続できる」旨も結果に付く

**トランスクリプトビューでの操作（v2.1.286 で安全柵を明文化）**: fork / サブエージェントのトランスクリプトを開いている間、追加メッセージとスキルはそのエージェントへ、組み込みコマンドはメイン会話へ届く。`/compact` / `/clear` / `/rewind` はメイン会話に作用するため実行前に確認が入り、`/model` / `/fast` はこのビューからは実行されず通知が出る。エージェントが作業待ちの間にメッセージを先に読ませるには `Ctrl+Enter`（または `Ctrl+X Ctrl+S`）で送る: バックグラウンド化できる待機中のシェルコマンド / サブエージェントはバックグラウンドへ移って継続する。

**フォールバックモデルチェーンの適用（v2.1.247）**: `fallbackModel` チェーンを構成している場合、サブエージェントのリクエストがチェーンの対象となる障害（モデル利用不可等）に遭うと、Claude Code はチェーンの順にモデルを試し、受理したモデルでサブエージェントを継続させる。セッション自身のモデルは変わらない。**v2.1.247 より前は、チェーンが対象とする障害でもサブエージェントは終了していた。**

### 5.9 MCPサーバーのスコープ

```yaml
---
name: browser-tester
mcpServers:
  - playwright:
      type: stdio
      command: npx
      args: ["-y", "@playwright/mcp@latest"]
  - github  # 既存サーバー参照
---
```

### 5.10 永続メモリ

| スコープ | 保存先 |
|:--|:--|
| `user` | `~/.claude/agent-memory/<name>/` |
| `project` | `.claude/agent-memory/<name>/` |
| `local` | `.claude/agent-memory-local/<name>/` |

---

### 5.11 サブエージェント出力のスキャン（v2.1.210+）

サブエージェントの最終レポートは、メイン会話の Claude が読む前に**指示形パターンのスキャン**を受ける。`<system-reminder>` 等の制御タグ偽装にはバックスラッシュが挿入されて無害化され、`bypassPermissions` / `--dangerously-skip-permissions` への言及などがあると `[harness: subagent output matched instruction-shaped pattern(s): ...]` マーカー行が付与される。レポートは「サブエージェントの発言であり権限を持たない」趣旨のヘッダ付きで届く。**サブエージェントにレポート経由で指示を中継させるハーネス設計はこのスキャンを考慮する必要がある**。

## 6. ヘッドレスモード（非対話モード）

公式ドキュメント: https://code.claude.com/docs/en/headless

### 6.1 基本使用法

```bash
# 単発クエリ
claude -p "このプロジェクトが何をするか説明して"

# ベアモード（高速起動、自動検出スキップ）
claude -p --bare "質問"
```

### 6.2 ベアモードのコンテキスト読み込み

`--bare` は自動検出をスキップするが、以下のフラグで選択的にコンテキストを読み込める:

| フラグ | 説明 |
|:--|:--|
| `--append-system-prompt` | システムプロンプトへの追加指示 |
| `--append-subagent-system-prompt` | **サブエージェント**のシステムプロンプトへの追加指示（`-p` の非対話モードのみ。v2.1.205 以降）。内部的に `CLAUDE_CODE_APPEND_SUBAGENT_SYSTEM_PROMPT` を設定する |
| `--append-subagent-system-prompt-file` | 上記の追加テキストを**ファイルから読む**（コマンドラインに載せられない長文用。v2.1.261 以降）。`--append-subagent-system-prompt` との併用は不可。`-p` の非対話モードのみ有効 |
| `--settings` | 設定ファイルの明示的指定 |
| `--mcp-config` | MCP設定ファイルの指定 |
| `--agents` | エージェント定義ディレクトリの指定 |
| `--plugin-dir` | プラグインディレクトリの指定。**v2.1.265 以降は「プラグイン群を入れた親フォルダ」も指定でき**、マニフェストを持つ子フォルダがそれぞれロードされる（実行中の子フォルダ追加・削除も拾われる）。`.zip` アーカイブも指定可。フラグを渡せない環境では環境変数 `CLAUDE_CODE_PLUGIN_DIRS`（v2.1.280、絶対パスを `:` / Windows `;` 区切り）で同等のロードが可能（`--plugin-dir` 指定分に追加される） |
| `--plugin-url <url>` | URL から `.zip` プラグインアーカイブを取得して当該セッションに読み込む（v2.1.129） |
| `--system-prompt-snapshot <on\|off>` | **v2.1.257 以降**。`off` で、会話の初回リクエスト時に記録したシステムプロンプトを再利用せず**毎リクエスト再構築する**。既定は `on` |

> **resume した会話でのシステムプロンプトフラグ（v2.1.265 で挙動整理）**: Claude Code は既定で、会話の初回リクエスト時にシステムプロンプトフラグのテキストを適用したシステムプロンプトを一度だけ構築してセッションに記録する。compact されるまで、以降の全リクエスト（`--resume` / `--continue` で戻った後を含む）はその記録済みプロンプトを使う。**後の起動で別のフラグテキストを渡しても、compact されるか新しい会話を始めるまで反映されない**。この記録は[機能フラグを取得するセッション](https://code.claude.com/docs/en/env-vars#features-that-need-feature-flag-fetching)でのみ働き、Bedrock / Google Cloud's Agent Platform / Microsoft Foundry などフラグを取得しないセッションでは毎リクエスト再構築されるため `--system-prompt-snapshot` も効かない。`--bare` / `CLAUDE_CODE_SIMPLE=1` の bare モードでは `--system-prompt-snapshot on` を明示しない限り記録はオフ。**v2.1.265 より前は、システムプロンプトフラグを渡すこと自体が記録をオフにしていた**（`--system-prompt-snapshot on` を渡した場合を除く）。プロンプト文言を `--continue` で回しながら調整するときは `off` を使う

### 6.3 出力フォーマット

| フォーマット | フラグ | 用途 |
|:--|:--|:--|
| テキスト | `--output-format text` | デフォルト。人間向け |
| JSON | `--output-format json` | 最終結果の構造化出力 |
| Stream JSON | `--output-format stream-json` | リアルタイムストリーミング |

#### 型付き出力

`--json-schema` で出力スキーマを指定して構造化データを取得:

```bash
claude -p "全APIエンドポイントを一覧" --output-format json --json-schema schema.json
```

#### ストリーミング

```bash
claude -p "ログを分析" --output-format stream-json --verbose --include-partial-messages
```

`--verbose` でシステムイベント（`system`, `api_retry` 等）も含める。

#### バックグラウンド作業が別ターンを起こしたときの読み方（2026-12-22 巡回で収載。CI ハーネスに直結）

バックグラウンド作業（バックグラウンドサブエージェント・ワークフロー・`Monitor` 等）が**追加のターンを発生させた場合**、`-p` の出力は1回の実行で複数ターン分になる。

| 出力形式 | 挙動 |
|:--|:--|
| `--output-format json` | **`result` フィールドには最終ターンのテキストしか入らない**。**v2.1.353 以降は `earlier_results` 配列**に、それ以前のターンの Claude の回答が**古い順の文字列**で並ぶ。**Claude が以前のターンで回答していなければ配列自体が付かない**（キー欠損を許容してパースすること）。公式の読み出し例: `jq -r '.earlier_results[]?, .result'` |
| `--output-format text`（既定） | **各ターンの結果をすべて印字する**。v2.1.295 より前は最終ターンのみだった |

> **（最重要）終了コード 0 でもバックグラウンド作業が打ち切られていることがある**: `claude -p` が**終了コード 0 で終わったのに、バックグラウンドサブエージェントの成果が回答に含まれていない**場合、**stderr に `Background tasks still running` で始まる行**が出ている。これは **Claude Code がバックグラウンド作業の待機上限（既定 10 分）に達して、その行が名指しする作業を打ち切った**ことを意味する。
>
> 待機を延ばすには `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` を上げる（例: 30 分なら `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=1800000 claude -p "<prompt>"`）。
>
> **ハーネス観点**: **終了コードだけで成否を判定する CI は、10 分を超えるバックグラウンド作業を静かに取りこぼす**。`-p` をパイプラインに組み込むハーネスは、(1) stderr の `Background tasks still running` を検査する、(2) 想定作業時間に合わせて待機上限を明示する、の2点を必須チェックにすべき。

### 6.4 ツール自動承認

```bash
claude -p "テストを実行して修正" --allowedTools "Edit,Bash(npm test *)"
```

### 6.5 セッション継続

```bash
# 最後のセッションを継続
claude -p --continue "前回の続き"

# 特定セッションIDで再開
claude -p --resume SESSION_ID "追加作業"
```

---

## 7. スキル一覧のコンテキストバジェット（説明の切り詰め）

**ハーネス設計上の重要な制約。** Claude Code は毎ターン「スキル名＋説明」の一覧をコンテキストに載せる。名前は必ず全件載るが、スキルが増えると説明が文字数バジェットに収まるよう切り詰められ、Claude がリクエストとマッチさせるためのキーワードが落ちることがある。

- **バジェット**: モデルのコンテキスト窓の 1%（`skillListingBudgetFraction`、デフォルト `0.01`）
- **溢れたときの挙動**: 呼び出し頻度の低いスキルから説明が落とされ、よく使うスキルはフルテキストを維持する
- **1スキルあたりの上限**: `description` + `when_to_use` の合算で 1,536 文字（`skillListingMaxDescChars`）。バジェットに関係なく適用される
- **診断**: `/doctor` が一覧のコンテキストコストと寄与の大きいスキルを推定表示。バジェット超過時は `--debug` のデバッグログにも警告が出る
- **診断（v2.1.252 以降）**: `/skill-doctor` が**スキル単位のコンテキストコストと呼び出し回数**を出し、一度も使われていないスキルを名指しする。「同梱したが実際には呼ばれていないスキル」を剪定する際の一次情報
- **`/context` の Skills 行**: バジェット適用後のサイズを表示（モデルが実際に受け取る量と一致）。v2.1.196 より前は全説明のフルテキストを数えており、設定バジェットの数倍の値を表示することがあった

**対処の選択肢（多様性を残す）**:

| 方針 | 手段 | トレードオフ |
|:--|:--|:--|
| バジェットを増やす | `skillListingBudgetFraction` を `0.02`（2%）等に、または `SLASH_COMMAND_TOOL_CHAR_BUDGET` で固定文字数指定 | 毎ターンのコンテキスト消費が増える |
| 低優先スキルを名前のみに | `skillOverrides` で `"name-only"` を指定 | 該当スキルは呼び出せるが内容が見えない |
| 使われていないスキルを外す | `/skill-doctor` で未使用スキルを特定し無効化 | 判断材料が実測ベースになる。ただし v2.1.252 以降＋feature flag 取得が必要 |
| 説明を元から絞る | `description` / `when_to_use` の冒頭に主要ユースケースを置く | 執筆コストがかかるが最も副作用が少ない |

> ハーネス作成時の指針: スキルを大量に同梱する構成では、`description` の冒頭にトリガー語を置くことが実質的な必須条件になる。段階的開示（詳細は SKILL.md 本体、一覧には要約のみ）と整合する。

---

## 参考リンク

- Skills: https://code.claude.com/docs/en/skills
- 組み込みコマンド: https://code.claude.com/docs/en/commands
- サブエージェント: https://code.claude.com/docs/en/sub-agents
- ヘッドレスモード: https://code.claude.com/docs/en/headless
- エージェントチーム: https://code.claude.com/docs/en/agent-teams
- プラグイン: https://code.claude.com/docs/en/plugins
- プラグイン発見: https://code.claude.com/docs/en/plugins/install
- スケジュールタスク: https://code.claude.com/docs/en/scheduled-tasks
- クラウドスケジュールタスク: https://code.claude.com/docs/en/web-scheduled-tasks
