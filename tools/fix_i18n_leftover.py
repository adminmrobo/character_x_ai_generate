#!/usr/bin/env python3
"""외국어판(*.en/ja/zh/ru/uz/vi.html)에 한국어로 남은 글자를 번역해 바꾼다.

1부·2부 구조로 개편하면서 새로 생긴 목차·꼬리표·문장이 번역되지 않고 남은 것을 고친다.
글 조각(텍스트 노드)과 alt·title·aria-label 속성을 통째로 맞춰 바꾸므로, 다른 글은 건드리지 않는다.

  python3 tools/fix_i18n_leftover.py          바꾸기
  python3 tools/fix_i18n_leftover.py --check  남은 한글만 세기(바꾸지 않음)
"""
import glob, html, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["en", "ja", "zh", "ru", "uz", "vi"]
CIRC = "①②③④⑤"

# ---------------------------------------------------------------- 짧은 꼬리표(규칙으로 만듦)
PART = {"en": "Part {n}", "ja": "第{n}部", "zh": "第{n}部", "ru": "Часть {n}", "uz": "{n}-qism", "vi": "Phần {n}"}
PART_IN = {"en": "Part {n}", "ja": "第{n}部", "zh": "第{n}部", "ru": "часть {n}", "uz": "{n}-qism", "vi": "Phần {n}"}
GEN_ED = {"en": "Generation {n}", "ja": "生成編 {n}", "zh": "生成篇 {n}", "ru": "Генерация {n}", "uz": "Generatsiya {n}", "vi": "Sinh {n}"}
GEN_SP = {"en": "Generation Special {n}", "ja": "生成編 特別 {n}", "zh": "生成篇 特别篇 {n}", "ru": "Генерация · спецвыпуск {n}",
          "uz": "Generatsiya qismi maxsus {n}", "vi": "Đặc biệt Sinh {n}"}
GEN = {"en": "Gen {n}", "ja": "生成 {n}", "zh": "生成 {n}", "ru": "Генерация {n}", "uz": "Generatsiya {n}", "vi": "Sinh {n}"}
SIMPLE = {
    "목차": {"en": "Contents", "ja": "目次", "zh": "目录", "ru": "Содержание", "uz": "Mundarija", "vi": "Mục lục"},
    "트랙 목차": {"en": "Track contents", "ja": "トラック目次", "zh": "本系列目录", "ru": "Содержание трека", "uz": "Trek mundarijasi", "vi": "Mục lục track"},
    "부 목록 — 2부": {"en": "Parts — 2 parts", "ja": "部の一覧 — 2部", "zh": "部分列表 — 共2部", "ru": "Список частей — 2 части",
                    "uz": "Qismlar roʻyxati — 2 qism", "vi": "Danh sách phần — 2 phần"},
    "조수 하루": {"en": "Assistant Haru", "ja": "助手のハル", "zh": "助手夏", "ru": "Ассистент Хару", "uz": "Yordamchi Haru", "vi": "Trợ lý Haru"},
    "무슨 일이 일어났나": {"en": "What happened", "ja": "何が起きたか", "zh": "发生了什么", "ru": "Что произошло", "uz": "Nima boʻldi", "vi": "Chuyện gì đã xảy ra"},
    "말로 하면": {"en": "In words", "ja": "言葉で言うと", "zh": "用话来说", "ru": "Словами", "uz": "Soʻz bilan aytganda", "vi": "Nói bằng lời"},
    "쉽게 말하면": {"en": "In short", "ja": "かんたんに言うと", "zh": "简单地说", "ru": "Проще говоря", "uz": "Oddiy qilib aytganda", "vi": "Nói đơn giản"},
    "생성 2 · 1부": {"en": "Gen 2 · Part 1", "ja": "生成 2 · 第1部", "zh": "生成 2 · 第1部", "ru": "Генерация 2 · часть 1", "uz": "Generatsiya 2 · 1-qism", "vi": "Sinh 2 · Phần 1"},
    "생성 2 · 2부": {"en": "Gen 2 · Part 2", "ja": "生成 2 · 第2部", "zh": "生成 2 · 第2部", "ru": "Генерация 2 · часть 2", "uz": "Generatsiya 2 · 2-qism", "vi": "Sinh 2 · Phần 2"},
    "생성 5-5": {"en": "Gen 5-5", "ja": "生成 5-5", "zh": "生成 5-5", "ru": "Генерация 5-5", "uz": "Generatsiya 5-5", "vi": "Tạo 5-5"},
    "생성 5-5 조건에서 결과까지": {"en": "Gen 5-5 From conditions to results", "ja": "生成 5-5 条件から結果へ", "zh": "生成 5-5 从条件到结果",
                           "ru": "Генерация 5-5. От условия к результату", "uz": "Generatsiya 5-5 shartdan natijagacha", "vi": "Tạo 5-5 Từ điều kiện đến kết quả"},
    "생성 1 2부 ④": {"en": "Gen 1 Part 2 ④", "ja": "生成 1 第2部 ④", "zh": "生成 1 第2部 ④", "ru": "Генерация 1, часть 2 ④", "uz": "Generatsiya 1, 2-qism ④", "vi": "Sinh 1 Phần 2 ④"},
    "분류 2·생성 2의 판별기": {"en": "the discriminators of Classification 2 · Generation 2", "ja": "分類2・生成2の判別器", "zh": "分类2·生成2的判别器",
                       "ru": "дискриминаторы классификации 2 и генерации 2", "uz": "Tasnif 2 · Generatsiya 2 dagi farqlovchilar", "vi": "bộ phân biệt của Phân loại 2 · Sinh 2"},
}


def short_labels():
    d = {}
    for n in range(1, 4):
        d[f"{n}부"] = {l: PART[l].format(n=n) for l in LANGS}
        for c in CIRC:
            d[f"{n}부 {c}"] = {l: PART[l].format(n=n) + " " + c for l in LANGS}
    for n in range(0, 6):
        d[f"생성편 {n}"] = {l: GEN_ED[l].format(n=n) for l in LANGS}
    for n in range(1, 4):
        d[f"생성편 특별 {n}"] = {l: GEN_SP[l].format(n=n) for l in LANGS}
    d.update(SIMPLE)
    return d


# ---------------------------------------------------------------- 부 제목(각 부 페이지 h1과 같은 번역을 씀)
TITLES = {
    "1부 · 규칙으로 조립하기 — 부품 · 문장 틀 · 조합 폭발": ("00_rule", 1),
    "2부 · 규칙의 한계와 손맛 — 규칙 밖의 그림, 그리고 연습장": ("00_rule", 2),
    "1부 · 그림을 숫자로 줄이기 — 평균 얼굴 · 오토인코더 · 축": ("01_unsupervised", 1),
    "2부 · 숫자 사이를 걷고, 엔진이 모르는 곳을 보다 — 보간 · 묶인 특징 · 튀는 얼굴 · 빈 자리": ("01_unsupervised", 2),
    "1부 · 글을 숫자로 — 이름표 · 이름표 평균 · 바꿔 끼우기 · 대조 학습": ("02_supervised", 1),
    "2부 · 노이즈에서 그림으로 — 노이즈 더하기 · 걷어 내기 · 조건 세기 · 연습장": ("02_supervised", 2),
    "1부 · 점수를 올리는 화가 — 상태 · 행동 · 보상 · 탐험 · 나중 보상 · 가치": ("03_reinforcement", 1),
    "2부 · 사람의 선호와 보상 해킹 — 둘 중 고르기 · 해킹 · 벌점 · 연습장": ("03_reinforcement", 2),
    "1부 · 일을 쪼개고, 도구를 부르고, 보고 고친다 — 에이전트의 고리": ("04_agent", 1),
    "2부 · 기억하고, 주고받고, 나눠 맡고, 사람이 승인한다 — 그리고 연습장": ("04_agent", 2),
    "1부 · 자기 그림만 먹으면 굳는다 — 자기 결과로 배우기 · 규칙 고치기 · 경로 의존 · 퍼짐": ("05_self_improve", 1),
    "2부 · 다시 넓히기 — 0편으로 돌아오다 · 처방 · 매번의 고민 · 연습장": ("05_self_improve", 2),
}


def title_labels():
    d = {}
    for ko, (ch, n) in TITLES.items():
        d[ko] = {}
        for l in LANGS:
            t = open(os.path.join(REPO, ch, f"part{n}.{l}.html"), encoding="utf-8").read()
            h1 = html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1>(.*?)</h1>", t, re.S).group(1))).strip()
            d[ko][l] = PART[l].format(n=n) + " · " + h1
    return d


