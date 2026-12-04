# -*- coding: utf-8 -*-
"""캐릭터 × 인공지능 · GPT 이미지 API로 그림 꾸러미를 한꺼번에 만들기 (회원님 컴퓨터에서 실행)

  준비:  pip install openai pillow
         API 키는 환경 변수 OPENAI_API_KEY에만 넣는다(이 파일·대화·저장소에 적지 않는다).
  실행:  python gpt_images.py 작업폴더 --dry-run         # 장수와 대략 비용만 보기
         python gpt_images.py 작업폴더 --limit 5         # 먼저 5장만 시험
         python gpt_images.py 작업폴더                   # 나머지 전부(이미 만든 그림은 건너뜀)

작업폴더 = 꾸러미 zip을 푼 폴더(jobs.jsonl, refs/ 가 들어 있다). 결과는 작업폴더/out/<키>.webp,
기록은 작업폴더/log.csv. 중간에 멈춰도 다시 실행하면 이어서 만든다.
"""
import argparse, base64, csv, json, os, sys, time, threading
from concurrent.futures import ThreadPoolExecutor, as_completed

# 1장 대략 비용(달러). 실제 값은 응답의 usage로 다시 계산해 log.csv에 적는다. 가격은 바뀔 수 있으니 --price-* 로 고친다.
PRICE_IN = 8.0     # 이미지 입력 토큰 100만 개당
PRICE_OUT = 30.0   # 이미지 출력 토큰 100만 개당
PRICE_TXT = 5.0    # 글 입력 토큰 100만 개당
GUESS = {"low": 0.02, "medium": 0.06, "high": 0.20}   # 미리보기용 1장 어림값(참고 그림 입력 포함)


def load_jobs(d):
    return [json.loads(l) for l in open(os.path.join(d, "jobs.jsonl"), encoding="utf-8") if l.strip()]


