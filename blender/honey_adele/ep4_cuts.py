"""4화 — The One With the Heat Wave (폭염). 컷 정의 (engine.py 가 렌더).  대본: series/ep4.md (새 대본)

  작가 1 (이 파일): setup(S) + 공용 헬퍼 + 콜드오픈 c01~c03 (대본 컷 4 = 타이틀 카드, TITLE_AFTER="c03",
                    래리 협찬 V.O. 3줄은 c03 의 lines 에 c03.dur 보다 뒤 시각으로 넣어 타이틀 카드 위에 깔린다)
                    + 1막 c05~c11 (대본 컷 번호 = 컷 id).
  작가 2: ep4_part2.py 에 CUTS = [...] (범퍼 A c12 ~ 끝) 을 쓰면 이 파일 끝의 훅이 자동으로 붙인다.
          ep4_part2.py 에서는  `from ep4_cuts import *`  로 헬퍼를 가져다 쓴다 (헬퍼는 모두 훅보다 위에 정의됨).

  ★ 대사 타이밍은 Seq 로 만든다 (실제 wav 길이로 back-to-back 배치):
        q = Seq()                       # 컷 안 시간 0 에서 시작
        q.say("e4n014", gap=1.0)        # 직전 대사 끝(또는 시작점)에서 gap 초 뒤에 시작
        q.laugh("laugh", 1.6, after=0.6)  # 지금 시각(=펀치 끝)에 웃음 큐, 다음 대사는 after 초 뒤
        q.end(0.3)                      # 컷 길이 = 마지막 대사/웃음 + 0.3
        Cut(..., dur=q.dur, lines=q.lines, cues=q.cues)
     q["e4n014"] → (start, end)  (pose 함수에서 동작을 대사에 맞출 때)
     vdur("e4n014") → 실제 길이(초)

S.extra 내용 (setup 에서 1회 생성)                                         ※ 움직이는 소품은 모두 S._props 에
                                                                              등록돼 매 프레임 자동으로 숨겨진다
------------------------------------------------------------------------------------------------------
[거실(아파트) 추가물 — 상태는 매 포즈 첫 줄의 apt(S, ...) 가 정한다]
  ac_old        세트의 창문형 에어컨(ac_root). apt(S, ac="window"|"couch"|"floor"|"none") 또는
                ac_place(S, loc, rot) 로 직접 둔다. (창틀 구멍: x -1.46..-0.54, z 0.80..1.16, y 2.5..2.8)
  therm         벽 온도계 dict(root, needle) — 에어컨 창 오른쪽 벽 (-0.33, 2.49, 1.22). therm_set(S, degF)
  butter        카운터 위 버터 dict(root, block, puddle) — butter_set(S, melt 0..1)
  fridge_lamp   냉장고(세트) 안 조명 (POINT). apt(S, fridge_light=0..1)
  heat / cold   분위기 보조 조명 (heat: 주황 면광, cold: 푸른 면광). apt(S, heat=0..1, cold=0..1)
  hole          거실 바닥 구멍 (세트 make_floor_hole, 냉장고 앞 HOLE=(1.15,-0.95)).
                hole_set(S, "closed"|"open"|p 0..1(파편이 튀는 중)).
  ice           각얼음 8개 [ob]  (S.show 로 배치, 크기 4.5cm)
  ice_tray      얼음 틀 (각얼음 6칸)
  fog           냉기 카드 4장 [ob] — fog_set(S, t, origin, amt)
  milk, pickles, pizza, jar_fridge(=꿀단지)   냉장고 내용물. fridge_contents(S, "in"|"floor"|"none", keep_jar=True)
  bodega_bag    'BODEGA ICE' 얼음 봉투 (원점=손잡이 매듭) / trash_bag 쓰레기봉투 (원점=바닥)
  flipper_fake  냉장고 문틈으로 나오는 가짜 날개 (원점=어깨쪽 끝, -X 방향으로 뻗음)
  pebble_bribe  조약돌
  big_claws     허니의 10cm 앞발톱 5개 dict(root, claws) — claws_set(S, ext 0..1)
  dirt          흙 파편 16개 [ob] — dirt_spray(S, t, t0, t1, center)
  honey_drip    꿀 줄기 (원점=위 끝, -Z 로 흘러내림, 길이 0.12)
  ac_new        새 에어컨 (흰색, 'MAX' 다이얼) dict(root, dial)
  ac_sarko      사르코의 에어컨 (회갈색) + 전기 코드 dict(root, cord)
  sarko_hand / wrench
  icicles / frost_win   apt(S, frost=1)
  blanket / scarf / heater / honey_frost / frozen_brick / screw_N
  pipe_frost    라디에이터 밸브 배관 성에 슬리브 (컷 6) — S.show(E["pipe_frost"], PIPE_TOP, scale=(1,1,k))

[세트 F: 냉장고 내부 (치팅 세트, 원점 FX=(40,0,0))]  S.extra["fridge_int"] = dict(
      origin, shelf_z=0.50, back_pivot, screws, screw_home, bulb_light, bulb, needle, ...)
   fridge_int_set(S, light=0..1, back=0..1(뒤판 열림), needle=0..1, screws=0..3)
   내부: x -0.45..0.45, 뒤판 y=0.62, 바닥 z 0, 천장 z 1.35, 앞(-Y)이 열려 있음.
   아델 자리: S.place(S.adele, FX+0.05, 0.42, R(0)) + S.adele_body(tilt=R(88), lift=shelf_z+0.14) → 엎드림(머리 -Y)
   허니 얼굴: S.place(S.honey, FX, 1.05, 0, z=0.53)
   카메라:  wide  Cam((FX+0.0, -1.05, 0.78), (FX, 0.35, 0.66), 26) / adele Cam((FX-0.12, -0.55, 0.72), (FX+0.02, 0.3, 0.66), 40)

[세트 H: 지하 복도·계단·관리인 문 (원점 HX=(80,0,0))]  S.extra["hall"] — hall_set(S, bulge, hole, gap)
   (자세한 내용은 _build_hall 참고)

[거실 위치·카메라 공용 상수 (이 파일 위쪽)]
   ADELE_AC, AC_TOP, H_COUCH, ADELE_COUCH, COUCH_MASTER, COUCH_MED_H, COUCH_MED_A, HONEY_SEAT, ADELE_SEAT,
   COUCH_TWO7, COUCH_CU_H, COUCH_CU_A, RAD_A, RAD_MED, RAD_CU, FR_STAND, H_FRIDGE, KITCHEN, FRIDGE_TWO,
   LARRY_FR, LARRY_WIN, WIN_LARRY, FR_LARRY_TWO, DIG_WIDE, LARRY_LOOK
======================================================================================================
"""
import math
import os
import random
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, waddle, trot, hop, wobble, cl
import honey_biped as HB

R = math.radians
BIPED = True       # 허니 = 두발 리그 (honey_biped). 시트콤 연기: 서서 마주 보고 말하고, 제스처, 리액션.
EP = 4
TITLE = "The One With the Heat Wave"
TITLE_KO = "4화 · 폭염"
LINES = "/home/user/dejalal/build/ep4/lines.json"
NEED_LARRY = True
TITLE_AFTER = "c03"      # 콜드 오픈 마지막 컷 (대본 컷 4 = 타이틀 카드)

FX = 40.0          # 냉장고 내부 세트 원점 x
HX = 80.0          # 지하 복도 세트 원점 x
HOLE = (1.15, -0.95)
AC_HOME = (-1.0, 2.6, 0.805)
THERM = (-0.33, 2.49, 1.22)
BUTTER = (2.12, -0.33, 0.94)
COUCH_Z = 0.49
PILE = (1.25, 0.95)


def L(n, t):
    """대사 id 헬퍼: L(14, 0.3) → ("e4n014", 0.3)."""
    return (f"e4n{n:03d}", t)


# ====================================================================== 재질 도우미
def _pm(name, color, rough=0.5, trans=0.0, ior=1.45, alpha=1.0, emit=None, estr=0.0, coat=0.0, sss=0.0, metal=0.0):
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    vals = {"Base Color": (*color, 1), "Roughness": rough, "Transmission Weight": trans, "IOR": ior, "Alpha": alpha,
            "Coat Weight": coat, "Subsurface Weight": sss, "Metallic": metal}
    if emit is not None:
        vals["Emission Color"] = (*emit, 1)
        vals["Emission Strength"] = estr
    for k, v in vals.items():
        if k in b.inputs:
            try:
                b.inputs[k].default_value = v
            except Exception:
                pass
    return m


