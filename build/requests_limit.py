# -*- coding: utf-8 -*-
"""생성편 트랙 목차 '리미터' 장면 그림 1장 — GPT 이미지 API 작업 꾸러미
초파리·주판봇이 폭주해 더 과감한 그림을 만들려 하고, 하루·시아·모아가 화내며 말아 쥔 스케치북으로 때리려 하고,
박사와 평가단 X1·X2·X3가 뜯어말린다. 이번에 실은 갤러리 그림(보류를 푼 40장 포함)이 리미터 안쪽이라는 선언."""
import os, sys, json, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))
import req_lib as L

KEY = "limit_line"
CHARS = ["haru", "sia", "moa", "doctor", "judges", "fly", "bot"]
PROMPT = "\n".join([
    "Illustration, 16:9.",
    L.ST["cel"],
    "Keep each lab character's look from the attached character sheets (face, hair, colors, accessories).",
    "Scene: slapstick comedy chaos in a bright pastel drawing lab with white walls. On the right, the Fruit Fly researcher and AbaBot have gone wild "
    "at a big glowing image-generator console: they giggle mischievously and push every slider and knob to the maximum, and a red warning lamp on the "
    "console spins. Blank sheets of paper fly out of the printer (shown from the back, nothing drawn on them). On the left, Haru, Sia and Moa are "
    "comically furious (puffed cheeks, cartoon anger marks) and charge forward with rolled-up sketchbooks raised like slapstick paper fans. "
    "In the middle, the Doctor and the three small judges hold the three women back by the arms and waist, with sweat drops and a little cartoon dust cloud. "
    "Light-hearted chibi-comedy energy; nobody is hurt.",
    "Characters: " + "; ".join(L.who(c) for c in CHARS) + ".",
    L.GPT_TAIL,
])
SOFT = "\n".join([
    "Illustration, 16:9.", L.ST["cel"],
    "Keep each lab character's look from the attached character sheets.",
    "Scene: comedy in a bright drawing lab. A tiny fruit-fly scientist and a boxy robot excitedly turn every knob of a glowing machine to maximum. "
    "Three young women look comically angry and wave rolled-up sketchbooks; a professor and three small mascots hold them back. Cheerful slapstick, nobody hurt.",
    "Characters: " + "; ".join(L.who(c) for c in CHARS) + ".",
    L.GPT_TAIL,
])

FIN_CHARS = ["haru", "sia", "moa", "fly", "bot", "doctor", "judges"]
FIN = "\n".join([
    "Illustration, 16:9.", L.ST["cel"],
    "Keep each lab character's look from the attached character sheets (face, hair, colors, accessories).",
    "Scene: the comic finale of the same lab chaos, drawn like a bright anime special-move panel with speed lines and sparkles. "
    "Haru spins like a pink-and-navy whirlwind around her two hair buns; Sia swings one huge sweeping brush stroke of black ink that curls like a wave; "
    "Moa releases a storm of white ribbons and frills. Their three soft, colorful energy effects meet on the image-generator console, which pops with confetti. "
    "The Fruit Fly researcher and AbaBot tumble over in a cartoon knockout: swirly eyes, little stars circling their heads, AbaBot's screen showing dizzy spirals, "
    "both clearly unhurt. In the back, the Doctor sighs with relief and the three small judges hold up round paddles with check marks.",
    "Characters: " + "; ".join(L.who(c) for c in FIN_CHARS) + ".",
    L.GPT_TAIL,
])
FIN_SOFT = "\n".join([
    "Illustration, 16:9.", L.ST["cel"], "Keep each lab character's look from the attached character sheets.",
    "Scene: playful anime finale in a bright lab. Three young women make colorful magical swirls (pink whirlwind, black ink wave, white ribbons) "
    "that burst into confetti over a machine; a tiny fruit-fly scientist and a boxy robot fall over dizzily with cartoon stars, unhurt. "
    "A professor and three small mascots cheer in the back.",
    "Characters: " + "; ".join(L.who(c) for c in FIN_CHARS) + ".",
    L.GPT_TAIL,
])

if __name__ == "__main__":
    refs = [a for c in CHARS for a in L.BASE.get(c, []) if not a.endswith("_anime_base.png")]
    job = dict(key=KEY, use="목차", part=0, alt="리미터 — 폭주한 초파리·주판봇을 하루·시아·모아가 말린 스케치북으로 혼내려 하고, 박사와 평가단이 뜯어말린다",
               size="1536x864", refs=refs, after=None, prompt=PROMPT, prompt_soft=SOFT)
    job2 = dict(key="limit_finish", use="목차", part=0, alt="필살기 — 하루의 회오리, 시아의 먹선, 모아의 리본 폭풍에 초파리와 주판봇이 눈을 빙글빙글 돌리며 쓰러진다",
                size="1536x864", refs=refs, after=None, prompt=FIN, prompt_soft=FIN_SOFT)
    lines = "".join(json.dumps(j, ensure_ascii=False) + "\n" for j in (job, job2))
    D = os.path.join(ROOT, "docs", "image_requests", "track"); os.makedirs(D, exist_ok=True)
    open(os.path.join(D, "limit_jobs.jsonl"), "w", encoding="utf-8").write(lines)
    zp = "/home/claude/request_zips/생성편_리미터장면_GPT작업_2장.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("jobs.jsonl", lines)
        z.write(os.path.join(ROOT, "tools", "gpt_images.py"), "gpt_images.py")
        for a in refs:
            p = next(os.path.join(b, a) for b in (L.BASE_DIR, L.BASE_DIR2) if os.path.exists(os.path.join(b, a)))
            z.write(p, "refs/" + a)
        z.writestr("00_안내.txt", "생성편 리미터 장면 2장(말리는 장면, 필살기 장면).\n이 폴더에서:  python gpt_images.py .\n결과 out/limit_line.webp, out/limit_finish.webp 를 보내 주세요.\n")
    print(zp, refs)
