"""1화 콜드오픈 후반작업: 목소리(TTS) + 방청객 웃음/박수 + 효과음 + 테마 + 자막 + 타이틀 카드 → MP4.

python ep1_post.py [frames_dir] [out.mp4]
"""
import json, math, os, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tts

SR = 48000
FPS = 24
B = "/home/user/dejalal/build/ep1"
FR = sys.argv[1] if len(sys.argv) > 1 else f"{B}/frames"
OUT = sys.argv[2] if len(sys.argv) > 2 else f"{B}/ep1_coldopen.mp4"
SCENE_DUR = 25.5
TITLE_DUR = 5.0
TOTAL = SCENE_DUR + TITLE_DUR
rng = np.random.default_rng(11)

LINES = [
    ("c01", "adele", "브루클린! 내 새 둥지다!", 5.6, "shout"),
    ("c02", "adele", "그거 내 돌이야?", 8.3, "neutral"),
    ("c03", "adele", "……그거 내 돌이야?", 12.6, "happy"),
    ("c04", "adele", "꽈아아악! 덤벼!", 17.3, "shout"),
    ("c05", "honey", "……새 룸메이트?", 19.3, "deadpan"),
    ("c06", "adele", "문 있잖아! 문으로 와!", 21.0, "angry"),
    ("c07", "honey", "문은 느려.", 23.0, "deadpan"),
]
# TTS 가 읽기 쉬운 형태 (말줄임표·의성어 보정)
SPEAK = {"c03": "그거… 내 돌이야?", "c04": "꽈아악! 덤벼!", "c05": "새 룸메이트?"}


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))


def room(x, amt=0.25, size=1.2):
    n = int(SR * size)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 6, n))
    ir = lp(ir, 5000)
    w = fftconvolve(x, ir)[: len(x)]
    w /= np.max(np.abs(w)) + 1e-9
    return x + amt * w * (np.max(np.abs(x)) + 1e-9)


# ---------------------------------------------------------------- 방청객
VOWELS = [(800, 1200), (700, 1100), (650, 1700), (500, 1500), (750, 1300)]


def one_laugher(dur, f0, seed, intensity):
    r = np.random.default_rng(seed)
    n = int(dur * SR); out = np.zeros(n)
    t = 0.05 + r.random() * 0.25
    rate = r.uniform(4.0, 6.5)
    while t < dur - 0.1:
        L = int(SR * r.uniform(0.07, 0.12))
        tt = np.arange(L) / SR
        f = f0 * (1 + 0.15 * r.standard_normal()) * (1 - 0.3 * t / dur)
        ph = 2 * np.pi * np.cumsum(np.full(L, f)) / SR
        src = np.sign(np.sin(ph)) * 0.3 + 0.5 * r.standard_normal(L)  # 숨 섞인 '하'
        v = VOWELS[r.integers(len(VOWELS))]
        s = bp(src, v[0] * 0.8, v[0] * 1.25) + 0.6 * bp(src, v[1] * 0.85, v[1] * 1.2)
        s *= np.abs(np.sin(np.pi * tt / tt[-1])) ** 1.5
        a = int(t * SR)
        out[a:a + L] += s[: n - a] * (1 - 0.6 * t / dur)
        t += 1 / rate * r.uniform(0.8, 1.25)
    return out * intensity


def laugh(dur=2.6, intensity=1.0, people=55, seed=0):
    n = int(dur * SR); out = np.zeros(n)
    for i in range(people):
        f0 = rng.choice([rng.uniform(110, 170), rng.uniform(190, 300)])
        d = dur * rng.uniform(0.55, 1.0)
        x = one_laugher(d, f0, seed * 1000 + i, rng.uniform(0.4, 1.0))
        a = int(rng.uniform(0, 0.25) * SR)
        out[a:a + len(x)] += x[: n - a]
    t = np.arange(n) / SR
    out *= np.minimum(1, t / 0.12) * np.clip(1.15 - t / dur, 0, 1) ** 1.3
    out = room(out, 0.5, 1.4)
    return out / (np.max(np.abs(out)) + 1e-9) * 0.5 * intensity


