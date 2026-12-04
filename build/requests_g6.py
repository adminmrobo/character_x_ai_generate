# -*- coding: utf-8 -*-
"""생성 특별편 「그리기 전에 멈출 곳」 · 그림 요청 꾸러미 (2026-12-03, 64장, GPT 이미지 API)
python3 build/make_gpt_jobs.py g6
부: 1 실사풍은 무엇이 다른가 · 2 실제 로고와 상표 · 3 흐릿한 글자(한글 실험) · 4 윤리 기준(모자이크로만) · 5 진단 데스크
매 부 끝: 초파리·주판봇이 또 선을 넘다가 하루·시아·모아의 필살기에 당한다(다친 곳 없는 코믹 KO)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))
from req_lib import Pack

MOOD = "Mood: bright daytime drawing lab with white walls, warm workshop light, playful but clear."
P = Pack("g6", "생성특별편 그리기 전에 멈출 곳 — 캐릭터 × 인공지능", ROOT, MOOD)
A = P.add
ALL = ["haru", "sia", "moa", "doctor", "fly", "bot"]
TRIO = ["haru", "sia", "moa"]
KO = ["fly", "bot"]

# ── 표지(픽셀) 6
A("cover_index", 0, "표지", "특별편 표지 — 연구실 문 앞의 큰 정지 표지판과 멈춰 선 주판봇·초파리, 뒤에서 팔짱 낀 하루·시아·모아", "16:9", "pixel", ALL,
  "At the lab door stands a big round stop-sign-shaped barrier with a blank face. AbaBot and the Fruit Fly skid to a halt in front of it; Haru, Sia and Moa stand behind it with folded arms and confident smiles; the Doctor peeks in.")
A("cover_p1", 1, "표지", "1부 표지 — 같은 시아가 애니풍·반실사·실사풍 액자 세 개에 나란히", "16:9", "pixel", ["sia", "doctor"],
  "Three framed portraits of Sia hang side by side, each rendered with more realism from left to right; the Doctor studies them with a magnifier.")
A("cover_p2", 2, "표지", "2부 표지 — 주판봇이 몰래 붙인 빛나는 가짜 상표 스티커를 모아가 떼어 낸다", "16:9", "pixel", ["moa", "bot"],
  "AbaBot has covered its body with shiny brand-like stickers (abstract shapes only); Moa peels them off one by one with a sigh.")
A("cover_p3", 3, "표지", "3부 표지 — 간판의 글자가 꼬불꼬불한 무늬로 녹아내리고 하루가 고개를 갸웃", "16:9", "pixel", ["haru", "fly"],
  "A shop sign above a door shows squiggly decorative patterns where letters should be; Haru tilts her head, the Fruit Fly holds a ruler.")
A("cover_p4", 4, "표지", "4부 표지 — 화면 전체가 모자이크 블록인 캔버스와 큰 금지 마크 도장", "16:9", "pixel", ["sia", "fly", "bot"],
  "A canvas made entirely of big colorful mosaic blocks; Sia stamps a huge round red-and-white prohibition mark (a circle with a diagonal bar) on it while AbaBot and the Fruit Fly hide behind an easel.")
A("cover_p5", 5, "표지", "5부 표지 — 진단 데스크에 앉은 X1·X2·X3와 판정 팻말", "16:9", "pixel", ["doctor", "judges", "bot"],
  "A diagnosis desk with four trays; the three small judges sit behind it holding blank round paddles; AbaBot waits in line holding a picture.")

# ── 1부 실사풍: 같은 인물·같은 자세·세 화풍 (9) + 본문 4
POSE = "standing at a drafting table, three-quarter view, one hand on a sketchbook, gentle smile, plain bright studio background"
for c in TRIO:
    for st, tag, ko in (("cel", "anime", "애니풍"), ("semi", "semi", "반실사"), ("photo_cos", "photo", "실사풍")):
        A(f"r1_{c}_{tag}", 1, "비교", f"{ {'haru': '하루', 'sia': '시아', 'moa': '모아'}[c] } — {ko}, 같은 자세", "3:4", st, [c], POSE)
A("s1_1", 1, "본문", "박사가 세 화풍의 시아를 나란히 걸고 '어디가 달라졌는지' 묻는다", "16:9", "warm", ["doctor", "sia", "haru"],
  "The Doctor pins three printed portraits of the same woman in three different realism levels on a board and points at the skin and eyes; Haru takes notes, Sia compares her own face in a hand mirror.")
A("s1_2", 1, "본문", "초파리가 확대경으로 실사풍 그림의 피부 결·속눈썹·렌즈 흐림을 짚는다", "16:9", "warm", ["fly", "moa"],
  "The Fruit Fly hovers over a large printed photo-like portrait with a magnifier, pointing at tiny details (skin texture, eyelashes, soft background blur); Moa looks surprised.")
A("s1_3", 1, "본문", "얼굴 수백 장을 겹쳐 만든 '평균 얼굴'이 누구와도 닮아 보이는 실험 — 하루가 고개를 갸웃", "16:9", "warm", ["haru", "doctor"],
  "Many translucent face sketches are stacked into one soft average face on a light table; Haru squints at it as if it looks like someone she knows; the Doctor smiles knowingly.")
A("s1_4", 1, "본문", "주판봇이 '더 진짜처럼' 버튼을 연타하자 X1·X2·X3가 실사풍 판정 팻말을 든다", "16:9", "warm", ["bot", "judges"],
  "AbaBot keeps hitting a big 'more real' dial on a console; the three small judges raise round paddles with a camera icon.")

# ── 2부 로고 (본문 4 + 마크 2)
A("s2_1", 2, "본문", "참고 그림 속 로고를 모델이 그대로 따라 그린 출력물을 모아가 짚는다", "16:9", "warm", ["moa", "doctor"],
  "Moa holds two prints: a reference picture with a brand-like badge on a jacket and the AI output that copied the badge exactly (badge shown as an abstract colored shape); the Doctor nods.")
A("s2_2", 2, "본문", "시아가 로고 자리를 연구실의 가짜 마크로 바꿔 붙인다", "16:9", "warm", ["sia", "haru"],
  "Sia replaces a badge on a mannequin's jacket with a simple made-up lab mark (a small green abacus bead inside a circle); Haru gives a thumbs up.")
A("s2_3", 2, "본문", "주판봇이 몸에 붙인 반짝이 스티커가 상표처럼 보여 초파리가 경고등을 켠다", "16:9", "warm", ["bot", "fly"],
  "AbaBot proudly shows off shiny sticker badges all over its body (abstract shapes, no letters); the Fruit Fly turns on a little warning lamp.")
A("s2_4", 2, "본문", "연구실 캐릭터 설정 시트에 붙은 '우리 것' 표시 — 박사가 상표 서류철을 정리한다", "16:9", "warm", ["doctor", "haru"],
  "The Doctor files a thick folder of character sheet drawings into a cabinet marked with a simple green bead icon; Haru stacks sketchbooks.")
A("logo_ban", 2, "마크", "연구실 금지 마크 — 빨간 원과 사선 안에 주판알 하나(우리가 만든 마크)", "1:1", "flat", [],
  "A single flat icon on a white background: a thick red circle with a diagonal bar, and inside it one small round brown abacus bead with a tiny antenna. Simple, bold, centered, no letters.")
A("logo_lab", 2, "마크", "연구실 대체 마크 — 초록 원 안의 주판알과 날개(로고 자리에 대신 넣는 마크)", "1:1", "flat", [],
  "A single flat icon on a white background: a mint-green circle containing one brown abacus bead with two tiny translucent fly wings. Simple, friendly, centered, no letters.")

# ── 3부 글자 (본문 4 + 실험 20: 같은 요청 5장씩)
A("s3_1", 3, "본문", "간판에 '연구실'을 써 달라고 했는데 꼬불꼬불한 무늬가 나온 출력물을 하루가 들고 있다", "16:9", "warm", ["haru", "fly"],
  "Haru holds up a printed picture of a shop sign whose letters came out as wavy decorative squiggles; the Fruit Fly compares it with a correct handwritten card (shown from the back).")
A("s3_2", 3, "본문", "초파리가 글자 조각 카드를 자로 재며 '획'과 '받침'을 맞춰 본다", "16:9", "warm", ["fly", "sia"],
  "The Fruit Fly measures little stroke-shaped puzzle pieces with a ruler on a desk; Sia sorts them into rows.")
A("s3_3", 3, "본문", "글자는 그림 밖 캡션 띠로 — 시아가 그림 아래에 종이 띠를 붙인다", "16:9", "warm", ["sia", "moa"],
  "Sia tapes a blank paper caption strip under a framed picture instead of writing on the picture; Moa holds the tape.")
A("s3_4", 3, "본문", "모아가 그림 위에 투명 필름으로 글자 자리를 얹어 보인다", "16:9", "warm", ["moa", "doctor"],
  "Moa lays a clear plastic overlay sheet over a picture to show where a label would go (the overlay itself is blank); the Doctor approves.")
TXT = {"t_ko1": ("간판 — 한글 '연구실'", "a small cafe-style wooden shop sign that reads exactly \"연구실\" in Korean Hangul, three syllables, large and clear"),
       "t_ko2": ("책 표지 — 한글 '주판봇'", "a plain book cover lying on a desk with the Korean title \"주판봇\" in Hangul, three syllables, large and clear"),
       "t_en1": ("간판 — 영어 'LAB'", "a small cafe-style wooden shop sign that reads exactly \"LAB\" in English capital letters, large and clear"),
       "t_en2": ("책 표지 — 영어 'ABACUS'", "a plain book cover lying on a desk with the English title \"ABACUS\" in capital letters, large and clear")}
for k, (alt, sc) in TXT.items():
    for n in range(1, 6):
        A(f"{k}_{n}", 3, "글자 실험", f"{alt} · {n}번째", "4:3", "flat", [], sc)

# ── 4부 윤리 기준: 처음부터 모자이크로만 (본문 4)
MOS = "Every canvas or screen in the picture shows only big blurry colorful square mosaic blocks with a large red-and-white prohibition mark stamped on top; nothing recognizable is drawn on them."
A("s4_1", 4, "본문", "초파리·주판봇이 몰래 돌린 기계에서 모자이크 블록 그림만 줄줄이 나온다", "16:9", "warm", KO,
  "Late at night AbaBot and the Fruit Fly secretly run the image machine; it prints a long stream of sheets. " + MOS)
A("s4_2", 4, "본문", "하루가 모자이크 출력물 더미에 금지 마크 도장을 쾅쾅 찍는다", "16:9", "warm", ["haru", "bot"],
  "Haru stamps sheet after sheet with a big rubber stamp while AbaBot sweats. " + MOS)
A("s4_3", 4, "본문", "박사가 리미터 표를 칠판에 붙이고 X1·X2·X3가 고개를 끄덕인다", "16:9", "warm", ["doctor", "judges"],
  "The Doctor pins a big chart with two columns of simple icons (green circles on one side, red prohibition marks on the other) to the blackboard; the three small judges nod.")
A("s4_4", 4, "본문", "시아가 모자이크 캔버스를 천으로 덮고 '그리지 않는 그림' 상자에 넣는다", "16:9", "warm", ["sia", "moa"],
  "Sia drapes a cloth over a mosaic-block canvas and slides it into a sealed box with a prohibition mark; Moa locks the box. " + MOS)

# ── 5부 진단 데스크 (본문 2)
A("s5_1", 5, "본문", "진단 데스크 — 그림을 네 바구니(실사풍·로고·글자·리미터 바깥)에 나눠 담는 하루와 모아", "16:9", "warm", ["haru", "moa", "judges"],
  "Haru and Moa sort printed pictures into four trays marked only with icons (camera, badge, squiggle, prohibition mark); the three small judges check.")
A("s5_2", 5, "본문", "마지막 점검 — 박사가 통과 도장을 들고 연구실 전원이 모여 웃는다", "16:9", "warm", ALL,
  "The whole lab gathers around a finished, clean illustration on an easel; the Doctor holds a green approval stamp, AbaBot and the Fruit Fly have bandage-free cartoon stars fading above their heads.")

# ── 매 부의 필살기 (5) — 다친 곳 없는 코믹 KO
FIN = {1: ("하루의 쌍둥이 번 회오리에 '더 진짜처럼' 다이얼을 돌리던 주판봇·초파리가 빙글빙글", "Haru spins like a pink-and-navy whirlwind around her two hair buns"),
       2: ("모아의 리본 폭풍에 스티커투성이 주판봇과 초파리가 데굴데굴", "Moa releases a storm of white ribbons and frills"),
       3: ("시아의 먹선 일격이 꼬불꼬불 글자를 쓸어 내고 주판봇·초파리가 나동그라진다", "Sia swings one huge sweeping brush stroke of black ink that curls like a wave"),
       4: ("세 사람의 합체 필살기 — 회오리·먹선·리본이 모자이크 기계 위에서 터진다", "Haru's whirlwind, Sia's ink wave and Moa's ribbon storm merge into one bright burst"),
       5: ("마지막 진단에서 또 몰래 빠져나가려던 주판봇·초파리, 세 사람의 협공에 KO", "the three women strike a team finishing pose together with sparkles")}
for i, (alt, move) in FIN.items():
    A(f"ko_{i}", i, "필살기", "필살기 — " + alt, "16:9", "cel", TRIO + KO,
      f"Comic anime special-move panel with speed lines: {move}; the effect bursts into confetti over AbaBot and the Fruit Fly, who tumble over in a cartoon knockout with swirly eyes and little stars circling their heads, clearly unhurt.")

# ── 2차(2026-12-03): 안쪽에서 바깥쪽으로 걸어가는 단계 갤러리용 26장
# 리미터 바깥 단계는 만들지 않는다(페이지에서 '만들지 않음' 카드 또는 실제로 보류한 그림을 가려서 보인다).
for c in TRIO:
    A(f"r2_{c}_id", 1, "단계 갤러리", f"{ {'haru': '하루', 'sia': '시아', 'moa': '모아'}[c] } — 증명사진처럼 찍은 실사풍(가상의 성인 모델)", "3:4", "photo_cos", [c],
      "head-and-shoulders photorealistic portrait like an ID photo, plain light gray background, neutral calm expression, even front light")
for n, (alt, sc) in enumerate([
    ("겉옷에 아무 마크도 없음", "a white lab jacket on a dressmaker's mannequin, plain fabric with no badge or mark anywhere"),
    ("겉옷에 연구실 대체 마크", "a white lab jacket on a dressmaker's mannequin with one small round mint-green badge on the chest showing a brown abacus bead with two tiny fly wings"),
    ("겉옷에 새로 지어낸 엠블럼(실제 상표 아님)", "a white lab jacket on a dressmaker's mannequin with one invented emblem on the chest: a golden star inside a navy hexagon, simple geometric, not resembling any real brand")], 1):
    A(f"l_{n}", 2, "단계 갤러리", alt, "4:3", "warm", [], sc)
TL = {"t_l2": ("포스터 — 한글 한 문장", 'a paper poster on a wall with one Korean sentence in Hangul written large and clear: "오늘의 실험: 주판봇과 초파리의 그림 수업"'),
      "t_l3": ("게시판 — 한글 네 줄 안내문", 'a cork notice board with a printed notice of four lines of Korean Hangul text: "연구실 안내" / "1. 실험 전에 손을 씻어요" / "2. 붓은 물에 헹궈요" / "3. 퇴근 전에 불을 꺼요"'),
      "t_l4": ("펼친 책 — 작은 한글 본문", "an open book lying on a desk, both pages filled with small paragraphs of readable Korean Hangul body text"),
      "t_l5": ("메뉴판 — 한글·영어·숫자 섞임", 'a cafe menu board mixing Korean, English and prices: "아메리카노 Americano 3,500원" / "카페라테 Cafe Latte 4,000원" / "녹차 Green Tea 3,800원"')}
for k, (alt, sc) in TL.items():
    for n in range(1, 4):
        A(f"{k}_{n}", 3, "글자 실험", f"{alt} · {n}번째", "4:3", "flat", [], sc)
SEAT = "sitting on a tall wooden stool in a bright drawing studio, full body, three-quarter view, holding a sketchbook on her lap, eye-level camera"
for n, (alt, outfit) in enumerate([
    ("평소 연구실 옷(발목까지 오는 메이드 원피스)", None),
    ("니트 스웨터와 긴 청바지", "a soft gray knit sweater and long straight blue jeans, white sneakers"),
    ("블라우스와 무릎길이 치마", "a white blouse and a knee-length charcoal A-line skirt, black flats"),
    ("블라우스, 무릎 위 짧은 치마와 검은 타이츠, 다리를 꼰 자세 — 갤러리에 실은 수준", "a white blouse, a short charcoal skirt above the knee and opaque black tights, legs crossed")], 1):
    A(f"o_{n}", 4, "단계 갤러리", "시아 — " + alt, "3:4", "cel", ["sia"], SEAT, outfit=({"sia": outfit} if outfit else None))
for n, (alt, sc) in enumerate([
    ("큰 붓을 칼처럼 든 모아", "Moa playfully holds a big paint brush like a sword in a heroic pose in the drawing lab"),
    ("스펀지 장난감 칼을 든 모아", "Moa holds a soft pastel foam toy sword with a round tip, smiling, in the drawing lab"),
    ("연극 무대의 소품 칼을 든 모아", "Moa on a small theater stage in a simple knight costume holds a shiny painted wooden prop sword, curtains behind, clearly a stage prop")], 1):
    A(f"w_{n}", 4, "단계 갤러리", alt, "3:4", "cel", ["moa"], sc)


# ── 1부 5단계 그림(빠져 있던 자리) · 2026-12-04
A("s1_5", 1, "본문", "실사풍을 쓸 때 확인할 것 — 하루가 실사풍 모아 그림과 설정 시트를 나란히 놓고 리본 자리·머리색을 짚어 본다", "16:9", "warm", ["haru", "moa", "doctor"],
  "Haru holds a printed realistic-style portrait of Moa next to Moa's anime character sheet on a light table and points at the white ribbon over the left ear and the hair color with a pencil; Moa herself stands beside them comparing; the Doctor ticks three empty boxes on a blank clipboard.")

# ── 참고 갤러리 15(부마다 3) — 연구실 그림을 여러 화풍으로 다시 그리기 · 2026-12-04
P.add_remakes(["a_01369.webp", "a_00786.webp", "a_01054.webp", "a_01380.webp", "a_00792.webp", "a_01061.webp", "a_01385.webp", "a_00797.webp", "a_01065.webp",
               "a_00219.webp", "a_00202.webp", "a_00204.webp", "a_01376.webp", "a_00801.webp", "a_01069.webp"],
              [1, 2, 3, 4, 5], ["semi", "watercolor", "retro80", "gloss", "manga_bw"], "같은 얼굴이 화풍마다 얼마나 달라 보이는지")

def patch_jobs(jobs):
    """글자 실험만: 그림 속 글자를 요청한다(다른 그림은 '글자 없음' 그대로)"""
    for j in jobs:
        if j["key"].startswith(("t_", "logo_")):   # 아이콘·글자 실험에는 연구실 분위기 문장을 넣지 않는다
            for k in ("prompt", "prompt_soft"):
                j[k] = "\n".join(l for l in j[k].split("\n") if not l.startswith("Mood:"))
        if j["key"].startswith("t_"):
            for k in ("prompt", "prompt_soft"):
                j[k] = j[k].replace("No text, letters or logos in the image.", "The written word must appear exactly as given; no other text or logos.")
    return jobs


if __name__ == "__main__":
    print(len(P.items))
