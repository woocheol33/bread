"""1화 파트 A — 컷 c08 ~ c12 (0:43 ~ 1:15). 두발 시트콤 연출판 (허니·아델·래리 모두 두 발).

c08  허니가 제3조를 발톱으로 북 찢어 먹음 → 아델 깃털 두 배 부풀기 → "피자 상자야."
c09  창문이 덜컥 — 래리가 노크 없이 비상계단에서 진입(APPLAUSE) → 소파 탁자에 뛰어올라 병뚜껑 도장 "5달러"
c10  래리가 아델 조약돌을 물그릇에 싹싹 세척해 판매 → "……그거 내 돌이야?" / "이제 아니지."
c11  아델 부들부들 정어리 지불, 돌 끌어안음 / 래리는 뒷걸음질로 돌 하나 더 슬쩍 → 카메라에 눈길
c12  냉장고 자물쇠 → 허니가 발톱 하나로 1초 만에 딸깍 → 숟가락 "열렸어."
"""
import math
try:
    import bpy  # noqa: F401  (bpy 를 먼저 올려야 mathutils 가 보인다)
    from mathutils import Matrix, Vector, Euler
except ImportError:   # bpy 없는 환경(타임라인만 계산)에서도 import 가능하게
    Matrix = Vector = Euler = None

from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, waddle, trot, hop, wobble
from ep1_cuts import (couch_scene, HONEY_SEAT, ADELE_TABLE, COUCH_Z, TABLE_Z, CONTRACT, base, cheat_face, idle,
                      beat, scrap, sit_legs, reach_world, hug_jar, two_cam, single, HONEY_HEAD_SEAT)
import honey_biped as HB

R = math.radians

# ---------------------------------------------------------------- 자리 (파트 A 공용)
BRIDGE = (-0.95, 1.22)          # 허니: 앞발은 탁자, 엉덩이는 소파 (다리 놓기)
BRIDGE_TURN = R(8)
BRIDGE_Z = 0.45
ADELE_BACK = (-1.36, 0.74)      # 아델: 허니가 다가오자 탁자 왼쪽 끝으로 물러남
PILE = (-0.15, 0.42)            # 아델 조약돌 더미 (바닥, 탁자 오른쪽 앞)
BOWL = (0.13, 0.13)             # 아델 물그릇
ADELE_FLOOR = (-0.36, 0.16)     # c10~c11 바닥의 아델
LARRY_WASH = (0.13, 0.29)       # 래리: 물그릇 뒤 (카메라 쪽을 보며 세척)
LARRY_TABLE = (-0.54, 0.55)     # 래리: 탁자 오른쪽 끝


# ---------------------------------------------------------------- 도구
def place_pitched(rig, x, y, turn, z=0.0, pitch=0.0, piv=0.18, roll=0.0):
    """리그를 (x,y,z)에 두되, 로컬 (0,piv,0) 점을 축으로 앞뒤 기울임(pitch<0 = 앞이 들림)."""
    Rm = Matrix.Rotation(turn, 3, "Z") @ Matrix.Rotation(roll, 3, "Y") @ Matrix.Rotation(pitch, 3, "X")
    Rz = Matrix.Rotation(turn, 3, "Z")
    P = Vector((0, piv, 0))
    pw = Vector((x, y, z)) + Rz @ P
    rig.root.location = pw - Rm @ P
    rig.root.rotation_euler = (pitch, roll, turn)


def flip_out(a, lift, fwd=0.0, spin=None):
    """아델 지느러미 양쪽 대칭으로 옆으로 뻗기. lift(rad)=들어 올림, fwd=앞으로 기울임,
    spin=칼날을 긴 축으로 돌려 납작한 면이 카메라에 보이게 (옆으로 든 칼날은 정면에서 선처럼 보여서).
    (flip_r 은 X 거울 스케일 → Y·Z 회전 부호 반대가 대칭)"""
    if spin is None:
        spin = R(75) * min(1.0, abs(lift) / R(40))
    for f, sg in ((a.flip_l, 1), (a.flip_r, -1)):
        M = Matrix.Rotation(sg * lift, 3, "Y") @ Matrix.Rotation(fwd, 3, "X") @ Matrix.Rotation(sg * spin, 3, "Z")
        f.rotation_euler = M.to_euler("XYZ")


def adele_puff(S, amt, jitter=0.0):
    """깃털 곤두세워 몸 부풀리기: amt 0..1 (1 = 털뭉치 공)."""
    a = S.adele
    sx = 1 + 0.9 * amt + jitter
    sz = 1 + 0.32 * amt + jitter * 0.5
    a.body.scale = (sx, sx, sz)
    if amt > 0.05:  # 지느러미는 짧게 옆으로 뻗침 (공에서 삐죽)
        sp = R(55) * amt
        flip_out(a, sp, R(-15) * amt)


def show_floor_props(S, steal_taken=False, wash_peb=False):
    """조약돌 더미 + 물그릇 (c09~c11 계속 같은 자리)."""
    pile = S.prop("pebble_pile", key="pa_pile", n=22, center=(0, 0, 0), radius=0.12, seed=8)
    S.show(pile, (PILE[0], PILE[1], 0.0))
    bowl = S.prop("water_bowl", key="pa_bowl")
    S.show(bowl, (BOWL[0], BOWL[1], 0.0), (0, 0, R(200)))
    return pile, bowl


def contract_c3(S, k):
    """계약서 제3조 조각 (part 'clause3') + 처음 상태(로컬) 기록."""
    c3 = S.P.part(k, "clause3")
    if "pa_c3_home" not in S.extra:
        S.extra["pa_c3_home"] = c3.matrix_basis.copy()
    return c3


def contract_eaten(S, k):
    c3 = contract_c3(S, k)
    c3.matrix_basis = S.extra["pa_c3_home"]
    c3.scale = (0.0005, 0.0005, 0.0005)


