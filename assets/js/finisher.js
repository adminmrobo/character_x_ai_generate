/* 필살기 애니메이션 — 모션 라이브러리(fruitfly-lab-expressions/motions.html)의 공식 필살기 프레임으로
   하루·시아·모아가 기술을 쓰고, 주판봇(R2 실망)·초파리(F3 의심)가 혼나 날아가는 장면을 움직인다(다친 곳은 없음).
   쓰는 법: <div data-fin="A5,S5,M5" data-base="../assets/motions/"></div> */
(function () {
  // 언어별 글자 — 페이지의 <html lang>을 읽어 고른다(없는 언어는 한국어)
  var LANG = (document.documentElement.lang || 'ko').slice(0, 2).toLowerCase();
  var T = {
    ko: { who: ['하루', '시아', '모아'], bot: '주판봇', fly: '초파리', replay: '다시 보기', playing: '재생 중…', moves: ' 기술: ', src: ' (모션 라이브러리 공식 프레임)', ko: 'KO! (다친 곳은 없습니다)',
      mv: { A5: '원-핫 연타', A6: '경사하강 킥', BP: '역전파 카운터', S5: '결측치 걸레질', S6: '정규화 쟁반 돌리기', M5: '이상치 먼지털이', M6: '배치 서빙' } },
    en: { who: ['Haru', 'Sia', 'Moa'], bot: 'AbaBot', fly: 'Fruit Fly', replay: 'Replay', playing: 'Playing…', moves: ' Moves: ', src: ' (official frames from the motion library)', ko: 'KO! (nobody got hurt)',
      mv: { A5: 'One-Hot Barrage', A6: 'Gradient Descent Kick', BP: 'Backprop Counter', S5: 'Missing-Value Mop', S6: 'Normalization Tray Spin', M5: 'Outlier Duster', M6: 'Batch Serving' } },
    ja: { who: ['ハル', 'シア', 'モア'], bot: 'アバボット', fly: 'ショウジョウバエ', replay: 'もう一度見る', playing: '再生中…', moves: ' 技：', src: '（モーションライブラリの公式フレーム）', ko: 'KO！（けがはありません）',
      mv: { A5: 'ワンホット連打', A6: '勾配降下キック', BP: '誤差逆伝播カウンター', S5: '欠損値モップがけ', S6: '正規化トレイ回し', M5: '外れ値はたき', M6: 'バッチ配膳' } },
    zh: { who: ['夏', '西娅', '茉雅'], bot: '算盘宝', fly: '果蝇', replay: '再看一次', playing: '播放中…', moves: ' 招式：', src: '（动作库官方画面）', ko: 'KO！（没有人受伤）',
      mv: { A5: '独热连击', A6: '梯度下降踢', BP: '反向传播反击', S5: '缺失值拖地', S6: '归一化托盘旋转', M5: '离群值掸子', M6: '批量上菜' } },
    ru: { who: ['Хару', 'Сия', 'Моа'], bot: 'АбаБот', fly: 'Дрозофила', replay: 'Смотреть снова', playing: 'Воспроизведение…', moves: ' Приёмы: ', src: ' (официальные кадры библиотеки движений)', ko: 'KO! (никто не пострадал)',
      mv: { A5: 'Шквал one-hot', A6: 'Удар градиентного спуска', BP: 'Контрудар обратного распространения', S5: 'Швабра для пропусков', S6: 'Вращение подноса нормализации', M5: 'Метёлка для выбросов', M6: 'Подача батчами' } },
    uz: { who: ['Haru', 'Sia', 'Moa'], bot: 'AbaBot', fly: 'Meva pashshasi', replay: 'Qayta koʻrish', playing: 'Ijro etilmoqda…', moves: ' Usullar: ', src: ' (harakatlar kutubxonasining rasmiy kadrlari)', ko: 'KO! (hech kim jarohatlanmadi)',
      mv: { A5: 'One-hot zarbalar seriyasi', A6: 'Gradient tushish tepkisi', BP: 'Teskari tarqalish qarshi zarbasi', S5: 'Yetishmayotgan qiymatlarni artish', S6: 'Normallashtirish patnisini aylantirish', M5: 'Chetdagi qiymatlar changini qoqish', M6: 'Partiyalab xizmat qilish' } },
    vi: { who: ['Haru', 'Sia', 'Moa'], bot: 'AbaBot', fly: 'Ruồi giấm', replay: 'Xem lại', playing: 'Đang phát…', moves: ' Chiêu: ', src: ' (khung hình chính thức của thư viện chuyển động)', ko: 'KO! (không ai bị thương)',
      mv: { A5: 'Liên hoàn one-hot', A6: 'Cú đá hạ gradient', BP: 'Phản đòn lan truyền ngược', S5: 'Lau sạch giá trị thiếu', S6: 'Xoay khay chuẩn hóa', M5: 'Phất trần ngoại lai', M6: 'Phục vụ theo lô' } }
  };
  var L = T[LANG] || T.ko, H = L.who[0], S = L.who[1], M = L.who[2], V = L.mv;
  var MOVE = {
    A5: [H, V.A5, 'left', ['1', '0', '0', '1', '0'], '#e86fa0'], A6: [H, V.A6, 'left', ['↘', '∇', '↓'], '#2b3a8f'],
    A10: [H, V.BP, 'left', ['∂', '←', '∂'], '#e86fa0'],
    S5: [S, V.S5, 'right', ['NaN', '?', 'NaN'], '#444'], S6: [S, V.S6, 'right', ['μ', 'σ', '○'], '#6b7a99'],
    S7: [S, V.BP, 'right', ['∂', '→', '∂'], '#444'],
    M5: [M, V.M5, 'left', ['✦', '·', '✧'], '#c9a77a'], M6: [M, V.M6, 'left', ['☕', '☕', '☕'], '#b5835a'],
    M7: [M, V.BP, 'left', ['∂', '←', '∂'], '#c9a77a']
  };
  function el(t, a, s) { var e = document.createElement(t); if (a) for (var k in a) e.setAttribute(k, a[k]); if (s) e.style.cssText = s; return e; }
  function mount(box) {
    var seq = box.dataset.fin.split(','), base = box.dataset.base || '../assets/motions/', pre = [];
    var stage = el('div', { class: 'fin-stage' }), cv = el('canvas', { width: 640, height: 300 }, 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none');
    var bot = el('img', { alt: L.bot }), fly = el('img', { alt: L.fly }), atk = el('img', { alt: '' }), cap = el('div', { class: 'fin-cap' }), stars = el('div', { class: 'fin-stars' }, 'display:none');
    stars.innerHTML = '<span>★</span><span>★</span><span>★</span>';
    [bot, fly, atk].forEach(function (i) { i.className = 'fin-spr'; stage.appendChild(i); });
    stage.appendChild(stars); stage.appendChild(cv); stage.appendChild(cap); box.appendChild(stage);
    var btn = el('button', { type: 'button' }); btn.textContent = L.replay; var ctl = el('div', { class: 'ctl' }); ctl.appendChild(btn);
    var nm = el('span', { class: 'small' }); nm.textContent = L.moves + seq.map(function (k) { return MOVE[k][0] + ' · ' + MOVE[k][1]; }).join(' → ') + L.src;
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
      if (hitPhase) { var v = Math.min(1, (t - n * SEG) / 0.8); back = v * 14; rot = v * 70; fall = 0; cap.textContent = L.ko; stars.style.display = 'block'; }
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
      if (t < total) raf = requestAnimationFrame(frame); else btn.textContent = L.replay;
    }
    function play() { cancelAnimationFrame(raf); t0 = 0; parts = []; hitDone = {}; atk.style.opacity = 1; btn.textContent = L.playing; raf = requestAnimationFrame(frame); }
    btn.onclick = play;
    if ('IntersectionObserver' in window) { var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { play(); io.disconnect(); } }); }); io.observe(box); } else play();
  }
  document.querySelectorAll('[data-fin]').forEach(mount);
})();
