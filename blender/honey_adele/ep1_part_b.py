"""1화 파트 B — 컷 13~19 (대본 컷 리스트 12~18행). 두발 시트콤 연출판.

c13a  아델이 조리대 위에서 꿀단지를 높은 선반에 휙 올림 "닿아 봐라, 다리 짧은 놈!"
c13b  허니가 아델 조약돌로 계단을 쌓으며 올라감 "그거 내 돌이야!!" / "계단이야."
c14   아델이 맨 아래 돌을 홱 → 젠가처럼 와르르 → 틸트 업: 허니가 발톱 하나로 매달려 꿀 퍼먹음
c15   고무뱀 감은 꿀단지 "뱀이다! 무섭지?!" → 허니가 뱀 머리 물어뜯고 널빤지처럼 뒤로 쿵
c16   아델 허둥지둥 가슴 위로 "첫날부터 죽지 마!" / "펭귄은 혼자 못 잔단 말이야!" → 조약돌 묵념 → 드르렁
c17   허니 눈 번쩍 "잤어." / "고무뱀이잖아!" / "습관이야." → 돌 홱 회수 "돌 취소."
c18   안락의자 둥지에 꿀단지 파묻기 "돌 속에 숨기면 아무도 못 찾지." 뒤에서 래리 손이 돌·단지를 쓸어 감
c19   "꿀 어디 갔어?" / "내 돌 절반은 어디 갔어?!" / 노려봄 / "너 먹었지!" / "돌은 안 먹어. ……아직."

이 모듈에서 만든 추가 소품(허니 앞발 팔, 조약돌 계단)은 S._props 에 등록해 매 프레임 엔진이 무대 밖으로 치운다.
"""
import math
import random

from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, waddle, trot, hop, wobble
from ep1_cuts import base, cheat_face, idle, beat, chew, reach_world, two_cam, single
import honey_biped as HB

R = math.radians

# ---------------------------------------------------------------- 세트 치수 (set_apartment.py 에서 읽은 값)
COUNTER_Z = 0.94          # 주방 상판 윗면 (x 2.0~2.6, y -0.42~0.95)
COUNTER_X = 2.0           # 하부장 앞면
SHELF_X = 2.30            # 높은 선반 앞 모서리
SHELF_Z = 1.9375          # 선반 윗면
JAR_SHELF = (2.345, 0.22, SHELF_Z)
ADELE_COUNTER = (2.09, -0.09)

# 조약돌 계단: 조리대 앞 바닥, x 방향으로 올라가는 기둥 13개 (옆에서 보면 계단)
ST_N, ST_X0, ST_DX, ST_RISE, ST_Y = 13, 1.0, 0.08, 0.1, 0.30
PILE = (1.08, 0.82)

# 고무뱀/기절 장면 (거실 가운데 바닥)
JAR_SNAKE = (1.05, 0.55)
HD = (0.95, -0.3)            # 허니가 단지를 보는 방향 (카메라 오른쪽 앞)
_hl = math.hypot(*HD)
HD = (HD[0] / _hl, HD[1] / _hl)
HONEY_SNAKE = (JAR_SNAKE[0] - HD[0] * 0.66, JAR_SNAKE[1] - HD[1] * 0.66)
H_TURN = face_dir(*HD)

# 안락의자 둥지
NEST = (2.02, 1.735, 0.485)
JAR_NEST = (1.95, 1.79)
ADELE_CHAIR = (1.40, 1.18)
A18_NEST = (JAR_NEST[0] - 0.19, JAR_NEST[1] - 0.06)   # 아델이 둥지 위에 서는 자리 (단지 왼쪽)          # 의자 왼쪽 앞: 둥지·래리 손이 아델 뒤로 보이게
CAM_CHAIR = Cam((1.1, 0.2, 0.78), (1.85, 1.85, 0.55), 22)   # 창문+안락의자. 주의: x>1.95,y<0.95 는 주방 하부장 → 카메라·시야 금지
ARMCHAIR_TURN = R(-28)


# ================================================================ 공통 도구
def _V(p):
    from mathutils import Vector
    return Vector(p)


def _hpts(S):
    """허니 몸·머리 메시 샘플 점 (root 로컬, 휴식 자세). 바닥 접지 계산용."""
    if "b_hpts" in S.extra:
        return S.extra["b_hpts"]
    h = S.honey
    S.bpy.context.view_layer.update()
    off = _V(S.OFF)
    rinv = h.root.matrix_world.inverted()
    pts = []
    for ob in (h.body, h.head):
        vs = ob.data.vertices
        step = max(1, len(vs) // 220)
        mw = ob.matrix_world
        pts += [rinv @ (mw @ vs[i].co) for i in range(0, len(vs), step)]
    _ = off
    S.extra["b_hpts_clamp"] = [p for p in pts if p.y < 0.28]
    belly = [p for p in pts if abs(p.x) < 0.05 and -0.35 < p.y < 0.1]
    S.extra["b_belly_z"] = min(p.z for p in belly) if belly else 0.05
    S.extra["b_back_z"] = max(p.z for p in belly) if belly else 0.3
    S.extra["b_hpts"] = pts
    return pts


def hput(S, pos, turn=0.0, pitch=0.0, roll=0.0, pivot=(0, 0.2, 0), floor=0.0):
    """허니를 pivot(로컬 점, 기본=뒷발) 이 pos 에 오도록 세운다. pitch<0 = 머리 들기.
    floor 가 주어지면 몸이 그 높이 아래로 꺼지지 않게 들어 올린다."""
    from mathutils import Euler
    h = S.honey
    pts = _hpts(S)
    M = Euler((pitch, roll, turn), "XYZ").to_matrix()
    root = _V(pos) - M @ _V(pivot)
    if floor is not None:
        mz = min((M @ p).z for p in S.extra["b_hpts_clamp"]) + root.z
        if mz < floor:
            root.z += floor - mz
    S.place(h, root.x, root.y, turn, root.z)
    h.root.rotation_euler = (pitch, roll, turn)
    S.extra["b_hM"] = (root.copy(), M)
    return root, M


def hw(S, p):
    """허니 root 로컬 점 → 월드 (마지막 hput 기준)."""
    root, M = S.extra["b_hM"]
    return root + M @ _V(p)


def _rest(S, rig, t, amp=1.0):
    """숨쉬기(정지 컷에서도 살아있게)."""
    if rig is S.adele:
        a = S.adele
        a.head.rotation_euler.x += R(1.5) * amp * math.sin(t * 2.1)
    else:
        rig.hips.scale = (1 + 0.012 * amp * math.sin(t * 2.4), 1, 1 + 0.018 * amp * math.sin(t * 2.4))


# ---------------------------------------------------------------- 허니 앞발(팔) 소품: 매달리기·꿀 퍼먹기용
def _honey_arms(S):
    if "b_arms" in S.extra:
        return S.extra["b_arms"]
    import bmesh
    bpy, A = S.bpy, S.A
    skin = bpy.data.materials.get("badger_skin")
    clawm = bpy.data.materials.get("claw")
    out = []
    for k in ("a", "b"):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.034, radius2=0.026, depth=1.0)
        bmesh.ops.translate(bm, vec=(0, 0, 0.5), verts=bm.verts)
        me = bpy.data.meshes.new(f"b_harm_{k}")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        arm = A.link(bpy.data.objects.new(f"b_harm_{k}", me))
        arm.data.materials.append(skin)
        arm.rotation_mode = "QUATERNION"
        paw = A.sphere(f"b_hpaw_{k}", 0.03, skin, (0, 0, 0), None, scale=(1.0, 0.72, 1.0))
        paw.rotation_mode = "QUATERNION"
        holder = A.link(bpy.data.objects.new(f"b_hpaw_root_{k}", None))
        holder.rotation_mode = "QUATERNION"
        paw.parent = holder
        for i in range(4):
            A.claw_mesh("b_hclaw", 0.05 - 0.006 * abs(i - 1.5), 0.0062, clawm, holder,
                        ((i - 1.5) * 0.0125, -0.006, 0.016), rot=(R(-90), 0, 0), a0=5, a1=80)
        S._props[f"b_harm_{k}"] = arm
        S._props[f"b_hpaw_{k}"] = holder
        out.append((arm, holder))
    S.extra["b_arms"] = out
    return out


