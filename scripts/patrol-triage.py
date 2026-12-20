#!/usr/bin/env python3
"""巡回 Phase 1 の補助: 索引 URL と url-metadata.json を突合する。

patrol-docs スキルの散文手順を実行可能にしたもの。スキルに bash
スニペットを書き写す方式は、2026-12-20 巡回で記録された `excluded`
パターンが `https://` 省略かつブレース展開 `{a,b}` 形式で、スキルに
載っていた素の `fnmatch` では1件も当たらないという事故を起こした
（248 件の未追跡が 248 件のまま素通りした）。正規化はここに置く。

  python3 scripts/patrol-triage.py untracked <index_urls.txt>
  python3 scripts/patrol-triage.py targets
  python3 scripts/patrol-triage.py selftest
"""
import fnmatch
import json
import re
import sys

META = ".patrol-cache/url-metadata.json"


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
    print("selftest:", "PASS" if bad == 0 else f"FAIL ({bad} 件が除外されていない)")
    return bad


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "targets"
    if cmd == "selftest":
        sys.exit(1 if selftest() else 0)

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
