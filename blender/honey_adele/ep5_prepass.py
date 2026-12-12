"""5화 사전 렌더: 노트북 화면용 동물원 라이브캠 스틸 + 수배 전단 허니 사진 → build/ep5/assets/*.png
python ep5_prepass.py -- [samples=24] [fur=0.3]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine as E
import ep5_cuts as C
import ep5_assets as X

args = dict(a.split("=", 1) for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []))
S = E.Stage(5, fur=float(args.get("fur", 0.3)), setup=C.setup, need_larry=True)
sc = S.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(args.get("samples", 24)); sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
R = math.radians
out = X.ASSET_DIR
os.makedirs(out, exist_ok=True)
import animals as A
# 1) 동물원 라이브캠 스틸 (16:10)
S.reset()
d = S.extra["dorothy"]
S.place(d, 80.22, 0.42, R(-8))
A.set_expression_mix(d, {"neutral": 1.0}); A.blink(d, 0.0)
X.zoo_hole(S, 0.0)
S.set_cam(E.Cam((80.12, -0.6, 0.78), (80.2, 0.45, 0.33), 26))
S.cam_obj.data.sensor_fit = "HORIZONTAL"; S.cam_obj.data.sensor_width = 36
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 640, 400, 100
sc.render.filepath = f"{out}/zoo_screen.png"
S.bpy.ops.render.render(write_still=True)
if args.get("only") == "zoo":
    sys.exit(0)
# 2) 허니 머그샷 (6:5)
S.reset()
S.place(S.honey, 80.0, 1.05, 0.0, 0.0)
A.set_expression_mix(S.honey, {"deadpan": 1.0}); A.blink(S.honey, 0.0); A.honey_talk(S.honey, 0.0)
S.set_cam(E.Cam((80.0, -0.3, 0.3), (80.0, 0.7, 0.25), 85))
sc.render.resolution_x, sc.render.resolution_y = 600, 500
sc.render.filepath = f"{out}/honey_mug.png"
S.bpy.ops.render.render(write_still=True)
print("done")
