"""Creature voices: replace Korean speech with animal vocalisations that keep the
original line's rhythm, loudness and intonation (so lip-sync and timing stay).

  penguin (adele, dorothy)  -> 삐약 squeaks/brays
  honey badger (honey)      -> low 꿀꿀 grunts
  raccoon (larry)           -> chittering trills
  humans (sarko, owner)     -> muffled "wah-wah" brass (cartoon adult voice)
  narrator                  -> mellow low bassoon murmur

usage: python creature.py EP [EP...]   reads build/epN/voice_tts/*.wav, writes build/epN/voice/*.wav
"""
import json, os, sys, glob
import numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfilt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HOP = 0.005  # control-rate step (s)

V = {  # vowel formants (F1,F2,F3) Hz
    "i": (300, 2400, 3100), "e": (500, 1900, 2600), "a": (800, 1300, 2500),
    "o": (500, 900, 2400), "u": (330, 800, 2300), "m": (260, 1000, 2300),
}
# timbre: base f0, contour gain k, vowel path per syllable, formant scale, bright(tilt),
#          noise (breath), roughness, trill AM Hz, lowpass, gain, vibrato
C = {
    "adele":    dict(f0=760, k=1.6, path="iaa", fs=1.55, tilt=0.55, noise=0.05, rough=0.25, am=0, lp=9000, g=1.0, vib=0.0),
    "dorothy":  dict(f0=560, k=1.3, path="iao", fs=1.4, tilt=0.65, noise=0.04, rough=0.1, am=0, lp=8000, g=0.95, vib=0.02),
    "honey":    dict(f0=125, k=0.55, path="uum", fs=0.9, tilt=0.85, noise=0.22, rough=0.35, am=0, lp=3500, g=1.15, vib=0.0),
    "larry":    dict(f0=430, k=1.4, path="iee", fs=1.3, tilt=0.65, noise=0.08, rough=0.1, am=22, lp=8000, g=0.95, vib=0.0),
    "sarko":    dict(f0=105, k=1.2, path="uau", fs=1.0, tilt=0.75, noise=0.03, rough=0.15, am=0, lp=1100, g=1.3, vib=0.01),
    "owner":    dict(f0=170, k=1.2, path="uau", fs=1.05, tilt=0.72, noise=0.03, rough=0.05, am=0, lp=1800, g=1.15, vib=0.015),
    "narrator": dict(f0=92, k=0.8, path="ooo", fs=0.95, tilt=0.8, noise=0.02, rough=0.0, am=0, lp=2200, g=1.1, vib=0.012),
}
C["turkey"] = dict(f0=330, k=1.2, path="oao", fs=1.1, tilt=0.6, noise=0.06, rough=0.3, am=13, lp=6000, g=1.0, vib=0.0)
REMAP = {(2, "dorothy"): "owner", (3, "dorothy"): "turkey"}
LOUD = {"shout", "scream", "angry", "panic", "excited", "scared", "shock", "wide"}


def envelope(y, sr):
    h = int(sr * HOP)
    n = len(y) // h + 1
    yy = np.pad(y, (0, n * h - len(y)))
    e = np.sqrt((yy.reshape(n, h) ** 2).mean(1))
    k = np.ones(5) / 5
    return np.convolve(e, k, mode="same")


def pitch(y, sr, n):
    try:
        f, vf, _ = librosa.pyin(y, fmin=60, fmax=900, sr=sr, frame_length=1024, hop_length=int(sr * HOP))
    except Exception:
        f = np.full(n, np.nan)
    f = np.asarray(f, float)[:n]
    if len(f) < n: f = np.pad(f, (0, n - len(f)), constant_values=np.nan)
    ok = np.isfinite(f)
    if ok.sum() < 3: return np.ones(n)
    f = np.interp(np.arange(n), np.flatnonzero(ok), f[ok])
    rel = f / np.median(f[ok])
    return np.convolve(rel, np.ones(7) / 7, mode="same")


def syllables(e):
    """syllable index & phase (0..1) per control frame from envelope dips"""
    n = len(e); thr = 0.08 * e.max()
    sm = np.convolve(e, np.ones(9) / 9, mode="same")
    cuts = [0]
    for i in range(6, n - 6):
        if sm[i] < sm[i - 1] and sm[i] <= sm[i + 1] and (i - cuts[-1]) > 24:
            lm = max(sm[max(0, i - 30):i].max(), 1e-9); rm = max(sm[i:i + 30].max(), 1e-9)
            if sm[i] < 0.72 * min(lm, rm) or sm[i] < thr: cuts.append(i)
    cuts.append(n)
    idx = np.zeros(n, int); ph = np.zeros(n)
    for s in range(len(cuts) - 1):
        a, b = cuts[s], cuts[s + 1]
        idx[a:b] = s; ph[a:b] = np.linspace(0, 1, b - a, endpoint=False)
    return idx, ph


