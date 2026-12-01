"""생성편 4 실습 노트북 8개: python3 build/make_notebooks4.py → practice/g4_p1..8.ipynb"""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "build", "make_notebooks2.py"), encoding="utf-8").read()
ns = {"__file__": os.path.join(ROOT, "build", "make_notebooks2.py")}
exec(src.split("P = {")[0], ns)
nb, SETUP, RULE = ns["nb"], ns["SETUP"], ns["RULE"]
AGENT = ("code", '''
# 작은 제작 에이전트 — 페이지(g4_scenes.js)와 같은 계산
def bright(z): return float(fe.decode(np.asarray(z), mean, comp).mean())
D2 = np.sqrt(((Z[:, None] - Z[None]) ** 2).sum(-1)); np.fill_diagonal(D2, np.inf); REALN = float(D2.min(1).mean())
def near_idx(z): d = ((Z - z) ** 2).sum(1); return float(np.sqrt(d.min())), int(d.argmin())
def near_mean(z): return min((float(np.linalg.norm(z - M[c])), c) for c in NAMES)
lo, hi = Z[:, :3].min(0), Z[:, :3].max(0); SC = (hi - lo).max(); P3 = (Z[:, :3] - (lo + hi) / 2) / SC * 1.8
def spots():                                       # 생성 1과 같은 빈 자리 찾기
    out = []
    for x in np.arange(-0.8, 0.81, 0.1):
        for y in np.arange(-0.8, 0.81, 0.1):
            for w in np.arange(-0.8, 0.81, 0.1):
                p = np.array([x, y, w]); d = ((P3 - p) ** 2).sum(1); nn = np.sqrt(d.min())
                if 0.12 <= nn <= 0.3: out.append((np.exp(-d / (2 * 0.18 ** 2)).mean(), p))
    return [p for _, p in sorted(out, key=lambda t: t[0])]
SPOTS = spots(); PICK = [0]                      # 0 = 노을 자리(생성 1), 1 = 노을 자리에서 0.4 넘게 떨어진 새 알바 자리, 2 = 다음 알바 자리
for i in range(1, len(SPOTS)):
    if len(PICK) < 3 and all(np.linalg.norm(SPOTS[i] - SPOTS[j]) >= 0.4 for j in PICK): PICK.append(i)
def spot(k): z = np.zeros(32); z[:3] = SPOTS[PICK[k]] / 1.8 * SC + (lo + hi) / 2; return z
TONES = {"dark": (0.40, 0.50), "mid": (0.50, 0.60), "bright": (0.60, 0.70)}
def variants(z, a): return [z + s * a * SD[j] * np.eye(32)[j] for j, s in ((4, 1), (5, 1), (4, -1))]
def check(z, a, tone, crit="ABCD"):
    f = []
    if "A" in crit and near_idx(z)[0] > 2 * REALN: f.append("A")              # 깨짐
    if "B" in crit and near_mean(z)[0] < 15: f.append("B")                     # 기존 인물과 겹침
    lo_, hi_ = TONES[tone]
    if "C" in crit and not (lo_ <= bright(z) <= hi_): f.append("C")            # 공고의 머리 톤
    if "D" in crit and any(near_idx(v)[0] > 2 * REALN or near_mean(v)[0] < 15 for v in variants(z, a)): f.append("D")   # 표정 시트
    return f
def fix_one(z, a, fl, tone):
    z = z.copy()
    if fl == "A": j = near_idx(z)[1]; z += 0.3 * (Z[j] - z)
    elif fl == "B": c = near_mean(z)[1]; v = z - M[c]; z += v / np.linalg.norm(v) * 3
    elif fl == "C": z[0] += (0.5 if bright(z) < TONES[tone][0] else -0.5) * SD[0]
    elif fl == "D": a *= 0.7
    return z, a
def agent(tone="bright", maxr=12, mode="one", crit="ABCD", start=None, budget=10**9):
    z = (spot(1) if start is None else start).copy(); a = 1.0; calls = 0; log = []
    for r in range(maxr + 1):
        if calls >= budget: break
        f = check(z, a, tone, crit); calls += 1; log.append(f)
        if not f: return dict(ok=True, rounds=r, calls=calls, z=z, a=a, log=log)
        if r == maxr: break
        for fl in (f if mode == "all" else f[:1]):
            if calls >= budget: break
            z, a = fix_one(z, a, fl, tone); calls += 1
    return dict(ok=False, rounds=r, calls=calls, z=z, a=a, log=log)
print("실제 얼굴끼리 평균 가장 가까운 거리", round(REALN, 2), "· 새 빈 자리 초안의 검수:", check(spot(1), 1.0, "bright"))
''')
P = {
 1: ("일 쪼개기", [("code", '''
for t in TONES: R = agent(t); print(t, "통과" if R["ok"] else "멈춤", R["rounds"], "번 · 남은 문제", R["log"][-1])
R = agent(start=np.zeros(32)); print("빈 자리 없이 평균 얼굴에서:", "통과" if R["ok"] else "멈춤", R["log"][-1])
''')]),
 2: ("도구 부르기", [("code", '''
s0 = spot(1); c = near_mean(s0)[1]
print("얼굴 엔진(빈 자리 초안):", check(s0, 1, "bright"))
print("조건부 엔진(" + c + " 이름표 + 개성):", check(M[c] + 0.3 * (s0 - M[c]), 1, "bright"))
R = agent(maxr=20); print("고치는 화가로 고친 뒤:", check(R["z"], R["a"], "bright"), R["rounds"], "번")
show([s0, M[c] + 0.3 * (s0 - M[c]), R["z"]], ["얼굴 엔진", "조건부 엔진", "고친 뒤"])
''')]),
 3: ("그리고 보고 고친다", [("code", '''
for mode in ("one", "all"):
    R = agent("bright", 12, mode); print(mode, R["ok"], R["rounds"], "번 · 호출", R["calls"], "· 표정 폭", round(R["a"], 2)); print("  ", R["log"])
R = agent(maxr=20); show([R["z"]] + variants(R["z"], R["a"]), ["얼굴", "웃음", "놀람", "차분"])
''')]),
 4: ("기억 — 설정집", [("code", '''
R = agent(maxr=20)
for fresh in (True, False):
    store = {**{c + " 설정집": (M[c], 1) for c in NAMES}, "알바 설정집": ((R["z"], R["a"]) if fresh else (spot(1), 1))}
    name, (z, a) = min(store.items(), key=lambda kv: np.linalg.norm(R["z"] - kv[1][0]))
    print("최신" if fresh else "낡음", "→ 꺼낸 설정집:", name, "· 검수", check(z, a, "bright"))
''')]),
 5: ("검수 에이전트와 주고받기", [("code", '''
mine = agent(maxr=20, crit="BC"); ext = check(mine["z"], mine["a"], "bright"); print("자기 점검(B·C) 통과", mine["rounds"], "번 → 분류 4 검수:", ext)
z, a, k = mine["z"], mine["a"], 0
while ext: z, a = fix_one(z, a, ext[0], "bright"); ext = check(z, a, "bright"); k += 1
print("고칠 점을 받아", k, "번 더 고쳐 통과")
''')]),
 6: ("나눠 맡기", [("code", '''
R = agent(maxr=20)
for team in (1, 2, 4, 6): msgs = 0 if team == 1 else R["rounds"] * (team - 1) + (team - 1); print(f"맡은 수 {team}: 문서 {msgs}장 · 걸린 시간(예시값) {R['calls'] + 3 * msgs}")
''')]),
 7: ("사람이 승인하는 곳", [("code", '''
for b_ in (15, 20): R = agent(maxr=30, budget=b_); print("호출 한도", b_, "→", "통과" if R["ok"] else "멈춤", R["calls"])
R2 = agent("mid", 30, start=spot(2)); print("다음 알바(중간 톤 머리):", R2["rounds"], "번 고쳐 통과" if R2["ok"] else "멈춤")
'''), ("code", f'''
R = agent(maxr=20); fe.to_image(fe.decode(R["z"], mean, comp), 256).save("g4_new_parttimer.png")
print("""Character design sheet, wide 16:9. Attach g4_new_parttimer.png. Design the lab's NEW one-day part-timer: an adult woman in her twenties with light apricot hair and violet eyes, clearly different from Haru, Sia and Moa. Front, side and three expressions (smile, surprise, calm) on white.
{RULE}""")
''')]),
 8: ("연습장", [("code", '''
for mode in ("one", "all"):
    for L in (6, 8, 12):
        R = agent("bright", L, mode); print(mode, L, "통과" if R["ok"] else "멈춤", "· 표정 폭", round(R["a"], 2), "· 호출", R["calls"], "← 합격" if R["ok"] and R["a"] >= 0.5 and R["calls"] <= 25 else "")
''')]),
}
for i, (t, cells) in P.items():
    head = ("md", f"# 생성편 4 · {i}부 — {t}\n캐릭터 × 인공지능 · 실습 노트북. 페이지: https://adminmrobo.github.io/character_x_ai_generate/04_agent/p{i}.html\n\n- Colab에서 위에서부터 실행하세요. 언어 모델 없이, 정해진 흐름과 생성 0~3 엔진만으로 돕니다.\n- 얼굴 엔진을 노트북에서 다시 만들므로 숫자가 페이지와 조금 다를 수 있습니다.")
    json.dump(nb([head, SETUP, AGENT] + cells), open(os.path.join(ROOT, "practice", f"g4_p{i}.ipynb"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
