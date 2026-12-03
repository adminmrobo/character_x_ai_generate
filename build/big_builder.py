"""생성편 큰 부 빌더 (2026-12-03)
작은 부 6~8개를 큰 부 2~3개로 합쳐 한 페이지에 싣는다.
한 큰 부의 순서: 세 줄 요약 · 학습 목표 → 오늘의 과제 → 프롬프트 한 줄의 여행(지금 여기) → 낱말
→ 원리(작은 부였던 절마다: 대화 · 실험 지도 · 단계 본문) + 수식 상자 → 실제 도구 안에서 → 실제로 겪은 일
→ 해 보기(A·B 결과, 프롬프트는 접음 · 노트북) → 확인 퀴즈 → 학습 목표 점검 → 다음으로 → 지식 색인.
옛 주소 p1.html~p8.html은 새 큰 부의 해당 절로 넘겨 준다."""
import os, re, json
import site_builder as SB
from site_builder import E, talk, quiz_html, img_slot, IMG, AUTHOR

CIRC = "①②③④⑤⑥⑦⑧"

# 프롬프트 한 줄의 여행 — 그림을 만들 때(위 줄)와 도구가 배울 때(아래 줄)
JOURNEY = [
    ("make", "w", "문장 다시 쓰기", "생성 0", "규칙·틀로 요청을 정리"),
    ("make", "t", "글을 숫자로", "생성 2 · 1&#xBD80;", "토큰 → 텍스트 인코더"),
    ("make", "n", "노이즈에서 걷어 내기", "생성 2 · 2&#xBD80;", "잠재 공간에서 여러 걸음"),
    ("make", "d", "숫자를 그림으로", "생성 1", "디코더가 되살림"),
    ("make", "c", "검사하고 다시 그리기", "생성 4", "에이전트 고리"),
    ("learn", "z", "그림을 줄이는 법", "생성 1", "오토인코더 · 잠재 공간"),
    ("learn", "p", "글과 그림 짝짓기", "생성 2 · 1&#xBD80;", "대조 학습"),
    ("learn", "r", "사람 선호로 다듬기", "생성 3", "보상 · 벌점"),
    ("learn", "f", "다음 학습 자료", "생성 5", "자기 그림이 섞이면"),
]


JT = dict(make='그림을 만들 때 — "하루, 분홍 머리, 번 두 개, 연구실에서 웃는다"', learn="도구가 배울 때 — 수많은 그림과 설명으로 미리",
          mid="↑ 배운 결과(엔진·인코더·점수 모델)를 만들 때 꺼내 쓴다", name="프롬프트 한 줄의 여행",
          note="진한 상자가 이 부에서 다루는 곳입니다. 위 줄은 그림 한 장을 만들 때마다 일어나는 일, 아래 줄은 도구를 만들 때 미리 배워 두는 일입니다. 큰 도구마다 실제 짜임은 다르고, 일부는 공개되지 않았습니다. 이 그림은 공개 논문에 나온 널리 쓰이는 짜임을 기준으로 합니다.")


# 근거 표시 (2026-12-03 이론 보강) — 문장이 어디에 기대는지 밝힌다
EVK = [("paper", "논문", "공개 연구에 근거합니다. 출처는 바닥글과 서지 꾸러미에 있습니다."),
       ("repro", "재현", "이 페이지의 작은 엔진으로 저자가 실제로 돌려 얻은 결과입니다."),
       ("meas", "측정", "실제 생성 도구가 만든 그림 여러 장을 같은 방법으로 재어 센 값입니다(표본 수 n을 함께 적습니다). 재는 방법과 자료는 docs/scorecard에 있습니다."),
       ("obs", "관찰 1회", "실제 생성 도구로 한 번 만들어 눈으로 본 결과입니다. 다시 만들면 달라질 수 있습니다."),
       ("ex", "예시값", "계산 방법을 보이려고 고른 숫자이거나, 모의 실험에서 정해 둔 값입니다."),
       ("meta", "비유", "이해를 돕는 빗댐입니다. 실제 기법과 같은 것이 아닙니다.")]
EVD = {k: (a, b) for k, a, b in EVK}


def ev(*kinds, n=None):
    """근거 표시 꼬리표. kinds: paper · repro · meas · obs · ex · meta"""
    out = []
    for k in kinds:
        a, b = EVD[k]
        if k == "meas" and n:
            a = f"측정 n={n}"
        out.append(f'<span class="ev ev-{k}" title="{E(b)}">〔{a}〕</span>')
    return "".join(out)


