"""EP2 키트 — ep2_cuts.setup(S) 가 부르는 에셋 빌더 + 컷에서 쓰는 헬퍼.

S.extra 에 들어가는 것 (자세한 건 ep2_cuts.py 머리말):
  아파트(원점): cab(싱크대 찬장 문 리그), pots, peanut*, phone, laptop, trash_bag, doorbell, box_small, box_fridge,
               box_fragile(+눈), honey_dirt, dirt_spill
  계단 세트(STOOP = x+40): stoop(sd), step_broken, hole, dust
  굴 세트(BURROW = x+80): burrow(dict), burrow_piles, flat_boxes, sauce_full/empty
  거북: turtle (assets_ep2.Turtle)

매 프레임 S.reset() 뒤에 kit_reset(S) 가 자동 실행된다(설치: install(S)) → 모든 움직이는 에셋이 '집'으로 돌아감.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import animals as A  # noqa: E402
import set_apartment as SA  # noqa: E402
import props as P  # noqa: E402
import assets_ep2 as E  # noqa: E402

R = math.radians
TEX = "/home/user/dejalal/build/ep2/tex"
STOOP = Vector((40.0, 0.0, 0.0))
BURROW = Vector((80.0, 0.0, 0.0))
Z_LAND = E.Z_LAND
FONT_LAT = E.FONT_LAT
FONT_KO = E.FONT_KO


# ======================================================================= 공통
def _mov(S, ob, home_parent=None):
    """매 프레임 집(현재 transform)으로 되돌릴 오브젝트로 등록."""
    S.extra.setdefault("_movable", []).append(
        (ob, ob.parent, ob.location.copy(), ob.rotation_euler.copy(), ob.scale.copy()))
    return ob


def _park(S, ob):
    """기본은 무대 밖에 숨겨 두는 소품."""
    ob.parent = None
    ob.location = S.OFF
    ob.rotation_euler = (0, 0, 0)
    _mov(S, ob)
    return ob


def kit_reset(S):
    for ob, par, loc, rot, sc in S.extra.get("_movable", []):
        if ob.parent is not par:
            ob.parent = par
            if par is not None:
                ob.matrix_parent_inverse.identity()
        ob.location, ob.rotation_euler, ob.scale = loc.copy(), rot.copy(), sc.copy()
    t = S.extra.get("turtle")
    if t is not None:
        t.state["neck_open"] = 1.0
        E.turtle_close(t, 0.0)
        E.turtle_neck(t, 1.0)
        E.turtle_blink(t, 0.0)
        E.turtle_mouth(t, 0.0)
        t.head.rotation_euler = (0, 0, 0)
    sash = S.rig_set.get("window_sash")
    if sash is not None:
        SA.open_window(S.sd, 0.0)
    lap = S.extra.get("laptop")
    if lap:
        lap["img"].image = lap["frames"][0]
    fb = S.extra.get("box_fragile")
    if fb:
        fragile_eyes(S, 0.0)


def install(S):
    orig = S.reset

    def reset():
        orig()
        kit_reset(S)
    S.reset = reset


def find(prefix, pred=lambda o: True):
    return [o for o in bpy.data.objects if o.name.startswith(prefix) and pred(o)]


def _empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    return A.empty(name, loc, parent, rot)


def _img_mat(name, path, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path, check_existing=True)
    tx.extension = "CLIP"
    em.inputs["Strength"].default_value = strength
    nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m, tx


def _plane(name, w, h, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """XZ 평면(앞=-Y), UV 0..1."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    ob = A.link(bpy.data.objects.new(name, me))
    ob.data.materials.append(mat)
    ob.location, ob.rotation_euler = loc, rot
    if parent:
        ob.parent = parent
    return ob


# ======================================================================= 아파트: 찬장 문 리그
CAB_X = 2.6 - 0.6 - 0.005     # 문 앞면 x (1.995)
CAB_Y = 0.265                 # 가운데(싱크대 밑) 문 중심 y
CAB_W = 1.37 / 3 - 0.01       # 문 폭
HINGE = (CAB_X - 0.012, CAB_Y - CAB_W / 2 - 0.002, 0.0)


