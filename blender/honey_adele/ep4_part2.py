"""4화 — 작가 2: 2막 (범퍼 A → 냉장고 안 → 범퍼 B → 지하 복도) + 범퍼 C + 태그 (얼어붙은 월요일).

새 대본 series/ep4.md 의 컷 12~23 (범퍼 A 부터 끝까지).  컷 id 는 c50 부터:
    c50 범퍼 A (외경 한낮, 지하 창에 사르코 에어컨)      c56 복도 바닥 로우앵글 (진동 → 으악! 오소리!!)
    c51 냉장고 안 와이드 (나사 틱틱틱)                  c57 투샷: 바닥 터지고 허니 + 사르코 에어컨 (월요일.)
    c52 뒤판 → 허니 CU (꿀 내놔 / 협상)                 c58 아델이 에어컨 포옹 → 허니 slow turn
    c53 암흑 (눈테) ↔ 문틈의 래리 (플러그 5달러)          c59 범퍼 C (외경 아침, 우리 창만 겨울, 목도리 래리)
    c54 범퍼 B (현관 계단, 아델 V.O. 가 다음 컷으로 이어짐)  c60 태그: 얼어붙은 거실 (내 돌이 안 울어 → 상관있어)
    c55 복도: 난간 활강 → 관리인 문 (요일 전쟁)            c61 태그: 래리 혹한 특가 → ……그럼 화요일. (정지)

ep4_cuts.py 끝의 훅이 이 모듈의 CUTS 를 붙인다.  세트/소품(냉장고 내부 FX, 지하 복도 HX, 거실 상태 apt ...)은
ep4_cuts 의 setup 이 만든 것을 그대로 쓰고, 헬퍼는 호출 시점에 ep4_cuts 에서 찾는다(작가 1이 파일을 고쳐도
이름만 맞으면 된다). 외경(브라운스톤 정면)은 assets_ep2 의 세트를 처음 쓸 때 EXT 로 옮겨 만든다.

대사 타이밍은 실제 음성 길이(build/ep4/voice/*.wav)로 이 파일이 직접 계산한다 (beats()):
  대사 사이 0.1~0.15초, LAUGH↓ 뒤 0.45초, LAUGH 뒤 0.6초, BIG LAUGH 뒤 ~1초. 의도된 정적은 태그 1.5초 하나뿐.
"""
import math
import os
import random

import ep4_cuts as E4
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, hop, cl
import honey_biped as HB

R = math.radians
ENV = HB.env
FX = getattr(E4, "FX", 40.0)
HX = getattr(E4, "HX", 80.0)
EXT = (120.0, 0.0, 0.0)          # 브라운스톤 외경 세트 원점 (assets_ep2 세트를 여기로 옮김)
AC_HOME = getattr(E4, "AC_HOME", (-1.0, 2.6, 0.805))
AC_S = 0.6                        # 사르코 에어컨 스케일 (허니 등 배낭 크기)
VOICE = "/home/user/dejalal/build/ep4/voice"


# ====================================================================== 공용 (ep4_cuts 에 없으면 여기 것)
def _pm(*a, **k):
    return E4._pm(*a, **k)


def _reg(S, key, ob):
    S._props[key] = ob
    ob.location = S.OFF
    return ob


def C(loc, tgt, lens=35, fstop=None):
    return Cam(loc, tgt, lens, fstop)


def switch(*segs):
    def f(S, t):
        cur = segs[0][1]
        for t0, c in segs:
            if t >= t0:
                cur = c
        return cur(S, t) if callable(cur) else cur
    return f


def wings(S, l=60.0, r=None, fwd=0.0, fwd_r=None):
    a = S.adele
    r = l if r is None else r
    fwd_r = fwd if fwd_r is None else fwd_r
    a.flip_l.rotation_euler = (R(-fwd), R(l), 0)
    a.flip_r.rotation_euler = (R(-fwd_r), R(-r), 0)


def fl(S, l=30.0, r=None, fwd=0.0, fwd_r=None, amt=1.0):
    a = S.adele
    r = l if r is None else r
    fwd_r = fwd if fwd_r is None else fwd_r
    HB.adele_flip(a, "l", l, fwd, amt=amt)
    HB.adele_flip(a, "r", r, fwd_r, amt=amt)


def adele_head(S, yaw=0.0, pitch=0.0, roll=0.0):
    S.adele.head.rotation_euler = (R(pitch), R(roll), R(yaw))


def lazy(S, key, make):
    if key not in S.extra:
        S.extra[key] = make()
    return S.extra[key]


# ====================================================================== 대사 타이밍
_DUR = {}


def D(lid):
    if lid not in _DUR:
        try:
            import soundfile as sf
            i = sf.info(os.path.join(VOICE, f"{lid}.wav"))
            _DUR[lid] = i.frames / i.samplerate
        except Exception:
            _DUR[lid] = 1.2
    return _DUR[lid]


def beats(spec, t0=0.0):
    """spec: ('L', lid, gap) 대사 (앞 간격 gap) | ('Q', kind, dur[, off]) 관객 큐 (직전 대사 끝 + off)
             | ('W', s) 무대사 액션 | ('M', name) 표식 | ('A', t) 절대 시각으로 이동.
    반환 dict(lines, cues, T={lid/name: (start, end)}, end)."""
    cur, lines, cues, T = t0, [], [], {}
    for b in spec:
        k = b[0]
        if k == "L":
            s = cur + b[2]
            lines.append((b[1], round(s, 3)))
            T[b[1]] = (s, s + D(b[1]))
            cur = s + D(b[1])
        elif k == "Q":
            cues.append((round(cur + (b[3] if len(b) > 3 else 0.0), 3), b[1], b[2]))
        elif k == "W":
            cur += b[1]
        elif k == "M":
            T[b[1]] = (cur, cur)
        elif k == "A":
            cur = b[1]
    return dict(lines=lines, cues=cues, T=T, end=cur)


def ts(B, lid):
    return B["T"][lid][0]


def te(B, lid):
    return B["T"][lid][1]


LAUGH_D, LAUGH_S, BIG = 1.6, 1.0, 2.6      # LAUGH / LAUGH↓ / BIG LAUGH 길이


# ====================================================================== 상태 헬퍼
def honey_base(S):
    """모든 작가2 포즈의 첫 줄: 조명 복구, 사르코 에어컨 색, 냉장고 온도계 방향."""
    import bpy
    if "ac_dark" not in S.extra:
        m = bpy.data.materials.get("ac_sarko_grey")
        if m is not None and m.node_tree:
            b = m.node_tree.nodes.get("Principled BSDF")
            if b is not None:
                b.inputs["Base Color"].default_value = (0.13, 0.17, 0.24, 1.0)
        S.extra["ac_dark"] = True
    if "honey_eyeq" in S.extra:
        honey_eye_twitch(S, 0.0)
    lights(S, 1.0)
    gap_glow(S, 0.0)
    tm = bpy.data.objects.get("fi_therm")
    if tm is not None:
        tm.rotation_euler = (0, 0, R(-90))
    fd = S.rig_set.get("fridge_door_pivot") if hasattr(S, "rig_set") else None
    if fd is not None:
        fd.rotation_euler.z = 0.0


def lights(S, k=1.0):
    """k=0: 암흑 (냉장고 내부 fi_/ep4_ 조명 제외 전부 k 배), k=1: 원래대로."""
    import bpy
    w = bpy.context.scene.world
    bg = [n for n in w.node_tree.nodes if n.type == "BACKGROUND"] if w and w.node_tree else []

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


