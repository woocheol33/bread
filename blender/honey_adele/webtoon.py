#!/usr/bin/env python3
"""허니 & 아델 — 세로 스크롤 웹툰 생성기.

    python webtoon.py --ep 1 --src render [--pct 60 --samples 16]   # 엔진으로 스틸 직접 렌더 (프로토타입)
    python webtoon.py --ep 1 --src video                             # out/out/ep1.mp4 에서 ffmpeg 로 프레임 추출
    python webtoon.py --ep 1 --src frames [--frames-dir DIR]         # 엔진이 렌더한 원본 프레임 (DIR/{cut}/{f:04d}.png, 자막 없음)
    옵션: --stage plan|probe|frames|compose|all (기본 all), --work DIR, --out DIR, --python (bpy 있는 파이썬)

파이프라인
  1) plan     timeline.json + lines.json → 패널 목록 (비트 단위: 대사 묶음 / 펀치라인 / 리액션 / 정적 / 액션 / 범퍼)
  2) probe    webtoon_probe.py (bpy, 엔진 Stage 재사용) — 패널마다 후보 시각 여러 개의 캐릭터 얼굴/입 화면 좌표
              → 화자가 가장 잘 보이는 시각 선택 (영상 모드도 같은 포즈 → 같은 좌표)
  3) frames   render: 선택 시각만 스틸 렌더 (블렌더 1개, 순차, 락)  /  video: ffmpeg 로 해당 프레임 추출
  4) compose  PIL — 크롭(다양한 비율), 테두리, 말풍선(꼬리 → 실제 입 위치, 얼굴 회피), 효과음 레터링, 슬라이스 + index.html

출력: /home/user/dejalal/out/webtoon/epN/{001.jpg ..., epN_full.jpg, index.html, panels.json}
"""
import argparse, fcntl, hashlib, json, math, os, random, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = "/home/user/dejalal/build"
OUT_ROOT = "/home/user/dejalal/out/webtoon"
VIDEO = "/home/user/dejalal/out/out/ep{ep}.mp4"
DEFAULT_PY = "/tmp/claude-0/s/248196643118/scratchpad/bvenv/bin/python"
DEFAULT_WORK = "/tmp/claude-0/s/248196643118/scratchpad/webtoon/ep{ep}"
FPS = 24
STEP = 2          # 영상은 on twos (짝수 프레임만 렌더) → 후보 시각을 짝수 프레임에 맞춘다
W = 800           # 스트립 폭

FD = os.path.join(HERE, "fonts")
SYS = "/usr/share/fonts/truetype/nanum"
FONTS = dict(
    adele=f"{SYS}/NanumSquareRoundB.ttf",
    honey=f"{SYS}/NanumSquareRoundR.ttf",
    larry=f"{FD}/Jua-Regular.ttf",
    sarko=f"{FD}/BlackHanSans-Regular.ttf",
    shout=f"{FD}/BlackHanSans-Regular.ttf",
    whisper=f"{FD}/Gaegu-Bold.ttf",
    pen=f"{FD}/NanumPenScript-Regular.ttf",
    narr=f"{SYS}/NanumMyeongjoBold.ttf",
    sfx=f"{FD}/BlackHanSans-Regular.ttf",
    sfx2=f"{FD}/Dokdo-Regular.ttf",
    title=f"{FD}/BlackHanSans-Regular.ttf",
    sub=f"{FD}/Jua-Regular.ttf",
    fallback=f"{SYS}/NanumSquareRoundB.ttf",
)

# 효과음 → (한글, 스타일, 중요도 0..3)   중요도 3 = 대사 창 밖이면 단독 액션 패널
SFX = {
    "door_slam": ("쾅!!", "impact", 3), "thud": ("쿵!", "impact", 1), "flap": ("파닥파닥", "scratch", 1),
    "creak": ("끼이익", "scratch", 2), "wood_crack": ("쩌억!", "impact", 3), "peck": ("톡", "small", 2),
    "chew": ("우적우적", "scratch", 2), "squawk": ("꽈악!", "impact", 0), "slide_down": ("쑤우욱", "scratch", 2),
    "box_thud": ("탁!", "impact", 2), "rip": ("부욱!", "impact", 3), "gulp": ("꿀꺽", "impact", 3),
    "window_slide": ("드르륵", "scratch", 2), "scrub": ("싹싹싹", "scratch", 2), "step": ("터벅", "small", 0),
    "lock_click": ("딸깍", "small", 2), "metal_slide": ("철컥", "impact", 1), "fridge_open": ("덜컥", "impact", 1),
    "whoosh": ("휙!", "scratch", 1), "pebble_clatter": ("와르르", "impact", 2), "slurp": ("할짝할짝", "scratch", 2),
    "sniff": ("킁킁", "scratch", 2), "bricks": ("우수수", "impact", 2), "splash": ("철퍽", "impact", 1),
    "bowling_strike": ("와장창!!", "impact", 3), "stamp": ("쾅!", "impact", 3), "snore": ("", "small", 0),
    "fart": ("뿌우욱", "gas", 3), "wilt": ("스르륵…", "scratch", 2),
}
SFX_COLORS = {   # (채움, 안쪽 외곽선)
    "impact": ((255, 214, 40), (200, 30, 30)), "scratch": ((255, 255, 255), (40, 40, 40)),
    "small": ((255, 255, 255), (60, 60, 60)), "gas": ((150, 214, 70), (60, 90, 20)),
}
LAUGHS = ("laugh", "big_laugh")


# =====================================================================================================  1) PLAN
def load_inputs(ep):
    tl = json.load(open(f"{BUILD}/ep{ep}/timeline.json"))
    meta = {d["id"]: d for d in json.load(open(f"{BUILD}/ep{ep}/lines.json"))}
    for l in tl["lines"]:
        m = meta.get(l["id"], {})
        l["emotion"] = m.get("emotion", "neutral"); l["direction"] = m.get("direction", "") or ""
        l["end"] = l["start"] + l["dur"]
    return tl


def cut_at(tl, T):
    for c in tl["cuts"]:
        if c["start"] - 1e-6 <= T < c["start"] + c["dur"]:
            return c
    return None


def qt(t, dur):
    """컷 안 시각을 영상에 실제로 존재하는 (짝수) 프레임에 맞춘다."""
    f = int(round(t * FPS)); f -= f % STEP
    f = max(0, min(f, int(round(dur * FPS)) - STEP))
    return f / FPS


def is_offscreen(l):
    d = l["direction"]
    return l["speaker"] in ("sarko",) or "V.O." in d or "O.S." in d or "프리랩" in d


def bubble_style(l):
    sp, e, tx, d = l["speaker"], l["emotion"], l["text"], l["direction"]
    if sp == "narrator":
        return "box"
    if sp == "sarko" or "O.S." in d or "프리랩" in d:
        return "os"
    if "V.O." in d:
        return "vo"
    if e == "scream" or "!!" in tx or "꽈아" in tx:
        return "shout"
    if e in ("whisper", "sleepy") or (tx.startswith("……") and len(tx) <= 9):
        return "whisper"
    return "round"