def _basis(d, ref):
    from mathutils import Matrix
    z = d.normalized()
    y = (ref - z * ref.dot(z))
    if y.length < 1e-5:
        y = _V((0, 1, 0)) - z * z.y
    y.normalize()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_quaternion()


def honey_arm(S, which, p0, p1, palm=(0, 0, -1)):
    """허니 팔 소품: 어깨 p0 → 앞발 p1 (월드). palm = 발톱이 휘는 쪽."""
    arm, paw = _honey_arms(S)[which]
    p0, p1 = _V(p0), _V(p1)
    d = p1 - p0
    q = _basis(d, -_V(palm))
    arm.location = p0
    arm.rotation_quaternion = q
    arm.scale = (1, 1, max(0.02, d.length))
    paw.location = p1
    paw.rotation_quaternion = q


# ---------------------------------------------------------------- 조약돌 계단
def _stair(S):
    if "b_stair" in S.extra:
        return S.extra["b_stair"]
    rng = random.Random(7)
    root = S.P._root("b_stair_root", (0, 0, 0))
    S._props["b_stair_root"] = root
    items = []
    for i in range(ST_N):
        x = ST_X0 + ST_DX * i
        H = ST_RISE * (i + 1)
        for j, yy in enumerate((ST_Y - 0.036, ST_Y + 0.036)):
            z, lev = 0.0, 0
            col = []
            while z < H - 0.012:
                size = rng.uniform(0.062, 0.078)
                ob = S.P.pebble(seed=9000 + len(items), size=size, parent=root, flat=rng.uniform(0.46, 0.56), detail=2,
                                name="b_stp")
                loc = (x + rng.uniform(-0.004, 0.004), yy + rng.uniform(-0.004, 0.004), z + ob["bottom"])
                rot = (rng.uniform(-0.07, 0.07), rng.uniform(-0.07, 0.07), rng.uniform(0, 6.28))
                it = dict(ob=ob, p=loc, r=rot, i=i, j=j, lev=lev, k=len(items), b=ob["bottom"],
                          rnd=[rng.random() for _ in range(8)])
                items.append(it)
                col.append(it)
                z += 2 * ob["half_h"] * 0.92
                lev += 1
    # 쌓는 순서: 기둥 순서대로, 아래부터 (두 줄 번갈아)
    order = sorted(items, key=lambda it: (it["i"], it["lev"], it["j"]))
    for n, it in enumerate(order):
        it["order"] = n
    S.extra["b_stair"] = items
    S.extra["b_stair_n"] = len(items)
    return items


def stair_top(i):
    return ST_RISE * (min(max(i, 0), ST_N - 1) + 1)


def stair(S, built=None, t_col=None, pulled=None, pulled_loc=None):
    """built: 쌓인 개수(float, None=전부). t_col: 붕괴 시작 후 시간(초). pulled: 뽑힌 돌 k."""
    items = _stair(S)
    root = S.extra and S._props["b_stair_root"]
    S.show(root, (0, 0, 0), (0, 0, 0))
    nb = S.extra["b_stair_n"] if built is None else built
    for it in items:
        ob = it["ob"]
        n = it["order"]
        if n >= nb:
            ob.location = (0, 0, -30)
            continue
        x, y, z = it["p"]
        rx, ry, rz = it["r"]
        # 막 놓인 돌: 위에서 톡 떨어지며 자리잡기
        if built is not None and n > nb - 3:
            f = (nb - n) / 3.0
            z += 0.05 * (1 - back(f, 3.0))
        if it["k"] == pulled and pulled_loc is not None:
            ob.location = pulled_loc[0]
            ob.rotation_euler = pulled_loc[1]
            continue
        if t_col is not None:
            r = it["rnd"]
            d = 0.07 * it["i"] + 0.05 * r[0] + (0.0 if it["lev"] > 0 else 0.02)
            tau = t_col - d
            if tau > 0:
                hgt = it["p"][2]
                vx = (-0.15 - 0.75 * r[1]) * (0.35 + hgt)
                vy = (-0.65 + 1.0 * r[2]) * (0.25 + 0.5 * hgt)
                vz = 0.25 * r[3]
                zr = it["b"] + 0.04 * r[4] * r[4]
                # 바닥 닿는 시각
                a, b_, c = -4.9, vz, hgt - zr
                ti = (-b_ - math.sqrt(b_ * b_ - 4 * a * c)) / (2 * a) if c > 0 else 0.0
                if tau < ti:
                    sx, sy = vx * tau, vy * tau
                    z = hgt + vz * tau - 4.9 * tau * tau
                    spin = tau
                else:
                    k = 6.0
                    dt = tau - ti
                    sl = (1 - math.exp(-k * dt)) / k
                    sx, sy = vx * (ti + sl), vy * (ti + sl)
                    imp = abs(vz - 9.8 * ti)
                    z = zr + (0.03 * imp * math.sin(math.pi * dt / 0.18) if dt < 0.18 else 0.0)
                    spin = ti + sl
                x = it["p"][0] + sx
                y = it["p"][1] + sy
                if x > 1.965:
                    x = 1.965 - (x - 1.965)
                rx += spin * (6 * r[5] - 3)
                ry += spin * (6 * r[6] - 3)
                rz += spin * (4 * r[7] - 2)
        ob.location = (x, y, z)
        ob.rotation_euler = (rx, ry, rz)
    return items


def stair_count(S):
    _stair(S)
    return S.extra["b_stair_n"]


def honey_climb(S, s, t, carry=True, head_look=None):
    """계단 위 허니. s = 뒷발이 있는 기둥 위치(연속, 음수면 바닥). 앞발은 s+3.4."""
    sh, sf = s, s + 3.4

    def surf(q):
        return ST_RISE * max(0.0, min(q + 1.0, ST_N)) if q > -1.0 else 0.0
    zh, zf = surf(sh), surf(sf)
    xh = ST_X0 + ST_DX * sh
    run = (sf - sh) * ST_DX
    pitch = -math.atan2(zf - zh, max(0.2, math.hypot(run, 0.0) + 0.05)) if zf > zh else 0.0
    pitch = max(pitch, R(-58))
    hput(S, (xh, ST_Y, zh + 0.005), R(90), pitch, 0.0, pivot=(0, 0.2, 0), floor=None)
    h = S.honey
    # 목: 계단 경사만큼 머리를 수평으로 되돌려 앞을 봄
    h.neck.rotation_euler = (-pitch * 0.55, 0, 0)
    if carry:
        pb = S.prop("pebble", key="b_mouthpeb", seed=4321, size=0.045)
        S.show(pb, (0, -0.175, -0.022), (0.2, 0.3, 0.4), parent=h.head)
    return pitch


# ---------------------------------------------------------------- 아델 들고 있기
def adele_beak_hold(S, ob, off=(0, -0.13, -0.02), rot=(0, 0, 0)):
    S.show(ob, off, rot, parent=S.adele.head)


def adele_flips(a, l, r, fwd_l=0.0, fwd_r=0.0):
    """flip 각도(도): +면 바깥으로 들어 올림."""
    a.flip_l.rotation_euler = (R(fwd_l), R(l), 0)
    a.flip_r.rotation_euler = (R(fwd_r), R(r), 0)




def snake_jar(S, bite_to_honey=False):
    jar = S.prop("honey_jar", key="b_jar", fill=0.8)
    S.show(jar, (JAR_SNAKE[0], JAR_SNAKE[1], 0), (0, 0, R(-30)))
    sn = S.prop("rubber_snake", key="b_snake", mode="wrap")
    S.show(sn, (JAR_SNAKE[0], JAR_SNAKE[1], 0), (0, 0, R(-30)))
    if "b_snake_home" not in S.extra:
        head = S.P.part(sn, "head")
        S.extra["b_snake_head"] = head
        S.extra["b_snake_home"] = (head.location.copy(), head.rotation_quaternion.copy())
    head = S.extra["b_snake_head"]
    loc, q = S.extra["b_snake_home"]
    if head.parent is not sn:
        head.parent = sn
        head.matrix_parent_inverse.identity()
    head.location, head.rotation_quaternion = loc.copy(), q.copy()
    head.scale = (1, 1, 1)
    return jar, sn, head




