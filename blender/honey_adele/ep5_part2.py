"""5화 2부 — 새 대본(series/ep5.md) 대본 컷 14~28: 범퍼1 · 2막(빨래방) · 범퍼2 · 클라이맥스(침입 생중계) · 결말(깨알) · 태그(노크).
컷 id c50 ~ c67.  ep5_cuts.py 끝의 훅이 이 모듈의 CUTS 를 1부 뒤에 붙인다.

★ 페이싱: 컷마다 비트 리스트(대사 id / 관객 큐)를 Seq 로 펼쳐서 대사 시작 시각을 자동으로 만든다.
  대사 사이 G=0.1초, 웃음 뒤 0.7초(LAUGH) / 1.0초(BIG) / 0.9초(APPLAUSE·WHOO) / 0.6초(OOH) / 0.7초(AWW).
  포즈/카메라 함수는 Q.s('e5n046') (컷 안 시작초), Q.e(...) (끝) 에 묶여 있어서 음성 길이가 바뀌어도 따라간다.
세트/소품은 ep5_cuts.setup → ep5_assets.build_all. 이 파일에서만 쓰는 것(브라운스톤 외경, 사르코 지하 소파,
팝콘, 땀방울, 반짝임, 흙 부스러기, 볼 불룩, 건조기/세탁기 앞판 구멍)은 첫 사용 때 _kit(S) 가 만든다.
"""
import math
import random
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, hop, wobble, LineClock, mouth
import honey_biped as HB

R = math.radians
PI = math.pi
EP = 5
LINES = "/home/user/dejalal/build/ep5/lines.json"
CLOCK = LineClock(EP, LINES)


def _X():
    import ep5_assets as X
    return X


def _P1():
    """1부(ep5_cuts) 모듈 — 지연 import (ep5_cuts 가 끝에서 이 파일을 import 하므로)."""
    import ep5_cuts as C
    return C


def key_light(S, amt=1.0):
    """1부의 관객석 정면 소프트박스(ep5_key)를 이 컷 조명 모드에 맞춤 (없으면 무시)."""
    f = getattr(_P1(), "key_light", None)
    if f is not None:
        f(S, amt)
    else:
        o = S.extra.get("ep5_key")
        if o is not None:
            o.data.energy = amt * (90.0 if S.light_mode == "night" else 240.0)


def larry_arm(L, side, fwd=0.0, out=0.0):
    f = getattr(_P1(), "larry_arm", None)
    if f is not None:
        return f(L, side, fwd, out)
    arm = getattr(L, f"arm_{side}", None)
    if arm is not None:
        arm.rotation_euler.x += R(-fwd)


def rent_sign(S):
    return S.extra.get("rent_sign_ko") or S.extra["rent_sign"]


# ================================================================ 타이밍 (대사를 줄줄이 붙인다)
G = 0.1
PAUSE = dict(laugh=0.6, big_laugh=0.85, applause=0.8, whoo=0.8, ooh=0.55, aww=0.65)
CUE_LEN = dict(laugh=2.0, big_laugh=2.8, applause=2.6, whoo=2.0, ooh=1.6, aww=1.8)


class Seq:
    """items: 'e5nNNN' (대사, 앞 대사 끝 + G 에 시작) | ('gap', s) 다음 대사 간격 | ('at', s) 다음 대사 절대 시각
    | 'laugh' / 'big_laugh' / ... (앞 대사 끝에 큐, 다음 간격 = PAUSE) | ('cue', kind, len) | ('mark', name).
    prev_end: 앞 컷에서 넘어온 대사의 끝 (컷 로컬, 프리랩)."""

    def __init__(self, items, lead=0.12, tail=None, prev_end=None, end=None):
        self.lines, self.cues, self.T, self.M = [], [], {}, {}
        t_end = prev_end
        gap = None
        last_cue = False
        at = None
        for it in items:
            if isinstance(it, str) and it.startswith("e5n"):
                d = CLOCK.dur(it)
                if at is not None:
                    st = at
                elif t_end is None:
                    st = lead
                else:
                    st = t_end + (G if gap is None else gap)
                self.lines.append((it, round(st, 3)))
                self.T[it] = (st, st + d)
                t_end = st + d
                gap, at, last_cue = None, None, False
            elif isinstance(it, str):
                self.cues.append((round(t_end - 0.12, 3), it, CUE_LEN[it]))
                gap = max(gap or 0.0, PAUSE[it])
                last_cue = True
            elif it[0] == "gap":
                gap = it[1]
            elif it[0] == "at":
                at = it[1]
            elif it[0] == "cue":
                self.cues.append((round(t_end - 0.12, 3), it[1], it[2]))
                gap = max(gap or 0.0, PAUSE.get(it[1], 0.7))
                last_cue = True
            elif it[0] == "mark":
                self.M[it[1]] = t_end
        self.last_end = t_end
        if end is not None:
            self.dur = end
        else:
            self.dur = t_end + (tail if tail is not None else (0.35 if last_cue else 0.3))
        self.dur = round(self.dur * 24) / 24.0
        self.carry = (gap or 0.0) if last_cue else None

    def s(self, lid):
        return self.T[lid][0]

    def e(self, lid):
        return self.T[lid][1]


# 컷별 비트 (대본 순서 그대로)
Q50 = Seq([("at", 0.4), "e5n045"], end=1.5)                                    # 범퍼 1 (프리랩 주인)
Q51 = Seq(["e5n046", "e5n047", "laugh", "e5n048", "e5n049"], prev_end=Q50.last_end - Q50.dur)
Q52 = Seq(["e5n050", "big_laugh", "e5n051", "laugh"], lead=0.12)
Q53 = Seq(["e5n052", "e5n053", "laugh", "e5n054", "e5n055", "laugh", "e5n056", "e5n057", "laugh"], lead=0.25)
Q54 = Seq(["e5n058", "e5n059", "e5n060", "e5n061", "e5n062", "laugh"], lead=0.3)
Q55 = Seq(["e5n063", "e5n064", "laugh", ("gap", 0.75), "e5n065", "e5n066", "big_laugh"], lead=0.25, tail=0.45)
Q56 = Seq([("at", 0.35), "e5n067"], end=1.5)                                    # 범퍼 2 (프리랩 아델)
Q57 = Seq(["e5n068", "laugh"], prev_end=Q56.last_end - Q56.dur, tail=0.35)
Q58 = Seq(["e5n069", "applause", "whoo", "e5n070", "e5n071", "e5n072", "e5n073", "laugh"], lead=0.6)
Q59 = Seq(["e5n074", "e5n075", "laugh"], lead=0.25)
Q60 = Seq(["e5n076", "ooh", "e5n077", "big_laugh", ("gap", 0.9), "e5n078", "laugh"], lead=0.65)
Q61 = Seq(["e5n079", ("gap", 0.45), "e5n080", "e5n081"], lead=0.3)
Q62 = Seq(["e5n082", "e5n083", "e5n084", "e5n085", "laugh"], lead=0.3)
Q63 = Seq(["e5n086", "e5n087", ("gap", 0.3), "e5n088", "e5n089", "aww", ("gap", 0.45), "e5n090", "laugh"], lead=0.25, tail=0.5)
Q64 = Seq(["e5n091", "laugh", ("gap", 0.95), "e5n092", "ooh", ("gap", 0.75), "e5n093", "big_laugh"], lead=0.25)
Q65 = Seq(["e5n094", "e5n095", "e5n096", "laugh"], lead=0.45)
Q66 = Seq(["e5n097", "e5n098", ("gap", 0.25), "e5n099", "e5n100", ("cue", "big_laugh", 3.2), ("cue", "applause", 3.2)],
          lead=0.3, tail=1.55)


def prelap_mouth(S, rig, speaker, lid, start_local, t):
    """앞 컷에서 시작한 대사(프리랩)의 입 모양을 이 컷에서도 이어서 움직인다."""
    class _C:
        lines = [(lid, start_local)]
    S.talk_override(rig, mouth(CLOCK, _C, speaker, t))


# ================================================================ 작은 소품 / 세트 추가 (지연 생성)
BX = -60.0            # 브라운스톤 외경 세트 원점 x
BASE = (120.0, 0.0, 0.0)   # 사르코 지하 거실 (구멍 내려다보기 전용 미니 세트, 천장 구멍 테두리 포함)
CEIL_Z = 1.7
DIG = (0.45, 0.35)    # 아파트 마루 구멍 (ep5_assets.DIG)
SIGN = (DIG[0] + 0.17, DIG[1] - 0.17)   # 1부 c13 에서 래리가 꽂은 팻말 자리 (ep5_cuts.SIGN13)


def _kit(S):
    k = S.extra.get("p2kit")
    if k is not None:
        return k
    import bpy
    import animals as A
    X = _X()
    k = {}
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
    # 땀방울 5개
    sweat_m = X.pm("p2_sweat", (0.75, 0.88, 1.0), rough=0.03, trans=0.85, coat=1.0)
    k["sweat"] = []
    for i in range(5):
        d = A.sphere(f"p2_sweat{i}", 1.0, sweat_m, (0, 0, 0), None, (0.008, 0.008, 0.012), seg=12)
        d["s0"] = tuple(d.scale)
        k["sweat"].append(X.register(S, f"p2_sweat{i}", d))
    # 흙 부스러기 12개
    dirt = S.extra.get("_dirt_mat") or X.SA.mat_dirt("p2_dirt")
    k["crumbs"] = []
    rnd = random.Random(12)
    for i in range(12):
        r = rnd.uniform(0.007, 0.014)
        c = A.sphere(f"p2_crumb{i}", 1.0, dirt, (0, 0, 0), None, (r, r * 0.9, r * 0.8), seg=8)
        k["crumbs"].append(X.register(S, f"p2_crumb{i}", c))
    # 팝콘 (쓰레기통 뚜껑 쟁반 + 낱알 30개)
    lid_m = X.pm("p2_lid", (0.32, 0.33, 0.34), rough=0.35, metal=0.9)
    lid = A.empty("p2_trash_lid", (0, 0, 0))
    X.cyl("p2_lid_disc", 0.2, 0.025, (0, 0, 0.0125), lid_m, 32, parent=lid, r2=0.17, bev=0.004)
    X.cyl("p2_lid_knob", 0.035, 0.03, (0, 0, -0.012), lid_m, 16, parent=lid)
    pop_m = X.pm("p2_popcorn", (0.97, 0.9, 0.68), rough=0.8, sss=0.1)
    k["lid"] = X.register(S, "p2_trash_lid", lid)
    k["pops"] = []
    for i in range(30):
        r = rnd.uniform(0.011, 0.016)
        p = A.empty(f"p2_pop{i}", (0, 0, 0))
        for j in range(3):
            A.sphere(f"p2_popb{i}_{j}", r * rnd.uniform(0.6, 0.85), pop_m,
                     (rnd.uniform(-r, r) * 0.6, rnd.uniform(-r, r) * 0.6, rnd.uniform(-r, r) * 0.6), p, seg=8)
        p["seed"] = (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.6, 1.0), rnd.uniform(0, 1))
        k["pops"].append(X.register(S, f"p2_pop{i}", p))
    # 볼 불룩 (허니 왼쪽 볼: 도로시의 돌)
    hb = S.honey.body
    cheek_m = hb.data.materials[0] if hb.data.materials else X.pm("p2_cheek", (0.03, 0.03, 0.03), 0.6)
    ch = A.sphere("p2_cheek", 1.0, cheek_m, (0, 0, 0), None, (0.055, 0.06, 0.05), seg=20)
    ch["s0"] = tuple(ch.scale)
    k["cheek"] = X.register(S, "p2_cheek", ch)
    # 보조 점광 (반사광 / 매크로)
    for key, col in (("fill2", (1.0, 0.95, 0.85)), ("glint", (1.0, 0.96, 0.85))):
        ld = bpy.data.lights.new(f"p2_{key}", "POINT")
        ld.energy = 2.0
        ld.shadow_soft_size = 0.05
        ld.color = col
        o = A.link(bpy.data.objects.new(f"p2_{key}", ld))
        k[key] = X.register(S, f"p2_{key}", o)
    # 건조기 / 세탁기 앞판에 문 구멍 (원래 몸체가 막혀 있어 안이 안 보임)
    for nm, m, rr in (("dryer", S.extra["dryer_hero"], 0.2), ("washer", S.extra["washer_hero"], 0.155)):
        cx = 40.0 + m["cx"]
        cut = X.cyl(f"p2_{nm}_hole", rr, 0.6, (cx, 0.98 + 0.2, m["door_z"]), None, 40, rot=(R(90), 0, 0))
        cut.hide_render = True
        cut.display_type = "WIRE"
        md = m["body"].modifiers.new(f"p2_{nm}_hole", "BOOLEAN")
        md.operation, md.object = "DIFFERENCE", cut
    # 세탁기 안쪽 어두운 통 (아델이 들어가 있는 곳)
    wh = S.extra["washer_hero"]
    X.cyl("p2_washer_tub", 0.2, 0.01, (40.0 + wh["cx"], 1.36, wh["door_z"]), X.pm("p2_tub", (0.25, 0.26, 0.28), 0.4, metal=0.8),
          32, rot=(R(90), 0, 0))
    import bpy as _b
    for ob in _b.data.objects:
        if ob.name.startswith("ep5_laun_pit"):
            ob.hide_render = True
    S.extra["p2kit"] = k
    return k


def spark(S, key, loc, t, size=1.0, hz=1.3, ph=0.0):
    k = _kit(S)
    s = size * (0.55 + 0.45 * abs(math.sin((t + ph) * PI * hz)))
    S.show(k[key], loc, (R(90), t * 0.8, 0), scale=max(1e-4, s))


def point_light(S, key, loc, energy, color=None):
    o = _kit(S)[key]
    S.show(o, loc)
    o.data.energy = energy
    if color:
        o.data.color = color


