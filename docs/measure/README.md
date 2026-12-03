# 생성편 측정 (본문에 그림을 싣지 않고 표·그래프만 싣는 실험)

## 1회차 — `r1/`
| 실험 | 짝 편 | 설계 | 새 그림 |
|---|---|---|---|
| E1 참고 그림 조건 | 생성 1·2 | 하루·시아·모아 × (글만 6 · 기준 전신 6 · 기준 전신+설정 시트 8) | 60 |
| E2 n장 뽑아 고르기 | 생성 3 | E1 '참고 2장' 8장에서 n = 1·2·4·8장 중 판별기 점수가 가장 높은 한 장 | 0 |
| E3 참고 그림 되먹이기 | 생성 5 | 인물 3 × 사슬 2 × 10세대, 직전 그림만 참고 | 60 |

순서
1. `python3 build/make_measure_jobs.py` → `r1/jobs.jsonl`과 작업 꾸러미 zip(참고 그림 포함, 저장소 밖)
2. 회원님 컴퓨터에서 `gpt_images.py`로 실행 → `out/`과 `log.csv`
3. `python3 build/score_measure.py <받은 폴더>` → `r1/scores.csv`, `r1/summary.json`
4. `python3 build/analyze_logs.py r1=<받은 폴더>/log.csv g2=... ...` → `logs_summary.json` (G4)

채점은 `build/judge2.py`(판별기 2판). E3은 모델을 다시 학습시키지 않으므로 '모델 붕괴'가 아니라 '참고 되먹이기 표류'다.
