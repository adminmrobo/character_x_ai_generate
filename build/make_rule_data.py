"""0편 규칙 엔진 자료: python3 build/make_rule_data.py → assets/js/rule_data.js (분류 0·생성 0 공용)
- 연구실 얼굴(시아·모아·하루) 537장의 머리 자리 평균색
- 처음 보는 화풍: 1편에서 받은 '다시 그리기'·'참고 갤러리' 그림에서 얼굴을 찾아 같은 방법으로 잰 것
- 시험 그림 18장(인물마다 6장, 고정 난수)"""
import os, sys, json, base64, csv, glob
import numpy as np, cv2
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "practice", "scripts"))
import face_engine as fe, rule_engine as R
X, names, lab = fe.load_faces(ROOT); lab = np.array(lab); I = X.reshape(-1, 40, 40, 3)
w = np.where(np.isin(lab, ["haru", "sia", "moa"]))[0]
F = np.array([R.measure(I[i]) for i in w])
base = I[w].mean(0)
rng = fe.LCG(11); test = []
for c in ("haru", "sia", "moa"):
    pool = [k for k, i in enumerate(w) if lab[i] == c]; pick = []
    while len(pick) < 6:
        k = pool[int(rng() * len(pool))]
        if k not in pick: pick.append(k)
    test += pick
# 처음 보는 화풍
casc = cv2.CascadeClassifier("/home/claude/models/lbpcascade_animeface.xml")
new = []; os.makedirs(os.path.join(ROOT, "assets", "faces_new"), exist_ok=True)
for ep, d, repo in (("c1", "/tmp/snap/분류편1", "character_x_ai_classify"), ("g1", "/tmp/snap/생성편1", "character_x_ai_generate")):
    items = json.load(open(f"/home/claude/{repo}/docs/image_requests/{ep}/items.json", encoding="utf-8"))
    for it in items:
        ch = [c for c in it.get("chars", []) if c in ("haru", "sia", "moa")]
        if it["use"] not in ("갤러리 다시 그리기", "참고 갤러리") or len(ch) != 1 or len(it.get("chars", [])) != 1:
            continue
        f = os.path.join(d, it["key"] + ".webp")
        if not os.path.exists(f): continue
        im = Image.open(f).convert("RGB"); g = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY)
        fs = casc.detectMultiScale(cv2.equalizeHist(g), 1.1, 5, minSize=(48, 48))
        if len(fs) == 0: continue
        x, y, ww, hh = max(fs, key=lambda r: r[2] * r[3])
        p = int(ww * 0.25); box = (max(0, x - p), max(0, y - int(hh * 0.45)), min(im.width, x + ww + p), min(im.height, y + hh + int(hh * 0.15)))
        crop = im.crop(box)
        a = np.asarray(crop.resize((40, 40), Image.BOX), dtype=np.float64) / 255
        name = f"{ep}_{it['key']}.webp"; crop.resize((64, 64), Image.BOX).save(os.path.join(ROOT, "assets", "faces_new", name), quality=85)
        new.append(dict(name=name, lab=ch[0], f=[round(float(v), 4) for v in R.measure(a)], style=it.get("style", "ref")))
# 5부: 조립한 얼굴 대 배워서 그린 얼굴 — 그 인물의 실제 얼굴 가장 가까운 10장과의 평균 차이(0~1)
mean, comp, ev = fe.fit(X); Z = fe.encode(X, mean, comp)
tacit = {}
for c in ("haru", "sia", "moa"):
    idx = np.where(lab == c)[0]; real = X[idx]
    asm = R.assemble(base, R.RECIPES[c]).reshape(-1); eng = fe.decode(Z[idx].mean(0), mean, comp)
    def near(v): d = np.abs(real - v).mean(1); return float(np.sort(d)[:10].mean())
    tacit[c] = dict(asm=round(near(asm), 4), eng=round(near(eng), 4))
# 3부: 조립할 수 있는 모든 얼굴
import itertools
allc = []
for h, e, b, st, hb, rb in itertools.product(R.PARTS["hair"], R.PARTS["eyes"], R.PARTS["buns"], R.PARTS["streak"], R.PARTS["headband"], R.PARTS["ribbon"]):
    p = dict(hair=h, eyes=e, buns=b, streak=st, headband=hb, ribbon=rb); allc.append(R.judge(R.DEFAULT_RULES, R.measure(R.assemble(base, p))))
from collections import Counter
print("조립 가능한 얼굴", len(allc), Counter(allc)); print("조립 대 배움", tacit)
S = R.score(R.DEFAULT_RULES, F, lab[w]); SN = R.score(R.DEFAULT_RULES, np.array([n["f"] for n in new]), [n["lab"] for n in new])
d = dict(feats=R.FEATS, f=[[round(float(v), 4) for v in r] for r in F], lab=lab[w].tolist(), name=[names[i] for i in w], test=test,
         base=base64.b64encode(np.round(base * 255).astype(np.uint8).tobytes()).decode(),
         rules=[[r[0], [list(c) for c in r[1]]] for r in R.DEFAULT_RULES], new=new,
         palette=R.PALETTE, eyes=R.EYES, recipes=R.RECIPES, tacit=tacit, all_judge=dict(Counter(allc)))
open(os.path.join(ROOT, "assets", "js", "rule_data.js"), "w").write("/* 0편 규칙 엔진 자료 — build/make_rule_data.py로 생성 */\nvar RULE_DATA=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n")
ts = R.score(R.DEFAULT_RULES, F[test], lab[w][test])
print("연구실 얼굴", len(F), {k: v for k, v in S.items() if k != "pred"}, "충돌", R.conflicts(R.DEFAULT_RULES, F))
print("시험 18장", {k: v for k, v in ts.items() if k != "pred"})
print("처음 보는 화풍", len(new), {k: v for k, v in SN.items() if k != "pred"})
print("조합", R.combos(5, 4), R.combos(6, 4), R.pairs(10), R.pairs(100), round(100 / 1024 * 100, 1))
