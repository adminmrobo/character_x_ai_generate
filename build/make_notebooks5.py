"""생성편 5 실습 노트북 8개: python3 build/make_notebooks5.py → practice/g5_p1..8.ipynb"""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "build", "make_notebooks2.py"), encoding="utf-8").read()
ns = {"__file__": os.path.join(ROOT, "build", "make_notebooks2.py")}
exec(src.split("P = {")[0], ns)
nb, SETUP, RULE = ns["nb"], ns["SETUP"], ns["RULE"]
GEN = ("code", '''
# 세대 실험 — 엔진 = 얼굴 숫자 32개 공간의 가우스 혼합(무리 4개). 페이지(build/make_g5_data.py)와 같은 짜임
import warnings; warnings.filterwarnings("ignore")
from sklearn.mixture import GaussianMixture
N_ = 550; lo3, hi3 = Z[:, :3].min(0), Z[:, :3].max(0); SC3 = (hi3 - lo3).max()
def to3(X): return (X[:, :3] - (lo3 + hi3) / 2) / SC3 * 1.8
NOEUL = np.array([-0.8, -0.3, 0.2]); S0 = np.sqrt(np.trace(np.cov(Z.T)))
def stats(X):
    share = np.bincount(clf.predict(X), minlength=4) / len(X)
    return dict(spread=np.sqrt(np.trace(np.cov(X.T))) / S0, share=share.round(3), noeul=int((np.sqrt(((to3(X) - NOEUL) ** 2).sum(1)) < 0.3).sum()))
def run(keep=0.5, seed=0, fresh=0.0, human=0.0, explore=0.0, gens=20):
    r = np.random.default_rng(seed); X = Z.copy(); out = [stats(X)]
    for t in range(gens):
        gm = GaussianMixture(4, covariance_type="full", random_state=int(r.integers(1e9)), reg_covar=1e-3).fit(X)
        S, _ = gm.sample(int(N_ / keep)); S = S[r.permutation(len(S))]; order = np.argsort(-gm.score_samples(S))
        nk = int(round(N_ * (1 - fresh - explore))); nh = int(round(nk * human)); sel = list(order[:nk - nh]) + (list(order[::-1][:nh]) if nh else [])
        parts = [S[sel]]
        if fresh: parts.append(Z[r.choice(len(Z), int(round(N_ * fresh)), replace=False)])
        if explore:
            c = np.zeros(32); c[:3] = NOEUL / 1.8 * SC3 + (lo3 + hi3) / 2; parts.append(c + r.normal(0, 1, (int(round(N_ * explore)), 32)) * Z.std(0) * 0.25)
        X = np.vstack(parts); out.append(stats(X))
    return out, X
print("세대 실험 준비 끝 · 0세대 인물 비율", stats(Z)["share"])
''')
P = {
 1: ("자기 결과로 배우기", [("code", '''
for keep in (1.0, 0.5):
    out, X = run(keep); print(keep, "퍼짐", [round(o["spread"], 2) for o in out][::4], "· 20세대 인물 비율", out[-1]["share"])
show(list(X[:6]), [f"20세대 {k+1}" for k in range(6)])
''')]),
 2: ("규칙을 스스로 고치기", [("md", "페이지의 점검표 실험은 build/make_g5_data.py의 checklist_run과 같습니다. 여기서는 첫 세대만 직접 봅니다."), ("code", '''
D2 = np.sqrt(((Z[:, None] - Z[None]) ** 2).sum(-1)); np.fill_diagonal(D2, np.inf); REALN = D2.min(1).mean()
gm = GaussianMixture(4, covariance_type="full", random_state=0, reg_covar=1e-3).fit(Z); S, _ = gm.sample(1100)
br = np.array([fe.decode(s, mean, comp).mean() for s in S]); nr = np.sqrt(((S[:, None] - Z[None]) ** 2).sum(-1)).min(1)
F = np.c_[nr > 2 * REALN, clf.predict_proba(S).max(1) < 0.9, (br < 0.45) | (br > 0.75)]
print("항목별로 걸린 비율(깨짐 · 누구인지 불분명 · 밝기):", F.mean(0).round(3), "· 세 항목 통과율", round(float((~F.any(1)).mean()), 3))
print("가장 자주 걸리는 '깨짐'을 빼면 통과율", round(float((~F[:, 1:].any(1)).mean()), 3))
''')]),
 3: ("경로 의존 — 폴리아 항아리", [("code", '''
r = np.random.default_rng(1)
for k in range(6):
    red, blue = 1, 1
    for t in range(200):
        if r.random() < red / (red + blue): red += 1
        else: blue += 1
    print(f"항아리 {k+1}: 200번 뒤 빨강 비율 {red/(red+blue):.3f}")
print("첫 번에 빨강을 뽑은 뒤 다음 빨강 확률 =", 2 / 3)
''')]),
 4: ("퍼짐이 오그라든다", [("code", '''
r = np.random.default_rng(7); n_s = 10; V = []
for k in range(2000):
    m, v, path = 0.0, 1.0, [1.0]
    for t in range(20): xs = m + np.sqrt(v) * r.standard_normal(n_s); m, v = xs.mean(), xs.var(); path.append(v)
    V.append(path)
V = np.mean(V, 0); print("10세대 평균", round(V[10], 3), "· 계산값", round(0.9 ** 10, 3), "· 20세대", round(V[20], 3), round(0.9 ** 20, 3))
''')]),
 5: ("0편으로 돌아오다", [("code", '''
out, X = run(0.5); print("20세대 인물 비율", out[-1]["share"], "· 퍼짐", round(out[-1]["spread"], 3), "· 노을 자리 근처", out[-1]["noeul"])
show(list(X[:4]) + [M["sia"]], ["굳은 엔진 1", "2", "3", "4", "시아 평균 얼굴"])
''')]),
 6: ("다시 넓히기", [("code", '''
for fr, hu, ex in [(0, 0, 0), (0.3, 0, 0), (0, 0, 0.05), (0.1, 0.2, 0.05)]:
    out, X = run(0.5, 0, fr, hu, ex); print(fr, hu, ex, "→ 퍼짐", round(out[-1]["spread"], 3), "· 박사", out[-1]["share"][3], "· 노을 자리", out[-1]["noeul"])
''')]),
 7: ("매번의 고민", [("code", f'''
out, X = run(0.5, 0, 0.1, 0.2, 0.05); z = X[np.argmin(np.sqrt(((to3(X) - NOEUL) ** 2).sum(1)))]
fe.to_image(fe.decode(z, mean, comp), 256).save("g5_next_spot.png")
print("""Illustration, wide 16:9. Attach g5_next_spot.png. The lab's bulletin board with a recruitment poster that shows only a silhouette and the attached blurry face sketch as a hint; AbaBot stands proudly next to it holding a pin, everyone gathers around a map to discuss where the next character should stand.
{RULE}""")
''')]),
 8: ("연습장", [("code", '''
for keep in (0.7, 0.5, 0.3):
    out, _ = run(keep); sp = [o["spread"] for o in out]; st = next((k for k, v in enumerate(sp) if v < 0.8), None); print(keep, "붕괴가 시작되는 세대(퍼짐 < 80%)", st)
''')]),
}
for i, (t, cells) in P.items():
    head = ("md", f"# 생성편 5 · {i}부 — {t}\n캐릭터 × 인공지능 · 실습 노트북. 페이지: https://adminmrobo.github.io/character_x_ai_generate/05_self_improve/p{i}.html\n\n- Colab에서 위에서부터 실행하세요. CPU로 됩니다(20세대 한 번에 1분 안쪽).\n- 얼굴 엔진·판별기를 노트북에서 다시 만들고 씨앗 하나만 돌리므로 숫자가 페이지(씨앗 3개 평균)와 다를 수 있습니다.")
    json.dump(nb([head, SETUP, GEN] + cells), open(os.path.join(ROOT, "practice", f"g5_p{i}.ipynb"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