def sweat(S, t, head, amt=1.0):
    if amt <= 0:
        return
    k = _kit(S)
    for i, d in enumerate(k["sweat"]):
        per = 0.9 + 0.17 * i
        u = ((t + i * 0.37) % per) / per
        side = (-1 if i % 2 else 1)
        ang = R(30 + 15 * (i // 2))
        x = head.x + side * 0.075 * math.sin(ang) * (1 + 0.2 * u)
        y = head.y - 0.03 * math.cos(ang)
        z = head.z + 0.06 - 0.12 * u * u
        S.show(d, (x, y, z), scale=tuple(v * amt for v in d["s0"]))


def crumbs(S, t, origin, spread=0.12, fall=0.35, rate=1.0):
    k = _kit(S)
    rnd = random.Random(3)
    for c in k["crumbs"]:
        per = rnd.uniform(0.7, 1.2) / rate
        off = rnd.uniform(0, per)
        dx, dy = rnd.uniform(-spread, spread), rnd.uniform(-spread * 0.6, spread * 0.6)
        u = ((t + off) % per) / per
        S.show(c, (origin[0] + dx, origin[1] + dy, origin[2] - fall * u * u))


def dust(S, key, center, t, t0, dur=1.0, spread=0.35, rise=0.3):
    X = _X()
    X.dust(S, key, center, t, t0, dur=dur, spread=spread, rise=rise)
    for ob in S.extra[f"dust_{key}"].children:
        if ob["big"]:
            ob.hide_render = True


def cheek(S, amt=1.0):
    """허니 볼 불룩 (amt 0 = 꺼짐)."""
    if amt <= 0.02:
        return
    c = _kit(S)["cheek"]
    k = 0.4 + 0.6 * amt
    S.show(c, (0.078, -0.05, -0.025), (0, 0, 0), parent=S.honey.head, scale=tuple(v * k for v in c["s0"]))


def fluffy(S, amt=1.0):
    """건조기 뽀송 허니: 몸을 살짝 부풀림 (털 볼륨 대용)."""
    h = S.honey
    if "p2_s0" not in h.body:
        h.body["p2_s0"] = tuple(h.body.scale)
    s0 = h.body["p2_s0"]
    h.body.scale = (s0[0] * (1 + 0.14 * amt), s0[1] * (1 + 0.14 * amt), s0[2] * (1 + 0.05 * amt))


# ---------------------------------------------------------------- 브라운스톤 외경 (assets_ep2 정면 + 계단, x=BX)
def _brownstone(S):
    if "p2_brown" in S.extra:
        return S.extra["p2_brown"]
    import bpy
    from mathutils import Vector
    import assets_ep2 as E2
    import animals as A
    X = _X()
    SA = X.SA
    before = set(bpy.data.objects)
    rd = SA._render_defaults
    SA._render_defaults = lambda *a, **kw: None
    sc = bpy.context.scene
    keep = (sc.render.resolution_percentage, sc.cycles.samples)
    try:
        E2._PKG.clear()
        sd = E2.build_ep2_set("night", hallway=False, packages=False, camera_prop=False)
    finally:
        SA._render_defaults = rd
    sc.render.resolution_percentage, sc.cycles.samples = keep
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.parent is None:
            o.location = Vector(o.location) + Vector((BX, 0, 0))
    SA._world(S.light_mode)
    # 빨래방 네온 (오른쪽 반지하 창 위) + 노트북 불빛 창 (2층 가운데)
    neon = X.emit_mat("p2_neon_pink", (1.0, 0.18, 0.55), 30.0)
    neon2 = X.emit_mat("p2_neon_blue", (0.2, 0.6, 1.0), 25.0)
    X.text("p2_neon_txt", "LAUNDROMAT", 0.36, neon, (BX + 1.75, -0.36, 1.42), (R(90), 0, 0), None)
    X.box("p2_neon_back", (2.6, 0.03, 0.55), (BX + 1.75, -0.32, 1.54), X.pm("p2_neon_bk", (0.02, 0.02, 0.02), 0.5), 0.01)
    X.text("p2_neon_txt2", "OPEN", 0.16, neon2, (BX + 2.1, -0.1, 0.62), (R(90), 0, 0), None)
    lap = X.emit_mat("p2_laptop_glow", (0.55, 0.75, 1.0), 6.0)
    X.box("p2_win_glow", (0.9, 0.02, 1.7), (BX + 0.0, 0.12, 5.7), lap, 0.0)
    # 낮 조명 (props 로 등록 → 쓰지 않는 컷에서는 자동으로 무대 밖)
    lights = {}
    for nm, loc, tgt, en, col, size in (("day_key", (BX - 2.8, -6.5, 5.0), (BX, -0.5, 2.0), 2600, (1.0, 0.88, 0.72), 5.0),
                                        ("day_fill", (BX + 3.5, -6.0, 2.5), (BX, -0.5, 1.5), 1100, (0.75, 0.85, 1.0), 6.0),
                                        ("day_sky", (BX, -3.0, 11.0), (BX, -1.0, 0.0), 2200, (0.7, 0.82, 1.0), 9.0)):
        ld = bpy.data.lights.new("p2_" + nm, "AREA")
        ld.energy, ld.color, ld.size = en, col, size
        o = A.link(bpy.data.objects.new("p2_" + nm, ld))
        o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        o["home_loc"] = loc
        lights[nm] = X.register(S, "p2_" + nm, o)
    # 하늘 배경 판 (건물 뒤)
    sky = X.emit_mat("p2_sky_day", (0.45, 0.65, 0.95), 1.2)
    skyn = X.emit_mat("p2_sky_night", (0.02, 0.035, 0.08), 1.0)
    s1 = X.box("p2_sky_d", (30, 0.1, 25), (BX, 3.0, 9.0), sky, 0.0)
    s2 = X.box("p2_sky_n", (30, 0.1, 25), (BX, 3.1, 9.0), skyn, 0.0)
    out = dict(sd=sd, lights=lights, sky_day=s1, sky_night=s2)
    S.extra["p2_brown"] = out
    return out


def brownstone_view(S, day=True):
    b = _brownstone(S)
    b["sky_day"].hide_render = not day
    if day:
        for o in b["lights"].values():
            S.show(o, o["home_loc"])


# ---------------------------------------------------------------- 사르코 지하 거실 (구멍 바로 밑)
def _basement(S):
    if "p2_base" in S.extra:
        return S.extra["p2_base"]
    import bpy
    import animals as A
    X = _X()
    root = A.empty("p2_basement", BASE)
    floor_m = X.pm("p2_base_floor", (0.28, 0.2, 0.13), rough=0.6)
    rug = X.pm("p2_base_rug", (0.45, 0.12, 0.1), rough=0.95)
    couch = X.pm("p2_sarko_couch", (0.32, 0.38, 0.22), rough=0.85, sss=0.02)
    couch2 = X.pm("p2_sarko_couch2", (0.27, 0.32, 0.18), rough=0.85)
    X.box("p2_bfloor", (5, 5, 0.04), (0, 0, -0.02), floor_m, 0.0, root)
    X.box("p2_brug", (1.8, 1.3, 0.01), (0.1, 0.0, 0.005), rug, 0.0, root)
    # 소파: 구멍 아래로 비스듬히 (아델이 대각선으로 누움)
    c = A.empty("p2_sarko_sofa", (0.0, 0.05, 0), root, rot=(0, 0, R(18)))
    X.box("p2_sofa_base", (1.5, 0.75, 0.3), (0, 0.05, 0.15), couch2, 0.03, c)
    X.box("p2_sofa_back", (1.5, 0.2, 0.5), (0, 0.38, 0.5), couch, 0.06, c)
    for sx in (-1, 1):
        X.box("p2_sofa_arm", (0.18, 0.75, 0.42), (sx * 0.78, 0.05, 0.34), couch, 0.06, c)
    for i, x in enumerate((-0.35, 0.35)):
        X.box(f"p2_sofa_cush{i}", (0.68, 0.62, 0.14), (x, -0.02, 0.36), couch, 0.05, c)
    doily = X.pm("p2_doily", (0.92, 0.9, 0.82), rough=0.9)
    X.box("p2_sofa_doily", (0.3, 0.01, 0.22), (0.25, 0.27, 0.62), doily, 0.0, c, rot=(R(-10), 0, 0))
    wall_m = X.pm("p2_base_wall", (0.55, 0.5, 0.38), rough=0.85)
    X.box("p2_bwall", (5, 0.1, 2.7), (0, 1.0, 1.35), wall_m, 0.0, root)
    # 따뜻한 지하 램프
    ld = bpy.data.lights.new("p2_base_lamp", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = 120, (1.0, 0.72, 0.45), 0.3
    lamp = A.link(bpy.data.objects.new("p2_base_lamp", ld))
    lamp.parent = root
    lamp.location = (-0.9, -0.4, 1.6)
    ld2 = bpy.data.lights.new("p2_base_top", "AREA")
    ld2.energy, ld2.color, ld2.size = 60, (1.0, 0.85, 0.7), 1.0
    top = A.link(bpy.data.objects.new("p2_base_top", ld2))
    top.parent = root
    top.location = (0.3, -0.6, 2.2)
    top.rotation_euler = (R(30), 0, 0)
    # 천장 = 거실 마루: 들쭉날쭉한 구멍 테두리 (깨진 널 + 장선)
    planks = S.sd["mats"].get("planks") or floor_m
    dark = X.pm("p2_hole_dark", (0.03, 0.02, 0.015), rough=0.9)
    rnd = random.Random(5)
    for i in range(16):
        a = 2 * PI * i / 16
        r = 0.17 + rnd.uniform(-0.03, 0.05)
        X.box(f"p2_ceil_plank{i}", (0.5, 0.13, 0.05), (math.cos(a) * (r + 0.25), math.sin(a) * (r + 0.25), CEIL_Z),
              planks, 0.004, root, rot=(rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), a + R(90)))
        X.box(f"p2_ceil_under{i}", (0.55, 0.16, 0.12), (math.cos(a) * (r + 0.3), math.sin(a) * (r + 0.3), CEIL_Z - 0.09),
              dark, 0.0, root, rot=(0, 0, a + R(90)))
    S.extra["p2_base"] = dict(root=root)
    return S.extra["p2_base"]


# ================================================================ 공통 도우미
def af(a, side, up=0.0, fwd=0.0, amt=1.0, twist=None):
    HB.adele_flip(a, side, up, fwd, twist=twist, amt=amt)


def tip(S, rig, side="r", ext=0.15):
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
    S.bpy.context.view_layer.update()
    return S.honey.neck.matrix_world @ S.V((0, 0.075, 0.02))


def head_w(S, rig=None):
    S.bpy.context.view_layer.update()
    return (rig or S.honey).head.matrix_world.translation.copy()


def hloc(S, world_pt):
    return HB._hips_local(S.honey, world_pt)


def cam_at(p, off, lens, toff=(0, 0, 0)):
    return Cam((p[0] + off[0], p[1] + off[1], p[2] + off[2]), (p[0] + toff[0], p[1] + toff[1], p[2] + toff[2]), lens)


def talking(Q, lid, t, pad=0.0):
    return Q.s(lid) - pad <= t < Q.e(lid) + pad


def gesture(Q, lid, t, a=0.15, b=0.25):
    """대사 동안 1 (앞뒤 페이드)."""
    return HB.env(t, Q.s(lid) - a, Q.e(lid) - 0.1, fade=a, fade_out=b)


def honey_hole(S, x, y, depth, turn=0.0, rim=1.0, sides=("l", "r")):
    h = S.honey
    S.place(h, x, y, turn, -depth)
    fz = depth - h.hip_z
    for s in sides:
        sx = -1 if s == "l" else 1
        HB.reach(h, s, (sx * 0.16, -0.10, fz + 0.03), pole=(0.9, -0.2, 0.7), amt=rim * 0.75)
    return h


def honey_drop(S, p0, hole, t, t0, dur=0.4, turn=0.0, depth=0.95):
    h = S.honey
    x = ease(lin(t, t0, t0 + dur * 0.5))
    px, py = lerp(p0[0], hole[0], x), lerp(p0[1], hole[1], x)
    z = hop(t, t0, dur * 0.55, 0.1) - depth * ease(lin(t, t0 + dur * 0.35, t0 + dur))
    S.place(h, px, py, turn, z)
    k = ease(lin(t, t0, t0 + 0.12))
    HB.arm(h, "l", fwd=165, out=18, bend=5, amt=k)
    HB.arm(h, "r", fwd=165, out=18, bend=5, amt=k)
    S.expr(h, {"deadpan": 0.6, "wide": 0.4})
    return h


# ================================================================ 범퍼 1 / 2 — 브라운스톤 외경
def c50_pose(S, t):
    brownstone_view(S, day=True)


def c50_cam(S, t):
    z = ease(lin(t, 0, 1.6))
    return Cam((BX + 1.3, lerp(-5.6, -5.2, z), 1.3), (BX + 1.0, -0.5, lerp(2.5, 2.4, z)), 19)


def c56_pose(S, t):
    brownstone_view(S, day=False)


def c56_cam(S, t):
    z = ease(lin(t, 0, 1.6))
    return Cam((BX + 0.4, lerp(-7.4, -7.0, z), 1.5), (BX + 0.2, -0.5, lerp(3.3, 3.5, z)), 19)


# ================================================================ 2막 — 빨래방 (세계 x≈40)
DRYER_C = (40.0, 0.98, 0.44)       # 주인공 건조기 문 중심
DRUM = (40.0, 1.18, 0.44)
WASHER_C = (41.25, 0.98, 0.5)      # 세탁기 유리문 중심
CHAIR = (39.95, 0.38, 0.445)
COUNTER = (42.0, -0.9, 1.15)       # 주인(목소리) 쪽
A_CHAIR_TURN = face_dir(0.7, -1.0)
DRUM_PER = 0.9


def laun_base(S, t, spin=0.0, door=0.0, washer=0.0, shake=0.0, glass_dryer=True, chair=True):
    X = _X()
    _kit(S)
    ch = S.extra["laun_chair"]
    if "home" not in ch:
        ch["home"] = tuple(ch.location)
    hx, hy, hz = ch["home"]
    ch.location = (hx, hy, hz) if chair else (hx - 0.75, hy + 0.15, hz)
    X.dryer(S, door=door, spin=spin)
    X.washer(S, door=washer)
    X.laundry_hole(S, 0.0)
    hero = S.extra["dryer_hero"]
    hero["glass"].hide_render = glass_dryer
    S.extra["washer_hero"]["glass"].hide_render = True
    # 2막 바닥 구멍은 이번 대본에 없음: 타일 구멍 불리언/파편 끔
    fl = S.extra["laun_floor"]
    for md in fl.modifiers:
        if md.type == "BOOLEAN":
            md.show_render = False
    for sh in S.extra["laun_hole"]["shards"]:
        sh.hide_render = True
    # 건조기 덜컹 (몸체 + 문 같이)
    b = hero["body"]
    if "home" not in b:
        b["home"] = tuple(b.location)
        hero["hinge"]["home"] = tuple(hero["hinge"].location)
        hero["drum"]["home"] = tuple(hero["drum"].location)
    for ob in (b, hero["hinge"], hero["drum"]):
        hx, hy, hz = ob["home"]
        ob.location = (hx + 0.012 * shake * math.sin(t * 71), hy - 0.02 * shake * abs(math.sin(t * 37)), hz + 0.01 * shake * abs(math.sin(t * 53)))


def dryer_pebble(S, t):
    """건조기 드럼 속 마지막 조약돌 (쿵, 쿵)."""
    peb = S.extra["round_pebble"]
    cx, cy, cz = DRUM[0], 1.08, DRUM[2]
    r = 0.15
    u = (t % DRUM_PER) / DRUM_PER
    if u < 0.62:
        a = R(-90) + R(125) * (u / 0.62)
        p = (cx + r * math.cos(a), cy, cz + r * math.sin(a))
    else:
        x = (u - 0.62) / 0.38
        a0 = R(35)
        p0 = (cx + r * math.cos(a0), cz + r * math.sin(a0))
        p1 = (cx - 0.02, cz - r)
        p = (lerp(p0[0], p1[0], x), cy, lerp(p0[1], p1[1], x * x))
    S.show(peb, p, (u * 6, u * 4, 0))


def thumps(t0, t1, per=DRUM_PER):
    out = []
    t = t0 + per * 0.95
    while t < t1:
        out.append((round(t, 3), "thud"))
        t += per
    return out


def adele_chair(S, amt=1.0, turn=A_CHAIR_TURN, to=None):
    a = S.adele
    x, y = CHAIR[0] + 0.03, CHAIR[1] - 0.04
    if to is not None:
        x, y = lerp(to[0], x, amt), lerp(to[1], y, amt)
    HB.adele_sit_at(S, a, x, y, CHAIR[2] - 0.01, turn, amt=amt, hop_h=0.08)
    return a


def adele_in_washer(S, t, squash=1.0, look=None, mood="bliss"):
    """세탁기 유리 안의 아델 (축소, 볼·부리를 유리에 납작)."""
    a = S.adele
    sc = 0.46
    S.place(a, WASHER_C[0] + 0.01, WASHER_C[1] + 0.05, face_dir(-0.15, -1.0), WASHER_C[2] - 0.22)
    a.root.scale = (sc * (1 + 0.1 * squash), sc * (1 - 0.12 * squash), sc)
    a.head.rotation_euler = (R(-4), 0, R(-28) * squash)
    S.adele_body(roll=R(-10) * squash)
    if mood == "bliss":
        af(a, "l", 70, 30)
        af(a, "r", 70, 30)
        S.expr(a, {"sleepy": 0.85, "smug": 0.15})
    elif mood == "shock":
        k = 0.5 + 0.5 * math.sin(t * 30)
        af(a, "l", 100 + 30 * k, 40)
        af(a, "r", 130 - 30 * k, 40)
        S.expr(a, {"shock": 1.0})
    else:
        af(a, "l", 60, 20)
        af(a, "r", 60, 20)
        S.expr(a, {"wide": 0.8, "angry": 0.2})
    return a


# ---- c51 (대본 컷 15) 건조기 쿵쿵 / 땀범벅 아델 → "청혼반지예요!" → "반지도" → 부채질 "습해?!" → 세탁기 속 "시원해"
Q = Q51
C51_IN = Q51.e("e5n048") - 0.05     # 세탁기 안으로 (카메라 컷)
A51_STAND = (40.35, 0.28)
A51_WASH = (40.95, 0.62)


def c51_pose(S, t):
    Q = Q51
    a = S.adele
    laun_base(S, t, spin=-t * 2 * PI / DRUM_PER, washer=0.0)
    dryer_pebble(S, t)
    s46 = Q.s("e5n046")
    if t < C51_IN:
        cdir = face_dir(COUNTER[0] - A51_STAND[0], COUNTER[1] - A51_STAND[1])
        if t < s46 + 0.1:      # 의자에서 땀 뻘뻘 (부채질 없이 축 늘어짐)
            adele_chair(S, 1.0)
            af(a, "l", 25)
            af(a, "r", 25)
            a.head.rotation_euler = (R(-10), 0, R(8))
            S.expr(a, {"sleepy": 0.7, "deadpan": 0.3})
        elif t < Q.s("e5n048"):   # 벌떡 → 카운터 쪽으로 두 걸음 → 가슴 펴고 날개 활짝
            seat = 1 - ease(lin(t, s46 + 0.1, s46 + 0.35))
            if seat > 0:
                adele_chair(S, seat, lerp(cdir, A_CHAIR_TURN, seat), to=A51_STAND)
            else:
                S.place(a, A51_STAND[0], A51_STAND[1], cdir)
            k = back(lin(t, s46 + 0.3, s46 + 0.55))
            af(a, "l", lerp(25, 120, k), 25 * k)
            af(a, "r", lerp(25, 120, k), 25 * k)
            HB.look_at(a, COUNTER, k)
            S.expr(a, {"angry": 0.6, "wide": 0.4})
            if t > Q.s("e5n047"):       # "반지도 넣지 마!" 날개 축
                d = ease(lin(t, Q.s("e5n047"), Q.s("e5n047") + 0.4))
                af(a, "l", lerp(120, 10, d), 0)
                af(a, "r", lerp(120, 10, d), 0)
                a.head.rotation_euler.x += R(10) * d
                S.expr(a, {"deadpan": 0.6, "sleepy": 0.4})
        else:                  # "덥다… 사랑이 원래 이렇게 습해?!" 부채질하며 세탁기 쪽으로
            s48 = Q.s("e5n048")
            HB.adele_walk(S, a, A51_STAND, A51_WASH, s48 + 0.1, C51_IN - 0.1, t, rate=2.6, flips=False,
                          turn_from=cdir, turn_to=face_dir(0.4, 1.0))
            fan = math.sin(t * 2 * PI * 4.5)
            af(a, "r", 95 + 25 * fan, 40)
            af(a, "l", 140, 50)           # 이마에 손등 (비극 주인공)
            a.head.rotation_euler = (R(-18), 0, R(-10))
            S.expr(a, {"sleepy": 0.6, "angry": 0.4} if t < s48 + 0.7 else {"shock": 0.4, "angry": 0.6})
        sweat(S, t, head_w(S, a), 1.0)
    else:
        adele_in_washer(S, t, squash=back(lin(t, C51_IN, C51_IN + 0.2)), mood="bliss")
        a._force_blink = 1.0 if t > Q.s("e5n049") + 0.2 else None


def c51_cam(S, t):
    Q = Q51
    if t >= C51_IN:          # 세탁기 유리 클로즈업
        return Cam((WASHER_C[0] - 0.05, 0.42, 0.56), (WASHER_C[0] + 0.0, 1.0, 0.49), 45)
    if t < Q.s("e5n048"):    # 인테리어 와이드 (건조기 + 의자 + 아델)
        z = ease(lin(t, 0, Q.s("e5n048")))
        return Cam((lerp(40.3, 40.4, z), lerp(-0.95, -0.8, z), 0.68), (lerp(40.15, 40.3, z), 0.6, 0.45), 28)
    return Cam((40.85, -0.6, 0.65), (40.75, 0.6, 0.42), 28)


# ---- c52 (대본 컷 16) "펭귄도 넣지 마!!" → 건조기 쾅쾅 → 문 펑, 솜사탕 허니 굴러 나옴 → "건조기가 오소리를 낳았어!!"
C52_BANG = Q52.e("e5n050") - 0.3
C52_POP = Q52.e("e5n050") + 0.45
H52_END = (40.62, 0.42)


def honey_roll(S, t, t0, p_end=H52_END, dur=0.75, spins=1.5):
    """건조기 문에서 둥글게 말려 튀어나와 데굴데굴 → 멈춤 (t0=문 펑)."""
    h = S.honey
    x = lin(t, t0, t0 + dur)
    k = 1 - (1 - x) ** 2
    p0 = (DRYER_C[0], DRYER_C[1] - 0.05, DRYER_C[2] - 0.1)
    px = lerp(p0[0], p_end[0], k)
    py = lerp(p0[1], p_end[1], k)
    pz = max(0.0, lerp(p0[2], 0.0, min(1, x * 2.5)) + hop(t, t0 + dur * 0.4, dur * 0.25, 0.05))
    turn = face_dir(p_end[0] - p0[0], p_end[1] - p0[1])
    S.place(h, px, py, turn, pz + 0.14)
    h.root.rotation_euler = (-2 * PI * spins * k, 0, turn)
    HB.dig(h, 1.0, t, hz=0.0)
    HB.arms_crossed(h, 0.6)
    S.expr(h, {"deadpan": 0.5, "sleepy": 0.5})
    return x >= 1


def c52_pose(S, t):
    Q = Q52
    a = S.adele
    shake = ease(lin(t, C52_BANG - 0.2, C52_BANG)) * (1 - ease(lin(t, C52_POP, C52_POP + 0.05)))
    door = back(lin(t, C52_POP, C52_POP + 0.18), 2.0) if t >= C52_POP else 0.0
    spin = -t * 2 * PI / DRUM_PER * (1 + 2 * shake)
    laun_base(S, t, spin=spin, door=min(door, 1.25), shake=shake * 1.6)
    if t < C52_POP:
        dryer_pebble(S, t)
    # 아델: 세탁기 안 (주인 호통엔 '흥', 건조기 펑엔 경악)
    mood = "bliss" if t < C52_BANG else ("shock" if t > C52_POP else "wide")
    adele_in_washer(S, t, 1.0, mood=mood)
    if t >= C52_POP:
        h = S.honey
        roll_end = C52_POP + 0.75
        if t < roll_end:
            honey_roll(S, t, C52_POP)
        else:
            # 엎드린 채 반 바퀴 더 → (다음 컷에서 일어섬) 앉은 자세로 멍
            k = ease(lin(t, roll_end, roll_end + 0.5))
            S.place(h, H52_END[0], H52_END[1], lerp(face_dir(0.62, -0.56), face_dir(0.9, 0.3), k), 0.0)
            HB.sit(h, 1.0, style="knees_up")
            HB.arm(h, "l", 30, 40, 20)
            HB.arm(h, "r", 30, 40, 20)
            HB.head(h, roll=R(14) * math.sin(t * 9) * (1 - k))
            S.expr(h, {"deadpan": 0.6, "sleepy": 0.4})
        fluffy(S, 1.0)
        dust(S, "a", (DRYER_C[0] + 0.15, 0.7, 0.05), t, C52_POP, dur=0.9, spread=0.4, rise=0.25)
    sweat(S, t, head_w(S, a), 0.6 if t < C52_POP else 0.0)


def c52_cam(S, t):
    Q = Q52
    if t < Q.s("e5n051"):     # 와이드: 건조기 + 세탁기 (속 아델)
        z = ease(lin(t, C52_BANG, C52_POP + 0.5))
        return Cam((40.65, lerp(-0.7, -0.85, z), 0.6), (40.65, 0.8, 0.5), 22)
    # 아델 유리 안 + 앞쪽에 굴러온 솜뭉치 허니
    return Cam((40.85, -0.95, 0.55), (40.92, 0.6, 0.4), 30)


# ---- c53 (대본 컷 17) 투샷: "펭귄 있네. 도착." / "그 펭귄 나야!!" / "왕복으로" / "섬유유연제."
H53 = (40.72, 0.42)
A53 = (41.12, 0.62)
H53_TURN = face_dir(A53[0] - H53[0] + 0.1, A53[1] - H53[1] - 0.35)
A53_TURN = face_dir(H53[0] - A53[0] - 0.05, H53[1] - A53[1] - 0.35)


def c53_pose(S, t):
    Q = Q53
    a, h = S.adele, S.honey
    out = Q.s("e5n053") - 0.05            # 아델 세탁기 문 박차고 나옴
    laun_base(S, t, door=1.0, washer=min(1.0, back(lin(t, out, out + 0.2))) if t > out else 0.0, chair=False)
    # 허니: 앉아 있다가 '펭귄 있네' 에 일어섬
    up = ease(lin(t, 0.1, 0.55))
    S.place(h, H53[0], H53[1], lerp(face_dir(0.9, 0.3), H53_TURN, up))
    HB.sit(h, 1 - up, style="knees_up")
    fluffy(S, 1.0)
    S.expr(h, {"deadpan": 1.0})
    HB.look_at(h, (WASHER_C[0], WASHER_C[1], 0.45) if t < out + 0.2 else (A53[0], A53[1], 0.6), 0.85)
    if talking(Q, "e5n052", t):     # "도착." 앞발로 바닥 가리킴 (여기)
        HB.point(h, "r", (H53[0] + 0.15, H53[1] - 0.3, 0.0), gesture(Q, "e5n052", t) * ease(lin(t, Q.s("e5n052") + 0.7, Q.s("e5n052") + 0.9)), look=False)
    if talking(Q, "e5n055", t, 0.2):   # "왕복으로." 앞발로 아래→위 (왕복)
        g = gesture(Q, "e5n055", t)
        HB.arm(h, "r", 60 + 30 * math.sin((t - Q.s("e5n055")) * 2 * PI * 1.5), 20, 40, amt=g)
    if talking(Q, "e5n057", t, 0.3):   # "섬유유연제." 가슴 털 툭툭
        g = gesture(Q, "e5n057", t)
        HB.reach(h, "r", (0.03, -0.12 - 0.01 * abs(math.sin(t * 18)), 0.26), pole=(1.0, 0.2, -0.6), amt=g)
        HB.head(h, up=8 * g)
    if t > Q.e("e5n057") + 0.1:          # 버튼: 무표정 팔짱
        HB.arms_crossed(h, HB.env(t, Q.e("e5n057") + 0.1, None))
    # 아델
    if t < out:
        adele_in_washer(S, t, 1.0, mood="stare")
    else:
        k = lin(t, out, out + 0.35)
        p = vlerp((WASHER_C[0], 0.85), A53, ease(k))
        S.place(a, p[0], p[1], lerp(face_dir(-0.2, -1), A53_TURN, ease(k)), hop(t, out, 0.35, 0.12))
        S.expr(a, {"angry": 0.8, "wide": 0.2})
        HB.look_at(a, head_w(S, h), ease(lin(t, out + 0.2, out + 0.4)))
        s53 = Q.s("e5n053")
        if t < Q.s("e5n054") - 0.1:
            if t < s53 + 0.9:           # "빨래방이야!!" 날개 활짝 (사방을 가리킴)
                g = back(lin(t, out + 0.2, out + 0.4))
                af(a, "l", 130 * g, 20 * g)
                af(a, "r", 130 * g, 20 * g)
            else:                       # "그 펭귄 나야!!" 두 날개 끝으로 자기 가슴
                g = back(lin(t, s53 + 0.9, s53 + 1.1))
                HB.adele_flip_aim(a, "l", (0.7, -0.3, 0.1), face=(0, -1, 0), amt=g)
                HB.adele_flip_aim(a, "r", (0.7, -0.3, 0.1), face=(0, -1, 0), amt=g)
                a._lift += hop(t, s53 + 1.05, 0.2, 0.04)
        elif t < Q.s("e5n056") - 0.1:   # "강 밑으로 간다며!" 바닥을 삿대질
            HB.adele_pose_point(a, "r", (A53[0] - 0.1, A53[1] - 0.35, 0.0), gesture(Q, "e5n054", t), look=False)
            af(a, "l", 30)
            if t > Q.s("e5n055"):       # 왕복으로 → 날개 축
                S.expr(a, {"deadpan": 0.7, "angry": 0.3})
        else:                           # "근데 너… 왜 이렇게 뽀송해?" 진짜 궁금 — 고개 갸웃, 날개로 털 꾹
            g = ease(lin(t, Q.s("e5n056"), Q.s("e5n056") + 0.3))
            a.head.rotation_euler.y += R(18) * g
            S.expr(a, {"wide": 0.7, "neutral": 0.3})
            HB.adele_pose_point(a, "r", (H53[0] + 0.05, H53[1] - 0.02, 0.38), g * (1 - ease(lin(t, Q.s("e5n057"), Q.s("e5n057") + 0.3))), look=False)
            af(a, "l", 20)
            if t > Q.s("e5n057"):
                S.expr(a, {"deadpan": 0.8, "sleepy": 0.2})
                HB.adele_pose_arms_crossed(a, HB.env(t, Q.e("e5n057"), None))


def c53_cam(S, t):
    Q = Q53
    two = Cam((40.92, -1.0, 0.6), (40.92, 0.55, 0.42), 30)
    if t < Q.s("e5n053"):
        return two
    if t < Q.s("e5n054"):            # 아델 미디엄 (허니 어깨 너머)
        return Cam((40.55, -0.35, 0.6), (41.1, 0.65, 0.45), 34)
    if t < Q.s("e5n055"):
        return Cam((40.55, -0.35, 0.6), (41.1, 0.65, 0.45), 34)
    if t < Q.s("e5n056"):            # 허니 미디엄 (아델 어깨 너머)
        return Cam((41.25, -0.25, 0.62), (40.72, 0.45, 0.48), 36)
    if t < Q.s("e5n057"):
        return two
    return Cam((41.2, -0.15, 0.62), (40.72, 0.45, 0.5), 40)


# ---- c54 (대본 컷 18) 매크로 깨알 돌 / "어디?" "여기." "안 보여." "사랑은 원래 안 보여!"
A54 = (40.12, 0.6)
H54 = (40.5, 0.42)
TINY_DRUM = (DRUM[0] - 0.02, 1.02, DRUM[2] - 0.188)


def c54_pose(S, t):
    Q = Q54
    a, h = S.adele, S.honey
    laun_base(S, t, door=1.0, washer=1.0, chair=False)
    S.place(h, H54[0], H54[1], face_dir(A54[0] - H54[0], A54[1] - H54[1] - 0.4))
    fluffy(S, 1.0)
    S.expr(h, {"deadpan": 1.0})
    s59 = Q.s("e5n059")
    if t < s59:      # 아델: 건조기 속으로 몸 숙여 (경건)
        S.place(a, A54[0], A54[1] - 0.3, PI + R(10))     # 매크로 = 아델 시점: 카메라가 몸에 묻히지 않게 뒤로
        a._tilt = R(28) * ease(lin(t, 0.0, 0.3))
        af(a, "l", 20, 10)
        af(a, "r", 20, 10)
        S.expr(a, {"wide": 0.6, "sleepy": 0.4})
        S.show(S.extra["tiny_pebble"], TINY_DRUM, (0, 0, 0.5))
        spark(S, "spark_a", (TINY_DRUM[0], TINY_DRUM[1] - 0.004, TINY_DRUM[2] + 0.005), t, 0.9, 1.6)
        point_light(S, "fill2", (DRUM[0] + 0.05, 0.8, DRUM[2] + 0.05), 0.4)
        HB.look_at(h, (A54[0], A54[1], 0.45), 0.8)
    else:            # 돌아서서 날개 끝을 내민다 (확신 100%)
        turn = lerp(PI + R(10), face_dir(H54[0] - A54[0], H54[1] - A54[1] - 0.45), back(lin(t, s59 - 0.1, s59 + 0.25)))
        S.place(a, A54[0], A54[1], turn)
        a._tilt = R(28) * (1 - ease(lin(t, s59 - 0.1, s59 + 0.2)))
        s60 = Q.s("e5n060")
        k = back(lin(t, s60 - 0.1, s60 + 0.15))
        push = 0.0
        tgt = (H54[0] - 0.08, H54[1] + 0.02, 0.5)
        HB.adele_pose_point(a, "r", tgt, k, look=False)
        af(a, "l", 15)
        HB.look_at(a, head_w(S, h), 0.8)
        S.expr(a, {"smug": 0.6, "wide": 0.4})
        p = tip(S, a, "r", 0.16)
        S.show(S.extra["tiny_pebble"], tuple(p))
        spark(S, "spark_a", (p.x, p.y - 0.004, p.z + 0.003), t, 0.22, 2.2)
        s62 = Q.s("e5n062")
        if t > s62:   # "사랑은 원래 안 보여!" 다른 날개를 하늘로
            g = back(lin(t, s62, s62 + 0.25))
            af(a, "l", lerp(15, 160, g), 10 * g)
            a._tilt += R(-8) * g
            S.expr(a, {"angry": 0.4, "wide": 0.6})
        # 허니: 실눈으로 날개 끝 쪽으로 상체를 숙임
        k2 = ease(lin(t, Q.s("e5n061") - 0.4, Q.s("e5n061")))
        HB.lean(h, k2 * (1 - ease(lin(t, s62 + 0.2, s62 + 0.5))), 18)
        HB.look_at(h, p, 0.9)
        S.expr(h, {"deadpan": 0.5, "sleepy": 0.5} if t > Q.s("e5n061") - 0.3 else {"deadpan": 1.0})


def c54_cam(S, t):
    Q = Q54
    if t < Q.s("e5n059"):      # 매크로 인서트: 아델 시점, 드럼 바닥의 깨알 돌
        z = ease(lin(t, 0, Q.s("e5n059")))
        return Cam((DRUM[0] + 0.02, lerp(0.8, 0.86, z), DRUM[2] - 0.04), (TINY_DRUM[0], TINY_DRUM[1], TINY_DRUM[2]), lerp(60, 75, z))
    two = Cam((40.3, -0.85, 0.6), (40.32, 0.55, 0.42), 30)
    if t < Q.s("e5n060"):
        return two
    if t < Q.s("e5n062"):      # 날개 끝 클로즈업 (아무것도 안 보임) + 실눈 허니
        return Cam((40.58, 0.12, 0.64), (40.22, 0.62, 0.5), 36)
    return two


# ---- c55 (대본 컷 19) 목덜미 가죽 주름 / "그게 목표야." → 건조기 다이빙 / "……오소리도 넣지 마." / "제 발로 들어간 거예요!!"
A55 = (40.42, 0.62)
H55 = (40.25, 0.45)
H55_TURN = face_dir(0.3, -1.0)


def c55_pose(S, t):
    Q = Q55
    a, h = S.adele, S.honey
    dive = Q.e("e5n064") - 0.05
    inside = dive + 0.45
    door = 1.0 if t < inside else 1.0 - back(lin(t, inside, inside + 0.15), 1.0)
    spin = -max(0.0, t - inside - 0.2) * 2 * PI / 0.7
    laun_base(S, t, door=max(0.0, door), washer=1.0, spin=spin, chair=False)
    if t < dive:     # 고개 숙여 목덜미 내줌 → "그게 목표야." 카메라 쪽 무표정
        S.place(h, H55[0], H55[1], H55_TURN)
        bow = ease(lin(t, 0.1, 0.5)) * (1 - ease(lin(t, Q.s("e5n064") - 0.2, Q.s("e5n064") + 0.1)))
        HB.head(h, up=-32 * bow, turn=10 * bow)
        HB.lean(h, bow, 12)
        S.expr(h, {"deadpan": 1.0})
    elif t < inside:  # 건조기 문으로 쏙 (머리부터, 몸을 수평으로)
        x = ease(lin(t, dive, inside))
        p = vlerp((H55[0], H55[1], 0.0), (DRYER_C[0], 1.25, 0.28), x)
        turn = face_dir(DRYER_C[0] - H55[0], 1.0)
        S.place(h, p[0], p[1], turn, p[2] + hop(t, dive, 0.3, 0.12))
        h.root.rotation_euler = (R(-80) * ease(lin(t, dive, dive + 0.2)), 0, turn)
        HB.arm(h, "l", 170, 10, 0)
        HB.arm(h, "r", 170, 10, 0)
        sc = lerp(1.0, 0.55, x)
        h.root.scale = (sc, sc, sc)
    else:             # 건조기 속에서 혼자 빙빙 (유리 너머)
        S.place(h, DRUM[0], 1.22, 0, DRUM[2] - 0.02)
        h.root.scale = (0.42, 0.42, 0.42)
        h.root.rotation_euler = (0, spin * 0.9, 0)
        h.root.location = (DRUM[0] + 0.0, 1.22, DRUM[2] - 0.1)
        HB.dig(h, 1.0, t, hz=0.0)
        S.expr(h, {"deadpan": 1.0})
        point_light(S, "fill2", (DRUM[0] + 0.05, 0.85, DRUM[2] + 0.1), 3.0)
    fluffy(S, 1.0)
    # 아델: 깨알 돌을 날개 끝으로 목덜미에 끼움 → 다이빙에 깜짝 → 카운터 쪽 "제 발로!!"
    S.place(a, A55[0], A55[1], face_dir(H55[0] - A55[0], H55[1] - A55[1] - 0.25))
    nape = honey_nape(S) if t < dive else S.V((H55[0], H55[1] + 0.05, 0.5))
    if t < Q.e("e5n063"):
        reach = ease(lin(t, 0.2, 0.7)) * (1 - ease(lin(t, Q.e("e5n063") - 0.6, Q.e("e5n063") - 0.2)))
        HB.adele_pose_point(a, "r", tuple(nape), reach, look=False)
        HB.look_at(a, tuple(nape), 0.9)
        af(a, "l", 20)
        a._tilt += R(8) * reach
        S.expr(a, {"angry": 0.5, "smug": 0.5})
        tp = tip(S, a, "r", 0.16)
        tuck = ease(lin(t, 0.7, 1.3))
        if t < 1.4:
            pp = tp.lerp(nape, tuck)
            S.show(S.extra["tiny_pebble"], tuple(pp))
            spark(S, "spark_a", tuple(pp + S.V((0, -0.004, 0.003))), t, 0.45 * (1 - 0.8 * ease(lin(t, 1.2, 1.4))), 1.7)
    elif t < dive + 0.1:
        HB.adele_pose_arms_crossed(a, HB.env(t, Q.e("e5n063") - 0.1, None))
        HB.look_at(a, head_w(S, h), 0.8)
        S.expr(a, {"deadpan": 0.6, "angry": 0.4})
    else:
        jump = back(lin(t, dive + 0.1, dive + 0.3))
        a._lift += hop(t, dive + 0.1, 0.25, 0.06)
        s66 = Q.s("e5n066")
        if t < Q.s("e5n065"):
            af(a, "l", 70 * jump, 20)
            af(a, "r", 70 * jump, 20)
            HB.look_at(a, DRYER_C, jump)
            S.expr(a, {"shock": 1.0})
        elif t < s66:          # 주인 목소리 쪽으로 홱
            k = back(lin(t, Q.s("e5n065") + 0.3, Q.s("e5n065") + 0.5))
            HB.look_at(a, COUNTER, k)
            af(a, "l", 30)
            af(a, "r", 30)
            S.expr(a, {"deadpan": 0.6, "wide": 0.4})
        else:                  # "제 발로 들어간 거예요!!" 건조기를 두 날개로 가리킴
            k = back(lin(t, s66, s66 + 0.2))
            S.place(a, A55[0], A55[1], lerp(face_dir(H55[0] - A55[0], H55[1] - A55[1] - 0.25), face_dir(1.0, -0.6), k))
            HB.adele_pose_point(a, "l", DRYER_C, k, look=False)
            af(a, "r", 120 * k, 30 * k)
            HB.look_at(a, COUNTER, 1.0)
            a._lift += hop(t, s66 + 0.4, 0.2, 0.04)
            S.expr(a, {"angry": 0.7, "wide": 0.3})


def c55_cam(S, t):
    Q = Q55
    dive = Q.e("e5n064") - 0.05
    if t < Q.e("e5n063") - 0.15:    # 목덜미 클로즈업 (가죽 주름 + 날개 끝)
        return Cam((39.78, 0.3, 0.7), (40.3, 0.52, 0.52), 34)
    if t < dive:                     # 허니 CU "그게 목표야."
        return Cam((40.32, -0.2, 0.55), (40.26, 0.45, 0.5), 45)
    if t < Q.s("e5n066"):            # 와이드: 건조기 (혼자 돎) + 아델
        return Cam((40.35, -1.0, 0.68), (40.2, 0.7, 0.42), 28)
    return Cam((40.55, -0.55, 0.6), (40.25, 0.7, 0.45), 30)


# ================================================================ 클라이맥스 (밤 거실)
LAP_LOC = (-0.60, 0.86, 0.432)      # 노트북: 커피 테이블 오른쪽 끝, 화면이 +X (1부 콜드오픈 LAP_CO 와 같은 자리)
LAP_TURN = face_dir(1.0, -0.12)
A_WATCH = (-0.22, 0.82)            # 노트북 화면 앞 아델 (테이블 오른쪽 바닥, 관객 쪽 3/4)
A_WATCH_TURN = face_dir(-1.0, -0.6)
L_STAND = (-0.66, 0.36)            # 래리: 테이블 앞 오른쪽, 쓰레기통 뚜껑 팝콘 쟁반 들고 서서 구경
L_TURN = face_dir(0.55, -0.75)
SLIDE_Y = 0.36                     # 터보건 경로 (테이블 앞, 래리 다리 사이)
SLIDE_END = (-0.1, 0.5)
TWO_W = Cam((-0.3, -0.62, 0.84), (-0.42, 1.0, 0.45), 30)           # 클라이맥스 투샷 (래리 + 아델 + 노트북)
L_MED = Cam((0.12, 0.05, 0.76), (-0.62, 0.42, 0.6), 34)            # 래리 미디엄 (아델 쪽에서)
A_CU = Cam((-0.6, 0.0, 0.74), (-0.22, 0.82, 0.56), 38)             # 아델 CU (래리 쪽에서)
ZHOLE = (80.0, 0.35)
Z_HONEY = (79.96, 0.1)
Z_HTURN = face_dir(0.35, -1.0)


def night_apt(S, dig=0.0, window=0.0, laptop=True):
    X = _X()
    X.apt_base(S, dig_hole=dig, window=window)
    key_light(S, 1.0)
    pit_visible(S, True)
    fluffy(S, 0.0)          # 2막의 뽀송 허니(메시 스케일)는 엔진 리셋 대상이 아니므로 되돌림
    if laptop:
        X.laptop(S, mark=1.0, loc=LAP_LOC, turn=LAP_TURN)


def pit_visible(S, on):
    fh = S.extra["dig_hole"]
    for ob in [fh["pit"]] + list(fh.get("rubble", [])):
        ob.hide_render = not on


def larry_couch(S, t, lean=0.0, lid=True):
    """래리: 테이블 앞에 두 발로 서서 뚜껑 쟁반(팝콘)을 가슴 앞에 듦."""
    L = S.larry
    HB.larry_upright(S, L, L_STAND[0], L_STAND[1], L_TURN)
    L.spine.rotation_euler.x += R(8 * lean)
    if lid:
        S.show(_kit(S)["lid"], lid_pt(), (R(-8), 0, L_TURN))
        larry_arm(L, "l", 55, -10)
        larry_arm(L, "r", 55, -10)
        S.L.larry_grab(L, "l", 0.8)
    return L


def lid_pt():
    d = (math.sin(L_TURN) * -1.0, math.cos(L_TURN) * -1.0)       # 래리 앞 (-Y 를 L_TURN 만큼 돌린 방향)
    return (L_STAND[0] - 0.13 * math.sin(L_TURN) * -1, L_STAND[1] + 0.13 * -math.cos(L_TURN), 0.34)


def zoo_cam_med():
    return Cam((80.12, -0.8, 0.82), (80.08, 0.3, 0.3), 30)


def zoo_cam_wide():
    return Cam((80.2, -1.3, 1.25), (80.12, 0.4, 0.28), 30)


def webcam(S, cam):
    return _X().webcam_overlay(S, cam)


def zoo_honey_rise(S, t, up, look=0.0):
    h = honey_hole(S, ZHOLE[0] - 0.01, ZHOLE[1] - 0.02, lerp(0.8, 0.28, up), Z_HTURN, rim=ease(lin(up, 0.6, 1.0)))
    HB.head(h, turn=look, up=5)
    S.expr(h, {"deadpan": 1.0})
    return h


def honey_pat(S, h, t, where, amt=1.0):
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


def adele_pat(S, a, t, where, amt=1.0):
    """아델이 화면 속 허니를 따라 자기 몸을 두드림."""
    tap = abs(math.sin(t * 2 * PI * 3.2))
    if where == "neck":
        af(a, "r", 125 - 18 * tap, 45, amt=amt)
        af(a, "l", 15)
        a.head.rotation_euler = (R(4), 0, R(-25) * amt)
    elif where == "pit":
        af(a, "l", 160, amt=amt)
        af(a, "r", 95 - 20 * tap, 60, amt=amt)
        a.head.rotation_euler = (0, 0, R(20) * amt)
    else:          # 엉덩이: 두 날개를 뒤로
        af(a, "l", 40 - 15 * tap, -60 * amt)
        af(a, "r", 40 - 15 * tap, -60 * amt)
        a.head.rotation_euler = (R(-6), 0, R(-35) * amt)
        S.adele_body(roll=R(8) * math.sin(t * 2 * PI * 3.2) * amt)


# ---- c57 (대본 컷 21 앞) 아델 터보건 → 래리 다리 사이 통과 → 팝콘 폭발 → "내 팝콘! 3일 숙성이야!"
C57_SLIDE = (0.0, 0.85)
C57_POP = 0.5


def popcorn(S, t, t0, lap_pt):
    """뚜껑 쟁반의 팝콘: t0 에 하늘로 튀어 → 래리 위로 비처럼."""
    k = _kit(S)
    for i, p in enumerate(k["pops"]):
        sx, sy, sp, ph = p["seed"]
        if t < t0:
            S.show(p, (lap_pt[0] + 0.12 * sx, lap_pt[1] + 0.1 * sy, lap_pt[2] + 0.03 + 0.02 * ph))
            continue
        u = t - t0
        vz = 1.6 + 0.9 * sp
        z = lap_pt[2] + vz * u - 4.0 * u * u
        x = lap_pt[0] + 0.35 * sx * u * 1.5
        y = lap_pt[1] + 0.25 * sy * u * 1.5
        if z < 0.01:
            z = 0.01 + (0.42 if abs(x - lap_pt[0]) < 0.3 and y > 1.38 else 0.0)
        S.show(p, (x, y, z), (u * 5 * sx, u * 4, 0))


def c57_pose(S, t):
    Q = Q57
    night_apt(S)
    a = S.adele
    L = larry_couch(S, t, lid=False)
    prelap_mouth(S, a, "adele", "e5n067", Q56.s("e5n067") - Q56.dur, t)
    lap = lid_pt()
    if t < C57_SLIDE[1]:     # 배로 쭈욱 (현관 쪽에서 래리 발밑을 지나 노트북 앞)
        x = 1 - (1 - lin(t, *C57_SLIDE)) ** 1.6
        S.place(a, lerp(-2.4, SLIDE_END[0], x), lerp(SLIDE_Y, SLIDE_END[1], x * x), face_dir(1, 0.0))
        S.adele_body(tilt=R(84), lift=0.13)
        af(a, "l", 20, -55)
        af(a, "r", 20, -55)
        a.head.rotation_euler = (R(-55), 0, 0)
        S.expr(a, {"wide": 0.7, "angry": 0.3})
    else:                    # 벌떡 → 노트북 응시
        pop = back(lin(t, C57_SLIDE[1], C57_SLIDE[1] + 0.3))
        p = vlerp(SLIDE_END, A_WATCH, ease(lin(t, C57_SLIDE[1], C57_SLIDE[1] + 0.35)))
        S.place(a, p[0], p[1], lerp(face_dir(1, 0.0), A_WATCH_TURN, pop))
        S.adele_body(tilt=R(84) * (1 - pop), lift=0.13 * (1 - pop) + hop(t, C57_SLIDE[1], 0.3, 0.05))
        af(a, "l", 20)
        af(a, "r", 20)
        HB.look_at(a, (LAP_LOC[0], LAP_LOC[1], 0.55), pop)
        S.expr(a, {"wide": 0.8, "shock": 0.2})
    # 래리: 뚜껑 쟁반이 하늘로 → 팝콘 뒤집어씀
    lid = _kit(S)["lid"]
    if t < C57_POP:
        S.show(lid, lap, (0, 0, 0))
        S.L.larry_grab(L, "l", 0.7)
        S.L.larry_grab(L, "r", 0.7)
    else:
        u = t - C57_POP
        z = lap[2] + 3.0 * u - 4.9 * u * u
        if z < lap[2] - 0.3:
            z = 0.012
        S.show(lid, (lap[0] + 0.55 * min(u, 0.9), lap[1] + 0.55 * min(u, 0.9), max(0.012, z)), (R(90) + R(300) * min(u, 0.9), R(40) * min(u, 0.9), 0))
        k = back(lin(t, C57_POP, C57_POP + 0.2))
        larry_arm(L, "l", 150 * k, 30 * k)
        larry_arm(L, "r", 150 * k, 30 * k)
        L.neck.rotation_euler.x += R(-25) * k
    popcorn(S, t, C57_POP, lap)


def c57_cam(S, t):
    if t < C57_SLIDE[1] + 0.1:   # 와이드 트래킹 (관객석에서)
        x = 1 - (1 - lin(t, *C57_SLIDE)) ** 1.6
        ax = lerp(-2.4, SLIDE_END[0], x)
        u = ease(lin(t, 0, 0.95))
        return Cam((lerp(-1.5, -0.4, u), -0.95, 0.7), (lerp(-1.7, -0.4, u), 0.8, 0.32), 26)
    return TWO_W


# ---- c58 (대본 컷 21 뒤) 인서트: 펭귄사 바닥에서 허니 → "들어갔다!!" → 같이 몸 두드리기 → "엉덩이에 5달러" → "땄다."
def c58_pose(S, t):
    Q = Q58
    X = _X()
    night_apt(S)
    a, h = S.adele, S.honey
    L = larry_couch(S, t)
    s69 = Q.s("e5n069")
    # 동물원 인서트: 조약돌 바닥 불룩 → 쩍 → 허니 머리
    zh = ease(lin(t, 0.0, 0.35)) + back(lin(t, 0.35, 0.5))
    X.zoo_hole(S, zh)
    s70, s71, s72 = Q.s("e5n070"), Q.s("e5n071"), Q.s("e5n072")
    if t < s70:
        if t > 0.35:
            up = back(lin(t, 0.38, 0.72), 1.4)
            zoo_honey_rise(S, t, up, look=-30 * ease(lin(t, 0.9, 1.2)) * (1 - ease(lin(t, 1.3, 1.6))))
            dust(S, "c", (ZHOLE[0], ZHOLE[1], 0.0), t, 0.35, dur=0.8, spread=0.3, rise=0.3)
    else:            # 허니: 구멍 앞에 서서 몸을 두드리며 깨알 돌 찾기
        S.place(h, Z_HONEY[0], Z_HONEY[1], Z_HTURN)
        S.expr(h, {"deadpan": 1.0})
        if t < s70 + 0.55:
            honey_pat(S, h, t, "neck", ease(lin(t, s70, s70 + 0.2)))
            HB.head(h, up=-20, turn=20)
        elif t < s71 + 0.4:
            honey_pat(S, h, t, "pit", ease(lin(t, s70 + 0.55, s70 + 0.75)))
            HB.head(h, up=-15, turn=-35)
        else:
            spin = R(150) * ease(lin(t, s71 + 0.4, s71 + 0.9))
            h.root.rotation_euler.z += spin
            honey_pat(S, h, t, "butt", ease(lin(t, s71 + 0.4, s71 + 0.6)))
            HB.head(h, turn=50, up=-10)
        h.hips.rotation_euler.z += R(8) * math.sin(t * 2 * PI * 2.5)
    # 아델: 노트북 앞에서 응원 → 따라 두드림
    S.place(a, A_WATCH[0], A_WATCH[1], A_WATCH_TURN)
    if t < s70 - 0.1:
        k = back(lin(t, s69, s69 + 0.2))
        j = hop(t, s69 + 0.05, 0.35, 0.08) + hop(t, s69 + 0.7, 0.35, 0.1) + hop(t, Q.e("e5n069") + 0.2, 0.35, 0.07)
        af(a, "l", lerp(18, 140, k) + 12 * math.sin(t * 30), 20 * k)
        af(a, "r", lerp(18, 140, k) - 12 * math.sin(t * 30), 20 * k)
        S.adele_body(tilt=R(-8) * k, lift=j)
        S.expr(a, {"wide": 0.7, "angry": 0.3} if t > s69 else {"wide": 1.0})
        HB.look_at(a, (LAP_LOC[0], LAP_LOC[1], 0.5), 1 - k * 0.5)
    else:
        HB.look_at(a, (LAP_LOC[0], LAP_LOC[1], 0.5), 0.6)
        if t < s70 + 0.55:
            adele_pat(S, a, t, "neck", ease(lin(t, s70 - 0.1, s70 + 0.1)))
        elif t < s71 + 0.4:
            adele_pat(S, a, t, "pit", ease(lin(t, s70 + 0.55, s70 + 0.7)))
        else:
            adele_pat(S, a, t, "butt", ease(lin(t, s71 + 0.4, s71 + 0.6)))
        S.expr(a, {"angry": 0.8, "wide": 0.2} if t < s72 else {"shock": 0.6, "angry": 0.4})
    # 래리: 바닥 팝콘 주워 먹다가 "엉덩이에 5달러" → "땄다." 앞발 한 번 쥠
    k = ease(lin(t, s71 - 0.3, s71))
    L.neck.rotation_euler.x += R(10) * k
    S.L.larry_grab(L, "r", 0.6 + 0.4 * abs(math.sin(t * 5)))
    if t > Q.s("e5n073"):
        S.L.larry_grab(L, "l", 1.0)
        larry_arm(L, "l", 120 * back(lin(t, Q.s("e5n073"), Q.s("e5n073") + 0.2)), 20)
    X.dorothy_face(S, t, None, {"neutral": 1.0})


def l_med(S):
    """래리 미디엄: 실제 래리 머리를 겨냥 (아델 쪽 3/4)."""
    try:
        S.bpy.context.view_layer.update()
        hp = S.larry.neck.matrix_world.translation
    except Exception:
        return L_MED
    return Cam((hp.x + 0.5, hp.y - 0.72, hp.z + 0.08), (hp.x, hp.y, hp.z - 0.12), 32)


def c58_cam(S, t):
    Q = Q58
    s69, s70, s71, s72 = Q.s("e5n069"), Q.s("e5n070"), Q.s("e5n071"), Q.s("e5n072")
    two = TWO_W
    if t < s69 - 0.05:
        return webcam(S, Cam((80.1, -0.85, 0.85), (80.02, 0.4, 0.16), 30))
    if t < s70 + 0.3:                      # 응원
        return two
    if t < s71:                            # 인서트: 몸 두드리기
        return webcam(S, zoo_cam_med())
    if t < s72 - 0.25:                     # 래리 "엉덩이에 5달러" — 래리 + 아델
        return l_med(S)
    if t < s72 + 0.35:                     # 인서트: 엉덩이 두드림
        return webcam(S, zoo_cam_med())
    return two


# ---- c59 "근데 너 왜 같이 긁어?" / "공감 능력이야!!"
def c59_pose(S, t):
    Q = Q59
    X = _X()
    night_apt(S)
    a = S.adele
    L = larry_couch(S, t)
    S.place(a, A_WATCH[0], A_WATCH[1], A_WATCH_TURN)
    s75 = Q.s("e5n075")
    if t < s75 - 0.05:      # 아직 엉덩이 두드리는 중
        adele_pat(S, a, t, "butt", 1.0)
        HB.look_at(a, (LAP_LOC[0], LAP_LOC[1], 0.5), 0.6)
        S.expr(a, {"angry": 0.6, "wide": 0.4})
        L.neck.rotation_euler.z += R(-15)
    else:                   # 날개를 확 떼고 정색
        k = back(lin(t, s75 - 0.05, s75 + 0.15))
        af(a, "l", lerp(40, 110, k), lerp(-60, 30, k))
        af(a, "r", lerp(40, 110, k), lerp(-60, 30, k))
        HB.look_at(a, (L_STAND[0], L_STAND[1], 0.65), k)
        a._lift += hop(t, s75, 0.25, 0.05)
        S.expr(a, {"angry": 1.0})
    X.zoo_hole(S, 2.0)


def c59_cam(S, t):
    Q = Q59
    if t < Q.s("e5n075"):
        return l_med(S)
    return A_CU


# ---- c60 (대본 컷 22) 도로시가 허니 발 앞에 돌 → "반대라고!!" → "역조공이다." → 사육사 손, 허니 다이빙 → "탈출 습관이야."
DOR_FROM = (80.75, 0.55)
DOR_STOP = (80.3, 0.16)


def c60_pose(S, t):
    Q = Q60
    X = _X()
    night_apt(S)
    a, h = S.adele, S.honey
    d = S.extra["dorothy"]
    peb = S.extra["dorothy_pebble"]
    X.zoo_hole(S, 2.0)
    L = larry_couch(S, t)
    gp = S.V((Z_HONEY[0] + 0.14, Z_HONEY[1] - 0.06, 0.021))
    keeper = Q.e("e5n077") + 0.1
    dive = keeper + 0.55
    pick = dive - 0.25
    if t < dive:
        S.place(h, Z_HONEY[0], Z_HONEY[1], Z_HTURN)
        S.expr(h, {"deadpan": 1.0})
        if t < 0.7:
            HB.look_at(h, (d.root.location.x, d.root.location.y, 0.4) if t > 0.05 else (80.6, 0.5, 0.4), ease(lin(t, 0.1, 0.4)))
        elif t < keeper:
            HB.look_at(h, tuple(gp), ease(lin(t, 0.7, 1.0)))
            HB.lean(h, ease(lin(t, 0.7, 1.0)), 8)
        else:
            HB.look_at(h, (80.6, 0.1, 1.0), ease(lin(t, keeper + 0.1, keeper + 0.25)))
            S.expr(h, {"wide": 0.6, "deadpan": 0.4})
            g = ease(lin(t, pick - 0.15, pick))
            HB.lean(h, g, 35)
    else:
        honey_drop(S, Z_HONEY, (ZHOLE[0], ZHOLE[1]), t, dive, 0.35, Z_HTURN)
    face_h = face_dir(Z_HONEY[0] - DOR_STOP[0], Z_HONEY[1] - DOR_STOP[1])
    if t < 0.6:
        HB.adele_walk(S, d, DOR_FROM, DOR_STOP, -0.4, 0.55, t, rate=2.8, flips=False)
        S.adele_body(roll=0, bob=0)
        d.body.rotation_euler = (0, R(12) * math.sin(t * 2 * PI * 2.8), 0)
    else:
        S.place(d, DOR_STOP[0], DOR_STOP[1], face_h)
        bow = ease(lin(t, 0.6, 0.8)) * (1 - ease(lin(t, 1.0, 1.3)))
        d.body.rotation_euler = (R(30) * bow, 0, 0)
        if t > keeper:
            d.head.rotation_euler = (R(-12), 0, R(-30) * ease(lin(t, keeper, keeper + 0.2)))
    X.dorothy_face(S, t, None, {"smug": 0.4, "neutral": 0.6} if t < keeper else {"shock": 0.8})
    if t < 0.8:
        bt = beak_tip(S, d)
        S.show(peb, tuple(bt.lerp(gp, ease(lin(t, 0.65, 0.8)))), (0, 0, 0.3))
    elif t < pick:
        S.show(peb, tuple(gp), (0, 0, 0.3))
        spark(S, "spark_b", (gp.x - 0.01, gp.y - 0.015, gp.z + 0.015), t, 0.7, 1.2)
    else:
        mp = honey_mouth(S)
        S.show(peb, (mp.x, mp.y, mp.z - 0.005), (0, 0, 0.3))
    if t > keeper - 0.1:
        hand = S.extra["keeper_hand"]
        reach = ease(lin(t, keeper - 0.1, keeper + 0.5)) + 0.25 * ease(lin(t, dive, dive + 0.3))
        p0 = S.V((80.75, -0.1, 1.15))
        p1 = S.V((Z_HONEY[0] + 0.1, Z_HONEY[1] - 0.02, 0.62))
        p = p0.lerp(p1, min(1.25, reach))
        rot = (p1 - p0).normalized().to_track_quat("-Y", "Z").to_euler()
        S.show(hand, tuple(p), tuple(rot), scale=1.0)
    # 아델: "아니야… 반대야!! 반대라고!!" 도리도리 + 날개로 X
    S.place(a, A_WATCH[0], A_WATCH[1], A_WATCH_TURN)
    s76 = Q.s("e5n076")
    shake = math.sin(t * 2 * PI * 4.5) * ease(lin(t, s76 + 0.4, s76 + 0.5))
    a.head.rotation_euler = (0, 0, R(22) * shake)
    k = back(lin(t, s76 + 0.4, s76 + 0.6))
    cross = 0.5 + 0.5 * math.sin(t * 2 * PI * 2.2)
    af(a, "l", lerp(18, 80 + 50 * cross, k), 40 * k)
    af(a, "r", lerp(18, 130 - 50 * cross, k), 40 * k)
    S.expr(a, {"shock": 0.6, "angry": 0.4} if t < Q.s("e5n077") else {"angry": 1.0})
    # 래리: 진심 감탄 (두 앞발 모음)
    s77 = Q.s("e5n077")
    g = ease(lin(t, s77 - 0.1, s77 + 0.2))
    S.L.larry_grab(L, "l", g)
    S.L.larry_grab(L, "r", g)
    larry_arm(L, "l", 70 * g, -25 * g)
    larry_arm(L, "r", 70 * g, -25 * g)


def c60_cam(S, t):
    Q = Q60
    keeper = Q.e("e5n077") + 0.1
    if t < Q.s("e5n076") + 0.35:
        return webcam(S, zoo_cam_med())
    if t < Q.s("e5n077"):            # 아델 CU
        return A_CU
    if t < keeper - 0.1:             # 래리 "역조공이다" (래리 + 아델)
        return L_MED
    if t < Q.s("e5n078"):            # 인서트 와이드: 사육사 손 → 다이빙
        return webcam(S, zoo_cam_wide())
    return TWO_W


# ================================================================ 결말 — 깨알 (밤)
COUCH_POP = (-0.6, 1.62)
TINY_LAND = (-0.92, 0.72)
TABLE_TOP = 0.436
A61 = (-0.22, 1.02)            # 허니를 거꾸로 든 아델
A61H = (0.12, 0.98)            # 거꾸로 들린 허니 (아델 오른쪽: 노트북에 안 가리게)


def cush_pop(S, t, t0):
    c = S.extra["couch_cush_r"]
    if t < t0:
        return
    hx, hy, hz = c["home_loc"]
    x = lin(t, t0, t0 + 0.75)
    c.location = (hx + 0.35 * x, hy - 0.55 * x, hz + 0.55 * math.sin(PI * min(1, x * 1.05)) - 0.42 * ease(lin(t, t0 + 0.55, t0 + 0.75)))
    c.rotation_euler = (R(-200) * ease(x), R(15) * x, 0)


def honey_upside(S, t, x, y, turn, shake=0.0):
    """아델이 거꾸로 들고 털기: 허니 발이 위 (z 0.72), 머리가 아래."""
    h = S.honey
    S.place(h, x, y, turn, 0.74 + 0.04 * shake * math.sin(t * 2 * PI * 6))
    h.root.rotation_euler = (PI, 0, turn + PI)
    HB.arm(h, "l", 170 + 10 * shake * math.sin(t * 40), 25, 10)
    HB.arm(h, "r", 170 - 10 * shake * math.sin(t * 40), 25, 10)
    return h


def c61_pose(S, t):
    Q = Q61
    night_apt(S)
    a, h = S.adele, S.honey
    cush_pop(S, t, 0.0)
    s79 = Q.s("e5n079")
    grab = s79 + 0.35
    tick = Q.e("e5n079") + 0.05
    if t < grab:      # 소파 속에서 쑥 (흙투성이, 볼 불룩)
        rise = back(lin(t, 0.05, 0.4), 1.2)
        S.place(h, COUCH_POP[0], COUCH_POP[1], face_dir(-0.35, -1.0), lerp(-0.45, 0.3, rise))
        HB.arm(h, "l", 160, 25, 10)
        HB.arm(h, "r", 160, 25, 10)
        S.expr(h, {"deadpan": 1.0})
    else:             # 거꾸로 들려 탈탈
        k = ease(lin(t, grab, grab + 0.2))
        shake = 1.0 if t < tick else max(0.0, 1 - lin(t, tick, tick + 0.15))
        honey_upside(S, t, lerp(COUCH_POP[0], A61H[0], k), lerp(COUCH_POP[1], A61H[1], k), face_dir(1, -0.3), shake)
        S.expr(h, {"deadpan": 0.8, "sleepy": 0.2})
        if t > Q.s("e5n081"):
            HB.look_at(h, head_w(S, a), 0.5)
    cheek(S, 1.0)
    if t > 0.05:
        dust(S, "a", (COUCH_POP[0], COUCH_POP[1] - 0.1, 0.42), t, 0.05, dur=0.8, spread=0.35, rise=0.3)
    if t > grab:
        hp = head_w(S)
        crumbs(S, t, (hp.x, hp.y, hp.z + 0.05), spread=0.1, fall=0.3, rate=1.6)
    # 깨알 돌: 털에서 틱 → 커피 테이블
    tiny = S.extra["tiny_pebble"]
    if t > tick - 0.25:
        x = lin(t, tick - 0.25, tick)
        src = head_w(S) if t < tick else S.V((TINY_LAND[0], TINY_LAND[1], TABLE_TOP + 0.5))
        tgt = S.V((TINY_LAND[0], TINY_LAND[1], TABLE_TOP + 0.003))
        p = tgt.copy() if x >= 1 else S.V((lerp(A61H[0], tgt.x, x), lerp(A61H[1] - 0.05, tgt.y, x), lerp(0.25, tgt.z, x * x) + 0.08 * math.sin(PI * x)))
        S.show(tiny, tuple(p))
        spark(S, "spark_a", (p.x, p.y - 0.003, p.z + 0.004), t, 0.5 * ease(lin(t, tick, tick + 0.15)), 1.4)
        if t > tick:
            point_light(S, "fill2", (p.x + 0.05, p.y - 0.12, p.z + 0.1), 0.5)
    # 아델: 노트북 앞 → 휙 돌아 달려들어 허니 발목을 잡고 번쩍
    if t < grab:
        turn = lerp(A_WATCH_TURN, face_dir(1.0, 0.6), back(lin(t, 0.05, 0.3)))
        S.place(a, A_WATCH[0], A_WATCH[1], turn)
        S.expr(a, {"shock": 0.7, "angry": 0.3})
        af(a, "l", 60, 30)
        af(a, "r", 60, 30)
    else:
        S.place(a, A61[0], A61[1], face_dir(0.85, -0.45))
        S.expr(a, {"angry": 1.0} if t < tick else ({"wide": 0.7, "sleepy": 0.3} if t < Q.s("e5n081") else {"sleepy": 0.5, "deadpan": 0.5}))
        k = ease(lin(t, grab, grab + 0.15))
        sh = math.sin(t * 2 * PI * 6) * (1.0 if t < tick else 0.0)
        af(a, "l", lerp(60, 150, k) + 8 * sh, 25)
        af(a, "r", lerp(60, 150, k) - 8 * sh, 25)
        S.adele_body(lift=0.03 * abs(sh))
        if t > tick:
            HB.look_at(a, (TINY_LAND[0], TINY_LAND[1], TABLE_TOP), ease(lin(t, tick, tick + 0.2)))


def c61_cam(S, t):
    Q = Q61
    tick = Q.e("e5n079") + 0.05
    if t < tick:
        return Cam((-0.3, -0.6, 0.85), (-0.2, 1.2, 0.5), 27)
    if t < Q.s("e5n080") + 0.4:     # 인서트: 테이블 위 깨알 돌
        return Cam((TINY_LAND[0] - 0.06, TINY_LAND[1] - 0.2, TABLE_TOP + 0.07), (TINY_LAND[0], TINY_LAND[1], TABLE_TOP + 0.01), 55)
    return Cam((-0.12, -0.32, 0.82), (-0.05, 1.0, 0.55), 30)


# ---- c62 (대본 컷 24) 소파에 나란히, 흙 떨어짐: "나 때문에." / "흙 맛있었어." / "왕복으로 팠잖아." / "두 번 맛있었어."
ADELE_SOFA = (-1.2, 1.58)
HONEY_SOFA = (-0.74, 1.6)
A_SOFA_TURN = R(14)
H_SOFA_TURN = R(-14)


def sofa_pair(S):
    a, h = S.adele, S.honey
    HB.adele_sit_at(S, a, ADELE_SOFA[0], ADELE_SOFA[1], 0.45, A_SOFA_TURN)
    HB.sit_at(S, h, HONEY_SOFA[0], HONEY_SOFA[1], 0.47, H_SOFA_TURN)
    S.expr(h, {"deadpan": 1.0})
    return a, h


def couch_fill(S):
    _X().fill(S, (-0.45, 0.4, 1.35), (-1.0, 1.6, 0.7), 18.0, (1.0, 0.9, 0.8), 0.9)


def c62_pose(S, t):
    Q = Q62
    night_apt(S, laptop=False)
    a, h = sofa_pair(S)
    couch_fill(S)
    cheek(S, 1.0)
    S.bpy.context.view_layer.update()
    hp = h.hips.matrix_world.translation
    crumbs(S, t, (hp.x, hp.y - 0.04, hp.z + 0.28), spread=0.14, fall=0.25)
    s83, s85 = Q.s("e5n083"), Q.s("e5n085")
    # 아델: 허니를 안 보고 작게 (앞만) → "왕복으로 팠잖아." 에서 허니 쪽을 봄
    look = ease(lin(t, Q.s("e5n084"), Q.s("e5n084") + 0.3))
    a.head.rotation_euler = (R(6), 0, R(-15) * (1 - look) + R(40) * look)
    af(a, "l", 8)
    af(a, "r", 8)
    S.expr(a, {"sleepy": 0.6, "deadpan": 0.4} if t < s85 else {"deadpan": 0.7, "sleepy": 0.3})
    # 허니: 앞만 보고 같은 톤
    HB.head(h, turn=-20 * ease(lin(t, s83 - 0.2, s83 + 0.1)))
    if talking(Q, "e5n085", t, 0.2):
        HB.arm(h, "r", 40, 20, 60, amt=gesture(Q, "e5n085", t))   # 손가락 두 개 대신 앞발 듦


SOFA_TWO = Cam((-0.97, 0.25, 1.0), (-0.97, 1.6, 0.92), 30)    # 소파 투샷 (소파 위에 선 아델 머리까지)


def c62_cam(S, t):
    Q = Q62
    two = SOFA_TWO
    if t < Q.s("e5n083"):
        return two
    if t < Q.s("e5n084"):          # 허니 CU
        return Cam((-0.62, 0.68, 0.9), (-0.74, 1.6, 0.86), 42)
    if t < Q.s("e5n085"):          # 아델 CU (서 있는 아델 머리까지)
        return Cam((-1.28, 0.55, 1.08), (-1.2, 1.58, 1.02), 40)
    return two


# ---- c63 (대본 컷 25) "너 가져. ……남는 거야." / "먹지 마…" ×3 / 가죽 주름 "자리 많아." / 내레이션 / "맨날 있어?!"
PEB_START = (-1.06, 1.48)
PEB_MID = (-0.95, 1.48)
SEAT_Z = 0.47


def c63_pose(S, t):
    Q = Q63
    night_apt(S, laptop=False)
    a, h = sofa_pair(S)
    cheek(S, 1.0)
    tiny = S.extra["tiny_pebble"]
    s86, s87, s88, s89, s90 = (Q.s(x) for x in ("e5n086", "e5n087", "e5n088", "e5n089", "e5n090"))
    grab0 = s86 + 0.9
    lift0 = s87
    stop = Q.e("e5n087") - 0.1
    tuck0 = stop + 0.15
    tuck1 = s88 + 0.2
    # 아델: 고개 돌린 채 날개 끝으로 깨알 돌을 슬쩍 → '먹지 마' 곁눈질 (기도)
    side = ease(lin(t, s87 - 0.2, s87 + 0.1)) * (1 - ease(lin(t, s89, s89 + 0.3)))
    a.head.rotation_euler = (R(-4), 0, R(-35) * (1 - side) + R(35) * side)
    push = ease(lin(t, 0.2, grab0 - 0.1))
    k = ease(lin(t, 0.0, 0.25)) * (1 - ease(lin(t, grab0, grab0 + 0.25)))
    HB.adele_pose_point(a, "r", (lerp(PEB_START[0], PEB_MID[0], push), 1.48, SEAT_Z), k, look=False)
    pray = ease(lin(t, s87 - 0.1, s87 + 0.2)) * (1 - ease(lin(t, s89 - 0.2, s89)))
    if pray > 0:
        HB.adele_flip_aim(a, "l", (0.7, -0.5, 0.4), face=(0, -1, 0), amt=pray)
        HB.adele_flip_aim(a, "r", (0.7, -0.5, 0.4), face=(0, -1, 0), amt=pray)
    else:
        af(a, "l", 8)
    S.expr(a, {"sleepy": 0.5, "deadpan": 0.5} if t < s87 else ({"shock": 0.4, "sleepy": 0.6} if t < s89 else {"sleepy": 0.6, "neutral": 0.4}))
    pp = S.V(PEB_START).lerp(S.V(PEB_MID), push)
    peb = S.V((pp.x, pp.y, SEAT_Z))
    # 허니: 집어서 입 앞까지 → 멈춤 → 목덜미 가죽 주름에
    if t > grab0 - 0.2:
        mp = honey_mouth(S, 0.15)
        src = hloc(S, (PEB_MID[0], PEB_MID[1], SEAT_Z + 0.03))
        dst = hloc(S, tuple(mp + S.V((0, 0, -0.015))))
        if t < lift0:
            g = ease(lin(t, grab0 - 0.2, grab0 + 0.1))
            HB.reach(h, "l", tuple(src), pole=(1.0, 0.3, -0.6), amt=g)
            HB.head(h, up=-25 * g, turn=20 * g)
        elif t < tuck0:
            u = ease(lin(t, lift0, lift0 + 0.5))
            HB.reach(h, "l", tuple(src.lerp(dst, u)), pole=(1.0, 0.3, -0.8))
            HB.head(h, up=-25 * (1 - u), turn=20 * (1 - u))
        else:
            nape = hloc(S, tuple(honey_nape(S)))
            u = ease(lin(t, tuck0, tuck1))
            out = ease(lin(t, tuck1 + 0.2, tuck1 + 0.6))
            HB.reach(h, "l", tuple(dst.lerp(nape, u)), pole=(1.0, 0.0, -0.3), amt=1 - out)
            HB.head(h, turn=15 * (1 - out), up=-10 * (1 - out))
        S.bpy.context.view_layer.update()
        if t > grab0 + 0.1:
            peb = h.hand_l.matrix_world @ S.V((0, -0.025, -0.01))
    if lift0 + 0.45 < t < stop:          # 입 벌림 (먹을 듯) → 멈춤
        S.talk_override(h, 0.7 * ease(lin(t, lift0 + 0.45, lift0 + 0.6)))
    if t < tuck1:
        S.show(tiny, tuple(peb))
        spark(S, "spark_a", (peb.x, peb.y - 0.004, peb.z + 0.004), t, 0.9 * (1 - ease(lin(t, tuck1 - 0.2, tuck1))), 1.5)
    if s88 <= t < s89:
        S.expr(h, {"deadpan": 0.5, "sleepy": 0.5})
    if t > s89:            # 내레이션: 둘 다 멈춤, 앞을 봄
        S.expr(h, {"deadpan": 0.7, "sleepy": 0.3})
        HB.arms_crossed(h, HB.env(t, s89 + 0.3, None))
    if t > s90 - 0.1:      # 천장(내레이터)을 노려봄
        k = back(lin(t, s90 - 0.1, s90 + 0.1))
        a.head.rotation_euler = (R(-38) * k, 0, R(10) * k)
        af(a, "l", lerp(8, 80, k), 25 * k)
        af(a, "r", lerp(8, 80, k), 25 * k)
        a._lift += hop(t, s90 - 0.1, 0.25, 0.06)
        a._tilt += R(-8) * k
        S.expr(a, {"angry": 1.0})
    if s87 - 0.1 <= t < s88:
        _X().fill(S, (-0.75, 1.0, 0.95), tuple(honey_mouth(S)), 10.0, (1.0, 0.88, 0.75), 0.4)
    else:
        couch_fill(S)


def c63_cam(S, t):
    Q = Q63
    s87, s88, s89, s90 = Q.s("e5n087"), Q.s("e5n088"), Q.s("e5n089"), Q.s("e5n090")
    if t < s87 - 0.1:              # 아델 + 날개 끝 + 돌
        return Cam((-0.62, 0.45, 0.98), (-1.0, 1.55, 0.78), 32)
    if t < s88 - 0.2:              # CU 허니 입 앞 / 곁눈질 아델 교차
        if (t - s87) % 1.3 < 0.75:
            return Cam((-0.66, 0.85, 0.86), (-0.76, 1.6, 0.84), 40)
        return Cam((-1.3, 0.62, 1.08), (-1.18, 1.58, 1.02), 40)
    if t < s89:
        return Cam((-0.66, 0.85, 0.86), (-0.76, 1.6, 0.84), 38)
    z = ease(lin(t, s89, s90))
    return Cam(vlerp(SOFA_TWO.loc, (-0.97, 0.35, 1.02), z), SOFA_TWO.target, lerp(30, 31, z))


# ================================================================ 태그 — 노크 (밤)
LARRY_WIN = (1.12, 2.68)
DOOR_PT = (-2.6, 0.6, 0.8)
A64_DOOR = (-2.25, 0.05)         # 문 열어 주고 비켜선 아델 (문 손잡이 쪽, 문 반경 밖)
DOR_IN = (-2.75, 0.62)
DOR64 = (-0.74, 1.2)            # 허니 앞 (소파 앞, 관객 쪽 3/4)
DOR_STEP = (-2.25, 0.78)        # 문간에서 들어온 걸음 끝
A64 = (0.2, 0.62)               # 구멍 옆 아델 (태그 내내)


def c64_pose(S, t):
    Q = Q64
    X = _X()
    s92, s93 = Q.s("e5n092"), Q.s("e5n093")
    door_t = Q.e("e5n091") + 0.1
    door = back(lin(t, door_t, door_t + 0.4), 1.0) * (1 - ease(lin(t, s92 - 0.3, s92)))
    night_apt(S, dig=1.0, window=0.28, laptop=False)
    X.SA.open_door(S.sd, door)
    a, h, d = S.adele, S.honey, S.extra["dorothy"]
    # 허니: 소파 (볼 불룩) — 도로시를 봄 → 꿀꺽
    HB.sit_at(S, h, HONEY_SOFA[0], HONEY_SOFA[1], 0.47, H_SOFA_TURN)
    gulp = s93 - 0.35
    cheek(S, 1.0 - ease(lin(t, gulp, gulp + 0.12)))
    S.expr(h, {"deadpan": 1.0})
    HB.look_at(h, DOOR_PT if t < s92 - 0.2 else head_w(S, d), 0.8)
    if gulp < t < gulp + 0.2:
        HB.head(h, up=10 * math.sin(PI * lin(t, gulp, gulp + 0.2)))
    # 래리: 창틀에 걸터앉아 얼어붙음
    L = S.larry
    S.place(L, LARRY_WIN[0], LARRY_WIN[1] - 0.05, face_dir(-0.4, -1.0), 0.66)
    S.L.larry_pose(L, "upright")
    S.L.larry_grab(L, "l", 1.0)
    S.L.larry_grab(L, "r", 1.0)
    L.neck.rotation_euler.z += R(35) * ease(lin(t, 0.0, 0.2))
    # 도로시: 문간 → 아델을 지나쳐 허니 앞
    if t < door_t + 0.3:
        S.place(d, DOR_IN[0] - 0.4, DOR_IN[1], face_dir(1, 0))
    elif t < s92 - 0.15:      # 문간에서 몇 걸음 들어옴 (아델을 그냥 지나침) — 컷이 바뀌면 이미 허니 앞
        HB.adele_walk(S, d, DOR_IN, DOR_STEP, door_t + 0.2, s92 - 0.1, t, rate=2.8, flips=False)
        S.adele_body(roll=0.0, bob=0.0)       # adele_step 이 아델 몸 값을 건드리므로 되돌림
        d.body.rotation_euler = (0, R(10) * math.sin(t * 2 * PI * 2.8), 0)
    else:
        S.place(d, DOR64[0], DOR64[1], face_dir(HONEY_SOFA[0] - DOR64[0] + 0.1, HONEY_SOFA[1] - DOR64[1]))
        if t > s92 + 1.0:      # "책임져." 날개로 허니를 가리킴
            HB.adele_pose_point(d, "r", head_w(S, h), back(lin(t, s92 + 1.0, s92 + 1.2)), look=False)
    X.dorothy_face(S, t, CUT64, {"deadpan": 0.7, "smug": 0.3} if t < s93 else {"wide": 0.4, "smug": 0.6}, CLOCK, dirt=0.6)
    # 아델: 문 열어 주고 (도로시가 지나침) → 구멍 옆으로 (다음 컷 자리)
    if t < s92 - 0.2:
        S.place(a, A64_DOOR[0], A64_DOOR[1], face_dir(0.35, -1.0))
        af(a, "l", 30)
        af(a, "r", 30)
        S.expr(a, {"wide": 0.8, "shock": 0.2})
        if t > door_t + 0.4:
            HB.look_at(a, head_w(S, d), 0.9)
    else:
        S.place(a, A64[0], A64[1], face_dir(-0.9, 0.35))
        HB.look_at(a, head_w(S, d), 0.9)
        S.expr(a, {"shock": 0.5, "wide": 0.5})
        af(a, "l", 25)
        af(a, "r", 25)
    if t > Q.s("e5n091") - 0.3:
        X.fill(S, (0.6, 1.8, 1.2), (LARRY_WIN[0], LARRY_WIN[1], 1.0), 20.0, (1.0, 0.85, 0.7), 0.5)
    # 구멍 옆 팻말
    S.show(rent_sign(S), (SIGN[0], SIGN[1], -0.03), (0, 0, R(-6)))


def c64_cam(S, t):
    Q = Q64
    s92, s93 = Q.s("e5n092"), Q.s("e5n093")
    door_t = Q.e("e5n091") + 0.1
    if t < door_t:                      # 창틀 래리
        return Cam((0.62, 1.42, 0.98), (1.1, 2.6, 1.05), 34)
    if t < s92 - 0.15:                  # 와이드 현관: 흙투성이 도로시
        return Cam((-1.5, -0.6, 0.82), (-2.4, 0.75, 0.42), 26)
    if t < s93 - 0.5:                   # 도로시 + 허니 (도로시 어깨 너머)
        return Cam((-0.35, 0.35, 0.75), (-0.72, 1.45, 0.6), 30)
    return Cam((-0.55, 0.72, 0.9), (-0.74, 1.6, 0.78), 42)      # CU 허니 꿀꺽 (도로시 머리 너머)


# ---- c65 (대본 컷 27) "……멋있어." / "상관없어." / "더 멋있어."
def c65_pose(S, t):
    Q = Q65
    X = _X()
    night_apt(S, dig=1.0, window=0.28, laptop=False)
    a, h, d = S.adele, S.honey, S.extra["dorothy"]
    HB.sit_at(S, h, HONEY_SOFA[0], HONEY_SOFA[1], 0.47, H_SOFA_TURN)
    S.expr(h, {"deadpan": 1.0})
    HB.look_at(h, head_w(S, d), 0.6)
    if talking(Q, "e5n095", t, 0.2):
        HB.arms_crossed(h, gesture(Q, "e5n095", t))
    if t > Q.e("e5n095"):
        HB.arms_crossed(h, 1.0)
        HB.look_at(h, (0, -2, 0.8), 0.3)
    S.place(d, DOR64[0], DOR64[1], face_dir(HONEY_SOFA[0] - DOR64[0] + 0.1, HONEY_SOFA[1] - DOR64[1]))
    sway = math.sin(t * 2 * PI * 0.8)
    d.body.rotation_euler = (0, R(4) * sway, 0)
    if t > Q.s("e5n096"):
        HB.adele_flip_aim(d, "l", (0.7, -0.5, 0.4), face=(0, -1, 0), amt=ease(lin(t, Q.s("e5n096"), Q.s("e5n096") + 0.2)))
        HB.adele_flip_aim(d, "r", (0.7, -0.5, 0.4), face=(0, -1, 0), amt=ease(lin(t, Q.s("e5n096"), Q.s("e5n096") + 0.2)))
    X.dorothy_face(S, t, CUT65, {"wide": 0.6, "smug": 0.4}, CLOCK, dirt=0.6)
    S.place(a, A64[0], A64[1], face_dir(-0.9, 0.35))
    S.expr(a, {"shock": 0.7, "wide": 0.3})
    af(a, "l", 25)
    af(a, "r", 25)
    S.show(rent_sign(S), (SIGN[0], SIGN[1], -0.03), (0, 0, R(-6)))
    if Q.s("e5n094") - 0.2 < t < Q.s("e5n095") or t > Q.s("e5n096") - 0.2:
        X.fill(S, (-0.3, 0.4, 0.9), (DOR64[0], DOR64[1], 0.55), 14.0, (1.0, 0.9, 0.85), 0.5)
        # 눈 반짝 (도로시 눈앞 작은 별)
        S.bpy.context.view_layer.update()
        e = d.head.matrix_world @ S.V((0.03, -0.06, 0.03))
        spark(S, "spark_b", (e.x, e.y, e.z), t, 0.35, 2.5)


def c65_cam(S, t):
    Q = Q65
    dor = Cam((-0.42, 1.52, 0.78), (-0.76, 1.18, 0.52), 34)    # CU 도로시 (허니 어깨 너머)
    hon = Cam((-0.55, 0.72, 0.9), (-0.74, 1.6, 0.78), 42)
    if t < Q.s("e5n095") - 0.05:
        return dor
    if t < Q.s("e5n096") - 0.05:
        return hon
    return dor


# ---- c66 (대본 컷 28) 널빤지 기절 → 구멍 속으로 → 사르코 소파 (오버헤드) → "그거 내 돌이야?" "내 머리야!!" → 허니 카메라 응시
A66 = (0.32, 0.02)              # 태그 와이드: 구멍(뒤)을 등지고 선 아델 → 뒤로 넘어가 구멍 속으로


def c66_pose(S, t):
    Q = Q66
    X = _X()
    s97, s98, s99, s100 = (Q.s(x) for x in ("e5n097", "e5n098", "e5n099", "e5n100"))
    fall0 = s97 + 0.1
    sink = fall0 + 0.45
    gone = sink + 0.35
    over = s98 + 0.2                # 오버헤드 컷
    turn_t = Q.e("e5n100") + 0.35    # 허니 카메라 응시
    night_apt(S, dig=1.0, window=0.28, laptop=False)
    a, h, d = S.adele, S.honey, S.extra["dorothy"]
    _basement(S)
    pit_visible(S, t < over)
    HB.sit_at(S, h, HONEY_SOFA[0], HONEY_SOFA[1], 0.47, H_SOFA_TURN)
    HB.arms_crossed(h, 1.0)
    S.expr(h, {"deadpan": 1.0})
    S.place(d, DOR64[0], DOR64[1], face_dir(HONEY_SOFA[0] - DOR64[0] + 0.1, HONEY_SOFA[1] - DOR64[1]))
    X.dorothy_face(S, t, None, {"wide": 0.5, "smug": 0.5}, CLOCK, dirt=0.6)
    if t < over:
        HB.look_at(h, (DIG[0], DIG[1], 0.2), ease(lin(t, sink, sink + 0.3)))
    if t > turn_t - 0.1:        # 버튼: 천천히 카메라
        cam = c66_cam(S, turn_t + 0.5)
        HB.look_at(h, cam.loc, ease(lin(t, turn_t, turn_t + 1.0)))
        h._force_blink = 0.0
        X.fill(S, (-0.62, 0.95, 1.05), tuple(head_w(S)), 22.0, (1.0, 0.9, 0.8), 0.6)
    sign = rent_sign(S)
    sign_home = S.V((SIGN[0], SIGN[1], -0.03))
    # 아델
    if t < over:
        if t < fall0:
            S.place(a, A66[0], A66[1], face_dir(A66[0] - DIG[0], A66[1] - DIG[1]))   # 구멍을 등지고 관객 쪽을 봄
            k = back(lin(t, 0.0, 0.15))
            af(a, "l", lerp(25, 150, k))
            af(a, "r", lerp(25, 150, k))
            S.expr(a, {"shock": 1.0})
            a.head.rotation_euler = (R(-30) * k, 0, 0)
            S.show(sign, tuple(sign_home), (0, 0, R(-6)))
        else:
            # 뒤로 널빤지 → 구멍 쪽으로 미끄러져 쑥
            f = lin(t, fall0, sink) ** 2
            slide = ease(lin(t, sink - 0.1, gone))
            back_dir = S.V((DIG[0] - A66[0], DIG[1] - A66[1], 0)).normalized()
            px = A66[0] + back_dir.x * 0.12 * f + (DIG[0] - A66[0]) * slide
            py = A66[1] + back_dir.y * 0.12 * f + (DIG[1] - A66[1]) * slide
            turn = face_dir(-back_dir.x, -back_dir.y)
            S.place(a, px, py, turn, -1.0 * ease(lin(t, sink, gone)) ** 1.5)
            S.adele_body(tilt=-R(88) * f, lift=0.08 * f)
            af(a, "l", 150 - 140 * ease(lin(t, fall0, fall0 + 0.1)))
            af(a, "r", 150 - 140 * ease(lin(t, fall0, fall0 + 0.1)))
            S.expr(a, {"shock": 1.0})
            # 팻말도 같이 빨려 들어감
            sp = sign_home.lerp(S.V((DIG[0], DIG[1], -0.6)), ease(lin(t, sink, gone + 0.1)))
            S.show(sign, tuple(sp), (R(-70) * ease(lin(t, sink, gone)), 0, R(-6)))
    else:
        # 사르코 소파에 누운 아델: 멍하게 위를 봄, 화면 밖 반사광
        bx, by, bz = BASE
        S.place(a, bx + 0.0, by + 0.0, R(18) + PI, bz + 0.44)
        a.root.rotation_euler = (R(-82), 0, R(18) + PI)
        a.head.rotation_euler = (R(10), 0, R(8) * math.sin(t * 1.3))
        af(a, "l", 35, 10)
        af(a, "r", 55, -10)
        S.expr(a, {"sleepy": 0.55, "wide": 0.45})
        a._force_blink = None
        S.show(sign, (bx + 0.32, by - 0.18, bz + 0.45), (R(-90), 0, R(40)))
        pulse = 0.85 + 0.15 * math.sin(t * 4)
        point_light(S, "glint", (bx - 0.25, by - 0.35, bz + 0.8), 9.0 * pulse, (1.0, 0.97, 0.88))
        if t > s100 - 0.1:
            point_light(S, "glint", (bx - 0.2, by - 0.3, bz + 0.75), 14.0 * pulse, (1.0, 0.97, 0.88))


def c66_cam(S, t):
    Q = Q66
    s98 = Q.s("e5n098")
    over = s98 + 0.2
    turn_t = Q.e("e5n100") + 0.35
    if t < over:                    # 와이드: 아델 + 구멍 + 소파
        return Cam((0.06, -1.02, 0.9), (0.0, 0.9, 0.4), 26)
    if t < turn_t - 0.15:           # 구멍 위에서 내려다봄 (사르코 소파의 아델)
        return Cam((BASE[0] + 0.02, BASE[1] - 0.06, CEIL_Z + 0.75), (BASE[0], BASE[1] + 0.06, 0.3), 38)
    return Cam((-0.55, 0.72, 0.9), (-0.74, 1.6, 0.78), 42)      # CU 허니 → 카메라 응시


# ================================================================ CUTS
def _cut(id, Qx, pose, cam, light, sfx=(), music=(), note=""):
    return Cut(id, Qx.dur, pose, cam, light=light, lines=Qx.lines, cues=Qx.cues, sfx=list(sfx), music=list(music), note=note)


CUT64 = _cut("c64", Q64, c64_pose, c64_cam, "night",
             sfx=[(Q64.e("e5n091") + 0.1, "creak"), (Q64.s("e5n093") - 0.35, "gulp")],
             note="창틀 래리 '누가 노크를 해?' → 흙투성이 도로시 → 책임져 → 꿀꺽 '……먹었어.'")
CUT65 = _cut("c65", Q65, c65_pose, c65_cam, "night", note="멋있어 / 상관없어 / 더 멋있어")

CUTS = [
    _cut("c50", Q50, c50_pose, c50_cam, "day", music=[(0.0, "bumper")],
         note="범퍼1: 브라운스톤 외경(낮) + LAUNDROMAT 네온 / 주인 프리랩 '건조기에 돌 넣지 마!'"),
    _cut("c51", Q51, c51_pose, c51_cam, "day",
         sfx=[(0.0, "dryer_tumble", Q51.dur)] + thumps(0.0, Q51.dur) + [(C51_IN, "door_slam")],
         note="땀범벅 아델 / 청혼반지예요! / 반지도 / 습해?! / 세탁기 속 '아… 시원해…'"),
    _cut("c52", Q52, c52_pose, c52_cam, "day",
         sfx=[(0.0, "dryer_tumble", Q52.dur)] + [(C52_BANG + i * 0.22, "thud") for i in range(4)] +
             [(C52_POP, "door_slam"), (C52_POP + 0.3, "thud"), (C52_POP + 0.55, "thud")],
         note="펭귄도 넣지 마!! → 건조기 쾅쾅 → 문 펑, 솜사탕 허니 데굴데굴 → 건조기가 오소리를 낳았어!!"),
    _cut("c53", Q53, c53_pose, c53_cam, "day",
         sfx=[(Q53.s("e5n053") - 0.05, "door_slam")],
         note="펭귄 있네. 도착. / 그 펭귄 나야!! / 왕복으로 / 섬유유연제."),
    _cut("c54", Q54, c54_pose, c54_cam, "day",
         sfx=[(0.1, "camera_beep")],
         note="매크로 깨알 돌 / 어디? 여기. 안 보여. / 사랑은 원래 안 보여!"),
    _cut("c55", Q55, c55_pose, c55_cam, "day",
         sfx=[(Q55.e("e5n064") - 0.05, "whoosh"), (Q55.e("e5n064") + 0.42, "door_slam"),
              (Q55.e("e5n064") + 0.6, "dryer_tumble", Q55.dur - Q55.e("e5n064") - 0.6)],
         note="목덜미 가죽 주름에 깨알 돌 / 그게 목표야 → 건조기 다이빙, 혼자 돎 / ……오소리도 넣지 마 / 제 발로!!"),
    _cut("c56", Q56, c56_pose, c56_cam, "night", music=[(0.0, "bumper")],
         note="범퍼2: 브라운스톤 외경(밤) + 노트북 불빛 창 / 아델 프리랩 '비켜! 펭귄 지나간다!!'"),
    _cut("c57", Q57, c57_pose, c57_cam, "night",
         sfx=[(0.0, "slide_down"), (C57_POP, "metal_slide", 0.3), (C57_POP + 0.9, "box_thud")],
         music=[(0.0, "tension_cue")],
         note="배로 터보건 → 래리 발밑 통과 → 팝콘 폭발 / 내 팝콘! 3일 숙성이야!"),
    _cut("c58", Q58, c58_pose, c58_cam, "night",
         sfx=[(0.0, "pebble_clatter"), (0.36, "whoosh"), (Q58.s("e5n070"), "scrub", 2.5)],
         note="인서트: 펭귄사 바닥에서 허니 / 들어갔다!! / 목! 겨드랑이! / 엉덩이에 5달러 / 거긴 엉덩이야!! / 땄다"),
    _cut("c59", Q59, c59_pose, c59_cam, "night", note="왜 같이 긁어? / 공감 능력이야!!"),
    _cut("c60", Q60, c60_pose, c60_cam, "night",
         sfx=[(0.8, "peck"), (Q60.e("e5n077") + 0.1, "whoosh"), (Q60.e("e5n077") + 0.65, "slide_down")],
         note="도로시가 허니 발 앞에 돌 / 반대라고!! / 역조공이다 / 사육사 손 → 다이빙 / 탈출 습관이야"),
    _cut("c61", Q61, c61_pose, c61_cam, "night",
         sfx=[(0.0, "wood_crack"), (0.05, "whoosh"), (0.75, "thud"), (Q61.s("e5n079") + 0.35, "scrub", 1.2),
              (Q61.e("e5n079") + 0.05, "peck")],
         note="쿠션 펑, 볼 불룩 흙투성이 허니 / 거꾸로 털기 / 틱 — 깨알 돌 / 그거 내 돌이야? / 응. 못 줬어."),
    _cut("c62", Q62, c62_pose, c62_cam, "night", note="소파에 나란히, 흙 떨어짐 / 흙 맛있었어 / 두 번 맛있었어"),
    _cut("c63", Q63, c63_pose, c63_cam, "night",
         sfx=[(Q63.s("e5n088") - 0.3, "peck"), (Q63.e("e5n090") + 0.3, "knock"), (Q63.e("e5n090") + 0.6, "knock")],
         music=[(Q63.s("e5n089") - 0.2, "sad_cue")],
         note="너 가져 남는 거야 / 먹지 마×3 / 자리 많아 / 내레이션 / 맨날 있어?! / 똑, 똑"),
    CUT64,
    CUT65,
    _cut("c66", Q66, c66_pose, c66_cam, "night",
         sfx=[(Q66.s("e5n097") + 0.55, "slide_down"), (Q66.s("e5n097") + 0.95, "thud")],
         music=[(Q66.e("e5n100") + 0.6, "tag_outro")],
         note="널빤지 기절 → 월세 구멍으로 쑥 / 또 내 소파야?! / 그거 내 돌이야? / 내 머리야!! / 허니 카메라 응시"),
]
