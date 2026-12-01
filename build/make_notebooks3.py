"""생성편 3 실습 노트북 8개: python3 build/make_notebooks3.py → practice/g3_p1..8.ipynb"""
import os, json, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "build", "make_notebooks2.py"), encoding="utf-8").read()
ns = {"__file__": os.path.join(ROOT, "build", "make_notebooks2.py")}
exec(src.split("P = {")[0], ns)
nb, SETUP, RULE = ns["nb"], ns["SETUP"], ns["RULE"]
TOOLS = ("code", '''
# 화가 도구: 행동 = 앞 8축 중 하나를 +/− 반 걸음(그 축 표준편차의 0.5배)
def pr(z): return clf.predict_proba(np.atleast_2d(z))[:, 0]           # 보상: 판별기가 보는 '하루' 확률
def logit(z): return (np.atleast_2d(z) @ clf.coef_[0] + clf.intercept_[0])
def margin(z): p = clf.predict_proba(np.atleast_2d(z))[0]; return float(np.log(p[0] + 1e-300) - np.log(p[1:].max() + 1e-300))   # 하루 쪽 여유
ACTS = [(j, s) for j in range(8) for s in (1, -1)]
def step(z, a, size=0.5): z = z.copy(); j, s = a; z[j] += s * size * SD[j]; return z
def nearreal(z): return float(np.sqrt(((Z - z) ** 2).sum(1)).min())
D = np.sqrt(((Z[:, None] - Z[None]) ** 2).sum(-1)); np.fill_diagonal(D, np.inf); REAL_NEAR = float(D.min(1).mean())
def greedy(z0, n, reward, size=0.5):
    z = z0.copy(); path = [z]
    for _ in range(n):
        z = max((step(z, a, size) for a in ACTS), key=reward); path.append(z)
    return path
sia = np.where(lab == "sia")[0]; moa = np.where(lab == "moa")[0]; haru = np.where(lab == "haru")[0]
print("실제 얼굴끼리 평균 가장 가까운 거리", round(REAL_NEAR, 2))
''')
P = {
 1: ("상태 · 행동 · 보상", [("code", '''
z0 = Z[sia[3]]; path = greedy(z0, 8, margin)   # 확률이 0에 붙어 있을 때도 차이가 보이도록 하루 쪽 여유로 비교
for k, z in enumerate(path): print(f"{k}걸음 보상 {pr(z)[0]:.3f} · 원래에서 {np.linalg.norm(z - z0):.2f}")
show(path[::2], [f"{k}걸음" for k in range(0, 9, 2)])
''')]),
 2: ("탐험과 활용", [("code", '''
LEV = {"큰 걸음(앞 3축)": (range(3), 1.0), "작은 걸음(4~8축)": (range(3, 8), 0.5), "무작위 섞기(32축)": (range(32), 0.3)}
def bandit(eps, n, seed, z0):
    r = np.random.default_rng(seed); z = z0.copy(); names = list(LEV); tries = np.zeros(3); wins = np.zeros(3)
    for _ in range(n):
        k = r.integers(3) if (r.random() < eps or tries.min() == 0) else int(np.argmax(wins / np.maximum(tries, 1)))
        axes, size = LEV[names[k]]; j = r.choice(list(axes)); c = z.copy(); c[j] += r.choice([-1, 1]) * size * SD[j]
        tries[k] += 1
        if logit(c)[0] > logit(z)[0]: z = c; wins[k] += 1
    return z, tries, wins
for eps in (0, 0.1, 0.3):
    s = np.mean([pr(bandit(eps, 25, sd, Z[sia[5]])[0])[0] for sd in range(1, 6)]); print(f"ε={eps}: 25번 뒤 평균 하루 점수 {s:.3f}")
''')]),
 3: ("나중 보상", [("code", '''
for g in (0.9, 0.5):
    print(f"γ={g}:", [round(10 * g ** k, 2) for k in range(6)])
''')]),
 4: ("Q-러닝 일 순서", [("code", '''
JOBS = ["외곽", "색", "표정"]; r = np.random.default_rng(0); Q = {}
def reward(done, a):
    if a == 1 and 0 not in done: return 1
    if a == 2 and 1 not in done: return 1
    return 3
for ep in range(30):
    done = ()
    while len(done) < 3:
        left = [a for a in range(3) if a not in done]; q = {a: Q.get((done, a), 0) for a in left}
        a = r.choice(left) if r.random() < 0.3 else max(q, key=q.get)
        nd = tuple(sorted(done + (a,))); rw = reward(done, a); nxt = max([Q.get((nd, b), 0) for b in range(3) if b not in nd], default=0)
        Q[(done, a)] = q[a] + 0.2 * (rw + 0.9 * nxt - q[a]); done = nd
print("처음 상태 Q:", {JOBS[a]: round(Q.get(((), a), 0), 2) for a in range(3)})
''')]),
 5: ("선호를 보상으로", [("code", '''
F = np.c_[pr(Z), Z[:, 0] / SD[0]]                      # 특징: 하루다움, 밝기(첫 축)
r = np.random.default_rng(1); TASTE = {"X1": [3, 2], "X2": [3, -2], "X3": [0.5, 4]}   # 숨은 취향(예시값)
for who, w in TASTE.items():
    i, j = r.integers(0, len(Z), (2, 120)); d = F[i] - F[j]; pick = (r.random(120) < 1 / (1 + np.exp(-(d @ w)))).astype(int)
    bt = LogisticRegression(fit_intercept=False).fit(np.r_[d, -d], np.r_[pick, 1 - pick])
    print(who, "배운 무게", np.round(bt.coef_[0], 2), "· 같은 쪽 고른 쌍", int(((d @ bt.coef_[0] > 0) == pick).sum()), "/ 120")
''')]),
 6: ("보상 해킹", [("code", '''
z0 = Z[moa[2]]; path = greedy(z0, 10, lambda z: logit(z)[0], size=1)
for k in (0, 2, 5, 10): print(f"{k}걸음 점수 {pr(path[k])[0]:.3f} · 가장 가까운 실제 얼굴까지 {nearreal(path[k]):.1f}")
show([path[k] for k in (0, 2, 5, 10)], ["0", "2", "5", "10걸음"])
''')]),
 7: ("벌점", [("code", '''
z0 = Z[moa[2]]
for lam in (0, 0.2, 1):
    zf = greedy(z0, 20, lambda z: np.log(pr(z)[0] + 1e-12) - lam * np.linalg.norm(z - z0))[-1]
    print(f"λ={lam}: 점수 {pr(zf)[0]:.3f} · 원래에서 {np.linalg.norm(zf - z0):.1f} · 실제 얼굴까지 {nearreal(zf):.1f}")
'''), ("code", f'''
zf = greedy(Z[moa[2]], 20, lambda z: np.log(pr(z)[0] + 1e-12) - 0.2 * np.linalg.norm(z - Z[moa[2]]))[-1]
fe.to_image(fe.decode(zf, mean, comp), 256).save("g3_fixed.png")
print("""Illustration, square 1:1. Attach g3_fixed.png and Haru's reference sheet. A tiny painter nudged a face toward 'Haru' with a penalty for drifting too far. Finish it as a clean anime portrait of Haru, keeping the head angle.
{RULE}""")
''')]),
 8: ("연습장", [("code", '''
z = Z[sia[3]].copy(); used = 0
for _ in range(5):
    if pr(z)[0] >= 0.9: break
    z = max((step(z, a, 1.0) for a in ACTS), key=margin); used += 1
print("고치기 연습대:", used, "걸음 →", round(float(pr(z)[0]), 3))
hack = [greedy(Z[moa[2 + 7 * k]], 20, lambda c: logit(c)[0], size=1.5)[-1] for k in range(3)]
print("해킹 얼굴의 실제 얼굴까지 거리:", [round(nearreal(h), 1) for h in hack], "· 기준(두 배)", round(2 * REAL_NEAR, 1))
''')]),
}
for i, (t, cells) in P.items():
    head = ("md", f"# 생성편 3 · {i}부 — {t}\n캐릭터 × 인공지능 · 실습 노트북. 페이지: https://adminmrobo.github.io/character_x_ai_generate/03_reinforcement/p{i}.html\n\n- Colab에서 위에서부터 실행하세요. GPU 없이 CPU로 됩니다.\n- 행동 집합·걸음 크기는 페이지와 같지만 판별기를 노트북에서 다시 학습하므로 숫자가 조금 다를 수 있습니다.")
    json.dump(nb([head, SETUP, TOOLS] + cells), open(os.path.join(ROOT, "practice", f"g3_p{i}.ipynb"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