# ---------------------------------------------------------------- 메뉴의 짧은 부 이름
NAV = {
    "1부 규칙으로 조립": ["Assembling by rules", "ルールで組み立て", "用规则拼装", "Сборка по правилам", "Qoidalar bilan yigʻish", "Lắp ghép theo quy tắc"],
    "2부 한계와 손맛": ["Limits and feel", "限界と手応え", "局限与手感", "Пределы и живое чувство", "Chegara va qoʻl mahorati", "Giới hạn và cảm giác tay nghề"],
    "1부 숫자로 줄이기": ["Reducing to numbers", "数字に縮める", "缩成数字", "Сжатие в числа", "Raqamga keltirish", "Thu gọn thành số"],
    "2부 사이와 바깥": ["Between and outside", "あいだと外側", "之间与外面", "Между и снаружи", "Oraliq va tashqari", "Ở giữa và bên ngoài"],
    "1부 글을 숫자로": ["Text into numbers", "文を数字に", "把文字变成数字", "Текст в числа", "Matnni raqamga", "Chữ thành số"],
    "2부 노이즈에서 그림으로": ["From noise to picture", "ノイズから絵へ", "从噪声到图画", "Из шума в картинку", "Shovqindan rasmgacha", "Từ nhiễu đến tranh"],
    "1부 점수를 올리는 화가": ["The painter who raises the score", "点数を上げる画家", "追求分数的画家", "Художник, повышающий баллы", "Ballni oshiradigan rassom", "Họa sĩ chạy điểm"],
    "2부 선호와 해킹": ["Preference and hacking", "好みとハッキング", "偏好与黑客", "Предпочтения и взлом", "Afzallik va buzish", "Sở thích và hacking"],
    "1부 쪼개고 부르고 고치기": ["Split, call, revise", "分けて・呼んで・直す", "拆分、调用、修正", "Разбить, вызвать, исправить", "Boʻl, chaqir, tuzat", "Chia, gọi, sửa"],
    "2부 기억 · 검수 · 승인": ["Memory · review · approval", "記憶 · 検収 · 承認", "记忆 · 验收 · 批准", "Память · проверка · утверждение", "Xotira · tekshiruv · tasdiq", "Ghi nhớ · kiểm tra · duyệt"],
    "1부 굳는 엔진": ["The hardening engine", "固まるエンジン", "固化的引擎", "Застывающий движок", "Qotib qolayotgan dvigatel", "Động cơ đông cứng"],
    "2부 다시 넓히기": ["Widening again", "広げ直す", "再次拓宽", "Снова расширить", "Qayta kengaytirish", "Mở rộng lại"],
    "1부 ④ 글·그림 짝짓기": ["Pairing text and pictures", "文と絵の組み合わせ", "文字与图画配对", "Сопоставление текста и картинки", "Matn va rasmni juftlash", "Ghép chữ với tranh"],
    "2부 ① 선호 점수 모델": ["Preference score model", "好みの点数モデル", "偏好评分模型", "Модель оценок предпочтений", "Afzallik ball modeli", "Mô hình điểm sở thích"],
}


def nav_labels():
    d = {}
    for ko, tr in NAV.items():
        n = int(ko[0]); c = ko.split()[1] if ko.split()[1] in CIRC else ""
        d[ko] = {l: PART[l].format(n=n) + (" " + c if c else "") + " " + tr[i] for i, l in enumerate(LANGS)}
    return d


# ---------------------------------------------------------------- 문장(6개 언어)
def L(en, ja, zh, ru, uz, vi):
    return dict(zip(LANGS, [en, ja, zh, ru, uz, vi]))


