"""QC (RMS / clipping / duration / ASR CER / stretch ratio) + comparison mp3. Run in voice_bakeoff/."""
import json, os, re, subprocess, sys, time
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from vb_common import LINES, OUT, HERE, EDGE, edge_say

ORDER = ["current", "edge", "xtts", "cosy3", "cosy2", "fish", "zonos"]
LABEL = {"current": "현재 목소리", "edge": "엣지 티티에스", "xtts": "엑스 티티에스", "cosy3": "코지보이스 삼",
         "cosy2": "코지보이스 이", "fish": "피시 스피치", "zonos": "조노스"}
SR = 44100
engines = [e for e in ORDER if os.path.isdir(os.path.join(OUT, e)) or e == "current"]


def load(p):
    x, sr = sf.read(p, always_2d=True)
    x = x.mean(1)
    if sr != SR:
        from math import gcd
        g = gcd(sr, SR); x = resample_poly(x, SR // g, sr // g)
    return x.astype(np.float64)


def trim(x, thr_db=-40):
    if len(x) == 0:
        return x
    fr = 441
    n = len(x) // fr
    if n == 0:
        return x
    e = 20 * np.log10(np.sqrt((x[: n * fr].reshape(n, fr) ** 2).mean(1)) + 1e-9)
    peak = e.max()
    on = np.where(e > max(thr_db, peak - 35))[0]
    if len(on) == 0:
        return x[:0]
    return x[on[0] * fr: (on[-1] + 1) * fr]


def norm_txt(t):
    t = t.lower()
    return re.sub(r"[^0-9a-z가-힣]", "", t)


def cer(ref, hyp):
    a, b = norm_txt(ref), norm_txt(hyp)
    if not a:
        return 0.0
    d = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(b) + 1):
            cur = d[j]
            d[j] = min(d[j] + 1, d[j - 1] + 1, prev + (a[i - 1] != b[j - 1]))
            prev = cur
    return d[len(b)] / len(a)


asr = None
try:
    from faster_whisper import WhisperModel
    asr = WhisperModel(os.environ.get("ASR_MODEL", "large-v3-turbo"), device="cpu", compute_type="int8", cpu_threads=4)
except Exception as e:
    print("ASR unavailable:", e)

report = {}
for eng in engines:
    d = os.path.join(HERE, "current") if eng == "current" else os.path.join(OUT, eng)
    meta = {}
    if os.path.exists(os.path.join(d, "meta.json")):
        meta = json.load(open(os.path.join(d, "meta.json")))
    rows = []
    for l in LINES:
        p = os.path.join(d, l["id"] + ".wav")
        row = dict(id=l["id"], speaker=l["speaker"], text=l["text"], cur_dur=l["cur_dur"])
        if not os.path.exists(p) or os.path.getsize(p) < 100:
            row["error"] = "missing"; rows.append(row); continue
        x = load(p)
        xt = trim(x)
        row.update(dur=round(len(x) / SR, 3), speech_dur=round(len(xt) / SR, 3),
                   rms_db=round(20 * np.log10(np.sqrt((xt ** 2).mean()) + 1e-9), 1) if len(xt) else -120,
                   peak=round(float(np.abs(x).max()), 3),
                   clip_frac=round(float((np.abs(x) > 0.999).mean()), 5))
        row["stretch"] = round(row["speech_dur"] / l["cur_dur"], 2)
        row["gen_s"] = meta.get("lines", {}).get(l["id"], {}).get("gen_s")
        flags = []
        if row["speech_dur"] < 0.25: flags.append("empty")
        if row["speech_dur"] > 4 * l["cur_dur"] + 2: flags.append("too_long")
        if row["clip_frac"] > 0.001: flags.append("clipping")
        if row["rms_db"] < -45: flags.append("quiet")
        if asr is not None:
            segs, _ = asr.transcribe(p, language="ko", beam_size=5, vad_filter=False, condition_on_previous_text=False)
            hyp = "".join(s.text for s in segs).strip()
            row["asr"] = hyp; row["cer"] = round(cer(l["text"], hyp), 3)
            if row["cer"] > 0.5: flags.append("asr_mismatch")
        row["flags"] = flags
        rows.append(row)
        print(eng, row, flush=True)
    ok = [r for r in rows if "dur" in r]
    summ = dict(n_ok=len(ok), n_missing=len(rows) - len(ok),
                mean_cer=round(float(np.mean([r["cer"] for r in ok])), 3) if ok and "cer" in ok[0] else None,
                stretch_mean=round(float(np.mean([r["stretch"] for r in ok])), 2) if ok else None,
                stretch_min=min((r["stretch"] for r in ok), default=None),
                stretch_max=max((r["stretch"] for r in ok), default=None),
                n_outside_0_7_1_4=sum(1 for r in ok if not 0.7 <= r["stretch"] <= 1.4),
                sec_per_line=round(float(np.mean([r["gen_s"] for r in ok if r.get("gen_s") is not None])), 2)
                if any(r.get("gen_s") is not None for r in ok) else None,
                load_s=meta.get("load_s"), flagged=sum(1 for r in ok if r["flags"]))
    report[eng] = dict(summary=summ, rows=rows, settings=meta.get("settings"))
json.dump(report, open(os.path.join(OUT, "qc.json"), "w"), ensure_ascii=False, indent=1)

# ---- comparison mp3 ----
def tone(f=880, dur=0.18, amp=0.3):
    t = np.arange(int(SR * dur)) / SR
    return amp * np.sin(2 * np.pi * f * t) * np.minimum(1, np.minimum(t, dur - t) / 0.01)


def lvl(x, target_db=-18):
    if len(x) == 0: return x
    r = np.sqrt((trim(x) ** 2).mean()) + 1e-9
    y = x * (10 ** (target_db / 20) / r)
    pk = np.abs(y).max()
    return y / pk * 0.95 if pk > 0.95 else y


gap = np.zeros(int(SR * 0.5))
parts = []
lab_dir = os.path.join(OUT, "_labels"); os.makedirs(lab_dir, exist_ok=True)
for k, eng in enumerate(engines):
    lp = os.path.join(lab_dir, eng + ".wav")
    try:
        edge_say(f"{k}번. {LABEL[eng]}.", lp, "+0%", "+0Hz", "+0%", "ko-KR-HyunsuMultilingualNeural")
        lab = lvl(load(lp), -22)
    except Exception as e:
        print("label fail", e); lab = np.zeros(1)
    parts += [tone(660), np.zeros(int(SR * 0.08)), tone(990), np.zeros(int(SR * 0.25)), lab, gap]
    d = os.path.join(HERE, "current") if eng == "current" else os.path.join(OUT, eng)
    for l in LINES:
        p = os.path.join(d, l["id"] + ".wav")
        if os.path.exists(p) and os.path.getsize(p) > 100:
            parts += [lvl(trim(load(p))), gap]
    parts.append(np.zeros(int(SR * 0.7)))
y = np.concatenate(parts)
sf.write(os.path.join(OUT, "voice_bakeoff.wav"), y.astype(np.float32), SR)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(OUT, "voice_bakeoff.wav"), "-b:a", "160k",
                os.path.join(OUT, "voice_bakeoff.mp3")], check=True)
os.remove(os.path.join(OUT, "voice_bakeoff.wav"))
print(json.dumps({e: report[e]["summary"] for e in report}, ensure_ascii=False, indent=1))
