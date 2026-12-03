"""생성 채점표 1판 — 이미 실린 생성편 0~5 그림을 바꾸지 않고 숫자로 잰다.
python3 build/make_scorecard.py [얼굴검출기.xml]  →  docs/scorecard/pairs.csv · faces.csv · summary.json

잰 것(모두 이 저장소 안의 자료와 코드로만, 그림은 한 장도 새로 만들지 않는다)
1. A·B 차이: '해 보기'의 A 그림과 B 그림을 64×64로 줄여 픽셀마다 색 차이를 평균(0~1).
   사람이 눈으로 적은 판정(거의 같다 / 조금만 달라졌다 / 분명히 달라졌다, build/results_g*.py)과 맞는지
   AUROC(분류편에서 배운 '두 무리를 얼마나 잘 가르나')로 잰다.
2. 닮음: 만화 얼굴 검출기(lbpcascade_animeface, nagadomi)로 얼굴을 찾아 자르고, 생성 1 얼굴 엔진(주성분 32축)의
   숫자로 바꾼 뒤 생성 2 얼굴 판별기(네 인물 로지스틱)로 누구인지 맞힌다. 그림을 요청할 때 적은 인물(items.json의 chars,
   B 그림은 A 그림의 인물)과 맞는지 센다.
3. 판별기 자체의 믿음직함: 실제 얼굴 550장에서 5겹 교차 검증 정확도. 이 숫자보다 높은 정밀도를 판별기에 기대하지 않는다.
4. 판별기 2판(채점기 검수): 한 인물만 요청했고 얼굴이 하나만 찾아진 생성 그림(이름표가 깨끗한 얼굴)으로
   ① 1판(실제 얼굴로만 배움)을 다시 시험하고 ② 숫자 32개에 머리 쪽 색 묶음(색상 12 × 밝기 4)을 더해
   실제 얼굴 + 생성 얼굴로 배운 2판을 그림 단위 5겹 교차 검증으로 잰다(같은 그림이 배우기와 시험에 함께 들어가지 않게).
"""
import os, sys, csv, json, importlib
import numpy as np
from PIL import Image
import cv2
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, StratifiedKFold, GroupKFold
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "practice", "scripts"))
import face_engine as fe

XML = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/models/lbpcascade_animeface.xml"
OUT = os.path.join(ROOT, "docs", "scorecard"); os.makedirs(OUT, exist_ok=True)
NAMES = ["haru", "sia", "moa", "doctor"]
EPS = ["g0", "g1", "g2", "g3", "g4", "g5"]

# ── 판별기: 생성 2와 같은 방식(얼굴 550장 → 32축 → 로지스틱) ──
X, fnames, lab = fe.load_faces(ROOT); lab = np.array(lab)
mean, comp, ev = fe.fit(X); Z = fe.encode(X, mean, comp)
y = np.array([NAMES.index(l) for l in lab])
clf = LogisticRegression(max_iter=4000).fit(Z, y)
cv = cross_val_score(LogisticRegression(max_iter=4000), Z, y, cv=StratifiedKFold(5, shuffle=True, random_state=0))
casc = cv2.CascadeClassifier(XML)
assert not casc.empty(), "얼굴 검출기 파일을 찾지 못했습니다: " + XML


def faces_of(path):
    im = Image.open(path).convert("RGB"); g = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY)
    fs = casc.detectMultiScale(cv2.equalizeHist(g), 1.1, 5, minSize=(48, 48))
    out = []
    for x, y_, ww, hh in fs:                       # 생성편 얼굴 자료와 같은 여백으로 자른다
        p = int(ww * 0.25); box = (max(0, x - p), max(0, y_ - int(hh * 0.45)), min(im.width, x + ww + p), min(im.height, y_ + hh + int(hh * 0.15)))
        a = np.asarray(im.crop(box).resize((fe.N, fe.N), Image.BOX), dtype=np.float64).reshape(-1) / 255
        pr = clf.predict_proba(fe.encode(a[None], mean, comp))[0]
        out.append(dict(box=[int(v) for v in box], who=NAMES[int(pr.argmax())], p=float(pr.max()), probs=pr))
    return out