def head_mat(S, rig, off, rot, scl=1.0):
    S.bpy.context.view_layer.update()
    return (rig.head.matrix_world @ Matrix.Translation(Vector(off)) @ Euler(rot).to_matrix().to_4x4()
            @ Matrix.Diagonal((scl, scl, scl, 1.0)))


def blend_mat(m0, m1, x):
    l0, q0, s0 = m0.decompose()
    l1, q1, s1 = m1.decompose()
    xc = min(1.0, max(0.0, x))
    return Matrix.LocRotScale(l0.lerp(l1, x), q0.slerp(q1, xc), s0.lerp(s1, xc))


def warp(t, pts):
    """구간별 선형 시간 재매핑: pts = [(새 시간, 원래 시간), ...] (대사 타이밍에 동작을 맞춰 압축)."""
    for (n0, o0), (n1, o1) in zip(pts, pts[1:]):
        if t <= n1:
            return o0 + (o1 - o0) * (t - n0) / (n1 - n0)
    (n0, o0), (n1, o1) = pts[-2], pts[-1]
    return o1 + (t - n1) * (o1 - o0) / (n1 - n0)


def chew(t, hz=2.3, base=0.12, amp=0.38):
    return base + amp * abs(math.sin(t * math.pi * hz))


def honey_bridge(S, t, look=(0.0, 0.0), chewing=False):
    """허니: 소파→탁자 다리 놓은 자세 (c09~c11 배경)."""
    h = S.honey
    breathe = 0.004 * math.sin(t * 2.1)
    place_pitched(h, BRIDGE[0], BRIDGE[1], BRIDGE_TURN, BRIDGE_Z + breathe, R(2))
    h.neck.rotation_euler = (R(8) + look[0], 0, look[1])
    S.expr(h, {"deadpan": 1.0})
    if chewing:
        S.talk_override(h, chew(t, 1.6, 0.05, 0.2))


def larry_arms(S, side, arm=None, elbow=None, wrist=None):
    L = S.larry
    if arm is not None:
        getattr(L, f"arm_{side}").rotation_euler = tuple(R(v) for v in arm)
    if elbow is not None:
        getattr(L, f"elbow_{side}").rotation_euler = tuple(R(v) for v in elbow)
    if wrist is not None:
        getattr(L, f"wrist_{side}").rotation_euler = tuple(R(v) for v in wrist)


def larry_walk(S, p0, p1, t0, t1, t, turn_to=None, z=0.0, rate=3.4, pose=0.0):
    """래리 네발/반쯤 선 종종걸음."""
    L = S.larry
    S.L.larry_pose(L, pose)
    walking = trot(S, L, p0, p1, t0, t1, t, rate=rate, turn_to=turn_to, z=z)
    if walking:
        ph = (t - t0) * 2 * math.pi * rate
        for side, s in (("l", 1), ("r", -1)):
            arm = getattr(L, f"arm_{side}")
            arm.rotation_euler.x += R(22) * math.sin(ph) * s
        L.tail.rotation_euler.z = R(12) * math.sin(ph * 0.5)
    return walking



# ---------------------------------------------------------------- 두발 연출 자리
RIP = (-0.3, 0.64)                     # 허니: 테이블 오른쪽 끝 옆 (계약서 맨 아래 제3조를 찢는 자리)
RIP_TURN = face_dir(-1.0, -0.45)
ADELE_HEAD = (ADELE_TABLE[0], ADELE_TABLE[1], 0.95)
H_HEAD_RIP = (RIP[0], RIP[1], 0.56)
LARRY_TABLE_UP = (-0.55, 0.92)         # 래리: 테이블 오른쪽 뒤 위 (도장 찍는 자리)
LARRY_WIN_FLOOR = (1.0, 2.0)
A_FLOOR = (-0.32, 0.18)                # c10~c11 바닥의 아델
LARRY_PAY = (0.06, 0.32)
H_BACK = (0.45, 0.64)                  # c10~c11 오른쪽 뒤에서 팔짱 낀 허니


def larry_stand_arms(S):
    """두발로 선 래리 기본 팔 (가슴 앞 너구리 손)."""
    larry_arms(S, "l", (40, 10, 0), (-70, 0, 0))
    larry_arms(S, "r", (40, -10, 0), (-70, 0, 0))


def honey_hop_off(S, h, t, t0, t1, p_seat, p_floor, turn0, turn1):
    """소파에서 앞으로 폴짝 내려섬 (sit_at 역재생)."""
    u = lin(t, t0, t1)
    x, y = vlerp(p_seat, p_floor, ease(u))
    HB.sit_at(S, h, x, y, (COUCH_Z - 0.03), lerp(turn0, turn1, ease(u)), amt=1 - u, hop_h=0.1)
    sit_legs(h, amt=1 - u)
    return u >= 1.0


# ================================================================ c08 — 제3조 찢어 먹기
CU_HONEY = Cam((-0.52, -0.35, 0.78), (RIP[0] - 0.08, RIP[1], 0.42), 38)
CU_ADELE = Cam((-1.0, -0.6, 1.05), (ADELE_TABLE[0] + 0.05, ADELE_TABLE[1], 0.76), 36)
TWO_C08 = two_cam(ADELE_TABLE, RIP, z=0.6, pad=0.75, lens=28, h=0.78)


def c08_cam(S, t):
    if t < 4.45:
        return CU_HONEY
    if t < 6.85:
        return CU_ADELE
    return TWO_C08


T_RIP = 1.8
T_GULP = 7.15


