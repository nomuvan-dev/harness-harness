# OpenAI Codex CLI コマンド仕様

最終更新: 2026-12-26（巡回更新。**新リリースなし（0.180.0 のまま）。本文の実変更もゼロで、全件が積み残しの消化と既存記述の訂正**: グローバルフラグ **`--strict-config` / `--local-provider` / `--worktree` / `--not-so-yolo`** を新規収載、**`--oss` の「（Ollama）」断定を訂正**（実際は LM Studio と Ollama の2択で未指定なら対話的に尋ねられる）、**`--approve-for-me` の実体**（`on-request` ＋ `workspace-write` の組み合わせ、`--sandbox` / `--yolo` と競合）を収載、スラッシュコマンド **`/config` / `/app`** を新規収載、**§2.3.1 機能成熟度ラベル**を新設、**`--web-search` は今回も本文未収載**を確認）

前回: 2026-12-13（巡回更新。0.172.0〜0.177.3 を反映: **`codex --cloud` / `codex resume --cloud` / `codex exec --cloud`**、**レガシー `codex cloud` / `codex apply` の削除**、**`-c` / `--config` の非推奨化**、`/status` のタブ化レポート、`/diff` の worktree 全体表示、`/plugins`、スラッシュコマンド引数の Tab 補完）

前回: 2026-09-24（巡回更新。0.156.0 の `/tui`・`/voice settings`・`/daemon`・`--no-daemon`・`/usage` アナリティクス拡張、personality 非推奨を反映）

---

## 1. Slash Commands 一覧

対話モード（TUI）内で `/` プレフィックスを付けて実行するコマンド群。

### 1.1 モデル・モード制御

| コマンド | 構文 | 説明 |
|----------|------|------|
| `/model` | `/model` | 使用モデルと推論レベルを選択・変更 |
| `/plan` | `/plan [prompt]` | プランモードに切り替え（任意でプロンプト送信） |
| `/fast` | `/fast` | **2026-12-25 巡回で訂正・更新**（従来「`/fast [on\|off\|status]`」「GPT-5.4 の Fast モード」と記載していたが、引数形式は公式本文で確認できず対応モデルも陳腐化していた）。速度を Fast に切り替える。**引数ではなく、アクティブなコマンドをもう一度打つと Standard に戻る**。**選択は CLI が保存する**（セッションを跨いで残るため、非対話ハーネスを同じホームで回すときは前回の選択を引き継ぐ点に注意）。対応モデルは **GPT-6.3 Astra / GPT-6.2 Sol**（ChatGPT サインイン時に CLI と IDE 拡張でも使える。API キーサインインでは API トークンレート）。フッターに表示するには `/statusline` |
| `/ultrafast` | `/ultrafast` | **2026-12-25 巡回で新規収載（従来 specs・mapping のどちらにも存在しなかった）**。速度を Ultrafast に切り替える。**GPT-6.2 Astra と対応版の GPT-6.2 Sol** で利用でき、**同一モデルの Standard に対して最大 4.5 倍のトークン生成速度**。`/fast` と同じく、もう一度打つと Standard に戻り、選択は CLI が保存される。**Claude Code 側に Ultrafast 相当はない**（Claude の Fast モードは `/fast` の2段階のみ。2026-12-25 巡回で `code.claude.com/docs/en/*.md` 全文を検索して `ultrafast` の記載が無いことを確認） |
| `/personality` | `/personality` | ~~応答スタイルを選択（friendly / pragmatic / none）~~ **0.156.0 で TUI からの personality 選択が削除**。非推奨の `friendly` / `pragmatic` 設定は応答スタイルを選択しなくなった |
| `/tui` | `/tui` | オプションのフルスクリーン UI を選択（次回起動から適用）。トランスクリプト検索・マウス選択・右クリックコピー対応（0.156.0+） |
| `/voice settings` | `/voice settings` | 音声会話の音声を選択（0.156.0+）。音声会話自体は 0.156.0 でデフォルト有効化され、F8 でトグル。Linux / Windows 向け音声ランタイム同梱 |
| `/experimental` | `/experimental` | サブエージェント等の実験的機能を有効/無効化 |

### 1.2 コード・差分操作

| コマンド | 構文 | 説明 |
|----------|------|------|
| `/diff` | `/diff` | Git の変更差分を表示（未追跡ファイル含む）。**0.174.0 でチャット横レビューとファイル引用の全行ハイライトに対応、0.175.0 で staged / unstaged / untracked をサブディレクトリからでも worktree 全体で表示**（2026-12-13 巡回で反映） |
| `/plugins` | `/plugins` | **0.177.0 で追加**（2026-12-13 巡回で反映）。Cloud でインストール済み ChatGPT プラグインを検索し、autocomplete でメンションする |
| `/review` | `/review` | ワーキングツリーの変更をレビュー分析（ベースブランチ差分、未コミット変更、特定コミット等のプリセット） |
| `/copy` | `/copy` | 最新の Codex 出力をクリップボードにコピー。**0.154.0 以降、リッチテキストアプリへの貼り付けで書式が保持される**ようになり、`/copy` でステータス出力もコピーできる |
| `/mention` | `/mention <path>` | 特定のファイルやフォルダを会話に添付 |
| `@` mention | `@<query>` | ファイル / ディレクトリ / プラグイン / スキルを単一ピッカーで検索（0.131.0+ で統合） |

### 1.3 権限・セキュリティ

| コマンド | 構文 | 説明 |
|----------|------|------|
| `/permissions` | `/permissions` | Codex が承認なしで実行可能な操作を設定。named permission profile（カスタムプロファイルを含む）を選択可能（0.135.0+） |
| `/sandbox-add-read-dir` | `/sandbox-add-read-dir <path>` | Windows サンドボックスに読み取りディレクトリを追加 |

