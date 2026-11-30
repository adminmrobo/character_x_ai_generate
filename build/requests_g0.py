# -*- coding: utf-8 -*-
"""생성편 0 · 그림 요청 꾸러미 (107장). python3 build/requests_g0.py
표지 7 · 본문 20 · 개념 일러스트 12 · 참고 갤러리 58(참고 그림 + 다시 그리기) · 직접 만들기 B 10
작화 선생님 설정 시트와 패러디 장면 두 장은 분류편 0에서 만든 그림을 첨부·재사용한다(teacher_sheet.png)."""
import os, sys, csv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))
from req_lib import Pack

P = Pack("g0", "생성편0 규칙으로조립해그리기 — 캐릭터 × 인공지능", ROOT,
         "Mood: a parts catalog and art workshop — drawers of hair pieces and accessories, sketchbooks, warm colors; white or very light background.")
A = P.add
ALL = ["haru", "sia", "moa", "doctor", "fly", "bot"]

A("cover_index", 0, "표지", "생성편 0 표지 — 부품 서랍에서 머리·눈·장식을 꺼내 얼굴을 조립하는 연구실", "16:9", "pixel", ALL + ["teacher"],
  "a sunny lab workshop with a huge wall of small drawers holding hair pieces, eyes and ribbons; AbaBot assembles a big face puzzle on a table; the Drawing Teacher watches with a sketchbook; Haru, Sia and Moa hand him parts; the Fruit Fly carries a tiny ribbon")
for i, s in enumerate([
    "AbaBot snaps a pink hair piece and two round buns onto a blank face puzzle on a workbench; Haru holds the matching reference sheet",
    "Sia slides word tiles into a long sentence frame with six empty slots on the wall",
    "Moa opens drawer after drawer in an endless parts cabinet while hair pieces spill out",
    "AbaBot tries to fit a black-and-white hair piece into a colored face puzzle and it does not fit; the Fruit Fly laughs",
    "the Drawing Teacher gently erases one line on AbaBot's assembled face drawing with a pencil eraser; Haru watches",
    "four small assembly workbenches in the lab with Haru, Sia, Moa and AbaBot each building a face"], 1):
    A(f"cover_p{i}", i, "표지", f"{i}부 표지" if i < 6 else "연습장 표지", "16:9", "pixel", ALL + ["teacher"] if i == 5 else ALL, s)

BODY = {
 1: [("부품 하나 = 규칙 하나", ["haru", "bot"], "AbaBot lays out parts on a table like a catalog: a pink hair piece, two round bun pieces, one navy streak strip and a pair of blue eyes; Haru checks them against her own reference sheet"),
     ("7등신 공식", ["teacher", "sia"], "the Drawing Teacher holds a tall drawing of Sia's standing figure next to a column of seven equal stacked ovals showing head units (no numbers); Sia stands beside it with the same height"),
     ("부품이 부딪칠 때", ["moa", "haru"], "a face puzzle where a white headband piece and two bun pieces are trying to occupy the same spot on top of the head, overlapping awkwardly; Moa and Haru look puzzled"),
     ("조립은 설명하기 쉽다", ["doctor", "bot"], "the Professor reads a short parts list card next to AbaBot's assembled face; every part on the face has a matching glowing line to the list")],
 2: [("빈자리를 채우면 문장", ["sia", "fly"], "Sia slides word tiles into a long horizontal sentence frame with six empty slots on a wall (tiles show only simple icons: a person, hair, a dress, a pose, a room, a brush); the Fruit Fly carries one tile"),
     ("고를 수 있는 것만 — 낱말 사전", ["moa", "bot"], "a small drawer cabinet with only a few icon tiles in each drawer; AbaBot searches for a tile that isn't there; Moa shrugs"),
     ("순서와 세기", ["haru", "doctor"], "Haru rearranges the order of the icon tiles in the frame while the Professor turns a small brass knob that makes one tile glow brighter"),
     ("빼고 싶은 것 — 금지어 목록", ["sia", "teacher"], "the Drawing Teacher pins a list of crossed-out icon tiles (a school badge icon, a logo icon) on the wall; Sia removes one such tile from the sentence frame")],
 3: [("특징 다섯 × 값 넷 = 1,024가지", ["moa", "fly"], "a parts cabinet with rows and rows of drawers stretching into the distance; Moa looks up amazed; the Fruit Fly flies along it"),
     ("부품 하나가 늘면 네 배", ["bot", "doctor"], "the parts cabinet multiplies into four cabinets behind it; AbaBot drops a box of eyes; the Professor raises an eyebrow"),
     ("192가지 얼굴, 이름은 셋", ["haru", "sia", "moa"], "a huge wall grid of small assembled face portraits in every combination of hair colors and accessories; only three of them have small golden frames; Haru, Sia and Moa each point at their own framed portrait"),
     ("다 쓰지 못한 조합", ["moa", "teacher"], "a big floor grid where only a small corner of squares has assembled faces; Moa holds a tiny basket of parts; the Drawing Teacher points at the empty rest")],
 4: [("규칙 밖의 조합은 조립 불가", ["bot", "sia"], "AbaBot holds a side-view face outline that has no matching slots for the front-view parts; Sia shakes her head"),
     ("억지로 이으면 이음매", ["moa", "fly"], "an assembled Moa face with a brown hat piece glued on top, the seam clearly visible; the Fruit Fly points at the seam with a tiny brush"),
     ("예외 부품에 또 예외", ["haru", "bot"], "AbaBot adds a 'night-light' cover over the face puzzle, then a 'black-and-white' cover over that, each one a separate awkward layer; Haru watches with a nervous smile"),
     ("공식은 출발점", ["doctor", "haru", "teacher"], "the Professor, Haru and the Drawing Teacher stand at a door that opens to a room full of face drawings; the parts cabinet stays behind them")],
 5: [("아는 것보다 말할 수 있는 것이 적다", ["teacher", "bot"], "the Drawing Teacher holds AbaBot's assembled face and says nothing, pencil hovering; AbaBot waits with an empty notebook"),
     ("예시 그림을 보여 주는 쪽이 빠르다", ["haru", "bot"], "Haru shows AbaBot a fan of many real face drawings of the same character; AbaBot's screen eyes light up"),
     ("조립 대 배움", ["sia", "fly"], "two portraits of Sia side by side on easels: a stiff puzzle-like assembled one and a soft natural hand-drawn one; the Fruit Fly compares them with a loupe"),
     ("다음: 숫자로 배우는 엔진", ["haru", "doctor"], "Haru opens a brass funnel machine (the face engine) while the Professor feeds a stack of face drawings into it")],
}
for i, steps in BODY.items():
    for k, (alt, ch, sc) in enumerate(steps, 1):
        A(f"s{i}_{k}", i, "본문", alt, "16:9", "warm", ch, sc)
