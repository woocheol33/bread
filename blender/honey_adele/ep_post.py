"""에피소드 후반작업: build/epN/timeline.json → 오디오 믹스 + ASS 자막 + 타이틀 카드 + MP4.

python ep_post.py N [out.mp4]
"""
import json, math, os, subprocess, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ep1_post as P   # 웃음/박수/효과음/테마 합성 함수 재사용
from ep1_post import SR, bp, lp, hp, env, room, laugh, applause, ooh, door_slam, wood_crack, creak, squawk, peck, thud, \
    flap_sfx, buzz, chew, slide_down, step, theme_sting

rng = np.random.default_rng(5)
FPS = 24


def aww(dur=1.6, seed=3):
    r = np.random.default_rng(seed + 77)
    n = int(dur * SR); out = np.zeros(n); t = np.arange(n) / SR
    for i in range(40):
        f0 = r.uniform(170, 300) * (1.12 - 0.3 * t / dur)
        src = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / SR)) + 0.3 * r.standard_normal(n)
        out += bp(src, 650, 1000) + 0.6 * bp(src, 1100, 1500)
    out *= np.minimum(1, t / 0.15) * np.clip(1 - t / dur, 0, 1) ** 0.8
    out = room(out, 0.4)
    return out / (np.max(np.abs(out)) + 1e-9) * 0.33


def whoo(dur=1.6, seed=4):
    r = np.random.default_rng(seed + 91)
    n = int(dur * SR); t = np.arange(n) / SR
    out = applause(max(dur, 1.6), 0.7, seed)[:n] * 0.8
    if len(out) < n: out = np.pad(out, (0, n - len(out)))
    for i in range(8):
        a = r.uniform(0, dur * 0.4); L = min(n, int(SR * r.uniform(0.5, 0.9)))
        tt = np.arange(L) / SR; f = r.uniform(260, 420) * (1 + 0.35 * np.minimum(1, tt / 0.25))
        v = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.2 * r.standard_normal(L)) * np.clip(np.sin(np.pi * tt / tt[-1]), 0, 1) ** 0.7
        v = bp(v, 250, 1200); i0 = int(a * SR); m = min(L, n - i0)
        out[i0:i0 + m] += v[:m] * 0.15
    out = np.nan_to_num(out)
    return out / (np.max(np.abs(out)) + 1e-9) * 0.45


def N(n):
    return rng.standard_normal(int(n))


# ---------------------------------------------------------------- 추가 효과음
def click(f=3000, d=0.004, g=0.8):
    n = int(0.05 * SR)
    return bp(N(n), f * 0.6, min(f * 1.6, 20000)) * env(n, 0.0002, d) * g


def lock_click():
    out = np.zeros(int(0.35 * SR))
    for t, f in ((0.0, 2500), (0.12, 3500), (0.2, 1800)):
        c = click(f); a = int(t * SR); out[a:a + len(c)] += c
    return out


def pebble_clatter(dur=1.4, n_hits=26):
    out = np.zeros(int(dur * SR))
    for i in range(n_hits):
        t = (i / n_hits) ** 1.6 * (dur - 0.1)
        c = click(rng.uniform(1800, 4500), rng.uniform(0.004, 0.012), rng.uniform(0.3, 0.9))
        a = int(t * SR); out[a:a + len(c)] += c
    return room(out, 0.2)


def stamp():
    n = int(0.3 * SR)
    x = lp(N(n), 300, 4) * env(n, 0.001, 0.04) * 4
    c = click(2200, 0.003, 0.5); x[:len(c)] += c
    return x * 0.8


def rip(dur=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    s = bp(N(n), 1500, 7000) * (0.5 + 0.5 * (np.sin(2 * np.pi * 70 * t) > 0)) * np.sin(np.pi * t / dur)
    return s * 0.6


def gulp():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 300 - 180 * t / 0.35
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.01, 0.12) * 0.6 + lp(N(n), 300) * env(n, 0.001, 0.05) * 0.5