### 1.4 セッション管理

| コマンド | 構文 | 説明 |
|----------|------|------|
| `/resume` | `/resume` | 保存済みセッション一覧から会話を再開。0.148.0+ でピッカーからセッションのアーカイブ / アーカイブ復元が可能 |
| `/fork` | `/fork` | 現在の会話を新しいスレッドに複製。ページネーション付き履歴・一時フォーク（スレッド一覧に非表示）に対応（0.146.0+） |
| `/new` | `/new` | 同じ CLI セッション内で新しい会話を開始。新セッションへの命名に対応（0.146.0+） |
| `/side` | `/side` | サイド会話を開始（作業中の本線を止めずにクイック質問。スラッシュコマンド・シェルプロンプトも使用可） |
| `/goal` | `/goal [create\|pause\|resume\|clear\|edit]` | 永続化されたゴール駆動ワークフローを管理（0.128.0+。ランタイム継続・モデルツール統合あり。`edit` は 0.131.0+） |
| `/clear` | `/clear` | 表示をリセットし、同じセッション内でチャットを再開。新セッションへの命名に対応（0.146.0+） |
| `/compact` | `/compact` | 会話履歴を圧縮してコンテキスト容量を節約 |
| `/title` | `/title <text>` | アクティブターン中でもセッションタイトルを編集可能（0.128.0+） |
| `/archive` | `/archive` | 現在のセッションをアーカイブ（復元するまで resume / fork から保護。CLI 等価: `codex archive` / `codex unarchive`、0.136.0+） |
| `/delete` | `/delete` | セッションの完全削除（確認セーフガード・サブエージェントのクリーンアップ付き。CLI 等価: `codex delete`、app-server: `thread/delete`。0.140.0+） |
| `/import` | `/import` | **Claude Code / Cursor からセットアップを選択的にインポート**（0.140.0+）。0.145.0 で Cursor 対応と対象拡大: 設定・MCP サーバー・プラグイン・セッション・コマンド・プロジェクトスコープのメモリ |
| `/export` | `/export` | **会話全体を Markdown へエクスポート**（0.148.0+）。クリップボードへコピー、または新規ファイルとして保存を選択 |

### 1.5 情報・デバッグ

| コマンド | 構文 | 説明 |
|----------|------|------|
| `/status` | `/status` | セッション設定とトークン使用量を表示。TUI がリモートトランスポート経由で接続されている場合は接続詳細とサーバーバージョンも表示（0.135.0+）。0.148.0+ では対象となる Business / Enterprise ワークスペースでスレッド単位の**推定クレジット / USD コスト**とモデル・推論・速度・トークンの内訳を表示（ステータスライン・ターミナルタイトルにも反映。取得は非同期で、開いた後にカードが更新される）。**0.174.0 でタブ化レポートに刷新**（2026-12-13 巡回で反映）: ライブ使用量・レート制限・アクティブチャットの確定済み権限を表示し、個別フィールド / レポート全体をコピーできる。**0.175.0 でカスタムモデルプロバイダが報告するレート制限も表示** |
| `/usage` | `/usage` | 日次・週次・累計のアカウントトークン使用量ビュー（0.140.0+）。usage-limit reset credits の表示・redeem（0.142.0+、0.144.0 でクレジット種別・期限表示と選択 redeem）。**0.156.0 でアナリティクスダッシュボードに拡張**: アカウント使用量・トークン合計に加えプラグイン / スキルのアクティビティを閲覧可能 |
| `/debug-config` | `/debug-config` | 設定レイヤーと requirements 診断を出力 |
| `/ps` | `/ps` | 実験的バックグラウンドターミナルと出力を表示 |
| `/mcp` | `/mcp` | 設定済み MCP ツールの一覧を表示 |
| `/statusline` | `/statusline` | フッターのステータスライン項目を設定・並べ替え |

### 1.6 その他

| コマンド | 構文 | 説明 |
|----------|------|------|
| `/agent` | `/agent` | アクティブなエージェントスレッドを切り替え（サブエージェント検査） |
| `/cd` | `/cd <PATH>` | TUI セッションの作業ディレクトリを変更（0.149.0+） |
| `/pwd` | `/pwd` | 現在の作業ディレクトリを表示（0.149.0+） |
| `/cwd` | `/cwd` | 作業ディレクトリの管理（0.149.0+） |
| `/apps` | `/apps` | アプリ（コネクタ）を閲覧しプロンプトに挿入 |
| `/daemon` | `/daemon` | ローカルバックグラウンドサーバー（デーモン）を更新（0.156.0+）。CLI フラグ `--no-daemon` でデーモンをバイパス可能 |
| `/init` | `/init` | カレントディレクトリに AGENTS.md の雛形を生成 |
| `/feedback` | `/feedback` | ログと診断情報をメンテナーに送信 |
| `/send-feedback` | `/send-feedback` | `/feedback` の別名 |
| `/logout` | `/logout` | 現在のセッションの認証情報をクリア |
| `/exit` / `/quit` | `/exit` | CLI セッションを終了 |
| `/config` | `/config` | **2026-12-26 巡回で新規収載**（従来 specs・mapping のどちらにも存在しなかった）。**ターミナル環境設定を開く**。グループ別の閲覧と `/` キーでの検索に対応し、**変更は自動保存される**。フルスクリーントランスクリプトでは `/config` → **Sessions** → **Collapse turn details** で完了済みアクティビティをプロンプト単位に折り畳める（既定オフ。最終回答は常に表示され、トランスクリプト検索は折り畳んだ出力も対象にする）。Claude Code 側の `/config` と同名・同趣旨 |
| `/app` | `/app` | **2026-12-26 巡回で新規収載**。**現在のセッションを ChatGPT デスクトップアプリで開き直す**（macOS / Windows のみ）。CLI サブコマンド `codex app` の対になるもので、`codex app` は逆にターミナルからデスクトップアプリを起動する（macOS はワークスペースパスを開き、Windows は開くべきパスを表示。未インストールならインストーラを起動）。**既収載の `/apps`（アプリ＝コネクタの閲覧）とは別物**なので混同しないこと |

