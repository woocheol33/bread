"""EP2 "The Porch Pirate" 에셋: 브라운스톤 현관 계단(stoop) + 1층 복도 세트, 택배 상자, 싸구려 보안 카메라,
그리고 범인 — 동부상자거북(Eastern box turtle).

    import assets_ep2 as E
    sd = E.build_ep2_set("day"|"night")           # 세트 + 조명. sd: objects/anchors/cams/rig/lights/mats
    t  = E.build_turtle(loc, turn)                 # 거북 리그 (Turtle)
    E.turtle_neck(t, 0..1); E.turtle_close(t, 0..1); E.turtle_blink(t, 0..1); E.turtle_mouth(t, 0..1)
    E.key_turtle(t, frame)
    pkg = E.make_package("box", (w,d,h), loc, kind="kraft"|"pebbles"|"fragile", turn=0)  # root empty
    cam = E.build_security_camera(loc, yaw, tilt)  # dict root/pan/tilt/lens/led_mat/pov
    S.make_camera(sd, "stoop_wide") 로 카메라 생성 (set_apartment.make_camera 와 같은 sd["cams"] 포맷).

좌표: 건물 정면 = y 0 평면, 거리(카메라) 쪽 = -Y, 복도 = +Y. 현관 층계참(landing) 높이 Z_LAND = 1.08m.
단위 미터(실제 크기). 테스트:  python assets_ep2.py -- [mode=day] [pct=30] [samples=20] [fur=0.3] [cams=test,turtle]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import animals as A  # noqa: E402
import set_apartment as S  # noqa: E402  (헬퍼·재질만 읽어 쓴다; 수정하지 않음)

R = math.radians
_N, _L, _math, _ramp, _mix, _noise, _bump, _coords = S._N, S._L, S._math, S._ramp, S._mix, S._noise, S._bump, S._coords

RISE, TREAD, NSTEP = 0.18, 0.30, 6
Z_LAND = RISE * NSTEP            # 1.08
LAND_D = 1.3                     # 층계참 깊이 (y -1.3 .. 0)
STOOP_W = 1.9                    # 계단 폭 (x ±0.95)
Y_BOTTOM = -LAND_D - (NSTEP - 1) * TREAD   # 맨 아래 계단 앞 모서리 -2.8
WALL_T = 0.45                    # 정면 벽 두께
HALL_X = 1.1
HALL_Y1 = 6.0
FONT_LAT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_KO = "/usr/share/fonts/truetype/nanum/NanumSquareB.ttf"


# ================================================================ 기하 헬퍼
def _prism_x(name, poly_yz, x0, x1, mat, bev=0.0, parent=None):
    """yz 평면 다각형을 x0→x1 로 돌출."""
    bm = bmesh.new()
    vs = [bm.verts.new((x0, y, z)) for y, z in poly_yz]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    moved = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(x1 - x0, 0, 0), verts=moved)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = S._bm_to_obj(name, bm, [mat], parent=parent)
    if bev:
        S.bevel(ob, bev, 2)
    return ob


def wall_with_holes(name, x0, x1, z0, z1, y0, y1, holes, mat, axis="y"):
    """직사각 벽(두께 y0..y1)을 구멍(x0,x1,z0,z1 리스트)을 피해 격자 셀 박스로 만든다 (불리언 없이)."""
    xs = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]})
    zs = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]})
    bm = bmesh.new()
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(h[0] < cx < h[1] and h[2] < cz < h[3] for h in holes):
                continue
            sx, sz = xs[i + 1] - xs[i], zs[j + 1] - zs[j]
            m = Matrix.Translation((cx, (y0 + y1) / 2, cz)) @ Matrix.Diagonal((sx, y1 - y0, sz, 1))
            bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    # 셀 사이 내부 면 제거 (같은 위치 면 쌍)
    seen = {}
    for f in bm.faces:
        key = tuple(sorted((round(v.co.x, 4), round(v.co.y, 4), round(v.co.z, 4)) for v in f.verts))
        seen.setdefault(key, []).append(f)
    bmesh.ops.delete(bm, geom=[f for fl in seen.values() if len(fl) > 1 for f in fl], context="FACES_ONLY")
    if axis == "x":   # 옆벽: x↔y 교환
        for v in bm.verts:
            v.co.x, v.co.y = v.co.y, v.co.x
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    return S._bm_to_obj(name, bm, [mat])


def _rods(name, segs, r, mat, seg=8, parent=None):
    """여러 원기둥(p0,p1)을 한 메시로."""
    bm = bmesh.new()
    for p0, p1 in segs:
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        q = d.normalized().to_track_quat("Z", "Y")
        m = Matrix.Translation((p0 + p1) / 2) @ q.to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length, matrix=m)
    ob = S._bm_to_obj(name, bm, [mat], parent=parent, smooth=True)
    return ob


def _normalize(ob, dims, anchor="center"):
    """메타볼 결과 메시를 원하는 바운딩 치수로 맞추고 중심을 원점에."""
    vs = ob.data.vertices
    lo = Vector((min(v.co[i] for v in vs) for i in range(3)))
    hi = Vector((max(v.co[i] for v in vs) for i in range(3)))
    c = (lo + hi) / 2
    sc = Vector((dims[i] / max(1e-6, hi[i] - lo[i]) for i in range(3)))
    for v in vs:
        v.co = Vector(((v.co[i] - c[i]) * sc[i] for i in range(3)))
    ob.data.update()
    return ob


# ================================================================ 재질
def _world_pos(nt, scale=None):
    g = _N(nt, "ShaderNodeNewGeometry")
    src = g.outputs["Position"]
    if scale:
        mp = _N(nt, "ShaderNodeMapping")
        mp.inputs["Scale"].default_value = scale
        _L(nt, src, mp.inputs["Vector"])
        src = mp.outputs[0]
    return src


def mat_brownstone(name="brownstone", tone=(0.15, 0.07, 0.04), grime=True):
    """브라운스톤(갈색 사암): 얼룩덜룩한 색, 풍화로 패인 자국, 아래쪽 때. 월드 좌표라 조각 간 이어진다."""
    m, nt, b = S._mat(name)
    v = _world_pos(nt)
    big = _noise(nt, v, 2.2, 6.0, 0.62)
    mid = _noise(nt, v, 14.0, 8.0, 0.6)
    fine = _noise(nt, v, 160.0, 5.0, 0.7)
    t = tone
    col = _ramp(nt, big.outputs["Fac"], [(0.3, tuple(x * 0.72 for x in t)), (0.5, t), (0.72, (t[0] * 1.25, t[1] * 1.2, t[2] * 1.12))]).outputs[0]
    mc = _ramp(nt, mid.outputs["Fac"], [(0.35, (0.82, 0.8, 0.8)), (0.65, (1.08, 1.06, 1.04))])
    col = _mix(nt, 1.0, col, mc.outputs[0], "MULTIPLY")
    fc = _ramp(nt, fine.outputs["Fac"], [(0.3, (0.8, 0.8, 0.8)), (0.7, (1.1, 1.1, 1.1))])
    col = _mix(nt, 1.0, col, fc.outputs[0], "MULTIPLY")
    # 풍화 구멍
    vor = _N(nt, "ShaderNodeTexVoronoi", inp={"Scale": 45.0, "Randomness": 1.0})
    _L(nt, v, vor.inputs["Vector"])
    pit = _ramp(nt, vor.outputs["Distance"], [(0.0, (1, 1, 1)), (0.12, (0, 0, 0))])
    pmask = _ramp(nt, mid.outputs["Fac"], [(0.55, (0, 0, 0)), (0.7, (1, 1, 1))])
    pits = _math(nt, "MULTIPLY", pit.outputs[0], pmask.outputs[0])
    col = _mix(nt, _math(nt, "MULTIPLY", pits, 0.5), col, (0.06, 0.03, 0.02))
    if grime:
        sep = _N(nt, "ShaderNodeSeparateXYZ")
        _L(nt, v, sep.inputs[0])
        zz = _math(nt, "ADD", sep.outputs["Z"], _math(nt, "MULTIPLY", big.outputs["Fac"], 0.35))
        gm = _ramp(nt, zz, [(0.0, (0.55, 0.55, 0.55)), (0.55, (1, 1, 1))])
        col = _mix(nt, 1.0, col, gm.outputs[0], "MULTIPLY")
    _L(nt, col, b.inputs["Base Color"])
    rr = _ramp(nt, fine.outputs["Fac"], [(0.2, (0.72,) * 3), (0.8, (0.92,) * 3)])
    _L(nt, rr.outputs[0], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.3
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", fine.outputs["Fac"], 0.5), _math(nt, "MULTIPLY", pits, -0.8))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", mid.outputs["Fac"], 0.4))
    _bump(nt, h, 0.5, 0.004, b)
    return m


def mat_concrete(name="sidewalk", tile=1.5):
    m, nt, b = S._mat(name)
    v = _world_pos(nt)
    br = _N(nt, "ShaderNodeTexBrick", offset=0.0, inp={"Color1": (0.44, 0.43, 0.41, 1), "Color2": (0.5, 0.49, 0.47, 1),
            "Mortar": (0.12, 0.12, 0.115, 1), "Scale": 1.0, "Mortar Size": 0.006, "Mortar Smooth": 0.3,
            "Brick Width": tile, "Row Height": tile})
    _L(nt, v, br.inputs["Vector"])
    n1 = _noise(nt, v, 3.0, 8.0, 0.65)
    n2 = _noise(nt, v, 220.0, 4.0, 0.6)
    st = _ramp(nt, n1.outputs["Fac"], [(0.38, (0.68, 0.66, 0.64)), (0.6, (1.04, 1.03, 1.02))])
    col = _mix(nt, 1.0, br.outputs["Color"], st.outputs[0], "MULTIPLY")
    gum = _ramp(nt, n2.outputs["Fac"], [(0.74, (1, 1, 1)), (0.78, (0.45, 0.44, 0.43))])
    col = _mix(nt, 1.0, col, gum.outputs[0], "MULTIPLY")
    _L(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.88
    h = _math(nt, "ADD", br.outputs["Fac"], _math(nt, "MULTIPLY", n2.outputs["Fac"], 0.3))
    _bump(nt, _math(nt, "SUBTRACT", 1.0, h), 0.6, 0.004, b)
    return m


def mat_asphalt(name="asphalt"):
    m, nt, b = S._mat(name)
    v = _world_pos(nt)
    n1 = _noise(nt, v, 300.0, 4.0, 0.7)
    n2 = _noise(nt, v, 1.5, 6.0, 0.6)
    c = _ramp(nt, n1.outputs["Fac"], [(0.3, (0.03, 0.03, 0.032)), (0.7, (0.09, 0.088, 0.085))]).outputs[0]
    c2 = _ramp(nt, n2.outputs["Fac"], [(0.4, (0.7, 0.7, 0.7)), (0.6, (1.1, 1.1, 1.1))])
    _L(nt, _mix(nt, 1.0, c, c2.outputs[0], "MULTIPLY"), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    _bump(nt, n1.outputs["Fac"], 0.5, 0.003, b)
    return m


def mat_cardboard(name="cardboard", base=(0.42, 0.27, 0.14), ink=None, band=None):
    """크라프트 골판지: 섬유 얼룩 + 골 방향 미세 범프 + 모서리 손때. band=(z0 비율, 색) 이면 인쇄 띠."""
    m, nt, b = S._mat(name)
    v = _coords(nt, "Object")
    n1 = _noise(nt, v, 9.0, 6.0, 0.6)
    n2 = _noise(nt, v, 140.0, 4.0, 0.55)
    col = _ramp(nt, n1.outputs["Fac"], [(0.3, tuple(x * 0.82 for x in base)), (0.7, tuple(min(1, x * 1.1) for x in base))]).outputs[0]
    fc = _ramp(nt, n2.outputs["Fac"], [(0.3, (0.9, 0.9, 0.9)), (0.7, (1.05, 1.05, 1.05))])
    col = _mix(nt, 1.0, col, fc.outputs[0], "MULTIPLY")
    if band:
        gen = _coords(nt, "Generated")
        sep = _N(nt, "ShaderNodeSeparateXYZ")
        _L(nt, gen, sep.inputs[0])
        bm_ = _ramp(nt, sep.outputs["Z"], [(band[0] - 0.005, (0, 0, 0)), (band[0], (1, 1, 1))])
        col = _mix(nt, bm_.outputs[0], col, band[1])
    # 얼룩·물자국
    n3 = _noise(nt, v, 3.0, 8.0, 0.7)
    wm = _ramp(nt, n3.outputs["Fac"], [(0.66, (1, 1, 1)), (0.72, (0.78, 0.74, 0.7))])
    col = _mix(nt, 1.0, col, wm.outputs[0], "MULTIPLY")
    _L(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.86
    b.inputs["Sheen Weight"].default_value = 0.15
    wave = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", inp={"Scale": 90.0, "Distortion": 0.4})
    _L(nt, v, wave.inputs["Vector"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", wave.outputs["Fac"], 0.15), n2.outputs["Fac"])
    _bump(nt, h, 0.18, 0.0015, b)
    return m


def mat_label(name="label"):
    """흰 배송 라벨 + 바코드 띠 (라벨 로컬 y<-0.03 영역)."""
    m, nt, b = S._mat(name)
    v = _coords(nt, "Object")
    sep = _N(nt, "ShaderNodeSeparateXYZ")
    _L(nt, v, sep.inputs[0])
    mp = _N(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (160.0, 1, 1)
    _L(nt, v, mp.inputs["Vector"])
    nn = _noise(nt, mp.outputs[0], 1.3, 0.0, 0.5)
    stripes = _ramp(nt, nn.outputs["Fac"], [(0.49, (0, 0, 0)), (0.5, (1, 1, 1))])
    absx = _math(nt, "ABSOLUTE", sep.outputs["X"])
    inband = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", sep.outputs["Y"], -0.022),
                                         _math(nt, "GREATER_THAN", sep.outputs["Y"], -0.042)),
                   _math(nt, "LESS_THAN", absx, 0.035))
    bar = _math(nt, "MULTIPLY", inband, stripes.outputs[0])
    col = _mix(nt, bar, (0.86, 0.85, 0.82), (0.02, 0.02, 0.02))
    _L(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35
    return m


def mat_plastic(name, color, rough=0.4, dust=0.0):
    m, nt, b = S._mat(name)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if dust:
        g = _N(nt, "ShaderNodeNewGeometry")
        sep = _N(nt, "ShaderNodeSeparateXYZ")
        _L(nt, g.outputs["Normal"], sep.inputs[0])
        n = _noise(nt, _coords(nt, "Object"), 80.0, 6.0, 0.65)
        dm = _math(nt, "MULTIPLY", _ramp(nt, sep.outputs["Z"], [(0.2, (0, 0, 0)), (0.8, (1, 1, 1))]).outputs[0],
                   _ramp(nt, n.outputs["Fac"], [(0.3, (dust * 0.3,) * 3), (0.7, (dust,) * 3)]).outputs[0])
        _L(nt, _mix(nt, dm, color, (0.33, 0.3, 0.26)), b.inputs["Base Color"])
        _L(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", dm, 0.5), rough), b.inputs["Roughness"])
    return m


def mat_tile_floor(name="hall_tile"):
    """흑백 대리석 체커 바닥 + 줄눈."""
    m, nt, b = S._mat(name)
    v = _world_pos(nt)
    mp = _N(nt, "ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, R(45))
    _L(nt, v, mp.inputs["Vector"])
    ch = _N(nt, "ShaderNodeTexChecker", inp={"Scale": 1.0 / 0.21, "Color1": (0.02, 0.02, 0.022, 1), "Color2": (0.72, 0.7, 0.66, 1)})
    _L(nt, mp.outputs[0], ch.inputs["Vector"])
    br = _N(nt, "ShaderNodeTexBrick", offset=0.0, inp={"Color1": (1, 1, 1, 1), "Color2": (1, 1, 1, 1), "Mortar": (0.35, 0.34, 0.32, 1),
            "Scale": 1.0, "Mortar Size": 0.0025, "Brick Width": 0.2 * 2 ** 0.5 / 2 * 1.0, "Row Height": 0.2 * 2 ** 0.5 / 2})
    _L(nt, mp.outputs[0], br.inputs["Vector"])
    vn = _noise(nt, v, 12.0, 10.0, 0.7, dist=3.0)
    marb = _ramp(nt, vn.outputs["Fac"], [(0.45, (0.8, 0.8, 0.8)), (0.5, (1.05, 1.05, 1.05)), (0.55, (0.85, 0.85, 0.85))])
    col = _mix(nt, 1.0, ch.outputs["Color"], marb.outputs[0], "MULTIPLY")
    col = _mix(nt, 1.0, col, br.outputs["Color"], "MULTIPLY")
    _L(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.22
    b.inputs["Coat Weight"].default_value = 0.2
    _bump(nt, br.outputs["Fac"], 0.3, 0.002, b)
    return m


def mat_shell():
    """상자거북 등딱지: 짙은 갈색 바탕 + 인갑마다 중심에서 퍼지는 주황·노랑 방사 무늬 + 인갑 경계 홈 + 성장선."""
    m, nt, b = S._mat("turtle_carapace")
    at = _N(nt, "ShaderNodeAttribute", attribute_name="scute_uv")
    ae = _N(nt, "ShaderNodeAttribute", attribute_name="scute_edge")
    ar = _N(nt, "ShaderNodeAttribute", attribute_name="scute_rand")
    sep = _N(nt, "ShaderNodeSeparateXYZ")
    _L(nt, at.outputs["Vector"], sep.inputs[0])
    u, vv, r = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]
    rnd = ar.outputs["Fac"]
    v = _coords(nt, "Object")
    nz = _noise(nt, v, 70.0, 5.0, 0.6)
    nz2 = _noise(nt, v, 260.0, 4.0, 0.6)
    ang = _math(nt, "ARCTAN2", vv, u)
    freq = _math(nt, "ADD", _math(nt, "MULTIPLY", rnd, 5.0), 10.0)
    ph = _math(nt, "ADD", _math(nt, "MULTIPLY", ang, freq), _math(nt, "MULTIPLY", nz.outputs["Fac"], 9.0))
    ph = _math(nt, "ADD", ph, _math(nt, "MULTIPLY", rnd, 17.0))
    ray = _math(nt, "MULTIPLY", _math(nt, "ADD", _math(nt, "SINE", ph), 1.0), 0.5)
    ray = _ramp(nt, ray, [(0.7, (0, 0, 0)), (0.86, (1, 1, 1))]).outputs[0]
    brk = _noise(nt, v, 160.0, 4.0, 0.7)
    ray = _math(nt, "MULTIPLY", ray, _ramp(nt, brk.outputs["Fac"], [(0.38, (0, 0, 0)), (0.5, (1, 1, 1))]).outputs[0])
    spk = _ramp(nt, _noise(nt, v, 420.0, 2.0, 0.5).outputs["Fac"], [(0.68, (0, 0, 0)), (0.72, (0.8, 0.8, 0.8))]).outputs[0]
    ray = _math(nt, "MAXIMUM", ray, spk)
    rmask = _ramp(nt, r, [(0.12, (0, 0, 0)), (0.3, (1, 1, 1)), (0.95, (0.8, 0.8, 0.8)), (1.15, (0.2, 0.2, 0.2))]).outputs[0]
    ray = _math(nt, "MULTIPLY", ray, rmask)
    # 중심 반점(areola)
    blot = _ramp(nt, _math(nt, "ADD", r, _math(nt, "MULTIPLY", nz.outputs["Fac"], 0.25)),
                 [(0.16, (1, 1, 1)), (0.24, (0, 0, 0))]).outputs[0]
    ymask = _math(nt, "MAXIMUM", ray, _math(nt, "MULTIPLY", blot, 0.75))
    # 노랑~주황 변주
    yc = _ramp(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", rnd, 0.6), _math(nt, "MULTIPLY", nz2.outputs["Fac"], 0.4)),
               [(0.25, (0.45, 0.17, 0.02)), (0.75, (0.62, 0.4, 0.07))]).outputs[0]
    dark = _ramp(nt, nz.outputs["Fac"], [(0.3, (0.018, 0.012, 0.007)), (0.7, (0.05, 0.032, 0.016))]).outputs[0]
    col = _mix(nt, ymask, dark, yc)
    # 성장선(나이테)
    ann = _math(nt, "MULTIPLY", _math(nt, "ADD", _math(nt, "SINE", _math(nt, "MULTIPLY", r, 38.0)), 1.0), 0.5)
    annc = _ramp(nt, ann, [(0.0, (0.82, 0.82, 0.82)), (1.0, (1.04, 1.04, 1.04))])
    col = _mix(nt, 1.0, col, annc.outputs[0], "MULTIPLY")
    seam = _ramp(nt, ae.outputs["Fac"], [(0.0, (0, 0, 0)), (0.28, (1, 1, 1))]).outputs[0]
    col = _mix(nt, 1.0, col, _mix(nt, seam, (0.35, 0.33, 0.3), (1, 1, 1)), "MULTIPLY")
    # 흙먼지
    dm = _ramp(nt, _noise(nt, v, 18.0, 6.0, 0.7).outputs["Fac"], [(0.6, (0, 0, 0)), (0.75, (0.5, 0.5, 0.5))]).outputs[0]
    col = _mix(nt, dm, col, (0.2, 0.16, 0.11))
    _L(nt, col, b.inputs["Base Color"])
    rr = _ramp(nt, dm, [(0.0, (0.36,) * 3), (1.0, (0.7,) * 3)])
    _L(nt, rr.outputs[0], b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.25
    b.inputs["Coat Roughness"].default_value = 0.35
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", seam, 1.0), _math(nt, "MULTIPLY", ann, 0.12))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", nz2.outputs["Fac"], 0.25))
    _bump(nt, h, 0.7, 0.0012, b)
    return m


def mat_plastron():
    m, nt, b = S._mat("turtle_plastron")
    v = _coords(nt, "Object")
    sep = _N(nt, "ShaderNodeSeparateXYZ")
    _L(nt, v, sep.inputs[0])
    n1 = _noise(nt, v, 60.0, 6.0, 0.65)
    blot = _ramp(nt, n1.outputs["Fac"], [(0.5, (0, 0, 0)), (0.62, (1, 1, 1))]).outputs[0]
    col = _mix(nt, blot, (0.32, 0.22, 0.08), (0.05, 0.032, 0.015))
    mid = _ramp(nt, _math(nt, "ABSOLUTE", sep.outputs["X"]), [(0.0, (0, 0, 0)), (0.0012, (1, 1, 1))]).outputs[0]
    tr = _math(nt, "ABSOLUTE", _math(nt, "SINE", _math(nt, "MULTIPLY", sep.outputs["Y"], math.pi / 0.026)))
    trm = _ramp(nt, tr, [(0.0, (0, 0, 0)), (0.08, (1, 1, 1))]).outputs[0]
    seam = _math(nt, "MULTIPLY", mid, trm)
    col = _mix(nt, 1.0, col, _mix(nt, seam, (0.3, 0.28, 0.25), (1, 1, 1)), "MULTIPLY")
    _L(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    _bump(nt, seam, 0.5, 0.001, b)
    return m


def mat_turtle_skin(name="turtle_skin", spots=0.5):
    """어두운 갈색 비늘 피부 + 주황·노랑 반점 (수컷)."""
    m, nt, b = S._mat(name)
    v = _coords(nt, "Object")
    vor = _N(nt, "ShaderNodeTexVoronoi", inp={"Scale": 420.0, "Randomness": 0.9})
    _L(nt, v, vor.inputs["Vector"])
    sp = _noise(nt, v, 230.0, 3.0, 0.5)
    thr = 0.72 - 0.1 * spots
    sm = _ramp(nt, sp.outputs["Fac"], [(thr, (0, 0, 0)), (thr + 0.04, (1, 1, 1))]).outputs[0]
    base = _ramp(nt, _noise(nt, v, 40.0, 4.0, 0.6).outputs["Fac"], [(0.3, (0.03, 0.022, 0.014)), (0.7, (0.07, 0.048, 0.028))]).outputs[0]
    col = _mix(nt, sm, base, (0.6, 0.24, 0.04))
    sc = _ramp(nt, vor.outputs["Distance"], [(0.0, (1.05, 1.05, 1.05)), (0.5, (0.75, 0.75, 0.75))])
    col = _mix(nt, 1.0, col, sc.outputs[0], "MULTIPLY")
    _L(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.48
    b.inputs["Subsurface Weight"].default_value = 0.06
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.4, 0.2)
    b.inputs["Subsurface Scale"].default_value = 0.002
    _bump(nt, _math(nt, "SUBTRACT", 1.0, vor.outputs["Distance"]), 0.45, 0.0007, b)
    return m


def mat_turtle_eye():
    """빨간 홍채(수컷 동부상자거북) + 검은 동공. 로컬 -Y 가 시선."""
    m, nt, b = S._mat("turtle_eye")
    v = _coords(nt, "Object")
    sep = _N(nt, "ShaderNodeSeparateXYZ")
    _L(nt, v, sep.inputs[0])
    f = _math(nt, "MULTIPLY", sep.outputs["Y"], -1.0 / 0.0045)
    n = _noise(nt, v, 900.0, 3.0, 0.6)
    iris = _ramp(nt, n.outputs["Fac"], [(0.3, (0.38, 0.02, 0.01)), (0.7, (0.75, 0.08, 0.02))]).outputs[0]
    col = _mix(nt, _ramp(nt, f, [(0.5, (0, 0, 0)), (0.6, (1, 1, 1))]).outputs[0], (0.02, 0.012, 0.008), iris)
    col = _mix(nt, _ramp(nt, f, [(0.9, (0, 0, 0)), (0.93, (1, 1, 1))]).outputs[0], col, (0.003, 0.003, 0.003))
    _L(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.02
    return m


def mat_horn(name="turtle_beak"):
    m, nt, b = S._mat(name)
    v = _coords(nt, "Object")
    n = _noise(nt, v, 300.0, 4.0, 0.6)
    c = _ramp(nt, n.outputs["Fac"], [(0.3, (0.07, 0.055, 0.035)), (0.7, (0.16, 0.12, 0.07))]).outputs[0]
    _L(nt, c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Coat Weight"].default_value = 0.1
    _bump(nt, n.outputs["Fac"], 0.2, 0.0005, b)
    return m


# ================================================================ 택배 상자
def make_package(name, size, loc, kind="kraft", turn=0.0, label=True, mats=None, parent=None, seed=0):
    """택배 상자. 반환: 루트 empty (바닥 중심). kind: kraft / pebbles('남극산 프리미엄 조약돌') / fragile / mailer.
    루트 자식: box, 테이프, 라벨, 글자. 들어 옮기기/쌓기는 루트만 움직이면 된다."""
    mats = mats or _pkg_mats()
    w, d, h = size
    root = A.empty(f"pkg_{name}", loc, parent, rot=(0, 0, turn))
    rnd = random.Random(seed)
    base = {"kraft": mats["kraft"], "fragile": mats["kraft2"], "mailer": mats["mailer"], "pebbles": mats["pebble_box"]}[kind]
    bx = S.box(f"pkg_{name}_box", size, (0, 0, h / 2), base, bev=min(0.006, h * 0.08), seg=2, parent=root, cuts=2,
               sag=0.004 * rnd.random())
    # 테이프: 위 가운데 띠 + 양 끝 면으로 내려옴
    tw = 0.048
    tape = mats["tape"] if kind != "pebbles" else mats["tape_blue"]
    S.box(f"pkg_{name}_tape", (tw, d + 0.002, 0.0006), (0, 0, h + 0.0003), tape, parent=root)
    for sy in (-1, 1):
        S.box(f"pkg_{name}_tape_end", (tw, 0.0006, 0.07), (0, sy * (d / 2 + 0.0003), h - 0.035), tape, parent=root)
    if kind != "mailer":
        S.box(f"pkg_{name}_seam", (0.0015, d - 0.004, 0.0004), (0, 0, h + 0.0008), mats["seam"], parent=root)
    if label:
        lx = -w * 0.22 if w > 0.25 else 0
        lab = S.box(f"pkg_{name}_label", (0.1, 0.14, 0.0005), (lx, rnd.uniform(-0.03, 0.03), h + 0.0009),
                    mats["label"], parent=root, rot=(0, 0, R(90 if w > d else 0) + rnd.uniform(-0.1, 0.1)))
        S.text(f"pkg_{name}_addr", "HONEY & ADELE\nAPT 3A\nBROOKLYN NY 11217", 0.0085, (0, 0.025, 0.0004),
               mats["ink"], rot=(0, 0, 0), font=FONT_LAT, extrude=0.0, parent=lab)
    if kind == "fragile":
        st = S.box(f"pkg_{name}_sticker", (0.12, 0.0006, 0.06), (w * 0.15, -d / 2 - 0.0004, h * 0.55), mats["red"], parent=root)
        S.text("fragile_txt", "FRAGILE", 0.022, (0, -0.0005, 0.004), mats["white_ink"], font=FONT_LAT, extrude=0.0, parent=st)
        S.text("fragile_txt2", "HANDLE WITH CARE", 0.008, (0, -0.0005, -0.017), mats["white_ink"], font=FONT_LAT, extrude=0.0, parent=st)
    if kind == "pebbles":
        # 정면(-Y) 인쇄: 남색 영문 + 한글 + 펭귄 마크 / 윗면 로고
        fy = -d / 2 - 0.0004
        S.text("pebble_en1", "ANTARCTIC", 0.032, (0, fy, h * 0.74), mats["navy"], font=FONT_LAT, extrude=0.0, parent=root)
        S.text("pebble_en2", "PREMIUM PEBBLES", 0.022, (0, fy, h * 0.58), mats["navy"], font=FONT_LAT, extrude=0.0, parent=root)
        S.text("pebble_ko", "남극산 프리미엄 조약돌", 0.021, (0, fy, h * 0.43), mats["navy"], font=FONT_KO, extrude=0.0, parent=root)
        S.text("pebble_kg", "NET WT 2.5 kg  ·  HAND-PICKED", 0.0095, (0, fy, h * 0.3), mats["navy"], font=FONT_LAT, extrude=0.0, parent=root)
        # 펭귄 심볼 (작은 원 두 개 + 배)
        for i, (zz, rr) in enumerate(((h * 0.17, 0.018), (h * 0.17 + 0.024, 0.011))):
            A.sphere(f"pebble_logo{i}", rr, mats["navy"], (-w * 0.32, fy + 0.0003, zz), root, scale=(1, 0.02, 1.2), seg=20)
        A.sphere("pebble_logo_belly", 0.012, mats["white_ink"], (-w * 0.32, fy - 0.0002, h * 0.165), root, scale=(0.8, 0.02, 1.1), seg=20)
        for k in range(5):   # 조약돌 그림
            A.sphere(f"pebble_dot{k}", 0.007 + 0.002 * (k % 2), mats["navy"],
                     (w * 0.18 + k * 0.022, fy + 0.0002, h * 0.15 + 0.004 * (k % 3)), root, scale=(1.2, 0.02, 0.8), seg=16)
        S.text("pebble_top", "ANTARCTIC PREMIUM PEBBLES", 0.016, (w * 0.12, 0.0, h + 0.0009), mats["navy"],
               rot=(0, 0, R(90)), font=FONT_LAT, extrude=0.0, parent=root)
        S.text("pebble_side", "THIS SIDE UP  ↑↑", 0.014, (w / 2 + 0.0004, 0, h * 0.7), mats["navy"],
               rot=(R(90), 0, R(90)), font=FONT_LAT, extrude=0.0, parent=root)
    root["kind"] = kind
    root["size"] = list(size)
    return root


_PKG = {}


def _pkg_mats():
    if _PKG and all(m.name in bpy.data.materials for m in _PKG.values()):
        return _PKG
    _PKG.update({
        "kraft": mat_cardboard("cardboard_kraft"),
        "kraft2": mat_cardboard("cardboard_light", (0.52, 0.36, 0.2)),
        "mailer": mat_cardboard("mailer_white", (0.7, 0.68, 0.63)),
        "pebble_box": mat_cardboard("pebble_box", (0.66, 0.72, 0.76), band=(0.86, (0.12, 0.22, 0.42))),
        "tape": A.principled("packing_tape", (0.55, 0.38, 0.18), rough=0.18, coat=0.3),
        "tape_blue": A.principled("packing_tape_blue", (0.08, 0.2, 0.5), rough=0.2, coat=0.3),
        "seam": A.principled("box_seam", (0.08, 0.05, 0.03), rough=0.9),
        "label": mat_label(),
        "ink": A.principled("ink_black", (0.015, 0.015, 0.015), rough=0.5),
        "navy": A.principled("ink_navy", (0.025, 0.05, 0.16), rough=0.55),
        "white_ink": A.principled("ink_white", (0.85, 0.85, 0.82), rough=0.5),
        "red": A.principled("sticker_red", (0.6, 0.03, 0.02), rough=0.35),
    })
    return _PKG


# ================================================================ 보안 카메라
def build_security_camera(loc, yaw=0.0, tilt=R(-30), parent=None):
    """싸구려 Wi-Fi 불릿 카메라 (누렇게 바랜 흰 플라스틱 + 먼지). 벽(+Y)에 붙어 -Y 를 본다.
    반환 dict: root(벽 판), pan(Z 회전), tilt(X 회전), lens(렌즈 오브젝트), led_mat, pov(렌즈 앞 empty: 카메라 POV용)."""
    white = mat_plastic("cam_plastic", (0.62, 0.6, 0.55), 0.38, dust=0.6)
    black = A.principled("cam_black", (0.01, 0.01, 0.012), rough=0.3)
    glass = A.principled("cam_lens", (0.0, 0.0, 0.0), rough=0.02, coat=1.0)
    led = S.mat_emit("cam_led", (1.0, 0.04, 0.02), 25.0)
    ir = A.principled("cam_ir", (0.08, 0.01, 0.01), rough=0.15, coat=0.6)
    root = A.empty("secam_root", loc, parent)
    S.cyl("secam_plate", 0.038, 0.01, (0, -0.005, 0), white, seg=28, rot=(R(90), 0, 0), parent=root, bev=0.003)
    for sx in (-1, 1):
        S.cyl("secam_screw", 0.004, 0.003, (sx * 0.025, -0.011, 0), A.principled("screw", (0.5, 0.5, 0.5)), seg=10,
              rot=(R(90), 0, 0), parent=root)
    S.cyl("secam_arm", 0.009, 0.07, (0, -0.045, 0), white, seg=16, rot=(R(90), 0, 0), parent=root)
    pan = A.empty("secam_pan", (0, -0.08, 0), root, rot=(0, 0, yaw))
    A.sphere("secam_ball", 0.014, white, (0, 0, 0), pan)
    tl = A.empty("secam_tilt", (0, 0, 0), pan, rot=(tilt, 0, 0))
    S.cyl("secam_body", 0.03, 0.12, (0, -0.06, 0.018), white, seg=28, rot=(R(90), 0, 0), parent=tl, bev=0.006)
    S.box("secam_hood", (0.075, 0.07, 0.004), (0, -0.095, 0.052), white, bev=0.0015, parent=tl, rot=(R(-4), 0, 0))
    S.cyl("secam_bezel", 0.027, 0.006, (0, -0.121, 0.018), black, seg=28, rot=(R(90), 0, 0), parent=tl)
    lens = A.sphere("secam_lens", 0.011, glass, (0, -0.122, 0.018), tl, scale=(1, 0.5, 1))
    for k in range(6):
        a = 2 * math.pi * k / 6
        A.sphere("secam_ir", 0.0025, ir, (0.019 * math.cos(a), -0.1235, 0.018 + 0.019 * math.sin(a)), tl, scale=(1, 0.4, 1), seg=10)
    A.sphere("secam_led", 0.0018, led, (0.02, -0.1225, 0.0), tl, seg=10)
    S.cyl("secam_antenna", 0.0035, 0.09, (0.024, 0.0, 0.07), black, seg=10, rot=(R(-12), 0, 0), parent=tl)
    S.tube("secam_cable", [(0, 0.0, 0.0), (0.0, 0.04, -0.02), (0.01, 0.07, -0.08), (0.015, 0.078, -0.35)], 0.003, black, parent=pan)
    pov = A.empty("secam_pov", (0, -0.13, 0.018), tl)
    return {"root": root, "pan": pan, "tilt": tl, "lens": lens, "led_mat": led, "pov": pov}


# ================================================================ 거북
class Turtle:
    def __init__(self):
        self.root = self.shell = self.carapace = self.plastron_front = self.plastron_rear = None
        self.neck = self.neck_mesh = self.head = self.head_mesh = self.jaw = self.tail = None
        self.legs = {}
        self.eyes, self.lids = [], []
        self.dims = {}
        self.state = {"neck": 1.0, "close": 0.0, "blink": 0.0, "mouth": 0.0}


def _scute_centers(a, b, surf):
    """(3D 점, 가중치, 기준 크기) 리스트: 척추 5 + 늑 4쌍 + 가장자리 24."""
    cs = []
    for yn in (-0.7, -0.35, 0.0, 0.35, 0.7):
        cs.append((yn and 0.0 or 0.0, yn, 1.0, 0.034))
    for sx in (-1, 1):
        for yn in (-0.48, -0.16, 0.16, 0.48):
            cs.append((sx * 0.6, yn * 1.05, 1.0, 0.034))
    out = []
    for xn, yn, w, sz in cs:
        s = min(0.999, math.hypot(xn, yn))
        th = math.atan2(yn, xn)
        out.append((surf(s, th), w, sz))
    for k in range(24):
        th = R(-90 + 7.5 + 15 * k)
        out.append((surf(0.975, th), 1.75, 0.016))
    return out


def build_turtle(loc=(0, 0, 0), turn=0.0, scale=1.0):
    """동부상자거북 (등딱지 길이 15cm). -Y 를 본다. 반환 Turtle:
       root, shell(몸 전체 기울기/들썩), carapace, plastron_front/rear(경첩, turtle_close),
       neck(목 피벗) + head(머리 피벗: 회전=고개, 위치는 turtle_neck 이 관리), jaw(X 회전=입), legs{fl,fr,hl,hr},
       eyes[eye 피벗], lids, tail. 헬퍼: turtle_neck / turtle_close / turtle_blink / turtle_mouth / key_turtle."""
    t = Turtle()
    L_, W_, H_ = 0.15, 0.116, 0.064
    a, b = W_ / 2, L_ / 2
    ZR = 0.024                       # 등딱지 가장자리 높이
    skin = mat_turtle_skin()
    skin_dark = mat_turtle_skin("turtle_skin_dark", spots=0.15)
    shell_m = mat_shell()
    plas_m = mat_plastron()
    horn = mat_horn()
    claw = A.principled("turtle_claw", (0.09, 0.07, 0.05), rough=0.35, coat=0.3)
    eye_m = mat_turtle_eye()
    mouth_m = A.principled("turtle_mouth", (0.35, 0.12, 0.1), rough=0.4, sss=0.2)

    t.root = A.empty("turtle_root", loc, rot=(0, 0, turn))
    t.root.scale = (scale,) * 3
    t.shell = A.empty("turtle_shell", (0, 0, 0), t.root)

    # ---- 등딱지: 높은 돔 (초타원 단면), 뒤쪽 가장자리 살짝 펼쳐짐, 척추 용골
    P = 2.3

    def surf(s, th):
        c, sn = math.cos(th), math.sin(th)
        prof = max(0.0, 1 - s ** P) ** (1 / P)
        z = ZR + H_ * prof * (1 + 0.07 * sn * s) + 0.0025 * math.exp(-(a * s * c / 0.012) ** 2) * prof
        flare = 1 + 0.07 * max(0.0, (s - 0.86) / 0.14) ** 2 * max(0.0, sn) ** 1.5
        nuchal = 1 - 0.035 * max(0.0, -sn) ** 6 * max(0.0, (s - 0.9) / 0.1)
        return Vector((a * s * c * flare, b * s * sn * flare * nuchal, z + 0.004 * max(0.0, (s - 0.9) / 0.1) ** 2 * max(0.0, sn) ** 2))

    NS, NT = 40, 96
    verts, faces = [Vector((0, 0, ZR + H_ * 1.0 + 0.0025))], []
    for i in range(1, NS + 1):
        s = (i / NS) ** 0.85
        for j in range(NT):
            verts.append(surf(s, 2 * math.pi * j / NT))
    # 가장자리 치마(아래로 내려옴)
    for k, dz in enumerate((0.004, 0.0075)):
        for j in range(NT):
            p = verts[1 + (NS - 1) * NT + j].copy()
            p.z = ZR - dz
            p.x *= 1 - 0.004 * (k + 1)
            p.y *= 1 - 0.004 * (k + 1)
            verts.append(p)
    rings = NS + 2
    for j in range(NT):
        faces.append((0, 1 + j, 1 + (j + 1) % NT))
    for i in range(rings - 1):
        r0, r1 = 1 + i * NT, 1 + (i + 1) * NT
        for j in range(NT):
            k = (j + 1) % NT
            faces.append((r0 + j, r1 + j, r1 + k, r0 + k))
    car = A._mesh_from("turtle_carapace", verts, faces, [shell_m], t.shell)
    # 인갑 속성
    cents = _scute_centers(a, b, surf)
    frames = []
    for c, w, sz in cents:
        n = (c - Vector((0, 0, ZR - 0.01))).normalized()
        t2 = (Vector((0, 1, 0)) - n * n.y).normalized()
        frames.append((c, w, sz, t2.cross(n).normalized(), t2))
    rng = random.Random(7)
    rnds = [rng.random() for _ in cents]
    me = car.data
    a_uv = me.attributes.new("scute_uv", "FLOAT_VECTOR", "POINT")
    a_ed = me.attributes.new("scute_edge", "FLOAT", "POINT")
    a_rd = me.attributes.new("scute_rand", "FLOAT", "POINT")
    for vi, v in enumerate(me.vertices):
        p = v.co
        ds = sorted(((p - c).length * w, i) for i, (c, w, sz, t1, t2) in enumerate(frames))
        (d1, i1), (d2, _) = ds[0], ds[1]
        c, w, sz, t1, t2 = frames[i1]
        dv = p - c
        a_uv.data[vi].vector = (dv.dot(t1) / sz, dv.dot(t2) / sz, dv.length / sz)
        a_ed.data[vi].value = min(1.0, (d2 - d1) / 0.006)
        a_rd.data[vi].value = rnds[i1]
    md = car.modifiers.new("solid", "SOLIDIFY")
    md.thickness = 0.003
    md.offset = -1
    md = car.modifiers.new("subd", "SUBSURF")
    md.levels, md.render_levels = 1, 2
    t.carapace = car

    # ---- 몸통(등딱지 안쪽, 틈에서 보이는 피부)
    A.sphere("turtle_body", 1.0, skin_dark, (0, 0, ZR + 0.008), t.shell, scale=(a * 0.9, b * 0.86, 0.022), seg=32)

    # ---- 배딱지: 경첩으로 나뉜 앞/뒤 두 조각
    hinge_y = -0.012
    zp = 0.012

    def plastron_half(name, y0, y1, pivot):
        bm = bmesh.new()
        n = 28
        pts = []
        for i in range(n + 1):
            yy = y0 + (y1 - y0) * i / n
            yn = yy / (b * 0.94)
            xw = a * 0.86 * max(0.0, 1 - abs(yn) ** 2.6) ** (1 / 2.6)
            pts.append((xw, yy))
        ring = [(x, y) for x, y in pts] + [(-x, y) for x, y in reversed(pts)]
        vs = [bm.verts.new((x, y - pivot.location.y, 0)) for x, y in ring]
        f = bm.faces.new(vs)
        ext = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, 0, 0.006), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        ob = S._bm_to_obj(name, bm, [plas_m], parent=pivot)
        S.bevel(ob, 0.002, 2, angle=30)
        return ob

    t.plastron_front = A.empty("turtle_plastron_front", (0, hinge_y, zp), t.shell)
    t.plastron_rear = A.empty("turtle_plastron_rear", (0, hinge_y, zp), t.shell)
    plastron_half("turtle_plastron_f", -b * 0.93, hinge_y - 0.0008, t.plastron_front)
    plastron_half("turtle_plastron_r", hinge_y + 0.0008, b * 0.9, t.plastron_rear)

    # ---- 다리 (짧고 굵음, 비늘, 발톱)
    for key, sx, fy, front in (("fl", -1, -0.042, True), ("fr", 1, -0.042, True), ("hl", -1, 0.044, False), ("hr", 1, 0.044, False)):
        piv = A.empty(f"turtle_leg_{key}", (sx * 0.036, fy, 0.03), t.shell)
        if front:
            path = [Vector((0, 0, 0)), Vector((sx * 0.008, -0.006, -0.01)), Vector((sx * 0.013, -0.01, -0.019)), Vector((sx * 0.015, -0.012, -0.024))]
            radii = [(0.013, 0.012), (0.0125, 0.011), (0.0115, 0.0105), (0.0105, 0.009)]
        else:
            path = [Vector((0, 0, 0)), Vector((sx * 0.01, 0.004, -0.01)), Vector((sx * 0.014, 0.006, -0.019)), Vector((sx * 0.015, 0.005, -0.024))]
            radii = [(0.014, 0.013), (0.0135, 0.0125), (0.013, 0.012), (0.012, 0.01)]
        A.tube(f"turtle_leg_{key}_m", path, radii, [skin if front else skin_dark], piv, seg=14, side=Vector((0, 1, 0)))
        foot = path[-1] + Vector((0, -0.003 if front else 0.0, -0.001))
        A.sphere(f"turtle_foot_{key}", 1.0, skin if front else skin_dark, tuple(foot), piv, scale=(0.0115, 0.0125, 0.0062))
        for k in range(4 if not front else 5):
            off = (k - (1.5 if not front else 2)) * 0.0042
            A.claw_mesh("turtle_claw", 0.0065, 0.0016, claw, piv, tuple(foot + Vector((off, -0.0105, -0.001))),
                        rot=(0, 0, off * -10), a0=15, a1=75)
        t.legs[key] = piv

    # ---- 꼬리
    t.tail = A.empty("turtle_tail", (0, b * 0.9, 0.024), t.shell)
    A.tube("turtle_tail_m", [Vector((0, 0, 0)), Vector((0, 0.01, -0.004)), Vector((0.002, 0.018, -0.01))],
           [(0.005, 0.004), (0.0035, 0.003), (0.0006, 0.0006)], [skin_dark], t.tail, seg=10)

    # ---- 목 + 머리
    t.neck = A.empty("turtle_neck", (0, -b * 0.72, 0.034), t.shell)
    t.neck_mesh = A.sphere("turtle_neck_m", 1.0, skin, (0, -0.02, 0), t.neck, scale=(0.0095, 0.025, 0.0088), seg=28)
    t.head = A.empty("turtle_head", (0, -0.045, 0.006), t.neck)
    hm = A.meta("turtle_head_m", [
        ("ELLIPSOID", (0, 0.0, 0.0), 1.0, (1.0, 1.2, 0.75), None, 2.0),
        ("ELLIPSOID", (0, -1.2, -0.12), 1.0, (0.6, 0.95, 0.55), None, 2.0),
        ("ELLIPSOID", (0, -1.9, -0.2), 1.0, (0.4, 0.5, 0.4), None, 2.0),
        ("ELLIPSOID", (0, 1.0, -0.15), 1.0, (0.85, 0.8, 0.7), None, 2.0),
    ], res=0.06, parent=t.head)
    _normalize(hm, (0.0165, 0.036, 0.0125))
    hm.data.materials.append(skin)
    hm.location = (0, -0.012, 0)
    t.head_mesh = hm
    hv = hm.data.vertices
    ymin = min(v.co.y for v in hv)
    # 윗부리: 갈고리 모양 각질
    up = A.sphere("turtle_beak_up", 1.0, horn, (0, ymin + 0.0042, -0.0028), hm, seg=24)
    for v in up.data.vertices:
        x, y, z = v.co
        fx = 0.0056 * (1 - 0.4 * max(0, -y))
        v.co = Vector((x * fx, y * 0.0052, z * 0.0038))
        if y < -0.3 and z < 0:          # 앞끝 아래로 갈고리
            v.co.z -= 0.0022 * (-y - 0.3) / 0.7
    up.data.update()
    # 아래턱
    t.jaw = A.empty("turtle_jaw", (0, ymin + 0.016, -0.0055), hm)
    jm = A.sphere("turtle_jaw_m", 1.0, skin, (0, -0.007, -0.0005), t.jaw, scale=(0.0072, 0.0115, 0.0032), seg=24)
    A.sphere("turtle_beak_low", 1.0, horn, (0, -0.0145, 0.0), t.jaw, scale=(0.0045, 0.004, 0.0024), seg=20)
    A.sphere("turtle_mouth_in", 1.0, mouth_m, (0, -0.008, 0.0022), t.jaw, scale=(0.0048, 0.007, 0.0012), seg=16)
    del jm
    # 콧구멍
    nost = A.principled("turtle_nostril", (0, 0, 0), 0.8)
    for sx in (-1, 1):
        A.sphere("turtle_nostril", 0.0008, nost, (sx * 0.0018, ymin + 0.0015, 0.0012), hm, seg=8)
    # 눈: 머리 앞쪽 옆, 살짝 위
    tree = A.bvh_of(hm)
    er = 0.0034
    lid_m = skin
    for sx in (-1, 1):
        p, n = A.surf_hit(hm, (sx * 0.004, ymin + 0.013, 0.003), (sx * 0.9, -0.45, 0.25), tree)
        look = (n + Vector((0, -0.7, 0.05))).normalized()
        piv = A.empty("turtle_eye", tuple(p - n * er * 0.45), hm)
        piv.rotation_mode = "QUATERNION"
        piv.rotation_quaternion = A._quat_look(look)
        A.sphere("turtle_eyeball", er, eye_m, (0, 0, 0), piv, seg=24)
        A.torus("turtle_eye_ring", er * 1.02, er * 0.28, skin_dark, (0, -er * 0.25, 0), piv, rot=(R(90), 0, 0))
        lid = A.half_sphere("turtle_lid", er * 1.14, lid_m, piv)
        lid.rotation_euler = (R(-70), 0, 0)
        t.lids.append(lid)
        t.eyes.append(piv)
    t.dims = {"length": L_, "width": W_, "height": ZR + H_, "ground_z": 0.0}
    turtle_neck(t, 1.0)
    return t


def turtle_neck(t, ext):
    """ext 0=완전히 집어넣음(부리만 보임) .. 1=쭉 뺌 (최대 약 4.5cm)."""
    ext = max(0.0, min(1.2, ext))
    t.state["neck"] = ext
    y = -(0.004 + 0.042 * ext)
    t.head.location = (0, y, 0.002 + 0.012 * ext)
    t.neck_mesh.location = (0, y * 0.5, 0.001 + 0.003 * ext)
    t.neck_mesh.scale = (0.0095, max(0.008, -y * 0.55 + 0.004), 0.0088)


def turtle_close(t, amt):
    """amt 0=정상 .. 1='딸깍' 완전히 닫음: 머리·다리 수납, 배딱지 앞/뒤 날개가 접혀 올라온다."""
    amt = max(0.0, min(1.0, amt))
    t.state["close"] = amt
    turtle_neck(t, (1 - amt) * max(t.state.get("neck_open", 1.0), 0.0) if amt > 0 else t.state["neck"])
    t.plastron_front.rotation_euler = (R(-38) * amt, 0, 0)
    t.plastron_rear.rotation_euler = (R(30) * amt, 0, 0)
    for key, piv in t.legs.items():
        k = 1 - 0.75 * amt
        piv.scale = (k, k, k)
        piv.location.z = 0.03 + 0.012 * amt
    t.tail.scale = (1 - 0.9 * amt,) * 3
    t.shell.location.z = -0.012 * amt      # 다리 집어넣으면 땅에 내려앉는다


def turtle_blink(t, amt):
    for lid in t.lids:
        lid.rotation_euler = (R(-70 + 160 * max(0.0, min(1.0, amt))), 0, 0)
    t.state["blink"] = amt


def turtle_mouth(t, amt):
    t.jaw.rotation_euler = (R(28) * max(0.0, min(1.0, amt)), 0, 0)
    t.state["mouth"] = amt


def key_turtle(t, frame):
    for ob in [t.root, t.shell, t.neck, t.head, t.neck_mesh, t.jaw, t.plastron_front, t.plastron_rear, t.tail,
               *t.legs.values(), *t.lids, *t.eyes]:
        ob.keyframe_insert("location", frame=frame)
        ob.keyframe_insert("scale", frame=frame)
        if ob.rotation_mode == "QUATERNION":
            ob.keyframe_insert("rotation_quaternion", frame=frame)
        else:
            ob.keyframe_insert("rotation_euler", frame=frame)


# ================================================================ 세트: stoop + 정면 + 복도
def _window(sd, name, x0, x1, z0, z1, M, glow, depth=0.12):
    """정면 창: 석재 창틀/상인방, 페인트 나무 새시(2x2), 유리, 안쪽 커튼면(밤엔 따뜻한 빛)."""
    o = sd["objects"]
    w, h = x1 - x0, z1 - z0
    cx = (x0 + x1) / 2
    fr = 0.06
    yb = depth
    for nm, size, loc in (("L", (fr, 0.08, h), (x0 + fr / 2, yb, z0 + h / 2)), ("R", (fr, 0.08, h), (x1 - fr / 2, yb, z0 + h / 2)),
                          ("T", (w, 0.08, fr), (cx, yb, z1 - fr / 2)), ("B", (w, 0.08, fr), (cx, yb, z0 + fr / 2)),
                          ("M", (w - 2 * fr, 0.05, 0.045), (cx, yb - 0.01, z0 + h * 0.52)),
                          ("V", (0.03, 0.04, h - 2 * fr), (cx, yb - 0.015, z0 + h / 2))):
        S.box(f"{name}_frame{nm}", size, loc, M["sash"], bev=0.005)
    o[f"{name}_glass"] = S.box(f"{name}_glass", (w - 2 * fr, 0.006, h - 2 * fr), (cx, yb + 0.01, z0 + h / 2), M["glass"])
    S.box(f"{name}_sill", (w + 0.16, 0.2, 0.07), (cx, -0.06, z0 - 0.035), M["stone_trim"], bev=0.012)
    S.box(f"{name}_lintel", (w + 0.22, 0.12, 0.22), (cx, -0.03, z1 + 0.11), M["stone_trim"], bev=0.01)
    S.box(f"{name}_lintel_cap", (w + 0.3, 0.17, 0.05), (cx, -0.05, z1 + 0.245), M["stone_trim"], bev=0.012)
    S.box(f"{name}_curtain", (w, 0.02, h), (cx, WALL_T + 0.25, z0 + h / 2), M["curtain_glow"] if glow else M["curtain"])
    for sx in (-1, 1):
        S.box(f"{name}_reveal", (0.01, WALL_T, h), (cx + sx * (w / 2 + 0.005), WALL_T / 2, z0 + h / 2), M["plaster_dark"])


def _materials(mode):
    M = {
        "stone": mat_brownstone(),
        "stone_trim": mat_brownstone("brownstone_trim", (0.17, 0.085, 0.05)),
        "step": mat_brownstone("brownstone_step", (0.16, 0.085, 0.05), grime=False),
        "sidewalk": mat_concrete(),
        "curb": mat_concrete("granite_curb", 3.0),
        "asphalt": mat_asphalt(),
        "iron": S.mat_iron("stoop_iron"),
        "door": S.mat_wood("door_wood", (0.16, 0.075, 0.035), rough=0.35, coat=0.5),
        "sash": S.mat_paint("sash_paint", (0.03, 0.035, 0.03), rough=0.4, chips=0.25),
        "glass": S.mat_glass("door_glass"),
        "brass": S.mat_metal("brass", (0.78, 0.56, 0.24), rough=0.32, rust=0.1),
        "gold": S.mat_metal("gold_leaf", (0.95, 0.72, 0.3), rough=0.25),
        "plaster": S.mat_plaster("hall_plaster", (0.72, 0.62, 0.45)),
        "plaster_dark": S.mat_plaster("reveal_plaster", (0.25, 0.2, 0.16)),
        "wainscot": S.mat_paint("wainscot_paint", (0.07, 0.14, 0.1), rough=0.35, chips=0.15),
        "trim_white": S.mat_paint("trim_white", (0.72, 0.7, 0.64), rough=0.35, chips=0.1),
        "tile": mat_tile_floor(),
        "stair_wood": S.mat_wood("stair_wood", (0.22, 0.11, 0.05), rough=0.3, coat=0.4),
        "radiator": S.mat_metal("radiator", (0.55, 0.55, 0.53), rough=0.5, rust=0.08),
        "curtain": S.mat_fabric("curtain", (0.45, 0.32, 0.2)),
        "curtain_glow": S.mat_emit("curtain_glow", (1.0, 0.62, 0.3), 1.2 if mode == "night" else 0.15),
        "bulb": S.mat_emit("lantern_bulb", (1.0, 0.7, 0.4), 30.0 if mode == "night" else 6.0),
        "pot": A.principled("terracotta", (0.42, 0.16, 0.08), rough=0.85),
        "leaf": S.mat_leaf("boxwood", (0.03, 0.1, 0.025)),
        "dirt": S.mat_dirt("pot_dirt"),
        "label_mb": A.principled("mailbox_label", (0.85, 0.83, 0.76), rough=0.5),
        "ink": A.principled("ink_black2", (0.015, 0.015, 0.015), rough=0.5),
    }
    return M


def build_ep2_set(mode="day", hallway=True, packages=True, camera_prop=True):
    """EP2 세트. 반환 dict (set_apartment 형식과 같다):
       objects: 이름→오브젝트, anchors: 이름→(x,y,z), cams: 이름→(loc, target, lens) (S.make_camera 로 생성),
       rig: door_pivot(Z 회전, 음수=안으로 열림), packages(list 루트), pebble_box, secam(dict), mats, lights."""
    sd = {"objects": {}, "anchors": {}, "cams": {}, "rig": {}, "lights": {}}
    M = _materials(mode)
    sd["mats"] = M
    o, an, rig = sd["objects"], sd["anchors"], sd["rig"]

    # ---- 바닥: 보도, 연석, 차도
    o["sidewalk"] = S.box("sidewalk", (12, 4.8, 0.12), (0, -2.4, -0.06), M["sidewalk"])
    o["curb"] = S.box("curb", (12, 0.16, 0.2), (0, -4.88, -0.1), M["curb"], bev=0.015)
    o["street"] = S.box("street", (12, 10, 0.1), (0, -10.0, -0.2), M["asphalt"])

    # ---- 정면 벽 (구멍: 현관문, 1층 창 2, 2층 창 3, 반지하 창 2)
    DX0, DX1, DZ1 = -0.62, 0.62, Z_LAND + 2.9
    holes = [(DX0, DX1, Z_LAND, DZ1),
             (-2.6, -1.6, 1.6, 3.9), (1.6, 2.6, 1.6, 3.9),
             (-2.6, -1.6, 4.7, 6.7), (-0.5, 0.5, 4.7, 6.7), (1.6, 2.6, 4.7, 6.7),
             (-2.6, -1.6, 0.25, 0.9), (1.6, 2.6, 0.25, 0.9)]
    o["facade"] = wall_with_holes("facade", -6, 6, -0.1, 9.5, 0.0, WALL_T, holes, M["stone"])
    S.box("string_course", (12, 0.08, 0.1), (0, -0.04, 1.2), M["stone_trim"], bev=0.01)
    S.box("cornice", (12, 0.4, 0.35), (0, -0.2, 9.3), M["stone_trim"], bev=0.02)
    for i, (x0, x1, z0, z1) in enumerate(holes[1:]):
        _window(sd, f"win{i}", x0, x1, z0, z1, M, glow=(mode == "night" and i in (0, 3, 4)))
    # 반지하 창 쇠창살
    for gx in (-2.1, 2.1):
        _rods(f"garden_bars_{gx}", [((gx + dx, -0.03, 0.25), (gx + dx, -0.03, 0.9)) for dx in (-0.4, -0.2, 0, 0.2, 0.4)], 0.008, M["iron"])

    # ---- 현관 문틀: 기둥(pilaster), 박공 처마(hood), 까치발(corbel)
    for sx in (-1, 1):
        S.box("door_pilaster", (0.2, 0.12, 2.95), (sx * 0.73, -0.06, Z_LAND + 1.475), M["stone_trim"], bev=0.012)
        S.box("door_plinth", (0.26, 0.16, 0.25), (sx * 0.73, -0.08, Z_LAND + 0.125), M["stone_trim"], bev=0.01)
        S.box("door_corbel", (0.16, 0.24, 0.32), (sx * 0.73, -0.12, DZ1 + 0.05), M["stone_trim"], bev=0.02)
        S.box("door_reveal", (0.01, WALL_T, 2.9), (sx * 0.625, WALL_T / 2, Z_LAND + 1.45), M["plaster_dark"])
    S.box("door_hood", (1.85, 0.4, 0.14), (0, -0.2, DZ1 + 0.28), M["stone_trim"], bev=0.02)
    S.box("door_hood_cap", (1.95, 0.46, 0.06), (0, -0.22, DZ1 + 0.38), M["stone_trim"], bev=0.015)
    S.box("door_frieze", (1.62, 0.1, 0.2), (0, -0.05, DZ1 + 0.11), M["stone_trim"], bev=0.01)
    # 문틀(나무) + 트랜섬 창 + 금박 번지수
    for sx in (-1, 1):
        S.box("door_jamb", (0.06, 0.16, 2.9), (sx * 0.59, 0.2, Z_LAND + 1.45), M["door"], bev=0.006)
    S.box("door_transom_bar", (1.2, 0.16, 0.08), (0, 0.2, Z_LAND + 2.47), M["door"], bev=0.006)
    S.box("door_head", (1.2, 0.16, 0.06), (0, 0.2, DZ1 - 0.03), M["door"], bev=0.006)
    S.box("door_transom_glass", (1.12, 0.006, 0.34), (0, 0.2, Z_LAND + 2.69), M["glass"])
    S.text("house_number", "247", 0.17, (0, 0.195, Z_LAND + 2.67), M["gold"], font="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", extrude=0.001)
    S.box("door_threshold", (1.26, 0.3, 0.03), (0, 0.15, Z_LAND + 0.015), M["stone_trim"], bev=0.006)

    # 문짝 (경첩 = x -0.56, 안쪽으로 열림)
    piv = A.empty("door_pivot", (-0.56, 0.24, Z_LAND + 0.03))
    rig["door_pivot"] = piv
    DW, DH = 1.12, 2.4
    for nm, size, loc in (("stileL", (0.14, 0.055, DH), (0.07, 0, DH / 2)), ("stileR", (0.14, 0.055, DH), (DW - 0.07, 0, DH / 2)),
                          ("railB", (DW, 0.055, 0.26), (DW / 2, 0, 0.13)), ("railM", (DW, 0.055, 0.18), (DW / 2, 0, 1.02)),
                          ("railT", (DW, 0.055, 0.14), (DW / 2, 0, DH - 0.07)), ("mull", (0.12, 0.055, 0.68), (DW / 2, 0, 0.6))):
        S.box(f"door_{nm}", size, loc, M["door"], bev=0.008, parent=piv)
    for sx in (0.29, 0.83):   # 아래 돋을 판
        S.box("door_panel", (0.36, 0.045, 0.62), (sx, -0.004, 0.6), M["door"], bev=0.025, seg=3, parent=piv)
    S.box("door_glass", (DW - 0.28, 0.008, DH - 1.11 - 0.14), (DW / 2, 0, 1.11 + (DH - 1.25) / 2), M["glass"], parent=piv)
    S.box("door_curtain", (DW - 0.3, 0.004, DH - 1.3), (DW / 2, 0.02, 1.11 + (DH - 1.25) / 2), M["curtain"], parent=piv)
    gz0, gz1 = 1.13, DH - 0.16
    _rods("door_grille", [((x, -0.04, gz0), (x, -0.04, gz1)) for x in (0.26, 0.43, 0.56, 0.69, 0.86)] +
          [((0.16, -0.04, z), (DW - 0.16, -0.04, z)) for z in (gz0 + 0.1, (gz0 + gz1) / 2, gz1 - 0.1)], 0.007, M["iron"], parent=piv)
    A.sphere("door_knob", 0.03, M["brass"], (DW - 0.12, -0.07, 1.0), piv)
    S.cyl("door_rosette", 0.04, 0.012, (DW - 0.12, -0.03, 1.0), M["brass"], rot=(R(90), 0, 0), parent=piv, bev=0.003)
    S.box("door_keyplate", (0.05, 0.01, 0.13), (DW - 0.12, -0.03, 1.12), M["brass"], bev=0.003, parent=piv)
    S.box("door_kickplate", (DW - 0.06, 0.004, 0.22), (DW / 2, -0.03, 0.14), M["brass"], bev=0.001, parent=piv)

    # 현관 랜턴 (왼쪽 기둥)
    lan = A.empty("porch_lantern", (-0.98, -0.16, Z_LAND + 1.95))
    S.box("lantern_bracket", (0.03, 0.16, 0.03), (0, 0.08, 0.12), M["iron"], parent=lan)
    S.box("lantern_cap", (0.18, 0.18, 0.04), (0, 0, 0.12), M["iron"], bev=0.01, parent=lan)
    S.box("lantern_glass", (0.14, 0.14, 0.22), (0, 0, -0.01), M["glass"], parent=lan)
    S.box("lantern_base", (0.16, 0.16, 0.03), (0, 0, -0.13), M["iron"], bev=0.006, parent=lan)
    A.sphere("lantern_bulb", 0.03, M["bulb"], (0, 0, -0.02), lan, scale=(1, 1, 1.4))
    o["porch_lantern"] = lan

    # 우편함 (오른쪽, 황동 3x2)
    mb = A.empty("mailboxes", (1.17, -0.035, Z_LAND + 0.95))
    S.box("mailbox_back", (0.42, 0.07, 0.56), (0, 0, 0), M["brass"], bev=0.008, parent=mb)
    names = ["SUPER", "2A", "2B", "3A HONEY / ADELE", "3B LARRY", "4"]
    for k in range(6):
        cx, cz = (-0.1 if k % 2 == 0 else 0.1), 0.18 - 0.18 * (k // 2)
        S.box("mailbox_door", (0.18, 0.012, 0.16), (cx, -0.04, cz), M["brass"], bev=0.004, parent=mb)
        S.box("mailbox_slot", (0.12, 0.006, 0.012), (cx, -0.047, cz + 0.05), M["ink"], parent=mb)
        lb = S.box("mailbox_label", (0.13, 0.002, 0.022), (cx, -0.047, cz - 0.035), M["label_mb"], parent=mb)
        S.text("mailbox_name", names[k], 0.011 if len(names[k]) < 8 else 0.0075, (0, -0.0015, 0), M["ink"],
               font=FONT_LAT, extrude=0.0, parent=lb)
        A.sphere("mailbox_lock", 0.006, M["brass"], (cx + 0.06, -0.05, cz - 0.0), mb)
    o["mailboxes"] = mb
    an["mailbox_3a"] = (1.27, -0.08, Z_LAND + 0.95)

    # ---- 계단 (stoop): 단마다 앞으로 튀어나온 코(nosing)
    for k in range(1, NSTEP):
        yf = -LAND_D - (NSTEP - k) * TREAD
        S.box(f"stoop_step{k}", (STOOP_W, -LAND_D - yf, RISE), (0, (yf - LAND_D) / 2, k * RISE - RISE / 2), M["step"], bev=0.004)
        S.box(f"stoop_nose{k}", (STOOP_W, 0.06, 0.05), (0, yf + 0.01, k * RISE - 0.025), M["step"], bev=0.015)
    S.box("stoop_landing", (STOOP_W + 0.5, LAND_D, Z_LAND), (0, -LAND_D / 2, Z_LAND / 2), M["step"], bev=0.004)
    S.box("stoop_landing_nose", (STOOP_W, 0.06, 0.05), (0, -LAND_D + 0.01, Z_LAND - 0.025), M["step"], bev=0.015)
    S.box("stoop_base", (STOOP_W, -Y_BOTTOM - LAND_D + 0.0, RISE * 0.5), (0, (Y_BOTTOM - LAND_D) / 2, 0.01), M["step"])

    # 양옆 난간벽 + 덮개돌 + 무쇠 난간
    def cheek_top(y):
        if y < Y_BOTTOM:
            return 0.5
        if y < -LAND_D:
            return 0.5 + (y - Y_BOTTOM) * (Z_LAND / -(Y_BOTTOM + LAND_D)) * (0.9 / Z_LAND)
        return 1.4

    slope = 0.9 / (-LAND_D - Y_BOTTOM)
    for sx in (-1, 1):
        x0, x1 = sx * (STOOP_W / 2), sx * (STOOP_W / 2 + 0.26)
        poly = [(Y_BOTTOM - 0.2, 0.0), (0.0, 0.0), (0.0, 1.4), (-LAND_D, 1.4), (Y_BOTTOM, 0.5), (Y_BOTTOM - 0.2, 0.5)]
        _prism_x(f"stoop_cheek_{sx}", poly, min(x0, x1), max(x0, x1), M["stone"], bev=0.01)
        cap = [(Y_BOTTOM - 0.23, 0.48), (Y_BOTTOM - 0.23, 0.55), (Y_BOTTOM, 0.55), (-LAND_D, 1.45), (0.0, 1.45),
               (0.0, 1.39), (-LAND_D, 1.39), (Y_BOTTOM, 0.48)]
        cx0, cx1 = sx * (STOOP_W / 2 - 0.02), sx * (STOOP_W / 2 + 0.28)
        _prism_x(f"stoop_coping_{sx}", cap, min(cx0, cx1), max(cx0, cx1), M["stone_trim"], bev=0.008)
        # 난간
        xr = sx * (STOOP_W / 2 + 0.13)

        def ctop(y):
            if y <= Y_BOTTOM:
                return 0.55
            if y <= -LAND_D:
                return 0.55 + (y - Y_BOTTOM) * slope
            return 1.45
        ys = [Y_BOTTOM - 0.12 + i * 0.115 for i in range(int((-Y_BOTTOM + 0.05) / 0.115))]
        rods = [((xr, y, ctop(y)), (xr, y, ctop(y) + 0.82)) for y in ys]
        _rods(f"stoop_balusters_{sx}", rods, 0.0085, M["iron"], seg=8)
        rail = [(xr, Y_BOTTOM - 0.2, 0.88), (xr, Y_BOTTOM - 0.24, 1.08), (xr, Y_BOTTOM - 0.18, 1.3), (xr, Y_BOTTOM - 0.1, 0.55 + 0.84),
                (xr, -LAND_D, 1.45 + 0.84), (xr, -0.02, 1.45 + 0.84)]
        S.tube(f"stoop_rail_{sx}", rail, 0.022, M["iron"])
        S.tube(f"stoop_rail_low_{sx}", [(xr, Y_BOTTOM - 0.1, 0.65), (xr, -LAND_D, 1.55), (xr, -0.02, 1.55)], 0.012, M["iron"])
        for yy in (Y_BOTTOM - 0.12, -LAND_D):
            _rods("stoop_newel", [((xr, yy, ctop(yy)), (xr, yy, ctop(yy) + 0.95))], 0.025, M["iron"], seg=12)
            A.sphere("stoop_finial", 0.04, M["iron"], (xr, yy, ctop(yy) + 0.97))
    an["stoop_bottom"] = (0, Y_BOTTOM - 0.4, 0.0)
    an["step_tops"] = [(0, -LAND_D - (NSTEP - k) * TREAD + TREAD / 2, k * RISE) for k in range(1, NSTEP)]
    an["landing"] = (0, -LAND_D / 2, Z_LAND)
    an["door_threshold"] = (0, 0.1, Z_LAND)

    # 화분 (층계참 왼쪽)
    pot = A.empty("stoop_planter", (-0.72, -0.28, Z_LAND))
    S.cyl("planter_pot", 0.16, 0.3, (0, 0, 0.15), M["pot"], r2=0.2, seg=32, parent=pot, bev=0.008)
    S.cyl("planter_soil", 0.185, 0.02, (0, 0, 0.27), M["dirt"], seg=32, parent=pot)
    rnd = random.Random(3)
    elems = [("BALL", (rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), rnd.uniform(0.0, 0.2)), 0.11, None, None, 2.0) for _ in range(14)]
    bush = A.meta("planter_bush", elems, res=0.02, parent=pot, loc=(0, 0, 0.42))
    bush.data.materials.append(M["leaf"])
    dm = bush.modifiers.new("disp", "DISPLACE")
    tx = bpy.data.textures.new("bush_tex", "CLOUDS")
    tx.noise_scale = 0.04
    dm.texture, dm.strength = tx, 0.05
    o["planter"] = pot
    an["planter"] = (-0.72, -0.28, Z_LAND)

    # ---- 택배
    if packages:
        pm = _pkg_mats()
        pk = []
        base = Vector((0.55, -0.35, Z_LAND))
        pk.append(make_package("big", (0.46, 0.36, 0.3), tuple(base), "kraft", R(4), mats=pm, seed=1))
        pk.append(make_package("mid", (0.34, 0.26, 0.2), tuple(base + Vector((0.02, 0.0, 0.3))), "fragile", R(-9), mats=pm, seed=2))
        pk.append(make_package("small", (0.22, 0.17, 0.12), tuple(base + Vector((0.0, 0.01, 0.5))), "kraft", R(14), mats=pm, seed=3))
        pk.append(make_package("mailer", (0.32, 0.24, 0.06), tuple(base + Vector((0.3, 0.1, 0.0))), "mailer", R(-20), mats=pm, seed=4))
        pb = make_package("pebbles", (0.34, 0.26, 0.24), (0.62, -0.92, Z_LAND), "pebbles", R(-8), mats=pm, seed=5)
        pk.append(pb)
        rig["packages"] = pk
        rig["pebble_box"] = pb
        an["packages_spot"] = tuple(base)
        an["pebble_box"] = (0.62, -0.92, Z_LAND)

    # ---- 보안 카메라 (문 위 오른쪽, 계단을 내려다봄)
    if camera_prop:
        sc = build_security_camera((1.05, -0.0, DZ1 + 0.15), yaw=R(28), tilt=R(-32))
        rig["secam"] = sc
        an["secam"] = (1.05, -0.2, DZ1 + 0.1)

    # ---- 복도 (문 안쪽)
    if hallway:
        _build_hall(sd, M, mode)

    # ---- 위치 표식
    an["honey_mark"] = (-0.42, -0.9, Z_LAND)
    an["adele_mark"] = (-0.02, -0.42, Z_LAND)
    an["turtle_mark"] = (0.22, -1.02, Z_LAND)
    an["turtle_sidewalk"] = (0.6, Y_BOTTOM - 0.5, 0.0)
    an["stakeout_honey"] = (-0.55, -0.55, Z_LAND)     # 잠복: 화분 옆
    an["stakeout_adele"] = (-0.25, -0.35, Z_LAND)

    # ---- 카메라 (세로 1080x1920 기준 렌즈)
    sd["cams"].update({
        "stoop_wide": ((0.7, -7.2, 1.55), (0.0, -1.0, 1.85), 24),
        "stoop_two": ((0.6, -3.6, 1.55), (0.0, -0.8, 1.35), 32),
        "test": ((0.7, -4.3, 1.6), (0.05, -0.7, 1.4), 28),
        "packages": ((-0.3, -2.4, 1.55), (0.45, -0.45, 1.3), 35),
        "pebble_cu": ((0.5, -2.0, 1.45), (0.62, -0.92, 1.2), 50),
        "turtle_low": ((0.05, -1.55, Z_LAND + 0.07), (0.22, -1.02, Z_LAND + 0.05), 50),
        "mailbox_cu": ((0.75, -1.4, Z_LAND + 1.05), (1.17, -0.05, Z_LAND + 0.95), 50),
        "secam_pov": ((1.05, -0.25, DZ1 + 0.08), (0.0, -1.6, Z_LAND), 16),
        "secam_cu": ((0.5, -1.0, DZ1 - 0.1), (1.05, -0.15, DZ1 + 0.12), 45),
        "hall": ((0.3, 5.2, Z_LAND + 1.45), (-0.05, 0.2, Z_LAND + 1.25), 22),
        "hall_door_out": ((0.0, 2.2, Z_LAND + 1.3), (0.0, -2.0, Z_LAND + 0.4), 24),
    })
    light_ep2(mode, sd)
    S._render_defaults()
    return sd


def _build_hall(sd, M, mode):
    Z = Z_LAND
    o = sd["objects"]
    o["hall_floor"] = S.box("hall_floor", (2 * HALL_X, HALL_Y1 - WALL_T, 0.06), (0, (WALL_T + HALL_Y1) / 2, Z - 0.03), M["tile"])
    H = 3.1
    yc, yl = (WALL_T + HALL_Y1) / 2, HALL_Y1 - WALL_T
    for sx in (-1, 1):
        S.box("hall_wall", (0.1, yl, H), (sx * (HALL_X + 0.05), yc, Z + H / 2), M["plaster"])
        S.box("hall_wainscot", (0.02, yl, 0.95), (sx * (HALL_X - 0.01), yc, Z + 0.475), M["wainscot"], bev=0.004)
        S.box("hall_chair_rail", (0.04, yl, 0.05), (sx * (HALL_X - 0.02), yc, Z + 0.97), M["trim_white"], bev=0.01)
        S.box("hall_baseboard", (0.03, yl, 0.16), (sx * (HALL_X - 0.025), yc, Z + 0.08), M["trim_white"], bev=0.006)
        S.box("hall_crown", (0.08, yl, 0.1), (sx * (HALL_X - 0.04), yc, Z + H - 0.05), M["trim_white"], bev=0.02)
    S.box("hall_back", (2 * HALL_X, 0.1, H), (0, HALL_Y1 + 0.05, Z + H / 2), M["plaster"])
    wall_with_holes("hall_front_inner", -HALL_X, HALL_X, Z, Z + H, WALL_T - 0.002, WALL_T + 0.01, [(-0.62, 0.62, Z, Z + 2.9)], M["plaster"])
    S.box("hall_ceiling_a", (HALL_X + 0.05, yl, 0.1), (-HALL_X / 2, yc, Z + H + 0.05), M["plaster"])
    S.box("hall_ceiling_b", (HALL_X, 3.2 - WALL_T, 0.1), (HALL_X / 2, (WALL_T + 3.2) / 2, Z + H + 0.05), M["plaster"])
    # 뒷문
    S.box("hall_backdoor", (0.95, 0.06, 2.2), (-0.45, HALL_Y1 - 0.03, Z + 1.1), M["door"], bev=0.01)
    S.box("hall_backdoor_glass", (0.6, 0.01, 0.8), (-0.45, HALL_Y1 - 0.065, Z + 1.6), M["glass"])
    A.sphere("hall_backdoor_knob", 0.03, M["brass"], (-0.1, HALL_Y1 - 0.09, Z + 1.0))
    # 계단 (오른쪽, +Y 로 올라감)
    rise, tread, n = 0.19, 0.25, 14
    y0 = 2.4
    for k in range(n):
        yy = y0 + k * tread
        zt = Z + (k + 1) * rise
        S.box("hall_stair_riser", (1.0, 0.02, rise), (0.6, yy, zt - rise / 2), M["trim_white"])
        S.box("hall_stair_tread", (1.04, tread + 0.03, 0.035), (0.6, yy + tread / 2 - 0.01, zt), M["stair_wood"], bev=0.008)
        S.box("hall_stair_fill", (1.0, tread, (k + 1) * rise), (0.6, yy + tread / 2, Z + (k + 1) * rise / 2), M["trim_white"])
    ztop = Z + n * rise
    _prism_x("hall_stringer", [(y0 - 0.05, Z), (y0 - 0.05, Z + rise + 0.12), (y0 + n * tread, ztop + 0.12), (y0 + n * tread, ztop - 0.25)],
             0.07, 0.1, M["trim_white"], bev=0.006)
    bal = []
    for k in range(n):
        for f in (0.25, 0.75):
            yy = y0 + (k + f) * tread
            zt = Z + (k + 1) * rise
            bal.append(((0.12, yy, zt), (0.12, yy, zt + 0.86 + 0.0)))
    _rods("hall_balusters", bal, 0.011, M["trim_white"], seg=8)
    S.tube("hall_banister", [(0.12, y0 - 0.1, Z + 1.0), (0.12, y0 + n * tread, ztop + 0.9)], 0.03, M["stair_wood"])
    S.box("hall_newel", (0.12, 0.12, 1.15), (0.12, y0 - 0.1, Z + 0.575), M["stair_wood"], bev=0.012)
    A.sphere("hall_newel_cap", 0.075, M["stair_wood"], (0.12, y0 - 0.1, Z + 1.2), scale=(1, 1, 0.7))
    # 라디에이터 (왼쪽 벽)
    rad = A.empty("hall_radiator", (-HALL_X + 0.12, 1.4, Z))
    for k in range(14):
        S.box("radiator_fin", (0.14, 0.045, 0.62), (0, k * 0.058, 0.4), M["radiator"], bev=0.016, seg=3, parent=rad)
    S.cyl("radiator_pipe", 0.02, 0.3, (0.02, -0.06, 0.15), M["radiator"], parent=rad)
    # 천장 펜던트
    S.cyl("hall_cord", 0.005, 0.5, (0, 1.8, Z + H - 0.25), M["iron"])
    A.sphere("hall_globe", 0.13, S.mat_emit("hall_globe_glow", (1.0, 0.75, 0.48), 6.0), (0, 1.8, Z + H - 0.6), scale=(1, 1, 0.85))
    # 복도 안 택배 (굴로 가져가기 전 쌓아 둔 것 같은 느낌용 여유 박스 1개)
    make_package("hall_box", (0.4, 0.3, 0.26), (-0.6, 3.6, Z), "kraft", R(20), mats=_pkg_mats(), seed=9)
    sd["anchors"]["hall_center"] = (0, 2.2, Z)
    sd["anchors"]["stair_bottom"] = (0.6, 2.2, Z)


def _light(sd, name, typ, loc, target=None, energy=100.0, color=(1, 1, 1), size=0.5, spot=None):
    ld = bpy.data.lights.new(name, typ)
    ld.energy = energy
    ld.color = color
    if typ == "AREA":
        ld.shape = "DISK"
        ld.size = size
    elif typ in ("POINT", "SPOT"):
        ld.shadow_soft_size = size
    elif typ == "SUN":
        ld.angle = size
    if spot and typ == "SPOT":
        ld.spot_size = spot
        ld.spot_blend = 0.6
    ob = A.link(bpy.data.objects.new(name, ld))
    ob.location = loc
    if target is not None:
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sd["lights"][name] = ob
    return ob


def light_ep2(mode="day", sd=None):
    """'day': 늦은 오후 햇살(따뜻한 썬) + 하늘 + 시트콤 키/필. 'night': 나트륨 가로등 + 현관 랜턴 + 푸른 달빛 + 복도 빛."""
    s = bpy.context.scene
    w = s.world or bpy.data.worlds.new("ep2_world")
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = _N(nt, "ShaderNodeOutputWorld")
    bg = _N(nt, "ShaderNodeBackground")
    _L(nt, bg.outputs[0], out.inputs[0])
    land = (0, -0.8, Z_LAND + 0.4)
    if mode == "day":
        sky = _N(nt, "ShaderNodeTexSky")
        for tname in ("NISHITA", "MULTIPLE_SCATTERING", "SINGLE_SCATTERING"):
            try:
                sky.sky_type = tname
                break
            except Exception:
                continue
        try:
            sky.sun_disc = False
        except Exception:
            pass
        sky.sun_elevation = R(30)
        sky.sun_rotation = R(200)
        _L(nt, sky.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = 0.12
        sun = _light(sd, "ep2_sun", "SUN", (0, 0, 10), energy=2.6, color=(1.0, 0.8, 0.58), size=R(1.5))
        sun.rotation_euler = (R(58), 0, R(-35))
        _light(sd, "ep2_key", "AREA", (-2.6, -5.2, 3.2), land, energy=380, color=(1.0, 0.84, 0.66), size=2.5)
        _light(sd, "ep2_fill", "AREA", (3.0, -4.5, 1.8), land, energy=110, color=(0.8, 0.88, 1.0), size=3.0)
        _light(sd, "ep2_hall", "POINT", (0, 1.8, Z_LAND + 2.4), energy=60, color=(1.0, 0.75, 0.5), size=0.15)
    else:
        bg.inputs[0].default_value = (0.008, 0.014, 0.035, 1)
        bg.inputs[1].default_value = 1.0
        _light(sd, "ep2_streetlamp", "SPOT", (-3.8, -5.6, 5.5), land, energy=3500, color=(1.0, 0.62, 0.3), size=0.2, spot=R(60))
        _light(sd, "ep2_moon", "AREA", (3.5, -5.0, 4.0), land, energy=220, color=(0.45, 0.6, 1.0), size=4.0)
        _light(sd, "ep2_porch", "POINT", (-0.98, -0.2, Z_LAND + 1.93), energy=40, color=(1.0, 0.68, 0.38), size=0.05)
        _light(sd, "ep2_key", "AREA", (-1.8, -4.4, 2.4), land, energy=160, color=(1.0, 0.8, 0.6), size=2.0)
        _light(sd, "ep2_hall", "POINT", (0, 1.8, Z_LAND + 2.4), energy=90, color=(1.0, 0.72, 0.45), size=0.15)
    return sd


# ================================================================ 테스트 렌더
if __name__ == "__main__":
    import time
    args = dict(a.split("=", 1) for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []))
    mode = args.get("mode", "day")
    pct = int(args.get("pct", 30))
    samples = int(args.get("samples", 20))
    fur = float(args.get("fur", 0.3))
    cams = args.get("cams", "test,turtle").split(",")
    out_dir = "/home/user/dejalal/build/assets"
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sd = build_ep2_set(mode)
    AN = sd["anchors"]
    honey = A.build_honey(AN["honey_mark"], turn=R(-25), fur=fur > 0, fur_density=fur)
    adele = A.build_adele(AN["adele_mark"], turn=R(15))
    A.set_expression(honey, "deadpan")
    A.set_expression(adele, "shock")
    tur = build_turtle(AN["turtle_mark"], turn=R(-35))
    turtle_neck(tur, 1.0)
    tur.head.rotation_euler = (R(8), 0, R(-15))
    print(f"build {time.time() - t0:.1f}s")
    s = bpy.context.scene
    s.cycles.samples = samples
    s.render.resolution_percentage = pct
    s.render.threads_mode = "FIXED"
    s.render.threads = 4
    for key in cams:
        if key == "turtle":
            # 거북 클로즈업 (1:1 로 따로)
            sd["cams"]["turtle_cu"] = ((AN["turtle_mark"][0] - 0.3, AN["turtle_mark"][1] - 0.2, Z_LAND + 0.11),
                                       (AN["turtle_mark"][0] + 0.0, AN["turtle_mark"][1] - 0.02, Z_LAND + 0.045), 50)
            S.make_camera(sd, "turtle_cu", dof=True, fstop=8.0)
            s.render.filepath = os.path.join(out_dir, f"ep2_turtle{args.get('tag', '')}.png")
        else:
            S.make_camera(sd, key, dof=False)
            s.render.filepath = os.path.join(out_dir, f"ep2{'' if key == 'test' else '_' + key}{args.get('tag', '')}.png")
        t1 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"render {key}: {time.time() - t1:.1f}s -> {s.render.filepath}")
