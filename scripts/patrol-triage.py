#!/usr/bin/env python3
"""巡回 Phase 1 の補助: 索引 URL と url-metadata.json を突合する。

patrol-docs スキルの散文手順を実行可能にしたもの。スキルに bash
スニペットを書き写す方式は、2026-12-20 巡回で記録された `excluded`
パターンが `https://` 省略かつブレース展開 `{a,b}` 形式で、スキルに
載っていた素の `fnmatch` では1件も当たらないという事故を起こした
（248 件の未追跡が 248 件のまま素通りした）。正規化はここに置く。

  python3 scripts/patrol-triage.py untracked <index_urls.txt>
  python3 scripts/patrol-triage.py targets
  python3 scripts/patrol-triage.py claims [keyword ...]
  python3 scripts/patrol-triage.py recent <YYYY-MM-DD> [本文ディレクトリ]
  python3 scripts/patrol-triage.py selfcheck
  python3 scripts/patrol-triage.py values
  python3 scripts/patrol-triage.py selftest
"""
import fnmatch
import glob
import io
import json
import os
import re
import sys

META = ".patrol-cache/url-metadata.json"

# mapping/ の「未検証の断定」を拾うパターン。2026-12-20 に「対応なし|固有」で
# 導入し、2026-12-21 に断定形（変更不可 / のみ / できない / 固定）へ拡張した。
CLAIM_RE = re.compile(
    r"対応なし|相当なし|機能なし|設定なし|概念なし|固有|変更不可"
    r"|のみサポート|のみ対応|できない|固定|不可")

# 2026-12-29 巡回で追加。上の CLAIM_RE は複合形（対応なし / 設定なし …）しか
# 見ないため、**表セルが裸の「なし」1語**という最も圧縮された断定を取りこぼして
# いた。実害: `| **ネットワーク制御** | なし | network_access = true/false |` が
# 2ファイル中1ファイルしか挙がらず、**Claude 側に sandbox.network.* が9キー
# あるのに「なし」と書いた誤り**が残った（selfcheck 側の NEGATION_RE には最初
# から裸の「なし」が入っており、2つの判定器が食い違っていた）。
# 散文中の「代替なし」等を拾わないよう、**セル全体が「なし」であること**を要求する。
BARE_NONE_CELL_RE = re.compile(r"\|\s*\**\s*なし\s*\**\s*(?=\|)")


def is_claim_line(line):
    """表の行が『未検証の断定』かを判定する。"""
    return bool(CLAIM_RE.search(line) or BARE_NONE_CELL_RE.search(line))


def expand_braces(p):
    """'a/{x,y}.md' -> ['a/x.md', 'a/y.md']"""
    out = [p]
    while True:
        nxt, hit = [], False
        for s in out:
            m = re.search(r"\{([^{}]*)\}", s)
            if not m:
                nxt.append(s)
                continue
            hit = True
            for alt in m.group(1).split(","):
                nxt.append(s[: m.start()] + alt + s[m.end():])
        out = nxt
        if not hit:
            return out


def strip_scheme(u):
    return re.sub(r"^https?://", "", u).rstrip("/")


def patterns(meta):
    pats = []
    for g in meta.get("excluded", {}).get("groups", []):
        for p in expand_braces(g["pattern"]):
            pats.append((strip_scheme(p), g["reason"]))
    return pats


def excluded_reason(url, pats):
    u = strip_scheme(url)
    for p, reason in pats:
        # 末尾 '*' なしのパターンは (a) .md の有無を問わず
        # (b) 配下サブツリーも対象として一致させる。索引はしばしば
        # 親ページ名だけを列挙するため（例: docs/dots に対し docs/dots/channels.md）
        if (fnmatch.fnmatch(u, p)
                or fnmatch.fnmatch(u, p + ".md")
                or fnmatch.fnmatch(u, p + "/*")):
            return reason
    return None


