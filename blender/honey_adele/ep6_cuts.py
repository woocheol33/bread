"""6화 — "98%" (대본: scripts_ai/ep1_script_final.md, 줄 id a1nXXX → e6nXXX, build/ep6/id_map.json).

같은 아파트 세트를 스타트업 사무실로 쓴다. 허니(시니어 개발자, 무표정) · 아델(CEO) 공동창업.
꿀단지 = AI 사용료, 전구 스티커 돌 = 아델의 아이디어, 제럴드 = 로봇청소기 12대(AI 에이전트),
래리 = 옆 사무실 경쟁사(허니가 뚫은 벽 구멍으로 드나듦), 사르코 = 위층 투자자(천장 뚜껑으로 양복 팔 + 지팡이만).

이 파일 = 콜드오픈(c01~c02) + 타이틀 + 계약서(c03~c04) + 제럴드(c05~c07, iv19). 나머지는 ep6_part2.py (CUTS2).
소품·세트는 ep6_kit.py. 음성 없는 줄: speaker "card"(자막 카드, ep_post 가 화면 가운데 큰 카드로 얹음),
"gerald"(종이 글씨 — 장면 안 종이 클로즈업에 3D 글자), "……"(허니 61번) — lines.json 의 "dur" 가 화면 시간.
인터뷰 컷은 id 가 iv 로 시작한다 (ep_post 가 '● 인터뷰' 버그 + 비네트를 얹는다): 소파 정면 고정 미디엄, 카메라 응시.

무대 (세트 좌표, 관객석 = -Y):
  왼벽 x=-2.6 : 구멍1 y=-0.75 (허니 출근, 래리 출입) · 현관문 y=0.09~1.01 (멀쩡) · 구멍2 y=-1.95 (꿀 찾으러 돌진) → 벽 너머 = 래리 사무실
  앞무대      : 작은 소파 COUCH (인터뷰 자리)   뒷벽 가운데: 모니터 '증명사진 앱' + 경광등
  가운데      : 꿀단지 JAR, 제럴드 12대 DOCK (모니터 아래), 종이 산 MOUNT (소파 뒤 왼쪽)
"""
import math
import json
import os
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, hop, wobble
import honey_biped as HB
import ep6_kit as K6

R = math.radians
EP = 6
TITLE = "98%"
TITLE_KO = ""
LINES = "/home/user/dejalal/build/ep6/lines.json"
NEED_LARRY = True
BIPED = True
TITLE_AFTER = "c02"

# ================================================================ 대사 타이밍 (ep1 과 같은 방식)
CLIP_PAD = 0.07
_VD = {}
try:
    _META = {d["id"]: d for d in json.load(open(LINES))}
except Exception:
    _META = {}


def vdur(lid):
    """음성 길이(초). 음성 없는 줄은 lines.json 의 dur."""
    if lid not in _VD:
        p = f"/home/user/dejalal/build/ep{EP}/voice/{lid}.wav"
        try:
            import soundfile as sf
            i = sf.info(p)
            _VD[lid] = i.frames / i.samplerate
        except Exception:
            _VD[lid] = float(_META.get(lid, {}).get("dur", 1.2))
    return _VD[lid]


def L(n):
    return f"e6n{n:03d}"


class Beats:
    """컷 안 대사 타임라인. b.say(n, gap) (n = 줄 번호), b.s(n) / b.e(n) 시작·끝, b.lines / b.cues."""
    GAP = 0.14

    def __init__(self, t0=0.0):
        self.t = t0
        self.lines, self.cues, self.sfx, self.T = [], [], [], {}
        self._first = True

    def say(self, n, gap=None, at=None):
        lid = L(n)
        if at is not None:
            s = at
        elif self._first:
            s = self.t
        else:
            g = self.GAP if gap is None else gap
            if g > 0:
                g = max(0.03, g - CLIP_PAD)
            s = self.t + g
        self._first = False
        e = s + vdur(lid)
        self.lines.append((lid, round(s, 3)))
        self.T[n] = (s, e)
        self.t = e
        return s

    def wait(self, d):
        self.t += d
        return self.t

    def s(self, n):
        return self.T[n][0]

    def e(self, n):
        return self.T[n][1]

    def end(self, tail=0.3):
        return round(self.t + tail, 3)