### 1.7 一次リファレンス突合で判明した未収載コマンド（2026-12-21 巡回で新規収載）

`reference/commands.md` と `developer-commands.md` を突合したところ、**29 コマンドが未収載**だった（3 回続けて TODO に積まれていた項目の決着）。ハーネス設計に効く順に示す。

**ハーネス設計に直結**

| コマンド | 説明 | Claude Code 側の対応 |
|:--|:--|:--|
| `/hooks` | **ライフサイクルフックの一覧と管理** | `/hooks` |
| `/skills` | スキルの一覧と実行 | `/skills`（スキル一覧は `/` メニュー） |
| `/subagents` | **アクティブなサブエージェントスレッドの切り替え**（既収載の `/agent` と同義系。公式表記はこちら） | `/agents` |
| `/agents` | **エージェントコマンドセンターを開く** | `/agents` |
| `/memories` | **メモリの利用と生成の設定**（`memories.*` キー群。specs/codex/configuration.md §1.4.5） | `/memory` |
| `/approve` | **直近の自動レビュー拒否に対して1回だけリトライを承認する**（`auto_review`。§1.4.2） | 相当なし（auto モードの確認プロンプト） |
| `/worktree` | **管理された Git worktree でチャットを開始 / 継続** | `EnterWorktree` ツール |
| `/presets` | **プロンプトやスラッシュコマンドを保存して再実行** | カスタムスラッシュコマンド（`.claude/commands/`） |
| `/warnings` | 保持された警告と診断の確認 | `claude doctor` / `/status` |
| `/setup-default-sandbox` | **昇格エージェントサンドボックスのセットアップ（Windows 限定）** | `/sandbox`（§5） |

**セッション・実行先の制御**

| コマンド | 説明 |
|:--|:--|
| `/cloud` | クラウド実行が使える場合にチャットをクラウドで走らせる |
| `/local` | チャットをローカルワークスペースで走らせる |
| `/cloud-environment` | チャットに使うクラウド環境を選択 |
| `/project` | 新規チャットのプロジェクトを選択 |
| `/rename` | 現在のチャットの名前を変更 |
| `/recap` | 現在の会話の要約を生成 |
| `/btw` | **サイドチャットを開く**（Claude Code の `/btw` と同名・同趣旨） |
| `/stop` | **バックグラウンドターミナルを全停止** |
| `/clean` | （`reference/commands.md` 掲載） |
| `/reasoning` | 現在のチャットの reasoning effort を選択 |

**IDE 連携・UI**

| コマンド | 説明 |
|:--|:--|
| `/ide` | 開いているファイル・選択範囲など IDE コンテキストを取り込む |
| `/ide-context` | **IDE コンテキストの自動取り込みをオン / オフ** |
| `/keymap` | TUI キーバインドの再割り当て（`tui.keymap`。§1.3 参照） |
| `/vim` | コンポーザの Vim モード切り替え |
| `/theme` | シンタックスハイライトのテーマ選択 |
| `/raw` | raw スクロールバックモードの切り替え |
| `/daybreak` | アカウントとモデルが対象のとき Daybreak を切り替え |
| `/pet` / `/pets` | ターミナルペットの選択 / 非表示 |

> **`/agent` と `/subagents` の関係**: 既収載の §1.6 `/agent` は公式一次リファレンスでは `/subagents` として記載されている。ハーネスのドキュメントやスクリプトで参照する場合は `/subagents` を正とし、`/agent` は旧名または別名として扱う。