# ================================================================ 두발 연출 도구
def honey_on_stair(S, h, x, t, walking=False, ph=0.0, turn=None):
    """조약돌 계단 위(또는 바닥)의 두발 허니: x 위치의 계단 높이에 선다."""
    i = int(round((x - ST_X0) / ST_DX))
    z = stair_top(i) if (ST_X0 - ST_DX * 0.5) <= x else 0.0
    if x > ST_X0 + ST_DX * (ST_N - 0.5):
        z = stair_top(ST_N - 1)
    S.place(h, x, ST_Y, face_dir(1.0, -0.35) if turn is None else turn, z)
    if walking:
        HB.step_cycle(h, ph, stride=20, swing=18)
        h.root.location.z += 0.012 * abs(math.sin(ph))
    return z


H15 = (0.66, 0.4)                               # 고무뱀 장면 허니 자리 (단지 왼쪽 앞)
H15_TURN = face_dir(1.0, -0.25)
JAR15 = (JAR_SNAKE[0] - 0.05, JAR_SNAKE[1] - 0.02)


def honey_plank(S, t, fall, breathe=0.0, snore=0.0):
    """뻣뻣하게 뒤로 쿵: fall 0(섬)..1(누움). 발이 축. 반환: 가슴 윗면 월드 점."""
    h = S.honey
    a = R(90) * fall
    S.place(h, H15[0], H15[1], H15_TURN)
    h.root.rotation_euler = (-a, 0, H15_TURN)
    h.root.location.z = 0.085 * math.sin(a)
    for s in ("l", "r"):
        HB.arm(h, s, fwd=4, out=10, bend=6, amt=1.0)
    h.hips.scale = (1 + 0.02 * breathe + 0.05 * snore, 1, 1 + 0.03 * breathe + 0.08 * snore)
    S.bpy.context.view_layer.update()
    c = h.chest.matrix_world.translation.copy()
    up = h.chest.matrix_world.to_3x3() @ _V((0, -1, 0))
    return c + up.normalized() * (0.09 + 0.012 * snore)


# ================================================================ c13a — 선반 위로 꿀단지
CAM_STAIR = Cam((0.55, -1.25, 1.0), (1.85, 0.2, 1.05), 22)
CAM_STAIR_B = Cam((0.6, -1.6, 0.85), (1.3, 0.35, 0.8), 24)
H13 = (1.42, 0.05)


def c13a_pose(S, t):
    base(S)
    a, h = S.adele, S.honey
    jar = S.prop("honey_jar", key="b_jar", fill=0.8)
    # 아델: 조리대 위. 단지를 부리로 물고 (0~1.0) → 고개 휙! 위로 던짐(1.08) → 선반 착지(1.62) → 몸 숙여 삿대질
    S.place(a, ADELE_COUNTER[0], ADELE_COUNTER[1], face_dir(-1.0, -0.55), COUNTER_Z)
    wind = ease(lin(t, 0.6, 1.0)) * (1 - ease(lin(t, 1.0, 1.15)))
    fling = ease(lin(t, 1.0, 1.15)) * (1 - ease(lin(t, 1.5, 1.9)))
    S.adele_body(tilt=R(20) * wind - R(22) * fling)
    a.head.rotation_euler.x += R(25) * wind - R(50) * fling
    HB.adele_flip(a, "l", up=50 * fling, fwd=-30 * fling)
    HB.adele_flip(a, "r", up=50 * fling, fwd=-30 * fling)
    if t < 1.1:
        adele_beak_hold(S, jar, (0, -0.1, -0.075), (R(-10), 0, 0))
    else:
        S.bpy.context.view_layer.update()
        p0 = _V((ADELE_COUNTER[0] - 0.05, ADELE_COUNTER[1] - 0.08, COUNTER_Z + 0.5))
        u = lin(t, 1.1, 1.62)
        p = p0.lerp(_V(JAR_SHELF), u)
        p.z += 0.5 * 4 * u * (1 - u)
        S.show(jar, tuple(p), (R(-360) * (1 - ease(u)), 0, R(20)))
    # 닿아 봐라, 다리 짧은 놈! (2.15~4.1): 허리 숙여 허니에게 날개 삿대질 → 양 날개 허리
    hh = (H13[0], H13[1], 0.55)
    taunt = beat(t, 2.1, 3.4)
    S.adele_body(tilt=R(18) * taunt)
    HB.adele_pose_point(a, "r", hh, taunt)
    HB.adele_pose_hands_on_hips(a, HB.env(t, 3.4, None, fade=0.3))
    if t > 1.7:
        HB.look_at(a, hh, 1.0 - 0.3 * HB.env(t, 3.6, None))
    else:
        HB.look_at(a, (JAR_SHELF[0], JAR_SHELF[1], JAR_SHELF[2]), ease(lin(t, 1.2, 1.5)))
    S.expr(a, {"smug": 1.0} if t > 1.7 else {"angry": 0.6, "smug": 0.4})
    # 허니: 바닥에서 올려다봄 (단지 궤적을 고개로 따라감) → 팔짱 → 카메라
    S.place(h, H13[0], H13[1], cheat_face(H13, (2.1, 0.1), 0.6))
    if t < 1.75:
        S.bpy.context.view_layer.update()
        jp = jar.matrix_world.translation
        HB.look_at(h, (jp.x, jp.y, jp.z), 1.0, up=True)
    else:
        HB.look_at(h, (ADELE_COUNTER[0], ADELE_COUNTER[1], COUNTER_Z + 0.45), 1.0)
    HB.hands_on_hips(h, HB.env(t, 0.3, 2.3))
    HB.arms_crossed(h, HB.env(t, 2.4, None, fade=0.3))
    HB.look_at(h, CAM_STAIR.loc, HB.env(t, 3.9, None, fade=0.15))
    S.expr(h, "deadpan")


# ================================================================ c13b — 조약돌 계단
def c13b_pose(S, t):
    base(S)
    a, h = S.adele, S.honey
    n = stair_count(S)
    built = n * ease(lin(t, 0.4, 3.5))
    stair(S, built=built)
    jar = S.prop("honey_jar", key="b_jar", fill=0.8)
    S.show(jar, JAR_SHELF, (0, 0, R(20)))
    # 허니: 계단 발치에서 돌을 하나씩 '척척' 쌓는 몽타주 (팔 번갈아) → 계단이야. (3.95) → 올라감 (4.7~7.6)
    if t < 4.7:
        x = ST_X0 - 0.17
        S.place(h, x, ST_Y - 0.08, face_dir(1.0, -0.4))
        k = HB.env(t, 0.3, 3.5, fade=0.2)
        ph = t * 2 * math.pi * 1.6
        HB.lean(h, k, 22 + 8 * math.sin(ph))
        top = stair_top(int(min(ST_N - 1, built / max(1, n) * ST_N)))
        for s, off in (("r", 0.0), ("l", math.pi)):
            u = 0.5 + 0.5 * math.sin(ph + off)
            reach_world(h, s, (x + 0.16 + 0.04 * u, ST_Y - 0.08 + (0.05 if s == "l" else -0.02), min(0.55, 0.1 + 0.5 * u)),
                        k, pole=(1.0, 0.4, -0.6))
        HB.look_at(h, (x + 0.4, ST_Y, 0.3), k)
        # 계단이야. — 아델 쪽 무심히
        HB.look_at(h, (A13[0], A13[1], 0.5), HB.env(t, 3.6, 4.9))
        HB.hand_on_hip(h, "l", HB.env(t, 3.7, 4.8))
    else:
        u = lin(t, 4.7, 7.4)
        x = lerp(ST_X0 - 0.17, ST_X0 + ST_DX * (ST_N - 1) + 0.06, ease(u) * 0.3 + u * 0.7)
        honey_on_stair(S, h, x, t, walking=4.7 < t < 7.4, ph=(t - 4.7) * 2 * math.pi * 2.2)
        HB.look_at(h, (JAR_SHELF[0], JAR_SHELF[1], JAR_SHELF[2]), 0.6)
    S.expr(h, "deadpan")
    # 아델: 바닥에서 '그거 내 돌이야!!' (1.5) 펄쩍펄쩍 버둥 → 계단이야에 기가 막힘 → 날개 허리
    S.place(a, A13[0], A13[1], cheat_face(A13, (ST_X0, ST_Y), 0.7))
    hx = h.root.location
    HB.look_at(a, (hx.x, hx.y, hx.z + 0.5), 1.0)
    fl = HB.env(t, 1.45, 3.3, fade=0.12)
    HB.adele_pose_flail(a, t, fl, hz=6)
    S.adele_body(lift=0.04 * abs(math.sin(t * 2 * math.pi * 2.5)) * fl)
    HB.adele_pose_hands_on_hips(a, HB.env(t, 4.3, None, fade=0.3))
    S.expr(a, {"angry": 1.0} if t < 4.0 else {"deadpan": 0.6, "angry": 0.4})


