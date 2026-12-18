"""6화 "98%" 전용 소품·세트 (전부 절차적 모델링, 작은 세로 화면에서 읽히게 크고 단순하게).

build(S) 를 ep6_cuts.setup 에서 한 번 부른다. 결과는 S.extra["k6"] (dict) 에 들어간다.
매 프레임 숨겨지는 소품은 S._props 에 등록(엔진 reset 이 OFF 로 치움) — 보이려면 아래 show 계열 함수를 매 프레임 호출.

  세트      : hole(S, n, on) 벽 구멍 1/2 (왼벽, 문 바로 옆), bricks(S, n, t) 벽돌 파편, 래리 사무실(x<-2.75),
              monitor_state(mon, ...), beacon_state(b, on, t), hatch(S, where, open, drop, ...)
  제럴드    : gerald(S, i, x, y, yaw, ...)  로봇청소기 12대 (포스트잇 눈, 입 뚜껑, 뒤집히면 바퀴)
  종이      : sheet(S, i, loc, rot), arc_sheet(...), heap(S, key, loc, scale), stack(S, key, loc, h)
  도장      : stamp(S, kind), mark(S, i, loc, rot, parent, kind)
  꿀단지    : jar(S, loc, level, ladle, receipt, ...), pop_money(S, i, loc, u, cam)
  계약서    : contract(S, ...), scrap(S, ...), flap(S, open)
  기타      : board/stones, undo 버튼, trail, tongue, paw, tail, doc(큰 종이 글씨), pen
"""
import math
import random
import bpy
import bmesh
from mathutils import Vector, Matrix

import animals as A
import set_apartment as SA
import props as P

R = math.radians
FK = "/usr/share/fonts/truetype/nanum/NanumSquareB.ttf"
FKR = "/usr/share/fonts/truetype/nanum/NanumSquareRoundB.ttf"
FSYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FHAND = P.FONT_HAND

WALL_X = -2.6            # 왼벽 실내면
WALL_OUT = -2.75         # 왼벽 바깥면 (= 래리 사무실 벽면)
HOLE1 = dict(y=-0.75, hw=0.44, hh=0.86, seed=3)     # 허니 출근 구멍 (문 바로 옆)
HOLE2 = dict(y=-1.95, hw=0.47, hh=0.74, seed=8)     # 꿀 찾으러 뚫는 구멍
MON = (0.08, 2.455, 1.52)                             # 벽 모니터 중심 (뒷벽)
MON_SIZE = (1.16, 0.74)
L_MON = (-4.25, 0.13, 1.25)                           # 래리네 모니터 (래리 사무실 뒷벽 y=0.2)
L_ROOM = dict(x0=-5.7, x1=WALL_OUT, y0=-2.9, y1=0.2)
N_GERALD = 12
N_SHEET = 56
N_MARK = 12
N_STONE = 12
SHEET = (0.16, 0.22)
COUCH = (-0.35, -1.4)        # 작은 소파 중심 (앞무대, 관객 쪽을 봄)
COUCH_Z = 0.245             # 방석 윗면


# ====================================================================== 재질
def pm(name, color, rough=0.5, emit=0.0, ecolor=None, **kw):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = A.principled(name, color, rough=rough, **kw)
    if emit:
        b = m.node_tree.nodes.get("Principled BSDF")
        if b is not None:
            b.inputs["Emission Color"].default_value = (*(ecolor or color), 1)
            b.inputs["Emission Strength"].default_value = emit
    return m


def em(name, color, strength):
    m = bpy.data.materials.get(name)
    return m if m is not None else SA.mat_emit(name, color, strength)


def set_emit(m, strength, color=None):
    n = m.node_tree.nodes.get("Emission")
    if n is not None:
        n.inputs["Strength"].default_value = strength
        if color is not None:
            n.inputs["Color"].default_value = (*color, 1)


