"""무료 오프라인 한국어 TTS (sherpa-onnx + mimic3 KSS 음성) + 캐릭터별 목소리 변조.

사용:  python tts.py lines.json outdir      (lines.json = [{id, speaker, text, emotion?}])
       python tts.py --say honey "상관없어." out.wav
나중에 MiniMax 등으로 바꿀 때는 같은 파일명(<id>.wav)으로 덮어쓰면 된다.
"""
import json, os, subprocess, sys, tempfile
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "..", "..", "models", "vits-mimic3-ko_KO-kss_low")
SR = 48000

# speaker: TTS 속도, 피치(반음), 포먼트 유지 여부, 후처리
VOICES = {
    "honey":    dict(speed=0.98, pitch=-6.0, keep_formant=False, gravel=0.35, lp=5200, hp=70, gain=1.0),
    "adele":    dict(speed=1.32, pitch=+4.0, keep_formant=False, gravel=0.55, lp=9000, hp=180, gain=1.05),
    "larry":    dict(speed=1.22, pitch=+1.5, keep_formant=True, gravel=0.1, lp=6500, hp=250, nasal=True, gain=1.0),
    "narrator": dict(speed=1.02, pitch=-8.0, keep_formant=False, gravel=0.0, lp=8000, hp=60, reverb=0.25, gain=0.95),
    "sarko":    dict(speed=1.12, pitch=-5.0, keep_formant=False, gravel=0.3, lp=3200, hp=300, reverb=0.45, gain=0.8),
    "dorothy":  dict(speed=1.12, pitch=+2.0, keep_formant=True, gravel=0.0, lp=10000, hp=120, gain=1.0),
}
EMO = {"shout": (1.12, 1.5), "angry": (1.08, 1.0), "sleepy": (0.85, -1.0), "deadpan": (0.95, -0.5),
       "sly": (1.0, 0.5), "scared": (1.15, 2.0), "sad": (0.88, -1.0), "happy": (1.05, 1.0)}
EMO.update(scream=EMO["shout"], shock=EMO["scared"], smug=EMO["sly"], whisper=EMO["sad"], wide=(1.1, 1.5))

_tts = None


def engine():
    global _tts
    if _tts is None:
        import sherpa_onnx
        d = MODEL + "/"
        cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
            vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=d + "ko_KO-kss_low.onnx", tokens=d + "tokens.txt",
                                                       data_dir=d + "espeak-ng-data"), num_threads=2))
        _tts = sherpa_onnx.OfflineTts(cfg)
    return _tts


def _bp(x, lo, hi, sr=SR):
    return sosfilt(butter(2, [lo, hi], "bandpass", fs=sr, output="sos"), x)


def _reverb(x, amt, sr=SR):
    rng = np.random.default_rng(3)
    n = int(sr * 0.9)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 7, n))
    ir = sosfilt(butter(2, 4000, "lowpass", fs=sr, output="sos"), ir)
    wet = fftconvolve(x, ir)[: len(x) + n // 2]
    wet /= np.max(np.abs(wet)) + 1e-9
    out = np.zeros(len(wet)); out[: len(x)] = x
    return out + amt * wet * np.max(np.abs(x))


def synth(text, speaker="honey", emotion=None):
    v = VOICES.get(speaker, VOICES["honey"])
    es, ep = EMO.get(emotion or "", (1.0, 0.0))
    a = engine().generate(text, sid=0, speed=v["speed"] * es)
    x = np.asarray(a.samples, dtype=np.float32)
    x = resample_poly(x, SR, a.sample_rate).astype(np.float32)
    with tempfile.TemporaryDirectory() as td:
        i, o = os.path.join(td, "i.wav"), os.path.join(td, "o.wav")
        sf.write(i, x, SR)
        cmd = ["rubberband", "-q", "--pitch", str(v["pitch"] + ep), "--fine"]
        if v["keep_formant"]:
            cmd.append("--formant")
        subprocess.run(cmd + [i, o], check=True)
        x, _ = sf.read(o)
    x = sosfilt(butter(2, v["hp"], "highpass", fs=SR, output="sos"), x)
    x = sosfilt(butter(4, v["lp"], "lowpass", fs=SR, output="sos"), x)
    if v.get("gravel"):
        g = v["gravel"]
        dist = np.tanh(x * (1 + 6 * g) / (np.max(np.abs(x)) + 1e-9))
        # 거친 질감: 30~60Hz 진폭 떨림 (보컬 프라이 느낌)
        t = np.arange(len(x)) / SR
        flutter = 1 + 0.25 * g * np.sin(2 * np.pi * 38 * t) * (np.random.default_rng(1).random(len(x)) * 0.5 + 0.5)
        x = ((1 - g) * x / (np.max(np.abs(x)) + 1e-9) + g * dist) * flutter
    if v.get("nasal"):
        x = x + 1.2 * _bp(x, 900, 1400)
    if v.get("reverb"):
        x = _reverb(x, v["reverb"])
    # 짧은 무대 잔향 + 정규화 (-1 dBFS)
    x = _reverb(x, 0.06)
    # 앞뒤 무음 잘라내기 (시트콤 템포: 대사 사이 빈틈 최소화)
    env_ = np.convolve(np.abs(x), np.ones(441) / 441, mode="same")
    on = np.where(env_ > 0.02 * env_.max())[0]
    if len(on):
        x = x[max(0, on[0] - int(SR * 0.02)): on[-1] + int(SR * 0.12)]
    pad = np.zeros(int(SR * 0.03))
    x = np.concatenate([pad, x, pad])
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89 * v["gain"]
    return np.clip(x, -0.99, 0.99).astype(np.float32)


def main():
    if sys.argv[1] == "--say":
        sp, text, out = sys.argv[2], sys.argv[3], sys.argv[4]
        sf.write(out, synth(text, sp), SR)
        return
    lines = json.load(open(sys.argv[1]))
    outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    for ln in lines:
        x = synth(ln["text"], ln.get("speaker", "honey"), ln.get("emotion"))
        sf.write(os.path.join(outdir, f"{ln['id']}.wav"), x, SR)
        print(ln["id"], ln.get("speaker"), f"{len(x)/SR:.2f}s", ln["text"])


if __name__ == "__main__":
    main()
