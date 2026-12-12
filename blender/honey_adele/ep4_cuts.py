"""4화 — The One With the Heat Wave (폭염). 컷 정의 (engine.py 가 렌더).

  작가 1 (이 파일): setup(S) + 공용 헬퍼 + 콜드오픈 c01~c04 (TITLE_AFTER="c04") + 1막 c06~c14.
  작가 2: ep4_part2.py 에 CUTS = [...] (c15~c25) 를 쓰면 이 파일 끝의 훅이 자동으로 붙인다.
          ep4_part2.py 에서는  `from ep4_cuts import *`  로 헬퍼를 가져다 쓴다
          (이 파일 끝의 훅이 ep4_part2 를 import 하므로 순환 import 는 안전하다: 헬퍼는 모두 훅보다 위에 정의됨).

======================================================================================================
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
                hole_set(S, "closed"|"open"|p 0..1(파편이 튀는 중)). 열린 상태 = 마루 조각이 구멍 주변에 흩어짐.
  ice           각얼음 8개 [ob]  (S.show 로 배치, 크기 4.5cm)
  ice_tray      얼음 틀 (각얼음 6칸)
  fog           냉기 카드 4장 [ob] — fog_set(S, t, origin, amt) : 냉장고 문에서 흘러내리는 김
  milk, pickles, pizza, jar_fridge(=꿀단지)   냉장고 내용물. fridge_contents(S, "in"|"floor"|"none", keep_jar=True)
  bodega_bag    'BODEGA ICE' 얼음 봉투 (원점=손잡이 매듭) / trash_bag 래리의 쓰레기봉투 (원점=바닥)
  flipper_fake  냉장고 문틈으로 나오는 가짜 날개 (원점=어깨쪽 끝, -X 방향으로 뻗음)
  big_claws     허니의 10cm 앞발톱 5개 dict(root, claws) — claws_set(S, ext 0..1)
  dirt          흙 파편 16개 [ob] — dirt_spray(S, t, t0, t1, center) 로 분출 (컷 14, 21 재사용)
  honey_drip    꿀 줄기 (원점=위 끝, -Z 로 흘러내림, 길이 0.12)
  ac_new        새 에어컨 (흰색, 'MAX' 다이얼) dict(root, dial) — dial.rotation_euler.y 로 돌림 (MAX = R(-130))
  ac_sarko      사르코의 에어컨 (회갈색) + 전기 코드(꼬리처럼 뒤로 0.9m) dict(root, cord)
  sarko_hand    사르코의 손(소매 포함, 원점=손목, 손가락 +X 방향) / wrench 렌치(원점=손잡이 끝)
  icicles       라디에이터 고드름 root (태그) — apt(S, frost=1) 이면 표시 + 창에 서리 + cold 조명
  frost_win     창 서리 판 2장 [ob]
  blanket       허니 담요 (원점=허니 등 위에 얹는 중심, 허니 몸통 크기에 맞춤) — S.show(blanket, parent=S.honey.root, loc=(0,0.18,0))
  scarf         래리 목도리 (원점=목 중심) — S.show(scarf, parent=S.larry.neck, loc=(0,0,0))
  heater        소형 히터 (원점=바닥 중심, 앞=-Y, 빨간 코일 발광)
  honey_frost   허니 콧수염 고드름+망토 서리 root — S.show(honey_frost, parent=S.honey.head, loc=(0,0,0))
  frozen_brick  꽁꽁 언 꿀 벽돌 (8x6x5cm, 원점=중심)
  screw_N       나사 3개 (N=0,1,2) 냉장고 내부 세트 뒤판에서 떨어지는 것

[세트 F: 냉장고 내부 (치팅 세트, 원점 FX=(40,0,0))]  S.extra["fridge_int"] = dict(
      origin, shelf_z=0.50 (아델이 엎드리는 유리 선반 윗면), back_pivot(뒤판 피벗: 아래 모서리, rotation_euler.x
      음수 = 안쪽(-Y)으로 넘어짐), screws=[3 고정 나사 오브젝트], screw_home=[(x,y,z)],
      bulb_light(POINT), bulb(발광 메시), needle(온도계 바늘 피벗, rotation_euler.y: 0=-30°F 근처 .. 아래 표 참고),
      tunnel(뒤판 뒤 흙굴), cams={...})
   fridge_int_set(S, light=0..1, back=0..1(뒤판 열림), needle=0..1(온도 바늘: 0=차가움, 1=더움), screws=0..3(빠진 개수))
   내부: x -0.45..0.45, 뒤판 y=0.62, 바닥 z 0, 천장 z 1.35, 앞(카메라 쪽 -Y)이 열려 있음(문 테두리 고무 패킹이 보임).
   아델 자리: S.place(S.adele, FX+0.05, 0.42, R(0)) + S.adele_body(tilt=R(88), lift=shelf_z+0.14) → 엎드림(머리 -Y)
   허니 얼굴: 뒤판 구멍(흙굴 바닥 z 0.525)에서 -Y 를 보게: S.place(S.honey, FX, 1.05, 0, z=0.53)  (몸은 굴 속에 숨음)
   카메라:  wide  Cam((FX+0.0, -1.05, 0.78), (FX, 0.35, 0.66), 26)
            adele Cam((FX-0.12, -0.55, 0.72), (FX+0.02, 0.3, 0.66), 40)
            honey Cam((FX+0.3, -0.05, 0.9), (FX, 0.66, 0.65), 40)   (아델 몸 위·오른쪽에서 뒤판 구멍을 봄)
            therm Cam((FX+0.25, 0.10, 0.95), (FX+0.43, 0.25, 0.98), 50)

[세트 H: 지하 복도·계단·관리인 문 (원점 HX=(80,0,0))]  S.extra["hall"] = dict(
      origin, door_x=0.45 (관리인 문 중심 x, 로컬), door_y=1.55 (문 앞면), gap_light, bulb_light,
      rail=[(x,y,z)...] (난간 손잡이 폴리라인: 위→아래, 아델이 배로 타는 선), rail_end, floor_spot (허니가 뚫고 나오는 자리),
      bulge (바닥 불룩 메시, 원점=바닥 위 중심; scale z 0..1), hole (구멍 원판), chunks=[콘크리트 조각 10개], cams={...})
   hall_set(S, bulge=0..1, hole=False|True|p(0..1 터지는 중), gap=0..1(문틈 찬바람 빛 세기))
   바닥 z=0(콘크리트). 뒷벽 y=1.6 (-Y 를 봄). 계단: x -2.4(위, z 2.0) → x -0.75(아래, z 0), y 0.95..1.5.
   난간은 y=0.90, 계단 앞쪽. 문 밑 틈 높이 4cm 로 푸른 빛이 샌다.
   아델이 문 앞 틈에 엎드림: S.place(S.adele, HX+0.45, 1.05, R(180)) + adele_body(tilt=R(88), lift=0.13)  (머리 +Y=문쪽)
   카메라:  high  Cam((HX-0.6, -1.6, 2.4), (HX-1.2, 1.1, 0.9), 24)       계단 하이앵글
            low   Cam((HX+0.1, -0.2, 0.12), (HX+0.4, 1.4, 0.15), 24)     바닥 로우앵글 (컷 20)
            two   Cam((HX+0.05, -1.25, 0.62), (HX+0.3, 1.2, 0.45), 32)    투샷 (아델 + 문)
            gap   Cam((HX+0.95, 1.2, 0.08), (HX+0.45, 1.55, 0.03), 40)    문틈 인서트 (옆에서)

[거실 카메라 추천]  (모두 +Y 를 바라봄, 세로 프레임)
   ac_wide   Cam((0.35, 0.2, 1.05), (-1.0, 2.1, 0.85), 30)     에어컨 창 3/4 와이드
   win_wide  Cam((-1.0, -0.75, 0.95), (-1.0, 2.2, 0.9), 28)   에어컨 창 정면 와이드 (컷 3, 12, 22)
   couch_two Cam((-1.1, 0.25, 0.95), (-1.15, 1.8, 0.78), 32)  소파/에어컨 투샷
   kitchen   Cam((0.15, -2.35, 0.95), (1.55, -0.7, 0.55), 28)  냉장고 와이드 (컷 11, 14; 바닥 구멍 보임)
   fridge_pov Cam((2.3, -0.95, 0.62), (1.4, -0.95, 0.58), 28)  냉장고 안 POV (문 열림 + fridge_light)
   radiator  Cam((0.55, 1.0, 0.75), (1.1, 2.25, 0.5), 35)
   therm_cu  Cam((-0.33, 2.05, 1.22), (-0.33, 2.49, 1.22), 50)
======================================================================================================
"""
import math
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
TITLE_AFTER = "c04"

