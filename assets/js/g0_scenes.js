/* 생성편 0 · 규칙으로 조립해 그리기 — 부품 조립 엔진과 3D 규칙 상자, 연습장. 새로 작성. RuleCore(rule_core.js) 사용 */
(function () {
  var RC = RuleCore, D = RC.D, F = D.f, L = D.lab, n = F.length, P3 = F.map(RC.to3), CARD = '../../assets/faces/';
  var rc = Space3D.rng(3), CS = {}; while (Object.keys(CS).length < 90) CS[Math.floor(rc() * n)] = 1;
  var BOXC = { haru: '#e86fa0', sia: '#2b2f3a', moa: '#b08900' };
  var HAIR = [['pink', '분홍'], ['black', '검정'], ['beige', '베이지'], ['charcoal', '짙은 회색']], EYE = [['blue', '파랑'], ['gray', '회색'], ['amber', '호박색']];
  function el(t, h, c) { var e = document.createElement(t); if (h != null) e.innerHTML = h; if (c) e.className = c; return e; }
  function scaffold(host, label, axes) { var box = el('div'), ctl = el('div', null, 'ctl'), out = el('div', null, 'out'), grid = el('div', null, 'grid'); host.appendChild(box); host.appendChild(ctl); host.appendChild(out); host.appendChild(grid);
    return { sp: new Space3D(box, { axes: axes || RC.FEAT, label: label }), ctl: ctl, out: out, grid: grid }; }
  function sel(ctl, label, opts, v0, f) { var l = el('label', label + ' '), s = el('select'); opts.forEach(function (o) { var op = el('option', o[1]); op.value = o[0]; if (String(o[0]) === String(v0)) op.selected = true; s.appendChild(op); }); s.addEventListener('change', function () { f(s.value); }); l.appendChild(s); ctl.appendChild(l); return s; }
  function rng(ctl, label, a, b, step, v0, f) { var l = el('label', label + ' '), r = el('input'), v = el('b', String(v0)); r.type = 'range'; r.min = a; r.max = b; r.step = step; r.value = v0; r.addEventListener('input', function () { v.textContent = r.value; f(+r.value); }); l.appendChild(r); l.appendChild(v); ctl.appendChild(l); return r; }
  function chk(ctl, label, v0, f) { var l = el('label'), c = el('input'); c.type = 'checkbox'; c.checked = !!v0; c.addEventListener('change', function () { f(c.checked); }); l.appendChild(c); l.appendChild(document.createTextNode(' ' + label)); ctl.appendChild(l); return c; }
  function figc(grid, node, cap) { var f = el('figure'); f.appendChild(node); f.appendChild(el('figcaption', cap)); grid.appendChild(f); }
  function bg(o) { o = o || {}; return F.map(function (f, i) { return { p: P3[i], img: CARD + D.name[i], card: !!CS[i] && !o.dots, color: RC.WHO[L[i]][1], r: 3, op: o.op || 0.35 }; }); }
  function boxes(api) { D.rules.forEach(function (r) { RC.drawBox(api, r, BOXC[r[0]]); }); }
  function partsUI(ctl, p, f) {
    sel(ctl, '머리색', HAIR, p.hair, function (v) { p.hair = v; f(); }); sel(ctl, '눈', EYE, p.eyes, function (v) { p.eyes = v; f(); });
    chk(ctl, '번 2개', p.buns == 2, function (c) { p.buns = c ? 2 : 0; f(); }); chk(ctl, '앞머리 남색 줄', !!p.streak, function (c) { p.streak = c ? 1 : 0; f(); });
    chk(ctl, '흰 머리띠', !!p.headband, function (c) { p.headband = c ? 1 : 0; f(); }); chk(ctl, '왼쪽 귀 리본', !!p.ribbon, function (c) { p.ribbon = c ? 1 : 0; f(); }); }
  function recipeName(p) { for (var k in D.recipes) { var r = D.recipes[k], same = true; for (var q in r) if (String(r[q]) !== String(p[q])) same = false; if (same) return k; } return null; }
  function gray(px) { var o = new Float32Array(px.length); for (var i = 0; i < px.length; i += 3) { var v = (px[i] + px[i + 1] + px[i + 2]) / 3; o[i] = o[i + 1] = o[i + 2] = v; } return o; }
  var S = {};

  /* 1부: 부품과 규칙 */
  S.g0_parts = function (host, p0) {
    var g = scaffold(host, '부품을 골라 조립한 얼굴이 규칙 상자의 어디에 떨어지나'), p = JSON.parse(JSON.stringify(p0 || D.recipes.haru));
    function draw() { var px = RC.assemble(p), f = RC.measure(px), j = RC.judge(D.rules, f), q = RC.to3(f), rn = recipeName(p);
      g.sp.items = bg(); g.sp.extras = function (api, layer) { if (layer === 'front') { boxes(api); api.flag(q, '#e8590c'); api.line(q, [q[0], -1, q[2]], { stroke: '#e8590c', 'stroke-dasharray': '3 3' }); } }; g.sp.render();
      g.grid.innerHTML = ''; figc(g.grid, RC.toCanvas(px, 120), '조립한 얼굴');
      g.out.innerHTML = '조립 규칙에 이름이 있나: <b>' + (rn ? RC.WHO[rn][0] + '의 조립 규칙과 같음' : '이름 없는 조합') + '</b><br>잰 값: 밝기 ' + f[0].toFixed(3) + ' · 붉은기 ' + f[1].toFixed(3) + ' · 노란기 ' + f[2].toFixed(3) +
        ' — 분류 0 판정기: <b>' + RC.WHO[j][0] + '</b> (' + RC.why(D.rules, f) + ')'; }
    partsUI(g.ctl, p, draw);
    sel(g.ctl, '조립 규칙 불러오기', [['', '고르기'], ['haru', '하루'], ['sia', '시아'], ['moa', '모아']], '', function (v) { if (!v) return; var r = D.recipes[v]; host.innerHTML = ''; S.g0_parts(host, r); });
    draw();
  };
  /* 2부: 틀에 끼워 넣기 */
  var SLOTS = [['인물', [['', '고르기'], ['Moa, an adult woman in her twenties', '모아(20대 성인)'], ['Haru, an adult woman in her twenties', '하루(20대 성인)'], ['Sia, an adult woman in her twenties', '시아(20대 성인)']]],
    ['외형', [['', '고르기'], ['ash-beige wavy hair, white frilled headband, white ribbon over her left ear', '베이지 웨이브 머리·흰 머리띠·왼쪽 귀 리본'], ['pink hair with two buns and one navy streak in the bangs', '분홍 머리·번 2개·앞머리 남색 줄'], ['long straight black hair, no hair accessories', '긴 검은 머리·장식 없음']]],
    ['옷', [['', '고르기'], ['camel cardigan, white blouse, white frilled apron, long navy skirt', '카멜 카디건·흰 블라우스·앞치마·긴 남색 치마'], ['school uniform', '교복 차림'], ['T-shirt with a big brand logo', '큰 로고 티셔츠'], ['lavender hoodie and open white lab coat', '라벤더 후드·흰 가운']]],
    ['자세', [['', '고르기'], ['sorting picture cards on a desk', '책상에서 그림 카드 정리'], ['waving at the viewer', '손 흔들기'], ['sitting and reading', '앉아서 읽기']]],
    ['배경', [['', '고르기'], ['bright laboratory with white walls', '밝은 연구실'], ['art studio with easels', '화실'], ['plain white background', '흰 바탕']]],
    ['화풍', [['', '고르기'], ['clean anime illustration', '깔끔한 애니 일러스트'], ['16-bit pixel art', '16비트 픽셀아트'], ['soft watercolor', '수채화']]]];
  var BAD = { 'school uniform': '교복', 'T-shirt with a big brand logo': '로고' };
  function slotUI(ctl, v, f) { return SLOTS.map(function (s, i) { return sel(ctl, s[0], s[1], v[i], function (x) { v[i] = x; f(); }); }); }
  function sentence(v) { return v.filter(Boolean).length ? 'Illustration. ' + [v[0], v[1] ? 'with ' + v[1] : '', v[2] ? 'wearing ' + v[2] : '', v[3], v[4] ? 'in a ' + v[4] : '', v[5] ? 'Style: ' + v[5] + '.' : ''].filter(Boolean).join(', ').replace(', Style', '. Style') : '(빈자리를 채우면 문장이 만들어집니다)'; }
  S.g0_template = function (host) {
    var g = scaffold(host, '빈자리 세 개(인물·외형·옷) = 3×3×4 = 36가지 — 분홍 점 = 금지어가 든 조합', ['인물', '외형', '옷']), v = ['', '', '', '', '', ''];
    function draw() { var items = [], pick = [SLOTS[0][1].findIndex(function (o) { return o[0] === v[0]; }), SLOTS[1][1].findIndex(function (o) { return o[0] === v[1]; }), SLOTS[2][1].findIndex(function (o) { return o[0] === v[2]; })];
      for (var a = 1; a <= 3; a++) for (var b = 1; b <= 3; b++) for (var c = 1; c <= 4; c++) { var on = a === pick[0] && b === pick[1] && c === pick[2], bad = BAD[SLOTS[2][1][c][0]];
        items.push({ p: [(a - 2) * 0.7, (b - 2) * 0.7, (c - 2.5) * 0.5], card: false, color: on ? '#e8590c' : (bad ? '#f2c1c1' : '#cfd6dd'), r: on ? 8 : 4, op: 0.9 }); }
      g.sp.items = items; g.sp.render();
      var bad = v.filter(function (x) { return BAD[x]; }).map(function (x) { return BAD[x]; }), miss = v.filter(function (x) { return !x; }).length;
      g.out.innerHTML = '<code>' + sentence(v) + '</code><br>빈자리 ' + (6 - miss) + '/6 채움' + (bad.length ? ' · <b class="fail">금지어: ' + bad.join(', ') + '</b> — 시리즈 방침(교복 느낌·로고 금지)에 걸립니다' : ' · 금지어 없음') +
        '<br>낱말 사전에 있는 것만 고를 수 있습니다. 사전에 없는 옷·자세는 이 틀로는 만들 수 없습니다.'; }
    slotUI(g.ctl, v, draw); draw();
  };
  /* 3부: 조합 폭발 */
  S.g0_explode = function (host) {
    var g = scaffold(host, '조립할 수 있는 얼굴 192가지 — 이름(조립 규칙)이 있는 것은 3가지'), showAll = false;
    var KEYS = []; HAIR.forEach(function (h) { EYE.forEach(function (e) { [0, 2].forEach(function (b) { [0, 1].forEach(function (s) { [0, 1].forEach(function (hb) { [0, 1].forEach(function (rb) { KEYS.push({ hair: h[0], eyes: e[0], buns: b, streak: s, headband: hb, ribbon: rb }); }); }); }); }); }); });
    function draw() { var J = KEYS.map(function (p) { return RC.judge(D.rules, RC.measure(RC.assemble(p))); }), cnt = { haru: 0, sia: 0, moa: 0, unknown: 0 }; J.forEach(function (j) { cnt[j]++; });
      g.sp.items = KEYS.map(function (p, i) { var acc = p.buns / 2 + p.streak * 2 + p.headband * 4 + p.ribbon * 8; return { p: [(HAIR.findIndex(function (h) { return h[0] === p.hair; }) - 1.5) * 0.5, (EYE.findIndex(function (e) { return e[0] === p.eyes; }) - 1) * 0.7, (acc - 7.5) / 8.5], card: false, color: RC.WHO[J[i]][1], r: recipeName(p) ? 8 : 3, op: recipeName(p) ? 1 : 0.55 }; }); g.sp.render();
      g.out.innerHTML = '부품: 머리색 4 × 눈 3 × 번 2 × 앞머리 줄 2 × 머리띠 2 × 리본 2 = <b>192</b>가지 · 조립 규칙(이름)이 있는 것 <b>3</b>가지(큰 점)' +
        '<br>분류 0 판정기로 재면: 하루 <b>' + cnt.haru + '</b> · 시아 <b>' + cnt.sia + '</b> · 모아 <b>' + cnt.moa + '</b> · 모름 ' + cnt.unknown + ' — 판정기는 머리색만 보므로, 장식이 뒤섞인 얼굴도 누군가로 판정합니다.';
      g.grid.innerHTML = ''; if (showAll) KEYS.forEach(function (p, i) { var cv = RC.toCanvas(RC.assemble(p), 40); cv.title = RC.WHO[J[i]][0]; g.grid.appendChild(cv); }); }
    chk(g.ctl, '192가지 얼굴 모두 그려 보기', false, function (c) { showAll = c; draw(); }); draw();
  };
  /* 4부: 규칙에 없는 그림 */
  var REQ = [
    ['흑백 만화로 그린 하루', function () { return gray(RC.assemble(D.recipes.haru)); }, '화풍 규칙이 없어 색만 뺐더니 머리색 숫자가 사라졌다'],
    ['밤 조명 아래의 시아', function () { return RC.assemble(D.recipes.sia, 0.45); }, '조명 규칙이 없어 전체를 어둡게만 했다'],
    ['하루 머리에 모아의 머리띠와 리본', function () { var p = JSON.parse(JSON.stringify(D.recipes.haru)); p.headband = 1; p.ribbon = 1; return RC.assemble(p); }, '부품끼리 부딪친다: 번과 머리띠가 같은 자리에 놓인다'],
    ['모자를 쓴 모아', function () { var px = RC.assemble(D.recipes.moa); for (var y = 0; y < 9; y++) for (var x = 4; x < 36; x++) { var k = (y * 40 + x) * 3; px[k] = 0.35; px[k + 1] = 0.3; px[k + 2] = 0.28; } return px; }, '모자 부품을 머리 위에 덮어 붙였다 — 머리 영역이 모자색이 된다'],
    ['옆모습 시아', null, '옆모습 틀(부품 자리)이 없어 조립할 수 없다']];
  S.g0_outside = function (host) {
    var g = scaffold(host, '규칙에 없는 요청을 억지로 조립하면 상자 밖이나 엉뚱한 상자로 떨어진다'), k = 0;
    function draw() { var r = REQ[k], px = r[1] ? r[1]() : null, f = px ? RC.measure(px) : null, j = f ? RC.judge(D.rules, f) : null, q = f ? RC.to3(f) : null;
      g.sp.items = bg(); g.sp.extras = function (api, layer) { if (layer === 'front') { boxes(api); if (q) { api.flag(q, '#c9302c'); api.line(q, [q[0], -1, q[2]], { stroke: '#c9302c', 'stroke-dasharray': '3 3' }); } } }; g.sp.render();
      g.grid.innerHTML = ''; if (px) figc(g.grid, RC.toCanvas(px, 120), '억지로 조립한 얼굴');
      g.out.innerHTML = '요청: <b>' + r[0] + '</b><br>' + (px ? '조립 엔진: ' + r[2] + '<br>분류 0 판정기: <b>' + RC.WHO[j][0] + '</b> (' + RC.why(D.rules, f) + ')' : '<b>조립할 규칙 없음</b> — ' + r[2]); }
    sel(g.ctl, '요청', REQ.map(function (r, i) { return [i, r[0]]; }), 0, function (v) { k = +v; draw(); }); draw();
  };
  /* 5부: 말로 다 적을 수 없는 손맛 */
  S.g0_tacit = function (host) {
    var g = scaffold(host, '조립한 얼굴 대 배워서 그린 얼굴 — 실제 얼굴과 얼마나 가까운가'), who = 'haru';
    function engFace(c) { if (typeof FACE_RAW === 'undefined') return null; var R = FACE_RAW, idx = []; R.lab.forEach(function (l, i) { if (l === c) idx.push(i); });
      var z = new Array(R.K).fill(0); idx.forEach(function (i) { for (var j = 0; j < R.K; j++) z[j] += R.codes[i][j] / idx.length; });
      var mu = atob(R.mean), q = atob(R.comp), D3 = R.N * R.N * 3, o = new Float32Array(D3); for (var i = 0; i < D3; i++) o[i] = mu.charCodeAt(i) / 255;
      for (j = 0; j < R.K; j++) for (i = 0; i < D3; i++) { var b = q.charCodeAt(j * D3 + i); b = b > 127 ? b - 256 : b; o[i] += z[j] * b * R.sc[j]; } return o; }
    function draw() { var a = RC.assemble(D.recipes[who]), e = engFace(who), t = D.tacit[who], fa = RC.to3(RC.measure(a)), fe = e ? RC.to3(RC.measure(e)) : null;
      g.sp.items = F.map(function (f, i) { return { p: P3[i], img: CARD + D.name[i], card: L[i] === who && !!CS[i], color: L[i] === who ? RC.WHO[who][1] : '#dfe4ea', r: 3, op: L[i] === who ? 0.8 : 0.2 }; });
      g.sp.extras = function (api, layer) { if (layer === 'front') { api.flag(fa, '#c9302c'); if (fe) api.flag(fe, '#0f8f84'); } }; g.sp.render();
      g.grid.innerHTML = ''; figc(g.grid, RC.toCanvas(a, 120), '규칙으로 조립'); if (e) figc(g.grid, RC.toCanvas(e, 120), '얼굴 엔진(생성 1)이 그린 평균');
      g.out.innerHTML = RC.WHO[who][0] + '의 실제 얼굴 가장 가까운 10장과의 평균 차이: 조립한 얼굴 <b>' + t.asm.toFixed(4) + '</b> · 배워서 그린 얼굴 <b>' + t.eng.toFixed(4) + '</b> (작을수록 가깝다)' +
        '<br>붉은 깃발 = 조립한 얼굴, 초록 깃발 = 배워서 그린 얼굴. 선생님의 "선을 조금 빼"처럼 규칙으로 다 적지 못한 차이가 이 숫자에 남습니다.'; }
    sel(g.ctl, '인물', [['haru', '하루'], ['sia', '시아'], ['moa', '모아']], who, function (v) { who = v; draw(); }); draw();
  };
  /* 연습장 */
  S.g0_bench = function (host) {
    var wrap = el('div', null, 'bench'); host.appendChild(wrap); var done = {};
    function board(title, goal, color) { var b = el('section', null, 'wb ' + color); b.appendChild(el('h3', title)); b.appendChild(el('p', goal, 'goal')); var ctl = el('div', null, 'ctl'), out = el('div', null, 'out'); b.appendChild(ctl); b.appendChild(out); wrap.appendChild(b); return { ctl: ctl, out: out, b: b }; }
    function pass(key, ok, out, msg) { if (ok) done[key] = 1; out.innerHTML += '<br>' + (ok ? '<b class="pass">합격</b> ' : '<b class="fail">아직</b> ') + msg; var m = document.getElementById('bench-sum'); if (m) m.textContent = Object.keys(done).length + '/4'; }
    /* 1. 부품 조립대 */
    var A = board('1. 부품 조립대', '세 인물의 부품을 골라 조립하고, 밝기를 바꾼 6장씩(18장)을 분류 0 판정기가 15장 이상 맞히게 하기', 'blue'), gA = el('div', null, 'grid'), touched = false;
    var PA = { haru: { hair: 'charcoal', eyes: 'gray', buns: 0, streak: 0, headband: 0, ribbon: 0 }, sia: { hair: 'charcoal', eyes: 'gray', buns: 0, streak: 0, headband: 0, ribbon: 0 }, moa: { hair: 'charcoal', eyes: 'gray', buns: 0, streak: 0, headband: 0, ribbon: 0 } };
    var SH = [0.8, 0.88, 0.96, 1.04, 1.12, 1.2];
    function drawA() { var ok = 0; gA.innerHTML = ''; ['haru', 'sia', 'moa'].forEach(function (c) { SH.forEach(function (s, i) { var px = RC.assemble(PA[c], s), j = RC.judge(D.rules, RC.measure(px)); if (j === c) ok++; if (i === 2) { var cv = RC.toCanvas(px, 72); figc(gA, cv, RC.WHO[c][0] + ' → ' + RC.WHO[j][0]); } }); });
      A.out.innerHTML = '18장 중 판정기가 맞힌 수 <b>' + ok + '</b>'; pass('a', touched && ok >= 15, A.out, '기준: 15장 이상(직접 조작해야 판정)'); }
    ['haru', 'sia', 'moa'].forEach(function (c) { var row = el('div', '<b>' + RC.WHO[c][0] + '</b> ', 'ctl'); A.ctl.appendChild(row); partsUI(row, PA[c], function () { touched = true; drawA(); }); });
    A.b.insertBefore(gA, A.out); drawA();
    /* 2. 프롬프트 조립대 */
    var B = board('2. 프롬프트 조립대', '목표: "모아가 밝은 연구실 책상에서 그림 카드를 정리하는 애니 일러스트" — 빈자리 6개를 모두 채우고 금지어 0개', 'blue'), vb = ['', '', '', '', '', ''], tB = false;
    function drawB() { var bad = vb.filter(function (x) { return BAD[x]; }).length, full = vb.every(Boolean), right = vb[0].indexOf('Moa') === 0 && vb[3].indexOf('sorting') === 0 && vb[4].indexOf('bright') === 0 && vb[1].indexOf('ash') === 0;
      B.out.innerHTML = '<code>' + sentence(vb) + '</code><br>채움 ' + vb.filter(Boolean).length + '/6 · 금지어 ' + bad + '개 · 목표와 맞는 인물·외형·자세·배경: ' + (right ? '예' : '아직'); pass('b', tB && full && !bad && right, B.out, '기준: 6/6, 금지어 0, 목표와 맞음'); }
    slotUI(B.ctl, vb, function () { tB = true; drawB(); }); drawB();
    /* 3. 폭발 계산기 */
    var C = board('3. 폭발 계산기', '부품 종류 5개 × 값 4가지(1,024가지), 조립 규칙 예산 100개. 규칙 하나가 정하는 부품 수를 줄여(나머지 "아무거나") 덮는 비율 50% 이상', 'green'), sfix = 5, tC = false;
    function drawC() { var each = Math.pow(4, 5 - sfix), cov = Math.min(1, 100 * each / 1024);
      C.out.innerHTML = '규칙 하나가 정하는 부품 <b>' + sfix + '</b>개 → 덮는 조합 <b>' + each + '</b>가지 · 100개로 <b>' + (cov * 100).toFixed(1) + '%</b>' + (sfix < 5 ? '<br>대신 "아무거나"로 둔 부품은 규칙이 정하지 않으니, 조립한 얼굴이 누구인지 흐려집니다(3부: 장식이 뒤섞여도 판정은 머리색만 봄).' : '');
      pass('c', tC && cov >= 0.5, C.out, '기준: 50% 이상'); }
    rng(C.ctl, '규칙 하나가 정하는 부품 수', 1, 5, 1, 5, function (x) { sfix = x; tC = true; drawC(); }); drawC();
    /* 4. 예외 진단 데스크 */
    var E = board('4. 예외 진단 데스크', '어색하게 조립된 얼굴 다섯 장 — 원인 고르기', 'blue'), gE = el('div', null, 'grid'), ans = {};
    var OPT = [['', '고르세요'], ['0', '화풍 규칙이 없어 색만 뺐다'], ['1', '조명 규칙이 없어 어둡게만 했다'], ['2', '부품끼리 같은 자리에서 부딪친다'], ['3', '덮어 붙인 부품이 머리 영역을 가렸다'], ['4', '부품 자리(틀)가 없어 조립할 수 없다']];
    var ORDER = [2, 0, 4, 1, 3];
    function drawE() { var ok = ORDER.filter(function (k, i) { return ans[i] === String(k); }).length; E.out.innerHTML = '맞힌 원인 <b>' + ok + '</b>/5'; pass('d', ok === 5, E.out, '기준: 5/5'); }
    ORDER.forEach(function (k, i) { var r = REQ[k], f = el('figure'); if (r[1]) f.appendChild(RC.toCanvas(r[1](), 72)); else f.appendChild(el('div', '조립 불가', 'ph-img'));
      f.appendChild(el('figcaption', r[0])); var s = el('select'); OPT.forEach(function (o) { var op = el('option', o[1]); op.value = o[0]; s.appendChild(op); }); s.addEventListener('change', function () { ans[i] = s.value; drawE(); }); f.appendChild(s); gE.appendChild(f); });
    E.b.insertBefore(gE, E.out); drawE();
    wrap.insertBefore(el('p', '합격한 작업대: <b id="bench-sum">0/4</b>', 'small'), wrap.firstChild);
  };
  document.querySelectorAll('[data-scene]').forEach(function (h) { var f = S[h.dataset.scene]; if (f) f(h, null); });
})();
