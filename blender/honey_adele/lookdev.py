"""두 주인공 룩데브: 실사 조명(하늘 텍스처 + 키라이트)에서 나란히."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import animals as A
R = math.radians
out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/home/user/dejalal/build/lookdev/duo.png"
scale = int(sys.argv[sys.argv.index("--") + 2]) if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2 else 50
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
w = bpy.data.worlds.new("w"); w.use_nodes = True; s.world = w
nt = w.node_tree; sky = nt.nodes.new("ShaderNodeTexSky")
try: sky.sky_type = "NISHITA"
except Exception: pass
sky.sun_elevation = R(35); sky.sun_rotation = R(140)
nt.links.new(sky.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = 0.25
fl = bpy.data.meshes.new("floor"); import bmesh; bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6); bm.to_mesh(fl); bm.free()
fo = A.link(bpy.data.objects.new("floor", fl)); fo.data.materials.append(A.principled("wood", (0.33, 0.2, 0.12), 0.45))
wall = A.sphere("cyc", 8, A.principled("bg", (0.5, 0.42, 0.36), 0.9), (0, 0, 0), scale=(1, 1, 1))
for p in wall.data.polygons: p.use_smooth = True
wall.data.flip_normals() if hasattr(wall.data, "flip_normals") else None
honey = A.build_honey((-0.32, 0.25, 0), turn=R(55))
adele = A.build_adele((0.27, -0.05, 0), turn=R(15))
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
cam = A.link(bpy.data.objects.new("cam", cd)); cam.location = (0.05, -1.75, 0.38)
t = A.empty("t", (0.02, 0, 0.3)); c = cam.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
cd.dof.focus_object = t; s.camera = cam
s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = 48; s.cycles.use_denoising = True
s.cycles.use_adaptive_sampling = True
s.render.resolution_x = 1080; s.render.resolution_y = 1350; s.render.resolution_percentage = scale
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
s.render.filepath = out
bpy.ops.render.render(write_still=True)
print("done")