def snore(dur=3.0):
    n = int(dur * SR); t = np.arange(n) / SR
    cyc = np.maximum(0, np.sin(2 * np.pi * t / 1.6)) ** 2
    f0 = 70 + 10 * np.sin(2 * np.pi * 30 * t)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / SR)) * 0.4 + 0.6 * N(n)
    return lp(s, 900) * cyc * 0.35


def fart():
    n = int(1.1 * SR); t = np.arange(n) / SR
    f0 = 95 + 25 * np.sin(2 * np.pi * 3 * t) - 30 * t
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / SR)) + 0.5 * N(n)
    s = lp(s, 700) * (1 + 0.6 * np.sin(2 * np.pi * 17 * t)) * np.minimum(1, t / 0.03) * np.clip((1.1 - t) / 0.3, 0, 1)
    return room(s * 0.5, 0.15)


def whoosh(dur=0.45):
    n = int(dur * SR); t = np.arange(n) / SR
    return lp(N(n), 1800) * np.sin(np.pi * t / dur) ** 2 * 0.9


def splash():
    n = int(0.8 * SR)
    return room(bp(N(n), 400, 6000) * env(n, 0.005, 0.15) * 0.9, 0.3)


def bricks():
    out = np.zeros(int(1.4 * SR))
    for i in range(22):
        a = int(rng.uniform(0, 1.1) * SR); L = int(0.09 * SR)
        out[a:a + L] += (bp(N(L), 300, 2500) * env(L, 0.001, 0.02) + lp(N(L), 200) * env(L, 0.001, 0.03) * 2) * rng.uniform(0.3, 1)
    return room(out, 0.3) * 0.8


def window_slide():
    n = int(0.8 * SR); t = np.arange(n) / SR
    s = bp(N(n), 500, 2500) * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * t)) * np.sin(np.pi * t / 0.8)
    return s * 0.4 + np.concatenate([np.zeros(n - int(0.1 * SR)), thud()[: int(0.1 * SR)] * 0.5])


def scrub(dur=1.5):
    n = int(dur * SR); t = np.arange(n) / SR
    m = np.abs(np.sin(2 * np.pi * 4 * t))
    return (bp(N(n), 1500, 6000) * 0.3 + bp(N(n), 300, 900) * 0.3) * m * np.sin(np.pi * t / dur) * 0.7


def fridge_open():
    n = int(1.0 * SR); t = np.arange(n) / SR
    pop = bp(N(n), 200, 2000) * env(n, 0.001, 0.03) * 0.8
    hum = np.sin(2 * np.pi * 60 * t) * 0.05 + lp(N(n), 300) * 0.04
    return pop + hum * np.minimum(1, t / 0.2)


def sniff():
    out = np.zeros(int(0.6 * SR))
    for k in range(3):
        L = int(0.1 * SR); a = int(k * 0.15 * SR)
        out[a:a + L] += bp(N(L), 2000, 7000) * np.sin(np.pi * np.arange(L) / L) * 0.4
    return out


def slurp(dur=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 600 + 400 * np.sin(2 * np.pi * 3 * t)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.15 + bp(N(n), 1000, 5000) * 0.2 * (np.sin(2 * np.pi * 9 * t) > 0)
    return s * np.sin(np.pi * t / dur)


def metal_slide(dur=1.6):
    n = int(dur * SR); t = np.arange(n) / SR
    s = bp(N(n), 600, 3000) * 0.4 + sum(np.sin(2 * np.pi * f * t) * 0.03 for f in (1230, 2470, 3710))
    return s * np.minimum(1, t / 0.05) * np.clip((dur - t) / 0.2, 0, 1)


def bowling_strike():
    out = np.zeros(int(1.6 * SR))
    th = thud(); out[: len(th)] += th
    for i in range(10):
        c = click(rng.uniform(700, 2200), 0.03, 1.0); a = int((0.05 + rng.uniform(0, 0.35)) * SR); out[a:a + len(c)] += c
    return room(out, 0.4)


def wilt():
    n = int(1.2 * SR); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 2) + 120
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.12 * np.exp(-t)


def knock():
    out = np.zeros(int(0.7 * SR))
    for k in range(3):
        th = thud()[: int(0.15 * SR)] * 0.7; a = int(k * 0.17 * SR); out[a:a + len(th)] += th
    return out


