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
from gbody_01 import D as _D1
from gbody_23 import D as _D2
from gbody_45 import D as _D3
BODY = {**_D1, **_D2, **_D3}
for ep in [G0, G1, G2, G3, G4, G5]:            # 부마다 학습 목표 · 낱말 · 기본 길 본문 · 퀴즈
    for i, p in enumerate(ep["parts"], 1):
        b = BODY.get(ep["slug"], {}).get(i)
        if b:
            p["goals"] = [(g, a, c) for g, a, c in b["goals"]]
            p["points"] = b["words"]; p["quiz"] = b["quiz"]
            p["body"] = {k: (v[0], v[1], v[2] if len(v) > 2 else None) for k, v in b["body"].items()}
from big_builder import build_big
import site_builder as _SB
_SB.EPLIST = [("0 규칙", "00_rule", "본편"), ("1 얼굴 엔진", "01_unsupervised", "본편"), ("2 이름표 · 노이즈", "02_supervised", "본편"), ("3 고쳐 그리기", "03_reinforcement", "본편"),
              ("4 제작 에이전트", "04_agent", "본편"), ("5 자기 개선", "05_self_improve", "본편"), ("1 멈출 곳", "06_limit", "특별편"), ("2 피규어", "07_figure", "특별편"), ("3 게임 에셋", "08_game", "특별편")]
import big_g01, big_g23, big_g45
BIGS = {**big_g01.BIG, **big_g23.BIG, **big_g45.BIG}
EPXS = {**big_g01.EPX, **big_g23.EPX, **big_g45.EPX}
import big_builder
# 근거 표시 덮어쓰기(2026-12-03 이론 보강) — 기본값: 원리 절 〔재현〕, 수식 상자 〔논문〕〔예시값〕, 도구 〔논문〕, 겪은 일 〔관찰 1회〕
G3["parts"][3]["ev"] = G3["parts"][4]["ev"] = ("repro", "ex")      # 점수·숨은 취향은 예시값
G4["parts"][5]["ev"] = ("repro", "ex")                               # 걸린 시간은 예시값
BIGS["g4"][0]["tool"]["ev"] = ("paper", "meta")                      # 대화형 도구를 에이전트에 빗댐
BIGS["g4"][1]["tool"]["ev"] = ("paper", "obs")                       # 이 시리즈의 실제 작업 방식
for _b in BIGS.values():
    for _B in _b:
        for _m in _B.get("maths", []):
            if _m["title"].startswith(("나눠 맡으면 걸리는 시간", "새 자료를 섞으면 퍼짐이")):
                _m["ev"] = ("ex",)                                    # 이 시리즈가 세운 단순 모형
# 생성 채점표 1판(build/make_scorecard.py → docs/scorecard/summary.json) — 이미 실린 그림을 바꾸지 않고 잰 숫자
import json as _json
_SC = _json.load(open(os.path.join(ROOT, "docs", "scorecard", "summary.json"), encoding="utf-8"))
_P, _J, _O = _SC["pairs"], _SC["judge"], _SC["faces"]["single"]
_g = _P["groups"]
_pc = lambda v: f"{v * 100:.1f}%"
BIGS["g2"][0]["lived"][1]["measure"] = (_P["n"],
    f"A·B 두 그림을 64×64로 줄여 픽셀마다 색 차이를 평균했습니다. 눈으로 '거의 같다'고 적은 {_g['same']['n']}쌍은 평균 {_g['same']['mean']:.3f}, "
    f"'분명히 달라졌다'고 적은 {_g['changed']['n']}쌍은 평균 {_g['changed']['mean']:.3f}로 약 {_g['changed']['mean'] / _g['same']['mean']:.1f}배였습니다. "
    f"이 차이 하나로 두 무리를 가르면 AUROC {_P['auroc_same_vs_changed']:.3f}입니다(1이면 완벽, 0.5면 동전 던지기). 차이 {_P['best_threshold']:.4f}를 문턱으로 삼으면 눈 판정과 {_pc(_P['agree_at_best'])}가 같았습니다. "
    "눈 판정이 숫자와 대체로 맞지만, 픽셀 차이는 무엇이 바뀌었는지는 모릅니다. 작은 물건 하나가 바뀌면 숫자도 작습니다. 각 쌍은 한 번씩만 만든 그림이라, 같은 B 문장을 다시 넣었을 때 얼마나 흔들리는지는 아직 재지 않았습니다.")