def _fog_mat(name="ep4_fog"):
    """가장자리가 부드럽게 사라지는 흰 김 카드 (평면 Generated 좌표 기준)."""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = "DISTANCE"
    vm.inputs[1].default_value = (0.5, 0.5, 0.5)
    nt.links.new(tc.outputs["Generated"], vm.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.5; mr.inputs["From Max"].default_value = 0.1
    nt.links.new(vm.outputs["Value"], mr.inputs["Value"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4.0; nz.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(mr.outputs["Result"], mul.inputs[0]); nt.links.new(nz.outputs["Fac"], mul.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeMath"); mul2.operation = "MULTIPLY"; mul2.inputs[1].default_value = 0.3
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.85, 0.92, 1.0, 1); em.inputs["Strength"].default_value = 0.25
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse"); dif.inputs["Color"].default_value = (0.9, 0.95, 1.0, 1)
    ad = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(dif.outputs[0], ad.inputs[1])
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul2.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(ad.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def _reg(S, key, ob):
    """움직이는 소품으로 등록 (엔진이 매 프레임 OFF 로 숨긴다)."""
    S._props[key] = ob
    ob.location = S.OFF
    return ob


# ====================================================================== setup
def setup(S):
    import bpy
    import animals as A
    import set_apartment as SA
    import props as P
    M = S.sd["mats"]
    E = S.extra
    O = S.sd["objects"]

    # ---------------- 거실 추가물
    E["ac_old"] = bpy.data.objects["ac_root"]
    E["ac_old_home"] = (tuple(E["ac_old"].location), tuple(E["ac_old"].rotation_euler))
    # 세트 냉장고 안 우유는 우리 소품으로 대체
    for nm in ("fr_milk",):
        ob = bpy.data.objects.get(nm)
        if ob:
            ob.hide_render = True

    # 온도계 (화씨 다이얼)
    face_m = _pm("therm_face", (0.92, 0.9, 0.84), 0.4)
    ink = _pm("therm_ink", (0.03, 0.03, 0.03), 0.5)
    red = _pm("therm_red", (0.75, 0.04, 0.03), 0.35)
    chrome = M["chrome"]
    tr = A.empty("ep4_therm", THERM)
    SA.cyl("therm_face", 0.105, 0.012, (0, -0.006, 0), face_m, 48, (R(90), 0, 0), tr)
    A.torus("therm_bezel", 0.106, 0.009, chrome, (0, -0.012, 0), tr, rot=(R(90), 0, 0))
    for v in range(0, 121, 10):
        a = R(-135 + 270 * v / 120)
        big = v % 20 == 0
        SA.box("therm_tick", (0.003, 0.002, 0.016 if big else 0.009), (0.088 * math.sin(a), -0.0125, 0.088 * math.cos(a)),
               red if v >= 90 else ink, rot=(0, a, 0), parent=tr)
        if big:
            SA.text("therm_num", str(v), 0.017, (0.066 * math.sin(a), -0.013, 0.066 * math.cos(a) - 0.002),
                    red if v >= 90 else ink, parent=tr, extrude=0.0003,
                    font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    SA.text("therm_unit", "°F", 0.026, (0, -0.013, -0.045), ink, parent=tr, extrude=0.0003,
            font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    nd = A.empty("therm_needle", (0, -0.017, 0), tr)
    SA.box("therm_needle_bar", (0.004, 0.002, 0.09), (0, 0, 0.032), red, parent=nd)
    A.sphere("therm_hub", 0.008, red, (0, -0.0185, 0), tr)
    E["therm"] = dict(root=tr, needle=nd)

    # 버터 (카운터)
    dish_m = M["mug"]
    butter_m = _pm("butter", (0.95, 0.78, 0.32), 0.35, sss=0.4)
    br = A.empty("ep4_butter", BUTTER, rot=(0, 0, R(90)))
    SA.box("butter_dish", (0.12, 0.22, 0.012), (0, 0, 0.006), dish_m, 0.004, 2, br)
    blk_root = A.empty("butter_block_root", (0, 0, 0.012), br)
    SA.box("butter_block", (0.055, 0.14, 0.05), (0, 0, 0.025), butter_m, 0.008, 3, blk_root, cuts=3, sag=0.0)
    pud = SA.cyl("butter_puddle", 0.06, 0.003, (0, 0, 0.0135), butter_m, 32, parent=br)
    E["butter"] = dict(root=br, block=blk_root, puddle=pud)

    # 조명 보조
    def light(name, kind, loc, energy, color, size=0.5, target=None):
        d = bpy.data.lights.new(name, kind)
        d.energy = energy; d.color = color
        if kind == "AREA":
            d.size = size
        else:
            d.shadow_soft_size = size
        o = A.link(bpy.data.objects.new(name, d))
        o.location = loc
        if target:
            from mathutils import Vector
            o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        o.visible_glossy = False
        return o
    E["fridge_lamp"] = light("ep4_fridge_lamp", "POINT", (2.25, -0.92, 1.25), 0.0, (0.85, 0.93, 1.0), 0.05)
    E["heat"] = light("ep4_heat", "AREA", (0.6, -1.8, 2.4), 0.0, (1.0, 0.5, 0.2), 2.5, (-0.3, 1.2, 0.4))
    E["cold"] = light("ep4_cold", "AREA", (-0.6, -1.6, 2.4), 0.0, (0.5, 0.7, 1.0), 2.5, (0.0, 1.2, 0.4))
    E["fridge_cold"] = light("ep4_fridge_cold", "AREA", (1.75, -0.95, 0.9), 0.0, (0.6, 0.8, 1.0), 0.6, (1.0, -0.95, 0.4))

    # 바닥 구멍 (냉장고 앞)
    pieces = SA.make_floor_hole(S.sd, (HOLE[0], HOLE[1], 0.0), radius=0.24, seed=4)
    rnd = random.Random(11)
    E["hole"] = dict(pieces=pieces, home=[(tuple(p.location), tuple(p.rotation_euler)) for p in pieces],
                     vel=[(rnd.uniform(-1.4, 1.4), rnd.uniform(-1.4, 0.6), rnd.uniform(1.6, 3.0), rnd.uniform(-12, 12),
                           rnd.uniform(-12, 12)) for _ in pieces],
                     rest=[(HOLE[0] + 0.38 * math.cos(a), HOLE[1] + 0.33 * math.sin(a), rnd.uniform(-1, 1)) for a in
                           [rnd.uniform(0, 2 * math.pi) for _ in pieces]])

    # 각얼음, 얼음 틀
    ice_m = _pm("ep4_ice", (0.92, 0.97, 1.0), 0.08, trans=1.0, ior=1.31)
    E["ice"] = []
    for i in range(8):
        c = SA.box(f"ice_cube{i}", (0.045, 0.045, 0.045), (0, 0, 0), ice_m, 0.008, 3)
        E["ice"].append(_reg(S, f"ice{i}", c))
    tray_m = _pm("ep4_tray", (0.8, 0.88, 0.95), 0.35, trans=0.4)
    tray = A.empty("ice_tray")
    SA.box("tray_base", (0.13, 0.28, 0.012), (0, 0, 0.006), tray_m, 0.004, 2, tray)
    for sx in (-1, 1):
        SA.box("tray_side", (0.006, 0.28, 0.035), (sx * 0.062, 0, 0.0175), tray_m, 0.002, 1, tray)
    for sy in (-1, 1):
        SA.box("tray_end", (0.13, 0.006, 0.035), (0, sy * 0.137, 0.0175), tray_m, 0.002, 1, tray)
    for k in range(6):
        SA.box("tray_cube", (0.05, 0.05, 0.03), ((k % 2 - 0.5) * 0.06, (k // 2 - 1) * 0.088, 0.027), ice_m, 0.006, 2, tray)
    E["ice_tray"] = _reg(S, "ice_tray", tray)
    E["frost_m"] = frost = _pm("ep4_frost", (0.86, 0.9, 0.95), 0.6, sss=0.3)
    # 냉장고 아래칸 냉동 바구니 (항상 그 자리)
    fb = A.empty("ep4_freezer_bin", (2.2, -0.92, 0.12))
    SA.box("bin_floor", (0.5, 0.66, 0.01), (0, 0, 0.005), frost, 0.0, 1, fb)
    for k in range(9):
        A.sphere("bin_ice", 0.03, ice_m, ((k % 3 - 1) * 0.12, (k // 3 - 1) * 0.15, 0.03), fb, scale=(1, 1, 0.8))
    E["puddle"] = _reg(S, "puddle", SA.cyl("ep4_puddle", 0.12, 0.002, (0, 0, 0),
                                           _pm("ep4_water", (0.3, 0.33, 0.36), 0.04, alpha=0.4, coat=1.0), 48))

    # 냉기 카드
    fm = _fog_mat()
    E["fog"] = []
    for i in range(4):
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
        me = bpy.data.meshes.new(f"fog{i}")
        bm.to_mesh(me); bm.free()
        ob = A.link(bpy.data.objects.new(f"ep4_fog{i}", me))
        ob.data.materials.append(fm)
        ob.visible_shadow = False
        E["fog"].append(_reg(S, f"fog{i}", ob))

    # 냉장고 내용물
    milk_m = _pm("ep4_milk", (0.9, 0.9, 0.88), 0.5)
    blue = _pm("ep4_milk_blue", (0.08, 0.2, 0.6), 0.5)
    mk = A.empty("ep4_milk")
    SA.box("milk_body", (0.08, 0.08, 0.19), (0, 0, 0.095), milk_m, 0.004, 2, mk)
    SA.box("milk_band", (0.082, 0.082, 0.05), (0, 0, 0.11), blue, 0.004, 2, mk)
    SA.box("milk_gable", (0.08, 0.056, 0.04), (0, 0, 0.205), milk_m, 0.003, 1, mk, rot=(R(45), 0, 0))
    E["milk"] = _reg(S, "milk", mk)
    pick = A.empty("ep4_pickles")
    gl = _pm("ep4_pickle_glass", (0.85, 0.95, 0.85), 0.05, trans=0.9)
    pg = _pm("ep4_pickle", (0.18, 0.3, 0.05), 0.45)
    SA.cyl("pickle_jar", 0.045, 0.15, (0, 0, 0.075), gl, 24, parent=pick, bev=0.006)
    SA.cyl("pickle_fill", 0.041, 0.12, (0, 0, 0.065), pg, 24, parent=pick)
    SA.cyl("pickle_lid", 0.046, 0.02, (0, 0, 0.158), _pm("ep4_lid_green", (0.1, 0.35, 0.08), 0.3, metal=0.6), 24, parent=pick)
    E["pickles"] = _reg(S, "pickles", pick)
    pz = A.empty("ep4_pizza")
    SA.box("pizza_box_ep4", (0.3, 0.3, 0.04), (0, 0, 0.02), M["cardboard"], 0.003, 1, pz)
    SA.text("pizza_txt", "PIZZA", 0.06, (0, 0, 0.041), _pm("ep4_red_ink", (0.6, 0.05, 0.03), 0.6), rot=(0, 0, 0), parent=pz,
            font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    E["pizza"] = _reg(S, "pizza", pz)
    E["jar_fridge"] = S.prop("honey_jar", key="jar_fridge", fill=0.8)

    # 래리 소품: BODEGA ICE 봉투 + 쓰레기봉투
    bag_m = _pm("ep4_bag", (0.85, 0.9, 0.95), 0.25, trans=0.6)
    bb = A.empty("ep4_bodega_bag")
    A.sphere("bag_body", 0.11, bag_m, (0, 0, -0.14), bb, scale=(1.0, 0.75, 1.25))
    for k in range(7):
        A.sphere("bag_ice", 0.026, ice_m, ((k % 3 - 1) * 0.05, ((k * 7) % 3 - 1) * 0.03, -0.2 + (k // 3) * 0.05), bb)
    A.sphere("bag_knot", 0.025, bag_m, (0, 0, 0.0), bb, scale=(1, 1, 1.4))
    lbl = _pm("ep4_bag_label", (0.05, 0.25, 0.75), 0.5)
    SA.text("bag_txt", "BODEGA", 0.042, (0, -0.084, -0.11), lbl, parent=bb, extrude=0.001,
            font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    SA.text("bag_txt2", "ICE", 0.07, (0, -0.084, -0.17), lbl, parent=bb, extrude=0.001,
            font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    E["bodega_bag"] = _reg(S, "bodega_bag", bb)
    trash_m = _pm("ep4_trash", (0.01, 0.01, 0.012), 0.2, coat=0.6)
    tb = A.empty("ep4_trash_bag")
    A.sphere("trash_body", 0.16, trash_m, (0, 0, 0.15), tb, scale=(1.0, 1.1, 0.95))
    A.sphere("trash_lump", 0.09, trash_m, (0.08, -0.06, 0.24), tb)
    A.cone("trash_twist", 0.04, 0.012, 0.1, trash_m, (0, 0.1, 0.3), tb, rot=(R(-40), 0, 0))
    E["trash_bag"] = _reg(S, "trash_bag", tb)

    # 가짜 날개 (냉장고 문틈)
    fl_m = bpy.data.materials.get("adelie_flipper") or _pm("ep4_flip", (0.01, 0.01, 0.015), 0.5)
    ff = A.empty("ep4_flipper_fake")
    A.sphere("ff_blade", 1.0, fl_m, (-0.11, 0, 0), ff, scale=(0.13, 0.014, 0.035))
    E["flipper_fake"] = _reg(S, "flipper_fake", ff)
    E["pebble_bribe"] = S.prop("pebble", key="pebble_bribe", seed=7, size=0.042)

    # 허니 큰 발톱
    claw_m = bpy.data.materials.get("claw") or _pm("ep4_claw", (0.66, 0.61, 0.52), 0.3)
    cr = A.empty("ep4_big_claws")
    claws = []
    for k in range(5):
        piv = A.empty("big_claw_piv", ((k - 2) * 0.02, 0, 0), cr, rot=(0, 0, R((k - 2) * -6)))
        A.claw_mesh("big_claw", 0.13, 0.0085, claw_m, piv, (0, 0, 0), a0=-8, a1=50)
        claws.append(piv)
    E["big_claws"] = dict(root=_reg(S, "big_claws", cr), claws=claws)

    # 흙 파편
    rd = random.Random(5)
    E["dirt"] = []
    for i in range(16):
        d = A.sphere(f"ep4_dirt{i}", rd.uniform(0.02, 0.045), M["dirt"], (0, 0, 0), scale=(1, 0.8, 0.7))
        E["dirt"].append(_reg(S, f"dirt{i}", d))
    hd = A.empty("ep4_honey_drip")
    A.cone("drip_cone", 0.006, 0.0025, 0.12, P.mat_honey_thin(), (0, 0, -0.06), hd)
    A.sphere("drip_bead", 0.005, P.mat_honey_thin(), (0, 0, -0.122), hd)
    E["honey_drip"] = _reg(S, "honey_drip", hd)

    # 새 에어컨 + 사르코 에어컨
    M2 = dict(M)
    M2["ac_plastic"] = _pm("ac_new_white", (0.86, 0.87, 0.86), 0.35, coat=0.3)
    new = SA._ac_unit(M2, 0, 0, 0)
    new.location = (0, 0, 0)
    dial = A.empty("ac_new_dial", (0.19, -0.33, 0.25), new)
    SA.cyl("ac_dial_knob", 0.03, 0.02, (0, 0, 0), M["plastic_black"], 24, (R(90), 0, 0), dial, bev=0.003)
    SA.box("ac_dial_mark", (0.006, 0.004, 0.022), (0, -0.012, 0.012), _pm("ep4_white", (0.95, 0.95, 0.95), 0.4), parent=dial)
    SA.text("ac_max", "MAX", 0.022, (0.235, -0.335, 0.215), _pm("ep4_red2", (0.8, 0.05, 0.03), 0.4), parent=new,
            extrude=0.0005, font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    SA.text("ac_brand", "ARCTIC KING", 0.022, (-0.07, -0.335, 0.33), M["chrome"], parent=new, extrude=0.0005,
            font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    E["ac_new"] = dict(root=_reg(S, "ac_new", new), dial=dial)
    M3 = dict(M)
    M3["ac_plastic"] = _pm("ac_sarko_grey", (0.38, 0.35, 0.3), 0.5)
    sk = SA._ac_unit(M3, 0, 0, 0)
    sk.location = (0, 0, 0)
    cord = SA.tube("ac_sarko_cord", [(0.2, 0.2, 0.06), (0.25, 0.45, 0.02), (0.1, 0.7, 0.0), (0.2, 0.95, 0.0)], 0.007,
                   M["plastic_black"])
    cord.parent = sk
    SA.box("ac_plug", (0.04, 0.03, 0.05), (0.2, 0.97, 0.02), M["plastic_black"], 0.004, 1, sk)
    E["ac_sarko"] = dict(root=_reg(S, "ac_sarko", sk), cord=cord)

    # 사르코의 손 + 렌치
    skin = _pm("ep4_sarko_skin", (0.55, 0.36, 0.26), 0.5, sss=0.25)
    sleeve = _pm("ep4_sleeve", (0.12, 0.16, 0.25), 0.8)
    hnd = A.empty("ep4_sarko_hand")
    A.sphere("palm", 0.045, skin, (0.05, 0, 0), hnd, scale=(1.2, 0.55, 1.0))
    for k in range(4):
        A.cone("finger", 0.012, 0.009, 0.075, skin, (0.12, 0, 0.03 - k * 0.02), hnd, rot=(0, R(90), 0))
    A.cone("thumb", 0.013, 0.01, 0.06, skin, (0.06, -0.035, 0.045), hnd, rot=(R(-40), R(50), 0))
    SA.cyl("sleeve", 0.05, 0.3, (-0.15, 0, 0), sleeve, 16, (0, R(90), 0), hnd)
    E["sarko_hand"] = _reg(S, "sarko_hand", hnd)
    wr = A.empty("ep4_wrench")
    SA.box("wrench_handle", (0.16, 0.012, 0.025), (0.08, 0, 0), M["chrome"], 0.004, 2, wr)
    A.torus("wrench_head", 0.022, 0.008, M["chrome"], (0.175, 0, 0), wr, rot=(R(90), 0, 0))
    E["wrench"] = _reg(S, "wrench", wr)

    # 태그: 고드름 + 서리 + 담요 + 목도리 + 히터 + 허니 서리
    ice2 = _pm("ep4_icicle", (0.88, 0.95, 1.0), 0.15, trans=0.8, ior=1.31)
    ic = A.empty("ep4_icicles", (S.AN["radiator"][0], S.AN["radiator"][1] - 0.06, 0.66))
    rr = random.Random(3)
    for k in range(14):
        h = rr.uniform(0.05, 0.16)
        A.cone("icicle", 0.012, 0.001, h, ice2, (-0.34 + k * 0.052, 0, -h / 2), ic, rot=(R(180), 0, 0))
    E["icicles"] = ic
    ic.location.z -= 50  # 기본 숨김 (apt 에서 제어)
    E["icicles_home"] = (S.AN["radiator"][0], S.AN["radiator"][1] - 0.06, 0.66)
    E["frost_win"] = []
    for cx in (1.15, -1.0):
        fw = SA.box("frost_win", (0.9, 0.01, 1.5), (cx, 2.47, 1.56), frost)
        fw.location.z -= 50
        E["frost_win"].append(fw)
    blk = _pm("ep4_blanket", (0.45, 0.12, 0.1), 0.9, sss=0.05)
    bl = A.empty("ep4_blanket")
    A.sphere("blanket_body", 1.0, blk, (0, 0, 0.2), bl, scale=(0.2, 0.42, 0.13))
    A.sphere("blanket_fold", 1.0, blk, (0, -0.33, 0.25), bl, scale=(0.18, 0.1, 0.12))
    E["blanket"] = _reg(S, "blanket", bl)
    scm = _pm("ep4_scarf", (0.7, 0.08, 0.06), 0.9)
    sc = A.empty("ep4_scarf")
    A.torus("scarf_ring", 0.055, 0.025, scm, (0, 0, 0), sc, rot=(R(80), 0, 0))
    SA.box("scarf_tail", (0.05, 0.015, 0.16), (0.03, -0.06, -0.08), scm, 0.006, 2, sc, rot=(0, R(10), 0))
    E["scarf"] = _reg(S, "scarf", sc)
    ht = A.empty("ep4_heater")
    hb = _pm("ep4_heater_body", (0.75, 0.72, 0.68), 0.4)
    coil = _pm("ep4_coil", (0.2, 0.02, 0.0), 0.4, emit=(1.0, 0.25, 0.05), estr=8.0)
    SA.box("heater_body", (0.18, 0.1, 0.22), (0, 0, 0.11), hb, 0.012, 3, ht)
    SA.box("heater_grill", (0.15, 0.01, 0.16), (0, -0.05, 0.12), M["chrome"], 0.002, 1, ht)
    for k in range(4):
        SA.box("heater_coil", (0.13, 0.008, 0.01), (0, -0.045, 0.06 + k * 0.04), coil, 0.0, 1, ht)
    lh = bpy.data.lights.new("ep4_heater_glow", "POINT"); lh.energy = 3.0; lh.color = (1.0, 0.4, 0.15); lh.shadow_soft_size = 0.05
    lo = A.link(bpy.data.objects.new("ep4_heater_glow", lh)); lo.parent = ht; lo.location = (0, -0.12, 0.12)
    E["heater"] = _reg(S, "heater", ht)
    hf = A.empty("ep4_honey_frost")
    for sx in (-1, 1):
        for k in range(3):
            A.cone("whisker_icicle", 0.0025, 0.0004, 0.025, ice2, (sx * (0.025 + 0.008 * k), -0.15, -0.035), hf, rot=(R(180), 0, 0))
    E["honey_frost"] = _reg(S, "honey_frost", hf)
    brick_m = _pm("ep4_frozen_honey", (0.85, 0.45, 0.06), 0.25, trans=0.5, sss=0.3)
    fbk = SA.box("ep4_frozen_brick", (0.08, 0.06, 0.05), (0, 0, 0), brick_m, 0.006, 2)
    fbk.data.materials.append(frost)
    E["frozen_brick"] = _reg(S, "frozen_brick", fbk)
    for i in range(3):
        sw = SA.cyl(f"ep4_screw{i}", 0.006, 0.02, (0, 0, 0), M["chrome"], 12, bev=0.001)
        E[f"screw_{i}"] = _reg(S, f"screw_{i}", sw)

    # 배관 성에 슬리브 (컷 6: 오른쪽 구석 입상관을 감싸며 위로 자라남, 원점=아래 끝)
    pf = A.empty("ep4_pipe_frost")
    SA.cyl("pipe_frost_body", 0.034, 0.7, (0, 0, 0.35), frost, 20, parent=pf)
    rf = random.Random(17)
    for k in range(9):
        A.sphere("pipe_frost_lump", rf.uniform(0.012, 0.022), frost,
                 (0.03 * math.cos(k * 2.1), 0.03 * math.sin(k * 2.1), rf.uniform(0.05, 0.68)), pf, scale=(1, 1, 1.6))
    E["pipe_frost"] = _reg(S, "pipe_frost", pf)

    _build_fridge_int(S)
    _build_hall(S)
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and ob.name.startswith(("ep4_", "fi_", "h_")):
            ob.visible_camera = False
            ob.visible_glossy = False


def _build_fridge_int(S):
    import bpy
    import animals as A
    import set_apartment as SA
    M = S.sd["mats"]
    liner = _pm("ep4_liner", (0.9, 0.91, 0.88), 0.3)
    frost = S.extra["frost_m"]
    root = A.empty("fridge_int_root", (FX, 0, 0))
    W, D, H = 0.9, 0.62, 1.35
    SA.box("fi_floor", (W, D, 0.04), (0, D / 2, -0.02), liner, 0.0, 1, root)
    SA.box("fi_top", (W, D, 0.04), (0, D / 2, H + 0.02), liner, 0.0, 1, root)
    for sx in (-1, 1):
        SA.box("fi_side", (0.04, D, H), (sx * (W / 2 + 0.02), D / 2, H / 2), liner, 0.0, 1, root)
        # 선반 받침 레일
        for z in (0.48, 0.95):
            SA.box("fi_rail", (0.02, D - 0.05, 0.015), (sx * (W / 2 - 0.01), D / 2, z), liner, 0.003, 1, root)
    # 바깥 껍데기 (빛 차단)
    SA.box("fi_shell", (W + 0.4, 0.05, H + 0.4), (0, D + 0.55, H / 2), M["fridge_paint"], 0.0, 1, root)
    # 문 테두리 고무 패킹 (앞면)
    gask = _pm("ep4_gasket", (0.75, 0.76, 0.74), 0.5)
    for sx in (-1, 1):
        SA.box("fi_gasket", (0.05, 0.04, H + 0.1), (sx * (W / 2 + 0.06), -0.02, H / 2), gask, 0.015, 3, root)
        SA.box("fi_shell_side", (0.12, 0.08, H + 0.2), (sx * (W / 2 + 0.15), 0.0, H / 2), M["fridge_paint"], 0.02, 2, root)
    for z in (-0.04, H + 0.04):
        SA.box("fi_gasket", (W + 0.17, 0.04, 0.05), (0, -0.02, z), gask, 0.015, 3, root)
    # 유리 선반 (아델) + 윗선반
    shelf_z = 0.50
    SA.box("fi_shelf", (W - 0.02, D - 0.04, 0.012), (0, D / 2, shelf_z - 0.006), M["glass"], 0.0, 1, root)
    SA.box("fi_shelf_trim", (W - 0.02, 0.02, 0.02), (0, 0.02, shelf_z - 0.008), M["chrome"], 0.003, 1, root)
    SA.box("fi_shelf2", (W - 0.02, D - 0.04, 0.012), (0, D / 2, 0.97), M["glass"], 0.0, 1, root)
    SA.box("fi_shelf2_trim", (W - 0.02, 0.02, 0.02), (0, 0.02, 0.965), M["chrome"], 0.003, 1, root)
    # 서리 덩어리 (윗칸/바닥)
    rr = random.Random(9)
    for k in range(10):
        A.sphere("fi_frost", rr.uniform(0.03, 0.07), frost, (rr.uniform(-0.4, 0.4), rr.uniform(0.3, 0.6), H - 0.01), root,
                 scale=(1.6, 1.0, 0.35))
    # 아래칸 채소통 (반투명)
    crisp = _pm("ep4_crisper", (0.8, 0.9, 0.95), 0.2, trans=0.6)
    SA.box("fi_crisper", (W - 0.04, D - 0.06, 0.3), (0, D / 2 + 0.01, 0.17), crisp, 0.01, 2, root)
    # 뒤판 (피벗 = 아래 모서리), 나사 3개, 구멍 뒤 흙굴
    bp = A.empty("fi_back_pivot", (0, D, 0.52), root)
    SA.box("fi_back", (W - 0.02, 0.02, 0.5), (0, -0.01, 0.25), liner, 0.004, 2, bp)
    screws, homes = [], []
    for k, (x, z) in enumerate(((-0.3, 0.45), (0.3, 0.45), (0.0, 0.08))):
        s = SA.cyl("fi_screw", 0.008, 0.006, (x, -0.022, z), M["chrome"], 12, (R(90), 0, 0), bp, bev=0.001)
        screws.append(s)
        homes.append((FX + x, D - 0.03, 0.52 + z))
    SA.box("fi_back_low", (W, 0.02, 0.52), (0, D + 0.01, 0.26), liner, 0.0, 1, root)
    SA.box("fi_back_high", (W, 0.02, H - 1.02), (0, D + 0.01, 1.02 + (H - 1.02) / 2), liner, 0.0, 1, root)
    dirt = S.sd["mats"]["dirt"]
    SA.box("fi_tunnel_floor", (W, 0.8, 0.05), (0, D + 0.4, 0.5), dirt, 0.0, 1, root)
    SA.box("fi_tunnel_top", (W, 0.8, 0.05), (0, D + 0.4, 1.05), dirt, 0.0, 1, root)
    for sx in (-1, 1):
        SA.box("fi_tunnel_side", (0.05, 0.8, 0.6), (sx * W / 2, D + 0.4, 0.78), dirt, 0.0, 1, root)
    SA.box("fi_tunnel_end", (W, 0.05, 0.6), (0, D + 0.8, 0.78), dirt, 0.0, 1, root)
    # 전구 + 빛
    bulb_m = _pm("ep4_fbulb", (1, 1, 1), 0.2, emit=(1.0, 0.9, 0.65), estr=12.0)
    bulb = A.sphere("fi_bulb", 0.03, bulb_m, (W / 2 - 0.08, 0.2, H - 0.06), root, scale=(1, 1, 1.3))
    SA.box("fi_bulb_cover", (0.12, 0.1, 0.03), (W / 2 - 0.08, 0.2, H - 0.015), _pm("ep4_cover", (0.9, 0.9, 0.85), 0.3, trans=0.5), 0.01, 2, root)
    bl = bpy.data.lights.new("fi_bulb_light", "POINT")
    bl.energy = 18.0; bl.color = (1.0, 0.86, 0.6); bl.shadow_soft_size = 0.04
    blo = A.link(bpy.data.objects.new("fi_bulb_light", bl)); blo.location = (FX + W / 2 - 0.08, 0.2, H - 0.12)
    fill = bpy.data.lights.new("fi_fill", "AREA")
    fill.energy = 6.0; fill.color = (0.9, 0.95, 1.0); fill.size = 0.8
    flo = A.link(bpy.data.objects.new("fi_fill", fill)); flo.location = (FX, -1.0, 0.9)
    from mathutils import Vector
    flo.rotation_euler = (Vector((FX, 0.4, 0.6)) - Vector(flo.location)).to_track_quat("-Z", "Y").to_euler()
    flo.visible_glossy = False
    # 바늘 온도계 (오른쪽 벽)
    tm = A.empty("fi_therm", (W / 2 - 0.005, 0.25, 0.98 + 0.12), root, rot=(0, 0, R(90)))
    SA.cyl("fi_therm_face", 0.05, 0.008, (0, 0, 0), _pm("ep4_fi_face", (0.95, 0.95, 0.92), 0.4), 32, (R(90), 0, 0), tm)
    A.torus("fi_therm_rim", 0.05, 0.005, M["chrome"], (0, -0.005, 0), tm, rot=(R(90), 0, 0))
    blue = _pm("ep4_blue", (0.05, 0.2, 0.8), 0.4); redm = _pm("ep4_red3", (0.8, 0.05, 0.03), 0.4)
    for k in range(9):
        a = R(-120 + 240 * k / 8)
        SA.box("fi_tick", (0.003, 0.002, 0.012), (0.04 * math.sin(a), -0.006, 0.04 * math.cos(a)), blue if k < 4 else redm,
               rot=(0, a, 0), parent=tm)
    SA.text("fi_therm_txt", "COLD   WARM", 0.009, (0, -0.006, -0.022), _pm("ep4_ink2", (0.05, 0.05, 0.05), 0.5), parent=tm,
            extrude=0.0002, font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    nd = A.empty("fi_needle", (0, -0.009, 0), tm)
    SA.box("fi_needle_bar", (0.003, 0.002, 0.04), (0, 0, 0.016), redm, parent=nd)
    S.extra["fridge_int"] = dict(origin=(FX, 0, 0), shelf_z=shelf_z, back_pivot=bp, screws=screws, screw_home=homes,
                                 bulb_light=blo, bulb=bulb, bulb_mat=bulb_m, fill=flo, needle=nd)


def _build_hall(S):
    import bpy
    import animals as A
    import set_apartment as SA
    from mathutils import Vector
    M = S.sd["mats"]
    conc = M["concrete"]
    wall = _pm("ep4_basement_wall", (0.45, 0.48, 0.38), 0.85)
    root = A.empty("hall_root", (HX, 0, 0))
    SA.box("h_floor", (5.4, 4.6, 0.1), (0, 0.0, -0.05), conc, 0.0, 1, root)
    SA.box("h_back", (5.4, 0.1, 3.0), (0, 1.65, 1.5), wall, 0.0, 1, root)
    SA.box("h_left", (0.1, 4.6, 3.0), (-2.7, 0, 1.5), wall, 0.0, 1, root)
    SA.box("h_right", (0.1, 4.6, 3.0), (2.0, 0, 1.5), wall, 0.0, 1, root)
    SA.box("h_ceil", (5.4, 4.6, 0.1), (0, 0, 3.05), wall, 0.0, 1, root)
    SA.box("h_base", (4.6, 0.03, 0.12), (-0.35, 1.585, 0.06), M["trim"], 0.004, 1, root)
    # 천장 배관
    for k, z in enumerate((2.75, 2.88)):
        SA.cyl("h_pipe", 0.04 - 0.01 * k, 4.6, (-0.3, 1.35 - 0.15 * k, z), M["radiator"], 16, (0, R(90), 0), root)
    # 관리인 문
    dx, dw, dh = 0.45, 0.9, 2.0
    door_m = _pm("ep4_super_door", (0.22, 0.26, 0.22), 0.45, metal=0.3)
    SA.box("h_door", (dw, 0.05, dh - 0.04), (dx, 1.575, 0.04 + (dh - 0.04) / 2), door_m, 0.006, 2, root)
    for sx in (-1, 1):
        SA.box("h_door_frame", (0.06, 0.08, dh + 0.06), (dx + sx * (dw / 2 + 0.03), 1.58, (dh + 0.06) / 2), M["trim"], 0.006, 2, root)
    SA.box("h_door_head", (dw + 0.12, 0.08, 0.06), (dx, 1.58, dh + 0.03), M["trim"], 0.006, 2, root)
    A.sphere("h_knob", 0.03, M["brass"], (dx + 0.33, 1.53, 0.95), root)
    plate = _pm("ep4_plate", (0.75, 0.6, 0.25), 0.3, metal=0.8)
    SA.box("h_plate", (0.36, 0.01, 0.16), (dx, 1.545, 1.55), plate, 0.004, 2, root)
    ink = _pm("ep4_plate_ink", (0.02, 0.02, 0.02), 0.5)
    SA.text("h_plate_en", "SUPER", 0.05, (dx, 1.538, 1.575), ink, parent=root, extrude=0.0005,
            font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    SA.text("h_plate_ko", "관리인", 0.04, (dx, 1.538, 1.515), ink, parent=root, extrude=0.0005,
            font="/usr/share/fonts/truetype/nanum/NanumSquareB.ttf")
    SA.box("h_sign", (0.42, 0.005, 0.2), (dx, 1.548, 1.2), _pm("ep4_paper_sign", (0.92, 0.9, 0.8), 0.7), 0.0, 1, root)
    SA.text("h_sign_txt", "NO NOISE\nMONDAY", 0.045, (dx, 1.544, 1.2), _pm("ep4_marker", (0.6, 0.04, 0.03), 0.6),
            parent=root, extrude=0.0002, font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    # 문 뒤: 찬 빛
    gl = bpy.data.lights.new("h_gap_light", "AREA"); gl.energy = 30.0; gl.color = (0.55, 0.75, 1.0); gl.size = 0.8
    glo = A.link(bpy.data.objects.new("h_gap_light", gl)); glo.location = (HX + dx, 1.85, 0.08)
    glo.rotation_euler = (Vector((HX + dx, 0.5, 0.0)) - Vector(glo.location)).to_track_quat("-Z", "Y").to_euler()
    SA.box("h_room_floor", (1.2, 0.6, 0.02), (dx, 1.95, 0.0), conc, 0.0, 1, root)
    SA.box("h_room_back", (1.2, 0.05, 0.4), (dx, 2.3, 0.2), wall, 0.0, 1, root)
    # 계단 (왼쪽, 위 x -2.6 z 2.0 → 아래 x -0.75 z 0)
    stair_w = _pm("ep4_stair", (0.25, 0.14, 0.07), 0.5)
    n, rise, run = 11, 2.0 / 11, 1.75 / 11
    for k in range(n):
        x0 = -0.75 - (k + 1) * run
        z = (k + 1) * rise
        SA.box("h_tread", (run + 0.02, 0.6, 0.035), (x0 + run / 2, 1.25, z), stair_w, 0.004, 1, root)
        SA.box("h_riser", (0.02, 0.6, rise), (x0 + run, 1.25, z - rise / 2), M["trim"], 0.0, 1, root)
        SA.box("h_fill", (run, 0.6, z - 0.02), (x0 + run / 2, 1.25, (z - 0.02) / 2), wall, 0.0, 1, root)
    # 난간: 기둥 + 손잡이
    rail = [(-2.65, 0.9, 2.0 + 0.85), (-0.85, 0.9, 0.0 + 0.95)]
    SA.tube("h_handrail", [(-2.65, 0.9, 2.85), (-0.85, 0.9, 0.95), (-0.62, 0.9, 0.95)], 0.028, stair_w).parent = root
    for k in range(12):
        f = k / 11
        x = lerp(-2.6, -0.88, f)
        zt = lerp(2.0, 0.0, f) + 0.02
        zr = lerp(2.85, 0.95, (x + 2.65) / 1.8)
        SA.box("h_baluster", (0.02, 0.02, zr - zt), (x, 0.9, (zr + zt) / 2), M["iron"], 0.0, 1, root)
    SA.box("h_newel", (0.08, 0.08, 1.05), (-0.62, 0.9, 0.525), stair_w, 0.008, 2, root)
    A.sphere("h_newel_cap", 0.055, stair_w, (-0.62, 0.9, 1.07), root, scale=(1, 1, 0.7))
    # 조명: 알전구 + 형광등 필
    bm = _pm("ep4_hbulb", (1, 1, 1), 0.2, emit=(1.0, 0.78, 0.45), estr=25.0)
    SA.cyl("h_cord", 0.004, 0.5, (0.0, 0.6, 2.75), M["plastic_black"], 8, parent=root)
    A.sphere("h_bulb", 0.035, bm, (0.0, 0.6, 2.47), root, scale=(1, 1, 1.3))
    bl = bpy.data.lights.new("h_bulb_light", "POINT"); bl.energy = 60.0; bl.color = (1.0, 0.75, 0.45); bl.shadow_soft_size = 0.05
    blo = A.link(bpy.data.objects.new("h_bulb_light", bl)); blo.location = (HX, 0.6, 2.4)
    fl = bpy.data.lights.new("h_fill", "AREA"); fl.energy = 120.0; fl.color = (0.95, 0.92, 0.85); fl.size = 2.5
    flo = A.link(bpy.data.objects.new("h_fill", fl)); flo.location = (HX - 0.4, -2.0, 2.4)
    flo.rotation_euler = (Vector((HX - 0.4, 1.0, 0.5)) - Vector(flo.location)).to_track_quat("-Z", "Y").to_euler()
    flo.visible_glossy = False
    # 바닥 불룩 + 구멍 + 조각
    spot = (0.0, 1.0)
    bulge = A.sphere("h_bulge", 1.0, conc, (spot[0], spot[1], 0.0), None, scale=(0.3, 0.25, 0.14))
    hole_m = _pm("ep4_hole_dark", (0.03, 0.02, 0.015), 0.9)
    hole = SA.cyl("h_hole", 0.26, 0.004, (0, 0, 0), hole_m, 32)
    A.torus("h_hole_rim", 0.27, 0.04, M["dirt"], (0, 0, 0.0), hole, scale=(1, 1, 0.5))
    chunks = []
    rr = random.Random(21)
    for k in range(10):
        c = SA.box(f"h_chunk{k}", (rr.uniform(0.06, 0.13), rr.uniform(0.05, 0.1), 0.05), (0, 0, 0), conc, 0.01, 2)
        chunks.append(_reg(S, f"h_chunk{k}", c))
    S.extra["hall"] = dict(origin=(HX, 0, 0), door_x=dx, door_y=1.55, gap_light=glo, bulb_light=blo, fill=flo,
                           rail=[(HX + p[0], p[1], p[2]) for p in rail], rail_end=(HX - 0.62, 0.9, 0.95),
                           floor_spot=(HX + spot[0], spot[1], 0.0),
                           bulge=_reg(S, "h_bulge", bulge), hole=_reg(S, "h_hole", hole), chunks=chunks,
                           chunk_vel=[(rr.uniform(-1.6, 1.6), rr.uniform(-1.8, 0.4), rr.uniform(1.5, 3.0), rr.uniform(-9, 9))
                                      for _ in range(10)])


# ====================================================================== 상태 헬퍼
def ac_place(S, loc, rot=(0, 0, 0)):
    a = S.extra["ac_old"]
    a.location = loc
    a.rotation_euler = rot


def therm_set(S, degf=101.0, jitter=0.0):
    S.extra["therm"]["needle"].rotation_euler = (0, R(-135 + 270 * degf / 120) + jitter, 0)


def butter_set(S, melt=0.0):
    b = S.extra["butter"]
    m = cl(melt)
    b["block"].scale = (1 + 0.6 * m, 1 + 0.25 * m, max(0.25, 1 - 0.7 * m))
    b["block"].rotation_euler = (R(6) * m, 0, 0)
    pr = 0.3 + 1.2 * m
    b["puddle"].scale = (pr, pr * 1.6, 1)


def hole_set(S, state="closed"):
    """'closed' | 'open' | float p(0..1): 마루 조각이 튀어 오르는 중 → 1 이면 흩어진 채 정지."""
    h = S.extra["hole"]
    for i, (pc, (loc, rot)) in enumerate(zip(h["pieces"], h["home"])):
        if state == "closed":
            pc.location, pc.rotation_euler = loc, rot
            continue
        p = 1.0 if state == "open" else cl(float(state))
        vx, vy, vz, rx, ry = h["vel"][i]
        tt = p * 0.55
        rx0, ry0, rz0 = h["rest"][i]
        z = loc[2] + vz * tt - 4.9 * tt * tt
        if p >= 1.0 or z < 0.012:
            # 착지: 구멍 둘레에 흩어짐
            pc.location = (rx0, ry0, 0.012)
            pc.rotation_euler = (R(4), 0, rz0)
        else:
            pc.location = (lerp(loc[0], rx0, p), lerp(loc[1], ry0, p), z)
            pc.rotation_euler = (rot[0] + rx * tt, rot[1] + ry * tt, rot[2])


def fridge_contents(S, mode="in", keep_jar=True):
    E = S.extra
    if mode == "in":
        S.show(E["milk"], (2.15, -1.12, 0.556), (0, 0, R(10)))
        S.show(E["pickles"], (2.3, -0.75, 0.556))
        S.show(E["pizza"], (2.15, -0.9, 0.926), (0, 0, R(5)))
    elif mode == "floor":
        S.show(E["milk"], (0.75, -1.55, 0.04), (R(90), 0, R(30)))
        S.show(E["pickles"], (0.55, -1.05, 0.045), (R(90), 0, R(-60)))
        S.show(E["pizza"], (0.95, -0.4, 0.0), (0, 0, R(-25)))
    if keep_jar and mode != "none":
        S.show(E["jar_fridge"], (2.3, -1.05, 0.556), scale=1.6)


def fog_set(S, t, origin=(1.85, -0.92, 0.9), amt=1.0, spread=1.0):
    """냉장고 문에서 흘러내리는 냉기 김 (카드 4장, 시간에 따라 아래·바깥으로 흐름)."""
    if amt <= 0:
        return
    ox, oy, oz = origin
    for i, f in enumerate(S.extra["fog"]):
        ph = ((t * 0.35 + i * 0.25) % 1.0)
        x = ox - 0.15 - 0.55 * ph * spread
        z = max(0.08, oz - 0.75 * ph)
        y = oy + (i - 1.5) * 0.18
        s = (0.6 + 0.9 * ph) * amt
        S.show(f, (x, y, z), (R(90), 0, R(90) + R(20) * (i - 1.5)), scale=(s, s * 0.7, 1))


def claws_set(S, ext=1.0):
    for k, piv in enumerate(S.extra["big_claws"]["claws"]):
        e = cl(ext * 1.15 - 0.03 * k)
        piv.scale = (max(0.05, e), max(0.05, e), max(0.05, e))


def dirt_spray(S, t, t0, t1, center, up=1.0, back_dir=(0.0, -1.0)):
    """흙 파편 분출 (t0..t1 동안 연속 발사, 포물선). center=(x,y,z)."""
    if not (t0 <= t <= t1 + 0.7):
        return
    for i, d in enumerate(S.extra["dirt"]):
        period = 0.45
        tl = (t - t0 - i * period / 16)
        if tl < 0:
            continue
        k = int(tl // period)
        launch = t0 + i * period / 16 + k * period
        if launch > t1:
            launch = t0 + i * period / 16 + (int((t1 - t0 - i * period / 16) // period)) * period
        u = t - launch
        if u < 0 or u > 0.65:
            continue
        rr = random.Random(i * 31 + k)
        a = rr.uniform(-0.9, 0.9)
        sp = rr.uniform(0.8, 1.6)
        vx = back_dir[0] * sp + math.cos(a + math.pi / 2) * 0.5
        vy = back_dir[1] * sp + math.sin(a + math.pi / 2) * 0.2
        vz = rr.uniform(1.8, 2.8) * up
        z = center[2] + vz * u - 4.9 * u * u
        if z < 0.0:
            continue
        S.show(d, (center[0] + vx * u, center[1] + vy * u, z), (u * 7, u * 5, 0))


def apt(S, ac="floor", fridge="in", hole="closed", heat=1.0, cold=0.0, frost=0.0, fridge_light=0.0, butter=0.55,
        therm=101.0):
    """거실 상태 초기화 — 모든 거실 컷 pose 의 첫 줄에서 부른다.
    ac: 'window'(창틀에 끼움) | 'couch'(컷3 추락 후 소파 위) | 'floor'(소파 옆 바닥) | 'none'
    fridge: 'in' | 'floor' | 'none' (냉장고 내용물),  hole: hole_set 인자,  heat/cold/frost: 분위기."""
    E = S.extra
    if ac == "window":
        ac_place(S, *E["ac_old_home"])
    elif ac == "couch":
        ac_place(S, (-0.82, 1.98, 0.555), (R(-14), R(5), R(12)))
    elif ac == "floor":
        ac_place(S, (0.32, 1.72, 0.0), (0, 0, R(28)))
    else:
        ac_place(S, S.OFF)
    fridge_contents(S, fridge)
    hole_set(S, hole)
    E["heat"].data.energy = 90.0 * heat
    E["cold"].data.energy = 110.0 * cold
    E["fridge_lamp"].data.energy = 14.0 * fridge_light
    E["fridge_cold"].data.energy = 25.0 * fridge_light
    butter_set(S, butter)
    therm_set(S, therm)
    ic = E["icicles"]
    hx, hy, hz = E["icicles_home"]
    ic.location = (hx, hy, hz if frost > 0.5 else hz - 50)
    for fw in E["frost_win"]:
        fw.location.z = 1.56 if frost > 0.5 else -48.0


def fridge_int_set(S, light=1.0, back=0.0, needle=0.0, screws=0):
    F = S.extra["fridge_int"]
    F["bulb_light"].data.energy = 18.0 * light
    F["fill"].data.energy = 6.0 * light
    em = F["bulb_mat"].node_tree.nodes["Principled BSDF"]
    em.inputs["Emission Strength"].default_value = 12.0 * light
    F["back_pivot"].rotation_euler = (R(-95) * ease(back), 0, 0)
    F["needle"].rotation_euler = (0, R(-110 + 220 * cl(needle)), 0)
    for k, s in enumerate(F["screws"]):
        s.scale = (0.001,) * 3 if k < screws else (1, 1, 1)


def hall_set(S, bulge=0.0, hole=False, gap=1.0):
    H = S.extra["hall"]
    fx, fy, _ = H["floor_spot"]
    H["gap_light"].data.energy = 30.0 * gap
    if bulge > 0:
        S.show(H["bulge"], (fx, fy, -0.12 + 0.12 * bulge), scale=(0.3, 0.25, 0.14 * (0.2 + 0.8 * bulge)))
    if hole is not False:
        p = 1.0 if hole is True else cl(float(hole))
        S.show(H["hole"], (fx, fy, 0.002))
        for k, c in enumerate(H["chunks"]):
            vx, vy, vz, rz = H["chunk_vel"][k]
            tt = p * 0.6
            z = vz * tt - 4.9 * tt * tt
            if z < 0.02 or p >= 1:
                ang = k * 0.63
                S.show(c, (fx + 0.45 * math.cos(ang) + 0.1 * vx, fy + 0.35 * math.sin(ang) + 0.05 * vy, 0.025), (0, 0, rz))
            else:
                S.show(c, (fx + vx * tt, fy + vy * tt, z), (tt * 8, tt * 5, rz))


# ====================================================================== 연기 헬퍼
def spans(cut_lines, durs, who):
    return [(t0, t0 + durs.get(lid, 1.5)) for lid, t0 in cut_lines]


def pant(S, t, speaking=(), amt=0.45, hz=4.5):
    """아델 헐떡임: 말하지 않는 동안 부리를 빠르게 여닫는다."""
    for a, b in speaking:
        if a - 0.05 <= t <= b:
            return
    S.talk_override(S.adele, amt * (0.5 + 0.5 * abs(math.sin(t * math.pi * hz))))


def wings(S, l=60.0, r=None, fwd=0.0, fwd_r=None):
    """날개 벌리기: l/r = 바깥으로 들어올린 각도(도), fwd = 앞으로 내민 각도."""
    a = S.adele
    r = l if r is None else r
    fwd_r = fwd if fwd_r is None else fwd_r
    a.flip_l.rotation_euler = (R(-fwd), R(l), 0)
    a.flip_r.rotation_euler = (R(-fwd_r), R(-r), 0)


def flap(S, t, hz=6.0, base=55.0, amp=40.0):
    v = base + amp * math.sin(t * 2 * math.pi * hz)
    wings(S, v, v)


def honey_head(S, yaw=0.0, pitch=0.0, roll=0.0):
    """허니 고개 (두발 리그): yaw +=리그 오른쪽, pitch +=숙임(옛 네발 규약 유지), roll. 기본 주둥이 들림 포함."""
    HB.head(S.honey, turn=yaw, up=-pitch, roll=roll)


def adele_head(S, yaw=0.0, pitch=0.0, roll=0.0):
    S.adele.head.rotation_euler = (R(pitch), R(roll), R(yaw))


def fl(S, l=30.0, r=None, fwd=0.0, fwd_r=None, amt=1.0):
    """아델 날개 (두발 API: HB.adele_flip — 든 만큼 검은 면이 앞으로 비틀려 '선'으로 안 보임).
    l/r = 옆으로 든 각도(도), fwd = 앞으로 든 각도(도)."""
    a = S.adele
    r = l if r is None else r
    fwd_r = fwd if fwd_r is None else fwd_r
    HB.adele_flip(a, "l", l, fwd, amt=amt)
    HB.adele_flip(a, "r", r, fwd_r, amt=amt)


def flp(S, t, hz=6.0, base=55.0, amp=40.0):
    v = base + amp * math.sin(t * 2 * math.pi * hz)
    fl(S, v, v)


def snout_pt(rig, fwd=0.07, down=0.045):
    """허니 입(주둥이 아래) 근처 월드 점 — 앞발을 입으로 가져갈 때."""
    from mathutils import Vector
    eyes = [HB.world_matrix(e).translation for e in rig.eyes]
    c = sum(eyes, Vector()) / len(eyes)
    hm = HB.world_matrix(rig.head).to_3x3()
    return c + hm @ Vector((0, -fwd, 0)) + Vector((0, 0, -down))


def shake(t, amp, hz=23.0):
    return amp * math.sin(t * hz * 2 * math.pi), amp * math.cos(t * hz * 1.7 * 2 * math.pi)


# ====================================================================== 카메라
def C(loc, tgt, lens=35, fstop=None):
    return Cam(loc, tgt, lens, fstop)


AC_WIDE = C((0.35, 0.25, 1.0), (-0.95, 2.1, 0.82), 30)
WIN_WIDE = C((-1.0, -0.75, 0.95), (-1.0, 2.2, 0.9), 28)
COUCH_TWO = C((-1.05, 0.3, 0.92), (-1.15, 1.85, 0.78), 34)
KITCHEN = C((0.15, -2.35, 0.95), (1.55, -0.7, 0.55), 28)


def switch(*segs):
    """segs = (t_start, Cam), ... → lambda S,t: 해당 시간의 카메라 (컷 안 카메라 전환)."""
    def f(S, t):
        cur = segs[0][1]
        for t0, c in segs:
            if t >= t0:
                cur = c
        return cur(S, t) if callable(cur) else cur
    return f




# ====================================================================== 대사 타이밍 (실제 wav 길이)
VOICE_DIR = "/home/user/dejalal/build/ep4/voice"
_VD = {}


def vdur(lid):
    """대사 클립 실제 길이(초)."""
    if lid not in _VD:
        try:
            import soundfile as sf
            i = sf.info(os.path.join(VOICE_DIR, f"{lid}.wav"))
            _VD[lid] = i.frames / i.samplerate
        except Exception:
            _VD[lid] = 1.2
    return _VD[lid]


class Seq:
    """컷 안 대사/웃음 배치기.  say(id, gap) = 지금 시각 + gap 에 대사 시작, 끝으로 시각 이동.
    laugh(kind, dur, after) = 지금 시각(펀치 끝)에 큐, after 만큼 시각 이동 (다음 대사는 웃음 꼬리 위로).
    at(t) = 시각을 t 로 (절대).  q[id] = (start, end)."""

    def __init__(self, t=0.0):
        self.t = t
        self.lines, self.cues, self.m = [], [], {}
        self.dur = None
        self._lt = None            # 마지막 op 가 laugh 면 그 시각

    def say(self, lid, gap=0.15):
        s = round(self.t + gap, 3)
        e = s + vdur(lid)
        self._lt = None
        self.lines.append((lid, s))
        self.m[lid] = (s, e)
        self.t = e
        return s

    def laugh(self, kind="laugh", dur=1.6, after=0.6, at=None):
        t = self.t if at is None else at
        self.cues.append((round(t, 3), kind, dur))
        if at is None:
            self._lt = self.t
            self.t += after - 0.15     # 다음 say 기본 gap 0.15 를 더하면 정확히 after
        return t

    def cue(self, t, kind, dur=1.5):
        self.cues.append((round(t, 3), kind, dur))

    def wait(self, s):
        self._lt = None
        self.t += s

    def end(self, pad=0.3):
        """컷 길이 = 마지막 대사 끝(또는 마지막 웃음 큐 시각) + pad."""
        base = self.t if self._lt is None else self._lt
        self.dur = round(base + pad, 3)
        return self.dur

    def __getitem__(self, lid):
        return self.m[lid]

    def s(self, lid):
        return self.m[lid][0]

    def e(self, lid):
        return self.m[lid][1]


def lspan(q, lid, t, a=0.0, b=0.0):
    """t 가 대사 lid 구간(앞뒤 a,b 여유) 안이면 True."""
    s, e = q[lid]
    return s - a <= t <= e + b


def env_line(q, lid, t, fade=0.15, pre=0.0, post=0.0):
    s, e = q[lid]
    return HB.env(t, s - pre, e + post, fade)


# ====================================================================== 공용 위치·카메라 (파트 2 도 사용)
ADELE_AC = (-1.0, 1.9)                # 소파 위, 에어컨에 얼굴 박는 자리
AC_TOP = (-0.9, 1.95, 0.93)           # 쓰러진 에어컨 윗면
AC_DOWN = ((-0.95, 1.86, 0.56), (R(-8), R(4), R(6)))   # 아델 위로 쓰러진 에어컨 (소파 방석 위)
H_COUCH = (-0.45, 1.68)               # 허니: 소파 오른쪽 방석 위에 선다
ADELE_COUCH = (-1.3, 1.66)           # 아델: 소파 왼쪽 방석 위에 선다
H_AC_FACE = face_dir(-0.7, -1.0)
A_COUCH_FACE = face_dir(0.7, -1.0)
H_HEAD_C = (H_COUCH[0], H_COUCH[1], COUCH_Z + 0.55)
A_HEAD_C = (ADELE_COUCH[0], ADELE_COUCH[1], COUCH_Z + 0.5)
COUCH_MASTER = C((-0.9, 0.12, 1.15), (-0.9, 1.7, 0.82), 26)
COUCH_MED_H = C((-0.95, 0.72, 1.02), (-0.47, 1.68, 0.86), 36)     # 아델 쪽(왼앞)에서 허니 3/4 정면
COUCH_MED_A = C((-1.12, 0.72, 0.98), (-1.32, 1.66, 0.84), 36)     # 허니 쪽(오른앞)에서 아델 3/4 정면

HONEY_SEAT = (-0.62, 1.66)            # 컷 7: 허니 앉는 자리 (오른쪽 방석)
ADELE_SEAT = (-1.35, 1.66)
COUCH_TWO7 = C((-0.95, 0.4, 1.2), (-0.95, 1.8, 0.82), 30)
COUCH_CU_H = C((-1.02, 0.85, 0.98), (-0.6, 1.62, 0.9), 38)
COUCH_CU_A = C((-0.75, 1.0, 1.0), (-1.3, 1.75, 0.9), 40)

PIPE = (1.62, 2.38)                   # 라디에이터 오른쪽 밸브 배관 — 바닥(아래층 사르코 집)으로 내려감
RAD_TOP = (1.32, 2.36, 0.6)           # 아델이 쪼는 라디에이터 윗부분
RAD_A = (1.3, 2.0)                    # 아델: 라디에이터 앞
RAD_MED = C((0.86, 1.06, 0.72), (1.3, 2.12, 0.48), 32)
RAD_CU = C((0.92, 1.38, 0.66), (1.32, 2.08, 0.52), 40)
RAD_LOW = C((1.02, 1.08, 0.3), (1.47, 2.08, 0.52), 30)

FR_STAND = (1.52, -0.94)              # 아델: 냉장고 문 앞
H_FRIDGE = (1.12, -0.6)               # 허니: 냉장고 문 왼쪽 앞 (문을 보며 카메라 쪽 3/4)
H_FRIDGE11 = H_FRIDGE
FRIDGE_FACE_H = face_dir(1.0, -0.55)
KITCHEN = C((0.15, -2.45, 0.95), (1.5, -0.8, 0.5), 28)
FRIDGE_TWO = C((0.45, -2.2, 0.75), (1.4, -0.8, 0.5), 30)
C11_HONEY = C((0.72, -1.85, 0.62), (1.3, -0.72, 0.48), 32)   # 허니 + 닫힌 냉장고 문
FREEZER_POV = Cam((2.42, -0.93, 0.3), (1.45, -0.97, 0.48), 24, 2.8, (1.6, -0.97, 0.5))

LARRY_WIN = (-1.0, 1.66)              # 래리: 창틀로 들어와 소파 방석 위
WIN_LARRY = C((-1.0, 0.78, 0.98), (-1.0, 1.95, 0.86), 36)
LARRY_FR = (1.4, -1.7)                # 래리: 냉장고 문틈 앞
L_DOOR = R(62)
L_CAM = face_dir(-0.12, -1.0)
FR_LARRY_TWO = C((0.72, -2.55, 0.62), (1.5, -1.3, 0.48), 30)
FR_GAP_CU = C((1.02, -2.25, 0.64), (1.72, -1.35, 0.5), 38)   # 래리 어깨 너머 문틈
DIG_WIDE = C((0.2, -2.85, 0.95), (1.2, -1.3, 0.35), 26)
LARRY_LOOK = C((1.05, -2.6, 0.55), (1.38, -1.7, 0.5), 40)


def honey_on_couch(S, t, turn=H_AC_FACE):
    S.place(S.honey, H_COUCH[0], H_COUCH[1], turn, COUCH_Z + 0.035)


def jar_in_paw(S, side="r", amt=1.0, key="jar_melt"):
    """녹은 꿀단지를 한 손에 (가슴 앞)."""
    h = S.honey
    jar = S.prop("honey_jar", key=key, fill=0.55, lid_on=False)
    sx = -1 if side == "l" else 1
    HB.reach(h, side, (sx * 0.07, -0.15, 0.03), pole=(1.0, 0.4, -0.6), amt=amt)
    HB.hold(h, side, jar, loc=(0, -0.035, -0.03), rot=(R(90), 0, 0), scale=1.2)
    return jar


def honey_lick(S, t, amt=1.0, side="r", period=1.6):
    """허니: 앞발(꿀 묻은)을 입으로 가져가 핥기. 말하지 않을 때 혀 대신 입을 달싹."""
    h = S.honey
    if amt <= 0.01:
        return 0.0
    from mathutils import Vector
    cyc = (t % period) / period
    dip = math.sin(math.pi * min(1.0, cyc * 1.6)) if cyc < 0.62 else 0.0
    sp = snout_pt(h, 0.05, 0.05 + 0.03 * (1 - dip))
    sx = 1 if side == "r" else -1
    tgt = HB._hips_local(h, sp) + Vector((0.025 * sx, -0.02, -0.01))
    HB.reach(h, side, tgt, pole=(0.4, 0.2, -1.0), amt=0.95 * amt, roll=-60 * sx)
    drip = S.extra["honey_drip"]
    hp = HB.world_matrix(getattr(h, "hand_" + side)).translation
    S.show(drip, (hp.x, hp.y, hp.z - 0.015), (0, 0, 0), scale=(1.1, 1.1, 0.5 + 0.4 * abs(math.sin(t * 3))))
    return dip


def adele_feet_flap(S, t, amt=1.0, hz=7.0):
    for i, f in enumerate(S.adele.feet):
        f.rotation_euler.x = R(35) * amt * math.sin(t * hz * 2 * math.pi + i * math.pi)


def heat_pose(S, t, amt=1.0):
    """아델 '더위 포즈': 날개를 몸에서 쫙 벌리고 살짝 떨림."""
    v = 70 + 5 * math.sin(t * 9)
    fl(S, v * amt + 15 * (1 - amt), (v + 3 * math.sin(t * 7)) * amt + 15 * (1 - amt))


# ====================================================================== 콜드 오픈
# 컷 1 · 와이드: 아델이 창문 에어컨을 끌어안고 송풍구에 얼굴 → 에어컨 사망
Q1 = Seq()
Q1.say("e4n001", 0.05)                 # 넌 내 인생 최고의 바람이야.
Q1.laugh("laugh", 1.4, after=0.4)     # (대본: 0.2초 액션 — 에어컨 퉁… 끼이익)
Q1.say("e4n002")                       # ……자기야? 자기야아!! 할부 남았잖아!
Q1.laugh("laugh", 1.5)
Q1.end(0.3)
C01_DIE = Q1.e("e4n001") + 0.05


def adele_at_ac(S, t, lean=1.0, press=0.0):
    a = S.adele
    S.place(a, ADELE_AC[0], ADELE_AC[1], R(180), COUCH_Z)
    S.adele_body(tilt=R(26) * lean + R(8) * press, lift=0.0)
    adele_head(S, pitch=-18 * lean)


def c01_pose(S, t):
    a, h = S.adele, S.honey
    apt(S, ac="window", heat=1.0, butter=0.5)
    alive = t < C01_DIE
    dx, dz = shake(t, 0.004) if alive else (0.0, 0.0)
    jolt = math.exp(-((t - C01_DIE) * 12) ** 2) + math.exp(-((t - C01_DIE - 0.35) * 12) ** 2)
    ac_place(S, (AC_HOME[0] + dx, AC_HOME[1], AC_HOME[2] + abs(dz) + 0.01 * jolt), (R(1.5) * jolt, 0, 0))
    adele_at_ac(S, t, lean=1.0)
    # 끌어안기: 두 날개를 앞으로 감아 에어컨 옆구리에
    hug = 1.0 - ease(lin(t, C01_DIE + 0.3, C01_DIE + 0.6))
    fl(S, 40, 40, fwd=85 * hug + 20, fwd_r=85 * hug + 20)
    # 바람에 나부끼는 깃털 = 머리/몸 미세 떨림, 뺨을 송풍구에 대고 카메라 쪽으로 얼굴
    adele_head(S, yaw=-50, pitch=-10, roll=-12 + (3 * math.sin(t * 31) if alive else 0))
    if alive:
        S.expr(a, {"sleepy": 1.0})
        a._force_blink = 0.85                  # 눈 감고 고백
    else:
        k = back(lin(t, C01_DIE + 0.1, C01_DIE + 0.35))
        S.expr(a, {"wide": k, "shock": 0.6 * k})
        ws, we = Q1["e4n002"]
        if t > ws + 0.9:   # "자기야아!!" — 날개 퍼덕 + 에어컨 흔들기
            HB.adele_pose_flail(a, t, 0.8 * HB.env(t, ws + 0.9, we + 0.3, 0.15), hz=6)
            S.expr(a, {"shock": 1.0, "angry": 0.4})
        adele_head(S, yaw=lerp(-50, -20, k), pitch=-6, roll=-6)
    # 창밖 비상계단의 허니 (유리 너머, 꿀 핥는 중)
    S.place(h, -0.9, 3.05, face_dir(0.2, -1.0), 0.86)
    jar_in_paw(S, "l", key="jar_melt")
    honey_lick(S, t, 1.0, "r")
    S.expr(h, {"deadpan": 1.0})


C01_CAM = C((-0.3, 1.5, 1.12), (-1.0, 2.12, 0.9), 30)   # 프로필 3/4: 송풍구에 뺨 댄 얼굴 + 창밖 허니

# 컷 2 · 와이드(창문): 심폐소생술 → "셋!"에 허니가 밖에서 에어컨을 밀어 넣어 아델을 덮침 → 허니가 밟고 지나감
Q2 = Seq()
Q2.say("e4n003", 0.15)                 # 하나! 둘! 셋!
Q2.say("e4n004", 0.15)                 # ……자기가 나 안았어. (깔린 채)
Q2.laugh("laugh", 1.4, after=0.5)
Q2.say("e4n005")                       # 할부는 누가 내!
Q2.say("e4n006", 0.12)                 # 너.
Q2.laugh("laugh", 1.6)
Q2.end(0.3)
_s3 = Q2.s("e4n003")
C02_PUMPS = [_s3 + 0.12, _s3 + 0.5, _s3 + 0.92]
C02_FALL = (_s3 + 0.95, _s3 + 1.3)     # "셋!"에 에어컨이 안으로 쿵
C02_H_IN = (Q2.e("e4n004") - 0.3, Q2.s("e4n006") + 0.6)   # 허니: 창틀 → 에어컨 위 → 소파 오른쪽 방석


def c02_pose(S, t):
    a, h = S.adele, S.honey
    apt(S, ac="none", heat=1.0, butter=0.6)
    f0, f1 = C02_FALL
    s = ease(lin(t, f0, f1))
    if t < f0:
        ac_place(S, AC_HOME)
    elif t < f1:
        (x1, y1, z1), r1 = AC_DOWN
        ac_place(S, (lerp(AC_HOME[0], x1, s), lerp(AC_HOME[1], y1, s), lerp(AC_HOME[2], z1, s ** 1.6) + 0.12 * math.sin(math.pi * s)),
                 (r1[0] * s - R(25) * math.sin(math.pi * s), r1[1] * s, r1[2] * s))
    else:
        (x1, y1, z1), r1 = AC_DOWN
        b = hop(t, f1, 0.2, 0.03)
        stomp = hop(t, C02_H_IN[0] + 0.55, 0.35, -0.025)   # 허니가 밟을 때 꾹
        ac_place(S, (x1, y1, z1 + b + stomp), r1)
    if t < f1 - 0.1:
        # 심폐소생술: 두 날개를 겹쳐 앞으로 꾹꾹
        pr = sum(math.exp(-((t - p) * 9) ** 2) for p in C02_PUMPS)
        adele_at_ac(S, t, lean=0.7, press=pr)
        fl(S, 22, 22, fwd=78 + 12 * pr, fwd_r=78 + 12 * pr)
        adele_head(S, yaw=-30, pitch=-8 - 8 * pr)
        S.expr(a, {"angry": 0.8, "wide": 0.4})
    else:
        # 깔림: 소파 방석 위에 배를 깔고 엎드림, 에어컨 밑으로 분홍 발 두 개만 파닥
        S.place(a, -0.95, 1.55, R(180), COUCH_Z - 0.03)
        S.adele_body(tilt=R(86), lift=0.07)
        adele_feet_flap(S, t, 1.0 if t < Q2.e("e4n004") + 0.3 or lspan(Q2, "e4n005", t) else 0.35, hz=6)
        fl(S, 10, 10)
        S.expr(a, {"sleepy": 0.7} if lspan(Q2, "e4n004", t, 0.2, 0.3) else {"angry": 0.9})
        if lspan(Q2, "e4n004", t, 0.1, 0.4):
            S.talk_override(a, 0.0)
    # ---- 허니: 창밖에서 에어컨을 민다 → 구멍으로 기어 들어와 에어컨(아델) 위를 밟고 → 오른쪽 방석
    hi0, hi1 = C02_H_IN
    if t < f1 + 0.2:
        push = ease(lin(t, f0 - 0.35, f0 + 0.15))
        S.place(h, -1.0, lerp(3.05, 2.85, push), 0, 0.86)
        HB.reach(h, "l", (-0.1, -0.33, 0.12), amt=0.3 + 0.7 * push)
        HB.reach(h, "r", (0.1, -0.33, 0.12), amt=0.3 + 0.7 * push)
        HB.lean(h, push, 22)
    elif t < hi0:
        S.place(h, -1.0, 2.85, 0, 0.86)
        HB.dig(h, 0.6, 0.0)
    else:
        p1 = ease(lin(t, hi0, hi0 + 0.55))         # 창틀 → 에어컨 위
        p2 = ease(lin(t, hi0 + 0.75, hi1))          # 에어컨 위 → 오른쪽 방석
        x = lerp(lerp(-1.0, AC_TOP[0], p1), H_COUCH[0], p2)
        y = lerp(lerp(2.75, AC_TOP[1] - 0.15, p1), H_COUCH[1], p2)
        z = lerp(lerp(0.86, AC_TOP[2] - 0.03, p1), COUCH_Z + 0.035, p2) + hop(t, hi0, 0.55, 0.1) + hop(t, hi0 + 0.75, hi1 - hi0 - 0.75, 0.12)
        turn = lerp(lerp(0.0, R(-20), p1), H_AC_FACE, p2)
        S.place(h, x, y, turn, z)
        HB.dig(h, 1.0 - ease(lin(t, hi0, hi0 + 0.5)), t, hz=2.5)
        if p1 > 0.9 and p2 < 0.98:
            HB.step_cycle(h, (t - hi0) * 2 * math.pi * 2.0)
    if t > f1 + 0.2:
        jar_in_paw(S, "l", ease(lin(t, f1 + 0.2, f1 + 0.6)))
    S.expr(h, {"deadpan": 1.0})


C02_CAM = C((-0.8, 0.2, 1.12), (-0.78, 2.2, 0.9), 30)
C02_CPR = C01_CAM

# 컷 3 · 버터 인서트 → 온도계 인서트 → 투샷 미디엄
Q3 = Seq()
Q3.say("e4n088", 0.25)                 # 버터가 무릎 꿇었어! 다음은 나야!
Q3.say("e4n089", 0.12)                 # 넌 무릎 없잖아.
Q3.say("e4n090", 0.12)                 # 있거든! 안에 숨어 있거든!
Q3.laugh("laugh", 1.5, after=0.5)      # (허니가 온도계를 툭 — 인서트)
Q3.say("e4n007")                       # 101도?! 나 끓는 거야?!
Q3.say("e4n008", 0.12)                 # 화씨야.
Q3.say("e4n009", 0.12)                 # 화씨가 누군데! 데려와!
Q3.say("e4n010", 0.12)                 # 독일 아저씨. 300년 전에 죽었어.
Q3.say("e4n011", 0.15)                 # ……더위 먹고?
Q3.laugh("big_laugh", 2.8)
Q3.end(0.4)
# 타이틀 카드(5초) 위 래리 가짜 협찬 V.O. — c03 끝 + 0.6 부터
_tt = Q3.dur
TITLE_LINES = []
_t = _tt + 0.6
for _lid, _g in (("e4n012", 0.0), ("e4n013", 0.2), ("e4n091", 0.1)):
    _t += _g
    TITLE_LINES.append((_lid, round(_t, 3)))
    _t += vdur(_lid)
C03_TAP = Q3.e("e4n090") + 0.05


def c03_pose(S, t):
    a, h = S.adele, S.honey
    melt = 0.55 + 0.4 * ease(lin(t, 0.2, 1.6))
    apt(S, ac="none", heat=1.0, butter=melt, therm=101 + 0.6 * math.sin(t * 13))
    (x1, y1, z1), r1 = AC_DOWN
    ac_place(S, (x1, y1, z1), r1)
    # ---- 아델: 에어컨 밑에서 배로 기어 나와(0~2.4, 인서트 동안) → 왼쪽 방석에 일어섬
    up = ease(lin(t, Q3.s("e4n089") - 0.6, Q3.s("e4n089")))
    if up < 1.0:
        S.place(a, lerp(-1.2, ADELE_COUCH[0], up), lerp(1.55, ADELE_COUCH[1], up), lerp(R(140), A_COUCH_FACE, up), COUCH_Z - 0.03 * (1 - up))
        S.adele_body(tilt=R(86) * (1 - up), lift=0.07 * (1 - up))
    else:
        S.place(a, ADELE_COUCH[0], ADELE_COUCH[1], A_COUCH_FACE, COUCH_Z)
    hl = H_HEAD_C
    HB.look_at(a, hl, 0.9)
    if t < Q3.s("e4n090") - 0.05:
        heat_pose(S, t)
        S.expr(a, {"shock": 0.8, "wide": 0.4})
    elif t < Q3.e("e4n090") + 0.2:
        # 있거든! 안에 숨어 있거든! — 날개로 자기 배를 탁탁
        pat = abs(math.sin((t - Q3.s("e4n090")) * 2 * math.pi * 3.2))
        fl(S, 18 + 10 * pat, 18 + 10 * pat, fwd=55 - 25 * pat, fwd_r=55 - 25 * pat)
        HB.head(a, up=-25, turn=12)
        S.expr(a, {"angry": 1.0})
        S.adele_body(lift=0.01 * pat)
    elif t < Q3.s("e4n008"):
        # 101도?! — 날개 번쩍, 자기 몸 내려다봄
        k = back(lin(t, Q3.s("e4n007") - 0.1, Q3.s("e4n007") + 0.15))
        fl(S, 40 + 80 * k, 40 + 80 * k)
        S.expr(a, {"shock": 1.0})
        S.adele_body(lift=hop(t, Q3.s("e4n007"), 0.3, 0.05))
        if t > Q3.s("e4n007") + 0.8:
            HB.head(a, up=-28)
    elif t < Q3.s("e4n009"):
        fl(S, 35, 35)
        a.head.rotation_euler.y += R(-14)
        S.expr(a, {"shock": 0.4, "angry": 0.4})
    elif t < Q3.s("e4n010"):
        # 화씨가 누군데! 데려와! — 날개 퍼덕 → 허니 삿대질
        s9, e9 = Q3["e4n009"]
        if t < s9 + 0.7:
            HB.adele_pose_flail(a, t, 1.0, hz=6)
        else:
            HB.adele_pose_point(a, "r", hl, HB.env(t, s9 + 0.6, None, 0.12))
            HB.adele_flip(a, "l", 45, 0)
            S.adele_body(lift=hop(t, s9 + 0.7, 0.25, 0.04))
        S.expr(a, {"angry": 1.0})
    elif t < Q3.s("e4n011") - 0.1:
        fl(S, 25, 25)
        S.expr(a, {"angry": 0.4, "wide": 0.5})
        a._tilt += R(6) * ease(lin(t, Q3.s("e4n010") + 1.2, Q3.e("e4n010")))
    else:
        # ……더위 먹고? — 갑자기 작고 진지하게: 날개 오므리고 몸 웅크림, 허니에게 살짝 기울임
        k = ease(lin(t, Q3.s("e4n011") - 0.1, Q3.s("e4n011") + 0.25))
        fl(S, 8, 8, fwd=25 * k, fwd_r=25 * k)
        S.adele_body(tilt=R(10) * k, lift=-0.015 * k)
        a.head.rotation_euler.y += R(12) * k
        S.expr(a, {"wide": 0.9 * k, "sleepy": 0.2})
    if not any(lspan(Q3, l, t, 0.05, 0.05) for l in ("e4n088", "e4n090", "e4n007", "e4n009", "e4n011")):
        pant(S, t, [], 0.45)
    # ---- 허니: 오른쪽 방석 위, 꿀단지 + 핥기. 온도계 툭 (C03_TAP~)
    tap = HB.env(t, C03_TAP - 0.1, C03_TAP + 0.55, 0.15)
    turn = lerp(H_AC_FACE, face_dir(0.1, 1.0), tap)
    honey_on_couch(S, t, turn)
    jar_in_paw(S, "l")
    if tap > 0.05:
        HB.point(h, "r", THERM, tap, look=True)
    else:
        talking = any(lspan(Q3, l, t, 0.1, 0.1) for l in ("e4n089", "e4n008", "e4n010"))
        dip = honey_lick(S, t, 0.0 if talking else 1.0, "r")
        HB.look_at(h, A_HEAD_C, 0.9)
        if not talking:
            S.talk_override(h, 0.3 * dip)
    if lspan(Q3, "e4n010", t):
        HB.shrug(h, 0.5 * env_line(Q3, "e4n010", t), side="r")
    S.expr(h, {"deadpan": 1.0})


def c03_cam(S, t):
    if t < Q3.s("e4n089") - 0.1:                   # 버터 인서트 (아델 V.O.)
        bx, by, bz = BUTTER
        k = ease(lin(t, 0.0, 2.0))
        return C((bx - 0.48 + 0.08 * k, by - 0.14, bz + 0.18), (bx, by, bz + 0.03), 50)
    if C03_TAP + 0.25 <= t < Q3.s("e4n007") + 0.8:  # 온도계 인서트 101°F
        x, y, z = THERM
        return C((x - 0.02, y - 0.42, z - 0.02), (x, y, z), 50)
    if t < Q3.s("e4n090") - 0.1:
        return COUCH_MASTER
    if t < C03_TAP + 0.25:
        return COUCH_MED_A                         # 있거든! 배 탁탁
    if t < Q3.s("e4n008") - 0.05:
        return COUCH_MED_A
    if t < Q3.s("e4n009") - 0.05:
        return COUCH_MED_H                         # 화씨야.
    if t < Q3.s("e4n010") - 0.05:
        return COUCH_MED_A                         # 화씨가 누군데! 데려와! (마스터는 에어컨이 가려서 아델 단독)
    if t < Q3.s("e4n011") - 0.1:
        return COUCH_MED_H                         # 독일 아저씨.
    return COUCH_MED_A                             # ……더위 먹고?


# ====================================================================== 1막 1장 — 요일 전쟁
# 컷 5 · 아델 미디엄(라디에이터 옆 배관)
Q5 = Seq()
C05_PECKS = [0.04, 0.16, 0.28]
C05_BANGS = [0.42, 0.6, 0.78]
Q5.t = 0.95
Q5.say("e4n014", 0.0)                  # Hey! 소음!
Q5.laugh("applause", 1.8, after=0.5)   # (APPLAUSE, WHOO)
Q5.say("e4n015")                       # 에어컨 죽었어요!
Q5.say("e4n016", 0.12)                 # 월요일!
Q5.say("e4n017", 0.12)                 # 오늘 금요일인데요!
Q5.say("e4n018", 0.12)                 # 그러니까 월요일!
Q5.laugh("laugh", 1.2, after=0.4)     # LAUGH↓
Q5.say("e4n019")                       # 펭귄은 월요일까지 못 살아요!
Q5.say("e4n020", 0.12)                 # 그럼 화요일!
Q5.laugh("laugh", 1.4, after=0.5)
Q5.say("e4n092")                       # 화요일이 더 멀잖아요!
Q5.say("e4n093", 0.1)                  # 따지면 하루씩 밀려!
Q5.say("e4n094", 0.15)                 # ……월, 화… 펭귄은 셋까지밖에 못 세는데.
Q5.laugh("laugh", 1.4)
Q5.end(0.3)


def c05_pose(S, t):
    a = S.adele
    apt(S, ac="none", heat=1.0)
    base = face_dir(-0.35, -1.0)              # 카메라 쪽 3/4 (배관은 오른쪽 뒤)
    to_pipe = face_dir(RAD_TOP[0] - RAD_A[0], RAD_TOP[1] - RAD_A[1])
    bounce = sum(hop(t, b, 0.28, 0.07) for b in C05_BANGS)
    pk = sum(math.exp(-((t - q) * 22) ** 2) for q in C05_PECKS)
    heat_pose(S, t)
    pant(S, t, [Q5[l] for l in ("e4n015", "e4n017", "e4n019", "e4n092", "e4n094")], 0.55)
    if t < 0.36:
        # 부리로 배관을 땅땅땅
        S.place(a, RAD_A[0], RAD_A[1], to_pipe, 0)
        S.adele_body(tilt=R(10 + 18 * pk))
        adele_head(S, pitch=15 * pk)
        S.expr(a, {"angry": 1.0})
        return
    turn = lerp(to_pipe, base, ease(lin(t, 0.36, 0.6)))
    S.place(a, RAD_A[0], RAD_A[1], turn, bounce)
    if t < Q5.s("e4n015") - 0.1:
        # 쾅쾅쾅 마다 튀어 오름 → 'Hey! 소음!' 에 얼어붙음
        S.expr(a, {"shock": 1.0, "wide": 0.6})
        fl(S, 60 + 40 * min(1, bounce * 12), 60 + 40 * min(1, bounce * 12))
        HB.head(a, turn=35, up=-10)
        return
    tp = (PIPE[0], PIPE[1], 0.15)              # 아래층(사르코)을 향해
    if t < Q5.s("e4n019") - 0.1:
        # 에어컨 죽었어요! / 오늘 금요일인데요! — 배관(바닥)에 대고 삿대질
        sp = lspan(Q5, "e4n015", t) or lspan(Q5, "e4n017", t, 0, 0.1)
        HB.adele_pose_point(a, "r", tp, 1.0 if sp else 0.35, look=False)
        HB.look_at(a, tp, 0.8 if sp else 0.5)
        if lspan(Q5, "e4n016", t, 0, 0.1) or lspan(Q5, "e4n018", t, 0, 0.2):
            S.expr(a, {"shock": 0.8, "angry": 0.3})
            S.adele_body(tilt=R(-6))
        else:
            S.expr(a, {"angry": 1.0})
            S.adele_body(tilt=R(8))
        return
    if t < Q5.s("e4n092") - 0.1:
        # 펭귄은 월요일까지 못 살아요! — 카메라 쪽으로 날개 쫙 (하소연) → 그럼 화요일! 얼음
        if t < Q5.e("e4n019"):
            HB.adele_pose_flail(a, t, 0.6, hz=4)
            HB.head(a, turn=25, up=10)
            S.expr(a, {"angry": 0.6, "sleepy": 0.4})
        else:
            k = back(lin(t, Q5.s("e4n020") + 0.2, Q5.s("e4n020") + 0.45))
            heat_pose(S, 0, 1.0)
            HB.look_at(a, tp, 1.0)
            S.expr(a, {"shock": k, "wide": 0.5 * k})
        return
    if t < Q5.s("e4n094") - 0.1:
        # 화요일이 더 멀잖아요! — 배관에 부리를 대고 → 규칙 고지에 움찔
        S.place(a, RAD_A[0] + 0.08, RAD_A[1] + 0.06, lerp(turn, to_pipe, 0.25), 0)   # 등 보이지 않게 3/4 유지, 고개만 배관으로
        S.adele_body(tilt=R(14))
        HB.look_at(a, RAD_TOP, 1.0)
        S.expr(a, {"angry": 1.0} if t < Q5.s("e4n093") else {"shock": 0.7})
        if t > Q5.s("e4n093"):
            S.adele_body(tilt=R(-8) * back(lin(t, Q5.s("e4n093"), Q5.s("e4n093") + 0.2)))
        return
    # ……월, 화… — 날개 끝으로 요일을 세다가 작게 절망 (카메라 쪽)
    s4, e4 = Q5["e4n094"]
    S.place(a, RAD_A[0], RAD_A[1], base, 0)
    fl(S, 25, 50 + 15 * math.sin(t * 6), fwd=10, fwd_r=55)
    HB.look_at(a, S.adele.root.location + S.V((0.25, -0.3, 0.5)), 0.8)
    k = ease(lin(t, s4 + 1.1, e4))
    S.adele_body(tilt=R(12) * k, lift=-0.01 * k)
    adele_head(S, pitch=12 * k)
    S.expr(a, {"sleepy": 0.5 * k + 0.2, "shock": 0.4 * (1 - k)})


def c05_cam(S, t):
    if t < Q5.s("e4n015") - 0.1:
        return RAD_MED
    if t < Q5.s("e4n019") - 0.1:
        return RAD_CU if (t // 1.0) % 2 == 0 and False else RAD_MED
    if t < Q5.s("e4n092") - 0.1:
        return RAD_CU
    if t < Q5.s("e4n094") - 0.1:
        return RAD_LOW
    return RAD_CU


# 컷 6 · 아델 CU(배관): 위이잉, 성에 → 들통 → 수요일
Q6 = Seq()
Q6.say("e4n021", 0.2)                  # 아~ 시원하다.
Q6.laugh("ooh", 1.3, after=0.4)
Q6.say("e4n022")                       # 방금 에어컨 소리죠?!
Q6.say("e4n023", 0.12)                 # ……냉장고야.
Q6.laugh("laugh", 1.0, after=0.35)     # LAUGH↓  (아델이 부리를 쩍)
Q6.say("e4n024")                       # (입을 열기도 전에) 수요일!
Q6.wait(0.15)                          # 날개로 자기 부리를 탁 막음 — 0.2초
Q6.laugh("laugh", 1.6)
Q6.end(0.3)


def c06_pose(S, t):
    a = S.adele
    E = S.extra
    apt(S, ac="none", heat=1.0)
    ax, ay = PIPE[0] - 0.24, PIPE[1] - 0.16     # 배관에 옆구리/뺨을 붙이고 카메라 쪽으로
    S.place(a, ax, ay, face_dir(-0.25, -1.0), 0)
    # 성에: 배관에 하얗게 (위이잉 동안 자라남)
    fr = ease(lin(t, 0.3, Q6.e("e4n021")))
    S.show(E["pipe_frost"], (PIPE[0] + 0.01, PIPE[1], -0.02), scale=(1.1, 1.1, max(0.02, 0.32 * fr)))
    # 배관을 날개로 붙잡고 볼을 댐 → 황홀
    fl(S, 30, 75, fwd=10, fwd_r=30)
    HB.look_at(a, (PIPE[0], PIPE[1], 0.5), 0.5)
    if t < Q6.s("e4n022") - 0.1:
        S.expr(a, {"sleepy": 0.6 * fr, "shock": 0.3})
        S.adele_body(tilt=R(6), roll=R(-10) * fr)
        if fr > 0.6:
            a._force_blink = 0.8
    elif t < Q6.s("e4n023"):
        S.expr(a, {"angry": 1.0, "wide": 0.4})
        HB.look_at(a, (PIPE[0], PIPE[1], 0.2), 1.0)
    elif t < Q6.s("e4n024") - 0.25:
        S.expr(a, {"deadpan": 0.6, "angry": 0.5})
    else:
        open_k = HB.env(t, Q6.s("e4n024") - 0.3, Q6.s("e4n024") + 0.1, 0.08)
        S.talk_override(a, 0.9 * open_k)
        S.expr(a, {"angry": 0.8, "wide": 0.5})
        if t > Q6.e("e4n024"):
            # 날개로 자기 부리를 탁 막음
            k = back(lin(t, Q6.e("e4n024"), Q6.e("e4n024") + 0.18))
            HB.adele_flip(a, "l", 25, 100, amt=k)
            S.expr(a, {"wide": 1.0, "shock": 0.6})
            S.talk_override(a, 0.0)


C06_CAM = C((1.25, 1.3, 0.62), (1.52, 2.2, 0.4), 34)

# 컷 7 · 투샷(소파) → "반반"·"이빨로"에서 허니 CU
Q7 = Seq()
Q7.say("e4n095", 0.15)                  # 내 그림자도 날 버리고 그늘로 갔어!
Q7.say("e4n096", 0.12)                 # 똑똑한 애네.
Q7.laugh("laugh", 1.0, after=0.4)     # LAUGH↓
Q7.say("e4n025")                       # 펭귄 녹으면 뭐 되는지 알아?!
Q7.say("e4n026", 0.12)                 # ……치킨.
Q7.laugh("laugh", 1.0, after=0.4)     # LAUGH↓
Q7.say("e4n027")                       # 꽈아악! 나 치킨 아니야!!
Q7.say("e4n028", 0.12)                 # ……반반.
Q7.laugh("big_laugh", 2.4, after=0.8)
Q7.say("e4n029")                       # 넌 왜 멀쩡해?!
Q7.say("e4n030", 0.12)                 # 사자도 나한테 그늘 양보해.
Q7.say("e4n031", 0.1)                  # 왜?!
Q7.say("e4n032", 0.1)                  # 한 번 물어봤거든.
Q7.say("e4n033", 0.1)                  # 뭐라고?
Q7.say("e4n034", 0.12)                 # 아니. 이빨로.
Q7.laugh("big_laugh", 2.6)
Q7.end(0.3)
BACK_LIE = (-1.22, 2.12, 0.5)          # 아델: 소파 등받이 너머로 배를 걸치고 앞으로 축 (얼굴은 카메라 쪽)


def c07_pose(S, t):
    a, h = S.adele, S.honey
    apt(S, ac="floor", heat=1.0)
    # ---- 허니: 오른쪽 방석에 앉아 꿀단지, 앞발 핥기
    HB.sit_at(S, h, HONEY_SEAT[0], HONEY_SEAT[1], 0.47, R(-22))
    jar_in_paw(S, "l")
    hl = ("e4n096", "e4n026", "e4n028", "e4n030", "e4n032", "e4n034")
    talking = any(lspan(Q7, l, t, 0.15, 0.1) for l in hl)
    stop = 0.0 if lspan(Q7, "e4n026", t, 0.35, 0.0) else 1.0      # ……치킨: 핥다가 멈춤
    dip = honey_lick(S, t, 0.0 if (talking and stop) or lspan(Q7, "e4n028", t, 0.5, 0.3) else 1.0, "r")
    if lspan(Q7, "e4n026", t, 0.35, 0.0):
        honey_lick(S, 0.25, 1.0, "r")                              # 발이 입 앞에서 정지
    # (아델은 아래에서 배치되므로 root 위치를 읽으면 무대 밖 좌표 — 자리를 직접 계산)
    _j = ease(lin(t, Q7.s("e4n027"), Q7.s("e4n027") + 0.35))
    ad = (lerp(BACK_LIE[0], ADELE_SEAT[0], _j), lerp(BACK_LIE[1], ADELE_SEAT[1], _j), lerp(BACK_LIE[2], COUCH_Z, _j) + 0.45)
    HB.look_at(h, ad, 0.85)
    if lspan(Q7, "e4n028", t, 0.5, 0.3):
        # ……반반: 아델의 검은 등과 흰 배를 위아래로 한 번 훑음
        s, e = Q7["e4n028"]
        u = lin(t, s - 0.5, e)
        HB.look_at(h, (ad[0], ad[1], ad[2] + 0.25 * math.cos(u * 2 * math.pi) - 0.05), 1.0)
    if not talking:
        S.talk_override(h, 0.3 * dip)
    S.expr(h, {"deadpan": 1.0})
    # ---- 아델
    s27 = Q7.s("e4n027")
    if t < s27:
        # 등받이에 배를 깔고 쓰러짐 (0~0.6), 날개 축 늘어짐
        fall = ease(lin(t, 0.1, 0.6))
        S.place(a, lerp(-1.3, BACK_LIE[0], fall), lerp(1.75, BACK_LIE[1], fall), 0.0, lerp(COUCH_Z, BACK_LIE[2], fall) + hop(t, 0.1, 0.5, 0.15))
        S.adele_body(tilt=R(62) * fall, lift=0.04 * fall)
        fl(S, 12, 12, fwd=45 * fall, fwd_r=45 * fall)
        adele_head(S, pitch=-45 * fall, yaw=0)
        S.expr(a, {"sleepy": 0.5, "angry": 0.5})
        if lspan(Q7, "e4n025", t, 0.1, 0.1):
            HB.adele_pose_flail(a, t, 0.5, hz=4)
            S.expr(a, {"angry": 1.0, "wide": 0.3})
        if not any(lspan(Q7, l, t) for l in ("e4n095", "e4n025")):
            pant(S, t, [], 0.5)
    else:
        # 꽈아악! — 등받이에서 펄쩍 일어나 왼쪽 방석에 서서 퍼덕
        j = ease(lin(t, s27, s27 + 0.35))
        S.place(a, lerp(BACK_LIE[0], ADELE_SEAT[0], j), lerp(BACK_LIE[1], ADELE_SEAT[1], j), lerp(0.0, face_dir(0.8, -1.0), j),
                lerp(BACK_LIE[2], COUCH_Z, j) + hop(t, s27, 0.35, 0.18))
        S.adele_body(tilt=R(62) * (1 - j), lift=0.04 * (1 - j))
        hd = (HONEY_SEAT[0], HONEY_SEAT[1], 0.95)
        HB.look_at(a, hd, j)
        if t < Q7.e("e4n027") + 0.1:
            HB.adele_pose_flail(a, t, j, hz=6)
            S.expr(a, {"angry": 1.0, "shock": 0.4})
        elif t < Q7.s("e4n029") - 0.1:
            # 반반 → 자기 몸 내려다봄
            fl(S, 30, 30)
            k = ease(lin(t, Q7.e("e4n028"), Q7.e("e4n028") + 0.4))
            HB.head(a, up=-30 * k)
            S.expr(a, {"shock": 0.8, "wide": 0.5})
        elif t < Q7.s("e4n031") - 0.05:
            HB.adele_pose_point(a, "r", hd, env_line(Q7, "e4n029", t, 0.12))
            fl(S, 40, 40) if not lspan(Q7, "e4n029", t) else None
            S.expr(a, {"angry": 0.9})
        elif t < Q7.s("e4n033") - 0.05:
            k = back(lin(t, Q7.s("e4n031") - 0.05, Q7.s("e4n031") + 0.12))
            fl(S, 30 + 90 * k, 30 + 90 * k)
            S.adele_body(lift=hop(t, Q7.s("e4n031"), 0.3, 0.05))
            S.expr(a, {"angry": 0.6, "wide": 0.6})
        else:
            # 뭐라고? → 이빨로. : 날개 천천히 내리고 얼어붙음 → 카메라 쪽으로 고개 (버튼은 아니고 작은 테이크)
            fl(S, 40, 40)
            a.head.rotation_euler.y += R(14)
            S.expr(a, {"wide": 0.8, "shock": 0.6 * ease(lin(t, Q7.e("e4n034"), Q7.e("e4n034") + 0.3))})
            HB.look_at(a, COUCH_TWO7.loc, ease(lin(t, Q7.e("e4n034") + 0.15, Q7.e("e4n034") + 0.45)))


def c07_cam(S, t):
    if lspan(Q7, "e4n028", t, 0.4, 0.5):
        return COUCH_CU_H                          # 반반
    if t >= Q7.s("e4n034") - 0.3:
        return COUCH_CU_H if t < Q7.e("e4n034") + 0.1 else COUCH_TWO7
    if lspan(Q7, "e4n027", t, 0.05, 0.0):
        return COUCH_CU_A
    if Q7.s("e4n029") - 0.1 <= t < Q7.s("e4n034") - 0.3:
        # 속사포: 화자마다 컷
        if lspan(Q7, "e4n030", t, 0.1, 0.0) or lspan(Q7, "e4n032", t, 0.1, 0.0):
            return COUCH_CU_H
        return COUCH_CU_A
    return COUCH_TWO7


# ====================================================================== 1막 2장 — 인질
# 컷 8 · 냉동실 안 POV
Q8 = Seq()
Q8.say("e4n035", 0.5)                 # ……그거 내 돌이야?
Q8.wait(0.25)                          # 각얼음이 날개 위에서 주르륵 — 0.2초
Q8.laugh("laugh", 1.4)
Q8.end(0.3)


def c08_pose(S, t):
    a = S.adele
    E = S.extra
    door = ease(lin(t, 0.0, 0.3))
    S.rig_set["fridge_door_pivot"].rotation_euler.z = -R(105) * door
    apt(S, ac="floor", heat=1.0, fridge_light=door)
    fog_set(S, t + 1.0, (1.8, -0.95, 0.45), amt=0.8 * door)
    S.show(E["ice_tray"], (2.16, -0.97, 0.13), (0, 0, R(90)))
    S.place(a, FR_STAND[0], FR_STAND[1], R(90), 0)
    s, e = Q8["e4n035"]
    lift = back(lin(t, 0.2, 0.5))
    S.adele_body(tilt=R(15) * (1 - lift))
    fl(S, 35, 20, fwd=0, fwd_r=50 + 35 * lift)
    adele_head(S, pitch=-16 * lift, yaw=-6)
    melt = lin(t, e + 0.02, e + 0.3)
    cube = E["ice"][0]
    if melt < 1:
        sc = 1.0 - 0.9 * melt
        S.show(cube, (0.02, -0.035, -0.2), (R(20), R(25), 0), parent=a.flip_r, scale=(sc, sc, sc * (1 - 0.5 * melt)))
    if melt > 0:
        S.show(E["puddle"], (1.7, -0.97, 0.001), scale=(0.3 + 0.4 * melt, 0.25 + 0.3 * melt, 1))
    S.expr(a, {"wide": 0.9, "sleepy": 0.3} if melt <= 0 else {"shock": 1.0, "wide": 1.0})
    if t < 0.3:
        a._force_blink = 0.0


# 컷 9 · 와이드 → 냉장고 문 투샷
Q9 = Seq()
Q9.say("e4n036", 0.2)                  # 꿀은 인질이다! 에어컨! 얼음!
Q9.say("e4n037", 0.15)                 # ……그리고 펭귄 한 마리만 더.
Q9.laugh("laugh", 1.5, after=0.5)     # LAUGH, AWW  (문 탁 닫힘)
Q9.cue(Q9.t - 0.4, "aww", 1.2)
C09_SLAM = Q9.e("e4n037") + 0.12
Q9.say("e4n097")                       # ……꿀 목소리 들려 줘.
Q9.say("e4n098", 0.12)                 # ……허니야, 나 괜찮아. 여기 시원해.
Q9.laugh("laugh", 1.0, after=0.4)     # LAUGH↓
Q9.say("e4n038")                       # ……상관없어.
Q9.laugh("laugh", 1.6)
Q9.end(0.3)


def c09_pose(S, t):
    a, h = S.adele, S.honey
    E = S.extra
    door = 1.0 - back(lin(t, C09_SLAM - 0.15, C09_SLAM + 0.05))
    S.rig_set["fridge_door_pivot"].rotation_euler.z = -R(105) * door
    apt(S, ac="floor", heat=1.0, fridge="none", fridge_light=door)
    fog_set(S, t, (1.95, -0.95, 0.85), amt=0.6 * door)
    # 어깨 너머로 던지기: 우유 0.35, 피클 0.75(→ 허니 이마 퍽), 피자 1.1
    hx, hy = H_FRIDGE
    throws = [("milk", 0.35, (2.15, -1.12, 0.556), (0.75, -1.55, 0.04), (R(90), 0, R(30))),
              ("pickles", 0.75, (2.3, -0.75, 0.556), (hx + 0.08, hy + 0.02, 0.62), (R(70), 0, R(-60))),
              ("pizza", 1.1, (2.15, -0.9, 0.926), (0.95, -0.4, 0.0), (0, 0, R(-25)))]
    for key, t0, p0, p1, rot1 in throws:
        ob = E[key]
        if t < t0:
            S.show(ob, p0)
        else:
            u = lin(t, t0, t0 + 0.4)
            if key == "pickles" and u >= 1:
                # 이마에서 튕겨 바닥으로
                v = lin(t, t0 + 0.4, t0 + 0.75)
                S.show(ob, (hx + 0.2 * v, hy - 0.15 * v, max(0.045, 0.62 + 0.4 * v - 1.9 * v * v)), (R(90), 0, R(-60) + 4 * v))
                continue
            p = vlerp(p0, p1, u)
            z = p[2] + 0.45 * math.sin(math.pi * u)
            spin = (1 - u) * 6 if u < 1 else 0
            S.show(ob, (p[0], p[1], z), (rot1[0] * u + spin, rot1[1], rot1[2] + spin))
    # 아델: 던지기 → 꿀단지 끌어안고 선반 위로 (1.4~1.85) → 엎드림
    if t < 1.4:
        S.place(a, FR_STAND[0] + 0.05, FR_STAND[1], R(90), 0)
        ph = sum(math.exp(-((t - (q + 0.05)) * 12) ** 2) for q in (0.3, 0.7, 1.05))
        S.adele_body(tilt=R(20) - R(30) * ph, roll=R(8) * math.sin(t * 9))
        fl(S, 30, 30, fwd=0, fwd_r=-60 * ph + 50 * (1 - ph))
        S.expr(a, {"angry": 1.0})
        S.show(E["jar_fridge"], (2.3, -1.05, 0.556), scale=1.6)
    else:
        j = ease(lin(t, 1.4, 1.8))
        S.place(a, lerp(FR_STAND[0] + 0.05, 2.12, j), lerp(FR_STAND[1], -0.62, j), lerp(R(90), R(0), j), 0.565 * j + hop(t, 1.4, 0.4, 0.18))
        lie = back(lin(t, 1.65, 1.9))
        S.adele_body(tilt=R(86) * lie, lift=0.13 * lie)
        fl(S, 20 + 10 * lie, 20 + 10 * lie, fwd=60 * lie)
        adele_head(S, pitch=-70 * lie)
        S.expr(a, {"angry": 1.0} if t < Q9.s("e4n037") else {"sleepy": 0.5, "wide": 0.4})
        S.show(E["jar_fridge"], (2.12, -1.05, 0.556), (0, 0, R(20)), scale=1.6)
    # 허니: 처음부터 냉장고 앞 (꿀 찾아 따라옴). 피클 퍽 — 미동 없음. 문 닫힌 뒤 문에 대고 말함, 왼쪽 눈 파르르
    if t < 0.6:
        HB.walk(S, h, (0.45, -0.3), H_FRIDGE, -0.6, 0.6, t, turn_to=FRIDGE_FACE_H)
    else:
        S.place(h, H_FRIDGE[0], H_FRIDGE[1], FRIDGE_FACE_H, 0)
    S.expr(h, {"deadpan": 1.0})
    HB.look_at(h, (1.95, -0.95, 0.6), 1.0)
    if t > C09_SLAM:
        HB.lean(h, ease(lin(t, C09_SLAM + 0.2, Q9.s("e4n097") + 0.3)), 10)
    if lspan(Q9, "e4n097", t, 0.1, 0.1):
        HB.reach(h, "r", (0.05, -0.28, 0.25), amt=env_line(Q9, "e4n097", t, 0.2))   # 문을 톡톡
    else:
        HB.arms_crossed(h, HB.env(t, 1.2, None, 0.3))
    s38 = Q9.s("e4n038")
    if s38 - 0.5 < t:
        # 왼쪽 눈만 파르르 (눈꺼풀 떨림)
        h._force_blink = 0.35 + 0.35 * abs(math.sin(t * 40)) if t < Q9.e("e4n038") + 0.3 else None


C09_SHELF = C((1.15, -1.9, 0.86), (1.95, -0.95, 0.66), 36)   # ……그리고 펭귄 한 마리만 더 — 선반 위 아델 가까이


def c09_cam(S, t):
    if Q9.s("e4n037") - 0.1 <= t < C09_SLAM + 0.15:
        return C09_SHELF
    if t < C09_SLAM + 0.15:
        return KITCHEN
    if lspan(Q9, "e4n098", t, 0.05, 0.0):
        return FRIDGE_TWO
    return C11_HONEY


# 컷 10 · 와이드(창틀) → 투샷 래리/냉장고 문틈
Q10 = Seq()
Q10.say("e4n039", 0.35)                # 하이! 무더위 특가! 남극산 얼음!
Q10.cue(0.6, "applause", 2.0)          # 박수는 대사 밑에
Q10.say("e4n040", 0.15)                # 남극 어디?
Q10.say("e4n041", 0.12)                # ……남극 브루클린점.
Q10.laugh("laugh", 1.0, after=0.4)    # LAUGH↓
Q10.say("e4n099")                      # 근데 왜 출렁거려?
Q10.say("e4n100", 0.1)                 # 얼음 사면 물은 덤!
Q10.laugh("laugh", 1.4, after=0.4)
C10_PEB = Q10.t - 0.35                 # 문틈 날개 → 조약돌, 래리가 깨물어 감정 — 0.2초
Q10.say("e4n042", 0.25)                # ……이거 내가 판 돌인데?
Q10.say("e4n043", 0.12)                # 그러니까 반품이야.
Q10.laugh("laugh", 1.0, after=0.4)    # LAUGH↓
Q10.say("e4n101")                      # 반품 접수! 환불은 월요일.
Q10.say("e4n102", 0.12)                # 왜 다들 월요일이야!!
Q10.laugh("laugh", 1.6)
Q10.end(0.3)
C10_CUT = Q10.e("e4n039") + 0.08       # 창틀 와이드 → 냉장고 앞 투샷


def c10_pose(S, t):
    l, h, a = S.larry, S.honey, S.adele
    E = S.extra
    burst = back(lin(t, Q10.s("e4n102") - 0.1, Q10.s("e4n102") + 0.15))
    gap = 0.0
    for lid in ("e4n040", "e4n099", "e4n043"):
        gap = max(gap, HB.env(t, Q10.s(lid) - 0.3, Q10.e(lid) + 0.2, 0.15))
    gap = max(gap, HB.env(t, C10_PEB - 0.2, C10_PEB + 0.7, 0.12))
    door = max(0.1 * gap, burst)
    S.rig_set["fridge_door_pivot"].rotation_euler.z = -R(100) * door
    apt(S, ac="none", heat=1.0, fridge="floor", fridge_light=0.3 * gap + 0.7 * burst)
    if t < C10_CUT:
        # 빈 창틀 구멍으로 래리가 봉투를 끌고 기어 들어옴 → 방석 위에 일어서서 봉투 번쩍
        if t < 0.9:
            S.place(l, -1.0, lerp(3.0, 2.15, ease(lin(t, 0.0, 0.9))), 0, 0.84)
            S.L.larry_pose(l, "stand")
            S.show(E["bodega_bag"], (-1.0, lerp(3.4, 2.55, ease(lin(t, 0.0, 0.9))), 0.95), (R(70), 0, 0), scale=0.75)
        else:
            p = ease(lin(t, 0.9, 1.3))
            S.place(l, LARRY_WIN[0], lerp(2.15, LARRY_WIN[1], p), 0, lerp(0.84, COUCH_Z - 0.02, p) + hop(t, 0.9, 0.4, 0.12))
            S.L.larry_pose(l, back(lin(t, 1.2, 1.5)))
            k = back(lin(t, 1.35, 1.6))
            l.arm_r.rotation_euler.x -= R(80) * k
            l.arm_l.rotation_euler.x -= R(40) * k
            l.arm_l.rotation_euler.y += R(25) * math.sin(t * 12) * k
            S.show(E["bodega_bag"], (0, 0, 0), (0, 0, R(8) * math.sin(t * 9)), parent=l.hand_r, scale=0.75)
        return
    # ---- 냉장고 앞 투샷: 래리(봉투) ↔ 문틈의 아델(V.O.), 허니는 문 옆에 팔짱
    turn = lerp(L_CAM, L_DOOR, 0.55)
    if lspan(Q10, "e4n100", t, 0.05, 0.1):
        turn = lerp(L_CAM, L_DOOR, 0.3)
    S.place(l, LARRY_FR[0], LARRY_FR[1], turn, 0)
    S.L.larry_pose(l, "upright")
    if t < C10_PEB + 0.1:
        k = 0.5 + 0.5 * env_line(Q10, "e4n100", t, 0.12)
        l.arm_r.rotation_euler.x -= R(55) * k
        S.show(E["bodega_bag"], (0, 0, 0), (0, R(15) * math.sin(t * 14) * (k > 0.6), 0), parent=l.hand_r, scale=0.75)
        if lspan(Q10, "e4n041", t):
            l.neck.rotation_euler.x += R(10) * ease(lin(t, Q10.e("e4n041") - 0.4, Q10.e("e4n041") - 0.2))
    else:
        S.show(E["bodega_bag"], (LARRY_FR[0] - 0.24, LARRY_FR[1] + 0.05, 0.0), (0, R(80), R(20)), scale=0.85)
    # 문틈 날개 + 조약돌 → 래리 오른손 → 앞니로 깨묾 → 주머니(사라짐) + 윙크
    peb = E["pebble_bribe"]
    gx, gy = 1.84, -1.36
    p0 = C10_PEB - 0.15
    if p0 < t < p0 + 0.75:
        out = back(lin(t, p0, p0 + 0.2)) * (1 - ease(lin(t, p0 + 0.55, p0 + 0.75)))
        S.show(E["flipper_fake"], (gx, gy, 0.5), (0, R(-10), R(-35)), scale=(0.3 + 0.7 * out, 1, 1))
        if t < p0 + 0.35:
            S.show(peb, (gx - 0.2 * out, gy - 0.12 * out, 0.48))
    if t >= p0 + 0.2 and t < Q10.s("e4n101") + 0.5:
        g = ease(lin(t, p0 + 0.2, p0 + 0.35))
        l.arm_r.rotation_euler.x -= R(40) * g
        if t >= p0 + 0.35:
            bite = ease(lin(t, p0 + 0.35, p0 + 0.5)) * (1 - ease(lin(t, Q10.e("e4n042"), Q10.e("e4n042") + 0.25)))
            l.arm_r.rotation_euler.x -= R(50) * bite
            l.elbow_r.rotation_euler.x -= R(40) * bite
            S.show(peb, (0, 0, 0.01), parent=l.hand_r)
    if lspan(Q10, "e4n101", t, 0.0, 0.2):
        k = back(lin(t, Q10.s("e4n101"), Q10.s("e4n101") + 0.2))
        l.arm_l.rotation_euler.x -= R(70) * k          # 반품 접수! 손 번쩍
    # 허니: 배경에서 냉장고 문(경첩 쪽)에 코를 붙이고 팔짱 → 문이 벌컥 열리며 허니를 밀어냄 (미동 없는 얼굴)
    shove = ease(lin(t, Q10.s("e4n102") - 0.02, Q10.s("e4n102") + 0.18))
    S.place(h, lerp(1.6, 0.92, shove), lerp(-0.78, -0.86, shove), R(90) - R(25) * shove, 0)
    HB.arms_crossed(h, 1.0)
    HB.lean(h, 1.0 - shove, 12)
    HB.lean(h, wobble(t, 3.0, 1.0, 5.0, Q10.s("e4n102") + 0.18), -8)
    if lspan(Q10, "e4n042", t, 0.1, 0.5):
        HB.look_at(h, (LARRY_FR[0], LARRY_FR[1], 0.6), 0.7)
    S.expr(h, {"deadpan": 1.0})
    # 아델: 문 벌컥 → 선반 위에서 일어나 퍼덕 (왜 다들 월요일이야!!)
    if burst > 0.05:
        S.place(a, 2.02, -0.95, R(-90), 0.56)
        HB.adele_pose_flail(a, t, min(1.0, burst), hz=6)
        S.expr(a, {"angry": 1.0})
        S.show(E["jar_fridge"], (2.25, -1.15, 0.556), scale=1.6)


C10_BURST = C((0.55, -2.3, 0.85), (1.65, -0.95, 0.62), 28)


def c10_cam(S, t):
    if t < C10_CUT:
        return WIN_LARRY
    if lspan(Q10, "e4n102", t, 0.15, 1.0):
        return C10_BURST
    if C10_PEB - 0.3 < t < Q10.e("e4n042"):
        return FR_GAP_CU
    return FR_LARRY_TWO


# 컷 11 · 와이드(고정) → 래리 카메라 룩
Q11 = Seq()
Q11.say("e4n044", 0.3)                # ……시원한 소리.
Q11.say("e4n045", 0.12)                # (내레이터) 벌꿀오소리는 한낮 더위를 굴 속에서 피한다.
Q11.say("e4n046", 0.12)                # 남의 집 거실에서?
Q11.say("e4n047", 0.12)                # ……벌꿀오소리는 상관하지 않는다.
C11_TURN = Q11.t + 0.05                # 래리가 천천히 카메라를 돌아봄 — 0.2초
Q11.wait(0.25)
Q11.laugh("big_laugh", 2.8)
Q11.end(0.35)
C11_DIG = (Q11.s("e4n044") + 0.45, Q11.s("e4n046") + 0.2)


def c11_pose(S, t):
    l, h = S.larry, S.honey
    E = S.extra
    d0, d1 = C11_DIG
    hole = "closed" if t < d0 else (lin(t, d0, d0 + 0.6) if t < d0 + 0.6 else "open")
    apt(S, ac="none", heat=1.0, fridge="floor", hole=hole)
    S.show(E["bodega_bag"], (LARRY_FR[0] - 0.24, LARRY_FR[1] + 0.05, 0.0), (0, R(80), R(20)), scale=0.85)
    # 래리: 허니 파는 걸 봄 → 허공(내레이터)에 대고 따짐 → 천천히 카메라 (LARRY_LOOK)
    to_h = face_dir(HOLE[0] - LARRY_FR[0], HOLE[1] - LARRY_FR[1])
    to_cam = face_dir(LARRY_LOOK.loc[0] - LARRY_FR[0], LARRY_LOOK.loc[1] - LARRY_FR[1])
    turn = lerp(L_CAM, to_h, ease(lin(t, 0.3, 0.7)))
    turn = lerp(turn, L_CAM, ease(lin(t, Q11.s("e4n046") - 0.2, Q11.s("e4n046") + 0.2)))
    turn = lerp(turn, to_cam, ease(lin(t, C11_TURN, C11_TURN + 0.55)))
    S.place(l, LARRY_FR[0], LARRY_FR[1], turn, 0)
    S.L.larry_pose(l, "upright")
    if lspan(Q11, "e4n046", t, 0.1, 0.3):
        tk = back(lin(t, Q11.s("e4n046"), Q11.s("e4n046") + 0.25))
        l.arm_r.rotation_euler.x -= R(60) * tk
        l.arm_l.rotation_euler.x -= R(60) * tk
        l.neck.rotation_euler.x -= R(14) * tk          # 허공(위)을 봄
    elif Q11.s("e4n045") < t < Q11.s("e4n046"):
        l.neck.rotation_euler.x -= R(10) * ease(lin(t, Q11.s("e4n045") + 0.8, Q11.s("e4n045") + 1.3))
    # 허니: 귀 홱 → 바닥을 파서 대사하는 동안 점점 들어감
    dig_at = (HOLE[0] + 0.3, HOLE[1])
    if t < d0:
        S.place(h, dig_at[0], dig_at[1], R(-90), 0)
        snap = back(lin(t, 0.1, 0.3))
        honey_head(S, pitch=22 * snap, yaw=-20 * snap)
        S.expr(h, {"deadpan": 0.5, "wide": 0.6 * snap})
    else:
        d = ease(lin(t, d0 + 0.3, d1))
        jit = 0.01 * math.sin(t * 60) * (t < d1)
        S.place(h, lerp(dig_at[0], HOLE[0] + 0.05, d) + jit, lerp(dig_at[1], HOLE[1], d), R(-90) + jit * 3,
                -0.95 * ease(lin(t, d0 + 0.35, d1)))
        HB.dig(h, ease(lin(t, d0, d0 + 0.25)), t, hz=5.0)
        h.root.rotation_euler.x = R(35) * ease(lin(t, d0 + 0.3, d0 + 0.9))
        S.expr(h, {"deadpan": 1.0})
    dirt_spray(S, t, d0, d1 - 0.2, (HOLE[0], HOLE[1], 0.02), up=0.9, back_dir=(0.6, -0.4))


def c11_cam(S, t):
    if t >= C11_TURN - 0.05:
        return LARRY_LOOK
    return DIG_WIDE


# ====================================================================== 컷 리스트
CUTS = [
    Cut("c01", Q1.dur, c01_pose, C01_CAM, lines=Q1.lines, cues=Q1.cues,
        sfx=[(0.0, "ac_hum", C01_DIE), (C01_DIE, "ac_die"), (C01_DIE + 0.3, "creak")],
        music=[(0.0, "heatwave_cue")],
        note="에어컨 끌어안고 고백 → 에어컨 사망, 눈테 확대 → 자기야아!! 할부 남았잖아!"),
    Cut("c02", Q2.dur, c02_pose, switch((0.0, C02_CPR), (C02_FALL[0] - 0.12, C02_CAM)), lines=Q2.lines, cues=Q2.cues,
        sfx=[(C02_PUMPS[0], "thud"), (C02_PUMPS[1], "thud"), (C02_FALL[0] - 0.05, "metal_slide", 0.4), (C02_FALL[1], "box_thud"),
             (C02_FALL[1] + 0.05, "squawk"), (C02_H_IN[0] + 0.55, "step"), (C02_H_IN[0] + 0.6, "gulp")],
        note="CPR 하나 둘 셋 → 허니가 밖에서 에어컨을 밀어 아델을 덮침 → 밟고 지나감 '너.'"),
    Cut("c03", Q3.dur, c03_pose, c03_cam, lines=Q3.lines + TITLE_LINES, cues=Q3.cues,
        sfx=[(C03_TAP + 0.2, "knock")],
        note="버터 인서트 → 투샷 → 온도계 101°F → 화씨 → 더위 먹고? (+ 타이틀 위 래리 협찬 V.O.)"),
    # ---- 타이틀 카드 (5초, 대본 컷 4) ----
    Cut("c05", Q5.dur, c05_pose, c05_cam, lines=Q5.lines, cues=Q5.cues,
        sfx=[(q, "peck") for q in C05_PECKS] + [(b, "knock") for b in C05_BANGS],
        note="라디에이터 배관 쪼기 → 쾅쾅쾅 튀어 오름 → 요일 전쟁 월→화 → 셋까지밖에 못 세는데"),
    Cut("c06", Q6.dur, c06_pose, C06_CAM, lines=Q6.lines, cues=Q6.cues,
        sfx=[(0.1, "ac_hum", Q6.e("e4n021") + 0.3), (Q6.e("e4n024") + 0.02, "thud")],
        note="배관 너머 위이잉 + 성에 → 냉장고야 → 수요일! → 부리 막기"),
    Cut("c07", Q7.dur, c07_pose, c07_cam, lines=Q7.lines, cues=Q7.cues,
        sfx=[(0.5, "thud"), (Q7.s("e4n027") - 0.05, "squawk"), (Q7.s("e4n027"), "flap"), (0.0, "slurp", 2.0)],
        note="소파 등받이에 쓰러짐 / 치킨 / 반반 / 사자도 그늘 양보 / 이빨로"),
    Cut("c08", Q8.dur, c08_pose, FREEZER_POV, lines=Q8.lines, cues=Q8.cues,
        sfx=[(0.0, "fridge_open"), (0.2, "freezer_hum", 2.0), (Q8.e("e4n035") + 0.05, "splash")],
        note="냉동실 POV: 각얼음 '……그거 내 돌이야?' → 주르륵 녹음"),
    Cut("c09", Q9.dur, c09_pose, c09_cam, lines=Q9.lines, cues=Q9.cues,
        sfx=[(0.35, "whoosh"), (0.75, "whoosh"), (1.15, "knock"), (1.1, "whoosh"), (1.5, "box_thud"), (1.6, "flap"),
             (C09_SLAM, "door_slam")],
        note="음식 투척(피클이 허니 이마) → 꿀 인질, 선반 → 펭귄 한 마리만 더 → 문 탁 → 꿀 목소리 → 상관없어(눈 파르르)"),
    Cut("c10", Q10.dur, c10_pose, c10_cam, lines=Q10.lines, cues=Q10.cues,
        sfx=[(0.2, "window_slide"), (1.2, "thud"), (Q10.s("e4n100") + 0.2, "splash"), (C10_PEB + 0.25, "peck"),
             (Q10.s("e4n102") - 0.1, "fridge_open")],
        note="래리 창틀 진입 '무더위 특가' → 남극 브루클린점 → 물은 덤 → 조약돌 반품 → 왜 다들 월요일이야!!"),
    Cut("c11", Q11.dur, c11_pose, c11_cam, lines=Q11.lines, cues=Q11.cues,
        sfx=[(0.05, "ac_hum", 0.6), (C11_DIG[0], "wood_crack"), (C11_DIG[0] + 0.05, "scrub", C11_DIG[1] - C11_DIG[0])],
        note="위이잉에 귀 홱 → 허니가 바닥을 파고 사라짐 → 내레이터 vs 래리 → 래리 카메라 룩 (1막 버튼)"),
]


# ---- 파트 2 (작가 2): ep4_part2.py 의 CUTS (범퍼 A c12 ~) 를 붙인다
try:
    from ep4_part2 import CUTS as _P2
    CUTS += _P2
except ImportError:
    pass
