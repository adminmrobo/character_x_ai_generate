/* 참고 갤러리 — 단계로 보기
   그림마다 다섯 장: ① 기준(구도·표정·제스처·동작·주변 배경·포즈)만 진하게 → ② 인물 자리 노이즈 → ③④ 노이즈 걷기 → ⑤ 실제 그림.
   선은 밝기 차이(소벨)로 자동으로 뽑고, 점수는 완성 그림과의 닮음 지수(SSIM, 완성 = 1)다. 외부 라이브러리 없음. */
(function () {
  if (window.__galSteps) return; window.__galSteps = 1;
  var INK = [27, 42, 74], GUIDE = "#e8590c", W = 168;

  function hash(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function rng(seed) { var a = seed || 1; return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function pct(arr, p) { var a = Array.prototype.slice.call(arr).sort(function (x, y) { return x - y; }); return a[Math.min(a.length - 1, Math.floor(p * a.length))] || 0; }

  function analyse(img) {
    var H = Math.max(40, Math.round(W * img.naturalHeight / img.naturalWidth));
    var c = document.createElement("canvas"); c.width = W; c.height = H;
    var x = c.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, W, H); x.drawImage(img, 0, 0, W, H);
    var d = x.getImageData(0, 0, W, H).data, n = W * H, g = new Float32Array(n), i, j;
    for (i = 0; i < n; i++) g[i] = .299 * d[4 * i] + .587 * d[4 * i + 1] + .114 * d[4 * i + 2];
    var mag = new Float32Array(n), gx = new Float32Array(n), gy = new Float32Array(n);
    for (j = 1; j < H - 1; j++) for (i = 1; i < W - 1; i++) {
      var k = j * W + i;
      var sx = g[k - W + 1] + 2 * g[k + 1] + g[k + W + 1] - g[k - W - 1] - 2 * g[k - 1] - g[k + W - 1];
      var sy = g[k + W - 1] + 2 * g[k + W] + g[k + W + 1] - g[k - W - 1] - 2 * g[k - W] - g[k - W + 1];
      gx[k] = sx; gy[k] = sy; mag[k] = Math.sqrt(sx * sx + sy * sy);
    }
    // 바탕색: 테두리 화소의 가운데값. 테두리가 고르면 바탕과 다른 화소를 인물로, 어지러우면 윤곽이 몰린 곳을 인물로 본다
    var br = [], bg = [], bb = [];
    for (i = 0; i < W; i++) for (var r2 of [0, H - 1]) { k = r2 * W + i; br.push(d[4 * k]); bg.push(d[4 * k + 1]); bb.push(d[4 * k + 2]); }
    for (j = 0; j < H; j++) for (var c2 of [0, W - 1]) { k = j * W + c2; br.push(d[4 * k]); bg.push(d[4 * k + 1]); bb.push(d[4 * k + 2]); }
    var B = [pct(br, .5), pct(bg, .5), pct(bb, .5)];
    var spread = 0; for (i = 0; i < br.length; i++) spread += Math.abs(br[i] - B[0]) + Math.abs(bg[i] - B[1]) + Math.abs(bb[i] - B[2]); spread /= br.length;
    var wt = new Float32Array(n), plain = spread < 45;
    for (i = 0; i < n; i++) {
      if (plain) { var dd = Math.abs(d[4 * i] - B[0]) + Math.abs(d[4 * i + 1] - B[1]) + Math.abs(d[4 * i + 2] - B[2]); wt[i] = dd > 60 ? 1 : 0; }
      else wt[i] = mag[i];
    }
    var sw = 0, mx = 0, my = 0;
    for (j = 0; j < H; j++) for (i = 0; i < W; i++) { var w = wt[j * W + i]; sw += w; mx += w * i; my += w * j; }
    if (sw < 1) { sw = 1; mx = W / 2; my = H / 2; } else { mx /= sw; my /= sw; }
    var cxx = 0, cyy = 0, cxy = 0;
    for (j = 0; j < H; j++) for (i = 0; i < W; i++) { w = wt[j * W + i]; cxx += w * (i - mx) * (i - mx); cyy += w * (j - my) * (j - my); cxy += w * (i - mx) * (j - my); }
    cxx /= sw; cyy /= sw; cxy /= sw;
    var sdx = Math.sqrt(cxx) || W / 4, sdy = Math.sqrt(cyy) || H / 4, kk = plain ? 1.75 : 1.5;
    var box = { x0: Math.max(0, mx - kk * sdx), x1: Math.min(W - 1, mx + kk * sdx), y0: Math.max(0, my - kk * sdy), y1: Math.min(H - 1, my + kk * sdy) };
    var ang = .5 * Math.atan2(2 * cxy, cxx - cyy);                         // 몸의 큰 방향(주축)
    // 가로 띠 다섯 개의 무게중심 = 동세선(인물을 꿰는 큰 흐름)
    var flow = [];
    for (var s = 0; s < 5; s++) {
      var ya = box.y0 + (box.y1 - box.y0) * s / 5, yb = box.y0 + (box.y1 - box.y0) * (s + 1) / 5, ws = 0, xs = 0;
      for (j = Math.floor(ya); j < yb; j++) for (i = Math.floor(box.x0); i <= box.x1; i++) { w = wt[j * W + i]; ws += w; xs += w * i; }
      flow.push([ws > 0 ? xs / ws : mx, (ya + yb) / 2]);
    }
    // 그림을 나누는 띠(한 줄 전체가 거의 한 색) — 여러 컷 그림의 경계선
    function bands(len, other, get) {
      var out = [], run = -1;
      for (var a = 2; a < len - 2; a++) {
        var m = 0, q = 0; for (var b = 0; b < other; b++) { var v = get(a, b); m += v; q += v * v; }
        m /= other; var sd = Math.sqrt(Math.max(0, q / other - m * m));
        if (sd < 7) { if (run < 0) run = a; } else if (run >= 0) { out.push((run + a - 1) / 2); run = -1; }
      }
      return out;
    }
    var rows = bands(H, W, function (a, b) { return g[a * W + b]; }), cols = bands(W, H, function (a, b) { return g[b * W + a]; });
    // 지평선 후보: 인물 밖에서 가로 윤곽이 가장 센 줄
    var hz = -1, hb = 0;
    for (j = Math.round(H * .15); j < Math.round(H * .85); j++) { var e = 0; for (i = 0; i < W; i++) { if (i >= box.x0 && i <= box.x1 && j >= box.y0 && j <= box.y1) continue; e += Math.abs(gy[j * W + i]); } if (e > hb) { hb = e; hz = j; } }
    return { W: W, H: H, d: d, mag: mag, box: box, ang: ang, flow: flow, rows: rows, cols: cols, hz: hz, mx: mx, my: my };
  }

  // 기준마다 진하게 남길 곳
  function region(A, asp) {
    var b = A.box, bw = b.x1 - b.x0, bh = b.y1 - b.y0;
    if (asp === "표정") { var fw = Math.min(bw * .62, Math.max(bh * .5, bw * .4)), fh = Math.min(bh * .42, fw * 1.25); var cx = (A.flow[0][0] + A.flow[1][0]) / 2;
      return { inside: true, x0: cx - fw / 2, x1: cx + fw / 2, y0: b.y0, y1: b.y0 + fh, q: .80 }; }
    if (asp === "제스처") return { inside: true, x0: b.x0, x1: b.x1, y0: b.y0 + bh * .2, y1: b.y0 + bh * .8, q: .84 };
    if (asp === "주변 배경") return { inside: false, x0: b.x0, x1: b.x1, y0: b.y0, y1: b.y1, q: .80 };
    if (asp === "구도") return { inside: true, x0: 0, x1: A.W, y0: 0, y1: A.H, q: .90 };
    return { inside: true, x0: b.x0, x1: b.x1, y0: b.y0, y1: b.y1, q: .86 };    // 포즈 · 동작
  }
  function inR(R, i, j) { var t = i >= R.x0 && i <= R.x1 && j >= R.y0 && j <= R.y1; return R.inside ? t : !t; }

  function edgeMask(A, R) {
    var vals = [], i, j, n = A.W * A.H, m = new Uint8Array(n);
    for (j = 0; j < A.H; j++) for (i = 0; i < A.W; i++) if (inR(R, i, j)) vals.push(A.mag[j * A.W + i]);
    var t = Math.max(40, pct(vals, R.q));
    for (j = 0; j < A.H; j++) for (i = 0; i < A.W; i++) { var k = j * A.W + i; if (inR(R, i, j) && A.mag[k] >= t) m[k] = 1; }
    return m;
  }

  function subjectSoft(A) {   // 인물 자리(타원, 가장자리는 부드럽게)
    var b = A.box, cx = (b.x0 + b.x1) / 2, cy = (b.y0 + b.y1) / 2, rx = (b.x1 - b.x0) / 2 + 4, ry = (b.y1 - b.y0) / 2 + 4, s = new Float32Array(A.W * A.H);
    for (var j = 0; j < A.H; j++) for (var i = 0; i < A.W; i++) { var q = Math.sqrt(Math.pow((i - cx) / rx, 2) + Math.pow((j - cy) / ry, 2)); s[j * A.W + i] = q < .85 ? 1 : q > 1.1 ? 0 : (1.1 - q) / .25; }
    return s;
  }

  function guides(x, A, asp, alpha) {
    var b = A.box; x.save(); x.globalAlpha = alpha; x.strokeStyle = GUIDE; x.fillStyle = GUIDE; x.lineWidth = 1.6; x.lineCap = "round";
    function line(a, b2, c, d2) { x.beginPath(); x.moveTo(a, b2); x.lineTo(c, d2); x.stroke(); }
    function flowLine() { var f = A.flow; x.beginPath(); x.moveTo(f[0][0], b.y0); for (var i = 0; i < f.length - 1; i++) { var mxp = (f[i][0] + f[i + 1][0]) / 2, myp = (f[i][1] + f[i + 1][1]) / 2; x.quadraticCurveTo(f[i][0], f[i][1], mxp, myp); } x.lineTo(f[f.length - 1][0], b.y1); x.stroke(); }
    if (asp === "구도") {
      x.setLineDash([3, 3]); x.lineWidth = 1;
      for (var t = 1; t < 3; t++) { line(A.W * t / 3, 0, A.W * t / 3, A.H); line(0, A.H * t / 3, A.W, A.H * t / 3); }
      x.setLineDash([]); x.lineWidth = 2.2;
      A.rows.forEach(function (r) { line(0, r, A.W, r); }); A.cols.forEach(function (c) { line(c, 0, c, A.H); });
      x.lineWidth = 1.6; x.strokeRect(b.x0, b.y0, b.x1 - b.x0, b.y1 - b.y0);
      var L = Math.max(b.x1 - b.x0, b.y1 - b.y0) / 2, ca = Math.cos(A.ang), sa = Math.sin(A.ang); line(A.mx - L * ca, A.my - L * sa, A.mx + L * ca, A.my + L * sa);
    } else if (asp === "표정") {
      var R = region(A, asp), cx = (R.x0 + R.x1) / 2, cy = (R.y0 + R.y1) / 2;
      x.beginPath(); x.ellipse(cx, cy, (R.x1 - R.x0) / 2, (R.y1 - R.y0) / 2, 0, 0, 2 * Math.PI); x.stroke();
      x.setLineDash([3, 2]); line(cx, R.y0, cx, R.y1); line(R.x0, R.y0 + (R.y1 - R.y0) * .55, R.x1, R.y0 + (R.y1 - R.y0) * .55); line(R.x0 + 4, R.y0 + (R.y1 - R.y0) * .78, R.x1 - 4, R.y0 + (R.y1 - R.y0) * .78); x.setLineDash([]);
    } else if (asp === "포즈") {
      var f = A.flow, hr = Math.min(b.x1 - b.x0, b.y1 - b.y0) * .11;
      x.beginPath(); x.arc(f[0][0], b.y0 + hr, hr, 0, 2 * Math.PI); x.stroke();
      x.beginPath(); x.moveTo(f[0][0], b.y0 + 2 * hr); for (var i = 1; i < f.length; i++) x.lineTo(f[i][0], f[i][1]); x.stroke();
      [1, 3].forEach(function (s) { var w2 = (b.x1 - b.x0) * (s === 1 ? .34 : .26); line(f[s][0] - w2, f[s][1], f[s][0] + w2, f[s][1]); x.beginPath(); x.arc(f[s][0] - w2, f[s][1], 2.2, 0, 7); x.arc(f[s][0] + w2, f[s][1], 2.2, 0, 7); x.fill(); });
    } else if (asp === "제스처") {
      x.lineWidth = 2.6; flowLine();
    } else if (asp === "동작") {
      x.lineWidth = 2.6; flowLine();
      var ca2 = Math.cos(A.ang), sa2 = Math.sin(A.ang), L2 = (b.y1 - b.y0) * .45, ex = A.mx + L2 * ca2, ey = A.my + L2 * sa2;
      if (Math.abs(sa2) > Math.abs(ca2) && sa2 > 0) { ex = A.mx - L2 * ca2; ey = A.my - L2 * sa2; ca2 = -ca2; sa2 = -sa2; }
      line(A.mx, A.my, ex, ey); x.beginPath(); x.moveTo(ex, ey); x.lineTo(ex - 7 * ca2 + 4 * sa2, ey - 7 * sa2 - 4 * ca2); x.lineTo(ex - 7 * ca2 - 4 * sa2, ey - 7 * sa2 + 4 * ca2); x.closePath(); x.fill();
      x.lineWidth = 1; for (var s2 = -1; s2 <= 1; s2++) { var ox = -sa2 * s2 * 9, oy = ca2 * s2 * 9; line(A.mx - .9 * L2 * ca2 + ox, A.my - .9 * L2 * sa2 + oy, A.mx - .4 * L2 * ca2 + ox, A.my - .4 * L2 * sa2 + oy); }
    } else if (asp === "주변 배경") {
      if (A.hz > 0) { x.lineWidth = 2.2; line(0, A.hz, A.W, A.hz); }
      x.setLineDash([4, 3]); x.lineWidth = 1.2; x.strokeRect(b.x0, b.y0, b.x1 - b.x0, b.y1 - b.y0); x.setLineDash([]);
    }
    x.restore();
  }

  // 한 장 그리기: fade = 바탕에 남길 원본 비율, t = 인물 자리에서 노이즈 대신 원본 비율, ink = 진한 선 세기
  function frame(A, edges, soft, noise, fade, t, ink, asp, gAlpha) {
    var c = document.createElement("canvas"); c.width = A.W; c.height = A.H; var x = c.getContext("2d");
    var im = x.createImageData(A.W, A.H), o = im.data, d = A.d;
    for (var k = 0; k < A.W * A.H; k++) {
      var s = soft ? soft[k] : 0;
      for (var ch = 0; ch < 3; ch++) {
        var base = 255 + (d[4 * k + ch] - 255) * fade;
        var subj = noise ? noise[3 * k + ch] + (d[4 * k + ch] - noise[3 * k + ch]) * t : base;
        var v = base + (subj - base) * s;
        if (edges && edges[k]) v = v + (INK[ch] - v) * ink;
        o[4 * k + ch] = v;
      }
      o[4 * k + 3] = 255;
    }
    x.putImageData(im, 0, 0);
    if (gAlpha > 0) guides(x, A, asp, gAlpha);
    return c;
  }

  // 닮음 지수(SSIM): 8×8 조각마다 밝기·대비·짜임이 얼마나 같은지 재어 평균 낸다. 완성 그림이면 1
  function gray(p, n) { var g = new Float32Array(n); for (var i = 0; i < n; i++) g[i] = .299 * p[4 * i] + .587 * p[4 * i + 1] + .114 * p[4 * i + 2]; return g; }
  function score(c, A) {
    var n = A.W * A.H, a = gray(c.getContext("2d").getImageData(0, 0, A.W, A.H).data, n), b = A.g || (A.g = gray(A.d, n));
    var C1 = 6.5025, C2 = 58.5225, sum = 0, cnt = 0;
    for (var y = 0; y + 8 <= A.H; y += 4) for (var x = 0; x + 8 <= A.W; x += 4) {
      var ma = 0, mb = 0, va = 0, vb = 0, cv = 0, i, j, k;
      for (j = y; j < y + 8; j++) for (i = x; i < x + 8; i++) { k = j * A.W + i; ma += a[k]; mb += b[k]; }
      ma /= 64; mb /= 64;
      for (j = y; j < y + 8; j++) for (i = x; i < x + 8; i++) { k = j * A.W + i; var da = a[k] - ma, db = b[k] - mb; va += da * da; vb += db * db; cv += da * db; }
      va /= 63; vb /= 63; cv /= 63;
      sum += ((2 * ma * mb + C1) * (2 * cv + C2)) / ((ma * ma + mb * mb + C1) * (va + vb + C2)); cnt++;
    }
    return Math.max(0, Math.min(1, sum / Math.max(1, cnt)));
  }

  function build(fig, img) {
    if (fig.querySelector(".gstrip")) return;
    var asp = fig.getAttribute("data-aspect") || "구도", lab = (fig.closest(".gal") || fig).getAttribute("data-score") || "닮음 점수";
    var A = analyse(img), R = region(A, asp), edges = edgeMask(A, R), soft = subjectSoft(A), r = rng(hash(fig.getAttribute("data-seed") || img.src));
    var noise = new Float32Array(A.W * A.H * 3);
    for (var k = 0; k < noise.length; k += 3) { var base = 40 + 175 * r(); for (var ch = 0; ch < 3; ch++) noise[k + ch] = Math.max(0, Math.min(255, base + (r() - .5) * 110)); }
    var steps = [
      [asp, frame(A, edges, null, null, .12, 0, 1, asp, 1)],
      [asp + " + 인물 노이즈", frame(A, edges, soft, noise, .12, .06, 1, asp, 1)],
      ["노이즈 걷기 1", frame(A, edges, soft, noise, .4, .45, .7, asp, .75)],
      ["노이즈 걷기 2", frame(A, edges, soft, noise, .75, .8, .35, asp, .4)]
    ];
    var strip = document.createElement("div"); strip.className = "gstrip";
    steps.forEach(function (s, i) {
      var c = s[1], sc = score(c, A), cell = document.createElement("div"); cell.className = "gf";
      c.setAttribute("role", "img"); c.setAttribute("aria-label", (i + 1) + "단계 " + s[0] + " · " + lab + " " + sc.toFixed(2));
      cell.appendChild(c); cell.insertAdjacentHTML("beforeend", '<span class="gl">' + (i + 1) + " " + s[0] + '</span><span class="gs">' + lab + " " + sc.toFixed(2) + "</span>");
      strip.appendChild(cell);
    });
    var last = document.createElement("div"); last.className = "gf final";
    img.parentNode.insertBefore(strip, img); last.appendChild(img);
    last.insertAdjacentHTML("beforeend", '<span class="gl">5 완성(실제 그림)</span><span class="gs">' + lab + " 1.00</span>");
    strip.appendChild(last);
    fig.classList.add("gdone");
  }

  function prep(fig) {
    var img = fig.querySelector("img"); if (!img) return;
    var go = function () { try { build(fig, img); } catch (e) { if (window.console) console.warn("gal_steps", e); } };
    if (img.complete && img.naturalWidth) go(); else img.addEventListener("load", go, { once: true });
  }

  function init() {
    document.querySelectorAll(".gal.gsteps figure.pic").forEach(prep);
    document.querySelectorAll(".gsteps-toggle").forEach(function (b) {
      b.addEventListener("click", function () { var off = document.body.classList.toggle("gsteps-off"); b.textContent = off ? "단계로 보기" : "완성 그림만 보기"; });
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