def plan(tl, ep):
    cuts = tl["cuts"]
    title_at = tl.get("title_at")
    lines = sorted(tl["lines"], key=lambda l: l["start"])
    cues = [c for c in tl["cues"]]
    # 각 대사 → 컷 / 펀치 강도
    for l in lines:
        c = cut_at(tl, l["start"] + 0.02)
        l["title_vo"] = False
        if c is None or (title_at is not None and title_at <= l["start"] < title_at + 5.0):
            nxt = next((k for k in cuts if k["start"] >= l["start"] - 1e-6), None)
            if nxt is not None and l["end"] > nxt["start"] + 0.3:
                c = nxt                       # 타이틀 위에서 시작해 다음 컷으로 넘어가는 대사 → 다음 컷 소속
            else:
                l["title_vo"] = True
                c = None
        l["cut"] = c["id"] if c else None
        l["emph"] = 0; l["cue_t"] = None
    # 웃음 큐 → 큐 직전에 끝난(또는 끝나 가는) 대사 하나가 펀치라인
    for q in cues:
        if q[1] not in LAUGHS:
            continue
        cand = [l for l in lines if l["start"] < q[0] and l["end"] - 0.4 <= q[0] <= l["end"] + 1.2]
        if cand:
            l = max(cand, key=lambda l: l["start"])
            l["emph"] = max(l["emph"], 2 if q[1] == "big_laugh" else 1); l["cue_t"] = q[0]
    cmap = {c["id"]: c for c in cuts}
    panels = []

    def new_panel(kind, cut, lns, **kw):
        p = dict(kind=kind, cut=cut, lines=lns, sfx=[], **kw)
        panels.append(p); return p

    # --- 대사 묶기
    groups, cur = [], []
    for l in lines:
        if l["title_vo"]:
            continue
        if cur:
            a = cur[-1]
            span = l["end"] - cur[0]["start"]
            brk = (l["cut"] != a["cut"] or len(cur) >= 3 or span > 4.4 or l["start"] - a["end"] > 0.9
                   or a["emph"] >= 1 or l["emph"] == 2
                   or (l["emph"] == 1 and (len(cur) >= 2 or l["dur"] > 1.7 or cur[0]["dur"] > 2.1))
                   or l["dur"] > 2.3 or a["dur"] > 2.3
                   or bubble_style(l) in ("box",) or bubble_style(a) in ("box",))
            if brk:
                groups.append(cur); cur = []
        cur.append(l)
    if cur:
        groups.append(cur)

    # 타이틀 V.O.
    tvo = [l for l in lines if l["title_vo"]]
    first_after_title = None
    for g in groups:
        c = cmap[g[0]["cut"]]
        if title_at is not None and first_after_title is None and c["start"] >= title_at + 5.0 - 1e-3:
            first_after_title = True
            new_panel("titlecard", None, tvo, T=title_at + 2.5)
        new_panel("dialog", c["id"], g)
    if title_at is not None and first_after_title is None:
        new_panel("titlecard", None, tvo, T=title_at + 2.5)

    # --- 정적 / 리액션 패널 (대사 패널 뒤에 끼움)
    out = []
    for i, p in enumerate(panels):
        out.append(p)
        if p["kind"] != "dialog":
            continue
        last = p["lines"][-1]
        nxt = next((q for q in panels[i + 1:] if q["kind"] == "dialog"), None)
        nstart = nxt["lines"][0]["start"] if nxt else 1e9
        c = cmap[p["cut"]]
        cend = c["start"] + c["dur"]
        if last["emph"] == 2:
            tr = min(last["cue_t"] + 0.8, nstart - 0.1, cend - 0.1)
            same_cut_next = nxt is not None and nxt["cut"] == p["cut"]
            if tr > last["end"] + 0.15 and not (same_cut_next and nstart - last["end"] < 1.0):
                out.append(dict(kind="reaction", cut=p["cut"], lines=[], sfx=[], T=tr, after=last))
        elif last["emph"] == 0 and nxt and nxt["cut"] == p["cut"] and nstart - last["end"] > 0.85:
            # 대본의 '의도된 정적' (웃음 큐 없는 1초 공백)
            if not any(last["end"] <= q[0] <= nstart for q in cues if q[1] in LAUGHS):
                out.append(dict(kind="silence", cut=p["cut"], lines=[], sfx=[], T=(last["end"] + nstart) / 2, after=last))
    panels = out

    # --- 효과음: 창 안에 있으면 붙이고, 중요한데 밖이면 액션 패널
    def window(p):
        if p["lines"]:
            return p["lines"][0]["start"] - 0.45, p["lines"][-1]["end"] + 0.3
        return p["T"] - 0.5, p["T"] + 0.5
    merged = []
    for s in sorted(tl["sfx"], key=lambda s: s[0]):
        name = s[1]
        if name not in SFX or SFX[name][2] == 0:
            continue
        if merged and merged[-1]["name"] == name and s[0] - merged[-1]["t1"] < 1.0:
            merged[-1]["n"] += 1; merged[-1]["t1"] = s[0]; continue
        merged.append(dict(name=name, t0=s[0], t1=s[0], n=1))
    for m in merged:
        txt, sty, pri = SFX[m["name"]]
        if m["n"] > 1:
            if txt.endswith("!"):
                txt = " ".join([txt] * min(m["n"], 3))
            elif m["name"] == "pebble_clatter":
                txt = "와르르르" if m["n"] < 4 else "와르르르르"
            elif len(txt) <= 2:
                txt = txt * min(m["n"], 3)
        m["text"], m["style"], m["pri"] = txt, sty, pri
        best = None
        for p in panels:      # 창 안에 들어가는 패널 중 가장 늦게 시작한 것
            if p["kind"] in ("titlecard",):
                continue
            a, b = window(p)
            if a <= m["t0"] <= b and (best is None or a >= window(best)[0]):
                best = p
        if best is not None and any(x["text"] == m["text"] for x in best["sfx"]):
            continue
        if best is not None and pri >= 1:
            best["sfx"].append(m)
        elif best is None and pri >= 3:
            c = cut_at(tl, m["t0"])
            if c is None:
                continue
            new = dict(kind="action", cut=c["id"], lines=[], sfx=[m], T=min(m["t1"] + 0.22, c["start"] + c["dur"] - 0.1))
            k = next((i for i, p in enumerate(panels) if window(p)[0] > m["t0"]), len(panels))
            panels.insert(k, new)
    prev_txt = set()
    for p in panels:
        sarko = any(l["speaker"] == "sarko" for l in p["lines"])

        def key(m):
            k = m["pri"] - (2 if m["text"] in prev_txt else 0)
            if sarko and m["name"] == "thud":
                k += 5            # 위층 쿵쿵이 이 패널의 핵심
            return -k
        p["sfx"] = sorted(p["sfx"], key=key)[:2]
        prev_txt = {m["text"] for m in p["sfx"]}

    # --- 범퍼 표시 / 장면 시작 / 모양
    prev_cut = None
    for i, p in enumerate(panels):
        p["id"] = f"p{i + 1:03d}"
        p["bumper"] = any("프리랩" in l["direction"] or "범퍼" in l["direction"] for l in p["lines"])
        c = cmap.get(p["cut"]) if p["cut"] else None
        if c is not None and "T" not in p:
            # 대사 묶음 대표 시각 = 묶음 중간 (펀치라인 하나면 대사 60% 지점)
            a, b = p["lines"][0]["start"], p["lines"][-1]["end"]
            p["T"] = a + 0.6 * (b - a) if len(p["lines"]) == 1 else (a + b) / 2
        if c is not None:
            p["t"] = qt(min(max(p["T"] - c["start"], 0.05), c["dur"] - 0.05), c["dur"])
        p["scene_start"] = p["cut"] is not None and (prev_cut is None or p["cut"] != prev_cut) and \
            (i == 0 or panels[i - 1].get("bumper") or panels[i - 1]["kind"] == "titlecard")
        prev_cut = p["cut"] or prev_cut
        p["emph"] = max([l["emph"] for l in p["lines"]] + [0])
    return panels


def candidates(p, tl):
    """패널마다 후보 시각 (컷 안 시각, 짝수 프레임) — probe 가 그중 가장 좋은 걸 고른다."""
    c = next(k for k in tl["cuts"] if k["id"] == p["cut"])
    cs = c["start"]; dur = c["dur"]
    if p["lines"]:
        if len(p["lines"]) == 1:
            l = p["lines"][0]
            ts = [l["start"] + f * l["dur"] for f in (0.6, 0.35, 0.8, 0.2, 0.95)]
        else:
            a, b = p["lines"][0]["start"], p["lines"][-1]["end"]
            ts = [a + f * (b - a) for f in (0.5, 0.3, 0.7, 0.15, 0.88)]
            for l in p["lines"]:
                ts.append(l["start"] + 0.55 * l["dur"])
    else:
        ts = [p["T"] + d for d in (0.0, -0.2, 0.25, 0.45, -0.4)]
    out = []
    for T in ts:
        t = qt(min(max(T - cs, 0.05), dur - 0.05), dur)
        if t not in out:
            out.append(t)
    return out


# =====================================================================================================  2) PROBE (bpy)
class BlenderLock:
    """블렌더 프로세스는 한 번에 하나만."""
    PATH = "/tmp/claude-0/s/248196643118/scratchpad/webtoon/.blender.lock"

    def __enter__(self):
        os.makedirs(os.path.dirname(self.PATH), exist_ok=True)
        self.f = open(self.PATH, "w")
        fcntl.flock(self.f, fcntl.LOCK_EX)
        return self

    def __exit__(self, *a):
        fcntl.flock(self.f, fcntl.LOCK_UN); self.f.close()


