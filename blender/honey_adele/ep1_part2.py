"""1화 파트 2 — 2막(꿀단지 3단계 보안) · 클라이맥스(비상계단) · 결말(서명) · 태그(밤). 새 대본 (series/ep1.md 컷 11~27).

컷 id 는 c50 부터 (ep1_cuts 의 1막 컷과 겹치지 않게). 대사 시작 시각은 실제 음성 길이(build/ep1/voice/*.wav)로
seq() 가 앞 대사 끝 + 간격으로 계산한다 → 대사 간격이 곧 편집 템포. 동작 타이밍은 그 시각들에 묶어 둔다.

(c11 범퍼 "보안 1단계!" 는 ep1_cuts 담당. c61·c65 범퍼는 ep1_cuts.bumper_cut 공용 외경을 쓴다.)
c51  냉장고     자물쇠 세 개 → 발톱 하나 딸깍딸깍딸깍 → 열렸어 / 어떻게?! / 포스트잇(인서트) / 미래의 나 / 나도 읽었어
c52  선반       보안 2단계! 닿아 봐라! / 조약돌 계단 쌓기 / 그거 내 돌이야!! / 계단이야.
c53  붕괴       계단 철거! → 젠가 와르르 → 틸트 업 한 발톱 매달려 꿀 / 왜 안 떨어져?! / 다 먹고 떨어질게 / 빨리 먹어! → 철퍼덕 / ……계획된 거야.
c54  고무뱀     보안 3단계! 뱀이다! / 머리 물어뜯고 맛없어. → 널빤지 쿵(OOH) / 첫날에 죽지 마! / 월세 반은?!…
c55  가슴 위    제일 작은 돌 / 펭귄은 혼자 못 잔단 말이야(AWW) / 드르렁. / 잤어. / 고무뱀이잖아! / 습관이야. / 돌 취소.
c56  둥지       최종 단계! 돌 속에 꿀! / 완벽한 보안이야—(OOH) / 왜 우~ 해? → 창틈 래리 손이 돌·단지 쓸어 가고 빠이빠이
c57  빈 둥지    꿀 없어 / 내 돌 절반도 / 너 먹었지! / 돌은 안 먹어. ⏸ ……아직. / 래리야. / 근데 왜 말 안 했어?! / 상관없었어. ……꿀 전엔.
c58  벽 파기    창문 바로 옆이잖아! / 창문은 느려. / 사르코: 그거 내력벽이야!
c59  비상계단   ……노크 좀 하시지? / 벽에 했어. / 그거 내 돌이야? 그것도…? / ……그건 허니 꿀이야! / 덤벼!!
c60  스트라이크 멈춰, 멈춰… / 오지 마— / 꿀 반 통 남았어. 3달러— ⏸ ……무료 나눔이야.
c61  범퍼(노을) 프리랩 "제4조!"
c62  계약서     래리는 노크할 것! / (병뚜껑 쾅) 노크가 뭔데?
c63  선물       ……남는 돌이야. / 네 돌이야? / ……이제 아니지.(AWW) → 꿀꺽 / ……먹었어? / 선물이잖아.
c64  다큐       내레이터 / 누구야 저거! ……근데 진짜야? / 아니.
c65  범퍼(밤)   프리랩 "허니…… 자?"
c66  밤 소파    펭귄은 붙어 자거든 / ……와. / 따뜻해…점점 더? → 뿌우욱 → 화분 시듦 / 화분 죽었어 / 원래 시들했어 / ……혼자 잘게.
c67  벽 구멍    방향제 3달러! / ……30달러. / 사르코: 두 개 줘! / 나도 하나. / 넌 100달러. / (뿌욱) ……공짜. → 래리 기절, 암전

이 모듈이 만든 소품은 S._props 에 등록해 매 프레임 엔진이 무대 밖으로 치운다. 벽 구멍(boolean)은 c58 전 컷에서는 꺼 둔다.
"""
import json
import math
import os
import random

try:
    import bpy  # noqa: F401
    from mathutils import Vector, Matrix, Euler
except ImportError:      # timeline_only 등 bpy 없는 환경
    Vector = Matrix = Euler = None

from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, hop, wobble
import honey_biped as HB

R = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = "/home/user/dejalal/build/ep1/voice"
LINES_JSON = "/home/user/dejalal/build/ep1/lines.json"


# ================================================================ 대사 길이 / 배치
def _load_meta():
    try:
        return {d["id"]: d for d in json.load(open(LINES_JSON))}
    except Exception:
        return {}


_META = _load_meta()
_DUR = {}


def D(lid):
    """대사 음성 길이(초)."""
    if lid not in _DUR:
        try:
            import soundfile as sf
            i = sf.info(os.path.join(VOICE, f"{lid}.wav"))
            _DUR[lid] = i.frames / i.samplerate
        except Exception:
            _DUR[lid] = 0.5 + 0.16 * len(_META.get(lid, {}).get("text", ""))
    return _DUR[lid]


CLIP_PAD = 0.07


def seq(spec):
    """spec = [(lid, gap), ...]: 첫 항목 gap = 컷 안 절대 시작, 이후 gap = 앞 대사 끝에서의 간격(음수 = 겹침).
    반환 (lines, start{lid}, end{lid})."""
    out, st, en = [], {}, {}
    t = 0.0
    for i, (lid, g) in enumerate(spec):
        if i > 0 and g > 0:     # 들리는 간격 기준: 클립 앞뒤 무음(~0.13초) 중 CLIP_PAD 만큼 뺀다 (ep1_cuts.CLIP_PAD 와 같음)
            g = max(0.03, g - CLIP_PAD)
        s = round(g if i == 0 else t + g, 3)
        out.append((lid, s))
        st[lid] = s
        en[lid] = s + D(lid)
        t = en[lid]
    return out, st, en


def sched(t, plan):
    """plan = [(t0, value), ...] (t0 오름차순) → t 에서 유효한 value."""
    v = plan[0][1]
    for t0, val in plan:
        if t >= t0:
            v = val
    return v


# ================================================================ ep1_cuts 공용 (없으면 여기서 정의)
def _e1():
    import sys
    return sys.modules.get("ep1_cuts")


def base(S, window=0.0):
    """컷 시작 상태 리셋: ep1_cuts.base (마루 구멍·컵받침·정면 보조광) + 창문."""
    E1 = _e1()
    fn = getattr(E1, "base", None) if E1 is not None else None
    if fn is not None:
        try:
            fn(S, window=window)
        except TypeError:
            fn(S)
            S.SA.open_window(S.sd, window)
    else:
        S.SA.open_window(S.sd, window)
    wall_hole_on(S, False)