class Log:
    def __init__(self, path):
        self.path, self.lock = path, threading.Lock()
        self.new = not os.path.exists(path)

    def write(self, row):
        with self.lock:
            with open(self.path, "a", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                if self.new:
                    w.writerow(["시각", "키", "결과", "프롬프트", "걸린 초", "입력 토큰", "출력 토큰", "어림 비용($)", "메모"]); self.new = False
                w.writerow(row)


def cost_of(u):
    if not u:
        return 0.0
    g = lambda o, k: (getattr(o, k, None) if not isinstance(o, dict) else o.get(k)) or 0
    det = getattr(u, "input_tokens_details", None) or (u.get("input_tokens_details") if isinstance(u, dict) else None) or {}
    img_in, txt_in = g(det, "image_tokens"), g(det, "text_tokens")
    if not (img_in or txt_in):
        img_in = g(u, "input_tokens")
    return (img_in * PRICE_IN + txt_in * PRICE_TXT + g(u, "output_tokens") * PRICE_OUT) / 1e6


def blocked(e):
    s = str(e)
    return "moderation_blocked" in s or "safety system" in s.lower() or "content_policy" in s


def call(client, a, job, prompt, refs):
    kw = dict(model=a.model, prompt=prompt, size=job["size"], quality=a.quality, n=1,
              output_format="webp", output_compression=90)
    if refs:   # 파이썬 SDK의 edit()에는 moderation 인자가 없어 요청 본문(extra_body)으로 보낸다
        MT = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
        fs = [open(r, "rb") for r in refs]
        ups = [(os.path.basename(r), f, MT.get(os.path.splitext(r)[1].lower(), "image/png")) for r, f in zip(refs, fs)]   # 파일 종류를 밝혀 보낸다(webp는 SDK가 못 알아봄)
        try:
            try:
                return client.images.edit(image=ups, extra_body=({"moderation": "low"} if a.moderation_edit else None), **kw)
            except Exception as e:
                if a.moderation_edit and "moderation" in str(e) and "moderation_blocked" not in str(e):
                    a.moderation_edit = False   # 서버가 이 설정을 받지 않으면 빼고 다시
                    for f in fs:
                        f.seek(0)
                    return client.images.edit(image=ups, **kw)
                raise
        finally:
            for f in fs:
                f.close()
    return client.images.generate(moderation="low", **kw)


def run_one(client, a, d, job, log):
    out = os.path.join(d, "out", job["key"] + ".webp")
    if os.path.exists(out):
        return job["key"], "있음", 0.0
    if job.get("after"):
        refs = [os.path.join(d, "out", job["after"] + ".webp")]
        if not os.path.exists(refs[0]):
            log.write([time.strftime("%H:%M:%S"), job["key"], "건너뜀", "", 0, 0, 0, 0, f"A 그림 {job['after']}이 아직 없음"])
            return job["key"], "건너뜀", 0.0
    else:
        refs = []
        for r in job["refs"]:   # "out:키" = 이 꾸러미에서 먼저 만든 그림(그 그림이 나온 뒤에 만든다)
            if r.startswith("out:"):
                p = os.path.join(d, "out", r[4:] + ".webp")
                if not os.path.exists(p):
                    log.write([time.strftime("%H:%M:%S"), job["key"], "건너뜀", "", 0, 0, 0, 0, f"앞 그림 {r[4:]}이 아직 없음"])
                    return job["key"], "건너뜀", 0.0
                refs.append(p)
            elif os.path.exists(os.path.join(d, "refs", r)):
                refs.append(os.path.join(d, "refs", r))
        refs = refs[:16]
    tries = [("기본", job["prompt"])] + ([("짧은 판", job["prompt_soft"])] if job.get("prompt_soft") and job["prompt_soft"] != job["prompt"] else [])
    total = 0.0
    for name, prompt in tries:
        for k in range(5):   # 일시 오류(속도 제한·연결)는 기다렸다 다시
            t0 = time.time()
            try:
                r = call(client, a, job, prompt, refs)
                img = base64.b64decode(r.data[0].b64_json)
                tmp = out + ".part"
                open(tmp, "wb").write(img); os.replace(tmp, out)
                c = cost_of(getattr(r, "usage", None)); total += c
                u = getattr(r, "usage", None) or {}
                tok = (lambda k: u.get(k, "") if isinstance(u, dict) else getattr(u, k, ""))
                log.write([time.strftime("%H:%M:%S"), job["key"], "완료", name, round(time.time() - t0, 1),
                           tok("input_tokens"), tok("output_tokens"), round(c, 4), ""])
                return job["key"], "완료", total
            except Exception as e:
                if blocked(e):
                    log.write([time.strftime("%H:%M:%S"), job["key"], "막힘", name, round(time.time() - t0, 1), "", "", "", str(e)[:300]])
                    break   # 같은 문장으로 다시 보내지 않는다 → 짧은 판으로
                st = getattr(e, "status_code", None)
                if "insufficient_quota" in str(e) or "billing" in str(e).lower():
                    log.write([time.strftime("%H:%M:%S"), job["key"], "오류", name, 0, "", "", "", str(e)[:300]])
                    raise SystemExit("크레딧(잔액)이 없습니다. platform.openai.com → Billing에서 크레딧이 들어왔는지 확인하세요: " + str(e)[:200])
                if st in (400, 401, 403, 404, 422) or isinstance(e, (TypeError, ValueError, AttributeError)):
                    log.write([time.strftime("%H:%M:%S"), job["key"], "오류", name, 0, "", "", "", str(e)[:300]])
                    print(f"  [{job['key']}] {type(e).__name__}: {str(e)[:400]}", flush=True)
                    if st in (401, 403):
                        raise SystemExit("API 키나 조직 인증(Organization Verification)을 확인하세요: " + str(e)[:200])
                    return job["key"], "오류", total
                print(f"  [{job['key']}] 잠시 뒤 다시 ({k + 1}/5): {type(e).__name__}: {str(e)[:200]}", flush=True)
                time.sleep(min(60, 5 * 2 ** k))
        else:
            log.write([time.strftime("%H:%M:%S"), job["key"], "오류", name, 0, "", "", "", "다섯 번 다시 해도 실패"])
            return job["key"], "오류", total
    return job["key"], "막힘", total


def main():
    global PRICE_IN, PRICE_OUT
    ap = argparse.ArgumentParser(description="GPT 이미지 API로 그림 꾸러미 만들기")
    ap.add_argument("dir"); ap.add_argument("--model", default="gpt-image-2.6-flare")
    ap.add_argument("--quality", default="medium", choices=["low", "medium", "high", "auto"])
    ap.add_argument("--limit", type=int, default=0); ap.add_argument("--only", default="")
    ap.add_argument("--workers", type=int, default=3); ap.add_argument("--budget", type=float, default=0, help="이 금액($)을 넘으면 멈춤")
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--fake", action="store_true", help="API 없이 빈 그림으로 흐름만 시험")
    ap.add_argument("--price-in", type=float, default=PRICE_IN); ap.add_argument("--price-out", type=float, default=PRICE_OUT)
    a = ap.parse_args()
    a.moderation_edit = True
    PRICE_IN, PRICE_OUT = a.price_in, a.price_out
    d = a.dir; os.makedirs(os.path.join(d, "out"), exist_ok=True)
    jobs = load_jobs(d)
    if a.only:
        keep = set(a.only.split(",")); jobs = [j for j in jobs if j["key"] in keep]
    todo = [j for j in jobs if not os.path.exists(os.path.join(d, "out", j["key"] + ".webp"))]
    if a.limit:
        todo = todo[:a.limit]
    est = len(todo) * GUESS.get(a.quality, 0.06)
    print(f"모델 {a.model} · 품질 {a.quality} · 만들 그림 {len(todo)}장 (전체 {len(jobs)}장) · 어림 비용 약 ${est:.2f}")
    if a.dry_run or not todo:
        return
    if a.fake:
        client = Fake()
    else:
        if not os.environ.get("OPENAI_API_KEY"):
            raise SystemExit("환경 변수 OPENAI_API_KEY가 없습니다. 키는 환경 변수로만 넣으세요.")
        from openai import OpenAI
        client = OpenAI(timeout=300)
    log = Log(os.path.join(d, "log.csv"))
    # 앞 그림(after)이 있어야 그릴 수 있는 그림은 앞 그림이 나온 뒤에 — 여러 세대로 이어진 사슬도 한 번 실행으로 끝까지
    allj = {j["key"]: j for j in jobs}

    def depth(j, seen=()):
        deps = [j["after"]] if j.get("after") else []
        deps += [r[4:] for r in j.get("refs", []) if r.startswith("out:")]
        deps = [x for x in deps if x in allj and x not in seen]
        return 0 if not deps else 1 + max(depth(allj[x], seen + (j["key"],)) for x in deps)
    levels = {}
    for j in todo:
        levels.setdefault(depth(j), []).append(j)
    spent, n = 0.0, {"완료": 0, "막힘": 0, "오류": 0, "건너뜀": 0, "있음": 0}
    for batch in (levels[k] for k in sorted(levels)):
        with ThreadPoolExecutor(max_workers=max(1, a.workers)) as ex:
            futs = [ex.submit(run_one, client, a, d, j, log) for j in batch]
            for f in as_completed(futs):
                k, res, c = f.result(); spent += c; n[res] = n.get(res, 0) + 1
                print(f"  {res:3s} {k}  (누적 ${spent:.2f})", flush=True)
                if a.budget and spent > a.budget:
                    print("예산을 넘어 멈춥니다. 다시 실행하면 이어서 만듭니다."); ex.shutdown(cancel_futures=True); break
        if a.budget and spent > a.budget:
            break
    print("끝 —", " · ".join(f"{k} {v}" for k, v in n.items() if v), f"· 쓴 돈 약 ${spent:.2f} · 막힌 그림은 log.csv를 보세요")


class Fake:
    """--fake: 네트워크 없이 흐름만 시험(흰 그림을 돌려준다)"""
    class _R:
        def __init__(self, size):
            from io import BytesIO
            from PIL import Image
            w, h = map(int, size.split("x")); b = BytesIO(); Image.new("RGB", (w // 8, h // 8), "white").save(b, "WEBP")
            self.data = [type("D", (), {"b64_json": base64.b64encode(b.getvalue()).decode()})()]
            self.usage = {"input_tokens": 1000, "output_tokens": 800, "input_tokens_details": {"image_tokens": 900, "text_tokens": 100}}

    def __init__(self):
        self.images = self

    def generate(self, **kw):
        return self._R(kw["size"])

    def edit(self, image, extra_body=None, **kw):
        assert image and all(isinstance(x, tuple) and x[2].startswith("image/") for x in image), "참고 그림 없음"
        if "Forbidden-test" in kw["prompt"]:
            raise Exception("Error code: 400 - moderation_blocked")
        return self._R(kw["size"])


if __name__ == "__main__":
    main()
