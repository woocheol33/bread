"""5화 — The One With the Pebble : 에피소드 전용 세트/캐릭터/소품 (ep5_cuts.setup 이 호출).

build_all(S) 가 S.extra 에 모두 넣는다 (내용 설명은 ep5_cuts.py 맨 위 docstring).
런타임 도우미 (pose 안에서 매 프레임 호출):
    apt_base(S, hole=..., nest=..., sign=...)       아파트 상태(창문/쿠션/마루 구멍/둥지/팻말) 리셋
    laptop(S, on=True, fog=0, mark=0, loc=None, turn=0) 노트북 표시 + 김 서림/배 자국
    webcam_overlay(S, cam, on=True)                  라이브캠 화면 UI 를 카메라 앞에 붙임 (cam 반환)
    dorothy(S) / dorothy_face(S, t, cut, expr)       도로시 리그 / 표정·깜빡임·립싱크
    dust(S, key, center, t, t0, dur, spread)         흙먼지 덩어리 퍼짐
    dryer(S, door=0..1, spin=rad)                    빨래방 건조기 문/드럼
    laundry_hole(S, amt) / zoo_hole(S, amt)           바닥 솟음→갈라짐(0..1 불룩, 1..2 깨짐/구멍)
"""
import math
import os
import random

import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

import animals as A
import props as P
import set_apartment as SA

R = math.radians
BUILD = "/home/user/dejalal/build"
ASSET_DIR = f"{BUILD}/ep5/assets"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT_HAND = P.FONT_HAND
FONT_KO = "/usr/share/fonts/truetype/nanum/NanumSquareB.ttf"

ZOO = (80.0, 0.0)        # 동물원 펭귄사 (노트북 라이브캠 인서트용)
LAUN = (40.0, 0.0)       # 빨래방
NEST = (-0.42, 0.26)     # 콜드오픈 조약돌 둥지 (바닥, 노트북 오른쪽 앞)
NEST_HOLE = (-0.53, 0.29)  # 둥지 왼쪽 가장자리 밑 구멍 (허니 정수리 솟는 자리)
LAPTOP = (-0.80, 0.53)   # 노트북 (커피 테이블 앞 가장자리, 화면이 -Y(카메라 쪽)를 봄)
DIG = (0.45, 0.35)       # 컷 12 허니가 파고 들어가는 마루 구멍 (set anchor floor_hole_spot)


# ================================================================ 재질 도우미
def pm(name, color, rough=0.5, metal=0.0, coat=0.0, sss=0.0, spec=0.5, alpha=1.0, trans=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Specular IOR Level"].default_value = spec
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.4, 0.2, 0.1)
        b.inputs["Subsurface Scale"].default_value = 0.01
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    if trans:
        b.inputs["Transmission Weight"].default_value = trans
    return m