SENT = {
    "1부 ① 실험에서 부품 하나를 바꿔 보세요.": L(
        "Change one part in the Part 1 ① experiment.", "第1部 ① の実験で部品を一つ変えてみてください。", "请在第1部 ① 的实验中换掉一个部件。",
        "Поменяйте одну деталь в эксперименте части 1 ①.", "1-qism ① tajribasida bitta qismni almashtirib koʻring.", "Hãy thay một chi tiết trong thí nghiệm Phần 1 ①."),
    "규칙이 늘수록 '부딪칠 때의 규칙'도 함께 늘어납니다. 1부 ③의 조합 폭발로 이어집니다.": L(
        "As rules grow, so do the 'rules for when rules clash'. This leads to the combinatorial explosion in Part 1 ③.",
        "ルールが増えるほど「ぶつかったときのルール」も増えます。第1部 ③ の組み合わせの爆発につながります。",
        "规则越多，“冲突时的规则”也随之增加。这会引出第1部 ③ 的组合爆炸。",
        "Чем больше правил, тем больше и «правил на случай столкновения». Это ведёт к комбинаторному взрыву из части 1 ③.",
        "Qoidalar koʻpaygan sari «toʻqnashganda qoʻllanadigan qoidalar» ham koʻpayadi. Bu 1-qism ③ dagi kombinatsiya portlashiga olib keladi.",
        "Quy tắc càng nhiều thì 'quy tắc khi va chạm' cũng càng nhiều. Điều này dẫn tới bùng nổ tổ hợp ở Phần 1 ③."),
    "1부 ①의 규칙을 그대로 쓰면 됩니다. 부품 하나를 잘못 고르면 다른 인물로 판정되는 것을 직접 보게 됩니다.": L(
        "Just use the rules from Part 1 ①. You will see for yourself that picking one wrong part gets the picture judged as a different character.",
        "第1部 ① のルールをそのまま使えば大丈夫です。部品を一つ間違えると別の人物と判定されるのを自分の目で確かめられます。",
        "直接使用第1部 ① 的规则即可。你会亲眼看到，选错一个部件就会被判定为另一个人物。",
        "Достаточно правил из части 1 ①. Вы сами увидите: стоит выбрать одну деталь неверно — и картинку примут за другого персонажа.",
        "1-qism ① dagi qoidalarni oʻzgartirmasdan ishlating. Bitta qismni notoʻgʻri tanlasangiz, rasm boshqa qahramon deb baholanishini oʻzingiz koʻrasiz.",
        "Chỉ cần dùng nguyên quy tắc ở Phần 1 ①. Bạn sẽ tự thấy: chọn sai một chi tiết là tranh bị xếp thành nhân vật khác."),
    "1부 ②의 틀입니다. 목표 그림과 맞는 낱말을 골랐는지도 함께 확인합니다.": L(
        "This is the template from Part 1 ②. It also checks whether you picked words that match the target picture.",
        "第1部 ② の型です。目標の絵に合う言葉を選んだかもあわせて確かめます。", "这是第1部 ② 的框架。同时检查你选的词是否与目标图画相符。",
        "Это шаблон из части 1 ②. Заодно проверяем, подходят ли выбранные слова к целевой картинке.",
        "Bu 1-qism ② dagi andoza. Maqsad rasmga mos soʻzlarni tanlaganingiz ham tekshiriladi.",
        "Đây là khung câu ở Phần 1 ②. Đồng thời kiểm tra xem bạn có chọn từ khớp với tranh mục tiêu không."),
    "1부 ③의 조합 폭발을 계산기로 직접 확인합니다. 기준은 50%입니다.": L(
        "Check the combinatorial explosion from Part 1 ③ yourself with the calculator. The threshold is 50%.",
        "第1部 ③ の組み合わせの爆発を計算機で確かめます。基準は50%です。", "用计算器亲自确认第1部 ③ 的组合爆炸。标准是50%。",
        "Проверьте комбинаторный взрыв из части 1 ③ на калькуляторе. Порог — 50%.",
        "1-qism ③ dagi kombinatsiya portlashini kalkulyatorda oʻzingiz tekshiring. Mezon — 50%.",
        "Tự kiểm tra bùng nổ tổ hợp ở Phần 1 ③ bằng máy tính. Ngưỡng là 50%."),
    "2부 ①의 예외들입니다. 머리색이 사라졌는지, 틀이 없는지, 부품이 덮였는지 고릅니다.": L(
        "These are the exceptions from Part 2 ①. Choose whether the hair colour disappeared, the template is missing, or a part is covered.",
        "第2部 ① の例外です。髪の色が消えたのか、型がないのか、部品が隠れたのかを選びます。",
        "这些是第2部 ① 的例外。选择是发色消失了、没有框架，还是部件被遮住了。",
        "Это исключения из части 2 ①. Выберите: пропал цвет волос, нет шаблона или деталь закрыта.",
        "Bu 2-qism ① dagi istisnolar. Soch rangi yoʻqoldimi, andoza yoʻqmi yoki qism yopilib qoldimi — tanlang.",
        "Đây là các ngoại lệ ở Phần 2 ①. Hãy chọn: màu tóc biến mất, thiếu khung câu, hay chi tiết bị che."),
    " — 조건을 주면 결과가 그쪽으로 간다.": L(
        " — give a condition, and the result moves toward it.", " — 条件を与えると、結果がそちらへ向かう。", " —— 给出条件，结果就会朝那个方向走。",
        " — задайте условие, и результат сдвинется к нему.", " — shart berilsa, natija oʻsha tomonga siljiydi.", " — đưa điều kiện vào thì kết quả sẽ đi về phía đó."),
    "같은 인물을 여러 모습으로 그리려면 '나머지 숫자'를 따로 다뤄야 합니다 — 1부 ③.": L(
        "To draw the same character in many forms, the 'remaining numbers' must be handled separately — Part 1 ③.",
        "同じ人物をいろいろな姿で描くには「残りの数字」を別に扱う必要があります — 第1部 ③。",
        "要把同一个人物画成多种样子，就得单独处理“剩下的数字”——第1部 ③。",
        "Чтобы рисовать одного персонажа в разных видах, «остальные числа» нужно обрабатывать отдельно — часть 1 ③.",
        "Bitta qahramonni turli koʻrinishda chizish uchun «qolgan raqamlar»ni alohida boshqarish kerak — 1-qism ③.",
        "Muốn vẽ cùng một nhân vật ở nhiều dáng vẻ thì phải xử lý riêng 'phần số còn lại' — Phần 1 ③."),
    "1부 ②의 섞인 이름표입니다.": L("These are the mixed labels from Part 1 ②.", "第1部 ② の混ざった名札です。", "这是第1部 ② 的混合标签。",
                              "Это смешанные метки из части 1 ②.", "Bu 1-qism ② dagi aralash yorliqlar.", "Đây là nhãn trộn ở Phần 1 ②."),
    "2부 ②의 걸음 수와 또렷함입니다.": L("This is the step count and sharpness from Part 2 ②.", "第2部 ② のステップ数とくっきり度です。", "这是第2部 ② 的步数与清晰度。",
                                 "Это число шагов и чёткость из части 2 ②.", "Bu 2-qism ② dagi qadamlar soni va aniqlik.", "Đây là số bước và độ nét ở Phần 2 ②."),
    "2부 ③의 다이얼을 씁니다.": L("Use the dial from Part 2 ③.", "第2部 ③ のダイヤルを使います。", "使用第2部 ③ 的旋钮。",
                             "Используйте регулятор из части 2 ③.", "2-qism ③ dagi murvatdan foydalaning.", "Dùng núm vặn ở Phần 2 ③."),
    "그 '거꾸로 걷는 법'을 배우는 것이 확산 엔진입니다 — 2부 ②.": L(
        "Learning that 'way of walking backward' is what a diffusion engine does — Part 2 ②.", "その「逆向きに歩く方法」を学ぶのが拡散エンジンです — 第2部 ②。",
        "学会那种“倒着走的方法”的，就是扩散引擎——第2部 ②。", "Диффузионный движок учится именно этому «шагу назад» — часть 2 ②.",
        "Oʻsha «orqaga yurish usuli»ni oʻrganadigan narsa — diffuziya dvigateli — 2-qism ②.", "Thứ học 'cách đi ngược' đó chính là động cơ khuếch tán — Phần 2 ②."),
    "흐린 평균이 아니라 또렷한 한 장이라는 것이 1부 ②의 이름표 평균과 다른 점입니다.": L(
        "Unlike the label average in Part 1 ②, the result is one sharp picture, not a blurry average.",
        "ぼやけた平均ではなく、くっきりした一枚であることが第1部 ② の名札の平均との違いです。",
        "与第1部 ② 的标签平均不同，这里得到的是一张清晰的图，而不是模糊的平均。",
        "В отличие от среднего по меткам из части 1 ②, здесь выходит одна чёткая картинка, а не размытое среднее.",
        "1-qism ② dagi yorliq oʻrtachasidan farqi — xira oʻrtacha emas, aniq bitta rasm chiqadi.",
        "Khác với trung bình nhãn ở Phần 1 ②, kết quả là một tấm rõ nét chứ không phải trung bình mờ."),
    ", 그리고 ": L(", and ", "、そして", "，以及", ", а также ", ", shuningdek ", ", và "),
    "가 보상이 됩니다.": L(" serve as the reward.", "が報酬になります。", "成为奖励。", " становятся наградой.", " mukofot boʻladi.", " trở thành phần thưởng."),
    "1부 ①의 상태 · 행동 · 보상입니다.": L("These are the state · action · reward from Part 1 ①.", "第1部 ① の状態 · 行動 · 報酬です。", "这是第1部 ① 的状态 · 行动 · 奖励。",
                                     "Это состояние · действие · награда из части 1 ①.", "Bu 1-qism ① dagi holat · harakat · mukofot.", "Đây là trạng thái · hành động · phần thưởng ở Phần 1 ①."),
    "1부 ②의 탐험과 활용입니다.": L("This is exploration and exploitation from Part 1 ②.", "第1部 ② の探索と活用です。", "这是第1部 ② 的探索与利用。",
                              "Это исследование и использование из части 1 ②.", "Bu 1-qism ② dagi izlanish va foydalanish.", "Đây là thăm dò và khai thác ở Phần 1 ②."),
    "2부 ②의 감시입니다.": L("This is the monitoring from Part 2 ②.", "第2部 ② の監視です。", "这是第2部 ② 的监视。",
                         "Это наблюдение из части 2 ②.", "Bu 2-qism ② dagi kuzatuv.", "Đây là phần giám sát ở Phần 2 ②."),
    "2부 ③의 벌점입니다.": L("This is the penalty from Part 2 ③.", "第2部 ③ の罰点です。", "这是第2部 ③ 的惩罚。",
                         "Это штраф из части 2 ③.", "Bu 2-qism ③ dagi jarima.", "Đây là phần phạt ở Phần 2 ③."),
    "우리 실험에서 λ = 0이면 점수 100%인데 원래에서 34.4나 멀어졌고, λ = 0.2면 89.6%에 8.6만 멀어졌어요. 이 상자의 숫자는 계산을 보이려는 예시값이에요.": L(
        "In our experiment, λ = 0 gave a 100% score but drifted 34.4 from the original, while λ = 0.2 gave 89.6% and drifted only 8.6. The numbers in this box are example values to show the calculation.",
        "私たちの実験では λ = 0 だと点数100%なのに元から34.4も離れ、λ = 0.2 だと89.6%で8.6しか離れませんでした。この箱の数字は計算を見せるための例の値です。",
        "在我们的实验中，λ = 0 时分数是100%，却离原来远了34.4；λ = 0.2 时是89.6%，只远了8.6。这个框里的数字是为了展示计算的示例值。",
        "В нашем эксперименте при λ = 0 оценка 100%, но удаление от исходника 34,4, а при λ = 0,2 — 89,6% и удаление всего 8,6. Числа в этом блоке — примерные значения для показа расчёта.",
        "Bizning tajribada λ = 0 boʻlganda ball 100%, lekin asl holatdan 34,4 uzoqlashdi; λ = 0,2 boʻlganda esa 89,6% va atigi 8,6 uzoqlashdi. Bu qutidagi raqamlar hisobni koʻrsatish uchun misol qiymatlar.",
        "Trong thí nghiệm của chúng ta, λ = 0 cho điểm 100% nhưng xa bản gốc 34,4; λ = 0,2 cho 89,6% và chỉ xa 8,6. Các số trong ô này là giá trị ví dụ để minh họa phép tính."),
    "거리 1만 가고 점수 0.7이면 0.7 − 0.2 × 1 = 0.5 > 0.3 — 덜 가는 쪽이 낫다": L(
        "Moving only distance 1 with score 0.7 gives 0.7 − 0.2 × 1 = 0.5 > 0.3 — moving less is better",
        "距離1だけ進んで点数0.7なら 0.7 − 0.2 × 1 = 0.5 > 0.3 — あまり進まない方がよい",
        "只走距离1、分数0.7时，0.7 − 0.2 × 1 = 0.5 > 0.3 —— 少走一点更好",
        "Если пройти лишь расстояние 1 при оценке 0,7: 0,7 − 0,2 × 1 = 0,5 > 0,3 — лучше уходить меньше",
        "Faqat 1 masofa yurib ball 0,7 boʻlsa: 0,7 − 0,2 × 1 = 0,5 > 0,3 — kamroq yurgan maʼqul",
        "Chỉ đi khoảng cách 1 với điểm 0,7 thì 0,7 − 0,2 × 1 = 0,5 > 0,3 — đi ít hơn thì tốt hơn"),
    " — 걸음 수를 늘리면 보상(목표 인물 확률)이 오릅니다. 원래 얼굴에서 얼마나 멀어졌는지도 함께 봅니다(2부 ③). 정답 대신 점수만 받는 것이 지도학습과 다른 점입니다.": L(
        " — as the number of steps grows, the reward (the probability of the target character) rises. We also watch how far the face has drifted from the original (Part 2 ③). Getting only a score instead of a correct answer is what sets this apart from supervised learning.",
        " — ステップ数を増やすと報酬（目標人物の確率）が上がります。元の顔からどれだけ離れたかもあわせて見ます（第2部 ③）。正解の代わりに点数だけを受け取るのが教師あり学習との違いです。",
        " —— 增加步数，奖励（目标人物的概率）就会上升。同时也观察离原来的脸有多远（第2部 ③）。只得到分数而不是正确答案，这是与监督学习的不同之处。",
        " — если увеличить число шагов, награда (вероятность целевого персонажа) растёт. Смотрим также, насколько далеко ушли от исходного лица (часть 2 ③). В отличие от обучения с учителем, здесь нет правильного ответа — только оценка.",
        " — qadamlar sonini oshirsangiz, mukofot (maqsad qahramon ehtimoli) oshadi. Asl yuzdan qanchalik uzoqlashgani ham birga kuzatiladi (2-qism ③). Toʻgʻri javob oʻrniga faqat ball olinishi — nazorat ostida oʻqitishdan farqi.",
        " — tăng số bước thì phần thưởng (xác suất nhân vật mục tiêu) tăng. Đồng thời xem khuôn mặt đã xa bản gốc bao nhiêu (Phần 2 ③). Chỉ nhận điểm thay vì đáp án đúng là điểm khác với học có giám sát."),
    " 조건에서 결과까지의 흐름, 그리고 앞 편의 엔진들이 이 편의 도구입니다.": L(
        " The flow from condition to result, along with the engines from earlier parts, are the tools of this part.",
        " 条件から結果までの流れ、そして前の編のエンジンたちがこの編の道具です。",
        " 从条件到结果的流程，以及前几篇的引擎，就是本篇的工具。",
        " Путь от условия к результату и движки из прошлых выпусков — инструменты этого выпуска.",
        " Shartdan natijagacha boʻlgan oqim va oldingi qismlardagi dvigatellar — bu qismning vositalari.",
        " Dòng chảy từ điều kiện đến kết quả, cùng các động cơ ở những phần trước, là công cụ của phần này."),
    "에서 찾은 첫 빈 자리는 일일 알바 노을의 자리입니다. 이 편의 새 알바는 노을 자리와 겹치지 않는 다른 빈 자리(보라 깃발에서 떨어진 곳)에서 출발합니다.": L(
        " — the first empty spot found there belongs to Noeul, the one-day part-timer. This part's new part-timer starts from a different empty spot that does not overlap Noeul's (away from the purple flag).",
        "で見つけた最初の空き場所は、日雇いバイトのノウルの場所です。この編の新しいバイトは、ノウルの場所と重ならない別の空き場所（紫の旗から離れたところ）から出発します。",
        "中找到的第一个空位，是日工打工者诺乌尔的位置。本篇的新打工者从不与诺乌尔位置重叠的另一个空位（离紫色旗子较远的地方）出发。",
        " — первое пустое место, найденное там, принадлежит Ноыль, подработчице на один день. Новая подработчица этого выпуска начинает с другого пустого места, не пересекающегося с местом Ноыль (подальше от фиолетового флажка).",
        " — u yerda topilgan birinchi boʻsh joy bir kunlik yordamchi Noul joyi. Bu qismning yangi yordamchisi Noul joyi bilan ustma-ust tushmaydigan boshqa boʻsh joydan (binafsha bayroqdan uzoqroqdan) boshlaydi.",
        " — chỗ trống đầu tiên tìm thấy ở đó là chỗ của Noeul, cô làm thêm một ngày. Người làm thêm mới của phần này xuất phát từ một chỗ trống khác, không trùng chỗ của Noeul (cách xa lá cờ tím)."),
    "1부 ①의 일 쪼개기입니다.": L("This is the work splitting from Part 1 ①.", "第1部 ① の仕事の分割です。", "这是第1部 ① 的工作拆分。",
                              "Это разбиение задачи из части 1 ①.", "Bu 1-qism ① dagi ishni boʻlish.", "Đây là phần chia việc ở Phần 1 ①."),
    "1부 ②의 도구 상자입니다.": L("This is the toolbox from Part 1 ②.", "第1部 ② の道具箱です。", "这是第1部 ② 的工具箱。",
                              "Это набор инструментов из части 1 ②.", "Bu 1-qism ② dagi vositalar qutisi.", "Đây là hộp công cụ ở Phần 1 ②."),
    "1부 ③의 고리입니다.": L("This is the loop from Part 1 ③.", "第1部 ③ のループです。", "这是第1部 ③ 的循环。",
                         "Это цикл из части 1 ③.", "Bu 1-qism ③ dagi halqa.", "Đây là vòng lặp ở Phần 1 ③."),
    "2부 ④의 승인입니다.": L("This is the approval from Part 2 ④.", "第2部 ④ の承認です。", "这是第2部 ④ 的批准。",
                         "Это утверждение из части 2 ④.", "Bu 2-qism ④ dagi tasdiqlash.", "Đây là phần duyệt ở Phần 2 ④."),
    "1부 ①·④의 되먹이기와 퍼짐입니다.": L("This is the feedback and spread from Part 1 ①·④.", "第1部 ①·④ のフィードバックと広がりです。", "这是第1部 ①·④ 的回馈与离散度。",
                                    "Это обратная подача и разброс из части 1 ①·④.", "Bu 1-qism ①·④ dagi qayta taʼsir va tarqalish.", "Đây là phản hồi và độ lan tỏa ở Phần 1 ①·④."),
    "2부 ②의 처방입니다.": L("These are the remedies from Part 2 ②.", "第2部 ② の処方です。", "这是第2部 ② 的对策。",
                         "Это рецепты из части 2 ②.", "Bu 2-qism ② dagi tuzatish usullari.", "Đây là các phương pháp ở Phần 2 ②."),
    " 생성 1 2부 ④와 같은 조건으로 노을 자리에서 떨어진 빈 곳을 고릅니다.": L(
        " Under the same conditions as Gen 1 Part 2 ④, pick an empty spot away from Noeul's spot.",
        " 生成 1 第2部 ④ と同じ条件で、ノウルの場所から離れた空き場所を選びます。",
        " 按照与生成 1 第2部 ④ 相同的条件，选出远离诺乌尔位置的空位。",
        " В тех же условиях, что в генерации 1, части 2 ④, выбираем пустое место подальше от места Ноыль.",
        " Generatsiya 1, 2-qism ④ dagi shartlar bilan Noul joyidan uzoqdagi boʻsh joyni tanlaymiz.",
        " Với điều kiện giống Sinh 1 Phần 2 ④, chọn chỗ trống cách xa chỗ của Noeul."),
    " — 세대 시뮬레이터: 퍼짐이 처음 80% 아래로 떨어지는 세대 찾기. 처방 조합대·다양성 계기판: 처방을 골라 퍼짐 · 박사 비율 · 노을 자리 지키기. 마지막 모집 데스크: 생성 1 2부 ④와 같은 조건으로 노을 자리에서 떨어진 빈 곳 고르기.": L(
        " — Generation simulator: find the generation where spread first drops below 80%. Remedy mixing table · diversity gauge: choose remedies to protect spread · Doctor ratio · Noeul's spot. Final recruiting desk: under the same conditions as Gen 1 Part 2 ④, pick an empty spot away from Noeul's spot.",
        " — 世代シミュレーター：広がりが初めて80%を下回る世代を探す。処方の組み合わせ台・多様性メーター：処方を選んで広がり · 博士の割合 · ノウルの場所を守る。最後の募集デスク：生成 1 第2部 ④ と同じ条件でノウルの場所から離れた空き場所を選ぶ。",
        " —— 世代模拟器：找出离散度首次跌破80%的世代。对策组合台·多样性仪表：选择对策，守住离散度 · 博士比例 · 诺乌尔的位置。最后的招募台：按照与生成 1 第2部 ④ 相同的条件，选出远离诺乌尔位置的空位。",
        " — Симулятор поколений: найдите поколение, где разброс впервые падает ниже 80%. Стол рецептов · датчик разнообразия: выбирайте рецепты, чтобы сохранить разброс · долю Доктора · место Ноыль. Последний стол набора: в тех же условиях, что в генерации 1, части 2 ④, выберите пустое место подальше от места Ноыль.",
        " — Avlod simulyatori: tarqalish birinchi marta 80% dan pastga tushgan avlodni toping. Tuzatishlar stoli · xilma-xillik koʻrsatkichi: tuzatishlarni tanlab tarqalish · Doktor ulushi · Noul joyini saqlang. Soʻnggi yollash stoli: Generatsiya 1, 2-qism ④ dagi shartlar bilan Noul joyidan uzoqdagi boʻsh joyni tanlang.",
        " — Mô phỏng thế hệ: tìm thế hệ mà độ lan tỏa lần đầu rơi xuống dưới 80%. Bàn phối phương pháp · đồng hồ đa dạng: chọn phương pháp để giữ độ lan tỏa · tỷ lệ Tiến sĩ · chỗ của Noeul. Bàn tuyển cuối cùng: với điều kiện giống Sinh 1 Phần 2 ④, chọn chỗ trống cách xa chỗ của Noeul."),
    "두 작은 부가 한 큰 부를 이룹니다(예: 1.1부 · 1.2부 = 1부). 앞 작은 부에서 원리를 보고, 뒤 작은 부에서 이어서 씁니다.": L(
        "Two small parts make up one big part (e.g. Part 1.1 · Part 1.2 = Part 1). See the principle in the first small part, then put it to use in the second.",
        "二つの小さな部で一つの大きな部になります（例：1.1部 · 1.2部 = 第1部）。前の小さな部で原理を見て、後ろの小さな部で続けて使います。",
        "两个小部分组成一个大部分（例：1.1部 · 1.2部 = 第1部）。先在前一个小部分看原理，再在后一个小部分接着运用。",
        "Две малые части составляют одну большую (например, 1.1 · 1.2 = часть 1). В первой малой части смотрим принцип, во второй — применяем его дальше.",
        "Ikki kichik qism bitta katta qismni tashkil etadi (masalan, 1.1 · 1.2 = 1-qism). Oldingi kichik qismda tamoyilni koʻrasiz, keyingisida davom ettirib qoʻllaysiz.",
        "Hai phần nhỏ tạo thành một phần lớn (ví dụ: phần 1.1 · 1.2 = Phần 1). Xem nguyên lý ở phần nhỏ trước, rồi dùng tiếp ở phần nhỏ sau."),
    "한글은 첫소리·가운뎃소리·끝소리를 모아 한 음절을 만듭니다. 위 실험에서 '봇'은 ㅂ + ㅗ + ㅅ, 번호 (7×21 + 8)×28 + 19 = 4,359입니다. 맞혀야 할 모양의 가짓수가 알파벳보다 훨씬 많습니다.": L(
        "Hangul builds one syllable by combining an initial, a medial and a final sound. In the experiment above, '봇' is ㅂ + ㅗ + ㅅ, number (7×21 + 8)×28 + 19 = 4,359. There are far more shapes to get right than in the alphabet.",
        "ハングルは初声・中声・終声を組み合わせて一つの音節を作ります。上の実験で「봇」は ㅂ + ㅗ + ㅅ、番号は (7×21 + 8)×28 + 19 = 4,359 です。当てるべき形の種類がアルファベットよりずっと多いのです。",
        "韩文由初声·中声·终声组合成一个音节。在上面的实验中，“봇”是 ㅂ + ㅗ + ㅅ，编号为 (7×21 + 8)×28 + 19 = 4,359。需要画对的字形种类比字母多得多。",
        "Хангыль складывает один слог из начального, среднего и конечного звука. В эксперименте выше «봇» — это ㅂ + ㅗ + ㅅ, номер (7×21 + 8)×28 + 19 = 4 359. Форм, которые нужно угадать, намного больше, чем в алфавите.",
        "Hangul bosh, oʻrta va oxirgi tovushni birlashtirib bitta boʻgʻin yasaydi. Yuqoridagi tajribada «봇» — ㅂ + ㅗ + ㅅ, raqami (7×21 + 8)×28 + 19 = 4 359. Topilishi kerak boʻlgan shakllar soni alifbodagidan ancha koʻp.",
        "Hangul ghép âm đầu, âm giữa và âm cuối thành một âm tiết. Trong thí nghiệm trên, '봇' là ㅂ + ㅗ + ㅅ, số thứ tự (7×21 + 8)×28 + 19 = 4.359. Số hình chữ phải vẽ đúng nhiều hơn bảng chữ cái rất nhiều."),
    "자료: 생성 1 얼굴 엔진(주성분 32축)과 생성 2의 얼굴 판별기(보상). 화가의 행동은 앞 8축 중 하나를 +/− 한 걸음 움직이는 16가지. 1부 ④의 일 순서 세계와 2부 ① 평가 위원의 숨은 취향은 예시값입니다. 그림 도구를 실제로 강화학습시키는 것이 아니라 작은 장난감 세계이며, 'AI가 좋은 그림을 원한다'가 아니라 정해진 보상을 키울 뿐입니다. 출처: Sutton·Barto(2018), Watkins(1989), Bradley·Terry(1952), Christiano 외(2017), Ouyang 외(2022), Rafailov 외(2023) DPO, Amodei 외(2016), Goodhart(1975). 모든 숫자는 실제로 계산한 값입니다.": L(
        "Data: the Gen 1 face engine (32 principal axes) and the Gen 2 face discriminator (reward). The painter's actions are 16 moves of one step +/− along one of the first 8 axes. The task-order world in Part 1 ④ and the evaluators' hidden tastes in Part 2 ① are example values. This is not real reinforcement learning of a drawing tool but a small toy world; the AI does not 'want a good picture', it only increases a given reward. Sources: Sutton·Barto (2018), Watkins (1989), Bradley·Terry (1952), Christiano et al. (2017), Ouyang et al. (2022), Rafailov et al. (2023) DPO, Amodei et al. (2016), Goodhart (1975). All numbers were actually computed.",
        "資料：生成 1 の顔エンジン（主成分32軸）と生成 2 の顔判別器（報酬）。画家の行動は前の8軸のどれか一つを +/− 一歩動かす16通り。第1部 ④ の仕事順の世界と第2部 ① の評価委員の隠れた好みは例の値です。絵のツールを実際に強化学習させるのではなく小さなおもちゃの世界であり、「AIがよい絵を望む」のではなく決められた報酬を大きくするだけです。出典：Sutton·Barto(2018)、Watkins(1989)、Bradley·Terry(1952)、Christiano ほか(2017)、Ouyang ほか(2022)、Rafailov ほか(2023) DPO、Amodei ほか(2016)、Goodhart(1975)。すべての数字は実際に計算した値です。",
        "资料：生成 1 的人脸引擎（主成分32轴）与生成 2 的人脸判别器（奖励）。画家的行动是把前8个轴中的一个 +/− 移动一步，共16种。第1部 ④ 的工作顺序世界和第2部 ① 评委的隐藏偏好是示例值。这并不是真的对绘图工具做强化学习，而是一个小小的玩具世界；不是“AI想要好图”，只是把设定好的奖励变大而已。出处：Sutton·Barto(2018)、Watkins(1989)、Bradley·Terry(1952)、Christiano 等(2017)、Ouyang 等(2022)、Rafailov 等(2023) DPO、Amodei 等(2016)、Goodhart(1975)。所有数字都是实际计算的值。",
        "Источники: движок лица генерации 1 (32 главные оси) и дискриминатор лица генерации 2 (награда). Действия художника — 16 вариантов: сдвинуть одну из первых 8 осей на шаг +/−. Порядок работ в части 1 ④ и скрытые вкусы оценщиков в части 2 ① — примерные значения. Это не настоящее обучение с подкреплением инструмента для рисования, а маленький игрушечный мир: ИИ не «хочет хорошую картину», он лишь увеличивает заданную награду. Источники: Sutton·Barto (2018), Watkins (1989), Bradley·Terry (1952), Christiano и др. (2017), Ouyang и др. (2022), Rafailov и др. (2023) DPO, Amodei и др. (2016), Goodhart (1975). Все числа вычислены на самом деле.",
        "Maʼlumot: Generatsiya 1 yuz dvigateli (32 bosh oʻq) va Generatsiya 2 yuz farqlovchisi (mukofot). Rassomning harakatlari — birinchi 8 oʻqdan birini +/− bir qadam surishning 16 turi. 1-qism ④ dagi ish tartibi dunyosi va 2-qism ① dagi baholovchilarning yashirin didi — misol qiymatlar. Bu rasm vositasini haqiqatan mustahkamlab oʻqitish emas, kichik oʻyinchoq dunyo; «AI yaxshi rasm xohlaydi» emas, faqat belgilangan mukofotni oshiradi. Manbalar: Sutton·Barto (2018), Watkins (1989), Bradley·Terry (1952), Christiano va boshq. (2017), Ouyang va boshq. (2022), Rafailov va boshq. (2023) DPO, Amodei va boshq. (2016), Goodhart (1975). Barcha raqamlar haqiqatan hisoblangan.",
        "Dữ liệu: động cơ khuôn mặt Sinh 1 (32 trục chính) và bộ phân biệt khuôn mặt Sinh 2 (phần thưởng). Hành động của họa sĩ gồm 16 kiểu: dịch một trong 8 trục đầu +/− một bước. Thế giới thứ tự công việc ở Phần 1 ④ và sở thích ẩn của ban chấm ở Phần 2 ① là giá trị ví dụ. Đây không phải huấn luyện tăng cường thật cho công cụ vẽ mà là một thế giới đồ chơi nhỏ; AI không 'muốn tranh đẹp', nó chỉ làm tăng phần thưởng đã định. Nguồn: Sutton·Barto (2018), Watkins (1989), Bradley·Terry (1952), Christiano và cs. (2017), Ouyang và cs. (2022), Rafailov và cs. (2023) DPO, Amodei và cs. (2016), Goodhart (1975). Mọi con số đều được tính thật."),
    "자료: 생성 1 얼굴 엔진(얼굴 550장, 주성분 32축)의 숫자. 세대 실험은 빌드 때 가우스 혼합(무리 4개)을 엔진으로 삼아 씨앗 3개를 돌린 평균입니다(build/make_g5_data.py). '그럴듯한 얼굴만 남기기'는 엔진이 매긴 가능도로 고르는 것이고, 판별기·밝기·깨짐 기준은 생성 2~4와 같습니다. 1부 ④ 단순 모형(표본 n개로 분산을 다시 재면 평균적으로 (n−1)/n배)은 정규분포를 표본으로 다시 맞추는 모형의 계산이며, 실제 엔진 결과는 다르게 움직입니다. 처방의 '새 자료'는 실제 얼굴 550장에서 무작위로 섞은 것이고, 빈 곳 탐험의 세기 0.25는 예시값입니다. 자기 생성 자료로 다시 배우면 다양성이 줄어드는 현상은 실제 연구로 관찰되었지만, 속도와 정도는 조건마다 다르고 새 자료를 섞으면 늦추거나 막을 수 있다는 보고도 있습니다. AI가 창의적일 수 없다는 뜻이 아닙니다 — 새 자료·사람 판단 없이 자기 결과만 되먹일 때의 이야기입니다. 출처: Shumailov 외(2024), Alemohammad 외(2023), Eggenberger·Pólya(1923), Arthur(1989). 모든 숫자는 실제로 계산한 값입니다.": L(
        "Data: numbers from the Gen 1 face engine (550 faces, 32 principal axes). The generation experiment is the average of 3 seeds, run at build time with a Gaussian mixture (4 clusters) as the engine (build/make_g5_data.py). 'Keeping only plausible faces' means choosing by the likelihood the engine assigns; the discriminator, brightness and breakage criteria are the same as in Gen 2–4. The simple model in Part 1 ④ (re-measuring variance from n samples gives on average (n−1)/n times) is the calculation for a model that refits a normal distribution to samples; the real engine behaves differently. The 'new data' in the remedies is randomly mixed from the 550 real faces, and the empty-spot exploration strength of 0.25 is an example value. Loss of diversity when relearning from self-generated data has been observed in real research, but its speed and degree vary by conditions, and there are reports that mixing in new data can slow or prevent it. This does not mean AI cannot be creative — it is about feeding back only its own results without new data or human judgement. Sources: Shumailov et al. (2024), Alemohammad et al. (2023), Eggenberger·Pólya (1923), Arthur (1989). All numbers were actually computed.",
        "資料：生成 1 の顔エンジン（顔550枚、主成分32軸）の数字。世代実験はビルド時にガウス混合（群れ4つ）をエンジンにして種3つを回した平均です（build/make_g5_data.py）。「もっともらしい顔だけ残す」はエンジンがつけた尤度で選ぶことで、判別器・明るさ・崩れの基準は生成 2〜4 と同じです。第1部 ④ の単純なモデル（標本 n 個で分散を測り直すと平均で (n−1)/n 倍）は正規分布を標本で合わせ直すモデルの計算で、実際のエンジンの結果は違う動きをします。処方の「新しい資料」は実際の顔550枚から無作為に混ぜたもので、空き場所探索の強さ0.25は例の値です。自分で生成した資料で学び直すと多様性が減る現象は実際の研究で観察されていますが、速さと程度は条件ごとに違い、新しい資料を混ぜると遅らせたり防いだりできるという報告もあります。AIが創造的になれないという意味ではありません — 新しい資料・人の判断なしに自分の結果だけを戻すときの話です。出典：Shumailov ほか(2024)、Alemohammad ほか(2023)、Eggenberger·Pólya(1923)、Arthur(1989)。すべての数字は実際に計算した値です。",
        "资料：生成 1 人脸引擎（人脸550张、主成分32轴）的数字。世代实验是在构建时以高斯混合（4个群）为引擎、用3个种子运行的平均值（build/make_g5_data.py）。“只留下像样的脸”是按引擎给出的似然来挑选；判别器、亮度、崩坏的标准与生成 2~4 相同。第1部 ④ 的简单模型（用 n 个样本重新测方差，平均变为 (n−1)/n 倍）是用样本重新拟合正态分布的模型的计算，实际引擎的结果会有不同表现。对策中的“新资料”是从550张真实人脸中随机混入的，空位探索强度0.25是示例值。用自己生成的资料重新学习会使多样性减少，这一现象已在实际研究中观察到，但速度和程度因条件而异，也有报告称混入新资料可以延缓或阻止它。这并不是说AI不能有创造性——这里说的是在没有新资料和人的判断时只回馈自身结果的情况。出处：Shumailov 等(2024)、Alemohammad 等(2023)、Eggenberger·Pólya(1923)、Arthur(1989)。所有数字都是实际计算的值。",
        "Источники: числа движка лица генерации 1 (550 лиц, 32 главные оси). Эксперимент с поколениями — среднее по 3 зёрнам, рассчитанное при сборке с гауссовой смесью (4 группы) в роли движка (build/make_g5_data.py). «Оставлять только правдоподобные лица» — значит выбирать по правдоподобию, которое ставит движок; критерии дискриминатора, яркости и поломок те же, что в генерации 2–4. Простая модель из части 1 ④ (если заново мерить дисперсию по n образцам, она в среднем умножается на (n−1)/n) — расчёт для модели, которая заново подгоняет нормальное распределение по образцам; настоящий движок ведёт себя иначе. «Новые данные» в рецептах случайно подмешаны из 550 реальных лиц, а сила поиска пустых мест 0,25 — примерное значение. Потеря разнообразия при переобучении на собственных данных наблюдалась в реальных исследованиях, но скорость и степень зависят от условий, и есть сообщения, что подмешивание новых данных замедляет или предотвращает её. Это не значит, что ИИ не может быть творческим, — речь о случае, когда без новых данных и человеческой оценки в цикл подаются только свои результаты. Источники: Shumailov и др. (2024), Alemohammad и др. (2023), Eggenberger·Pólya (1923), Arthur (1989). Все числа вычислены на самом деле.",
        "Maʼlumot: Generatsiya 1 yuz dvigateli (550 ta yuz, 32 bosh oʻq) raqamlari. Avlod tajribasi — yigʻish paytida Gauss aralashmasi (4 guruh) dvigatel sifatida olinib, 3 ta urugʻ bilan ishlatilgan oʻrtacha (build/make_g5_data.py). «Faqat ishonarli yuzlarni qoldirish» — dvigatel bergan ehtimollik boʻyicha tanlash; farqlovchi, yorqinlik va buzilish mezonlari Generatsiya 2–4 dagi bilan bir xil. 1-qism ④ dagi oddiy model (n ta namuna bilan dispersiya qayta oʻlchansa, oʻrtacha (n−1)/n barobar boʻladi) normal taqsimotni namunalarga qayta moslaydigan model hisobi; haqiqiy dvigatel natijasi boshqacha harakat qiladi. Tuzatishlardagi «yangi maʼlumot» 550 ta haqiqiy yuzdan tasodifiy aralashtirilgan, boʻsh joyni izlash kuchi 0,25 esa misol qiymat. Oʻzi yaratgan maʼlumotdan qayta oʻrganilganda xilma-xillik kamayishi haqiqiy tadqiqotlarda kuzatilgan, ammo tezligi va darajasi sharoitga qarab farq qiladi, yangi maʼlumot aralashtirilsa uni sekinlatish yoki toʻxtatish mumkinligi haqida xabarlar ham bor. Bu AI ijodkor boʻla olmaydi degani emas — gap yangi maʼlumot va inson bahosisiz faqat oʻz natijasini qaytarib berish haqida. Manbalar: Shumailov va boshq. (2024), Alemohammad va boshq. (2023), Eggenberger·Pólya (1923), Arthur (1989). Barcha raqamlar haqiqatan hisoblangan.",
        "Dữ liệu: số liệu của động cơ khuôn mặt Sinh 1 (550 khuôn mặt, 32 trục chính). Thí nghiệm thế hệ là trung bình của 3 hạt giống, chạy lúc dựng trang với hỗn hợp Gauss (4 cụm) làm động cơ (build/make_g5_data.py). 'Chỉ giữ khuôn mặt hợp lý' là chọn theo độ hợp lý mà động cơ chấm; tiêu chí bộ phân biệt, độ sáng và lỗi vỡ giống Sinh 2–4. Mô hình đơn giản ở Phần 1 ④ (đo lại phương sai bằng n mẫu thì trung bình còn (n−1)/n lần) là phép tính cho mô hình khớp lại phân phối chuẩn bằng mẫu; động cơ thật vận hành khác. 'Dữ liệu mới' trong các phương pháp được trộn ngẫu nhiên từ 550 khuôn mặt thật, còn cường độ thăm dò chỗ trống 0,25 là giá trị ví dụ. Hiện tượng đa dạng giảm khi học lại từ dữ liệu tự sinh đã được quan sát trong nghiên cứu thật, nhưng tốc độ và mức độ khác nhau theo điều kiện, và có báo cáo rằng trộn dữ liệu mới có thể làm chậm hoặc ngăn nó. Điều này không có nghĩa AI không thể sáng tạo — đây là chuyện khi chỉ đưa lại kết quả của chính mình mà không có dữ liệu mới hay phán đoán của con người. Nguồn: Shumailov và cs. (2024), Alemohammad và cs. (2023), Eggenberger·Pólya (1923), Arthur (1989). Mọi con số đều được tính thật."),
}