_bp = _O["by_person"]; _J2 = _SC["judge2"]
BIGS["g2"][0]["lived"].append(dict(
    title="판별기를 생성 그림에 대 보니, 채점기부터 검수해야 했다", ev=("meas",), n=_O["n_faces"],
    expect=f"실제 얼굴 {_J['n_faces']}장에서 5겹 교차 검증 정확도 {_pc(_J['cv5_mean'])}인 얼굴 판별기(① 절)이니, 생성편 그림 속 인물도 그만큼 맞힐 것이다.",
    result=(f"한 인물만 요청한 그림 {_O['n_images']}장에서 찾은 얼굴 {_O['n_faces']}개를 모두 세면 {_pc(_O['face_hit'])}만 요청한 인물로 맞혔습니다(우연히 맞힐 확률 25%). "
            f"그런데 이 그림들의 {_pc(_J2['multi_face_share'])}에서 얼굴이 둘 이상 찾아졌습니다. 다른 인물이나 얼굴이 아닌 곳까지 '요청한 인물'로 센 것입니다. "
            f"얼굴이 하나만 찾아진 그림 {_J2['n_clean']}장으로 다시 재면 {_pc(_J2['v1_hit'])}였고, 하루는 {_pc(_J2['v1_by']['haru']['hit'])}로 가장 낮았습니다(하루 얼굴 {_J2['v1_haru_as_moa']}개를 모아로 봄)."),
    why=("첫 숫자가 낮았던 까닭은 둘입니다. 하나는 시험지 탓입니다. 이름표(요청한 인물)와 실제 얼굴이 어긋난 얼굴이 섞였습니다. 다른 하나는 판별기 탓입니다. 표정 라이브러리 그림체로만 배워서, 선과 색칠이 다른 생성 그림에서는 하루를 모아로 보곤 했습니다(자료의 분포가 바뀌는 문제). "
         f"그래서 판별기 2판을 만들었습니다. 숫자 32개에 머리 쪽 색 묶음을 더하고, 생성 그림 얼굴도 함께 배우게 했습니다. 같은 그림이 배우기와 시험에 함께 들어가지 않게 그림 단위로 나눠 재면 {_pc(_J2['v2_hit'])}, 하루 {_pc(_J2['v2_by']['haru']['hit'])}입니다. "
         f"박사는 시험할 얼굴이 {_J2['v2_by']['doctor']['n']}개뿐이라 아직 채점할 수 없습니다. 얼굴 찾기는 만화 얼굴 검출기(lbpcascade_animeface)로 했습니다.")))
for _s, _b in BIGS.items():
    big_builder.ALL[int(_s[1:])] = big_builder.labmap(None, _b)
# 필살기 애니메이션 — 모션 라이브러리 공식 프레임(fruitfly-lab-expressions/motions.html)
FIN = {6: {1: "A5", 2: "S5", 3: "M5", 4: "A6,S6,M6", 5: "A10,S7,M7"}, 7: {1: "M6", 4: "A6,S5"}, 8: {5: "A5,S5,M5"}}
for _ep, _n in ((G6, 6), (G7, 7), (G8, 8)):
    for _k, _seq in FIN[_n].items():
        _ep["parts"][_k - 1]["fin_anim"] = [("필살기 애니메이션 — 모션 라이브러리의 실제 기술 동작", _seq)]
for ep in [G0, G1, G2, G3, G4, G5, G6, G7, G8]:
    ep["gallery_note"] = NOTE
    ep["gallery_cats"] = ep["fill_empty"] = ep["slug"] in ("g0", "g1", "g2", "g3", "g4", "g5")
    build(ep, ROOT)
    if ep["slug"] in BIGS:                                  # 생성편 0~5: 큰 부 2개로 다시 엮는다
        build_big(ep, ROOT, BIGS[ep["slug"]], EPXS[ep["slug"]])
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
         + '<h3>움직여 보기 — 세 사람의 실제 기술 동작</h3><p class="small">하루·시아·모아의 필살기 프레임은 <a href="https://adminmrobo.github.io/fruitfly-lab-expressions/motions.html">모션 라이브러리</a>의 공식 시트를 그대로 씁니다. 주판봇은 실망, 초파리는 의심 동작으로 받아 냅니다.</p>'
           '<div class="fin" data-fin="A6,S5,M5" data-base="assets/motions/"></div><script src="assets/js/finisher.js" defer></script>'
         + talk([("fruitfly", "…별이 돌아요. 리미터 안쪽에서 다시 그릴게요.", "e07"),
                 ("doctor", "네, 그럼 리미터는 그대로 둡니다. 다음 그림부터도 이 선 안에서 만들어요.", "e09")], up="")
         + '<div class="box"><h4>리미터 안쪽과 바깥</h4>'
           '<p><b>안쪽(싣는다)</b> — 지금 갤러리에 실린 그림 수준까지. 참고 그림의 구도·자세·옷차림을 따라가 제복처럼 보이는 차림, 소품으로 든 칼·총, 몸선이 보이는 옷이 나온 그림도 여기에 든다.</p>'
           '<p><b>바깥(만들지 않는다)</b> — 이보다 노출이 많거나 성적인 그림, 실존 인물로 보이는 사진, 실제 상표·로고가 든 그림. 이번에 만든 것 가운데 실사 인물 2장과 로고 1장은 싣지 않고 다시 만든다.</p>'
           '<p class="small">요청할 때 쓰는 GPT 이미지 API의 검열(moderation)은 낮춰 두었다. 그래서 리미터는 도구가 아니라 연구실이 결과를 보고 지킨다.</p></div>')