FX = 40.0          # 냉장고 내부 세트 원점 x
HX = 80.0          # 지하 복도 세트 원점 x
HOLE = (1.15, -0.95)
AC_HOME = (-1.0, 2.6, 0.805)
THERM = (-0.33, 2.49, 1.22)
BUTTER = (2.12, -0.33, 0.94)
COUCH_Z = 0.49
PILE = (1.25, 0.95)


def L(n, t):
    return (f"e4l{n:03d}", t)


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


# ====================================================================== 콜드 오픈
ADELE_AC = (-1.0, 1.9)       # 소파 위, 에어컨에 얼굴 박는 자리


def adele_at_ac(S, t, lean=1.0, press=0.0):
    a = S.adele
    S.place(a, ADELE_AC[0], ADELE_AC[1], R(180), COUCH_Z)
    S.adele_body(tilt=R(30) * lean + R(6) * press, lift=0.0)
    adele_head(S, pitch=-22 * lean)


def c01_pose(S, t):
    apt(S, ac="window", heat=1.0, butter=lerp(0.15, 0.75, ease(lin(t, 0.0, 1.3))))
    a = S.adele
    E = S.extra
    # 에어컨 덜덜
    dx, dz = shake(t, 0.004)
    ac_place(S, (AC_HOME[0] + dx, AC_HOME[1], AC_HOME[2] + abs(dz)), (0, 0, 0))
    adele_at_ac(S, t)
    # 날개 쫙 벌림 (열 배출), 조금씩 떨림
    fl(S, 72 + 4 * math.sin(t * 9), 72 + 4 * math.sin(t * 9 + 1))
    S.adele_body(roll=R(2) * math.sin(t * 3))
    S.expr(a, {"sleepy": 0.6, "shock": 0.2} if t < 3.0 else {"sleepy": 0.35, "angry": 0.2})
    pant(S, t, [(1.5, 4.15)], 0.55)
    # 대사 중 살짝 에어컨을 쓰다듬듯 날개 하나를 앞으로
    if 1.5 < t < 4.3:
        k = ease(lin(t, 1.5, 2.0)) * (1 - ease(lin(t, 4.0, 4.3)))
        fl(S, 72 - 30 * k, 72, fwd=0, fwd_r=0)
        HB.adele_flip(a, "l", 72 - 40 * k, 70 * k)
        # 대사 중 뺨을 송풍구에 대고 얼굴을 카메라 쪽으로 (눈테·부리 읽히게)
        adele_head(S, yaw=-40 * k, pitch=-14, roll=-10 * k)


def c01_cam(S, t):
    if t < 1.25:
        bx, by, bz = BUTTER
        return C((bx - 0.5, by - 0.12, bz + 0.2), (bx, by, bz + 0.03), 50)
    k = ease(lin(t, 1.25, 5.2))
    # 감독: 뒤통수만 보이던 앵글 → 오른쪽 옆(벽쪽)에서 프로필 3/4: 송풍구에 뺨을 댄 얼굴이 보이게
    return C((lerp(-0.12, -0.18, k), lerp(1.74, 1.8, k), 1.06), (-1.0, 2.26, 0.9), 34 + 3 * k)


def c02_pose(S, t):
    apt(S, ac="window", heat=1.0, butter=0.8)
    a = S.adele
    # 에어컨: 퉁(0.1) 퉁(0.5) 끼이익(0.85~1.2) → 정지
    jolt = math.exp(-((t - 0.12) * 14) ** 2) + math.exp(-((t - 0.52) * 14) ** 2)
    sq = (0.85 < t < 1.2) * 0.003 * math.sin(t * 90)
    ac_place(S, (AC_HOME[0] + sq, AC_HOME[1], AC_HOME[2] + 0.012 * jolt), (R(1.5) * jolt, 0, 0))
    # 마지막 CPR 단계: 날개로 꾹 꾹 꾹 (하나 3.1 둘 3.6 셋 4.05) → 숨 쉬어 (4.5~5.2) 부리를 송풍구에
    pumps = [3.15, 3.62, 4.08]
    pr = sum(math.exp(-((t - p) * 9) ** 2) for p in pumps)
    blow = ease(lin(t, 4.45, 4.7)) * (1 - ease(lin(t, 5.35, 5.6)))
    lean = 1.0 if t < 1.25 else lerp(0.45, 1.0, max(pr, blow))
    adele_at_ac(S, t, lean=lean, press=pr)
    if t < 1.25:
        fl(S, 72, 72)
        S.expr(a, {"sleepy": 0.5})
        pant(S, t, [], 0.5)
    elif t < 2.85:
        # 눈테 확대 → "……친구야?"
        k = back(lin(t, 1.25, 1.55))
        fl(S, 72 - 50 * k, 72 - 50 * k)
        S.expr(a, {"wide": k, "shock": 0.3 * k})
        # 송풍구에서 고개를 떼고 카메라 쪽으로 반쯤 돌려 눈테가 보이게 (……친구야?)
        tk = ease(lin(t, 1.3, 1.6))
        adele_head(S, yaw=-55 * tk, pitch=-6, roll=-12 * ease(lin(t, 1.6, 2.4)))
    else:
        # CPR: 두 날개를 앞으로 겹쳐 대고 누르기
        fl(S, 25, 25, fwd=80 + 10 * pr, fwd_r=80 + 10 * pr)
        S.expr(a, {"angry": 0.8, "wide": 0.3})
        adele_head(S, pitch=-14 - 10 * blow)
        if blow > 0.5 and not (4.5 < t < 5.3):
            pass
    S.adele_body(roll=0.0)


def c02_cam(S, t):
    if t < 1.25:
        return C((-0.5, 1.6, 1.02), (-1.0, 2.25, 0.96), 34)
    # 감독: CPR 을 등 뒤가 아닌 옆에서 (c01 과 같은 축, 프로필 3/4)
    return C((-0.06, 1.74, 1.12), (-1.0, 2.26, 0.92), 30)


AC_TOP = (-0.86, 1.95, 0.93)          # 소파 위로 떨어진 에어컨 윗면 (허니가 잠깐 밟고 지나감)
H_COUCH = (-0.36, 1.7)                # 허니: 소파 오른쪽 끝 방석 위에 선다 (에어컨 시체 오른쪽)
ADELE_COUCH = (-1.42, 1.68)           # 아델: 소파 왼쪽 방석 위에 선다
H_AC_FACE = face_dir(-0.7, -1.0)       # 허니: 아델 쪽 + 카메라 쪽 3/4
A_COUCH_FACE = face_dir(0.7, -1.0)
DOOR_PT = (-2.6, 0.6, 0.9)
H_HEAD_C = (H_COUCH[0], H_COUCH[1], COUCH_Z + 0.52)
A_HEAD_C = (ADELE_COUCH[0], ADELE_COUCH[1], COUCH_Z + 0.48)
COUCH_MASTER = C((-0.89, -0.62, 1.3), (-0.89, 1.7, 0.78), 30)   # 감독: 아델이 왼쪽 끝에 잘림 → 뒤로 빼서 둘 다 여유 있게
COUCH_MED_H = C((-0.82, 0.62, 1.02), (-0.4, 1.7, 0.84), 34)     # 아델 쪽(왼앞)에서 허니 3/4 정면
COUCH_MED_A = C((-0.92, 0.6, 1.0), (-1.4, 1.68, 0.8), 34)       # 허니 쪽(오른앞)에서 아델 3/4 정면


