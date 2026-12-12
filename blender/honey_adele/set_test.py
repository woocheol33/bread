"""세트 테스트 렌더: 아파트 + 허니 + 아델 → build/set/{wide,two_shot}.png

    python set_test.py -- [mode=day|night] [pct=30] [samples=24] [cams=wide,two_shot] [hole=0|1] [fur=0.3]
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402

import animals as A  # noqa: E402
import set_apartment as S  # noqa: E402

R = math.radians
args = dict(a.split("=", 1) for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []))
mode = args.get("mode", "day")
pct = int(args.get("pct", 30))
samples = int(args.get("samples", 24))
cams = args.get("cams", "wide,two_shot").split(",")
hole = args.get("hole", "0") == "1"
fur = float(args.get("fur", 0.3))
out_dir = "/home/user/dejalal/build/set"
os.makedirs(out_dir, exist_ok=True)

t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
sd = S.build_apartment(mode)
AN = sd["anchors"]
if hole:
    pieces = S.make_floor_hole(sd, AN["floor_hole_spot"])
    # 조각 몇 개를 들어 올려 '터지는 순간' 확인
    for i, p in enumerate(pieces):
        p.location.z += 0.05 + 0.04 * (i % 4)
        p.rotation_euler = (R(25 * ((i % 3) - 1)), R(30 * ((i % 2) * 2 - 1)), R(10 * i))
honey = A.build_honey((AN["honey_mark"][0], AN["honey_mark"][1], 0), turn=R(-40), fur=fur > 0, fur_density=fur)
adele = A.build_adele((AN["adele_mark"][0], AN["adele_mark"][1], 0), turn=R(25))
A.honey_talk(honey, 0.2)
A.adele_talk(adele, 0.5)
adele.flip_r.rotation_euler = (0, R(35), 0)
print(f"build {time.time() - t0:.1f}s")

s = bpy.context.scene
s.cycles.samples = samples
s.render.resolution_percentage = pct
s.render.use_persistent_data = False
s.render.threads_mode = "FIXED"
s.render.threads = 4
for key in cams:
    S.make_camera(sd, key, dof=(key != "wide"), fstop=5.6)
    s.render.filepath = os.path.join(out_dir, f"{key}{'' if mode == 'day' else '_' + mode}{args.get('tag', '')}.png")
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"render {key}: {time.time() - t1:.1f}s -> {s.render.filepath}")
