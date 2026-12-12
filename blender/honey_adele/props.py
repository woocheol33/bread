"""허니 & 아델 — EP1 소품 (실사풍, 실제 크기, 미터 단위).

모든 함수는 부모로 삼을 수 있는 루트 오브젝트를 돌려준다:
    ob = P.honey_jar(loc=(x, y, z), rot=(rx, ry, rz), parent=None)
루트 원점은 대부분 '바닥에 닿는 아래 중심' (z=0 이 받침면). 예외는 각 함수 docstring 참고.
앞(카메라 쪽)은 로컬 -Y.

애니메이션용 하위 부품은 part(root, 'name') 으로 찾는다 (오브젝트 커스텀 속성 ["part"]):
    pizza_box_contract : 'clause3'(찢어지는 조각, 원점=찢김선 중앙), 'clause4'(숨김), 'stamp'(숨김 공증 도장 자국)
    honey_jar          : 'lid', 'honey', 'label'
    rubber_snake       : 'head'
    padlock            : 'shackle' (원점=왼쪽 다리 위; +Z 로 0.008 올린 뒤 Z 회전하면 열림)
    bee                : 'wing_L', 'wing_R' → bee_flap(bee, frame) 로 날갯짓
    adele_backpack     : 'strap_L', 'strap_R', 'handle', 'pebbles'
    bottlecap_stamp    : 'cap', 'handle'
    spoon              : 'honey' (honey=True 일 때)

사용 예:
    import props as P
    nest = P.pebble_nest((1.2, 1.6, 0))
    jar = P.honey_jar((1.2, 1.6, 0.0)); P.part(jar, 'lid').location.z += 0.02
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animals as A  # noqa: E402

R = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_HAND = os.path.join(HERE, "fonts", "NanumPenScript-Regular.ttf")   # OFL, 손글씨
FONT_HAND_FALLBACK = "/usr/share/fonts/truetype/nanum/NanumSquareRoundR.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SEAL = "/usr/share/fonts/truetype/nanum/NanumMyeongjoBold.ttf"


# ===================================================================== 기본 헬퍼
def _font(path, fallback=FONT_HAND_FALLBACK):
    p = path if os.path.exists(path) else fallback
    return bpy.data.fonts.load(p, check_existing=True)


def _place(ob, loc, rot, parent):
    ob.location = loc
    ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    return ob


def _root(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, size=0.05):
    e = A.link(bpy.data.objects.new(name, None))
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = size
    return _place(e, loc, rot, parent)


def _tag(ob, key):
    ob["part"] = key
    return ob


def part(root, key):
    """루트 아래(재귀)에서 ["part"] == key 인 오브젝트."""
    stack = [root]
    while stack:
        o = stack.pop()
        if o.get("part") == key:
            return o
        stack.extend(o.children)
    return None


def _obj_from_bm(name, bm, mats, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    ob = A.link(bpy.data.objects.new(name, me))
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    return _place(ob, loc, rot, parent)


def _mesh(name, verts, faces, mats, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True, uvs=None, mat_idx=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    if uvs is not None:
        uvl = me.uv_layers.new(name="UVMap")
        k = 0
        for poly in me.polygons:
            for li in poly.loop_indices:
                uvl.data[li].uv = uvs[k]
                k += 1
    if mat_idx is not None:
        for poly, mi in zip(me.polygons, mat_idx):
            poly.material_index = mi
    me.validate()
    for p in me.polygons:
        p.use_smooth = smooth
    ob = A.link(bpy.data.objects.new(name, me))
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    return _place(ob, loc, rot, parent)


def _mod_subsurf(ob, lv=2):
    m = ob.modifiers.new("subd", "SUBSURF")
    m.levels = min(lv, 2)
    m.render_levels = lv
    return ob


def _mod_bevel(ob, w, seg=3):
    m = ob.modifiers.new("bevel", "BEVEL")
    m.width = w
    m.segments = seg
    m.limit_method = "ANGLE"
    m.angle_limit = R(35)
    m.harden_normals = True
    return ob


def _mod_solidify(ob, t, offset=-1.0):
    m = ob.modifiers.new("solid", "SOLIDIFY")
    m.thickness = t
    m.offset = offset
    m.use_even_offset = True
    return ob


def lathe(name, profile, mats, seg=48, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True,
          rfun=None, mat_of=None):
    """profile: [(r, z), ...] — r==0 인 끝점은 축 위의 극점으로 닫힌다.
    rfun(r, z, theta) -> r' 로 반지름을 변형할 수 있다 (톱니·널링).
    mat_of(i) -> profile 구간 i 의 재질 인덱스."""
    verts, faces, midx = [], [], []
    rings = []
    for (r, z) in profile:
        if r <= 1e-9:
            verts.append((0, 0, z))
            rings.append([len(verts) - 1] * seg)
        else:
            idx = []
            for j in range(seg):
                th = 2 * math.pi * j / seg
                rr = rfun(r, z, th) if rfun else r
                verts.append((rr * math.sin(th), -rr * math.cos(th), z))
                idx.append(len(verts) - 1)
            rings.append(idx)
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for j in range(seg):
            k = (j + 1) % seg
            f = [a[j], a[k], b[k], b[j]]
            # 극점 퇴화 제거
            ff = []
            for v in f:
                if v not in ff:
                    ff.append(v)
            if len(ff) >= 3:
                faces.append(ff)
                midx.append(mat_of(i) if mat_of else 0)
    return _mesh(name, verts, faces, mats, parent, loc, rot, smooth, mat_idx=midx)


def sweep(name, path, radii, mats, ref=None, seg=12, parent=None, loc=(0, 0, 0), caps=True, uv_scale=1.0):
    """경로를 따라 타원 단면(rx: 기준벡터 방향, ry: 그 수직)을 쓸어 만든 관 + UV(u=호 길이, v=둘레)."""
    n = len(path)
    rings = []
    s_acc, lens = 0.0, [0.0]
    for i in range(1, n):
        s_acc += (path[i] - path[i - 1]).length
        lens.append(s_acc)
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        rv = ref(p, i) if callable(ref) else (ref or Vector((0, 0, 1)))
        sd = (rv - t * rv.dot(t))
        if sd.length < 1e-6:
            sd = t.orthogonal()
        sd.normalize()
        up = t.cross(sd).normalized()
        rx, ry = radii[i]
        rings.append([p + sd * (rx * math.cos(2 * math.pi * j / seg)) + up * (ry * math.sin(2 * math.pi * j / seg))
                      for j in range(seg)])
    verts = [v for r in rings for v in r]
    faces, uvs = [], []
    for i in range(n - 1):
        for j in range(seg):
            k = (j + 1) % seg
            faces.append((i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j))
            u0, u1 = lens[i] * uv_scale, lens[i + 1] * uv_scale
            v0, v1 = j / seg, (j + 1) / seg
            uvs += [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
    if caps:
        for i, rev in ((0, True), (n - 1, False)):
            c = len(verts)
            verts.append(sum(rings[i], Vector()) / seg)
            for j in range(seg):
                k = (j + 1) % seg
                f = (c, i * seg + k, i * seg + j) if rev else (c, i * seg + j, i * seg + k)
                faces.append(f)
                u = lens[i] * uv_scale
                uvs += [(u, 0.5), (u, 0.5), (u, 0.5)]
    return _mesh(name, verts, faces, mats, parent, loc, uvs=uvs)


def superellipsoid(name, size, mats, e=0.35, seg=32, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), deform=None):
    """size=(x,y,z) 전체 크기. e<1 이면 둥근 상자. deform(Vector)->Vector."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0)
    sx, sy, sz = (s / 2 for s in size)
    for v in bm.verts:
        c = v.co
        p = Vector((math.copysign(abs(c.x) ** e, c.x) * sx, math.copysign(abs(c.y) ** e, c.y) * sy,
                    math.copysign(abs(c.z) ** e, c.z) * sz))
        v.co = deform(p) if deform else p
    return _obj_from_bm(name, bm, mats, parent, loc, rot)


def _text(name, body, size, mat, font=FONT_HAND, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), align="CENTER",
          extrude=0.0, spacing=1.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    cu.space_character = spacing
    cu.font = _font(font)
    ob = A.link(bpy.data.objects.new(name, cu))
    ob.data.materials.append(mat)
    return _place(ob, loc, rot, parent)


def _text_mesh(name, body, size, mat, font, parent=None):
    """글자를 메시로 바꿔 돌려준다 (원통에 감을 때)."""
    t = _text(name + "_tmp", body, size, mat, font)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(dg))
    bpy.data.objects.remove(t)
    me.name = name
    ob = A.link(bpy.data.objects.new(name, me))
    me.materials.clear()
    me.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _wrap_cyl(ob, radius, z0=0.0, cuts=2):
    """평평한 글자 메시를 반지름 radius(숫자 또는 z->r 함수) 원통 표면에 감는다 (정면 -Y)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    if cuts:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=False)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for v in bm.verts:
        x, z = v.co.x, v.co.y + z0   # 텍스트는 XY 에 만들어진다 → (x, y) 를 (호, 높이) 로
        rr = radius(z) if callable(radius) else radius
        th = x / rr
        v.co = Vector((rr * math.sin(th), -rr * math.cos(th), z))
    bm.to_mesh(ob.data)
    bm.free()
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


# ===================================================================== 노드 헬퍼
def _N(nt, typ, inp=None, **attrs):
    n = nt.nodes.new(typ)
    for k, v in attrs.items():
        setattr(n, k, v)
    for k, v in (inp or {}).items():
        n.inputs[k].default_value = v
    return n


def _L(nt, a, b):
    nt.links.new(a, b)


def _newmat(name):
    """같은 이름의 소품 재질은 한 번만 만든다."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m, None, None
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]


def _set(b, **kw):
    names = {"base": "Base Color", "rough": "Roughness", "metal": "Metallic", "ior": "IOR", "trans": "Transmission Weight",
             "coat": "Coat Weight", "coat_rough": "Coat Roughness", "sss": "Subsurface Weight", "sss_scale": "Subsurface Scale",
             "sss_radius": "Subsurface Radius", "sheen": "Sheen Weight", "sheen_rough": "Sheen Roughness",
             "spec": "Specular IOR Level", "alpha": "Alpha", "aniso": "Anisotropic", "film": "Thin Film Thickness",
             "emit": "Emission Color", "emit_s": "Emission Strength"}
    for k, v in kw.items():
        inp = b.inputs[names[k]]
        if isinstance(v, tuple) and len(v) == 3 and inp.type == "RGBA":
            v = (*v, 1)
        inp.default_value = v


def _ramp(nt, src, stops, interp="LINEAR"):
    r = _N(nt, "ShaderNodeValToRGB")
    r.color_ramp.interpolation = interp
    el = r.color_ramp.elements

    def col(c):
        return (*c, 1) if len(c) == 3 else c
    el[0].position, el[0].color = stops[0][0], col(stops[0][1])
    el[1].position, el[1].color = stops[-1][0], col(stops[-1][1])
    for pos, c in stops[1:-1]:
        el.new(pos).color = col(c)
    _L(nt, src, r.inputs[0])
    return r.outputs[0]


def _mix(nt, fac, a, b, mode="MIX"):
    m = _N(nt, "ShaderNodeMix", data_type="RGBA", blend_type=mode)
    for i, v in ((6, a), (7, b)):
        if isinstance(v, tuple):
            m.inputs[i].default_value = (*v, 1) if len(v) == 3 else v
        else:
            _L(nt, v, m.inputs[i])
    if isinstance(fac, (int, float)):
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


def _coord(nt, kind="Object", scale=None):
    tc = _N(nt, "ShaderNodeTexCoord")
    src = tc.outputs[kind]
    if scale:
        mp = _N(nt, "ShaderNodeMapping")
        mp.inputs["Scale"].default_value = scale if isinstance(scale, tuple) else (scale, scale, scale)
        _L(nt, src, mp.inputs["Vector"])
        src = mp.outputs[0]
    return src


def _noise(nt, vec, scale, detail=4.0, rough=0.55, dist=0.0, out="Fac"):
    n = _N(nt, "ShaderNodeTexNoise", inp={"Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": dist})
    if vec is not None:
        _L(nt, vec, n.inputs["Vector"])
    return n.outputs[out]


def _voronoi(nt, vec, scale, feature="F1", out="Distance", rnd=1.0):
    n = _N(nt, "ShaderNodeTexVoronoi", feature=feature)
    n.inputs["Scale"].default_value = scale
    n.inputs["Randomness"].default_value = rnd
    if vec is not None:
        _L(nt, vec, n.inputs["Vector"])
    return n.outputs[out]