A13 = (0.6, 0.5)


# ================================================================ c14 — 젠가 붕괴 + 한 발톱 매달리기
T_PULL = 3.0
T_COL = 3.15
T_GRAB = T_COL + 0.78
HANG = (2.12, 0.24)          # 매달린 허니 (선반 앞 모서리 바로 아래)
SHELF_EDGE = (2.30, 0.24, SHELF_Z + 0.01)
A14 = (0.88, 0.18)


def c14_cam(S, t):
    up = ease(lin(t, 3.75, 4.8))      # 아델이 돌 뽑는 동안(2.9~3.6)은 와이드 유지
    return Cam((lerp(0.58, 1.0, up), lerp(-1.4, -1.15, up), lerp(1.0, 1.35, up)),
               (lerp(1.45, 2.05, up), lerp(0.3, 0.25, up), lerp(0.95, 1.45, up)), lerp(20, 32, up))


def c14_pose(S, t):
    base(S)
    a, h = S.adele, S.honey
    jar = S.prop("honey_jar", key="b_jar", fill=0.8)
    n = stair_count(S)
    items = _stair(S)
    bottom = min(items, key=lambda it: (it["i"], it["lev"], it["j"]))
    pulled_loc = None
    if t >= T_PULL:
        S.bpy.context.view_layer.update()
        hp = S.adele.head.matrix_world @ _V((0, -0.11, -0.03))
        pulled_loc = (tuple(hp), (0.3, 0.2, 0.1))
    stair(S, built=None, t_col=(t - T_COL) if t > T_COL else None, pulled=bottom["k"], pulled_loc=pulled_loc)
    # ---- 허니: 계단 꼭대기에서 까치발로 선반 모서리 짚고 (0.2~0.75) 단지 꺼내 품에 (1.2~2.2) →
    #      와르르 (3.15) → 한 발톱으로 대롱대롱 (3.93~) → 다른 앞발로 단지 기울여 꿀 퍼먹기 (무표정)
    top_z = stair_top(ST_N - 1)
    drop = 0.0
    if t > T_COL + 0.1:
        f = lin(t, T_COL + 0.1, T_GRAB)
        drop = 0.07 * f * f
    hang = ease(lin(t, T_COL, T_GRAB))
    x = lerp(ST_X0 + ST_DX * (ST_N - 1) + 0.06, HANG[0], ease(lin(t, 0.0, 0.6)))
    z = lerp(top_z + 0.03, top_z + 0.05 - drop + wobble(t, 2.2, 0.01, 2.0, T_GRAB), hang)
    S.place(h, x, HANG[1], face_dir(0.15, -1.0), z)
    sway = wobble(t, 1.1, R(7), 0.5, T_GRAB) if t > T_GRAB else 0.0
    h.root.rotation_euler.y = sway
    HB.reach(h, "r", (0.14, 0.0, 0.43), pole=(1.0, 0.3, -0.4), amt=1.0)       # 팔 위로 쭉 (선반 모서리)
    reach_world(h, "r", SHELF_EDGE, ease(lin(t, 0.2, 0.75)), pole=(1.0, 0.3, -0.4))
    if t > T_COL:     # 다리 대롱대롱
        for s, off in (("l", 0.0), ("r", 1.3)):
            getattr(h, "leg_" + s).rotation_euler.x = R(-12) * math.sin(t * 5 + off) * (1 - 0.5 * hang)
    take = ease(lin(t, 1.2, 2.2))
    eat = HB.env(t, 4.4, None, fade=0.4)
    if t < 1.2:
        S.show(jar, JAR_SHELF, (0, 0, R(20)))
        HB.reach(h, "l", (-0.12, -0.04, 0.05), amt=0.0)
    else:
        HB.reach(h, "l", (-0.04, -0.15, 0.2), pole=(1.0, 0.3, -0.6), amt=take)
        HB.reach(h, "l", (-0.02, -0.16, 0.37), pole=(1.0, 0.3, -0.7), amt=eat)
        HB.hold(h, "l", jar, (0.0, -0.035, -0.02), (R(90) - R(55) * eat, 0, R(90)))
    HB.look_at(h, (A14[0], A14[1], 0.4), HB.env(t, 2.2, 3.4))
    HB.look_at(h, c14_cam(S, t).loc, HB.env(t, 5.0, 6.0) * 0.8)
    S.expr(h, "deadpan")
    if t > 4.6:
        S.talk_override(h, chew(t, 1.8, 0.1, 0.35))
    # ---- 아델: 계단 발치로 와서 (0.6~1.8) 맨 아래 돌을 부리로 콕(2.5) → 홱 뽑음(3.0) → 와르르에 얼음 → 올려다봄
    HB.adele_walk(S, a, (0.45, -0.2), A14, 0.5, 1.8, t, rate=2.8, turn_to=face_dir(0.6, 0.5))
    if t > 1.8:
        HB.look_at(a, (bottom["p"][0], bottom["p"][1], 0.03), HB.env(t, 1.9, 3.3))
        peck = abs(math.sin((t - 2.35) / 0.3 * math.pi)) * (2.35 < t < 2.95)
        yank = HB.env(t, 2.9, 3.6, fade=0.1)
        S.adele_body(tilt=R(38) * peck + R(30) * HB.env(t, 2.8, 3.05, fade=0.08) - R(15) * yank)
        S.expr(a, {"smug": 1.0} if t < 3.2 else {"shock": 1.0})
        if t > 3.3:
            HB.look_at(a, (HANG[0], HANG[1], 1.6), HB.env(t, 3.4, None, fade=0.2))
            HB.adele_flip(a, "l", up=60, fwd=20, amt=HB.env(t, 3.3, None))
            HB.adele_flip(a, "r", up=60, fwd=20, amt=HB.env(t, 3.3, None))


# ================================================================ c15 — 고무뱀
ADELE15 = (JAR_SNAKE[0] + 0.27, JAR_SNAKE[1] + 0.1)
CAM_SNAKE = Cam((0.72, -1.3, 0.62), (0.78, 0.5, 0.3), 26)


