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
        if not line.startswith("|") or not CLAIM_RE.search(line):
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
NEGATION_RE = re.compile(r"対応なし|相当なし|機能なし|なし|不可|存在しない")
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


def negated_ident(line, corpus):
    """「相手側になし」と言っている行のうち、corpus に反証がある識別子を返す。

    照合は **バッククォートごと**の完全な字面で行う。probes() の剥がした形
    （`/copy` → `copy`）で部分一致させた最初の実装は、`codex` / `command` /
    `sandbox` / `memory` のような一般語がどこにでも当たって 24 件中 10 件
    以上が偽陽性になった。偽陽性だらけの一覧は読まれなくなる。
    """
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 2 or not NEGATION_RE.search(cells[1]):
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

    print("selftest:", "PASS" if bad == 0 else f"FAIL ({bad} 件)")
    return bad


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "targets"
    if cmd == "selftest":
        sys.exit(1 if selftest() else 0)
    if cmd == "selfcheck":
        selfcheck()
        return
    if cmd == "claims":
        claims(sys.argv[2:])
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