def _bump(nt, b, height, strength, dist=0.001, normal=None):
    bp = _N(nt, "ShaderNodeBump", inp={"Strength": strength, "Distance": dist})
    _L(nt, height, bp.inputs["Height"])
    if normal is not None:
        _L(nt, normal, bp.inputs["Normal"])
    _L(nt, bp.outputs[0], b.inputs["Normal"])
    if "Coat Normal" in b.inputs:
        pass
    return bp.outputs[0]


def _sep(nt, vec):
    s = _N(nt, "ShaderNodeSeparateXYZ")
    _L(nt, vec, s.inputs[0])
    return s


def _objrand(nt):
    return _N(nt, "ShaderNodeObjectInfo").outputs["Random"]


# ===================================================================== 재질
def mat_pebble():
    """강자갈: 오브젝트마다 색이 다르다(Object Info Random) — 회색·갈색·황갈·슬레이트, 화강암 반점, 은은한 윤기."""
    m, nt, b = _newmat("prop_pebble")
    if nt is None:
        return m
    rnd = _objrand(nt)
    v = _coord(nt, "Object")
    base = _ramp(nt, rnd, [(0.0, (0.20, 0.19, 0.18)), (0.14, (0.34, 0.28, 0.22)), (0.28, (0.11, 0.105, 0.10)),
                           (0.42, (0.40, 0.38, 0.35)), (0.56, (0.29, 0.20, 0.14)), (0.70, (0.16, 0.18, 0.20)),
                           (0.84, (0.38, 0.32, 0.25)), (1.0, (0.26, 0.25, 0.23))], "CONSTANT")
    # 중간 얼룩 (색 변화) + 미세 반점
    mott = _noise(nt, v, 55.0, 5.0, 0.6)
    mottc = _ramp(nt, mott, [(0.3, (0.78, 0.78, 0.78)), (0.7, (1.18, 1.15, 1.1))])
    c1 = _mix(nt, 1.0, base, mottc, "MULTIPLY")
    speck = _voronoi(nt, v, 420.0, "F1", "Distance")
    sp = _ramp(nt, speck, [(0.0, (0.05, 0.05, 0.05)), (0.18, (1, 1, 1))], "LINEAR")
    c2 = _mix(nt, 0.55, c1, sp, "MULTIPLY")
    light = _noise(nt, v, 900.0, 2.0, 0.5)
    lc = _ramp(nt, light, [(0.62, (0, 0, 0)), (0.7, (0.55, 0.52, 0.48))])
    c3 = _mix(nt, 0.6, c2, lc, "SCREEN")
    _L(nt, c3, b.inputs["Base Color"])
    rough = _math(nt, "ADD", _math(nt, "MULTIPLY", rnd, 0.22), 0.24)
    rn = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", mott, 0.12))
    _L(nt, rn, b.inputs["Roughness"])
    h = _math(nt, "ADD", _noise(nt, v, 700.0, 3.0, 0.6), _math(nt, "MULTIPLY", speck, 0.4))
    _bump(nt, b, h, 0.12, 0.0004)
    _set(b, spec=0.45)
    return m


def mat_pebble_shiny():
    m, nt, b = _newmat("prop_pebble_shiny")
    if nt is None:
        return m
    v = _coord(nt, "Object")
    n = _noise(nt, v, 40.0, 6.0, 0.6, 1.5)
    c = _ramp(nt, n, [(0.25, (0.06, 0.07, 0.07)), (0.55, (0.14, 0.16, 0.15)), (0.75, (0.22, 0.24, 0.22))])
    # 가는 흰 석영 줄
    w = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="DIAGONAL",
           inp={"Scale": 9.0, "Distortion": 6.0, "Detail": 3.0, "Detail Scale": 1.5})
    _L(nt, v, w.inputs["Vector"])
    vein = _ramp(nt, w.outputs["Fac"], [(0.0, (0, 0, 0)), (0.03, (0, 0, 0)), (0.06, (1, 1, 1)), (0.09, (0, 0, 0))])
    col = _mix(nt, _math(nt, "MULTIPLY", _sep(nt, vein).outputs[0], 0.8), c, (0.78, 0.76, 0.72))
    _L(nt, col, b.inputs["Base Color"])
    _set(b, rough=0.12, coat=0.6, coat_rough=0.05, spec=0.6)
    _bump(nt, b, _noise(nt, v, 300.0, 2.0), 0.03, 0.0002)
    return m


def mat_canvas(name, color):
    """두꺼운 캔버스/나일론 천: 직조 범프, 실밥 결, 시트 광택, 해진 얼룩."""
    m, nt, b = _newmat(name)
    if nt is None:
        return m
    v = _coord(nt, "Object")
    s = _sep(nt, v)
    wx = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", inp={"Scale": 450.0, "Distortion": 0.3})
    wz = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", inp={"Scale": 450.0, "Distortion": 0.3})
    _L(nt, v, wx.inputs["Vector"])
    _L(nt, v, wz.inputs["Vector"])
    weave = _math(nt, "MULTIPLY", wx.outputs["Fac"], wz.outputs["Fac"])
    dirt = _noise(nt, v, 18.0, 5.0, 0.6)
    dc = _ramp(nt, dirt, [(0.35, (1, 1, 1)), (0.75, (0.72, 0.68, 0.62))])
    col = _mix(nt, 1.0, color, dc, "MULTIPLY")
    col = _mix(nt, 0.12, col, _ramp(nt, weave, [(0, (0.5, 0.5, 0.5)), (1, (1.1, 1.1, 1.1))]), "MULTIPLY")
    _L(nt, col, b.inputs["Base Color"])
    _set(b, rough=0.78, sheen=0.5, sheen_rough=0.4, spec=0.35)
    _bump(nt, b, _math(nt, "ADD", weave, _math(nt, "MULTIPLY", dirt, 0.4)), 0.35, 0.0006)
    _ = s
    return m


def mat_webbing():
    m, nt, b = _newmat("prop_webbing")
    if nt is None:
        return m
    v = _coord(nt, "UV")
    w = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Y", inp={"Scale": 60.0, "Distortion": 0.1})
    _L(nt, v, w.inputs["Vector"])
    w2 = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", inp={"Scale": 900.0})
    _L(nt, v, w2.inputs["Vector"])
    h = _math(nt, "ADD", w.outputs["Fac"], _math(nt, "MULTIPLY", w2.outputs["Fac"], 0.6))
    _set(b, base=(0.025, 0.025, 0.028), rough=0.6, sheen=0.6, sheen_rough=0.3)
    _bump(nt, b, h, 0.4, 0.0005)
    return m


def mat_plastic(name, color, rough=0.35):
    m, nt, b = _newmat(name)
    if nt is None:
        return m
    v = _coord(nt, "Object")
    _set(b, base=color, rough=rough, spec=0.5)
    _bump(nt, b, _noise(nt, v, 800.0, 2.0), 0.05, 0.0002)
    return m


def mat_metal(name, color, rough=0.18, scratch=0.15, aniso=0.0):
    """금속: 미세 스크래치(롤링 노이즈)로 거칠기 변화."""
    m, nt, b = _newmat(name)
    if nt is None:
        return m
    v = _coord(nt, "Object")
    sc = _N(nt, "ShaderNodeMapping")
    sc.inputs["Scale"].default_value = (1.0, 1.0, 40.0)
    _L(nt, v, sc.inputs["Vector"])
    n = _noise(nt, sc.outputs[0], 300.0, 3.0, 0.7)
    r = _ramp(nt, n, [(0.35, (rough, rough, rough)), (0.75, (rough + scratch, rough + scratch, rough + scratch))])
    _L(nt, _sep(nt, r).outputs[0], b.inputs["Roughness"])
    smudge = _noise(nt, v, 25.0, 4.0, 0.6)
    col = _mix(nt, 1.0, color, _ramp(nt, smudge, [(0.4, (1, 1, 1)), (0.8, (0.82, 0.8, 0.77))]), "MULTIPLY")
    _L(nt, col, b.inputs["Base Color"])
    _set(b, metal=1.0, aniso=aniso)
    _bump(nt, b, n, 0.03, 0.0002)
    return m