def c15_pose(S, t):
    base(S)
    a, h = S.adele, S.honey
    jar, sn, shead = snake_jar(S)
    S.show(jar, (JAR15[0], JAR15[1], 0), (0, 0, R(-30)))
    S.show(sn, (JAR15[0], JAR15[1], 0), (0, 0, R(-30)))
    # 아델: 단지 뒤 — 뱀이다! 무섭지?! (0.3) 날개 버둥 겁주기 → 허니가 물어뜯자 얼음 → 쿵에 움찔
    S.place(a, ADELE15[0], ADELE15[1], cheat_face(ADELE15, H15, 0.8))
    boo = HB.env(t, 0.25, 2.2, fade=0.12)
    HB.adele_pose_flail(a, t, boo, hz=5)
    S.adele_body(tilt=R(12) * boo)
    HB.look_at(a, (H15[0], H15[1], 0.5), 1.0)
    HB.adele_pose_arms_crossed(a, HB.env(t, 2.3, 2.85))
    S.expr(a, {"angry": 0.5, "smug": 0.5} if t < 2.85 else {"shock": 1.0})
    if t > 2.85:
        HB.adele_flip(a, "l", up=70, fwd=30, amt=HB.env(t, 2.9, None))
        HB.adele_flip(a, "r", up=70, fwd=30, amt=HB.env(t, 2.9, None))
        S.adele_body(lift=hop(t, 5.75, 0.2, 0.05))
    # 허니: 걸어 들어와 (0.6~1.9) → 킁킁(2.35) → 뱀 머리 덥석 집어 와작(2.9) → 씹고 꿀꺽(4.42) →
    #       뻣뻣하게 굳음(4.6) → 널빤지처럼 뒤로 쿵 (5.25~5.75)
    if t < 2.0:
        HB.walk(S, h, (0.2, 0.3), H15, 0.2, 1.95, t, rate=2.2, turn_to=H15_TURN)
        HB.look_at(h, (JAR15[0], JAR15[1], 0.1), HB.env(t, 1.5, None))
    elif t < 5.2:
        S.place(h, H15[0], H15[1], H15_TURN)
        sniff = HB.env(t, 2.0, 2.9, fade=0.2)
        HB.lean(h, sniff, 30)
        HB.look_at(h, (JAR15[0], JAR15[1], 0.12), sniff)
        h.neck.rotation_euler.x += R(4) * math.sin(t * 40) * sniff
        grab = HB.env(t, 2.55, 3.1, fade=0.15)
        S.bpy.context.view_layer.update()
        hp = shead.matrix_world.translation
        reach_world(h, "r", (hp.x, hp.y, hp.z), grab * (1 - ease(lin(t, 2.85, 3.0))), pole=(1.0, 0.3, -0.6))
        HB.reach(h, "r", (0.03, -0.13, 0.37), pole=(1.0, 0.2, -0.8), amt=ease(lin(t, 2.85, 3.0)) * (1 - ease(lin(t, 3.0, 3.3))))
        if 2.85 < t < 3.05:
            S.show(shead, (0, -0.01, -0.01), (0, 0, 0), parent=h.hand_r)
        if t >= 3.05:
            shead.scale = (0.0005, 0.0005, 0.0005)
        S.expr(h, "deadpan")
        if 3.05 < t < 4.42:
            S.talk_override(h, chew(t, 2.3, 0.1, 0.4))
        h.neck.rotation_euler.x += R(12) * hop(t, 4.42, 0.25, 1.0)
        if t > 4.6:   # 뻣뻣 — 팔 몸에 붙이고 눈 크게
            stiff = ease(lin(t, 4.6, 4.8))
            for s in ("l", "r"):
                HB.arm(h, s, fwd=0, out=3, bend=2, amt=stiff)
            S.expr(h, "wide")
            h.root.location.z += 0.006 * math.sin(t * 60) * stiff
    else:
        shead.scale = (0.0005, 0.0005, 0.0005)
        fall = ease(lin(t, 5.25, 5.75)) ** 1.6
        honey_plank(S, t, fall)
        S.expr(h, "wide")
        h._force_blink = 1.0 if t > 6.3 else None


# ================================================================ c16 — 묵념, 드르렁
CAM_DOWN = Cam((0.36, -0.72, 0.95), (0.36, 0.5, 0.16), 27)
PEB_SC = 1.9
BELLY_DX = 0.14     # 아델은 가슴보다 배 쪽(발 쪽)에 — 허니 얼굴이 가려지지 않게


def adele_on_chest(S, t, chest, turn=None):
    a = S.adele
    S.place(a, chest.x + BELLY_DX, chest.y + 0.02, cheat_face((chest.x, chest.y), (H15[0], H15[1]), 1.0) if turn is None else turn,
            chest.z - 0.02)


def c16_pose(S, t):
    base(S)
    a, h = S.adele, S.honey
    jar, sn, shead = snake_jar(S)
    shead.scale = (0.0005, 0.0005, 0.0005)
    S.show(jar, (JAR15[0], JAR15[1], 0), (0, 0, R(-30)))
    S.show(sn, (JAR15[0], JAR15[1], 0), (0, 0, R(-30)))
    snore = max(0.0, math.sin((t - 7.95) * 2 * math.pi * 0.9)) if t > 7.95 else 0.0
    chest = honey_plank(S, t, 1.0, breathe=0.0, snore=snore)
    S.expr(h, "sleepy" if t > 7.9 else "wide")
    h._force_blink = 1.0
    if snore > 0:
        S.talk_override(h, 0.4 * snore)
    # 아델: 허둥지둥 달려와 (0.1~0.75) 가슴 위로 폴짝 (0.75~0.98) → 날개로 흔들며 울부짖음 →
    #       제일 작은 조약돌을 부리로 가슴에 경건하게 (6.2~6.8) → 묵념 (7.0~7.9) → 드르렁에 들썩
    start = (ADELE15[0], ADELE15[1])
    land = (chest.x + BELLY_DX, chest.y)
    if t < 0.75:
        HB.adele_walk(S, a, start, (land[0] + 0.25, land[1] - 0.15), 0.05, 0.75, t, rate=4.0)
        HB.adele_pose_flail(a, t, 0.7, hz=6)
        S.expr(a, "shock")
    elif t < 0.98:
        u = lin(t, 0.75, 0.98)
        p0 = (land[0] + 0.25, land[1] - 0.15)
        S.place(a, lerp(p0[0], land[0], u), lerp(p0[1], land[1], u), face_dir(-1, -0.3),
                lerp(0.0, chest.z - 0.02, u) + 0.15 * math.sin(math.pi * u))
        HB.adele_flip(a, "l", up=100, fwd=10)
        HB.adele_flip(a, "r", up=100, fwd=10)
        S.expr(a, "shock")
    else:
        adele_on_chest(S, t, chest)
        a.root.location.z += 0.03 * snore
        S.adele_body(lift=hop(t, 0.98, 0.15, -0.02))
        # 허니?! 첫날부터 죽지 마! (1.05~3.3) — 날개로 가슴 팡팡
        sh = HB.env(t, 1.0, 3.3, fade=0.12)
        k = math.sin(t * 2 * math.pi * 3)
        HB.adele_flip(a, "l", up=40 + 25 * k, fwd=60, amt=sh)
        HB.adele_flip(a, "r", up=40 - 25 * k, fwd=60, amt=sh)
        S.adele_body(tilt=R(20) * sh + R(5) * k * sh)
        HB.look_at(a, S.world(h.head), sh)
        # 펭귄은 혼자 못 잔단 말이야! (3.55~5.9) — 카메라 향해 울먹, 날개로 얼굴 가림
        sob = HB.env(t, 3.5, 5.9, fade=0.25)
        HB.look_at(a, CAM_DOWN.loc, sob)
        HB.adele_flip(a, "l", up=55, fwd=95, amt=sob * 0.9)
        HB.adele_flip(a, "r", up=55, fwd=95, amt=sob * 0.9)
        S.adele_body(roll=R(3) * math.sin(t * 13) * sob)
        S.expr(a, {"shock": 1.0} if t < 3.5 else {"sleepy": 0.5, "shock": 0.5} if t < 6.0 else {"sleepy": 1.0})
        # 조약돌 놓기 (6.0~6.8) → 묵념 (7.0~7.9)
        place = HB.env(t, 6.0, 6.95, fade=0.25)
        S.adele_body(tilt=R(40) * place)
        HB.look_at(a, (chest.x, chest.y - 0.05, chest.z), place)
        bow = HB.env(t, 7.0, 8.0, fade=0.25)
        a.head.rotation_euler.x += R(30) * bow
        HB.adele_flip(a, "l", up=15, fwd=55, amt=bow)
        HB.adele_flip(a, "r", up=15, fwd=55, amt=bow)
        if t > 8.0:   # 드르렁 — 눈만 홱 허니 쪽 → 카메라
            S.expr(a, {"deadpan": 1.0})
            HB.look_at(a, S.world(h.head), HB.env(t, 8.05, 8.6))
            HB.look_at(a, CAM_DOWN.loc, HB.env(t, 8.6, None, fade=0.1))
    peb = S.prop("smallest_pebble", key="b_smallpeb")
    if t < 6.6:
        S.show(peb, (0, -0.12, -0.03), (0, 0, 0), parent=a.head, scale=PEB_SC)
    else:
        S.show(peb, (chest.x - 0.05, chest.y - 0.06, chest.z - 0.005), (0, 0, 0), scale=PEB_SC)


# ================================================================ c17 — 잤어 / 습관이야 / 돌 취소
CAM_HFACE = Cam((-0.05, -0.5, 0.85), (0.28, 0.5, 0.28), 28)
CAM_TWO17 = Cam((0.36, -0.72, 0.95), (0.36, 0.5, 0.16), 27)
CAM_INS17 = Cam((0.45, -0.55, 0.72), (0.35, 0.5, 0.22), 34)


