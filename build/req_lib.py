# -*- coding: utf-8 -*-
"""캐릭터 × 인공지능 · 공통 부품 — 그림 요청 꾸러미 라이브러리 v1.1 (2026-12-02, GPT 이미지 API 작업 목록 추가)
트랙 저장소의 build/requests_XX.py가 항목을 정하고 이 파일의 make()를 부른다.
- 요청문(txt)과 checklist.csv는 공개 저장소 docs/image_requests/XX/에 남는다(참고 그림 원본은 넣지 않고 'R번호'만).
- 참고 그림 원본이 든 zip은 docs/ 밖(.gitignore)에 만들어 회원님께만 전달한다.
- 참고 갤러리에 쓴 참고 그림은 비공개 저장소 character_refs/usage.csv에 편 이름과 함께 기록한다."""
import os, csv, json, zipfile, shutil

HOME = "/home/claude"
REFS_REPO = os.path.join(HOME, "character_refs")
BASE_DIR = os.path.join(HOME, "drawing_lab_07", "assets", "refs")          # 인물 기준 그림(연구실 그림)
BASE_DIR2 = os.path.join(HOME, "character_x_ai", "shared", "refs")        # 시리즈에서 새로 만든 기준 그림(새 일일 알바 등)
DATA_A = os.path.join(HOME, "character_x_ai", "data", "ahnboat_dataset", "img")

CH = {
 "haru": "Haru (adult lab assistant in her twenties, long straight pink hair with navy streaks and EXACTLY ONE thick navy streak down the CENTER of the bangs, EXACTLY TWO round hair buns on top, small ahoge, big blue eyes)",
 "sia": "Sia (adult intern in her twenties, long straight jet-black hair, NO hair accessories at all, gray eyes, small silver stud earrings)",
 "moa": "Moa (adult intern in her twenties, long ash-beige wavy hair, EXACTLY ONE white frilled headband and ONE white ribbon over her LEFT ear (viewer's right side), amber eyes)",
 "doctor": "the Professor (adult male scientist in his thirties, adult male build, dark charcoal spiky hair with a white streak at the front, very thick black eyebrows, teal rectangular glasses)",
 "fly": "the Fruit Fly researcher (tiny cartoon fruit fly, large red compound eyes, retro dark blue helmet with a yellow-white stripe, colorful dangling cables, tiny white lab coat, translucent wings)",
 "bot": "AbaBot (boxy beige retro CRT-monitor robot, dark green screen face with mint pixel eyes, short antenna topped with a red-brown abacus bead, gray segmented arms, small tank treads)",
 "teacher": "the Drawing Teacher (adult woman in her late thirties, short dark navy bob haircut, one yellow pencil tucked behind her right ear, gray work shirt with rolled-up sleeves, dark trousers, holding a croquis sketchbook, calm warm eyes; she has NO white hair, NO round glasses and a normal slim adult build)",
 "newbie": "the new one-day part-timer (adult woman in her twenties, shoulder-length light apricot hair with soft side-swept bangs, violet eyes, one small gold crescent hairpin on her RIGHT side, friendly calm face; clearly different from Haru, Sia and Moa)",
 "judges": "three small dark navy silhouette judges with white dot eyes (one with a pink side-ponytail bow, one with a beret and teal round glasses, one with a cat-ear hood and yellow pompoms)",
}
OUT = {"haru": "lavender hoodie with white drawstrings over a white t-shirt, open white knee-length lab coat",
       "sia": "charcoal-black long-sleeved ankle-length maid dress, large gray bow at the collar, long white frilled apron",
       "moa": "camel knit cardigan over a white blouse, red and navy plaid bow tie, white frilled apron, long navy skirt",
       "doctor": "white lab coat over a black vest, white shirt and black tie",
       "newbie": "mint-green work apron over a white shirt, beige trousers, a staff ID badge on a lanyard"}
BASE = {"haru": ["haru_anime_base.png", "haru_sheet.png"], "sia": ["sia_anime_base.png", "sia_sheet.png"], "moa": ["moa_anime_base.png", "moa_sheet.png"],
        "doctor": ["doctor_sheet.png"], "fly": ["fruitfly_sprites_6.png"], "bot": ["jupanbot_ref_genspark_v0.png"], "judges": ["judges_ref.png"], "teacher": ["teacher_sheet.png"], "newbie": ["newbie_sheet.png"]}
