"""EP2 화면 텍스처 미리 렌더 (한 번만 실행): 휴대폰 배송 사진 + 노트북 야간 투시 영상 원본.

    python ep2_screens.py            → /home/user/dejalal/build/ep2/tex/{photo,nv_night_A,nv_day_B}.png
그 다음 ep2_screens_post.py (시스템 python + PIL) 가 야간투시 효과/타임스탬프 프레임을 만든다.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import animals as A
import set_apartment as SA
import assets_ep2 as E

R = math.radians
OUT = "/home/user/dejalal/build/ep2/tex"
os.makedirs(OUT, exist_ok=True)
Z = E.Z_LAND


def scene(mode, turtle_xy, turtle_rot, pkg=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    E._PKG.clear()
    sd = E.build_ep2_set(mode, hallway=False)
    for p in sd["rig"]["packages"]:
        p.location = (0, 50, -10)
    if pkg:
        pb = sd["rig"]["pebble_box"]
        pb.location = (0.25, -0.75, Z)
        pb.rotation_euler = (0, 0, R(-6))
    t = E.build_turtle((turtle_xy[0], turtle_xy[1], Z), turtle_rot)
    E.turtle_close(t, 1.0)
    s = bpy.context.scene
    s.cycles.samples = 24
    s.render.threads_mode = "FIXED"; s.render.threads = 2
    return sd, s


def shot(sd, s, loc, tgt, lens, w, h, path):
    sd["cams"]["shot"] = (loc, tgt, lens)
    SA.make_camera(sd, "shot")
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


A_XY, B_XY = (-0.42, -0.5), (-0.2, -0.74)
# 1) 배송 사진 (낮, 세로 9:16) — 상자 + 화분 옆 '돌'
if not os.path.exists(f"{OUT}/photo.png"):
  sd, s = scene("day", A_XY, R(-20))
  shot(sd, s, (0.25, -4.0, 2.05), (-0.05, -0.75, Z + 0.1), 30, 540, 960, f"{OUT}/photo.png")
# 2) 야간 투시 원본: 밤, 거북 A / 낮, 거북 B (보안카메라 시점 16:10)
POV = ((0.25, -0.15, Z + 2.0), (-0.2, -1.3, Z + 0.0), 17)
if not os.path.exists(f"{OUT}/nv_night_A.png"):
  sd, s = scene("night", A_XY, R(-20), pkg=False)
  shot(sd, s, *POV, 640, 400, f"{OUT}/nv_night_A.png")
sd, s = scene("day", B_XY, R(15), pkg=False)
shot(sd, s, *POV, 640, 400, f"{OUT}/nv_day_B.png")
print("done")