def ev_legend():
    return ('<details class="evlegend"><summary>근거 표시 읽는 법 ' + "".join(f'<span class="ev ev-{k}">〔{a}〕</span>' for k, a, _ in EVK) + "</summary><dl>"
            + "".join(f'<dt><span class="ev ev-{k}">〔{a}〕</span></dt><dd>{E(b)}</dd>' for k, a, b in EVK)
            + "<dd class=\"small\">절과 상자마다 이 표시를 붙여, 어떤 문장이 논문에 기대고 어떤 숫자가 직접 돌린 결과인지 가려 볼 수 있게 했습니다.</dd></dl></details>")


def journey_svg(active):
    """active: 강조할 단계 글자들(예: 'tn')"""
    W, bw, bh, gap = 960, 172, 70, 15
    out = [f'<svg viewBox="0 0 {W} 270" class="journey" role="img" aria-label="프롬프트 한 줄이 그림이 되기까지: 만들 때와 배울 때">']
    out.append('<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="#8a8fa3"/></marker></defs>')
    out.append(f'<text x="8" y="22" class="jt">{E(JT["make"])}</text>')
    out.append(f'<text x="8" y="160" class="jt">{E(JT["learn"])}</text>')
    rows = {"make": [j for j in JOURNEY if j[0] == "make"], "learn": [j for j in JOURNEY if j[0] == "learn"]}
    for r, (row, y) in enumerate((("make", 34), ("learn", 172))):
        xs = rows[row]
        x0 = (W - (len(xs) * bw + (len(xs) - 1) * gap)) / 2
        for k, (_, key, t, ep, d) in enumerate(xs):
            x = x0 + k * (bw + gap)
            on = key in active
            out.append(f'<rect x="{x:.0f}" y="{y}" width="{bw}" height="{bh}" rx="10" class="{"jon" if on else "joff"}"/>')
            out.append(f'<text x="{x + bw / 2:.0f}" y="{y + 25}" text-anchor="middle" class="jb{" on" if on else ""}">{E(t)}</text>')
            out.append(f'<text x="{x + bw / 2:.0f}" y="{y + 44}" text-anchor="middle" class="js">{E(d)}</text>')
            out.append(f'<text x="{x + bw / 2:.0f}" y="{y + 61}" text-anchor="middle" class="je">{ep}</text>')
            if k:
                out.append(f'<line x1="{x - gap + 1:.0f}" y1="{y + bh / 2}" x2="{x - 2:.0f}" y2="{y + bh / 2}" stroke="#8a8fa3" stroke-width="2" marker-end="url(#ar)"/>')
    out.append(f'<text x="480" y="136" text-anchor="middle" class="js">{E(JT["mid"])}</text>')
    out.append("</svg>")
    return "".join(out)


def labmap(ep, BIG):
    """옛 부 번호 → 큰 부 번호"""
    return {k: (g, CIRC[j]) for g, b in enumerate(BIG, 1) for j, k in enumerate(b["olds"])}


_PAIR = re.compile(r"(?<![\d.\w])(\d{1,2})([·~,–-])(\d{1,2})부(?![터분족])")
_ONE = re.compile(r"(?<![\d.\w])(\d{1,2})부(?![터분족])")


TRACK = "생성"   # 이 저장소의 트랙 이름(다른 편을 가리키는 'N부'를 이 트랙 지도로 바꿀 때)
ALL = {}   # 생성편 번호 → labmap (다른 편을 가리키는 'N부'용, build.py가 채운다)
_XREF = re.compile(r"(생성|분류)(편)? ?(\d)(의|편)? ?(\d{1,2})부(?![터분족])")


def relabel(t, mp):
    """옛 본문의 'N부'를 '큰 부 ①' 꼴로 바꾼다. mp: 옛 번호 → (큰 부, 절 기호)"""
    def xref(m):
        tr, no, k = m.group(1), int(m.group(3)), int(m.group(5))
        head = m.group(1) + (m.group(2) or "") + " " + m.group(3) + (m.group(4) or "") + " "
        if tr == TRACK and no in ALL and k in ALL[no]:
            g, c = ALL[no][k]
            return f"{head}{g}&#xBD80; {c}"
        return f"{head}{k}&#xBD80;"                 # 분류편 등은 그대로 두되 다시 바뀌지 않게
    t = _XREF.sub(xref, t)
    def lab(k):
        g, c = mp[k]
        return f"{g}&#xBD80; {c}"
    def two(m):
        a, b = int(m.group(1)), int(m.group(3))
        if a in mp and b in mp:
            if mp[a][0] == mp[b][0]:
                return f"{mp[a][0]}&#xBD80; {mp[a][1]}{m.group(2)}{mp[b][1]}"
            return lab(a) + m.group(2) + lab(b)
        return m.group(0)
    t = _PAIR.sub(two, t)
    return _ONE.sub(lambda m: lab(int(m.group(1))) if int(m.group(1)) in mp else m.group(0), t)


