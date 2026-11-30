/* 0편 공용 · 규칙 엔진 JS — practice/scripts/rule_engine.py와 같은 수식 (분류 0 판정기 · 생성 0 조립 엔진) */
var RuleCore = (function () {
  var D = RULE_DATA, N = 40;
  function b64(s) { var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  var BASE = (function () { var u = b64(D.base), o = new Float32Array(N * N * 3); for (var i = 0; i < o.length; i++) o[i] = u[i] / 255; return o; })();
  var WHO = { haru: ['하루', '#e86fa0'], sia: ['시아', '#2b2f3a'], moa: ['모아', '#c9a77a'], unknown: ['모름', '#b9c0c8'] };
  var FEAT = D.feats, LO = [0.15, -0.06, -0.12], HI = [0.95, 0.34, 0.16];
  function measure(px) { var s = [0, 0, 0], n = 0; for (var y = 2; y < 12; y++) for (var x = 6; x < 34; x++) { var k = (y * N + x) * 3; s[0] += px[k]; s[1] += px[k + 1]; s[2] += px[k + 2]; n++; }
    var m = [s[0] / n, s[1] / n, s[2] / n]; return [(m[0] + m[1] + m[2]) / 3, m[0] - m[1], m[1] - m[2]]; }
  function match(r, f) { return r[1].every(function (c) { return f[c[0]] >= c[1] && f[c[0]] < c[2]; }); }
  function judge(rules, f) { for (var i = 0; i < rules.length; i++) if (match(rules[i], f)) return rules[i][0]; return 'unknown'; }
  function why(rules, f) { for (var i = 0; i < rules.length; i++) if (match(rules[i], f)) return '규칙 ' + (i + 1) + ': ' + rules[i][1].map(function (c) { return FEAT[c[0]] + ' ' + f[c[0]].toFixed(3) + (c[1] > -0.9 && c[1] > 0 ? ' ≥ ' + c[1] : '') + (c[2] < 0.99 ? ' < ' + c[2] : ''); }).join(', ') + ' → ' + WHO[rules[i][0]][0];
    return '어느 규칙에도 맞지 않음 → 모름'; }
  function score(rules, F, L) { var ok = 0, unk = 0, conf = 0, pred = F.map(function (f, i) { var p = judge(rules, f); if (p === L[i]) ok++; else if (p === 'unknown') unk++; var m = 0; rules.forEach(function (r) { if (match(r, f)) m++; }); if (m >= 2) conf++; return p; });
    return { ok: ok, unknown: unk, wrong: F.length - ok - unk, conflict: conf, n: F.length, pred: pred }; }
  function copyRules(r) { return r.map(function (x) { return [x[0], x[1].map(function (c) { return c.slice(); })]; }); }
  /* 3D 좌표: 세 특징을 -0.9~0.9로 */
  function to3(f) { return [0, 1, 2].map(function (j) { return ((f[j] - LO[j]) / (HI[j] - LO[j]) - 0.5) * 1.8; }); }
  function boxOf(rule) { var lo = LO.slice(), hi = HI.slice(); rule[1].forEach(function (c) { lo[c[0]] = Math.max(LO[c[0]], c[1]); hi[c[0]] = Math.min(HI[c[0]], c[2]); }); return [to3(lo), to3(hi)]; }
  /* 상자(축에 나란한)를 3D 위에 선으로 그린다 */
  function drawBox(api, rule, color) { var b = boxOf(rule), a = b[0], z = b[1], P = [];
    for (var i = 0; i < 8; i++) P.push([i & 1 ? z[0] : a[0], i & 2 ? z[1] : a[1], i & 4 ? z[2] : a[2]]);
    [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]].forEach(function (e) { api.line(P[e[0]], P[e[1]], { stroke: color, 'stroke-width': 2, opacity: 0.9 }); }); }
  /* 생성 0: 조립 */
  var MASK = (function () { var hair = [], eyes = [], i = 0; for (var y = 0; y < N; y++) for (var x = 0; x < N; x++) {
      var head = Math.pow((x - 19.5) / 16, 2) + Math.pow((y - 17) / 16, 2) <= 1 && y <= 31, face = Math.pow((x - 19.5) / 10.5, 2) + Math.pow((y - 25) / 11, 2) <= 1;
      hair.push((head && !face) || (face && y < 18)); eyes.push(Math.pow((x - 14.5) / 2.6, 2) + Math.pow((y - 24) / 3, 2) <= 1 || Math.pow((x - 24.5) / 2.6, 2) + Math.pow((y - 24) / 3, 2) <= 1); }
    return { hair: hair, eyes: eyes }; })();
  function assemble(p, shade) { shade = shade == null ? 1 : shade; var o = new Float32Array(BASE), col = D.palette[p.hair].map(function (v) { return v * shade; }), ec = D.eyes[p.eyes];
    for (var i = 0; i < N * N; i++) { var k = i * 3, lum = (BASE[k] + BASE[k + 1] + BASE[k + 2]) / 3, x = i % N, y = Math.floor(i / N);
      if (MASK.hair[i]) for (var c = 0; c < 3; c++) o[k + c] = Math.min(1, col[c] * (0.55 + 0.6 * lum));
      if (MASK.eyes[i]) for (c = 0; c < 3; c++) o[k + c] = Math.min(1, 0.35 * o[k + c] + 0.65 * ec[c] * (0.6 + 0.6 * lum));
      if (p.streak && x >= 18 && x <= 21 && y >= 3 && y <= 15) { o[k] = 0.18; o[k + 1] = 0.22; o[k + 2] = 0.45; }
      if (p.buns == 2 && (Math.pow(x - 9, 2) + Math.pow(y - 2.5, 2) <= 9 || Math.pow(x - 30, 2) + Math.pow(y - 2.5, 2) <= 9)) for (c = 0; c < 3; c++) o[k + c] = col[c] * 0.95;
      if (p.headband && y >= 3 && y <= 4 && Math.abs(x - 19.5) <= 13) { o[k] = o[k + 1] = o[k + 2] = 0.97; }
      if (p.ribbon && Math.pow(x - 33, 2) + Math.pow(y - 9, 2) <= 5) { o[k] = o[k + 1] = o[k + 2] = 0.98; } }
    return o; }
  function toCanvas(px, size) { var cv = document.createElement('canvas'); cv.width = N; cv.height = N; var ctx = cv.getContext('2d'), im = ctx.createImageData(N, N);
    for (var p = 0; p < N * N; p++) { for (var c = 0; c < 3; c++) im.data[p * 4 + c] = Math.max(0, Math.min(255, Math.round(px[p * 3 + c] * 255))); im.data[p * 4 + 3] = 255; }
    ctx.putImageData(im, 0, 0); if (size) { cv.style.width = size + 'px'; cv.style.height = size + 'px'; cv.style.imageRendering = 'pixelated'; } return cv; }
  return { D: D, WHO: WHO, FEAT: FEAT, measure: measure, match: match, judge: judge, why: why, score: score, copyRules: copyRules, to3: to3, drawBox: drawBox, assemble: assemble, toCanvas: toCanvas, BASE: BASE };
})();
