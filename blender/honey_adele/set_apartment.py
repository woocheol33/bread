"""허니 & 아델 — 메인 세트: 브루클린 워크업 아파트 거실 (3벽 멀티캠 스테이지).

좌표계 (미터, 바닥 윗면 z=0, 카메라는 -Y 쪽 열린 4번째 벽에 있다)
  뒷벽(붉은 벽돌) 실내면 y=+2.5 / 왼벽(현관문) x=-2.6 / 오른벽(주방) x=+2.6 / 천장 z=2.95
  왼쪽 창(에어컨) 중심 x=-1.0, 오른쪽 창(비상계단) 중심 x=+1.15

사용법
    import set_apartment as S
    sd = S.build_apartment('day')          # dict: objects / anchors / cams / rig / mats
    cam = S.make_camera(sd, 'wide')        # scene.camera 로 지정까지
    S.light_set('night')                   # 조명 전환 (build 후 언제든)
    pieces = S.make_floor_hole(sd, sd['anchors']['floor_hole_spot'])   # 튀어 오를 마루 조각
    S.open_door(sd, 0.8); S.open_fridge(sd, 1.0); S.open_window(sd, 1.0)
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animals as A  # noqa: E402

R = math.radians

# ---------------------------------------------------------------- 치수
ROOM_X = 2.6          # 좌우 벽 실내면 |x|
BACK_Y = 2.5          # 뒷벽 실내면
WALL_T = 0.3          # 벽돌 벽 두께 (외벽면 y=2.8)
FRONT_Y = -2.6        # 세트 앞쪽 끝 (열린 4번째 벽)
CEIL_Z = 2.95
FLOOR_T = 0.022
PLANK_W = 0.09        # 마루 널 폭 (텍스처 행 높이와 동일 → 구멍 조각이 널 줄에 맞는다)
PLANK_L = 1.22
WIN_R = dict(cx=1.15, w=0.92, z0=0.72, z1=2.32)   # 비상계단 창
WIN_L = dict(cx=-1.0, w=0.92, z0=0.80, z1=2.36)   # 에어컨 창
FE_Z = 0.12           # 비상계단 발판 높이

_STATE = {}           # light_set 이 쓰는 전역 상태 (마지막 build 결과)


# ================================================================ 기본 헬퍼
def _obj(name, me, mats=(), loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    ob = A.link(bpy.data.objects.new(name, me))
    for m in mats:
        ob.data.materials.append(m)
    ob.location = loc
    ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    return ob


def _bm_to_obj(name, bm, mats=(), loc=(0, 0, 0), parent=None, rot=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return _obj(name, me, mats, loc, parent, rot)


def bevel(ob, w=0.006, seg=2, angle=40):
    md = ob.modifiers.new("bevel", "BEVEL")
    md.width = w
    md.segments = seg
    md.limit_method = "ANGLE"
    md.angle_limit = R(angle)
    md.harden_normals = True
    for p in ob.data.polygons:
        p.use_smooth = True
    return md


def box(name, size, loc, mat, bev=0.0, seg=2, parent=None, rot=(0, 0, 0), cuts=0, sag=0.0, mats=None):
    """size = (x,y,z) 실제 치수, loc = 중심. cuts>0 이면 세분해서 sag(윗면 가운데 처짐) 가능."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if cuts:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    if sag:
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        for v in bm.verts:
            fx = 1 - (v.co.x / hx) ** 2
            fy = 1 - (v.co.y / hy) ** 2
            t = (v.co.z + hz) / (2 * hz)          # 위로 갈수록 많이 처짐
            v.co.z -= sag * max(fx, 0) * max(fy, 0) * t
    ob = _bm_to_obj(name, bm, mats if mats else ([mat] if mat else []), loc, parent, rot)
    if bev:
        bevel(ob, bev, seg)
    return ob