def nav(ep, BIG, cur, bar=True):
    up = "../"
    it = [f'<b>{E(ep["track_name"])} {ep["no"]}</b>', f'<a href="index.html" class="{"on" if cur == "index" else ""}">목차</a>']
    for g, b in enumerate(BIG, 1):
        it.append(f'<a href="part{g}.html" class="{"on" if cur == g else ""}">{g}&#xBD80; {E(b["short"])}</a>')
    it.append(f'<a href="{up}index.html">트랙 목차</a>')
    return '<nav class="top"><div class="wrap">' + "".join(it) + "</div></nav>" + (SB.epbar(ep) if bar else "")


def math_box(m):
    return ('<div class="box math"><h4>수식 상자 — ' + E(m["title"]) + ' ' + ev(*(m.get("ev") or ("paper", "ex"))) + '</h4>' + talk([("haru", m["q"], "e09")]) +
            f'<p><b>말로 하면</b> — {E(m["words"])}</p><p><b>숫자로 한 번 해 보기</b> <small>(상자 속 숫자는 계산을 보이려는 설명용 숫자입니다)</small></p><ol class="nums">' + "".join(f"<li>{E(x)}</li>" for x in m["nums"]) + "</ol>"
            f'<p class="formula">{E(m["formula"])}</p>'
            f'<details class="fold"><summary>식 조각 풀이 · 학교 수학으로 보면</summary><p>{E(m["school"])}</p><table class="parts-t"><tr><th>식 조각</th><th>뜻</th></tr>'
            + "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td></tr>" for a, b in m["parts"]) + "</table></details>"
            + talk([("haru", m["aside"], "e10")]) + "</div>")


def old_section(ep, i, p, n):
    """작은 부였던 내용을 큰 부 안의 절 하나로"""
    al = {x["key"]: x["alt"] for x in (ep.get("items") or [])}
    h = [f'<section class="osec" id="sec{i}"><h2>{CIRC[n - 1]} {E(p["title"])}</h2><p class="kicker">{E(p["sub"])}</p>']
    h.append(talk(p["talk"]))
    h.append(f'<p>{E(p["map_intro"])}</p><div class="panel"><div class="ph"><b>{E(p.get("map_title", "실험 지도"))}</b><small>{E(p["map_note"])}</small></div><div data-scene="{E(p["scene"])}"></div></div>')
    h.append('<p class="say3"><b>무슨 일이 일어났나</b> ' + ev(*(p.get("ev") or ("repro",))) + ' — ' + " ".join(E(x) for x in p["say3"]) + "</p>")
    for k, s in enumerate(p["steps"], 1):
        h.append(f'<div class="step" id="s{i}_{k}"><h3>{CIRC[n - 1]}-{k}. {E(s[0])}</h3><p class="sub">{E(s[1])}</p>')
        bd = (p.get("body") or {}).get(k)
        if bd:
            h.append(f'<p class="easy"><b>쉽게 말하면</b> {E(bd[0])}</p>' + "".join(f"<p>{x}</p>" for x in bd[1])
                     + (f'<details class="deeper"><summary>더 깊이</summary>' + "".join(f"<p>{x}</p>" for x in bd[2]) + "</details>" if len(bd) > 2 and bd[2] else ""))
        key = f"s{i}_{k}"
        if os.path.exists(os.path.join(IMG["root"], "assets", "img", IMG["ep"], key + ".webp")) or IMG.get("fill", {}).get(key):
            h.append(img_slot(key, al.get(key) or s[0]))
        h.append("</div>")
    return "".join(h) + "</section>"