def build_cabinet(S, M):
    """싱크대 밑 가운데 찬장: 문을 경첩 empty 에 붙이고, 몸통에 빈 공간 + 바닥 흙구멍 + 냄비 더미."""
    door_objs = find("cab_door", lambda o: abs(o.location.y - CAB_Y) < 0.05)
    knobs = find("cab_knob", lambda o: abs(o.location.z - 0.58) < 0.02 and abs(o.location.y - CAB_Y) < 0.25)
    hinge = _empty("cab_hinge", HINGE)
    bpy.context.view_layer.update()
    for o in door_objs + knobs:
        mw = o.matrix_world.copy()
        o.parent = hinge
        o.matrix_parent_inverse = hinge.matrix_world.inverted()
        o.matrix_world = mw
    _mov(S, hinge)
    # 몸통 파내기
    body = find("cab_body")
    y0, y1 = CAB_Y - CAB_W / 2 + 0.015, CAB_Y + CAB_W / 2 - 0.015
    if body:
        cut = SA.box("cab_cavity_cut", (0.54, y1 - y0, 0.56), (2.31, (y0 + y1) / 2, 0.4), None)
        mod = body[0].modifiers.new("cavity", "BOOLEAN")
        mod.operation, mod.object = "DIFFERENCE", cut
        try:
            mod.solver = "EXACT"
        except Exception:
            pass
        cut.hide_render = True
        cut.hide_viewport = True
    ply = A.principled("cab_inside", (0.11, 0.075, 0.05), rough=0.8)
    SA.box("cab_in_back", (0.02, y1 - y0, 0.56), (2.57, (y0 + y1) / 2, 0.4), ply)
    SA.box("cab_in_top", (0.54, y1 - y0, 0.02), (2.31, (y0 + y1) / 2, 0.675), ply)
    SA.cyl("cab_drain_pipe", 0.02, 0.4, (2.42, CAB_Y + 0.08, 0.48), A.principled("pvc", (0.75, 0.74, 0.7), 0.4))
    # 바닥의 흙구멍 (허니가 지하실에서 올라온 길)
    blk = A.principled("hole_black", (0.003, 0.002, 0.002), rough=1.0)
    dirt = SA.mat_dirt("ep2_dirt")
    A.sphere("cab_hole", 0.2, blk, (2.3, CAB_Y, 0.125), scale=(1.1, 0.95, 0.02))
    rnd = random.Random(4)
    for k in range(14):
        a = 2 * math.pi * k / 14
        A.sphere("cab_hole_rim", rnd.uniform(0.03, 0.05), dirt,
                 (2.3 + 0.23 * math.cos(a), CAB_Y + 0.2 * math.sin(a), 0.125), scale=(1, 1, 0.45))
    # 문 앞 바닥에 흙 흘린 자국 (허니가 나온 뒤 보이게: dirt_spill)
    sp = _empty("dirt_spill", (1.75, CAB_Y, 0.0))
    for k in range(22):
        A.sphere("dirt_spill_lump", rnd.uniform(0.012, 0.035), dirt,
                 (rnd.uniform(-0.35, 0.18), rnd.uniform(-0.2, 0.2), 0.0), sp, scale=(1, 1, 0.5))
    S.extra["dirt_spill"] = _park(S, sp)
    S.extra["cab"] = dict(hinge=hinge, door=door_objs, cavity=((2.04, y0, 0.12), (2.58, y1, 0.68)))


def cab(S, open_amt=0.0, loc=None, rot=None):
    """찬장 문: open_amt 0..1 (경첩 기준 바깥 -X 로 105도). loc/rot 주면 경첩째 뜯겨 자유 이동(월드)."""
    h = S.extra["cab"]["hinge"]
    if loc is not None:
        h.location = loc
        h.rotation_euler = rot or (0, 0, 0)
    else:
        h.rotation_euler = (0, 0, R(105) * open_amt)
    return h


# ======================================================================= 냄비·프라이팬
def build_pots(S):
    steel = P.mat_metal("pot_steel", (0.62, 0.62, 0.64), rough=0.22)
    iron = P.mat_metal("pan_iron", (0.05, 0.05, 0.055), rough=0.45)
    black = A.principled("pot_handle", (0.02, 0.02, 0.02), rough=0.5)
    pots = []
    # 1 큰 냄비
    r = _empty("pot_big")
    SA.cyl("pot_big_body", 0.11, 0.13, (0, 0, 0.065), steel, seg=32, parent=r, bev=0.004)
    for sx in (-1, 1):
        SA.box("pot_big_ear", (0.05, 0.025, 0.012), (sx * 0.13, 0, 0.11), black, bev=0.004, parent=r)
    pots.append(r)
    # 2 프라이팬
    r = _empty("pan")
    SA.cyl("pan_body", 0.12, 0.04, (0, 0, 0.02), iron, seg=32, r2=0.135, parent=r, bev=0.004)
    SA.box("pan_handle", (0.2, 0.025, 0.014), (0.23, 0, 0.035), black, bev=0.005, parent=r, rot=(0, R(-10), 0))
    pots.append(r)
    # 3 편수 냄비
    r = _empty("saucepan")
    SA.cyl("saucepan_body", 0.075, 0.09, (0, 0, 0.045), steel, seg=28, parent=r, bev=0.003)
    SA.box("saucepan_handle", (0.17, 0.022, 0.012), (0.16, 0, 0.08), black, bev=0.004, parent=r)
    pots.append(r)
    # 4 뚜껑
    r = _empty("pot_lid")
    SA.cyl("pot_lid_disc", 0.115, 0.012, (0, 0, 0.006), steel, seg=32, r2=0.08, parent=r, bev=0.003)
    A.sphere("pot_lid_knob", 0.016, black, (0, 0, 0.022), r, scale=(1, 1, 0.6))
    pots.append(r)
    # 5 작은 냄비
    r = _empty("pot_small")
    SA.cyl("pot_small_body", 0.07, 0.07, (0, 0, 0.035), steel, seg=28, parent=r, bev=0.003)
    pots.append(r)
    # 기본 위치: 찬장 안에 쌓임
    home = [((2.3, CAB_Y - 0.08, 0.13), (0, 0, 0)), ((2.28, CAB_Y + 0.1, 0.13), (0, 0, R(80))),
            ((2.35, CAB_Y - 0.05, 0.26), (0, 0, R(30))), ((2.3, CAB_Y + 0.05, 0.3), (R(70), 0, 0)),
            ((2.25, CAB_Y + 0.12, 0.17), (0, 0, 0))]
    for ob, (l, rr) in zip(pots, home):
        ob.location, ob.rotation_euler = l, rr
        _mov(S, ob)
    S.extra["pots"] = pots