# 같은 문장(1부 ① 요약 숫자 등) — 일부 언어에만 남은 것
SENT.update({
    "1부 ① 요약 숫자를 보세요.": L("See the summary numbers in Part 1 ①.", "第1部 ① の要約の数字を見てください。", "请看第1部 ① 的摘要数字。",
                               "Посмотрите на итоговые числа в части 1 ①.", "1-qism ① dagi xulosa raqamlariga qarang.", "Hãy xem các số tóm tắt ở Phần 1 ①."),
    "1부 ①의 평균 얼굴을 떠올려 보세요.": L("Recall the average face from Part 1 ①.", "第1部 ① の平均の顔を思い出してください。", "请回想第1部 ① 的平均脸。",
                                   "Вспомните среднее лицо из части 1 ①.", "1-qism ① dagi oʻrtacha yuzni eslang.", "Hãy nhớ lại khuôn mặt trung bình ở Phần 1 ①."),
    " — 두 그림의 점수 차이를 S자 곡선에 넣으면 0~1 사이 확률이 됩니다. 차이가 0이면 반반입니다.": L(
        " — put the score difference between two pictures into an S-curve and you get a probability between 0 and 1. A difference of 0 means fifty-fifty.",
        " — 二つの絵の点数の差をS字曲線に入れると0〜1の確率になります。差が0なら半々です。", " —— 把两张图的分数差放进S形曲线，就得到0~1之间的概率。差为0时是一半一半。",
        " — если подставить разницу оценок двух картинок в S-образную кривую, получится вероятность от 0 до 1. При разнице 0 — пополам.",
        " — ikki rasm ballari farqini S shaklidagi egri chiziqqa qoʻysangiz, 0–1 oraligʻidagi ehtimollik chiqadi. Farq 0 boʻlsa — teng yarim.",
        " — đưa hiệu điểm của hai tranh vào đường cong chữ S sẽ được xác suất trong khoảng 0~1. Hiệu bằng 0 thì là năm ăn năm thua."),
    "w = 0: 0.2 (조건 무시) · w = 1: 0.2 + 1 × 0.3 = 0.5 (조건 그대로)": L(
        "w = 0: 0.2 (condition ignored) · w = 1: 0.2 + 1 × 0.3 = 0.5 (condition as is)", "w = 0: 0.2（条件を無視）· w = 1: 0.2 + 1 × 0.3 = 0.5（条件どおり）",
        "w = 0: 0.2（忽略条件）· w = 1: 0.2 + 1 × 0.3 = 0.5（照条件）", "w = 0: 0,2 (условие игнорируется) · w = 1: 0,2 + 1 × 0,3 = 0,5 (условие как есть)",
        "w = 0: 0,2 (shart eʼtiborsiz) · w = 1: 0,2 + 1 × 0,3 = 0,5 (shart oʻzicha)", "w = 0: 0,2 (bỏ qua điều kiện) · w = 1: 0,2 + 1 × 0,3 = 0,5 (giữ nguyên điều kiện)"),
    "연구실 그림 속 모아를 80년대 TV 애니 셀화 화풍으로 다시 그림": L(
        "Moa from the lab picture redrawn in the style of 1980s TV anime cels", "研究室の絵のモアを80年代TVアニメのセル画風で描き直した絵", "把研究室图里的茉雅用80年代电视动画赛璐珞画风重画",
        "Моа с картинки лаборатории, перерисованная в стиле целлулоидной ТВ-анимации 80-х", "Laboratoriya rasmidagi Moa 80-yillar TV anime sel uslubida qayta chizilgan",
        "Moa trong tranh phòng thí nghiệm được vẽ lại theo phong cách cel anime truyền hình thập niên 80"),
    "연구실 그림 속 하루를 80년대 TV 애니 셀화 화풍으로 다시 그림": L(
        "Haru from the lab picture redrawn in the style of 1980s TV anime cels", "研究室の絵のハルを80年代TVアニメのセル画風で描き直した絵", "把研究室图里的夏用80年代电视动画赛璐珞画风重画",
        "Хару с картинки лаборатории, перерисованная в стиле целлулоидной ТВ-анимации 80-х", "Laboratoriya rasmidagi Haru 80-yillar TV anime sel uslubida qayta chizilgan",
        "Haru trong tranh phòng thí nghiệm được vẽ lại theo phong cách cel anime truyền hình thập niên 80"),
    "왜 줄일까요? 그림을 만드는 단계(생성편 2의 노이즈 걷어 내기)는 수십 번 되풀이됩니다. 숫자 78만 개를 수십 번 계산하는 것보다 1만 6천 개를 계산하는 편이 훨씬 가볍습니다. 대신 줄였다 되살리는 과정에서 아주 작은 결(가는 글자, 손가락 마디)이 뭉개질 수 있습니다. ② 절에서 숫자를 적게 쓸수록 흐려진 것과 같은 이유입니다.": L(
        "Why reduce? The picture-making step (noise removal in Generation 2) repeats dozens of times. Computing 16,000 numbers is far lighter than computing 780,000 numbers dozens of times. In exchange, very fine texture (thin letters, finger joints) can get smeared while reducing and restoring — the same reason pictures got blurrier with fewer numbers in section ②.",
        "なぜ縮めるのでしょう？絵を作る段階（生成編 2 のノイズ除去）は何十回も繰り返されます。78万個の数字を何十回も計算するより、1万6千個を計算するほうがずっと軽いのです。その代わり、縮めて戻す過程でとても細かい質感（細い文字、指の関節）がつぶれることがあります。② 節で数字を少なく使うほどぼやけたのと同じ理由です。",
        "为什么要缩小？生成图画的步骤（生成篇 2 的去噪）要重复几十次。计算1万6千个数字比把78万个数字计算几十次轻得多。代价是在缩小再还原的过程中，非常细小的纹理（细字、手指关节）可能会糊掉。这与 ② 节中数字用得越少越模糊是同一个原因。",
        "Зачем сжимать? Шаг создания картинки (снятие шума из генерации 2) повторяется десятки раз. Считать 16 тысяч чисел намного легче, чем 780 тысяч чисел десятки раз. Зато при сжатии и восстановлении очень мелкая фактура (тонкие буквы, суставы пальцев) может смазаться — по той же причине, по которой в разделе ② картинка размывалась при меньшем числе чисел.",
        "Nega qisqartiramiz? Rasm yaratish bosqichi (Generatsiya 2 dagi shovqinni olib tashlash) oʻnlab marta takrorlanadi. 780 ming raqamni oʻnlab marta hisoblagandan koʻra 16 ming raqamni hisoblash ancha yengil. Buning evaziga qisqartirib tiklash jarayonida juda mayda tafsilotlar (ingichka harflar, barmoq boʻgʻimlari) xiralashishi mumkin — ② boʻlimda raqamlar kamaygan sari rasm xiralashgani bilan bir xil sabab.",
        "Vì sao phải thu gọn? Bước tạo tranh (khử nhiễu ở Sinh 2) lặp lại hàng chục lần. Tính 16 nghìn số nhẹ hơn nhiều so với tính 780 nghìn số hàng chục lần. Đổi lại, khi thu gọn rồi khôi phục, những chi tiết rất nhỏ (chữ mảnh, đốt ngón tay) có thể bị nhòe — cùng lý do tranh mờ đi khi dùng ít số hơn ở mục ②."),
    # 06_limit p3 — 한글을 그리는 실험(따옴표 속 한글 낱말은 그대로 둔다)
    "간판에 '연구실'을 써 달라고 했는데 무늬가 나오면 어떡하죠?": L(
        "What if you ask for '연구실' (lab) on a sign and get squiggles instead?", "看板に「연구실」（研究室）と書いてと頼んだのに模様が出たらどうしましょう？",
        "让它在招牌上写“연구실”（研究室），结果出来的是花纹，怎么办？", "Что делать, если просили написать на вывеске «연구실» (лаборатория), а вышел узор?",
        "Peshtaxtaga «연구실» (laboratoriya) deb yozishni soʻradingiz, lekin naqsh chiqsa-chi?", "Nhờ viết '연구실' (phòng thí nghiệm) lên biển hiệu mà lại ra hoa văn thì sao?"),
    "간판에 '연구실'을 써 달라고 했는데 꼬불꼬불한 무늬가 나온 출력물을 하루가 들고 있다": L(
        "Haru holds a printout where '연구실' (lab) was requested on a sign but squiggly patterns came out", "看板に「연구실」と書いてと頼んだのにくねくねした模様が出た出力をハルが持っている",
        "夏拿着一张打印稿：要求在招牌上写“연구실”，出来的却是弯弯曲曲的花纹", "Хару держит распечатку: на вывеске просили «연구실» (лаборатория), а вышли извилистые узоры",
        "Haru qoʻlida chop etilgan rasm: peshtaxtaga «연구실» deb yozish soʻralgan, ammo egri-bugri naqsh chiqqan", "Haru cầm bản in: nhờ viết '연구실' lên biển hiệu nhưng lại ra hoa văn ngoằn ngoèo"),
    "1단계 · 낱말 '연구실'": L("Step 1 · the word '연구실'", "1段階 · 単語「연구실」", "第1步 · 单词“연구실”", "Шаг 1 · слово «연구실»", "1-bosqich · «연구실» soʻzi", "Bước 1 · từ '연구실'"),
    "한글 '연구실'·'주판봇', 영어 'LAB'·'ABACUS'를 같은 요청으로 5장씩 만들어 세었더니, 이번 조건에서는 20장 모두 정확했습니다.": L(
        "We made 5 pictures each of Korean '연구실' · '주판봇' and English 'LAB' · 'ABACUS' with the same request and counted: under these conditions all 20 were correct.",
        "ハングルの「연구실」・「주판봇」、英語の「LAB」・「ABACUS」を同じ依頼で5枚ずつ作って数えたところ、今回の条件では20枚すべて正確でした。",
        "用同样的请求把韩文“연구실”“주판봇”和英文“LAB”“ABACUS”各做5张来数，在这次的条件下20张全部正确。",
        "Мы сделали по 5 картинок с корейскими «연구실» · «주판봇» и английскими «LAB» · «ABACUS» одним и тем же запросом и посчитали: в этих условиях все 20 оказались верными.",
        "Koreyscha «연구실» · «주판봇» va inglizcha «LAB» · «ABACUS» soʻzlarini bir xil soʻrov bilan 5 tadan chizdirib sanadik: bu sharoitda 20 tasining hammasi toʻgʻri chiqdi.",
        "Dùng cùng một yêu cầu tạo mỗi loại 5 tấm cho chữ Hàn '연구실' · '주판봇' và chữ Anh 'LAB' · 'ABACUS' rồi đếm: với điều kiện lần này, cả 20 tấm đều đúng."),
})
for i in range(1, 6):
    SENT[f"간판 — 한글 '연구실' · {i}번째"] = L(f"Sign — Korean '연구실' · no. {i}", f"看板 — ハングル「연구실」· {i}枚目", f"招牌 — 韩文“연구실”· 第{i}张",
                                            f"Вывеска — корейское «연구실» · № {i}", f"Peshtaxta — koreyscha «연구실» · {i}-rasm", f"Biển hiệu — chữ Hàn '연구실' · tấm {i}")
    SENT[f"책 표지 — 한글 '주판봇' · {i}번째"] = L(f"Book cover — Korean '주판봇' · no. {i}", f"本の表紙 — ハングル「주판봇」· {i}枚目", f"书封 — 韩文“주판봇”· 第{i}张",
                                             f"Обложка книги — корейское «주판봇» · № {i}", f"Kitob muqovasi — koreyscha «주판봇» · {i}-rasm", f"Bìa sách — chữ Hàn '주판봇' · tấm {i}")

