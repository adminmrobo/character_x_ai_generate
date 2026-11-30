# -*- coding: utf-8 -*-
"""생성편 1 · 그림 요청 꾸러미 (109장). python3 build/requests_g1.py
표지 9 · 본문 28 · 개념 일러스트 10 · 참고 갤러리 48(참고 그림 34 + 연구실 그림 다시 그리기 14) · 직접 만들기 B 14
본문 그림의 프롬프트는 페이지 '직접 만들어 보기'의 A 프롬프트로 그대로 쓰인다."""
import os, sys, csv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))
from req_lib import Pack

P = Pack("g1", "생성편1 얼굴엔진으로그리기 — 캐릭터 × 인공지능", ROOT,
         "Mood: the making track — an art studio with canvases, sketchbooks and easels, warm colors; white or very light background.")
A = P.add
ALL = ["haru", "sia", "moa", "doctor", "fly", "bot"]

# ---------------- 표지 9 (픽셀)
A("cover_track", 0, "표지", "생성편 트랙 표지 — 연구실 작업실에서 다 함께 캔버스에 그림을 그리는 장면", "16:9", "pixel", ALL,
  "the lab turned into a sunny art studio: Haru paints on a big canvas, Sia sketches in a sketchbook, Moa mixes colors on a palette, the Professor sets up an easel, the Fruit Fly carries a tiny brush, AbaBot holds a stack of blank canvases")
A("cover_index", 0, "표지", "생성편 1 표지 — 깔때기 기계를 지나 얼굴이 다시 그려져 나오는 장면", "16:9", "pixel", ALL,
  "a big friendly brass funnel machine in the studio: face drawings go in on the left, shrink to a few glowing beads in the narrow middle, and come out on the right as new soft face paintings on small canvases; Haru turns the crank, everyone watches")
for i, s in enumerate([
    "four small piles of face sketches on the studio floor; above each pile floats one soft blurry average face painted on a canvas; Haru, Sia and Moa look up at them",
    "Haru feeds her own portrait into the funnel machine; on the other side the portrait comes out slightly blurred; the Fruit Fly counts the glowing beads in the middle",
    "three large brass dials on a wall; Moa turns one dial and the face on a big canvas changes hair color; Sia and the Professor watch",
    "a row of seven canvases on easels showing faces changing step by step from Haru to Moa; the Fruit Fly walks along the row",
    "Moa's white frilled headband and ribbon are tied together with a thin red thread and float together; Moa tries to pull only the headband",
    "most canvases on the wall look calm, but a few glow red because they show a ribbon or a sleeve instead of a face; the Fruit Fly tilts its head",
    "a big floor map with clusters of glowing dots; Haru stands in an empty dark spot holding a blank canvas where a faint new face appears"], 1):
    A(f"cover_p{i}", i, "표지", f"{i}부 표지", "16:9", "pixel", ALL, s)

