# -*- coding: utf-8 -*-
"""생성 특별편 2 「3D 프린터로 2등신 피규어」 · 그림 요청 꾸러미 (2026-12-03, GPT 이미지 API)
python3 build/make_gpt_jobs.py g7
일러스트에서 바로 3D로 가지 않는다: 3면도 → 부품(PARTS) → 좌표·부피(적분) → 출력 준비 → 완성, 한 단계씩 결과물을 늘린다.
모델: 하루(주인공) · 시아 · 모아. 매 부 끝 고정 웃음: 초파리·주판봇이 몰래 '한 번에 3D로' 버튼을 누르다 필살기에 당한다."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))
from req_lib import Pack

MOOD = "Mood: bright daytime maker lab with white walls, a desktop 3D printer, warm workshop light, playful but clear."
P = Pack("g7", "생성특별편2 3D프린터로 2등신 피규어 — 캐릭터 × 인공지능", ROOT, MOOD)
A = P.add
ALL = ["haru", "sia", "moa", "doctor", "fly", "bot"]
TRIO = ["haru", "sia", "moa"]
KO = ["fly", "bot"]
NAME = {"haru": "하루", "sia": "시아", "moa": "모아"}
SD = "super-deformed figure proportions: the head is about as tall as the rest of the body (two heads tall), big head, short limbs, simple hands"

# ── 표지(픽셀) 6
A("cover_index", 0, "표지", "특별편 2 표지 — 3D 프린터 앞에 모인 연구실, 출력판 위에 작은 2등신 하루 피규어", "16:9", "pixel", ALL,
  "Everyone gathers around a desktop 3D printer; on its build plate stands a tiny two-heads-tall figure of Haru; AbaBot holds a magnifier, the Fruit Fly hovers.")
A("cover_p1", 1, "표지", "1부 표지 — 하루가 정면·옆·뒤 세 장의 도면을 벽에 나란히 붙인다", "16:9", "pixel", ["haru", "doctor"],
  "Haru pins three drawings of one small chibi character (front, side, back) side by side on a wall; the Doctor checks alignment with a long ruler.")
A("cover_p2", 2, "표지", "2부 표지 — 책상 위에 머리·앞머리·몸통·팔·다리 부품이 펼쳐진 분해도", "16:9", "pixel", ["moa", "fly"],
  "Moa lays out separated figure parts (head, front hair piece, back hair piece, face plate, torso, arms, legs, round base) neatly on a cutting mat; the Fruit Fly sorts tiny joint pegs.")
A("cover_p3", 3, "표지", "3부 표지 — 얇은 단면 판을 한 장씩 쌓아 머리 모양이 되는 모습", "16:9", "pixel", ["sia", "doctor"],
  "Sia stacks thin transparent slices one by one and they form the round shape of a head; the Doctor draws x, y, z arrows in the air.")
A("cover_p4", 4, "표지", "4부 표지 — 프린터가 층층이 쌓는 중, 서포트 기둥이 받친 앞머리", "16:9", "pixel", ["haru", "bot"],
  "A 3D printer is mid-print, layer by layer; thin support pillars hold up an overhanging bangs piece; Haru and AbaBot watch the nozzle closely.")
A("cover_p5", 5, "표지", "5부 표지 — 도색을 마친 세 피규어가 받침대 위에 서 있다", "16:9", "pixel", TRIO + ["doctor"],
  "Three small painted figures (Haru, Sia, Moa as chibi figures) stand on round bases on a shelf; the real Haru, Sia and Moa pose next to them proudly.")

# ── 인물마다 결과물이 한 단계씩 늘어난다 (6 × 3 = 18)
for c in TRIO:
    n = NAME[c]
    A(f"f_{c}_1view", 1, "결과물 1 · 3면도", f"{n} — 2등신 피규어 3면도(정면·옆·뒤)", "16:9", "turnaround", [c],
      f"Character turnaround of one small figure of this character in {SD}: front view, left side view and back view in a row, same height, neutral standing pose with arms slightly away from the body.")
    A(f"f_{c}_2parts", 2, "결과물 2 · 부품", f"{n} — 부품 분해도(앞머리·뒷머리·얼굴판·몸통·팔·다리·받침)", "16:9", "flat", [c],
      f"Exploded parts diagram of one small figure of this character in {SD}: the figure is separated into floating parts with short gaps between them — front hair, back hair, face plate, head base, torso, two arms, two legs, a round clear base and small joint pegs — arranged around the assembled outline. Clean, no labels.")
    A(f"f_{c}_3face", 2, "결과물 2 · 얼굴판", f"{n} — 바꿔 끼우는 얼굴판 세 장(웃음·놀람·진지)", "3:2", "flat", [c],
      "Three interchangeable flat face plates for a small figure of this character, laid side by side: smiling, surprised, serious. Same face shape and eye placement on each.")
    A(f"f_{c}_4render", 3, "결과물 3 · 3D 모델", f"{n} — 화면 속 3D 모델(회색 점토 렌더와 칠한 렌더를 나란히)", "16:9", "cg3d", [c],
      f"Two renders side by side of the same 3D model of this character as a small figure in {SD}: on the left an untextured light-gray clay render showing the shapes, on the right the same model with flat colors. Neutral gray background.")
    A(f"f_{c}_5raw", 4, "결과물 4 · 갓 나온 출력물", f"{n} — 막 출력한 회색 부품들(층 줄무늬와 서포트 자국)", "3:2", "raw_print", [c],
      f"Freshly printed unpainted parts of a small figure of this character in {SD}, still with thin support pillars on the bangs and arms, laid on a white table next to small flush cutters and sandpaper.")
    A(f"f_{c}_6final", 5, "결과물 5 · 완성", f"{n} — 도색을 마친 2등신 피규어(받침대 위)", "3:4", "figure_photo", [c],
      f"A finished painted figure of this character in {SD}, standing on a round clear base, cheerful pose, every signature feature of the character clearly visible.")

# ── 본문 (5부 × 2~3)
BODY = [
 (1, "박사가 '일러스트 한 장으로는 뒤통수를 알 수 없다'며 그림 뒤를 비춰 보인다", ["doctor", "haru"],
  "The Doctor holds a single front-view illustration up to a lamp and shows its blank back side; Haru looks puzzled at the empty back."),
 (1, "주판봇이 '한 번에 3D로' 버튼을 누르자 뒤통수가 납작한 모델이 나온다", ["bot", "fly"],
  "AbaBot presses a big one-click 3D button; a screen shows a figure whose back of the head is flat like a pancake; the Fruit Fly facepalms."),
 (2, "모아가 부품을 나눌 자리를 색연필로 표시한다 — 머리카락 사이, 옷 이음매, 관절", ["moa", "sia"],
  "Moa marks cut lines on a large figure drawing with colored pencils: along hair partings, clothing seams and joints; Sia holds the paper flat."),
 (2, "초파리가 볼 관절과 핀 관절을 손에 들고 크기를 비교한다", ["fly", "haru"],
  "The Fruit Fly holds a tiny ball joint and a peg joint side by side, comparing sizes with calipers; Haru takes notes."),
 (3, "시아가 3D 좌표 판 위에 머리 단면 원을 높이마다 그려 쌓는다", ["sia", "doctor"],
  "Sia draws circles of different sizes on stacked glass sheets at different heights above a floor grid with x, y, z arrows, forming the outline of a head; the Doctor nods."),
 (3, "박사가 얇은 판 부피를 더해 전체 부피를 구하는 저울 실험을 한다", ["doctor", "bot"],
  "The Doctor places thin slices one by one on a kitchen scale; AbaBot counts on its abacus as the weight adds up."),
 (4, "출력 설정 — 하루가 벽 두께와 층 높이 다이얼을 맞추고 서포트 미리보기를 본다", ["haru", "moa"],
  "Haru adjusts dials on a 3D printer control panel while a preview screen shows thin support pillars under the overhanging parts (shown as simple shapes); Moa watches."),
 (4, "서포트를 떼고 사포질하는 모아, 옆에서 마스크를 쓴 시아", ["moa", "sia"],
  "Moa carefully clips support pillars from a small gray printed part with flush cutters; Sia, wearing a dust mask and safety glasses, sands another part."),
 (5, "도색과 조립 — 세 사람이 각자 자기 피규어를 칠한다", TRIO,
  "Haru, Sia and Moa each paint a small figure of themselves at a shared table with tiny brushes and paint cups."),
 (5, "완성 기념사진 — 피규어 셋과 실물 셋이 같은 포즈", ALL,
  "Group photo: three finished small figures on a shelf in the same poses as the real Haru, Sia and Moa standing behind them; the Doctor, AbaBot and the Fruit Fly cheer."),
]
cnt = {}
for part, alt, ch, sc in BODY:
    cnt[part] = cnt.get(part, 0) + 1
    A(f"s{part}_{cnt[part]}", part, "본문", alt, "16:9", "warm", ch, sc)

# ── 필살기(고정 웃음) 2
A("ko_1", 1, "필살기", "필살기 — '한 번에 3D로' 버튼을 또 누른 주판봇·초파리, 하루의 쌍둥이 번 회오리에 빙글빙글", "16:9", "cel", TRIO + KO,
  "Comic anime special-move panel with speed lines: Haru spins like a pink-and-navy whirlwind around her two hair buns as AbaBot and the Fruit Fly reach for a big one-click 3D button; the effect bursts into confetti and the two tumble over in a cartoon knockout with swirly eyes and little stars, clearly unhurt. Sia and Moa cheer.")
A("ko_2", 4, "필살기", "필살기 — 서포트 없이 출력하려던 주판봇·초파리, 시아의 먹선과 모아의 리본에 데굴데굴", "16:9", "cel", TRIO + KO,
  "Comic anime special-move panel: Sia's huge black ink brush stroke and Moa's storm of white ribbons meet over a 3D printer that AbaBot and the Fruit Fly were tampering with; the two tumble over with swirly eyes and stars, unhurt; Haru gives a thumbs up.")


def patch_jobs(jobs):
    for j in jobs:
        if "_2parts" in j["key"] or "_3face" in j["key"] or "_1view" in j["key"]:
            for k in ("prompt", "prompt_soft"):
                j[k] = "\n".join(l for l in j[k].split("\n") if not l.startswith("Mood:"))
    return jobs


# ── 참고 갤러리 15(부마다 3) — 연구실 그림을 피규어·출력물·스티커·3D 화풍으로 다시 그리기 · 2026-12-04
P.add_remakes(["a_01153.webp", "a_00837.webp", "a_00962.webp", "a_01261.webp", "a_01173.webp", "a_00879.webp", "a_00978.webp", "a_01116.webp", "a_01246.webp",
               "a_01198.webp", "a_00900.webp", "a_01018.webp", "a_01216.webp", "a_01291.webp", "a_01143.webp"],
              [1, 2, 3, 4, 5], ["figure_photo", "raw_print", "chibi_sticker", "cg3d"], "같은 자세를 피규어·출력물·스티커·3D로")

if __name__ == "__main__":
    print(len(P.items))
