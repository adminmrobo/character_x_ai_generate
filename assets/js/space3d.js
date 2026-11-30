/* 복사본: character_x_ai/shared/space3d v1 */
/* 캐릭터 × 인공지능 · 공통 부품 — 3D 공간 엔진 v1 (2026-11-30, 새로 작성)
   그림 카드와 점을 3차원 공간에 놓고, 움직임(트윈)으로 알고리즘이 그림에 하는 일을 보여 준다.
   외부 라이브러리 없음. 좌표는 -1~1 정육면체 안. 바닥은 y = -1.

   사용:
     var sp = new Space3D(hostElement, {axes:['축1','축2','축3'], label:'설명', height:460});
     sp.items = [{p:[x,y,z], img:'url', color:'#e8590c', card:true, r:4, title:'툴팁'} ...];
     sp.extras = function(api){ api.flag([x,y,z], color); api.line(a,b,{}); api.plane(corners,{}); };
     sp.render();
     sp.tween(function(t){ ...t는 0→1... }, 900, done);
*/
(function (G) {
  var NS = 'http://www.w3.org/2000/svg';
  var VIEWS = { tilt: [-35, 22], front: [0, 0], side: [-90, 0], top: [0, 89] };
  var REDUCED = G.matchMedia && G.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function mk(tag, at, parent) { var e = document.createElementNS(NS, tag); for (var k in at) if (at[k] != null) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e; }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function rad(d) { return d * Math.PI / 180; }
  function ease(t) { return t * t * (3 - 2 * t); }

  function Space3D(host, o) {
    o = o || {};
    this.host = host; this.o = o; this.items = []; this.extras = null;
    var narrow = (host.clientWidth || 700) < 560;
    this.W = narrow ? 420 : 720; this.H = o.height || (narrow ? 460 : 470);
    this.yaw = rad(VIEWS.tilt[0]); this.pitch = rad(VIEWS.tilt[1]);
    this.S = Math.min(this.W, this.H) * 0.33; this.cx = this.W / 2; this.cy = this.H * 0.53;
    this.axes = o.axes || ['축 1', '축 2', '축 3'];
    host.innerHTML = '';
    var bar = document.createElement('div'); bar.className = 's3-views';
    bar.innerHTML = '<span>보는 방향</span>' + [['tilt', '비스듬히'], ['front', '정면'], ['side', '옆'], ['top', '위']].map(function (v, i) {
      return '<button type="button" data-view="' + v[0] + '"' + (i ? '' : ' class="on"') + '>' + v[1] + '</button>'; }).join('');
    host.appendChild(bar);
    this.svg = mk('svg', { viewBox: '0 0 ' + this.W + ' ' + this.H, role: 'img', 'aria-label': o.label || '3차원 공간', tabindex: 0, class: 's3-svg' }, host);
    this.g = mk('g', {}, this.svg);
    var self = this, drag = null;
    this.svg.addEventListener('pointerdown', function (e) { drag = [e.clientX, e.clientY]; if (self.svg.setPointerCapture) self.svg.setPointerCapture(e.pointerId); });
    this.svg.addEventListener('pointermove', function (e) { if (!drag) return; self.yaw -= (e.clientX - drag[0]) * 0.01; self.pitch = clamp(self.pitch + (e.clientY - drag[1]) * 0.01, rad(-10), rad(89)); drag = [e.clientX, e.clientY]; self.render(); });
    ['pointerup', 'pointercancel', 'pointerleave'].forEach(function (n) { self.svg.addEventListener(n, function () { drag = null; }); });
    this.svg.addEventListener('keydown', function (e) {
      var k = { ArrowLeft: [0.1, 0], ArrowRight: [-0.1, 0], ArrowUp: [0, -0.1], ArrowDown: [0, 0.1] }[e.key]; if (!k) return;
      e.preventDefault(); self.yaw += k[0]; self.pitch = clamp(self.pitch + k[1], rad(-10), rad(89)); self.render(); });
    var bs = bar.querySelectorAll('button');
    bs.forEach(function (b) { b.addEventListener('click', function () { bs.forEach(function (x) { x.classList.remove('on'); }); b.classList.add('on'); self.view(b.dataset.view); }); });
  }

  Space3D.prototype.pr = function (p) {
    var cy = Math.cos(this.yaw), sy = Math.sin(this.yaw), cp = Math.cos(this.pitch), sp = Math.sin(this.pitch);
    var rx = p[0] * cy - p[2] * sy, rz = p[0] * sy + p[2] * cy, ry = p[1] * cp - rz * sp, d = p[1] * sp + rz * cp;
    var f = 5 / (5 + d); return [this.cx + rx * this.S * f, this.cy - ry * this.S * f, d, f];
  };

  Space3D.prototype.view = function (name) {
    var t = VIEWS[name], y0 = this.yaw, p0 = this.pitch, dy = Math.atan2(Math.sin(rad(t[0]) - y0), Math.cos(rad(t[0]) - y0)), p1 = rad(t[1]), self = this;
    this.tween(function (e) { self.yaw = y0 + dy * e; self.pitch = p0 + (p1 - p0) * e; }, 450);
  };

  /* t: 0→1 로 바뀌며 fn(t)를 부르고 그때마다 다시 그린다 */
  Space3D.prototype.tween = function (fn, ms, done) {
    var self = this;
    if (REDUCED || !ms) { fn(1); this.render(); if (done) done(); return; }
    var t0 = null;
    function f(ts) { if (t0 == null) t0 = ts; var k = clamp((ts - t0) / ms, 0, 1); fn(ease(k)); self.render(); if (k < 1) requestAnimationFrame(f); else if (done) done(); }
    requestAnimationFrame(f);
  };

  Space3D.prototype.frame = function () {
    var g = this.g, self = this, L = function (a, b, at) { var A = self.pr(a), B = self.pr(b); mk('line', Object.assign({ x1: A[0], y1: A[1], x2: B[0], y2: B[1] }, at), g); };
    for (var i = -1; i <= 1; i += 0.5) { L([i, -1, -1], [i, -1, 1], { stroke: '#eef1f4' }); L([-1, -1, i], [1, -1, i], { stroke: '#eef1f4' }); }
    [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(function (c) { L([c[0], -1, c[1]], [c[0], 1, c[1]], { stroke: '#e6eaef', 'stroke-dasharray': '3 4' }); });
    var o = [-1, -1, -1], ax = [[1.12, -1, -1], [-1, 1.12, -1], [-1, -1, 1.12]];
    ax.forEach(function (e, i) {
      L(o, e, { stroke: '#1f3a5f', 'stroke-width': 2 });
      var q = self.pr(e), q0 = self.pr(o); if (Math.hypot(q[0] - q0[0], q[1] - q0[1]) < 40) return;
      var t = mk('text', { x: clamp(q[0] + (i === 1 ? -6 : 4), 4, self.W - 4), y: q[1] + (i === 1 ? -6 : 4), 'font-size': 12, 'font-weight': 700, fill: '#1f3a5f', 'text-anchor': i === 0 ? 'start' : 'middle' }, g);
      t.textContent = (i === 1 ? '↑ ' : '') + self.axes[i] + (i === 1 ? '' : ' →');
    });
  };

  Space3D.prototype.render = function () {
    var g = this.g, self = this; while (g.firstChild) g.removeChild(g.firstChild);
    this.frame();
    var api = {
      pr: function (p) { return self.pr(p); },
      line: function (a, b, at) { var A = self.pr(a), B = self.pr(b); return mk('line', Object.assign({ x1: A[0], y1: A[1], x2: B[0], y2: B[1], stroke: '#9aa5b1' }, at || {}), g); },
      plane: function (ps, at) { return mk('polygon', Object.assign({ points: ps.map(function (p) { var q = self.pr(p); return q[0].toFixed(1) + ',' + q[1].toFixed(1); }).join(' ') }, at || {}), g); },
      flag: function (p, color) { var q = self.pr(p), r = 9 * q[3]; return mk('rect', { x: q[0] - r, y: q[1] - r, width: 2 * r, height: 2 * r, fill: '#fff', stroke: color, 'stroke-width': 3, transform: 'rotate(45 ' + q[0] + ' ' + q[1] + ')' }, g); },
      text: function (p, s, at) { var q = self.pr(p); var t = mk('text', Object.assign({ x: q[0], y: q[1], 'font-size': 12, fill: '#1b2330', 'text-anchor': 'middle' }, at || {}), g); t.textContent = s; return t; }
    };
    var D = this.items.map(function (it) { var q = self.pr(it.p); return { it: it, q: q }; });
    // 바닥 그림자(점 → 바닥 점선)
    if (this.o.shadows !== false) D.forEach(function (d) {
      if (!d.it.card) return; var f = self.pr([d.it.p[0], -1, d.it.p[2]]);
      mk('line', { x1: d.q[0], y1: d.q[1], x2: f[0], y2: f[1], stroke: '#c3cbd3', 'stroke-dasharray': '2 3' }, g);
    });
    if (this.extras) this.extras(api, 'back');
    D.sort(function (a, b) { return b.q[2] - a.q[2]; });
    D.forEach(function (d) {
      var it = d.it, q = d.q;
      if (it.card && it.img) {
        var w = (it.w || 34) * q[3];
        mk('rect', { x: q[0] - w / 2 - 2, y: q[1] - w / 2 - 2, width: w + 4, height: w + 4, rx: 3, fill: it.color || '#9aa5b1' }, g);
        var im = mk('image', { x: q[0] - w / 2, y: q[1] - w / 2, width: w, height: w, preserveAspectRatio: 'xMidYMid slice' }, g); im.setAttribute('href', it.img);
        if (it.ring) mk('rect', { x: q[0] - w / 2 - 6, y: q[1] - w / 2 - 6, width: w + 12, height: w + 12, rx: 5, fill: 'none', stroke: it.ring, 'stroke-width': 3 }, g);
        if (it.title) { var tt = mk('title', {}, im); tt.textContent = it.title; }
      } else {
        var c = mk('circle', { cx: q[0], cy: q[1], r: (it.r || 3) * q[3], fill: it.color || '#9aa5b1', opacity: it.op == null ? 0.85 : it.op }, g);
        if (it.ring) c.setAttribute('stroke', it.ring), c.setAttribute('stroke-width', 2);
      }
    });
    if (this.extras) this.extras(api, 'front');
  };

  /* 정해진 씨앗의 난수 — 같은 결과를 다시 내기 위해 */
  Space3D.rng = function (seed) { var s = seed >>> 0 || 1; return function () { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; };
  G.Space3D = Space3D;
})(window);
