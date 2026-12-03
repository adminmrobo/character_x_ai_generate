#!/usr/bin/env python3
"""외국어판 언어 고르기(<!-- i18n:switcher --> 덩어리)를 빌드 뒤 한국어 페이지에 다시 덧붙인다.

  python3 tools/reapply_i18n.py --snapshot   지금 커밋된 페이지에서 덩어리를 i18n/switchers/에 저장(처음 한 번, 또는 번역을 새로 한 뒤)
  python3 tools/reapply_i18n.py              저장해 둔 덩어리를 다시 덧붙임(build.py 끝에서 부름)
"""
import glob, os, re, subprocess, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SW = os.path.join(REPO, "i18n", "switchers")
PAT = re.compile(r"<!-- i18n:switcher -->.*?<!-- /i18n:switcher -->", re.S)
HREF = re.compile(r'<link rel="alternate" hreflang="ko".*?hreflang="x-default" href="[^"]*">')
LANGPAGE = re.compile(r"\.(en|ja|ru|uz|vi|zh)\.html$")


def pages():
    for p in glob.glob(os.path.join(REPO, "**", "*.html"), recursive=True):
        rel = os.path.relpath(p, REPO).replace(os.sep, "/")
        if rel.startswith((".git/", "i18n/", "kg/", "docs/")) or LANGPAGE.search(rel):
            continue
        yield rel


if "--snapshot" in sys.argv:
    n = 0
    for rel in pages():
        r = subprocess.run(["git", "-C", REPO, "show", "HEAD:" + rel], capture_output=True, text=True)
        m = PAT.search(r.stdout or ""); hl = HREF.search(r.stdout or "")
        if m:
            out = os.path.join(SW, rel + ".sw")
            os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, "w", encoding="utf-8").write(m.group(0)); n += 1
        if hl:
            open(os.path.join(SW, rel + ".hl"), "w", encoding="utf-8").write(hl.group(0))
    print("저장한 언어 고르기:", n)
else:
    n = 0
    for f in glob.glob(os.path.join(SW, "**", "*.sw"), recursive=True):
        rel = os.path.relpath(f, SW)[:-3]
        page = os.path.join(REPO, rel)
        if not os.path.exists(page):
            continue
        t = open(page, encoding="utf-8").read(); blk = open(f, encoding="utf-8").read()
        if PAT.search(t):
            t = PAT.sub(lambda m: blk, t, count=1)
        else:
            t = t.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + blk, 1)
        hf = f[:-3] + ".hl"
        if os.path.exists(hf) and 'hreflang="ko"' not in t:
            t = t.replace("</head>", open(hf, encoding="utf-8").read() + "</head>", 1)
        open(page, "w", encoding="utf-8").write(t); n += 1
    print("다시 덧붙인 언어 고르기:", n)
