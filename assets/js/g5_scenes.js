/* 생성편 5 · 자기 개선 — 자기 그림만 되먹이면(시리즈 결말). 새로 작성. 자료: FACE_RAW(얼굴 엔진), G2(판별기), G5(빌드 때 돌린 세대 실험), RULE_DATA(조립 엔진) */
(function () {
  var R = FACE_RAW, N = R.N, K = R.K, DIM = N * N * 3, n = R.n, G = G2, E = G5;
  var KO = { haru: '하루', sia: '시아', moa: '모아', doctor: '박사' }, COL = { haru: '#e86fa0', sia: '#2b2f3a', moa: '#c9a77a', doctor: '#0f8f84' }, NM = ['haru', 'sia', 'moa', 'doctor'];
  function b64(s) { var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  var mu = b64(R.mean), q = new Int8Array(b64(R.comp).buffer), MEAN = new Float32Array(DIM), COMP = new Float32Array(K * DIM);
  for (var i = 0; i < DIM; i++) MEAN[i] = mu[i] / 255; for (var k = 0; k < K; k++) for (i = 0; i < DIM; i++) COMP[k * DIM + i] = q[k * DIM + i] * R.sc[k];
  var Z = R.codes, LAB = R.lab;
  function decode(z) { var o = new Float32Array(DIM); for (var i = 0; i < DIM; i++) o[i] = MEAN[i]; for (var j = 0; j < K; j++) { var c = z[j]; if (!c) continue; var b = j * DIM; for (i = 0; i < DIM; i++) o[i] += c * COMP[b + i]; } return o; }
  function toCanvas(px, size) { var cv = document.createElement('canvas'); cv.width = N; cv.height = N; var ctx = cv.getContext('2d'), im = ctx.createImageData(N, N);
    for (var p = 0; p < N * N; p++) { for (var c = 0; c < 3; c++) im.data[p * 4 + c] = Math.max(0, Math.min(255, px[p * 3 + c] * 255)); im.data[p * 4 + 3] = 255; } ctx.putImageData(im, 0, 0); if (size) { cv.style.width = size + 'px'; cv.style.height = size + 'px'; } return cv; }
  function face(z, size) { return toCanvas(decode(z), size || 72); }
  var lo = [9, 9, 9], hi = [-9, -9, -9]; Z.forEach(function (z) { for (var j = 0; j < 3; j++) { lo[j] = Math.min(lo[j], z[j]); hi[j] = Math.max(hi[j], z[j]); } });
  var SC = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]);
  function to3(z) { return [0, 1, 2].map(function (j) { return (z[j] - (lo[j] + hi[j]) / 2) / SC * 1.8; }); }
  var P3 = Z.map(to3);
  function el(t, h, c) { var e = document.createElement(t); if (h != null) e.innerHTML = h; if (c) e.className = c; return e; }
  function scaffold(host, label, axes) { var box = el('div'), ctl = el('div', null, 'ctl'), out = el('div', null, 'out'), grid = el('div', null, 'grid'); host.appendChild(box); host.appendChild(ctl); host.appendChild(out); host.appendChild(grid);
    return { sp: new Space3D(box, { axes: axes || ['엔진 축 1', '엔진 축 2', '엔진 축 3'], label: label }), ctl: ctl, out: out, grid: grid }; }
  function btn(ctl, label, f) { var b = el('button', label); b.type = 'button'; b.addEventListener('click', f); ctl.appendChild(b); return b; }
  function sel(ctl, label, opts, v0, f) { var l = el('label', label + ' '), s = el('select'); opts.forEach(function (o) { var op = el('option', o[1]); op.value = o[0]; if (String(o[0]) === String(v0)) op.selected = true; s.appendChild(op); }); s.addEventListener('change', function () { f(s.value); }); l.appendChild(s); ctl.appendChild(l); return s; }
  function rng(ctl, label, a, b, step, v0, f) { var l = el('label', label + ' '), r = el('input'), v = el('b', String(v0)); r.type = 'range'; r.min = a; r.max = b; r.step = step; r.value = v0; r.addEventListener('input', function () { v.textContent = r.value; f(+r.value); }); l.appendChild(r); l.appendChild(v); ctl.appendChild(l); return r; }
  function figc(grid, node, cap) { var f = el('figure'); f.appendChild(node); f.appendChild(el('figcaption', cap)); grid.appendChild(f); }
  function pct(x) { return (x * 100).toFixed(1) + '%'; }
  function mrng(seed) { var a = (seed * 2654435761) >>> 0; return function () { a = (a + 0x6D2B79F5) >>> 0; var t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function gauss(r) { var u = Math.max(1e-12, r()), v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
  function curveSvg(series, w, h, ymin, ymax, mark) { var s = '<svg viewBox="0 0 ' + w + ' ' + h + '" style="width:100%;max-width:' + w + 'px;background:#fff">', mx = series[0].v.length - 1;
    function X(k) { return 34 + k / mx * (w - 44); } function Yy(v) { return h - 22 - (Math.min(ymax, Math.max(ymin, v)) - ymin) / (ymax - ymin) * (h - 34); }
    for (var k = 0; k <= mx; k += (mx > 12 ? 4 : 2)) s += '<text x="' + (X(k) - 3) + '" y="' + (h - 6) + '" font-size="10">' + k + '</text>';
    s += '<text x="0" y="12" font-size="10">' + ymax + '</text><text x="0" y="' + (h - 22) + '" font-size="10">' + ymin + '</text><line x1="34" y1="' + (h - 22) + '" x2="' + (w - 10) + '" y2="' + (h - 22) + '" stroke="#9aa5b1"/>';
    if (mark != null) s += '<line x1="' + X(mark) + '" y1="6" x2="' + X(mark) + '" y2="' + (h - 22) + '" stroke="#e8590c" stroke-dasharray="3 3"/>';
    series.forEach(function (sr) { s += '<polyline fill="none" stroke="' + sr.c + '" stroke-width="2.5"' + (sr.d ? ' stroke-dasharray="5 4"' : '') + ' points="' + sr.v.map(function (v, k) { return X(k).toFixed(1) + ',' + Yy(v).toFixed(1); }).join(' ') + '"/>'; });
    return s + '</svg><div class="small">' + series.map(function (sr) { return '<span style="color:' + sr.c + '">■</span> ' + sr.name; }).join(' · ') + ' (가로: 세대)</div>'; }
  function cloud(sp, pts, col) { sp.items = P3.map(function (p, i) { return { p: p, card: false, color: '#c3cbd3', r: 2, op: 0.25 }; }).concat(pts.map(function (p) { return { p: p, card: false, color: col || '#e8590c', r: 3, op: 0.85 }; }));
    sp.extras = function (api, layer) { if (layer === 'front') api.flag(E.noeul, '#7a4fb5'); }; sp.render(); }
  function shareTxt(sh) { return NM.map(function (c, k) { return KO[c] + ' ' + pct(sh[k]); }).join(' · '); }
  function spreadAt(v) { for (var k = 0; k < v.length; k++) if (v[k] < 0.8) return k; return -1; }
  var KEEPOPT = E.keeps.map(function (k) { return [k, k === 1 ? '전부 남김(고르지 않음)' : '그럴듯한 ' + Math.round(k * 100) + '%만 남김']; });
  var S = {};

  /* 1부: 자기 결과로 배우기 */
  S.g5_self = function (host) {
    var g = scaffold(host, '회색 = 실제 얼굴 550장, 주황 = 그 세대 엔진이 배운 자료(얼굴 110장 표시), 보라 깃발 = 노을 자리'), kp = '0.5', gen = 0;
    function draw() { var R = E.sweep[kp], A = R.avg[gen]; cloud(g.sp, R.pts[gen]); g.grid.innerHTML = ''; R.faces[gen].forEach(function (z, k) { figc(g.grid, face(z, 64), gen + '세대 ' + (k + 1)); });
      g.out.innerHTML = '고르는 기준: ' + KEEPOPT.filter(function (o) { return String(o[0]) === kp; })[0][1] + ' · <b>' + gen + '세대</b> → 퍼짐 <b>' + pct(A.spread) + '</b>(0세대 = 100%) · 판별기 확신 평균 ' + A.conf.toFixed(3) + ' · 실제 얼굴까지 평균 ' + A.nreal.toFixed(2) + '<br>판별기가 본 인물 비율: ' + shareTxt(A.share) + ' · 노을 자리 근처 얼굴 ' + A.noeul + '장'; }
    sel(g.ctl, '고르는 기준', KEEPOPT, kp, function (v) { kp = v; draw(); }); rng(g.ctl, '세대', 0, 20, 1, 0, function (x) { gen = x; draw(); }); draw();
  };
  /* 2부: 규칙을 스스로 고치기 */
  S.g5_rules = function (host) {
    var g = scaffold(host, '점검표: 깨짐 없음 · 누구인지 분명 · 밝기 범위 — 자주 걸리는 항목(30% 넘게)을 스스로 뺀다'), gen = 0;
    function draw() { var C = E.checklist, h = C[gen]; g.sp.items = []; g.sp.render();
      g.grid.innerHTML = '<div style="width:100%">' + curveSvg([{ name: '스스로 고친 점검표로 본 통과율', c: '#e8590c', v: C.map(function (x) { return x.own; }) }, { name: '처음 점검표(세 항목)로 본 통과율', c: '#2f9e44', v: C.map(function (x) { return x.full; }), d: 1 }], 560, 200, 0, 1, gen) + '</div>';
      g.out.innerHTML = gen + '세대 점검표: <b>' + h.active.join(' · ') + '</b> (' + h.active.length + '항목) · 스스로 본 통과율 <b>' + pct(h.own) + '</b> · 처음 점검표로 본 통과율 <b>' + pct(h.full) + '</b><br>항목별로 걸린 비율: 깨짐 ' + pct(h.fail[0]) + ' · 누구인지 분명하지 않음 ' + pct(h.fail[1]) + ' · 밝기 벗어남 ' + pct(h.fail[2]); }
    rng(g.ctl, '세대', 0, 20, 1, 0, function (x) { gen = x; draw(); }); draw();
  };
  /* 3부: 경로 의존 — 폴리아 항아리 */
  S.g5_urn = function (host) {
    var g = scaffold(host, '빨강 1 · 파랑 1에서 시작. 뽑은 색의 공을 하나 더 넣는다 — 여러 번 처음부터 해 본다'), seed = 1;
    function runUrn(sd, steps) { var r = mrng(sd), red = 1, blue = 1, path = [0.5]; for (var t = 0; t < steps; t++) { if (r() < red / (red + blue)) red++; else blue++; path.push(red / (red + blue)); } return path; }
    function draw() { var cols = ['#c9302c', '#e8590c', '#b08900', '#2f9e44', '#2458d6', '#7a4fb5'], ser = [], fin = []; for (var k = 0; k < 6; k++) { var p = runUrn(seed * 10 + k, 200); ser.push({ name: '항아리 ' + (k + 1), c: cols[k], v: p }); fin.push(p[200]); }
      g.sp.items = []; g.sp.render(); g.grid.innerHTML = '<div style="width:100%">' + curveSvg(ser, 560, 210, 0, 1).replace('(가로: 세대)', '(가로: 뽑은 횟수, 세로: 빨강 비율)') + '</div>';
      var sd = E.seeds.map(function (s) { var k = s.indexOf(Math.max.apply(null, s)); return KO[NM[k]]; });
      g.out.innerHTML = '첫 번에 빨강을 뽑으면 다음 빨강 확률 = 2/3(빨강 2 · 파랑 1). 같은 출발에서 200번 뒤 빨강 비율: <b>' + fin.map(function (x) { return pct(x); }).join(' · ') + '</b> — 처음의 우연이 끝을 정하고, 굳은 뒤에는 잘 바뀌지 않습니다.' +
        '<br>얼굴 엔진(그럴듯한 50%만 남김)은 씨앗 8개 모두 20세대 뒤 ' + sd.join(' · ') + '로 굳었습니다 — 이 엔진에서는 처음의 우연보다 자료의 모양(시아 얼굴이 가장 촘촘한 무리)이 결말을 정했습니다.'; }
    btn(g.ctl, '다른 우연으로 다시', function () { seed++; draw(); }); draw();
  };
  /* 4부: 퍼짐이 오그라든다 */
  S.g5_spread = function (host) {
    var g = scaffold(host, '단순 모형: 표본 10개로 퍼짐(분산)을 다시 재는 일을 세대마다 되풀이'), nS = 10;
    function draw() { var r = mrng(7), runs = 2000, T = 20, sum = new Array(T + 1).fill(0), one = null;
      for (var k = 0; k < runs; k++) { var m = 0, v = 1, path = [1]; for (var t = 0; t < T; t++) { var xs = []; for (var i = 0; i < nS; i++) xs.push(m + Math.sqrt(v) * gauss(r)); var mm = xs.reduce(function (a, b) { return a + b; }, 0) / nS; v = xs.reduce(function (a, b) { return a + (b - mm) * (b - mm); }, 0) / nS; m = mm; path.push(v); }
        path.forEach(function (x, t) { sum[t] += x; }); if (!one) one = path; }
      var avg = sum.map(function (x) { return x / runs; }), theory = avg.map(function (_, t) { return Math.pow((nS - 1) / nS, t); }), eng = E.sweep['0.5'].avg.map(function (a) { return a.spread * a.spread; });
      g.sp.items = []; g.sp.render();
      g.grid.innerHTML = '<div style="width:100%">' + curveSvg([{ name: '단순 모형 평균(' + runs + '번)', c: '#2458d6', v: avg }, { name: '계산값 ' + (nS - 1) + '/' + nS + '의 세대 제곱', c: '#2f9e44', v: theory, d: 1 }, { name: '한 번 해 본 길', c: '#9aa5b1', v: one }, { name: '얼굴 엔진(그럴듯한 50%) 퍼짐의 제곱', c: '#e8590c', v: eng }], 560, 220, 0, 1.2) + '</div>';
      g.out.innerHTML = '표본 ' + nS + '개로 다시 재면 평균적으로 한 세대에 ' + (nS - 1) + '/' + nS + '배 → 10세대 뒤 <b>' + Math.pow((nS - 1) / nS, 10).toFixed(3) + '</b>배(모의 평균 ' + avg[10].toFixed(3) + '), 20세대 뒤 ' + Math.pow((nS - 1) / nS, 20).toFixed(3) + '배.' +
        '<br>얼굴 엔진은 단순 모형과 다르게 움직입니다: 그럴듯한 얼굴만 남기면 2세대까지는 퍼짐이 ' + pct(E.sweep['0.5'].avg[2].spread) + '로 거의 그대로였다가 4세대에 ' + pct(E.sweep['0.5'].avg[4].spread) + '로 크게 줄고, 그 뒤 천천히 줄어 20세대 뒤 ' + pct(E.sweep['0.5'].avg[20].spread) + '. 드문 얼굴(박사 ' + pct(E.sweep['0.5'].avg[0].share[3]) + ' → ' + pct(E.sweep['0.5'].avg[20].share[3]) + ')부터 사라집니다.'; }
    rng(g.ctl, '표본 수', 3, 50, 1, nS, function (x) { nS = x; draw(); }); draw();
  };
  /* 5부: 0편으로 돌아오다 */
  S.g5_back = function (host) {
    var g = scaffold(host, '굳은 엔진(20세대)이 그리는 얼굴과 생성 0의 조립 얼굴을 나란히');
    function draw() { var R = E.sweep['0.5']; cloud(g.sp, R.pts[20]); g.grid.innerHTML = '';
      R.faces[20].slice(0, 4).forEach(function (z, k) { figc(g.grid, face(z, 72), '굳은 엔진 ' + (k + 1)); });
      ['sia', 'haru', 'moa'].forEach(function (c) { var rc = RuleCore.D.recipes[c]; figc(g.grid, RuleCore.toCanvas(RuleCore.assemble(rc), 72), '생성 0 조립: ' + KO[c]); });
      var A = R.avg[20]; g.out.innerHTML = '굳은 엔진은 판별기가 보기에 ' + shareTxt(A.share) + ' — 거의 한 가지 얼굴만 그립니다(퍼짐 ' + pct(A.spread) + '). 생성 0의 조립 엔진이 부품표 몇 줄로 같은 얼굴을 찍어 내던 것과 닮았습니다.' +
        '<br>빠진 것: 드문 얼굴(박사 0%), 노을 자리(근처 얼굴 ' + A.noeul + '장), 그리고 \'다음에 무엇을 그릴까\'라는 질문.'; }
    draw();
  };
  /* 6부: 다시 넓히기 */
  function pkey(fr, hu, ex) { return fr + '_' + hu + '_' + ex; }
  S.g5_fix = function (host) {
    var g = scaffold(host, '그럴듯한 50%만 남기는 조건 · 20세대 뒤 — 처방을 켜면'), fr = 0, hu = 0, ex = 0;
    function draw() { var P = E.presc[pkey(fr, hu, ex)], base = E.presc[pkey(0, 0, 0)], A = P.avg[20]; cloud(g.sp, P.pts, '#2f9e44'); g.grid.innerHTML = ''; P.faces.forEach(function (z, k) { figc(g.grid, face(z, 64), '20세대 ' + (k + 1)); });
      g.grid.insertAdjacentHTML('afterbegin', '<div style="width:100%">' + curveSvg([{ name: '처방 퍼짐', c: '#2f9e44', v: P.avg.map(function (a) { return a.spread; }) }, { name: '처방 없음 퍼짐', c: '#9aa5b1', v: base.avg.map(function (a) { return a.spread; }), d: 1 }], 560, 180, 0, 1.2) + '</div>');
      g.out.innerHTML = '새 자료 ' + Math.round(fr * 100) + '% · 사람이 드문 얼굴도 고르기 ' + Math.round(hu * 100) + '% · 빈 곳 탐험 ' + Math.round(ex * 100) + '% → 20세대 뒤 퍼짐 <b>' + pct(A.spread) + '</b>(처방 없음 ' + pct(base.avg[20].spread) + ') · 박사 비율 <b>' + pct(A.share[3]) + '</b> · 노을 자리 근처 얼굴 <b>' + A.noeul + '</b>장<br>인물 비율: ' + shareTxt(A.share); }
    sel(g.ctl, '새 자료 섞기', E.fresh.map(function (v) { return [v, Math.round(v * 100) + '%']; }), 0, function (v) { fr = +v; draw(); });
    sel(g.ctl, '사람이 고르기', E.human.map(function (v) { return [v, v ? '드문 얼굴 20%' : '끔']; }), 0, function (v) { hu = +v; draw(); });
    sel(g.ctl, '빈 곳 탐험', E.explore.map(function (v) { return [v, v ? '노을 자리 5%' : '끔']; }), 0, function (v) { ex = +v; draw(); }); draw();
  };
  /* 7부: 매번의 고민 — 분류 5와 한 화면 */
  S.g5_end = function (host) {
    var g = scaffold(host, '두 트랙의 결말 — 자기 판정만 믿은 판별기와 자기 그림만 먹은 엔진, 그리고 처방');
    function draw() { var c5 = E.c5; g.sp.items = []; g.sp.render(); var A = E.presc[pkey(0, 0, 0)].avg, B = E.presc[pkey(0.1, 0.2, 0.05)].avg;
      g.grid.innerHTML = '<div class="grid2"><div><b>분류 5</b> — 판별기 정확도(박사가 드문 조건)' + (c5 ? curveSvg([{ name: '처방 없음', c: '#9aa5b1', v: c5.none, d: 1 }, { name: '세 처방(5장씩)', c: '#2f9e44', v: c5.fix }], 300, 170, 0.5, 1) : '') + '</div><div><b>생성 5</b> — 엔진 퍼짐' + curveSvg([{ name: '처방 없음', c: '#9aa5b1', v: A.map(function (a) { return a.spread; }), d: 1 }, { name: '세 처방(10% · 20% · 5%)', c: '#2f9e44', v: B.map(function (a) { return a.spread; }) }], 300, 170, 0, 1.2) + '</div></div>';
      g.out.innerHTML = (c5 ? '분류 5: 처방 없이 10세대 ' + pct(c5.none[10]) + ' → 세 처방 ' + pct(c5.fix[10]) + ' · 박사 맞힘 ' + pct(c5.none_doc[10]) + ' → ' + pct(c5.fix_doc[10]) + '<br>' : '') +
        '생성 5: 처방 없이 20세대 퍼짐 ' + pct(A[20].spread) + ' → 세 처방 ' + pct(B[20].spread) + ' · 박사 비율 ' + pct(A[20].share[3]) + ' → ' + pct(B[20].share[3]) + ' · 노을 자리 ' + A[20].noeul + ' → ' + B[20].noeul + '장' +
        '<br>자동화가 맡는 것: 되풀이(세대 돌리기, 점검, 고치기). 사람이 맡는 것: 새 자료를 들이고, 드문 것을 지키고, 빈 곳에 무엇을 세울지 정하기. 공식도, 지도도, 판별기도, 에이전트도 다 도구입니다.'; }
    draw();
  };
  /* 연습장 */
  S.g5_bench = function (host) {
    var wrap = el('div', null, 'bench'); host.appendChild(wrap); var done = {};
    function board(title, goal, color) { var b = el('section', null, 'wb ' + color); b.appendChild(el('h3', title)); b.appendChild(el('p', goal, 'goal')); var ctl = el('div', null, 'ctl'), out = el('div', null, 'out'); b.appendChild(ctl); b.appendChild(out); wrap.appendChild(b); return { ctl: ctl, out: out, b: b }; }
    function pass(k, ok, out, msg) { if (ok) done[k] = 1; else delete done[k]; out.innerHTML += '<br>' + (ok ? '<b class="pass">합격</b> ' : '<b class="fail">아직</b> ') + msg; var m = document.getElementById('bench-sum'); if (m) m.textContent = Object.keys(done).length + '/4'; }
    var A = board('1. 세대 시뮬레이터', '고르는 기준을 정하고, 퍼짐이 처음으로 80% 아래로 떨어지는 세대(붕괴가 시작되는 세대)를 찾아 표시하기', 'blue'), kA = '1', gA = 0, tA = false;
    function drawA() { var v = E.sweep[kA].avg.map(function (a) { return a.spread; }), st = spreadAt(v); A.out.innerHTML = KEEPOPT.filter(function (o) { return String(o[0]) === kA; })[0][1] + ' · 표시한 세대 ' + gA + '<br>' + v.map(function (x, k) { return k + ':' + Math.round(x * 100); }).join(' ');
      pass('a', tA && st > 0 && gA === st, A.out, '기준: 퍼짐 < 80%가 처음 나오는 세대'); }
    sel(A.ctl, '고르는 기준', KEEPOPT, kA, function (v) { kA = v; tA = true; drawA(); }); rng(A.ctl, '붕괴가 시작되는 세대', 0, 20, 1, 0, function (x) { gA = x; tA = true; drawA(); }); drawA();
    var Bx = board('2. 처방 조합대', '그럴듯한 50%만 남기는 조건에서 처방을 골라 20세대 뒤 퍼짐 80% 이상 유지', 'blue'), p = [0, 0, 0], tB = false;
    function drawB() { var a = E.presc[pkey(p[0], p[1], p[2])].avg[20]; Bx.out.innerHTML = '20세대 뒤 퍼짐 <b>' + pct(a.spread) + '</b>'; pass('b', tB && a.spread >= 0.8, Bx.out, '기준: 80% 이상'); }
    var SELS = [['새 자료 섞기', E.fresh.map(function (v) { return [v, Math.round(v * 100) + '%']; })], ['사람이 고르기', E.human.map(function (v) { return [v, v ? '드문 얼굴 20%' : '끔']; })], ['빈 곳 탐험', E.explore.map(function (v) { return [v, v ? '노을 자리 5%' : '끔']; })]];
    SELS.forEach(function (s, k) { sel(Bx.ctl, s[0], s[1], 0, function (v) { p[k] = +v; tB = true; drawB(); }); }); drawB();
    var C = board('3. 다양성 계기판', '세 지표 모두 기준 이상: 퍼짐 80% · 박사 비율 1% · 노을 자리 근처 얼굴 10장', 'blue'), qq = [0, 0, 0], tC = false;
    function drawC() { var a = E.presc[pkey(qq[0], qq[1], qq[2])].avg[20], ok = [a.spread >= 0.8, a.share[3] >= 0.01, a.noeul >= 10];
      C.out.innerHTML = '퍼짐 ' + pct(a.spread) + (ok[0] ? ' ✓' : ' ✗') + ' · 박사 비율 ' + pct(a.share[3]) + (ok[1] ? ' ✓' : ' ✗') + ' · 노을 자리 근처 ' + a.noeul + '장' + (ok[2] ? ' ✓' : ' ✗'); pass('c', tC && ok[0] && ok[1] && ok[2], C.out, '기준: 세 지표 모두'); }
    SELS.forEach(function (s, k) { sel(C.ctl, s[0], s[1], 0, function (v) { qq[k] = +v; tC = true; drawC(); }); }); drawC();
    var D = board('4. 마지막 모집 데스크', '지도에서 빈 곳을 골라 다음 알바 공고 내기 — 생성 1 7부와 같은 조건(가장 가까운 얼굴과 0.12~0.30, 드문 자리) + 노을 자리와 생성 4 새 알바 자리에서 0.4 넘게', 'blue'), pD = [0, 0, 0], tD = false;
    function dens(p) { var s = 0; P3.forEach(function (q3) { var d = (p[0] - q3[0]) * (p[0] - q3[0]) + (p[1] - q3[1]) * (p[1] - q3[1]) + (p[2] - q3[2]) * (p[2] - q3[2]); s += Math.exp(-d / (2 * 0.18 * 0.18)); }); return s / n; }
    function nearest(p) { var m = 9; P3.forEach(function (q3) { m = Math.min(m, Math.sqrt((p[0] - q3[0]) * (p[0] - q3[0]) + (p[1] - q3[1]) * (p[1] - q3[1]) + (p[2] - q3[2]) * (p[2] - q3[2]))); }); return m; }
    var gd = el('div', null, 'grid'); D.b.appendChild(gd);
    function drawD() { var nn = nearest(pD), dv = dens(pD), dn = Math.sqrt(Math.pow(pD[0] - E.noeul[0], 2) + Math.pow(pD[1] - E.noeul[1], 2) + Math.pow(pD[2] - E.noeul[2], 2)), da = Math.sqrt(Math.pow(pD[0] - E.alba[0], 2) + Math.pow(pD[1] - E.alba[1], 2) + Math.pow(pD[2] - E.alba[2], 2)), ok = nn >= 0.12 && nn <= 0.3 && dv <= 0.003 && dn > 0.4 && da > 0.4;
      gd.innerHTML = ''; var z = [0, 1, 2].map(function (j) { return pD[j] / 1.8 * SC + (lo[j] + hi[j]) / 2; }).concat(new Array(K - 3).fill(0)); figc(gd, face(z, 80), '그 자리의 초안');
      D.out.innerHTML = '자리 (' + pD.map(function (v) { return v.toFixed(1); }).join(', ') + ') · 가장 가까운 얼굴 ' + nn.toFixed(2) + ' · 밀도 ' + dv.toFixed(4) + ' · 노을 자리까지 ' + dn.toFixed(2) + ' · 생성 4 알바 자리까지 ' + da.toFixed(2); pass('d', tD && ok, D.out, '기준: 0.12 ≤ 가까운 얼굴 ≤ 0.30 · 밀도 ≤ 0.003 · 두 자리까지 > 0.4'); }
    ['축 1', '축 2', '축 3'].forEach(function (nm, k) { rng(D.ctl, nm, -0.8, 0.8, 0.1, 0, function (x) { pD[k] = Math.round(x * 10) / 10; tD = true; drawD(); }); }); drawD();
    wrap.insertBefore(el('p', '합격한 작업대: <b id="bench-sum">0/4</b>', 'small'), wrap.firstChild);
  };
  document.querySelectorAll('[data-scene]').forEach(function (h) { var f = S[h.dataset.scene]; if (f) f(h); });
})();
