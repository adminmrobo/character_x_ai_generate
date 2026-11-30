# -*- coding: utf-8 -*-
"""생성편 1 실습 노트북 7개 만들기: python3 build/make_notebooks.py → practice/g1_p1..p7.ipynb
노트북은 practice/scripts/face_engine.py를 불러 쓰므로 페이지와 같은 숫자가 나온다."""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://github.com/adminmrobo/character_x_ai_generate"
RULE = ("Rules: all humans are adults in their twenties with adult proportions; camera at eye level; modest, fully covered outfits; no school uniforms; "
        "no existing anime or game characters, logos or text inside the image.")


def nb(cells):
    out = []
    for n, (kind, src) in enumerate(cells):
        c = {"id": f"c{n:02d}", "cell_type": "markdown" if kind == "md" else "code", "metadata": {}, "source": src.strip("\n").splitlines(True)}
        if kind != "md":
            c.update(execution_count=None, outputs=[])
        out.append(c)
    return {"cells": out, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                       "language_info": {"name": "python"}, "colab": {"provenance": []}}, "nbformat": 4, "nbformat_minor": 5}


SETUP = ("code", f'''
# 0. 준비 — 저장소를 내려받고 얼굴 550장으로 엔진을 만듭니다(1분 안쪽, CPU로 충분).
import os, sys, subprocess
if not os.path.exists("cxg"):
    subprocess.run(["git", "clone", "-q", "--depth", "1", "{REPO}.git", "cxg"], check=True)
sys.path.insert(0, "cxg/practice/scripts")
import numpy as np, matplotlib.pyplot as plt
try:
    import koreanize_matplotlib            # 그래프의 한글 글꼴
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "koreanize-matplotlib"]); import koreanize_matplotlib
import face_engine as fe
X, names, lab = fe.load_faces("cxg")
mean, comp, ev = fe.fit(X)
Z = np.round(fe.encode(X, mean, comp), 3)      # 페이지와 같게 소수 셋째 자리까지
print("얼굴", len(X), "장 · 한 장 = 숫자", X.shape[1], "개 · 엔진 축", comp.shape[0], "개")
print("누적 설명(1·3·8·16·32축):", [round(float(np.cumsum(ev)[k-1]), 3) for k in (1, 3, 8, 16, 32)])
def show(imgs, caps, size=96):
    fig, ax = plt.subplots(1, len(imgs), figsize=(1.6 * len(imgs), 1.9))
    ax = np.atleast_1d(ax)
    for a, im, c in zip(ax, imgs, caps):
        a.imshow(fe.to_image(im)); a.set_title(c, fontsize=8); a.axis("off")
    plt.show()
''')
MAP3 = ("code", '''
# 3D 지도 — 앞 세 축에 얼굴 550장을 놓습니다(점 색 = 인물 이름표, 엔진은 이름표를 보지 않았습니다).
import plotly.express as px
col = {"haru": "#e86fa0", "sia": "#2b2f3a", "moa": "#c9a77a", "doctor": "#0f8f84"}
fig = px.scatter_3d(x=Z[:, 0], y=Z[:, 1], z=Z[:, 2], color=lab, color_discrete_map=col, opacity=0.7, height=520,
                    labels={"x": "엔진 축 1", "y": "엔진 축 2", "z": "엔진 축 3"}, hover_name=names)
fig.update_traces(marker_size=3); fig.show()
''')