h = [head("생성편 · 그리는 손 — 캐릭터 × 인공지능", 0, []),
     '<nav class="top"><div class="wrap"><b>생성편</b><a href="#eps">편 목록</a><a href="#journey">전체 지도</a><a href="#limit">리미터</a><a href="https://adminmrobo.github.io/character_x_ai_classify/">분류편</a><a href="https://adminmrobo.github.io/character_x_ai/">시리즈 첫 화면</a></div></nav>'
     + _SB.epbar({"dir": ""}, up=""),
     '<main class="wrap">' + TRACK_COVER + '<span class="tag make">생성편 · 그리는 손</span>',
     '<h1>줄이고, 되살리고, 그린다</h1><p class="kicker">캐릭터 × 인공지능 — 인공지능 알고리즘으로 캐릭터 그림을 그리고 고치는 일</p>', f'<p class="by">{AUTHOR}</p>',
     '<div class="three"><h3>처음 오신 분께 — 세 줄 요약</h3><ol><li>생성편은 AI가 캐릭터 그림을 <b>만드는</b> 방법을, 사람이 쓴 규칙(0편)에서 스스로 고치는 엔진(5편)까지 AI가 실제로 배우는 순서대로 따라갑니다.</li>'
     '<li>편마다 페이지 안에서 작은 엔진을 직접 돌려 숫자로 확인하고, 같은 원리가 큰 그림 도구(GPT 이미지 등) 안에서 어떻게 쓰이는지 실제 그림으로 봅니다.</li>'
     '<li>분류편(그림을 가르는 눈)과 짝을 이룹니다. 같은 번호를 분류 → 생성 순서로 번갈아 읽으면 가장 쉽습니다. 특별편 셋은 본편 뒤에 읽습니다.</li></ol></div>',
     '<h2 id="eps">편 목록</h2><h3>본편 — 생성 0~5 (편마다 2부)</h3><div class="parts">' + "".join(f'<a href="{u}"><b>생성 {n} · {E(t)}</b><span>1부 · 2부 — 원리 → 실제 도구 안에서 → 겪은 일 → 해 보기</span></a>' for n, t, u in rows[:6]) + '</div>'
     '<h3>특별편 — 본편을 다 읽은 뒤 (편마다 5부)</h3><div class="parts">' + "".join(f'<a href="{u}"><b>{n} · {E(t)}</b><span>본편의 원리를 실제 작업에 써 보는 편</span></a>' for n, t, u in rows[6:]) + '</div>',
     '<h2>읽는 순서</h2><p>분류 0 → 생성 0 → 분류 1 → 생성 1 → … → 분류 5 → 생성 5 → 특별 1(멈출 곳) → 특별 2(피규어) → 특별 3(게임 에셋). 생성편 0~5는 편마다 두 부로 되어 있고, 한 부는 40~60분이면 읽고 실험까지 할 수 있습니다. 부마다 <b>원리 → 실제 도구 안에서 → 실제로 겪은 일 → 해 보기</b> 순서이고, 맨 위의 <b>프롬프트 한 줄의 여행</b> 그림이 그 부가 큰 그림 도구의 어디를 다루는지 보여 줍니다. '
     '<a href="https://adminmrobo.github.io/character_x_ai/">시리즈 첫 화면</a> · <a href="https://adminmrobo.github.io/character_x_ai_classify/">분류편</a></p>',
     '<h2 id="journey">프롬프트 한 줄의 여행 — 생성편 전체 지도</h2><p>큰 그림 도구에 문장 한 줄을 넣으면 그림이 나오기까지 위 줄의 단계를 거치고, 도구는 그 전에 아래 줄의 단계를 미리 배워 둡니다. 생성편 0~5는 상자 하나하나를 작은 엔진으로 직접 만들어 보고, 실제 도구에서는 어떻게 하는지 이어서 설명합니다. 상자 아래의 편 번호를 따라가세요.</p>'
     + '<div class="jwrap">' + big_builder.journey_svg("wtndczprf") + '</div><p class="small">공개 논문에 나온 널리 쓰이는 짜임(잠재 확산)을 기준으로 그렸습니다. GPT 이미지 모델처럼 내부를 공개하지 않은 도구는 다를 수 있습니다.</p>',
     LIMIT,
     '</main></body></html>']
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write("".join(h))
print("built")
# 빌드가 지운 지식 색인과 외국어판 언어 고르기를 다시 덧붙인다(ahnboat_translations가 덧붙인 것)
import subprocess as _sp
for _cmd in (["kg/reapply.py", ROOT], ["tools/reapply_i18n.py"], ["build/make_gsteps_review.py"]):
    if os.path.exists(os.path.join(ROOT, _cmd[0])):
        _r = _sp.run([sys.executable, os.path.join(ROOT, _cmd[0])] + _cmd[1:], capture_output=True, text=True); print(_r.stdout.strip()[-120:])