def applause(dur=3.0, intensity=1.0, seed=1):
    r = np.random.default_rng(seed)
    n = int(dur * SR); out = np.zeros(n)
    claps = int(dur * 900 * intensity)
    for _ in range(claps):
        a = int(r.uniform(0, dur - 0.03) * SR)
        L = int(SR * 0.012)
        c = r.standard_normal(L) * np.exp(-np.arange(L) / (SR * 0.0025))
        fc = r.uniform(900, 2600)
        out[a:a + L] += bp(c, fc * 0.6, fc * 1.6) * r.uniform(0.3, 1.0)
    for _ in range(3):  # 휘파람/환호
        a = int(r.uniform(0.2, dur * 0.5) * SR); L = int(SR * 0.6)
        tt = np.arange(L) / SR
        f = 1900 + 500 * np.sin(np.pi * tt / tt[-1])
        out[a:a + L] += 0.15 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / tt[-1])
    t = np.arange(n) / SR
    out *= np.minimum(1, t / 0.25) * np.clip(1.2 - t / dur, 0, 1)
    out = room(out, 0.4, 1.2)
    return out / (np.max(np.abs(out)) + 1e-9) * 0.42 * intensity


def ooh(dur=1.6, seed=2):
    n = int(dur * SR); out = np.zeros(n); t = np.arange(n) / SR
    for i in range(40):
        f0 = rng.uniform(120, 260) * (1 + 0.25 * np.sin(np.pi * t / dur))
        src = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / SR)) + 0.3 * rng.standard_normal(n)
        out += bp(src, 300, 450) + 0.5 * bp(src, 650, 900)
    out *= np.abs(np.sin(np.pi * t / dur)) ** 1.2
    out = room(out, 0.4)
    return out / (np.max(np.abs(out)) + 1e-9) * 0.35


# ---------------------------------------------------------------- 효과음
def door_slam():
    n = int(0.9 * SR); x = rng.standard_normal(n)
    body = lp(x, 220, 4) * env(n, 0.002, 0.09) * 5
    crack = hp(x, 1500) * env(n, 0.0005, 0.012) * 0.8
    rattle = bp(x, 2500, 5000) * env(n, 0.02, 0.15) * 0.15 * (np.sin(np.arange(n) / SR * 2 * np.pi * 23) > 0)
    return room(body + crack + rattle, 0.3) * 0.9


def wood_crack():
    n = int(1.0 * SR); out = np.zeros(n)
    for k in range(14):
        a = int((0.02 * k + rng.random() * 0.05) * SR); L = int(SR * 0.05)
        c = rng.standard_normal(L) * np.exp(-np.arange(L) / (SR * 0.006))
        out[a:a + L] += bp(c, 600, 4000) * rng.uniform(0.4, 1)
    boom = lp(rng.standard_normal(n), 120, 4) * env(n, 0.003, 0.18) * 6
    return room(out + boom, 0.35) * 0.8


def creak():
    n = int(0.9 * SR); t = np.arange(n) / SR
    f = 140 + 60 * np.sin(t * 7) + 30 * rng.standard_normal(n).cumsum() / SR
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR))
    return bp(s, 300, 1800) * np.sin(np.pi * t / t[-1]) * 0.25


def squawk(dur=1.2):
    """아델리펭귄 과시 울음: 거칠고 끊기는 '꽉-꽉-꽈아아악'."""
    n = int(dur * SR); t = np.arange(n) / SR
    f0 = 520 + 180 * np.sin(2 * np.pi * 9 * t) + 80 * rng.standard_normal(n).cumsum() / SR * 3
    gate = (np.sin(2 * np.pi * 5.5 * t) > -0.2).astype(float)
    gate[int(n * 0.55):] = 1
    src = np.tanh(4 * np.sin(2 * np.pi * np.cumsum(f0) / SR)) + 0.4 * rng.standard_normal(n)
    s = bp(src, 900, 1500) + 0.7 * bp(src, 2200, 3200) + 0.3 * bp(src, 500, 800)
    s *= gate * np.minimum(1, t / 0.02) * np.clip((dur - t) / 0.15, 0, 1)
    return room(s / (np.max(np.abs(s)) + 1e-9), 0.2) * 0.6


def peck():
    n = int(0.12 * SR); x = rng.standard_normal(n)
    return (bp(x, 1500, 5000) * env(n, 0.0003, 0.006) * 1.2 + lp(x, 400) * env(n, 0.001, 0.02)) * 0.8


def thud():
    n = int(0.5 * SR)
    return room(lp(rng.standard_normal(n), 150, 4) * env(n, 0.002, 0.07) * 6, 0.2) * 0.9


def flap_sfx(dur=0.9, rate=11):
    n = int(dur * SR); t = np.arange(n) / SR
    m = np.maximum(0, np.sin(2 * np.pi * rate * t)) ** 3
    return bp(rng.standard_normal(n), 300, 2500) * m * 0.35