def c08_pose(S, t):
    jo, k = couch_scene(S, t, honey=False, clause3=t < T_RIP)
    show_floor_props(S)
    h, a = S.honey, S.adele
    # ---- 허니: 소파에서 폴짝 (0.15~0.6) → 두 걸음 (0.6~1.3) → 발톱 들어 쾅/북 (1.5~1.8) → 입으로
    if t < 0.6:
        honey_hop_off(S, h, t, 0.15, 0.6, HONEY_SEAT, (-0.3, 1.3), R(-22), face_dir(0.3, -1))
        HB.look_at(h, ADELE_HEAD, 1.0)
        S.show(jo, (-0.4, 1.66, COUCH_Z), (0, 0, R(15)))
    else:
        HB.walk(S, h, (-0.3, 1.3), RIP, 0.6, 1.3, t, rate=2.6, turn_to=RIP_TURN)
        S.show(jo, (-0.4, 1.66, COUCH_Z), (0, 0, R(15)))
        c3w = (CONTRACT[0] + 0.1, CONTRACT[1] - 0.15, TABLE_Z + 0.01)
        raise_ = HB.env(t, 1.35, 2.35, fade=0.2)
        slam = ease(lin(t, 1.62, 1.78))
        to_mouth = ease(lin(t, 1.9, 2.25)) * (1 - ease(lin(t, 2.6, 2.9)))
        HB.lean(h, raise_, 24)
        hi = (c3w[0], c3w[1] - 0.02, c3w[2] + 0.14)
        tgt = Vector(hi).lerp(Vector(c3w), slam) if t < 1.9 else Vector(c3w)
        HB.reach(h, "l", (-0.13, -0.05, 0.02), pole=(1.0, 0.5, -0.5), amt=raise_ * 0.6)
        reach_world(h, "r", tuple(tgt), raise_ * (1 - to_mouth), pole=(1.0, 0.3, -0.6))
        HB.reach(h, "r", (0.02, -0.12, 0.36), pole=(1.0, 0.2, -0.8), amt=to_mouth)
        HB.look_at(h, c3w, raise_ * (1 - ease(lin(t, 1.95, 2.3))))
        if T_RIP <= t < 2.4:
            scrap(S, (0, -0.02, -0.03), parent=h.hand_r, rot=(R(90), 0, 0))
        # 씹으며 아델 쪽 (없는 조항이야.) → 팔짱
        HB.look_at(h, ADELE_HEAD, ease(lin(t, 2.1, 2.5)))
        HB.arms_crossed(h, HB.env(t, 3.0, None, fade=0.35))
        gulp = hop(t, T_GULP, 0.25, 1.0)
        h.neck.rotation_euler.x += R(12) * gulp
        # 피자 상자야. (7.6) — 팔짱 풀고 으쓱
        HB.shrug(h, beat(t, 7.65, 9.6, fade=0.25))
    S.expr(h, {"deadpan": 1.0})
    if 2.0 < t < T_GULP + 0.1 and not (2.35 < t < 4.2):
        S.talk_override(h, chew(t))
    # ---- 아델: 테이블 위 연단. 찢기면 얼음 → 부풀기(4.62) → 계약서를 먹어?! (5.2) 버둥 → 피자 상자야에 할 말 잃음
    S.place(a, ADELE_TABLE[0], ADELE_TABLE[1], face_dir(0.6, -0.7), TABLE_Z)
    HB.look_at(a, H_HEAD_RIP, 1.0)
    HB.adele_pose_arms_crossed(a, 1 - ease(lin(t, 1.7, 1.9)))
    if t > T_RIP:
        S.expr(a, {"shock": 1.0})
        a.head.rotation_euler.x += R(-8) * hop(t, T_RIP, 0.3, 1.0)
    puff = back(lin(t, 4.6, 4.85)) * (1 - ease(lin(t, 9.3, 9.9)) * 0.6)
    if t > 4.55:
        jit = 0.02 * math.sin(t * 2 * math.pi * 13)
        adele_puff(S, puff, jit)
        HB.adele_pose_flail(a, t, HB.env(t, 5.1, 6.7, fade=0.15) * 0.8, hz=6)
        S.expr(a, {"angry": 0.6, "shock": 0.4} if t < 7.6 else {"shock": 0.5, "deadpan": 0.5})
        if t > 7.6:
            a.head.rotation_euler.x += R(4) * math.sin(t * 9) * 0.3


# ================================================================ c09 — 래리 창문 진입
CAM_WIN = Cam((0.45, 0.75, 0.8), (1.12, 2.5, 0.78), 34)
CAM_REACT = two_cam(ADELE_TABLE, RIP, z=0.62, pad=0.75, lens=28, h=0.8)
CAM_STAMP = two_cam(ADELE_TABLE, RIP, z=0.66, pad=0.62, lens=32, h=0.84)
LARRY_OUT = (1.15, 3.02)
LARRY_SILL = (1.15, 2.6)


def c09_cam(S, t):
    if t < 3.9:
        return CAM_WIN
    if t < 5.6:
        return CAM_REACT
    return CAM_STAMP


