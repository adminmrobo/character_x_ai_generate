"""G4 제작 에이전트 · 실제 작업 기록 분석: python3 build/analyze_logs.py g2=경로/log.csv g4=경로/log.csv g4redo=경로/log.csv ...
→ docs/measure/logs_summary.json

gpt_images.py 고리: 기본 문장 → (막히면) 짧은 판 → (사람이 보류하면) 재요청 꾸러미. 그림(키)마다
첫 시도 통과 여부를 세어 첫 시도 통과율 p를 내고, '두 번 안에 통과할 확률' 1 − (1 − p)² 예측과 실제(짧은 판까지) 통과율을 나란히 놓는다.
예측은 두 시도가 서로 무관하다고 가정한 어림값이다(짧은 판은 문장이 달라 실제로는 무관하지 않다)."""
import os, sys, csv, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
num = lambda v: float(v) if v not in ("", None) else 0.0
out = {}
allk = dict(keys=0, first=0, second=0, fail=0, blocked_rows=0, rows=0, cost=0.0, sec=0.0)
for arg in sys.argv[1:]:
    ep, path = arg.split("=", 1)
    L = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    by = {}
    for r in L:
        if r["결과"] in ("있음", "건너뜀"):
            continue
        by.setdefault(r["키"], []).append(r)
    first = sum(1 for v in by.values() if v[0]["결과"] == "완료" and v[0]["프롬프트"] == "기본")
    second = sum(1 for v in by.values() if not (v[0]["결과"] == "완료" and v[0]["프롬프트"] == "기본") and any(x["결과"] == "완료" for x in v))
    n = len(by); p = first / n if n else 0
    out[ep] = dict(keys=n, first_pass=round(p, 3), pass_within_2=round((first + second) / n, 3) if n else 0, predicted_within_2=round(1 - (1 - p) ** 2, 3),
                   blocked_rows=sum(r["결과"] == "막힘" for r in L), error_rows=sum(r["결과"] == "오류" for r in L),
                   seconds=round(sum(num(r["걸린 초"]) for r in L), 1), cost=round(sum(num(r["어림 비용($)"]) for r in L), 2))
    for k, v in (("keys", n), ("first", first), ("second", second), ("fail", n - first - second), ("blocked_rows", out[ep]["blocked_rows"]), ("rows", len(L)),
                 ("cost", out[ep]["cost"]), ("sec", out[ep]["seconds"])):
        allk[k] += v
if allk["keys"]:
    p = allk["first"] / allk["keys"]
    out["all"] = dict(keys=allk["keys"], first_pass=round(p, 3), pass_within_2=round((allk["first"] + allk["second"]) / allk["keys"], 3),
                      predicted_within_2=round(1 - (1 - p) ** 2, 3), failed=allk["fail"], blocked_rows=allk["blocked_rows"], cost=round(allk["cost"], 2), seconds=round(allk["sec"], 1))
os.makedirs(os.path.join(ROOT, "docs", "measure"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "docs", "measure", "logs_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