# 언어마다 반쯤 번역된 채 남은 조각(그 언어에만 있음) → 고친 문장
MIXED = {
    "ru": {
        "큰 그림 도구는 규칙만으로 그리지 않습니다. 그래도 그림을 그리기 ": "Большие инструменты рисования не рисуют одними правилами. И всё же ",
        "앞뒤에는": "до и после рисования",
        " 규칙과 문장 틀이 지금도 쓰입니다. 세 군데를 보겠습니다.": " правила и шаблоны предложений используются до сих пор. Посмотрим на три места.",
        "1부 Художник, поднимающий оценку": "Часть 1 Художник, повышающий баллы",
        "2부 Предпочтения и взлом": "Часть 2 Предпочтения и взлом",
        "2부 Дозор ②.": "Это наблюдение из части 2 ②.",
        "Генерации 1 часть 2부 ④": "Генерация 1, часть 2 ④",
    },
    "zh": {"1부 ① 请看摘要数字。": "请看第1部 ① 的摘要数字。", "1부 请回想①的平均脸。": "请回想第1部 ① 的平均脸。"},
    "en": {"1부 ①·④ feedback and spread.": "This is the feedback and spread from Part 1 ①·④.", "2부 ② remedies.": "These are the remedies from Part 2 ②."},
    "uz": {"1부 ①·④ ning qayta ta’siri va tarqalishi.": "Bu 1-qism ①·④ dagi qayta taʼsir va tarqalish.", "2부 ② dagi tuzatish.": "Bu 2-qism ② dagi tuzatish usullari."},
    "vi": {"1부 ①·④ phản hồi và lan tỏa.": "Đây là phản hồi và độ lan tỏa ở Phần 1 ①·④.", "Phương pháp của 2부 ②.": "Đây là các phương pháp ở Phần 2 ②."},
}
# 한국어 '2부'만 끼어 있는 긴 문장 — 그 자리만 바꾼다
INLINE = {
    "ru": [("в 1부 ④", "в части 1 ④"), ("в 2부 ①", "в части 2 ①"), ("(2부 ③)", "(часть 2 ③)"), ("1.2 = 1부", "1.2 = часть 1")],
    "en": [("Generator 1 2부 ④", "Gen 1 Part 2 ④")],
    "uz": [("generatsiya 1 2부 ④", "Generatsiya 1, 2-qism ④"), ("1.2 = 1부", "1.2 = 1-qism")],
    "vi": [("④ của Sinh 1 2부", "Sinh 1 Phần 2 ④"), ("1.2 = 1부", "1.2 = Phần 1")],
}


