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
  python3 scripts/patrol-triage.py recent <YYYY-MM-DD>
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


def recent(date):
    """前回の巡回で収載した事実を、次の回に読み直すための一覧。

    使い方: 巡回の Phase 1 で、前回の巡回日を渡して実行する。挙がった行は
    「今回取得した `.md` 本文でまだ正しいか」を diff で確認する対象である。
    とくに「反転した」「訂正した」と書いた行は、再反転していないかを見る。

      python3 scripts/patrol-triage.py recent 2026-12-22
    """
    rows = recent_rows(date)
    files = {f for f, _, _ in rows}
    print(f"{date} 巡回で収載した行: {len(rows)} 件 / {len(files)} ファイル")
    if not rows:
        print("  → 0 件。日付の書式かマーカーの付け方を疑うこと"
              "（収載時は『YYYY-MM-DD 巡回で収載』と書く）。")
    for f, ln, line in rows:
        print(f"  {f}:{ln}  {line[:200]}")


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

    print("selftest:", "PASS" if bad == 0 else f"FAIL ({bad} 件)")
    return bad


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "targets"
    if cmd == "selftest":
        sys.exit(1 if selftest() else 0)
    if cmd == "claims":
        claims(sys.argv[2:])
        return
    if cmd == "recent":
        if len(sys.argv) < 3:
            sys.exit("usage: patrol-triage.py recent <YYYY-MM-DD>")
        recent(sys.argv[2])
        return

    meta = json.load(open(META))
    urls = meta["urls"]

    if cmd == "untracked":
        pats = patterns(meta)
        idx = [l.strip() for l in open(sys.argv[2]) if l.strip()]
        tracked = set(urls)
        untracked = [u for u in idx if u not in tracked]
        new = [u for u in untracked if not excluded_reason(u, pats)]
        print(f"索引 {len(idx)} / 追跡 {len(tracked)} / 未追跡 {len(untracked)} "
              f"/ excluded 差引後 {len(new)}")
        for u in new:
            print("  NEW", u)
    else:
        changed = [u for u, m in urls.items() if m.get("status") == "changed"]
        unrec = [u for u, m in urls.items() if not m.get("reconciled", False)]
        tgt = sorted(set(changed) | set(unrec))
        print(f"changed {len(changed)} / 未突合 {len(unrec)} / Phase2 対象 {len(tgt)}")
        for u in tgt:
            print(u)


if __name__ == "__main__":
    main()
