"""생성 채점표 · 얼굴 판별기 2판 (make_scorecard.py의 4번에서 그림 단위 교차 검증으로 잰 것과 같은 방식)
얼굴 엔진 숫자 32개 + 머리 쪽 색 묶음 48개 → 네 인물 로지스틱. 실제 얼굴 550장 + 생성편 0~5에서 이름표가 깨끗한 얼굴로 배운다.
쓰는 법:  import judge2; J = judge2.Judge(); J.faces(path) → [{'box','who','p','probs'}]"""
import os, sys, json
import numpy as np
from PIL import Image
import cv2
from sklearn.linear_model import LogisticRegression

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "practice", "scripts"))
import face_engine as fe

NAMES = ["haru", "sia", "moa", "doctor"]
EPS = ["g0", "g1", "g2", "g3", "g4", "g5"]
XML = os.environ.get("ANIMEFACE_XML", "/home/claude/models/lbpcascade_animeface.xml")


def hair(c):
    a = np.asarray(c.resize((fe.N, fe.N), Image.BOX).convert("HSV"), dtype=np.float64)[:16] / 255
    h = np.histogram2d(a[..., 0].ravel(), a[..., 2].ravel(), bins=(12, 4), range=((0, 1), (0, 1)), weights=0.2 + a[..., 1].ravel())[0].ravel()
    return h / h.sum()


class Judge:
    def __init__(self, xml=XML):
        self.casc = cv2.CascadeClassifier(xml)
        assert not self.casc.empty(), "얼굴 검출기 파일을 찾지 못했습니다: " + xml
        X, fnames, lab = fe.load_faces(ROOT)
        self.mean, self.comp, _ = fe.fit(X)
        y = [NAMES.index(l) for l in lab]
        cs = [Image.open(os.path.join(ROOT, "assets", "faces", f)).convert("RGB") for f in fnames]
        for ep in EPS:
            items = json.load(open(os.path.join(ROOT, "docs", "image_requests", ep, "items.json"), encoding="utf-8")); A = {x["key"]: x for x in items}
            for it in items:
                ch = [c for c in (it.get("chars") or A.get(it.get("b_of") or "", {}).get("chars") or []) if c in NAMES]
                p = os.path.join(ROOT, "assets", "img", ep, it["key"] + ".webp")
                if len(ch) == 1 and os.path.exists(p):
                    f = self.crops(p)
                    if len(f) == 1:
                        cs.append(f[0][1]); y.append(NAMES.index(ch[0]))
        Z, H = self._raw(cs)
        self.sz, self.sh = Z.std(), H.std()
        self.m = LogisticRegression(max_iter=5000, class_weight="balanced").fit(np.hstack([Z / self.sz, H / self.sh]), y)
        self.n_train = len(y)

    def crops(self, path):
        im = Image.open(path).convert("RGB"); g = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY)
        out = []
        for x, y_, ww, hh in self.casc.detectMultiScale(cv2.equalizeHist(g), 1.1, 5, minSize=(48, 48)):
            p = int(ww * 0.25); box = (max(0, x - p), max(0, y_ - int(hh * 0.45)), min(im.width, x + ww + p), min(im.height, y_ + hh + int(hh * 0.15)))
            out.append((box, im.crop(box)))
        return out

    def _raw(self, cs):
        A = np.array([np.asarray(c.resize((fe.N, fe.N), Image.BOX), dtype=np.float64).reshape(-1) / 255 for c in cs])
        return fe.encode(A, self.mean, self.comp), np.array([hair(c) for c in cs])

    def feat(self, cs):
        Z, H = self._raw(cs)
        return np.hstack([Z / self.sz, H / self.sh])

    def faces(self, path):
        cr = self.crops(path)
        if not cr:
            return []
        F = self.feat([c for _, c in cr]); P = self.m.predict_proba(F)
        return [dict(box=[int(v) for v in b], who=NAMES[int(p.argmax())], p=float(p.max()), probs=p, f=f) for (b, _), p, f in zip(cr, P, F)]