def run_probe(args, ep, shots, render, out_dir, probe_json):
    job = dict(ep=ep, shots=shots, render=1 if render else 0, pct=args.pct, samples=args.samples, fur=args.fur,
               threads=args.threads, out_dir=out_dir, probe_json=probe_json)
    jp = probe_json.replace(".json", "_job.json")
    json.dump(job, open(jp, "w"), ensure_ascii=False)
    with BlenderLock():
        log = open(probe_json.replace(".json", ".log"), "a")
        r = subprocess.run([args.python, os.path.join(HERE, "webtoon_probe.py"), "--", f"job={jp}"], cwd=HERE,
                           stdout=log, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        sys.exit(f"probe failed — see {probe_json.replace('.json', '.log')}")
    return json.load(open(probe_json))


def score_cand(p, pr):
    ch = pr["chars"]
    sc = 0.0
    speakers = [l["speaker"] for l in p["lines"] if not is_offscreen(l) and l["speaker"] != "narrator"]
    for sp in set(speakers):
        c = ch.get(sp)
        if c and c["visible"] and 0.04 < c["eyes"][0] < 0.96 and 0.03 < c["eyes"][1] < 0.97:
            sc += 3.0 + (0 if c["occluded"] else 1.0)
            fb = c["face_box"]
            if fb:
                fx0, fy0, fx1, fy1 = fb
                inside = max(0, min(fx1, 1) - max(fx0, 0)) * max(0, min(fy1, 1) - max(fy0, 0))
                full = max(1e-6, (fx1 - fx0) * (fy1 - fy0))
                sc += 1.5 * inside / full
    for name, c in ch.items():
        if name not in speakers and c["visible"] and 0.0 < c["eyes"][0] < 1.0:
            sc += 0.6 if p["kind"] == "dialog" else 1.5
    return sc


# =====================================================================================================  3) FRAMES
def video_time(tl, cut_id, t):
    gi = 0; title_at = tl.get("title_at"); done = False
    for c in tl["cuts"]:
        if title_at is not None and not done and abs(c["start"] - (title_at + 5.0)) < 1e-3:
            gi += 5 * FPS; done = True
        nfr = int(round(c["dur"] * FPS))
        if c["id"] == cut_id:
            f = min(nfr - 1, int(round(t * FPS)))
            return (gi + f + 0.5) / FPS
        gi += nfr
    raise KeyError(cut_id)


def grab_video(ep, tl, shots, out_dir, video):
    os.makedirs(out_dir, exist_ok=True)
    for s in shots:
        png = f"{out_dir}/{s['key']}.png"
        T = video_time(tl, s["cut"], s["t"])
        stamp = f"{png}.t"
        if os.path.exists(png) and os.path.exists(stamp) and open(stamp).read() == f"{T:.4f}":
            continue
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{T:.4f}", "-i", video, "-frames:v", "1", png], check=True)
        open(stamp, "w").write(f"{T:.4f}")


# =====================================================================================================  4) COMPOSE
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance, ImageOps

_FC, _CMAP = {}, {}


def font(path, size):
    k = (path, int(size))
    if k not in _FC:
        _FC[k] = ImageFont.truetype(path, int(size))
    return _FC[k]


def has_glyph(path, ch):
    if path not in _CMAP:
        try:
            from fontTools.ttLib import TTFont
            _CMAP[path] = set(TTFont(path, lazy=True).getBestCmap())
        except Exception as e:     # fontTools 없으면 글리프 폴백이 꺼져 두부(□)가 나온다
            print(f"WARN has_glyph: {path}: {e}", file=sys.stderr)
            _CMAP[path] = None
    cm = _CMAP[path]
    return True if cm is None else (ord(ch) in cm or ch in " \n")


def runs(text, path):
    out = []
    for ch in text:
        fp = path if has_glyph(path, ch) else FONTS["fallback"]
        if out and out[-1][1] == fp:
            out[-1][0] += ch
        else:
            out.append([ch, fp])
    return out


def text_w(text, path, size):
    return sum(font(fp, size).getlength(s) for s, fp in runs(text, path))


def draw_runs(d, x, y, text, path, size, fill, stroke=0, stroke_fill=None):
    """baseline 기준(ls)으로 글리프 폴백하며 그린다."""
    for s, fp in runs(text, path):
        f = font(fp, size)
        d.text((x, y), s, font=f, fill=fill, anchor="ls", stroke_width=stroke, stroke_fill=stroke_fill)
        x += f.getlength(s)


def wrap(text, path, size, maxw):
    """문장 끝(.!?…—) 뒤 공백에서 먼저 끊고, 그다음 어절 단위로 줄바꿈."""
    parts = re.split(r"(?<=[.!?…—])\s+", text.strip())
    lines = []
    for part in parts:
        words = part.split(" ")
        cur = ""
        for w in words:
            cand = (cur + " " + w).strip()
            if text_w(cand, path, size) <= maxw or not cur:
                cur = cand
            else:
                lines.append(cur); cur = w
        if cur:
            lines.append(cur)
    # 너무 짧은 마지막 줄은 앞줄에 붙이기
    if len(lines) >= 2 and len(lines[-1]) <= 2 and text_w(lines[-2] + " " + lines[-1], path, size) <= maxw * 1.15:
        lines[-2:] = [lines[-2] + " " + lines[-1]]
    return lines


# ---------------------------------------------------------------- 말풍선
BUB = dict(   # 스타일별 (폰트키, 크기, 최대폭)
    round=(None, 29, 250), shout=("shout", 38, 300), whisper=(None, 26, 220), os=("sarko", 32, 300),
    vo=(None, 29, 260), box=("narr", 27, 520),
)


def bubble_spec(l, emph=0, scale=1.0):
    sty = bubble_style(l)
    fk, size, maxw = BUB[sty]
    fp = FONTS[fk] if fk else FONTS.get(l["speaker"], FONTS["adele"])
    if sty == "round" and l["speaker"] == "adele" and l["emotion"] == "angry":
        size += 2
    if sty == "round" and l["speaker"] == "larry":
        size += 2
    if emph >= 1 and sty in ("round", "whisper"):
        size += 3 if emph == 1 else 5
    size = int(size * scale)
    text = l["text"].replace("\"", "")
    if sty == "os" and l["speaker"] == "sarko":
        text = text.replace("Hey!", "HEY!")
    tl = wrap(text, fp, size, maxw * scale)
    lh = int(size * 1.28)
    tw = max(text_w(s, fp, size) for s in tl)
    th = lh * len(tl)
    if sty == "box":
        bw, bh = tw + 44, th + 30
    elif sty == "shout":
        bw, bh = tw * 1.30 + 70, th * 1.45 + 70
    elif sty == "os":
        bw, bh = tw * 1.25 + 60, th * 1.4 + 56
    else:
        bw, bh = tw * 1.22 + 46, th * 1.32 + 36
    return dict(style=sty, font=fp, size=size, lines=tl, lh=lh, tw=tw, th=th, w=int(bw), h=int(bh),
                speaker=l["speaker"], text=text, id=l["id"])


def ellipse_pts(cx, cy, rx, ry, n=72):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def body_poly(b, rnd):
    x0, y0, w, h = b["x"], b["y"], b["w"], b["h"]
    cx, cy, rx, ry = x0 + w / 2, y0 + h / 2, w / 2, h / 2
    sty = b["style"]
    if sty == "shout":
        n = max(18, int((w + h) / 26))
        pts = []
        for i in range(2 * n):
            a = math.pi * i / n + rnd.uniform(-0.04, 0.04)
            r = 1.0 if i % 2 else 0.80 + rnd.uniform(-0.03, 0.03)
            pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
        return pts
    if sty == "os":
        n = max(26, int((w + h) / 14))
        pts = []
        for i in range(2 * n):
            a = math.pi * i / n
            r = 1.0 if i % 2 else 0.9
            pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
        return pts
    if sty == "box":
        return [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
    return ellipse_pts(cx, cy, rx * 0.995, ry * 0.995, 96)


def tail_poly(b, tip, rnd):
    """말풍선 중심 → tip 으로 휘어진 쐐기."""
    cx, cy = b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
    dx, dy = tip[0] - cx, tip[1] - cy
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    base_w = min(30, 0.22 * min(b["w"], b["h"])) if b["style"] != "whisper" else 16
    if b["style"] == "shout":
        base_w = 26
    bx, by = cx + ux * 0.25 * min(b["w"], b["h"]), cy + uy * 0.25 * min(b["w"], b["h"])
    if b["style"] == "os" and b["speaker"] != "sarko":   # 번개 꼬리
        pts = [(bx + px * base_w, by + py * base_w)]
        k = 4
        for i in range(1, k):
            f = i / k
            o = (1 if i % 2 else -1) * base_w * 0.9 * (1 - f)
            pts.append((bx + dx * f * 0.96 + px * o, by + dy * f * 0.96 + py * o))
        pts.append(tip)
        back = []
        for i in range(k - 1, 0, -1):
            f = i / k
            o = (1 if i % 2 else -1) * base_w * 0.9 * (1 - f) - base_w * 0.5 * (1 - f)
            back.append((bx + dx * f * 0.96 + px * o, by + dy * f * 0.96 + py * o))
        return pts + back + [(bx - px * base_w * 0.5, by - py * base_w * 0.5)]
    bend = 0.18 * L * (1 if rnd.random() < 0.5 else -1)
    mx, my = (bx + tip[0]) / 2 + px * bend * 0.3, (by + tip[1]) / 2 + py * bend * 0.3
    left, right = [], []
    n = 14
    for i in range(n + 1):
        f = i / n
        # 2차 베지어
        qx = (1 - f) ** 2 * bx + 2 * (1 - f) * f * mx + f * f * tip[0]
        qy = (1 - f) ** 2 * by + 2 * (1 - f) * f * my + f * f * tip[1]
        wv = base_w * (1 - f) ** 1.15
        left.append((qx + px * wv, qy + py * wv)); right.append((qx - px * wv, qy - py * wv))
    return left + right[::-1]


def draw_bubble(canvas, b, rnd):
    """canvas(RGB) 위에 말풍선(+꼬리) 그리기 — 몸통·꼬리 합집합 마스크를 팽창시켜 외곽선."""
    sty = b["style"]
    stroke = {"whisper": 2, "box": 3, "shout": 4, "os": 3}.get(sty, 3)
    polys = [body_poly(b, rnd)]
    if b.get("tip") is not None and sty != "box":
        polys.append(tail_poly(b, b["tip"], rnd))
    xs = [x for pl in polys for x, _ in pl]; ys = [y for pl in polys for _, y in pl]
    pad = stroke + 6
    X0, Y0 = int(min(xs)) - pad, int(min(ys)) - pad
    X1, Y1 = int(max(xs)) + pad, int(max(ys)) + pad
    X0c, Y0c = max(0, X0), max(0, Y0)
    X1c, Y1c = min(canvas.width, X1), min(canvas.height, Y1)
    if X1c <= X0c or Y1c <= Y0c:
        return
    SS = 2   # 슈퍼샘플링
    w, h = (X1 - X0) * SS, (Y1 - Y0) * SS
    m = Image.new("L", (w, h), 0)
    dm = ImageDraw.Draw(m)
    for pl in polys:
        dm.polygon([((x - X0) * SS, (y - Y0) * SS) for x, y in pl], fill=255)
    outl = m.filter(ImageFilter.MaxFilter(2 * stroke * SS + 1 if stroke * SS % 2 == 0 else 2 * stroke * SS + 1))
    fillc = (255, 255, 255)
    linec = (20, 20, 20)
    if sty == "box":
        fillc = (255, 248, 222)
    if sty == "os":
        fillc = (255, 255, 255)
    m = m.resize((w // SS, h // SS), Image.LANCZOS); outl = outl.resize((w // SS, h // SS), Image.LANCZOS)
    region = canvas.crop((X0, Y0, X1, Y1))
    region.paste(Image.new("RGB", region.size, linec), (0, 0), outl)
    region.paste(Image.new("RGB", region.size, fillc), (0, 0), m)
    if sty == "whisper":   # 점선 느낌: 외곽선 위에 흰 틈
        dd = ImageDraw.Draw(region)
        cx, cy = b["x"] + b["w"] / 2 - X0, b["y"] + b["h"] / 2 - Y0
        rx, ry = b["w"] / 2 + 1, b["h"] / 2 + 1
        for i in range(0, 60, 2):
            a0, a1 = 2 * math.pi * i / 60, 2 * math.pi * (i + 0.55) / 60
            dd.line([(cx + rx * math.cos(a0), cy + ry * math.sin(a0)), (cx + rx * math.cos(a1), cy + ry * math.sin(a1))],
                    fill=fillc, width=3)
    canvas.paste(region, (X0, Y0))
    # 텍스트
    d = ImageDraw.Draw(canvas)
    f = font(b["font"], b["size"])
    asc, desc = f.getmetrics()
    tcol = (25, 25, 25) if sty != "whisper" else (70, 70, 80)
    if sty == "os":
        tcol = (150, 20, 20) if b["speaker"] == "sarko" else (25, 25, 25)
    cx, cy = b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
    y = cy - b["th"] / 2 + (b["lh"] - (asc + desc)) / 2 + asc
    for s in b["lines"]:
        tw = text_w(s, b["font"], b["size"])
        draw_runs(d, cx - tw / 2, y, s, b["font"], b["size"], tcol)
        y += b["lh"]


# ---------------------------------------------------------------- 효과음 레터링
def sfx_image(text, style, size, rot, rnd):
    fp = FONTS["sfx2"] if style in ("scratch", "small") else FONTS["sfx"]
    if style in ("scratch", "small"):
        size = int(size * 1.25)
    fill, inner = SFX_COLORS[style]
    f = font(fp, size)
    # 글자마다 살짝 크기/기울기 변화 — 손글씨 느낌
    chars = list(text)
    tiles = []
    for i, ch in enumerate(chars):
        s = int(size * (1.0 + 0.12 * math.sin(i * 1.7 + rnd.random())))
        fpc = fp if has_glyph(fp, ch) else FONTS["fallback"]
        ff = font(fpc, s)
        bb = ff.getbbox(ch, stroke_width=12)
        tw, th = bb[2] - bb[0] + 4, bb[3] - bb[1] + 4
        im = Image.new("RGBA", (max(1, tw), max(1, th)), (0, 0, 0, 0))
        dd = ImageDraw.Draw(im)
        o = (-bb[0] + 2, -bb[1] + 2)
        dd.text(o, ch, font=ff, fill=(15, 15, 15, 255), stroke_width=12, stroke_fill=(15, 15, 15, 255))
        dd.text(o, ch, font=ff, fill=inner + (255,), stroke_width=6, stroke_fill=inner + (255,))
        dd.text(o, ch, font=ff, fill=fill + (255,), stroke_width=0)
        im = im.rotate(rnd.uniform(-9, 9), expand=True, resample=Image.BICUBIC)
        tiles.append((im, rnd.uniform(-0.08, 0.08) * size))
    if not tiles:
        return None
    gap = -0.12 * size
    totw = int(sum(t[0].width for t in tiles) + gap * (len(tiles) - 1)) + 10
    toth = int(max(t[0].height for t in tiles) + 0.2 * size) + 10
    out = Image.new("RGBA", (max(1, totw), max(1, toth)), (0, 0, 0, 0))
    x = 5
    for im, dy in tiles:
        out.alpha_composite(im, (int(x), int(5 + 0.1 * size + dy)))
        x += im.width + gap
    return out.rotate(rot, expand=True, resample=Image.BICUBIC)


# ---------------------------------------------------------------- 기하
def r_inter(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def expand(r, f, fy=None):
    fy = f if fy is None else fy
    w, h = r[2] - r[0], r[3] - r[1]
    return (r[0] - w * f, r[1] - h * fy, r[2] + w * f, r[3] + h * fy)


# ---------------------------------------------------------------- 크롭
SHAPES = {   # (폭, 높이, 테두리, 정렬)   정렬: c=가운데 l/r=지그재그 b=블리드(800)
    "establish": (800, 520, False, "b"),
    "wide": (720, 470, True, "c"),
    "std": (720, 600, True, "c"),
    "close": (540, 560, True, "lr"),
    "tall": (560, 860, True, "lr"),
    "big": (800, 980, False, "b"),
    "reaction": (430, 430, True, "lr"),
    "silence": (720, 300, True, "c"),
    "action": (800, 600, False, "b"),
    "half": (370, 520, True, "split"),
}


def face_rect(c):
    """프로브 face_box 는 머리 전체 바운딩박스(주둥이 포함). 눈 중심으로 조금 보정."""
    fb = c.get("face_box")
    ex, ey = c["eyes"]
    if not fb:
        return (ex - 0.08, ey - 0.06, ex + 0.08, ey + 0.08)
    x0, y0, x1, y1 = fb
    x0, x1 = min(x0, ex - 0.03), max(x1, ex + 0.03)
    y0, y1 = min(y0, ey - 0.03), max(y1, ey + 0.03)
    return (x0, y0, x1, y1)


def choose_crop(p, pr, shape, fw, fh, bands=None):
    """정규화 프레임 좌표 크롭 (x0,y0,x1,y1).  fw/fh = 프레임 픽셀."""
    pw, ph = SHAPES[shape][0], SHAPES[shape][1]
    aspect = pw / ph
    chars = {k: v for k, v in (pr or {}).get("chars", {}).items() if v["visible"]}
    speakers = [l["speaker"] for l in p.get("lines", []) if l["speaker"] in chars]
    focus = speakers or list(chars)
    if p["kind"] in ("reaction", "silence") and p.get("focus"):
        focus = [k for k in p["focus"] if k in chars] or focus
    def union(keys):
        rs = [face_rect(chars[k]) for k in keys]
        return (max(min(r[0] for r in rs), -0.02), max(min(r[1] for r in rs), -0.02),
                min(max(r[2] for r in rs), 1.02), min(max(r[3] for r in rs), 1.02))
    if focus:
        ux0, uy0, ux1, uy1 = union(focus)
        if p["kind"] == "dialog" and shape in ("std", "wide", "establish") and len(chars) > len(focus):
            a = union(list(chars))      # 듣는 쪽도 같이 — 들어갈 때만
            if a[3] - a[1] < 0.36 and a[2] - a[0] < 0.98:
                ux0, uy0, ux1, uy1 = a
    else:
        ux0, uy0, ux1, uy1 = 0.3, 0.35, 0.7, 0.6
    fcx, fcy = (ux0 + ux1) / 2, (uy0 + uy1) / 2
    uw, uh = (ux1 - ux0) * fw, (uy1 - uy0) * fh     # 픽셀
    zoom = {"establish": 1.0, "wide": 1.0, "action": 1.0, "std": 0.84, "big": 0.9, "close": 0.62, "tall": 0.8,
            "reaction": 0.5, "silence": 1.0, "half": 0.5}[shape]
    cw = zoom * fw
    if shape in ("close", "reaction", "half", "std", "tall", "big"):
        need_w = max(uw * (1.55 if shape != "std" else 1.35), uh * (1.6 if shape != "std" else 1.35) * aspect)
        cw = min(fw, max(cw, need_w))
    ch = cw / aspect
    if ch > fh:
        ch = fh; cw = ch * aspect
    cx = fcx * fw
    cy = fcy * fh + ch * (0.10 if shape not in ("silence", "wide", "establish", "action") else 0.12)
    y0 = cy - ch / 2
    y0 = min(y0, uy0 * fh - 0.14 * ch)          # 머리 위 여유
    y0 = max(y0, uy1 * fh + 0.08 * ch - ch)      # 얼굴 아래(입)가 잘리지 않게
    x0 = min(max(cx - cw / 2, 0), fw - cw); y0 = min(max(y0, 0), fh - ch)
    if bands:   # 영상 모드: 번인 자막/웃음 자막 띠를 피한다 — 안 들어가면 크롭을 줄인다
        lo, hi = bands
        room = (hi - lo) * fh
        if ch > room:
            ch = room; cw = ch * aspect
            x0 = min(max(cx - cw / 2, 0), fw - cw)
        y0 = min(max(y0, lo * fh), hi * fh - ch)
    return (x0 / fw, y0 / fh, (x0 + cw) / fw, (y0 + ch) / fh)


# ---------------------------------------------------------------- 패널 블록
class Block:
    """웹툰 한 덩어리 (패널 1~2개 + 말풍선 + 효과음). 좌표는 블록 로컬 (패널 윗변 y=0 기준, 위로 넘칠 수 있음)."""

    def __init__(self, kind):
        self.kind = kind
        self.items = []     # ('img', img, (x,y), border) / ('bubble', b) / ('sfx', img, (x,y)) / ('fx', fn)
        self.panels = []    # 패널 사각형 (얼굴 회피 영역 등)
        self.faces, self.bodies, self.taken = [], [], []
        self.gap_before = 56


def prep_frame(img):
    img = img.convert("RGB")
    img = ImageEnhance.Color(img).enhance(1.12)
    img = ImageEnhance.Contrast(img).enhance(1.05)
    return img


def place_panel(blk, img, crop, rect, border, pr, mirror=False):
    fw, fh = img.size
    x0, y0, x1, y1 = crop
    sub = img.crop((int(x0 * fw), int(y0 * fh), int(x1 * fw), int(y1 * fh)))
    pw, ph = int(rect[2] - rect[0]), int(rect[3] - rect[1])
    sub = sub.resize((pw, ph), Image.LANCZOS)
    sub = sub.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))
    blk.items.append(("img", sub, (int(rect[0]), int(rect[1])), border))
    blk.panels.append(rect)

    def m(pt):
        return (rect[0] + (pt[0] - x0) / (x1 - x0) * pw, rect[1] + (pt[1] - y0) / (y1 - y0) * ph)
    mapped = {}
    for k, c in (pr or {}).get("chars", {}).items():
        if not c["visible"]:   # 화면 밖 — 꼬리 방향만
            if c["eyes"] and c.get("depth", 0) > 0:
                mapped[k] = dict(face=None, mouth=m(c["mouth"]), eyes=m(c["eyes"]), body=None, inside=False, rect=rect)
            continue
        fr = face_rect(c)
        a, b = m((fr[0], fr[1])), m((fr[2], fr[3]))
        face = (a[0], a[1], b[0], b[1])
        mouth = m(c["mouth"]); eyes = m(c["eyes"])
        # 입이 얼굴 박스 밖으로 튀면(턱 피벗) 눈-입 사이로 당김
        mouth = (0.85 * mouth[0] + 0.15 * eyes[0], 0.9 * mouth[1] + 0.1 * eyes[1] + 0.04 * (face[3] - face[1]))
        bb = c.get("body_box")
        body = None
        if bb:
            a, b = m((bb[0], bb[1])), m((bb[2], bb[3]))
            body = (a[0], a[1], b[0], b[1])
        inside = r_inter(face, rect) > 0.25 * max(1, (face[2] - face[0]) * (face[3] - face[1]))
        mapped[k] = dict(face=face, mouth=mouth, eyes=eyes, body=body, inside=inside, rect=rect)
        if inside:
            blk.faces.append(face)
            if body:
                blk.bodies.append(body)
    return mapped


def tail_target(sp, chars, rect, style):
    """말풍선 꼬리 끝. 화면 밖/O.S. 면 패널 가장자리."""
    if style in ("os", "vo"):
        if sp == "sarko":
            return ("up", ((rect[0] + rect[2]) / 2, rect[1] - 10))
        c = chars.get(sp)
        if c:
            ex, ey = c["eyes"]
            return ("edge", (min(max(ex, rect[0] + 20), rect[2] - 20), min(max(ey, rect[1] + 10), rect[3] - 10)))
        if not chars:   # 범퍼 외경 등 — 건물(화면 중앙)에서 들리는 소리
            return ("edge", ((rect[0] + rect[2]) / 2, rect[1] + 0.5 * (rect[3] - rect[1])))
        return ("edge", (rect[2] + 10, rect[1] + 60))
    c = chars.get(sp)
    if c and c["inside"]:
        return ("mouth", c["mouth"], c["face"])
    if c:
        mx, my = c["mouth"]
        return ("edge", (min(max(mx, rect[0] + 8), rect[2] - 8), min(max(my, rect[1] + 8), rect[3] - 8)))
    if style == "box":
        return None
    return ("edge", (rect[2] - 6, rect[1] + 0.35 * (rect[3] - rect[1])))   # 화면 밖 화자


def place_bubbles(blk, specs, rect, chars, rnd, up_allow=230, order_after=None, side=None):
    placed = []
    prev = order_after
    for si, sp in enumerate(specs):
        remaining = len(specs) - 1 - si
        tgt = tail_target(sp["speaker"], chars, rect, sp["style"])
        w, h = sp["w"], sp["h"]
        best, bestc = None, 1e18
        ystart = int(rect[1] - up_allow)
        yend = int(rect[3] - h * 0.55)
        if sp["style"] == "box":
            ystart = int(rect[1] - h * 0.5); yend = int(rect[1] + 40)
        if sp["style"] == "os" and sp["speaker"] == "sarko":
            ystart = int(rect[1] - h * 0.65); yend = int(rect[1] + 20)
        xmin, xmax = 6, W - 6 - w
        if side == "l":
            xmax = min(xmax, int(rect[2] - w * 0.3))
        elif side == "r":
            xmin = max(xmin, int(rect[0] - w * 0.7))
        for y in range(ystart, max(ystart + 1, yend), 10):
            for x in range(xmin, max(xmin + 1, xmax), 10):
                r = (x, y, x + w, y + h)
                rin = (x + w * 0.1, y + h * 0.1, x + w * 0.9, y + h * 0.9)
                c = 0.0
                for f in blk.faces:
                    c += 60 * r_inter(rin, expand(f, 0.06))
                for bdy in blk.bodies:
                    c += 0.8 * r_inter(rin, bdy)
                for o in blk.taken:
                    c += 200 * r_inter(expand(r, 0.03), o)
                # 다른 패널과 겹치면 안 됨 (블록 안 분할 패널)
                for pr_ in blk.panels:
                    if pr_ is not rect and r_inter(r, pr_) > 0:
                        c += 80 * r_inter(r, pr_)
                # 패널 밖(여백)으로 나가는 면적 — 조금은 괜찮다 (웹툰식 '떠 있는' 말풍선)
                outside = w * h - r_inter(r, rect)
                c += 0.25 * outside
                if y < rect[1] - h * 0.85:
                    c += 6 * (rect[1] - h * 0.85 - y) * w * 0.05
                # 화자 쪽 — 꼬리 길이 적당히
                if tgt is not None and tgt[0] == "up":
                    c += 3 * abs(y + h * 0.45 - rect[1]) * 10 + 0.5 * abs(x + w / 2 - tgt[1][0])
                elif tgt is not None:
                    tx, ty = tgt[1]
                    bx = min(max(tx, x), x + w); by = min(max(ty, y), y + h)
                    dist = math.hypot(tx - bx, ty - by)
                    c += 25 * max(0, dist - 150) + 8 * max(0, 40 - dist) ** 1.3
                    if tgt[0] == "mouth":
                        # 말풍선은 화자 얼굴 위/옆에 — 아래면 감점
                        fy0 = tgt[2][1]
                        if y > fy0:
                            c += 6 * (y - fy0) * 3
                        # 화자 얼굴 옆쪽 정렬 (꼬리가 다른 얼굴을 가로지르지 않게)
                        for f in blk.faces:
                            if f is tgt[2]:
                                continue
                            if seg_hits_rect((x + w / 2, y + h / 2), (tx, ty), expand(f, -0.1)):
                                c += 4000
                    for o in blk.taken:     # 꼬리가 다른 말풍선을 가로지르면 안 됨
                        if seg_hits_rect((x + w / 2, y + h / 2), (tx, ty), expand(o, -0.08)):
                            c += 3000
                else:
                    c += 0.2 * abs(y - rect[1])
                # 읽는 순서: 앞 말풍선보다 아래/오른쪽
                if prev is not None:
                    pyc = prev[1] + (prev[3] - prev[1]) * 0.5
                    if y + h * 0.15 < pyc:
                        c += 300000 + 400 * (pyc - y)
                if remaining > 0:    # 뒤에 말풍선이 더 있으면 위쪽을 선호 (읽는 순서 공간 확보)
                    c += 25 * remaining * (y - (rect[1] - up_allow))
                c += 0.05 * (y - rect[1])
                if c < bestc:
                    bestc, best = c, r
        x, y = best[0], best[1]
        b = dict(sp, x=x, y=y)
        if tgt is not None and tgt[0] == "up":
            b["tip"] = (x + w * 0.62, y - 46)
        elif tgt is not None:
            tx, ty = tgt[1]
            cx, cy = x + w / 2, y + h / 2
            dx, dy = tx - cx, ty - cy
            L = math.hypot(dx, dy) or 1
            # 몸통 가장자리까지 거리 (타원 근사)
            ex = (w / 2) * (h / 2) / math.sqrt(((h / 2) * dx / L) ** 2 + ((w / 2) * dy / L) ** 2 + 1e-9)
            if tgt[0] == "mouth":
                face = tgt[2]
                stop = 0.30 * (face[3] - face[1])
                reach = max(ex + 22, min(L - stop, ex + 110))
            else:
                reach = max(ex + 18, min(L, ex + 70))
            b["tip"] = (cx + dx / L * reach, cy + dy / L * reach)
        else:
            b["tip"] = None
        blk.items.append(("bubble", b))
        blk.taken.append(best)
        placed.append(best)
        prev = best
    return prev


def seg_hits_rect(a, b, r):
    for i in range(1, 12):
        f = i / 12
        x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        if r[0] <= x <= r[2] and r[1] <= y <= r[3]:
            return True
    return False


def place_sfx(blk, m, rect, rnd, big=False, top=False):
    size = 74 if m["pri"] >= 3 else 56
    if big:
        size = int(size * 1.35)
    if m["style"] == "small":
        size = 44
    rot = rnd.uniform(-14, 14)
    im = sfx_image(m["text"], m["style"], size, rot, rnd)
    if im is None:
        return
    w, h = im.size
    if w > rect[2] - rect[0] + 60:
        s = (rect[2] - rect[0] + 60) / w
        im = im.resize((int(w * s), int(h * s)), Image.LANCZOS); w, h = im.size
    best, bestc = None, 1e18
    ys = range(int(rect[1] - h * 0.4), int(rect[3] - h * 0.6), 12)
    for y in ys:
        for x in range(int(max(0, rect[0] - w * 0.25)), int(min(W - w, rect[2] - w * 0.75)) + 1, 12):
            r = (x, y, x + w, y + h)
            rin = expand(r, -0.15)
            c = 0.0
            for f in blk.faces:
                c += 40 * r_inter(rin, expand(f, 0.03))
            for o in blk.taken:
                c += 60 * r_inter(rin, o)
            c += 0.5 * (w * h - r_inter(r, rect))
            if top:
                c += 2 * (y - rect[1]) * w * 0.05
            c += rnd.random() * 50
            if c < bestc:
                bestc, best = c, r
    if best is None:
        best = (rect[0], rect[1], rect[0] + w, rect[1] + h)
    blk.items.append(("sfx", im, (int(best[0]), int(best[1]))))
    blk.taken.append(expand(best, -0.12))


def sweat_drop(blk, face, rnd):
    x = face[2] - (face[2] - face[0]) * 0.05; y = face[1] + (face[3] - face[1]) * 0.05
    s = max(26, min(46, (face[3] - face[1]) * 0.28))
    blk.items.append(("drop", (x, y, s)))


def draw_drop(canvas, x, y, s):
    SS = 3
    im = Image.new("RGBA", (int(s * 1.4 * SS), int(s * 2.0 * SS)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W_, H_ = im.size
    pts = []
    for i in range(60):
        a = 2 * math.pi * i / 60
        r = 0.42 * W_
        cy = H_ * 0.64
        px = W_ / 2 + r * math.sin(a) * (1 - 0.0)
        py = cy - r * math.cos(a)
        if math.cos(a) > 0.2:  # 위쪽 → 뾰족
            k = (math.cos(a) - 0.2) / 0.8
            px = W_ / 2 + (px - W_ / 2) * (1 - k)
            py = cy - r - (H_ * 0.58 - r) * k
        pts.append((px, py))
    d.polygon(pts, fill=(20, 20, 20, 255))
    inner = [(W_ / 2 + (px - W_ / 2) * 0.8, H_ * 0.64 + (py - H_ * 0.64) * 0.83 + 2 * SS) for px, py in pts]
    d.polygon(inner, fill=(140, 205, 245, 255))
    d.ellipse((W_ * 0.38, H_ * 0.58, W_ * 0.5, H_ * 0.72), fill=(255, 255, 255, 230))
    im = im.resize((int(W_ / SS), int(H_ / SS)), Image.LANCZOS).rotate(-18, expand=True, resample=Image.BICUBIC)
    canvas.paste(im, (int(x), int(y)), im)


def focus_lines(img, center, rnd, n=110, inner=0.62, color=(20, 20, 20)):
    """집중선 — 패널 가장자리에서 안쪽으로."""
    w, h = img.size
    SS = 2
    ov = Image.new("L", (w * SS, h * SS), 0)
    d = ImageDraw.Draw(ov)
    cx, cy = center[0] * SS, center[1] * SS
    R = math.hypot(w, h) * SS
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        rin = rnd.uniform(inner, inner + 0.25) * 0.5 * math.hypot(w, h) * SS
        wd = rnd.uniform(0.004, 0.012)
        p0 = (cx + R * math.cos(a - wd), cy + R * math.sin(a - wd))
        p1 = (cx + R * math.cos(a + wd), cy + R * math.sin(a + wd))
        p2 = (cx + rin * math.cos(a), cy + rin * math.sin(a))
        d.polygon([p0, p1, p2], fill=200)
    ov = ov.resize((w, h), Image.LANCZOS)
    img.paste(Image.new("RGB", (w, h), color), (0, 0), ov)
    return img


# ---------------------------------------------------------------- 타이틀 / 엔딩
def header_block(tl, ep, bg=None):
    blk = Block("header")
    H = 760
    im = Image.new("RGB", (W, H), (255, 244, 214))
    if bg is not None:
        fw, fh = bg.size
        ch = fw * H / W
        y0 = max(0, min(fh - ch, fh * 0.30))
        sub = bg.crop((0, int(y0), fw, int(y0 + ch))).resize((W, H), Image.LANCZOS)
        sub = ImageEnhance.Brightness(sub).enhance(0.55)
        im = sub
    d = ImageDraw.Draw(im)
    # 벌집 패턴
    rnd = random.Random(ep)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    r = 34
    for row in range(0, int(H / (r * 1.5)) + 2):
        for col in range(0, int(W / (r * 1.73)) + 2):
            cx = col * r * 1.732 + (r * 0.866 if row % 2 else 0); cy = row * r * 1.5
            if rnd.random() < 0.35:
                pts = [(cx + r * math.cos(math.pi / 6 + k * math.pi / 3), cy + r * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]
                do.polygon(pts, outline=(255, 200, 60, 90), width=3)
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im)
    logo = "허니 & 아델"
    size = 118
    tw = text_w(logo, FONTS["title"], size)
    x = (W - tw) / 2; y = 300
    draw_runs(d, x + 6, y + 8, logo, FONTS["title"], size, (40, 25, 10), stroke=14, stroke_fill=(40, 25, 10))
    draw_runs(d, x, y, logo, FONTS["title"], size, (255, 196, 40), stroke=12, stroke_fill=(30, 20, 10))
    draw_runs(d, x, y, logo, FONTS["title"], size, (255, 214, 70), stroke=4, stroke_fill=(255, 255, 255))
    ko = tl.get("title_ko") or f"{ep}화"
    s2 = 54
    tw = text_w(ko, FONTS["sub"], s2)
    draw_runs(d, (W - tw) / 2, 410, ko, FONTS["sub"], s2, (255, 255, 255), stroke=7, stroke_fill=(30, 20, 10))
    en = tl.get("title", "")
    if en:
        s3 = 30
        tw = text_w(en, FONTS["narr"], s3)
        draw_runs(d, (W - tw) / 2, 470, en, FONTS["narr"], s3, (255, 236, 190), stroke=3, stroke_fill=(30, 20, 10))
    blk.items.append(("img", im, (0, 0), False))
    blk.panels.append((0, 0, W, H))
    blk.gap_before = 0
    return blk


def end_block():
    blk = Block("end")
    H = 420
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    t = "다음 화에 계속"
    s = 64
    tw = text_w(t, FONTS["title"], s)
    draw_runs(d, (W - tw) / 2, 210, t, FONTS["title"], s, (255, 200, 50), stroke=8, stroke_fill=(30, 20, 10))
    t2 = "허니 & 아델"
    tw = text_w(t2, FONTS["sub"], 30)
    draw_runs(d, (W - tw) / 2, 290, t2, FONTS["sub"], 30, (120, 100, 70))
    blk.items.append(("img", im, (0, 0), False))
    blk.panels.append((0, 0, W, H))
    blk.gap_before = 120
    return blk


# ---------------------------------------------------------------- 패널 → 블록
def choose_shape(p, i, panels, pr):
    k = p["kind"]
    if k == "titlecard" or p.get("bumper"):
        return "establish"
    if k == "action":
        return "action"
    if k == "reaction":
        return "reaction"
    if k == "silence":
        return "silence"
    styles = [bubble_style(l) for l in p["lines"]]
    nlines = len(p["lines"])
    if p["emph"] == 2:
        return "big" if i % 2 == 0 else "tall"
    if p["scene_start"]:
        return "wide"
    if p["emph"] == 1:
        return "close" if nlines == 1 else "std"
    if "shout" in styles and nlines == 1:
        return "tall" if p["lines"][0]["dur"] > 1.4 else "close"
    if nlines == 1 and p["lines"][0]["dur"] < 1.2:
        return "close"
    return "std" if nlines >= 2 else ("wide" if i % 3 == 0 else "std")


def build_block(p, i, panels, frames, probes, rnd, side_state, bands_fn=None):
    shape = p["shape"]
    pw, ph, border, align = SHAPES[shape]
    blk = Block(p["kind"])
    if align == "b":
        x0 = 0
    elif align == "c":
        x0 = (W - pw) // 2
    elif align == "lr":
        side_state[0] = "r" if side_state[0] == "l" else "l"
        x0 = 40 if side_state[0] == "l" else W - 40 - pw
    else:
        x0 = 40
    if shape == "half":
        return build_split(p, frames, probes, rnd, bands_fn)
    img = frames.get(p["id"])
    pr = probes.get(p["id"])
    rect = (x0, 0, x0 + pw, ph)
    if img is None:
        img = Image.new("RGB", (540, 960), (200, 200, 200))
    fw, fh = img.size
    crop = choose_crop(p, pr, shape, fw, fh, bands_fn(p) if bands_fn else None)
    p["crop"] = [round(v, 4) for v in crop]
    if p.get("emph", 0) >= 1 or any(bubble_style(l) == "shout" for l in p["lines"]):
        pass
    chars = place_panel(blk, img, crop, rect, border, pr)
    # 연출 효과
    shouty = any(bubble_style(l) == "shout" for l in p["lines"])
    if shouty and shape in ("tall", "close", "big"):
        spk = next((l["speaker"] for l in p["lines"] if bubble_style(l) == "shout"), None)
        c = chars.get(spk)
        if c:
            it = blk.items[0]
            fx = (c["eyes"][0] - rect[0], c["eyes"][1] - rect[1])
            focus_lines(it[1], fx, rnd, n=90, inner=0.55)
    if p["kind"] == "reaction":
        lst = [k for k in chars if k != (p.get("after") or {}).get("speaker") and chars[k]["inside"]]
        for k in lst[:1]:
            sweat_drop(blk, chars[k]["face"], rnd)
    # 말풍선
    specs = [bubble_spec(l, p["emph"] if l is p["lines"][-1] else 0) for l in p["lines"]]
    if p["kind"] == "silence" or p["kind"] == "reaction":
        who = p.get("focus", [None])[0]
        if who and who in chars and chars[who]["inside"]:
            specs = [dict(style="whisper", font=FONTS["adele"], size=30, lines=["……"], lh=36, tw=40, th=36,
                          w=96, h=68, speaker=who, text="……", id="dots")]
    if p["kind"] == "titlecard":
        pass
    up = 230 if shape not in ("big", "action", "establish") else 120
    side = None
    if align == "lr":
        side = side_state[0]
    place_bubbles(blk, specs, rect, chars, rnd, up_allow=up, side=side)
    for m in p["sfx"]:
        top = any(l["speaker"] == "sarko" for l in p["lines"]) and m["name"] == "thud"
        place_sfx(blk, m, rect, rnd, big=shape in ("action", "big"), top=top)
    return blk


def build_split(p, frames, probes, rnd, bands_fn):
    blk = Block("split")
    pw, ph = SHAPES["half"][0], SHAPES["half"][1]
    rects = [(24, 0, 24 + pw, ph), (W - 24 - pw, 70, W - 24, 70 + ph)]
    prev = None
    for j, l in enumerate(p["lines"][:2]):
        key = f"{p['id']}_{j}"
        img = frames.get(key) or frames.get(p["id"])
        pr = probes.get(key) or probes.get(p["id"])
        q = dict(p, lines=[l], kind="dialog")
        if img is None:
            img = Image.new("RGB", (540, 960), (200, 200, 200))
        fw, fh = img.size
        crop = choose_crop(q, pr, "half", fw, fh, bands_fn(p) if bands_fn else None)
        chars = place_panel(blk, img, crop, rects[j], True, pr)
        specs = [bubble_spec(l, p["emph"] if l is p["lines"][-1] else 0, scale=0.92)]
        prev = place_bubbles(blk, specs, rects[j], chars, rnd, up_allow=200, order_after=None,
                             side="l" if j == 0 else "r")
    for m in p["sfx"]:
        j = 0 if len(p["lines"]) < 2 or m["t0"] < p["lines"][1]["start"] - 0.2 else 1
        place_sfx(blk, m, rects[j], rnd)
    return blk


def render_block(blk, rnd):
    # 범위
    xs0, ys0, ys1 = [0], [0], [0]
    for it in blk.items:
        if it[0] == "img":
            ys0.append(it[2][1]); ys1.append(it[2][1] + it[1].height)
        elif it[0] == "bubble":
            b = it[1]
            ys0.append(b["y"] - 8); ys1.append(b["y"] + b["h"] + 8)
            if b.get("tip"):
                ys0.append(b["tip"][1] - 4); ys1.append(b["tip"][1] + 4)
        elif it[0] == "sfx":
            ys0.append(it[2][1]); ys1.append(it[2][1] + it[1].height)
    top, bot = int(min(ys0)), int(max(ys1))
    H = bot - top
    can = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(can)
    for it in blk.items:
        if it[0] == "img":
            im, (x, y), border = it[1], it[2], it[3]
            can.paste(im, (x, y - top))
            if border:
                d.rectangle((x - 2, y - top - 2, x + im.width + 1, y - top + im.height + 1), outline=(15, 15, 15), width=5)
    for it in blk.items:
        if it[0] == "drop":
            x, y, s = it[1]
            draw_drop(can, x, y - top, s)
    for it in blk.items:
        if it[0] == "sfx":
            im, (x, y) = it[1], it[2]
            can.paste(im, (x, y - top), im)
    for it in blk.items:
        if it[0] == "bubble":
            b = dict(it[1]); b["y"] -= top
            if b.get("tip"):
                b["tip"] = (b["tip"][0], b["tip"][1] - top)
            draw_bubble(can, b, rnd)
    return can


def titlecard_block(p, tl, frames, probes, rnd):
    blk = Block("titlecard")
    img = frames.get(p["id"]) or Image.new("RGB", (540, 960), (90, 80, 70))
    pw, ph = SHAPES["establish"][:2]
    rect = (0, 0, pw, ph)
    fw, fh = img.size
    crop = choose_crop(p, None, "establish", fw, fh)
    crop = (0, 0.18, 1, 0.18 + (fw / (pw / ph)) / fh)
    place_panel(blk, img, crop, rect, False, None)
    im = blk.items[0][1]
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    do = ImageDraw.Draw(ov)
    do.rectangle((0, ph * 0.30, pw, ph * 0.72), fill=(20, 14, 8, 150))
    im2 = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im2)
    en = tl.get("title", "")
    ko = tl.get("title_ko", "")
    if en:
        s = 34
        tw = text_w(en, FONTS["narr"], s)
        draw_runs(d, (pw - tw) / 2, ph * 0.43, en, FONTS["narr"], s, (255, 236, 190), stroke=2, stroke_fill=(20, 14, 8))
    if ko:
        s = 64
        tw = text_w(ko, FONTS["title"], s)
        draw_runs(d, (pw - tw) / 2, ph * 0.60, ko, FONTS["title"], s, (255, 205, 60), stroke=6, stroke_fill=(20, 14, 8))
    blk.items[0] = ("img", im2, blk.items[0][2], False)
    # V.O. — 허니가 제목을 읽어 버린다 / 아델 O.S.
    specs = []
    for l in p["lines"]:
        s = bubble_spec(l)
        specs.append(s)
    chars = {}
    prev = None
    for k, s in enumerate(specs):
        tgt_rect = rect
        # 화면 밖 화자: 꼬리를 좌/우 가장자리로
        b_side = (rect[0] + 30, rect[3] - 40) if k == 0 else (rect[2] - 30, rect[3] - 40)
        w, h = s["w"], s["h"]
        x = 40 if k == 0 else W - 40 - w
        y = ph * (0.74 if k == 0 else 0.80) if True else 0
        y = int(min(y, ph - h * 0.4))
        y = int(ph * 0.745) if k == 0 else int(ph * 0.80)
        b = dict(s, x=x, y=y - h // 2, tip=(W / 2 + (-40 if k == 0 else 40), ph * 0.97))
        blk.items.append(("bubble", b))
    blk.gap_before = 120
    return blk


# =====================================================================================================  MAIN
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", type=int, default=1)
    ap.add_argument("--src", choices=["render", "video", "frames"], default="render")
    ap.add_argument("--frames-dir", default=None,
                    help="frames 모드: 엔진 렌더 출력 폴더 (기본 build/epN/cuts, 안에 {cut}/{frame:04d}.png)")
    ap.add_argument("--stage", default="all")
    ap.add_argument("--pct", type=int, default=60)
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--fur", type=float, default=0.0)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--python", default=DEFAULT_PY)
    ap.add_argument("--work", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--video", default=None)
    ap.add_argument("--seg", type=int, default=1280)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--sub-top", type=float, default=0.735,
                    help="영상 모드: 번인 자막 띠 시작(프레임 높이 비율). 자막 없는 영상이면 1.0")
    ap.add_argument("--cue-bottom", type=float, default=0.11,
                    help="영상 모드: 웃음 큐 자막(위쪽) 띠 끝. 자막 없는 영상이면 0")
    args = ap.parse_args()
    ep = args.ep
    work = args.work or DEFAULT_WORK.format(ep=ep)
    out = args.out or f"{OUT_ROOT}/ep{ep}"
    os.makedirs(work, exist_ok=True); os.makedirs(out, exist_ok=True)
    tl_path = f"{BUILD}/ep{ep}/timeline.json"
    if not os.path.exists(tl_path) or args.stage in ("all", "plan"):
        subprocess.run([args.python, os.path.join(HERE, "engine.py"), "--", f"ep={ep}", "timeline_only=1"], cwd=HERE,
                       check=True, stdout=subprocess.DEVNULL)
    tl = load_inputs(ep)
    stages = ["plan", "probe", "frames", "compose"] if args.stage == "all" else args.stage.split(",")
    plan_path = f"{work}/plan.json"
    probe_path = f"{work}/probe_cands.json"
    chosen_path = f"{work}/chosen.json"

    if "plan" in stages or not os.path.exists(plan_path):
        panels = plan(tl, ep)
        json.dump(panels, open(plan_path, "w"), ensure_ascii=False, indent=1)
        kinds = {}
        for p in panels:
            kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
        print(f"plan: {len(panels)} panels {kinds}")
    panels = json.load(open(plan_path))
    if stages == ["plan"]:
        return

    # ---------- probe: 후보 시각 → 최고 점수
    exterior_cut = next((c["id"] for c in tl["cuts"] if any(
        p.get("bumper") and p["cut"] == c["id"] for p in panels)), None)
    if "probe" in stages or not os.path.exists(chosen_path):
        shots = []
        for p in panels:
            if p["kind"] == "titlecard":
                if exterior_cut:
                    shots.append(dict(key=f"{p['id']}@0", cut=exterior_cut, t=qt(0.6, 1.4), pid=p["id"]))
                continue
            for j, t in enumerate(candidates(p, tl)):
                shots.append(dict(key=f"{p['id']}@{j}", cut=p["cut"], t=t, pid=p["id"]))
            if p["kind"] == "dialog" and len(p["lines"]) == 2:
                c = next(k for k in tl["cuts"] if k["id"] == p["cut"])
                for j, l in enumerate(p["lines"]):
                    for f in (0.55, 0.3, 0.85):
                        t = qt(min(max(l["start"] + f * l["dur"] - c["start"], 0.05), c["dur"] - 0.05), c["dur"])
                        shots.append(dict(key=f"{p['id']}_{j}@{f}", cut=p["cut"], t=t, pid=p["id"]))
        t0 = time.time()
        pr = run_probe(args, ep, [dict(key=s["key"], cut=s["cut"], t=s["t"]) for s in shots], False, None, probe_path)
        print(f"probe: {len(shots)} candidates in {time.time() - t0:.0f}s")
        chosen = {}
        for p in panels:
            cands = [s for s in shots if s["pid"] == p["id"] and "_" not in s["key"].split("@")[0]]
            best = max(cands, key=lambda s: score_cand(p, pr[s["key"]]) - 0.15 * cands.index(s)) if cands else None
            if best:
                chosen[p["id"]] = dict(cut=best["cut"], t=best["t"], probe=pr[best["key"]], score=score_cand(p, pr[best["key"]]))
            # 두 화자 핑퐁이 한 프레임에 안 잡히면 좌우 분할
            if p["kind"] == "dialog" and len(p["lines"]) == 2 and best:
                sps = {l["speaker"] for l in p["lines"]}
                vis = {k for k, v in pr[best["key"]]["chars"].items() if v["visible"] and 0.05 < v["eyes"][0] < 0.95}
                if len(sps) == 2 and not sps <= vis and not any(is_offscreen(l) for l in p["lines"]):
                    for j, l in enumerate(p["lines"]):
                        sub = dict(p, lines=[l])
                        cs = [s for s in shots if s["key"].startswith(f"{p['id']}_{j}@")]
                        bb = max(cs, key=lambda s: score_cand(sub, pr[s["key"]]))
                        chosen[f"{p['id']}_{j}"] = dict(cut=bb["cut"], t=bb["t"], probe=pr[bb["key"]],
                                                        score=score_cand(sub, pr[bb["key"]]))
                    chosen[p["id"]]["split"] = True
        json.dump(chosen, open(chosen_path, "w"), ensure_ascii=False, indent=1)
    chosen = json.load(open(chosen_path))

    # ---------- frames
    fdir = f"{work}/frames_{args.src}"
    if args.src == "frames":     # 원본 프레임엔 자막이 없다 → 크롭 제약 없음
        args.sub_top, args.cue_bottom = 1.0, 0.0
    if args.src == "render":
        fdir = f"{work}/frames_render_{args.pct}_{args.samples}"
    shots = [dict(key=k, cut=v["cut"], t=v["t"]) for k, v in chosen.items()]
    if "frames" in stages:
        if args.src == "render":
            t0 = time.time()
            # 같은 컷·시각은 한 번만 렌더 → 키별 심링크
            uniq = {}
            for s in shots:
                uniq.setdefault((s["cut"], s["t"]), s["key"])
            todo = [dict(key=f"{c}_{int(round(t * FPS)):04d}", cut=c, t=t) for (c, t) in uniq]
            run_probe(args, ep, todo, True, fdir, f"{work}/probe_render.json")
            for s in shots:
                src = f"{fdir}/{s['cut']}_{int(round(s['t'] * FPS)):04d}.png"
                dst = f"{fdir}/{s['key']}.png"
                if os.path.lexists(dst):
                    os.remove(dst)
                os.symlink(src, dst)
            print(f"frames: rendered {len(todo)} stills in {time.time() - t0:.0f}s")
        elif args.src == "frames":
            src_root = args.frames_dir or f"{BUILD}/ep{ep}/cuts"
            os.makedirs(fdir, exist_ok=True)
            miss = []
            for s in shots:
                f = int(round(s["t"] * FPS))
                src = f"{src_root}/{s['cut']}/{f:04d}.png"
                if not os.path.exists(src):     # 혹시 없으면 같은 컷의 가장 가까운 프레임
                    have = sorted(int(x[:4]) for x in os.listdir(f"{src_root}/{s['cut']}")
                                  if re.match(r"\d{4}\.png$", x)) if os.path.isdir(f"{src_root}/{s['cut']}") else []
                    if not have:
                        miss.append(s["key"]); continue
                    src = f"{src_root}/{s['cut']}/{min(have, key=lambda g: abs(g - f)):04d}.png"
                    miss.append(f"{s['key']}~{os.path.basename(src)}")
                dst = f"{fdir}/{s['key']}.png"
                if os.path.lexists(dst):
                    os.remove(dst)
                os.symlink(os.path.abspath(src), dst)
            print(f"frames: linked {len(shots)} from {src_root}" + (f" (missing/approx: {miss})" if miss else ""))
        else:
            video = args.video or VIDEO.format(ep=ep)
            grab_video(ep, tl, shots, fdir, video)
            print(f"frames: grabbed {len(shots)} from {video}")

    if "compose" not in stages:
        return
    frames, probes = {}, {}
    for k, v in chosen.items():
        f = f"{fdir}/{k}.png"
        if os.path.exists(f):
            frames[k] = prep_frame(Image.open(f))
        probes[k] = v["probe"]
    rnd = random.Random(args.seed)
    blocks = []
    hdr_bg = None
    tc = next((p for p in panels if p["kind"] == "titlecard"), None)
    blocks.append(header_block(tl, ep, None))
    side_state = ["r"]
    cues = tl["cues"]

    def bands_fn(p):
        if args.src != "video":
            return None
        T = video_time(tl, p["cut"], chosen.get(p["id"], {}).get("t", 0))
        lo = args.cue_bottom if any(q[0] <= T <= q[0] + q[2] for q in cues if len(q) > 2) else 0.0
        if lo <= 0 and args.sub_top >= 1.0:
            return None
        return (lo, args.sub_top)

    for i, p in enumerate(panels):
        ch = chosen.get(p["id"], {})
        if ch.get("split"):
            p["shape"] = "half"
        else:
            p["shape"] = choose_shape(p, i, panels, ch.get("probe"))
            # 화자들 얼굴이 세로로 멀리 떨어져 있으면 세로로 긴 패널
            vis = {k: v for k, v in (ch.get("probe") or {}).get("chars", {}).items() if v["visible"]}
            sp = [k for k in {l["speaker"] for l in p["lines"]} if k in vis]
            if p["shape"] in ("std", "wide", "close") and len(sp) >= 2:
                rs = [face_rect(vis[k]) for k in sp]
                uh = (max(r[3] for r in rs) - min(r[1] for r in rs)) * 16 / 9
                pw_, ph_ = SHAPES[p["shape"]][:2]
                if uh * 1.4 > ph_ / pw_:
                    p["shape"] = "tall"
        if p["kind"] in ("reaction", "silence"):
            after = p.get("after") or {}
            vis = [k for k, v in (ch.get("probe") or {}).get("chars", {}).items() if v["visible"]]
            if p["kind"] == "silence":
                p["focus"] = (["honey"] if "honey" in vis else [k for k in vis if k != after.get("speaker")]) or vis
            else:
                p["focus"] = [k for k in vis if k != after.get("speaker")] or vis
        if p["kind"] == "reaction" and not p["sfx"] and set(p["focus"]) <= {(p.get("after") or {}).get("speaker")}:
            continue     # 리액션할 사람이 화자뿐 → 펀치 패널로 충분
        if p["kind"] == "titlecard":
            blk = titlecard_block(p, tl, frames, probes, rnd)
        else:
            blk = build_block(p, i, panels, frames, probes, rnd, side_state, bands_fn if args.src == "video" else None)
        if p.get("scene_start") and i > 0:
            blk.gap_before = 150
        if p["emph"] == 2:
            blk.gap_before = max(blk.gap_before, 110)
        if p["kind"] in ("reaction", "silence"):
            blk.gap_before = 40
        blocks.append(blk)
    blocks.append(end_block())

    imgs = []
    for blk in blocks:
        imgs.append((blk.gap_before, render_block(blk, rnd)))
    H = sum(g + im.height for g, im in imgs) + 80
    full = Image.new("RGB", (W, H), (255, 255, 255))
    y = 0
    for g, im in imgs:
        y += g
        full.paste(im, (0, y)); y += im.height
    full = full.crop((0, 0, W, y + 80))
    # 슬라이스 (여백 줄에서 자르기)
    for f in os.listdir(out):
        if re.match(r"\d{3}\.jpg$", f):
            os.remove(os.path.join(out, f))
    import numpy as np
    arr = np.asarray(full.convert("L"))
    white = (arr.min(axis=1) > 245)
    cuts_y = [0]
    while cuts_y[-1] + args.seg + 500 < full.height:
        target = cuts_y[-1] + args.seg
        best = target
        for dy in range(0, 260):
            for cand in (target - dy, target + dy):
                if cuts_y[-1] + 600 < cand < full.height and white[cand]:
                    best = cand; break
            else:
                continue
            break
        cuts_y.append(best)
    cuts_y.append(full.height)
    names = []
    for k in range(len(cuts_y) - 1):
        seg = full.crop((0, cuts_y[k], W, cuts_y[k + 1]))
        n = f"{k + 1:03d}.jpg"
        seg.save(os.path.join(out, n), quality=92)
        names.append(n)
    full.save(os.path.join(out, f"ep{ep}_full.jpg"), quality=90)
    html = ["<!DOCTYPE html><html lang='ko'><head><meta charset='utf-8'>",
            "<meta name='viewport' content='width=device-width,initial-scale=1'>",
            f"<title>허니 &amp; 아델 — {tl.get('title_ko', '')}</title>",
            "<style>body{margin:0;background:#2b2b2b}main{max-width:800px;margin:0 auto;background:#fff}"
            "img{display:block;width:100%;height:auto;margin:0}</style></head><body><main>"]
    html += [f"<img src='{n}' alt=''>" for n in names]
    html += ["</main></body></html>"]
    open(os.path.join(out, "index.html"), "w").write("\n".join(html))
    json.dump([dict(id=p["id"], kind=p["kind"], shape=p.get("shape"), cut=p["cut"], t=chosen.get(p["id"], {}).get("t"),
                    video_t=(video_time(tl, p["cut"], chosen[p["id"]]["t"]) if p["cut"] and p["id"] in chosen else None),
                    lines=[l["id"] for l in p["lines"]], sfx=[m["text"] for m in p["sfx"]], crop=p.get("crop"))
               for p in panels], open(os.path.join(out, "panels.json"), "w"), ensure_ascii=False, indent=1)
    print(f"compose: {len(panels)} panels → {len(names)} segments, {full.height}px → {out}")


if __name__ == "__main__":
    main()
