# -*- coding: utf-8 -*-
"""생성 특별편 3 · 캐릭터별 게임 에셋 명세서(한국어·영어) 만들기 (2026-12-04)
붙임 명세서(게임 에셋 명세서 예시)의 짜임 12절과 결과물 순서(01~10 그림 + 문서 2)를 그대로 따른다.
그 명세서의 원작 캐릭터 디자인은 쓰지 않는다. 숫자(삼각형 수·거리·텍셀 밀도)는 예시 명세의 값이다.
python3 build/make_asset_specs.py  →  docs/game_asset_spec/<Name>/"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "game_asset_spec")
DATE = "2026-12-04"

C = {
 "Haru": dict(ko="하루", asset="CH_Haru_LabAssistant", title_ko="연구실 조수 · 플레이어 1", title_en="Lab Assistant · Player 1", role_ko="플레이어", role_en="Playable hero",
   look_ko=["20대 성인 연구실 조수", "분홍 긴 생머리에 남색 줄", "정수리 번 2개", "앞머리 가운데 굵은 남색 줄 1개", "짧은 바보털", "큰 파란 눈"],
   look_en=["Adult lab assistant in her twenties", "Long straight pink hair with navy streaks", "Two round hair buns on top", "One thick navy streak down the center of the bangs", "Small ahoge", "Big blue eyes"],
   wear_ko=["흰 끈이 달린 라벤더 후드티와 흰 티셔츠", "무릎 길이의 열린 흰 실험복", "청바지", "흰색·라벤더 운동화", "빛나는 분홍·남색 반짝이 별 표식"],
   wear_en=["Lavender hoodie with white drawstrings over a white t-shirt", "Open white knee-length lab coat", "Blue jeans", "White-and-lavender sneakers", "Glowing pink-and-navy sparkle star emblem"],
   pal=[("벚꽃 분홍", "Blossom Pink", "#E8A0B8", "머리카락, 기술 이펙트"), ("남색", "Navy", "#2B3A8F", "머리 줄, 이펙트 테두리"), ("라벤더", "Lavender", "#C9B6E4", "후드티"), ("실험복 흰색", "Lab White", "#F7F7F7", "실험복, 티셔츠")],
   extra=[("파란 눈", "Eye Blue", "#4A7BD0", "눈동자"), ("데님", "Denim", "#3F5A8A", "청바지"), ("발광 분홍", "Emissive Pink", "#FF6FB0", "별 표식·기술 발광")],
   parts=[("A01", "메인 의상", "Main Outfit", "라벤더 후드티 + 흰 티셔츠 + 청바지", "Lavender hoodie, white t-shirt and jeans", "없음(고정)", "None (Static)"),
          ("A02", "겉옷", "Outer Layer", "열린 흰 실험복, 천 시뮬레이션 준비", "Open white lab coat, cloth-sim ready", "**천 시뮬레이션**", "**Cloth Simulation**"),
          ("A03", "소매", "Sleeves", "실험복 소매, 별도 메시", "Lab coat sleeves, separate mesh layer", "없음(블렌드셰이프)", "None (Static with blendshapes)"),
          ("A04", "신발", "Shoes", "흰색·라벤더 운동화", "White-and-lavender sneakers", "없음(고정)", "None (Static)"),
          ("A05", "장신구", "Accessory", "분홍·남색 반짝이 별 표식(발광 맵)", "Pink-and-navy sparkle star emblem (emissive map)", "**발광**", "**Emissive Glow**")],
   skill=("쌍둥이 번 회오리", "Twin-Bun Whirlwind", "분홍·남색 회오리와 반짝이", "pink-and-navy spinning whirlwind with sparkles"), elem=("반짝이", "Sparkle"),
   uv=[("머리카락", "Hair", "위쪽", "Top area", 20), ("얼굴·몸", "Body", "위 가운데", "Upper center", 25), ("후드티", "Hoodie", "가운데(가장 큼)", "Center (largest)", 25),
       ("소매", "Sleeves", "가운데 왼쪽", "Center left", 22), ("실험복", "Lab Coat", "오른쪽", "Right area", 18), ("운동화", "Sneakers", "아래쪽", "Bottom area", 20), ("장신구", "Accessories", "아래 왼쪽", "Lower left", 25)]),
 "Sia": dict(ko="시아", asset="CH_Sia_Intern", title_ko="연구실 인턴 · 플레이어 2", title_en="Lab Intern · Player 2", role_ko="플레이어", role_en="Playable hero",
   look_ko=["20대 성인 연구실 인턴", "검은 긴 생머리", "머리 장식 없음", "회색 눈", "작은 은색 귀걸이"],
   look_en=["Adult lab intern in her twenties", "Long straight jet-black hair", "No hair accessories", "Gray eyes", "Small silver stud earrings"],
   wear_ko=["발목 길이 숯검정 긴소매 메이드 드레스", "옷깃의 큰 회색 리본", "흰 프릴 긴 앞치마", "흰 소맷부리", "검은 낮은 굽 끈 구두", "빛나는 은색 먹물 방울 표식"],
   wear_en=["Charcoal-black long-sleeved ankle-length maid dress", "Large gray bow at the collar", "Long white frilled apron", "White cuffs", "Black low-heeled strap shoes", "Glowing silver ink-drop emblem"],
   pal=[("먹색", "Ink Black", "#1A1A1F", "머리카락, 드레스"), ("숯색", "Charcoal", "#3D3D52", "드레스 음영"), ("앞치마 흰색", "Apron White", "#F5F5F5", "앞치마, 소맷부리"), ("은색", "Silver", "#C0C6D0", "귀걸이, 이펙트")],
   extra=[("회색 눈", "Eye Gray", "#7A8090", "눈동자"), ("리본 회색", "Bow Gray", "#9A9AA8", "옷깃 리본"), ("발광 은청", "Emissive Silver-Blue", "#CFE3FF", "먹물 표식·기술 발광")],
   parts=[("A01", "메인 의상", "Main Outfit", "발목 길이 메이드 드레스 + 옷깃 리본", "Ankle-length maid dress with collar bow", "없음(고정)", "None (Static)"),
          ("A02", "겉옷", "Outer Layer", "흰 프릴 긴 앞치마, 천 시뮬레이션 준비", "Long white frilled apron, cloth-sim ready", "**천 시뮬레이션**", "**Cloth Simulation**"),
          ("A03", "소매", "Sleeves", "검은 소매와 흰 소맷부리, 별도 메시", "Black sleeves with white cuffs, separate mesh", "없음(블렌드셰이프)", "None (Static with blendshapes)"),
          ("A04", "신발", "Shoes", "검은 낮은 굽 끈 구두", "Black low-heeled strap shoes", "없음(고정)", "None (Static)"),
          ("A05", "장신구", "Accessory", "은색 먹물 방울 표식(발광 맵)", "Silver ink-drop emblem (emissive map)", "**발광**", "**Emissive Glow**")],
   skill=("먹선 일격", "Ink-Line Strike", "은빛이 튀는 커다란 먹물 물결", "one huge sweeping wave of black ink with silver splashes"), elem=("먹물", "Ink"),
   uv=[("머리카락", "Hair", "위쪽", "Top area", 20), ("얼굴·몸", "Body", "위 가운데", "Upper center", 25), ("드레스", "Dress", "가운데(가장 큼)", "Center (largest)", 25),
       ("소매", "Sleeves", "가운데 왼쪽", "Center left", 22), ("앞치마", "Apron", "오른쪽", "Right area", 18), ("구두", "Shoes", "아래쪽", "Bottom area", 20), ("장신구", "Accessories", "아래 왼쪽", "Lower left", 25)]),
 "Moa": dict(ko="모아", asset="CH_Moa_Intern", title_ko="연구실 인턴 · 플레이어 3", title_en="Lab Intern · Player 3", role_ko="플레이어", role_en="Playable hero",
   look_ko=["20대 성인 연구실 인턴", "애쉬 베이지 긴 웨이브 머리", "흰 프릴 머리띠 1개", "**왼쪽** 귀 위 흰 리본 1개", "호박색 눈"],
   look_en=["Adult lab intern in her twenties", "Long ash-beige wavy hair", "One white frilled headband", "One white ribbon over her **left** ear", "Amber eyes"],
   wear_ko=["흰 블라우스와 빨강·남색 체크 나비넥타이", "카멜 니트 카디건", "흰 프릴 앞치마", "긴 남색 치마", "갈색 로퍼", "금빛으로 빛나는 머리띠와 리본"],
   wear_en=["White blouse with a red and navy plaid bow tie", "Camel knit cardigan", "White frilled apron", "Long navy skirt", "Brown loafers", "Headband and ribbon that glow soft gold"],
   pal=[("애쉬 베이지", "Ash Beige", "#CDB59A", "머리카락"), ("카멜", "Camel", "#B8864B", "카디건"), ("남색", "Navy", "#2A3550", "치마, 체크"), ("프릴 흰색", "Frill White", "#F8F6F0", "블라우스, 앞치마, 리본")],
   extra=[("호박색 눈", "Eye Amber", "#C98A2E", "눈동자"), ("체크 빨강", "Plaid Red", "#A33A3A", "나비넥타이"), ("발광 금색", "Emissive Gold", "#FFD66B", "리본·기술 발광")],
   parts=[("A01", "메인 의상", "Main Outfit", "흰 블라우스 + 체크 나비넥타이 + 긴 남색 치마", "White blouse, plaid bow tie and long navy skirt", "없음(고정)", "None (Static)"),
          ("A02", "겉옷", "Outer Layer", "흰 프릴 앞치마, 천 시뮬레이션 준비", "White frilled apron, cloth-sim ready", "**천 시뮬레이션**", "**Cloth Simulation**"),
          ("A03", "소매", "Sleeves", "카멜 니트 카디건 소매, 별도 메시", "Camel knit cardigan sleeves, separate mesh", "없음(블렌드셰이프)", "None (Static with blendshapes)"),
          ("A04", "신발", "Shoes", "갈색 로퍼", "Brown loafers", "없음(고정)", "None (Static)"),
          ("A05", "장신구", "Accessory", "흰 프릴 머리띠와 왼쪽 리본(발광 맵)", "White frilled headband and left-side ribbon (emissive map)", "**발광**", "**Emissive Glow**")],
   skill=("리본 폭풍", "Ribbon Storm", "따뜻한 금빛 속 흰 리본·레이스 폭풍", "a storm of white ribbons and lace frills with warm golden light"), elem=("리본", "Ribbon"),
   uv=[("머리카락", "Hair", "위쪽", "Top area", 20), ("얼굴·몸", "Body", "위 가운데", "Upper center", 25), ("블라우스·치마", "Blouse & Skirt", "가운데(가장 큼)", "Center (largest)", 25),
       ("카디건 소매", "Cardigan Sleeves", "가운데 왼쪽", "Center left", 22), ("앞치마", "Apron", "오른쪽", "Right area", 18), ("로퍼", "Loafers", "아래쪽", "Bottom area", 20), ("머리띠·리본", "Headband & Ribbon", "아래 왼쪽", "Lower left", 25)]),
 "FruitFly": dict(ko="초파리", asset="CH_FruitFly_Villain", title_ko="초파리 연구원 · 빌런 1", title_en="Fruit Fly Researcher · Villain 1", role_ko="빌런", role_en="Villain",
   look_ko=["아주 작은 만화풍 초파리", "큰 빨간 겹눈", "노랑·흰 줄무늬가 있는 짙은 남색 복고풍 헬멧", "알록달록 늘어진 케이블", "반투명 날개"],
   look_en=["Tiny cartoon fruit fly", "Large red compound eyes", "Retro dark blue helmet with a yellow-white stripe", "Colorful dangling cables", "Translucent wings"],
   wear_ko=["작은 흰 실험복", "반투명 날개 두 장", "알록달록 케이블", "짙은 남색 헬멧", "빛나는 빨간 겹눈 바이저"],
   wear_en=["Tiny white lab coat", "Two translucent wings", "Colorful cables", "Dark blue helmet", "Glowing red compound-eye visor"],
   pal=[("헬멧 남색", "Helmet Navy", "#24345F", "헬멧"), ("겹눈 빨강", "Eye Red", "#D8322E", "겹눈"), ("실험복 흰색", "Coat White", "#F2F2F2", "실험복"), ("케이블 청록", "Cable Teal", "#19C7B5", "케이블, 이펙트")],
   extra=[("헬멧 줄 노랑", "Stripe Yellow", "#F3D58A", "헬멧 줄"), ("날개 반투명", "Wing Clear", "#DDE8F0", "날개(알파)"), ("발광 빨강", "Emissive Red", "#FF3B3B", "겹눈 스캐너 발광")],
   parts=[("A01", "메인 의상", "Main Outfit", "작은 흰 실험복", "Tiny white lab coat", "없음(고정)", "None (Static)"),
          ("A02", "날개", "Wings", "반투명 날개 두 장, 물리 시뮬레이션 준비", "Two translucent wings, physics-sim ready", "**물리 시뮬레이션**", "**Physics Simulation**"),
          ("A03", "케이블", "Cables", "알록달록 케이블, 별도 메시", "Colorful cables, separate mesh", "**본 체인 흔들림**", "**Bone-chain Sway**"),
          ("A04", "헬멧", "Helmet", "노랑·흰 줄무늬 짙은 남색 헬멧", "Dark blue helmet with yellow-white stripe", "없음(고정)", "None (Static)"),
          ("A05", "장신구", "Accessory", "빨간 겹눈 바이저(발광 맵)", "Red compound-eye visor (emissive map)", "**발광**", "**Emissive Glow**")],
   skill=("겹눈 스캐너 · 케이블 폭주", "Compound-Eye Scanner · Cable Rampage", "겹눈의 빨간 스캔 격자와 초록 불꽃 케이블", "a red scanning grid from its compound eyes and whipping colorful cables with green sparks"), elem=("스캔", "Scan"),
   uv=[("헬멧", "Helmet", "위쪽", "Top area", 20), ("몸통", "Body", "위 가운데", "Upper center", 25), ("실험복", "Lab Coat", "가운데(가장 큼)", "Center (largest)", 25),
       ("케이블", "Cables", "가운데 왼쪽", "Center left", 22), ("날개", "Wings", "오른쪽", "Right area", 18), ("다리", "Legs", "아래쪽", "Bottom area", 20), ("겹눈 바이저", "Eye Visor", "아래 왼쪽", "Lower left", 25)]),
}
FILES = [("01", "TPose_Front", "T포즈_정면", "T-Pose front view, wireframe overlay", "T포즈 정면, 와이어프레임 겹침"),
         ("02", "TPose_Back", "T포즈_후면", "T-Pose back view, wireframe overlay", "T포즈 후면, 와이어프레임 겹침"),
         ("03", "TPose_Side", "T포즈_측면", "T-Pose side view, wireframe overlay", "T포즈 측면, 와이어프레임 겹침"),
         ("04", "Modular_Outfit_Assets", "모듈러_의상_에셋", "5-part modular outfit breakdown", "의상 부품 5개 분리"),
         ("05", "PBR_Texture_Maps", "PBR_텍스처_맵", "PBR 5-channel texture map samples", "PBR 5채널 텍스처 맵 견본"),
         ("06", "Animation_Keyframe_Preview", "애니메이션_키프레임", "6 animation state keyframes", "애니메이션 상태 6컷"),
         ("07", "VFX_Assets", "VFX_에셋", "Particle effects & UI icon set", "입자 이펙트와 UI 아이콘"),
         ("08", "LOD_Comparison", "LOD_비교", "High/Med/Low LOD comparison", "고·중·저 LOD 비교"),
         ("09", "UV_Layout", "UV_레이아웃", "UV island layout overview", "UV 조각 배치"),
         ("10", "Final_Presentation_Sheet", "최종_프레젠테이션_시트", "Final integrated presentation sheet", "최종 통합 프레젠테이션 시트")]
ANIM = [("ANIM_01", "Idle", "대기", "Loop", "숨 쉬는 대기 자세, 이펙트 색 반짝이 몇 개", "Relaxed breathing pose, a few sparkles in the effect colors"),
        ("ANIM_02", "Walk", "걷기", "Loop", "부드러운 걷기 주기", "Smooth walking cycle"),
        ("ANIM_03", "Run", "달리기", "Loop", "역동적인 달리기, 머리카락과 옷자락이 흐름", "Dynamic running cycle, hair and clothes flow"),
        ("ANIM_04", "Combat_Cast", "기술 시전", "One-shot", "손에 기술 에너지를 모음", "Gathering skill energy in the hands"),
        ("ANIM_05", "Interaction_Read", "상호작용·읽기", "Loop", "앉아서 스케치북을 읽음, 궁금한 표정", "Sitting and reading a sketchbook, curious face"),
        ("ANIM_06", "Emote_Smile", "표정·웃음", "One-shot", "웃는 표정(상반신 클로즈업)", "Smiling expression (bust close-up)"),
        ("ANIM_07", "Emote_Focus", "표정·집중", "Loop", "집중한 표정, 눈이 은은히 빛남", "Focused expression with softly glowing eyes")]
LOD = [("LOD0 (High)", "~50,000", "0-5m", "전체 디테일, 가까이", "Full detail, close-up"), ("LOD1 (Medium)", "~20,000", "5-15m", "작은 디테일 병합", "Merged details"),
       ("LOD2 (Low)", "~5,000", "15-30m", "단순한 실루엣", "Simplified silhouette"), ("Mobile LOD", "~5,000", "All distances", "모바일 최적화", "Mobile optimized")]
PBR = [("Albedo / Diffuse", "알베도 / 확산", "Albedo", "Base color information", "기본 색 정보"), ("Normal", "노멀", "Normal", "Surface bump details", "표면 요철"),
       ("Roughness", "거칠기", "Roughness", "Surface smoothness", "표면 매끄러움"), ("Metallic", "금속", "Metallic", "Metal/non-metal mask", "금속·비금속 가림"),
       ("Emissive", "발광", "Emissive", "Self-illuminating areas", "스스로 빛나는 부분"), ("Ambient Occlusion", "앰비언트 오클루전", "AO", "Ambient shadowing", "주변 그늘")]


def doc(nm, c, ko):
    L = []
    t = (lambda k, e: k) if ko else (lambda k, e: e)
    tb = (lambda k, e: f"{k} ({e})") if ko else (lambda k, e: e)
    if ko:
        L += [f"# {c['ko']}, {c['title_ko']} - 게임 캐릭터 에셋 스펙 문서", f"# {nm}, {c['title_en']} - Game Character Asset Specification", ""]
    else:
        L += [f"# {nm}, {c['title_en']} - Game Character Asset Specification", ""]
    L += [f"**{tb('에셋 이름', 'Asset Name')}:** {c['asset']}  ", f"**{tb('버전', 'Version')}:** v1.0  ", f"**{tb('날짜', 'Date')}:** {DATE}  ",
          f"**{tb('엔진 호환성', 'Engine Compatibility')}:** Unity 2022+, Unreal Engine 5+  ", f"**{tb('텍스처 해상도', 'Texture Resolution')}:** 4K (4096x4096)  ",
          f"**{tb('쉐이더', 'Shader')}:** Cel-Shaded / Toon Shader with PBR blend", "", "---", ""]
    toc = [("캐릭터 개요", "Character Overview"), ("색상 팔레트", "Color Palette"), ("기술 사양", "Technical Specifications"), ("모델링 뷰", "Model Views"),
           ("모듈러 의상 에셋", "Modular Outfit Assets"), ("PBR 텍스처 맵", "PBR Texture Maps"), ("애니메이션 세트", "Animation Set"), ("VFX 에셋", "VFX Assets"),
           ("LOD 사양", "LOD Specifications"), ("UV 레이아웃", "UV Layout"), ("파일 네이밍 컨벤션", "File Naming Convention"), ("결과물 목록", "Deliverables List")]
    L += [f"## {tb('목차', 'Table of Contents')}"] + [f"{i}. {tb(k, e)}" for i, (k, e) in enumerate(toc, 1)] + ["", "---", ""]
    H = lambda i: L.extend([f"## {i}. {tb(*toc[i - 1])}", ""])
    H(1)
    L += [f"**{tb('이름', 'Name')}:** {c['ko'] + ' (' + nm + ')' if ko else nm}  ", f"**{tb('역할', 'Role')}:** {c['title_ko'] if ko else c['title_en']}  ",
          f"**{tb('외형', 'Appearance')}:**"] + [f"- {x}" for x in (c["look_ko"] if ko else c["look_en"])] + ["", f"**{tb('의상', 'Outfit')}:**"] + [f"- {x}" for x in (c["wear_ko"] if ko else c["wear_en"])]
    L += ["", "---", ""]
    H(2)
    L += [f"| {t('이름', 'Name')} | {t('역할', 'Role')} | Hex | {t('쓰는 곳', 'Usage')} |", "|---|---|---|---|"]
    for (k, e, h, u), r in zip(c["pal"], ("Primary", "Secondary", "Accent", "Detail")):
        L.append(f"| **{k} ({e})** | {r} | {h} | {u} |" if ko else f"| **{e}** | {r} | {h} | {u} |")
    L += ["", f"**{tb('추가 색상', 'Additional Colors')}:**"] + [f"- **{k if ko else e}:** {h} - {u}" for k, e, h, u in c["extra"]] + ["", "---", ""]
    H(3)
    L += [f"| {t('항목', 'Item')} | {t('사양', 'Specification')} |", "|---|---|",
          "| Polygon Count (HIGH_POLY) | ~50,000 tris |", "| Polygon Count (MEDIUM_POLY) | ~20,000 tris |", "| Polygon Count (LOW_POLY) | ~5,000 tris |",
          "| Texture Resolution | 4096x4096 (4K) |", "| Texture Format | PNG (lossless), TGA (with alpha) |",
          f"| Rigging Pose | T-Pose (rigging-ready) |", f"| Skeleton | {'Humanoid (Unity), UE5 Mannequin compatible' if nm != 'FruitFly' else 'Generic (insect rig: 4 limbs + 2 wings + cable chains)'} |",
          "| UV Channels | UV0 = Main texture, UV1 = Lightmap |", "| Model Format | FBX (2018), OBJ (reference) |", "| Shader | Cel-Shaded Toon + PBR hybrid |",
          "| LOD Group | LOD0 / LOD1 / LOD2 + Mobile |", "", "---", ""]
    H(4)
    L += [f"| {t('뷰', 'View Type')} | {t('파일 이름', 'Filename')} | {t('설명', 'Description')} |", "|---|---|---|"]
    for (n, f, fk, de, dk), v in zip(FILES[:3], (("정면", "Front"), ("후면", "Back"), ("측면(왼쪽)", "Side (Left)"))):
        L.append(f"| {t(*v)} | `{n}_{nm}_{f}.png` | {dk if ko else de} |")
    L += ["", "---", ""]
    H(5)
    L += [f"| {t('부품 ID', 'Part ID')} | {t('에셋 이름', 'Asset Name')} | {t('설명', 'Description')} | {t('물리', 'Physics')} |", "|---|---|---|---|"]
    for pid, k, e, dk, de, pk, pe in c["parts"]:
        L.append(f"| {pid} | {k + ' (' + e + ')' if ko else e} | {dk if ko else de} | {pk if ko else pe} |")
    L += ["", "---", ""]
    H(6)
    L += [f"| {t('맵 종류', 'Map Type')} | {t('한국어 이름', 'Korean Label')} | {t('파일 이름', 'Filename')} | {t('설명', 'Description')} |", "|---|---|---|---|"]
    for e, k, f, de, dk in PBR:
        L.append(f"| {e} | {k} | T_{nm}_{f}.png | {dk if ko else de} |")
    L += ["", f"**{tb('텍스처 채널 패킹', 'Channel Packing')}:**", "- **MRA Map:** R = Metallic, G = Roughness, B = AO", f"- **Combined File:** T_{nm}_MRA.png", "", "---", ""]
    H(7)
    L += [f"| {t('상태 ID', 'State ID')} | {t('상태 이름', 'State Name')} | {t('종류', 'Type')} | {t('설명', 'Description')} |", "|---|---|---|---|"]
    for sid, e, k, ty, dk, de in ANIM:
        L.append(f"| {sid} | {k + ' (' + e + ')' if ko else e} | {ty} | {dk if ko else de} |")
    L += ["", "---", ""]
    H(8)
    sk_k, sk_e, fx_k, fx_e = c["skill"]; el_k, el_e = c["elem"]
    L += [f"| {t('에셋 ID', 'Asset ID')} | {t('에셋 이름', 'Asset Name')} | {t('종류', 'Type')} | {t('설명', 'Description')} |", "|---|---|---|---|",
          f"| VFX_01 | {el_e} Orb | Particle System | {t('이펙트 색으로 빛나는 에너지 구슬', 'Glowing energy particle orb in the effect colors')} |",
          f"| VFX_02 | Skill_{sk_e.replace(' ', '').replace('·', '_')} | Particle System | {(sk_k + ' — ' + fx_k) if ko else (sk_e + ' — ' + fx_e)} |",
          f"| VFX_03 | Ultimate Burst | Particle System | {t('큰 마법진과 떠다니는 입자', 'Large glowing magic circle with floating particles')} |",
          f"| UI_01 | {el_e} Symbol | UI Icon | {t('평면 속성 아이콘', 'Flat element icon')} |",
          f"| UI_02 | Skill Icon Set | UI Icon | {t('기술·궁극기·패시브 아이콘(평면)', 'Skill/Burst/Passive icons (flat design)')} |", "", "---", ""]
    H(9)
    L += [f"| {t('LOD 단계', 'LOD Level')} | {t('삼각형 수', 'Polygon Count')} | {t('거리', 'Distance')} | {t('비고', 'Notes')} |", "|---|---|---|---|"]
    for lv, pc, ds, nk, ne in LOD:
        L.append(f"| **{lv}** | {pc} tris | {ds} | {nk if ko else ne} |")
    L += ["", "---", ""]
    H(10)
    L += [f"| {t('UV 구역', 'UV Section')} | {t('한국어 이름', 'Korean Label')} | {t('UV 자리', 'UV Space')} | {t('텍셀 밀도', 'Texel Density')} |", "|---|---|---|---|"]
    for k, e, pk, pe, td in c["uv"]:
        L.append(f"| {e} | {k} UV | {pk if ko else pe} | {td} px/cm |")
    L += ["", "---", ""]
    H(11)
    L += ["```", "Character Models:", f"  CH_{nm}.fbx", f"  CH_{nm}_LOD0.fbx", f"  CH_{nm}_LOD1.fbx", f"  CH_{nm}_LOD2.fbx", "", "Texture Maps:"]
    L += [f"  T_{nm}_{f}.png" for _, _, f, _, _ in PBR] + [f"  T_{nm}_MRA.png (Packed)", "", "Animations:"]
    L += [f"  A_{nm}_{e}.fbx" for _, e, _, _, _, _ in ANIM] + ["", "VFX Assets:", f"  VFX_{nm}_{el_e}Orb.prefab", f"  VFX_{nm}_Skill.prefab", f"  VFX_{nm}_UltimateBurst.prefab", "",
                                                                   "UI Icons:", f"  UI_{el_e}_Symbol.png", f"  UI_{nm}_Skill_Icon_Set.png", "```", "", "---", ""]
    H(12)
    L += [f"| # | {t('한국어 파일 이름', 'Korean Filename')} | {t('영어 파일 이름', 'English Filename')} | {t('내용', 'Content')} |", "|---|---|---|---|"]
    for i, (n, f, fk, de, dk) in enumerate(FILES, 1):
        L.append(f"| {i} | {c['ko']}_{fk}.png | {n}_{nm}_{f}.png | {dk if ko else de} |")
    L += [f"| 11 | {c['ko']}_에셋_스펙_문서.md | {nm}_Asset_Spec_Document.md | **{t('한국어 명세서', 'Korean specification document')}** |",
          f"| 12 | {t('(이 파일)', '(This file)') if not ko else '-'} | {nm}_Asset_Spec_Document_EN.md | **{t('영어 명세서', 'English specification document')}** |", "", "---", ""]
    L += [f"## {tb('주의사항', 'Notes')}", ""]
    notes = [("모든 텍스처는 흐림 없이 **선명하게**", "All textures are **sharp with no blurring**"), ("**같은 조명** 조건에서 렌더", "Rendered under **consistent lighting** conditions"),
             ("UV 경계가 깨끗해 **텍스처 번짐 없음**", "**No texture bleeding** - clean UV boundaries"), ("**애니풍 스타일** 유지 — 실사풍 아님", "Maintains **stylized anime look** - not photorealistic"),
             ("**비율 정확** — 팔다리 왜곡 없음", "**Accurate proportions** with no distorted limbs"), ("**리깅용 T포즈** 제공", "**Rigging-ready T-pose** provided"),
             ("발광 맵은 기술 에너지가 찼을 때의 빛에 씀", "Emissive map is used for glow effects when skill energy is charged"),
             (f"{c['parts'][1][1]}({c['parts'][1][2]})는 천·물리 시뮬레이션용 **분리 메시**", f"{c['parts'][1][2]} is a **separated mesh** for cloth/physics simulation support"),
             ("그림 01~10은 GPT 이미지 API로 만든 **설명 그림**이며 실제 3D 모델 파일이 아님. 그림 안 글자는 넣지 않고 이름표 자리는 빈 띠로 둠",
              "Images 01-10 are **explanatory pictures** made with the GPT image API, not real 3D model files. They contain no text; label areas are left as empty bars"),
             ("삼각형 수·거리·텍셀 밀도는 **예시 명세의 값**", "Polygon counts, distances and texel densities are **example values**"),
             ("인물은 모두 성인(초파리는 사물 캐릭터). 짜임은 게임 에셋 명세서 예시를 참고했고, 그 예시의 원작 캐릭터 디자인은 쓰지 않음",
              "All human characters are adults (the Fruit Fly is an object character). The structure follows an example game-asset spec; the original character design in that example is not used")]
    L += [f"- {k if ko else e}" for k, e in notes]
    L += ["", "---", "", f"*{tb('문서 날짜', 'Document Date')}: {DATE}*  ", f"*{tb('글', 'Author')}: {'안상선 ((주)M-Robo 대표)' if ko else 'Ahn Sangsun (CEO, M-Robo Inc.)'}*  ",
          f"*{tb('엔진', 'Engine')}: Unity / Unreal Engine Compatible*", ""]
    return "\n".join(L)


if __name__ == "__main__":
    for nm, c in C.items():
        D = os.path.join(OUT, nm); os.makedirs(D, exist_ok=True)
        open(os.path.join(D, f"{c['ko']}_에셋_스펙_문서.md"), "w", encoding="utf-8").write(doc(nm, c, True))
        open(os.path.join(D, f"{nm}_Asset_Spec_Document_EN.md"), "w", encoding="utf-8").write(doc(nm, c, False))
    print("ok", sorted(os.listdir(OUT)))
