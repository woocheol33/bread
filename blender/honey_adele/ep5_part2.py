"""5화 2부 — 2막(빨래방) · 클라이맥스(라이브캠 침입) · 결말(깨알) · 태그(노크).  컷 c13 ~ c25.

ep5_cuts.py 맨 끝의 훅이 이 모듈의 CUTS 를 1부 CUTS 뒤에 붙인다. 세트/소품은 ep5_cuts.setup → ep5_assets.build_all.
이 파일에서만 쓰는 작은 소품(건조기 속 돌, 땀방울, 반짝임, 흙 부스러기)은 첫 사용 때 _kit(S) 가 만들어
S._props 에 등록한다 (매 프레임 자동 숨김).
"""
import math
import random
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, hop, wobble
from ep5_cuts import (CLOCK, flip, cam_pov, ADELE_LAP, FACE_SCREEN, TABLE_Z, COUCH_Z, _X)
import honey_biped as HB

R = math.radians
PI = math.pi

# ================================================================ 좌표
LX = 40.0                                  # 빨래방 원점 x
CHAIR = (39.95, 0.38, 0.445)               # 주황 의자 좌판
DRYER_C = (40.0, 0.98, 0.44)               # 주인공 건조기 문 중심
DRUM = (40.0, 1.13, 0.44)                  # 드럼 속 돌이 구르는 단면 중심
WASHER_C = (41.25, 0.98, 0.5)              # 아델이 볼 붙이는 세탁기 유리문
LHOLE = (41.0, 0.55)                       # 빨래방 타일 구멍
ZHOLE = (80.0, 0.35)                       # 동물원 펭귄사 구멍
TABLE_TOP = TABLE_Z + 0.006


# ================================================================ 작은 소품 (지연 생성)
def _kit(S):
    k = S.extra.get("p2kit")
    if k is not None:
        return k
    import bpy
    import animals as A
    X = _X()
    k = {}
    k["dryer_peb"] = X.register(S, "p2_dryer_peb", S.P.pebble(seed=4242, size=0.05, shiny=True, flat=0.6, name="p2_dryer_peb"))
    # 반짝임 별 (방출 십자 + 점)
    star_m = X.emit_mat("p2_star", (1.0, 0.97, 0.9), 40.0)
    for key in ("spark_a", "spark_b"):
        root = A.empty(f"p2_{key}", (0, 0, 0))
        for i, ang in enumerate((0, 90, 45, 135)):
            L = 0.03 if i < 2 else 0.016
            X.box(f"p2_{key}_ray", (L, 0.0004, 0.0012 if i < 2 else 0.0008), (0, 0, 0), star_m, 0.0, root, rot=(0, R(ang), 0))
        A.sphere(f"p2_{key}_core", 0.0022, star_m, (0, 0, 0), root, seg=10)
        for c in root.children:
            X.no_shadow(c)
        k[key] = X.register(S, f"p2_{key}", root)
    # 땀방울 4개
    sweat_m = X.pm("p2_sweat", (0.75, 0.88, 1.0), rough=0.03, trans=0.85, coat=1.0)
    k["sweat"] = []
    for i in range(4):
        d = A.sphere(f"p2_sweat{i}", 1.0, sweat_m, (0, 0, 0), None, (0.0065, 0.0065, 0.0095), seg=12)
        d["s0"] = tuple(d.scale)
        k["sweat"].append(X.register(S, f"p2_sweat{i}", d))
    # 흙 부스러기 10개
    dirt = S.extra.get("_dirt_mat") or X.SA.mat_dirt("p2_dirt")
    k["crumbs"] = []
    rnd = random.Random(12)
    for i in range(10):
        r = rnd.uniform(0.006, 0.013)
        c = A.sphere(f"p2_crumb{i}", 1.0, dirt, (0, 0, 0), None, (r, r * 0.9, r * 0.8), seg=8)
        k["crumbs"].append(X.register(S, f"p2_crumb{i}", c))
    # 손바닥 그림자용 보조광 2 (빨래방 건조기 속 / 깨알 돌)
    ld = bpy.data.lights.new("p2_fill2", "POINT")
    ld.energy = 2.0
    ld.shadow_soft_size = 0.05
    o = A.link(bpy.data.objects.new("p2_fill2", ld))
    k["fill2"] = X.register(S, "p2_fill2", o)
    # 주인공 건조기 앞판에 문 구멍을 뚫는다 (원래 몸체가 막혀 있어 드럼 속 돌이 안 보임)
    hero = S.extra["dryer_hero"]
    cut = X.cyl("p2_dryer_hole", 0.2, 0.5, (DRYER_C[0], DRYER_C[1] + 0.22, DRYER_C[2]), None, 40, rot=(R(90), 0, 0))
    cut.hide_render = True
    cut.display_type = "WIRE"
    md = hero["body"].modifiers.new("p2_door_hole", "BOOLEAN")
    md.operation, md.object = "DIFFERENCE", cut
    S.extra["p2kit"] = k
    return k


def spark(S, key, loc, t, size=1.0, hz=1.3, ph=0.0, cam=None):
    """반짝임: 크기가 맥동하고 천천히 돈다. cam 을 주면 카메라 쪽을 보게 돌림."""
    k = _kit(S)
    s = size * (0.55 + 0.45 * abs(math.sin((t + ph) * PI * hz)))
    rot = (R(90), t * 0.8, 0)
    if cam is not None:
        q = (S.V(cam.loc) - S.V(loc)).to_track_quat("-Y", "Z").to_euler()
        rot = q
    S.show(k[key], loc, rot, scale=s)


def fill2(S, loc, energy, color=(1.0, 0.95, 0.85)):
    o = _kit(S)["fill2"]
    S.show(o, loc)
    o.data.energy = energy
    o.data.color = color


# ================================================================ 공통 도우미
def tip(S, rig, side="r", ext=0.15):
    """아델(또는 도로시) 날개 끝 세계 좌표."""
    f = rig.flip_r if side == "r" else rig.flip_l
    S.bpy.context.view_layer.update()
    sx = -0.016 if side == "r" else 0.016
    return f.matrix_world @ S.V((sx, 0.01, -ext))


def beak_tip(S, rig):
    S.bpy.context.view_layer.update()
    return rig.head.matrix_world @ S.V((0, -0.105, 0.02))


def honey_mouth(S, front=0.105):
    S.bpy.context.view_layer.update()
    return S.honey.head.matrix_world @ S.V((0, -front, -0.01 - 0.12 * (front - 0.105)))


def honey_nape(S):
    """두발 허니 목덜미 (머리 뒤 아래 가죽 주름)."""
    S.bpy.context.view_layer.update()
    return S.honey.neck.matrix_world @ S.V((0, 0.075, 0.02))


