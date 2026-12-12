"""4화 — 작가 2: 2막 (냉장고 안 c15~c17, 지하 복도 c18~c21, 거실 c22) + 태그 (c23~c25).

ep4_cuts.py 끝의 훅이 이 모듈의 CUTS 를 붙인다.  헬퍼/세트는 모두 ep4_cuts 의 것을 재사용.
이 파일에서 lazily 만드는 소품 (S.extra, _reg 로 매 프레임 자동 숨김):
  eye_glow_0/1   아델 흰 눈테 발광 링 (암흑 개그, 컷 17)  — adele ring empty 에 붙임
  jar_frost      꿀단지 성에 뚜껑 (컷 15)
"""
import math
from ep4_cuts import *                       # noqa: F401,F403  (R, L, FX, HX, HOLE, apt, fridge_int_set, hall_set ...)
from ep4_cuts import _pm, _reg
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, trot, hop, wobble, cl
import honey_biped as HB

R = math.radians
AC_S = 0.6            # 사르코 에어컨 스케일 (허니 등에 업히는 크기, 모든 컷 동일)
ENV = HB.env


# ====================================================================== 공용
def lazy(S, key, make):
    if key not in S.extra:
        S.extra[key] = make()
    return S.extra[key]


# ---- 두발 연기 헬퍼 (2막/태그 재연출)
def eye_mid(rig):
    """눈 두 개의 월드 중점 (depsgraph 갱신 없이)."""
    from mathutils import Vector
    ps = [HB.world_matrix(e).translation for e in rig.eyes]
    return sum(ps, Vector()) / len(ps)


def pin_eyes(S, rig, target):
    """포즈를 다 잡은 뒤, 눈 중점이 target(월드)에 오도록 리그 전체를 평행이동."""
    m = eye_mid(rig)
    rig.root.location.x += target[0] - m.x
    rig.root.location.y += target[1] - m.y
    rig.root.location.z += target[2] - m.z


def honey_crawl(S, t, eye, turn=0.0, up=15.0, yaw=0.0, scratch=False):
    """허니 굴 속 기어가기: dig 웅크림(상체 앞으로) + 고개를 들어 앞을 봄, 눈 위치를 eye 에 맞춤."""
    h = S.honey
    S.place(h, eye[0], eye[1], turn, 0)
    HB.dig(h, 1.0, t if scratch else 0.13)
    h.neck.rotation_euler.x -= R(up)
    h.neck.rotation_euler.z += R(yaw)
    pin_eyes(S, h, eye)


def hips_pt(rig, world_pt):
    """월드 점 → 허니 hips 로컬 (reach 목표)."""
    return HB._hips_local(rig, world_pt)


def root_pt(rig, local):
    """허니 루트 로컬 점 → hips 로컬 (dig 웅크림 중 바닥 근처 손 목표)."""
    from mathutils import Vector
    return rig.hips.matrix_basis.inverted() @ Vector(local)


def ac_backpack(S, wob=0.0):
    """사르코 에어컨을 허니 등에 배낭처럼 (밑면이 등에 붙고 그릴이 위, 전기 코드는 꼬리처럼 바닥으로)."""
    E = S.extra
    S.show(E["ac_sarko"]["root"], (0, 0.075, -0.05), (R(-90) + wob, R(4) * math.sin(wob * 5), 0),
           parent=S.honey.chest, scale=AC_S)


def honey_cape(S, frost=False):
    """담요로 몸통을 꽁꽁 싸맴 (추위 타는 시트콤 '담요 부리또': 머리만 나오고 앞발은 담요 앞을 여밈).
    담요 메시는 원래 네발 등에 얹는 납작한 타원 → 세워서 몸통을 감싸게 스케일/위치를 맞춘다."""
    E = S.extra
    S.show(E["blanket"], (0, -0.215, -0.11), (R(-90), 0, 0), parent=S.honey.chest, scale=(0.95, 0.53, 1.05))
    if frost:
        S.show(E["honey_frost"], (0, 0, 0), parent=S.honey.head)


def eye_glow(S, on=1.0):
    """아델 흰 눈테 두 개만 어둠 속에 떠 있게 (발광 링을 눈테 empty 에 붙인다)."""
    def make():
        import animals as A
        m = _pm("ep4_eyeglow", (1, 1, 1), 0.5, emit=(0.92, 0.97, 1.0), estr=6.0)
        out = []
        for k in range(2):
            o = A.torus(f"ep4_eyeglow{k}", 0.97, 0.16, m, (0, 0, 0), rot=(R(90), 0, 0))
            o.visible_shadow = False
            # 감독: 링이 주변(냉장고 벽·아델 머리)을 비추지 않게 → 완전한 암흑 속 눈테 두 개만
            o.visible_diffuse = False; o.visible_glossy = False; o.visible_transmission = False
            out.append(_reg(S, f"eye_glow_{k}", o))
        return out
    obs = lazy(S, "eye_glow", make)
    if on <= 0.02:
        return
    for o, (ring, base) in zip(obs, S.adele.rings):
        S.show(o, (0, -0.32, 0), (R(90), 0, 0), parent=ring, scale=(1, 1, max(0.02, on)))


def honey_eye_twitch(S, amt=0.0):
    """허니 눈 하나만 파르르: 눈 컨트롤(쿼터니언)을 로컬 X 로 굴려 눈꺼풀을 반쯤 내린다."""
    from mathutils import Quaternion
    h = S.honey
    home = lazy(S, "honey_eyeq", lambda: [c.rotation_quaternion.copy() for c in h.eye_ctls])
    for k, (c, q) in enumerate(zip(h.eye_ctls, home)):
        if k == 0 and amt:
            c.rotation_quaternion = q @ Quaternion((1, 0, 0), R(38) * amt)
        else:
            c.rotation_quaternion = q.copy()


def honey_base(S):
    if "ac_dark" not in S.extra:
        # 사르코 에어컨: 회갈색이 복도 벽·거실 벽과 같은 톤이라 허니 등에서 안 읽힘 → 짙은 청회색 (2막에서만 쓰는 소품)
        import bpy
        m = bpy.data.materials.get("ac_sarko_grey")
        if m is not None and m.node_tree:
            b = m.node_tree.nodes.get("Principled BSDF")
            if b is not None:
                b.inputs["Base Color"].default_value = (0.13, 0.17, 0.24, 1.0)
        S.extra["ac_dark"] = True
    if "honey_eyeq" in S.extra:
        honey_eye_twitch(S, 0.0)
    lights(S, 1.0)
    # 냉장고 내부 온도계: 세트에서 벽을 보고 있어 앞면이 안 보임 → 방 안(-X)을 보게 돌린다
    import bpy
    tm = bpy.data.objects.get("fi_therm")
    if tm is not None:
        tm.rotation_euler = (0, 0, R(-90))


def lights(S, k=1.0):
    """k=0: 냉장고 암흑 (해·하늘·거실 조명 전부 끔), k=1: 원래대로. 모든 작가2 포즈가 먼저 1 로 되돌린다."""
    import bpy
    w = bpy.context.scene.world
    bg = [n for n in w.node_tree.nodes if n.type == "BACKGROUND"]
    def make():
        return dict(lights={o.name: o.data.energy for o in bpy.data.objects if o.type == "LIGHT"},
                    world=bg[0].inputs[1].default_value if bg else 0.0)
    home = lazy(S, "light_home", make)
    if k >= 1.0 and not S.extra.get("_dark"):
        return
    S.extra["_dark"] = k < 1.0
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.name in home["lights"] and not o.name.startswith(("fi_", "ep4_")):
            o.data.energy = home["lights"][o.name] * k
    if bg:
        bg[0].inputs[1].default_value = home["world"] * k


def wind(S, t, origin=(-1.0, 2.25, 0.95), amt=1.0, dirv=(0.0, -1.0), drop=0.25, length=1.2):
    """에어컨 찬바람: 김 카드 4장이 origin 에서 dirv 방향으로 흘러나간다."""
    if amt <= 0:
        return
    ox, oy, oz = origin
    for i, f in enumerate(S.extra["fog"]):
        ph = ((t * 0.9 + i * 0.25) % 1.0)
        x = ox + dirv[0] * length * ph + (i - 1.5) * 0.09
        y = oy + dirv[1] * length * ph
        z = oz - drop * ph
        s = (0.35 + 0.8 * ph) * amt
        S.show(f, (x, y, z), (0, 0, face_dir(*dirv) + R(15) * (i - 1.5)), scale=(s, s * 0.8, 1))


def ac_new_set(S, dial=1.0, shake_amt=0.0, t=0.0, loc=None):
    E = S.extra
    dx, dz = shake(t, shake_amt) if shake_amt else (0.0, 0.0)
    x, y, z = loc or AC_HOME
    S.show(E["ac_new"]["root"], (x + dx, y, z + abs(dz)), (0, 0, 0))
    E["ac_new"]["dial"].rotation_euler = (0, R(-130) * dial, 0)


# ====================================================================== 세트 F: 냉장고 내부 (c15~c17)
# 아델: 선반에 옆으로 엎드림 (머리 +X = 화면 오른쪽), 꿀단지를 날개로 끌어안음.
A_LIE = (FX - 0.2, 0.36)            # root
A_HEAD = (FX + 0.27, 0.36, 0.70)     # 머리 대략 위치 (나사가 떨어지는 곳)
JAR_F = (FX + 0.05, 0.13, 0.5)       # 끌어안은 꿀단지 (선반 위, 아델 배 앞쪽 = 카메라 쪽)
H_TUN = (FX + 0.12, 1.08, 0.64)      # 허니 (굴 속, 얼굴이 뒤판 구멍에)
BRICK_F = (FX + 0.12, 0.52, 0.535)    # 언 꿀 벽돌 (선반 뒤쪽)

