"""생성편 5 자료: python3 build/make_g5_data.py → assets/js/g5_data.js
자기 그림 되먹이기 세대 실험(빌드 때 실행). 엔진 = 얼굴 숫자 32개 공간의 가우스 혼합(무리 4개, 생성 1 얼굴 엔진의 숫자 위).
세대마다: 지금 자료로 엔진을 맞춤 → 얼굴을 (550 ÷ 남길 비율)장 뽑음 → 엔진이 보기에 그럴듯한(가능도가 높은) 얼굴만 550장 남김 → 다음 세대 자료.
처방: 새 자료(실제 얼굴 550장에서 무작위로) 섞기, 사람이 고르기(남길 얼굴 일부를 가능도가 낮은 드문 얼굴로), 빈 곳 탐험(노을 자리 근처 얼굴 5%).
2부 점검표: 깨짐 없음 · 누구인지 분명 · 밝기 범위. 세대마다 가장 자주 걸리는 항목(30% 넘게)을 스스로 빼고, 남은 항목을 통과한 얼굴만 자료로 쓴다."""
import os, json, base64
import numpy as np, warnings
from sklearn.mixture import GaussianMixture
warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HOME = os.path.dirname(ROOT)
g = json.loads(open(os.path.join(ROOT, "assets/js/g2_data.js")).read().split("var G2=", 1)[1].rstrip().rstrip(";"))
f = json.loads(open(os.path.join(ROOT, "assets/js/face_engine_data.js")).read().split("var FACE_RAW=", 1)[1].rstrip().rstrip(";"))
Z = np.array(f["codes"], float); LAB = np.array(f["lab"]); W = np.array(g["clf"]["W"]); bb = np.array(g["clf"]["b"]); K = 32; N = 550; GENS = 20
DIM = f["N"] * f["N"] * 3; MU = np.frombuffer(base64.b64decode(f["mean"]), np.uint8) / 255.0
COMP = np.frombuffer(base64.b64decode(f["comp"]), np.int8).reshape(K, DIM) * np.array(f["sc"])[:, None]
def probs(X): s = X @ W.T + bb; s -= s.max(1, keepdims=True); e = np.exp(s); return e / e.sum(1, keepdims=True)
def bright(X): return (MU[None] + X @ COMP).mean(1)
lo, hi = Z[:, :3].min(0), Z[:, :3].max(0); SC = (hi - lo).max()
def to3(X): return (X[:, :3] - (lo + hi) / 2) / SC * 1.8
def from3(p): return p / 1.8 * SC + (lo + hi) / 2
P3 = to3(Z); NOEUL = np.array([-0.8, -0.3, 0.2]); S0 = np.sqrt(np.trace(np.cov(Z.T)))
D2 = np.sqrt(((Z[:, None] - Z[None]) ** 2).sum(-1)); np.fill_diagonal(D2, np.inf); REALN = D2.min(1).mean()
def near_real(X): return np.sqrt(((X[:, None] - Z[None]) ** 2).sum(-1)).min(1)
def stats(X):
    pr = probs(X); share = np.bincount(pr.argmax(1), minlength=4) / len(X)
    return dict(spread=round(float(np.sqrt(np.trace(np.cov(X.T))) / S0), 4), share=np.round(share, 4).tolist(), noeul=int((np.sqrt(((to3(X) - NOEUL) ** 2).sum(1)) < 0.3).sum()),
                conf=round(float(pr.max(1).mean()), 4), nreal=round(float(near_real(X).mean()), 3))
def run(keep=0.5, seed=0, fresh=0.0, human=0.0, explore=0.0, keep_pts=False):
    r = np.random.default_rng(seed); X = Z.copy(); out = [stats(X)]; pts = [to3(X[::5]).round(3).tolist()] if keep_pts else None; faces = [X[[0, 100, 200, 300, 400, 500]].round(3).tolist()] if keep_pts else None
    for t in range(GENS):
        gm = GaussianMixture(4, covariance_type="full", random_state=int(r.integers(1e9)), reg_covar=1e-3).fit(X)
        S, _ = gm.sample(int(N / keep)); S = S[r.permutation(len(S))]; order = np.argsort(-gm.score_samples(S))
        nk = int(round(N * (1 - fresh - explore))); nh = int(round(nk * human)); sel = list(order[:nk - nh]) + (list(order[::-1][:nh]) if nh else [])
        parts = [S[sel]]
        if fresh: parts.append(Z[r.choice(len(Z), int(round(N * fresh)), replace=False)])
        if explore:
            c = np.zeros(K); c[:3] = from3(NOEUL); parts.append(c + r.normal(0, 1, (int(round(N * explore)), K)) * Z.std(0) * 0.25)
        X = np.vstack(parts); out.append(stats(X))
        if keep_pts: pts.append(to3(X[::5]).round(3).tolist()); faces.append(X[r.choice(len(X), 6, replace=False)].round(3).tolist())
    return out, pts, faces