def sweat(S, t, head, amt=1.0, fling=0.0):
    """아델 머리에서 흘러내리는 땀방울 (head = 머리 세계 좌표)."""
    if amt <= 0:
        return
    k = _kit(S)
    for i, d in enumerate(k["sweat"]):
        per = 1.1 + 0.17 * i
        u = ((t + i * 0.37) % per) / per
        side = (-1 if i % 2 else 1)
        ang = side * R(35 + 18 * (i // 2))
        r = 0.062
        x = head.x + side * r * math.sin(abs(ang)) * (1 + 0.15 * u)
        y = head.y - 0.03 * math.cos(ang)
        z = head.z + 0.05 - 0.09 * u * u
        if fling > 0 and i == 0:       # 부채질에 튕겨 나가는 큰 방울
            x += side * 0.18 * fling
            z += 0.08 * math.sin(PI * fling)
        f = 1.0 if u < 0.9 else 0.4
        S.show(d, (x, y, z), scale=tuple(v * f for v in d["s0"]))


def crumbs(S, t, origin, spread=0.12, fall=0.35, rate=1.0):
    """허니 털에서 계속 떨어지는 흙 부스러기 (origin=허니 몸 위쪽 중심)."""
    k = _kit(S)
    rnd = random.Random(3)
    for i, c in enumerate(k["crumbs"]):
        per = rnd.uniform(0.7, 1.2) / rate
        off = rnd.uniform(0, per)
        dx, dy = rnd.uniform(-spread, spread), rnd.uniform(-spread * 0.6, spread * 0.6)
        u = ((t + off) % per) / per
        S.show(c, (origin[0] + dx, origin[1] + dy, origin[2] - fall * u * u))


def dust(S, key, center, t, t0, dur=1.0, spread=0.35, rise=0.3):
    """ep5_assets.dust 와 같지만 큰 반투명 먼지 공(불투명해 보임)은 숨기고 흙 덩이만."""
    X = _X()
    X.dust(S, key, center, t, t0, dur=dur, spread=spread, rise=rise)
    for ob in S.extra[f"dust_{key}"].children:
        if ob["big"]:
            ob.hide_render = True


def adele_lap(S, x=None, y=None, turn=FACE_SCREEN):
    a = S.adele
    S.place(a, ADELE_LAP[0] if x is None else x, ADELE_LAP[1] if y is None else y, turn)
    return a


def night_apt(S, **kw):
    X = _X()
    X.apt_base(S, **kw)


# ================================================================ 2막 — 빨래방
def laun_base(S, t, spin=0.0, door=0.0, hole=0.0, washer=0.0):
    X = _X()
    X.dryer(S, door=door, spin=spin)
    X.washer(S, door=washer)
    X.laundry_hole(S, hole)
    _kit(S)
    S.extra["dryer_hero"]["glass"].hide_render = True    # 드럼 속 돌이 보이게 (유리 없이 크롬 링만)


DRUM_PER = 0.9


def dryer_pebble(S, t, running=True):
    """건조기 드럼 속 돌 하나: 벽을 타고 올라갔다가 바닥으로 쿵."""
    k = _kit(S)
    cx, cy, cz = DRUM
    r = 0.165
    if not running:
        S.show(k["dryer_peb"], (cx, cy, cz - r), (0, 0, 0.4))
        return
    u = (t % DRUM_PER) / DRUM_PER
    if u < 0.62:     # 드럼 벽 타고 오름 (-90° → +35°, 시계 반대)
        a = R(-90) + R(125) * (u / 0.62)
        p = (cx + r * math.cos(a), cy, cz + r * math.sin(a))
    else:            # 떨어짐 → 바닥
        x = (u - 0.62) / 0.38
        a0 = R(35)
        p0 = (cx + r * math.cos(a0), cz + r * math.sin(a0))
        p1 = (cx - 0.02, cz - r)
        p = (lerp(p0[0], p1[0], x), cy, lerp(p0[1], p1[1], x * x) + 0.03 * math.sin(PI * x))
    S.show(k["dryer_peb"], p, (u * 6, u * 4, 0))



def head_w(S, rig=None):
    S.bpy.context.view_layer.update()
    return (rig or S.honey).head.matrix_world.translation.copy()


def cam_at(S, p, off, lens, toff=(0, 0, 0)):
    """p(세계 점)에서 off 만큼 떨어진 곳에서 p+toff 를 보는 카메라."""
    return Cam((p.x + off[0], p.y + off[1], p.z + off[2]), (p.x + toff[0], p.y + toff[1], p.z + toff[2]), lens)


# ================================================================ 두발 연기 도우미
def af(a, side, up=0.0, fwd=0.0, amt=1.0, twist=None):
    """아델 날개 (HB.adele_flip: fwd + = 앞, 넓은 검은 면 자동으로 카메라 쪽)."""
    HB.adele_flip(a, side, up, fwd, twist=twist, amt=amt)


def hloc(S, world_pt):
    """세계 점 → 허니 hips 로컬 (HB.reach 목표)."""
    return HB._hips_local(S.honey, world_pt)


def honey_hole(S, x, y, depth, turn=0.0, rim=1.0, sides=("l", "r")):
    """허니가 구멍 속에 서 있음: depth = 루트가 바닥 아래로 내려간 깊이 (0.3 ≈ 가슴까지 나옴, 0.75 = 완전히 숨음).
    rim: 두 앞발을 구멍 가장자리 바닥에 짚기 (sides 로 한쪽만)."""
    h = S.honey
    S.place(h, x, y, turn, -depth)
    fz = depth - h.hip_z
    for s in sides:
        sx = -1 if s == "l" else 1
        HB.reach(h, s, (sx * 0.16, -0.10, fz + 0.03), pole=(0.9, -0.2, 0.7), amt=rim * 0.75)
    return h


def honey_drop(S, p0, hole, t, t0, dur=0.4, turn=0.0):
    """구멍으로 연필 다이빙: 폴짝 → 구멍 중심 → 쑥 (두 팔 만세)."""
    h = S.honey
    x = ease(lin(t, t0, t0 + dur * 0.5))
    px, py = lerp(p0[0], hole[0], x), lerp(p0[1], hole[1], x)
    z = hop(t, t0, dur * 0.55, 0.1) - 0.95 * ease(lin(t, t0 + dur * 0.35, t0 + dur))
    S.place(h, px, py, turn, z)
    k = ease(lin(t, t0, t0 + 0.12))
    HB.arm(h, "l", fwd=165, out=18, bend=5, amt=k)
    HB.arm(h, "r", fwd=165, out=18, bend=5, amt=k)
    S.expr(h, {"deadpan": 0.6, "wide": 0.4})
    return h


def map_in_hand(S, side="r", flip_=0.0, amt=1.0):
    """메뉴판 지도를 허니 옆구리에 세워 들고 있음 (앞발로 윗모서리를 쥠). flip_=1 이면 위아래 뒤집힘."""
    h = S.honey
    sx = 1 if side == "r" else -1
    S.show(S.extra["menu_map"], (sx * 0.205, -0.07, 0.13), (0, PI * flip_, sx * R(90)), parent=h.hips)
    HB.reach(h, side, (sx * 0.2, -0.07, 0.2), pole=(1.0, 0.5, -0.3), amt=amt)


# ================================================================ 2막 — 빨래방
A_CHAIR_TURN = face_dir(0.9, -0.8)     # 의자 아델: 오른쪽(카운터/세탁기) + 카메라 쪽 3/4
A_CHAIR = (CHAIR[0] + 0.03, CHAIR[1] - 0.02)


def adele_chair(S, amt=1.0, turn=A_CHAIR_TURN, to=None):
    """의자에 앉은 아델 (amt 1=앉음, 0=바닥; to=(x,y) 내려설 자리)."""
    a = S.adele
    x, y = A_CHAIR
    if to is not None:
        x, y = lerp(to[0], x, amt), lerp(to[1], y, amt)
    HB.adele_sit_at(S, a, x, y, CHAIR[2] - 0.01, turn, amt=amt, hop_h=0.08)
    return a


# ---- c13 건조기 속 조약돌 하나, 쿵쿵 / 땀 흘리는 아델
def c13_pose(S, t):
    a = S.adele
    laun_base(S, t, spin=-t * 2 * PI / DRUM_PER)
    dryer_pebble(S, t)
    adele_chair(S)
    if t < 3.1:      # "돌은 굴릴수록 반짝해지거든" — 뒤의 건조기를 엄지(날개)로 가리키며 관객에게 아는 척
        k = HB.env(t, 0.35, 2.9, fade=0.3)
        HB.adele_pose_point(a, "r", (DRYER_C[0] + 0.25, DRYER_C[1], DRYER_C[2] + 0.35), k, look=False)
        HB.look_at(a, CAM_C13.loc, HB.env(t, 0.2, 2.9))
        a.head.rotation_euler.y += R(-10) * k
        af(a, "l", 15)
        S.expr(a, {"smug": 0.8, "sleepy": 0.2})
    else:            # 부채질 + 비극 주인공 (고개 젖히고 다른 날개 손등을 이마에)
        fan = math.sin((t - 3.1) * 2 * PI * 4.2)
        k = ease(lin(t, 3.1, 3.35))
        af(a, "r", lerp(15, 95 + 22 * fan, k), 35 * k)
        drama = back(lin(t, 4.1, 4.4))
        af(a, "l", lerp(15, 140, drama), lerp(0, 55, drama))
        a.head.rotation_euler = (R(-24) * drama, R(8) * drama, R(-15) * k)
        a._tilt += R(-6) * drama
        a._roll += R(3) * fan * k
        S.expr(a, {"sleepy": 0.6, "shock": 0.2} if t < 4.1 else {"sleepy": 0.75, "deadpan": 0.25})
    sweat(S, t, head_w(S, a), 1.0, fling=ease(lin(t, 3.5, 4.0)) if t < 4.1 else 0.0)


CAM_C13 = Cam((40.42, -0.9, 0.78), (40.05, 0.62, 0.66), 30)


# ---- c14 주인 "Hey! 건조기에 돌 넣지 마!" / 아델 의자에서 내려와 "청혼반지예요!!"
COUNTER = (42.0, -0.6, 1.1)
COUNTER_DIR = face_dir(1.0, -0.75)
A_STAND14 = (40.28, 0.2)


def c14_pose(S, t):
    a = S.adele
    laun_base(S, t, spin=-t * 2 * PI / DRUM_PER)
    dryer_pebble(S, t)
    turn = lerp(A_CHAIR_TURN, COUNTER_DIR, ease(lin(t, 2.3, 2.6)))
    seat = 1.0 - lin(t, 2.3, 2.62)
    adele_chair(S, seat, turn, to=A_STAND14)
    if t < 2.3:      # 고개만 카운터 쪽으로 홱 (더블테이크)
        S.adele_body(lift=hop(t, 0.3, 0.3, 0.04))
        a._tilt = R(-12)
        HB.look_at(a, COUNTER, back(lin(t, 0.3, 0.5)))
        S.expr(a, {"shock": 0.8} if t > 0.35 else {"sleepy": 0.7})
        k = back(lin(t, 0.3, 0.5))
        af(a, "l", 15 + 30 * k)
        af(a, "r", 15 + 30 * k)
    else:            # 바닥에 내려서 가슴 펴고 두 날개 활짝 — 가게 전체가 들으라고
        stand = back(lin(t, 2.55, 2.8))
        af(a, "l", lerp(30, 125, stand), 25 * stand)
        af(a, "r", lerp(30, 125, stand), 25 * stand)
        a._tilt += R(-10) * stand
        HB.look_at(a, COUNTER, 1.0)
        a.head.rotation_euler.x += R(-8) * stand
        S.expr(a, {"angry": 0.55, "smug": 0.45} if t < 3.5 else {"angry": 0.35, "wide": 0.65})
    sweat(S, t, head_w(S, a), 1.0)


def c14_cam(S, t):
    z = ease(lin(t, 2.3, 4.8))
    return Cam(vlerp((40.6, -1.05, 0.72), (40.55, -0.85, 0.66), z), (40.18, 0.3, lerp(0.62, 0.48, ease(lin(t, 2.2, 2.7)))), lerp(30, 33, z))


# ---- c15 세탁기 유리에 납작 / 타일 바닥 뚫고 허니 / 지도 뒤집기
ADELE_GLASS = (41.24, 0.85)
A_FROM15 = (40.5, 0.42)
H_TURN15 = face_dir(0.45, -1.0)


def c15_pose(S, t):
    a = S.adele
    hole = ease(lin(t, 1.5, 2.3)) + back(lin(t, 2.3, 2.55))
    laun_base(S, t, spin=-t * 2 * PI / DRUM_PER, hole=hole)
    dryer_pebble(S, t)
    if t < 0.75:     # 더워서 세탁기로 허둥지둥 → 유리에 철썩 (0.75)
        HB.adele_walk(S, a, A_FROM15, (ADELE_GLASS[0] - 0.02, ADELE_GLASS[1] - 0.05), 0.0, 0.72, t, rate=3.4, flips=False)
        af(a, "l", 55)
        af(a, "r", 55)
        S.expr(a, {"wide": 0.6, "sleepy": 0.4})
    else:
        # 왼쪽 옆구리·볼을 유리에 납작 (몸은 -X=카메라 왼쪽을 봄)
        S.place(a, ADELE_GLASS[0], ADELE_GLASS[1], face_dir(-1, -0.15))
        peel = back(lin(t, 6.35, 6.6))
        squash = back(lin(t, 0.75, 0.9)) * (1 - peel)
        a.root.scale = (1 - 0.16 * squash, 1 + 0.06 * squash, 1 - 0.03 * squash)
        a.root.location.y = ADELE_GLASS[1] + 0.03 * squash - 0.12 * peel
        S.adele_body(roll=R(-7) * squash)
        a.head.rotation_euler = (R(-6) * squash, R(-12) * squash, R(-55) * squash)   # 볼을 유리에
        af(a, "l", lerp(20, 75, squash), -10 * squash)
        af(a, "r", lerp(20, 100, squash), 10 * squash)
        if t < 5.6:
            S.expr(a, {"sleepy": 0.85, "smug": 0.15})          # 아 시원해
            a._force_blink = 0.85 if 1.0 < t < 2.3 else None
        elif t < 6.35:
            S.expr(a, {"angry": 1.0})
        else:        # 떨어져서 허니 쪽으로 홱 → "그리고 나야!!" (날개로 자기 가슴 가리킴)
            a.root.rotation_euler.z = lerp(face_dir(-1, -0.15), face_dir(-0.55, -0.6), peel)
            S.expr(a, {"angry": 0.7, "wide": 0.3})
            af(a, "l", lerp(75, 45, peel) + 15 * math.sin(t * 25), 30)
            af(a, "r", lerp(100, 60, peel) - 15 * math.sin(t * 25), 40)
    if 6.7 <= t < 7.55:   # 아델 왼 날개가 홱 (지도 낚아채 뒤집어 돌려줌)
        k = back(lin(t, 6.7, 6.85)) * (1 - ease(lin(t, 7.35, 7.55)))
        af(a, "l", lerp(45, 70, k), lerp(30, 80, k))
    if t > 2.4:      # 허니: 구멍에서 가슴까지 쑥 → 두리번 → 아델 발견
        rise = back(lin(t, 2.45, 2.95), 1.3)
        depth = lerp(0.8, 0.27, rise)
        h = honey_hole(S, LHOLE[0] - 0.02, LHOLE[1] - 0.04, depth, H_TURN15, rim=ease(lin(t, 2.7, 2.95)), sides=("l",))
        inhand = 6.8 <= t < 7.45
        if not inhand:   # 오른손: 지도를 옆구리에 끼고 나옴
            map_in_hand(S, "r", 1.0 if t < 7.0 else 0.0)
        else:
            HB.reach(h, "r", (0.2, -0.16, depth - h.hip_z + 0.03), pole=(1.0, 0.4, -0.1))
            m = S.extra["menu_map"]
            fl = back(lin(t, 6.95, 7.2))
            S.show(m, tuple(tip(S, a, "l")), (R(-90), PI * (1 - fl), face_dir(-0.5, -0.6)))
        look = 0.0
        if t > 3.0:
            look = -35 * ease(lin(t, 3.0, 3.25)) * (1 - ease(lin(t, 3.3, 3.55)))
            look += 30 * ease(lin(t, 3.5, 3.75))
        HB.head(h, turn=look, up=6)
        S.expr(h, {"deadpan": 1.0})
        dust(S, "a", (LHOLE[0], LHOLE[1], 0.0), t, 2.35, dur=0.9, spread=0.35, rise=0.35)


CAM_C15 = Cam((40.62, -0.72, 0.68), (41.1, 0.62, 0.36), 30)


# ---- c16 띵! / 매크로 인서트: 깨알만 해진 반짝이는 돌 / "어디?" "……여기."
ADELE_DRYER = (40.05, 0.64)
A_OFFER = (40.3, 0.5)
H16 = (40.66, 0.44)
C16_MACRO = (1.35, 3.4)
C16_TIP = 5.05


def tiny_in_drum(S, t, cam=None):
    p = (DRUM[0] - 0.02, DRUM[1] - 0.02, DRUM[2] - 0.188)
    S.show(S.extra["tiny_pebble"], p, (0, 0, 0.5))
    spark(S, "spark_a", (p[0] + 0.002, p[1] - 0.004, p[2] + 0.004), t, 0.9, 1.6, cam=cam)
    return p


def c16_pose(S, t):
    a, h = S.adele, S.honey
    door = back(lin(t, 0.35, 0.75))
    laun_base(S, t, spin=-min(t, 0.25) * 2 * PI / DRUM_PER * (1 - lin(t, 0, 0.25) * 0.5), door=door, hole=2.0)
    # 허니: 구멍 옆에 서 있음 (흙투성이, 지도 든 채)
    S.place(h, H16[0], H16[1], face_dir(-0.75, -0.75))
    map_in_hand(S, "r", 0.0)
    S.expr(h, {"deadpan": 1.0})
    if C16_MACRO[0] <= t < C16_MACRO[1]:
        tiny_in_drum(S, t, c16_cam(S, t))
        fill2(S, (DRUM[0] + 0.05, 0.85, DRUM[2] + 0.05), 0.25)
    if t < C16_MACRO[1]:   # 아델: 건조기 문 열고 몸 숙여 들여다봄
        S.place(a, ADELE_DRYER[0], ADELE_DRYER[1], PI)
        if C16_MACRO[0] <= t:   # 매크로 인서트 = 아델 시점: 카메라가 아델 몸 안에 들어가지 않게 뒤로 비켜 둠
            S.place(a, ADELE_DRYER[0], ADELE_DRYER[1] - 0.45, PI)
        lean = ease(lin(t, 0.8, 1.25))
        a._tilt = R(22) * lean
        af(a, "r", lerp(15, 60, ease(lin(t, 0.3, 0.45))) * (1 - lean) + 25 * lean, 60 * (1 - lean) + 20 * lean)
        af(a, "l", 20, 15 * lean)
        S.expr(a, {"wide": 0.8, "sleepy": 0.2})
        HB.look_at(h, (ADELE_DRYER[0], ADELE_DRYER[1], 0.45), 0.8)
    else:            # 허니 쪽으로 두 걸음 → 날개 끝을 내민다 (확신 100%)
        t0 = C16_MACRO[1]
        HB.adele_walk(S, a, ADELE_DRYER, A_OFFER, t0, t0 + 0.5, t, turn_from=PI, turn_to=face_dir(0.9, -0.55), flips=False)
        k = back(lin(t, t0 + 0.45, t0 + 0.7))
        push = back(lin(t, 4.7, 4.9))
        tgt = (H16[0] - 0.06, H16[1] - 0.12, 0.44 + 0.02 * push)
        HB.adele_pose_point(a, "l", tgt, k, look=False)
        af(a, "r", 15)
        a._tilt += R(5) * push
        HB.look_at(a, (H16[0], H16[1], 0.55), 0.8)
        S.expr(a, {"smug": 0.6, "wide": 0.4} if t < 4.7 else {"smug": 0.9, "sleepy": 0.1})
        p = tip(S, a, "l", 0.16)
        S.show(S.extra["tiny_pebble"], tuple(p))
        if t >= C16_TIP:
            spark(S, "spark_a", (p.x, p.y - 0.004, p.z + 0.003), t, 0.25, 2.2)
        # 허니: 날개 끝 쪽으로 상체를 숙여 들여다봄 — 실눈
        k2 = ease(lin(t, 3.8, 4.3))
        HB.lean(h, k2, 16)
        HB.look_at(h, p, 0.6 + 0.4 * k2)
        S.expr(h, {"deadpan": 0.6, "sleepy": 0.4} if t > 4.2 else {"deadpan": 1.0})


def c16_cam(S, t):
    if C16_MACRO[0] <= t < C16_MACRO[1]:
        z = ease(lin(t, C16_MACRO[0], C16_MACRO[1]))
        return Cam((DRUM[0] + 0.05, 0.62 + 0.08 * z, DRUM[2] - 0.02), (DRUM[0] - 0.02, DRUM[1] - 0.02, DRUM[2] - 0.185), lerp(60, 75, z))
    if t >= C16_TIP:   # 날개 끝 클로즈업 (아무것도 안 보임) — 뒤로 실눈 뜬 허니
        p = tip(S, S.adele, "l", 0.16)
        return cam_at(S, p, (-0.2, -0.52, 0.05), 36, (0.12, 0.0, 0.05))
    return Cam((40.72, -0.98, 0.64), (40.32, 0.55, 0.42), 28)


# ---- c17 목덜미 가죽 주름에 깨알 돌 / "자리 많아." / 구멍으로 쏙 / "잃어버리면 죽는다!!"
C17_DIVE = 4.1
H17 = (40.74, 0.42)
H17_TURN = face_dir(0.35, -1.0)
A17 = (40.6, 0.67)
A17_SHOUT = (40.72, 0.66)


def c17_pose(S, t):
    a, h = S.adele, S.honey
    laun_base(S, t, door=1.0, hole=2.0)
    if t < 3.55:     # 아델 앞에서 고개 숙여 목덜미를 내줌 (지도는 옆구리)
        S.place(h, H17[0], H17[1], H17_TURN)
        bow = ease(lin(t, 0.4, 0.9)) * (1 - ease(lin(t, 2.2, 2.6)))
        HB.head(h, up=-30 * bow, turn=-15 * bow)
        HB.lean(h, bow, 10)
        map_in_hand(S, "r", 0.0)
        S.expr(h, {"deadpan": 1.0})
        if t > 2.4:   # "자리 많아." — 관객(카메라) 쪽으로 무표정
            HB.look_at(h, c17_cam(S, 0).loc, ease(lin(t, 2.5, 2.8)) * 0.6)
    elif t < C17_DIVE:   # 구멍 가장자리로 두 걸음
        HB.walk(S, h, H17, (LHOLE[0] - 0.12, LHOLE[1] - 0.06), 3.55, C17_DIVE - 0.05, t, turn_to=H17_TURN)
        map_in_hand(S, "r", 0.0)
        S.expr(h, {"deadpan": 1.0})
    else:            # 연필 다이빙
        honey_drop(S, (LHOLE[0] - 0.12, LHOLE[1] - 0.06), (LHOLE[0], LHOLE[1]), t, C17_DIVE, 0.4, H17_TURN)
        map_in_hand(S, "r", 0.0)
    # 아델: 허니 뒤-왼쪽에서 날개 끝으로 목덜미에 깨알 돌
    nape = honey_nape(S)
    if t < C17_DIVE + 0.1:
        S.place(a, A17[0], A17[1], face_dir(H17[0] - A17[0] + 0.04, H17[1] - A17[1]))
        reach = ease(lin(t, 0.6, 1.2)) * (1 - ease(lin(t, 2.3, 2.7)))
        HB.adele_pose_point(a, "r", tuple(nape), reach, look=False)
        HB.look_at(a, tuple(nape), 0.9)
        af(a, "l", 15)
        a._tilt += R(8) * reach
        S.expr(a, {"deadpan": 0.5, "smug": 0.5})
        if t > 2.6:
            HB.adele_pose_arms_crossed(a, HB.env(t, 2.7, None))
            S.expr(a, {"deadpan": 0.8, "smug": 0.2})
        tp = tip(S, a, "r", 0.16)
        tuck = ease(lin(t, 1.2, 2.0))
        if t < 2.1:
            p = tp.lerp(nape, tuck)
            S.show(S.extra["tiny_pebble"], tuple(p))
            spark(S, "spark_a", tuple(p + S.V((0, -0.004, 0.003))), t, 0.5 * (1 - 0.8 * ease(lin(t, 1.9, 2.1))), 1.7)
    else:            # 구멍으로 달려가 몸 숙이고 날개로 메가폰
        HB.adele_walk(S, a, A17, A17_SHOUT, C17_DIVE + 0.1, C17_DIVE + 0.35, t, rate=3.5,
                      turn_to=face_dir(LHOLE[0] - A17_SHOUT[0], LHOLE[1] - A17_SHOUT[1] - 0.15), flips=False)
        k = back(lin(t, C17_DIVE + 0.3, C17_DIVE + 0.5))
        a._tilt += R(30) * k
        HB.adele_flip_aim(a, "l", (0.25, -0.85, 0.45), face=(-1, 0, 0), amt=k)
        HB.adele_flip_aim(a, "r", (0.25, -0.85, 0.45), face=(-1, 0, 0), amt=k)
        S.expr(a, {"angry": 1.0})
    if C17_DIVE < t < C17_DIVE + 0.95:
        dust(S, "b", (LHOLE[0], LHOLE[1], 0.0), t, C17_DIVE + 0.25, dur=0.8, spread=0.25, rise=0.25)


def c17_cam(S, t):
    if t < C17_DIVE - 0.05:
        return Cam((40.45, -0.62, 0.66), (40.7, 0.55, 0.42), 32)
    return Cam((40.58, -0.6, 0.95), (40.9, 0.6, 0.2), 30)


# ================================================================ 클라이맥스 — 침입 (밤)
SLIDE_T = 1.9
LAPY = 0.18          # 노트북 앞 아델 y (웹캠 시점 컷에서 너무 가깝지 않게)
Z_HONEY = (79.96, 0.1)          # 펭귄사: 구멍 앞에 나와 선 허니
Z_HTURN = face_dir(0.35, -1.0)


def pov(lens=17, z=0.6):
    return Cam((-0.70, 0.5, z), (-0.69, -0.2, 0.47), lens)


def zoo_cam_wide(S):
    return _X().webcam_overlay(S, Cam((80.2, -1.3, 1.25), (80.12, 0.4, 0.28), 30))


def zoo_cam_med(S):
    return _X().webcam_overlay(S, Cam((80.12, -0.8, 0.82), (80.08, 0.3, 0.3), 30))


def zoo_honey_rise(S, t, up, look=0.0):
    """동물원 구멍에서 허니 가슴까지 (up 0..1)."""
    h = honey_hole(S, ZHOLE[0] - 0.01, ZHOLE[1] - 0.02, lerp(0.8, 0.28, up), Z_HTURN, rim=ease(lin(up, 0.6, 1.0)))
    HB.head(h, turn=look, up=5)
    S.expr(h, {"deadpan": 1.0})
    return h


def c18_pose(S, t):
    X = _X()
    night_apt(S)
    X.laptop(S, mark=1.0)
    a = S.adele
    if t < SLIDE_T + 0.05:   # 배로 쭈욱 터보건 (현관 쪽에서) → 정확히 정지
        x = 1 - (1 - lin(t, 0.0, SLIDE_T)) ** 2.2
        S.place(a, lerp(-2.45, ADELE_LAP[0], x), LAPY - 0.02, face_dir(1, 0.05))
        S.adele_body(tilt=R(84), lift=0.13 + 0.004 * math.sin(t * 40) * (1 - x))
        flip(a, "l", up=20, fwd=55)
        flip(a, "r", up=20, fwd=55)
        a.head.rotation_euler = (R(-55), 0, 0)
        S.expr(a, {"wide": 0.7, "angry": 0.3})
    else:                    # 벌떡 → 화면 응시 → "들어갔다!!" 만세
        pop = back(lin(t, SLIDE_T, SLIDE_T + 0.3))
        S.place(a, ADELE_LAP[0], LAPY, lerp(face_dir(1, 0.05), FACE_SCREEN, pop))
        S.adele_body(tilt=R(84) * (1 - pop), lift=0.13 * (1 - pop) + hop(t, SLIDE_T, 0.3, 0.06))
        if t < 4.4:
            S.expr(a, {"wide": 0.8, "shock": 0.2})
            af(a, "l", 18)
            af(a, "r", 18)
            a.head.rotation_euler = (R(8), 0, 0)
        else:
            k = back(lin(t, 4.5, 4.7))
            j = hop(t, 4.55, 0.35, 0.08) + hop(t, 5.45, 0.35, 0.1)
            af(a, "l", lerp(18, 140, k) + 12 * math.sin(t * 30), 20 * k)
            af(a, "r", lerp(18, 140, k) - 12 * math.sin(t * 30), 20 * k)
            S.adele_body(tilt=R(-8) * k, lift=j)
            a.head.rotation_euler = (R(-10) * k, 0, 0)
            S.expr(a, {"wide": 0.7, "angry": 0.3} if t < 5.4 else {"wide": 0.4, "shock": 0.6})
    # 동물원 인서트 (2.45 ~ 4.55)
    zh = ease(lin(t, 2.7, 3.35)) + back(lin(t, 3.35, 3.55))
    X.zoo_hole(S, zh)
    if t > 3.35:
        up = back(lin(t, 3.4, 3.75), 1.4)
        zoo_honey_rise(S, t, up, look=-30 * ease(lin(t, 3.9, 4.2)) * (1 - ease(lin(t, 4.25, 4.5))))
        dust(S, "c", (ZHOLE[0], ZHOLE[1], 0.0), t, 3.35, dur=0.8, spread=0.3, rise=0.3)
    X.dorothy_face(S, t, None, {"neutral": 1.0})


def c18_cam(S, t):
    if t < 2.45:
        x = 1 - (1 - lin(t, 0.0, SLIDE_T)) ** 2.2
        ax = lerp(-2.45, ADELE_LAP[0], x)
        return Cam((lerp(-2.0, -1.05, ease(lin(t, 0, 2.2))), -0.85, 0.42), (ax + 0.25, 0.45, 0.22), 26)
    if t < 4.55:
        return _X().webcam_overlay(S, Cam((80.1, -0.85, 0.85), (80.02, 0.4, 0.16), 30))
    return pov()


# ---- c19 허니 몸 두드리며 돌 찾기 ↔ 아델 똑같이 따라 두드림
def honey_pat(S, h, t, where, amt=1.0):
    """허니 자기 몸 두드리기: 'neck' 오른손으로 목 / 'pit' 왼팔 들고 오른손으로 겨드랑이 / 'butt' 두 손으로 엉덩이."""
    tap = 0.012 * abs(math.sin(t * 2 * PI * 3.2))
    if where == "neck":
        HB.reach(h, "r", (0.07, -0.02 - tap, 0.33), pole=(1.0, 0.0, -0.5), amt=amt)
        HB.arm(h, "l", 5, 10, 20, amt=amt)
    elif where == "pit":
        HB.arm(h, "l", 150, 45, 25, amt=amt)
        HB.reach(h, "r", (-0.11, -0.07 - tap, 0.2), pole=(1.0, 0.2, -1.0), amt=amt)
    else:
        for s in ("l", "r"):
            sx = -1 if s == "l" else 1
            HB.reach(h, s, (sx * 0.12, 0.1 + tap, 0.03), pole=(1.0, -0.5, -0.4), amt=amt)


def c19_pose(S, t):
    X = _X()
    night_apt(S)
    X.laptop(S, mark=1.0)
    X.zoo_hole(S, 2.0)
    a, h = S.adele, S.honey
    adele_lap(S, y=LAPY)
    # 허니: 구멍 앞에 서서 자기 몸을 두드리며 깨알 돌 찾기
    S.place(h, Z_HONEY[0], Z_HONEY[1], Z_HTURN)
    S.expr(h, {"deadpan": 1.0})
    if t < 1.0:
        honey_pat(S, h, t, "neck", ease(lin(t, 0.1, 0.35)))
        HB.head(h, up=-20, turn=20)
    elif t < 4.0:
        honey_pat(S, h, t, "pit", ease(lin(t, 1.0, 1.25)))
        HB.head(h, up=-15, turn=-35)
    else:            # 엉덩이 두드리며 제자리 한 바퀴 (꼬리 쫓기)
        spin = 2 * PI * ease(lin(t, 4.1, 5.1))
        h.root.rotation_euler.z += spin
        honey_pat(S, h, t, "butt", ease(lin(t, 4.0, 4.2)))
        HB.head(h, turn=60, up=-10)
        HB.step_cycle(h, (t - 4.0) * 2 * PI * 2.2, 8 * ease(lin(t, 4.0, 4.2)) * (1 - ease(lin(t, 5.0, 5.2))), 0)
        honey_pat(S, h, t, "butt", 1.0)
    h.hips.rotation_euler.z += R(8) * math.sin(t * 2 * PI * 2.5)
    # 아델: 화면 앞에서 똑같이 따라 두드림
    tap = abs(math.sin(t * 2 * PI * 3.2))
    if t < 3.2:          # 자기 목을 탁탁
        af(a, "r", 125 - 18 * tap, 45)
        af(a, "l", 15)
        a.head.rotation_euler = (R(4), 0, R(-25))
        S.adele_body(roll=R(-6))
        S.expr(a, {"angry": 0.6, "wide": 0.4})
    elif t < 4.6:        # "더 왼쪽!" — 왼 날개 번쩍 + 오른 날개로 겨드랑이
        af(a, "l", 160)
        af(a, "r", 95 - 20 * tap, 60)
        S.adele_body(roll=R(10), lift=hop(t, 3.2, 0.25, 0.04))
        a.head.rotation_euler = (0, 0, R(20))
        S.expr(a, {"angry": 0.9, "wide": 0.1})
    else:                # "거긴 엉덩이야!!" — 몸을 돌려 자기 엉덩이를 탁탁
        tw = back(lin(t, 4.6, 4.85))
        a.root.rotation_euler.z = FACE_SCREEN + R(115) * tw
        af(a, "l", 40 - 15 * tap, -55 * tw)
        af(a, "r", 40 - 15 * tap, -55 * tw)
        a.head.rotation_euler = (R(-10), 0, R(-70) * tw)
        S.adele_body(tilt=R(10) * tw, lift=hop(t, 4.6, 0.25, 0.05))
        S.expr(a, {"shock": 0.6, "angry": 0.4})
    X.dorothy_face(S, t, None, {"neutral": 1.0})


def c19_cam(S, t):
    if t < 2.1 or 4.0 <= t < 5.0:
        return zoo_cam_med(S)
    return pov()


# ---- c20 도로시가 허니에게 돌 선물 / 사육사 손 / 아델 화면에 날개질 / 허니 다이빙
DOR_FROM = (80.75, 0.55)
DOR_STOP = (80.3, 0.16)
C20_DIVE = 6.95


def c20_pose(S, t):
    X = _X()
    night_apt(S)
    X.laptop(S, mark=1.0)
    a, h = S.adele, S.honey
    d = S.extra["dorothy"]
    peb = S.extra["dorothy_pebble"]
    X.zoo_hole(S, 2.0)
    gp = S.V((Z_HONEY[0] + 0.14, Z_HONEY[1] - 0.06, 0.021))      # 허니 발 앞
    if t < C20_DIVE:     # 허니: 구멍 앞에 서 있음
        S.place(h, Z_HONEY[0], Z_HONEY[1], Z_HTURN)
        S.expr(h, {"deadpan": 1.0})
        if t < 1.5:      # 다가오는 도로시를 봄
            HB.look_at(h, (d.root.location.x, d.root.location.y, 0.4) if t > 0.05 else (80.6, 0.5, 0.4),
                       ease(lin(t, 0.2, 0.6)))
        elif t < 5.0:    # 발 앞의 돌을 내려다봄 (팔짱)
            HB.look_at(h, tuple(gp), ease(lin(t, 1.5, 1.8)))
            HB.lean(h, ease(lin(t, 1.5, 1.8)), 8)
            HB.arms_crossed(h, HB.env(t, 2.2, None))
        else:            # 손이 들어오자 휙 올려다봄
            HB.look_at(h, (80.6, 0.1, 1.0), ease(lin(t, 5.3, 5.5)))
            HB.arms_crossed(h, 1 - ease(lin(t, 5.3, 5.5)))
            S.expr(h, {"deadpan": 0.6, "wide": 0.4} if t > 5.4 else {"deadpan": 1.0})
    else:                # 반사적으로 구멍 속 다이빙
        honey_drop(S, Z_HONEY, (ZHOLE[0], ZHOLE[1]), t, C20_DIVE, 0.35, Z_HTURN)
    face_h = face_dir(Z_HONEY[0] - DOR_STOP[0], Z_HONEY[1] - DOR_STOP[1])
    if t < 1.2:          # 도로시: 오른쪽 뒤에서 뒤뚱뒤뚱
        HB.adele_walk(S, d, DOR_FROM, DOR_STOP, 0.0, 1.15, t, rate=2.8, flips=False)
        S.adele_body(roll=0, bob=0)       # 아델 몸 값은 건드리지 않음 (도로시는 엔진 자동 몸 처리 없음)
        d.body.rotation_euler = (0, R(12) * math.sin(t * 2 * PI * 2.8), 0)
    else:
        S.place(d, DOR_STOP[0], DOR_STOP[1], face_h)
        bow = ease(lin(t, 1.2, 1.45)) * (1 - ease(lin(t, 1.7, 2.0)))
        d.body.rotation_euler = (R(30) * bow, 0, 0)
        if t > 5.3:
            d.head.rotation_euler = (R(-12), 0, R(-30) * ease(lin(t, 5.3, 5.5)))
    X.dorothy_face(S, t, None, {"smug": 0.4, "neutral": 0.6} if t < 5.3 else {"shock": 0.8})
    if t < 1.45:
        bt = beak_tip(S, d)
        S.show(peb, tuple(bt.lerp(gp, ease(lin(t, 1.3, 1.45)))), (0, 0, 0.3))
    else:
        if t > C20_DIVE + 0.05:   # 같이 구멍 속으로 쏙
            gp = gp.lerp(S.V((ZHOLE[0], ZHOLE[1], -0.1)), ease(lin(t, C20_DIVE + 0.05, C20_DIVE + 0.3)))
        S.show(peb, tuple(gp), (0, 0, 0.3))
        if t < C20_DIVE + 0.1:
            spark(S, "spark_b", (gp.x - 0.01, gp.y - 0.015, gp.z + 0.015), t, 0.7, 1.2)
    if t > 4.85:         # 사육사 손: 오른쪽 위 구석에서 쑥 → 다이빙 후 빈손 움켜쥠
        hand = S.extra["keeper_hand"]
        reach = ease(lin(t, 4.9, 5.7)) + 0.2 * ease(lin(t, C20_DIVE, C20_DIVE + 0.3))
        p0 = S.V((80.75, -0.1, 1.15))
        p1 = S.V((Z_HONEY[0] + 0.1, Z_HONEY[1] - 0.02, 0.62))
        p = p0.lerp(p1, min(1.2, reach))
        rot = (p1 - p0).normalized().to_track_quat("-Y", "Z").to_euler()
        S.show(hand, tuple(p), tuple(rot), scale=1.0)
    adele_lap(S, y=LAPY)
    if t < 4.4:          # "아니야! 반대야!! 반대라고!!" 도리도리 + 날개 X
        shake = math.sin(t * 2 * PI * 4.5) * ease(lin(t, 2.25, 2.4))
        a.head.rotation_euler = (0, 0, R(25) * shake)
        k = back(lin(t, 2.3, 2.5))
        cross = 0.5 + 0.5 * math.sin(t * 2 * PI * 2.2)
        af(a, "l", lerp(18, 80 + 50 * cross, k), 40 * k)
        af(a, "r", lerp(18, 130 - 50 * cross, k), 40 * k)
        S.adele_body(lift=hop(t, 3.3, 0.25, 0.05))
        S.expr(a, {"shock": 0.6, "angry": 0.4} if t < 3.4 else {"angry": 1.0})
    else:                # "손 치워! 덤벼!!" 화면에 대고 복싱
        jab = math.sin(t * 2 * PI * 5.0)
        k = back(lin(t, 5.7, 5.9))
        af(a, "l", lerp(20, 80, k) + 15 * jab, lerp(0, 75, k) * (0.6 + 0.4 * max(0, jab)))
        af(a, "r", lerp(20, 80, k) - 15 * jab, lerp(0, 75, k) * (0.6 + 0.4 * max(0, -jab)))
        S.adele_body(tilt=R(8) * k, roll=R(6) * jab * k)
        S.expr(a, {"angry": 1.0})


def c20_cam(S, t):
    if t < 2.25 or t >= C20_DIVE - 0.05:
        return zoo_cam_med(S)
    if 4.8 <= t < 5.75:
        return zoo_cam_wide(S)
    return pov(17)


# ================================================================ 결말 — 깨알 (밤)
COUCH_POP = (-0.6, 1.66)        # 오른쪽 방석 자리 (허니가 소파 속에서 솟는 곳)
H_FLOOR21 = (-0.3, 1.2)         # 소파에서 뛰어내린 자리 (커피 테이블 오른쪽 뒤 모서리 옆)
H21_TURN = face_dir(-0.35, -1.0)
A21 = (0.1, 0.92)               # 테이블 오른쪽으로 돌아온 아델
A21_TURN = face_dir(-0.9, -0.35)
TINY_LAND = (-0.6, 0.8)
C21_INS = (3.95, 4.85)


def cush_pop(S, t, t0):
    """오른쪽 방석 펑! (부모 couch_root 로컬)."""
    c = S.extra["couch_cush_r"]
    if t < t0:
        return
    hx, hy, hz = c["home_loc"]
    x = lin(t, t0, t0 + 0.75)
    c.location = (hx + 0.35 * x, hy - 0.55 * x, hz + 0.55 * math.sin(PI * min(1, x * 1.05)) - 0.42 * ease(lin(t, t0 + 0.55, t0 + 0.75)))
    c.rotation_euler = (R(-200) * ease(x), R(15) * x, 0)


def c21_pose(S, t):
    X = _X()
    night_apt(S)
    X.laptop(S, mark=1.0)
    a, h = S.adele, S.honey
    cush_pop(S, t, 0.3)
    peb = S.extra["dorothy_pebble"]
    if t < 2.3:      # 소파 속에서 쑥 (입에 도로시의 돌) — 두 팔 만세로 솟음
        rise = back(lin(t, 0.35, 0.85), 1.2)
        S.place(h, COUCH_POP[0], COUCH_POP[1], H21_TURN, lerp(-0.45, 0.3, rise))
        up = 1 - ease(lin(t, 1.0, 1.4))
        HB.arm(h, "l", 160, 25, 10, amt=up)
        HB.arm(h, "r", 160, 25, 10, amt=up)
        HB.head(h, up=-8)
    else:            # 바닥으로 폴짝 → 부르르 (개처럼 온몸 털기)
        x = lin(t, 2.3, 2.75)
        p = vlerp((COUCH_POP[0], COUCH_POP[1]), H_FLOOR21, ease(x))
        S.place(h, p[0], p[1], H21_TURN, lerp(0.3, 0.0, ease(x)) + hop(t, 2.3, 0.45, 0.12))
        if 2.3 < t < 2.75:
            HB.arm(h, "l", 60, 40, 20)
            HB.arm(h, "r", 60, 40, 20)
        if 2.9 < t < 3.95:
            sh = math.sin((t - 2.9) * 2 * PI * 7.5)
            h.root.rotation_euler.z += R(14) * sh
            h.hips.rotation_euler.y += R(10) * sh
            h.neck.rotation_euler.y += R(-14) * sh
            HB.arm(h, "l", 35 + 15 * sh, 45, 30)
            HB.arm(h, "r", 35 - 15 * sh, 45, 30)
            h._force_blink = 1.0
        if t > 4.85:     # "응. 못 줬어." — 아델 보며 무표정
            HB.look_at(h, (A21[0], A21[1], 0.5), ease(lin(t, 4.9, 5.2)))
    S.expr(h, {"deadpan": 1.0})
    if t > 0.35:
        mp = honey_mouth(S)
        S.show(peb, (mp.x, mp.y, mp.z - 0.005), (0, 0, 0.3))
    if t > 2.9:
        hp = head_w(S)
        dust(S, "c", (hp.x, hp.y, 0.35), t, 2.95, dur=1.0, spread=0.45, rise=0.2)
    if t > 0.3:
        dust(S, "a", (COUCH_POP[0], COUCH_POP[1] - 0.1, 0.42), t, 0.3, dur=0.8, spread=0.35, rise=0.3)
    # 낙하물 3단: 양말(3.1) → 메트로카드(3.45) → 깨알 돌 틱(3.95) — 털 속에서 튀어나와 테이블 위로
    S.bpy.context.view_layer.update()
    body = h.hips.matrix_world @ S.V((0, -0.05, 0.22))
    if t > 3.1:
        x = lin(t, 3.1, 3.45)
        S.show(S.extra["sock"], tuple(body.lerp(S.V((-0.68, 0.98, TABLE_TOP + 0.02)), x) + S.V((0, 0, 0.15 * math.sin(PI * x)))),
               (0, R(-10) * (1 - x), R(40) + R(120) * x))
    if t > 3.45:
        x = ease(lin(t, 3.45, 3.95))
        p = body.lerp(S.V((-0.78, 0.9, TABLE_TOP + 0.002)), x)
        p.z += 0.1 * math.sin(PI * x)
        p.x += 0.04 * math.sin(x * 9) * (1 - x)
        S.show(S.extra["metrocard"], tuple(p), (R(25) * math.sin(x * 11) * (1 - x), R(15) * (1 - x), R(-20) + R(90) * x))
    if t > 3.8:
        x = lin(t, 3.8, 4.15)
        tgt = S.V((TINY_LAND[0], TINY_LAND[1], TABLE_TOP + 0.003))
        tp = body.lerp(tgt, x)
        tp.z = lerp(body.z, tgt.z, x * x) + 0.08 * math.sin(PI * x) + hop(t, 4.15, 0.12, 0.012)
        S.show(S.extra["tiny_pebble"], tuple(tp))
        if C21_INS[0] <= t < C21_INS[1]:
            fill2(S, (tp.x + 0.05, tp.y - 0.1, tp.z + 0.08), 0.6)
            spark(S, "spark_a", (tp.x, tp.y - 0.003, tp.z + 0.004), t, 0.8 * ease(lin(t, 4.15, 4.3)), 1.4)
        elif t >= C21_INS[1]:
            spark(S, "spark_a", (tp.x, tp.y - 0.003, tp.z + 0.004), t, 0.35, 1.4)
    if t >= C21_INS[1]:
        X.fill(S, (-0.2, -0.3, 1.0), tuple(head_w(S)), 10.0, (1.0, 0.9, 0.8), 0.5)
    # 아델: 노트북 앞에서 소파 쪽으로 돌아봄 → 바람 빠진 풍선 → 테이블 오른쪽으로 돌아 나와 → 깨알 돌 가리킴
    if t < 2.6:
        turn = lerp(FACE_SCREEN, face_dir(0.45, 1.0), back(lin(t, 0.35, 0.6)))
        adele_lap(S, turn=turn)
        deflate = ease(lin(t, 1.1, 1.8))
        S.expr(a, {"shock": 0.8} if t < 1.1 else {"sleepy": 0.5, "deadpan": 0.5})
        af(a, "l", lerp(55, 6, deflate) if t > 0.35 else 15)
        af(a, "r", lerp(55, 6, deflate) if t > 0.35 else 15)
        S.adele_body(lift=hop(t, 0.35, 0.25, 0.05), tilt=R(6) * deflate)
        a.head.rotation_euler = (R(-12) + R(24) * deflate, 0, 0)
    else:
        HB.walk_path(S, a, [ADELE_LAP, (-0.15, 0.32), A21], [2.6, 3.3, 3.9], t, turn_to=A21_TURN)
        if t > C21_INS[1]:   # "……그거 내 돌이야?" 날개로 가리킴
            HB.adele_pose_point(a, "r", (TINY_LAND[0], TINY_LAND[1], TABLE_TOP), HB.env(t, 4.9, None), look=False)
            HB.look_at(a, (TINY_LAND[0], TINY_LAND[1], TABLE_TOP), HB.env(t, 4.9, 6.3))
            if t > 6.3:
                HB.look_at(a, head_w(S), ease(lin(t, 6.3, 6.5)))
            S.expr(a, {"wide": 0.7, "sleepy": 0.3} if t < 6.4 else {"deadpan": 0.6, "wide": 0.4})


def c21_cam(S, t):
    if t < 2.6:          # 오른쪽 앞에서: 노트북 앞 아델 옆얼굴 + 소파에서 솟는 허니 (아델 등 안 보이게)
        return Cam((0.55, -0.45, 0.90), (-0.74, 0.98, 0.50), 23)
    if t < C21_INS[0]:
        return Cam((-0.12, -0.78, 0.8), (-0.6, 1.0, 0.5), 27)
    if t < C21_INS[1]:   # 테이블 인서트: 깨알 돌 틱
        return Cam((TINY_LAND[0] - 0.08, TINY_LAND[1] - 0.2, TABLE_TOP + 0.06), (TINY_LAND[0], TINY_LAND[1], TABLE_TOP + 0.01), 55)
    return Cam((-0.02, -0.5, 0.68), (-0.12, 1.0, 0.44), 30)


# ---- c22 소파에 나란히 / 흙 떨어짐 / "흙 맛있었어."
ADELE_SOFA = (-1.22, 1.6)
HONEY_SOFA = (-0.76, 1.6)
A_SOFA_TURN = R(12)
H_SOFA_TURN = R(-12)


def sofa_pair(S, t, honey_look=0.4):
    """소파에 나란히 앉음 (아델 왼쪽, 허니 오른쪽). honey_look: 아델 쪽으로 고개."""
    a, h = S.adele, S.honey
    HB.adele_sit_at(S, a, ADELE_SOFA[0], ADELE_SOFA[1], 0.45, A_SOFA_TURN)
    HB.sit_at(S, h, HONEY_SOFA[0], HONEY_SOFA[1], 0.47, H_SOFA_TURN)
    HB.head(h, turn=-55 * honey_look)
    S.expr(h, {"deadpan": 1.0})
    return a, h


def couch_fill(S):
    _X().fill(S, (-0.45, 0.55, 1.35), (-1.0, 1.6, 0.7), 16.0, (1.0, 0.9, 0.8), 0.9)


def c22_pose(S, t):
    night_apt(S)
    _X().laptop(S, mark=1.0)
    a, h = sofa_pair(S, t, 0.0)
    couch_fill(S)
    S.bpy.context.view_layer.update()
    hp = h.hips.matrix_world.translation
    crumbs(S, t, (hp.x, hp.y - 0.02, hp.z + 0.25), spread=0.16, fall=0.22)
    # 아델: 허니를 안 보고 작게 → "흙 맛있었어." 에 천천히 고개 돌려 허니를 봄
    turn = ease(lin(t, 3.7, 4.2))
    a.head.rotation_euler = (R(8), 0, R(-20) * (1 - turn) + R(45) * turn)
    af(a, "l", 8)
    af(a, "r", 8)
    S.expr(a, {"sleepy": 0.6, "deadpan": 0.4} if t < 4.2 else {"deadpan": 0.8, "angry": 0.2})
    if t > 3.0:      # 허니: "흙 맛있었어." 아델 쪽으로
        HB.head(h, turn=-35 * ease(lin(t, 3.0, 3.3)))


CAM_C22 = Cam((-0.3, 0.3, 0.98), (-1.0, 1.6, 0.68), 28)


# ---- c23 "너 가져. ……남는 거야." / 입 앞에서 멈춘 돌 / 가죽 주름에 보관 / 내레이션 / "저 사람 아직 있어?!"
PEB_START = (-1.08, 1.5)
PEB_MID = (-0.97, 1.5)
C23_B = 2.5
C23_C = 6.4
C23_GLARE = 12.9


def c23_pose(S, t):
    night_apt(S)
    _X().laptop(S, mark=1.0)
    a, h = sofa_pair(S, t, 0.0)
    tiny = S.extra["tiny_pebble"]
    z0 = 0.47
    # A: 아델은 고개 돌린 채 날개 끝으로 깨알 돌을 슬쩍 밀어 줌
    a.head.rotation_euler = (R(-4), 0, R(-40) * ease(lin(t, 0.0, 0.3)) * (1 - ease(lin(t, C23_GLARE - 0.1, C23_GLARE))))
    push = ease(lin(t, 0.6, 1.8))
    k = ease(lin(t, 0.3, 0.6)) * (1 - ease(lin(t, 2.2, 2.5)))
    HB.adele_pose_point(a, "r", (lerp(PEB_START[0], PEB_MID[0], push), 1.5, z0), k, look=False)
    af(a, "l", 8)
    S.expr(a, {"sleepy": 0.5, "deadpan": 0.5})
    pp = S.V(PEB_START).lerp(S.V(PEB_MID), push)
    peb = S.V((pp.x, pp.y, z0))
    # B: 허니 왼손으로 집음 → 입 앞(멈춤) → 목덜미 가죽 주름에
    grab = ease(lin(t, 2.55, 2.9))
    if t > 2.5:
        S.bpy.context.view_layer.update()
        mp = honey_mouth(S, 0.15)
        if t < 2.95:
            HB.reach(h, "l", tuple(hloc(S, (PEB_MID[0], PEB_MID[1], z0 + 0.03))), pole=(1.0, 0.3, -0.6), amt=grab)
            HB.head(h, up=-25 * grab, turn=20 * grab)
        elif t < 4.05:   # 입 앞까지 들어올림 → 입 벌림 → 멈춤
            u = ease(lin(t, 2.95, 3.3))
            src = hloc(S, (PEB_MID[0], PEB_MID[1], z0 + 0.03))
            dst = hloc(S, tuple(mp + S.V((0, 0, -0.015))))
            HB.reach(h, "l", tuple(src.lerp(dst, u)), pole=(1.0, 0.3, -0.8))
            HB.head(h, up=-25 * (1 - u), turn=20 * (1 - u))
        else:            # 목덜미 주름에 넣기
            u = ease(lin(t, 4.05, 4.5)) * (1 - ease(lin(t, 4.8, 5.3)))
            dst = hloc(S, tuple(mp + S.V((0, 0, -0.015))))
            nape = hloc(S, tuple(honey_nape(S)))
            HB.reach(h, "l", tuple(dst.lerp(nape, min(1.0, ease(lin(t, 4.05, 4.5))))), pole=(1.0, 0.0, -0.3),
                     amt=1 - ease(lin(t, 4.8, 5.3)))
            HB.head(h, turn=20 * u, up=-12 * u)
        S.bpy.context.view_layer.update()
        if t > 2.9:
            peb = h.hand_l.matrix_world @ S.V((0, -0.025, -0.01))
    if 3.35 < t < 3.95:
        S.talk_override(h, 0.75 * ease(lin(t, 3.35, 3.5)))      # 입 벌림 → 멈춤
    if 3.95 <= t < 4.15:
        S.talk_override(h, 0.75 * (1 - ease(lin(t, 3.95, 4.1))))
    if t < 4.5:
        S.show(tiny, tuple(peb))
        spark(S, "spark_a", (peb.x, peb.y - 0.004, peb.z + 0.004), t, 1.0 * (1 - ease(lin(t, 4.25, 4.5))), 1.5)
    if 4.5 <= t < C23_C:  # "자리 많아." — 반쯤 감은 눈
        S.expr(h, {"deadpan": 0.6, "sleepy": 0.4})
    if C23_B <= t < C23_C:
        _X().fill(S, (-0.75, 1.05, 0.95), tuple(honey_mouth(S)), 10.0, (1.0, 0.88, 0.75), 0.4)
    else:
        couch_fill(S)
    if t > C23_C:         # 내레이션: 둘 다 굳음
        HB.head(h, turn=5)
        S.expr(h, {"deadpan": 0.7, "sleepy": 0.3})
        HB.arms_crossed(h, HB.env(t, C23_C + 0.3, None))
    if t > C23_GLARE:     # 천장을 노려봄
        k = back(lin(t, C23_GLARE, C23_GLARE + 0.2))
        a.head.rotation_euler = (R(-40) * k, 0, 0)
        af(a, "l", lerp(8, 75, k), 20 * k)
        af(a, "r", lerp(8, 75, k), 20 * k)
        a._lift += hop(t, C23_GLARE, 0.25, 0.06)
        a._tilt += R(-8) * k
        S.expr(a, {"angry": 1.0})


def c23_cam(S, t):
    if t < C23_B:        # 아델 + 날개 끝 + 돌
        return Cam((-0.5, 0.5, 0.92), (-0.98, 1.55, 0.56), 30)
    if t < C23_C:        # 허니 입 앞 클로즈업 (깨알 돌)
        mp = honey_mouth(S)
        return cam_at(S, mp, (0.06, -0.55, 0.0), 40, (0.0, 0.0, -0.04))
    z = ease(lin(t, C23_C, C23_GLARE))
    return Cam(vlerp((-0.3, 0.3, 0.98), (-0.42, 0.52, 0.92), z), (-1.0, 1.6, 0.68), lerp(28, 30, z))


# ================================================================ 태그 — 노크 (밤)
LARRY_WIN = (1.12, 2.68)
C24_WIN = 1.05
DOOR_PT = (-2.6, 0.4, 0.8)


def c24_pose(S, t):
    X = _X()
    win = 0.28 * ease(lin(t, 1.0, 1.25))
    night_apt(S, window=win)
    X.laptop(S, mark=1.0)
    a, h = sofa_pair(S, t, 0.0)
    k = back(lin(t, 0.2, 0.35))     # 똑·똑 → 현관 쪽으로 홱 → 굳음
    HB.look_at(a, DOOR_PT, k)
    a._lift += hop(t, 0.2, 0.2, 0.04)
    af(a, "l", 15 + 35 * k)
    af(a, "r", 15 + 35 * k)
    S.expr(a, {"shock": 1.0} if t > 0.2 else {"sleepy": 0.5})
    HB.look_at(h, DOOR_PT, k)
    S.expr(h, {"deadpan": 0.6, "wide": 0.4} if t > 0.2 else {"deadpan": 1.0})
    L = S.larry      # 창문 틈으로 얼굴 쑥
    up = back(lin(t, 1.15, 1.4))
    S.place(L, LARRY_WIN[0], LARRY_WIN[1], face_dir(-0.3, -1.0), lerp(0.2, 0.5, up))
    S.L.larry_pose(L, 0.7)    # 몸을 숙여 창문 틈(아래쪽)으로 얼굴만 쑥
    L.neck.rotation_euler.x += R(-15)
    S.L.larry_grab(L, "l", 0.8)
    S.L.larry_grab(L, "r", 0.8)
    if t >= C24_WIN:
        X.fill(S, (0.75, 1.75, 1.1), (LARRY_WIN[0], LARRY_WIN[1], 1.0), 22.0, (1.0, 0.85, 0.7), 0.5)
    else:
        couch_fill(S)


def c24_cam(S, t):
    if t < C24_WIN:
        return CAM_C22
    return Cam((0.62, 1.55, 0.88), (1.12, 2.62, 0.95), 32)


# ---- c25 문 열면 흙투성이 도로시 / "내 돌 받았지? 책임져." / 꽈아아악?! 널빤지 / 허니 카메라 응시
ADELE_DOOR = (-1.98, 0.5)
DOR_DOOR = (-2.55, 0.53)
C25_HONEY = 4.5


def c25_pose(S, t):
    X = _X()
    door = back(lin(t, 0.05, 0.6), 1.0)
    night_apt(S)
    X.laptop(S, mark=1.0)
    X.SA.open_door(S.sd, door)
    a, h, d = S.adele, S.honey, S.extra["dorothy"]
    S.place(d, DOR_DOOR[0], DOR_DOOR[1], face_dir(1.0, 0.45))      # 문간에 서서 허니를 똑바로 봄
    d.head.rotation_euler = (R(-4), 0, R(-18) * ease(lin(t, 0.6, 0.9)))
    X.dorothy_face(S, t, CUT_C25, {"deadpan": 0.7, "smug": 0.3}, CLOCK, dirt=0.3)
    X.fill(S, (-2.3, 0.2, 0.9), (DOR_DOOR[0], DOR_DOOR[1], 0.45), 12.0, (1.0, 0.9, 0.78), 0.5)
    S.place(a, ADELE_DOOR[0], ADELE_DOOR[1], face_dir(-1.0, -0.12))
    fall = lin(t, 3.85, 4.18) ** 2
    if t < 3.05:
        af(a, "l", 15 + 20 * (1 - ease(lin(t, 0.6, 1.0))))
        af(a, "r", 35 - 20 * ease(lin(t, 0.6, 1.0)))
        S.expr(a, {"wide": 0.7, "shock": 0.3} if t > 0.7 else {"neutral": 1.0})
        a.head.rotation_euler = (0, 0, R(-35) * ease(lin(t, 2.3, 2.7)))    # 허니 쪽 힐끔
    else:                # 꽈아아악?! → 널빤지처럼 뒤로 쿵
        k = back(lin(t, 3.05, 3.2))
        af(a, "l", lerp(15, 150, k))
        af(a, "r", lerp(15, 150, k))
        a.head.rotation_euler = (R(-35) * k, 0, 0)
        S.expr(a, {"shock": 1.0})
        if t > 3.85:
            af(a, "l", 150 - 140 * ease(lin(t, 3.85, 3.95)))
            af(a, "r", 150 - 140 * ease(lin(t, 3.85, 3.95)))
            a.head.rotation_euler = (0, 0, 0)
        S.adele_body(tilt=-R(88) * fall, lift=0.1 * fall + hop(t, 4.18, 0.15, 0.02))
    # 허니: 소파에 앉은 채 문 쪽을 보다가 → 카메라를 천천히 봄 (무표정)
    HB.sit_at(S, h, HONEY_SOFA[0], HONEY_SOFA[1], 0.47, H_SOFA_TURN)
    HB.arms_crossed(h, 1.0)
    look = ease(lin(t, C25_HONEY + 0.25, C25_HONEY + 1.2))
    HB.look_at(h, DOOR_PT, 1.0)
    if t > C25_HONEY:
        HB.look_at(h, c25_cam(S, C25_HONEY + 0.01).loc, look)
    S.expr(h, {"deadpan": 1.0})
    if t > C25_HONEY:
        h._force_blink = 0.0
        X.fill(S, (-0.62, 0.95, 1.05), tuple(head_w(S)), 24.0, (1.0, 0.9, 0.8), 0.6)


def c25_cam(S, t):
    if t < C25_HONEY:
        return Cam((-1.66, -1.05, 0.78), (-2.24, 0.5, 0.45), 21)
    return Cam((-0.7, 0.85, 0.86), (-0.76, 1.6, 0.8), 38)

# ================================================================ CUTS
CUT_C25 = Cut("c25", 6.9, c25_pose, c25_cam, light="night",
              lines=[("e5l061", 0.8), ("e5l062", 3.0)],
              cues=[(4.2, "applause", 3.0), (4.25, "big_laugh", 3.0)],
              sfx=[(0.05, "creak"), (3.0, "squawk"), (4.18, "thud")],
              music=[(5.0, "tag_outro")],
              note="흙투성이 도로시 / 내 돌 받았지? 책임져 / 꽈아아악?! 널빤지 / 허니 카메라 응시")

CUTS = [
    # ---------------- 2막 — 빨래방 (낮)
    Cut("c13", 5.8, c13_pose, CAM_C13, light="day",
        lines=[("e5l033", 0.45), ("e5l034", 3.2)],
        cues=[(4.9, "laugh", 2.0)],
        sfx=[(0.0, "dryer_tumble", 5.8), (0.05, "thud"), (0.95, "thud"), (1.85, "thud"), (2.75, "thud")],
        music=[(0.0, "bumper")],
        note="건조기 속 조약돌 하나 쿵쿵 / 땀 흘리는 아델 / 사랑은 덥다"),
    Cut("c14", 5.0, c14_pose, c14_cam, light="day",
        lines=[("e5l035", 0.1), ("e5l036", 2.3)],
        cues=[(4.5, "laugh", 2.0)],
        sfx=[(0.0, "dryer_tumble", 5.0)],
        note="주인 Hey! / 청혼반지예요!!"),
    Cut("c15", 8.3, c15_pose, CAM_C15, light="day",
        lines=[("e5l037", 3.6), ("e5l038", 5.6)],
        cues=[(1.6, "chuckle", 1.0), (7.65, "laugh", 2.2)],
        sfx=[(0.0, "dryer_tumble", 8.3), (0.75, "thud"), (1.5, "creak"), (2.3, "wood_crack"), (2.35, "bricks"),
             (6.35, "slide_down"), (6.75, "whoosh"), (7.0, "rip")],
        note="세탁기 유리에 납작 / 타일 뚫고 허니 / 빨래방이야!! 그리고 나야!! / 지도 뒤집기"),
    Cut("c16", 6.6, c16_pose, c16_cam, light="day",
        lines=[("e5l039", 1.65), ("e5l040", 3.5), ("e5l041", 4.75)],
        cues=[(5.8, "laugh", 2.2)],
        sfx=[(0.1, "camera_beep"), (0.4, "metal_slide", 0.4)],
        note="띵 / 매크로: 깨알 돌 반짝 / 어디? / ……여기."),
    Cut("c17", 6.6, c17_pose, c17_cam, light="day",
        lines=[("e5l042", 0.2), ("e5l043", 2.45), ("e5l044", 4.4)],
        cues=[(6.2, "laugh", 2.2)],
        sfx=[(C17_DIVE, "whoosh"), (C17_DIVE + 0.1, "slide_down")],
        note="목덜미 가죽 주름에 깨알 돌 / 자리 많아 / 구멍으로 쏙 / 잃어버리면 죽는다!!"),
    # ---------------- 클라이맥스 (밤)
    Cut("c18", 6.6, c18_pose, c18_cam, light="night",
        lines=[("e5l045", 4.35)],
        cues=[(4.65, "applause", 3.0), (4.9, "big_laugh", 2.2)],
        sfx=[(0.05, "slide_down"), (1.9, "squawk"), (2.7, "creak"), (3.35, "pebble_clatter"), (3.4, "whoosh")],
        music=[(0.0, "tension_cue")],
        note="배로 터보건 → 노트북 앞 정지 / 인서트: 펭귄사 바닥에서 허니 / 들어갔다!!"),
    Cut("c19", 6.5, c19_pose, c19_cam, light="night",
        lines=[("e5l046", 2.15), ("e5l047", 4.95)],
        cues=[(6.3, "laugh", 2.2)],
        sfx=[(2.2, "scrub", 1.0), (5.0, "scrub", 0.8)],
        note="허니 몸 두드리며 돌 찾기 ↔ 아델이 똑같이 따라 두드림"),
    Cut("c20", 7.9, c20_pose, c20_cam, light="night",
        lines=[("e5l048", 2.3), ("e5l049", 5.8)],
        cues=[(4.55, "ooh", 1.6), (7.4, "laugh", 2.4)],
        sfx=[(1.45, "peck"), (4.9, "whoosh"), (C20_DIVE, "whoosh"), (C20_DIVE + 0.15, "slide_down")],
        note="도로시가 허니에게 돌 / 반대야!! / 사육사 손 / 덤벼!! / 허니 반사적 다이빙"),
    # ---------------- 결말 (밤)
    Cut("c21", 8.3, c21_pose, c21_cam, light="night",
        lines=[("e5l050", 1.05), ("e5l051", 4.7), ("e5l052", 6.4)],
        cues=[(8.1, "laugh", 2.2)],
        sfx=[(0.3, "whoosh"), (0.35, "wood_crack"), (1.0, "thud"), (2.75, "thud"), (2.9, "scrub", 1.0),
             (3.4, "thud"), (3.95, "pebble_clatter"), (4.15, "peck")],
        note="쿠션 펑, 허니 등장 / 부르르 털기: 양말 → 메트로카드 → 깨알 돌 틱"),
    Cut("c22", 5.4, c22_pose, CAM_C22, light="night",
        lines=[("e5l053", 0.3), ("e5l054", 3.2)],
        cues=[(4.9, "laugh", 2.0)],
        sfx=[],
        note="나란히 앉음 / 흙 떨어짐 / 흙 맛있었어"),
    Cut("c23", 14.9, c23_pose, c23_cam, light="night",
        lines=[("e5l055", 0.3), ("e5l056", 4.5), ("e5l057", 6.3), ("e5l058", 9.1), ("e5l059", 12.95)],
        cues=[(14.5, "laugh", 2.4)],
        sfx=[(2.95, "peck"), (3.5, "heartbeat"), (4.1, "gulp")],
        music=[(6.2, "sad_cue")],
        note="너 가져 남는 거야 / 입 앞에서 멈춘 돌 / 가죽에 보관 / 내레이션 / 저 사람 아직 있어?!"),
    # ---------------- 태그 (밤)
    Cut("c24", 3.7, c24_pose, c24_cam, light="night",
        lines=[("e5l060", 1.5)],
        cues=[(2.9, "laugh", 2.0)],
        sfx=[(0.15, "knock"), (0.5, "knock"), (1.0, "window_slide")],
        note="노크 → 얼어붙음 → 창문 틈 래리: 누가 노크를 해?"),
    CUT_C25,
]