def build_table():
    t = {l: {} for l in LANGS}
    for src in (short_labels(), title_labels(), nav_labels(), SENT):
        for ko, tr in src.items():
            for l in LANGS:
                t[l][ko] = tr[l]
    for l, d in MIXED.items():
        t[l].update(d)
    return t


SKIP = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>)", re.S | re.I)
TEXT = re.compile(r">([^<>]+)<")
ATTR = re.compile(r'\b(alt|title|aria-label|placeholder)="([^"]+)"')
HANGUL = re.compile("[가-힣]")
QUOTED = re.compile(r"'[^']*'|«[^»]*»|「[^」]*」|“[^”]*”|‘[^’]*’")   # 따옴표 속 한글은 일부러 둔 예시 낱말


def need(s):
    return bool(HANGUL.search(QUOTED.sub("", s)))


def norm(s):
    return html.unescape(html.unescape(s))


def fix_chunk(chunk, table, inline, miss):
    def tx(m):
        raw = m.group(1); key = norm(raw)
        if not need(key):
            return m.group(0)
        if key in table:
            return ">" + html.escape(table[key], quote=False) + "<"
        new = key
        for a, b in inline:
            new = new.replace(a, b)
        if new != key:
            return ">" + html.escape(new, quote=False) + "<"
        miss.add(key); return m.group(0)

    def at(m):
        key = norm(m.group(2))
        if not need(key):
            return m.group(0)
        if key in table:
            return f'{m.group(1)}="{html.escape(table[key], quote=True)}"'
        miss.add("@" + key); return m.group(0)
    return ATTR.sub(at, TEXT.sub(tx, chunk))


def main():
    check = "--check" in sys.argv
    table = build_table(); changed = 0; miss = {}
    for p in sorted(glob.glob(os.path.join(REPO, "**", "*.html"), recursive=True)):
        rel = os.path.relpath(p, REPO)
        m = re.search(r"\.(en|ja|zh|ru|uz|vi)\.html$", rel)
        if not m or rel.startswith((".git", "kg", "docs", "i18n")):
            continue
        lang = m.group(1); t = open(p, encoding="utf-8").read(); ms = set()
        parts = SKIP.split(t)
        out = "".join(x if SKIP.fullmatch(x or "") else fix_chunk(x, table[lang], INLINE.get(lang, []), ms) for x in parts)
        for s in ms:
            miss.setdefault(s, set()).add(lang)
        if out != t and not check:
            open(p, "w", encoding="utf-8").write(out); changed += 1
    print("고친 파일:", changed)
    if miss:
        print("번역이 없는 한국어 조각:", len(miss))
        for s, ls in sorted(miss.items()):
            print(" ", sorted(ls), repr(s[:100]))


if __name__ == "__main__":
    main()
