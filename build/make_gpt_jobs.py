# -*- coding: utf-8 -*-
"""GPT 이미지 API 작업 꾸러미 만들기: python3 build/make_gpt_jobs.py g2 [g3 ...]
- build/requests_<편>.py의 항목을 GPT용 짧은 프롬프트(req_lib.gpt_prompt, 완화판)로 바꿔 jobs.jsonl에 적는다.
- 이미 assets/img/<편>/에 들어온 그림은 뺀다.
- 공개 저장소에는 jobs.jsonl만 docs/image_requests/<편>/gpt/에 남기고, 참고 그림이 든 zip은 저장소 밖(request_zips)에 만든다."""
import os, sys, json, zipfile, importlib, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))
import req_lib as L

ZIP_DIR = "/home/claude/request_zips"
GUIDE = """생성편 GPT 이미지 API 작업 꾸러미 — {title}

그림 {n}장 (이미 받은 그림은 뺐습니다). 참고 그림 {m}개.

1) 한 번만:  pip install openai pillow
   API 키는 환경 변수로만 넣습니다(파일·대화·저장소에 적지 않기).
     macOS/Linux:  export OPENAI_API_KEY="키"
     Windows(PowerShell):  $env:OPENAI_API_KEY="키"
2) 이 zip을 푼 폴더에서:
     python gpt_images.py . --dry-run        장수와 어림 비용 보기
     python gpt_images.py . --limit 5        먼저 5장 시험 → out/ 폴더 확인
     python gpt_images.py . --budget 30      나머지(30달러 넘으면 멈춤, 다시 실행하면 이어서)
3) 다 되면 out/ 폴더를 zip으로 묶어 보내 주세요. 파일 이름은 그대로 둡니다.

- 모델 기본값 gpt-image-2.6-flare, 품질 medium, moderation=low. 바꾸려면 --model, --quality.
- 막힌 그림(moderation_blocked)은 같은 문장으로 다시 보내지 않고, 더 짧은 판(prompt_soft)으로 한 번만 더 시도합니다.
  그래도 막히면 log.csv에 '막힘'으로 남습니다. 그 목록을 보내 주시면 문장을 고쳐 다시 드립니다.
- B 그림(m*b)은 A 그림이 나온 뒤에 A 그림을 고쳐서 만듭니다.
- refs/ 의 참고 그림(R번호.jpg)은 비공개 자료입니다. 이 zip을 공개 저장소나 다른 곳에 올리지 마세요.
"""


def find(a, refmap):
    if a in refmap:
        return os.path.join(L.REFS_REPO, "refs", refmap[a])
    if a.startswith("a_"):
        return os.path.join(L.DATA_A, a)
    for b in (L.BASE_DIR, L.BASE_DIR2):
        if os.path.exists(os.path.join(b, a)):
            return os.path.join(b, a)
    return None


REDO_LINE = ("Outfit and pose (important): each character wears her or his usual lab outfit described above, with a long skirt or trousers; "
             "a calm, natural standing or sitting pose, camera at eye level; hands hold only a sketchbook, pencil or cup. Background without any writing.")


def make(ep, redo=False, tag=""):
    P = importlib.import_module(f"requests_{ep}").P
    if redo:   # 보류한 그림만 다시: 인물마다 평소 연구실 옷, 차분한 자세
        R = importlib.import_module(f"results_{ep}")
        for it in P.items:
            if it["key"] in R.HOLD:
                it["outfit"] = {}
                it["extra"] = (it.get("extra") or "") + " " + REDO_LINE
        done = {it["key"] for it in P.items if it["key"] not in R.HOLD}
    else:
        done = {f[:-5] for f in os.listdir(os.path.join(ROOT, "assets", "img", ep))} if os.path.isdir(os.path.join(ROOT, "assets", "img", ep)) else set()
    jobs = L.gpt_jobs(P, done)
    mod = importlib.import_module(f"requests_{ep}")
    if hasattr(mod, "patch_jobs"):
        jobs = mod.patch_jobs(jobs)
    for j in jobs:
        if redo:
            j["prompt_soft"] = j["prompt_soft"] + "\n" + REDO_LINE
    refmap = {it["ref"]: it["ref_file"] for it in P.items if it.get("ref")}
    need, missing = {}, set()
    for j in jobs:
        keep = []
        for a in j["refs"]:
            if a.startswith("out:"):     # 이 꾸러미에서 먼저 만드는 그림
                keep.append(a); continue
            p = find(a, refmap)
            if p:
                need[a] = p; keep.append(a)
            else:
                missing.add(a)
        j["refs"] = keep
    D = os.path.join(ROOT, "docs", "image_requests", ep, "gpt_redo" if redo else ("gpt_" + tag if tag else "gpt")); os.makedirs(D, exist_ok=True)
    with open(os.path.join(D, "jobs.jsonl"), "w", encoding="utf-8") as f:
        for j in jobs:
            f.write(json.dumps(j, ensure_ascii=False) + "\n")
    title = P.title.split(" — ")[0]
    os.makedirs(ZIP_DIR, exist_ok=True)
    zp = os.path.join(ZIP_DIR, f"{title}_GPT{'재요청' if redo else '작업'}_{len(jobs)}장.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(os.path.join(D, "jobs.jsonl"), "jobs.jsonl")
        z.write(os.path.join(ROOT, "tools", "gpt_images.py"), "gpt_images.py")
        z.writestr("00_안내.txt", GUIDE.format(title=P.title, n=len(jobs), m=len(need)))
        for a, p in sorted(need.items()):
            z.write(p, "refs/" + a)
    return zp, len(jobs), len(need), missing


if __name__ == "__main__":
    redo = "--redo" in sys.argv
    tag = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--tag=")), "")
    for ep in [a for a in sys.argv[1:] if not a.startswith("--")] or ["g2"]:
        zp, n, m, miss = make(ep, redo, tag)
        print(ep, n, "장 · 참고", m, "·", os.path.getsize(zp) // 1024, "KB ·", zp, "· 없는 첨부:", sorted(miss) or "없음")
