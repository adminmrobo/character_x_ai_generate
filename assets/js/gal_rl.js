/* 강화학습 편 — 갤러리 그림으로 돌리는 작은 Q-러닝 모델
   시작 상태: 인물 자리가 노이즈로 덮인 그림(단계로 보기의 둘째 장). 붓질은 두 번.
   행동: 얼굴 · 몸 · 배경 · 윤곽 가운데 한 곳을 원본으로 되돌린다(이미 고친 곳을 또 고르면 아무것도 바뀌지 않음).
   보상: 닮음 지수(SSIM)가 오른 만큼. 에이전트는 Q표만 보고 고르며, 정답(모든 순서를 다 해 본 결과)은 비교용으로만 보인다. */
(function () {
  var box = document.getElementById("grl"); if (!box) return;
  var ACT = ["얼굴", "몸", "배경", "윤곽"], W = 120, LAB = box.getAttribute("data-score") || "보상";
  var S = null, Q, eps = .2, alpha = .3, hist = [], nEp = 0, rnd = Math.random;

  function gray(p, n) { var g = new Float32Array(n); for (var i = 0; i < n; i++) g[i] = .299 * p[4 * i] + .587 * p[4 * i + 1] + .114 * p[4 * i + 2]; return g; }
  function ssim(a, b, w, h) {
    var C1 = 6.5025, C2 = 58.5225, sum = 0, cnt = 0;
    for (var y = 0; y + 8 <= h; y += 4) for (var x = 0; x + 8 <= w; x += 4) {
      var ma = 0, mb = 0, va = 0, vb = 0, cv = 0, i, j, k;
      for (j = y; j < y + 8; j++) for (i = x; i < x + 8; i++) { k = j * w + i; ma += a[k]; mb += b[k]; }
      ma /= 64; mb /= 64;
      for (j = y; j < y + 8; j++) for (i = x; i < x + 8; i++) { k = j * w + i; var da = a[k] - ma, db = b[k] - mb; va += da * da; vb += db * db; cv += da * db; }
      va /= 63; vb /= 63; cv /= 63;
      sum += ((2 * ma * mb + C1) * (2 * cv + C2)) / ((ma * ma + mb * mb + C1) * (va + vb + C2)); cnt++;
    }
    return Math.max(0, Math.min(1, sum / Math.max(1, cnt)));
  }

  // 그림 한 장을 준비: 네 자리(마스크)와, 고친 자리 조합 16가지마다의 그림·닮음 지수
  function setup(fig) {
    var img = fig.querySelector("img"); if (!img || !img.naturalWidth) return false;
    var H = Math.max(40, Math.round(W * img.naturalHeight / img.naturalWidth)), n = W * H;
    var c = document.createElement("canvas"); c.width = W; c.height = H; var x = c.getContext("2d");
    x.fillStyle = "#fff"; x.fillRect(0, 0, W, H); x.drawImage(img, 0, 0, W, H);
    var d = x.getImageData(0, 0, W, H).data, g = gray(d, n), i, j, k;
    var fn = []; try { fn = JSON.parse(fig.getAttribute("data-faces") || "[]"); } catch (e) { }
    // 인물 자리: 윤곽 무게중심 ± 1.6σ, 얼굴이 있으면 얼굴을 포함하도록 넓힘
    var mag = new Float32Array(n), sw = 0, mx = 0, my = 0;
    for (j = 1; j < H - 1; j++) for (i = 1; i < W - 1; i++) { k = j * W + i; var gx = g[k + 1] - g[k - 1], gy = g[k + W] - g[k - W]; mag[k] = Math.sqrt(gx * gx + gy * gy); sw += mag[k]; mx += mag[k] * i; my += mag[k] * j; }
    mx /= sw || 1; my /= sw || 1; var vx = 0, vy = 0;
    for (j = 0; j < H; j++) for (i = 0; i < W; i++) { k = j * W + i; vx += mag[k] * (i - mx) * (i - mx); vy += mag[k] * (j - my) * (j - my); }
    var sx = Math.sqrt(vx / (sw || 1)), sy = Math.sqrt(vy / (sw || 1));
    var b = { x0: Math.max(0, mx - 1.6 * sx), x1: Math.min(W, mx + 1.6 * sx), y0: Math.max(0, my - 1.6 * sy), y1: Math.min(H, my + 1.6 * sy) };
    var F = fn.length ? { x0: fn[0][0] * W, y0: fn[0][1] * H, x1: (fn[0][0] + fn[0][2]) * W, y1: (fn[0][1] + fn[0][3]) * H } : { x0: mx - .3 * (b.x1 - b.x0), x1: mx + .3 * (b.x1 - b.x0), y0: b.y0, y1: b.y0 + .3 * (b.y1 - b.y0) };
    var fw = F.x1 - F.x0, fh = F.y1 - F.y0; F = { x0: F.x0 - .15 * fw, x1: F.x1 + .15 * fw, y0: F.y0 - .25 * fh, y1: F.y1 + .1 * fh };
    b = { x0: Math.min(b.x0, F.x0), x1: Math.max(b.x1, F.x1), y0: Math.min(b.y0, F.y0), y1: Math.max(b.y1, F.y1) };
    var cx = (b.x0 + b.x1) / 2, cy = (b.y0 + b.y1) / 2, rx = (b.x1 - b.x0) / 2 + 3, ry = (b.y1 - b.y0) / 2 + 3;
    var thr = (function () { var a = Array.prototype.slice.call(mag).sort(function (p, q) { return p - q; }); return a[Math.floor(a.length * .85)]; })();
    var M = [new Uint8Array(n), new Uint8Array(n), new Uint8Array(n), new Uint8Array(n)], subj = new Uint8Array(n);
    for (j = 0; j < H; j++) for (i = 0; i < W; i++) {
      k = j * W + i; var inS = Math.pow((i - cx) / rx, 2) + Math.pow((j - cy) / ry, 2) <= 1, inF = i >= F.x0 && i <= F.x1 && j >= F.y0 && j <= F.y1;
      subj[k] = inS ? 1 : 0;
      if (inF) M[0][k] = 1; else if (inS) M[1][k] = 1; else M[2][k] = 1;
    }
    for (j = 1; j < H - 1; j++) for (i = 1; i < W - 1; i++) { k = j * W + i; if (mag[k] >= thr) { M[3][k] = M[3][k - 1] = M[3][k + 1] = M[3][k - W] = M[3][k + W] = 1; } }
    // 시작 그림: 바탕은 원본 12%, 인물 자리는 노이즈
    var seed = 7; function r() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
    var start = new Uint8ClampedArray(4 * n);
    for (k = 0; k < n; k++) { var base = 40 + 175 * r(); for (var ch = 0; ch < 3; ch++) { var bg = 255 + (d[4 * k + ch] - 255) * .12; start[4 * k + ch] = subj[k] ? Math.max(0, Math.min(255, base + (r() - .5) * 110)) : bg; } start[4 * k + 3] = 255; }
    var pics = [], sc = [];
    for (var m = 0; m < 16; m++) {
      var p = new Uint8ClampedArray(start);
      for (k = 0; k < n; k++) { var on = false; for (var a = 0; a < 4; a++) if ((m >> a) & 1 && M[a][k]) { on = true; break; } if (on) { p[4 * k] = d[4 * k]; p[4 * k + 1] = d[4 * k + 1]; p[4 * k + 2] = d[4 * k + 2]; } }
      pics.push(p); sc.push(ssim(gray(p, n), g, W, H));
    }
    S = { W: W, H: H, pics: pics, sc: sc, key: fig.getAttribute("data-seed") || "" };
    return true;
  }

  // 상태 = 이미 고친 자리(4비트), 붓질 두 번이면 끝
  function reset() { Q = {}; hist = []; nEp = 0; }
  function q(s) { return Q[s] || (Q[s] = [0, 0, 0, 0]); }
  function best(s) { var v = q(s), b = 0; for (var a = 1; a < 4; a++) if (v[a] > v[b]) b = a; return b; }
  function episode(greedy) {
    var s = 0, ret = 0, path = [];
    for (var t = 0; t < 2; t++) {
      var a = (!greedy && rnd() < eps) ? Math.floor(rnd() * 4) : best(s);
      var s2 = s | (1 << a), rw = S.sc[s2] - S.sc[s], done = t === 1;
      if (!greedy) { var tgt = rw + (done ? 0 : Math.max.apply(null, q(s2))); q(s)[a] += alpha * (tgt - q(s)[a]); }
      ret += rw; path.push(a); s = s2;
    }
    return { ret: ret, path: path, end: s };
  }
  function oracle() {   // 비교용: 붓질 두 번의 모든 조합을 다 해 본 가장 좋은 결과
    var bb = null; for (var a = 0; a < 4; a++) for (var c = 0; c < 4; c++) { var e = S.sc[(1 << a) | (1 << c)] - S.sc[0]; if (!bb || e > bb.r + 1e-9) bb = { r: e, p: [a, c] }; } return bb;
  }

  function draw(cv, m) { cv.width = S.W; cv.height = S.H; var x = cv.getContext("2d"), im = x.createImageData(S.W, S.H); im.data.set(S.pics[m]); x.putImageData(im, 0, 0); }
  function name(p) { return p.map(function (a) { return ACT[a]; }).join(" → "); }
  function render(last) {
    var o = oracle(), g = episode(true);
    draw(box.querySelector(".grl-start"), 0); draw(box.querySelector(".grl-now"), last ? last.end : 0); draw(box.querySelector(".grl-best"), g.end);
    box.querySelector(".grl-cap-now").textContent = last ? ("방금 한 판: " + name(last.path) + " · " + LAB + " +" + last.ret.toFixed(3)) : "아직 한 판도 하지 않음";
    box.querySelector(".grl-cap-best").textContent = "지금 배운 순서: " + name(g.path) + " · " + LAB + " +" + g.ret.toFixed(3);
    // Q표: 처음 상태와 한 번 고친 뒤 상태 네 가지
    var rows = [["처음", 0]].concat(ACT.map(function (a, i) { return [a + "을 고친 뒤", 1 << i]; }));
    var t = '<table class="small"><tr><th>상태 \\ 행동</th>' + ACT.map(function (a) { return "<th>" + a + "</th>"; }).join("") + "</tr>";
    rows.forEach(function (rw) {
      var v = q(rw[1]), b = best(rw[1]), seen = Q[rw[1]] && v.some(function (z) { return z !== 0; });
      t += "<tr><td>" + rw[0] + "</td>" + v.map(function (z, a) { return '<td style="' + (seen && a === b ? "background:#fff1e6;font-weight:700" : "") + '">' + z.toFixed(3) + "</td>"; }).join("") + "</tr>";
    });
    box.querySelector(".grl-q").innerHTML = t + "</table>";
    // 학습 곡선: 판마다의 보상 합(최근 10판 평균)과 정답선
    var sv = box.querySelector(".grl-curve"), Wc = 520, Hc = 150, mxv = Math.max(o.r, .01) * 1.15, pts = [], s = 0;
    for (var i = 0; i < hist.length; i++) { s += hist[i]; if (i >= 10) s -= hist[i - 10]; pts.push([i, s / Math.min(i + 1, 10)]); }
    var X = function (i) { return 36 + (Wc - 46) * i / Math.max(1, hist.length - 1); }, Y = function (v) { return Hc - 20 - (Hc - 34) * Math.max(0, v) / mxv; };
    var h = '<line x1="36" y1="' + (Hc - 20) + '" x2="' + (Wc - 10) + '" y2="' + (Hc - 20) + '" stroke="#c3cbd3"/><line x1="36" y1="10" x2="36" y2="' + (Hc - 20) + '" stroke="#c3cbd3"/>';
    h += '<line x1="36" y1="' + Y(o.r) + '" x2="' + (Wc - 10) + '" y2="' + Y(o.r) + '" stroke="#0f8f84" stroke-dasharray="5 4"/><text x="' + (Wc - 12) + '" y="' + (Y(o.r) - 4) + '" text-anchor="end" font-size="11" fill="#0f8f84">정답(모든 조합 중 최고) ' + o.r.toFixed(3) + "</text>";
    if (pts.length > 1) h += '<polyline fill="none" stroke="#e8590c" stroke-width="2" points="' + pts.map(function (p) { return X(p[0]).toFixed(1) + "," + Y(p[1]).toFixed(1); }).join(" ") + '"/>';
    h += '<text x="36" y="' + (Hc - 4) + '" font-size="11" fill="#5c6b7a">1판</text><text x="' + (Wc - 10) + '" y="' + (Hc - 4) + '" text-anchor="end" font-size="11" fill="#5c6b7a">' + hist.length + "판</text>";
    h += '<text x="4" y="14" font-size="11" fill="#5c6b7a">' + LAB + '</text>';
    sv.innerHTML = h;
    var gap = o.r - g.ret, ok = gap < 1e-6, near = !ok && gap < .005;
    box.querySelector(".out").innerHTML = "지금까지 <b>" + nEp + "판</b>. 에이전트가 배운 순서는 <b>" + name(g.path) + "</b>(" + LAB + " 합 " + g.ret.toFixed(3) + "), 모든 조합을 다 해 본 정답은 <b>" + name(o.p) + "</b>(" + o.r.toFixed(3) + ")입니다. " +
      (nEp === 0 ? "아직 배운 것이 없어 Q표가 모두 0입니다." : ok ? "정답과 같은 보상에 닿았습니다. 정답을 보여 주지 않았는데도 보상만 보고 찾아낸 것입니다." :
       near ? "정답과 차이가 " + gap.toFixed(3) + "뿐입니다. 두 순서의 보상이 거의 같아서 어느 쪽을 골라도 결과 그림은 비슷합니다." :
       "아직 정답에 닿지 못했습니다(차이 " + gap.toFixed(3) + "). 한 번도 해 보지 않은 붓질은 Q표에 0으로 남아 있어 더 좋은지 알 수 없습니다. 판을 더 하거나 탐험 비율을 올려 보세요.");
  }

  function load() {
    var sel = box.querySelector(".grl-pick"), fig = document.querySelector('.gal.gsteps figure[data-seed="' + sel.value + '"]');
    var img = fig && fig.querySelector("img"); if (!img) return;
    var go = function () { if (setup(fig)) { reset(); render(null); } };
    if (img.complete && img.naturalWidth) go(); else { img.loading = "eager"; img.addEventListener("load", go, { once: true }); }
  }

  // 고를 그림: 갤러리에서 얼굴을 찾은 그림
  var figs = Array.prototype.slice.call(document.querySelectorAll('.gal.gsteps figure[data-seed]')).filter(function (f) { return (f.getAttribute("data-faces") || "[]") !== "[]"; });
  var sel = box.querySelector(".grl-pick");
  sel.innerHTML = figs.map(function (f) { var a = (f.querySelector("img") || {}).alt || ""; return '<option value="' + f.getAttribute("data-seed") + '">' + f.getAttribute("data-seed") + " · " + a.replace(/^참고 R\d+의 구도·포즈·화풍 — /, "").slice(0, 34) + "</option>"; }).join("");
  sel.addEventListener("change", load);
  box.querySelector(".grl-1").addEventListener("click", function () { if (!S) return; var e = episode(false); hist.push(e.ret); nEp++; render(e); });
  box.querySelector(".grl-50").addEventListener("click", function () { if (!S) return; var e; for (var i = 0; i < 50; i++) { e = episode(false); hist.push(e.ret); nEp++; } render(e); });
  box.querySelector(".grl-reset").addEventListener("click", function () { if (!S) return; reset(); render(null); });
  var er = box.querySelector(".grl-eps"); er.addEventListener("input", function () { eps = +er.value; box.querySelector(".grl-eps-v").textContent = eps.toFixed(2); });
  if (figs.length) load();
})();