def pots_spill(S, t, t0):
    """t0 에 문이 벌컥 → 냄비들이 바닥으로 와르르 쏟아짐 (구르고 튀고 멈춤)."""
    land = [((1.62, CAB_Y - 0.25), R(25)), ((1.18, CAB_Y - 0.42), R(-60)), ((1.78, CAB_Y + 0.42), R(140)),
            ((1.3, CAB_Y - 0.05), R(10)), ((1.7, CAB_Y + 0.05), R(0))]
    for i, ob in enumerate(S.extra["pots"]):
        d = t0 + 0.05 * i
        x = min(1.0, max(0.0, (t - d) / 0.55))
        if t < d:
            continue
        hx, hy, hz = S.extra["_home_pots"][i] if "_home_pots" in S.extra else ob.location
        (lx, ly), lr = land[i]
        e = 1 - (1 - x) ** 2
        z = max(0.0, hz * (1 - x) + 0.18 * math.sin(math.pi * x)) if x < 1 else 0.0
        # 착지 후 작은 튐
        z += 0.03 * abs(math.sin((t - d - 0.55) * 14)) * math.exp(-(t - d - 0.55) * 6) if x >= 1 else 0
        ob.location = (hx + (lx - hx) * e, hy + (ly - hy) * e, z)
        spin = R(200) * e
        tilt = R(70) * math.sin(math.pi * x) if i != 3 else R(70) * (1 - e) + R(8) * e
        ob.rotation_euler = (tilt, 0, lr * e + spin * (1 if i % 2 else -1) * (1 - e))
        if i == 3 and x >= 1:   # 뚜껑: 바닥에서 동전처럼 빙글빙글
            tt = t - d - 0.55
            ob.rotation_euler = (R(10) * math.exp(-tt * 2) * math.cos(tt * 18), R(10) * math.exp(-tt * 2) * math.sin(tt * 18), lr)


# ======================================================================= 땅콩
def mat_peanut():
    m, nt, b = SA._mat("peanut_shell")
    v = SA._coords(nt, "Object")
    n = SA._noise(nt, v, 220.0, 3.0, 0.6)
    c = SA._ramp(nt, n.outputs["Fac"], [(0.3, (0.45, 0.3, 0.16)), (0.7, (0.62, 0.45, 0.27))])
    SA._L(nt, c.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    SA._bump(nt, n.outputs["Fac"], 0.5, 0.002, b)
    return m


def peanut(name, mat, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), s=1.0):
    r = _empty(name, loc, parent, rot)
    A.sphere(name + "_a", 0.0085 * s, mat, (0, -0.009 * s, 0), r, scale=(1, 1.15, 1))
    A.sphere(name + "_b", 0.0095 * s, mat, (0, 0.009 * s, 0), r, scale=(1, 1.2, 1))
    A.sphere(name + "_w", 0.0072 * s, mat, (0, 0, 0), r)
    return r


def build_peanuts(S):
    m = mat_peanut()
    paper = A.principled("peanut_bag", (0.5, 0.36, 0.2), rough=0.9)
    bag = _empty("peanut_bag")
    SA.box("peanut_bag_body", (0.12, 0.08, 0.15), (0, 0, 0.075), paper, bev=0.004, parent=bag, sag=0.01, cuts=2)
    SA.text("peanut_bag_txt", "PEANUTS", 0.018, (0, -0.0405, 0.09), A.principled("bag_ink", (0.5, 0.04, 0.03)),
            font=FONT_LAT, extrude=0.0, parent=bag)
    rnd = random.Random(2)
    for k in range(9):
        peanut(f"bag_peanut{k}", m, (rnd.uniform(-0.04, 0.04), rnd.uniform(-0.025, 0.025), 0.15 + rnd.uniform(0, 0.02)),
               bag, (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3)), 1.6)
    S.extra["peanut_bag"] = _park(S, bag)
    S.extra["peanut"] = _park(S, peanut("held_peanut", m, s=1.7))
    # 껍질 부스러기 (아삭 순간)
    cr = _empty("peanut_crumbs")
    for k in range(10):
        A.sphere("crumb", rnd.uniform(0.002, 0.004), m, (rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03),
                                                         rnd.uniform(-0.02, 0.02)), cr)
    S.extra["peanut_crumbs"] = _park(S, cr)


# ======================================================================= 휴대폰 / 노트북
def build_phone(S):
    body = A.principled("phone_body", (0.02, 0.02, 0.025), rough=0.3, coat=0.6)
    m, tx = _img_mat("phone_screen", f"{TEX}/photo.png", 1.4)
    r = _empty("phone")
    SA.box("phone_case", (0.08, 0.009, 0.16), (0, 0, 0), body, bev=0.006, parent=r)
    _plane("phone_glass", 0.072, 0.15, m, r, (0, -0.0047, 0))
    S.extra["phone"] = _park(S, r)


def build_laptop(S):
    alu = P.mat_metal("laptop_alu", (0.55, 0.56, 0.58), rough=0.3)
    blk = A.principled("laptop_bezel", (0.01, 0.01, 0.012), rough=0.3)
    key = A.principled("laptop_keys", (0.03, 0.03, 0.035), rough=0.6)
    frames = [bpy.data.images.load(f"{TEX}/nv_{i:02d}.png", check_existing=True) for i in range(16)]
    m, tx = _img_mat("laptop_screen", f"{TEX}/nv_00.png", 1.6)
    r = _empty("laptop")
    SA.box("laptop_base", (0.32, 0.22, 0.014), (0, 0, 0.007), alu, bev=0.004, parent=r)
    SA.box("laptop_kb", (0.27, 0.1, 0.001), (0, 0.02, 0.0145), key, parent=r)
    SA.box("laptop_pad", (0.1, 0.06, 0.001), (0, -0.07, 0.0145), A.principled("pad", (0.45, 0.45, 0.47), 0.3), parent=r)
    lid = _empty("laptop_lid", (0, 0.108, 0.014), r)
    SA.box("laptop_lid_back", (0.32, 0.008, 0.21), (0, 0, 0.105), alu, bev=0.004, parent=lid)
    SA.box("laptop_lid_bezel", (0.31, 0.001, 0.2), (0, -0.0045, 0.105), blk, parent=lid)
    _plane("laptop_screen", 0.29, 0.181, m, lid, (0, -0.0052, 0.108))
    lid.rotation_euler = (R(-15), 0, 0)
    S.extra["laptop"] = dict(root=_park(S, r), lid=lid, img=tx, frames=frames)