FI_WIDE = C((FX + 0.05, -1.0, 1.0), (FX + 0.05, 0.4, 0.7), 30)
FI_HONEY = C((FX - 0.08, -0.12, 0.86), (FX + 0.12, 0.62, 0.73), 34)
FI_THERM = C((FX + 0.2, 0.2, 1.1), (FX + 0.45, 0.25, 1.1), 50)
FI_ADELE = C((FX + 0.32, -0.5, 0.82), (FX + 0.2, 0.36, 0.7), 40)


def adele_lie_fridge(S, t, look=0.0, hug=1.0, head_yaw=0.0, head_pitch=0.0):
    a = S.adele
    S.place(a, A_LIE[0], A_LIE[1], R(90), 0)
    S.adele_body(tilt=R(88), lift=0.64, roll=R(-8))
    # 머리: 카메라 쪽(-Y)으로 살짝 돌려 얼굴이 보이게, look=1 이면 위(나사 쪽)로 눈을 굴림
    adele_head(S, pitch=-70 + head_pitch - 25 * look, yaw=head_yaw, roll=-25)
    # 카메라 쪽 날개(flip_r)로 꿀단지 감싸기, 반대 날개는 몸에 붙임
    wings(S, 12, 18 + 10 * hug, fwd=0, fwd_r=55 * hug)


def jar_hostage(S, loc=JAR_F, frost=True):
    E = S.extra
    S.show(E["jar_fridge"], loc, (0, 0, R(20)), scale=1.6)
    if frost:
        def make():
            import animals as A
            o = A.sphere("ep4_jar_frost", 0.064, E["frost_m"], (0, 0, 0), scale=(1, 1, 0.32))
            return _reg(S, "jar_frost", o)
        fr = lazy(S, "jar_frost", make)
        S.show(fr, (loc[0], loc[1], loc[2] + 0.185))


def honey_tunnel(S, t, poke=0.0, yaw=0.0, pitch=0.0, drop=0.0):
    """허니: 흙굴 속에 엎드려 기어 와서 뒤판 구멍으로 얼굴을 내민다 (두발 리그를 dig 웅크림으로).
    poke 0..1(+): 앞으로 내밂, pitch +: 고개 숙임(옛 규약), drop: 눈 높이를 낮춤(m)."""
    h = S.honey
    eye = (H_TUN[0], H_TUN[1] - 0.488 - 0.12 * poke, H_TUN[2] + 0.251 - drop)
    honey_crawl(S, t, eye, 0.0, up=25.0 - pitch, yaw=yaw)
    S.expr(h, {"deadpan": 1.0})


def screw_fly(S, t, k, t0):
    """나사 k: t0-0.5 부터 돌며 빠지고, t0 에 튀어나와 아델 머리에 '틱' → 튕겨 선반으로."""
    E = S.extra
    F = E["fridge_int"]
    hx, hy, hz = F["screw_home"][k]
    ob = E[f"screw_{k}"]
    if t < t0 - 0.5:
        return
    if t < t0:
        u = lin(t, t0 - 0.5, t0)
        S.show(ob, (hx, hy - 0.02 * u, hz), (R(90), 0, t * 40))
        return
    head = (A_HEAD[0] - 0.05 + 0.05 * k, A_HEAD[1] + 0.02 * k, A_HEAD[2] + 0.06)
    u = lin(t, t0, t0 + 0.22)
    if u < 1:
        p = vlerp((hx, hy - 0.02, hz), head, u)
        S.show(ob, (p[0], p[1], p[2] + 0.12 * math.sin(math.pi * u)), (R(90) + u * 9, u * 5, 0))
        return
    # 튕김: 머리 → 선반 (카메라 쪽 앞으로)
    v = lin(t, t0 + 0.22, t0 + 0.6)
    end = (head[0] + 0.06 - 0.12 * k, 0.05 + 0.04 * k, 0.506)
    p = vlerp(head, end, v)
    S.show(ob, (p[0], p[1], p[2] + 0.1 * math.sin(math.pi * v)), (R(90) * (1 - v), v * 8, k), )


# ---------------------------------------------------------------- c15
C15_SCREWS = (2.85, 3.35, 3.85)


def c15_pose(S, t):
    a, h = S.adele, S.honey
    E = S.extra
    honey_base(S)
    n_out = sum(1 for s in C15_SCREWS if t >= s)
    back_o = 0.42 * back(lin(t, 4.3, 4.6))
    fridge_int_set(S, light=1.0, back=back_o, needle=0.05, screws=n_out if t < 4.3 else 3)
    jar_hostage(S)
    # 아델: 꿀단지 끌어안고 "외로워서 아니야. 인질이라서야." → 나사 틱×3, 매번 눈만 위로 → 뒤판 열림에 깜짝
    look = 0.0
    for s in C15_SCREWS:
        look = max(look, back(lin(t, s + 0.2, s + 0.3)) * (1 - ease(lin(t, s + 0.38, s + 0.48))))
    bump = sum(math.exp(-((t - (s + 0.22)) * 18) ** 2) for s in C15_SCREWS)
    if t < 2.6:
        adele_lie_fridge(S, t, hug=1.0 + 0.1 * math.sin(t * 2))
        S.expr(a, {"sleepy": 0.55, "smug": 0.2} if t < 1.3 else {"sleepy": 0.3, "angry": 0.3})
        if t < 1.3:   # 방어적으로 빠르게 → 뒷문장 작게, 꼭 안기
            S.adele_body(roll=R(-8) + R(4) * math.sin(t * 6))
    elif t < 4.3:
        adele_lie_fridge(S, t, look=look, head_pitch=-6 * bump)
        S.expr(a, {"deadpan": 0.7, "wide": 0.4 * look})
    else:
        k = back(lin(t, 4.35, 4.55))
        adele_lie_fridge(S, t, hug=1.0, head_yaw=40 * ease(lin(t, 4.6, 5.0)), head_pitch=-10 * k)
        S.expr(a, {"shock": k * (1 - 0.6 * ease(lin(t, 5.3, 5.8)))} if t < 6.6 else {"angry": 1.0, "shock": 0.2})
        S.adele_body(lift=0.64 + 0.04 * hop(t, 4.35, 0.3, 1.0))
        if t > 6.5:   # 뒤로 들어오지 마! — 머리 번쩍
            kk = back(lin(t, 6.5, 6.7))
            adele_head(S, pitch=-70 - 20 * kk, yaw=40, roll=-25)
            wings(S, 12 + 40 * kk, 30, fwd=0, fwd_r=55 * (1 - kk))
    for k, s in enumerate(C15_SCREWS):
        screw_fly(S, t, k, s)
    # 허니: 뒤판 열리면 흙투성이 얼굴
    if t > 4.3:
        poke = back(lin(t, 4.4, 4.75))
        honey_tunnel(S, t, poke=poke, pitch=8, yaw=-10)
        if 4.75 < t < 5.0:
            S.show(E["dirt"][0], (H_TUN[0] + 0.05, 0.6, 0.62 - 0.5 * (t - 4.75)))
    S.show(E["frozen_brick"], BRICK_F, (0, 0, R(12)))


def c15_cam(S, t):
    if t < 4.3:
        k = ease(lin(t, 0.0, 4.3))
        return C((FX + 0.05 + 0.08 * k, -1.0 + 0.2 * k, 1.0), (FX + 0.06 + 0.06 * k, 0.4, 0.7), 30 + 6 * k)
    return FI_WIDE


# ---------------------------------------------------------------- c16
def c16_pose(S, t):
    a, h = S.adele, S.honey
    E = S.extra
    honey_base(S)
    hot = ease(lin(t, 0.1, 1.1))
    fridge_int_set(S, light=1.0, back=0.42, needle=lerp(0.05, 0.95, hot) + 0.03 * math.sin(t * 17) * hot, screws=3)
    jar_hostage(S)
    adele_lie_fridge(S, t, head_yaw=40)
    S.expr(a, {"angry": 1.0, "shock": 0.3})
    if 1.5 < t < 3.3:
        kk = back(lin(t, 1.5, 1.7))
        adele_head(S, pitch=-85 - 10 * math.sin(t * 9), yaw=45, roll=-25)
        wings(S, 12 + 50 * kk, 30 + 30 * kk, fwd=0, fwd_r=20)
    # 더운 바람 (흙굴 → 냉장고 안으로)
    wind(S, t, origin=(FX + 0.1, 0.6, 0.8), amt=0.5 * hot, dirv=(0.0, -1.0), drop=0.2, length=0.9)
    # 허니: 벽돌 한 입 (1.0~1.25) → 까드득 → 무표정, 왼쪽 눈만 파르르 (3.4~4.1) → 먹으면 돼
    bite = back(lin(t, 1.0, 1.22))
    pull = ease(lin(t, 1.3, 1.6))
    honey_tunnel(S, t, poke=1.0 + 0.35 * bite * (1 - pull), pitch=8 + 20 * bite * (1 - pull), drop=0.1 * bite * (1 - pull))
    br = E["frozen_brick"]
    if t < 1.2:
        S.show(br, BRICK_F, (0, 0, R(12)))
    else:
        S.show(br, (0, -0.215, -0.03), (0, 0, R(90)), parent=h.head, scale=0.85)
        # 씹기 (말 안 할 때)
        if not (4.0 < t < 5.7):
            S.talk_override(h, 0.25 + 0.2 * abs(math.sin(t * 11)) if t < 3.0 else 0.12)
    S.expr(h, {"deadpan": 1.0})
    tw = 0.0
    if 2.9 < t < 4.6:
        tw = (0.55 + 0.45 * math.sin(t * 70)) * ease(lin(t, 2.9, 3.0)) * (1 - ease(lin(t, 4.4, 4.6)))
    honey_eye_twitch(S, tw)


