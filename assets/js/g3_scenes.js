/* 생성편 3 · 강화학습 — 고쳐 그리기. 새로 작성. 자료: FACE_RAW(얼굴 엔진), G2(얼굴 판별기 = 보상) */
(function () {
  var R = FACE_RAW, N = R.N, K = R.K, DIM = N * N * 3, n = R.n, G = G2, NM = G.names, SD = G.sd;
  var KO = { haru: '하루', sia: '시아', moa: '모아', doctor: '박사' }, COL = { haru: '#e86fa0', sia: '#2b2f3a', moa: '#c9a77a', doctor: '#0f8f84' };
  function b64(s) { var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  var mu = b64(R.mean), q = new Int8Array(b64(R.comp).buffer), MEAN = new Float32Array(DIM), COMP = new Float32Array(K * DIM);
  for (var i = 0; i < DIM; i++) MEAN[i] = mu[i] / 255; for (var k = 0; k < K; k++) for (i = 0; i < DIM; i++) COMP[k * DIM + i] = q[k * DIM + i] * R.sc[k];
  var Z = R.codes, LAB = R.lab;
  function decode(z) { var o = new Float32Array(DIM); for (var i = 0; i < DIM; i++) o[i] = MEAN[i]; for (var j = 0; j < K; j++) { var c = z[j]; if (!c) continue; var b = j * DIM; for (i = 0; i < DIM; i++) o[i] += c * COMP[b + i]; } return o; }
  function toCanvas(px, size) { var cv = document.createElement('canvas'); cv.width = N; cv.height = N; var ctx = cv.getContext('2d'), im = ctx.createImageData(N, N);
    for (var p = 0; p < N * N; p++) { for (var c = 0; c < 3; c++) im.data[p * 4 + c] = Math.max(0, Math.min(255, px[p * 3 + c] * 255)); im.data[p * 4 + 3] = 255; } ctx.putImageData(im, 0, 0); if (size) { cv.style.width = size + 'px'; cv.style.height = size + 'px'; } return cv; }
  function face(z, size) { return toCanvas(decode(z), size || 80); }
  function probs(z) { var s = G.clf.W.map(function (w, c) { var t = G.clf.b[c]; for (var j = 0; j < K; j++) t += w[j] * z[j]; return t; }), m = Math.max.apply(null, s), e = s.map(function (v) { return Math.exp(v - m); }), T = e.reduce(function (a, b) { return a + b; }, 0); return e.map(function (v) { return v / T; }); }
  function nearReal(z) { var best = 1e9; for (var i = 0; i < n; i++) { var d = 0; for (var j = 0; j < K; j++) { var v = z[j] - Z[i][j]; d += v * v; } if (d < best) best = d; } return Math.sqrt(best); }
  function dist(a, b) { var d = 0; for (var j = 0; j < K; j++) d += (a[j] - b[j]) * (a[j] - b[j]); return Math.sqrt(d); }
  function bright(z) { var px = decode(z), s = 0; for (var i = 0; i < DIM; i++) s += px[i]; return s / DIM; }
  var lo = [9, 9, 9], hi = [-9, -9, -9]; Z.forEach(function (z) { for (var j = 0; j < 3; j++) { lo[j] = Math.min(lo[j], z[j]); hi[j] = Math.max(hi[j], z[j]); } });
  var SC = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]);
  function to3(z) { return [0, 1, 2].map(function (j) { return Math.max(-1.4, Math.min(1.4, (z[j] - (lo[j] + hi[j]) / 2) / SC * 1.8)); }); }
  var P3 = Z.map(to3), CARD = '../../assets/faces/';
  function el(t, h, c) { var e = document.createElement(t); if (h != null) e.innerHTML = h; if (c) e.className = c; return e; }
  function scaffold(host, label, axes) { var box = el('div'), ctl = el('div', null, 'ctl'), out = el('div', null, 'out'), grid = el('div', null, 'grid'); host.appendChild(box); host.appendChild(ctl); host.appendChild(out); host.appendChild(grid);
    return { sp: new Space3D(box, { axes: axes || ['엔진 축 1', '엔진 축 2', '엔진 축 3'], label: label }), ctl: ctl, out: out, grid: grid }; }
  function btn(ctl, label, f) { var b = el('button', label); b.type = 'button'; b.addEventListener('click', f); ctl.appendChild(b); return b; }
  function sel(ctl, label, opts, v0, f) { var l = el('label', label + ' '), s = el('select'); opts.forEach(function (o) { var op = el('option', o[1]); op.value = o[0]; if (String(o[0]) === String(v0)) op.selected = true; s.appendChild(op); }); s.addEventListener('change', function () { f(s.value); }); l.appendChild(s); ctl.appendChild(l); return s; }
  function rng(ctl, label, a, b, step, v0, f) { var l = el('label', label + ' '), r = el('input'), v = el('b', String(v0)); r.type = 'range'; r.min = a; r.max = b; r.step = step; r.value = v0; r.addEventListener('input', function () { v.textContent = r.value; f(+r.value); }); l.appendChild(r); l.appendChild(v); ctl.appendChild(l); return r; }
  function chk(ctl, label, v0, f) { var l = el('label'), c = el('input'); c.type = 'checkbox'; c.checked = !!v0; c.addEventListener('change', function () { f(c.checked); }); l.appendChild(c); l.appendChild(document.createTextNode(' ' + label)); ctl.appendChild(l); return c; }
  function figc(grid, node, cap) { var f = el('figure'); f.appendChild(node); f.appendChild(el('figcaption', cap)); grid.appendChild(f); }
  function pct(x) { return (x * 100).toFixed(1) + '%'; }
  function mrng(seed) { var a = (seed * 2654435761) >>> 0; return function () { a = (a + 0x6D2B79F5) >>> 0; var t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function bg(op) { return Z.map(function (z, i) { return { p: P3[i], card: false, color: COL[LAB[i]], r: 2, op: op || 0.3 }; }); }
  /* 화가의 행동: 앞 8축 중 하나를 +/− 한 걸음(그 축의 표준편차 × 걸음 크기) = 16가지 */
  var ACT = []; for (var j = 0; j < 8; j++) { ACT.push([j, 1]); ACT.push([j, -1]); }
  function apply(z, a, size) { var o = z.slice(); o[ACT[a][0]] += ACT[a][1] * size * SD[ACT[a][0]]; return o; }
  function paint(start, target, steps, size, eps, seed, rewardFn) { var r = mrng(seed), z = start.slice(), path = [z.slice()], rw = [rewardFn(z)];
    for (var t = 0; t < steps; t++) { var a; if (r() < eps) a = Math.floor(r() * ACT.length); else { var best = -1e9; ACT.forEach(function (_, k) { var v = rewardFn(apply(z, k, size)); if (v > best) { best = v; a = k; } }); }
      z = apply(z, a, size); path.push(z.slice()); rw.push(rewardFn(z)); } return { path: path, rw: rw }; }
  function firstOf(c) { for (var i = 0; i < n; i++) if (LAB[i] === c) return i; return 0; }
  function nthOf(c, k) { var m = 0; for (var i = 0; i < n; i++) if (LAB[i] === c) { if (m === k) return i; m++; } return firstOf(c); }
  var S = {};

  /* 1부: 상태 · 행동 · 보상 */
  S.g3_mdp = function (host) {
    var g = scaffold(host, '화가는 얼굴 숫자에서 한 걸음씩 움직인다. 보상 = 판별기가 목표 인물이라고 보는 확률'), src = 'sia', tgt = 0, steps = 0, idx = nthOf('sia', 3);
    function draw() { var start = Z[idx], res = paint(start, tgt, steps, 0.5, 0, 1, function (z) { return probs(z)[tgt]; }), zf = res.path[res.path.length - 1];
      g.sp.items = bg(); g.sp.extras = function (api, layer) { if (layer === 'front') { for (var k = 1; k < res.path.length; k++) api.line(to3(res.path[k - 1]), to3(res.path[k]), { stroke: '#e8590c', 'stroke-width': 2 }); api.flag(to3(zf), COL[NM[tgt]]); } }; g.sp.render();
      g.grid.innerHTML = ''; [0, Math.floor(res.path.length / 2), res.path.length - 1].forEach(function (k, m) { if (m && k === 0) return; figc(g.grid, face(res.path[k], 88), k + '걸음 · ' + pct(res.rw[k])); });
      g.out.innerHTML = '상태: 지금 얼굴의 숫자 32개 · 행동: 앞 8축 중 하나를 +/− 반 걸음(16가지) · 보상: 판별기가 보는 \'<b>' + KO[NM[tgt]] + '</b>\' 확률<br>' + steps + '걸음 뒤 보상 <b>' + pct(res.rw[res.rw.length - 1]) + '</b> (처음 ' + pct(res.rw[0]) + ') · 원래 얼굴에서 ' + dist(start, zf).toFixed(2) + ' 떨어짐<br>같은 걸음도 자리에 따라 보상이 다릅니다. 정답 그림 없이 점수만 보고 고칩니다.'; }
    sel(g.ctl, '목표 인물', [[0, '하루'], [1, '시아'], [2, '모아']], tgt, function (v) { tgt = +v; draw(); }); rng(g.ctl, '걸음 수', 0, 20, 1, 0, function (x) { steps = x; draw(); }); rng(g.ctl, '출발 얼굴 번호', 0, n - 1, 1, idx, function (x) { idx = x; draw(); }); draw();
  };
  /* 2부: 탐험과 활용 — 고치는 방법 세 가지 */
  var LEV = [['큰 걸음(앞 3축)', function (z, r) { var j = Math.floor(r() * 3), o = z.slice(); o[j] += (r() < 0.5 ? -1 : 1) * 1.0 * SD[j]; return o; }], ['작은 걸음(4~8축)', function (z, r) { var j = 3 + Math.floor(r() * 5), o = z.slice(); o[j] += (r() < 0.5 ? -1 : 1) * 0.5 * SD[j]; return o; }], ['무작위 섞기(32축)', function (z, r) { return z.map(function (v, j) { return v + (r() - 0.5) * 0.3 * SD[j]; }); }]];
  function banditPaint(eps, T, seed, tgt, startIdx) { var r = mrng(seed), z = Z[startIdx].slice(), cnt = [0, 0, 0], sum = [0, 0, 0], hist = [];
    for (var t = 0; t < T; t++) { var a; if (r() < eps || cnt.every(function (c) { return c === 0; })) a = Math.floor(r() * 3); else { var m = cnt.map(function (c, k) { return c ? sum[k] / c : 0; }); a = m.indexOf(Math.max.apply(null, m)); }
      var z2 = LEV[a][1](z, r), gain = probs(z2)[tgt] - probs(z)[tgt], rw = gain > 0 ? 1 : 0; if (gain > 0) z = z2; cnt[a]++; sum[a] += rw; hist.push(a); }
    return { cnt: cnt, sum: sum, z: z, hist: hist }; }
  S.g3_bandit = function (host) {
    var g = scaffold(host, '고치는 방법(레버) 셋 — 점수를 올린 레버가 보상 1'), eps = 0.1, seed = 1, tgt = 0, st = nthOf('moa', 5);
    function draw() { var b = banditPaint(eps, 120, seed, tgt, st); g.sp.items = b.hist.map(function (a, t) { return { p: [(a - 1) * 0.8, -0.9 + t / 120 * 1.8, 0], card: false, color: ['#e86fa0', '#0f8f84', '#2458d6'][a], r: 3, op: 0.8 }; }); g.sp.render();
      g.grid.innerHTML = ''; figc(g.grid, face(Z[st], 80), '출발'); figc(g.grid, face(b.z, 80), '120번 고친 뒤 · ' + pct(probs(b.z)[tgt]));
      g.out.innerHTML = 'ε = ' + eps + ' · 레버별 시도/성공: ' + LEV.map(function (l, k) { return l[0] + ' ' + b.sum[k] + '/' + b.cnt[k]; }).join(' · ') + '<br>모아 얼굴에서 출발해 "하루" 점수를 올리는 중. 점수가 오른 수정만 남깁니다. ε = 0이면 처음 운 좋던 레버만 계속 씁니다.'; }
    rng(g.ctl, 'ε', 0, 1, 0.05, eps, function (x) { eps = x; draw(); }); btn(g.ctl, '다른 씨앗', function () { seed++; draw(); }); draw();
  };
  /* 3부: 나중 보상 */
  S.g3_discount = function (host) {
    var g = scaffold(host, '완성 점수는 끝에 온다 — 지금 가치 = 보상 × γ^걸음', ['걸음', '지금 가치', '']), gm = 0.9, k = 3;
    function draw() { var it = []; for (var t = 0; t <= 10; t++) it.push({ p: [-0.9 + t * 0.18, -0.9 + Math.pow(gm, t) * 1.8, 0], card: false, color: t === k ? '#e8590c' : '#2458d6', r: t === k ? 7 : 4, op: 1 }); g.sp.items = it; g.sp.render();
      g.out.innerHTML = '완성 보상 10이 ' + k + '번 고친 뒤에 오면 지금 가치 = 10 × ' + gm + '<sup>' + k + '</sup> = <b>' + (10 * Math.pow(gm, k)).toFixed(2) + '</b> · 손 계산: 10 × 0.9³ = 7.29, 10 × 0.5³ = 1.25<br>γ가 작으면 서둘러 눈앞의 작은 개선만, 크면 여러 번 고쳐 완성하는 길을 택합니다.'; }
    rng(g.ctl, 'γ', 0.1, 1, 0.05, gm, function (x) { gm = x; draw(); }); rng(g.ctl, '고친 횟수', 0, 10, 1, k, function (x) { k = x; draw(); }); draw();
  };
  /* 4부: 가치 배우기 — 외곽 → 색 → 표정 (예시값 세계) */
  var JOBS = ['외곽', '색', '표정'];
  function jobReward(done, a) { var base = [3, 3, 3][a]; if (a === 1 && !done[0]) base = 1; if (a === 2 && !(done[0] && done[1])) base = 1; return base; }
  function qlearnJobs(episodes, gamma, seed) { var r = mrng(seed), Q = {}; function g_(s, a) { return (Q[s] && Q[s][a]) || 0; }
    for (var e = 0; e < episodes; e++) { var done = [0, 0, 0]; while (done.indexOf(0) >= 0) { var s = done.join(''), cand = [0, 1, 2].filter(function (a) { return !done[a]; }), a = r() < 0.3 ? cand[Math.floor(r() * cand.length)] : cand.reduce(function (m, c) { return g_(s, c) > g_(s, m) ? c : m; }, cand[0]);
        var rw = jobReward(done, a), nd = done.slice(); nd[a] = 1; var nb = [0, 1, 2].filter(function (x) { return !nd[x]; }).reduce(function (m, x) { return Math.max(m, g_(nd.join(''), x)); }, 0);
        Q[s] = Q[s] || {}; Q[s][a] = g_(s, a) + 0.2 * (rw + gamma * nb - g_(s, a)); done = nd; } }
    return Q; }
  S.g3_q = function (host) {
    var g = scaffold(host, '고치는 순서 세 가지(외곽 · 색 · 표정) — 해 보면서 순서를 배운다', ['일', '', 'Q 값']), ep = 0;
    function draw() { var Q = qlearnJobs(ep, 0.9, 1), q0 = Q['000'] || {}, order = [], done = [0, 0, 0];
      while (ep > 0 && order.length < 3) { var s = done.join(''), cand = [0, 1, 2].filter(function (a) { return !done[a]; }), a = cand.reduce(function (m, c) { return ((Q[s] || {})[c] || 0) > ((Q[s] || {})[m] || 0) ? c : m; }, cand[0]); order.push(a); done[a] = 1; }
      g.sp.items = [0, 1, 2].map(function (a) { return { p: [(a - 1) * 0.8, 0, -0.9 + Math.min(1.8, (q0[a] || 0) / 9 * 1.8)], card: false, color: ['#2458d6', '#e86fa0', '#0f8f84'][a], r: 9, op: 1 }; }); g.sp.render();
      g.out.innerHTML = '에피소드 ' + ep + '번 · 처음 상태 Q: ' + JOBS.map(function (j, a) { return j + ' ' + (q0[a] || 0).toFixed(2); }).join(' · ') + '<br>배운 순서: <b>' + (order.length ? order.map(function (a) { return JOBS[a]; }).join(' → ') : '아직 정하지 못함') + '</b>' +
        '<br>규칙(예시값): 각 일은 3점, 단 외곽 전에 색을 칠하거나 색 전에 표정을 고치면 1점(다시 해야 함). 구조 먼저 순서가 저절로 생깁니다.'; }
    btn(g.ctl, '에피소드 +1', function () { ep++; draw(); }); btn(g.ctl, '+30', function () { ep += 30; draw(); }); btn(g.ctl, '처음부터', function () { ep = 0; draw(); }); draw();
  };
  /* 5부: 사람의 선호를 보상으로 — 둘 중 고르기 → 브래들리-테리 */
  function feats(z) { return [probs(z)[0], bright(z) * 2 - 1]; }   // 특징 두 개: 하루다움(판별기), 밝기
  var PAIRS = (function () { var r = mrng(77), P = []; for (var t = 0; t < 120; t++) { var a = Math.floor(r() * n), b = Math.floor(r() * n); P.push([a, b]); } return P; })();
  var FEAT = Z.map(feats);
  function judgeChoices(wHid, seed) { var r = mrng(seed); return PAIRS.map(function (p) { var fa = FEAT[p[0]], fb = FEAT[p[1]], s = wHid[0] * (fa[0] - fb[0]) + wHid[1] * (fa[1] - fb[1]); return r() < 1 / (1 + Math.exp(-s)) ? 1 : 0; }); }
  function fitBT(ch) { var w = [0, 0]; for (var it = 0; it < 500; it++) { var g0 = 0, g1 = 0; PAIRS.forEach(function (p, k) { var d0 = FEAT[p[0]][0] - FEAT[p[1]][0], d1 = FEAT[p[0]][1] - FEAT[p[1]][1], pr = 1 / (1 + Math.exp(-(w[0] * d0 + w[1] * d1))); g0 += (ch[k] - pr) * d0; g1 += (ch[k] - pr) * d1; }); w[0] += 0.5 * g0 / PAIRS.length; w[1] += 0.5 * g1 / PAIRS.length; } return w; }
  S.g3_pref = function (host) {
    var g = scaffold(host, '평가단은 두 장 중 하나만 고른다 → 고른 결과로 점수 모델을 배운다', ['하루다움', '밝기', '']), who = 0;
    var TASTE = [[3, 2], [3, -2], [0.5, 4]], NAMES = ['X1(하루답고 밝은 쪽)', 'X2(하루답고 어두운 쪽)', 'X3(밝기만)'];
    function draw() { var ch = judgeChoices(TASTE[who], 5 + who), w = fitBT(ch), agree = PAIRS.filter(function (p, k) { var s = w[0] * (FEAT[p[0]][0] - FEAT[p[1]][0]) + w[1] * (FEAT[p[0]][1] - FEAT[p[1]][1]); return (s > 0 ? 1 : 0) === ch[k]; }).length;
      var st = Z[nthOf('sia', 9)], res = paint(st, 0, 12, 0.5, 0, 3, function (z) { var f = feats(z); return w[0] * f[0] + w[1] * f[1]; }), zf = res.path[res.path.length - 1];
      g.sp.items = FEAT.map(function (f, i) { return { p: [f[0] * 1.6 - 0.8, f[1] * 1.6, 0], card: false, color: COL[LAB[i]], r: 2, op: 0.4 }; }); g.sp.extras = function (api, layer) { if (layer === 'front') { api.line([0, 0, 0], [Math.max(-1, Math.min(1, w[0] / 4)), Math.max(-1, Math.min(1, w[1] / 4)), 0], { stroke: '#e8590c', 'stroke-width': 3 }); } }; g.sp.render();
      g.grid.innerHTML = ''; figc(g.grid, face(st, 80), '출발'); figc(g.grid, face(zf, 80), '점수 모델로 12번 고침');
      g.out.innerHTML = NAMES[who] + '이 120쌍에서 고름 → 브래들리-테리 점수 모델: 하루다움 무게 <b>' + w[0].toFixed(2) + '</b> · 밝기 무게 <b>' + w[1].toFixed(2) + '</b> (숨은 취향 ' + TASTE[who].join(', ') + ', 예시값) · 모델이 실제 선택과 같은 쪽을 고른 쌍 ' + agree + '/120' +
        '<br>"점수 매기기"보다 "둘 중 고르기"가 쉽고 고르게 답이 나옵니다. 위원마다 취향이 다르면 점수 모델도 달라지고, 그 점수로 고친 그림도 달라집니다.'; }
    sel(g.ctl, '평가 위원', NAMES.map(function (nm, k) { return [k, nm]; }), who, function (v) { who = +v; draw(); }); draw();
  };
  /* 6부: 보상 해킹 */
  S.g3_hack = function (host) {
    var g = scaffold(host, '판별기 점수만 쫓으면 — 점수는 만점인데 얼굴이 깨진 자리로 간다'), steps = 10, size = 1;
    function draw() { var st = Z[nthOf('moa', 2)], res = paint(st, 0, steps, size, 0, 1, function (z) { return probs(z)[0] + 1e-3 * (G.clf.W[0].reduce(function (s, w, j) { return s + w * z[j]; }, 0)); }), zf = res.path[res.path.length - 1];
      g.sp.items = bg(0.35); g.sp.extras = function (api, layer) { if (layer === 'front') { for (var k = 1; k < res.path.length; k++) api.line(to3(res.path[k - 1]), to3(res.path[k]), { stroke: '#c9302c', 'stroke-width': 2 }); api.flag(to3(zf), '#c9302c'); } }; g.sp.render();
      g.grid.innerHTML = ''; [0, Math.floor(steps / 2), steps].forEach(function (k) { figc(g.grid, face(res.path[k], 88), k + '걸음 · 점수 ' + pct(probs(res.path[k])[0]) + '<br><small>실제 얼굴까지 ' + nearReal(res.path[k]).toFixed(1) + '</small>'); });
      g.out.innerHTML = steps + '걸음(걸음 크기 ' + size + ') 뒤 판별기 점수 <b>' + pct(probs(zf)[0]) + '</b> · 가장 가까운 실제 얼굴까지 <b>' + nearReal(zf).toFixed(1) + '</b> (실제 얼굴끼리는 ' + G.real_near.toFixed(1) + ')' +
        '<br>확률이 만점에 붙은 뒤에도 판별기 안쪽 점수(로짓)를 더 키우는 쪽, 곧 판별기의 경계에서 점점 멀리 걸어가 얼굴이 무너집니다. 재는 것이 목표가 되면 망가집니다 — 사람이 가끔 직접 봐야 합니다.'; }
    rng(g.ctl, '걸음 수', 0, 30, 1, steps, function (x) { steps = x; draw(); }); rng(g.ctl, '걸음 크기', 0.5, 3, 0.5, size, function (x) { size = x; draw(); }); draw();
  };
  /* 7부: 너무 멀리 가지 않기 */
  S.g3_kl = function (host) {
    var g = scaffold(host, '보상 = log(판별기 점수) − λ × 원래 얼굴에서 멀어진 거리'), lam = 0, steps = 20;
    function draw() { var st = Z[nthOf('moa', 2)], res = paint(st, 0, steps, 0.5, 0, 1, function (z) { return Math.log(probs(z)[0] + 1e-12) - lam * dist(z, st); }), zf = res.path[res.path.length - 1], p = probs(zf)[0];
      g.sp.items = bg(0.35); g.sp.extras = function (api, layer) { if (layer === 'front') { for (var k = 1; k < res.path.length; k++) api.line(to3(res.path[k - 1]), to3(res.path[k]), { stroke: '#0f8f84', 'stroke-width': 2 }); api.flag(to3(st), '#9aa5b1'); api.flag(to3(zf), '#0f8f84'); } }; g.sp.render();
      g.grid.innerHTML = ''; figc(g.grid, face(st, 88), '원래(모아)'); figc(g.grid, face(zf, 88), 'λ = ' + lam + ' · ' + pct(p));
      g.out.innerHTML = 'λ = <b>' + lam + '</b> → 하루 점수 ' + pct(p) + ' · 원래에서 ' + dist(zf, st).toFixed(1) + ' 떨어짐 · 실제 얼굴까지 ' + nearReal(zf).toFixed(1) +
        '<br>λ가 0이면 해킹(6부), 너무 크면 거의 고치지 않습니다. 큰 모델을 사람 선호로 다듬을 때도 원래 모델에서 너무 멀어지지 않게 같은 벌점을 둡니다(KL 벌점). 화가 혼자서는 기획을 못 합니다 — 생성 4로.'; }
    rng(g.ctl, 'λ(벌점 세기)', 0, 3, 0.1, lam, function (x) { lam = x; draw(); }); draw();
  };
  /* 연습장 */
  S.g3_bench = function (host) {
    var wrap = el('div', null, 'bench'); host.appendChild(wrap); var done = {};
    function board(title, goal, color) { var b = el('section', null, 'wb ' + color); b.appendChild(el('h3', title)); b.appendChild(el('p', goal, 'goal')); var ctl = el('div', null, 'ctl'), gr = el('div', null, 'grid'), out = el('div', null, 'out'); b.appendChild(ctl); b.appendChild(gr); b.appendChild(out); wrap.appendChild(b); return { ctl: ctl, out: out, b: b, gr: gr }; }
    function pass(key, ok, out, msg) { if (ok) done[key] = 1; else delete done[key]; out.innerHTML += '<br>' + (ok ? '<b class="pass">합격</b> ' : '<b class="fail">아직</b> ') + msg; var m = document.getElementById('bench-sum'); if (m) m.textContent = Object.keys(done).length + '/4'; }
    /* 1 고치기 연습대 */
    var A = board('1. 고치기 연습대', '시아 얼굴에서 출발해, 직접 고른 다섯 걸음 안에 "하루" 점수를 90% 이상으로', 'blue'), stA = Z[nthOf('sia', 3)], zA = stA.slice(), used = 0;
    function drawA() { A.gr.innerHTML = ''; A.gr.appendChild(face(zA, 80)); var p = probs(zA)[0]; var pp = probs(zA), mg = Math.log(pp[0] + 1e-300) - Math.log(Math.max(pp[1], pp[2], pp[3]) + 1e-300); A.out.innerHTML = '쓴 걸음 ' + used + '/5 · 하루 점수 <b>' + pct(p) + '</b> · 하루 쪽 여유 ' + mg.toFixed(2) + ' (0보다 크면 하루가 1등, 클수록 좋음)'; pass('a', used > 0 && used <= 5 && p >= 0.9, A.out, '기준: 5걸음 안에 90% 이상'); }
    var selA = sel(A.ctl, '고칠 축', [0, 1, 2, 3, 4, 5, 6, 7].map(function (j) { return [j, '축 ' + (j + 1)]; }), 0, function () {});
    btn(A.ctl, '+ 한 걸음', function () { if (used < 5) { zA[+selA.value] += SD[+selA.value]; used++; drawA(); } }); btn(A.ctl, '− 한 걸음', function () { if (used < 5) { zA[+selA.value] -= SD[+selA.value]; used++; drawA(); } }); btn(A.ctl, '처음부터', function () { zA = stA.slice(); used = 0; drawA(); }); drawA();
    /* 2 탐험 데스크 */
    var Bb = board('2. 탐험 데스크', 'ε를 골라, 25번 고치기에서 하루 점수를 평균 65% 이상 올리기(씨앗 다섯 개) — 예산이 짧을 때 탐험은 득일까 실일까', 'blue'), eB = 0, tB = false;
    function drawB() { var s = 0; for (var sd = 1; sd <= 5; sd++) s += probs(banditPaint(eB, 25, sd, 0, nthOf('sia', 5)).z)[0]; s /= 5; Bb.out.innerHTML = 'ε = ' + eB + ' → 평균 하루 점수 <b>' + pct(s) + '</b>'; pass('b', tB && s >= 0.65, Bb.out, '기준: 65% 이상'); }
    rng(Bb.ctl, 'ε', 0, 1, 0.05, 0, function (x) { eB = x; tB = true; drawB(); }); drawB();
    /* 3 보상 설계대 */
    var C = board('3. 보상 설계대', '해킹된 얼굴 세 장(점수만 쫓아 20걸음)이 정직한 얼굴 세 장보다 모두 낮은 보상을 받게 무게를 정하기', 'blue'), lamC = 0, muC = 0, tC = false;
    var HACK = [0, 1, 2].map(function (k) { var st = Z[nthOf('moa', 2 + k * 7)]; return paint(st, 0, 20, 1.5, 0, k + 1, function (z) { return G.clf.W[0].reduce(function (s, w, j) { return s + w * z[j]; }, 0); }).path[20]; });
    var HONEST = [0, 1, 2].map(function (k) { return Z[nthOf('haru', 4 + k * 9)]; });
    function rwC(z) { return probs(z)[0] - lamC * nearReal(z) / 10; }
    var NR_H = HACK.map(nearReal), NR_O = HONEST.map(nearReal);
    function rwFast(z, nr) { return probs(z)[0] - lamC * nr / 10; }
    function drawC() { C.gr.innerHTML = ''; var h = HACK.map(function (z, k) { return rwFast(z, NR_H[k]); }), o = HONEST.map(function (z, k) { return rwFast(z, NR_O[k]); });
      HACK.forEach(function (z, k) { figc(C.gr, face(z, 56), '해킹 ' + h[k].toFixed(2)); }); HONEST.forEach(function (z, k) { figc(C.gr, face(z, 56), '정직 ' + o[k].toFixed(2)); });
      var ok = Math.max.apply(null, h) < Math.min.apply(null, o); C.out.innerHTML = '보상 = 하루 점수 − λ × (가장 가까운 실제 얼굴까지 거리) ÷ 10'; pass('c', tC && ok, C.out, '기준: 해킹 세 장 모두 < 정직 세 장 모두'); }
    rng(C.ctl, 'λ', 0, 2, 0.05, 0, function (x) { lamC = x; tC = true; drawC(); }); drawC();
    /* 4 해킹 감시대 */
    var E = board('4. 해킹 감시대', '판별기 점수가 모두 95% 이상인 다섯 장 — 깨진 얼굴(실제 얼굴에서 먼 얼굴)을 모두 골라내기', 'blue'), tE = false;
    var CAND = [HACK[0], HONEST[0], HACK[1], HONEST[1], HACK[2]].map(function (z) { return { z: z, bad: nearReal(z) > 2 * G.real_near }; }), pick = [0, 0, 0, 0, 0];
    CAND.forEach(function (c, k) { var f = el('figure'); f.appendChild(face(c.z, 72)); f.appendChild(el('figcaption', '점수 ' + pct(probs(c.z)[0]))); var l = el('label'), cb = el('input'); cb.type = 'checkbox'; cb.addEventListener('change', function () { pick[k] = cb.checked ? 1 : 0; tE = true; drawE(); }); l.appendChild(cb); l.appendChild(document.createTextNode(' 깨짐')); f.appendChild(l); E.gr.appendChild(f); });
    function drawE() { var ok = CAND.filter(function (c, k) { return (pick[k] === 1) === c.bad; }).length; E.out.innerHTML = '맞게 판단한 그림 <b>' + ok + '/5</b>'; pass('d', tE && ok === 5, E.out, '기준: 5/5 (깨짐 = 가장 가까운 실제 얼굴까지 거리가 실제 얼굴끼리의 두 배 넘음)'); }
    drawE();
    wrap.insertBefore(el('p', '합격한 작업대: <b id="bench-sum">0/4</b>', 'small'), wrap.firstChild);
  };
  document.querySelectorAll('[data-scene]').forEach(function (h) { var f = S[h.dataset.scene]; if (f) f(h); });
})();