def honey_on_couch(S, t, turn=H_AC_FACE):
    """허니가 소파 오른쪽 방석 위에 두 발로 서 있음."""
    S.place(S.honey, H_COUCH[0], H_COUCH[1], turn, COUCH_Z + 0.035)   # 쿠션(던짐 베개) 위


def jar_in_paw(S, side="r", amt=1.0):
    """녹은 꿀단지를 한 손에 (가슴 앞)."""
    h = S.honey
    jar = S.prop("honey_jar", key="jar_melt", fill=0.55, lid_on=False)
    sx = -1 if side == "l" else 1
    HB.reach(h, side, (sx * 0.07, -0.15, 0.03), pole=(1.0, 0.4, -0.6), amt=amt)
    HB.hold(h, side, jar, loc=(0, -0.035, -0.03), rot=(R(90), 0, 0), scale=1.2)
    return jar


def c03_pose(S, t):
    a, h = S.adele, S.honey
    apt(S, ac="none", heat=1.0, butter=0.85)
    # 에어컨이 바깥에서 밀려 들어와 소파 위로 쿵 (0.1~0.55), 튕김
    s = ease(lin(t, 0.1, 0.55)) if t < 0.55 else 1.0
    if t < 0.1:
        ac_place(S, AC_HOME)
    elif t < 0.55:
        y = lerp(AC_HOME[1], 1.98, s)
        z = lerp(AC_HOME[2], 0.555, s ** 2.2) + 0.22 * math.sin(math.pi * s)
        ac_place(S, (lerp(AC_HOME[0], -0.82, s), y, z), (R(-40) * s, R(5) * s, R(12) * s))
    else:
        b = hop(t, 0.55, 0.22, 0.05)
        ac_place(S, (-0.82, 1.98, 0.555 + b), (R(-14) - R(8) * math.sin(math.pi * lin(t, 0.55, 0.8)), R(5), R(12)))
    # ---- 아델: 에어컨이 덮치자 왼쪽 방석으로 펄쩍 → 두 발로 서서 허니와 마주 봄
    jump = back(lin(t, 0.15, 0.5))
    ax = lerp(ADELE_AC[0], ADELE_COUCH[0], jump)
    ay = lerp(ADELE_AC[1], ADELE_COUCH[1], jump)
    S.place(a, ax, ay, lerp(R(180), A_COUCH_FACE, ease(lin(t, 0.35, 0.9))), COUCH_Z + hop(t, 0.12, 0.45, 0.28))
    if t < 1.0:
        HB.adele_pose_flail(a, t, 1.0, hz=6)
        S.expr(a, {"shock": 1.0})
        S.adele_body(tilt=R(24) * (1 - jump))
    elif t < 2.8:
        # "에어컨이 죽었어!" — 에어컨을 날개로 가리킴
        HB.adele_pose_point(a, "r", (-0.82, 1.98, 0.6), HB.env(t, 1.0, 2.7, 0.15))
        HB.look_at(a, (-0.82, 1.98, 0.75), 1.0)
        HB.adele_pose_flail(a, t, 0.35 * HB.env(t, 1.0, 2.7, 0.15), hz=4)
        S.expr(a, {"angry": 0.7, "shock": 0.3})
    elif t < 4.8:
        # "방금 죽였어." — 더블테이크: 허니 → 에어컨 → 허니
        tgt = H_HEAD_C
        if 3.45 < t < 3.85:
            tgt = (-0.82, 1.98, 0.55)
        HB.look_at(a, tgt, 1.0)
        fl(S, 20, 20)
        S.expr(a, {"shock": 0.8 * ease(lin(t, 3.4, 3.6)), "angry": 0.3})
    elif t < 5.7:
        # "왜?!" — 날개 번쩍 + 살짝 뜀
        k = back(lin(t, 4.8, 5.0))
        HB.adele_pose_shrug(a, 0.4 * k)
        fl(S, 20 + 110 * k, 20 + 110 * k, amt=1.0)
        S.adele_body(lift=0.04 * k * (1 - ease(lin(t, 5.3, 5.7))))
        HB.look_at(a, H_HEAD_C, 1.0)
        S.expr(a, {"angry": 1.0})
    else:
        # "문보다 가까워." — 허리에 날개, 노려봄 → 카메라로 고개 (테이크)
        HB.adele_pose_hands_on_hips(a, HB.env(t, 6.6, None, 0.3))
        HB.look_at(a, H_HEAD_C, 1.0)
        HB.look_at(a, COUCH_MASTER.loc, HB.env(t, 7.6, None, fade=0.15))
        S.expr(a, {"angry": 0.6, "deadpan": 0.6} if t > 7.6 else {"angry": 0.8, "shock": 0.2})
    # ---- 허니: 창틀 구멍으로 기어 들어옴(1.0~1.9) → 에어컨 위로 올라섬(1.9~2.3) → 오른쪽 방석으로 폴짝(2.3~2.75)
    jar = S.prop("honey_jar", key="jar_melt", fill=0.55, lid_on=False)
    if t < 1.0:
        S.place(h, -1.0, 3.3, 0, 0.8)
    elif t < 2.3:
        p1 = ease(lin(t, 1.0, 1.9))
        p2 = ease(lin(t, 1.9, 2.3))
        y = lerp(lerp(3.1, 2.42, p1), AC_TOP[1], p2)
        z = lerp(0.82, AC_TOP[2], p2) + hop(t, 1.9, 0.4, 0.1)
        S.place(h, lerp(-1.0, AC_TOP[0], p2), y, R(50) * p2, z)
        HB.dig(h, 1.0 - p2, t, hz=2.2)          # 네발로 기다 → 일어섬
    elif t < 2.75:
        p = ease(lin(t, 2.3, 2.75))
        S.place(h, lerp(AC_TOP[0], H_COUCH[0], p), lerp(AC_TOP[1], H_COUCH[1], p),
                lerp(R(50), H_AC_FACE, p), lerp(AC_TOP[2], COUCH_Z + 0.035, p) + hop(t, 2.3, 0.45, 0.14))
        HB.lean(h, 0.6 * math.sin(math.pi * p), -12)
    else:
        honey_on_couch(S, t)
    if t < 2.95:
        S.show(jar, (0, -0.2, -0.035), (R(100), 0, 0), parent=h.head, scale=1.2)   # 입에 문 녹은 꿀단지
    else:
        jar_in_paw(S, "r", ease(lin(t, 2.95, 3.3)))
        # "문보다 가까워." — 왼손으로 현관문을 가리킴 (고개는 아델에게 그대로)
        HB.point(h, "l", DOOR_PT, HB.env(t, 5.85, 7.3, 0.2), look=False)
        HB.look_at(h, A_HEAD_C, 0.9)
        HB.look_at(h, DOOR_PT, 0.5 * HB.env(t, 5.9, 6.6, 0.15))
    if 2.75 < t < 3.6:   # 착지 후 입에서 단지 빼며 고개 끄덕
        honey_head(S, pitch=8 * math.sin(math.pi * lin(t, 2.75, 3.6)))
    S.expr(h, {"deadpan": 1.0})
    if t > 2.6:
        drip = S.extra["honey_drip"]
        S.show(drip, snout_pt(h, 0.05, 0.06), (0, 0, 0), scale=(1, 1, 0.4 + 0.3 * math.sin(t * 2) ** 2))


c03_cam = switch((0.0, COUCH_MASTER), (2.85, COUCH_MED_H), (4.75, COUCH_MASTER), (5.7, COUCH_MED_H), (7.4, COUCH_MASTER))


