# -*- coding: utf-8 -*-
"""참고 갤러리 '단계로 보기' 점검 페이지: python3 build/make_gsteps_review.py → docs/gsteps_review.html
편마다 모든 갤러리 그림의 다섯 장 줄을 기준·얼굴 수와 함께 늘어놓는다. 기준을 바꾸면 그 자리에서 다시 그리고,
'바꾼 기준 복사'로 {편: {키: 기준}} JSON을 얻는다 → build/gsteps_override.json에 넣고 다시 빌드하면 사이트에 반영된다.
사이트 메뉴에는 연결하지 않는다(검색 제외)."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import site_builder as SB
from site_builder import E

ASP = [n for n, _ in SB.GASPECT]
TITLE = {"g": "생성편", "c": "분류편"}
secs, nav, total, cnt = [], [], 0, {}
for ij in sorted(glob.glob(os.path.join(ROOT, "docs", "image_requests", "*", "items.json"))):
    slug = os.path.basename(os.path.dirname(ij))
    if slug[:1] not in TITLE or not slug[1:].isdigit():
        continue
    SB.IMG["ep"] = slug
    items = [x for x in json.load(open(ij, encoding="utf-8")) if x.get("use") in ("참고 갤러리", "갤러리 다시 그리기")
             and os.path.exists(os.path.join(ROOT, "assets", "img", slug, x["key"] + ".webp"))]
    if not items:
        continue
    lab = SB.GSTEP_LEAD.get(slug, ("닮음 점수", ""))[0]
    name = f'{TITLE[slug[0]]} {slug[1:]}'
    nav.append(f'<a href="#{slug}">{E(name)} ({len(items)})</a>')
    rows = []
    for x in items:
        a = SB.gaspect(x); fc = SB.GFACES.get(slug, {}).get(x["key"], [])
        cnt[a] = cnt.get(a, 0) + 1; total += 1
        auto = "고정" if SB.GOVERRIDE.get(slug, {}).get(x["key"]) else "자동"
        opts = "".join(f'<option{" selected" if n == a else ""}>{n}</option>' for n in ASP)
        rows.append(f'<figure class="pic" data-aspect="{a}" data-seed="{E(x["key"])}" data-slug="{slug}" data-key="{E(x["key"])}" data-orig="{a}" data-faces="{E(json.dumps(fc, separators=(",", ":")))}">'
                    f'<img src="../assets/img/{slug}/{E(x["key"])}.webp" alt="{E(x["alt"])}" loading="lazy">'
                    f'<figcaption><code>{slug}/{E(x["key"])}</code> · {E(SB.gcat(x))} · 얼굴 {len(fc)}개 · 기준({auto}) <select class="asp">{opts}</select><br>{E(x["alt"])}</figcaption></figure>')
    secs.append(f'<h2 id="{slug}">{E(name)} <small>{len(items)}장</small></h2><div class="gal gsteps" data-score="{E(lab)}">' + "".join(rows) + "</div>")

summary = " · ".join(f"{n} {cnt.get(n, 0)}" for n in ASP)
html = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>참고 갤러리 단계로 보기 — 점검 페이지</title><link rel="stylesheet" href="../assets/site.css">
<style>.ckbar{{position:sticky;top:0;z-index:6;background:#fff;border-bottom:1px solid var(--line);padding:8px 0;font-size:14px}}.ckbar a{{margin-right:10px}}
figure.changed{{outline:3px solid var(--orange);outline-offset:4px;border-radius:8px}}select.asp{{font:inherit;font-size:13px}}#out{{width:100%;height:90px;font-size:12px}}</style></head><body>
<main class="wrap"><h1>참고 갤러리 단계로 보기 — 점검 페이지</h1>
<p>모든 갤러리 그림 {total}장의 다섯 장 줄입니다. 기준 분포: {summary}. 기준이 어색한 그림은 오른쪽 아래 상자에서 다른 기준을 고르면 그 자리에서 다시 그립니다. 다 고른 뒤 <b>바꾼 기준 복사</b>를 눌러 나온 내용을 보내 주시면 사이트에 고정합니다.</p>
<p class="small">얼굴 자리는 애니풍 얼굴 찾기(lbpcascade_animeface), 못 찾으면 실사 얼굴 찾기로 미리 찾은 것입니다. '얼굴 0개'인 그림은 몸 전체의 윤곽으로 어림합니다.</p>
<div class="ckbar">{" ".join(nav)} <button type="button" id="cp">바꾼 기준 복사 (<span id="n">0</span>)</button></div>
<textarea id="out" readonly placeholder="바꾼 기준이 여기에 JSON으로 모입니다"></textarea>
{"".join(secs)}
</main>
<script src="../assets/js/gal_steps.js"></script>
<script>
var ch = {{}};
function dump() {{ var o = {{}}, n = 0; Object.keys(ch).forEach(function (k) {{ var p = k.split("/"); (o[p[0]] = o[p[0]] || {{}})[p[1]] = ch[k]; n++; }}); document.getElementById("out").value = JSON.stringify(o, null, 1); document.getElementById("n").textContent = n; }}
document.querySelectorAll("select.asp").forEach(function (s) {{
  s.addEventListener("change", function () {{
    var f = s.closest("figure"), k = f.dataset.slug + "/" + f.dataset.key; f.dataset.aspect = s.value;
    if (s.value === f.dataset.orig) delete ch[k]; else ch[k] = s.value;
    f.classList.toggle("changed", s.value !== f.dataset.orig); window.galSteps.rebuild(f); dump();
  }});
}});
document.getElementById("cp").addEventListener("click", function () {{ var t = document.getElementById("out"); t.select(); try {{ navigator.clipboard.writeText(t.value); }} catch (e) {{ document.execCommand("copy"); }} }});
</script></body></html>"""
open(os.path.join(ROOT, "docs", "gsteps_review.html"), "w", encoding="utf-8").write(html)
print("점검 페이지:", total, "장", summary)