def phone_buzz(dur=1.2):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sign(np.sin(2 * np.pi * 180 * t)) * 0.08 * (np.sin(2 * np.pi * 2 * t) > 0)


def camera_beep():
    n = int(0.4 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2400 * t) * 0.15 * ((t < 0.08) | ((t > 0.15) & (t < 0.23)))


def box_thud():
    return thud() * 0.8 + np.pad(bp(N(int(0.2 * SR)), 300, 1500) * 0.2, (0, len(thud()) - int(0.2 * SR)))


def tape_rip():
    return rip(0.7) * 0.8


def fire_alarm(dur=2.0):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 3150 * t) * 0.18 * ((t % 0.5) < 0.25)


def freezer_hum(dur=3.0):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 60 * t) * 0.05 + np.sin(2 * np.pi * 120 * t) * 0.03 + lp(N(n), 400) * 0.03)


def ac_die():
    n = int(2.0 * SR); t = np.arange(n) / SR
    f = 120 * np.exp(-t * 1.2) + 20
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.2 + lp(N(n), 1500) * 0.15) * np.exp(-t * 1.0) + \
        np.pad(click(800, 0.05, 1.0), (int(1.2 * SR), n))[:n]


def ac_hum(dur=3.0):
    n = int(dur * SR)
    return lp(N(n), 600) * 0.12 + np.sin(2 * np.pi * 120 * np.arange(n) / SR) * 0.03


def dryer_tumble(dur=3.0):
    out = np.zeros(int(dur * SR)); t = 0.0
    while t < dur - 0.2:
        c = (lp(N(0.12 * SR), 400) * env(int(0.12 * SR), 0.002, 0.03) * 1.5); a = int(t * SR); out[a:a + len(c)] += c
        t += 0.42 + rng.random() * 0.1
    return out + lp(N(len(out)), 300) * 0.05


def zoo_crowd(dur=3.0):
    n = int(dur * SR)
    return bp(N(n), 200, 3000) * 0.06 * (1 + 0.3 * np.sin(np.arange(n) / SR * 1.3))


def heartbeat():
    out = np.zeros(int(1.6 * SR))
    for t in (0.0, 0.25, 0.8, 1.05):
        th = lp(N(0.15 * SR), 80, 4) * env(int(0.15 * SR), 0.005, 0.05) * 5; a = int(t * SR); out[a:a + len(th)] += th
    return out


SFX = dict(door_slam=door_slam, wood_crack=wood_crack, creak=creak, squawk=lambda: squawk(1.3), peck=peck, thud=thud,
           flap=lambda: flap_sfx(0.9, 10), buzz=buzz, chew=chew, slide_down=slide_down, step=step, lock_click=lock_click,
           pebble_clatter=pebble_clatter, stamp=stamp, rip=rip, gulp=gulp, snore=snore, fart=fart, whoosh=whoosh,
           splash=splash, bricks=bricks, window_slide=window_slide, scrub=scrub, fridge_open=fridge_open, sniff=sniff,
           slurp=slurp, metal_slide=metal_slide, bowling_strike=bowling_strike, wilt=wilt, knock=knock,
           phone_buzz=phone_buzz, camera_beep=camera_beep, box_thud=box_thud, tape_rip=tape_rip, fire_alarm=fire_alarm,
           freezer_hum=freezer_hum, ac_die=ac_die, ac_hum=ac_hum, dryer_tumble=dryer_tumble, zoo_crowd=zoo_crowd,
           heartbeat=heartbeat)
DUR_SFX = {"buzz", "chew", "snore", "scrub", "slurp", "freezer_hum", "ac_hum", "dryer_tumble", "zoo_crowd", "fire_alarm",
           "metal_slide", "rip", "whoosh", "phone_buzz", "pebble_clatter"}


# ---------------------------------------------------------------- 음악 큐
def _tone(f, L, kind="tri", dec=3.0):
    t = np.arange(int(L * SR)) / SR
    ph = 2 * np.pi * f * t
    w = np.sin(ph) if kind == "sin" else (2 / np.pi) * np.arcsin(np.sin(ph))
    return w * np.exp(-t * dec)


