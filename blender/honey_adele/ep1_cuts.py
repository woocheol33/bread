"""1화 — The One With the Roommate Agreement. 컷 정의 (engine.py 가 렌더).

두발 시트콤 연출판 (BIPED): 허니(벌꿀오소리)·아델(아델리펭귄)·래리(너구리) 모두 두 발로 서서
멀티캠 시트콤처럼 연기한다. 세트는 3면 거실, 카메라는 '관객석'(-Y)에서 +Y 를 본다.
캐릭터는 서로 마주 보되 카메라 쪽으로 3/4 치팅(cheat_face).

콜드오픈(c01~c04)도 이제 일반 컷으로 engine.py 가 렌더한다 (예전 ep1_cold.py 와 같은 대사·큐·효과음 타이밍).
"""
import math
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, hop, wobble
import honey_biped as HB

R = math.radians
EP = 1
TITLE = "The One With the Roommate Agreement"
TITLE_KO = "1화 · 룸메이트 계약서"
LINES = "/home/user/dejalal/build/ep1/lines.json"
NEED_LARRY = True
BIPED = True
TITLE_AFTER = "c04"

# ---------------------------------------------------------------- 세트 자리 (set_apartment 앵커)
COUCH_Z = 0.47              # 소파 쿠션 윗면
TABLE_Z = 0.43              # 커피 테이블 윗면
CONTRACT = (-0.72, 0.74)    # 계약서(피자 상자 뚜껑) 자리 — 테이블 위 (오른쪽 끝 가까이: 허니가 찢기 좋게)
ADELE_TABLE = (-1.2, 0.8)   # 테이블 위에 선 아델 (발표자 연단)
HONEY_SEAT = (-0.5, 1.52)   # 소파 오른쪽 방석 앞쪽 (허니 앉는 자리)
ADELE_SEAT = (-1.42, 1.55)  # 소파 왼쪽 방석 앞쪽
HOLE = (0.45, 0.35)         # 콜드오픈 마루 구멍
DOOR_OUT = (-2.95, 0.55)    # 현관 밖
DOOR_IN = (-2.1, 0.55)