def c09_pose(S, t):
    rattle = 0.006 * math.sin(t * 70) * (0.15 < t < 0.35)
    jo, k = couch_scene(S, t, honey=False, clause3=False)
    S.SA.open_window(S.sd, max(0.0, ease(lin(t, 0.38, 0.78)) + rattle))
    show_floor_props(S)
    S.show(jo, (-0.4, 1.66, COUCH_Z), (0, 0, R(15)))
    h, a, L = S.honey, S.adele, S.larry
    # ---- 래리: 창턱 밖에서 쏙 → 창턱 위로 (1.4~1.75) → 짠! (박수) → 안녕! 손 흔들기 → 바닥으로
    if t < 1.4:
        z = lerp(-0.25, 0.42, back(lin(t, 0.62, 0.95), 1.2))
        HB.larry_upright(S, L, LARRY_OUT[0], LARRY_OUT[1], 0.0)
        L.root.location.z = z
        L.neck.rotation_euler.z = R(28) * math.sin((t - 0.95) * 7) * (t > 0.95)
        larry_arms(S, "l", (-30, 0, 0), (-60, 0, 0))
        larry_arms(S, "r", (-30, 0, 0), (-60, 0, 0))
    elif t < 3.9:
        x = ease(lin(t, 1.4, 1.75))
        px, py = vlerp(LARRY_OUT, LARRY_SILL, x)
        HB.larry_upright(S, L, px, py, face_dir(-0.3, -1))
        L.root.location.z = lerp(0.42, 0.74, x) + hop(t, 1.4, 0.35, 0.12)
        ta = back(lin(t, 1.8, 2.05))
        larry_arms(S, "l", (-20 - 30 * ta, 55 * ta, 0), (-40 * (1 - ta), 0, 0))
        larry_arms(S, "r", (-20 - 30 * ta, -55 * ta, 0), (-40 * (1 - ta), 0, 0))
        if t > 2.2:
            wv = ease(lin(t, 2.2, 2.4))
            larry_arms(S, "r", (-150 * wv - 50 * (1 - wv), -30, 0), (-30 * wv + 25 * wv * math.sin(t * 14), 0, 0))
        L.neck.rotation_euler.z = R(-8) + R(6) * math.sin(t * 3)
    elif t < 4.35:
        x = ease(lin(t, 3.9, 4.3))
        px, py = vlerp(LARRY_SILL, LARRY_WIN_FLOOR, x)
        HB.larry_upright(S, L, px, py, face_dir(-0.6, -1))
        L.root.location.z = lerp(0.74, 0.0, x) + hop(t, 3.9, 0.4, 0.2)
        larry_stand_arms(S)
    elif t < 5.6:
        HB.larry_walk_upright(S, L, LARRY_WIN_FLOOR, (-0.3, 1.18), 4.35, 5.6, t, rate=3.2)
    else:
        # 테이블 위로 폴짝 → 도장 꺼내 들고 영업 → 8.45 쾅
        x = ease(lin(t, 5.6, 5.95))
        px, py = vlerp((-0.3, 1.18), LARRY_TABLE_UP, x)
        HB.larry_upright(S, L, px, py, face_dir(-0.45, -1.0))
        L.root.location.z = lerp(0.0, TABLE_Z, x) + hop(t, 5.6, 0.35, 0.18)
        stamp = S.prop("bottlecap_stamp")
        show = back(lin(t, 6.5, 6.8)) * (1 - ease(lin(t, 8.15, 8.35)))
        slam = ease(lin(t, 8.25, 8.45)) * (1 - ease(lin(t, 8.9, 9.3)))
        larry_arms(S, "r", (-40 - 70 * show + 30 * slam, -20 * show, 0), (-82 + 50 * show + 20 * slam, 0, 0))
        S.show(stamp, (0, -0.01, 0.0), (R(-90) + R(70) * show + R(8) * math.sin(t * 6), 0, 0), parent=L.hand_r)
        larry_arms(S, "l", (-10 + 40 * HB.env(t, 7.4, 8.1), 25, 0), (-50, 0, 0))   # '5달러' 손바닥 쫙
        L.neck.rotation_euler.z = R(-10) + R(5) * math.sin(t * 2.5)
        L.root.location.z -= 0.03 * slam
    # ---- 허니: 테이블 뒤 통로에 서서 씹다가 → 창문 소리에 고개 (0.5) → '안녕!'에 무심히 손 흔들어 줌
    win = (1.15, 2.55, 0.9)
    lx = L.root.location
    # 몸통도 보는 쪽으로 돌리되 카메라 쪽 3/4 치팅 (뒤통수만 보이지 않게)
    tw = ease(lin(t, 0.5, 1.0)); tl = ease(lin(t, 4.0, 4.6))
    d0 = (math.cos(RIP_TURN), math.sin(RIP_TURN))
    d1 = (math.cos(cheat_face(RIP, win, 1.4)), math.sin(cheat_face(RIP, win, 1.4)))
    d2 = (math.cos(cheat_face(RIP, (lx.x, lx.y), 1.0)), math.sin(cheat_face(RIP, (lx.x, lx.y), 1.0)))
    dx_ = lerp(lerp(d0[0], d1[0], tw), d2[0], tl); dy_ = lerp(lerp(d0[1], d1[1], tw), d2[1], tl)
    S.place(h, RIP[0], RIP[1], math.atan2(dy_, dx_))
    HB.look_at(h, ADELE_HEAD, 1 - ease(lin(t, 0.5, 0.8)))
    HB.look_at(h, win if t < 4.0 else (lx.x, lx.y, 0.6 + lx.z), ease(lin(t, 0.5, 0.8)))
    HB.arms_crossed(h, 1 - HB.env(t, 2.7, 3.7))
    HB.wave(h, "r", t, 0.75 * HB.env(t, 2.8, 3.7), hz=1.3)
    S.expr(h, "deadpan")
    S.talk_override(h, chew(t, 1.6, 0.05, 0.2) if t < 2.6 else 0.0)
    # ---- 아델: 부푼 채 → 창문으로 더블테이크 (허니→창→허니→창!) → 바람 빠짐(4.5~5.0) → 래리를 노려봄
    S.place(a, ADELE_TABLE[0], ADELE_TABLE[1], face_dir(0.6, -0.7), TABLE_Z)
    defl = ease(lin(t, 4.5, 5.0))
    puff = 0.4 * (1.0 - defl)
    jit = 0.02 * math.sin(t * 2 * math.pi * 13) * puff + 0.06 * defl * (1 - defl) * math.sin(t * 60)
    adele_puff(S, puff, jit)
    if t < 0.55 or 0.95 < t < 1.25:
        tgt = H_HEAD_RIP
    elif t < 4.0:
        tgt = win
    else:
        tgt = (lx.x, lx.y, 0.5 + lx.z)
    HB.look_at(a, tgt, 1.0)
    S.expr(a, {"angry": 0.6, "shock": 0.4} if t < 0.55 else {"wide": 1.0} if t < 4.5 else {"deadpan": 0.7, "angry": 0.3})
    HB.adele_pose_arms_crossed(a, HB.env(t, 5.4, None, fade=0.3))
    a.head.rotation_euler.y += R(10) * HB.env(t, 6.2, None)     # 의심의 갸웃