def mat_honey():
    """꿀(닫힌 부피): 투과 + 호박색 부피 흡수."""
    m, nt, b = _newmat("prop_honey")
    if nt is None:
        return m
    _set(b, base=(1.0, 0.86, 0.55), trans=1.0, ior=1.49, rough=0.03, spec=0.55)
    ab = _N(nt, "ShaderNodeVolumeAbsorption", inp={"Color": (1.0, 0.62, 0.12, 1), "Density": 9.0})
    _L(nt, ab.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    return m


def mat_honey_thin():
    """얇은 꿀 표면(벌집 칸 속, 흘러내림): 부피 없이 짙은 호박색 광택."""
    m, nt, b = _newmat("prop_honey_thin")
    if nt is None:
        return m
    v = _coord(nt, "Object")
    n = _noise(nt, v, 120.0, 3.0)
    col = _ramp(nt, n, [(0.3, (0.50, 0.19, 0.012)), (0.7, (0.78, 0.36, 0.03))])
    _L(nt, col, b.inputs["Base Color"])
    _set(b, trans=0.25, ior=1.49, rough=0.03, coat=1.0, coat_rough=0.01, sss=0.6, sss_scale=0.006,
         sss_radius=(1.0, 0.4, 0.08))
    return m


def mat_wax(name="prop_wax", color=(0.72, 0.45, 0.12)):
    m, nt, b = _newmat(name)
    if nt is None:
        return m
    v = _coord(nt, "Object")
    n = _noise(nt, v, 250.0, 4.0, 0.6)
    col = _mix(nt, 1.0, color, _ramp(nt, n, [(0.3, (0.85, 0.8, 0.75)), (0.7, (1.12, 1.08, 1.0))]), "MULTIPLY")
    _L(nt, col, b.inputs["Base Color"])
    _set(b, rough=0.42, sss=0.5, sss_scale=0.003, sss_radius=(1.0, 0.6, 0.25), spec=0.5)
    _bump(nt, b, n, 0.2, 0.0002)
    return m


def mat_glass(name="prop_glass", tint=(0.97, 0.99, 0.97)):
    m, nt, b = _newmat(name)
    if nt is None:
        return m
    v = _coord(nt, "Object")
    smudge = _noise(nt, v, 30.0, 5.0, 0.7)
    r = _ramp(nt, smudge, [(0.5, (0.0, 0, 0)), (0.75, (0.08, 0, 0))])
    _L(nt, _sep(nt, r).outputs[0], b.inputs["Roughness"])
    _set(b, base=tint, trans=1.0, ior=1.5, spec=0.5)
    return m


def mat_paper(name, color, rough=0.75):
    m, nt, b = _newmat(name)
    if nt is None:
        return m
    v = _coord(nt, "Object")
    n = _noise(nt, v, 900.0, 4.0, 0.7)
    col = _mix(nt, 1.0, color, _ramp(nt, _noise(nt, v, 40.0, 3.0), [(0.3, (1, 1, 1)), (0.8, (0.9, 0.86, 0.8))]),
               "MULTIPLY")
    _L(nt, col, b.inputs["Base Color"])
    _set(b, rough=rough, sheen=0.25, spec=0.35)
    _bump(nt, b, n, 0.15, 0.0002)
    return m


def mat_ink(name, color, rough=0.45, patchy=0.0):
    """잉크(마커·인주). patchy>0 이면 도장처럼 군데군데 빠진다."""
    m, nt, b = _newmat(name)
    if nt is None:
        return m
    _set(b, base=color, rough=rough, spec=0.4)
    v = _coord(nt, "Object")
    if patchy:
        n = _noise(nt, v, 300.0, 6.0, 0.7)
        a = _ramp(nt, n, [(0.3 + patchy * 0.25, (0, 0, 0)), (0.42 + patchy * 0.25, (1, 1, 1))])
        _L(nt, _sep(nt, a).outputs[0], b.inputs["Alpha"])
    else:
        n = _noise(nt, v, 600.0, 3.0, 0.6)
        col = _mix(nt, 1.0, color, _ramp(nt, n, [(0.3, (0.7, 0.7, 0.7)), (0.75, (1.4, 1.4, 1.4))]), "MULTIPLY")
        _L(nt, col, b.inputs["Base Color"])
    return m


def mat_cardboard():
    """피자 상자 안쪽 크라프트지: 섬유 결, 골판 요철, 동그란 기름 자국(피자 닿은 자리), 얼룩."""
    m, nt, b = _newmat("prop_cardboard")
    if nt is None:
        return m
    v = _coord(nt, "Object")
    s = _sep(nt, v)
    fib = _noise(nt, _coord(nt, "Object", (1.0, 6.0, 1.0)), 160.0, 8.0, 0.7)
    base = _ramp(nt, fib, [(0.3, (0.36, 0.23, 0.12)), (0.7, (0.46, 0.31, 0.18))])
    # 피자가 닿았던 원형 기름 자국: 반지름 ~0.16 의 고리 + 노이즈
    r = _N(nt, "ShaderNodeVectorMath", operation="LENGTH")
    cx = _N(nt, "ShaderNodeCombineXYZ")
    _L(nt, s.outputs["X"], cx.inputs["X"])
    _L(nt, s.outputs["Y"], cx.inputs["Y"])
    _L(nt, cx.outputs[0], r.inputs[0])
    gn = _noise(nt, v, 9.0, 6.0, 0.65)
    rr = _math(nt, "ADD", r.outputs["Value"], _math(nt, "MULTIPLY", gn, 0.05))
    ring = _ramp(nt, rr, [(0.13, (0, 0, 0)), (0.165, (1, 1, 1)), (0.19, (0, 0, 0))])
    spots = _ramp(nt, _noise(nt, v, 14.0, 5.0, 0.6), [(0.6, (0, 0, 0)), (0.7, (0.8, 0.8, 0.8))])
    grease = _math(nt, "MULTIPLY", _math(nt, "ADD", _sep(nt, ring).outputs[0], _sep(nt, spots).outputs[0], True), 0.55)
    col = _mix(nt, grease, base, (0.30, 0.17, 0.07))
    _L(nt, col, b.inputs["Base Color"])
    rough = _math(nt, "SUBTRACT", 0.82, _math(nt, "MULTIPLY", grease, 0.45))
    _L(nt, rough, b.inputs["Roughness"])
    corr = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", inp={"Scale": 70.0})
    _L(nt, v, corr.inputs["Vector"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", corr.outputs["Fac"], 0.25), fib)
    _bump(nt, b, h, 0.2, 0.0004)
    _set(b, sheen=0.2, spec=0.3)
    return m


def mat_cardboard_edge():
    m, nt, b = _newmat("prop_cardboard_edge")
    if nt is None:
        return m
    v = _coord(nt, "Object")
    n = _noise(nt, v, 1500.0, 6.0, 0.8)
    col = _ramp(nt, n, [(0.3, (0.52, 0.38, 0.22)), (0.7, (0.72, 0.58, 0.40))])
    _L(nt, col, b.inputs["Base Color"])
    _set(b, rough=0.95, sheen=0.6, sheen_rough=0.5)
    _bump(nt, b, n, 0.6, 0.0006)
    return m


def mat_cork():
    m, nt, b = _newmat("prop_cork")
    if nt is None:
        return m
    v = _coord(nt, "Object")
    vo = _voronoi(nt, v, 900.0, "F1", "Distance")
    n = _noise(nt, v, 300.0, 5.0, 0.7)
    col = _ramp(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", vo, 0.6), _math(nt, "MULTIPLY", n, 0.5)),
                [(0.15, (0.22, 0.12, 0.06)), (0.45, (0.55, 0.36, 0.2)), (0.8, (0.68, 0.48, 0.3))])
    _L(nt, col, b.inputs["Base Color"])
    _set(b, rough=0.88, spec=0.3)
    _bump(nt, b, _math(nt, "ADD", vo, n), 0.6, 0.0005)
    return m


def mat_ceramic(name="prop_ceramic", color=(0.40, 0.39, 0.36)):
    """얼룩 반점 유약 석기(오트밀 글레이즈): 돌처럼 보이는 게 개그 포인트."""
    m, nt, b = _newmat(name)
    if nt is None:
        return m
    v = _coord(nt, "Object")
    sp = _voronoi(nt, v, 260.0, "F1", "Distance", 1.0)
    spc = _ramp(nt, sp, [(0.0, (0.12, 0.1, 0.08)), (0.09, (0.12, 0.1, 0.08)), (0.13, (1, 1, 1))])
    n = _noise(nt, v, 35.0, 5.0)
    col = _mix(nt, 1.0, color, spc, "MULTIPLY")
    col = _mix(nt, 1.0, col, _ramp(nt, n, [(0.3, (0.86, 0.86, 0.86)), (0.7, (1.08, 1.06, 1.03))]), "MULTIPLY")
    _L(nt, col, b.inputs["Base Color"])
    _set(b, rough=0.3, coat=0.6, coat_rough=0.12, spec=0.5)
    _bump(nt, b, _noise(nt, v, 120.0, 3.0), 0.05, 0.0004)
    return m


def mat_rubber_snake():
    """장난감 고무뱀: 광택 초록 + 짙은 반점, 노란 배(UV v), 마디 링(UV u)."""
    m, nt, b = _newmat("prop_rubber_snake")
    if nt is None:
        return m
    uv = _coord(nt, "UV")
    s = _sep(nt, uv)
    vo = _voronoi(nt, _coord(nt, "UV", (55.0, 6.0, 1.0)), 1.0, "F1", "Distance")
    blot = _ramp(nt, vo, [(0.18, (1, 1, 1)), (0.3, (0, 0, 0))])
    green = _mix(nt, _sep(nt, blot).outputs[0], (0.09, 0.30, 0.04), (0.015, 0.07, 0.01))
    # 배: v ~ 0 / 1 (sweep 기준벡터 방향 = 배)
    belly = _math(nt, "MINIMUM", s.outputs["Y"], _math(nt, "SUBTRACT", 1.0, s.outputs["Y"]))
    bm_ = _ramp(nt, belly, [(0.1, (1, 1, 1)), (0.17, (0, 0, 0))])
    col = _mix(nt, _sep(nt, bm_).outputs[0], green, (0.62, 0.58, 0.12))
    _L(nt, col, b.inputs["Base Color"])
    rings = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", inp={"Scale": 1.0})
    mp = _N(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (110.0, 1.0, 1.0)
    _L(nt, uv, mp.inputs["Vector"])
    _L(nt, mp.outputs[0], rings.inputs["Vector"])
    _bump(nt, b, rings.outputs["Fac"], 0.25, 0.0006)
    _set(b, rough=0.32, coat=0.4, coat_rough=0.2, spec=0.55, sss=0.15, sss_scale=0.004,
         sss_radius=(0.4, 1.0, 0.3))
    return m


def mat_sardine():
    """정어리: 등 청록 금속광 → 은빛 배, 옆줄 검은 점, 젖은 코트."""
    m, nt, b = _newmat("prop_sardine")
    if nt is None:
        return m
    v = _coord(nt, "Object")
    s = _sep(nt, v)
    z = _math(nt, "ADD", _math(nt, "MULTIPLY", s.outputs["Z"], 40.0), 0.5)   # 몸 높이 ±0.013 → 0..1
    zn = _math(nt, "ADD", z, _math(nt, "MULTIPLY", _noise(nt, v, 60.0, 3.0), 0.1))
    col = _ramp(nt, zn, [(0.0, (0.82, 0.82, 0.84)), (0.5, (0.72, 0.74, 0.76)), (0.68, (0.25, 0.38, 0.42)),
                         (0.85, (0.04, 0.12, 0.16)), (1.0, (0.03, 0.06, 0.09))])
    # 옆줄 반점: y 방향 voronoi, z 밴드 마스크
    spots = _voronoi(nt, _coord(nt, "Object", (1.0, 1.0, 3.0)), 70.0, "F1", "Distance")
    sp = _ramp(nt, spots, [(0.12, (1, 1, 1)), (0.2, (0, 0, 0))])
    band = _ramp(nt, zn, [(0.6, (0, 0, 0)), (0.66, (1, 1, 1)), (0.72, (0, 0, 0))])
    msk = _math(nt, "MULTIPLY", _sep(nt, sp).outputs[0], _sep(nt, band).outputs[0])
    col = _mix(nt, msk, col, (0.02, 0.03, 0.04))
    scale_pat = _voronoi(nt, v, 900.0, "DISTANCE_TO_EDGE", "Distance")
    _L(nt, col, b.inputs["Base Color"])
    _set(b, metal=0.75, rough=0.22, coat=1.0, coat_rough=0.03, spec=0.6)
    _bump(nt, b, scale_pat, 0.12, 0.0003)
    return m


def mat_fin():
    m, nt, b = _newmat("prop_fin")
    if nt is None:
        return m
    v = _coord(nt, "Object")
    w = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Y", inp={"Scale": 300.0})
    _L(nt, v, w.inputs["Vector"])
    _set(b, base=(0.55, 0.58, 0.6), rough=0.25, trans=0.35, alpha=0.85, coat=0.7, spec=0.5)
    _bump(nt, b, w.outputs["Fac"], 0.2, 0.0002)
    return m


def mat_wood(name="prop_wood", color=(0.36, 0.2, 0.1), scale=1.0, coat=0.35, rough=0.4):
    """나무: 나이테 링(왜곡) + 결 노이즈 + 바니시."""
    m, nt, b = _newmat(name)
    if nt is None:
        return m
    v = _coord(nt, "Object", (1.0 * scale, 0.12 * scale, 1.0 * scale))
    w = _N(nt, "ShaderNodeTexWave", wave_type="RINGS", rings_direction="Y",
           inp={"Scale": 6.0, "Distortion": 6.0, "Detail": 3.0, "Detail Scale": 1.2})
    _L(nt, v, w.inputs["Vector"])
    g = _noise(nt, _coord(nt, "Object", (60.0 * scale, 1.5 * scale, 60.0 * scale)), 3.0, 6.0, 0.7)
    f = _math(nt, "ADD", _math(nt, "MULTIPLY", w.outputs["Fac"], 0.7), _math(nt, "MULTIPLY", g, 0.4))
    c0 = tuple(x * 0.7 for x in color)
    c1 = tuple(min(1, x * 1.25) for x in color)
    col = _ramp(nt, f, [(0.25, c0), (0.55, color), (0.9, c1)])
    _L(nt, col, b.inputs["Base Color"])
    _set(b, rough=rough, coat=coat, coat_rough=0.12, spec=0.5)
    _bump(nt, b, f, 0.08, 0.0005)
    return m


def mat_bee(part_):
    """벌: 'fuzz'(흉부 털 느낌), 'abdomen'(줄무늬), 'eye', 'wing', 'leg'."""
    name = "prop_bee_" + part_
    m, nt, b = _newmat(name)
    if nt is None:
        return m
    v = _coord(nt, "Object")
    if part_ == "fuzz":
        n = _noise(nt, v, 3000.0, 4.0, 0.8)
        col = _ramp(nt, n, [(0.3, (0.18, 0.11, 0.04)), (0.7, (0.55, 0.38, 0.14))])
        _L(nt, col, b.inputs["Base Color"])
        _set(b, rough=0.85, sheen=1.0, sheen_rough=0.3)
        _bump(nt, b, n, 0.8, 0.0002)
    elif part_ == "abdomen":
        s = _sep(nt, v)
        w = _N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Y", inp={"Scale": 1.0, "Distortion": 0.0})
        mp = _N(nt, "ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 230.0, 1.0)
        _L(nt, v, mp.inputs["Vector"])
        _L(nt, mp.outputs[0], w.inputs["Vector"])
        _ = s
        col = _ramp(nt, w.outputs["Fac"], [(0.0, (0.02, 0.015, 0.01)), (0.45, (0.02, 0.015, 0.01)),
                                           (0.52, (0.75, 0.45, 0.06)), (0.95, (0.85, 0.55, 0.1))])
        _L(nt, col, b.inputs["Base Color"])
        _set(b, rough=0.4, sheen=0.6, sheen_rough=0.3, coat=0.3)
        _bump(nt, b, _noise(nt, v, 4000.0, 3.0), 0.4, 0.0001)
    elif part_ == "eye":
        _set(b, base=(0.02, 0.018, 0.015), rough=0.15, coat=1.0)
        _bump(nt, b, _voronoi(nt, v, 9000.0, "DISTANCE_TO_EDGE"), 0.3, 0.0001)
    elif part_ == "wing":
        vo = _voronoi(nt, _coord(nt, "Object", (1.0, 0.45, 1.0)), 700.0, "DISTANCE_TO_EDGE", "Distance")
        vein = _ramp(nt, vo, [(0.0, (0.15, 0.1, 0.05)), (0.06, (0.85, 0.88, 0.9))])
        _L(nt, vein, b.inputs["Base Color"])
        alpha = _ramp(nt, vo, [(0.0, (0.9, 0, 0)), (0.06, (0.22, 0, 0))])
        _L(nt, _sep(nt, alpha).outputs[0], b.inputs["Alpha"])
        _set(b, rough=0.08, spec=0.6, film=380.0)
    else:  # leg
        _set(b, base=(0.03, 0.025, 0.02), rough=0.45, sheen=0.5)
    return m


# ===================================================================== 조약돌
def pebble(seed=0, size=0.035, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, shiny=False, flat=None, detail=3,
           name=None):
    """매끈한 강자갈. 원점=중심. size=가장 긴 지름(m). obj['half_h'] = 반높이(쌓을 때 사용)."""
    rng = random.Random(seed * 7919 + 13)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=0.5)
    fz = flat if flat is not None else rng.uniform(0.42, 0.68)
    sx, sy = 1.0, rng.uniform(0.68, 0.92)
    off = Vector((rng.uniform(-50, 50), rng.uniform(-50, 50), rng.uniform(-50, 50)))
    amp = 0.03 if shiny else rng.uniform(0.05, 0.11)
    # 한쪽이 살짝 넓은 달걀형
    egg = rng.uniform(-0.12, 0.12)
    for v in bm.verts:
        d = v.co.normalized()
        n = noise.noise(d * 1.6 + off) * amp + noise.noise(d * 3.5 + off * 1.3) * amp * 0.3
        p = d * (0.5 + n)
        p.x *= sx * (1 + egg * d.x)
        p.y *= sy
        p.z *= fz
        # 밑면은 살짝 납작 (바닥에 안정적으로)
        if p.z < 0:
            p.z *= 0.85
        v.co = p * size
    nm = name or f"pebble_{seed}"
    ob = _obj_from_bm(nm, bm, mat_pebble_shiny() if shiny else mat_pebble(), parent, loc, rot)
    zs = [v.co.z for v in ob.data.vertices]
    ob["half_h"] = (max(zs) - min(zs)) / 2
    ob["bottom"] = -min(zs)
    ob["radius"] = size * 0.5 * (1 + sy) / 2
    return ob


def shiniest_pebble(loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    """제일 반질반질한 돌 (컷 23 선물). 원점=중심, 지름 4.2cm. 어두운 녹회색 + 흰 석영 줄, 거울 같은 광택."""
    ob = pebble(seed=4242, size=0.042, loc=loc, rot=rot, parent=parent, shiny=True, flat=0.55, detail=4,
                name="pebble_shiniest")
    return _tag(ob, "shiniest")


def smallest_pebble(loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    """제일 작은 돌 (컷 15 가슴 위). 지름 1.6cm."""
    ob = pebble(seed=77, size=0.016, loc=loc, rot=rot, parent=parent, name="pebble_smallest")
    return _tag(ob, "smallest")


def _stack(placed, x, y, ob):
    """이미 놓인 돌 위에 얹힐 높이 계산 (간이 접촉)."""
    r_i, h_i = ob["radius"], ob["half_h"]
    z = ob["bottom"]
    for (px, py, pz, pr, ph) in placed:
        d = math.hypot(px - x, py - y)
        rs = (pr + r_i) * 0.9
        if d < rs:
            z = max(z, pz + (ph + h_i) * math.sqrt(max(0.0, 1 - (d / rs) ** 2)) * 0.8)
    return z


def pebble_pile(n=20, center=(0, 0, 0), radius=0.12, seed=1, size=(0.025, 0.048), parent=None, name="pebble_pile"):
    """조약돌 더미 (가운데가 봉긋). 루트=빈 오브젝트(바닥 중심). 자식 = 개별 돌(강체 붕괴용으로 각각 분리)."""
    root = _root(name, center, parent=parent)
    rng = random.Random(seed)
    placed = []
    sizes = sorted((rng.uniform(*size) for _ in range(n)), reverse=True)   # 큰 돌부터 깔고 작은 돌을 얹는다
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi)
        r = radius * math.sqrt(rng.random())
        if i < n * 0.6:
            r = radius * (0.35 + 0.65 * math.sqrt(rng.random()))
        x, y = r * math.cos(a), r * math.sin(a)
        ob = pebble(seed * 1000 + i, sizes[i], parent=root, name=f"{name}_{i:02d}")
        ob.rotation_euler = (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), rng.uniform(0, 2 * math.pi))
        z = _stack(placed, x, y, ob)
        ob.location = (x, y, z)
        placed.append((x, y, z, ob["radius"], ob["half_h"]))
    return root


def pebble_nest(center=(0, 0, 0), n=40, inner=0.11, outer=0.21, seed=5, parent=None, name="pebble_nest"):
    """아델리펭귄식 조약돌 둥지: 지름 ~0.45m 링, 가운데 오목 (꿀단지 r=0.038 이 쏙 들어감).
    루트 원점 = 둥지 중심 바닥 (꿀단지를 여기 두면 된다)."""
    root = _root(name, center, parent=parent)
    rng = random.Random(seed)
    placed = []
    # 바닥 깔개 몇 개(가운데 납작) + 링 2층
    order = []
    n_floor = 5
    for i in range(n_floor):
        a = rng.uniform(0, 2 * math.pi)
        order.append((0.05 * math.sqrt(rng.random()) + 0.06, a, (0.02, 0.03), 0.4))
    n_ring = n - n_floor
    for i in range(n_ring):
        a = 2 * math.pi * (i / n_ring) * 1.0 + rng.uniform(-0.08, 0.08) + (0.13 if i % 2 else 0)
        rr = rng.uniform(inner + 0.02, outer - 0.02) if i % 3 else rng.uniform(inner + 0.04, inner + 0.07)
        order.append((rr, a, (0.03, 0.05), None))
    for i, (rr, a, sz, fl) in enumerate(order):
        ob = pebble(seed * 1000 + i, rng.uniform(*sz), parent=root, flat=fl, name=f"{name}_{i:02d}")
        ob.rotation_euler = (rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), rng.uniform(0, 2 * math.pi))
        x, y = rr * math.cos(a), rr * math.sin(a)
        z = _stack(placed, x, y, ob)
        ob.location = (x, y, z)
        placed.append((x, y, z, ob["radius"], ob["half_h"]))
    return root


# ===================================================================== 배낭
def adele_backpack(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, color=(0.42, 0.045, 0.03), strap_depth=0.2,
                   n_poke=15, seed=3):
    """조약돌로 터질 듯한 아이용 배낭 (폭 0.21, 높이 0.27, 두께 0.13).
    루트 원점 = 등판 중심(착용자 등과 닿는 면). 멜빵은 -Y 로 strap_depth 만큼 돌아 나온다
    → 아델(앞 -Y)의 등(+Y 면)에 그대로 붙이면 된다. 위쪽 지퍼가 열려 돌이 삐져나와 있다."""
    root = _root("backpack", loc, rot, parent, 0.1)
    rng = random.Random(seed)
    W, D, H = 0.21, 0.13, 0.27
    fab = mat_canvas("prop_bp_canvas", color)
    fab2 = mat_canvas("prop_bp_canvas_dark", tuple(c * 0.55 for c in color))
    web = mat_webbing()
    zip_m = mat_metal("prop_zipper", (0.75, 0.72, 0.65), 0.3)
    blk = mat_plastic("prop_black_plastic", (0.02, 0.02, 0.022), 0.4)
    # 돌이 눌러 만든 불룩한 혹들
    bumps = []
    for i in range(48):
        th = rng.uniform(-math.pi * 0.8, math.pi * 0.8)   # 등판(-Y) 쪽은 제외
        bumps.append((Vector((math.sin(th) * W / 2, math.cos(th) * D / 2 + D / 2, rng.uniform(-H * 0.45, H * 0.4))),
                      rng.uniform(0.016, 0.026), rng.uniform(0.006, 0.011)))
    woff = Vector((rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50)))

    def deform(p):
        q = Vector((p.x, p.y + D / 2, p.z))
        # 아래가 무거워 처짐 + 앞쪽 배불뚝
        sag = 1 + 0.12 * max(0.0, -p.z / (H / 2))
        q.x *= sag
        if q.y > D / 2:
            q.y += 0.018 * (1 - (p.z / (H / 2)) ** 2) * (1 - (p.x / (W / 2)) ** 2)
        for c, r, a in bumps:
            d = (q - c).length
            if d < r * 1.8 and q.y > 0.01:
                nrm = Vector((q.x, q.y - D / 2, 0)).normalized()
                q += nrm * a * math.exp(-(d / r) ** 2 * 2)
        # 천 주름 (가로로 당겨진 결)
        q += Vector((0, 1 if q.y > D / 2 else -0.3, 0)) * 0.0022 * noise.noise(Vector((q.x * 30, q.y * 30, q.z * 9)) + woff)
        # 윗면 지퍼 입구는 살짝 벌어지게 꺼짐
        if p.z > H * 0.42 and abs(p.x) < W * 0.35:
            q.z -= 0.012 * (1 - abs(p.x) / (W * 0.35))
        return q
    body = superellipsoid("bp_body", (W, D, H), fab, e=0.32, seg=64, parent=root, loc=(0, 0, H / 2), deform=deform)
    _mod_subsurf(body, 1)
    # 앞주머니
    pk = superellipsoid("bp_pocket", (W * 0.72, 0.05, H * 0.42), fab, e=0.35, seg=40, parent=root,
                        loc=(0, D + 0.0, H * 0.3),
                        deform=lambda p: Vector((p.x, p.y + 0.004 * math.cos(p.x * 40) * math.cos(p.z * 30), p.z)))
    _mod_subsurf(pk, 1)
    # 주머니 테두리 파이핑 + 지퍼
    pip = [Vector((math.sin(t) * W * 0.36, D + 0.02 + 0.006 * math.cos(t), H * 0.3 + math.cos(t) * H * 0.2))
           for t in [math.pi * (-0.5 + i / 30) for i in range(31)]]
    sweep("bp_pocket_zip", pip, [(0.0028, 0.0028)] * len(pip), fab2, parent=root, seg=8)
    pull = A.cone("bp_pull", 0.004, 0.003, 0.02, zip_m, (W * 0.33, D + 0.028, H * 0.33), parent=root,
                  rot=(R(10), 0, 0), scale=(1, 0.35, 1), seg=8)
    pull.name = "bp_zip_pull"
    # 윗면 지퍼 입구: 어두운 안감 + 지퍼 두 줄
    mouth = superellipsoid("bp_mouth", (W * 0.62, D * 0.55, 0.01), A.principled("prop_bp_inside", (0.03, 0.02, 0.02), 0.9),
                           e=0.6, seg=24, parent=root, loc=(0, D / 2, H - 0.008))
    for s_ in (-1, 1):
        z = [Vector((x, D / 2 + s_ * D * 0.29, H - 0.009 + 0.006 * (1 - (x / (W * 0.33)) ** 2)))
             for x in [W * 0.33 * (-1 + 2 * i / 20) for i in range(21)]]
        sweep(f"bp_zip_{s_}", z, [(0.0025, 0.0018)] * len(z), zip_m, parent=root, seg=6)
    # 삐져나온 돌들
    pr = _tag(_root("bp_pebbles", (0, D / 2, H - 0.012), parent=root, size=0.03), "pebbles")
    placed = []
    for i in range(n_poke):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0, 0.05)
        x, y = rr * math.cos(a) * 1.25, rr * math.sin(a) * 0.55
        ob = pebble(900 + i, rng.uniform(0.03, 0.05), parent=pr, name=f"bp_pebble_{i}")
        ob.rotation_euler = (rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), rng.uniform(0, 6.28))
        z = _stack(placed, x, y, ob) - ob["bottom"] * 0.6
        ob.location = (x, y, z)
        placed.append((x, y, z, ob["radius"], ob["half_h"]))
    # 손잡이
    hp = [Vector((-0.03 + 0.06 * i / 12, -0.005, H - 0.004 + 0.022 * math.sin(math.pi * i / 12))) for i in range(13)]
    _tag(sweep("bp_handle", hp, [(0.009, 0.0018)] * len(hp), web, ref=Vector((0, 1, 0)), parent=root, seg=8), "handle")
    # 멜빵: 등판 위 → 앞으로 돌아 → 등판 아래
    for side, key in ((-1, "strap_L"), (1, "strap_R")):
        x0 = side * 0.045
        pts = []
        for i in range(25):
            t = i / 24
            ang = math.pi * t
            y = -strap_depth * math.sin(ang) - 0.004
            z = (H - 0.035) * (0.5 + 0.5 * math.cos(ang)) + 0.02 + 0.04 * math.sin(ang) ** 2
            x = x0 + side * 0.025 * math.sin(ang)
            pts.append(Vector((x, y, z)))
        rad = [(0.019 - 0.006 * (i / 24), 0.004 - 0.0015 * (i / 24)) for i in range(25)]
        st = sweep(f"bp_{key}", pts, rad, [web], ref=Vector((1, 0, 0)), parent=root, seg=10)
        _tag(st, key)
        # 길이 조절 버클
        bk = pts[17]
        A.sphere(f"bp_buckle_{key}", 0.012, blk, bk + Vector((0, -0.004, 0)), parent=st, scale=(1.0, 0.35, 0.75), seg=12)
    # 등판 패드
    pad = superellipsoid("bp_back_pad", (W * 0.8, 0.02, H * 0.75), fab2, e=0.3, seg=32, parent=root,
                         loc=(0, 0.004, H * 0.52))
    _mod_subsurf(pad, 1)
    return root