B = {
 1: [("s1_3", "부품이 부딪치지 않게", "the headband piece is moved forward onto the forehead line so it no longer overlaps the buns.", "겹침이 사라졌나 · 번 2개 그대로인가"),
     ("s1_4", "부품 목록이 없으면", "remove the parts list card and the glowing lines.", "목록과 선이 사라졌나")],
 2: [("s2_1", "빈자리가 남으면", "two of the six slots in the sentence frame are left empty.", "빈자리 두 개가 보이나 · 시아는 그대로인가"),
     ("s2_4", "금지어를 지우지 않으면", "Sia leaves the crossed-out school badge tile inside the sentence frame.", "금지 타일이 문장 틀에 남았나")],
 3: [("s3_2", "부품이 줄면", "the cabinet shrinks to one quarter instead of multiplying.", "캐비닛이 작아졌나"),
     ("s3_3", "이름이 있는 얼굴이 하나뿐이면", "only ONE portrait in the wall grid has a golden frame (Haru's); Sia and Moa look at the wall confused.", "금테가 하나뿐인가")],
 4: [("s4_2", "이음매가 없게", "the hat piece now blends naturally into the hair with no visible seam.", "이음매가 사라졌나 · 모아 외형 그대로인가"),
     ("s4_1", "옆모습 틀이 있다면", "the side-view outline now has matching slots and the parts fit.", "부품이 맞아 들어갔나")],
 5: [("s5_3", "두 그림이 똑같다면", "both easels now show the same soft natural portrait of Sia.", "두 그림이 같아졌나"),
     ("s5_2", "예시가 한 장뿐이면", "Haru shows only ONE face drawing; AbaBot looks unsure.", "그림이 한 장인가")],
}
for i, lst in B.items():
    for n_, (a, alt, ch, chk) in enumerate(lst, 1):
        P.addB(f"m{i}_{n_}b", i, a, alt, ch, chk)
items = P.items; bs = [x for x in items if x.get("b_of")]; rest = [x for x in items if not x.get("b_of")]; out = []
for x in rest:
    out.append(x); out += [b for b in bs if b["b_of"] == x["key"]]
P.items = out

