"""생성편 2 자료: python3 build/make_g2_data.py → assets/js/g2_data.js
얼굴 엔진(생성 1, 주성분 32축) 위에서
- 얼굴 판별기(분류 2 쪽 채점기): 숫자 32개 → 네 인물 (로지스틱)
- 글과 그림 짝짓기(작은 대조 학습): 얼굴 숫자 32 → 8, 낱말 묶음 → 8
- 작은 잠재 확산 엔진: 얼굴 숫자 32개 위에서 노이즈를 걷어 내는 작은 신경망(32+시간+이름표 → 192 → 192 → 32), 조건 없이도 배우게 해 조건 세기(classifier-free guidance)를 쓴다
모두 빌드 때 학습하고 가중치만 JS로 싣는다. 페이지는 걸음마다 직접 계산한다."""
import os, sys, json, math
import numpy as np, torch, torch.nn as nn
from sklearn.linear_model import LogisticRegression
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "practice", "scripts"))
import face_engine as fe
torch.manual_seed(0); np.random.seed(0)
X, names, lab = fe.load_faces(ROOT); lab = np.array(lab)
mean, comp, ev = fe.fit(X); Z = np.round(fe.encode(X, mean, comp), 3)       # 페이지의 FACE_RAW.codes와 같은 숫자
NAMES = ["haru", "sia", "moa", "doctor"]; y = np.array([NAMES.index(l) for l in lab])
# 얼굴 판별기
clf = LogisticRegression(max_iter=4000).fit(Z, y); acc_clf = clf.score(Z, y)
# 글과 그림 짝짓기
WORDS = ["분홍 머리", "번 두 개", "앞머리 남색 줄", "파란 눈", "검은 머리", "장식 없음", "회색 눈", "베이지 머리", "흰 머리띠", "왼쪽 리본", "호박색 눈", "짙은 머리", "안경", "굵은 눈썹"]
DESC = {"haru": [0, 1, 2, 3], "sia": [4, 5, 6], "moa": [7, 8, 9, 10], "doctor": [11, 12, 13]}
T = np.zeros((4, len(WORDS)))
for i, c in enumerate(NAMES):
    T[i, DESC[c]] = 1
SD = Z.std(0) + 1e-6; Zn = Z / SD
class Clip(nn.Module):
    def __init__(s): super().__init__(); s.a = nn.Linear(32, 8); s.b = nn.Linear(len(WORDS), 8)
clip = Clip(); opt = torch.optim.Adam(clip.parameters(), 1e-2)
Zt = torch.tensor(Zn, dtype=torch.float32); Tt = torch.tensor(T, dtype=torch.float32); yt = torch.tensor(y)
for it in range(600):
    idx = torch.randint(0, len(Zt), (64,)); ia = nn.functional.normalize(clip.a(Zt[idx]), dim=1)
    # 한 묶음 안에서 낱말 묶음(설명)을 하나씩 짝지운다: 맞는 짝은 가깝게, 틀린 짝은 멀게(InfoNCE)
    tb = nn.functional.normalize(clip.b(Tt[yt[idx]] + 0.15 * torch.randn(64, len(WORDS))), dim=1)
    logit = ia @ tb.T / 0.1; same = (yt[idx][:, None] == yt[idx][None]).float()
    loss = -(torch.log_softmax(logit, 1) * same / same.sum(1, keepdim=True)).sum(1).mean()
    opt.zero_grad(); loss.backward(); opt.step()
with torch.no_grad():
    IA = nn.functional.normalize(clip.a(Zt), dim=1).numpy(); TB = nn.functional.normalize(clip.b(Tt), dim=1).numpy()
clip_acc = float(((IA @ TB.T).argmax(1) == y).mean())
# 작은 잠재 확산
K = 32; Tn = 50; beta = np.linspace(1e-4, 0.2, Tn); alpha = 1 - beta; abar = np.cumprod(alpha)
def temb(t):  # t: (B,) 0..Tn-1
    f = torch.exp(-math.log(1000) * torch.arange(8) / 8)
    a = t[:, None].float() * f[None]
    return torch.cat([torch.sin(a), torch.cos(a)], 1)
class Den(nn.Module):
    def __init__(s): super().__init__(); s.e = nn.Embedding(5, 8); s.l1 = nn.Linear(K + 16 + 8, 192); s.l2 = nn.Linear(192, 192); s.l3 = nn.Linear(192, K)
    def forward(s, x, t, c): h = torch.relu(s.l1(torch.cat([x, temb(t), s.e(c)], 1))); h = torch.relu(s.l2(h)); return s.l3(h)
den = Den(); opt = torch.optim.Adam(den.parameters(), 2e-3); AB = torch.tensor(abar, dtype=torch.float32)
for it in range(15000):
    idx = torch.randint(0, len(Zt), (256,)); x0 = Zt[idx]; t = torch.randint(0, Tn, (256,)); eps = torch.randn_like(x0)
    c = yt[idx].clone(); c[torch.rand(256) < 0.3] = 4          # 30%는 이름표 없이(4 = 빈 조건)
    xt = AB[t].sqrt()[:, None] * x0 + (1 - AB[t]).sqrt()[:, None] * eps
    loss = ((den(xt, t, c) - eps) ** 2).mean(); opt.zero_grad(); loss.backward(); opt.step()
    if it == 10500:
        for g in opt.param_groups: g["lr"] = 5e-4