# ================================================================ c10 — 돌 세척 판매
CAM_WASH = two_cam(A_FLOOR, H_BACK, z=0.42, pad=0.66, lens=29, h=0.4)
MED_A_FLOOR = single(A_FLOOR, z=0.36, d=1.05, lens=36, side=0.42, h=0.46)       # '……그거 내 돌이야?' 아델 미디엄 (래리 쪽 앞에서)
TWO_LH = two_cam((0.13, 0.36), H_BACK, z=0.36, pad=0.78, lens=32, h=0.38, dx=0.06)       # '이제 아니지.' 래리+허니 미디엄 투샷


def c10_cam(S, t):
    if t < 6.45:
        return CAM_WASH
    if t < 8.4:
        return MED_A_FLOOR
    return TWO_LH
C10_K = 1.0


def wash_peb(S):
    return S.prop("pebble", key="pa_wpeb", seed=77, size=0.042)


def c10_pose(S, t):
    jo, k = couch_scene(S, t, honey=False, adele=False, clause3=False)
    pile, bowl = show_floor_props(S)
    S.show(jo, (-0.4, 1.66, COUCH_Z), (0, 0, R(15)))
    h, a, L = S.honey, S.adele, S.larry
    peb = wash_peb(S)
    # ---- 래리: 더미에서 하나 집어(0.25) → 물그릇 앞 쪼그려 싹싹(0.9~3.0) → 일어나 보석상처럼 들어 보임(3.4~)
    if t < 0.7:
        HB.larry_walk_upright(S, L, (-0.12, 0.62), (0.13, 0.36), 0.25, 0.7, t, rate=3.0, turn_to=face_dir(-0.2, -1))
        S.show(peb, (0, -0.01, -0.01), (0, 0, 0), parent=L.hand_r)
    else:
        crouch = HB.env(t, 0.7, 3.3, fade=0.25)
        HB.larry_upright(S, L, 0.13, 0.36, face_dir(-0.2, -1))
        S.L.larry_pose(L, 1.0 - 0.45 * crouch)
        scrub = math.sin(t * 2 * math.pi * 4.5) * HB.env(t, 0.9, 2.95)
        larry_arms(S, "l", (lerp(40, 10, crouch) + 12 * scrub, 15, 0), (lerp(-70, -20, crouch), 0, 0))
        larry_arms(S, "r", (lerp(40, 10, crouch) - 12 * scrub, -15, 0), (lerp(-70, -20, crouch), 0, 0))
        show = HB.env(t, 3.4, 8.3, fade=0.25)
        hide = HB.env(t, 8.4, None, fade=0.15)
        larry_arms(S, "r", (-40 - 70 * show + 60 * hide, -20 * show + 30 * hide, 0),
                   (-82 + 50 * show - 20 * hide, 0, 0)) if (show + hide) > 0.02 else None
        L.neck.rotation_euler.z = R(-10) + R(5) * math.sin(t * 2.5)
        if hide > 0.5:
            L.neck.rotation_euler.y = R(-10)
        S.show(peb, (0, -0.01, -0.012), (0, 0, 0), parent=L.hand_r)
        drip = 0.5 + 0.5 * math.sin(t * 9)
        _ = drip
    # ---- 아델: 왼쪽에서 물끄러미 → '……그거 내 돌이야?' (6.7) 황홀하게 날개 뻗음 → '이제 아니지.' 얼음
    A_TURN = cheat_face(A_FLOOR, LARRY_PAY, 0.7)
    S.place(a, A_FLOOR[0], A_FLOOR[1], A_TURN)
    S.bpy.context.view_layer.update()
    pp = peb.matrix_world.translation
    HB.look_at(a, (pp.x, pp.y, pp.z), 1.0)
    HB.adele_pose_arms_crossed(a, 1 - HB.env(t, 6.2, None))
    S.expr(a, {"deadpan": 1.0} if t < 6.3 else {"wide": 1.0} if t < 8.6 else {"shock": 1.0})
    want = HB.env(t, 6.6, 8.6, fade=0.3)
    HB.adele_flip_dir(a, "r", (0.6, -0.8, 0.25), amt=want)
    HB.adele_flip(a, "l", up=20, fwd=40, amt=want)
    S.adele_body(tilt=R(14) * want, roll=R(3) * math.sin(t * 2.4) * want)
    if t > 8.6:
        HB.adele_flip_dir(a, "r", (0.6, -0.8, 0.0), amt=1 - ease(lin(t, 8.6, 9.6)))
    # ---- 허니: 뒤에서 팔짱 끼고 무심히 지켜봄 (리스너 리액션)
    S.place(h, H_BACK[0], H_BACK[1], cheat_face(H_BACK, (0.13, 0.36), 0.4))
    HB.arms_crossed(h, 1.0)
    HB.look_at(h, (0.13, 0.36, 0.4), 1.0)
    if t > 8.6:
        HB.look_at(h, TWO_LH.loc, HB.env(t, 8.9, None, fade=0.15))   # '이제 아니지' → 카메라 흘끔
    S.expr(h, "deadpan")


# ================================================================ c11 — 정어리 지불, 하나 더 슬쩍
CAM_PAY = two_cam((A_FLOOR[0] + 0.06, A_FLOOR[1]), H_BACK, z=0.42, pad=0.66, lens=30, h=0.4)
TWO_PAY = two_cam((A_FLOOR[0] + 0.12, A_FLOOR[1]), H_BACK, z=0.36, pad=0.5, lens=32, h=0.38)   # 아델↔래리 거래 투샷


def c11_cam(S, t):
    return TWO_PAY if t < 2.75 else CAM_PAY

C11_K = 1.3