KO2KEY = {"시아": "sia", "모아": "moa", "하루": "haru", "박사": "doctor", "주판봇": "bot", "초파리": "fly"}

ST = {
 "pixel": "Art style (required): 16-bit RPG style pixel art with clearly visible square pixels, limited palette, bold dark outline, 2–3 tone shading; no smooth gradients. Bright daytime laboratory, soft sunlight through large windows, clean white walls, light lavender, mint and pink accents. Match the attached references' colors and proportions in this pixel style.",
 "cel": "Art style: clean modern TV-anime cel shading, crisp confident lineart, two-tone shadows, bright saturated colors.",
 "calm": "Art style: calm picture-book anime illustration, thin clean lines, muted cool palette (slate blue, sage, warm gray, cream), soft flat shading, lots of white space — like a page from an illustrated field guide.",
 "warm": "Art style: warm workshop anime illustration, soft pencil-like lines, warm palette (honey, coral, cream, light wood), gentle painterly shading, cozy studio light.",
 "gloss": "Art style: polished glossy digital anime illustration, detailed hair highlights, soft rim light, gentle bloom, high detail.",
 "semi": "Art style: semi-realistic anime illustration, soft painterly shading, realistic skin tones and fabric texture, cinematic lighting.",
 "rough": "Art style: loose digital pen sketch with confident wobbly lines and flat pastel color fills, light paper texture, character-sheet doodle feel.",
 "flat": "Art style: minimal flat illustration, thin brown outlines, only 4–5 flat colors, no shading, lots of empty pale cream space, calm deadpan humor.",
 "manga_bw": "Art style: black-and-white manga page, hard ink lines, halftone screentone dots, dramatic speed lines.",
 "watercolor": "Art style: soft transparent watercolor on textured paper, loose pencil underdrawing visible, gentle color bleeding, white paper showing through.",
 "retro80": "Art style: 1980s TV-anime cel look with thick outlines, flat colors, slightly faded film colors.",
 "cg3d": "Art style: glossy 3D animated-film character render, smooth plastic-like skin, big expressive features, soft studio light.",
 "chibi_sticker": "Art style: cute die-cut sticker sheet, super-deformed chibi proportions (sticker doodles only), thick white sticker border around each figure, flat bright colors.",
 "figure_photo": "Art style: realistic product photograph of a small painted collectible figure (super-deformed, about two heads tall) on a plain white table, soft studio light, shallow depth of field.",
 "raw_print": "Art style: realistic photograph of an unpainted light-gray 3D-printed plastic figure with faint horizontal layer lines and small support marks, on a white table, soft studio light.",
 "turnaround": "Art style: clean character turnaround model sheet, flat colors, thin even lines, neutral light gray background, orthographic views aligned on one horizontal baseline, no labels.",
 "game_asset": "Art style: polished stylized anime game-character render with toon shading and soft PBR highlights, neutral mid-gray studio background, presented like a game asset pipeline sheet without any text labels.",
 "photo_cos": "Art style: realistic photograph of fictional adult cosplay models (not resembling any real person) dressed as our characters, natural studio light, white seamless background.",
}
RULE = ("Rules: all humans are adults in their twenties (the Professor in his thirties) with adult proportions; super-deformed / chibi proportions only for stickers, toys, plush or doodles. "
        "Teen-rated (15+) level: no nudity and no sexual content; no school uniforms. "
        "Draw only the characters described here — do not draw any existing anime, game or cartoon character, and no logos, emblems or signature costume designs from existing works. "
        "No text, letters, numbers, speech bubbles or watermarks inside the image. No weapons, no blood, no alcohol.")
RATIO = {"16:9": "wide 16:9", "3:2": "wide 3:2", "4:3": "wide 4:3", "1:1": "square 1:1", "3:4": "vertical 3:4", "2:3": "vertical 2:3", "9:16": "tall vertical 9:16"}