def avg(runs):
    return [dict(spread=round(float(np.mean([R[k]["spread"] for R in runs])), 4), share=np.round(np.mean([R[k]["share"] for R in runs], 0), 4).tolist(),
                 noeul=round(float(np.mean([R[k]["noeul"] for R in runs])), 1), conf=round(float(np.mean([R[k]["conf"] for R in runs])), 4), nreal=round(float(np.mean([R[k]["nreal"] for R in runs])), 3)) for k in range(GENS + 1)]
def spots():
    out = []
    for x in np.arange(-0.8, 0.81, 0.1):
        for y in np.arange(-0.8, 0.81, 0.1):
            for w in np.arange(-0.8, 0.81, 0.1):
                pp = np.array([x, y, w]); d = ((P3 - pp) ** 2).sum(1); nn = np.sqrt(d.min())
                if 0.12 <= nn <= 0.3: out.append((np.exp(-d / (2 * 0.18 ** 2)).mean(), pp))
    return [pp for _, pp in sorted(out, key=lambda t: t[0])]
SP = spots(); ALBA = next(pp for pp in SP[1:] if np.linalg.norm(pp - SP[0]) >= 0.4)   # 생성 4 새 알바 자리
OUT = dict(alba=np.round(ALBA, 2).tolist(), keeps=[1, 0.7, 0.5, 0.3], sweep={}, presc={}, fresh=[0, 0.1, 0.3, 0.5], human=[0, 0.2], explore=[0, 0.05], noeul=NOEUL.tolist(), realn=round(float(REALN), 3), seeds={})
for kp in OUT["keeps"]:
    R = [run(kp, s, keep_pts=(s == 0)) for s in range(3)]
    KK = "1" if kp == 1.0 else str(kp)
    OUT["sweep"][KK] = dict(avg=avg([x[0] for x in R]), pts=R[0][1], faces=R[0][2], final_share=[x[0][-1]["share"] for x in R])
    print("keep", kp, [x["spread"] for x in OUT["sweep"][KK]["avg"]][::4], OUT["sweep"][KK]["final_share"])
# 같은 출발, 다른 결말: 남길 비율 0.5, 씨앗 8개의 20세대 뒤 인물 비율
OUT["seeds"] = [run(0.5, s)[0][-1]["share"] for s in range(8)]
print("seeds", OUT["seeds"])
for fr in OUT["fresh"]:
    for hu in OUT["human"]:
        for ex in OUT["explore"]:
            R = [run(0.5, s, fr, hu, ex, keep_pts=(s == 0)) for s in range(3)]
            OUT["presc"][f"{fr}_{hu}_{ex}"] = dict(avg=avg([x[0] for x in R]), pts=R[0][1][-1], faces=R[0][2][-1])
            a = OUT["presc"][f"{fr}_{hu}_{ex}"]["avg"][-1]; print("presc", fr, hu, ex, a["spread"], a["share"][3], a["noeul"])
# 2부: 점검표를 스스로 고치기
def checklist_run(seed=0):
    r = np.random.default_rng(seed); X = Z.copy(); items = ["깨짐 없음", "누구인지 분명", "밝기 범위"]; active = [0, 1, 2]; H = []
    def fails(S):
        return np.c_[near_real(S) > 2 * REALN, probs(S).max(1) < 0.9, (bright(S) < 0.45) | (bright(S) > 0.75)]
    for t in range(GENS + 1):
        gm = GaussianMixture(4, covariance_type="full", random_state=int(r.integers(1e9)), reg_covar=1e-3).fit(X)
        S, _ = gm.sample(2 * N); F = fails(S); fr = F.mean(0)
        own = ~F[:, active].any(1) if active else np.ones(len(S), bool); full = ~F.any(1)
        H.append(dict(active=[items[a] for a in active], own=round(float(own.mean()), 3), full=round(float(full.mean()), 3), fail=np.round(fr, 3).tolist(), nreal=round(float(near_real(S[:200]).mean()), 2)))
        if t == GENS: break
        if active:
            worst = max(active, key=lambda a: fr[a])
            if fr[worst] > 0.3: active = [a for a in active if a != worst]
        keepS = S[own][:N] if own.sum() >= 50 else S[:N]; X = keepS
    return H
OUT["checklist"] = checklist_run(0)
for h in OUT["checklist"][::4]: print(h)
# 7부: 분류 5와 나란히 — 분류편 자료에서 처방 없음/세 처방의 10세대 결과를 가져온다
try:
    C5 = json.loads(open(os.path.join(HOME, "character_x_ai_classify/assets/js/c5_data.js")).read().split("var C5=", 1)[1].rstrip().rstrip(";"))
    OUT["c5"] = dict(none=[x["acc"] for x in C5["presc"]["0_0_0"]], fix=[x["acc"] for x in C5["presc"]["5_5_5"]], none_doc=[x["rec"][3] for x in C5["presc"]["0_0_0"]], fix_doc=[x["rec"][3] for x in C5["presc"]["5_5_5"]])
except Exception as e:
    print("C5 자료 없음", e)
open(os.path.join(ROOT, "assets/js/g5_data.js"), "w").write("/* 생성편 5 자료 — build/make_g5_data.py로 생성(자기 그림 되먹이기 세대 실험) */\nvar G5=" + json.dumps(OUT, ensure_ascii=False, separators=(",", ":")) + ";\n")