def c16_cam(S, t):
    if t < 1.0:
        return FI_THERM
    k = ease(lin(t, 1.0, 6.0))
    hx, hy, hz = S.world(S.honey.head)
    return C((hx - 0.1, hy - 0.62 + 0.08 * k, hz - 0.02), (hx, hy, hz - 0.04), 38 + 8 * k)


# ---------------------------------------------------------------- c17
def c17_pose(S, t):
    a, h = S.adele, S.honey
    honey_base(S)
    # 모터 그르르… 끅 (0~0.75) → 불 깜빡 → 0.8 완전 암흑
    fl = 1.0 if t < 0.55 else (0.5 + 0.5 * math.sin(t * 60) if t < 0.8 else 0.0)
    fridge_int_set(S, light=fl, back=0.42, needle=0.95, screws=3)
    jar_hostage(S)
    adele_lie_fridge(S, t, head_yaw=70)
    S.expr(a, {"wide": 1.0} if t > 0.8 else {"angry": 0.6, "wide": 0.4})
    blinks = (1.35, 1.75)
    bl = 1.0 if any(b <= t < b + 0.12 for b in blinks) else 0.0
    a._force_blink = bl
    if t > 0.8:
        lights(S, 0.0)
        eye_glow(S, 1.0 - bl)
        if 1.95 < t < 3.75:   # 냉장고도 죽였어! — 눈테가 들썩
            adele_head(S, pitch=-80 + 6 * math.sin(t * 14), yaw=70, roll=-25)
        if t > 4.0:           # 허니 쪽(뒤)으로 눈 흘김
            adele_head(S, pitch=-70, yaw=70 - 35 * ease(lin(t, 4.0, 4.4)), roll=-25)
        if t > 0.8 and bl < 0.5:
            # 감독: 옆으로 누운 머리라 링 하나가 옆면(선)으로 보였다 → 어둠 속이니 두 링을 카메라 정면으로 나란히 (만화 눈)
            from mathutils import Vector
            a.body.rotation_euler = (a._tilt, a._roll, 0)          # 엔진이 포즈 뒤에 적용하는 몸 자세를 미리 반영
            a.body.location.z = a._base_z + a._bob + a._lift
            S.bpy.context.view_layer.update()
            gl = S.extra["eye_glow"]
            cs = [sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector()) / 8 for o in gl]
            m = (cs[0] + cs[1]) / 2
            sc = max(gl[0].matrix_world.to_scale()) * 1.4
            front = min(min((e.matrix_world @ Vector(v)).y for v in e.bound_box) for e in S.adele.eyes)
            # 링을 카메라 쪽으로 35% 당겨(부리에 가려지지 않게) 크기·간격은 그만큼 줄여 화면상 크기 유지
            em = sum((sum((e.matrix_world @ Vector(v) for v in e.bound_box), Vector()) / 8 for e in S.adele.eyes), Vector()) / len(S.adele.eyes)
            cam = Vector((em.x - 0.04, em.y - 0.7, em.z + 0.02))      # = C17_CAM 위치
            f = 0.4
            for k, o in enumerate(gl):
                o.parent = None
                o.rotation_euler = (R(90), 0, 0)      # 링 축 = -Y (카메라 정면)
                o.scale = (sc * (1 - f),) * 3
                p = Vector((m.x + (k - 0.5) * 0.085, front - 0.03, m.z))
                o.location = p + (cam - p) * f
    honey_tunnel(S, t, poke=1.0)
    S.extra["frozen_brick"]  # (어둠 속이라 생략)


def C17_CAM(S, t):
    hx, hy, hz = S.world(S.adele.head)
    # 감독: 암흑 속 눈테 두 개가 프레임 가운데(살짝 위)에 오도록 눈테 중점을 겨눈다
    # (발광 링은 깜빡일 때 숨겨지므로 항상 있는 아델 눈 메시의 bbox 중심을 쓴다 → 카메라가 튀지 않음)
    from mathutils import Vector
    S.bpy.context.view_layer.update()
    ps = []
    for e in S.adele.eyes:
        ps.append(sum((e.matrix_world @ Vector(v) for v in e.bound_box), Vector()) / 8)
    if ps:
        m = sum(ps, Vector()) / len(ps)
        hx, hy, hz = m.x, m.y, m.z
    return C((hx - 0.04, hy - 0.7, hz + 0.02), (hx, hy, hz - 0.06), 38)


# ====================================================================== 세트 H: 지하 복도 (c18~c21)
DOOR = (HX + 0.45, 0.9)      # 아델이 문틈에 엎드리는 자리 (머리 +Y → 문)
H_HIGH = C((HX - 0.1, -1.85, 2.3), (HX - 0.85, 1.0, 1.1), 24)
H_LOW = C((HX + 0.05, -0.35, 0.12), (HX + 0.42, 1.4, 0.16), 26)
H_TWO = C((HX + 0.12, -0.3, 0.55), (HX + 0.16, 1.2, 0.48), 30)   # 감독: 과시 울음이 읽히게 더 가깝게
H_GAP = C((HX + 1.25, 1.05, 0.14), (HX + 0.42, 1.42, 0.1), 34)
H_FACE = C((HX + 0.98, 0.92, 0.2), (HX + 0.45, 1.3, 0.12), 34)


def adele_gap_lie(S, t, flutter=0.0, y=DOOR[1]):
    a = S.adele
    S.place(a, DOOR[0], y, R(180), 0)
    S.adele_body(tilt=R(88), lift=0.13)
    adele_head(S, pitch=-60)
    w = 80 + flutter * 8 * math.sin(t * 31)
    wings(S, w, 80 + flutter * 8 * math.sin(t * 29 + 1))


def hall_fog(S, t, amt=1.0):
    """문 밑 틈에서 바닥을 따라 흘러나오는 냉기."""
    if amt <= 0:
        return
    for i, f in enumerate(S.extra["fog"]):
        ph = ((t * 0.5 + i * 0.25) % 1.0)
        S.show(f, (DOOR[0] + (i - 1.5) * 0.22, 1.5 - 0.9 * ph, 0.05 + 0.04 * ph), (0, 0, R(10) * (i - 1.5)),
               scale=((0.5 + 0.8 * ph) * amt, (0.4 + 0.5 * ph) * amt, 1))


# ---------------------------------------------------------------- c18
RAIL_TOP = (-2.65, 0.9, 2.85)
RAIL_BOT = (-0.85, 0.9, 0.95)
SLOPE = math.atan2(RAIL_TOP[2] - RAIL_BOT[2], RAIL_BOT[0] - RAIL_TOP[0])   # ≈ 46.5°


def c18_pose(S, t):
    honey_base(S)
    a = S.adele
    hall_set(S, gap=1.0)
    hall_fog(S, t, 0.8)
    t_slide0, t_slide1, t_land, t_stop = 0.15, 1.55, 2.15, 2.6
    nx, nz = math.sin(SLOPE), math.cos(SLOPE)
    off = 0.15
    if t < t_slide1:
        u = lin(t, t_slide0, t_slide1) ** 1.7
        px = lerp(RAIL_TOP[0], RAIL_BOT[0], u)
        pz = lerp(RAIL_TOP[2], RAIL_BOT[2], u)
        S.place(a, HX + px + nx * off * 0.0 - 0.3 * math.cos(SLOPE), 0.9, R(90), pz + nz * off + 0.3 * math.sin(SLOPE) - 0.3 * math.sin(SLOPE))
        # 발 쪽 피벗을 난간 위에 두고, 몸축을 경사 따라 앞으로 숙임
        root_x = HX + px - 0.3 * math.cos(SLOPE) + nx * off
        root_z = pz + 0.3 * math.sin(SLOPE) + nz * off
        S.place(a, root_x, 0.9, R(90), root_z)
        S.adele_body(tilt=R(88) + SLOPE, lift=0.0, roll=R(3) * math.sin(t * 25))
        adele_head(S, pitch=-75)
        wings(S, 10, 10)
        S.expr(a, {"smug": 0.5, "wide": 0.3} if t < 0.9 else {"wide": 0.8, "shock": 0.3})
    elif t < t_land:
        # 난간 끝에서 날아올라(기둥 머리 위로) 바닥에 배로 착지
        u = lin(t, t_slide1, t_land)
        x0 = HX + RAIL_BOT[0] - 0.3 * math.cos(SLOPE) + nx * off
        z0 = RAIL_BOT[2] + 0.3 * math.sin(SLOPE) + nz * off
        x1, z1 = HX - 0.05, 0.0
        S.place(a, lerp(x0, x1, u), lerp(0.9, 0.95, u), R(90), lerp(z0, z1, u) + 0.35 * math.sin(math.pi * u))
        S.adele_body(tilt=R(88) + SLOPE * (1 - u) - R(10) * math.sin(math.pi * u), lift=0.13 * u)
        adele_head(S, pitch=-75)
        wings(S, 60 * math.sin(math.pi * u) + 10, 60 * math.sin(math.pi * u) + 10)
        S.expr(a, {"shock": 1.0})
    else:
        # 배로 쭉 미끄러져 문 앞까지 + 문 쪽으로 회전
        u = ease(lin(t, t_land, t_stop))
        x = lerp(HX - 0.05, DOOR[0], u)
        y = lerp(0.95, DOOR[1], u)
        S.place(a, x, y, lerp(R(90), R(180), u), 0)
        S.adele_body(tilt=R(88), lift=0.13 + 0.015 * hop(t, t_land, 0.15, 1.0))
        adele_head(S, pitch=-60)
        if t < 2.9:
            wings(S, 15, 15)
            S.expr(a, {"shock": 0.5})
        else:
            # 문틈 찬바람: 날개 쫙, 깃털 나부낌, 눈 감음 (샴푸 광고)
            sp = ease(lin(t, 2.9, 3.3))
            adele_gap_lie(S, t, flutter=sp)
            S.expr(a, {"sleepy": 1.0, "smug": 0.3})
            a._force_blink = 0.85 * sp if t < 4.9 else 0.85
            adele_head(S, pitch=-60 - 15 * sp, roll=6 * math.sin(t * 2))