def gap_glow(S, k):
    """냉장고 문틈으로 들어오는 부엌 불빛 (래리가 문을 살짝 연 뒤). 세트 F 앞쪽 왼편의 세로 슬릿 빛."""
    import bpy

    def make():
        import animals as A
        d = bpy.data.lights.new("ep4_gapglow", "AREA")
        d.energy = 0.0; d.color = (1.0, 0.78, 0.5); d.shape = "RECTANGLE"; d.size = 0.05; d.size_y = 1.2
        o = A.link(bpy.data.objects.new("ep4_gapglow", d))
        o.location = (FX - 0.42, -0.25, 0.75)
        from mathutils import Vector
        o.rotation_euler = (Vector((FX + 0.1, 0.4, 0.62)) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler()
        o.visible_camera = False; o.visible_glossy = False
        m = _pm("ep4_gapslit", (1, 1, 1), 0.5, emit=(1.0, 0.8, 0.55), estr=0.0)
        import set_apartment as SA
        sl = SA.box("ep4_gapslit", (0.012, 0.01, 1.3), (FX - 0.47, -0.05, 0.68), m)
        sl.visible_shadow = False
        return dict(light=o, mat=m)
    g = lazy(S, "gapglow", make)
    g["light"].data.energy = 9.0 * k
    g["mat"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6.0 * k


def adele_apply_body(S):
    """엔진이 포즈 뒤에 적용하는 아델 몸 자세(tilt/roll/lift)를 미리 반영 → 월드 좌표 계산용."""
    a = S.adele
    a.body.rotation_euler = (a._tilt, a._roll, 0)
    a.body.location.z = a._base_z + a._bob + a._lift


def eye_mid(rig):
    from mathutils import Vector
    ps = [HB.world_matrix(e).translation for e in rig.eyes]
    return sum(ps, Vector()) / len(ps)


def pin_eyes(S, rig, target):
    m = eye_mid(rig)
    rig.root.location.x += target[0] - m.x
    rig.root.location.y += target[1] - m.y
    rig.root.location.z += target[2] - m.z


def honey_crawl(S, t, eye, turn=0.0, up=15.0, yaw=0.0, scratch=False):
    h = S.honey
    S.place(h, eye[0], eye[1], turn, 0)
    HB.dig(h, 1.0, t if scratch else 0.13)
    h.neck.rotation_euler.x -= R(up)
    h.neck.rotation_euler.z += R(yaw)
    pin_eyes(S, h, eye)


def hips_pt(rig, world_pt):
    return HB._hips_local(rig, world_pt)


def root_pt(rig, local):
    from mathutils import Vector
    return rig.hips.matrix_basis.inverted() @ Vector(local)


def honey_eye_twitch(S, amt=0.0):
    from mathutils import Quaternion
    h = S.honey
    home = lazy(S, "honey_eyeq", lambda: [c.rotation_quaternion.copy() for c in h.eye_ctls])
    for k, (c, q) in enumerate(zip(h.eye_ctls, home)):
        if k == 0 and amt:
            c.rotation_quaternion = q @ Quaternion((1, 0, 0), R(38) * amt)
        else:
            c.rotation_quaternion = q.copy()


def fog_cards(S, t, origin, dirv=(0.0, -1.0), amt=1.0, drop=0.25, length=1.0, rise=0.0, spd=0.9):
    """김 카드 4장이 origin 에서 dirv 방향으로 흘러나간다 (에어컨 찬바람, 입김, 문틈 냉기)."""
    if amt <= 0:
        return
    ox, oy, oz = origin
    for i, f in enumerate(S.extra["fog"]):
        ph = ((t * spd + i * 0.25) % 1.0)
        x = ox + dirv[0] * length * ph + (i - 1.5) * 0.05 * amt
        y = oy + dirv[1] * length * ph
        z = oz - drop * ph + rise * ph
        s = (0.3 + 0.8 * ph) * amt
        S.show(f, (x, y, z), (R(90) if rise else 0, 0, face_dir(*dirv) + R(15) * (i - 1.5)), scale=(s, s * 0.8, 1))


# ====================================================================== 외경 (브라운스톤) — 범퍼 3개
def ext_set(S):
    """assets_ep2 의 브라운스톤 정면 + 현관 계단을 EXT 로 옮겨 1회 생성. 해(SUN)는 지운다(거실을 비추지 않게)."""
    if "ext" in S.extra:
        return S.extra["ext"]
    import bpy
    from mathutils import Vector
    import assets_ep2 as E2
    import set_apartment as SA
    import animals as A
    before = set(bpy.data.objects)
    try:
        E2._PKG.clear()
    except Exception:
        pass
    sd = E2.build_ep2_set("day", hallway=False, packages=False, camera_prop=False)
    new = [o for o in bpy.data.objects if o not in before]
    off = Vector(EXT)
    for o in new:
        if o.parent is None:
            o.location = Vector(o.location) + off
    for o in list(new):
        if o.type == "LIGHT":
            if o.data.type == "SUN":
                bpy.data.objects.remove(o, do_unlink=True)
            else:
                o.visible_glossy = False
    SA._world(S.light_mode)
    # 앞쪽 정면 조명 (시트콤 외경: 밝고 고르게)
    d = bpy.data.lights.new("ext_front", "AREA"); d.energy = 2600.0; d.size = 8.0; d.color = (1.0, 0.92, 0.8)
    lo = A.link(bpy.data.objects.new("ext_front", d)); lo.location = (EXT[0] + 1.5, -9.0, 6.0)
    lo.rotation_euler = (Vector((EXT[0], 0.0, 3.5)) - lo.location).to_track_quat("-Z", "Y").to_euler()
    lo.visible_glossy = False
    # 선풍기 (2층 창 3개) — 범퍼 A
    blade_m = _pm("ext_fan_blade", (0.85, 0.85, 0.82), 0.4)
    cage_m = _pm("ext_fan_cage", (0.6, 0.62, 0.64), 0.3, metal=0.8)
    fans = []
    for k, cx in enumerate((-2.1, 0.0, 2.1)):
        fr = A.empty(f"ext_fan{k}", (EXT[0] + cx, 0.05, 5.3))
        A.torus("ext_fan_ring", 0.3, 0.012, cage_m, (0, 0, 0), fr, rot=(R(90), 0, 0))
        hub = A.empty(f"ext_fan_hub{k}", (0, -0.02, 0), fr)
        A.sphere("ext_fan_hubm", 0.05, cage_m, (0, -0.01, 0), hub, scale=(1, 0.6, 1))
        for j in range(3):
            b = A.empty("ext_fan_bp", (0, 0, 0), hub, rot=(0, R(120 * j), 0))
            A.sphere("ext_fan_bl", 1.0, blade_m, (0, 0, 0.15), b, scale=(0.07, 0.01, 0.13))
        fans.append(dict(root=_reg(S, f"ext_fan{k}", fr), hub=hub))
    # 우리 집 창(2층 가운데)만 겨울 — 범퍼 C: 서리판 + 고드름 + 눈발
    frost = S.extra.get("frost_m") or _pm("ep4_frost2", (0.86, 0.9, 0.95), 0.6)
    ice2 = _pm("ext_icicle", (0.88, 0.95, 1.0), 0.15, trans=0.6, ior=1.31)
    wr = A.empty("ext_winter", (EXT[0], 0.0, 0.0))
    SA.box("ext_frostpane", (0.92, 0.02, 1.85), (0.0, 0.09, 5.7), frost, 0.0, 1, wr)
    SA.box("ext_snow_sill", (1.12, 0.22, 0.05), (0.0, -0.06, 4.69), _pm("ext_snow", (0.95, 0.97, 1.0), 0.6), 0.02, 2, wr)
    rr = random.Random(5)
    for k in range(13):
        h = rr.uniform(0.25, 0.7)
        A.cone("ext_icicle", 0.045, 0.003, h, ice2, (-0.5 + k * 0.083, -0.12, 4.66 - h / 2), wr, rot=(R(180), 0, 0))
    for k in range(9):
        h = rr.uniform(0.08, 0.3)
        A.cone("ext_icicle2", 0.02, 0.002, h, ice2, (-0.55 + k * 0.14, -0.15, 6.95 - h / 2), wr, rot=(R(180), 0, 0))
    S.extra["ext"] = dict(sd=sd, fans=fans, winter=_reg(S, "ext_winter", wr))
    return S.extra["ext"]


EXT_WIDE = C((EXT[0] + 0.9, -7.6, 1.15), (EXT[0] + 0.75, 0.0, 3.0), 25)
EXT_STOOP = C((EXT[0] + 0.85, -6.6, 1.25), (EXT[0] + 0.05, -0.4, 2.05), 26)
EXT_MORN = C((EXT[0] + 0.5, -2.35, 0.95), (EXT[0] + 0.15, -0.6, 3.0), 18)


# ====================================================================== c50 범퍼 A: 한낮, 지하 창에서 위이잉
B50 = beats([("W", 0.2), ("L", "e4n048", 0.0)])
C50_END = B50["end"] + 0.25


def c50_pose(S, t):
    honey_base(S)
    X = ext_set(S)
    E = S.extra
    for k, f in enumerate(X["fans"]):
        S.show(f["root"], (EXT[0] + (-2.1, 0.0, 2.1)[k], -0.02, 5.25))
        f["hub"].rotation_euler = (0, t * (18 + 4 * k), 0)
    # 사르코의 에어컨: 오른쪽 반지하 창 (x +2.1) — 찬바람이 보도로 흘러나옴
    S.show(E["ac_sarko"]["root"], (EXT[0] + 2.1, -0.18, 0.33), (0, 0, 0), scale=1.0)
    fog_cards(S, t, (EXT[0] + 2.1, -0.45, 0.45), (0.0, -1.0), amt=1.1, drop=0.35, length=1.2, spd=0.7)


def c50_cam(S, t):
    # 아지랑이: 아주 미세한 흔들림
    w = 0.012 * math.sin(t * 9.0)
    return C((EXT_WIDE.loc[0], EXT_WIDE.loc[1], EXT_WIDE.loc[2] + w), EXT_WIDE.target, EXT_WIDE.lens)


# ====================================================================== 세트 F: 냉장고 내부 (c51~c53)
A_LIE = (FX - 0.2, 0.36)
A_HEAD = (FX + 0.27, 0.36, 0.70)
JAR_F = (FX + 0.05, 0.13, 0.5)
H_TUN = (FX + 0.12, 1.08, 0.64)

FI_WIDE = C((FX + 0.05, -1.0, 1.0), (FX + 0.05, 0.4, 0.7), 30)
FI_HONEY = C((FX + 0.1, -0.02, 0.95), (FX + 0.12, 0.62, 0.84), 34)
FI_ADELE = C((FX + 0.36, -0.42, 0.86), (FX + 0.12, 0.36, 0.66), 36)
FI_TWO = C((FX + 0.2, -0.55, 0.92), (FX + 0.08, 0.45, 0.7), 30)


def adele_lie_fridge(S, t, look=0.0, hug=1.0, head_yaw=0.0, head_pitch=0.0):
    a = S.adele
    S.place(a, A_LIE[0], A_LIE[1], R(90), 0)
    S.adele_body(tilt=R(88), lift=0.64, roll=R(-8))
    adele_head(S, pitch=-70 + head_pitch - 25 * look, yaw=head_yaw, roll=-25)
    wings(S, 12, 18 + 10 * hug, fwd=0, fwd_r=55 * hug)


def jar_hostage(S, loc=JAR_F, frost=True, rot=0.0):
    E = S.extra
    S.show(E["jar_fridge"], loc, (0, 0, R(20) + rot), scale=1.6)
    if frost:
        def make():
            import animals as A
            o = A.sphere("ep4_jar_frost", 0.064, E["frost_m"], (0, 0, 0), scale=(1, 1, 0.32))
            return _reg(S, "jar_frost", o)
        fr = lazy(S, "jar_frost", make)
        S.show(fr, (loc[0], loc[1], loc[2] + 0.185))


def honey_tunnel(S, t, poke=0.0, yaw=0.0, pitch=0.0, drop=0.0, sink=0.0, paws=1.0):
    """허니: 흙굴 속에 엎드려 뒤판 구멍으로 얼굴을 내밀고, 두 앞발은 구멍 아래 턱(선반 높이)에 걸침."""
    h = S.honey
    eye = (H_TUN[0], H_TUN[1] - 0.488 - 0.12 * poke, H_TUN[2] + 0.251 - drop - sink)
    honey_crawl(S, t, eye, 0.0, up=25.0 - pitch, yaw=yaw, scratch=sink > 0)
    if paws > 0 and sink < 0.05:
        from mathutils import Vector
        for s_, dx in (("l", -0.11), ("r", 0.11)):
            wp = Vector((eye[0] + dx, eye[1] - 0.02, 0.535))
            HB.reach(h, s_, hips_pt(h, wp), pole=(0.9, 0.3, -0.5), amt=paws)
    S.expr(h, {"deadpan": 1.0})
    honey_dirt(S, h)


def honey_dirt(S, h, on=True):
    """흙투성이 얼굴: 머리에 흙 덩이 몇 개."""
    def make():
        import animals as A
        M = S.sd["mats"]
        out = []
        rr = random.Random(3)
        for k in range(5):
            o = A.sphere(f"ep4_hdirt{k}", rr.uniform(0.012, 0.022), M["dirt"], (0, 0, 0), scale=(1, 0.7, 0.6))
            out.append(_reg(S, f"hdirt{k}", o))
        return out
    obs = lazy(S, "hdirt", make)
    if not on or True:      # 감독: 흙 덩이가 '눈'처럼 읽혀서 끔
        return
    spots = [(0.04, -0.09, 0.07), (-0.05, -0.06, 0.08), (0.0, -0.17, 0.03), (0.06, -0.12, -0.01), (-0.035, -0.15, 0.05)]
    for o, p in zip(obs, spots):
        S.show(o, p, parent=h.head)


def screw_fly(S, t, k, t0):
    E = S.extra
    F = E["fridge_int"]
    hx, hy, hz = F["screw_home"][k]
    ob = E[f"screw_{k}"]
    if t < t0 - 0.45:
        return
    if t < t0 - 0.2:
        u = lin(t, t0 - 0.45, t0 - 0.2)
        S.show(ob, (hx, hy - 0.02 * u, hz), (R(90), 0, t * 40))
        return
    head = (A_HEAD[0] - 0.05 + 0.05 * k, A_HEAD[1] + 0.02 * k, A_HEAD[2] + 0.06)
    if t < t0:
        u = lin(t, t0 - 0.2, t0)
        p = vlerp((hx, hy - 0.02, hz), head, u)
        S.show(ob, (p[0], p[1], p[2] + 0.12 * math.sin(math.pi * u)), (R(90) + u * 9, u * 5, 0))
        return
    v = lin(t, t0, t0 + 0.38)
    end = (head[0] + 0.06 - 0.12 * k, 0.05 + 0.04 * k, 0.506)
    p = vlerp(head, end, v)
    S.show(ob, (p[0], p[1], p[2] + 0.1 * math.sin(math.pi * v)), (R(90) * (1 - v), v * 8, k))


def fi_set(S, light=1.0, back_=0.0, needle=0.05, screws=0):
    E4.fridge_int_set(S, light=light, back=back_, needle=needle, screws=screws)


# ---------------------------------------------------------------- c51 냉장고 안 와이드: 나사 틱 틱 틱
B51 = beats([("L", "e4n103", 0.1), ("Q", "laugh", LAUGH_S)])
C51_END = B51["end"] + 0.3
C51_HITS = (0.16, 0.5, 0.95)


def c51_pose(S, t):
    a = S.adele
    honey_base(S)
    n_out = sum(1 for s in C51_HITS if t >= s - 0.2)
    fi_set(S, 1.0, 0.0, 0.05, n_out)
    jar_hostage(S)
    look = 0.0
    for s in C51_HITS:
        look = max(look, back(lin(t, s, s + 0.1)) * (1 - ease(lin(t, s + 0.18, s + 0.3))))
    # 세 번째엔 위를 보고 머문다
    look = max(look, ease(lin(t, C51_HITS[2] + 0.05, C51_HITS[2] + 0.2)))
    bump = sum(math.exp(-((t - (s + 0.02)) * 18) ** 2) for s in C51_HITS)
    adele_lie_fridge(S, t, look=look, head_pitch=-8 * bump, hug=1.0 + 0.1 * math.sin(t * 3))
    S.adele_body(lift=0.64 + 0.02 * bump)
    if t > C51_HITS[2] + 0.2:
        # 냉장고도 녹아! 뼈가 빠져! — 꿀단지 안은 채 다른 날개 퍼덕
        HB.adele_flip(a, "l", 40 + 25 * math.sin(t * 30), 10)
        S.expr(a, {"shock": 0.8, "angry": 0.3})
    else:
        S.expr(a, {"wide": 0.5 + 0.5 * bump, "angry": 0.2})
    for k, s in enumerate(C51_HITS):
        screw_fly(S, t, k, s)


def c51_cam(S, t):
    k = ease(lin(t, 0.0, C51_END))
    return C((FX + 0.05 + 0.04 * k, -0.78 + 0.1 * k, 0.9), (FX + 0.06 + 0.03 * k, 0.4, 0.68), 30 + 4 * k)


# ---------------------------------------------------------------- c52 뒤판 → 허니 CU: 꿀 내놔 / 협상
B52 = beats([("W", 0.3), ("L", "e4n050", 0.0),
             ("L", "e4n051", 0.12), ("Q", "laugh", LAUGH_S),
             ("L", "e4n104", 0.4),
             ("L", "e4n105", 0.12),
             ("L", "e4n106", 0.15), ("Q", "laugh", LAUGH_D),
             ("W", 0.38)])
C52_END = B52["end"]
T52_PULL = te(B52, "e4n106") + 0.02


def c52_pose(S, t):
    a, h = S.adele, S.honey
    E = S.extra
    honey_base(S)
    hot = ease(lin(t, T52_PULL, T52_PULL + 0.3))
    fi_set(S, 1.0, 0.42 * back(lin(t, 0.0, 0.25)), lerp(0.05, 0.95, hot), 3)
    # 아델: 뒤로 홱 → 뒤로 들어오지 마!(고개 번쩍) → 꿀단지 더 꼭 (협상) → 끌려가는 단지에 매달림
    tug = ease(lin(t, T52_PULL + 0.05, T52_PULL + 0.35))
    k0 = back(lin(t, 0.15, 0.35))
    adele_lie_fridge(S, t, hug=1.0, head_yaw=40 * k0, head_pitch=-10 * k0)
    S.adele_body(lift=0.64 + 0.04 * hop(t, 0.15, 0.3, 1.0))
    s50, e50 = B52["T"]["e4n050"]
    if s50 - 0.05 < t < e50 + 0.1:
        kk = back(lin(t, s50 - 0.05, s50 + 0.12))
        adele_head(S, pitch=-70 - 22 * kk, yaw=40, roll=-25)
        wings(S, 12 + 45 * kk, 30, fwd=0, fwd_r=55 * (1 - kk))
        S.expr(a, {"angry": 1.0, "shock": 0.2})
    elif t < ts(B52, "e4n105") - 0.1:
        S.expr(a, {"angry": 0.7, "deadpan": 0.3})
    elif t < te(B52, "e4n105") + 0.1:
        # 인질범이랑은 협상을 해야지! — 단지를 품에 더 끌어안고 고개 빳빳
        S.expr(a, {"smug": 0.6, "angry": 0.4})
        adele_head(S, pitch=-82 + 5 * math.sin(t * 7), yaw=45, roll=-25)
        wings(S, 30, 24, fwd=0, fwd_r=70)
    else:
        S.expr(a, {"shock": 0.4 + 0.6 * tug, "angry": 0.4})
        if tug > 0:
            wings(S, 40 + 30 * math.sin(t * 25) * tug, 30, fwd=0, fwd_r=lerp(55, 80, tug))
            S.adele_body(roll=R(-8) - R(8) * tug)
    # 단지: 품 → 뒤판 구멍 쪽으로 끌려감 (아델이 매달림)
    jl = vlerp(JAR_F, (JAR_F[0] + 0.02, JAR_F[1] + 0.22, JAR_F[2]), tug)
    jar_hostage(S, jl, rot=R(25) * math.sin(t * 20) * tug)
    # 열풍
    if hot > 0:
        fog_cards(S, t, (FX + 0.1, 0.6, 0.8), (0.0, -1.0), amt=0.5 * hot, drop=0.2, length=0.9)
    # 허니: 뒤판이 열리면 흙투성이 얼굴 → 대사마다 고개 살짝 → 마지막에 앞발로 단지를 끌어당김
    poke = back(lin(t, 0.15, 0.45))
    talk = 0.0
    for lid in ("e4n051", "e4n104", "e4n106"):
        s, e = B52["T"][lid]
        talk = max(talk, ENV(t, s - 0.05, e, fade=0.12, fade_out=0.15))
    honey_tunnel(S, t, poke=poke + 0.25 * tug, pitch=8 - 6 * talk, yaw=-12 + 4 * talk)
    if 0.25 < t < 0.6:
        S.show(E["dirt"][0], (H_TUN[0] + 0.05, 0.6, 0.62 - 0.6 * (t - 0.25)))
        S.show(E["dirt"][1], (H_TUN[0] - 0.08, 0.58, 0.6 - 0.5 * (t - 0.25)))
    if t > T52_PULL - 0.15:
        g = ENV(t, T52_PULL - 0.15, None, fade=0.15)
        from mathutils import Vector
        HB.reach(h, "r", hips_pt(h, Vector((jl[0] + 0.05, jl[1] + 0.05, jl[2] + 0.12))), pole=(0.6, 0.4, -0.6), amt=g)
        HB.reach(h, "l", hips_pt(h, Vector((jl[0] - 0.04, jl[1] + 0.06, jl[2] + 0.1))), pole=(0.6, 0.4, -0.6), amt=g)
    honey_eye_twitch(S, 0.0)


def c52_cam(S, t):
    T = B52["T"]
    if t < 0.3:
        return FI_WIDE
    if t < ts(B52, "e4n051") - 0.05:
        return FI_ADELE
    if t < ts(B52, "e4n105") - 0.05:
        return FI_HONEY
    if t < ts(B52, "e4n106") - 0.05:
        return FI_ADELE
    if t < T52_PULL:
        return FI_HONEY
    return FI_TWO


# ---------------------------------------------------------------- c53 암흑 ↔ 문틈의 래리
B53 = beats([("W", 0.25), ("L", "e4n052", 0.0),
             ("L", "e4n053", 0.12), ("Q", "laugh", LAUGH_S),
             ("L", "e4n054", 0.4), ("Q", "laugh", LAUGH_D),
             ("L", "e4n107", 0.5),
             ("L", "e4n108", 0.12), ("Q", "laugh", LAUGH_D),
             ("L", "e4n055", 0.5),
             ("L", "e4n056", 0.12),
             ("L", "e4n057", 0.1),
             ("L", "e4n058", 0.12), ("Q", "laugh", LAUGH_D)])
C53_END = B53["end"] + 0.3
T53_OPEN = ts(B53, "e4n108") + 0.25         # 래리가 문을 살짝 열어 '꽂는 건 10달러'를 보여줌 → 문틈 빛
T53_DOWN = ts(B53, "e4n056") + 0.2          # 허니 밑으로 파 내려감
LARRY_FR = (1.47, -1.36)                     # 래리: 냉장고 문(앞면 x≈1.81) 옆 (카메라 쪽)
FR_INSERT = C((1.02, -2.32, 0.52), (1.55, -1.3, 0.42), 33)


def eye_glow(S, on=1.0):
    def make():
        import animals as A
        m = _pm("ep4_eyeglow", (1, 1, 1), 0.5, emit=(0.92, 0.97, 1.0), estr=6.0)
        out = []
        for k in range(2):
            o = A.torus(f"ep4_eyeglow{k}", 0.97, 0.16, m, (0, 0, 0), rot=(R(90), 0, 0))
            o.visible_shadow = False
            o.visible_diffuse = False; o.visible_glossy = False; o.visible_transmission = False
            out.append(_reg(S, f"eye_glow_{k}", o))
        return out
    obs = lazy(S, "eye_glow", make)
    if on <= 0.02:
        return
    from mathutils import Vector
    a = S.adele
    a.body.rotation_euler = (a._tilt, a._roll, 0)
    a.body.location.z = a._base_z + a._bob + a._lift
    S.bpy.context.view_layer.update()
    ems = [sum((e.matrix_world @ Vector(v) for v in e.bound_box), Vector()) / 8 for e in a.eyes]
    m = sum(ems, Vector()) / len(ems)
    front = min(min((e.matrix_world @ Vector(v)).y for v in e.bound_box) for e in a.eyes)
    cam = Vector((m.x - 0.04, m.y - 0.7, m.z + 0.02))
    f = 0.4
    for k, o in enumerate(obs):
        o.parent = None
        o.rotation_euler = (R(90), 0, 0)
        o.scale = (0.026 * (1 - f) * on,) * 3
        p = Vector((m.x + (k - 0.5) * 0.085, front - 0.03, m.z))
        o.location = p + (cam - p) * f


def plug_prop(S):
    def make():
        import animals as A
        import set_apartment as SA
        M = S.sd["mats"]
        wm = _pm("ep4_plug_white", (0.9, 0.9, 0.86), 0.4)
        r = A.empty("ep4_plug")
        SA.box("plug_body", (0.035, 0.05, 0.03), (0, 0, 0), wm, 0.006, 2, r)
        for sx in (-1, 1):
            SA.box("plug_prong", (0.004, 0.022, 0.012), (sx * 0.008, -0.034, 0), M["chrome"], 0.0, 1, r)
        cord = SA.tube("plug_cord", [(0, 0.025, 0), (0.0, 0.07, -0.04), (0.02, 0.09, -0.16), (0.01, 0.12, -0.3)], 0.005,
                       M["plastic_black"])
        cord.parent = r
        tag = SA.box("plug_tag", (0.06, 0.002, 0.04), (0.0, -0.0, 0.035), _pm("ep4_tag_paper", (0.95, 0.9, 0.55), 0.6), 0.0, 1, r)
        SA.text("plug_price", "$5", 0.024, (0, -0.0015, 0.03), _pm("ep4_tag_ink", (0.7, 0.05, 0.03), 0.5), parent=r,
                rot=(R(90), 0, 0), extrude=0.0003, font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
        return dict(root=_reg(S, "plug", r), tag=tag)
    return lazy(S, "plug", make)


def c53_larry(S, t):
    """부엌: 냉장고 문 옆 래리가 뽑은 플러그를 흔든다 (지나치게 밝게)."""
    l = S.larry
    E4.apt(S, ac="floor", fridge="none", hole="open", heat=1.0)
    fd = S.rig_set.get("fridge_door_pivot")
    if fd is not None and t > T53_OPEN:
        fd.rotation_euler.z = R(-9) * ease(lin(t, T53_OPEN, T53_OPEN + 0.25))
    S.place(l, LARRY_FR[0], LARRY_FR[1], face_dir(0.35, -1.0), 0)
    S.L.larry_pose(l, "upright")
    p = plug_prop(S)
    wag = math.sin(t * 2 * math.pi * 2.6)
    l.arm_r.rotation_euler.x -= R(70) + R(12) * wag
    l.arm_r.rotation_euler.y += R(10) * wag
    hp = HB.world_matrix(l.hand_r).translation
    S.show(p["root"], (hp.x, hp.y - 0.03, hp.z + 0.02), (0, R(10) * wag, 0), scale=1.6)
    if t > ts(B53, "e4n108"):
        # 꽂는 건 10달러 따로 — 다른 손가락 하나 들고(친절하게)
        l.arm_l.rotation_euler.x -= R(55) * ease(lin(t, ts(B53, "e4n108"), ts(B53, "e4n108") + 0.2))
    l.neck.rotation_euler.z += R(8) * math.sin(t * 3)


def c53_pose(S, t):
    a, h = S.adele, S.honey
    E = S.extra
    honey_base(S)
    larry_on = ts(B53, "e4n054") - 0.05 <= t < te(B53, "e4n054") + 0.3 or \
        ts(B53, "e4n108") - 0.05 <= t < te(B53, "e4n108") + 0.3
    if larry_on:
        c53_larry(S, t)
        return
    # 냉장고 안: 모터 그르르… 끅 → 깜빡 → 암흑
    fl_ = 1.0 if t < 0.15 else (0.5 + 0.5 * math.sin(t * 60) if t < 0.35 else 0.0)
    opened = t > T53_OPEN
    fi_set(S, fl_, 0.42, 0.95, 3)
    jar_hostage(S, (JAR_F[0] + 0.02, JAR_F[1] + 0.1, JAR_F[2]))
    adele_lie_fridge(S, t, head_yaw=60, hug=1.2)
    dark = t > 0.35
    blinks = (1.35, 2.75, 7.0)
    bl = 1.0 if any(b <= t < b + 0.12 for b in blinks) else 0.0
    a._force_blink = bl
    if dark:
        lights(S, 0.0)
        if opened:
            gap_glow(S, ease(lin(t, T53_OPEN, T53_OPEN + 0.3)))
    # 아델: 대사마다 눈테가 커지고 들썩, 허니 쪽 흘김
    for lid, ex in (("e4n052", {"angry": 1.0, "wide": 0.4}), ("e4n107", {"wide": 1.0, "shock": 0.5}),
                    ("e4n055", {"angry": 1.0}), ("e4n057", {"angry": 1.0, "shock": 0.4})):
        s, e = B53["T"][lid]
        if s - 0.1 < t < e + 0.15:
            S.expr(a, ex)
            adele_head(S, pitch=-80 + 6 * math.sin(t * 14), yaw=60, roll=-25)
            if lid == "e4n055":
                wings(S, 40 + 20 * math.sin(t * 18), 30, fwd=0, fwd_r=70)
            if lid == "e4n057":
                adele_head(S, pitch=-72, yaw=20 - 10 * math.sin(t * 10), roll=-25)
            break
    else:
        S.expr(a, {"wide": 1.0} if dark else {"angry": 0.6, "wide": 0.4})
    if dark and not opened:
        eye_glow(S, 1.0 - bl)
    # 허니: 굴 속, 대사 때 고개 → '난 밑으로.' 에 파고 내려감 → '더 밑으로.' 는 구멍 속 깊이
    sink = ease(lin(t, T53_DOWN, T53_DOWN + 0.9)) * 0.55
    if sink < 0.5:
        honey_tunnel(S, t, poke=1.0 - 0.6 * ease(lin(t, T53_DOWN - 0.2, T53_DOWN)), sink=sink,
                     yaw=-15 if t < ts(B53, "e4n053") + 0.7 else -5)
    if t > T53_DOWN:
        from engine import wobble
        E4.dirt_spray(S, t, T53_DOWN + 0.1, C53_END, (H_TUN[0], 0.85, 0.55), up=0.45, back_dir=(0.0, -0.5))


def C53_CAM(S, t):
    if (ts(B53, "e4n054") - 0.05 <= t < te(B53, "e4n054") + 0.3) or \
            (ts(B53, "e4n108") - 0.05 <= t < te(B53, "e4n108") + 0.3):
        return FR_INSERT
    if t > T53_OPEN:
        for lid, cam in (("e4n055", FI_ADELE), ("e4n056", FI_HONEY), ("e4n057", FI_ADELE)):
            s, e = B53["T"][lid]
            if s - 0.05 <= t < e + 0.05:
                return cam
        return FI_TWO
    from mathutils import Vector
    S.bpy.context.view_layer.update()
    ps = [sum((e.matrix_world @ Vector(v) for v in e.bound_box), Vector()) / 8 for e in S.adele.eyes]
    m = sum(ps, Vector()) / len(ps)
    if t < 0.35:
        return FI_ADELE
    return C((m.x - 0.04, m.y - 0.7, m.z + 0.02), (m.x, m.y, m.z - 0.06), 36)


# ====================================================================== c54 범퍼 B: 현관 계단 — 아델 V.O. 가 다음 컷으로 이어짐
B54 = beats([("W", 0.15), ("L", "e4n059", 0.0)])
C54_END = 1.3
OVER54 = B54["end"] - C54_END          # c55 첫머리까지 이어지는 V.O. 길이


def c54_pose(S, t):
    honey_base(S)
    ext_set(S)


# ====================================================================== 세트 H: 지하 복도 (c55~c58)
DOOR = (HX + 0.45, 0.9)
DOOR_PT = (HX + 0.45, 1.55, 0.75)
H_HIGH = C((HX - 0.1, -1.85, 2.3), (HX - 0.85, 1.0, 1.1), 24)
H_TWO = C((HX + 0.42, -0.15, 0.5), (HX + 0.45, 1.3, 0.32), 30)
H_GAP = C((HX + 1.2, 0.42, 0.22), (HX + 0.58, 1.42, 0.12), 28)
H_FACE = C((HX + 0.98, 0.55, 0.32), (HX + 0.66, 1.3, 0.2), 32)
H_DOOR = C((HX + 0.2, 0.2, 0.35), (HX + 0.5, 1.6, 0.55), 30)


A_GAP = (HX + 0.2, 1.3)          # 아델: 문 앞 바닥에 옆으로 엎드림 (머리 +X = 화면 오른쪽, 문틈과 나란히)
GAP_YAW = -30                      # 고개를 카메라 쪽으로 (치팅)


def adele_gap_lie(S, t, flutter=0.0, y=A_GAP[1], x=A_GAP[0], yaw=GAP_YAW):
    a = S.adele
    S.place(a, x, y, R(90), 0)
    S.adele_body(tilt=R(88), lift=0.13, roll=R(-8))
    adele_head(S, pitch=-70, yaw=yaw, roll=-25)
    w = 70 + flutter * 10 * math.sin(t * 31)
    wings(S, w, 70 + flutter * 10 * math.sin(t * 29 + 1))


def hall_fog(S, t, amt=1.0):
    if amt <= 0:
        return
    for i, f in enumerate(S.extra["fog"]):
        ph = ((t * 0.5 + i * 0.25) % 1.0)
        S.show(f, (DOOR[0] + (i - 1.5) * 0.22, 1.5 - 0.9 * ph, 0.05 + 0.04 * ph), (0, 0, R(10) * (i - 1.5)),
               scale=((0.5 + 0.8 * ph) * amt, (0.4 + 0.5 * ph) * amt, 1))


RAIL_TOP = (-2.65, 0.9, 2.85)
RAIL_BOT = (-0.85, 0.9, 0.95)
SLOPE = math.atan2(RAIL_TOP[2] - RAIL_BOT[2], RAIL_BOT[0] - RAIL_TOP[0])

B55 = beats([("W", 1.25), ("Q", "laugh", LAUGH_D),
             ("L", "e4n060", 0.4), ("Q", "laugh", LAUGH_S),
             ("L", "e4n061", 0.4),
             ("L", "e4n062", 0.12), ("Q", "laugh", LAUGH_D),
             ("L", "e4n063", 0.5),
             ("W", 0.42),
             ("L", "e4n064", 0.0), ("Q", "laugh", LAUGH_D),
             ("L", "e4n065", 0.5), ("Q", "laugh", LAUGH_S),
             ("L", "e4n109", 0.4),
             ("L", "e4n110", 0.1), ("Q", "laugh", LAUGH_D)])
C55_END = B55["end"] + 0.3
T55_SLIDE1, T55_HIT = 0.95, 1.15
T55_PUSH = ts(B55, "e4n063") + 0.25          # 조약돌 쓱
T55_BOUNCE = te(B55, "e4n063") + 0.08         # 튕겨 나온 두 개: 이마에 딱 (… +0.18 딱)


def c55_pose(S, t):
    honey_base(S)
    a = S.adele
    E = S.extra
    E4.hall_set(S, gap=1.0)
    hall_fog(S, t, 0.8)
    nx, nz = math.sin(SLOPE), math.cos(SLOPE)
    off = 0.15
    if t < OVER54 + 0.05:
        S.talk_override(a, 0.7 + 0.3 * abs(math.sin(t * 20)))     # 펭귄 내려간다아아— (범퍼에서 이어지는 V.O.)
    if t < T55_SLIDE1:
        u = lin(t, 0.0, T55_SLIDE1) ** 1.4
        u = 0.25 + 0.75 * u
        px = lerp(RAIL_TOP[0], RAIL_BOT[0], u)
        pz = lerp(RAIL_TOP[2], RAIL_BOT[2], u)
        S.place(a, HX + px - 0.3 * math.cos(SLOPE) + nx * off, 0.9, R(90), pz + 0.3 * math.sin(SLOPE) + nz * off)
        S.adele_body(tilt=R(88) + SLOPE, lift=0.0, roll=R(3) * math.sin(t * 25))
        adele_head(S, pitch=-75)
        wings(S, 10, 10)
        S.expr(a, {"wide": 0.8, "shock": 0.3})
    elif t < T55_HIT:
        # 난간 끝에서 날아가 관리인 문에 정면으로
        u = lin(t, T55_SLIDE1, T55_HIT)
        x0 = HX + RAIL_BOT[0] - 0.3 * math.cos(SLOPE) + nx * off
        z0 = RAIL_BOT[2] + 0.3 * math.sin(SLOPE) + nz * off
        S.place(a, lerp(x0, DOOR[0] - 0.05, u), lerp(0.9, 1.42, u), lerp(R(90), R(150), u), lerp(z0, 0.35, u) + 0.12 * math.sin(math.pi * u))
        S.adele_body(tilt=R(88) + SLOPE * (1 - u), lift=0.0)
        adele_head(S, pitch=-75)
        wings(S, 20, 20)
        S.expr(a, {"shock": 1.0})
    elif t < T55_HIT + 0.35:
        # 쾅 → 문에 붙었다가 주르륵 → 철퍽 엎어짐
        u = ease(lin(t, T55_HIT, T55_HIT + 0.35))
        S.place(a, lerp(DOOR[0] - 0.05, A_GAP[0], u), lerp(1.42, A_GAP[1], u), lerp(R(150), R(90), u), lerp(0.35, 0.0, u))
        S.adele_body(tilt=lerp(R(5), R(88), u), lift=0.13 * u, roll=R(8) * math.sin(t * 30) * (1 - u) - R(8) * u)
        fl(S, 70 * (1 - u) + 20, 70 * (1 - u) + 20)
        S.expr(a, {"shock": 1.0})
        a._force_blink = 1.0
    else:
        st = 1.6                                     # 샴푸 광고 시작
        sp = ease(lin(t, st, st + 0.4))
        adele_gap_lie(S, t, flutter=sp)
        a._force_blink = 0.85 * sp
        S.expr(a, {"sleepy": 1.0, "smug": 0.3})
        adele_head(S, pitch=-70 - 12 * sp, yaw=GAP_YAW, roll=-25 + 6 * math.sin(t * 2))
        # 대사별 연기
        for lid in ("e4n061", "e4n109"):        # 문에 대고 외침: 상체 번쩍, 고개를 문 쪽으로
            s, e = B55["T"][lid]
            k = ENV(t, s - 0.12, e + 0.1, fade=0.12, fade_out=0.2)
            if k > 0:
                S.adele_body(tilt=R(88) - R(40) * k, lift=0.13 + 0.03 * k, roll=R(-8))
                adele_head(S, pitch=lerp(-70, -15, k), yaw=lerp(GAP_YAW, 10, k), roll=-25 * (1 - k))
                a._force_blink = 0.0
                S.expr(a, {"angry": 0.7, "wide": 0.5} if lid == "e4n061" else {"wide": 1.0, "smug": 0.3})
                fl(S, 70 + 15 * math.sin(t * 22) * k, 70 - 15 * math.sin(t * 22) * k)
        s62, e62 = B55["T"]["e4n062"]
        if s62 < t < ts(B55, "e4n063") - 0.1:   # 내 목소리야 — 눈 가늘게
            S.expr(a, {"deadpan": 1.0})
            a._force_blink = 0.35
        s63, e63 = B55["T"]["e4n063"]
        if s63 - 0.1 < t < T55_BOUNCE + 0.6:
            a._force_blink = 0.0
            S.expr(a, {"smug": 0.8, "sleepy": 0.3} if t < T55_BOUNCE else {"shock": 1.0})
            push = ease(lin(t, T55_PUSH - 0.2, T55_PUSH + 0.2))
            wings(S, 25, 25, fwd=0, fwd_r=lerp(20, 85, push))
        # 딱! 딱! — 머리 젖혀짐
        rec = 0.0
        for k, tb in enumerate((T55_BOUNCE, T55_BOUNCE + 0.18)):
            rec = max(rec, back(lin(t, tb, tb + 0.08)) * (1 - ease(lin(t, tb + 0.12, tb + 0.35))))
        if rec > 0:
            adele_head(S, pitch=-70 - 30 * rec, yaw=GAP_YAW, roll=-25 + 10 * rec)
            a._force_blink = 1.0 if rec > 0.6 else 0.0
        s64, e64 = B55["T"]["e4n064"]
        s65, e65 = B55["T"]["e4n065"]
        if e64 < t < e65 + 0.3:
            # 두 개 줬어. 좋은 분이야. — 상체 들고 두 돌을 날개에 들어 감동
            k = ENV(t, s65 - 0.3, e65 + 0.25, fade=0.25)
            S.adele_body(tilt=R(88) - R(35) * k, lift=0.13 + 0.03 * k, roll=R(-8))
            adele_head(S, pitch=lerp(-70, -20, k), yaw=GAP_YAW - 10 * k, roll=-25 * (1 - k) + 10 * k)
            a._force_blink = 0.0
            S.expr(a, {"smug": 0.6, "sleepy": 0.5})
            fl(S, 30, lerp(30, 60, k), fwd=0, fwd_r=lerp(0, 75, k))
        s110, e110 = B55["T"]["e4n110"]
        if t > s110 + 0.3:
            k = ease(lin(t, s110 + 0.3, s110 + 0.6))
            S.adele_body(tilt=R(88), lift=0.13, roll=R(-8))
            adele_head(S, pitch=-70 + 10 * k, yaw=GAP_YAW - 10 * k, roll=-25)
            S.expr(a, {"deadpan": 0.6, "shock": 0.4 * (1 - k), "sleepy": 0.3})
            a._force_blink = 0.0
            fl(S, 20 + 60 * (1 - k), 20 + 60 * (1 - k))
    # 조약돌: 문틈으로 쓱 → 두 개가 튕겨 나와 머리 → 바닥 / '두 개 줬어' 때는 날개에
    peb = E["pebble_bribe"]
    peb2 = S.prop("pebble", key="pebble_back2", seed=11, size=0.04)
    s65 = ts(B55, "e4n065")
    gx = A_GAP[0] + 0.32
    if T55_PUSH - 0.5 < t < T55_PUSH + 0.25:
        push = ease(lin(t, T55_PUSH - 0.2, T55_PUSH + 0.2))
        S.show(peb, (gx, lerp(1.4, 1.66, push), 0.022), scale=1.6)
    for j, (ob, tb) in enumerate(((peb, T55_BOUNCE), (peb2, T55_BOUNCE + 0.18))):
        if tb - 0.12 < t < s65 - 0.3:
            adele_apply_body(S)
            hp = HB.world_matrix(a.head).translation
            hit = (hp.x - 0.02 + 0.04 * j, hp.y - 0.05, hp.z + 0.06)
            v = lin(t, tb - 0.12, tb)
            if v < 1:
                S.show(ob, vlerp((gx + 0.05 * j, 1.57, 0.02), hit, v), scale=1.6)
            else:
                w = lin(t, tb, tb + 0.4)
                p = vlerp(hit, (gx + 0.12 - 0.1 * j, 1.05, 0.02), w)
                S.show(ob, (p[0], p[1], p[2] + 0.12 * math.sin(math.pi * w)), (w * 9, w * 4, j), scale=1.6)
        elif s65 - 0.3 <= t < C55_END and t < ts(B55, "e4n109"):
            S.show(ob, (0.0, -0.02, -0.16 - 0.03 * j), parent=a.flip_r, scale=1.6)


def c55_cam(S, t):
    if t < T55_HIT + 0.05:
        return H_HIGH
    if t < ts(B55, "e4n062") - 0.05:
        return H_TWO
    if t < ts(B55, "e4n063") - 0.05:
        return H_FACE
    if t < te(B55, "e4n064") + 0.2:
        return H_GAP
    if t < ts(B55, "e4n110") - 0.05:
        return H_TWO
    return H_FACE


# ---------------------------------------------------------------- c56 바닥 로우앵글: 진동 → 으악! 오소리!!
B56 = beats([("L", "e4n066", 0.3), ("W", 0.2), ("Q", "laugh", LAUGH_D)])
C56_END = B56["end"] + 0.3
T56_CRASH = te(B56, "e4n066") + 0.02
C56_CAM = C((HX + 0.24, -0.1, 0.12), (HX + 0.42, 1.3, 0.2), 30)


def c56_pose(S, t):
    honey_base(S)
    a = S.adele
    H = S.extra["hall"]
    gapk = 1.0 if t < T56_CRASH else (0.0 if t < T56_CRASH + 0.12 else 0.35)
    E4.hall_set(S, gap=gapk)
    hall_fog(S, t, 0.7 * gapk)
    u = lin(t, 0.0, 1.5)
    by = lerp(-0.1, 1.62, u)
    if 0 < u < 1:
        S.show(H["bulge"], (DOOR[0] + 0.02 * math.sin(t * 40), by, -0.035 + 0.012 * math.sin(t * 50)), scale=(0.24, 0.2, 0.6 * 0.14))
    under = math.exp(-(((by - (DOOR[1] + 0.12)) / 0.35) ** 2)) if 0 < u < 1 else 0.0
    vib = 0.006 * math.sin(t * 70) * (0.3 + under) if t < 1.7 else 0.0
    if t < T56_CRASH + 0.05:
        adele_gap_lie(S, t, 0.0)
        S.adele_body(tilt=R(88) - R(6) * under, lift=0.13 + 0.06 * under + vib, roll=R(-8))
        S.expr(a, {"wide": 0.3 + 0.7 * ease(lin(t, 0.3, 0.6)), "shock": 0.5 * under})
        wings(S, 30 + 40 * under, 30 + 40 * under)
        adele_head(S, pitch=-70 + 25 * ease(lin(t, 0.6, 0.9)) * (1 - ease(lin(t, 1.3, 1.6))), yaw=GAP_YAW, roll=-25)
    else:
        # 쾅·와장창 → 펄쩍 일어나 뒤로 물러섬
        k = back(lin(t, T56_CRASH, T56_CRASH + 0.3))
        S.place(a, lerp(A_GAP[0], DOOR[0], k), lerp(A_GAP[1], 1.12, k), lerp(R(90), R(-15), k), hop(t, T56_CRASH, 0.3, 0.08))
        S.adele_body(tilt=R(88) * (1 - k), lift=0.13 * (1 - k))
        S.expr(a, {"shock": 1.0})
        HB.adele_pose_flail(a, t, 0.8)


# ---------------------------------------------------------------- c57 투샷: 바닥 터지고 허니 + 사르코 에어컨
B57 = beats([("L", "e4n067", 0.25),
             ("L", "e4n068", 0.15),
             ("L", "e4n069", 0.1),
             ("L", "e4n070", 0.15), ("Q", "big_laugh", BIG), ("Q", "applause", 2.6, 0.15)])
C57_END = B57["end"] + 0.45
A_STAND = (HX + 0.66, 0.92)
H_OUT = (HX + 0.02, 0.78)
H57_FACE = face_dir(1.0, -0.35)
C57_CAM = C((HX + 0.3, -0.6, 0.5), (HX + 0.3, 0.95, 0.36), 30)
C57_HONEY = C((HX + 0.5, -0.2, 0.5), (HX + 0.0, 0.85, 0.48), 34)
C57_ADELE = C((HX + 0.12, -0.15, 0.45), (HX + 0.66, 0.95, 0.38), 34)


def ac_backpack(S, wob=0.0):
    E = S.extra
    S.show(E["ac_sarko"]["root"], (0, 0.075, -0.05), (R(-90) + wob, R(4) * math.sin(wob * 5), 0),
           parent=S.honey.chest, scale=AC_S)


def honey_rise(S, t, t0, turn=H57_FACE):
    """구멍에서 엘리베이터처럼 쑥 → 한 걸음 앞으로 (H_OUT)."""
    h = S.honey
    fx, fy, _ = S.extra["hall"]["floor_spot"]
    if t < t0 + 0.85:
        r = back(lin(t, t0, t0 + 0.6))
        S.place(h, fx, fy, turn, lerp(-0.62, 0.0, r))
        HB.arm(h, "l", 0, 12, 15); HB.arm(h, "r", 0, 12, 15)
    else:
        HB.walk(S, h, (fx, fy), H_OUT, t0 + 0.85, t0 + 1.35, t, turn_to=turn)
    ac_backpack(S, wob=R(5) * math.sin(t * 9) * (1 - ease(lin(t, t0 + 0.6, t0 + 1.0))))
    S.expr(h, {"deadpan": 1.0})
    honey_dirt(S, h)


def c57_pose(S, t):
    a, h = S.adele, S.honey
    E = S.extra
    honey_base(S)
    fx, fy, _ = E["hall"]["floor_spot"]
    tb = 0.0
    E4.hall_set(S, hole=lin(t, tb, tb + 0.5) if t < tb + 0.5 else True, gap=0.35)
    E4.dirt_spray(S, t, tb, tb + 0.4, (fx, fy, 0.02), up=1.0, back_dir=(0.0, -0.6))
    honey_rise(S, t, 0.05)
    door_look = (DOOR[0], 1.55, 0.6)
    a_head = (A_STAND[0], A_STAND[1], 0.5)
    hole_pt = (fx, fy, -0.2)
    if t > 1.4:
        HB.look_at(h, a_head, ENV(t, 1.4, ts(B57, "e4n070") - 0.1, fade=0.2, fade_out=0.2))
    # 밑에 있었어. — 턱으로 발밑 구멍
    s68, e68 = B57["T"]["e4n068"]
    HB.point(h, "l", (fx + 0.15, fy - 0.15, 0.0), ENV(t, s68 - 0.05, e68 + 0.1, fade=0.15), look=False)
    if s68 < t < e68 + 0.1:
        h.neck.rotation_euler.x += R(10) * ENV(t, s68, e68 + 0.1)
    # Hey!! 내 에어컨!! (구멍 아래) → 허니가 구멍을 내려다보며 '월요일.' → 팔짱
    s70, e70 = B57["T"]["e4n070"]
    dn = ENV(t, ts(B57, "e4n069") + 0.2, None, fade=0.2)
    HB.look_at(h, hole_pt, dn)
    HB.lean(h, dn, 10)
    HB.arms_crossed(h, ENV(t, s70 - 0.15, None, fade=0.25))
    # 아델: 엎드려 있다 일어난 자리 → 터짐에 펄쩍 → 그거 어디서 났어?!(에어컨 가리킴) → Hey!! 에 구멍 → 월요일. 에 허니
    jump = back(lin(t, 0.0, 0.3))
    ax = lerp(DOOR[0], A_STAND[0], jump)
    ay = lerp(1.12, A_STAND[1], jump)
    tr = face_dir(H_OUT[0] - ax, H_OUT[1] - ay + 0.25)
    S.place(a, ax, ay, tr, hop(t, 0.0, 0.35, 0.1))
    ac_pt = (H_OUT[0] + 0.02, H_OUT[1] + 0.12, 0.45)
    s67, e67 = B57["T"]["e4n067"]
    if t < 0.4:
        HB.adele_pose_flail(a, t, 1.0)
        S.expr(a, {"shock": 1.0})
    elif t < e67 + 0.25:
        S.expr(a, {"angry": 0.7, "shock": 0.4})
        HB.adele_pose_point(a, "l", ac_pt, back(lin(t, 0.4, 0.55)))
        HB.adele_flip(a, "r", 30, 10)
    elif t < ts(B57, "e4n069"):
        S.expr(a, {"deadpan": 0.6, "angry": 0.3})
        HB.adele_pose_hands_on_hips(a, ENV(t, e67 + 0.1, None))
        HB.look_at(a, (H_OUT[0], H_OUT[1], 0.55), 0.7)
    else:
        S.expr(a, {"wide": 0.8, "shock": 0.3} if t < s70 else {"wide": 0.4, "deadpan": 0.6})
        HB.look_at(a, hole_pt if t < s70 else (H_OUT[0], H_OUT[1], 0.6), 0.8)
        for s in ("l", "r"):
            HB.adele_flip(a, s, 40, 15)


def c57_cam(S, t):
    if t < ts(B57, "e4n068") - 0.05:
        return C57_CAM
    if t < ts(B57, "e4n069") - 0.05:
        return C57_HONEY
    if t < ts(B57, "e4n070") - 0.05:
        return C57_ADELE
    if t < te(B57, "e4n070") + 0.3:
        return C57_HONEY
    return C57_CAM


# ---------------------------------------------------------------- c58 아델 에어컨 포옹 → 허니 slow turn
B58 = beats([("L", "e4n071", 0.35),
             ("L", "e4n072", 0.15),
             ("L", "e4n073", 0.15),
             ("W", 0.3), ("Q", "big_laugh", BIG)])
C58_END = B58["end"] + 0.4
T58_TURN = te(B58, "e4n073") + 0.02
C58_CU = C((HX - 0.05, 0.05, 0.62), (HX + 0.12, 0.86, 0.5), 38)


H58_FACE = face_dir(-1.0, -0.55)     # 허니: 화면 왼쪽(카메라 쪽 3/4)으로 돌아섬 → 등의 에어컨이 화면 오른쪽
C58_TWO = C((HX + 0.3, -0.62, 0.52), (HX + 0.2, 0.92, 0.4), 30)
C58_H = C((HX - 0.42, -0.22, 0.52), (HX + 0.02, 0.8, 0.46), 34)


def c58_pose(S, t):
    a, h = S.adele, S.honey
    E = S.extra
    honey_base(S)
    E4.hall_set(S, hole=True, gap=0.35)
    # 허니: 팔짱 낀 채 돌아섬 (아델이 등의 에어컨을 와락)
    tr = lerp(H57_FACE, H58_FACE, ease(lin(t, 0.0, 0.35)))
    S.place(h, H_OUT[0], H_OUT[1], tr, 0)
    ac_backpack(S, wob=R(3) * math.sin(t * 6) * ENV(t, 0.3, None))
    HB.arms_crossed(h, 1.0)
    S.expr(h, {"deadpan": 1.0})
    from mathutils import Vector
    hm = HB.world_matrix(h.chest)
    acw = hm @ Vector((0, 0.3, 0.0))
    bx, by = -math.sin(H58_FACE), math.cos(H58_FACE)     # 허니 등 방향 (리그 +Y)
    bl = math.hypot(bx, by); bx, by = bx / bl, by / bl
    # 아델: 에어컨 끝에 매달려 와락 끌어안음 (볼을 비빔), 눈 감고 행복
    hug = back(lin(t, 0.05, 0.4))
    tgt = (acw.x + 0.2, acw.y - 0.06)
    a_pos = (lerp(A_STAND[0], tgt[0], hug), lerp(A_STAND[1], tgt[1], hug))
    S.place(a, a_pos[0], a_pos[1], lerp(face_dir(-1.0, -0.3), face_dir(-1.0, 0.12), hug), 0.02 * hop(t, 0.05, 0.35, 1.0))
    k = hug
    fl(S, 40 * (1 - k) + 25 * k, 40 * (1 - k) + 25 * k, fwd=80 * k, fwd_r=80 * k)
    S.adele_body(tilt=R(14) * k, roll=R(4) * math.sin(t * 2.5) * k)
    adele_head(S, pitch=-8 * k, roll=-18 * k * (0.6 + 0.4 * math.sin(t * 2)), yaw=-20 * k)
    S.expr(a, {"sleepy": 0.9, "smug": 0.4})
    a._force_blink = 0.8 * k
    s72, e72 = B58["T"]["e4n072"]
    if s72 - 0.05 < t < e72 + 0.25:     # 다른 애야. — 아델 눈 번쩍 (잠깐)
        a._force_blink = 0.0
        S.expr(a, {"wide": 0.6, "sleepy": 0.3})
    s73, e73 = B58["T"]["e4n073"]
    if t > s73 - 0.1:
        S.expr(a, {"sleepy": 1.0, "smug": 0.6})
        a._force_blink = 0.85
    # 허니 slow turn: 아델 쪽(등 뒤)으로 천천히 고개 — 버튼
    turn = ease(lin(t, T58_TURN, T58_TURN + 0.8))
    if turn > 0:
        HB.head(h, turn=78 * turn, up=-3 * turn)
    h._force_blink = 0.0 if t > T58_TURN else None


def c58_cam(S, t):
    if t < ts(B58, "e4n072") - 0.05:
        return C58_TWO
    if t < ts(B58, "e4n073") - 0.05:
        return C58_H
    if t < T58_TURN - 0.05:
        return C58_TWO
    k = ease(lin(t, T58_TURN, T58_TURN + 1.0))
    hx, hy, hz = HB.world_matrix(S.honey.head).translation
    c1 = C((hx + 0.2, hy - 0.66, hz + 0.04), (hx + 0.05, hy, hz - 0.03), 40)
    c0 = C58_TWO
    return C(vlerp(c0.loc, c1.loc, k), vlerp(c0.target, c1.target, k), lerp(c0.lens, c1.lens, k))


# ====================================================================== c59 범퍼 C: 월요일 아침, 우리 창만 겨울
B59 = beats([("W", 0.1), ("L", "e4n074", 0.0)])
C59_END = B59["end"] + 0.2
LARRY_STOOP = (EXT[0] + 0.22, -1.12, 1.08)


def c59_pose(S, t):
    honey_base(S)
    X = ext_set(S)
    l = S.larry
    E = S.extra
    S.show(X["winter"], EXT)
    # 창에서 눈발 (김 카드를 아래·앞으로)
    fog_cards(S, t, (EXT[0], -0.15, 5.3), (0.0, -1.0), amt=1.6, drop=0.9, length=1.4, spd=0.8)
    # 래리: 목도리 두르고 현관 층계참에서 덜덜, 위를 올려다봄
    S.place(l, LARRY_STOOP[0] + 0.004 * math.sin(t * 50), LARRY_STOOP[1], face_dir(-0.3, -1.0), LARRY_STOOP[2])
    S.L.larry_pose(l, "upright")
    S.show(E["scarf"], (0, 0, 0), parent=l.neck)
    l.arm_l.rotation_euler.x -= R(40); l.arm_r.rotation_euler.x -= R(40)
    l.arm_l.rotation_euler.z += R(35); l.arm_r.rotation_euler.z -= R(35)
    l.neck.rotation_euler.x -= R(12) * ease(lin(t, 0.0, 0.4))
    l.neck.rotation_euler.z += R(10) * math.sin(t * 2)
    s, e = B59["T"]["e4n074"]
    if not (s < t < e):
        S.talk_override(l, 0.35 * abs(math.sin(t * 45)))     # 이 딱딱


# ====================================================================== 태그 (월요일 아침, 얼어붙은 거실) c60~c61
LUMP = (-0.55, 1.62)                 # 소파 오른쪽 방석 위 서리 덩어리(허니)
NEST = (0.42, 1.28)                  # 안 녹는 각얼음 둥지
A_NEST = (0.3, 1.02)                 # 아델 둥지 앞
A_PECK = (-0.13, 1.42)               # 아델: 소파 팔걸이 옆, 덩어리를 콕
H_FLOOR = (-0.28, 1.02)              # 허니: 소파에서 내려와 바닥을 내리치는 자리
LHOLE = (0.38, 0.62)                 # 래리가 언 바닥을 깨고 나오는 굴 구멍
T60_WIDE = C((-0.05, -0.75, 0.78), (-0.1, 1.3, 0.42), 26)
T60_COUCH = C((0.12, 0.2, 0.75), (-0.35, 1.55, 0.58), 30)
T60_ADELE = C((0.12, 0.12, 0.5), (0.3, 1.05, 0.36), 32)


def frost_floor(S):
    """하얗게 얼어붙은 거실: 마루 위 반투명 서리판 (래리 구멍 자리는 뚫음)."""
    def make():
        import bpy, bmesh
        bm = bmesh.new()
        n, x0, x1, y0, y1 = 44, -2.55, 2.55, -2.45, 2.5
        vs = [[bm.verts.new((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, 0.0)) for j in range(n + 1)] for i in range(n + 1)]
        for i in range(n):
            for j in range(n):
                cx = x0 + (x1 - x0) * (i + 0.5) / n
                cy = y0 + (y1 - y0) * (j + 0.5) / n
                if (cx - LHOLE[0]) ** 2 + (cy - LHOLE[1]) ** 2 < 0.2 ** 2:
                    continue
                bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
        me = bpy.data.meshes.new("ep4_frost_floor")
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new("ep4_frost_floor", me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(_pm("ep4_frost_floor", (0.9, 0.95, 1.0), 0.18, alpha=0.62))
        return _reg(S, "frost_floor", ob)
    S.show(lazy(S, "frost_floor", make), (0, 0, 0.004))


def frozen_hole(S, p=0.0):
    """래리 굴: p=0 얼음판으로 덮임(금만) / 0..1 깨지며 조각 튐 / 1 검은 구멍 + 얼음 조각 둘레."""
    def make():
        import animals as A
        import set_apartment as SA
        dark = _pm("ep4_lhole_dark", (0.02, 0.015, 0.012), 0.9)
        ice = _pm("ep4_lhole_ice", (0.85, 0.93, 1.0), 0.1, trans=0.5, ior=1.31)
        root = A.empty("ep4_lhole")
        hole = SA.cyl("lhole_pit", 0.22, 0.004, (0, 0, 0.003), dark, 32, parent=root)
        cap = SA.cyl("lhole_cap", 0.22, 0.01, (0, 0, 0.008), ice, 32)
        shards = []
        rr = random.Random(8)
        for k in range(9):
            s = SA.box(f"lhole_shard{k}", (rr.uniform(0.07, 0.13), rr.uniform(0.05, 0.1), 0.015), (0, 0, 0), ice, 0.004, 1)
            shards.append(_reg(S, f"lhole_shard{k}", s))
        vel = [(rr.uniform(-1.4, 1.4), rr.uniform(-1.4, 0.8), rr.uniform(1.4, 2.6), rr.uniform(-8, 8)) for _ in shards]
        return dict(root=_reg(S, "lhole", root), cap=_reg(S, "lhole_cap", cap), shards=shards, vel=vel)
    F = lazy(S, "lhole", make)
    x, y = LHOLE
    if p <= 0:
        S.show(F["cap"], (x, y, 0.0))
        return
    S.show(F["root"], (x, y, 0.0))
    for k, sh in enumerate(F["shards"]):
        vx, vy, vz, rz = F["vel"][k]
        tt = cl(p) * 0.55
        z = vz * tt - 4.9 * tt * tt
        ang = k * 0.7
        rest = (x + 0.3 * math.cos(ang) + 0.06 * vx, y + 0.26 * math.sin(ang) + 0.04 * vy, 0.012)
        if p >= 1 or z < 0.012:
            S.show(sh, rest, (0, R(8), rz))
        else:
            S.show(sh, (x + vx * tt * 0.5, y + vy * tt * 0.5, z), (tt * 8, tt * 5, rz))


def tag_room(S, t):
    E4.apt(S, ac="none", hole="closed", heat=0.0, cold=1.0, frost=1.0, fridge="none", butter=0.15,
           therm=38 + 0.3 * math.sin(t * 9))
    frost_floor(S)
    E = S.extra
    # 창틀에 사르코의 에어컨, 다이얼 MAX (흰 MAX 스티커 + 손잡이)
    S.show(E["ac_sarko"]["root"], (AC_HOME[0], AC_HOME[1], AC_HOME[2] + 0.002 * math.sin(t * 60)), (0, 0, 0))
    E["ac_sarko"]["cord"].hide_render = True
    fog_cards(S, t, (AC_HOME[0], AC_HOME[1] - 0.4, AC_HOME[2] + 0.15), (0.0, -1.0), amt=0.6, drop=0.3, length=1.2)


def ice_nest(S, n=8):
    E = S.extra
    for i in range(n):
        ang = i * 2 * math.pi / 8 + 0.3
        S.show(E["ice"][i], (NEST[0] + 0.14 * math.cos(ang), NEST[1] + 0.12 * math.sin(ang), 0.036 + (0.04 if i % 3 == 0 else 0)),
               (0, 0, ang), scale=1.6)


def lump_prop(S):
    """담요 덮인 동그란 서리 덩어리 (허니가 안에 있음)."""
    def make():
        import animals as A
        bl = S.extra["blanket"]
        m_bl = bl.children[0].active_material if bl.children else _pm("ep4_blanket2", (0.45, 0.12, 0.1), 0.9)
        r = A.empty("ep4_lump")
        A.sphere("lump_body", 0.27, m_bl, (0, 0, 0.24), r, scale=(1.0, 0.95, 1.05))
        A.sphere("lump_frost", 0.285, S.extra["frost_m"], (0, 0, 0.27), r, scale=(1.0, 0.98, 0.92))
        A.sphere("lump_peek", 0.12, m_bl, (0.05, -0.21, 0.12), r, scale=(1.2, 0.5, 0.8))
        return _reg(S, "lump", r)
    return lazy(S, "lump", make)


def honey_cape(S, frost=False, lap=False):
    """담요: lap=True 면 흘러내려 무릎/허리에 (서리 낀 망토 무늬와 콧수염 고드름이 보이게), 아니면 몸통을 감쌈."""
    E = S.extra
    if lap:
        S.show(E["blanket"], (0, -0.07, -0.13), (0, 0, 0), parent=S.honey.hips, scale=(0.82, 0.5, 0.45))   # 무릎에 납작하게 (큰 공처럼 보이지 않게)
    else:
        S.show(E["blanket"], (0, -0.215, -0.11), (R(-90), 0, 0), parent=S.honey.chest, scale=(0.95, 0.53, 1.05))
    if frost:
        # 고드름이 송곳니처럼 보이지 않게 양 볼(콧수염 자리)로 벌려 단다
        S.show(E["honey_frost"], (0, 0.004, 0.006), parent=S.honey.head, scale=(2.3, 1.0, 1.25))


def shiver(S, rig, t, amt=1.0):
    rig.root.location.x += 0.003 * amt * math.sin(t * 47)


B60 = beats([("L", "e4n075", 0.15),
             ("L", "e4n111", 0.12), ("Q", "laugh", LAUGH_S),
             ("L", "e4n076", 0.4),
             ("L", "e4n077", 0.12), ("Q", "laugh", LAUGH_D),
             ("W", 0.1),
             ("L", "e4n112", 0.4),
             ("L", "e4n113", 0.12),
             ("L", "e4n114", 0.12), ("Q", "laugh", LAUGH_D),
             ("L", "e4n078", 0.5),
             ("W", 1.5),                                     # [의도된 정적 1.5초]
             ("L", "e4n079", 0.0), ("Q", "big_laugh", 3.0), ("Q", "applause", 2.6, 0.2)])
C60_END = B60["end"] + 0.5
T60_UNCOVER = te(B60, "e4n077") + 0.05          # 담요가 흘러내림
T60_HOP = te(B60, "e4n114") + 0.05              # 소파에서 바닥으로
TINGS = (T60_HOP + 0.42, ts(B60, "e4n078") + 0.75, te(B60, "e4n078") + 0.2)   # 세 번째 = 꽂힘
T60_PUSH = TINGS[2]


def honey_strike(S, t, h, tings, dg):
    """웅크려 언 바닥을 앞발로 내리침: 팅! (튕김) / 마지막은 꽂혀 안 빠짐."""
    E = S.extra
    HB.dig(h, dg, 0.13)
    h.neck.rotation_euler.x -= R(14) * dg
    stuck = t >= tings[-1]
    for k, tg in enumerate(tings):
        if tg - 0.4 < t < tg + 0.5 or (k == len(tings) - 1 and stuck):
            wind_up = ease(lin(t, tg - 0.3, tg - 0.04)) * (t < tg)
            last = k == len(tings) - 1
            rec = 0.0 if last else back(lin(t, tg, tg + 0.1)) * (1 - ease(lin(t, tg + 0.18, tg + 0.45)))
            HB.reach(h, "r", root_pt(h, (0.1, -0.34 + 0.03 * wind_up, 0.03 + 0.17 * wind_up + 0.06 * rec)),
                     pole=(0.5, 1.0, 0.0), amt=dg)
            h.hips.rotation_euler.x -= R(8) * rec
            h.root.location.z += 0.012 * rec
            if t > tg and not last:
                for j in range(3):
                    v = lin(t, tg, tg + 0.35)
                    hp = HB.world_matrix(h.hand_r).translation
                    S.show(E["ice"][j], (hp.x - 0.05 + 0.05 * j + 0.15 * v * (j - 1), hp.y - 0.1 * v,
                                         0.02 + 0.2 * math.sin(math.pi * v)), (v * 9, 0, j), scale=0.25)
            if last and stuck:
                # 꽂힌 발을 빼려고 당김 (몸만 들썩)
                tug = math.sin((t - tg) * 2 * math.pi * 1.4) * ease(lin(t, tg + 0.3, tg + 0.5))
                h.hips.rotation_euler.x += R(5) * tug
                h.root.location.z += 0.006 * abs(tug)
            break
    S.show(E["big_claws"]["root"], (0, -0.01, -0.035), (R(90), 0, 0), parent=h.hand_r)
    E4.claws_set(S, 1.0)


def c60_honey(S, t):
    h = S.honey
    E = S.extra
    turn_c = face_dir(0.55, -1.0)
    if t < T60_HOP:
        HB.sit_at(S, h, LUMP[0], LUMP[1], 0.47, turn_c, legs=80)
        HB.arms_crossed(h, 1.0)
        shiver(S, h, t, 0.4 + 0.6 * ENV(t, T60_UNCOVER, None))
        if t < T60_UNCOVER:
            lp = lump_prop(S)
            hp = h.root.location
            S.show(lp, (hp.x, hp.y + 0.02, hp.z - 0.02 + 0.006 * math.sin(t * 40)))
            h._force_blink = 1.0
        else:
            sl = ease(lin(t, T60_UNCOVER, T60_UNCOVER + 0.35))
            if sl < 1:
                lp = lump_prop(S)
                hp = h.root.location
                S.show(lp, (hp.x, hp.y + 0.02 - 0.05 * sl, hp.z - 0.02 - 0.32 * sl), scale=(1 + 0.15 * sl, 1 + 0.15 * sl, 1 - 0.5 * sl))
            honey_cape(S, frost=True, lap=True)
            # 쳐다보지 않고 정면(카메라 쪽) 고정, 아델이 고드름 말하면 눈만 슬쩍
            HB.look_at(h, (A_PECK[0], A_PECK[1], 0.45), ENV(t, ts(B60, "e4n113"), ts(B60, "e4n114") + 0.4) * 0.5)
        S.expr(h, {"deadpan": 1.0, "sleepy": 0.1})
    else:
        # 소파에서 미끄러져 내려와 → 웅크려 바닥 내리침
        u = ease(lin(t, T60_HOP, T60_HOP + 0.32))
        x = lerp(LUMP[0] + 0.05, H_FLOOR[0], u)
        y = lerp(LUMP[1] - 0.12, H_FLOOR[1], u)
        S.place(h, x, y, lerp(turn_c, face_dir(0.25, -1.0), u), 0.47 * (1 - u) + 0.06 * math.sin(math.pi * u))
        dg = ENV(t, T60_HOP + 0.1, None, fade=0.25)
        honey_strike(S, t, h, TINGS, dg)
        honey_cape(S, frost=True, lap=True)
        S.expr(h, {"deadpan": 1.0})
        shiver(S, h, t, 0.6 if t < T60_PUSH else 1.0)
        if t > T60_PUSH + 0.3:
            # 정적: 고개를 들어 정면(카메라)으로 — 말없이
            k = ease(lin(t, T60_PUSH + 0.4, T60_PUSH + 0.9))
            h.neck.rotation_euler.x += R(30) * k
            h._force_blink = 1.0 if T60_PUSH + 1.1 < t < T60_PUSH + 1.22 else 0.0
    # 콧수염 고드름 하나가 딸깍 떨어진다 (정적 중)
    t_drop = T60_PUSH + 0.75
    if t > T60_UNCOVER:
        ic = lazy(S, "drop_icicle", lambda: _drop_icicle(S))
        if t < t_drop:
            S.show(ic, (0.03, -0.15, -0.035), (R(180), 0, 0), parent=h.head)
        elif t < t_drop + 0.45:
            from mathutils import Vector
            p0 = HB.world_matrix(h.head) @ Vector((0.03, -0.15, -0.035))
            v = t - t_drop
            S.show(ic, (p0.x, p0.y - 0.05 * v, max(0.01, p0.z - 4.9 * v * v)), (R(180) + v * 10, 0, 0))
        else:
            from mathutils import Vector
            p0 = HB.world_matrix(h.head) @ Vector((0.03, -0.15, -0.035))
            S.show(ic, (p0.x + 0.02, p0.y - 0.04, 0.008), (R(90), 0, R(20)))


def _drop_icicle(S):
    import animals as A
    ice2 = _pm("ep4_icicle_drop", (0.88, 0.95, 1.0), 0.15, trans=0.8, ior=1.31)
    o = A.cone("ep4_drop_icicle", 0.004, 0.0005, 0.04, ice2, (0, 0, 0))
    return _reg(S, "drop_icicle", o)


def c60_pose(S, t):
    a, h = S.adele, S.honey
    E = S.extra
    honey_base(S)
    tag_room(S, t)
    frozen_hole(S, 0.0)
    ice_nest(S, 7 if t < 0.3 else 8)
    c60_honey(S, t)
    # 아델 ----------------------------------------------------------------
    s75, e75 = B60["T"]["e4n075"]
    s111, e111 = B60["T"]["e4n111"]
    s76, e76 = B60["T"]["e4n076"]
    h_head = (LUMP[0], LUMP[1], 0.85)
    if t < e111 + 0.15:
        # 마지막 각얼음 탁 → 안 녹는다! → 하아— 입김 + 날개 펴고 빙글
        S.place(a, A_NEST[0], A_NEST[1], face_dir(0.1, -1.0), 0)
        if t < 0.3:
            u = ease(lin(t, 0.0, 0.25))
            S.adele_body(tilt=R(35) * u)
            wings(S, 20, 20, fwd=0, fwd_r=60)
            S.show(E["ice"][7], (0.0, -0.03, -0.2), (R(20), 0, 0), parent=a.flip_r, scale=1.6)
        k = back(lin(t, 0.3, 0.5))
        S.expr(a, {"wide": 0.7, "smug": 0.3})
        if t < s111:
            fl(S, 60 + 30 * math.sin(t * 20) * k, 60 - 30 * math.sin(t * 20) * k)
            S.adele_body(lift=hop(t, 0.5, 0.25, 0.05) + hop(t, 0.85, 0.25, 0.05))
            HB.look_at(a, (NEST[0], NEST[1], 0.0), 0.6)
        else:
            spin = ease(lin(t, s111 + 0.85, s111 + 1.65))
            S.place(a, A_NEST[0], A_NEST[1], face_dir(0.1, -1.0) + 2 * math.pi * spin, 0)
            fl(S, 95, 95, fwd=0)
            adele_head(S, pitch=-25 * ENV(t, s111, s111 + 0.8))
            S.expr(a, {"wide": 0.8, "smug": 0.6})
            # 하아— 입김 (부리 앞에서 위·앞으로)
            from mathutils import Vector
            bm = HB.world_matrix(a.head) @ Vector((0, -0.12, -0.02))
            fog_cards(S, t - s111, (bm.x, bm.y - 0.05, bm.z), (0.0, -1.0), amt=0.35 * ENV(t, s111, s111 + 1.0, fade=0.1, fade_out=0.3),
                      drop=-0.15, length=0.4, spd=1.6)
    elif t < s76 + 0.3:
        # 소파 쪽으로 뒤뚱 → 덩어리 콕
        HB.adele_walk(S, a, A_NEST, A_PECK, e111 + 0.15, s76 + 0.25, t, turn_to=face_dir(-1.0, 0.25),
                      turn_from=face_dir(0.1, -1.0))
        S.expr(a, {"smug": 0.4, "wide": 0.3})
    else:
        S.place(a, A_PECK[0], A_PECK[1], face_dir(-1.0, 0.25), 0)
        S.expr(a, {"wide": 0.4, "smug": 0.3})
        HB.look_at(a, h_head, 0.6)
        pecks = (s76 + 0.55, s76 + 0.85)
        pk = sum(back(lin(t, p, p + 0.08)) * (1 - ease(lin(t, p + 0.1, p + 0.22))) for p in pecks)
        S.adele_body(tilt=R(22) * pk)
        if t > T60_UNCOVER - 0.1:
            # 나야 → 움찔 / 고드름 달렸는데? 가리킴 / 춥지? 춥다고 해 봐 — 허리에 손, 기울여 놀림
            s113, e113 = B60["T"]["e4n113"]
            s78, e78 = B60["T"]["e4n078"]
            jump = back(lin(t, T60_UNCOVER - 0.4, T60_UNCOVER - 0.2)) * (1 - ease(lin(t, T60_UNCOVER, T60_UNCOVER + 0.3)))
            S.adele_body(lift=0.04 * jump)
            S.expr(a, {"shock": 0.8 * jump, "smug": 0.6})
            hp = HB.world_matrix(h.head).translation
            if s113 - 0.1 < t < e113 + 0.25:
                HB.adele_pose_point(a, "r", (hp.x, hp.y - 0.15, hp.z - 0.05), ENV(t, s113 - 0.1, e113 + 0.25, fade=0.15))
                S.expr(a, {"smug": 0.7, "wide": 0.3})
            if t > T60_HOP:
                HB.look_at(a, (hp.x, hp.y, hp.z - 0.1), 0.7)
            if t > s78 - 0.3:
                k = ease(lin(t, s78 - 0.3, s78 + 0.1))
                HB.adele_pose_hands_on_hips(a, k)
                S.adele_body(tilt=R(14) * k, roll=R(8) * k)
                adele_head(S, roll=12 * k, yaw=-10 * k)
                S.expr(a, {"smug": 1.0})


def c60_cam(S, t):
    s76 = ts(B60, "e4n076")
    if t < s76 - 0.1:
        return T60_ADELE if t > ts(B60, "e4n111") - 0.05 else T60_WIDE
    if t < T60_HOP:
        for lid in ("e4n112", "e4n114"):
            s, e = B60["T"][lid]
            if s - 0.05 <= t < e + 0.2:
                hx, hy, hz = HB.world_matrix(S.honey.head).translation
                return C((hx + 0.18, hy - 0.72, hz + 0.02), (hx, hy, hz - 0.06), 40)
        s, e = B60["T"]["e4n113"]
        if s - 0.05 <= t < e + 0.1:
            ax, ay, az = HB.world_matrix(S.adele.head).translation
            return C((ax - 0.42, ay - 0.62, az + 0.02), (ax - 0.05, ay, az - 0.08), 36)
        return T60_COUCH
    if t < T60_PUSH:
        return T60_WIDE
    # 허니 CU 푸시인 (정적 1.5초 → 상관있어)
    from mathutils import Vector
    k = ease(lin(t, T60_PUSH, T60_PUSH + 2.6))
    hx, hy, hz = HB.world_matrix(S.honey.head).translation
    return C((hx + 0.15 - 0.05 * k, hy - 0.95 + 0.4 * k, hz + 0.06), (hx, hy, hz - 0.03), 36 + 14 * k)


# ---------------------------------------------------------------- c61 래리 혹한 특가 → ……그럼 화요일. (정지)
B61 = beats([("L", "e4n080", 0.3), ("Q", "applause", 2.2), ("Q", "whoo", 1.2, 0.1),
             ("L", "e4n081", 0.6), ("Q", "laugh", LAUGH_D),
             ("L", "e4n115", 0.5),
             ("L", "e4n116", 0.1),
             ("L", "e4n117", 0.12), ("Q", "laugh", LAUGH_D),
             ("L", "e4n082", 0.5),
             ("L", "e4n083", 0.12), ("Q", "laugh", LAUGH_S),
             ("L", "e4n084", 0.4),
             ("L", "e4n085", 0.12),
             ("L", "e4n086", 0.1), ("Q", "laugh", LAUGH_S),
             ("W", 0.35),
             ("L", "e4n087", 0.0), ("Q", "big_laugh", 3.2), ("Q", "applause", 3.0, 0.15)])
T_FREEZE = te(B61, "e4n087") + 0.05
C61_END = T_FREEZE + 1.3
T61_GRAB = ts(B61, "e4n081") - 0.45            # 발톱 뽑자마자 히터 낚아챔
H61 = (0.0, 0.85)                               # 허니: 히터 안고 서는 자리
A61 = (-0.42, 1.25)
C61_WIDE = C((0.02, -0.72, 0.62), (0.0, 0.95, 0.32), 26)
C61_LARRY = C((0.08, 0.02, 0.42), (0.38, 0.64, 0.3), 32)
C61_HONEY = C((0.3, -0.28, 0.68), (0.0, 0.85, 0.5), 34)
C61_ADELE = C((-0.25, 0.48, 0.56), (-0.42, 1.25, 0.42), 32)


def c61_pose(S, t):
    l, a, h = S.larry, S.adele, S.honey
    E = S.extra
    honey_base(S)
    tf = min(t, T_FREEZE)
    tag_room(S, tf)
    ice_nest(S, 8)
    frozen_hole(S, lin(tf, 0.0, 0.45) if tf < 0.45 else 1.0)
    # 래리: 굴에서 쑥 — 목도리 + 히터
    r = back(lin(tf, 0.05, 0.5))
    l_turn = face_dir(-0.2, -1.0)
    s82, e82 = B61["T"]["e4n082"]
    s84 = ts(B61, "e4n084")
    l_turn = lerp(l_turn, face_dir(-1.0, 0.2), ease(lin(tf, T61_GRAB, T61_GRAB + 0.3)) * (1 - ease(lin(tf, ts(B61, "e4n115") - 0.2, ts(B61, "e4n115")))))
    l_turn = lerp(l_turn, face_dir(-1.0, 0.9), ease(lin(tf, s82, s82 + 0.3)) * (1 - ease(lin(tf, e82 + 0.2, e82 + 0.4))))
    l_turn = lerp(l_turn, face_dir(-1.0, 0.25), ease(lin(tf, s84 + 1.4, s84 + 1.7)))
    S.place(l, LHOLE[0], LHOLE[1], l_turn, lerp(-0.75, -0.18, r))
    S.L.larry_pose(l, "upright")
    S.show(E["scarf"], (0, 0, 0), parent=l.neck)
    if tf < T61_GRAB + 0.15:
        S.show(E["heater"], (0.0, -0.17, 0.28), (0, 0, 0), parent=l.root, scale=0.8)
        k = back(lin(tf, 0.4, 0.7))
        l.arm_l.rotation_euler.x -= R(35) * k
        l.arm_r.rotation_euler.x -= R(35) * k
    else:
        k = 1 - ease(lin(tf, T61_GRAB + 0.2, T61_GRAB + 0.6))
        l.arm_l.rotation_euler.x -= R(35) * k
        l.arm_r.rotation_euler.x -= R(35) * k
        s115, e115 = B61["T"]["e4n115"]
        if s115 - 0.1 < tf < e115 + 0.2:       # 할부 돼요! — 손 번쩍
            kk = ENV(tf, s115 - 0.1, e115 + 0.2, fade=0.1)
            l.arm_r.rotation_euler.x -= R(110) * kk
    if tf > s84 - 0.1:
        # 사르코 목소리에 래리 발밑을 내려다봄
        l.neck.rotation_euler.x += R(30) * ENV(tf, s84 - 0.1, s84 + 1.3, fade=0.15)
    # 허니: 꽂힌 발톱 → 래리 등장 보고 쑥 뽑아 → 히터 낚아채 → 꼭 끌어안고 볼 비빔
    from mathutils import Vector
    if tf < T61_GRAB:
        S.place(h, H_FLOOR[0], H_FLOOR[1], face_dir(0.25, -1.0), 0)
        honey_strike(S, max(tf, TINGS[2] + 0.6) + 10.0, h, (TINGS[2] - 20, TINGS[2] - 15, -1.0), 1.0)
        HB.look_at(h, (LHOLE[0], LHOLE[1], 0.35), ENV(tf, 0.35, None) * 0.7)
        yank = back(lin(tf, T61_GRAB - 0.25, T61_GRAB))
        h.root.location.z += 0.04 * yank
    else:
        tH = face_dir(LHOLE[0] - H61[0], LHOLE[1] - H61[1])
        u = ease(lin(tf, T61_GRAB, T61_GRAB + 0.3))
        S.place(h, lerp(H_FLOOR[0], H61[0], u), lerp(H_FLOOR[1], H61[1], u), lerp(face_dir(0.25, -1.0), tH, u), 0.04 * hop(tf, T61_GRAB, 0.3, 1.0))
        hug = ease(lin(tf, T61_GRAB + 0.25, T61_GRAB + 0.55))
        if hug < 1:
            hm = HB.world_matrix(E["heater"]) if tf < T61_GRAB + 0.15 else None
            g = 1 - hug
            if hm is not None:
                for s_, dx in (("l", -0.115), ("r", 0.115)):
                    HB.reach(h, s_, hips_pt(h, hm @ Vector((dx, 0.0, 0.13))), pole=(0.8, 0.5, -0.4), amt=g)
        if tf > T61_GRAB + 0.15:
            h.root.rotation_euler.z = lerp(tH, face_dir(0.2, -1.0), ease(lin(tf, T61_GRAB + 0.3, T61_GRAB + 0.8)))
            sway = R(4) * math.sin(tf * 2.2) * ease(lin(tf, T61_GRAB + 0.6, T61_GRAB + 1.0))
            squeeze = ENV(tf, ts(B61, "e4n087") - 0.5, None, fade=0.2)
            S.show(E["heater"], (0.0, -0.2 + 0.02 * squeeze, -0.2), (0, 0, sway), parent=h.chest, scale=0.8)
            HB.reach(h, "l", (0.03, -0.24 + 0.02 * squeeze, 0.2), pole=(1.0, 0.3, -0.4), amt=hug)
            HB.reach(h, "r", (-0.03, -0.23 + 0.02 * squeeze, 0.24), pole=(1.0, 0.3, -0.4), amt=hug)
            h.root.rotation_euler.y += sway * 0.6
            fin = ease(lin(tf, ts(B61, "e4n087") - 0.5, ts(B61, "e4n087") - 0.1))
            HB.head(h, turn=lerp(-8, 6, fin), up=lerp(-8, 3, fin), roll=lerp(-10 * ease(lin(tf, T61_GRAB + 0.6, T61_GRAB + 1.0)), 0, fin))
        S.show(E["big_claws"]["root"], (0, -0.01, -0.035), (R(90), 0, 0), parent=h.hand_r)
        E4.claws_set(S, 1.0)
    honey_cape(S, frost=True, lap=True)
    S.expr(h, {"deadpan": 1.0} if tf < T61_GRAB + 0.6 else {"sleepy": 0.55, "smug": 0.35})
    s85, e85 = B61["T"]["e4n085"]
    if s85 - 0.1 < tf < e85 + 0.1:
        S.expr(h, {"deadpan": 1.0})
    # 아델: 래리 등장에 홱(퍼덕) → 할부는 누가 내?(서서, 허니에게) → 그거 어디서 났어?(래리 가리킴) → 허리에 손 → Hey!! 구멍
    S.place(a, A61[0], A61[1], face_dir(LHOLE[0] - A61[0], LHOLE[1] - A61[1] - 0.3), 0)
    larry_head = (LHOLE[0], LHOLE[1], 0.32)
    HB.look_at(a, larry_head, 0.8)
    s116, e116 = B61["T"]["e4n116"]
    if tf < 1.0:
        k = back(lin(tf, 0.15, 0.35))
        HB.adele_pose_flail(a, tf, 0.8 * k)
        S.expr(a, {"shock": 0.9 * k})
    elif tf < s82 - 0.2:
        S.expr(a, {"deadpan": 0.6, "angry": 0.3})
        HB.adele_pose_arms_crossed(a, ENV(tf, 1.0, s82 - 0.2))
        if s116 - 0.2 < tf:
            HB.look_at(a, (H61[0], H61[1], 0.5), ENV(tf, s116 - 0.2, s82 - 0.2, fade=0.15))
    elif tf < e82 + 0.5:
        S.expr(a, {"angry": 0.5, "wide": 0.4})
        HB.adele_pose_point(a, "r", larry_head, ENV(tf, s82 - 0.2, e82 + 0.5, fade=0.15))
    else:
        HB.adele_pose_hands_on_hips(a, ENV(tf, e82 + 0.3, None))
        S.expr(a, {"deadpan": 0.6, "angry": 0.3})
    if tf > s84 - 0.1:
        dn = ENV(tf, s84 - 0.1, ts(B61, "e4n087") - 0.4, fade=0.15, fade_out=0.25)
        HB.look_at(a, (LHOLE[0], LHOLE[1], -0.3), dn)
        S.expr(a, {"wide": 0.8})
    if tf > ts(B61, "e4n087") - 0.4:
        # 아델과 래리가 허니를 본다
        hp = HB.world_matrix(h.head).translation
        HB.look_at(a, hp, ease(lin(tf, ts(B61, "e4n087") - 0.4, ts(B61, "e4n087") - 0.1)))
        S.expr(a, {"deadpan": 0.7, "wide": 0.3})
    if t >= T_FREEZE:
        for r_ in (a, h):
            r_._force_blink = 0.0
        S.talk_override(l, 0.0)


def c61_cam(S, t):
    tf = min(t, T_FREEZE)
    if tf < ts(B61, "e4n081") - 0.05:
        return C61_WIDE
    if tf < ts(B61, "e4n115") - 0.05:
        return C61_HONEY
    if tf < ts(B61, "e4n116") - 0.05:
        return C61_LARRY
    if tf < ts(B61, "e4n117") - 0.05:
        return C61_ADELE
    if tf < ts(B61, "e4n082") - 0.05:
        return C61_HONEY
    if tf < ts(B61, "e4n083") - 0.05:
        return C61_ADELE                       # 그거 어디서 났어? (아델)
    if tf < ts(B61, "e4n084") - 0.05:
        return C61_LARRY                       # 밑에 있었어. (래리)
    if tf < ts(B61, "e4n085") - 0.05:
        return C61_WIDE
    if tf < ts(B61, "e4n086") - 0.05:
        return C61_HONEY
    if tf < te(B61, "e4n086") + 0.15:
        return C61_WIDE
    return C61_HONEY


# ====================================================================== 컷 리스트
def _cut(id, end, pose, cam, B, **kw):
    return Cut(id, round(end, 2), pose, cam, lines=B["lines"], cues=B["cues"], **kw)


CUTS = [
    _cut("c50", C50_END, c50_pose, c50_cam, B50,
         sfx=[(0.15, "ac_hum", C50_END - 0.15)], music=[(0.0, "bumper")],
         note="범퍼 A: 한낮 브라운스톤, 창마다 선풍기, 지하 창 사르코 에어컨 찬바람 / 아~ 시원하다."),
    _cut("c51", C51_END, c51_pose, c51_cam, B51,
         sfx=[(0.0, "freezer_hum", C51_END)] + [(s, "peck") for s in C51_HITS],
         note="냉장고 안: 꿀단지 안은 아델, 나사 틱틱틱 / 아! 아! ……냉장고도 녹아! 뼈가 빠져!"),
    _cut("c52", C52_END, c52_pose, c52_cam, B52,
         sfx=[(0.0, "metal_slide", 0.3), (0.25, "thud"), (T52_PULL, "whoosh", 0.4), (T52_PULL + 0.1, "scrub", 0.3)],
         note="뒤판 빠지고 흙투성이 허니 / 뒤로 들어오지 마! 앞문은 뻔하잖아. 꿀 내놔. 협상을 해야지! 협상. 꿀 내놔."),
    _cut("c53", C53_END, c53_pose, C53_CAM, B53,
         sfx=[(0.0, "ac_die"), (T53_OPEN, "creak"), (T53_DOWN, "scrub", C53_END - T53_DOWN)],
         note="암흑 속 눈테 / 누가 죽였어 / 화씨 / 래리 플러그 5달러 / 꽂는 건 10달러 / 지하가 밑이야 / 더 밑으로"),
    _cut("c54", C54_END, c54_pose, EXT_STOOP, B54, music=[(0.0, "bumper")],
         note="범퍼 B: 현관 계단, 건물 안에서 '비켜어! 펭귄 내려간다아아—' (다음 컷 난간 활강으로 이어짐)"),
    _cut("c55", C55_END, c55_pose, c55_cam, B55,
         sfx=[(0.0, "slide_down"), (T55_HIT, "thud"), (T55_HIT + 0.02, "door_slam"), (1.6, "ac_hum", 1.6),
              (T55_PUSH, "metal_slide", 0.3), (T55_BOUNCE, "peck"), (T55_BOUNCE + 0.18, "peck")],
         note="난간 활강 → 관리인 문 쾅 → 남극 / 에어컨 소리 / 내 목소리야 / 성의 표시 → 딱딱 / 목요일 / 다음 주 목요일"),
    _cut("c56", C56_END, c56_pose, C56_CAM, B56,
         sfx=[(0.0, "dryer_tumble", 1.8), (T56_CRASH, "bricks"), (T56_CRASH + 0.05, "wood_crack"), (T56_CRASH + 0.1, "ac_die")],
         note="바닥 진동이 아델 밑을 지나 문 아래로 / 뭐야, 바닥이… 으악! 오소리!! → 쾅 와장창"),
    _cut("c57", C57_END, c57_pose, c57_cam, B57,
         sfx=[(0.0, "bricks"), (0.02, "wood_crack"), (0.05, "squawk"), (0.08, "flap")],
         note="바닥 터지고 허니 + 등에 사르코 에어컨 / 그거 어디서 났어?! 밑에 있었어. Hey!! 내 에어컨!! 월요일."),
    _cut("c58", C58_END, c58_pose, c58_cam, B58,
         note="아델 에어컨 와락 '자기야… 돌아왔구나.' / 다른 애야. / ……상관없어. → 허니 slow turn"),
    _cut("c59", C59_END, c59_pose, EXT_MORN, B59, music=[(0.0, "bumper")],
         note="범퍼 C: 월요일 아침, 우리 창만 고드름·눈발, 목도리 래리 '……이 집만 겨울이야?'"),
    _cut("c60", C60_END, c60_pose, c60_cam, B60,
         sfx=[(0.0, "ac_hum", C60_END), (0.25, "pebble_clatter", 0.4), (T60_HOP + 0.05, "whoosh", 0.3)] +
             [(tg, "lock_click") for tg in TINGS] + [(tg + 0.01, "peck") for tg in TINGS] +
             [(T60_PUSH + 0.78, "lock_click")],
         note="태그: 얼어붙은 거실 / 내 돌이 안 울어 / 용 됐어 / 이것도 내 돌이야? 나야. / 안 추워 / 장식이야 / 팅 팅 꽂힘 / 정적 1.5 / 상관있어"),
    _cut("c61", C61_END, c61_pose, c61_cam, B61,
         sfx=[(0.0, "ac_hum", T_FREEZE), (0.05, "wood_crack"), (0.1, "pebble_clatter", 0.5), (T61_GRAB - 0.25, "lock_click"),
              (T61_GRAB, "whoosh", 0.3)],
         music=[(T_FREEZE - 0.05, "tag_outro")],
         note="래리 혹한 특가 → 허니 히터 포옹 '……자기야.' / 할부 / 너 / 밑에 있었어 / 내 히터 / 월요일 / 오늘이 월요일 / 그럼 화요일. 정지"),
]