PARTS = {
 1: ("무리마다 평균 얼굴", [
   ("md", "## 1. 이름표 없이 무리 짓기\n페이지 1부와 같은 k-평균(같은 난수)입니다. 축 수를 바꾸면 **제 인물끼리 모인 얼굴 수**가 페이지와 똑같이 나옵니다."),
   ("code", '''
for d in (3, 8, 16, 32):
    a, it = fe.kmeans(Z, d, 4)
    print(f"축 {d:2d}개 → 제 인물끼리 모인 얼굴 {fe.hits(a, lab, 4)}/{len(Z)} · 반복 {it}번")
'''),
   ("md", "## 2. 무리마다 평균 얼굴을 엔진이 그린다\n원래 그림이 아니라, 무리에 든 얼굴들의 숫자를 평균 내어 **되살린** 얼굴입니다."),
   ("code", '''
D = 3   # 바꿔 보세요: 3, 8, 16, 32
a, _ = fe.kmeans(Z, D, 4)
imgs, caps = [], []
for q in range(4):
    idx = [i for i, x in enumerate(a) if x == q]
    imgs.append(fe.decode(Z[idx].mean(0), mean, comp)); caps.append(f"무리 {q+1} · {len(idx)}장")
show(imgs, caps)
'''), MAP3,
   ("md", "## 3. 결과를 프롬프트로 옮기기\n평균 얼굴을 기준 그림으로 저장하고, 무리의 구성을 문장으로 옮깁니다."),
   ("code", f'''
best = max(range(4), key=lambda q: sum(1 for x in a if x == q))
fe.to_image(imgs[best], 256).save("g1_mean_face.png")
idx = [i for i, x in enumerate(a) if x == best]
top = max(set(lab[i] for i in idx), key=lambda w: sum(1 for i in idx if lab[i] == w))
name = {{"haru": "Haru", "sia": "Sia", "moa": "Moa", "doctor": "the Professor"}}[top]
print(f"""Illustration, square 1:1. Attach g1_mean_face.png and the reference sheet of {{name}}.
The attached blurry face is the AVERAGE of {{len(idx)}} drawings of our lab members. Paint one clean, sharp portrait of {{name}} that keeps
this average face's head angle, hair silhouette and color balance, as a calm reference-sheet front view on a white background.
{RULE}""")
''')]),
 2: ("줄였다 되살리기", [
   ("md", "## 1. 얼굴 한 장을 숫자 k개로 줄였다 되살리기"),
   ("code", '''
I = 0   # 얼굴 번호(0~549)를 바꿔 보세요
ks = fe.ERR_K[1:]
show([X[I]] + [fe.decode(Z[I], mean, comp, k) for k in ks], ["원래"] + [f"숫자 {k}개" for k in ks])
err = fe.recon_error(X[I:I+1], Z[I:I+1], mean, comp)[0]
print("원래 그림과의 평균 차이:", {k: round(float(e), 4) for k, e in zip(fe.ERR_K, err)})
'''),
   ("md", "## 2. 550장 전체의 평균 차이 — 병목 크기 고르기"),
   ("code", '''
E = fe.recon_error(X, Z, mean, comp)
plt.plot(fe.ERR_K, E.mean(0), "o-"); plt.xlabel("쓰는 숫자 k"); plt.ylabel("평균 차이(0~1)"); plt.title("숫자를 늘릴수록 원래 얼굴로"); plt.show()
print({k: round(float(e), 4) for k, e in zip(fe.ERR_K, E.mean(0))})
'''),
   ("md", "## 3. 결과를 프롬프트로 옮기기\n숫자 8개로 되살린 흐린 얼굴을 '스케치'로 주고, 큰 도구에 또렷하게 마무리하게 합니다."),
   ("code", f'''
fe.to_image(fe.decode(Z[I], mean, comp, 8), 256).save("g1_recon8.png")
print("""Illustration, square 1:1. Attach g1_recon8.png.
The attached image is a blurry face restored from only 8 numbers. Treat it as a rough sketch: keep the head position, hair silhouette and
colors, and finish it as a clean anime portrait of the same lab member. Do not add accessories that are not visible in the sketch.
{RULE}""")
''')]),
 3: ("엔진이 찾은 축", [
   ("md", "## 1. 축 하나만 −2~+2로 움직이기\n축의 뜻은 엔진이 붙이지 않습니다. 축 끝의 얼굴을 보고 사람이 읽습니다."),
   ("code", '''
sd = Z.std(0)
for j in range(3):
    zs = [np.eye(fe.K)[j] * s * sd[j] for s in (-2, -1, 0, 1, 2)]
    show([fe.decode(z, mean, comp) for z in zs], [f"축 {j+1} {s:+d}" for s in (-2, -1, 0, 1, 2)])
'''), MAP3,
   ("md", "## 2. 결과를 프롬프트로 옮기기 — 내가 읽은 축의 뜻을 문장으로"),
   ("code", f'''
AXIS1 = "hair gets lighter (dark → light)"   # 위 그림을 보고 직접 고쳐 쓰세요
print(f"""Same character, two portraits side by side, wide 16:9. Change ONLY this: {{AXIS1}}.
Keep face shape, eyes, outfit and accessories identical in both portraits.
{RULE}""")
''')]),
 4: ("두 얼굴 사이의 길", [
   ("md", "## 1. 두 인물의 평균 얼굴 사이를 일곱 걸음으로\n식: A + t × (B − A)"),
   ("code", '''
A_, B_ = "haru", "moa"   # sia, moa, haru, doctor
za = Z[[i for i, l in enumerate(lab) if l == A_]].mean(0); zb = Z[[i for i, l in enumerate(lab) if l == B_]].mean(0)
ts = np.linspace(0, 1, 7)
show([fe.decode(za + t * (zb - za), mean, comp) for t in ts], [f"t={t:.2f}" for t in ts])
'''),
   ("md", "## 2. 나이 축(예고)\n5년 전·10년 전 모습은 같은 방식으로 '나이 축'을 따라 걷습니다. 나이대 그림을 받은 뒤 이 셀을 채웁니다(공통 지침서 4-2절)."),
   ("md", "## 3. 결과를 프롬프트로 옮기기"),
   ("code", f'''
fe.to_image(fe.decode(za + 0.5 * (zb - za), mean, comp), 256).save("g1_mid.png")
print("""Illustration, square 1:1. Attach g1_mid.png.
The attached blurry face lies exactly halfway between two of our characters. Paint a NEW adult character (twenties) from it: keep its
hair color mix and face shape, give her a simple everyday outfit, and do not copy either original character's accessories.
{RULE}""")
''')]),
 5: ("함께 따라오는 것", [
   ("md", "## 1. 모아와 다른 인물이 가장 크게 갈리는 축\n모아의 머리띠·리본이 한 축에 함께 실리는지 봅니다."),
   ("code", '''
zm = Z[[i for i, l in enumerate(lab) if l == "moa"]].mean(0); zo = Z[[i for i, l in enumerate(lab) if l != "moa"]].mean(0)
j = int(np.argmax(np.abs(zm - zo) / Z.std(0)))
print("가장 크게 갈리는 축:", j + 1)
sd = Z.std(0)
show([fe.decode(np.eye(fe.K)[j] * s * sd[j], mean, comp) for s in (-2, 0, 2)], [f"축 {j+1} {s:+d}" for s in (-2, 0, 2)])
'''),
   ("md", "축 하나를 움직였을 때 머리띠 자리와 머리색이 **함께** 바뀌는지 보세요. 함께 바뀌면, 프롬프트에서도 하나만 바꾸기 어렵습니다."),
   ("code", f'''
print("""Moa, square 1:1. Keep her face, hair and ribbon. Change ONLY the headband: no headband at all.
Describe the outfit item by item (camel cardigan, white blouse, long navy skirt) instead of using a single costume word.
{RULE}""")
''')]),
 6: ("튀는 얼굴", [
   ("md", "## 1. 숫자 32개로 되살렸을 때 원래와 가장 다른 12장"),
   ("code", '''
E = fe.recon_error(X, Z, mean, comp)[:, -1]
order = np.argsort(-E)[:12]
show([X[i] for i in order[:6]], [f"#{i+1} {E[i]:.4f}" for i in order[:6]])
show([X[i] for i in order[6:]], [f"#{i+1} {E[i]:.4f}" for i in order[6:]])
'''),
   ("md", "가장 위에는 얼굴 검출기가 리본·옷자락을 얼굴로 잘못 자른 그림이 올라옵니다. 지울지(실수) 살릴지(연출)는 사람이 정합니다."),
   ("code", '''
DROP = []   # 실수라고 판단한 얼굴 번호(#)를 적으세요. 예: [49, 22]
keep = [i for i in range(len(X)) if (i + 1) not in DROP]
m2, c2, e2 = fe.fit(X[keep])
print("지운 뒤 32축 누적 설명:", round(float(np.cumsum(e2)[-1]), 3), "(지우기 전", round(float(np.cumsum(ev)[-1]), 3), ")")
''')]),
 7: ("빈 자리에서 새 얼굴", [
   ("md", "## 1. 얼굴이 드문 빈 자리 찾기\n페이지 7부와 같은 방법(앞 세 축, 가우스 밀도 폭 0.18, 가장 가까운 얼굴과 0.12~0.30)."),
   ("code", '''
lo, hi = Z[:, :3].min(0), Z[:, :3].max(0); SC = (hi - lo).max()
P3 = (Z[:, :3] - (lo + hi) / 2) / SC * 1.8
best = None
def steps():                     # 페이지와 같은 방식으로 0.1씩 더해 간다
    v, out = -0.8, []
    while v <= 0.81:
        out.append(v); v += 0.1
    return out
for x in steps():
    for y in steps():
        for z in steps():
            p = np.array([x, y, z]); d2 = ((P3 - p) ** 2).sum(1); nn = np.sqrt(d2.min())
            if nn < 0.12 or nn > 0.3: continue
            dens = np.exp(-d2 / (2 * 0.18 ** 2)).mean()
            if best is None or dens < best[1]: best = (p, dens, nn)
p, dens, nn = best
print("빈 자리", np.round(p, 1), "밀도", round(float(dens), 3), "가장 가까운 얼굴과 거리", round(float(nn), 2))
zc = np.zeros(fe.K); zc[:3] = p / 1.8 * SC + (lo + hi) / 2
draft = fe.decode(zc, mean, comp); show([draft], ["새 얼굴 초안"], 160)
'''),
   ("md", "## 2. 초안 → 공고 → 완성\n흐린 초안을 공고 문장으로 옮겨 큰 생성 도구로 완성합니다."),
   ("code", f'''
fe.to_image(draft, 256).save("g1_new_face_draft.png")
print("""Character design sheet, wide 16:9. Attach g1_new_face_draft.png.
Job notice: one-day part-timer for the lab. Design a NEW adult woman (twenties) whose face, hair color and hair silhouette follow the
attached blurry draft, and who does not look like Haru, Sia or Moa. Front view, side view and three expressions on white.
{RULE}""")
''')]),
}

os.makedirs(os.path.join(ROOT, "practice"), exist_ok=True)
for i, (title, cells) in PARTS.items():
    head = ("md", f"# 생성편 1 · {i}부 — {title}\n캐릭터 × 인공지능 · 실습 노트북. 페이지: https://adminmrobo.github.io/character_x_ai_generate/01_unsupervised/p{i}.html\n\n"
                  "- Colab에서 위에서부터 차례로 실행하세요. GPU는 필요 없습니다.\n- 자료: 연구실 얼굴 550장(자료 A에서 자동으로 자른 얼굴). 페이지의 실험과 같은 숫자가 나옵니다.\n"
                  "- 마지막 셀은 결과를 생성 AI 프롬프트로 옮깁니다: **코드 → 프롬프트 → 생성 그림**.")
    json.dump(nb([head, SETUP] + cells), open(os.path.join(ROOT, "practice", f"g1_p{i}.ipynb"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("notebooks", len(PARTS))