> 公式ドキュメント: [Slash Commands](https://developers.openai.com/codex/cli/slash-commands) / [Commands reference](https://learn.chatgpt.com/docs/reference/commands) / [Developer commands](https://learn.chatgpt.com/docs/developer-commands)

---

## 1.8 カスタムプロンプト（`~/.codex/prompts/`）— **2026-12-25 巡回で新規収載。ただし公式は非推奨**

> **収載の経緯**: `custom-prompts.md` は積み残しの未突合ページだった。突合した結果、**この機構は specs/codex にも mapping/ にも1行も無かった**一方で、`mapping/claude-to-codex.md` は Claude の `$ARGUMENTS` を「Codex に対応なし」と断定していた。**Claude のカスタムスラッシュコマンドの正しい対応先はスキルではなくこのカスタムプロンプトで、しかも引数機能は Codex 側の方が広い。**

Markdown ファイルをスラッシュコマンドとして再利用する機構。**Codex CLI と IDE 拡張の両方**で使える。

> **【重要】公式は「カスタムプロンプトは非推奨（deprecated）」と明記し、スキルへの移行を案内している。** 理由は (a) **明示的な呼び出しが必須**でモデルによる暗黙の起動ができない、(b) **ローカルの Codex ホーム（`~/.codex`）にしか置けずリポジトリ経由で共有できない**こと。**新規ハーネスの変換先にはスキルを選ぶこと。** 既存のカスタムプロンプトを移行する場合のみ本節を参照する。

### 配置と起動

| 項目 | 内容 |
|:--|:--|
| 配置先 | `~/.codex/prompts/<name>.md`（**トップレベルの `.md` のみ走査**。サブディレクトリとそれ以外の拡張子は無視される） |
| 起動 | スラッシュコマンドメニューで `/prompts:<name>`（例: `/prompts:draftpr`） |
| 反映 | **Codex の再起動または新規チャットが必要**（セッション開始時にメタデータとプレースホルダを解決するため）。ファイルを置いただけでは出てこない |
| 共有 | 不可（リポジトリに載らない）。共有したいならスキルへ |

### フロントマター

| キー | 内容 |
|:--|:--|
| `description` | スラッシュコマンドのポップアップでコマンド名の下に表示される |
| `argument-hint` | 期待する引数の説明（`argument-hint: KEY=<value>` 形式） |

**`allowed-tools` 相当のツール制限キーは存在しない**（2026-12-25 巡回で確認）。Codex 側でツールを絞るには `approval_policy` / サンドボックス / `features.*` による全体制御しかない。

### プレースホルダ（**Claude 側より機能が広い**）

| 記法 | 展開 |
|:--|:--|
| `$1` 〜 `$9` | コマンド名の後ろにスペース区切りで渡した引数の位置指定 |
| `$ARGUMENTS` | 上記の全部入り |
| `$FILE` / `$TICKET_ID` 等（大文字の名前） | **名前付きプレースホルダ**。`KEY=value` 形式で渡す。値にスペースを含むならクォートする（`FOCUS="loading state"`） |
| `$$` | リテラルの `$` を1個出力する |

**コマンド実行結果の埋め込み（Claude の `` !`command` ``）に相当する記法はない。** 事前にシェルスクリプトでコンテキストを生成し、引数として渡すこと。

```markdown
---
description: Prep a branch, commit, and open a draft PR
argument-hint: [FILES=<paths>] [PR_TITLE="<title>"]
---

Create a branch named `dev/<feature_name>` for this work.
If files are specified, stage them first: $FILES.
Commit the staged changes with a clear message.
Open a draft PR on the same branch. Use $PR_TITLE when supplied; otherwise write a concise summary yourself.
```

```text
/prompts:draftpr FILES="src/pages/index.astro src/lib/api.ts" PR_TITLE="Add hero animation"
```

## 2. codex exec（非対話モード）

CI/CD パイプラインやスクリプトから Codex を呼び出すための非対話実行モード。

### 2.1 基本構文

```bash
codex exec "タスクの説明"
codex e "タスクの説明"          # エイリアス

# stdin からプロンプトを渡す
echo "テストを実行して" | codex exec -

# サイレント実行（CI 向け）
codex -q "タスクの説明"
```

### 2.2 主要オプション

| オプション | 説明 |
|-----------|------|
| `--color <always\|never\|auto>` | ANSI カラー出力の制御 |
| `--ephemeral` | セッションファイルを永続化せずに実行 |
| `--json` / `--experimental-json` | 改行区切り JSON イベントを出力 |
| `--output-last-message, -o <path>` | 最終アシスタントメッセージをファイルに書き出し |
| `--output-schema <path>` | **【2026-12-24 巡回で訂正。従来「ツール出力を検証する JSON Schema」と記載していたのは誤り】最終応答（final response）を JSON Schema に適合させる**。`non-interactive-mode.md` 本文の `Create structured outputs with a schema` 節で確認。**検証ではなく生成の制約**で、対象は**ツール出力ではなく最終応答**。`-o <path>` と併用して最終 JSON をファイルに書ける（stdout にも同じ JSON が出る）。**後続ステップが安定したフィールドを要求する自動化（ジョブサマリ・リスクレポート・リリースメタデータ等）向け**で、**Claude Code 側に `--output-schema` 相当はなく**、`--output-format stream-json` はイベント列の形式指定であって最終応答のスキーマ強制ではない点が非対称 |
| `--skip-git-repo-check` | Git リポジトリ外での実行を許可 |
| `--trust` | プロジェクト信頼を明示的に保存（0.169.0+。`codex review` でも可）。**0.169.0 以降、未信頼ディレクトリでは `--sandbox workspace-write` でもプロジェクト設定と MCP サーバーは無効のまま**で、信頼付与には本フラグが必要 |

### 2.3 グローバルフラグ（全サブコマンド共通）

| フラグ | 説明 |
|--------|------|
| `--model, -m <model>` | 使用モデルを指定 |
| `--ask-for-approval, -a <policy>` | 承認ポリシー（`on-request` / `never`）。**2026-12-28 巡回で訂正: `untrusted` は廃止され、選択可能な承認ポリシーではなくなった**（指定すると起動を妨げうる）。厳しめの挙動は `~/.codex/config.toml` の `[projects."<path>"] trust_level = "untrusted"` へ移行する。**2026-12-30 巡回で追補: この移行先には但し書き3点がある**（①`approval_policy` を明示すると `trust_level` が効かない ②managed `allowed_approval_policies` に `untrusted` が要る ③プロジェクトローカル設定が無効化される（**2026-12-31 巡回で射程を特定: `.codex/config.toml` だけでなくプロジェクトローカルの hooks と rules も読まれなくなる**。ユーザー／システム層は引き続き読まれる））。詳細は specs/codex/configuration.md §5.2 |
| `--sandbox, -s <mode>` | サンドボックスモード（`read-only` / `workspace-write` / `danger-full-access`） |
| `--profile, -p <name>` | 設定プロファイルを読み込み |
| `--config, -c <key=value>` | 設定値を上書き。**0.175.0 で非推奨化され、レガシー設定キーに限定された**（2026-12-13 巡回で反映）。他の設定は専用フラグまたは `config.toml` を使う。**`-c` に依存する CI スクリプト・ハーネスは要修正** |
| `--cd, -C <path>` | 作業ディレクトリを設定 |
| `--add-dir <path>` | 追加の書き込み可能ディレクトリを付与 |
| `--image, -i <path>` | 画像ファイルを添付 |
| `--full-auto` | ~~低摩擦モード（on-request 承認）~~ **0.147.0 で削除**。代わりに `--sandbox workspace-write` を使用 |
| `--approve-for-me`（別名 `--not-so-yolo`） | 自動レビュー済み承認を有効化（0.147.0+）。レビューを通過した操作を自動承認。**2026-12-26 巡回で本文から詳細を収載**: 実体は **`on-request` 承認 ＋ `workspace-write` サンドボックスの組み合わせ**で、**`--sandbox` / `--yolo` とは競合**し、対話 CLI では `--ask-for-approval` も併せて拒否される。別名 `--not-so-yolo` は従来未収載だった。**このフラグが明示的なオプトインとして存在すること自体が、2026-12-25 に撤回した「`workspace-write` セッションは自動承認レビューが既定」の誤りの裏付けになる**（既定であればオプトインフラグは要らない） |
| `--yolo` | 承認・サンドボックスを完全バイパス（非推奨） |
| `--dangerously-bypass-hook-trust` | hook trust フローを明示的にバイパス（CI 等向け、0.131.0+） |
| `--profile-v2 <name>` | レイヤー化プロファイル v2 を使用（複数 TOML を重ね合わせ。旧 `[profiles]` 併用時は拒否、0.131.0+） |
| `--enable / --disable <feature>` | 機能フラグの有効化/無効化 |
| `--no-alt-screen` | TUI の代替画面モードを無効化 |
| `--no-daemon` | ローカルバックグラウンドサーバー（デーモン）を使わずに実行（0.156.0+） |
| `--cloud` | **0.174.0 で追加**（2026-12-13 巡回で反映）。`codex --cloud` で Cloud チャットを開始、`codex resume --cloud` で再開、`codex exec --cloud`（0.175.0+）でスクリプトから Cloud タスクを実行し結果を JSON でストリーム |
| `--env <ENV_ID>` | **0.174.0 で追加**（2026-12-13 巡回で反映）。新規 Cloud チャットの環境を選択。端末はプロジェクトごとに選んだ環境を記憶する |
| `--oss` | ローカル OSS モデルプロバイダーを使用。**2026-12-26 巡回で訂正**: 従来「（Ollama）」と断定していたが、公式本文は **LM Studio と Ollama の2択**で、`--local-provider` / `oss_provider` の指定がなければ**どちらを使うか対話的に尋ねられる**（非対話の `codex exec` では選べないため、CI では `--local-provider` か `oss_provider` を明示すること） |
| `--local-provider <lmstudio\|ollama>` | **2026-12-26 巡回で新規収載**。`--oss` と併用するローカルプロバイダーを選び、その実行に限り `oss_provider` を上書きする |
| `--strict-config` | **2026-12-26 巡回で新規収載。ハーネス保守に直結**。`config.toml` に**その Codex バージョンが認識しないフィールド**が含まれていたらエラーにする（既定 `false`＝黙って無視）。対応するのは `codex` / `exec` / `review` / `resume` / `fork` / `app-server` / `exec-server` といったランタイム系コマンド。**本リポジトリの specs が追いかけている「キー名の新設・改名・削除」を、ハーネス側で検出する唯一の公式手段**で、Claude Code 側に同等のフラグはない（壊れた設定は `~/.claude/backups/` 退避で復旧されるが、未知キーの検出はしない） |
| `--worktree` | **2026-12-26 巡回で新規収載**。管理された Git worktree で開始する。**新規対話セッション / `codex fork <SESSION_ID>` / `codex exec` / `codex exec fork` が対象**で、**ローカル実行が必須**。`resume` / `review` / `--ephemeral` / `--ignore-user-config` とは併用不可。詳細は specs/codex/configuration.md §8.1 |
| `--search` | ライブ Web 検索を有効化。**2026-12-28 巡回で定義を補強**: 公式グローバルフラグ表は boolean（既定 `false`）で、**「`web_search` を既定の `"cached"` ではなく `"live"` にする」**と明記している。つまり `--search` は**4値モードの指定フラグではなく、`cached` → `live` の一段上げに固定されたスイッチ**である（`disabled` / `indexed` はフラグでは指定できず `config.toml` か `-c` 上書きが要る） |
| `--ignore-rules` | **2026-12-28 巡回で新規収載。権限設計に直結**。boolean（既定 `false`）。**その実行に限りユーザー／プロジェクトの execpolicy `.rules` ファイルを読み込まない**。公式本文は「管理された自動化環境で `.rules` を飛ばしたいとき」に使うと説明する。**ハーネス保守上の要点**: `.rules` は Codex 側の権限機構の中核（specs/codex/configuration.md 参照）だが、**呼び出し側がこのフラグ1つで丸ごと無効化できる**。`.rules` を安全の最終防衛線として配るハーネスは、`--ignore-rules` と `--ignore-user-config`、`--dangerously-bypass-approvals-and-sandbox` を**起動側（CI のジョブ定義・ラッパースクリプト）で塞ぐ前提**でなければ担保にならない。なお同名の設定キー `auto_review.ignore_rules` は**別概念**（自動レビューの除外ルール配列）なので混同しないこと |
| `--thread-source <SOURCE>` | **2026-12-28 巡回で新規収載**。新規／フォークしたスレッドの**ソースラベル**を設定する（既定 `user`）。**resume したスレッドは元のラベルを保持する**。分析・監査でハーネス起動分を人手起動と区別したいときの口 |
| `--effort <level>` | **0.180.0 で追加（2026-12-24 巡回で収載。changelog 先行＝公式ドキュメント本文は未収載）**。`codex exec` と `codex review` で推論レベルを指定する（#68370, #68374, #68378）。**これまで Codex 側の推論レベル指定は対話 TUI の `/model` ピッカーと `config.toml` の `model_reasoning_effort` だけで、非対話実行ではプロファイル / `-c` 上書き経由しかなかった**。**Claude Code の `--agents` の `effort` / `CLAUDE_CODE_SUBAGENT_EFFORT` に相当する非対話の調整口が、ようやく CLI フラグとして揃った** |
| `--verbosity <level>` | **0.180.0 で追加（changelog 先行）**。ローカル実行の `codex exec` / `codex review` のみ対応（#68374） |
| `--reasoning-summary <mode>` | **0.180.0 で追加（changelog 先行）**。ローカル実行の `codex exec` / `codex review` のみ対応（#68378） |
| `--service-tier <tier>` | **0.180.0 で追加（2026-12-25 巡回でフラグ名を特定。changelog 先行＝公式ドキュメント本文は未収載）**。新規ローカル会話のサービスティアを指定（#68914） |
| `--approvals-reviewer <reviewer>` | **0.180.0 で追加（2026-12-25 巡回でフラグ名を特定。changelog 先行）**。ローカル `codex exec` で承認レビュアーを指定（#68935）。設定キー `approvals_reviewer`（`user` / `auto_review`）の呼び出し単位の上書きに相当する。**非対話ハーネスで自動レビューを明示的に切る / 入れる口**がフラグとして用意された |
| `--web-search` | **0.180.0 で追加（2026-12-25 巡回でフラグ名を特定。changelog 先行）**。ローカル `codex exec` で Web 検索を制御（#68944）。既存の `--search` との関係は本文未収載のため次回確認 → **2026-12-27 巡回でも本文未収載を確認**（`--web-search` の字面が当たるのは changelog 3本のみで、`learn.chatgpt.com/docs/*.md` の本文には1件もない）。**`--search` 側は 2026-12-27 巡回で決着**: `codex-manual.md` と `developer-commands.md` の2ページが一致して **`--search` ＝ `web_search = "live"`**（ライブブラウジングへの切り替え）と明記しており、既定の `cached` モードから `live` へ上げるフラグである。**`--web-search` がこの `--search` の別名なのか、`web_search` の4値を呼び出し単位で指定する新フラグなのかは依然本文未収載**。**2026-12-28 巡回で4回目の未収載を確認し、調査方法を切り替えた**: 今回 `codex-manual.md` に **`codex exec` のオプション表そのもの（展開済み Markdown テーブル、25 行）** を見つけて全行を照合したところ、**`--web-search` / `--service-tier` / `--approvals-reviewer` / メモリ読み取りフラグの4件はいずれも1行も存在しなかった**。つまり「本文のどこかにあるのに探せていない」のではなく、**`codex exec` の正準なオプション表に載っていない**ことが確定した。**2026-12-30 巡回で決着（5回据え置きの終了）。`--search` の別名ではなく、4値モードを呼び出し単位で指定する新フラグである**: 一次を **PR 本体の本文（`gh api repos/openai/codex/pulls/68944`）** まで辿ったところ、**`--web-search <MODE>` で `disabled` / `cached` / `indexed` / `live` の4値を受ける**と明記されていた。対象は**ローカルのプロンプト・`resume`・`fork`**で、**full access は `cached` を `live` に格上げしうる**（`--yolo` 等の既定格上げと整合）。**プロンプトなしの `fork` では拒否**される（ターンを開始しないため）ほか、**cloud / remote / review の各コマンドでも拒否**される。したがって `--search`（`cached` → `live` の一段上げに固定）の上位互換にあたり、**`disabled` / `indexed` は `--web-search` でしか指定できない**。なお本文（`learn.chatgpt.com/docs/*.md` / `codex-manual.md` の正準オプション表）には **2026-12-30 時点でも未収載**（安定版は依然 0.180.0、プレリリースは `rust-v0.181.0-alpha.34` まで）|
| `--read-memories` / `--no-read-memories` | **0.180.0 で追加（#68947）。2026-12-30 巡回でフラグ名を特定し5回据え置きを決着**（PR 一覧にはフラグ名がなく、**PR 本体の本文**に書かれていた）。**プロファイルのメモリ読み取り設定を、新規ローカルプロンプトまたは `review` に限って上書きする**。**メモリの生成側は変更しない**（読み取りのみ）。**読み取りにはそもそも memories 機能が有効である必要がある**。**【ハーネス設計に直結】managed ポリシーは設定ロードのたびに再チェックされ、ポリシーが読み取りを要求している場合 `--no-read-memories` は拒否される**（＝管理下の組織ではメモリ読み取りを呼び出し単位で切れない）。あわせて同 PR で、**`--worktree` がチェックアウトを作った後にスレッド起動が失敗した場合、そのパスと削除方法が報告される**ようになった。**本文には 2026-12-30 時点でも未収載** |

> **【2026-12-25 巡回の手順上の発見】フラグ名は changelog 要約になくても GitHub リリース本体の PR 一覧には書かれている**: 2026-12-24 巡回はこの4件を「サービスティア / 承認レビュアー / Web 検索 / メモリ読み取り」という**要約文のまま1行に畳み、「フラグ名は changelog に記載がない」と記録して閉じた**。実際には同じリリースの **PR 一覧セクション**に `#68914 Add \`--service-tier\` to codex exec` のように**フラグ名がそのまま書かれていた**。**要約セクションだけ読んで「名前は不明」と結論しないこと**（2026-12-17 の「ステータスコード単体を結論の根拠にしない」と同型で、**一次情報の一部だけを見て打ち切った**例）。`api.github.com/repos/openai/codex/releases` の `body` は要約と PR 一覧の二層構造になっている。

> **【2026-12-30 巡回の手順上の発見。一次情報は三層ある】`--web-search` と `--read-memories` は、5回据え置かれた末に PR 本体の本文で決着した**: 2026-12-25 に「リリース `body` は**要約と PR 一覧の二層構造**」と学び、2026-12-28 に「正準なオプション表に本当に無い」ことまで確定させたが、**そこで止まって「次回は 0.181.0 安定版のリリースノートを見る」と記録した**。実際には **`gh api repos/openai/codex/pulls/<番号>` で PR 本体を引けば、受け付ける値・適用範囲・拒否条件まで書かれていた**——`--web-search` の4値も、`--read-memories` というフラグ名そのものも、**0.180.0 の時点ですでに公開されていた**。
>
> **つまり一次情報は「changelog 要約 → リリース本体の PR 一覧 → PR 本体の本文」の三層**で、**過去5回はそれぞれ、前の回が名指しした層だけを見て打ち切っていた**。2026-12-28 の「取得経路の不在を結論として記録し、次の回に疑わせる仕掛けを残さなかった」と同型だが、今回は**「公式ドキュメント本文に無い」ことを確定させた達成感が、その先を探す動機を消した**点が新しい。**ドキュメント本文に無いことの確定は、調査の終点ではなく実装側の一次情報へ移る合図である。**
>
> **手順**: changelog が PR 番号を書いているなら、**本文未収載を確認した時点で `gh api repos/<owner>/<repo>/pulls/<番号>` を引くこと。** 安定版リリースを待つ理由はない。

> **【2026-12-26 巡回の手順上の発見】CLI フラグの一次情報は `reference/commands.md` にはない**: `--web-search` の裏取りで `learn.chatgpt.com/docs/reference/commands.md` を引いたところ **`--search` すら1件も当たらなかった**。同ページは TUI のコマンド検索・タスク検索を扱うページで、**CLI フラグ表を一切持たない**。グローバルフラグ表の一次は **`codex-manual.md`（「Global flags」節）と `developer-commands.md`（「Global flags」節）**、`codex exec` 固有のオプションは `developer-commands.md` の `codex exec` 節（ただし本文は `<ConfigTable client:load options={execOptions} />` の **JSX 参照なので `.md` には展開されない**）。**【2026-12-28 巡回で補足。この穴の回避路が見つかった】`developer-commands.md` で JSX 参照になっている表は、`codex-manual.md` には展開済み Markdown テーブルとして載っている。** `codex-manual.md` は全ページを連結した大判（5万行超）で、`grep -n '^| `--'` を当てればコマンド別のオプション表が素直に取れる。**「JSX 参照なので取れない」と打ち切らず、`codex-manual.md` 側を引くこと。** 今回この回避路で `codex exec` の 25 行の表を照合し、**未収載だった `--ignore-rules` / `--thread-source` を発見**した。**2026-12-24 の反省「使い捨ての `grep` が偽の 0 を返す」の 2 例目**で、原因は綴りではなく**ページの役割の思い込み**だった。0 件を見たらまず**そのページが本当にその情報を持つ種類のページか**を疑うこと。

### 2.3.1 機能成熟度ラベル（2026-12-26 巡回で新規収載）

`developer-commands.md` のコマンド一覧の **Maturity 列**、および公式本文の各所に付く成熟度ラベルは、`feature-maturity.md` が定義する5段階である。**ハーネスでどの機能に寄りかかってよいかの公式な目安**になる。

| ラベル | 意味 | 公式ガイダンス |
|:--|:--|:--|
| **Under development** | 使える状態にない | 使うな |
| **Experimental** | 不安定。OpenAI が削除・変更しうる | 自己責任 |
| **Beta** | 広範なテストに足る。大部分は完成しているが、フィードバック次第で一部が変わる | 評価・パイロットには可。小さな変更を見込むこと |
| **Stable** | 完全サポート・文書化済み。挙動と設定が時間を通じて一貫する | 本番で安全。削除は通常、非推奨プロセスを経る |
| **Deprecated** | 互換性のため残っているが非推奨。将来のリリースで削除されうる | 新規利用を避け、移行を計画せよ |

> **docs/philosophy.md の「実験的機能は積極利用」との関係**: この方針は **Experimental / Beta を試すこと**を指すのであって、**Under development を踏むこと**ではない。また **Experimental に依存したハーネスは「削除されても壊れない」構成にしておく**のが前提で、本リポジトリが `specs/` に版数注記を書き、巡回で反転を検出し続けているのはそのためである。**`--strict-config`（§2.3）は、依存していた Experimental キーが消えたことを起動時に検出する手段として、この方針と対になる。**

### 2.4 CI/CD での推奨パターン

```bash
# JSON 出力 + 最終メッセージのファイル保存
codex exec --json --output-last-message result.md "ユニットテストを生成して"

# エフェメラル実行（セッション残さない）
codex exec --ephemeral -a never -s workspace-write "lint を修正して"
```

> 公式ドキュメント: [CLI Reference](https://developers.openai.com/codex/cli/reference)

---

## 3. セッション管理

Codex CLI はトランスクリプトをローカルに保存し、セッションの再開・分岐が可能。

### 3.1 resume（セッション再開）

中断したセッションのコンテキストを保持したまま再開する。

```bash
# 対話モードでセッション一覧から選択
codex resume

# 最後のセッションを即座に再開
codex resume --last

# 特定のセッション ID を指定して再開
codex resume <SESSION_ID>

# 全ディレクトリのセッションを表示（デフォルトは CWD スコープ）
codex resume --all
```

**0.134.0**: セッションピッカーで rollout-backed なローカル会話履歴の全文検索（case-insensitive content match + 結果プレビュー）が利用可能。

#### exec からの resume

```bash
# 非対話モードで前回のセッションを続行
codex exec resume --last "前回の続きで、エラーハンドリングも追加して"
codex exec resume <SESSION_ID> --image screenshot.png "この画面の問題を修正して"
```

### 3.2 fork（セッション分岐）

元のトランスクリプトを保持したまま、新しいスレッドに分岐する。

```bash
# 対話モードでセッション一覧から選択して分岐
codex fork

# 最後のセッションを分岐
codex fork --last

# 特定のセッション ID から分岐
codex fork <SESSION_ID>
```

TUI 内では `/fork` スラッシュコマンドで現在の会話からも分岐可能。

#### exec からの fork（0.148.0+）

非対話モードでもセッションを分岐できる。CI で同じ前提から複数の派生タスクを走らせる用途に使う:

```bash
codex exec fork --last "この方針とは別に、パフォーマンス最適化案も出して"
codex exec fork <SESSION_ID> "同じコンテキストでテストだけ書いて"
```

#### アーカイブ / 復元（0.148.0+）

TUI の resume ピッカー上からセッションのアーカイブと復元ができる（CLI 等価は `codex archive` / `codex unarchive`、0.136.0+）。アーカイブ済みセッションは復元するまで resume / fork の対象から外れる。

#### 起動中のプロンプト下書き（0.148.0+）

TUI の初期化完了を待たずにプロンプトを入力でき、起動中も resume / fork の進捗が表示される。

### 3.3 new（新規セッション）

```bash
# TUI 内で新しい会話を開始（セッションは維持）
/new
```

### 3.4 セッション保存の制御

```toml
# ~/.codex/config.toml
[history]
persistence = "none"       # セッション保存を無効化
max_bytes = 1048576        # 最大サイズ（超過時は自動コンパクション）
```

`--ephemeral` フラグを使うとセッションファイルを一切残さずに実行可能。

---

## 4. その他のサブコマンド

| コマンド | 説明 |
|----------|------|
| `codex login` | ブラウザ OAuth または API キーで認証（`--device-auth` でデバイスコードフロー、`--with-api-key` で stdin から読み込み） |
| `codex logout` | 認証情報をクリア |
| `codex login status` | 認証状態を確認（成功時 exit code 0） |
| `codex features list` | 機能フラグ一覧と状態を表示 |
| `codex features enable/disable <feature>` | 機能フラグの永続的な有効化/無効化 |
| `codex mcp list/add/get/remove` | MCP サーバー管理（詳細は [mcp.md](./mcp.md) 参照） |
| `codex sandbox -- <COMMAND>` | サンドボックス内でコマンドを実行 |
| `codex completion <shell>` | シェル補完スクリプトの生成（bash / zsh / fish / power-shell / elvish） |
| `codex app` | デスクトップアプリを起動（macOS のみ） |
| `codex mcp-server` | Codex 自体を MCP サーバーとして起動（他エージェントからの利用向け）。**0.149.1 (2026-08-24) で非推奨** → `codex app-server` を使う。Claude Code から使う場合は公式プラグイン [codex-plugin-cc](https://github.com/openai/codex-plugin-cc) |
| `codex app-server` | プロダクト組み込み向けの JSON-RPC 2.0 サーバー。`--listen stdio://`（既定）/ `ws://` / `unix://`。`thread/*`・`turn/*`・`model/list`・`command/exec`・`fs/*` などを提供し、認証・履歴・承認・ストリーミングイベントを扱える。`codex mcp-server` の後継。`--listen off` も指定可。リモート TUI 接続（`codex app-server --listen ws://` ＋ `codex --remote wss://... --remote-auth-token-env CODEX_REMOTE_TOKEN`）、WebSocket 認証（`--ws-auth capability-token\|signed-bearer-token`、`--ws-token-file` / `--ws-token-sha256` / `--ws-shared-secret-file` / `--ws-issuer` 等、`/readyz`・`/healthz` プローブ、過負荷時 JSON-RPC `-32001`）、`--code-mode-host`（リモート Code Mode ホストの gRPC エンドポイント共有）に対応（2026-11-09 巡回で反映） |
| ~~`codex cloud`~~ | **0.175.0 で削除**（2026-12-13 巡回で反映）。非対話の Cloud 実行は `codex exec --cloud` へ移行すること |
| ~~`codex apply <TASK_ID>`~~ | **0.175.0 で削除**（2026-12-13 巡回で反映）。`codex exec --cloud` へ移行すること |
| `codex execpolicy check` | ポリシー評価（プレビュー機能） |
| `codex update` | CLI 自身を最新版にアップグレード（0.128.0+） |
| `codex doctor` | runtime / auth / terminal / network / config / ローカル状態を横断する診断（0.131.0+）。0.135.0 で環境・Git・ターミナル・app-server・thread inventory のリッチ診断を追加。0.149.0 でエンドポイント保護・ネットワーク/プロキシ障害・デスクトップアプリ状態・アップデート接続性・Windows サンドボックスの診断を追加 |
| `codex remote-control` | リモート制御可能な app-server を起動（0.130.0+）。0.131.0 で daemon ライフサイクル管理・ランタイム enable/disable API・registry-backed 環境を追加 |
| `codex agents` | タスクの検索・開始・オープン・リネーム・停止を行う対話的エージェントダッシュボード（0.149.0+）。ショートカットは設定可能。TUI の agents overview からも到達できる。0.156.0 でステータスによるタスクフィルタと worktree セッション作成に対応（worktree サポート自体も 0.156.0 でデフォルト有効化） |
| `codex queue` | 既存のローカル / リモートセッションへメッセージを送り込む（0.149.0+）。アイドルセッションを確実に起こす。セッション名が重複する場合は最新のものを優先 |
| `codex plugin marketplace ...` | プラグインマーケットプレース操作 CLI（0.131.0+）。share / share checkout / version 対応。0.147.0 でポータブル Agent Plugins のインストールと local / personal / workspace / remote カタログ横断検索に対応 |

> 公式ドキュメント: [CLI Reference](https://developers.openai.com/codex/cli/reference) / [CLI Features](https://developers.openai.com/codex/cli/features)