# ---------------- 본문 28
BODY = {
 1: [("닮은 얼굴은 가까이 놓인다", ["haru", "fly"], "face sketches pinned on a big corkboard; similar faces are pinned close together, very different faces far apart; Haru measures the distance with a string, the Fruit Fly holds the other end"),
     ("깃발 꽂기 → 모이기 → 옮기기", ["sia", "moa", "bot"], "three-panel layout without borders: Sia sticks four colored pins on the board; face sketches slide toward the nearest pin; Moa and AbaBot move each pin to the middle of its group"),
     ("무리의 평균 얼굴을 엔진이 그린다", ["haru", "doctor"], "a stack of face sketches is poured into a small brass machine; out comes one soft blurry average face on a canvas, not identical to any sketch; Haru and the Professor compare it with the pile"),
     ("축을 많이 쓴다고 늘 낫지 않다", ["sia", "fly"], "Sia looks through glasses with more and more lenses stacked on them; after a few lenses the view gets cluttered with tiny details (tilted heads, small expressions); the Fruit Fly removes some lenses")],
 2: [("줄이기 — 얼굴을 숫자 몇 개로", ["haru", "fly"], "Haru's portrait goes into the wide mouth of a brass funnel; at the narrow end only a few glowing beads come out; the Fruit Fly catches the beads in a tiny tray"),
     ("되살리기 — 숫자 몇 개로 얼굴을", ["moa", "bot"], "AbaBot pours the glowing beads into a second funnel turned the other way; a soft face painting spreads out on a canvas; Moa holds the canvas"),
     ("되살린 얼굴과 원래 얼굴의 차이", ["sia", "doctor"], "the original portrait and the restored, slightly blurry portrait hang side by side; Sia holds a ruler between them, the Professor squints"),
     ("병목 크기 고르기", ["haru", "moa", "sia"], "three funnels with narrow ends of different widths: the narrowest gives a very blurry face, the widest gives an almost perfect face; Haru, Moa and Sia each stand by one funnel")],
 3: [("엔진이 찾은 축", ["doctor", "sia"], "a cloud of face sketches floating in the air is elongated like a rugby ball; the Professor lays a long glowing brush handle along the longest direction, Sia lays a shorter one across it"),
     ("축 하나만 움직이기", ["moa", "bot"], "a big brass dial labeled with blank colored marks; Moa turns it and the face on a large canvas changes from dark hair to light hair while everything else stays the same; AbaBot watches the canvas"),
     ("몇 축이면 충분한가", ["haru", "fly"], "Haru stacks transparent color sheets on a light box; each sheet adds less detail to the face drawing than the previous one; the Fruit Fly counts the sheets"),
     ("외형 고정값과 축 맞대기", ["haru", "sia", "moa"], "Haru, Sia and Moa stand next to their own reference sheets; thin glowing lines connect their key features (two buns, black hair, left-ear ribbon) to brass dials on the wall")],
 4: [("두 얼굴 사이의 길", ["haru", "moa"], "a glowing stepping-stone path on the floor from a portrait of Haru to a portrait of Moa; Haru stands at one end, Moa at the other"),
     ("가운데 얼굴", ["fly", "sia"], "on the middle stepping stone stands an easel with a new soft face that is neither Haru nor Moa; the Fruit Fly and Sia study it curiously"),
     ("같은 간격으로 일곱 걸음", ["bot", "doctor"], "seven canvases on easels at exactly equal spacing along a floor rail, each face a little different from the next; AbaBot measures the gaps with a tape, the Professor nods"),
     ("나이 축 — 지금과 5년 전, 그리고 아직 비워 둔 액자", ["sia", "haru"], "Sia and Haru look at a wall of three frames in a row: on the right a portrait of Sia now (mid-twenties); in the middle a portrait of Sia at about twenty (still an adult, slightly rounder face, same black hair and gray eyes, plain sweater, everyday head-and-shoulders portrait at eye level); on the left an empty frame covered with a cloth, waiting for later; small blank caption plates under each frame")],
 5: [("함께 나온 횟수", ["moa", "fly"], "Moa sorts a basket of accessory cards (headbands, ribbons, aprons, glasses) and notices that headband cards always come with ribbon cards; the Fruit Fly piles matching pairs"),
     ("한 축에 묶인 특징", ["moa", "doctor"], "the Professor turns one brass dial and on the canvas both Moa's headband and ribbon appear at the same time; Moa looks surprised"),
     ("낱말 하나가 끌고 오는 것", ["bot", "sia"], "AbaBot writes a single blank word card and drops it into a painting machine; out comes a full maid outfit with headband, apron and bows, more than asked; Sia raises an eyebrow"),
     ("풀어 쓰기", ["haru", "sia"], "Haru lays out many small separate cards (color swatch, fabric sample, length ruler) instead of one word card; the painting machine now outputs exactly a plain navy dress with no extra bows; Sia smiles")],
 6: [("되살리기 오차가 큰 그림", ["fly", "haru"], "a long line of canvases sorted by how blurry their restored versions are; the last few glow red; the Fruit Fly and Haru walk to the red end"),
     ("얼굴이 아닌 것을 얼굴로 잘랐다", ["moa", "bot"], "AbaBot holds up a cut-out picture that is actually just a white ribbon and an apron edge, not a face; Moa laughs and points at the face-shaped frame it was cut with"),
     ("실수인가 연출인가", ["doctor", "sia"], "two red-glowing canvases on a table: one is a mistaken crop of a sleeve (Sia puts it in a trash bin), the other is a face wearing a big yellow safety helmet drawn on purpose (the Professor keeps it)"),
     ("튀는 그림 고치기", ["haru", "fly"], "Haru re-cuts a face picture with a better frame while the Fruit Fly writes the fixed rule on a small blank card")],
 7: [("드문 곳 찾기 — 밀도", ["sia", "fly"], "a floor map of glowing dots with bright crowded areas and dim sparse areas; Sia shines a lantern on a sparse area, the Fruit Fly hovers above"),
     ("겹치지 않되 너무 외지지 않게", ["haru", "bot"], "Haru places a new pin on the map not too close to the crowds and not at the far empty edge; AbaBot tries to put it at the very edge and Haru stops him"),
     ("빈 자리의 숫자로 새 얼굴 초안", ["moa", "doctor"], "a soft blurry new face appears on a canvas above the pin; Moa and the Professor look at it with interest"),
     ("초안 → 공고 → 완성", ["haru", "sia", "moa"], "Haru pins a blank job notice next to the blurry draft face on a corkboard; next to it a big blank canvas waits for the finished design; Sia and Moa hold paint brushes")],
}
for i, steps in BODY.items():
    for k, (alt, ch, sc) in enumerate(steps, 1):
        A(f"s{i}_{k}", i, "본문", alt, "16:9", "warm", ch, sc)