def bumper():
    s = theme_sting(2.5)
    return s


def sad_cue(dur=6.0):
    n = int(dur * SR); out = np.zeros(n)
    notes = [(0, 392), (0.6, 440), (1.2, 523), (2.4, 494), (3.0, 440), (3.6, 392), (4.8, 349)]
    for t, f in notes:
        x = (_tone(f, 1.6, "sin", 2.0) + 0.3 * _tone(f * 2, 1.6, "sin", 3.0)) * 0.25
        a = int(t * SR); L = min(len(x), n - a); out[a:a + L] += x[:L]
    for t, f in ((0, 196), (2.4, 175), (4.8, 131)):
        x = _tone(f, 2.4, "sin", 0.8) * 0.15; a = int(t * SR); L = min(len(x), n - a); out[a:a + L] += x[:L]
    return np.stack([room(out, 0.4)] * 2, 1) * 0.8


def tension_cue(dur=6.0):
    n = int(dur * SR); out = np.zeros(n); t = 0.0; seq = [220, 233, 220, 196, 220, 261, 247, 220]
    i = 0
    while t < dur - 0.2:
        x = _tone(seq[i % len(seq)], 0.25, "tri", 14) * 0.3; a = int(t * SR); L = min(len(x), n - a); out[a:a + L] += x[:L]
        t += 0.25; i += 1
    return np.stack([out, out], 1) * 0.7


def heatwave_cue(dur=6.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t * (1 + 0.004 * np.sin(2 * np.pi * 0.5 * t))) for f in (174.6, 220, 261.6)) * 0.06
    return np.stack([s, s], 1)


def tag_outro():
    return theme_sting(4.0)


MUSIC = dict(bumper=bumper, sad_cue=sad_cue, tension_cue=tension_cue, heatwave_cue=heatwave_cue, tag_outro=tag_outro)


