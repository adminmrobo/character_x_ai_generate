# -*- coding: utf-8 -*-
"""참고 갤러리 '단계로 보기'용 얼굴 자리: python3 build/make_gsteps_faces.py [lbpcascade_animeface.xml 경로]
- 애니풍 얼굴: lbpcascade_animeface(분류편 0 '그림으로 보는 예'와 같은 방법)
- 못 찾으면 실사풍 얼굴: OpenCV 기본 정면 얼굴 찾기(haarcascade_frontalface_default.xml, 같은 폴더에 둔다)
- 결과: build/gsteps_faces.json {편: {키: [[x, y, w, h], ...]}} — 그림 크기에 대한 비율(0~1), 큰 얼굴부터 최대 8개
site_builder.gal_grouped가 읽어 figure의 data-faces로 넣고, assets/js/gal_steps.js가 표정·포즈·제스처 선을 이 자리에 맞춘다."""
import os, sys, json, glob
import numpy as np, cv2
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XML = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/models/lbpcascade_animeface.xml"
anime = cv2.CascadeClassifier(XML)
PHOTO = os.path.join(os.path.dirname(XML), "haarcascade_frontalface_default.xml")   # opencv/opencv 저장소 data/haarcascades
photo = cv2.CascadeClassifier(PHOTO)
assert not anime.empty() and not photo.empty(), "얼굴 찾기 파일을 찾지 못함: " + XML


def nms(rs):
    out = []
    for r in sorted(rs, key=lambda r: -r[2] * r[3]):
        x, y, w, h = r
        if all(max(0, min(x + w, a + c) - max(x, a)) * max(0, min(y + h, b + d) - max(y, b)) < .3 * min(w * h, c * d) for a, b, c, d in out):
            out.append(r)
    return out


def faces(path):
    im = Image.open(path).convert("RGB"); W, H = im.size
    g = cv2.equalizeHist(cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY))
    m = max(24, int(min(W, H) * .05))
    fs = list(anime.detectMultiScale(g, 1.08, 4, minSize=(m, m)))
    src = "anime"
    if not len(fs):
        fs = list(photo.detectMultiScale(g, 1.1, 6, minSize=(m, m))); src = "photo"
    fs = nms([tuple(int(v) for v in r) for r in fs])[:8]
    return [[round(x / W, 4), round(y / H, 4), round(w / W, 4), round(h / H, 4)] for x, y, w, h in fs], (src if fs else "none")


out, stat = {}, {}
for ij in sorted(glob.glob(os.path.join(ROOT, "docs", "image_requests", "*", "items.json"))):
    slug = os.path.basename(os.path.dirname(ij))
    items = json.load(open(ij, encoding="utf-8"))
    for it in items:
        if it.get("use") not in ("참고 갤러리", "갤러리 다시 그리기"):
            continue
        p = os.path.join(ROOT, "assets", "img", slug, it["key"] + ".webp")
        if not os.path.exists(p):
            continue
        f, s = faces(p)
        out.setdefault(slug, {})[it["key"]] = f
        stat.setdefault(slug, {}).setdefault(s, 0); stat[slug][s] += 1
json.dump(out, open(os.path.join(ROOT, "build", "gsteps_faces.json"), "w"), ensure_ascii=False, separators=(",", ":"))
for k, v in stat.items():
    print(k, v)
