# -*- coding: utf-8 -*-
"""0편 실습 노트북: python3 build/make_notebooks0.py → 생성편 practice/g0_p1..6, 분류편 practice/c0_p1..7
두 편 모두 practice/scripts/rule_engine.py(페이지 JS와 같은 수식)를 쓴다."""
import os, json
HOME = "/home/claude"
RULE = ("Rules: all humans are adults in their twenties with adult proportions; camera at eye level; modest, fully covered outfits; no school uniforms; "
        "no existing anime or game characters, logos or text inside the image.")
def nb(cells):
    out = []
    for n, (kind, src) in enumerate(cells):
        c = {"id": f"c{n:02d}", "cell_type": "markdown" if kind == "md" else "code", "metadata": {}, "source": src.strip("\n").splitlines(True)}
        if kind != "md": c.update(execution_count=None, outputs=[])
        out.append(c)
    return {"cells": out, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
def setup(repo): return ("code", f'''
# 0. 준비 — 저장소를 내려받고 연구실 얼굴 537장의 머리 영역 색을 잽니다(CPU, 1분 안쪽).
import os, sys, subprocess
if not os.path.exists("cx"):
    subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/adminmrobo/{repo}.git", "cx"], check=True)
sys.path.insert(0, "cx/practice/scripts")
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "koreanize-matplotlib"], capture_output=True)
import numpy as np, matplotlib.pyplot as plt, koreanize_matplotlib
import face_engine as fe, rule_engine as R
X, names, lab = fe.load_faces("cx"); lab = np.array(lab); I = X.reshape(-1, 40, 40, 3)
w = np.isin(lab, ["haru", "sia", "moa"]); F = np.array([R.measure(f) for f in I[w]]); L = lab[w]; base = I[w].mean(0)
print("얼굴", len(F), "장 · 특징:", R.FEATS)
def show(imgs, caps, size=2):
    fig, ax = plt.subplots(1, len(imgs), figsize=(size * len(imgs), size + 0.4)); ax = np.atleast_1d(ax)
    for a, im, c in zip(ax, imgs, caps): a.imshow(np.clip(im, 0, 1)); a.set_title(c, fontsize=9); a.axis("off")
    plt.show()
''')
SCORE = '''def report(rules, name=""):
    s = R.score(rules, F, L); print(name, "맞힘", s["ok"], "· 틀림", s["wrong"], "· 모름", s["unknown"], "/", s["n"], "· 함께 맞는 그림", R.conflicts(rules, F)); return s
'''
C = {
 1: ("규칙은 '이러면 이렇다' 한 줄", [("md", "## 1. 규칙 세 줄로 537장 가르기\n규칙 = (이름, [(특징 번호, 최솟값, 최댓값)]) · 특징 0 밝기, 1 붉은기, 2 노란기"), ("code", SCORE + '''
for r in R.DEFAULT_RULES: print(r)
s = report(R.DEFAULT_RULES, "기본 규칙")
'''), ("md", "## 2. 한 장 골라 까닭 보기"), ("code", '''
i = 0
print("실제:", L[i], "· 잰 값:", np.round(F[i], 3), "· 판정:", R.judge(R.DEFAULT_RULES, F[i]))
show([I[w][i]], ["고른 얼굴"])
'''), ("md", "## 3. 세 특징 지도"), ("code", '''
col = {"haru": "#e86fa0", "sia": "#2b2f3a", "moa": "#c9a77a"}
fig = plt.figure(figsize=(6, 5)); ax = fig.add_subplot(projection="3d")
for c in col: k = L == c; ax.scatter(F[k, 0], F[k, 1], F[k, 2], s=6, c=col[c], label=c)
ax.set_xlabel("밝기"); ax.set_ylabel("붉은기"); ax.set_zlabel("노란기"); ax.legend(); plt.show()
''')]),
 2: ("규칙의 순서와 충돌", [("code", SCORE + '''
r = R.DEFAULT_RULES
report(r, "모아 → 하루 → 시아"); report([r[1], r[0], r[2]], "하루 → 모아 → 시아"); report([r[2], r[1], r[0]], "시아 → 하루 → 모아")
''')]),
 3: ("조합 폭발", [("code", '''
for nf, v in ((5, 4), (6, 4), (5, 3)): print(f"특징 {nf} × 값 {v} = {R.combos(nf, v):,}가지")
for n in (10, 100): print(f"규칙 {n}개 → 부딪칠 수 있는 짝 {R.pairs(n):,}쌍")
print("규칙 100개로 1,024가지 중", round(100 / 1024 * 100, 1), "%")
''')]),
 4: ("규칙 밖은 '모름'", [("code", SCORE + '''
for wide in (0, 0.02, 0.05, 0.1):
    rules = [(n_, [(i, lo - wide if lo > -0.99 else lo, hi + wide if hi < 0.99 else hi) for i, lo, hi in c]) for n_, c in R.DEFAULT_RULES]
    report(rules, f"넓히기 {wide}")
'''), ("md", "## 처음 보는 화풍 — 내 그림으로 재 보기\n얼굴만 정면으로 잘라 40×40으로 줄인 그림이어야 머리 영역이 맞습니다. 위치가 어긋나면 배경이 섞여 틀립니다(연습장 4번)."), ("code", '''
from PIL import Image
MY = ""   # 내 얼굴 그림 파일 경로
if MY:
    a = np.asarray(Image.open(MY).convert("RGB").resize((40, 40), Image.BOX), dtype=float) / 255
    f = R.measure(a); print(np.round(f, 3), "→", R.judge(R.DEFAULT_RULES, f))
''')]),
 5: ("주변이 바뀌면 규칙이 무너진다", [("md", "## 1. 규칙을 조건부 확률로 — P(모아 | 노란기 ≥ 0.02)"), ("code", '''
E = F[:, 2] >= 0.02
for c in ("moa", "haru", "sia"): print(c, "중 조건에 맞는 비율 P(E|", c, ") =", round(float((E & (L == c)).sum() / (L == c).sum()), 3))
print("조건에 맞은 그림 중 모아 P(모아|E) =", round(float((E & (L == "moa")).sum() / E.sum()), 3))
'''), ("md", "## 2. 조명 섞기 — 같은 얼굴에 따뜻한 빛(1, 0.82, 0.48)을 t만큼"), ("code", '''
for t in (0, 0.15, 0.3, 0.6):
    k = (1 - t) + t * np.array([1.0, 0.82, 0.48]); s = R.score(R.DEFAULT_RULES, np.array([R.measure(a * k) for a in I[w]]), L)
    print("t =", t, "맞힘", s["ok"], "· 모름", s["unknown"], "· 틀림", len(L) - s["ok"] - s["unknown"])
'''), ("md", "## 3. 적대적 공격 — 하루 얼굴 머리 자리에 노란 점 찍기"), ("code", '''
i = [k for k in range(len(L)) if L[k] == "haru" and R.judge(R.DEFAULT_RULES, F[k]) == "haru"][0]; a = I[w][i].copy(); hr = a[2:12, 6:34].reshape(-1, 3)
order = np.argsort(hr[:, 1] - hr[:, 2])          # 노란기가 낮은 점부터 칠하면 효과가 가장 크다
for k in range(0, 41):
    b = a.copy(); h = b[2:12, 6:34].reshape(-1, 3); h[order[:k]] = [1, 1, 0]; b[2:12, 6:34] = h.reshape(10, 28, 3)
    if R.judge(R.DEFAULT_RULES, R.measure(b)) == "moa": print("노란 점", k, "개(머리 자리 280점 중)에 모아로 바뀜"); break
show([a, b], ["원래 하루", f"노란 점 {k}개"])
'''), ("md", "## 4. 내 그림으로 — 조명을 바꿔 만든 그림을 재 보기\n생성 도구로 같은 인물을 저녁 창가와 푸른 스튜디오에서 한 장씩 만들고, 얼굴만 정면으로 잘라 넣으세요."), ("code", '''
from PIL import Image
MY = []   # 예: ["sia_sunset.png", "sia_blue.png"]
for path in MY:
    a = np.asarray(Image.open(path).convert("RGB").resize((40, 40), Image.BOX), dtype=float) / 255
    f = R.measure(a); print(path, "밝기·붉은기·노란기", np.round(f, 3), "→", R.judge(R.DEFAULT_RULES, f))
''')]),
 6: ("말로 다 적을 수 없는 판단", [("code", '''
s = R.score(R.DEFAULT_RULES, F, L); bad = [i for i, (p, l) in enumerate(zip(s["pred"], L)) if p not in (l, "unknown")]
print("다른 인물로 판정한 얼굴", len(bad), "장")
show([I[w][i] for i in bad[:8]], [f"{L[i]}→{s['pred'][i]}" for i in bad[:8]])
''')]),
 7: ("연습장", [("md", "페이지 연습장과 같은 계산입니다. 기준값을 바꿔 시험 18장 중 15장(이 시험지의 천장)을 넘겨 보세요."), ("code", '''
rng = fe.LCG(11); test = []
idx = np.arange(len(F))
for c in ("haru", "sia", "moa"):
    pool = [k for k in idx if L[k] == c]; pick = []
    while len(pick) < 6:
        k = pool[int(rng() * len(pool))]
        if k not in pick: pick.append(k)
    test += pick
TF, TL = F[test], L[test]
mine = [("moa", [(2, 0.0, 1)]), ("haru", [(1, 0.02, 1)]), ("sia", [(0, 0, 0.69), (1, -1, 0.02)])]   # 바꿔 보세요
print("시험 18장 맞힘:", R.score(mine, TF, TL)["ok"])
''')]),
}
G = {
 1: ("부품 하나 = 규칙 하나", [("code", '''
imgs, caps = [base], ["평균 얼굴(바탕)"]
for c in ("haru", "sia", "moa"):
    a = R.assemble(base, R.RECIPES[c]); imgs.append(a); caps.append(f"{c} 조립 → {R.judge(R.DEFAULT_RULES, R.measure(a))}")
show(imgs, caps)
'''), ("md", "## 결과를 프롬프트로 — 조립 규칙을 그림 설명으로"), ("code", f'''
p = R.RECIPES["haru"]
print(f"""Illustration, square 1:1. A portrait of an adult woman in her twenties with {{p['hair']}} hair, {{p['eyes']}} eyes"""
      + (", two round hair buns" if p["buns"] else "") + (", one navy streak in the center of the bangs" if p["streak"] else "")
      + (", a white frilled headband" if p["headband"] else "") + (", a white ribbon over her left ear" if p["ribbon"] else "") + """.
{RULE}""")
''')]),
 2: ("틀에 끼워 넣기", [("code", '''
SLOTS = {"인물": "Moa, an adult woman in her twenties", "외형": "ash-beige wavy hair, white frilled headband", "옷": "camel cardigan, long navy skirt",
         "자세": "sorting picture cards on a desk", "배경": "bright laboratory", "화풍": "clean anime illustration"}
BAN = ["school uniform", "logo", "nude"]
text = "Illustration. " + ", ".join(SLOTS.values())
print(text); print("금지어:", [b for b in BAN if b in text.lower()] or "없음")
''')]),
 3: ("조합 폭발", [("code", '''
import itertools
from collections import Counter
allc = [R.judge(R.DEFAULT_RULES, R.measure(R.assemble(base, dict(zip(R.PARTS, v))))) for v in itertools.product(*R.PARTS.values())]
print("조립 가능한 얼굴", len(allc), "가지 · 판정:", Counter(allc))
''')]),
 4: ("규칙에 없는 그림", [("code", '''
haru = R.assemble(base, R.RECIPES["haru"]); gray = np.repeat(haru.mean(2, keepdims=True), 3, 2)
night = R.assemble(base, R.RECIPES["sia"], 0.45)
for nm, a in (("흑백 하루", gray), ("밤의 시아", night)): print(nm, np.round(R.measure(a), 3), "→", R.judge(R.DEFAULT_RULES, R.measure(a)))
show([gray, night], ["흑백 하루", "밤의 시아"])
''')]),
 5: ("조립 대 배움", [("code", '''
mean, comp, ev = fe.fit(X); Z = fe.encode(X, mean, comp)
for c in ("haru", "sia", "moa"):
    idx = np.where(lab == c)[0]; real = X[idx]
    asm = R.assemble(base, R.RECIPES[c]).reshape(-1); eng = fe.decode(Z[idx].mean(0), mean, comp)
    near = lambda v: np.sort(np.abs(real - v).mean(1))[:10].mean()
    print(c, "조립", round(float(near(asm)), 4), "· 배움", round(float(near(eng)), 4))
''')]),
 6: ("연습장", [("code", '''
SH = [0.8, 0.88, 0.96, 1.04, 1.12, 1.2]
mine = {c: dict(R.RECIPES[c]) for c in ("haru", "sia", "moa")}   # 부품을 바꿔 보세요
ok = sum(R.judge(R.DEFAULT_RULES, R.measure(R.assemble(base, mine[c], s))) == c for c in mine for s in SH)
print("18장 중 판정기가 맞힌 수:", ok)
''')]),
}
for repo, slug, D_, title in (("character_x_ai_classify", "c0", C, "분류편 0"), ("character_x_ai_generate", "g0", G, "생성편 0")):
    os.makedirs(f"{HOME}/{repo}/practice", exist_ok=True)
    for i, (t, cells) in D_.items():
        head = ("md", f"# {title} · {i}부 — {t}\n캐릭터 × 인공지능 · 실습 노트북. 페이지: https://adminmrobo.github.io/{repo}/00_rule/p{i}.html\n\n- Colab에서 위에서부터 차례로 실행하세요. GPU는 필요 없습니다.\n- 규칙의 기준값은 예시값입니다. 페이지와 같은 숫자가 나옵니다.")
        json.dump(nb([head, setup(repo)] + cells), open(f"{HOME}/{repo}/practice/{slug}_p{i}.ipynb", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
