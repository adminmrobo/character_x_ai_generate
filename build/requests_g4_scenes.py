# -*- coding: utf-8 -*-
"""생성편 4 그림 장면 글 (requests_g4.py가 읽는다). 새 일일 알바 설정 시트를 가장 먼저 만든다."""
MOOD = "Mood: a bright production studio split into stations (planning desk, drawing desk, inspection window, archive shelves), whiteboards with colored sticky notes, red approval stamps; white or very light background. No text anywhere."
STYLE = "warm"
ALL = ["haru", "sia", "moa", "doctor", "fly", "bot"]
SHEET = ("newbie_sheet_anime", "새 일일 알바 설정 시트 — 코드로 그린 기본 시트(newbie_sheet.png)를 애니풍으로 다듬기", "Redraw the attached default character sheet of the lab's NEW one-day part-timer as a clean anime character design sheet, keeping every design fixed value exactly: an adult woman in her twenties with shoulder-length light apricot hair with soft side-swept bangs, violet eyes, one small gold crescent hairpin on her RIGHT side, friendly calm face, mint-green work apron over a white shirt, beige trousers, brown shoes and a staff ID badge on a lanyard. Front view, side view, back view (apron bow at the back), a face close-up and three expressions (smile, surprise, calm), color swatches on the right, plain light gray background.")
COVERS = [
 ("cover_index", 0, "생성편 4 표지 — 공고에서 첫 출근까지 이어지는 제작 스튜디오", ALL + ["newbie"], "a sunny production studio: a recruitment poster with only a silhouette icon on a board, a line of sticky notes leading from it to an easel, then to an inspection window, then to the lab door where the new part-timer arrives; AbaBot runs the line, the Fruit Fly plans, Haru holds an approval stamp"),
 ("cover_p1", 1, "1부 표지", ["bot", "haru"], "AbaBot and Haru stick seven sticky notes in a row on a whiteboard, from a poster icon to a door icon"),
 ("cover_p2", 2, "2부 표지", ["fly", "bot"], "four different machines on a shelf: a parts-assembly box, a face-blending lamp, a name-tag slot machine, and a robot arm with a brush; the Fruit Fly matches each machine with a sticky note"),
 ("cover_p3", 3, "3부 표지", ["judges", "newbie"], "a judge with a brush paints a portrait of the new part-timer; another judge looks with a magnifier; a small note passes between them in a loop"),
 ("cover_p4", 4, "4부 표지", ["moa", "newbie"], "Moa pulls a file from a tall archive cabinet of character sheets; the new part-timer's sheet glows in the drawer"),
 ("cover_p5", 5, "5부 표지", ["judges"], "two studio windows facing each other: drawings slide from the production room to the inspection room, and a note of fixes slides back"),
 ("cover_p6", 6, "6부 표지", ["fly", "judges"], "the Fruit Fly and the three judges sit at a round table, each with a different colored sticky note pad"),
 ("cover_p7", 7, "7부 표지", ["newbie", "haru"], "at the lab door the new part-timer receives an ID badge while Haru stamps an approval sheet"),
 ("cover_p8", 8, "연습장 표지", ALL, "four workbenches in the production studio with blueprints, tool shelves, a looping track, and a stamp desk; the lab members work at each"),
]
BODY = {
 1: [("큰 일은 작은 일의 목록", ["bot", "haru"], "a giant poster icon broken into seven small sticky notes on a board; AbaBot tries to stick one giant note over all of them, Haru stops him"),
     ("순서가 있는 일", ["fly", "sia"], "the Fruit Fly points at a map with a star placed in an empty area before anyone starts drawing; Sia waits with a pencil"),
     ("너무 잘게 쪼개면", ["bot", "moa"], "AbaBot has covered the whole wall with tiny sticky notes and is lost among them; Moa laughs"),
     ("다시 계획하기", ["haru", "doctor"], "Haru replaces the recruitment poster's color swatch with a different one after a failed check; the Professor nods")],
 2: [("도구 상자", ["fly", "haru"], "four machines on a shelf (assembly box, face-blending lamp, name-tag slot machine, brush robot arm)"),
     ("넣는 것·나오는 것", ["fly", "bot"], "each machine has an input tray and an output tray with icons only; the Fruit Fly reads them to AbaBot"),
     ("이름표 없는 새 인물", ["sia", "haru"], "the name-tag slot machine has slots only for Haru, Sia and Moa; a blank card does not fit and the output looks like Haru; Sia points"),
     ("도구도 틀린다", ["bot", "doctor"], "the face-blending lamp makes a blurry face; AbaBot frowns, the Professor raises a finger")],
 3: [("그리고 보고 고친다", ["judges", "newbie"], "a judge paints, another judge checks with a magnifier, a note passes back"),
     ("한 곳만 고치기", ["judges", "fly"], "the painter judge fixes only the hair color on the portrait while the Fruit Fly holds a note with one checkmark"),
     ("한꺼번에 고치면", ["bot", "moa"], "AbaBot fixes everything at once and all three expression drawings now look the same; Moa frowns"),
     ("고리 기록", ["sia", "doctor"], "Sia writes one line per lap on a clipboard; the Professor reads it")],
 4: [("지금 일의 메모", ["haru", "bot"], "a small whiteboard by the easel with checkmarks showing progress; Haru updates it"),
     ("설정집", ["moa", "newbie"], "Moa files the new part-timer's character sheet in an archive drawer"),
     ("가까운 것 찾아오기", ["fly", "moa"], "the Fruit Fly measures distances on a floor map with a string to find the nearest stored sheet"),
     ("낡은 기억 고치기", ["moa", "doctor"], "Moa replaces an old rough draft in the drawer with the approved sheet; the Professor checks")],
 5: [("넘김 문서", ["judges", "haru"], "a judge slides a neat form with icon columns through a window to the inspection room"),
     ("고칠 점 받기", ["judges", "fly"], "a note with a single circled fix comes back through the window; the Fruit Fly reads it"),
     ("같은 눈의 한계", ["bot", "sia"], "AbaBot draws and checks with the same magnifier and misses a smudge; Sia shakes her head"),
     ("사람이 마지막에", ["doctor", "haru"], "the Professor and Haru look at the final sheet together at the end of the line")],
 6: [("역할 나누기", ["fly", "judges"], "four desks labeled by icons (lightbulb, brush, magnifier, notebook); the Fruit Fly and three judges sit at them"),
     ("주고받는 문서", ["judges", "fly"], "papers fly between the four desks along arrows drawn on the floor"),
     ("여럿이면 느리고 비싸다", ["bot", "moa"], "six desks are crowded and a pile of papers grows tall; AbaBot is buried, Moa sighs"),
     ("의견이 갈리면", ["judges", "doctor"], "the painter judge gives a thumbs up, the checker judge a thumbs down; the Professor steps in")],
 7: [("되돌릴 수 없는 일 앞에서 멈춘다", ["bot", "haru"], "AbaBot reaches for a big 'open the door' lever; Haru holds out an approval stamp pad"),
     ("비용 한도", ["doctor", "fly"], "a coin jar beside the machines is nearly empty; the Professor taps it"),
     ("승인 기록", ["haru", "sia"], "Haru stamps an approval sheet and Sia files it into a binder"),
     ("잘 돌지만 나아지지 않는다", ["bot", "doctor"], "a second recruitment poster arrives and AbaBot starts the entire sticky-note line again from the first note; the Professor points to a door to a training room")],
}
B = {
 1: [("s1_2", "순서를 거꾸로", "Sia starts drawing before the star is placed; her sketch looks like Haru.", "하루를 닮았나"),
     ("s1_3", "알맞게 쪼개면", "AbaBot now has only seven neat notes on the wall.", "메모가 일곱 장인가")],
 2: [("s2_3", "이름표가 있으면", "a new blank slot labeled with the new part-timer's icon is added and the output is a new face.", "새 얼굴이 나왔나"),
     ("s2_4", "도구가 맞으면", "the lamp makes a sharp face; AbaBot smiles.", "또렷해졌나")],
 3: [("s3_3", "한 곳씩 고치면", "AbaBot fixes one thing at a time and the three expressions stay different.", "표정이 서로 다른가"),
     ("s3_2", "한 번에 다 고치면", "the painter judge repaints everything at once; the portrait looks overworked.", "덧칠이 많아졌나")],
 4: [("s4_4", "고치지 않으면", "the old rough draft stays in the drawer and Moa takes it out.", "낡은 초안을 꺼냈나"),
     ("s4_3", "엉뚱한 서랍", "the string points to Haru's drawer instead.", "하루 서랍인가")],
 5: [("s5_3", "다른 눈으로", "Sia checks AbaBot's drawing with a different instrument and finds the smudge.", "얼룩을 찾았나"),
     ("s5_1", "문서가 엉망이면", "the judge slides a crumpled messy note instead of a neat form.", "구겨진 쪽지인가")],
 6: [("s6_3", "알맞은 수", "only four desks remain and the paper pile is small.", "더미가 줄었나"),
     ("s6_4", "의견이 같으면", "both judges give a thumbs up and the Professor stays seated.", "박사가 앉아 있나")],
 7: [("s7_1", "승인 없이", "AbaBot pulls the lever and the door opens before anyone checks; Haru gasps.", "문이 먼저 열렸나"),
     ("s7_4", "경험이 남는다면", "the second poster goes straight to a shorter line of notes.", "메모 줄이 짧아졌나")],
}
IL = [
 (1, "공고부터 첫 출근까지 포스트잇 일곱 장", ["bot", "haru"], "seven sticky notes in a row from a poster icon to a door icon"),
 (2, "엔진 네 대와 단계 카드 짝짓기", ["fly"], "four machines on a shelf matched with sticky notes"),
 (3, "그리고 보고 고치는 고리", ["judges"], "a painter judge and a checker judge passing a note in a loop"),
 (4, "설정집 서랍장", ["moa"], "Moa with a tall archive cabinet of character sheets"),
 (5, "두 작업실 창구 사이의 문서", ["judges"], "drawings and notes passing between two windows"),
 (6, "원탁의 분업", ["fly", "judges"], "the Fruit Fly and three judges at a round table with colored notes"),
 (7, "새 일일 알바의 첫 출근", ["newbie", "haru"], "the new part-timer at the lab door receiving an ID badge"),
 (0, "고정 장면 ① 연구실 단체 사진 — 생성편 4판", ALL + ["newbie"], "a group photo in the studio including the new part-timer; white background"),
 (0, "고정 장면 ② 주판봇의 작업대 — 생성편 4판", ["bot"], "AbaBot's workbench: an abacus, sticky notes, a red stamp, a small easel with a portrait"),
]
KEYS = ("설정", "시트", "과정", "작업", "여러", "비교", "표정", "완성", "스케치")