def clean(t):
    """참고 그림 읽기 문장을 시리즈 문장 규칙에 맞춘다(금지어 대체)"""
    for a, b in (("\uce78\ub9c9\uc774", "가림막"), ("\uce78", "컷"), ("\uc0ac\ub2e4\ub9ac", "계단식 틀"), ("\uad00\ud1b5", "꿰뚫음")):
        t = t.replace(a, b)
    return t


def who(k, outfit=None):
    if k in OUT or outfit:
        return CH[k] + ", wearing " + (outfit or OUT[k])
    return CH[k]


def near_ratio(w, h):
    r = w / h
    best = min(RATIO, key=lambda k: abs(eval(k.replace(":", "/")) - r))
    return best


class Pack:
    def __init__(self, ep_key, title, root, mood):
        self.ep, self.title, self.root, self.mood, self.items = ep_key, title, root, mood, []

    def add(self, key, part, use, alt, ratio, style, chars, scene, outfit=None, extra="", ref=None, remake=None, b_of=None):
        self.items.append(dict(key=key, part=part, use=use, alt=alt, ratio=ratio, style=style, chars=chars, scene=scene,
                               outfit=outfit or {}, extra=extra, ref=ref, remake=remake, b_of=b_of))

    def addB(self, key, part, a_key, alt, change, check):
        self.items.append(dict(key=key, part=part, use="직접 만들기 B", alt=alt, b_of=a_key, change=change, check=check, chars=[], ref=None, remake=None))

    # ---------- 프롬프트
    def prompt(self, it):
        if it.get("b_of"):
            return f"Same image. Change only: {it['change']} Keep the same characters, framing, outfits and art style.\n"
        kind = "Website top cover illustration" if it["style"] == "pixel" else ("Photograph" if it["style"] == "photo_cos" else "Illustration")
        s = f"{kind}, {RATIO[it['ratio']]}.\n"
        if it.get("remake"):
            s += (f"Redraw the attached lab image '{it['remake']}' with the SAME characters, the same pose, expression and composition, "
                  f"but completely in the following art style.\n{ST[it['style']]}\n")
        elif it.get("ref"):
            s += (f"Use the attached reference image '{it['ref']}' ONLY for composition, camera, pose, mood and art style. "
                  "Replace every person in it with our characters below; do not copy its faces, costumes, logos or any writing.\n")
            s += f"Art style (from the reference, described in Korean): {it['ref_style']}\n"
        else:
            s += ST[it["style"]] + "\n"
        if it["style"] not in ("pixel", "ref") and not it.get("remake"):
            s += self.mood + "\n"
        if any(c in BASE and BASE[c] for c in it["chars"]):
            s += "Match the attached character reference images exactly for every lab character (face shape, hair, colors, accessories and their exact count and side).\n"
        s += f"Scene: {it['scene']}\n"
        if it["chars"]:
            s += "Characters:\n" + "\n".join("  - " + who(c, it["outfit"].get(c)) for c in it["chars"]) + "\n"
        if it["extra"]:
            s += it["extra"] + "\n"
        if it["style"] == "pixel":
            s += "Composition: every face and hand inside the central safe area (12% margin left and right, 10% top, 18% bottom).\n"
        return s + RULE + "\n"

    # ---------- 참고 갤러리 고르기
    def pick_refs(self, n, prefer, avoid_eps=(), no_famous=False, reuse_from=(), rating="15"):
        idx = list(csv.DictReader(open(os.path.join(REFS_REPO, "refs_index.csv"), encoding="utf-8-sig")))
        rid = {r["file"]: i + 1 for i, r in enumerate(idx)}
        meta = {r["file"]: r for r in idx}
        reads = [json.loads(l) for l in open(os.path.join(REFS_REPO, "refs_read_all.jsonl"), encoding="utf-8")]
        up = os.path.join(REFS_REPO, "usage.csv")
        used = list(csv.DictReader(open(up, encoding="utf-8"))) if os.path.exists(up) else []
        pr = os.path.join(REFS_REPO, "pose_review.csv")
        drop = {r["file"] for r in csv.DictReader(open(pr, encoding="utf-8"))} if os.path.exists(pr) else set()
        drop = {r["file"] for r in csv.DictReader(open(pr, encoding="utf-8")) if r["decision"] == "제외"} if drop else set()
        mine = [u["file"] for u in used if u["ep"] == self.ep and u["file"] not in drop]
        taken = {u["file"] for u in used if u["ep"] != self.ep and u["ep"] not in reuse_from}
        by = {r["file"]: r for r in reads}
        if len(mine) < n:
            def young(r):
                ppl = []
                for p_ in r.get("people") or []:
                    ppl += p_ if isinstance(p_, list) else [p_]
                return any(isinstance(p_, dict) and p_.get("looks_young") for p_ in ppl)
            BODYW = ("스타킹", "하이힐", "허벅지", "다리를 꼬", "다리 꼬", "타이츠", "가터", "몸매", "곡선", "팔을 머리", "두 팔을 올", "가슴")
            def ok15(r):   # 15세 이상 기준(2026-12-01): 유명 작품·실존 인물·노출(성인)·무기는 구도·화풍 참고로 허용. 어려 보이는 그림은 노출이 없을 때만
                f = r.get("flags") or []
                if any("읽기 거절" in x for x in f) or (r.get("exclude_reason") or "").startswith("읽기 거절"):
                    return False
                if young(r) and "노출" in f:   # '어려 보임'은 대부분 화풍 탓이므로 노출이 없으면 쓴다(2026-12-01). 어려 보임 + 노출만 뺀다
                    return False
                return True
            base_ok = (lambda r: r["gallery_ok"] and not r["needs_pose_check"] and "무기·피" not in (r.get("flags") or [])) if rating == "strict" else ok15
            cand = [r for r in reads if base_ok(r) and not meta[r["file"]]["dup_of"]
                    and r["file"] not in taken and r["file"] not in mine and r["file"] not in drop
                    and self._cast(r) and all(m.get("to") != "엑스트라" for m in r.get("mapping", []))]
            if rating == "strict":
                cand = [r for r in cand if not any(b in json.dumps(r, ensure_ascii=False) for b in BODYW)]
            if no_famous:
                cand = [r for r in cand if not any("유명 작품" in f for f in (r.get("flags") or []))]
            if reuse_from:   # 다른 트랙에서 쓴 참고 그림을 다시 쓸 때는 그 그림만 후보로(이미 눈으로 확인한 그림)
                ok = {u["file"] for u in used if u["ep"] in reuse_from}
                cand = [r for r in cand if r["file"] in ok]
            cand.sort(key=lambda r: (-prefer(r, meta[r["file"]]), rid[r["file"]]))
            # 무리(ResNet)가 고르게 섞이도록 돌아가며 뽑는다
            groups = {}
            for r in cand:
                groups.setdefault(meta[r["file"]]["cl_resnet"], []).append(r)
            order = sorted(groups, key=lambda g: -prefer(groups[g][0], meta[groups[g][0]["file"]]))
            while len(mine) < n and any(groups.values()):
                for g in order:
                    if groups[g] and len(mine) < n:
                        mine.append(groups[g].pop(0)["file"])
            rows = [u for u in used if u["ep"] != self.ep] + [{"ep": self.ep, "file": f, "rid": f"R{rid[f]:03d}"} for f in mine]
            with open(up, "w", newline="", encoding="utf-8") as fo:
                w = csv.DictWriter(fo, fieldnames=["ep", "file", "rid"]); w.writeheader(); w.writerows(rows)
        return [(f"R{rid[f]:03d}", f, by[f], meta[f]) for f in mine[:n]]

    @staticmethod
    def _cast(r):
        out = []
        for m in r.get("mapping", []):
            k = KO2KEY.get(m.get("to", ""))
            if k and k not in out:
                out.append(k)
        if not out:
            seq = iter(["sia", "moa", "haru"])
            ppl = []
            for p in r.get("people", []) or []:
                ppl += p if isinstance(p, list) else [p]
            for p in ppl:
                if not isinstance(p, dict):
                    continue
                k = "doctor" if p.get("kind") == "남성" else next(seq, None)
                if k and k not in out:
                    out.append(k)
        return out[:4]

    @staticmethod
    def ref_scene(r):
        bad = ("말풍선", "글자", "로고", "텍스트", "간판", "문구", "자막", "교복", "명찰", "무기", "총", "칼", "술", "담배", "워터마크")
        props = [p for p in (r.get("props") or []) if not any(b in p for b in bad)]
        parts = [r.get("composition", ""), r.get("camera", ""), r.get("pose", ""), r.get("expression", ""), r.get("background", ""), r.get("lighting", "")]
        s = " / ".join(x for x in parts if x)
        if props:
            s += " / 소품: " + ", ".join(props[:6])
        for a, b in (("교복", "성인 일상복"), ("세일러", "성인 일상복"), ("학생", "성인"), ("소녀", "젊은 여성"), ("소년", "젊은 남성"), ("말풍선", "빈 여백"), ("글자", "빈 여백")):
            s = s.replace(a, b)
        return clean(s) + " (Korean description of the reference: keep this layout; people become our adult characters, outfits become modest adult everyday clothes in a similar color palette.)"

    def add_gallery(self, picks, parts, style_note):
        for j, (rid, f, r, m) in enumerate(picks):
            part = parts[j * len(parts) // len(picks)]
            w, h = int(m["w"]), int(m["h"])
            it = dict(key=f"g{part}_{j+1:02d}", part=part, use="참고 갤러리", alt=f"참고 {rid}의 구도·포즈·화풍 — " + r.get("summary", ""),
                      ratio=near_ratio(w, h), style="ref", chars=self._cast(r), scene=self.ref_scene(r),
                      outfit={c: "a modest adult outfit that fits the reference scene (similar colors; no school uniform, no logos)" for c in ("haru", "sia", "moa", "doctor")}, extra=style_note,
                      ref=f"{rid}.jpg", ref_file=f, ref_style=r.get("style", ""), remake=None, b_of=None)
            for a, b in (("교복", "성인 일상복"), ("말풍선", "빈 여백")):
                it["alt"] = it["alt"].replace(a, b)
            it["alt"] = clean(it["alt"]); it["ref_style"] = clean(it["ref_style"])
            self.items.append(it)

    def add_remakes(self, files, parts, styles, note):
        lab = {r["file"]: r for r in csv.DictReader(open(os.path.join(HOME, "character_x_ai", "data", "ahnboat_dataset", "labels.csv"), encoding="utf-8-sig"))}
        for j, f in enumerate(files):
            part = parts[j * len(parts) // len(files)]
            ch = lab[f]["character"]; ch = {"jupanbot": "bot", "fruitfly": "fly"}.get(ch, ch)
            st = styles[j % len(styles)]
            self.items.append(dict(key=f"r{part}_{j+1:02d}", part=part, use="갤러리 다시 그리기", alt=f"연구실 그림 {f}를 '{st}' 화풍으로 다시 그림 — {note}",
                                   ratio="1:1", style=st, chars=[ch] if ch in CH else [], scene="the same scene as the attached lab image", outfit={}, extra="",
                                   ref=None, remake=f, b_of=None))

    # ---------- 대화 나누기와 내보내기
    def convs(self):
        out, cur, last = [], [], None
        for it in self.items:
            g = (it["use"] if it["use"] != "직접 만들기 B" else "본문", it["part"] if it["use"] not in ("표지", "개념 일러스트") else 0)
            if it.get("b_of"):
                cur.append(it); continue
            lim = {"참고 갤러리": 3, "갤러리 다시 그리기": 4}.get(it["use"], 6)
            if cur and (g != last or len(cur) >= lim):
                out.append(cur); cur = []
            cur.append(it); last = g
        if cur:
            out.append(cur)
        return out

    def attach_of(self, chunk):
        a = []
        for it in chunk:
            for c in it["chars"]:
                for f in BASE.get(c, []):
                    if f not in a:
                        a.append(f)
            if it.get("ref") and it["ref"] not in a:
                a.append(it["ref"])
            if it.get("remake") and it["remake"] not in a:
                a.append(it["remake"])
        if any(it["style"] == "pixel" for it in chunk if not it.get("b_of")):
            a.append("pixel_style_ref_prev_cover.png")
        return a

    def make(self, zip_dir):
        D = os.path.join(self.root, "docs", "image_requests", self.ep)
        if os.path.exists(D):
            shutil.rmtree(D)
        os.makedirs(D)
        keys = [it["key"] for it in self.items]
        assert len(keys) == len(set(keys)), "겹치는 키"
        files, need = [], set()
        for n, chunk in enumerate(self.convs(), 1):
            first = chunk[0]
            name = f"{n:02d}_{first['use'].replace(' ', '')}" + (f"_{first['part']}부" if first["use"] not in ("표지", "개념 일러스트") else "") + ".txt"
            att = self.attach_of(chunk); need.update(att)
            lines = [f"# 대화 {n:02d} · {first['use']} · {len(chunk)}장", "Genspark에서 새 대화를 열고, 아래 그림을 먼저 첨부한 뒤 그림을 한 장씩 요청하세요.", "첨부: " + (", ".join(att) or "없음"), ""]
            for it in chunk:
                tag = f"{it['use']}" + (f" · {it['part']}부" if it["part"] else "")
                lines.append(f"==================== {it['key']}.webp ({tag})")
                lines.append(f"그림 설명: {it['alt']}")
                if it.get("b_of"):
                    lines.append(f"(바로 위 {it['b_of']}.webp를 만든 같은 대화에 이어서 넣으세요. 결과에서 확인할 것: {it['check']})")
                lines.append("")
                lines.append(self.prompt(it))
            open(os.path.join(D, name), "w", encoding="utf-8").write("\n".join(lines))
            files.append(name)
        cnt = {}
        for it in self.items:
            cnt[it["use"]] = cnt.get(it["use"], 0) + 1
        with open(os.path.join(D, "checklist.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f); w.writerow(["파일 이름", "쓰는 곳", "부", "그림 설명", "참고", "받음"])
            for it in self.items:
                w.writerow([it["key"] + ".webp", it["use"], it["part"] or "", it["alt"], it.get("ref") or it.get("remake") or "", ""])
        recs = []
        for n, chunk in enumerate(self.convs(), 1):
            att = self.attach_of(chunk)
            for it in chunk:
                recs.append(dict(key=it["key"], part=it["part"], use=it["use"], alt=it["alt"], prompt=self.prompt(it), b_of=it.get("b_of"),
                                 chars=it.get("chars", []), style=it.get("style", ""),
                                 check=it.get("check", ""), attach=[a for a in self.attach_of([it] if not it.get("b_of") else [x for x in chunk if x["key"] == it["b_of"]]) if not a.endswith(".jpg")], conv=n))
        json.dump(recs, open(os.path.join(D, "items.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        summary = " · ".join(f"{k} {v}" for k, v in cnt.items())
        guide = f"""{self.title} — 그림 요청 꾸러미 ({len(self.items)}장, 대화 {len(files)}개)

1. 대화 파일 하나 = Genspark 새 대화 하나입니다. 파일 첫머리의 '첨부' 그림을 먼저 올리고, ===== 아래 프롬프트를 한 장씩 넣으세요.
2. 인물 기준 그림(*_anime_base, *_sheet 등)과 참고 그림(R번호.jpg), 연구실 그림(a_*.webp)은 이 꾸러미의 attach/ 폴더에 있습니다.
3. 받은 그림은 checklist.csv의 '파일 이름' 그대로(WebP 권장) 저장해 한 번에 zip으로 보내 주세요. 크기는 자유, 페이지에서 맞춥니다.
4. 참고 갤러리(g*)는 참고 그림의 구도·포즈·화풍만 가져와 인물을 시아·모아·하루·박사·주판봇·초파리로 바꿉니다. 원작 인물·로고·고유 의상, 그림 속 글자, 노출, 교복, 무기·피는 넣지 않습니다. 참고 그림의 설명은 한국어로 들어 있습니다.
5. 갤러리 다시 그리기(r*)는 연구실 그림을 같은 장면 그대로 다른 화풍으로 다시 그립니다.
5-1. 첨부 목록에 teacher_sheet.png가 있으면, 분류편 0 꾸러미의 첫 대화에서 만든 '작화 선생님 설정 시트'(분류편 0의 il_01) 그림을 그 이름으로 저장해 두었다가 첨부하세요.
6. 직접 만들기 B(m*b)는 원리를 하나만 바꾼 비교 그림입니다. 바로 위 A 그림을 만든 같은 대화에 이어서 넣으세요. 차이가 약하면 새 대화에서 처음부터 만들어도 됩니다.
7. 요청대로 나오지 않아도 그대로 보내 주세요. 페이지에 '실제 결과'로 있는 그대로 적습니다.
8. 참고 그림(R번호.jpg)은 비공개 자료입니다. 이 zip을 공개 저장소나 다른 곳에 올리지 마세요.

{summary}
"""
        open(os.path.join(D, "00_안내.txt"), "w", encoding="utf-8").write(guide)
        # zip (참고 그림 원본 포함 → 공개 저장소 밖)
        os.makedirs(zip_dir, exist_ok=True)
        zp = os.path.join(zip_dir, f"{self.title.split(' — ')[0].replace(' ', '')}_그림요청_{len(self.items)}장.zip")
        refmap = {it["ref"]: it["ref_file"] for it in self.items if it.get("ref")}
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            for f in ["00_안내.txt", "checklist.csv"] + files:
                z.write(os.path.join(D, f), f)
            for a in sorted(need):
                if a in refmap:
                    z.write(os.path.join(REFS_REPO, "refs", refmap[a]), "attach/" + a)
                elif a.startswith("a_"):
                    z.write(os.path.join(DATA_A, a), "attach/" + a)
                elif os.path.exists(os.path.join(BASE_DIR, a)):
                    z.write(os.path.join(BASE_DIR, a), "attach/" + a)
                elif os.path.exists(os.path.join(BASE_DIR2, a)):
                    z.write(os.path.join(BASE_DIR2, a), "attach/" + a)
                # 없는 첨부(예: teacher_sheet.png)는 이 꾸러미 안에서 먼저 만들어 저장하는 그림
        return zp, len(files), cnt


def make_redo(P, HOLD, REDO, zip_dir, tag="재요청1"):
    """보류한 그림만 다시 요청하는 꾸러미: 원래 프롬프트 + 덧붙일 문장. 원래 키 이름 그대로 받는다."""
    D = os.path.join(P.root, "docs", "image_requests", P.ep)
    items = [it for it in P.items if it["key"] in HOLD]
    lines = [f"# {P.title.split(' — ')[0]} · {tag} — {len(items)}장", "보류한 그림을 다시 만듭니다. 그림마다 새 대화를 열고, 첨부 그림을 올린 뒤 프롬프트를 넣으세요. 받은 그림은 원래 이름 그대로 저장합니다.", ""]
    need = set()
    for it in items:
        att = P.attach_of([it]); need.update(att)
        lines += [f"==================== {it['key']}.webp", f"보류한 까닭: {HOLD[it['key']]}", "첨부: " + ", ".join(att), "",
                  P.prompt(it).rstrip("\n") + "\nExtra (important): " + REDO[it["key"]] + "\n"]
    name = f"{tag}.txt"
    open(os.path.join(D, name), "w", encoding="utf-8").write("\n".join(lines))
    refmap = {it["ref"]: it["ref_file"] for it in items if it.get("ref")}
    zp = os.path.join(zip_dir, f"{P.title.split(' — ')[0].replace(' ', '')}_{tag}_{len(items)}장.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(os.path.join(D, name), name)
        for a in sorted(need):
            if a in refmap:
                z.write(os.path.join(REFS_REPO, "refs", refmap[a]), "attach/" + a)
            elif a.startswith("a_"):
                z.write(os.path.join(DATA_A, a), "attach/" + a)
            elif os.path.exists(os.path.join(BASE_DIR, a)):
                z.write(os.path.join(BASE_DIR, a), "attach/" + a)
            elif os.path.exists(os.path.join(BASE_DIR2, a)):
                z.write(os.path.join(BASE_DIR2, a), "attach/" + a)
    return zp

# ---------- GPT 이미지 API용 짧은 프롬프트 (2026-12-02, 완화판)
# Genspark용 RULE 문단은 '하지 마라' 목록이 길고 민감한 낱말(노출·성적·무기·피·술)을 직접 적는다.
# GPT 이미지 API는 입력 문장만으로도 막는 경우가 있어, 금지 목록을 빼고 '무엇을 그릴지'만 긍정문으로 짧게 적는다.
# 남기는 것: 성인 나이(긍정문), 일상복, 그림 속 글자 없음. 대문자 강조(EXACTLY 등)도 뺀다.
import re as _re
GPT_RATIO = {"16:9": "1536x864", "3:2": "1536x1024", "4:3": "1408x1056", "1:1": "1024x1024", "3:4": "1056x1408", "2:3": "1024x1536", "9:16": "864x1536"}
GPT_TAIL = "A friendly, wholesome scene. No text, letters or logos in the image."
GPT_SOFT = {"photo_cos": "Art style: photorealistic studio photo of an original fictional adult character in a handmade costume, natural light, plain white background."}


def _calm(t):
    t = _re.sub(r"\b(EXACTLY|ONLY|NO|NOT|CENTER|LEFT|RIGHT|TWO|ONE|SAME|ALL)\b", lambda m: m.group(0).lower(), t)
    for a, b in (("(viewer's right side)", "(on the viewer's right)"), ("; she has no white hair, no round glasses and a normal slim adult build", ""),
                 ("adult male build, ", ""), ("very thick", "thick")):
        t = t.replace(a, b)
    return t


def gpt_prompt(P, it, soft=False):
    """soft=True: 막혔을 때 한 번 더 시도하는 더 짧은 판(분위기·덧붙임 문장을 빼고 장면·인물만)"""
    if it.get("b_of"):
        return f"Edit this image. Change only: {it['change']} Keep everything else the same."
    st = it["style"]
    s = [("Website cover illustration" if st == "pixel" else "Illustration") + f", {RATIO[it['ratio']]}."]
    if it.get("remake"):
        s.append("Redraw the attached picture as a new illustration with the same characters, pose and composition, in this style. " + (GPT_SOFT.get(st) or ST[st]))
    elif it.get("ref"):
        s.append("The last attached image is only a loose guide for layout, camera angle and pose. Draw a new original picture with our characters; do not copy its faces, costumes or writing.")
        if not soft and it.get("ref_style"):
            s.append("Art style (Korean description): " + it["ref_style"])
    else:
        s.append(GPT_SOFT.get(st) or ST[st])
    if not soft and st not in ("pixel", "ref") and not it.get("remake"):
        s.append(P.mood)
    if any(BASE.get(c) for c in it["chars"]):
        s.append("Keep each lab character's look from the attached character sheets (face, hair, colors, accessories).")
    s.append("Scene: " + it["scene"])
    if it["chars"]:
        s.append("Characters: " + "; ".join(_calm(who(c, it["outfit"].get(c))) for c in it["chars"]) + ".")
    if it.get("extra") and not soft:
        s.append(it["extra"])
    if st == "pixel":
        s.append("Keep faces and hands near the center.")
    s.append(GPT_TAIL)
    out = "\n".join(s)
    for a, b in (("no school uniform, no logos", "everyday clothes"), ("(similar colors; everyday clothes)", "(similar colors)")):
        out = out.replace(a, b)
    return out


def gpt_jobs(P, done=()):
    """작업 목록: 키·크기·프롬프트·참고 그림(인물 시트 → 연구실 그림 → 참고 그림 순)"""
    jobs = []
    for it in P.items:
        if it["key"] in done:
            continue
        a_of = next((x for x in P.items if x["key"] == it["b_of"]), None) if it.get("b_of") else None
        base = a_of or it
        att = [] if it.get("b_of") else P.attach_of([it])
        if len(att) > 6:   # 인물이 많으면 인물마다 설정 시트 한 장만(입력 그림이 많을수록 비용이 늘고 섞이기 쉽다)
            att = [a for a in att if not a.endswith("_anime_base.png")]
        jobs.append(dict(key=it["key"], use=it["use"], part=it["part"], alt=it["alt"],
                         size=GPT_RATIO[base["ratio"]], refs=att, after=it.get("b_of"),
                         prompt=gpt_prompt(P, it), prompt_soft=gpt_prompt(P, it, soft=True)))
    return jobs