def c17_cam(S, t):
    if t < 1.95:
        return CAM_HFACE
    if 5.6 < t < 6.4:
        return CAM_INS17
    return CAM_TWO17


def c17_pose(S, t):
    base(S)
    a, h = S.adele, S.honey
    jar, sn, shead = snake_jar(S)
    shead.scale = (0.0005, 0.0005, 0.0005)
    S.show(jar, (JAR15[0], JAR15[1], 0), (0, 0, R(-30)))
    S.show(sn, (JAR15[0], JAR15[1], 0), (0, 0, R(-30)))
    snore = max(0.0, math.sin(t * 2 * math.pi * 0.9)) * (1 - lin(t, 0.3, 0.47))
    chest = honey_plank(S, t, 1.0, snore=snore)
    # 허니: 눈 번쩍 (0.47) → 고개만 들어 아델 보고 '잤어.' → '습관이야.' (누운 채 한쪽 으쓱)
    h._force_blink = 1.0 if t < 0.47 else None
    S.expr(h, "deadpan" if t > 0.6 else "wide")
    HB.head(h, up=-25, amt=HB.env(t, 0.5, None, fade=0.2))
    HB.shrug(h, 0.7 * beat(t, 4.0, 5.6), side="r")
    # 아델: 가슴 위에서 — 고무뱀이잖아! (2.2) 단지 쪽 삿대질 → 돌 홱 회수(5.88) → 돌 취소.(6.65) → 내려옴(7.65)
    if t < 7.6:
        adele_on_chest(S, t, chest)
        a.root.location.z += 0.02 * snore
        HB.look_at(a, S.world(h.head), 1.0)
        HB.adele_pose_point(a, "r", (JAR15[0], JAR15[1], 0.15), beat(t, 2.2, 3.8), look=False)
        S.adele_body(tilt=R(10) * beat(t, 2.2, 3.8))
        grab = HB.env(t, 5.7, 6.1, fade=0.1)
        S.adele_body(tilt=R(42) * grab)
        HB.adele_pose_arms_crossed(a, HB.env(t, 6.2, None, fade=0.2))
        HB.look_at(a, c17_cam(S, t).loc, HB.env(t, 6.5, None, fade=0.15))
        S.expr(a, {"shock": 1.0} if t < 1.9 else {"angry": 1.0} if t < 6.2 else {"deadpan": 1.0})
    else:
        u = lin(t, 7.6, 7.95)
        p1 = (chest.x + BELLY_DX + 0.3, chest.y - 0.2)
        S.place(a, lerp(chest.x + BELLY_DX, p1[0], u), lerp(chest.y, p1[1], u), face_dir(0.8, -1),
                lerp(chest.z - 0.02, 0.0, u) + 0.12 * math.sin(math.pi * u))
        HB.adele_pose_arms_crossed(a, 1.0)
        S.expr(a, "deadpan")
    peb = S.prop("smallest_pebble", key="b_smallpeb")
    if t < 5.95:
        S.show(peb, (chest.x - 0.05, chest.y - 0.06, chest.z - 0.005), (0, 0, 0), scale=PEB_SC)
    else:
        S.show(peb, (0, -0.12, -0.03), (0, 0, 0), parent=a.head, scale=PEB_SC)


# ================================================================ c18 — 둥지 속에 꿀단지, 래리 손
def nest(S, take=None):
    """안락의자 위 조약돌 둥지. take: {child_index: world_loc or None(사라짐)}."""
    ne = S.prop("pebble_nest", key="b_nest", center=(0, 0, 0), n=64, inner=0.09, outer=0.21, seed=5)
    S.show(ne, NEST, (0, 0, 0))
    kids = sorted(ne.children, key=lambda o: o.name)
    if "b_nest_home" not in S.extra:
        S.extra["b_nest_home"] = [(o.location.copy(), o.rotation_euler.copy()) for o in kids]
        # 창문 쪽(왼쪽 뒤)부터 가까운 순 → 래리가 그쪽부터 쓸어 감
        wdir = _V((-0.75, 0.66, 0))
        S.extra["b_nest_order"] = sorted(range(len(kids)), key=lambda i: -(kids[i].location.x * wdir.x + kids[i].location.y * wdir.y))
    home = S.extra["b_nest_home"]
    for i, o in enumerate(kids):
        o.location, o.rotation_euler = home[i][0].copy(), home[i][1].copy()
        o.hide_render = False
    take = take or {}
    for i, w in take.items():
        o = kids[i]
        if w is None:
            o.location = (0, 0, -30)
        else:
            o.location = _V(w) - _V(NEST)
    return ne, kids


LARRY_SH = (1.6, 2.07, 0.62)      # 래리 어깨 숨는 자리 (안락의자 왼쪽 팔걸이 뒤, 카메라에서 가려짐)


LARRY_ARM = (1.80, 2.13, 0.655)    # 안락의자 왼쪽 팔걸이 뒤쪽 윗면 (창문 바로 옆)
LARRY_SILL = (1.42, 2.56, 0.73)
T_LARRY_OUT = 7.2    # 창턱 (비상계단에서 들어오는 길)


def larry_reach(S, target, t, grab=0.0, body=None, crouch=0.55):
    """래리: 팔걸이 위에 웅크려 앉아(몸 고정) 오른팔만 쭉 늘여 target 에 손을 댄다. body=(x,y,z) 발 위치."""
    L, lr = S.L, S.larry
    target = _V(target)
    bx, by, bz = body or LARRY_ARM
    nest_dir = (NEST[0] - bx, NEST[1] - by)
    S.place(lr, bx, by, face_dir(*nest_dir), bz)
    L.larry_pose(lr, crouch)
    lr.arm_l.rotation_euler = (R(35), 0, R(10))
    S.bpy.context.view_layer.update()
    sh = lr.arm_r.matrix_world.translation.copy()
    d = target - sh
    pq = lr.arm_r.parent.matrix_world.to_quaternion()
    q = pq.inverted() @ d.normalized().to_track_quat("-Z", "Y")
    lr.arm_r.rotation_euler = q.to_euler()
    stretch = max(1.0, d.length / 0.165)
    th = 1.0 + 0.35 * min(1.0, stretch - 1.0)
    lr.arm_r.scale = (th, th, stretch)
    lr.elbow_r.rotation_euler = (0, 0, 0)
    lr.wrist_r.rotation_euler = (R(-35), 0, 0)
    lr.wrist_r.scale = (1.5 / th, 1.5 / th, 1.5 / stretch)   # 손은 비율 유지, 1.5배 (와이드에서 읽히게)
    L.larry_grab(lr, "r", grab)
    # 숨죽인 도둑: 머리를 둥지 쪽으로 쭉 + 살짝 들썩
    lr.neck.rotation_euler.x += R(4) * math.sin(t * 6)
    S.bpy.context.view_layer.update()
    return lr.hand_r.matrix_world.translation.copy()