def laptop_frame(S, i):
    lap = S.extra["laptop"]
    lap["img"].image = lap["frames"][max(0, min(15, int(i)))]


# ======================================================================= 래리 쓰레기봉투 + 초인종 카메라
def build_larry_goods(S):
    bagm = A.principled("trash_bag", (0.006, 0.006, 0.007), rough=0.25, coat=0.5)
    rnd = random.Random(6)
    elems = [("BALL", (rnd.uniform(-0.08, 0.08), rnd.uniform(-0.07, 0.07), rnd.uniform(0.0, 0.12)), 0.1, None, None, 2.0)
             for _ in range(9)]
    bag = A.meta("trash_bag", elems, res=0.015, loc=(0, 0, 0.1))
    bag.data.materials.append(bagm)
    root = _empty("trash_bag_root")
    bag.parent = root
    A.sphere("trash_bag_knot", 0.03, bagm, (0, 0, 0.32), root, scale=(1, 1, 1.4))
    for k in range(2):
        A.cone("trash_bag_ear", 0.018, 0.003, 0.07, bagm, (0.02 * (k * 2 - 1), 0, 0.37), root, rot=(0, R(30 * (k * 2 - 1)), 0))
    S.extra["trash_bag"] = _park(S, root)
    # 초인종 카메라 (먼지 낀 중고)
    plast = E.mat_plastic("doorbell_plastic", (0.08, 0.08, 0.085), 0.35, dust=0.8)
    face = A.principled("doorbell_face", (0.005, 0.005, 0.006), rough=0.1, coat=1.0)
    ring = SA.mat_emit("doorbell_ring", (0.2, 0.55, 1.0), 6.0)
    d = _empty("doorbell")
    SA.box("doorbell_body", (0.05, 0.024, 0.13), (0, 0, 0), plast, bev=0.01, parent=d)
    SA.box("doorbell_face", (0.042, 0.002, 0.075), (0, -0.0125, 0.02), face, bev=0.004, parent=d)
    A.sphere("doorbell_lens", 0.009, face, (0, -0.014, 0.038), d, scale=(1, 0.5, 1))
    A.torus("doorbell_btn_ring", 0.013, 0.0022, ring, (0, -0.0125, -0.042), d, rot=(R(90), 0, 0))
    SA.cyl("doorbell_btn", 0.011, 0.004, (0, -0.013, -0.042), plast, rot=(R(90), 0, 0), parent=d)
    S.extra["doorbell"] = _park(S, d)


# ======================================================================= 상자 3종 (오디션)
def _open_box(name, w, d, h, mat, top=False, bottom=False, flaps=True, parent=None, t=0.006, holes=None):
    """얇은 판 5~6장 골판지 상자. 원점 = 바닥 중심. holes=[(x,z,r)] 앞면 원형 구멍."""
    r = _empty(name, parent=parent)
    panels = [((w, t, h), (0, -d / 2, h / 2), "front"), ((w, t, h), (0, d / 2, h / 2), "back"),
              ((t, d, h), (-w / 2, 0, h / 2), "L"), ((t, d, h), (w / 2, 0, h / 2), "R")]
    if top:
        panels.append(((w, d, t), (0, 0, h), "top"))
    if bottom:
        panels.append(((w, d, t), (0, 0, 0), "bottom"))
    for sz, loc, nm in panels:
        ob = SA.box(f"{name}_{nm}", sz, loc, mat, bev=0.002, parent=r)
        if nm == "front" and holes:
            for k, (hx, hz, hr) in enumerate(holes):
                c = SA.cyl(f"{name}_holecut{k}", hr, 0.06, (hx, -d / 2, hz), None, seg=28, rot=(R(90), 0, 0), parent=r)
                c.hide_render = c.hide_viewport = True
                md = ob.modifiers.new(f"hole{k}", "BOOLEAN")
                md.operation, md.object = "DIFFERENCE", c
    if flaps and not top:
        for k, (sz, loc, rot) in enumerate((((w, t, d * 0.5), (0, -d / 2, h), (R(-35), 0, 0)),
                                             ((w, t, d * 0.5), (0, d / 2, h), (R(30), 0, 0)),
                                             ((t, d, w * 0.45), (-w / 2, 0, h), (0, R(25), 0)),
                                             ((t, d, w * 0.45), (w / 2, 0, h), (0, R(-40), 0)))):
            piv = _empty(f"{name}_flap{k}", loc, r, rot)
            SA.box(f"{name}_flapm{k}", sz, (0, 0, sz[2] / 2), mat, bev=0.002, parent=piv)
    return r


