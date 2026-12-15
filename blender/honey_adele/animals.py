"""허니(벌꿀오소리) & 아델(아델리펭귄) — 실사풍 캐릭터 (시리즈 고정 디자인).

표정: set_expression(rig, name, amt) — neutral/deadpan/angry/shock/smug/sleepy/wide.
깜빡임: blink(rig, amt) (옛 blink(rig.eyes, amt) 도 동작). 말하기: honey_talk / adele_talk.
키프레임: key_face(rig, frame).

몸은 메타볼로 유기적인 형태를 만든 뒤 메시로 바꾼다.
허니: 파티클 털(검은 몸 + 정수리~꼬리 은회색 망토).
아델: 짧은 깃털 셰이더(검은 등·머리, 흰 배, 흰 눈테), 분홍 발, 검은 부리.
둘 다 -Y 방향(카메라 쪽)을 바라본다. 단위는 미터(실제 크기).
"""
import math

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

R = math.radians


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None))
    e.location = loc
    e.rotation_euler = rot
    if parent:
        e.parent = parent
    return e


def meta(name, elems, res=0.012, parent=None, loc=(0, 0, 0), smooth=True):
    """elems: (type, (x,y,z), radius, size(x,y,z) or None, rot_euler or None, stiffness)."""
    mb = bpy.data.metaballs.new(name + "_mb")
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = 0.6
    for t, co, r, size, rot, stiff in elems:
        e = mb.elements.new(type=t)
        e.co = co
        e.radius = r
        e.stiffness = stiff
        if size:
            e.size_x, e.size_y, e.size_z = size
        if rot:
            q = __import__("mathutils").Euler(rot).to_quaternion()
            e.rotation = q
    tmp = link(bpy.data.objects.new(name + "_tmp", mb))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.metaballs.remove(mb)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = link(bpy.data.objects.new(name, me))
    ob.location = loc
    if parent:
        ob.parent = parent
    return ob