def cheat_face(p, q, k=0.85):
    """p 에 선 캐릭터가 q 를 보되 카메라(-Y) 쪽으로 3/4 치팅한 방향(라디안)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy) or 1.0
    return face_dir(dx / n, dy / n - k)


def beat(t, t0, t1, fade=0.18):
    return HB.env(t, t0, t1, fade=fade)


def chew(t, hz=2.3, base_=0.1, amp=0.35):
    return base_ + amp * abs(math.sin(t * math.pi * hz))


def reach_world(rig, side, p, amt=1.0, **kw):
    HB.reach(rig, side, tuple(HB._hips_local(rig, p)), amt=amt, **kw)


def _V(p):
    return Vector(p)


def _reg(S, key, ob):
    S._props[key] = ob
    ob.location = S.OFF
    return ob


def _mat(name, color, rough=0.5, trans=0.0, ior=1.45, coat=0.0, emit=0.0):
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
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def fill_light(S, loc, target, energy=60.0, size=1.2, color=(1.0, 0.95, 0.88), key="p2_fill"):
    """보조 면광 (_props 라 매 프레임 치워짐 → 쓰는 컷에서 매번 호출)."""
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


def adele_puff(S, amt, jit=0.0):
    """깃털 곤두 (몸 부풀리기)."""
    a = S.adele
    sx = 1 + 0.8 * amt + jit
    a.body.scale = (sx, sx, 1 + 0.25 * amt + jit * 0.5)


def adele_flips(a, l, r, fwd_l=0.0, fwd_r=0.0):
    """예전 규약: fwd + = 뒤로 젖힘."""
    HB.adele_flip(a, "l", up=l, fwd=-fwd_l)
    HB.adele_flip(a, "r", up=r, fwd=-fwd_r)


def larry_arms(S, side, arm=None, elbow=None, wrist=None):
    L = S.larry
    if arm is not None:
        getattr(L, f"arm_{side}").rotation_euler = tuple(R(v) for v in arm)
    if elbow is not None:
        getattr(L, f"elbow_{side}").rotation_euler = tuple(R(v) for v in elbow)
    if wrist is not None:
        getattr(L, f"wrist_{side}").rotation_euler = tuple(R(v) for v in wrist)


def flip_tip(S, side="r"):
    a = S.adele
    S.bpy.context.view_layer.update()
    f = a.flip_r if side == "r" else a.flip_l
    return f.matrix_world @ Vector((-0.015 if side == "r" else 0.015, 0.0, -0.13))


def _fly(p0, p1, u, h):
    u = max(0.0, min(1.0, u))
    p = _V(p0).lerp(_V(p1), u)
    p.z += 4 * h * u * (1 - u)
    return p


def stink(S, n=7):
    """냄새 안개: 연녹색 볼륨 덩어리."""
    if "p2_stink" not in S.extra:
        import bpy
        import animals as A
        m = bpy.data.materials.new("p2_stink_mat")
        m.use_nodes = True
        nt = m.node_tree
        for nd in list(nt.nodes):
            if nd.type != "OUTPUT_MATERIAL":
                nt.nodes.remove(nd)
        out = nt.nodes["Material Output"]
        pv = nt.nodes.new("ShaderNodeVolumePrincipled")
        pv.inputs["Color"].default_value = (0.42, 0.62, 0.12, 1)
        pv.inputs["Anisotropy"].default_value = 0.2
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ln = nt.nodes.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        nt.links.new(tc.outputs["Object"], ln.inputs[0])
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 3.0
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
        dens.inputs[1].default_value = 6.0
        nt.links.new(mul.outputs[0], dens.inputs[0])
        nt.links.new(dens.outputs[0], pv.inputs["Density"])
        nt.links.new(pv.outputs[0], out.inputs["Volume"])
        obs = []
        for i in range(n):
            o = A.sphere(f"p2_stink{i}", 1.0, m, (0, 0, 0), seg=16)
            _reg(S, f"p2_stink{i}", o)
            obs.append(o)
        S.extra["p2_stink"] = (obs, dens)
    return S.extra["p2_stink"]


def stink_cloud(S, center, amt, t, spread=0.25, rise=0.0, density=6.0, size=1.0):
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


def ceiling_thump(S, t, times, amp=0.006):
    """위층 쿵! 쿵! — 천장 돔 조명이 흔들림 (화면 안 단서)."""
    d = S.bpy.data.objects.get("ceiling_dome")
    if d is None:
        return 0.0
    if "p2_dome" not in S.extra:
        S.extra["p2_dome"] = d.location.copy()
    k = sum(math.sin(max(0.0, t - t0) * 40) * math.exp(-max(0.0, t - t0) * 9) * (t > t0) for t0 in times)
    d.location = S.extra["p2_dome"] + Vector((0, 0, amp * k))
    return k


# ================================================================ 세트 치수
COUNTER_Z = 0.94
SHELF_Z = 1.9375
JAR_SHELF = (2.345, 0.22, SHELF_Z)
ADELE_COUNTER = (2.09, -0.09)
ST_N, ST_X0, ST_DX, ST_RISE, ST_Y = 13, 1.0, 0.08, 0.1, 0.30
NEST = (2.02, 1.735, 0.485)
JAR_NEST = (1.95, 1.79)
BACK_Y = 2.5
WALL_OUT = 2.8
FE_TOP = 0.126
HOLE_X, HOLE_Z = 0.22, 0.26
COUCH_Z = 0.47
TABLE_Z = 0.43


def _c(name, default):
    E1 = _e1()
    return getattr(E1, name, default) if E1 is not None else default


HONEY_SEAT = _c("HONEY_SEAT", (-0.5, 1.52))
CONTRACT = _c("CONTRACT", (-0.72, 0.74))
ADELE_TABLE = _c("ADELE_TABLE", (-1.2, 0.8))
STAMP_SPOT = (CONTRACT[0] - 0.025, CONTRACT[1] + 0.145)


# ================================================================ 벽 구멍 (c58~)
def wall_hole_on(S, on):
    """벽 구멍 boolean 켜기/끄기 (c58 전 컷에선 꺼서 벽이 멀쩡하게)."""
    wh = S.sd.get("wall_hole")
    if not wh:
        return
    bw = S.sd["objects"]["back_wall"]
    for m in bw.modifiers:
        if m.type == "BOOLEAN" and m.object is wh["cutter"]:
            m.show_render = on
            m.show_viewport = on


def hole(S):
    """창 옆 벽 구멍 (첫 호출 때 뚫음) + 안/밖 벽돌 + 부스러기."""
    if "p2_hole" in S.extra:
        wall_hole_on(S, True)
        return S.extra["p2_hole"]
    inner = S.SA.make_wall_hole(S.sd, loc=(HOLE_X, BACK_Y, 0.22))
    sp = S.bpy.data.objects.get("snake_plant")
    if sp is not None:
        sp.location = (0.64, 2.2, 0.0)
    rnd = random.Random(7)
    order = sorted(range(len(inner)), key=lambda i: (abs(inner[i].location.x - HOLE_X) + abs(inner[i].location.z - HOLE_Z)))
    bricks = []
    for n, i in enumerate(order):
        b = inner[i]
        home = b.location.copy()
        tx = rnd.uniform(-0.15, 0.6)
        ty = rnd.uniform(1.55, 2.0)
        rot_in = (0.0 if n % 3 else R(90), 0.0, rnd.uniform(-1.4, 1.4))
        tgt_in = (tx, ty, 0.05 if rot_in[0] else 0.028)
        _reg(S, f"p2_brick_in{n}", b)
        o = b.copy()
        S.bpy.context.scene.collection.objects.link(o)
        _reg(S, f"p2_brick_out{n}", o)
        tgt_out = (HOLE_X + 0.04 - rnd.uniform(0.08, 0.5), WALL_OUT + rnd.uniform(0.1, 0.62), FE_TOP + 0.028)
        bricks.append(dict(inb=b, outb=o, home=home, home_out=home + Vector((0, 0.2, 0)), tgt_in=tgt_in, rot_in=rot_in,
                           tgt_out=tgt_out, rot_out=(0.0, 0.0, rnd.uniform(-1.5, 1.5)),
                           spin=rnd.uniform(1.0, 2.5) * (1 if n % 2 else -1), n=n))
    M = S.sd["mats"]
    chips = []
    for k in range(16):
        s = rnd.uniform(0.018, 0.04)
        c = S.SA.box("p2_chip", (s, s * 0.8, s * 0.6), (0, 0, 0), M["brick"], 0.003, 1)
        _reg(S, f"p2_chip{k}", c)
        chips.append(dict(ob=c, t0=0.3 + 0.14 * k, tgt=(rnd.uniform(-0.1, 0.6), rnd.uniform(1.6, 2.1), s * 0.3),
                          spin=rnd.uniform(4, 9)))
    crate = S.bpy.data.objects.get("fe_crate")
    if crate is not None:
        crate.location = (-0.12, 3.6, crate.location.z)
    S.extra["p2_hole"] = dict(bricks=bricks, chips=chips)
    return S.extra["p2_hole"]


def bricks_state(S, t_in=None, t_out=None):
    """t_in=(t, t0, dt): 안쪽 벽돌 n 은 t0+dt*n 에 방 안으로 튐 (None = 제자리). t_out 같은 형식/'gone'."""
    H = hole(S)
    for b in H["bricks"]:
        n = b["n"]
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
                sp = b["spin"] * 2 * math.pi * (1 - ease(u)) * (1 if u < 1 else 0)
                S.show(b["outb"], tuple(p), (sp * 0.5, sp * 0.3, b["rot_out"][2] * ease(u)))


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
    """구멍 뚫린 뒤의 방 안 (c61~ 연속성)."""
    bricks_state(S, t_in=(99.0, 0.0, 0.0), t_out="gone")
    chips_state(S, done=True)


def stairs_visible(S, vis):
    if "p2_fe_stairs" not in S.extra:
        S.extra["p2_fe_stairs"] = [o for o in S.bpy.data.objects
                                   if o.name.startswith(("fe_stringer", "fe_stair_rail", "fe_tread"))]
    for o in S.extra["p2_fe_stairs"]:
        o.hide_render = not vis


def fe_tidy(S, on=True):
    """비상계단 컷: 위층 계단 숨기고 화분을 구석으로 (다른 컷에선 원래대로)."""
    stairs_visible(S, not on)
    for o in S.bpy.data.objects:
        if o.name.startswith("fe_pot") or o.name.startswith("fe_herb"):
            if "p2_home" not in o:
                o["p2_home"] = tuple(o.location)
            hx, hy, hz = o["p2_home"]
            o.location = (hx + 0.15, hy + 0.66, hz) if on else (hx, hy, hz)


# ================================================================ 조약돌 계단 (c52~c53)
def _stair(S):
    if "p2_stair" in S.extra:
        return S.extra["p2_stair"]
    rng = random.Random(7)
    root = S.P._root("p2_stair_root", (0, 0, 0))
    S._props["p2_stair_root"] = root
    items = []
    for i in range(ST_N):
        x = ST_X0 + ST_DX * i
        H = ST_RISE * (i + 1)
        for j, yy in enumerate((ST_Y - 0.036, ST_Y + 0.036)):
            z, lev = 0.0, 0
            while z < H - 0.012:
                size = rng.uniform(0.062, 0.078)
                ob = S.P.pebble(seed=9000 + len(items), size=size, parent=root, flat=rng.uniform(0.46, 0.56), detail=2,
                                name="p2_stp")
                loc = (x + rng.uniform(-0.004, 0.004), yy + rng.uniform(-0.004, 0.004), z + ob["bottom"])
                rot = (rng.uniform(-0.07, 0.07), rng.uniform(-0.07, 0.07), rng.uniform(0, 6.28))
                items.append(dict(ob=ob, p=loc, r=rot, i=i, j=j, lev=lev, k=len(items), b=ob["bottom"],
                                  rnd=[rng.random() for _ in range(8)]))
                z += 2 * ob["half_h"] * 0.92
                lev += 1
    order = sorted(items, key=lambda it: (it["i"], it["lev"], it["j"]))
    for n, it in enumerate(order):
        it["order"] = n
    S.extra["p2_stair"] = items
    S.extra["p2_stair_n"] = len(items)
    return items


def stair_top(i):
    return ST_RISE * (min(max(i, 0), ST_N - 1) + 1)


def stair(S, built=None, t_col=None, pulled=None, pulled_loc=None):
    """built: 쌓인 개수(None = 전부). t_col: 붕괴 후 시간. pulled: 뽑힌 돌 k."""
    items = _stair(S)
    S.show(S._props["p2_stair_root"], (0, 0, 0), (0, 0, 0))
    nb = S.extra["p2_stair_n"] if built is None else built
    for it in items:
        ob = it["ob"]
        n = it["order"]
        if n >= nb:
            ob.location = (0, 0, -30)
            continue
        x, y, z = it["p"]
        rx, ry, rz = it["r"]
        if built is not None and n > nb - 3:
            z += 0.05 * (1 - back((nb - n) / 3.0, 3.0))
        if it["k"] == pulled and pulled_loc is not None:
            ob.location, ob.rotation_euler = pulled_loc
            continue
        if t_col is not None:
            r = it["rnd"]
            tau = t_col - (0.07 * it["i"] + 0.05 * r[0] + (0.0 if it["lev"] > 0 else 0.02))
            if tau > 0:
                hgt = it["p"][2]
                vx = (-0.15 - 0.75 * r[1]) * (0.35 + hgt)
                vy = (-0.65 + 1.0 * r[2]) * (0.25 + 0.5 * hgt)
                vz = 0.25 * r[3]
                zr = it["b"] + 0.04 * r[4] * r[4]
                a_, b_, c_ = -4.9, vz, hgt - zr
                ti = (-b_ - math.sqrt(b_ * b_ - 4 * a_ * c_)) / (2 * a_) if c_ > 0 else 0.0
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
    return S.extra["p2_stair_n"]


def honey_on_stair(S, h, x, walking=False, ph=0.0, turn=None):
    i = int(round((x - ST_X0) / ST_DX))
    z = stair_top(i) if (ST_X0 - ST_DX * 0.5) <= x else 0.0
    if x > ST_X0 + ST_DX * (ST_N - 0.5):
        z = stair_top(ST_N - 1)
    S.place(h, x, ST_Y, face_dir(1.0, -0.35) if turn is None else turn, z)
    if walking:
        HB.step_cycle(h, ph, stride=20, swing=18)
        h.root.location.z += 0.012 * abs(math.sin(ph))
    return z


# ================================================================ 소품 (이 파트 전용)
def snake_dangle(S):
    """아델이 날개 끝에 걸쳐 흔드는 고무뱀: 꼬리 끝 = 원점, 몸은 -Z 로 늘어진 S 자. 머리는 따로 (물어뜯기)."""
    if "p2_snake" in S.extra:
        return S.extra["p2_snake"]
    import animals as A
    P = S.P
    rub = P.mat_rubber_snake()
    root = P._root("p2_snake_root", (0, 0, 0))
    pts, rad = [], []
    n = 40
    for i in range(n):
        u = i / (n - 1)
        pts.append(Vector((0.05 * math.sin(u * 2.6 * math.pi) * (0.3 + u), 0.01 * math.sin(u * 5), -0.42 * u)))
        r = 0.011 * min(1.0, 0.2 + u * 5) * (1 - 0.25 * max(0.0, (u - 0.9) / 0.1))
        rad.append((r, r * 0.88))
    body = P.sweep("p2_snake_body", pts, rad, rub, ref=lambda p, i: Vector((0, 1, 0)), seg=14)
    body.parent = root
    hd = A.empty("p2_snake_head", tuple(pts[-1]), root)
    A.sphere("p2_snake_skull", 0.018, rub, (0, 0, -0.012), hd, (0.85, 1.0, 1.5))
    eye = _mat("p2_snake_eye", (0.9, 0.85, 0.2), 0.2)
    pup = _mat("p2_snake_pupil", (0.01, 0.01, 0.01), 0.2)
    for sx in (-1, 1):
        A.sphere("p2_snake_eye", 0.0055, eye, (sx * 0.012, -0.007, -0.012), hd)
        A.sphere("p2_snake_pup", 0.0028, pup, (sx * 0.0155, -0.009, -0.012), hd)
    tongue = _mat("p2_snake_tongue", (0.75, 0.05, 0.08), 0.4)
    A.cone("p2_snake_tongue", 0.002, 0.001, 0.03, tongue, (0, -0.004, -0.04), hd)
    _reg(S, "p2_snake_root", root)
    S.extra["p2_snake"] = (root, hd, tuple(pts[-1]))
    return S.extra["p2_snake"]


def postit_locks(S):
    """냉장고 문: 세로 체인 + 자물쇠 세 개 (맨 아래 자물쇠에 포스트잇 '비번: 1234 ♥'). 모두 S._props."""
    if "p2_locks" in S.extra:
        return S.extra["p2_locks"]
    import animals as A
    steel = _mat("p2_chain_steel", (0.62, 0.62, 0.64), 0.3)
    steel_m = S.bpy.data.materials["p2_chain_steel"]
    b = steel_m.node_tree.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = 1.0
    chain = A.empty("p2_chain", (0, 0, 0))
    for k in range(16):
        A.torus("p2_link", 0.011, 0.0028, steel, (0, 0, -0.027 * k), chain,
                rot=(0, 0, R(90) if k % 2 else 0), scale=(1, 1, 1.5))
    _reg(S, "p2_chain", chain)
    locks = []
    for k in range(3):
        lk = S.P.padlock()
        _reg(S, f"p2_lock{k}", lk)
        locks.append(lk)
    paper = _mat("p2_postit", (0.98, 0.86, 0.12), 0.7)
    ink = _mat("p2_postit_ink", (0.05, 0.05, 0.2), 0.5)
    note = A.empty("p2_note", (0, 0, 0))
    S.SA.box("p2_note_paper", (0.052, 0.0015, 0.052), (0, 0, 0), paper, 0.0, 1, note)
    font = S.P.FONT_HAND if os.path.exists(S.P.FONT_HAND) else S.P.FONT_HAND_FALLBACK
    S.SA.text("p2_note_t1", "비번:", 0.014, (0, -0.0012, 0.011), ink, font=font, extrude=0.0, parent=note)
    S.SA.text("p2_note_t2", "1234", 0.017, (-0.006, -0.0012, -0.009), ink, font=font, extrude=0.0, parent=note)
    red = _mat("p2_postit_heart", (0.75, 0.04, 0.08), 0.5)
    S.SA.text("p2_note_t3", "♥", 0.013, (0.017, -0.0012, -0.008), red, font="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              extrude=0.0, parent=note)
    _reg(S, "p2_note", note)
    S.extra["p2_locks"] = (chain, locks, note)
    return S.extra["p2_locks"]


def freshener(S):
    """래리의 방향제 스프레이 캔 (연보라)."""
    if "p2_fresh" not in S.extra:
        import animals as A
        can = A.principled("p2_can", (0.55, 0.42, 0.78), 0.25, coat=0.6)
        cap = A.principled("p2_cap", (0.92, 0.92, 0.9), 0.35)
        root = A.empty("p2_fresh_root", (0, 0, 0))
        A.cone("p2_can_body", 0.022, 0.022, 0.1, can, (0, 0, 0.05), root, seg=32)
        A.cone("p2_can_shoulder", 0.022, 0.012, 0.012, can, (0, 0, 0.106), root, seg=32)
        A.cone("p2_can_cap", 0.013, 0.012, 0.02, cap, (0, 0, 0.122), root, seg=24)
        A.cone("p2_can_band", 0.0225, 0.0225, 0.03, A.principled("p2_can_label", (0.95, 0.9, 0.97), 0.5),
               (0, 0, 0.055), root, seg=32)
        _reg(S, "p2_fresh", root)
        S.extra["p2_fresh"] = root
    return S.extra["p2_fresh"]


def tears(S):
    if "p2_tears" not in S.extra:
        import animals as A
        wm = _mat("p2_tear_mat", (0.8, 0.9, 1.0), rough=0.02, trans=1.0, ior=1.33)
        obs = []
        for i in range(2):
            o = A.sphere(f"p2_tear{i}", 0.0045, wm, (0, 0, 0), seg=16)
            _reg(S, f"p2_tear{i}", o)
            obs.append(o)
        S.extra["p2_tears"] = obs
    return S.extra["p2_tears"]


def larry_tears(S, amt, t):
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


def wilt_plant(S):
    """창틀 화분 (잎 피벗 + 꽃): 시듦 w 0..1."""
    if "p2_plant" not in S.extra:
        import bpy
        import animals as A
        m = bpy.data.materials.new("p2_plant_leaf")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.inputs["Color1"].default_value = (0.06, 0.22, 0.045, 1)
        mix.inputs["Color2"].default_value = (0.2, 0.13, 0.04, 1)
        mix.inputs["Fac"].default_value = 0.0
        nt.links.new(mix.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.45
        stem_m = A.principled("p2_plant_stem", (0.12, 0.2, 0.06), 0.5)
        petal = A.principled("p2_plant_petal", (0.85, 0.25, 0.42), 0.4, sss=0.2)
        root = A.empty("p2_plant_root", (0, 0, 0))
        S.SA.cyl("p2_plant_pot", 0.06, 0.09, (0, 0, -0.045), S.sd["mats"]["terracotta"], 20, parent=root, r2=0.07,
                 bev=0.004)
        leaves = []
        for i in range(7):
            ang = i * 2 * math.pi / 7 + 0.3
            piv = A.empty("p2_leaf_piv", (0.006 * math.cos(ang), 0.006 * math.sin(ang), 0.0), root, rot=(0, 0, ang))
            A.cone("p2_leaf_stem", 0.0025, 0.0018, 0.03, stem_m, (0.0, 0, 0.015), piv)
            A.sphere("p2_leaf", 0.035, m, (0.026, 0, 0.038), piv, (1.0, 0.45, 0.12), rot=(0, R(-35), 0))
            leaves.append((piv, ang, 0.6 + 0.15 * (i % 3)))
        fpiv = A.empty("p2_flower_piv", (0, 0, 0.0), root)
        A.cone("p2_flower_stem", 0.003, 0.002, 0.13, stem_m, (0, 0, 0.065), fpiv)
        head = A.empty("p2_flower_head", (0, 0, 0.13), fpiv)
        for k in range(6):
            a = k * math.pi / 3
            A.sphere("p2_petal", 0.017, petal, (0.013 * math.cos(a), 0.013 * math.sin(a), 0.0), head, (1.0, 0.6, 0.25),
                     rot=(0, 0, a))
        A.sphere("p2_flower_mid", 0.008, A.principled("p2_plant_mid", (0.9, 0.7, 0.1), 0.5), (0, 0, 0.003), head)
        _reg(S, "p2_plant", root)
        S.extra["p2_plant"] = (root, leaves, fpiv, head, mix)
    return S.extra["p2_plant"]


PLANT_POS = (0.85, 2.56, 0.81)       # 창틀 (원래 sill_pot 자리)


def plant_state(S, w, loc=PLANT_POS):
    root, leaves, fpiv, head, mix = wilt_plant(S)
    S.show(root, loc)
    for piv, ang, k in leaves:
        lift = lerp(R(-25), R(85), ease(min(1.0, w * (0.9 + 0.3 * k))))
        piv.rotation_euler = (0, lift, ang)
        piv.scale = (1.0, 1.0 - 0.35 * w, 1.0 - 0.3 * w)
    fpiv.rotation_euler = (R(115) * ease(lin(w, 0.15, 0.9)), R(-15) * w, 0)
    head.scale = (1 - 0.4 * w,) * 3
    mix.inputs["Fac"].default_value = ease(lin(w, 0.2, 1.0)) * 0.9
    pm = S.bpy.data.materials.get("p2_plant_petal")       # 꽃잎도 갈색으로 말라 간다
    if pm is not None:
        k = ease(lin(w, 0.25, 0.9))
        pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
            lerp(0.85, 0.2, k), lerp(0.25, 0.12, k), lerp(0.42, 0.05, k), 1)


def stink_lines(S, origin, amt, t, cols=4, per=6, height=0.75, width=0.3, size=1.0):
    """눈에 보이는 냄새: 연두색 반투명 방울이 구불구불 줄지어 피어오른다 (만화식 냄새 선). amt 0..1."""
    key = "p2_stinkline"
    n = cols * per
    if key not in S.extra:
        import bpy
        import animals as A
        m = bpy.data.materials.new("p2_stinkline_mat")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.42, 0.7, 0.1, 1)
        b.inputs["Emission Color"].default_value = (0.4, 0.75, 0.08, 1)
        b.inputs["Emission Strength"].default_value = 1.1
        b.inputs["Alpha"].default_value = 0.36
        b.inputs["Roughness"].default_value = 0.9
        obs = []
        for i in range(n):
            o = A.sphere(f"p2_stinkline{i}", 1.0, m, (0, 0, 0), seg=12)
            o.visible_shadow = False
            _reg(S, f"p2_stinkline{i}", o)
            obs.append(o)
        S.extra[key] = obs
    obs = S.extra[key]
    if amt <= 0.02:
        return
    ox, oy, oz = origin
    for c in range(cols):
        cx = (c - (cols - 1) / 2) / max(1, cols - 1) * width
        for j in range(per):
            u = ((t * 0.42 + j / per + c * 0.37) % 1.0)          # 0(바닥)..1(꼭대기) 로 계속 흐름
            if u > amt * 1.05:
                continue
            z = oz + u * height
            wav = math.sin(u * 9.0 + c * 1.7 - t * 2.2)
            r = (0.014 + 0.02 * math.sin(math.pi * min(1.0, u * 1.15))) * size * (0.5 + 0.5 * amt)
            S.show(obs[c * per + j], (ox + cx * (1 + 0.6 * u) + 0.05 * wav, oy + 0.03 * math.sin(c * 2.1), z),
                   (0, 0, 0), scale=(r, r * 0.7, r * 1.6))


def adele_tears(S, amt, t):
    """아델 눈물 그렁그렁 (눈 아래 물방울; amt>0.7 이면 흘러내림)."""
    obs = tears(S)
    if amt <= 0.02:
        return
    a = S.adele
    hm = HB.world_matrix(a.head)
    down = (hm.to_3x3() @ Vector((0, 0, -1))).normalized()
    for i, e in enumerate(a.eye_ctls[:2]):
        p = HB.world_matrix(e).translation
        nrm = (p - hm.translation); nrm.z = 0
        nrm = nrm.normalized() if nrm.length > 1e-6 else Vector((0, -1, 0))
        run = ease(lin(amt, 0.7, 1.0)) * (0.02 + 0.008 * math.sin(t * 3 + i))
        q = p + down * (0.014 + run) + nrm * 0.006
        sc = 1.2 + 1.3 * ease(min(1.0, amt * 1.4))
        S.show(obs[i], tuple(q), (0, 0, 0), scale=(sc, sc, sc * (1.0 + 0.6 * ease(lin(amt, 0.6, 1.0)))))


def contract_on_table(S, clause4=True, stamp=False):
    """피자 상자 계약서 (제3조 조각은 먹힘)."""
    P = S.P
    E1 = _e1()
    if E1 is not None and hasattr(E1, "contract"):
        k, c3 = E1.contract(S)                # 1막과 같은 리셋 (제3조 조각 원래 자리)
    else:
        k = S.prop("pizza_box_contract")
        c3 = P.part(k, "clause3")
    S.show(k, (CONTRACT[0], CONTRACT[1], TABLE_Z + 0.002), (0, 0, R(-8)))
    if c3 is not None:
        c3.scale = (0.0005, 0.0005, 0.0005)
    c4 = P.part(k, "clause4")
    if c4 is not None:
        c4.hide_render = not clause4
        for ch in c4.children_recursive:
            ch.hide_render = not clause4
    st = P.part(k, "stamp")
    if st is not None:
        st.hide_render = not stamp
        for ch in st.children_recursive:
            ch.hide_render = not stamp
    return k


def get_jar(S, open_=False, fill=0.7, key="p2_jar"):
    jar = S.prop("honey_jar", key=key, fill=fill, lid_on=not open_)
    return jar


# ================================================================ 외경 (브라운스톤) 범퍼
EXT = Vector((60.0, -40.0, 0.0)) if Vector else None


def exterior(S, mode):
    """브라운스톤 정면 + 계단 (assets_ep2) 을 (60,-40) 에 한 번 짓고, 모드(day/dusk/night)별 조명."""
    E1 = _e1()
    fn = getattr(E1, "exterior", None) if E1 is not None else None
    if fn is not None and fn is not exterior:       # 1막 작가가 공용 외경을 만들었으면 그걸 쓴다
        try:
            return fn(S, mode)
        except Exception:
            pass
    if "p2_ext" not in S.extra:
        import bpy
        import assets_ep2 as E2
        before = set(bpy.data.objects)
        world_before = bpy.context.scene.world
        sd = E2.build_ep2_set("night", hallway=False, packages=False, camera_prop=False)
        new = [o for o in bpy.data.objects if o not in before]
        for o in new:
            if o.parent is None:
                o.location = Vector(o.location) + EXT
        for nm, ob in list(sd["lights"].items()):        # ep2 조명은 버리고 이 파트 조명을 쓴다
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.context.scene.world = world_before
        S.SA._world(S.light_mode)
        lights = {}
        for nm, typ, loc, en, col, size in (
                ("sun", "AREA", (-3.5, -6.0, 6.5), 0, (1, 1, 1), 5.0),
                ("fill", "AREA", (3.5, -6.5, 3.0), 0, (1, 1, 1), 5.0),
                ("lamp", "POINT", (-0.98, -0.25, 1.3 + 1.93), 0, (1.0, 0.68, 0.38), 0.05),
                ("street", "SPOT", (-3.8, -5.6, 5.5), 0, (1.0, 0.62, 0.3), 0.2)):
            d = bpy.data.lights.new("p2_ext_" + nm, typ)
            if typ == "AREA":
                d.shape = "DISK"
                d.size = size
            else:
                d.shadow_soft_size = size
            if typ == "SPOT":
                d.spot_size = R(70)
                d.spot_blend = 0.6
            o = bpy.data.objects.new("p2_ext_" + nm, d)
            bpy.context.scene.collection.objects.link(o)
            o.location = Vector(loc) + EXT
            o.rotation_euler = (Vector((0, -0.8, 1.6)) + EXT - o.location).to_track_quat("-Z", "Y").to_euler()
            lights[nm] = o
        # 하늘 판 (외경 뒤 위쪽): 모드별 색
        sky = _mat("p2_ext_sky", (0.5, 0.7, 1.0), 1.0, emit=1.0)
        import animals as A
        plane = S.SA.box("p2_ext_skycard", (40, 0.1, 30), tuple(EXT + Vector((0, 8.0, 12.0))), sky)
        glow = [m for m in bpy.data.materials if m.name.startswith("curtain_glow") or m.name.startswith("lantern_bulb")]
        S.extra["p2_ext"] = dict(lights=lights, sky=sky, glow=glow)
    ex = S.extra["p2_ext"]
    L = ex["lights"]
    cfg = {"day": dict(sun=(1600, (1.0, 0.92, 0.8)), fill=(700, (0.85, 0.9, 1.0)), lamp=0, street=0,
                       sky=((0.45, 0.65, 0.95), 2.0), glow=0.15),
           "dusk": dict(sun=(1300, (1.0, 0.55, 0.3)), fill=(500, (0.6, 0.55, 0.9)), lamp=25, street=800,
                        sky=((1.0, 0.45, 0.25), 1.6), glow=0.8),
           "night": dict(sun=(250, (0.45, 0.6, 1.0)), fill=(120, (0.45, 0.55, 1.0)), lamp=60, street=3000,
                         sky=((0.02, 0.035, 0.09), 1.0), glow=1.6)}[mode]
    L["sun"].data.energy, L["sun"].data.color = cfg["sun"]
    L["fill"].data.energy, L["fill"].data.color = cfg["fill"]
    L["lamp"].data.energy = cfg["lamp"]
    L["street"].data.energy = cfg["street"]
    b = ex["sky"].node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cfg["sky"][0], 1)
    b.inputs["Emission Color"].default_value = (*cfg["sky"][0], 1)
    b.inputs["Emission Strength"].default_value = cfg["sky"][1]
    for m in ex["glow"]:
        for nd in m.node_tree.nodes:
            if "Emission Strength" in nd.inputs:
                nd.inputs["Emission Strength"].default_value = cfg["glow"] * (20 if m.name.startswith("lantern") else 1)
            elif nd.type == "EMISSION":
                nd.inputs["Strength"].default_value = cfg["glow"] * (20 if m.name.startswith("lantern") else 1)
    return ex


EXT_CAM = {
    "day": Cam(tuple(Vector((0.9, -7.6, 1.5)) + EXT) if Vector else (0, 0, 0),
               tuple(Vector((0.0, -1.0, 2.2)) + EXT) if Vector else (0, 0, 1), 24),
    "dusk": Cam(tuple(Vector((-0.8, -7.4, 1.3)) + EXT) if Vector else (0, 0, 0),
                tuple(Vector((0.1, -1.0, 2.3)) + EXT) if Vector else (0, 0, 1), 24),
    "night": Cam(tuple(Vector((0.4, -7.0, 1.2)) + EXT) if Vector else (0, 0, 0),
                 tuple(Vector((0.0, -1.0, 2.0)) + EXT) if Vector else (0, 0, 1), 24),
}


def bumper_pose(mode):
    def pose(S, t):
        base(S)
        exterior(S, mode)
    return pose


def bumper(cid, mode, lid, lead, note=""):
    """외경 범퍼 컷: ep1_cuts.bumper_cut (setup 에서 지은 공용 외경) 이 있으면 그걸, 없으면 이 파일의 외경."""
    lines, st, en = seq([(lid, lead)])
    dur = round(en[lid] + 0.25, 2)
    E1 = _e1()
    bc = getattr(E1, "bumper_cut", None) if E1 is not None else None
    if bc is not None:
        return bc(cid, {"dusk": "sunset"}.get(mode, mode), lines=lines, dur=dur, note=note)
    return Cut(cid, dur, bumper_pose(mode), bumper_cam(mode), light="night" if mode == "night" else "day",
               lines=lines, music=[(0.0, "bumper")], note=note)


def bumper_cam(mode):
    c0 = EXT_CAM[mode]

    def cam(S, t):     # 아주 느린 밀기
        k = t / 2.0
        loc = Vector(c0.loc).lerp(Vector(c0.target), 0.04 * k)
        return Cam(tuple(loc), c0.target, c0.lens)
    return cam


# ================================================================ c51 냉장고 — 자물쇠 세 개
L51, S51, E51 = seq([("e1n039", 0.12), ("e1n040", 0.14), ("e1n041", 0.1), ("e1n042", 0.1), ("e1n043", 0.78),
                     ("e1n044", 0.12)])
C51_DUR = round(E51["e1n044"] + 0.35, 2)
A51 = (1.12, -0.9)            # 아델: 허니 왼쪽(화면) — 냉장고 옆 조리대 쪽
H51 = (1.6, -1.5)             # 허니: 문 손잡이 쪽 모서리 앞 (문이 열려도 가리지 않게)
H51_IN = (1.2, -1.75)
DOOR_X = 1.81                  # 닫힌 문 앞면 x
LOCK_Y = -1.265               # 체인/자물쇠가 걸린 문 앞면 y (손잡이 쪽 끝)
LOCK_ZS = (0.52, 0.40, 0.28)   # 자물쇠 세 개 높이 (허니 앞발이 닿게)
T51_CLICK = [S51["e1n039"] + 0.95 + 0.22 * k for k in range(3)]   # '비번 열두 자리' 위에서 딸깍딸깍딸깍
T51_OPEN = T51_CLICK[-1] + 0.2
CAM51_WIDE = Cam((0.8, -2.35, 0.72), (1.5, -1.12, 0.46), 30)
CAM51_A = Cam((1.42, -1.72, 0.55), (1.12, -0.9, 0.4), 40)
CAM51_H = Cam((1.02, -2.2, 0.56), (1.6, -1.45, 0.42), 40)


def c51_locks(S, t):
    """문 피벗에 체인·자물쇠를 붙이고, 딸깍마다 고리가 튀어 열리며 자물쇠가 기울어 매달림."""
    chain, locks, note = postit_locks(S)
    piv = S.rig_set["fridge_door_pivot"]
    pl = piv.location
    lx = DOOR_X - 0.012 - pl.x
    ly = LOCK_Y - pl.y
    S.show(chain, (lx, ly, 0.6 - pl.z), (0, 0, 0), parent=piv)
    for k, lk in enumerate(locks):
        sh = S.P.part(lk, "shackle")
        sh.location.z = 0.034
        sh.rotation_euler.z = 0.0
        tc = T51_CLICK[k]
        pop = back(lin(t, tc, tc + 0.1), 2.5) if t > tc else 0.0
        sh.location.z = 0.034 + 0.009 * pop
        sh.rotation_euler.z = R(60) * ease(lin(t, tc + 0.04, tc + 0.2))
        swing = wobble(t, 3.2, R(14), 3.0, tc) if t > tc else 0.0
        S.show(lk, (lx - 0.012, ly, LOCK_ZS[k] - 0.045 - pl.z), (swing, 0, R(-90)), parent=piv)
    # 포스트잇: 맨 아래 자물쇠 앞면 (열쇠 구멍 면 -Y → 문 앞쪽 -X)
    S.show(note, (0.0, -0.0105, 0.016), (R(-4), 0, R(3)), parent=locks[2])
    return note


def c51_cam(S, t):
    plan = [(0.0, CAM51_WIDE), (S51["e1n040"] - 0.05, CAM51_H), (S51["e1n041"] - 0.05, CAM51_A),
            (S51["e1n042"] - 0.02, "insert"), (E51["e1n042"] + 0.05, CAM51_WIDE),
            (S51["e1n043"] - 0.05, CAM51_A), (S51["e1n044"] - 0.05, CAM51_H)]
    c = sched(t, plan)
    if c == "insert":
        note = S.extra["p2_locks"][2]
        S.bpy.context.view_layer.update()
        m = note.matrix_world
        p = m.translation
        n = (m.to_3x3() @ Vector((0, -1, 0))).normalized()
        if n.dot(Vector(CAM51_WIDE.loc) - p) < 0:      # 글씨 면이 카메라 반대쪽이면 뒤집기
            n = -n
        k = ease(lin(t, S51["e1n042"], E51["e1n042"]))
        rz = S.rig_set["fridge_door_pivot"].rotation_euler.z
        dn = Vector((-math.cos(rz), -math.sin(rz), 0.0))      # 문 앞면 법선 (닫힘 = -X)
        loc = p + dn * lerp(0.34, 0.28, k) + Vector((0, -0.04, 0.03))
        return Cam(tuple(loc), tuple(p), 45)
    return c


def c51_pose(S, t):
    base(S)
    h, a = S.honey, S.adele
    door = S.rig_set["fridge_door_pivot"]
    door.rotation_euler.z = -R(13) * ease(lin(t, T51_OPEN, T51_OPEN + 0.3)) + wobble(t, 4, 0.03, 5, T51_OPEN + 0.35) * (t > T51_OPEN + 0.35)
    c51_locks(S, t)
    jar = get_jar(S)
    S.show(jar, (2.12, -0.98, 0.558), (0, 0, R(20)))
    to_h = cheat_face(A51, H51, 0.9)
    # ---- 아델: 문 앞 자랑 — '자물쇠 세 개!'(날개로 하나·둘·셋) '비번 열두 자리!'(두 날개 번쩍)
    S.place(a, A51[0], A51[1], to_h)
    s0 = S51["e1n039"]
    cnt = HB.env(t, s0, s0 + 0.85, fade=0.12)
    for k in range(3):
        HB.adele_pose_point(a, "r", (DOOR_X, LOCK_Y, LOCK_ZS[k]), cnt * beat(t, s0 + 0.12 + 0.2 * k, s0 + 0.34 + 0.2 * k, 0.06),
                            look=False)
    HB.look_at(a, (DOOR_X, LOCK_Y, 0.42), cnt)
    brag = HB.env(t, s0 + 0.9, S51["e1n040"] + 0.3, fade=0.15)
    HB.adele_flip(a, "l", up=125, fwd=15, amt=brag)
    HB.adele_flip(a, "r", up=125, fwd=15, amt=brag)
    HB.look_at(a, CAM51_WIDE.loc, brag * (1 - ease(lin(t, S51["e1n040"], S51["e1n040"] + 0.2))))
    S.adele_body(lift=0.015 * brag * abs(math.sin(t * 9)))
    S.expr(a, {"smug": 1.0})
    hh = (H51[0], H51[1], 0.5)
    if t > S51["e1n040"]:
        # 열렸어 → 흘끔 → 홱 (더블테이크) → 어떻게?! 날개 버둥
        g1 = HB.env(t, S51["e1n040"] + 0.05, S51["e1n040"] + 0.45, fade=0.1)
        snap = HB.env(t, S51["e1n040"] + 0.7, None, fade=0.08)
        HB.look_at(a, hh, max(g1, snap))
        S.expr(a, {"shock": 1.0, "wide": 0.5} if t > S51["e1n040"] + 0.7 else {"smug": 1.0})
        fl = HB.env(t, S51["e1n041"] - 0.05, E51["e1n041"] + 0.1, fade=0.08)
        HB.adele_pose_flail(a, t, fl, hz=6)
        S.adele_body(lift=hop(t, S51["e1n041"], 0.25, 0.05))
    if t > E51["e1n042"]:
        # 포스트잇 → 얼음 (카메라) → '그건 미래의 나한테 쓴 거야!' 날개로 포스트잇 삿대질 · 발 동동
        HB.look_at(a, CAM51_WIDE.loc, HB.env(t, E51["e1n042"] + 0.1, S51["e1n043"], fade=0.12))
        S.expr(a, {"deadpan": 0.7, "shock": 0.3})
        e = HB.env(t, S51["e1n043"] - 0.05, E51["e1n043"] + 0.1, fade=0.12)
        if e > 0:
            S.expr(a, {"angry": 0.8, "wide": 0.2})
            HB.adele_pose_point(a, "r", (DOOR_X - 0.2, LOCK_Y, 0.3), e, look=False)
            HB.look_at(a, hh, e)
            stomp = abs(math.sin((t - S51["e1n043"]) * 2 * math.pi * 3.0)) * e
            S.adele_body(lift=0.02 * stomp, roll=R(5) * math.sin(t * 19) * e)
        HB.adele_pose_hands_on_hips(a, HB.env(t, E51["e1n043"] + 0.1, None, fade=0.25))
        if t > S51["e1n044"]:
            S.expr(a, {"deadpan": 0.5, "angry": 0.5})
            HB.look_at(a, hh, 1.0)
    # ---- 허니: 어슬렁 들어와 (0.0~0.95) → 발톱 하나 딸깍딸깍딸깍 → 등 뒤에서 숟가락 '열렸어.'
    h_lock = face_dir(0.6, 0.8)
    to_a = cheat_face(H51, A51, 0.9)
    HB.walk(S, h, H51_IN, H51, -0.2, 0.8, t, rate=2.2, turn_to=h_lock)
    if t > 0.95:
        pk = HB.env(t, 1.0, T51_CLICK[-1] + 0.15, fade=0.15)
        k = min(2, max(0, int((t - T51_CLICK[0] + 0.15) / 0.22)))
        jab = sum(hop(t, tc - 0.06, 0.12, 1.0) for tc in T51_CLICK)
        reach_world(h, "l", (DOOR_X - 0.05 + 0.025 * jab, LOCK_Y + 0.0, LOCK_ZS[k] - 0.015), pk, pole=(1.0, 0.2, -0.7))
        HB.look_at(h, (DOOR_X, LOCK_Y, LOCK_ZS[k]), pk)
        trn = ease(lin(t, T51_OPEN, T51_OPEN + 0.35))
        h.root.rotation_euler.z = lerp(h_lock, to_a, trn)
        sp = S.prop("spoon", key="p2_spoon")
        if t > T51_OPEN - 0.1:
            pop = back(lin(t, T51_OPEN - 0.1, T51_OPEN + 0.15), 2.0)
            up = HB.env(t, T51_OPEN - 0.1, None, fade=0.2)
            HB.reach(h, "r", (0.11, -0.13, 0.34), pole=(1.0, 0.3, -0.6), amt=up)
            HB.hold(h, "r", sp, (0, -0.02, 0.0), (R(180), 0, 0), scale=max(0.01, pop))
            if t > E51["e1n044"]:      # 숟가락 핥기
                lick = HB.env(t, E51["e1n044"] + 0.05, None, fade=0.2)
                HB.reach(h, "r", (0.03, -0.16, 0.42), pole=(1.0, 0.3, -0.6), amt=lick)
        HB.look_at(h, (A51[0], A51[1], 0.42), ease(lin(t, T51_OPEN, T51_OPEN + 0.3)))
        # '포스트잇.' — 발톱으로 맨 아래 자물쇠 가리킴
        pt = beat(t, S51["e1n042"] - 0.1, E51["e1n042"] + 0.35)
        HB.point(h, "l", (DOOR_X - 0.1, LOCK_Y - 0.08, LOCK_ZS[2]), pt, look=False)
        HB.hand_on_hip(h, "l", HB.env(t, E51["e1n042"] + 0.35, None))
        HB.shrug(h, 0.4 * beat(t, S51["e1n044"], E51["e1n044"] + 0.1), side="l")
    S.expr(h, "deadpan")


# ================================================================ c52 선반 — 보안 2단계 / 조약돌 계단
L52, S52, E52 = seq([("e1n045", 0.1), ("e1n046", 0.12), ("e1n047", 0.14)])
C52_DUR = round(E52["e1n047"] + 0.4, 2)
H52 = (ST_X0 - 0.17, ST_Y - 0.08)
A52_LOOK = (H52[0], H52[1], 0.5)
CAM52_WIDE = Cam((0.42, -1.45, 0.95), (1.45, 0.25, 0.92), 22)
CAM52_A = Cam((1.4, -0.98, 1.32), (2.09, -0.09, 1.3), 34)
T52_FLING, T52_LAND = 0.35, 0.85
T52_STACK0, T52_STACK1 = 0.45, S52["e1n047"] - 0.1
T52_CLIMB0 = S52["e1n047"] + 0.25


def c52_cam(S, t):
    c = sched(t, [(0.0, CAM52_WIDE), (S52["e1n046"] - 0.05, CAM52_A), (E52["e1n046"] + 0.05, "honey")])
    if c == "honey":      # 계단이야. — 허니 미디엄, 오르는 허니를 따라감 (와이드에선 너무 작음)
        S.bpy.context.view_layer.update()
        hp = S.honey.root.matrix_world.translation
        tg = Vector((hp.x + 0.12, hp.y, hp.z + 0.32))
        return Cam(tuple(tg + Vector((-0.3, -1.15, 0.12))), tuple(tg), 30)
    return c


def adele_counter(S, t, jar=None, fling=(0.35, 0.85)):
    """조리대 위 아델: 부리에 문 꿀단지를 휙 → 선반."""
    a = S.adele
    S.place(a, ADELE_COUNTER[0], ADELE_COUNTER[1], face_dir(-1.0, -0.6), COUNTER_Z)
    f0, f1 = fling
    wind = ease(lin(t, f0 - 0.3, f0)) * (1 - ease(lin(t, f0, f0 + 0.12)))
    fl = ease(lin(t, f0, f0 + 0.12)) * (1 - ease(lin(t, f0 + 0.45, f0 + 0.8)))
    S.adele_body(tilt=R(20) * wind - R(22) * fl)
    a.head.rotation_euler.x += R(25) * wind - R(50) * fl
    if jar is not None:
        if t < f0 + 0.05:
            S.show(jar, (0, -0.1, -0.075), (R(-10), 0, 0), parent=a.head)
        else:
            p0 = _V((ADELE_COUNTER[0] - 0.05, ADELE_COUNTER[1] - 0.08, COUNTER_Z + 0.5))
            u = lin(t, f0 + 0.05, f1)
            p = p0.lerp(_V(JAR_SHELF), u)
            p.z += 0.5 * 4 * u * (1 - u)
            S.show(jar, tuple(p), (R(-360) * (1 - ease(u)), 0, R(20)))
    return wind, fl


def c52_pose(S, t):
    base(S)
    a, h = S.adele, S.honey
    n = stair_count(S)
    built = n * ease(lin(t, T52_STACK0, T52_STACK1)) if t < T52_STACK1 else None
    stair(S, built=built)
    jar = get_jar(S)
    wind, fl = adele_counter(S, t, jar, (T52_FLING, T52_LAND))
    HB.adele_flip(a, "l", up=50 * fl, fwd=-30 * fl)
    HB.adele_flip(a, "r", up=50 * fl, fwd=-30 * fl)
    hx = h.root.location
    # '닿아 봐라!' — 몸 숙여 날개 삿대질
    taunt = beat(t, S52["e1n045"] + 0.75, E52["e1n045"] + 0.1)
    S.adele_body(tilt=R(16) * taunt)
    HB.adele_pose_point(a, "r", A52_LOOK, taunt, look=False)
    S.expr(a, {"smug": 1.0})
    # '그거 내 돌이야!!' — 조리대 위에서 펄쩍펄쩍 버둥
    fla = HB.env(t, S52["e1n046"] - 0.05, E52["e1n046"] + 0.1, fade=0.1)
    if fla > 0:
        HB.adele_pose_flail(a, t, fla, hz=6)
        S.adele_body(lift=0.04 * abs(math.sin(t * 2 * math.pi * 2.5)) * fla)
        S.expr(a, {"angry": 1.0})
    HB.adele_pose_hands_on_hips(a, HB.env(t, E52["e1n046"] + 0.1, None, fade=0.3))
    if t > E52["e1n046"]:
        S.expr(a, {"deadpan": 0.6, "angry": 0.4})
    # ---- 허니: 계단 발치에서 돌 척척 (몽타주 속도) → '계단이야.' → 한 칸씩 오름
    if t < T52_CLIMB0:
        S.place(h, H52[0], H52[1], face_dir(1.0, -0.4))
        k = HB.env(t, T52_STACK0 - 0.15, T52_STACK1 + 0.1, fade=0.15)
        ph = t * 2 * math.pi * 3.2
        HB.lean(h, k, 22 + 8 * math.sin(ph))
        frac = 0.0 if built is None else built / max(1, n)
        for s, off in (("r", 0.0), ("l", math.pi)):
            u = 0.5 + 0.5 * math.sin(ph + off)
            reach_world(h, s, (H52[0] + 0.16 + 0.04 * u, ST_Y - 0.08 + (0.05 if s == "l" else -0.02),
                               min(0.55, 0.08 + 0.45 * u * (0.4 + frac))), k, pole=(1.0, 0.4, -0.6))
        HB.look_at(h, (H52[0] + 0.4, ST_Y, 0.3), k)
        g = HB.env(t, S52["e1n047"] - 0.1, None, fade=0.15)
        HB.look_at(h, (ADELE_COUNTER[0], ADELE_COUNTER[1], COUNTER_Z + 0.4), g)
        HB.hand_on_hip(h, "l", g)
    else:
        u = lin(t, T52_CLIMB0, T52_CLIMB0 + 2.4)
        x = lerp(H52[0], ST_X0 + ST_DX * (ST_N - 1) + 0.06, u)
        honey_on_stair(S, h, x, walking=True, ph=(t - T52_CLIMB0) * 2 * math.pi * 2.4)
        HB.look_at(h, JAR_SHELF, 0.6)
    S.expr(h, "deadpan")
    HB.look_at(a, (hx.x, hx.y, hx.z + 0.5), 1.0 - taunt)


# ================================================================ c53 계단 철거 → 한 발톱 매달리기 → 철퍼덕
L53, S53, E53 = seq([("e1n048", 0.2), ("e1n049", 0.62), ("e1n050", 0.12), ("e1n051", 0.6), ("e1n052", 0.45)])
C53_DUR = round(E53["e1n052"] + 0.35, 2)
T53_PULL = S53["e1n048"] + 0.55
T53_COL = T53_PULL + 0.12
T53_GRAB = T53_COL + 0.7
T53_DROP = S53["e1n052"] - 0.55
T53_LAND = T53_DROP + 0.42
HANG = (2.12, 0.24)
SHELF_EDGE = (2.30, 0.24, SHELF_Z + 0.01)
A53 = (1.12, 0.02)
LAND53 = (1.62, 0.05)
CAM53_WIDE = Cam((0.45, -1.4, 0.95), (1.5, 0.3, 0.8), 22)
CAM53_HANG = Cam((1.25, -0.85, 1.75), (2.1, 0.24, 1.55), 30)
CAM53_A = Cam((1.78, -0.5, 0.42), (A53[0], A53[1], 0.45), 32)
CAM53_FLOOR = Cam((1.32, -0.9, 0.62), (1.4, 0.05, 0.25), 28)


def c53_cam(S, t):
    if t < T53_COL + 0.3:
        return CAM53_WIDE
    if t < S53["e1n049"] - 0.05:          # 틸트 업
        k = ease(lin(t, T53_COL + 0.3, S53["e1n049"] - 0.1))
        return Cam(tuple(vlerp(CAM53_WIDE.loc, CAM53_HANG.loc, k)), tuple(vlerp(CAM53_WIDE.target, CAM53_HANG.target, k)),
                   lerp(22, 30, k))
    return sched(t, [(0.0, CAM53_A), (S53["e1n050"] - 0.05, CAM53_HANG), (S53["e1n051"] - 0.05, CAM53_A),
                     (E53["e1n051"] + 0.05, CAM53_HANG), (T53_DROP + 0.12, CAM53_FLOOR)])


def c53_pose(S, t):
    base(S)
    a, h = S.adele, S.honey
    jar = get_jar(S, open_=True)
    items = _stair(S)
    bottom = min(items, key=lambda it: (it["i"], it["lev"], it["j"]))
    pulled_loc = None
    if t >= T53_PULL:
        S.bpy.context.view_layer.update()
        hp = a.head.matrix_world @ _V((0, -0.11, -0.03))
        pulled_loc = (tuple(hp), (0.3, 0.2, 0.1))
    stair(S, built=None, t_col=(t - T53_COL) if t > T53_COL else None, pulled=bottom["k"], pulled_loc=pulled_loc)
    # ---- 허니: 계단 꼭대기 → 선반 모서리 짚고 단지 품에 → 와르르 → 한 발톱으로 대롱대롱, 다른 앞발로 꿀
    top_z = stair_top(ST_N - 1)
    if t < T53_DROP:
        drop = 0.07 * lin(t, T53_COL + 0.1, T53_GRAB) ** 2 if t > T53_COL + 0.1 else 0.0
        hang = ease(lin(t, T53_COL, T53_GRAB))
        x = lerp(ST_X0 + ST_DX * (ST_N - 1) + 0.06, HANG[0], ease(lin(t, 0.0, 0.5)))
        z = lerp(top_z + 0.03, top_z + 0.05 - drop + wobble(t, 2.2, 0.01, 2.0, T53_GRAB), hang)
        S.place(h, x, HANG[1], face_dir(0.15, -1.0), z)
        if t > T53_GRAB:
            h.root.rotation_euler.y = wobble(t, 1.1, R(7), 0.5, T53_GRAB)
        HB.reach(h, "r", (0.14, 0.0, 0.43), pole=(1.0, 0.3, -0.4), amt=1.0)
        reach_world(h, "r", SHELF_EDGE, ease(lin(t, 0.1, 0.5)), pole=(1.0, 0.3, -0.4))
        if t > T53_COL:
            for s, off in (("l", 0.0), ("r", 1.3)):
                getattr(h, "leg_" + s).rotation_euler.x = R(-14) * math.sin(t * 5 + off)
        take = ease(lin(t, 0.15, 0.7))
        eat = HB.env(t, S53["e1n050"] - 0.3, None, fade=0.3)
        shake = HB.env(t, S53["e1n051"] + 0.3, T53_DROP, fade=0.12)
        HB.reach(h, "l", (-0.04, -0.15, 0.2), pole=(1.0, 0.3, -0.6), amt=take)
        HB.reach(h, "l", (-0.02, -0.16, 0.37 + 0.03 * math.sin(t * 30) * shake), pole=(1.0, 0.3, -0.7), amt=eat)
        tilt = R(55) * eat + R(40) * shake
        HB.hold(h, "l", jar, (0.0, -0.035, -0.02), (R(90) - tilt, 0, R(90)))
        HB.look_at(h, (A53[0], A53[1], 0.4), HB.env(t, S53["e1n049"], E53["e1n050"] + 0.2))
        if E53["e1n050"] < t < S53["e1n051"] + 0.3 or t > S53["e1n051"] + 0.3:
            S.talk_override(h, chew(t, 1.8, 0.1, 0.35))
        S.expr(h, "deadpan")
    else:
        # 손 놓고 얼굴부터 철퍼덕 (꿀단지는 앞으로 굴러감)
        u = lin(t, T53_DROP, T53_LAND)
        p0 = _V((HANG[0], HANG[1], top_z - 0.02))
        p1 = _V((LAND53[0], LAND53[1], 0.06))
        p = p0.lerp(p1, u)
        p.z = lerp(p0.z, 0.06, u * u)
        pitch = R(90) * ease(lin(u, 0.2, 1.0))
        S.place(h, p.x, p.y, face_dir(-0.2, -1.0), p.z)
        h.root.rotation_euler.x = pitch
        if t > T53_LAND:
            sq = hop(t, T53_LAND, 0.18, 1.0)
            h.root.location.z = 0.06 - 0.015 * sq
            for s, off in (("l", 0.0), ("r", 0.7)):      # 다리 들려서 바르르
                getattr(h, "leg_" + s).rotation_euler.x = R(-60) + R(8) * math.sin(t * 9 + off) * (1 - lin(t, T53_LAND, T53_LAND + 1.5))
        for s in ("l", "r"):
            HB.arm(h, s, fwd=150, out=25, bend=10, amt=ease(lin(u, 0.1, 0.8)))
        S.expr(h, "deadpan")
        h._force_blink = 1.0
        jw = _fly((LAND53[0] + 0.1, LAND53[1], 1.2), (LAND53[0] - 0.25, LAND53[1] - 0.25, 0.04), lin(t, T53_DROP, T53_LAND + 0.1), 0.15)
        S.show(jar, tuple(jw), (R(90) * lin(t, T53_DROP, T53_LAND + 0.1), 0, R(40)))
    # ---- 아델: 계단 발치 — '계단 철거!' 맨 아래 돌 홱 → 와르르에 얼음 → 올려다봄 → 빨리 먹어! 발 동동
    S.place(a, A53[0], A53[1], cheat_face(A53, (ST_X0 + 0.3, ST_Y), 0.9))
    if t < T53_COL + 0.4:
        HB.look_at(a, (bottom["p"][0], bottom["p"][1], 0.03), HB.env(t, 0.0, T53_PULL + 0.3))
        grab = HB.env(t, S53["e1n048"] + 0.3, T53_PULL + 0.05, fade=0.12)
        yank = HB.env(t, T53_PULL, T53_COL + 0.4, fade=0.08)
        S.adele_body(tilt=R(40) * grab - R(18) * yank)
        S.expr(a, {"angry": 1.0} if t < T53_COL else {"shock": 1.0})
    else:
        up_pt = (HANG[0], HANG[1], 1.65)
        if t < T53_DROP + 0.1:
            HB.look_at(a, up_pt, 1.0)
        else:
            HB.look_at(a, (LAND53[0], LAND53[1], 0.1), ease(lin(t, T53_DROP + 0.1, T53_LAND)))
        S.expr(a, {"shock": 1.0} if t < S53["e1n050"] else {"angry": 0.7, "wide": 0.3})
        q = beat(t, S53["e1n049"] - 0.05, E53["e1n049"] + 0.15)
        HB.adele_flip(a, "l", up=95, fwd=20, amt=q)
        HB.adele_flip(a, "r", up=95, fwd=20, amt=q)
        HB.adele_pose_hands_on_hips(a, HB.env(t, E53["e1n049"] + 0.15, S53["e1n051"] - 0.1))
        hurry = HB.env(t, S53["e1n051"] - 0.1, E53["e1n051"] + 0.2, fade=0.1)
        if hurry > 0:
            HB.adele_pose_flail(a, t, hurry, hz=7)
            S.adele_body(lift=0.035 * abs(math.sin((t - S53["e1n051"]) * 2 * math.pi * 3.0)) * hurry)
        if t > T53_LAND:
            S.expr(a, {"deadpan": 1.0})
            HB.adele_flip(a, "l", up=10, fwd=0)
            HB.adele_flip(a, "r", up=10, fwd=0)
            HB.look_at(a, CAM53_FLOOR.loc, HB.env(t, S53["e1n052"] + 0.4, None, fade=0.15))


# ================================================================ c54 고무뱀 — 보안 3단계 → 널빤지 쿵
L54, S54, E54 = seq([("e1n053", 0.25), ("e1n054", 0.6), ("e1n055", 0.9), ("e1n056", 0.12)])
C54_DUR = round(E54["e1n056"] + 0.3, 2)
H54 = (1.25, 0.45)            # 콜드오픈 마루 구멍(0.45, 0.35, r 0.26) 오른쪽
H54_TURN = face_dir(1.0, -0.3)
A54 = (1.68, 0.55)
T54_BITE = E54["e1n053"] + 0.12
T54_FALL0, T54_FALL1 = E54["e1n054"] + 0.05, E54["e1n054"] + 0.45
T54_HOP = S54["e1n055"] - 0.35
CAM54_TWO = Cam((1.47, -0.85, 0.6), (1.45, 0.5, 0.34), 28)
CAM54_H = Cam((1.63, -0.4, 0.52), (1.25, 0.45, 0.42), 40)
CAM54_DOWN = Cam((0.99, -0.57, 0.92), (0.97, 0.55, 0.18), 28)


def honey_plank(S, pos, turn, fall, breathe=0.0, snore=0.0):
    """뻣뻣하게 뒤로 쿵: fall 0(섬)..1(누움). 반환: 가슴 윗면 월드 점."""
    h = S.honey
    a = R(90) * fall
    S.place(h, pos[0], pos[1], turn)
    h.root.rotation_euler = (-a, 0, turn)
    h.root.location.z = 0.085 * math.sin(a)
    for s in ("l", "r"):
        HB.arm(h, s, fwd=4, out=10, bend=6, amt=1.0)
    h.hips.scale = (1 + 0.02 * breathe + 0.05 * snore, 1, 1 + 0.03 * breathe + 0.08 * snore)
    S.bpy.context.view_layer.update()
    c = h.chest.matrix_world.translation.copy()
    up = h.chest.matrix_world.to_3x3() @ _V((0, -1, 0))
    return c + up.normalized() * (0.09 + 0.012 * snore)


def snake_in_flipper(S, t, amt_wave=1.0, head_on=True):
    """아델 오른 날개 끝에 걸린 고무뱀 (흔들흔들)."""
    root, hd, _ = snake_dangle(S)
    tip = flip_tip(S, "r")
    sw = math.sin(t * 2 * math.pi * 2.6) * amt_wave
    S.show(root, tuple(tip), (R(25) * sw, R(15) * math.sin(t * 7) * amt_wave, R(10) * sw))
    hd.scale = (1, 1, 1) if head_on else (0.0005, 0.0005, 0.0005)
    return root, hd


# ---- '죽은' 허니 비트 (T54_HOP 이후): 발로 콕콕 → 축 늘어진 팔 들었다 놓기 → 가슴 위로 폴짝(심폐소생 점프) → 가슴에 귀
T54_POKE = (S54["e1n055"] + 0.1, S54["e1n055"] + 0.45)       # 발로 콕, 콕
T54_ROUND = (S54["e1n055"] + 0.62, S54["e1n055"] + 0.95)     # 허니 몸 뒤쪽(어깨 옆)으로 종종
T54_ARM = (S54["e1n055"] + 1.0, E54["e1n055"] - 0.08)        # 팔 들어 올림 .. 놓음
T54_UP = (S54["e1n056"] - 0.12, S54["e1n056"] + 0.2)         # 가슴 위로 폴짝
T54_LISTEN = E54["e1n056"] + 0.02
A54_POKE = (1.52, 0.5)
A54_SIDE = (0.93, 0.88)
CAM54_POKE = Cam((2.02, -0.52, 0.62), (1.22, 0.52, 0.22), 30)
CAM54_ARM = Cam((0.98, -0.3, 0.88), (0.95, 0.68, 0.27), 30)
CAM54_CHEST = Cam((0.98, -0.42, 0.86), (0.99, 0.52, 0.34), 32)


CAM54_LISTEN = Cam((0.86, -0.62, 0.8), (0.86, 0.5, 0.3), 28)


def _push(c, k):
    return Cam(tuple(_V(c.loc).lerp(_V(c.target), k)), c.target, c.lens)


def c54_cam(S, t):
    r0, dd = S54["e1n056"], D("e1n056")
    return sched(t, [(0.0, CAM54_TWO), (S54["e1n054"] - 0.05, CAM54_H), (E54["e1n054"] + 0.02, CAM54_TWO),
                     (T54_HOP + 0.1, _push(CAM54_POKE, 0.12 * ease(lin(t, T54_HOP, T54_ROUND[0])))),
                     (T54_ROUND[0] + 0.12, CAM54_ARM),
                     (T54_UP[0] + 0.02, CAM54_DOWN),
                     (r0 + 0.33 * dd, _push(CAM54_CHEST, 0.1 * ease(lin(t, r0 + 0.33 * dd, r0 + dd)))),
                     (T54_LISTEN, CAM54_LISTEN)])


def snore_bubble(S, amt, pop=0.0):
    """허니 코에서 부풀어 오르는 콧방울 (amt 0..1, pop>0 이면 터짐)."""
    if "p2_bubble" not in S.extra:
        import animals as A
        m = _mat("p2_bubble_mat", (0.75, 0.9, 1.0), rough=0.03, trans=0.85, ior=1.15, coat=1.0)
        S.extra["p2_bubble"] = _reg(S, "p2_bubble", A.sphere("p2_bubble", 1.0, m, (0, 0, 0), seg=24))
    o = S.extra["p2_bubble"]
    if amt <= 0.02 or pop >= 1.0:
        return
    h = S.honey
    r = 0.012 + 0.05 * amt
    r *= 1 + 0.5 * pop
    S.show(o, (0.012, -0.2 - r * 0.8, -0.004), (0, 0, 0), parent=h.head, scale=(r, r, r * 0.95))


def c54_dead(S, t):
    """T54_HOP 이후: 널빤지처럼 누운 허니 + 아델의 생사 확인. 반환: 가슴 윗면 월드 점."""
    a, h = S.adele, S.honey
    r0, dd = S54["e1n056"], D("e1n056")
    words = ((0.0, 0.3), (0.33, 0.62), (0.65, 1.0))
    # 가슴 위 점프(월세/관리비/와이파이)마다 허니 몸이 눌렸다 튐
    sq = 0.0
    for k2, (f0, f1) in enumerate(words):
        sq += max(0.0, math.sin(math.pi * lin(t, r0 + f0 * dd, r0 + f0 * dd + 0.22))) * (0.6 + 0.2 * k2)
    chest = honey_plank(S, H54, H54_TURN, 1.0, snore=-0.9 * sq)
    # 발로 찔릴 때 통째로 덜컹 (뻣뻣)
    rock = wobble(t, 7, 1.0, 9, T54_POKE[0] + 0.08) + wobble(t, 7, 1.0, 9, T54_POKE[1] + 0.08)
    h.root.rotation_euler.y += R(5) * rock
    h.root.location.x -= 0.012 * abs(rock)
    # 먼 쪽(오른) 팔: 아델이 들어 올렸다가 놓으면 툭 — 바닥에서 한 번 튐
    lift = ease(lin(t, T54_ARM[0], T54_ARM[0] + 0.3))
    dt = t - T54_ARM[1]
    if dt > 0:
        lift = max(0.0, 1 - (dt / 0.13) ** 2) if dt < 0.13 else 0.16 * abs(math.sin((dt - 0.13) * 14)) * math.exp(-(dt - 0.13) * 9)
    HB.arm(h, "r", fwd=82, out=4, bend=8 + 50 * (1 - lift) * (lift > 0.02), amt=lift)
    h.root.rotation_euler.y += R(2.5) * wobble(t, 9, 1.0, 10, T54_ARM[1] + 0.13)
    # 다리 경련 (왼다리 발끝이 한 번 파르르) — 살아 있다는 떡밥
    tw = wobble(t, 11, 1.0, 7, r0 + 0.62 * dd)
    h.knee_l.rotation_euler.x += R(16) * abs(tw)
    S.expr(h, "wide")
    h._force_blink = 1.0
    # ---- 아델
    S.bpy.context.view_layer.update()
    hand = h.hand_r.matrix_world.translation.copy()
    on_chest = (chest.x + 0.14, chest.y + 0.02)
    sroot, shd, _ = snake_dangle(S)          # 뱀 잔해는 바닥에 (c55 와 같은 자리)
    S.show(sroot, (H54[0] + 0.42, H54[1] - 0.1, 0.012), (R(90), 0, R(70)))
    shd.scale = (0.0005,) * 3
    if t < T54_ROUND[0]:
        # 살금살금 다가가 발끝으로 콕, 콕
        HB.adele_walk(S, a, A54, A54_POKE, T54_HOP, T54_POKE[0] - 0.05, t, rate=4.0, turn_to=face_dir(-1, -0.45))
        for i, tp in enumerate(T54_POKE):
            k = math.sin(math.pi * lin(t, tp, tp + 0.2))
            if k > 0:
                ft = a.feet[0]
                ft.rotation_euler.x -= R(55) * k
                ft.location.z += 0.05 * k
                ft.location.y -= 0.05 * k
                S.adele_body(tilt=R(-10) * k, roll=R(-6) * k)
        HB.adele_flip(a, "l", up=35, fwd=-20); HB.adele_flip(a, "r", up=35, fwd=-20)
        HB.look_at(a, (H54[0] - 0.3, H54[1], 0.15), 1.0)
        a.head.rotation_euler.y += R(14) * ease(lin(t, T54_POKE[1] + 0.2, T54_ROUND[0]))      # 갸웃
        S.adele_face({"scared": 0.7, "shock": 0.3})
    elif t < T54_UP[0]:
        HB.adele_walk(S, a, (A54_POKE[0], 0.92), A54_SIDE, T54_ROUND[0], T54_ROUND[1], t, rate=5.0,
                      turn_to=face_dir(-0.05, -1), flips=False)
        up = lin(t, T54_ARM[0], T54_ARM[0] + 0.3)
        HB.adele_pose_point(a, "l", tuple(hand), ease(up) * (t < T54_ARM[1]), look=False)
        HB.adele_pose_point(a, "r", tuple(hand), ease(up) * (t < T54_ARM[1]), look=False)
        S.adele_body(tilt=R(16) * (1 - ease(up)) * (t > T54_ARM[0] - 0.1) + R(8) * (t > T54_ARM[1]))
        HB.look_at(a, tuple(hand) if t < T54_ARM[1] + 0.1 else (chest.x, chest.y, 0.05), 1.0)
        if t > T54_ARM[1]:      # 툭 — 움찔, 날개로 부리를 가림
            fr = ease(lin(t, T54_ARM[1], T54_ARM[1] + 0.12))
            HB.adele_flip(a, "l", up=40, fwd=95, amt=fr); HB.adele_flip(a, "r", up=40, fwd=95, amt=fr)
            S.adele_body(lift=hop(t, T54_ARM[1] + 0.1, 0.16, 0.05))
            S.adele_face("scream")
        else:
            S.adele_face({"scared": 1.0})
    else:
        u = lin(t, *T54_UP)
        px, py = vlerp(A54_SIDE, on_chest, ease(u))
        li = ease(lin(t, T54_LISTEN, T54_LISTEN + 0.22))
        S.place(a, px, py, lerp(face_dir(-0.75, -1), face_dir(-1, -0.12), li),
                lerp(0.0, chest.z - 0.02, u) + 0.2 * math.sin(math.pi * min(1, u)))
        S.adele_face({"shock": 0.5, "shout": 0.6})
        hh = S.world(h.head)
        HB.look_at(a, hh, 1.0)
        # 월세 반은?! 관리비는?! 와이파이 비번은?! — 단어마다 가슴 위에서 쿵쿵 뛰며 날개 번쩍 (점점 높게)
        for k2, (f0, f1) in enumerate(words):
            e = beat(t, r0 + f0 * dd, r0 + f1 * dd, 0.08)
            if e > 0:
                HB.adele_flip(a, "l", up=80 + 30 * k2, fwd=20, amt=e if k2 != 0 else e * 0.4)
                HB.adele_flip(a, "r", up=80 + 30 * k2, fwd=20, amt=e if k2 != 1 else e * 0.4)
            jp = math.sin(math.pi * lin(t, r0 + f0 * dd - 0.2, r0 + f0 * dd + 0.02))
            if 0 < jp:
                a.root.location.z += (0.07 + 0.035 * k2) * jp
            a.root.location.z -= 0.03 * max(0.0, math.sin(math.pi * lin(t, r0 + f0 * dd, r0 + f0 * dd + 0.22)))
        if t > r0 + 0.65 * dd:
            HB.look_at(a, CAM54_CHEST.loc, 0.8 * beat(t, r0 + 0.8 * dd, T54_LISTEN, 0.12))
        # 가슴에 귀를 댄다
        if li > 0:
            S.adele_body(tilt=R(56) * li)
            a.head.rotation_euler = (R(-10) * li, R(-40) * li, R(-55) * li)
            HB.adele_flip(a, "l", up=30, fwd=-30, amt=li); HB.adele_flip(a, "r", up=30, fwd=-30, amt=li)
            S.adele_face({"scared": 0.6, "whisper": 0.4}, look=(0.6, 0.3))
    return chest




def c54_pose(S, t):
    base(S)
    a, h = S.adele, S.honey
    chest = None
    # ---- 아델: '보안 3단계! 뱀이다!' 고무뱀을 날개 끝에 걸고 흔들며 들이밂 → 허니가 뱀 머리를 먹자 얼음
    if t < T54_HOP:
        S.place(a, A54[0], A54[1], cheat_face(A54, H54, 0.7))
        thrust = HB.env(t, S54["e1n053"] + 0.5, T54_BITE + 0.1, fade=0.2)
        HB.adele_flip(a, "r", up=lerp(60, 75, thrust), fwd=lerp(20, 70, thrust))
        wv = math.sin(t * 2 * math.pi * 2.6) * (1 - 0.7 * thrust)
        HB.adele_flip(a, "l", up=40 + 30 * wv, fwd=10, amt=HB.env(t, S54["e1n053"], T54_BITE))
        S.adele_body(tilt=R(12) * thrust, lift=0.015 * abs(wv) * (t < T54_BITE))
        HB.look_at(a, (H54[0], H54[1], 0.45), 1.0)
        if t < T54_BITE:
            snake_in_flipper(S, t, 1.0 - 0.6 * thrust)
            S.expr(a, {"smug": 0.6, "angry": 0.4})
        else:
            snake_in_flipper(S, t, 0.3, head_on=False)
            S.expr(a, {"shock": 1.0})
            HB.look_at(a, CAM54_TWO.loc, HB.env(t, S54["e1n054"] - 0.2, T54_FALL0, fade=0.12))
            if t > T54_FALL0:
                HB.look_at(a, (H54[0], H54[1], 0.05), ease(lin(t, T54_FALL0, T54_FALL0 + 0.3)))
                S.adele_body(lift=hop(t, T54_FALL1, 0.18, 0.04))
    else:
        chest = c54_dead(S, t)
    # ---- 허니
    if t < T54_FALL0:
        S.place(h, H54[0], H54[1], H54_TURN)
        HB.look_at(h, (A54[0], A54[1], 0.45), 1.0)
        HB.arms_crossed(h, HB.env(t, 0.0, T54_BITE - 0.2, fade=0.2))
        grab = HB.env(t, T54_BITE - 0.25, T54_BITE + 0.15, fade=0.1)
        S.bpy.context.view_layer.update()
        hp = S.extra["p2_snake"][1].matrix_world.translation
        if t < T54_BITE:
            reach_world(h, "r", (hp.x, hp.y, hp.z), grab, pole=(1.0, 0.3, -0.6))
        else:
            mouth = HB.env(t, T54_BITE, T54_BITE + 0.35, fade=0.08)
            HB.reach(h, "r", (0.03, -0.14, 0.37), pole=(1.0, 0.2, -0.8), amt=mouth)
        if T54_BITE + 0.05 < t < S54["e1n054"]:
            S.talk_override(h, chew(t, 2.6, 0.1, 0.4))
        # 맛없어. — 진지한 시식평 (고개 갸웃)
        h.neck.rotation_euler.y += R(10) * beat(t, S54["e1n054"], E54["e1n054"])
        if t > E54["e1n054"] - 0.1:
            stiff = ease(lin(t, E54["e1n054"] - 0.1, T54_FALL0))
            for s in ("l", "r"):
                HB.arm(h, s, fwd=0, out=3, bend=2, amt=stiff)
            S.expr(h, "wide")
            h.root.location.z += 0.005 * math.sin(t * 60) * stiff
        else:
            S.expr(h, "deadpan")
    elif t < T54_HOP:
        fall = ease(lin(t, T54_FALL0, T54_FALL1)) ** 1.6
        breathe = math.sin(t * 2 * math.pi * 0.3) * (t > T54_FALL1 + 0.5)
        chest = honey_plank(S, H54, H54_TURN, fall, breathe=0.0)
        S.expr(h, "wide")
        h._force_blink = 1.0 if t > T54_FALL1 + 0.4 else None
    if t >= T54_BITE + 0.35:
        S.extra["p2_snake"][1].scale = (0.0005, 0.0005, 0.0005)


# ================================================================ c55 가슴 위 — 드르렁 / 잤어 / 돌 취소
L55, S55, E55 = seq([("e1n057", 0.3), ("e1n058", 0.42), ("e1n059", 0.6), ("e1n060", 0.12), ("e1n061", 0.14),
                     ("e1n062", 0.12)])
C55_DUR = round(E55["e1n062"] + 0.3, 2)
PEB_SC = 1.9
T55_PLACE = 0.0
T55_WAKE = S55["e1n059"] - 0.12
T55_GRAB = S55["e1n062"] - 0.05


def c55_geo(S):
    chest = honey_plank(S, H54, H54_TURN, 1.0)
    return chest


A55 = (1.5, 0.86)                 # 아델이 허니 옆(뒤쪽)에 벌렁 눕는 자리 (발 위치; 머리는 -x 쪽)
A55_TURN = face_dir(1.0, -0.12)
T55_OFF = (0.45, 0.82)            # 가슴에서 내려옴
T55_FLOP = (S55["e1n057"] + 0.62, S55["e1n057"] + 1.0)      # '혼자 못 잔단 말이야' — 옆에 털썩
T55_UPA = (T55_WAKE + 0.02, T55_WAKE + 0.3)                  # 허니가 벌떡 → 아델 튀어 일어남
CAM55_LIE = Cam((1.05, -0.4, 1.0), (1.03, 0.74, 0.2), 28)
CAM55_SNORE = Cam((0.5, -0.22, 0.46), (0.66, 0.5, 0.16), 34)
CAM55_TWO = Cam((1.84, -0.4, 0.6), (1.36, 0.64, 0.42), 28)
CAM55_H = Cam((1.55, -0.32, 0.56), (1.25, 0.45, 0.5), 40)


def c55_cam(S, t):
    a = S.adele
    ap = HB.world_matrix(a.head).translation
    adele_cu = Cam(tuple(ap + Vector((-0.12, -0.7, 0.06))), tuple(ap + Vector((0, 0, 0.0))), 38)
    hp = HB.world_matrix(S.honey.head).translation
    CAM55_SNORE = Cam(tuple(hp + Vector((-0.22, -0.4, 0.62))), tuple(hp + Vector((0.03, 0.0, 0.06))), 40)
    return sched(t, [(0.0, CAM54_LISTEN), (T55_OFF[0] + 0.05, _push(CAM55_LIE, 0.1 * ease(lin(t, 0.5, 2.4)))),
                     (S55["e1n058"] - 0.12, _push(CAM55_SNORE, 0.12 * ease(lin(t, S55["e1n058"], E55["e1n058"])))),
                     (T55_WAKE - 0.1, CAM55_TWO),
                     (S55["e1n060"] - 0.05, adele_cu),
                     (S55["e1n061"] - 0.05, _push(CAM55_H, 0.12 * ease(lin(t, S55["e1n061"], E55["e1n061"])))),
                     (S55["e1n062"] - 0.1, _push(CAM55_TWO, 0.08))])


def c55_pose(S, t):
    base(S)
    a, h = S.adele, S.honey
    s58, e58 = S55["e1n058"], E55["e1n058"]
    snore = 0.0
    if s58 - 0.5 < t < T55_WAKE:
        snore = max(0.0, math.sin((t - s58 + 0.5) * math.pi / 0.85)) ** 2
    # ---- 허니: 누워 있다가 '잤어'에 관 뚜껑 열리듯 뻣뻣하게 벌떡 (오버슈트)
    rise = back(lin(t, T55_WAKE, T55_WAKE + 0.24), 2.6)
    chest = honey_plank(S, H54, H54_TURN, 1.0 - rise, snore=snore * (1 - rise))
    if t < T55_WAKE:
        S.expr(h, "sleepy")
        h._force_blink = 1.0
        # 다리 경련 + 발가락 꼼지락 (아델이 울 때 뒤에서)
        tw = wobble(t, 10, 1.0, 6, S55["e1n057"] + 1.25)
        h.knee_r.rotation_euler.x += R(18) * abs(tw)
        h.leg_r.rotation_euler.x -= R(8) * abs(tw)
        S.talk_override(h, 0.25 + 0.55 * snore if t > s58 - 0.5 else 0.0)
        # 콧방울: 드르렁 동안 부풀었다가 깰 때 퐁
        bub = ease(lin(t, s58 - 0.35, e58 + 0.2)) * (0.75 + 0.25 * math.sin((t - s58) * 9))
        snore_bubble(S, bub, pop=lin(t, T55_WAKE - 0.08, T55_WAKE - 0.01))
    else:
        h._force_blink = None
        S.expr(h, "wide" if t < T55_WAKE + 0.3 else "deadpan")
        h.root.rotation_euler.x += R(4) * wobble(t, 5, 1.0, 7, T55_WAKE + 0.24)
        HB.arms_rest(h, 1.0)
    # ---- 조약돌: 부리 → 허니 가슴(조의금) → 허니가 일어나며 손에 쥠 → '돌 취소' 아델이 부리로 회수
    peb = S.prop("smallest_pebble", key="p2_smallpeb")
    if t < 0.4:
        S.show(peb, (0, -0.12, -0.03), (0, 0, 0), parent=a.head, scale=PEB_SC)
    elif t < T55_WAKE:
        S.show(peb, (chest.x - 0.05, chest.y - 0.06, chest.z - 0.005), (0, 0, 0), scale=PEB_SC)
    elif t < T55_GRAB + 0.12:
        HB.arm(h, "r", fwd=52, out=6, bend=58, amt=1.0)
        S.show(peb, (0.0, -0.035, -0.02), (0, 0, 0), parent=h.hand_r, scale=PEB_SC)
        HB.look_at(h, tuple(HB.world_matrix(h.hand_r).translation), HB.env(t, T55_WAKE + 0.35, S55["e1n060"], fade=0.15) * 0.8)
    else:
        HB.arm(h, "r", fwd=52, out=6, bend=58, amt=1 - ease(lin(t, T55_GRAB + 0.3, T55_GRAB + 0.6)))
        S.show(peb, (0, -0.12, -0.03), (0, 0, 0), parent=a.head, scale=PEB_SC)
    if t > T55_WAKE + 0.3:
        HB.shrug(h, 0.7 * beat(t, S55["e1n061"], E55["e1n061"] + 0.1), side="l")
        HB.look_at(h, (A55[0], A55[1], 0.55), 0.8 * HB.env(t, S55["e1n060"], None, fade=0.2))
    # ---- 아델
    on_chest = (chest.x + 0.14, chest.y + 0.02) if t < T55_WAKE else (0.0, 0.0)
    if t < T55_OFF[0]:
        # 가슴에 귀 → 고개 들고 제일 작은 조약돌을 가슴에 올려 줌
        S.place(a, on_chest[0], on_chest[1], face_dir(-1, -0.12), chest.z - 0.02)
        li = 1 - ease(lin(t, 0.12, 0.4))
        S.adele_body(tilt=R(56) * li + R(30) * (1 - li))
        a.head.rotation_euler = (R(-10) * li, R(-40) * li, R(-55) * li)
        S.adele_face({"sad": 0.8, "scared": 0.3})
    elif t < T55_FLOP[0]:
        u = lin(t, *T55_OFF)
        px, py = vlerp(on_chest, A55, ease(u))
        S.place(a, px, py, lerp(face_dir(-1, -0.12), A55_TURN, ease(u)), lerp(chest.z - 0.02, 0.0, u) + 0.1 * math.sin(math.pi * min(1, u)))
        a.head.rotation_euler.x += R(22) * ease(lin(t, T55_OFF[1], T55_FLOP[0]))       # 고개 푹
        HB.adele_flip(a, "l", up=8, fwd=0); HB.adele_flip(a, "r", up=8, fwd=0)
        S.adele_face("sad")
    elif t < T55_UPA[0]:
        # 옆에 털썩 누움 (허니와 나란히) — 날개로 얼굴을 가리고 훌쩍
        fl = lin(t, *T55_FLOP)
        fall = fl * fl
        S.place(a, A55[0], A55[1], A55_TURN)
        a.root.rotation_euler.x = -R(84) * fall
        a.root.location.z += 0.085 * fall + 0.03 * math.sin(math.pi * lin(t, T55_FLOP[1], T55_FLOP[1] + 0.22)) * (fl >= 1)
        sob = HB.env(t, T55_FLOP[1], s58 - 0.1, fade=0.25)
        HB.adele_flip(a, "l", up=45, fwd=95, amt=sob * 0.9)
        HB.adele_flip(a, "r", up=45, fwd=95, amt=sob * 0.9)
        S.adele_body(roll=R(4) * math.sin(t * 13) * sob)
        a.body.scale = (1 - 0.05 * sob, 1 - 0.05 * sob, 1 - 0.07 * sob)
        S.adele_face("sad", look=(0.0, 0.5))
        if t > s58 - 0.1:     # 드르렁 — 울다 멈칫, 고개만 허니 쪽으로 스윽
            lk = ease(lin(t, s58 + 0.05, s58 + 0.35))
            a.head.rotation_euler.z += R(-70) * lk
            a.head.rotation_euler.x += R(-18) * lk
            S.adele_face({"deadpan": 0.9 * lk, "sad": 1 - lk}, look=(-0.8 * lk, 0.0))
    else:
        # 허니가 벌떡 → 아델도 용수철처럼 튀어 일어나 깃털 곤두
        u = lin(t, *T55_UPA)
        S.place(a, A55[0], A55[1], lerp(A55_TURN, cheat_face(A55, H54, 0.9), ease(lin(t, T55_UPA[0], T55_UPA[1] + 0.2))))
        a.root.rotation_euler.x = -R(84) * (1 - back(u, 2.2))
        a.root.location.z += 0.085 * (1 - ease(u)) + hop(t, T55_UPA[0], 0.42, 0.16)
        pf = (1 - ease(lin(t, T55_UPA[1] + 0.15, S55["e1n060"]))) * ease(u)
        adele_puff(S, 0.3 * pf, 0.012 * math.sin(t * 70) * pf)
        HB.adele_flip(a, "l", up=100, fwd=10, amt=pf); HB.adele_flip(a, "r", up=100, fwd=10, amt=pf)
        HB.look_at(a, (H54[0], H54[1], 0.6), 1.0)
        S.adele_face({"scream": 1.0} if t < S55["e1n060"] - 0.1 else {"shout": 1.0})
        # 고무뱀이잖아! — 바닥의 뱀 잔해를 가리키며 발 구름
        s60, e60 = S55["e1n060"], E55["e1n060"]
        p = beat(t, s60 - 0.05, e60 + 0.1)
        HB.adele_pose_point(a, "l", (H54[0] + 0.42, H54[1] - 0.1, 0.02), p, look=False)
        a.root.location.z += 0.04 * abs(math.sin((t - s60) * math.pi * 3.5)) * p
        S.adele_body(tilt=R(8) * p)
        if e60 < t < T55_GRAB:
            S.adele_face("angry")
            HB.adele_pose_hands_on_hips(a, HB.env(t, e60 + 0.1, T55_GRAB, fade=0.2))
        # 돌 취소 — 허니 손의 조약돌을 부리로 홱 회수 → 팔짱, 건조하게
        grab = HB.env(t, T55_GRAB - 0.08, T55_GRAB + 0.25, fade=0.08)
        if grab > 0:
            hp = HB.world_matrix(h.hand_r).translation
            a.root.location.x += (hp.x + 0.2 - A55[0]) * grab * 0.8
            a.root.location.y += (hp.y + 0.12 - A55[1]) * grab * 0.8
            S.adele_body(tilt=R(34) * grab)
        if t > T55_GRAB + 0.12:
            HB.adele_pose_arms_crossed(a, HB.env(t, T55_GRAB + 0.2, None, fade=0.2))
            S.adele_face("deadpan")
            HB.look_at(a, CAM55_TWO.loc, HB.env(t, E55["e1n062"] - 0.2, None, fade=0.15))
    # 뱀 잔해: 바닥에 떨어진 몸통
    root, hd, _ = snake_dangle(S)
    S.show(root, (H54[0] + 0.42, H54[1] - 0.1, 0.012), (R(90), 0, R(70)))
    hd.scale = (0.0005,) * 3


# ================================================================ c56 둥지 — 최종 단계! / 래리 손
L56, S56, E56 = seq([("e1n063", 0.3), ("e1n064", 0.1), ("e1n065", 0.5)])
C56_DUR = round(E56["e1n065"] + 0.6, 2)
A56_NEST = (JAR_NEST[0] - 0.19, JAR_NEST[1] - 0.06)
A56 = (1.5, 1.4)
LARRY_SILL = (1.36, 2.8, 0.76)
GRABS56 = [(S56["e1n063"] + 0.25, S56["e1n063"] + 1.15), (S56["e1n064"] - 0.1, S56["e1n064"] + 0.8),
           (S56["e1n065"] + 0.35, S56["e1n065"] + 1.25)]
T56_HOP = E56["e1n063"] + 0.02
T56_WAVE0 = GRABS56[2][1] - 0.05
CAM56 = Cam((1.35, 0.45, 0.82), (1.85, 1.75, 0.62), 30)         # 앞: 아델(왼쪽) / 뒤: 둥지 돌무더기 + 창틈의 손
CAM56_A = Cam((1.42, 0.62, 0.8), (1.86, 1.75, 0.64), 30)
CAM56_CU = Cam((1.6, 0.8, 1.12), (1.93, 1.76, 0.7), 30)        # 꿀단지를 돌무더기에 파묻는 클로즈업
T56_SINK = (0.5, 0.9)
N_COV = 16


def nest(S, take=None, key="p2_nest", loc=NEST):
    ne = S.prop("pebble_nest", key=key, center=(0, 0, 0), n=64, inner=0.09, outer=0.21, seed=5)
    S.show(ne, loc, (0, 0, 0))
    kids = sorted(ne.children, key=lambda o: o.name)
    hk = key + "_home"
    if hk not in S.extra:
        S.extra[hk] = [(o.location.copy(), o.rotation_euler.copy()) for o in kids]
        wdir = _V((-0.75, 0.66, 0))
        S.extra[key + "_order"] = sorted(range(len(kids)),
                                         key=lambda i: -(kids[i].location.x * wdir.x + kids[i].location.y * wdir.y))
    home = S.extra[hk]
    for i, o in enumerate(kids):
        o.location, o.rotation_euler = home[i][0].copy(), home[i][1].copy()
    for i, w in (take or {}).items():
        kids[i].location = (0, 0, -30) if w is None else _V(w) - _V(loc)
    return ne, kids


def larry_reach(S, target, t, grab=0.0, body=LARRY_SILL, crouch=0.55):
    """창틀 밖에 웅크린 래리: 오른팔만 쭉 늘여 target 에 손."""
    L, lr = S.L, S.larry
    target = _V(target)
    bx, by, bz = body
    S.place(lr, bx, by, face_dir(NEST[0] - bx, NEST[1] - by), bz)
    L.larry_pose(lr, crouch)
    lr.arm_l.rotation_euler = (R(35), 0, R(10))
    S.bpy.context.view_layer.update()
    sh = lr.arm_r.matrix_world.translation.copy()
    d = target - sh
    pq = lr.arm_r.parent.matrix_world.to_quaternion()
    q = pq.inverted() @ d.normalized().to_track_quat("-Z", "Y")
    lr.arm_r.rotation_euler = q.to_euler()
    stretch = max(1.0, d.length / 0.165)
    th = 1.0 + 0.8 * min(1.0, stretch - 1.0)
    lr.arm_r.scale = (th, th, stretch)
    lr.elbow_r.rotation_euler = (0, 0, 0)
    lr.wrist_r.rotation_euler = (R(-35), 0, 0)
    lr.wrist_r.scale = (2.0 / th, 2.0 / th, 2.0 / stretch)
    L.larry_grab(lr, "r", grab)
    lr.neck.rotation_euler.x += R(4) * math.sin(t * 6)
    S.bpy.context.view_layer.update()
    return lr.hand_r.matrix_world.translation.copy()


def c56_cam(S, t):
    return sched(t, [(0.0, _push(CAM56_CU, 0.12 * ease(lin(t, 0.0, T56_HOP)))),
                     (T56_HOP - 0.05, _push(CAM56, 0.06 * ease(lin(t, T56_HOP, S56["e1n065"])))),
                     (S56["e1n065"] - 0.05, _push(CAM56_A, 0.1 * ease(lin(t, S56["e1n065"], T56_WAVE0)))),
                     (T56_WAVE0 - 0.1, CAM56)])


def c56_pose(S, t):
    base(S, window=0.35)
    a = S.adele
    jar = get_jar(S, key="p2_jar")
    order = S.extra.get("p2_nest_order")
    if order is None:
        nest(S)
        order = S.extra["p2_nest_order"]
    hide = _V((1.45, 2.32, 0.95))                      # 창틈 바로 안쪽 (손 대기 자리)
    take, carried = {}, []
    hand_t, grab_amt = hide.copy(), 0.0
    for gi, (g0, g1) in enumerate(GRABS56):
        batch = order[gi * 16:(gi + 1) * 16] if gi < 2 else []
        if t >= g1:
            for i in batch:
                take[i] = None
            continue
        if t < g0:
            continue
        u = lin(t, g0, g1)
        spot = (_V(NEST) + _V((-0.12, 0.08, 0.06))) if gi < 2 else _V((JAR_NEST[0], JAR_NEST[1], NEST[2] + 0.1))
        go, ret = ease(lin(u, 0.0, 0.35)), ease(lin(u, 0.55, 1.0))
        hand_t = hide.lerp(spot, go).lerp(hide, ret)
        hand_t.z += 0.08 * math.sin(math.pi * go) * (1 - ret)
        grab_amt = ease(lin(u, 0.35, 0.5))
        if u > 0.45:
            carried = batch if gi < 2 else ["jar"]
    # 빠이빠이: 단지 든 손을 창틈에서 흔듦
    wave = HB.env(t, T56_WAVE0, C56_DUR - 0.15, fade=0.15)
    if wave > 0:
        hand_t = hide + _V((0.05 * math.sin(t * 2 * math.pi * 2.4), -0.05, 0.12 * wave))
    vis = GRABS56[0][0] - 0.4 < t < C56_DUR - 0.12
    if vis:
        hand = larry_reach(S, hand_t, t, grab_amt if wave <= 0 else 0.9)
        if wave > 0:
            S.larry.wrist_r.rotation_euler = (R(-35), R(30) * math.sin(t * 2 * math.pi * 2.4), 0)
    else:
        S.larry.root.location = S.OFF
        hand = _V(S.OFF)
    nest(S, take)
    for n_, i in enumerate(carried):
        if i != "jar":
            take[i] = hand + _V(((n_ % 3 - 1) * 0.018, (n_ // 3 - 1) * 0.015, 0.012 * (n_ % 2)))
    nest(S, take)
    jar_taken = t > GRABS56[2][0] + 0.45 * (GRABS56[2][1] - GRABS56[2][0])
    cov = [S.prop("pebble", key=f"p2_cov{i}", seed=500 + i, size=0.075) for i in range(N_COV)]
    jar_buried = _V((JAR_NEST[0], JAR_NEST[1], NEST[2] - 0.035))
    t_take = GRABS56[2][0] + 0.45 * (GRABS56[2][1] - GRABS56[2][0])

    def cov_home(i):
        ang = i * 2.4
        k = N_COV - 1 - i                      # 아래 고리부터 쌓는다
        rr = 0.0 if k == 0 else (0.035 if k < 4 else (0.06 if k < 9 else 0.078))
        zz = 0.17 if k == 0 else (0.14 if k < 4 else (0.09 if k < 9 else 0.035))
        return jar_buried + _V((rr * math.cos(ang), rr * math.sin(ang) * 0.9, zz))

    if not jar_taken:
        # 먼저 카메라에 단지를 번쩍 보여 주고 → 돌무더기 한가운데에 꾹 눌러 박고 → 돌을 하나씩 덮어 봉긋한 무덤
        sink = ease(lin(t, *T56_SINK))
        show = _V((JAR_NEST[0] - 0.05, JAR_NEST[1] - 0.14, NEST[2] + 0.3 + 0.02 * math.sin(t * 9)))
        jp = show.lerp(jar_buried, sink)
        jp.z -= 0.012 * hop(t, T56_SINK[1], 0.12, 1.0)
        S.show(jar, tuple(jp), (R(-14) * (1 - sink), 0, R(20)))
        for i, c in enumerate(cov):
            dl = T56_SINK[1] + 0.03 + 0.05 * i
            u = lin(t, dl, dl + 0.2)
            p1 = cov_home(i)
            if u > 0:
                p0 = p1 + _V((-0.14, -0.1, 0.16))
                q = p0.lerp(p1, ease(u))
                q.z += 0.07 * math.sin(math.pi * min(1.0, u))
                S.show(c, tuple(q), (0.3 * i, 0.2, i))
    else:
        if vis:
            S.show(jar, tuple(hand + _V((0, 0, -0.07))), (R(15), 0, 0))
        # 단지가 쏙 빠지면서 돌무덤이 와르르 무너져 굴러떨어진다
        dtj = t - t_take
        for i, c in enumerate(cov):
            p1 = cov_home(i)
            ang = i * 2.4 + 0.5
            d = _V((math.cos(ang), -abs(math.sin(ang)) - 0.3, 0)).normalized()
            dd_ = max(0.0, dtj - 0.015 * (N_COV - 1 - i))
            q = p1 + d * (0.42 * dd_ * (1.0 + 0.2 * (i % 3)))
            q.z = p1.z + 0.7 * dd_ - 4.9 * dd_ * dd_
            edge = q.y < 1.5 or q.x < 1.83
            floor = 0.02 if edge else NEST[2] + 0.015
            if q.z < floor:
                q.z = floor + 0.03 * abs(math.sin(dd_ * 16)) * math.exp(-dd_ * 4)
            S.show(c, tuple(q), (0.3 * i + 9 * dd_, 0.2 + 7 * dd_, i))
    # ---- 아델: 둥지 위에서 파묻고 톡톡 '최종 단계! 돌 속에 꿀!' → 폴짝 내려와 카메라에 '완벽한 보안이야—'
    turn_cam = face_dir(CAM56.loc[0] - A56[0], CAM56.loc[1] - A56[1])
    if t < T56_HOP:
        S.place(a, *A56_NEST, face_dir(0.6, -1.0), NEST[2])
        push = ease(lin(t, T56_SINK[0] - 0.1, T56_SINK[0] + 0.25)) * (1 - ease(lin(t, T56_SINK[1], T56_SINK[1] + 0.25)))
        tap = max(0.0, math.sin(t * 2 * math.pi * 4)) * (T56_SINK[1] + 0.1 < t < T56_HOP - 0.1)
        pres = 1 - ease(lin(t, T56_SINK[0] - 0.15, T56_SINK[0] + 0.05))       # 단지를 번쩍 들어 보임
        S.adele_body(tilt=R(30) * push + R(10) * tap - R(6) * pres)
        HB.adele_flip(a, "l", up=30 + 25 * tap, fwd=50, amt=max(push, tap))
        HB.adele_flip(a, "r", up=30 + 25 * tap, fwd=50, amt=max(push, tap))
        HB.adele_flip(a, "l", up=60, fwd=80, amt=pres)
        HB.adele_flip(a, "r", up=60, fwd=80, amt=pres)
        # '최종 단계!' 날개 번쩍
        fin = beat(t, S56["e1n063"], S56["e1n063"] + 0.6, 0.1)
        HB.adele_flip(a, "r", up=140, fwd=10, amt=fin)
        HB.look_at(a, CAM56.loc, fin + 0.5 * beat(t, S56["e1n063"] + 0.7, E56["e1n063"]))
        S.expr(a, {"smug": 1.0})
    else:
        u = lin(t, T56_HOP, T56_HOP + 0.35)
        p = vlerp(A56_NEST, A56, ease(u))
        S.place(a, p[0], p[1], lerp(face_dir(0.6, -1.0), turn_cam, ease(lin(t, T56_HOP, T56_HOP + 0.4))),
                lerp(NEST[2], 0.0, u) + 0.12 * math.sin(math.pi * u))
        sq = hop(t, T56_HOP + 0.35, 0.14, 1.0)
        a.body.scale = (1 + 0.12 * sq, 1 + 0.12 * sq, 1 - 0.16 * sq)
        HB.look_at(a, CAM56.loc, ease(lin(t, T56_HOP + 0.2, T56_HOP + 0.4)))
        HB.adele_pose_hands_on_hips(a, HB.env(t, S56["e1n064"] + 0.1, S56["e1n065"], fade=0.25))
        a.head.rotation_euler.x += R(-10) * HB.env(t, S56["e1n064"] + 0.1, S56["e1n065"])
        S.expr(a, {"smug": 1.0})
        # OOH → '왜 우~ 해? 완벽하다니까?' 관객석에 억울: 두 날개 벌려 항의
        pro = HB.env(t, S56["e1n065"] - 0.1, E56["e1n065"] + 0.3, fade=0.15)
        if pro > 0:
            HB.adele_pose_shrug(a, pro)
            k = math.sin((t - S56["e1n065"]) * 2 * math.pi * 1.6)
            HB.adele_flip(a, "l", up=70 + 15 * k, fwd=35, amt=pro)
            HB.adele_flip(a, "r", up=70 - 15 * k, fwd=35, amt=pro)
            S.expr(a, {"angry": 0.6, "wide": 0.4})
            S.adele_body(lift=0.012 * abs(k) * pro)
        if t > E56["e1n065"] + 0.2:       # 흐뭇하게 끄덕끄덕 (등 뒤에서는 빠이빠이)
            S.expr(a, {"smug": 1.0})
            HB.adele_pose_hands_on_hips(a, HB.env(t, E56["e1n065"] + 0.2, None, fade=0.2))
            a._force_blink = 0.85
            a.head.rotation_euler.x += R(7) * math.sin(t * 2 * math.pi * 1.6)


# ================================================================ c57 빈 둥지 — 꿀 없어 ~ 상관없었어. ……꿀 전엔.
L57, S57, E57 = seq([("e1n066", 0.15), ("e1n067", 0.1), ("e1n068", 0.1), ("e1n069", 0.12), ("e1n070", 1.0),
                     ("e1n071", 0.6), ("e1n072", 0.1), ("e1n073", 0.12)])
C57_DUR = round(E57["e1n073"] + 0.35, 2)
A57 = (1.34, 1.06)
H57 = (1.7, 1.02)
HSNIFF = (1.78, 1.28)
PACK57 = (1.1, 1.0)
WIN_PT = (1.15, 2.45, 1.0)
CAM57_TWO = Cam((1.5, -0.08, 0.6), (1.52, 1.15, 0.4), 30)
CAM57_H = Cam((1.36, 0.28, 0.52), (1.7, 1.02, 0.45), 38)
CAM57_A = Cam((1.78, 0.05, 0.52), (1.3, 1.06, 0.4), 36)
CAM57_HCU = Cam((1.44, 0.48, 0.5), (1.7, 1.02, 0.47), 48)


def c57_cam(S, t):
    s = S57
    plan = [(0.0, CAM57_TWO), (s["e1n067"] - 0.05, CAM57_A), (s["e1n069"] - 0.05, CAM57_H),
            (E57["e1n069"] + 0.05, CAM57_TWO),
            (s["e1n070"] - 0.25, _push(CAM57_H, 0.12 + 0.2 * ease(lin(t, s["e1n070"] - 0.25, E57["e1n070"])))),   # ……아직. 푸시인
            (E57["e1n070"] + 0.05, CAM57_A),
            (s["e1n071"] - 0.05, CAM57_TWO), (s["e1n072"] - 0.05, CAM57_A), (s["e1n073"] - 0.05, "push")]
    c = sched(t, plan)
    if c == "push":
        k = ease(lin(t, s["e1n073"], E57["e1n073"]))
        return Cam(tuple(vlerp(CAM57_H.loc, CAM57_HCU.loc, k)), tuple(vlerp(CAM57_H.target, CAM57_HCU.target, k)),
                   lerp(38, 48, k))
    return c


def c57_pose(S, t):
    base(S, window=0.35)
    a, h = S.adele, S.honey
    order = S.extra.get("p2_nest_order")
    if order is None:
        nest(S)
        order = S.extra["p2_nest_order"]
    nest(S, {i: None for i in order[:32]})
    pack = S.prop("adele_backpack")
    S.show(pack, (PACK57[0], PACK57[1], 0.0), (R(-8), 0, R(25)), scale=0.85)
    s, e = S57, E57
    # ---- 허니: 둥지에 코 박고 킁킁 → 꿀 없어 → 아델 쪽으로 돌아섬
    if t < e["e1n066"] + 0.1:
        S.place(h, HSNIFF[0], HSNIFF[1], face_dir(0.47, 0.88))
        sn = HB.env(t, 0.0, e["e1n066"], fade=0.2)
        HB.lean(h, sn, 30)
        HB.look_at(h, (NEST[0], NEST[1], NEST[2] + 0.05), sn)
        h.neck.rotation_euler.x += R(5) * math.sin(t * 40) * sn
        HB.look_at(h, (A57[0], A57[1], 0.45), beat(t, s["e1n066"] + 0.3, e["e1n066"] + 0.3))
    else:
        HB.walk(S, h, HSNIFF, H57, e["e1n066"] + 0.1, e["e1n066"] + 0.7, t, rate=2.4,
                turn_to=cheat_face(H57, A57, 0.7), turn_from=face_dir(0.47, 0.88))
        HB.look_at(h, (A57[0], A57[1], 0.45), 1.0)
    S.expr(h, "deadpan")
    # 돌은 안 먹어. (팔짱) → ⏸ 배낭을 천천히 내려다봄 → ……아직. → 래리야. (창문 킁킁 → 가리킴) → 상관없었어. ……꿀 전엔.
    HB.arms_crossed(h, HB.env(t, s["e1n069"] - 0.1, s["e1n071"] - 0.1, fade=0.25))
    look_pack = HB.env(t, e["e1n069"] + 0.15, s["e1n071"] - 0.15, fade=0.6)
    HB.look_at(h, (PACK57[0], PACK57[1], 0.1), look_pack)
    if s["e1n070"] - 0.2 < t < s["e1n071"]:
        S.expr(h, {"deadpan": 0.5, "smug": 0.5})
    sniff = HB.env(t, s["e1n071"] - 0.3, e["e1n071"] + 0.1, fade=0.15)
    HB.look_at(h, WIN_PT, sniff)
    h.neck.rotation_euler.x += R(4) * math.sin(t * 40) * beat(t, s["e1n071"] - 0.3, s["e1n071"] + 0.1)
    HB.point(h, "r", WIN_PT, beat(t, s["e1n071"] + 0.1, e["e1n071"] + 0.4), look=False)
    HB.look_at(h, (A57[0], A57[1], 0.45), HB.env(t, s["e1n072"], None, fade=0.2))
    threat = HB.env(t, s["e1n073"] + 0.9, None, fade=0.35)
    if t > s["e1n073"]:
        HB.hands_on_hips(h, HB.env(t, s["e1n073"], None, fade=0.3))
        HB.lean(h, threat, 10)
        HB.look_at(h, CAM57_HCU.loc, threat * 0.8)
        S.expr(h, {"deadpan": 1 - threat * 0.6, "angry": threat * 0.6})
    # ---- 아델
    S.place(a, A57[0], A57[1], cheat_face(A57, H57, 0.7))
    hh = (H57[0], H57[1], 0.5)
    HB.look_at(a, hh, 1.0)
    HB.look_at(a, (NEST[0], NEST[1], NEST[2]), beat(t, s["e1n067"] - 0.25, s["e1n067"] + 0.3))
    fl = HB.env(t, s["e1n067"], e["e1n067"] + 0.05, fade=0.1)
    HB.adele_pose_flail(a, t, fl, hz=6)
    adele_puff(S, 0.35 * fl)
    S.expr(a, {"wide": 1.0} if t < s["e1n067"] else {"angry": 0.6, "shock": 0.4})
    jab = beat(t, s["e1n068"] - 0.05, e["e1n068"] + 0.2, 0.1)
    HB.adele_pose_point(a, "r", (H57[0], H57[1], 0.42), jab, look=False)
    S.adele_body(tilt=R(12) * jab)
    HB.adele_pose_hands_on_hips(a, HB.env(t, e["e1n068"] + 0.2, s["e1n070"], fade=0.3))
    if t > e["e1n070"]:        # ……아직. → 배낭 홱 끌어안기
        hug = HB.env(t, e["e1n070"] + 0.05, s["e1n072"] - 0.1, fade=0.15)
        S.expr(a, {"shock": 1.0})
        HB.look_at(a, (PACK57[0], PACK57[1], 0.1), hug * 0.5)
        HB.adele_pose_arms_crossed(a, hug)
        S.adele_body(tilt=R(-8) * hug)
        if hug > 0.05:
            S.show(pack, (0, -0.16, 0.26), (R(-10), 0, R(5)), parent=a.body, scale=0.8)
    if t > s["e1n071"]:
        HB.look_at(a, WIN_PT, beat(t, s["e1n071"] + 0.2, s["e1n072"]))
    yell = HB.env(t, s["e1n072"] - 0.05, e["e1n072"] + 0.15, fade=0.12)
    if yell > 0:
        S.expr(a, {"angry": 1.0})
        HB.adele_flip(a, "l", up=100, fwd=25, amt=yell)
        HB.adele_flip(a, "r", up=100, fwd=25, amt=yell)
        S.adele_body(lift=0.02 * abs(math.sin(t * 10)) * yell)
    if t > s["e1n073"] + 0.9:
        S.expr(a, {"shock": 0.7, "wide": 0.3})
        S.adele_body(tilt=R(-8) * threat)
        a.body.scale = (1 - 0.05 * threat, 1 - 0.05 * threat, 1 - 0.08 * threat)


# ================================================================ c58 벽 파기 — 창문 바로 옆이잖아! / 창문은 느려. / 내력벽
L58, S58, E58 = seq([("e1n074", 0.3), ("e1n075", 0.14), ("e1n076", 0.5)])
C58_DUR = round(E58["e1n076"] + 0.3, 2)
H58 = (HOLE_X, 2.16)
A58_IN, A58 = (1.3, 0.95), (0.7, 1.62)
WIN58 = (1.3, 2.1, 1.25)
T58_THUMP = [E58["e1n075"] + 0.08, E58["e1n075"] + 0.3]
T58_DIVE = E58["e1n075"] + 0.15
CAM58 = Cam((0.42, 0.42, 0.7), (0.45, 2.1, 0.4), 30)
CAM58_H = Cam((0.18, 1.25, 0.5), (0.23, 2.16, 0.42), 36)
CAM58_A = Cam((0.98, 0.98, 0.52), (0.7, 1.62, 0.42), 36)


def c58_cam(S, t):
    sh = 0.018 * math.sin(t * 65) * math.exp(-(t - T58_DIVE - 0.12) * 7) * (t > T58_DIVE + 0.12)     # 벽 뚫는 순간 흔들
    wide = Cam((CAM58.loc[0], CAM58.loc[1] + 0.25, CAM58.loc[2] + sh), (CAM58.target[0] + sh, CAM58.target[1], CAM58.target[2]), 30)
    return sched(t, [(0.0, CAM58), (S58["e1n074"] + 0.25, CAM58_A),
                     (S58["e1n075"] - 0.05, _push(CAM58_H, 0.15 * ease(lin(t, S58["e1n075"], T58_DIVE)))),
                     (T58_DIVE - 0.22, wide)])


def c58_pose(S, t):
    base(S, window=0.3)
    h, a = S.honey, S.adele
    hole(S)
    bricks_state(S, t_in=(t, 0.25, 0.1), t_out=None)
    chips_state(S, t)
    thump = ceiling_thump(S, t, T58_THUMP)
    a_head = (A58[0], A58[1], 0.5)
    tb = ease(lin(t, S58["e1n075"] - 0.3, S58["e1n075"] + 0.1)) * (1 - ease(lin(t, T58_DIVE - 0.25, T58_DIVE)))
    if t < T58_DIVE:
        y = H58[1] + 0.03 * ease(lin(t, 0.3, 1.5))
        S.place(h, H58[0], y, math.pi - R(150) * tb)
        dg = HB.env(t, -0.2, S58["e1n075"] - 0.2, fade=0.25)
        if dg > 0:
            HB.dig(h, 0.62 * dg, t, hz=3.4)
            mh_inv = h.hips.matrix_basis.inverted()
            d = BACK_Y - y - 0.03 + 0.06 * ease(lin(t, 0.3, 1.5))
            for s in ("l", "r"):
                ph = 2 * math.pi * 3.4 * t + (0.0 if s == "l" else math.pi)
                sx = -1.0 if s == "l" else 1.0
                p = Vector((sx * 0.075, -d + 0.035 * math.sin(ph), 0.2 + 0.1 * max(0.0, math.cos(ph))))
                HB.reach(h, s, mh_inv @ p, pole=(0.6, 1.0, 0.0), amt=dg)
            h.root.rotation_euler.y = R(4) * math.sin(t * 2 * math.pi * 1.7) * dg
        # 예비동작: 돌진 직전 몸을 뒤로 당겨 웅크림 (용수철)
        wind = ease(lin(t, T58_DIVE - 0.24, T58_DIVE - 0.04))
        if wind > 0:
            h.root.location.y -= 0.1 * wind
            HB.dig(h, 0.8 * wind, t, hz=0.0)
            h.hips.scale = (1 + 0.08 * wind, 1 - 0.1 * wind, 1 - 0.06 * wind)
        if tb > 0:
            HB.look_at(h, a_head, tb)
            HB.point(h, "r", (H58[0], BACK_Y, 0.25), beat(t, S58["e1n075"] + 0.1, E58["e1n075"]) * 0.8, look=False)
    else:
        u = back(lin(t, T58_DIVE, T58_DIVE + 0.3), 2.2)
        y = lerp(H58[1] + 0.03, 2.47, u)
        h.hips.scale = (1 - 0.08 * hop(t, T58_DIVE, 0.2, 1.0), 1 + 0.18 * hop(t, T58_DIVE, 0.2, 1.0), 1)   # 돌진 스트레치
        wig = math.sin((t - T58_DIVE) * 2 * math.pi * 3.0) * (1 if t > T58_DIVE + 0.4 else 0)
        S.place(h, H58[0] + 0.012 * wig, y, math.pi)
        HB.dig(h, 1.0, t, hz=4.0)
        h.root.rotation_euler.y = R(9) * wig
        h.root.location.z += 0.008 * abs(wig)
    S.expr(h, "deadpan")
    # ---- 아델: 들어오며 창문 삿대질 '창문 바로 옆이잖아!' → 할 말 잃음 → 쿵쿵에 화들짝 → 천장 → 카메라
    HB.adele_walk(S, a, A58_IN, A58, -0.2, 0.45, t, rate=4.0, turn_to=face_dir(-0.3, -1.0))
    hh = (H58[0], H58[1], 0.42)
    HB.look_at(a, hh, 1.0)
    S.expr(a, {"angry": 1.0})
    pt = beat(t, S58["e1n074"], E58["e1n074"] + 0.2, 0.15)
    jab = max(0.0, math.sin((t - S58["e1n074"]) * 2 * math.pi * 2.6)) * pt
    HB.adele_pose_point(a, "r", WIN58, pt, look=False)
    HB.adele_flip(a, "l", up=25 + 15 * jab, fwd=10, amt=pt)
    S.adele_body(tilt=R(8) * jab, lift=0.012 * jab)
    if t > E58["e1n074"]:
        HB.adele_pose_hands_on_hips(a, HB.env(t, E58["e1n074"] + 0.2, T58_THUMP[0], fade=0.25))
        S.expr(a, {"deadpan": 0.6, "angry": 0.4})
    if t > T58_THUMP[0] - 0.02:
        jolt = hop(t, T58_THUMP[0], 0.22, 1.0)
        puff = back(lin(t, T58_THUMP[0], T58_THUMP[0] + 0.15)) * (1 - ease(lin(t, T58_THUMP[0] + 0.6, T58_THUMP[0] + 1.0)))
        adele_puff(S, 0.5 * puff)
        HB.adele_pose_flail(a, t, HB.env(t, T58_THUMP[0], T58_THUMP[0] + 0.7, fade=0.08), hz=6)
        S.adele_body(lift=0.05 * jolt)
        up_ = HB.env(t, T58_THUMP[0] + 0.1, S58["e1n076"] + 1.1, fade=0.15)
        HB.look_at(a, (A58[0] - 0.3, A58[1], 2.9), up_)
        a.head.rotation_euler.x += R(-30) * up_
        HB.look_at(a, CAM58.loc, HB.env(t, S58["e1n076"] + 1.1, None, fade=0.12))
        S.expr(a, {"shock": 1.0} if t < S58["e1n076"] + 1.1 else {"deadpan": 0.7, "shock": 0.3})


# ================================================================ c59 비상계단 — 노크 좀 하시지? / 벽에 했어. / 덤벼!!
L59, S59, E59 = seq([("e1n077", 0.35), ("e1n078", 0.12), ("e1n079", 0.78), ("e1n080", 0.1), ("e1n081", 0.15)])
C59_DUR = round(E59["e1n081"] + 0.08, 2)
NEST_FE = (2.15, 3.3)
PUDDLE = (0.64, 3.1)
LARRY_LOUNGE_TURN = face_dir(-1.0, -0.15)
LARRY_DOWN_FEET = (2.05, 3.62)
JAR_SPOT = (1.78, 3.02)
HH_Y, HH_CROUCH = 2.6, 0.88
P_OUT = (HOLE_X + 0.16, 3.05)
T59_POP_H, T59_POP_A = 0.22, 0.42
T59_JUMP = E59["e1n078"] + 0.35
CAM59_OTS = Cam((0.95, 3.12, 0.5), (2.0, 3.3, 0.3), 32)
CAM59_L = Cam((1.25, 3.5, 0.42), (2.05, 3.28, 0.32), 32)
CAM59_HOLE = Cam((1.0, 3.2, 0.42), (HOLE_X, 2.78, 0.36), 32)
CAM59_SIDE = Cam((-0.05, 3.3, 0.48), (1.4, 3.2, 0.3), 24)
CAM59_A = Cam((1.15, 3.7, 0.45), (0.42, 3.05, 0.36), 28)


def _fe_common(S, t, bricks_out=None, window=0.3):
    base(S, window=window)
    hole(S)
    fe_tidy(S, True)
    bricks_state(S, t_in=(99.0, 0.0, 0.0), t_out=bricks_out if bricks_out is not None else (99.0, 0.0, 0.0))
    chips_state(S, done=True)
    pd = puddle(S)
    S.show(pd, (PUDDLE[0], PUDDLE[1], FE_TOP + 0.002), (0, 0, R(10)))
    fill_light(S, (1.1, 3.75, 1.2), (1.1, 3.05, 0.15), 110, 1.8, key="p2_fill_fe")
    jar = get_jar(S, open_=True, fill=0.55, key="p2_fe_jar")
    lid = S.P.part(jar, "lid")
    if lid is not None:
        lid.hide_render = True
    return jar


def puddle(S):
    key = "p2_puddle"
    if key not in S._props:
        import animals as A
        me = A.sphere("p2_puddle", 1.0, S.P.mat_honey_thin(), (0, 0, 0), seg=32)
        for v in me.data.vertices:
            x, y, z = v.co
            a = math.atan2(y, x)
            rr = 1 + 0.18 * math.sin(3 * a + 0.5) + 0.1 * math.sin(5 * a + 1.3)
            v.co = Vector((x * 0.12 * rr, y * 0.085 * rr, max(z, -0.2) * 0.005))
        me.data.update()
        _reg(S, key, me)
    return S._props[key]


def nest_fe(S, scatter_t=None, t=0.0):
    """비상계단 위 장물 둥지 (아델 조약돌). scatter_t = 스트라이크 시각."""
    ne = S.prop("pebble_nest", key="p2_fe_nest", center=(0, 0, 0), n=44, inner=0.1, outer=0.22, seed=9)
    S.show(ne, (NEST_FE[0], NEST_FE[1], FE_TOP), (0, 0, 0))
    kids = sorted(ne.children, key=lambda o: o.name)
    if "p2_fe_home" not in S.extra:
        S.extra["p2_fe_home"] = [(o.location.copy(), o.rotation_euler.copy()) for o in kids]
        rnd = random.Random(21)
        tg = []
        for o in kids:
            d = Vector((o.location.x, o.location.y, 0))
            if d.length < 1e-3:
                d = Vector((1, 0, 0))
            d = (d.normalized() + Vector((0.9, 0.35, 0))).normalized()
            tgt = o.location + d * rnd.uniform(0.15, 0.6)
            tgt.y = max(min(tgt.y, 3.8 - NEST_FE[1]), WALL_OUT - NEST_FE[1] + 0.04)
            tgt.x = min(tgt.x, 2.5 - NEST_FE[0])
            tgt.z = 0.012
            tg.append((tgt, rnd.uniform(0.0, 0.12), rnd.uniform(0.06, 0.2), rnd.uniform(-6, 6)))
        S.extra["p2_fe_tgt"] = tg
    home, tg = S.extra["p2_fe_home"], S.extra["p2_fe_tgt"]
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


def larry_lounge(S, t, x, y, turn, recline=1.0):
    L = S.larry
    S.L.larry_pose(L, "upright")
    S.place(L, x, y, turn, FE_TOP + 0.035)
    L.root.rotation_euler = (R(-42) * recline, 0, turn)
    L.neck.rotation_euler = (R(76 + 32 * recline), 0, 0)
    L.tail.rotation_euler = (R(10), R(60), 0)


def larry_jar(S, jar, u=0.0):
    """래리: 왼손에 꿀단지, 오른팔은 팔꿈치까지 단지 속 (u=1 이면 손가락을 입으로)."""
    L = S.larry
    larry_arms(S, "l", (lerp(20, 50, u), 20, 0), (lerp(-100, -90, u), 0, 0), (lerp(0, -20, u), 0, 0))
    S.show(jar, (0.0, -0.01, -0.06), (R(90), 0, 0), parent=L.hand_l)


def larry_on_back(S, x, y, turn, t=0.0, daze=1.0, z=0.0):
    L = S.larry
    S.L.larry_pose(L, "upright")
    S.place(L, x, y, turn, FE_TOP + 0.1 + z)
    L.root.rotation_euler = (R(-86), 0, turn)
    L.neck.rotation_euler = (R(100), 0, R(18) * math.sin(t * 2.2) * daze)
    larry_arms(S, "l", (10 + 10 * math.sin(t * 7) * daze, 20, 0), (-40, 0, 0))
    larry_arms(S, "r", (10 + 10 * math.sin(t * 7 + 1) * daze, -20, 0), (-40, 0, 0))
    return L


def honey_hole_crouch(S, h, x, y, crouch=0.9, z=0.0, turn=math.pi, paws_d=0.4, paws_z=0.12):
    S.place(h, x, y, turn, z)
    HB.dig(h, crouch, 0.0)
    mh_inv = h.hips.matrix_basis.inverted()
    for s in ("l", "r"):
        sx = -1.0 if s == "l" else 1.0
        HB.reach(h, s, mh_inv @ Vector((sx * 0.09, -paws_d, paws_z)), pole=(0.6, 1.0, 0.0))


def honey_in_wall(S, t, out=1.0, look=0.0):
    h = S.honey
    yh = lerp(2.05, HH_Y, out)
    honey_hole_crouch(S, h, HOLE_X - 0.03, yh, HH_CROUCH, paws_d=0.42, paws_z=0.07)
    h.neck.rotation_euler.z += R(-30) * look
    S.expr(h, {"deadpan": 1.0})


def adele_in_wall(S, out=1.0, look=0.0):
    a = S.adele
    S.place(a, HOLE_X + 0.04, lerp(2.25, 2.51, out), math.pi, 0.0)
    S.adele_body(tilt=R(55), lift=0.2)
    a.head.rotation_euler = (R(-42), 0, R(-25) * look)
    adele_flips(a, 8, 8)


def c59_cam(S, t):
    return sched(t, [(0.0, CAM59_OTS), (S59["e1n077"] - 0.05, CAM59_L), (S59["e1n078"] - 0.05, CAM59_HOLE),
                     (E59["e1n078"] + 0.1, CAM59_OTS), (S59["e1n079"] - 0.1, CAM59_A),
                     (S59["e1n079"] + 0.5 * D("e1n079"), CAM59_L), (S59["e1n080"] - 0.05, CAM59_A)])


def c59_pose(S, t):
    jar = _fe_common(S, t, bricks_out=(t, 0.05, 0.03))
    L, h, a = S.larry, S.honey, S.adele
    nest_fe(S)
    larry_lounge(S, t, NEST_FE[0] - 0.08, NEST_FE[1], LARRY_LOUNGE_TURN)
    s, e = S59, E59
    # 래리: 꿀 핥다가 들킴 → '……노크 좀 하시지?' 뻔뻔 → 아델 삿대질에 움찔
    if t < T59_POP_H + 0.15:
        ph = (t * 1.3) % 1.0
        u = ease(lin(ph, 0.0, 0.4)) * (1 - ease(lin(ph, 0.65, 1.0)))
        larry_jar(S, jar, u)
        larry_arms(S, "r", (10 - 15 * u, -15, 0), (-100 + 10 * u, 0, 0), (35, 0, 0))
        S.talk_override(L, 0.15 + 0.35 * (1 - u))
    else:
        larry_jar(S, jar, 0.0)
        larry_arms(S, "r", (10, -15, 0), (-100, 0, 0), (35, 0, 0))
        smug = beat(t, s["e1n077"], e["e1n077"] + 0.3)
        L.neck.rotation_euler.y = R(-12) * smug
        larry_arms(S, "r", (lerp(10, -10, smug), lerp(-15, -40, smug), 0), (lerp(-100, -80, smug), 0, 0),
                   (35 + 20 * math.sin(t * 8) * smug, 0, 0))
        flinch = HB.env(t, s["e1n079"], None, fade=0.15)
        L.neck.rotation_euler.x += R(-10) * flinch
        larry_arms(S, "l", (20 + 20 * flinch, 20 + 15 * flinch, 0), (-100, 0, 0))
    snap = back(lin(t, T59_POP_H + 0.12, T59_POP_H + 0.32))
    L.neck.rotation_euler.x += R(-12) * snap
    L.root.location.z += 0.03 * hop(t, T59_POP_H + 0.1, 0.2, 1.0)
    # 허니: 구멍에서 머리 쏙 → '벽에 했어.'
    ho = back(lin(t, T59_POP_H, T59_POP_H + 0.28), 1.6)
    if t > T59_POP_H:
        honey_in_wall(S, t, ho)
        HB.look_at(h, (NEST_FE[0], NEST_FE[1], 0.35), 0.8)
    # 아델: 머리 쏙 (허니 위) → 튀어나와 착지 → 돌 하나하나 삿대질 → 그건 허니 꿀이야! → 덤벼!!
    if t < T59_JUMP:
        if t > T59_POP_A:
            adele_in_wall(S, back(lin(t, T59_POP_A, T59_POP_A + 0.28), 1.8))
            S.expr(a, {"angry": 0.7, "wide": 0.3})
    else:
        u = ease(lin(t, T59_JUMP, T59_JUMP + 0.38))
        px = lerp(HOLE_X + 0.04, P_OUT[0], u)
        py = lerp(2.55, P_OUT[1], u)
        z = lerp(0.1, FE_TOP, u) + hop(t, T59_JUMP, 0.38, 0.2)
        to_l = cheat_face(P_OUT, (NEST_FE[0], NEST_FE[1]), 0.35)
        S.place(a, px, py, lerp(math.pi, to_l, ease(lin(t, T59_JUMP + 0.1, T59_JUMP + 0.45))), z)
        S.adele_body(tilt=R(50) * (1 - u))
        S.expr(a, {"angry": 0.6, "shock": 0.4})
        HB.look_at(a, (NEST_FE[0], NEST_FE[1], 0.3), ease(lin(t, T59_JUMP + 0.2, T59_JUMP + 0.5)))
        # 그거 내 돌이야? / 그것도 내 돌이야? — 돌 하나씩
        d0 = D("e1n079")
        for k, (f0, f1, dx, dy) in enumerate(((0.0, 0.45, -0.15, -0.08), (0.5, 1.0, 0.12, 0.05))):
            pe = beat(t, s["e1n079"] + f0 * d0, s["e1n079"] + f1 * d0, 0.1)
            if pe > 0:
                HB.adele_pose_point(a, "r" if k == 0 else "l", (NEST_FE[0] + dx, NEST_FE[1] + dy, FE_TOP + 0.05), pe,
                                    look=False)
                S.adele_body(tilt=R(10) * pe)
        # ……그건 허니 꿀이야! — 한 박자 뒤, 의리의 폭발 (단지를 가리킴)
        jw = (NEST_FE[0] - 0.1, NEST_FE[1] - 0.05, FE_TOP + 0.25)
        loy = beat(t, s["e1n080"] + 0.25, e["e1n080"] + 0.1, 0.1)
        HB.adele_pose_point(a, "r", jw, loy, look=False)
        if loy > 0:
            S.expr(a, {"angry": 1.0})
            S.adele_body(tilt=R(12) * loy, lift=0.02 * loy)
        # 덤벼!! — 날개 쫙, 깃털 펑
        yell = back(lin(t, s["e1n081"] - 0.05, s["e1n081"] + 0.13), 2.4)
        if t > s["e1n081"] - 0.05:
            adele_puff(S, 0.6 * yell, 0.025 * math.sin(t * 50) * yell)
            HB.adele_flip(a, "l", up=20 + 105 * yell, fwd=15 * yell)
            HB.adele_flip(a, "r", up=20 + 105 * yell, fwd=15 * yell)
            a.head.rotation_euler.x += R(-18) * yell
            S.expr(a, {"angry": 1.0})


# ================================================================ c60 터보건 스트라이크 — 멈춰, 멈춰 / 오지 마 / 3달러— ⏸ 무료 나눔
L60, S60, E60 = seq([("e1n082", 0.08), ("e1n083", -0.1), ("e1n084", 0.8), ("e1n085", 1.0)])
C60_DUR = round(E60["e1n085"] + 0.4, 2)
P_SLIP = (PUDDLE[0] - 0.04, 3.1)
P_HIT = (NEST_FE[0] - 0.62, 3.22)
P_STOP = (P_HIT[0] - 0.08, 3.0)
T60_CHG, T60_SLIP, T60_FLOP = 0.0, 0.42, 0.6
T60_HIT = S60["e1n083"] + 0.75
T60_OUT0 = T60_HIT + 0.2
T60_OUT1 = T60_OUT0 + 0.75
T60_WALK1 = T60_OUT1 + 0.6
T60_PICK = T60_WALK1 + 0.05
LOOM = (LARRY_DOWN_FEET[0] - 0.4, 3.38)
T60_LOOM0 = T60_PICK + 0.6
CAM60_LOW = Cam((2.5, 3.42, 0.42), (1.85, 3.25, 0.22), 26)


def jp_hit():
    fw = Vector((math.sin(LARRY_LOUNGE_TURN), -math.cos(LARRY_LOUNGE_TURN), 0))
    return Vector((NEST_FE[0] - 0.08, NEST_FE[1], 0)) + fw * 0.05


CAM60_SLIDE = Cam((0.15, 3.82, 0.72), (1.55, 3.2, 0.2), 24)       # 아델 뒤에서: 멀어지는 아델(도플러) + 정면의 래리
CAM60_PILE = Cam((2.4, 3.82, 1.02), (1.8, 3.3, 0.36), 32)         # 위에서 3/4: 허니(단지) · 아델 · 뻗은 래리 세 얼굴


def c60_cam(S, t):
    if t > T60_LOOM0 - 0.15:
        return _push(CAM60_PILE, 0.14 * ease(lin(t, T60_LOOM0, C60_DUR)))
    if t > S60["e1n084"] - 0.1:
        # 뻗은 래리 싱글 (얼굴에 조약돌, 누운 채 장사) — 뒤로 허니가 단지를 주우러 지나감
        hp = HB.world_matrix(S.larry.head).translation
        return Cam((2.42, 3.82, 0.9), (hp.x, hp.y - 0.05, hp.z + 0.02), 46)
    sh = 0.02 * math.sin(t * 70) * math.exp(-(t - T60_HIT) * 7) * (t > T60_HIT)
    k = ease(lin(t, T60_FLOP, T60_HIT))         # 미끄러지는 아델을 따라 살짝 밀고 들어감
    c = _push(CAM60_SLIDE, 0.3 * k)
    return Cam((c.loc[0], c.loc[1], c.loc[2] + sh), (c.target[0] + sh, c.target[1], c.target[2]), c.lens)


def c60_pose(S, t):
    jar = _fe_common(S, t)
    L, h, a = S.larry, S.honey, S.adele
    fx = face_dir(P_SLIP[0] - P_OUT[0], P_SLIP[1] - P_OUT[1])
    # ---- 아델: 돌진 → 꿀 밟고 미끄덩 → 배로 쭈욱 (멈춰, 멈춰, 안 멈춰져어어—) → 스트라이크 → 어질어질
    if t < T60_SLIP:
        HB.adele_walk(S, a, P_OUT, P_SLIP, T60_CHG - 0.05, T60_SLIP + 0.04, t, rate=5.5, flips=False)
        a.root.location.z += FE_TOP
        adele_flips(a, 55, 55, 45, 45)
        S.adele_body(tilt=R(20))
        S.expr(a, {"angry": 1.0})
    elif t < T60_FLOP:
        u = lin(t, T60_SLIP, T60_FLOP)
        p = vlerp(P_SLIP, (P_SLIP[0] + 0.1, P_SLIP[1] + 0.01), u)
        S.place(a, p[0], p[1], fx, FE_TOP)
        S.adele_body(tilt=R(-48) * math.sin(math.pi * u), lift=0.14 * math.sin(math.pi * u))
        a.body.scale = (1 - 0.08 * math.sin(math.pi * u), 1 - 0.08 * math.sin(math.pi * u), 1 + 0.12 * math.sin(math.pi * u))
        adele_flips(a, 80 + 30 * math.sin(t * 40), 80 + 30 * math.sin(t * 40 + 1))
        S.expr(a, {"shock": 1.0})
    else:
        flop = back(lin(t, T60_FLOP, T60_FLOP + 0.14), 1.2)
        x0 = (P_SLIP[0] + 0.1, P_SLIP[1] + 0.01)
        if t < T60_HIT:
            p = vlerp(x0, P_HIT, lin(t, T60_FLOP + 0.03, T60_HIT))     # 일정한 속도 — 안 멈춰진다
        else:
            p = vlerp(P_HIT, P_STOP, ease(lin(t, T60_HIT, T60_HIT + 0.6)))
        d = face_dir(P_HIT[0] - x0[0], P_HIT[1] - x0[1])
        spin = R(35) * ease(lin(t, T60_HIT, T60_HIT + 0.6))
        S.place(a, p[0], p[1], d + spin, FE_TOP)
        S.adele_body(tilt=R(88) * flop, lift=0.125 * flop + 0.005 * math.sin(t * 50) * (t < T60_HIT + 0.6),
                     roll=R(4) * math.sin(t * 20) * (t < T60_HIT))
        flap = 30 * math.sin(t * 2 * math.pi * 4) * (t < T60_HIT)
        adele_flips(a, 12 + flap, 12 - flap, 70, 70)
        # 스쿼시 & 스트레치: 배로 철퍼덕(납작) → 미끄러지는 동안 길쭉 → 부딪히는 순간 찌부 → 출렁
        sq = hop(t, T60_FLOP + 0.06, 0.2, 1.0)
        st_ = ease(lin(t, T60_FLOP + 0.2, T60_FLOP + 0.5)) * (t < T60_HIT)
        hit = hop(t, T60_HIT - 0.02, 0.22, 1.0) - 0.5 * hop(t, T60_HIT + 0.2, 0.25, 1.0)
        a.body.scale = (1 + 0.16 * sq - 0.05 * st_ + 0.2 * hit, 1 + 0.16 * sq - 0.05 * st_ + 0.2 * hit,
                        1 - 0.2 * sq + 0.1 * st_ - 0.25 * hit)
        a.head.rotation_euler = (R(-50), 0, 0)
        S.expr(a, {"shock": 1.0} if t < T60_HIT else {"wide": 0.6, "shock": 0.4})
        if t > T60_HIT + 0.8:
            a.head.rotation_euler = (R(-45), R(12) * math.sin(t * 5), R(10) * math.sin(t * 3))
            a._force_blink = 0.5
    # ---- 래리: '오지 마, 오지 마—' 양손 내저음 → 볼링핀처럼 와장창 → 뻗은 채 장사
    if t < T60_HIT:
        nest_fe(S)
        larry_lounge(S, t, NEST_FE[0] - 0.08, NEST_FE[1], LARRY_LOUNGE_TURN)
        fear = HB.env(t, S60["e1n083"] - 0.1, None, fade=0.15)
        larry_jar(S, jar, 0.0)
        wv = math.sin(t * 2 * math.pi * 4) * fear
        larry_arms(S, "r", (10 - 60 * fear, -15 - 40 * fear + 20 * wv, 0), (-100 + 50 * fear, 0, 0), (35, 0, 0))
        larry_arms(S, "l", (20 - 30 * fear, 20 + 30 * fear - 20 * wv, 0), (-100, 0, 0))
        L.neck.rotation_euler.x += R(-15) * fear
    else:
        u = lin(t, T60_HIT, T60_HIT + 0.55)
        if u < 1:
            p = _fly((NEST_FE[0] - 0.08, NEST_FE[1], 0.0), (LARRY_DOWN_FEET[0], LARRY_DOWN_FEET[1], 0.0), u, 0.0)
            z = FE_TOP + 0.03 + 4 * 0.35 * u * (1 - u)
            S.L.larry_pose(L, "upright")
            S.place(L, p.x, p.y, LARRY_LOUNGE_TURN, z)
            L.root.rotation_euler = (R(-42) - R(400) * ease(u), R(30) * math.sin(math.pi * u),
                                     lerp(LARRY_LOUNGE_TURN, math.pi + R(360), u))
            larry_arms(S, "l", (-110, 60, 0), (-20, 0, 0))
            larry_arms(S, "r", (-110, -60, 0), (-20, 0, 0))
            S.talk_override(L, 0.8)
        else:
            daze = 1.0 - 0.7 * ease(lin(t, S60["e1n084"] - 0.3, S60["e1n084"] + 0.2))
            larry_on_back(S, LARRY_DOWN_FEET[0], LARRY_DOWN_FEET[1], math.pi, t, daze, z=hop(t, T60_HIT + 0.55, 0.18, 0.05))
            # '3달러—' 누운 채 손가락 세 개 → ⏸ 허니 그림자 → '……무료 나눔이야.' 작아짐
            sell = beat(t, S60["e1n084"] + 0.9, E60["e1n084"] + 0.4)
            larry_arms(S, "r", (lerp(10, -60, sell), -25, 0), (lerp(-40, -20, sell), 0, 0), (0, 0, 0))
            if t > E60["e1n084"]:
                L.neck.rotation_euler = (R(100), 0, R(-28) * ease(lin(t, E60["e1n084"], E60["e1n084"] + 0.4)))
                shrink = HB.env(t, S60["e1n085"] - 0.1, None, fade=0.3)
                for ear in L.ears:
                    ear.rotation_euler.x = R(-35) * shrink
                larry_arms(S, "l", (-30 * shrink, 40 * shrink, 0), (-80 * shrink - 40 * (1 - shrink), 0, 0))
        nest_fe(S, scatter_t=T60_HIT, t=t)
    # ---- 허니: 구멍에서 기어 나와 그 사이를 걸어가 꿀단지 줍기 → 래리 머리맡에서 말없이 내려다봄
    side = face_dir(1, -0.15)
    hp0 = (HOLE_X + 0.1, 2.98)
    h_pick = (JAR_SPOT[0] - 0.28, JAR_SPOT[1] + 0.02)
    if t < T60_OUT0:
        honey_in_wall(S, t, 1.0)
        HB.look_at(h, (1.4, 3.3, 0.3), ease(lin(t, 0.1, 0.5)))
    elif t < T60_OUT1:
        u = lin(t, T60_OUT0, T60_OUT1)
        p = vlerp((HOLE_X - 0.03, HH_Y), hp0, ease(u))
        S.place(h, p[0], p[1], lerp(math.pi, side, ease(lin(u, 0.5, 1.0))), lerp(0.0, FE_TOP, ease(lin(u, 0.15, 0.6))))
        cr = HH_CROUCH * (1 - ease(lin(u, 0.45, 1.0)))
        if u > 0.45:
            HB.step_cycle(h, t * 2 * math.pi * 2.0, 10 * (1 - ease(lin(u, 0.8, 1.0))), 0)
        HB.dig(h, cr, t, hz=2.4)
    elif t < T60_PICK + 0.5:
        HB.walk(S, h, hp0, h_pick, T60_OUT1, T60_WALK1, t, rate=2.4, turn_to=side, z=FE_TOP)
        HB.look_at(h, (JAR_SPOT[0], JAR_SPOT[1], FE_TOP), 0.7)
    else:
        loom_turn = face_dir(1.0, -0.5)
        HB.walk(S, h, h_pick, LOOM, T60_PICK + 0.5, T60_LOOM0, t, rate=2.4, turn_to=loom_turn, z=FE_TOP)
    S.expr(h, "deadpan")
    jw = (JAR_SPOT[0], JAR_SPOT[1], FE_TOP + 0.06)
    if t > T60_HIT:
        ju = lin(t, T60_HIT, T60_HIT + 0.75)
        if ju < 1:
            p = _fly((jp_hit()[0], jp_hit()[1], FE_TOP + 0.35), (JAR_SPOT[0], JAR_SPOT[1], FE_TOP), ju, 0.5)
            S.show(jar, tuple(p), (R(360) * ease(ju), 0, R(30) * ju))
        elif t < T60_PICK + 0.25:
            S.show(jar, (JAR_SPOT[0], JAR_SPOT[1], FE_TOP + hop(t, T60_HIT + 0.75, 0.15, 0.015)), (0, 0, R(30)))
    else:
        pass
    if t > T60_PICK - 0.2:
        pick = HB.env(t, T60_PICK - 0.2, T60_PICK + 0.4, fade=0.2)
        if t < T60_PICK + 0.25:
            HB.lean(h, pick, 40)
            reach_world(h, "r", jw, amt=pick, pole=(1.0, 0.3, -0.6))
            HB.look_at(h, jw, pick)
        else:
            hug = ease(lin(t, T60_PICK + 0.25, T60_PICK + 0.5))
            HB.reach(h, "r", (0.045, -0.15, 0.13), pole=(1.0, 0.3, -0.6), amt=hug)
            HB.reach(h, "l", (-0.045, -0.15, 0.14), pole=(1.0, 0.3, -0.6), amt=hug)
            HB.hold(h, "r", jar, (-0.04, -0.03, -0.02), (R(90), 0, R(90)))
            if t > T60_LOOM0:       # 내려다보기 (⏸)
                loom = ease(lin(t, T60_LOOM0, T60_LOOM0 + 0.5))
                HB.lean(h, loom, 16)
                HB.look_at(h, (LARRY_DOWN_FEET[0] - 0.05, 3.18, FE_TOP + 0.12), loom)
                S.expr(h, {"deadpan": 0.6, "angry": 0.4 * loom})


# ================================================================ c61 범퍼(노을) — 프리랩 "제4조!"
L61, S61, E61 = seq([("e1n086", 0.5)])
C61_DUR = round(E61["e1n086"] + 0.25, 2)


# ================================================================ 결말: 소파 공용
def couch_honey(S, t, jar=True, chew_=True):
    h = S.honey
    HB.sit_at(S, h, HONEY_SEAT[0], HONEY_SEAT[1], COUCH_Z - 0.03, R(-22))
    if jar:
        jo = get_jar(S, key="p2_couch_jar")
        HB.reach(h, "r", (0.075, -0.17, 0.07), pole=(0.45, 0.25, -1.0))
        HB.reach(h, "l", (-0.075, -0.17, 0.07), pole=(0.45, 0.25, -1.0))
        S.show(jo, (0.0, -0.16, 0.02), (0, 0, R(25)), parent=h.hips)
    S.expr(h, {"deadpan": 1.0})
    if chew_:
        S.talk_override(h, chew(t, 1.4, 0.05, 0.18))
    return h


# ================================================================ c62 제4조 — 래리는 노크할 것! / 노크가 뭔데?
L62, S62, E62 = seq([("e1n087", 0.12), ("e1n088", 0.22)])
C62_DUR = round(E62["e1n088"] + 0.3, 2)
T62_SLAM = E62["e1n087"] + 0.08
CAM62 = Cam((-0.78, -0.32, 0.95), (-0.98, 1.05, 0.7), 26)


def c62_cam(S, t):
    if t < S62["e1n088"] - 0.05 or "p2_slam" not in S.extra:
        return CAM62
    r = S.extra["p2_slam"][3]
    return Cam((r[0] + 0.25, r[1] - 0.85, 0.85), (r[0], r[1], 0.76), 34)


def c62_pose(S, t):
    base(S, window=0.3)
    hole(S)
    debris_room(S)
    contract_on_table(S, clause4=True, stamp=t > T62_SLAM)
    L, a, h = S.larry, S.adele, S.honey
    couch_honey(S, t)
    stamp = S.prop("bottlecap_stamp", key="p2_stamp")
    lp = (STAMP_SPOT[0] + 0.02, STAMP_SPOT[1] + 0.14)
    lt = face_dir(STAMP_SPOT[0] - lp[0], STAMP_SPOT[1] - lp[1])
    target_hand_z = TABLE_Z + 0.004 + 0.062

    def hand_at(pp, ax, ex):
        S.L.larry_pose(L, pp)
        larry_arms(S, "r", (ax, -10, 0), (ex, 0, 0), (0, 0, 0))
        S.bpy.context.view_layer.update()
        return L.hand_r.matrix_world.translation.copy()
    if "p2_slam" not in S.extra:
        S.place(L, lp[0], lp[1], lt, TABLE_Z)
        best = None
        for pp in (1.0, 0.85, 0.7, 0.55, 0.4):
            for ax in range(-60, 100, 10):
                for ex in range(-100, 10, 10):
                    w = hand_at(pp, ax, ex)
                    d = Vector((w.x - lp[0], w.y - lp[1], 0)).length
                    err = abs(w.z - target_hand_z) + 0.5 * max(0.0, 0.12 - d)
                    if best is None or err < best[0]:
                        best = (err, pp, ax, ex, w.copy())
        err, pp, ax, ex, w = best
        S.extra["p2_slam"] = (pp, ax, ex, (lp[0] + STAMP_SPOT[0] - w.x, lp[1] + STAMP_SPOT[1] - w.y))
    pp, sax, sex, root = S.extra["p2_slam"]
    S.place(L, root[0], root[1], lt, TABLE_Z)
    up = back(lin(t, 0.0, 0.4))
    slam = ease(lin(t, T62_SLAM - 0.15, T62_SLAM)) ** 2
    lift = ease(lin(t, T62_SLAM + 0.3, T62_SLAM + 0.6))
    if t < T62_SLAM - 0.15:
        P, AX, EX = 1.0, lerp(10, -150, up), lerp(-70, -20, up)
    elif t < T62_SLAM + 0.3:
        P, AX, EX = lerp(1.0, pp, slam), lerp(-150, sax, slam), lerp(-20, sex, slam)
    else:
        P, AX, EX = lerp(pp, 1.0, lift), lerp(sax, -60, lift), lerp(sex, -60, lift)
    hw = hand_at(P, AX, EX)
    S.L.larry_grab(L, "r", 0.85)
    off = Vector((0, 0, -0.062)) if t < T62_SLAM + 0.3 else Vector((0, 0, -0.062 * (1 - 2 * lift)))
    S.show(stamp, tuple(hw + off), (0, 0, 0) if t < T62_SLAM + 0.3 else (R(160) * lift, 0, 0))
    larry_arms(S, "l", (-20, 25, 0), (-70, 0, 0))
    # 노크가 뭔데? — 진심으로 처음 듣는 단어: 고개 갸웃, 양손 으쓱
    if t > S62["e1n088"] - 0.1:
        q = back(lin(t, S62["e1n088"] - 0.1, S62["e1n088"] + 0.2))
        L.neck.rotation_euler = (R(76), R(-22) * q, R(-25) * q)
        larry_arms(S, "l", (-30 - 40 * q, 45 * q, 0), (-60, 0, 0))
    larry_head = (root[0], root[1], TABLE_Z + 0.55)
    # 아델 (테이블 위 연단): '래리는 노크할 것!' 래리 삿대질 → 쾅에 움찔 → 노크가 뭔데?에 얼음 (카메라)
    S.place(a, ADELE_TABLE[0], ADELE_TABLE[1], face_dir(0.8, -0.5), TABLE_Z)
    S.expr(a, {"angry": 0.8, "smug": 0.2})
    HB.look_at(a, larry_head, 1.0)
    HB.adele_pose_point(a, "r", larry_head, beat(t, S62["e1n087"] - 0.05, T62_SLAM), look=False)
    S.adele_body(lift=0.03 * hop(t, T62_SLAM, 0.15, 1.0))
    HB.adele_pose_hands_on_hips(a, HB.env(t, T62_SLAM + 0.1, None, fade=0.25))
    if t > E62["e1n088"]:
        S.expr(a, {"deadpan": 1.0})
        HB.look_at(a, CAM62.loc, ease(lin(t, E62["e1n088"], E62["e1n088"] + 0.25)))
    HB.look_at(h, (STAMP_SPOT[0], STAMP_SPOT[1], TABLE_Z), HB.env(t, T62_SLAM, T62_SLAM + 0.7, fade=0.12))


# ================================================================ c63 선물 — 남는 돌 / 네 돌이야? / 이제 아니지 → 꿀꺽
L63, S63, E63 = seq([("e1n089", 0.3), ("e1n090", 0.12), ("e1n091", 0.12), ("e1n092", 0.75), ("e1n093", 0.12)])
C63_DUR = round(E63["e1n093"] + 0.3, 2)
A_SEAT = (-1.08, 1.62)
PEB_SPOT = (-0.74, 1.5)
PEB_Z, PEB63_SC = COUCH_Z + 0.015, 1.7
T63_GULP = E63["e1n091"] + 0.4
T63_TURN = T63_GULP + 0.12
CAM63_TWO = Cam((-0.8, -0.05, 0.95), (-0.8, 1.55, 0.78), 32)
CAM63_A = Cam((-0.62, 0.72, 0.98), (-1.06, 1.6, 0.86), 38)
CAM63_H = Cam((-0.98, 0.78, 0.95), (-0.52, 1.52, 0.84), 38)


def c63_cam(S, t):
    return sched(t, [(0.0, CAM63_TWO), (S63["e1n090"] - 0.05, CAM63_H), (S63["e1n091"] - 0.05, CAM63_A),
                     (T63_GULP - 0.1, CAM63_TWO), (S63["e1n093"] - 0.05, CAM63_H), (E63["e1n093"] + 0.1, CAM63_TWO)])


def couch_adele(S, at=None, x_off=0.0):
    a = S.adele
    at = cheat_face(A_SEAT, HONEY_SEAT, 0.5) if at is None else at
    S.place(a, A_SEAT[0] + x_off, A_SEAT[1], at, COUCH_Z - 0.02)
    return at


def c63_pose(S, t):
    base(S, window=0.3)
    hole(S)
    debris_room(S)
    contract_on_table(S, clause4=True, stamp=True)
    h, a = S.honey, S.adele
    couch_honey(S, t, chew_=False)
    at = couch_adele(S)
    peb = S.prop("shiniest_pebble", key="p2_peb")
    away = (-2.4, 0.6, 1.1)
    hh = (HONEY_SEAT[0], HONEY_SEAT[1], COUCH_Z + 0.42)
    # 아델: 허니를 보지 않은 채 날개로 돌을 쓱 민다 (0.0~0.55) → '……남는 돌이야.' 퉁명 → '……이제 아니지.' 작아짐
    push = ease(lin(t, 0.05, 0.55))
    if t < T63_GULP:
        pp = vlerp((A_SEAT[0] + 0.14, A_SEAT[1] - 0.08), PEB_SPOT, push)
        S.show(peb, (pp[0], pp[1], PEB_Z), (0, 0, R(30) + push), scale=PEB63_SC)
    HB.adele_flip(a, "r", up=25, fwd=lerp(30, 55, push), amt=HB.env(t, 0.0, 0.8))
    S.adele_body(tilt=R(10) * HB.env(t, 0.0, 0.8))
    HB.look_at(a, away, HB.env(t, 0.0, T63_TURN, fade=0.2))
    S.expr(a, {"deadpan": 0.6, "angry": 0.4})
    fid = math.sin(t * 2 * math.pi * 1.8)
    HB.adele_flip(a, "l", up=10 + 6 * fid, fwd=35, amt=HB.env(t, 0.8, T63_TURN))
    if t > S63["e1n091"] - 0.1:
        sm = HB.env(t, S63["e1n091"] - 0.1, T63_TURN, fade=0.3)
        S.expr(a, {"sleepy": 0.5, "neutral": 0.3, "smug": 0.2})
        a.body.scale = (1 - 0.05 * sm, 1 - 0.05 * sm, 1 - 0.06 * sm)
        a.head.rotation_euler.x += R(10) * sm
        HB.adele_pose_arms_crossed(a, 0.5 * sm)
    if t > T63_TURN:        # 돌아봄 → 빈자리 → 허니 (더블테이크)
        down = ease(lin(t, T63_TURN, T63_TURN + 0.2)) * (1 - ease(lin(t, T63_TURN + 0.35, T63_TURN + 0.5)))
        HB.look_at(a, (PEB_SPOT[0], PEB_SPOT[1], COUCH_Z), down)
        HB.look_at(a, hh, ease(lin(t, T63_TURN + 0.35, T63_TURN + 0.5)))
        S.expr(a, {"deadpan": 0.5, "shock": 0.5})
        HB.adele_pose_point(a, "r", (hh[0], hh[1], hh[2] - 0.1), beat(t, S63["e1n092"] - 0.05, E63["e1n092"] + 0.2) * 0.8,
                            look=False)
        if t > E63["e1n093"]:
            sag = ease(lin(t, E63["e1n093"], E63["e1n093"] + 0.3))
            a.body.scale = (1 + 0.05 * sag, 1 + 0.05 * sag, 1 - 0.12 * sag)
            HB.look_at(a, CAM63_TWO.loc, sag)
            S.expr(a, {"deadpan": 1.0})
            a._force_blink = 0.55 * sag
    # 허니: 돌 내려다봄 → '네 돌이야?' (가장 부드럽게) → AWW 사이 꿀꺽 → 우물우물 → '선물이잖아.' 으쓱
    HB.look_at(h, (PEB_SPOT[0], PEB_SPOT[1], COUCH_Z), HB.env(t, 0.45, S63["e1n090"], fade=0.2))
    HB.look_at(h, (A_SEAT[0], A_SEAT[1], COUCH_Z + 0.5), HB.env(t, S63["e1n090"], None, fade=0.2))
    h.neck.rotation_euler.y += R(-8) * beat(t, S63["e1n090"], E63["e1n091"])
    grab = HB.env(t, T63_GULP - 0.45, T63_GULP, fade=0.15)
    if t < T63_GULP:
        S.bpy.context.view_layer.update()
        reach_world(h, "l", (PEB_SPOT[0], PEB_SPOT[1], COUCH_Z + 0.03), grab, pole=(1.0, 0.3, -0.6))
        if grab > 0.9:
            S.show(peb, (0, -0.01, -0.01), (0, 0, 0), parent=h.hand_l, scale=PEB63_SC)
    else:
        HB.reach(h, "l", (-0.02, -0.15, 0.36), pole=(1.0, 0.2, -0.8), amt=1 - ease(lin(t, T63_GULP, T63_GULP + 0.3)))
        if not (S63["e1n093"] < t < E63["e1n093"]):
            S.talk_override(h, chew(t, 1.7, 0.08, 0.2))
        HB.shrug(h, beat(t, S63["e1n093"], E63["e1n093"] + 0.2) * 0.7)
    h.neck.rotation_euler.x += R(10) * hop(t, T63_GULP, 0.25, 1.0)


# ================================================================ c64 다큐 내레이터 — 누구야 저거! / 근데 진짜야? / 아니.
L64, S64, E64 = seq([("e1n094", 0.3), ("e1n095", 0.12), ("e1n096", 0.12)])
C64_DUR = round(E64["e1n096"] + 0.3, 2)
CAM64_CU = Cam((-0.92, 0.66, 1.04), (-1.06, 1.6, 0.86), 34, 4.0, (-1.06, 1.6, 0.9))


CAM64_H = Cam((-0.86, 0.78, 0.96), (-0.5, 1.5, 0.8), 40)          # 다큐 클로즈업: 선물(조약돌)을 씹는 허니
CAM64_M = Cam((-0.95, 0.55, 1.0), (-1.04, 1.6, 0.88), 32)         # 아델 미디엄 (두리번이 몸 전체로 읽히게)
T64_CUT_A = 1.95      # 허니 → 아델
T64_UP = (3.05, 3.45)


def c64_cam(S, t):
    return sched(t, [(0.0, _push(CAM64_H, 0.22 * ease(lin(t, 0.0, T64_CUT_A)))),
                     (T64_CUT_A, _push(CAM64_M, 0.14 * ease(lin(t, T64_CUT_A, S64["e1n095"])))),
                     (S64["e1n095"] - 0.05, CAM64_CU), (S64["e1n096"] - 0.05, CAM63_TWO)])


def c64_pose(S, t):
    base(S, window=0.3)
    hole(S)
    debris_room(S)
    contract_on_table(S, clause4=True, stamp=True)
    h, a = S.honey, S.adele
    couch_honey(S, t, chew_=True)
    HB.look_at(h, (A_SEAT[0], A_SEAT[1], COUCH_Z + 0.5), 0.6 * ease(lin(t, T64_CUT_A - 0.3, T64_CUT_A + 0.3)))
    if t < T64_CUT_A + 0.2:
        # 자연 다큐 클로즈업: 선물로 받은 조약돌을 오독오독 — 머리 전체로 씹고, 꿀꺽, 발톱을 핥는다
        cw = math.sin(t * 2 * math.pi * 2.5)
        gulp = hop(t, 1.25, 0.3, 1.0)
        S.talk_override(h, 0.15 + 0.55 * abs(cw) * (1 - lin(t, 1.15, 1.3)))
        h.neck.rotation_euler.x += R(5) * cw * (t < 1.2) + R(14) * gulp
        h.neck.rotation_euler.y += R(4) * math.sin(t * 2 * math.pi * 1.25)
        h.neck.scale = (1 + 0.04 * abs(cw) * (t < 1.2), 1, 1 - 0.02 * abs(cw))
        lick = HB.env(t, 1.45, T64_CUT_A + 0.2, fade=0.2)
        HB.reach(h, "r", (0.03, -0.14, 0.38), pole=(1.0, 0.2, -0.8), amt=lick)
        HB.look_at(h, CAM64_H.loc, 0.35)
        S.expr(h, {"deadpan": 0.7, "smug": 0.3})
        HB.face_light(h, 1.6)
    couch_adele(S, x_off=0.06)
    s, e = S64, E64
    # 내레이션: (허니 컷 뒤) 아델이 천천히 두리번 — 몸째로 왼쪽, 오른쪽, 소파 뒤 → 천장을 노려봄
    sc = ease(lin(t, T64_CUT_A - 0.25, T64_CUT_A + 0.15)) * (1 - ease(lin(t, T64_UP[0] - 0.1, T64_UP[1])))
    scan = math.sin((t - T64_CUT_A + 0.1) * 2 * math.pi * 0.8) * sc
    a.head.rotation_euler.z = R(48) * scan
    a.root.rotation_euler.z += R(24) * scan
    S.adele_body(roll=R(-5) * scan, tilt=R(-5) * sc)
    HB.adele_flip(a, "l", up=22 + 10 * max(0.0, scan), fwd=10, amt=sc)
    HB.adele_flip(a, "r", up=22 + 10 * max(0.0, -scan), fwd=10, amt=sc)
    S.look((0.8 * scan, 0.25 * sc))
    S.expr(a, {"wide": 0.5, "scared": 0.5})
    up = ease(lin(t, *T64_UP))
    if t > T64_UP[0]:
        S.look((0.0, 0.9 * up))
        a.head.rotation_euler.x = lerp(0, R(-48), up)
        a.head.rotation_euler.z = lerp(a.head.rotation_euler.z, R(-10), up)
        S.expr(a, {"wide": 1 - up, "angry": up})
    d5 = D("e1n095")
    who = beat(t, s["e1n095"] - 0.05, s["e1n095"] + 0.5 * d5, 0.1)
    if who > 0:     # 누구야 저거! — 천장에 날개 흔들며
        shake = math.sin(t * 2 * math.pi * 6)
        HB.adele_flip(a, "l", up=100 + 15 * shake, fwd=20, amt=who)
        HB.adele_flip(a, "r", up=120 - 15 * shake, fwd=20, amt=who)
        adele_puff(S, 0.3 * who)
        S.adele_body(tilt=R(-14) * who, lift=0.02 * abs(shake) * who)
        S.expr(a, {"angry": 1.0})
        a.head.rotation_euler = (R(-50) + R(4) * shake, 0, R(-10) + R(8) * shake)
    melt = HB.env(t, s["e1n095"] + 0.5 * d5, None, fade=0.25)
    if melt > 0:    # ……근데 진짜야? — 녹아서 기대 (날개 모으고, 눈 반짝)
        S.expr(a, {"wide": 0.6, "smug": 0.4})
        HB.adele_flip(a, "l", up=20, fwd=70, amt=melt)
        HB.adele_flip(a, "r", up=20, fwd=70, amt=melt)
        a.head.rotation_euler = (R(-40), R(-12) * melt, R(-10))
        S.adele_body(tilt=R(-6) * melt)
    if t > s["e1n096"]:      # 아니. — 얼음 → 천천히 카메라
        S.expr(a, {"deadpan": 1.0})
        a.body.scale = (1, 1, 1 - 0.08 * ease(lin(t, e["e1n096"], e["e1n096"] + 0.3)))
        HB.look_at(a, CAM63_TWO.loc, ease(lin(t, e["e1n096"], e["e1n096"] + 0.35)))
        HB.look_at(h, CAM63_TWO.loc, ease(lin(t, e["e1n096"] + 0.1, e["e1n096"] + 0.4)) * 0.7)


# ================================================================ c65 범퍼(밤) — 프리랩 "허니…… 자?"
L65, S65, E65 = seq([("e1n097", 0.55)])
C65_DUR = round(E65["e1n097"] + 0.25, 2)


# ================================================================ c66 밤 소파 — 붙어 자기 → 뿌우욱 → 화분 → 혼자 잘게
L66, S66, E66 = seq([("e1n098", 0.12), ("e1n099", 0.25), ("e1n100", 0.45), ("e1n101", 0.25), ("e1n102", 0.12),
                     ("e1n103", 0.65)])
A_FAR = (-1.05, 1.62)
A_SNUG = (-0.8, 1.6)
T66_PULL = E66["e1n098"] + 0.02
T66_FART = E66["e1n100"] + 0.02
T66_PLANT0, T66_PLANT1 = T66_FART + 0.15, E66["e1n101"] + 0.05
T66_FLOP = S66["e1n103"] + 0.45
C66_DUR = round(max(E66["e1n103"] + 0.35, T66_FLOP + 0.9), 2)
NEST_COUCH = (-1.08, 1.64, COUCH_Z - 0.03)
CAM66_TWO = Cam((-0.8, 0.02, 0.96), (-0.8, 1.55, 0.78), 32, 5.6, (-0.75, 1.55, 0.8))
PLANT66 = (-0.6, 0.92, TABLE_Z + 0.09)          # 화분: 소파 앞 커피 테이블 위 — 투샷 안에서 시드는 게 보인다
CAM66_PLANT = Cam((-0.47, 0.42, 0.58), (PLANT66[0] - 0.03, PLANT66[1], PLANT66[2] + 0.07), 34, 4.0,
                  (PLANT66[0], PLANT66[1], PLANT66[2] + 0.06))
CAM66_A = Cam((-0.7, 0.62, 0.98), (-0.7, 1.58, 0.82), 34)       # 기대 앉은 둘 (타이트 투샷)
A_ARM = (-1.3, 1.6)                              # 냄새를 피해 달아난 소파 반대쪽 팔걸이 옆
T66_STINK0 = S66["e1n100"] + 0.5 * D("e1n100")    # '점점 더?' — 냄새가 피어오르기 시작
T66_SCOOT = (E66["e1n101"] + 0.12, E66["e1n101"] + 1.0)


def own_sill_plant(S, on):
    for nm in ("sill_pot", "sill_succulent"):
        ob = S.bpy.data.objects.get(nm)
        if ob is not None:
            ob.hide_render = on


def c66_cam(S, t):
    return sched(t, [(0.0, _push(CAM66_TWO, 0.1 * ease(lin(t, 0.0, S66["e1n100"])))),
                     (S66["e1n100"] - 0.05, _push(CAM66_A, 0.1 * ease(lin(t, S66["e1n100"], T66_PLANT0)))),
                     (T66_PLANT0, CAM66_PLANT),
                     (T66_PLANT1, Cam((-0.9, -0.25, 0.96), (-0.9, 1.55, 0.78), 32))])


def honey_sleep(S, t, eyes=1.0):
    h = S.honey
    HB.sit_at(S, h, HONEY_SEAT[0], HONEY_SEAT[1], COUCH_Z - 0.03, R(-22))
    br = math.sin(t * 2 * math.pi * 0.28)
    h.hips.scale = (1 + 0.012 * br, 1 + 0.012 * br, 1)
    HB.head(h, up=-8, roll=-20, turn=-12)
    S.expr(h, {"sleepy": 1.0})
    h._force_blink = eyes
    return h


def c66_pose(S, t):
    base(S, window=0.0)
    fill_light(S, (-1.0, 0.9, 1.1), (-1.0, 1.65, 0.55), 18, 0.9, color=(1.0, 0.72, 0.45))
    hole(S)
    debris_room(S)
    own_sill_plant(S, True)
    h, a = S.honey, S.adele
    honey_sleep(S, t)
    ne = S.prop("pebble_nest", key="p2_couch_nest", center=(0, 0, 0), n=36, inner=0.09, outer=0.17, seed=3)
    S.show(ne, NEST_COUCH, (0, 0, 0))
    at = cheat_face(A_FAR, HONEY_SEAT, 0.45)
    hh = (HONEY_SEAT[0], HONEY_SEAT[1], COUCH_Z + 0.4)
    pull = back(lin(t, T66_PULL, T66_PULL + 0.3), 1.5)
    if t < T66_FLOP:
        px, py = lerp(A_FAR[0], A_SNUG[0], pull), lerp(A_FAR[1], A_SNUG[1], pull)
        S.place(a, px, py, at, COUCH_Z - 0.02 + 0.03 * (1 - pull))
        S.expr(a, {"neutral": 0.6, "sleepy": 0.4})
        fid = math.sin(t * 2 * math.pi * 1.5)
        HB.adele_flip(a, "l", up=10 + 5 * fid, fwd=35)
        HB.adele_flip(a, "r", up=10 - 5 * fid, fwd=35)
        HB.look_at(a, hh, 0.8)
    # 허니: 눈도 안 뜨고 왼팔로 휙 끌어당김 → 팔 두른 채
    if t > T66_PULL - 0.25:
        hook = ease(lin(t, T66_PULL - 0.25, T66_PULL))
        S.bpy.context.view_layer.update()
        ab = a.body.matrix_world.translation
        if t < T66_SCOOT[0]:
            reach_world(h, "l", (ab.x + 0.02, ab.y + 0.07, ab.z + 0.2), amt=hook, pole=(1.0, 0.6, 0.2))
        HB.head(h, up=-12, roll=-24, turn=-25, amt=hook)
    # ---- 붙어 앉기 → 따뜻해 → 점점 더? → 냄새 → 화분 → 반대쪽 팔걸이로 도망 → 혼자 잘게
    rear = (HONEY_SEAT[0] - 0.05, HONEY_SEAT[1] - 0.04, COUCH_Z + 0.02)
    st = ease(lin(t, T66_STINK0, T66_FART)) * 0.45 + 0.55 * back(lin(t, T66_FART, T66_FART + 0.35), 1.4)
    if t > T66_STINK0:
        stink_lines(S, rear, st, t, cols=4, per=6, height=0.8, width=0.46, size=1.0 + 0.2 * (t > T66_FART))
        h.root.location.z += 0.014 * hop(t, T66_FART, 0.2, 1.0)
    scoot = lin(t, *T66_SCOOT)
    ax = lerp(A_SNUG[0], A_ARM[0], ease(scoot))
    if T66_PULL < t < T66_FLOP:
        calm = ease(lin(t, T66_PULL + 0.2, T66_PULL + 0.5))
        lean = calm * (1 - ease(lin(t, T66_FART - 0.1, T66_FART + 0.15)))
        S.place(a, ax + 0.006 * math.sin(t * 2 * math.pi * 9) * (T66_FART < t < T66_SCOOT[0]), A_SNUG[1], at,
                COUCH_Z - 0.02 + 0.05 * abs(math.sin(scoot * math.pi * 3)) * (0 < scoot < 1))
        S.adele_body(roll=R(-10) * hop(t, T66_PULL, 0.3, 1.0) - R(16) * lean)      # 허니 어깨에 폭 기댐
        a.head.rotation_euler.y -= R(16) * lean
        HB.adele_flip(a, "l", up=6, fwd=20); HB.adele_flip(a, "r", up=6, fwd=20)
        doubt = HB.env(t, T66_STINK0, None, fade=0.25)
        if t < T66_STINK0:
            S.adele_face({"shock": 1 - calm, "happy": calm}, lid=0.85 * calm)
        elif t < T66_FART:
            # 점점 더? — 한쪽 눈부터 뜨고, 눈동자만 허니 쪽으로 스윽
            S.adele_face({"happy": 1 - doubt, "scared": 0.6 * doubt, "wide": 0.4 * doubt}, look=(0.9 * doubt, -0.2 * doubt))
        else:
            # 냄새 직격: 눈이 왕방울, 깃털 곤두, 숨 참고(볼 빵빵) 눈물 그렁그렁
            k = ease(lin(t, T66_FART, T66_FART + 0.25))
            S.adele_face({"scream": 0.75, "scared": 0.4}, jaw=0.0, look=(0.5 * (1 - scoot), 0.0), crest=1.0)
            hold_ = 0.07 * k
            a.body.scale = (1 + hold_, 1 + hold_, 1 + hold_ * 0.4)
            a.head.scale = (1 + 0.06 * k, 1 + 0.06 * k, 1.0)
            S.adele_body(roll=R(14) * k * (1 - scoot), lift=0.0)      # 허니 반대쪽으로 몸이 휜다
            HB.adele_flip(a, "l", up=30, fwd=95, amt=k * (1 - 0.5 * scoot))       # 날개로 콧구멍(부리)을 막음
            HB.adele_flip(a, "r", up=30, fwd=95, amt=k * (1 - 0.5 * scoot))
            adele_tears(S, ease(lin(t, T66_FART + 0.15, T66_PLANT1 + 0.6)), t)
            S.talk_override(a, 0.0 if not (S66["e1n101"] < t < E66["e1n101"]) else 0.12)
            HB.look_at(a, (PLANT66[0], PLANT66[1], PLANT66[2] + 0.1), beat(t, S66["e1n101"] - 0.1, E66["e1n101"]) * 0.8)
            if scoot > 0:       # 엉덩이로 총총 — 반대쪽 팔걸이까지 (허니 팔은 툭 떨어짐)
                HB.look_at(a, hh, 0.9 * (1 - ease(lin(t, T66_SCOOT[1], T66_SCOOT[1] + 0.3))))
            if t > T66_SCOOT[1]:
                S.adele_face({"deadpan": 0.7, "sad": 0.3})
                HB.look_at(a, CAM66_TWO.loc, 0.6 * HB.env(t, T66_SCOOT[1] + 0.2, None, fade=0.2))
    if t > T66_SCOOT[0]:        # 허니의 감았던 팔은 방석으로 툭
        dr = ease(lin(t, T66_SCOOT[0], T66_SCOOT[0] + 0.25))
        HB.arm(h, "l", fwd=10, out=24, bend=20, amt=dr)
    HB.face_light(h, 1.5)
    # 화분 (커피 테이블): 냄새 선이 닿자 저속촬영처럼 시든다 — 투샷에서도, 인서트에서도 보임
    q = math.floor(max(0.0, t - T66_PLANT0) * 10) / 10
    plant_state(S, ease(lin(q, 0.0, 0.75)) if t > T66_PLANT0 else 0.0, loc=PLANT66)
    # 배로 철퍼덕 → 방석 위를 쭈욱 → 팔걸이 넘어 화면 밖
    if t >= T66_FLOP:
        flop = back(lin(t, T66_FLOP, T66_FLOP + 0.2), 1.2)
        s_ = ease(lin(t, T66_FLOP + 0.15, T66_FLOP + 0.95)) ** 1.6
        px = lerp(A_ARM[0], -2.5, s_)
        z = COUCH_Z - 0.02 + 0.22 * ease(lin(px, -1.6, -1.8)) * (1 if px < -1.6 else 0)
        S.place(a, px, A_SNUG[1], face_dir(-1, 0), z)
        S.adele_body(tilt=R(86) * flop, lift=0.125 * flop)
        adele_flips(a, 12, 12, 70, 70)
        a.head.rotation_euler = (R(-45), 0, 0)
        S.adele_face("deadpan")


# ================================================================ c67 벽 구멍 — 방향제 3달러! ~ ……공짜.
L67, S67, E67 = seq([("e1n104", 0.1), ("e1n105", 0.45), ("e1n106", 0.6), ("e1n107", 0.6), ("e1n108", 0.6),
                     ("e1n109", 0.75)])
T67_SNIFF = E67["e1n104"] + 0.05
T67_THUMP = [E67["e1n105"] + 0.3, E67["e1n105"] + 0.5]
T67_FART2 = E67["e1n108"] + 0.3
T67_FAINT = E67["e1n109"] - 0.25
C67_DUR = round(E67["e1n109"] + 1.6, 2)
CAM67_L = Cam((HOLE_X + 0.05, 1.6, 0.38), (HOLE_X, 2.5, 0.36), 44, 4.0, (HOLE_X, 2.6, 0.36))
CAM67_TWO = Cam((-0.2, 0.3, 1.05), (-0.1, 2.0, 0.42), 26)
CAM67_CEIL = Cam((0.4, -0.5, 1.2), (-0.2, 0.6, 2.88), 30)
CAM67_H = Cam((-0.22, 0.82, 0.92), (-0.5, 1.52, 0.86), 40)


def c67_cam(S, t):
    s, e = S67, E67
    return sched(t, [(0.0, CAM67_L), (T67_THUMP[0] - 0.12, CAM67_CEIL), (s["e1n106"] + 0.9, CAM67_L),
                     (s["e1n107"] - 0.05, CAM67_H), (e["e1n107"] + 0.05, CAM67_L), (e["e1n108"] + 0.1, CAM67_H),
                     (s["e1n109"] - 0.05, CAM67_L)])


def c67_pose(S, t):
    base(S, window=0.0)
    hole(S)
    debris_room(S)
    own_sill_plant(S, False)
    plant_state(S, 1.0, loc=PLANT66)
    fill_light(S, (HOLE_X + 0.15, 1.85, 0.75), (HOLE_X, 2.5, 0.3), 40, 0.8, color=(1.0, 0.75, 0.5))
    fill_light(S, (-1.0, 0.9, 1.1), (-1.0, 1.65, 0.55), 18, 0.9, color=(1.0, 0.72, 0.45), key="p2_fill2")
    ceiling_thump(S, t, T67_THUMP, amp=0.012)
    s, e = S67, E67
    h, L = S.honey, S.larry
    honey_sleep(S, t)
    HB.head(h, up=-12, roll=-24, turn=-25)
    stink_cloud(S, (HONEY_SEAT[0] - 0.05, HONEY_SEAT[1] + 0.05, COUCH_Z + 0.08), 0.7 + 0.4 * hop(t, T67_FART2, 0.8, 1.0),
                t, spread=0.35, rise=0.08, density=1.8, size=1.4)
    S.expr(h, {"sleepy": 0.5, "smug": 0.5})
    if s["e1n107"] - 0.1 < t < e["e1n107"] + 0.1:
        S.expr(h, {"sleepy": 0.7, "deadpan": 0.3})
    # 래리: 구멍으로 상체 쑥 — 방향제 흔들며 판매 → 킁 → 눈물 → 30달러 → 위층에 두 개 → 얼음 → 코 막고 100달러 → 기절
    pop = back(lin(t, 0.1, 0.4), 1.6)
    S.L.larry_pose(L, 0.55)
    y = lerp(3.25, 2.68, pop)
    faint = ease(lin(t, T67_FAINT, T67_FAINT + 0.7))
    S.place(L, HOLE_X, y + 0.25 * faint, 0.0, FE_TOP - 0.03 - 0.45 * faint ** 2)
    L.neck.rotation_euler = (R(30), 0, R(6) * math.sin(t * 3))
    can = freshener(S)
    larry_arms(S, "r", (-55, -10, 0), (-50, 0, 0), (10, 0, 0))
    larry_arms(S, "l", (-20, 10, 0), (-40, 0, 0))
    S.show(can, (0.0, -0.005, -0.01), (R(90), 0, 0), parent=L.hand_r)
    if s["e1n104"] < t < e["e1n104"]:
        L.wrist_r.rotation_euler.x = R(10) + R(18) * math.sin((t - s["e1n104"]) * 2 * math.pi * 2.2)
    sniff = hop(t, T67_SNIFF, 0.25, 1.0)
    L.neck.rotation_euler.x += R(-12) * sniff
    wet = ease(lin(t, T67_SNIFF + 0.15, s["e1n105"] + 0.4))
    if t > T67_SNIFF + 0.15:
        L.neck.rotation_euler = (R(30) + R(8) * wet, 0, R(2) * math.sin(t * 40) * wet)
        for ear in L.ears:
            ear.rotation_euler.x = R(-10) - R(30) * wet
    larry_tears(S, wet * (1 - faint), t)
    up2 = beat(t, s["e1n106"] + 1.2, e["e1n106"] + 0.3)        # 위층 손님에게 캔 번쩍
    larry_arms(S, "r", (lerp(-55, -150, up2), -10, 0), (lerp(-50, -20, up2), 0, 0), (10, 0, 0))
    L.neck.rotation_euler.x += R(-25) * up2
    freeze = HB.env(t, e["e1n107"], s["e1n108"], fade=0.1)
    if freeze > 0:
        L.neck.rotation_euler.z = R(-35) * freeze           # 소파 허니 쪽으로 홱
    pinch = HB.env(t, s["e1n108"] - 0.1, None, fade=0.15)
    if pinch > 0:
        larry_arms(S, "l", (lerp(-20, -110, pinch), lerp(10, -15, pinch), 0), (lerp(-40, -95, pinch), 0, 0), (0, 0, 0))
        L.neck.rotation_euler.z = R(-20) * (1 - ease(lin(t, s["e1n108"] + 0.4, s["e1n108"] + 0.7)))
    if t > T67_FART2:
        roll = ease(lin(t, T67_FART2 + 0.2, s["e1n109"] + 0.2))
        L.neck.rotation_euler.x += R(-25) * roll
        L.neck.rotation_euler.y += R(12) * roll * math.sin(t * 5)


# ================================================================ 컷 목록
def _steps(t0, n, dt=0.3):
    return [(t0 + dt * k, "step") for k in range(n)]


CUTS = [
    Cut("c51", C51_DUR, c51_pose, c51_cam, lines=L51,
        cues=[(E51["e1n042"], "big_laugh", 2.6), (E51["e1n044"], "laugh", 2.0)],
        sfx=_steps(0.1, 3) + [(tc, "lock_click") for tc in T51_CLICK]
            + [(T51_OPEN - 0.05, "metal_slide"), (T51_OPEN, "fridge_open"), (S51["e1n041"], "squawk"),
               (S51["e1n041"], "flap")],
        note="자물쇠 세 개 → 발톱 하나로 딸깍딸깍딸깍 → 열렸어 / 어떻게?! / 포스트잇(인서트) / 미래의 나 / 나도 읽었어"),
    Cut("c52", C52_DUR, c52_pose, c52_cam, lines=L52,
        cues=[(E52["e1n047"], "laugh", 2.0)],
        sfx=[(T52_FLING, "whoosh"), (T52_LAND, "thud"), (S52["e1n046"], "squawk"), (S52["e1n046"] + 0.05, "flap")]
            + [(T52_STACK0 + 0.28 * k, "pebble_clatter") for k in range(int((T52_STACK1 - T52_STACK0) / 0.28))]
            + [(T52_CLIMB0 + 0.21 * k, "step") for k in range(5)],
        note="보안 2단계! 닿아 봐라! / 조약돌 계단 몽타주 / 그거 내 돌이야!! / 계단이야."),
    Cut("c53", C53_DUR, c53_pose, c53_cam, lines=L53,
        cues=[(E53["e1n050"], "laugh", 2.0), (E53["e1n052"], "laugh", 2.3)],
        sfx=[(T53_PULL - 0.2, "peck"), (T53_PULL, "whoosh"), (T53_COL + 0.05, "creak"), (T53_COL + 0.15, "pebble_clatter"),
             (T53_COL + 0.45, "pebble_clatter"), (T53_COL + 0.8, "pebble_clatter"), (T53_GRAB, "metal_slide"),
             (S53["e1n050"] - 0.4, "slurp", 1.6), (E53["e1n051"] - 0.3, "slurp", 0.5), (T53_DROP, "whoosh"),
             (T53_LAND, "thud"), (T53_LAND + 0.25, "thud")],
        note="계단 철거! → 젠가 와르르 → 틸트 업: 한 발톱으로 매달려 꿀 / 왜 안 떨어져?! / 다 먹고 떨어질게 / 빨리 먹어! → 철퍼덕 / ……계획된 거야."),
    Cut("c54", C54_DUR, c54_pose, c54_cam, lines=L54,
        cues=[(T54_FALL1, "ooh", 1.6), (E54["e1n056"], "laugh", 2.2)],
        sfx=[(S54["e1n053"] + 0.1, "flap"), (T54_BITE, "rip"), (T54_BITE + 0.05, "chew", 0.7),
             (E54["e1n054"] - 0.05, "creak"), (T54_FALL1, "thud"), (T54_HOP, "flap"), (T54_HOP + 0.3, "thud")],
        note="보안 3단계! 뱀이다! / 머리 덥석 → 맛없어. → 널빤지처럼 뒤로 쿵(OOH) / 첫날에 죽지 마! / 월세 반은?!…"),
    Cut("c55", C55_DUR, c55_pose, c55_cam, lines=L55,
        cues=[(E55["e1n057"], "aww", 1.2), (E55["e1n058"], "laugh", 1.8), (E55["e1n062"], "laugh", 2.0)],
        sfx=[(0.5, "pebble_clatter"), (T55_WAKE, "whoosh"), (T55_GRAB, "peck")],
        note="가슴 위 제일 작은 돌 / 펭귄은 혼자 못 잔단 말이야(AWW) / 드르렁. / 잤어. / 고무뱀이잖아! / 습관이야. / 돌 취소."),
    Cut("c56", C56_DUR, c56_pose, c56_cam, lines=L56,
        cues=[(E56["e1n064"], "ooh", 1.3), (E56["e1n065"], "big_laugh", 3.0)],
        sfx=[(0.1, "pebble_clatter"), (0.65, "pebble_clatter"), (0.95, "peck"), (1.15, "peck"),
             (T56_HOP, "flap"), (T56_HOP + 0.35, "thud")]
            + [(g0 + 0.45 * (g1 - g0), "pebble_clatter") for g0, g1 in GRABS56],
        note="최종 단계! 돌 속에 꿀! / 완벽한 보안이야—(OOH) / 왜 우~ 해? — 등 뒤 창틈으로 래리 손이 돌·단지를 쓸어 가고 빠이빠이"),
    Cut("c57", C57_DUR, c57_pose, c57_cam, lines=L57,
        cues=[(E57["e1n070"], "laugh", 2.0), (E57["e1n073"], "big_laugh", 3.0)],
        sfx=[(0.05, "sniff"), (0.4, "sniff"), (S57["e1n067"], "flap"), (S57["e1n071"] - 0.3, "sniff"),
             (S57["e1n071"] - 0.1, "sniff")] + _steps(E57["e1n066"] + 0.15, 2, 0.25),
        note="꿀 없어 / 내 돌 절반도 없어! / 너 먹었지! / 돌은 안 먹어. ⏸ ……아직. / 래리야. / 근데 왜 말 안 했어?! / 상관없었어. ……꿀 전엔."),
    Cut("c58", C58_DUR, c58_pose, c58_cam, lines=L58,
        cues=[(E58["e1n076"], "laugh", 2.2)],
        sfx=[(0.0, "scrub", S58["e1n075"]), (0.35, "bricks"), (0.8, "bricks"), (1.3, "bricks"), (T58_THUMP[0], "thud"),
             (T58_THUMP[1], "thud"), (T58_DIVE, "whoosh"), (T58_DIVE + 0.35, "bricks"), (T58_DIVE + 0.5, "scrub", 1.2),
             (T58_THUMP[0] + 0.02, "flap")] + _steps(0.0, 2, 0.2),
        note="벽돌 벽 파기 / 창문 바로 옆이잖아! / 창문은 느려. → 벽 속으로 / 사르코: 그거 내력벽이야!"),
    Cut("c59", C59_DUR, c59_pose, c59_cam, lines=L59,
        cues=[(E59["e1n078"], "big_laugh", 2.6), (E59["e1n080"], "whoo", 1.4)],
        sfx=[(0.0, "slurp", 0.4), (0.03, "bricks"), (0.08, "wood_crack"), (T59_POP_A, "flap"), (T59_JUMP, "flap"),
             (T59_JUMP + 0.38, "thud"), (S59["e1n081"], "squawk"), (S59["e1n081"] + 0.05, "flap")],
        note="비상계단: 장물 둥지의 래리 / ……노크 좀 하시지? / 벽에 했어.(BIG) / 그거 내 돌이야? 그것도…? / 그건 허니 꿀이야!(WHOO) / 덤벼!!"),
    Cut("c60", C60_DUR, c60_pose, c60_cam, lines=L60,
        cues=[(T60_HIT + 0.1, "laugh", 2.2), (E60["e1n085"], "big_laugh", 3.0)],
        sfx=[(0.05 + 0.1 * k, "step") for k in range(4)]
            + [(T60_SLIP, "splash"), (T60_FLOP + 0.05, "thud"), (T60_FLOP + 0.1, "slide_down"), (T60_HIT, "bowling_strike"),
               (T60_HIT + 0.1, "pebble_clatter"), (T60_HIT + 0.55, "thud"), (T60_HIT + 0.7, "pebble_clatter")]
            + _steps(T60_OUT1, 3, 0.25) + _steps(T60_PICK + 0.5, 2, 0.25),
        note="멈춰, 멈춰, 안 멈춰져어어—! / 오지 마— / 스트라이크 / 꿀 반 통 남았어. 3달러— ⏸ ……무료 나눔이야."),
    bumper("c61", "dusk", "e1n086", 0.35, note="범퍼: 브라운스톤 외경(노을) + 프리랩 '제4조!'"),
    Cut("c62", C62_DUR, c62_pose, c62_cam, lines=L62,
        cues=[(E62["e1n088"], "laugh", 2.2)],
        sfx=[(0.05, "whoosh"), (T62_SLAM, "stamp"), (T62_SLAM + 0.02, "thud")],
        note="래리는 노크할 것! / (병뚜껑 쾅) 노크가 뭔데?"),
    Cut("c63", C63_DUR, c63_pose, c63_cam, lines=L63,
        cues=[(E63["e1n091"], "aww", T63_GULP - E63["e1n091"] + 0.1), (E63["e1n093"], "laugh", 2.2)],
        sfx=[(0.1, "pebble_clatter"), (T63_GULP, "gulp"), (T63_GULP + 0.2, "chew", 0.6), (E63["e1n093"] + 0.05, "chew", 0.5)],
        note="……남는 돌이야. / 네 돌이야? / ……이제 아니지.(AWW) → 꿀꺽 / ……먹었어? / 선물이잖아."),
    Cut("c64", C64_DUR, c64_pose, c64_cam, lines=L64,
        cues=[(E64["e1n096"], "big_laugh", 3.0)],
        sfx=[(0.3, "chew", 1.5), (S64["e1n095"], "flap"), (S64["e1n095"], "squawk")],
        note="다큐 내레이터 / 누구야 저거! ……근데 진짜야? / 아니."),
    bumper("c65", "night", "e1n097", 0.45, note="범퍼: 브라운스톤 외경(밤) + 프리랩 '허니…… 자?'"),
    Cut("c66", C66_DUR, c66_pose, c66_cam, light="night", lines=L66,
        cues=[(E66["e1n099"], "aww", 1.0), (E66["e1n102"], "laugh", 2.0), (T66_FLOP + 0.6, "laugh", 2.2)],
        sfx=[(0.0, "snore", 0.1), (T66_PULL, "whoosh"), (T66_PULL + 0.1, "thud"), (T66_FART, "fart"),
             (T66_PLANT0 + 0.1, "wilt"), (T66_FLOP, "thud"), (T66_FLOP + 0.15, "slide_down"), (T66_FLOP + 0.9, "thud")],
        note="펭귄은 붙어 자거든 / ……와.(AWW) / 따뜻해…점점 더? → 뿌우욱 → 창틀 화분 시듦 / 화분 죽었어 / 원래 시들했어 / ……혼자 잘게."),
    Cut("c67", C67_DUR, c67_pose, c67_cam, light="night", lines=L67,
        cues=[(E67["e1n105"], "laugh", 2.0), (E67["e1n106"], "laugh", 2.0), (E67["e1n107"], "laugh", 1.8),
              (E67["e1n109"], "big_laugh", 3.5), (E67["e1n109"] + 0.1, "applause", 3.0)],
        sfx=[(0.1, "bricks"), (T67_SNIFF, "sniff"), (T67_SNIFF + 0.2, "sniff"), (T67_THUMP[0], "thud"),
             (T67_THUMP[1], "thud"), (T67_FART2, "fart"), (T67_FAINT + 0.2, "slide_down"), (T67_FAINT + 0.75, "thud")],
        music=[(E67["e1n109"] + 0.4, "tag_outro")],
        note="벽 구멍 래리: 방향제 3달러! / ……30달러. / 사르코: 두 개 줘! / 나도 하나. / 넌 100달러. / (뿌욱) ……공짜. → 기절, 암전"),
]