def c18_cam(S, t):
    if t < 2.25:
        return H_HIGH
    k = ease(lin(t, 2.9, 5.6))
    return C((HX + 1.35 - 0.1 * k, 0.5 + 0.1 * k, 0.32 - 0.06 * k), (HX + 0.42, 1.28, 0.14), 30 + 6 * k)


# ---------------------------------------------------------------- c19
ADELE_DISP = (HX - 0.08, 1.16)                 # 아델이 일어나 문 왼쪽에 서서 문에 대고 소리치는 자리
T_DISP = face_dir(0.8, -0.6)                   # 문(화면 오른쪽 뒤) 쪽 3/4 — 카메라로 치팅, 고개로 문을 봄
DOOR_PT = (HX + 0.45, 1.55, 0.75)              # 문 (말 거는 대상, 가리키기 목표)


def c19_pose(S, t):
    honey_base(S)
    a = S.adele
    E = S.extra
    hall_set(S, gap=1.0)
    hall_fog(S, t, 0.7)
    peb = E["pebble_bribe"]
    if t < 0.9:
        # Hey! 문 앞에 눕지 마! — 황홀하게 누워 있다가 눈 번쩍
        adele_gap_lie(S, t, flutter=1.0 - ease(lin(t, 0.3, 0.6)))
        k = back(lin(t, 0.35, 0.55))
        S.expr(a, {"sleepy": 1 - k, "wide": k})
        a._force_blink = 0.85 * (1 - k)
    elif t < 1.25:
        # 벌떡: 배를 떼고 두 발로 (문 쪽 그대로), 날개 버둥
        up = ease(lin(t, 0.9, 1.2))
        S.place(a, DOOR[0], DOOR[1] - 0.05 * up, R(180), 0.04 * math.sin(math.pi * up))
        S.adele_body(tilt=R(88) * (1 - up), lift=0.13 * (1 - up))
        HB.adele_pose_flail(a, t, 0.6)
        S.expr(a, {"angry": 0.8, "wide": 0.2})
    elif t < 4.75:
        # 씩씩대며 문 왼쪽으로 물러나 섬 → 허리에 손 → '열어!'(문 가리킴) → '덤벼!'(주먹 쥐듯 날개 앞으로, 깡충) → '꽈아아악!'(과시 울음)
        HB.adele_walk(S, a, (DOOR[0], DOOR[1] - 0.05), ADELE_DISP, 1.25, 2.1, t, turn_to=T_DISP, turn_from=R(180))
        if t > 2.0:
            HB.look_at(a, DOOR_PT, ENV(t, 2.0, 3.85) * 0.7)
        if t < 2.7:
            S.expr(a, {"angry": 0.8, "wide": 0.2})
            if t > 2.0:
                HB.adele_pose_hands_on_hips(a, ENV(t, 2.0, 2.75, fade=0.2, fade_out=0.12))
        elif t < 3.3:
            S.expr(a, {"angry": 1.0})
            HB.adele_pose_point(a, "r", DOOR_PT, back(lin(t, 2.7, 2.9)))
            HB.adele_flip(a, "l", 20, 0)
        elif t < 3.85:
            # 덤벼! — 두 날개 앞으로 들어 '주먹', 깡충깡충
            k = back(lin(t, 3.3, 3.45))
            for s in ("l", "r"):
                HB.adele_flip(a, s, 55 + 10 * math.sin(t * 20 + (0 if s == "l" else 2)), 45, amt=k)
            S.adele_body(lift=hop(t, 3.32, 0.22, 0.05) + hop(t, 3.58, 0.22, 0.05))
            S.expr(a, {"angry": 1.0, "shock": 0.15})
        else:
            # 꽈아아악! — 고개 젖히고 날개 뒤로 활짝 퍼덕 (아델리펭귄 과시 울음)
            k = ease(lin(t, 3.85, 4.0))
            v = 95 + 30 * math.sin(t * 2 * math.pi * 7)
            for s in ("l", "r"):
                HB.adele_flip(a, s, v, -8)
            S.adele_body(tilt=R(-14) * k, lift=hop(t, 3.85, 0.4, 0.08))
            adele_head(S, yaw=0, pitch=-45 * k)
            S.expr(a, {"angry": 1.0, "wide": 0.3})
    elif t < 6.4:
        # 월요일! — 날개 든 채 얼어붙음 → 천천히 카메라로 (테이크)
        S.place(a, ADELE_DISP[0], ADELE_DISP[1], lerp(T_DISP, face_dir(0.25, -1), ease(lin(t, 5.75, 6.2))), 0)
        k = back(lin(t, 4.8, 5.0))
        for s in ("l", "r"):
            HB.adele_flip(a, s, 95 - 30 * k, -8 + 8 * k)
        adele_head(S, pitch=-45 * (1 - k))
        HB.look_at(a, H_TWO.loc, ENV(t, 5.7, None, fade=0.4))
        S.expr(a, {"shock": 0.6 * (1 - ease(lin(t, 5.5, 5.9))), "deadpan": ease(lin(t, 5.5, 5.9)), "angry": 0.3})
    else:
        # 배로 엎드려 문 앞으로 쭉 미끄러져(토보건) 조약돌 뇌물을 문틈으로 쓱 (6.7~7.1) → 정적 → 7.75 튕겨 나와 이마에 딱
        down = ease(lin(t, 6.4, 6.7))
        S.place(a, lerp(ADELE_DISP[0], DOOR[0], down), lerp(ADELE_DISP[1], DOOR[1] - 0.12, down),
                lerp(face_dir(0.25, -1) + 2 * math.pi, R(180), down) if down < 1 else R(180), 0)
        S.adele_body(tilt=R(88) * down, lift=0.13 * down)
        adele_head(S, pitch=-60 * down)
        push = ease(lin(t, 6.7, 7.1))
        wings(S, 25, 25, fwd=0, fwd_r=lerp(20, 85, push))
        S.expr(a, {"smug": 0.8} if t < 7.75 else {"shock": 1.0})
        if t < 7.15:
            if t > 6.6:
                S.show(peb, (DOOR[0] + 0.08, lerp(1.28, 1.66, push), 0.022))
        elif t > 7.75:
            v = lin(t, 7.75, 7.85)
            hit = (DOOR[0] + 0.0, 1.43, 0.2)
            if v < 1:
                S.show(peb, vlerp((DOOR[0] + 0.05, 1.57, 0.022), hit, v))
            else:
                w = lin(t, 7.85, 8.3)
                p = vlerp(hit, (DOOR[0] - 0.3, 1.05, 0.02), w)
                S.show(peb, (p[0], p[1], p[2] + 0.15 * math.sin(math.pi * w)), (w * 9, w * 4, 0))
            rec = back(lin(t, 7.82, 7.95)) * (1 - ease(lin(t, 8.3, 8.8)))
            adele_head(S, pitch=-60 - 40 * rec, roll=8 * rec)
            if rec > 0.2:
                a._force_blink = 1.0 if t < 7.95 else None


def c19_cam(S, t):
    if t < 6.5:
        return H_TWO
    return H_GAP


# ---------------------------------------------------------------- c20
def c20_pose(S, t):
    honey_base(S)
    a = S.adele
    H = S.extra["hall"]
    gapk = 1.0 if t < 4.3 else (0.0 if t < 4.45 else 0.35)
    hall_set(S, gap=gapk)
    hall_fog(S, t, 0.7 * gapk)
    # 바닥 진동: 불룩한 물결이 카메라 앞 → 아델 밑 → 문 아래로 (0.2~2.4)
    u = lin(t, 0.2, 2.4)
    by = lerp(-0.1, 1.62, u)
    if 0 < u < 1:
        S.show(H["bulge"], (DOOR[0] + 0.02 * math.sin(t * 40), by, -0.035 + 0.012 * math.sin(t * 50)), scale=(0.24, 0.2, 0.6 * 0.14))
    under = math.exp(-(((by - (DOOR[1] + 0.25)) / 0.35) ** 2)) if 0 < u < 1 else 0.0
    vib = 0.006 * math.sin(t * 70) * (0.3 + under) if t < 2.6 else 0.0
    if t < 4.6:
        adele_gap_lie(S, t, 0.0, y=DOOR[1] - 0.12)
        S.adele_body(tilt=R(88) - R(6) * under, lift=0.13 + 0.05 * under + vib)
        S.expr(a, {"wide": 0.3 + 0.7 * ease(lin(t, 0.6, 1.0)), "shock": 0.5 * under})
        wings(S, 30 + 30 * under, 30 + 30 * under)
        adele_head(S, pitch=-60 + 25 * ease(lin(t, 1.0, 1.4)) * (1 - ease(lin(t, 2.0, 2.4))), yaw=0)
        if t > 4.25:   # 쾅에 움찔
            S.adele_body(lift=0.13 + hop(t, 4.3, 0.2, 0.05))
    else:
        # 쾅·와장창 → 위이잉 뚝 → 정적. 아델 천천히 두 발로 일어나 돌아서서 카메라로 테이크
        k = ease(lin(t, 4.8, 5.3))
        S.place(a, DOOR[0], DOOR[1] - 0.12 - 0.04 * k, lerp(R(180), R(360) - R(12), ease(lin(t, 5.1, 5.6))), 0)
        S.adele_body(tilt=R(88) * (1 - k), lift=0.13 * (1 - k))
        S.expr(a, {"wide": 1.0 - 0.5 * k, "deadpan": 0.5 * k})
        adele_head(S, pitch=-60 * (1 - k))
        for s in ("l", "r"):
            HB.adele_flip(a, s, lerp(25, 14, k), 0)
        HB.look_at(a, C20_CAM.loc, ENV(t, 5.5, None, fade=0.3))


