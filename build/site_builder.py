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


def img_slot(key, what, kind="본문"):
    return f'<div class="ph-img" id="img-{E(key)}">그림 준비 중 · {E(kind)} <code>{E(key)}</code><br>{E(what)}</div>'


def part_page(ep, i, p):
    depth = 2
    parts = [head(f'{p["title"]} — {ep["track_name"]} {ep["no"]}', depth, ep["scripts"]), topnav(ep, i, depth), '<main class="wrap">']
    parts.append(f'<div class="cover">표지 준비 중 · 16비트 RPG 픽셀아트 <code>cover_p{i}</code></div>')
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
    parts.append('<h2 id="illust">개념 일러스트</h2>' + "".join(img_slot(f"il{i}_{k}", t, "개념 일러스트") for k, t in enumerate(p.get("illust", []), 1)))
    parts.append(f'<h2 id="practice">실습 코드</h2><p>노트북 <code>practice/{ep["slug"]}_p{i}.ipynb</code> · 스크립트 <code>practice/scripts/</code> — {E(p.get("code", "확인 뒤 채웁니다."))}</p>')
    parts.append('<h2 id="make">프롬프트로 직접 만들어 보기</h2><p class="todo">A(실제로 쓴 프롬프트) · B(원리 하나를 뺀 비교) · 실습 프롬프트는 그림 요청 뒤 채웁니다.</p>')
    parts.append('<h2 id="gallery">참고 갤러리</h2><p class="todo">참고 그림의 구도·포즈·화풍을 연구실 인물로 다시 그린 그림이 들어갑니다(1차 그림 뒤).</p>')
    nav = ['<div class="next">']
    nav.append(f'<a href="p{i-1}.html">← {i-1}부</a>' if i > 1 else '<a href="index.html">← 목차</a>')
    nav.append(f'<a href="p{i+1}.html">{i+1}부 →</a>' if i < len(ep["parts"]) else f'<a href="{E(ep["pair_link"])}">짝 편으로 →</a>')
    parts.append("".join(nav) + "</div></main>")
    parts.append(f'<footer><div class="wrap">{ep["footer"]}</div></footer>')
    parts.append(f'<script src="../../assets/js/{ep["scenes_js"]}"></script></body></html>')
    return "".join(parts)


def index_page(ep):
    depth = 2
    h = [head(f'{ep["title"]} — {ep["track_name"]} {ep["no"]}', depth, ep["scripts"]), topnav(ep, "index", depth), '<main class="wrap">']
    h.append('<div class="cover">편 표지 준비 중 · 16비트 RPG 픽셀아트 <code>cover_index</code></div>')
    h.append(f'<span class="tag {ep["tagclass"]}">{E(ep["judge"])}</span>')
    h.append(f'<h1>{E(ep["title"])}</h1><p class="kicker">{E(ep["sub"])}</p><p class="by">{AUTHOR}</p>')
    h.append('<div class="three"><h3>처음 오신 분께 — 세 줄 요약</h3><ol>' + "".join(f"<li>{E(x)}</li>" for x in ep["three"]) + "</ol></div>")
    h.append('<h2>이론 전제 0절</h2><div class="prem">' + "".join(f"<p>{x}</p>" for x in ep["premise"]) + "</div>")
    h.append('<h2>부 목록</h2><div class="parts">' + "".join(f'<a href="p{i}.html"><b>{i}부 · {E(p["title"])}</b><span>{E(p["sub"])}</span></a>' for i, p in enumerate(ep["parts"], 1)) + "</div>")
    h.append('<h2>자료</h2><table><tr><th>자료</th><th>쓰는 곳</th></tr>' + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in ep["data_table"]) + "</table>")
    h.append(f'<h2>짝 편</h2><p>{ep["pair_note"]}</p>')
    h.append(f'</main><footer><div class="wrap">{ep["footer"]}</div></footer></body></html>')
    return "".join(h)


def build(ep, root):
    out = os.path.join(root, ep["dir"])
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(index_page(ep))
    for i, p in enumerate(ep["parts"], 1):
        open(os.path.join(out, f"p{i}.html"), "w", encoding="utf-8").write(part_page(ep, i, p))
    return out
