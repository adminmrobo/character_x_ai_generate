# -*- coding: utf-8 -*-
"""측정 1회차 작업 꾸러미: python3 build/make_measure_jobs.py → docs/measure/r1/jobs.jsonl + 저장소 밖 zip
이 그림들은 본문에 싣지 않는다. 채점표(build/score_measure.py)로 재어 표와 그래프만 싣는다.

실험(모두 가슴 위 초상 한 장, 흰 바탕, 인물 하루·시아·모아 — 박사는 판별기가 배운 얼굴이 적어 뺀다)
- E1 참고 그림 조건(생성 1·2): 참고 그림 0장(글만) 6장 · 1장(애니풍 기준 전신) 6장 · 2장(기준 전신 + 설정 시트) 8장
- E2 n장 뽑아 고르기(생성 3): E1의 '2장' 8장을 그대로 쓴다. 판별기 점수를 보상으로 n = 1·2·4·8장 중 가장 높은 것을 고르는 일을
  여러 번 뽑아 평균 낸다(추가 생성 없음).
- E3 참고 그림 되먹이기(생성 5): E1 '2장' 그림 두 장에서 출발해, 직전 그림만 참고로 '같은 인물을 다시 그려라'를 10세대.
  모델을 다시 학습시키지 않으므로 모델 붕괴가 아니라 '참고 되먹이기 표류'다.
"""
import os, sys, json, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))
from req_lib import CH, OUT
REFS = os.path.join(ROOT, "assets", "refs")
ZIP_DIR = "/home/claude/request_zips"
CHARS = ["haru", "sia", "moa"]
N_E1 = {0: 6, 1: 6, 2: 8}
GEN, CHAINS = 10, 2
SIZE = "1024x1024"
STYLE = ("Art style: clean modern TV-anime cel shading, crisp lineart, two-tone shadows. "
         "Bust portrait from the chest up, facing the viewer, gentle smile, plain white background, soft even daylight. No text, no logos.")


def portrait(c, refs):
    see = {0: "", 1: " Match the attached reference picture exactly for face, hair and outfit.",
           2: " Match the attached reference pictures (full-body base and character sheet) exactly for face, hair and outfit."}[refs]
    return f"Single character portrait of {CH[c]}, wearing {OUT[c]}.{see}\n{STYLE}"


REDRAW = ("Redraw the same character from the attached picture as a new bust portrait: same face, hair and outfit, "
          "facing the viewer, gentle smile, plain white background. Keep the same art style. No text.")

jobs = []
for c in CHARS:
    for r, n in N_E1.items():
        refs = [] if r == 0 else [f"{c}_anime_base.png"] + ([f"{c}_sheet.png"] if r == 2 else [])
        for k in range(1, n + 1):
            jobs.append(dict(key=f"e1_{c}_r{r}_{k:02d}", exp="E1", char=c, cond=f"refs{r}", rep=k, size=SIZE, refs=refs, after=None, prompt=portrait(c, r)))
    for ch in range(1, CHAINS + 1):
        prev = f"e1_{c}_r2_{ch:02d}"                       # 0세대 = E1의 '2장' 그림
        for g in range(1, GEN + 1):
            key = f"e3_{c}_c{ch}_g{g:02d}"
            jobs.append(dict(key=key, exp="E3", char=c, cond=f"chain{ch}", rep=g, size=SIZE, refs=[], after=prev, prompt=REDRAW))
            prev = key

D = os.path.join(ROOT, "docs", "measure", "r1"); os.makedirs(D, exist_ok=True)
with open(os.path.join(D, "jobs.jsonl"), "w", encoding="utf-8") as f:
    for j in jobs:
        f.write(json.dumps(j, ensure_ascii=False) + "\n")

GUIDE = f"""생성편 측정 1회차 — GPT 이미지 API 작업 꾸러미

그림 {len(jobs)}장. 이 그림들은 본문에 싣지 않고, 채점표로 재어 표와 그래프만 싣습니다.
  E1 참고 그림 조건: 인물 3명 × (글만 6 · 기준 전신 1장 6 · 기준 전신+설정 시트 8) = {sum(1 for j in jobs if j['exp'] == 'E1')}장
  E2 n장 뽑아 고르기: E1 그림을 다시 쓰므로 새로 만들 그림 없음
  E3 참고 그림 되먹이기: 인물 3명 × 사슬 {CHAINS}개 × {GEN}세대 = {sum(1 for j in jobs if j['exp'] == 'E3')}장 (직전 그림을 참고로 다시 그리기)

1) 한 번만:  pip install openai pillow
   API 키는 환경 변수로만 넣습니다(파일·대화·저장소에 적지 않기).
     macOS/Linux:  export OPENAI_API_KEY="키"
     Windows(PowerShell):  $env:OPENAI_API_KEY="키"
2) 이 zip을 푼 폴더에서:
     python gpt_images.py . --dry-run        장수와 어림 비용 보기(품질 medium 기준 약 ${len(jobs) * 0.06:.0f})
     python gpt_images.py . --limit 3        먼저 3장 시험 → out/ 폴더 확인
     python gpt_images.py . --budget 15      나머지(15달러 넘으면 멈춤, 다시 실행하면 이어서)
   되먹이기 사슬(E3)은 앞 세대가 나온 뒤 다음 세대를 그리도록 순서대로 돌아갑니다. 한 번 실행으로 10세대까지 이어집니다.
3) 다 되면 out/ 폴더와 log.csv를 함께 zip으로 묶어 보내 주세요. 파일 이름은 그대로 둡니다.
   log.csv는 G4(제작 에이전트) 분석에도 씁니다.

- 비교가 공정하도록 품질·모델 설정을 바꾸지 말고 한 번에 만들어 주세요(바꾸면 그 설정을 알려 주세요).
- 막힌 그림은 log.csv에 '막힘'으로 남습니다. 막힌 비율도 측정값으로 씁니다.
"""
os.makedirs(ZIP_DIR, exist_ok=True)
zp = os.path.join(ZIP_DIR, f"생성편_측정1회차_GPT작업_{len(jobs)}장.zip")
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(os.path.join(D, "jobs.jsonl"), "jobs.jsonl")
    z.write(os.path.join(ROOT, "tools", "gpt_images.py"), "gpt_images.py")
    z.writestr("00_안내.txt", GUIDE)
    for c in CHARS:
        for f in (f"{c}_anime_base.png", f"{c}_sheet.png"):
            z.write(os.path.join(REFS, f), "refs/" + f)
print(len(jobs), "장 ·", zp, os.path.getsize(zp) // 1024, "KB")
