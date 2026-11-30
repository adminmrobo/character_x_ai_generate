/* 생성편 1 · 얼굴 엔진과 3D 장면 — 연구실 얼굴 550장을 이름표 없이 배운 주성분 엔진(선형 오토인코더)으로 실제로 그린다. 새로 작성. */
(function () {
  var R = FACE_RAW, N = R.N, K = R.K, D = N * N * 3, n = R.n;
  function b64(s) { var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  var mu = b64(R.mean), q = new Int8Array(b64(R.comp).buffer), MEAN = new Float32Array(D), COMP = new Float32Array(K * D);
  for (var i = 0; i < D; i++) MEAN[i] = mu[i] / 255; for (var k = 0; k < K; k++) for (i = 0; i < D; i++) COMP[k * D + i] = q[k * D + i] * R.sc[k];
  var Z = R.codes, LAB = R.lab, WHO = { haru: ['하루', '#e86fa0'], sia: ['시아', '#2b2f3a'], moa: ['모아', '#c9a77a'], doctor: ['박사', '#0f8f84'] };
  var COL = ['#2458d6', '#e8590c', '#0f8f84', '#9c36b5', '#c9302c', '#b08900'];
  /* 엔진: 숫자 z(앞 k개)로 얼굴을 되살린다 */
  function decode(z, kk) { var o = new Float32Array(D), j, i; kk = Math.min(kk == null ? K : kk, K, z.length); for (i = 0; i < D; i++) o[i] = MEAN[i]; for (j = 0; j < kk; j++) { var c = z[j]; if (!c) continue; var b = j * D; for (i = 0; i < D; i++) o[i] += c * COMP[b + i]; } return o; }
  function toCanvas(px, size) { var cv = document.createElement('canvas'); cv.width = N; cv.height = N; var ctx = cv.getContext('2d'), im = ctx.createImageData(N, N);
    for (var p = 0; p < N * N; p++) { im.data[p * 4] = Math.max(0, Math.min(255, px[p * 3] * 255)); im.data[p * 4 + 1] = Math.max(0, Math.min(255, px[p * 3 + 1] * 255)); im.data[p * 4 + 2] = Math.max(0, Math.min(255, px[p * 3 + 2] * 255)); im.data[p * 4 + 3] = 255; }
    ctx.putImageData(im, 0, 0); if (size) { cv.style.width = size + 'px'; cv.style.height = size + 'px'; } return cv; }
  function faceURL(z, kk) { return toCanvas(decode(z, kk)).toDataURL(); }
  /* 3D 좌표: 앞 세 축, 배율 하나 */
  var lo = [9, 9, 9], hi = [-9, -9, -9]; Z.forEach(function (z) { for (var j = 0; j < 3; j++) { lo[j] = Math.min(lo[j], z[j]); hi[j] = Math.max(hi[j], z[j]); } });
  var SC = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]);
  function to3(z) { return [0, 1, 2].map(function (j) { return (z[j] - (lo[j] + hi[j]) / 2) / SC * 1.8; }); }
  function from3(p) { return [0, 1, 2].map(function (j) { return p[j] / 1.8 * SC + (lo[j] + hi[j]) / 2; }); }
  var P3 = Z.map(to3), CARD = '../../assets/faces/';
  var rc = Space3D.rng(5), CARDSET = {}; while (Object.keys(CARDSET).length < 150) CARDSET[Math.floor(rc() * n)] = 1;
  function el(tag, h, cls) { var e = document.createElement(tag); if (h != null) e.innerHTML = h; if (cls) e.className = cls; return e; }
  function scaffold(host, label) { var box = el('div'), ctl = el('div', null, 'ctl'), out = el('div', null, 'out'), grid = el('div', null, 'grid'); host.appendChild(box); host.appendChild(ctl); host.appendChild(out); host.appendChild(grid);
    return { sp: new Space3D(box, { axes: ['엔진 축 1', '엔진 축 2', '엔진 축 3'], label: label }), ctl: ctl, out: out, grid: grid }; }
  function btn(ctl, label, f) { var b = el('button', label); b.type = 'button'; b.addEventListener('click', f); ctl.appendChild(b); return b; }
  function sel(ctl, label, opts, v0, f) { var l = el('label', label + ' '), s = el('select'); opts.forEach(function (o) { var op = el('option', o[1]); op.value = o[0]; if (o[0] == v0) op.selected = true; s.appendChild(op); }); s.addEventListener('change', function () { f(s.value); }); l.appendChild(s); ctl.appendChild(l); return s; }
  function rng(ctl, label, a, b, step, v0, f) { var l = el('label', label + ' '), r = el('input'); r.type = 'range'; r.min = a; r.max = b; r.step = step; r.value = v0; r.addEventListener('input', function () { f(+r.value); }); l.appendChild(r); ctl.appendChild(l); return r; }
  function chk(ctl, label, f) { var l = el('label'), c = el('input'); c.type = 'checkbox'; c.addEventListener('change', function () { f(c.checked); }); l.appendChild(c); l.appendChild(document.createTextNode(' ' + label)); ctl.appendChild(l); return c; }
  function fig(grid, node, cap) { var f = el('figure'); f.appendChild(node); f.appendChild(el('figcaption', cap)); grid.appendChild(f); }
  function sq(a, b, d) { var s = 0; for (var j = 0; j < d; j++) s += (a[j] - b[j]) * (a[j] - b[j]); return s; }
  function kmeans(d, KK, seed) { var rr = Space3D.rng(seed || 9), cs = [Z[Math.floor(rr() * n)].slice(0, d)];
    while (cs.length < KK) { var Dd = Z.map(function (z) { return Math.min.apply(null, cs.map(function (c) { return sq(z, c, d); })); }), tot = Dd.reduce(function (a, b) { return a + b; }, 0), x = rr() * tot, k = 0; while ((x -= Dd[k]) > 0 && k < n - 1) k++; cs.push(Z[k].slice(0, d)); }
    var st = { cs: cs, it: 0 }; st.assign = function () { st.a = Z.map(function (z) { var b = 0, bd = 1e9; st.cs.forEach(function (c, k) { var v = sq(z, c, d); if (v < bd) { bd = v; b = k; } }); return b; }); };
    st.step = function () { var nx = st.cs.map(function (c, k) { var s = new Array(d).fill(0), m = 0; Z.forEach(function (z, i) { if (st.a[i] === k) { m++; for (var j = 0; j < d; j++) s[j] += z[j]; } }); return m ? s.map(function (v) { return v / m; }) : c; }), mv = nx.some(function (c, k) { return sq(c, st.cs[k], d) > 1e-10; }); st.cs = nx; st.assign(); st.it++; return mv; };
    st.assign(); return st; }
  function meanCode(idx) { var o = new Array(K).fill(0); idx.forEach(function (i) { for (var j = 0; j < K; j++) o[j] += Z[i][j] / idx.length; }); return o; }
  function hits(a, KK) { var h = 0; for (var k = 0; k < KK; k++) { var c = {}; a.forEach(function (x, i) { if (x === k) c[LAB[i]] = (c[LAB[i]] || 0) + 1; }); var m = 0; for (var w in c) m = Math.max(m, c[w]); h += m; } return h; }
  function items(color, o) { o = o || {}; return Z.map(function (z, i) { return { p: o.pos ? o.pos(i) : P3[i], img: CARD + R.name[i], card: o.card ? o.card(i) : !!CARDSET[i], color: color(i), r: 3, op: o.op ? o.op(i) : 0.85, ring: o.ring ? o.ring(i) : null }; }); }

  var S = {};
  /* 1부: 무리 평균 얼굴 */
  S.g1_cluster = function (host) {
    var g = scaffold(host, '얼굴 550장을 엔진이 배운 세 축에 놓고 이름표 없이 무리 짓기'), d = 3, KK = 4, km, name = false;
    function run() { km = kmeans(d, KK); for (var q = 0; q < 100 && km.step(); q++); draw(); }
    function draw() {
      g.sp.items = items(function (i) { return name ? WHO[LAB[i]][1] : COL[km.a[i]]; }); g.sp.render();
      g.grid.innerHTML = '';
      for (var k = 0; k < KK; k++) { var idx = []; km.a.forEach(function (x, i) { if (x === k) idx.push(i); }); if (!idx.length) continue;
        var cv = toCanvas(decode(meanCode(idx)), 96); cv.style.borderColor = COL[k]; fig(g.grid, cv, '무리 ' + (k + 1) + ' · ' + idx.length + '장'); }
      g.out.innerHTML = '엔진 축 <b>' + d + '개</b>로 무리 ' + KK + '개 · 실제 인물과 맞는 얼굴 <b>' + hits(km.a, KK) + '/' + n + '</b> · 반복 ' + km.it + '번' +
        '<br>아래 얼굴들은 원래 그림이 아닙니다. 무리에 든 얼굴들의 숫자를 평균 내어 엔진이 <b>새로 그린</b> 평균 얼굴입니다. 비지도학습이 처음 그린 그림입니다.';
    }
    sel(g.ctl, '쓰는 축', [['3', '3개'], ['8', '8개'], ['16', '16개'], ['32', '32개']], 3, function (v) { d = +v; run(); });
    sel(g.ctl, '무리 수', [['3', '3'], ['4', '4'], ['5', '5'], ['6', '6']], 4, function (v) { KK = +v; run(); });
    chk(g.ctl, '이름표 색으로 보기', function (c) { name = c; draw(); });
    run();
  };
  /* 2부: 줄였다 되살리기 */
  S.g1_recon = function (host) {
    var g = scaffold(host, '얼굴 한 장을 숫자 k개로 줄였다 되살리기'), idx = 0, kk = 8, KS = R.err_k;
    function draw() {
      g.sp.items = items(function (i) { return i === idx ? '#e8590c' : '#c3cbd3'; }, { card: function (i) { return i === idx || !!CARDSET[i]; }, ring: function (i) { return i === idx ? '#e8590c' : null; }, op: function (i) { return i === idx ? 1 : 0.4; } }); g.sp.render();
      g.grid.innerHTML = ''; var im = el('img'); im.src = CARD + R.name[idx]; fig(g.grid, im, '원래 그림');
      KS.slice(1).forEach(function (k) { var cv = toCanvas(decode(Z[idx], k), 96); if (k === kk) cv.style.borderColor = '#e8590c'; fig(g.grid, cv, '숫자 ' + k + '개 · 차이 ' + R.err[idx][KS.indexOf(k)]); });
      g.out.innerHTML = '얼굴 #' + (idx + 1) + '(' + WHO[LAB[idx]][0] + ') · 그림 한 장 = 숫자 <b>' + D + '개</b> → 숫자 <b>' + kk + '개</b>로 줄였다 되살림 · 원래 그림과의 평균 차이 <b>' + R.err[idx][KS.indexOf(kk)] + '</b>(0~1)' +
        '<br>숫자가 적으면 평균 얼굴에 가깝고, 늘릴수록 그 사람의 머리 모양과 색이 돌아옵니다. 앞 32개 축이 담는 퍼짐은 <b>' + Math.round(R.ev.reduce(function (a, b) { return a + b; }, 0) * 100) + '%</b>입니다.';
    }
    rng(g.ctl, '얼굴 번호', 0, n - 1, 1, 0, function (v) { idx = v; draw(); });
    sel(g.ctl, '쓰는 숫자', KS.slice(1).map(function (k) { return [k, k + '개']; }), 8, function (v) { kk = +v; draw(); });
    draw();
  };
  /* 3부: 축 움직이기 */
  S.g1_axes = function (host) {
    var g = scaffold(host, '엔진이 찾은 축 세 개를 움직여 얼굴 그리기'), v = [0, 0, 0], sd = [0, 1, 2].map(function (j) { var m = 0, s = 0; Z.forEach(function (z) { m += z[j] / n; }); Z.forEach(function (z) { s += (z[j] - m) * (z[j] - m) / n; }); return Math.sqrt(s); });
    function code() { var z = new Array(K).fill(0); for (var j = 0; j < 3; j++) z[j] = v[j] * sd[j]; return z; }
    function draw() {
      var z = code(), p = to3(z);
      g.sp.items = items(function (i) { return WHO[LAB[i]][1]; }, { op: function () { return 0.35; } });
      g.sp.extras = function (api, layer) { if (layer === 'front') { api.flag(p, '#e8590c'); api.line(p, [p[0], -1, p[2]], { stroke: '#e8590c', 'stroke-dasharray': '3 3' }); } }; g.sp.render();
      g.grid.innerHTML = ''; fig(g.grid, toCanvas(decode(z), 120), '지금 자리의 얼굴');
      [-2, 2].forEach(function (s) { [0, 1, 2].forEach(function (j) { var zz = new Array(K).fill(0); zz[j] = s * sd[j]; fig(g.grid, toCanvas(decode(zz), 96), '축 ' + (j + 1) + ' ' + (s > 0 ? '+' : '−') + '2'); }); });
      g.out.innerHTML = '축 1 <b>' + v[0] + '</b> · 축 2 <b>' + v[1] + '</b> · 축 3 <b>' + v[2] + '</b>(표준편차 단위) — 지도 위 주황 마름모 자리의 숫자를 엔진이 얼굴로 그립니다.' +
        '<br>앞 세 축이 담는 퍼짐: ' + R.ev.slice(0, 3).map(function (e) { return Math.round(e * 100) + '%'; }).join(' · ') + '. 축의 뜻은 엔진이 붙인 것이 아니라, 축 끝의 얼굴을 보고 사람이 읽은 것입니다.';
    }
    [0, 1, 2].forEach(function (j) { rng(g.ctl, '축 ' + (j + 1), -3, 3, 0.25, 0, function (x) { v[j] = x; draw(); }); });
    draw();
  };
  /* 4부: 보간 */
  S.g1_lerp = function (host) {
    var g = scaffold(host, '두 인물의 평균 얼굴 사이를 잇는 길'), A = 'haru', B = 'moa', t = 0.5;
    function cm(w) { var idx = []; LAB.forEach(function (l, i) { if (l === w) idx.push(i); }); return meanCode(idx); }
    function draw() {
      var a = cm(A), b = cm(B), z = a.map(function (x, j) { return x + (b[j] - x) * t; }), pa = to3(a), pb = to3(b), pz = to3(z);
      g.sp.items = items(function (i) { return LAB[i] === A || LAB[i] === B ? WHO[LAB[i]][1] : '#dfe4ea'; }, { op: function (i) { return LAB[i] === A || LAB[i] === B ? 0.7 : 0.15; } });
      g.sp.extras = function (api, layer) { if (layer === 'front') { api.line(pa, pb, { stroke: '#e8590c', 'stroke-width': 3 }); api.flag(pz, '#e8590c'); } }; g.sp.render();
      g.grid.innerHTML = ''; for (var s = 0; s <= 6; s++) { var u = s / 6, zz = a.map(function (x, j) { return x + (b[j] - x) * u; }); var cv = toCanvas(decode(zz), 96); if (Math.abs(u - t) < 0.084) cv.style.borderColor = '#e8590c'; fig(g.grid, cv, 't = ' + u.toFixed(2)); }
      g.out.innerHTML = WHO[A][0] + ' 평균 얼굴 → ' + WHO[B][0] + ' 평균 얼굴, t = <b>' + t.toFixed(2) + '</b> · 식: A + t × (B − A)' +
        '<br>길 위의 얼굴은 학습한 그림에 없던 얼굴입니다. 나이 주제(5년 전·10년 전)는 같은 방식으로 \'나이 축\'을 따라 걷습니다(나이대 그림을 받은 뒤 채움).';
    }
    var opts = Object.keys(WHO).map(function (w) { return [w, WHO[w][0]]; });
    sel(g.ctl, '출발', opts, A, function (v) { A = v; draw(); }); sel(g.ctl, '도착', opts, B, function (v) { B = v; draw(); });
    rng(g.ctl, 't', 0, 1, 0.05, 0.5, function (x) { t = x; draw(); }); draw();
  };
  /* 5부: 함께 따라오는 것(준비 중) */
  S.g1_assoc = function (host) {
    var g = scaffold(host, '인물별 색으로 칠한 얼굴 지도');
    g.sp.items = items(function (i) { return WHO[LAB[i]][1]; }); g.sp.render();
    g.out.innerHTML = '메이드 머리띠·리본처럼 함께 나오는 특징이 엔진 축에 묶여 있는지 보는 실험은 확인 뒤 채웁니다.';
  };
  /* 6부: 튀는 얼굴 */
  S.g1_odd = function (host) {
    var g = scaffold(host, '잘 되살아나지 않는 얼굴 찾기'), last = R.err_k.length - 1;
    var order = Z.map(function (z, i) { return i; }).sort(function (a, b) { return R.err[b][last] - R.err[a][last]; }), top = {}; order.slice(0, 12).forEach(function (i) { top[i] = 1; });
    var es = Z.map(function (z, i) { return R.err[i][last]; }), emin = Math.min.apply(null, es), emax = Math.max.apply(null, es);
    g.sp.items = items(function (i) { var t = (es[i] - emin) / (emax - emin); return 'rgb(' + Math.round(36 + t * 165) + ',' + Math.round(88 - t * 40) + ',' + Math.round(214 - t * 170) + ')'; }, { card: function (i) { return !!top[i]; }, ring: function (i) { return top[i] ? '#c9302c' : null; } });
    g.sp.render();
    order.slice(0, 12).forEach(function (i) { var im = el('img'); im.src = CARD + R.name[i]; fig(g.grid, im, '#' + (i + 1) + ' · ' + es[i]); });
    g.out.innerHTML = '숫자 32개로 되살렸을 때 원래 그림과 가장 많이 다른 12장입니다(붉은 테두리). 가장 위에는 얼굴 검출기가 리본·옷자락·효과를 얼굴로 잘못 자른 그림이 올라옵니다 — 자료의 실수를 엔진이 찾아낸 것입니다.<br>그다음은 안전모·옆모습처럼 엔진이 덜 본 모양입니다. 지울지(실수) 살릴지(연출)는 사람이 정합니다.';
  };
  /* 7부: 빈 자리에서 새 얼굴 */
  S.g1_new = function (host) {
    var g = scaffold(host, '얼굴이 드문 빈 자리를 찾아 새 얼굴 초안 그리기'), bw = 0.18, cand = null;
    function dens(p) { var s = 0; P3.forEach(function (q) { var d2 = sq(p, q, 3); s += Math.exp(-d2 / (2 * bw * bw)); }); return s / n; }
    function nearest(p) { var m = 9; P3.forEach(function (q) { m = Math.min(m, Math.sqrt(sq(p, q, 3))); }); return m; }
    function search() { var best = null; for (var x = -0.8; x <= 0.81; x += 0.1) for (var y = -0.8; y <= 0.81; y += 0.1) for (var z = -0.8; z <= 0.81; z += 0.1) {
        var p = [x, y, z], nn = nearest(p); if (nn < 0.12 || nn > 0.3) continue; var dv = dens(p); if (!best || dv < best.d) best = { p: p, d: dv, nn: nn }; } return best; }
    function draw() {
      g.sp.items = items(function (i) { return WHO[LAB[i]][1]; }, { op: function () { return 0.5; } });
      g.sp.extras = function (api, layer) { if (layer === 'front' && cand) { api.flag(cand.p, '#e8590c'); api.line(cand.p, [cand.p[0], -1, cand.p[2]], { stroke: '#e8590c', 'stroke-dasharray': '3 3' }); } }; g.sp.render();
      g.grid.innerHTML = '';
      if (cand) { var z = from3(cand.p).concat(new Array(K - 3).fill(0)); fig(g.grid, toCanvas(decode(z), 120), '빈 자리의 새 얼굴 초안');
        g.out.innerHTML = '빈 자리 좌표 (' + cand.p.map(function (v) { return v.toFixed(1); }).join(', ') + ') · 밀도 <b>' + cand.d.toFixed(3) + '</b> · 가장 가까운 얼굴과 거리 <b>' + cand.nn.toFixed(2) + '</b>' +
          '<br>엔진은 흔한 곳에서 그림을 뽑습니다. 드문 자리를 고른 것은 사람의 설계 결정입니다. 이 흐릿한 초안을 공고 문장으로 옮겨 완성 그림은 큰 생성 도구로 만듭니다.'; }
      else g.out.innerHTML = '<b>‘빈 자리 찾기’</b>를 누르면 얼굴이 드문 곳 가운데 너무 외지지 않은 자리를 고릅니다(가장 가까운 얼굴과 0.12~0.30).';
    }
    btn(g.ctl, '빈 자리 찾기', function () { cand = search(); draw(); }); draw();
  };
  document.querySelectorAll('[data-scene]').forEach(function (h) { var f = S[h.dataset.scene]; if (f) f(h); });
})();