def lived_box(ep, L):
    items = {x["key"]: x for x in (ep.get("items") or [])}
    h = [f'<div class="box lived"><h4>실제로 겪은 일 — {E(L["title"])} {ev(*(L.get("ev") or ("obs",)), n=L.get("n"))}</h4>']
    if L.get("b"):
        b = items[L["b"]]; a = items[b["b_of"]]
        h.append('<div class="grid2">' + img_slot(a["key"], "A · " + a["alt"], "A 결과") + img_slot(b["key"], "B · " + b["alt"], "B 결과") + "</div>")
    h.append(f'<p><b>예상</b> — {E(L["expect"])}</p><p><b>실제 결과</b> — {E(L["result"])}</p><p><b>왜 그랬나(원리)</b> — {E(L["why"])}</p>')
    if L.get("measure"):
        n, t = L["measure"]
        h.append(f'<div class="measure"><p><b>숫자로 재 보면</b> {ev("meas", n=n)} — {E(t)}</p></div>')
    h.append("</div>")
    return "".join(h)


def make_compact(ep, olds):
    items = ep.get("items") or []
    A = {x["key"]: x for x in items}
    h = []
    for i in olds:
        for b in [x for x in items if x["part"] == i and x.get("b_of")]:
            a = A[b["b_of"]]
            r = (ep.get("result") or {}).get(b["key"])
            h.append(f'<div class="mk"><h3>{E(a["alt"])} → {E(b["alt"])}</h3><div class="grid2">{img_slot(a["key"], "A · " + a["alt"], "A 결과")}{img_slot(b["key"], "B · " + b["alt"], "B 결과")}</div>'
                     f'<p><b>확인할 것</b> — {E(b.get("check", ""))}</p>' + (f'<p class="result"><b>실제 결과</b> {ev("obs")} — {E(r)}</p>' if r else "")
                     + f'<details class="fold"><summary>프롬프트 원문 보기(A · B)</summary><p class="att">첨부할 기준 그림: {E(", ".join(a.get("attach") or []) or "없음")} <small>(<code>assets/refs/</code>)</small></p>'
                     f'<b>A 프롬프트</b><pre class="prompt">{E(a["prompt"])}</pre><button type="button" class="copy">복사</button>'
                     f'<b>B 문장</b> <small>같은 대화에 이어서</small><pre class="prompt">{E(b["prompt"])}</pre><button type="button" class="copy">복사</button></details></div>')
    return "".join(h)