def principled(name, color, rough=0.5, sss=0.0, sheen=0.0, coat=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.01
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Roughness"].default_value = 0.35
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    return m


def sphere(name, r, m, loc, parent=None, scale=(1, 1, 1), seg=24, rot=(0, 0, 0)):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = link(bpy.data.objects.new(name, me))
    ob.location, ob.scale, ob.rotation_euler = loc, scale, rot
    ob.data.materials.append(m)
    if parent:
        ob.parent = parent
    return ob


def cone(name, r1, r2, h, m, loc, parent=None, rot=(0, 0, 0), scale=(1, 1, 1), seg=16):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = link(bpy.data.objects.new(name, me))
    ob.location, ob.rotation_euler, ob.scale = loc, rot, scale
    ob.data.materials.append(m)
    if parent:
        ob.parent = parent
    return ob


def torus(name, R_, r, m, loc, parent=None, rot=(0, 0, 0), scale=(1, 1, 1)):
    import bmesh
    bm = bmesh.new()
    seg, ring = 24, 8
    rows = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        row = []
        for j in range(ring):
            b = 2 * math.pi * j / ring
            row.append(bm.verts.new(((R_ + r * math.cos(b)) * math.cos(a), (R_ + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        rows.append(row)
    for i in range(seg):
        for j in range(ring):
            bm.faces.new((rows[i][j], rows[(i + 1) % seg][j], rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = link(bpy.data.objects.new(name, me))
    ob.location, ob.rotation_euler, ob.scale = loc, rot, scale
    ob.data.materials.append(m)
    if parent:
        ob.parent = parent
    return ob


# ===================================================================== 털
def hair_material(name, melanin, redness=0.05, rough=0.35, random_color=0.15):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    h.parametrization = "MELANIN"
    h.inputs["Melanin"].default_value = melanin
    h.inputs["Melanin Redness"].default_value = redness
    h.inputs["Roughness"].default_value = rough
    h.inputs["Radial Roughness"].default_value = 0.4
    h.inputs["Coat"].default_value = 0.15
    h.inputs["Random Color"].default_value = random_color
    h.inputs["Random Roughness"].default_value = 0.2
    nt.links.new(h.outputs[0], out.inputs[0])
    return m


def hair_color_material(name, color, rough=0.35, random_rough=0.25):
    """색을 직접 지정하는 털(은회색 망토처럼 멜라닌으로는 누렇게 뜨는 색)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    h.parametrization = "COLOR"
    info = nt.nodes.new("ShaderNodeHairInfo")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (color[0] * 0.55, color[1] * 0.55, color[2] * 0.55, 1)
    ramp.color_ramp.elements[1].color = (*color, 1)
    ramp.color_ramp.elements[0].position = 0.15
    nt.links.new(info.outputs["Random"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], h.inputs["Color"])
    h.inputs["Roughness"].default_value = rough
    h.inputs["Radial Roughness"].default_value = 0.45
    h.inputs["Coat"].default_value = 0.1
    h.inputs["Random Roughness"].default_value = random_rough
    nt.links.new(h.outputs[0], out.inputs[0])
    return m


def add_fur(ob, vgroup, mat_index, count, length, align=(0, 0.6, -0.15), children=6, root=0.0006, seed=0, clump=0.3):
    md = ob.modifiers.new(f"fur_{vgroup}", "PARTICLE_SYSTEM")
    ps = md.particle_system
    ps.seed = seed
    s = ps.settings
    s.type = "HAIR"
    s.count = count
    s.hair_length = length
    s.emit_from = "FACE"
    s.use_advanced_hair = False   # 길이 = hair_length (미터) 그대로
    s.material = mat_index
    s.root_radius = root
    s.tip_radius = 0.0
    s.radius_scale = 1.0
    s.child_type = "INTERPOLATED"
    s.child_percent = 2
    s.length_random = 0.3
    s.rendered_child_count = children
    s.child_length = 1.0
    s.child_length_threshold = 0.25
    s.clump_factor = clump
    s.clump_shape = -0.3
    s.roughness_1 = 0.002
    s.roughness_2 = 0.0015
    s.roughness_endpoint = 0.004
    s.kink = "NO"
    s.display_step = 3
    s.render_step = 4
    ps.vertex_group_density = vgroup
    return ps


# ===================================================================== 공용 조형 도구
def _mesh_from(name, verts, faces, mats, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1),
               smooth=True, subsurf=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    for p in me.polygons:
        p.use_smooth = smooth
    ob = link(bpy.data.objects.new(name, me))
    ob.location, ob.rotation_euler, ob.scale = loc, rot, scale
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        ob.data.materials.append(m)
    if parent:
        ob.parent = parent
    if subsurf:
        md = ob.modifiers.new("subd", "SUBSURF")
        md.levels = md.render_levels = subsurf
    return ob


def loft(name, rings, mats, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), cap0=True, cap1=True, subsurf=0):
    """rings: 같은 개수의 점으로 된 닫힌 단면 리스트(Vector). 양 끝은 중심점 부채꼴로 막는다."""
    n = len(rings[0])
    verts, faces = [], []
    for r in rings:
        verts.extend(r)
    for i in range(len(rings) - 1):
        a, b = i * n, (i + 1) * n
        for j in range(n):
            k = (j + 1) % n
            faces.append((a + j, a + k, b + k, b + j))
    if cap0:
        c = len(verts)
        verts.append(sum(rings[0], Vector()) / n)
        for j in range(n):
            faces.append((c, (j + 1) % n, j))
    if cap1:
        c = len(verts)
        verts.append(sum(rings[-1], Vector()) / n)
        a = (len(rings) - 1) * n
        for j in range(n):
            faces.append((c, a + j, a + (j + 1) % n))
    return _mesh_from(name, verts, faces, mats, parent, loc, rot, subsurf=subsurf)


def tube(name, path, radii, mats, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=10, side=Vector((1, 0, 0)),
         subsurf=0):
    """경로(점 리스트)를 따라 타원 단면(rx: side 방향, rz: 그 수직)을 쓸어 만든 관. 발톱·꼬리·지느러미."""
    rings = []
    m = len(path)
    for i, p in enumerate(path):
        t = (path[min(i + 1, m - 1)] - path[max(i - 1, 0)]).normalized()
        sd = (side - t * side.dot(t)).normalized()
        up = t.cross(sd).normalized()
        rx, rz = radii[i]
        rings.append([p + sd * (rx * math.cos(2 * math.pi * j / seg)) + up * (rz * math.sin(2 * math.pi * j / seg))
                      for j in range(seg)])
    return loft(name, rings, mats, parent, loc, rot, subsurf=subsurf)


def arc_path(length, a0, a1, n=8, plane="YZ"):
    """앞(-Y)으로 뻗다가 아래(-Z)로 휘는 호. a0→a1: 수평 아래로 꺾이는 각도(도)."""
    pts = [Vector((0, 0, 0))]
    ds = length / n
    for i in range(n):
        a = R(a0 + (a1 - a0) * (i + 0.5) / n)
        pts.append(pts[-1] + Vector((0, -math.cos(a), -math.sin(a))) * ds)
    return pts


def claw_mesh(name, length, r0, mat, parent, loc, rot=(0, 0, 0), a0=10, a1=70, flat=0.55):
    """휘어진 발톱: 뿌리 굵고 끝이 뾰족, 좌우로 납작(flat)."""
    path = arc_path(length, a0, a1, 8)
    radii = []
    for i in range(len(path)):
        t = i / (len(path) - 1)
        r = r0 * (1 - t) ** 0.85 + 0.00015
        radii.append((r * flat, r))
    return tube(name, path, radii, mat, parent, loc, rot, seg=10)


def bvh_of(ob):
    me = ob.data
    return BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])


def surf_hit(ob, origin, direction, tree=None):
    """ob 로컬 좌표: origin(몸 안쪽)에서 direction으로 쏴서 표면 위치·노멀."""
    tree = tree or bvh_of(ob)
    loc, nrm, _, _ = tree.ray_cast(Vector(origin), Vector(direction).normalized())
    if loc is None:
        return Vector(origin), Vector(direction).normalized()
    if nrm.dot(Vector(direction)) < 0:
        nrm = -nrm
    return loc, nrm.normalized()


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _quat_look(look, up=Vector((0, 0, 1))):
    """로컬 -Y가 look, 로컬 Z가 위쪽에 가깝도록."""
    return Vector(look).normalized().to_track_quat("-Y", "Z")


def half_sphere(name, r, mat, parent, seg=24):
    """z>=0 반구(바닥 막힘): 눈꺼풀."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    kill = [v for v in bm.verts if v.co.z < -1e-6]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    for v in bm.verts:
        if abs(v.co.z) < 1e-5:
            v.co.z = 0.0
    edges = [e for e in bm.edges if e.is_boundary]
    res = bmesh.ops.contextual_create(bm, geom=edges)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = abs(p.normal.z + 1) > 1e-3
    ob = link(bpy.data.objects.new(name, me))
    ob.data.materials.append(mat)
    ob.parent = parent
    return ob


# ===================================================================== 눈 + 눈꺼풀 (표정 시스템)
_EYE_OWNER = {}   # 눈 오브젝트 이름 -> rig (옛 blink(eyes, amt) 호출 지원)


def make_eye(rig, parent, center, look, r, eye_mat, lid_mat, side, lid_scale=1.16, eye_scale=(1, 1, 1)):
    """eye_ctl(스케일=눈 크게) > eye(구) + lid_piv(위 눈꺼풀, X회전=감기, Y회전=기울기)."""
    ctl = empty(f"{rig.kind}_eye_ctl", tuple(center), parent)
    ctl.rotation_mode = "QUATERNION"
    ctl.rotation_quaternion = _quat_look(look)
    e = sphere("eye", r, eye_mat, (0, 0, 0), ctl, eye_scale, seg=32)
    piv = empty(f"{rig.kind}_lid", (0, 0, 0), ctl)
    lid = half_sphere("eyelid", r * lid_scale, lid_mat, piv)
    lid.scale = eye_scale
    rig.eye_ctls.append(ctl)
    rig.lids.append((piv, side))
    rig.eyes.append(e)
    _EYE_OWNER[e.name] = rig
    return ctl, e


EXPRESSIONS = {
    # lid: 위 눈꺼풀 감김(0=완전히 뜸, 1=감음), tilt: +면 안쪽 끝이 내려감(화남), -면 바깥쪽(시큰둥/졸림)
    # eye: 눈알 스케일, ring: 아델 흰 눈테 스케일, brow: 아델 눈테 위를 검은 깃털이 덮는 정도(눈썹)
    # crest: 아델 뒷머리 깃털 세우기, ear: 허니 귀 젖히기, jaw: 입 벌림 기본값(talk 와 더해짐)
    "honey": {
        "neutral": dict(lid=0.30, tilt=0, eye=1.0, ear=0.0, jaw=0.0),
        "deadpan": dict(lid=0.52, tilt=0, eye=1.0, ear=0.0, jaw=0.0),
        "angry": dict(lid=0.46, tilt=32, eye=1.0, ear=1.0, jaw=0.08),
        "shock": dict(lid=0.0, tilt=-4, eye=1.22, ear=-0.5, jaw=0.35),
        "smug": dict(lid=0.50, tilt=-12, eye=0.95, ear=0.0, jaw=0.0),
        "sleepy": dict(lid=0.74, tilt=-8, eye=1.0, ear=0.3, jaw=0.0),
        "wide": dict(lid=0.0, tilt=0, eye=1.3, ear=-0.3, jaw=0.0),
    },
    "adele": {
        # 추가 키 — pupil: 눈동자(검은 눈알) 배율(작을수록 흰자 많이 = 놀람), ring_h: 흰 눈테 세로 배율(납작/길쭉),
        # cheek: 아래에서 올라오는 볼(웃는 눈 ^^), look_x/look_z: 눈동자 방향(-1..1, +x = 아델의 오른쪽, +z = 위),
        # body_w/body_h: 몸통 부풀림·늘임(엔진이 body 스케일에 곱함), eye 는 예전 호환(눈알 전체 배율)
        "neutral": dict(lid=0.0, tilt=0, eye=1.0, ring=1.0, brow=0.0, brow_tilt=0, crest=0.0, jaw=0.0),
        "deadpan": dict(lid=0.5, tilt=0, eye=1.0, ring=1.0, brow=0.62, brow_tilt=0, crest=0.0, jaw=0.0, pupil=0.95,
                        cheek=0.12),
        "angry": dict(lid=0.12, tilt=30, eye=1.0, ring=1.22, brow=0.86, brow_tilt=40, crest=1.0, jaw=0.05, pupil=0.8,
                      body_w=1.07, body_h=1.01),
        "shout": dict(lid=0.08, tilt=28, eye=1.0, ring=1.3, brow=0.8, brow_tilt=36, crest=1.0, jaw=0.55, pupil=0.72,
                      body_w=1.08, body_h=1.03),
        "shock": dict(lid=0.0, tilt=0, eye=1.0, ring=1.62, brow=0.0, brow_tilt=0, crest=0.8, jaw=0.5, pupil=0.55,
                      body_w=0.96, body_h=1.05, ring_h=1.08),
        "scream": dict(lid=0.0, tilt=0, eye=1.0, ring=1.6, brow=0.0, brow_tilt=0, crest=1.0, jaw=1.1, pupil=0.5,
                       body_w=0.95, body_h=1.08, ring_h=1.12),
        "scared": dict(lid=0.0, tilt=-10, eye=1.0, ring=1.5, brow=0.3, brow_tilt=-30, crest=0.5, jaw=0.25, pupil=0.5,
                       body_w=0.93, body_h=0.98, look_z=-0.15),
        "smug": dict(lid=0.42, tilt=-10, eye=1.0, ring=1.08, brow=0.6, brow_tilt=-10, crest=0.2, jaw=0.0, pupil=0.9,
                     cheek=0.4, look_x=0.0, body_w=1.03),
        "sly": dict(lid=0.45, tilt=8, eye=1.0, ring=1.08, brow=0.66, brow_tilt=12, crest=0.1, jaw=0.0, pupil=0.85,
                    cheek=0.42),
        "sad": dict(lid=0.25, tilt=-26, eye=1.0, ring=1.05, brow=0.6, brow_tilt=-38, crest=0.0, jaw=0.0, pupil=1.05,
                    look_z=-0.55, body_w=0.97, body_h=0.95),
        "happy": dict(lid=0.0, tilt=0, eye=1.0, ring=1.25, brow=0.0, brow_tilt=0, crest=0.35, jaw=0.15, pupil=1.15,
                      cheek=0.62, body_h=1.03),
        "sleepy": dict(lid=0.72, tilt=-6, eye=1.0, ring=0.95, brow=0.35, brow_tilt=-12, crest=0.0, jaw=0.0, ring_h=0.9),
        "wide": dict(lid=0.0, tilt=0, eye=1.0, ring=1.42, brow=0.0, brow_tilt=0, crest=0.35, jaw=0.0, pupil=1.2,
                     body_h=1.03),
        "whisper": dict(lid=0.3, tilt=0, eye=1.0, ring=1.0, brow=0.45, brow_tilt=8, crest=0.0, jaw=0.0, pupil=0.85,
                        cheek=0.2, body_h=0.98),
    },
}
_ADELE_EXTRA = dict(pupil=1.0, ring_h=1.0, cheek=0.0, look_x=0.0, look_z=0.0, body_w=1.0, body_h=1.0)
for _e in EXPRESSIONS["adele"].values():
    for _k, _v in _ADELE_EXTRA.items():
        _e.setdefault(_k, _v)
# 허니: 다른 화의 감정 이름도 받게 별칭
EXPRESSIONS["honey"].update(
    sad=dict(lid=0.6, tilt=-14, eye=1.0, ear=0.6, jaw=0.0),
    happy=dict(lid=0.36, tilt=-8, eye=1.05, ear=-0.2, jaw=0.05),
    shout=dict(lid=0.3, tilt=24, eye=1.05, ear=1.0, jaw=0.3),
    scream=dict(lid=0.0, tilt=-4, eye=1.22, ear=-0.5, jaw=0.5),
    scared=dict(lid=0.0, tilt=-10, eye=1.2, ear=0.8, jaw=0.15),
    sly=dict(lid=0.5, tilt=-12, eye=0.95, ear=0.0, jaw=0.0),
    whisper=dict(lid=0.5, tilt=0, eye=1.0, ear=0.0, jaw=0.0),
)

LID_OPEN, LID_CLOSED = -98.0, 92.0   # 눈꺼풀 피벗 X 회전(도)


def _init_face(rig, kind):
    rig.kind = kind
    rig.eyes, rig.eye_ctls, rig.lids = [], [], []
    rig.rings, rig.brows, rig.crest, rig.ears, rig.fangs = [], [], [], [], []
    rig.face = dict(EXPRESSIONS[kind]["neutral"])
    rig.expression = "neutral"
    rig._blink = 0.0
    rig._talk = 0.0


def _apply_face(rig):
    f = rig.face
    c = max(0.0, min(1.0, max(f["lid"], rig._blink)))
    th = R(LID_OPEN + (LID_CLOSED - LID_OPEN) * c)
    for piv, side in rig.lids:
        piv.rotation_euler = (th, -side * R(f["tilt"]) * (1 - rig._blink), 0)
    homes = getattr(rig, "_eye_home", None)
    for i, ctl in enumerate(rig.eye_ctls):
        s = max(0.4, min(1.6, f["eye"] * f.get("pupil", 1.0)))
        ctl.scale = (s, s, s)
        if homes:       # 아델: 눈동자 방향 — 눈알을 눈테 안에서 접선 방향으로 민다
            hl, nrm, rad = homes[i]
            lx = max(-1.0, min(1.0, f.get("look_x", 0.0))); lz = max(-1.0, min(1.0, f.get("look_z", 0.0)))
            d = Vector((lx, 0.0, lz))
            d = d - nrm * d.dot(nrm)
            room = max(0.0, rad * f.get("ring", 1.0) - 0.0082 * s) * 0.9
            ctl.location = hl + d * room
    for ring, base in rig.rings:
        s = base * max(0.6, min(1.7, f.get("ring", 1.0)))
        ring.scale = (s, s, s * f.get("ring_h", 1.0))
    for brow, side in rig.brows:
        b = f.get("brow", 0.0)
        brow.location = (0, 0, 1.45 - 1.05 * b)
        brow.rotation_euler = (0, -side * R(f.get("brow_tilt", 0)), 0)
    for ch in getattr(rig, "cheeks", ()):
        ch.location = (0, 0, -1.3 + 1.8 * f.get("cheek", 0.0))
    for piv in rig.crest:
        cr = f.get("crest", 0.0)
        piv.rotation_euler = (R(-25) * cr, 0, 0)
        piv.scale = (1, 1, 1) if cr > 0.02 else (0.001, 0.001, 0.001)
        piv.scale = tuple([max(0.001, min(1.0, cr * 1.5))] * 3)
    for piv, side in rig.ears:
        piv.rotation_euler = (R(35) * f.get("ear", 0.0), 0, 0)
    if rig.kind == "honey":
        o = f["jaw"] + rig._talk
        rig.jaw.rotation_euler = (R(28) * o, 0, 0)
        k = max(0.001, min(1.0, o * 5))     # 입을 닫으면 이빨이 비치지 않게
        for t in getattr(rig, "fangs", ()):
            t.scale = (k, k, k)
    else:
        rig.beak_low.rotation_euler = (R(30) * (f["jaw"] + rig._talk), 0, 0)


def set_expression(rig, name="neutral", amt=1.0):
    """표정: 'neutral','deadpan','angry','shock','smug','sleepy','wide'. amt 0..1 은 neutral 과 섞는 정도.
    다른 표정끼리 섞으려면 set_expression_mix(rig, {'angry':0.5,'shock':0.5})."""
    return set_expression_mix(rig, {name: amt})


def set_expression_mix(rig, weights):
    table = EXPRESSIONS[rig.kind]
    base = table["neutral"]
    out = dict(base)
    for name, w in weights.items():
        if name not in table:
            raise KeyError(f"unknown expression {name!r}; choose from {list(table)}")
        for k, v in table[name].items():
            out[k] += (v - base[k]) * w
    rig.face = out
    rig.expression = max(weights, key=weights.get) if weights else "neutral"
    _apply_face(rig)
    return rig


def blink(rig_or_eyes, amt):
    """blink(rig, amt): 눈꺼풀로 깜빡임(표정 위에 덮어씀). 옛 호출 blink(rig.eyes, amt)도 동작."""
    rig = rig_or_eyes if hasattr(rig_or_eyes, "lids") else None
    if rig is None:
        eyes = list(rig_or_eyes)
        if eyes and eyes[0].name in _EYE_OWNER:
            rig = _EYE_OWNER[eyes[0].name]
        else:   # 다른 캐릭터(눈꺼풀 없음): 옛 방식(눈을 납작하게)
            for e in eyes:
                sx, sy, sz = e.scale
                e.scale = (sx, sy, max(0.08, 1 - amt) * (0.75 if e.name.startswith("eye") and sz < 0.8 else 1.0))
            return
    rig._blink = max(0.0, min(1.0, amt))
    _apply_face(rig)


def key_face(rig, frame):
    """현재 얼굴 상태(눈꺼풀·눈·눈테·눈썹·볏·귀·턱)를 frame 에 키프레임."""
    for piv, _ in rig.lids:
        piv.keyframe_insert("rotation_euler", frame=frame)
    for ctl in rig.eye_ctls:
        ctl.keyframe_insert("scale", frame=frame)
    for ring, _ in rig.rings:
        ring.keyframe_insert("scale", frame=frame)
    for brow, _ in rig.brows:
        brow.keyframe_insert("location", frame=frame)
        brow.keyframe_insert("rotation_euler", frame=frame)
    for piv in rig.crest:
        piv.keyframe_insert("rotation_euler", frame=frame)
        piv.keyframe_insert("scale", frame=frame)
    for piv, _ in rig.ears:
        piv.keyframe_insert("rotation_euler", frame=frame)
    (rig.jaw if rig.kind == "honey" else rig.beak_low).keyframe_insert("rotation_euler", frame=frame)
    for t in rig.fangs:
        t.keyframe_insert("scale", frame=frame)


def honey_talk(rig, open_amt):
    rig._talk = open_amt
    _apply_face(rig)


def adele_talk(rig, open_amt):
    rig._talk = open_amt
    _apply_face(rig)


# ===================================================================== 허니 (벌꿀오소리)
class Badger:
    pass


def mantle_groups(ob, head=False, eye_z=None, z0=None, z1=None, exclude=()):
    """은회색 망토(위쪽) / 검은 털(나머지) 버텍스 그룹. 반환: 정점별 망토 가중치 리스트.
    z0..z1: 이 높이 아래는 검정(다리·발·옆구리 아래). exclude: [(중심, 반경)] 털 없는 곳(눈 주변)."""
    top = ob.vertex_groups.new(name="mantle")
    rest = ob.vertex_groups.new(name="black")
    ws = []
    for v in ob.data.vertices:
        nz = v.normal.z
        w = _smooth((nz + 0.15) / 0.4)
        if z0 is not None:
            w *= _smooth((v.co.z - z0) / (z1 - z0))
        if head and eye_z is not None:
            w *= _smooth((v.co.z - eye_z) / 0.012)
        k = 1.0
        for c, rad in exclude:
            d = (v.co - Vector(c)).length
            k *= _smooth((d - rad) / (rad * 0.8))
        ws.append(w)
        top.add([v.index], w * k, "REPLACE")
        rest.add([v.index], (1 - w) * k, "REPLACE")
    return ws


def comb_fur(ob, ps, length, normal=0.6, align=(0, 0.8, -0.2)):
    """털을 몸에 눕힌다(고급 헤어 속도). 평균 길이가 length 가 되도록 보정."""
    s = ps.settings
    s.use_advanced_hair = True
    s.normal_factor = normal
    s.object_align_factor = align
    s.tangent_factor = 0.0
    s.factor_random = 0.0
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = ob.evaluated_get(dg)
    eps = [p for p in ev.particle_systems if p.name == ps.name]
    L = []
    if eps:
        for p in eps[0].particles[:400]:
            k = p.hair_keys
            if len(k) > 1:
                L.append((k[-1].co - k[0].co).length)
    mean = sum(L) / len(L) if L else 4.0
    f = length / max(mean, 1e-6)
    s.normal_factor = normal * f
    s.object_align_factor = tuple(a * f for a in align)
    return ps


def build_honey(loc=(0, 0, 0), turn=0.0, fur=True, fur_density=1.0):
    """허니: 벌꿀오소리 (몸길이 약 0.75m). 반환 rig: root, hips(=body_pivot), neck, head, jaw, body, eyes,
    + 표정: lids, eye_ctls, ears (set_expression / blink 참고)."""
    rig = Badger()
    _init_face(rig, "honey")
    skin = principled("badger_skin", (0.016, 0.014, 0.013), rough=0.85, spec=0.25)
    skin_top = principled("badger_skin_top", (0.22, 0.22, 0.215), rough=0.6)
    black = hair_material("fur_black", 0.97, 0.12, 0.33, 0.08)
    silver = hair_color_material("fur_silver", (0.56, 0.56, 0.54), 0.33)
    nose = principled("badger_nose", (0.01, 0.009, 0.009), rough=0.5, spec=0.35)
    eye = principled("badger_eye", (0.007, 0.0045, 0.0035), rough=0.05, coat=1.0)
    lid_m = principled("badger_lid", (0.016, 0.014, 0.013), rough=0.8, spec=0.25)
    claw = principled("claw", (0.66, 0.61, 0.52), rough=0.32, sss=0.15)
    claw_dark = principled("claw_dark", (0.2, 0.17, 0.14), rough=0.35)
    mouth = principled("badger_mouth", (0.06, 0.016, 0.018), rough=0.4, sss=0.2)
    tongue = principled("badger_tongue", (0.42, 0.12, 0.13), rough=0.3, sss=0.3)
    teeth = principled("teeth", (0.86, 0.82, 0.72), rough=0.3)

    rig.root = empty("honey_root", loc, rot=(0, 0, turn))
    rig.hips = empty("honey_hips", (0, 0.22, 0.18), rig.root)
    rig.body_pivot = rig.hips
    body = meta("honey_body", [
        ("ELLIPSOID", (0, -0.22, 0.04), 1.0, (0.17, 0.34, 0.15), None, 2.0),
        ("BALL", (0, -0.42, 0.05), 0.19, None, None, 2.0),
        ("BALL", (0, 0.0, 0.04), 0.2, None, None, 2.0),
        ("ELLIPSOID", (0, -0.56, 0.08), 1.0, (0.12, 0.12, 0.115), None, 2.0),
        # 꼬리 (짧고 굵게, 살짝 위로)
        ("CAPSULE", (0, 0.2, 0.075), 0.055, (0.1, 0, 0), (0, R(-15), R(90)), 2.0),
        # 다리 (짧고 굵게)
        ("CAPSULE", (-0.085, -0.44, -0.06), 0.07, (0.035, 0, 0), (0, R(90), 0), 2.0),
        ("CAPSULE", (0.085, -0.44, -0.06), 0.07, (0.035, 0, 0), (0, R(90), 0), 2.0),
        ("CAPSULE", (-0.085, -0.02, -0.06), 0.075, (0.035, 0, 0), (0, R(90), 0), 2.0),
        ("CAPSULE", (0.085, -0.02, -0.06), 0.075, (0.035, 0, 0), (0, R(90), 0), 2.0),
        ("ELLIPSOID", (-0.085, -0.48, -0.12), 1.0, (0.06, 0.08, 0.03), None, 2.0),
        ("ELLIPSOID", (0.085, -0.48, -0.12), 1.0, (0.06, 0.08, 0.03), None, 2.0),
        ("ELLIPSOID", (-0.085, -0.04, -0.12), 1.0, (0.06, 0.08, 0.03), None, 2.0),
        ("ELLIPSOID", (0.085, -0.04, -0.12), 1.0, (0.06, 0.08, 0.03), None, 2.0),
    ], res=0.011, parent=rig.hips)
    for m in (skin, black, silver, skin_top):
        body.data.materials.append(m)
    vs = body.data.vertices
    zmin = min(v.co.z for v in vs)
    ztop = max(v.co.z for v in vs if v.co.y > -0.45)
    rig.hips.location.z = 0.18 - (0.18 + zmin)
    # 망토 경계: 옆구리 중간 높이 (다리·발은 항상 검정)
    zb = zmin + 0.6 * (ztop - zmin)
    bw = mantle_groups(body, z0=zb - 0.012, z1=zb + 0.012)
    for p in body.data.polygons:
        w = sum(bw[i] for i in p.vertices) / len(p.vertices)
        p.material_index = 3 if w > 0.5 else 0
    # 앞발톱: 길고 휘고 연한 색 (땅파기 전문). 뒷발톱: 짧고 어둡게
    for fy, front in ((-0.48, True), (-0.04, False)):
        for sx in (-0.085, 0.085):
            near = [v.co for v in vs if abs(v.co.x - sx) < 0.05 and abs(v.co.y - fy) < 0.09 and v.co.z < -0.09]
            ymin = min(c.y for c in near)
            for k in range(5):
                off = (k - 2) * 0.0115
                L = (0.056 if front else 0.016) * (1.0 - 0.12 * abs(k - 2))
                base = Vector((sx + off, ymin + (0.016 if front else 0.008) + 0.004 * abs(k - 2),
                               zmin + (0.03 if front else 0.012)))
                claw_mesh("claw" if front else "claw_back", L, 0.0062 if front else 0.0035,
                          claw if front else claw_dark, body, tuple(base), rot=(0, 0, (k - 2) * R(-5)),
                          a0=8 if front else 25, a1=72 if front else 80)
    rig.neck = empty("honey_neck", (0, -0.6, 0.08), rig.hips)
    head = meta("honey_head", [
        ("BALL", (0, -0.03, 0.02), 0.12, None, None, 2.0),
        ("ELLIPSOID", (0, -0.1, 0.0), 1.0, (0.07, 0.1, 0.062), None, 2.0),
        ("ELLIPSOID", (0, -0.165, -0.008), 1.0, (0.045, 0.055, 0.042), None, 2.0),
    ], res=0.007, parent=rig.neck)
    for m in (skin, black, silver, skin_top):
        head.data.materials.append(m)
    tree = bvh_of(head)
    nose_p, _ = surf_hit(head, (0, -0.15, -0.004), (0, -1, 0.05), tree)
    sphere("nose", 0.018, nose, tuple(nose_p + Vector((0, 0.009, 0.003))), head, (1.25, 0.6, 0.75))
    nost = principled("nostril", (0, 0, 0), 0.8)
    excl = [(nose_p, 0.016)]
    eye_r = 0.0085
    for sx in (-1, 1):
        sphere("nostril", 0.0042, nost, tuple(nose_p + Vector((sx * 0.0095, -0.0005, -0.002))), head, (1.3, 0.6, 0.75))
        p, n = surf_hit(head, (sx * 0.02, -0.1, 0.028), (sx * 0.75, -0.8, 0.28), tree)
        look = (n + Vector((0, -0.6, 0))).normalized()
        c = p - n * eye_r * 0.4
        make_eye(rig, head, c, look, eye_r, eye, lid_m, sx, eye_scale=(1, 1, 0.9))
        excl.append((c, eye_r * 1.25))
        # 작은 귀: 망토 경계, 거의 묻힌 둥근 테
        ep, en = surf_hit(head, (0, -0.03, 0.03), (sx * 1.0, 0.2, 0.5), tree)
        piv = empty("honey_ear", tuple(ep - en * 0.004), head)
        piv.rotation_mode = "QUATERNION"
        piv.rotation_quaternion = en.to_track_quat("Z", "Y")
        sphere("ear", 0.014, skin, (0, 0, 0), piv, (1.0, 0.55, 0.6))
        rig.ears.append((piv, sx))
    eye_z = sum(e.parent.location.z for e in rig.eyes) / 2
    # 아래턱 (말하기)
    rig.jaw = empty("honey_jaw", (0, -0.06, -0.023), head)
    jaw = sphere("honey_jawmesh", 1.0, skin, (0, 0, 0), rig.jaw, seg=32)
    for v in jaw.data.vertices:
        x, y, z = v.co
        v.co = Vector((x * 0.032 * (1 - 0.25 * max(0.0, -y)), -0.072 + y * 0.058, -0.005 + z * (0.015 if z > 0 else 0.015)))
    jaw.data.update()
    jaw.data.materials.append(black)
    jg = jaw.vertex_groups.new(name="jawfur")
    for v in jaw.data.vertices:
        jg.add([v.index], 1.0 - _smooth((v.normal.z - 0.1) / 0.4), "REPLACE")
    # 입 안: 머리 쪽 어두운 구강(닫으면 턱·주둥이 속에 숨음) + 혀(턱에 붙음)
    sphere("mouth_in", 1.0, mouth, (0, -0.135, -0.03), head, (0.025, 0.05, 0.008))
    sphere("tongue", 1.0, tongue, (0, -0.072, 0.003), rig.jaw, (0.019, 0.045, 0.006))
    for sx in (-1, 1):
        rig.fangs.append(cone("fang", 0.004, 0.0005, 0.012, teeth, (sx * 0.016, -0.17, -0.031), head,
                              rot=(R(180), 0, 0)))
        rig.fangs.append(cone("fang_low", 0.0035, 0.0005, 0.009, teeth, (sx * 0.014, -0.098, 0.002), rig.jaw))
    rig.head = head
    rig.body = body
    if fur:
        hw = mantle_groups(head, head=True, eye_z=eye_z + 0.011, exclude=excl)
        for p in head.data.polygons:
            w = sum(hw[i] for i in p.vertices) / len(p.vertices)
            p.material_index = 3 if w > 0.5 else 0
        d = fur_density
        ps = add_fur(body, "black", 2, int(9000 * d), 0.03, children=7, seed=1, clump=0.35)
        comb_fur(body, ps, 0.03, 0.9, (0, 0.6, -0.3))
        ps = add_fur(body, "mantle", 3, int(7000 * d), 0.032, children=8, seed=2, clump=0.25)
        comb_fur(body, ps, 0.032, 0.75, (0, 0.7, -0.1))
        ps = add_fur(head, "black", 2, int(3000 * d), 0.011, children=6, seed=3)
        comb_fur(head, ps, 0.011, 0.8, (0, 0.7, 0.05))
        ps = add_fur(head, "mantle", 3, int(2200 * d), 0.014, children=6, seed=4)
        comb_fur(head, ps, 0.014, 0.6, (0, 0.8, 0.0))
        ps = add_fur(jaw, "jawfur", 2, int(1500 * d), 0.009, children=6, seed=5)
        comb_fur(jaw, ps, 0.009, 0.8, (0, 0.6, -0.3))
    else:
        hw = mantle_groups(head, head=True, eye_z=eye_z + 0.011, exclude=excl)
        for p in head.data.polygons:
            w = sum(hw[i] for i in p.vertices) / len(p.vertices)
            p.material_index = 3 if w > 0.5 else 0
    _apply_face(rig)
    return rig


# ===================================================================== 펭귄
def _nodes(nt):
    def n(kind, **props):
        nd = nt.nodes.new(kind)
        for k, v in props.items():
            setattr(nd, k, v)
        return nd
    return n


def _math(nt, op, a, b=None, clamp=False):
    nd = nt.nodes.new("ShaderNodeMath")
    nd.operation = op
    nd.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            nd.inputs[i].default_value = x
        else:
            nt.links.new(x, nd.inputs[i])
    return nd.outputs[0]


def _maprange(nt, x, a, b):
    """a→0, b→1 (clamp, 부드러운 계단)."""
    nd = nt.nodes.new("ShaderNodeMapRange")
    nd.interpolation_type = "SMOOTHSTEP"
    nd.inputs["From Min"].default_value = a
    nd.inputs["From Max"].default_value = b
    nt.links.new(x, nd.inputs["Value"])
    return nd.outputs[0]


def feather_material(name, mode="body", throat_z=0.47, rings=(), bump_strength=0.22):
    """아델리펭귄 깃털. mode: 'body'(흰 배 + 검은 등, 목에서 날카로운 경계), 'black'(머리/꼬리),
    'flipper'(바깥 검정, 안쪽(+X) 흰색), 'head'(검정 + 흰 눈테: rings=[(ring_empty, brow_empty)])."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Sheen Weight"].default_value = 0.15
    b.inputs["Sheen Roughness"].default_value = 0.4
    b.inputs["Sheen Tint"].default_value = (0.45, 0.47, 0.55, 1)
    b.inputs["Specular IOR Level"].default_value = 0.16
    n = _nodes(nt)
    tc = n("ShaderNodeTexCoord")
    geo = n("ShaderNodeNewGeometry")
    sp = n("ShaderNodeSeparateXYZ")
    L(tc.outputs["Object"], sp.inputs[0])
    white = None
    if mode == "body":
        # 앞쪽 각도 마스크: -y / |xy|
        xx = _math(nt, "MULTIPLY", sp.outputs["X"], sp.outputs["X"])
        yy = _math(nt, "MULTIPLY", sp.outputs["Y"], sp.outputs["Y"])
        ln = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "ADD", xx, yy), 1e-6))
        fy = _math(nt, "DIVIDE", _math(nt, "MULTIPLY", sp.outputs["Y"], -1.0), ln)
        front = _maprange(nt, fy, 0.12, 0.22)
        low = _maprange(nt, sp.outputs["Z"], throat_z + 0.004, throat_z - 0.004)
        white = _math(nt, "MULTIPLY", front, low)
    elif mode == "flipper":
        vt = n("ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="OBJECT")
        L(geo.outputs["Normal"], vt.inputs[0])
        sn = n("ShaderNodeSeparateXYZ")
        L(vt.outputs[0], sn.inputs[0])
        inner = _maprange(nt, sn.outputs["X"], 0.15, 0.4)
        # 뒤쪽 가장자리 흰 띠
        edge = _maprange(nt, sp.outputs["Y"], 0.010, 0.016)
        white = _math(nt, "MAXIMUM", inner, _math(nt, "MULTIPLY", edge, 0.85))
    elif mode == "white":
        white = _math(nt, "ADD", sp.outputs["X"], 1.0)
        white = _math(nt, "MAXIMUM", _math(nt, "MULTIPLY", white, 0.0), 1.0)
    elif mode == "head":
        for ring, brow in rings:
            t1 = n("ShaderNodeTexCoord", object=ring)
            ln = n("ShaderNodeVectorMath", operation="LENGTH")
            L(t1.outputs["Object"], ln.inputs[0])
            disk = _maprange(nt, ln.outputs["Value"], 1.0, 0.94)
            t2 = n("ShaderNodeTexCoord", object=brow)
            s2 = n("ShaderNodeSeparateXYZ")
            L(t2.outputs["Object"], s2.inputs[0])
            cut = _maprange(nt, s2.outputs["Z"], 0.05, -0.05)
            r = _math(nt, "MULTIPLY", disk, cut)
            cheek = next((c for c in ring.children if c.name.startswith("adele_cheek")), None)
            if cheek is not None:       # 아래에서 올라오는 볼 (웃는 눈)
                t3 = n("ShaderNodeTexCoord", object=cheek)
                s3 = n("ShaderNodeSeparateXYZ")
                L(t3.outputs["Object"], s3.inputs[0])
                r = _math(nt, "MULTIPLY", r, _maprange(nt, s3.outputs["Z"], -0.05, 0.05))
            white = r if white is None else _math(nt, "MAXIMUM", white, r)
    # 깃털 결: 작은 비늘처럼 겹친 깃털(아래로 길쭉) + 아래로 흐르는 결 + 미세 노이즈
    mp = n("ShaderNodeMapping")
    L(tc.outputs["Object"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (210, 210, 120)
    vor = n("ShaderNodeTexVoronoi", feature="F1")
    L(mp.outputs[0], vor.inputs["Vector"])
    vor.inputs["Randomness"].default_value = 0.8
    mp2 = n("ShaderNodeMapping")
    L(tc.outputs["Object"], mp2.inputs["Vector"])
    mp2.inputs["Scale"].default_value = (700, 700, 140)
    streak = n("ShaderNodeTexNoise")
    L(mp2.outputs[0], streak.inputs["Vector"])
    streak.inputs["Scale"].default_value = 1.0
    streak.inputs["Detail"].default_value = 3
    noi = n("ShaderNodeTexNoise")
    L(tc.outputs["Object"], noi.inputs["Vector"])
    noi.inputs["Scale"].default_value = 1200
    big = n("ShaderNodeTexNoise")
    L(tc.outputs["Object"], big.inputs["Vector"])
    big.inputs["Scale"].default_value = 40
    # 깃털 하나: 위쪽(뿌리)이 높고 아래 끝으로 갈수록 낮음 → 겹친 비늘 느낌
    sv = n("ShaderNodeSeparateXYZ")
    L(mp.outputs[0], sv.inputs[0])
    fr = _math(nt, "FRACT", sv.outputs["Z"])
    edge = _maprange(nt, vor.outputs["Distance"], 0.0, 0.6)
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", edge, -0.5), _math(nt, "MULTIPLY", streak.outputs["Fac"], 0.6))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", noi.outputs["Fac"], 0.25))
    # 셀 중심보다 아래쪽일수록 높게 → 아래로 겹친 기와(깃털 끝) 모양
    cp = n("ShaderNodeSeparateXYZ")
    L(vor.outputs["Position"], cp.inputs[0])
    dz = _math(nt, "SUBTRACT", cp.outputs["Z"], sv.outputs["Z"])
    tile = _math(nt, "MULTIPLY", _maprange(nt, dz, -0.6, 0.6), _maprange(nt, vor.outputs["Distance"], 0.75, 0.2))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", tile, 0.9))
    bump = n("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.0012
    L(h, bump.inputs["Height"])
    L(bump.outputs[0], b.inputs["Normal"])
    # 색: 검정(푸른 기, 미세 얼룩) / 흰색(살짝 크림, 깃털 사이 그늘)
    var = _math(nt, "ADD", _math(nt, "MULTIPLY", big.outputs["Fac"], 0.6), _math(nt, "MULTIPLY", streak.outputs["Fac"], 0.4))
    blk = n("ShaderNodeMix", data_type="RGBA")
    L(var, blk.inputs[0])
    blk.inputs[6].default_value = (0.003, 0.0035, 0.006, 1)
    blk.inputs[7].default_value = (0.018, 0.02, 0.028, 1)
    wht = n("ShaderNodeMix", data_type="RGBA")
    L(var, wht.inputs[0])
    wht.inputs[6].default_value = (0.6, 0.6, 0.58, 1)
    wht.inputs[7].default_value = (0.8, 0.8, 0.78, 1)
    if white is None:
        L(blk.outputs[2], b.inputs["Base Color"])
    else:
        mix = n("ShaderNodeMix", data_type="RGBA")
        L(white, mix.inputs[0])
        L(blk.outputs[2], mix.inputs[6])
        L(wht.outputs[2], mix.inputs[7])
        L(mix.outputs[2], b.inputs["Base Color"])
        L(_math(nt, "MULTIPLY", white, 0.6), b.inputs["Subsurface Weight"])
        b.inputs["Subsurface Radius"].default_value = (0.5, 0.5, 0.5)
        b.inputs["Subsurface Scale"].default_value = 0.004
    return m


def penguin_material():
    """(호환용) 몸통 깃털 재질."""
    return feather_material("adelie_feathers", "body")


def feet_material():
    """분홍 발: 살집(SSS) + 비늘 요철 + 주름 사이 진한 색."""
    m = bpy.data.materials.new("adelie_feet")
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links.new
    b = nt.nodes["Principled BSDF"]
    n = _nodes(nt)
    tc = n("ShaderNodeTexCoord")
    vor = n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    L(tc.outputs["Object"], vor.inputs["Vector"])
    vor.inputs["Scale"].default_value = 260
    noi = n("ShaderNodeTexNoise")
    L(tc.outputs["Object"], noi.inputs["Vector"])
    noi.inputs["Scale"].default_value = 120
    ed = _maprange(nt, vor.outputs["Distance"], 0.0, 0.18)
    bump = n("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.3
    bump.inputs["Distance"].default_value = 0.0008
    L(ed, bump.inputs["Height"])
    L(bump.outputs[0], b.inputs["Normal"])
    mix = n("ShaderNodeMix", data_type="RGBA")
    L(_math(nt, "MULTIPLY", ed, _math(nt, "ADD", 0.6, _math(nt, "MULTIPLY", noi.outputs["Fac"], 0.6))), mix.inputs[0])
    mix.inputs[6].default_value = (0.4, 0.17, 0.17, 1)
    mix.inputs[7].default_value = (0.8, 0.46, 0.43, 1)
    L(mix.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    b.inputs["Subsurface Weight"].default_value = 0.35
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.25)
    b.inputs["Subsurface Scale"].default_value = 0.006
    b.inputs["Specular IOR Level"].default_value = 0.4
    return m


def _cr(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)


def _profile(keys, z):
    """keys: [(z, a, b, c, ...)] → z 에서 각 값 Catmull-Rom 보간."""
    zs = [k[0] for k in keys]
    if z <= zs[0]:
        return keys[0][1:]
    if z >= zs[-1]:
        return keys[-1][1:]
    i = max(j for j in range(len(zs) - 1) if zs[j] <= z)
    t = (z - zs[i]) / (zs[i + 1] - zs[i])
    k0, k1, k2, k3 = keys[max(i - 1, 0)], keys[i], keys[i + 1], keys[min(i + 2, len(keys) - 1)]
    return tuple(_cr(k0[c], k1[c], k2[c], k3[c], t) for c in range(1, len(k1)))


# 아델 몸통 단면: z, 폭(rx), 앞 깊이(ryf), 뒤 깊이(ryb), 중심 y
ADELE_BODY = [
    (0.014, 0.040, 0.040, 0.040, 0.0),
    (0.02, 0.080, 0.078, 0.074, 0.0),
    (0.045, 0.106, 0.104, 0.096, -0.004),
    (0.11, 0.120, 0.126, 0.100, -0.012),
    (0.19, 0.125, 0.130, 0.100, -0.016),
    (0.27, 0.123, 0.124, 0.098, -0.014),
    (0.35, 0.117, 0.112, 0.094, -0.007),
    (0.42, 0.106, 0.098, 0.086, -0.002),
    (0.47, 0.092, 0.086, 0.078, -0.003),
    (0.51, 0.079, 0.076, 0.068, -0.007),
    (0.545, 0.066, 0.067, 0.058, -0.011),
    (0.58, 0.040, 0.040, 0.036, -0.012),
    (0.60, 0.020, 0.020, 0.020, -0.012),
]


def _penguin_body_rings(keys, n_around=48, n_z=44):
    z0, z1 = keys[0][0], keys[-1][0]
    rings = []
    for i in range(n_z):
        u = i / (n_z - 1)
        z = z0 + (z1 - z0) * (0.5 - 0.5 * math.cos(math.pi * u))   # 양 끝 촘촘
        rx, ryf, ryb, cy = _profile(keys, z)
        ring = []
        for j in range(n_around):
            a = 2 * math.pi * j / n_around
            s, c = math.sin(a), math.cos(a)
            ry = ryb if s > 0 else ryf
            # 앞뒤 깊이를 부드럽게 섞음
            w = 0.5 + 0.5 * s
            ry = ryf + (ryb - ryf) * w
            ring.append(Vector((rx * c, cy + ry * s, z)))
        rings.append(ring)
    return rings


def _beak_rings(L, W, Ht, Hb, hook, n_len=14, n_around=24, lower=False):
    """부리 단면을 -Y 로 쓸어 간다. 위부리: 위가 둥글고 끝이 아래로 살짝 굽음. 아래부리: 아래가 둥글고 위가 납작."""
    rings = []
    for i in range(n_len):
        t = i / (n_len - 1)
        tt = min(t, 0.985)
        w = W * (1 - tt) ** 0.55 * (1 + 0.15 * (1 - tt))
        ht = Ht * (1 - tt) ** 0.65
        hb = Hb * (1 - tt) ** 0.6
        y = -L * t
        zc = -hook * t ** 2.6 if not lower else -0.12 * Hb * t
        ring = []
        for j in range(n_around):
            a = 2 * math.pi * j / n_around
            s, c = math.sin(a), math.cos(a)
            z = zc + (ht if s > 0 else hb) * s
            ring.append(Vector((w * c * (1 - 0.18 * max(0.0, s) ** 2), y, z)))
        rings.append(ring)
    return rings


class Penguin:
    pass


def build_adele(loc=(0, 0, 0), turn=0.0):
    """아델: 아델리펭귄 (키 약 0.7m). 반환 rig: root, body(뒤뚱/기울기), head(머리 돌리기/갸웃),
    beak_low, flip_l/r(+Y 회전 = 바깥으로 들어올림, 양쪽 같은 부호), eyes, mesh,
    + 표정: lids, eye_ctls, rings, brows, crest, tail (set_expression / blink 참고)."""
    rig = Penguin()
    _init_face(rig, "adele")
    body_m = feather_material("adelie_feathers", "body", throat_z=0.512)
    black_m = feather_material("adelie_black", "black")
    flip_m = feather_material("adelie_flipper", "black", bump_strength=0.12)
    flip_w = feather_material("adelie_flipper_white", "white", bump_strength=0.12)
    lid_m = principled("adelie_lid", (0.86, 0.86, 0.85), rough=0.6, sheen=0.5)
    eye = principled("adelie_eye", (0.014, 0.007, 0.006), rough=0.03, coat=1.0)
    beak = principled("adelie_beak", (0.014, 0.012, 0.012), rough=0.32, coat=0.35)
    mouth = principled("adelie_mouth", (0.32, 0.08, 0.09), rough=0.4, sss=0.3)
    feet = feet_material()
    nail = principled("nail", (0.025, 0.02, 0.02), rough=0.3, coat=0.3)
    black = principled("adelie_black_plain", (0.012, 0.013, 0.018), rough=0.45, sheen=0.6)  # noqa (호환)

    rig.root = empty("adele_root", loc, rot=(0, 0, turn))
    rig.body = empty("adele_body", (0, 0, 0.0), rig.root)
    body = loft("adele_mesh", _penguin_body_rings(ADELE_BODY), body_m, rig.body, subsurf=1)
    disp_tex = bpy.data.textures.new("adele_feather_clumps", "CLOUDS")
    disp_tex.noise_scale = 0.025
    md = body.modifiers.new("feather_clumps", "DISPLACE")
    md.texture = disp_tex
    md.texture_coords = "LOCAL"
    md.strength = 0.004
    md.mid_level = 0.5
    # 머리: 별도 메시(머리 피벗에 붙음) — 돌리고 갸웃할 때 부리·눈과 같이 움직인다
    HC = Vector((0, -0.014, 0.572))
    rig.head = empty("adele_head", (0, -0.008, 0.53), rig.body)
    H = rig.head
    hc = HC - Vector(H.location)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        sx = 0.061 * (1 - 0.1 * max(0.0, z))           # 정수리 쪽 살짝 좁게
        sy = 0.069 if y < 0 else 0.062                  # 앞(이마→부리)이 길다
        sz = 0.057 if z > 0 else 0.056
        yy = y * sy - 0.012 * max(0.0, -y) * max(0.0, -z)   # 턱 아래가 앞으로
        zz = z * sz - 0.012 * max(0.0, -y) ** 2 * max(0.0, z)  # 이마가 부리 쪽으로 경사
        v.co = Vector((x * sx, yy, zz)) + hc
    # 목 그루터기: 몸 속으로 내려감
    me = bpy.data.meshes.new("adele_headmesh")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    head = link(bpy.data.objects.new("adele_headmesh", me))
    head.parent = H
    neck = sphere("adele_neck", 1.0, black_m, tuple(hc + Vector((0, 0.006, -0.045))), H, (0.055, 0.052, 0.06))
    neck.name = "adele_neck"
    tree = bvh_of(head)
    # 눈: 머리 옆·앞쪽, 표면에 반쯤 묻힘. 흰 눈테는 셰이더(빈 오브젝트 기준 원)라 머리에 딱 붙는다
    eye_r = 0.0082
    rings = []
    for sx in (-1, 1):
        d = Vector((sx * 0.74, -0.62, 0.16))
        p, nrm = surf_hit(head, tuple(hc + Vector((0, -0.01, 0.004))), d, tree)
        look = (nrm + Vector((0, -0.25, 0))).normalized()
        c = p - nrm * eye_r * 0.38
        ctl, e = make_eye(rig, H, c, look, eye_r, eye, lid_m, sx, lid_scale=1.14)
        ring = empty("adele_ring", tuple(c), H)
        ring.rotation_mode = "QUATERNION"
        ring.rotation_quaternion = _quat_look(look)
        base = eye_r * 2.05
        ring.scale = (base, base, base)
        brow = empty("adele_brow", (0, 0, 1.45), ring)
        cheek = empty("adele_cheek", (0, 0, -1.45), ring)
        if not hasattr(rig, "cheeks"):
            rig.cheeks, rig._eye_home = [], []
        rig.cheeks.append(cheek)
        rig._eye_home.append((Vector(c), Vector(look), base))
        rig.rings.append((ring, base))
        rig.brows.append((brow, sx))
        rings.append((ring, brow))
    head_m = feather_material("adelie_head", "head", rings=rings)
    head.data.materials.append(head_m)
    # 부리: 짧고 뭉툭·뾰족, 검정, 뿌리는 깃털에 묻힘
    bp, bn = surf_hit(head, tuple(hc), (0, -1, -0.2), tree)
    root_pt = bp + Vector((0, 0.017, 0.002))
    up = loft("beak_up", _beak_rings(0.058, 0.0118, 0.0125, 0.0035, 0.009), [beak, mouth], H,
              loc=tuple(root_pt), rot=(R(-13), 0, 0))
    for p in up.data.polygons:
        p.material_index = 0
    rig.beak_low = empty("beak_low", tuple(root_pt + Vector((0, 0.0, -0.0028))), H)
    lo = loft("beak_lo", _beak_rings(0.052, 0.0106, 0.0026, 0.0078, 0.0, lower=True), [beak, mouth],
              rig.beak_low, rot=(R(-14), 0, 0))
    for p in lo.data.polygons:
        p.material_index = 1 if p.normal.z > 0.75 and p.center.y < -0.03 and abs(p.center.x) < 0.005 else 0
    # 뒷머리 볏 깃털 (흥분하면 선다)
    cp, cn = surf_hit(head, tuple(hc), (0, 0.75, 0.8), tree)
    cpiv = empty("adele_crest", tuple(cp - cn * 0.006), H)
    for k, (dx, ln) in enumerate(((-0.011, 0.02), (0.0, 0.026), (0.011, 0.02), (-0.005, 0.016), (0.006, 0.016))):
        path = [Vector((dx, 0.0, 0.0)), Vector((dx * 1.3, 0.3 * ln, 0.6 * ln)), Vector((dx * 1.5, 0.8 * ln, 0.85 * ln))]
        tube("crest_feather", path, [(0.0035, 0.0012), (0.003, 0.001), (0.0004, 0.0003)], black_m, cpiv, seg=8)
    rig.crest.append(cpiv)
    # 꼬리: 짧고 뻣뻣한 검은 꼬리, 끝이 바닥에 닿음
    tpath = [Vector((0, 0.06, 0.1)), Vector((0, 0.088, 0.06)), Vector((0, 0.11, 0.03)), Vector((0, 0.128, 0.008))]
    rig.tail = empty("adele_tail", (0, 0.06, 0.1), rig.body)
    tube("adele_tail_mesh", [p - Vector((0, 0.06, 0.1)) for p in tpath],
         [(0.036, 0.02), (0.036, 0.011), (0.033, 0.007), (0.026, 0.004)], black_m, rig.tail, seg=16, subsurf=1)
    # 날개(지느러미): 납작하고 끝이 가는 칼날. flip_r 은 X 거울(같은 부호 회전 = 대칭 동작)
    rig.flip_l = empty("flip_l", (-0.1, 0.004, 0.445), rig.body)
    rig.flip_r = empty("flip_r", (0.1, 0.004, 0.445), rig.body)
    rig.flip_r.scale = (-1, 1, 1)
    for f in (rig.flip_l, rig.flip_r):
        n_ = 12
        path, radii = [], []
        for i in range(n_):
            t = i / (n_ - 1)
            path.append(Vector((-0.012 * t - 0.006 * t * t, 0.012 * t * t, -0.165 * t)))
            wdt = 0.02 + 0.012 * math.sin(math.pi * min(1.0, t * 2.2) * 0.5)
            wdt = max(0.004, wdt * (1 - t ** 2.2) ** 0.7)
            radii.append((0.0055 * (1 - 0.6 * t) + 0.001, wdt))
        fl = tube("flipper", path, radii, [flip_m, flip_w], f, rot=(0, R(7), 0), seg=16, subsurf=1)
        for p in fl.data.polygons:   # 안쪽(+X)과 뒤 가장자리는 흰색
            tt = max(0.0, min(1.0, -p.center.z / 0.165))
            cx = -0.012 * tt - 0.006 * tt * tt
            p.material_index = 1 if p.center.x > cx + 0.0008 else 0
        fl.location = (-0.006, 0, 0)
    # 발: 분홍, 굵은 발가락 3개 + 물갈퀴 + 비늘 + 검은 발톱. 배 아래로 반쯤 숨김
    rig.feet = []
    for sx in (-1, 1):
        foot = empty("foot", (sx * 0.05, -0.04, 0.0), rig.root, rot=(0, 0, sx * R(-14)))
        rig.feet.append(foot)
        sphere("foot_heel", 1.0, feet, (0, 0.006, 0.011), foot, (0.024, 0.026, 0.012))
        tips = []
        for k, ang in ((-1, R(-26)), (0, 0.0), (1, R(26))):
            ln = 0.056 if k == 0 else 0.047
            d = Vector((math.sin(ang), -math.cos(ang), 0))
            path = []
            for q in range(7):
                t = q / 6
                path.append(Vector((0, 0.0, 0.012 - 0.006 * t)) + d * (ln * t) + Vector((0, 0, 0.002 * math.sin(math.pi * t))))
            radii = [(0.0085 * (1 - 0.35 * (q / 6)), 0.0068 * (1 - 0.3 * (q / 6))) for q in range(7)]
            radii[-1] = (radii[-1][0] * 0.6, radii[-1][1] * 0.6)
            tube("toe", path, radii, feet, foot, seg=12, side=Vector((math.cos(ang), math.sin(ang), 0)), subsurf=1)
            tips.append((path[-1] + d * 0.002, ang))
        # 물갈퀴: 발가락 사이 얇은 막(앞 가장자리가 오목)
        web = []
        for q in range(9):
            a = R(-26) + R(52) * q / 8
            rr = 0.04 * (1 - 0.18 * math.sin(math.pi * ((q % 4) / 4)))
            web.append(Vector((math.sin(a) * rr, -math.cos(a) * rr, 0.0045)))
        verts = [Vector((0, 0.002, 0.006))] + web
        bot = [v + Vector((0, 0, -0.0025)) for v in verts]
        nv = len(verts)
        faces = [(0, q, q + 1) for q in range(1, nv - 1)] + [(nv, nv + q + 1, nv + q) for q in range(1, nv - 1)]
        faces += [(q, nv + q, nv + q + 1, q + 1) for q in range(1, nv - 1)]
        _mesh_from("foot_web", verts + bot, faces, feet, foot)
        for tp, ang in tips:
            claw_mesh("nail", 0.013, 0.0032, nail, foot, tuple(tp + Vector((0, 0.003, 0.0035))),
                      rot=(0, 0, ang), a0=-5, a1=70, flat=0.75)
    rig.mesh = body
    rig.head_mesh = head
    _apply_face(rig)
    return rig
