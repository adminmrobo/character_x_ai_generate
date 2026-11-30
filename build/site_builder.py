"""캐릭터 × 인공지능 · 공통 부품 — 편 사이트 빌더 v1 (2026-12-01)
트랙 저장소의 build/content_XX.py(EP 딕셔너리)를 읽어 편 목차와 부 페이지를 만든다.
사용: python3 build/build.py  (트랙 저장소에서, 이 파일을 build/site_builder.py로 복사해 쓴다)"""
import html, os

E = html.escape
AUTHOR = '글 · 안상선 ((주)M-Robo 대표) · <a href="https://adminmrobo.github.io/who_am_i/who_am_i.html">저자 소개</a>'
WHO = {"doctor": "박사", "haru": "조수 하루", "sia": "시아", "moa": "모아", "jupanbot": "주판봇", "fruitfly": "초파리", "teacher": "작화 선생님"}


def head(title, depth, scripts):
    up = "../" * depth
    s = "".join(f'<script src="{up}{x}"></script>' for x in scripts)
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><link rel="stylesheet" href="{up}assets/site.css">{s}</head><body>"""


def topnav(ep, cur, depth):
    up = "../" * depth
    items = [f'<b>{E(ep["track_name"])} {ep["no"]}</b>', f'<a href="index.html" class="{"on" if cur == "index" else ""}">목차</a>']
    for i, p in enumerate(ep["parts"], 1):
        items.append(f'<a href="p{i}.html" class="{"on" if cur == i else ""}">{i}부</a>')
    items.append(f'<a href="{up}index.html">트랙 목차</a>')
    return '<nav class="top"><div class="wrap">' + "".join(items) + "</div></nav>"


def talk(lines):
    return '<div class="talk">' + "".join(f"<p><b>{E(WHO.get(w, w))}</b> {E(t)}</p>" for w, t in lines) + "</div>"


IMG = {"root": None, "ep": None}   # build()가 채운다: 그림이 들어오면 assets/img/<편>/<키>.webp를 보인다


def img_slot(key, what, kind="본문"):
    if IMG["root"] and os.path.exists(os.path.join(IMG["root"], "assets", "img", IMG["ep"], key + ".webp")):
        return f'<figure class="pic" id="img-{E(key)}"><img src="../../assets/img/{IMG["ep"]}/{E(key)}.webp" alt="{E(what)}" loading="lazy"><figcaption>{E(what)}</figcaption></figure>'
    return f'<div class="ph-img" id="img-{E(key)}">그림 준비 중 · {E(kind)} <code>{E(key)}</code><br>{E(what)}</div>'


def make_section(ep, i):
    items = ep.get("items") or []
    A = {x["key"]: x for x in items}
    Bs = [x for x in items if x["part"] == i and x.get("b_of")]
    if not Bs:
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


def part_page(ep, i, p):
    depth = 2
    parts = [head(f'{p["title"]} — {ep["track_name"]} {ep["no"]}', depth, ep["scripts"]), topnav(ep, i, depth), '<main class="wrap">']
    parts.append(img_slot(f"cover_p{i}", f"{i}부 표지 · 16비트 RPG 픽셀아트", "표지").replace('class="ph-img"', 'class="ph-img cover"'))
    parts.append(f'<span class="tag {ep["tagclass"]}">{E(ep["judge"])}</span><span class="tag">{i}부</span>')
    parts.append(f'<h1>{E(p["title"])}</h1><p class="kicker">{E(p["sub"])}</p><p class="by">{AUTHOR}</p>')
    parts.append('<div class="three"><h3>처음 오신 분께 — 세 줄 요약</h3><ol>' + "".join(f"<li>{E(x)}</li>" for x in p["three"]) + "</ol></div>")
    parts.append(f'<h2 id="task">오늘의 과제</h2>{talk(p["talk"])}')
    parts.append(f'<h2 id="map">지도로 먼저 보기</h2><p>{E(p["map_intro"])}</p>')
    parts.append(f'<div class="panel"><div class="ph"><b>3D 지도</b><small>{E(p["map_note"])}</small></div><div data-scene="{E(p["scene"])}"></div></div>')
    parts.append('<p class="say3"><b>무슨 일이 일어났나</b> — ' + " ".join(E(x) for x in p["say3"]) + "</p>")
    if p.get("engine"):
        en = p["engine"]
        parts.append(f'<h2 id="engine">엔진실 — {E(en["title"])}</h2><p>{E(en["intro"])}</p>')
        parts.append(f'<div class="panel"><div class="ph"><b>{E(ep["engine_name"])}</b><small>{E(en["note"])}</small></div><div data-scene="{E(en["scene"])}"></div></div>')
    for k, s in enumerate(p["steps"], 1):
        parts.append(f'<div class="step" id="s{k}"><h3>{i}-{k}. {E(s[0])}</h3><p class="sub">{E(s[1])}</p>')
        parts.append(img_slot(f"s{i}_{k}", s[2] if len(s) > 2 else "단계 그림"))
        parts.append('<p class="todo">본문(왜 이렇게 하나 · 수식 상자 · 대화 · 실험 · 풀이 · AI 결과 · 주의할 점 · 퀴즈)은 확인 뒤 채웁니다.</p></div>')
    ils = [x for x in (ep.get("items") or []) if x["use"] == "개념 일러스트" and x["part"] == i]
    if ils:
        parts.append('<h2 id="illust">개념 일러스트</h2>' + "".join(img_slot(x["key"], x["alt"], "개념 일러스트") for x in ils))
    else:
        parts.append('<h2 id="illust">개념 일러스트</h2>' + "".join(img_slot(f"il{i}_{k}", t, "개념 일러스트") for k, t in enumerate(p.get("illust", []), 1)))
    parts.append(f'<h2 id="practice">실습 코드</h2><p><a href="https://colab.research.google.com/github/adminmrobo/{ep["repo"]}/blob/main/practice/{ep["slug"]}_p{i}.ipynb">Colab에서 노트북 열기</a> · <a href="https://github.com/adminmrobo/{ep["repo"]}/blob/main/practice/{ep["slug"]}_p{i}.ipynb"><code>practice/{ep["slug"]}_p{i}.ipynb</code></a> · 도구 <code>practice/scripts/</code> — {E(p.get("code", ""))}</p>')
    parts.append('<h2 id="make">프롬프트로 직접 만들어 보기</h2>' + make_section(ep, i))
    gal = [x for x in (ep.get("items") or []) if x["use"] in ("참고 갤러리", "갤러리 다시 그리기") and x["part"] == i]
    gal = [x for x in gal if x["key"] not in (ep.get("hold") or {})]
    if gal:
        parts.append('<h2 id="gallery">참고 갤러리</h2><p>참고 그림의 구도·포즈·화풍만 가져와 연구실 인물로 다시 그린 그림과, 연구실 그림을 다른 화풍으로 다시 그린 그림입니다. 참고 그림 원본은 싣지 않습니다.</p><div class="gal">'
                     + "".join(img_slot(x["key"], x["alt"], x["use"]) for x in gal) + "</div>")
    else:
        parts.append('<h2 id="gallery">참고 갤러리</h2><p class="todo">참고 그림의 구도·포즈·화풍을 연구실 인물로 다시 그린 그림이 들어갑니다(1차 그림 뒤).</p>')
    nav = ['<div class="next">']
    nav.append(f'<a href="p{i-1}.html">← {i-1}부</a>' if i > 1 else '<a href="index.html">← 목차</a>')
    nav.append(f'<a href="p{i+1}.html">{i+1}부 →</a>' if i < len(ep["parts"]) else f'<a href="{E(ep["pair_link"])}">짝 편으로 →</a>')
    parts.append("".join(nav) + "</div></main>")
    parts.append(f'<footer><div class="wrap">{ep["footer"]}</div></footer>')
    parts.append(f'<script src="../../assets/js/{ep["scenes_js"]}"></script>')
    parts.append("<script>document.querySelectorAll('button.copy').forEach(function(b){b.addEventListener('click',function(){var t=b.previousElementSibling.textContent;(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){b.textContent='복사했어요'},function(){b.textContent='직접 선택해 복사하세요'});setTimeout(function(){b.textContent='복사'},1500)})})</script></body></html>")
    return "".join(parts)


def index_page(ep):
    depth = 2
    h = [head(f'{ep["title"]} — {ep["track_name"]} {ep["no"]}', depth, ep["scripts"]), topnav(ep, "index", depth), '<main class="wrap">']
    h.append(img_slot("cover_index", "편 표지 · 16비트 RPG 픽셀아트", "표지").replace('class="ph-img"', 'class="ph-img cover"'))
    h.append(f'<span class="tag {ep["tagclass"]}">{E(ep["judge"])}</span>')
    h.append(f'<h1>{E(ep["title"])}</h1><p class="kicker">{E(ep["sub"])}</p><p class="by">{AUTHOR}</p>')
    h.append('<div class="three"><h3>처음 오신 분께 — 세 줄 요약</h3><ol>' + "".join(f"<li>{E(x)}</li>" for x in ep["three"]) + "</ol></div>")
    h.append('<h2>이론 전제 0절</h2><div class="prem">' + "".join(f"<p>{x}</p>" for x in ep["premise"]) + "</div>")
    h.append('<h2>부 목록</h2><div class="parts">' + "".join(f'<a href="p{i}.html"><b>{i}부 · {E(p["title"])}</b><span>{E(p["sub"])}</span></a>' for i, p in enumerate(ep["parts"], 1)) + "</div>")
    h.append('<h2>자료</h2><table><tr><th>자료</th><th>쓰는 곳</th></tr>' + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in ep["data_table"]) + "</table>")
    fixed = [x for x in (ep.get("items") or []) if x["use"] == "개념 일러스트" and x["part"] == 0]
    if fixed:
        h.append('<h2>고정 장면 — 편마다 같은 구도로</h2>' + "".join(img_slot(x["key"], x["alt"], "고정 장면") for x in fixed))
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
            ep["result"] = res.RESULT; ep["hold"] = res.HOLD
            for it in ep["items"]:
                if it["key"] in res.CAP:
                    it["alt"] = res.CAP[it["key"]]
    out = os.path.join(root, ep["dir"])
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(index_page(ep))
    for i, p in enumerate(ep["parts"], 1):
        open(os.path.join(out, f"p{i}.html"), "w", encoding="utf-8").write(part_page(ep, i, p))
    return out