def small(path, n=64):
    return np.asarray(Image.open(path).convert("RGB").resize((n, n), Image.BOX), dtype=np.float64) / 255


def verdict(t):
    s = t.split("—")[0].strip()
    if s.startswith(("거의 같", "거의 달라지지 않", "크게 달라지지 않", "달라지지 않")):
        return "same"
    if s.startswith("조금만"):
        return "slight"
    return "changed"


pairs, faces = [], []
for ep in EPS:
    items = json.load(open(os.path.join(ROOT, "docs", "image_requests", ep, "items.json"), encoding="utf-8"))
    A = {x["key"]: x for x in items}
    R = {}
    for v in vars(importlib.import_module(f"results_{ep}")).values():
        if isinstance(v, dict):
            R.update({k: s for k, s in v.items() if isinstance(s, str)})
    img = lambda k: os.path.join(ROOT, "assets", "img", ep, k + ".webp")
    for it in items:
        chars = [c for c in (it.get("chars") or (A.get(it.get("b_of") or "", {}).get("chars")) or []) if c in NAMES]
        if os.path.exists(img(it["key"])) and chars:
            for f in faces_of(img(it["key"])):
                faces.append(dict(ep=ep, key=it["key"], use=it["use"], asked=" ".join(chars), who=f["who"], p=round(f["p"], 3), hit=int(f["who"] in chars)))
        if it.get("b_of") and it["key"] in R and os.path.exists(img(it["key"])) and os.path.exists(img(it["b_of"])):
            d = float(np.abs(small(img(it["key"])) - small(img(it["b_of"]))).mean())
            pairs.append(dict(ep=ep, a=it["b_of"], b=it["key"], verdict=verdict(R[it["key"]]), d_pix=round(d, 4), note=R[it["key"]][:60]))

