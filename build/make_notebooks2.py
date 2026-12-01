"""생성편 2 실습 노트북 8개: python3 build/make_notebooks2.py → practice/g2_p1..8.ipynb"""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULE = "Rules: all humans are adults in their twenties; no nudity or sexual content; no existing anime or game characters, logos or text inside the image."
def nb(cells):
    return {"cells": [dict({"id": f"c{n:02d}", "cell_type": "markdown" if k == "md" else "code", "metadata": {}, "source": s.strip("\n").splitlines(True)}, **({} if k == "md" else {"execution_count": None, "outputs": []})) for n, (k, s) in enumerate(cells)],
            "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
SETUP = ("code", '''
# 0. 준비 — 얼굴 550장으로 생성 1의 얼굴 엔진(주성분 32축)을 만들고, 이름표를 붙입니다.
import os, sys, subprocess, math
if not os.path.exists("cxg"): subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/adminmrobo/character_x_ai_generate.git", "cxg"], check=True)
sys.path.insert(0, "cxg/practice/scripts"); subprocess.run([sys.executable, "-m", "pip", "install", "-q", "koreanize-matplotlib"], capture_output=True)
import numpy as np, matplotlib.pyplot as plt, koreanize_matplotlib, torch, torch.nn as nn
from sklearn.linear_model import LogisticRegression
import face_engine as fe
X, names, lab = fe.load_faces("cxg"); lab = np.array(lab); mean, comp, ev = fe.fit(X); Z = np.round(fe.encode(X, mean, comp), 3)
NAMES = ["haru", "sia", "moa", "doctor"]; y = np.array([NAMES.index(l) for l in lab]); SD = Z.std(0) + 1e-6
clf = LogisticRegression(max_iter=4000).fit(Z, y)          # 분류 2 쪽 얼굴 판별기(채점기)
def show(zs, caps, size=1.7):
    fig, ax = plt.subplots(1, len(zs), figsize=(size * len(zs), size + 0.4)); ax = np.atleast_1d(ax)
    for a, z, c in zip(ax, zs, caps): a.imshow(fe.to_image(fe.decode(np.asarray(z), mean, comp))); a.set_title(c, fontsize=8); a.axis("off")
    plt.show()
M = {c: Z[lab == c].mean(0) for c in NAMES}
print("얼굴", len(Z), {c: int((lab == c).sum()) for c in NAMES})
''')
DIFF = '''
# 작은 잠재 확산 엔진 학습(CPU 1~2분) — 페이지와 같은 짜임
torch.manual_seed(0); K = 32; Tn = 50; beta = np.linspace(1e-4, 0.2, Tn); abar = np.cumprod(1 - beta); AB = torch.tensor(abar, dtype=torch.float32)
Zt = torch.tensor(Z / SD, dtype=torch.float32); yt = torch.tensor(y)
def temb(t):
    f = torch.exp(-math.log(1000) * torch.arange(8) / 8); a = t[:, None].float() * f[None]; return torch.cat([torch.sin(a), torch.cos(a)], 1)
class Den(nn.Module):
    def __init__(s): super().__init__(); s.e = nn.Embedding(5, 8); s.l1 = nn.Linear(K + 24, 192); s.l2 = nn.Linear(192, 192); s.l3 = nn.Linear(192, K)
    def forward(s, x, t, c): h = torch.relu(s.l1(torch.cat([x, temb(t), s.e(c)], 1))); h = torch.relu(s.l2(h)); return s.l3(h)
den = Den(); opt = torch.optim.Adam(den.parameters(), 2e-3)
for it in range(15000):
    idx = torch.randint(0, len(Zt), (256,)); x0 = Zt[idx]; t = torch.randint(0, Tn, (256,)); e = torch.randn_like(x0); c = yt[idx].clone(); c[torch.rand(256) < 0.3] = 4
    xt = AB[t].sqrt()[:, None] * x0 + (1 - AB[t]).sqrt()[:, None] * e; loss = ((den(xt, t, c) - e) ** 2).mean(); opt.zero_grad(); loss.backward(); opt.step()
    if it == 10500:
        for g in opt.param_groups: g["lr"] = 5e-4
def ddim(cond, w, steps, n, seed):
    g = torch.Generator().manual_seed(seed); x = torch.randn(n, K, generator=g); ts = [round((Tn - 1) * (1 - s / steps)) for s in range(steps)]
    with torch.no_grad():
        for s, t in enumerate(ts):
            tp = ts[s + 1] if s + 1 < len(ts) else -1; tt = torch.full((n,), t); eu = den(x, tt, torch.full((n,), 4)); e = eu
            if cond < 4 and w != 0: e = eu + w * (den(x, tt, torch.full((n,), cond)) - eu)
            ab = abar[t]; abp = abar[tp] if tp >= 0 else 1.0; x0 = (x - math.sqrt(1 - ab) * e) / math.sqrt(ab); x = math.sqrt(abp) * x0 + math.sqrt(1 - abp) * e
    return x.numpy() * SD
near = lambda s: float(np.sqrt(((s[:, None] - Z[None]) ** 2).sum(-1)).min(1).mean())
print("학습 끝, 마지막 손실", round(float(loss.detach()), 3))
'''
P = {
 1: ("이름표가 붙은 자료", [("code", 'print("판별기가 이름표를 맞힌 비율(같은 그림):", clf.score(Z, y))')]),
 2: ("이름표별 평균과 섞기", [("code", '''
show([M["haru"], 0.7 * M["haru"] + 0.3 * M["moa"], 0.5 * M["haru"] + 0.5 * M["moa"], M["moa"]], ["하루", "하루7:모아3", "5:5", "모아"])
'''), ("code", f'''
z = 0.5 * M["haru"] + 0.5 * M["moa"]; fe.to_image(fe.decode(z, mean, comp), 256).save("g2_mix.png")
print("""Character design sheet, wide 16:9. Attach g2_mix.png. Design a NEW adult woman (twenties) whose face and hair colors follow the attached blurry blend of two lab members, without copying either one's accessories. Front, side and three expressions on white.
{RULE}""")
''')]),
 3: ("조건부 오토인코더", [("code", '''
i = 0; rest = Z[i] - M[lab[i]]
outs = [M[c] + rest for c in NAMES]; show([Z[i]] + outs, ["원래(" + lab[i] + ")"] + ["→ " + c for c in NAMES])
print("판별기:", [NAMES[k] for k in clf.predict(np.array(outs))])
''')]),
 4: ("글과 그림 짝짓기", [("md", "페이지의 대조 학습 가중치는 `assets/js/g2_data.js`에 있습니다. 여기서는 같은 방법으로 직접 학습합니다(build/make_g2_data.py와 같은 코드)."), ("code", '''
WORDS = ["분홍 머리", "번 두 개", "앞머리 남색 줄", "파란 눈", "검은 머리", "장식 없음", "회색 눈", "베이지 머리", "흰 머리띠", "왼쪽 리본", "호박색 눈", "짙은 머리", "안경", "굵은 눈썹"]
DESC = {"haru": [0, 1, 2, 3], "sia": [4, 5, 6], "moa": [7, 8, 9, 10], "doctor": [11, 12, 13]}
T = np.zeros((4, len(WORDS)))
for i, c in enumerate(NAMES): T[i, DESC[c]] = 1
torch.manual_seed(0); A = nn.Linear(32, 8); Bt = nn.Linear(len(WORDS), 8); opt = torch.optim.Adam(list(A.parameters()) + list(Bt.parameters()), 1e-2)
Zt = torch.tensor(Z / SD, dtype=torch.float32); Tt = torch.tensor(T, dtype=torch.float32); yt = torch.tensor(y); torch.manual_seed(0)
for it in range(600):
    idx = torch.randint(0, len(Zt), (64,)); ia = nn.functional.normalize(A(Zt[idx]), dim=1); tb = nn.functional.normalize(Bt(Tt[yt[idx]] + 0.15 * torch.randn(64, len(WORDS))), dim=1)
    same = (yt[idx][:, None] == yt[idx][None]).float(); loss = -(torch.log_softmax(ia @ tb.T / 0.1, 1) * same / same.sum(1, keepdim=True)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step()
with torch.no_grad():
    q = torch.zeros(len(WORDS)); q[WORDS.index("안경")] = 1; tq = nn.functional.normalize(Bt(q), dim=0); sim = nn.functional.normalize(A(Zt), dim=1) @ tq
print("'안경'과 가장 가까운 얼굴 8장의 이름표:", [lab[i] for i in sim.argsort(descending=True)[:8]])
''')]),
 5: ("노이즈 더하기", [("code", '''
beta = np.linspace(1e-4, 0.2, 50); abar = np.cumprod(1 - beta); px = fe.decode(Z[0], mean, comp) * 2 - 1; r = np.random.default_rng(1)
fig, ax = plt.subplots(1, 6, figsize=(10, 2))
for a, t in zip(ax, [0, 3, 8, 15, 25, 49]):
    xt = np.sqrt(abar[t]) * px + np.sqrt(1 - abar[t]) * r.standard_normal(px.shape); a.imshow(fe.to_image((xt + 1) / 2)); a.set_title(f"{t+1}걸음"); a.axis("off")
plt.show()
''')]),
 6: ("노이즈 걷어 내기", [("code", DIFF), ("code", '''
for st in (1, 2, 3, 5, 10, 25, 50): print(f"{st:2d}걸음 → 실제 얼굴까지 {near(ddim(4, 0, st, 60, 1)):.2f}")
s = ddim(4, 0, 10, 6, 3); show(list(s), [f"씨앗 {i+1}" for i in range(6)])
''')]),
 7: ("조건을 붙인 확산", [("code", DIFF), ("code", f'''
for w in (0, 1, 2, 4):
    acc = np.mean([(clf.predict(ddim(c, w, 20, 40, c)) == c).mean() for c in range(3)]); nr = np.mean([near(ddim(c, w, 20, 40, c)) for c in range(3)])
    print(f"세기 {{w}}: 조건 맞힘 {{acc:.3f}} · 실제 얼굴까지 {{nr:.2f}}")
s = ddim(1, 1.5, 20, 1, 7)[0]; fe.to_image(fe.decode(s, mean, comp), 256).save("g2_sia_draft.png")
print("""Illustration, square 1:1. Attach g2_sia_draft.png and Sia's reference sheet. The attached blurry face was drawn by a tiny diffusion engine conditioned on 'Sia'. Finish it as a clean anime portrait of Sia (long straight black hair, no accessories, gray eyes) keeping the head angle.
{RULE}""")
''')]),
 8: ("연습장", [("code", DIFF), ("code", '''
for w in (0, 0.5, 1, 1.5, 2, 3):
    ok = sum((clf.predict(ddim(c, w, 15, 4, 300 + c * 10)) == c).sum() for c in range(3)); print(f"세기 {w}: 12장 중 {ok}")
''')]),
}
for i, (t, cells) in P.items():
    head = ("md", f"# 생성편 2 · {i}부 — {t}\n캐릭터 × 인공지능 · 실습 노트북. 페이지: https://adminmrobo.github.io/character_x_ai_generate/02_supervised/p{i}.html\n\n- Colab에서 위에서부터 실행하세요. GPU 없이 CPU로 됩니다(확산 엔진 학습 1~2분).")
    json.dump(nb([head, SETUP] + cells), open(os.path.join(ROOT, "practice", f"g2_p{i}.ipynb"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