def big_page(ep, g, B, BIG):
    n = len(BIG)
    MP = labmap(ep, BIG)
    h = [SB.head(f'{B["title"]} — {ep["track_name"]} {ep["no"]}', 1, ep["scripts"]), nav(ep, BIG, g), '<main class="wrap">']
    cov = f'cover_p{B["olds"][0]}'
    h.append(img_slot(cov, f"{g}부 표지 · 16비트 RPG 픽셀아트", "표지").replace('class="ph-img"', 'class="ph-img cover"'))
    h.append(f'<span class="tag {ep["tagclass"]}">{E(ep["judge"])}</span><span class="tag">{g}부 / {n}부</span>')
    h.append(f'<h1>{E(B["title"])}</h1><p class="kicker">{E(B["sub"])}</p><p class="by">{AUTHOR}</p>')
    h.append('<div class="three"><h3>처음 오신 분께 — 세 줄 요약</h3><ol>' + "".join(f"<li>{E(x)}</li>" for x in B["three"]) + "</ol></div>")
    h.append('<div class="goals"><h3>학습 목표 — 이 부를 마치면 할 수 있는 것</h3><ol>' + "".join(f'<li>{E(a)} <a href="#{c}" class="small">확인: {E(d)}</a></li>' for a, c, d in B["goals"]) + "</ol></div>")
    secs = [(i, ep["parts"][i - 1]) for i in B["olds"]]
    h.append('<nav class="toc"><b>이 부의 차례</b> ' + " · ".join(f'<a href="#sec{i}">{CIRC[k]} {E(p["title"])}</a>' for k, (i, p) in enumerate(secs))
             + f' · <a href="#journey">{E(JT["name"])}</a> · <a href="#tool">실제 도구 안에서</a> · <a href="#lived">실제로 겪은 일</a> · <a href="#make">해 보기</a> · <a href="#quiz">퀴즈</a></nav>')
    h.append(ev_legend())
    h.append(f'<h2 id="task">오늘의 과제</h2>{talk(B["talk"])}')
    h.append(f'<h2 id="journey">{E(JT["name"])} — 이 부는 어디인가</h2><p>{E(B["journey_note"])}</p><div class="jwrap">{journey_svg(B["journey"])}</div>'
             f'<p class="small">{E(JT["note"])}</p>')
    words, seen = [], set()
    for w in B.get("words", []) + [(a, relabel(b, MP)) for i, p in secs for a, b in (p.get("points") or [])]:
        if w[0] not in seen:
            seen.add(w[0]); words.append(w)
    h.append('<h2 id="words">이 부에서 만날 낱말</h2><dl class="pts">' + "".join(f"<dt>{E(a)}</dt><dd>{E(b)}</dd>" for a, b in words) + "</dl>")
    maths = {}
    for m in B.get("maths", []):
        maths.setdefault(m["after"], []).append(m)
    for k, (i, p) in enumerate(secs, 1):
        h.append(relabel(old_section(ep, i, p, k), MP))
        for m in maths.get(i, []):
            h.append(math_box(m))
    T = B["tool"]
    h.append(f'<h2 id="tool">실제 도구 안에서 — {E(T["title"])}</h2><p class="small">{ev(*(T.get("ev") or ("paper",)))} 공개 논문에 나온 널리 쓰이는 짜임을 기준으로 씁니다. 내부를 공개하지 않은 도구(GPT 이미지 등)에 대해서는 알 수 없다고 적습니다.</p>' + "".join(f"<p>{x}</p>" for x in T["paras"]))
    if T.get("table"):
        h.append('<table><tr>' + "".join(f"<th>{E(c)}</th>" for c in T["table"][0]) + "</tr>" + "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in r) + "</tr>" for r in T["table"][1:]) + "</table>")
    if T.get("caution"):
        h.append(f'<div class="box caution"><h4>주의할 점</h4><p>{E(T["caution"])}</p></div>')
    h.append('<h2 id="lived">실제로 겪은 일 — 이 시리즈를 만들며 본 것</h2><p class="small">이 시리즈의 그림은 모두 실제 생성 도구로 만들었습니다(2026년 12월, GPT 이미지 API · Genspark). 원리에서 예상한 것과 실제 결과를 나란히 적습니다. 결과는 매번 다를 수 있으니 직접 확인해 보세요. 그래서 이 상자들은 〔관찰 1회〕입니다. 그림 여러 장을 같은 방법으로 잰 결과는 〔측정 n=〕로 따로 표시합니다.</p>'
             + "".join(lived_box(ep, L) for L in B["lived"]))
    h.append('<h2 id="make">해 보기 — 원리 하나만 바꿔 그려 보기</h2><p>기준 그림을 첨부하고 A 프롬프트로 그린 뒤, 같은 대화에 B 문장을 이어 넣어 원리 하나만 바꿨을 때의 결과입니다. 프롬프트 원문은 펼쳐 볼 수 있습니다. 같은 대화에서 차이가 약하면 새 대화에서 처음부터 만들어 보세요.</p>'
             + make_compact(ep, B["olds"]))
    h.append('<p>실습 노트북: ' + " · ".join(f'<a href="https://colab.research.google.com/github/adminmrobo/{ep["repo"]}/blob/main/practice/{ep["slug"]}_p{i}.ipynb">{CIRC[k]} {E(p["title"])}</a> <small>({E(p.get("code", ""))})</small>' for k, (i, p) in enumerate(secs)) + "</p>")
    qs = B.get("quiz", []) + [p["quiz"] for i, p in secs if p.get("quiz")]
    h.append('<h2 id="quiz">확인 퀴즈</h2>' + "".join((quiz_html(q, f"q{g}_{k}") if k <= len(B.get("quiz", [])) else relabel(quiz_html(q, f"q{g}_{k}"), MP)) for k, q in enumerate(qs, 1)))
    h.append(f'<p class="small">이 편의 참고 갤러리(참고 그림의 구도·화풍을 연구실 인물로 다시 그린 그림)는 <a href="index.html#gallery">편 목차의 참고 갤러리</a>에 분류별로 모아 두었습니다.</p>')
    nx = B.get("next")
    end = dict(goals=B["goals"], next=nx, kg=B.get("kg") or [("Concept", a, b) for a, b in words], bib=B.get("bib", []), title=B["title"])
    h.append(SB.end_sections(ep, g, end))
    h.append(SB.PAGE_JS)
    h.append("<script>document.querySelectorAll('button.copy').forEach(function(b){b.addEventListener('click',function(){var p=b.previousElementSibling;navigator.clipboard&&navigator.clipboard.writeText(p.textContent);b.textContent='복사됨';setTimeout(function(){b.textContent='복사'},1200)})})</script>")
    h.append(f'<script src="../assets/js/{ep["scenes_js"]}"></script>')
    h.append(f'</main><footer><div class="wrap">{ep["footer"]}</div></footer></body></html>')
    return "".join(h)


def index_big(ep, BIG, EPX):
    old = relabel(SB.index_page(ep), labmap(ep, BIG))
    nv = nav(ep, BIG, "index", bar=False)
    old = re.sub(r'<nav class="top">.*?</nav>', nv, old, count=1, flags=re.S)
    cards = []
    for g, b in enumerate(BIG, 1):
        subs = " · ".join(f'<a href="part{g}.html#sec{i}">{CIRC[k]} {E(ep["parts"][i - 1]["title"])}</a>' for k, i in enumerate(b["olds"]))
        cards.append(f'<div class="pgroup"><h3><a href="part{g}.html">{g}&#xBD80; · {E(b["title"])}</a></h3><p>{E(b["sub"])}</p><p class="small">{subs}</p></div>')
    blk = (f'<h2>부 목록 — {len(BIG)}&#xBD80;</h2><p class="small">원리 → 실제 도구 안에서 → 실제로 겪은 일 → 해 보기 순서로 한 부에 모았습니다. 옛 주소(p1~p{len(ep["parts"])})는 새 부의 해당 절로 이어집니다.</p>' + "".join(cards))
    old = re.sub(r"<h2>부 목록.*?(?=<h2>자료</h2>)", lambda m: blk, old, count=1, flags=re.S)
    if EPX.get("why"):
        w = EPX["why"]
        blk2 = (f'<h2 id="real">이 편을 다 읽으면 — 실제 그림 도구의 어디를 알게 되나</h2><p>{E(w["lead"])}</p><div class="jwrap">{journey_svg(w["journey"])}</div>'
                '<table><tr><th>이 편에서 직접 만든 것</th><th>실제 그림 도구에서 같은 일을 하는 곳</th></tr>' + "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td></tr>" for a, b in w["map"]) + "</table>")
        old = old.replace("<h2>부 목록", blk2 + "<h2>부 목록", 1)
    old = re.sub(r'<h2>실습 노트북</h2><p>.*?</p>', lambda m: '<h2>실습 노트북</h2><p>' + " · ".join(
        f'<a href="https://colab.research.google.com/github/adminmrobo/{ep["repo"]}/blob/main/practice/{ep["slug"]}_p{i}.ipynb">{labmap(ep, BIG)[i][0]}&#xBD80; {labmap(ep, BIG)[i][1]}</a>' for i in range(1, len(ep["parts"]) + 1)) + "</p>", old, count=1, flags=re.S)
    old = old.replace("같은 그림은 각 부 페이지에도 분류별로 실려 있습니다.", "참고 그림의 구도·포즈·화풍만 가져와 연구실 인물로 다시 그린 그림입니다.")
    return old