def build_boxes(S):
    pm = E._pkg_mats()
    kr, kr2 = pm["kraft"], pm["kraft2"]
    # 작은 상자: 위·아래 뚫림 (몸통에 끼워 입는다)
    sb = _open_box("box_small", 0.34, 0.32, 0.26, kr, flaps=True)
    SA.text("box_small_txt", "SMALL", 0.03, (0.0, -0.165, 0.13), pm["ink"], font=FONT_LAT, extrude=0.0, parent=sb)
    S.extra["box_small"] = _park(S, sb)
    # 냉장고 상자: 크고 높다(1.05m), 위 뚫림
    fb = _open_box("box_fridge", 0.62, 0.56, 1.05, kr, bottom=True)
    SA.text("box_fridge_txt", "FRIDGE", 0.11, (0.0, -0.285, 0.62), pm["ink"], font=FONT_LAT, extrude=0.0, parent=fb)
    SA.text("box_fridge_txt2", "THIS SIDE UP  ↑↑", 0.035, (0.0, -0.285, 0.45), pm["ink"], font=FONT_LAT,
            extrude=0.0, parent=fb)
    S.extra["box_fridge"] = _park(S, fb)
    # 깨지기 쉬움 상자: 아래 뚫림, 앞면 눈구멍 두 개 (아델 눈 높이 0.58)
    W_, D_, H_ = 0.38, 0.36, 0.68
    EZ, EX, ER = 0.575, 0.055, 0.032
    gb = _open_box("box_fragile", W_, D_, H_, kr2, top=True, flaps=False, holes=[(-EX, EZ, ER), (EX, EZ, ER)])
    st = SA.box("fragile_sticker", (0.2, 0.002, 0.1), (0.0, -D_ / 2 - 0.0015, 0.3), pm["red"], parent=gb)
    SA.text("fragile_t1", "FRAGILE", 0.04, (0, -0.0012, 0.012), pm["white_ink"], font=FONT_LAT, extrude=0.0, parent=st)
    SA.text("fragile_t2", "HANDLE WITH CARE", 0.014, (0, -0.0012, -0.028), pm["white_ink"], font=FONT_LAT, extrude=0.0, parent=st)
    st2 = SA.box("fragile_sticker2", (0.002, 0.16, 0.08), (W_ / 2 + 0.0015, 0, 0.45), pm["red"], parent=gb)
    SA.text("fragile_t3", "FRAGILE", 0.032, (0.0012, 0, 0.0), pm["white_ink"], rot=(R(90), 0, R(90)), font=FONT_LAT,
            extrude=0.0, parent=st2)
    SA.box("fragile_tape", (0.05, D_ + 0.004, 0.002), (0, 0, H_ + 0.004), pm["tape"], parent=gb)
    lab = SA.box("fragile_label", (0.12, 0.1, 0.002), (-0.09, 0.05, H_ + 0.004), pm["label"], parent=gb)
    # 가짜 눈(구멍 뒤): 흰 눈테 + 검은 눈동자 + 눈꺼풀(상자 안쪽 어둠색) + 눈물
    white = A.principled("box_eye_white", (0.85, 0.85, 0.83), rough=0.35, sss=0.1)
    blk = A.principled("box_eye_black", (0.005, 0.005, 0.006), rough=0.05, coat=1.0)
    dark = A.principled("box_inside_dark", (0.004, 0.003, 0.002), rough=1.0)
    tear = A.principled("box_eye_tear", (0.6, 0.75, 0.9), rough=0.02, coat=1.0)
    SA.box("fragile_inside", (W_ - 0.02, 0.002, 0.2), (0, -D_ / 2 + 0.05, EZ), dark, parent=gb)
    eyes = []
    for k, sx in enumerate((-1, 1)):
        e = _empty(f"box_eye{k}", (sx * EX, -D_ / 2 + 0.03, EZ), gb)
        A.sphere(f"box_eye_ring{k}", ER * 1.05, white, (0, 0, 0), e, scale=(1, 0.3, 1))
        pup = A.sphere(f"box_eye_pupil{k}", ER * 0.42, blk, (sx * -0.004, -0.009, 0.0), e, scale=(1, 0.3, 1))
        lid = _empty(f"box_eye_lidp{k}", (0, -0.012, ER * 1.1), e)
        A.sphere(f"box_eye_lid{k}", ER * 1.2, dark, (0, 0, -ER * 1.2), lid, scale=(1.1, 0.12, 1.0))
        tr = A.sphere(f"box_eye_tear{k}", 0.006, tear, (sx * 0.006, -0.016, -ER * 0.7), e, scale=(1, 0.6, 1.3))
        eyes.append(dict(root=e, pupil=pup, lid=lid, tear=tr, px=sx * -0.004))
    S.extra["box_fragile"] = _park(S, gb)
    S.extra["box_fragile_eyes"] = eyes
    S.extra["box_fragile_dims"] = (W_, D_, H_)


def fragile_eyes(S, on=1.0, blink=0.0, tear=0.0, look=(0.0, 0.0), wide=1.0):
    """상자 구멍 속 눈. on 0=안 보임(깜깜), blink 0..1, tear 0..1(고였다가 흘러내림), look=(x,z) 눈동자 이동(m)."""
    for e in S.extra["box_fragile_eyes"]:
        s = max(0.001, on) * wide
        e["root"].scale = (s, 1, s)
        e["lid"].scale = (1, 1, max(0.001, blink))
        e["pupil"].location.x = e["px"] + look[0]
        e["pupil"].location.z = look[1]
        ts = max(0.001, min(1.0, tear * 2))
        e["tear"].scale = (ts, 0.6 * ts, 1.3 * ts)
        e["tear"].location.z = -0.032 * 0.7 - 0.03 * max(0.0, tear - 0.5) * 2


# ======================================================================= 허니 흙 / 아델 소품
def build_honey_dirt(S):
    dirt = SA.mat_dirt("ep2_dirt")
    rnd = random.Random(9)
    root = _empty("honey_dirt")
    for k in range(16):
        A.sphere("honey_dirt_lump", rnd.uniform(0.012, 0.026), dirt,
                 (rnd.uniform(-0.08, 0.08), rnd.uniform(-0.55, 0.05), rnd.uniform(0.0, 0.03)), root,
                 scale=(1, 1.3, 0.45))
    S.extra["honey_dirt"] = _park(S, root)