def mat_clear(name="k6_glass"):
    """굴절 없는 얇은 유리 (투명 + 살짝 반사) — 낮은 샘플에서도 깨끗하다."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.93, 0.97, 0.95, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.06
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.35
    nt.links.new(fr.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def mat_lined(name="k6_lined", ink=(0.22, 0.22, 0.27)):
    """A4 종이: UV 기준으로 글줄 줄무늬 (여백 포함)."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    uv = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs[0])

    def mth(op, a, bb=None, c=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, bb, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    u, v = sep.outputs[0], sep.outputs[1]
    line = mth("GREATER_THAN", mth("SINE", mth("MULTIPLY", v, 2 * math.pi * 11)), 0.25)
    mu = mth("MULTIPLY", mth("GREATER_THAN", u, 0.13), mth("LESS_THAN", u, 0.87))
    mv = mth("MULTIPLY", mth("GREATER_THAN", v, 0.1), mth("LESS_THAN", v, 0.9))
    # 줄마다 길이가 다르게 (오른쪽 끝이 들쭉날쭉)
    rag = mth("LESS_THAN", u, mth("ADD", 0.62, mth("MULTIPLY", mth("SINE", mth("MULTIPLY", mth("FLOOR", mth("MULTIPLY", v, 11)), 12.9898)), 0.24)))
    k = mth("MULTIPLY", mth("MULTIPLY", line, mth("MULTIPLY", mu, mv)), rag)
    mixn = nt.nodes.new("ShaderNodeMix")
    mixn.data_type = "RGBA"
    mixn.inputs["A"].default_value = (0.94, 0.94, 0.92, 1)
    mixn.inputs["B"].default_value = (*ink, 1)
    nt.links.new(mth("MULTIPLY", k, 0.8), mixn.inputs["Factor"])
    nt.links.new(mixn.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.7
    return m


def MATS():
    return dict(
        white=pm("k6_white", (0.9, 0.9, 0.88), 0.4),
        body=pm("k6_gerald_body", (0.88, 0.89, 0.9), 0.35, coat=0.3),
        dark=pm("k6_dark", (0.05, 0.055, 0.06), 0.35),
        grey=pm("k6_grey", (0.3, 0.31, 0.33), 0.45),
        orange=pm("k6_orange", (0.95, 0.38, 0.05), 0.4),
        postit=pm("k6_postit", (1.0, 0.86, 0.12), 0.6, emit=0.25),
        black=pm("k6_black", (0.01, 0.01, 0.012), 0.5),
        paper=pm("k6_paper", (0.94, 0.94, 0.92), 0.7),
        lined=mat_lined(),
        red=pm("k6_red", (0.85, 0.03, 0.03), 0.45, emit=0.35),
        redink=pm("k6_redink", (0.9, 0.02, 0.05), 0.5, emit=0.6),
        blue=pm("k6_blue", (0.05, 0.2, 0.75), 0.4, emit=0.2),
        navy=pm("k6_navy", (0.03, 0.04, 0.09), 0.6, sheen=0.4),
        wood=pm("k6_wood", (0.5, 0.3, 0.14), 0.5),
        woodd=pm("k6_wood_dark", (0.16, 0.08, 0.04), 0.35, coat=0.4),
        gold=pm("k6_gold", (0.9, 0.65, 0.15), 0.25),
        skin=pm("k6_skin", (0.72, 0.5, 0.38), 0.5, sss=0.2),
        honey=pm("k6_honey", (0.95, 0.52, 0.04), 0.15, emit=0.55, ecolor=(1.0, 0.5, 0.02)),
        glass=mat_clear(),
        card=P.mat_cardboard(),
        brick=pm("k6_brick", (0.3, 0.065, 0.035), 0.85),
        mortar=pm("k6_mortar", (0.55, 0.52, 0.48), 0.9),
        plaster=pm("k6_plaster_chip", (0.33, 0.52, 0.47), 0.8),
        pink=pm("k6_tongue", (1.0, 0.3, 0.45), 0.35, emit=0.25),
        fur=pm("k6_raccoon_fur", (0.36, 0.33, 0.3), 0.8, sheen=0.5),
        furd=pm("k6_raccoon_dark", (0.03, 0.03, 0.035), 0.7, sheen=0.4),
        green=pm("k6_green", (0.02, 0.4, 0.08), 0.4, emit=0.15),
        yellow=pm("k6_yellow", (1.0, 0.8, 0.05), 0.5, emit=0.3),
        cream=pm("k6_cream", (0.98, 0.95, 0.8), 0.5, emit=0.3),
    )


def text(name, body, size, mat, loc=(0, 0, 0), rot=(0, 0, 0), font=FK, parent=None, align="CENTER", extrude=0.0006):
    """글자 (기본: +Z 를 보고 누운 글자, 읽는 위쪽 = +Y). 세워서 -Y 를 보게 하려면 rot=(R(90),0,0)."""
    return SA.text(name, body, size, loc, mat, rot=rot, font=font, align=align, extrude=extrude, parent=parent)


def quad(name, w, h, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """XY 평면 사각형 (법선 +Z), UV 0..1 (v = +Y)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    me.materials.append(mat)
    ob = A.link(bpy.data.objects.new(name, me))
    ob.location, ob.rotation_euler = loc, rot
    if parent is not None:
        ob.parent = parent
    return ob


def reg(S, key, ob):
    S._props[key] = ob
    ob.location = S.OFF
    return ob


def vis(ob, on):
    """오브젝트와 자식 전체 렌더 표시/숨김."""
    ob.hide_render = not on
    for c in ob.children_recursive:
        c.hide_render = not on


def zero(ob, on):
    """스케일로 숨김 (부모-자식 안에서 켜고 끄기)."""
    ob.scale = (1, 1, 1) if on else (0.0001, 0.0001, 0.0001)


# ====================================================================== 벽 구멍 + 벽돌
def _outline(yc, hw, hh, seed, n=18):
    rnd = random.Random(seed)
    pts = [(yc - hw, -0.12)]
    for i in range(n + 1):
        s = math.pi * i / n
        j = 1 + rnd.uniform(-0.1, 0.07)
        pts.append((yc - hw * math.cos(s) * (j if 0 < i < n else 1.0), max(0.03, hh * math.sin(s) ** 0.55 * j) if 0 < i < n else 0.03))
    pts.append((yc + hw, -0.12))
    return pts


def _prism_x(name, poly, x0, x1):
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in poly]
    b = [bm.verts.new((x1, y, z)) for y, z in poly]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return A.link(bpy.data.objects.new(name, me))


def build_hole(S, K, n, spec):
    M = K["M"]
    poly = _outline(spec["y"], spec["hw"], spec["hh"], spec["seed"])
    cutter = _prism_x(f"k6_hole{n}_cut", poly, WALL_OUT - 0.3, WALL_X + 0.12)
    mods = []
    targets = [S.sd["objects"]["left_wall"]]
    for o in bpy.data.objects:
        if o.name.startswith("baseboard") and o.location.x < 0:
            targets.append(o)
    for tg in targets:
        mods.append(SA._bool(tg, cutter))
    # 구멍 둘레의 벽돌 이빨 (회반죽이 떨어져 벽돌이 드러남)
    rnd = random.Random(spec["seed"] * 31)
    rim = A.empty(f"k6_hole{n}_rim", (0, 0, 0))
    bh, bw = 0.066, 0.2
    yc, hw, hh = spec["y"], spec["hw"], spec["hh"]

    def inside(y, z):
        if z < 0:
            return abs(y - yc) < hw
        s = math.acos(max(-1, min(1, (yc - y) / hw))) if abs(y - yc) < hw else None
        return s is not None and z < hh * math.sin(s) ** 0.55 * 0.97
    for r in range(0, int((hh + 0.22) / bh)):
        off = 0.5 * bw if r % 2 else 0.0
        z = r * bh + bh / 2
        for c in range(int((yc - hw - 0.35) / bw) - 1, int((yc + hw + 0.35) / bw) + 2):
            y = c * bw + off
            cs = [inside(y + dy, z + dz) for dy in (-bw * 0.42, 0, bw * 0.42) for dz in (-bh * 0.3, bh * 0.3)]
            if all(cs) or not any(inside(y + dy, z + dz) for dy in (-bw * 0.9, 0, bw * 0.9) for dz in (-bh * 1.3, 0, bh * 1.3)):
                continue
            if sum(cs) > 3 and rnd.random() < 0.6:
                continue
            b = SA.box(f"k6_hole{n}_brick", (0.168 + rnd.uniform(0, 0.012), bw - 0.014, bh - 0.012),
                       ((WALL_X + WALL_OUT) / 2, y, z), M["brick"], 0.005, 2, parent=rim)
            b.rotation_euler = (rnd.uniform(-0.03, 0.03), 0, rnd.uniform(-0.03, 0.03))
    # 날아가는 벽돌·회반죽 조각 (구멍 자리를 채우던 것)
    fly = []
    for i in range(22):
        y = yc + rnd.uniform(-hw * 0.8, hw * 0.8)
        z = rnd.uniform(0.06, hh * 0.9)
        plast = i % 4 == 3
        ob = SA.box(f"k6_hole{n}_fly", (0.1, bw - 0.02, bh - 0.01) if not plast else (0.02, 0.16, 0.12), (0, 0, 0),
                    M["plaster"] if plast else M["brick"], 0.005, 2)
        reg(S, f"h{n}_fly{i}", ob)
        fly.append(dict(ob=ob, p=(y, z), v=(rnd.uniform(0.9, 2.6), rnd.uniform(-0.9, 0.9), rnd.uniform(0.6, 2.6)),
                        w=(rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-6, 6)), rz=rnd.uniform(0, 6.28)))
    K[f"hole{n}"] = dict(cutter=cutter, mods=mods, rim=rim, fly=fly, spec=spec)
    hole(S, n, False)


def hole(S, n, on=True):
    h = S.extra["k6"][f"hole{n}"]
    for m in h["mods"]:
        if m.show_render != on:
            m.show_render = on
            m.show_viewport = on
    vis(h["rim"], on)


def bricks(S, n, t, side=1, scale=1.0, late=()):
    """구멍 n 의 파편: t<0 숨김(벽 속), t>=0 터져 나와 바닥에 구름. side=+1 실내로, -1 래리 사무실 쪽으로.
    late=(i, t0): i 번 벽돌은 t0 에 뒤늦게 하나 툭 떨어진다."""
    h = S.extra["k6"][f"hole{n}"]
    if t is None or t < 0:
        return
    x0 = WALL_X + 0.05 if side > 0 else WALL_OUT - 0.05
    for i, f in enumerate(h["fly"]):
        tt = t
        v = f["v"]
        if late and i == late[0]:
            tt = t - late[1]
            if tt < 0:
                S.show(f["ob"], (x0 - side * 0.1, f["p"][0], h["spec"]["hh"] * 0.8), (0, 0, f["rz"]))
                continue
            v = (0.25, 0.0, 0.0)
        vz = v[2] * scale
        g = 9.0
        z0 = f["p"][1]
        tl = (vz + math.sqrt(vz * vz + 2 * g * max(0.0, z0 - 0.04))) / g      # 착지 시각
        ta = min(tt, tl)
        x = x0 + side * v[0] * scale * ta
        y = f["p"][0] + v[1] * scale * ta
        z = z0 + vz * ta - 0.5 * g * ta * ta
        if tt > tl:      # 굴러가다 멈춤
            sl = min(tt - tl, 0.5)
            x += side * v[0] * scale * 0.35 * (sl - sl * sl)
            y += v[1] * scale * 0.35 * (sl - sl * sl)
            z = 0.035
            rot = (0, 0, f["rz"] + f["w"][2] * 0.2)
        else:
            rot = (f["w"][0] * ta, f["w"][1] * ta, f["rz"] + f["w"][2] * ta)
        S.show(f["ob"], (x, y, max(z, 0.035)), rot)


# ====================================================================== 래리 사무실 (왼벽 너머)
def build_larry_office(S, K):
    M = K["M"]
    lr = L_ROOM
    for o in bpy.data.objects:
        if o.name.startswith("hall_"):
            vis(o, False)
    wallm = pm("k6_l_wall", (0.2, 0.17, 0.3), 0.8)
    floorm = pm("k6_l_floor", (0.1, 0.2, 0.14), 0.7)
    w, d = lr["x1"] - lr["x0"], lr["y1"] - lr["y0"]
    cx, cy = (lr["x0"] + lr["x1"]) / 2, (lr["y0"] + lr["y1"]) / 2
    SA.box("k6_l_floor", (w, d, 0.04), (cx, cy, -0.02), floorm)
    SA.box("k6_l_back", (w, 0.1, 3.0), (cx, lr["y1"] + 0.05, 1.5), wallm)
    SA.box("k6_l_left", (0.1, d, 3.0), (lr["x0"] - 0.05, cy, 1.5), wallm)
    SA.box("k6_l_ceil", (w, d, 0.05), (cx, cy, 2.975), pm("k6_l_ceil", (0.6, 0.6, 0.62), 0.8))
    SA.box("k6_l_base", (w, 0.02, 0.12), (cx, lr["y1"] - 0.01, 0.06), M["dark"])
    # 공용 벽의 래리 쪽 면 (보라색 페인트 판) — 구멍은 같은 커터로 뚫는다
    skin = SA.box("k6_l_wallskin", (0.012, d, 3.0), (WALL_OUT - 0.006, cy, 1.5), wallm)
    for n in (1, 2):
        K[f"hole{n}"]["mods"].append(SA._bool(skin, K[f"hole{n}"]["cutter"]))
    # 조명
    lights = []
    for nm, loc, e, col, size, tg in (("k6_l_top", (cx + 0.3, cy + 0.2, 2.6), 70, (0.85, 1.0, 0.9), 1.6, (cx, cy, 0)),
                                      ("k6_l_front", (cx - 0.3, lr["y0"] - 1.0, 1.6), 60, (1.0, 0.9, 0.8), 2.0, (cx, cy + 0.6, 0.5)),
                                      ("k6_l_side", (lr["x0"] + 0.4, cy - 0.6, 1.2), 15, (0.8, 0.7, 1.0), 1.0, (cx + 0.5, cy, 0.4))):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.color, ld.size = e, col, size
        lo = A.link(bpy.data.objects.new(nm, ld))
        lo.location = loc
        lo.rotation_euler = (Vector(tg) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        lights.append(lo)
    K["l_lights"] = lights
    # 래리의 '기계': 투입구 달린 낡은 상자 + 깔때기 + 너구리 스티커
    mx, my = -5.05, -0.5
    mach = A.empty("k6_l_machine", (mx, my, 0), rot=(0, 0, R(-35)))
    mg = pm("k6_l_mach", (0.35, 0.45, 0.4), 0.5, coat=0.2)
    SA.box("k6_mach_body", (0.62, 0.5, 0.62), (0, 0, 0.31), mg, 0.03, 3, parent=mach)
    SA.box("k6_mach_slot", (0.44, 0.03, 0.1), (0, -0.245, 0.42), M["black"], 0, 1, parent=mach)
    SA.box("k6_mach_lip", (0.5, 0.12, 0.02), (0, -0.3, 0.36), M["grey"], 0.004, 2, parent=mach, rot=(R(-18), 0, 0))
    SA.cyl("k6_mach_funnel", 0.2, 0.18, (0.05, 0.05, 0.71), M["grey"], 20, parent=mach, r2=0.1)
    for i, c in enumerate(((1, 0.1, 0.1), (1, 0.8, 0.1), (0.1, 1, 0.2))):
        A.sphere("k6_mach_led", 0.025, em(f"k6_led{i}", c, 4.0), (-0.2 + 0.09 * i, -0.255, 0.56), mach)
    st = raccoon_sticker("k6_mach_sticker", 0.09, M, parent=mach)
    st.location, st.rotation_euler = (0.16, -0.255, 0.2), (R(90), 0, 0)
    K["machine"] = mach
    K["machine_slot"] = (mx - 0.14, my - 0.2, 0.42)        # 투입구 월드 위치(대략)
    # 훔쳐 온 물건 상자들
    for i, (x, y, s, rz) in enumerate(((-5.3, -1.6, 0.4, 0.3), (-5.35, -1.55, 0.3, -0.2), (-3.2, -0.1, 0.34, 0.1))):
        SA.box("k6_l_crate", (s, s, s), (x, y, s / 2 + (0.4 if i == 1 else 0)), M["card"], 0.01, 2, rot=(0, 0, rz))


def raccoon_sticker(name, r, M, parent=None):
    """너구리 스티커: 회색 원 + 검은 눈가리개 + 귀 + 흰 눈. +Z 를 본다."""
    root = A.empty(name, (0, 0, 0), parent)
    SA.cyl(name + "_d", r, 0.002, (0, 0, 0), pm("k6_stk_grey", (0.62, 0.62, 0.66), 0.5, emit=0.15), 20, parent=root)
    SA.box(name + "_m", (r * 1.7, r * 0.5, 0.001), (0, r * 0.12, 0.0016), M["black"], 0, 1, parent=root)
    for sx in (-1, 1):
        SA.cyl(name + "_e", r * 0.28, 0.002, (sx * r * 0.62, r * 0.82, 0.0003), M["black"], 3, parent=root, rot=(0, 0, R(90)))
        SA.cyl(name + "_w", r * 0.13, 0.001, (sx * r * 0.4, r * 0.12, 0.0024), M["white"], 10, parent=root)
    SA.cyl(name + "_n", r * 0.14, 0.001, (0, -r * 0.45, 0.0016), M["black"], 10, parent=root)
    return root


def bulb_sticker(name, r, M, parent=None):
    """전구 스티커: 노란 원 + 크림색 전구 + 회색 꼭지. +Z 를 본다."""
    root = A.empty(name, (0, 0, 0), parent)
    SA.cyl(name + "_d", r, 0.002, (0, 0, 0), M["yellow"], 20, parent=root)
    SA.cyl(name + "_b", r * 0.5, 0.001, (0, r * 0.14, 0.0016), M["cream"], 16, parent=root)
    SA.box(name + "_s", (r * 0.42, r * 0.32, 0.001), (0, -r * 0.5, 0.0016), M["grey"], 0, 1, parent=root)
    for a in (-55, 0, 55):
        SA.box(name + "_r", (r * 0.07, r * 0.22, 0.001), (math.sin(R(a)) * r * 0.82, r * 0.14 + math.cos(R(a)) * r * 0.72, 0.0012),
               M["orange"], 0, 1, parent=root, rot=(0, 0, -R(a)))
    return root


# ====================================================================== 모니터 (증명사진 앱)
FACE_SKIN = [(0.95, 0.76, 0.6), (0.55, 0.36, 0.25), (0.98, 0.84, 0.7), (0.75, 0.55, 0.4), (0.9, 0.7, 0.55), (0.4, 0.27, 0.2)]
FACE_HAIR = [(0.08, 0.06, 0.05), (0.75, 0.5, 0.1), (0.4, 0.15, 0.05), (0.85, 0.85, 0.85), (0.05, 0.05, 0.3), (0.7, 0.1, 0.1)]
FACE_BG = [(0.6, 0.8, 1.0), (0.75, 0.9, 0.75), (1.0, 0.85, 0.7), (0.85, 0.78, 1.0)]


def build_monitor(S, K, key, center, title, w=MON_SIZE[0], h=MON_SIZE[1], cols=3, rows=3, seed=0):
    """벽 모니터: 화면은 -Y 를 본다. 타일(증명사진)마다 pivot 을 Y 축(화면 법선)으로 180도 돌리면 얼굴이 거꾸로."""
    M = K["M"]
    root = A.empty(f"k6_{key}", center)
    SA.box(f"k6_{key}_frame", (w + 0.07, 0.05, h + 0.07), (0, 0, 0), M["dark"], 0.012, 3, parent=root)
    scr_m = SA.mat_emit(f"k6_{key}_screen", (0.9, 0.93, 1.0), 0.0)
    SA.box(f"k6_{key}_scr", (w, 0.01, h), (0, -0.024, 0), scr_m, 0, 1, parent=root)
    ui = A.empty(f"k6_{key}_ui", (0, -0.031, 0), root)
    hb = h * 0.17
    bar_m = SA.mat_emit(f"k6_{key}_bar", (0.1, 0.35, 0.9), 1.6)
    SA.box(f"k6_{key}_bar", (w, 0.004, hb), (0, 0, h / 2 - hb / 2), bar_m, 0, 1, parent=ui)
    wt = em("k6_ui_white", (1, 1, 1), 2.2)
    text(f"k6_{key}_title", title, hb * 0.62, wt, (0, -0.004, h / 2 - hb / 2), (R(90), 0, 0), FKR, ui)
    rnd = random.Random(seed + 5)
    tiles = []
    gw, gh = w / cols, (h - hb) / rows
    tw, th = gw * 0.82, gh * 0.86
    ink = em("k6_ui_ink", (0.02, 0.02, 0.03), 0.0)
    red = em("k6_ui_red", (1.0, 0.03, 0.05), 2.4)
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            px = -w / 2 + gw * (c + 0.5)
            pz = h / 2 - hb - gh * (r + 0.5)
            piv = A.empty(f"k6_{key}_tile{i}", (px, -0.003, pz), ui)
            bg = FACE_BG[(i + seed) % len(FACE_BG)]
            SA.box("tile_bg", (tw, 0.003, th), (0, 0, 0), em(f"k6_tile_bg{(i + seed) % 4}", bg, 1.3), 0, 1, parent=piv)
            sk = FACE_SKIN[(i * 5 + seed) % len(FACE_SKIN)]
            hr = FACE_HAIR[(i * 7 + seed * 3) % len(FACE_HAIR)]
            skm = em(f"k6_face_sk{(i * 5 + seed) % 6}", sk, 1.2)
            hrm = em(f"k6_face_hr{(i * 7 + seed * 3) % 6}", hr, 1.0)
            fr = th * 0.27
            fz = th * 0.08
            # 어깨, 머리(뒤), 얼굴, 눈, 입
            SA.cyl("tile_sh", th * 0.34, 0.002, (0, -0.0025, -th * 0.3), em(f"k6_face_sh{i % 3}", ((0.15, 0.2, 0.5), (0.5, 0.15, 0.2), (0.2, 0.4, 0.3))[i % 3], 1.0),
                   20, rot=(R(90), 0, 0), parent=piv).scale = (1, 0.55, 1)
            hs = SA.cyl("tile_hair", fr * 1.13, 0.002, (0, -0.0035, fz + fr * 0.18), hrm, 20, rot=(R(90), 0, 0), parent=piv)
            hs.scale = (1, 1.0 + 0.2 * rnd.random(), 1)
            SA.cyl("tile_face", fr, 0.002, (0, -0.0045, fz), skm, 20, rot=(R(90), 0, 0), parent=piv)
            SA.box("tile_fringe", (fr * 1.7, 0.002, fr * 0.4), (0, -0.0055, fz + fr * 0.72), hrm, 0, 1, parent=piv)
            for sx in (-1, 1):
                SA.cyl("tile_eye", fr * 0.12, 0.002, (sx * fr * 0.36, -0.006, fz + fr * 0.1), ink, 10, rot=(R(90), 0, 0), parent=piv)
            SA.box("tile_mouth", (fr * 0.6, 0.002, fr * 0.12), (0, -0.006, fz - fr * 0.45), em("k6_ui_mouth", (0.6, 0.05, 0.08), 1.0), 0, 1, parent=piv)
            # 확인 도장 (이마) — 타일이 뒤집힌 뒤 찍히므로 글자는 타일 기준 거꾸로
            st = A.empty("tile_stamp", (0, -0.008, fz + fr * 0.5), piv, rot=(0, R(180), 0))
            ring = A.torus("tile_stamp_ring", fr * 0.8, fr * 0.1, red, (0, 0, 0), st, rot=(R(90), 0, 0))
            _ = ring
            text("tile_stamp_t", "확인", fr * 0.7, red, (0, -0.001, 0), (R(90), 0, 0), FK, st, extrude=0.001)
            st.scale = (0.0001,) * 3
            tiles.append(dict(piv=piv, stamp=st))
    # 타일 덮개 판 (꺼진 화면)
    K[key] = dict(root=root, ui=ui, tiles=tiles, scr=scr_m, size=(w, h))
    return K[key]


def monitor_state(mon, on=1.0, flips=None, stamps=None, t=0.0):
    """on 0..1: 앱이 '띵' 하고 뜸(튀어나오는 스케일). flips[i] 0..1: 타일 i 가 거꾸로. stamps[i] 0..1: 이마 도장(쾅)."""
    k = max(0.0, min(1.0, on))
    set_emit(mon["scr"], 1.1 * k + 0.02)
    pop = 0.0001 if k <= 0 else (1 + 0.12 * math.sin(math.pi * min(1.0, k)) * (k < 1))
    mon["ui"].scale = (pop, pop, pop) if k > 0 else (0.0001,) * 3
    for i, tl in enumerate(mon["tiles"]):
        f = flips[i] if flips else 0.0
        tl["piv"].rotation_euler = (0, R(180) * f, 0)
        tl["piv"].scale = (1 + 0.15 * math.sin(math.pi * f),) * 3
        s = stamps[i] if stamps else 0.0
        # 쾅: 크게 나타나서 제 크기로
        sc = 0.0001 if s <= 0 else (1.0 + 1.2 * (1 - min(1.0, s)) ** 2)
        tl["stamp"].scale = (sc, sc, sc)


# ====================================================================== 경광등
def build_beacon(S, K, key, loc):
    M = K["M"]
    root = A.empty(f"k6_{key}", loc)
    SA.cyl(f"k6_{key}_base", 0.07, 0.04, (0, 0, 0.02), M["dark"], 20, parent=root)
    dm = SA.mat_emit(f"k6_{key}_dome", (1.0, 0.05, 0.02), 0.3)
    A.sphere(f"k6_{key}_dome", 0.065, dm, (0, 0, 0.06), root, scale=(1, 1, 1.25))
    ld = bpy.data.lights.new(f"k6_{key}_pt", "POINT")
    ld.color = (1.0, 0.08, 0.04)
    ld.energy = 0.0
    ld.shadow_soft_size = 0.1
    pt = A.link(bpy.data.objects.new(f"k6_{key}_pt", ld))
    pt.parent = root
    pt.location = (0, -0.35, 0.05)
    sd = bpy.data.lights.new(f"k6_{key}_spot", "SPOT")
    sd.color = (1.0, 0.05, 0.03)
    sd.energy = 0.0
    sd.spot_size = R(70)
    sd.spot_blend = 0.5
    sp_piv = A.empty(f"k6_{key}_spin", (0, -0.2, 0.06), root)
    sp = A.link(bpy.data.objects.new(f"k6_{key}_spot", sd))
    sp.parent = sp_piv
    sp.rotation_euler = (R(75), 0, 0)
    K[key] = dict(root=root, dome=dm, pt=ld, spot=sd, spin=sp_piv)
    return K[key]


def beacon_state(b, on, t=0.0, power=1.0):
    on = max(0.0, min(1.0, on))
    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.6)
    set_emit(b["dome"], 0.3 + on * (6 + 10 * pulse))
    b["pt"].energy = on * (40 + 160 * pulse) * power
    b["spot"].energy = on * 1600 * power
    b["spin"].rotation_euler = (0, 0, t * 2 * math.pi * 0.8)


# ====================================================================== 제럴드 (로봇청소기)
GR = 0.15       # 반지름
GH = 0.07       # 높이


def build_geralds(S, K):
    M = K["M"]
    out = []
    for i in range(N_GERALD):
        root = A.empty(f"k6_gerald{i}", (0, 0, 0))
        tip = A.empty("g_tip", (0, 0, GH / 2 + 0.008), root)          # 뒤집힘 축 = 몸통 중심
        z0 = -GH / 2
        SA.cyl("g_body", GR, GH, (0, 0, 0), M["body"], 28, parent=tip, bev=0.012)
        SA.cyl("g_top", GR * 0.9, 0.008, (0, 0, GH / 2 + 0.002), M["grey"], 28, parent=tip)
        SA.cyl("g_bump", GR * 1.03, GH * 0.42, (0, 0, -0.004), M["dark"], 28, parent=tip)
        SA.cyl("g_lidar", 0.036, 0.024, (0, 0.075, GH / 2 + 0.016), M["orange"], 16, parent=tip)
        SA.box("g_slot", (0.17, 0.012, 0.004), (0, 0.118, GH / 2 + 0.007), M["black"], 0, 1, parent=tip)
        # 밑면: 바퀴 2 + 솔 (뒤집히면 보인다)
        for sx in (-1, 1):
            SA.cyl("g_wheel", 0.036, 0.026, (sx * 0.095, 0.01, z0 - 0.004), M["black"], 14, rot=(0, R(90), 0), parent=tip)
        SA.cyl("g_brush", 0.02, 0.15, (0, -0.06, z0 - 0.002), M["orange"], 10, rot=(0, R(90), 0), parent=tip)
        SA.cyl("g_under", GR * 0.92, 0.004, (0, 0, z0 - 0.001), M["grey"], 24, parent=tip)
        # 입 뚜껑: 앞쪽 윗판 (경첩 y=-0.045), 아래는 검은 입속
        SA.cyl("g_maw", 0.085, 0.006, (0, -0.075, GH / 2 + 0.0035), M["black"], 18, parent=tip).scale = (1.2, 0.72, 1)
        jaw = A.empty("g_jaw", (0, -0.032, GH / 2 + 0.008), tip)
        SA.cyl("g_lid", 0.09, 0.008, (0, -0.047, 0.004), M["body"], 18, parent=jaw).scale = (1.22, 0.74, 1)
        # 포스트잇 눈 (세운 노란 쪽지 + 눈동자)
        eyes = []
        for sx in (-1, 1):
            e = A.empty("g_eye", (sx * 0.052, -0.012, GH / 2 + 0.008), tip, rot=(R(-14), 0, R(-6 * sx)))
            SA.box("g_postit", (0.082, 0.004, 0.082), (0, 0, 0.041), M["postit"], 0, 1, parent=e)
            pu = SA.cyl("g_pupil", 0.017, 0.003, (0, -0.004, 0.045), M["black"], 12, rot=(R(90), 0, 0), parent=e)
            xx = A.empty("g_x", (0, -0.004, 0.043), e)
            for a in (45, -45):
                SA.box("g_xbar", (0.066, 0.003, 0.012), (0, 0, 0), M["black"], 0, 1, parent=xx, rot=(0, R(a), 0))
            xx.scale = (0.0001,) * 3
            eyes.append(dict(e=e, pupil=pu, x=xx, sx=sx))
        reg(S, f"gerald{i}", root)
        out.append(dict(root=root, tip=tip, jaw=jaw, eyes=eyes))
    K["geralds"] = out


def gerald(S, i, x, y, yaw=0.0, z=0.0, mouth=0.0, look=(0.0, 0.0), flip=0.0, dead=False, tilt=(0.0, 0.0), squash=0.0,
           eye_wig=0.0):
    """제럴드 i 를 (x,y) 에. yaw: 앞(-Y)이 향하는 회전(engine.face_dir). mouth 0..1 입 뚜껑, look (-1..1, -1..1) 눈동자,
    flip 0..1: 뒤로 벌렁 뒤집힘(1 = 바퀴가 하늘), dead: X 눈, tilt=(앞뒤, 좌우) 라디안, squash: 납작."""
    g = S.extra["k6"]["geralds"][i]
    S.show(g["root"], (x, y, z), (0, 0, yaw), scale=(1 + 0.12 * squash, 1 + 0.12 * squash, 1 - 0.3 * squash))
    g["tip"].rotation_euler = (tilt[0] + R(180) * flip, tilt[1], 0)
    g["tip"].location.z = GH / 2 + 0.008 + 0.012 * math.sin(math.pi * min(1.0, flip)) + (0.02 if flip > 0.5 else 0)
    g["jaw"].rotation_euler = (R(-62) * max(0.0, min(1.2, mouth)), 0, 0)
    for e in g["eyes"]:
        e["pupil"].location = (0.02 * look[0], -0.004, 0.045 + 0.02 * look[1])
        zero(e["pupil"], not dead)
        zero(e["x"], dead)
        e["e"].rotation_euler = (R(-14) + eye_wig * e["sx"], 0, R(-6 * e["sx"]))
    return g


def gerald_mouth_pt(x, y, yaw):
    """입(앞 윗판) 월드 위치."""
    return (x + math.sin(yaw) * 0.085, y - math.cos(yaw) * 0.085, GH + 0.02)


def gerald_slot_pt(x, y, yaw):
    """종이 배출구(뒤 윗판) 월드 위치."""
    return (x - math.sin(yaw) * 0.118, y + math.cos(yaw) * 0.118, GH + 0.02)


# ====================================================================== 종이
def build_paper(S, K):
    M = K["M"]
    sh = []
    for i in range(N_SHEET):
        ob = quad(f"k6_sheet{i}", SHEET[0], SHEET[1], M["lined"])
        if i:
            ob.data = sh[0].data
        reg(S, f"sheet{i}", ob)
        sh.append(ob)
    K["sheets"] = sh
    K["heaps"] = {}
    for key, r, h, n, seed in (("big", 0.9, 1.15, 760, 1), ("mid", 0.5, 0.42, 300, 2), ("small", 0.3, 0.16, 110, 3),
                               ("flood", 0.75, 0.5, 520, 4)):
        K["heaps"][key] = reg(S, f"heap_{key}", _heap(f"k6_heap_{key}", r, h, n, seed, M))
    K["stacks"] = {}
    for key in ("a", "b", "c"):
        root = A.empty(f"k6_stack_{key}", (0, 0, 0))
        SA.box("stack_body", (SHEET[0], SHEET[1], 1.0), (0, 0, 0.5), M["paper"], 0, 1, parent=root)
        tp = quad("stack_top", SHEET[0], SHEET[1], M["lined"], root, (0, 0, 1.002))
        K["stacks"][key] = dict(root=reg(S, f"stack_{key}", root), top=tp)


def _heap(name, r, h, n, seed, M):
    """종이 더미: 원뿔 표면에 흩어 얹은 A4 n 장 + 속을 채우는 흰 원뿔. 원점 = 바닥 중심."""
    rnd = random.Random(seed)
    verts, faces, uvs = [], [], []
    for k in range(n):
        u = rnd.random() ** 0.62
        ang = rnd.uniform(0, 2 * math.pi)
        lump = 0.86 + 0.14 * math.sin(3 * ang + seed) + 0.06 * math.sin(7 * ang)
        rr = r * u * (1 + 0.1 * rnd.uniform(-1, 1))
        z = h * (1 - u) ** 1.35 * lump + rnd.uniform(0.0, 0.025)
        er = Vector((math.cos(ang), math.sin(ang), 0))
        slope = math.atan2(h * 1.35 * (1 - u) ** 0.35, r)
        nrm = (Vector((0, 0, 1)) * math.cos(slope) + er * math.sin(slope)).normalized()
        nrm = (nrm + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.28).normalized()
        a = nrm.cross(Vector((0, 0, 1)))
        if a.length < 1e-4:
            a = Vector((1, 0, 0))
        a.normalize()
        a = (Matrix.Rotation(rnd.uniform(0, 2 * math.pi), 3, nrm) @ a).normalized()
        b = nrm.cross(a)
        c = Vector((rr * math.cos(ang), rr * math.sin(ang), z)) + nrm * 0.012
        i0 = len(verts)
        for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = c + a * sa * SHEET[0] / 2 + b * sb * SHEET[1] / 2
            verts.append((p.x, p.y, max(0.004, p.z)))
        faces.append((i0, i0 + 1, i0 + 2, i0 + 3))
        uvs += [(0, 0), (1, 0), (1, 1), (0, 1)]
    nq = len(faces)
    # 속 원뿔
    seg, rings = 20, 7
    base = len(verts)
    for j in range(rings + 1):
        u = j / rings
        for s in range(seg):
            ang = 2 * math.pi * s / seg
            lump = 0.86 + 0.14 * math.sin(3 * ang + seed) + 0.06 * math.sin(7 * ang)
            verts.append((r * 0.93 * u * math.cos(ang), r * 0.93 * u * math.sin(ang), h * 0.96 * (1 - u) ** 1.35 * lump))
    for j in range(rings):
        for s in range(seg):
            a0 = base + j * seg + s
            a1 = base + j * seg + (s + 1) % seg
            faces.append((a0, a0 + seg, a1 + seg, a1))
            uvs += [(0, 0)] * 4
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate(uvs):
        uv.data[i].uv = c
    me.materials.append(M["lined"])
    me.materials.append(M["paper"])
    for i, p in enumerate(me.polygons):
        p.material_index = 0 if i < nq else 1
    return A.link(bpy.data.objects.new(name, me))


def sheet(S, i, loc, rot=(0, 0, 0), parent=None, scale=1.0):
    return S.show(S.extra["k6"]["sheets"][i % N_SHEET], loc, rot, parent=parent, scale=scale)


def arc_sheet(S, i, p0, p1, u, h=0.35, spin=2.0, seed=0.0):
    """종이 i 가 p0→p1 로 포물선 (u 0..1). 팔랑팔랑 회전. u<=0 또는 u>=1 이면 아무것도 안 함(숨김 유지)."""
    if u <= 0 or u >= 1:
        return None
    x = p0[0] + (p1[0] - p0[0]) * u
    y = p0[1] + (p1[1] - p0[1]) * u
    z = p0[2] + (p1[2] - p0[2]) * u + h * 4 * u * (1 - u)
    k = seed * 1.7
    return sheet(S, i, (x, y, z), (R(60) * math.sin(u * 7 * spin + k), R(50) * math.cos(u * 5 * spin + k * 2), u * 6 * spin + k))


def heap(S, key, loc, scale=1.0, rz=0.0):
    ob = S.extra["k6"]["heaps"][key]
    sc = scale if hasattr(scale, "__len__") else (scale, scale, scale)
    return S.show(ob, loc, (0, 0, rz), scale=sc)


def stack(S, key, loc, h=0.05, rz=0.0, parent=None):
    """반듯한 종이 뭉치 (높이 h)."""
    st = S.extra["k6"]["stacks"][key]
    st["top"].location.z = 1.0 + 0.002 / max(h, 0.003)
    return S.show(st["root"], loc, (0, 0, rz), parent=parent, scale=(1, 1, max(h, 0.003)))


# ====================================================================== 도장 + 자국
def build_stamps(S, K):
    M = K["M"]
    K["stamp"] = {}
    for kind, mat, txt in (("ok", M["red"], "확인"), ("x", M["blue"], "X")):
        root = A.empty(f"k6_stamp_{kind}", (0, 0, 0))
        SA.box("stamp_block", (0.105, 0.105, 0.05), (0, 0, 0.035), mat, 0.008, 3, parent=root)
        SA.box("stamp_rubber", (0.11, 0.11, 0.012), (0, 0, 0.006), M["dark"], 0.003, 2, parent=root)
        SA.cyl("stamp_neck", 0.02, 0.07, (0, 0, 0.09), M["wood"], 14, parent=root)
        A.sphere("stamp_knob", 0.036, M["wood"], (0, 0, 0.14), root)
        wt = em("k6_stamp_white", (1, 1, 1), 1.2)
        for rz in (0, 90, 180, 270):
            a = R(rz)
            text("stamp_t", txt, 0.04 if kind == "ok" else 0.05, wt, (math.sin(a) * 0.054, -math.cos(a) * 0.054, 0.035),
                 (R(90), 0, a), FK, root)
        K["stamp"][kind] = reg(S, f"stamp_{kind}", root)
    marks = []
    for i in range(N_MARK):
        root = A.empty(f"k6_mark{i}", (0, 0, 0))
        A.torus("mark_ring", 0.056, 0.008, M["redink"], (0, 0, 0.001), root).scale = (1, 1, 0.2)
        text("mark_t", "확인", 0.052, M["redink"], (0, 0, 0.001), (0, 0, 0), FK, root, extrude=0.001)
        marks.append(reg(S, f"mark{i}", root))
    K["marks"] = marks
    xs = []
    for i in range(3):
        root = A.empty(f"k6_markx{i}", (0, 0, 0))
        A.torus("markx_ring", 0.06, 0.007, M["blue"], (0, 0, 0.001), root).scale = (1, 1, 0.2)
        for a in (45, -45):
            SA.box("markx_bar", (0.105, 0.02, 0.002), (0, 0, 0.002), M["blue"], 0, 1, parent=root, rot=(0, 0, R(a)))
        xs.append(reg(S, f"markx{i}", root))
    K["marksx"] = xs
    hund = []
    for i in range(4):
        root = A.empty(f"k6_m100_{i}", (0, 0, 0))
        text("m100_t", "100점", 0.075, M["redink"], (0, 0, 0.001), (0, 0, R(8)), FHAND, root)
        A.torus("m100_ring", 0.085, 0.004, M["redink"], (0, 0.002, 0.001), root).scale = (1.25, 0.72, 0.2)
        hund.append(reg(S, f"m100_{i}", root))
    K["m100"] = hund
    # 허니가 손으로 친 X (빨간 펜)
    root = A.empty("k6_scribx", (0, 0, 0))
    for a in (50, -50):
        SA.box("scribx_bar", (0.2, 0.016, 0.0015), (0, 0, 0.0015), M["redink"], 0, 1, parent=root, rot=(0, 0, R(a)))
    K["scribx"] = reg(S, "scribx", root)


def stamp(S, kind="ok"):
    return S.extra["k6"]["stamp"][kind]


def mark(S, i, loc, rot=(0, 0, 0), parent=None, kind="ok", pop=1.0, scale=1.0):
    """도장 자국 i (평면 +Z). pop 0..1: 찍히는 순간 크게 → 제 크기."""
    K = S.extra["k6"]
    ob = {"ok": K["marks"], "x": K["marksx"], "100": K["m100"]}[kind]
    ob = ob[i % len(ob)]
    if pop <= 0:
        return None
    sc = scale * (1.0 + 0.8 * (1 - min(1.0, pop)) ** 2)
    return S.show(ob, loc, rot, parent=parent, scale=sc)


# ====================================================================== 꿀단지 'AI 밥'
JAR_W, JAR_H = 0.2, 0.27
LADLE_X = 0.08


def build_jar(S, K):
    M = K["M"]
    root = A.empty("k6_jar", (0, 0, 0))
    w, h = JAR_W, JAR_H
    SA.box("jar_glass", (w, w, h), (0, 0, h / 2), M["glass"], 0.03, 4, parent=root)
    hp = A.empty("jar_honey_piv", (0, 0, 0.012), root)
    SA.box("jar_honey", (w - 0.03, w - 0.03, h - 0.03), (0, 0, (h - 0.03) / 2), M["honey"], 0.02, 3, parent=hp)
    SA.cyl("jar_lid", w * 0.42, 0.04, (0, 0, h + 0.02), M["gold"], 24, parent=root, bev=0.006)
    SA.box("jar_label", (w * 0.86, 0.004, h * 0.44), (0, -w / 2 - 0.002, h * 0.52), M["white"], 0, 1, parent=root)
    text("jar_label_t", "AI 밥", 0.07, M["black"], (0, -w / 2 - 0.005, h * 0.52), (R(90), 0, 0), FK, root)
    # 영수증: 라벨 아래에서 바닥까지, 바닥에서 앞으로 길게
    rc = A.empty("jar_receipt", (0.055, -w / 2 - 0.004, 0), root)
    quad("jar_rc_v", 0.075, h * 0.34, M["lined"], rc, (0, -0.002, h * 0.17), (R(90), 0, 0))
    quad("jar_rc_f", 0.075, 0.62, M["lined"], rc, (0, -0.31, 0.003), (0, 0, 0))
    quad("jar_rc_curl", 0.075, 0.1, M["lined"], rc, (0, -0.65, 0.03), (R(40), 0, 0))
    text("jar_rc_t", "-₩", 0.05, M["redink"], (0, -0.5, 0.005), (0, 0, 0), FK, rc)
    # 국자 팔 (뚜껑 앞 가장자리 경첩) — 꿀 한 숟갈
    lp = A.empty("jar_ladle", (LADLE_X, -w / 2 + 0.01, h + 0.04), root)
    SA.cyl("ladle_stick", 0.011, 0.34, (0, 0, 0.17), M["wood"], 10, parent=lp)
    A.sphere("ladle_bowl", 0.045, M["wood"], (0, 0, 0.36), lp, scale=(1, 0.5, 1))
    glob = A.sphere("ladle_glob", 0.036, M["honey"], (0, -0.014, 0.36), lp, scale=(1, 0.5, 1))
    K["jar"] = dict(root=reg(S, "jar", root), honey=hp, receipt=rc, ladle=lp, glob=glob)
    # -₩30,000 팝업
    pops = []
    pmat = em("k6_money", (1.0, 0.08, 0.05), 3.0)
    for i in range(6):
        r2 = A.empty(f"k6_money{i}", (0, 0, 0))
        text("money_t", "-₩30,000", 0.11, pmat, (0, 0, 0), (R(90), 0, 0), FK, r2, extrude=0.004)
        text("money_s", "-₩30,000", 0.11, M["black"], (0.006, 0.006, -0.006), (R(90), 0, 0), FK, r2, extrude=0.002)
        pops.append(reg(S, f"money{i}", r2))
    K["money"] = pops


def jar(S, loc, level=1.0, ladle=0.0, receipt=True, rot=(0, 0, 0), parent=None, glob=True, scale=1.0):
    """꿀단지. level 0..1 꿀 높이, ladle 0..1 국자가 앞으로 숙여짐(1 = 바닥의 제럴드 입 위)."""
    j = S.extra["k6"]["jar"]
    j["honey"].scale = (1, 1, max(0.02, level))
    zero(j["receipt"], receipt)
    j["ladle"].rotation_euler = (R(18) + R(112) * max(0.0, min(1.0, ladle)), 0, 0)
    zero(j["glob"], glob)
    return S.show(j["root"], loc, rot, parent=parent, scale=scale)


def pop_money(S, i, loc, u, cam_loc, size=1.0):
    """'-₩30,000' 팝업 (u 0..1: 튀어나와 위로 떠오르며 사라짐). 카메라를 향한다."""
    if u <= 0 or u >= 1:
        return None
    ob = S.extra["k6"]["money"][i % 6]
    s = size * (min(1.0, u * 6) * (1 + 0.25 * math.sin(min(1.0, u * 6) * math.pi)) * (1.0 if u < 0.8 else max(0.0, (1 - u) / 0.2)))
    p = (loc[0], loc[1], loc[2] + 0.22 * u)
    d = Vector(cam_loc) - Vector(p)
    rz = math.atan2(d.x, -d.y)
    return S.show(ob, p, (0, R(6) * math.sin(u * 9), rz), scale=max(s, 0.0001))


# ====================================================================== 계약서 (피자 상자)
def build_contract(S, K):
    M = K["M"]
    ink = P.mat_ink("k6_marker", (0.015, 0.015, 0.02), 0.35)
    edge = P.mat_cardboard_edge()
    root = A.empty("k6_contract", (0, 0, 0))
    W = 0.44
    SA.box("ct_lid", (W, W * 0.74, 0.006), (0, W * 0.13, 0), M["card"], 0, 1, parent=root)
    for sx in (-1, 1):
        SA.box("ct_flap", (0.006, W * 0.74, 0.035), (sx * W / 2, W * 0.13, -0.017), edge, 0, 1, parent=root)
    SA.box("ct_flap_t", (W, 0.006, 0.035), (0, W / 2, -0.017), edge, 0, 1, parent=root)
    text("ct_title", "계약서", 0.07, M["redink"], (0, W * 0.37, 0.004), (0, 0, 0), FHAND, root)
    text("ct_c1", "제1조  돌 = 내 아이디어", 0.05, ink, (0, W * 0.2, 0.004), (0, 0, 0), FHAND, root)
    text("ct_c2", "제2조  벽 뚫지 마", 0.05, ink, (0, W * 0.05, 0.004), (0, 0, 0), FHAND, root)
    for i in range(3):       # 페퍼로니 기름 자국
        SA.cyl("ct_stain", 0.03, 0.001, ((-0.16, 0.17, 0.13)[i], (0.0, 0.17, -0.07)[i], 0.0035),
               pm("k6_grease", (0.5, 0.2, 0.08), 0.3), 14, parent=root)
    # 제3조 띠 (뜯어 먹는 조각) — 원점 = 띠 중심
    c3 = A.empty("k6_clause3", (0, 0, 0))
    SA.box("c3_strip", (W, W * 0.24, 0.006), (0, 0, 0), M["card"], 0, 1, parent=c3)
    text("c3_t", "제3조  꿀은 일할 때만", 0.05, ink, (0, 0, 0.004), (0, 0, 0), FHAND, c3)
    K["contract"] = dict(root=reg(S, "contract", root), c3=reg(S, "clause3", c3), c3_home=(0, -W * 0.36, 0), W=W)
    # 제4조 문짝 (구멍 1 을 덮는 피자 상자 조각). 경첩 = 왼쪽 세로 변 (원점), 판은 +X 로 뻗고 -Y... 벽에 붙이면 +X(실내)를 본다
    fl = A.empty("k6_flap", (0, 0, 0))
    fw, fh = HOLE1["hw"] * 2 + 0.14, HOLE1["hh"] + 0.1
    SA.box("fl_board", (0.012, fw, fh), (0.006, fw / 2, fh / 2), M["card"], 0, 1, parent=fl)
    text("fl_t1", "제4조", 0.2, pm("k6_marker_red", (0.6, 0.02, 0.02), 0.4), (0.014, fw / 2, fh * 0.66), (R(90), 0, R(90)), FHAND, fl)
    text("fl_t2", "래리는 노크할 것!", 0.105, ink, (0.014, fw / 2, fh * 0.36), (R(90), 0, R(90)), FHAND, fl)
    for z in (fh * 0.2, fh * 0.8):
        SA.box("fl_tape", (0.004, 0.13, 0.05), (0.016, 0.0, z), pm("k6_tape", (0.75, 0.75, 0.7), 0.3), 0, 1, parent=fl)
    SA.cyl("fl_stain", 0.07, 0.002, (0.014, fw * 0.8, fh * 0.14), pm("k6_grease", (0.5, 0.2, 0.08), 0.3), 14, rot=(0, R(90), 0), parent=fl)
    K["flap"] = dict(root=reg(S, "flap", fl), w=fw, h=fh)


def contract(S, loc, rot=(0, 0, 0), parent=None, c3=True, scale=0.7):
    """피자 상자 계약서 (글씨 면 +Z, 읽는 위쪽 +Y). c3=True 면 제3조 띠가 붙어 있다."""
    c = S.extra["k6"]["contract"]
    S.show(c["root"], loc, rot, parent=parent, scale=scale)
    if c3:
        S.show(c["c3"], c["c3_home"], (0, 0, 0), parent=c["root"], scale=1.0)
    return c


def flap(S, open_=0.0):
    """제4조 문짝: 구멍 1 앞에 테이프로 붙임. open_ 0..1 = 실내 쪽으로 문처럼 열림."""
    f = S.extra["k6"]["flap"]
    y0 = HOLE1["y"] - f["w"] / 2
    return S.show(f["root"], (WALL_X + 0.004, y0, 0.0), (0, 0, -R(105) * open_))


# ====================================================================== 돌 보드
def build_board(S, K):
    M = K["M"]
    root = A.empty("k6_board", (0, 0, 0))
    bw, bh = 0.5, 0.36
    SA.box("bd_cork", (bw, bh, 0.012), (0, 0, 0), pm("k6_cork", (0.62, 0.42, 0.24), 0.8), 0, 1, parent=root)
    for sy in (-1, 1):
        SA.box("bd_fr", (bw + 0.03, 0.02, 0.02), (0, sy * bh / 2, 0.003), M["woodd"], 0.003, 2, parent=root)
    for sx in (-1, 1):
        SA.box("bd_fr", (0.02, bh + 0.03, 0.02), (sx * bw / 2, 0, 0.003), M["woodd"], 0.003, 2, parent=root)
    K["board"] = reg(S, "board", root)
    stones = []
    for i in range(N_STONE):
        rt = A.empty(f"k6_stone{i}", (0, 0, 0))
        pb = P.pebble(seed=40 + i, size=0.085, flat=0.55, parent=rt, name=f"k6_stone_m{i}")
        hh = pb.get("half_h", 0.02)
        pb.location = (0, 0, hh)
        bs = bulb_sticker(f"k6_stone_b{i}", 0.027, M, parent=rt)
        bs.location = (0, 0, hh * 2 + 0.001)
        rs = raccoon_sticker(f"k6_stone_r{i}", 0.027, M, parent=rt)
        rs.location = (0, 0, hh * 2 + 0.0015)
        stones.append(dict(root=reg(S, f"stone{i}", rt), bulb=bs, rac=rs))
    K["stones"] = stones
    K["board_slots"] = [(-0.18 + 0.09 * (i % 5), 0.075 - 0.15 * (i // 5), 0.006) for i in range(10)]
    # 제럴드 상자
    bx = A.empty("k6_gbox", (0, 0, 0))
    s = 0.56
    for nm, size, loc in (("b", (s, s, 0.012), (0, 0, 0.006)), ("l", (0.012, s, s), (-s / 2, 0, s / 2)), ("r", (0.012, s, s), (s / 2, 0, s / 2)),
                          ("k", (s, 0.012, s), (0, s / 2, s / 2)), ("f", (s, 0.012, s), (0, -s / 2, s / 2))):
        SA.box("gbox_" + nm, size, loc, M["card"], 0, 1, parent=bx)
    text("gbox_t", "제럴드 ×12", 0.085, M["black"], (0, -s / 2 - 0.008, s * 0.55), (R(90), 0, 0), FK, bx)
    K["gbox"] = reg(S, "gbox", bx)


def stone(S, i, loc, rot=(0, 0, 0), parent=None, sticker="bulb", scale=1.0):
    st = S.extra["k6"]["stones"][i % N_STONE]
    zero(st["bulb"], sticker == "bulb")
    zero(st["rac"], sticker == "raccoon")
    return S.show(st["root"], loc, rot, parent=parent, scale=scale)


def board(S, loc, rot=(0, 0, 0), parent=None, stones=range(10), sticker="bulb", scale=1.0):
    """돌 보드 (판 면 +Z). stones: 붙어 있는 돌 번호들."""
    K = S.extra["k6"]
    b = S.show(K["board"], loc, rot, parent=parent, scale=scale)
    for i in stones:
        stone(S, i, K["board_slots"][i], (0, 0, 0), parent=b, sticker=sticker)
    return b


# ====================================================================== 천장 뚜껑 + 사르코 팔 + 지팡이
ARM_LEN = 1.25
CANE_LEN = 1.55
CEIL = 2.95


def build_hatch(S, K):
    M = K["M"]
    root = A.empty("k6_hatch", (0, 0, 0))
    s = 0.66
    for sx in (-1, 1):
        SA.box("ht_fr", (0.06, s + 0.12, 0.05), (sx * (s / 2 + 0.03), 0, -0.025), M["woodd"], 0.005, 2, parent=root)
        SA.box("ht_fr", (s + 0.12, 0.06, 0.05), (0, sx * (s / 2 + 0.03), -0.025), M["woodd"], 0.005, 2, parent=root)
    SA.box("ht_dark", (s, s, 0.004), (0, 0, -0.006), em("k6_void", (0, 0, 0), 0.0), 0, 1, parent=root)
    lid = A.empty("ht_lid", (0, s / 2, -0.03), root)
    SA.box("ht_lid_b", (s, s, 0.035), (0, -s / 2, 0), M["wood"], 0.005, 2, parent=lid)
    SA.cyl("ht_ring", 0.035, 0.012, (0, -s * 0.8, -0.022), M["gold"], 14, parent=lid)
    arm = A.empty("ht_arm", (0, 0, 0), root)
    SA.cyl("arm_sleeve", 0.075, ARM_LEN + 0.8, (0, 0, -ARM_LEN / 2 + 0.4), M["navy"], 20, parent=arm)
    SA.cyl("arm_cuff", 0.08, 0.06, (0, 0, -ARM_LEN - 0.02), M["white"], 20, parent=arm)
    A.sphere("arm_link", 0.016, M["gold"], (0, -0.08, -ARM_LEN - 0.02), arm)
    A.sphere("arm_fist", 0.085, M["skin"], (0, 0, -ARM_LEN - 0.12), arm, scale=(1, 1.1, 1))
    cz = -ARM_LEN - 0.12
    A.sphere("cane_knob", 0.05, M["gold"], (0, -0.02, cz + 0.11), arm)
    SA.cyl("cane", 0.022, CANE_LEN, (0, -0.02, cz - CANE_LEN / 2 + 0.08), M["woodd"], 12, parent=arm)
    SA.cyl("cane_tip", 0.028, 0.05, (0, -0.02, cz - CANE_LEN + 0.1), M["dark"], 12, parent=arm)
    tg = A.empty("cane_tag", (0, -0.045, cz - CANE_LEN + 0.72), arm, rot=(0, R(6), 0))
    SA.box("tag_card", (0.3, 0.006, 0.15), (0.17, 0, -0.03), M["cream"], 0.004, 2, parent=tg)
    text("tag_t", "투자자", 0.1, M["black"], (0.17, -0.005, -0.03), (R(90), 0, 0), FK, tg)
    SA.cyl("tag_str", 0.004, 0.06, (0.01, 0, 0.0), M["red"], 6, rot=(0, R(90), 0), parent=tg)
    K["hatch"] = dict(root=reg(S, "hatch", root), lid=lid, arm=arm, tag=tg, tip_z=ARM_LEN + 0.12 + CANE_LEN - 0.1)


def hatch(S, x, y, open_=0.0, drop=0.0, lean=(0.0, 0.0), z=CEIL, tag_sw=0.0, yaw=0.0):
    """천장 뚜껑 (x,y). open_ 0..1 뚜껑 열림, drop 0..1 팔+지팡이가 내려옴 (1 = 지팡이 끝이 바닥),
    lean=(rx, ry) 라디안: 천장 축으로 살짝 기울여 지팡이 끝으로 찌르기. 반환: 지팡이 끝 월드 위치."""
    h = S.extra["k6"]["hatch"]
    S.show(h["root"], (x, y, z - 0.002), (0, 0, yaw))
    h["lid"].rotation_euler = (-R(100) * open_, 0, 0)
    up = (h["tip_z"] - z) + (1 - drop) * (z + 0.15)          # drop=1 → 끝이 바닥(z=0)
    h["arm"].location = (0, 0, up)
    h["arm"].rotation_euler = (lean[0], lean[1], 0)
    zero(h["arm"], drop > 0.01)
    h["tag"].rotation_euler = (0, R(6) + tag_sw, 0)
    L = h["tip_z"]
    return (x + math.sin(lean[1]) * -L, y + math.sin(lean[0]) * L, z + up - L * math.cos(lean[0]) * math.cos(lean[1]))


# ====================================================================== 되돌리기 버튼, 꿀 자국, 혀, 너구리 손/꼬리, 큰 종이 글씨
def build_misc(S, K):
    M = K["M"]
    # ---- 되돌리기 버튼
    root = A.empty("k6_undo", (0, 0, 0))
    SA.box("undo_base", (0.3, 0.3, 0.05), (0, 0, 0.025), M["dark"], 0.01, 3, parent=root)
    dome_m = SA.mat_emit("k6_undo_dome", (0.1, 0.45, 1.0), 1.2)
    dome = SA.cyl("undo_dome", 0.11, 0.06, (0, 0, 0.075), dome_m, 24, parent=root, bev=0.02)
    sign = A.empty("undo_sign", (0, 0.2, 0.0), root, rot=(R(-12), 0, 0))
    SA.box("undo_plate", (0.62, 0.012, 0.19), (0, 0, 0.145), M["white"], 0.004, 2, parent=sign)
    SA.box("undo_leg", (0.03, 0.012, 0.06), (0, 0, 0.03), M["dark"], 0, 1, parent=sign)
    text("undo_arrow", "↩", 0.13, M["blue"], (-0.225, -0.008, 0.15), (R(90), 0, 0), FSYM, sign)
    text("undo_t", "되돌리기", 0.105, M["black"], (0.06, -0.008, 0.145), (R(90), 0, 0), FK, sign)
    text("undo_a2", "↩", 0.1, em("k6_undo_w", (1, 1, 1), 1.5), (0, 0, 0.107), (0, 0, 0), FSYM, root)
    K["undo"] = dict(root=reg(S, "undo", root), dome=dome, mat=dome_m)
    # ---- 혀 (허니/아델/래리): 원점 = 혀뿌리, -Y 로 늘어짐
    K["tongue"] = {}
    for who, sc in (("honey", 1.0), ("adele", 0.8), ("larry", 0.62)):
        rt = A.empty(f"k6_tongue_{who}", (0, 0, 0))
        A.sphere("tongue_m", 1.0, M["pink"], (0, -0.04 * sc, 0), rt, scale=(0.024 * sc, 0.05 * sc, 0.008 * sc))
        A.sphere("tongue_t", 1.0, M["pink"], (0, -0.08 * sc, -0.004 * sc), rt, scale=(0.027 * sc, 0.022 * sc, 0.009 * sc))
        K["tongue"][who] = reg(S, f"tongue_{who}", rt)
    # ---- 너구리 팔: 원점 = 손바닥, 팔은 -X 로 뻗어 벽 속으로
    pw = A.empty("k6_paw", (0, 0, 0))
    SA.cyl("paw_arm", 0.03, 0.6, (-0.33, 0, 0), M["fur"], 12, rot=(0, R(90), 0), parent=pw)
    A.sphere("paw_hand", 1.0, M["furd"], (-0.01, 0, 0), pw, scale=(0.05, 0.045, 0.022))
    fingers = []
    for k in range(5):
        a = R(-50 + 25 * k)
        fp = A.empty("paw_fp", (0.02 + 0.016 * math.cos(a), 0.034 * math.sin(a), 0), pw, rot=(0, 0, a))
        SA.cyl("paw_f", 0.009, 0.055, (0.028, 0, 0), M["furd"], 8, rot=(0, R(90), 0), parent=fp)
        fingers.append(fp)
    K["paw"] = dict(root=reg(S, "paw", pw), fingers=fingers)
    # ---- 너구리 꼬리: 원점 = 뿌리, +X 로 뻗음 (줄무늬)
    tl = A.empty("k6_tail", (0, 0, 0))
    for k in range(7):
        r0 = 0.05 * (1 - 0.1 * abs(k - 2.5))
        A.sphere("tail_seg", 1.0, M["furd"] if k % 2 else M["fur"], (0.06 * k, 0.012 * math.sin(k * 1.3), 0), tl,
                 scale=(0.045, r0, r0))
    K["tail"] = reg(S, "tail", tl)
    # ---- 큰 종이 (제럴드 글씨 클로즈업): 면 +Z, 위쪽 +Y. 세로 0.42
    dw, dh = 0.3, 0.42
    doc = A.empty("k6_doc", (0, 0, 0))
    SA.box("doc_sheet", (dw, dh, 0.002), (0, 0, 0), M["paper"], 0, 1, parent=doc)
    grey = pm("k6_doc_grey", (0.6, 0.6, 0.63), 0.7)
    for k in range(3):
        SA.box("doc_line", (dw * (0.72, 0.6, 0.66)[k], 0.008, 0.0005), (-dw * (0.04, 0.1, 0.07)[k], dh * 0.42 - 0.022 * k, 0.0014), grey, 0, 1, parent=doc)
    ink = pm("k6_doc_ink", (0.02, 0.02, 0.03), 0.5)
    reply = A.empty("doc_reply", (0, 0, 0.0016), doc)
    text("doc_t1", "정확한 지적", 0.054, ink, (0, dh * 0.2, 0), (0, 0, 0), FK, reply)
    text("doc_t2", "이십니다!", 0.054, ink, (0, dh * 0.045, 0), (0, 0, 0), FK, reply)
    chk = A.empty("doc_check", (-dw * 0.3, -dh * 0.16, 0.0016), doc)
    SA.box("doc_chk_box", (0.062, 0.062, 0.001), (0, 0, 0), M["green"], 0.006, 2, parent=chk)
    text("doc_chk_t", "✓", 0.06, em("k6_doc_w", (1, 1, 1), 1.0), (0, 0, 0.001), (0, 0, 0), FSYM, chk)
    sc100 = A.empty("doc_100", (dw * 0.1, -dh * 0.17, 0.0018), doc)
    text("doc_100_t", "100점.", 0.092, M["redink"], (0, 0, 0), (0, 0, R(5)), FHAND, sc100)
    und = SA.box("doc_100_u", (0.2, 0.008, 0.0006), (0.0, -0.05, 0), M["redink"], 0, 1, parent=sc100, rot=(0, 0, R(3)))
    _ = und
    sx = A.empty("doc_scribx", (0, dh * 0.33, 0.0017), doc)
    for a in (40, -40):
        SA.box("doc_sx_bar", (0.2, 0.014, 0.0008), (0, 0, 0), M["redink"], 0, 1, parent=sx, rot=(0, 0, R(a)))
    xs = A.empty("doc_xstamp", (dw * 0.18, dh * 0.36, 0.0017), doc)
    A.torus("doc_xs_ring", 0.055, 0.007, M["blue"], (0, 0, 0), xs).scale = (1, 1, 0.2)
    for a in (45, -45):
        SA.box("doc_xs_bar", (0.095, 0.018, 0.0012), (0, 0, 0), M["blue"], 0, 1, parent=xs, rot=(0, 0, R(a)))
    K["doc"] = dict(root=reg(S, "doc", doc), reply=reply, check=chk, s100=sc100, scribx=sx, xstamp=xs)
    # ---- 제럴드 펜 팔 (빨간 펜): 원점 = 제럴드 옆구리, 펜촉 = (0,-0.2,0) 쯤
    pen = A.empty("k6_pen", (0, 0, 0))
    SA.cyl("pen_rod", 0.006, 0.16, (0, -0.07, 0.05), M["grey"], 8, rot=(R(55), 0, 0), parent=pen)
    SA.cyl("pen_body", 0.012, 0.13, (0, -0.16, 0.06), M["red"], 10, rot=(R(-25), 0, 0), parent=pen)
    A.cone("pen_tip", 0.012, 0.001, 0.03, M["dark"], (0, -0.193, -0.012), pen, rot=(R(155), 0, 0))
    K["pen"] = reg(S, "pen", pen)
    # ---- 눈 밑 다크서클 (허니)
    bags = []
    bm_ = pm("k6_eyebag", (0.42, 0.36, 0.5), 0.6)
    for i in range(2):
        b = A.sphere(f"k6_eyebag{i}", 1.0, bm_, (0, 0, 0), None, scale=(0.02, 0.006, 0.009))
        bags.append(reg(S, f"eyebag{i}", b))
    K["eyebags"] = bags


def undo_button(S, loc, press=0.0, rz=0.0):
    u = S.extra["k6"]["undo"]
    u["dome"].location.z = 0.075 - 0.028 * press
    set_emit(u["mat"], 1.2 + 5.0 * press)
    return S.show(u["root"], loc, (0, 0, rz))


def tongue(S, who, rig, amt=1.0, side=1.0):
    """혀 쏙 (죽은 척). 허니: jaw, 아델: beak_low, 래리: jaw 에 붙는다."""
    if amt <= 0.01:
        return
    ob = S.extra["k6"]["tongue"][who]
    if who == "honey":
        S.show(ob, (0.012 * side, -0.075, 0.004), (R(-28), 0, R(-26) * side), parent=rig.jaw, scale=amt)
    elif who == "adele":
        S.show(ob, (0.004 * side, -0.035, 0.002), (R(-35), 0, R(-30) * side), parent=rig.beak_low, scale=amt)
    else:
        S.show(ob, (0.004 * side, -0.03, 0.002), (R(-30), 0, R(-25) * side), parent=rig.jaw, scale=amt)


def paw(S, tip, yaw=0.0, grab=0.0, pitch=0.0):
    """너구리 손: 손바닥이 tip 에. yaw=0 이면 팔이 -X(벽 속)에서 나온다. grab 0..1 손가락 오므림."""
    p = S.extra["k6"]["paw"]
    for k, f in enumerate(p["fingers"]):
        f.rotation_euler = (0, R(70) * grab, R(-50 + 25 * k) * (1 - 0.5 * grab))
    return S.show(p["root"], tip, (0, pitch, yaw))


def tail(S, loc, rz=0.0, wag=0.0):
    return S.show(S.extra["k6"]["tail"], loc, (0, 0, rz + wag))


def doc(S, loc, rot=(0, 0, 0), parent=None, reply=0.0, check=0.0, s100=0.0, scribx=0.0, xstamp=0.0, scale=1.0):
    """큰 종이. reply/check/s100/scribx/xstamp 0..1: 각 요소 나타남(1 = 다 보임). s100 은 왼쪽부터 써 나감."""
    d = S.extra["k6"]["doc"]
    zero(d["reply"], reply > 0.01)
    zero(d["check"], check > 0.01)
    d["check"].scale = (0.0001,) * 3 if check <= 0.01 else (1 + 0.6 * (1 - min(1, check)) ** 2,) * 3
    d["s100"].scale = (max(0.0001, min(1.0, s100)), 1 if s100 > 0.01 else 0.0001, 1)
    zero(d["scribx"], scribx > 0.01)
    d["xstamp"].scale = (0.0001,) * 3 if xstamp <= 0.01 else (1 + 0.8 * (1 - min(1, xstamp)) ** 2,) * 3
    return S.show(d["root"], loc, rot, parent=parent, scale=scale)


def build_trail(S, K):
    """바닥의 꿀 자국: 월드 좌표 점들을 따라 납작한 꿀 방울."""
    M = K["M"]
    K["trail_root"] = reg(S, "trail", A.empty("k6_trail", (0, 0, 0)))
    K["trail_n"] = 0


def trail(S, pts, seed=1):
    """pts: [(x,y), ...] 폴리라인 (처음 호출 때 생성)."""
    K = S.extra["k6"]
    rt = K["trail_root"]
    if not K["trail_n"]:
        rnd = random.Random(seed)
        n = 0
        for a, b in zip(pts[:-1], pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            k = max(2, int(L / 0.07))
            for j in range(k):
                u = j / k
                r = rnd.uniform(0.028, 0.06)
                A.sphere("trail_b", 1.0, K["M"]["honey"], (a[0] + (b[0] - a[0]) * u + rnd.uniform(-0.03, 0.03),
                                                           a[1] + (b[1] - a[1]) * u + rnd.uniform(-0.03, 0.03), 0.004), rt,
                         scale=(r * rnd.uniform(1.0, 1.7), r, 0.006), seg=10)
                n += 1
        K["trail_n"] = n
    return S.show(rt, (0, 0, 0), (0, 0, 0))


# ====================================================================== 세트 손질 + 전체 빌드
def build(S):
    K = S.extra["k6"] = dict(M=MATS())
    O = S.sd["objects"]
    # 큰 소파 → 동물 크기 스타트업 소파 (절반 크기)로 앞무대에, 커피테이블은 치움
    couch = O["couch"]
    couch.scale = (0.5, 0.5, 0.5)
    couch.location = (COUCH[0], COUCH[1], 0.0)
    K["couch"] = couch
    vis(O["coffee_table"], False)
    vis(O["coaster"], False)
    for nm in ("fiddle_plant", "snake_plant"):
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            vis(ob, False)
    for o in bpy.data.objects:
        if o.name.startswith("poster_coney") or (o.parent is not None and o.parent.name.startswith("poster_coney")):
            o.hide_render = True
    build_hole(S, K, 1, HOLE1)
    build_hole(S, K, 2, HOLE2)
    build_larry_office(S, K)
    build_monitor(S, K, "mon", MON, "증명사진 앱")
    build_monitor(S, K, "lmon", L_MON, "래리 사진관", w=0.95, h=0.62, seed=3)
    build_beacon(S, K, "beacon", (MON[0], MON[1] - 0.06, MON[2] + MON_SIZE[1] / 2 + 0.04))
    build_beacon(S, K, "lbeacon", (L_MON[0], L_MON[1] - 0.06, L_MON[2] + 0.31 + 0.04))
    build_geralds(S, K)
    build_paper(S, K)
    build_stamps(S, K)
    build_jar(S, K)
    build_contract(S, K)
    build_board(S, K)
    build_hatch(S, K)
    build_misc(S, K)
    build_trail(S, K)
    # 정면 보조광 (시트콤 고키) — ep1 과 같은 방식
    d = bpy.data.lights.new("k6_front_fill", "AREA")
    d.shape = "RECTANGLE"
    d.size, d.size_y, d.energy = 4.5, 1.6, 260.0
    o = A.link(bpy.data.objects.new("k6_front_fill", d))
    o.location = (-0.5, -3.4, 2.3)
    o.rotation_euler = (Vector((-0.5, 0.6, 0.3)) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler()
    o.visible_glossy = False
    K["fill"] = o
    return K
