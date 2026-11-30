"""얼굴 엔진 자료 만들기: python3 build/make_face_engine.py → assets/js/face_engine_data.js
practice/scripts/face_engine.py(노트북과 같은 원본)로 계산한다."""
import os, sys, json, base64
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "practice", "scripts"))
import face_engine as fe
X, names, lab = fe.load_faces(ROOT)
mean, comp, ev = fe.fit(X)
Z = np.round(fe.encode(X, mean, comp), 3)
err = np.round(fe.recon_error(X, Z, mean, comp), 4)
sc = np.abs(comp).max(1) / 127
q = np.round(comp / sc[:, None]).astype(np.int8)
d = dict(N=fe.N, K=fe.K, n=len(X), lab=lab, name=names, ev=[round(float(e), 5) for e in ev], sc=[float(s) for s in sc],
         codes=Z.tolist(), err=err.tolist(), err_k=fe.ERR_K,
         mean=base64.b64encode(np.round(mean * 255).astype(np.uint8).tobytes()).decode(), comp=base64.b64encode(q.tobytes()).decode())
open(os.path.join(ROOT, "assets", "js", "face_engine_data.js"), "w").write("/* 생성편 1 얼굴 엔진 자료 — build/make_face_engine.py로 생성 */\nvar FACE_RAW=" + json.dumps(d, separators=(",", ":")) + ";\n")
cum = np.cumsum(ev)
print("누적 설명", {k: round(float(cum[k - 1]), 3) for k in (1, 3, 8, 16, 32)})
for dd in (3, 8, 16, 32):
    a, it = fe.kmeans(Z, dd, 4)
    print("축", dd, "맞은 얼굴", fe.hits(a, lab, 4), "반복", it)
print("평균 차이(k=32) 최대 순위", [names[i] for i in np.argsort(-err[:, -1])[:3]])
