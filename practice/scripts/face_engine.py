# -*- coding: utf-8 -*-
"""생성편 1 · 얼굴 엔진 (페이지와 노트북이 함께 쓰는 단 하나의 원본)
얼굴 550장(assets/faces, 64px) → 40×40으로 줄임 → 주성분 32축(= 선형 오토인코더) → 줄이기·되살리기.
페이지의 assets/js/face_engine_data.js는 build/make_face_engine.py가 이 파일로 만든다.
k-평균은 페이지와 같은 난수(LCG)와 같은 순서로 돌려 같은 숫자가 나오게 한다."""
import os, csv
import numpy as np
from PIL import Image

N, K = 40, 32
ERR_K = [0, 1, 2, 4, 8, 16, 32]


def load_faces(root):
    """root = 생성편 저장소 폴더. 돌려줌: X(얼굴 수 × 4800, 0~1), 파일 이름, 인물 이름표"""
    rows = list(csv.DictReader(open(os.path.join(root, "assets", "faces", "faces.csv"), encoding="utf-8")))
    X = []
    for r in rows:
        im = Image.open(os.path.join(root, "assets", "faces", r["file"])).convert("RGB").resize((N, N), Image.BOX)
        X.append(np.asarray(im, dtype=np.float64).reshape(-1) / 255.0)
    return np.array(X), [r["file"] for r in rows], [r["character"] for r in rows]


def fit(X, k=K):
    """주성분 찾기. 돌려줌: 평균 얼굴, 축(k × 4800), 축마다 설명하는 퍼짐 비율"""
    mean = X.mean(0)
    U, S, Vt = np.linalg.svd(X - mean, full_matrices=False)
    comp = Vt[:k]
    for i in range(k):                      # 축 방향(부호)을 정해 두어 매번 같은 결과가 나오게
        if comp[i, np.argmax(np.abs(comp[i]))] < 0:
            comp[i] = -comp[i]
    ev = (S ** 2 / (S ** 2).sum())[:k]
    return mean, comp, ev


def encode(X, mean, comp):
    """줄이기(인코더): 얼굴 → 숫자 k개"""
    return (X - mean) @ comp.T


def decode(z, mean, comp, k=None):
    """되살리기(디코더): 숫자 앞 k개 → 얼굴"""
    k = comp.shape[0] if k is None else k
    return mean + z[..., :k] @ comp[:k]


def recon_error(X, Z, mean, comp, ks=ERR_K):
    """숫자 k개로 되살렸을 때 원래 그림과의 평균 차이(0~1)"""
    return np.array([[np.abs(decode(Z[i], mean, comp, k) - X[i]).mean() for k in ks] for i in range(len(X))])


def to_image(v, size=None):
    im = Image.fromarray((np.clip(v, 0, 1).reshape(N, N, 3) * 255).astype(np.uint8))
    return im.resize((size, size), Image.NEAREST) if size else im


class LCG:
    """페이지의 Space3D.rng와 같은 난수"""
    def __init__(self, seed):
        self.s = (seed & 0xFFFFFFFF) or 1

    def __call__(self):
        self.s = (self.s * 1664525 + 1013904223) & 0xFFFFFFFF
        return self.s / 4294967296


def kmeans(Z, d, k, seed=9, iters=100):
    """페이지 1부와 같은 k-평균(k-means++ 시작, 축 d개). 돌려줌: 무리 번호, 반복 수"""
    Z = [list(map(float, z[:d])) for z in Z]
    n = len(Z); r = LCG(seed)
    sq = lambda a, b: sum((a[j] - b[j]) ** 2 for j in range(d))
    cs = [Z[int(r() * n)][:]]
    while len(cs) < k:
        D = [min(sq(z, c) for c in cs) for z in Z]
        x = r() * sum(D); i = 0
        while True:
            x -= D[i]
            if not (x > 0 and i < n - 1):
                break
            i += 1
        cs.append(Z[i][:])
    assign = lambda: [min(range(k), key=lambda q: (sq(z, cs[q]), q)) for z in Z]
    a = assign(); it = 0
    for _ in range(iters):
        nx = []
        for q in range(k):
            m = [z for z, x in zip(Z, a) if x == q]
            nx.append([sum(v[j] for v in m) / len(m) for j in range(d)] if m else cs[q])
        moved = any(sq(c, o) > 1e-10 for c, o in zip(nx, cs))
        cs[:] = nx; a = assign(); it += 1
        if not moved:
            break
    return a, it


def hits(a, lab, k):
    """무리마다 가장 많은 인물 수를 더한 값 = 제 인물끼리 모인 얼굴 수"""
    h = 0
    for q in range(k):
        c = {}
        for x, l in zip(a, lab):
            if x == q:
                c[l] = c.get(l, 0) + 1
        h += max(c.values()) if c else 0
    return h
