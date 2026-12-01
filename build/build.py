"""생성편 사이트 빌드: python3 build/build.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from site_builder import build, head, AUTHOR, E
from content_g1 import EP as G1
from content_g0 import EP as G0
from content_g2 import EP as G2
from content_g3 import EP as G3
from content_g4 import EP as G4
from content_g5 import EP as G5
for ep in [G0, G1, G2, G3, G4, G5]: build(ep, ROOT)
rows = [("0", "RULE BASE — 규칙으로 조립해 그리기", "00_rule/"), ("1", "비지도·자기지도 — 얼굴 엔진으로 그리기", "01_unsupervised/"), ("2", "지도학습 — 이름표로 그리기, 노이즈에서 그림으로", "02_supervised/"),
        ("3", "강화학습 — 고쳐 그리기", "03_reinforcement/"), ("4", "에이전트 — 제작 에이전트", "04_agent/"), ("5", "자기 개선 — 자기 그림만 되먹이면", "05_self_improve/")]
_tc = os.path.join(ROOT, "assets", "img", "g1", "cover_track.webp")
TRACK_COVER = ('<div class="cover" style="padding:0;border:0"><img src="assets/img/g1/cover_track.webp" alt="트랙 표지 · 16비트 RPG 픽셀아트"></div>'
               if os.path.exists(_tc) else '<div class="cover">트랙 표지 준비 중</div>')
h = [head("생성편 · 그리는 손 — 캐릭터 × 인공지능", 0, []), '<main class="wrap">' + TRACK_COVER + '<span class="tag make">생성편 · 그리는 손</span>',
     '<h1>줄이고, 되살리고, 그린다</h1><p class="kicker">캐릭터 × 인공지능 — 인공지능 모델 알고리즘을 활용한 이미지 제작 작업</p>', f'<p class="by">{AUTHOR}</p>',
     '<div class="parts">' + "".join((f'<a href="{u}"><b>{n}편 · {E(t)}</b><span>열기</span></a>' if u else f'<a><b>{n}편 · {E(t)}</b><span>제작 예정</span></a>') for n, t, u in rows) + '</div>',
     '<p>읽는 순서: 분류 0 → 생성 0 → 분류 1 → 생성 1 → … · <a href="https://adminmrobo.github.io/character_x_ai/">시리즈 첫 화면</a> · <a href="https://adminmrobo.github.io/character_x_ai_classify/">분류편</a></p></main></body></html>']
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write("".join(h))
print("built")
