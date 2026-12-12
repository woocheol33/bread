"""래리 룩데브: 허니 옆에 두 발로 선 래리 (스케일 비교) + 얼굴 클로즈업.

    python larry_test.py -- [full|face|both] [percent] [samples]
"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import animals as A
import larry as L
R = math.radians
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
which = argv[0] if argv else "both"
pct = int(argv[1]) if len(argv) > 1 else 40
spp = int(argv[2]) if len(argv) > 2 else 40
OUT = "/home/user/dejalal/build/lookdev"
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
# --- lookdev.py 와 같은 조명/배경
w = bpy.data.worlds.new("w"); w.use_nodes = True; s.world = w
nt = w.node_tree; sky = nt.nodes.new("ShaderNodeTexSky")
try: sky.sky_type = "NISHITA"
except Exception: pass
sky.sun_elevation = R(35); sky.sun_rotation = R(140)
nt.links.new(sky.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = 0.25
fl = bpy.data.meshes.new("floor"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6); bm.to_mesh(fl); bm.free()
fo = A.link(bpy.data.objects.new("floor", fl)); fo.data.materials.append(A.principled("wood", (0.33, 0.2, 0.12), 0.45))
wall = A.sphere("cyc", 8, A.principled("bg", (0.5, 0.42, 0.36), 0.9), (0, 0, 0))
def light(kind, loc, e, size, rot, col=(1, 1, 1)):
    d = bpy.data.lights.new("l", kind); d.energy = e; d.color = col
    if kind == "AREA": d.size = size
    o = A.link(bpy.data.objects.new("l", d)); o.location = loc; o.rotation_euler = rot; return o
light("AREA", (1.2, -1.5, 1.6), 220, 1.2, (R(50), 0, R(38)), (1, 0.95, 0.88))
light("AREA", (-1.6, -0.4, 1.0), 60, 1.5, (R(70), 0, R(-75)), (0.8, 0.88, 1))
light("AREA", (0.2, 1.6, 1.2), 160, 1.0, (R(-60), 0, R(180)), (1, 0.95, 0.9))

t0 = time.time()
larry = L.build_larry((0.25, 0.0, 0), turn=R(-18), pose=("stand" if "stand" in argv else "upright"), fur=("nofur" not in argv))
L.larry_talk(larry, 0.3)
if which in ("full", "both"):
    if not hasattr(A, "Badger"):   # animals.py 가 다른 에이전트에 의해 수정 중일 때 대비
        A.Badger = type("Badger", (), {})
    honey = A.build_honey((-0.4, 0.3, 0), turn=R(60))
    A.honey_talk(honey, 0.1)
print("build %.1fs" % (time.time() - t0))
bpy.context.view_layer.update()

cd = bpy.data.cameras.new("c"); cd.dof.use_dof = True
cam = A.link(bpy.data.objects.new("cam", cd)); s.camera = cam
tgt = A.empty("t")
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
cd.dof.focus_object = tgt
s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = spp; s.cycles.use_denoising = True
s.cycles.use_adaptive_sampling = True
s.render.resolution_x = 1080; s.render.resolution_y = 1350; s.render.resolution_percentage = pct
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"

def shot(path, cam_loc, target, lens, fstop):
    cam.location = cam_loc; tgt.location = target; cd.lens = lens; cd.dof.aperture_fstop = fstop
    s.render.filepath = path
    t = time.time(); bpy.ops.render.render(write_still=True)
    print("RENDER %s %.1fs" % (path, time.time() - t))

if which in ("full", "both"):
    shot(OUT + "/larry.png", (0.0, -1.6, 0.34), (-0.04, 0, 0.25), 45, 4.0)
if which == "body":
    for o in bpy.data.objects:
        if o.name.startswith("honey"): o.hide_render = True
    lp = larry.root.matrix_world.translation
    shot(OUT + "/larry_body.png", (lp.x + 0.1, lp.y - 1.1, 0.33), (lp.x, lp.y, 0.29), 60, 8.0)
if which == "side":   # 네발 자세 확인용 측면
    for o in bpy.data.objects:
        if o.name.startswith("honey"): o.hide_render = True
    lp = larry.root.matrix_world.translation
    shot(OUT + "/larry_side.png", (lp.x + 1.0, lp.y - 0.75, 0.3), (lp.x, lp.y + 0.05, 0.17), 50, 8.0)
if which in ("face", "both"):
    for o in bpy.data.objects:
        if o.name.startswith("honey"): o.hide_render = True
    hp = larry.head.matrix_world.translation
    fwd = (larry.head.matrix_world.to_3x3() @ __import__("mathutils").Vector((0, -1, 0))).normalized()
    eye = hp + fwd * 0.62 + __import__("mathutils").Vector((0.06, 0, 0.03))
    ec = (larry.eyes[0].matrix_world.translation + larry.eyes[1].matrix_world.translation) / 2
    tgt.location = ec; cd.dof.focus_object = tgt
    shot(OUT + "/larry_face.png", tuple(eye), tuple(ec + __import__("mathutils").Vector((0, 0, -0.03))), 85, 8.0)
if which == "face34":   # 3/4 측면 얼굴 (주둥이 길이 확인)
    from mathutils import Matrix, Vector
    for o in bpy.data.objects:
        if o.name.startswith("honey"): o.hide_render = True
    hm = larry.head.matrix_world
    ec = (larry.eyes[0].matrix_world.translation + larry.eyes[1].matrix_world.translation) / 2
    d = (hm.to_3x3() @ Vector((0.75, -1, 0.15))).normalized()
    shot(OUT + "/larry_face34.png", tuple(ec + d * 0.6), tuple(ec + Vector((0, 0, -0.03))), 85, 8.0)