def claim_rows(path):
    """mapping/ の表から (主題, 行番号, 行) を返す。主題 = 表の第1セル。"""
    out = []
    for i, line in enumerate(io.open(path, encoding="utf-8"), 1):
        if not line.startswith("|") or not is_claim_line(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        subject = re.sub(r"[`*\[\]]|\(.*?\)", "", cells[0]).strip()
        if not subject or set(subject) <= set("-: "):
            continue
        out.append((subject, i, line.rstrip()))
    return out


def claim_hits(keywords):
    """keywords のいずれかを含む断定行を mapping/ 全ファイルから集める。"""
    kw = [k.lower() for k in keywords]
    hits = []
    for f in sorted(glob.glob("mapping/*.md")):
        for subject, ln, line in claim_rows(f):
            hay = line.lower()
            if not kw or any(k in hay for k in kw):
                hits.append((f, ln, subject, line))
    return hits


def claims(keywords):
    """ある主題についての「断定」を mapping/ 横断で並べる。

    2026-12-22 巡回の反省: 2026-12-20 に「Claude に Web 検索なし」を
    shared-concepts.md で訂正したが、codex-to-claude.md の同じ主張が
    取り残され、2回の巡回を素通りした。**訂正は1ファイルで閉じない。**
    主題の表記は3ファイルで揺れる（`[features] web_search = true` /
    `Web 検索` / `Web検索`）ので、主題の完全一致ではなく行全体の
    キーワード検索で突き合わせる。

    使い方: ある主張を訂正する前後に、必ずその主題の語で実行する。
      python3 scripts/patrol-triage.py claims web_search 検索
    """
    hits = claim_hits(keywords)
    files = {f for f, _, _, _ in hits}
    total = len(claim_hits([]))
    print(f"mapping/ の断定行 {total} 件中、キーワード {list(keywords) or '（全件）'} "
          f"に一致 {len(hits)} 件 / {len(files)} ファイル")
    if keywords and len(files) > 1:
        print("  → 複数ファイルに同じ主題の断定がある。1ファイルだけ直して閉じないこと。")
    for f, ln, subject, line in hits:
        print(f"  {f}:{ln}  {line[:200]}")


# 「<日付> 巡回」マーカーの付いた specs / mapping の行を拾う。
# 2026-12-23 巡回の反省: 前回・前々回に収載した事実のうち2件が 1〜2 日で
# 反転していた（一発スケジュールタスクの前倒し幅の拡大が翌日に撤回 /
# v2.1.353 の SubagentStop 変更が v2.1.354 で Reverted）。新機能を追うのと
# 同じ重みで「自分が先週書いた行が今も正しいか」を見る必要があるが、
# 散文の TODO では機能しないことが過去4回で実証済みなので、
# 「その日に収載した行」を機械的に列挙できるようにする。
RECENT_RE_TMPL = r"{date}\s*巡回"
# changelog.md は各回の要約で、行が巨大かつ再検証の単位ではないため除く。
RECENT_SKIP = ("changelog.md",)


def recent_rows(date):
    """その日付のマーカーを持つ (ファイル, 行番号, 行) を返す。"""
    pat = re.compile(RECENT_RE_TMPL.format(date=re.escape(date)))
    out = []
    for f in sorted(glob.glob("specs/*/*.md") + glob.glob("mapping/*.md")):
        if f.endswith(RECENT_SKIP):
            continue
        for i, line in enumerate(io.open(f, encoding="utf-8"), 1):
            if pat.search(line):
                out.append((f, i, line.rstrip()))
    return out


MD_CACHE = ".patrol-cache/md"

# 行から「公式本文に出るはずの識別子」を拾う。設定キー・環境変数・ツール名・
# スラッシュコマンド・CLI フラグなど、原文に英字でそのまま現れるものだけを使う。
# 日本語の要約は原文に出ないので照合キーにしない。
# 先頭の `/`（スラッシュコマンド）と `--`（CLI フラグ）も識別子として拾う。
# 2026-12-24: 当初 `^[A-Za-z]` で始まる語だけにしたため `/big-bets` が
# 1件も抽出されず、selftest がその場で MISS を出した（= 回帰ケースを
# 実際の失敗で固定しておくと、自分の新しいバグをその回のうちに捕まえられる）。
PROBE_RE = re.compile(r"`(--?|/)?([A-Za-z][A-Za-z0-9_.:/-]{3,})[^`]*`")
# 版数・URL・日付など、本文にあっても事実の裏取りにならないものは除く。
PROBE_SKIP = re.compile(r"^(v?\d|https?:|20\d\d-)")


def probes(line):
    """照合に使える識別子を行から抽出する（重複排除、順序保持）。"""
    out = []
    for _pfx, body in PROBE_RE.findall(line):
        if PROBE_SKIP.match(body) or body in out:
            continue
        out.append(body)
    return out


def _md_corpus(root=None):
    """本文を1本の文字列として返す（照合用）。

    既定は `.patrol-cache/md/`（＝前回巡回時点の本文）だが、**撤回の判定に
    使えるのは今回取得した本文のほうである**。巡回中は作業ディレクトリの
    `pages/` を渡すこと（2026-12-25 巡回で追加。前回値で照合すると
    「前回も今回も載っている」しか言えず、撤回を 1 件も検出できない）。

      python3 scripts/patrol-triage.py recent 2026-12-24 <W>/pages
    """
    buf = []
    for f in sorted(glob.glob(os.path.join(root or MD_CACHE, "*"))):
        try:
            buf.append(io.open(f, encoding="utf-8", errors="replace").read())
        except OSError:
            pass
    return "\n".join(buf)


def recent(date, corpus_root=None):
    """前回の巡回で収載した事実を、次の回に読み直すための照合。

    2026-12-24 巡回の反省: この確認を、ファイル名と検索文字列をその場で
    手打ちした `grep -c` 15 本でやったところ、**2本が偽の 0 を返した**
    （原因は事実の撤回ではなく自分のファイル名の推測ミス）。0 件一致が
    「撤回された」と「探す場所を間違えた」の区別を付けられないという、
    このスクリプトが3度直してきたのと同じ失敗モードである。
    `recent` 自体はスクリプトに置いたのに、**その出力を使う側の作業を
    散文のままにしていた**ため、使い捨てのコマンドに検算が無かった。

    そこで列挙だけでなく **`.patrol-cache/md/` 全体への照合**まで行う。
    行から設定キー・環境変数・ツール名などの識別子を抽出し、本文に1つも
    見つからない行だけを「要調査」として出す。ファイル名を人間が推測する
    余地をなくすのが目的。

      python3 scripts/patrol-triage.py recent 2026-12-23
    """
    rows = recent_rows(date)
    files = {f for f, _, _ in rows}
    print(f"{date} 巡回で収載した行: {len(rows)} 件 / {len(files)} ファイル")
    if not rows:
        print("  → 0 件。日付の書式かマーカーの付け方を疑うこと"
              "（収載時は『YYYY-MM-DD 巡回で収載』と書く）。")
        return
    corpus = _md_corpus(corpus_root)
    print(f"  照合に使う本文: {corpus_root or MD_CACHE}"
          f"{'' if corpus_root else '（＝前回時点。巡回中は今回取得した pages/ を渡すこと）'}")
    if not corpus:
        print(f"  → {corpus_root or MD_CACHE} が空。先に本文を取得・保存すること"
              "（照合なしで列挙だけ出す）。")
    suspect, checked, nokey = [], 0, 0
    for f, ln, line in rows:
        ps = probes(line)
        if not corpus:
            mark = "    "
        elif not ps:
            mark = "KEY?"   # 照合キーを抽出できなかった = 人手で確認
            nokey += 1
        elif any(p in corpus for p in ps):
            mark = "OK  "
            checked += 1
        else:
            mark = "GONE"   # 識別子が本文から1つも見つからない = 要調査
            suspect.append((f, ln, ps))
        print(f"  {mark} {f}:{ln}  {line[:170]}")
    if corpus:
        print(f"\n照合: 本文に識別子あり {checked} / 要調査 {len(suspect)} / "
              f"キー抽出不可 {nokey}")
        for f, ln, ps in suspect:
            print(f"  GONE {f}:{ln}  探した識別子: {', '.join(ps[:6])}")
        if suspect:
            print("  → 撤回を疑う前に、まず識別子の綴りと本文キャッシュの"
                  "鮮度を疑うこと（偽の 0 を 2026-12-24 に実際に出した）。")


# mapping/ の「相手側には無い」という断定を、**自リポジトリの specs/ だけで**
# 反証できないか機械的に調べる（2026-12-25 巡回で追加）。
#
# 2026-12-20 に「Web 検索は Claude 側になし」という誤りを見つけたとき、
# 反証は `specs/claude/tools.md` に3箇所あった＝**外部取得は一切不要だった**。
# それを「まず specs/ 内で裏が取れないかを先に見る」という散文の手順に
# したが、2026-12-25 に同じ原因の誤りが **4 件**見つかった
# （`/copy` / `/statusline` / プラグイン / `$ARGUMENTS`）。うち `/copy` と
# `/statusline` は specs/claude/ に反証が書いてあり、**散文の手順では
# 5 回の巡回を素通りした**。判定をコードに移す。
#
# 方向: codex-to-claude.md の「Claude に〜なし」は specs/claude/ を、
# claude-to-codex.md の「対応なし」は specs/codex/ を反証の探し先にする。
BACKTICK_RE = re.compile(r"`([^`]+)`")
# 否定の語彙は claims 側（CLAIM_RE / BARE_NONE_CELL_RE）と**共有する**。
# 2026-12-29 巡回は「selfcheck 側には最初から裸の「なし」が入っていた」と
# 記録したが、**それは誤りだった**: 実際の正規表現は `なし\x08`（`\b` の
# つもりで書かれた**リテラルのバックスペース**）で、**裸の「なし」セルは
# 一度も一致したことがなかった**（2026-12-25 の導入時から 2027-01-01 まで）。
# バックスペースは grep / sed の表示に現れないため目視では発見できず、
# `cell_negates()` を合成行で試す回帰ケースを置いて初めて露見した。
# **2つの判定器が食い違っていたのではなく、両方が同じ盲点を持っていた。**
NEGATION_COMPOUND_RE = re.compile(
    r"対応なし|相当なし|機能なし|設定なし|概念なし|不可|存在しない")
# セル全体が「なし」、または「（相手）にはなし」で終わる形。
# 散文中の「制限なしで使える」のような肯定文を拾わないため、
# **セルの末尾に来ていること**を要求する。
NEGATION_BARE_RE = re.compile(r"(?:^|[はに、\s])\**なし\**\s*(?:→.*)?$")


def cell_negates(cell):
    """そのセルが「相手側には無い」と言っているか。"""
    c = cell.strip()
    if NEGATION_COMPOUND_RE.search(c):
        return True
    # 装飾を剥がしてから末尾判定する（**なし** / なし → **Codex 固有** 等）。
    return bool(NEGATION_BARE_RE.search(re.sub(r"\*\*[^*]*固有\**", "", c).strip()))


NEGATION_RE = NEGATION_COMPOUND_RE  # 後方互換（直接参照している箇所のため）
OPPOSITE_SPECS = {
    "mapping/codex-to-claude.md": "specs/claude",
    "mapping/claude-to-codex.md": "specs/codex",
}


def _specs_corpus(d):
    buf = []
    for f in sorted(glob.glob(os.path.join(d, "*.md"))):
        # changelog は過去版の羅列で、現行機能の裏取りにはならない。
        if f.endswith("changelog.md"):
            continue
        buf.append(io.open(f, encoding="utf-8", errors="replace").read())
    return "\n".join(buf)


def selfcheck_rows():
    """(ファイル, 行番号, 識別子, 反証が載っている specs) を返す。"""
    corpora = {d: _specs_corpus(d) for d in set(OPPOSITE_SPECS.values())}
    out = []
    for f, specs_dir in OPPOSITE_SPECS.items():
        if not os.path.exists(f):
            continue
        for _subject, ln, line in claim_rows(f):
            ident = negated_ident(line, corpora[specs_dir])
            if ident:
                out.append((f, ln, ident, specs_dir))
    return out


def is_negation_row(line):
    """「相手側になし」と否定している表の行か。"""
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return len(cells) >= 2 and cell_negates(cells[1])


def subject_idents(line):
    """主題セルから照合に使える識別子を返す（negated_ident と同じ判定）。"""
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if not cells:
        return []
    return [i for i in BACKTICK_RE.findall(cells[0])
            if not PROBE_SKIP.match(i) and len(i) >= 4]


def row_unchecked_kind(line, opposite_corpus, same_corpus):
    """否定行が selfcheck の照合で**検査されないまま落ちる**理由を返す。

    None    = 照合できている（反対側 specs に識別子があり SUSPECT に挙がる）か、
              そもそも否定行でない
    "KEY?"      = 主題セルに照合キーが無い（日本語の概念語だけ等）
    "SAME-SIDE?" = 主題セルの識別子が**自分側**のキーで、反対側 specs に
              照合キーが存在しない。否定しているのは相手側の能力なのに、
              照合キーが主題セルに無いので**原理的に当たらない**
    """
    if not is_negation_row(line):
        return None
    idents = subject_idents(line)
    if not idents:
        return "KEY?"
    if any("`" + i + "`" in opposite_corpus for i in idents):
        return None            # negated_ident が SUSPECT として拾う
    if any(i in same_corpus for i in idents):
        return "SAME-SIDE?"
    return None                # どちらにも無い = 当面は静観（偽陽性を増やさない）


def selfcheck_unchecked_rows():
    """照合されないまま落ちる否定行を (ファイル, 行番号, 種別, 行) で返す。"""
    opposite = {d: _specs_corpus(d) for d in set(OPPOSITE_SPECS.values())}
    same = {"mapping/codex-to-claude.md": _specs_corpus("specs/codex"),
            "mapping/claude-to-codex.md": _specs_corpus("specs/claude")}
    out = []
    for f, specs_dir in OPPOSITE_SPECS.items():
        if not os.path.exists(f):
            continue
        for _subject, ln, line in claim_rows(f):
            kind = row_unchecked_kind(line, opposite[specs_dir], same[f])
            if kind:
                out.append((f, ln, kind, line))
    return out


def selfcheck_keyless_rows():
    """否定しているのに主題セルから照合キーを取れない行を返す。

    2026-12-29 巡回が「次回の宿題」として残し、2027-01-01 巡回で実際に誤りを
    産んだ盲点。**主題セルの識別子が A 側のキー（または日本語の概念語）で、
    否定しているのは B 側の能力**だと、「主題セルの識別子を反対側 specs に
    照合する」という selfcheck の設計では照合キーがそもそも存在しない。
    そういう行を negated_ident は None を返して**黙って素通りさせていた**。

    実際に素通りした例（2027-01-01 巡回で訂正）:
      - `| シェル環境ポリシー | Claude にはなし → **Codex 固有** | ... |`
        → 実際は Claude に `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` と
          `sandbox.credentials.envVars` があり、specs/claude に収載済みだった
      - `| `[features] smart_approvals = false` | **対応なし** |
         Claude にガーディアンレビュアー概念なし |`
        → 主題セルの識別子は Codex 側のキーなので specs/claude には無くて当然。
          実際は Claude の Auto Mode 分類器が相当機能で、同じ mapping の
          claude-to-codex.md:91 が「分類器のポリシーは Anthropic 側」と
          *自分で認めていた*（mapping 2ファイル間の自己矛盾）

    0 件一致を「対象が無かった」と見分けられないまま素通りさせないために、
    **件数を必ず出して人手確認に回す**。recent() の `KEY?` と同じ方針。
    """
    out = []
    for f in OPPOSITE_SPECS:
        if not os.path.exists(f):
            continue
        for _subject, ln, line in claim_rows(f):
            if is_negation_row(line) and not subject_idents(line):
                out.append((f, ln, line))
    return out


def negated_ident(line, corpus):
    """「相手側になし」と言っている行のうち、corpus に反証がある識別子を返す。

    照合は **バッククォートごと**の完全な字面で行う。probes() の剥がした形
    （`/copy` → `copy`）で部分一致させた最初の実装は、`codex` / `command` /
    `sandbox` / `memory` のような一般語がどこにでも当たって 24 件中 10 件
    以上が偽陽性になった。偽陽性だらけの一覧は読まれなくなる。
    """
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 2 or not cell_negates(cells[1]):
        return None
    # 主題セル（第1セル）の識別子だけを使う。備考欄の語は
    # 「代替: ...」の提案なので反証の対象ではない。
    for ident in BACKTICK_RE.findall(cells[0]):
        if PROBE_SKIP.match(ident) or len(ident) < 4:
            continue
        if "`" + ident + "`" in corpus:
            return ident
    return None


def selfcheck():
    rows = selfcheck_rows()
    print(f"mapping/ の「相手側になし」断定のうち、specs/ 内に反証がある疑い: "
          f"{len(rows)} 件")
    if not rows:
        print("  → 0 件。NEGATION_RE と probes() の抽出が効いているか "
              "selftest で確かめること（0 件は『無い』と『拾えていない』を"
              "区別しない）。")
    for f, ln, ident, d in rows:
        print(f"  SUSPECT {f}:{ln}  識別子 `{ident}` は {d}/ に記載あり")
    print("  → 各件、specs/ 側の記述を読んで本当に存在するかを確かめること"
          "（同名の別概念や、廃止済み機能の記録というケースがある）。")
    print("  既知の偽陽性（2026-12-25 時点で調査済み。再調査不要）: "
          "`AGENTS.override.md`（specs の記述はどちらも「相手側は読まない」と"
          "明言する注記）/ `/sandbox`・`Notification`（specs 内の対比表で"
          "相手プラットフォーム側の列に現れただけ）/ `allowed-tools`"
          "（specs の記述が「存在しない」と書いている）。"
          "**この判定は『字面が specs にある』までしか見ず、"
          "肯定か否定かを読まない**。")

    unchecked = selfcheck_unchecked_rows()
    print()
    print(f"照合されないまま落ちる否定行: {len(unchecked)} 件"
          "（**機械では判定不能。人手で反対側 specs を読むこと**）")
    if not unchecked:
        print("  → 0 件。cell_negates() / subject_idents() が効いているか "
              "selftest で確かめること。")
    for f, ln, kind, line in unchecked:
        print(f"  {kind:11s} {f}:{ln}  {line.strip()[:140]}")
    print("  → 主題セルが日本語の概念語か、A 側のキーだけを持つ行。"
          "**selfcheck の照合は原理的に当たらない**ので、"
          "`claims <主題の語>` を回したうえで反対側 specs を直接読む。"
          "（2026-12-29 巡回が宿題として残し、2027-01-01 巡回で"
          "実際に誤り2件を産んだ盲点）")



# ---------------------------------------------------------------------------
# values: 廃止・非推奨と注記された「設定値」が、推奨文脈に残っていないか
#
# 2026-12-28 巡回の反省。`approval_policy = "untrusted"` が廃止された事実は
# specs/codex/configuration.md の allowed_approval_policies の行に注記として
# すでに書かれていたのに、**推奨として書いている9箇所**（specs の推奨表、
# mapping の変換表、docs のプロファイル設計、そして自分の .codex/config.toml）
# に反映されていなかった。公式は「廃止された設定はクライアントの起動自体を
# 妨げうる」と警告しており、実際に本リポジトリ自身のハーネスが壊れていた。
#
# claims / selfcheck はどちらも「相手側になし」「〜不可」という**否定・断定の
# 形**を検査する機構で、`untrusted` は**肯定形の推奨**だったため、既存のどの
# 検査にも一度も当たらなかった。値の廃止はキーの廃止と違って字面が死なない
# ——キーは残り、値だけが無効になるので、キー名での照合では見つからない。
# ---------------------------------------------------------------------------

# 「この値はもう使うな」と specs 側が言っている行を拾う。
DEPRECATED_RE = re.compile(r"廃止|非推奨|サポートされなくなった|指定不可|使えなくなった")

# 値が推奨・設定として書かれている文脈。ここに廃止値があれば赤信号。
# 「廃止」等の語を同じ行に含む行は、注記そのものなので除外する。
RECOMMEND_GLOB = [
    "specs/**/*.md", "mapping/**/*.md", "docs/**/*.md",
    "templates/**/*", ".codex/*.toml", ".claude/*.json",
]


# 値だけを見ると `true` / `false` / `env` のような一般語を拾って全件 HIT に
# なる（最初の実装がこれで、68 件中 68 件＝100% が HIT になった。比率が 100%
# に振り切れたら自分の判定コードを読むという 2026-12-21 巡回の規則どおり、
# データではなく抽出を疑って書き直した）。**値は単独では意味を持たない。**
# 判定は必ず「どのキーの、どの値か」という組で行う。
PAIR_RE = re.compile(
    r'`?([a-z][a-z0-9_.]{3,})`?\s*=\s*[`"\']([a-z][a-z0-9_-]{2,})[`"\']')


def key_value_pairs(line):
    """行から (キー, 値) の組を抜く。`approval_policy = "untrusted"` の形。"""
    return {(m.group(1).split(".")[-1], m.group(2))
            for m in PAIR_RE.finditer(line)}


# 注記の行は、廃止された組と**その移行先**を同じ行に並べることが多い。
# 2026-12-28 巡回の実例:
#   「`on-request` ＋ `trust_level = "untrusted"` …（従来の
#     `approval_policy = "untrusted"` は廃止済み）」
# 素朴に「廃止を含む行の全ペア」を候補にすると、**移行先のほうを廃止値として
# 登録してしまい、自分が今日書いた正しい記述を HIT として挙げる**（実際に
# 2件そうなった）。廃止マーカーが**その組の直後**に来るものだけを採る。
NOTE_WINDOW = 48


def deprecated_pairs_in(line):
    """この行が「廃止」と名指ししている組だけを返す。"""
    out = set()
    for m in PAIR_RE.finditer(line):
        tail = line[m.end():m.end() + NOTE_WINDOW]
        if DEPRECATED_RE.search(tail):
            out.add((m.group(1).split(".")[-1], m.group(2)))
    return out


def deprecated_pairs():
    """specs/ の注記から「廃止された (キー, 値)」の候補を集める。

    注記側は「組が明示されていて、かつ廃止マーカーがその組の直後にある行」に
    限る。取りこぼしは許容する代わりに、偽陽性を出さない側に倒す（値だけを
    バッククォートで書いた注記は拾えない。収載時はキーと値を組で書くこと）。
    """
    found = {}
    for f in sorted(glob.glob("specs/**/*.md", recursive=True)):
        if f.endswith("changelog.md"):
            continue
        for i, line in enumerate(
                io.open(f, encoding="utf-8", errors="replace"), 1):
            if not DEPRECATED_RE.search(line):
                continue
            for pair in deprecated_pairs_in(line):
                found.setdefault(pair, []).append((f, i))
    return found


def pair_hits(pairs):
    """廃止された組が「注記でない行」に現れる箇所を返す。"""
    out, seen = [], set()
    for pat in RECOMMEND_GLOB:
        for f in sorted(glob.glob(pat, recursive=True)):
            if not os.path.isfile(f) or f in seen:
                continue
            seen.add(f)
            if f.endswith("changelog.md") or "update-history" in f:
                continue
            for i, line in enumerate(
                    io.open(f, encoding="utf-8", errors="replace"), 1):
                if DEPRECATED_RE.search(line) or "巡回で" in line:
                    continue          # 注記・訂正記録そのもの
                for pair in key_value_pairs(line) & pairs:
                    out.append((f, i, pair, line.rstrip()))
    return out


def values():
    cand = deprecated_pairs()
    hits = pair_hits(set(cand))
    print(f"specs/ が「廃止・非推奨」と注記している (キー, 値) の組: {len(cand)} 件")
    for (k, v), where in sorted(cand.items()):
        print(f"  候補  {k} = \"{v}\"  （{where[0][0]}:{where[0][1]}）")
    if not hits:
        print("\n  推奨文脈・設定ファイルへの残存: 0 件")
        print("  → 候補が 0 件に近いときは PAIR_RE を先に疑うこと"
              "（注記が値だけをバッククォートで書いていると組が取れない）。")
        return []
    print(f"\n  廃止された組が注記でない行に残っている箇所: {len(hits)} 件")
    for f, i, (k, v), line in hits:
        w = "、".join(f"{a}:{b}" for a, b in cand[(k, v)][:2])
        print(f"  HIT  {f}:{i}  {k} = \"{v}\"  （廃止の注記: {w}）")
        print(f"       {line[:150]}")
    print("  → **とくに .toml / .json は実際に動く設定なので最優先で直す**。")
    return hits


def _values_regression():
    """判定関数の回帰ケース。live なデータではなく合成行で固定する。

    2026-12-25 巡回で確立: 直したら壊れる回帰ケースは回帰ケースではない。
    実際に起きた失敗（approval_policy = "untrusted" が .codex/config.toml に
    残っていた）を合成行で再現する。
    """
    KEY = ("approval_policy", "untrusted")
    cases = [
        # (行, その行が「廃止の注記」か, 組として検出されるべきか)
        ('approval_policy = "untrusted"', False, True),
        ('| `strict` | — | `approval_policy = "untrusted"` | 読み取りのみ |', False, True),
        ('codex --ask-for-approval untrusted "タスク"', False, False),
        ('approval_policy = "on-request"', False, False),
        ('`approval_policy = "untrusted"` は**廃止**された', True, True),
    ]
    bad = 0
    for line, is_note, want in cases:
        note = bool(DEPRECATED_RE.search(line))
        if note != is_note:
            bad += 1
        if (KEY in key_value_pairs(line)) != want:
            bad += 1
    # 一般語で全件 HIT になった初版の退行を防ぐ: true/false は組にならない
    if key_value_pairs('| `respectGitignore` | 尊重（デフォルト: `true`） |'):
        bad += 1
    # 2026-12-28 に実際に出た偽陽性: 注記行が移行先を同じ行に並べているとき、
    # 移行先（trust_level = "untrusted"）を廃止値として登録してはならない。
    note = ('| 自動化 | `on-request` ＋ `[projects."<p>"] trust_level = "untrusted"` '
            '| `workspace-write` | 訂正: 従来の `approval_policy = "untrusted"` は廃止 |')
    got = deprecated_pairs_in(note)
    if got != {("approval_policy", "untrusted")}:
        bad += 1
    return bad, len(cases) + 2


def selftest():
    """パターン書式が実際に機能するかを検算する。0 件一致は書式ミスを疑う。"""
    meta = json.load(open(META))
    pats = patterns(meta)
    samples = [
        "https://code.claude.com/docs/en/self-hosted-agent-proxy-deploy.md",
        "https://code.claude.com/docs/en/amazon-bedrock.md",
        "https://code.claude.com/docs/en/desktop-ssh.md",
        "https://learn.chatgpt.com/docs/enterprise/teams.md",
        "https://learn.chatgpt.com/docs/security/cli/ci/github.md",
        "https://learn.chatgpt.com/docs/dots/channels.md",
    ]
    print(f"展開後パターン {len(pats)} 件")
    bad = 0
    for s in samples:
        r = excluded_reason(s, pats)
        print(("  OK   " if r else "  MISS "), s)
        bad += r is None
    # claims(): 複数 mapping ファイルにまたがる主張が1件も拾えないなら
    # 抽出が壊れている（2026-12-22 巡回で追加）。
    rows = len(claim_hits([]))
    # 2026-12-20 に1ファイルだけ訂正して2回素通りした実例を固定する。
    # 「検索」で複数ファイルの断定が挙がらないなら抽出が壊れている。
    probe = claim_hits(["web_search", "検索"])
    probe_files = {f for f, _, _, _ in probe}
    ok = rows >= 20 and len(probe_files) >= 2
    print(f"claims: 断定行 {rows} 件 / 回帰ケース「検索」の一致 "
          f"{len(probe)} 件 / {len(probe_files)} ファイル "
          f"-> {'OK' if ok else 'MISS（抽出が壊れている）'}")
    bad += 0 if ok else 1

    # claims(): 裸の「なし」セルを断定として拾えるか（2026-12-29 巡回で追加）。
    # 実際の失敗で固定する: `| **ネットワーク制御** | なし | ... |` が拾えず、
    # Claude 側に sandbox.network.* が9キーあるのに「なし」と書いた誤りが残った。
    # データではなく判定関数を合成行で試す（2026-12-25 に確立した方針）。
    none_cases = [
        ("| **ネットワーク制御** | なし | `network_access = true/false` |", True),
        ("| **上書きファイル** | なし | `AGENTS.override.md` |", True),
        ("| **X** | **なし** | Y |", True),
        ("| `/foo` | **対応なし** | 代替なし |", True),   # 従来形も拾い続けること
        ("| **モデル** | `opus` | `gpt-5.6` |", False),   # 断定でない行
        ("| **メモ** | 制限なしで使える | — |", False),   # 散文中の「なし」は拾わない
    ]
    nbad = 0
    for line, want in none_cases:
        got = is_claim_line(line)
        if got != want:
            nbad += 1
            print(f"  MISS 裸なしセル判定: want={want} got={got}  {line}")
    print(f"claims（裸の「なし」セル）: 回帰ケース {len(none_cases)} 件 "
          f"-> {'OK' if nbad == 0 else 'MISS'}")
    bad += nbad

    # recent(): 前回収載した事実を読み直せるか（2026-12-23 巡回で追加）。
    # 2026-12-22 に収載した事実のうち2件が 1〜2 日で反転していた実例を固定。
    # 0 件一致は「その日の収載が無かった」と区別がつかず黙って素通りするので、
    # 実在する日付で複数ファイルから挙がることを毎回確かめる。
    probe_date = "2026-12-22"
    rrows = recent_rows(probe_date)
    rfiles = {f for f, _, _ in rrows}
    rok = len(rrows) >= 5 and len(rfiles) >= 2
    print(f"recent: {probe_date} の収載行 {len(rrows)} 件 / {len(rfiles)} ファイル "
          f"-> {'OK' if rok else 'MISS（マーカー抽出が壊れている）'}")
    bad += 0 if rok else 1

    # probes(): recent の照合キー抽出（2026-12-24 巡回で追加）。
    # 2026-12-24 に手書き grep が偽の 0 を 2 本返した実例を回帰ケースに固定する。
    # 探す場所を間違えた 2 件（/big-bets と PR Steward の未レビューマージ）は、
    # いずれも行の中に英字の識別子を持っていた = 自動抽出できたはずだった。
    pcases = [
        ("| `/big-bets [area or idea]` | **v2.1.354 で追加**", "big-bets"),
        ("「Skip reviews of Steward's own pushes」は `pr-steward-setup` 参照",
         "pr-steward-setup"),
        ("| `sandbox.filesystem.ask` | **v2.1.354 で新規追加**", "sandbox.filesystem.ask"),
    ]
    pok = all(want in probes(line) for line, want in pcases)
    # 版数・URL・日付は照合キーにしない（本文にあっても裏取りにならない）。
    pskip = not probes("`v2.1.354` と `2026-12-24` と `https://example.com/a`")
    print(f"probes: 回帰ケース {len(pcases)} 件の識別子抽出 "
          f"-> {'OK' if pok else 'MISS（抽出が壊れている）'} / "
          f"版数・URL・日付の除外 -> {'OK' if pskip else 'MISS'}")
    bad += 0 if (pok and pskip) else 1

    # selfcheck(): mapping の断定を specs/ だけで反証できるか
    # （2026-12-25 巡回で追加）。`/copy` と `/statusline` は specs/claude/ に
    # 反証が書いてあったのに散文の手順では 5 回素通りした実例なので、
    # この2件が挙がることを毎回確かめる。
    # selfcheck の回帰ケースは **合成行**で固定する。最初は「live な
    # mapping/ に `/copy` 行が残っていれば挙がること」で書いたが、
    # **その行を訂正した瞬間に MISS になった** — 直したら壊れる回帰ケースは
    # 回帰ケースではない。データではなく判定関数を試すこと。
    sc_cases = [
        # (行, 反証コーパス, 期待する識別子)
        ("| `/copy` | **対応なし** | 代替: `/export` でテキスト出力 |",
         "| `/copy` | コードブロックのピッカー |", "/copy"),
        ("| `/statusline` | **対応なし** | Claude に動的ステータスライン設定なし |",
         "| `/statusline` | ステータスラインの設定 |", "/statusline"),
        # 反証が無ければ挙げない（偽陽性を出さない）
        ("| `/nonexistent-cmd` | **対応なし** | 代替なし |",
         "まったく無関係な本文", None),
        # 否定していない行は対象外
        ("| `/copy` | **`/copy`（同名）** | 直接対応 |",
         "| `/copy` | コードブロックのピッカー |", None),
    ]
    sok = all(negated_ident(l, c) == w for l, c, w in sc_cases)
    sc = selfcheck_rows()
    print(f"selfcheck: 判定関数の回帰ケース {len(sc_cases)} 件 "
          f"-> {'OK' if sok else 'MISS（抽出が壊れている）'} / "
          f"現在の疑い {len(sc)} 件")
    bad += 0 if sok else 1

    # selfcheck(): 主題セルから照合キーを取れない否定行を KEY? として
    # 必ず表に出せるか（2027-01-01 巡回で追加）。
    # **この回に実際に素通りした2件の形**で固定する。どちらも「否定している
    # のに主題セルに反対側のキーが無い」ため、negated_ident は None を返して
    # 黙って落としていた。合成行で判定関数を直接試す。
    kl_cases = [
        # (行, KEY? として挙がるべきか)
        # 主題セルが日本語の概念語だけ（シェル環境ポリシーの実例）
        ("| シェル環境ポリシー | Claude にはなし → **Codex 固有** | "
         "`[shell_environment_policy]` で環境変数フィルタリング |", "KEY?"),
        # 主題セルの識別子が A 側のキーしか持たない（smart_approvals の実例）
        ("| `[features] smart_approvals = false` | **対応なし** | "
         "Claude にガーディアンレビュアー概念なし |", "SAME-SIDE?"),
        # 主題セルに反対側へ照合できる識別子がある行は KEY? ではない
        # （従来どおり negated_ident の側で扱う）
        ("| `/copy` | **対応なし** | 代替: `/export` |", None),
        # 否定していない行は対象外
        ("| シェル環境ポリシー | **あり**（同等機能） | 直接対応 |", None),
    ]
    klbad = 0
    # (行, 反対側コーパス, 自分側コーパス, 期待する種別)
    OPP = "| `/copy` | ピッカー |"
    SAME = "`[features] smart_approvals = false` を設定する"
    for line, want in [(l, exp) for l, exp in kl_cases]:
        got = row_unchecked_kind(line, OPP, SAME)
        if got != want:
            klbad += 1
            print(f"  MISS 未照合判定: want={want} got={got}  {line[:90]}")
    kl = selfcheck_unchecked_rows()
    print(f"selfcheck（未照合の否定行）: 回帰ケース {len(kl_cases)} 件 "
          f"-> {'OK' if klbad == 0 else 'MISS'} / 現在 {len(kl)} 件")
    bad += klbad

    # cell_negates(): 否定語彙が claims 側と揃っているか（2027-01-01 巡回で追加）。
    # **裸の「なし」セルが一度も一致していなかった**実例を固定する。原因は
    # `なし\b` のつもりで混入したリテラルのバックスペース `\x08` で、
    # grep / sed の表示には現れなかった。
    assert "\x08" not in NEGATION_COMPOUND_RE.pattern
    neg_cases = [
        ("Claude にはなし → **Codex 固有**", True),   # 実際に素通りした形
        ("**対応なし**", True),
        ("なし", True),
        ("**なし**", True),
        ("制限なしで使える", False),                   # 散文の肯定文は拾わない
        ("サポート", False),
    ]
    nbad2 = sum(1 for c, w in neg_cases if cell_negates(c) != w)
    for c, w in neg_cases:
        if cell_negates(c) != w:
            print(f"  MISS cell_negates: want={w} got={cell_negates(c)}  {c!r}")
    print(f"cell_negates（否定語彙の共有）: 回帰ケース {len(neg_cases)} 件 "
          f"-> {'OK' if nbad2 == 0 else 'MISS'}")
    bad += nbad2

    # values(): 値の廃止はキー名での照合に引っかからない（2026-12-28 巡回）。
    vbad, vtot = _values_regression()
    vcand = len(deprecated_pairs())
    vok = vbad == 0 and vcand > 0
    print(f"values: 判定関数の回帰ケース {vtot} 件 -> "
          f"{'OK' if vbad == 0 else f'MISS（{vbad} 件）'} / "
          f"廃止注記の (キー, 値) 候補 {vcand} 件"
          f"{'' if vcand else ' ←候補 0 件は PAIR_RE が壊れている'}")
    bad += 0 if vok else 1

    nok, ncases = _noise_regression()
    print(f"noise: 判定関数の回帰ケース {ncases} 件 -> {'OK' if nok else 'MISS あり'}")
    bad += 0 if nok else 1

    pok, pcases = _promises_regression()
    print(f"promises: 判定関数の回帰ケース {pcases} 件 -> {'OK' if pok else 'MISS あり'}")
    bad += 0 if pok else 1

    print("selftest:", "PASS" if bad == 0 else f"FAIL ({bad} 件)")
    return bad


# --- noise: 「実質的な変更」と「整形ノイズ」を分ける -----------------------
# 2026-12-29 巡回は 93 件の changed の大半が公式サイト全体のアンカーリンク正規化
# （リンク先に `#cli-flags` のような節フラグメントが付いただけ）で、実質は 50 件だった。
# そのとき「落とし方をスクリプトに置く」と記録したが実装されず、2026-12-30 の Phase 0 で
# 未実装が発覚した。ここに置く。使い捨てのワンライナーで書かないこと。

# ](...#frag) / ](...#frag "title") のフラグメントだけを落とす
_LINK_FRAG_RE = re.compile(r'(\]\([^()\s]*?)#[A-Za-z0-9._-]+(?=[)\s])')
# 画像 CDN のビルドハッシュ（2026-12-30 巡回で追加。この回のノイズは前回と形が違った）
_CDN_HASH_RE = re.compile(r'(mintcdn\.com/[a-z0-9-]+/)[A-Za-z0-9_-]{8,}(/)')
_CDN_QS_RE = re.compile(r'([?&](?:n|s|v)=)[A-Za-z0-9_-]{8,}')


def normalize_cosmetic(text):
    """整形ノイズだけを落とした正規形を返す。実質的な語は一切触らない。

    注意: ノイズの「形」は回ごとに変わる。2026-12-29 はリンクのアンカー
    フラグメント、2026-12-30 は画像 CDN のビルドハッシュだった。
    前回の形に合わせた正規化は、今回の形を1件も落とさない。
    新しい形を見つけたらここに足し、回帰ケースも同時に足すこと。
    """
    text = _LINK_FRAG_RE.sub(r'\1', text)
    text = _CDN_HASH_RE.sub(r'\1<HASH>\2', text)
    text = _CDN_QS_RE.sub(r'\1<HASH>', text)
    return text


# --- HTML / API を返すホスト（2026-12-31 巡回で追加） ---------------------
# これらは毎回ビルド ID・トークン・カウンタ等でバイトが動くため、ハッシュの差分は
# 実変更の根拠にならない（スキル Phase 1-4 の「HTML を返すページ」の規則）。
# ただし *自動でノイズ扱いにしてはならない*: api.github.com/.../releases は
# 新リリースという実変更もここに現れる。別バケットに分けて「本文で判定せよ」と
# 言わせるだけにする。
#
# 2026-12-31 巡回の経緯: この回は changed 19 件が「全件 REAL」と出て、
# 規則どおり自分のコードを疑った。コードは正しく、19 件すべてがこのホスト群
# だった——つまり `noise` は 2 回の巡回を通じて *HTML ホストの churn という
# ノイズの形を一度も知らなかった*。「ノイズ 0 件」の警告も、
# 分母が churn だけの回には意味がない。
_HTML_CHURN = (
    'github.com/', 'api.github.com/', 'skills.sh', 'agentskills.io',
    'claude.com/plugins', 'developers.openai.com/',
    'learn.chatgpt.com/docs/changelog',
)


def _is_html_churn(u):
    return any(h in u for h in _HTML_CHURN) and not u.endswith('.md')


def noise(pages_root, urls=None, cache_root=None):
    """changed と判定された URL を、実質変更 / ノイズのみ / HTML churn に分類する。"""
    cache_root = cache_root or MD_CACHE
    if urls is None:
        urls = sorted(json.load(open(META))["urls"])
    real, noise_only, nocache, churn = [], [], [], []
    for u in urls:
        f = re.sub(r'/', '_', u.replace('https://', ''))
        new_p = os.path.join(pages_root, f)
        old_p = os.path.join(cache_root, f)
        if not os.path.exists(old_p) or not os.path.exists(new_p):
            nocache.append(u)
            continue
        a = open(old_p, encoding='utf-8', errors='replace').read()
        b = open(new_p, encoding='utf-8', errors='replace').read()
        if a == b:
            continue
        if normalize_cosmetic(a) == normalize_cosmetic(b):
            noise_only.append(u)
        elif _is_html_churn(u):
            churn.append(u)
        else:
            real.append(u)
    print(f"実質変更 {len(real)} / 整形ノイズのみ {len(noise_only)} "
          f"/ HTML churn（本文で判定） {len(churn)} / 本文キャッシュなし {len(nocache)}")
    # ノイズ 0 件の警告は、.md ページが動いた回にだけ意味がある
    if not noise_only and (real or nocache):
        print("  ←ノイズ 0 件。正規化が効いていない可能性を疑うこと"
              "（2026-12-29 は 93 件中 43 件がノイズだった）")
    for u in real:
        print("  REAL  " + u)
    for u in churn:
        print("  HTML? " + u)
    for u in nocache:
        print("  NEW?  " + u)
    if churn:
        print("  → HTML? は毎回バイトが動くホスト。`.md` 版の本文か、"
              "API なら中身（リリースのタグ一覧等）を直接比べて判定すること。"
              "*自動でノイズ扱いにしていない*のは、新リリースもここに現れるため。")
    return real, noise_only, nocache, churn


def _noise_regression():
    """実際の失敗（アンカーリンク正規化）で固定した回帰ケース。"""
    cases = [
        # (old, new, ノイズのみか)
        ("See [flags](/docs/en/cli-reference) for more.",
         "See [flags](/docs/en/cli-reference#cli-flags) for more.", True),
        ("See [flags](/docs/en/cli-reference#a) for more.",
         "See [flags](/docs/en/cli-reference#b) for more.", True),
        # 実質的な変更はノイズに吸収されてはならない
        ("The default is `manual`.", "The default is `auto`.", False),
        ("See [flags](/docs/en/cli-reference) for more.",
         "See [flags](/docs/en/other-page#cli-flags) for more.", False),
        # リンクテキスト自体の見出し記法（# 始まりの行）は触らない
        ("# Heading\n", "# Heading changed\n", False),
        # 2026-12-30 巡回の実際のノイズ: 画像 CDN のビルドハッシュ
        ("![x](https://mintcdn.com/claude-code/H7YQo-xfDxC94ETh/images/a-light.png?fit=max&n=H7YQo-xfDxC94ETh&q=85&s=f27b570ff81c2a316bef487645b1331c)",
         "![x](https://mintcdn.com/claude-code/DEDiQLmRznKLGtmF/images/a-light.png?fit=max&n=DEDiQLmRznKLGtmF&q=85&s=ea474b1cca274314b24378a8565eeb43)",
         True),
        # 画像の差し替え（ファイル名が変わる）はノイズではない
        ("![x](https://mintcdn.com/claude-code/AAAAAAAAAAAAAAAA/images/a-light.png?n=AAAAAAAAAAAAAAAA)",
         "![x](https://mintcdn.com/claude-code/AAAAAAAAAAAAAAAA/images/b-light.png?n=AAAAAAAAAAAAAAAA)",
         False),
    ]
    bad = 0
    # 2026-12-31 巡回の実際の失敗で固定: HTML / API ホストの churn を
    # `noise` が一度も知らず、19 件を全件 REAL と報告していた。
    churn_cases = [
        ("https://api.github.com/repos/openai/codex/releases", True),
        ("https://github.com/anthropics/skills", True),
        ("https://skills.sh/", True),
        ("https://claude.com/plugins", True),
        ("https://learn.chatgpt.com/docs/changelog", True),
        ("https://developers.openai.com/codex/skills", True),
        # `.md` を返すページは churn 扱いしない（実変更の根拠になる）
        ("https://code.claude.com/docs/en/settings.md", False),
        ("https://learn.chatgpt.com/docs/permissions.md", False),
        # 同じホストでも .md 版は本文として扱う
        ("https://learn.chatgpt.com/docs/hooks.md", False),
    ]
    for u, want in churn_cases:
        if _is_html_churn(u) != want:
            bad += 1
            print(f"  MISS  noise/churn: {u} -> {_is_html_churn(u)}, 期待 {want}")
    for old, new, want in cases:
        got = normalize_cosmetic(old) == normalize_cosmetic(new)
        if got != want:
            bad += 1
            print(f"  MISS  noise: {old!r} vs {new!r} -> {got}, 期待 {want}")
    return bad == 0, len(cases) + len(churn_cases)



# --- promises: 「次回はそのページを当たる」と自分で書いた宿題の宛先が、
#     そもそも巡回対象に入っているかを検査する ------------------------------
# 2026-12-30 巡回の最大の反省。2026-12-26 に「`enterprise/managed-configuration.md`
# 側は未突合＝次回はそちらを当たること」と正しく書き残していたのに、そのページは
# `excluded` の `learn.chatgpt.com/docs/enterprise/*` に吸収されていて巡回対象に
# 入らず、3回据え置かれた。宿題の宛先が excluded なら、宿題は永久に消化されない。

# 本文中で名指しされるページ名（`enterprise/managed-configuration.md` 等）
_PAGE_RE = re.compile(r'`([a-z0-9][a-z0-9/_-]*\.md)`')
# 宿題であることを示す語
_PROMISE_RE = re.compile(r'次回|未突合|当たるこ|確認すること|要確認|そちらを')


def promises(index_path=None):
    meta = json.load(open(META))
    tracked = set(meta["urls"])
    tracked_tails = {u.rsplit('/docs/', 1)[-1] if '/docs/' in u else u.rsplit('/', 1)[-1]
                     for u in tracked}
    tracked_tails |= {t.split('/')[-1] for t in tracked_tails}
    pats = patterns(meta)
    index = set()
    if index_path and os.path.exists(index_path):
        index = {l.strip() for l in open(index_path) if l.strip()}

    rows = []
    for path in sorted(glob.glob("specs/**/*.md", recursive=True)
                       + glob.glob("mapping/*.md") + glob.glob("docs/**/*.md",
                                                               recursive=True)):
        for i, line in enumerate(io.open(path, encoding="utf-8"), 1):
            if not _PROMISE_RE.search(line):
                continue
            for page in set(_PAGE_RE.findall(line)):
                rows.append((path, i, page, line.strip()))

    if not rows:
        print("promises: 宿題の宛先が1件も抽出できなかった"
              " ←_PAGE_RE / _PROMISE_RE が壊れている可能性")
        return rows

    bad = []
    for path, i, page, line in rows:
        if page in tracked_tails or page.split('/')[-1] in tracked_tails:
            continue
        # 索引に存在するのに未追跡なら、excluded に吸収されていないか見る
        cand = [u for u in index if u.endswith('/' + page) or u.endswith(page)]
        reason = None
        for u in cand:
            r = excluded_reason(u, pats)
            if r:
                reason = r
                break
        bad.append((path, i, page, bool(cand), reason))

    print(f"promises: 宿題として名指しされたページ {len(rows)} 件 / "
          f"巡回対象に入っていない宛先 {len(bad)} 件")
    for path, i, page, in_index, reason in bad:
        tag = "EXCLUDED" if reason else ("UNTRACKED" if in_index else "NOT-IN-INDEX")
        print(f"  {tag:12} {page}  ({path}:{i})"
              + (f"\n      ← excluded: {reason}" if reason else ""))
    return bad


def _promises_regression():
    """実際の失敗（enterprise/managed-configuration.md）で固定した回帰ケース。"""
    cases = [
        ("`enterprise/managed-configuration.md` 側は未突合＝次回はそちらを当たること",
         ["enterprise/managed-configuration.md"]),
        ("本文は `config-file/config-reference.md` を参照（通常の参照。宿題ではない）", []),
        ("次回は `a/b.md` と `c.md` の両方を確認すること",
         ["a/b.md", "c.md"]),
    ]
    bad = 0
    for line, want in cases:
        got = sorted(_PAGE_RE.findall(line)) if _PROMISE_RE.search(line) else []
        if sorted(set(got)) != sorted(want):
            bad += 1
            print(f"  MISS  promises: {line!r} -> {got}, 期待 {want}")
    return bad == 0, len(cases)



def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "targets"
    if cmd == "selftest":
        sys.exit(1 if selftest() else 0)
    if cmd == "selfcheck":
        selfcheck()
        return
    if cmd == "values":
        values()
        return
    if cmd == "claims":
        claims(sys.argv[2:])
        return
    if cmd == "promises":
        promises(sys.argv[2] if len(sys.argv) > 2 else None)
        return
    if cmd == "noise":
        if len(sys.argv) < 3:
            sys.exit("usage: patrol-triage.py noise <pages-dir> [urls-file]")
        us = None
        if len(sys.argv) > 3:
            us = [l.strip() for l in open(sys.argv[3]) if l.strip()]
        noise(sys.argv[2], us)
        return
    if cmd == "recent":
        if len(sys.argv) < 3:
            sys.exit("usage: patrol-triage.py recent <YYYY-MM-DD>")
        recent(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
        return

    meta = json.load(open(META))
    urls = meta["urls"]

    if cmd == "untracked":
        pats = patterns(meta)
        idx = [l.strip() for l in open(sys.argv[2]) if l.strip()]
        tracked = set(urls)
        untracked = [u for u in idx if u not in tracked]
        new, absorbed = [], {}
        for u in untracked:
            uu = strip_scheme(u)
            hit = None
            for pat, _reason in pats:
                if (fnmatch.fnmatch(uu, pat)
                        or fnmatch.fnmatch(uu, pat + ".md")
                        or fnmatch.fnmatch(uu, pat + "/*")):
                    hit = pat
                    break
            if hit is None:
                new.append(u)
            else:
                absorbed.setdefault(hit, []).append(u)
        print(f"索引 {len(idx)} / 追跡 {len(tracked)} / 未追跡 {len(untracked)} "
              f"/ excluded 差引後 {len(new)}")
        for u in new:
            print("  NEW", u)
        # 2026-12-24 巡回の反省: 「excluded 差引後 0」という出力は、
        # 索引に増えた設計中核ページが既存の広いパターンに吸収された場合も
        # まったく同じ見た目になる。今回掘れたのは規則を覚えていたからで、
        # 判断を記憶に依存させないよう、内訳を常に出す。
        if absorbed:
            print(f"\nexcluded による吸収内訳（{len(absorbed)} パターン）"
                  " — 設計中核ページを飲み込んでいないか毎回見ること:")
            for pat, us in sorted(absorbed.items(),
                                  key=lambda kv: -len(kv[1])):
                print(f"  {len(us):4d}  {pat}")
                for u in us[:3]:
                    print(f"          {u}")
    else:
        changed = [u for u, m in urls.items() if m.get("status") == "changed"]
        unrec = [u for u, m in urls.items() if not m.get("reconciled", False)]
        tgt = sorted(set(changed) | set(unrec))
        print(f"changed {len(changed)} / 未突合 {len(unrec)} / Phase2 対象 {len(tgt)}")
        # 2026-12-24 巡回の反省: 数値ルールを「`reconciled: true` を立てた
        # 件数」で測っていたため、**29 件中 22 件は既に true** という空振りに
        # 気づかないまま「29 件突合した」と報告しかけた。ルールが守らせたい
        # のは赤字の解消なので、計測対象を未突合件数の前後差に変える。
        prev = meta.get("unreconciled_at_last_patrol")
        if prev is not None:
            d = prev - len(unrec)
            print(f"前回の未突合 {prev} → 今回 {len(unrec)}（正味 {d:+d} 件）")
            print("  → 巡回の終わりに unreconciled_at_last_patrol を"
                  "今回値へ更新すること。新規追加はこの正味の減り以内に収める。")
        else:
            print("  → unreconciled_at_last_patrol が未記録。"
                  f"今回値 {len(unrec)} を url-metadata.json に書いておくこと。")
        for u in tgt:
            print(u)


if __name__ == "__main__":
    main()
