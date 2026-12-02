# -*- coding: utf-8 -*-
"""0편 · 규칙 엔진 (분류 0 판정기 + 생성 0 조립 엔진이 함께 쓰는 원본)
- 재기: 얼굴 위치가 맞춰진 40×40 얼굴에서 '머리 자리'(위쪽 고정 영역)의 평균색을 잰다 → 밝기 · 붉은빛 · 노란빛
- 판정: 사람이 쓴 IF-THEN 규칙을 위에서부터 차례로 본다. 처음 맞는 규칙의 이름, 없으면 '모름'
- 조립: 평균 얼굴 위에 부품(머리색, 번, 머리띠, 리본, 앞머리 줄, 눈 색)을 규칙대로 얹는다
페이지의 JS는 이 파일과 같은 수식을 쓴다(build/make_rule_data.py가 숫자를 맞대어 확인)."""
import numpy as np

N = 40
REGION = (slice(2, 12), slice(6, 34))        # 머리 자리: 위에서 2~11줄, 왼쪽에서 6~33줄 (얼굴 위치가 맞춰진 그림이라야 뜻이 있다)
FEATS = ["밝기", "붉은빛", "노란빛"]
NAMES = {"haru": "하루", "sia": "시아", "moa": "모아"}


def measure(face):
    """face: 40×40×3 (0~1). 돌려줌: [밝기, 붉은빛(R−G), 노란빛(G−B)]"""
    m = face[REGION].reshape(-1, 3).mean(0)
    return np.array([m.mean(), m[0] - m[1], m[1] - m[2]])


# 규칙 하나 = (이름, [(특징 번호, 최솟값, 최댓값), ...]) — 모든 조건을 만족하면 그 이름
DEFAULT_RULES = [
    ("moa", [(2, 0.02, 1.0)]),                     # 노란빛이 0.02 이상이면 모아 (더 구체적인 규칙을 먼저)
    ("haru", [(1, 0.06, 1.0)]),                    # 붉은빛이 0.06 이상이면 하루
    ("sia", [(0, 0.0, 0.55), (1, -1.0, 0.04)]),    # 어둡고(밝기 0.55 미만) 붉은빛이 0.04 미만이면 시아
]


def match(rule, f):
    return all(lo <= f[i] < hi for i, lo, hi in rule[1])


def judge(rules, f):
    """위에서부터 차례로 보고 처음 맞는 규칙의 이름. 아무것도 안 맞으면 'unknown'(모름)"""
    for r in rules:
        if match(r, f):
            return r[0]
    return "unknown"


def conflicts(rules, F):
    """두 규칙 이상이 함께 맞는 그림 수"""
    return int(sum(1 for f in F if sum(match(r, f) for r in rules) >= 2))


def score(rules, F, lab):
    pred = [judge(rules, f) for f in F]
    ok = sum(p == l for p, l in zip(pred, lab)); unk = sum(p == "unknown" for p in pred)
    return dict(ok=int(ok), wrong=int(len(F) - ok - unk), unknown=int(unk), n=len(F), pred=pred)


# ---------- 조합 폭발 (손으로 검산한 값과 맞댄다)
def combos(n_feat, n_val):
    return n_val ** n_feat


def pairs(n_rules):
    return n_rules * (n_rules - 1) // 2


# ---------- 생성 0: 조립
def masks():
    yy, xx = np.mgrid[0:N, 0:N]
    head = (((xx - 19.5) / 16) ** 2 + ((yy - 17) / 16) ** 2 <= 1) & (yy <= 31)
    face = ((xx - 19.5) / 10.5) ** 2 + ((yy - 25) / 11) ** 2 <= 1
    bangs = face & (yy < 18)
    hair = (head & ~face) | bangs
    eyes = (((xx - 14.5) / 2.6) ** 2 + ((yy - 24) / 3) ** 2 <= 1) | (((xx - 24.5) / 2.6) ** 2 + ((yy - 24) / 3) ** 2 <= 1)
    return hair, face & ~bangs, eyes


PALETTE = {"pink": (0.93, 0.55, 0.66), "black": (0.16, 0.16, 0.2), "beige": (0.83, 0.71, 0.56), "charcoal": (0.3, 0.3, 0.33)}
EYES = {"blue": (0.35, 0.55, 0.9), "gray": (0.5, 0.52, 0.56), "amber": (0.85, 0.6, 0.25)}
PARTS = {"hair": list(PALETTE), "eyes": list(EYES), "buns": [0, 2], "streak": [0, 1], "headband": [0, 1], "ribbon": [0, 1]}
RECIPES = {   # 사람이 쓴 조립 규칙(외형 고정값)
    "haru": dict(hair="pink", eyes="blue", buns=2, streak=1, headband=0, ribbon=0),
    "sia": dict(hair="black", eyes="gray", buns=0, streak=0, headband=0, ribbon=0),
    "moa": dict(hair="beige", eyes="amber", buns=0, streak=0, headband=1, ribbon=1),
}


def assemble(base, p, shade=1.0):
    """base: 평균 얼굴(40×40×3). p: 부품 고르기 dict. shade: 밝기 흔들기(같은 규칙 안의 변화)"""
    hair, skin, eyes = masks()
    out = base.copy(); lum = base.mean(2, keepdims=True)
    col = np.array(PALETTE[p["hair"]]) * shade
    out[hair] = np.clip(col * (0.55 + 0.6 * lum[hair]), 0, 1)
    ec = np.array(EYES[p["eyes"]])
    out[eyes] = np.clip(0.35 * out[eyes] + 0.65 * ec * (0.6 + 0.6 * lum[eyes]), 0, 1)
    yy, xx = np.mgrid[0:N, 0:N]
    if p.get("streak"):
        out[(xx >= 18) & (xx <= 21) & (yy >= 3) & (yy <= 15)] = (0.18, 0.22, 0.45)
    if p.get("buns") == 2:
        for cx in (9, 30):
            out[((xx - cx) ** 2 + (yy - 2.5) ** 2) <= 9] = col * 0.95
    if p.get("headband"):
        out[(yy >= 3) & (yy <= 4) & (np.abs(xx - 19.5) <= 13)] = (0.97, 0.97, 0.97)
    if p.get("ribbon"):
        out[((xx - 33) ** 2 + (yy - 9) ** 2) <= 5] = (0.98, 0.98, 0.98)   # 그림에서 오른쪽 = 모아의 왼쪽 귀
    return np.clip(out, 0, 1)
