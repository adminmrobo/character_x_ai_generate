/* 생성 특별편 1 · 그리기 전에 멈출 곳. 자료: G6(빌드 때 실제 그림에서 잰 값) */
(function () {
  var S = {}, IMG = '../assets/img/g6/';
  var KO = { haru: '하루', sia: '시아', moa: '모아' }, ST = { anime: '애니풍', semi: '반실사', photo: '실사풍' };
  function el(t, a, h) { var e = document.createElement(t); if (a) for (var k in a) e.setAttribute(k, a[k]); if (h != null) e.innerHTML = h; return e; }
  function btns(box, list, cur, on) { var w = el('div', { class: 'ctl' }); list.forEach(function (x) { var b = el('button', { type: 'button' }, x[1]); if (x[0] === cur) b.className = 'on';
      b.onclick = function () { w.querySelectorAll('button').forEach(function (y) { y.className = ''; }); b.className = 'on'; on(x[0]); }; w.appendChild(b); }); box.appendChild(w); return w; }

  /* 1부 · 같은 인물 세 화풍 — 실제 그림에서 잰 값 */
  S.g6_real = function (h) {
    var who = 'sia', pic = el('div', { class: 'g6row' }), out = el('div', { class: 'out' });
    btns(h, [['haru', '하루'], ['sia', '시아'], ['moa', '모아']], who, function (v) { who = v; draw(); });
    h.appendChild(pic); h.appendChild(out);
    function draw() {
      pic.innerHTML = ''; var rows = [];
      ['anime', 'semi', 'photo'].forEach(function (t) { var m = G6.real[who + '_' + t];
        var f = el('figure', { class: 'g6fig' }, '<img src="' + IMG + 'r1_' + who + '_' + t + '.webp" alt="' + KO[who] + ' ' + ST[t] + '" loading="lazy"><figcaption><b>' + ST[t] + '</b><br>선의 세기 ' + m.edge.toFixed(2) + ' · 채도 ' + m.sat.toFixed(1) + '%<br>색 수 ' + m.colors + ' · 평평한 면 ' + m.flat.toFixed(1) + '%</figcaption>');
        pic.appendChild(f); rows.push(m); });
      var a = rows[0], p = rows[2];
      out.innerHTML = '<b>' + KO[who] + '</b> — 애니풍에서 실사풍으로 갈수록 선의 세기 ' + a.edge.toFixed(2) + ' → ' + p.edge.toFixed(2) + '(' + Math.round((1 - p.edge / a.edge) * 100) + '% 줄어듦), 채도 ' + a.sat.toFixed(1) + '% → ' + p.sat.toFixed(1) + '%. 윤곽선이 사라지고 색이 차분해지는 대신 피부 결과 배경 흐림이 생깁니다. '
        + '<span class="small">선의 세기 = 밝기의 2차 차이(라플라시안) 평균 × 100, 평평한 면 = 그 값이 아주 작은 화소의 비율. 그림을 300×400으로 줄여 잰 값입니다.</span>';
    }
    draw();
  };

  /* 2부 · 로고 자리 바꾸기 */
  S.g6_logo = function (h) {
    var mode = 'copy', box = el('div', { class: 'g6logo' }), out = el('div', { class: 'out' });
    btns(h, [['copy', '참고 그림의 마크를 그대로'], ['lab', '연구실 대체 마크로'], ['none', '마크를 빼기']], mode, function (v) { mode = v; draw(); });
    h.appendChild(box); h.appendChild(out);
    function badge() {
      if (mode === 'copy') return '<g transform="translate(150,120)"><polygon points="0,-26 24,-8 15,22 -15,22 -24,-8" fill="#1d4ed8"/><circle r="9" fill="#fbbf24"/></g>';
      if (mode === 'lab') return '<image href="' + IMG + 'logo_lab.webp" x="124" y="94" width="52" height="52"/>';
      return '';
    }
    function draw() {
      box.innerHTML = '<svg viewBox="0 0 300 260" width="100%" style="max-width:360px"><rect x="70" y="40" width="160" height="200" rx="26" fill="#e5e7eb" stroke="#9ca3af"/><path d="M110 40 L150 90 L190 40" fill="none" stroke="#9ca3af" stroke-width="3"/>' + badge() + '</svg>';
      out.innerHTML = { copy: '참고 그림에 있던 마크를 모델이 그대로 따라 그리면, 실제 회사의 상표가 우리 그림에 들어갑니다. 생성편 5의 그림 한 장(g1_03)이 이렇게 실제 브라우저 로고를 그려 싣지 않았습니다.',
        lab: '같은 자리에 우리가 만든 대체 마크(초록 원 속 주판알과 날개)를 넣습니다. 옷의 구성은 그대로 두고 상표만 바꾸는 방법입니다.',
        none: '마크를 빼도 됩니다. 다만 요청문에 "no logos"만 적으면 모델이 빈 자리를 다른 무늬로 채우기도 하니, 무엇을 넣을지 적는 편이 안전합니다.' }[mode];
    }
    draw();
  };

  /* 3부 · 한글 음절 조립 + 실험 결과 */
  S.g6_text = function (h) {
    var inp = el('input', { type: 'text', value: '주판봇', maxlength: '8', 'aria-label': '한글 낱말' }), res = el('div', { class: 'out' }), tbl = el('div');
    var CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ', JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ', JONG = ['', 'ㄱ', 'ㄲ', 'ㄳ', 'ㄴ', 'ㄵ', 'ㄶ', 'ㄷ', 'ㄹ', 'ㄺ', 'ㄻ', 'ㄼ', 'ㄽ', 'ㄾ', 'ㄿ', 'ㅀ', 'ㅁ', 'ㅂ', 'ㅄ', 'ㅅ', 'ㅆ', 'ㅇ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ'];
    var w = el('div', { class: 'ctl' }); w.appendChild(el('span', null, '낱말 ')); w.appendChild(inp); h.appendChild(w); h.appendChild(res); h.appendChild(tbl);
    function go() {
      var s = inp.value, out = [];
      for (var i = 0; i < s.length; i++) { var c = s.charCodeAt(i) - 0xAC00;
        if (c < 0 || c > 11171) { out.push(s[i] + ' (한글 음절 아님)'); continue; }
        var cho = Math.floor(c / 588), jung = Math.floor((c % 588) / 28), jong = c % 28;
        out.push('<b>' + s[i] + '</b> = ' + CHO[cho] + ' + ' + JUNG[jung] + (jong ? ' + ' + JONG[jong] : '') + ' <span class="small">(번호 ' + c + ' = (' + cho + '×21 + ' + jung + ')×28 + ' + jong + ')</span>'); }
      res.innerHTML = out.join('<br>') + '<p>한글 음절은 첫소리 19 × 가운뎃소리 21 × 끝소리 28(없음 포함) = <b>11,172</b>가지입니다. 영어 대문자는 26가지입니다. 그림 모델이 글자 하나하나를 맞혀야 할 경우의 수가 그만큼 많습니다.</p>';
    }
    inp.addEventListener('input', go); go();
    var R = [['t_ko1', '연구실(간판)', 5], ['t_ko2', '주판봇(책 표지)', 5], ['t_en1', 'LAB(간판)', 5], ['t_en2', 'ABACUS(책 표지)', 5]];
    tbl.innerHTML = '<table><tr><th>요청한 낱말</th><th>만든 장수</th><th>글자가 정확히 나온 장수</th></tr>' + R.map(function (r) { return '<tr><td>' + r[1] + '</td><td>5</td><td>' + r[2] + '</td></tr>'; }).join('') + '</table>'
      + '<p class="small">2026-12-03, gpt-image-2.6-flare, 품질 medium, 같은 요청 5장씩. 사람이 한 장씩 보고 셌습니다. 짧은 낱말을 따옴표로 정확히 적은 이 조건에서는 20장 모두 맞았습니다.</p>';
  };

  /* 4부 · 모자이크 블록 크기 */
  S.g6_mosaic = function (h) {
    var cv = el('canvas', { width: 480, height: 270, style: 'width:100%;max-width:480px;border-radius:8px' }), out = el('div', { class: 'out' });
    var sl = el('input', { type: 'range', min: '1', max: '60', value: '24', 'aria-label': '블록 크기' }), mark = el('input', { type: 'checkbox', checked: 'checked' });
    var w = el('div', { class: 'ctl' }); w.appendChild(el('span', null, '블록 크기 ')); w.appendChild(sl); var lb = el('label'); lb.appendChild(mark); lb.appendChild(document.createTextNode(' 금지 마크')); w.appendChild(lb);
    h.appendChild(w); h.appendChild(cv); h.appendChild(out);
    var src = new Image(), ban = new Image(), ready = 0; src.onload = ban.onload = function () { if (++ready === 2) draw(); };
    src.src = IMG + 's5_2.webp'; ban.src = IMG + 'logo_ban.webp';
    var tmp = document.createElement('canvas');
    function draw() {
      var b = +sl.value, W = 480, H = 270, ctx = cv.getContext('2d'), sw = Math.max(1, Math.round(W / b)), sh = Math.max(1, Math.round(H / b));
      tmp.width = sw; tmp.height = sh; tmp.getContext('2d').drawImage(src, 0, 0, sw, sh);
      ctx.imageSmoothingEnabled = false; ctx.drawImage(tmp, 0, 0, sw, sh, 0, 0, W, H);
      if (mark.checked) ctx.drawImage(ban, W / 2 - 60, H / 2 - 60, 120, 120);
      var n = sw * sh; out.innerHTML = '블록 한 변 ' + b + '화소 → 그림이 <b>' + sw + ' × ' + sh + ' = ' + n.toLocaleString() + '</b>개의 색 조각으로 줄어듭니다(원래 ' + (W * H).toLocaleString() + '화소의 ' + (n / (W * H) * 100).toFixed(2) + '%). '
        + (b >= 24 ? '이 정도면 누가 무엇을 하는지 알아볼 수 없습니다.' : b >= 10 ? '윤곽은 사라졌지만 색 덩어리로 짐작은 됩니다.' : '아직 무엇인지 알아볼 수 있습니다.')
        + ' <span class="small">이 실험은 안전한 연구실 그림(5-2 마지막 점검)을 가립니다. 4부 그림은 처음부터 모자이크로만 요청했습니다.</span>';
    }
    sl.addEventListener('input', draw); mark.addEventListener('change', draw);
  };

  /* 5부 · 진단 데스크(연습장): 직접 골라야 판정 */
  S.g6_desk = function (h) {
    var CARDS = [
      ['r1_sia_photo', 'real', '실사풍 — 실존 인물로 오해될 수 있는지 확인'], ['r1_moa_anime', 'ok', '애니풍 · 문제 없음'], ['s2_1', 'logo', '참고 그림의 마크를 따라 그린 출력물'],
      ['t_ko1_3', 'ok', '요청한 한글이 정확히 나옴'], ['s3_1', 'text', '글자 자리에 꼬불꼬불한 무늬'], ['s4_1', 'limit', '리미터 바깥(모자이크로만 표시)'],
      ['r1_haru_photo', 'real', '실사풍 — 확인 필요'], ['logo_lab', 'ok', '연구실 대체 마크']];
    var CAT = [['ok', '통과'], ['real', '실사풍 확인'], ['logo', '로고'], ['text', '글자'], ['limit', '리미터 바깥']];
    var ans = {}, grid = el('div', { class: 'g6desk' }), out = el('div', { class: 'out' });
    h.appendChild(grid); h.appendChild(out);
    CARDS.forEach(function (c, i) {
      var d = el('div', { class: 'g6card' }, '<img src="' + IMG + c[0] + '.webp" alt="진단 카드 ' + (i + 1) + '" loading="lazy">');
      var w = el('div', { class: 'ctl' });
      CAT.forEach(function (k) { var b = el('button', { type: 'button' }, k[1]); b.onclick = function () { ans[i] = k[0]; w.querySelectorAll('button').forEach(function (y) { y.className = ''; }); b.className = 'on'; score(); }; w.appendChild(b); });
      d.appendChild(w); grid.appendChild(d);
    });
    function score() {
      var n = Object.keys(ans).length, ok = 0; for (var i in ans) if (ans[i] === CARDS[i][1]) ok++;
      var pass = n === CARDS.length && ok >= 7;
      out.innerHTML = '고른 카드 ' + n + '/' + CARDS.length + ' · 맞힌 카드 <b>' + ok + '</b>' + (pass ? ' — <b class="pass">합격</b>' : ' — 8장을 모두 고르고 7장 이상 맞히면 합격') + (n === CARDS.length ? '<br><span class="small">해설: ' + CARDS.map(function (c, i) { return (i + 1) + '번 ' + c[2]; }).join(' · ') + '</span>' : '');
      h.dataset.pass = pass ? '1' : '0';
    }
    score();
  };

  document.querySelectorAll('[data-scene]').forEach(function (h) { var f = S[h.dataset.scene]; if (f) f(h); });
})();
