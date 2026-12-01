/* 생성편 2 · 지도학습 — 이름표로 그리기, 노이즈에서 그림으로. 새로 작성. 자료: FACE_RAW(생성 1 얼굴 엔진), G2(판별기 · 대조 학습 · 작은 잠재 확산 엔진) */
(function () {
  var R = FACE_RAW, N = R.N, K = R.K, DIM = N * N * 3, n = R.n, G = G2, NM = G.names;
  var KO = { haru: '하루', sia: '시아', moa: '모아', doctor: '박사' }, COL = { haru: '#e86fa0', sia: '#2b2f3a', moa: '#c9a77a', doctor: '#0f8f84' };
  function b64(s) { var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  var mu = b64(R.mean), q = new Int8Array(b64(R.comp).buffer), MEAN = new Float32Array(DIM), COMP = new Float32Array(K * DIM);
  for (var i = 0; i < DIM; i++) MEAN[i] = mu[i] / 255; for (var k = 0; k < K; k++) for (i = 0; i < DIM; i++) COMP[k * DIM + i] = q[k * DIM + i] * R.sc[k];
  var Z = R.codes, LAB = R.lab, Y = LAB.map(function (l) { return NM.indexOf(l); }), SD = G.sd;
  function decode(z) { var o = new Float32Array(DIM); for (var i = 0; i < DIM; i++) o[i] = MEAN[i]; for (var j = 0; j < K; j++) { var c = z[j]; if (!c) continue; var b = j * DIM; for (i = 0; i < DIM; i++) o[i] += c * COMP[b + i]; } return o; }
  function toCanvas(px, size) { var cv = document.createElement('canvas'); cv.width = N; cv.height = N; var ctx = cv.getContext('2d'), im = ctx.createImageData(N, N);
    for (var p = 0; p < N * N; p++) { for (var c = 0; c < 3; c++) im.data[p * 4 + c] = Math.max(0, Math.min(255, px[p * 3 + c] * 255)); im.data[p * 4 + 3] = 255; } ctx.putImageData(im, 0, 0); if (size) { cv.style.width = size + 'px'; cv.style.height = size + 'px'; } return cv; }
  function face(z, size) { return toCanvas(decode(z), size || 96); }
  /* 판별기(분류 2 쪽 채점기) */
  function probs(z) { var s = G.clf.W.map(function (w, c) { var t = G.clf.b[c]; for (var j = 0; j < K; j++) t += w[j] * z[j]; return t; }), m = Math.max.apply(null, s), e = s.map(function (v) { return Math.exp(v - m); }), T = e.reduce(function (a, b) { return a + b; }, 0); return e.map(function (v) { return v / T; }); }
  function argmax(a) { return a.indexOf(Math.max.apply(null, a)); }
  function nearReal(z) { var best = 1e9; for (var i = 0; i < n; i++) { var d = 0; for (var j = 0; j < K; j++) { var v = z[j] - Z[i][j]; d += v * v; } if (d < best) best = d; } return Math.sqrt(best); }
  /* 3D */
  var lo = [9, 9, 9], hi = [-9, -9, -9]; Z.forEach(function (z) { for (var j = 0; j < 3; j++) { lo[j] = Math.min(lo[j], z[j]); hi[j] = Math.max(hi[j], z[j]); } });
  var SC = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]);
  function to3(z) { return [0, 1, 2].map(function (j) { return Math.max(-1.3, Math.min(1.3, (z[j] - (lo[j] + hi[j]) / 2) / SC * 1.8)); }); }
  var P3 = Z.map(to3), CARD = '../../assets/faces/', rc = Space3D.rng(5), CS = {}; while (Object.keys(CS).length < 110) CS[Math.floor(rc() * n)] = 1;
  function el(t, h, c) { var e = document.createElement(t); if (h != null) e.innerHTML = h; if (c) e.className = c; return e; }
  function scaffold(host, label) { var box = el('div'), ctl = el('div', null, 'ctl'), out = el('div', null, 'out'), grid = el('div', null, 'grid'); host.appendChild(box); host.appendChild(ctl); host.appendChild(out); host.appendChild(grid);
    return { sp: new Space3D(box, { axes: ['엔진 축 1', '엔진 축 2', '엔진 축 3'], label: label }), ctl: ctl, out: out, grid: grid }; }
  function btn(ctl, label, f) { var b = el('button', label); b.type = 'button'; b.addEventListener('click', f); ctl.appendChild(b); return b; }
  function sel(ctl, label, opts, v0, f) { var l = el('label', label + ' '), s = el('select'); opts.forEach(function (o) { var op = el('option', o[1]); op.value = o[0]; if (String(o[0]) === String(v0)) op.selected = true; s.appendChild(op); }); s.addEventListener('change', function () { f(s.value); }); l.appendChild(s); ctl.appendChild(l); return s; }
  function rng(ctl, label, a, b, step, v0, f) { var l = el('label', label + ' '), r = el('input'), v = el('b', String(v0)); r.type = 'range'; r.min = a; r.max = b; r.step = step; r.value = v0; r.addEventListener('input', function () { v.textContent = r.value; f(+r.value); }); l.appendChild(r); l.appendChild(v); ctl.appendChild(l); return r; }
  function chk(ctl, label, v0, f) { var l = el('label'), c = el('input'); c.type = 'checkbox'; c.checked = !!v0; c.addEventListener('change', function () { f(c.checked); }); l.appendChild(c); l.appendChild(document.createTextNode(' ' + label)); ctl.appendChild(l); return c; }
  function figc(grid, node, cap) { var f = el('figure'); f.appendChild(node); f.appendChild(el('figcaption', cap)); grid.appendChild(f); }
  function pct(x) { return (x * 100).toFixed(1) + '%'; }
  function bg(o) { o = o || {}; return Z.map(function (z, i) { return { p: P3[i], img: CARD + R.name[i], card: !!CS[i] && !o.dots, color: COL[LAB[i]], r: 3, op: o.op || 0.5 }; }); }
  function meanOf(c) { var m = new Array(K).fill(0), cnt = 0; for (var i = 0; i < n; i++) if (LAB[i] === c) { cnt++; for (var j = 0; j < K; j++) m[j] += Z[i][j]; } return m.map(function (v) { return v / cnt; }); }
  var M = {}; NM.forEach(function (c) { M[c] = meanOf(c); });
  function scoreLine(z) { var p = probs(z); return NM.map(function (c, k) { return KO[c] + ' ' + pct(p[k]); }).join(' · '); }
  /* 작은 잠재 확산 엔진 */
  var B = G.beta, Tn = B.length, AB = []; (function () { var a = 1; for (var t = 0; t < Tn; t++) { a *= 1 - B[t]; AB.push(a); } })();
  function mlp(x, t, c) { var f = [], j; for (j = 0; j < 8; j++) f.push(Math.exp(-Math.log(1000) * j / 8) * t); var inp = x.concat(f.map(Math.sin), f.map(Math.cos), G.den.E[c]);
    function lin(W, b, v, relu) { return W.map(function (row, r) { var s = b[r]; for (var k = 0; k < v.length; k++) s += row[k] * v[k]; return relu ? Math.max(0, s) : s; }); }
    return lin(G.den.W3, G.den.b3, lin(G.den.W2, G.den.b2, lin(G.den.W1, G.den.b1, inp, true), true), false); }
  function mrng(seed) { var a = (seed * 2654435761) >>> 0; return function () { a = (a + 0x6D2B79F5) >>> 0; var t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function gauss(r) { var u = Math.max(1e-9, r()), v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
  /* DDIM(결정적) 걸음: 걸음 수를 줄일 수 있다. 숫자는 표준편차로 나눈 공간에서 계산하고 마지막에 되돌린다 */
  function sampleOne(cond, w, steps, seed, keep) { var r = mrng(seed), x = []; for (var j = 0; j < K; j++) x.push(gauss(r)); var ts = []; for (var s = 0; s < steps; s++) ts.push(Math.round((Tn - 1) * (1 - s / steps))); var path = [x.slice()];
    for (s = 0; s < ts.length; s++) { var t = ts[s], tp = s + 1 < ts.length ? ts[s + 1] : -1, eu = mlp(x, t, 4), e = eu;
      if (cond < 4 && w !== 0) { var ec = mlp(x, t, cond); e = eu.map(function (v, k) { return v + w * (ec[k] - v); }); }
      var ab = AB[t], abp = tp >= 0 ? AB[tp] : 1, x0 = x.map(function (v, k) { return (v - Math.sqrt(1 - ab) * e[k]) / Math.sqrt(ab); });
      x = x0.map(function (v, k) { return Math.sqrt(abp) * v + Math.sqrt(1 - abp) * e[k]; }); if (keep) path.push(x.slice()); }
    var z = x.map(function (v, k) { return v * SD[k]; }); return { z: z, path: path.map(function (p) { return p.map(function (v, k) { return v * SD[k]; }); }) }; }
  var S = {};

  /* 1부: 이름표가 붙은 자료 */
  S.g2_labels = function (host) { var g = scaffold(host, '얼굴 550장 — 인물 이름표 색'); g.sp.items = bg({ op: 0.85 }); g.sp.render(); var c = {}; LAB.forEach(function (l) { c[l] = (c[l] || 0) + 1; });
    g.out.innerHTML = '이름표: ' + NM.map(function (k) { return KO[k] + ' <b>' + c[k] + '</b>'; }).join(' · ') + ' — 연구실 그림 폴더 이름에서 온 이름표입니다. 얼굴 판별기(분류 2 쪽 채점기)는 이 이름표를 ' + pct(G.clf.acc) + ' 맞힙니다(같은 그림으로 잰 값이라 처음 보는 그림에서는 이보다 낮습니다).'; };
  /* 2부: 이름표별 평균과 섞기 */
  S.g2_mean = function (host) {
    var g = scaffold(host, '이름표를 주면 그 이름표의 평균 자리에서 얼굴을 그린다'), A = 'haru', Bc = 'moa', mix = 0, ax = 0;
    function draw() { var z = M[A].map(function (v, k) { return v * (1 - mix) + M[Bc][k] * mix; }); z[0] += ax * SD[0]; var p3 = to3(z);
      g.sp.items = bg(); g.sp.extras = function (api, layer) { if (layer === 'front') { api.line(to3(M[A]), to3(M[Bc]), { stroke: '#e8590c', 'stroke-width': 2 }); api.flag(p3, '#e8590c'); } }; g.sp.render();
      g.grid.innerHTML = ''; figc(g.grid, face(z, 120), KO[A] + ' ' + Math.round((1 - mix) * 10) + ' : ' + KO[Bc] + ' ' + Math.round(mix * 10));
      g.out.innerHTML = '판별기 점수: ' + scoreLine(z) + '<br>평균 자리에서 그린 얼굴은 흐립니다 — 이름표 하나에 얼굴 하나. "하루 7 : 모아 3"처럼 이름표를 섞으면 두 평균 사이를 그립니다. 나이대 이름표(5년 전·10년 전)는 그 그림을 받은 뒤 같은 방식으로 더합니다.'; }
    var o = NM.map(function (c) { return [c, KO[c]]; }); sel(g.ctl, '이름표 A', o, A, function (v) { A = v; draw(); }); sel(g.ctl, '이름표 B', o, Bc, function (v) { Bc = v; draw(); });
    rng(g.ctl, 'B의 비율', 0, 1, 0.1, 0, function (x) { mix = x; draw(); }); rng(g.ctl, '축 1 더하기', -2, 2, 0.25, 0, function (x) { ax = x; draw(); }); draw();
  };
  /* 3부: 조건부 오토인코더 — 같은 숫자, 다른 이름표 */
  S.g2_cae = function (host) {
    var g = scaffold(host, '얼굴 = 이름표 평균 + 남은 숫자(자세·표정). 이름표만 바꿔 끼운다'), idx = 0;
    function draw() { var z = Z[idx], own = LAB[idx], rest = z.map(function (v, k) { return v - M[own][k]; });
      g.grid.innerHTML = ''; var im = el('img'); im.src = CARD + R.name[idx]; figc(g.grid, im, '원래 그림 · ' + KO[own]);
      var outs = NM.map(function (c) { var z2 = M[c].map(function (v, k) { return v + rest[k]; }); figc(g.grid, face(z2, 96), '이름표 → ' + KO[c] + '<br><small>' + KO[NM[argmax(probs(z2))]] + ' ' + pct(Math.max.apply(null, probs(z2))) + '</small>'); return z2; });
      var ok = 0; outs.forEach(function (z2, k) { if (argmax(probs(z2)) === k) ok++; });
      g.sp.items = bg(); g.sp.extras = function (api, layer) { if (layer === 'front') outs.forEach(function (z2, k) { api.line(P3[idx], to3(z2), { stroke: COL[NM[k]], 'stroke-width': 2 }); api.flag(to3(z2), COL[NM[k]]); }); }; g.sp.render();
      g.out.innerHTML = '같은 "남은 숫자"에 이름표만 네 번 바꿔 끼워 그렸습니다. 판별기가 바꿔 끼운 이름표대로 판정한 수 <b>' + ok + '/4</b>. 인물은 바뀌고 고개 방향·밝기 같은 남은 특징은 따라갑니다.'; }
    rng(g.ctl, '얼굴 번호', 0, n - 1, 1, 0, function (x) { idx = x; draw(); }); draw();
  };
  /* 4부: 글과 그림 짝짓기 */
  var IMGE = Z.map(function (z) { var v = G.clip.A.map(function (row, r) { var s = G.clip.a0[r]; for (var j = 0; j < K; j++) s += row[j] * z[j] / SD[j]; return s; }), nn = Math.hypot.apply(null, v); return v.map(function (x) { return x / nn; }); });
  function textE(on) { var v = G.clip.B.map(function (row, r) { var s = G.clip.b0[r]; on.forEach(function (w, j) { if (w) s += row[j]; }); return s; }), nn = Math.hypot.apply(null, v) || 1; return v.map(function (x) { return x / nn; }); }
  S.g2_clip = function (host) {
    var g = scaffold(host, '낱말을 고르면 그 낱말과 가장 가까운 얼굴들이 떠오른다'), on = G.words.map(function (w, j) { return j === 0 ? 1 : 0; });
    function draw() { var t = textE(on), sim = IMGE.map(function (v) { return v.reduce(function (s, x, j) { return s + x * t[j]; }, 0); }), order = sim.map(function (s, i) { return i; }).sort(function (a, b) { return sim[b] - sim[a]; }), top = {}; order.slice(0, 8).forEach(function (i) { top[i] = 1; });
      g.sp.items = Z.map(function (z, i) { return { p: P3[i], img: CARD + R.name[i], card: !!top[i], color: COL[LAB[i]], r: 3, op: top[i] ? 1 : 0.2, ring: top[i] ? '#e8590c' : null }; }); g.sp.render();
      g.grid.innerHTML = ''; order.slice(0, 8).forEach(function (i) { var im = el('img'); im.src = CARD + R.name[i]; figc(g.grid, im, KO[LAB[i]] + ' · ' + sim[i].toFixed(2)); });
      var cnt = {}; order.slice(0, 8).forEach(function (i) { cnt[LAB[i]] = (cnt[LAB[i]] || 0) + 1; });
      g.out.innerHTML = '고른 낱말: <b>' + G.words.filter(function (w, j) { return on[j]; }).join(', ') + '</b> → 가장 가까운 8장: ' + Object.keys(cnt).map(function (k) { return KO[k] + ' ' + cnt[k]; }).join(' · ') +
        '<br>얼굴과 설명 낱말 묶음을 같은 8차원 지도에 놓도록 배웠습니다(맞는 짝은 가깝게, 틀린 짝은 멀게). 얼굴 550장 중 자기 설명과 가장 가까운 얼굴 비율 ' + pct(G.clip.acc) + '. 큰 그림 도구가 글을 알아듣는 방식의 아주 작은 판입니다.'; }
    G.words.forEach(function (w, j) { chk(g.ctl, w, on[j], function (c) { on[j] = c ? 1 : 0; draw(); }); }); draw();
  };
  /* 5부: 노이즈 더하기(화소에) */
  S.g2_noise = function (host) {
    var g = scaffold(host, '깨끗한 얼굴에 노이즈를 조금씩 — 엔진 숫자 공간에서는 구름처럼 퍼진다'), idx = 0, seed = 1;
    function noisy(t) { var r = mrng(seed), px = decode(Z[idx]), o = new Float32Array(DIM), ab = AB[t]; for (var i = 0; i < DIM; i++) { var x = px[i] * 2 - 1; o[i] = (Math.sqrt(ab) * x + Math.sqrt(1 - ab) * gauss(r) + 1) / 2; } return o; }
    function draw() { g.grid.innerHTML = ''; [0, 3, 8, 15, 25, 49].forEach(function (t) { figc(g.grid, toCanvas(noisy(t), 96), t + 1 + '걸음 · 원래 몫 ' + Math.sqrt(AB[t]).toFixed(2)); });
      var cloud = []; for (var s = 0; s < 60; s++) { var r = mrng(100 + s), zt = Z[idx].map(function (v, k) { var t = 25; return Math.sqrt(AB[t]) * v / SD[k] * SD[k] + Math.sqrt(1 - AB[t]) * gauss(r) * SD[k]; }); cloud.push(zt); }
      g.sp.items = bg({ dots: true, op: 0.25 }).concat(cloud.map(function (z) { return { p: to3(z), card: false, color: '#e8590c', r: 3, op: 0.8 }; })); g.sp.extras = function (api, layer) { if (layer === 'front') api.flag(P3[idx], '#c9302c'); }; g.sp.render();
      g.out.innerHTML = '걸음마다 원래 그림을 조금 줄이고 노이즈를 조금 더합니다: x<sub>t</sub> = √ᾱ<sub>t</sub>·x + √(1−ᾱ<sub>t</sub>)·노이즈. 50걸음째에는 원래 몫이 ' + Math.sqrt(AB[Tn - 1]).toFixed(3) + '로 거의 모래알입니다.<br>주황 점 = 같은 얼굴에 26걸음 노이즈를 60번 더한 자리(엔진 숫자 공간).'; }
    rng(g.ctl, '얼굴 번호', 0, n - 1, 1, 0, function (x) { idx = x; draw(); }); btn(g.ctl, '다른 노이즈', function () { seed++; draw(); }); draw();
  };
  /* 6부: 노이즈 걷어 내기 */
  S.g2_denoise = function (host) {
    var g = scaffold(host, '모래알(노이즈)에서 출발해 걸음마다 걷어 낸다 — 이름표 없이'), steps = 25, seed = 1;
    function draw() { var smp = [], paths = []; for (var s = 0; s < 4; s++) { var o = sampleOne(4, 0, steps, seed * 10 + s, s === 0); smp.push(o.z); if (s === 0) paths = o.path; }
      g.sp.items = bg({ dots: true, op: 0.3 }); g.sp.extras = function (api, layer) { if (layer === 'front') { for (var k = 1; k < paths.length; k++) api.line(to3(paths[k - 1]), to3(paths[k]), { stroke: '#e8590c', 'stroke-width': 2, opacity: 0.4 + 0.6 * k / paths.length }); smp.forEach(function (z) { api.flag(to3(z), '#e8590c'); }); } }; g.sp.render();
      g.grid.innerHTML = ''; var show = [0, Math.floor(paths.length / 4), Math.floor(paths.length / 2), Math.floor(paths.length * 3 / 4), paths.length - 1]; show.forEach(function (k) { figc(g.grid, face(paths[k], 80), k + '걸음'); });
      smp.slice(1).forEach(function (z, i) { figc(g.grid, face(z, 80), '다른 씨앗 ' + (i + 2)); });
      var nr = smp.map(nearReal).reduce(function (a, b) { return a + b; }, 0) / smp.length;
      g.out.innerHTML = '걸음 ' + steps + '번 · 뽑은 얼굴에서 가장 가까운 실제 얼굴까지 평균 <b>' + nr.toFixed(2) + '</b> (실제 얼굴끼리는 평균 ' + G.real_near.toFixed(2) + ') — 엔진 숫자 32개 위에서 걷어 내고, 마지막에 얼굴 엔진으로 그립니다(큰 도구의 잠재 확산과 같은 짜임).' +
        '<br>빌드 때 잰 걸음 수 표(조건 없음, 60장): ' + Object.keys(G.steps).map(function (k) { return k + '걸음 ' + G.steps[k]; }).join(' · ') + ' — 이 작은 엔진은 다섯 걸음 남짓이면 충분합니다. 차원이 훨씬 큰 큰 도구는 더 많은 걸음이 필요해, 걸음을 줄이는 방법(DDIM 등)이 따로 연구됩니다.<br>평균 얼굴 한 장이 아니라 씨앗마다 다른 얼굴 한 장을 뽑습니다. 그래서 흐린 평균 대신 또렷한 한 장이 나옵니다.'; }
    sel(g.ctl, '걸음 수', [[1, 1], [2, 2], [3, 3], [5, 5], [10, 10], [25, 25], [50, 50]], steps, function (v) { steps = +v; draw(); }); btn(g.ctl, '다른 씨앗', function () { seed++; draw(); }); draw();
  };
  /* 7부: 조건을 붙인 확산 */
  S.g2_cond = function (host) {
    var g = scaffold(host, '"시아"를 주면 시아 쪽으로 걷어 낸다 — 조건 세기'), c = 1, w = 1, seed = 1;
    function draw() { var smp = []; for (var s = 0; s < 8; s++) smp.push(sampleOne(c, w, 20, seed * 100 + s).z);
      var ok = smp.filter(function (z) { return argmax(probs(z)) === c; }).length, nr = smp.map(nearReal).reduce(function (a, b) { return a + b; }, 0) / smp.length;
      g.sp.items = bg({ dots: true, op: 0.3 }); g.sp.extras = function (api, layer) { if (layer === 'front') smp.forEach(function (z) { api.flag(to3(z), COL[NM[c]]); }); }; g.sp.render();
      g.grid.innerHTML = ''; smp.forEach(function (z) { figc(g.grid, face(z, 80), KO[NM[argmax(probs(z))]]); });
      var T = G.guidance;
      g.out.innerHTML = '조건 <b>' + KO[NM[c]] + '</b> · 세기 <b>' + w + '</b> → 8장 중 판별기가 조건대로 판정 <b>' + ok + '/8</b> · 가장 가까운 실제 얼굴까지 평균 ' + nr.toFixed(2) +
        '<br>빌드 때 잰 표(세 인물 × 60장): 세기 0 → 맞힘 ' + pct(T['0.0'].acc) + ' · 1 → ' + pct(T['1.0'].acc) + ' (실제 얼굴까지 ' + T['1.0'].near + ') · 2 → ' + pct(T['2.0'].acc) + ' (' + T['2.0'].near + ') · 4 → ' + pct(T['4.0'].acc) + ' (' + T['4.0'].near + ', 실제 얼굴에서 다시 멀어지고 퍼짐 ' + T['4.0'].div + ')' +
        '<br>세기 0은 조건을 무시하고(세 인물 맞힘이 우연 수준), 1~2에서 조건도 맞고 실제 얼굴에도 가장 가깝습니다. 그보다 세면 조건 쪽으로 지나치게 밀려 실제 얼굴에서 다시 멀어집니다. 빌드 때 표는 걸음마다 노이즈를 다시 넣는 방식(DDPM), 페이지는 DDIM 방식이라 숫자가 조금 다릅니다.'; }
    sel(g.ctl, '조건', [[0, '하루'], [1, '시아'], [2, '모아']], c, function (v) { c = +v; draw(); }); rng(g.ctl, '조건 세기', 0, 4, 0.5, w, function (x) { w = x; draw(); }); btn(g.ctl, '다른 씨앗', function () { seed++; draw(); }); draw();
  };
  /* 연습장 */
  S.g2_bench = function (host) {
    var wrap = el('div', null, 'bench'); host.appendChild(wrap); var done = {};
    function board(title, goal, color) { var b = el('section', null, 'wb ' + color); b.appendChild(el('h3', title)); b.appendChild(el('p', goal, 'goal')); var ctl = el('div', null, 'ctl'), out = el('div', null, 'out'), gr = el('div', null, 'grid'); b.appendChild(ctl); b.appendChild(gr); b.appendChild(out); wrap.appendChild(b); return { ctl: ctl, out: out, b: b, gr: gr }; }
    function pass(key, ok, out, msg) { if (ok) done[key] = 1; else delete done[key]; out.innerHTML += '<br>' + (ok ? '<b class="pass">합격</b> ' : '<b class="fail">아직</b> ') + msg; var m = document.getElementById('bench-sum'); if (m) m.textContent = Object.keys(done).length + '/4'; }
    /* 1 조건 데스크 */
    var A = board('1. 조건 데스크', '인물 조건과 세기를 골라 8장을 뽑고, 판별기가 7장 이상 조건대로 판정하게', 'blue'), cA = 0, wA = 0, tA = false;
    function drawA() { var ok = 0; A.gr.innerHTML = ''; for (var s = 0; s < 8; s++) { var z = sampleOne(cA, wA, 15, 700 + s).z; if (argmax(probs(z)) === cA) ok++; A.gr.appendChild(face(z, 56)); } A.out.innerHTML = '조건대로 판정 <b>' + ok + '/8</b>'; pass('a', tA && ok >= 7, A.out, '기준: 7/8 이상'); }
    sel(A.ctl, '조건', [[0, '하루'], [1, '시아'], [2, '모아']], 0, function (v) { cA = +v; tA = true; drawA(); }); rng(A.ctl, '세기', 0, 4, 0.5, 0, function (x) { wA = x; tA = true; drawA(); }); drawA();
    /* 2 섞기 작업대 */
    var Bb = board('2. 섞기 작업대', '두 인물의 비율로 새 얼굴 — 판별기가 어느 쪽도 60% 넘게 확신하지 못하면 "새 얼굴"', 'blue'), a2 = 'haru', b2 = 'moa', m2 = 0, tB = false;
    function drawB() { var z = M[a2].map(function (v, k) { return v * (1 - m2) + M[b2][k] * m2; }), p = probs(z), mx = Math.max.apply(null, p); Bb.gr.innerHTML = ''; Bb.gr.appendChild(face(z, 96));
      Bb.out.innerHTML = '판별기: ' + scoreLine(z); pass('b', tB && a2 !== b2 && mx < 0.6, Bb.out, '기준: 두 인물이 달라야 하고, 가장 높은 확신 60% 미만'); }
    var o = NM.slice(0, 3).map(function (c) { return [c, KO[c]]; }); sel(Bb.ctl, 'A', o, a2, function (v) { a2 = v; tB = true; drawB(); }); sel(Bb.ctl, 'B', o, b2, function (v) { b2 = v; tB = true; drawB(); }); rng(Bb.ctl, 'B의 비율', 0, 1, 0.05, 0, function (x) { m2 = x; tB = true; drawB(); }); drawB();
    /* 3 노이즈 계단 */
    var C = board('3. 노이즈 계단', '걸음 수를 골라, 50걸음 결과와 실제 얼굴까지 거리 차이가 0.3 이내가 되는 가장 적은 걸음 찾기(이름표 없이, 씨앗 6개)', 'green'), stC = 1, tC = false, TAB = {};
    function nearAt(st) { if (TAB[st] != null) return TAB[st]; var s_ = 0; for (var s = 0; s < 6; s++) s_ += nearReal(sampleOne(4, 0, st, 900 + s).z); return TAB[st] = s_ / 6; }
    var CAND = [1, 2, 3, 5, 8, 10, 15, 25];
    function drawC() { var ref = nearAt(50), cur = nearAt(stC), minOk = null; CAND.forEach(function (st) { if (minOk == null && Math.abs(nearAt(st) - ref) <= 0.3) minOk = st; });
      C.out.innerHTML = '걸음 ' + stC + '번 → 실제 얼굴까지 평균 <b>' + cur.toFixed(2) + '</b> · 50걸음은 ' + ref.toFixed(2); pass('c', tC && stC === minOk, C.out, '기준: 차이 0.3 이내가 되는 가장 적은 걸음(후보 ' + CAND.join('·') + ')'); }
    sel(C.ctl, '걸음 수', CAND.map(function (v) { return [v, v]; }), 1, function (v) { stC = +v; tC = true; drawC(); }); drawC();
    /* 4 조건 세기 다이얼 */
    var E = board('4. 조건 세기 다이얼', '세기를 골라 세 인물 각 4장(12장)에서 조건 맞힘 11장 이상, 실제 얼굴까지 평균 9 이하', 'blue'), wE = 0, tE = false;
    function drawE() { var ok = 0, nr = 0; for (var c = 0; c < 3; c++) for (var s = 0; s < 4; s++) { var z = sampleOne(c, wE, 15, 300 + c * 10 + s).z; if (argmax(probs(z)) === c) ok++; nr += nearReal(z); } nr /= 12;
      E.out.innerHTML = '세기 ' + wE + ' → 조건 맞힘 <b>' + ok + '/12</b> · 실제 얼굴까지 <b>' + nr.toFixed(2) + '</b>'; pass('d', tE && ok >= 11 && nr <= 9, E.out, '기준: 11/12 이상, 9 이하'); }
    rng(E.ctl, '조건 세기', 0, 4, 0.5, 0, function (x) { wE = x; tE = true; drawE(); }); drawE();
    wrap.insertBefore(el('p', '합격한 작업대: <b id="bench-sum">0/4</b>', 'small'), wrap.firstChild);
  };
  document.querySelectorAll('[data-scene]').forEach(function (h) { var f = S[h.dataset.scene]; if (f) f(h); });
})();