def c04_pose(S, t):
    a, h = S.adele, S.honey
    apt(S, ac="couch", heat=1.0, butter=0.9, therm=101 + 0.6 * math.sin(t * 13))
    # ---- 허니: 오른쪽 방석 위에 서서 꿀단지. 돌아서서 벽 온도계 봄(0.15~2.0) → 아델 → '화씨야' 한쪽 으쓱 → 카메라 보고 얼음
    look = ease(lin(t, 0.15, 0.6)) * (1 - ease(lin(t, 1.9, 2.3)))
    honey_on_couch(S, t, lerp(H_AC_FACE, face_dir(0.0, 1.0) - R(360), look))
    jar_in_paw(S, "r")
    HB.look_at(h, A_HEAD_C, 0.9 * (1 - look))
    HB.look_at(h, THERM, look)
    HB.shrug(h, 0.8 * HB.env(t, 4.15, 5.4, 0.2), side="l")
    HB.look_at(h, COUCH_MASTER.loc, HB.env(t, 8.2, None, fade=0.15))
    S.expr(h, {"deadpan": 1.0})
    drip = S.extra["honey_drip"]
    S.show(drip, snout_pt(h, 0.05, 0.06), (0, 0, 0), scale=(1, 1, 0.4 + 0.3 * math.sin(t * 2) ** 2))
    # ---- 아델: 방석 위에 서서
    S.place(a, ADELE_COUCH[0], ADELE_COUCH[1], A_COUCH_FACE, COUCH_Z)
    hl = H_HEAD_C
    if t < 2.0:
        S.expr(a, {"angry": 0.5, "sleepy": 0.3})
        fl(S, 60, 60)
        HB.look_at(a, hl, 0.7)
        pant(S, t, [], 0.5)
    elif t < 4.1:
        # 101도?! 나 끓는 거야?! — 날개 번쩍 → 자기 배를 내려다보며 패닉
        k = back(lin(t, 2.0, 2.25))
        S.expr(a, {"shock": 1.0})
        HB.look_at(a, hl, 1.0 - ease(lin(t, 2.9, 3.2)))
        if t < 3.0:
            fl(S, 60 + 60 * k, 60 + 60 * k)
        else:
            HB.adele_pose_shrug(a, 1.0)
            HB.head(a, up=-30 * ease(lin(t, 3.0, 3.25)), turn=18 * math.sin(t * 7))
        S.adele_body(lift=hop(t, 2.0, 0.3, 0.05))
    elif t < 5.85:
        # '화씨야.' — 고개 갸웃
        S.expr(a, {"shock": 0.4, "angry": 0.4})
        fl(S, 40, 40)
        HB.look_at(a, hl, 1.0)
        a.head.rotation_euler.y += R(-15) * ease(lin(t, 4.3, 4.6))
    else:
        # 화씨가 누군데! (5.9) 데려와! (6.85, 허니 가리킴) 꽈아아악! (7.5, 날개 퍼덕 + 고개 젖힘)
        e = ease(lin(t, 5.9, 8.4))
        S.expr(a, {"angry": 1.0, "shock": 0.3 * e})
        if t < 7.5:
            HB.adele_pose_hands_on_hips(a, HB.env(t, 5.9, 6.8, 0.2, 0.15))
            HB.adele_pose_point(a, "r", hl, HB.env(t, 6.8, None, 0.15))
            fl_k = HB.env(t, 6.8, None, 0.15)
            HB.adele_flip(a, "l", 40, 0, amt=fl_k)
            S.adele_body(lift=hop(t, 6.85, 0.25, 0.04))
            HB.look_at(a, hl, 1.0)
        else:
            HB.adele_pose_flail(a, t, 1.0, hz=6)
            HB.head(a, up=35 * ease(lin(t, 7.5, 7.7)))
            S.adele_body(tilt=R(-14) * ease(lin(t, 7.5, 7.7)), lift=hop(t, 7.5, 0.35, 0.08))


def c04_cam(S, t):
    if 0.25 <= t < 2.0:
        x, y, z = THERM
        k = ease(lin(t, 0.25, 2.0))
        return C((x - 0.02, y - 0.48 + 0.08 * k, z - 0.02), (x, y, z), 50)
    if t >= 8.05:   # 꽈아아악 → 마스터로: 허니가 카메라 보고 얼음
        return COUCH_MASTER
    if t >= 5.85:
        return COUCH_MED_A
    if 4.1 <= t < 5.85:   # '화씨야.' 허니 미디엄
        return COUCH_MED_H
    return COUCH_MASTER


# ====================================================================== 1막
RAD = (1.15, 2.1)


def c06_pose(S, t):
    a = S.adele
    apt(S, ac="floor", heat=1.0)
    # 감독: 라디에이터에 등만 보이던 배치 → 배관 쪽으로 몸을 옆으로 틀어(프로필~3/4) 얼굴·삿대질이 카메라에 읽히게
    cheat = R(-110) * ease(lin(t, 0.6, 1.0)) - R(20) * ease(lin(t, 3.7, 3.95))
    S.place(a, RAD[0], RAD[1], R(180) + cheat, 0)
    # 쪼기 (0.05 0.3 0.55) — 배관을 땅땅땅
    pk = [0.08, 0.32, 0.56]
    p = sum(math.exp(-((t - q) * 16) ** 2) for q in pk)
    if t < 0.75:
        S.adele_body(tilt=R(18 + 22 * p))
        adele_head(S, pitch=20 * p)
        fl(S, 30, 30)
        S.expr(a, {"angry": 1.0})
    elif t < 3.75:
        # 사르코 V.O. — 배관에 귀를 대고 듣는다
        k = ease(lin(t, 0.75, 1.1))
        S.adele_body(tilt=R(8) * k, roll=R(-14) * k)   # 몸을 틀었으니 크게 숙이면 화면 밖 → 고개만 배관 쪽
        adele_head(S, yaw=25 * k, pitch=22, roll=-25 * k)
        S.expr(a, {"angry": 0.5, "wide": 0.5} if t > 2.9 else {"angry": 0.6})
        fl(S, 35, 35)
        pant(S, t, [], 0.3)
    elif t < 5.55:
        # 오늘 금요일이에요! — 배관에 대고 고함
        k = back(lin(t, 3.75, 3.95))
        S.adele_body(tilt=R(10) * k)
        adele_head(S, yaw=15, pitch=12)
        S.expr(a, {"angry": 1.0})
        fl(S, 30 + 40 * k, 30 + 40 * k)
        # 배관(아래층 사르코)을 날개로 삿대질하며 고함
        HB.adele_pose_point(a, "r", (RAD[0] + 0.05, RAD[1] + 0.3, 0.15), back(lin(t, 3.8, 4.05)), look=False)
        HB.adele_flip(a, "r", 60 + 15 * math.sin(t * 14), 50, amt=0.25 * (t > 4.05))
    else:
        # 그러니까 월요일! → 천천히 카메라로 고개 (테이크)
        k = ease(lin(t, 6.9, 7.3))
        S.adele_body(tilt=R(10) * (1 - k))
        S.place(a, RAD[0], RAD[1], R(50) - R(20) * k, 0)
        S.expr(a, {"deadpan": 0.6 + 0.4 * k, "angry": 0.4})
        fl(S, 25, 25)
        HB.adele_pose_hands_on_hips(a, HB.env(t, 7.0, None, 0.3))
        HB.look_at(a, RAD_CAM.loc, k)


def c07_pose(S, t):
    a = S.adele
    apt(S, ac="floor", heat=1.0)
    base = face_dir(-0.55, -0.8)
    S.place(a, RAD[0] + 0.02, RAD[1] - 0.12, base, 0)
    if t < 3.1:
        # 펭귄은 월요일까지 못 살아요! — 카메라 쪽으로 몸을 돌린 채 날개 쫙, 어깨 너머 배관에 하소연
        k = back(lin(t, 0.2, 0.45))
        fl(S, 75 + 8 * math.sin(t * 10), 75 + 8 * math.sin(t * 10 + 1))
        S.adele_body(tilt=R(-8) * k, roll=R(6) * k)
        adele_head(S, yaw=55 * k, pitch=10)
        S.expr(a, {"angry": 0.7, "sleepy": 0.3})
    elif t < 5.6:
        # 그럼 화요일! — 얼어붙음 (날개 그대로, 눈테 확)
        fl(S, 75, 75)
        k = back(lin(t, 3.2, 3.45))
        adele_head(S, yaw=55, pitch=10 - 12 * k)
        S.expr(a, {"shock": k})
    else:
        # 아~ 시원하다 (위이잉) → 천천히 카메라로 고개, 분노 테이크
        k = ease(lin(t, 5.9, 7.3))
        fl(S, 75 - 50 * k, 75 - 50 * k)
        adele_head(S, yaw=lerp(55, -12, k), pitch=-2)
        S.expr(a, {"shock": 0.5 * (1 - k), "angry": 0.9 * k, "wide": 0.3})
        HB.adele_pose_hands_on_hips(a, HB.env(t, 7.2, None, 0.3))
        if t > 7.5:
            S.adele_body(lift=hop(t, 7.5, 0.2, 0.02))
    pant(S, t, [(0.4, 3.0)], 0.6)