def honey_dirt(S, on=True):
    """허니 등·머리에 흙덩이 (honey.hips 자식)."""
    d = S.extra["honey_dirt"]
    if on:
        S.show(d, (0, 0.05, 0.135), (R(6), 0, 0), parent=S.honey.hips)
    return d


# ======================================================================= 핫소스
def hot_sauce(name, full=True, parent=None):
    glass = P.mat_glass("sauce_glass", (0.95, 0.9, 0.88))
    sauce = A.principled("ghost_sauce", (0.35, 0.02, 0.01), rough=0.15, sss=0.3)
    cap = A.principled("sauce_cap", (0.08, 0.01, 0.01), rough=0.3, coat=0.4)
    lab = A.principled("sauce_label", (0.05, 0.04, 0.035), rough=0.6)
    ink = A.principled("sauce_ink", (0.95, 0.35, 0.02), rough=0.5)
    r = _empty(name, parent=parent)
    SA.cyl(name + "_body", 0.024, 0.1, (0, 0, 0.05), glass, seg=24, parent=r, bev=0.004)
    SA.cyl(name + "_shoulder", 0.024, 0.03, (0, 0, 0.115), glass, seg=24, r2=0.009, parent=r)
    SA.cyl(name + "_neck", 0.009, 0.04, (0, 0, 0.15), glass, seg=16, parent=r)
    SA.cyl(name + "_cap", 0.011, 0.022, (0, 0, 0.18), cap, seg=16, parent=r, bev=0.002)
    if full:
        SA.cyl(name + "_sauce", 0.0215, 0.09, (0, 0, 0.05), sauce, seg=24, parent=r)
    else:
        SA.cyl(name + "_dreg", 0.0215, 0.006, (0, 0, 0.006), sauce, seg=24, parent=r)
    SA.cyl(name + "_label", 0.0245, 0.06, (0, 0, 0.05), lab, seg=24, parent=r)
    SA.text(name + "_t1", "GHOST", 0.011, (0, -0.0252, 0.058), ink, font=FONT_LAT, extrude=0.0, parent=r)
    SA.text(name + "_t2", "PEPPER", 0.0095, (0, -0.0252, 0.045), ink, font=FONT_LAT, extrude=0.0, parent=r)
    SA.text(name + "_t3", "☠ XXX HOT", 0.006, (0, -0.0252, 0.033), ink, font=FONT_LAT, extrude=0.0, parent=r)
    return r


# ======================================================================= 계단 세트 (x+40)
def build_stoop(S):
    before = set(bpy.data.objects)
    E._PKG.clear()
    sd = E.build_ep2_set("night", hallway=True)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.parent is None:
            o.location = Vector(o.location) + STOOP
    off = lambda p: tuple(Vector(p) + STOOP)
    for k, v in list(sd["anchors"].items()):
        sd["anchors"][k] = [off(p) for p in v] if isinstance(v, list) else off(v)
    for k, (loc, tgt, lens) in list(sd["cams"].items()):
        sd["cams"][k] = (off(loc), off(tgt), lens)
    # 아파트 월드 되살리기 (light_ep2 가 월드를 덮어씀)
    SA._world(S.light_mode)
    # 택배: 기본은 치워 둠 (도둑맞음). 계단 문 / 보안카메라도 리셋 대상
    for p in sd["rig"]["packages"]:
        p["home"] = tuple(p.location)
        _park(S, p)
    _mov(S, sd["rig"]["door_pivot"])
    # 맨 아래 계단: 멀쩡한 것 + 부서진 버전
    step = find("stoop_step1") + find("stoop_nose1")
    for o in step:
        _mov(S, o)
    stone = sd["mats"]["step"]
    dirt = SA.mat_dirt("ep2_dirt")
    blk = A.principled("hole_black", (0.003, 0.002, 0.002), rough=1.0)
    yb = E.Y_BOTTOM
    cx, cy = STOOP.x + 0.0, yb + 0.16
    broken = _empty("step_broken", (cx, cy, 0.0))
    rnd = random.Random(11)
    chunks = []
    for k, (dx, w) in enumerate(((-0.78, 0.36), (-0.5, 0.2), (0.52, 0.22), (0.8, 0.32))):
        c = SA.box(f"step_chunk{k}", (w, 0.3, 0.18), (dx, 0, 0.09), stone, bev=0.01, parent=broken,
                   rot=(R(rnd.uniform(-8, 8)), R(rnd.uniform(-14, 14)) * (1 if dx < 0 else -1), R(rnd.uniform(-6, 6))))
        chunks.append(c)
    for k in range(9):   # 구멍 속으로 떨어진 파편
        c = SA.box(f"step_rubble{k}", (rnd.uniform(0.06, 0.14), rnd.uniform(0.05, 0.12), rnd.uniform(0.04, 0.08)),
                   (rnd.uniform(-0.45, 0.45), rnd.uniform(-0.14, 0.14), rnd.uniform(-0.02, 0.03)), stone, bev=0.008,
                   parent=broken, rot=(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 3)))
    # 구멍(검은 구덩이 + 흙 테두리)
    hole = _empty("stoop_hole", (cx, cy, 0.0))
    SA.cyl("stoop_hole_pit", 0.34, 0.6, (0, 0, -0.29), blk, seg=24, parent=hole, r2=0.3)
    A.sphere("stoop_hole_mouth", 0.36, blk, (0, 0, 0.012), hole, scale=(1.05, 0.6, 0.02))
    for k in range(18):
        a = 2 * math.pi * k / 18
        A.sphere("stoop_hole_rim", rnd.uniform(0.04, 0.07), dirt, (0.4 * math.cos(a), 0.22 * math.sin(a), 0.02), hole,
                 scale=(1, 1, 0.5))
    S.extra["step_broken"] = _park(S, broken)
    S.extra["stoop_hole"] = _park(S, hole)
    S.extra["stoop_hole_xy"] = (cx, cy)
    S.extra["stoop_step_intact"] = step
    # 흙먼지 (볼륨 구 몇 개)
    dm = bpy.data.materials.new("dust_vol")
    dm.use_nodes = True
    nt = dm.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (0.45, 0.36, 0.27, 1)
    v.inputs["Density"].default_value = 6.0
    nt.links.new(v.outputs[0], o.inputs["Volume"])
    dust = []
    for k in range(6):
        d = A.sphere(f"dust_puff{k}", 0.18, dm, (0, 0, 0), seg=16)
        dust.append(_park(S, d))
    S.extra["dust"] = dust
    S.extra["stoop"] = sd
    return sd