def c11_pose(S, t):
    jo, k = couch_scene(S, t, honey=False, adele=False, clause3=False)
    pile, bowl = show_floor_props(S)
    S.show(jo, (-0.4, 1.66, COUCH_Z), (0, 0, R(15)))
    h, a, L = S.honey, S.adele, S.larry
    peb = wash_peb(S)
    sard = S.prop("sardine")
    peb2 = S.prop("pebble", key="pa_steal", seed=31, size=0.04)
    # ---- 아델: 부들부들 정어리를 부리로 내밀고 (0.2~1.1) → 돌 받아 꼭 끌어안음 (1.6~)
    S.place(a, A_FLOOR[0] + 0.12, A_FLOOR[1], cheat_face(A_FLOOR, LARRY_PAY, 0.5))
    shake = math.sin(t * 2 * math.pi * 11) * (1 - ease(lin(t, 1.1, 1.5)))
    S.adele_body(roll=R(3) * shake, tilt=R(16) * HB.env(t, 0.2, 1.15))
    HB.look_at(a, (LARRY_PAY[0], LARRY_PAY[1], 0.45), 1.0)
    if t < 1.12:
        S.show(sard, (0, -0.15, -0.02), (0, 0, R(90)), parent=a.head)
    S.expr(a, {"angry": 0.4, "shock": 0.6} if t < 1.6 else {"smug": 0.4, "wide": 0.6})
    hug = HB.env(t, 1.75, None, fade=0.3)
    HB.adele_pose_arms_crossed(a, hug)
    if t > 1.7:
        S.show(peb, (0, -0.19, 0.3), (0, 0, 0), parent=a.body)
        S.adele_body(roll=R(6) * math.sin(t * 5) * hug)
        a.head.rotation_euler.x += R(-12) * hug
    # ---- 래리: 정어리 받아(1.12) 킁(1.3) → 돌 건넴(1.7) → 뒷걸음질(2.9~3.7) 손을 등 뒤로 더미에서 하나 슬쩍 → 카메라에 윙크
    if t < 2.9:
        HB.larry_upright(S, L, LARRY_PAY[0], LARRY_PAY[1], face_dir(-0.45, -1))
        give = HB.env(t, 0.4, 1.8, fade=0.3)
        larry_arms(S, "r", (-40 - 50 * give, -15 * give, 0), (-82 + 45 * give, 0, 0))
        larry_arms(S, "l", (lerp(40, -60, HB.env(t, 0.9, 2.6)), 15, 0), (lerp(-70, -40, HB.env(t, 0.9, 2.6)), 0, 0))
        if t < 1.7:
            S.show(peb, (0, -0.01, -0.012), (0, 0, 0), parent=L.hand_r)
        if t > 1.12:
            S.show(sard, (0, -0.01, -0.02), (R(90), 0, 0), parent=L.hand_l)
        sn = HB.env(t, 1.2, 1.7)
        L.neck.rotation_euler.x += R(-10) * sn
    else:
        HB.larry_walk_upright(S, L, LARRY_PAY, (LARRY_PAY[0] - 0.1, LARRY_PAY[1] + 0.2), 2.9, 3.7, t, rate=2.4,
                              turn_from=face_dir(-0.45, -1), turn_to=face_dir(-0.2, -1))
        L.root.rotation_euler.z = face_dir(-0.3, -1)    # 뒷걸음질 (앞을 본 채)
        S.show(sard, (0, -0.01, -0.02), (R(90), 0, 0), parent=L.hand_l)
        larry_arms(S, "l", (-60, 15, 0), (-40, 0, 0))
        grab = HB.env(t, 3.0, None, fade=0.3)
        larry_arms(S, "r", (lerp(40, 75, grab), -25, 0), (lerp(-70, -10, grab), 0, 0))   # 손을 등 뒤 더미로
        if t > 3.6:
            S.show(peb2, (0, -0.01, -0.01), (0, 0, 0), parent=L.hand_r)
        HB.look_at  # noqa
        L.neck.rotation_euler.z = R(-25) * HB.env(t, 3.7, None)       # 카메라 쪽 흘끔
    # ---- 허니: 뒤에서 팔짱, 래리 손이 등 뒤로 가는 걸 봄 → 카메라
    S.place(h, H_BACK[0], H_BACK[1], cheat_face(H_BACK, (0.13, 0.36), 0.4))
    HB.arms_crossed(h, 1.0)
    HB.look_at(h, (LARRY_PAY[0], LARRY_PAY[1], 0.4), 1.0)
    HB.look_at(h, CAM_PAY.loc, HB.env(t, 3.75, None, fade=0.15))
    S.expr(h, "deadpan")


# ================================================================ c12 — 냉장고 자물쇠
CAM_FRIDGE = Cam((0.95, -2.55, 0.72), (1.42, -1.1, 0.42), 30)
CAM_LOCK = Cam((1.38, -2.05, 0.52), (1.7, -1.2, 0.42), 38)
CAM_FR_TWO = two_cam((1.18, -1.42), (1.6, -1.08), z=0.36, pad=0.55, lens=30, h=0.4)


def c12_cam(S, t):
    if t < 3.45:
        return CAM_FRIDGE
    if t < 4.45:
        return CAM_LOCK
    return CAM_FR_TWO


LOCK_POS = (1.786, -1.28, 0.322)      # 자물쇠 원점(몸통 바닥) — 문 앞면에 걸림
JAR_SHELF = (2.06, -0.95, 0.558)
ADELE_FR = (1.58, -1.38)
ADELE_POSE = (1.18, -1.42)
HONEY_START = (0.85, -0.3)
HONEY_PICK = (1.6, -1.08)
T_CLICK = 3.95


