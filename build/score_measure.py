"""측정 1회차 채점: python3 build/score_measure.py <받은 폴더(out/ 과 log.csv가 든 곳)>
→ docs/measure/r1/scores.csv · summary.json

E1 참고 그림 조건: 조건마다 ① 닮음(요청 인물의 판별기 확률, 가장 큰 얼굴 기준) · 맞힘 비율 · 얼굴을 찾은 비율 · ③ 다양성(같은 조건 그림끼리 얼굴 숫자 평균 거리)
E2 n장 뽑아 고르기: E1 '참고 2장' 8장에서 n장을 뽑아 닮음 점수가 가장 높은 한 장을 고른다. 모든 n장 묶음의 평균(빠짐없이 센다)
E3 되먹이기: 세대마다 닮음 · 0세대 얼굴에서 떨어진 거리 · 맞힘. 비교 기준: 되먹이지 않고 매번 기준 그림에서 그린 E1 '참고 2장'의 퍼짐
⑤ 비용: log.csv의 완료·막힘·오류 수, 걸린 초, 어림 비용"""
import os, sys, csv, json, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import judge2

SRC = sys.argv[1]
OUTD = os.path.join(ROOT, "docs", "measure", "r1"); os.makedirs(OUTD, exist_ok=True)
jobs = [json.loads(l) for l in open(os.path.join(OUTD, "jobs.jsonl"), encoding="utf-8") if l.strip()]
J = judge2.Judge()
NAMES = judge2.NAMES

rows = {}
for j in jobs:
    p = os.path.join(SRC, "out", j["key"] + ".webp")
    if not os.path.exists(p):
        continue
    fs = J.faces(p)
    big = max(fs, key=lambda f: (f["box"][2] - f["box"][0]) * (f["box"][3] - f["box"][1])) if fs else None
    k = NAMES.index(j["char"])
    rows[j["key"]] = dict(key=j["key"], exp=j["exp"], char=j["char"], cond=j["cond"], rep=j["rep"], n_faces=len(fs),
                          score=round(float(big["probs"][k]), 4) if big else 0.0, who=big["who"] if big else "", hit=int(bool(big) and big["who"] == j["char"]),
                          f=big["f"] if big is not None else None)
with open(os.path.join(OUTD, "scores.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["key", "exp", "char", "cond", "rep", "n_faces", "score", "who", "hit"]); w.writeheader()
    for r in rows.values():
        w.writerow({k: v for k, v in r.items() if k != "f"})


def spread(rs):
    F = [r["f"] for r in rs if r["f"] is not None]
    if len(F) < 2:
        return None
    F = np.array(F)
    return round(float(np.mean([np.linalg.norm(a - b) for a, b in itertools.combinations(F, 2)])), 3)


S = dict(n_scored=len(rows), n_jobs=len(jobs), judge_train=J.n_train)
# E1
E1 = {}
for c in ["all"] + judge2.NAMES[:3]:
    for cond in ("refs0", "refs1", "refs2"):
        rs = [r for r in rows.values() if r["exp"] == "E1" and r["cond"] == cond and (c == "all" or r["char"] == c)]
        if rs:
            E1.setdefault(c, {})[cond] = dict(n=len(rs), found=round(np.mean([r["n_faces"] > 0 for r in rs]), 3), hit=round(np.mean([r["hit"] for r in rs]), 3),
                                              score=round(float(np.mean([r["score"] for r in rs])), 3), spread=spread(rs) if c != "all" else None)
S["E1"] = E1
# E2
E2 = {}
for c in judge2.NAMES[:3]:
    sc = [r for r in rows.values() if r["exp"] == "E1" and r["cond"] == "refs2" and r["char"] == c]
    for n in (1, 2, 4, 8):
        if len(sc) >= n:
            picks = [max(g, key=lambda r: r["score"]) for g in itertools.combinations(sc, n)]
            E2.setdefault(n, []).append((np.mean([p["score"] for p in picks]), np.mean([p["hit"] for p in picks])))
S["E2"] = {n: dict(score=round(float(np.mean([a for a, _ in v])), 3), hit=round(float(np.mean([b for _, b in v])), 3), calls=n) for n, v in E2.items()}
# E3
E3 = {}
for g in range(0, 11):
    rs = []
    for c in judge2.NAMES[:3]:
        for ch in (1, 2):
            key = f"e1_{c}_r2_{ch:02d}" if g == 0 else f"e3_{c}_c{ch}_g{g:02d}"
            g0 = rows.get(f"e1_{c}_r2_{ch:02d}")
            r = rows.get(key)
            if r:
                d = float(np.linalg.norm(r["f"] - g0["f"])) if (r["f"] is not None and g0 and g0["f"] is not None) else None
                rs.append((r, d))
    if rs:
        ds = [d for _, d in rs if d is not None]
        E3[g] = dict(n=len(rs), score=round(float(np.mean([r["score"] for r, _ in rs])), 3), hit=round(float(np.mean([r["hit"] for r, _ in rs])), 3),
                     drift=round(float(np.mean(ds)), 3) if ds else None)
S["E3"] = E3
S["E3_reference_spread"] = {c: E1.get(c, {}).get("refs2", {}).get("spread") for c in judge2.NAMES[:3]}
# 비용
lp = os.path.join(SRC, "log.csv")
if os.path.exists(lp):
    L = list(csv.DictReader(open(lp, encoding="utf-8-sig")))
    num = lambda v: float(v) if v not in ("", None) else 0.0
    S["log"] = dict(rows=len(L), done=sum(r["결과"] == "완료" for r in L), blocked=sum(r["결과"] == "막힘" for r in L), error=sum(r["결과"] == "오류" for r in L),
                    soft_retry=sum(r["결과"] == "완료" and r["프롬프트"] == "짧은 판" for r in L),
                    seconds=round(sum(num(r["걸린 초"]) for r in L), 1), cost=round(sum(num(r["어림 비용($)"]) for r in L), 2))
json.dump(S, open(os.path.join(OUTD, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
print(json.dumps(S, ensure_ascii=False, indent=1, default=float))