def c18_pose(S, t):
    base(S)
    a = S.adele
    jar = S.prop("honey_jar", key="b_jar", fill=0.8)
    # 래리 손 경로: 숨은 곳 → 둥지(왼쪽 뒤 가장자리) → 다시 숨음. 3번 (2번 돌, 3번째 단지)
    hide = _V(LARRY_ARM) + _V((0.05, -0.09, 0.24))   # 래리 손 대기 자리 (가슴 앞)
    grabs = [(3.0, 3.9), (4.1, 5.0), (5.35, 6.5)]
    order = S.extra.get("b_nest_order")
    if order is None:
        nest(S)
        order = S.extra["b_nest_order"]
    take = {}
    hand_t = hide.copy()
    grab_amt = 0.0
    carried = []
    for gi, (g0, g1) in enumerate(grabs):
        batch = order[gi * 16:(gi + 1) * 16] if gi < 2 else []
        if t >= g1:
            for i in batch:
                take[i] = None
            continue
        if t < g0:
            continue
        u = lin(t, g0, g1)
        if gi < 2:
            spot = _V(NEST) + _V((-0.12, 0.08, 0.06))
        else:
            spot = _V((JAR_NEST[0], JAR_NEST[1], NEST[2] + 0.1))
        go = ease(lin(u, 0.0, 0.35))
        ret = ease(lin(u, 0.55, 1.0))
        hand_t = hide.lerp(spot, go).lerp(hide, ret)
        hand_t.z += 0.08 * math.sin(math.pi * go) * (1 - ret)
        grab_amt = ease(lin(u, 0.35, 0.5))
        if u > 0.45:
            carried = batch if gi < 2 else ["jar"]
    # 래리 몸: 1.8~2.4 창턱 → 팔걸이로 폴짝, 6.5~7.1 팔걸이 → 창턱 → 밖으로
    if t < 1.85:
        body = None
    elif t < 2.4:
        u = ease(lin(t, 1.85, 2.35))
        body = tuple(_V(LARRY_SILL).lerp(_V(LARRY_ARM), u) + _V((0, 0, 0.16 * math.sin(math.pi * u))))
    elif t < 6.55:
        body = LARRY_ARM
    elif t < 7.2:
        u = ease(lin(t, 6.55, 7.1))
        body = tuple(_V(LARRY_ARM).lerp(_V((1.3, 2.75, 0.73)), u) + _V((0, 0, 0.16 * math.sin(math.pi * u))))
    else:
        body = "gone"
    if body is None or body == "gone":
        S.larry.root.location = S.OFF
        hand = _V(S.OFF)
    else:
        if not (grabs[0][0] < t < grabs[2][1]):
            hand_t = _V(body) + _V((0.1 * (NEST[0] - body[0]), 0.1 * (NEST[1] - body[1]), 0.22))
        hand = larry_reach(S, hand_t, t, grab_amt, body=body)
    ne, kids = nest(S, take)
    for n, i in enumerate(carried):
        if i == "jar":
            continue
        take[i] = hand + _V(((n % 3 - 1) * 0.018, (n // 3 - 1) * 0.015, 0.012 * (n % 2)))
    nest(S, take)
    if (t > grabs[2][0] + 0.45 * (grabs[2][1] - grabs[2][0])) and t < T_LARRY_OUT:
        S.show(jar, tuple(hand + _V((0, 0, -0.07))), (R(15), 0, 0))
    elif t >= T_LARRY_OUT:
        S.hide(jar)
    # 꿀단지 파묻기 (0.3~2.0): 단지 위에 돌 몇 개 덮기 (덮은 돌은 단지와 함께 사라짐)
    cov = [S.prop("pebble", key=f"b_cov{i}", seed=500 + i, size=0.045) for i in range(7)]
    jar_buried = _V((JAR_NEST[0], JAR_NEST[1], NEST[2] - 0.06))
    if t < grabs[2][0] + 0.45 * (grabs[2][1] - grabs[2][0]):
        sink = ease(lin(t, 0.4, 1.3))
        jp = (jar_buried + _V((0.0, -0.12, 0.3))).lerp(jar_buried, sink)
        S.show(jar, tuple(jp), (R(-20) * (1 - sink), 0, 0))
        for i, c in enumerate(cov):
            dl = 1.25 + 0.09 * i
            u = ease(lin(t, dl, dl + 0.18))
            ang = i * 0.9
            rr = 0.0 if i == 0 else 0.032
            p1 = jar_buried + _V((rr * math.cos(ang), rr * math.sin(ang), 0.115 + 0.01 * (i % 2)))
            p0 = p1 + _V((0, -0.15, 0.1))
            S.show(c, tuple(p0.lerp(p1, u)), (0.3 * i, 0.2, i))
            if u <= 0:
                S.hide(c)
    else:
        for i, c in enumerate(cov):
            S.show(c, tuple(hand + _V((0.01 * (i % 4) - 0.015, 0.01 * (i // 4), 0.03))), (0.3 * i, 0.2, i))
        if t >= T_LARRY_OUT:
            for c in cov:
                S.hide(c)
    # 아델: 안락의자 둥지에 올라앉아 단지 파묻고 톡톡 (0~1.9) → 폴짝 내려와 카메라 쪽으로 돌아서서 자랑
    #       (등 뒤에서는 래리 손이 돌·단지를 쓸어 감 — 아델만 모름)
    front = ADELE_CHAIR
    turn_cam = face_dir(CAM_CHAIR.loc[0] - front[0], CAM_CHAIR.loc[1] - front[1])
    face_chair = face_dir(0.469, 0.883)
    if t < 1.95:
        S.place(a, *A18_NEST, face_dir(1.0, -0.45), NEST[2])   # 둥지 왼쪽에 올라서서 3/4 로 파묻기
        push = ease(lin(t, 0.3, 0.6)) * (1 - ease(lin(t, 1.7, 1.95)))
        tap = max(0.0, math.sin(t * 2 * math.pi * 4)) * (1 if 1.3 < t < 1.9 else 0)
        S.adele_body(tilt=R(30) * push + R(8) * tap)
        a.head.rotation_euler.x += R(20) * push + R(10) * tap
        HB.adele_flip(a, "l", up=30 + 25 * tap, fwd=50, amt=push)
        HB.adele_flip(a, "r", up=30 + 25 * tap, fwd=50, amt=push)
        S.expr(a, {"angry": 0.3, "smug": 0.7})
        if t < 0.4:
            adele_beak_hold(S, jar, (0, -0.1, -0.075), (R(-10), 0, 0))
    else:   # 의자에서 폴짝 내려와 카메라 쪽으로
        seat = A18_NEST
        u = lin(t, 1.95, 2.35)
        p = vlerp(seat, front, ease(u))
        S.place(a, p[0], p[1], lerp(face_dir(1.0, -0.45), turn_cam, ease(lin(t, 2.0, 2.55))),
                lerp(NEST[2], 0.0, u) + 0.12 * math.sin(math.pi * u))
        sq = hop(t, 2.35, 0.14, 1.0)
        a.body.scale = (1 + 0.12 * sq, 1 + 0.12 * sq, 1 - 0.16 * sq)
        # '돌 속에 숨기면 아무도 못 찾지.' (2.7~5.4): 어깨 너머 둥지를 날개로 까딱 → 양 날개 허리 → 의기양양
        HB.adele_pose_point(a, "l", (NEST[0], NEST[1], NEST[2] + 0.1), beat(t, 2.75, 3.9), look=False)
        HB.adele_pose_hands_on_hips(a, HB.env(t, 4.0, None, fade=0.3))
        HB.look_at(a, CAM_CHAIR.loc, HB.env(t, 2.4, None))
        S.adele_body(roll=R(4) * math.sin(t * 3))
        a.head.rotation_euler.x += R(-10) * HB.env(t, 4.0, None)
        S.expr(a, {"smug": 1.0})
        if t > 5.6:   # 흐뭇하게 눈 감고 끄덕끄덕 — 그 사이 단지가 사라짐
            a._force_blink = 0.85
            a.head.rotation_euler.x += R(7) * math.sin(t * 2 * math.pi * 1.6)
    # 창문: 살짝 열려 있음 (래리가 들어온 길) — 1.6~2.2 에 스르륵 더 열림
    S.SA.open_window(S.sd, 0.12 + 0.18 * ease(lin(t, 1.6, 2.2)))



# ================================================================ c19 — 꿀 어디 갔어?
A19 = (1.3, 1.08)                          # 아델: c18 끝 자리 근처 (안락의자 왼쪽 앞)
HSNIFF = (1.78, 1.25)                      # 허니: 의자 앞에서 둥지에 코
H19 = (1.66, 1.02)                         # 노려보기 자리 (아델과 마주 봄, 3/4)
CAM_TWO19 = Cam((1.42, -0.42, 0.62), (1.55, 1.2, 0.4), 30)
CAM_CU19 = Cam((1.55, -0.05, 0.56), (1.5, 1.05, 0.42), 36)


def c19_cam(S, t):
    if 5.4 < t < 7.3:
        return CAM_CU19
    return CAM_TWO19


def c19_pose(S, t):
    base(S, window=0.3)
    a, h = S.adele, S.honey
    order = S.extra.get("b_nest_order")
    if order is None:
        nest(S)
        order = S.extra["b_nest_order"]
    nest(S, {i: None for i in order[:32]})      # 둥지 절반이 사라진 상태 (c18 연속)
    # 허니: 걸어 들어와 (0.0~1.1) 둥지에 코 박고 킁킁 (1.2~2.1) → '꿀 어디 갔어?' 아델 쪽
    if t < 1.15:
        HB.walk_path(S, h, [(0.75, 0.5), (1.45, 0.72), HSNIFF], [0.0, 0.6, 1.1], t, rate=2.3,
                     turn_to=face_dir(0.47, 0.88))
    elif t < 2.6:
        S.place(h, HSNIFF[0], HSNIFF[1], face_dir(0.47, 0.88))
        sn = HB.env(t, 1.15, 2.2, fade=0.2)
        HB.lean(h, sn, 32)
        HB.look_at(h, (NEST[0], NEST[1], NEST[2] + 0.05), sn)
        h.neck.rotation_euler.x += R(5) * math.sin(t * 40) * sn
    else:
        HB.walk(S, h, HSNIFF, H19, 2.6, 3.1, t, rate=2.4, turn_to=cheat_face(H19, A19, 0.7),
                turn_from=face_dir(0.47, 0.88))
    if t > 2.0:
        HB.look_at(h, (A19[0], A19[1], 0.48), HB.env(t, 2.0, None))
    S.expr(h, "deadpan")
    # 아델: 카메라 보고 흐뭇 (c18 끝) → '꿀 어디 갔어?'에 둥지 돌아봄 (3.7) → 깃털 곤두 '내 돌 절반은?!' (4.25)
    S.place(a, A19[0], A19[1], cheat_face(A19, H19, 0.7))
    HB.look_at(a, CAM_TWO19.loc, 1 - ease(lin(t, 2.2, 2.6)))
    HB.look_at(a, (H19[0], H19[1], 0.5), ease(lin(t, 2.2, 2.6)) * (1 - HB.env(t, 3.5, 4.4)))
    HB.look_at(a, (NEST[0], NEST[1], NEST[2]), HB.env(t, 3.55, 4.4, fade=0.12))
    HB.adele_pose_hands_on_hips(a, 1 - ease(lin(t, 3.6, 3.8)))
    fl = HB.env(t, 3.75, 5.2, fade=0.1)
    HB.adele_pose_flail(a, t, fl, hz=6)
    S.expr(a, {"smug": 1.0} if t < 2.4 else {"wide": 1.0} if t < 3.75 else {"angry": 0.5, "shock": 0.5})
    # 노려보기 (5.4~7.3): 둘 다 앞으로 기울여 코와 부리가 닿을 듯 (클로즈업)
    glare = HB.env(t, 5.3, 7.4, fade=0.35)
    HB.lean(h, glare, 8)
    S.adele_body(tilt=R(7) * glare)
    if glare > 0:
        S.expr(a, "angry")
        S.expr(h, {"angry": 0.4, "deadpan": 0.6})
    # 너 먹었지! (7.4) 날개 삿대질 / 돌은 안 먹어. (8.95) 팔짱 → ……아직. (10.3) 돌 더미를 흘끔 → 카메라
    HB.adele_pose_point(a, "r", (H19[0], H19[1], 0.42), beat(t, 7.35, 8.8, fade=0.12))
    S.adele_body(tilt=R(10) * beat(t, 7.35, 8.0))
    HB.adele_pose_hands_on_hips(a, HB.env(t, 8.9, None, fade=0.3))
    HB.arms_crossed(h, HB.env(t, 8.6, None, fade=0.3))
    HB.look_at(h, (NEST[0], NEST[1], NEST[2]), HB.env(t, 9.9, 10.6, fade=0.15))
    HB.look_at(h, CAM_TWO19.loc, HB.env(t, 10.6, None, fade=0.12))
    if t > 10.0:
        S.expr(a, {"shock": 0.7, "angry": 0.3})


# ================================================================ 컷 목록
CUTS = [
    Cut("c13a", 5.0, c13a_pose, CAM_STAIR,
        lines=[("l025", 2.15)],
        cues=[(4.15, "chuckle", 1.4)],
        sfx=[(0.36, "step"), (0.71, "step"), (1.17, "whoosh"), (1.62, "thud"), (1.08, "flap")],
        note="아델 조리대에서 꿀단지를 높은 선반으로 휙 / 닿아 봐라, 다리 짧은 놈! (허니 팔짱)"),
    Cut("c13b", 7.6, c13b_pose, CAM_STAIR_B,
        lines=[("l026", 1.5), ("l027", 3.95)],
        cues=[(5.55, "laugh", 2.2)],
        sfx=[(1.0, "pebble_clatter"), (1.55, "squawk"), (1.6, "flap"), (2.1, "pebble_clatter"), (2.9, "pebble_clatter"),
             (5.7, "pebble_clatter"), (6.4, "pebble_clatter")] + [(1.0 + 0.32 * k, "step") for k in range(8)],
        note="조약돌 계단 몽타주 / 그거 내 돌이야!! / 계단이야. → 두 발로 계단 오르기"),
    Cut("c14", 7.8, c14_pose, c14_cam,
        lines=[],
        cues=[(6.3, "laugh", 2.4)],
        sfx=[(0.75, "thud"), (2.5, "peck"), (T_PULL, "pebble_clatter"), (T_PULL - 0.05, "whoosh"),
             (T_COL + 0.05, "creak"), (T_COL + 0.2, "bricks"), (T_COL + 0.35, "pebble_clatter"),
             (T_COL + 0.8, "pebble_clatter"), (T_GRAB, "metal_slide"), (6.3, "slurp", 1.4)],
        note="맨 아래 돌 홱 → 와르르 → 틸트 업: 한 발톱으로 매달려 단지 기울여 꿀 먹는 허니"),
    Cut("c15", 7.0, c15_pose, CAM_SNAKE,
        lines=[("l028", 0.3)],
        cues=[(5.85, "ooh", 2.0)],
        sfx=[(0.32, "flap"), (2.35, "sniff"), (2.9, "rip"), (3.05, "chew", 1.3), (4.42, "gulp"), (5.0, "creak"),
             (5.75, "thud")],
        note="뱀이다! 무섭지?! / 고무뱀 머리 물어뜯고 널빤지처럼 뒤로 쿵"),
    Cut("c16", 9.2, c16_pose, CAM_DOWN,
        lines=[("l029", 1.05), ("l030", 3.55)],
        cues=[(8.4, "laugh", 2.4)],
        sfx=[(0.1, "squawk"), (0.75, "flap"), (0.98, "thud"), (6.78, "pebble_clatter"), (7.95, "snore", 1.6)],
        note="첫날부터 죽지 마! / 혼자 못 잔단 말이야! / 가슴 위 조약돌 묵념 → 드르렁"),
    Cut("c17", 8.2, c17_pose, c17_cam,
        lines=[("l031", 0.75), ("l032", 2.2), ("l033", 4.0), ("l034", 6.65)],
        cues=[(1.95, "chuckle", 1.2), (7.95, "laugh", 2.2)],
        sfx=[(0.0, "snore", 0.4), (0.47, "whoosh"), (5.88, "peck"), (7.65, "flap")],
        note="잤어. / 고무뱀이잖아! / 습관이야. / 돌 홱 회수 → 돌 취소."),
    Cut("c18", 7.6, c18_pose, CAM_CHAIR,
        lines=[("l035", 2.7)],
        cues=[(6.5, "laugh", 2.4)],
        sfx=[(0.5, "pebble_clatter"), (1.35, "pebble_clatter"), (1.75, "window_slide"), (3.4, "pebble_clatter"),
             (4.5, "pebble_clatter"), (5.85, "pebble_clatter"), (2.35, "step"), (7.05, "step")],
        note="둥지에 꿀단지 파묻기 / 돌 속에 숨기면 아무도 못 찾지 / 래리 손이 돌·단지 슬쩍"),
    Cut("c19", 11.6, c19_pose, c19_cam,
        lines=[("l036", 2.2), ("l037", 4.25), ("l038", 7.4), ("l039", 8.95)],
        cues=[(6.35, "chuckle", 1.2), (11.45, "laugh", 2.4)],
        sfx=[(0.1, "step"), (0.5, "step"), (0.9, "step"), (1.65, "sniff"), (3.75, "flap"), (4.45, "sniff")],
        note="꿀 어디 갔어? / 내 돌 절반은 어디 갔어?! / 노려봄 / 너 먹었지! / 돌은 안 먹어. ……아직."),
]