with open(os.path.join(OUT, "pairs.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(pairs[0])); w.writeheader(); w.writerows(pairs)
with open(os.path.join(OUT, "faces.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(faces[0])); w.writeheader(); w.writerows(faces)

# ── 요약 ──
V = np.array([p["verdict"] for p in pairs]); D = np.array([p["d_pix"] for p in pairs])
grp = {v: dict(n=int((V == v).sum()), mean=round(float(D[V == v].mean()), 4), median=round(float(np.median(D[V == v])), 4)) for v in ("same", "slight", "changed")}
m = V != "slight"
auc = float(roc_auc_score((V[m] == "changed").astype(int), D[m]))
# 눈 판정을 가장 잘 따라 하는 문턱(거의 같다 / 분명히 달라졌다)
ths = np.unique(D[m]); best = max(ths, key=lambda t: ((D[m] >= t) == (V[m] == "changed")).mean())
agree = float(((D[m] >= best) == (V[m] == "changed")).mean())
F = faces
img_keys = {(f["ep"], f["key"]) for f in F}
S = dict(
    judge=dict(n_faces=int(len(y)), cv5=[round(float(c), 3) for c in cv], cv5_mean=round(float(cv.mean()), 3), per_person={n: int((y == i).sum()) for i, n in enumerate(NAMES)}),
    pairs=dict(n=len(pairs), groups=grp, auroc_same_vs_changed=round(auc, 3), best_threshold=round(float(best), 4), agree_at_best=round(agree, 3)),
    faces=dict(n_faces=len(F), n_images=len(img_keys), hit_rate=round(float(np.mean([f["hit"] for f in F])), 3) if F else None,
               hit_rate_confident=round(float(np.mean([f["hit"] for f in F if f["p"] >= 0.8])), 3) if F else None,
               n_confident=int(sum(f["p"] >= 0.8 for f in F)),
               by_ep={ep: dict(n=sum(f["ep"] == ep for f in F), hit=round(float(np.mean([f["hit"] for f in F if f["ep"] == ep])), 3) if any(f["ep"] == ep for f in F) else None) for ep in EPS}),
)
# 한 인물만 요청한 그림: 우연히 맞힐 확률이 1/4이라 판별기 결과를 읽기 쉽다
one = [f for f in F if len(f["asked"].split()) == 1]
one_img = {}
for f in one:
    one_img.setdefault((f["ep"], f["key"]), []).append(f)
conf = {a: {w: sum(1 for f in one if f["asked"] == a and f["who"] == w) for w in NAMES} for a in NAMES}
S["faces"]["single"] = dict(n_faces=len(one), n_images=len(one_img), chance=0.25,
                            face_hit=round(float(np.mean([f["hit"] for f in one])), 3),
                            image_any_hit=round(float(np.mean([any(f["hit"] for f in v) for v in one_img.values()])), 3),
                            by_person={a: dict(n=sum(conf[a].values()), hit=round(conf[a][a] / max(1, sum(conf[a].values())), 3)) for a in NAMES},
                            confusion=conf)
# ── 판별기 2판 ──
def crops_of(path):
    im = Image.open(path).convert("RGB"); g = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY)
    out = []
    for x, y_, ww, hh in casc.detectMultiScale(cv2.equalizeHist(g), 1.1, 5, minSize=(48, 48)):
        p = int(ww * 0.25); out.append(im.crop((max(0, x - p), max(0, y_ - int(hh * 0.45)), min(im.width, x + ww + p), min(im.height, y_ + hh + int(hh * 0.15)))))
    return out


def hair(c):
    """얼굴 사진 위쪽(머리카락 쪽) 색 묶음: 색상 12 × 밝기 4, 채도로 무게"""
    a = np.asarray(c.resize((fe.N, fe.N), Image.BOX).convert("HSV"), dtype=np.float64)[:16] / 255
    h = np.histogram2d(a[..., 0].ravel(), a[..., 2].ravel(), bins=(12, 4), range=((0, 1), (0, 1)), weights=0.2 + a[..., 1].ravel())[0].ravel()
    return h / h.sum()


def feat2(cs):
    A = np.array([np.asarray(c.resize((fe.N, fe.N), Image.BOX), dtype=np.float64).reshape(-1) / 255 for c in cs])
    return fe.encode(A, mean, comp), np.array([hair(c) for c in cs])


real_c = [Image.open(os.path.join(ROOT, "assets", "faces", f)).convert("RGB") for f in fnames]
gen_c, yg, grp = [], [], []
for ep in EPS:
    items = json.load(open(os.path.join(ROOT, "docs", "image_requests", ep, "items.json"), encoding="utf-8")); A = {x["key"]: x for x in items}
    for it in items:
        ch = [c for c in (it.get("chars") or A.get(it.get("b_of") or "", {}).get("chars") or []) if c in NAMES]
        pth = os.path.join(ROOT, "assets", "img", ep, it["key"] + ".webp")
        if len(ch) != 1 or not os.path.exists(pth):
            continue
        cs = crops_of(pth)
        if len(cs) == 1:
            gen_c.append(cs[0]); yg.append(NAMES.index(ch[0])); grp.append(ep + "/" + it["key"])
yg = np.array(yg)
Zr, Hr = feat2(real_c); Zg, Hg = feat2(gen_c)
p1 = clf.predict(Zg)                                              # 1판 그대로
sz, sh = Zr.std(), Hr.std()
F2r, F2g = np.hstack([Zr / sz, Hr / sh]), np.hstack([Zg / sz, Hg / sh])
p2 = np.zeros(len(yg), int)
for tr, te in GroupKFold(5).split(F2g, yg, grp):
    m2 = LogisticRegression(max_iter=5000, class_weight="balanced").fit(np.vstack([F2r, F2g[tr]]), np.r_[y, yg[tr]]); p2[te] = m2.predict(F2g[te])
per = lambda pr: {n: dict(n=int((yg == i).sum()), hit=round(float((pr[yg == i] == i).mean()), 3) if (yg == i).any() else None) for i, n in enumerate(NAMES)}
S["judge2"] = dict(n_clean=int(len(yg)), v1_hit=round(float((p1 == yg).mean()), 3), v1_by=per(p1), v1_haru_as_moa=int(((yg == 0) & (p1 == 2)).sum()),
                   v2_hit=round(float((p2 == yg).mean()), 3), v2_by=per(p2),
                   multi_face_share=round(float(np.mean([len(v) > 1 for v in one_img.values()])), 3))
json.dump(S, open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(S, ensure_ascii=False, indent=1))
