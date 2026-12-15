"""Shared bits for the voice bake-off (runs on GitHub Actions runners)."""
import json, os, re, subprocess, time, faulthandler
faulthandler.enable()


def patch_torchaudio():
    """torchaudio's ffmpeg/sox backends segfault on the runner: force soundfile for load/save."""
    import torchaudio
    _load, _save = torchaudio.load, torchaudio.save
    def load(*a, **k):
        k.setdefault("backend", "soundfile"); return _load(*a, **k)
    def save(*a, **k):
        k.setdefault("backend", "soundfile"); return _save(*a, **k)
    torchaudio.load, torchaudio.save = load, save

HERE = os.path.dirname(os.path.abspath(__file__))
LINES = json.load(open(os.path.join(HERE, "lines.json"), encoding="utf-8"))
REFDIR = os.path.join(HERE, "refs")
OUT = os.path.join(HERE, "out")

# Edge neural voice + prosody per character (also used to make the synthetic reference clips
# for the cloning engines, so no real person's voice is cloned).
EDGE = {
    "adele":    dict(voice="ko-KR-SunHiNeural", rate="+22%", pitch="+35Hz", volume="+0%"),
    "honey":    dict(voice="ko-KR-SunHiNeural", rate="-14%", pitch="-38Hz", volume="+0%"),
    "larry":    dict(voice="ko-KR-InJoonNeural", rate="+28%", pitch="+12Hz", volume="+0%"),
    "sarko":    dict(voice="ko-KR-InJoonNeural", rate="+8%", pitch="-22Hz", volume="+30%"),
    "narrator": dict(voice="ko-KR-HyunsuMultilingualNeural", rate="-10%", pitch="-8Hz", volume="+0%"),
    "dorothy":  dict(voice="ko-KR-SunHiNeural", rate="+5%", pitch="+10Hz", volume="+0%"),
}
# per-emotion tweaks on top (edge only)
EDGE_EMO = {
    "scream": dict(rate=+10, pitch=+25, volume=+30), "wide": dict(rate=+5, pitch=+15, volume=+15),
    "angry": dict(rate=+6, pitch=+10, volume=+20), "whisper": dict(rate=-12, pitch=-10, volume=-25),
}

# Reference texts (spoken by edge to build per-character prompt clips)
REF_TEXT = {
    "adele": "와아! 여기가 우리 집이야? 진짜 최고야! 돌도 많고, 생선도 많고, 완전 완벽해!",
    "honey": "그래. 상관없어. 난 그냥 여기서 잘게. 꿀 있으면 깨워.",
    "larry": "자자, 좋은 물건 들어왔어요! 오늘만 이 가격! 놓치면 후회합니다, 손님!",
    "sarko": "야! 거기 아래층! 조용히 좀 해! 지금 몇 시인 줄 알아?!",
    "narrator": "남극의 아델리펭귄은 작은 돌멩이 하나에도 목숨을 건다. 그것은 사랑의 증거이기 때문이다.",
}


def clean(text):
    t = text.replace("……", "...").replace("…", "...").replace("—", "...").replace('"', "")
    t = re.sub(r"\.{4,}", "...", t).strip()
    if t.startswith("..."):
        t = t[3:].strip()
    return t


def ffwav(src, dst, sr=24000):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", str(sr), dst], check=True)


def edge_say(text, out_wav, rate, pitch, volume, voice):
    import asyncio, edge_tts
    mp3 = out_wav[:-4] + ".mp3"
    for k in range(4):
        try:
            asyncio.run(edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=volume).save(mp3))
            break
        except Exception as e:
            print("edge retry", k, e); time.sleep(3 + 5 * k)
    ffwav(mp3, out_wav); os.remove(mp3)


def make_refs():
    os.makedirs(REFDIR, exist_ok=True)
    for ch, txt in REF_TEXT.items():
        p = os.path.join(REFDIR, ch + ".wav")
        if not os.path.exists(p):
            e = EDGE[ch]
            edge_say(txt, p, e["rate"], e["pitch"], e["volume"], e["voice"])
            open(os.path.join(REFDIR, ch + ".txt"), "w", encoding="utf-8").write(txt)
    return {ch: (os.path.join(REFDIR, ch + ".wav"), REF_TEXT[ch]) for ch in REF_TEXT}


class Run:
    """Collect per-line timings + settings, write meta.json."""
    def __init__(self, engine, settings):
        self.engine = engine
        self.dir = os.path.join(OUT, engine)
        os.makedirs(self.dir, exist_ok=True)
        self.meta = dict(engine=engine, settings=settings, lines={}, load_s=None)
        self.t0 = time.time()

    def loaded(self):
        self.meta["load_s"] = round(time.time() - self.t0, 1)
        self.save()

    def path(self, lid):
        return os.path.join(self.dir, lid + ".wav")

    def done(self, lid, secs, **kw):
        self.meta["lines"][lid] = dict(gen_s=round(secs, 2), **kw)
        print(f"[{self.engine}] {lid} {secs:.1f}s {kw}", flush=True)
        self.save()

    def save(self):
        json.dump(self.meta, open(os.path.join(self.dir, "meta.json"), "w"), ensure_ascii=False, indent=1)