# ---------------------------------------------------------------- 메인
def main():
    ep = int(sys.argv[1])
    B = f"/home/user/dejalal/build/ep{ep}"
    out_mp4 = sys.argv[2] if len(sys.argv) > 2 else f"{B}/ep{ep}.mp4"
    tl = json.load(open(f"{B}/timeline.json"))
    total = tl["total"]
    n = int(total * SR) + SR
    mix = np.zeros((n, 2)); aud = np.zeros(n); voice = np.zeros(n); duck = np.ones(n)

    def add(x, t, g=1.0, pan=0.0):
        x = np.nan_to_num(np.asarray(x, dtype=float)); a = int(t * SR)
        if a >= n: return
        if x.ndim == 1:
            L = min(len(x), n - a)
            mix[a:a + L, 0] += x[:L] * g * (1 - max(0, pan)); mix[a:a + L, 1] += x[:L] * g * (1 + min(0, pan))
        else:
            L = min(len(x), n - a); mix[a:a + L] += x[:L] * g

    for ln in tl["lines"]:
        p = f"{B}/voice/{ln['id']}.wav"
        if not os.path.exists(p):
            continue
        v, _ = sf.read(p)
        if v.ndim > 1: v = v.mean(1)
        a = int(ln["start"] * SR); L = min(len(v), n - a)
        voice[a:a + L] += v[:L]
        duck[a:a + L] = np.minimum(duck[a:a + L], 0.35)
    k = int(0.08 * SR); duck = np.convolve(duck, np.ones(k) / k, mode="same")

    seed = 0
    for e in tl["cues"]:
        t, kind = e[0], e[1]; d = e[2] if len(e) > 2 else 2.2; seed += 1
        if kind == "laugh": x = laugh(d, 0.95, 55, seed)
        elif kind == "big_laugh": x = laugh(max(d, 2.8), 1.25, 80, seed)
        elif kind == "chuckle": x = laugh(max(1.2, d), 0.6, 30, seed)
        elif kind == "ooh": x = ooh(max(1.2, d), seed)
        elif kind == "applause": x = applause(max(1.5, d), 1.0, seed)
        elif kind == "aww": x = aww(max(1.2, d), seed)
        elif kind == "whoo": x = whoo(max(1.2, d), seed)
        else: continue
        a = int(t * SR); L = min(len(x), n - a)
        if L > 0: aud[a:a + L] += x[:L]
    for e in tl["sfx"]:
        t, name = e[0], e[1]
        fn = SFX.get(name)
        if fn is None:
            print("unknown sfx", name); continue
        x = fn(e[2]) if (name in DUR_SFX and len(e) > 2) else fn()
        add(x, t, 0.9)
    for e in tl["music"]:
        fn = MUSIC.get(e[1])
        if fn: add(fn(), e[0], 0.8)
    if tl.get("title_at") is not None:
        add(theme_sting(), tl["title_at"], 1.0)
    mix[:, 0] += aud * duck + voice; mix[:, 1] += aud * duck + voice
    mix = mix[: int(total * SR)]
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.93
    sf.write(f"{B}/mix.wav", mix.astype(np.float32), SR)

    # ---- 자막
    col = {"adele": "&H00F7E0B0", "honey": "&H00C8C8C8", "larry": "&H0040B8FF", "narrator": "&H00A0FFA0",
           "sarko": "&H008080FF", "dorothy": "&H00FFB0E0"}
    nm = {"adele": "아델", "honey": "허니", "larry": "래리", "narrator": "내레이션", "sarko": "사르코", "dorothy": "도로시"}

    def ts(t):
        return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"

    ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: Sub,NanumSquareRound,62,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,1,0,0,0,100,100,0,0,1,6,2,2,70,70,300,1",
           # 자막 카드(speaker "card"): 화면 가운데 큰 글씨 / 인터뷰 컷(id 가 iv 로 시작) 버그
           "Style: Card,NanumSquareRound,66,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,1,0,0,0,100,100,0,0,1,3,0,5,90,90,0,1",
           "Style: Bug,NanumSquareRound,40,&H00FFFFFF,&H00FFFFFF,&H00202020,&HA0000000,1,0,0,0,100,100,0,0,3,10,0,7,48,48,150,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    cards, ivs = [], []
    for c_ in tl["cuts"]:
        if str(c_["id"]).startswith("iv"):
            ivs.append((c_["start"], c_["start"] + c_["dur"]))
            ass.append(f"Dialogue: 2,{ts(c_['start'])},{ts(c_['start'] + c_['dur'])},Bug,,0,0,0,,{{\\c&H003030FF}}●{{\\c&H00FFFFFF}} 인터뷰")
    for ln in tl["lines"]:
        sp = ln["speaker"]; c = col.get(sp, "&H00FFFFFF")
        t0 = ln["start"]; t1 = t0 + max(ln["dur"], 1.1) + 0.15
        if sp == "gerald":          # 종이 글씨: 장면 안 종이 클로즈업에 이미 적혀 있다
            continue
        if sp == "card":            # 자막 카드: 돌아가는 화면 위에 큰 카드
            t1 = t0 + ln["dur"]
            body = ln["text"].replace(". ", ".\\N").replace("'", "’")
            cards.append((t0, t1, body.count("\\N") + 1))
            ass.append(f"Dialogue: 3,{ts(t0)},{ts(t1)},Card,,0,0,0,,{{\\fad(180,180)}}{body}")
            continue
        import subs_fix
        who = subs_fix.name(ep, sp, nm.get(sp, sp)); txt = subs_fix.TEXT.get(ln["id"], ln["text"])
        ass.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Sub,,0,0,0,,{{\\fs44\\c{c}}}{who}\\N{{\\fs62\\c&H00FFFFFF}}{txt}")
    open(f"{B}/subs.ass", "w").write("\n".join(ass) + "\n")

    # ---- 영상: 컷별 프레임 → 연속 시퀀스 (on twos 채우기) + 타이틀
    seq = f"{B}/seq"
    if os.path.isdir(seq):
        for f in os.listdir(seq): os.remove(os.path.join(seq, f))
    os.makedirs(seq, exist_ok=True)
    gi = 0; last = None; title_bg = None
    title_at = tl.get("title_at")

    def emit(path):
        nonlocal gi
        gi += 1
        os.symlink(path, f"{seq}/{gi:05d}.png")

    for c in tl["cuts"]:
        if title_at is not None and title_bg is None and abs(c["start"] - (title_at + 5.0)) < 1e-3:
            title_bg = last
            card = make_title_card(B, last, tl)
            for f in sorted(os.listdir(card)):
                emit(os.path.join(card, f))
        nfr = int(round(c["dur"] * FPS))
        d = c["frames"]
        base = 0 if os.path.exists(f"{d}/0000.png") else 1
        for f in range(nfr):
            p = f"{d}/{f + base:04d}.png"
            if os.path.exists(p):
                last = p
            if last:
                emit(last)
    if title_at is not None and title_bg is None:
        card = make_title_card(B, last, tl)
        for f in sorted(os.listdir(card)): emit(os.path.join(card, f))
    fx = ""
    if ivs:      # 인터뷰 컷: 살짝 비네트 (같은 장치로 알아보게)
        en = "+".join(f"between(t\\,{a:.3f}\\,{b - 0.001:.3f})" for a, b in ivs)
        fx += f",vignette=angle=0.62:enable='{en}'"
    for a, b, nl in cards:   # 카드 판: 어두운 반투명 판 + 노란 띠
        hh = 150 + 96 * nl
        y0 = 960 - hh // 2
        en = f"between(t\\,{a:.3f}\\,{b:.3f})"
        fx += (f",drawbox=x=40:y={y0}:w=1000:h={hh}:color=0x101018@0.78:t=fill:enable='{en}'"
               f",drawbox=x=40:y={y0}:w=1000:h=10:color=0xFFC23D@0.95:t=fill:enable='{en}'"
               f",drawbox=x=40:y={y0 + hh - 10}:w=1000:h=10:color=0xFFC23D@0.95:t=fill:enable='{en}'")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{seq}/%05d.png", "-i", f"{B}/mix.wav",
                    "-vf", f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.5{fx},ass={B}/subs.ass", "-c:v", "libx264", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out_mp4], check=True)
    print("wrote", out_mp4, f"{gi / FPS:.1f}s")


