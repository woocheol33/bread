import os, time
os.environ["COQUI_TOS_AGREED"] = "1"
import torch
from vb_common import LINES, Run, clean, make_refs, patch_torchaudio
patch_torchaudio()

torch.set_num_threads(4)
refs = make_refs()
SPEED = {"adele": 1.15, "honey": 0.9, "larry": 1.2, "sarko": 1.1, "narrator": 0.95}
EMO_SPEED = {"scream": 1.08, "wide": 1.05, "whisper": 0.92}
TEMP = {"adele": 0.85, "honey": 0.6, "larry": 0.8, "sarko": 0.8, "narrator": 0.65}
r = Run("xtts", dict(model="coqui XTTS-v2 (coqui-tts)", clone_refs="edge-tts synthetic per-character refs",
                     speed=SPEED, emo_speed=EMO_SPEED, temperature=TEMP))
from TTS.api import TTS
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to("cpu")
r.loaded()
for l in LINES:
    sp = l["speaker"]
    t0 = time.time()
    tts.tts_to_file(text=clean(l["text"]), speaker_wav=refs[sp][0], language="ko", file_path=r.path(l["id"]),
                    speed=SPEED[sp] * EMO_SPEED.get(l["emotion"], 1.0), temperature=TEMP[sp])
    r.done(l["id"], time.time() - t0)