# ---------------------------------------------------------------- 공용 도구
def cheat_face(p, q, k=0.85):
    """p 에 선 캐릭터가 q 를 보되 카메라(-Y) 쪽으로 3/4 치팅한 방향(라디안)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy) or 1.0
    return face_dir(dx / n, dy / n - k)


def head_pt(p, z=0.5):
    return (p[0], p[1], z)


def idle(rig, t, seed=0.0, amt=1.0):
    """서 있는 동안 살아 있게: 고개 미세 흔들림."""
    HB.head(rig, turn=4 * math.sin(t * 0.9 + seed), up=2 * math.sin(t * 1.3 + seed * 2), amt=0.0)
    if getattr(rig, "kind", "") == "honey":
        rig.neck.rotation_euler.z += R(3) * math.sin(t * 0.8 + seed) * amt
        rig.hips.scale = (1 + 0.01 * math.sin(t * 2.2 + seed), 1, 1 + 0.012 * math.sin(t * 2.2 + seed))
    else:
        rig.head.rotation_euler.z += R(3) * math.sin(t * 0.8 + seed) * amt
        rig.head.rotation_euler.x += R(1.5) * math.sin(t * 1.9 + seed) * amt


def beat(t, t0, t1, fade=0.18):
    """대사 속 강세 단어 동안의 제스처 봉투."""
    return HB.env(t, t0, t1, fade=fade)


def chew(t, hz=2.3, base=0.1, amp=0.35):
    return base + amp * abs(math.sin(t * math.pi * hz))


def adele_bob(S, t, amt=1.0, hz=1.6):
    """아델 들썩 (흥분해서 말할 때)."""
    S.adele.body.location.z += 0.0
    S.adele._lift += 0.01 * amt * abs(math.sin(t * math.pi * hz))


def two_cam(p, q, z=0.32, pad=0.75, lens=30, h=None, dy=0.0, dx=0.0, tz=None):
    """p,q 두 점을 세로 9:16 프레임에 넣는 마스터/투샷 (관객석 -Y 에서)."""
    cx, cy = (p[0] + q[0]) / 2 + dx, (p[1] + q[1]) / 2
    w = abs(p[0] - q[0]) + pad
    hfov = 2 * math.atan(18.0 * 9 / 16 / lens)
    d = (w / 2) / math.tan(hfov / 2)
    zz = z if h is None else h
    return Cam((cx, cy - d + dy, zz + 0.12), (cx, cy, tz if tz is not None else z), lens)


def single(p, z=0.32, d=0.95, lens=38, side=0.0, h=None):
    """미디엄 싱글: p 를 정면(약간 옆)에서."""
    return Cam((p[0] + side, p[1] - d, (h if h is not None else z + 0.1)), (p[0], p[1], z), lens)


# ---------------------------------------------------------------- 세트 상태 (매 컷 처음에 호출)
def base(S, coaster=False, window=0.0, light_fill=True):
    """컷 사이에 남는 세트 상태를 컷마다 명시적으로 맞춘다 (어느 컷을 단독 렌더해도 같게)."""
    co = S.sd["objects"].get("coaster")
    if co is not None:
        co.location = (0.42, -0.16, 0.434)     # 테이블 오른쪽 끝 앞 (아델이 부리로 닿게)
        co.hide_render = not coaster
        for ch in co.children_recursive:
            ch.hide_render = not coaster
    S.SA.open_window(S.sd, window)
    floor_pieces(S, None)
    fl = S.extra.get("ep1_fill")
    if fl is not None:
        night = S.light_mode == "night"
        fl.data.energy = 0.0 if not light_fill else (55.0 if night else 260.0)
        fl.data.color = (0.75, 0.82, 1.0) if night else (1.0, 0.96, 0.9)


def floor_pieces(S, t):
    """콜드오픈 마루 구멍 조각: t=None 이면 제자리(멀쩡한 바닥), 아니면 c03 시간 t 의 폭발 상태."""
    fp = S.extra.get("ep1_floor")
    if not fp:
        return
    T0, T1 = 0.4, 1.3   # 불룩(0.4~1.3), 펑(1.3)
    for p, (hl, hr), v in zip(fp["pieces"], fp["home"], fp["vel"]):
        if t is None or t < T0:
            p.location, p.rotation_euler = hl.copy(), hr.copy()
            continue
        if t < T1:
            b = 0.05 * ease(lin(t, T0, T1)) * (1 + 0.3 * math.sin(t * 40))
            d = math.hypot(hl.x - HOLE[0], hl.y - HOLE[1])
            p.location = (hl.x, hl.y, hl.z + b * max(0.0, 1 - d / 0.35))
            p.rotation_euler = hr
        else:
            dt = t - T1
            z = hl.z + v[2] * dt - 4.9 * dt * dt
            if z < 0.01:
                tl = (v[2] + math.sqrt(v[2] ** 2 + 4 * 4.9 * hl.z)) / (2 * 4.9)
                dt, z = tl, 0.012
            p.location = (hl.x + v[0] * dt * 0.6 - 0.25 * dt * (hl.x < HOLE[0]), hl.y + v[1] * dt * 0.6 + 0.3 * dt, z)
            p.rotation_euler = (hr.x + v[3] * dt, hr.y + v[4] * dt, hr.z)


def floor_open(S):
    """구멍이 열린 상태(조각은 흩어져 있음)."""
    floor_pieces(S, 9.0)


def setup(S):
    """에피소드 전용 세트: 콜드오픈 마루 구멍, 관객석 쪽 시트콤 정면 보조광, 소품."""
    import random
    bpy = S.bpy
    pieces = S.SA.make_floor_hole(S.sd, S.AN["floor_hole_spot"], radius=0.26)
    rnd = random.Random(7)
    S.extra["ep1_floor"] = dict(
        pieces=pieces, home=[(p.location.copy(), p.rotation_euler.copy()) for p in pieces],
        vel=[(rnd.uniform(-1.2, 1.2), rnd.uniform(-0.2, 1.0), rnd.uniform(2.0, 3.4),
              rnd.uniform(-14, 14), rnd.uniform(-14, 14)) for _ in pieces])
    # 시트콤 조명: 관객석 위에서 크게 덮는 정면 소프트박스 (밝고 고르게)
    d = bpy.data.lights.new("ep1_front_fill", "AREA")
    d.shape = "RECTANGLE"; d.size = 4.5; d.size_y = 1.6; d.energy = 260.0
    o = bpy.data.objects.new("ep1_front_fill", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = (0.0, -3.2, 2.3)
    o.rotation_euler = (S.V((0.0, 1.2, 0.3)) - S.V(o.location)).to_track_quat("-Z", "Y").to_euler()
    o.visible_glossy = False
    S.extra["ep1_fill"] = o
    # 찢은 계약서 조각 (허니가 먹는 제3조)
    import animals as A
    m = S.P.mat_cardboard()
    sc = A.sphere("ep1_scrap", 1.0, m, (0, 0, 0), seg=8)
    sc.scale = (0.05, 0.035, 0.004)
    S._props["ep1_scrap"] = sc
    sc.location = S.OFF


def scrap(S, loc=None, parent=None, rot=(0, 0, 0)):
    sc = S._props["ep1_scrap"]
    sc.scale = (0.05, 0.035, 0.004)
    return S.show(sc, loc, rot, parent=parent)


def backpack(S):
    pack = S.prop("adele_backpack")
    S.show(pack, (0, 0.1, 0.3), (0, 0, 0), parent=S.adele.body, scale=0.85)
    return pack


# ================================================================ 콜드오픈
A_MARK = (-0.35, -0.05)                       # 아델 첫 자리 (박수 받는 자리)
TABLE_SPOT = (-0.33, 0.5)                     # 컵받침 앞 (테이블 오른쪽 끝 바깥, 테이블과 안 겹치게)
COASTER_W = (-0.58, 0.59, 0.434)              # base() 에서 옮긴 컵받침 월드 위치
PECK_SPOT = (HOLE[0] - 0.3, HOLE[1] - 0.12)   # 구멍 앞


def c01_cam(S, t):
    x = lerp(-1.95, -0.4, ease(lin(t, 0.6, 3.1)))
    push = ease(lin(t, 5.2, 7.4))
    return Cam((x + 0.15, lerp(-1.6, -1.2, push), 0.62), (x, 0.4, lerp(0.4, 0.38, push)), 34)


def c01_pose(S, t):
    base(S, coaster=True)
    door = S.rig_set["door_pivot"]
    o = back(lin(t, 0.15, 0.45), 2.5) * (1 - ease(lin(t, 2.4, 2.9)))
    door.rotation_euler.z = R(88) * o + (math.sin(t * 30) * math.exp(-(t - 0.45) * 5) * 0.06 if 0.45 < t < 2.4 else 0)
    a = S.adele
    backpack(S)
    # 뒤뚱뒤뚱 빠르게 입장 (박수 시작 0.9)
    HB.adele_walk(S, a, DOOR_OUT, A_MARK, 0.3, 2.9, t, rate=3.4, turn_to=face_dir(0.1, -1))
    S.expr(a, "wide")
    if t > 2.9:
        # 박수에 정중히 인사 (3.2) → 배낭 무게에 그대로 뒤로 발라당 (3.65) → 버둥 → 벌떡 (5.0)
        bow = ease(lin(t, 3.15, 3.55)) * (1 - lin(t, 3.55, 3.7))
        fall = ease(lin(t, 3.65, 4.0)) * (1 - back(lin(t, 5.0, 5.35)))
        S.adele_body(tilt=R(38) * bow)
        # 발라당: 발을 축으로 통째로 뒤로 넘어감 (발이 몸과 같이 하늘로) — 배낭 두께만큼 띄움
        a.root.rotation_euler.x = -R(78) * fall
        a.root.location.z += 0.07 * fall
        a.root.location.y += 0.04 * fall
        if 4.0 < t < 5.05:          # 발 두 번 차기
            kick = max(0.0, math.sin((t - 4.0) * 2 * math.pi * 2.0))
            for i, ft in enumerate(a.feet):
                ft.rotation_euler.x += R(-40) * kick * (1 if i == 0 else 0.6)
                ft.location.z += 0.03 * kick
        HB.adele_flip(a, "l", up=20 * bow, fwd=-30 * bow)
        HB.adele_flip(a, "r", up=20 * bow, fwd=-30 * bow)
        if 4.0 < t < 5.05:          # 거북이처럼 버둥버둥
            k = math.sin((t - 4.0) * 2 * math.pi * 4)
            HB.adele_flip(a, "l", up=60 + 30 * k, fwd=20)
            HB.adele_flip(a, "r", up=60 - 30 * k, fwd=20)
            S.adele_body(roll=R(10) * k)
            S.expr(a, "shock")
        if t > 5.35:                 # 아무 일 없었던 척 — 브루클린! 두 날개 활짝
            up = back(lin(t, 5.4, 5.7))
            HB.adele_flip(a, "l", up=115 * up, fwd=10, amt=1)
            HB.adele_flip(a, "r", up=115 * up, fwd=10, amt=1)
            HB.look_at(a, c01_cam(S, t).loc, up * 0.8)
            a.head.rotation_euler.x += R(-12) * up
            S.expr(a, {"wide": 0.6, "smug": 0.4})
            S.adele._lift += 0.02 * abs(math.sin((t - 5.6) * 7)) * (5.6 < t < 7.3)


def c02_pose(S, t):
    """클로즈업: 컵받침 발견 → 카메라 보고 '그거 내 돌이야?' → 부리로 콕 집어 배낭에 휙."""
    base(S, coaster=t < 2.32)
    a = S.adele
    backpack(S)
    co = COASTER_W
    HB.adele_walk(S, a, (TABLE_SPOT[0] + 0.25, TABLE_SPOT[1] - 0.25), TABLE_SPOT, -0.6, 0.15, t, rate=3.0,
                  turn_to=face_dir(-1.0, -0.2))   # 옆모습(왼쪽)으로 컵받침을 봄
    look = ease(lin(t, 0.1, 0.4))
    S.expr(a, {"wide": ease(lin(t, 0.2, 0.5))})
    # '그거 내 돌이야?' (0.7~2.5): 카메라를 보며 황홀 — 날개를 가슴 앞에 모음
    take = ease(lin(t, 0.6, 0.85)) * (1 - ease(lin(t, 1.9, 2.1)))
    HB.look_at(a, (co[0], co[1], co[2]), look * (1 - take))
    HB.look_at(a, C02_CAM.loc, take)
    HB.adele_flip(a, "l", up=25, fwd=55, amt=take)
    HB.adele_flip(a, "r", up=25, fwd=55, amt=take)
    S.adele_body(roll=R(5) * math.sin(t * 3) * take)
    # 2.1~2.4 부리로 콕 → 머리 뒤로 휙 (배낭에)
    grab = ease(lin(t, 2.05, 2.3)) * (1 - ease(lin(t, 2.3, 2.6)))
    toss = ease(lin(t, 2.4, 2.65)) * (1 - lin(t, 2.75, 3.0))
    S.adele_body(tilt=R(36) * grab - R(10) * toss)
    a.head.rotation_euler.x += R(30) * grab - R(45) * toss
    if 2.3 < t < 2.7:
        S.hide(S.prop("coaster", key="ep1_coaster"))
        c = S.prop("coaster", key="ep1_coaster")
        S.show(c, (0, -0.12, -0.02), (R(70), 0, 0), parent=a.head)
    if t > 2.6:
        S.expr(a, "smug")


C02_CAM = Cam((TABLE_SPOT[0] - 0.1, TABLE_SPOT[1] - 1.0, 0.74), (TABLE_SPOT[0] - 0.13, TABLE_SPOT[1] + 0.05, 0.38), 36)


def honey_in_hole(S, t, crown_z, turn, head_up=0.0, look=None, look_amt=1.0):
    """구멍 속 허니: 정수리(머리 맨 위)가 바닥 기준 crown_z 높이가 되도록 루트를 아래로 내린다."""
    h = S.honey
    S.place(h, HOLE[0], HOLE[1] + 0.02, turn, 0.0)
    HB.head(h, up=head_up)
    if look is not None:
        HB.look_at(h, look, look_amt)
    top = S.world(h.head).z + 0.075        # 머리 피벗 → 정수리
    h.root.location.z = crown_z - top
    return h


def bee_and_comb(S, t, h):
    comb = S.prop("honeycomb_chunk", key="ep1_comb", a=0.035, b=0.026)
    S.show(comb, (0, -0.2, -0.04), (0, 0, R(10)), parent=h.head)
    bee = S.prop("bee", key="ep1_bee", scale=1.6)
    hp = S.world(h.head)
    ang = t * 2 * math.pi * 0.7
    S.show(bee, (hp.x + 0.13 * math.cos(ang), hp.y + 0.1 * math.sin(ang), hp.z + 0.12 + 0.03 * math.sin(ang * 3.1)),
           (0, 0, ang + math.pi / 2))
    try:
        S.P.bee_flap(bee, int(t * 24))
    except Exception:
        pass


def c03_cam(S, t):
    # 미디엄(구멍+아델) → 눈 뜨는 순간(4.4) 살짝 밀고 들어감
    k = ease(lin(t, 4.3, 4.9))
    return Cam((lerp(0.34, 0.33, k), lerp(-1.12, -1.0, k), lerp(0.56, 0.52, k)),
               (lerp(0.28, 0.3, k), HOLE[1], lerp(0.31, 0.3, k)), 34)


def c03_pose(S, t):
    base(S)
    floor_pieces(S, t)
    a = S.adele
    backpack(S)
    # 아델: 쿵쿵 소리에 다가옴 (1.4~2.2) → 황홀 '……그거 내 돌이야?'(2.0) → 콕콕(3.6~4.3) → 눈 마주침 → 펄쩍
    HB.adele_walk(S, a, (PECK_SPOT[0] - 0.45, PECK_SPOT[1] - 0.12), PECK_SPOT, 1.4, 2.2, t, rate=3.2,
                  turn_to=face_dir(HOLE[0] - PECK_SPOT[0], HOLE[1] - PECK_SPOT[1] - 0.25))
    if t < 1.4:
        HB.look_at(a, (HOLE[0], HOLE[1], 0.0), ease(lin(t, 0.5, 0.9)))
        S.expr(a, {"shock": ease(lin(t, 0.4, 0.7))})
    else:
        HB.look_at(a, (HOLE[0], HOLE[1], 0.05), 1.0)
        S.expr(a, {"wide": 1.0} if t < 4.4 else {"shock": 1.0})
        dreamy = HB.env(t, 2.0, 3.5)
        HB.adele_flip(a, "l", up=20, fwd=50, amt=dreamy)
        HB.adele_flip(a, "r", up=20, fwd=50, amt=dreamy)
        S.adele_body(roll=R(6) * math.sin(t * 2.5) * dreamy)
    if 3.6 < t < 4.3:
        k = abs(math.sin((t - 3.6) / 0.35 * math.pi))
        S.adele_body(tilt=R(34) * k)
    if t > 4.8:     # 눈 마주침 → 펄쩍 뒤로, 날개 쫙
        j = back(lin(t, 4.8, 5.1))
        S.adele_body(tilt=-R(15) * j, lift=0.07 * math.sin(math.pi * lin(t, 4.8, 5.2)))
        HB.adele_flip(a, "l", up=80 * j, fwd=10)
        HB.adele_flip(a, "r", up=80 * j, fwd=10)
    # 허니 정수리 '돌' (1.6~2.6 슬그머니) → 4.4 눈 뜨고 고개 듦
    if t > 1.5:
        crown = lerp(-0.12, 0.035, ease(lin(t, 1.6, 2.6)))
        up = -62
        if t > 4.4:
            crown += 0.08 * back(lin(t, 4.4, 4.75))
            up = lerp(-62, 0, ease(lin(t, 4.4, 4.75)))
        h = honey_in_hole(S, t, crown, face_dir(-0.6, -1), head_up=up,
                          look=(PECK_SPOT[0], PECK_SPOT[1], 0.5) if t > 4.4 else None,
                          look_amt=ease(lin(t, 4.45, 4.8)))
        S.expr(h, "sleepy" if t < 4.4 else "deadpan")
        h._force_blink = 1.0 if t < 4.4 else None
        S.talk_override(h, 0.0 if t < 4.8 else chew(t, 1.6, 0.05, 0.2))
        bee_and_comb(S, t, h)


def c04_cam(S, t):
    # 투샷(아델+구멍 속 허니) — 6.8 이후 허니가 가라앉는 걸 살짝 따라 내려감
    k = ease(lin(t, 6.9, 8.0))
    return Cam((0.27, -0.95, 0.52 - 0.05 * k), (0.28, HOLE[1], 0.3 - 0.05 * k), 31)


def c04_pose(S, t):
    base(S)
    floor_open(S)
    a, h = S.adele, S.honey
    backpack(S)
    S.place(a, PECK_SPOT[0] - 0.04, PECK_SPOT[1] - 0.06, face_dir(0.75, -0.7))
    hh = (HOLE[0], HOLE[1], 0.25)
    HB.look_at(a, hh, 1.0)
    # 꽈아아악! (0.25~1.5): 머리 젖히고 날개 파닥 — 과시 울음
    d = ease(lin(t, 0.25, 0.45)) * (1 - ease(lin(t, 1.3, 1.6)))
    k = math.sin((t - 0.25) * 2 * math.pi * 6)
    a.head.rotation_euler.x += R(-50) * d
    HB.adele_flip(a, "l", up=(70 + 30 * k) * d, fwd=5)
    HB.adele_flip(a, "r", up=(70 - 30 * k) * d, fwd=5)
    S.expr(a, "angry")
    # 덤벼! 복서 자세 (1.5~4.1): 날개 앞으로, 깡충깡충
    box = HB.env(t, 1.5, 4.1, fade=0.2)
    bx = math.sin((t - 1.5) * 2 * math.pi * 2.2)
    # 복서 가드: 날개 끝 앞·위로, 검은 바깥 면이 옆을 보게 (가장자리만 보이지 않게)
    HB.adele_flip_aim(a, "l", (-0.3, -0.85 - 0.15 * bx, 0.4), face=(-1, 0, 0.2), amt=box)
    HB.adele_flip_aim(a, "r", (-0.3, -0.85 + 0.15 * bx, 0.4), face=(-1, 0, 0.2), amt=box)
    S.adele_body(lift=0.015 * abs(bx) * box, tilt=R(8) * box)
    # 문 있잖아! 문으로 와! (4.1~6.0): 왼 날개로 현관문 쪽 쭉
    HB.adele_pose_point(a, "l", (-2.4, 0.55, 0.9), HB.env(t, 4.1, 6.1, fade=0.15), look=False)
    jab = max(0.0, math.sin((t - 4.2) * 2 * math.pi * 2.4)) * HB.env(t, 4.2, 5.8)
    S.adele_body(tilt=R(10) * jab)
    if t > 6.1:  # 문은 느려. → 할 말 잃음 → 허니가 가라앉자 카메라 보고 얼음
        HB.adele_pose_hands_on_hips(a, HB.env(t, 6.2, None, fade=0.3) * (1 - ease(lin(t, 7.4, 7.7))))
        S.expr(a, {"deadpan": 0.6, "shock": 0.4})
        HB.look_at(a, c04_cam(S, t).loc, HB.env(t, 7.6, None, fade=0.12))
        if t > 7.6:
            S.expr(a, "wide")
    # 허니: 가슴까지 올라와 팔짱, 우물우물 → '……새 룸메이트?'(2.4) / '문은 느려.'(6.1) → 엘리베이터처럼 하강
    sink = ease(lin(t, 6.9, 8.0))
    crown = lerp(0.36, -0.08, sink)
    h = honey_in_hole(S, t, crown, face_dir(-0.65, -1), head_up=0,
                      look=(a.root.location.x, a.root.location.y, 0.5))
    HB.arms_crossed(h, 1.0)
    if 6.1 < t < 7.1:    # '문은 느려.' — 카메라 한 번 보고
        HB.look_at(h, c04_cam(S, t).loc, HB.env(t, 6.5, 7.3, fade=0.15))
    S.expr(h, "deadpan")
    talking = 2.4 < t < 4.2 or 6.1 < t < 7.8
    if not talking:
        S.talk_override(h, chew(t, 1.6, 0.05, 0.22))
    bee_and_comb(S, t, h)


# ================================================================ 1막 — 조항 (소파)
def couch_scene(S, t, contract_open=1.0, jar=True, honey=True, adele=True, clause3=True):
    """1막 공통: 허니는 소파 오른쪽에 앉아 꿀단지를 끌어안고, 아델은 커피테이블 위 '연단'."""
    base(S)
    k = S.prop("pizza_box_contract")
    S.show(k, (CONTRACT[0], CONTRACT[1], TABLE_Z + 0.002), (R(-90) * (1 - contract_open), 0, R(-8)))
    c3 = S.P.part(k, "clause3")
    if c3 is not None:
        if "ep1_c3_home" not in S.extra:
            S.extra["ep1_c3_home"] = c3.matrix_basis.copy()
        c3.matrix_basis = S.extra["ep1_c3_home"]
        if not clause3:
            c3.scale = (0.0005, 0.0005, 0.0005)
    for nm in ("clause4", "stamp"):
        p = S.P.part(k, nm)
        if p is not None:
            p.hide_render = True
            for ch in p.children_recursive:
                ch.hide_render = True
    jo = S.prop("honey_jar", fill=0.7)
    h, a = S.honey, S.adele
    if honey:
        # 사람처럼 소파에 앉음: 짧은 다리는 쿠션 위로 앞으로 뻗고(발바닥이 카메라 쪽), 꿀단지는 무릎 위
        HB.sit_at(S, h, HONEY_SEAT[0], HONEY_SEAT[1], COUCH_Z - 0.03, R(-22))
        if jar:
            lap_jar(S, h, jo)
    if adele:
        S.place(a, ADELE_TABLE[0], ADELE_TABLE[1], face_dir(0.8, -0.5), TABLE_Z)
    return jo, k


def lap_jar(S, h, jo, amt=1.0):
    """앉은 허니: 꿀단지를 무릎(허벅지) 위에 똑바로 세우고 두 팔로 감싸 안음. 단지는 hips 에 붙는다."""
    HB.reach(h, "r", (0.075, -0.17, 0.07), pole=(0.45, 0.25, -1.0), amt=amt)    # 팔꿈치는 아래·옆구리로 붙임
    HB.reach(h, "l", (-0.075, -0.17, 0.07), pole=(0.45, 0.25, -1.0), amt=amt)
    S.show(jo, (0.0, -0.16, 0.02), (0, 0, R(25)), parent=h.hips)


def sit_legs(h, deg=72, amt=1.0):
    """앉은 허니 다리 각도 보정 (deg: 앞으로 든 각도. 85 이상이면 수평, 낮을수록 아래로 — 너무 낮으면
    짧은 다리가 쿠션을 뚫고 발이 쿠션 앞면에 떠 보인다)."""
    for s in ("l", "r"):
        lg = getattr(h, "leg_" + s)
        lg.rotation_euler.x = lerp(lg.rotation_euler.x, R(-deg), amt)


def reach_world(rig, side, p, amt=1.0, **kw):
    """월드 점으로 손 뻗기 (HB.reach 는 엉덩이 로컬)."""
    HB.reach(rig, side, tuple(HB._hips_local(rig, p)), amt=amt, **kw)


def hug_jar(S, h, jo, amt=1.0):
    """앉은 허니가 무릎 위 꿀단지를 두 팔로 감싸 안음."""
    HB.reach(h, "r", (0.045, -0.15, 0.06), pole=(1.0, 0.3, -0.6), amt=amt)
    HB.reach(h, "l", (-0.045, -0.15, 0.07), pole=(1.0, 0.3, -0.6), amt=amt)
    HB.hold(h, "r", jo, (-0.04, -0.03, -0.02), (R(90), 0, R(90)))


HONEY_HEAD_SEAT = (HONEY_SEAT[0], HONEY_SEAT[1], 0.95)
JAR_LOOK = (HONEY_SEAT[0] + 0.02, HONEY_SEAT[1] - 0.3, 0.5)      # 허니가 내려다보는 무릎 위 꿀단지 쪽
ADELE_HEAD_TABLE = (ADELE_TABLE[0], ADELE_TABLE[1], 0.95)
WIDE_COUCH = Cam((-0.85, -1.35, 1.0), (-0.85, 1.2, 0.68), 30)
TWO_ANG = Cam((-1.55, -0.45, 1.02), (-0.86, 1.2, 0.74), 30)      # (미사용) 왼쪽 사선
TWO_R = Cam((-0.68, -0.55, 1.02), (-0.94, 1.15, 0.75), 28)           # 마스터 투샷: 오른쪽 앞에서 — 아델(앞)·허니(뒤) 둘 다 3/4
TWO_COUCH = Cam((-0.82, -0.55, 0.92), (-0.86, 1.2, 0.74), 34)
MED_ADELE_T = Cam((-1.0, -0.4, 1.02), (ADELE_TABLE[0] + 0.05, ADELE_TABLE[1], 0.78), 38)
MED_HONEY_S = Cam((-0.7, 0.55, 0.9), (HONEY_SEAT[0], HONEY_SEAT[1], 0.75), 40)
MED_HONEY_3Q = Cam((-0.82, 0.58, 0.88), (HONEY_SEAT[0], HONEY_SEAT[1], 0.72), 40)   # 허니 3/4 (아델 쪽에서)


def c06_cam(S, t):
    if t < 2.5:
        return TWO_R
    if t < 4.9:
        return MED_ADELE_T
    if t < 7.0:
        return MED_HONEY_3Q
    if t < 10.2:
        return TWO_R
    return MED_HONEY_3Q


def c06_pose(S, t):
    o = back(lin(t, 0.15, 0.45), 2.2)
    jo, k = couch_scene(S, t, contract_open=o)
    a, h = S.adele, S.honey
    idle(a, t, 1.0)
    HB.look_at(a, HONEY_HEAD_SEAT, 0.7)
    # 룸메이트 계약서! (0.3) 쾅 → 제1조! 날개 번쩍 (1.0)
    slam = HB.env(t, 0.05, 0.5, fade=0.1)
    HB.adele_flip(a, "r", up=20, fwd=60, amt=slam)
    S.adele_body(tilt=R(18) * slam)
    HB.adele_flip(a, "r", up=150, fwd=10, amt=beat(t, 1.0, 2.4))
    # 이 집 돌은 전부 내 거! (2.6~4.7): 두 날개로 집 전체를 쓸기
    sw = beat(t, 2.7, 4.6)
    s = math.sin(math.pi * lin(t, 2.7, 4.6))
    HB.adele_flip(a, "l", up=60 + 40 * s, fwd=30, amt=sw)
    HB.adele_flip(a, "r", up=60 + 40 * s, fwd=30, amt=sw)
    HB.look_at(a, MED_ADELE_T.loc, sw * 0.6)
    # 허니 '상관없어'(5.0) — 아델 쪽 한 번도 안 봄, 꿀단지만
    HB.adele_pose_hands_on_hips(a, HB.env(t, 4.8, 6.9))
    S.expr(a, {"angry": 0.6, "wide": 0.4} if t < 7 else {"angry": 0.8})
    # 제2조! 냉장고 위칸은 내 생선! (7.1~9.9): 냉장고 쪽(화면 오른쪽 멀리) 가리킴
    HB.adele_pose_point(a, "r", (1.7, -0.9, 0.8), beat(t, 7.2, 9.9))
    HB.adele_pose_hands_on_hips(a, HB.env(t, 10.0, None))
    # 허니
    HB.look_at(h, JAR_LOOK, 1.0)
    h.neck.rotation_euler.z += R(3) * math.sin(t * 0.7)
    HB.shrug(h, 0.35 * beat(t, 5.1, 6.6), side="r")
    HB.shrug(h, 0.35 * beat(t, 10.4, 12.0), side="r")
    S.expr(h, {"deadpan": 1.0})


def c07_pose(S, t):
    jo, k = couch_scene(S, t)
    a, h = S.adele, S.honey
    # 제3조. 집 안에서 꿀 금지. (0.3~2.9): 몸 숙여 허니 쪽으로 들이대며 날개로 꿀단지 콕
    lean = beat(t, 0.2, 3.2, fade=0.35)
    S.adele_body(tilt=R(18) * lean)
    HB.look_at(a, HONEY_HEAD_SEAT, 1.0)
    HB.adele_pose_point(a, "r", (HONEY_SEAT[0], HONEY_SEAT[1] - 0.1, 0.62), beat(t, 1.4, 3.0), look=False)
    S.expr(a, {"smug": 1.0})
    HB.adele_pose_arms_crossed(a, HB.env(t, 3.1, None, fade=0.3))
    # 정적 → 허니가 아주 천천히 고개를 돌림 (3.0 ~ 5.6)
    turn = ease(lin(t, 3.0, 5.6))
    HB.look_at(h, JAR_LOOK, 1 - turn)
    HB.look_at(h, ADELE_HEAD_TABLE, turn)
    S.expr(h, {"deadpan": 1.0})
    if t > 4.0:
        S.expr(a, {"shock": ease(lin(t, 4.0, 4.6)) * 0.7, "smug": 1 - ease(lin(t, 4.0, 4.6))})
        a.head.rotation_euler.x += R(-6) * ease(lin(t, 4.0, 4.4))


def c07_cam(S, t):
    # 투샷 → 허니가 고개 돌리는 동안 허니 쪽으로 천천히 밀기
    if t < 3.0:     # 제3조 대사: 마스터 투샷
        return TWO_R
    # 정적 — 허니 3/4 미디엄으로 컷, 고개를 돌리는 동안 천천히 밀기
    k = ease(lin(t, 3.0, 6.6))
    c = MED_HONEY_3Q
    return Cam(c.loc, c.target, lerp(38, 50, k))


CUTS = [
    # ---------------- 콜드오픈 (예전 PRE_SEGMENTS 0:00~0:25.5 를 네 컷으로)
    Cut("c01", 7.6, c01_pose, c01_cam,
        lines=[("l001", 5.6)],
        cues=[(0.9, "applause", 3.2), (4.0, "laugh", 2.2), (7.25, "laugh", 2.4)],
        sfx=[(0.25, "door_slam"), (3.95, "thud"), (4.1, "flap")],
        note="현관 쾅 → 아델 배낭 메고 입장(박수) → 인사하다 발라당 → 버둥 → 벌떡 '브루클린!'"),
    Cut("c02", 3.0, c02_pose, C02_CAM,
        lines=[("l002", 0.7)],
        cues=[(2.5, "laugh", 2.2)],
        sfx=[(2.2, "peck")],
        note="컵받침 발견 → 카메라 보고 '그거 내 돌이야?' → 배낭에 휙"),
    Cut("c03", 6.3, c03_pose, c03_cam,
        lines=[("l003", 2.0)],
        cues=[(4.55, "big_laugh", 3.4)],
        sfx=[(0.4, "creak"), (1.25, "wood_crack"), (2.2, "buzz", 12.5), (3.65, "peck"), (4.0, "peck"), (4.8, "chew", 8.0)],
        note="마루가 터지고 회백색 '돌' → 콕콕 → 눈 뜨는 허니 정수리"),
    Cut("c04", 8.6, c04_pose, c04_cam,
        lines=[("l004", 0.4), ("l005", 2.4), ("l006", 4.1), ("l007", 6.1)],
        cues=[(3.9, "chuckle", 1.8), (7.1, "big_laugh", 3.0), (8.1, "applause", 2.5)],
        sfx=[(0.25, "squawk"), (0.3, "flap"), (6.9, "slide_down")],
        note="꽈아아악! 덤벼! / 새 룸메이트? / 문으로 와! / 문은 느려. → 허니 엘리베이터 하강, 아델 카메라 보고 얼음"),
    # ---------------- 1막
    Cut("c06", 12.8, c06_pose, c06_cam,
        lines=[("l008", 0.3), ("l009", 2.6), ("l010", 5.0), ("l011", 7.1), ("l012", 10.3)],
        cues=[(7.0, "chuckle", 1.4), (12.1, "laugh", 2.2)],
        sfx=[(0.42, "thud")], note="피자 상자 계약서 쾅 / 상관없어 x2"),
    Cut("c07", 6.6, c07_pose, c07_cam,
        lines=[("l013", 0.3)],
        cues=[(3.1, "ooh", 2.2)],
        note="제3조 꿀 금지 → 정적 → 허니 천천히 고개 돌림"),
]


# ---- 파트별 컷: ep1_part_a.py (c08~c12), ep1_part_b.py (c13~c19), ep1_part_c.py (c20~c25)
import importlib as _il
for _m in ("ep1_part_a", "ep1_part_b", "ep1_part_c"):
    try:
        CUTS += _il.import_module(_m).CUTS
    except ModuleNotFoundError:
        pass