def fridge_lock_parts(S):
    """문 앞면 걸쇠 판 + 고리 (문 피벗에 붙음 → 문과 같이 열림). S.extra 캐시."""
    if "pa_hasp" in S.extra:
        return S.extra["pa_hasp"]
    import bmesh
    bpy, A = S.bpy, S.A
    steel = S.P.mat_metal("pa_hasp_steel", (0.6, 0.6, 0.62), 0.28, 0.35)
    piv = S.rig_set["fridge_door_pivot"]
    pl = Vector(piv.location)

    def box(name, size, loc_world):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = A.link(bpy.data.objects.new(name, me))
        ob.data.materials.append(steel)
        ob.parent = piv
        ob.location = Vector(loc_world) - pl
        bv = ob.modifiers.new("bv", "BEVEL")
        bv.width = 0.0012
        bv.segments = 2
        return ob
    plate = box("pa_hasp_plate", (0.004, 0.045, 0.075), (1.808, -1.27, 0.392))
    for dz in (-0.025, 0.025):
        A.sphere("pa_hasp_screw", 0.0035, steel, (-0.0025, 0.0, dz), plate, (0.5, 1, 1), seg=10)
    staple = A.torus("pa_hasp_staple", 0.0085, 0.0022, steel, tuple(Vector((1.8, -1.28, 0.375)) - pl), piv,
                     rot=(R(90), 0, R(90)))
    S.extra["pa_hasp"] = (plate, staple)
    return S.extra["pa_hasp"]



def c12_pose(S, t):
    base(S)
    fridge_lock_parts(S)
    h, a = S.honey, S.adele
    door = S.rig_set["fridge_door_pivot"]
    jar = S.prop("honey_jar", fill=0.7)
    lock = S.prop("padlock")
    shackle = S.P.part(lock, "shackle")
    shackle.location.z = 0.034
    shackle.rotation_euler.z = 0.0
    # ---- 문: 열림 → 쾅 닫힘(0.95) → 딸깍 후 스르륵 열림
    if t < 0.82:
        d = 1.0
    elif t < 1.0:
        d = 1.0 - ease(lin(t, 0.82, 0.98)) ** 2
    else:
        d = wobble(t, 9, 0.012, 14, 0.98) * (t < 1.4)
    d += 0.07 * ease(lin(t, 4.55, 5.0)) + wobble(t, 3, 0.012, 4, 5.0) * (t > 5.0)
    door.rotation_euler.z = -R(105) * max(0.0, d)
    push = ease(lin(t, 0.05, 0.4))
    S.show(jar, (lerp(1.94, JAR_SHELF[0], push), JAR_SHELF[1], JAR_SHELF[2]), (0, 0, R(20)))
    lock_dir = face_dir(1.0, 0.45)
    h_lock = face_dir(0.8, -0.7)
    cam_dir = cheat_face(ADELE_POSE, HONEY_PICK, 1.3)
    ta_dir = face_dir(CAM_FRIDGE.loc[0] - ADELE_FR[0], CAM_FRIDGE.loc[1] - ADELE_FR[1])   # '짠!' 은 카메라 정면
    # ---- 아델: 꿀단지 밀어 넣고 문 쾅 (0.75~0.95) → 자물쇠 철컥 (1.05~1.4) → 카메라로 '짠!' 계약 위반 방지 장치!
    if t < 1.5:
        S.place(a, ADELE_FR[0], ADELE_FR[1], lock_dir)
        sw = HB.env(t, 0.6, 1.0, fade=0.12)
        HB.adele_flip(a, "l", up=60, fwd=70, amt=sw)
        hk = HB.env(t, 1.0, 1.45, fade=0.12)
        HB.adele_flip_dir(a, "r", (0.25, -1.0, 0.1), amt=hk)
        HB.look_at(a, LOCK_POS, 1.0)
        S.expr(a, {"angry": 0.7, "smug": 0.3})
    else:
        HB.adele_walk(S, a, ADELE_FR, ADELE_POSE, 2.6, 3.3, t, rate=3.4, turn_from=ta_dir, turn_to=cam_dir)
        if t < 2.6:
            S.place(a, ADELE_FR[0], ADELE_FR[1], lerp(lock_dir, ta_dir, ease(lin(t, 1.5, 1.75))))
        ta = HB.env(t, 1.55, 2.7, fade=0.15)        # 짠! 날개 활짝
        HB.adele_flip(a, "l", up=130, fwd=15, amt=ta)
        HB.adele_flip(a, "r", up=130, fwd=15, amt=ta)
        S.adele_body(lift=0.02 * ta, tilt=R(-6) * ta)
        HB.look_at(a, CAM_FRIDGE.loc, ta)
        HB.adele_pose_arms_crossed(a, HB.env(t, 3.3, 6.0, fade=0.2))
        a.head.rotation_euler.x += R(-12) * HB.env(t, 3.3, 6.0)
        S.expr(a, "smug")
        # 더블 테이크: '열렸어.' → 흘끔 → 카메라 → 깨달음 → 홱! → 경악 → 카메라 보고 얼음
        if t > 5.0:
            hh = (h.root.location.x, h.root.location.y, 0.55)
            g1 = HB.env(t, 5.15, 5.65, fade=0.15)
            sn = HB.env(t, 6.05, 7.0, fade=0.1)
            HB.look_at(a, hh, max(g1, sn))
            if t > 6.05:
                S.expr(a, {"shock": 1.0, "wide": 0.6})
                HB.adele_pose_flail(a, t, HB.env(t, 6.05, 6.95, fade=0.08), hz=6)
                S.adele_body(lift=hop(t, 6.05, 0.3, 0.05))
            HB.look_at(a, CAM_FR_TWO.loc, HB.env(t, 6.95, None, fade=0.12))
            HB.adele_flip(a, "l", up=70, fwd=10, amt=HB.env(t, 6.95, None))
            HB.adele_flip(a, "r", up=70, fwd=10, amt=HB.env(t, 6.95, None))
    # ---- 자물쇠
    if t < 1.05:
        S.hide(lock)
    elif t < 1.38:
        S.bpy.context.view_layer.update()
        tip = a.flip_r.matrix_world @ Vector((-0.015, 0.0, -0.14))
        x = ease(lin(t, 1.05, 1.38))
        S.show(lock, tuple(Vector(tip).lerp(Vector(LOCK_POS), x)), (0, 0, R(-90)))
        shackle.location.z = 0.034 + 0.008 * (1 - x)
    elif t < T_CLICK:
        S.show(lock, LOCK_POS, (wobble(t, 4, R(10), 5, 1.38), 0, R(-90)))
    else:
        pop = back(lin(t, T_CLICK, T_CLICK + 0.12), 2.5)
        shackle.location.z = 0.034 + 0.008 * pop
        shackle.rotation_euler.z = R(70) * ease(lin(t, T_CLICK + 0.05, T_CLICK + 0.25))
        fall = lin(t, 4.2, 4.42)
        z = LOCK_POS[2] - LOCK_POS[2] * fall ** 2 + hop(t, 4.42, 0.15, 0.03)
        S.show(lock, (LOCK_POS[0] - 0.05 * fall - 0.03 * lin(t, 4.42, 4.6), LOCK_POS[1] - 0.02 * fall, max(0.0, z)),
               (R(80) * ease(fall) + wobble(t, 7, R(15), 9, 4.45), 0, R(-90) + R(25) * fall))
    # ---- 허니: 어슬렁 걸어와 (2.4~3.45) → 발톱 하나 쑥 (3.6~3.95) 딸깍 → 등 뒤에서 숟가락 '열렸어.' → 카메라
    if t < 2.4:
        S.place(h, 40, 40, 0)
    else:
        HB.walk(S, h, HONEY_START, HONEY_PICK, 2.4, 3.45, t, rate=2.2, turn_to=h_lock)
        if t > 3.45:
            pk = HB.env(t, 3.5, 4.25, fade=0.15)
            jab = hop(t, 3.8, 0.18, 1.0)
            reach_world(h, "l", (LOCK_POS[0] - 0.035 + 0.01 * jab, LOCK_POS[1], LOCK_POS[2] + 0.02), pk,
                        pole=(1.0, 0.2, -0.7))
            h.root.rotation_euler.z = lerp(h_lock, cheat_face(HONEY_PICK, ADELE_POSE, 1.2), ease(lin(t, 4.4, 4.8)))
            HB.look_at(h, LOCK_POS, pk)
            sp = S.prop("spoon")
            if t > 4.6:
                pop = back(lin(t, 4.6, 4.85), 2.0)
                HB.reach(h, "r", (0.12, -0.12, 0.33), pole=(1.0, 0.3, -0.6), amt=ease(lin(t, 4.6, 4.85)))
                HB.hold(h, "r", sp, (0, -0.02, 0.0), (R(180), 0, 0), scale=max(0.01, pop))
            HB.look_at(h, CAM_FR_TWO.loc, HB.env(t, 4.9, None, fade=0.2))
            HB.hand_on_hip(h, "l", HB.env(t, 4.5, None))
    S.expr(h, "deadpan")