# ===================================================================== 컵받침
def coaster(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, kind="ceramic", seed=0):
    """둥근 컵받침 지름 10cm. kind='ceramic'(돌 같은 반점 유약 + 코르크 밑받침) | 'cork'.
    원점=바닥 중심. 아델이 돌로 착각하는 물건."""
    root = _root("coaster", loc, rot, parent, 0.05)
    cork = mat_cork()
    if kind == "cork":
        c = A.cone("coaster_cork", 0.05, 0.05, 0.006, cork, (0, 0, 0.003), parent=root, seg=64)
        _mod_bevel(c, 0.0012, 3)
        return root
    pad = A.cone("coaster_pad", 0.046, 0.046, 0.002, cork, (0, 0, 0.001), parent=root, seg=64)
    prof = [(0, 0.002), (0.047, 0.002), (0.0495, 0.0035), (0.0498, 0.0075), (0.0488, 0.0092), (0.046, 0.0094),
            (0.044, 0.0082), (0.0, 0.0082)]
    lathe("coaster_top", prof, mat_ceramic(), seg=72, parent=root)
    _ = pad
    return root


# ===================================================================== 벌집, 벌
def honeycomb_chunk(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, a=0.05, b=0.036, seed=2, capped=0.14, fill=0.85):
    """벌집 조각: 앞뒤로 열린 육각 칸(칸 지름 5.4mm), 꿀이 찬 칸 / 밀랍 뚜껑 칸, 아래로 흐르는 꿀 방울.
    판은 XZ 평면(칸 입구가 ±Y). 원점=중심. 크기 ~ 2a x 2b x 0.024."""
    root = _root("honeycomb", loc, rot, parent, 0.04)
    rng = random.Random(seed)
    rc = 0.0031
    ri = rc * 0.84
    h = 0.0115
    sept = 0.0004
    wax, capm, hon = mat_wax(), mat_wax("prop_wax_cap", (0.80, 0.62, 0.32)), mat_honey_thin()
    off = Vector((rng.uniform(0, 100), rng.uniform(0, 100), 0))

    def inside(x, z):
        n = noise.noise(Vector((x * 40, z * 40, 0)) + off) * 0.25 + noise.noise(Vector((x * 120, z * 120, 3)) + off) * 0.08
        return (x / a) ** 2 + (z / b) ** 2 + n < 1.0
    cells = {}
    N = int(a / rc) + 3
    for q in range(-N * 2, N * 2):
        for r in range(-N, N):
            x = rc * math.sqrt(3) * (q + r / 2)
            z = rc * 1.5 * r
            if abs(x) < a * 1.3 and abs(z) < b * 1.3 and inside(x, z):
                cells[(q, r)] = (x, z)
    nbr = [(1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1), (0, 1)]
    verts, faces, mi = [], [], []

    def hexpts(x, z, rad, y):
        return [Vector((x + rad * math.cos(R(30 + 60 * k)), y, z + rad * math.sin(R(30 + 60 * k)))) for k in range(6)]

    def add(pts, m):
        i0 = len(verts)
        verts.extend(pts)
        faces.append(tuple(range(i0, i0 + len(pts))))
        mi.append(m)
    # 꼭짓점 k 의 방향(30+60k) → 변 k 는 꼭짓점 k..k+1, 그 바깥 이웃 방향 = 60+60k
    dir_nb = {}
    for k in range(6):
        ang = R(60 + 60 * k)
        best = None
        for d in nbr:
            dx = rc * math.sqrt(3) * (d[0] + d[1] / 2)
            dz = rc * 1.5 * d[1]
            dd = math.atan2(dz, dx)
            if abs(math.atan2(math.sin(dd - ang), math.cos(dd - ang))) < 0.1:
                best = d
        dir_nb[k] = best
    for (q, r), (x, z) in cells.items():
        for sgn in (-1, 1):
            y_top = sgn * h
            y_bot = sgn * sept
            # 가장자리 칸은 약간 무너진 높이
            edge = any((q + d[0], r + d[1]) not in cells for d in nbr)
            yt = y_top * (rng.uniform(0.55, 0.9) if edge else rng.uniform(0.97, 1.0))
            o = hexpts(x, z, rc, yt)
            i_ = hexpts(x, z, ri, yt)
            for k in range(6):
                k2 = (k + 1) % 6
                add([o[k], o[k2], i_[k2], i_[k]], 0)
            ib = hexpts(x, z, ri, y_bot)
            for k in range(6):
                k2 = (k + 1) % 6
                add([i_[k], i_[k2], ib[k2], ib[k]], 0)
            add(ib, 0)
            roll = rng.random()
            if roll < capped and not edge:
                cp = hexpts(x, z, ri, yt * 0.97)
                c = Vector((x, yt * 0.97 + sgn * 0.0006, z))
                for k in range(6):
                    add([cp[k], cp[(k + 1) % 6], c], 1)
            elif roll < capped + fill * (1 - capped):
                lvl = rng.uniform(0.7, 1.0) * (0.6 if edge else 1.0)
                hp = hexpts(x, z, ri * 0.999, yt * lvl)
                c = Vector((x, yt * lvl - sgn * 0.0005, z))   # 오목한 메니스커스
                for k in range(6):
                    add([hp[k], hp[(k + 1) % 6], c], 2)
            # 바깥 벽
            for k in range(6):
                d = dir_nb[k]
                if d and (q + d[0], r + d[1]) not in cells:
                    k2 = (k + 1) % 6
                    ob_ = hexpts(x, z, rc, y_bot)
                    add([o[k2], o[k], ob_[k], ob_[k2]], 0)
    comb = _mesh("honeycomb_comb", verts, faces, [wax, capm, hon], parent=root, smooth=False, mat_idx=mi)
    bm = bmesh.new()
    bm.from_mesh(comb.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.00005)
    bm.to_mesh(comb.data)
    bm.free()
    # 아래로 흐르는 꿀 방울
    hm = mat_honey()
    for i in range(3):
        x = rng.uniform(-a * 0.6, a * 0.6)
        zb = -b * math.sqrt(max(0.05, 1 - (x / a) ** 2)) * 0.9
        ln = rng.uniform(0.008, 0.02)
        pts = [Vector((x, rng.uniform(-0.004, 0.004), zb + 0.003 - ln * t)) for t in [j / 10 for j in range(11)]]
        rad = [(0.0022 * (1 - 0.6 * math.sin(math.pi * t * 0.9)) + 0.0006, ) * 2 for t in [j / 10 for j in range(11)]]
        rad[-1] = (0.0001, 0.0001)
        rad[-2] = (0.0024, 0.0024)
        rad[-3] = (0.002, 0.002)
        d = sweep(f"honeycomb_drip_{i}", pts, rad, hm, parent=root, seg=10)
        _mod_subsurf(d, 1)
    return root