C20_CAM = C((HX + 0.2, -0.75, 0.1), (HX + 0.42, 1.3, 0.16), 30)


# ---------------------------------------------------------------- c21
A_STAND = (HX + 0.62, 0.95)
H_OUT = (HX - 0.04, 0.74)                      # 허니가 구멍에서 나와 한 걸음 앞으로 나선 자리
H21_FACE = face_dir(1.0, -0.22)                # 아델 쪽 옆모습(살짝 카메라로) — 등의 에어컨 배낭이 실루엣으로 읽히게


def sarko_ac_on_honey(S, wob=0.0):
    ac_backpack(S, wob)


def c21_pose(S, t):
    a, h = S.adele, S.honey
    E = S.extra
    honey_base(S)
    fx, fy, _ = E["hall"]["floor_spot"]
    t_b = 0.6
    if t < t_b:
        hall_set(S, bulge=ease(lin(t, 0.0, t_b)) + 0.03 * math.sin(t * 60), gap=0.35)
    else:
        hall_set(S, hole=lin(t, t_b, t_b + 0.6) if t < t_b + 0.6 else True, gap=0.35)
    dirt_spray(S, t, t_b, t_b + 0.45, (fx, fy, 0.02), up=1.0, back_dir=(0.0, -0.6))
    # 허니: 구멍에서 엘리베이터처럼 꼿꼿이 쑥 (0.65~1.5), 등에 사르코 에어컨(배낭) + 코드 → 한 걸음 앞으로 나와 아델 쪽 3/4
    door_look = (DOOR[0], 1.55, 0.6)
    a_head = None
    if t > t_b + 0.05:
        if t < 1.75:
            r = back(lin(t, t_b + 0.05, t_b + 0.9))
            S.place(h, fx, fy, H21_FACE, lerp(-0.62, 0.0, r))
            HB.arm(h, "l", 0, 12, 15); HB.arm(h, "r", 0, 12, 15)
        else:
            HB.walk(S, h, (fx, fy), H_OUT, 1.75, 2.45, t, turn_to=H21_FACE)
        ac_backpack(S, wob=R(5) * math.sin(t * 9) * (1 - ease(lin(t, 1.2, 1.8))))
        S.expr(h, {"deadpan": 1.0})
        a_head = (A_STAND[0] + 0.12, A_STAND[1], 0.52)
        if t > 2.45:
            HB.look_at(h, a_head, ENV(t, 2.45, 5.0, fade_out=0.3))
        # 밑에 있었어. — 발 앞의 구멍을 턱/발로 가리킴
        HB.point(h, "r", None, ENV(t, 3.45, 4.7, fade=0.2), local_dir=(0.55, -0.45, -1.0), look=False)
        if 3.45 < t < 4.8:
            h.neck.rotation_euler.x += R(10) * ENV(t, 3.45, 4.7)
        # Hey!! 내 에어컨!! (문 뒤) → 고개만 문 쪽, 팔짱 → 월요일. (문에 대고) → 카메라
        HB.look_at(h, door_look, ENV(t, 5.2, 9.0, fade=0.3))
        HB.arms_crossed(h, ENV(t, 5.6, None, fade=0.35))
        HB.look_at(h, C21_CAM.loc, ENV(t, 9.0, None, fade=0.3))
    # 아델: 서 있다가 불룩 → 내려다봄 → 터지자 펄쩍 뒤로 허둥 → 그거 어디서 났어?!(에어컨 가리킴) → 허리에 손
    #       → 사르코 비명엔 문 쪽 → 월요일 → 카메라 테이크
    jump = back(lin(t, t_b, t_b + 0.3))
    ax = lerp(A_STAND[0], A_STAND[0] + 0.12, jump)
    look_h = face_dir(fx - ax, fy - 0.15 - A_STAND[1])
    tdoor = face_dir(DOOR[0] - ax, 1.55 - A_STAND[1])
    tr = look_h
    tr = lerp(tr, tdoor, 0.45 * ease(lin(t, 5.0, 5.3)) * (1 - ease(lin(t, 7.6, 7.9))))   # 몸은 반만, 고개로 문을 봄
    tr = lerp(tr, face_dir(-0.2, -1.0), ease(lin(t, 9.6, 9.95)))
    S.place(a, ax, A_STAND[1], tr, hop(t, t_b, 0.35, 0.12))
    ac_pt = (fx + 0.02, fy + 0.1, 0.4) if t < 1.75 else (H_OUT[0] + 0.05, H_OUT[1] + 0.12, 0.42)
    if t < t_b:
        S.expr(a, {"wide": ease(lin(t, 0.1, 0.4))})
        adele_head(S, pitch=30 * ease(lin(t, 0.1, 0.4)))
        wings(S, 20, 20)
    elif t < 1.5:
        HB.adele_pose_flail(a, t, 1.0)
        S.expr(a, {"shock": 1.0})
    elif t < 3.3:
        S.expr(a, {"angry": 0.8, "shock": 0.3})
        HB.adele_pose_point(a, "l", ac_pt, back(lin(t, 1.5, 1.7)))
        HB.adele_flip(a, "r", 30, 10)
    elif t < 4.9:
        S.expr(a, {"angry": 0.6, "deadpan": 0.4})
        HB.adele_pose_hands_on_hips(a, ENV(t, 3.3, 5.0))
        HB.look_at(a, (H_OUT[0], H_OUT[1], 0.55), 0.6)
    elif t < 7.6:
        S.expr(a, {"wide": 0.7, "shock": 0.3})
        for s in ("l", "r"):
            HB.adele_flip(a, s, 45, 15)
        HB.look_at(a, door_look, ENV(t, 5.0, 7.6, fade=0.2))
    else:
        S.expr(a, {"shock": 0.5, "wide": 0.5} if t < 9.6 else {"deadpan": 0.8, "wide": 0.2})
        HB.look_at(a, (H_OUT[0], H_OUT[1], 0.55), ENV(t, 7.9, 9.6) * 0.8)
        for s in ("l", "r"):
            HB.adele_flip(a, s, 22, 0)


C21_CAM = C((HX + 0.26, -0.6, 0.5), (HX + 0.3, 1.0, 0.36), 28)   # 두발 키(허니+배낭 ~0.75m)에 맞춰 살짝 뒤로


# ====================================================================== c22 거실: 새 친구
AC22_CAM = C((-0.62, 0.92, 1.02), (-1.16, 2.15, 0.92), 28)   # 감독: 소파 위 아델이 왼쪽 끝에 잘림 → 왼쪽으로
HUG_CAM = C((-0.3, 1.75, 0.98), (-1.0, 2.1, 0.9), 32)
HOLE_CAM = C((0.5, -2.4, 0.6), (0.92, -1.0, 0.26), 32)
PUSH_D = (HOLE[0] - 0.62, HOLE[1] + 1.18)      # 사르코 에어컨이 밀려 가는 방향 (0.53, 0.23)


