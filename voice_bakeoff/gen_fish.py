"""Fish-Speech / OpenAudio: talks to a local tools.api_server (already started on :8080)."""
import sys, os, time, requests, ormsgpack
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vb_common import LINES, Run, clean, make_refs

model = sys.argv[1]
refs = make_refs()
# emotion markers (OpenAudio S1 syntax). Prepended to the text.
TAG = {("adele", "wide"): "(excited)", ("adele", "scream"): "(screaming)", ("adele", "angry"): "(frustrated)",
       ("adele", "whisper"): "(whispering)", ("honey", "deadpan"): "(relaxed)", ("larry", "smug"): "(confident) (in a hurry tone)",
       ("sarko", "scream"): "(shouting)", ("sarko", "angry"): "(angry)", ("narrator", "neutral"): "(soft tone)"}
TEMP = {"adele": 0.85, "honey": 0.7, "larry": 0.8, "sarko": 0.8, "narrator": 0.7}
use_tags = "s1" in model
r = Run("fish", dict(model=model, clone_refs="edge-tts synthetic per-character refs", emotion_tags=(
    {f"{a}/{b}": v for (a, b), v in TAG.items()} if use_tags else "none (v1.5 has no tags)"), temperature=TEMP,
    top_p=0.8, repetition_penalty=1.1, precision="float32 (patched for CPU)"))
r.loaded()
for l in LINES:
    sp = l["speaker"]; wav, rtxt = refs[sp]
    text = clean(l["text"])
    tag = TAG.get((sp, l["emotion"]), "") if use_tags else ""
    payload = dict(text=(tag + " " + text).strip(), references=[dict(audio=open(wav, "rb").read(), text=rtxt)],
                   format="wav", seed=1234, use_memory_cache="on", normalize=False, max_new_tokens=600,
                   chunk_length=200, top_p=0.8, repetition_penalty=1.1, temperature=TEMP[sp])
    t0 = time.time()
    resp = requests.post("http://127.0.0.1:8080/v1/tts", data=ormsgpack.packb(payload),
                         headers={"content-type": "application/msgpack"}, timeout=1200)
    resp.raise_for_status()
    open(r.path(l["id"]), "wb").write(resp.content)
    r.done(l["id"], time.time() - t0, text=payload["text"])