C07_CAM = C((0.78, 1.25, 0.55), (1.12, 1.98, 0.45), 38)
RAD_CAM = C((0.42, 1.38, 0.62), (1.2, 2.18, 0.45), 32)


HONEY_SEAT = (-0.7, 1.66)
ADELE_SEAT = (-1.28, 1.68)


def c08_pose(S, t):
    a, h = S.adele, S.honey
    apt(S, ac="floor", heat=1.0)
    # ---- 허니: 소파에 사람처럼 앉아 왼손에 꿀단지, 오른발톱에 흐르는 꿀을 핥는다 (털 한 올 안 흐트러짐)
    HB.sit_at(S, h, HONEY_SEAT[0], HONEY_SEAT[1] - 0.04, 0.47, R(-22))
    jar_in_paw(S, "l")
    talking = (1.75 < t < 3.7) or (5.45 < t < 8.7)
    lick = 1.0 - HB.env(t, 1.6, 3.85, 0.2) - HB.env(t, 5.3, 8.85, 0.2)
    cyc = (t % 1.6) / 1.6
    dip = math.sin(math.pi * min(1.0, cyc * 1.6)) if cyc < 0.62 else 0.0
    ad = (ADELE_SEAT[0], ADELE_SEAT[1], 0.85)
    HB.look_at(h, ad, 0.8 * (1 - lick))
    if lick > 0.5:   # 핥는 동안은 발을 내려다봄
        honey_head(S, yaw=-10, pitch=10 + 10 * dip)
    # 발을 입으로: 올렸다(핥기) 살짝 내렸다
    from mathutils import Vector
    sp = snout_pt(h, 0.05, 0.05 + 0.03 * (1 - dip))
    tgt = HB._hips_local(h, sp) + Vector((0.025, -0.02, -0.01))
    HB.reach(h, "r", tgt, pole=(0.4, 0.2, -1.0), amt=0.95 * lick, roll=-60)
    # 대사 중 제스처: '칼라하리 출신이야' 턱 살짝 듦 / '사자가 나한테 그늘 양보해' 오른손 펼침
    HB.shrug(h, 0.7 * HB.env(t, 6.3, 7.9, 0.25), side="r")
    if 1.75 < t < 3.7:
        h.neck.rotation_euler.x -= R(6) * HB.env(t, 1.8, 3.6, 0.3)
    S.expr(h, {"deadpan": 1.0, "smug": 0.3 * HB.env(t, 6.0, 8.7)})
    if not talking:
        S.talk_override(h, 0.35 * abs(math.sin(t * 9)) * (lick > 0.6) * (dip > 0.3))
    drip = S.extra["honey_drip"]
    hp = HB.world_matrix(h.hand_r).translation
    S.show(drip, (hp.x, hp.y, hp.z - 0.015), (0, 0, 0), scale=(1.1, 1.1, 0.5 + 0.4 * abs(math.sin(t * 3))))
    # ---- 아델: 옆자리에 앉아 날개 펴고 헐떡, 허니를 노려봄
    HB.adele_sit_at(S, a, ADELE_SEAT[0], ADELE_SEAT[1] - 0.06, 0.45, R(22))
    hd = (HONEY_SEAT[0], HONEY_SEAT[1], 0.9)
    fl(S, 72 + 5 * math.sin(t * 11), 72 + 5 * math.sin(t * 11 + 1))
    HB.look_at(a, hd, 1.0)
    if t < 1.6:
        # "넌 안 더워?!" — 허니에게 날개 삿대질
        HB.adele_pose_point(a, "r", hd, back(lin(t, 0.15, 0.4)) * (1 - ease(lin(t, 1.3, 1.6))), look=False)
        S.expr(a, {"angry": 0.9, "sleepy": 0.1})
    elif t < 5.2:
        S.expr(a, {"angry": 0.7, "sleepy": 0.3})
        if t > 3.8:   # "거기 더워?" — 고개 갸웃, 진지하게 몸을 기울임
            k = ease(lin(t, 3.85, 4.2))
            a.head.rotation_euler.y += R(14) * k
            a._tilt += R(10) * k
            S.expr(a, {"wide": 0.5 * k, "angry": 0.3})
    else:
        # 사자가 그늘 양보 → 아델 천천히 카메라로 (테이크)
        k = ease(lin(t, 8.75, 9.1))
        S.expr(a, {"angry": 0.4, "deadpan": 0.6})
        HB.look_at(a, C08_CAM.loc, k)
    S.adele_body(roll=R(2) * math.sin(t * 4))
    pant(S, t, [(0.2, 1.45), (3.9, 5.15)], 0.55)


C08_CAM = C((-1.0, 0.48, 0.92), (-0.99, 1.62, 0.74), 30)   # 감독: 커피테이블이 화면 1/3 → 당겨서 둘을 크게


FR_STAND = (1.52, -0.94)


def c09_pose(S, t):
    a = S.adele
    E = S.extra
    door = ease(lin(t, 0.05, 0.5))
    S.rig_set["fridge_door_pivot"].rotation_euler.z = -R(105) * door
    apt(S, ac="floor", heat=1.0, fridge_light=door)
    fog_set(S, t, (1.8, -0.95, 0.45), amt=0.7 * door)
    S.show(E["ice_tray"], (2.16, -0.97, 0.13), (0, 0, R(90)))
    S.place(a, FR_STAND[0], FR_STAND[1], R(90), 0)
    # 냉기에 황홀 (0.5~1.6): 눈 감고 날개 펴고 앞으로 기울어짐
    bliss = ease(lin(t, 0.5, 0.9)) * (1 - ease(lin(t, 1.6, 1.8)))
    S.adele_body(tilt=R(18) * bliss)
    S.expr(a, {"sleepy": 1.0 * bliss + 0.2})
    fl(S, 40 + 45 * bliss, 40 + 45 * bliss)
    if bliss > 0.5:
        a._force_blink = 0.9
    # 각얼음 집기 (1.8~2.3) → 빛에 비춰 들어 올림 (2.3~)
    cube = E["ice"][0]
    grab = ease(lin(t, 1.8, 2.15))
    lift = back(lin(t, 2.3, 2.7))
    if t < 2.0:
        S.show(cube, (2.07, -0.97, 0.16))
    else:
        S.show(cube, (0.02, -0.035, -0.2), (R(20), R(30) * t, 0), parent=a.flip_r)
    if t > 1.7:
        fl(S, 35, 20, fwd=0, fwd_r=lerp(30, 70, grab) + 28 * lift)
        S.adele_body(tilt=R(35) * grab * (1 - lift))
    gaze = ease(lin(t, 2.4, 2.9))
    S.expr(a, {"wide": gaze * 0.9, "sleepy": 0.2 * (1 - gaze)} if t > 2.3 else {"sleepy": 0.2})
    adele_head(S, pitch=-18 * gaze, yaw=-6 * gaze)
    if t > 4.6:
        adele_head(S, pitch=-18, roll=-12 * ease(lin(t, 4.6, 5.0)))


C09_CAM = Cam((2.42, -0.93, 0.3), (1.45, -0.97, 0.48), 24, 2.8, (1.6, -0.97, 0.5))


