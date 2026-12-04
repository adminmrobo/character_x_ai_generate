# -*- coding: utf-8 -*-
"""생성 특별편 3 「연구실 히어로즈 — 게임 캐릭터 에셋과 이펙트」 · 그림 요청 꾸러미 (2026-12-03, GPT 이미지 API)
python3 build/make_gpt_jobs.py g8
게임 에셋 명세서의 짜임(T포즈 3면 · 모듈러 의상 · PBR 텍스처 맵 · 애니메이션 상태 · VFX · LOD · UV · 최종 시트)만 참고한다.
참고한 명세서의 원작 캐릭터 디자인은 쓰지 않는다.
플레이어: 하루·시아·모아 / 빌런 1: 초파리 연구원(주판봇은 빌런의 조종 메카로 제안) / NPC: X1·X2·X3"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))
from req_lib import Pack

MOOD = "Mood: clean game-studio presentation, neutral gray background, even lighting."
P = Pack("g8", "생성특별편3 연구실 히어로즈 게임 에셋 — 캐릭터 × 인공지능", ROOT, MOOD)
A = P.add
ALL = ["haru", "sia", "moa", "doctor", "fly", "bot"]
TRIO = ["haru", "sia", "moa"]
NAME = {"haru": "하루", "sia": "시아", "moa": "모아", "fly": "초파리(빌런)"}
SKILL = {
 "haru": ("쌍둥이 번 회오리", "a pink-and-navy spinning whirlwind with sparkles", "pink and navy"),
 "sia": ("먹선 일격", "one huge sweeping wave of black ink with silver splashes", "black ink and silver"),
 "moa": ("리본 폭풍", "a storm of white ribbons and lace frills with warm golden light", "white and gold"),
 "fly": ("겹눈 스캐너 · 케이블 폭주", "a red scanning grid from its compound eyes and whipping colorful cables with green sparks", "red and teal"),
}
NOTEXT = " No text labels anywhere; leave empty space where labels would go."

# ── 표지(픽셀) 6
A("cover_index", 0, "표지", "특별편 3 표지 — 게임 타이틀 화면처럼 선 하루·시아·모아, 뒤에 빌런 초파리와 메카 주판봇", "16:9", "pixel", ALL,
  "A video-game title-screen composition: Haru, Sia and Moa stand heroically in front; behind them the Fruit Fly grins as a villain riding AbaBot like a small mech; three small NPC mascots peek from the corners.")
for i, (alt, ch, sc) in enumerate([
    ("1부 표지 — T자로 팔을 벌린 하루와 옆에서 줄자를 대는 박사", ["haru", "doctor"], "Haru stands in a T-pose on a turntable; the Doctor measures her arm span with a tape measure."),
    ("2부 표지 — 옷 부품이 하나씩 떠올라 모아에게 입혀진다", ["moa", "sia"], "Separate outfit pieces float in the air and snap onto Moa one by one; Sia watches with a tablet."),
    ("3부 표지 — 시아의 먹선 이펙트가 입자로 흩어지는 순간", ["sia", "fly"], "Sia swings a giant brush and the ink wave breaks into countless small glowing particles; the Fruit Fly takes notes."),
    ("4부 표지 — 멀어질수록 단순해지는 세 하루(가까이·중간·멀리)", ["haru", "bot"], "Three copies of Haru stand at different distances on a road; the farthest one is drawn with fewer, simpler shapes; AbaBot points a camera."),
    ("5부 표지 — 빌런 초파리와 메카 주판봇, 마을 입구의 NPC 셋", ["fly", "bot", "judges"], "The Fruit Fly sits on top of AbaBot like a tiny villain pilot at a village gate; the three small NPC mascots wave from a market stall."),
], 1):
    A(f"cover_p{i}", i, "표지", alt, "16:9", "pixel", ch, sc)


def sheets(c, tag, who_ko, role):
    sk, fx, col = SKILL[c]
    A(f"{tag}_1front", 1, "T포즈", f"{who_ko} — T포즈 정면(와이어프레임을 옅게 겹침)", "2:3", "game_asset", [c],
      f"Full-body {role} game character model of this character in a T-pose, front view, with a faint thin wireframe mesh overlay on the body." + NOTEXT)
    A(f"{tag}_2turn", 1, "T포즈", f"{who_ko} — T포즈 앞·옆·뒤", "16:9", "game_asset", [c],
      f"The same {role} game character model in a T-pose shown three times in a row: front, left side, back, all at the same height." + NOTEXT)
    A(f"{tag}_3outfit", 2, "모듈러 의상", f"{who_ko} — 의상 부품 분리(옷·겉옷·소매·신발·장신구)", "16:9", "game_asset", [c],
      f"Modular outfit breakdown sheet: the assembled {role} character in the center and her or its separate outfit pieces (main outfit, outer layer, sleeves, shoes, accessory) floating around with thin arrows." + NOTEXT)
    A(f"{tag}_4pbr", 2, "PBR 텍스처", f"{who_ko} — 텍스처 맵 다섯 장(색·요철·거칠기·금속·발광)", "16:9", "game_asset", [c],
      f"Five small panels of the same {role} character showing texture maps: base color, a blue-purple normal map, a grayscale roughness map, a black-and-white metallic mask, and a black emissive map where only the {col} glowing parts light up." + NOTEXT)
    A(f"{tag}_5anim", 3, "애니메이션", f"{who_ko} — 애니메이션 상태 여섯 컷(대기·걷기·달리기·기술·상호작용·표정)", "16:9", "game_asset", [c],
      f"Six animation keyframe thumbnails of the {role} character in a 3 by 2 grid: idle, walk, run, skill cast, interaction (reading a sketchbook), and a facial emote." + NOTEXT)
    A(f"{tag}_6vfx", 3, "VFX", f"{who_ko} — 기술 이펙트 '{sk}' 세 단계와 아이콘", "16:9", "game_asset", [],
      f"Visual-effect asset sheet on a dark checkered transparent background: three stages of one skill effect ({fx}) — a small charging orb, the burst, and a fading trail — plus four round flat skill icons in the same {col} colors. No characters, no text.")
    A(f"{tag}_7lod", 4, "LOD", f"{who_ko} — 가까이·중간·멀리 세 단계 모델(LOD)", "16:9", "game_asset", [c],
      f"The same {role} character model shown three times side by side: high detail, medium detail with merged shapes, and low detail with a very simple silhouette and visible flat polygons." + NOTEXT)
    A(f"{tag}_8uv", 4, "UV", f"{who_ko} — 펼친 텍스처 지도(UV 배치)", "16:9", "flat", [c],
      f"A UV layout sheet: the flattened texture islands of this {role} character (hair, face, body, outfit, shoes, accessory) laid out without overlapping inside a square grid, painted in the character's colors on a dark background." + NOTEXT)
    A(f"{tag}_9final", 5, "최종 시트", f"{who_ko} — 최종 프레젠테이션 시트", "16:9", "game_asset", [c],
      f"Final presentation sheet of the {role} character: a large hero pose on the left, small turnaround silhouettes, color swatches, material spheres, animation thumbnails and effect previews arranged in tidy panels on the right." + NOTEXT)


for c in TRIO:
    sheets(c, f"p_{c}", NAME[c], "playable hero")
sheets("fly", "v_fly", NAME["fly"], "villain")
# 주판봇: 빌런의 조종 메카(제안)
A("v_bot_mech", 5, "빌런 메카", "주판봇 — 초파리가 조종하는 보스 메카(제안)", "16:9", "game_asset", ["bot", "fly"],
  "AbaBot redesigned as a chunky boss mech for a game, with the tiny Fruit Fly sitting in a glass cockpit on top, abacus beads glowing as weak points, T-pose-like stance on tank treads." + NOTEXT)

# ── NPC X1·X2·X3 (각 2장)
NPC = {
 "x1": ("X1(분홍 리본)", "the one with a pink side-ponytail bow", "a friendly quest-giver who hands out sketchbook missions at the lab gate"),
 "x2": ("X2(베레모·안경)", "the one with a brown beret and teal round glasses", "a shopkeeper who sells brushes and paints at a small market stall"),
 "x3": ("X3(고양이 귀)", "the one with a cat-ear hood and yellow pompoms", "a guide who points the way on a signpost with blank arrow boards"),
}
for k, (ko, look, role) in NPC.items():
    A(f"n_{k}_1turn", 5, "NPC", f"NPC {ko} — 앞·옆·뒤", "16:9", "game_asset", ["judges"],
      f"Game NPC model sheet of only one of the three small dark navy mascots from the attached image — {look} — shown front, side and back, same height." + NOTEXT)
    A(f"n_{k}_2scene", 5, "NPC", f"NPC {ko} — 게임 속 역할 장면", "16:9", "cel", ["judges", "haru"],
      f"In-game scene: only one small dark navy mascot ({look}) as {role}; Haru as the player character talks to it; an empty speech bubble floats above." + NOTEXT)

# ── 본문 6 + 필살기 1
BODY = [
 (1, "박사가 설정 시트와 게임 모델의 차이를 칠판에 나란히 붙인다", ["doctor", "haru"], "The Doctor pins a 2D character sheet and a gray 3D game model printout side by side on a board; Haru compares the arm positions."),
 (2, "모아가 '겉옷만 따로 흔들리게' 하려고 겉옷 부품을 떼어 든다", ["moa", "fly"], "Moa holds up a detached cape-like outer layer of an outfit model while the Fruit Fly blows on it with a tiny fan to show it fluttering."),
 (2, "시아가 다섯 장의 텍스처 맵을 투명 필름처럼 겹쳐 본다", ["sia", "doctor"], "Sia overlays five transparent colored sheets on a light table to show how layered texture maps combine; the Doctor approves."),
 (3, "하루의 기술 연습 — 입자 개수 다이얼을 올리자 회오리가 풍성해진다", ["haru", "bot"], "Haru practices her spinning whirlwind skill while AbaBot turns a dial; the whirlwind grows from a few sparkles to a rich swirl."),
 (4, "주판봇이 멀리 있는 캐릭터까지 고해상도로 그리려다 과열된다", ["bot", "fly"], "AbaBot overheats with steam coming out while trying to render far-away tiny characters in full detail; the Fruit Fly fans it."),
 (5, "보스전 직전 — 마을 NPC 셋이 플레이어 셋에게 길을 알려 준다", TRIO + ["judges"], "Haru, Sia and Moa as game heroes receive directions from the three small mascot NPCs at a village gate before a boss fight."),
]
cnt = {}
for part, alt, ch, sc in BODY:
    cnt[part] = cnt.get(part, 0) + 1
    A(f"s{part}_{cnt[part]}", part, "본문", alt, "16:9", "warm", ch, sc)
A("ko_1", 5, "필살기", "보스전 — 세 사람의 합체 필살기에 빌런 초파리와 메카 주판봇이 KO", "16:9", "cel", TRIO + ["fly", "bot"],
  "Video-game boss-fight finish in comic anime style: Haru's pink-and-navy whirlwind, Sia's black ink wave and Moa's white ribbon storm merge into one burst of confetti; the villain Fruit Fly and mech AbaBot tumble over with swirly eyes and stars, clearly unhurt; no health bars, no text.")



# ── 최종 시트 꾸러미 40 — 게임 에셋 명세서의 파일 순서·형식(01~10)을 그대로 따른다 · 2026-12-04
# 01~03 T포즈(세로 2:3) → 04 모듈러 의상 → 05 PBR 텍스처 맵 → 06 애니메이션 키프레임 → 07 VFX → 08 LOD → 09 UV → 10 최종 프레젠테이션 시트(가로 16:9)
# 그림 안 글자는 넣지 않고, 이름표 자리는 빈 띠로 둔다(이름표는 페이지 캡션과 명세서 문서가 맡는다).
FS = {
 "haru": dict(en="Haru", role="playable hero",
   parts=["A01 main outfit: lavender hoodie with white drawstrings over a white t-shirt and blue jeans",
          "A02 outer layer (cloth simulation): open white knee-length lab coat",
          "A03 sleeves: the lab coat's long white sleeves as a separate piece",
          "A04 shoes: white-and-lavender sneakers",
          "A05 glowing accessory: a small pink-and-navy sparkle star emblem that glows"],
   uv="hair (pink with navy streaks, two buns), face, hoodie, lab coat, jeans, sneakers, star emblem"),
 "sia": dict(en="Sia", role="playable hero",
   parts=["A01 main outfit: charcoal-black long-sleeved ankle-length maid dress with a large gray collar bow",
          "A02 outer layer (cloth simulation): long white frilled apron",
          "A03 sleeves: black sleeves with white cuffs as a separate piece",
          "A04 shoes: black low-heeled strap shoes",
          "A05 glowing accessory: a small silver ink-drop emblem that glows"],
   uv="hair (straight jet-black), face, maid dress, apron, sleeves, shoes, ink-drop emblem"),
 "moa": dict(en="Moa", role="playable hero",
   parts=["A01 main outfit: white blouse with a red and navy plaid bow tie and a long navy skirt",
          "A02 outer layer (cloth simulation): white frilled apron",
          "A03 sleeves: camel knit cardigan sleeves as a separate piece",
          "A04 shoes: brown loafers",
          "A05 glowing accessory: the white frilled headband with the white ribbon (worn over her left ear) glowing softly gold"],
   uv="hair (ash-beige wavy), face, blouse, cardigan, apron, skirt, loafers, headband and ribbon"),
 "fly": dict(en="FruitFly", role="villain",
   parts=["A01 main outfit: tiny white lab coat",
          "A02 outer layer (physics simulation): two translucent wings",
          "A03 limbs: colorful dangling cables as a separate piece",
          "A04 headgear: retro dark blue helmet with a yellow-white stripe",
          "A05 glowing accessory: the red compound-eye visor that glows"],
   uv="helmet, red compound eyes, body, lab coat, wings, cables"),
}
NOLAB = " Leave thin empty label bars where captions would go, with no letters or numbers in them."
for c, f in FS.items():
    nm, role = f["en"], f["role"]
    sk, fx, col = SKILL[c]
    ko = NAME[c]
    key = lambda n, t: f"{n:02d}_{nm}_{t}"
    for n, t, ko_t, view in ((1, "TPose_Front", "T포즈 정면", "front view"), (2, "TPose_Back", "T포즈 후면", "back view"), (3, "TPose_Side", "T포즈 측면", "left side view (profile)")):
        A(key(n, t), 5, "최종 시트 꾸러미", f"{ko} — {n:02d} {ko_t}(와이어프레임을 옅게 겹침)", "2:3", "game_asset", [c],
          f"Asset sheet {n:02d} of 10. Full-body {role} game character model of this character standing in a rigging-ready T-pose, {view}, whole body from head to feet centered, "
          f"with a faint thin white wireframe mesh overlay over the body and outfit. Soft gray studio gradient background, even lighting." + NOTEXT)
    A(key(4, "Modular_Outfit_Assets"), 5, "최종 시트 꾸러미", f"{ko} — 04 모듈러 의상 에셋(부품 다섯 개 분리)", "16:9", "game_asset", [c],
      f"Asset sheet 04 of 10, modular outfit breakdown on a light gray background. The assembled {role} character with a faint wireframe overlay stands in the center; "
      "five separated outfit pieces float around her or it, each connected to the body by a thin gray arrow: top-left " + f["parts"][0] + "; top-right " + f["parts"][1] +
      "; middle-left " + f["parts"][2] + "; bottom-left " + f["parts"][3] + "; bottom-right " + f["parts"][4] + "." + NOLAB)
    A(key(5, "PBR_Texture_Maps"), 5, "최종 시트 꾸러미", f"{ko} — 05 PBR 텍스처 맵(색·요철·거칠기·금속·발광)", "16:9", "game_asset", [c],
      f"Asset sheet 05 of 10, PBR texture map samples on a dark charcoal background. Five panels in two rows (three on top, two below), each showing the same front-facing {role} character: "
      f"1 base color (albedo) in full color, 2 normal map in blue-purple tones, 3 roughness map in grayscale, 4 metallic mask in black and white, "
      f"5 emissive map that is almost all black where only the {col} glowing parts light up. Each panel has a thin empty dark header bar." + NOLAB,
      extra="Background for this sheet: dark charcoal, not gray.")
    A(key(6, "Animation_Keyframe_Preview"), 5, "최종 시트 꾸러미", f"{ko} — 06 애니메이션 키프레임(대기·달리기·기술 시전·책 읽기·웃음·집중)", "16:9", "game_asset", [c],
      f"Asset sheet 06 of 10, animation keyframe preview: six rounded thumbnail panels in a 3 by 2 grid on a white sheet, light gray panel backgrounds. "
      f"Top row full body: idle (relaxed breathing pose with a few {col} sparkles), run (dynamic running, hair and clothes flowing), skill cast (gathering {col} energy in the hands). "
      f"Bottom row: interaction (sitting and reading a sketchbook with a curious face), smile emote (bust close-up, happy smile), focus emote (bust close-up, determined look with softly glowing eyes)." + NOLAB)
    A(key(7, "VFX_Assets"), 5, "최종 시트 꾸러미", f"{ko} — 07 VFX 에셋 '{sk}'(구슬·기술·폭발·아이콘)", "16:9", "game_asset", [],
      f"Asset sheet 07 of 10, visual-effect assets on a dark charcoal sheet, four panels in a 2 by 2 grid, the first three on a gray-and-dark checkered transparency background: "
      f"1 a glowing energy orb in {col} with small particles, 2 the skill effect burst ({fx}), 3 the ultimate burst as a large glowing magic circle in {col} with floating particles, "
      f"4 a UI icon set: one flat element symbol plus four round flat skill icons with gold rims in {col}. No characters." + NOLAB,
      extra="Background for this sheet: dark charcoal, not gray.")
    A(key(8, "LOD_Comparison"), 5, "최종 시트 꾸러미", f"{ko} — 08 LOD 비교(고·중·저해상도)", "16:9", "game_asset", [c],
      f"Asset sheet 08 of 10, LOD comparison on a light gray gradient background: the same {role} character model standing three times side by side at the same height, front view. "
      "Left: high detail, full color and every small accessory. Middle: medium detail, smaller details merged, slightly flatter shading. "
      "Right: low detail shown as a pale white-gray model with a visible coarse wireframe and a simplified silhouette with large flat polygons." + NOLAB)
    A(key(9, "UV_Layout"), 5, "최종 시트 꾸러미", f"{ko} — 09 UV 레이아웃(펼친 텍스처 조각 배치)", "16:9", "game_asset", [c],
      f"Asset sheet 09 of 10, UV layout overview on a dark charcoal background: a large square board with a thin light grid in the center; inside it the flattened texture islands of this character "
      f"({f['uv']}) are laid flat without overlapping, painted in the character's own colors with thin outlines — hair islands at the top, body in the upper center, the main outfit as the largest piece in the center, "
      "sleeves on the left, the outer layer on the right, shoes at the bottom, small accessories at the lower left." + NOLAB,
      extra="Background for this sheet: dark charcoal, not gray.")
    A(key(10, "Final_Presentation_Sheet"), 5, "최종 시트 꾸러미", f"{ko} — 10 최종 프레젠테이션 시트(01~09를 한 장에)", "16:9", "game_asset", [c],
      f"Asset sheet 10 of 10, final integrated presentation sheet on an off-white page with thin divider lines and an empty title bar at the top. "
      f"Left column: a row of four small gray turnaround silhouettes of the {role} character (front, three-quarter, side, back), and below it a wireframe topology view (one gray silhouette next to the same figure with a green grid overlay). "
      f"Middle column: a row of four color swatch squares in the character's palette; three material preview spheres (fabric, metal, glow); five small animation state thumbnails (idle, walk, attack, skill cast, win pose); "
      f"four horizontal LOD bars of decreasing length with three tiny model thumbnails; a few empty lines for a file list. "
      f"Right column: two round UI icon samples and three small effect previews in {col} with two thin rings." + NOLAB)

# ── 참고 갤러리 15(부마다 3) — 연구실 그림을 게임 화풍으로 다시 그리기 · 2026-12-04
P.add_remakes(["a_01133.webp", "a_00823.webp", "a_00938.webp", "a_01203.webp", "a_00858.webp", "a_01042.webp", "a_01236.webp", "a_00830.webp", "a_01188.webp",
               "a_01226.webp", "a_01115.webp", "a_00970.webp", "a_01222.webp", "a_01117.webp", "a_01163.webp"],
              [1, 2, 3, 4, 5], ["game_asset", "cg3d", "cel", "chibi_sticker"], "같은 동작을 게임 화풍으로")

def patch_jobs(jobs):
    """NPC 그림: 평가단 셋의 설명을 그 그림의 한 명 설명으로 바꾼다"""
    import req_lib as L
    three = L.who("judges")
    for j in jobs:
        if j["key"].startswith("n_x"):
            look = NPC[j["key"][2:4]][1].replace("the one with ", "")
            one = f"one small dark navy silhouette mascot with white dot eyes and {look}"
            for k in ("prompt", "prompt_soft"):
                j[k] = j[k].replace(three, one)
        m = re.match(r"^(\d\d)_([A-Za-z]+)_", j["key"])
        if m and m.group(1) != "01":   # 최종 시트 꾸러미 02~10: 01 정면 모델을 먼저 만들고 그 모델을 기준으로
            nm = m.group(2)
            if m.group(1) == "10":
                outs = [f"out:{n}_{nm}_{t}" for n, t in (("01", "TPose_Front"), ("04", "Modular_Outfit_Assets"), ("06", "Animation_Keyframe_Preview"), ("07", "VFX_Assets"), ("08", "LOD_Comparison"))]
                line = "The first attached images are this character's own asset sheets 01, 04, 06, 07 and 08; gather their model, colors, poses and effects into the final sheet."
            elif m.group(1) == "07":
                outs = [f"out:01_{nm}_TPose_Front"]
                line = "The attached image is this character's own game model (asset sheet 01); take only its colors and motifs for the effects. Do not draw the character in this sheet."
            else:
                outs = [f"out:01_{nm}_TPose_Front"]
                line = "The first attached image is this character's own game model (asset sheet 01, T-pose front); keep exactly the same model, outfit and colors."
            j["refs"] = outs + [r for r in j["refs"] if r not in outs]
            for k in ("prompt", "prompt_soft"):
                j[k] = j[k].replace("\n", "\n" + line + "\n", 1)
    return jobs


if __name__ == "__main__":
    print(len(P.items))