def bee(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, scale=1.0):
    """꿀벌 (몸길이 1.4cm × scale). 머리 -Y, 원점=흉부 중심. 날개 part 'wing_L','wing_R' → bee_flap()."""
    root = _root("bee", loc, rot, parent, 0.01)
    root.scale = (scale, scale, scale)
    fz, ab, ey, wg, lg = (mat_bee(k) for k in ("fuzz", "abdomen", "eye", "wing", "leg"))
    A.sphere("bee_thorax", 0.0029, fz, (0, 0, 0), parent=root, scale=(1, 1.08, 0.95), seg=20)
    A.sphere("bee_head", 0.0021, fz, (0, -0.0042, -0.0004), parent=root, scale=(1.15, 0.8, 1.05), seg=16)
    abd = A.sphere("bee_abdomen", 0.0034, ab, (0, 0.0062, -0.0012), parent=root, scale=(0.95, 1.45, 0.88), seg=24,
                   rot=(R(-12), 0, 0))
    # 꽁무니 침 쪽으로 가늘게
    for v in abd.data.vertices:
        if v.co.y > 0:
            k = 1 - 0.35 * (v.co.y / 0.0034) ** 2
            v.co.x *= k
            v.co.z *= k
    for s in (-1, 1):
        A.sphere(f"bee_eye_{s}", 0.0011, ey, (s * 0.0017, -0.0045, 0.0002), parent=root, scale=(0.6, 0.9, 1.3), seg=12)
        # 더듬이 (팔꿈치처럼 꺾임)
        pts = [Vector((s * 0.0007, -0.0060, 0.0006)), Vector((s * 0.0011, -0.0068, 0.0022)),
               Vector((s * 0.0016, -0.0074, 0.0034)), Vector((s * 0.0021, -0.0090, 0.0036)),
               Vector((s * 0.0025, -0.0105, 0.0030))]
        sweep(f"bee_ant_{s}", pts, [(0.00022, 0.00022)] * 5, lg, parent=root, seg=6)
        # 다리 3쌍
        for j, (yy, spread) in enumerate(((-0.0016, -0.6), (0.0002, 0.0), (0.0018, 0.6))):
            p0 = Vector((s * 0.0016, yy, -0.0018))
            p1 = p0 + Vector((s * 0.0025, spread * 0.002, -0.0008))
            p2 = p1 + Vector((s * 0.0008, spread * 0.0025 + 0.001 * j, -0.0032))
            p3 = p2 + Vector((s * 0.0004, 0.0012 * (j - 0.5), -0.0006))
            rr = 0.00028 if j < 2 else 0.0004
            sweep(f"bee_leg_{s}_{j}", [p0, p1, p2, p3], [(rr, rr)] * 3 + [(rr * 0.6,) * 2], lg, parent=root, seg=6)
    # 날개 (앞날개 + 뒷날개), 각 쪽을 한 피벗에
    for s, key in ((-1, "wing_L"), (1, "wing_R")):
        piv = _tag(_root(f"bee_{key}", (s * 0.0012, -0.0005, 0.0026), parent=root, size=0.004), key)

        def wing(nm, length, width, ang, pos):
            pts = []
            for i in range(28):
                t = 2 * math.pi * i / 28
                x = (math.cos(t) * 0.5 + 0.5) * length
                y = math.sin(t) * width * (0.55 + 0.45 * math.cos(t) ** 2) * (1 if math.sin(t) > 0 else 0.8)
                pts.append(Vector((x, y, 0)))
            mat = Matrix.Rotation(ang, 3, "Z")
            vv = [mat @ p + Vector(pos) for p in pts]
            ob = _mesh(nm, vv + [Vector(pos) + mat @ Vector((length * 0.45, 0, 0))],
                       [(i, (i + 1) % 28, 28) for i in range(28)], wg, parent=piv)
            return ob
        w1 = wing(f"bee_fw_{s}", 0.0092, 0.0016, R(22), (0, 0, 0))
        w2 = wing(f"bee_hw_{s}", 0.0062, 0.0011, R(38), (0, 0.0012, -0.0001))
        if s < 0:
            for w in (w1, w2):
                for v in w.data.vertices:
                    v.co.x = -v.co.x  # 왼쪽은 거울
                w.data.flip_normals()
        piv.rotation_euler = (0, -s * R(12), 0)
    return root