def step_break(S, amt):
    """맨 아래 계단 0=멀쩡 / 1=무너져 구멍. (계단 세트 좌표)"""
    if amt < 0.5:
        return
    for o in S.extra["stoop_step_intact"]:
        o.location.z -= 5.0
    cx, cy = S.extra["stoop_hole_xy"]
    S.show(S.extra["step_broken"], (cx, cy, 0.0))
    S.show(S.extra["stoop_hole"], (cx, cy, 0.0))


def dust(S, center, x, spread=0.5):
    """흙먼지 퍼프: x 0..1 (피어오르며 커지고 옅어짐)."""
    if x <= 0 or x >= 1:
        return
    rnd = random.Random(5)
    for k, d in enumerate(S.extra["dust"]):
        a = 2 * math.pi * k / len(S.extra["dust"]) + rnd.uniform(-0.3, 0.3)
        r = spread * (0.2 + 0.8 * x) * rnd.uniform(0.5, 1.0)
        S.show(d, (center[0] + r * math.cos(a), center[1] + r * 0.5 * math.sin(a), center[2] + 0.1 + 0.5 * x * rnd.uniform(0.6, 1.2)))
        s = 0.4 + 1.6 * x
        d.scale = (s, s, s * 0.8)
        d.active_material.node_tree.nodes["Principled Volume"].inputs["Density"].default_value = 6.0 * (1 - x) ** 1.5


# ======================================================================= 굴 세트 (x+80)
def build_burrow(S):
    dirt = SA.mat_dirt("ep2_dirt_burrow")
    c = BURROW
    # 돔: 안쪽 면, 꼭대기 구멍
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.93 or v.co.z < -0.25], context="VERTS")
    rnd = random.Random(3)
    from mathutils import noise
    for v in bm.verts:
        n = noise.noise(v.co * 2.2 + Vector((3, 1, 2)))
        v.co = Vector((v.co.x * 1.25, v.co.y * 1.05, v.co.z * 0.75)) * (1 + 0.08 * n)
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    dome = SA._bm_to_obj("burrow_dome", bm, [dirt], tuple(c), smooth=True)
    sol = dome.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = 0.06
    SA.cyl("burrow_floor", 1.4, 0.04, tuple(c + Vector((0, 0, -0.02))), dirt, seg=40)
    # 뿌리
    root_m = A.principled("roots", (0.12, 0.08, 0.05), rough=0.8)
    for k in range(7):
        a = rnd.uniform(0, 2 * math.pi)
        p0 = c + Vector((0.7 * math.cos(a), 0.6 * math.sin(a), 0.62))
        SA.tube("burrow_root", [tuple(p0), tuple(p0 + Vector((rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), -0.25))),
                                tuple(p0 + Vector((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), -0.4)))], 0.008, root_m)
    # 택배 상자 벽 (아늑한 굴): 링 2겹
    pm = E._pkg_mats()
    piles = []
    k = 0
    for ring_r, n, hz in ((0.82, 11, 0), (0.62, 8, 0)):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (ring_r < 0.7)) / n
            if ring_r < 0.7 and -1.9 < a - math.pi * 1.5 < 1.9 and False:
                continue
            w, d, h = rnd.uniform(0.22, 0.34), rnd.uniform(0.18, 0.26), rnd.uniform(0.14, 0.24)
            z = 0.0
            col = []
            for lvl in range(2 if ring_r > 0.7 else 1):
                kind = "kraft" if rnd.random() < 0.7 else ("mailer" if rnd.random() < 0.5 else "fragile")
                p = E.make_package(f"bur{k}", (w, d, h), tuple(c + Vector((ring_r * math.cos(a), ring_r * math.sin(a), z))),
                                   kind, a + R(90) + rnd.uniform(-0.2, 0.2), label=lvl == 0, mats=pm, seed=k)
                k += 1
                z += h
                w, d, h = w * 0.85, d * 0.85, rnd.uniform(0.12, 0.2)
                col.append(p)
            piles.extend(col)
    for p in piles:
        _mov(S, p)
    # 납작하게 찢긴 상자 (먹은 뒤)
    flat = []
    for i in range(7):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0.15, 0.6)
        f = SA.box(f"flat_box{i}", (rnd.uniform(0.3, 0.5), rnd.uniform(0.25, 0.4), 0.006),
                   tuple(c + Vector((rr * math.cos(a), rr * math.sin(a), 0.004 + 0.007 * i))), pm["kraft"],
                   rot=(rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), rnd.uniform(0, 3)))
        flat.append(_park(S, f))
    # 거북 베개: 남극산 프리미엄 조약돌 상자 + 래리 핫소스
    pb = E.make_package("bur_pebbles", (0.34, 0.26, 0.24), tuple(c + Vector((0.2, 0.18, 0.0))), "pebbles", R(-25), mats=pm, seed=21)
    _mov(S, pb)
    sauces = []
    for i, (dx, dy) in enumerate(((-0.3, 0.35), (-0.38, 0.28), (-0.25, 0.42))):
        s = hot_sauce(f"sauce{i}", full=True)
        s.location = tuple(c + Vector((dx, dy, 0.0)))
        sauces.append(_mov(S, s))
    empty_sauce = _park(S, hot_sauce("sauce_empty", full=False))
    # 조명: 구멍으로 떨어지는 달빛 + 따뜻한 반사광
    L = {}
    for nm, typ, loc, tgt, en, col, size in (
            ("bur_moon", "SPOT", (0.0, -0.1, 2.4), (0, 0, 0), 900, (0.55, 0.68, 1.0), 0.2),
            ("bur_fill", "AREA", (0.6, -0.9, 0.7), (0, 0.1, 0.1), 40, (1.0, 0.72, 0.45), 0.8),
            ("bur_rim", "POINT", (-0.5, 0.5, 0.5), None, 15, (1.0, 0.6, 0.35), 0.1)):
        ld = bpy.data.lights.new(nm, typ)
        ld.energy, ld.color = en, col
        if typ == "SPOT":
            ld.spot_size, ld.spot_blend, ld.shadow_soft_size = R(50), 0.5, size
        elif typ == "AREA":
            ld.size = size
        else:
            ld.shadow_soft_size = size
        ob = A.link(bpy.data.objects.new(nm, ld))
        ob.location = tuple(c + Vector(loc))
        if tgt is not None:
            ob.rotation_euler = (c + Vector(tgt) - ob.location).to_track_quat("-Z", "Y").to_euler()
        L[nm] = ob
    S.extra["burrow"] = dict(center=tuple(c), pebble_box=pb, lights=L, dome=dome,
                             cams={"high": (tuple(c + Vector((0.05, -0.25, 0.95))), tuple(c + Vector((0, 0.05, 0))), 18),
                                   "turtle_cu": (tuple(c + Vector((-0.05, -0.38, 0.1))), tuple(c + Vector((0, 0, 0.06))), 50),
                                   "low_wide": (tuple(c + Vector((0.0, -0.75, 0.32))), tuple(c + Vector((0, 0.1, 0.12))), 22)})
    S.extra["burrow_piles"] = piles
    S.extra["flat_boxes"] = flat
    S.extra["sauces"] = sauces
    S.extra["sauce_empty"] = empty_sauce