def make_title_card(B, bg, tl):
    d = f"{B}/title_frames"; os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    fb = "/usr/share/fonts/truetype/nanum/NanumSquareRoundB.ttf"
    fe = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf"
    title = tl.get("title", "")
    t1, t2 = ("The One With the", title.replace("The One With the ", "")) if title.startswith("The One With the ") else ("", title)
    esc = lambda s: s.replace(":", "\\:").replace("'", "’")
    big = not t1 and len(t2) <= 6          # 짧은 제목("98%")은 크게
    ko = tl.get("title_ko", "")
    vf = (f"scale=1080:1920,boxblur=18:2,eq=brightness=-0.18:saturation=1.3,"
          f"drawbox=x=0:y=700:w=1080:h=520:color=0x1a0f08@0.55:t=fill,"
          f"drawtext=fontfile={fb}:text='허니 & 아델':fontsize=130:fontcolor=0xFFC23D:borderw=8:bordercolor=0x2a1505:x=(w-tw)/2:y=740:alpha='min(1,t*3)',"
          + (f"drawtext=fontfile={fe}:text='{esc(t1)}':fontsize=56:fontcolor=white:x=(w-tw)/2:y=930:alpha='min(1,max(0,(t-0.4)*3))'," if t1 else "")
          + f"drawtext=fontfile={fb if big else fe}:text='{esc(t2).replace('%', chr(92) * 2 + '%')}':fontsize={170 if big else 70}:fontcolor=white:x=(w-tw)/2:y={950 if big else 1000}:alpha='min(1,max(0,(t-0.5)*3))'"
          + (f",drawtext=fontfile={fb}:text='{esc(ko)}':fontsize=54:fontcolor=0xFFE6A8:x=(w-tw)/2:y=1110:alpha='min(1,max(0,(t-0.8)*3))'" if ko else ""))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", "5", "-i", bg, "-vf", vf, "-r", str(FPS),
                    f"{d}/%04d.png"], check=True)
    return d


if __name__ == "__main__":
    main()