def c22_pose(S, t):
    a, h = S.adele, S.honey
    E = S.extra
    honey_base(S)
    maxk = ease(lin(t, 2.75, 2.95))
    apt(S, ac="floor", hole="open", heat=1.0 - 0.6 * maxk, cold=0.6 * maxk, fridge="none")
    ac_new_set(S, dial=maxk, shake_amt=0.003 if t > 2.95 else (0.002 if t < 2.6 else 0.0), t=t)
    if t > 2.95:
        wind(S, t, origin=(-1.0, 2.25, 0.98), amt=0.8, dirv=(0.0, -1.0), drop=0.25, length=1.0)
    if t < 3.6:
        # 사르코의 손 (창 밖 오른쪽에서): 렌치 미친 듯이 → 다이얼 MAX
        hand = E["sarko_hand"]
        wr = E["wrench"]
        if t < 2.5:
            j = math.sin(t * 38)
            S.show(hand, (-0.82 + 0.01 * j, 2.3, 1.24), (R(15) * j, R(70), R(-90)), scale=1.3)
            S.show(wr, (-0.86, 2.2, 1.17 + 0.01 * j), (R(90), R(35) * j, R(160)), scale=1.2)
        else:
            u = ease(lin(t, 2.5, 2.75))
            S.show(hand, (lerp(-0.82, -0.75, u), lerp(2.3, 2.22, u), lerp(1.24, 1.12, u)),
                   (R(-60) * maxk, R(70), R(-90)), scale=1.3)
            if t > 3.1:
                S.show(hand, (-0.75, lerp(2.22, 2.6, ease(lin(t, 3.1, 3.5))), 1.12 + 0.3 * ease(lin(t, 3.1, 3.5))),
                       (0, R(70), R(-90)), scale=1.3)
        # 아델: 소파 위에 서서 에어컨 쪽을 보며 발 동동 (헐떡) → MAX 찬바람에 날개 활짝, 눈 감고 황홀
        S.place(a, -1.3, 1.9, face_dir(0.6, -0.5), COUCH_Z)
        ac_pt = (-1.0, 2.45, 0.98)
        if t < 2.95:
            S.expr(a, {"wide": 0.6, "angry": 0.2})
            HB.adele_step(S, a, t * 2 * math.pi * 2.6, 0.6, 0.0, flips=False)
            HB.adele_pose_hands_on_hips(a, 1.0)
            pant(S, t, [], 0.5)
            HB.look_at(a, ac_pt, 0.85)
        else:
            b = back(lin(t, 2.95, 3.15))
            S.expr(a, {"sleepy": 1.0})
            a._force_blink = 0.9
            for s, ph in (("l", 0.0), ("r", 1.0)):
                HB.adele_flip(a, s, 70 + 25 * b + 6 * math.sin(t * 33 + ph), -10)
            S.adele_body(tilt=R(-12) * b)
            adele_head(S, pitch=-20 * b)
    elif t < 6.0:
        # 부엌: 허니가 사르코 에어컨을 두 손으로 밀어 바닥 구멍에 툭 (3.75~4.3) → 아래에서 쿵 + Hey!
        #       → 구멍을 내려다봄 → 카메라로 무표정 (손 털기)
        ac = E["ac_sarko"]["root"]
        p = ease(lin(t, 3.75, 4.25))
        ax = lerp(0.62, HOLE[0], p)
        ay = lerp(-1.18, HOLE[1], p)
        if t < 4.25:
            S.show(ac, (ax, ay, 0.0), (0, 0, R(90)), scale=AC_S)
        else:
            f = lin(t, 4.25, 4.55)
            S.show(ac, (HOLE[0] + 0.05 * f, HOLE[1], -0.9 * f * f), (0, R(70) * f, R(90)), scale=AC_S)
        dl = math.hypot(*PUSH_D)
        ux, uy = PUSH_D[0] / dl, PUSH_D[1] / dl
        back_off = 0.36                                  # 에어컨 중심 → 허니 발 (에어컨 반폭 + 팔 길이)
        h0 = (0.62 - ux * back_off, -1.18 - uy * back_off)
        h1 = (HOLE[0] - ux * (back_off + 0.06), HOLE[1] - uy * (back_off + 0.06))
        turn_push = face_dir(ux, uy)
        HB.walk(S, h, h0, h1, 3.72, 4.3, t, turn_to=face_dir(0.25, -1.0), rate=2.2)
        if t < 4.3:
            h.root.rotation_euler.z = turn_push
        lean = ENV(t, 3.62, 4.35, fade=0.12, fade_out=0.2)
        HB.lean(h, lean, 24)
        if t < 4.35:
            for s, dx in (("l", -0.1), ("r", 0.1)):
                wp = (ax - ux * 0.17 + uy * dx, ay - uy * 0.17 - ux * dx, 0.14)
                HB.reach(h, s, hips_pt(h, wp), pole=(0.8, 0.6, -0.3), amt=lean)
        S.expr(h, {"deadpan": 1.0})
        # 구멍 내려다보기 (4.45~5.4) → 카메라 (5.4~)
        dn = ENV(t, 4.45, 5.45, fade=0.25, fade_out=0.2)
        HB.lean(h, dn, 14)
        HB.look_at(h, (HOLE[0], HOLE[1], 0.0), dn)
        HB.look_at(h, HOLE_CAM.loc, ENV(t, 5.45, None, fade=0.25))
        if t > 5.55:   # 손 털기
            k = ENV(t, 5.55, None, fade=0.15)
            c = math.sin(t * 2 * math.pi * 3.5)
            HB.reach(h, "l", (-0.035 - 0.02 * c, -0.15, 0.13), pole=(1.0, 0.6, -0.5), amt=k)
            HB.reach(h, "r", (0.035 + 0.02 * c, -0.15, 0.13), pole=(1.0, 0.6, -0.5), amt=k)
        if t > 4.6:
            S.show(E["dirt"][1], (HOLE[0], HOLE[1], 0.02 + 0.25 * hop(t, 4.62, 0.4, 1.0)))
            S.show(E["dirt"][2], (HOLE[0] + 0.08, HOLE[1] - 0.05, 0.02 + 0.18 * hop(t, 4.62, 0.35, 1.0)))
    else:
        # 아델이 새 에어컨을 날개로 꼭 끌어안음 — 새 친구야.
        adele_at_ac(S, t, lean=0.75)
        hug = back(lin(t, 6.0, 6.3))
        wings(S, 25, 25, fwd=78 * hug, fwd_r=78 * hug)
        S.expr(a, {"sleepy": 0.8, "smug": 0.3})
        a._force_blink = 0.8
        adele_head(S, pitch=-14, roll=-14 * ease(lin(t, 6.3, 6.8)))
        S.adele_body(roll=R(3) * math.sin(t * 2.5))


def c22_cam(S, t):
    if t < 3.6:
        return AC22_CAM
    if t < 6.0:
        return HOLE_CAM
    return HUG_CAM


# ====================================================================== 태그 (다음 날 아침, 얼어붙은 거실)
NEST = (1.15, 0.85)
H_TAG = (0.62, 0.5)


