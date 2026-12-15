"""CosyVoice3 (Fun-CosyVoice3-0.5B), zero-shot timbre from edge refs + instruct for emotion.
Run from inside the CosyVoice checkout: python /path/gen_cosy.py <model_dir> <engine_name>"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.getcwd())
sys.path.append("third_party/Matcha-TTS")
import torch, torchaudio
from vb_common import LINES, Run, clean, make_refs, patch_torchaudio
patch_torchaudio()

torch.set_num_threads(4)
model_dir, name = sys.argv[1], sys.argv[2]
refs = make_refs()
SYS = "You are a helpful assistant."
INS = {
    "loud": "Please say a sentence as loudly as possible.",
    "soft": "Please say a sentence in a very soft voice.",
    "fast": "请用尽可能快地语速说一句话。",
    "slow": "请用尽可能慢地语速说一句话。",
    "happy": "请非常开心地说一句话。",
    "angry": "请非常生气地说一句话。",
    "sad": "请非常伤心地说一句话。",
}
# (speaker, emotion) -> instruct key, None = plain zero-shot (prosody copied from the ref clip)
PLAN = {("adele", "wide"): "happy", ("adele", "scream"): "loud", ("adele", "angry"): "angry",
        ("adele", "whisper"): "soft", ("larry", "smug"): "fast", ("sarko", "scream"): "loud",
        ("sarko", "angry"): "angry"}
r = Run(name, dict(model=os.path.basename(model_dir), clone_refs="edge-tts synthetic per-character refs",
                   instruct_plan={f"{a}/{b}": v for (a, b), v in PLAN.items()}, instructs=INS,
                   default="zero_shot (ref prosody)", text_frontend=False))
from cosyvoice.cli.cosyvoice import AutoModel
cv = AutoModel(model_dir=model_dir)
is3 = "3" in os.path.basename(model_dir)
r.loaded()
for l in LINES:
    sp = l["speaker"]; wav, rtxt = refs[sp]
    text = clean(l["text"])
    key = PLAN.get((sp, l["emotion"]))
    t0 = time.time()
    if key:
        ins = (SYS + " " + INS[key] + "<|endofprompt|>") if is3 else (INS[key] + "<|endofprompt|>")
        gen = cv.inference_instruct2(text, ins, wav, stream=False, text_frontend=False)
    else:
        pt = (SYS + "<|endofprompt|>" + rtxt) if is3 else rtxt
        gen = cv.inference_zero_shot(text, pt, wav, stream=False, text_frontend=False)
    chunks = [j["tts_speech"] for j in gen]
    torchaudio.save(r.path(l["id"]), torch.cat(chunks, dim=1), cv.sample_rate)
    r.done(l["id"], time.time() - t0, mode=key or "zero_shot")