# ================================================================ 자리
COUCH = K6.COUCH
COUCH_Z = K6.COUCH_Z
SEAT = (COUCH[0], COUCH[1] - 0.03)          # 인터뷰 자리 (소파 가운데)
JAR = (0.25, 0.5)
MOUNT = (-1.3, 0.3)                          # 종이 산 중심
DOCK = [(0.12 + 0.37 * (i % 4), 1.2 + 0.37 * (i // 4)) for i in range(12)]   # 제럴드 12대 대기 자리
GBOX = (1.0, 1.75)
H1 = (-1.8, -0.5)                            # 출근한 허니 자리 (구멍1 앞)
A1 = (-1.2, 0.35)                            # 콜드오픈 아델
HOLE1_Y = K6.HOLE1["y"]
HOLE2_Y = K6.HOLE2["y"]
WALL_X = K6.WALL_X
DOOR_PT = (-2.6, 0.55, 0.9)
BOARD_WALL = (-2.5, -0.06, 0.2)              # 벽에 기대 둔 돌 보드
IV_CAM = Cam((SEAT[0], SEAT[1] - 1.5, 0.95), (SEAT[0], SEAT[1], 0.5), 46)     # 인터뷰: 고정 미디엄 정면
IV_BG = (SEAT[0], 0.5)


# ================================================================ 공용 도구
def cams(t, table):
    c = table[0][1]
    for ts, cm in table:
        if t >= ts:
            c = cm
    return c


def push(c, k, dz=0.0):
    tg = (c.target[0], c.target[1], c.target[2] + dz)
    return Cam(vlerp(c.loc, tg, k), tg, c.lens, c.fstop, c.focus)


def shake(c, t, t0, amp=0.02, hz=17, decay=7):
    """쿵 — 카메라 흔들림."""
    if t < t0:
        return c
    s = amp * math.sin((t - t0) * 2 * math.pi * hz) * math.exp(-(t - t0) * decay)
    s2 = amp * 0.6 * math.cos((t - t0) * 2 * math.pi * hz * 0.83) * math.exp(-(t - t0) * decay)
    return Cam((c.loc[0] + s2, c.loc[1], c.loc[2] + s), (c.target[0] + s2, c.target[1], c.target[2] + s), c.lens, c.fstop, c.focus)


def drift(c, t, amp=0.012, seed=0.0):
    """핸드헬드 느낌의 아주 느린 떠다님 (고정 포즈가 멈춰 보이지 않게). 인터뷰 컷에는 쓰지 않는다."""
    dx = amp * math.sin(t * 0.9 + seed)
    dz = amp * 0.6 * math.sin(t * 1.3 + seed * 2.1)
    return Cam((c.loc[0] + dx, c.loc[1], c.loc[2] + dz), (c.target[0] + dx * 0.4, c.target[1], c.target[2] + dz * 0.3),
               c.lens, c.fstop, c.focus)


def cheat(p, q, k=0.85):
    """p 에 선 캐릭터가 q 를 보되 관객(-Y) 쪽으로 3/4 치팅한 방향."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy) or 1.0
    return face_dir(dx / n, dy / n - k)


def toward(p, q):
    return face_dir(q[0] - p[0], q[1] - p[1])


def beat(t, t0, t1, fade=0.15):
    return HB.env(t, t0, t1, fade=fade)


def V3(p):
    from mathutils import Vector
    return Vector(p)


def hand_pt(rig, side):
    return HB.world_matrix(getattr(rig, "hand_" + side)).translation.copy()


def head_pt(rig, dz=0.0):
    ob = rig.neck if getattr(rig, "kind", "") == "honey" else rig.head
    p = HB.world_matrix(ob).translation.copy()
    p.z += dz
    return p


def flip_pt(a, side):
    f = a.flip_r if side == "r" else a.flip_l
    return HB.world_matrix(f) @ V3((-0.015 if side == "r" else 0.015, 0.0, -0.13))


def reach_world(rig, side, p, amt=1.0, **kw):
    HB.reach(rig, side, tuple(HB._hips_local(rig, p)), amt=amt, **kw)


def in_hand(S, rig, side, ob, off=(0, 0, 0), rot=(0, 0, 0), scale=None):
    """소품을 허니 손 위치에 (월드 방향 그대로)."""
    p = hand_pt(rig, side)
    return S.show(ob, (p.x + off[0], p.y + off[1], p.z + off[2]), rot, scale=scale)


def alive(S, t, h=True, a=True, seed=0.0):
    """숨쉬기·미세 흔들림 (정지 화면 방지)."""
    if h:
        r = S.honey
        k = math.sin(t * 2.3 + seed)
        sx, sy, sz = r.hips.scale
        r.hips.scale = (sx * (1 + 0.012 * k), sy, sz * (1 + 0.014 * k))
        r.neck.rotation_euler.z += R(2.2) * math.sin(t * 0.9 + seed)
        r.neck.rotation_euler.x += R(1.2) * math.sin(t * 1.7 + seed)
    if a:
        r = S.adele
        r.head.rotation_euler.z += R(2.5) * math.sin(t * 1.1 + seed + 1)
        r.head.rotation_euler.y += R(1.5) * math.sin(t * 1.9 + seed)
        r._lift += 0.004 * math.sin(t * 2.6 + seed)


def larry_arms(S, side, arm=None, elbow=None, wrist=None):
    Lr = S.larry
    if arm is not None:
        getattr(Lr, f"arm_{side}").rotation_euler = tuple(R(v) for v in arm)
    if elbow is not None:
        getattr(Lr, f"elbow_{side}").rotation_euler = tuple(R(v) for v in elbow)
    if wrist is not None:
        getattr(Lr, f"wrist_{side}").rotation_euler = tuple(R(v) for v in wrist)


def larry_carry(S, amt=1.0):
    """두 팔로 한 아름 안은 자세."""
    larry_arms(S, "l", (lerp(48, 62, amt), lerp(0, -18, amt), 10), (lerp(-82, -58, amt), 0, 0))
    larry_arms(S, "r", (lerp(48, 62, amt), lerp(0, 18, amt), -10), (lerp(-82, -58, amt), 0, 0))


def larry_chest(S, dz=0.0):
    """래리 가슴 앞 월드 점 (안은 물건 자리)."""
    Lr = S.larry
    m = HB.world_matrix(Lr.root)
    return m @ V3((0.0, -0.13, 0.25 + dz))


# ---------------------------------------------------------------- 죽은 척 (뻣뻣하게 쓰러져 혀)
def fall_curve(t, t0, dur=0.22):
    """0(섬) → 1(누움): 가속해서 쿵, 한 번 튐."""
    if t < t0:
        return 0.0
    u = (t - t0) / dur
    if u < 1:
        return u * u
    dt = t - t0 - dur
    return 1.0 - 0.09 * abs(math.sin(dt * 13)) * math.exp(-dt * 8)


def honey_plank(S, pos, turn, fall, limbs_up=0.0, rock=0.0, t=0.0):
    """허니: 널빤지처럼 뒤로 쿵 (fall 0..1). limbs_up 1 = 네 발을 하늘로 뻗음. 반환: 가슴 위 월드 점."""
    h = S.honey
    a = R(90) * fall
    S.place(h, pos[0], pos[1], turn)
    h.root.rotation_euler = (-a, R(5) * rock, turn)
    h.root.location.z = 0.085 * math.sin(a)
    for s in ("l", "r"):
        HB.arm(h, s, fwd=4 + 86 * limbs_up, out=10, bend=6, amt=1.0)
        getattr(h, "leg_" + s).rotation_euler.x = -R(62) * limbs_up * fall
    m = HB.world_matrix(h.chest)
    return m.translation + (m.to_3x3() @ V3((0, -1, 0))).normalized() * 0.09


def honey_dead_face(S, t, t0, wink=None):
    """죽은 척 얼굴: 눈 감고(뻣뻣) 입 벌리고 혀 쏙. wink=(t_open, ) 이면 한쪽 눈만 뜬다."""
    h = S.honey
    k = lin(t, t0, t0 + 0.08)
    if k <= 0:
        return
    S.expr(h, {"shock": 0.5, "deadpan": 0.5})
    h._force_blink = 1.0
    S.talk_override(h, 0.42 * k)
    K6.tongue(S, "honey", h, back(lin(t, t0 + 0.1, t0 + 0.3)))


def adele_plank(S, pos, turn, fall):
    """아델: 통째로 뒤로 발라당 (발을 축으로)."""
    a = S.adele
    S.place(a, pos[0], pos[1], turn)
    a.root.rotation_euler = (-R(86) * fall, 0, turn)
    a.root.location.z = 0.075 * fall
    HB.adele_flip(a, "l", up=18, fwd=0, amt=fall)
    HB.adele_flip(a, "r", up=18, fwd=0, amt=fall)
    for i, ft in enumerate(a.feet):
        ft.rotation_euler.x += R(-35) * fall


def larry_plank(S, pos, turn, fall):
    """래리: 두 발로 선 채 뒤로 쿵."""
    Lr = S.larry
    HB.larry_upright(S, Lr, pos[0], pos[1], turn)
    Lr.root.rotation_euler = (-R(84) * fall, 0, turn)
    Lr.root.location.z = 0.05 * fall
    larry_arms(S, "l", (lerp(48, 100, fall), 0, 10), (lerp(-82, -20, fall), 0, 0))
    larry_arms(S, "r", (lerp(48, 100, fall), 0, -10), (lerp(-82, -20, fall), 0, 0))


# ---------------------------------------------------------------- 세트 상태 (컷마다 명시)
def office(S, t, hole1=True, rub1=99.0, hole2=False, rub2=None, rub2_side=-1, mon=0.0, flips=None, stamps=None,
           beacon=0.0, jar=(JAR, 1.0, 0.0), gbox=False, night=False, late=(), board=None, couch=True, lmon=None,
           lbeacon=0.0, receipt=True):
    """세트 기본 상태. hole1/hole2: 벽 구멍, rub*: 파편 시간(None=없음, 99=바닥에 흩어져 있음),
    mon: 모니터 앱 켜짐 0..1, flips/stamps: 얼굴 뒤집힘/도장, beacon: 경광등, jar=(자리, 꿀 높이, 국자) 또는 None,
    gbox: 제럴드 상자(아직 안 뜯음), board: 돌 보드 벽에 기댐(붙어 있는 돌 번호들)."""
    K = S.extra["k6"]
    S.SA.open_window(S.sd, 0.0)
    K6.hole(S, 1, hole1)
    K6.hole(S, 2, hole2)
    if hole1 and rub1 is not None:
        K6.bricks(S, 1, rub1, side=1, scale=0.62, late=late)
    if hole2 and rub2 is not None:
        K6.bricks(S, 2, rub2, side=rub2_side, scale=0.7)
    K6.monitor_state(K["mon"], mon, flips, stamps, t)
    K6.beacon_state(K["beacon"], beacon, t)
    lm = lmon or {}
    K6.monitor_state(K["lmon"], lm.get("on", 1.0), lm.get("flips"), lm.get("stamps"), t)
    K6.beacon_state(K["lbeacon"], lbeacon, t, power=0.6)
    if jar is not None:
        K6.jar(S, (jar[0][0], jar[0][1], 0.0), level=jar[1], ladle=jar[2], receipt=receipt)
    if gbox:
        S.show(K["gbox"], (GBOX[0], GBOX[1], 0.0), (0, 0, R(-8)))
    if board is not None:
        K6.board(S, BOARD_WALL, (R(72), 0, R(90)), stones=board)
    K6.vis(K["couch"], couch)
    fl = K["fill"]
    fl.data.energy = 60.0 if night else 260.0
    fl.data.color = (0.75, 0.82, 1.0) if night else (1.0, 0.96, 0.9)
    for lo in K["l_lights"]:
        lo.data.energy = {"k6_l_top": 70.0, "k6_l_front": 60.0, "k6_l_side": 15.0}[lo.name] * (0.6 if night else 1.0)
    honey_eyes(S, 0.0, 0.0)


def honey_eyes(S, dx=0.0, dz=0.0):
    """허니 눈동자 방향 (-1..1). 눈알(+눈꺼풀)을 살짝 돌린다 — 글 읽기용."""
    from mathutils import Quaternion
    h = S.honey
    home = S.extra["k6"].setdefault("eye_home", [c.rotation_quaternion.copy() for c in h.eye_ctls])
    for c, q0 in zip(h.eye_ctls, home):
        q = Quaternion((0, 0, 1), -R(16) * dx) @ Quaternion((1, 0, 0), R(12) * dz)
        c.rotation_quaternion = q @ q0


def dock(S, t, ids=range(12), look=None, skip=(), mouth=0.0, yaw=0.0):
    """제럴드들이 대기 자리에서 얌전히 (눈만 굴림)."""
    for i in ids:
        if i in skip:
            continue
        x, y = DOCK[i]
        lk = look if look is not None else (0.6 * math.sin(t * 1.3 + i * 1.7), 0.3 * math.sin(t * 0.8 + i))
        K6.gerald(S, i, x, y, yaw + R(5) * math.sin(t * 0.7 + i * 2.1), look=lk, mouth=mouth,
                  eye_wig=R(4) * math.sin(t * 3 + i))


def spit(S, t, i, src, dst, t0, n=1, every=0.22, dur=0.7, h=0.45, base=0, spread=0.12):
    """제럴드(자리 src=(x,y,yaw))가 t0 부터 종이 n 장을 dst 로 뱉음. 반환: t 까지 도착한 장수."""
    sp = K6.gerald_slot_pt(*src)
    done = 0
    for k in range(n):
        ts = t0 + k * every
        u = (t - ts) / dur
        if u >= 1:
            done += 1
            continue
        j = (math.sin(k * 12.9898 + i * 7.1) * 43758.5453) % 1.0
        d = (dst[0] + spread * (j - 0.5) * 2, dst[1] + spread * (((j * 7.3) % 1.0) - 0.5) * 2, dst[2])
        K6.arc_sheet(S, base + k, sp, d, u, h=h, seed=k + i * 3.1)
    return done


def spit_kick(t, t0, n=1, every=0.22):
    """종이를 뱉는 순간마다 몸이 움찔 (squash 값)."""
    s = 0.0
    for k in range(n):
        s = max(s, hop(t, t0 + k * every - 0.05, 0.16, 1.0))
    return s


def hold_stamp(S, h, side="r", kind="ok", up=0.0, tilt=0.0):
    """허니 손에 도장 (손잡이를 쥠, 고무면이 아래)."""
    p = hand_pt(h, side)
    return S.show(K6.stamp(S, kind), (p.x, p.y - 0.01, p.z - 0.125 + up), (tilt, 0, 0.3))


def setup(S):
    K6.build(S)


# ================================================================ c01 — 출근: 벽을 부수고 등장. 바로 옆에 멀쩡한 문
B01 = Beats(1.75)
B01.say(1)
B01.say(2, 0.42)
B01.say(3, 0.3)
C01_END = B01.end(0.85)
T01 = 0.8                                                   # 쾅
CAM01_A = Cam((-0.9, -2.2, 0.55), (-2.5, -0.5, 0.42), 28)   # 벽: 왼쪽에 구멍 자리, 오른쪽에 멀쩡한 문
CAM01_B = Cam((A1[0] + 0.3, A1[1] - 1.35, 0.5), (A1[0], A1[1], 0.36), 38)      # 아델 싱글
CAM01_C = Cam((-0.55, -0.8, 0.5), (-2.6, 0.02, 0.47), 28)   # 허니 + 뒤에 문


def c01_cam(S, t):
    s1, s2, s3 = B01.s(1), B01.s(2), B01.s(3)
    if t < s2 - 0.1:
        k = ease(lin(t, T01 + 0.25, s1 + 0.2))
        c = Cam(vlerp(CAM01_A.loc, (-1.0, -1.95, 0.52), k), vlerp(CAM01_A.target, (-2.3, -0.3, 0.4), k), 28)
        c = shake(c, t, T01 - 0.45, 0.004, 23, 0.0) if t < T01 else shake(c, t, T01, 0.03)
        return c
    if t < s3 - 0.12:
        return drift(push(CAM01_B, 0.12 * ease(lin(t, s2, s2 + 0.5))), t)
    return shake(drift(push(CAM01_C, 0.16 * ease(lin(t, s3 - 0.1, s3 + 0.8))), t), t, B01.e(3) + 0.42, 0.012)


def adele_board(S, a, amt=1.0):
    """돌 보드를 가슴에 끌어안음."""
    K6.board(S, (0, -0.17, 0.2), (R(60), 0, 0), parent=a.body, scale=0.62)
    HB.adele_flip(a, "l", up=30, fwd=62, amt=amt)
    HB.adele_flip(a, "r", up=30, fwd=62, amt=amt)


def c01_pose(S, t):
    smashed = t >= T01
    s1, s2, s3 = B01.s(1), B01.s(2), B01.s(3)
    e2, e3 = B01.e(2), B01.e(3)
    office(S, t, hole1=smashed, rub1=(t - T01) if smashed else None, gbox=True,
           late=(5, e3 + 0.12 - T01))
    h, a = S.honey, S.adele
    # ---- 허니: 벽을 뚫고 돌진 → 먼지 털고 → '출근.'
    if t > T01 - 0.12:
        HB.walk(S, h, (-3.25, -0.78), H1, T01 - 0.12, T01 + 0.5, t, rate=3.6, turn_to=face_dir(0.6, -1))
        HB.lean(h, 1 - ease(lin(t, T01 + 0.2, T01 + 0.62)), deg=48)
        h.neck.rotation_euler.z += R(20) * wobble(t, 5.5, 1.0, 4.5, T01 + 0.62)      # 머리 털기
        # 어깨 먼지 툭툭
        dust = beat(t, T01 + 0.7, s1 + 0.25, 0.12)
        HB.arm(h, "l", fwd=35, out=-25, bend=118 + 14 * math.sin(t * 22), amt=dust)
        if t < s2:
            HB.look_at(h, CAM01_A.loc, HB.env(t, s1 - 0.25, None, 0.15))
            HB.arm(h, "r", fwd=150, out=18, bend=20, amt=beat(t, s1 - 0.05, s1 + 0.55, 0.1))      # 한 손 번쩍 '출근.'
        else:
            HB.look_at(h, (A1[0], A1[1], 0.5), 0.9)
            HB.shrug(h, beat(t, s3 + 0.1, e3 + 0.2, 0.14))
            h.neck.rotation_euler.y += R(8) * beat(t, s3, e3, 0.2)
            # 늦게 떨어진 벽돌에 눈만 한번
            HB.look_at(h, (-2.4, -0.7, 0.2), beat(t, e3 + 0.5, e3 + 0.9, 0.1) * 0.6)
        S.expr(h, "deadpan")
    # ---- 아델: 돌 보드를 끌어안고 펄쩍 '꽈아아악! 문으로 와!'
    S.place(a, A1[0], A1[1], cheat(A1, H1, 0.9))
    adele_board(S, a)
    HB.look_at(a, (H1[0], H1[1], 0.45), HB.env(t, T01, None, 0.08))
    if t < T01:
        S.adele_face("happy", look=(0.2, -0.3))
        a.head.rotation_euler.x += R(10) + R(4) * math.sin(t * 5)     # 보드를 들여다보며 흐뭇
    else:
        jump = hop(t, T01 + 0.02, 0.3, 0.12) + hop(t, s2, 0.42, 0.2) + hop(t, s2 + 0.42, 0.22, 0.05)
        a.root.location.z += jump
        puff = back(lin(t, s2 - 0.05, s2 + 0.15)) * (1 - ease(lin(t, s2 + 0.55, s2 + 0.9)) * 0.8)
        mid = s2 + 0.58 * (e2 - s2)
        if t < mid:
            S.adele_face("scream" if t > s2 - 0.1 else "shock", body_w=1.0 + 0.18 * puff)
            a.head.rotation_euler.x += R(-22) * puff
            S.adele_body(roll=R(5) * math.sin(t * 40) * puff)
        else:
            S.adele_face("shout")
            # 문으로 와! — 한쪽 날개로 문을 가리킴 (보드는 한 날개로)
            HB.adele_pose_point(a, "r", DOOR_PT, beat(t, mid - 0.05, s3 + 0.3, 0.1), look=False)
            S.adele_body(tilt=R(8) * max(0.0, math.sin((t - mid) * 2 * math.pi * 3)) * beat(t, mid, e2, 0.05))
        if t > s3:
            S.adele_face({"shock": 0.6, "angry": 0.4}, look=h)
            a.head.rotation_euler.y += R(10) * beat(t, s3 + 0.3, None, 0.2)      # 갸웃
    alive(S, t)


# ================================================================ c02 — 사르코: 천장 뚜껑, 양복 팔 + 지팡이 쿵 → 허니 즉시 뻣뻣 → 습관
B02 = Beats(0.3)
B02.say(4)
T02_TH = 0.9                                 # 지팡이 쿵
T02_POKE = (2.05, 2.5)
T02_UP = (2.95, 3.4)
T02_SHUT = 3.62
T02_SIT = 3.72
B02.say(5, at=4.15)
C02_END = B02.end(0.55)
HT1 = (-1.45, -0.2)                          # 뚜껑 자리 (허니 옆 위)
CAM02_UP = Cam((-1.25, -1.9, 0.22), (-1.5, -0.3, 2.1), 22)
CAM02_F = Cam((-1.2, -1.8, 0.42), (-1.95, -0.5, 0.2), 30)
CAM02_H = Cam((-1.2, -1.55, 0.4), (-1.88, -0.5, 0.3), 40)
H2_TURN = face_dir(0.894, 0.447)               # 쓰러질 때 몸 방향 (옆모습 — 뒤(벽 쪽)로 쿵)


def c02_cam(S, t):
    if t < T02_TH - 0.04:
        return shake(CAM02_UP, t, 0.05, 0.004, 9, 2)
    if t < T02_UP[1] - 0.12:
        c = push(CAM02_F, 0.1 * ease(lin(t, T02_TH, T02_TH + 1.2)))
        for tp in (T02_TH,) + T02_POKE:
            c = shake(c, t, tp, 0.022 if tp == T02_TH else 0.006)
        return c
    if t < T02_SIT - 0.06:
        return shake(CAM02_UP, t, T02_SHUT, 0.012)
    return drift(push(CAM02_H, 0.12 * ease(lin(t, B02.s(5), B02.s(5) + 1.2))), t)


def c02_pose(S, t):
    office(S, t, gbox=True)
    h = S.honey
    drop = lin(t, 0.22, T02_TH) ** 1.3 if t < T02_UP[0] else 1 - ease(lin(t, *T02_UP))
    op = back(lin(t, 0.0, 0.3)) * (1 - ease(lin(t, T02_SHUT - 0.16, T02_SHUT)))
    # 찌르기: 지팡이 끝이 허니 배 쪽으로 쿡쿡
    lean = [0.0, 0.0]
    for tp in T02_POKE:
        k = math.sin(math.pi * lin(t, tp - 0.12, tp + 0.14))
        lean[0] += -R(5.5) * k
        lean[1] += R(5.5) * k
    lift = 0.0
    if T02_TH + 0.25 < t < T02_UP[0]:
        lift = 0.06 + 0.05 * sum(math.sin(math.pi * lin(t, tp - 0.25, tp - 0.02)) for tp in T02_POKE)
    K6.hatch(S, HT1[0], HT1[1], op, max(0.0, drop - lift), lean=tuple(lean), tag_sw=R(14) * wobble(t, 2.2, 1, 1.5, T02_TH))
    # ---- 허니
    fall = fall_curve(t, T02_TH + 0.04)
    if t < T02_SIT:
        turn = lerp(face_dir(0.6, -1), H2_TURN, ease(lin(t, T02_TH - 0.05, T02_TH + 0.06)))
        rock = sum(wobble(t, 8, 1.0, 9, tp) for tp in T02_POKE)
        honey_plank(S, H1, turn, fall, rock=rock)
        if t < T02_TH:
            HB.look_at(h, (HT1[0], HT1[1], 2.6), HB.env(t, 0.12, None, 0.12))        # 위를 봄
            S.expr(h, "deadpan")
        else:
            honey_dead_face(S, t, T02_TH + 0.04)
    else:
        # 뚜껑 닫히자마자 멀쩡히 일어나 앉음
        k = back(lin(t, T02_SIT, T02_SIT + 0.26))
        HB.sit_at(S, h, H1[0] - 0.1, H1[1] + 0.03, 0.0, cheat(H1, (-0.9, -1.4), 0.3), style="tuck", hop_h=0.0)
        h.root.rotation_euler.x = -R(90) * (1 - min(1.0, k))
        h.root.location.z = 0.085 * (1 - min(1.0, k))
        s5, e5 = B02.s(5), B02.e(5)
        K6.tongue(S, "honey", h, 1 - ease(lin(t, T02_SIT + 0.2, T02_SIT + 0.4)))
        HB.look_at(h, CAM02_H.loc, HB.env(t, T02_SIT + 0.3, None, 0.2))
        # 윗분 오면 이래 — 엄지(앞발)로 천장을 가리킴 / 습관이야 — 어깨 으쓱
        mid = s5 + 0.55 * (e5 - s5)
        HB.arm(h, "r", fwd=165, out=12, bend=25, amt=beat(t, s5, mid, 0.14))
        HB.shrug(h, beat(t, mid + 0.05, e5 + 0.3, 0.15))
        S.expr(h, "deadpan")
    alive(S, t, a=False)


# ================================================================ c03 — 계약서 제1조·제2조. 너구리 손이 돌을 슬쩍, 벽돌 하나 더
B03 = Beats(0.45)
B03.say(6)
B03.say(7, 0.3)
B03.say(8, 0.25)
B03.say(9, 0.25)
C03_END = B03.end(0.9)
A3 = (-1.15, -0.2)
H3 = (H1[0] - 0.1, H1[1] + 0.03)
CAM03_TWO = Cam((-1.0, -1.9, 0.52), (-1.62, -0.3, 0.32), 30)
CAM03_A = Cam((-0.55, -1.2, 0.5), (A3[0] - 0.08, A3[1], 0.4), 38)
CAM03_PAW = Cam((-2.02, -1.2, 0.36), (-2.5, -0.2, 0.2), 38)
CAM03_H = Cam((-0.95, -1.3, 0.4), (H3[0], H3[1], 0.3), 42)
T03_PAW = (B03.s(6) + 1.35, B03.s(6) + 2.55)           # 손이 나와 돌 하나 슬쩍
T03_BRICK = B03.e(9) + 0.3
STOLEN = 5                                               # 구멍 쪽 아랫줄 돌


def c03_cam(S, t):
    s6, s7, s8, s9 = (B03.s(n) for n in (6, 7, 8, 9))
    if t < s6 + 1.1:
        return drift(push(CAM03_A, 0.34 * (1 - ease(lin(t, s6 + 0.5, s6 + 1.0))), dz=-0.14), t)     # 계약서 글씨 크게 → 물러남
    if t < T03_PAW[1] + 0.1:
        return drift(CAM03_PAW, t, 0.006)
    if t < s8 - 0.1:
        return drift(push(CAM03_H, 0.12 * ease(lin(t, s7, s7 + 0.7))), t)
    if t < s9 - 0.1:
        return drift(CAM03_TWO, t)
    return shake(drift(push(CAM03_H, 0.1 * ease(lin(t, s9, s9 + 0.6))), t), t, T03_BRICK + 0.28, 0.012)


def adele_contract(S, a, t, up=1.0, face=(0.25, -1.0), c3=True, jab=0.0):
    """피자 상자 계약서를 두 날개로 들어 보임 (글씨가 face 방향=관객 쪽)."""
    m = HB.world_matrix(a.root)
    p = m @ V3((0.0, -0.2 - 0.05 * jab, 0.2 + 0.07 * up))
    K6.contract(S, tuple(p), (R(78), 0, face_dir(*face) + a.root.rotation_euler.z * 0.0), c3=c3)
    HB.adele_flip(a, "l", up=38, fwd=58 + 12 * up)
    HB.adele_flip(a, "r", up=38, fwd=58 + 12 * up)


def honey_floor_sit(S, h, pos=H3, turn=None):
    HB.sit_at(S, h, pos[0], pos[1], 0.0, cheat(pos, (-0.9, -1.4), 0.3) if turn is None else turn, style="tuck", hop_h=0.0)


def c03_pose(S, t):
    s6, s7, s8, s9 = (B03.s(n) for n in (6, 7, 8, 9))
    e6, e7, e8, e9 = (B03.e(n) for n in (6, 7, 8, 9))
    pw = lin(t, *T03_PAW)
    gone = pw > 0.62
    office(S, t, gbox=True, board=[i for i in range(10) if not (i == STOLEN and pw > 0.45)],
           late=(9, T03_BRICK))
    h, a = S.honey, S.adele
    K = S.extra["k6"]
    # ---- 너구리 손: 구멍에서 슬쩍 나와 더듬더듬 → 돌 하나 집어 쏙
    if 0 < pw < 1:
        slot = K["board_slots"][STOLEN]
        tgt = V3((BOARD_WALL[0] + 0.09, BOARD_WALL[1] - slot[0], BOARD_WALL[2] + slot[1] * 0.95 + 0.03))
        src = V3((WALL_X + 0.02, HOLE1_Y + 0.33, 0.16))
        if pw < 0.45:
            u = ease(pw / 0.45)
            p = src.lerp(tgt, u)
            p.z += 0.03 * math.sin(pw * 40) * (pw > 0.25)       # 더듬더듬
        else:
            u = ease((pw - 0.45) / 0.55)
            p = tgt.lerp(src + V3((-0.3, -0.1, 0)), u)
        K6.paw(S, tuple(p), yaw=R(62), grab=1.0 if pw > 0.42 else 0.2, pitch=R(-10))
        if 0.45 < pw:
            K6.stone(S, STOLEN, (p.x + 0.02, p.y + 0.03, p.z - 0.02), (R(70), 0, R(-90)))
    _ = gone
    # ---- 허니: 바닥에 책상다리, 팔짱. 상관없어.
    honey_floor_sit(S, h)
    HB.arms_crossed(h, 1.0)
    HB.look_at(h, (A3[0], A3[1], 0.5), 0.5 * beat(t, s6, s7 - 0.2, 0.3))
    HB.look_at(h, CAM03_H.loc, beat(t, s7 - 0.15, e7 + 0.2, 0.15) * 0.9)
    h.neck.rotation_euler.y += R(-7) * beat(t, s7, e7 + 0.3, 0.2)
    HB.look_at(h, (A3[0], A3[1], 0.5), 0.5 * beat(t, s8 - 0.1, s9 - 0.2, 0.25))
    HB.look_at(h, CAM03_H.loc, beat(t, s9 - 0.15, None, 0.15) * 0.9)
    HB.shrug(h, beat(t, s9 + 0.15, e9 + 0.1, 0.12) * 0.7)
    # 등 뒤에 벽돌 쿵 — 눈도 깜빡 안 함. 귀만 움찔
    S.expr(h, {"deadpan": 1.0})
    h.neck.rotation_euler.x += R(4) * wobble(t, 9, 1, 8, T03_BRICK + 0.3)
    # ---- 아델: 계약서! 제1조! 돌은 전부 내 아이디어!
    S.place(a, A3[0], A3[1], cheat(A3, H3, 1.0))
    up = back(lin(t, s6 - 0.2, s6 + 0.15))
    tap = max(0.0, math.sin((t - s6) * 2 * math.pi * 2.2)) * beat(t, s6 + 0.5, e6, 0.1)
    adele_contract(S, a, t, up=up, jab=tap)
    a.root.location.z += hop(t, s6 - 0.1, 0.3, 0.07) + hop(t, s8 - 0.08, 0.28, 0.08)
    if t < s7 - 0.1:
        S.adele_face({"smug": 0.6, "happy": 0.4}, look=(0.0, 0.1) if t < s6 + 1.0 else h)
        HB.adele_pose_point(a, "r", (BOARD_WALL[0], BOARD_WALL[1], 0.3), beat(t, s6 + 1.0, e6 + 0.2, 0.12), look=False)
        a.head.rotation_euler.x += R(-10) * beat(t, s6 + 1.2, e6, 0.15)      # 턱 치켜듦
    elif t < s8 - 0.1:
        S.adele_face("deadpan", look=h)
    elif t < s9:
        S.adele_face("angry", look=h)
        HB.adele_pose_point(a, "l", (WALL_X, HOLE1_Y, 0.5), beat(t, s8 + 0.45, e8 + 0.25, 0.1), look=False)
        S.adele_body(tilt=R(9) * max(0.0, math.sin((t - s8) * 2 * math.pi * 3.2)) * beat(t, s8, e8, 0.05))
    else:
        fl = HB.env(t, T03_BRICK + 0.28, None, 0.06)
        S.adele_face({"deadpan": 1 - fl, "shock": fl}, look=h if fl < 0.5 else (WALL_X, HOLE1_Y, 0.2))
        a.root.location.z += hop(t, T03_BRICK + 0.28, 0.25, 0.09)
        HB.look_at(a, (WALL_X, HOLE1_Y, 0.2), fl * 0.8)
    alive(S, t)


# ================================================================ c04 — 제3조: 꿀단지 'AI 밥' + 영수증. 상관있어. 계약서를 뜯어 먹음
B04 = Beats(0.5)
B04.say(10)
B04.wait(1.45)                                # 꿀단지 인서트: 라벨 → 영수증을 따라 바닥까지
B04.say(11, 0.3)
B04.wait(1.5)                                 # 제3조 덥석, 우물우물
B04.say(12, 0.05)
B04.say(13, 0.3)
C04_END = B04.end(0.75)
A4 = (JAR[0] - 0.52, JAR[1] - 0.12)
H4 = (JAR[0] + 0.01, JAR[1] + 0.17)          # 꿀단지 뒤에서 끌어안음
T04_BITE = B04.e(11) + 0.45
CAM04_TWO = Cam((JAR[0] - 0.3, -0.92, 0.55), (JAR[0] - 0.22, 0.45, 0.36), 32)
CAM04_H = Cam((JAR[0] - 0.22, -0.5, 0.62), (JAR[0] + 0.02, 0.62, 0.4), 42)
CAM04_A = Cam((JAR[0] - 0.35, -0.75, 0.5), (A4[0], A4[1], 0.4), 40)


def c04_cam(S, t):
    s10, s11, s12, s13 = (B04.s(n) for n in (10, 11, 12, 13))
    e10 = B04.e(10)
    if t < e10 - 0.05:
        return drift(CAM04_TWO, t)
    if t < s11 - 0.35:
        k = ease(lin(t, e10 + 0.15, s11 - 0.55))      # 라벨에서 영수증을 따라 아래로, 바닥 끝까지
        return Cam((JAR[0] + 0.06, lerp(-0.72, -0.95, k), lerp(0.42, 0.3, k)), (JAR[0] + 0.05, lerp(0.38, -0.05, k), lerp(0.2, 0.0, k)), 42)
    if t < T04_BITE - 0.3:
        return push(CAM04_H, 0.18 * ease(lin(t, s11 - 0.3, s11 + 0.5)))
    if t < s12 - 0.05:
        return drift(CAM04_TWO, t)
    if t < s13 - 0.1:
        return drift(push(CAM04_A, 0.1 * ease(lin(t, s12, s12 + 0.4))), t)
    return drift(push(CAM04_H, 0.1 * ease(lin(t, s13, s13 + 0.7))), t)


def honey_hug_jar(S, h, amt=1.0, lean=18.0):
    """꿀단지를 뒤에서 끌어안음 (두 팔로 감쌈, 볼을 뚜껑에)."""
    HB.lean(h, amt, deg=lean)
    HB.reach(h, "r", (0.1, -0.22, 0.09), pole=(1.0, 0.2, -0.4), amt=amt)
    HB.reach(h, "l", (-0.1, -0.22, 0.09), pole=(1.0, 0.2, -0.4), amt=amt)


def c04_pose(S, t):
    s10, s11, s12, s13 = (B04.s(n) for n in (10, 11, 12, 13))
    e10, e11, e12, e13 = (B04.e(n) for n in (10, 11, 12, 13))
    office(S, t, gbox=True, board=[i for i in range(10) if i != STOLEN])
    h, a = S.honey, S.adele
    K = S.extra["k6"]
    bitten = t >= T04_BITE
    # ---- 아델: 계약서를 들고 걸어 들어와 꿀단지를 가리킴
    HB.adele_walk(S, a, (A4[0] - 0.75, A4[1] - 0.2), A4, 0.0, 0.55, t, rate=3.4, turn_to=cheat(A4, H4, 0.75), flips=False)
    thrust = ease(lin(t, e11 + 0.1, T04_BITE - 0.05)) * (1 - ease(lin(t, T04_BITE + 0.15, T04_BITE + 0.5)))
    m = HB.world_matrix(a.root)
    cp = m @ V3((0.1 + 0.2 * thrust, -0.2 - 0.08 * thrust, 0.28 + 0.12 * thrust))
    cy = lerp(face_dir(0.2, -1), face_dir(0.75, -0.65), thrust)
    K6.contract(S, tuple(cp), (R(78), 0, cy), c3=not bitten)
    HB.adele_flip(a, "l", up=36, fwd=60)
    HB.adele_flip(a, "r", up=36 + 20 * thrust, fwd=60 + 20 * thrust)
    HB.adele_pose_point(a, "r", (JAR[0], JAR[1], 0.3), beat(t, s10 + 0.45, e10 + 0.3, 0.1), look=False)
    S.adele_body(tilt=R(8) * max(0.0, math.sin((t - s10) * 2 * math.pi * 3)) * beat(t, s10, e10, 0.05))
    if t < s11:
        S.adele_face("angry", look=(JAR[0], JAR[1], 0.3) if t > s10 + 0.4 else None)
    elif t < T04_BITE:
        S.adele_face({"angry": 0.6, "smug": 0.4}, look=h)
    elif t < s12 - 0.15:
        S.adele_face("shock", look=h, jaw=0.2)
        HB.look_at(a, tuple(cp), 0.5 * beat(t, T04_BITE + 0.3, s12 - 0.2, 0.15))       # 뜯긴 자리를 봄
    else:
        S.adele_face("scream" if t < e12 + 0.1 else {"shock": 0.5, "angry": 0.5}, look=h)
        a.root.location.z += hop(t, s12 - 0.05, 0.3, 0.1)
        HB.adele_pose_flail(a, t, beat(t, s12, e12 + 0.15, 0.08) * 0.6)
    # ---- 허니: (인서트 동안 들어와) 꿀단지를 끌어안음. 눈이 처음 커짐. 제3조를 덥석 물어 뜯어 먹음
    if t > e10 + 0.2:
        arrive = lin(t, e10 + 0.3, s11 - 0.5)
        HB.walk(S, h, (H4[0] + 0.9, H4[1] + 0.15), H4, e10 + 0.3, s11 - 0.5, t, rate=3.2, turn_to=face_dir(-0.12, -1))
        hug = ease(lin(t, s11 - 0.55, s11 - 0.3))
        lunge = math.sin(math.pi * lin(t, T04_BITE - 0.16, T04_BITE + 0.2))
        honey_hug_jar(S, h, hug, lean=18 + 16 * lunge)
        h.neck.rotation_euler.y += R(14) * hug * (1 - lunge)                             # 볼을 뚜껑에
        HB.look_at(h, CAM04_H.loc, beat(t, s11 - 0.1, e11 + 0.2, 0.12) * 0.7)
        HB.look_at(h, tuple(cp), beat(t, e11 + 0.15, T04_BITE + 0.1, 0.1))
        wide = HB.env(t, s11 - 0.32, None, 0.1) * (1 - ease(lin(t, T04_BITE + 0.5, T04_BITE + 0.9)))
        S.expr(h, {"wide": wide, "deadpan": 1 - wide})
        _ = arrive
        if bitten:
            ch = lin(t, T04_BITE, s13 + 0.2)
            chew = 0.12 + 0.3 * abs(math.sin((t - T04_BITE) * math.pi * 2.6))
            if t < s13 - 0.05 or t > e13:
                S.talk_override(h, chew if t < e13 + 0.4 else 0.0)
            sc = max(0.0, 1 - ch * 1.15)
            if sc > 0.02:       # 입에 문 제3조 띠가 우물우물 줄어든다
                S.show(K["contract"]["c3"], (0.0, -0.2, -0.02 - 0.02 * math.sin(t * 16)), (R(75), R(8) * math.sin(t * 14), 0),
                       parent=h.head, scale=(sc, 1, 1))
            HB.look_at(h, (A4[0], A4[1], 0.5), beat(t, s12, s13 - 0.1, 0.15) * 0.6)
            HB.look_at(h, CAM04_H.loc, beat(t, s13 + 0.25, None, 0.15) * 0.7)
        elif t > T04_BITE - 0.18:
            S.talk_override(h, 0.75 * lin(t, T04_BITE - 0.18, T04_BITE - 0.05))
    alive(S, t)


INBOX = (-0.65, -0.5, 0.02)                  # 종이가 떨어지는 곳 (소파 왼쪽 뒤)


# ================================================================ c05 — 제럴드 12대. 돌 하나 → 꿀 한 숟갈 → 종이, 모니터 띵, -₩30,000
B05 = Beats(0.55)
B05.say(14)
T05_TIP = B05.s(14) + 0.75                    # 상자를 엎음
B05.wait(0.8)
B05.say(15, 0.1)
T05_FEED = B05.e(15) + 0.3                    # 아델이 돌 하나를 먹임
T05_EAT = T05_FEED + 0.75                     # 제럴드 꿀꺽 → 꿀단지로
T05_LADLE = T05_EAT + 0.95                    # 국자 한 숟갈
T05_SPIT = T05_LADLE + 0.6                    # 종이 뱉음
T05_DING = T05_SPIT + 0.55                    # 모니터 띵
B05.say(16, at=T05_DING + 1.0)
C05_END = B05.end(0.7)
A5 = (1.15, 0.95)                            # 상자 옆
A5B = (JAR[0] - 0.62, JAR[1] - 0.45)         # 돌 먹이는 자리
G0_FEED = (JAR[0] + K6.LADLE_X, JAR[1] - 0.45, R(180))     # 제럴드 0: 꿀단지 앞에서 단지를 봄 (입이 +Y)
CAM05_W = Cam((0.25, -1.1, 0.95), (0.55, 1.0, 0.4), 26)
CAM05_H = Cam((JAR[0] - 0.25, -0.55, 0.62), (JAR[0] + 0.03, 0.65, 0.4), 42)
CAM05_G = Cam((JAR[0] - 0.75, -1.05, 0.6), (JAR[0] - 0.1, 0.22, 0.2), 34)
CAM05_M = Cam((0.0, -1.0, 0.5), (0.06, 2.4, 1.38), 30)
CAM05_HC = Cam((JAR[0] - 0.2, -0.42, 0.62), (JAR[0] + 0.03, 0.66, 0.44), 50)


def c05_cam(S, t):
    s15, s16 = B05.s(15), B05.s(16)
    if t < s15 - 0.12:
        return shake(drift(push(CAM05_W, 0.08 * ease(lin(t, T05_TIP, T05_TIP + 1.5))), t), t, T05_TIP + 0.32, 0.012)
    if t < T05_FEED - 0.1:
        return drift(push(CAM05_H, 0.08 * ease(lin(t, s15, s15 + 1.0))), t)
    if t < T05_DING - 0.2:
        return drift(push(CAM05_G, 0.1 * ease(lin(t, T05_EAT, T05_SPIT))), t)
    if t < s16 - 0.3:
        return push(CAM05_M, 0.35 * ease(lin(t, T05_DING - 0.2, T05_DING + 0.5)), dz=0.1)
    return push(CAM05_HC, 0.1 * ease(lin(t, s16, s16 + 0.8)))


def gerald_rollout(S, t, t0):
    """상자에서 12대가 줄줄이 굴러 나와 대기 자리로."""
    for i in range(12):
        ts = t0 + 0.2 + 0.085 * i
        u = lin(t, ts, ts + 0.75)
        if u <= 0:
            continue
        x, y = DOCK[i]
        e = ease(u)
        sx, sy = GBOX[0] - 0.1, GBOX[1] - 0.45
        px = lerp(sx, x, e) + 0.25 * math.sin(e * math.pi) * (1 if i % 2 else -1)
        py = lerp(sy, y, e) - 0.5 * math.sin(e * math.pi)
        yaw = (1 - e) * (5.0 + i) + R(5) * math.sin(t * 0.7 + i * 2.1)
        K6.gerald(S, i, px, py, yaw, z=0.1 * math.sin(math.pi * min(1, u * 3)) * (u < 0.34),
                  look=(math.sin(t * 5 + i), 0.4), eye_wig=R(8) * math.sin(t * 9 + i) * (1 - e))


def c05_pose(S, t):
    s14, s15, s16 = B05.s(14), B05.s(15), B05.s(16)
    e14, e15, e16 = B05.e(14), B05.e(15), B05.e(16)
    eaten = t >= T05_LADLE + 0.3
    lad = math.sin(math.pi * lin(t, T05_LADLE - 0.3, T05_LADLE + 0.55)) ** 0.6 if T05_LADLE - 0.3 < t < T05_LADLE + 0.55 else 0.0
    level = 1.0 - 0.1 * ease(lin(t, T05_LADLE, T05_LADLE + 0.4))
    office(S, t, mon=lin(t, T05_DING, T05_DING + 0.22), jar=(JAR, level, lad), board=None)
    h, a = S.honey, S.adele
    K = S.extra["k6"]
    # ---- 상자: 아델이 엎음 (앞으로 쿵)
    tip = ease(lin(t, T05_TIP, T05_TIP + 0.32)) ** 2
    S.show(K["gbox"], (GBOX[0], GBOX[1] - 0.28 * tip, 0.0 + 0.28 * tip), (R(-90) * tip, 0, R(-8)))
    # ---- 제럴드
    g0 = None
    if t < T05_FEED - 0.4:
        gerald_rollout(S, t, T05_TIP)
    else:
        dock(S, t, skip=(0,), look=(-0.7, 0.2) if t > T05_FEED else None)
        # 제럴드 0: 아델 앞으로 → 돌 꿀꺽 → 꿀단지로 → 한 숟갈 → 종이
        u1 = ease(lin(t, T05_FEED - 0.4, T05_FEED + 0.25))
        p_feed = (A5B[0] + 0.3, A5B[1] - 0.1)
        gx, gy = vlerp(DOCK[0], p_feed, u1)
        yaw = lerp(0.0, R(-110), u1)
        u2 = ease(lin(t, T05_EAT + 0.15, T05_LADLE - 0.25))
        gx, gy = vlerp((gx, gy), G0_FEED[:2], u2)
        yaw = lerp(yaw, G0_FEED[2], u2)
        mouth = max(beat(t, T05_FEED + 0.2, T05_EAT, 0.08), beat(t, T05_LADLE - 0.25, T05_LADLE + 0.28, 0.08))
        gulp = hop(t, T05_EAT, 0.25, 1.0) + hop(t, T05_LADLE + 0.3, 0.25, 1.0)
        K6.gerald(S, 0, gx, gy, yaw, mouth=mouth, squash=gulp * 0.8 + spit_kick(t, T05_SPIT),
                  look=(0.0, 0.8) if t < T05_SPIT else (0.5, 0.2), tilt=(R(-10) * hop(t, T05_SPIT - 0.05, 0.2, 1.0), 0))
        g0 = (gx, gy, yaw)
        if t >= T05_SPIT:
            n = spit(S, t, 0, g0, (INBOX[0], INBOX[1], 0.01), T05_SPIT, n=1, dur=0.75, h=0.5)
            if n:
                K6.sheet(S, 0, (INBOX[0], INBOX[1], 0.006), (0, 0, 0.5))
    # ---- 꿀 -₩30,000
    K6.pop_money(S, 0, (JAR[0] - 0.02, JAR[1] - 0.2, 0.5), lin(t, T05_LADLE + 0.25, T05_LADLE + 1.6), c05_cam(S, t).loc, 1.1)
    # ---- 아델
    if t < T05_FEED - 0.55:
        S.place(a, A5[0], A5[1], cheat(A5, (0.0, -1.0), 0.6))
        kick = math.sin(math.pi * lin(t, T05_TIP - 0.2, T05_TIP + 0.2))
        HB.adele_flip(a, "l", up=30 + 100 * beat(t, s14 + 0.1, T05_TIP - 0.15, 0.12), fwd=20)
        HB.adele_flip(a, "r", up=30 + 100 * beat(t, s14 + 0.1, T05_TIP - 0.15, 0.12) + 60 * kick, fwd=20 + 50 * kick)
        S.adele_body(tilt=R(16) * kick, roll=R(-8) * kick)
        a.root.location.z += hop(t, s14, 0.3, 0.08) + hop(t, e14 - 0.5, 0.3, 0.1)
        # 전부 제럴드! — 두 날개 활짝
        allg = beat(t, T05_TIP + 0.5, e14 + 0.5, 0.12)
        HB.adele_flip(a, "l", up=125, fwd=10, amt=allg)
        HB.adele_flip(a, "r", up=125, fwd=10, amt=allg)
        S.adele_face({"wide": 0.6, "happy": 0.4} if t < T05_TIP + 0.4 else {"happy": 0.7, "smug": 0.3})
    else:
        HB.adele_walk(S, a, A5, A5B, T05_FEED - 0.9, T05_FEED - 0.05, t, rate=3.6, turn_to=face_dir(0.9, -0.45), flips=False)
        # 돌 하나를 들어 제럴드 입에 톡
        fu = lin(t, T05_FEED, T05_FEED + 0.5)
        HB.adele_flip(a, "r", up=40 + 30 * math.sin(math.pi * fu), fwd=65)
        fp = flip_pt(a, "r")
        if fu < 0.55:
            K6.stone(S, 0, (fp.x, fp.y - 0.02, fp.z - 0.02), (0, 0, t))
        elif fu < 1 and g0 is not None:
            mp = K6.gerald_mouth_pt(*g0)
            u = (fu - 0.55) / 0.45
            K6.stone(S, 0, tuple(V3((fp.x, fp.y, fp.z)).lerp(V3(mp), u) + V3((0, 0, 0.06 * math.sin(math.pi * u)))), (u * 4, 0, t))
        S.adele_body(tilt=R(14) * math.sin(math.pi * fu))
        if t < T05_DING:
            S.adele_face({"happy": 0.6, "wide": 0.4}, look=(g0[0], g0[1], 0.1) if g0 else None)
        else:
            HB.look_at(a, K6.MON, 0.9)
            a.root.location.z += hop(t, T05_DING + 0.1, 0.3, 0.1)
            HB.adele_flip(a, "l", up=120, fwd=10, amt=beat(t, T05_DING + 0.1, None, 0.12))
            HB.adele_flip(a, "r", up=120, fwd=10, amt=beat(t, T05_DING + 0.1, None, 0.12))
            S.adele_face("happy", look=K6.MON)
    # ---- 허니: 꿀단지를 끌어안은 채. 이름 붙이지 마. 식구 돼. → 국자가 지나가자 눈이 따라감 → 카메라. 봐. 벌써 먹어.
    S.place(h, H4[0], H4[1], face_dir(-0.12, -1))
    honey_hug_jar(S, h, 1.0)
    h.neck.rotation_euler.y += R(12)
    if t < s15 - 0.2:
        HB.look_at(h, (0.5, 0.2, 0.1), 0.8 * HB.env(t, T05_TIP + 0.4, None, 0.2))       # 굴러 나오는 것들을 눈으로 좇음
        h.neck.rotation_euler.z += R(14) * math.sin((t - T05_TIP) * 3.5) * beat(t, T05_TIP + 0.5, s15 - 0.3, 0.2)
        S.expr(h, "deadpan")
    elif t < T05_FEED:
        HB.look_at(h, (A5[0], A5[1], 0.5), 0.8)
        S.expr(h, "deadpan")
    elif t < s16 - 0.35:
        tgt = (g0[0], g0[1], 0.1) if g0 else (0, 0, 0)
        HB.look_at(h, tgt, 0.9)
        w = HB.env(t, T05_LADLE - 0.2, None, 0.1)
        S.expr(h, {"wide": w * 0.8, "deadpan": 1 - w * 0.8})
        h.hips.location.z += 0.012 * hop(t, T05_LADLE + 0.3, 0.2, 1.0)
    else:
        HB.look_at(h, CAM05_HC.loc, HB.env(t, s16 - 0.35, None, 0.14))
        S.expr(h, "deadpan")
        h.neck.rotation_euler.y += R(-10) * beat(t, s16 + 0.5, None, 0.2)
    alive(S, t)


# ================================================================ c06 — 넌 쉬어! 보기만 해! 슥! (소파에 앉히고 도장을 쥐여 줌)
B06 = Beats(0.75)
B06.say(17)
C06_END = B06.end(0.9)
CAM06 = Cam((0.35, -2.6, 0.62), (SEAT[0], SEAT[1], 0.44), 34)
CAM06_H = Cam((SEAT[0] + 0.2, -2.5, 0.6), (SEAT[0], SEAT[1], 0.5), 44)
A6 = (COUCH[0] + 0.62, COUCH[1] - 0.25)


def c06_cam(S, t):
    e17 = B06.e(17)
    if t < e17 + 0.1:
        return drift(push(CAM06, 0.1 * ease(lin(t, 0.2, 1.4))), t)
    return push(CAM06_H, 0.1 * ease(lin(t, e17 + 0.1, e17 + 0.8)))


def paper_floor(S, n, base=30, seed=0.0, around=(-0.5, -0.5), r=0.35):
    """바닥에 흩어진 종이 n 장 (도착한 것들)."""
    for k in range(n):
        j = (math.sin((k + seed) * 12.9898) * 43758.5453) % 1.0
        j2 = (math.sin((k + seed) * 78.233) * 12345.678) % 1.0
        K6.sheet(S, base + k, (around[0] + r * (j - 0.5) * 2, around[1] + r * (j2 - 0.5) * 2, 0.006 + 0.002 * k), (0, 0, j * 6.28))


def honey_on_couch(S, h, amt=1.0, x=None, turn=0.0):
    HB.sit_at(S, h, SEAT[0] if x is None else x, SEAT[1], COUCH_Z, turn, amt=amt)


def c06_pose(S, t):
    s17, e17 = B06.s(17), B06.e(17)
    office(S, t, mon=1.0, jar=(JAR, 0.9, 0.0))
    h, a = S.honey, S.adele
    dock(S, t, skip=(0,))
    K6.gerald(S, 0, G0_FEED[0], G0_FEED[1], G0_FEED[2] + R(20) * math.sin(t * 1.1), look=(0.3, 0.5))
    K6.sheet(S, 0, (INBOX[0], INBOX[1], 0.006), (0, 0, 0.5))
    # ---- 허니: 아델에게 등 떠밀려 소파 앞으로 → 번쩍 들려 앉혀짐
    T_SIT = (s17 + 0.1, s17 + 0.5)
    if t < T_SIT[0]:
        HB.walk(S, h, (SEAT[0] + 0.85, SEAT[1] - 0.42), (SEAT[0], SEAT[1] - 0.3), 0.0, T_SIT[0], t, rate=3.4, turn_to=0.0)
        HB.lean(h, 1.0, deg=-10)                                           # 떠밀려서 뒤로 젖혀짐
        S.expr(h, "deadpan")
    else:
        u = lin(t, *T_SIT)
        HB.sit_at(S, h, SEAT[0], lerp(SEAT[1] - 0.3, SEAT[1], ease(u)), COUCH_Z, 0.0, amt=u)
        h.hips.scale = (1 + 0.08 * hop(t, T_SIT[1], 0.2, 1.0), 1, 1 - 0.1 * hop(t, T_SIT[1], 0.2, 1.0))    # 털썩
    # 도장을 쥐여 줌 (보기만 해! 에)
    T_GIVE = s17 + 0.62 * (e17 - s17) * 0.85
    got = t >= T_GIVE
    if got:
        HB.arm(h, "r", fwd=52, out=6, bend=58, amt=ease(lin(t, T_GIVE - 0.1, T_GIVE + 0.15)))
        hold_stamp(S, h, "r")
        # 도장을 내려다봄 → 아델 → 카메라
        HB.look_at(h, tuple(hand_pt(h, "r")), beat(t, T_GIVE + 0.1, e17 + 0.2, 0.15) * 0.8)
        HB.look_at(h, IV_CAM.loc, HB.env(t, e17 + 0.3, None, 0.15))
    S.expr(h, "deadpan")
    # ---- 아델
    HB.adele_walk(S, a, (SEAT[0] + 1.2, SEAT[1] - 0.3), A6, 0.0, s17 + 0.1, t, rate=3.8, turn_to=face_dir(-1, -0.45), flips=False)
    shove = beat(t, 0.1, T_SIT[0] + 0.1, 0.1)
    HB.adele_flip(a, "l", up=20, fwd=80, amt=shove)
    HB.adele_flip(a, "r", up=20, fwd=80, amt=shove)
    if not got:
        fp = flip_pt(a, "r")
        HB.adele_flip(a, "r", up=35, fwd=75, amt=beat(t, T_SIT[0] + 0.1, T_GIVE + 0.1, 0.1))
        if t > T_SIT[0] + 0.1:
            S.show(K6.stamp(S, "ok"), (fp.x, fp.y, fp.z - 0.1), (0, 0, 0.3))
    # 슥! — 날개로 가로로 쓱 긋는 손짓
    T_SWIPE = e17 - 0.42
    sw = lin(t, T_SWIPE, T_SWIPE + 0.3)
    if 0 < sw <= 1 or t > T_SWIPE:
        k = beat(t, T_SWIPE - 0.05, e17 + 0.5, 0.08)
        HB.adele_flip(a, "l", up=lerp(100, 40, ease(sw)), fwd=lerp(-20, 70, ease(sw)), amt=k)
    a.root.location.z += hop(t, s17, 0.25, 0.06) + hop(t, T_SWIPE, 0.25, 0.07)
    S.adele_face({"wide": 0.5, "happy": 0.5} if t < T_SWIPE else {"smug": 0.7, "happy": 0.3}, look=h)
    alive(S, t)


# ================================================================ c07 — 자막 카드(18): 카드 뒤로 제럴드들이 계속 종이를 뱉는다
B07 = Beats(0.25)
B07.say(18)
C07_END = B07.end(0.3)
CAM07 = Cam((-0.3, -3.3, 1.25), (0.0, 0.3, 0.55), 30)


def work_spit(S, t, t0=0.0, rate=1.0, ids=(1, 2, 3, 5, 6, 8, 9, 11), dst=INBOX, base=0, n_each=3, every=0.9, dur=0.8):
    """대기 자리의 제럴드들이 돌아가며 종이를 뱉어 dst 로. 반환: 도착 장수."""
    done = 0
    for j, i in enumerate(ids):
        x, y = DOCK[i]
        ts = t0 + (j * 0.37) % every
        done += spit(S, t, i, (x, y, 0.0), dst, ts, n=n_each, every=every / rate, dur=dur, h=0.75, base=base + j * n_each, spread=0.25)
    return done


def c07_pose(S, t):
    office(S, t, mon=1.0, jar=(JAR, 0.9 - 0.1 * ease(lin(t, 1.6, 2.0)), math.sin(math.pi * lin(t, 1.2, 2.1)) ** 0.6 if 1.2 < t < 2.1 else 0.0))
    h, a = S.honey, S.adele
    ids = (1, 2, 3, 5, 6, 8, 9, 11)
    for i in range(1, 12):
        x, y = DOCK[i]
        kick = 0.0
        if i in ids:
            j = ids.index(i)
            kick = spit_kick(t, (j * 0.37) % 0.9, 5, 0.9)
        K6.gerald(S, i, x, y, R(5) * math.sin(t * 0.7 + i * 2.1), squash=kick, mouth=0.3 * kick,
                  look=(0.6 * math.sin(t * 1.3 + i * 1.7), 0.2))
    K6.gerald(S, 0, G0_FEED[0], G0_FEED[1], G0_FEED[2], mouth=beat(t, 1.3, 2.1, 0.1), squash=hop(t, 2.0, 0.25, 0.8), look=(0, 0.8))
    K6.pop_money(S, 1, (JAR[0], JAR[1] - 0.2, 0.5), lin(t, 1.9, 3.2), CAM07.loc, 1.3)
    n = work_spit(S, t)
    paper_floor(S, min(n + 1, 18), 30, around=INBOX[:2], r=0.3)
    honey_on_couch(S, h)
    HB.arm(h, "r", fwd=52, out=6, bend=58)
    hold_stamp(S, h, "r")
    S.expr(h, "deadpan")
    h.neck.rotation_euler.z += R(25) * math.sin(t * 1.2)          # 날아오는 종이를 고개로 좇음
    S.place(a, -1.3, -0.2, face_dir(0.8, 0.5))
    HB.adele_pose_flail(a, t, 0.35)
    S.adele_face("happy")
    a.root.location.z += 0.03 * abs(math.sin(t * 5))
    alive(S, t)


def c07_cam(S, t):
    return push(CAM07, 0.06 * ease(lin(t, 0, C07_END)))


# ================================================================ iv19 — 인터뷰: 쉬라면서 도장은 왜 줘. (뒤에서 제럴드가 벌써 두 숟갈째)
B19 = Beats(0.55)
B19.say(19)
C19_END = B19.end(1.1)
G_IV = G0_FEED


def iv19_pose(S, t):
    s, e = B19.s(19), B19.e(19)
    T_L = e - 0.25
    lad = math.sin(math.pi * lin(t, T_L - 0.35, T_L + 0.6)) ** 0.6 if T_L - 0.35 < t < T_L + 0.6 else 0.0
    office(S, t, mon=1.0, jar=(JAR, 0.8 - 0.1 * ease(lin(t, T_L, T_L + 0.4)), lad))
    h = S.honey
    dock(S, t, skip=(0,))
    K6.gerald(S, 0, G_IV[0], G_IV[1], G_IV[2], mouth=beat(t, T_L - 0.3, T_L + 0.4, 0.08), squash=hop(t, T_L + 0.3, 0.25, 0.9),
              look=(0, 0.8), eye_wig=R(6) * math.sin(t * 8))
    K6.pop_money(S, 2, (JAR[0] + 0.1, JAR[1] - 0.2, 0.55), lin(t, T_L + 0.3, T_L + 1.5), IV_CAM.loc, 1.6)
    paper_floor(S, 6, 30, around=INBOX[:2], r=0.3)
    honey_on_couch(S, h)
    # 도장을 든 채 — 대사에 맞춰 도장을 들어 보임
    show = beat(t, s + 0.45, e + 0.25, 0.15)
    HB.arm(h, "r", fwd=52 + 28 * show, out=6 + 8 * show, bend=58 + 22 * show)
    hold_stamp(S, h, "r", tilt=R(12) * math.sin(t * 9) * show)
    HB.look_at(h, IV_CAM.loc, 1.0)
    h.neck.rotation_euler.y += R(7) * beat(t, s + 0.6, e + 0.4, 0.2)
    S.expr(h, "deadpan")
    alive(S, t, a=False)


CUTS = [
    Cut("c01", C01_END, c01_pose, c01_cam, lines=B01.lines,
        sfx=[(T01 - 0.45, "creak"), (T01, "bricks"), (T01, "thud"), (B01.s(2) - 0.05, "squawk"), (B01.e(3) + 0.42, "thud")],
        note="출근: 벽을 부수고 등장, 바로 옆에 멀쩡한 문"),
    Cut("c02", C02_END, c02_pose, c02_cam, lines=B02.lines,
        sfx=[(0.0, "creak"), (T02_TH, "thud"), (T02_TH + 0.3, "thud"), (T02_POKE[0], "peck"), (T02_POKE[1], "peck"),
             (T02_SHUT, "door_slam"), (T02_SIT + 0.25, "slurp", 0.4)],
        note="사르코: 천장 뚜껑·지팡이 쿵 → 허니 죽은 척 1 → 습관이야"),
    Cut("c03", C03_END, c03_pose, c03_cam, lines=B03.lines,
        sfx=[(T03_PAW[0] + 0.5, "sniff"), (T03_BRICK + 0.28, "thud")], note="계약서 제1조·제2조, 너구리 손, 벽돌 하나 더"),
    Cut("c04", C04_END, c04_pose, c04_cam, lines=B04.lines,
        sfx=[(T04_BITE, "rip", 0.4), (T04_BITE + 0.3, "chew", 1.2)], note="제3조: 꿀단지 AI 밥 + 영수증, 계약서를 뜯어 먹음"),
    Cut("c05", C05_END, c05_pose, c05_cam, lines=B05.lines,
        sfx=[(T05_TIP + 0.3, "box_thud"), (T05_TIP + 0.5, "pebble_clatter", 1.2), (T05_EAT, "gulp"), (T05_LADLE + 0.3, "slurp", 0.5),
             (T05_SPIT, "whoosh", 0.4), (T05_DING, "camera_beep"), (T05_LADLE + 0.3, "lock_click")],
        note="제럴드 12대: 돌 → 꿀 한 숟갈 → 종이, 모니터 띵, -₩30,000"),
    Cut("c06", C06_END, c06_pose, c06_cam, lines=B06.lines, sfx=[(B06.s(17) + 0.5, "thud")], note="넌 쉬어! 도장을 쥐여 줌"),
    Cut("c07", C07_END, c07_pose, c07_cam, lines=B07.lines,
        sfx=[(0.3, "whoosh", 0.4), (1.2, "whoosh", 0.4), (2.0, "slurp", 0.5), (2.1, "whoosh", 0.4), (3.0, "whoosh", 0.4)],
        note="자막 카드 18 (뒤에서 제럴드들이 종이를 뱉음)"),
    Cut("iv19", C19_END, iv19_pose, IV_CAM, lines=B19.lines, sfx=[(B19.e(19) + 0.05, "slurp", 0.5)],
        note="인터뷰(허니): 쉬라면서 도장은 왜 줘"),
]

try:
    from ep6_part2 import CUTS2
    CUTS += CUTS2
except ImportError as _e:      # 2부 작성 전 단독 테스트용
    print("ep6_part2 not loaded:", _e)