B = {
 1: [("s1_3", "평균 대신 한 장을 골라 오면", "the machine outputs one sharp existing sketch copied exactly instead of a soft average face.", "또렷한 한 장인가 · 평균 얼굴의 흐림이 사라졌나"),
     ("s1_2", "핀을 옮기지 않으면", "in the third panel the pins stay where they were stuck instead of moving to the middle of their groups.", "핀이 그대로인가 · 무리 모양이 어색한가")],
 2: [("s2_4", "모든 깔때기가 같은 너비라면", "all three funnels have the same narrow end and all output equally blurry faces.", "세 얼굴이 똑같이 흐린가 · 세 인물 자리는 그대로인가"),
     ("s2_1", "구슬을 아주 많이", "a big pile of hundreds of glowing beads comes out of the funnel instead of a few.", "구슬 수가 늘었나 · 하루 초상은 그대로인가")],
 3: [("s3_2", "다이얼이 모든 것을 한꺼번에", "turning the dial now changes hair color, face shape and outfit all at once.", "여러 특징이 함께 바뀌나 · 다이얼 모양은 그대로인가"),
     ("s3_4", "고정값 선을 끊으면", "remove the glowing lines between the characters' features and the dials.", "선이 사라졌나 · 세 인물 외형 그대로인가")],
 4: [("s4_3", "간격이 들쭉날쭉하면", "the seven canvases stand at uneven distances and the faces jump unevenly.", "간격이 고르지 않은가 · 얼굴 변화가 튀나"),
     ("s4_2", "가운데에 두 얼굴을 반씩 붙이면", "the middle canvas shows the left half of Haru's face glued to the right half of Moa's face, with a visible seam.", "이음매가 보이나 · 길 위 다른 그림은 그대로인가")],
 5: [("s5_4", "풀어 쓰지 않고 낱말 하나만", "Haru drops a single blank word card instead of separate cards, and the machine outputs a full maid outfit with many extra bows.", "장식이 늘었나 · 하루·시아 외형은 그대로인가"),
     ("s5_2", "다이얼 두 개로 나누면", "there are now two separate dials; turning one shows only the headband, the ribbon stays hidden.", "머리띠만 나왔나 · 리본은 없나")],
 6: [("s6_3", "둘 다 버리면", "Sia throws both red canvases into the trash bin, including the intentional safety-helmet face.", "의도한 그림까지 버렸나 · 박사 표정이 바뀌었나"),
     ("s6_2", "얼굴 틀이 맞았다면", "the cut-out picture is now a proper face of Moa because the frame was placed correctly.", "얼굴이 잘렸나 · 리본이 머리 위 제자리에 있나")],
 7: [("s7_2", "가장 외진 끝에 꽂으면", "Haru lets AbaBot put the pin at the far empty edge of the map; the draft face above it is a shapeless smudge.", "핀이 끝에 있나 · 초안이 형태를 잃었나"),
     ("s7_3", "가장 붐비는 곳에 꽂으면", "the pin is in the most crowded area and the draft face looks almost exactly like Haru.", "초안이 기존 인물과 닮았나 · 핀 자리가 바뀌었나")],
}
for i, lst in B.items():
    for n, (a, alt, ch, chk) in enumerate(lst, 1):
        P.addB(f"m{i}_{n}b", i, a, alt, ch, chk)
items = P.items; bs = [x for x in items if x.get("b_of")]; rest = [x for x in items if not x.get("b_of")]; out = []
for x in rest:
    out.append(x); out += [b for b in bs if b["b_of"] == x["key"]]
P.items = out