def bee_flap(bee_root, frame, hz=230.0, fps=24.0, amp=R(55)):
    """프레임별 날갯짓 (실제 230Hz 는 24fps 에서 에일리어싱되므로 큰 각도의 무작위 위상으로 블러 느낌)."""
    ph = math.sin(frame * 2.399963 + 0.7) * 0.5 + 0.5   # 프레임마다 다른 위상
    for key, s in (("wing_L", -1), ("wing_R", 1)):
        w = part(bee_root, key)
        if w:
            w.rotation_euler.y = s * (R(8) - amp * ph)
    return ph


# ===================================================================== 피자 상자 계약서
CONTRACT_LINES = ("룸메이트 계약서", "제1조 모든 돌은 내 거다", "제2조 냉장고 위칸은 내 생선", "제3조 집 안에서 꿀 금지")


def _jag_line(x0, x1, y, seed, step=0.006, amp=0.004):
    rng = random.Random(seed)
    n = int((x1 - x0) / step)
    pts = []
    yy = y
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        yy = y + 0.6 * (yy - y) + rng.uniform(-amp, amp) + 0.006 * math.sin(x * 25 + seed)
        if i in (0, n):
            yy = y + (0.004 if i == 0 else -0.003)
        pts.append((x, yy))
    return pts


def _slab(name, poly, t, mats, parent, side_mat=1, loc=(0, 0, 0)):
    """2D 다각형(반시계) → 두께 t 판 (윗면 z=t). 윗/아랫면 재질 0, 옆면 side_mat."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in poly]
    f = bm.faces.new(vs)
    f.material_index = 0
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=nv, vec=(0, 0, t))
    for fc in bm.faces:
        fc.material_index = 0 if abs(fc.normal.z) > 0.9 else side_mat
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # 큰 n-gon 을 삼각형으로 (오목 찢김선 안정)
    bmesh.ops.triangulate(bm, faces=[fc for fc in bm.faces if len(fc.verts) > 4])
    ob = _obj_from_bm(name, bm, mats, parent, loc, smooth=False)
    return ob


def pizza_box_contract(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, size=0.40, seed=11, show_clause4=False,
                       show_stamp=False):
    """피자 상자 뚜껑(16인치, 0.40m) 안쪽에 아델이 마커로 쓴 계약서.
    원점 = 뚜껑 중심 바닥(옆 날개 아래 끝, z=0). 글씨 면은 +Z, 읽는 방향 위쪽 = +Y.
    part 'clause3' : 맨 아래 찢어지는 띠(원점=찢김선 중앙 윗면 높이, 그대로 들어 올리거나 X 회전으로 뜯음).
    part 'clause4' : '제4조 래리는 노크할 것!' (파란 펜, 기본 숨김; 컷 22).
    part 'stamp'   : 병뚜껑 도장 자국 '공증' (기본 숨김; 컷 22)."""
    root = _root("contract", loc, rot, parent, 0.2)
    rng = random.Random(seed)
    S = size / 2
    t = 0.004
    rim = 0.03
    card, edge = mat_cardboard(), mat_cardboard_edge()
    ink = mat_ink("prop_marker_black", (0.015, 0.015, 0.02), 0.35)
    ink_b = mat_ink("prop_pen_blue", (0.02, 0.06, 0.32), 0.4)
    tear_y = -0.068 * size / 0.4
    tear = _jag_line(-S, S, tear_y, seed)
    top_z = rim
    main_poly = [(-S, tear[0][1])] + tear[1:-1] + [(S, tear[-1][1]), (S, S), (-S, S)]
    main = _slab("contract_lid", main_poly, t, [card, edge], root, loc=(0, 0, rim - t))
    # 옆 날개(접혀 내려간 테두리): 위·좌·우 (주 판 구간)
    def flap(nm, p0, p1, par, base_z, mat_parent_off=Vector()):
        d = (Vector(p1) - Vector(p0))
        nrm = Vector((d.y, -d.x, 0)).normalized()   # 바깥쪽
        verts = [Vector((p0[0], p0[1], base_z)), Vector((p1[0], p1[1], base_z)),
                 Vector((p1[0], p1[1], base_z - rim + t)), Vector((p0[0], p0[1], base_z - rim + t))]
        verts = [v - mat_parent_off for v in verts]
        ob = _mesh(nm, verts, [(0, 1, 2, 3)], [card], parent=par, smooth=False)
        _mod_solidify(ob, t, 1.0)
        _ = nrm
        return ob
    flap("contract_flap_top", (S, S), (-S, S), root, rim)
    flap("contract_flap_left", (-S, S), (-S, tear[0][1]), root, rim)
    flap("contract_flap_right", (S, tear[-1][1]), (S, S), root, rim)
    # 찢어지는 조각 (제3조)
    c3_poly = [(-S, -S), (S, -S), (S, tear[-1][1])] + list(reversed(tear[1:-1])) + [(-S, tear[0][1])]
    piv = Vector((0, tear_y, rim))
    c3 = _slab("contract_clause3", [(x - piv.x, y - piv.y) for x, y in c3_poly], t, [card, edge], root,
               loc=(piv.x, piv.y, rim - t))
    for v in c3.data.vertices:
        v.co.z += 0.0  # (원점 높이 = 판 아랫면; 윗면은 +t)
    c3.location = (piv.x, piv.y, rim - t)
    _tag(c3, "clause3")
    off3 = Vector((piv.x, piv.y, rim - t))
    flap("contract_c3_flap_left", (-S, tear[0][1]), (-S, -S), c3, rim, off3)
    flap("contract_c3_flap_right", (S, -S), (S, tear[-1][1]), c3, rim, off3)
    flap("contract_c3_flap_bottom", (-S, -S), (S, -S), c3, rim, off3)
    # ---- 손글씨
    zt = top_z + 0.0004
    maxw = size * 0.86
    sc = size / 0.4

    def line(nm, body, y, sz, par, mat=ink, x=0.0, maxw_=maxw, tilt=None):
        ang = rng.uniform(-0.035, 0.03) if tilt is None else tilt
        ob = _text(nm, body, sz * sc, mat, FONT_HAND, parent=par, loc=(x, y, zt), rot=(0, 0, ang))
        bpy.context.view_layer.update()
        w = ob.dimensions.x
        if w > maxw_:
            f = maxw_ / w
            ob.scale = (f, f, 1)
        return ob
    title = line("contract_title", CONTRACT_LINES[0], 0.142 * sc, 0.062, root, tilt=0.02)
    # 제목 밑줄 두 번 (펜 획)
    bpy.context.view_layer.update()
    tw = title.dimensions.x * title.scale.x
    for k, yy in enumerate((0.112, 0.105)):
        pts = [Vector((-tw / 2 + tw * i / 20 + rng.uniform(-0.001, 0.001),
                       yy * sc + 0.006 * (i / 20 - 0.5) * (1 if k else 0.6) + rng.uniform(-0.0006, 0.0006),
                       zt)) for i in range(21)]
        ul = sweep(f"contract_underline_{k}", pts, [(0.0011, 0.0002)] * 21, ink, ref=Vector((0, 1, 0)), parent=root,
                   seg=6)
        _ = ul
    line("contract_c1", CONTRACT_LINES[1], 0.062 * sc, 0.046, root, x=-0.004)
    line("contract_c2", CONTRACT_LINES[2], 0.003 * sc, 0.046, root, x=0.004)
    c4 = line("contract_c4", "제4조 래리는 노크할 것!", -0.040 * sc, 0.036, root, ink_b, tilt=-0.04)
    _tag(c4, "clause4")
    c4.hide_render = c4.hide_viewport = not show_clause4
    # 제3조는 찢어지는 조각 위 (조각 로컬 좌표)
    t3 = _text("contract_c3", CONTRACT_LINES[3], 0.050 * sc, ink, FONT_HAND, parent=c3,
               loc=(0.0, (-0.115 * sc) - tear_y, t + 0.0004), rot=(0, 0, 0.025))
    bpy.context.view_layer.update()
    if t3.dimensions.x > maxw:
        f = maxw / t3.dimensions.x
        t3.scale = (f, f, 1)
    # 아델의 서명 낙서 (부리로 쓴 듯) — 조각 맨 아래 오른쪽
    sig = [Vector((0.07 * sc + 0.05 * sc * i / 30, -0.168 * sc - tear_y + 0.006 * math.sin(i * 1.3) * sc
                   + 0.003 * math.sin(i * 0.37) * sc, t + 0.0004)) for i in range(31)]
    sweep("contract_sign", sig, [(0.0009, 0.0002)] * 31, ink, ref=Vector((0, 1, 0)), parent=c3, seg=6)
    _text("contract_sign_lbl", "서명:", 0.026 * sc, ink, FONT_HAND, parent=c3,
          loc=(0.04 * sc, -0.166 * sc - tear_y, t + 0.0004), align="RIGHT")
    # 공증 도장 자국 (제목 오른쪽)
    st = stamp_mark(loc=(0.155 * sc, 0.14 * sc, zt - 0.0001), rot=(0, 0, R(-14)), parent=root)
    st.hide_render = st.hide_viewport = not show_stamp
    for ch in st.children:
        ch.hide_render = ch.hide_viewport = not show_stamp
    _ = main
    return root


def stamp_mark(loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    """병뚜껑 도장 자국: 톱니 테두리 원 + '공증'. 인주 빨강, 군데군데 빠짐. 평면(+Z)."""
    root = _tag(_root("stamp_mark", loc, rot, parent, 0.015), "stamp")
    red = mat_ink("prop_stamp_ink", (0.6, 0.015, 0.025), 0.6, patchy=0.15)
    n = 21 * 6
    ro, ri = 0.0128, 0.0108
    verts, faces = [], []
    for i in range(n):
        th = 2 * math.pi * i / n
        rr = ro * (1 + 0.035 * math.cos(21 * th))
        verts.append((rr * math.cos(th), rr * math.sin(th), 0))
        verts.append((ri * math.cos(th), ri * math.sin(th), 0))
    for i in range(n):
        j = (i + 1) % n
        faces.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    _mesh("stamp_ring", verts, faces, red, parent=root, smooth=False)
    _text("stamp_txt", "공증", 0.0085, red, FONT_SEAL, parent=root, loc=(0, 0, 0.00005))
    return root


# ===================================================================== 꿀단지, 숟가락
def honey_jar(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, fill=0.78, lid_on=True, label=True, drip=True):
    """유리 꿀단지 (지름 7.6cm, 높이 10.5cm + 뚜껑). 원점=바닥 중심.
    part 'lid' (원점=병 입구 위 중심; lid.location.z 로 열기), 'honey', 'label'."""
    root = _root("honey_jar", loc, rot, parent, 0.08)
    glass, hon = mat_glass(), mat_honey()
    ro, ri, hb = 0.038, 0.0352, 0.005
    Hs, Hn = 0.086, 0.106
    rn_o, rn_i = 0.0315, 0.0290
    prof = [(0, 0), (ro - 0.003, 0), (ro - 0.0005, 0.0012), (ro, 0.004), (ro, Hs), (ro - 0.002, Hs + 0.005),
            (rn_o + 0.0015, Hs + 0.009), (rn_o, Hs + 0.011), (rn_o, Hn - 0.0015), (rn_o - 0.0008, Hn),
            (rn_i + 0.0004, Hn), (rn_i, Hn - 0.0015), (rn_i, Hs + 0.011), (rn_i + 0.002, Hs + 0.007),
            (ri - 0.0015, Hs + 0.0025), (ri, Hs - 0.0015), (ri, hb + 0.003), (ri - 0.003, hb), (0, hb)]
    jar = lathe("honey_jar_glass", prof, glass, seg=64, parent=root)
    # 나사산
    for k in range(2):
        pts = [Vector((math.sin(a) * (rn_o + 0.0006), -math.cos(a) * (rn_o + 0.0006), Hs + 0.0135 + k * 0.004 + a * 0.0006))
               for a in [2 * math.pi * 0.85 * i / 40 for i in range(41)]]
        sweep(f"honey_jar_thread_{k}", pts, [(0.0007, 0.0007)] * 41, glass, parent=jar, seg=6)
    # 꿀 (유리 안쪽과 0.15mm 간격)
    fz = hb + 0.0002 + (Hs - hb) * fill
    g = 0.00015
    hprof = [(0, hb + g), (ri - 0.003, hb + g), (ri - g, hb + 0.003), (ri - g, fz + 0.0025), (ri - 0.0015, fz + 0.0008),
             (ri - 0.006, fz), (0, fz - 0.0003)]
    _tag(lathe("honey_jar_honey", hprof, hon, seg=64, parent=root), "honey")
    # 라벨 띠 + HONEY 글씨
    if label:
        lr = ro + 0.0003
        span = R(200)
        lab_m = mat_paper("prop_label_paper", (0.92, 0.84, 0.62), 0.6)
        ink = mat_ink("prop_label_ink", (0.18, 0.08, 0.02), 0.5)
        accent = mat_ink("prop_label_accent", (0.55, 0.22, 0.02), 0.45)
        z0, z1 = 0.022, 0.068
        verts, faces = [], []
        ns = 48
        for i in range(ns + 1):
            th = -span / 2 + span * i / ns
            verts += [(lr * math.sin(th), -lr * math.cos(th), z0), (lr * math.sin(th), -lr * math.cos(th), z1)]
        for i in range(ns):
            faces.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        lab = _mesh("honey_jar_label", verts, faces, lab_m, parent=root)
        _tag(lab, "label")
        # 테두리 줄
        for zz in (z0 + 0.003, z1 - 0.003):
            pts = [Vector(((lr + 0.0002) * math.sin(th), -(lr + 0.0002) * math.cos(th), zz))
                   for th in [-span / 2 + 0.05 + (span - 0.1) * i / 40 for i in range(41)]]
            sweep("honey_jar_label_line", pts, [(0.0004, 0.0004)] * 41, accent, parent=lab, seg=4)
        tm = _text_mesh("honey_jar_label_txt", "HONEY", 0.0175, ink, FONT_SERIF, parent=lab)
        _wrap_cyl(tm, lr + 0.0004, z0=0.047)
        tm2 = _text_mesh("honey_jar_label_sub", "PURE  RAW  BROOKLYN", 0.0052, accent, FONT_SERIF, parent=lab)
        _wrap_cyl(tm2, lr + 0.0004, z0=0.032, cuts=1)
        # 육각 로고 작은 것
        hx = [Vector((0.006 * math.cos(R(60 * k + 30)), 0, 0.006 * math.sin(R(60 * k + 30)))) for k in range(7)]
        _ = hx
    # 뚜껑 (널링된 금색 금속)
    gold = mat_metal("prop_lid_gold", (0.85, 0.62, 0.25), 0.22, 0.12)
    lid = _tag(_root("honey_jar_lid", (0, 0, Hn), parent=root, size=0.03), "lid")
    lprof = [(0, 0.0125), (0.026, 0.0125), (0.031, 0.0122), (0.0335, 0.0112), (0.0342, 0.009), (0.0342, -0.004),
             (0.0336, -0.0046), (0.0326, -0.0046), (0.0326, 0.0098), (0, 0.0098)]

    def knurl(r, z, th):
        if r > 0.0338 and -0.004 < z < 0.0095:
            return r + 0.00035 * math.cos(th * 90)
        return r
    lathe("honey_jar_lid_shell", lprof, gold, seg=180, parent=lid, rfun=knurl)
    lid.location.z = Hn if lid_on else Hn + 0.05
    # 병 옆으로 흘러내린 꿀 한 줄기
    if drip:
        hthin = mat_honey_thin()
        pts = []
        for i in range(16):
            tt = i / 15
            th = R(128) + 0.05 * math.sin(tt * 5)
            z = Hn - 0.001 - tt * 0.062
            rr = ro + 0.0012 if z < Hs else (rn_o + 0.0012 + (ro - rn_o) * min(1, max(0, (Hs + 0.011 - z) / 0.011)))
            pts.append(Vector((rr * math.sin(th), -rr * math.cos(th), z)))
        rad = [(0.0026 + 0.0012 * (i / 15) ** 3, 0.0011 + 0.0008 * (i / 15) ** 3) for i in range(16)]
        rad[-1] = (0.0006, 0.0006)

        def refd(p, i):
            return Vector((math.cos(R(128)), math.sin(R(128)), 0))
        d = sweep("honey_jar_drip", pts, rad, hthin, ref=refd, parent=root, seg=10)
        _mod_subsurf(d, 1)
    return root


def spoon(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, length=0.155, honey=False):
    """스테인리스 티스푼 (15.5cm). 볼 -Y, 손잡이 +Y. 원점=볼 아래 바닥 접점 근처(z=0 이 받침면).
    honey=True → 볼에 꿀 덩이 + 끝에 늘어지는 방울 (part 'honey')."""
    root = _root("spoon", loc, rot, parent, 0.05)
    steel = mat_metal("prop_steel", (0.86, 0.86, 0.87), 0.1, 0.1, aniso=0.3)
    nu, nv = 80, 18

    def smooth(a, b, x):
        t = min(1, max(0, (x - a) / (b - a)))
        return t * t * (3 - 2 * t)

    def hw(u):
        bowl = 0.0172 * math.sqrt(max(0.0, 1 - ((u - 0.15) / 0.15) ** 2)) if u < 0.3 else 0.0
        handle = 0.0 if u < 0.2 else (0.0030 + 0.0040 * smooth(0.42, 0.85, u))
        if u > 0.93:
            handle *= math.sqrt(max(0.0, 1 - ((u - 0.93) / 0.07) ** 2))
        return max(bowl, handle, 0.0004)
    verts, faces = [], []
    for i in range(nu + 1):
        u = i / nu
        w = hw(u)
        for j in range(nv + 1):
            v = -1 + 2 * j / nv
            x = v * w
            y = (u - 0.3) * length
            z = 0.0
            if u < 0.3:
                bd = max(0.0, 1 - ((u - 0.15) / 0.15) ** 2)
                z = -0.0065 * (1 - v * v) * bd
            z += 0.015 * smooth(0.25, 0.62, u) - 0.003 * smooth(0.8, 1.0, u)
            z += 0.0006 * (1 - v * v) * (u > 0.3)
            verts.append((x, y, z + 0.0075))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            faces.append((a, a + 1, a + nv + 2, a + nv + 1))
    sp = _mesh("spoon_steel", verts, faces, steel, parent=root)
    _mod_solidify(sp, 0.0013, 0.0)
    _mod_subsurf(sp, 2)
    if honey:
        hm = mat_honey()
        hr = _tag(_root("spoon_honey", (0, -0.15 * length, 0.004), parent=root, size=0.01), "honey")
        glob = A.sphere("spoon_honey_glob", 0.011, hm, (0, 0, 0.0035), parent=hr, scale=(1.15, 1.6, 0.45), seg=32)
        _ = glob
        pts = [Vector((0, -0.024 - 0.0015 * i, 0.002 - 0.006 * i)) for i in range(8)]
        rad = [(0.003 - 0.0002 * i, 0.003 - 0.0002 * i) for i in range(8)]
        rad[-1] = (0.0006, 0.0006)
        rad[-2] = (0.0024, 0.0024)
        sweep("spoon_honey_drip", pts, rad, hm, parent=hr, seg=10)
    return root


# ===================================================================== 자물쇠, 고무뱀, 병뚜껑 도장
def padlock(loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    """황동 자물쇠 (몸통 4.0 x 1.6 x 3.4cm, 강철 고리). 원점=몸통 바닥 중심. 열쇠 구멍은 -Y 면.
    part 'shackle' (원점=왼쪽 다리 위, 잠금 해제: z += 0.008 후 rotation_euler.z 회전)."""
    root = _root("padlock", loc, rot, parent, 0.04)
    brass = mat_metal("prop_brass", (0.80, 0.58, 0.28), 0.25, 0.2)
    steel = mat_metal("prop_chrome", (0.8, 0.8, 0.82), 0.12, 0.08)
    dark = A.principled("prop_keyhole", (0.01, 0.008, 0.006), 0.6)
    W, D, H = 0.040, 0.016, 0.034
    body = superellipsoid("padlock_body", (W, D, H), brass, e=0.18, seg=48, parent=root, loc=(0, 0, H / 2))
    _ = body
    # 열쇠 구멍(원 + 홈)
    A.cone("padlock_keyhole_c", 0.0025, 0.0025, 0.001, dark, (0, -D / 2 - 0.0001, H * 0.42), parent=root,
           rot=(R(90), 0, 0), seg=20)
    A.cone("padlock_keyhole_s", 0.0012, 0.0012, 0.001, dark, (0, -D / 2 - 0.0001, H * 0.30), parent=root,
           rot=(R(90), 0, 0), scale=(1, 1, 1), seg=12).scale = (1.0, 4.0, 1.0)
    A.torus("padlock_keyring", 0.0038, 0.0006, brass, (0, -D / 2 - 0.0002, H * 0.42), parent=root,
            rot=(R(90), 0, 0))
    # 고리
    rs = 0.0032
    span = 0.0125
    sh = _tag(_root("padlock_shackle", (-span, 0, H), parent=root, size=0.01), "shackle")
    pts = []
    for i in range(6):
        pts.append(Vector((0, 0, -0.006 + 0.016 * i / 5)))
    for i in range(1, 22):
        a = math.pi * i / 21
        pts.append(Vector((span - span * math.cos(a), 0, 0.010 + span * math.sin(a))))
    for i in range(1, 6):
        pts.append(Vector((2 * span, 0, 0.010 - 0.016 * i / 5)))
    sweep("padlock_shackle_bar", pts, [(rs, rs)] * len(pts), steel, ref=Vector((0, 1, 0)), parent=sh, seg=16)
    return root


def rubber_snake(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, mode="coil", wrap_radius=0.039, wrap_height=0.10,
                 length=0.72, turns=None, seed=4):
    """초록 고무 장난감 뱀 (길이 ~0.72m, 굵기 2.2cm). 원점=바닥 중심.
    mode='coil' : 바닥에 똬리, 머리를 든다.
    mode='wrap' : 반지름 wrap_radius(꿀단지 0.038) 기둥을 칭칭 감고 머리가 위에서 -Y 를 본다 (컷 14).
    part 'head' : 분리 가능한 머리 (원점=목 이음새; 허니가 물어뜯을 때 따로 움직임)."""
    root = _root("rubber_snake", loc, rot, parent, 0.1)
    rng = random.Random(seed)
    rub = mat_rubber_snake()
    rt = 0.011
    n = 140
    pts, refs = [], []
    if mode == "wrap":
        tr = turns or 3.2
        Rr = wrap_radius + rt * 0.95
        a0 = -math.pi / 2 - 2 * math.pi * tr
        for i in range(n):
            t = i / (n - 1)
            a = a0 + 2 * math.pi * tr * t
            z = rt + (wrap_height - rt * 2) * t
            pts.append(Vector((Rr * math.cos(a), Rr * math.sin(a), z)))
        # 꼬리 끝은 바닥으로 늘어짐
        tail = [pts[0] + Vector((0.015 * k, -0.01 * k, 0)) for k in range(3, 0, -1)]
        pts = tail + pts
        # 머리 쪽: 위로 올라와 앞(-Y)을 봄
        last = pts[-1]
        for k in range(1, 9):
            pts.append(last + Vector((0.0, -0.004 * k, 0.006 * k - 0.00025 * k * k)))

        def ref(p, i):
            v = Vector((-p.x, -p.y, 0))
            return v.normalized() if i > 2 and v.length > 1e-6 else Vector((0, 0, -1))
    else:
        tr = turns or 2.2
        r_out, r_in = 0.12, 0.035
        for i in range(n):
            t = i / (n - 1)
            a = 2 * math.pi * tr * t + 0.4
            r = r_out - (r_out - r_in) * t
            z = rt * 0.92 + (rt * 1.7 * max(0, (t - 0.55) / 0.45) ** 1.5)
            pts.append(Vector((r * math.cos(a), r * math.sin(a), z)))
        last = pts[-1]
        d = (pts[-1] - pts[-2]).normalized()
        for k in range(1, 14):
            tt = k / 13
            pts.append(last + d * 0.005 * k + Vector((0, -0.004 * k * tt, 0.0075 * k * (1 - 0.35 * tt))))

        def ref(p, i):
            return Vector((0, 0, -1))
    m = len(pts)
    # 굵기: 꼬리 끝 가늘게, 목 살짝 가늘게
    rad = []
    for i in range(m):
        t = i / (m - 1)
        r = rt * min(1.0, 0.18 + t * 6) * (1 - 0.18 * max(0, (t - 0.92) / 0.08))
        rad.append((r, r * 0.88))
    rad[0] = (rt * 0.12, rt * 0.1)
    body = sweep("rubber_snake_body", pts, rad, rub, ref=ref, seg=16, uv_scale=1.0)
    body.parent = root
    _mod_subsurf(body, 1)
    # 머리
    end = pts[-1]
    dirv = (pts[-1] - pts[-3]).normalized()
    q = dirv.to_track_quat("-Y", "Z")
    head = _tag(_root("rubber_snake_head", end, parent=root, size=0.02), "head")
    head.rotation_mode = "QUATERNION"
    head.rotation_quaternion = q
    rings = []
    HL = 0.05
    for i in range(14):
        t = i / 13
        y = -HL * t
        w = rt * (0.95 + 0.75 * math.sin(math.pi * min(1, t * 1.25)) ** 0.7) * (1 - 0.6 * t ** 3)
        hgt = rt * 0.9 * (1 - 0.45 * t ** 2)
        ring = []
        for j in range(20):
            a = 2 * math.pi * j / 20
            zz = math.sin(a) * hgt
            if zz < 0:
                zz *= 0.7
            ring.append(Vector((math.cos(a) * w, y, zz)))
        rings.append(ring)
    hd = A.loft("rubber_snake_skull", rings, [rub], parent=head, subsurf=2)
    # 머리 UV: 윗면=등 무늬(v=0.5), 아랫면=배(v=0)
    uvl = hd.data.uv_layers.new(name="UVMap")
    for poly in hd.data.polygons:
        for li in poly.loop_indices:
            co = hd.data.vertices[hd.data.loops[li].vertex_index].co
            uvl.data[li].uv = (0.6 - co.y * 1.0, 0.5 if co.z > -rt * 0.25 else 0.02)
    eye = A.principled("prop_snake_eye", (0.75, 0.6, 0.05), 0.15, coat=1.0)
    pupil = A.principled("prop_snake_pupil", (0.0, 0.0, 0.0), 0.2, coat=1.0)
    for s in (-1, 1):
        e = A.sphere(f"rubber_snake_eye_{s}", 0.0045, eye, (s * rt * 1.2, -HL * 0.55, rt * 0.5), parent=head, seg=16)
        A.sphere(f"rubber_snake_pupil_{s}", 0.0012, pupil, (s * 0.0033, -0.001, 0.0004), parent=e,
                 scale=(0.6, 0.5, 2.4), seg=10)
    tongue = A.principled("prop_snake_tongue", (0.6, 0.03, 0.04), 0.3, coat=0.5)
    for s in (-1, 1):
        tp = [Vector((0, -HL * 0.97, -0.002)), Vector((0, -HL - 0.012, -0.004)), Vector((s * 0.004, -HL - 0.02, -0.003))]
        sweep(f"rubber_snake_tongue_{s}", tp, [(0.0011, 0.0005), (0.0009, 0.0004), (0.0003, 0.0002)], tongue,
              parent=head, seg=6)
    _ = rng
    return root


def bottlecap_stamp(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, cap_color=(0.55, 0.03, 0.03)):
    """래리의 '공증' 도장: 병뚜껑(왕관 마개 26mm)을 나무 손잡이에 붙인 것. 원점=도장 면(병뚜껑 윗면) 중심, z=0.
    도장 면은 -Z (바닥) → 그대로 종이 위에 놓으면 찍힌 모양. part 'cap', 'handle'."""
    root = _root("bottlecap_stamp", loc, rot, parent, 0.03)
    paint = mat_metal("prop_cap_paint", cap_color, 0.32, 0.15)
    b = paint.node_tree.nodes.get("Principled BSDF")
    b.inputs["Metallic"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = 0.6
    ink = mat_ink("prop_stamp_ink_wet", (0.5, 0.015, 0.02), 0.25)
    # 왕관 마개: 윗면(z=0) → 스커트 위로 플레어, 21개 주름
    prof = [(0, 0.0), (0.0128, 0.0), (0.0134, 0.0008), (0.0136, 0.0022), (0.0142, 0.0045), (0.0150, 0.0062),
            (0.0145, 0.0064), (0.0134, 0.0042), (0.0128, 0.0012), (0.0, 0.0012)]

    def crimp(r, z, th):
        if z > 0.0015 and r > 0.013:
            return r * (1 + 0.045 * math.cos(21 * th) * min(1, (z - 0.0015) / 0.003))
        return r
    cap = _tag(lathe("bottlecap", prof, paint, seg=126, parent=root, rfun=crimp), "cap")
    # 바닥 인주 면
    A.cone("bottlecap_ink", 0.0124, 0.0124, 0.0002, ink, (0, 0, -0.0001), parent=cap, seg=48)
    # 코르크 심 + 나무 손잡이 (선반 가공)
    A.cone("bottlecap_cork", 0.0122, 0.0122, 0.005, mat_cork(), (0, 0, 0.0035), parent=root, seg=40)
    wood = mat_wood("prop_wood_handle", (0.45, 0.25, 0.11), 6.0, 0.5, 0.3)
    hprof = [(0, 0.005), (0.0115, 0.005), (0.0118, 0.0075), (0.0085, 0.011), (0.0062, 0.018), (0.0058, 0.030),
             (0.0075, 0.036), (0.0115, 0.043), (0.0128, 0.049), (0.0118, 0.055), (0.008, 0.0585), (0, 0.0595)]
    _tag(lathe("bottlecap_handle", hprof, wood, seg=40, parent=root), "handle")
    return root


# ===================================================================== 정어리, 물그릇
def sardine(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, length=0.16):
    """정어리 1마리 (16cm). 머리 -Y, 등 +Z, 원점=몸 중심. 바닥에 눕히려면 rot=(0, R(90), 0)."""
    root = _root("sardine", loc, rot, parent, 0.05)
    skin = mat_sardine()
    fin = mat_fin()
    L = length
    nl, na = 40, 28
    rings = []
    for i in range(nl + 1):
        t = i / nl
        y = -L / 2 + t * L * 0.86
        # 높이/폭 윤곽 (머리 뭉툭 → 몸통 → 꼬리자루)
        hgt = L * 0.20 * (math.sin(math.pi * min(1, t * 1.55) ** 0.65)) * (1 - 0.72 * max(0, (t - 0.62) / 0.38) ** 1.2)
        hgt = max(hgt, L * 0.025)
        wid = hgt * (0.62 - 0.2 * t)
        ring = []
        for j in range(na):
            a = 2 * math.pi * j / na
            z = math.sin(a) * hgt * 0.5
            x = math.cos(a) * wid * 0.5 * (1 - 0.15 * max(0, math.sin(a)))   # 등이 조금 좁음
            ring.append(Vector((x, y, z - 0.004 * L * (t < 0.15) * (1 - t / 0.15) * 0)))
        rings.append(ring)
    body = A.loft("sardine_body", rings, [skin], parent=root, subsurf=1)
    _ = body
    # 꼬리지느러미 (갈라진)
    y0 = -L / 2 + L * 0.86
    tv = [Vector((0, y0 - 0.004, 0.003)), Vector((0, y0 + 0.032, 0.022)), Vector((0, y0 + 0.024, 0.004)),
          Vector((0, y0 + 0.02, 0.0)), Vector((0, y0 + 0.024, -0.004)), Vector((0, y0 + 0.032, -0.02)),
          Vector((0, y0 - 0.004, -0.003))]
    tl = _mesh("sardine_tail", tv, [(0, 1, 2, 3), (3, 4, 5, 6), (0, 3, 6)], fin, parent=root, smooth=True)
    _mod_solidify(tl, 0.0006, 0.0)
    # 등지느러미
    dv = [Vector((0, -0.012, 0.0085)), Vector((0, -0.004, 0.019)), Vector((0, 0.008, 0.0095)), Vector((0, 0.004, 0.0075))]
    df = _mesh("sardine_dorsal", [v * (L / 0.16) for v in dv], [(0, 1, 2, 3)], fin, parent=root)
    _mod_solidify(df, 0.0005, 0.0)
    # 눈
    eye = A.principled("prop_fish_eye", (0.01, 0.01, 0.012), 0.05, coat=1.0)
    ring_m = mat_metal("prop_fish_iris", (0.75, 0.7, 0.6), 0.2, 0.05)
    for s in (-1, 1):
        ex = s * L * 0.022
        e1 = A.sphere(f"sardine_iris_{s}", L * 0.024, ring_m, (ex * 0.88, -L / 2 + L * 0.075, L * 0.008), parent=root,
                      scale=(0.35, 1, 1), seg=16)
        _ = e1
        A.sphere(f"sardine_eye_{s}", L * 0.014, eye, (ex * 1.02, -L / 2 + L * 0.075, L * 0.008), parent=root,
                 scale=(0.4, 1, 1), seg=16)
    # 아가미 덮개 선
    for s in (-1, 1):
        pts = [Vector((s * L * 0.02 * (1 - 0.3 * abs(math.sin(a))), -L / 2 + L * 0.15 - 0.006 * math.cos(a), L * 0.032 * math.sin(a)))
               for a in [R(-75 + 150 * i / 12) for i in range(13)]]
        sweep(f"sardine_gill_{s}", pts, [(0.0004, 0.0004)] * 13, skin, parent=root, seg=5)
    return root


def water_bowl(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, water=0.6, name_tag=True):
    """스테인리스 반려동물 물그릇 (지름 19cm, 높이 5.5cm) + 물 + 고무 밑링. 원점=바닥 중심.
    part 'water'. name_tag=True 면 바깥 벽에 마커로 '아델' 이름."""
    root = _root("water_bowl", loc, rot, parent, 0.1)
    steel = mat_metal("prop_steel_bowl", (0.82, 0.82, 0.84), 0.14, 0.12, aniso=0.5)
    rub = A.principled("prop_rubber_black", (0.015, 0.015, 0.015), 0.75)
    m, nt, b = _newmat("prop_water")
    if nt is not None:
        _set(b, base=(1, 1, 1), trans=1.0, ior=1.333, rough=0.0, spec=0.5)
        ab = _N(nt, "ShaderNodeVolumeAbsorption", inp={"Color": (0.85, 0.95, 0.95, 1), "Density": 2.0})
        _L(nt, ab.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    wm = bpy.data.materials["prop_water"]
    Hh = 0.055
    prof = [(0, 0.004), (0.072, 0.004), (0.078, 0.008), (0.093, Hh - 0.003), (0.0965, Hh), (0.0975, Hh + 0.0012),
            (0.0965, Hh + 0.0025), (0.094, Hh + 0.002), (0.0905, Hh - 0.002), (0.0705, 0.0085), (0.065, 0.0055),
            (0, 0.0055)]
    lathe("water_bowl_steel", prof, steel, seg=96, parent=root)
    A.torus("water_bowl_ring", 0.074, 0.004, rub, (0, 0, 0.004), parent=root, scale=(1, 1, 0.9))
    # 물
    wl = 0.0056 + (Hh - 0.008) * water
    rw = 0.0705 + (0.0905 - 0.0705) * (wl - 0.0085) / (Hh - 0.002 - 0.0085) - 0.0003
    wprof = [(0, 0.00565), (0.064, 0.00565), (0.0702, 0.0087), (rw, wl), (rw - 0.002, wl + 0.0008), (0, wl + 0.0008)]
    _tag(lathe("water_bowl_water", wprof, wm, seg=96, parent=root), "water")
    if name_tag:
        ink = mat_ink("prop_marker_black", (0.015, 0.015, 0.02), 0.35)
        tm = _text_mesh("water_bowl_name", "아델", 0.028, ink, FONT_HAND, parent=root)
        # 기울어진 벽에 근사 (원통 감기 후 벽 기울기만큼 이동)
        _wrap_cyl(tm, lambda z: 0.078 + 0.015 * (z - 0.008) / 0.044 + 0.0005, z0=0.03)
        tm.rotation_euler = (0, 0, R(-8))
    return root


# ===================================================================== 목록
PROPS = {
    "pebble": pebble,
    "pebble_pile": pebble_pile,
    "pebble_nest": pebble_nest,
    "shiniest_pebble": shiniest_pebble,
    "smallest_pebble": smallest_pebble,
    "adele_backpack": adele_backpack,
    "coaster": coaster,
    "honeycomb_chunk": honeycomb_chunk,
    "bee": bee,
    "pizza_box_contract": pizza_box_contract,
    "stamp_mark": stamp_mark,
    "honey_jar": honey_jar,
    "spoon": spoon,
    "padlock": padlock,
    "rubber_snake": rubber_snake,
    "bottlecap_stamp": bottlecap_stamp,
    "sardine": sardine,
    "water_bowl": water_bowl,
}
