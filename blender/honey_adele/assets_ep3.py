"""EP3 'The Thanksgiving Turkey' 전용 에셋.

    build_gerald(...)          제럴드: 냉동 칠면조처럼 보이는 두부 칠면조 (그물망·성에 → 한 입 뜯으면 베이지 두부)
    build_rooftop(mode)        세트 2: 옥상 (타르 지붕, 물탱크, 굴뚝, 전구줄, 맨해튼 스카이라인 / dusk|night)
    build_table_dressing(...)  추수감사절 상차림: 호박파이, 캔 모양 크랜베리 젤리, '감사한 것' 냅킨 목록
    make_pebbles(...)          아델의 조약돌 (속 재료)
    make_camera(sd, key)       세로 1080x1920 카메라 (sd["cams"][key] = (loc, target, lens))
    render_defaults()          Cycles CPU 기본값

단위는 미터, 카메라는 -Y 쪽에서 +Y 를 바라본다 (animals.py 와 같은 규약).

테스트 렌더:
    python assets_ep3.py -- [pct=30] [samples=20] [fur=0.25] [mode=dusk] [cam=hero] [out=...]
"""
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animals as A  # noqa: E402

R = math.radians
FONT_HAND = "/usr/share/fonts/truetype/nanum/NanumSquareRoundB.ttf"
FONT_PRINT = "/usr/share/fonts/truetype/nanum/NanumSquareB.ttf"


# ----------------------------------------------------------------------------------------------
# 머티리얼 도우미
# ----------------------------------------------------------------------------------------------
def _n(nt, kind, loc=(0, 0), name=None, **inputs):
    n = nt.nodes.new(kind)
    n.location = loc
    if name:
        n.name = n.label = name
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def _math(nt, op, a, b=None, c=None, clamp=False, name=None):
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = op
    m.use_clamp = clamp
    if name:
        m.name = m.label = name
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            nt.links.new(v, m.inputs[i])
    return m.outputs[0]


def _mixc(nt, fac, a, b):
    """색 섞기 (fac, a, b 는 소켓 또는 값). 반환: 색 소켓."""
    m = nt.nodes.new("ShaderNodeMix")
    m.data_type = "RGBA"
    for idx, v in ((0, fac), (6, a), (7, b)):
        if isinstance(v, (int, float)):
            m.inputs[idx].default_value = v
        elif isinstance(v, tuple):
            m.inputs[idx].default_value = (*v[:3], 1) if len(v) == 3 else v
        else:
            nt.links.new(v, m.inputs[idx])
    return m.outputs[2]


