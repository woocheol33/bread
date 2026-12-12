"""룩데브 v2: duo(나란히) / honey_face / adele_face / sheet(표정표).
python lookdev2.py -- out.png pct mode [samples] [expr_honey] [expr_adele] [fur_density]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import bmesh
from mathutils import Vector
import animals as A
R = math.radians
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if len(argv) > 0 else "/home/user/dejalal/build/lookdev/duo_v2.png"
pct = int(argv[1]) if len(argv) > 1 else 40
mode = argv[2] if len(argv) > 2 else "duo"
samples = int(argv[3]) if len(argv) > 3 else 32
eh = argv[4] if len(argv) > 4 else "neutral"
ea = argv[5] if len(argv) > 5 else "neutral"
fd = float(argv[6]) if len(argv) > 6 else 1.0
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
w = bpy.data.worlds.new("w"); w.use_nodes = True; s.world = w
nt = w.node_tree; sky = nt.nodes.new("ShaderNodeTexSky")
try: sky.sky_type = "NISHITA"
except Exception: pass
try:
    sky.sun_elevation = R(35); sky.sun_rotation = R(140)
except Exception: pass
nt.links.new(sky.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = 0.25
fl = bpy.data.meshes.new("floor"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6); bm.to_mesh(fl); bm.free()
fo = A.link(bpy.data.objects.new("floor", fl)); fo.data.materials.append(A.principled("wood", (0.33, 0.2, 0.12), 0.45))
A.sphere("cyc", 8, A.principled("bg", (0.5, 0.42, 0.36), 0.9), (0, 0, 0))
honey = adele = None
if mode in ("duo", "honey_face", "sheet_honey"):
    honey = A.build_honey((-0.32, 0.25, 0) if mode == "duo" else (0, 0.2, 0), turn=R(55) if mode == "duo" else R(25),
                          fur_density=fd)
if mode in ("duo", "adele_face", "sheet_adele"):
    adele = A.build_adele((0.27, -0.05, 0) if mode == "duo" else (0, 0, 0), turn=R(15) if mode == "duo" else R(20))
if honey: A.set_expression(honey, eh)
if adele: A.set_expression(adele, ea)
if mode == "duo":
    A.honey_talk(honey, 0.3); A.adele_talk(adele, 0.5)
    adele.flip_r.rotation_euler = (0, R(40), 0)
def light(kind, loc, e, size, rot, col=(1,1,1)):
    d = bpy.data.lights.new("l", kind); d.energy = e; d.color = col
    if kind == "AREA": d.size = size
    o = A.link(bpy.data.objects.new("l", d)); o.location = loc; o.rotation_euler = rot; return o
light("AREA", (1.2, -1.5, 1.6), 220, 1.2, (R(50), 0, R(38)), (1, 0.95, 0.88))
light("AREA", (-1.6, -0.4, 1.0), 60, 1.5, (R(70), 0, R(-75)), (0.8, 0.88, 1))
light("AREA", (0.2, 1.6, 1.2), 160, 1.0, (R(-60), 0, R(180)), (1, 0.95, 0.9))
cd = bpy.data.cameras.new("c"); cd.lens = 50; cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.0
cam = A.link(bpy.data.objects.new("cam", cd))
bpy.context.view_layer.update()
if mode == "duo":
    cam.location = (0.05, -1.75, 0.38); tgt = (0.02, 0, 0.3)
elif mode == "honey_face":
    hp = honey.head.matrix_world @ Vector((0, -0.08, 0.01))
    tgt = tuple(hp); cam.location = tuple(hp + Vector((0.05, -0.5, 0.06))); cd.lens = 85; cd.dof.aperture_fstop = 5.6
elif mode == "adele_face":
    hp = adele.head.matrix_world @ Vector((0, -0.02, 0.03))
    tgt = tuple(hp); cam.location = tuple(hp + Vector((0.03, -0.55, 0.03))); cd.lens = 85; cd.dof.aperture_fstop = 5.6
t = A.empty("t", tgt); c = cam.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
cd.dof.focus_object = t; s.camera = cam
s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = samples; s.cycles.use_denoising = True
s.cycles.use_adaptive_sampling = True
s.render.resolution_x = 1080; s.render.resolution_y = 1350 if mode == "duo" else 1080; s.render.resolution_percentage = pct
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
s.render.filepath = out
if os.environ.get("NORENDER"):
    print("built ok"); sys.exit(0)
bpy.ops.render.render(write_still=True)
print("done")
