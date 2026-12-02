# -*- coding: utf-8 -*-
"""생성편 0~5 꾸러미를 차례로 모두 돌린다. 이 파일과 gpt_images.py(최신판)를 생성편 폴더들이 있는 곳에 두고 실행한다.

  python run_all.py --dry-run            남은 장수와 어림 비용만
  python run_all.py --budget 60          모두 실행(쓴 돈이 60달러를 넘으면 멈춤, 다시 실행하면 이어서)
"""
import argparse, glob, os, shutil, subprocess, sys, csv

ap = argparse.ArgumentParser()
ap.add_argument("--budget", type=float, default=60)
ap.add_argument("--workers", type=int, default=3)
ap.add_argument("--quality", default="medium")
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()

here = os.path.dirname(os.path.abspath(__file__))
new = os.path.join(here, "gpt_images.py")
dirs = sorted(d for d in glob.glob(os.path.join(here, "*")) if os.path.isdir(d) and os.path.exists(os.path.join(d, "jobs.jsonl")))
if os.path.exists(os.path.join(here, "jobs.jsonl")):   # 꾸러미 폴더 안에서 바로 실행한 경우
    dirs = [here] + dirs
print("찾은 폴더:", ", ".join(os.path.basename(d) for d in dirs))


def spent(d):
    p = os.path.join(d, "log.csv")
    if not os.path.exists(p):
        return 0.0
    s = 0.0
    for r in csv.reader(open(p, encoding="utf-8-sig")):
        try:
            s += float(r[7])
        except (ValueError, IndexError):
            pass
    return s


for d in dirs:
    if os.path.exists(new) and os.path.abspath(d) != here:
        shutil.copy(new, os.path.join(d, "gpt_images.py"))   # 모든 폴더에 최신판을 넣는다
    total = sum(spent(x) for x in dirs)
    left = a.budget - total
    print(f"\n===== {os.path.basename(d)} · 지금까지 쓴 돈 약 ${total:.2f} · 남은 예산 ${left:.2f}")
    if left <= 0 and not a.dry_run:
        print("예산을 다 써서 멈춥니다. --budget을 늘려 다시 실행하면 이어서 만듭니다."); break
    cmd = [sys.executable, "gpt_images.py", ".", "--workers", str(a.workers), "--quality", a.quality]
    cmd += ["--dry-run"] if a.dry_run else ["--budget", f"{left:.2f}"]
    subprocess.run(cmd, cwd=d)

print("\n끝 · 총 쓴 돈 약 $%.2f" % sum(spent(x) for x in dirs))
print("각 폴더의 out 폴더를 zip으로 묶어 보내 주세요. 막힌 그림은 각 폴더의 log.csv에 있습니다.")
