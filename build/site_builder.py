"""캐릭터 × 인공지능 · 공통 부품 — 편 사이트 빌더 v1 (2026-12-01)
트랙 저장소의 build/content_XX.py(EP 딕셔너리)를 읽어 편 목차와 부 페이지를 만든다.
사용: python3 build/build.py  (트랙 저장소에서, 이 파일을 build/site_builder.py로 복사해 쓴다)"""
import re, html, os

E = html.escape
AUTHOR = '글 · 안상선 ((주)M-Robo 대표) · <a href="https://adminmrobo.github.io/who_am_i/who_am_i.html">저자 소개</a>'
WHO = {"doctor": "박사", "haru": "조수 하루", "sia": "시아", "moa": "모아", "jupanbot": "주판봇", "fruitfly": "초파리", "teacher": "작화 선생님"}


def head(title, depth, scripts):
    up = "../" * depth
    s = "".join(f'<script src="{up}{x}"></script>' for x in scripts)
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><link rel="stylesheet" href="{up}assets/site.css">{s}</head><body>"""


def plabel(i, n):
    """부 번호 i(1부터)를 두 개씩 묶은 큰 부 번호로: 1→1.1, 2→1.2, 3→2.1 … 홀수 개의 마지막은 큰 부 하나(예: 5개 중 5→3)."""
    g = (i + 1) // 2
    return str(g) if (i == n and n % 2 == 1) else f"{g}.{1 if i % 2 else 2}"


def ngroups(n):
    return (n + 1) // 2


_PAIR = re.compile(r"(?<![\d.\w])(\d{1,2})([·~,–-])(\d{1,2})부(?![터분족])")
_PRE = re.compile(r"(?<![\d.\w])(\d{1,2})부(?![터분족])")


def relabel(html_text, n):
    """완성된 페이지 글에서 'N부'를 묶음 번호로 바꾼다(태그 속 주소는 'N부'가 없어 그대로)."""
    def f(m):
        k = int(m.group(1))
        return (plabel(k, n) + "부") if 1 <= k <= n else m.group(0)
    def f2(m):
        a, b = int(m.group(1)), int(m.group(3))
        if 1 <= a <= n and 1 <= b <= n:
            return plabel(a, n) + m.group(2) + plabel(b, n) + "부"
        return m.group(0)
    html_text = _PAIR.sub(f2, html_text)
    return _PRE.sub(f, html_text)


EPLIST = []   # [(짧은 이름, 폴더, 그룹 이름)] — build.py가 채운다. 비어 있으면 편 바꾸기 줄을 그리지 않는다


def epbar(ep, up="../"):
    """모든 편으로 가는 둘째 줄 메뉴 — 지금 편은 진하게"""
    if not EPLIST:
        return ""
    out, last = [], None
    for name, d, grp in EPLIST:
        if grp != last:
            out.append(f'<i>{E(grp)}</i>'); last = grp
        on = "on" if d == ep.get("dir") else ""
        out.append(f'<a href="{up}{d}/index.html" class="{on}">{E(name)}</a>')
    return ('<div class="epbar"><div class="wrap">' + "".join(out) + "</div></div>"
            "<script>document.querySelectorAll('nav.top a.on,.epbar a.on').forEach(function(e){var w=e.parentNode;if(w.scrollWidth>w.clientWidth)w.scrollLeft=e.offsetLeft-w.clientWidth/2+e.offsetWidth/2})</script>")


def short_title(p):
    return p.get("short") or p["title"].split(" — ")[0]


def topnav(ep, cur, depth):
    up = "../" * depth
    items = [f'<b>{E(ep["track_name"])} {ep["no"]}</b>', f'<a href="index.html" class="{"on" if cur == "index" else ""}">목차</a>']
    n = len(ep["parts"])
    if not ep.get("pair_parts"):                        # 부마다 번호와 짧은 제목
        for i, p in enumerate(ep["parts"], 1):
            items.append(f'<a href="p{i}.html" class="{"on" if cur == i else ""}">{i}&#xBD80; {E(short_title(p))}</a>')
        items.append(f'<a href="{up}index.html">트랙 목차</a>')
        return '<nav class="top"><div class="wrap">' + "".join(items) + "</div></nav>" + epbar(ep, up)
    for g in range(1, ngroups(n) + 1):                 # 두 부씩 묶어 큰 부 하나로 보인다
        ks = [k for k in (2 * g - 1, 2 * g) if k <= n]
        on = "on" if cur in ks else ""
        if len(ks) == 1:
            items.append(f'<a href="p{ks[0]}.html" class="{on}">{g}&#xBD80;</a>')
        else:
            items.append(f'<span class="pgrp {on}"><i>{g}&#xBD80;</i><a href="p{ks[0]}.html" class="{"on" if cur == ks[0] else ""}">{g}.1</a><a href="p{ks[1]}.html" class="{"on" if cur == ks[1] else ""}">{g}.2</a></span>')
    items.append(f'<a href="{up}index.html">트랙 목차</a>')
    return '<nav class="top"><div class="wrap">' + "".join(items) + "</div></nav>" + epbar(ep, up)


# 대화 표정 그림 — assets/chars/<인물>_<표정>.webp (fruitfly-lab-expressions 표정, 작화 선생님은 설정 시트에서 자른 얼굴)
# e01 기쁨 · e04 놀람 · e07 설명 · e08 안내 · e09 생각 · e10 좋아요 · e13 보통 · e14 쑥스러움 · e15 당황 · e16 자신만만 · e19 신남 · e20 머쓱 · e24 충격
EXPR = {"doctor": "e09", "haru": "e10", "sia": "e13", "moa": "e08", "jupanbot": "e16", "fruitfly": "e07", "teacher": "e09"}
COLOR = {"doctor": "#7a3fd6", "haru": "#c42a6e", "sia": "#3d3d52", "moa": "#93651a", "jupanbot": "#0b7a86", "fruitfly": "#c93030", "teacher": "#1f3a5f"}


def talk(lines, up="../"):
    h = ['<div class="talk">']
    for ln in lines:
        w, t = ln[0], ln[1]
        e = ln[2] if len(ln) > 2 else EXPR.get(w, "e13")
        name = WHO.get(w, w)
        img = f'<img src="{up}assets/chars/{w}_{e}.webp" alt="{E(name)}" width="56" height="56">' if w in EXPR else f'<span class="noimg">{E(name[:1])}</span>'
        h.append(f'<div class="line">{img}<div class="bub"><b style="color:{COLOR.get(w, "#1f3a5f")}">{E(name)}</b>{E(t)}</div></div>')
    return "".join(h) + "</div>"


def quiz_html(q, qid):
    opts = "".join(f'<button type="button" class="qopt" data-ok="{1 if n == q["ans"] else 0}">{"①②③④"[n]} {E(o)}</button>' for n, o in enumerate(q["opts"]))
    return (f'<div class="quiz" id="{qid}"><p class="qq"><b>확인 퀴즈</b> — {E(q["q"])}</p><div class="qopts">{opts}</div>'
            f'<details class="hint"><summary>힌트</summary>{E(q["hint"])}</details><p class="qres" hidden></p>'
            f'<details class="qexp"><summary>정답과 해설</summary><b>{"①②③④"[q["ans"]]}</b> {E(q["exp"])}</details></div>')


def rich_step(i, k, s, scene_attr="data-step", alts=None):
    # 짜임(기본 길): 이어서·배울 것 → 대화(질문) → 쉽게 말하면 → 실험 → 하루의 결과 보고 → 결과 풀이 → 그림 → 그림으로 보는 예 → 더 깊이(왜·이론과 적용·수식·일상과 현장·AI 결과·주의, 접음) → 퀴즈
    h = [f'<div class="step rich" id="s{k}"><h3>{i}-{k}. {E(s["title"])}</h3><p class="sub">{E(s["sub"])}</p>']
    lead = ""
    if s.get("bridge"):
        lead += f'<p><b>이어서</b> {E(s["bridge"])}</p>'
    if s.get("point"):
        lead += f'<p><b>이 단계에서 배울 것</b> {E(s["point"])}</p>'
    if lead:
        h.append(f'<div class="lead">{lead}</div>')
    dl = s.get("dialog") or []
    end = [s["dialog_end"]] if s.get("dialog_end") else dl[-1:]
    if not s.get("dialog_end"):
        dl = dl[:-1]
    if dl:
        h.append(talk(dl))
    w = s["why"]
    deep = []                                              # '더 깊이'에 넣을 것: 왜 · 이론과 적용 · 수식 · 일상과 현장 · AI 결과 · 주의
    deep.append('<div class="box why"><h4>왜 이렇게 하나</h4>'
             f'<p><b>무엇이 문제인가</b> — {E(w["problem"])}</p><p><b>그냥 하면 막히는 곳</b> — {E(w["stuck"])}</p>'
             f'<p><b>이렇게 푼다</b> — {E(w["solve"])}</p></div>')
    if s.get("theory") or s.get("apply"):
        def tb(kind, d):
            return (f'<div class="box {kind}"><h4>{"이론 — rule base에서 agent까지" if kind == "th" else "적용 — AI는 이미지를 어떻게 구분할까?"}</h4>'
                    f'<p class="src"><a href="{E(d["url"])}" target="_blank" rel="noopener">{E(d["src"])}</a></p>' + "".join(f"<p>{E(x)}</p>" for x in d["text"]) + "</div>")
        deep.append('<div class="grid2 ta">' + (tb("th", s["theory"]) if s.get("theory") else "") + (tb("ap", s["apply"]) if s.get("apply") else "") + "</div>")
    m = s.get("math")
    if m:
        deep.append('<div class="box math"><h4>수식 상자</h4>' + talk([("haru", m["q"], "e09")]) +
                 f'<p><b>말로 하면</b> — {E(m["words"])}</p><p><b>숫자로 한 번 해 보기</b></p><ol class="nums">' + "".join(f"<li>{E(x)}</li>" for x in m["nums"]) + "</ol>"
                 f'<p class="formula">{E(m["formula"])}</p>'
                 f'<details class="fold"><summary>식 조각 풀이 · 학교 수학으로 보면</summary><p>{E(m["school"])}</p><table class="parts-t"><tr><th>식 조각</th><th>뜻</th></tr>' + "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td></tr>" for a, b in m["parts"]) + "</table></details>"
                 + talk([("haru", m["aside"], "e10")]) + "</div>")
    if s.get("daily_ex"):
        deep.append(f'<div class="box"><h4>일상으로 치면 · 그림·검수 현장에서는</h4><p><b>일상</b> — {E(s["daily_ex"])}</p><p><b>현장</b> — {E(s["field_ex"])}</p></div>')
    if s.get("ai"):
        deep.append(f'<div class="box ai"><h4>AI 결과, 그대로 써도 될까?</h4><p>{E(s["ai"]["q"])}</p><details><summary>답 보기</summary><p>{E(s["ai"]["a"])}</p></details></div>')
    if s.get("caution"):
        deep.append(f'<div class="box caution"><h4>주의할 점</h4><p>{E(s["caution"])}</p></div>')
    if w.get("easy"):
        h.append(f'<p class="easy"><b>쉽게 말하면</b> {E(w["easy"])}</p>')
    if s.get("diagram"):
        h.append('<div class="es">' + '<span class="arr">→</span>'.join(f'<div class="esb"><b>{E(a)}</b><small>{E(b)}</small><p>{E(c)}</p></div>' for a, b, c in s["diagram"]) + "</div>")
    if s.get("panel"):
        h.append(f'<div class="panel"><div class="ph"><b>실험 — {E(s["panel_title"])}</b><small>{E(s["panel_note"])}</small></div><div {scene_attr}="{E(s["panel"])}"></div></div>')
    if end:
        h.append(talk(end))
    if s.get("interp"):
        h.append('<div class="box interp"><h4>결과 풀이</h4><ol>' + "".join(f"<li>{E(x)}</li>" for x in s["interp"]) + "</ol></div>")
    ik = s.get("img", f"s{i}_{k}")
    if ik is not False:
        h.append(img_slot(ik, (alts or {}).get(ik) or s.get("img_alt", s["title"])))
    if s.get("examples"):
        al = alts or {}
        h.append('<div class="exs"><h4>그림으로 보는 예 — 판정기로 직접 재 보기</h4><p class="small">그림마다 얼굴을 찾아(주황 테두리) 머리 자리의 밝기·붉은빛·노란빛을 재고, 1부의 규칙 세 줄로 판정한 결과입니다. 그림을 누르면 크게 열립니다.</p>'
                 + "".join(f'<div class="exrow"><figure class="exfig" data-gal="{E(key)}"><a href="../assets/img/{IMG["ep"]}/{E(key)}.webp" target="_blank" rel="noopener"><span class="exwrap"><img src="../assets/img/{IMG["ep"]}/{E(key)}.webp" alt="{E(al.get(key, key))}" loading="lazy"></span></a><figcaption>{E(al.get(key, ""))}</figcaption></figure>'
                           f'<div class="exan"><div class="exmeas" data-gal="{E(key)}"></div><p>{E(n)}</p></div></div>' for key, n in s["examples"])
                 + (f'<div class="panel"><div class="ph"><b>실험 — {E(s["ex_panel"][1])}</b><small>{E(s["ex_panel"][2])}</small></div><div data-step="{E(s["ex_panel"][0])}"></div></div>' if s.get("ex_panel") else "")
                 + "</div>")
    names = ["왜 이렇게 하나"] + (["이론과 적용"] if (s.get("theory") or s.get("apply")) else []) + (["수식 상자"] if m else []) + (["일상과 현장"] if s.get("daily_ex") else []) + (["AI 결과 점검"] if s.get("ai") else []) + (["주의할 점"] if s.get("caution") else [])
    h.append(f'<details class="deeper"><summary>더 깊이 — {" · ".join(names)}</summary>' + "".join(deep) + "</details>")
    h.append(quiz_html(s["quiz"], f"q{i}_{k}") + "</div>")
    return "".join(h)


def end_sections(ep, i, p):
    h = []
    if p.get("goals"):
        h.append('<h2 id="check">학습 목표 점검</h2><p>처음에 세운 목표를 스스로 확인합니다. 확인한 목표에 표시하세요(이 화면에서만 쓰이고 저장되지 않습니다).</p><ul class="gcheck">'
                 + "".join(f'<li><label><input type="checkbox"> {E(g)}</label> <a href="#{a}" class="small">다시 보기</a></li>' for g, a, c in p["goals"]) + "</ul>")
    ev = p.get("eval")
    if ev:
        tot = [sum(r[1]) for r in ev["rows"]]
        h.append('<h2 id="eval">평가 — 평가단의 채점</h2><table><tr><th>평가단</th>' + "".join(f"<th>{E(x)}</th>" for x in ev["items"]) + '<th>합계(15)</th><th>한 줄 평</th></tr>'
                 + "".join(f'<tr><td><b>{E(r[0])}</b></td>' + "".join(f"<td>{v:.1f}</td>" for v in r[1]) + f"<td><b>{t:.1f}</b></td><td>{E(r[2])}</td></tr>" for r, t in zip(ev["rows"], tot))
                 + f'</table><p class="small">점수는 5점 만점이며 이 페이지를 위한 예시값입니다. 평균 합계 {sum(tot) / len(tot):.1f}점.</p>' + talk([("doctor", ev["doctor"], "e08")]))
    sm = p.get("summary")
    if sm:
        h.append('<h2 id="sum">정리</h2><table><tr><th>단계</th><th>식·숫자</th><th>작업 요령</th></tr>' + "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>" for a, b, c in sm) + "</table>")
    nx = p.get("next")
    if nx:
        h.append('<h2 id="next">다음으로</h2>' + talk(nx["talk"]) + f'<p class="go"><a href="{E(nx["link"])}">{E(nx["label"])}</a></p>')
    kg = p.get("kg")
    if kg:
        h.append('<h2 id="kg">지식 색인</h2><table><tr><th>종류</th><th>이름</th><th>뜻</th></tr>' + "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>" for a, b, c in kg) + "</table>")
        import json as _j
        pack = {"@context": "https://schema.org", "@type": "LearningResource", "name": p["title"], "isPartOf": ep["title"], "author": "안상선 ((주)M-Robo 대표)",
                "about": [{"@type": "DefinedTerm", "termCode": a, "name": b, "description": c} for a, b, c in kg],
                "citation": [{"@type": "CreativeWork", "author": a, "datePublished": y, "name": t, "publisher": pub} for a, y, t, pub in p.get("bib", [])]}
        js = _j.dumps(pack, ensure_ascii=False)
        h.append('<h2 id="export">온톨로지·서지 꾸러미</h2><p>이 부의 개념 노드와 참고 문헌을 JSON-LD로 내려받습니다.</p>'
                 f'<script type="application/ld+json">{js}</script><button type="button" class="dl" data-json=\'{E(js)}\'>JSON-LD 내려받기</button>'
                 '<ul class="bib">' + "".join(f"<li>{E(a)} ({y}). <i>{E(t)}</i>. {E(pub)}.</li>" for a, y, t, pub in p.get("bib", [])) + "</ul>")
    return "".join(h)


IMG = {"root": None, "ep": None}   # build()가 채운다: 그림이 들어오면 assets/img/<편>/<키>.webp를 보인다


GCAT = [("화풍 다시 그리기", None),
        ("비교 · 설정 시트 · 여러 컷", r"분할|시트|연도별|\d컷|두 컷|세 컷|네 컷|여섯 컷|아홉 컷|콜라주|표정 [가-힣]+ 가지|[23]×[23]|헤어스타일 아홉"),
        ("여럿이 함께", r"두 여성|두 인물|두 사람|세 사람|세 인물|세 여성|여럿|단체|사람들|친구|커플|군중|자매|모두|[가-힣]+와 [가-힣]+(?:가|이) (?:함께|나란히|마주)"),
        ("액션 · 판타지", r"전투|장검|칼을|칼과|검을|검술|마법|기사|갑옷|무기|판타지|괴물|총을|권총|격투|싸움|날개|드래곤|메카|우주|이세계|레이싱"),
        ("밤 · 어두운 장면", r"밤|야경|어두운|네온|달빛"),
        ("야외 · 풍경", r"야외|거리|숲|나무|바다|하늘|공원|들판|해변|도시|정원|단풍|눈밭|벚꽃|강가|산책|골목|옥상|해질|꽃길|돌계단|건널목|노을"),
        ("실내 · 일상", r"방 안|침대|책상|카페|창가|작업실|부엌|소파|교실|도서관|의자|실내|욕실|가게|사무실|탁자|연구실"),
        ("인물 초상", r".")]


def gcat(x):
    import re
    if x["use"] == "갤러리 다시 그리기":
        return GCAT[0][0]
    for n, rx in GCAT[1:]:
        if re.search(rx, x["alt"]):
            return n


# 단계로 보기: 그림마다 먼저 잡을 기준 하나(구도·표정·제스처·동작·주변 배경·포즈)를 고른다 — 앞 규칙이 먼저
GASPECT = [("구도", r"격자|\d컷|컷 |컷마다|모음|콜라주|시트|일람|띠로|단체|벤 다이어그램|대비|포스터 구도|여러 표정"),
           ("동작", r"전투|휘날|걷는|뻗|주먹|치켜|격투|뛰|달리|날아"),
           ("주변 배경", r"거리|꽃밭|숲|온실|창가|교실|계단|케이지|함선|우주|바다|하늘|공원|방에서|병아리 더미"),
           ("표정", r"표정|클로즈업|미소|웃|윙크|볼을|고개 돌린|무표정|눈가|당황|올려다|눈을 감"),
           ("제스처", r"손을|손으로|팔을|두 팔|브이|만지|안은|안고|들고|받쳐|잡은|대 보는|가린|든 "),
           ("포즈", r"전신|서 있|선 |서서|앉|쪼그려|무릎|기대|입상")]
GSTEP_LEAD = {
    "g0": ("닮음 점수", "규칙 편의 방식으로 한 겹씩 쌓습니다. <b>기준선 → 인물 자리 → 덧칠 두 번 → 완성</b>의 순서를 사람이 미리 정해 둔 규칙으로 보면 됩니다."),
    "g1": ("닮음 점수", "1편에서 본 것처럼 이름표가 없어도 그림의 짜임(윤곽·구도선)은 숫자로 뽑을 수 있습니다. 첫 그림의 진한 선은 사람이 그린 선이 아니라 밝기 차이로 자동으로 뽑은 윤곽입니다."),
    "g2": ("닮음 점수", "2편의 '노이즈 빼기'를 단계로 펼쳐 보인 줄입니다. 실제 확산 모델은 수십 단계를 거치고, 여기서는 네 단계로 줄였습니다."),
    "g3": ("보상", "<b>한 줄이 강화학습 한 판입니다.</b> 지금 그림이 <b>상태</b>, 다음 그림으로 한 단계 고치는 일이 <b>행동</b>, 그림 아래 숫자가 <b>보상</b>입니다. "
                  "보상이 오르는 쪽으로 고쳐 가는 것이 1부의 '점수를 올리는 화가'입니다. 둘째 장에서 노이즈를 넣으면 어느 줄이든 보상이 잠깐 떨어지는데, 이것을 <b>탐험</b>(당장은 손해를 보더라도 나중 보상을 노리는 시도)에 빗대어 볼 수 있습니다. 한 단계씩의 보상만 보면 노이즈를 넣지 않는 쪽이 낫지만, 끝까지 가면 그 길이 완성에 닿습니다. 1부의 <a href='part1.html'>할인율과 나중 보상</a>이 같은 이야기입니다."),
    "g4": ("닮음 점수", "에이전트 편의 작업 계획을 그림 한 장에 옮긴 줄입니다. <b>기준 잡기 → 인물 자리 채우기 → 다듬기 두 번 → 완성</b>, 단계마다 결과를 보고 다음 도구를 고릅니다."),
    "g5": ("닮음 점수", "앞 단계 결과를 보고 다음 단계를 스스로 고치는 줄입니다. 점수가 더 오르지 않는 곳이 멈출 곳입니다."),
}


def _gjson(name):
    import json
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
    return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}


GFACES = _gjson("gsteps_faces.json")        # build/make_gsteps_faces.py가 만든 얼굴 자리
GOVERRIDE = _gjson("gsteps_override.json")  # 점검 페이지에서 고른 기준 {편: {키: 기준}} — 자동 판정보다 먼저


def gaspect(x):
    import re
    o = GOVERRIDE.get(IMG.get("ep") or "", {}).get(x["key"])
    if o:
        return o
    a = next((n for n, rx in GASPECT if re.search(rx, x["alt"])), None) or ("표정" if gcat(x) == "인물 초상" else "구도")
    fc = GFACES.get(IMG.get("ep") or "", {}).get(x["key"], [])
    if a == "표정" and len(fc) == 1 and fc[0][3] < .1:   # 얼굴이 그림 높이의 10%보다 작은 한 사람 그림은 표정보다 몸 전체가 보이므로 포즈로
        return "포즈"
    return a


def gal_lead():
    lab, lead = GSTEP_LEAD.get(IMG.get("ep") or "", ("닮음 점수", ""))
    return (f'<div class="three gsteps-lead"><p><b>단계로 보기</b> — 그림마다 다섯 장을 나란히 놓았습니다. 왼쪽 첫 장은 원본을 거의 지우고 그 그림의 <b>기준 하나</b>'
            f'(구도 · 표정 · 제스처 · 동작 · 주변 배경 · 포즈)만 진하게 남긴 그림, 둘째 장은 그 위에 인물 자리를 노이즈로 채운 그림, 셋째·넷째 장은 노이즈를 차례로 걷어 낸 그림, 오른쪽 끝이 실제 그림입니다.</p>'
            f'<p>{lead}</p>'
            f'<p class="small"><b>주의할 점</b> — 진한 선은 밝기 차이로 자동으로 뽑은 선이고, 얼굴 자리는 얼굴 찾기 도구(애니풍 얼굴 찾기, 못 찾으면 실사 얼굴 찾기)로 미리 찾아 둔 것이라 사람이 잡는 구도선과 다를 수 있습니다. 가운데 세 장은 완성 그림에 노이즈를 섞어 만든 설명용 그림이며, 생성 도구가 실제로 거친 중간 단계가 아닙니다. '
            f'그림 아래 {E(lab)}는 완성 그림과 얼마나 닮았는지를 0~1로 잰 예시값입니다. 그림을 작은 조각으로 나눠 조각마다 밝기·대비·짜임이 얼마나 같은지 재고 평균 낸 <b>닮음 지수</b>(SSIM)를 썼고, 완성 그림이면 1입니다. 실제 강화학습에서는 정답 그림 없이 판별기나 사람의 선호가 점수를 줍니다.</p>'
            f'<p><button type="button" class="gsteps-toggle">완성 그림만 보기</button></p></div>')


GRL_TITLE = "붓질 두 번, 어디부터 고칠까"


def gal_rl():
    """강화학습 편: 갤러리 그림으로 직접 돌리는 작은 Q-러닝 모델(assets/js/gal_rl.js)"""
    lab = GSTEP_LEAD.get(IMG.get("ep") or "", ("보상", ""))[0]
    return (f'<div class="panel" id="grl" data-score="{E(lab)}"><div class="ph"><b>작은 강화학습 모델 — {E(GRL_TITLE)}</b><small>갤러리 그림으로 직접 돌리는 Q-러닝</small></div>'
            '<p>위 줄에서는 단계를 사람이 정했습니다. 여기서는 <b>에이전트</b>가 직접 고릅니다. 시작은 인물 자리가 노이즈로 덮인 그림(둘째 장)이고, 붓질은 <b>두 번</b>뿐입니다.</p>'
            '<ul><li><b>상태</b> — 지금까지 고친 자리</li><li><b>행동</b> — 얼굴 · 몸 · 배경 · 윤곽 가운데 한 곳을 원본으로 되돌리기(이미 고친 곳을 또 고르면 아무것도 바뀌지 않음)</li>'
            f'<li><b>{E(lab)}</b> — 닮음 지수가 오른 만큼</li><li><b>Q표</b> — 상태마다 행동이 얼마나 좋은지 적어 두는 표. 에이전트는 정답을 모른 채 이 표만 보고 고르고, <b>탐험 비율</b>만큼은 일부러 아무 곳이나 골라 봅니다</li></ul>'
            '<div class="mathbox small"><b>Q표를 고치는 식</b> — 새 Q = 옛 Q + 0.3 × (보상 + 다음 상태에서 가장 큰 Q − 옛 Q)<br>'
            '숫자로 한 번 해 보기: 옛 Q가 0, 얼굴을 고쳐 받은 보상이 0.12, 다음 상태에서 가장 큰 Q가 0.05라면<br>'
            '0.12 + 0.05 − 0 = 0.17 → 0.3 × 0.17 = 0.051 → 새 Q = 0 + 0.051 = 0.051. 0.3은 한 번에 얼마나 고칠지 정하는 학습률(예시값)입니다.</div>'
            '<p><label>그림 고르기 <select class="grl-pick"></select></label></p>'
            '<p><button type="button" class="grl-1">한 판</button> <button type="button" class="grl-50">50판 더</button> <button type="button" class="grl-reset">처음부터</button> '
            '<label class="small">탐험 비율 <input type="range" class="grl-eps" min="0" max="0.6" step="0.05" value="0.2"> <span class="grl-eps-v">0.20</span></label></p>'
            '<div class="grl-pics"><figure><canvas class="grl-start"></canvas><figcaption>시작 상태(인물 자리 노이즈)</figcaption></figure>'
            '<figure><canvas class="grl-now"></canvas><figcaption class="grl-cap-now"></figcaption></figure>'
            '<figure><canvas class="grl-best"></canvas><figcaption class="grl-cap-best"></figcaption></figure></div>'
            '<div class="grl-q"></div><svg class="grl-curve" viewBox="0 0 520 150" role="img" aria-label="판마다의 보상 합(최근 10판 평균)과 정답선"></svg>'
            '<p class="out"></p>'
            '<p class="small"><b>주의할 점</b> — 정답선은 비교를 위해 붓질 두 번의 모든 조합을 다 해 본 값이고, 에이전트에게는 보여 주지 않습니다. 실제 강화학습에서는 조합이 너무 많아 이렇게 다 해 볼 수 없어서 탐험과 Q표가 필요합니다. '
            '얼굴·몸·배경 자리는 얼굴 찾기와 윤곽으로 어림한 것이고, 학습률 0.3과 붓질 두 번은 예시값입니다.</p></div>'
            '<script src="../assets/js/gal_rl.js" defer></script>')


def gal_grouped(xs):
    """참고 갤러리를 분류별로 묶어 보인다 — 그림마다 기준 하나에서 완성까지 다섯 단계로 펼친다(assets/js/gal_steps.js)"""
    import json
    lab = GSTEP_LEAD.get(IMG.get("ep") or "", ("닮음 점수", ""))[0]
    h = [gal_lead()] + ([gal_rl()] if (IMG.get("ep") or "")[1:] == "3" else [])
    for n, _ in GCAT:
        g = [x for x in xs if gcat(x) == n]
        if g:
            h.append(f'<h3 class="gcat">{E(n)} <small>{len(g)}장</small></h3><div class="gal gsteps" data-score="{E(lab)}">'
                     + "".join(img_slot(x["key"], x["alt"], x["use"]).replace('<figure class="pic"', f'<figure class="pic" data-aspect="{gaspect(x)}" data-seed="{E(x["key"])}" data-faces="{E(json.dumps(GFACES.get(IMG.get("ep") or "", {}).get(x["key"], []), separators=(",", ":")))}"', 1) for x in g) + "</div>")
    h.append('<script src="../assets/js/gal_steps.js" defer></script>')
    return "".join(h)


def img_slot(key, what, kind="본문"):
    fk = IMG.get("fill", {}).get(key)
    if fk and IMG["root"] and not os.path.exists(os.path.join(IMG["root"], "assets", "img", IMG["ep"], key + ".webp")):
        return (f'<figure class="pic" id="img-{E(key)}"><img src="../assets/img/{IMG["ep"]}/{E(fk[0])}.webp" alt="{E(fk[1])}" loading="lazy">'
                f'<figcaption>{E(fk[1])} <span class="small">(참고 갤러리에서 옮겨 온 그림 · 이 자리의 그림은 따로 만들지 않았습니다)</span></figcaption></figure>')
    if IMG["root"] and os.path.exists(os.path.join(IMG["root"], "assets", "img", IMG["ep"], key + ".webp")):
        return f'<figure class="pic" id="img-{E(key)}"><img src="../assets/img/{IMG["ep"]}/{E(key)}.webp" alt="{E(what)}" loading="lazy"><figcaption>{E(what)}</figcaption></figure>'
    return f'<div class="ph-img" id="img-{E(key)}">그림 준비 중 · {E(kind)} <code>{E(key)}</code><br>{E(what)}</div>'


VT_TAG = {"num": ("숫자에 잡힘", "pass"), "none": ("잡히지 않음", "muted"), "ctx": ("인물과 상관없는데 숫자를 움직임", "fail"), "weak": ("근거를 찾지 못함", "muted")}


def vt_section(ep, i, p):
    """분류편: 그림을 만든 프롬프트 낱말과 판정기가 잰 숫자 벡터를 나란히 읽는다"""
    alts = {x["key"]: x["alt"] for x in (ep.get("items") or [])}
    h = [f'<p>{ep.get("vt_intro", "")}</p>']
    for n, u in enumerate(p["vt"], 1):
        h.append(f'<div class="mk vt"><h3>풀이 {n}. {E(u["title"])}</h3>' + (f'<p class="small"><span class="tagb">근거: {E(u["basis"])}</span></p>' if u.get("basis") else ""))
        if u.get("panel"):
            h.append(f'<div class="panel"><div data-step="{E(u["panel"])}"></div></div>')
        if u.get("figs"):
            h.append('<div class="vtfig">')
            for kind, key, cap in u["figs"]:
                src = f"../assets/img/{ep['slug']}/{key}.webp" if kind == "img" else f"../assets/{kind}/{key}"
                h.append(f'<figure><img src="{E(src)}" alt="{E(alts.get(key, cap))}" loading="lazy"><figcaption>{E(cap)}</figcaption></figure>')
            h.append('</div>')
        if u.get("prompt"):
            h.append(f'<p class="att">그림을 만든 프롬프트(발췌)</p><pre class="prompt">{E(u["prompt"])}</pre>')
        if u.get("vec"):
            h.append('<table class="small"><tr><th>얼굴</th><th>밝기</th><th>붉은빛</th><th>노란빛</th><th>판정</th></tr>' + "".join(
                f'<tr><td>{E(a)}</td>' + "".join('<td>' + f'{v:.3f}'.replace('-0.000', '0.000') + '</td>' for v in f) + f'<td>{E(j)}</td></tr>' for a, f, j in u["vec"]) + '</table>')
        if u.get("words"):
            h.append('<table class="small"><tr><th>프롬프트 낱말</th><th>숫자 벡터에서는</th><th>구분</th></tr>' + "".join(
                f'<tr><td><code>{E(w)}</code></td><td>{E(t)}</td><td><span class="{VT_TAG[k][1]}">{VT_TAG[k][0]}</span></td></tr>' for w, t, k in u["words"]) + '</table>')
        h.append('<p><b>풀이</b></p><ul>' + "".join(f'<li>{E(x)}</li>' for x in u["read"]) + '</ul>')
        h.append(f'<p class="result"><b>생성편에서 이어서</b> — {E(u["gen"])}</p></div>')
    return "".join(h)


def make_section(ep, i):
    items = ep.get("items") or []
    A = {x["key"]: x for x in items}
    Bs = [x for x in items if x["part"] == i and x.get("b_of")]
    if not Bs:
        if ep["parts"][i - 1].get("no_make"):
            return f'<p>{E(ep["parts"][i - 1]["no_make"])}</p>'
        return '<p class="todo">A·B 프롬프트는 그림 요청 뒤 채웁니다.</p>'
    h = ['<p>이 부의 그림을 <b>실제로 만든 프롬프트(A)</b>와, 원리 하나만 바꾼 <b>비교 문장(B)</b>입니다. Genspark 같은 생성 도구에 기준 그림을 첨부하고 A를 넣은 뒤, 같은 대화에 B를 이어 넣어 차이를 보세요.</p>']
    for n, b in enumerate(Bs, 1):
        a = A[b["b_of"]]
        h.append(f'<div class="mk"><h3>실습 {n}. {E(a["alt"])} → {E(b["alt"])}</h3>')
        h.append(f'<p class="att">첨부할 기준 그림: {E(", ".join(a["attach"]) or "없음")} <small>(<code>assets/refs/</code>에서 내려받기)</small></p>')
        h.append(f'<div class="grid2"><div><b>A 프롬프트</b><pre class="prompt">{E(a["prompt"])}</pre><button type="button" class="copy">복사</button>{img_slot(a["key"], a["alt"], "A 결과")}</div>')
        h.append(f'<div><b>B 문장</b> <small>같은 대화에 이어서</small><pre class="prompt">{E(b["prompt"])}</pre><button type="button" class="copy">복사</button>{img_slot(b["key"], b["alt"], "B 결과")}</div></div>')
        h.append(f'<p><b>결과에서 확인할 것</b> — {E(b["check"])}</p>' + (f'<p class="result"><b>실제 결과</b> — {E(ep.get("result", {}).get(b["key"]))}</p></div>' if ep.get("result", {}).get(b["key"]) else '<p class="todo">실제 결과: 그림을 받은 뒤 A·B를 나란히 보고 무엇이 달라졌는지(또는 달라지지 않았는지) 있는 그대로 적습니다.</p></div>'))
    h.append(f'<div class="mk"><h3>실습 {len(Bs) + 1}. 내 결과로 프롬프트 만들기</h3><p>노트북 <code>practice/{ep["slug"]}_p{i}.ipynb</code>의 마지막 셀이 내가 고른 값(무리·축·자리 등)을 넣어 프롬프트를 만들어 줍니다. <b>코드 → 프롬프트 → 생성 그림</b>으로 이어 보세요.</p></div>')
    return "".join(h)


PAGE_JS = ("<script>document.querySelectorAll('.quiz').forEach(function(q){var r=q.querySelector('.qres');q.querySelectorAll('.qopt').forEach(function(b){b.addEventListener('click',function(){"
           "q.querySelectorAll('.qopt').forEach(function(x){x.classList.remove('ok','no')});var ok=b.dataset.ok==='1';b.classList.add(ok?'ok':'no');r.hidden=false;"
           "r.textContent=ok?'맞았습니다! 아래 해설도 확인해 보세요.':'아쉬워요. 힌트를 열어 보고 다시 골라 보세요.';})})});"
           "document.querySelectorAll('button.dl').forEach(function(b){b.addEventListener('click',function(){var a=document.createElement('a');"
           "a.href=URL.createObjectURL(new Blob([b.dataset.json],{type:'application/ld+json'}));a.download='ontology.jsonld';a.click();})});</script>")


def part_page(ep, i, p):
    depth = 1
    parts = [head(f'{p["title"]} — {ep["track_name"]} {ep["no"]}', depth, ep["scripts"]), topnav(ep, i, depth), '<main class="wrap">']
    if p.get("cover", "") is not None:
        parts.append(img_slot(p.get("cover") or f"cover_p{i}", f"{i}부 표지 · 16비트 RPG 픽셀아트", "표지").replace('class="ph-img"', 'class="ph-img cover"'))
    parts.append(f'<span class="tag {ep["tagclass"]}">{E(ep["judge"])}</span><span class="tag">{i}부</span>')
    parts.append(f'<h1>{E(p["title"])}</h1><p class="kicker">{E(p["sub"])}</p><p class="by">{AUTHOR}</p>')
    if ep.get("wip"):
        parts.append('<p class="todo">이 편은 아직 만드는 중입니다. 지도와 실험은 먼저 볼 수 있지만, 단계 본문은 채우는 중입니다. 완성된 편은 분류편 0입니다.</p>')
    parts.append('<div class="three"><h3>처음 오신 분께 — 세 줄 요약</h3><ol>' + "".join(f"<li>{E(x)}</li>" for x in p["three"]) + "</ol></div>")
    if p.get("goals"):
        parts.append('<div class="goals"><h3>학습 목표 — 이 부를 마치면 할 수 있는 것</h3><ol>' + "".join(f'<li>{E(g)} <a href="#{a}" class="small">확인: {E(c)}</a></li>' for g, a, c in p["goals"]) + "</ol>"
                     "</div>")
    if p.get("cast"):
        parts.append('<h2 id="cast">처음 만나는 사람들</h2><div class="cast">' + "".join(f'<div class="cm"><img src="../assets/chars/{w}_{e}.webp" alt="{E(n)}" width="64" height="64"><div><b style="color:{COLOR.get(w, "#1f3a5f")}">{E(n)}</b><p>{E(d)}</p></div></div>' for w, n, e, d in p["cast"]) + "</div>")
    parts.append(f'<h2 id="task">오늘의 과제</h2>{talk(p["talk"])}')
    if p.get("pipe"):
        pp = p["pipe"]
        parts.append(f'<h2 id="pipe">{E(pp["title"])}</h2><p>{E(pp["lead"])}</p><div class="panel"><div class="ph"><b>{E(pp["panel_title"])}</b><small>{E(pp["note"])}</small></div><div data-step="{E(pp["id"])}"></div></div>')
    if p.get("recap"):
        rc = p["recap"]
        parts.append('<h2 id="recap">복습 — 지난 콘텐츠에서 배운 것</h2><p class="small">' + " · ".join(f'<a href="{E(u)}" target="_blank" rel="noopener">{E(t)}</a>' for t, u in rc.get("links", [])) + "</p>" + talk(rc["lines"]))
        parts.append('<h2 id="map">작화 선생님의 3D 설명 — 사진 구분에서는 어떻게 되나</h2>' + talk(rc["ask"]) + talk(rc["teacher"]) + f'<p>{E(p["map_intro"])}</p>')
    else:
        parts.append(f'<h2 id="map">지도로 먼저 보기</h2>' + (f'<p class="small">{E(p["map_lead"])}</p>' if p.get("map_lead") else "") + f'<p>{E(p["map_intro"])}</p>')
    parts.append(f'<div class="panel"><div class="ph"><b>{E(p.get("map_title", "3D 지도"))}</b><small>{E(p["map_note"])}</small></div><div data-scene="{E(p["scene"])}"></div></div>')
    parts.append('<p class="say3"><b>무슨 일이 일어났나</b> — ' + " ".join(E(x) for x in p["say3"]) + "</p>")
    for ld in p.get("ladders", []):                        # 단계 갤러리: 리미터 안쪽에서 바깥쪽으로
        cells, crossed = [], False
        for src, lab, st in ld["cards"]:
            if st in ("out", "none") and not crossed:
                cells.append('<div class="lad-line"><span>리미터</span></div>'); crossed = True
            tag = {"in": "안쪽", "line": "선 위", "out": "바깥 · 가림", "none": "바깥 · 만들지 않음", "lvl": ""}[st]
            ok = src and IMG["root"] and os.path.exists(os.path.join(IMG["root"], "assets", "img", src + ".webp"))
            body = (f'<a href="../assets/img/{E(src)}.webp" target="_blank" rel="noopener"><img src="../assets/img/{E(src)}.webp" alt="{E(lab)}" loading="lazy"></a>' if ok
                    else ('<div class="lad-ban"><img src="../assets/img/g6/logo_ban.webp" alt="금지 마크" loading="lazy"><p>만들지 않습니다</p></div>' if st == "none" else f'<div class="ph-img">그림 준비 중 · <code>{E(src or "")}</code></div>'))
            cells.append(f'<figure class="lad lad-{ {"line": "on"}.get(st, st)}">{body}<figcaption>{("<b>" + tag + "</b> · ") if tag else ""}{E(lab)}</figcaption></figure>')
        parts.append(f'<h2>{E(ld["title"])}</h2><p>{ld["lead"]}</p><div class="ladder">' + "".join(cells) + "</div>")
    if p.get("engine"):
        en = p["engine"]
        parts.append(f'<h2 id="engine">엔진실 — {E(en["title"])}</h2><p>{E(en["intro"])}</p>')
        parts.append(f'<div class="panel"><div class="ph"><b>{E(ep["engine_name"])}</b><small>{E(en["note"])}</small></div><div data-scene="{E(en["scene"])}"></div></div>')
    if p.get("points"):
        parts.append('<h2 id="words">이 부에서 만날 낱말</h2><dl class="pts">' + "".join(f"<dt>{E(a)}</dt><dd>{E(b)}</dd>" for a, b in p["points"]) + "</dl>")
    if p.get("steps_rich"):
        parts.append('<nav class="toc"><b>이 부의 단계</b> ' + " · ".join(f'<a href="#s{k}">{k}. {E(s["title"])}</a>' for k, s in enumerate(p["steps_rich"], 1)) + "</nav>")
        for k, s in enumerate(p["steps_rich"], 1):
            parts.append(rich_step(i, k, s, alts={x["key"]: x["alt"] for x in (ep.get("items") or [])}))
    else:
        alts = {x["key"]: x["alt"] for x in (ep.get("items") or [])}
        for k, s in enumerate(p["steps"], 1):
            parts.append(f'<div class="step" id="s{k}"><h3>{i}-{k}. {E(s[0])}</h3><p class="sub">{E(s[1])}</p>')
            if not (len(s) > 2 and s[2] is False):          # s[2] = False: 그림 없는 단계
                parts.append(img_slot(f"s{i}_{k}", alts.get(f"s{i}_{k}") or (s[2] if len(s) > 2 and s[2] else "단계 그림")))
            bd = (p.get("body") or {}).get(k)
            if bd:                                          # 기본 길: 쉽게 말하면 → 풀이 → 더 깊이(접음)
                parts.append(f'<p class="easy"><b>쉽게 말하면</b> {E(bd[0])}</p>' + "".join(f"<p>{x}</p>" for x in bd[1])
                             + (f'<details class="deeper"><summary>더 깊이</summary>' + "".join(f"<p>{x}</p>" for x in bd[2]) + "</details>" if len(bd) > 2 and bd[2] else "") + "</div>")
            elif len(s) > 3 and s[3]:                       # 짧은 본문(단락 목록)이 있으면 싣는다
                parts.append("".join(f"<p>{x}</p>" for x in s[3]) + "</div>")
            else:
                parts.append('<p class="todo">본문(왜 이렇게 하나 · 수식 상자 · 대화 · 실험 · 풀이 · AI 결과 · 주의할 점 · 퀴즈)은 확인 뒤 채웁니다.</p></div>')
    for ft, fseq in p.get("fin_anim", []):
        parts.append(f'<h2>{E(ft)}</h2><div class="fin" data-fin="{E(fseq)}" data-base="../assets/motions/"></div>')
    if p.get("fin_anim"):
        parts.append('<script src="../assets/js/finisher.js" defer></script>')
    if p.get("quiz"):
        parts.append('<h2 id="quiz">확인 퀴즈</h2>' + quiz_html(p["quiz"], f"q{i}"))
    for gt, keys in p.get("img_groups", []):               # 부마다 묶어 보이는 그림(비교 · 결과물 · 필살기 등)
        al = {x["key"]: x["alt"] for x in (ep.get("items") or [])}
        parts.append(f'<h2>{E(gt)}</h2><div class="gal">' + "".join(img_slot(k2, al.get(k2, k2), "그림") for k2 in keys) + "</div>")
    ils = [x for x in (ep.get("items") or []) if x["use"] == "개념 일러스트" and x["part"] == i]
    if ils:
        parts.append('<h2 id="illust">개념 일러스트</h2>' + "".join(img_slot(x["key"], x["alt"], "개념 일러스트") for x in ils))
    elif p.get("illust"):
        parts.append('<h2 id="illust">개념 일러스트</h2>' + "".join(img_slot(f"il{i}_{k}", t, "개념 일러스트") for k, t in enumerate(p.get("illust", []), 1)))
    if not p.get("no_code"):
        parts.append(f'<h2 id="practice">실습 코드</h2><p><a href="https://colab.research.google.com/github/adminmrobo/{ep["repo"]}/blob/main/practice/{ep["slug"]}_p{i}.ipynb">Colab에서 노트북 열기</a> · <a href="https://github.com/adminmrobo/{ep["repo"]}/blob/main/practice/{ep["slug"]}_p{i}.ipynb"><code>practice/{ep["slug"]}_p{i}.ipynb</code></a> · 도구 <code>practice/scripts/</code> — {E(p.get("code", ""))}</p>')
    if p.get("no_make_section"):
        pass
    elif p.get("vt"):
        parts.append('<h2 id="make">글과 숫자로 풀어 보기 — 판정을 프롬프트로 읽기</h2>' + vt_section(ep, i, p))
    else:
        parts.append('<h2 id="make">프롬프트로 직접 만들어 보기</h2>' + make_section(ep, i))
    placed = {key for pp in ep["parts"] for st in (pp.get("steps_rich") or []) for key, _ in (st.get("examples") or [])}
    gal = [x for x in (ep.get("items") or []) if x["use"] in ("참고 갤러리", "갤러리 다시 그리기") and x["part"] == i and x["key"] not in placed]
    if placed and not gal:
        gal = None
    if gal is not None:
        used = set(ep.get("moved") or {})        # 빈자리에 옮겨 쓴 그림도 갤러리에는 그대로 남긴다
        gal = [x for x in gal if x["key"] not in (ep.get("hold") or {}) and x["key"] not in used]
    if gal is None:
        pass
    elif gal:
        parts.append('<h2 id="gallery">참고 갤러리</h2><p>참고 그림의 구도·포즈·화풍만 가져와 연구실 인물로 다시 그린 그림과, 연구실 그림을 다른 화풍으로 다시 그린 그림입니다. 참고 그림 원본은 싣지 않습니다.</p>' + (f'<p class="small">{ep["gallery_note"]}</p>' if ep.get("gallery_note") else "")
                     + ('<p class="small">이 부의 그림만 분류별로 실었습니다. 편 전체 그림은 <a href="index.html#gallery">편 목차의 참고 갤러리</a>에서 분류별로 모아 봅니다.' + (f' 경계 직전 그림 {len(ep["moved"])}장은 <a href="../06_limit/index.html">특별편 1 「그리기 전에 멈출 곳」</a>으로 옮겼습니다.' if any(k in (ep.get("moved") or {}) for k in [x["key"] for x in (ep.get("items") or []) if x["part"] == i]) else "") + '</p>' if ep.get("gallery_cats") else "")
                     + (gal_grouped(gal) if ep.get("gallery_cats") else '<div class="gal">' + "".join(img_slot(x["key"], x["alt"], x["use"]) for x in gal) + "</div>"))
    else:
        parts.append('<h2 id="gallery">참고 갤러리</h2><p class="todo">참고 그림의 구도·포즈·화풍을 연구실 인물로 다시 그린 그림이 들어갑니다(1차 그림 뒤).</p>')
    parts.append(end_sections(ep, i, p))
    nav = ['<div class="next">']
    nav.append(f'<a href="p{i-1}.html">← {i-1}부</a>' if i > 1 else '<a href="index.html">← 목차</a>')
    nav.append(f'<a href="p{i+1}.html">{i+1}부 →</a>' if i < len(ep["parts"]) else f'<a href="{E(ep["pair_link"])}">짝 편으로 →</a>')
    parts.append("".join(nav) + "</div></main>")
    parts.append(f'<footer><div class="wrap">{ep["footer"]}</div></footer>')
    parts.append(f'<script src="../assets/js/{ep["scenes_js"]}"></script>')
    for js in p.get("extra_js", []):
        parts.append(f'<script src="../assets/js/{js}"></script>')
    if p.get("steps_js"):
        parts.append(f'<script src="../assets/js/{p["steps_js"]}"></script>')
    parts.append(PAGE_JS)
    parts.append("<script>document.querySelectorAll('button.copy').forEach(function(b){b.addEventListener('click',function(){var t=b.previousElementSibling.textContent;(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){b.textContent='복사했어요'},function(){b.textContent='직접 선택해 복사하세요'});setTimeout(function(){b.textContent='복사'},1500)})})</script></body></html>")
    return "".join(parts)


def index_page(ep):
    depth = 1
    h = [head(f'{ep["title"]} — {ep["track_name"]} {ep["no"]}', depth, ep["scripts"]), topnav(ep, "index", depth), '<main class="wrap">']
    h.append(img_slot("cover_index", "편 표지 · 16비트 RPG 픽셀아트", "표지").replace('class="ph-img"', 'class="ph-img cover"'))
    h.append(f'<span class="tag {ep["tagclass"]}">{E(ep["judge"])}</span>')
    h.append(f'<h1>{E(ep["title"])}</h1><p class="kicker">{E(ep["sub"])}</p><p class="by">{AUTHOR}</p>')
    if ep.get("wip"):
        h.append('<p class="todo">이 편은 아직 만드는 중입니다. 지도와 실험은 먼저 볼 수 있지만, 단계 본문은 채우는 중입니다. 완성된 편은 분류편 0입니다.</p>')
    h.append('<div class="three"><h3>처음 오신 분께 — 세 줄 요약</h3><ol>' + "".join(f"<li>{E(x)}</li>" for x in ep["three"]) + "</ol></div>")
    if ep.get("goals_ep"):
        h.append('<div class="goals"><h3>이 편의 학습 목표 — 다 읽고 나면 할 수 있는 것</h3><ol>' + "".join(f'<li>{E(g)} <span class="small">({E(w)})</span></li>' for g, w in ep["goals_ep"]) + "</ol>"
                 + (f'<p class="small">{E(ep["reading"])}</p>' if ep.get("reading") else "") + "</div>")
    if ep.get("sources_ep"):
        h.append('<h2>이론적 배경과 적용 대상</h2><table><tr><th>구분</th><th>콘텐츠</th><th>이 편에서 다루는 내용</th></tr>' + "".join(f'<tr><td>{E(a)}</td><td><a href="{E(u)}" target="_blank" rel="noopener">{E(t)}</a></td><td>{E(c)}</td></tr>' for a, t, u, c in ep["sources_ep"]) + "</table>")
    if ep.get("premise"):
        h.append('<h2>이론 전제 0절</h2><div class="prem">' + "".join(f"<p>{x}</p>" for x in ep["premise"]) + "</div>")
    if ep.get("flow"):
        h.append('<h2>전체 흐름 — 1부부터 ' + str(len(ep["flow"])) + '부까지 이어지는 순서</h2><table><tr><th>부</th><th>질문</th><th>알게 된 것</th><th>그래서 다음 부에서</th></tr>' + "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td></tr>" for a, b, c, d in ep["flow"]) + "</table>")
    _n = len(ep["parts"])
    _g = []
    if not ep.get("pair_parts"):
        h.append(f'<h2>부 목록 — {_n}&#xBD80;</h2><div class="parts">' + "".join(f'<a href="p{k}.html"><b>{k}&#xBD80; · {E(p["title"])}</b><span>{E(p["sub"])}</span></a>' for k, p in enumerate(ep["parts"], 1)) + "</div>")
    for g in (range(1, ngroups(_n) + 1) if ep.get("pair_parts") else []):
        ks = [k for k in (2 * g - 1, 2 * g) if k <= _n]
        _g.append(f'<div class="pgroup"><h3>{g}&#xBD80;</h3><div class="parts">' + "".join(f'<a href="p{k}.html"><b>{plabel(k, _n)}부 · {E(ep["parts"][k-1]["title"])}</b><span>{E(ep["parts"][k-1]["sub"])}</span></a>' for k in ks) + "</div></div>")
    if ep.get("pair_parts"):
        h.append(f'<h2>부 목록 — 큰 부 {ngroups(_n)}개, 작은 부 {_n}개</h2><p class="small">두 작은 부가 한 큰 부를 이룹니다(예: 1.1부 · 1.2부 = 1&#xBD80;). 앞 작은 부에서 원리를 보고, 뒤 작은 부에서 이어서 씁니다.</p>' + "".join(_g))
    h.append('<h2>자료</h2><table><tr><th>자료</th><th>쓰는 곳</th></tr>' + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in ep["data_table"]) + "</table>")
    if ep.get("gallery_cats"):
        used = set(ep.get("moved") or {})        # 빈자리에 옮겨 쓴 그림도 갤러리에는 그대로 남긴다
        gl = [x for x in (ep.get("items") or []) if x["use"] in ("참고 갤러리", "갤러리 다시 그리기") and x["key"] not in (ep.get("hold") or {}) and x["key"] not in used]
        if gl:
            h.append('<h2 id="gallery">참고 갤러리 — 분류별로 모아 보기</h2><p class="small">부마다 흩어져 있던 참고 갤러리 그림을 분류별로 모았습니다. 같은 그림은 각 부 페이지에도 분류별로 실려 있습니다.'
                     + (f' {ep["gallery_note"]}' if ep.get("gallery_note") else "") + '</p>' + gal_grouped(gl))
    fixed = [x for x in (ep.get("items") or []) if x["use"] == "개념 일러스트" and x["part"] == 0]
    if fixed:
        h.append('<h2>연구실 사람들과 공간</h2>' + "".join(img_slot(x["key"], x["alt"], "고정 장면") for x in fixed))
    if not ep.get("no_code"):
        h.append('<h2>실습 노트북</h2><p>부마다 Colab 노트북이 있습니다: ' + " · ".join(f'<a href="https://colab.research.google.com/github/adminmrobo/{ep["repo"]}/blob/main/practice/{ep["slug"]}_p{k}.ipynb">{k}부</a>' for k in range(1, len(ep["parts"]) + 1)) + '</p>')
    h.append(f'<h2>짝 편</h2><p>{ep["pair_note"]}</p>')
    h.append(f'</main><footer><div class="wrap">{ep["footer"]}</div></footer></body></html>')
    return "".join(h)


def build(ep, root):
    import json
    IMG["root"], IMG["ep"] = root, ep["slug"]
    ij = os.path.join(root, "docs", "image_requests", ep["slug"], "items.json")
    if os.path.exists(ij):
        ep["items"] = json.load(open(ij, encoding="utf-8"))
        STY = {"watercolor": "수채화", "retro80": "80년대 TV 애니 셀화", "manga_bw": "흑백 만화 원고", "flat": "평면 일러스트", "gloss": "광택 디지털 일러스트",
               "rough": "거친 펜 스케치", "cg3d": "3D 애니메이션 렌더", "semi": "반실사 일러스트", "chibi_sticker": "꼬마 스티커", "photo_cos": "실사풍 사진"}
        WHO = {"haru": "하루", "sia": "시아", "moa": "모아", "doctor": "박사", "bot": "주판봇", "fly": "초파리"}
        for it in ep["items"]:
            if it["use"] == "갤러리 다시 그리기":
                it["alt"] = "연구실 그림 속 " + "·".join(WHO.get(c, c) for c in it.get("chars", [])) + "를 " + STY.get(it.get("style"), it.get("style", "")) + " 화풍으로 다시 그림"
        rp = os.path.join(root, "build", f"results_{ep['slug']}.py")
        if os.path.exists(rp):
            import importlib.util
            spec = importlib.util.spec_from_file_location("res", rp); res = importlib.util.module_from_spec(spec); spec.loader.exec_module(res)
            ep["result"] = res.RESULT; ep["hold"] = res.HOLD; ep["moved"] = getattr(res, "MOVED", {})
            for it in ep["items"]:
                if it["key"] in res.CAP:
                    it["alt"] = res.CAP[it["key"]]
        for it in ep["items"]:                      # 부를 새로 끼워 넣었을 때: 요청 때의 부 번호 → 지금 부 번호
            it["part"] = (ep.get("part_map") or {}).get(it["part"], it["part"])
    IMG["fill"] = {}
    if ep.get("fill_empty") and ep.get("items"):          # 그림을 요청하지 않은 본문·개념 일러스트 자리를 참고 갤러리 그림으로 채운다
        have = lambda k: os.path.exists(os.path.join(root, "assets", "img", ep["slug"], k + ".webp"))
        pool = [x for x in ep["items"] if x["use"] in ("참고 갤러리", "갤러리 다시 그리기") and have(x["key"]) and x["key"] not in (ep.get("hold") or {}) and x["key"] not in (ep.get("moved") or {})]
        PREF = ["실내 · 일상", "비교 · 설정 시트 · 여러 컷", "여럿이 함께", "인물 초상", "야외 · 풍경", "화풍 다시 그리기", "밤 · 어두운 장면", "액션 · 판타지"]
        for i, p in enumerate(ep["parts"], 1):
            slots = [f"s{i}_{k}" for k in range(1, len(p.get("steps") or []) + 1)] if not p.get("steps_rich") else []
            if not any(x["use"] == "개념 일러스트" and x["part"] == i for x in ep["items"]):
                slots += [f"il{i}_{k}" for k in range(1, len(p.get("illust") or []) + 1)]
            for k in slots:
                if have(k) or not pool:
                    continue
                pool.sort(key=lambda x: (x["part"] != i, PREF.index(gcat(x))))
                x = pool.pop(0); IMG["fill"][k] = (x["key"], x["alt"])
    out = os.path.join(root, ep["dir"])
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(relabel(index_page(ep), len(ep["parts"])) if ep.get("pair_parts") else index_page(ep))
    for i, p in enumerate(ep["parts"], 1):
        open(os.path.join(out, f"p{i}.html"), "w", encoding="utf-8").write(relabel(part_page(ep, i, p), len(ep["parts"])) if ep.get("pair_parts") else part_page(ep, i, p))
    return out