def c10_pose(S, t):
    a = S.adele
    E = S.extra
    apt(S, ac="floor", heat=1.0)
    pile = S.prop("pebble_pile", key="pile", n=26, center=(0, 0, 0), radius=0.13, seed=4)
    S.show(pile, (PILE[0], PILE[1], 0.0))
    melt = lerp(0.15, 0.85, ease(lin(t, 0.0, 4.2)))
    spots = [(-0.06, -0.03), (0.05, 0.04), (0.02, -0.08), (-0.08, 0.06), (0.09, -0.02)]
    for i, (dx, dy) in enumerate(spots):
        s = max(0.05, 1 - melt * (0.8 + 0.1 * i))
        S.show(E["ice"][i], (PILE[0] + dx, PILE[1] + dy, 0.045 * s / 2 + 0.02), (R(10 * i), R(5 * i), R(25 * i)),
               scale=(s, s, s * 0.85))
    puddle = E["puddle"]
    ps = 0.5 + 0.9 * melt
    S.show(puddle, (PILE[0] + 0.02, PILE[1], 0.001), scale=(ps, ps * 0.8, 1))
    # 아델: 뒤에서 내려다봄 (비극)
    S.place(a, PILE[0] + 0.1, PILE[1] + 0.34, face_dir(-0.1, -0.34), 0)
    S.adele_body(tilt=R(22))
    adele_head(S, pitch=45, roll=10 * ease(lin(t, 0.4, 1.2)))
    fl(S, 15, 15)
    S.expr(a, {"sleepy": 0.5, "shock": 0.3})
    if 1.2 < t < 1.9:   # "……" 정지에서 목이 멤
        S.adele_body(tilt=R(22), lift=-0.01 * math.sin(t * 20))


C10_CAM = C((PILE[0] + 0.4, PILE[1] - 0.52, 0.3), (PILE[0] + 0.02, PILE[1] + 0.12, 0.26), 32)


def c11_pose(S, t):
    a, h = S.adele, S.honey
    E = S.extra
    # 문: 열림 → 6.3~6.6 쾅 닫힘
    door = 1.0 - back(lin(t, 6.3, 6.55))
    S.rig_set["fridge_door_pivot"].rotation_euler.z = -R(105) * door
    apt(S, ac="floor", heat=1.0, fridge="none", fridge_light=door)
    fog_set(S, t, (1.95, -0.95, 0.85), amt=0.6 * door)
    # 던지기: 우유 0.25, 피클 0.6, 피자 0.95 — 어깨 너머로 휙
    throws = [("milk", 0.25, (2.15, -1.12, 0.556), (0.75, -1.55, 0.04), (R(90), 0, R(30))),
              ("pickles", 0.6, (2.3, -0.75, 0.556), (0.55, -1.05, 0.045), (R(90), 0, R(-60))),
              ("pizza", 0.95, (2.15, -0.9, 0.926), (0.95, -0.4, 0.0), (0, 0, R(-25)))]
    for key, t0, p0, p1, rot1 in throws:
        ob = E[key]
        if t < t0:
            S.show(ob, p0)
        else:
            u = lin(t, t0, t0 + 0.45)
            p = vlerp(p0, p1, u)
            z = p[2] + 0.55 * math.sin(math.pi * u)
            spin = (1 - u) * 6 if u < 1 else 0
            S.show(ob, (p[0], p[1], z), (rot1[0] * u + spin, rot1[1], rot1[2] + spin))
    S.show(E["jar_fridge"], (2.3, -1.05, 0.556), scale=1.6) if t < 1.6 else None
    # 아델: 던지기(0.1~1.3) → 선반 위로 점프(1.35~1.75) → 엎드려 꿀단지 끌어안음
    if t < 1.35:
        S.place(a, FR_STAND[0] + 0.05, FR_STAND[1], R(90), 0)
        ph = sum(math.exp(-((t - (q + 0.05)) * 12) ** 2) for q in (0.2, 0.55, 0.9))
        S.adele_body(tilt=R(20) - R(30) * ph, roll=R(8) * math.sin(t * 9))
        fl(S, 30, 30, fwd=0, fwd_r=-60 * ph + 50 * (1 - ph))
        S.expr(a, {"angry": 1.0})
    else:
        j = ease(lin(t, 1.35, 1.75))
        x = lerp(FR_STAND[0] + 0.05, 2.12, j)
        y = lerp(FR_STAND[1], -0.62, j)
        z = 0.565 * j + hop(t, 1.35, 0.4, 0.18)
        S.place(a, x, y, lerp(R(90), R(0), j), z)
        lie = back(lin(t, 1.6, 1.85))
        S.adele_body(tilt=R(86) * lie, lift=0.13 * lie)
        fl(S, 20 + 10 * lie, 20 + 10 * lie, fwd=60 * lie)
        adele_head(S, pitch=-70 * lie)
        S.expr(a, {"smug": 0.6, "angry": 0.4} if t < 3.9 else {"angry": 1.0})
        if t > 1.6:
            S.show(E["jar_fridge"], (2.12, -1.05, 0.556), (0, 0, R(20)), scale=1.6)
    # 허니: 4.4~5.9 왼쪽에서 두 발로 걸어 들어와 냉장고 앞에 멈춤 → 팔짱 → 문 쾅 → 그대로 쳐다봄 '……상관없어.'
    if t > 4.3:
        HB.walk(S, h, (0.3, -0.85), H_FRIDGE11, 4.4, 5.9, t, turn_to=face_dir(1.0, -0.35))
        S.expr(h, {"deadpan": 1.0})
        HB.arms_crossed(h, HB.env(t, 6.1, None, 0.35))
        HB.look_at(h, (1.85, -0.95, 0.75), HB.env(t, 5.7, None, 0.3))
        if t > 6.55:   # 문 쾅 → 미세한 눈 깜빡 하나, 그리고 정지
            h._force_blink = 1.0 if 6.62 < t < 6.72 else None


H_FRIDGE11 = (1.2, -1.1)
C11_HONEY = C((1.85, -1.9, 0.6), (1.3, -1.02, 0.45), 30)   # 냉장고 옆에서 허니 3/4 정면 (문 쾅 → 무표정 정지)


def c12_pose(S, t):
    l = S.larry
    E = S.extra
    apt(S, ac="floor", heat=1.0, fridge="floor")
    # 빈 창틀 구멍으로 기어 들어옴 (0~1.3) → 소파 등받이 (1.3) → 방석 (1.7) → 일어섬 (1.9~)
    if t < 1.3:
        y = lerp(3.15, 2.2, ease(lin(t, 0.0, 1.3)))
        S.place(l, -1.0, y, 0, 0.82 + 0.05 * ease(lin(t, 0.7, 1.3)))
        S.L.larry_pose(l, "stand")
    else:
        p = ease(lin(t, 1.3, 1.75))
        S.place(l, -1.0, lerp(2.2, 1.68, p), 0, lerp(0.87, COUCH_Z - 0.02, p) + hop(t, 1.3, 0.45, 0.12))
        up = back(lin(t, 1.8, 2.15))
        S.L.larry_pose(l, up)
        if t > 2.0:
            # 봉투 번쩍 + 반대 손 흔들기
            k = back(lin(t, 2.1, 2.4))
            l.arm_r.rotation_euler.x -= R(70) * k
            l.arm_l.rotation_euler.x -= R(40) * k
            l.arm_l.rotation_euler.y += R(25) * math.sin(t * 12) * k
    # 쓰레기봉투: 뒤에 끌려옴
    if t < 1.3:
        S.show(E["trash_bag"], (-1.0, lerp(3.55, 2.62, ease(lin(t, 0.0, 1.3))), 0.82), (0, 0, R(10)))
    else:
        S.show(E["trash_bag"], (-1.25, lerp(2.3, 1.75, ease(lin(t, 1.3, 1.9))), lerp(0.85, COUCH_Z, ease(lin(t, 1.3, 1.9)))),
               (0, 0, R(30)), scale=0.8)
    if t >= 2.0:
        S.show(E["bodega_bag"], (0, 0, 0), parent=l.hand_r, scale=0.75)
    S.expr(S.honey, "neutral")


def c12_cam(S, t):
    return C((-0.95, 0.62, 0.88), (-1.0, 1.95, 0.88), 32)


LARRY_FR = (1.45, -1.78)
HONEY_FR = (1.6, -0.97)             # 허니: 냉장고 문(앞면 x≈1.81)에 코를 붙이는 자리 (+X 를 봄)
L_CAM = face_dir(-0.12, -1.0)      # 래리: 관객(카메라) 쪽
L_DOOR = R(72)                      # 래리: 냉장고 문틈 쪽 (3/4 옆모습)
L_HONEY = R(-160)                   # 래리: 허니(뒤쪽) 쪽