def N(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k == "inputs":
            for ik, iv in v.items():
                n.inputs[ik].default_value = iv
        else:
            setattr(n, k, v)
    return n


def emit_mat(name, color, strength, alpha_value=None):
    """방출 + (선택) 투명 섞기. alpha_value 가 주어지면 'amt' Value 노드로 불투명도 조절."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = N(nt, "ShaderNodeOutputMaterial")
    e = N(nt, "ShaderNodeEmission", inputs={"Color": (*color, 1), "Strength": strength})
    if alpha_value is None:
        nt.links.new(e.outputs[0], out.inputs[0])
        return m
    tr = N(nt, "ShaderNodeBsdfTransparent")
    mix = N(nt, "ShaderNodeMixShader")
    v = N(nt, "ShaderNodeValue", name="amt")
    v.outputs[0].default_value = alpha_value
    nt.links.new(v.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(e.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def cam_only(ob):
    """카메라에만 보이게 (그림자/반사 없음) — 화면 오버레이용."""
    for a in ("visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission", "visible_volume_scatter"):
        try:
            setattr(ob, a, False)
        except Exception:
            pass
    return ob


def no_shadow(ob):
    try:
        ob.visible_shadow = False
    except Exception:
        pass
    return ob


def box(name, size, loc, mat, bev=0.0, parent=None, rot=(0, 0, 0)):
    return SA.box(name, size, loc, mat, bev, 2, parent, rot)


def cyl(name, r, h, loc, mat, seg=24, rot=(0, 0, 0), parent=None, r2=None, bev=0.0):
    return SA.cyl(name, r, h, loc, mat, seg, rot, parent, r2, bev)


def text(name, body, size, mat, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, font=FONT_SANS, align="CENTER", extrude=0.0):
    return P._text(name, body, size, mat, font=font, parent=parent, loc=loc, rot=rot, align=align, extrude=extrude)


def plane(name, w, h, mat, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, cuts=0):
    """XZ 평면(앞면 -Y), 가운데 원점, UV 0..1."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=cuts + 1, y_segments=cuts + 1, size=0.5)
    xs = [v.co.x for v in bm.verts]
    lo, hi = min(xs), max(xs)
    sc = hi - lo
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = ((l.vert.co.x - lo) / sc, (l.vert.co.y - lo) / sc)
    for v in bm.verts:
        x, y = (v.co.x - lo) / sc - 0.5, (v.co.y - lo) / sc - 0.5
        v.co = Vector((x * w, 0, y * h))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = A.link(bpy.data.objects.new(name, me))
    ob.data.materials.append(mat)
    ob.location, ob.rotation_euler = loc, rot
    if parent:
        ob.parent = parent
    # 앞면이 -Y 를 보도록 법선 정리
    if me.polygons and me.polygons[0].normal.y > 0:
        me.flip_normals()
    return ob


def image_mat(name, path, fallback=(0.2, 0.3, 0.35), emit=0.0, rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    if path and os.path.exists(path):
        tex = N(nt, "ShaderNodeTexImage")
        tex.image = bpy.data.images.load(path, check_existing=True)
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
        if emit:
            nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = emit
    else:
        b.inputs["Base Color"].default_value = (*fallback, 1)
        if emit:
            b.inputs["Emission Color"].default_value = (*fallback, 1)
            b.inputs["Emission Strength"].default_value = emit
    return m


def register(S, key, ob):
    """S._props 에 넣어 매 프레임 자동으로 무대 밖으로 치워지게 한다 (S.show 로 보이기)."""
    S._props[key] = ob
    ob.location = S.OFF
    return ob


def blob(name, elems, mat, parent=None, res=0.008):
    """메타볼 → 메시."""
    ob = A.meta(name, elems, res=res, parent=None)
    if ob.type != "MESH":
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        nm = A.link(bpy.data.objects.new(name, me))
        bpy.data.objects.remove(ob)
        ob = nm
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    if parent:
        ob.parent = parent
    return ob


# ================================================================ 소품
def build_laptop(S):
    """래리표 중고 노트북 (스탠드 모드: 화면이 앞(-Y), 키보드는 뒤로 접혀 테이블에 엎드림).
    루트 원점 = 화면 아래 가장자리 중앙 바닥. 화면 앞면 = 로컬 -Y."""
    alu = pm("ep5_laptop_alu", (0.18, 0.185, 0.2), rough=0.38, metal=0.8)
    bez = pm("ep5_laptop_bezel", (0.012, 0.012, 0.014), rough=0.3, coat=0.3)
    root = A.empty("ep5_laptop", (0, 0, 0))
    W, Hs, T = 0.33, 0.215, 0.009
    tilt = R(14)
    lid = A.empty("ep5_laptop_lid", (0, 0.0, 0.004), root, rot=(-tilt, 0, 0))
    box("ep5_lid_shell", (W, T, Hs), (0, T / 2 + 0.001, Hs / 2), alu, 0.003, lid)
    box("ep5_lid_bezel", (W - 0.004, 0.002, Hs - 0.004), (0, -0.0005, Hs / 2), bez, 0.001, lid)
    # 화면: 이미지(동물원 라이브캠 스틸) 방출
    scr_m = image_mat("ep5_screen", f"{ASSET_DIR}/zoo_screen.png", fallback=(0.35, 0.45, 0.5), emit=1.6, rough=0.15)
    scr = plane("ep5_screen", W - 0.026, Hs - 0.03, scr_m, (0, -0.0018, Hs / 2 + 0.004), parent=lid)
    # LIVE 표시 (화면 위 UI)
    red = emit_mat("ep5_live_red", (1.0, 0.05, 0.03), 4.0)
    wht = emit_mat("ep5_live_white", (0.95, 0.95, 0.95), 2.5)
    cyl("ep5_scr_dot", 0.0045, 0.0004, (-W / 2 + 0.03, -0.0024, Hs - 0.03), red, 16, rot=(R(90), 0, 0), parent=lid)
    text("ep5_scr_live", "LIVE", 0.011, wht, (-W / 2 + 0.038, -0.0024, Hs - 0.03), (R(90), 0, 0), lid, align="LEFT")
    text("ep5_scr_title", "CENTRAL PARK ZOO  PENGUIN CAM", 0.0085, wht, (0, -0.0024, 0.024), (R(90), 0, 0), lid)
    # 김 서림 (화면 전체, 노이즈 얼룩) + 배 깃털 자국 (타원 문지른 자국)
    fog = bpy.data.materials.new("ep5_fog")
    fog.use_nodes = True
    nt = fog.node_tree
    nt.nodes.clear()
    out = N(nt, "ShaderNodeOutputMaterial")
    em = N(nt, "ShaderNodeEmission", inputs={"Color": (0.85, 0.88, 0.9, 1), "Strength": 2.2})
    tr = N(nt, "ShaderNodeBsdfTransparent")
    mix = N(nt, "ShaderNodeMixShader")
    tc = N(nt, "ShaderNodeTexCoord")
    noi = N(nt, "ShaderNodeTexNoise", inputs={"Scale": 6.0, "Detail": 6.0})
    nt.links.new(tc.outputs["UV"], noi.inputs["Vector"])
    # 가운데(부리 자리)에서 퍼지는 원형 그라디언트 × 노이즈
    sep = N(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    dx = N(nt, "ShaderNodeMath", operation="SUBTRACT")
    nt.links.new(sep.outputs[0], dx.inputs[0]); dx.inputs[1].default_value = 0.83
    dy = N(nt, "ShaderNodeMath", operation="SUBTRACT")
    nt.links.new(sep.outputs[1], dy.inputs[0]); dy.inputs[1].default_value = 0.62
    dx2 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); nt.links.new(dx.outputs[0], dx2.inputs[0]); nt.links.new(dx.outputs[0], dx2.inputs[1])
    dy2 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); nt.links.new(dy.outputs[0], dy2.inputs[0]); nt.links.new(dy.outputs[0], dy2.inputs[1])
    d2 = N(nt, "ShaderNodeMath", operation="ADD"); nt.links.new(dx2.outputs[0], d2.inputs[0]); nt.links.new(dy2.outputs[0], d2.inputs[1])
    d = N(nt, "ShaderNodeMath", operation="SQRT"); nt.links.new(d2.outputs[0], d.inputs[0])
    amt = N(nt, "ShaderNodeValue", name="amt")
    amt.outputs[0].default_value = 0.0
    # 반경 = amt*0.75 ; 마스크 = 1 - smooth(d / r)
    rr = N(nt, "ShaderNodeMath", operation="MULTIPLY"); nt.links.new(amt.outputs[0], rr.inputs[0]); rr.inputs[1].default_value = 0.8
    q = N(nt, "ShaderNodeMath", operation="DIVIDE"); nt.links.new(d.outputs[0], q.inputs[0]); nt.links.new(rr.outputs[0], q.inputs[1])
    mr = N(nt, "ShaderNodeMapRange", inputs={"From Min": 0.55, "From Max": 1.05, "To Min": 0.85, "To Max": 0.0})
    nt.links.new(q.outputs[0], mr.inputs["Value"])
    nm = N(nt, "ShaderNodeMapRange", inputs={"From Min": 0.3, "From Max": 0.75, "To Min": 0.55, "To Max": 1.0})
    nt.links.new(noi.outputs["Fac"], nm.inputs["Value"])
    f = N(nt, "ShaderNodeMath", operation="MULTIPLY"); nt.links.new(mr.outputs[0], f.inputs[0]); nt.links.new(nm.outputs[0], f.inputs[1])
    nt.links.new(f.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    fog_ob = plane("ep5_fog", W - 0.026, Hs - 0.03, fog, (0, -0.0032, Hs / 2 + 0.004), parent=lid)
    # 배 자국: 세로 타원 + 가로 문지름 줄무늬
    mk = bpy.data.materials.new("ep5_bellymark")
    mk.use_nodes = True
    nt = mk.node_tree
    nt.nodes.clear()
    out = N(nt, "ShaderNodeOutputMaterial")
    em = N(nt, "ShaderNodeEmission", inputs={"Color": (0.85, 0.85, 0.83, 1), "Strength": 2.0})
    tr = N(nt, "ShaderNodeBsdfTransparent")
    mix = N(nt, "ShaderNodeMixShader")
    tc = N(nt, "ShaderNodeTexCoord")
    grad = N(nt, "ShaderNodeTexGradient", gradient_type="QUADRATIC_SPHERE")
    mp = N(nt, "ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-0.5, -0.5, 0)
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    mp2 = N(nt, "ShaderNodeVectorMath", operation="MULTIPLY", inputs={1: (2.0, 2.0, 1.0)})
    nt.links.new(mp.outputs[0], mp2.inputs[0])
    nt.links.new(mp2.outputs[0], grad.inputs["Vector"])
    wav = N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Y", inputs={"Scale": 7.0, "Distortion": 3.0, "Detail": 2.0})
    nt.links.new(tc.outputs["UV"], wav.inputs["Vector"])
    wm = N(nt, "ShaderNodeMapRange", inputs={"From Min": 0.0, "From Max": 1.0, "To Min": 0.45, "To Max": 1.0})
    nt.links.new(wav.outputs["Fac"], wm.inputs["Value"])
    gm = N(nt, "ShaderNodeMapRange", inputs={"From Min": 0.0, "From Max": 0.35, "To Min": 0.0, "To Max": 1.0})
    nt.links.new(grad.outputs["Fac"], gm.inputs["Value"])
    amt2 = N(nt, "ShaderNodeValue", name="amt")
    amt2.outputs[0].default_value = 0.0
    f1 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); nt.links.new(gm.outputs[0], f1.inputs[0]); nt.links.new(wm.outputs[0], f1.inputs[1])
    f2 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); nt.links.new(f1.outputs[0], f2.inputs[0]); nt.links.new(amt2.outputs[0], f2.inputs[1])
    nt.links.new(f2.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    mark = plane("ep5_bellymark", 0.11, 0.15, mk, (0.09, -0.0036, Hs / 2 - 0.005), parent=lid)
    for ob in (scr, fog_ob, mark):
        no_shadow(ob)
    # 접힌 키보드 몸체 (뒤로 엎어짐)
    kb = A.empty("ep5_laptop_kb", (0, 0.0, 0.0), root)
    box("ep5_kb", (W, 0.225, 0.012), (0, 0.118, 0.006), alu, 0.003, kb)
    # 래리표 스티커 (뚜껑 뒷면)
    stk = pm("ep5_sticker", (0.85, 0.55, 0.08), rough=0.5)
    cyl("ep5_sticker", 0.03, 0.0006, (0.06, T + 0.0016, Hs * 0.62), stk, 24, rot=(R(90), 0, 0), parent=lid)
    text("ep5_sticker_t", "LARRY'S\nDEALS", 0.012, pm("ep5_stk_ink", (0.05, 0.05, 0.08), 0.5),
         (0.06, T + 0.0022, Hs * 0.62), (R(90), 0, R(180)), lid, font=FONT_HAND)
    text("ep5_sticker2", "AS IS", 0.016, pm("ep5_stk2", (0.75, 0.05, 0.05), 0.5),
         (-0.08, T + 0.0018, Hs * 0.35), (R(90), 0, R(172)), lid, font=FONT_SANS)
    # 화면 빛 (얼굴 조명)
    ld = bpy.data.lights.new("ep5_screen_glow", "AREA")
    ld.energy = 5.0
    ld.color = (0.62, 0.78, 1.0)
    ld.size, ld.shape = W, "RECTANGLE"
    ld.size_y = Hs
    lo = A.link(bpy.data.objects.new("ep5_screen_glow", ld))
    lo.parent = lid
    lo.location = (0, -0.03, Hs / 2)
    lo.rotation_euler = (R(-90), 0, 0)   # -Z(빛 방향) → -Y
    S.extra["laptop"] = register(S, "ep5_laptop", root)
    S.extra["laptop_lid"] = lid
    S.extra["laptop_fog"] = fog.node_tree.nodes["amt"]
    S.extra["laptop_mark"] = mk.node_tree.nodes["amt"]
    S.extra["laptop_glow"] = ld
    return root


def build_trash_bag(S):
    m = bpy.data.materials.new("ep5_trashbag")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.008, 0.008, 0.01, 1)
    b.inputs["Roughness"].default_value = 0.22
    b.inputs["Coat Weight"].default_value = 0.4
    noi = N(nt, "ShaderNodeTexNoise", inputs={"Scale": 14.0, "Detail": 8.0, "Distortion": 1.5})
    bump = N(nt, "ShaderNodeBump", inputs={"Strength": 0.5, "Distance": 0.004})
    nt.links.new(noi.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    root = A.empty("ep5_trashbag", (0, 0, 0))
    bag = blob("ep5_bag", [
        ("ELLIPSOID", (0, 0, 0.13), 1.0, (0.15, 0.13, 0.12), None, 2.0),
        ("BALL", (0.06, -0.04, 0.09), 0.09, None, None, 2.0),
        ("BALL", (-0.07, 0.03, 0.1), 0.085, None, None, 2.0),
        ("BALL", (0.0, 0.05, 0.2), 0.07, None, None, 2.0),
        ("ELLIPSOID", (0, 0, 0.27), 1.0, (0.03, 0.03, 0.06), None, 2.0),
    ], m, root)
    md = bag.modifiers.new("wr", "DISPLACE")
    tx = bpy.data.textures.new("ep5_bag_wr", "CLOUDS")
    tx.noise_scale = 0.05
    md.texture = tx
    md.strength = 0.012
    # 묶은 매듭 귀
    for sx in (-1, 1):
        A.sphere("ep5_bag_ear", 1.0, m, (sx * 0.025, 0, 0.33), root, (0.022, 0.01, 0.035), rot=(0, R(sx * 35), 0))
    S.extra["trash_bag"] = register(S, "ep5_trash_bag", root)
    return root


def build_meatball(S):
    """반쯤 먹은 미트볼 (지름 6cm). 원점=중심. 먹은 면 = 로컬 +X."""
    m = bpy.data.materials.new("ep5_meat")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Coat Weight"].default_value = 0.35
    tc = N(nt, "ShaderNodeTexCoord")
    noi = N(nt, "ShaderNodeTexNoise", inputs={"Scale": 90.0, "Detail": 8.0, "Roughness": 0.7})
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    ramp = N(nt, "ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.05, 0.018, 0.008, 1)
    ramp.color_ramp.elements[1].color = (0.2, 0.08, 0.035, 1)
    nt.links.new(noi.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    bump = N(nt, "ShaderNodeBump", inputs={"Strength": 0.8, "Distance": 0.002})
    nt.links.new(noi.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    inner = pm("ep5_meat_inner", (0.32, 0.17, 0.11), rough=0.7)
    root = A.empty("ep5_meatball", (0, 0, 0))
    ball = A.sphere("ep5_meatball_mesh", 0.03, m, (0, 0, 0), root, seg=32)
    md = ball.modifiers.new("lumps", "DISPLACE")
    tx = bpy.data.textures.new("ep5_meat_lumps", "CLOUDS")
    tx.noise_scale = 0.012
    md.texture = tx
    md.strength = 0.004
    ball.data.materials.append(inner)
    cut = A.sphere("ep5_bite", 0.03, inner, (0.036, 0.004, 0.006), None, seg=24)
    bm_ = ball.modifiers.new("bite", "BOOLEAN")
    bm_.operation = "DIFFERENCE"
    bm_.object = cut
    try:
        bm_.material_mode = "TRANSFER"
    except Exception:
        pass
    cut.hide_render = True
    cut.parent = root
    # 소스 한 방울 (빨강)
    sauce = pm("ep5_sauce", (0.35, 0.03, 0.01), rough=0.2, coat=0.6)
    A.sphere("ep5_sauce", 1.0, sauce, (-0.01, -0.02, 0.022), root, (0.014, 0.012, 0.005))
    S.extra["meatball"] = register(S, "ep5_meatball", root)
    return root


def _paper(name, w, h, mat, crumple=0.0, seed=0, parent=None):
    ob = plane(name, w, h, mat, parent=parent, cuts=16)
    if crumple:
        md = ob.modifiers.new("crumple", "DISPLACE")
        tx = bpy.data.textures.new(name + "_cr", "VORONOI")
        tx.noise_scale = 0.03
        md.texture = tx
        md.direction = "Y"
        md.strength = crumple
        md.texture_coords = "LOCAL"
    sol = ob.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = 0.0006
    return ob


def build_wanted(S):
    """허니 수배 전단: 루트 원점=종이 중심, 앞면 -Y. 폭 0.17 x 높이 0.23. 사진 = assets/honey_mug.png."""
    root = A.empty("ep5_wanted", (0, 0, 0))
    paper = P.mat_paper("ep5_wanted_paper", (0.86, 0.8, 0.62))
    _paper("ep5_wanted_sheet", 0.17, 0.23, paper, crumple=0.004, parent=root)
    ink = pm("ep5_wanted_ink", (0.03, 0.025, 0.02), rough=0.6)
    red = pm("ep5_wanted_red", (0.5, 0.03, 0.02), rough=0.6)
    text("ep5_w_t1", "WANTED", 0.036, ink, (0, -0.0015, 0.088), (R(90), 0, 0), root, font="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf")
    photo = image_mat("ep5_w_photo", f"{ASSET_DIR}/honey_mug.png", fallback=(0.1, 0.1, 0.1), rough=0.5)
    plane("ep5_w_photo", 0.12, 0.1, photo, (0, -0.0013, 0.015), parent=root)
    text("ep5_w_t2", "BRONX ZOO", 0.017, ink, (0, -0.0015, -0.052), (R(90), 0, 0), root)
    text("ep5_w_t3", "ESCAPED: 3 TIMES", 0.0115, red, (0, -0.0015, -0.075), (R(90), 0, 0), root)
    text("ep5_w_t4", "DO NOT APPROACH", 0.009, ink, (0, -0.0015, -0.093), (R(90), 0, 0), root)
    S.extra["wanted"] = register(S, "ep5_wanted", root)
    return root


def build_menu_map(S):
    """크레용 칠한 어린이 메뉴판 지도. 루트 원점=중심, 앞면(지도) -Y, 뒷면(미로) +Y. 0.22 x 0.16(가로)."""
    root = A.empty("ep5_menu_map", (0, 0, 0))
    paper = P.mat_paper("ep5_menu_paper", (0.93, 0.9, 0.82))
    _paper("ep5_menu_sheet", 0.22, 0.16, paper, crumple=0.0015, parent=root)
    ink = pm("ep5_menu_ink", (0.6, 0.05, 0.04), rough=0.5)
    blk = pm("ep5_menu_blk", (0.03, 0.03, 0.03), rough=0.5)
    cr = {k: pm(f"ep5_crayon_{k}", c, rough=0.85) for k, c in
          (("g", (0.05, 0.4, 0.06)), ("b", (0.03, 0.12, 0.55)), ("o", (0.85, 0.35, 0.02)), ("p", (0.6, 0.08, 0.4)))}
    y = -0.0012
    text("ep5_m_kids", "KIDS MENU", 0.022, ink, (0, y, 0.058), (R(90), 0, 0), root)
    text("ep5_m_items", "HOT DOG ...... $3\nMAC & CHEESE .. $4", 0.008, blk, (-0.045, y, -0.06), (R(90), 0, 0), root,
         font=FONT_MONO, align="CENTER")
    # 크레용: 'ZOO' + 펭귄 그림(타원) + 길 + X 표시
    text("ep5_m_zoo", "ZOO!", 0.03, cr["g"], (-0.055, y - 0.0003, 0.015), (R(90), 0, R(-6)), root, font=FONT_HAND)
    text("ep5_m_x", "X", 0.035, cr["p"], (0.075, y - 0.0003, -0.02), (R(90), 0, 0), root, font=FONT_HAND)
    text("ep5_m_peng", "펭귄", 0.016, cr["b"], (0.075, y - 0.0003, 0.012), (R(90), 0, 0), root, font=FONT_HAND)
    path = [Vector((-0.02 + 0.09 * t, y - 0.0004, 0.01 - 0.035 * math.sin(t * 3.0))) for t in [i / 10 for i in range(11)]]
    A.tube("ep5_m_path", path, [(0.0018, 0.0006)] * 11, cr["o"], root, seg=6)
    # 뒷면 미로
    yb = 0.0012
    text("ep5_m_maze", "MAZE!", 0.018, ink, (0, yb, 0.06), (R(90), 0, R(180)), root)
    rnd = random.Random(5)
    for i in range(7):
        for j in range(5):
            if rnd.random() < 0.55:
                horiz = rnd.random() < 0.5
                x0 = -0.08 + i * 0.026
                z0 = -0.06 + j * 0.026
                p1 = Vector((x0, yb, z0))
                p2 = Vector((x0 + (0.026 if horiz else 0), yb, z0 + (0 if horiz else 0.026)))
                A.tube("ep5_m_wall", [p1, p2], [(0.0012, 0.0004)] * 2, blk, root, seg=4)
    S.extra["menu_map"] = register(S, "ep5_menu_map", root)
    return root


def build_rent_sign(S):
    """'FOR RENT $5' 골판지 팻말 + 나무젓가락. 루트 원점 = 젓가락 아래 끝 (바닥에 꽂는 점)."""
    root = A.empty("ep5_rent_sign", (0, 0, 0))
    card = P.mat_cardboard()
    wood = pm("ep5_chopstick", (0.62, 0.48, 0.3), rough=0.7)
    cyl("ep5_stick", 0.004, 0.3, (0, 0.003, 0.15), wood, 8, parent=root, r2=0.003)
    board = box("ep5_board", (0.2, 0.004, 0.13), (0, 0, 0.27), card, 0.001, root, rot=(0, R(2), 0))
    ink = pm("ep5_marker", (0.02, 0.02, 0.025), rough=0.4)
    red = pm("ep5_marker_red", (0.6, 0.02, 0.02), rough=0.4)
    text("ep5_rent1", "FOR RENT", 0.04, ink, (0, -0.0025, 0.29), (R(90), 0, R(2)), root, font=FONT_HAND)
    text("ep5_rent2", "$5", 0.048, red, (0.0, -0.0025, 0.235), (R(90), 0, R(-4)), root, font=FONT_HAND)
    S.extra["rent_sign"] = register(S, "ep5_rent_sign", root)
    return root


def build_smalls(S):
    # 깨알 돌 (지름 5mm, 반짝) / 도로시의 반질반질한 돌
    tiny = P.pebble(seed=9001, size=0.006, shiny=True, flat=0.6, detail=3, name="ep5_tiny_pebble")
    gl = pm("ep5_tiny_glint", (0.9, 0.92, 0.95), rough=0.02, metal=0.2, coat=1.0)
    tiny.data.materials.clear()
    tiny.data.materials.append(gl)
    S.extra["tiny_pebble"] = register(S, "ep5_tiny_pebble", tiny)
    dp = P.shiniest_pebble()
    S.extra["dorothy_pebble"] = register(S, "ep5_dorothy_pebble", dp)
    # 아델 감정용 돌 3개: 둥근 / 각진 / 래리표 중고(이끼 낀)
    rnd_p = P.pebble(seed=31, size=0.04, flat=0.9, name="ep5_round_pebble")
    S.extra["round_pebble"] = register(S, "ep5_round_pebble", rnd_p)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.034)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.002, segments=1, affect="EDGES")
    me = bpy.data.meshes.new("ep5_angular_pebble")
    bm.to_mesh(me)
    bm.free()
    ang = A.link(bpy.data.objects.new("ep5_angular_pebble", me))
    ang.data.materials.append(P.mat_pebble())
    ang.scale = (1.0, 0.8, 0.7)
    ang.rotation_euler = (R(20), R(35), R(10))
    S.extra["angular_pebble"] = register(S, "ep5_angular_pebble", ang)
    used = P.pebble(seed=77, size=0.038, name="ep5_used_pebble")
    tag = pm("ep5_price_tag", (0.95, 0.85, 0.2), rough=0.6)
    root_u = A.empty("ep5_used_root", (0, 0, 0))
    used.parent = root_u
    box("ep5_price_sticker", (0.016, 0.012, 0.0008), (0, 0, used["half_h"] - 0.0004), tag, 0.0, root_u)
    S.extra["used_pebble"] = register(S, "ep5_used_pebble", root_u)
    # 양말 / 메트로카드
    sock_m = pm("ep5_sock", (0.82, 0.8, 0.76), rough=0.9, sss=0.1)
    stripe = pm("ep5_sock_stripe", (0.55, 0.05, 0.05), rough=0.9)
    sroot = A.empty("ep5_sock", (0, 0, 0))
    path = [Vector((0, 0, 0)), Vector((0.07, 0, 0.005)), Vector((0.13, 0, 0.01)), Vector((0.16, 0, 0.0)), Vector((0.2, 0, -0.01))]
    A.tube("ep5_sock_tube", path, [(0.022, 0.012)] * 4 + [(0.016, 0.01)], sock_m, sroot, seg=12)
    A.tube("ep5_sock_band", [Vector((0.015, 0, 0.001)), Vector((0.03, 0, 0.0015))], [(0.0225, 0.0125)] * 2, stripe, sroot, seg=12)
    S.extra["sock"] = register(S, "ep5_sock", sroot)
    card_m = pm("ep5_metrocard", (0.95, 0.72, 0.05), rough=0.35, coat=0.3)
    croot = A.empty("ep5_metrocard", (0, 0, 0))
    box("ep5_card", (0.085, 0.054, 0.0008), (0, 0, 0), card_m, 0.0, croot)
    text("ep5_card_t", "MetroCard", 0.011, pm("ep5_card_blue", (0.05, 0.12, 0.45), 0.4), (0, 0, 0.0006), (0, 0, 0), croot)
    S.extra["metrocard"] = register(S, "ep5_metrocard", croot)


def build_dust(S, key, n=22, seed=0):
    """흙먼지/흙덩이 구름: 루트 + 자식 덩이들(['dir'] 방향 벡터 저장). dust() 로 퍼뜨림."""
    rnd = random.Random(seed)
    root = A.empty(f"ep5_dust_{key}", (0, 0, 0))
    dirt = S.extra.get("_dirt_mat") or SA.mat_dirt("ep5_dirt")
    S.extra["_dirt_mat"] = dirt
    puff = S.extra.get("_puff_mat")
    if puff is None:
        puff = pm("ep5_puff", (0.33, 0.25, 0.17), rough=1.0, alpha=0.55)
        S.extra["_puff_mat"] = puff
    kids = []
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        up = rnd.uniform(0.35, 1.0)
        d = Vector((math.cos(a) * (1 - up * 0.5), math.sin(a) * (1 - up * 0.5), up)).normalized()
        big = i % 3 == 0
        r = rnd.uniform(0.02, 0.045) if big else rnd.uniform(0.006, 0.016)
        ob = A.sphere(f"ep5_dust_{key}_{i}", 1.0, puff if big else dirt, (0, 0, 0), root, (r, r, r * 0.8), seg=10)
        ob["dir"] = tuple(d)
        ob["spd"] = rnd.uniform(0.5, 1.1)
        ob["big"] = big
        ob["s0"] = (r, r, r * 0.8)
        kids.append(ob)
    S.extra[f"dust_{key}"] = register(S, f"ep5_dust_{key}", root)
    return root


def build_keeper_hand(S):
    """사육사 손: 파란 니트릴 장갑 + 카키 소매. 루트 원점 = 손목, 손가락이 로컬 -Y 로 뻗음."""
    glove = pm("ep5_glove", (0.08, 0.22, 0.6), rough=0.35, sss=0.15, coat=0.2)
    sleeve = pm("ep5_sleeve", (0.32, 0.29, 0.18), rough=0.9)
    root = A.empty("ep5_keeper_hand", (0, 0, 0))
    blob("ep5_glove", [
        ("ELLIPSOID", (0, -0.045, 0), 1.0, (0.042, 0.05, 0.016), None, 2.0),
        ("CAPSULE", (-0.027, -0.12, 0), 0.011, (0.03, 0, 0), (0, 0, R(90)), 2.0),
        ("CAPSULE", (-0.009, -0.13, 0), 0.012, (0.035, 0, 0), (0, 0, R(90)), 2.0),
        ("CAPSULE", (0.009, -0.128, 0), 0.012, (0.034, 0, 0), (0, 0, R(90)), 2.0),
        ("CAPSULE", (0.026, -0.115, 0), 0.010, (0.026, 0, 0), (0, 0, R(90)), 2.0),
        ("CAPSULE", (0.05, -0.05, -0.008), 0.012, (0.025, 0, 0), (0, 0, R(50)), 2.0),
        ("ELLIPSOID", (0, 0.02, 0), 1.0, (0.034, 0.04, 0.026), None, 2.0),
    ], glove, root, res=0.004)
    cyl("ep5_sleeve", 0.045, 0.35, (0, 0.2, 0), sleeve, 20, rot=(R(90), 0, 0), parent=root)
    S.extra["keeper_hand"] = register(S, "ep5_keeper_hand", root)
    return root


# ================================================================ 도로시 (턱끈펭귄)
def _dirt_overlay(mat, val_list):
    """재질 Base Color 앞에 흙 얼룩 섞기. 'dirt' Value 노드를 val_list 에 추가."""
    nt = mat.node_tree
    b = nt.nodes.get("Principled BSDF")
    if b is None:
        return
    src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else None
    tc = N(nt, "ShaderNodeTexCoord")
    noi = N(nt, "ShaderNodeTexNoise", inputs={"Scale": 30.0, "Detail": 6.0})
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    v = N(nt, "ShaderNodeValue", name="dirt")
    v.outputs[0].default_value = 0.0
    mr = N(nt, "ShaderNodeMapRange", inputs={"From Min": 0.42, "From Max": 0.6, "To Min": 0.0, "To Max": 0.85})
    nt.links.new(noi.outputs["Fac"], mr.inputs["Value"])
    f = N(nt, "ShaderNodeMath", operation="MULTIPLY")
    nt.links.new(mr.outputs[0], f.inputs[0])
    nt.links.new(v.outputs[0], f.inputs[1])
    mix = N(nt, "ShaderNodeMix", data_type="RGBA")
    nt.links.new(f.outputs[0], mix.inputs[0])
    if src is not None:
        nt.links.new(src, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    mix.inputs[7].default_value = (0.16, 0.1, 0.055, 1)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    val_list.append(v)


def _chinstrap_head_material(name):
    """머리: 검은 모자 + 흰 얼굴 + 턱 아래 가는 검은 끈. 오브젝트 좌표(머리 메시) 기준."""
    m = A.feather_material(name, "black")
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    # feather_material 'black' 모드: Base Color ← blk Mix. 흰색 Mix 노드(wht) 를 찾아 섞는다
    mixes = [n for n in nt.nodes if n.bl_idname == "ShaderNodeMix" and getattr(n, "data_type", "") == "RGBA"]
    blk = b.inputs["Base Color"].links[0].from_node
    wht = [n for n in mixes if n.name != blk.name][0]
    tc = N(nt, "ShaderNodeTexCoord")
    sp = N(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    hc = (0.0, -0.006, 0.042)

    def M(op, a, bb=None):
        n = N(nt, "ShaderNodeMath", operation=op)
        for i, x in enumerate((a, bb)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                nt.links.new(x, n.inputs[i])
        return n.outputs[0]

    def MR(x, a, bb):
        n = N(nt, "ShaderNodeMapRange", inputs={"From Min": a, "From Max": bb, "To Min": 0.0, "To Max": 1.0})
        nt.links.new(x, n.inputs["Value"])
        return n.outputs[0]
    yr = M("SUBTRACT", sp.outputs["Y"], hc[1])
    zr = M("SUBTRACT", sp.outputs["Z"], hc[2])
    # 모자 경계: z_rel < 0.004 - 0.15*y_rel 아래는 흰 얼굴 (뒤통수 y_rel>0.03 은 검정)
    capline = M("SUBTRACT", zr, M("ADD", 0.016, M("MULTIPLY", M("ADD", yr, 0.035), 0.3)))
    below = MR(capline, 0.002, -0.002)
    front = MR(yr, 0.035, 0.022)
    white = M("MULTIPLY", below, front)
    # 턱끈: z_rel ≈ -0.040 + 0.55*(y_rel+0.06)  (폭 ±0.0028)
    strap_c = M("SUBTRACT", zr, M("ADD", -0.031, M("MULTIPLY", M("ADD", yr, 0.06), 0.4)))
    strap = MR(M("ABSOLUTE", strap_c), 0.0042, 0.0028)
    white = M("MULTIPLY", white, M("SUBTRACT", 1.0, strap))
    mix = N(nt, "ShaderNodeMix", data_type="RGBA")
    nt.links.new(white, mix.inputs[0])
    nt.links.new(blk.outputs[2], mix.inputs[6])
    nt.links.new(wht.outputs[2], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def build_dorothy(S):
    """도로시: build_adele 리그를 턱끈펭귄으로 재도색. S.rigs 에 추가 → 매 프레임 자동으로 무대 밖 리셋."""
    rig = A.build_adele(S.OFF, 0)
    rig.kind = "adele"
    # 몸: 흰 배가 목 위까지 (throat_z 높임)
    body_m = A.feather_material("dorothy_feathers", "body", throat_z=0.60)
    rig.mesh.data.materials.clear()
    rig.mesh.data.materials.append(body_m)
    head_m = _chinstrap_head_material("dorothy_head")
    rig.head_mesh.data.materials.clear()
    rig.head_mesh.data.materials.append(head_m)
    neck_m = A.feather_material("dorothy_neck", "body", throat_z=0.25)
    for c in rig.head.children:
        if c.name.startswith("adele_neck"):
            c.data.materials.clear()
            c.data.materials.append(neck_m)
    # 흰 눈테 없음 (머리 재질에서 제외됨). 눈테 스케일은 무관.
    rig._dirt = []
    mats = set()
    stack = [rig.root]
    while stack:
        o = stack.pop()
        stack.extend(o.children)
        if o.type == "MESH":
            for sl in o.material_slots:
                if sl.material and sl.material.name not in mats and "feet" not in sl.material.name:
                    mats.add(sl.material.name)
                    _dirt_overlay(sl.material, rig._dirt)
    rig._home = {o.name: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in S._rig_objs(rig)}
    S.rigs.append(rig)
    S.extra["dorothy"] = rig
    return rig


# ================================================================ 동물원 펭귄사 (라이브캠 인서트)
def mat_pebble_ground(name="ep5_zoo_ground"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = N(nt, "ShaderNodeTexCoord")
    vor = N(nt, "ShaderNodeTexVoronoi", feature="F1", inputs={"Scale": 55.0, "Randomness": 1.0})
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    vd = N(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", inputs={"Scale": 55.0, "Randomness": 1.0})
    nt.links.new(tc.outputs["Object"], vd.inputs["Vector"])
    ramp = N(nt, "ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].color = (0.06, 0.055, 0.05, 1)
    els[1].color = (0.26, 0.25, 0.23, 1)
    e = els.new(0.5)
    e.color = (0.15, 0.12, 0.1, 1)
    nt.links.new(vor.outputs["Color"], ramp.inputs[0])
    gap = N(nt, "ShaderNodeMapRange", inputs={"From Min": 0.0, "From Max": 0.12, "To Min": 0.15, "To Max": 1.0})
    nt.links.new(vd.outputs["Distance"], gap.inputs["Value"])
    mul = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mul.inputs[0].default_value = 1.0
    nt.links.new(ramp.outputs[0], mul.inputs[6])
    nt.links.new(gap.outputs[0], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    bump = N(nt, "ShaderNodeBump", inputs={"Strength": 1.0, "Distance": 0.006})
    nt.links.new(gap.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def mat_fake_rock(name="ep5_fake_rock"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = N(nt, "ShaderNodeTexCoord")
    noi = N(nt, "ShaderNodeTexNoise", inputs={"Scale": 2.5, "Detail": 10.0, "Roughness": 0.65})
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    ramp = N(nt, "ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.05, 0.047, 0.042, 1)
    ramp.color_ramp.elements[1].color = (0.2, 0.18, 0.155, 1)
    nt.links.new(noi.outputs["Fac"], ramp.inputs[0])
    vor = N(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", inputs={"Scale": 1.8, "Randomness": 1.0})
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    crack = N(nt, "ShaderNodeMapRange", inputs={"From Min": 0.0, "From Max": 0.03, "To Min": 0.6, "To Max": 1.0})
    nt.links.new(vor.outputs["Distance"], crack.inputs["Value"])
    mul = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mul.inputs[0].default_value = 1.0
    nt.links.new(ramp.outputs[0], mul.inputs[6])
    nt.links.new(crack.outputs[0], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    hsum = N(nt, "ShaderNodeMath", operation="ADD")
    nt.links.new(noi.outputs["Fac"], hsum.inputs[0])
    nt.links.new(crack.outputs[0], hsum.inputs[1])
    bump = N(nt, "ShaderNodeBump", inputs={"Strength": 0.8, "Distance": 0.03})
    nt.links.new(hsum.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def _area(name, loc, target, energy, size, color=(1, 1, 1), size_y=None):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.color = energy, color
    d.shape = "RECTANGLE"
    d.size = size
    d.size_y = size_y or size
    o = A.link(bpy.data.objects.new(name, d))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def rock_blob(name, size, mat, parent, loc, seed=0):
    """인공 바위 덩어리: 고분할 구 + 다층 노이즈 변위, 바닥 납작."""
    from mathutils import noise as mn
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    off = Vector((seed * 3.1, seed * 1.7, seed * 2.3))
    for v in bm.verts:
        d = v.co.normalized()
        n = 0.22 * mn.noise(d * 1.3 + off) + 0.1 * mn.noise(d * 3.1 + off) + 0.04 * mn.noise(d * 7.0 + off)
        # 각진 면: 계단 느낌
        p_ = d * (1.0 + n)
        p_ = Vector((p_.x * size[0], p_.y * size[1], p_.z * size[2]))
        if p_.z < -0.2 * size[2]:
            p_.z = -0.2 * size[2]
        v.co = p_
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = A.link(bpy.data.objects.new(name, me))
    ob.data.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    ob.parent = parent
    ob.location = loc
    return ob


def build_zoo(S):
    """센트럴파크 동물원 펭귄사 한 면: 조약돌 바닥 + 인공 바위 벽 + 물가 + 지붕(햇빛 차단) + 조명."""
    zx, zy = ZOO
    root = A.empty("ep5_zoo", (zx, zy, 0))
    gm = mat_pebble_ground()
    ground = box("ep5_zoo_ground", (5.0, 4.5, 0.1), (0, 0.2, -0.05), gm, 0.0, root)
    rock = mat_fake_rock()
    # 바위 벽: 여러 덩어리 (뒤 + 오른쪽)
    rnd = random.Random(11)
    for i in range(9):
        x = -1.9 + i * 0.5 + rnd.uniform(-0.1, 0.1)
        sz = rnd.uniform(0.55, 0.9)
        rock_blob("ep5_rock", (sz * 0.62, 0.55, sz * 1.25), rock, root, (x, 1.45 + rnd.uniform(-0.15, 0.2), sz * 0.6), seed=i)
    for i in range(3):
        rock_blob("ep5_rock_r", (0.5, 0.5, 0.55), rock, root, (1.35 + i * 0.15, 0.5 - i * 0.7, 0.25), seed=20 + i)
    box("ep5_zoo_backwall", (6, 0.2, 3.0), (0, 2.1, 1.5), pm("ep5_zoo_wall", (0.12, 0.16, 0.18), 0.9), 0.0, root)
    # 물가 (왼쪽): 콘크리트 턱 + 물
    conc = pm("ep5_zoo_conc", (0.5, 0.5, 0.48), rough=0.8)
    box("ep5_zoo_lip", (0.12, 3.5, 0.08), (-1.05, 0.3, 0.02), conc, 0.01, root)
    water = bpy.data.materials.new("ep5_zoo_water")
    water.use_nodes = True
    wb = water.node_tree.nodes["Principled BSDF"]
    wb.inputs["Base Color"].default_value = (0.02, 0.1, 0.12, 1)
    wb.inputs["Roughness"].default_value = 0.05
    wb.inputs["Transmission Weight"].default_value = 0.4
    box("ep5_zoo_water", (1.5, 3.5, 0.02), (-1.85, 0.3, -0.04), water, 0.0, root)
    box("ep5_zoo_roof", (6, 5, 0.1), (0, 0.3, 2.9), pm("ep5_zoo_roof", (0.2, 0.2, 0.2), 0.9), 0.0, root)
    box("ep5_zoo_rwall", (0.2, 5, 3.0), (2.4, 0.3, 1.5), pm("ep5_zoo_rw", (0.3, 0.33, 0.35), 0.9), 0.0, root)
    box("ep5_zoo_lwall", (0.2, 5, 3.0), (-2.6, 0.3, 1.5), pm("ep5_zoo_lw", (0.3, 0.33, 0.35), 0.9), 0.0, root)
    # 실제 조약돌 (카메라 근처)
    pebs = []
    for i in range(90):
        x = rnd.uniform(-0.85, 1.0)
        y = rnd.uniform(-0.5, 1.0)
        if math.hypot(x - 0.0, y - 0.35) < 0.22:
            continue
        p_ = P.pebble(seed=500 + i, size=rnd.uniform(0.03, 0.06), detail=2, name="ep5_zoo_peb")
        p_.parent = root
        p_.location = (x, y, p_["bottom"] * 0.6)
        p_.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        pebs.append(p_)
    # 허니 등장 구멍 (0, 0.35): 흙 구덩이 + 테두리 흙 + 솟는 조약돌 무더기
    hole = A.empty("ep5_zoo_hole", (0, 0.35, 0), root)
    dark = pm("ep5_hole_dark", (0.012, 0.009, 0.006), rough=1.0)
    cyl("ep5_zoo_pit", 0.16, 0.004, (0, 0, 0.002), dark, 32, parent=hole)
    rim = []
    dirt = SA.mat_dirt("ep5_zoo_dirt")
    for i in range(14):
        a = 2 * math.pi * i / 14
        rim.append(A.sphere("ep5_zoo_rim", 1.0, dirt, (0.19 * math.cos(a), 0.19 * math.sin(a), 0.0), hole,
                            (0.06, 0.05, 0.035), seg=12))
    mound = P.pebble_pile(n=26, center=(0, 0, 0), radius=0.2, seed=8, size=(0.03, 0.05), name="ep5_zoo_mound")
    mound.parent = hole
    S.extra["zoo_hole"] = hole
    S.extra["zoo_hole_parts"] = dict(pit=hole.children, mound=mound)
    # 조명: 펭귄사 천장 형광 + 앞 채움 + 테
    _area("ep5_zoo_top", (zx, zy + 0.2, 2.6), (zx, zy + 0.3, 0), 110, 2.4, (0.85, 0.93, 1.0), 1.6)
    _area("ep5_zoo_fill", (zx - 0.3, zy - 2.2, 1.4), (zx, zy + 0.4, 0.2), 35, 1.5, (1.0, 0.95, 0.88))
    _area("ep5_zoo_rim", (zx + 1.2, zy + 1.6, 1.5), (zx, zy + 0.2, 0.2), 45, 0.8, (0.8, 0.9, 1.0))
    S.extra["zoo"] = root
    S.extra["zoo_pebbles"] = pebs
    return root


def build_webcam_overlay(S):
    """라이브캠 UI (카메라 앞 평면들). webcam_overlay(S, cam) 로 매 프레임 붙인다.
    화면 좌표: x ∈ [-0.5625, 0.5625], y ∈ [-1, 1] (세로 9:16)."""
    root = A.empty("ep5_cam_overlay", (0, 0, 0))
    pl = A.empty("ep5_cam_overlay_plane", (0, 0, -1), root)
    red = emit_mat("ep5_ov_red", (1.0, 0.04, 0.02), 6.0)
    wht = emit_mat("ep5_ov_white", (1.0, 1.0, 1.0), 3.0)
    obs = []
    obs.append(cyl("ep5_ov_dot", 0.028, 0.001, (-0.44, 0.86, 0), red, 20, rot=(0, 0, 0), parent=pl))
    obs.append(text("ep5_ov_live", "LIVE", 0.06, wht, (-0.39, 0.86, 0), (0, 0, 0), pl, align="LEFT"))
    obs.append(text("ep5_ov_name", "CENTRAL PARK ZOO\nPENGUIN CAM 2", 0.045, wht, (0.0, -0.82, 0), (0, 0, 0), pl))
    obs.append(text("ep5_ov_time", "23:41:07", 0.04, wht, (0.42, 0.86, 0), (0, 0, 0), pl, font=FONT_MONO))
    # 모서리 브래킷
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 0.5, sy * 0.72
            obs.append(box("ep5_ov_br", (0.1, 0.006, 0.001), (cx - sx * 0.045, cy, 0), wht, 0.0, pl))
            obs.append(box("ep5_ov_br", (0.006, 0.1, 0.001), (cx, cy - sy * 0.045, 0), wht, 0.0, pl))
    for o in obs:
        cam_only(o)
    S.extra["cam_overlay"] = register(S, "ep5_cam_overlay", root)
    S.extra["cam_overlay_plane"] = pl
    return root


# ================================================================ 빨래방
def mat_checker_floor(name="ep5_laun_floor"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = N(nt, "ShaderNodeTexCoord")
    ch = N(nt, "ShaderNodeTexChecker", inputs={"Scale": 1.0, "Color1": (0.45, 0.44, 0.41, 1), "Color2": (0.07, 0.07, 0.08, 1)})
    mp = N(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / 0.3, 1 / 0.3, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], ch.inputs["Vector"])
    noi = N(nt, "ShaderNodeTexNoise", inputs={"Scale": 4.0, "Detail": 6.0})
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    dirt = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mr = N(nt, "ShaderNodeMapRange", inputs={"From Min": 0.3, "From Max": 0.7, "To Min": 0.75, "To Max": 1.0})
    nt.links.new(noi.outputs["Fac"], mr.inputs["Value"])
    dirt.inputs[0].default_value = 1.0
    nt.links.new(ch.outputs["Color"], dirt.inputs[6])
    nt.links.new(mr.outputs[0], dirt.inputs[7])
    nt.links.new(dirt.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.28
    b.inputs["Coat Weight"].default_value = 0.3
    return m


def _round_frame(name, r_out, r_in, depth, mat, parent, loc, seg=48):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, radius=r_out, segments=seg)
    outer = list(bm.verts)
    bmesh.ops.create_circle(bm, cap_ends=False, radius=r_in, segments=seg)
    inner = [v for v in bm.verts if v not in outer]
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((outer[i], outer[j], inner[j], inner[i]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = A.link(bpy.data.objects.new(name, me))
    ob.data.materials.append(mat)
    sol = ob.modifiers.new("s", "SOLIDIFY")
    sol.thickness = depth
    bev = ob.modifiers.new("b", "BEVEL")
    bev.width = min(0.006, depth * 0.3)
    bev.segments = 2
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = (R(90), 0, 0)
    for p in me.polygons:
        p.use_smooth = True
    return ob


def _machine(name, cx, z0, w, h, d, door_z, door_r, mats, parent, front_y, kind="dryer"):
    """업소용 기계 1대: 몸체 + 둥근 문(힌지 왼쪽) + 유리 + 드럼(안쪽). 반환 dict."""
    body = box(f"{name}_body", (w - 0.01, d, h - 0.01), (cx, front_y + d / 2, z0 + h / 2), mats["enamel"], 0.01, parent)
    # 문 구멍 안쪽 (드럼): 어두운 스테인리스 원통 (앞이 열림)
    drum = A.empty(f"{name}_drum", (cx, front_y + 0.01, door_z), parent)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=40, radius1=door_r * 0.92, radius2=door_r * 0.92, depth=d * 0.8)
    me = bpy.data.meshes.new(f"{name}_drum_m")
    bm.to_mesh(me)
    bm.free()
    dm = A.link(bpy.data.objects.new(f"{name}_drum_m", me))
    dm.data.materials.append(mats["steel_dark"])
    dm.parent = drum
    dm.rotation_euler = (R(90), 0, 0)
    dm.location = (0, d * 0.4, 0)
    for p in me.polygons:
        p.use_smooth = True
    dm.modifiers.new("f", "SOLIDIFY").thickness = 0.004
    cyl(f"{name}_drum_back", door_r * 0.92, 0.004, (0, d * 0.8, 0), mats["steel_dark"], 40, rot=(R(90), 0, 0), parent=drum)
    for k in range(3):  # 드럼 날개(배플)
        a = 2 * math.pi * k / 3
        bfl = box(f"{name}_baffle", (0.03, d * 0.75, 0.05), (math.cos(a) * door_r * 0.84, d * 0.4, math.sin(a) * door_r * 0.84),
                  mats["steel"], 0.006, drum, rot=(0, -a + R(90), 0))
    # 앞판 구멍 테두리(검은 고무)
    _round_frame(f"{name}_gasket", door_r * 0.98, door_r * 0.9, 0.02, mats["rubber"], parent, (cx, front_y - 0.001, door_z))
    # 문: 힌지(왼쪽) 피벗 → 크롬 링 + 유리
    hinge = A.empty(f"{name}_hinge", (cx - door_r * 1.05, front_y - 0.012, door_z), parent)
    _round_frame(f"{name}_ring", door_r * 1.08, door_r * 0.78, 0.035, mats["chrome"], hinge, (door_r * 1.05, 0.0, 0))
    gl = A.sphere(f"{name}_glass", 1.0, mats["glass"], (door_r * 1.05, 0.004, 0), hinge, (door_r * 0.8, 0.03, door_r * 0.8), seg=32)
    # 조작판 / 동전 투입구
    box(f"{name}_panel", (w - 0.04, 0.012, 0.1), (cx, front_y - 0.004, z0 + h - 0.08), mats["panel"], 0.004, parent)
    box(f"{name}_coin", (0.05, 0.015, 0.06), (cx + w * 0.3, front_y - 0.008, z0 + h - 0.08), mats["chrome"], 0.003, parent)
    lab = text(f"{name}_lab", "DRYER" if kind == "dryer" else "WASHER", 0.025, mats["label"],
               (cx - w * 0.22, front_y - 0.011, z0 + h - 0.08), (R(90), 0, 0), parent)
    return dict(body=body, drum=drum, hinge=hinge, glass=gl, door_z=door_z, cx=cx, front_y=front_y, door_r=door_r)


def build_laundromat(S):
    """빨래방: 체커 타일 바닥, 뒷벽에 2단 건조기 4대(가운데 아래 = 주인공 건조기 dryer_hero),
    오른쪽에 프런트로드 세탁기 2대(washer_hero: 아델이 볼 붙이는 유리문), 주황 플라스틱 의자,
    오른쪽 벽 카운터, 형광등. 바닥 구멍(허니 등장) 은 laundry_hole(S, amt)."""
    lx, ly = LAUN
    root = A.empty("ep5_laundromat", (lx, ly, 0))
    M = dict(
        enamel=pm("ep5_enamel", (0.62, 0.63, 0.61), rough=0.3, coat=0.4),
        steel=pm("ep5_steel", (0.7, 0.7, 0.72), rough=0.25, metal=1.0),
        steel_dark=pm("ep5_steel_dark", (0.35, 0.35, 0.37), rough=0.35, metal=1.0),
        chrome=pm("ep5_chrome", (0.85, 0.85, 0.87), rough=0.1, metal=1.0),
        rubber=pm("ep5_rubber", (0.02, 0.02, 0.02), rough=0.6),
        panel=pm("ep5_panel", (0.15, 0.16, 0.18), rough=0.4),
        label=pm("ep5_label", (0.6, 0.62, 0.66), rough=0.4, metal=0.6),
        glass=SA.mat_glass("ep5_glass", (0.95, 0.98, 0.98), 0.0),
    )
    floor_m = mat_checker_floor()
    floor = box("ep5_laun_floor", (5.0, 4.4, 0.04), (0, -0.3, -0.02), floor_m, 0.0, root)
    S.extra["laun_floor"] = floor
    wall_m = SA.mat_paint("ep5_laun_wall", (0.62, 0.75, 0.66), 0.6, 0.05)
    box("ep5_laun_back", (5.0, 0.15, 3.0), (0, 1.68, 1.5), wall_m, 0.0, root)
    box("ep5_laun_left", (0.15, 4.4, 3.0), (-2.4, -0.3, 1.5), wall_m, 0.0, root)
    box("ep5_laun_right", (0.15, 4.4, 3.0), (2.4, -0.3, 1.5), wall_m, 0.0, root)
    box("ep5_laun_ceil", (5.0, 4.4, 0.08), (0, -0.3, 2.8), pm("ep5_ceil", (0.8, 0.8, 0.78), 0.9), 0.0, root)
    box("ep5_laun_base", (5.0, 0.02, 0.12), (0, 1.6, 0.06), pm("ep5_cove", (0.15, 0.15, 0.15), 0.5), 0.0, root)
    # 건조기 2단 x 4열 (몸체 0.68 폭, 깊이 0.6, 단 높이 0.72), 앞면 y=0.98
    FY = 0.98
    dryers = []
    xs = [-1.4, -0.7, 0.0, 0.7]
    for i, cx in enumerate(xs):
        for k, z0 in enumerate((0.08, 0.8)):
            dz = z0 + 0.36
            dryers.append(_machine(f"ep5_dryer{i}{k}", cx, z0, 0.7, 0.72, 0.6, dz, 0.22, M, root, FY, "dryer"))
    box("ep5_dryer_plinth", (2.8, 0.6, 0.08), (-0.35, FY + 0.3, 0.04), M["panel"], 0.004, root)
    hero = dryers[4]    # x=0 아래 단
    # 세탁기 2대 (프런트로드, 문 중심 z 0.48), 오른쪽
    washers = []
    for i, cx in enumerate((1.25, 1.95)):
        washers.append(_machine(f"ep5_washer{i}", cx, 0.0, 0.66, 0.9, 0.62, 0.5, 0.17, M, root, FY, "washer"))
        box(f"ep5_washer_top{i}", (0.66, 0.62, 0.02), (cx, FY + 0.31, 0.91), pm("ep5_wtop", (0.9, 0.9, 0.9), 0.3), 0.004, root)
    # 플라스틱 의자 (주황) 건조기 앞
    orange = pm("ep5_chair", (0.85, 0.3, 0.04), rough=0.35, coat=0.3)
    chair = A.empty("ep5_chair", (-0.05, 0.38, 0), root, rot=(0, 0, R(-70)))
    box("ep5_chair_seat", (0.42, 0.4, 0.03), (0, 0, 0.43), orange, 0.012, chair)
    box("ep5_chair_back", (0.42, 0.03, 0.35), (0, -0.2, 0.62), orange, 0.012, chair, rot=(R(-8), 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl("ep5_chair_leg", 0.011, 0.43, (sx * 0.18, sy * 0.17, 0.215), M["chrome"], 10, parent=chair)
    # 카운터 (오른쪽 벽 앞, 앞쪽)
    wood = SA.mat_wood("ep5_counter", (0.35, 0.22, 0.12), 0.4)
    box("ep5_counter", (0.6, 1.6, 1.0), (2.0, -1.0, 0.5), wood, 0.01, root)
    box("ep5_counter_top", (0.66, 1.66, 0.04), (2.0, -1.0, 1.02), pm("ep5_ctop", (0.12, 0.12, 0.12), 0.3), 0.005, root)
    bell = cyl("ep5_bell", 0.04, 0.03, (1.85, -0.6, 1.055), M["chrome"], 24, parent=root, r2=0.01)
    for i, col in enumerate(((0.9, 0.5, 0.05), (0.1, 0.3, 0.8), (0.85, 0.1, 0.1))):
        box(f"ep5_detergent{i}", (0.14, 0.09, 0.22), (2.05 + (i - 1) * 0.16, -1.4, 1.15), pm(f"ep5_det{i}", col, 0.4), 0.006, root)
    # 벽 사인
    sign_m = emit_mat("ep5_sign_blue", (0.15, 0.4, 1.0), 4.0)
    text("ep5_sign1", "WASH  DRY  FOLD", 0.16, sign_m, (-0.35, 1.6, 2.05), (R(90), 0, 0), root, font=FONT_SANS)
    red = emit_mat("ep5_sign_red", (1.0, 0.12, 0.05), 5.0)
    text("ep5_sign2", "OPEN 24 HRS", 0.09, red, (1.6, 1.6, 1.62), (R(90), 0, 0), root, font=FONT_SANS)
    paper = P.mat_paper("ep5_laun_paper", (0.95, 0.93, 0.85))
    note = box("ep5_note", (0.3, 0.004, 0.22), (-1.9, 1.6, 1.45), paper, 0.0, root)
    text("ep5_note_t", "NO DYEING\nNO PETS\nNO ROCKS", 0.032, pm("ep5_note_ink", (0.6, 0.02, 0.02), 0.5),
         (-1.9, 1.597, 1.45), (R(90), 0, 0), root, font=FONT_HAND)
    # 형광등 패널 + 실제 면광
    tube_m = emit_mat("ep5_fluor", (0.9, 0.97, 1.0), 5.0)
    for x in (-1.2, 0.0, 1.2):
        box("ep5_fluor", (0.25, 1.2, 0.02), (x, 0.0, 2.75), tube_m, 0.0, root)
    _area("ep5_laun_top", (lx, ly + 0.0, 2.65), (lx, ly + 0.2, 0), 130, 3.0, (0.9, 0.98, 1.0), 1.6)
    _area("ep5_laun_fill", (lx - 0.6, ly - 2.2, 1.5), (lx, ly + 0.5, 0.5), 45, 1.8, (1.0, 0.93, 0.82))
    _area("ep5_laun_rim", (lx + 1.6, ly + 0.2, 1.8), (lx, ly + 0.4, 0.4), 50, 0.8, (0.85, 0.95, 1.0))
    # 바닥 구멍 (세탁기 앞) — 타일 파편 4조각이 구멍을 덮고 있다
    hx, hy = 1.0, 0.55
    cut = SA._prism("ep5_laun_hole_cut", [(hx + 0.2 * math.cos(a), hy + 0.17 * math.sin(a))
                                          for a in [2 * math.pi * i / 16 for i in range(16)]], -0.2, 0.1, [])
    cut.parent = root
    SA._bool(floor, cut)
    pit = box("ep5_laun_pit", (0.5, 0.45, 0.02), (hx, hy, -0.35), SA.mat_dirt("ep5_laun_pitdirt"), 0.0, root)
    walls = []
    for a in range(8):
        ang = 2 * math.pi * a / 8
        walls.append(box("ep5_laun_pitwall", (0.2, 0.03, 0.4), (hx + 0.2 * math.cos(ang), hy + 0.17 * math.sin(ang), -0.2),
                         S.extra["_dirt_mat"] if "_dirt_mat" in S.extra else pit.data.materials[0], 0.0, root,
                         rot=(0, 0, ang + R(90))))
    shards = []
    for q in range(4):
        a0 = q * math.pi / 2
        poly = [(0, 0)] + [(0.205 * math.cos(a0 + k * math.pi / 8), 0.175 * math.sin(a0 + k * math.pi / 8)) for k in range(5)]
        sh = SA._prism(f"ep5_laun_shard{q}", poly, -0.03, -0.0005, [floor_m])
        sh.parent = root
        sh.location = (hx, hy, 0)
        sh["home"] = (hx, hy, 0.0)
        sh["dir"] = (math.cos(a0 + math.pi / 4), math.sin(a0 + math.pi / 4))
        shards.append(sh)
    S.extra["laun_hole"] = dict(center=(lx + hx, ly + hy, 0.0), shards=shards)
    S.extra["laundromat"] = root
    S.extra["dryers"] = dryers
    S.extra["dryer_hero"] = hero
    S.extra["washer_hero"] = washers[0]
    S.extra["laun_chair"] = chair
    return root


# ================================================================ 아파트 추가물
def build_apartment_bits(S):
    sd = S.sd
    # 콜드오픈 둥지 아래 구멍 (허니가 올라옴)
    nest_hole = SA.make_floor_hole(sd, (NEST_HOLE[0], NEST_HOLE[1], 0.0), radius=0.13, seed=7)
    nest_info = sd["floor_hole"]
    rug = sd["objects"].get("rug")
    if rug is not None:
        S.extra["rug_bool"] = SA._bool(rug, nest_info["cutter"])
    # 컷 12 허니가 파는 구멍 (floor_hole_spot)
    dig_pieces = SA.make_floor_hole(sd, (DIG[0], DIG[1], 0.0), radius=0.24, seed=3)
    dig_info = sd["floor_hole"]
    for pcs in (nest_hole, dig_pieces):
        for pc in pcs:
            pc["home"] = tuple(pc.location)
    S.extra["nest_hole"] = nest_info
    S.extra["dig_hole"] = dig_info
    # 조약돌 둥지 (바닥, NEST)
    nest = P.pebble_nest(center=(0, 0, 0), n=32, inner=0.09, outer=0.2, seed=15, name="ep5_nest")
    S.extra["nest"] = register(S, "ep5_nest", nest)
    # 아델 조약돌 컬렉션 (테이블 위 와르르 결과) — 루트 원점 = 더미 바닥 중심
    pile = P.pebble_pile(n=24, center=(0, 0, 0), radius=0.14, seed=21, size=(0.022, 0.042), name="ep5_collection")
    S.extra["collection"] = register(S, "ep5_collection", pile)
    # 쏟아지는 돌 12개 (개별)
    fall = []
    for i in range(12):
        p_ = P.pebble(seed=6000 + i, size=random.Random(i).uniform(0.024, 0.04), name=f"ep5_fall_{i}")
        fall.append(register(S, f"ep5_fall_{i}", p_))
    S.extra["falling_pebbles"] = fall
    S.extra["backpack"] = register(S, "ep5_backpack", P.adele_backpack())
    S.extra["honey_jar"] = register(S, "ep5_honey_jar", P.honey_jar(fill=0.6))
    # 소파 오른쪽 방석 (컷 21 튀어 오름): 원래 위치 저장
    for nm in ("couch_cush1", "couch_cush0"):
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            ob["home_loc"] = tuple(ob.location)
            ob["home_rot"] = tuple(ob.rotation_euler)
    S.extra["couch_cush_r"] = bpy.data.objects.get("couch_cush1")
    S.extra["couch_cush_l"] = bpy.data.objects.get("couch_cush0")


def build_front_wall(S):
    """열린 4번째 벽 자리(y=-2.62)에 카메라에만 보이는 벽 — 역방향(노트북 웹캠 시점 등) 컷 배경용.
    조명/반사에는 영향 없음(cam_only)."""
    root = A.empty("ep5_front_wall", (0, 0, 0))
    plaster = SA.mat_plaster("ep5_fw_plaster", (0.5, 0.44, 0.36))
    obs = [box("ep5_fw", (5.4, 0.12, 3.0), (0, -2.66, 1.5), plaster, 0.0, root),
           box("ep5_fw_base", (5.4, 0.02, 0.14), (0, -2.6, 0.07), S.sd["mats"]["trim"], 0.0, root)]
    wood = S.sd["mats"]["walnut"]
    # 책장 + 책
    obs.append(box("ep5_fw_shelf", (0.9, 0.3, 1.6), (-0.9, -2.45, 0.8), wood, 0.01, root))
    rnd = random.Random(4)
    for k in range(4):
        x = -1.3
        while x < -0.5:
            w = rnd.uniform(0.025, 0.05)
            hgt = rnd.uniform(0.2, 0.3)
            col = (rnd.uniform(0.1, 0.6), rnd.uniform(0.05, 0.3), rnd.uniform(0.05, 0.3))
            obs.append(box("ep5_fw_book", (w, 0.2, hgt), (x + w / 2, -2.42, 0.12 + k * 0.4 + hgt / 2),
                           pm(f"ep5_book{k}", col, 0.6), 0.002, root))
            x += w + 0.004
    obs.append(box("ep5_fw_frame", (0.6, 0.03, 0.45), (0.6, -2.59, 1.45), wood, 0.005, root))
    obs.append(box("ep5_fw_art", (0.52, 0.01, 0.37), (0.6, -2.575, 1.45), pm("ep5_fw_art", (0.15, 0.3, 0.45), 0.6), 0.0, root))
    obs.append(text("ep5_fw_ny", "I \u2665 NY", 0.09, pm("ep5_fw_ny", (0.9, 0.85, 0.8), 0.5), (0.6, -2.569, 1.45), (R(90), 0, R(180)), root))
    for o in obs:
        cam_only(o)
    return root


def build_fill(S):
    """컷별 보조 면광 (기본: 무대 밖). X.fill(S, loc, target, energy, color) 로 켬."""
    d = bpy.data.lights.new("ep5_fill", "AREA")
    d.size = 0.6
    d.energy = 20
    o = A.link(bpy.data.objects.new("ep5_fill", d))
    S.extra["fill_light"] = register(S, "ep5_fill_light", o)


def fill(S, loc, target, energy=20.0, color=(0.75, 0.82, 1.0), size=0.6):
    o = S.extra["fill_light"]
    S.show(o, loc, (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler())
    o.data.energy, o.data.color, o.data.size = energy, color, size
    return o


def build_all(S):
    build_front_wall(S)
    build_fill(S)
    build_laptop(S)
    build_trash_bag(S)
    build_meatball(S)
    build_wanted(S)
    build_menu_map(S)
    build_rent_sign(S)
    build_smalls(S)
    build_dust(S, "a", 22, 1)
    build_dust(S, "b", 22, 2)
    build_dust(S, "c", 16, 3)
    build_keeper_hand(S)
    build_dorothy(S)
    build_zoo(S)
    build_webcam_overlay(S)
    build_laundromat(S)
    build_apartment_bits(S)


# ================================================================ 런타임 도우미 (pose 에서 호출)
def apt_base(S, nest_hole=False, dig_hole=0.0, window=0.0):
    """아파트 상태 리셋: 창문, 소파 방석, 마루 구멍 조각.
    nest_hole=True 면 둥지 밑 구멍 조각을 치움(열림). dig_hole: 0=멀쩡, 1=완전히 뚫림 (중간값=조각 튀는 중)."""
    SA.open_window(S.sd, window)
    for k in ("couch_cush_r", "couch_cush_l"):
        ob = S.extra.get(k)
        if ob is not None:
            ob.location = ob["home_loc"]
            ob.rotation_euler = ob["home_rot"]
    if S.extra.get("rug_bool") is not None:
        S.extra["rug_bool"].show_render = bool(nest_hole)
        S.extra["rug_bool"].show_viewport = bool(nest_hole)
    for pc in S.extra["nest_hole"]["pieces"]:
        pc.location = pc["home"] if not nest_hole else (pc["home"][0], pc["home"][1], -0.6)
        pc.rotation_euler = (0, 0, 0)
    c = S.extra["dig_hole"]["center"]
    for i, pc in enumerate(S.extra["dig_hole"]["pieces"]):
        h = Vector(pc["home"])
        if dig_hole <= 0:
            pc.location, pc.rotation_euler = h, (0, 0, 0)
            continue
        d = (h - Vector(c)).normalized() if (h - Vector(c)).length > 1e-4 else Vector((1, 0, 0))
        k = min(1.0, dig_hole)
        # 조각이 위로 튀었다가 구멍 밖 바닥에 떨어짐
        r = 0.25 + 0.12 * (i % 3)
        pc.location = (h.x + d.x * r * k, h.y + d.y * r * k, 0.18 * math.sin(math.pi * k) + 0.004 * k)
        pc.rotation_euler = (d.y * 1.2 * k, -d.x * 1.2 * k, 0.6 * k * (1 if i % 2 else -1))


def laptop(S, fog=0.0, mark=0.0, loc=None, turn=0.0, glow=1.0):
    """노트북을 커피 테이블 앞 가장자리에 표시. loc=(x,y,z) 바닥점 (기본: LAPTOP, 테이블 윗면+잡지)."""
    lp = S.extra["laptop"]
    S.show(lp, loc or (LAPTOP[0], LAPTOP[1], 0.432), (0, 0, turn))
    S.extra["laptop_fog"].outputs[0].default_value = fog
    S.extra["laptop_mark"].outputs[0].default_value = mark
    S.extra["laptop_glow"].energy = 5.0 * glow
    return lp


def cam_matrix(cam):
    q = (Vector(cam.target) - Vector(cam.loc)).to_track_quat("-Z", "Y")
    return q


def webcam_overlay(S, cam, on=True):
    """라이브캠 UI 를 cam 앞에 붙이고 cam 을 그대로 돌려준다."""
    if not on:
        return cam
    ov = S.extra["cam_overlay"]
    q = cam_matrix(cam)
    d = 0.06
    k = d * 18.0 / cam.lens
    S.show(ov, tuple(cam.loc), q.to_euler(), scale=k)
    S.extra["cam_overlay_plane"].location = (0, 0, -d / k)
    return cam


def dorothy(S):
    return S.extra["dorothy"]


def dorothy_face(S, t, cut=None, expr="neutral", lines_clock=None, blink_offset=1.3, dirt=0.0):
    """도로시 표정·깜빡임·립싱크(speaker 'dorothy' 대사가 cut.lines 에 있으면) + 흙 얼룩(0..1)."""
    rig = S.extra["dorothy"]
    amt = 0.0
    if cut is not None and lines_clock is not None:
        import engine as E
        amt = E.mouth(lines_clock, cut, "dorothy", t)
    try:
        A.set_expression_mix(rig, expr if isinstance(expr, dict) else {expr: 1.0})
    except Exception:
        pass
    A.adele_talk(rig, amt)
    A.blink(rig, 1.0 if ((t + blink_offset) % 4.3) < 0.11 else 0.0)
    for v in rig._dirt:
        v.outputs[0].default_value = dirt


def dust(S, key, center, t, t0, dur=1.2, spread=0.35, rise=0.25):
    """흙먼지 덩이 퍼짐 (t0 에 시작). 끝나면 바닥에 깔림(작은 덩이) / 큰 먼지는 사라짐."""
    root = S.extra[f"dust_{key}"]
    x = (t - t0) / dur
    if x < 0:
        return
    S.show(root, center)
    for ob in root.children:
        d = Vector(ob["dir"])
        s = ob["spd"]
        k = min(1.0, x)
        p = d * spread * s * (1 - (1 - k) ** 2)
        if ob["big"]:
            z = d.z * rise * s * (1 - (1 - k) ** 2)
            ob.location = (p.x, p.y, z)
            g = (1.0 + 2.2 * k) * max(0.0, 1.0 - max(0.0, x - 0.6) * 2.5)
            s0 = ob["s0"]
            ob.scale = (max(1e-4, s0[0] * g), max(1e-4, s0[1] * g), max(1e-4, s0[2] * g))
            ob.hide_render = g <= 0.02
        else:
            z = max(0.0, d.z * rise * 1.4 * s * math.sin(math.pi * min(1.0, k * 1.1)))
            ob.location = (p.x, p.y, z + 0.005)
            ob.hide_render = False


def dryer(S, door=0.0, spin=0.0, which=None):
    m = which or S.extra["dryer_hero"]
    m["hinge"].rotation_euler = (0, 0, -R(100) * door)
    m["drum"].rotation_euler = (0, spin, 0)


def washer(S, door=0.0):
    m = S.extra["washer_hero"]
    m["hinge"].rotation_euler = (0, 0, -R(100) * door)


def _crack(shards, center, amt, lift=0.05):
    cx, cy = center[0], center[1]
    for sh in shards:
        hx, hy, hz = sh["home"]
        dx, dy = sh["dir"]
        if amt <= 0:
            sh.location, sh.rotation_euler = (hx, hy, hz), (0, 0, 0)
        elif amt <= 1:
            sh.location = (hx, hy, lift * amt)            # 불룩
            sh.rotation_euler = (-dy * 0.15 * amt, dx * 0.15 * amt, 0)
        else:
            k = min(1.0, amt - 1)
            sh.location = (hx + dx * 0.16 * k, hy + dy * 0.16 * k, lift * (1 - k) + 0.09 * math.sin(math.pi * k) + 0.01 * k)
            sh.rotation_euler = (-dy * (0.15 + 1.0 * k), dx * (0.15 + 1.0 * k), 0.3 * k)


def laundry_hole(S, amt):
    """0=멀쩡한 타일, 0..1 불룩 솟음, 1..2 쩍 갈라져 파편이 바깥으로 젖혀짐(구멍 열림)."""
    h = S.extra["laun_hole"]
    _crack(h["shards"], None or (0, 0), amt)


def zoo_hole(S, amt):
    """펭귄사 바닥: 0=조약돌 평지(구멍 숨김), 0..1 조약돌 무더기 솟음, 1..2 무더기 흩어지고 구멍."""
    hole = S.extra["zoo_hole"]
    mound = S.extra["zoo_hole_parts"]["mound"]
    pit_vis = amt > 1.0
    for c in hole.children:
        if c is mound:
            continue
        c.hide_render = not pit_vis
    if amt <= 0:
        mound.location = (0, 0, -0.06)
        mound.scale = (1, 1, 0.3)
        for p_ in mound.children:
            p_.location = p_.get("home", p_.location)
    else:
        for p_ in mound.children:
            if "home" not in p_:
                p_["home"] = tuple(p_.location)
        k = min(1.0, amt)
        mound.location = (0, 0, -0.06 + 0.09 * k)
        mound.scale = (1, 1, 0.3 + 0.9 * k)
        s = max(0.0, amt - 1.0)
        for i, p_ in enumerate(mound.children):
            hx, hy, hz = p_["home"]
            r = math.hypot(hx, hy) + 1e-4
            push = 0.22 * min(1.0, s * 1.5)
            p_.location = (hx + hx / r * push, hy + hy / r * push, hz * (1 - min(1.0, s)))
