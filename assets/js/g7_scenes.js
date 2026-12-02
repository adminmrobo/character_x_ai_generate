/* 생성 특별편 2 · 3D 프린터로 2등신 피규어. 모든 숫자는 페이지 안 코드로 계산(재료·속도는 예시값) */
(function () {
  var S = {};
  function el(t, a, h) { var e = document.createElement(t); if (a) for (var k in a) e.setAttribute(k, a[k]); if (h != null) e.innerHTML = h; return e; }
  function slider(box, label, min, max, step, val, on) { var w = el('div', { class: 'ctl' }), s = el('input', { type: 'range', min: min, max: max, step: step, value: val, 'aria-label': label }), v = el('b');
    w.appendChild(el('span', null, label + ' ')); w.appendChild(s); w.appendChild(v); box.appendChild(w); s.addEventListener('input', function () { v.textContent = ' ' + s.value; on(+s.value); }); v.textContent = ' ' + val; return s; }
  function btns(box, list, cur, on) { var w = el('div', { class: 'ctl' }); list.forEach(function (x) { var b = el('button', { type: 'button' }, x[1]); if (x[0] === cur) b.className = 'on';
      b.onclick = function () { w.querySelectorAll('button').forEach(function (y) { y.className = ''; }); b.className = 'on'; on(x[0]); }; w.appendChild(b); }); box.appendChild(w); }
  window.G7 = window.G7 || {};

  /* 1부 · 같은 정면, 다른 옆모습 */
  S.g7_views = function (h) {
    var depth = 1, out = el('div', { class: 'out' }), svg = el('div');
    slider(h, '머리 앞뒤 두께(정면 폭 대비)', 0.2, 1.2, 0.05, 1, function (v) { depth = v; draw(); });
    h.appendChild(svg); h.appendChild(out);
    function draw() {
      var r = 60, d = r * depth;
      svg.innerHTML = '<svg viewBox="0 0 420 200" width="100%" style="max-width:520px"><text x="70" y="16" font-size="12" text-anchor="middle">정면</text><text x="300" y="16" font-size="12" text-anchor="middle">옆</text>'
        + '<circle cx="70" cy="100" r="' + r + '" fill="#f6c6d6" stroke="#333"/><ellipse cx="300" cy="100" rx="' + d + '" ry="' + r + '" fill="#f6c6d6" stroke="#333"/>'
        + '<line x1="150" y1="100" x2="210" y2="100" stroke="#999" stroke-dasharray="4 3"/></svg>';
      var v = 4 / 3 * Math.PI * 15 * 15 * (15 * depth) / 1000;
      out.innerHTML = '정면은 언제나 같은 원(지름 30mm)입니다. 그런데 옆에서 본 두께가 ' + depth.toFixed(2) + '배이면 머리 부피는 <b>' + v.toFixed(2) + ' cm³</b>(둥근 머리 ' + (4 / 3 * Math.PI * 3.375).toFixed(2) + ' cm³의 ' + Math.round(depth * 100) + '%)입니다. '
        + '정면 그림 한 장으로는 이 값을 정할 수 없습니다. 그래서 옆과 뒤 그림(3면도)을 먼저 만듭니다. <span class="small">타원체 부피 = 4/3 · π · a · b · c, a = b = 15mm</span>';
    }
    draw();
  };

  /* 2부 · 부품으로 나누기 */
  S.g7_parts = function (h) {
    var gap = 0, out = el('div', { class: 'out' }), svg = el('div');
    var P = [['뒷머리', 0, -78, 64, 52, '#e88fb1'], ['머리', 0, -70, 54, 50, '#fde2cf'], ['얼굴판', 0, -64, 34, 28, '#fff3ea'], ['앞머리', 0, -96, 58, 20, '#e86fa0'],
      ['몸통', 0, -18, 34, 38, '#b9a3e3'], ['왼팔', -26, -18, 12, 30, '#fde2cf'], ['오른팔', 26, -18, 12, 30, '#fde2cf'], ['왼다리', -9, 16, 12, 28, '#3b5b8f'], ['오른다리', 9, 16, 12, 28, '#3b5b8f'], ['받침', 0, 40, 60, 10, '#cde8f5']];
    slider(h, '벌리기', 0, 30, 1, 0, function (v) { gap = v; draw(); });
    h.appendChild(svg); h.appendChild(out);
    function draw() {
      var g = P.map(function (p, i) { var ang = Math.atan2(p[2] + 20, p[1] || 0.001), k = gap / 10; var x = 160 + p[1] * (1 + k * 0.5) - p[3] / 2, y = 130 + p[2] * (1 + k * 0.35) - p[4] / 2;
        return '<rect x="' + x + '" y="' + y + '" width="' + p[3] + '" height="' + p[4] + '" rx="8" fill="' + p[5] + '" stroke="#444"/>' + (gap > 12 ? '<text x="' + (x + p[3] / 2) + '" y="' + (y + p[4] / 2 + 4) + '" font-size="10" text-anchor="middle">' + p[0] + '</text>' : ''); }).join('');
      svg.innerHTML = '<svg viewBox="0 0 320 230" width="100%" style="max-width:420px">' + g + '</svg>';
      out.innerHTML = '부품 ' + P.length + '개, 이음 자리 9곳(목 1 · 어깨 2 · 엉덩이 2 · 얼굴판 1 · 앞머리 1 · 뒷머리 1 · 받침 1). 자르는 자리는 <b>머리카락 가르마 · 옷 이음매 · 관절</b>처럼 원래 선이 있는 곳을 고릅니다. 그러면 이음매가 눈에 덜 띄고, 부품마다 출력하기 좋은 방향으로 눕힐 수 있습니다.';
    }
    draw();
  };

  /* 3부 · 단면을 쌓아 부피 구하기(적분 = 얇은 판의 합) */
  S.g7_slice = function (h) {
    var dz = 2, fill = 20, out = el('div', { class: 'out' }), cv = el('canvas', { width: 420, height: 260, style: 'width:100%;max-width:420px' });
    var R = 15, B = 18, Ht = 22, Rt = 9, Rb = 12;   // 머리: 반지름 15mm 구 / 몸통: 높이 22mm, 위 반지름 9, 아래 12 (원뿔대)
    slider(h, '층 높이 Δz (mm)', 0.1, 6, 0.1, dz, function (v) { dz = v; draw(); });
    slider(h, '속 채우기(%)', 10, 100, 5, fill, function (v) { fill = v; draw(); });
    h.appendChild(cv); h.appendChild(out);
    function area(z) { if (z < Ht) { var r = Rb + (Rt - Rb) * z / Ht; return Math.PI * r * r; } var u = z - Ht - R; if (Math.abs(u) > R) return 0; return Math.PI * (R * R - u * u); }
    function draw() {
      var top = Ht + 2 * R, n = Math.ceil(top / dz), sum = 0, ctx = cv.getContext('2d'); ctx.clearRect(0, 0, 420, 260);
      var sc = 260 / (top + 6);
      for (var i = 0; i < n; i++) { var z = (i + 0.5) * dz, a = area(Math.min(z, top - 1e-9)); sum += a * dz; var r = Math.sqrt(a / Math.PI);
        ctx.fillStyle = i % 2 ? '#f4a6c2' : '#e88fb1'; ctx.fillRect(210 - r * sc * 2.2, 255 - (i + 1) * dz * sc, 2 * r * sc * 2.2, Math.max(1, dz * sc - 0.5)); }
      var exact = Math.PI * Ht / 3 * (Rb * Rb + Rb * Rt + Rt * Rt) + 4 / 3 * Math.PI * R * R * R;
      var vcm = sum / 1000, ecm = exact / 1000, g = vcm * 1.24 * (0.25 + 0.75 * fill / 100);
      out.innerHTML = '층 ' + n + '장 · 얇은 판 부피의 합 <b>' + vcm.toFixed(2) + ' cm³</b> (정확한 값 ' + ecm.toFixed(2) + ' cm³, 차이 ' + (Math.abs(vcm - ecm) / ecm * 100).toFixed(2) + '%). '
        + '재료 약 <b>' + g.toFixed(1) + ' g</b>, 층마다 ' + 45 + '초로 치면 출력 ' + Math.round(n * 45 / 60) + '분.<br><span class="small">V = ∫A(z)dz ≈ ΣA(zᵢ)·Δz — 층 높이가 곧 Δz입니다. 머리는 반지름 15mm 구, 몸통은 높이 22mm 원뿔대(반지름 12→9mm)로 단순화했습니다. '
        + 'PLA 밀도 1.24 g/cm³, 껍질 25% + 속 채우기 비율, 층당 45초는 예시값입니다.</span>';
      h.dataset.v = vcm.toFixed(3);
    }
    draw();
  };

  /* 4부 · 기울기와 서포트, 벽 두께 */
  S.g7_overhang = function (h) {
    var ang = 30, wall = 1.2, out = el('div', { class: 'out' }), svg = el('div');
    slider(h, '바닥에서 젖혀진 각도(°)', 0, 90, 1, ang, function (v) { ang = v; draw(); });
    slider(h, '벽 두께(mm)', 0.4, 3, 0.1, wall, function (v) { wall = v; draw(); });
    h.appendChild(svg); h.appendChild(out);
    function draw() {
      var a = ang * Math.PI / 180, L = 120, x2 = 150 + L * Math.sin(a), y2 = 170 - L * Math.cos(a), need = ang > 45;
      svg.innerHTML = '<svg viewBox="0 0 360 190" width="100%" style="max-width:420px"><line x1="20" y1="170" x2="340" y2="170" stroke="#555" stroke-width="3"/>'
        + '<line x1="150" y1="170" x2="150" y2="40" stroke="#bbb" stroke-dasharray="4 3"/><line x1="150" y1="170" x2="' + x2 + '" y2="' + y2 + '" stroke="' + (need ? '#d9363e' : '#0f8f5a') + '" stroke-width="8" stroke-linecap="round"/>'
        + (need ? Array.from({ length: 5 }, function (_, i) { var t = (i + 1) / 6, x = 150 + (x2 - 150) * t, y = 170 + (y2 - 170) * t; return '<line x1="' + x + '" y1="' + y + '" x2="' + x + '" y2="170" stroke="#999" stroke-width="2"/>'; }).join('') : '') + '</svg>';
      var per = Math.floor(wall / 0.4 + 1e-9);
      out.innerHTML = '수직에서 ' + ang + '° 기운 면: ' + (need ? '<b>45°를 넘어 아래가 비므로 서포트(회색 기둥)가 필요합니다.</b> 앞머리 끝, 팔, 치마 끝이 이런 자리입니다.' : '<b>45° 이하라 아래층이 위층을 받쳐 줍니다.</b>')
        + '<br>벽 두께 ' + wall.toFixed(1) + 'mm ÷ 노즐 0.4mm = 외벽 <b>' + per + '줄</b>' + (per < 2 ? ' — 너무 얇아 부러지거나 구멍이 나기 쉽습니다.' : ' — 작은 피규어에 알맞습니다.') + ' <span class="small">45° 규칙과 0.4mm 노즐은 흔히 쓰는 기준값입니다.</span>';
    }
    draw();
  };

  /* 5부 · 조립 순서(연습장) */
  S.g7_assemble = function (h) {
    var ORDER = ['받침', '다리', '몸통', '팔', '머리', '얼굴판', '뒷머리', '앞머리'], seq = [], out = el('div', { class: 'out' }), w = el('div', { class: 'ctl' });
    ORDER.slice().sort(function (a, b) { return a.localeCompare(b, 'ko'); }).forEach(function (p) { var b = el('button', { type: 'button' }, p); b.onclick = function () { if (seq.indexOf(p) < 0) { seq.push(p); b.className = 'on'; draw(); } }; w.appendChild(b); });
    var rs = el('button', { type: 'button' }, '다시'); rs.onclick = function () { seq = []; w.querySelectorAll('button').forEach(function (y) { y.className = ''; }); draw(); }; w.appendChild(rs);
    h.appendChild(w); h.appendChild(out);
    function draw() {
      var ok = 0; for (var i = 0; i < seq.length; i++) if (seq[i] === ORDER[i]) ok++;
      var pass = seq.length === ORDER.length && ok === ORDER.length;
      out.innerHTML = '고른 순서: ' + (seq.join(' → ') || '아직 없음') + '<br>제자리 ' + ok + '/' + ORDER.length + (pass ? ' — <b class="pass">합격</b>: 아래(받침)부터 올라가고, 얼굴판을 끼운 뒤 머리카락으로 덮습니다.' : seq.length === ORDER.length ? ' — 아래에서 위로, 안쪽에서 바깥쪽으로 다시 해 보세요.' : '');
      h.dataset.pass = pass ? '1' : '0';
    }
    draw();
  };

  document.querySelectorAll('[data-scene]').forEach(function (x) { var f = S[x.dataset.scene]; if (f) f(x); });
})();
