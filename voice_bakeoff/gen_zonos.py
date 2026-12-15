import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch, torchaudio
from vb_common import LINES, Run, clean, make_refs, patch_torchaudio
patch_torchaudio()

torch.set_num_threads(4)
refs = make_refs()
#        Happiness, Sadness, Disgust, Fear, Surprise, Anger, Other, Neutral
EMO = {"wide": [1, 0.05, 0, 0.05, 0.6, 0, 0.1, 0.05], "scream": [0.1, 0, 0, 0.6, 0.9, 0.4, 0.1, 0],
       "angry": [0, 0.1, 0.2, 0, 0.1, 1, 0.1, 0.05], "whisper": [0.05, 0.7, 0, 0.1, 0, 0, 0.1, 0.4],
       "deadpan": [0.02, 0.05, 0.02, 0, 0, 0, 0.1, 1], "smug": [0.6, 0, 0.05, 0, 0.1, 0, 0.4, 0.2],
       "neutral": [0.05, 0.02, 0, 0, 0, 0, 0.05, 1]}
PITCH = {"adele": 130, "honey": 18, "larry": 70, "sarko": 110, "narrator": 35}
RATE = {"adele": 22, "honey": 11, "larry": 24, "sarko": 18, "narrator": 13}
r = Run("zonos", dict(model="Zyphra/Zonos-v0.1-transformer", language="ko (espeak phonemes)", emotion=EMO,
                      pitch_std=PITCH, speaking_rate=RATE, clone_refs="edge-tts synthetic per-character refs"))
from zonos.model import Zonos
from zonos.conditioning import make_cond_dict
model = Zonos.from_pretrained("Zyphra/Zonos-v0.1-transformer", device="cpu")
spk = {}
for ch, (wav, _) in refs.items():
    w, s = torchaudio.load(wav)
    spk[ch] = model.make_speaker_embedding(w, s)
r.loaded()
for l in LINES:
    sp = l["speaker"]
    torch.manual_seed(421)
    t0 = time.time()
    cond = make_cond_dict(text=clean(l["text"]), speaker=spk[sp], language="ko", emotion=EMO[l["emotion"]],
                          pitch_std=PITCH[sp] * (1.3 if l["emotion"] == "scream" else 1), speaking_rate=RATE[sp],
                          device="cpu")
    codes = model.generate(model.prepare_conditioning(cond), max_new_tokens=86 * 9, disable_torch_compile=True,
                           progress_bar=False)
    wavs = model.autoencoder.decode(codes).cpu()
    torchaudio.save(r.path(l["id"]), wavs[0], model.autoencoder.sampling_rate)
    r.done(l["id"], time.time() - t0)