def cyl(name, r, h, loc, mat, seg=24, rot=(0, 0, 0), parent=None, r2=None, bev=0.0, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    ob = _bm_to_obj(name, bm, [mat] if mat else [], loc, parent, rot, smooth=smooth)
    if bev:
        bevel(ob, bev, 2, angle=60)
    return ob


def tube(name, pts, r, mat, seg=10, parent=None):
    """폴리라인을 따라가는 파이프(커브 베벨)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = max(1, seg // 4)
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    ob = A.link(bpy.data.objects.new(name, cu))
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def text(name, body, size, loc, mat, rot=(R(90), 0, 0), font="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
         align="CENTER", extrude=0.0008, parent=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    try:
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception:
        pass
    ob = A.link(bpy.data.objects.new(name, cu))
    ob.data.materials.append(mat)
    ob.location = loc
    ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    return ob


def world_uv(ob, scale=1.0):
    """현재 월드 위치 기준 (x,y) 를 UV 로 굽는다 → 물체가 날아가도 텍스처가 붙어 있다."""
    bpy.context.view_layer.update()
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    mw = ob.matrix_world
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = mw @ me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (co.x * scale, co.y * scale)


# ================================================================ 노드 헬퍼
def _N(nt, typ, inp=None, **attrs):
    n = nt.nodes.new(typ)
    for k, v in attrs.items():
        setattr(n, k, v)
    for k, v in (inp or {}).items():
        n.inputs[k].default_value = v
    return n


def _L(nt, a, b):
    nt.links.new(a, b)


def _mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]


def _ramp(nt, src, stops):
    r = _N(nt, "ShaderNodeValToRGB")
    el = r.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1) if len(stops[0][1]) == 3 else stops[0][1]
    el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1) if len(stops[-1][1]) == 3 else stops[-1][1]
    for pos, c in stops[1:-1]:
        e = el.new(pos)
        e.color = (*c, 1)
    _L(nt, src, r.inputs[0])
    return r


def _mix(nt, fac, a, b, mode="MIX"):
    m = _N(nt, "ShaderNodeMix", data_type="RGBA", blend_type=mode)
    for i, v in ((6, a), (7, b)):
        if isinstance(v, tuple):
            m.inputs[i].default_value = (*v, 1) if len(v) == 3 else v
        else:
            _L(nt, v, m.inputs[i])
    if isinstance(fac, float):
        m.inputs[0].default_value = fac
    else:
        _L(nt, fac, m.inputs[0])
    return m.outputs[2]


def _math(nt, op, a, b=None, clamp=False):
    m = _N(nt, "ShaderNodeMath", operation=op, use_clamp=clamp)
    for i, v in ((0, a), (1, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            _L(nt, v, m.inputs[i])
    return m.outputs[0]


def _coords(nt, kind="Object", swizzle=None, scale=None):
    """swizzle: 'xz' → 벽 평면, 'box' → (x+y, z) 박스 투영 근사."""
    tc = _N(nt, "ShaderNodeTexCoord")
    src = tc.outputs[kind]
    if swizzle:
        sep = _N(nt, "ShaderNodeSeparateXYZ")
        _L(nt, src, sep.inputs[0])
        com = _N(nt, "ShaderNodeCombineXYZ")
        if swizzle == "xz":
            _L(nt, sep.outputs["X"], com.inputs["X"])
            _L(nt, sep.outputs["Z"], com.inputs["Y"])
            _L(nt, sep.outputs["Y"], com.inputs["Z"])
        elif swizzle == "box":
            _L(nt, _math(nt, "ADD", sep.outputs["X"], sep.outputs["Y"]), com.inputs["X"])
            _L(nt, sep.outputs["Z"], com.inputs["Y"])
        elif swizzle == "yz":
            _L(nt, sep.outputs["Y"], com.inputs["X"])
            _L(nt, sep.outputs["Z"], com.inputs["Y"])
            _L(nt, sep.outputs["X"], com.inputs["Z"])
        src = com.outputs[0]
    if scale:
        mp = _N(nt, "ShaderNodeMapping")
        mp.inputs["Scale"].default_value = scale
        _L(nt, src, mp.inputs["Vector"])
        src = mp.outputs[0]
    return src


def _noise(nt, vec, scale, detail=4.0, rough=0.55, dist=0.0):
    n = _N(nt, "ShaderNodeTexNoise", inp={"Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": dist})
    if vec is not None:
        _L(nt, vec, n.inputs["Vector"])
    return n


def _bump(nt, height, strength, dist, b, normal=None):
    bp = _N(nt, "ShaderNodeBump", inp={"Strength": strength, "Distance": dist})
    _L(nt, height, bp.inputs["Height"])
    if normal is not None:
        _L(nt, normal, bp.inputs["Normal"])
    _L(nt, bp.outputs[0], b.inputs["Normal"])
    return bp


# ================================================================ 재질
def mat_brick(name="brick"):
    """붉은 벽돌 + 회색 몰타르. 벽돌마다 색 편차, 그을음 얼룩, 몰타르 들어감 범프."""
    m, nt, b = _mat(name)
    v = _coords(nt, "Object", "box")
    br = _N(nt, "ShaderNodeTexBrick", offset=0.5, offset_frequency=2, squash=1.0, squash_frequency=2,
            inp={"Color1": (0.30, 0.085, 0.05, 1), "Color2": (0.46, 0.17, 0.085, 1), "Mortar": (0.42, 0.39, 0.35, 1),
                 "Scale": 1.0, "Mortar Size": 0.010, "Mortar Smooth": 0.25, "Bias": 0.0,
                 "Brick Width": 0.205, "Row Height": 0.068})
    _L(nt, v, br.inputs["Vector"])
    # 벽돌 색 편차를 더 키운다 (두 번째 벽돌 패턴을 어둡게 곱해 '탄 벽돌' 섞기)
    br2 = _N(nt, "ShaderNodeTexBrick", offset=0.5, offset_frequency=2,
             inp={"Color1": (1, 1, 1, 1), "Color2": (0.55, 0.5, 0.5, 1), "Mortar": (1, 1, 1, 1), "Scale": 1.0,
                  "Mortar Size": 0.0, "Bias": 0.55, "Brick Width": 0.205, "Row Height": 0.068})
    _L(nt, v, br2.inputs["Vector"])
    col = _mix(nt, 1.0, br.outputs["Color"], br2.outputs["Color"], "MULTIPLY")
    # 표면 결
    fine = _noise(nt, v, 90.0, 6.0, 0.65)
    fcol = _ramp(nt, fine.outputs["Fac"], [(0.3, (0.72, 0.68, 0.66)), (0.7, (1.08, 1.04, 1.0))])
    col = _mix(nt, 1.0, col, fcol.outputs[0], "MULTIPLY")
    # 큰 그을음/얼룩 + 흰 회반죽 자국
    big = _noise(nt, v, 1.6, 5.0, 0.6)
    soot = _ramp(nt, big.outputs["Fac"], [(0.35, (0.62, 0.58, 0.56)), (0.62, (1.0, 1.0, 1.0))])
    col = _mix(nt, 1.0, col, soot.outputs[0], "MULTIPLY")
    wash = _noise(nt, v, 3.2, 8.0, 0.7)
    wmask = _ramp(nt, wash.outputs["Fac"], [(0.66, (0, 0, 0)), (0.74, (0.55, 0.55, 0.55))])
    col = _mix(nt, wmask.outputs[0], col, (0.62, 0.58, 0.52))
    _L(nt, col, b.inputs["Base Color"])
    rr = _ramp(nt, fine.outputs["Fac"], [(0.2, (0.78, 0.78, 0.78)), (0.8, (0.95, 0.95, 0.95))])
    _L(nt, rr.outputs[0], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    # 범프: 몰타르는 들어가고 벽돌 모서리는 둥글고, 표면은 거칠다
    inv = _math(nt, "SUBTRACT", 1.0, br.outputs["Fac"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", inv, 1.0), _math(nt, "MULTIPLY", fine.outputs["Fac"], 0.25))
    _bump(nt, h, 1.0, 0.006, b)
    return m


def mat_planks(name="planks"):
    """낡은 원목 마루. UV = 월드 (x,y) 미터. 널마다 색 편차, 길게 늘인 나뭇결, 닳은 니스, 틈새."""
    m, nt, b = _mat(name)
    uv = _N(nt, "ShaderNodeUVMap").outputs[0]
    br = _N(nt, "ShaderNodeTexBrick", offset=0.37, offset_frequency=1, squash=1.0, squash_frequency=1,
            inp={"Color1": (0.27, 0.135, 0.06, 1), "Color2": (0.47, 0.27, 0.13, 1), "Mortar": (0.03, 0.018, 0.01, 1),
                 "Scale": 1.0, "Mortar Size": 0.0022, "Mortar Smooth": 0.3, "Bias": 0.0,
                 "Brick Width": PLANK_L, "Row Height": PLANK_W})
    _L(nt, uv, br.inputs["Vector"])
    # 나뭇결: x 방향으로 길게 늘어진 노이즈 + 파동
    grain_v = _N(nt, "ShaderNodeMapping")
    grain_v.inputs["Scale"].default_value = (1.2, 40.0, 1.0)
    _L(nt, uv, grain_v.inputs["Vector"])
    gn = _noise(nt, grain_v.outputs[0], 3.0, 8.0, 0.62, dist=0.6)
    wave = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Y",
              inp={"Scale": 1.0, "Distortion": 9.0, "Detail": 4.0, "Detail Scale": 1.5})
    _L(nt, grain_v.outputs[0], wave.inputs["Vector"])
    g = _math(nt, "MULTIPLY", _math(nt, "ADD", gn.outputs["Fac"], wave.outputs["Fac"]), 0.5)
    gcol = _ramp(nt, g, [(0.25, (0.62, 0.55, 0.5)), (0.75, (1.12, 1.08, 1.02))])
    col = _mix(nt, 1.0, br.outputs["Color"], gcol.outputs[0], "MULTIPLY")
    # 닳음: 넓은 노이즈로 밝고 무광인 부분
    wear = _noise(nt, uv, 0.9, 4.0, 0.6)
    wm = _ramp(nt, wear.outputs["Fac"], [(0.45, (0, 0, 0)), (0.7, (1, 1, 1))])
    col = _mix(nt, _math(nt, "MULTIPLY", wm.outputs[0], 0.35), col, (0.55, 0.42, 0.3))
    dirt = _noise(nt, uv, 6.0, 6.0, 0.7)
    dm = _ramp(nt, dirt.outputs["Fac"], [(0.35, (0.75, 0.72, 0.7)), (0.65, (1, 1, 1))])
    col = _mix(nt, 1.0, col, dm.outputs[0], "MULTIPLY")
    _L(nt, col, b.inputs["Base Color"])
    rough = _ramp(nt, wm.outputs[0], [(0.0, (0.32, 0.32, 0.32)), (1.0, (0.62, 0.62, 0.62))])
    _L(nt, rough.outputs[0], b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.25
    b.inputs["Coat Roughness"].default_value = 0.18
    h = _math(nt, "ADD", _math(nt, "SUBTRACT", 1.0, br.outputs["Fac"]), _math(nt, "MULTIPLY", g, 0.08))
    _bump(nt, h, 0.6, 0.004, b)
    return m


def mat_plaster(name, color, rough=0.75):
    m, nt, b = _mat(name)
    v = _coords(nt, "Object")
    n1 = _noise(nt, v, 2.0, 5.0, 0.6)
    c = _ramp(nt, n1.outputs["Fac"], [(0.3, tuple(x * 0.86 for x in color)), (0.7, tuple(min(1, x * 1.06) for x in color))])
    _L(nt, c.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    n2 = _noise(nt, v, 40.0, 6.0, 0.7)
    _bump(nt, n2.outputs["Fac"], 0.12, 0.003, b)
    return m


def mat_paint(name, color, rough=0.45, chips=0.0, under=(0.35, 0.28, 0.2)):
    """페인트칠(나무/금속). chips>0 이면 모서리 근처 벗겨진 자국."""
    m, nt, b = _mat(name)
    v = _coords(nt, "Object")
    n1 = _noise(nt, v, 25.0, 5.0, 0.6)
    col = _ramp(nt, n1.outputs["Fac"], [(0.2, tuple(x * 0.9 for x in color)), (0.8, color)]).outputs[0]
    if chips:
        n2 = _noise(nt, v, 9.0, 8.0, 0.75)
        cm = _ramp(nt, n2.outputs["Fac"], [(1 - chips * 0.4 - 0.02, (0, 0, 0)), (1 - chips * 0.4, (1, 1, 1))])
        col = _mix(nt, cm.outputs[0], col, under)
    _L(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    n3 = _noise(nt, v, 120.0, 4.0, 0.5)
    _bump(nt, n3.outputs["Fac"], 0.05, 0.002, b)
    return m


def mat_wood(name, color, rough=0.4, scale=1.0, coat=0.3):
    m, nt, b = _mat(name)
    v = _coords(nt, "Object", scale=(2.0 * scale, 2.0 * scale, 30.0 * scale))
    gn = _noise(nt, v, 2.0, 6.0, 0.6, dist=1.2)
    wave = _N(nt, "ShaderNodeTexWave", wave_type="RINGS", inp={"Scale": 1.5, "Distortion": 6.0, "Detail": 3.0})
    _L(nt, v, wave.inputs["Vector"])
    g = _math(nt, "MULTIPLY", _math(nt, "ADD", gn.outputs["Fac"], wave.outputs["Fac"]), 0.5)
    c = _ramp(nt, g, [(0.25, tuple(x * 0.62 for x in color)), (0.75, tuple(min(1, x * 1.15) for x in color))])
    _L(nt, c.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.2
    _bump(nt, g, 0.08, 0.002, b)
    return m


def mat_metal(name, color, rough=0.25, rust=0.0):
    m, nt, b = _mat(name)
    b.inputs["Metallic"].default_value = 1.0
    v = _coords(nt, "Object")
    n1 = _noise(nt, v, 60.0, 5.0, 0.6)
    rr = _ramp(nt, n1.outputs["Fac"], [(0.3, (rough * 0.8,) * 3), (0.7, (min(1, rough * 1.4),) * 3)])
    _L(nt, rr.outputs[0], b.inputs["Roughness"])
    col = (*color, 1)
    b.inputs["Base Color"].default_value = col
    if rust:
        n2 = _noise(nt, v, 7.0, 8.0, 0.7)
        rm = _ramp(nt, n2.outputs["Fac"], [(1 - rust * 0.45 - 0.05, (0, 0, 0)), (1 - rust * 0.45, (1, 1, 1))])
        cc = _mix(nt, rm.outputs[0], color, (0.22, 0.07, 0.025))
        _L(nt, cc, b.inputs["Base Color"])
        met = _math(nt, "SUBTRACT", 1.0, rm.outputs[0])
        _L(nt, met, b.inputs["Metallic"])
    return m


def mat_iron(name="iron"):
    """검은 칠 주철 (비상계단): 칠 + 녹 얼룩 + 거친 표면."""
    m, nt, b = _mat(name)
    v = _coords(nt, "Object")
    n1 = _noise(nt, v, 5.0, 8.0, 0.7)
    rm = _ramp(nt, n1.outputs["Fac"], [(0.62, (0, 0, 0)), (0.72, (1, 1, 1))])
    col = _mix(nt, rm.outputs[0], (0.018, 0.018, 0.02), (0.16, 0.06, 0.025))
    _L(nt, col, b.inputs["Base Color"])
    rough = _ramp(nt, rm.outputs[0], [(0, (0.42, 0.42, 0.42)), (1, (0.85, 0.85, 0.85))])
    _L(nt, rough.outputs[0], b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = 0.3
    n2 = _noise(nt, v, 150.0, 4.0, 0.6)
    _bump(nt, n2.outputs["Fac"], 0.15, 0.002, b)
    return m


def mat_glass(name="glass", tint=(0.95, 0.97, 0.96), dirt=0.04):
    """창 유리: 그림자 광선은 통과(햇빛이 방 안에 들어오도록), 살짝 먼지."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _N(nt, "ShaderNodeOutputMaterial")
    g = _N(nt, "ShaderNodeBsdfPrincipled", inp={"Base Color": (*tint, 1), "Transmission Weight": 1.0,
                                                 "Roughness": 0.03, "IOR": 1.5})
    v = _coords(nt, "Object")
    n1 = _noise(nt, v, 6.0, 6.0, 0.7)
    rr = _ramp(nt, n1.outputs["Fac"], [(0.4, (0.02, 0.02, 0.02)), (0.8, (0.02 + dirt, 0.02 + dirt, 0.02 + dirt))])
    _L(nt, rr.outputs[0], g.inputs["Roughness"])
    tr = _N(nt, "ShaderNodeBsdfTransparent")
    lp = _N(nt, "ShaderNodeLightPath")
    mx = _N(nt, "ShaderNodeMixShader")
    _L(nt, lp.outputs["Is Shadow Ray"], mx.inputs[0])
    _L(nt, g.outputs[0], mx.inputs[1])
    _L(nt, tr.outputs[0], mx.inputs[2])
    _L(nt, mx.outputs[0], out.inputs[0])
    return m


def mat_fabric(name, color, sheen=0.7, scale=1.0, worn=0.25):
    """소파/안락의자 천: 직조 범프 + 시트 광택 + 닳은 얼룩."""
    m, nt, b = _mat(name)
    v = _coords(nt, "Object")
    n1 = _noise(nt, v, 3.0 * scale, 5.0, 0.6)
    c = _ramp(nt, n1.outputs["Fac"], [(0.3, tuple(x * (1 - worn) for x in color)), (0.7, color)])
    _L(nt, c.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.4
    b.inputs["Sheen Tint"].default_value = (*[min(1, x * 1.6 + 0.2) for x in color], 1)
    b.inputs["Specular IOR Level"].default_value = 0.25
    w1 = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", inp={"Scale": 380.0 * scale, "Distortion": 0.5})
    w2 = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", inp={"Scale": 380.0 * scale, "Distortion": 0.5})
    _L(nt, v, w1.inputs["Vector"])
    _L(nt, v, w2.inputs["Vector"])
    h = _math(nt, "MULTIPLY", w1.outputs["Fac"], w2.outputs["Fac"])
    _bump(nt, h, 0.25, 0.001, b)
    return m


def mat_emit(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _N(nt, "ShaderNodeOutputMaterial")
    e = _N(nt, "ShaderNodeEmission", inp={"Color": (*color, 1), "Strength": strength})
    _L(nt, e.outputs[0], out.inputs[0])
    return m


def mat_lampshade(name="lampshade"):
    """반투명 천 갓: 앞면 확산 + 뒤쪽 빛 투과. 밤에는 Emission 으로 켠다."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _N(nt, "ShaderNodeOutputMaterial")
    d = _N(nt, "ShaderNodeBsdfDiffuse", inp={"Color": (0.85, 0.76, 0.6, 1)})
    t = _N(nt, "ShaderNodeBsdfTranslucent", inp={"Color": (0.95, 0.75, 0.45, 1)})
    mx = _N(nt, "ShaderNodeMixShader", inp={0: 0.45})
    e = _N(nt, "ShaderNodeEmission", name="lamp_emit", inp={"Color": (1.0, 0.72, 0.4, 1), "Strength": 0.0})
    add = _N(nt, "ShaderNodeAddShader")
    _L(nt, d.outputs[0], mx.inputs[1])
    _L(nt, t.outputs[0], mx.inputs[2])
    _L(nt, mx.outputs[0], add.inputs[0])
    _L(nt, e.outputs[0], add.inputs[1])
    _L(nt, add.outputs[0], out.inputs[0])
    return m


def mat_leaf(name="leaf", color=(0.05, 0.16, 0.04), variegate=False):
    m, nt, b = _mat(name)
    v = _coords(nt, "Object")
    if variegate:   # 산세베리아 줄무늬
        w = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", inp={"Scale": 18.0, "Distortion": 6.0})
        _L(nt, v, w.inputs["Vector"])
        c = _ramp(nt, w.outputs["Fac"], [(0.3, color), (0.7, (0.1, 0.2, 0.07))])
    else:
        n = _noise(nt, v, 12.0, 4.0, 0.6)
        c = _ramp(nt, n.outputs["Fac"], [(0.3, color), (0.7, tuple(x * 1.5 for x in color))])
    _L(nt, c.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Subsurface Weight"].default_value = 0.15
    b.inputs["Subsurface Radius"].default_value = (0.4, 1.0, 0.3)
    b.inputs["Subsurface Scale"].default_value = 0.003
    b.inputs["Coat Weight"].default_value = 0.2
    return m


def mat_dirt(name="dirt"):
    m, nt, b = _mat(name)
    v = _coords(nt, "Object")
    n = _noise(nt, v, 18.0, 8.0, 0.7)
    c = _ramp(nt, n.outputs["Fac"], [(0.3, (0.025, 0.017, 0.01)), (0.7, (0.11, 0.075, 0.045))])
    _L(nt, c.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    _bump(nt, n.outputs["Fac"], 0.6, 0.01, b)
    return m


def mat_rug(name="rug"):
    """빛바랜 페르시안 러그: 테두리 띠 + 마름모 메달리온 + 털 결."""
    m, nt, b = _mat(name)
    tc = _N(nt, "ShaderNodeTexCoord")
    sep = _N(nt, "ShaderNodeSeparateXYZ")
    _L(nt, tc.outputs["Generated"], sep.inputs[0])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    du = _math(nt, "MINIMUM", u, _math(nt, "SUBTRACT", 1.0, u))
    dv = _math(nt, "MINIMUM", v, _math(nt, "SUBTRACT", 1.0, v))
    edge = _math(nt, "MINIMUM", _math(nt, "MULTIPLY", du, 1.45), dv)    # 가로세로 비 보정
    band = _ramp(nt, edge, [(0.0, (0.06, 0.08, 0.16)), (0.05, (0.06, 0.08, 0.16)), (0.055, (0.62, 0.5, 0.32)),
                            (0.075, (0.62, 0.5, 0.32)), (0.08, (0.3, 0.035, 0.03)), (0.14, (0.3, 0.035, 0.03)),
                            (0.145, (0.62, 0.5, 0.32)), (0.16, (0.34, 0.04, 0.03))])
    dia = _math(nt, "ADD", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", u, 0.5)),
                _math(nt, "MULTIPLY", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", v, 0.5)), 0.7))
    med = _ramp(nt, dia, [(0.0, (0.62, 0.5, 0.32)), (0.06, (0.62, 0.5, 0.32)), (0.07, (0.06, 0.08, 0.16)),
                          (0.15, (0.06, 0.08, 0.16)), (0.16, (0.4, 0.06, 0.03)), (0.2, (0.62, 0.5, 0.32)),
                          (0.21, (0.34, 0.04, 0.03))])
    inner = _math(nt, "GREATER_THAN", edge, 0.16)
    col = _mix(nt, inner, band.outputs[0], med.outputs[0])
    obj = _coords(nt, "Object")
    n = _noise(nt, obj, 5.0, 6.0, 0.6)
    fade = _ramp(nt, n.outputs["Fac"], [(0.3, (0.7, 0.68, 0.66)), (0.7, (1.05, 1.03, 1.0))])
    col = _mix(nt, 1.0, col, fade.outputs[0], "MULTIPLY")
    _L(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Sheen Weight"].default_value = 0.25
    b.inputs["Sheen Roughness"].default_value = 0.5
    b.inputs["Specular IOR Level"].default_value = 0.2
    fn = _noise(nt, obj, 400.0, 3.0, 0.6)
    _bump(nt, fn.outputs["Fac"], 0.4, 0.002, b)
    return m


def mat_facade(name, color, seed=0.0):
    """맞은편 건물 정면: 벽 + 창문 격자(창은 하늘을 반사, 밤엔 일부 켜짐)."""
    m, nt, b = _mat(name)
    v = _coords(nt, "Object", "xz")
    mp = _N(nt, "ShaderNodeMapping")
    mp.inputs["Location"].default_value = (seed, 0.6, 0)
    _L(nt, v, mp.inputs["Vector"])
    win = _N(nt, "ShaderNodeTexBrick", offset=0.0, offset_frequency=1, squash=1.0,
              inp={"Color1": (0, 0, 0, 1), "Color2": (1, 1, 1, 1), "Mortar": (0, 0, 0, 1), "Scale": 1.0,
                   "Mortar Size": 0.55, "Mortar Smooth": 0.0, "Bias": 0.0, "Brick Width": 1.7, "Row Height": 3.2})
    _L(nt, mp.outputs[0], win.inputs["Vector"])
    is_win = _math(nt, "SUBTRACT", 1.0, win.outputs["Fac"])
    n = _noise(nt, v, 1.2, 6.0, 0.6)
    wall = _ramp(nt, n.outputs["Fac"], [(0.3, tuple(x * 0.75 for x in color)), (0.7, color)])
    glass = (0.05, 0.06, 0.07)
    col = _mix(nt, is_win, wall.outputs[0], glass)
    _L(nt, col, b.inputs["Base Color"])
    rough = _math(nt, "SUBTRACT", 0.85, _math(nt, "MULTIPLY", is_win, 0.8))
    _L(nt, rough, b.inputs["Roughness"])
    # 밤 창문 불빛 (light_set 에서 'win_emit' Strength 조절)
    lit = _ramp(nt, win.outputs["Color"], [(0.55, (0, 0, 0)), (0.56, (1.0, 0.68, 0.35))])
    e = _math(nt, "MULTIPLY", is_win, 1.0)
    em = _mix(nt, e, (0, 0, 0), lit.outputs[0])
    _L(nt, em, b.inputs["Emission Color"])
    val = _N(nt, "ShaderNodeValue", name="win_emit")
    val.outputs[0].default_value = 0.0
    _L(nt, val.outputs[0], b.inputs["Emission Strength"])
    _bump(nt, is_win, 0.6, 0.08, b)
    return m


def mat_tin_ceiling(name="tin_ceiling"):
    m, nt, b = _mat(name)
    v = _coords(nt, "Object")
    br = _N(nt, "ShaderNodeTexBrick", offset=0.0, inp={"Scale": 1.0, "Mortar Size": 0.02, "Mortar Smooth": 0.6,
                                                       "Brick Width": 0.305, "Row Height": 0.305})
    br2 = _N(nt, "ShaderNodeTexBrick", offset=0.0, inp={"Scale": 1.0, "Mortar Size": 0.012, "Mortar Smooth": 0.8,
                                                        "Brick Width": 0.1017, "Row Height": 0.1017})
    _L(nt, v, br.inputs["Vector"])
    _L(nt, v, br2.inputs["Vector"])
    n = _noise(nt, v, 1.5, 4.0, 0.6)
    c = _ramp(nt, n.outputs["Fac"], [(0.3, (0.42, 0.38, 0.31)), (0.7, (0.56, 0.52, 0.44))])
    _L(nt, c.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.4
    b.inputs["Metallic"].default_value = 0.0
    h = _math(nt, "ADD", br.outputs["Fac"], _math(nt, "MULTIPLY", br2.outputs["Fac"], 0.5))
    _bump(nt, h, 0.7, 0.006, b)
    return m


def mat_tile(name="subway_tile"):
    m, nt, b = _mat(name)
    v = _coords(nt, "Object", "yz")
    br = _N(nt, "ShaderNodeTexBrick", offset=0.5, offset_frequency=2,
            inp={"Color1": (0.86, 0.86, 0.82, 1), "Color2": (0.8, 0.8, 0.76, 1), "Mortar": (0.48, 0.46, 0.42, 1),
                 "Scale": 1.0, "Mortar Size": 0.002, "Mortar Smooth": 0.4, "Brick Width": 0.152, "Row Height": 0.076})
    _L(nt, v, br.inputs["Vector"])
    _L(nt, br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Coat Weight"].default_value = 0.6
    _bump(nt, _math(nt, "SUBTRACT", 1.0, br.outputs["Fac"]), 0.5, 0.002, b)
    return m


# ================================================================ 세트 부품
def _window(name, cx, z0, z1, w, mats, col):
    """내리닫이(double-hung) 창. 반환: dict(sash=아랫새시(위로 밀어 연다), cutter, parts)."""
    paint, glass = mats["window_paint"], mats["glass"]
    y_in, y_out = BACK_Y, BACK_Y + WALL_T
    parts = []
    x0, x1 = cx - w / 2, cx + w / 2
    ft = 0.055   # 문틀 두께
    yc = BACK_Y + 0.14
    # 창틀 (jamb/head) — 벽 두께 안쪽 반을 채움
    parts.append(box(f"{name}_jambL", (ft, 0.2, z1 - z0), (x0 + ft / 2, yc, (z0 + z1) / 2), paint, 0.004))
    parts.append(box(f"{name}_jambR", (ft, 0.2, z1 - z0), (x1 - ft / 2, yc, (z0 + z1) / 2), paint, 0.004))
    parts.append(box(f"{name}_head", (w, 0.2, ft), (cx, yc, z1 - ft / 2), paint, 0.004))
    # 실내 몰딩(케이싱) + 창턱(stool) + 에이프런
    cw = 0.09
    parts.append(box(f"{name}_caseL", (cw, 0.025, z1 - z0 + cw), (x0 - cw / 2, y_in - 0.012, (z0 + z1 + cw) / 2), paint, 0.006))
    parts.append(box(f"{name}_caseR", (cw, 0.025, z1 - z0 + cw), (x1 + cw / 2, y_in - 0.012, (z0 + z1 + cw) / 2), paint, 0.006))
    parts.append(box(f"{name}_caseT", (w + 2 * cw + 0.04, 0.03, 0.12), (cx, y_in - 0.014, z1 + cw + 0.05), paint, 0.006))
    parts.append(box(f"{name}_stool", (w + 2 * cw + 0.08, 0.2 + 0.06, 0.035), (cx, y_in + 0.07, z0 - 0.0175), paint, 0.008))
    parts.append(box(f"{name}_apron", (w + 2 * cw, 0.022, 0.1), (cx, y_in - 0.011, z0 - 0.085), paint, 0.005))
    # 바깥 석재 창턱
    parts.append(box(f"{name}_sill_out", (w + 0.16, 0.16, 0.06), (cx, y_out + 0.03, z0 - 0.08),
                     mats["stone"], 0.008))
    parts.append(box(f"{name}_lintel_out", (w + 0.2, 0.06, 0.16), (cx, y_out + 0.005, z1 + 0.08), mats["stone"], 0.008))
    # 새시: 두 장 (위: 바깥 트랙 고정, 아래: 안쪽 트랙 이동)
    iw = w - 2 * ft
    sh = (z1 - z0 - ft) / 2 + 0.025

    def sash(nm, zc, yy):
        piv = A.empty(f"{nm}", (cx, yy, zc))
        st, rl = 0.05, 0.055
        box(f"{nm}_stL", (st, 0.04, sh), (-iw / 2 + st / 2, 0, 0), paint, 0.003, parent=piv)
        box(f"{nm}_stR", (st, 0.04, sh), (iw / 2 - st / 2, 0, 0), paint, 0.003, parent=piv)
        box(f"{nm}_rlT", (iw - 2 * st, 0.04, rl), (0, 0, sh / 2 - rl / 2), paint, 0.003, parent=piv)
        box(f"{nm}_rlB", (iw - 2 * st, 0.04, rl), (0, 0, -sh / 2 + rl / 2), paint, 0.003, parent=piv)
        box(f"{nm}_glass", (iw - 2 * st + 0.01, 0.004, sh - 2 * rl + 0.01), (0, 0, 0), glass, parent=piv)
        return piv
    lower = sash(f"{name}_sash_low", z0 + sh / 2, yc - 0.035)
    upper = sash(f"{name}_sash_up", z1 - ft - sh / 2, yc + 0.03)
    # 걸쇠 (meeting rail 위 놋쇠)
    cyl(f"{name}_latch", 0.018, 0.012, (0, -0.025, sh / 2 - 0.02), mats["brass"], 16, parent=lower)
    for sx in (-0.25, 0.25):   # 손잡이(리프트)
        box(f"{name}_lift", (0.05, 0.02, 0.012), (sx * iw, -0.03, -sh / 2 + 0.075), mats["brass"], 0.003, parent=lower)
    cutter = box(f"{name}_cut", (w, WALL_T + 0.4, z1 - z0), (cx, BACK_Y + WALL_T / 2, (z0 + z1) / 2), None)
    cutter.hide_render = True
    cutter.display_type = "WIRE"
    return dict(sash=lower, upper=upper, cutter=cutter, parts=parts, sash_h=sh)


def _bool(target, cutter, op="DIFFERENCE"):
    md = target.modifiers.new(f"bool_{cutter.name}", "BOOLEAN")
    md.operation = op
    md.object = cutter
    try:
        md.solver = "EXACT"
    except Exception:
        pass
    cutter.hide_render = True
    cutter.hide_viewport = False
    cutter.display_type = "WIRE"
    return md


def _jagged_hole_outline(cx, cy, rx, ry, rnd, n=22, jag=0.035):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + rnd.uniform(-jag, jag) / max(rx, ry) * 4
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return pts


def _prism(name, poly2d, z0, z1, mats, axis="z", depth_axis_origin=(0, 0, 0)):
    """2D 다각형(ccw)을 z0~z1 로 뽑은 기둥 메시. axis='y' 면 (x,z) 다각형을 y 로 뽑는다."""
    bm = bmesh.new()

    def P(p, h):
        if axis == "z":
            return (p[0], p[1], h)
        return (p[0], h, p[1])
    bot = [bm.verts.new(P(p, z0)) for p in poly2d]
    top = [bm.verts.new(P(p, z1)) for p in poly2d]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    n = len(poly2d)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _bm_to_obj(name, bm, mats)


# ---------------------------------------------------------------- 가구
def _couch(mats, cx, cy, col):
    f = mats["couch"]
    root = A.empty("couch_root", (cx, cy, 0))
    W, D = 2.05, 0.92
    box("couch_base", (W, D - 0.1, 0.26), (0, 0.04, 0.22), f, 0.04, 4, root, cuts=3)
    box("couch_back", (W - 0.02, 0.24, 0.5), (0, D / 2 - 0.12, 0.6), f, 0.07, 4, root, cuts=4, sag=0.03)
    for sx in (-1, 1):
        box(f"couch_arm{sx}", (0.2, D, 0.36), (sx * (W / 2 - 0.1), 0.0, 0.5), f, 0.08, 4, root, cuts=3, sag=0.015)
    # 처진 방석 2개 (왼쪽이 더 처짐 — 허니 자리)
    seat_w = (W - 0.4) / 2
    for i, sx in enumerate((-1, 1)):
        box(f"couch_cush{i}", (seat_w - 0.01, D - 0.3, 0.16), (sx * seat_w / 2, -0.07, 0.42), f, 0.05, 4, root,
            cuts=6, sag=0.06 if sx < 0 else 0.035)
        box(f"couch_backcush{i}", (seat_w - 0.02, 0.17, 0.38), (sx * seat_w / 2, D / 2 - 0.3, 0.66), f, 0.07, 4, root,
            rot=(R(-12), 0, 0), cuts=5, sag=0.03)
    # 다리 (원목)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl("couch_leg", 0.025, 0.09, (sx * (W / 2 - 0.08), sy * (D / 2 - 0.1), 0.045), mats["walnut"], 12,
                parent=root, r2=0.018)
    # 쿠션 (던져둔 것) + 담요
    box("throw_pillow", (0.4, 0.14, 0.38), (-W / 2 + 0.36, 0.12, 0.66), mats["pillow"], 0.06, 4, root,
        rot=(R(-20), R(12), R(18)), cuts=4, sag=0.02)
    box("throw_blanket", (0.5, 0.6, 0.035), (W / 2 - 0.3, -0.02, 0.545), mats["blanket"], 0.015, 3, root,
        rot=(R(-4), R(-8), R(14)), cuts=6, sag=-0.02)
    return root


def _armchair(mats, x, y, turn):
    f = mats["armchair"]
    root = A.empty("armchair_root", (x, y, 0), rot=(0, 0, turn))
    W, D = 0.86, 0.82
    box("arm_base", (W, D, 0.24), (0, 0, 0.24), f, 0.04, 4, root, cuts=3)
    box("arm_seat", (W - 0.3, D - 0.22, 0.14), (0, -0.07, 0.43), f, 0.05, 4, root, cuts=6, sag=0.05)
    box("arm_back", (W, 0.2, 0.62), (0, D / 2 - 0.1, 0.7), f, 0.07, 4, root, rot=(R(-8), 0, 0), cuts=3)
    for sx in (-1, 1):
        box("arm_arm", (0.16, D, 0.3), (sx * (W / 2 - 0.08), 0, 0.5), f, 0.07, 4, root, cuts=3, sag=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl("arm_leg", 0.022, 0.12, (sx * (W / 2 - 0.07), sy * (D / 2 - 0.07), 0.06), mats["walnut"], 12,
                parent=root, r2=0.014)
    seat = A.empty("armchair_seat", (0, -0.07, 0.5), root)
    return root, seat


def _coffee_table(mats, x, y):
    root = A.empty("coffee_root", (x, y, 0))
    w = mats["oak"]
    L, D, H = 1.05, 0.56, 0.43
    box("ct_top", (L, D, 0.035), (0, 0, H - 0.0175), w, 0.006, 2, root)
    box("ct_shelf", (L - 0.12, D - 0.1, 0.02), (0, 0, 0.12), w, 0.004, 2, root)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("ct_leg", (0.045, 0.045, H - 0.035), (sx * (L / 2 - 0.05), sy * (D / 2 - 0.05), (H - 0.035) / 2), w, 0.004, 2, root)
    # 소품
    coaster = cyl("coaster", 0.048, 0.008, (0.25, -0.08, H + 0.004), mats["coaster"], 32, parent=root, bev=0.002)
    mug = cyl("mug", 0.042, 0.095, (-0.3, 0.1, H + 0.0475), mats["mug"], 24, parent=root, bev=0.003)
    A.torus("mug_handle", 0.028, 0.008, mats["mug"], (-0.3 + 0.048, 0.1, H + 0.05), root, rot=(R(90), 0, 0))
    cyl("mug_coffee", 0.037, 0.002, (-0.3, 0.1, H + 0.085), mats["coffee"], 24, parent=root)
    box("remote", (0.05, 0.17, 0.018), (0.02, 0.12, H + 0.009), mats["plastic_black"], 0.006, 2, root, rot=(0, 0, R(-25)))
    for i in range(3):
        box(f"magazine{i}", (0.21, 0.28, 0.006), (-0.08 + i * 0.012, -0.02 - i * 0.01, H + 0.003 + i * 0.006),
            mats[f"mag{i}"], 0.001, 1, root, rot=(0, 0, R(-8 + i * 11)))
    box("pizza_box", (0.4, 0.4, 0.045), (-0.05, 0.0, 0.153), mats["cardboard"], 0.003, 1, root, rot=(0, 0, R(6)))
    return root, coaster


def _floor_lamp(mats, x, y):
    root = A.empty("floorlamp_root", (x, y, 0))
    cyl("lamp_base", 0.15, 0.03, (0, 0, 0.015), mats["brass"], 32, parent=root, bev=0.006, r2=0.13)
    cyl("lamp_pole", 0.011, 1.42, (0, 0, 0.73), mats["brass"], 12, parent=root)
    shade = cyl("lamp_shade", 0.25, 0.3, (0, 0, 1.47), mats["lampshade"], 40, parent=root, r2=0.19, smooth=True)
    sm = shade.modifiers.new("solid", "SOLIDIFY")
    sm.thickness = 0.004
    # 갓은 뚫린 원통이 되도록 뚜껑 면 제거
    bm = bmesh.new()
    bm.from_mesh(shade.data)
    caps = [f for f in bm.faces if abs(f.normal.z) > 0.9]
    bmesh.ops.delete(bm, geom=caps, context="FACES")
    bm.to_mesh(shade.data)
    bm.free()
    bulb = A.sphere("lamp_bulb", 0.03, mats["bulb"], (0, 0, 1.42), root)
    return root, shade, bulb


def _radiator(mats, cx, y, n=11):
    root = A.empty("radiator_root", (cx, y, 0))
    m = mats["radiator"]
    pitch = 0.065
    L = n * pitch
    for i in range(n):
        x = -L / 2 + pitch * (i + 0.5)
        for dy in (-0.045, 0.045):
            box("rad_col", (0.045, 0.04, 0.56), (x, dy, 0.37), m, 0.018, 3, root)
        box("rad_web", (0.03, 0.09, 0.5), (x, 0, 0.37), m, 0.008, 2, root)
    cyl("rad_hdrT", 0.022, L, (0, 0, 0.64), m, 12, (0, R(90), 0), root)
    cyl("rad_hdrB", 0.022, L, (0, 0, 0.1), m, 12, (0, R(90), 0), root)
    for sx in (-1, 1):
        box("rad_foot", (0.06, 0.13, 0.06), (sx * (L / 2 - 0.04), 0, 0.05), m, 0.01, 2, root)
    # 밸브 + 파이프 (바닥으로)
    vx = L / 2 + 0.05
    tube("rad_pipe", [(vx - 0.05, 0, 0.1), (vx + 0.06, 0, 0.1), (vx + 0.06, 0, -0.05)], 0.016, mats["radiator"])
    pipe = bpy.data.objects["rad_pipe"]
    pipe.parent = root
    cyl("rad_valve", 0.03, 0.05, (vx + 0.06, 0, 0.17), mats["brass"], 16, parent=root)
    cyl("rad_knob", 0.035, 0.02, (vx + 0.06, 0, 0.21), mats["plastic_black"], 12, parent=root, bev=0.004)
    return root


def _ac_unit(mats, cx, z, y_wall):
    """창문형 에어컨: 아래 새시를 올리고 창턱에 얹은 베이지 박스 + 아코디언 패널."""
    root = A.empty("ac_root", (cx, y_wall, z))
    beige = mats["ac_plastic"]
    W, H, D = 0.56, 0.36, 0.56
    yo = -0.05
    box("ac_body", (W, D, H), (0, yo, H / 2), beige, 0.012, 3, root)
    # 앞 그릴: 가로 루버
    box("ac_front", (W - 0.02, 0.02, H - 0.02), (0, yo - D / 2 - 0.008, H / 2), mats["ac_grey"], 0.008, 2, root)
    for i in range(9):
        box("ac_louver", (W * 0.62, 0.02, 0.008), (-0.07, yo - D / 2 - 0.022, 0.06 + i * 0.026), beige, 0.002, 1, root,
            rot=(R(-30), 0, 0))
    box("ac_panel", (0.13, 0.016, 0.26), (W / 2 - 0.09, yo - D / 2 - 0.022, H / 2 + 0.01), beige, 0.004, 2, root)
    for i in range(2):
        cyl("ac_knob", 0.018, 0.02, (W / 2 - 0.09, yo - D / 2 - 0.035, H / 2 + 0.07 - i * 0.08), mats["plastic_black"],
            16, (R(90), 0, 0), root, bev=0.003)
    box("ac_label", (0.09, 0.004, 0.02), (W / 2 - 0.09, yo - D / 2 - 0.031, H / 2 - 0.08), mats["chrome"], 0.0, 1, root)
    # 아코디언 사이드 패널
    for sx in (-1, 1):
        box("ac_accordion", (0.16, 0.02, H - 0.04), (sx * (W / 2 + 0.08), 0.06, H / 2), mats["ac_grey"], 0.003, 1, root)
        for k in range(8):
            box("ac_fold", (0.006, 0.026, H - 0.05), (sx * (W / 2 + 0.01 + k * 0.02), 0.06, H / 2), beige, 0.0, 1, root)
    # 물받이 얼룩 (벽 바깥 아래) — 실내에서 보이지 않으니 생략, 대신 테이프 자국
    box("ac_tape", (0.05, 0.003, 0.12), (-W / 2 - 0.17, 0.05, H / 2), mats["tape"], 0.0, 1, root, rot=(0, R(8), 0))
    return root


def _fridge(mats, x_wall, y0, y1):
    """레트로 냉장고 (벽에 붙어 -X 를 본다). 문 경첩은 y1(뒤쪽) — open_fridge 로 연다."""
    D, H = 0.68, 1.62
    xf = x_wall - 0.04 - D            # 앞면 x
    W = y1 - y0
    yc = (y0 + y1) / 2
    shell = mats["fridge_paint"]
    liner = mats["fridge_liner"]
    root = A.empty("fridge_root", (0, 0, 0))
    t = 0.05
    # 몸통 패널
    box("fr_back", (t, W, H), (x_wall - 0.04 - t / 2, yc, H / 2 + 0.06), shell, 0.01, 2, root)
    box("fr_top", (D, W, 0.08), (xf + D / 2, yc, H + 0.06 - 0.04), shell, 0.06, 6, root)
    box("fr_bot", (D, W, 0.08), (xf + D / 2, yc, 0.06 + 0.04), shell, 0.01, 2, root)
    for sy, yy in ((-1, y0 + t / 2), (1, y1 - t / 2)):
        box("fr_side", (D, t, H), (xf + D / 2, yy, H / 2 + 0.06), shell, 0.02, 3, root)
    box("fr_kick", (0.04, W - 0.06, 0.06), (xf + 0.06, yc, 0.03), mats["chrome"], 0.004, 1, root)
    # 내부 라이너 + 선반
    box("fr_inner", (0.02, W - 2 * t, H - 0.16), (x_wall - 0.04 - t - 0.01, yc, H / 2 + 0.06), liner, 0, 1, root)
    for zz in (0.55, 0.92, 1.25):
        box("fr_shelf", (D - 0.12, W - 2 * t - 0.01, 0.008), (xf + D / 2 + 0.02, yc, zz), mats["glass"], 0.0, 1, root)
    box("fr_freezer", (D - 0.1, W - 2 * t - 0.01, 0.22), (xf + D / 2 + 0.03, yc, 1.45), mats["chrome"], 0.01, 2, root)
    # 아델의 생선 (위칸) + 우유
    fish = A.sphere("fr_fish", 0.03, mats["fish"], (xf + 0.35, yc + 0.08, 0.96), root, (1, 4.0, 0.8))
    cyl("fr_milk", 0.04, 0.2, (xf + 0.3, yc - 0.15, 0.66), mats["milk"], 16, parent=root)
    # 문 (경첩: 앞면, y1 쪽)
    piv = A.empty("fridge_door_pivot", (xf, y1 - 0.005, 0.06))
    dh = H - 0.02
    door = box("fridge_door", (0.07, W - 0.01, dh), (-0.035, -(W - 0.01) / 2, dh / 2 + 0.01), shell, 0.03, 5, piv, cuts=2)
    box("fr_door_liner", (0.03, W - 0.12, dh - 0.12), (0.012, -(W - 0.01) / 2, dh / 2 + 0.01), liner, 0.01, 2, piv)
    for zz in (0.45, 0.85, 1.2):
        box("fr_door_bin", (0.08, W - 0.16, 0.06), (0.05, -(W - 0.01) / 2, zz), liner, 0.008, 2, piv)
    # 크롬 레버 손잡이 + 로고
    box("fr_handle_base", (0.03, 0.05, 0.16), (-0.085, -(W - 0.01) + 0.07, 1.0), mats["chrome"], 0.01, 3, piv)
    box("fr_handle", (0.03, 0.03, 0.22), (-0.1, -(W - 0.01) + 0.07, 1.0), mats["chrome"], 0.012, 3, piv,
        rot=(R(4), 0, 0))
    box("fr_logo", (0.006, 0.16, 0.035), (-0.072, -(W - 0.01) / 2, 1.32), mats["chrome"], 0.002, 1, piv)
    # 냉장고 자석 + 메모 (생활감)
    for i, (dy, dz, mc) in enumerate(((-0.25, 0.75, "mag0"), (-0.42, 0.62, "mag1"), (-0.18, 0.55, "mag2"))):
        box("fr_note", (0.002, 0.1, 0.13), (-0.0715, dy, dz), mats["paper"], 0.0, 1, piv, rot=(R(-4 + 6 * i), 0, 0))
        cyl("fr_magnet", 0.012, 0.008, (-0.075, dy, dz + 0.05), mats[mc], 12, (0, R(90), 0), piv)
    return root, piv, door, fish


def _kitchen(mats, sd):
    x_wall = ROOM_X
    # 하부장 + 상판 (오른벽, y -0.42 ~ 0.95)
    y0, y1 = -0.42, 0.95
    yc, L = (y0 + y1) / 2, y1 - y0
    Dk = 0.6
    xcab = x_wall - Dk / 2
    box("cab_body", (Dk - 0.02, L, 0.82), (xcab + 0.01, yc, 0.41 + 0.08), mats["cabinet"], 0.004, 2)
    box("cab_toe", (Dk - 0.08, L, 0.08), (xcab + 0.04, yc, 0.04), mats["plastic_black"], 0.0, 1)
    nd = 3
    for i in range(nd):
        yy = y0 + L * (i + 0.5) / nd
        box("cab_door", (0.02, L / nd - 0.01, 0.6), (x_wall - Dk - 0.005, yy, 0.38), mats["cabinet"], 0.005, 2)
        box("cab_door_panel", (0.006, L / nd - 0.1, 0.48), (x_wall - Dk - 0.017, yy, 0.38), mats["cabinet"], 0.004, 2)
        box("cab_drawer", (0.02, L / nd - 0.01, 0.15), (x_wall - Dk - 0.005, yy, 0.79), mats["cabinet"], 0.005, 2)
        cyl("cab_knob", 0.014, 0.025, (x_wall - Dk - 0.03, yy, 0.79), mats["brass"], 12, (0, R(90), 0), bev=0.004)
        cyl("cab_knob", 0.014, 0.025, (x_wall - Dk - 0.03, yy + (L / nd / 2 - 0.06) * (1 if i % 2 else -1), 0.58),
            mats["brass"], 12, (0, R(90), 0), bev=0.004)
    top = box("counter_top", (Dk + 0.03, L + 0.02, 0.04), (x_wall - (Dk + 0.03) / 2, yc, 0.92), mats["butcher"], 0.006, 2)
    # 싱크 (상판 구멍 + 볼)
    sy = yc + 0.25
    sink_cut = box("sink_cut", (0.4, 0.5, 0.2), (x_wall - 0.32, sy, 0.92), None)
    _bool(top, sink_cut)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((0.39, 0.49, 0.2)), verts=bm.verts)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > 0.9], context="FACES")
    sink = _bm_to_obj("sink_bowl", bm, [mats["chrome"]], (x_wall - 0.32, sy, 0.84))
    sm = sink.modifiers.new("solid", "SOLIDIFY")
    sm.thickness = 0.006
    bevel(sink, 0.02, 3)
    tube("faucet", [(x_wall - 0.06, sy, 0.94), (x_wall - 0.06, sy, 1.2), (x_wall - 0.2, sy, 1.24),
                    (x_wall - 0.26, sy, 1.15)], 0.012, mats["chrome"])
    for dy in (-0.09, 0.09):
        cyl("faucet_tap", 0.02, 0.04, (x_wall - 0.07, sy + dy, 0.96), mats["chrome"], 12, bev=0.004)
    # 백스플래시 타일 + 소품
    box("backsplash", (0.01, L, 0.55), (x_wall - 0.005, yc, 0.94 + 0.275), mats["tile"], 0.0, 1)
    cyl("kettle", 0.085, 0.17, (x_wall - 0.3, yc - 0.42, 1.025), mats["kettle"], 32, bev=0.02, r2=0.06)
    cyl("kettle_lid", 0.03, 0.03, (x_wall - 0.3, yc - 0.42, 1.12), mats["plastic_black"], 16, bev=0.008)
    A.torus("kettle_handle", 0.06, 0.008, mats["plastic_black"], (x_wall - 0.3, yc - 0.42, 1.13),
            rot=(R(90), 0, 0), scale=(1, 1, 0.7))
    box("cutting_board", (0.3, 0.02, 0.4), (x_wall - 0.04, yc - 0.15, 1.13), mats["oak"], 0.008, 2, rot=(0, R(-12), 0))
    cyl("fruit_bowl", 0.13, 0.07, (x_wall - 0.32, yc - 0.12, 0.975), mats["mug"], 32, r2=0.08, bev=0.01)
    for i, (dx, dy) in enumerate(((0.03, 0.03), (-0.04, 0.01), (0.0, -0.05))):
        A.sphere("apple", 0.038, mats["apple"], (x_wall - 0.32 + dx, yc - 0.12 + dy, 1.03), scale=(1, 1, 0.92))
    # 높은 오픈 선반 (꿀단지 숨기는 곳)
    shz = 1.92
    sh_y0, sh_y1 = -0.35, 0.85
    shelf = box("high_shelf", (0.3, sh_y1 - sh_y0, 0.035), (x_wall - 0.15, (sh_y0 + sh_y1) / 2, shz), mats["oak"], 0.005, 2)
    for yy in (sh_y0 + 0.12, sh_y1 - 0.12):
        box("shelf_bracket", (0.24, 0.025, 0.025), (x_wall - 0.12, yy, shz - 0.03), mats["iron"], 0.003, 1)
        box("shelf_bracket_v", (0.02, 0.025, 0.22), (x_wall - 0.01, yy, shz - 0.13), mats["iron"], 0.003, 1)
        tube("shelf_brace", [(x_wall - 0.01, yy, shz - 0.22), (x_wall - 0.2, yy, shz - 0.03)], 0.006, mats["iron"])
    st = shz + 0.0175
    jars = [(-0.25, 0.09, 0.14, "jar_glass"), (-0.12, 0.07, 0.11, "jar_glass"), (0.38, 0.05, 0.13, "can_red"),
            (0.48, 0.05, 0.13, "can_red"), (0.58, 0.05, 0.13, "can_blue")]
    for dy, r, h, mm in jars:
        cyl("shelf_jar", r * 0.5 if "jar" in mm else r * 0.7, h, (x_wall - 0.15, sh_y0 + 0.5 + dy, st + h / 2), mats[mm], 24,
            bev=0.004)
    for i in range(4):   # 요리책
        box("cookbook", (0.2, 0.035, 0.26 - i * 0.015), (x_wall - 0.13, sh_y1 - 0.08 - i * 0.04, st + (0.26 - i * 0.015) / 2),
            mats[f"mag{i % 3}"], 0.003, 1, rot=(0, 0, 0) if i < 3 else (R(-12), 0, 0))
    # 선반 위 덩굴식물 (포토스)
    pot = cyl("shelf_pot", 0.07, 0.11, (x_wall - 0.15, sh_y0 + 0.22, st + 0.055), mats["terracotta"], 24, r2=0.085, bev=0.005)
    rnd = random.Random(7)
    for k in range(3):
        y = sh_y0 + 0.22 + (k - 1) * 0.05
        x = x_wall - 0.22
        z = st + 0.1
        for j in range(9):
            x -= rnd.uniform(0.0, 0.03)
            z -= 0.06
            y += rnd.uniform(-0.03, 0.03)
            A.sphere("pothos_leaf", 0.03, mats["leaf"], (x, y, z), scale=(0.35, 1.0, 1.2),
                     rot=(R(rnd.uniform(-30, 30)), 0, R(rnd.uniform(-40, 40))))
    sd["anchors"]["shelf_top"] = (x_wall - 0.15, sh_y0 + 0.62, st)
    sd["objects"]["high_shelf"] = shelf
    # 냉장고 (상부장 앞쪽)
    root, piv, door, fish = _fridge(mats, x_wall, -1.32, -0.52)
    sd["objects"].update(fridge=root, fridge_door=door, fridge_fish=fish)
    sd["rig"]["fridge_door_pivot"] = piv
    sd["anchors"]["fridge"] = (x_wall - 0.04 - 0.68 - 0.25, -0.92, 0.0)
    sd["anchors"]["fridge_door_pivot"] = tuple(piv.location)


def _poster(name, loc, rot, w, h, mats, kind):
    root = A.empty(name, loc, rot=rot)
    box(f"{name}_frame", (w + 0.05, 0.025, h + 0.05), (0, 0, 0), mats["frame_black"], 0.004, 2, root)
    box(f"{name}_mat", (w, 0.004, h), (0, -0.0135, 0), mats["paper"], 0.0, 1, root)
    if kind == "coney":
        box(f"{name}_sky", (w - 0.08, 0.002, h * 0.55), (0, -0.0165, h * 0.18), mats["poster_orange"], 0, 1, root)
        cyl(f"{name}_sun", 0.12, 0.002, (0, -0.0175, h * 0.08), mats["poster_yellow"], 40, (R(90), 0, 0), root)
        box(f"{name}_sea", (w - 0.08, 0.002, h * 0.22), (0, -0.0178, -h * 0.17), mats["poster_teal"], 0, 1, root)
        # 관람차 실루엣
        A.torus(f"{name}_wheel", 0.12, 0.006, mats["frame_black"], (0.08, -0.019, h * 0.05), root, rot=(R(90), 0, 0))
        for a in range(0, 180, 30):
            box(f"{name}_spoke", (0.24, 0.002, 0.004), (0.08, -0.019, h * 0.05), mats["frame_black"], 0, 1, root, rot=(0, R(a), 0))
        text(f"{name}_t", "CONEY ISLAND", 0.07, (0, -0.02, -h * 0.36), mats["frame_black"], parent=root)
    elif kind == "knicks":
        box(f"{name}_bg", (w - 0.08, 0.002, h - 0.08), (0, -0.0165, 0), mats["poster_blue"], 0, 1, root)
        cyl(f"{name}_ball", 0.13, 0.002, (0, -0.018, h * 0.1), mats["poster_orange"], 40, (R(90), 0, 0), root)
        text(f"{name}_t", "BROOKLYN", 0.075, (0, -0.02, -h * 0.25), mats["paper"], parent=root,
             font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
        text(f"{name}_t2", "EST. 1898", 0.035, (0, -0.02, -h * 0.36), mats["poster_orange"], parent=root,
             font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    elif kind == "jazz":
        box(f"{name}_bg", (w - 0.08, 0.002, h - 0.08), (0, -0.0165, 0), mats["poster_red"], 0, 1, root)
        for i in range(5):
            box(f"{name}_bar", (0.03, 0.002, 0.08 + i * 0.05), (-0.12 + i * 0.06, -0.018, -0.05 + i * 0.025),
                mats["poster_yellow"], 0, 1, root)
        text(f"{name}_t", "JAZZ", 0.1, (0, -0.02, h * 0.3), mats["paper"], parent=root)
    return root


def _plant_snake(mats, loc, scale=1.0):
    root = A.empty("snake_plant", loc)
    cyl("sp_pot", 0.15 * scale, 0.3 * scale, (0, 0, 0.15 * scale), mats["terracotta"], 32, r2=0.18 * scale, parent=root, bev=0.008)
    cyl("sp_soil", 0.165 * scale, 0.01, (0, 0, 0.285 * scale), mats["dirt"], 24, parent=root)
    rnd = random.Random(3)
    for i in range(11):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.0, 0.1) * scale
        h = rnd.uniform(0.45, 0.85) * scale
        A.cone("sp_leaf", 0.035 * scale, 0.004, h, mats["leaf_snake"], (r * math.cos(a), r * math.sin(a), 0.28 * scale + h / 2),
               root, rot=(R(rnd.uniform(-12, 12)), R(rnd.uniform(-12, 12)), a), scale=(1, 0.28, 1))
    return root


def _plant_fiddle(mats, loc):
    root = A.empty("fiddle_plant", loc)
    cyl("fp_pot", 0.15, 0.38, (0, 0, 0.19), mats["pot_white"], 32, r2=0.19, parent=root, bev=0.01)
    cyl("fp_soil", 0.18, 0.01, (0, 0, 0.37), mats["dirt"], 24, parent=root)
    rnd = random.Random(11)
    tube("fp_trunk", [(0, 0, 0.35), (0.02, 0.01, 0.8), (-0.02, 0.0, 1.3), (0.0, 0.02, 1.62)], 0.016, mats["walnut"]).parent = root
    for i in range(26):
        z = 0.75 + i * 0.035 + rnd.uniform(-0.02, 0.02)
        a = i * 2.4
        rr = 0.1 + rnd.uniform(0, 0.1)
        A.sphere("fp_leaf", 0.11, mats["leaf"], (rr * math.cos(a), rr * math.sin(a), z), root, (0.65, 0.18, 1.0),
                 rot=(R(rnd.uniform(40, 70)), 0, a + R(90)))
    return root


def _door(mats, sd):
    """현관문 (왼벽 x=-ROOM_X). 경첩은 y 큰 쪽. 피벗 rot.z + 로 방 안쪽으로 열린다."""
    xw = -ROOM_X
    yc, W, H = 0.55, 0.92, 2.1
    y_hinge = yc + W / 2
    paint = mats["door_paint"]
    trim = mats["trim"]
    # 문틀/케이싱
    for yy in (yc - W / 2 - 0.045, yc + W / 2 + 0.045):
        box("door_casing", (0.03, 0.1, H + 0.1), (xw + 0.015, yy, (H + 0.1) / 2), trim, 0.006, 2)
    box("door_casing_top", (0.04, W + 0.26, 0.14), (xw + 0.02, yc, H + 0.12), trim, 0.006, 2)
    box("door_jamb_head", (0.16, W, 0.03), (xw - 0.05, yc, H + 0.015), trim, 0.0, 1)
    for yy in (yc - W / 2 + 0.015, yc + W / 2 - 0.015):
        box("door_jamb", (0.16, 0.03, H), (xw - 0.05, yy, H / 2), trim, 0.0, 1)
    box("door_threshold", (0.2, W, 0.015), (xw - 0.05, yc, 0.0075), mats["oak"], 0.003, 1)
    cutter = box("door_cut", (0.6, W, H), (xw - 0.1, yc, H / 2), None)
    piv = A.empty("door_pivot", (xw - 0.02, y_hinge - 0.03, 0.005))
    dw = W - 0.06
    slab = box("door", (0.045, dw, H - 0.02), (0, -dw / 2, (H - 0.02) / 2), paint, 0.004, 2, piv)
    # 패널 몰딩 (4판)
    for zz, hh in ((0.55, 0.75), (1.45, 0.75)):
        for dy in (-dw * 0.27, -dw * 0.73):
            box("door_panel", (0.012, dw * 0.36, hh), (0.026, dy, zz), paint, 0.006, 3, piv)
            box("door_panel_in", (0.008, dw * 0.28, hh - 0.08), (0.03, dy, zz), paint, 0.01, 3, piv)
    # 손잡이 (놋쇠) + 데드볼트 + 체인 + 도어뷰
    ky = -dw + 0.07
    knob = A.sphere("door_knob", 0.03, mats["brass"], (0.075, ky, 0.98), piv, (1, 1, 1))
    cyl("door_rose", 0.032, 0.012, (0.03, ky, 0.98), mats["brass"], 24, (0, R(90), 0), piv, bev=0.003)
    cyl("door_knob_neck", 0.012, 0.04, (0.05, ky, 0.98), mats["brass"], 12, (0, R(90), 0), piv)
    A.sphere("door_knob_out", 0.03, mats["brass"], (-0.075, ky, 0.98), piv)
    cyl("deadbolt", 0.03, 0.025, (0.035, ky, 1.2), mats["brass"], 24, (0, R(90), 0), piv, bev=0.004)
    box("deadbolt_turn", (0.012, 0.012, 0.045), (0.05, ky, 1.2), mats["brass"], 0.003, 1, piv)
    cyl("peephole", 0.01, 0.02, (0.03, -dw / 2, 1.55), mats["brass"], 16, (0, R(90), 0), piv)
    box("chain_plate", (0.01, 0.025, 0.06), (0.03, ky - 0.02, 1.38), mats["brass"], 0.002, 1, piv)
    tube("door_chain", [(xw + 0.01, yc - W / 2 - 0.04, 1.38), (xw + 0.02, yc - W / 2 - 0.01, 1.32),
                        (xw + 0.02, yc - W / 2 + 0.02, 1.36)], 0.004, mats["chrome"])
    # 바깥 복도 (문을 열면 보인다)
    hall_x = xw - 0.15
    box("hall_floor", (1.4, 3.0, 0.02), (hall_x - 0.7, yc, -0.01), mats["hall_tile"], 0, 1)
    box("hall_wall", (0.05, 3.0, 2.8), (hall_x - 1.4, yc, 1.4), mats["hall_paint"], 0, 1)
    box("hall_ceil", (1.4, 3.0, 0.05), (hall_x - 0.7, yc, 2.75), mats["hall_paint"], 0, 1)
    for sy in (-1, 1):
        box("hall_end", (1.4, 0.05, 2.8), (hall_x - 0.7, yc + sy * 1.5, 1.4), mats["hall_paint"], 0, 1)
    box("hall_door_opp", (0.05, 0.9, 2.05), (hall_x - 1.37, yc + 0.6, 1.03), mats["door_paint"], 0.004, 2)
    text("hall_num", "3B", 0.08, (hall_x - 1.34, yc + 0.6, 1.65), mats["brass"], rot=(R(90), 0, R(90)))
    # 문 옆 생활 소품: 코트 훅, 스위치, 우편물 더미
    hy = yc - W / 2 - 0.4
    box("coat_rack", (0.03, 0.55, 0.07), (xw + 0.015, hy, 1.7), mats["oak"], 0.005, 2)
    for i in range(3):
        cyl("coat_hook", 0.008, 0.08, (xw + 0.05, hy - 0.18 + i * 0.18, 1.69), mats["brass"], 8, (0, R(70), 0))
    box("scarf", (0.04, 0.12, 0.55), (xw + 0.07, hy + 0.18, 1.42), mats["pillow"], 0.015, 3, cuts=3)
    box("light_switch", (0.01, 0.07, 0.115), (xw + 0.005, yc - W / 2 - 0.17, 1.2), mats["trim"], 0.003, 2)
    for i in range(4):
        box("mail", (0.22, 0.11, 0.003), (xw + 0.4 + i * 0.03, yc - 1.0 + i * 0.04, 0.004 + i * 0.003), mats["paper"], 0, 1,
            rot=(0, 0, R(i * 23)))
    sd["rig"]["door_pivot"] = piv
    sd["objects"]["door"] = slab
    sd["objects"]["door_knob"] = knob
    sd["anchors"]["door"] = (xw + 0.55, yc, 0.0)
    sd["anchors"]["door_pivot"] = tuple(piv.location)
    return cutter


def _fire_escape(mats, sd):
    iron = mats["iron"]
    x0, x1 = -0.35, 2.55
    y0, y1 = BACK_Y + WALL_T + 0.04, BACK_Y + WALL_T + 1.05
    z = FE_Z
    root = A.empty("fire_escape_root", (0, 0, 0))
    # 테두리 앵글
    box("fe_frameF", (x1 - x0, 0.05, 0.05), ((x0 + x1) / 2, y1, z - 0.02), iron, 0.003, 1, root)
    box("fe_frameB", (x1 - x0, 0.05, 0.05), ((x0 + x1) / 2, y0, z - 0.02), iron, 0.003, 1, root)
    for xx in (x0, x1):
        box("fe_frameS", (0.05, y1 - y0, 0.05), (xx, (y0 + y1) / 2, z - 0.02), iron, 0.003, 1, root)
    # 슬랫 발판 (x 방향 바, 틈 있음)
    n = int((y1 - y0) / 0.045)
    for i in range(n):
        yy = y0 + 0.03 + i * 0.045
        box("fe_slat", (x1 - x0 - 0.02, 0.028, 0.012), ((x0 + x1) / 2, yy, z), iron, 0.002, 1, root)
    # 받침 브래킷 (벽에서 대각선)
    for xx in (x0 + 0.1, (x0 + x1) / 2, x1 - 0.1):
        tube("fe_brace", [(xx, y0 - 0.02, z - 0.75), (xx, y1 - 0.1, z - 0.04)], 0.018, iron).parent = root
    # 난간: 윗난간 + 중간 + 기둥 + 세로 살
    rz = z + 0.95
    pts = [(x0, y0, rz), (x0, y1, rz), (x1, y1, rz), (x1, y0, rz)]
    tube("fe_rail_top", pts, 0.016, iron).parent = root
    tube("fe_rail_mid", [(p[0], p[1], z + 0.5) for p in pts], 0.01, iron).parent = root
    tube("fe_rail_low", [(p[0], p[1], z + 0.1) for p in pts], 0.01, iron).parent = root
    for xx in [x0 + i * 0.12 for i in range(int((x1 - x0) / 0.12) + 1)]:
        box("fe_baluster", (0.014, 0.014, 0.95), (xx, y1, z + 0.475), iron, 0.0, 1, root)
    for yy in [y0 + i * 0.12 for i in range(int((y1 - y0) / 0.12) + 1)]:
        for xx in (x0, x1):
            box("fe_baluster", (0.014, 0.014, 0.95), (xx, yy, z + 0.475), iron, 0.0, 1, root)
    # 위층으로 가는 계단 (오른쪽→왼쪽으로 오르는 사선)
    sx0, sx1 = 1.2, -0.25
    sz0, sz1 = z, z + 3.0
    ys = y1 - 0.32
    for dy in (-0.25, 0.25):
        tube("fe_stringer", [(sx0, ys + dy, sz0), (sx1, ys + dy, sz1)], 0.03, iron).parent = root
        tube("fe_stair_rail", [(sx0, ys + dy, sz0 + 0.85), (sx1, ys + dy, sz1 + 0.85)], 0.012, iron).parent = root
    for i in range(14):
        t = (i + 0.5) / 14
        box("fe_tread", (0.12, 0.5, 0.015), (sx0 + (sx1 - sx0) * t, ys, sz0 + (sz1 - sz0) * t), iron, 0.002, 1, root)
    # 위층 발판 밑면
    box("fe_upper", (x1 - x0, y1 - y0, 0.06), ((x0 + x1) / 2, (y0 + y1) / 2, z + 3.1), iron, 0.003, 1, root)
    # 아래로 내려가는 사다리 해치
    for dx in (-0.2, 0.2):
        box("fe_ladder", (0.03, 0.03, 2.4), (x1 - 0.45 + dx, y1 - 0.1, z - 1.2), iron, 0.0, 1, root)
    for i in range(8):
        box("fe_rung", (0.4, 0.018, 0.018), (x1 - 0.45, y1 - 0.1, z - 0.1 - i * 0.3), iron, 0.0, 1, root)
    # 생활감: 화분 + 의자 대신 우유 상자
    cyl("fe_pot", 0.12, 0.2, (x1 - 0.35, y0 + 0.2, z + 0.106), mats["terracotta"], 24, parent=root, r2=0.14, bev=0.006)
    for i in range(5):
        A.cone("fe_herb", 0.02, 0.003, 0.2, mats["leaf"], (x1 - 0.35 + (i - 2) * 0.03, y0 + 0.2, z + 0.3),
               root, rot=(R(10 * (i - 2)), 0, 0))
    box("fe_crate", (0.33, 0.33, 0.28), (x0 + 0.35, y0 + 0.3, z + 0.146), mats["crate"], 0.01, 2, root)
    sd["objects"]["fire_escape"] = root
    sd["anchors"]["fire_escape"] = ((x0 + x1) / 2 + 0.25, (y0 + y1) / 2, z + 0.006)


def _backdrop(mats, sd):
    """길 건너 브라운스톤/벽돌 건물들 + 거리 + 물탱크."""
    yb = 19.0
    gz = -7.5   # 거리 높이 (우리 집은 3층)
    box("street", (80, 30, 0.1), (0, yb - 12, gz - 0.05), mats["asphalt"], 0, 1)
    box("sidewalk", (80, 3.5, 0.2), (0, yb - 1.75, gz + 0.1), mats["concrete"], 0, 1)
    specs = [(-12.0, 6.5, 15.5, "facade_brown", 0.2), (-5.5, 6.0, 13.0, "facade_red", 1.1),
             (0.5, 6.5, 16.5, "facade_cream", 2.3), (7.0, 6.0, 14.0, "facade_brown2", 0.7),
             (13.0, 6.5, 15.0, "facade_red", 1.7)]
    for i, (cx, w, h, mm, seed) in enumerate(specs):
        y = yb + (i % 2) * 0.4
        b = box(f"bldg{i}", (w, 8.0, h), (cx, y + 4.0, gz + h / 2), mats[mm], 0, 1)
        box(f"bldg{i}_cornice", (w + 0.3, 0.6, 0.45), (cx, y - 0.1, gz + h - 0.2), mats["cornice"], 0.03, 2)
        box(f"bldg{i}_band", (w + 0.1, 0.25, 0.25), (cx, y - 0.05, gz + 4.0), mats["cornice"], 0.02, 2)
        # 비상계단 실루엣
        if i % 2 == 0:
            for fl in range(3):
                zz = gz + 5.0 + fl * 3.2
                box(f"bldg{i}_fe", (2.4, 1.0, 0.05), (cx - 1.2, y - 0.5, zz), mats["iron"], 0, 1)
                box(f"bldg{i}_fe_rail", (2.4, 0.03, 0.9), (cx - 1.2, y - 1.0, zz + 0.45), mats["iron_grate"], 0, 1)
    # 물탱크 (뉴욕 지붕의 상징)
    wt = A.empty("water_tower", (1.6, yb + 3.5, gz + 16.5))
    cyl("wt_tank", 1.3, 2.6, (0, 0, 3.3), mats["wt_wood"], 32, parent=wt)
    cyl("wt_roof", 1.4, 1.1, (0, 0, 5.15), mats["iron"], 32, r2=0.05, parent=wt)
    for k in range(4):
        a = R(45 + 90 * k)
        cyl("wt_leg", 0.07, 2.0, (1.0 * math.cos(a), 1.0 * math.sin(a), 1.0), mats["iron"], 8, parent=wt)
    for zz in (2.4, 3.3, 4.2):
        A.torus("wt_hoop", 1.31, 0.018, mats["iron"], (0, 0, zz), wt)
    # 길가 나무 (꼭대기만 보인다)
    rnd = random.Random(5)
    for i in range(5):
        x = -10 + i * 5 + rnd.uniform(-1, 1)
        for k in range(6):
            A.sphere("tree_canopy", rnd.uniform(1.2, 1.8), mats["tree"],
                     (x + rnd.uniform(-1.2, 1.2), yb - 3.0 + rnd.uniform(-0.8, 0.8), gz + 6.0 + rnd.uniform(-0.6, 1.2)),
                     seg=16, scale=(1, 1, 0.8))
    # 우리 건물 외벽 (창 밖에서 비상계단 양옆) — 같은 벽돌, 넓게
    sd["anchors"]["street_z"] = gz


# ================================================================ 재질 모음
def _materials():
    M = {}
    M["brick"] = mat_brick()
    M["planks"] = mat_planks()
    M["plaster_teal"] = mat_plaster("plaster_teal", (0.17, 0.30, 0.29))
    M["plaster_cream"] = mat_plaster("plaster_cream", (0.72, 0.64, 0.48))
    M["tin_ceiling"] = mat_tin_ceiling()
    M["trim"] = mat_paint("trim", (0.82, 0.79, 0.72), 0.4, chips=0.25)
    M["window_paint"] = mat_paint("window_paint", (0.8, 0.78, 0.72), 0.45, chips=0.5)
    M["door_paint"] = mat_paint("door_paint", (0.24, 0.05, 0.04), 0.35, chips=0.3, under=(0.6, 0.55, 0.45))
    M["glass"] = mat_glass()
    M["stone"] = mat_plaster("brownstone_sill", (0.33, 0.22, 0.16), 0.85)
    M["brass"] = mat_metal("brass", (0.78, 0.56, 0.28), 0.28, rust=0.0)
    M["chrome"] = mat_metal("chrome", (0.85, 0.85, 0.86), 0.1)
    M["iron"] = mat_iron()
    M["iron_grate"] = mat_iron("iron_grate")
    M["radiator"] = mat_metal("radiator_silver", (0.62, 0.62, 0.6), 0.5, rust=0.3)
    M["couch"] = mat_fabric("couch_fabric", (0.36, 0.24, 0.07), 0.7)
    M["armchair"] = mat_fabric("armchair_fabric", (0.08, 0.17, 0.2), 0.8)
    M["pillow"] = mat_fabric("pillow", (0.45, 0.12, 0.08), 0.5, 2.0)
    M["blanket"] = mat_fabric("blanket", (0.5, 0.45, 0.38), 0.6, 2.5)
    M["walnut"] = mat_wood("walnut", (0.12, 0.06, 0.03), 0.4)
    M["oak"] = mat_wood("oak", (0.42, 0.26, 0.13), 0.38)
    M["butcher"] = mat_wood("butcher", (0.5, 0.32, 0.17), 0.45, scale=2.0, coat=0.1)
    M["cabinet"] = mat_paint("cabinet_paint", (0.55, 0.62, 0.52), 0.4, chips=0.2)
    M["tile"] = mat_tile()
    M["coaster"] = mat_plaster("coaster_stone", (0.42, 0.4, 0.37), 0.6)   # 둥근 돌 컵받침 (아델이 탐낸다)
    M["mug"] = A.principled("ceramic_white", (0.85, 0.83, 0.78), 0.15, coat=0.5)
    M["coffee"] = A.principled("coffee", (0.05, 0.025, 0.01), 0.05)
    M["plastic_black"] = A.principled("plastic_black", (0.02, 0.02, 0.02), 0.35)
    M["cardboard"] = mat_plaster("cardboard", (0.5, 0.36, 0.22), 0.9)
    M["paper"] = A.principled("paper", (0.82, 0.8, 0.74), 0.8)
    M["mag0"] = A.principled("mag_red", (0.55, 0.06, 0.05), 0.4)
    M["mag1"] = A.principled("mag_blue", (0.06, 0.15, 0.4), 0.4)
    M["mag2"] = A.principled("mag_yellow", (0.75, 0.55, 0.08), 0.4)
    M["lampshade"] = mat_lampshade()
    M["bulb"] = mat_emit("bulb", (1.0, 0.8, 0.55), 0.0)
    M["ac_plastic"] = mat_paint("ac_plastic", (0.72, 0.68, 0.58), 0.45)
    M["ac_grey"] = A.principled("ac_grey", (0.25, 0.25, 0.24), 0.5)
    M["tape"] = A.principled("duct_tape", (0.5, 0.5, 0.5), 0.3)
    M["fridge_paint"] = mat_paint("fridge_mint", (0.55, 0.75, 0.66), 0.18)
    M["fridge_paint"].node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.8
    M["fridge_liner"] = A.principled("fridge_liner", (0.88, 0.88, 0.85), 0.3)
    M["fish"] = mat_metal("sardine", (0.6, 0.62, 0.66), 0.25)
    M["milk"] = A.principled("milk_carton", (0.85, 0.85, 0.82), 0.5)
    M["kettle"] = A.principled("kettle_red", (0.5, 0.04, 0.03), 0.2, coat=1.0)
    M["apple"] = A.principled("apple", (0.45, 0.03, 0.02), 0.3, coat=0.5)
    M["jar_glass"] = A.principled("jar", (0.7, 0.55, 0.3), 0.15, coat=0.6)
    M["can_red"] = mat_metal("can_red", (0.6, 0.08, 0.05), 0.3)
    M["can_blue"] = mat_metal("can_blue", (0.1, 0.2, 0.5), 0.3)
    M["terracotta"] = mat_plaster("terracotta", (0.5, 0.2, 0.1), 0.8)
    M["pot_white"] = A.principled("pot_white", (0.8, 0.78, 0.74), 0.3)
    M["leaf"] = mat_leaf()
    M["leaf_snake"] = mat_leaf("leaf_snake", (0.05, 0.12, 0.05), True)
    M["dirt"] = mat_dirt()
    M["rug"] = mat_rug()
    M["frame_black"] = A.principled("frame_black", (0.02, 0.02, 0.02), 0.35)
    M["poster_orange"] = A.principled("poster_orange", (0.75, 0.3, 0.08), 0.7)
    M["poster_yellow"] = A.principled("poster_yellow", (0.85, 0.65, 0.15), 0.7)
    M["poster_teal"] = A.principled("poster_teal", (0.08, 0.3, 0.32), 0.7)
    M["poster_blue"] = A.principled("poster_blue", (0.04, 0.1, 0.3), 0.7)
    M["poster_red"] = A.principled("poster_red", (0.5, 0.06, 0.05), 0.7)
    M["hall_tile"] = mat_tile("hall_tile")
    M["hall_paint"] = mat_plaster("hall_paint", (0.55, 0.5, 0.36))
    M["crate"] = A.principled("milk_crate", (0.08, 0.15, 0.45), 0.5)
    M["asphalt"] = mat_plaster("asphalt", (0.06, 0.06, 0.065), 0.9)
    M["concrete"] = mat_plaster("concrete", (0.4, 0.38, 0.35), 0.9)
    M["facade_brown"] = mat_facade("facade_brown", (0.24, 0.13, 0.08), 0.2)
    M["facade_brown2"] = mat_facade("facade_brown2", (0.3, 0.18, 0.11), 0.9)
    M["facade_red"] = mat_facade("facade_red", (0.33, 0.1, 0.06), 0.4)
    M["facade_cream"] = mat_facade("facade_cream", (0.55, 0.48, 0.36), 0.6)
    M["cornice"] = mat_paint("cornice", (0.2, 0.17, 0.14), 0.6)
    M["wt_wood"] = mat_wood("water_tower_wood", (0.3, 0.22, 0.15), 0.8, scale=0.2, coat=0.0)
    M["tree"] = mat_leaf("tree", (0.06, 0.13, 0.04))
    M["baseboard"] = M["trim"]
    return M


# ================================================================ 메인 빌드
def build_apartment(mode="day"):
    """세트 전체 생성. 반환 dict:
       objects: 이름→오브젝트, anchors: 이름→(x,y,z), cams: 이름→(loc, target, lens),
       rig: 움직이는 피벗(door_pivot, fridge_door_pivot, window_sash), mats: 재질"""
    sd = {"objects": {}, "anchors": {}, "cams": {}, "rig": {}, "lights": {}}
    M = _materials()
    sd["mats"] = M
    O, AN = sd["objects"], sd["anchors"]

    # ---- 바닥 (마루) — 월드 xy UV
    floor = box("floor", (2 * ROOM_X + 0.2, BACK_Y - FRONT_Y + 0.6, FLOOR_T),
                (0, (BACK_Y + FRONT_Y) / 2 + 0.1, -FLOOR_T / 2), M["planks"])
    world_uv(floor)
    O["floor"] = floor
    box("subfloor", (2 * ROOM_X + 2, BACK_Y - FRONT_Y + 2, 0.02), (0, (BACK_Y + FRONT_Y) / 2, -0.6), M["dirt"], 0, 1)

    # ---- 뒷벽 (벽돌) — 창 2개 구멍
    back = box("back_wall", (2 * ROOM_X + 2 * 0.25 + 8, WALL_T, 4.2),
               (0, BACK_Y + WALL_T / 2, 1.7), M["brick"])
    back.location = (0, 0, 0)
    for v in back.data.vertices:
        v.co += Vector((0, BACK_Y + WALL_T / 2, 1.7))
    O["back_wall"] = back
    wr = _window("winR", WIN_R["cx"], WIN_R["z0"], WIN_R["z1"], WIN_R["w"], M, None)
    wl = _window("winL", WIN_L["cx"], WIN_L["z0"], WIN_L["z1"], WIN_L["w"], M, None)
    _bool(back, wr["cutter"])
    _bool(back, wl["cutter"])
    sd["rig"]["window_sash"] = wr["sash"]
    sd["rig"]["window_sash_rest_z"] = wr["sash"].location.z
    sd["rig"]["window_sash_travel"] = wr["sash_h"] - 0.06
    O["window_sash"] = wr["sash"]
    AN["window"] = (WIN_R["cx"], BACK_Y + 0.07, WIN_R["z0"])          # 창턱 안쪽 위
    # 에어컨 창: 아래 새시를 에어컨 높이만큼 올린다
    wl["sash"].location.z += 0.36
    _ac_unit(M, WIN_L["cx"], WIN_L["z0"] + 0.005, BACK_Y + 0.1)
    AN["ac_unit"] = (WIN_L["cx"], BACK_Y - 0.17, WIN_L["z0"] + 0.18)

    # ---- 좌우벽 (회반죽 + 몰딩), 천장
    lw = box("left_wall", (0.15, BACK_Y - FRONT_Y, CEIL_Z + 0.1), (-ROOM_X - 0.075, (BACK_Y + FRONT_Y) / 2, (CEIL_Z + 0.1) / 2),
             M["plaster_teal"])
    rw = box("right_wall", (0.15, BACK_Y - FRONT_Y, CEIL_Z + 0.1), (ROOM_X + 0.075, (BACK_Y + FRONT_Y) / 2, (CEIL_Z + 0.1) / 2),
             M["plaster_cream"])
    O["left_wall"], O["right_wall"] = lw, rw
    door_cut = _door(M, sd)
    _bool(lw, door_cut)
    ceil = box("ceiling", (2 * ROOM_X, BACK_Y - FRONT_Y, 0.05), (0, (BACK_Y + FRONT_Y) / 2, CEIL_Z + 0.025), M["tin_ceiling"])
    O["ceiling"] = ceil
    # 걸레받이 / 크라운 몰딩
    L = BACK_Y - FRONT_Y
    for sx in (-1, 1):
        box("baseboard", (0.02, L, 0.14), (sx * (ROOM_X - 0.01), (BACK_Y + FRONT_Y) / 2, 0.07), M["trim"], 0.004, 2)
        box("crown", (0.07, L, 0.09), (sx * (ROOM_X - 0.035), (BACK_Y + FRONT_Y) / 2, CEIL_Z - 0.045), M["trim"], 0.01, 3)
    box("crown_back", (2 * ROOM_X, 0.07, 0.09), (0, BACK_Y - 0.035, CEIL_Z - 0.045), M["trim"], 0.01, 3)
    # 천장 조명 (돔) + 스팀 라이저 파이프 (구석)
    A.sphere("ceiling_dome", 0.17, M["mug"], (-0.2, 0.6, CEIL_Z - 0.02), scale=(1, 1, 0.45))
    cyl("riser_pipe", 0.025, CEIL_Z, (ROOM_X - 0.08, BACK_Y - 0.08, CEIL_Z / 2), M["radiator"], 16)

    # ---- 거실 가구
    couch = _couch(M, -1.0, 1.8, None)
    O["couch"] = couch
    AN["couch_seat"] = (-1.0, 1.72, 0.5)
    AN["couch_seat_left"] = (-1.45, 1.72, 0.48)
    AN["couch_seat_right"] = (-0.55, 1.72, 0.5)
    ct, coaster = _coffee_table(M, -1.0, 0.75)
    O["coffee_table"], O["coaster"] = ct, coaster
    AN["coffee_table"] = (-1.0, 0.75, 0.43)
    AN["coaster"] = (-0.75, 0.67, 0.438)
    rug = box("rug", (2.4, 1.7, 0.008), (-1.0, 0.95, 0.004), M["rug"], 0.002, 1)
    O["rug"] = rug
    ach, seat = _armchair(M, 2.05, 1.8, R(-28))
    O["armchair"] = ach
    AN["armchair"] = (2.05, 1.75, 0.5)
    _radiator(M, WIN_R["cx"], BACK_Y - 0.12)
    AN["radiator"] = (WIN_R["cx"], BACK_Y - 0.12, 0.66)
    fl, shade, bulb = _floor_lamp(M, -2.25, 2.05)
    O["floor_lamp"], O["lamp_shade"], O["lamp_bulb"] = fl, shade, bulb
    _plant_snake(M, (0.5, BACK_Y - 0.25, 0.0))
    _plant_fiddle(M, (-2.25, -1.45, 0.0))
    # 창턱 위 작은 화분 + 조약돌 하나 (복선)
    cyl("sill_pot", 0.05, 0.08, (WIN_R["cx"] - 0.3, BACK_Y + 0.05, WIN_R["z0"] + 0.04), M["terracotta"], 16, bev=0.004)
    A.sphere("sill_succulent", 0.045, M["leaf"], (WIN_R["cx"] - 0.3, BACK_Y + 0.05, WIN_R["z0"] + 0.1), scale=(1, 1, 0.6))
    # 포스터
    _poster("poster_coney", (0.1, BACK_Y - 0.02, 1.72), (0, 0, 0), 0.5, 0.7, M, "coney")
    _poster("poster_brooklyn", (-ROOM_X + 0.02, 1.95, 1.62), (0, 0, R(90)), 0.55, 0.75, M, "knicks")
    _poster("poster_jazz", (ROOM_X - 0.02, 1.85, 1.55), (0, 0, R(-90)), 0.42, 0.56, M, "jazz")
    # ---- 주방, 비상계단, 배경
    _kitchen(M, sd)
    _fire_escape(M, sd)
    _backdrop(M, sd)

    # ---- 앵커
    AN["floor_hole_spot"] = (0.45, 0.35, 0.0)
    AN["brick_wall_dig_spot"] = (0.1, BACK_Y, 0.22)
    AN["honey_mark"] = (0.4, 0.15, 0.0)
    AN["adele_mark"] = (-0.35, 0.05, 0.0)
    AN["set_center"] = (0.0, 0.8, 0.0)

    # ---- 카메라 (1080x1920 세로)
    sd["cams"] = {
        "wide": ((0.1, -2.0, 1.2), (-0.2, 1.4, 0.82), 22.0),
        "two_shot": ((-0.05, -2.4, 0.55), (-0.05, 0.0, 0.58), 38.0),
        "floor_hole": ((0.75, -0.75, 1.0), (0.45, 0.35, 0.05), 30.0),
        "door": ((-0.6, -1.7, 1.0), (-2.55, 0.55, 0.95), 24.0),
        "window": ((-0.35, -0.6, 0.95), (1.25, BACK_Y + 0.4, 1.05), 26.0),
        "fridge": ((0.6, -1.9, 0.85), (2.0, -0.85, 0.8), 28.0),
        "shelf": ((0.9, -0.9, 0.6), (2.45, 0.3, 1.55), 24.0),
        "armchair": ((0.5, -0.5, 0.75), (2.05, 1.85, 0.6), 30.0),
        "dig_wall": ((0.12, 0.7, 0.42), (0.1, BACK_Y, 0.34), 26.0),
        "couch": ((-0.9, -1.2, 0.85), (-1.0, 1.7, 0.6), 24.0),
    }
    _STATE["sd"] = sd
    light_set(mode)
    _render_defaults()
    return sd


# ================================================================ 조명
def _light(name, kind, loc, energy, color=(1, 1, 1), size=1.0, rot=(0, 0, 0), target=None, size_y=None,
           shadow_soft=None, cam_visible=False):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    d.color = color
    if kind == "AREA":
        d.size = size
        if size_y:
            d.shape = "RECTANGLE"
            d.size_y = size_y
    if kind in ("POINT", "SPOT") and shadow_soft is not None:
        d.shadow_soft_size = shadow_soft
    o = A.link(bpy.data.objects.new(name, d))
    o.location = loc
    if target is not None:
        dvec = Vector(target) - Vector(loc)
        o.rotation_euler = dvec.to_track_quat("-Z", "Y").to_euler()
    else:
        o.rotation_euler = rot
    o.visible_camera = cam_visible
    if kind == "AREA":
        # 창/천장 근처 면광이 유리·광택면에 하얀 판으로 비치지 않도록
        o.visible_glossy = False
        o.visible_transmission = False
    return o


def _world(mode):
    s = bpy.context.scene
    w = s.world or bpy.data.worlds.new("set_world")
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = _N(nt, "ShaderNodeOutputWorld")
    bg = _N(nt, "ShaderNodeBackground")
    _L(nt, bg.outputs[0], out.inputs[0])
    if mode == "day":
        sky = _N(nt, "ShaderNodeTexSky")
        for t in ("NISHITA", "MULTIPLE_SCATTERING", "SINGLE_SCATTERING"):
            try:
                sky.sky_type = t
                break
            except Exception:
                continue
        try:
            sky.sun_disc = False
        except Exception:
            pass
        sky.sun_elevation = R(38)
        sky.sun_rotation = R(160)
        _L(nt, sky.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = 0.12
    else:
        bg.inputs[0].default_value = (0.012, 0.02, 0.05, 1)
        bg.inputs[1].default_value = 1.0


def light_set(mode="day", sd=None):
    """'day': 따뜻한 시트콤 키/필 + 창으로 들어오는 햇빛(하늘 텍스처+썬).
       'night': 스탠드·주방 조명 + 창의 푸른 달빛, 맞은편 창문 불빛."""
    sd = sd or _STATE.get("sd")
    for o in list(sd["lights"].values()) if sd else []:
        try:
            bpy.data.objects.remove(o, do_unlink=True)
        except Exception:
            pass
    if sd is not None:
        sd["lights"] = {}
    Lg = sd["lights"] if sd is not None else {}
    _world(mode)
    M = sd["mats"] if sd else {}
    wx = WIN_R["cx"]
    if mode == "day":
        # 해: 창 뒤 높이서 방 안으로 (바닥에 창 모양 빛 웅덩이)
        Lg["sun"] = _light("sun", "SUN", (wx + 1.5, 8, 5.5), 1.6, (1.0, 0.9, 0.76), target=(0.3, 0.6, 0.0))
        Lg["sun"].data.angle = R(1.2)
        # 창의 하늘빛 (창 안쪽에 붙은 넓은 면광 — 포털 대용)
        for nm, cx, w in (("sky_fill_R", WIN_R["cx"], WIN_R["w"]), ("sky_fill_L", WIN_L["cx"], WIN_L["w"])):
            Lg[nm] = _light(nm, "AREA", (cx, BACK_Y + 0.25, 1.55), 45, (0.75, 0.85, 1.0), size=w, size_y=1.5,
                            target=(cx, -1.0, 0.6))
        # 시트콤 키/필/탑 (멀티캠 고키 조명, 따뜻한 텅스텐 톤)
        Lg["key"] = _light("key", "AREA", (-1.8, -2.3, 2.7), 150, (1.0, 0.82, 0.6), size=1.6, target=(-0.3, 1.0, 0.5))
        Lg["fill"] = _light("fill", "AREA", (2.0, -2.4, 2.2), 55, (1.0, 0.93, 0.84), size=2.0, target=(0.0, 1.0, 0.5))
        Lg["top"] = _light("top", "AREA", (0.0, 0.2, 2.45), 50, (1.0, 0.9, 0.76), size=2.4, size_y=2.0,
                           target=(0.0, 0.6, 0.0))
        Lg["rim"] = _light("rim", "AREA", (-1.2, 2.3, 2.7), 60, (1.0, 0.85, 0.65), size=1.0, target=(-0.6, 0.0, 0.3))
        Lg["kitchen"] = _light("kitchen_fill", "AREA", (1.5, -1.4, 2.6), 45, (1.0, 0.9, 0.78), size=1.0,
                               target=(2.4, -0.2, 1.0))
        Lg["hall"] = _light("hall", "POINT", (-ROOM_X - 0.9, 0.55, 2.4), 25, (1.0, 0.85, 0.6), shadow_soft=0.2)
        Lg["lamp"] = _light("lamp_bulb_light", "POINT", (-2.25, 2.05, 1.45), 25, (1.0, 0.68, 0.38), shadow_soft=0.05)
        lamp_on, win_on = 0.35, 0.0
    else:
        Lg["moon"] = _light("moon", "SUN", (wx, 6, 6), 0.5, (0.55, 0.68, 1.0), target=(0.2, 0.0, 0.0))
        Lg["moon"].data.angle = R(2.0)
        Lg["moon_win"] = _light("moon_fill", "AREA", (wx, BACK_Y + 0.25, 1.55), 35, (0.45, 0.6, 1.0), size=0.9,
                                size_y=1.5, target=(wx, -1.0, 0.5))
        Lg["moon_winL"] = _light("moon_fillL", "AREA", (WIN_L["cx"], BACK_Y + 0.25, 1.65), 15, (0.45, 0.6, 1.0),
                                 size=0.9, size_y=1.2, target=(WIN_L["cx"], -1.0, 0.5))
        Lg["lamp"] = _light("lamp_bulb_light", "POINT", (-2.25, 2.05, 1.45), 110, (1.0, 0.62, 0.32), shadow_soft=0.05)
        Lg["kitchen"] = _light("under_shelf", "AREA", (ROOM_X - 0.2, 0.25, 1.88), 30, (1.0, 0.78, 0.5), size=0.2,
                               size_y=1.1, target=(ROOM_X - 0.2, 0.25, 0.9))
        Lg["key"] = _light("key_night", "AREA", (-1.6, -2.3, 2.6), 22, (0.55, 0.65, 1.0), size=2.0, target=(-0.4, 1.0, 0.4))
        Lg["fill"] = _light("fill_night", "AREA", (1.8, -2.4, 2.0), 14, (1.0, 0.7, 0.45), size=1.5, target=(0.0, 1.0, 0.4))
        Lg["hall"] = _light("hall", "POINT", (-ROOM_X - 0.9, 0.55, 2.4), 15, (1.0, 0.8, 0.5), shadow_soft=0.2)
        lamp_on, win_on = 1.0, 3.0
    # 실물 조명 재질 연동
    if M:
        sh = M["lampshade"].node_tree.nodes.get("lamp_emit")
        if sh:
            sh.inputs["Strength"].default_value = 2.5 * lamp_on
        M["bulb"].node_tree.nodes["Emission"].inputs["Strength"].default_value = 30.0 * lamp_on
        for k, m in M.items():
            if k.startswith("facade"):
                n = m.node_tree.nodes.get("win_emit")
                if n:
                    n.outputs[0].default_value = win_on
    return Lg


# ================================================================ 마루 구멍
def make_floor_hole(scene_dict, loc=None, radius=0.3, seed=1):
    """허니가 마루를 뚫고 올라오는 구멍.
    - 바닥에 들쭉날쭉한 구멍(불리언) + 아래 흙 구덩이/장선
    - 구멍을 정확히 메우는 깨진 널 조각들을 '제자리'에 둔다 (처음엔 멀쩡한 바닥처럼 보임)
    반환: 널 조각 오브젝트 리스트 (각 조각 원점 = 조각 중심, 날려 보내기 애니메이션용).
    scene_dict['floor_hole'] 에 hole/pit/cutter/pieces 저장."""
    sd = scene_dict
    M = sd["mats"]
    loc = loc or sd["anchors"]["floor_hole_spot"]
    lx, ly = loc[0], loc[1]
    rnd = random.Random(seed)
    rx, ry = radius * 1.2, radius
    k0 = math.floor((ly - ry) / PLANK_W)
    k1 = math.floor((ly + ry) / PLANK_W)
    right, left, rows = [], [], []
    for k in range(k0, k1 + 1):
        ya, yb = k * PLANK_W, (k + 1) * PLANK_W
        yc = min(max((ya + yb) / 2, ly - ry * 0.97), ly + ry * 0.97)
        t = (yc - ly) / ry
        hw = rx * math.sqrt(max(0.0, 1 - t * t))
        if hw < 0.05:
            continue
        hw *= rnd.uniform(0.85, 1.1)
        # 각 행의 끝은 쪼개진 모양 (지그재그 4점)
        rz = [(lx + hw + rnd.uniform(-0.04, 0.04), ya + PLANK_W * f) for f in (0.0, 0.33, 0.66, 1.0)]
        lz = [(lx - hw + rnd.uniform(-0.04, 0.04), ya + PLANK_W * f) for f in (0.0, 0.33, 0.66, 1.0)]
        rows.append((ya, yb, lz, rz))
    # 행 경계에서 이웃 행과 같은 점을 쓰도록 정리 (구멍 외곽선이 한 다각형이 되게)
    outline = []
    for ya, yb, lz, rz in rows:
        outline += rz
    for ya, yb, lz, rz in reversed(rows):
        outline += list(reversed(lz))
    # 중복 점 제거
    clean = []
    for p in outline:
        if not clean or (abs(clean[-1][0] - p[0]) > 1e-5 or abs(clean[-1][1] - p[1]) > 1e-5):
            clean.append(p)
    cutter = _prism("floor_hole_cut", clean, -0.3, 0.1, [])
    floor = sd["objects"]["floor"]
    _bool(floor, cutter)
    # 조각: 행마다 1~2개, 가운데 쪼개짐
    pieces = []
    for idx, (ya, yb, lz, rz) in enumerate(rows):
        xl = min(p[0] for p in lz)
        xr = max(p[0] for p in rz)
        splits = [lz]
        if xr - xl > 0.26:
            xm = (xl + xr) / 2 + rnd.uniform(-0.06, 0.06)
            mid = [(xm + rnd.uniform(-0.05, 0.05), ya + PLANK_W * f) for f in (0.0, 0.25, 0.5, 0.75, 1.0)]
            splits.append(mid)
        splits.append(rz)
        for j in range(len(splits) - 1):
            a, b = splits[j], splits[j + 1]
            poly = list(b) + list(reversed(a))     # 오른쪽 위로, 왼쪽 아래로 (ccw)
            cx = sum(p[0] for p in poly) / len(poly)
            cy = sum(p[1] for p in poly) / len(poly)
            loc_poly = [(p[0] - cx, p[1] - cy) for p in poly]
            pc = _prism(f"floor_piece_{idx}_{j}", loc_poly, -FLOOR_T, -0.0004, [M["planks"]])
            pc.location = (cx, cy, 0)
            bpy.context.view_layer.update()
            # 텍스처가 바닥과 이어지도록 월드 UV 굽기
            world_uv(pc)
            bevel(pc, 0.0015, 1, 30)
            pieces.append(pc)
    # 구덩이: 안쪽을 보는 흙 상자 + 장선
    xs = [p[0] for p in clean]
    ys = [p[1] for p in clean]
    bx0, bx1, by0, by1 = min(xs) - 0.12, max(xs) + 0.12, min(ys) - 0.12, max(ys) + 0.12
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((bx1 - bx0, by1 - by0, 0.55)), verts=bm.verts)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > 0.9], context="FACES")
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    pit = _bm_to_obj("floor_hole_pit", bm, [M["dirt"]], ((bx0 + bx1) / 2, (by0 + by1) / 2, -FLOOR_T - 0.275))
    rubble = []
    for i in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0, 0.8) * rx
        rubble.append(A.sphere("hole_dirt", rnd.uniform(0.03, 0.07), M["dirt"],
                               (lx + r * math.cos(a), ly + r * math.sin(a) * ry / rx, -0.3 + rnd.uniform(-0.05, 0.1)),
                               scale=(1, 1, 0.6)))
    joists = []
    for sx in (-1, 1):
        joists.append(box("hole_joist", (0.05, by1 - by0 + 0.4, 0.22), (lx + sx * (rx + 0.08), ly, -FLOOR_T - 0.11),
                          M["walnut"], 0.003, 1))
    sd["floor_hole"] = dict(pieces=pieces, pit=pit, cutter=cutter, joists=joists, rubble=rubble, center=(lx, ly, 0.0),
                            outline=clean)
    sd["objects"]["floor_hole_pit"] = pit
    return pieces


def make_wall_hole(scene_dict, loc=None, radius=0.24, seed=2):
    """허니가 창 옆 벽돌 벽을 파는 구멍 (컷 18). 벽에 들쭉날쭉한 관통 구멍 +
    구멍 자리를 채우던 벽돌 조각(제자리, 떨어뜨리기용)을 반환."""
    sd = scene_dict
    M = sd["mats"]
    loc = loc or sd["anchors"]["brick_wall_dig_spot"]
    cx, cz = loc[0], max(loc[2], radius + 0.02)
    rnd = random.Random(seed)
    poly = _jagged_hole_outline(cx, cz, radius * 1.1, radius, rnd, 20, 0.05)
    cutter = _prism("wall_hole_cut", poly, BACK_Y - 0.1, BACK_Y + WALL_T + 0.1, [], axis="y")
    _bool(sd["objects"]["back_wall"], cutter)
    bricks = []
    bw, bh = 0.205, 0.068
    for r in range(int(math.floor((cz - radius) / bh)), int(math.ceil((cz + radius) / bh))):
        off = 0.5 * bw if r % 2 else 0.0
        for c in range(int(math.floor((cx - radius * 1.1 - off) / bw)), int(math.ceil((cx + radius * 1.1 - off) / bw))):
            bx = c * bw + off + bw / 2
            bz = r * bh + bh / 2
            if ((bx - cx) / (radius * 1.1)) ** 2 + ((bz - cz) / radius) ** 2 > 0.8:
                continue
            b = box("loose_brick", (bw - 0.012, 0.1, bh - 0.012), (bx, BACK_Y + 0.05, bz), M["brick"], 0.006, 2)
            bricks.append(b)
    sd["wall_hole"] = dict(cutter=cutter, bricks=bricks, center=(cx, BACK_Y, cz))
    return bricks


# ================================================================ 연기 보조
def open_door(sd, amt):
    """0=닫힘, 1=약 100도 열림 (방 안쪽으로)."""
    sd["rig"]["door_pivot"].rotation_euler.z = R(100) * amt


def open_fridge(sd, amt):
    sd["rig"]["fridge_door_pivot"].rotation_euler.z = -R(105) * amt


def open_window(sd, amt):
    s = sd["rig"]["window_sash"]
    s.location.z = sd["rig"]["window_sash_rest_z"] + sd["rig"]["window_sash_travel"] * amt


def make_camera(sd, key, name=None, dof=False, fstop=4.0, set_active=True):
    loc, target, lens = sd["cams"][key]
    cd = bpy.data.cameras.new(name or f"cam_{key}")
    cd.lens = lens
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36.0   # 세로 프레임 높이 = 36mm (렌즈 mm 감각은 풀프레임 가로 기준과 같다)
    cd.clip_start = 0.02
    cd.clip_end = 200
    cam = A.link(bpy.data.objects.new(name or f"cam_{key}", cd))
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if dof:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = d.length
    if set_active:
        bpy.context.scene.camera = cam
    return cam


def _render_defaults():
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.render.use_persistent_data = False
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = True
    s.cycles.max_bounces = 6
    s.cycles.diffuse_bounces = 3
    s.cycles.glossy_bounces = 2
    s.cycles.transmission_bounces = 4
    s.cycles.transparent_max_bounces = 8
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.cycles.sample_clamp_indirect = 8.0
    s.render.resolution_x = 1080
    s.render.resolution_y = 1920
    s.view_settings.view_transform = "AgX"
    s.view_settings.exposure = -0.6
    try:
        s.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
