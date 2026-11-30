# -*- coding: utf-8 -*-
"""받은 그림 넣기: python3 build/import_images.py <받은 폴더> <편>  (예: /tmp/snap/분류편1 c1)
- 페이지에 쓸 크기로 줄여 assets/img/<편>/<키>.webp로 저장(가로 그림 최대 1200, 세로·정사각 최대 긴 변 1000, 표지 1600)
- build/results_<편>.py의 HOLD(보류) 그림은 넣지 않고 docs/image_requests/<편>/hold/에만 남기지 않는다(원본은 받은 폴더에 그대로)
- 받은 목록을 docs/image_requests/<편>/received.csv에 적는다"""
import os, sys, csv, json, importlib
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, ep = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(ROOT, "build"))
R = importlib.import_module(f"results_{ep}")
items = json.load(open(os.path.join(ROOT, "docs", "image_requests", ep, "items.json"), encoding="utf-8"))
out = os.path.join(ROOT, "assets", "img", ep); os.makedirs(out, exist_ok=True)
rows = []
for it in items:
    k = it["key"]; f = os.path.join(src, k + ".webp")
    if not os.path.exists(f):
        rows.append([k, "아직", ""]); continue
    if k in R.HOLD:
        rows.append([k, "보류", R.HOLD[k]])
        if os.path.exists(os.path.join(out, k + ".webp")):
            os.remove(os.path.join(out, k + ".webp"))
        continue
    im = Image.open(f).convert("RGB"); w, h = im.size
    lim = 1600 if k.startswith("cover") else (1200 if w > h * 1.2 else 1000)
    im.thumbnail((lim, lim) if w <= h * 1.2 else (lim, lim))
    im.save(os.path.join(out, k + ".webp"), "WEBP", quality=82, method=6)
    rows.append([k, "받음", f"{w}×{h}"])
with open(os.path.join(ROOT, "docs", "image_requests", ep, "received.csv"), "w", newline="", encoding="utf-8-sig") as fo:
    w = csv.writer(fo); w.writerow(["키", "상태", "메모"]); w.writerows(rows)
from collections import Counter
print(Counter(r[1] for r in rows))
