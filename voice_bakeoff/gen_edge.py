import time
from vb_common import LINES, EDGE, EDGE_EMO, Run, clean, edge_say


def bump(v, d, unit):
    n = int(v.replace(unit, "").replace("%", "")) + d
    return f"{n:+d}{unit}"


r = Run("edge", dict(voices=EDGE, emotion_tweaks=EDGE_EMO, note="Microsoft Edge read-aloud neural voices via edge-tts; prosody via rate/pitch/volume only"))
r.loaded()
for l in LINES:
    e = dict(EDGE[l["speaker"]])
    t = EDGE_EMO.get(l["emotion"], {})
    rate = bump(e["rate"], t.get("rate", 0), "%")
    pitch = bump(e["pitch"], t.get("pitch", 0), "Hz")
    vol = bump(e["volume"], t.get("volume", 0), "%")
    t0 = time.time()
    edge_say(clean(l["text"]), r.path(l["id"]), rate, pitch, vol, e["voice"])
    r.done(l["id"], time.time() - t0, voice=e["voice"], rate=rate, pitch=pitch, volume=vol)