def c13_pose(S, t):
    l, h = S.larry, S.honey
    E = S.extra
    crack = ease(lin(t, 2.7, 2.95)) * (1 - ease(lin(t, 4.3, 4.5))) + ease(lin(t, 6.4, 6.6)) * (1 - ease(lin(t, 7.6, 7.8)))
    S.rig_set["fridge_door_pivot"].rotation_euler.z = -R(10) * crack
    apt(S, ac="floor", heat=1.0, fridge="floor", fridge_light=0.3 * crack)
    # 래리: 관객에게 봉투 자랑 → 문틈으로 홱 → 조약돌 받고 깨물기 → 관객에게 체념
    turn = L_CAM
    turn = lerp(turn, L_DOOR, back(lin(t, 2.95, 3.2)))
    turn = lerp(turn, L_CAM, ease(lin(t, 8.6, 9.1)))
    S.place(l, LARRY_FR[0], LARRY_FR[1], turn, 0)
    S.L.larry_pose(l, "upright")
    S.expr(h, {"deadpan": 1.0})
    if t < 6.4:
        k = back(lin(t, 0.1, 0.4)) * (1 - 0.6 * ease(lin(t, 2.9, 3.2)))
        l.arm_r.rotation_euler.x -= R(60) * k
        S.show(E["bodega_bag"], (0, 0, 0), parent=l.hand_r, scale=0.75)
        if 4.9 < t < 5.9:   # 남극 브루클린점 — 자신감 회복, 끄덕
            l.neck.rotation_euler.x += R(8) * math.sin((t - 4.9) * 9)
    else:
        S.show(E["bodega_bag"], (LARRY_FR[0] - 0.22, LARRY_FR[1] + 0.05, 0.0), (0, R(80), R(20)), scale=0.9)
    # 문틈 날개 + 조약돌 (6.55~7.3) → 래리 오른손
    peb = E["pebble_bribe"]
    gx, gy = 1.84, -1.36
    if 6.5 < t < 7.4:
        out = back(lin(t, 6.55, 6.8)) * (1 - ease(lin(t, 7.2, 7.4)))
        S.show(E["flipper_fake"], (gx, gy, 0.5), (0, R(-10), R(-35)), scale=(0.3 + 0.7 * out, 1, 1))
        if t < 7.15:
            S.show(peb, (gx - 0.2 * out, gy - 0.12 * out, 0.48))
    if t >= 6.6:
        g = ease(lin(t, 6.7, 7.0))
        l.arm_r.rotation_euler.x -= R(40) * g
        if t >= 7.15:
            bite = ease(lin(t, 7.6, 7.85)) * (1 - ease(lin(t, 9.4, 9.7)))
            l.arm_r.rotation_euler.x -= R(50) * bite
            l.elbow_r.rotation_euler.x -= R(40) * bite
            S.show(peb, (0, 0, 0.01), parent=l.hand_r)
            if 7.85 < t < 8.3:
                S.talk_override(l, 0.3 + 0.25 * abs(math.sin(t * 25)))
            elif 8.3 <= t < 8.5:
                S.talk_override(l, 0.3)   # 멈칫
    # 허니: 배경에서 한 걸음 더 다가가(0.5~1.4) 냉장고 문에 코를 붙임 (팔짱 그대로)
    HB.walk(S, h, H_FRIDGE11, HONEY_FR, 0.5, 1.4, t, turn_to=R(90), turn_from=face_dir(1.0, -0.35))
    HB.arms_crossed(h, 1.0)
    HB.lean(h, ease(lin(t, 1.3, 1.8)), 12)
    honey_head(S, pitch=-6 + 2 * math.sin(t * 1.3))


C13_CAM = C((0.62, -2.8, 0.55), (1.35, -1.3, 0.42), 30)   # 감독: 래리에 가려졌던 배경 허니(냉장고 문에 코)가 보이게


def c14_pose(S, t):
    l, h = S.larry, S.honey
    E = S.extra
    dig0, dig1 = 5.85, 7.55
    hole = "closed" if t < dig0 else (lin(t, dig0, dig0 + 0.6) if t < dig0 + 0.6 else "open")
    apt(S, ac="floor", heat=1.0, fridge="floor", hole=hole)
    S.show(E["bodega_bag"], (LARRY_FR[0] - 0.22, LARRY_FR[1] + 0.05, 0.0), (0, R(80), R(20)), scale=0.9)
    # 래리: 허니 쪽으로 돌아 영업 → 발톱에 움찔, 관객에게 꿀꺽 → 구멍 들여다봄 → 내레이터(카메라)에게 따짐
    turn = lerp(L_CAM, L_HONEY, ease(lin(t, 0.0, 0.3)))
    turn = lerp(turn, L_CAM, back(lin(t, 3.1, 3.35)))
    turn = lerp(turn, L_HONEY, ease(lin(t, 7.2, 7.8)))
    turn = lerp(turn, L_CAM, back(lin(t, 12.2, 12.5)))
    S.place(l, LARRY_FR[0], LARRY_FR[1], turn, 0)
    S.L.larry_pose(l, "upright")
    if t < 1.9:
        k = back(lin(t, 0.1, 0.35))
        l.arm_r.rotation_euler.x -= R(45) * k   # 선풍기? 삽? 제스처
        l.arm_r.rotation_euler.y += R(20) * math.sin(t * 7) * k
    elif t < 5.1:
        k = back(lin(t, 2.2, 2.4))   # 움찔 — 상체 젖히고 두 손 모음
        l.spine.rotation_euler.x += R(10) * k
        l.arm_l.rotation_euler.x -= R(30) * k
        l.arm_r.rotation_euler.x -= R(30) * k
    else:
        lk = ease(lin(t, 7.6, 8.1)) * (1 - ease(lin(t, 12.1, 12.3)))
        l.neck.rotation_euler.x += R(25) * lk
        if t > 12.2:   # 남의 거실에서? — 손바닥 들어 따짐
            tk = back(lin(t, 12.2, 12.5))
            l.arm_r.rotation_euler.x -= R(60) * tk
            l.arm_l.rotation_euler.x -= R(60) * tk
    # 허니: 문 패킹 핥기 → (고개 안 돌리고) 왼앞발을 래리 쪽으로 들어 발톱 철컥×3 (1.95 2.35 2.75)
    #       → 귀 홱 (5.55) → 돌아서 구멍 자리로 한 걸음 (5.55~5.85) → 엎드려 파고 머리부터 사라짐 (5.85~7.55)
    dig_at = (HOLE[0] + 0.32, HOLE[1])
    if t < 5.55:
        S.place(h, HONEY_FR[0], HONEY_FR[1], R(90), 0)
        HB.lean(h, 1.0, 12)
        claw_k = back(lin(t, 1.7, 2.0)) * (1 - ease(lin(t, 4.9, 5.4)))
        HB.reach(h, "l", (-0.25, 0.0, 0.2), pole=(1.0, 0.4, -0.5), amt=claw_k, roll=-80)
        HB.arms_crossed(h, (1 - ease(lin(t, 1.5, 1.8))) + ease(lin(t, 5.0, 5.5)))
        honey_head(S, pitch=-4 + 4 * math.sin(t * 5))
        S.talk_override(h, 0.3 * abs(math.sin(t * 8)) if (t < 1.8 or t > 3.1) else 0.0)
        S.expr(h, {"deadpan": 1.0})
    else:
        snap = back(lin(t, 5.55, 5.7))
        S.expr(h, {"deadpan": 0.4, "wide": 0.6 * snap})
        if t < dig0:
            HB.walk(S, h, HONEY_FR, dig_at, 5.55, 5.85, t, rate=3.0, turn_from=R(90), turn_to=R(-90))
            honey_head(S, pitch=25 * snap, yaw=-15 * snap)
        else:
            d = ease(lin(t, dig0 + 0.3, dig1))
            jit = 0.01 * math.sin(t * 60) * (t < dig1)
            S.place(h, lerp(dig_at[0], HOLE[0] + 0.05, d) + jit, lerp(dig_at[1], HOLE[1], d), R(-90) + jit * 3,
                    -0.9 * ease(lin(t, dig0 + 0.35, dig1)))
            HB.dig(h, ease(lin(t, dig0, dig0 + 0.25)), t, hz=5.0)
            h.root.rotation_euler.x = R(35) * ease(lin(t, dig0 + 0.3, dig0 + 0.9))
    dirt_spray(S, t, dig0, dig1 - 0.2, (HOLE[0], HOLE[1], 0.02), up=0.9, back_dir=(0.6, -0.4))
    # 큰 발톱 (들어 올린 왼앞발)
    if 1.9 < t < 5.4:
        ext = 0.34 * (t > 1.95) + 0.33 * (t > 2.35) + 0.33 * (t > 2.75)
        if ext > 0:
            S.show(E["big_claws"]["root"], (0, -0.012, -0.03), (R(90), 0, R(180)), parent=h.hand_l)
            claws_set(S, ext)