IL = [
 (1, "작화 선생님이 부품 도감을 펼쳐 보이고 주판봇이 받아 적는 장면", ["teacher", "bot"], "the Drawing Teacher opens a big illustrated parts catalog of hair shapes, eyes and ribbons (pictures only, no text); AbaBot copies at top speed"),
 (1, "패러디 장면(생성 쪽 시점) — 하루가 내민 손을 바라보는 주판봇", ["haru", "bot"], "low gentle view from behind AbaBot kneeling on the lab floor: Haru stands in front of him in sunlight, reaching out her hand with a kind smile"),
 (2, "시아가 빈자리가 뚫린 커다란 문장 틀에 낱말 카드를 끼우는 장면", ["sia"], "Sia on a small step stool slides icon tiles into a giant sentence frame on the wall"),
 (3, "모아가 끝없이 늘어나는 부품 서랍장 앞에서 어리둥절한 장면", ["moa"], "Moa stands in front of an impossibly tall parts cabinet that disappears into the ceiling"),
 (3, "192가지 조립 얼굴이 벽을 가득 채운 장면", ["haru"], "Haru stands small in front of a wall completely covered in little assembled face portraits"),
 (4, "주판봇이 흑백 하루 얼굴을 조립하려다 부품이 맞지 않아 당황하는 장면", ["bot", "haru"], "AbaBot holds a black-and-white hair piece next to a colored face puzzle, sweating; Haru giggles"),
 (5, "작화 선생님이 하루의 조립 얼굴 위에 연필로 선을 살짝 지우는 장면", ["teacher", "haru"], "the Drawing Teacher lightly erases a single line on a drawing of Haru's assembled face; Haru watches over her shoulder"),
 (5, "조립한 얼굴과 배워서 그린 얼굴을 나란히 놓은 장면", ["fly"], "two framed portraits of the same character side by side, one stiff and puzzle-like, one soft and natural; the Fruit Fly sits between them"),
 (6, "연구실 작업대 네 곳에서 하루·시아·모아·주판봇이 각자 조립하는 장면", ["haru", "sia", "moa", "bot"], "four assembly workbenches: Haru builds a face puzzle, Sia arranges sentence tiles, Moa counts drawers, AbaBot inspects odd parts"),
 (0, "고정 장면 ① 연구실 단체 사진 — 생성편 0판", ALL + ["teacher"], "a group photo in the lab workshop: Haru in the center, Sia and Moa beside her, the Professor and the Drawing Teacher behind, the Fruit Fly on Haru's shoulder, AbaBot in front holding a face puzzle; white background"),
 (0, "고정 장면 ② 주판봇의 작업대 — 생성편 0판", ["bot"], "AbaBot's workbench seen from the front: an abacus, a tray of hair pieces and ribbons, a half-assembled face puzzle and a sketchbook; AbaBot leans on it proudly"),
 (0, "부품 도감 한 쪽 — 머리 모양·눈·장식 부품이 가지런히 놓인 그림", [], "a clean flat-lay of character parts on white paper: hair silhouettes in pink, black and beige, pairs of eyes in blue, gray and amber, two round buns, a white frilled headband and a small white ribbon; no text"),
]
for j, (part, alt, ch, sc) in enumerate(IL, 1):
    A(f"il_{j:02d}", part, "개념 일러스트", alt, "16:9", "warm", ch, sc)

def prefer(r, m):
    txt = " ".join(str(r.get(k, "")) for k in ("summary", "pose", "background", "composition", "style"))
    return 2 * sum(k in txt for k in ("시트", "설정", "도감", "작업", "화실", "그림", "책상", "부품", "표정")) + ("화풍" in (r.get("use") or []))
picks = P.pick_refs(58, prefer)   # 갤러리는 모두 참고 그림으로(2026-12-01), 모자라면 다른 트랙 그림 → 다시 그리기
if len(picks) < 58:
    picks = P.pick_refs(58, prefer, reuse_from=("c1",))
lab = list(csv.DictReader(open("/home/claude/character_x_ai/data/ahnboat_dataset/labels.csv", encoding="utf-8-sig")))
src = [r["file"] for r in lab if r["kind"] == "expression" and r["character"] in ("haru", "sia", "moa", "doctor")]
NREM = 58 - len(picks)
rem = src[7::max(1, len(src) // max(1, NREM))][:NREM]
P.add_gallery(picks, [1, 2, 3, 4, 5, 6], "Keep the reference's own art style as described above.")
P.add_remakes(rem, [1, 2, 3, 4, 5, 6], ["warm", "rough", "watercolor", "flat", "retro80", "gloss", "chibi_sticker"], "부품 도감·작업실 화풍으로")

if __name__ == "__main__":
    zp, nconv, cnt = P.make("/home/claude/request_zips")
    print(len(P.items), nconv, cnt, zp)
