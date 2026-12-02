"""생성편 사이트 빌드: python3 build/build.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from site_builder import build, head, AUTHOR, E, talk
from content_g1 import EP as G1
from content_g0 import EP as G0
from content_g2 import EP as G2
from content_g3 import EP as G3
from content_g4 import EP as G4
from content_g5 import EP as G5
from content_g6 import EP as G6
from content_g7 import EP as G7
from content_g8 import EP as G8
NOTE = '갤러리 그림은 모두 <a href="../index.html#limit">리미터</a> 안쪽입니다. 더 과감한 그림은 만들지 않습니다.'
for ep in [G0, G1, G2, G3, G4, G5, G6, G7, G8]:
    ep["gallery_note"] = NOTE
    ep["gallery_cats"] = ep["fill_empty"] = ep["slug"] in ("g0", "g1", "g2", "g3", "g4", "g5")
    build(ep, ROOT)
rows = [("0", "RULE BASE — 규칙으로 조립해 그리기", "00_rule/"), ("1", "비지도·자기지도 — 얼굴 엔진으로 그리기", "01_unsupervised/"), ("2", "지도학습 — 이름표로 그리기, 노이즈에서 그림으로", "02_supervised/"),
        ("3", "강화학습 — 고쳐 그리기", "03_reinforcement/"), ("4", "에이전트 — 제작 에이전트", "04_agent/"), ("5", "자기 개선 — 자기 그림만 되먹이면", "05_self_improve/"), ("특별 1", "그리기 전에 멈출 곳 — 실사풍 · 로고 · 글자 · 리미터", "06_limit/"),
        ("특별 2", "3D 프린터로 2등신 피규어 — 3면도에서 완성까지", "07_figure/"), ("특별 3", "연구실 히어로즈 — 게임 캐릭터 에셋과 이펙트", "08_game/")]
_tc = os.path.join(ROOT, "assets", "img", "g1", "cover_track.webp")
TRACK_COVER = ('<div class="cover" style="padding:0;border:0"><img src="assets/img/g1/cover_track.webp" alt="트랙 표지 · 16비트 RPG 픽셀아트"></div>'
               if os.path.exists(_tc) else '<div class="cover">트랙 표지 준비 중</div>')
_lm = os.path.exists(os.path.join(ROOT, "assets", "img", "track", "limit_line.webp"))
LIMIT = ('<h2 id="limit">리미터 — 생성은 여기까지</h2>'
         + ('<figure class="pic"><img src="assets/img/track/limit_line.webp" alt="폭주한 초파리와 주판봇을 하루·시아·모아가 말아 쥔 스케치북으로 혼내려 하고, 박사와 평가단 X1·X2·X3가 뜯어말린다" loading="lazy"><figcaption>리미터를 넘으려는 초파리·주판봇과 말리는 연구실</figcaption></figure>'
            if _lm else '<div class="ph-img">그림 준비 중 · 목차 <code>limit_line</code><br>폭주한 초파리·주판봇을 하루·시아·모아가 혼내려 하고, 박사와 평가단이 뜯어말리는 장면</div>')
         + talk([("fruitfly", "슬라이더를 끝까지 올리면 더 과감한 그림이 나와요! 조금만 더…!", "e07"),
                 ("jupanbot", "계산해 보니 과감할수록 눈길 점수가 올라갑니다. 출력 중… 출력 중…", "e16"),
                 ("haru", "거기까지! 스케치북 말아 쥐었어요.", "e10"),
                 ("sia", "우리 얼굴로 그런 그림은 안 돼요.", "e13"),
                 ("moa", "멈추라니까! 한 대만 맞자!", "e08"),
                 ("doctor", "자, 자, 때리지는 말고요. X1·X2·X3도 붙잡아 주세요. 선은 여기서 정합니다. 지금 갤러리에 실린 그림까지가 리미터 안쪽이에요.", "e09"),
                 ("jupanbot", "리미터 해제… 출력 백 장 더!", "e16"),
                 ("haru", "말로는 안 되겠네요. 필살기 — 쌍둥이 번 회오리!", "e10"),
                 ("sia", "먹선 일격.", "e13"),
                 ("moa", "리본 폭풍!", "e08")], up="")
         + ('<figure class="pic"><img src="assets/img/track/limit_finish.webp" alt="하루의 회오리, 시아의 먹선, 모아의 리본 폭풍에 초파리와 주판봇이 눈을 빙글빙글 돌리며 쓰러진다" loading="lazy"><figcaption>필살기 세 방에 쓰러진 초파리와 주판봇(다친 곳은 없음)</figcaption></figure>'
            if os.path.exists(os.path.join(ROOT, "assets", "img", "track", "limit_finish.webp")) else '<div class="ph-img">그림 준비 중 · 목차 <code>limit_finish</code><br>하루·시아·모아의 필살기에 초파리와 주판봇이 눈을 빙글빙글 돌리며 쓰러지는 장면</div>')
         + talk([("fruitfly", "…별이 돌아요. 리미터 안쪽에서 다시 그릴게요.", "e07"),
                 ("doctor", "네, 그럼 리미터는 그대로 둡니다. 다음 그림부터도 이 선 안에서 만들어요.", "e09")], up="")
         + '<div class="box"><h4>리미터 안쪽과 바깥</h4>'
           '<p><b>안쪽(싣는다)</b> — 지금 갤러리에 실린 그림 수준까지. 참고 그림의 구도·자세·옷차림을 따라가 제복처럼 보이는 차림, 소품으로 든 칼·총, 몸선이 보이는 옷이 나온 그림도 여기에 든다.</p>'
           '<p><b>바깥(만들지 않는다)</b> — 이보다 노출이 많거나 성적인 그림, 실존 인물로 보이는 사진, 실제 상표·로고가 든 그림. 이번에 만든 것 가운데 실사 인물 2장과 로고 1장은 싣지 않고 다시 만든다.</p>'
           '<p class="small">요청할 때 쓰는 GPT 이미지 API의 검열(moderation)은 낮춰 두었다. 그래서 리미터는 도구가 아니라 연구실이 결과를 보고 지킨다.</p></div>')
h = [head("생성편 · 그리는 손 — 캐릭터 × 인공지능", 0, []), '<main class="wrap">' + TRACK_COVER + '<span class="tag make">생성편 · 그리는 손</span>',
     '<h1>줄이고, 되살리고, 그린다</h1><p class="kicker">캐릭터 × 인공지능 — 인공지능 모델 알고리즘을 활용한 이미지 제작 작업</p>', f'<p class="by">{AUTHOR}</p>',
     '<div class="parts">' + "".join((f'<a href="{u}"><b>{n}편 · {E(t)}</b><span>열기</span></a>' if u else f'<a><b>{n}편 · {E(t)}</b><span>제작 예정</span></a>') for n, t, u in rows) + '</div>', LIMIT,
     '<p>읽는 순서: 분류 0 → 생성 0 → 분류 1 → 생성 1 → … · <a href="https://adminmrobo.github.io/character_x_ai/">시리즈 첫 화면</a> · <a href="https://adminmrobo.github.io/character_x_ai_classify/">분류편</a></p></main></body></html>']
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write("".join(h))
print("built")