print("diffusion loss", float(loss.detach()))
def sample(cond, w, n, seed=0):
    g = torch.Generator().manual_seed(seed); x = torch.randn(n, K, generator=g)
    with torch.no_grad():
        for t in range(Tn - 1, -1, -1):
            tt = torch.full((n,), t); ec = den(x, tt, torch.full((n,), cond)); eu = den(x, tt, torch.full((n,), 4)); e = eu + w * (ec - eu)
            x = (x - beta[t] / math.sqrt(1 - abar[t]) * e) / math.sqrt(alpha[t])
            if t > 0: x = x + math.sqrt(beta[t]) * torch.randn(n, K, generator=g)
    return x.numpy() * SD
tab = {}
for w in (0.0, 1.0, 2.0, 4.0):
    accs, divs, nears = [], [], []
    for c in range(3):
        s = sample(c, w, 60, seed=c); accs.append(float((clf.predict(s) == c).mean()))
        d = np.sqrt(((s[:, None] - s[None]) ** 2).sum(-1)); divs.append(float(d[np.triu_indices(60, 1)].mean()))
        nears.append(float(np.sqrt(((s[:, None] - Z[None]) ** 2).sum(-1)).min(1).mean()))   # 가장 가까운 실제 얼굴까지(작을수록 실제 얼굴다움)
    tab[str(w)] = dict(acc=round(float(np.mean(accs)), 3), div=round(float(np.mean(divs)), 2), near=round(float(np.mean(nears)), 2))
print("guidance", tab)
def ddim(cond, w, steps, n, seed):
    g = torch.Generator().manual_seed(seed); x = torch.randn(n, K, generator=g); ts = [round((Tn - 1) * (1 - s / steps)) for s in range(steps)]
    with torch.no_grad():
        for s, t in enumerate(ts):
            tp = ts[s + 1] if s + 1 < len(ts) else -1; tt = torch.full((n,), t); eu = den(x, tt, torch.full((n,), 4)); e = eu
            if cond < 4 and w != 0: e = eu + w * (den(x, tt, torch.full((n,), cond)) - eu)
            ab = abar[t]; abp = abar[tp] if tp >= 0 else 1.0; x0 = (x - math.sqrt(1 - ab) * e) / math.sqrt(ab); x = math.sqrt(abp) * x0 + math.sqrt(1 - abp) * e
    return x.numpy() * SD
steps_tab = {st: round(float(np.sqrt(((ddim(4, 0, st, 60, 1)[:, None] - Z[None]) ** 2).sum(-1)).min(1).mean()), 2) for st in (1, 2, 3, 5, 10, 25, 50)}
print("steps(DDIM, 조건 없음)", steps_tab)
real_near = float(np.mean([np.sort(np.sqrt(((Z[i] - Z) ** 2).sum(-1)))[1] for i in range(len(Z))]))
real_div = float(np.mean([np.sqrt(((Z[y == c][:, None] - Z[y == c][None]) ** 2).sum(-1))[np.triu_indices((y == c).sum(), 1)].mean() for c in range(3)]))
r4 = lambda a: [[round(float(v), 4) for v in row] for row in np.atleast_2d(a)]
sd_ = den.state_dict()
D = dict(names=NAMES, words=WORDS, desc={k: v for k, v in DESC.items()}, sd=[round(float(v), 4) for v in SD],
         clf=dict(W=r4(clf.coef_), b=[round(float(v), 4) for v in clf.intercept_], acc=round(acc_clf, 4)),
         clip=dict(A=r4(clip.a.weight.detach().numpy()), a0=[round(float(v), 4) for v in clip.a.bias.detach().numpy()], TB=r4(TB), B=r4(clip.b.weight.detach().numpy()), b0=[round(float(v), 4) for v in clip.b.bias.detach().numpy()], acc=round(clip_acc, 4)),
         den=dict(E=r4(sd_["e.weight"].numpy()), W1=r4(sd_["l1.weight"].numpy()), b1=r4(sd_["l1.bias"].numpy())[0], W2=r4(sd_["l2.weight"].numpy()), b2=r4(sd_["l2.bias"].numpy())[0], W3=r4(sd_["l3.weight"].numpy()), b3=r4(sd_["l3.bias"].numpy())[0]),
         beta=[float(b) for b in beta], guidance=tab, steps=steps_tab, real_div=round(real_div, 2), real_near=round(real_near, 2))
open(os.path.join(ROOT, "assets", "js", "g2_data.js"), "w").write("/* 생성편 2 자료 — build/make_g2_data.py로 생성(얼굴 판별기 · 대조 학습 · 작은 잠재 확산 엔진의 가중치) */\nvar G2=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n")
torch.save(den.state_dict(), os.path.join(ROOT, "practice", "data", "g2_denoiser.pt")) if os.path.isdir(os.path.join(ROOT, "practice", "data")) else None
print("clf", acc_clf, "clip", clip_acc, "real_div", real_div, "real_near", real_near)
