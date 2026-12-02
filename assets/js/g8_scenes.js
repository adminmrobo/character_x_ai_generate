/* 생성 특별편 3 · 연구실 히어로즈 — 게임 캐릭터 에셋과 이펙트. 모든 숫자는 페이지 안 코드로 계산 */
(function () {
  var S = {};
  function el(t, a, h) { var e = document.createElement(t); if (a) for (var k in a) e.setAttribute(k, a[k]); if (h != null) e.innerHTML = h; return e; }
  function slider(box, label, min, max, step, val, on) { var w = el('div', { class: 'ctl' }), s = el('input', { type: 'range', min: min, max: max, step: step, value: val, 'aria-label': label }), v = el('b');
    w.appendChild(el('span', null, label + ' ')); w.appendChild(s); w.appendChild(v); box.appendChild(w); s.addEventListener('input', function () { v.textContent = ' ' + s.value; on(+s.value); }); v.textContent = ' ' + val; return s; }
  function btns(box, list, cur, on) { var w = el('div', { class: 'ctl' }); list.forEach(function (x) { var b = el('button', { type: 'button' }, x[1]); if (x[0] === cur) b.className = 'on';
      b.onclick = function () { w.querySelectorAll('button').forEach(function (y) { y.className = ''; }); b.className = 'on'; on(x[0]); }; w.appendChild(b); }); box.appendChild(w); }

  /* 1부 · 팔 각도와 겨드랑이 */
  S.g8_tpose = function (h) {
    var ang = 90, out = el('div', { class: 'out' }), svg = el('div');
    slider(h, '팔을 든 각도(°, 몸에 붙임 = 0)', 0, 90, 1, ang, function (v) { ang = v; draw(); });
    h.appendChild(svg); h.appendChild(out);
    function draw() {
      var a = ang * Math.PI / 180, L = 70, sx = 160, sy = 70;
      function arm(dir) { return '<line x1="' + (sx + dir * 22) + '" y1="' + sy + '" x2="' + (sx + dir * (22 + L * Math.sin(a))) + '" y2="' + (sy + L * Math.cos(a)) + '" stroke="#e86fa0" stroke-width="10" stroke-linecap="round"/>'; }
      svg.innerHTML = '<svg viewBox="0 0 320 210" width="100%" style="max-width:400px"><circle cx="160" cy="38" r="22" fill="#fde2cf" stroke="#333"/><rect x="138" y="62" width="44" height="70" rx="10" fill="#b9a3e3" stroke="#333"/>' + arm(-1) + arm(1)
        + '<line x1="150" y1="132" x2="146" y2="195" stroke="#3b5b8f" stroke-width="10"/><line x1="170" y1="132" x2="174" y2="195" stroke="#3b5b8f" stroke-width="10"/></svg>';
      var gap = 2 * 70 * Math.sin(a / 2);   // 어깨에서 70 떨어진 팔 끝과 옆구리 사이 거리(현의 길이)
      out.innerHTML = '팔 끝과 옆구리 사이 <b>' + gap.toFixed(0) + '</b>(단위: 그림 화소). ' + (ang >= 80 ? '<b>T포즈</b>: 겨드랑이 면이 벌어져 있어 뼈대를 심고 면을 나누기 쉽습니다.' : ang >= 35 ? '<b>A포즈</b>: 어깨 면이 덜 늘어나 실제 움직임에 가깝습니다. 요즘은 A포즈로 만들기도 합니다.' : '팔이 몸에 붙어 겨드랑이 면이 겹칩니다. 뼈대를 심을 때 팔과 몸통을 나누기 어렵습니다.')
        + ' <span class="small">현의 길이 = 2 · 팔 길이 · sin(각도/2)</span>';
    }
    draw();
  };

  /* 2부 · 채널 묶기(MRA) */
  S.g8_mra = function (h) {
    var on = { r: true, g: true, b: true }, cv = el('canvas', { width: 240, height: 240, style: 'width:240px;max-width:100%;border-radius:8px;image-rendering:pixelated' }), out = el('div', { class: 'out' }), w = el('div', { class: 'ctl' });
    [['r', 'R = 금속'], ['g', 'G = 거칠기'], ['b', 'B = 그늘(AO)']].forEach(function (x) { var l = el('label'), c = el('input', { type: 'checkbox', checked: 'checked' }); c.onchange = function () { on[x[0]] = c.checked; draw(); }; l.appendChild(c); l.appendChild(document.createTextNode(' ' + x[1] + ' ')); w.appendChild(l); });
    var sz = el('div', { class: 'ctl' }); h.appendChild(w); h.appendChild(cv); h.appendChild(out);
    var N = 60, M = [], R2 = [], A = [];
    for (var y = 0; y < N; y++) for (var x = 0; x < N; x++) { var dx = x - 30, dy = y - 30, d = Math.sqrt(dx * dx + dy * dy);
      M.push(d > 18 && d < 23 ? 255 : 0);                              // 금속: 고리 장식
      R2.push(Math.round(80 + 120 * ((x * 7 + y * 13) % 17) / 17));       // 거칠기: 천 결
      A.push(Math.round(255 - Math.max(0, 60 - Math.min(x, y, N - 1 - x, N - 1 - y) * 4) * 2)); } // 그늘: 가장자리가 어둡게
    function draw() {
      var ctx = cv.getContext('2d'), im = ctx.createImageData(N, N);
      for (var i = 0; i < N * N; i++) { im.data[i * 4] = on.r ? M[i] : 0; im.data[i * 4 + 1] = on.g ? R2[i] : 0; im.data[i * 4 + 2] = on.b ? A[i] : 0; im.data[i * 4 + 3] = 255; }
      var t = document.createElement('canvas'); t.width = N; t.height = N; t.getContext('2d').putImageData(im, 0, 0); ctx.imageSmoothingEnabled = false; ctx.drawImage(t, 0, 0, 240, 240);
      var px = 4096 * 4096, mb = px / 1048576;
      out.innerHTML = '흑백 지도 세 장(금속 · 거칠기 · 그늘)을 색 지도 한 장의 빨강 · 초록 · 파랑 자리에 나눠 담습니다. 끄면 그 채널이 0이 됩니다.<br>4K 기준: 흑백 한 장 ' + mb + 'MB × 3 = ' + (3 * mb) + 'MB → 묶은 한 장도 ' + (3 * mb) + 'MB(압축 전). '
        + '<b>바이트는 같고, 파일 수와 읽는 횟수가 3 → 1로 줍니다.</b> <span class="small">4096 × 4096 = ' + px.toLocaleString() + '화소, 채널당 1바이트. 무늬는 설명용으로 코드가 그린 것입니다.</span>';
    }
    draw();
  };

  /* 3부 · 입자 이펙트 + 효과음(Web Audio로 합성) */
  var FX = { haru: ['쌍둥이 번 회오리', ['#e86fa0', '#2b3a8f', '#ffd1e3'], 'spin'], sia: ['먹선 일격', ['#111', '#555', '#cfd6e6'], 'wave'], moa: ['리본 폭풍', ['#ffffff', '#f3d58a', '#fff3c4'], 'storm'], fly: ['겹눈 스캐너 · 케이블 폭주', ['#ff3b3b', '#19c7b5', '#7fffd4'], 'scan'] };
  function sfx(kind) {
    var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return; var ac = S._ac || (S._ac = new AC()), t = ac.currentTime, o = ac.createOscillator(), g = ac.createGain();
    var f = { spin: [300, 900, 'sawtooth'], wave: [120, 60, 'triangle'], storm: [700, 1400, 'sine'], scan: [1200, 200, 'square'] }[kind];
    o.type = f[2]; o.frequency.setValueAtTime(f[0], t); o.frequency.exponentialRampToValueAtTime(f[1], t + 0.6); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.15, t + 0.05); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.7);
    o.connect(g); g.connect(ac.destination); o.start(t); o.stop(t + 0.75);
  }
  S.g8_vfx = function (h) {
    var who = 'haru', cnt = 150, life = 60, spd = 2, cv = el('canvas', { width: 480, height: 270, style: 'width:100%;max-width:480px;background:#111;border-radius:8px' }), out = el('div', { class: 'out' }), ps = [], tick = 0;
    btns(h, [['haru', '하루'], ['sia', '시아'], ['moa', '모아'], ['fly', '초파리(빌런)']], who, function (v) { who = v; ps = []; info(); });
    slider(h, '입자 수', 10, 400, 10, cnt, function (v) { cnt = v; info(); });
    slider(h, '수명(프레임)', 10, 150, 5, life, function (v) { life = v; info(); });
    slider(h, '속도', 0.5, 6, 0.5, spd, function (v) { spd = v; info(); });
    var sb = el('button', { type: 'button' }, '효과음 듣기'); sb.onclick = function () { sfx(FX[who][2]); }; var w = el('div', { class: 'ctl' }); w.appendChild(sb); h.appendChild(w);
    h.appendChild(cv); h.appendChild(out);
    function spawn() { var k = FX[who][2], c = FX[who][1], a = Math.random() * Math.PI * 2, p = { x: 240, y: 135, vx: Math.cos(a) * spd, vy: Math.sin(a) * spd, age: 0, c: c[Math.floor(Math.random() * 3)], a: a, r: 0 };
      if (k === 'wave') { p.x = 40; p.y = 200; p.vx = spd * (1 + Math.random()); p.vy = -spd * Math.random(); }
      if (k === 'scan') { p.x = 240; p.y = 60; p.vx = (Math.random() - 0.5) * spd * 2; p.vy = spd * (0.5 + Math.random()); }
      return p; }
    function step() {
      if (!document.body.contains(cv)) return; var ctx = cv.getContext('2d'), k = FX[who][2]; ctx.fillStyle = 'rgba(17,17,17,0.35)'; ctx.fillRect(0, 0, 480, 270);
      var add = Math.ceil(cnt / life); for (var i = 0; i < add && ps.length < cnt; i++) ps.push(spawn());
      ps = ps.filter(function (p) { p.age++; if (k === 'spin') { p.a += 0.08; p.r += spd * 0.8; p.x = 240 + Math.cos(p.a) * p.r; p.y = 135 + Math.sin(p.a) * p.r * 0.6; }
        else if (k === 'storm') { p.x += p.vx + Math.sin(p.age / 6) * 1.5; p.y += p.vy * 0.6; } else { p.x += p.vx; p.y += p.vy; if (k === 'wave') p.vy += 0.03; }
        var al = 1 - p.age / life; ctx.globalAlpha = Math.max(0, al); ctx.fillStyle = p.c; ctx.beginPath(); ctx.arc(p.x, p.y, k === 'storm' ? 3 : 2.2, 0, 7); ctx.fill(); return p.age < life; });
      ctx.globalAlpha = 1; tick++; if (tick % 15 === 0) live.textContent = ' · 지금 화면의 입자 ' + ps.length + '개'; requestAnimationFrame(step);
    }
    var live = el('span'); function info() { out.innerHTML = '<b>' + FX[who][0] + '</b> — 프레임마다 ' + Math.ceil(cnt / life) + '개씩 생기고 ' + life + '프레임 뒤 사라집니다. 오래 지나면 화면의 입자는 약 ' + Math.min(cnt, Math.ceil(cnt / life) * life) + '개(생성 속도 × 수명)로 일정해집니다. '; out.appendChild(live);
      out.appendChild(el('span', { class: 'small' }, ' 효과음은 그림 API로 만들 수 없어 브라우저의 Web Audio로 그 자리에서 합성합니다(높이가 미끄러지는 소리 하나).')); }
    info(); step();
  };

  /* 4부 · 거리에 따라 LOD 고르기 */
  S.g8_lod = function (h) {
    var d = 8, out = el('div', { class: 'out' }), bar = el('div');
    slider(h, '카메라와의 거리(m)', 1, 40, 1, d, function (v) { d = v; draw(); });
    h.appendChild(bar); h.appendChild(out);
    var L = [['LOD0', 50000, 5], ['LOD1', 20000, 15], ['LOD2', 5000, 30], ['숨김', 0, 1e9]];
    function draw() {
      var l = L.find(function (x) { return d <= x[2]; }), H = 1.6, fov = 60 * Math.PI / 180, px = 1080 * H / (2 * d * Math.tan(fov / 2));
      bar.innerHTML = '<svg viewBox="0 0 400 60" width="100%" style="max-width:480px">' + [[0, 5, '#0f8f5a'], [5, 15, '#2b6cb0'], [15, 30, '#b7791f'], [30, 40, '#999']].map(function (s) { return '<rect x="' + s[0] * 10 + '" y="10" width="' + (s[1] - s[0]) * 10 + '" height="20" fill="' + s[2] + '"/>'; }).join('')
        + '<line x1="' + d * 10 + '" y1="4" x2="' + d * 10 + '" y2="40" stroke="#000" stroke-width="3"/><text x="' + d * 10 + '" y="54" font-size="11" text-anchor="middle">' + d + 'm</text></svg>';
      out.innerHTML = '거리 ' + d + 'm → <b>' + l[0] + '</b>' + (l[1] ? ' (삼각형 ' + l[1].toLocaleString() + '개)' : '') + '. 키 1.6m 인물이 화면(세로 1080화소, 시야 60°)에서 <b>' + px.toFixed(0) + '화소</b>로 보입니다'
        + (l[1] ? ' — 화소 하나에 삼각형 ' + (l[1] / (px * px * 0.35)).toFixed(2) + '개쯤.' : '.') + ' 작게 보일수록 삼각형을 줄여도 차이가 안 보입니다. <span class="small">화면 높이 = 1080 × 키 ÷ (2 × 거리 × tan(시야/2)). 인물이 화면 사각형의 35%를 차지한다고 보았습니다. 거리 기준은 예시 명세의 값입니다.</span>';
    }
    draw();
  };

  /* 5부 · 보스전(연습장): 세 기술을 모두 써야 KO */
  S.g8_boss = function (h) {
    var hp = 100, used = {}, out = el('div', { class: 'out' }), w = el('div', { class: 'ctl' });
    var SK = [['haru', '쌍둥이 번 회오리', 30, 'spin'], ['sia', '먹선 일격', 30, 'wave'], ['moa', '리본 폭풍', 30, 'storm']];
    SK.forEach(function (s) { var b = el('button', { type: 'button' }, s[1]); b.onclick = function () { if (used[s[0]]) { out.innerHTML = '같은 기술은 한 번만 — 다른 사람의 기술을 쓰세요.'; return; } used[s[0]] = 1; hp -= s[2]; sfx(s[3]); b.className = 'on'; draw(); }; w.appendChild(b); });
    var fin = el('button', { type: 'button' }, '합체 필살기'); fin.onclick = function () { if (Object.keys(used).length < 3) { out.innerHTML = '세 사람의 기술을 먼저 모두 써야 합체 필살기가 열립니다.'; return; } hp = 0; sfx('storm'); draw(); }; w.appendChild(fin);
    h.appendChild(w); h.appendChild(out);
    function draw() {
      var ko = hp <= 0; out.innerHTML = '빌런 초파리 + 메카 주판봇 체력 <b>' + Math.max(0, hp) + '</b>/100' + (ko ? ' — <b class="pass">KO! (다친 곳은 없습니다)</b>' : hp === 10 ? ' — 남은 10은 합체 필살기로.' : '');
      h.dataset.pass = ko ? '1' : '0';
    }
    draw();
  };

  document.querySelectorAll('[data-scene]').forEach(function (x) { var f = S[x.dataset.scene]; if (f) f(x); });
})();
