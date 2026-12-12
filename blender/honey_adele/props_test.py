"""EP1 소품 전체 룩데브: 나무 테이블 위에 모든 소품을 늘어놓고 렌더.

    python props_test.py -- [which] [pct] [samples]
    which: all | contract | smalls | snake | every (기본 every = 세 장 모두)
출력: /home/user/dejalal/build/props/{all,contract,smalls,snake}.png
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402

import animals as A  # noqa: E402
import props as P  # noqa: E402

R = math.radians
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
which = argv[0] if len(argv) > 0 else "every"
pct = int(argv[1]) if len(argv) > 1 else 40
spp = int(argv[2]) if len(argv) > 2 else 32
OUT = "/home/user/dejalal/build/props"
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene

# ---- 월드: 어두운 따뜻한 실내
w = bpy.data.worlds.new("w")
w.use_nodes = True
s.world = w
w.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.26, 0.21, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.12

# ---- 테이블 (상판 윗면 z=0) + 뒷벽
import bmesh  # noqa: E402
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
me = bpy.data.meshes.new("table")
bm.to_mesh(me)
bm.free()
table = A.link(bpy.data.objects.new("table", me))
table.scale = (1.9, 1.15, 0.04)
table.location = (0, 0.05, -0.02)
me.materials.append(P.mat_wood("tbl_wood", (0.30, 0.17, 0.08), 5.0, 0.45, 0.35))
bpy.context.view_layer.objects.active = table
table.select_set(True)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
P._mod_bevel(table, 0.004, 3)
wall = A.link(bpy.data.objects.new("wall", bpy.data.meshes.new("wall")))
wall.data.from_pydata([(-3, 1.2, -1), (3, 1.2, -1), (3, 1.2, 2.5), (-3, 1.2, 2.5)], [], [(0, 1, 2, 3)])
wall.data.materials.append(A.principled("wallm", (0.42, 0.2, 0.14), 0.85))

# ---- 소품 배치
t0 = time.time()
P.pizza_box_contract((-0.55, 0.28, 0), (0, 0, R(4)), show_stamp=True)
nest = P.pebble_nest((0.07, 0.36, 0))
P.shiniest_pebble((0.07, 0.36, 0.019))
P.adele_backpack((0.62, 0.28, 0), (0, 0, R(180 - 20)))
P.honey_jar((-0.2, -0.02, 0))
P.spoon((-0.06, -0.06, 0), (0, 0, R(-30)), honey=True)
P.water_bowl((0.2, 0.02, 0))
P.rubber_snake((0.58, -0.07, 0), (0, 0, R(-20)), mode="coil")
P.coaster((-0.62, -0.17, 0))
hc = P.honeycomb_chunk((-0.40, -0.22, 0.036), (R(-60), 0, R(15)))
P.bee((-0.36, -0.26, 0.10), (R(-10), 0, R(30)), scale=1.0)
P.pebble_pile(14, (-0.02, -0.26, 0), 0.07, seed=3)
P.smallest_pebble((0.08, -0.33, 0.006))
P.padlock((0.17, -0.27, 0), (0, 0, R(10)))
P.bottlecap_stamp((0.29, -0.29, 0), (0, 0, R(-20)))
P.sardine((0.47, -0.30, 0.011), (R(0), R(90), R(-15)))
build_s = time.time() - t0
print(f"[props_test] build {build_s:.1f}s, objects={len(bpy.data.objects)}")


# ---- 조명 (lookdev 와 같은 3점 + 따뜻한 시트콤 키)
def light(kind, loc, e, size, target, col=(1, 1, 1)):
    d = bpy.data.lights.new("l", kind)
    d.energy = e
    d.color = col
    if kind == "AREA":
        d.size = size
    o = A.link(bpy.data.objects.new("l", d))
    o.location = loc
    c = o.constraints.new("TRACK_TO")
    c.target = target
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return o


ctr = A.empty("ctr", (0, 0.02, 0))
light("AREA", (-1.1, -1.3, 1.6), 70, 1.2, ctr, (1.0, 0.9, 0.78))
light("AREA", (1.6, -0.6, 0.9), 18, 1.5, ctr, (0.82, 0.88, 1.0))
light("AREA", (0.3, 1.0, 1.3), 45, 1.0, ctr, (1.0, 0.92, 0.82))

s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.samples = spp
s.cycles.use_denoising = True
s.cycles.use_adaptive_sampling = True
s.cycles.max_bounces = 10
s.cycles.transmission_bounces = 10
s.cycles.glossy_bounces = 4
s.cycles.caustics_reflective = False
s.cycles.caustics_refractive = False
s.render.use_persistent_data = False
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.render.resolution_percentage = pct


def cam(name, loc, target, lens, rx, ry, fstop=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    o = A.link(bpy.data.objects.new(name, cd))
    o.location = loc
    t = A.empty(name + "_t", target)
    c = o.constraints.new("TRACK_TO")
    c.target = t
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_object = t
    return o, rx, ry


shots = {
    "all": cam("cam_all", (0, -1.2, 0.95), (0, 0.03, 0.0), 32, 1600, 1200),
    "contract": cam("cam_contract", (-0.55, -0.12, 0.62), (-0.55, 0.27, 0.03), 50, 1080, 1350),
    "smalls": cam("cam_smalls", (-0.38, -0.72, 0.30), (-0.36, -0.20, 0.03), 50, 1600, 900, 5.6),
    "right": cam("cam_right", (0.52, -0.95, 0.42), (0.52, -0.12, 0.08), 45, 1080, 1350, 5.6),
    "fish": cam("cam_fish", (0.40, -0.62, 0.22), (0.42, -0.30, 0.01), 60, 1600, 900, 4.0),
    "mid": cam("cam_mid", (0.0, -0.80, 0.30), (0.02, -0.12, 0.03), 50, 1600, 900, 5.6),
}
todo = list(shots) if which == "every" else which.split(",")
for k in todo:
    o, rx, ry = shots[k]
    s.camera = o
    s.render.resolution_x, s.render.resolution_y = rx, ry
    s.render.filepath = f"{OUT}/{k}.png"
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"[props_test] {k}: {time.time() - t1:.1f}s  ({rx * pct // 100}x{ry * pct // 100}, {spp} spp)")