def burrow_pile(S, amt):
    """굴 속 택배 더미: 1=가득, 0.5=절반, 0=전부 사라지고 납작한 상자만."""
    piles = S.extra["burrow_piles"]
    keep = int(round(len(piles) * amt))
    rnd = random.Random(1)
    order = list(range(len(piles)))
    rnd.shuffle(order)
    gone = set(order[keep:])
    for i, p in enumerate(piles):
        if i in gone:
            p.location.z -= 5
    if amt < 0.5:
        for s in S.extra["sauces"]:
            s.location.z -= 5
    if amt < 0.99:
        c = Vector(S.extra["burrow"]["center"])
        n = int(len(S.extra["flat_boxes"]) * (1 - amt))
        for i, f in enumerate(S.extra["flat_boxes"][:n]):
            rr = 0.15 + 0.07 * i
            a = 1.7 * i
            S.show(f, tuple(c + Vector((rr * math.cos(a), rr * math.sin(a), 0.004 + 0.007 * i))), (0, 0, a))


# ======================================================================= 거북
def build_turtle(S):
    t = E.build_turtle(tuple(S.OFF), 0.0)
    _mov(S, t.root)
    t.root.location = S.OFF
    S.extra["_movable"][-1] = (t.root, None, Vector(S.OFF), t.root.rotation_euler.copy(), t.root.scale.copy())
    S.extra["turtle"] = t
    return t


def turtle_at(S, loc, turn=0.0, neck=1.0, close=0.0, blink=0.0, head=(0, 0, 0), mouth=0.0):
    """거북 배치. close=1 이면 '돌' (머리·다리 넣고 닫음)."""
    t = S.extra["turtle"]
    t.root.location = loc
    t.root.rotation_euler = (0, 0, turn)
    E.turtle_neck(t, neck)
    t.state["neck_open"] = neck
    if close > 0:
        E.turtle_close(t, close)
    E.turtle_blink(t, blink)
    E.turtle_mouth(t, mouth)
    t.head.rotation_euler = head
    return t


# ======================================================================= setup 진입점
def build_all(S):
    install(S)
    M = S.sd["mats"]
    build_cabinet(S, M)
    S.extra["_home_pots"] = None
    build_pots(S)
    S.extra["_home_pots"] = [tuple(p.location) for p in S.extra["pots"]]
    build_peanuts(S)
    build_phone(S)
    build_laptop(S)
    build_larry_goods(S)
    build_boxes(S)
    build_honey_dirt(S)
    build_stoop(S)
    build_burrow(S)
    build_turtle(S)
    # 두 번째로 예쁜 돌 / 선물용 돌 (props.pebble)
    S.extra["pebble2"] = _park(S, P.pebble(seed=22, size=0.05, shiny=True, name="pebble_second"))
    S.extra["pebble_gift"] = _park(S, P.pebble(seed=31, size=0.038, name="pebble_gift"))
    kit_reset(S)