# ---------------- 개념 일러스트 10
IL = [
 (1, "연구실 바닥에 얼굴 카드 무리 넷과 그 위에 떠오르는 흐릿한 평균 얼굴", ["haru", "sia", "moa"], "four groups of face cards on the studio floor, each with a large soft glowing average face floating above like a balloon; Haru, Sia and Moa sit among the cards"),
 (1, "주판봇이 가운데 카드 한 장을 집으려다 초파리가 평균 얼굴을 띄우는 장면", ["bot", "fly"], "AbaBot reaches for one card in the middle of a pile while the Fruit Fly lifts a soft glowing average face out of the whole pile"),
 (2, "얼굴이 좁은 깔때기를 지나 숫자 몇 알이 되었다가 다시 얼굴로 펼쳐지는 장면", ["haru"], "an hourglass-shaped glass machine: a face painting at the top flows down through the narrow neck as a few glowing beads and spreads out again as a face at the bottom; Haru watches with chin in hand"),
 (3, "하루가 커다란 다이얼 세 개를 돌리자 화면 속 얼굴이 바뀌는 장면", ["haru"], "Haru turns three huge brass dials on a wall-sized easel while the painted face on it changes"),
 (4, "하루에서 모아까지 일곱 장의 얼굴이 징검다리처럼 놓인 장면", ["haru", "moa"], "seven framed faces laid like stepping stones across a shallow pond in the studio garden, from Haru's face to Moa's; Haru and Moa wave from both banks"),
 (5, "모아의 머리띠와 리본이 실로 묶여 함께 끌려오는 장면", ["moa"], "Moa pulls a thread and both her white headband and her left-ear ribbon float toward her hand together"),
 (6, "초파리가 붉게 빛나는 얼굴 카드 몇 장을 들고 고개를 갸웃하는 장면", ["fly"], "the Fruit Fly holds up a few red-glowing cards (a ribbon, a sleeve, a helmet) and tilts its head"),
 (7, "지도 위 빈 자리에 흐릿한 얼굴이 떠오르고 하루가 공고문을 붙이는 장면", ["haru"], "a floor map at night with glowing dot clusters; in a dark empty spot a faint new face glows; Haru pins a blank notice on a post nearby"),
 (0, "고정 장면 ① 연구실 단체 사진 — 생성편 1판", ALL, "a group photo in the lab studio: Haru in the center, Sia and Moa beside her, the Professor behind, the Fruit Fly on Haru's shoulder, AbaBot in front; everyone holds a paintbrush or a small canvas; white background"),
 (0, "고정 장면 ② 주판봇의 작업대 — 생성편 1판", ["bot"], "AbaBot's workbench seen from the front: an abacus, a small brass funnel, a jar of glowing beads, a palette and a few small canvases with soft faces; AbaBot leans on the bench proudly"),
]
for j, (part, alt, ch, sc) in enumerate(IL, 1):
    A(f"il_{j:02d}", part, "개념 일러스트", alt, "16:9", "warm", ch, sc)

# ---------------- 참고 갤러리 48 = 참고 그림 34(얼굴·상반신 중심) + 다시 그리기 14(표정 그림을 여러 화풍으로)
def prefer(r, m):
    fam = any("유명 작품" in f for f in (r.get("flags") or []))
    face = any(w in (r.get("camera") or "") for w in ("클로즈업", "상반신", "얼굴", "바스트"))
    use = r.get("use") or []
    return 3 * face + ("표정" in use) + ("화풍" in use) - 5 * fam
picks = P.pick_refs(34, prefer)
P.add_gallery(picks, [1, 2, 3, 4, 5, 6, 7], "Keep the reference's own art style as described above; focus on the face and expression.")
lab = list(csv.DictReader(open("/home/claude/character_x_ai/data/ahnboat_dataset/labels.csv", encoding="utf-8-sig")))
ex = [r["file"] for r in lab if r["kind"] == "expression" and r["character"] in ("haru", "sia", "moa", "doctor")]
rem = ex[3::max(1, len(ex) // 14)][:14]
P.add_remakes(rem, [1, 2, 3, 4, 5, 6, 7], ["watercolor", "semi", "manga_bw", "retro80", "flat", "gloss", "chibi_sticker"], "같은 표정을 여러 화풍으로 — 얼굴 엔진이 덜 본 화풍 자료")

if __name__ == "__main__":
    zp, nconv, cnt = P.make("/home/claude/request_zips")
    if "--redo" in sys.argv:
        from req_lib import make_redo
        import results_g1 as RS
        print(make_redo(P, RS.REVIEW, RS.REDO, "/home/claude/request_zips"))
    print(len(P.items), nconv, cnt, zp)
