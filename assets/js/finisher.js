/* 필살기 애니메이션 — 모션 라이브러리(fruitfly-lab-expressions/motions.html)의 공식 필살기 프레임으로
   하루·시아·모아가 기술을 쓰고, 주판봇(R2 실망)·초파리(F3 의심)가 혼나 날아가는 장면을 움직인다(다친 곳은 없음).
   쓰는 법: <div data-fin="A5,S5,M5" data-base="../assets/motions/"></div> */
(function () {
  var MOVE = {
    A5: ['하루', '원-핫 연타', 'left', ['1', '0', '0', '1', '0'], '#e86fa0'], A6: ['하루', '경사하강 킥', 'left', ['↘', '∇', '↓'], '#2b3a8f'],
    A10: ['하루', '역전파 카운터', 'left', ['∂', '←', '∂'], '#e86fa0'],
    S5: ['시아', '결측치 걸레질', 'right', ['NaN', '?', 'NaN'], '#444'], S6: ['시아', '정규화 쟁반 돌리기', 'right', ['μ', 'σ', '○'], '#6b7a99'],
    S7: ['시아', '역전파 카운터', 'right', ['∂', '→', '∂'], '#444'],
    M5: ['모아', '이상치 먼지털이', 'left', ['✦', '·', '✧'], '#c9a77a'], M6: ['모아', '배치 서빙', 'left', ['☕', '☕', '☕'], '#b5835a'],
    M7: ['모아', '역전파 카운터', 'left', ['∂', '←', '∂'], '#c9a77a']
  };
  function el(t, a, s) { var e = document.createElement(t); if (a) for (var k in a) e.setAttribute(k, a[k]); if (s) e.style.cssText = s; return e; }
  function mount(box) {
    var seq = box.dataset.fin.split(','), base = box.dataset.base || '../assets/motions/', pre = [];
    var stage = el('div', { class: 'fin-stage' }), cv = el('canvas', { width: 640, height: 300 }, 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none');
    var bot = el('img', { alt: '주판봇' }), fly = el('img', { alt: '초파리' }), atk = el('img', { alt: '' }), cap = el('div', { class: 'fin-cap' }), stars = el('div', { class: 'fin-stars' }, 'display:none');
    stars.innerHTML = '<span>★</span><span>★</span><span>★</span>';
    [bot, fly, atk].forEach(function (i) { i.className = 'fin-spr'; stage.appendChild(i); });
    stage.appendChild(stars); stage.appendChild(cv); stage.appendChild(cap); box.appendChild(stage);
    var btn = el('button', { type: 'button' }); btn.textContent = '다시 보기'; var ctl = el('div', { class: 'ctl' }); ctl.appendChild(btn);
    var nm = el('span', { class: 'small' }); nm.textContent = ' 기술: ' + seq.map(function (k) { return MOVE[k][0] + ' · ' + MOVE[k][1]; }).join(' → ') + ' (모션 라이브러리 공식 프레임)';
    ctl.appendChild(nm); box.appendChild(ctl);
    function src(id, f) { return base + id + '_f0' + f + '.webp'; }
    seq.concat(['R2', 'F3']).forEach(function (id) { for (var f = 1; f <= 8; f++) { var im = new Image(); im.src = src(id, f); pre.push(im); } });
    var hitDone = {}, ctx = cv.getContext('2d'), parts = [], t0 = 0, raf = 0, SEG = 2.2;
    function place(img, x, h, flip, rot, op) { img.style.left = x + '%'; img.style.height = h + '%'; img.style.transform = 'translateX(-50%)' + (rot ? ' rotate(' + rot + 'deg)' : ''); img.style.opacity = op == null ? 1 : op; }
    function burst(x, y, m) { for (var i = 0; i < 9; i++) parts.push({ x: x, y: y, vx: (Math.random() - 0.5) * 9, vy: -Math.random() * 6 - 1, g: m[3][i % m[3].length], c: m[4], a: 1 }); }
    function frame(ts) {
      if (!document.body.contains(box)) return;
      if (!t0) t0 = ts; var t = (ts - t0) / 1000, n = seq.length, total = n * SEG + 2.6, k = Math.min(n - 1, Math.floor(t / SEG)), u = t - k * SEG;
      var id = seq[k], m = MOVE[id], fromRight = m[2] === 'left';
      var tx = 50;                                                      // 표적(주판봇·초파리) 자리: 가운데
      var hitPhase = t >= n * SEG;                                     // 마지막 날아가기
      // 공격자
      if (!hitPhase) {
        var fr = Math.min(8, 1 + Math.floor(Math.max(0, u - 0.4) * 8 / 1.0)), x = u < 0.4 ? (fromRight ? 96 - u * 50 : 4 + u * 50) : (fromRight ? 76 : 24);
        atk.src = src(id, fr); place(atk, x, 62); atk.alt = m[0] + ' · ' + m[1];
        if (u > 0.9 && u < 1.4 && !hitDone[k]) { burst(tx * 6.4, 140, m); hitDone[k] = 1; }
        cap.textContent = m[0] + ' — ' + m[1] + '!';
      } else { atk.style.opacity = 0.0; }
      // 표적: 맞기 전에는 우쭐(환호 프레임), 맞는 중에는 실망·의심 프레임으로 흔들림
      var hit = !hitPhase && u > 0.9, shake = hit ? Math.sin(t * 60) * 1.5 : 0, back = 0, rot = 0, fall = 0;
      if (hitPhase) { var v = Math.min(1, (t - n * SEG) / 0.8); back = v * 14; rot = v * 70; fall = 0; cap.textContent = 'KO! (다친 곳은 없습니다)'; stars.style.display = 'block'; }
      else stars.style.display = 'none';
      var dir = fromRight ? -1 : 1, bf = hit || hitPhase ? 5 + Math.floor(t * 8) % 4 : 1 + Math.floor(t * 6) % 4;
      bot.src = src('R2', bf); fly.src = src('F3', hit || hitPhase ? 5 + Math.floor(t * 8) % 4 : 1 + Math.floor(t * 6) % 4);
      place(bot, tx - 7 * dir + shake - back * dir, 50, false, -rot * dir); place(fly, tx + 7 * dir + shake - back * dir * 1.3, 42, false, rot * dir);
      bot.style.bottom = (8 - fall) + '%'; fly.style.bottom = (12 - fall) + '%';
      stars.style.left = (tx - back * dir) + '%';
      // 입자(기술 기호)
      ctx.clearRect(0, 0, 640, 300); ctx.font = 'bold 22px sans-serif'; ctx.textAlign = 'center';
      parts = parts.filter(function (p) { p.x += p.vx; p.y += p.vy; p.vy += 0.25; p.a -= 0.025; ctx.globalAlpha = Math.max(0, p.a); ctx.fillStyle = p.c; ctx.fillText(p.g, p.x, p.y); return p.a > 0; });
      ctx.globalAlpha = 1;
      if (t < total) raf = requestAnimationFrame(frame); else btn.textContent = '다시 보기';
    }
    function play() { cancelAnimationFrame(raf); t0 = 0; parts = []; hitDone = {}; atk.style.opacity = 1; btn.textContent = '재생 중…'; raf = requestAnimationFrame(frame); }
    btn.onclick = play;
    if ('IntersectionObserver' in window) { var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { play(); io.disconnect(); } }); }); io.observe(box); } else play();
  }
  document.querySelectorAll('[data-fin]').forEach(mount);
})();
