"""1화 파트 C — 컷 c20 ~ c25 (대본 컷 리스트 19~25행, 대사 l040~l057).

c20   창 옆 벽돌 벽 파기: "창문 바로 옆이잖아!" / "창문은 느려." / 엉덩이만 남기고 벽 속으로, 사르코 "Hey! 소음!"
c21a  비상계단 (구멍 너머 와이드): 래리가 조약돌 둥지에서 꿀 핥다가 — 벽돌 펑, 허니·아델 머리 쏙
      "……노크 좀 하시지?" → 래리 혼자 짝, 짝, 짝 (APPLAUSE)
c21b  "덤벼!!" 돌진 → 엎질러진 꿀 밟고 미끄덩 → 배로 터보건 → 래리 볼링 스트라이크, 조약돌 와르르
      허니는 그 사이로 걸어가 꿀단지를 입에 문다
c21c  누운 래리를 말없이 내려다보는 허니 → "……서비스야."
c22   소파: 래리 병뚜껑 도장 쾅 / "제4조! 래리는 노크할 것!" / "노크가 뭔데?"
c23a  아델 머뭇머뭇 → 제일 반질반질한 돌을 허니 앞에 (안 보고) / "이거 네 돌이야?" / "……이제 아니지."
c23b  아델 클로즈업: 다큐 내레이션 → 천장 노려보며 "누구야 저거!" (끝에 꿀꺽)
c23c  돌아보니 빈자리, 우물우물 / "……먹었어?" / "선물이잖아."
c24a  밤 와이드: 소파의 허니, 안락의자 둥지의 아델. 조용.
c24b  "허니… 자? 펭귄은 붙어 자거든." → 허니가 말없이 끌어당김 → 따뜻 → 뿌우욱
c24c  창틀 화분이 저속촬영처럼 스르륵 시듦
c24d  눈테 최대 "……혼자 잘게." → 배로 쭈욱 퇴장
c25   벽 구멍으로 래리 얼굴 "방향제 있어. 3달러." → 킁, 눈물 → "……5달러."

벽 구멍은 set_apartment.make_wall_hole 로 (이 파트의 첫 컷에서) 뚫는다. 구멍은 이후 계속 남는다.
이 모듈에서 만든 소품(바깥 벽돌, 꿀 웅덩이, 냄새 안개, 시드는 화분, 방향제, 눈물)은 S._props 에 등록해
매 프레임 엔진이 무대 밖으로 치운다.
"""
import math
import random

try:
    import bpy  # noqa: F401
    from mathutils import Vector, Matrix, Euler
except ImportError:
    Vector = Matrix = Euler = None

from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, hop, wobble
import honey_biped as HB
from ep1_cuts import base, cheat_face, reach_world, sit_legs, hug_jar, HONEY_SEAT, beat

R = math.radians

# ---------------------------------------------------------------- 자리
BACK_Y = 2.5
WALL_OUT = 2.8
FE_TOP = 0.126              # 비상계단 슬랫 윗면
HOLE_X, HOLE_Z = 0.22, 0.26  # 구멍 중심 (소파 팔걸이와 산세베리아 사이)
COUCH_Z = 0.47
TABLE_Z = 0.43
NEST_FE = (1.72, 3.2)       # 비상계단 위 래리의 장물 둥지 (구멍에서 약 1.5 m)
PUDDLE = (0.6, 3.05)        # 엎질러진 꿀
LARRY_DOWN_FEET = (2.12, 3.56)  # 스트라이크 후 발라당 (발 위치; 몸은 벽 쪽 -y 로 누움, 머리 y≈3.1)
HONEY_JAR_SPOT = (1.12, 3.0)   # 날아간 꿀단지가 떨어진 곳 (벽 쪽 — 허니가 카메라에서 떨어진 자리에서 줍게)
STAMP_SPOT = (-0.745, 0.885)   # 계약서 위 공증 자리 (월드)


# ================================================================ 공통 도구
def _V(p):
    return Vector(p)


def _reg(S, key, ob):
    S._props[key] = ob
    ob.location = S.OFF
    return ob


def _mat(name, color, rough=0.5, alpha=None, emit=None, trans=0.0, ior=1.45, coat=0.0):
    import bpy
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if trans:
        b.inputs["Transmission Weight"].default_value = trans
        b.inputs["IOR"].default_value = ior
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    return m