def frost_floor(S):
    """감독 추가: 태그의 '하얗게 얼어붙은 거실' — 마루 위 반투명 서리판 (바닥 구멍 자리는 뚫어 둠)."""
    def make():
        import bpy, bmesh
        bm = bmesh.new()
        n, x0, x1, y0, y1 = 44, -2.55, 2.55, -2.45, 2.5
        vs = [[bm.verts.new((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, 0.0)) for j in range(n + 1)] for i in range(n + 1)]
        for i in range(n):
            for j in range(n):
                cx = x0 + (x1 - x0) * (i + 0.5) / n
                cy = y0 + (y1 - y0) * (j + 0.5) / n
                if (cx - HOLE[0]) ** 2 + (cy - HOLE[1]) ** 2 < 0.36 ** 2:
                    continue
                bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
        me = bpy.data.meshes.new("ep4_frost_floor")
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new("ep4_frost_floor", me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(_pm("ep4_frost_floor", (0.9, 0.95, 1.0), 0.18, alpha=0.62))
        return _reg(S, "frost_floor", ob)
    S.show(lazy(S, "frost_floor", make), (0, 0, 0.004))


def tag_room(S, t):
    apt(S, ac="none", hole="open", heat=0.0, cold=1.0, frost=1.0, fridge="none", butter=0.15, therm=38 + 0.3 * math.sin(t * 9))
    frost_floor(S)
    ac_new_set(S, dial=1.0, shake_amt=0.0015, t=t)
    wind(S, t, origin=(-1.0, 2.25, 0.98), amt=0.6, dirv=(0.0, -1.0), drop=0.3, length=1.2)


def ice_nest(S, n=8, placing=None):
    E = S.extra
    pile = S.prop("pebble_pile", key="pile", n=26, center=(0, 0, 0), radius=0.13, seed=4)
    S.show(pile, (NEST[0], NEST[1], 0.0))
    for i in range(n):
        ang = i * 2 * math.pi / 8 + 0.3
        S.show(E["ice"][i], (NEST[0] + 0.2 * math.cos(ang), NEST[1] + 0.17 * math.sin(ang), 0.036), (0, 0, ang), scale=1.6)


def honey_blanket(S, frost=False):
    honey_cape(S, frost)


C23_CAM = C((0.8, -1.2, 0.62), (0.9, 0.7, 0.32), 30)
A23_TO = (0.98, 0.78)                     # 아델이 둥지에서 허니 쪽으로 걸어와 서는 자리
H23_FACE = face_dir(0.45, -1.0)


def c23_pose(S, t):
    a, h = S.adele, S.honey
    E = S.extra
    honey_base(S)
    tag_room(S, t)
    # 아델: 마지막 각얼음을 둥지에 탁 (0.0~0.45) → 안 녹는다! 기쁨에 깡충 + 파닥 → 허니 쪽으로 걸어옴 → '춥지? 춥다고 해 봐.'
    ice_nest(S, 7)
    last = E["ice"][7]
    ang = 7 * 2 * math.pi / 8 + 0.3
    dst = (NEST[0] + 0.2 * math.cos(ang), NEST[1] + 0.17 * math.sin(ang), 0.036)
    ax, ay = NEST[0] + 0.05, NEST[1] + 0.3
    h_head = (H_TAG[0], H_TAG[1], 0.5)
    if t < 0.45:
        S.place(a, ax, ay, face_dir(-0.35, -1.0), 0)
        u = ease(lin(t, 0.0, 0.4))
        S.adele_body(tilt=R(40) * u)
        wings(S, 20, 20, fwd=0, fwd_r=60)
        S.show(last, (0.0, -0.03, -0.2), (R(20), 0, 0), parent=a.flip_r, scale=1.6) if u < 0.95 else S.show(last, dst, (0, 0, ang), scale=1.6)
        S.expr(a, {"smug": 0.5})
    else:
        S.show(last, dst, (0, 0, ang), scale=1.6)
        if t < 2.4:
            S.place(a, ax, ay, face_dir(-0.35, -1.0), 0)
            k = back(lin(t, 0.45, 0.65))
            S.adele_body(tilt=R(40) * (1 - k))
            if t > 0.6:
                v = 95 + 40 * math.sin(t * 2 * math.pi * 6)
                for s in ("l", "r"):
                    HB.adele_flip(a, s, v, 10)
            else:
                wings(S, 40, 40)
            S.adele_body(lift=hop(t, 0.7, 0.3, 0.07) + hop(t, 1.1, 0.3, 0.07) + hop(t, 1.5, 0.3, 0.07))
            S.expr(a, {"wide": 0.5, "smug": 0.5})
            adele_head(S, pitch=-15)
        else:
            # 둥지 앞 → 허니 앞까지 뒤뚱뒤뚱 (2.5~3.5) → 팅! 팅! 구경 → 5.2 몸을 기울여 놀리듯, 허리에 손
            HB.adele_walk(S, a, (ax, ay), A23_TO, 2.5, 3.5, t, turn_to=face_dir(-0.75, -0.6),
                          turn_from=face_dir(-0.35, -1.0))
            HB.look_at(a, h_head, ENV(t, 3.5, None) * 0.7)
            S.expr(a, {"smug": 0.4, "wide": 0.2})
            if t > 5.0:
                k = ease(lin(t, 5.0, 5.5))
                HB.adele_pose_hands_on_hips(a, k)
                S.adele_body(tilt=R(16) * k, roll=R(8) * k)
                adele_head(S, roll=12 * k, yaw=-15 * k, pitch=0)
                S.expr(a, {"smug": 1.0})
    # 허니: 담요(망토) 두르고 떨며 서 있다가 → 털썩 엎드려 굴 파려다 발톱이 팅! (3.3) 팅! (4.0) → 일어나 바닥을 내려다봄
    S.place(h, H_TAG[0], H_TAG[1], H23_FACE, 0)
    honey_blanket(S)
    S.expr(h, {"deadpan": 1.0})
    h.root.location.x += 0.003 * math.sin(t * 47)
    HB.arms_crossed(h, ENV(t, 0.0, 2.55, fade=0.01, fade_out=0.25))
    HB.look_at(h, (NEST[0], NEST[1], 0.3), ENV(t, 0.0, 2.6, fade=0.01) * 0.7)
    tings = (3.3, 4.0)
    dg = ENV(t, 2.55, 4.55, fade=0.3, fade_out=0.35)
    if dg > 0:
        HB.dig(h, dg, 0.13)
        h.neck.rotation_euler.x -= R(10) * dg
        for k, tg in enumerate(tings):
            if tg - 0.45 < t < tg + 0.5:
                wind_up = ease(lin(t, tg - 0.35, tg - 0.05)) * (t < tg)
                rec = back(lin(t, tg, tg + 0.12)) * (1 - ease(lin(t, tg + 0.2, tg + 0.45)))
                HB.reach(h, "r", root_pt(h, (0.1, -0.34 + 0.03 * wind_up, 0.035 + 0.17 * wind_up + 0.05 * rec)),
                         pole=(0.5, 1.0, 0.0), amt=dg)
                h.hips.rotation_euler.x -= R(8) * rec
                h.root.location.z += 0.012 * rec
                if t > tg:
                    for j in range(3):
                        v = lin(t, tg, tg + 0.35)
                        bx, by = H_TAG[0] + 0.14, H_TAG[1] - 0.3
                        S.show(E["ice"][j], (bx - 0.05 + 0.05 * j + 0.15 * v * (j - 1), by - 0.1 * v,
                                             0.02 + 0.2 * math.sin(math.pi * v)), (v * 9, 0, j), scale=0.25)
        S.show(E["big_claws"]["root"], (0, -0.01, -0.035), (R(90), 0, 0), parent=h.hand_r)
        claws_set(S, 1.0)
    if t > 4.4:
        HB.lean(h, ENV(t, 4.6, None), 10)
        HB.head(h, turn=-5, up=-30 * ease(lin(t, 4.6, 5.2)))


# ---------------------------------------------------------------- c24
def c24_pose(S, t):
    a, h = S.adele, S.honey
    honey_base(S)
    tag_room(S, t)
    S.place(h, H_TAG[0], H_TAG[1], face_dir(0.3, -1.0), 0)
    honey_blanket(S, frost=True)
    HB.arms_crossed(h, 1.0)
    S.expr(h, {"deadpan": 1.0, "sleepy": 0.1})
    sh = 0.004 * math.sin(t * 47) * (0.4 + 0.6 * ease(lin(t, 1.6, 2.2)))
    h.root.location.x += sh
    HB.head(h, up=-30 + 30 * ease(lin(t, 0.0, 0.6)), roll=1.5 * math.sin(t * 40))
    h._force_blink = 1.0 if 1.4 < t < 1.52 else 0.0


def c24_cam(S, t):
    k = ease(lin(t, 0.0, 5.7))
    hx, hy, hz = S.world(S.honey.head)
    return C((hx + 0.12 - 0.04 * k, hy - 0.75 + 0.15 * k, hz + 0.04), (hx, hy, hz - 0.03), 45 + 15 * k)


# ---------------------------------------------------------------- c25
H25 = (0.6, -0.78)
A25 = (1.0, -0.3)
H25_GRAB = (0.86, -0.88)                      # 래리 앞까지 다가가 히터를 낚아채는 자리
T_FREEZE = 11.55
C25_CAM = C((0.74, -2.35, 0.62), (0.84, -0.72, 0.34), 30)   # 감독: 래리 등장이 프레임 가장자리에서 잘리지 않게


def c25_pose(S, t):
    l, a, h = S.larry, S.adele, S.honey
    E = S.extra
    honey_base(S)
    tf = min(t, T_FREEZE)
    tag_room(S, tf)
    # 래리: 굴에서 쑥 (0.2~1.1) — 목도리 + 히터를 안고, 박수 받는 동안 인사
    r = back(lin(tf, 0.2, 1.1))
    l_turn = face_dir(-0.3, -1.0)
    l_turn = lerp(l_turn, face_dir(-0.9, 0.1), ease(lin(tf, 3.9, 4.2)) * (1 - ease(lin(tf, 4.9, 5.2))))
    l_turn = lerp(l_turn, face_dir(-0.6, 0.7), ease(lin(tf, 7.4, 7.7)))
    l_turn = lerp(l_turn, face_dir(-0.1, -1.0), ease(lin(tf, 9.0, 9.3)))
    S.place(l, HOLE[0], HOLE[1], l_turn, lerp(-0.75, -0.2, r))
    S.L.larry_pose(l, "upright")
    S.show(E["scarf"], (0, 0, 0), parent=l.neck)
    handover = 4.2
    if tf < handover:
        S.show(E["heater"], (0.0, -0.17, 0.28), (0, 0, 0), parent=l.root, scale=0.8)
        k = back(lin(tf, 1.2, 1.5))
        l.arm_l.rotation_euler.x -= R(35) * k
        l.arm_r.rotation_euler.x -= R(35) * k
        if 1.3 < tf < 3.9:
            l.arm_r.rotation_euler.y += R(25) * math.sin(tf * 11)
        if not (1.4 < tf < 3.85):
            S.talk_override(l, 0.12 * abs(math.sin(tf * 40)))
    else:
        # 빈손 → 멍 → 밑에 있었어 (허니 흉내, 무표정) → Hey!! 에 굴 아래로
        k = 1 - ease(lin(tf, 4.3, 4.8))
        l.arm_l.rotation_euler.x -= R(35) * k
        l.arm_r.rotation_euler.x -= R(35) * k
        if not (9.1 < tf < 10.7):
            S.talk_override(l, 0.1 * abs(math.sin(tf * 40)))
        if tf > 10.9:
            l.neck.rotation_euler.x += R(30) * ease(lin(tf, 10.9, 11.2))
    # 허니: 담요(망토), 래리 쪽 → 성큼 다가가 (3.55~4.0) 히터 낚아채 (4.05~4.3) → 뒤로 물러나 (4.35~4.95) 가슴에 꼭 끌어안음
    tH = face_dir(HOLE[0] - H25[0], HOLE[1] - H25[1])
    if tf < 4.3:
        HB.walk(S, h, H25, H25_GRAB, 3.55, 4.0, tf, turn_to=tH)
        HB.look_at(h, (HOLE[0], HOLE[1], 0.45), ENV(tf, 0.4, None) * 0.8)
        g = ENV(tf, 3.85, None, fade=0.2)
        if g > 0:
            from mathutils import Vector
            hm = HB.world_matrix(E["heater"])
            for s, dx in (("l", -0.115), ("r", 0.115)):
                HB.reach(h, s, hips_pt(h, hm @ Vector((dx, 0.0, 0.13))), pole=(0.8, 0.5, -0.4), amt=g)
        HB.arms_crossed(h, ENV(tf, 0.0, 3.5, fade=0.01, fade_out=0.25))
    else:
        HB.walk(S, h, H25_GRAB, H25, 4.35, 4.95, tf, turn_to=face_dir(0.15, -1.0), turn_from=tH)
        if tf < 4.95:
            h.root.rotation_euler.z = lerp(tH, face_dir(0.15, -1.0), ease(lin(tf, 4.35, 4.9)))
        # 히터: 가슴 앞에 붙이고 두 팔로 감싸 안음, 살살 흔들
        sway = R(4) * math.sin(tf * 2.2) * ease(lin(tf, 5.0, 5.5))
        S.show(E["heater"], (0.0, -0.2, -0.2), (0, 0, sway), parent=h.chest, scale=0.8)
        HB.reach(h, "l", (0.03, -0.24, 0.2), pole=(1.0, 0.3, -0.4))
        HB.reach(h, "r", (-0.03, -0.23, 0.24), pole=(1.0, 0.3, -0.4))
        h.root.rotation_euler.y += sway * 0.6
        HB.head(h, turn=-8, up=-8, roll=-8 * ease(lin(tf, 5.0, 5.5)))
    honey_blanket(S, frost=True)
    S.expr(h, {"deadpan": 1.0} if tf < 5.0 else {"sleepy": 0.55, "smug": 0.35})
    # 아델: 래리 등장에 홱 → 그거 어디서 났어? (래리에게 날개로 히터 가리킴) → 허리에 손 → Hey!! 에 구멍 내려다봄
    a_turn = face_dir(HOLE[0] - A25[0], HOLE[1] - A25[1] - 0.25)
    S.place(a, A25[0], A25[1], a_turn, 0)
    larry_head = (HOLE[0], HOLE[1], 0.35)
    HB.look_at(a, larry_head, 0.8)
    if tf < 7.3:
        k = back(lin(tf, 0.5, 0.75))
        S.expr(a, {"shock": 0.8 * k} if tf < 4.1 else {"deadpan": 0.6, "angry": 0.3})
        if tf < 1.6:
            HB.adele_pose_flail(a, tf, 0.8 * k)
        else:
            HB.adele_pose_arms_crossed(a, ENV(tf, 1.6, 7.2))
        if tf > 4.1:
            HB.look_at(a, (H25[0], H25[1], 0.5), ENV(tf, 4.3, 7.0, fade=0.3))
    else:
        S.expr(a, {"angry": 0.5, "wide": 0.4})
        HB.adele_pose_point(a, "r", larry_head, ENV(tf, 7.35, 9.0, fade=0.15))
        HB.adele_pose_hands_on_hips(a, ENV(tf, 9.0, 10.9))
    if tf > 10.9:
        dn = ease(lin(tf, 10.9, 11.2))
        HB.look_at(a, (HOLE[0], HOLE[1], -0.3), dn)
        for s in ("l", "r"):
            HB.adele_flip(a, s, 60, 10, amt=dn)
        S.expr(a, {"wide": 1.0})
        HB.look_at(h, (HOLE[0], HOLE[1], -0.3), dn)
    if t >= T_FREEZE:
        for r_ in (a, h):
            r_._force_blink = 0.0


# ====================================================================== 타이밍 압축 (포즈는 원래 시간축으로 작성, 컷은 줄인 시간축)
def warp(t, knots):
    """knots = [(new_t, old_t), ...] 구간 선형: 새 컷 시간 → 포즈 작성 시간."""
    for (n0, o0), (n1, o1) in zip(knots, knots[1:]):
        if t <= n1:
            return lerp(o0, o1, lin(t, n0, n1))
    n0, o0 = knots[-1]
    return o0 + (t - n0)


K21 = [(0, 0), (1.5, 1.6), (3.3, 3.45), (5.15, 5.35), (7.85, 8.15), (9.7, 10.1)]
K25 = [(0, 0), (3.85, 3.85), (4.85, 5.15), (6.85, 7.45), (8.6, 9.15), (10.3, 10.85), (11.0, 11.55)]


def c21_w(S, t):
    c21_pose(S, warp(t, K21))


def c25_w(S, t):
    c25_pose(S, warp(t, K25))


# ====================================================================== 컷 리스트
CUTS = [
    Cut("c15", 8.45, c15_pose, c15_cam,
        lines=[L(36, 0.55), L(37, 4.85), L(38, 6.9)],
        cues=[(2.9, "laugh", 1.3), (8.2, "laugh", 1.8)],
        sfx=[(0.0, "freezer_hum", 8.45), (2.85, "peck"), (3.35, "peck"), (3.85, "peck"), (4.3, "metal_slide"), (4.35, "creak")],
        music=[(0.0, "sad_cue")],
        note="냉장고 안: 꿀단지 끌어안음 '외로워서 아니야' → 나사 틱틱틱 → 뒤판 열리고 흙투성이 허니 '꿀 가지러 왔어' / '뒤로 들어오지 마!'"),
    Cut("c16", 6.0, c16_pose, c16_cam,
        lines=[L(39, 1.45), L(40, 4.15)],
        cues=[(5.75, "laugh", 1.8)],
        sfx=[(0.05, "whoosh"), (1.05, "chew", 1.6), (1.08, "wood_crack")],
        note="더운 바람, 바늘 쭉 → 언 꿀 벽돌 까드득, 왼쪽 눈 파르르 / '닫아! 남극 샌다고!' '먹으면 돼.'"),
    Cut("c17", 6.7, c17_pose, C17_CAM,
        lines=[L(41, 2.0), L(42, 4.15)],
        cues=[(6.55, "laugh", 2.0)],
        sfx=[(0.0, "freezer_hum", 0.6), (0.55, "ac_die")],
        note="모터 '그르르… 끅' → 암흑, 흰 눈테만 둥둥 깜빡깜빡 / '냉장고도 죽였어!' '이건 진짜 내가 아니야.'"),
    Cut("c18", 5.75, c18_pose, c18_cam,
        lines=[L(43, 3.6)],
        cues=[(5.55, "laugh", 0.9)],
        sfx=[(0.15, "slide_down"), (1.6, "whoosh"), (2.15, "thud"), (2.2, "slide_down")],
        music=[(0.0, "tension_cue")],
        note="계단 난간 배로 미끄럼 → 착지, 문틈 냉기에 날개 쫙 '……여기가 남극이었어.'"),
    Cut("c19", 8.4, c19_pose, c19_cam,
        lines=[L(44, 0.15), L(45, 2.7), L(46, 4.75)],
        cues=[(8.0, "laugh", 1.9)],
        sfx=[(0.0, "ac_hum", 8.4), (3.85, "squawk"), (3.85, "flap"), (6.75, "slide_down"), (7.78, "peck"), (7.8, "stamp")],
        note="Hey! 눕지 마 → 과시 울음 '열어! 덤벼! 꽈아아악!' → '월요일!' → 조약돌 뇌물 → 튕겨 나와 이마에 딱"),
    Cut("c20", 5.8, c20_pose, C20_CAM,
        lines=[L(47, 1.4)],
        cues=[(5.0, "big_laugh", 2.4)],
        sfx=[(0.0, "ac_hum", 4.35), (0.1, "dryer_tumble", 2.4), (4.25, "bricks"), (4.3, "wood_crack"), (4.35, "ac_die")],
        note="로우앵글: 바닥 진동이 아델 밑을 지나 문 아래로 → '뭐야, 바닥이… 으악! 오소리!!' → 쾅 와장창, 위이잉 뚝, 정적"),
    Cut("c21", 9.7, c21_w, C21_CAM,
        lines=[L(48, 1.5), L(49, 3.3), L(50, 5.15), L(51, 7.85)],
        cues=[(9.35, "big_laugh", 2.2), (9.5, "applause", 2.6)],
        sfx=[(0.0, "dryer_tumble", 0.6), (0.6, "bricks"), (0.62, "wood_crack"), (0.65, "squawk"), (0.7, "flap")],
        note="바닥이 불룩 → 터지고 허니 등장(등에 사르코 에어컨+코드) '그거 어디서 났어?!' '밑에 있었어.' 'Hey!! 내 에어컨!!' '월요일.'"),
    Cut("c22", 8.1, c22_pose, c22_cam,
        lines=[L(52, 1.2), L(53, 4.65), L(54, 6.45)],
        cues=[(7.85, "laugh", 1.3)],
        sfx=[(0.0, "scrub", 2.5), (0.0, "metal_slide"), (2.8, "lock_click"), (2.95, "ac_hum", 0.65), (2.95, "whoosh"),
             (3.75, "metal_slide"), (4.3, "whoosh"), (4.6, "box_thud"), (6.0, "ac_hum", 2.1)],
        music=[(7.8, "bumper")],
        note="사르코의 손만: 새 에어컨 조임 → MAX → 허니가 사르코 에어컨을 구멍에 툭 (쿵 'Hey!') → 아델 포옹 '새 친구야.'"),
    Cut("c23", 7.0, c23_pose, C23_CAM,
        lines=[L(55, 0.8), L(56, 5.1)],
        cues=[(2.45, "laugh", 1.5)],
        sfx=[(0.0, "ac_hum", 7.0), (0.4, "pebble_clatter"), (3.3, "lock_click"), (3.31, "peck"), (4.0, "lock_click"),
             (4.01, "peck")],
        note="태그: 꽁꽁 언 거실, 각얼음 둥지 '내 돌이 안 울어!' → 담요 허니 발톱 팅! 팅! → '춥지? 춥다고 해 봐.'"),
    Cut("c24", 5.5, c24_pose, c24_cam,
        lines=[L(57, 2.35)],
        cues=[(4.3, "big_laugh", 2.4), (4.6, "applause", 2.5)],
        sfx=[(0.0, "ac_hum", 5.5)],
        note="허니 CU: 서리 낀 망토 무늬, 콧수염 고드름, 긴 정적 '……상관있어.'"),
    Cut("c25", 12.4, c25_w, C25_CAM,
        lines=[L(58, 1.4), L(59, 4.85), L(60, 6.85), L(61, 8.6), L(62, 10.3)],
        cues=[(0.35, "applause", 2.0), (6.5, "laugh", 1.0), (11.2, "laugh", 2.2),
              (11.5, "applause", 1.8)],
        sfx=[(0.0, "ac_hum", 11.0), (0.25, "wood_crack"), (3.95, "whoosh")],
        music=[(11.0, "tag_outro")],
        note="래리가 목도리+히터 안고 굴에서 '하이! 혹한 특가!' → 허니 히터 낚아채 포옹 '……새 친구야.' → '그거 어디서 났어?' '밑에 있었어.' → 'Hey!!' 정지 화면"),
]