def formants_at(path, ph, fs):
    # vowel morph along syllable: path[0] -> path[1] -> path[2]
    seg = np.minimum(ph * 2, 1.999)
    j = seg.astype(int); w = (seg - j)[:, None]
    a = np.array([V[path[k]] for k in range(3)], float)
    F = a[j] * (1 - w) + a[np.minimum(j + 1, 2)] * w
    return F * fs


def synth(y, sr, who, emo, seed=0):
    p = C.get(who, C["owner"])
    rng = np.random.default_rng(seed)
    e = envelope(y, sr); n = len(e)
    rel = pitch(y, sr, n)
    idx, ph = syllables(e)
    loud = emo in LOUD
    f0 = p["f0"] * (1.18 if loud else 1.0) * rel ** p["k"]
    # per-syllable pitch jump for squeaks: penguin rises on each "약"
    if who in ("adele", "dorothy"):
        f0 *= 1 + 0.18 * np.sin(np.pi * ph) + 0.05 * ((idx % 2) * 2 - 1)
    elif who == "honey":
        f0 *= 1 - 0.12 * ph  # grunts fall
    elif who in ("sarko", "owner"):
        f0 *= 1 + 0.08 * np.sin(np.pi * ph)
    t_c = np.arange(n) * HOP
    f0 *= 1 + p["vib"] * np.sin(2 * np.pi * 5.5 * t_c)
    F = formants_at(p["path"], ph, p["fs"])
    # sample-rate
    N = len(y); ts = np.arange(N) / sr
    fS = np.interp(ts, t_c, f0)
    jit = 1 + (0.03 * p["rough"] * (1.6 if loud else 1)) * np.interp(ts, t_c, rng.standard_normal(n))
    phase = 2 * np.pi * np.cumsum(fS * jit) / sr
    out = np.zeros(N)
    nh = int(min(60, 7000 / p["f0"]))
    for h in range(1, nh + 1):
        fh = h * f0  # control rate
        amp = np.zeros(n)
        for k, bw in zip(range(3), (90, 130, 200)):
            amp += (1.0, 0.7, 0.35)[k] / (1 + ((fh - F[:, k]) / (bw * p["fs"])) ** 2)
        amp *= h ** (-p["tilt"])
        amp[fh > sr * 0.45] = 0
        out += np.interp(ts, t_c, amp) * np.sin(h * phase)
    if p["rough"]:
        sub = np.sin(0.5 * phase)  # subharmonic growl
        out *= 1 + p["rough"] * (0.9 if loud else 0.4) * sub
    if p["am"]:
        out *= 0.55 + 0.45 * np.sin(2 * np.pi * p["am"] * ts) ** 2
    noise = rng.standard_normal(N)
    sos = butter(2, [600, min(6000, sr * 0.45)], btype="band", fs=sr, output="sos")
    out += p["noise"] * 3 * sosfilt(sos, noise) * (1 + (who == "honey") * 2 * np.interp(ts, t_c, (ph < 0.15).astype(float)))
    sos = butter(4, p["lp"], btype="low", fs=sr, output="sos"); out = sosfilt(sos, out)
    env = np.interp(ts, t_c, e / (e.max() + 1e-9))
    env = np.where(env < 0.05, 0, env) ** 0.8
    out *= env
    out = out / (np.abs(out).max() + 1e-9)
    ref = np.abs(y).max()
    return out * ref * p["g"] * 0.95


def run(ep):
    b = os.path.join(ROOT, "build", f"ep{ep}")
    src = os.path.join(b, "voice_tts")
    if not os.path.isdir(src):
        os.rename(os.path.join(b, "voice"), src)
    dst = os.path.join(b, "voice"); os.makedirs(dst, exist_ok=True)
    L = json.load(open(os.path.join(b, "lines.json")))
    L = L if isinstance(L, list) else L["lines"]
    for i, ln in enumerate(L):
        p = os.path.join(src, ln["id"] + ".wav")
        if not os.path.exists(p): print("missing", p); continue
        y, sr = sf.read(p)
        if y.ndim > 1: y = y.mean(1)
        z = synth(y, sr, REMAP.get((ep, ln["speaker"]), ln["speaker"]), ln.get("emotion", ""), seed=i)
        z = np.clip(np.nan_to_num(z), -0.99, 0.99)
        sf.write(os.path.join(dst, ln["id"] + ".wav"), z, sr)
    print("ep", ep, len(L), "lines")


if __name__ == "__main__":
    for a in sys.argv[1:]: run(int(a))