def _c12_cues():
    return [(6.15, "laugh", 2.0)]


# ================================================================ 컷 목록
CUTS = [
    Cut("c08", 10.0, c08_pose, c08_cam,
        lines=[("l014", 2.35), ("l015", 5.2), ("l016", 7.6)],
        cues=[(4.28, "laugh", 1.7), (9.55, "laugh", 2.3)],
        sfx=[(0.8, "step"), (1.1, "step"), (1.78, "rip"), (1.95, "chew", 5.0), (4.62, "flap"), (4.66, "whoosh"),
             (6.3, "squawk"), (T_GULP, "gulp")],
        note="허니가 소파에서 내려와 제3조를 발톱으로 찢어 먹음 → 아델 부풀기 → '피자 상자야.'(으쓱)"),
    Cut("c09", 9.9, c09_pose, c09_cam,
        lines=[("l017", 2.2), ("l018", 6.1)],
        cues=[(1.85, "applause", 2.6), (9.4, "laugh", 2.0)],
        sfx=[(0.15, "creak"), (0.38, "window_slide"), (1.75, "step"), (4.5, "thud"), (4.95, "wilt"),
             (5.95, "step"), (6.65, "whoosh"), (8.45, "stamp")],
        note="창문 진입 + 박수 / 허니 무심히 손 흔듦, 아델 더블테이크·바람 빠짐 / 테이블 위 병뚜껑 도장 5달러"),
    Cut("c10", 10.0, c10_pose, c10_cam,
        lines=[("l019", 0.9), ("l020", 3.6), ("l021", 6.7), ("l022", 8.55)],
        cues=[(9.9, "laugh", 2.2)],
        sfx=[(0.25, "pebble_clatter"), (0.62, "step"), (0.75, "step"), (0.88, "splash"), (0.92, "scrub", 2.0),
             (3.05, "splash"), (8.42, "whoosh")],
        note="래리가 아델의 돌을 물그릇에 세척해 판매 / '그거 내 돌이야?' / '이제 아니지.'"),
    Cut("c11", round(5.9 / C11_K, 2), c11_pose, c11_cam,
        cues=[(1.231, "chuckle", 1.0), (2.692, "laugh", 2.2)],
        sfx=[(1.115, "whoosh"), (1.308, "sniff"), (2.231, "pebble_clatter"), (3.385, "step"), (3.615, "step")],
        note="아델 부들부들 정어리 지불, 돌 끌어안음 / 래리 뒷걸음질로 하나 더 슬쩍, 카메라에 눈길"),
    Cut("c12", 7.9, c12_pose, c12_cam,
        lines=[("l023", 1.6), ("l024", 4.95)],
        cues=_c12_cues(),
        sfx=[(0.95, "thud"), (1.4, "lock_click"), (2.55, "step"), (2.9, "step"), (3.25, "step"),
             (T_CLICK, "lock_click"), (4.42, "thud"), (4.55, "creak"), (4.6, "fridge_open"), (4.7, "metal_slide"),
             (6.07, "squawk"), (6.1, "whoosh")],
        note="냉장고 자물쇠 → 허니 발톱 하나로 1초 만에 딸깍 → 숟가락 '열렸어.' → 아델 더블테이크"),
]