def c14_cam(S, t):
    if t < 1.9:
        return C((0.72, -1.62, 0.46), (1.45, -1.74, 0.42), 42)
    if t < 3.1:   # 발톱 인서트: 들어 올린 왼앞발 (허니는 여전히 냉장고를 핥는 중)
        return C((1.36, -2.2, 0.62), (1.62, -1.15, 0.42), 40)   # 래리 어깨 너머
    if t < 5.5:
        return C((1.32, -2.6, 0.48), (1.45, -1.78, 0.42), 45)
    return C((0.25, -2.75, 0.95), (1.25, -1.3, 0.3), 26)


CUTS = [
    Cut("c01", 5.2, c01_pose, c01_cam,
        lines=[L(1, 1.5)],
        cues=[(4.1, "laugh", 1.9)],
        sfx=[(0.0, "ac_hum", 5.2), (1.3, "heartbeat")],
        note="버터 주저앉음 인서트 → 에어컨에 얼굴 박은 아델, 날개 벌려 헐떡임 / 버텨. 넌 내 유일한 친구야."),
    Cut("c02", 6.3, c02_pose, c02_cam,
        lines=[L(2, 1.3), L(3, 3.0)],
        cues=[(2.75, "chuckle", 0.6), (5.3, "laugh", 2.0)],
        sfx=[(0.1, "thud"), (0.5, "thud"), (0.85, "creak"), (1.2, "ac_die"), (3.15, "thud"), (3.62, "thud"), (4.08, "thud"),
             (4.6, "whoosh")],
        note="에어컨 사망 → 눈테 확대 '……친구야?' → 심폐소생술"),
    Cut("c03", 8.9, c03_pose, c03_cam,
        lines=[L(4, 1.1), L(5, 2.9), L(6, 4.85), L(7, 5.75)],
        cues=[(8.0, "laugh", 1.5)],
        sfx=[(0.1, "metal_slide"), (0.55, "box_thud"), (0.6, "squawk"), (0.62, "flap"), (1.4, "step"), (2.2, "thud")],
        note="에어컨이 밀려 떨어짐, 아델 펄쩍, 허니가 창틀 구멍으로 진입(녹은 꿀단지)"),
    Cut("c04", 9.2, c04_pose, c04_cam,
        lines=[L(8, 0.4), L(9, 2.0), L(10, 4.2), L(11, 5.9)],
        cues=[(8.4, "laugh", 2.4)],
        sfx=[(7.5, "squawk"), (7.5, "flap")],
        note="101도 → 온도계 인서트 → 화씨가 누군데! 꽈아아악!"),
    # ---- 타이틀 카드 (5초) ----
    Cut("c06", 8.0, c06_pose, RAD_CAM,
        lines=[L(12, 0.8), L(13, 3.8), L(14, 5.6)],
        cues=[(7.6, "laugh", 1.0)],
        sfx=[(0.08, "peck"), (0.32, "peck"), (0.56, "peck"), (0.8, "ac_hum", 6.8)],
        music=[(0.0, "heatwave_cue")],
        note="라디에이터 배관 땅땅땅 → 사르코 V.O. '월요일!'"),
    Cut("c07", 8.6, c07_pose, C07_CAM,
        lines=[L(15, 0.4), L(16, 3.15), L(17, 5.7)],
        cues=[(5.0, "laugh", 1.0), (7.75, "ooh", 1.2)],
        sfx=[(5.5, "ac_hum", 2.5)],
        note="펭귄은 월요일까지 못 살아요! → 그럼 화요일! → 아~ 시원하다 → 아델 테이크"),
    Cut("c08", 9.4, c08_pose, C08_CAM,
        lines=[L(18, 0.2), L(19, 1.75), L(20, 3.9), L(21, 5.45)],
        cues=[(8.75, "laugh", 2.0)],
        sfx=[(0.0, "slurp", 1.5), (3.8, "slurp", 1.4)],
        note="넌 안 더워?! / 칼라하리 출신 / 사자가 그늘 양보해"),
    Cut("c09", 5.6, c09_pose, C09_CAM,
        lines=[L(22, 2.6)],
        cues=[(4.4, "laugh", 1.8)],
        sfx=[(0.05, "fridge_open"), (0.3, "freezer_hum", 5.3), (1.9, "pebble_clatter")],
        note="냉장고 안 POV: 냉기, 각얼음을 빛에 비춤 '……그거 내 돌이야?'"),
    Cut("c10", 4.2, c10_pose, C10_CAM,
        lines=[L(23, 0.6)],
        cues=[(2.4, "laugh", 1.8)],
        music=[(0.0, "sad_cue")],
        note="조약돌 더미 인서트: 얼음 돌이 녹아 웅덩이 '내 돌이… 울고 있어.'"),
    Cut("c11", 10.0, c11_pose, switch((0.0, KITCHEN), (5.95, C11_HONEY)),
        lines=[L(24, 1.9), L(25, 3.9), L(26, 7.4)],
        cues=[(9.2, "laugh", 2.0)],
        sfx=[(0.25, "whoosh"), (0.6, "whoosh"), (0.7, "thud"), (0.95, "whoosh"), (1.05, "thud"), (1.4, "box_thud"),
             (1.55, "flap"), (4.4, "step"), (6.5, "door_slam")],
        note="음식 투척 → 선반에 엎드려 꿀단지 인질 → 문 쾅 → 허니 냉장고 앞에 정지 '……상관없어.'"),
    Cut("c12", 4.8, c12_pose, c12_cam,
        lines=[L(27, 2.4)],
        cues=[(0.5, "applause", 2.6)],
        sfx=[(0.1, "rip"), (1.4, "thud")],
        note="래리가 빈 창틀로 쓰레기봉투 끌고 진입"),
    Cut("c13", 11.4, c13_pose, C13_CAM,
        lines=[L(28, 0.2), L(29, 2.9), L(30, 4.4), L(31, 8.5)],
        cues=[(6.35, "laugh", 1.6), (10.8, "laugh", 1.4)],
        sfx=[(2.75, "fridge_open"), (6.55, "creak"), (7.65, "peck")],
        note="남극산 얼음 / 남극 어디? / 남극 브루클린점 / 조약돌 감정 '이것도 내가 판 거네'"),
    Cut("c14", 14.6, c14_pose, c14_cam,
        lines=[L(32, 0.2), L(33, 3.1), L(34, 7.7), L(35, 12.4)],
        cues=[(5.0, "laugh", 1.4), (13.9, "laugh", 1.7)],
        sfx=[(1.95, "lock_click"), (2.35, "lock_click"), (2.75, "lock_click"), (3.05, "gulp"), (5.25, "ac_hum", 0.9),
             (5.85, "wood_crack"), (5.9, "scrub", 1.7)],
        note="선풍기? 삽? → 발톱 철컥×3 → 삽은 할인 → 바닥 밑 위이잉, 허니 2초 만에 굴 → 내레이터 → 남의 거실에서?"),
]


# ---- 파트 2 (작가 2): ep4_part2.py 의 CUTS (c15~c25) 를 붙인다
import importlib as _il
try:
    CUTS += _il.import_module("ep4_part2").CUTS
except ModuleNotFoundError:
    pass