def redirect(target):
    return (f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={target}"><link rel="canonical" href="{target}">'
            f'<title>옮겨진 페이지</title></head><body><p>이 부는 새 구성으로 합쳐졌습니다. <a href="{target}">새 페이지로 가기</a></p></body></html>')


def build_big(ep, root, BIG, EPX):
    d = os.path.join(root, ep["dir"])
    for g, B in enumerate(BIG, 1):
        if g < len(BIG) and not B.get("next"):
            nb = BIG[g]
            B["next"] = dict(talk=B.get("next_talk") or [("doctor", f"다음은 {g + 1}부 「{nb['title']}」입니다.", "e08")], link=f"part{g + 1}.html", label=f"{g + 1}부 · {nb['title']} →")
        elif g == len(BIG) and not B.get("next"):
            B["next"] = dict(talk=B.get("next_talk") or [("doctor", "이 편은 여기까지입니다. 다음 편으로 넘어가 봅시다.", "e08")], link=EPX["next_link"], label=EPX["next_label"])
        open(os.path.join(d, f"part{g}.html"), "w", encoding="utf-8").write(big_page(ep, g, B, BIG))
    mp = labmap(ep, BIG)
    for i in range(1, len(ep["parts"]) + 1):
        open(os.path.join(d, f"p{i}.html"), "w", encoding="utf-8").write(redirect(f"part{mp[i][0]}.html#sec{i}"))
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(index_big(ep, BIG, EPX))
