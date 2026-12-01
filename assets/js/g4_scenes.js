/* 생성편 4 · 에이전트 — 제작 에이전트. 새로 작성. 자료: FACE_RAW(얼굴 엔진), G2(이름표 평균·판별기), RULE_DATA(조립 엔진)
   언어 모델을 부르지 않는다. 흐름은 정해진 순서(상태 기계)로, 그림은 생성 0~3 엔진으로, 검수는 분류 4와 같은 기준으로 한다. */
(function () {
  var R = FACE_RAW, N = R.N, K = R.K, DIM = N * N * 3, n = R.n, G = G2, SD = G.sd, REALN = G.real_near;
  var KO = { haru: '하루', sia: '시아', moa: '모아', doctor: '박사' }, COL = { haru: '#e86fa0', sia: '#2b2f3a', moa: '#c9a77a', doctor: '#0f8f84' }, NM = ['haru', 'sia', 'moa', 'doctor'];
  function b64(s) { var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  var mu = b64(R.mean), q = new Int8Array(b64(R.comp).buffer), MEAN = new Float32Array(DIM), COMP = new Float32Array(K * DIM);
  for (var i = 0; i < DIM; i++) MEAN[i] = mu[i] / 255; for (var k = 0; k < K; k++) for (i = 0; i < DIM; i++) COMP[k * DIM + i] = q[k * DIM + i] * R.sc[k];
  var Z = R.codes, LAB = R.lab;
  function decode(z) { var o = new Float32Array(DIM); for (var i = 0; i < DIM; i++) o[i] = MEAN[i]; for (var j = 0; j < K; j++) { var c = z[j]; if (!c) continue; var b = j * DIM; for (i = 0; i < DIM; i++) o[i] += c * COMP[b + i]; } return o; }
  function toCanvas(px, size) { var cv = document.createElement('canvas'); cv.width = N; cv.height = N; var ctx = cv.getContext('2d'), im = ctx.createImageData(N, N);
    for (var p = 0; p < N * N; p++) { for (var c = 0; c < 3; c++) im.data[p * 4 + c] = Math.max(0, Math.min(255, px[p * 3 + c] * 255)); im.data[p * 4 + 3] = 255; } ctx.putImageData(im, 0, 0); if (size) { cv.style.width = size + 'px'; cv.style.height = size + 'px'; } return cv; }
  function face(z, size) { return toCanvas(decode(z), size || 80); }
  function bright(z) { var px = decode(z), s = 0; for (var i = 0; i < DIM; i++) s += px[i]; return s / DIM; }
  function dist(a, b) { var d = 0; for (var j = 0; j < K; j++) d += (a[j] - b[j]) * (a[j] - b[j]); return Math.sqrt(d); }
  function nearIdx(z) { var best = 1e18, bi = 0; for (var i = 0; i < n; i++) { var d = 0; for (var j = 0; j < K; j++) { var v = z[j] - Z[i][j]; d += v * v; } if (d < best) { best = d; bi = i; } } return [Math.sqrt(best), bi]; }
  function nearReal(z) { return nearIdx(z)[0]; }
  var M = {}; NM.forEach(function (c) { var m = new Array(K).fill(0), k = 0; Z.forEach(function (z, i) { if (LAB[i] === c) { k++; for (var j = 0; j < K; j++) m[j] += z[j]; } }); M[c] = m.map(function (v) { return v / k; }); });
  function nearMean(z) { var b = null; NM.forEach(function (c) { var d = dist(z, M[c]); if (!b || d < b[0]) b = [d, c]; }); return b; }
  /* 생성 1과 같은 계산으로 '빈 자리'(노을 자리)를 찾는다 */
  var lo = [9, 9, 9], hi = [-9, -9, -9]; Z.forEach(function (z) { for (var j = 0; j < 3; j++) { lo[j] = Math.min(lo[j], z[j]); hi[j] = Math.max(hi[j], z[j]); } });
  var SC = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]);
  function to3(z) { return [0, 1, 2].map(function (j) { return (z[j] - (lo[j] + hi[j]) / 2) / SC * 1.8; }); }
  function from3(p) { return [0, 1, 2].map(function (j) { return p[j] / 1.8 * SC + (lo[j] + hi[j]) / 2; }); }
  var P3 = Z.map(to3);
  function sq3(a, b) { return (a[0] - b[0]) * (a[0] - b[0]) + (a[1] - b[1]) * (a[1] - b[1]) + (a[2] - b[2]) * (a[2] - b[2]); }
  function spots() { var out = []; for (var x = -0.8; x <= 0.81; x += 0.1) for (var y = -0.8; y <= 0.81; y += 0.1) for (var zz = -0.8; zz <= 0.81; zz += 0.1) { var p = [x, y, zz], nn = 9, s = 0;
      P3.forEach(function (q3) { var d = sq3(p, q3); nn = Math.min(nn, Math.sqrt(d)); s += Math.exp(-d / (2 * 0.18 * 0.18)); }); if (nn < 0.12 || nn > 0.3) continue; out.push({ p: p, d: s / n }); }
    return out.sort(function (a, b) { return a.d - b.d; }); }
  var SPOTS = null, PICK = null;
  function d3(a, b) { return Math.sqrt(sq3(a, b)); }
  /* 0 = 생성 1에서 찾은 첫 빈 자리(일일 알바 노을의 자리), 1 = 노을 자리에서 0.4 넘게 떨어진 가장 드문 자리(이 편의 새 알바), 2 = 둘 다에서 0.4 넘게 떨어진 다음 자리(다음 알바) */
  function spot(k) { if (!SPOTS) { SPOTS = spots(); PICK = [0]; for (var i = 1; i < SPOTS.length && PICK.length < 3; i++) if (PICK.every(function (j) { return d3(SPOTS[i].p, SPOTS[j].p) >= 0.4; })) PICK.push(i); }
    return from3(SPOTS[PICK[k]].p).concat(new Array(K - 3).fill(0)); }
  /* 공고 · 검수 기준(분류 4와 같은 넘김 형식) · 한 곳 고치기 */
  var TONES = { dark: ['짙은 머리', 0.40, 0.50], mid: ['중간 톤 머리', 0.50, 0.60], bright: ['살구빛 밝은 머리', 0.60, 0.70] };
  var CRIT = { A: '깨짐 없음(실제 얼굴까지 ≤ ' + (2 * REALN).toFixed(1) + ')', B: '기존 인물과 겹치지 않음(인물 평균까지 ≥ 15)', C: '공고의 머리 톤', D: '표정 시트도 A·B를 지킴' };
  function variants(z, a) { return [[4, 1], [5, 1], [4, -1]].map(function (t) { var v = z.slice(); v[t[0]] += t[1] * a * SD[t[0]]; return v; }); }
  function check(z, a, tone, crit) { crit = crit || 'ABCD'; var f = [];
    if (crit.indexOf('A') >= 0 && nearReal(z) > 2 * REALN) f.push('A');
    if (crit.indexOf('B') >= 0 && nearMean(z)[0] < 15) f.push('B');
    var br = bright(z), t = TONES[tone]; if (crit.indexOf('C') >= 0 && !(br >= t[1] && br <= t[2])) f.push('C');
    if (crit.indexOf('D') >= 0 && variants(z, a).some(function (v) { return nearReal(v) > 2 * REALN || nearMean(v)[0] < 15; })) f.push('D');
    return f; }
  var FIXTXT = { A: '실제 얼굴 쪽으로 30% 다가가기', B: '가장 가까운 인물에서 3만큼 멀어지기', C: '밝기 축(축 1)을 반 걸음', D: '표정 폭을 0.7배로 줄이기' };
  function fixOne(z, a, fl, tone) { z = z.slice();
    if (fl === 'A') { var j = nearIdx(z)[1]; for (var k = 0; k < K; k++) z[k] += 0.3 * (Z[j][k] - z[k]); }
    else if (fl === 'B') { var c = nearMean(z)[1], v = z.map(function (x, k) { return x - M[c][k]; }), L = Math.sqrt(v.reduce(function (s, x) { return s + x * x; }, 0)); for (k = 0; k < K; k++) z[k] += v[k] / L * 3; }
    else if (fl === 'C') { var t = TONES[tone]; z[0] += (bright(z) < t[1] ? 0.5 : -0.5) * SD[0]; }
    else if (fl === 'D') a *= 0.7;
    return [z, a]; }
  /* 작은 제작 에이전트: 그리기 → 검수 → 한 곳(또는 한꺼번에) 고치기, 멈춤 조건까지 */
  function agent(o) { o = Object.assign({ tone: 'bright', maxr: 12, mode: 'one', crit: 'ABCD', start: null, budget: 1e9 }, o || {});
    var z = (o.start || spot(1)).slice(), a = 1.0, calls = 0, log = [], path = [z.slice()];
    for (var r = 0; r <= o.maxr; r++) { if (calls >= o.budget) break; var f = check(z, a, o.tone, o.crit); calls++; log.push({ r: r, f: f, z: z.slice(), a: a });
      if (!f.length) return { ok: true, rounds: r, calls: calls, log: log, z: z, a: a, path: path, stop: '통과' };
      if (r === o.maxr) break;
      (o.mode === 'all' ? f : f.slice(0, 1)).forEach(function (fl) { if (calls >= o.budget) return; var res = fixOne(z, a, fl, o.tone); z = res[0]; a = res[1]; calls++; }); path.push(z.slice()); }
    return { ok: false, rounds: Math.min(r, o.maxr), calls: calls, log: log, z: z, a: a, path: path, stop: calls >= o.budget ? '호출 한도' : '최대 횟수' }; }
  /* 조립 엔진(생성 0)의 새 부품: 공고 톤별 머리색, 보라 눈 */
  var RD = RuleCore.D; RD.palette.n_dark = [0.38, 0.24, 0.32]; RD.palette.n_mid = [0.86, 0.48, 0.36]; RD.palette.n_bright = [0.97, 0.80, 0.58]; RD.eyes.violet = [0.58, 0.42, 0.78];
  function silhouette(tone, size) { return RuleCore.toCanvas(RuleCore.assemble({ hair: 'n_' + tone, eyes: 'violet', buns: 0, streak: 0, headband: 0, ribbon: 0 }), size || 80); }
  function el(t, h, c) { var e = document.createElement(t); if (h != null) e.innerHTML = h; if (c) e.className = c; return e; }
  function scaffold(host, label, axes) { var box = el('div'), ctl = el('div', null, 'ctl'), out = el('div', null, 'out'), grid = el('div', null, 'grid'); host.appendChild(box); host.appendChild(ctl); host.appendChild(out); host.appendChild(grid);
    return { sp: new Space3D(box, { axes: axes || ['엔진 축 1', '엔진 축 2', '엔진 축 3'], label: label }), ctl: ctl, out: out, grid: grid }; }
  function btn(ctl, label, f) { var b = el('button', label); b.type = 'button'; b.addEventListener('click', f); ctl.appendChild(b); return b; }
  function sel(ctl, label, opts, v0, f) { var l = el('label', label + ' '), s = el('select'); opts.forEach(function (o) { var op = el('option', o[1]); op.value = o[0]; if (String(o[0]) === String(v0)) op.selected = true; s.appendChild(op); }); s.addEventListener('change', function () { f(s.value); }); l.appendChild(s); ctl.appendChild(l); return s; }
  function rng(ctl, label, a, b, step, v0, f) { var l = el('label', label + ' '), r = el('input'), v = el('b', String(v0)); r.type = 'range'; r.min = a; r.max = b; r.step = step; r.value = v0; r.addEventListener('input', function () { v.textContent = r.value; f(+r.value); }); l.appendChild(r); l.appendChild(v); ctl.appendChild(l); return r; }
  function chk(ctl, label, v0, f) { var l = el('label'), c = el('input'); c.type = 'checkbox'; c.checked = !!v0; c.addEventListener('change', function () { f(c.checked); }); l.appendChild(c); l.appendChild(document.createTextNode(' ' + label)); ctl.appendChild(l); return c; }
  function figc(grid, node, cap) { var f = el('figure'); f.appendChild(node); f.appendChild(el('figcaption', cap)); grid.appendChild(f); }
  var TONEOPT = [['dark', '짙은 머리'], ['mid', '중간 톤 머리'], ['bright', '살구빛 밝은 머리']];
  function bg(op) { return Z.map(function (z, i) { return { p: P3[i], card: false, color: COL[LAB[i]], r: 2, op: op || 0.3 }; }); }
  function showPath(sp, path, flagCol) { sp.items = bg(0.3); sp.extras = function (api, layer) { if (layer !== 'front') return; var P = path.map(to3); api.flag(to3(spot(0)), '#7a4fb5');
      for (var k = 1; k < P.length; k++) api.line(P[k - 1], P[k], { stroke: '#e8590c', 'stroke-width': 2.5 }); api.flag(P[0], '#9aa5b1'); api.flag(P[P.length - 1], flagCol || '#2f9e44'); }; sp.render(); }
  function sheet(grid, z, a, label) { figc(grid, face(z, 84), label || '얼굴'); var nm = ['웃음', '놀람', '차분']; variants(z, a).forEach(function (v, k) { figc(grid, face(v, 64), nm[k]); }); }
  function fl2txt(f) { return f.length ? f.map(function (x) { return x + ' ' + CRIT[x]; }).join(' · ') : '모두 통과'; }
  var S = {};

  /* 1부: 일 쪼개기 */
  S.g4_plan = function (host) {
    var g = scaffold(host, '공고 → 빈 자리 → 실루엣 → 고정값 → 얼굴 → 표정 시트 → 첫 출근'), tone = 'bright', useSpot = true, maxr = 12;
    function draw() { var start = useSpot ? spot(1) : new Array(K).fill(0), res = agent({ tone: tone, maxr: maxr, start: start }); showPath(g.sp, res.path, res.ok ? '#2f9e44' : '#c9302c');
      g.grid.innerHTML = ''; figc(g.grid, silhouette(tone, 72), '실루엣(조립 엔진)'); figc(g.grid, face(start, 72), useSpot ? '빈 자리 초안(노을 자리와 떨어진 곳)' : '평균 얼굴에서 출발'); sheet(g.grid, res.z, res.a, res.ok ? '검수 통과 얼굴' : '아직 불합격');
      var steps = (useSpot ? 7 : 6);
      g.out.innerHTML = '공고: <b>' + TONES[tone][0] + '</b>, 기존 인물과 겹치지 않는 새 일일 알바<br>단계 수 <b>' + steps + '</b> · 고친 횟수 <b>' + (res.path.length - 1) + '</b> · 검수 ' + (res.ok ? '<b>통과</b>(' + res.rounds + '번째 검수)' : '<b>불합격</b> — ' + res.stop + '에서 멈춤, 남은 문제: ' + fl2txt(res.log[res.log.length - 1].f)) +
        ' · 사람 승인 지점 <b>1</b>(첫 출근 공개 전)' + (res.ok ? '' : '<br>계획을 다시 세울 때입니다 — 공고의 머리 톤을 바꾸거나, 빈 자리를 다시 고릅니다.'); }
    sel(g.ctl, '공고의 머리 톤', TONEOPT, tone, function (v) { tone = v; draw(); }); chk(g.ctl, '빈 자리 고르기 단계', true, function (v) { useSpot = v; draw(); });
    rng(g.ctl, '최대 검수 횟수', 4, 20, 1, maxr, function (x) { maxr = x; draw(); }); draw();
  };
  /* 2부: 도구 부르기 */
  S.g4_tools = function (host) {
    var g = scaffold(host, '얼굴 단계에서 어떤 도구를 부를까 — 도구마다 넣는 것과 나오는 것이 다르다'), t = 'face';
    function draw() { g.grid.innerHTML = ''; var z = null, note = '';
      if (t === 'rule') { figc(g.grid, silhouette('bright', 96), '조립 엔진 결과'); note = '넣는 것: 부품 이름(머리색·눈색·장식) → 나오는 것: 부품을 붙인 그림. 고정값(머리색·눈색)은 정확하지만, 얼굴 엔진의 숫자가 아니라서 지도 위에서 거리를 잴 수 없고 새로운 생김새를 만들지 못합니다.'; }
      else if (t === 'face') { z = spot(1); note = '넣는 것: 엔진 숫자 32개(빈 자리) → 나오는 것: 흐릿한 얼굴. 누구와도 겹치지 않지만 실제 얼굴에서 멀어 흐릿합니다.'; }
      else if (t === 'cond') { var c = nearMean(spot(1))[1], s0 = spot(1); z = M[c].map(function (v, k) { return v + 0.3 * (s0[k] - M[c][k]); }); note = '넣는 것: 이름표 + 개성 숫자 → 나오는 것: 그 이름표의 얼굴. 새 알바는 아직 이름표가 없어서 가장 가까운 이름표(' + KO[c] + ')를 넣게 되고, 결과가 ' + KO[c] + '를 닮습니다.'; }
      else { var r0 = agent({ maxr: 20 }); z = r0.z; note = '넣는 것: 지금 얼굴 + 검수 점수 → 나오는 것: 한 걸음 고친 얼굴. 혼자서는 무엇을 그릴지 못 정하지만, 다른 도구가 만든 초안을 점수에 맞춰 고칩니다(' + r0.rounds + '번 검수 뒤 통과).'; }
      if (z) { figc(g.grid, face(z, 96), '결과'); var f = check(z, 1.0, 'bright'); note += '<br>검수(분류 4 기준, 공고 살구빛 밝은 머리): ' + fl2txt(f); showPath(g.sp, [spot(1), z]); } else { g.sp.items = bg(0.3); g.sp.extras = null; g.sp.render(); }
      g.out.innerHTML = note; }
    sel(g.ctl, '도구', [['rule', '조립 엔진(생성 0)'], ['face', '얼굴 엔진(생성 1)'], ['cond', '조건부 엔진(생성 2, 이름표 + 개성)'], ['paint', '고치는 화가(생성 3)']], t, function (v) { t = v; draw(); }); draw();
  };
  /* 3부: 그리고 보고 고친다 */
  S.g4_loop = function (host) {
    var g = scaffold(host, '그리기 → 검수 결과 보기 → 한 곳만 고치기, 멈춤 조건까지'), tone = 'bright', maxr = 12, mode = 'one';
    function draw() { var res = agent({ tone: tone, maxr: maxr, mode: mode }); showPath(g.sp, res.path, res.ok ? '#2f9e44' : '#c9302c');
      g.grid.innerHTML = ''; sheet(g.grid, res.z, res.a, res.ok ? '통과' : '멈춤');
      var lines = res.log.slice(0, 12).map(function (L) { return L.r + '번째 검수: ' + (L.f.length ? '실패 ' + L.f.join('·') + ' → ' + (mode === 'all' ? L.f.map(function (x) { return FIXTXT[x]; }).join(' + ') : FIXTXT[L.f[0]]) : '통과'); });
      g.out.innerHTML = '공고 ' + TONES[tone][0] + ' · 최대 ' + maxr + '번 · ' + (mode === 'all' ? '실패한 곳을 한꺼번에' : '한 번에 한 곳만') + ' → ' + (res.ok ? '<b>통과</b>, 검수 ' + res.rounds + '번' : '<b>' + res.stop + '에서 멈춤</b>') + ' · 도구 호출 <b>' + res.calls + '</b> · 표정 폭 <b>' + res.a.toFixed(2) + '</b><br><span class="small">' + lines.join('<br>') + (res.log.length > 12 ? '<br>…' : '') + '</span>'; }
    sel(g.ctl, '공고', TONEOPT, tone, function (v) { tone = v; draw(); }); sel(g.ctl, '고치는 방식', [['one', '한 번에 한 곳만'], ['all', '실패한 곳을 한꺼번에']], mode, function (v) { mode = v; draw(); });
    rng(g.ctl, '최대 검수 횟수', 2, 20, 1, maxr, function (x) { maxr = x; draw(); }); draw();
  };
  /* 4부: 기억 — 설정집 보관과 거리로 찾기 */
  S.g4_memory = function (host) {
    var g = scaffold(host, '설정집 보관함에서 가장 가까운 설정을 거리로 찾아 표정 시트를 그린다'), fresh = true;
    var done = agent({ maxr: 20 });
    function draw() { var store = NM.map(function (c) { return { name: KO[c] + ' 설정집', z: M[c], a: 1 }; }).concat([fresh ? { name: '새 알바 설정집(최신: 검수 통과본)', z: done.z, a: done.a } : { name: '새 알바 설정집(낡음: 첫 초안)', z: spot(1), a: 1 }]);
      var query = done.z, best = store.map(function (s) { return [dist(query, s.z), s]; }).sort(function (a, b) { return a[0] - b[0]; });
      g.sp.items = bg(0.25).concat(store.map(function (s) { return { p: to3(s.z), card: false, color: '#e8590c', r: 6, op: 1, title: s.name }; })); g.sp.extras = function (api, layer) { if (layer === 'front') api.line(to3(query), to3(best[0][1].z), { stroke: '#2458d6', 'stroke-dasharray': '4 3' }); }; g.sp.render();
      var hit = best[0][1], f = check(hit.z, hit.a, 'bright'); g.grid.innerHTML = ''; sheet(g.grid, hit.z, hit.a, '꺼낸 설정');
      g.out.innerHTML = '요청: "새 알바의 표정 시트를 다시 그려 줘" → 지도에서 가장 가까운 설정집: <b>' + hit.name + '</b> (거리 ' + best[0][0].toFixed(1) + ')<br>꺼낸 설정으로 그린 시트의 검수: ' + fl2txt(f) +
        '<br>지금 일의 메모: 공고 · 빈 자리 · 고친 기록 ' + (done.path.length - 1) + '번 · 설정집 ' + store.length + '권'; }
    chk(g.ctl, '설정집을 검수 통과본으로 고쳐 두기', true, function (v) { fresh = v; draw(); }); draw();
  };
  /* 5부: 검수 에이전트와 주고받기 */
  S.g4_handoff = function (host) {
    var g = scaffold(host, '제작 에이전트 → 넘김 문서 → 분류 4 검수 에이전트 → 고칠 점 → 한 곳 고치기'), self = 'BC';
    function draw() { var mine = agent({ maxr: 20, crit: self }), ext = check(mine.z, mine.a, 'bright'), z = mine.z, a = mine.a, rounds = 0, notes = [];
      while (ext.length && rounds < 20) { notes.push(ext.slice()); var r2 = fixOne(z, a, ext[0], 'bright'); z = r2[0]; a = r2[1]; rounds++; ext = check(z, a, 'bright'); }
      showPath(g.sp, mine.path.concat([z]), ext.length ? '#c9302c' : '#2f9e44'); g.grid.innerHTML = ''; figc(g.grid, face(mine.z, 84), '스스로 통과라고 본 얼굴'); sheet(g.grid, z, a, '검수 뒤');
      g.out.innerHTML = '제작 에이전트의 자기 점검 기준: <b>' + (self === 'BC' ? 'B·C만(점수로 쫓던 것)' : 'A·B·C·D 모두') + '</b> → 자기 점검 통과까지 ' + mine.rounds + '번<br>넘김 문서: 공고 · 얼굴 숫자 · 표정 폭 ' + mine.a.toFixed(2) + ' · 자기 점검 결과<br>' +
        '분류 4 검수 결과: ' + (notes.length ? '<b>' + fl2txt(notes[0]) + ' 실패</b> → 고칠 점(첫 줄: ' + FIXTXT[notes[0][0]] + ')을 받아 한 곳씩 ' + rounds + '번 더 고쳐 통과' : '<b>바로 통과</b>') +
        '<br>같은 기준으로만 스스로 보면, 점수에 없는 문제(깨짐·표정 시트)는 둘 다 놓칩니다. 그래서 다른 기준의 검수와 사람이 마지막에 봅니다.'; }
    sel(g.ctl, '자기 점검 기준', [['BC', 'B·C만'], ['ABCD', 'A·B·C·D 모두']], self, function (v) { self = v; draw(); }); draw();
  };
  /* 6부: 나눠 맡기 */
  S.g4_team = function (host) {
    var g = scaffold(host, '초파리(기획) · X1(작화) · X2(검수) · X3(기록) — 주고받는 문서와 비용'), team = 4;
    function draw() { var res = agent({ maxr: 20 }), msgs = team === 1 ? 0 : res.rounds * (team - 1) + (team - 1), split = 0;
      res.log.forEach(function (L) { if (!check(L.z, L.a, 'bright', 'BC').length && L.f.length) split++; });
      showPath(g.sp, res.path); g.grid.innerHTML = ''; sheet(g.grid, res.z, res.a, '완성 초안');
      g.out.innerHTML = '맡은 수 <b>' + team + '</b> · 검수 ' + res.rounds + '번 · 도구 호출 ' + res.calls + ' · 주고받은 문서 <b>' + msgs + '</b>장 · 걸린 시간(도구 1 + 문서 3, 예시값) <b>' + (res.calls + 3 * msgs) + '</b><br>' +
        '작화(X1)의 자기 점수로는 통과인데 검수(X2)가 실패라고 한 검수 <b>' + split + '</b>번 — 의견이 갈리면 사람이 정합니다.' + (team === 1 ? '<br>혼자 하면 문서는 없지만, 의견이 갈리는 순간을 볼 사람이 없습니다.' : ''); }
    rng(g.ctl, '나눠 맡는 수', 1, 6, 1, team, function (x) { team = x; draw(); }); draw();
  };
  /* 7부: 사람이 승인하는 곳 */
  S.g4_approve = function (host) {
    var g = scaffold(host, '첫 출근(공개) 전 멈춤 · 도구 호출 한도 · 승인 기록 — 그리고 다음 알바'), gate = true, budget = 40, who = 0;
    function draw() { var start = spot(who + 1), tn = who ? 'mid' : 'bright', res = agent({ tone: tn, maxr: 30, budget: budget, start: start }); showPath(g.sp, res.path, res.ok ? '#2f9e44' : '#c9302c'); g.grid.innerHTML = ''; sheet(g.grid, res.z, res.a, res.ok ? '검수 통과' : '멈춤');
      var pub = res.ok ? (gate ? '<b>승인 대기</b> — 사람이 보고 첫 출근을 허락하면 공개(승인 기록에 남김)' : '<b>바로 공개</b> — 기록 없음') : '공개하지 않음';
      g.out.innerHTML = (who ? '다음 빈 자리(다음 알바, 공고 중간 톤 머리)' : '이 편의 새 알바(공고 살구빛 밝은 머리)') + ' · 호출 한도 ' + budget + ' → ' + (res.ok ? '검수 통과(' + res.rounds + '번, 호출 ' + res.calls + ')' : res.stop + '에서 멈춤(호출 ' + res.calls + ')') + '<br>첫 출근: ' + pub +
        '<br>잘 돌지만 나아지지 않습니다 — 다음 알바도 처음부터 같은 방식으로 검수와 고치기를 되풀이합니다. 자기 결과로 스스로 배우게 하려면 생성 5로.'; }
    chk(g.ctl, '공개 전에 승인 받기', true, function (v) { gate = v; draw(); }); rng(g.ctl, '도구 호출 한도', 10, 60, 5, budget, function (x) { budget = x; draw(); });
    sel(g.ctl, '빈 자리', [['0', '이 편의 새 알바'], ['1', '다음 알바']], '0', function (v) { who = +v; draw(); }); draw();
  };
  /* 연습장 */
  S.g4_bench = function (host) {
    var wrap = el('div', null, 'bench'); host.appendChild(wrap); var done = {};
    function board(title, goal, color) { var b = el('section', null, 'wb ' + color); b.appendChild(el('h3', title)); b.appendChild(el('p', goal, 'goal')); var ctl = el('div', null, 'ctl'), out = el('div', null, 'out'); b.appendChild(ctl); b.appendChild(out); wrap.appendChild(b); return { ctl: ctl, out: out, b: b }; }
    function pass(key, ok, out, msg) { if (ok) done[key] = 1; else delete done[key]; out.innerHTML += '<br>' + (ok ? '<b class="pass">합격</b> ' : '<b class="fail">아직</b> ') + msg; var m = document.getElementById('bench-sum'); if (m) m.textContent = Object.keys(done).length + '/4'; }
    var A = board('1. 설계도 작업대', '작업 카드 일곱 장을 순서대로 — 꼭 필요한 단계 7개, 순서 오류 0', 'blue');
    var CARDS = [['ad', '공고 받기'], ['spot', '빈 자리 고르기'], ['sil', '실루엣'], ['fix', '고정값'], ['face', '얼굴'], ['sheet', '표정 시트'], ['go', '첫 출근'], ['copy', '기존 인물 얼굴 복사'], ['pub', '승인 없이 공개']];
    var ORDER = ['ad', 'spot', 'sil', 'fix', 'face', 'sheet', 'go'], slot = ['copy', 'ad', 'face', 'spot', 'pub', 'sheet', 'go'], tA = false;
    function drawA() { var need = ORDER, lack = need.filter(function (s) { return slot.indexOf(s) < 0; }), bad = slot.filter(function (s) { return need.indexOf(s) < 0; }), err = 0;
      for (var k = 0; k + 1 < need.length; k++) { var p1 = slot.indexOf(need[k]), p2 = slot.indexOf(need[k + 1]); if (p1 >= 0 && p2 >= 0 && p1 > p2) err++; }
      A.out.innerHTML = slot.map(function (s) { return CARDS.filter(function (c) { return c[0] === s; })[0][1]; }).join(' → ') + '<br>빠진 단계 <b>' + lack.length + '</b> · 넣으면 안 되는 카드 <b>' + bad.length + '</b> · 순서 오류 <b>' + err + '</b>';
      pass('a', tA && !lack.length && !bad.length && !err, A.out, '기준: 필수 7개 · 순서 오류 0'); }
    slot.forEach(function (s, k) { sel(A.ctl, (k + 1) + '번째', CARDS, s, function (v) { slot[k] = v; tA = true; drawA(); }); }); drawA();
    var Bx = board('2. 도구 상자', '상황마다 맞는 도구 고르기 — 8문제 중 7', 'blue');
    var TOOLS = [['rule', '조립 엔진'], ['face', '얼굴 엔진'], ['cond', '조건부 엔진'], ['paint', '고치는 화가'], ['mem', '설정집 찾기'], ['chk', '검수 에이전트에 넘기기'], ['hum', '사람에게 묻기']];
    var Q = [['머리색·눈색 같은 고정값을 정확히 붙이기', 'rule'], ['빈 자리의 숫자로 새 얼굴 초안 그리기', 'face'], ['이미 있는 하루를 새 자세로 그리기', 'cond'], ['검수 점수에 맞춰 초안을 한 걸음 고치기', 'paint'],
      ['지난번 정한 알바의 표정 폭 다시 쓰기', 'mem'], ['완성 초안이 깨지지 않았는지 다른 눈으로 보기', 'chk'], ['첫 출근(공개)을 해도 되는지', 'hum'], ['작화와 검수의 의견이 갈렸을 때', 'hum']];
    var ans = Q.map(function () { return 'face'; }), tB = false;
    function drawB() { var ok = Q.filter(function (q, k) { return ans[k] === q[1]; }).length; Bx.out.innerHTML = '맞힌 문제 <b>' + ok + '/8</b>'; pass('b', tB && ok >= 7, Bx.out, '기준: 7개 이상'); }
    Q.forEach(function (q, k) { sel(Bx.ctl, (k + 1) + '. ' + q[0], TOOLS, 'face', function (v) { ans[k] = v; tB = true; drawB(); }); }); drawB();
    var C = board('3. 고리 시뮬레이터', '공고 "살구빛 밝은 머리" — 멈춤 조건과 고치는 방식을 정해 검수 통과, 표정 폭 0.5 이상, 도구 호출 25 이하', 'blue'), mC = 'all', LC = 4, tC = false;
    function drawC() { var res = agent({ maxr: LC, mode: mC }); C.out.innerHTML = (mC === 'all' ? '한꺼번에' : '한 곳만') + ' · 최대 ' + LC + '번 → ' + (res.ok ? '통과(' + res.rounds + '번)' : res.stop + '에서 멈춤') + ' · 표정 폭 ' + res.a.toFixed(2) + ' · 호출 ' + res.calls;
      pass('c', tC && res.ok && res.a >= 0.5 && res.calls <= 25, C.out, '기준: 통과 · 표정 폭 ≥ 0.5 · 호출 ≤ 25'); }
    sel(C.ctl, '고치는 방식', [['all', '실패한 곳을 한꺼번에'], ['one', '한 번에 한 곳만']], mC, function (v) { mC = v; tC = true; drawC(); }); rng(C.ctl, '최대 검수 횟수', 2, 20, 1, LC, function (x) { LC = x; tC = true; drawC(); }); drawC();
    var E = board('4. 승인 데스크', '사람의 승인을 받고 멈출 단계를 표시 — 되돌릴 수 없거나 돈이 드는 단계는 모두, 나머지는 표시하지 않기', 'blue'), tE = false;
    var ACT = [['공고 문장 쓰기', 0], ['빈 자리 고르기', 0], ['얼굴 초안 그리기', 0], ['검수 에이전트에 넘기기', 0], ['설정집 덮어쓰기', 1], ['첫 출근 공개', 1], ['큰 생성 도구에 완성 그림 주문(비용)', 1], ['고리 기록 남기기', 0]], mark = ACT.map(function () { return 0; });
    function drawE() { var miss = ACT.filter(function (a, k) { return a[1] && !mark[k]; }).length, extra = ACT.filter(function (a, k) { return !a[1] && mark[k]; }).length;
      E.out.innerHTML = '표시 안 한 멈춤 단계 <b>' + miss + '</b> · 괜히 멈추는 단계 <b>' + extra + '</b>'; pass('d', tE && !miss && !extra, E.out, '기준: 0 · 0'); }
    ACT.forEach(function (a, k) { chk(E.ctl, a[0], false, function (v) { mark[k] = v ? 1 : 0; tE = true; drawE(); }); }); drawE();
    wrap.insertBefore(el('p', '합격한 작업대: <b id="bench-sum">0/4</b>', 'small'), wrap.firstChild);
  };
  document.querySelectorAll('[data-scene]').forEach(function (h) { var f = S[h.dataset.scene]; if (f) f(h); });
})();