def buzz(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 220 + 25 * np.sin(2 * np.pi * 0.7 * t) + 10 * np.sin(2 * np.pi * 3.1 * t)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR))
    return bp(s, 200, 3000) * 0.05 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t + 1))


def chew(dur):
    n = int(dur * SR); out = np.zeros(n); t = 0.0
    while t < dur - 0.1:
        a = int(t * SR); L = int(0.09 * SR)
        out[a:a + L] += bp(rng.standard_normal(L), 600, 3000) * env(L, 0.01, 0.03) * 0.35
        t += 0.31 + rng.random() * 0.05
    return out


def slide_down(dur=1.1):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 700 * np.exp(-t * 1.6) + 90
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.18 * np.exp(-t * 0.8) + lp(rng.standard_normal(n), 500) * 0.1


def waddle_steps(t0, t1, rate=6.4):
    ev = []
    t = t0
    while t < t1:
        ev.append(t); t += 1 / rate
    return ev


def step():
    n = int(0.06 * SR)
    return lp(rng.standard_normal(n), 900) * env(n, 0.001, 0.012) * 0.5


# ---------------------------------------------------------------- 테마 스팅 (5초, 슬랩 베이스 + 드럼 + 브라스)
def theme_sting(dur=TITLE_DUR):
    bpm = 120; beat = 60 / bpm
    n = int(dur * SR); out = np.zeros((n, 2))

    def put(x, t, pan=0.0, g=1.0):
        a = int(t * SR); L = min(len(x), n - a)
        if L <= 0: return
        out[a:a + L, 0] += x[:L] * g * (1 - max(0, pan))
        out[a:a + L, 1] += x[:L] * g * (1 + min(0, pan))

    def kick():
        L = int(0.3 * SR); tt = np.arange(L) / SR
        return np.sin(2 * np.pi * np.cumsum(50 + 120 * np.exp(-tt * 35)) / SR) * np.exp(-tt * 9)

    def snare():
        L = int(0.25 * SR); tt = np.arange(L) / SR
        return (bp(rng.standard_normal(L), 1500, 7000) * 0.7 + np.sin(2 * np.pi * 190 * tt) * 0.5) * np.exp(-tt * 18)

    def hat():
        L = int(0.05 * SR)
        return hp(rng.standard_normal(L), 7000) * env(L, 0.0005, 0.012) * 0.5

    def bass(f, L=0.22):
        L = int(L * SR); tt = np.arange(L) / SR
        s = sum(np.sin(2 * np.pi * f * k * tt) / k ** 1.1 for k in range(1, 7))
        s += 0.6 * np.sin(2 * np.pi * f * 2 * tt) * np.exp(-tt * 40)  # 슬랩 팝
        return lp(s, 1800) * np.exp(-tt * 5) * 0.5

    def brass(freqs, L):
        L = int(L * SR); tt = np.arange(L) / SR
        vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * tt) * np.minimum(1, tt / 0.2)
        s = 0
        for f in freqs:
            ph = 2 * np.pi * np.cumsum(f * vib) / SR
            s = s + sum(np.sin(k * ph) * (0.75 ** k) for k in range(1, 10))
        bright = np.minimum(1, tt / 0.04) * (0.6 + 0.4 * np.exp(-tt * 3))
        return lp(s * bright, 3500) * np.minimum(1, (tt[-1] - tt) / 0.05) * 0.12

    F = 87.31  # F2
    bassline = [(0, F), (0.75, F), (1.5, F * 1.5), (2.0, F * 1.68), (2.5, F * 2), (3, F * 1.33), (3.5, F * 1.5)]
    for bar in range(2):
        b0 = bar * 4 * beat
        for k in range(4):
            put(kick(), b0 + k * beat, 0, 0.9 if k % 2 == 0 else 0.5)
            if k % 2 == 1: put(snare(), b0 + k * beat, 0.1, 0.7)
            for h in range(2): put(hat(), b0 + k * beat + h * beat / 2, -0.4, 0.6)
            put(rng.standard_normal(int(0.04 * SR)) * env(int(0.04 * SR), 0.001, 0.01) * 0.4, b0 + k * beat + beat * 0.98, 0.5)
        for bt, f in bassline:
            put(bass(f), b0 + bt * beat, 0, 1)
    # 브라스 훅: F A C D | C A F (스타브)
    hook = [(0.0, [349.2, 440.0], 0.2), (0.5, [440, 523.3], 0.2), (1.0, [523.3, 659.3], 0.35), (1.75, [587.3, 698.5], 0.2),
            (2.0, [523.3, 659.3], 0.45), (4.0, [440, 523.3], 0.2), (4.5, [523.3, 698.5], 0.2), (5.0, [587.3, 784], 0.4),
            (6.0, [698.5, 880, 1046.5], 1.6)]
    for bt, fs, L in hook:
        put(brass(fs, L), bt * beat, 0.25, 1)
    # 마지막 큰 '빰!' + 심벌
    end = 6.0 * beat
    L = int(1.5 * SR)
    put(hp(rng.standard_normal(L), 4000) * env(L, 0.002, 0.6) * 0.3, end, -0.3)
    put(kick(), end, 0, 1.2)
    put(bass(F, 0.8), end, 0, 1.2)
    t = np.arange(n) / SR
    out *= np.clip((dur - t) / 0.4, 0, 1)[:, None]
    return out / (np.max(np.abs(out)) + 1e-9) * 0.6