def fill_light(S, loc, target, energy=60.0, size=1.2, color=(1.0, 0.95, 0.88), key="c_fill"):
    """이 파트 전용 보조 면광 (매 프레임 무대 밖으로 치워지므로 쓰는 컷에서 매번 호출)."""
    if key not in S._props:
        import bpy
        d = bpy.data.lights.new(key, "AREA")
        d.shape = "DISK"
        o = bpy.data.objects.new(key, d)
        bpy.context.scene.collection.objects.link(o)
        _reg(S, key, o)
    o = S._props[key]
    o.data.energy = energy
    o.data.size = size
    o.data.color = color
    o.location = loc
    o.rotation_euler = (_V(target) - _V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def adele_flips(a, l, r, fwd_l=0.0, fwd_r=0.0, tw_l=None, tw_r=None):
    """지느러미 각도(도): l/r + 옆으로 들어 올림, fwd + = 뒤로 젖힘 (예전 규약 유지; HB.adele_flip 은 + = 앞)."""
    HB.adele_flip(a, "l", up=l, fwd=-fwd_l, twist=tw_l)
    HB.adele_flip(a, "r", up=r, fwd=-fwd_r, twist=tw_r)


def adele_puff(S, amt, jit=0.0):
    a = S.adele
    sx = 1 + 0.8 * amt + jit
    a.body.scale = (sx, sx, 1 + 0.25 * amt + jit * 0.5)


def larry_arms(S, side, arm=None, elbow=None, wrist=None):
    L = S.larry
    if arm is not None:
        getattr(L, f"arm_{side}").rotation_euler = tuple(R(v) for v in arm)
    if elbow is not None:
        getattr(L, f"elbow_{side}").rotation_euler = tuple(R(v) for v in elbow)
    if wrist is not None:
        getattr(L, f"wrist_{side}").rotation_euler = tuple(R(v) for v in wrist)


def honey_pitch(S, x, y, turn, z=0.0, pitch=0.0, roll=0.0, piv=0.0):
    """허니 root 를 (x,y,z)에, 로컬 (0,piv,0) 축으로 앞뒤(pitch>0 = 머리 숙임) 기울임."""
    h = S.honey
    Rm = Matrix.Rotation(turn, 3, "Z") @ Matrix.Rotation(roll, 3, "Y") @ Matrix.Rotation(-pitch, 3, "X")
    Rz = Matrix.Rotation(turn, 3, "Z")
    P = Vector((0, piv, 0))
    pw = Vector((x, y, z)) + Rz @ P
    h.root.location = pw - Rm @ P
    h.root.rotation_euler = (-pitch, roll, turn)


def chew(t, hz=2.3, base=0.1, amp=0.35):
    return base + amp * abs(math.sin(t * math.pi * hz))


def breathe(S, rig, t, amp=0.006, hz=0.35):
    rig.root.location.z += amp * (0.5 + 0.5 * math.sin(t * 2 * math.pi * hz))


# ================================================================ 벽 구멍 + 벽돌
def hole(S):
    """창 옆 벽 구멍 (첫 호출 때 뚫음). 안쪽 벽돌(방으로 튀어나옴) / 바깥 벽돌(비상계단으로) / 부스러기."""
    if "c_hole" in S.extra:
        return S.extra["c_hole"]
    bpy = S.bpy
    inner = S.SA.make_wall_hole(S.sd, loc=(HOLE_X, BACK_Y, 0.22))
    sp = S.bpy.data.objects.get("snake_plant")
    if sp is not None:          # 산세베리아를 창 쪽으로 살짝 (허니 자리)
        sp.location = (0.64, 2.2, 0.0)
    rnd = random.Random(7)
    order = sorted(range(len(inner)), key=lambda i: (abs(inner[i].location.x - HOLE_X) + abs(inner[i].location.z - HOLE_Z)))
    bricks = []
    for n, i in enumerate(order):
        b = inner[i]
        home = b.location.copy()
        # 방 안쪽 벽돌: 허니 뒤로 휙휙 (허니 몸통 줄(x -0.15~0.35) 양옆 바닥으로)
        # 허니 다리 사이로 뒤(카메라 쪽)로 던져짐: 허니 엉덩이 뒤 바닥
        tx = rnd.uniform(-0.02, 0.5)
        ty = rnd.uniform(1.5, 1.92)
        tgt_in = (tx, ty, 0.028)
        rot_in = (0.0 if n % 3 else R(90), 0.0, rnd.uniform(-1.4, 1.4))
        if rot_in[0]:
            tgt_in = (tx, ty, 0.05)
        _reg(S, f"c_brick_in{n}", b)
        # 바깥 벽돌 (같은 메시 복제, 바깥 면에 붙음)
        o = b.copy()
        bpy.context.scene.collection.objects.link(o)
        _reg(S, f"c_brick_out{n}", o)
        tgt_out = (HOLE_X + 0.04 - rnd.uniform(0.08, 0.5),
                   WALL_OUT + rnd.uniform(0.1, 0.62), FE_TOP + 0.028)
        rot_out = (0.0, 0.0, rnd.uniform(-1.5, 1.5))
        bricks.append(dict(inb=b, outb=o, home=home, home_out=home + Vector((0, 0.2, 0)),
                           tgt_in=tgt_in, rot_in=rot_in, tgt_out=tgt_out, rot_out=rot_out,
                           spin=rnd.uniform(1.0, 2.5) * (1 if n % 2 else -1), n=n))
    # 부스러기 (작은 벽돌 조각)
    M = S.sd["mats"]
    chips = []
    for k in range(16):
        s = rnd.uniform(0.018, 0.04)
        c = S.SA.box("c_chip", (s, s * 0.8, s * 0.6), (0, 0, 0), M["brick"], 0.003, 1)
        _reg(S, f"c_chip{k}", c)
        side = -1 if k % 2 else 1
        chips.append(dict(ob=c, t0=1.0 + 0.14 * k, tgt=(rnd.uniform(0.0, 0.55),
                                                       rnd.uniform(1.6, 2.1), s * 0.3),
                          spin=rnd.uniform(4, 9)))
    # 비상계단 우유 상자: 구멍 바로 앞을 막으므로 왼쪽 구석으로 치움
    crate = S.bpy.data.objects.get("fe_crate")
    if crate is not None:
        crate.location = (-0.12, 3.6, crate.location.z)
    S.extra["c_hole"] = dict(bricks=bricks, chips=chips)
    return S.extra["c_hole"]


def _fly(p0, p1, u, h):
    u = max(0.0, min(1.0, u))
    p0 = tuple(p0) + (0.0,) * (3 - len(p0))
    p1 = tuple(p1) + (0.0,) * (3 - len(p1))
    p = _V(p0).lerp(_V(p1), u)
    p.z += 4 * h * u * (1 - u)
    return p


def bricks_state(S, t_in=None, t_out=None, settle=True):
    """t_in: {n: 발사시각} 안쪽 벽돌 (None=제자리, 'done'=바닥).
    간단 버전: t_in=(t, t0, dt) → 벽돌 n 은 t0+dt*n 에 발사. t_out 동일 (바깥으로)."""
    H = hole(S)
    for b in H["bricks"]:
        n = b["n"]
        # 안쪽
        if t_in is None:
            S.show(b["inb"], tuple(b["home"]), (0, 0, 0))
        else:
            t, t0, dt = t_in
            ts = t0 + dt * n
            u = lin(t, ts, ts + 0.42)
            if u <= 0:
                S.show(b["inb"], tuple(b["home"]), (0, 0, 0))
            else:
                p = _fly(b["home"], b["tgt_in"], u, 0.42)
                p.z += hop(t, ts + 0.42, 0.16, 0.025)
                r = b["rot_in"]
                sp = b["spin"] * 2 * math.pi * (1 - ease(u)) * (1 if u < 1 else 0)
                S.show(b["inb"], tuple(p), (r[0] * ease(u) + sp * 0.4, sp, r[2] * ease(u) + sp * 0.3))
        # 바깥
        if t_out is None:
            S.show(b["outb"], tuple(b["home_out"]), (0, 0, 0))
        elif t_out == "gone":
            S.hide(b["outb"])
        else:
            t, t0, dt = t_out
            ts = t0 + dt * (n % 5)
            u = lin(t, ts, ts + 0.38)
            if u <= 0:
                S.show(b["outb"], tuple(b["home_out"]), (0, 0, 0))
            else:
                p = _fly(b["home_out"], b["tgt_out"], u, 0.18)
                p.z += hop(t, ts + 0.38, 0.14, 0.02)
                r = b["rot_out"]
                sp = b["spin"] * 2 * math.pi * (1 - ease(u)) * (1 if u < 1 else 0)
                S.show(b["outb"], tuple(p), (sp * 0.5, sp * 0.3, r[2] * ease(u)))


def chips_state(S, t=None, done=False):
    H = hole(S)
    for c in H["chips"]:
        p0 = (HOLE_X, BACK_Y - 0.02, HOLE_Z - 0.06)
        if done:
            u = 1.0
        elif t is None:
            continue
        else:
            u = lin(t, c["t0"], c["t0"] + 0.4)
            if u <= 0:
                continue
        p = _fly(p0, c["tgt"], u, 0.5)
        sp = c["spin"] * u
        S.show(c["ob"], tuple(p), (sp, sp * 0.6, sp * 0.3))


def debris_room(S):
    """구멍이 뚫린 뒤의 방 안 상태 (c22~c25 배경 연속성)."""
    bricks_state(S, t_in=(99.0, 0.0, 0.0), t_out="gone")
    chips_state(S, done=True)


def set_sill_plant(S, visible_set=True):
    stairs_visible(S, True)
    ob = S.bpy.data.objects.get("sill_succulent")
    if ob is not None:
        ob.hide_render = not visible_set


def contract_state(S, k, clause4=False, stamp=False, stamp_amt=1.0):
    """계약서: 제3조 조각은 (c08에서) 먹힘. 제4조·공증 표시 토글."""
    P = S.P
    c3 = P.part(k, "clause3")
    if c3 is not None:
        if "c_c3_home" not in S.extra:
            S.extra["c_c3_home"] = c3.matrix_basis.copy()
        c3.matrix_basis = S.extra["c_c3_home"]
        c3.scale = (0.0005, 0.0005, 0.0005)
    c4 = P.part(k, "clause4")
    if c4 is not None:
        c4.hide_render = not clause4
    st = P.part(k, "stamp")
    if st is not None:
        st.hide_render = not stamp
        for ch in st.children_recursive:
            ch.hide_render = not stamp


# ================================================================ 이 파트 전용 소품
def puddle(S):
    key = "c_puddle"
    if key not in S._props:
        import animals as A
        me = A.sphere("c_puddle", 1.0, S.P.mat_honey_thin(), (0, 0, 0), seg=32)
        rnd = random.Random(3)
        for v in me.data.vertices:
            x, y, z = v.co
            a = math.atan2(y, x)
            rr = 1 + 0.18 * math.sin(3 * a + 0.5) + 0.1 * math.sin(5 * a + 1.3)
            v.co = Vector((x * 0.1 * rr, y * 0.075 * rr, max(z, -0.2) * 0.005))
        me.data.update()
        _ = rnd
        _reg(S, key, me)
    return S._props[key]


def stink(S, n=7):
    """냄새 안개: 연녹색 볼륨 덩어리 n 개."""
    if "c_stink" not in S.extra:
        import bpy
        import animals as A
        m = bpy.data.materials.new("c_stink_mat")
        m.use_nodes = True
        nt = m.node_tree
        for nd in list(nt.nodes):
            if nd.type != "OUTPUT_MATERIAL":
                nt.nodes.remove(nd)
        out = nt.nodes["Material Output"]
        pv = nt.nodes.new("ShaderNodeVolumePrincipled")
        pv.inputs["Color"].default_value = (0.42, 0.62, 0.12, 1)
        pv.inputs["Density"].default_value = 3.0
        pv.inputs["Anisotropy"].default_value = 0.2
        # 가장자리로 갈수록 옅게: 오브젝트 좌표 길이
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ln = nt.nodes.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        nt.links.new(tc.outputs["Object"], ln.inputs[0])
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 3.0
        noise.inputs["Detail"].default_value = 3.0
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 1.0
        mr.inputs["From Max"].default_value = 0.3
        nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        nt.links.new(mr.outputs[0], mul.inputs[0])
        nt.links.new(noise.outputs["Fac"], mul.inputs[1])
        dens = nt.nodes.new("ShaderNodeMath")
        dens.operation = "MULTIPLY"
        dens.name = "c_dens"
        dens.inputs[1].default_value = 6.0
        nt.links.new(mul.outputs[0], dens.inputs[0])
        nt.links.new(dens.outputs[0], pv.inputs["Density"])
        nt.links.new(pv.outputs[0], out.inputs["Volume"])
        obs = []
        for i in range(n):
            o = A.sphere(f"c_stink{i}", 1.0, m, (0, 0, 0), seg=16)
            _reg(S, f"c_stink{i}", o)
            obs.append(o)
        S.extra["c_stink"] = (obs, dens)
    return S.extra["c_stink"]


def stink_cloud(S, center, amt, t, spread=0.25, rise=0.0, density=6.0, size=1.0):
    """center 주위에 안개 덩어리를 피움. amt 0..1 (크기)."""
    obs, dens = stink(S)
    dens.inputs[1].default_value = density
    if amt <= 0.01:
        return
    rnd = random.Random(11)
    for i, o in enumerate(obs):
        a = rnd.uniform(0, 2 * math.pi) + t * 0.3 * (1 if i % 2 else -1)
        r = spread * rnd.uniform(0.2, 1.0) * amt
        s = (0.09 + 0.08 * rnd.random()) * (0.4 + 0.6 * amt) * size
        p = (center[0] + r * math.cos(a), center[1] + r * math.sin(a) * 0.6,
             center[2] + rise * amt * rnd.uniform(0.4, 1.0) + 0.05 * math.sin(t * 1.3 + i))
        S.show(o, p, (0, 0, a), scale=(s * 1.3, s, s * 0.85))


def wilt_plant(S):
    """창틀 화분 식물: 잎 피벗 + 꽃. 시드는 정도 w (0..1) 를 매 프레임 적용."""
    if "c_plant" not in S.extra:
        import bpy
        import animals as A
        m = bpy.data.materials.new("c_plant_leaf")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.name = "c_wilt"
        mix.inputs["Color1"].default_value = (0.06, 0.22, 0.045, 1)
        mix.inputs["Color2"].default_value = (0.2, 0.13, 0.04, 1)
        mix.inputs["Fac"].default_value = 0.0
        nt.links.new(mix.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.45
        b.inputs["Subsurface Weight"].default_value = 0.2
        stem_m = A.principled("c_plant_stem", (0.12, 0.2, 0.06), 0.5)
        petal = A.principled("c_plant_petal", (0.85, 0.25, 0.42), 0.4, sss=0.2)
        root = A.empty("c_plant_root", (0, 0, 0))
        leaves = []
        for i in range(7):
            ang = i * 2 * math.pi / 7 + 0.3
            piv = A.empty("c_leaf_piv", (0.006 * math.cos(ang), 0.006 * math.sin(ang), 0.0), root, rot=(0, 0, ang))
            # 잎: 피벗에서 +X 방향으로 뻗음
            A.cone("c_leaf_stem", 0.0025, 0.0018, 0.03, stem_m, (0.0, 0, 0.015), piv)
            A.sphere("c_leaf", 0.03, m, (0.022, 0, 0.034), piv, (1.0, 0.45, 0.12), rot=(0, R(-35), 0))
            leaves.append((piv, ang, 0.6 + 0.15 * (i % 3)))
        fpiv = A.empty("c_flower_piv", (0, 0, 0.0), root)
        A.cone("c_flower_stem", 0.003, 0.002, 0.11, stem_m, (0, 0, 0.055), fpiv)
        head = A.empty("c_flower_head", (0, 0, 0.11), fpiv)
        for k in range(6):
            a = k * math.pi / 3
            A.sphere("c_petal", 0.014, petal, (0.011 * math.cos(a), 0.011 * math.sin(a), 0.0), head, (1.0, 0.6, 0.25),
                     rot=(0, 0, a))
        A.sphere("c_flower_mid", 0.007, A.principled("c_plant_mid", (0.9, 0.7, 0.1), 0.5), (0, 0, 0.003), head)
        _reg(S, "c_plant", root)
        S.extra["c_plant"] = (root, leaves, fpiv, head, mix)
    return S.extra["c_plant"]


def plant_state(S, w, t=0.0):
    root, leaves, fpiv, head, mix = wilt_plant(S)
    S.show(root, (1.15 - 0.3, BACK_Y + 0.05, 0.72 + 0.08))
    for piv, ang, k in leaves:
        lift = lerp(R(-25), R(85), ease(min(1.0, w * (0.9 + 0.3 * k))))   # 위로 뻗음 → 축 늘어짐
        piv.rotation_euler = (0, lift, ang)
        piv.scale = (1.0, 1.0 - 0.35 * w, 1.0 - 0.3 * w)
    fpiv.rotation_euler = (R(115) * ease(lin(w, 0.15, 0.9)), R(-15) * w, 0)
    head.scale = (1 - 0.4 * w, 1 - 0.4 * w, 1 - 0.4 * w)
    mix.inputs["Fac"].default_value = ease(lin(w, 0.2, 1.0)) * 0.9


def freshener(S):
    """래리의 방향제 스프레이 캔 (연보라, 흰 뚜껑, 라벨 '라벤더')."""
    if "c_fresh" not in S.extra:
        import animals as A
        can = A.principled("c_can", (0.55, 0.42, 0.78), 0.25, coat=0.6)
        cap = A.principled("c_cap", (0.92, 0.92, 0.9), 0.35)
        root = A.empty("c_fresh_root", (0, 0, 0))
        A.cone("c_can_body", 0.022, 0.022, 0.1, can, (0, 0, 0.05), root, seg=32)
        A.cone("c_can_shoulder", 0.022, 0.012, 0.012, can, (0, 0, 0.106), root, seg=32)
        A.cone("c_can_cap", 0.013, 0.012, 0.02, cap, (0, 0, 0.122), root, seg=24)
        A.cone("c_can_band", 0.0225, 0.0225, 0.03, A.principled("c_can_label", (0.95, 0.9, 0.97), 0.5),
               (0, 0, 0.055), root, seg=32)
        _reg(S, "c_fresh", root)
        S.extra["c_fresh"] = root
    return S.extra["c_fresh"]


def tears(S):
    if "c_tears" not in S.extra:
        import animals as A
        wm = _mat("c_tear_mat", (0.8, 0.9, 1.0), rough=0.02, trans=1.0, ior=1.33)
        obs = []
        for i in range(2):
            o = A.sphere(f"c_tear{i}", 0.0045, wm, (0, 0, 0), seg=16)
            _reg(S, f"c_tear{i}", o)
            obs.append(o)
        S.extra["c_tears"] = obs
    return S.extra["c_tears"]


def larry_tears(S, amt, t):
    """래리 눈물: 두 눈 아래에 고여 커지고, amt>0.7 이면 볼을 타고 흐름."""
    obs = tears(S)
    if amt <= 0.02:
        return
    L = S.larry
    S.bpy.context.view_layer.update()
    for i, e in enumerate(L.eyes[:2]):
        p = e.matrix_world.translation.copy()
        hm = L.head.matrix_world
        down = (hm.to_3x3() @ Vector((0, 0, -1))).normalized()
        fwd = (hm.to_3x3() @ Vector((0, -1, 0))).normalized()
        run = ease(lin(amt, 0.7, 1.0)) * (0.018 + 0.006 * math.sin(t * 3 + i))
        q = p + down * (0.007 + run) + fwd * 0.004
        s = 0.5 + 0.9 * ease(min(1.0, amt * 1.4))
        S.show(obs[i], tuple(q), (0, 0, 0), scale=(s, s, s * (1.0 + 0.6 * ease(lin(amt, 0.6, 1.0)))))


def nest_fe(S, scatter_t=None, t=0.0):
    """비상계단 위 장물 둥지 (아델 조약돌). scatter_t: 스트라이크 시각 → 방사형으로 와르르."""
    ne = S.prop("pebble_nest", key="c_fe_nest", center=(0, 0, 0), n=44, inner=0.1, outer=0.22, seed=9)
    S.show(ne, (NEST_FE[0], NEST_FE[1], FE_TOP), (0, 0, 0))
    kids = sorted(ne.children, key=lambda o: o.name)
    if "c_fe_home" not in S.extra:
        S.extra["c_fe_home"] = [(o.location.copy(), o.rotation_euler.copy()) for o in kids]
        rnd = random.Random(21)
        tg = []
        for o in kids:
            d = Vector((o.location.x, o.location.y, 0))
            if d.length < 1e-3:
                d = Vector((1, 0, 0))
            d.normalize()
            d = (d + Vector((0.9, 0.35, 0))).normalized()     # 아델이 +x 로 밀고 들어옴 → 앞쪽으로 튐
            dist = rnd.uniform(0.15, 0.65)
            tgt = o.location + d * dist
            tgt.y = max(tgt.y, WALL_OUT - NEST_FE[1] + 0.04)
            tgt.y = min(tgt.y, 3.82 - NEST_FE[1])
            tgt.x = min(tgt.x, 2.5 - NEST_FE[0])
            tgt.z = 0.012
            tg.append((tgt, rnd.uniform(0.0, 0.12), rnd.uniform(0.06, 0.2), rnd.uniform(-6, 6)))
        S.extra["c_fe_tgt"] = tg
    home = S.extra["c_fe_home"]
    tg = S.extra["c_fe_tgt"]
    for i, o in enumerate(kids):
        o.location, o.rotation_euler = home[i][0].copy(), home[i][1].copy()
        if scatter_t is not None:
            tgt, dl, hh, sp = tg[i]
            u = lin(t, scatter_t + dl, scatter_t + dl + 0.45)
            if u > 0:
                p = home[i][0].lerp(tgt, u)
                p.z += 4 * hh * u * (1 - u) + hop(t, scatter_t + dl + 0.45, 0.12, 0.01)
                o.location = p
                o.rotation_euler = (home[i][1].x + sp * u, home[i][1].y + sp * 0.7 * u, home[i][1].z)
    return ne


# ================================================================ 캐릭터 포즈 조각
def stairs_visible(S, vis):
    """위층 계단(사선) — 비상계단 컷에서는 카메라를 가리므로 뺀다 (시트콤 세트의 '와일드 월')."""
    if "c_stairs" not in S.extra:
        S.extra["c_stairs"] = [o for o in S.bpy.data.objects
                               if o.name.startswith(("fe_stringer", "fe_stair_rail", "fe_tread"))]
    for o in S.extra["c_stairs"]:
        o.hide_render = not vis


def fe_tidy(S):
    """비상계단 화분을 오른쪽 구석으로 (카메라 앞을 가리지 않게)."""
    stairs_visible(S, False)
    for o in S.bpy.data.objects:
        if o.name.startswith("fe_pot") or o.name.startswith("fe_herb"):
            if "c_home" not in o:
                o["c_home"] = tuple(o.location)
            hx, hy, hz = o["c_home"]
            o.location = (hx + 0.15, hy + 0.66, hz)


def larry_lounge(S, t, x, y, turn, recline=1.0):
    """래리: 둥지 위에 비스듬히 기대 누움 (앞 = turn). 반환: 다리 사이 꿀단지 월드 위치."""
    L = S.larry
    S.L.larry_pose(L, "upright")
    S.place(L, x, y, turn, FE_TOP + 0.035)
    L.root.rotation_euler = (R(-42) * recline, 0, turn)
    L.neck.rotation_euler = (R(76 + 32 * recline), 0, 0)
    L.tail.rotation_euler = (R(10), R(60), 0)
    fw = Vector((math.sin(turn), -math.cos(turn), 0))
    _ = fw
    return Vector((x, y, FE_TOP + 0.02)) + fw * 0.05


def get_jar(S):
    jar = S.prop("honey_jar", key="c_jar", fill=0.55, lid_on=False)
    lid = S.P.part(jar, "lid")
    if lid is not None:
        lid.hide_render = True
    return jar


def larry_jar(S, jar, u=0.0):
    """래리: 왼손으로 꿀단지를 얼굴 앞에 들고(u=1 이면 입 쪽으로 기울여 들이킴), 오른손가락은 입에."""
    L = S.larry
    larry_arms(S, "l", (lerp(20, 50, u), 20, 0), (lerp(-100, -90, u), 0, 0), (lerp(0, -20, u), 0, 0))
    S.show(jar, (0.0, -0.01, -0.06), (R(90), 0, 0), parent=L.hand_l)
    lid = S.P.part(jar, "lid")
    if lid is not None:
        lid.hide_render = True


def lick_arm(S, side, u):
    """u 0 = 손이 단지 속, 1 = 손가락이 입에."""
    larry_arms(S, side, (lerp(35, -35, u), lerp(-8, -22, u) * (1 if side == "r" else -1), 0),
               (lerp(-30, -105, u), 0, 0), (lerp(10, 50, u), 0, 0))


def larry_on_back(S, x, y, turn, t=0.0, daze=1.0, z=0.0):
    """발라당: 등을 대고 누워 팔다리 하늘로. (x,y)=발 위치, 몸은 로컬 +y 쪽으로 눕는다."""
    L = S.larry
    S.L.larry_pose(L, "upright")
    S.place(L, x, y, turn, FE_TOP + 0.1 + z)
    L.root.rotation_euler = (R(-86), 0, turn)
    L.neck.rotation_euler = (R(100), 0, R(18) * math.sin(t * 2.2) * daze)
    larry_arms(S, "l", (10 + 10 * math.sin(t * 7) * daze, 20, 0), (-40, 0, 0))
    larry_arms(S, "r", (10 + 10 * math.sin(t * 7 + 1) * daze, -20, 0), (-40, 0, 0))
    return L


# ---------------------------------------------------------------- 허니 두발 연기 조각
def wall_paws(S, h, t, root_y, amt=1.0, hz=3.2, z0=0.2, dz=0.1, reach_in=0.0):
    """벽을 마주 본(+Y) 허니의 두 앞발이 벽면(구멍 자리)을 번갈아 긁는다. root_y: 허니 루트 y."""
    if amt <= 0:
        return
    mh_inv = h.hips.matrix_basis.inverted()
    d = BACK_Y - root_y - 0.03 + reach_in
    for s in ("l", "r"):
        ph = 2 * math.pi * hz * t + (0.0 if s == "l" else math.pi)
        sx = -1.0 if s == "l" else 1.0
        p = Vector((sx * 0.075, -d + 0.035 * math.sin(ph), z0 + dz * max(0.0, math.cos(ph))))
        HB.reach(h, s, mh_inv @ p, pole=(0.6, 1.0, 0.0), amt=amt)


def honey_hole_crouch(S, h, x, y, crouch=0.9, z=0.0, turn=math.pi, paws_d=0.4, paws_z=0.12):
    """구멍에 상체를 들이민 웅크림 (dig 자세 고정): 앞발은 구멍 바닥 턱에."""
    S.place(h, x, y, turn, z)
    HB.dig(h, crouch, 0.0)
    mh_inv = h.hips.matrix_basis.inverted()
    for s in ("l", "r"):
        sx = -1.0 if s == "l" else 1.0
        HB.reach(h, s, mh_inv @ Vector((sx * 0.09, -paws_d, paws_z)), pole=(0.6, 1.0, 0.0))


def heads_in_hole(S, t, honey_out=1.0, adele_out=1.0, look=0.0):
    """구멍 바깥으로 허니 머리(아래; 두발 허니가 웅크려 상체를 들이밂)와
    아델 머리(위; 허니 등을 밟고 엎드림)가 쏙. look: +x(래리) 쪽 고개."""
    h, a = S.honey, S.adele
    if honey_out > 0:
        yh = lerp(2.05, HH_Y, honey_out)
        honey_hole_crouch(S, h, HOLE_X - 0.03, yh, HH_CROUCH, paws_d=0.42, paws_z=0.07)
        h.neck.rotation_euler.z += R(-30) * look
        S.expr(h, {"deadpan": 1.0})
    if adele_out > 0:
        ya = lerp(2.25, 2.51, adele_out)
        S.place(a, HOLE_X + 0.04, ya, math.pi, 0.0)
        S.adele_body(tilt=R(55), lift=0.2)
        a.head.rotation_euler = (R(-42), 0, R(-25) * look)
        adele_flips(a, 8, 8)


HH_Y, HH_CROUCH = 2.6, 0.88     # 구멍에 머리 내민 허니 루트 y / 웅크림 정도


# ================================================================ c20 — 벽돌 벽 파기
# 와이드: 관객석 쪽에서 — 왼쪽 벽 앞 허니(소파 팔걸이 옆), 오른쪽 창문 앞 아델, 뒤로 창문
CAM20 = Cam((0.4, 0.28, 0.72), (0.46, 2.1, 0.38), 30)
T20_DIG0, T20_LINE_A, T20_STOP, T20_LINE_H, T20_DIVE, T20_SARKO = 0.7, 1.25, 3.3, 3.85, 6.0, 6.75
H20 = (HOLE_X, 2.16)
A20_IN, A20 = (1.35, 0.95), (0.68, 1.66)
WIN_PT = (1.3, 2.1, 1.25)    # 창문 쪽 (가리키는 날개가 화면 오른쪽 위로 뻗게)
DOOR_PT = (-2.6, 0.55, 1.0)


def c20_pose(S, t):
    base(S, window=0.3)
    h, a = S.honey, S.adele
    set_sill_plant(S, True)
    hole(S)
    # ---- 벽돌: 파는 동안 차례로 허니 다리 사이로 뒤로 튐 (1.0 ~ 3.1)
    bricks_state(S, t_in=(t, 1.0, 0.19), t_out=None)
    chips_state(S, t)
    # ---- 허니 (두 발로 서서 벽에 코 → 엎드려 앞발로 파기 → 일어나 돌아서 '창문은 느려.' → 다이빙)
    a_head = (A20[0], A20[1], 0.5)
    turn_back = ease(lin(t, T20_STOP + 0.1, T20_STOP + 0.55)) * (1 - ease(lin(t, 5.6, 5.95)))
    turn = math.pi - R(150) * turn_back
    if t < T20_DIVE:
        y = H20[1] + 0.03 * ease(lin(t, 1.0, 3.0))
        S.place(h, H20[0], y, turn)
        # 킁킁 (0~0.7): 몸 기울여 벽에 코
        sniff = HB.env(t, 0.0, T20_DIG0 + 0.2, fade=0.2) * (1 - turn_back)
        HB.lean(h, sniff, 28)
        h.neck.rotation_euler.x += R(6) * math.sin(t * 40) * sniff
        # 파기 (0.7 ~ 3.3): 상체 숙이고 두 앞발 번갈아
        dg = HB.env(t, T20_DIG0, T20_STOP, fade=0.25) + HB.env(t, 5.75, None, fade=0.25)
        dg = min(1.0, dg)
        if dg > 0:
            HB.dig(h, 0.62 * dg, t, hz=3.2)
            wall_paws(S, h, t, y, dg, reach_in=0.06 * ease(lin(t, 1.0, 3.0)))
            ph = (t - T20_DIG0) * 2 * math.pi * 3.2
            h.root.rotation_euler.y = R(4) * math.sin(ph * 0.5) * dg
            h.neck.rotation_euler.x += R(8) * math.sin(ph + 0.8) * dg
        # '창문은 느려.' — 돌아서서 아델을 보고, 벽(구멍)을 엄지로 까딱
        if turn_back > 0:
            HB.look_at(h, a_head, turn_back)
            HB.hand_on_hip(h, "l", beat(t, 3.6, 5.6, fade=0.3))
            HB.shrug(h, beat(t, 4.2, 5.2) * 0.45, side="r")
    else:
        # 쑥! 벽 속으로 — 엉덩이만 남아 씰룩
        u = back(lin(t, T20_DIVE, T20_DIVE + 0.35), 1.4)
        y = lerp(H20[1] + 0.03, 2.47, u)
        wig = math.sin((t - T20_DIVE) * 2 * math.pi * 3.0) * (1 if t > T20_DIVE + 0.4 else 0)
        S.place(h, H20[0] + 0.012 * wig, y, math.pi)
        HB.dig(h, 1.0, t, hz=4.0)
        h.root.rotation_euler.y = R(9) * wig
        h.root.location.z += 0.008 * abs(wig)
    S.expr(h, "deadpan")
    # ---- 아델: 왼쪽 앞에서 뒤뚱뒤뚱 들어와 (0~0.9) 창문 쪽 삿대질 '창문 바로 옆이잖아!'
    af = face_dir(0.25, -1.0)      # 몸은 카메라로 열고(창문 쪽 날개가 보이게) 고개만 허니 쪽
    HB.adele_walk(S, a, A20_IN, A20, -0.1, 0.9, t, rate=3.8, turn_to=af)
    h_head = (H20[0], H20[1], 0.42)
    if t < 0.95:
        HB.look_at(a, h_head, 0.8)
        S.expr(a, {"angry": 0.6, "wide": 0.4})
        return
    S.expr(a, {"angry": 1.0})
    HB.look_at(a, h_head, 1.0)
    pt = back(lin(t, 1.2, 1.42)) * (1 - ease(lin(t, 3.0, 3.3)))
    jab = max(0.0, math.sin((t - 1.4) * 2 * math.pi * 2.6)) * (1 if 1.4 < t < 2.9 else 0)
    HB.adele_pose_point(a, "r", WIN_PT, pt, look=False)
    HB.look_at(a, WIN_PT, 0.6 * pt * (1 - jab))
    HB.adele_flip(a, "l", up=25 + 15 * jab, fwd=10, amt=pt)
    S.adele_body(tilt=R(8) * jab, lift=0.012 * jab)
    if t > T20_STOP:     # 허니가 돌아봄 → '창문은 느려' → 할 말 잃음 (허리에 손)
        S.expr(a, {"angry": 0.5, "wide": 0.5})
        HB.adele_pose_hands_on_hips(a, HB.env(t, T20_STOP + 0.15, T20_SARKO, fade=0.3))
        if t > T20_LINE_H + 1.0:
            S.expr(a, {"deadpan": 0.6, "shock": 0.4})
        if t > T20_DIVE:     # 허니가 벽 속으로 → 엉덩이 쪽으로 고개
            HB.look_at(a, (H20[0], 2.3, 0.2), ease(lin(t, T20_DIVE, T20_DIVE + 0.3)))
    if t > T20_SARKO - 0.05:
        # Hey! — 화들짝 (깃털 펑, 퍼덕) → 문 쪽 → 카메라를 봄 (얼음)
        jolt = hop(t, T20_SARKO, 0.22, 1.0)
        puff = back(lin(t, T20_SARKO, T20_SARKO + 0.15)) * (1 - ease(lin(t, T20_SARKO + 0.5, T20_SARKO + 0.9)))
        adele_puff(S, 0.5 * puff)
        HB.adele_pose_flail(a, t, HB.env(t, T20_SARKO, T20_SARKO + 0.6, fade=0.08), hz=6)
        S.adele_body(lift=0.05 * jolt)
        to_door = ease(lin(t, T20_SARKO + 0.1, T20_SARKO + 0.35)) * (1 - ease(lin(t, 7.6, 7.9)))
        to_cam = ease(lin(t, 7.6, 7.9))
        HB.look_at(a, DOOR_PT, to_door)
        HB.look_at(a, CAM20.loc, to_cam)
        S.expr(a, {"shock": 1.0} if t < 7.6 else {"deadpan": 1.0})
        if t > 7.95:
            a._force_blink = 1.0 if 8.3 < t < 8.42 else None


# ================================================================ c21a — 비상계단: 들켰다 (와이드)
CAM21A = Cam((-0.32, 3.2, 0.6), (1.48, 2.88, 0.3), 20, 5.6, (1.0, 3.1, 0.3))   # 구멍 너머 어깨 샷: 앞 = 구멍 머리들, 뒤 = 래리 정면
CAM21A2 = Cam((0.98, 3.34, 0.38), (1.64, 3.2, 0.32), 30, 4.0, (1.64, 3.2, 0.3))
LARRY_LOUNGE_TURN = face_dir(-1.0, -0.1)
T21_POP, T21_ADELE = 0.55, 1.3


def fe_common(S, t, bricks_out=None):
    base(S, window=0.3)
    set_sill_plant(S, True)
    hole(S)
    fe_tidy(S)
    bricks_state(S, t_in=(99.0, 0.0, 0.0), t_out=bricks_out if bricks_out is not None else (99.0, 0.0, 0.0))
    chips_state(S, done=True)
    S.SA.open_window(S.sd, 0.3)
    pd = puddle(S)
    S.show(pd, (PUDDLE[0], PUDDLE[1], FE_TOP + 0.002), (0, 0, R(10)))
    fill_light(S, (1.0, 3.75, 1.15), (1.0, 3.0, 0.15), 90, 1.6, key="c_fill_fe")
    return get_jar(S)


def c21a_pose(S, t):
    jar = fe_common(S, t, bricks_out=(t, T21_POP - 0.1, 0.03))
    L, h, a = S.larry, S.honey, S.adele
    nest_fe(S)
    larry_lounge(S, t, NEST_FE[0] - 0.08, NEST_FE[1], LARRY_LOUNGE_TURN)
    # 단지 들이키며 손가락 쪽쪽 → 들킨 순간 손가락 입에 문 채 정지
    if t < T21_POP + 0.15:
        ph = (t * 1.3) % 1.0
        u = ease(lin(ph, 0.0, 0.4)) * (1 - ease(lin(ph, 0.65, 1.0)))
        larry_jar(S, jar, u)
        larry_arms(S, "r", (10 - 15 * u, -15, 0), (-100 + 10 * u, 0, 0), (35, 0, 0))
        S.talk_override(L, 0.15 + 0.35 * (1 - u))
    else:
        larry_jar(S, jar, 0.0)
        larry_arms(S, "r", (10, -15, 0), (-100, 0, 0), (35, 0, 0))
        S.talk_override(L, 0.25)
    snap = back(lin(t, T21_POP + 0.12, T21_POP + 0.32))
    L.neck.rotation_euler.x += R(-12) * snap
    L.root.location.z += 0.03 * hop(t, T21_POP + 0.1, 0.2, 1.0)
    ho = back(lin(t, T21_POP, T21_POP + 0.28), 1.6)
    ao = back(lin(t, T21_ADELE, T21_ADELE + 0.28), 1.8)
    heads_in_hole(S, t, ho if t > T21_POP else 0.0, ao if t > T21_ADELE else 0.0, 0.0)
    if t <= T21_POP:
        S.place(h, 40, 40, 0)
    if t <= T21_ADELE:
        S.place(a, 40, 40, 0)
    S.expr(a, {"angry": 0.7, "wide": 0.3})
    if 2.8 < t < 2.92:
        h._force_blink = 1.0


def c21a2_pose(S, t):
    """역방향 (구멍 쪽에서 래리 정면): ……노크 좀 하시지? → 혼자 박수."""
    jar = fe_common(S, t)
    L, h, a = S.larry, S.honey, S.adele
    nest_fe(S)
    larry_lounge(S, t, NEST_FE[0] - 0.08, NEST_FE[1], LARRY_LOUNGE_TURN)
    heads_in_hole(S, t, 1.0, 1.0, 0.0)
    larry_jar(S, jar, 0.0)
    if t < 0.45:
        larry_arms(S, "r", (10, -15, 0), (-100, 0, 0), (35, 0, 0))
        S.talk_override(L, 0.25)
    elif t < 2.45:
        u = ease(lin(t, 0.45, 0.65))
        larry_arms(S, "r", (lerp(10, -10, u), lerp(-15, -40, u), 0), (lerp(-100, -80, u), 0, 0),
                   (35 + 20 * math.sin(t * 8) * (t > 0.8), 0, 0))
        L.neck.rotation_euler.y = R(-10) * ease(lin(t, 0.7, 1.1))
    if t > 2.45:
        u = ease(lin(t, 2.45, 2.7))
        claps = [2.85, 3.4, 3.95]
        open_ = 1.0
        for c in claps:
            if c - 0.25 < t < c + 0.25:
                open_ = min(open_, abs(t - c) / 0.25)
        sp = 4 + 34 * open_
        larry_arms(S, "l", (lerp(20, 75, u), sp * u, 0), (lerp(-100, -70, u), 0, 0), (0, 0, 0))
        larry_arms(S, "r", (lerp(-10, 75, u), -sp * u, 0), (lerp(-80, -70, u), 0, 0), (0, 0, 0))
        jp = jp_hit()
        S.show(jar, (jp.x, jp.y, FE_TOP + 0.02), (0, 0, 0))
        L.neck.rotation_euler.y = R(-10) + R(4) * math.sin(t * 2)
    S.expr(a, {"angry": 0.7, "wide": 0.3})


# ================================================================ c21b — 덤벼!! 터보건 스트라이크
CAM21B_POS = (1.32, 3.78, 0.46)
T_YELL, T_CHG0, T_SLIP, T_FLOP, T_HIT = 0.55, 1.65, 2.3, 2.5, 3.05
LANE = ((HOLE_X + 0.12, 3.0), (PUDDLE[0] - 0.04, 3.06))
H21_PICK = (HONEY_JAR_SPOT[0] - 0.3, HONEY_JAR_SPOT[1] + 0.02)   # 허니가 단지를 줍는 자리


def c21b_cam(S, t):
    xs = [(0.0, 0.5), (1.5, 0.55), (2.3, 0.8), (T_HIT, 1.45), (T_HIT + 0.6, 1.75), (3.75, 1.7), (4.15, 0.92), (6.0, 0.95)]
    x = xs[-1][1]
    for (t0, a_), (t1, b_) in zip(xs, xs[1:]):
        if t0 <= t <= t1:
            x = lerp(a_, b_, ease(lin(t, t0, t1)))
            break
    sh = 0.012 * math.sin(t * 70) * math.exp(-(t - T_HIT) * 7) * (t > T_HIT)
    tz = lerp(0.24, 0.36, ease(lin(t, 3.6, 4.6)))     # 허니가 일어서 걸어 나오면 살짝 틸트 업
    up = ease(lin(t, 3.6, 4.15))     # 멈춘 아델이 렌즈 앞을 덮지 않게 카메라를 살짝 올려 내려다봄
    return Cam((x, 3.83, 0.66 + 0.22 * up + sh), (x - 0.02 + sh, 3.05, tz), 18)


def c21b_pose(S, t):
    jar = fe_common(S, t)
    L, h, a = S.larry, S.honey, S.adele
    p_out, p_slip = LANE
    p_hit = (NEST_FE[0] - 0.08 - 0.62, NEST_FE[1] - 0.04)
    p_stop = (p_hit[0] + 0.25, p_hit[1] + 0.02)
    fx = face_dir(p_slip[0] - p_out[0], p_slip[1] - p_out[1])
    if t < T_CHG0:
        # 구멍에서 허니 등을 밟고 튀어나와 착지 (0~0.4) → 덤벼!! 날개 쫙, 깃털 펑
        u = ease(lin(t, 0.0, 0.38))
        px = lerp(HOLE_X + 0.04, p_out[0], u)
        py = lerp(2.55, p_out[1], u)
        z = lerp(0.1, FE_TOP, u) + hop(t, 0.0, 0.38, 0.2)
        cam_dir = face_dir(0.55 - p_out[0], 3.83 - p_out[1])
        S.place(a, px, py, lerp(math.pi, lerp(fx, cam_dir, 0.5), ease(lin(t, 0.1, 0.45))), z)
        S.adele_body(tilt=R(50) * (1 - u))
        yell = back(lin(t, T_YELL, T_YELL + 0.18), 2.4) * (1 - 0.3 * ease(lin(t, 1.3, 1.6)))
        adele_puff(S, 0.6 * yell, 0.025 * math.sin(t * 50) * yell)
        HB.adele_flip(a, "l", up=20 + 105 * yell, fwd=15 * yell)
        HB.adele_flip(a, "r", up=20 + 105 * yell, fwd=15 * yell)
        a.head.rotation_euler = (R(-18) * yell, 0, 0)
        if t > 0.38:
            S.adele_body(tilt=R(-10) * yell, lift=0.02 * hop(t, 0.38, 0.12, 1.0))
        S.expr(a, {"angry": 1.0})
    elif t < T_SLIP:
        # 돌진: 두 발 뒤뚱 전력질주, 날개 뒤로 젖히고 앞으로 숙임
        HB.adele_walk(S, a, p_out, p_slip, T_CHG0, T_SLIP + 0.04, t, rate=5.5, flips=False)
        a.root.location.z += FE_TOP
        adele_flips(a, 55, 55, 45, 45)
        S.adele_body(tilt=R(20))
        S.expr(a, {"angry": 1.0})
    elif t < T_FLOP:
        u = lin(t, T_SLIP, T_FLOP)
        p = vlerp(p_slip, (p_slip[0] + 0.1, p_slip[1] + 0.01), u)
        S.place(a, p[0], p[1], fx, FE_TOP)
        S.adele_body(tilt=R(-40) * math.sin(math.pi * u), lift=0.1 * math.sin(math.pi * u))
        adele_flips(a, 80 + 30 * math.sin(t * 40), 80 + 30 * math.sin(t * 40 + 1))
        S.expr(a, {"shock": 1.0})
    else:
        flop = back(lin(t, T_FLOP, T_FLOP + 0.14), 1.2)
        x0 = (p_slip[0] + 0.1, p_slip[1] + 0.01)
        if t < T_HIT:
            sl = lin(t, T_FLOP + 0.03, T_HIT) ** 1.25
            p = vlerp(x0, p_hit, sl)
        else:
            p = vlerp(p_hit, p_stop, ease(lin(t, T_HIT, T_HIT + 0.6)))
        d = face_dir(p_hit[0] - x0[0], p_hit[1] - x0[1])
        spin = R(35) * ease(lin(t, T_HIT, T_HIT + 0.6))
        S.place(a, p[0], p[1], d + spin, FE_TOP)
        S.adele_body(tilt=R(88) * flop, lift=0.125 * flop + 0.005 * math.sin(t * 50) * (t < T_HIT + 0.6),
                     roll=R(4) * math.sin(t * 20) * (t < T_HIT))
        adele_flips(a, 12, 12, 70, 70)
        a.head.rotation_euler = (R(-50), 0, 0)
        S.expr(a, {"angry": 1.0} if t < T_HIT else {"wide": 0.6, "shock": 0.4})
        if t > T_HIT + 0.8:
            a.head.rotation_euler = (R(-45), R(12) * math.sin(t * 5), R(10) * math.sin(t * 3))
            a._force_blink = 0.5
    # ---- 래리
    if t < T_HIT:
        nest_fe(S)
        larry_lounge(S, t, NEST_FE[0] - 0.08, NEST_FE[1], LARRY_LOUNGE_TURN)
        fear = ease(lin(t, 2.45, 2.7))
        larry_jar(S, jar, 0.0)
        larry_arms(S, "r", (10 - 60 * fear, -15 - 40 * fear, 0), (-100 + 50 * fear, 0, 0), (35, 0, 0))
        larry_arms(S, "l", (20 - 30 * fear, 20 + 30 * fear, 0), (-100, 0, 0))
        S.talk_override(L, 0.7 * fear)
    else:
        u = lin(t, T_HIT, T_HIT + 0.55)
        turn_d = math.pi
        if u < 1:
            p = _fly((NEST_FE[0] - 0.08, NEST_FE[1]), LARRY_DOWN_FEET, u, 0.0)
            z = FE_TOP + 0.03 + 4 * 0.35 * u * (1 - u)
            S.L.larry_pose(L, "upright")
            S.place(L, p.x, p.y, LARRY_LOUNGE_TURN, z)
            L.root.rotation_euler = (R(-42) - R(400) * ease(u), R(30) * math.sin(math.pi * u),
                                     lerp(LARRY_LOUNGE_TURN, turn_d + R(360), u))
            larry_arms(S, "l", (-110, 60, 0), (-20, 0, 0))
            larry_arms(S, "r", (-110, -60, 0), (-20, 0, 0))
            S.talk_override(L, 0.8)
        else:
            larry_on_back(S, LARRY_DOWN_FEET[0], LARRY_DOWN_FEET[1], turn_d, t, 1.0,
                          z=hop(t, T_HIT + 0.55, 0.18, 0.05))
        nest_fe(S, scatter_t=T_HIT, t=t)
    # ---- 허니: 구멍에 머리만 → (스트라이크 후) 기어 나와 일어서서 두 발로 걸어가 단지를 줍는다
    side = face_dir(1, -0.15)
    T_OUT0, T_OUT1, T_WALK1 = T_HIT + 0.25, 4.0, 4.85
    hp0 = (HOLE_X + 0.08, 2.98)
    if t < T_OUT0:
        heads_in_hole(S, t, ease(lin(t, 0.0, 0.3)) if t < 0.3 else 1.0, 0.0)
        HB.look_at(h, (1.4, 3.3, 0.3), ease(lin(t, T_CHG0, T_CHG0 + 0.4)))
    elif t < T_OUT1:
        # 구멍에서 엉금엉금 나와 (웅크림 → 일어섬), 몸 돌려 단지 쪽
        u = lin(t, T_OUT0, T_OUT1)
        p = vlerp((HOLE_X - 0.03, HH_Y), hp0, ease(u))
        S.place(h, p[0], p[1], lerp(math.pi, side, ease(lin(u, 0.5, 1.0))),
                lerp(0.0, FE_TOP, ease(lin(u, 0.15, 0.6))))
        cr = HH_CROUCH * (1 - ease(lin(u, 0.45, 1.0)))
        if u > 0.45:
            HB.step_cycle(h, t * 2 * math.pi * 2.0, 10 * (1 - ease(lin(u, 0.8, 1.0))), 0)
        HB.dig(h, cr, t, hz=2.4)
    elif t < T_WALK1:
        HB.walk(S, h, hp0, H21_PICK, T_OUT1, T_WALK1, t, rate=2.1, turn_to=side, z=FE_TOP)
        HB.look_at(h, (HONEY_JAR_SPOT[0], HONEY_JAR_SPOT[1], FE_TOP), 0.7)
    else:
        S.place(h, H21_PICK[0], H21_PICK[1], side, FE_TOP)
    # 단지: 날아가 떨어짐 → 허니가 허리 숙여 줍기 (4.95~5.4) → 가슴에 안음
    pick = HB.env(t, 4.9, 5.5, fade=0.25)
    hug = ease(lin(t, 5.3, 5.6))
    jw = (HONEY_JAR_SPOT[0], HONEY_JAR_SPOT[1], FE_TOP + 0.06)
    if t > T_HIT:
        ju = lin(t, T_HIT, T_HIT + 0.75)
        if ju < 1:
            p = _fly((jp_hit()[0], jp_hit()[1], FE_TOP + 0.35), (HONEY_JAR_SPOT[0], HONEY_JAR_SPOT[1], FE_TOP), ju, 0.5)
            S.show(jar, tuple(p), (R(360) * ease(ju), 0, R(30) * ju))
        elif t < 5.15:
            S.show(jar, (HONEY_JAR_SPOT[0], HONEY_JAR_SPOT[1], FE_TOP + hop(t, T_HIT + 0.75, 0.15, 0.015)), (0, 0, R(30)))
    if t > 4.85:
        HB.lean(h, pick, 42)
        HB.look_at(h, jw, pick * (1 - hug))
        if t < 5.15:
            reach_world(h, "r", jw, amt=pick, pole=(1.0, 0.3, -0.6))
        else:
            reach_world(h, "r", jw, amt=pick * (1 - hug), pole=(1.0, 0.3, -0.6))
            hug_jar(S, h, jar, amt=hug)
            if hug < 0.05:
                HB.hold(h, "r", jar, (0.0, -0.035, -0.03), (R(90), 0, 0))
    S.expr(h, "deadpan")


def jp_hit():
    fw = Vector((math.sin(LARRY_LOUNGE_TURN), -math.cos(LARRY_LOUNGE_TURN), 0))
    return Vector((NEST_FE[0] - 0.08, NEST_FE[1], 0)) + fw * 0.05


# ================================================================ c21c — ……서비스야.
CAM21C = Cam((2.4, 2.88, 0.85), (1.72, 3.4, 0.36), 22, 4.0, (1.85, 3.32, 0.4))


def c21c_pose(S, t):
    jar = fe_common(S, t)
    L, h, a = S.larry, S.honey, S.adele
    nest_fe(S, scatter_t=-10.0, t=t)
    larry_on_back(S, LARRY_DOWN_FEET[0], LARRY_DOWN_FEET[1], math.pi, t, 1.0 - 0.7 * ease(lin(t, 0.6, 1.2)))
    fill_light(S, (2.4, 3.0, 0.9), (1.7, 3.35, 0.2), 40, 0.8)
    # 허니: 단지를 끌어안은 채 두 발로 걸어와 래리 머리맡에 서서 내려다봄 (3/4 카메라 쪽)
    hd = (LARRY_DOWN_FEET[0] - 0.5, 3.24)
    larry_face = (LARRY_DOWN_FEET[0] - 0.05, 3.15, FE_TOP + 0.12)
    tgt = face_dir(1.0, -0.55)
    HB.walk(S, h, (hd[0] - 0.4, hd[1] + 0.02), hd, -0.2, 0.55, t, rate=2.2, turn_to=tgt, z=FE_TOP)
    hug_jar(S, h, jar)
    loom = ease(lin(t, 0.6, 1.1))
    HB.lean(h, loom, 14)
    HB.look_at(h, larry_face, loom)
    S.expr(h, {"deadpan": 0.7, "angry": 0.3})
    if t > 3.45:   # 단지 안은 채 천천히 돌아서 걸어 나감
        HB.walk(S, h, hd, (hd[0] - 0.55, hd[1] + 0.05), 3.6, 4.8, t, rate=2.0, turn_from=tgt)
        hug_jar(S, h, jar)
        if t < 3.6:
            S.place(h, hd[0], hd[1], tgt, FE_TOP)
            hug_jar(S, h, jar)
    # 래리: 눈치 → 작게 '서비스야' (1.95) — 누운 채 손 까딱
    L.neck.rotation_euler = (R(100), 0, R(-25) * ease(lin(t, 0.8, 1.2)))
    if 1.2 < t < 1.9:
        L.neck.rotation_euler.z += R(12) * math.sin((t - 1.2) * 18)
    larry_arms(S, "r", (0, -25, 0), (-40, 0, 0), (30 * math.sin(t * 6) * (1.9 < t < 3.3), 0, 0))
    # 아델: 배로 엎드린 채 어질어질 (배경)
    S.place(a, 1.25, 3.18, face_dir(1, 0.3) + R(35), FE_TOP)
    S.adele_body(tilt=R(88), lift=0.125)
    adele_flips(a, 12, 12, 70, 70)
    a.head.rotation_euler = (R(-45), R(10) * math.sin(t * 4), 0)
    S.expr(a, {"sleepy": 0.6, "wide": 0.4})


# ================================================================ c22 — 병뚜껑 공증 / 제4조
CAM22 = Cam((-0.26, -0.55, 1.02), (-0.9, 1.05, 0.76), 30)   # 왼→오: 아델(테이블 위) / 래리(계약서 뒤) / 허니(소파)
T22_SLAM = 0.95
SLAM_ARM = (-35.0, -40.0, 75.0)


def _couch(S, t, jar_eat=True):
    from ep1_cuts import couch_scene
    jar, k = couch_scene(S, t)
    contract_state(S, k, clause4=True, stamp=t > T22_SLAM if t is not None else True)
    h = S.honey
    S.expr(h, {"deadpan": 1.0})
    HB.look_at(h, (HONEY_SEAT[0] - 0.05, HONEY_SEAT[1] - 0.25, 0.55), 1.0)
    if jar_eat:
        S.talk_override(h, chew(t, 1.4, 0.05, 0.18))
    return jar, k


def c22_pose(S, t):
    set_sill_plant(S, True)
    jar, k = _couch(S, t)
    debris_room(S)
    L, a, h = S.larry, S.adele, S.honey
    stamp = S.prop("bottlecap_stamp", key="c_stamp")
    up = back(lin(t, 0.15, 0.6))
    slam = ease(lin(t, T22_SLAM - 0.15, T22_SLAM)) ** 2
    lift = ease(lin(t, T22_SLAM + 0.35, T22_SLAM + 0.7))
    lp = (STAMP_SPOT[0] + 0.02, STAMP_SPOT[1] + 0.14)     # 계약서 뒤(테이블 뒤 끝)에 서서 카메라 쪽을 보고 쾅
    lt = face_dir(STAMP_SPOT[0] - lp[0], STAMP_SPOT[1] - lp[1])
    target_hand_z = TABLE_Z + 0.004 + 0.062

    def hand_at(pp, ax, ex):
        S.L.larry_pose(L, pp)
        larry_arms(S, "r", (ax, -10, 0), (ex, 0, 0), (0, 0, 0))
        S.bpy.context.view_layer.update()
        return L.hand_r.matrix_world.translation.copy()
    if "c22_slam" not in S.extra:
        S.place(L, lp[0], lp[1], lt, TABLE_Z)
        best = None
        for pp in (1.0, 0.85, 0.7, 0.55, 0.4):
            for ax in range(-60, 100, 10):
                for ex in range(-100, 10, 10):
                    w = hand_at(pp, ax, ex)
                    d = Vector((w.x - lp[0], w.y - lp[1], 0)).length
                    err = abs(w.z - target_hand_z) + 0.5 * max(0.0, 0.12 - d) + 0.2 * abs(1.0 - pp) * 0.1
                    if best is None or err < best[0]:
                        best = (err, pp, ax, ex, w.copy())
        err, pp, ax, ex, w = best
        root = (lp[0] + STAMP_SPOT[0] - w.x, lp[1] + STAMP_SPOT[1] - w.y)
        S.extra["c22_slam"] = (pp, ax, ex, root)
    pp, sax, sex, root = S.extra["c22_slam"]
    S.place(L, root[0], root[1], lt, TABLE_Z)
    if t < T22_SLAM - 0.15:
        P, AX, EX = 1.0, lerp(10, -150, up), lerp(-70, -20, up)
    elif t < T22_SLAM + 0.35:
        P, AX, EX = lerp(1.0, pp, slam), lerp(-150, sax, slam), lerp(-20, sex, slam)
    else:
        P, AX, EX = lerp(pp, 1.0, lift), lerp(sax, -130, lift), lerp(sex, -40, lift)
    hw = hand_at(P, AX, EX)
    S.L.larry_grab(L, "r", 0.85)
    rot = (0, 0, 0)
    if t > T22_SLAM + 0.35:
        rot = (R(160) * lift, R(10) * math.sin(t * 5) * lift, 0)
    off = Vector((0, 0, -0.062)) if t < T22_SLAM + 0.35 else Vector((0, 0, -0.062 * (1 - 2 * lift)))
    S.show(stamp, tuple(hw + off), rot)
    larry_arms(S, "l", (-20, 25, 0), (-70, 0, 0))
    larry_head = (root[0], root[1], TABLE_Z + 0.55)
    # 아델 (테이블 위 연단): 제4조! (1.2) — 날개로 계약서 탕탕 → '래리는 노크할 것!' 래리 삿대질
    S.expr(a, {"angry": 0.8, "smug": 0.2})
    HB.look_at(a, larry_head, 1.0)
    flick = hop(t, T22_SLAM, 0.15, 1.0)
    tap = max(0.0, math.sin((t - 1.3) * 2 * math.pi * 3.0)) * (1 if 1.3 < t < 2.2 else 0)
    tapk = HB.env(t, 1.2, 2.3, fade=0.12)
    HB.adele_flip(a, "r", up=25, fwd=lerp(40, 70, tap), amt=tapk)
    HB.adele_pose_point(a, "r", larry_head, HB.env(t, 2.3, 3.8, fade=0.15), look=False)
    HB.adele_pose_hands_on_hips(a, HB.env(t, 3.75, 5.3, fade=0.25))
    S.adele_body(tilt=R(14) * tap * tapk, lift=0.03 * flick)
    # 래리: 노크가 뭔데? (3.95) — 고개 갸웃, 양손 들어 어깨 으쓱
    if t > 3.8:
        q = back(lin(t, 3.85, 4.15))
        L.neck.rotation_euler = (R(76), R(-22) * q, R(-25) * q)
        larry_arms(S, "l", (-30 - 40 * q, 45 * q, 0), (-60, 0, 0))
        larry_arms(S, "r", (-100 + 50 * q, -45 * q, 0), (-60, 0, 0))
    # 아델 정지 → 천천히 카메라 봄 (5.3~) — 날개 툭 떨굼
    if t > 5.25:
        u = ease(lin(t, 5.3, 5.8))
        S.expr(a, {"deadpan": 1.0})
        HB.look_at(a, CAM22.loc, u)
    # 허니: 도장 소리에 눈만 한 번 흘끔 → 다시 꿀단지
    glance = HB.env(t, T22_SLAM, T22_SLAM + 0.9, fade=0.12)
    HB.look_at(h, (STAMP_SPOT[0], STAMP_SPOT[1], TABLE_Z), glance)
    # 노크가 뭔데? 뒤 허니도 카메라 한 번 (5.5~)
    HB.look_at(h, CAM22.loc, HB.env(t, 5.6, None, fade=0.2) * 0.8)


# ================================================================ c23 — 선물
A_SEAT = (-1.1, 1.62)          # 소파 왼쪽 방석 위에 선 아델 (허니 쪽을 봄)
PEB_SPOT = (-0.72, 1.5)
PEB_Z, PEB_SC = COUCH_Z + 0.015, 1.7   # 방석 위로 보이게, 잘 읽히게 조금 크게
      # 허니 옆 방석 위 (선물 자리)
CAM23_TWO = Cam((-0.78, -0.1, 0.96), (-0.78, 1.55, 0.8), 32)
CAM23_CU = Cam((-0.95, 0.62, 1.06), (-1.06, 1.6, 0.86), 34, 4.0, (-1.06, 1.6, 0.9))
JAR23 = (-0.16, 1.58)          # 꿀단지는 허니 오른쪽 방석 위에 (두 손이 자유롭게)


def couch_pair(S, t, jar=True):
    h, a = S.honey, S.adele
    base(S, window=0.3)
    HB.sit_at(S, h, HONEY_SEAT[0], HONEY_SEAT[1], COUCH_Z - 0.03, R(-22))
    sit_legs(h)
    at = cheat_face(A_SEAT, HONEY_SEAT, 0.5)
    S.place(a, A_SEAT[0], A_SEAT[1], at, COUCH_Z - 0.02)
    if jar:
        j = get_jar(S)
        S.show(j, (JAR23[0], JAR23[1], COUCH_Z - 0.03), (0, 0, R(20)))
    return at


def c23a_pose(S, t):
    set_sill_plant(S, True)
    debris_room(S)
    h, a = S.honey, S.adele
    at = couch_pair(S, t)
    peb = S.prop("shiniest_pebble", key="c_peb")
    S.expr(h, {"deadpan": 1.0})
    h_head = (HONEY_SEAT[0], HONEY_SEAT[1], COUCH_Z + 0.42)
    away_pt = (-2.4, 0.6, 1.1)
    # 아델 머뭇: 반 걸음 다가갔다(0.3) 물러섬(0.9) → 다시 (1.3) — 지느러미 꼼지락, 시선 회피
    inch = hop(t, 0.3, 0.5, 1.0) * 0.06 + 0.1 * ease(lin(t, 1.3, 1.6))
    S.place(a, A_SEAT[0] + inch, A_SEAT[1], at, COUCH_Z - 0.02)
    if 0.3 < t < 0.8 or 1.3 < t < 1.6:
        HB.adele_step(S, a, t * 2 * math.pi * 3.0, 0.6)
    fid = math.sin(t * 2 * math.pi * 1.8)
    HB.adele_flip(a, "l", up=10 + 6 * fid, fwd=35)
    HB.adele_flip(a, "r", up=10 - 6 * fid, fwd=35)
    S.expr(a, {"neutral": 0.6, "sleepy": 0.4})
    shy = ease(lin(t, 0.1, 0.4))
    HB.look_at(a, h_head, 0.5 * (1 - shy))
    HB.look_at(a, away_pt, 0.5 * shy)
    # 돌: 부리에 물고 있다가 (1.7~2.0) 몸 숙여 허니 옆에 톡 → 고개 홱 돌림
    put = ease(lin(t, 1.65, 2.0))
    if t < 2.0:
        S.show(peb, (0.0, -0.13, -0.03), (0, 0, 0), parent=a.head, scale=PEB_SC)
        HB.look_at(a, (PEB_SPOT[0], PEB_SPOT[1], COUCH_Z), put)
        S.adele_body(tilt=R(30) * put)
    else:
        p = PEB_SPOT
        S.show(peb, (p[0], p[1], PEB_Z + hop(t, 2.0, 0.15, 0.01)), (0, 0, R(30)), scale=PEB_SC)
        up_ = ease(lin(t, 2.0, 2.3))
        S.adele_body(tilt=R(30) * (1 - up_))
        HB.look_at(a, away_pt, back(lin(t, 2.05, 2.3)))
        HB.adele_pose_arms_crossed(a, 0.5 * ease(lin(t, 2.2, 2.6)))
    # 허니: 돌 내려다봄 (2.3) → 아델 봄 "이거 네 돌이야?" (2.75) — 앞발로 돌 가리킴
    look_peb = ease(lin(t, 2.2, 2.5)) * (1 - ease(lin(t, 2.6, 2.9)))
    look_a = ease(lin(t, 2.6, 2.9))
    HB.look_at(h, (PEB_SPOT[0], PEB_SPOT[1], COUCH_Z), look_peb)
    HB.look_at(h, (A_SEAT[0], A_SEAT[1], COUCH_Z + 0.5), look_a)
    if t > 2.6:
        h.neck.rotation_euler.y += R(-8) * look_a
    HB.point(h, "l", (PEB_SPOT[0], PEB_SPOT[1], COUCH_Z + 0.02), beat(t, 2.75, 4.2) * 0.8, look=False)
    # "……이제 아니지." (5.25) — 더 작아짐, 날개 모음, 눈 내리깜
    if t > 5.0:
        sm = ease(lin(t, 5.0, 5.4))
        S.expr(a, {"sleepy": 0.5, "neutral": 0.3, "smug": 0.2})
        a.body.scale = (1 - 0.05 * sm, 1 - 0.05 * sm, 1 - 0.06 * sm)
        a.head.rotation_euler.x += R(10) * sm


def c23b_pose(S, t):
    set_sill_plant(S, True)
    debris_room(S)
    h, a = S.honey, S.adele
    at = couch_pair(S, t)
    S.place(a, A_SEAT[0] + 0.1, A_SEAT[1], at, COUCH_Z - 0.02)
    peb = S.prop("shiniest_pebble", key="c_peb")
    S.show(peb, (PEB_SPOT[0], PEB_SPOT[1], PEB_Z), (0, 0, R(30)), scale=PEB_SC)
    S.expr(h, {"deadpan": 1.0})
    HB.look_at(h, (A_SEAT[0], A_SEAT[1], COUCH_Z + 0.5), 1.0)
    away_pt = (-2.4, 0.6, 1.1)
    # 내레이션(0.3~5.0): 수줍게 고개 돌린 채 → (2.2) 눈만 휙 / 좌우 두리번 (3.0~4.6) → 천장 (4.8)
    S.expr(a, {"sleepy": 0.5, "neutral": 0.3, "smug": 0.2})
    a.body.scale = (0.95, 0.95, 0.94)
    HB.adele_pose_arms_crossed(a, 0.5)
    HB.look_at(a, away_pt, 1.0)
    if t > 2.0:
        S.expr(a, {"wide": ease(lin(t, 2.0, 2.3)), "sleepy": 0.5 * (1 - ease(lin(t, 2.0, 2.3)))})
    if t > 2.8:
        scan = math.sin((t - 2.8) * 2 * math.pi * 0.7) * (1 - ease(lin(t, 4.4, 4.7)))
        k = ease(lin(t, 2.8, 3.1))
        a.head.rotation_euler.z = lerp(a.head.rotation_euler.z, R(40) * scan, k)
        a.head.rotation_euler.x = lerp(a.head.rotation_euler.x, R(-10), k)
    up = ease(lin(t, 4.6, 5.0))
    if t > 4.6:
        a.head.rotation_euler.x = lerp(a.head.rotation_euler.x, R(-48), up)
        a.head.rotation_euler.z = lerp(a.head.rotation_euler.z, R(-10), up)
        S.expr(a, {"wide": 1 - up, "angry": up})
    # 누구야 저거! (5.25): 천장 향해 날개 흔들며 삿대질, 깃털 곤두
    if t > 5.15:
        y = back(lin(t, 5.15, 5.35), 2.0)
        shake = math.sin(t * 2 * math.pi * 6) * (1 if t < 6.6 else 0.3)
        HB.adele_pose_point(a, "r", (-0.8, 1.2, 2.6), y, look=False)
        HB.adele_flip(a, "l", up=70 + 40 * y + 15 * shake, fwd=20, amt=y)
        HB.adele_flip(a, "r", up=120 + 15 * shake, fwd=20, amt=0.3 * y)
        a.body.scale = (1 + 0.1 * y, 1 + 0.1 * y, 1 + 0.06 * y)
        S.adele_body(tilt=R(-14) * y, lift=0.02 * abs(shake) * (t < 6.6))
        S.expr(a, {"angry": 1.0})
        a.head.rotation_euler = (R(-50) + R(4) * shake, 0, R(-10) + R(8) * shake)
    # 끝(7.0): 꿀꺽 — 아델 고개가 소리 쪽(허니)으로 꿈틀
    if t > 7.05:
        a.head.rotation_euler.z += R(-25) * ease(lin(t, 7.05, 7.25))


def c23c_pose(S, t):
    set_sill_plant(S, True)
    debris_room(S)
    h, a = S.honey, S.adele
    at = couch_pair(S, t)
    S.place(a, A_SEAT[0] + 0.1, A_SEAT[1], at, COUCH_Z - 0.02)
    S.expr(h, {"deadpan": 1.0})
    # 허니: 입 우물우물 (돌!) — 아델 쪽을 무심히, '선물이잖아.'에 어깨 으쓱
    if t < 2.9 or t > 4.7:
        S.talk_override(h, chew(t, 1.7, 0.08, 0.2))
    HB.look_at(h, (A_SEAT[0], A_SEAT[1], COUCH_Z + 0.5), 0.6)
    HB.shrug(h, beat(t, 2.95, 4.3) * 0.7)
    HB.look_at(h, CAM23_TWO.loc, HB.env(t, 4.8, None, fade=0.2) * 0.7)
    # 아델: 천장 노려보던 자세 → 돌아봄 (0.3) → 빈자리 (0.6~1.0) → 허니 (1.1) 더블테이크
    turn = ease(lin(t, 0.25, 0.55))
    down = ease(lin(t, 0.6, 0.85)) * (1 - ease(lin(t, 1.0, 1.25)))
    at_h = ease(lin(t, 1.0, 1.25))
    h_head = (HONEY_SEAT[0], HONEY_SEAT[1], COUCH_Z + 0.42)
    a.head.rotation_euler = (lerp(R(-48), 0, turn), 0, lerp(R(-10), 0, turn))
    HB.look_at(a, (PEB_SPOT[0], PEB_SPOT[1], COUCH_Z), down)
    HB.look_at(a, h_head, at_h)
    rise = 1 - ease(lin(t, 0.15, 0.5))
    HB.adele_flip(a, "l", up=110 * rise + 15, fwd=20 * rise)
    HB.adele_flip(a, "r", up=110 * rise + 15, fwd=20 * rise)
    S.expr(a, {"angry": 1 - turn, "wide": turn})
    if t > 1.15:
        S.expr(a, {"deadpan": 0.5, "shock": 0.5})
        HB.adele_pose_point(a, "r", (h_head[0], h_head[1], h_head[2] - 0.1), beat(t, 1.3, 2.6) * 0.8, look=False)
    # "선물이잖아." (2.95) 뒤: 아델 허탈하게 쭈그러듦 (4.9~) → 카메라 봄
    if t > 4.8:
        sag = ease(lin(t, 4.8, 5.3))
        a.body.scale = (1 + 0.05 * sag, 1 + 0.05 * sag, 1 - 0.12 * sag)
        adele_flips(a, 4, 4, 0, 0)
        HB.look_at(a, CAM23_TWO.loc, sag)
        S.expr(a, {"deadpan": 1.0})
        a._force_blink = 0.55 * sag


# ================================================================ c24 — 밤: 붙어 자기
CAM24_WIDE = Cam((1.55, 0.7, 0.86), (2.05, 1.8, 0.8), 26, 4.0, (2.0, 1.72, 0.75))   # 잠 못 드는 아델 (둥지) — 코골이는 화면 밖
CAM24_TWO = Cam((-0.8, -0.1, 0.96), (-0.78, 1.55, 0.8), 32, 5.6, (-0.75, 1.55, 0.8))
CAM24_PLANT = Cam((0.76, 2.12, 0.93), (0.85, 2.55, 0.86), 45, 2.8, (0.85, 2.55, 0.86))
NEST_CHAIR = (2.02, 1.735, 0.485)
A_FAR = (-1.05, 1.62)
A_SNUG = (-0.8, 1.6)


def honey_sleep(S, t, eyes=1.0):
    """소파에 앉은 채 잠든 허니: 손은 무릎 위, 고개 갸웃 (아델 쪽으로 기욺), 숨."""
    h = S.honey
    HB.sit_at(S, h, HONEY_SEAT[0], HONEY_SEAT[1], COUCH_Z - 0.03, R(-22))
    sit_legs(h)
    br = math.sin(t * 2 * math.pi * 0.28)
    h.hips.scale = (1 + 0.012 * br, 1 + 0.012 * br, 1)
    HB.head(h, up=-8, roll=-20, turn=-12)
    h.neck.rotation_euler.x += R(2) * br
    S.expr(h, {"sleepy": 1.0})
    h._force_blink = eyes
    return h


def c24a_pose(S, t):
    base(S, window=0.0)
    set_sill_plant(S, True)
    debris_room(S)
    h, a = S.honey, S.adele
    honey_sleep(S, t)
    ne = S.prop("pebble_nest", key="c_chair_nest", center=(0, 0, 0), n=60, inner=0.09, outer=0.21, seed=5)
    S.show(ne, NEST_CHAIR, (0, 0, 0))
    S.place(a, NEST_CHAIR[0] - 0.02, NEST_CHAIR[1] - 0.02, face_dir(-0.6, -1), NEST_CHAIR[2] + 0.01)
    S.expr(a, {"wide": 0.6, "neutral": 0.4})
    # 잠 못 드는 아델: 눈 깜빡, 고개 소파(코골이) 쪽 → 한숨 (몸 들썩, 날개 툭)
    look = ease(lin(t, 1.0, 1.6))
    HB.look_at(a, (HONEY_SEAT[0], HONEY_SEAT[1], 0.9), look * 0.9)
    sigh = hop(t, 2.4, 0.9, 1.0)
    S.adele_body(lift=0.012 * sigh, tilt=R(-4) * sigh)
    HB.adele_flip(a, "l", up=8 + 14 * sigh, fwd=5)
    HB.adele_flip(a, "r", up=8 + 14 * sigh, fwd=5)
    a._force_blink = 1.0 if 0.6 < t < 0.72 else None


def c24b_pose(S, t):
    base(S, window=0.0)
    fill_light(S, (-1.0, 0.9, 1.1), (-1.0, 1.65, 0.55), 6, 0.8, color=(1.0, 0.72, 0.45))
    set_sill_plant(S, True)
    debris_room(S)
    h, a = S.honey, S.adele
    honey_sleep(S, t, eyes=1.0)
    at = cheat_face(A_FAR, HONEY_SEAT, 0.45)
    h_head = (HONEY_SEAT[0], HONEY_SEAT[1], COUCH_Z + 0.4)
    # 아델: 방석 위에 서서 조심스레 "허니… 자? 펭귄은 붙어 자거든." (0.35)
    pull = back(lin(t, 3.85, 4.15), 1.5)
    px = lerp(A_FAR[0], A_SNUG[0], pull)
    py = lerp(A_FAR[1], A_SNUG[1], pull)
    S.place(a, px, py, at, COUCH_Z - 0.02)
    S.expr(a, {"neutral": 0.6, "sleepy": 0.4})
    fid = math.sin(t * 2 * math.pi * 1.5)
    HB.adele_flip(a, "l", up=10 + 5 * fid, fwd=35)
    HB.adele_flip(a, "r", up=10 - 5 * fid, fwd=35)
    HB.look_at(a, h_head, 0.8)
    a.head.rotation_euler.y += R(-10) * math.sin(t * 0.8)
    # 허니: 눈 번쩍(3.2) → 말없이 왼팔로 아델을 휙 끌어당김(3.55~3.85) → 팔 두른 채 고개 얹고 다시 잠
    if t > 3.2:
        h._force_blink = 0.0 if t < 4.6 else 1.0
        S.expr(h, {"deadpan": 1.0} if t < 4.6 else {"sleepy": 1.0})
        wake = HB.env(t, 3.2, 4.5, fade=0.15)
        HB.head(h, up=0, roll=0, turn=-35, amt=wake)
        hook = ease(lin(t, 3.4, 3.6))
        # 아델 어깨 너머(반대쪽 옆구리)로 팔 두르기
        S.bpy.context.view_layer.update()
        ab = a.body.matrix_world.translation
        tgt = (ab.x + 0.02, ab.y + 0.07, ab.z + 0.2)     # 아델 등 뒤 어깨 (팔 두르기)
        reach_world(h, "l", tgt, amt=hook, pole=(1.0, 0.6, 0.2))
        if t > 4.2:
            drape = ease(lin(t, 4.2, 4.6))
            HB.head(h, up=-12, roll=-24, turn=-25, amt=drape)
    if t > 3.85:
        S.expr(a, {"shock": 1 - ease(lin(t, 4.2, 4.6)), "sleepy": ease(lin(t, 4.2, 4.6))})
        S.adele_body(roll=R(-10) * hop(t, 3.85, 0.3, 1.0))
        if t > 4.4:
            a._force_blink = 0.9
            S.expr(a, {"sleepy": 0.6, "smug": 0.4})
            HB.look_at(a, h_head, 0.3)
            a.head.rotation_euler.y += R(14)          # 허니 어깨에 기대듯
            HB.adele_flip(a, "l", up=6, fwd=20)
            HB.adele_flip(a, "r", up=6, fwd=20)
    # 뿌우욱 (5.9): 허니 엉덩이 쪽(방석)에서 초록 안개
    if t > 5.85:
        u = ease(lin(t, 5.85, 7.0))
        rear = Vector((HONEY_SEAT[0] + 0.05, HONEY_SEAT[1] + 0.1, COUCH_Z + 0.06))
        stink_cloud(S, (rear.x - 0.15 * u, rear.y - 0.05, rear.z + 0.08 * u), u, t, spread=0.32, rise=0.16, density=7.0, size=1.7)
        h.root.location.z += 0.012 * hop(t, 5.85, 0.2, 1.0)
        S.adele_body(lift=0.02 * hop(t, 5.95, 0.15, 1.0))
        a._force_blink = None if t > 6.1 else 0.9
        if t > 6.1:
            S.expr(a, {"wide": 1.0})
            HB.look_at(a, (rear.x, rear.y, rear.z), 0.6)


def c24c_pose(S, t):
    base(S, window=0.0)
    set_sill_plant(S, False)
    debris_room(S)
    q = math.floor(t * 8) / 8
    w = ease(lin(q, 0.3, 2.2))
    plant_state(S, w, t)
    stink_cloud(S, (0.75, 2.45, 0.82), 0.6 + 0.4 * ease(lin(t, 0, 2.5)), t, spread=0.2, rise=0.06, density=2.0)


def c24d_pose(S, t):
    base(S, window=0.0)
    fill_light(S, (-1.0, 0.9, 1.1), (-1.0, 1.65, 0.55), 6, 0.8, color=(1.0, 0.72, 0.45))
    set_sill_plant(S, True)
    debris_room(S)
    h, a = S.honey, S.adele
    honey_sleep(S, t, eyes=1.0)
    HB.head(h, up=-12, roll=-24, turn=-25)
    S.expr(h, {"sleepy": 0.5, "smug": 0.5})
    stink_cloud(S, (HONEY_SEAT[0] - 0.1, HONEY_SEAT[1] - 0.05, COUCH_Z + 0.22), 1.0, t, spread=0.4, rise=0.18, density=6.0, size=1.7)
    at = cheat_face(A_FAR, HONEY_SEAT, 0.45)
    # 허니 팔은 아델을 두른 채 (아델이 빠져나가면 툭 떨어짐)
    S.bpy.context.view_layer.update()
    # 눈테 최대, 숨 참기 (몸 살짝 팽창, 부들부들)
    hold_ = 0.04 * ease(lin(t, 0.0, 0.4))
    tr = 0.006 * math.sin(t * 2 * math.pi * 9)
    S.place(a, A_SNUG[0] + tr, A_SNUG[1], at, COUCH_Z - 0.02)
    a.body.scale = (1 + hold_, 1 + hold_, 1 + hold_ * 0.5)
    S.expr(a, {"wide": 1.0})
    HB.adele_flip(a, "l", up=4, fwd=10)
    HB.adele_flip(a, "r", up=4, fwd=10)
    HB.look_at(a, (HONEY_SEAT[0], HONEY_SEAT[1], COUCH_Z + 0.4), 0.5)
    # "……혼자 잘게." (0.75) — 천천히 카메라 쪽으로 고개
    if t > 0.6:
        HB.look_at(a, CAM24_TWO.loc, ease(lin(t, 0.6, 1.1)))
        S.expr(a, {"deadpan": 0.6, "wide": 0.4})
    release = ease(lin(t, 2.5, 2.8))
    if t < 2.45:
        S.bpy.context.view_layer.update()
        ab = a.body.matrix_world.translation
        reach_world(h, "l", (ab.x + 0.02, ab.y + 0.07, ab.z + 0.2), amt=1.0, pole=(1.0, 0.6, 0.2))
    else:
        reach_world(h, "l", (A_SNUG[0] + 0.05, A_SNUG[1], COUCH_Z + 0.04), amt=1.0 - 0.3 * release,
                    pole=(1.0, 0.6, 0.2))
    # 배로 철퍼덕 (2.55) → 방석 위를 쭈욱 → 팔걸이 넘어 화면 밖 (-x)
    if t > 2.45:
        flop = back(lin(t, 2.45, 2.65), 1.2)
        s = ease(lin(t, 2.7, 3.6)) ** 1.6
        px = lerp(A_SNUG[0], -2.2, s)
        z = COUCH_Z - 0.02 + 0.22 * ease(lin(px, -1.6, -1.8)) * (1 if px < -1.6 else 0)
        S.place(a, px, A_SNUG[1], face_dir(-1, 0), z)
        S.adele_body(tilt=R(86) * flop, lift=0.125 * flop)
        adele_flips(a, 12, 12, 70, 70)
        a.head.rotation_euler = (R(-45), 0, 0)
        a.body.scale = (1, 1, 1)
        S.expr(a, {"deadpan": 1.0})


# ================================================================ c25 — 방향제 3달러 → 5달러
CAM25 = Cam((HOLE_X + 0.04, 1.55, 0.36), (HOLE_X, 2.5, 0.36), 46, 4.0, (HOLE_X, 2.6, 0.36))


def c25_pose(S, t):
    base(S, window=0.12)
    set_sill_plant(S, True)
    debris_room(S)
    L = S.larry
    fill_light(S, (HOLE_X + 0.15, 1.85, 0.75), (HOLE_X, 2.5, 0.3), 9, 0.6, color=(1.0, 0.75, 0.5))
    # 래리: 비상계단에서 구멍으로 상체를 들이밂 (얼굴 -Y)
    pop = back(lin(t, 0.15, 0.45), 1.6)
    S.L.larry_pose(L, 0.55)
    y = lerp(3.25, 2.68, pop)
    S.place(L, HOLE_X, y, 0.0, FE_TOP - 0.03)
    L.neck.rotation_euler = (R(30), 0, R(6) * math.sin(t * 3))
    can = freshener(S)
    larry_arms(S, "r", (-55, -10, 0), (-50, 0, 0), (10, 0, 0))
    larry_arms(S, "l", (-20, 10, 0), (-40, 0, 0))
    S.show(can, (0.0, -0.005, -0.01), (R(90), 0, 0), parent=L.hand_r)
    if 0.8 < t < 2.9:
        L.wrist_r.rotation_euler.x = R(10) + R(18) * math.sin((t - 0.8) * 2 * math.pi * 2.2)
    sniff = hop(t, 3.15, 0.25, 1.0)
    L.neck.rotation_euler.x += R(-12) * sniff
    wet = ease(lin(t, 3.4, 4.6))
    if t > 3.4:
        L.neck.rotation_euler = (R(30) + R(8) * wet, 0, R(2) * math.sin(t * 40) * wet)
        for e in L.ears:
            e.rotation_euler.x = R(-10) - R(30) * wet
    larry_tears(S, wet, t)
    if t > 4.6:
        L.wrist_r.rotation_euler.x = R(14) * math.sin((t - 4.6) * 14) * (1 - lin(t, 4.6, 5.8))
    stink_cloud(S, (HOLE_X + 0.25, 2.25, 0.3), 0.45, t, spread=0.3, rise=0.1, density=0.3)



# ================================================================ 컷 목록
_RAW = [
    Cut("c20", 9.0, c20_pose, CAM20,
        lines=[("l040", T20_LINE_A), ("l041", T20_LINE_H), ("l042", T20_SARKO)],
        cues=[(8.4, "laugh", 2.4)],
        sfx=[(0.1, "sniff"), (0.45, "sniff"), (T20_DIG0, "scrub", 2.6), (1.0, "bricks"), (1.6, "bricks"),
             (2.3, "bricks"), (2.9, "bricks"), (1.45, "thud"), (2.1, "thud"), (2.75, "thud"), (0.15, "step"),
             (0.45, "step"), (0.75, "step"), (T20_DIVE, "whoosh"), (T20_DIVE + 0.35, "bricks"),
             (T20_DIVE + 0.5, "scrub", 1.6), (T20_SARKO + 0.02, "flap")],
        note="벽돌 벽 파기 / 창문 바로 옆이잖아! / 창문은 느려. / 엉덩이 씰룩 / Hey! 소음!"),
    Cut("c21a", 4.4, c21a_pose, CAM21A,
        lines=[],
        cues=[(1.9, "laugh", 2.2)],
        sfx=[(0.0, "slurp", 0.7), (T21_POP - 0.08, "bricks"), (T21_POP, "wood_crack"),
             (T21_POP + 0.3, "thud"), (T21_ADELE, "flap"), (T21_ADELE + 0.03, "bricks")],
        note="비상계단 와이드: 장물 둥지에서 꿀 핥는 래리 / 벽돌 펑, 허니·아델 머리 쏙 / 정적"),
    Cut("c21a2", 5.4, c21a2_pose, CAM21A2,
        lines=[("l043", 0.62)],
        cues=[(2.3, "big_laugh", 2.6), (2.85, "applause", 2.6)],
        sfx=[(0.5, "slurp", 0.2)],
        note="역방향: ……노크 좀 하시지? → 혼자 짝, 짝, 짝"),
    Cut("c21b", 6.0, c21b_pose, c21b_cam,
        lines=[("l044", T_YELL)],
        cues=[(T_HIT + 0.35, "laugh", 2.6)],
        sfx=[(0.05, "flap"), (0.4, "thud"), (T_YELL, "squawk"), (T_YELL + 0.1, "flap")]
            + [(T_CHG0 + 0.12 * k, "step") for k in range(6)]
            + [(T_SLIP, "splash"), (T_SLIP + 0.05, "whoosh"), (T_FLOP + 0.1, "thud"), (T_FLOP + 0.12, "slide_down"),
               (T_HIT, "bowling_strike"), (T_HIT + 0.1, "pebble_clatter"), (T_HIT + 0.55, "thud"),
               (T_HIT + 0.7, "pebble_clatter"), (T_HIT + 0.75, "step"), (4.3, "step"), (4.6, "step")],
        note="덤벼!! → 꿀 밟고 미끄덩 → 배 터보건 → 래리 스트라이크 → 허니 단지 회수"),
    Cut("c21c", 5.0, c21c_pose, CAM21C,
        lines=[("l045", 1.95)],
        cues=[(3.45, "laugh", 2.4)],
        sfx=[(0.1, "step"), (0.35, "step")],
        note="누운 래리를 내려다보는 허니 / ……서비스야."),
    Cut("c22", 7.0, c22_pose, CAM22,
        lines=[("l046", 1.25), ("l047", 3.95)],
        cues=[(5.45, "laugh", 2.4)],
        sfx=[(0.2, "whoosh"), (T22_SLAM, "stamp"), (T22_SLAM + 0.02, "thud"), (1.6, "thud"), (1.85, "thud")],
        note="병뚜껑 도장 쾅 / 제4조! 래리는 노크할 것! / 노크가 뭔데?"),
    Cut("c23a", 7.0, c23a_pose, CAM23_TWO,
        lines=[("l048", 2.75), ("l049", 5.3)],
        cues=[(6.75, "chuckle", 1.6)],
        sfx=[(2.02, "pebble_clatter"), (2.08, "thud")],
        note="아델 머뭇머뭇 → 반질반질한 돌 선물 (안 보고) / 이거 네 돌이야? / ……이제 아니지."),
    Cut("c23b", 7.4, c23b_pose, CAM23_CU,
        lines=[("l050", 0.3), ("l051", 5.25)],
        cues=[(6.6, "laugh", 2.2)],
        sfx=[(5.2, "flap"), (5.25, "squawk"), (7.05, "gulp")],
        note="다큐 내레이션 → 천장 노려보며 누구야 저거! / 꿀꺽"),
    Cut("c23c", 6.4, c23c_pose, CAM23_TWO,
        lines=[("l052", 1.35), ("l053", 2.95)],
        cues=[(4.85, "laugh", 2.6)],
        sfx=[(0.0, "chew", 2.8), (4.7, "chew", 1.0)],
        note="빈자리 / ……먹었어? / 선물이잖아."),
    Cut("c24a", 3.4, c24a_pose, CAM24_WIDE, light="night",
        lines=[],
        cues=[],
        sfx=[(0.2, "snore", 3.0)],
        note="밤 와이드: 소파의 허니, 둥지의 아델 / 조용"),
    Cut("c24b", 7.4, c24b_pose, CAM24_TWO, light="night",
        lines=[("l054", 0.35)],
        cues=[(6.3, "laugh", 1.6)],
        sfx=[(0.0, "snore", 1.0), (3.85, "whoosh"), (3.92, "thud"), (3.95, "flap"), (5.9, "fart")],
        note="허니… 자? 펭귄은 붙어 자거든. → 말없이 끌어당김 → 따뜻 → 뿌우욱"),
    Cut("c24c", 2.6, c24c_pose, CAM24_PLANT, light="night",
        lines=[],
        cues=[(0.6, "laugh", 2.0)],
        sfx=[(0.3, "wilt")],
        note="창틀 화분 저속촬영 시듦"),
    Cut("c24d", 4.6, c24d_pose, CAM24_TWO, light="night",
        lines=[("l055", 0.75)],
        cues=[(3.4, "laugh", 2.4)],
        sfx=[(2.5, "thud"), (2.7, "slide_down"), (3.3, "whoosh"), (3.9, "thud")],
        note="……혼자 잘게. → 배로 쭈욱 퇴장"),
    Cut("c25", 7.4, c25_pose, CAM25, light="night",
        lines=[("l056", 0.7), ("l057", 4.75)],
        cues=[(6.15, "applause", 2.4), (6.2, "big_laugh", 2.8)],
        sfx=[(0.15, "bricks"), (3.15, "sniff"), (3.35, "sniff")],
        note="벽 구멍 래리 / 방향제 있어. 3달러. / 킁, 눈물 / ……5달러."),
]


# ================================================================ 리타임 (편집 템포)
# 각 컷의 '빈 박자'를 줄여 대본 길이에 맞춘다. knots = [(새 시각, 원래 시각), ...] 구간 선형.
# 대사가 놓인 구간은 기울기 1 (립싱크 그대로), 대사 없는 동작/뜸 구간만 빠르게.
def _piece(knots, x, src, dst):
    if x <= knots[0][src]:
        return knots[0][dst] + (x - knots[0][src])
    for a, b in zip(knots, knots[1:]):
        if x <= b[src]:
            u = (x - a[src]) / max(1e-9, b[src] - a[src])
            return a[dst] + u * (b[dst] - a[dst])
    return knots[-1][dst] + (x - knots[-1][src])


def _retime(c, dur, knots=None):
    knots = knots or [(0.0, 0.0)]
    f = lambda t: _piece(knots, t, 0, 1)      # 새 → 원래
    g = lambda t: _piece(knots, t, 1, 0)      # 원래 → 새
    pose0, cam0 = c.pose, c.cam

    def pose(S, t):
        return pose0(S, f(t))
    cam = (lambda S, t: cam0(S, f(t))) if callable(cam0) else cam0

    def ev(lst, k):
        out = []
        for e in lst:
            nt = g(e[k])
            if nt < -0.05 or nt >= dur - 0.05:
                continue
            e = list(e)
            e[k] = round(max(0.0, nt), 3)
            out.append(tuple(e))
        return out
    return Cut(c.id, dur, pose, cam, set=c.set, light=c.light, lines=ev(c.lines, 1), cues=ev(c.cues, 0),
               sfx=ev(c.sfx, 0), music=c.music, note=c.note)


_RT = {
    "c20": (8.15, [(0, 0), (3.05, 3.05), (3.6, 3.85), (5.6, 5.85), (6.2, 6.75)]),
    "c21a": (3.2, None),
    "c21a2": (4.4, None),
    "c21b": (5.3, [(0, 0), (3.7, 3.7), (5.2, 5.75)]),
    "c21c": (4.0, [(0, 0), (1.2, 1.2), (1.6, 1.95)]),
    "c22": (6.2, None),
    "c23a": (6.4, [(0, 0), (1.0, 1.6)]),
    "c23b": (7.25, None),
    "c23c": (5.45, [(0, 0), (1.1, 1.35)]),
    "c24a": (2.0, [(0, 0.8), (2.0, 3.3)]),
    "c24b": (6.4, [(0, 0), (4.6, 4.6), (5.5, 5.85)]),
    "c24c": (2.1, [(0, 0), (2.1, 2.6)]),
    "c24d": (4.0, None),
    "c25": (6.6, None),
}
CUTS = [_retime(c, *_RT[c.id]) if c.id in _RT else c for c in _RAW]
for _c in CUTS:
    if _c.id == "c24a":
        _c.sfx = [(0.0, "snore", 2.0)]