def _ramp(nt, src, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    els = r.color_ramp.elements
    for i, (p, c) in enumerate(stops):
        e = els[i] if i < 2 else els.new(p)
        e.position = p
        e.color = (*c[:3], 1) if len(c) == 3 else c
    nt.links.new(src, r.inputs[0])
    return r.outputs[0]


def pbr(name, c1, c2=None, rough=0.5, rough2=None, scale=6.0, detail=6.0, bump=0.15, bump_dist=0.002,
        fine=0.0, fine_scale=120.0, coord="Object", sss=0.0, sss_radius=(1.0, 0.4, 0.2), coat=0.0,
        metal=0.0, spec=0.5, sheen=0.0, transmission=0.0):
    """사진풍 PBR: 노이즈로 색·거칠기 변화 + 큰 노이즈/잔 보로노이 범프. 반환 (mat, nodes dict)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = _n(nt, "ShaderNodeTexCoord", (-1200, 0))
    co = tc.outputs[coord]
    nz = _n(nt, "ShaderNodeTexNoise", (-1000, 200), Scale=scale, Detail=detail, Roughness=0.6)
    nt.links.new(co, nz.inputs["Vector"])
    c2 = c2 or tuple(min(1, x * 1.15) for x in c1)
    col = _ramp(nt, nz.outputs["Fac"], [(0.3, c1), (0.7, c2)])
    nt.links.new(col, b.inputs["Base Color"])
    r2 = rough if rough2 is None else rough2
    mr = _n(nt, "ShaderNodeMapRange", (-600, -100))
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.3, 0.7
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough, r2
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    h = nz.outputs["Fac"]
    if fine:
        vo = _n(nt, "ShaderNodeTexVoronoi", (-1000, -200), Scale=fine_scale)
        nt.links.new(co, vo.inputs["Vector"])
        h = _math(nt, "MULTIPLY_ADD", vo.outputs["Distance"], fine, h)
    bp = _n(nt, "ShaderNodeBump", (-300, -300), Strength=bump, Distance=bump_dist)
    nt.links.new(h, bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = sss_radius
        b.inputs["Subsurface Scale"].default_value = 0.01
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    return m, {"bsdf": b, "noise": nz, "bump": bp, "coord": co, "height": h}


def emissive(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = 0.2
    return m


# ----------------------------------------------------------------------------------------------
# 메시 도우미
# ----------------------------------------------------------------------------------------------
def bevel(ob, w=0.006, seg=2):
    md = ob.modifiers.new("bevel", "BEVEL")
    md.width, md.segments, md.limit_method = w, seg, "ANGLE"
    md.harden_normals = False
    return ob


def box(name, size, loc, mat, parent=None, rot=(0, 0, 0), bev=0.006, seg=2):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = A.link(bpy.data.objects.new(name, me))
    ob.location, ob.rotation_euler = loc, rot
    me.materials.append(mat)
    if parent:
        ob.parent = parent
    if bev:
        bevel(ob, bev, seg)
    return ob


def cyl(name, r, h, mat, loc, parent=None, rot=(0, 0, 0), seg=24, r2=None, bev=0.0):
    ob = A.cone(name, r, r if r2 is None else r2, h, mat, loc, parent, rot, seg=seg)
    for p in ob.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    if bev:
        bevel(ob, bev, 2)
    return ob


def lathe(name, prof, mat, loc=(0, 0, 0), parent=None, seg=48, smooth=True):
    """prof: [(r, z), ...] 아래→위. r=0 인 점은 극점."""
    verts, faces = [], []
    n = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in prof:
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(seg):
        i2 = (i + 1) % seg
        for j in range(n - 1):
            faces.append((i * n + j, i2 * n + j, i2 * n + j + 1, i * n + j + 1))
    ob = A._mesh_from(name, verts, faces, mat, parent, loc, smooth=smooth)
    bpy.context.view_layer.objects.active = ob
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(me)
    bm.free()
    return ob


def catenary(name, p0, p1, sag, mat, radius=0.004, n=24):
    p0, p1 = Vector(p0), Vector(p1)
    pts = []
    for i in range(n + 1):
        t = i / n
        p = p0.lerp(p1, t)
        p.z -= sag * 4 * t * (1 - t)
        pts.append(p)
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for sp_pt, p in zip(sp.points, pts):
        sp_pt.co = (*p, 1)
    ob = A.link(bpy.data.objects.new(name, cu))
    cu.materials.append(mat)
    return ob, pts


def text_obj(name, body, size, loc, mat, rot=(0, 0, 0), font=FONT_HAND, align="LEFT", parent=None, extrude=0.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    ob = A.link(bpy.data.objects.new(name, cu))
    ob.location, ob.rotation_euler = loc, rot
    cu.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _boolean(ob, cutter, name="bite", op="DIFFERENCE"):
    md = ob.modifiers.new(name, "BOOLEAN")
    md.operation = op
    md.object = cutter
    try:
        md.solver = "EXACT"
        md.material_mode = "TRANSFER"
    except Exception:
        pass
    return md


# ----------------------------------------------------------------------------------------------
# 제럴드 (GERALD) — 두부 칠면조
# ----------------------------------------------------------------------------------------------
def _gerald_skin_material(paint=False):
    """칠면조 껍질처럼 보이는 유바(두부 껍질): 창백한 살색, 닭살 범프, 성에(frost) + 매직 턱시도(paint).
    노드 'frost' (0..1), 'wet' (0..1), 'paint' (0/1) 의 Value 출력을 키프레임할 수 있다."""
    m, d = pbr("gerald_skin", (0.50, 0.32, 0.21), (0.66, 0.48, 0.32), rough=0.38, rough2=0.55, scale=9,
               bump=0.3, bump_dist=0.0015, fine=0.6, fine_scale=260, sss=0.15, sss_radius=(0.8, 0.5, 0.35))
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    skin = d["bsdf"]
    co = d["coord"]
    # 성에: 위를 향한 면 + 노이즈 패치. 하얀 거친 결정 + 반짝이는 잔 범프
    frost_v = _n(nt, "ShaderNodeValue", (-1000, 700), name="frost")
    frost_v.outputs[0].default_value = 1.0
    wet_v = _n(nt, "ShaderNodeValue", (-1000, 800), name="wet")
    wet_v.outputs[0].default_value = 0.0
    paint_v = _n(nt, "ShaderNodeValue", (-1000, 900), name="paint")
    paint_v.outputs[0].default_value = 1.0 if paint else 0.0
    geo = _n(nt, "ShaderNodeNewGeometry", (-1200, 500))
    sep = _n(nt, "ShaderNodeSeparateXYZ", (-1000, 500))
    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    fn = _n(nt, "ShaderNodeTexNoise", (-1000, 350), Scale=14.0, Detail=8.0, Roughness=0.65)
    nt.links.new(co, fn.inputs["Vector"])
    up = _math(nt, "MULTIPLY_ADD", sep.outputs["Z"], 0.35, 0.65)
    patch = _math(nt, "SUBTRACT", fn.outputs["Fac"], 0.42)
    patch = _math(nt, "MULTIPLY", patch, 5.0, clamp=True)
    fmask = _math(nt, "MULTIPLY", patch, up)
    fmask = _math(nt, "MULTIPLY", fmask, frost_v.outputs[0], clamp=True)
    frost = nt.nodes.new("ShaderNodeBsdfPrincipled")
    frost.inputs["Base Color"].default_value = (0.86, 0.9, 0.95, 1)
    frost.inputs["Roughness"].default_value = 0.55
    frost.inputs["Subsurface Weight"].default_value = 0.3
    frost.inputs["Subsurface Radius"].default_value = (0.6, 0.7, 1.0)
    frost.inputs["Subsurface Scale"].default_value = 0.004
    frost.inputs["Coat Weight"].default_value = 0.4
    fv = _n(nt, "ShaderNodeTexVoronoi", (-800, 300), Scale=900.0)
    nt.links.new(co, fv.inputs["Vector"])
    fb = _n(nt, "ShaderNodeBump", (-500, 300), Strength=0.6, Distance=0.0008)
    nt.links.new(_math(nt, "ADD", fv.outputs["Distance"], fn.outputs["Fac"]), fb.inputs["Height"])
    nt.links.new(fb.outputs[0], frost.inputs["Normal"])
    # 녹은 상태: 거칠기를 낮추고 물기 코트
    nt.links.new(wet_v.outputs[0], skin.inputs["Coat Weight"])
    skin.inputs["Coat Roughness"].default_value = 0.05
    # 매직 턱시도: 옆구리·등(|y| 큼, 아래쪽)은 검정, 가슴 윗면은 껍질 그대로. 가장자리는 손칠 노이즈
    sxyz = _n(nt, "ShaderNodeSeparateXYZ", (-1000, -500))
    nt.links.new(co, sxyz.inputs[0])
    ay = _math(nt, "ABSOLUTE", sxyz.outputs["Y"])
    pn = _n(nt, "ShaderNodeTexNoise", (-1000, -650), Scale=22.0, Detail=3.0)
    nt.links.new(co, pn.inputs["Vector"])
    edge = _math(nt, "MULTIPLY_ADD", pn.outputs["Fac"], 0.03, 0.06)
    side = _math(nt, "GREATER_THAN", ay, edge)
    low = _math(nt, "LESS_THAN", sxyz.outputs["Z"], _math(nt, "MULTIPLY_ADD", pn.outputs["Fac"], 0.02, -0.03))
    pmask = _math(nt, "MAXIMUM", side, low)
    pmask = _math(nt, "MULTIPLY", pmask, _math(nt, "LESS_THAN", sxyz.outputs["X"], 0.1))
    pmask = _math(nt, "MULTIPLY", pmask, paint_v.outputs[0])
    ink = nt.nodes.new("ShaderNodeBsdfPrincipled")
    ink.inputs["Base Color"].default_value = (0.012, 0.012, 0.016, 1)
    ink.inputs["Roughness"].default_value = 0.32
    sk_ink = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(pmask, sk_ink.inputs[0])
    nt.links.new(skin.outputs[0], sk_ink.inputs[1])
    nt.links.new(ink.outputs[0], sk_ink.inputs[2])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fmask, mix.inputs[0])
    nt.links.new(sk_ink.outputs[0], mix.inputs[1])
    nt.links.new(frost.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m, {"frost": frost_v, "wet": wet_v, "paint": paint_v}


def _tofu_material():
    m, d = pbr("gerald_tofu", (0.80, 0.70, 0.50), (0.90, 0.82, 0.64), rough=0.5, rough2=0.68, scale=30,
               detail=4, bump=0.35, bump_dist=0.0012, fine=1.2, fine_scale=420, sss=0.45,
               sss_radius=(1.0, 0.8, 0.5))
    return m


def _net_material():
    m, _ = pbr("gerald_net", (0.42, 0.035, 0.02), (0.55, 0.07, 0.03), rough=0.38, rough2=0.5, scale=40,
               bump=0.05, sss=0.2, sss_radius=(1.0, 0.2, 0.1))
    return m


def _diamond_net_mesh(name, rx, ry, rz, u=28, v=16):
    """다이아몬드 그물: 링마다 반 칸씩 엇갈린 점을 두 링 건너 마름모로 잇는다. 극축 = X (양 끝에서 모임)."""
    verts, faces = [], []
    idx = {}
    for k in range(1, v):
        th = math.pi * k / v
        off = 0.5 * (k % 2)
        for i in range(u):
            ph = 2 * math.pi * (i + off) / u
            idx[(k, i)] = len(verts)
            verts.append((math.cos(th) * rx, math.sin(th) * math.cos(ph) * ry, math.sin(th) * math.sin(ph) * rz))
    for k in range(1, v - 2):
        o = k % 2
        for i in range(u):
            faces.append((idx[(k, i)], idx[(k + 1, (i - 1 + o) % u)], idx[(k + 2, i)], idx[(k + 1, (i + o) % u)]))
    for pole, k, kk in ((0, 1, 2), (1, v - 1, v - 2)):     # 양 끝: 극점으로 모이는 삼각 부채
        c = len(verts)
        verts.append(((rx if pole == 0 else -rx) * 1.02, 0, 0))
        for i in range(u):
            faces.append((c, idx[(k, i)], idx[(k, (i + 1) % u)]))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    return me


def build_gerald(loc=(0, 0, 0), turn=0.0, net=True, frost=1.0, paint=False, cut=None, label=True, film=False,
                 parent=None):
    """GERALD — 냉동 칠면조로 보이는 두부 칠면조 (길이 ~0.40m, 폭 ~0.29m, 높이 ~0.22m, 가슴이 위).
    다리(드럼스틱)는 +X 쪽, 목 쪽은 -X. root 바닥 중심.

    net:   빨간 플라스틱 그물망 + 양 끝 알루미늄 클립
    frost: 0..1 성에 양 (재질 노드 'frost'; 녹는 장면은 g["frost"].outputs[0] 키프레임)
    paint: 매직 턱시도 + 아델 눈테 같은 흰 동그라미 눈 (2막 '펭귄 분장')
    cut:   None | 'bite' (허니가 한 입: 가리비 모양 이빨 자국, 단면 베이지 두부) | 'slice' (칼로 자른 단면)
           모디파이어는 항상 만들어지고 cut=None 이면 꺼진 상태. g["cut_mods"] 의 show_render/show_viewport
           를 키프레임해 '공개' 순간을 연출할 수 있다.
    label: 뒤쪽(+Y) 그물 위 라벨 "HARVEST GOBBLER · 100% PLANT-BASED · 100% 식물성"
    film:  투명 비닐 (선택, 렌더 비용 증가)

    반환 dict: root, body, net, film, label, cutters{bite,slice}, cut_mods[...], mats{skin,tofu,net},
              frost/wet/paint (Value 노드), anchors{beak_kiss, bite, hug_l, hug_r, label, top, sled_seat}
    """
    root = A.empty("gerald_root", loc, parent, rot=(0, 0, turn))
    skin, ctl = _gerald_skin_material(paint)
    ctl["frost"].outputs[0].default_value = frost
    tofu = _tofu_material()
    E = [
        ("ELLIPSOID", (0.0, 0, 0.0), 1.0, (0.2, 0.15, 0.1), None, 2.0),
        ("ELLIPSOID", (-0.02, 0, 0.045), 1.0, (0.18, 0.13, 0.08), None, 2.0),
        ("ELLIPSOID", (-0.01, 0.05, 0.085), 1.0, (0.15, 0.075, 0.075), None, 2.0),   # 가슴 좌
        ("ELLIPSOID", (-0.01, -0.05, 0.085), 1.0, (0.15, 0.075, 0.075), None, 2.0),  # 가슴 우
        ("ELLIPSOID", (-0.15, 0, 0.01), 1.0, (0.08, 0.1, 0.075), None, 2.0),        # 목 쪽(넓은 가슴 앞)
        ("ELLIPSOID", (-0.06, 0.11, -0.005), 1.0, (0.1, 0.045, 0.055), (0, 0, R(-8)), 2.0),  # 날개(접힘)
        ("ELLIPSOID", (-0.06, -0.11, -0.005), 1.0, (0.1, 0.045, 0.055), (0, 0, R(8)), 2.0),
    ]
    for s in (1, -1):
        E += [
            ("ELLIPSOID", (0.1, s * 0.085, 0.04), 1.0, (0.1, 0.065, 0.07), (0, R(-25), 0), 2.0),   # 허벅지
            ("CAPSULE", (0.165, s * 0.06, 0.085), 0.042, (0.03, 0, 0), (0, R(-35), s * R(-15)), 2.0),  # 드럼스틱
            ("BALL", (0.205, s * 0.04, 0.115), 0.026, None, None, 2.0),                            # 관절 끝
        ]
    body = A.meta("gerald_body", E, res=0.006, parent=root)
    body.data.materials.append(skin)
    body.data.materials.append(tofu)
    zmin = min(v.co.z for v in body.data.vertices)
    body.location.z = -zmin
    dims = [max(v.co[i] for v in body.data.vertices) - min(v.co[i] for v in body.data.vertices) for i in range(3)]
    ztop = dims[2]
    # 매직 무늬 마스크는 오브젝트 좌표를 쓰므로 바닥 기준 높이로 맞춘다
    # (low 마스크 0.055 는 몸 중심 기준 → 바닥에서 ~0.13m 아래쪽 옆구리)

    # 컷 (공개): 가리비 모양 이빨 자국 / 칼 단면. 커터 재질 = 두부 → 단면이 베이지
    cutters, mods = {}, []
    btree = A.bvh_of(body)
    bdir = Vector((-1.0, -0.7, 1.0)).normalized()
    bite_p, bite_n = A.surf_hit(body, (-0.04, 0.0, 0.03), bdir, btree)
    bite_el = [("BALL", (0.0, 0.0, 0.0), 0.11, None, None, 2.0)]
    for k in range(11):
        a = R(-100 + 20 * k)
        bite_el.append(("BALL", (0.075 * math.cos(a), 0.075 * math.sin(a), 0.0), 0.04, None, None, 2.0))
    bc = A.meta("gerald_bite_cutter", bite_el, res=0.005, parent=body, loc=tuple(bite_p + bite_n * 0.012))
    # 컷 평면(링)을 표면에 대략 수직으로: 로컬 Z = 표면 접선
    bc.rotation_euler = (bite_n.to_track_quat("X", "Z")).to_euler()
    bc.data.materials.append(tofu)
    bc.display_type = "WIRE"
    bc.hide_render = True
    sc = box("gerald_slice_cutter", (0.12, 0.4, 0.4), (-0.21, 0, 0.0), tofu, body, rot=(0, R(-12), 0), bev=0)
    sc.display_type = "WIRE"
    sc.hide_render = True
    cutters["bite"], cutters["slice"] = bc, sc
    for key, c in cutters.items():
        md = _boolean(body, c, "cut_" + key)
        md.show_viewport = md.show_render = (cut == key)
        mods.append(md)

    g = {"root": root, "body": body, "mats": {"skin": skin, "tofu": tofu}, "cutters": cutters, "cut_mods": mods,
         "frost": ctl["frost"], "wet": ctl["wet"], "paint": ctl["paint"], "net": None, "film": None,
         "label": None, "eyes": []}

    # 볼록 껍질(그물·비닐이 오목한 곳을 건너뛰게)
    bm = bmesh.new()
    bm.from_mesh(body.data)
    ch = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=list(set(ch["geom_interior"]) | set(ch["geom_unused"])), context="VERTS")
    hme = bpy.data.meshes.new("gerald_hull")
    bm.to_mesh(hme)
    bm.free()
    hull = A.link(bpy.data.objects.new("gerald_hull", hme))
    hull.parent = body
    hull.hide_render = True
    hull.hide_set(True)
    cx = 0.5 * (max(v.co.x for v in hme.vertices) + min(v.co.x for v in hme.vertices))
    cz = 0.5 * (max(v.co.z for v in hme.vertices) + min(v.co.z for v in hme.vertices))

    if net:
        nm = _net_material()
        g["mats"]["net"] = nm
        me = _diamond_net_mesh("gerald_net", dims[0] * 0.62, dims[1] * 0.62, dims[2] * 0.62, u=36, v=18)
        no = A.link(bpy.data.objects.new("gerald_net", me))
        no.parent = body
        no.location = (cx, 0, cz)
        me.materials.append(nm)
        sw = no.modifiers.new("wrap", "SHRINKWRAP")
        sw.target, sw.wrap_method, sw.offset = hull, "NEAREST_SURFACEPOINT", 0.003
        wf = no.modifiers.new("strands", "WIREFRAME")
        wf.thickness, wf.use_even_offset, wf.use_relative_offset = 0.0011, False, False
        sub = no.modifiers.new("round", "SUBSURF")
        sub.levels = sub.render_levels = 1
        for key, c in cutters.items():
            md = _boolean(no, c, "cut_" + key)
            md.show_viewport = md.show_render = (cut == key)
            mods.append(md)
        g["net"] = no
        # 양 끝 클립 + 모인 그물 꼬리
        alu, _ = pbr("gerald_clip", (0.62, 0.63, 0.65), rough=0.28, rough2=0.4, scale=60, bump=0.1, metal=1.0)
        htree = A.bvh_of(hull)
        for sgn in (1, -1):
            pole = Vector((cx + sgn * dims[0] * 0.62 * 1.02, 0, cz))
            hp, hn, _, _ = htree.find_nearest(pole)
            hn = (hp - Vector((cx, 0, cz))).normalized()
            q = hn.to_track_quat("Z", "Y").to_euler()
            c = cyl("gerald_clip", 0.009, 0.014, alu, tuple(hp + hn * 0.008), body, seg=12, bev=0.002)
            c.rotation_euler = q
            t = cyl("gerald_net_tail", 0.007, 0.03, nm, tuple(hp + hn * 0.028), body, seg=10, r2=0.012)
            t.rotation_euler = q

    if film:
        fm, _ = pbr("gerald_film", (0.95, 0.95, 0.95), rough=0.08, rough2=0.25, scale=25, bump=0.4,
                    bump_dist=0.002, transmission=1.0, spec=0.5)
        fo = A.link(bpy.data.objects.new("gerald_film", hme.copy()))
        fo.parent = body
        fo.data.materials.append(fm)
        sd = fo.modifiers.new("subd", "SUBSURF")
        sd.levels = sd.render_levels = 2
        sw = fo.modifiers.new("wrap", "SHRINKWRAP")
        sw.target, sw.wrap_method, sw.offset = hull, "NEAREST_SURFACEPOINT", 0.0015
        for p in fo.data.polygons:
            p.use_smooth = True
        g["film"] = fo

    if label:
        lab_m, _ = pbr("gerald_label", (0.93, 0.89, 0.78), rough=0.45, scale=80, bump=0.05)
        ink = A.principled("gerald_label_ink", (0.45, 0.06, 0.03), rough=0.5)
        ink2 = A.principled("gerald_label_ink2", (0.05, 0.25, 0.08), rough=0.5)
        tree = A.bvh_of(hull)
        p, nrm = A.surf_hit(hull, (0.0, 0.0, cz), (0, 1, 0.35), tree)
        lab = A.empty("gerald_label", tuple(p + nrm * 0.006), body)
        lab.rotation_euler = nrm.to_track_quat("Z", "Y").to_euler()
        pl = box("gerald_label_card", (0.13, 0.075, 0.0008), (0, 0, 0), lab_m, lab, bev=0.0)
        bend = pl.modifiers.new("curve", "SIMPLE_DEFORM")
        bend.deform_method, bend.angle, bend.deform_axis = "BEND", R(25), "Y"
        text_obj("gerald_label_t1", "HARVEST GOBBLER", 0.016, (0, 0.018, 0.001), ink, font=FONT_PRINT,
                 align="CENTER", parent=lab)
        text_obj("gerald_label_t2", "100% PLANT-BASED ROAST", 0.0075, (0, -0.004, 0.001), ink2,
                 font=FONT_PRINT, align="CENTER", parent=lab)
        text_obj("gerald_label_t3", "100% 식물성 · 두부", 0.009, (0, -0.022, 0.001), ink2, font=FONT_PRINT,
                 align="CENTER", parent=lab)
        g["label"] = lab

    if paint:
        # 아델과 똑같은 흰 눈테 + 놀란 눈 (목 쪽 윗면에 매직으로)
        white = A.principled("gerald_paint_white", (0.9, 0.9, 0.88), rough=0.3)
        blk = A.principled("gerald_paint_black", (0.01, 0.01, 0.012), rough=0.3)
        tree = A.bvh_of(body)
        for s in (1, -1):
            p, nrm, _, _ = tree.ray_cast(Vector((-0.12, s * 0.045, 0.6)), Vector((0, -s * 0.3, -1)).normalized())
            if p is None:
                continue
            nrm = nrm if nrm.z > 0 else -nrm
            q = nrm.to_track_quat("Z", "Y").to_euler()
            ring = cyl("gerald_eye_ring", 0.022, 0.0012, white, tuple(p + nrm * 0.0006), body, seg=20)
            ring.rotation_euler = q
            dot = cyl("gerald_eye_dot", 0.008, 0.0012, blk, tuple(p + nrm * 0.0013), body, seg=14)
            dot.rotation_euler = q
            g["eyes"] += [ring, dot]

    loc_w = lambda v: tuple(Vector(v))  # noqa: E731  (root 로컬)
    g["anchors"] = {
        "top": loc_w((0, 0, ztop)),
        "beak_kiss": loc_w((-0.02, -0.06, ztop - 0.01)),      # 아델 부리가 얼어붙는 가슴 윗면
        "bite": loc_w(tuple(bite_p + Vector((0, 0, -zmin)))),   # 허니가 무는 곳 (표면)
        "hug_l": loc_w((0, 0.15, ztop * 0.6)),
        "hug_r": loc_w((0, -0.15, ztop * 0.6)),
        "label": loc_w((0, 0.15, ztop * 0.55)),
        "sled_seat": loc_w((0, 0, ztop)),                      # 썰매(터보건) 탈 때 아델 배 위치
    }
    g["dims"] = tuple(dims)
    return g


def make_pebbles(n=6, center=(0, 0, 0), spread=0.05, parent=None, seed=3):
    """아델의 조약돌: 납작하고 매끈한 회색 돌 (지름 2~3cm)."""
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        m, _ = pbr(f"pebble_{i}", (0.1 + 0.06 * rnd.random(), 0.1, 0.095), (0.22, 0.21, 0.2), rough=0.35, rough2=0.55,
                   scale=40, bump=0.1, coat=0.3)
        r = 0.014 + 0.006 * rnd.random()
        p = (center[0] + rnd.uniform(-spread, spread), center[1] + rnd.uniform(-spread, spread), center[2] + r * 0.5)
        ob = A.sphere(f"pebble_{i}", r, m, p, parent, scale=(1.2, 1.0, 0.55), seg=16,
                      rot=(0, 0, rnd.uniform(0, 3)))
        out.append(ob)
    return out


# ----------------------------------------------------------------------------------------------
# 옥상 세트 (ROOFTOP)
# ----------------------------------------------------------------------------------------------
def _tar_material():
    m, d = pbr("roof_tar", (0.035, 0.034, 0.036), (0.075, 0.07, 0.066), rough=0.7, rough2=0.92, scale=4.0,
               bump=0.35, bump_dist=0.004, fine=0.6, fine_scale=180)
    nt = m.node_tree
    # 롤 루핑 겹침 이음매 (0.9m 간격) + 덧바른 타르 패치(더 검고 매끈)
    wv = _n(nt, "ShaderNodeTexWave", (-1000, -500), Scale=1.0 / 0.9 * 0.5, Distortion=0.4, Detail=1.0)
    wv.wave_type, wv.bands_direction, wv.wave_profile = "BANDS", "Y", "SAW"
    nt.links.new(d["coord"], wv.inputs["Vector"])
    seam = _math(nt, "GREATER_THAN", wv.outputs["Fac"], 0.97)
    bp = d["bump"]
    h = _math(nt, "MULTIPLY_ADD", seam, 0.8, d["height"])
    nt.links.new(h, bp.inputs["Height"])
    pt = _n(nt, "ShaderNodeTexNoise", (-1000, -800), Scale=1.4, Detail=3.0)
    nt.links.new(d["coord"], pt.inputs["Vector"])
    patch = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", pt.outputs["Fac"], 0.6), 12.0, clamp=True)
    b = d["bsdf"]
    col_in = b.inputs["Base Color"].links[0].from_socket
    nt.links.new(_mixc(nt, _math(nt, "MULTIPLY", patch, 0.7), col_in, (0.02, 0.02, 0.022)), b.inputs["Base Color"])
    rin = b.inputs["Roughness"].links[0].from_socket
    nt.links.new(_math(nt, "SUBTRACT", rin, _math(nt, "MULTIPLY", patch, 0.4)), b.inputs["Roughness"])
    return m


def _brick_material(name="roof_brick", base=(0.36, 0.12, 0.07), scale=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = _n(nt, "ShaderNodeTexCoord", (-1200, 0))
    # 벽돌은 박스의 '바깥 표면' 좌표가 필요 → Object 좌표의 X+Y 를 가로로
    sep = _n(nt, "ShaderNodeSeparateXYZ", (-1000, 0))
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    comb = _n(nt, "ShaderNodeCombineXYZ", (-800, 0))
    nt.links.new(_math(nt, "ADD", sep.outputs["X"], sep.outputs["Y"]), comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    br = _n(nt, "ShaderNodeTexBrick", (-600, 0), Scale=1.0 / scale, **{"Mortar Size": 0.012,
                                                                       "Brick Width": 0.2, "Row Height": 0.068})
    br.inputs["Color1"].default_value = (*base, 1)
    br.inputs["Color2"].default_value = (base[0] * 0.7, base[1] * 0.75, base[2] * 0.8, 1)
    br.inputs["Mortar"].default_value = (0.42, 0.4, 0.37, 1)
    br.offset = 0.5
    nt.links.new(comb.outputs[0], br.inputs["Vector"])
    nz = _n(nt, "ShaderNodeTexNoise", (-600, -300), Scale=30, Detail=8)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    soot = _n(nt, "ShaderNodeTexNoise", (-600, -500), Scale=2.0, Detail=4)
    nt.links.new(tc.outputs["Object"], soot.inputs["Vector"])
    col = _mixc(nt, _math(nt, "MULTIPLY", nz.outputs["Fac"], 0.35), br.outputs["Color"], (0.12, 0.1, 0.09))
    col = _mixc(nt, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", soot.outputs["Fac"], 0.45), 1.2, clamp=True),
                col, (0.05, 0.045, 0.045))
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    bp = _n(nt, "ShaderNodeBump", (-200, -300), Strength=0.6, Distance=0.006)
    nt.links.new(_math(nt, "MULTIPLY_ADD", br.outputs["Fac"], -1.0, _math(nt, "MULTIPLY", nz.outputs["Fac"], 0.3)),
                 bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def _wood_tank_material():
    """뉴욕 물탱크: 비바람에 바랜 삼나무 판재(세로 판 줄) + 물얼룩."""
    m, d = pbr("tank_wood", (0.20, 0.14, 0.10), (0.36, 0.29, 0.22), rough=0.7, rough2=0.9, scale=3,
               bump=0.3, bump_dist=0.003)
    nt = m.node_tree
    gr = _n(nt, "ShaderNodeTexGradient", (-1000, -500))
    gr.gradient_type = "RADIAL"
    nt.links.new(d["coord"], gr.inputs["Vector"])
    stave = _math(nt, "FRACT", _math(nt, "MULTIPLY", gr.outputs["Fac"], 64.0))
    groove = _math(nt, "LESS_THAN", stave, 0.06)
    grain = _n(nt, "ShaderNodeTexWave", (-1000, -700), Scale=0.6, Distortion=6.0, Detail=4.0)
    grain.bands_direction = "Z"
    nt.links.new(d["coord"], grain.inputs["Vector"])
    sx = _n(nt, "ShaderNodeSeparateXYZ", (-1000, -900))
    nt.links.new(d["coord"], sx.inputs[0])
    streak = _n(nt, "ShaderNodeTexNoise", (-1000, -1000), Scale=1.5, Detail=6)
    sc = _n(nt, "ShaderNodeCombineXYZ", (-1100, -1000))
    nt.links.new(_math(nt, "MULTIPLY", gr.outputs["Fac"], 40.0), sc.inputs["X"])
    nt.links.new(_math(nt, "MULTIPLY", sx.outputs["Z"], 0.15), sc.inputs["Y"])
    nt.links.new(sc.outputs[0], streak.inputs["Vector"])
    b = d["bsdf"]
    col = b.inputs["Base Color"].links[0].from_socket
    col = _mixc(nt, _math(nt, "MULTIPLY", streak.outputs["Fac"], 0.6), col, (0.09, 0.07, 0.06))
    col = _mixc(nt, groove, col, (0.04, 0.03, 0.025))
    nt.links.new(col, b.inputs["Base Color"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", groove, -1.0), _math(nt, "MULTIPLY", grain.outputs["Fac"], 0.3))
    nt.links.new(h, d["bump"].inputs["Height"])
    return m


def _skyline_material(dusk=True):
    """멀리 맨해튼: 어두운 파사드 + 무작위로 켜진 창문(따뜻/차가운) + 거리 안개."""
    m = bpy.data.materials.new("skyline")
    m.use_nodes = True
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    b = nt.nodes["Principled BSDF"]
    tc = _n(nt, "ShaderNodeTexCoord", (-1600, 0))
    sep = _n(nt, "ShaderNodeSeparateXYZ", (-1400, 0))
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    hcoord = _math(nt, "ADD", sep.outputs["X"], sep.outputs["Y"])
    hu = _math(nt, "DIVIDE", hcoord, 1.7)
    vz = _math(nt, "DIVIDE", sep.outputs["Z"], 3.4)
    u = _math(nt, "FRACT", hu)
    v = _math(nt, "FRACT", vz)
    mu = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", u, 0.22), _math(nt, "LESS_THAN", u, 0.78))
    mv = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", v, 0.28), _math(nt, "LESS_THAN", v, 0.8))
    geo = _n(nt, "ShaderNodeNewGeometry", (-1400, -400))
    gs = _n(nt, "ShaderNodeSeparateXYZ", (-1200, -400))
    nt.links.new(geo.outputs["Normal"], gs.inputs[0])
    side = _math(nt, "LESS_THAN", _math(nt, "ABSOLUTE", gs.outputs["Z"]), 0.5)
    win = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", mu, mv), side)
    cell = _n(nt, "ShaderNodeCombineXYZ", (-1000, 300))
    nt.links.new(_math(nt, "FLOOR", hu), cell.inputs["X"])
    nt.links.new(_math(nt, "FLOOR", vz), cell.inputs["Y"])
    nt.links.new(_math(nt, "FLOOR", _math(nt, "DIVIDE", sep.outputs["Y"], 30.0)), cell.inputs["Z"])
    wn = _n(nt, "ShaderNodeTexWhiteNoise", (-800, 300))
    wn.noise_dimensions = "3D"
    nt.links.new(cell.outputs[0], wn.inputs["Vector"])
    lit = _math(nt, "GREATER_THAN", wn.outputs["Value"], 0.6 if dusk else 0.5)
    wcol = _ramp(nt, wn.outputs["Color"].node.outputs["Value"] if False else wn.outputs["Value"],
                 [(0.5, (1.0, 0.62, 0.3)), (0.9, (0.75, 0.85, 1.0))])
    # 건물별 파사드 색
    bcell = _n(nt, "ShaderNodeCombineXYZ", (-1000, -700))
    nt.links.new(_math(nt, "FLOOR", _math(nt, "DIVIDE", sep.outputs["X"], 23.0)), bcell.inputs["X"])
    nt.links.new(_math(nt, "FLOOR", _math(nt, "DIVIDE", sep.outputs["Y"], 23.0)), bcell.inputs["Y"])
    bn = _n(nt, "ShaderNodeTexWhiteNoise", (-800, -700))
    bn.noise_dimensions = "3D"
    nt.links.new(bcell.outputs[0], bn.inputs["Vector"])
    fac = _ramp(nt, bn.outputs["Value"], [(0.0, (0.05, 0.05, 0.06)), (1.0, (0.16, 0.13, 0.11))])
    nt.links.new(fac, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    nt.links.new(wcol, b.inputs["Emission Color"])
    cam = _n(nt, "ShaderNodeCameraData", (-800, -1000))
    haze_pre = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", cam.outputs["View Distance"], 80.0), 1.0 / 2600.0,
                     clamp=True)
    nt.links.new(_math(nt, "MULTIPLY", _math(nt, "MULTIPLY", win, lit), _math(nt, "MULTIPLY_ADD", haze_pre, 5.0, 1.2 if dusk else 2.5)),
                 b.inputs["Emission Strength"])
    # 대기 원근
    haze = _math(nt, "POWER", haze_pre, 0.8)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.75, 0.42, 0.36, 1) if dusk else (0.08, 0.09, 0.16, 1)
    em.inputs["Strength"].default_value = 0.4 if dusk else 0.25
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(_math(nt, "MULTIPLY", haze, 0.6), mx.inputs[0])
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def _world(mode):
    w = bpy.data.worlds.new("ep3_sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = _n(nt, "ShaderNodeTexCoord", (-900, 0))
    sep = _n(nt, "ShaderNodeSeparateXYZ", (-700, 0))
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    if mode == "dusk":
        stops = [(0.47, (0.06, 0.04, 0.06)), (0.5, (1.0, 0.42, 0.16)), (0.53, (0.9, 0.38, 0.3)),
                 (0.6, (0.32, 0.2, 0.38)), (0.75, (0.06, 0.08, 0.2)), (1.0, (0.015, 0.025, 0.07))]
        strength = 1.4
    else:
        stops = [(0.47, (0.02, 0.02, 0.03)), (0.5, (0.25, 0.14, 0.12)), (0.55, (0.06, 0.06, 0.12)),
                 (0.8, (0.01, 0.015, 0.04)), (1.0, (0.004, 0.006, 0.015))]
        strength = 1.0
    # Generated z 는 시선 방향 z 를 0..1 로 (0.5 = 지평선)
    z = _math(nt, "MULTIPLY_ADD", sep.outputs["Z"], 0.5, 0.5)
    r = nt.nodes.new("ShaderNodeValToRGB")
    els = r.color_ramp.elements
    for i, (p, c) in enumerate(stops):
        e = els[i] if i < 2 else els.new(p)
        e.position, e.color = p, (*c, 1)
    nt.links.new(z, r.inputs[0])
    nt.links.new(r.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return w


def _skyline(mode, seed=11):
    rnd = random.Random(seed)
    mat = _skyline_material(mode == "dusk")
    bm = bmesh.new()

    def add_box(x, y, w, d, z0, h):
        res = bmesh.ops.create_cube(bm, size=1.0)
        for vv in res["verts"]:
            vv.co = Vector((x + vv.co.x * w, y + vv.co.y * d, z0 + (vv.co.z + 0.5) * h))

    # 가까운 브루클린 이웃 지붕 (대부분 우리 지붕보다 낮다)
    for i in range(22):
        x = -60 + i * 6 + rnd.uniform(-1, 1)
        add_box(x, rnd.uniform(16, 40), rnd.uniform(5, 7), rnd.uniform(10, 16), -20, 20 + rnd.uniform(-3, 2.5))
    for i in range(30):
        add_box(rnd.uniform(-200, 200), rnd.uniform(60, 400), rnd.uniform(10, 30), rnd.uniform(10, 30), -30,
                30 + rnd.uniform(-4, 8))
    # 강 건너 맨해튼 (0.9 ~ 2.6km)
    for y0, y1, hmin, hmax, n in ((900, 1300, 40, 160, 90), (1300, 1900, 80, 260, 110), (1900, 2600, 120, 330, 70)):
        for i in range(n):
            x = rnd.gauss(0, 0.32) * y1
            y = rnd.uniform(y0, y1)
            h = rnd.uniform(hmin, hmax) * (1.0 if rnd.random() > 0.12 else 1.45)
            w = rnd.uniform(25, 55)
            add_box(x, y, w, rnd.uniform(25, 50), -30, h)
            if h > 150 and rnd.random() < 0.6:   # 셋백
                add_box(x, y, w * 0.65, w * 0.65, -30 + h, h * 0.15)
    # 엠파이어 스테이트풍 랜드마크 (단계형 + 첨탑)
    ex, ey = 260, 1500
    for (w, h0, h) in ((70, -30, 140), (50, 110, 130), (36, 240, 80), (24, 320, 30), (15, 350, 22)):
        add_box(ex, ey, w, w * 0.8, h0, h)
    me = bpy.data.meshes.new("skyline")
    bm.to_mesh(me)
    bm.free()
    ob = A.link(bpy.data.objects.new("skyline", me))
    me.materials.append(mat)
    # 첨탑 + 추수감사절 주황 조명
    top = emissive("es_top_light", (1.0, 0.45, 0.1), 25.0)
    cyl("es_crown", 8, 26, top, (ex, ey, 385), seg=16, r2=5)
    cyl("es_spire", 2.0, 70, emissive("es_spire", (1.0, 0.75, 0.5), 6.0), (ex, ey, 433), seg=8, r2=0.3)
    # 비행기 경고등 몇 개
    red = emissive("beacon", (1.0, 0.05, 0.03), 60.0)
    for i in range(6):
        A.sphere("beacon", 2.5, red, (rnd.uniform(-500, 500), rnd.uniform(1300, 2400), rnd.uniform(250, 330)), seg=8)
    return ob


def build_rooftop(mode="dusk"):
    """세트 2: 브루클린 5층 워크업의 옥상. 지붕면 z=0, 앞(카메라) -Y, 맨해튼은 +Y 먼 곳.
    mode: 'dusk' (해질녘, 기본) | 'night'

    반환 sd: {"root", "objects", "lights", "anchors", "cams", "tank_lid" (뚜껑 힌지 empty: rotation_euler.x
             음수로 열림), "tank_water" (물 표면, 쏟아지는 물 시뮬레이션 기준), "bulbs" [전구 메시]}
    anchors: honey_mark, adele_mark, larry_mark, gerald_spot, tank_hatch, tank_drop (허니 착지),
             fire_escape_top (래리 등장), chimney, crate_top (상차림 놓는 곳)
    cams:    wide, two_shot, huddle (아델+제럴드), tank, larry_entry, gerald_insert
    """
    rnd = random.Random(5)
    _world(mode)
    root = A.empty("rooftop_root")
    objs = []
    tar = _tar_material()
    brick = _brick_material()
    coping, _ = pbr("coping_stone", (0.42, 0.40, 0.37), (0.55, 0.53, 0.5), rough=0.8, rough2=0.95, scale=4,
                    bump=0.3, fine=0.4, fine_scale=90)
    steel, _ = pbr("tower_steel", (0.08, 0.075, 0.07), (0.22, 0.1, 0.05), rough=0.55, rough2=0.85, scale=3,
                   bump=0.25, metal=0.7)
    rust, _ = pbr("rust_iron", (0.13, 0.05, 0.025), (0.28, 0.12, 0.05), rough=0.6, rough2=0.9, scale=7,
                  bump=0.3, fine=0.5, fine_scale=150, metal=0.4)
    shingle, _ = pbr("tank_roof", (0.06, 0.06, 0.065), (0.12, 0.11, 0.1), rough=0.7, rough2=0.9, scale=5,
                     bump=0.4, fine=0.3)
    wood = _wood_tank_material()
    flash, _ = pbr("flashing", (0.35, 0.36, 0.37), (0.5, 0.5, 0.5), rough=0.35, rough2=0.6, scale=8, bump=0.1,
                   metal=1.0)

    # 지붕면 (12 x 11 m) — 바닥 살짝 울퉁불퉁
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=60, y_segments=55, size=1.0)
    for vv in bm.verts:
        vv.co = Vector((vv.co.x * 6.0, vv.co.y * 5.5 + 2.5, 0.006 * math.sin(vv.co.x * 9) * math.cos(vv.co.y * 7)))
    me = bpy.data.meshes.new("roof")
    bm.to_mesh(me)
    bm.free()
    roof = A.link(bpy.data.objects.new("roof", me))
    me.materials.append(tar)
    objs.append(roof)
    # 파라펫 (높이 0.95m, 두께 0.3m) + 코핑석. 앞(-Y)은 열어 둔다 (카메라 쪽)
    H = 0.95
    for name, (cx, cy, sx, sy) in {"parapet_back": (0, 8.15, 12.6, 0.3), "parapet_l": (-6.15, 2.5, 0.3, 11.0),
                                   "parapet_r": (6.15, 2.5, 0.3, 11.0)}.items():
        objs.append(box(name, (sx, sy, H), (cx, cy, H / 2), brick, root, bev=0.01))
        n = int(max(sx, sy) / 0.6)
        for i in range(n):
            t = (i + 0.5) / n - 0.5
            p = (cx + t * sx if sx > sy else cx, cy + t * sy if sy > sx else cy, H + 0.04)
            sz = (sx / n - 0.008 if sx > sy else 0.38, sy / n - 0.008 if sy > sx else 0.38, 0.08)
            objs.append(box("coping", sz, p, coping, root, bev=0.012))
    # 지붕과 파라펫 만나는 곳 플래싱 띠
    for cx, cy, sx, sy in ((0, 7.97, 12.0, 0.06), (-5.97, 2.5, 0.06, 11.0), (5.97, 2.5, 0.06, 11.0)):
        objs.append(box("flashing", (sx, sy, 0.22), (cx, cy, 0.11), tar, root, bev=0.02))

    # 물탱크: 철골 스탠드(2.2m) + 삼나무 탱크(지름 2.6m, 높이 2.4m) + 원뿔 지붕 + 열리는 뚜껑
    tx, ty, base = -2.6, 4.6, 2.2
    tank = A.empty("water_tower", (tx, ty, 0), root)
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(box("tower_leg", (0.14, 0.14, base), (sx * 0.95, sy * 0.95, base / 2), steel, tank,
                            bev=0.008))
            objs.append(box("leg_plate", (0.35, 0.35, 0.03), (sx * 0.95, sy * 0.95, 0.015), rust, tank, bev=0.004))
    for a in range(4):   # X 브레이스
        ang = a * math.pi / 2
        c = Vector((math.cos(ang), math.sin(ang), 0)) * 0.95
        tangent = Vector((-math.sin(ang), math.cos(ang), 0))
        L = math.hypot(1.9, base - 0.3)
        tilt = math.atan2(base - 0.3, 1.9)
        for s in (1, -1):
            br = cyl("tower_brace", 0.014, L, rust, (c.x, c.y, base / 2), tank, seg=8)
            q = (tangent * 1.9 * s + Vector((0, 0, base - 0.3))).normalized()
            br.rotation_euler = q.to_track_quat("Z", "Y").to_euler()
    objs.append(box("tower_deck", (2.4, 2.4, 0.12), (0, 0, base + 0.06), steel, tank, bev=0.01))
    for i in range(9):
        objs.append(box("deck_beam", (2.6, 0.1, 0.06), (0, -1.2 + i * 0.3, base + 0.15), wood, tank, bev=0.006))
    tr, th = 1.3, 2.4
    body = lathe("tank_body", [(0, base + 0.18), (tr, base + 0.18), (tr * 1.02, base + 0.18 + th * 0.5),
                               (tr, base + 0.18 + th), (0, base + 0.18 + th)], wood, parent=tank, seg=64)
    objs.append(body)
    for k in range(6):   # 강철 띠
        z = base + 0.35 + k * (th - 0.35) / 5.2
        rr = tr * (1.0 + 0.02 * math.sin(math.pi * (z - base - 0.18) / th)) + 0.012
        A.torus("tank_hoop", rr, 0.011, rust, (0, 0, z), tank, scale=(1, 1, 0.8))
    roof_z = base + 0.18 + th
    objs.append(lathe("tank_roof", [(tr + 0.12, roof_z - 0.02), (tr + 0.12, roof_z + 0.03), (0.12, roof_z + 1.0),
                                    (0.0, roof_z + 1.04)], shingle, parent=tank, seg=48))
    cyl("tank_finial", 0.05, 0.25, rust, (0, 0, roof_z + 1.12), tank, seg=12, r2=0.01)
    # 뚜껑 (카메라 쪽 경사면, 힌지 = 위쪽 모서리)
    hinge_r = 0.62
    slope = math.atan2(0.97, tr)
    hinge_z = roof_z + 0.03 + (tr + 0.12 - hinge_r) / tr * 0.97
    hinge = A.empty("tank_lid_hinge", (0, -hinge_r, hinge_z + 0.01), tank, rot=(slope, 0, 0))
    frame = A.empty("tank_hatch_frame", (0, -hinge_r, hinge_z), tank, rot=(slope, 0, 0))
    box("tank_lid", (0.55, 0.5, 0.04), (0, -0.25, 0.02), wood, hinge, bev=0.006)
    box("tank_lid_handle", (0.16, 0.03, 0.04), (0, -0.4, 0.05), rust, hinge, bev=0.004)
    water_m, _ = pbr("tank_water", (0.01, 0.015, 0.015), rough=0.05, rough2=0.1, scale=6, bump=0.1, coat=0.5)
    box("tank_hatch_hole", (0.48, 0.44, 0.02), (0, -0.25, 0.0), water_m, frame, bev=0)
    water = cyl("tank_water_surface", tr - 0.05, 0.01, water_m, (0, 0, base + 0.18 + th - 0.25), tank, seg=48)
    # 사다리 (탱크 정면)
    for sx in (-0.22, 0.22):
        cyl("tank_ladder_rail", 0.016, roof_z + 0.3, rust, (sx, -tr - 0.18, (roof_z + 0.3) / 2), tank, seg=8)
    for k in range(int((roof_z + 0.2) / 0.3)):
        cyl("tank_ladder_rung", 0.011, 0.44, rust, (0, -tr - 0.18, 0.25 + k * 0.3), tank, rot=(0, R(90), 0), seg=8)
    for z in (base + 0.6, roof_z - 0.2):
        for sx in (-0.22, 0.22):
            cyl("ladder_bracket", 0.01, 0.2, rust, (sx, -tr - 0.08, z), tank, rot=(R(90), 0, 0), seg=6)
    # 오버플로 파이프 + 물받이
    cyl("tank_pipe", 0.05, base + 0.2, rust, (0.4, 0.4, (base + 0.2) / 2), tank, seg=16)

    # 굴뚝 (벽돌, 테라코타 연도 캡)
    cx, cy = 2.9, 5.6
    ch = box("chimney", (0.75, 0.75, 1.6), (cx, cy, 0.8), brick, root, bev=0.012)
    objs.append(ch)
    objs.append(box("chimney_cap", (0.86, 0.86, 0.08), (cx, cy, 1.64), coping, root, bev=0.012))
    clay, _ = pbr("terracotta", (0.45, 0.17, 0.08), (0.6, 0.27, 0.13), rough=0.75, scale=10, bump=0.2)
    for dx in (-0.16, 0.16):
        cyl("chimney_flue", 0.1, 0.32, clay, (cx + dx, cy, 1.84), root, seg=20, bev=0.004)
    # 환기구 버섯캡 + 지붕 해치(계단실 대신)
    cyl("vent_pipe", 0.06, 0.5, flash, (0.6, 6.6, 0.25), root, seg=16)
    cyl("vent_cap", 0.14, 0.12, flash, (0.6, 6.6, 0.55), root, seg=16, r2=0.02)
    objs.append(box("roof_hatch_curb", (0.9, 0.9, 0.4), (4.2, 1.6, 0.2), flash, root, bev=0.01))
    objs.append(box("roof_hatch_lid", (0.96, 0.96, 0.06), (4.2, 1.6, 0.43), rust, root, bev=0.008))

    # 비상계단 꼭대기: 파라펫을 넘는 거위목 사다리 (오른쪽)
    fx, fy = 6.15, 1.0
    for dy in (-0.25, 0.25):
        path = [Vector((fx + 0.6, fy + dy, -1.5)), Vector((fx + 0.6, fy + dy, H + 0.5)),
                Vector((fx + 0.35, fy + dy, H + 0.95)), Vector((fx - 0.1, fy + dy, H + 0.95)),
                Vector((fx - 0.4, fy + dy, H + 0.6)), Vector((fx - 0.45, fy + dy, 0.0))]
        cu = bpy.data.curves.new("gooseneck", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.02, 2
        sp = cu.splines.new("NURBS")
        sp.points.add(len(path) - 1)
        for p, c in zip(sp.points, path):
            p.co = (*c, 1)
        sp.order_u, sp.use_endpoint_u = 3, True
        gn = A.link(bpy.data.objects.new("gooseneck", cu))
        gn.parent = root
        cu.materials.append(rust)
    for k in range(9):
        cyl("gooseneck_rung", 0.012, 0.5, rust, (fx + 0.6, fy, -1.3 + k * 0.3), root, rot=(R(90), 0, 0), seg=8)

    # 전구줄: 물탱크 다리 → 굴뚝 → 장대 → 파라펫 (따뜻한 2700K 전구)
    wire = A.principled("light_wire", (0.01, 0.01, 0.01), rough=0.4)
    bulb_m = emissive("bulb", (1.0, 0.62, 0.28), 30.0 if mode == "dusk" else 45.0)
    glass = A.principled("bulb_socket", (0.02, 0.02, 0.02), rough=0.3)
    pole_m, _ = pbr("pole_wood", (0.25, 0.17, 0.1), (0.35, 0.25, 0.16), rough=0.7, scale=6, bump=0.2)
    for name, px, py in (("light_pole_a", 4.6, 3.0), ("light_pole_b", -5.4, 1.4), ("light_pole_c", 1.0, -0.6)):
        objs.append(cyl(name, 0.04, 2.6, pole_m, (px, py, 1.3), root, seg=12))
    runs = [((tx + 0.95, ty - 0.95, 2.15), (cx - 0.38, cy - 0.38, 1.55), 0.35),
            ((cx - 0.38, cy - 0.38, 1.55), (4.6, 3.0, 2.55), 0.25),
            ((4.6, 3.0, 2.55), (1.0, -0.6, 2.55), 0.45),
            ((1.0, -0.6, 2.55), (-5.4, 1.4, 2.55), 0.5),
            ((-5.4, 1.4, 2.55), (tx - 0.95, ty - 0.95, 2.15), 0.35)]
    bulbs = []
    lights = []
    for i, (a, b, sag) in enumerate(runs):
        ob, pts = catenary(f"string_light_{i}", a, b, sag, wire, radius=0.003, n=40)
        ob.parent = root
        n = max(4, int((Vector(b) - Vector(a)).length / 0.45))
        for k in range(1, n):
            t = k / n
            p = Vector(a).lerp(Vector(b), t)
            p.z -= sag * 4 * t * (1 - t)
            cyl("bulb_socket", 0.009, 0.03, glass, (p.x, p.y, p.z - 0.02), root, seg=8)
            bulbs.append(A.sphere("bulb", 0.022, bulb_m, (p.x, p.y, p.z - 0.055), root, scale=(1, 1, 1.25), seg=12))
        # 전구줄이 바닥에 떨어뜨리는 따뜻한 빛 (실제 광원 몇 개)
        mid = Vector(a).lerp(Vector(b), 0.5)
        mid.z -= sag
        ld = bpy.data.lights.new(f"string_glow_{i}", "POINT")
        ld.energy, ld.color, ld.shadow_soft_size = (60 if mode == "dusk" else 90), (1.0, 0.68, 0.38), 0.4
        lo = A.link(bpy.data.objects.new(f"string_glow_{i}", ld))
        lo.location = mid - Vector((0, 0, 0.1))
        lights.append(lo)

    # 소품: 나무 상자(상차림), 낡은 접이식 의자, 물웅덩이
    crate_m, _ = pbr("crate_wood", (0.32, 0.22, 0.13), (0.45, 0.33, 0.2), rough=0.7, rough2=0.85, scale=4,
                     bump=0.3, fine=0.3, fine_scale=60)
    crate = A.empty("crate", (1.05, 2.55, 0), root, rot=(0, 0, R(-8)))
    for sx in (-0.3, 0.3):
        for sy in (-0.28, 0.28):
            box("crate_post", (0.05, 0.05, 0.42), (sx, sy, 0.21), crate_m, crate, bev=0.004)
    for k in range(3):
        z = 0.06 + k * 0.14
        for sy in (-0.305, 0.305):
            box("crate_slat", (0.66, 0.018, 0.1), (0, sy, z), crate_m, crate, bev=0.003)
        for sx in (-0.325, 0.325):
            box("crate_slat", (0.018, 0.6, 0.1), (sx, 0, z), crate_m, crate, bev=0.003)
    box("crate_bottom", (0.62, 0.58, 0.02), (0, 0, 0.012), crate_m, crate, bev=0.003)
    box("crate_top", (0.68, 0.64, 0.03), (0, 0, 0.435), crate_m, crate, bev=0.006)
    chair_m, _ = pbr("chair_alu", (0.55, 0.56, 0.57), rough=0.3, rough2=0.5, scale=10, bump=0.1, metal=1.0)
    web_m, _ = pbr("chair_web", (0.12, 0.3, 0.18), (0.6, 0.55, 0.3), rough=0.7, scale=3, bump=0.2)
    chair = A.empty("lawn_chair", (-4.2, 2.6, 0), root, rot=(0, 0, R(25)))
    for sx in (-0.26, 0.26):
        cyl("chair_frame", 0.012, 0.6, chair_m, (sx, 0, 0.3), chair, rot=(R(20), 0, 0), seg=8)
        cyl("chair_frame", 0.012, 0.8, chair_m, (sx, 0.18, 0.52), chair, rot=(R(-15), 0, 0), seg=8)
    box("chair_seat", (0.5, 0.45, 0.01), (0, -0.05, 0.38), web_m, chair, bev=0.002)
    box("chair_back", (0.5, 0.012, 0.5), (0, 0.22, 0.7), web_m, chair, rot=(R(-15), 0, 0), bev=0.002)
    puddle_m, _ = pbr("puddle", (0.02, 0.02, 0.02), rough=0.02, rough2=0.08, scale=3, bump=0.02, coat=1.0)
    for i, (px, py, s) in enumerate(((-1.4, 2.4, 0.9), (0.8, 4.4, 0.6), (-3.6, 0.5, 0.5))):
        pd = A.sphere("puddle", 1.0, puddle_m, (px, py, 0.001), root, scale=(s, s * 0.6, 0.002), seg=24,
                      rot=(0, 0, rnd.uniform(0, 3)))
        pd.data.polygons.foreach_set("use_smooth", [True] * len(pd.data.polygons))

    _skyline(mode)

    # 조명: 낮은 해(역광 림), 따뜻한 키, 차가운 하늘 필
    sun = bpy.data.lights.new("dusk_sun", "SUN")
    sun.energy = 2.2 if mode == "dusk" else 0.15
    sun.color = (1.0, 0.55, 0.3) if mode == "dusk" else (0.55, 0.65, 1.0)
    sun.angle = R(2.0)
    so = A.link(bpy.data.objects.new("dusk_sun", sun))
    so.rotation_euler = (R(84), 0, R(200))
    lights.append(so)
    for name, p, e, c, size in (("key", (-2.5, -3.5, 4.0), 650, (1.0, 0.78, 0.58), 2.5),
                                ("fill", (3.5, -3.0, 2.5), 220, (0.6, 0.7, 1.0), 3.0),
                                ("rim", (0.5, 6.5, 3.0), 300, (1.0, 0.6, 0.4), 2.0)):
        ld = bpy.data.lights.new("ep3_" + name, "AREA")
        ld.energy, ld.color, ld.size = (e if mode == "dusk" else e * 0.6), c, size
        lo = A.link(bpy.data.objects.new("ep3_" + name, ld))
        lo.location = p
        lo.rotation_euler = (Vector((0, 0.6, 0.6)) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
        lights.append(lo)

    an = {
        "honey_mark": (-0.5, 1.35, 0.0),
        "adele_mark": (0.05, 1.95, 0.0),
        "gerald_spot": (0.42, 1.65, 0.0),
        "larry_mark": (1.4, 0.8, 0.0),
        "tank_hatch": tuple(tank.location + Vector((0, -0.95, roof_z + 0.3))),
        "tank_drop": (tx + 0.4, ty - 2.0, 0.0),
        "fire_escape_top": (fx - 0.45, fy, 0.0),
        "chimney": (cx, cy - 0.6, 0.0),
        "crate_top": (1.05, 2.55, 0.45),
    }
    cams = {
        "wide": ((0.3, -4.2, 1.5), (-0.6, 3.5, 1.9), 22),
        "two_shot": ((0.0, -0.9, 0.55), (-0.25, 1.8, 0.4), 32),
        "huddle": ((0.9, 0.2, 0.42), (0.3, 1.85, 0.28), 40),
        "tank": ((-1.0, -2.0, 1.2), (tx, ty - 1.2, 3.2), 26),
        "larry_entry": ((2.0, -1.5, 0.9), (fx - 0.3, fy + 0.2, 0.9), 30),
        "gerald_insert": ((an["gerald_spot"][0] + 0.3, an["gerald_spot"][1] - 0.62, 0.36),
                          (an["gerald_spot"][0], an["gerald_spot"][1], 0.08), 45),
        "table_insert": ((an["crate_top"][0] + 0.05, an["crate_top"][1] - 0.55, 0.95),
                         (an["crate_top"][0], an["crate_top"][1] + 0.02, 0.46), 40),
    }
    return {"root": root, "objects": objs, "lights": lights, "anchors": an, "cams": cams, "tank_lid": hinge,
            "tank_water": water, "bulbs": bulbs, "tank": tank}


# ----------------------------------------------------------------------------------------------
# 추수감사절 상차림
# ----------------------------------------------------------------------------------------------
def _crimp_ring(name, R_, r, mat, z, parent, crimps=26, seg=120, ring=10):
    verts, faces = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        wob = 1.0 + 0.28 * max(0.0, math.cos(a * crimps)) ** 2
        for j in range(ring):
            b = 2 * math.pi * j / ring
            rr = r * wob
            x = (R_ + rr * math.cos(b) * 0.9) * math.cos(a)
            y = (R_ + rr * math.cos(b) * 0.9) * math.sin(a)
            verts.append((x, y, z + rr * math.sin(b) * 0.75))
    for i in range(seg):
        for j in range(ring):
            faces.append((i * ring + j, ((i + 1) % seg) * ring + j, ((i + 1) % seg) * ring + (j + 1) % ring,
                          i * ring + (j + 1) % ring))
    return A._mesh_from(name, verts, faces, mat, parent)


def build_table_dressing(loc=(0, 0, 0), turn=0.0, lines=None, pie_slice_missing=True, parent=None,
                         napkin_offset=(0.0, -0.17), with_plates=True):
    """상 위 소품 묶음 (지름 ~0.6m 영역). root = 상판 위 중심.
    lines: 냅킨 '감사한 것' 목록. 기본 ["1. 꿀", "2. 꿀", "3. ___"].
           '~' 로 시작하면 취소선, '+' 로 시작하면 앞 줄 옆에 작게 덧붙임 (예: "+(희망 사항)").
           결말용: ["1. 꿀", "2. 꿀", "~3. 조용함 (희망 사항)", "3. 시끄러운 거"]
    반환 dict: root, pie, cranberry, napkin, text_lines [텍스트 오브젝트], anchors{pie, cranberry, napkin, list}
    """
    lines = lines if lines is not None else ["1. 꿀", "2. 꿀", "3. ___"]
    root = A.empty("table_dressing", loc, parent, rot=(0, 0, turn))
    china, _ = pbr("china", (0.92, 0.91, 0.88), rough=0.12, rough2=0.18, scale=20, bump=0.02, coat=0.6)
    rim_m = A.principled("china_rim", (0.55, 0.38, 0.12), rough=0.25, coat=0.5)
    tin, _ = pbr("pie_tin", (0.7, 0.7, 0.72), rough=0.25, rough2=0.45, scale=30, bump=0.15, metal=1.0)
    crust, _ = pbr("pie_crust", (0.62, 0.40, 0.17), (0.80, 0.58, 0.30), rough=0.65, rough2=0.8, scale=35,
                   bump=0.5, bump_dist=0.0015, fine=0.6, fine_scale=200, sss=0.1)
    filling, _ = pbr("pumpkin_filling", (0.52, 0.22, 0.05), (0.62, 0.30, 0.08), rough=0.3, rough2=0.45, scale=14,
                     bump=0.12, bump_dist=0.001, sss=0.25, sss_radius=(1.0, 0.4, 0.15))
    cream, _ = pbr("whipped_cream", (0.95, 0.93, 0.88), rough=0.45, scale=50, bump=0.2, sss=0.6,
                   sss_radius=(1, 1, 1))
    cran, _ = pbr("cranberry_jelly", (0.16, 0.004, 0.012), (0.26, 0.01, 0.025), rough=0.08, rough2=0.15, scale=20,
                  bump=0.05, sss=0.8, sss_radius=(1.0, 0.1, 0.1), coat=0.6)

    # 접시들
    def plate(name, r, p):
        return lathe(name, [(0, 0.0), (r * 0.6, 0.0), (r * 0.62, 0.006), (r * 0.7, 0.008), (r * 0.98, 0.02),
                            (r, 0.022), (r * 0.97, 0.024), (r * 0.69, 0.011), (0, 0.011)], china, p, root, seg=56)
    if with_plates:
        for i, p in enumerate(((0.2, 0.12, 0), (-0.22, 0.14, 0))):
            pl = plate(f"plate_{i}", 0.13, p)
            A.torus("plate_gold_rim", 0.123, 0.0012, rim_m, (p[0], p[1], 0.0235), root)

    # 호박 파이 (지름 23cm): 알루미늄 틀 + 주름 테두리 + 매끈한 필링 + 생크림
    pie = A.empty("pumpkin_pie", (-0.02, 0.2, 0.012 if with_plates else 0), root)
    lathe("pie_tin", [(0, 0), (0.1, 0), (0.118, 0.035), (0.124, 0.037), (0.124, 0.039), (0.117, 0.037),
                      (0.098, 0.002), (0, 0.002)], tin, parent=pie, seg=64)
    lathe("pie_crust_shell", [(0, 0.003), (0.098, 0.003), (0.114, 0.036), (0.108, 0.036), (0.094, 0.008),
                              (0, 0.008)], crust, parent=pie, seg=64)
    fill = lathe("pie_filling", [(0, 0.031), (0.07, 0.0315), (0.1, 0.033), (0.106, 0.031), (0.106, 0.01),
                                 (0, 0.01)], filling, parent=pie, seg=64)
    _crimp_ring("pie_crimp", 0.112, 0.011, crust, 0.039, pie)
    if pie_slice_missing:
        def make_wedge(par):
            me = bpy.data.meshes.new("pie_wedge")
            vs = [(-0.003, 0, -0.01), (0.2, -0.085, -0.01), (0.2, 0.085, -0.01),
                  (-0.003, 0, 0.1), (0.2, -0.085, 0.1), (0.2, 0.085, 0.1)]
            me.from_pydata(vs, [], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(filling)
            w = A.link(bpy.data.objects.new("pie_slice_cut", me))
            w.parent, w.rotation_euler = par, (0, 0, R(-35))
            w.hide_render, w.display_type = True, "WIRE"
            return w
        wedge = make_wedge(pie)
        for ob in [c for c in pie.children if c.type == "MESH" and c != wedge]:
            md = _boolean(ob, wedge, "slice")
        # 잘린 조각: 접시 위에 눕힌다
        sl = A.empty("pie_slice", (0.2, 0.11, 0.024), root, rot=(0, 0, R(160)))
        sl_in = A.empty("pie_slice_in", (-0.04, 0, -0.002), sl)
        w2 = make_wedge(sl_in)
        for ob in [c for c in pie.children if c.type == "MESH" and c != wedge]:
            cp = ob.copy()
            cp.data = ob.data
            A.link(cp)
            cp.parent = sl_in
            cp.location = (0, 0, 0)
            cp.modifiers.clear()
            md = _boolean(cp, w2, "keep", op="INTERSECT")
    dollop = A.meta("whipped_cream", [("BALL", (0, 0, 0.0), 0.022, None, None, 2.0),
                                      ("BALL", (0.004, 0.003, 0.014), 0.015, None, None, 2.0),
                                      ("BALL", (0.0, 0.0, 0.024), 0.008, None, None, 2.0)], res=0.002,
                    parent=pie, loc=(-0.02, 0.01, 0.04))
    dollop.data.materials.append(cream)
    tw = dollop.modifiers.new("swirl", "SIMPLE_DEFORM")
    tw.deform_method, tw.angle = "TWIST", R(220)

    # 크랜베리: 캔 모양 그대로 나온 젤리 (캔 테두리 홈) + 썬 조각 두 장, 작은 접시
    cr = A.empty("cranberry", (-0.24, -0.05, 0), root, rot=(0, 0, R(15)))
    lathe("cran_dish", [(0, 0), (0.07, 0), (0.09, 0.01), (0.1, 0.018), (0.098, 0.02), (0.088, 0.013),
                        (0.07, 0.006), (0, 0.006)], china, parent=cr, seg=48)
    prof = [(0, -0.05)]
    for k in range(13):
        z = -0.05 + k * 0.1 / 12
        prof.append((0.037 - (0.0018 if k % 4 == 2 else 0.0), z))
    prof.append((0, 0.05))
    log = lathe("cran_log", prof, cran, (0.012, 0, 0.043), cr, seg=40)
    log.rotation_euler = (0, R(90), 0)
    for k, x in enumerate((-0.05, -0.064)):
        s = cyl(f"cran_slice_{k}", 0.036, 0.011, cran, (x, 0.004 * k, 0.03 - k * 0.012), cr, seg=40,
                rot=(0, R(70 + 8 * k), 0), bev=0.002)

    # '감사한 것' 냅킨: 구겨진 종이 냅킨 + 노란 크레용 글씨
    nap = A.empty("thankful_napkin", (napkin_offset[0], napkin_offset[1], 0.0005), root, rot=(0, 0, R(-6)))
    paper, pd = pbr("napkin_paper", (0.90, 0.89, 0.85), (0.96, 0.95, 0.92), rough=0.85, rough2=0.95, scale=60,
                    bump=0.35, bump_dist=0.0006, fine=0.4, fine_scale=500, sss=0.15, sss_radius=(1, 1, 1))
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=40, y_segments=40, size=0.1)
    rr = random.Random(7)
    ph = [rr.uniform(0, 6) for _ in range(4)]
    for vv in bm.verts:
        x, y = vv.co.x, vv.co.y
        fold = 0.004 * max(0.0, 1 - abs(x) / 0.006)   # 세로 접힌 자국 (살짝 솟음)
        fold += 0.003 * max(0.0, 1 - abs(y) / 0.006)
        crum = 0.0015 * math.sin(x * 70 + ph[0]) * math.cos(y * 55 + ph[1]) + \
            0.0008 * math.sin(x * 160 + ph[2] + y * 90)
        edge = 0.006 * (max(abs(x), abs(y)) / 0.1) ** 4
        vv.co.z = fold + crum + edge
    me = bpy.data.meshes.new("napkin")
    bm.to_mesh(me)
    bm.free()
    nob = A.link(bpy.data.objects.new("napkin", me))
    nob.parent = nap
    me.materials.append(paper)
    for p in me.polygons:
        p.use_smooth = True
    sol = nob.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.0006
    # 크레용: 왁스 질감 (거친 노이즈로 종이결 비침)
    cm = bpy.data.materials.new("crayon_yellow")
    cm.use_nodes = True
    nt = cm.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.85, 0.45, 0.0, 1)
    bsdf.inputs["Roughness"].default_value = 0.55
    bsdf.inputs["Coat Weight"].default_value = 0.15
    tcn = _n(nt, "ShaderNodeTexCoord", (-900, 0))
    vo = _n(nt, "ShaderNodeTexNoise", (-700, 0), Scale=700.0, Detail=2.0)
    nt.links.new(tcn.outputs["Object"], vo.inputs["Vector"])
    alpha = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", vo.outputs["Fac"], 0.22), 6.0, clamp=True)
    nt.links.new(alpha, bsdf.inputs["Alpha"])
    texts = []
    y = 0.05
    prev = None
    for i, ln in enumerate(lines):
        strike = ln.startswith("~")
        add = ln.startswith("+")
        body = ln.lstrip("~+")
        if add and prev is not None:
            # 앞 줄 옆에 작게
            t = text_obj(f"thankful_line_{i}", body, 0.012, (0, 0, 0), cm, parent=nap)
            t.location = (prev.location.x + 0.075, prev.location.y - 0.003, 0.0055)
            t.rotation_euler = (0, 0, R(4))
        else:
            t = text_obj(f"thankful_line_{i}", body, 0.021, (-0.075, y, 0.0055), cm, parent=nap)
            t.rotation_euler = (0, 0, R(rr.uniform(-3, 3)))
            y -= 0.034
        t.data.space_character = 1.05
        if strike:
            sw = box(f"thankful_strike_{i}", (0.1, 0.0022, 0.0004), (t.location.x + 0.05, t.location.y, 0.0058),
                     cm, nap, rot=(0, 0, R(-2)), bev=0)
        texts.append(t)
        if not add:
            prev = t
    an = {"pie": (-0.02, 0.2, 0.05), "cranberry": (-0.24, -0.05, 0.05),
          "napkin": (napkin_offset[0], napkin_offset[1], 0.001),
          "list": (napkin_offset[0], napkin_offset[1] + 0.01, 0.002)}
    return {"root": root, "pie": pie, "cranberry": cr, "napkin": nap, "text_lines": texts, "anchors": an}


# ----------------------------------------------------------------------------------------------
# 카메라 / 렌더
# ----------------------------------------------------------------------------------------------
def make_camera(sd, key, name=None, dof=False, fstop=4.0, set_active=True):
    loc, target, lens = sd["cams"][key]
    cd = bpy.data.cameras.new(name or f"cam_{key}")
    cd.lens, cd.sensor_fit, cd.sensor_height = lens, "VERTICAL", 36.0
    cd.clip_start, cd.clip_end = 0.02, 6000
    cam = A.link(bpy.data.objects.new(name or f"cam_{key}", cd))
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if dof:
        cd.dof.use_dof, cd.dof.aperture_fstop, cd.dof.focus_distance = True, fstop, d.length
    if set_active:
        bpy.context.scene.camera = cam
    return cam


def render_defaults(samples=24, pct=30):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = True
    s.cycles.max_bounces = 6
    s.cycles.diffuse_bounces = 3
    s.cycles.glossy_bounces = 2
    s.cycles.transmission_bounces = 4
    s.cycles.transparent_max_bounces = 8
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.cycles.sample_clamp_indirect = 8.0
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, pct
    s.render.threads_mode, s.render.threads = "FIXED", 4
    s.render.use_persistent_data = False
    s.view_settings.view_transform = "AgX"
    s.view_settings.exposure = -0.4
    try:
        s.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass


# ----------------------------------------------------------------------------------------------
# 테스트
# ----------------------------------------------------------------------------------------------
if __name__ == "__main__":
    import time
    args = dict(a.split("=", 1) for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []))
    pct, samples = int(args.get("pct", 30)), int(args.get("samples", 20))
    fur = float(args.get("fur", 0.25))
    mode = args.get("mode", "dusk")
    camkey = args.get("cam", "hero")
    out = args.get("out", "/home/user/dejalal/build/assets/ep3.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sd = build_rooftop(mode)
    an = sd["anchors"]
    # 제럴드 두 개: 왼쪽 = 냉동(그물+성에), 오른쪽 상자 위 = 한 입 뜯긴 두부 + 상차림
    g1 = build_gerald(an["gerald_spot"], turn=R(-20), net=True, frost=1.0, label=True)
    td = build_table_dressing(an["crate_top"], turn=R(-8),
                              lines=["1. 꿀", "2. 꿀", "~3. 조용함", "+(희망 사항)", "3. 시끄러운 거"])
    g2 = build_gerald((an["crate_top"][0] + 0.02, an["crate_top"][1] + 0.08, an["crate_top"][2] + 0.0),
                      turn=R(-60), net=False, frost=0.0, paint=True, cut="bite", label=False)
    g2["root"].scale = (0.0, 0.0, 0.0) if args.get("g2", "1") == "0" else (1, 1, 1)
    make_pebbles(3, (an["crate_top"][0] + 0.24, an["crate_top"][1] + 0.05, an["crate_top"][2]), spread=0.03)
    honey = A.build_honey((an["honey_mark"][0], an["honey_mark"][1], 0), turn=R(-30), fur=fur > 0,
                          fur_density=fur)
    adele = A.build_adele((an["adele_mark"][0], an["adele_mark"][1], 0), turn=R(10))
    A.set_expression(adele, "wide", 0.6)
    sd["cams"]["hero"] = ((0.45, -0.95, 0.62), (0.15, 2.5, 0.95), 24)
    print(f"build {time.time() - t0:.1f}s")
    render_defaults(samples, pct)
    make_camera(sd, camkey, dof=camkey not in ("wide", "hero"), fstop=4.0)
    bpy.context.scene.render.filepath = out
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"render {time.time() - t1:.1f}s -> {out}")