# ---------------------------------------------------------------- 믹스
def main():
    os.makedirs(f"{B}/voice", exist_ok=True)
    n = int(TOTAL * SR)
    mix = np.zeros((n, 2))
    duck = np.ones(n)  # 대사 중 웃음 덕킹

    def add(x, t, g=1.0, pan=0.0):
        x = np.asarray(x)
        a = int(t * SR)
        if x.ndim == 1:
            L = min(len(x), n - a)
            mix[a:a + L, 0] += x[:L] * g * (1 - max(0, pan))
            mix[a:a + L, 1] += x[:L] * g * (1 + min(0, pan))
        else:
            L = min(len(x), n - a)
            mix[a:a + L] += x[:L] * g

    subs = []
    voice_tracks = np.zeros(n)
    for lid, sp, text, t0, emo in LINES:
        wav = f"{B}/voice/{lid}.wav"
        if not os.path.exists(wav):
            sf.write(wav, tts.synth(SPEAK.get(lid, text), sp, emo), SR)
        v, sr = sf.read(wav)
        if v.ndim > 1: v = v.mean(1)
        a = int(t0 * SR); L = min(len(v), n - a)
        voice_tracks[a:a + L] += v[:L] * (1.0 if sp == "adele" else 1.1)
        duck[a:a + L] = np.minimum(duck[a:a + L], 0.35)
        subs.append((t0, t0 + max(len(v) / SR, 1.2) + 0.2, sp, text))
    # 덕킹 엔벨로프 부드럽게
    k = int(0.08 * SR)
    duck = np.convolve(duck, np.ones(k) / k, mode="same")

    aud = np.zeros(n)  # 방청객 트랙(덕킹 대상)

    def crowd(x, t, g=1.0):
        a = int(t * SR); L = min(len(x), n - a)
        aud[a:a + L] += x[:L] * g

    crowd(applause(3.2, 1.0, 1), 0.9)
    crowd(laugh(2.2, 0.8, 50, 1), 4.0)         # 발라당
    crowd(laugh(2.4, 0.9, 55, 2), 7.25)        # 브루클린!
    crowd(laugh(2.2, 0.9, 50, 3), 10.1)        # 컵받침 슥
    crowd(laugh(3.4, 1.25, 75, 4), 15.15)      # 돌이 눈을 뜸 (크게)
    crowd(laugh(1.8, 0.8, 45, 5), 20.8)        # 새 룸메이트?
    crowd(laugh(3.0, 1.15, 70, 6), 24.0)       # 문은 느려 + 하강
    crowd(applause(2.5, 0.8, 7), 25.0)

    # 효과음
    add(door_slam(), 0.25, 0.9, 0.5)
    for st in waddle_steps(0.6, 3.0):
        add(step(), st, 0.7, 0.3)
    add(peck() * 0.6, 3.3)
    add(thud(), 3.95, 0.9)
    add(flap_sfx(0.9, 8), 4.1, 0.8)
    add(flap_sfx(0.4, 9), 5.4, 0.6)
    add(peck(), 9.8, 0.9)
    add(creak(), 11.0, 0.8)
    add(wood_crack(), 11.85, 1.0)
    for st in waddle_steps(12.0, 12.8):
        add(step(), st, 0.6)
    add(peck(), 14.25, 1.0); add(peck(), 14.6, 1.0)
    add(squawk(1.3), 17.15, 0.9)
    add(flap_sfx(1.2, 12), 17.2, 0.6)
    add(buzz(12.5), 12.8, 1.0, -0.2)
    add(chew(8.0), 15.4, 0.8)
    add(slide_down(1.1), 23.8, 0.9)
    add(theme_sting(), SCENE_DUR, 1.0)

    mix[:, 0] += aud * duck + voice_tracks
    mix[:, 1] += aud * duck + voice_tracks
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.93
    sf.write(f"{B}/coldopen_mix.wav", mix.astype(np.float32), SR)

    # ---- ASS 자막
    col = {"adele": "&H00F7E0B0", "honey": "&H00D8D8D8", "larry": "&H0040B8FF", "narrator": "&H00FFFFFF"}
    name = {"adele": "아델", "honey": "허니"}

    def ts(t):
        h = int(t // 3600); m = int(t % 3600 // 60); s_ = t % 60
        return f"{h}:{m:02d}:{s_:05.2f}"

    ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: Sub,NanumSquareRound,64,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,1,0,0,0,100,100,0,0,1,6,2,2,60,60,330,1",
           "Style: Name,NanumSquareRound,40,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,1,0,0,0,100,100,0,0,1,4,1,2,60,60,410,1",
           "Style: Cue,NanumSquareRound,34,&H0000D7FF,&H00FFFFFF,&H00101010,&H80000000,1,0,0,0,100,100,2,0,1,3,0,8,60,60,140,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for t0, t1, sp, text in subs:
        ass.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Name,,0,0,0,,{{\\c{col[sp]}}}{name[sp]}")
        ass.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Sub,,0,0,0,,{{\\c{col[sp]}}}{text}")
    for t0, cue in [(0.9, "(박수)"), (4.0, "(웃음)"), (7.25, "(웃음)"), (10.1, "(웃음)"), (15.15, "(폭소)"), (20.8, "(웃음)"), (24.0, "(폭소)")]:
        ass.append(f"Dialogue: 0,{ts(t0)},{ts(t0 + 1.4)},Cue,,0,0,0,,{cue}")
    open(f"{B}/coldopen.ass", "w").write("\n".join(ass) + "\n")

    # ---- 프레임 채우기 (on twos) + 타이틀 카드
    files = sorted(f for f in os.listdir(FR) if f.endswith(".png"))
    last = None
    nframes = int(SCENE_DUR * FPS)
    seq = f"{B}/seq"; os.makedirs(seq, exist_ok=True)
    for f in range(1, nframes + 1):
        p = os.path.join(FR, f"{f:04d}.png")
        if os.path.exists(p):
            last = p
        if last:
            d = os.path.join(seq, f"{f:04d}.png")
            if os.path.lexists(d): os.remove(d)
            os.symlink(last, d)
    title_bg = last
    font_b = "/usr/share/fonts/truetype/nanum/NanumSquareRoundEB.ttf"
    if not os.path.exists(font_b):
        font_b = "/usr/share/fonts/truetype/nanum/NanumSquareRoundB.ttf"
    fe = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf"
    title = f"{B}/title.mp4"
    vf = (f"scale=1080:1920,boxblur=18:2,eq=brightness=-0.18:saturation=1.3,"
          f"drawbox=x=0:y=700:w=1080:h=520:color=0x1a0f08@0.55:t=fill,"
          f"drawtext=fontfile={font_b}:text='허니 & 아델':fontsize=130:fontcolor=0xFFC23D:borderw=8:bordercolor=0x2a1505:x=(w-tw)/2:y=740:alpha='min(1,t*3)',"
          f"drawtext=fontfile={fe}:text='The One With the':fontsize=56:fontcolor=white:x=(w-tw)/2:y=930:alpha='min(1,max(0,(t-0.4)*3))',"
          f"drawtext=fontfile={fe}:text='Roommate Agreement':fontsize=78:fontcolor=white:x=(w-tw)/2:y=1000:alpha='min(1,max(0,(t-0.5)*3))',"
          f"drawtext=fontfile={font_b}:text='1화 · 룸메이트 계약서':fontsize=54:fontcolor=0xFFE6A8:x=(w-tw)/2:y=1110:alpha='min(1,max(0,(t-0.8)*3))'")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", str(TITLE_DUR), "-i", title_bg, "-vf", vf,
                    "-r", str(FPS), "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "18", title], check=True)
    scene = f"{B}/scene.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{seq}/%04d.png",
                    "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.6", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "18", scene], check=True)
    lst = f"{B}/concat.txt"
    open(lst, "w").write(f"file '{scene}'\nfile '{title}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", f"{B}/coldopen_mix.wav",
                    "-vf", f"ass={B}/coldopen.ass", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
