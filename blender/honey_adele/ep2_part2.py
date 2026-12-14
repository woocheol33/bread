"""2화 — The One With the Porch Pirate (택배 도둑) · 2막 + 태그 (c50~).

새 대본(/home/user/dejalal/series/ep2.md) 범퍼 ②(1:20.4) 부터 끝까지. 대사 e2n045~e2n096.
ep2_cuts.py 가 `from ep2_part2 import CUTS as CUTS2` 로 이어 붙인다.

이 파일은 ep2_cuts 에 의존하지 않는다 (공용 헬퍼는 가능하면 ep2_cuts 것을 쓰고, 없으면 여기 정의).
에셋은 ep2_kit.build_all(S) (ep2_cuts.setup) 이 만든 것(계단 세트 x+40, 거북, 먼지, 핫소스)에 더해
이 파일이 '처음 쓸 때' 만드는 2막 전용 에셋(_p2): 바닥/천장 구멍 데칼, 금, 밧줄, 시리얼, 꿀단지, 구덩이(무너진 바닥 밑),
택배 산, 출입금지 테이프 — 모두 kit_reset 이 매 프레임 집(대부분 무대 밖)으로 되돌린다.

연속성 (2막 거실, 밤):
  HOLE (0.72, 0.30)   허니 구멍(=1막 마지막 '엘리베이터' 구멍) — 천장 구멍이 바로 위.
  냉장고: 오른쪽 앞 (앞면 x=1.88, y -1.32..-0.52). c54 에서 문이 뜯기고 앞으로 엎어진다.
  c55 바닥 붕괴 → c56~c59 구덩이(무너진 바닥 밑, z=-PIT) = 거북 굴. 래리는 창턱(뒷벽 오른쪽 창)에서 내려다본다.
  태그 c61~c62: 바닥 없는 거실, 현관문 앞 바닥 띠에 둘이 걸터앉음. 구덩이에 뒤집힌 소파/엎어진 냉장고/거북.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, wobble, hop  # noqa: E402
import honey_biped as HB  # noqa: E402
from mathutils import Vector, Matrix, Euler  # noqa: E402

R = math.radians
VOICE = "/home/user/dejalal/build/ep2/voice"

# ---------------------------------------------------------------- 공용 (ep2_cuts 에 있으면 그것을 쓴다)
_DUR = {}


def D(lid):
    if lid not in _DUR:
        try:
            import soundfile as sf
            i = sf.info(f"{VOICE}/{lid}.wav")
            _DUR[lid] = i.frames / i.samplerate
        except Exception:
            _DUR[lid] = 1.5
    return _DUR[lid]


def seq(t0, items):
    """[(lid, gap_before)] → ([(lid, start)], {lid: (start, end)}, end)."""
    out, tab, t = [], {}, t0
    for lid, gap in items:
        t += gap
        out.append((lid, round(t, 2)))
        tab[lid] = (round(t, 2), round(t, 2) + D(lid))
        t = round(t, 2) + D(lid)
    return out, tab, t


def K():
    import ep2_kit
    return ep2_kit


def cam_push(c0, c1, x):
    return Cam(vlerp(c0.loc, c1.loc, x), vlerp(c0.target, c1.target, x), lerp(c0.lens, c1.lens, x), c1.fstop, c1.focus)


def shake(c, t, t0, amp=0.03, dur=0.6, hz=17.0):
    """카메라 흔들림 (충격)."""
    if t < t0 or t > t0 + dur:
        return c
    k = amp * (1 - (t - t0) / dur) ** 2
    dx = k * math.sin((t - t0) * hz * 6.28)
    dz = k * math.cos((t - t0) * hz * 5.1)
    return Cam((c.loc[0] + dx, c.loc[1], c.loc[2] + dz), (c.target[0] + dx, c.target[1], c.target[2] + dz), c.lens)


def cams_at(t, plan):
    """plan = [(t_start, cam_or_fn)] → t 에 해당하는 카메라 (시간순)."""
    cur = plan[0][1]
    for ts, c in plan:
        if t >= ts:
            cur = c
    return cur(t) if callable(cur) else cur


def head_pt(rig):
    p = HB.world_matrix(rig.head).translation
    return (p.x, p.y, p.z)


# ---------------------------------------------------------------- 무대 상수
HOLE = (0.95, -1.7)              # 허니 구멍 (바닥) — 천장 구멍 바로 아래
CEIL_Z = 2.95
FR_X = 1.88                      # 냉장고 앞면 x
FR_Y0, FR_Y1 = -1.32, -0.52      # 냉장고 y 범위 (경첩 = y1)
PIT = 1.45                       # 무너진 바닥 깊이
PZ = -PIT                        # 구덩이 바닥 z
SILL = (1.15, 2.6, 0.72)         # 비상계단 창턱
LARRY_HEAD_W = (1.15, 2.35, 1.0)
STRIP_X = -2.0                   # 태그: 현관 앞 남은 바닥 띠 끝 x

H_IN_HOLE_TURN = face_dir(0.6, -0.8)      # 구멍 속 허니 → 아델(오른쪽 앞) + 카메라
A1 = (1.62, -1.55)                           # 아델 (냉장고 문 앞)
A1_TURN = face_dir(-0.8, -0.6)


# ================================================================ 2막 전용 에셋 (처음 쓸 때 생성)
def _mat(name, col, rough=0.8, emit=None):
    import animals as A
    m = A.principled(name, col, rough=rough)
    if emit:
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Emission Color"].default_value = (*emit[0], 1)
        b.inputs["Emission Strength"].default_value = emit[1]
    return m


def _jag_poly(rx, ry, n, jag, seed):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + rnd.uniform(-jag, jag) * (1.6 if i % 2 else 0.6)
        out.append((rx * r * math.cos(a), ry * r * math.sin(a)))
    return out


def _hole_decal(S, name, rx, ry, seed, z_sign=1):
    """구멍 데칼: 새까만 들쭉날쭉한 판 + 튀어나온 마루 조각 + 흙덩이. 원점 = 구멍 중심 (z=0 면)."""
    import set_apartment as SA
    import animals as A
    M = S.sd["mats"]
    root = A.empty(name, (0, 0, 0))
    dark = _mat("p2_hole_dark", (0.006, 0.004, 0.003), rough=1.0)
    poly = _jag_poly(rx, ry, 26, 0.16, seed)
    ob = SA._prism(name + "_disc", poly, 0.0, 0.0025 * z_sign, [dark])
    ob.parent = root
    rnd = random.Random(seed + 7)
    mat_edge = M["planks"] if z_sign > 0 else M.get("plaster_cream", M["planks"])
    for i in range(16):
        a = 2 * math.pi * (i + rnd.uniform(-0.3, 0.3)) / 16
        px, py = rx * 1.02 * math.cos(a), ry * 1.02 * math.sin(a)
        L = rnd.uniform(0.06, 0.13)
        sp = SA.box(name + "_splinter", (L, rnd.uniform(0.02, 0.045), 0.012), (px, py, 0.006 * z_sign), mat_edge, 0.002, 1,
                    root, rot=(0, R(rnd.uniform(8, 30)) * z_sign, a + R(rnd.uniform(-25, 25))))
    if z_sign > 0:
        dirt = S.sd["mats"]["dirt"]
        for i in range(10):
            a = rnd.uniform(0, 2 * math.pi)
            r = rnd.uniform(1.05, 1.35)
            A.sphere(name + "_clod", rnd.uniform(0.012, 0.03), dirt, (rx * r * math.cos(a), ry * r * math.sin(a), 0.004),
                     root, scale=(1, 1, 0.5))
    return root


def _p2(S):
    G = S.extra.get("p2")
    if G is not None:
        return G
    import bpy
    import animals as A
    import set_apartment as SA
    import props as P
    import assets_ep2 as E
    k = K()
    G = {}
    M = S.sd["mats"]
    # ---- 바닥/천장 구멍
    G["hole"] = k._park(S, _hole_decal(S, "p2_hole", 0.33, 0.27, 3))
    G["ceil_hole"] = k._park(S, _hole_decal(S, "p2_ceilhole", 0.36, 0.3, 5, z_sign=-1))
    G["hole2"] = k._park(S, _hole_decal(S, "p2_hole2", 0.26, 0.22, 11))
    # ---- 금 (붕괴 직전): 허니 중심 방사형
    crack_m = _mat("p2_crack", (0.01, 0.007, 0.005), rough=1.0)
    cr = A.empty("p2_cracks", (0, 0, 0))
    rnd = random.Random(4)
    G["crack_arms"] = []
    for i in range(11):
        a = 2 * math.pi * i / 11 + rnd.uniform(-0.2, 0.2)
        arm = A.empty("p2_crack_arm", (0, 0, 0.0025), cr, rot=(0, 0, a))
        x, segs = 0.0, []
        ang = 0.0
        for j in range(6):
            L = rnd.uniform(0.22, 0.4)
            ang += rnd.uniform(-0.45, 0.45)
            s = SA.box("p2_crack_seg", (L, rnd.uniform(0.008, 0.016) * (1 - j * 0.12), 0.002),
                       (0, 0, 0), crack_m, 0, 1, arm)
            s.location = (x + math.cos(ang) * L / 2, math.sin(ang) * L / 2 + (segs[-1][1] if segs else 0), 0)
            s.rotation_euler = (0, 0, ang)
            segs.append((x + math.cos(ang) * L, s.location.y + math.sin(ang) * L / 2, s))
            x += math.cos(ang) * L
        G["crack_arms"].append([q[2] for q in segs])
        for q in segs:
            k._mov(S, q[2])
    G["cracks"] = k._park(S, cr)
    # ---- 밧줄 (3D 폴리 커브, 매 프레임 점 갱신)
    cu = bpy.data.curves.new("p2_rope", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0075
    cu.bevel_resolution = 2
    sp = cu.splines.new("POLY")
    sp.points.add(11)
    rope = A.link(bpy.data.objects.new("p2_rope", cu))
    rope.data.materials.append(_mat("p2_rope_m", (0.55, 0.42, 0.24), rough=0.85))
    G["rope"] = k._park(S, rope)
    G["rope_sp"] = sp
    # 발목 감은 밧줄 (도넛 몇 겹)
    rope_m = rope.data.materials[0]
    wrap = A.empty("p2_ankle_wrap", (0, 0, 0))
    for i in range(3):
        A.torus("p2_wrap", 0.026, 0.0065, rope_m, (0, 0.004, 0.012 + 0.009 * i), wrap, rot=(R(8 * (i - 1)), 0, 0))
    G["ankle_wrap"] = k._park(S, wrap)
    # ---- 시리얼 그릇 + 숟가락
    bowl = A.empty("p2_bowl", (0, 0, 0))
    cer = _mat("p2_bowl_m", (0.75, 0.25, 0.12), rough=0.35)
    SA.cyl("p2_bowl_body", 0.075, 0.06, (0, 0, 0.03), cer, 32, parent=bowl, r2=0.045, bev=0.004)
    milk = _mat("p2_milk", (0.92, 0.9, 0.85), rough=0.25)
    SA.cyl("p2_bowl_milk", 0.068, 0.004, (0, 0, 0.055), milk, 32, parent=bowl)
    flake = _mat("p2_flake", (0.8, 0.55, 0.18), rough=0.6)
    for i in range(14):
        a = rnd.uniform(0, 6.28)
        r = rnd.uniform(0, 0.055)
        A.sphere("p2_flake", 0.012, flake, (r * math.cos(a), r * math.sin(a), 0.059), bowl, scale=(1, 0.8, 0.3))
    G["bowl"] = k._park(S, bowl)
    G["spoon"] = k._park(S, P.spoon())
    # ---- 꿀단지
    G["jar"] = k._park(S, P.honey_jar())
    # ---- 조약돌 (래리 몫 / 태그)
    G["pebble"] = k._park(S, P.pebble(seed=41, size=0.04, shiny=True, name="p2_pebble"))
    G["pebble_tag"] = k._park(S, P.pebble(seed=22, size=0.05, shiny=True, name="p2_pebble_tag"))
    # ---- 냉장고 리그 이동 등록 (엎어짐/문 뜯김) + 거실 가구(붕괴 때 떨어짐)
    objs = {o.name: o for o in bpy.data.objects}
    G["fridge"] = objs.get("fridge_root")
    G["fdoor"] = S.rig_set.get("fridge_door_pivot")
    furn = []
    for nm in ("couch_root", "coffee_root", "armchair_root", "floorlamp_root", "rug", "floor", "subfloor",
               "fridge_root", "fridge_door_pivot"):
        o = objs.get(nm)
        if o is not None and o.parent is None:
            furn.append(o)
    # 바닥에 서 있는 기타 소품(화분 등) — 붕괴 때 같이 떨어뜨림
    for o in bpy.data.objects:
        if o.parent is None and o.name.startswith(("plant", "snake", "fiddle")):
            furn.append(o)
    fh = S.sd.get("floor_hole")
    if fh:   # 1막 구멍 밑 흙 구덩이/장선/흙덩이 — 붕괴·구덩이 컷에선 숨김
        for o in [fh.get("pit")] + list(fh.get("joists", [])) + list(fh.get("rubble", [])):
            if o is not None and o.parent is None:
                furn.append(o)
    seen = set()
    G["furn"] = {}
    for o in furn:
        if o.name in seen:
            continue
        seen.add(o.name)
        k._mov(S, o)
        G["furn"][o.name] = o
    # ---- 구덩이 (무너진 바닥 밑): 흙 바닥 + 3면 흙벽 + 장선 끝 + 남은 바닥 띠(현관 앞)
    dirt = SA.mat_dirt("p2_pit_dirt")
    pit = A.empty("p2_pit", (0, 0, 0))
    SA.box("p2_pit_floor", (5.4, 5.3, 0.05), (0, -0.05, PZ - 0.025), dirt, 0, 1, pit)
    SA.box("p2_pit_back", (5.4, 0.1, PIT), (0, 2.55, PZ / 2), dirt, 0, 1, pit)
    SA.box("p2_pit_l", (0.1, 5.3, PIT), (-2.65, -0.05, PZ / 2), dirt, 0, 1, pit)
    SA.box("p2_pit_r", (0.1, 5.3, PIT), (2.65, -0.05, PZ / 2), dirt, 0, 1, pit)
    # 벽 가장자리 부러진 장선/마루 끝
    for i in range(14):
        y = -2.3 + i * 0.35
        SA.box("p2_joist_end", (rnd.uniform(0.15, 0.35), 0.05, 0.16), (-2.5 + 0.1, y, -0.1), M["walnut"], 0.003, 1, pit,
               rot=(0, R(rnd.uniform(-15, 25)), 0))
        SA.box("p2_joist_end", (rnd.uniform(0.15, 0.35), 0.05, 0.16), (2.5 - 0.1, y, -0.1), M["walnut"], 0.003, 1, pit,
               rot=(0, R(rnd.uniform(-25, 15)), 0))
    for i in range(14):
        x = -2.3 + i * 0.35
        SA.box("p2_joist_end", (0.05, rnd.uniform(0.15, 0.35), 0.16), (x, 2.4, -0.1), M["walnut"], 0.003, 1, pit,
               rot=(R(rnd.uniform(-20, 20)), 0, 0))
    # 흙더미/돌 (바닥 질감)
    for i in range(40):
        A.sphere("p2_pit_clod", rnd.uniform(0.03, 0.12), dirt,
                 (rnd.uniform(-2.4, 2.4), rnd.uniform(-2.2, 2.3), PZ + 0.01), pit, scale=(1, 1, 0.45))
    # 부서진 마루 판자 몇 장 (구덩이 바닥)
    for i in range(9):
        SA.box("p2_plank_debris", (rnd.uniform(0.5, 1.2), 0.09, 0.022),
               (rnd.uniform(-2.0, 2.0), rnd.uniform(-1.8, 1.8), PZ + 0.03 + 0.02 * i), M["planks"], 0.002, 1, pit,
               rot=(R(rnd.uniform(-8, 8)), R(rnd.uniform(-10, 10)), rnd.uniform(0, 3.14)))
    G["pit"] = k._park(S, pit)
    # 현관 앞 바닥 띠 (태그)
    strip = A.empty("p2_strip", (0, 0, 0))
    SA.box("p2_strip_floor", (0.62, 1.9, 0.024), (-2.6 + 0.31, 0.5, -0.012), M["planks"], 0.002, 1, strip)
    SA.box("p2_strip_joist", (0.06, 1.9, 0.2), (-2.6 + 0.6, 0.5, -0.12), M["walnut"], 0.003, 1, strip)
    for i in range(7):
        SA.box("p2_strip_jag", (rnd.uniform(0.06, 0.16), 0.09, 0.022), (-1.98 + rnd.uniform(0.0, 0.06), -0.35 + i * 0.27, -0.012),
               M["planks"], 0.002, 1, strip, rot=(0, R(rnd.uniform(-12, 4)), R(rnd.uniform(-10, 10))))
    G["strip"] = k._park(S, strip)
    # ---- 택배 산 (구덩이 안, 뒤쪽 가운데) — 층마다 리스트 (휙팬 때 절반 / 전부 사라짐)
    pm = E._pkg_mats()
    mount = []
    kinds = ["kraft", "kraft", "mailer", "kraft", "fragile", "kraft", "mailer"]
    MC = (0.1, 1.35)
    idx = 0
    for lvl, (rr, n, hh) in enumerate(((0.95, 12, 0.26), (0.72, 10, 0.24), (0.5, 8, 0.22), (0.3, 5, 0.2), (0.08, 2, 0.2))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.37 * lvl) / n
            w, d = rnd.uniform(0.26, 0.42), rnd.uniform(0.2, 0.32)
            loc = (MC[0] + rr * 1.25 * math.cos(a), MC[1] + rr * 0.7 * math.sin(a), PZ + lvl * hh * 0.92)
            p = E.make_package(f"p2m{idx}", (w, d, hh * rnd.uniform(0.85, 1.05)), loc, kinds[idx % len(kinds)],
                               a + rnd.uniform(-0.4, 0.4), label=(idx % 3 == 0), mats=pm, seed=100 + idx)
            p.rotation_euler.x = rnd.uniform(-0.12, 0.12)
            p.rotation_euler.y = rnd.uniform(-0.12, 0.12)
            idx += 1
            mount.append((lvl, k._park(S, p), loc, p.rotation_euler.copy()))
    G["mount"] = mount
    G["mount_c"] = MC
    flats = []
    for i in range(6):
        f = SA.box(f"p2_flat{i}", (rnd.uniform(0.4, 0.6), rnd.uniform(0.32, 0.45), 0.008), (0, 0, 0), pm["kraft"], 0.002, 1)
        flats.append(k._park(S, f))
    G["flats"] = flats
    # 상자 (밧줄 끝 = 거북 자리), 깨지기 쉬움 상자(태그)
    G["pebble_box"] = k._park(S, E.make_package("p2_pebblebox", (0.34, 0.26, 0.24), (0, 0, 0), "pebbles", 0.0, mats=pm, seed=7))
    G["pebble_box_small"] = k._park(S, E.make_package("p2_pebblebox_s", (0.2, 0.15, 0.13), (0, 0, 0), "pebbles", 0.0,
                                                       label=False, mats=pm, seed=8))
    G["fragile_pkg"] = k._park(S, E.make_package("p2_fragile", (0.36, 0.3, 0.2), (0, 0, 0), "fragile", 0.0, mats=pm, seed=9))
    G["bumper_box"] = k._park(S, E.make_package("p2_bumper_box", (0.36, 0.3, 0.26), (0, 0, 0), "fragile", 0.0, mats=pm, seed=12))
    # 핫소스
    G["sauce_full"] = k._park(S, k.hot_sauce("p2_sauce_full", full=True))
    G["sauce_empty"] = k._park(S, k.hot_sauce("p2_sauce_empty", full=False))
    # 출입금지 테이프 (범퍼 ③)
    tape_m = _mat("p2_tape", (0.95, 0.75, 0.02), rough=0.5)
    ink = _mat("p2_tape_ink", (0.01, 0.01, 0.01), rough=0.5)
    tp = A.empty("p2_tape", (0, 0, 0))
    for j, (p0, p1) in enumerate((((-1.35, -3.6, 0.85), (1.35, -3.6, 0.95)), ((-1.3, -3.4, 0.45), (1.3, -3.55, 0.55)))):
        v0, v1 = Vector(p0), Vector(p1)
        mid = (v0 + v1) / 2
        L = (v1 - v0).length
        ang = math.atan2(v1.y - v0.y, v1.x - v0.x)
        tilt = math.atan2(v1.z - v0.z, L)
        band = SA.box("p2_tape_band", (L, 0.002, 0.07), tuple(mid), tape_m, 0, 1, tp, rot=(0, -tilt, ang))
        for q in range(5):
            SA.text("p2_tape_txt", "CAUTION", 0.04, ((q - 2) * L / 5, -0.0015, -0.014), ink, rot=(R(90), 0, 0),
                    font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", extrude=0.0, parent=band)
    for x in (-1.35, 1.35):
        SA.cyl("p2_post", 0.03, 1.0, (x, -3.55, 0.5), _mat("p2_post_m", (0.9, 0.35, 0.05), rough=0.5), 12, parent=tp)
    G["tape"] = k._park(S, tp)
    # 위층 창문 불빛 (밤 외경) — 2층 창(사르코) 뒤 발광판
    glow = SA.box("p2_sarko_glow", (0.9, 0.02, 1.7), (0, 0, 0), _mat("p2_glow", (1.0, 0.8, 0.5), emit=((1.0, 0.78, 0.45), 6.0)), 0, 1)
    G["sarko_glow"] = k._park(S, glow)
    # 계단 세트: 범퍼 ③ 에서 계단 통째로 없앰 (층계참만 남음)
    stairs = []
    for o in bpy.data.objects:
        if o.name.startswith(("stoop_step", "stoop_nose", "stoop_base", "stoop_cheek", "stoop_balusters", "stoop_newel",
                              "stoop_finial", "stoop_coping", "stoop_rail")):
            if o.name not in [q.name for q, *_ in S.extra.get("_movable", [])]:
                k._mov(S, o)
            stairs.append(o)
    G["stairs"] = stairs
    # 시트콤 필 라이트 (밤 거실/구덩이 컷): 관객석 위에서 넓고 부드럽게
    for nm, size, en, col in (("p2_fill", 3.5, 260.0, (1.0, 0.9, 0.78)), ("p2_fill2", 2.0, 90.0, (0.85, 0.9, 1.0))):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.size, ld.color = en, size, col
        G[nm] = k._park(S, A.link(bpy.data.objects.new(nm, ld)))
    S.extra["p2"] = G
    k.kit_reset(S)
    return G


def setup2(S):
    """ep2_cuts.setup 끝에서 불림: 2막 전용 에셋을 미리 만든다."""
    _p2(S)


# ---------------------------------------------------------------- 에셋 헬퍼
def fill(S, target, loc=None, key2=True, mult=1.0):
    """밝고 고른 시트콤 조명: 관객석 위 큰 소프트박스 + 반대편 보조."""
    G = _p2(S)
    tg = Vector(target)
    lo = Vector(loc) if loc else tg + Vector((-0.6, -3.2, 2.3))
    G["p2_fill"].data.energy = 260.0 * mult
    S.show(G["p2_fill"], tuple(lo), (tg - lo).to_track_quat("-Z", "Y").to_euler())
    if key2:
        l2 = tg + Vector((2.2, -1.6, 1.4))
        G["p2_fill2"].data.energy = 90.0 * mult
        S.show(G["p2_fill2"], tuple(l2), (tg - l2).to_track_quat("-Z", "Y").to_euler())


def EC():
    """작가 1 모듈 (함수 안에서만 — 순환 import 회피)."""
    try:
        import ep2_cuts
        return ep2_cuts
    except Exception:
        return None


def ceil_hole_xyz():
    ec = EC()
    return tuple(getattr(ec, "CEIL_HOLE", (-0.05, 0.5, CEIL_Z)))


ACT1_BITS = ("floor_pieces", "hole_rim", "rug_patch", "couch_hole", "fridge_hole", "wb", "couch_cush")


def act1_state(S, **kw):
    """1막 끝 아파트 상태(바닥·천장·소파·냉장고 구멍, 냉장고 문 덜렁) — 작가 1 의 apt_aftermath."""
    ec = EC()
    if ec is not None and hasattr(ec, "apt_aftermath") and "rug_patch" in S.extra:
        try:
            ec.apt_aftermath(S, **kw)
        except Exception as e:   # noqa
            print("[ep2_part2] apt_aftermath failed:", repr(e))


def act1_bits(S, dz=None):
    """1막 구멍 조각들: dz=None → 숨김(무대 밖), 숫자 → 같이 떨어짐."""
    for nm in ACT1_BITS:
        v = S.extra.get(nm)
        if v is None:
            continue
        for o in (v if isinstance(v, (list, tuple)) else [v]):
            if not hasattr(o, "location"):
                continue
            if dz is None:
                o.location.z -= 50.0
            else:
                o.location.z += dz


def holes(S, floor=True, ceil=False, hole2=False):
    """2막 거실: 1막 상태 + 냉장고 옆 새 구멍(허니 노천탕, '넷')."""
    G = _p2(S)
    act1_state(S)
    if floor:
        S.show(G["hole"], (HOLE[0], HOLE[1], 0.0))
    if ceil and "ceil_plug" not in S.extra:
        x, y, z = ceil_hole_xyz()
        S.show(G["ceil_hole"], (x, y, z - 0.002))
    if hole2:
        S.show(G["hole2"], (-1.55, 0.25, 0.0), (0, 0, R(20)))


def rope_set(S, pts):
    """밧줄 점 (월드) — 2개 이상이면 12점으로 다시 샘플."""
    G = _p2(S)
    S.show(G["rope"], (0, 0, 0))
    sp = G["rope_sp"]
    vs = [Vector(p) for p in pts]
    seg = [(vs[i + 1] - vs[i]).length for i in range(len(vs) - 1)]
    tot = sum(seg) or 1.0
    n = len(sp.points)
    for i in range(n):
        d = tot * i / (n - 1)
        j = 0
        while j < len(seg) - 1 and d > seg[j]:
            d -= seg[j]
            j += 1
        f = min(1.0, d / seg[j]) if seg[j] > 0 else 0.0
        p = vs[j].lerp(vs[j + 1], f)
        sp.points[i].co = (p.x, p.y, p.z, 1.0)


def turtle_mouth(S):
    t = S.extra["turtle"]
    p = HB.world_matrix(t.head).translation
    q = HB.world_matrix(t.head) @ Vector((0, -0.03, -0.005))
    return (q.x, q.y, q.z)


def adele_foot(S, i=0):
    a = S.adele
    p = HB.world_matrix(a.feet[i]).translation
    return Vector((p.x, p.y, p.z + 0.012))


def rope_from_adele(S, end, slack=0.0, wrap=True, foot=0):
    """아델 발목 → end (월드). slack = 가운데 처짐."""
    f = adele_foot(S, foot)
    e = Vector(end)
    m = (f + e) / 2
    m.z = max(min(f.z, e.z) - 0.01, m.z - slack)
    if wrap:
        G = _p2(S)
        S.show(G["ankle_wrap"], (0, 0, 0), parent=S.adele.feet[foot])
    rope_set(S, [f, m, e])


def rope_into_hole(S, slack=0.04):
    f = adele_foot(S)
    rim = Vector((HOLE[0] + 0.18, HOLE[1] - 0.12, 0.012))
    rope_set(S, [f, (f + rim) / 2 + Vector((0, 0, -slack if slack else 0)), rim, Vector((HOLE[0] + 0.1, HOLE[1] - 0.05, -0.25))])


def honey_in_hole(S, x=HOLE[0], y=HOLE[1], turn=H_IN_HOLE_TURN, depth=0.18):
    """허니 가슴까지 구멍 속 (노천탕)."""
    h = S.honey
    S.place(h, x, y, turn, -depth)
    return h


def bowl_in_hands(S, h, eat=0.0, t=0.0):
    """시리얼 그릇: 가슴 앞에 바로 세워 왼손으로 받침, 오른손 숟가락. eat 0..1 = 숟가락 입으로."""
    G = _p2(S)
    hm = HB.world_matrix(h.hips)
    bw = hm @ Vector((-0.02, -0.21, 0.08))
    S.show(G["bowl"], tuple(bw), (0, 0, h.root.rotation_euler.z))
    HB.reach(h, "l", (-0.05, -0.19, 0.05), pole=(1, 0.3, -1))
    mouth = Vector((0.02, -0.17, 0.33))
    rest = Vector((0.03, -0.2, 0.13))
    HB.reach(h, "r", rest.lerp(mouth, eat), pole=(1, 0.2, -0.8))
    HB.hold(h, "r", G["spoon"], (0, -0.01, 0.0), (R(-30), 0, 0))


def chew(S, rig, t, speed=9.0, amt=0.35):
    S.talk_override(rig, amt * abs(math.sin(t * speed)))


def larry_sill(S, t, pop):
    L = S.larry
    x, y, z = SILL
    y = lerp(3.15, 2.42, pop)
    z = lerp(0.5, z, min(1.0, pop))
    S.place(L, x, y, face_dir(0.25, -1), z)
    S.L.larry_pose(L, 0.7)
    return L


def larry_arms(S, up=0.0, spread=0.0, side="both"):
    L = S.larry
    for s, sx in (("l", -1), ("r", 1)):
        if side not in ("both", s):
            continue
        arm = getattr(L, f"arm_{s}")
        arm.rotation_euler = (arm.rotation_euler.x + R(-up), arm.rotation_euler.y, arm.rotation_euler.z + R(-sx * spread))


def adele_prone(S, x, y, turn, amt=1.0, wiggle=0.0, t=0.0):
    """아델 배 깔고 엎드림 (머리 = turn 방향, 발은 뒤). amt 0..1 = 서 있다가 앞으로 쓰러짐."""
    a = S.adele
    k = ease(amt)
    S.place(a, x, y, turn, 0.0)
    a.root.rotation_euler.x = R(84) * k
    a.root.location.z = 0.13 * k
    HB.head(a, up=55 * k, amt=1.0)
    if wiggle:
        ph = t * 2 * math.pi * 5
        HB.adele_flip(a, "l", 70 + 40 * math.sin(ph) * wiggle, 30)
        HB.adele_flip(a, "r", 70 + 40 * math.sin(ph + 1.2) * wiggle, 30)
    return a


def set_fridge(S, fall=0.0, door=0.0, door_loc=None, door_rot=None):
    """냉장고: fall 0..1 = 앞(-X)으로 엎어짐 (앞 아래 모서리 축). door: 0 = 닫힘(제자리), 'off' 이면 door_loc/rot 로 자유 배치."""
    G = _p2(S)
    fr = G["fridge"]
    if fr is not None and fall > 0:
        ang = R(90) * fall
        pivot = Vector((FR_X, 0.0, 0.0))
        rot = Matrix.Rotation(ang, 4, "Y") if False else Matrix.Rotation(-ang, 4, "Y")
        m = Matrix.Translation(pivot) @ rot @ Matrix.Translation(-pivot)
        fr.matrix_world = m
    piv = G["fdoor"]
    if piv is not None:
        if door_loc is not None:
            piv.location = door_loc
            piv.rotation_euler = door_rot or (0, 0, 0)
        elif fall > 0:
            piv.location.z -= 5.0      # 문은 이미 뜯겨 나감
    return fr


def furn_drop(S, dz, tilt=0.0):
    """거실 가구 + 바닥을 dz 만큼 내림 (붕괴)."""
    G = _p2(S)
    for nm, o in G["furn"].items():
        if nm in ("fridge_root", "fridge_door_pivot", "subfloor"):
            continue
        o.location.z += dz
        if nm not in ("floor", "rug"):
            o.rotation_euler.x += tilt * (0.5 if "couch" in nm else 1.0)


def pit_mode(S, couch=True, fridge=True):
    """바닥이 사라진 거실: 바닥/러그/소파 등 숨기고, 구덩이 + 구덩이 속 잔해 배치."""
    G = _p2(S)
    act1_state(S, couch=0.0, fridge_hole=0.0, wb=False)
    act1_bits(S)
    F = G["furn"]
    for nm in ("floor", "rug", "subfloor", "coffee_root", "floorlamp_root"):
        if nm in F:
            F[nm].location.z -= 50
    for nm, o in F.items():
        if nm.startswith(("plant", "snake", "fiddle", "floor_hole_pit", "hole_joist", "hole_dirt")):
            o.location.z -= 50
    S.show(G["pit"], (0, 0, 0))
    if "armchair_root" in F:
        F["armchair_root"].location.z = PZ
        F["armchair_root"].rotation_euler = (R(8), R(-12), R(-60))
    if "couch_root" in F:
        if couch:   # 택배 산 꼭대기에 뒤집혀 얹힘
            c = F["couch_root"]
            mc = G["mount_c"]
            c.location = (mc[0] - 0.1, mc[1] + 0.15, PZ + 1.32)
            c.rotation_euler = (0, R(176), R(8))
        else:
            F["couch_root"].location.z -= 50
    if fridge and G["fridge"] is not None:
        # 엎어진 냉장고: 앞으로 쓰러져 구덩이 바닥 (오른쪽)
        fr = G["fridge"]
        pivot = Vector((FR_X, 0.0, 0.0))
        # 앞으로 쓰러진 채 구덩이 오른쪽에 (길이 방향 = y) — 구덩이 카메라 동선 밖
        F = Matrix.Translation(pivot) @ Matrix.Rotation(-R(90), 4, "Y") @ Matrix.Translation(-pivot)
        oc = Vector((1.07, -0.92, 0.0))
        W = Matrix.Translation(Vector((2.0, -0.35, PZ))) @ Matrix.Rotation(R(-80), 4, "Z") @ Matrix.Translation(-oc)
        fr.matrix_world = W @ F
        if G["fdoor"] is not None:
            G["fdoor"].location.z -= 50


def mountain(S, amt=1.0, flats=0.0):
    """택배 산: amt 1 = 가득, 0.5 = 위 절반 사라짐(아래 두 층만), 0 = 없음. flats = 납작 상자 수 비율."""
    G = _p2(S)
    n_lv = 5
    keep_lv = n_lv * amt
    for lvl, p, loc, rot in G["mount"]:
        if lvl < keep_lv - 1e-6:
            S.show(p, loc, rot)
    mc = G["mount_c"]
    # 산이 사라지면 뒤집힌 소파도 구덩이 바닥으로 (공중에 뜨지 않게: 등받이 아래끝 = PZ+0.40 → PZ)
    cr = G["furn"].get("couch_root")
    if cr is not None and cr.location.z > -20 and amt < 0.2:
        cr.location.z -= 0.40
    rnd = random.Random(2)
    for i, f in enumerate(G["flats"][:int(round(len(G["flats"]) * flats))]):
        S.show(f, (mc[0] + rnd.uniform(-0.6, 0.6), mc[1] - 0.4 + rnd.uniform(-0.3, 0.3), PZ + 0.006 + 0.009 * i),
               (0, 0, rnd.uniform(0, 3)))


# ================================================================ c50 — 범퍼 ② (외경, 밤)
C50_L, C50_T, C50_END = seq(0.25, [("e2n045", 0.0)])
BUMP_CAM = Cam((40.55, -8.6, 1.3), (40.0, 0.0, 3.55), 21)


def c50_pose(S, t):
    G = _p2(S)
    zl = K().Z_LAND
    S.show(G["bumper_box"], (40.1, -0.75, zl), (0, 0, R(-12)))
    # 위층(사르코) 창만 환하게 — 불 꺼! 하면 탁 꺼진다
    if t < C50_T["e2n045"][1] + 0.05:
        S.show(G["sarko_glow"], (40.0, 0.12, 5.7))


def c50_cam(S, t):
    return cam_push(BUMP_CAM, Cam((40.5, -8.3, 1.35), (40.0, 0.0, 3.6), 22), ease(lin(t, 0, C50_END + 0.3)))


# ================================================================ c51 — 2막 1장: 밧줄 (거실, 밤)
C51_L, C51_T, C51_END = seq(0.15, [("e2n046", 0.0), ("e2n047", 0.1), ("e2n048", 0.1), ("e2n049", 0.1),
                                   ("e2n050", 0.6), ("e2n051", 0.1)])
C51_DUR = round(C51_END + 0.27, 2)

MASTER51 = Cam((1.25, -3.25, 0.55), (1.28, -1.62, 0.34), 26)
A_SINGLE = Cam((1.15, -2.9, 0.48), (1.62, -1.55, 0.4), 45)
H_SINGLE = Cam((1.5, -2.85, 0.4), (0.95, -1.7, 0.3), 45)


def c51_pose(S, t):
    a, h = S.adele, S.honey
    holes(S)
    fill(S, (1.3, -1.6, 0.4))
    # 허니: 구멍 노천탕 + 시리얼
    honey_in_hole(S)
    S.expr(h, "deadpan")
    s47, s49 = C51_T["e2n047"], C51_T["e2n049"]
    eat = max(HB.env(t, 0.5, 1.6, fade=0.3), HB.env(t, 7.6, 8.6, fade=0.3), HB.env(t, 9.2, 10.2, fade=0.3))
    bowl_in_hands(S, h, eat)
    if eat > 0.6:
        chew(S, h, t)
    # …그건 내 대사야: 천천히 고개를 들어 아델을 본다 (버튼)
    up = ease(lin(t, s49[0] - 0.4, s49[0] + 0.6))
    HB.head(h, turn=8, up=-22 + 30 * up)
    if s49[0] - 0.4 < t < s49[1] + 0.3:
        S.expr(h, {"deadpan": 0.6, "sad": 0.4} if True else "deadpan")
    HB.look_at(h, (A1[0], A1[1], 0.5), 0.35 + 0.65 * up)
    # 아델: 냉장고 앞, 발목 밧줄 자랑 → '상관없어!' 손사래 → 덮친다! 포즈
    S.place(a, A1[0], A1[1], A1_TURN)
    S.expr(a, "happy")
    s46 = C51_T["e2n046"]
    # 미끼는 계단에(왼쪽 가리킴) / 줄은 굴로(구멍) / 끝은 내 발목(발 들기)
    p1 = HB.env(t, s46[0] + 0.1, s46[0] + 0.95, fade=0.15)
    p2 = HB.env(t, s46[0] + 1.0, s46[0] + 1.75, fade=0.15)
    p3 = HB.env(t, s46[0] + 1.8, s46[1] + 0.2, fade=0.15)
    HB.adele_pose_point(a, "r", (-2.4, 0.6, 0.9), p1, look=False)
    HB.adele_pose_point(a, "r", (HOLE[0], HOLE[1], 0.0), p2, look=False)
    if p3 > 0:
        a.feet[0].location.z += 0.07 * p3
        a.feet[0].rotation_euler.x = R(-30) * p3
        HB.adele_flip(a, "l", 60 * p3, -20)
        HB.adele_flip(a, "r", 60 * p3, -20)
        a._tilt = R(-8) * p3
    HB.look_at(a, head_pt(h), 1.0 - 0.6 * p1)
    s48 = C51_T["e2n048"]
    if s48[0] - 0.1 < t < s48[1] + 0.3:
        S.expr(a, "angry")
        HB.adele_pose_flail(a, t, HB.env(t, s48[0] - 0.05, s48[1] + 0.1, fade=0.1))
    if s49[0] < t < s49[1] + 0.5:
        S.expr(a, {"shock": 0.5, "smug": 0.5})
    s50 = C51_T["e2n050"]
    if t > s50[0] - 0.1:
        S.expr(a, "angry" if t < s50[0] + 1.4 else "happy")
        # 끌려가… (몸 앞으로 기울이며 미끄러지는 시늉) → 덮친다! (두 날개 번쩍)
        sl = HB.env(t, s50[0] + 0.2, s50[0] + 1.35, fade=0.2)
        a._tilt = R(14) * sl
        HB.adele_flip(a, "l", 30 * sl, -40)
        HB.adele_flip(a, "r", 30 * sl, -40)
        pounce = HB.env(t, s50[0] + 1.5, s50[1] + 0.4, fade=0.12)
        HB.adele_flip(a, "l", 150 * pounce, 20, amt=pounce)
        HB.adele_flip(a, "r", 150 * pounce, 20, amt=pounce)
        a._lift = 0.05 * hop(t, s50[0] + 1.55, 0.35, 1.0)
    s51 = C51_T["e2n051"]
    if t > s51[1]:
        S.expr(a, {"deadpan": 0.7, "angry": 0.3})
        HB.adele_pose_arms_crossed(a, HB.env(t, s51[1] + 0.05, None))
    # 밧줄: 발목 → 구멍
    rope_into_hole(S, slack=0.03)


def c51_cam(S, t):
    T = C51_T
    return cams_at(t, [
        (0.0, MASTER51),
        (T["e2n047"][0] - 0.05, H_SINGLE),
        (T["e2n048"][0] - 0.05, A_SINGLE),
        (T["e2n049"][0] - 0.05, lambda t: cam_push(H_SINGLE, Cam((1.35, -2.5, 0.38), (0.95, -1.7, 0.31), 54),
                                                    ease(lin(t, T["e2n049"][0], T["e2n049"][1])))),
        (T["e2n050"][0] - 0.1, MASTER51),
        (T["e2n051"][0] - 0.05, H_SINGLE),
    ])


# ================================================================ c52 — 팽! 끌려간다 (아주 천천히)
C52_L, C52_T, C52_END = seq(0.36, [("e2n052", 0.0), ("e2n053", 0.1), ("e2n054", 0.1)])
C52_DUR = round(C52_END + 0.32, 2)
A_DRAG0 = A1
DRAG_DIR = Vector((HOLE[0] - A_DRAG0[0], HOLE[1] - A_DRAG0[1], 0)).normalized()
A_DRAG_TURN = face_dir(-DRAG_DIR.x, -DRAG_DIR.y)     # 머리 = 구멍 반대쪽 (냉장고 쪽)
LOW_A = Cam((1.0, -2.65, 0.24), (1.58, -1.6, 0.15), 34)


def drag_pos(t, t0, speed=0.01, start=A_DRAG0):
    d = max(0.0, t - t0) * speed
    return (start[0] + DRAG_DIR.x * d, start[1] + DRAG_DIR.y * d)


def c52_pose(S, t):
    a, h = S.adele, S.honey
    holes(S)
    fill(S, (1.2, -1.55, 0.4))
    honey_in_hole(S)
    S.expr(h, "deadpan")
    s54 = C52_T["e2n054"]
    eat = HB.env(t, 3.0, 3.9, fade=0.3)
    bowl_in_hands(S, h, eat)
    if 3.4 < t < 4.0:
        chew(S, h, t)
    HB.look_at(h, (A_DRAG0[0], A_DRAG0[1], 0.15), 1.0)
    # 팽(0.15) → 쓰러짐(0.15~0.5) → 1초에 1cm
    fall = lin(t, 0.15, 0.45)
    x, y = drag_pos(t, 0.45)
    # 서 있다가 발이 홱 → 앞으로 쿵
    turn = lerp(A1_TURN, A_DRAG_TURN, ease(lin(t, 0.1, 0.35)))
    adele_prone(S, lerp(A1[0], x, ease(fall)), lerp(A1[1], y, ease(fall)), turn, back(fall, 1.2) if fall < 1 else 1.0,
                wiggle=0.6 if t > 0.5 else 0.0, t=t)
    S.expr(a, "scared" if t < C52_T["e2n053"][0] else {"sad": 0.7, "angry": 0.3})
    if C52_T["e2n053"][0] < t:
        # 전쟁 영화 유언: 날개 하나를 카메라 쪽으로 뻗음
        HB.adele_flip(a, "l", 100, 40, amt=HB.env(t, C52_T["e2n053"][0], C52_T["e2n053"][1] + 0.4))
    taut = lin(t, 0.05, 0.18)
    rim = Vector((HOLE[0] + 0.18, HOLE[1] - 0.12, 0.012))
    f = adele_foot(S)
    rope_set(S, [f, (f + rim) / 2 + Vector((0, 0, -0.03 * (1 - taut))), rim, Vector((HOLE[0] + 0.1, HOLE[1] - 0.05, -0.25))])
    S.show(_p2(S)["ankle_wrap"], (0, 0, 0), parent=a.feet[0])


def c52_cam(S, t):
    T = C52_T
    return cams_at(t, [
        (0.0, lambda t: shake(Cam((1.5, -3.3, 0.45), (1.5, -1.62, 0.4), 24), t, 0.15, 0.02, 0.4)),
        (T["e2n053"][0] - 0.05, LOW_A),
        (T["e2n054"][0] - 0.05, H_SINGLE),
    ])


# ================================================================ c53 — 붙잡기 ①② (허니 가죽 / 래리 돌 하나)
C53_L, C53_T, C53_END = seq(0.3, [("e2n055", 0.0), ("e2n056", 0.1), ("e2n057", 0.6), ("e2n058", 0.1),
                                   ("e2n059", 0.38)])
C53_DUR = round(C53_END + 0.32, 2)
A53 = drag_pos(6.0, 0.0)          # 앞 컷보다 몇 cm 더 끌려옴
H53 = (A53[0] - 0.1, A53[1] - 0.48)   # 허니: 구멍에서 나와 아델 머리 앞(카메라 쪽)에 섬
MASTER53 = Cam((1.05, -3.45, 0.62), (1.45, -1.75, 0.35), 30)
WIN_CAM = Cam((0.8, 0.55, 0.95), (1.15, 2.45, 0.98), 32)


def c53_pose(S, t):
    a, h, L = S.adele, S.honey, S.larry
    G = _p2(S)
    holes(S)
    fill(S, (1.2, -1.55, 0.4))
    T = C53_T
    # 아델: 엎드려 계속 끌려감. 허니 꼬리를 붙잡음
    x, y = drag_pos(t, -6.0)
    adele_prone(S, x, y, A_DRAG_TURN, 1.0, wiggle=0.4 if t < T["e2n055"][0] else 0.0, t=t)
    S.expr(a, "scared")
    rope_into_hole(S, slack=0.0)
    S.show(G["ankle_wrap"], (0, 0, 0), parent=a.feet[0])
    grab = HB.env(t, T["e2n055"][0] + 0.6, T["e2n056"][0] + 0.5, fade=0.15)
    HB.adele_flip(a, "r", 95 * grab, 60, amt=grab)
    # 허니: 아델 앞에 서서 그릇 들고 있음 — 꼬리 잡히자 가죽 안에서 몸만 빙글(360°), 꼬리 쏙
    spin = ease(lin(t, T["e2n056"][0] + 0.05, T["e2n056"][0] + 0.75))
    ht = face_dir(-0.5, -1.0) + 2 * math.pi * spin
    S.place(h, H53[0], H53[1], ht)
    if 0 < spin < 1:
        h.body.scale = (1.0, 1.0 + 0.25 * math.sin(math.pi * spin), 1.0)
    bowl_in_hands(S, h, HB.env(t, T["e2n056"][1] + 0.3, T["e2n057"][1], fade=0.3))
    S.expr(h, "deadpan")
    HB.look_at(h, head_pt(a), HB.env(t, 0.0, T["e2n056"][0]) * 0.8)
    # 래리: 창문 쑥 → 돌 하나 → (돌 던짐 · 받음) → 창문 탁 닫힘 → 감사합니다~(창 너머)
    pop0 = T["e2n057"][0] + 0.25
    pop = back(lin(t, pop0, pop0 + 0.35), 2.0)
    close_t = T["e2n058"][1] + 0.3
    if t > pop0:
        S.SA.open_window(S.sd, 1.0 if t < close_t else max(0.0, 1 - lin(t, close_t, close_t + 0.12)))
        if t < close_t + 0.1:
            Lr = larry_sill(S, t, pop)
            ask = HB.env(t, T["e2n058"][0] - 0.1, close_t, fade=0.15)
            larry_arms(S, up=70 * ask, side="r")
        else:   # 유리 너머
            Lr = larry_sill(S, t, 0.0)
            Lr.root.location.y = 2.95
            Lr.root.location.z = 0.6
            larry_arms(S, up=40, spread=20, side="both")
    # 조약돌: 아델 → 래리 (포물선)
    th0, th1 = T["e2n058"][1] - 0.05, T["e2n058"][1] + 0.28
    if th0 < t < th1 + 0.05:
        x_ = lin(t, th0, th1)
        p0 = Vector(head_pt(a)) + Vector((0, 0, 0.05))
        p1 = Vector((1.2, 2.3, 1.05))
        p = p0.lerp(p1, x_) + Vector((0, 0, 0.6 * math.sin(math.pi * x_)))
        S.show(G["pebble"], tuple(p))
        HB.adele_flip(a, "l", 140, 30, amt=HB.env(t, th0 - 0.15, th1 + 0.2, fade=0.1))


def c53_cam(S, t):
    T = C53_T
    return cams_at(t, [
        (0.0, MASTER53),
        (T["e2n057"][0] + 0.2, WIN_CAM),
        (T["e2n059"][0] + 0.25, MASTER53),
    ])


# ================================================================ c54 — 냉장고는 배신 안 해 / 문 뜯김 / 엎어짐 / 꿀!!!
C54_L, C54_T, C54_END = seq(0.3, [("e2n060", 0.0), ("e2n061", 0.1), ("e2n062", 0.25)])
C54_PAUSE = 1.2                                    # 대본의 의도된 정적 ① (허니와 꿀단지)
_l, _t, _e = seq(C54_END + C54_PAUSE, [("e2n063", 0.0)])
C54_L += _l
C54_T.update(_t)
C54_DUR = round(_e + 0.31, 2)
A54 = (1.6, -1.48)                      # 냉장고 문 바로 앞 (엎드림, 머리 = 냉장고)
A54_TURN = face_dir(1.0, -0.12)
H54 = (0.42, -1.5)                                 # 허니: 구멍 옆에 서서 시리얼
H54_TURN = face_dir(0.85, -0.6)
FR_CAM = Cam((1.05, -3.45, 0.55), (1.1, -1.4, 0.45), 26)
H_CU54 = Cam((0.85, -2.65, 0.48), (0.55, -1.45, 0.36), 38)


SLED_D = Vector((HOLE[0] - A54[0], HOLE[1] - A54[1], 0.0)).normalized()     # 썰매 진행 방향 (구멍 쪽)
SLED_SCALE = 0.55                                                    # 뜯긴 문 (썰매) — 화면에서 아델 몸 크기에 맞춤
JAR0, JAR1 = (1.05, -1.0, 0.06), (0.72, -1.36, 0.06)               # 꿀단지 튀어나옴 → 구멍 옆까지 데굴


def door_sled(S, center, u=None, z=0.0, lift=0.0):
    """뜯긴 냉장고 문을 바닥에 평평하게 (바깥면 위). center=(x,y) 문 중심, u = 문 긴 축(머리 쪽) 방향."""
    G = _p2(S)
    piv = G["fdoor"]
    u = Vector(u or (-SLED_D))
    u = Vector((u.x, u.y, 0)).normalized()
    X = Vector((0, 0, -1))
    Z = u
    Y = Z.cross(X)
    M3 = Matrix((X, Y, Z)).transposed()
    sc = SLED_SCALE
    c_local = Vector((-0.035, -0.395, 0.80)) * sc
    loc = Vector((center[0], center[1], z + 0.035 * sc + lift)) - M3 @ c_local
    piv.matrix_world = Matrix.Translation(loc) @ M3.to_4x4() @ Matrix.Diagonal((sc, sc, sc, 1.0))


def sled_pos(t, t0, speed=0.2):
    d = max(0.0, t - t0) * speed
    return (A54[0] + SLED_D.x * d, A54[1] + SLED_D.y * d)


def c54_pose(S, t):
    a, h = S.adele, S.honey
    G = _p2(S)
    T = C54_T
    holes(S)
    fill(S, (1.2, -1.55, 0.4))
    rip = T["e2n060"][1] - 0.15           # 문 우지끈
    tip0 = T["e2n061"][1] + 0.0            # 냉장고 엎어짐
    tip1 = tip0 + 0.45
    piv = G["fdoor"]
    head_dir = -SLED_D
    if t < rip:
        jig = wobble(t, 9, R(3.5), 0, T["e2n060"][0] + 0.3)
        piv.rotation_euler.z = -R(6) + jig
    f = ease(lin(t, tip0, tip1)) ** 1.6
    if f > 0:
        set_fridge(S, f * 0.999)
        if S.extra.get("fridge_hole") is not None:
            S.hide(S.extra["fridge_hole"])
    sx, sy = sled_pos(t, rip + 0.2)
    if t >= rip:
        k_ = ease(lin(t, rip, rip + 0.3))
        if k_ < 1:   # 문이 확 뜯겨 아델 위로 넘어짐 (중간 프레임: 경첩에서 기울어진 채)
            piv.location = (FR_X - 0.05 * k_, FR_Y1 - 0.005, 0.06 + 0.1 * math.sin(math.pi * k_))
            piv.rotation_euler = (0, R(-80) * k_, -R(30) * k_)
        else:
            door_sled(S, (sx - SLED_D.x * 0.12, sy - SLED_D.y * 0.12), head_dir)
    # 아델: 냉장고 문 밑을 붙잡음 → 문 품에 안고 썰매 → 꽈아아악
    turn = face_dir(head_dir.x, head_dir.y)
    if t < rip + 0.3:
        adele_prone(S, A54[0], A54[1], turn, 1.0)
        reach_ = HB.env(t, T["e2n060"][0] - 0.1, None, fade=0.2)
        HB.adele_flip(a, "l", 120 * reach_, 50)
        HB.adele_flip(a, "r", 120 * reach_, 50)
        S.expr(a, "scared" if t < T["e2n060"][0] + 0.9 else "happy")
    else:
        adele_prone(S, sx, sy, turn, 1.0, t=t)
        a.root.location.z += 0.04
        S.expr(a, "shock")
        HB.adele_flip(a, "l", 60, 70)
        HB.adele_flip(a, "r", 60, 70)
        if t > tip0 - 0.1:
            HB.look_at(a, (1.0, -0.9, 0.3), 1.0)
        if T["e2n062"][0] - 0.1 < t < T["e2n062"][1] + 0.2:
            HB.adele_pose_flail(a, t, 1.0, hz=7)
    rope_set(S, [adele_foot(S), (HOLE[0] + 0.15, HOLE[1] - 0.18, 0.01), (HOLE[0] + 0.08, HOLE[1] - 0.06, -0.25)])
    S.show(G["ankle_wrap"], (0, 0, 0), parent=a.feet[0])
    # 꿀단지: 엎어질 때 튀어나와 구멍 쪽으로 데굴데굴
    if t > tip0 + 0.3:
        x_ = ease(lin(t, tip0 + 0.3, tip0 + 2.4))
        p = Vector(JAR0).lerp(Vector(JAR1), x_)
        p.z += 0.15 * hop(t, tip0 + 0.3, 0.35, 1.0)
        S.show(G["jar"], tuple(p), (R(90), 0, -(t - tip0) * 6.0 * (1 - x_ * 0.8) + R(30)))
    # 허니: 구멍 옆 시리얼 → 정적: 그릇 내려놓고, 꿀단지 보고, 눈이 커짐 → 꿀!!!
    S.place(h, H54[0], H54[1], H54_TURN)
    s63 = T["e2n063"][0]
    p0 = T["e2n062"][1]
    put = ease(lin(t, p0 + 0.05, p0 + 0.45))
    if put < 1:
        bowl_in_hands(S, h, HB.env(t, 0.3, 1.4, fade=0.3) if t < T["e2n061"][0] else 0.0)
        if put > 0:
            HB.lean(h, 30 * math.sin(math.pi * put))
    else:
        S.show(G["bowl"], (H54[0] + 0.12, H54[1] - 0.2, 0.0))
        S.show(G["spoon"], (H54[0] + 0.2, H54[1] - 0.25, 0.065), (0, R(80), R(30)))
    S.expr(h, "deadpan")
    if t > p0 + 0.45:
        jar_pt = JAR1 if t > tip0 + 2.4 else tuple(G["jar"].location)
        HB.look_at(h, jar_pt, 1.0)
        if t > p0 + 0.8:
            S.expr(h, {"wide": 1.0})
    else:
        HB.look_at(h, head_pt(a), 0.8)
    if t > s63 - 0.05:
        S.expr(h, {"wide": 0.6, "angry": 0.4})
        HB.rear_up(h, HB.env(t, s63 - 0.05, None, fade=0.1))


def c54_cam(S, t):
    T = C54_T
    tip0 = T["e2n061"][1]
    return cams_at(t, [
        (0.0, FR_CAM),
        (T["e2n061"][0] - 0.05, Cam((0.85, -2.7, 0.55), (0.55, -1.5, 0.4), 40)),
        (tip0 - 0.1, lambda t: shake(FR_CAM, t, tip0 + 0.42, 0.04, 0.6)),
        (T["e2n062"][1] + 0.35, lambda t: cam_push(H_CU54, Cam((0.8, -2.45, 0.45), (0.5, -1.45, 0.36), 44),
                                                    ease(lin(t, T["e2n062"][1] + 0.35, T["e2n063"][0])))),
    ])


# ================================================================ c55 — 배치기 · 금 · 셋. 넷. 하나. 큰 거. · 붕괴
C55_L, C55_T, C55_END = seq(0.32, [("e2n064", 0.0), ("e2n065", 0.2), ("e2n066", 0.2), ("e2n067", 0.2),
                                   ("e2n068", 0.1)])
_l, _t, _e = seq(C55_END + 0.8, [("e2n069", 0.0)])
C55_L += _l
C55_T.update(_t)
C55_DUR = round(_e + 0.31, 2)
H55 = JAR1[:2]                       # 허니 배치기 지점 (꿀단지 위)
HIGH55 = Cam((1.1, -3.6, 2.0), (1.05, -1.35, 0.0), 28)
A55 = (1.25, -1.58)


def c55_pose(S, t):
    a, h = S.adele, S.honey
    G = _p2(S)
    T = C55_T
    col0 = T["e2n067"][1] + 0.05              # 쿠르르 → 내려앉음
    col = ease(lin(t, col0, col0 + 0.55))
    dz = -PIT * col * 0.92
    fill(S, (1.0, -1.4, 0.3 + dz * 0.5))
    holes(S, floor=t < col0 + 0.1)
    # 거실 상태: 냉장고 엎어짐, 문 썰매
    set_fridge(S, 0.999)
    if S.extra.get("fridge_hole") is not None:
        S.hide(S.extra["fridge_hole"])
    door_sled(S, (A55[0] - SLED_D.x * 0.12, A55[1] - SLED_D.y * 0.12), -SLED_D, z=dz)
    if col > 0:
        furn_drop(S, dz, tilt=R(6) * col)
        act1_bits(S, dz)
        if "subfloor" in G["furn"]:
            G["furn"]["subfloor"].location.z -= 50
        G["fridge"].matrix_world = Matrix.Translation(Vector((0, 0, dz))) @ G["fridge"].matrix_world
        S.show(G["pit"], (0, 0, 0))
    # 배치기 (0.0~0.35) 쾅 → 꿀단지 품에
    flop = ease(lin(t, 0.0, 0.3))
    S.place(h, H55[0], H55[1], face_dir(0.3, -1.0), 0.0)
    h.root.rotation_euler.x = R(86) * flop
    h.root.location.z = 0.13 * flop + 0.2 * hop(t, -0.1, 0.4, 1.0) + dz
    HB.reach(h, "l", (-0.06, -0.25, 0.18), pole=(1, 0.2, -1), amt=flop)
    HB.reach(h, "r", (0.06, -0.25, 0.18), pole=(1, 0.2, -1), amt=flop)
    HB.hold(h, "l", G["jar"], (0.05, -0.05, -0.02), (R(90), 0, R(90)))
    HB.head(h, up=60 * flop)
    S.expr(h, {"happy": 0.6, "sleepy": 0.4} if t < T["e2n064"][1] else "deadpan")
    # 금: 쩌억(0.4) / 셋 / 넷 마다 늘어남
    grow = 0.25 * ease(lin(t, 0.35, 0.55)) + 0.3 * ease(lin(t, T["e2n065"][1], T["e2n065"][1] + 0.25)) + \
        0.45 * ease(lin(t, T["e2n066"][1], T["e2n066"][1] + 0.3))
    if col < 0.05:
        S.show(G["cracks"], (H55[0], H55[1], 0.0))
        for segs in G["crack_arms"]:
            n = len(segs)
            for j, s in enumerate(segs):
                f = cl01(grow * n - j)
                s.scale = (max(0.001, f), max(0.001, f), 1)
    # 아델: 문 썰매 위, 금을 따라 눈알 굴림 (작게)
    adele_prone(S, A55[0], A55[1], face_dir(-SLED_D.x, -SLED_D.y), 1.0)
    a.root.location.z += 0.04 + dz
    S.expr(a, "scared")
    if t < T["e2n067"][1]:
        lk = (H55[0] + 0.8 * math.cos(t * 1.6), H55[1] + 0.5 * math.sin(t * 1.6), 0.0)
        HB.look_at(a, lk, 0.8)
    if t > col0:
        HB.adele_pose_flail(a, t, 1.0, hz=6)
        S.expr(a, "shock")
    rope_set(S, [adele_foot(S), (HOLE[0] + 0.2, HOLE[1] - 0.15, 0.01 + dz), (HOLE[0] + 0.1, HOLE[1] - 0.05, -0.25 + dz)])
    S.show(G["ankle_wrap"], (0, 0, 0), parent=a.feet[0])
    # 흙먼지
    if t > col0 + 0.15:
        K().dust(S, (1.0, -1.3, -0.7), min(0.99, lin(t, col0 + 0.1, col0 + 2.4)), spread=1.3)


def cl01(x):
    return max(0.0, min(1.0, x))


def c55_cam(S, t):
    T = C55_T
    col0 = T["e2n067"][1] + 0.05
    return cams_at(t, [
        (0.0, lambda t: shake(HIGH55, t, 0.28, 0.03, 0.4)),
        (T["e2n064"][0] - 0.05, Cam((1.65, -2.95, 0.5), (1.15, -1.5, 0.2), 34)),     # 아델 (조용히)
        (T["e2n065"][0] - 0.05, Cam((1.15, -2.75, 0.45), (0.78, -1.38, 0.14), 36)),     # 허니 (셋/넷/하나 큰 거)
        (col0 - 0.15, lambda t: shake(HIGH55, t, col0, 0.06, 1.2, 11)),
        (T["e2n069"][0] - 0.1, lambda t: Cam((ceil_hole_xyz()[0] + 0.3, ceil_hole_xyz()[1] - 1.6, 2.1), ceil_hole_xyz(), 42)),  # 천장 구멍 (사르코)
    ])


# ================================================================ c56 — 굴: 다들 살았어? / 꿀도 살았어 / 핫소스 / 그거 내 돌이야? / 머리가 나와…
C56_L, C56_T, C56_END = seq(0.33, [("e2n070", 0.0), ("e2n071", 0.1), ("e2n072", 0.3), ("e2n073", 0.1),
                                   ("e2n074", 0.1)])
C56_DUR = round(C56_END + 0.32, 2)
PA_A = (-0.45, -0.35)                   # 아델 (구덩이 바닥, 앞 왼쪽)
PA_H = (0.55, -0.42)                    # 허니 (앞 오른쪽)
TURT = (0.05, -0.55)                    # 남극산 조약돌 상자 (밧줄 끝)
PIT_WIDE = Cam((0.1, -2.3, PZ + 0.55), (0.1, 0.0, PZ + 0.5), 25)
LARRY_PIT = Cam((0.6, -0.9, PZ + 0.5), (1.15, 2.45, 0.95), 30)
TURT_CU = Cam((0.06, -1.25, PZ + 0.38), (0.05, -0.55, PZ + 0.3), 50)


def pit_people(S, t, honey_jar=True):
    a, h = S.adele, S.honey
    G = _p2(S)
    S.place(h, PA_H[0], PA_H[1], face_dir(-0.6, -0.8), PZ)
    if honey_jar:
        HB.reach(h, "l", (-0.02, -0.16, 0.3), pole=(1, 0.3, -1))
        HB.reach(h, "r", (0.08, -0.16, 0.26), pole=(1, 0.3, -1))
        HB.hold(h, "l", G["jar"], (0.03, -0.05, -0.02), (R(90), 0, R(90)))
    S.place(a, PA_A[0], PA_A[1], face_dir(0.6, -0.8), PZ)


def c56_pose(S, t):
    a, h = S.adele, S.honey
    G = _p2(S)
    T = C56_T
    pit_mode(S)
    fill(S, (0.1, 0.0, PZ + 0.5), mult=0.9)
    mountain(S, 1.0)
    pit_people(S, t)
    # 허니: 꿀단지 뺨에
    s71 = T["e2n071"]
    cheek = HB.env(t, s71[0] - 0.1, s71[1] + 0.6, fade=0.25)
    HB.head(h, turn=-25 * cheek, roll=-14 * cheek)
    S.expr(h, {"happy": cheek, "deadpan": 1 - cheek})
    # 아델: 기침(먼지) → 상자 위 '돌' 발견 → 홀린 속삭임 → 공포
    S.expr(a, "sad")
    cough = hop(t, 0.2, 0.25, 1) + hop(t, 0.55, 0.25, 1)
    a._tilt = R(12) * cough
    s73, s74 = T["e2n073"], T["e2n074"]
    HB.look_at(a, (TURT[0], TURT[1], PZ + 0.3), HB.env(t, s73[0] - 0.4, None))
    if t > s73[0]:
        S.expr(a, {"sad": 0.4, "wide": 0.6})
    if t > s74[0]:
        S.expr(a, "scared")
        HB.adele_flip(a, "l", 80, 40, amt=HB.env(t, s74[0], None))
        HB.adele_flip(a, "r", 80, 40, amt=HB.env(t, s74[0], None))
        a._tilt = R(-10)
    HB.look_at(h, (TURT[0], TURT[1], PZ + 0.3), HB.env(t, s74[0] - 0.3, None))
    # 밧줄: 아델 발목 → 상자 위 거북 입
    S.show(G["pebble_box"], (TURT[0], TURT[1], PZ), (0, 0, R(-8)))
    tz = PZ + 0.24
    neck = ease(lin(t, s74[0] - 0.2, s74[1] + 0.3)) * 0.85
    tu = K().turtle_at(S, (TURT[0], TURT[1], tz), R(-20), neck=neck, close=1.0 - neck,
                       blink=0.0, mouth=0.2)
    rope_from_adele(S, turtle_mouth(S), slack=0.02)
    # 래리: 창턱에서 내려다봄 + 핫소스 발견 (가리킴)
    L = larry_sill(S, t, 1.0)
    S.SA.open_window(S.sd, 1.0)
    L.neck.rotation_euler.x += R(30)
    s72 = T["e2n072"]
    pt = HB.env(t, s72[0], s72[1] + 0.3)
    larry_arms(S, up=60 * pt, spread=10 * pt, side="r")
    S.show(G["sauce_full"], (0.95, 0.55, PZ + 0.28), (R(15), R(-20), 0))


def c56_cam(S, t):
    T = C56_T
    return cams_at(t, [
        (0.0, PIT_WIDE),
        (T["e2n072"][0] - 0.05, LARRY_PIT),
        (T["e2n073"][0] - 0.05, Cam((-0.05, -1.7, PZ + 0.45), (-0.25, -0.35, PZ + 0.35), 34)),
        (T["e2n074"][0] - 0.05, lambda t: cam_push(TURT_CU, Cam((0.06, -1.0, PZ + 0.35), (0.05, -0.55, PZ + 0.31), 60),
                                                    ease(lin(t, T["e2n074"][0], T["e2n074"][1] + 0.3)))),
    ])


# ================================================================ c57 — 거북 ECU · 다큐 내레이션
C57_L, C57_T, C57_END = seq(0.3, [("e2n075", 0.0), ("e2n076", 0.2), ("e2n077", 0.35)])
C57_DUR = round(C57_END + 0.32, 2)
TURT_ECU = Cam((0.07, -0.98, PZ + 0.33), (0.05, -0.6, PZ + 0.31), 70)


def c57_pose(S, t):
    G = _p2(S)
    pit_mode(S)
    fill(S, (0.1, 0.0, PZ + 0.5), mult=0.9)
    mountain(S, 1.0)
    S.show(G["pebble_box"], (TURT[0], TURT[1], PZ), (0, 0, R(-8)))
    tz = PZ + 0.24
    # 아주 천천히 한 번 깜빡 (2.6~3.6), 마지막 줄에 고개 살짝 카메라
    bl = math.sin(math.pi * lin(t, 3.4, 4.4)) if 3.4 < t < 4.4 else 0.0
    turn = R(-20) + R(14) * ease(lin(t, C57_T["e2n077"][0] - 0.2, C57_T["e2n077"][1]))
    K().turtle_at(S, (TURT[0], TURT[1], tz), turn, neck=0.85 + 0.05 * math.sin(t * 0.7), blink=bl, mouth=0.2)
    pit_people(S, t)
    rope_from_adele(S, turtle_mouth(S), slack=0.02)


def c57_cam(S, t):
    return cam_push(TURT_ECU, Cam((0.07, -0.84, PZ + 0.32), (0.05, -0.6, PZ + 0.31), 78), ease(lin(t, 0, C57_DUR)))


# ================================================================ c58 — 증거 있어?! · 휙팬 삼세번 · 범인은 먹지 마!! · 안 열려.
C58_L, C58_T, C58_END = seq(0.45, [("e2n078", 0.0), ("e2n079", 0.1), ("e2n080", 0.1), ("e2n081", 0.1),
                                   ("e2n082", 0.1)])
C58_DUR = round(C58_END + 0.32, 2)
A58 = Cam((-0.1, -1.75, PZ + 0.5), (-0.45, -0.35, PZ + 0.42), 36)
MT58 = Cam((0.2, -1.6, PZ + 0.75), (0.15, 1.0, PZ + 0.5), 26)
H58 = (0.2, 0.6)


def c58_pose(S, t):
    a, h = S.adele, S.honey
    G = _p2(S)
    T = C58_T
    pit_mode(S)
    fill(S, (0.1, 0.0, PZ + 0.5), mult=0.9)
    w1 = T["e2n079"][1] - 0.05            # 휙팬 ① (더미 절반)
    w2 = T["e2n080"][1] - 0.05            # 휙팬 ② (더미 없음)
    if t < w1:
        mountain(S, 1.0)
    elif t < w2:
        mountain(S, 0.4, flats=0.5)
    else:
        mountain(S, 0.0, flats=1.0)
        S.show(G["pebble_box_small"], (H58[0] + 0.05, H58[1] + 0.25, PZ))
    # 아델: 위(천장 구멍)를 보며 "산더미예요! 보세요—" 날개로 뒤를 가리킴
    S.place(a, PA_A[0], PA_A[1], face_dir(0.5, -0.9), PZ)
    S.expr(a, "happy")
    up = HB.env(t, 0.5, T["e2n079"][1], fade=0.2)
    HB.head(a, up=40 * up)
    HB.adele_pose_point(a, "l", (0.15, 1.2, PZ + 0.6), HB.env(t, T["e2n079"][0] + 0.3, w1 + 0.3, fade=0.15), look=False)
    if t > w1:
        S.expr(a, "shock")
        HB.look_at(a, (H58[0], H58[1], PZ + 0.3), 1.0)
    if t > T["e2n081"][0] - 0.05:
        S.expr(a, "angry")
        HB.adele_pose_flail(a, t, HB.env(t, T["e2n081"][0] - 0.05, T["e2n081"][1] + 0.1, fade=0.08))
    if t > T["e2n082"][1]:
        HB.adele_pose_hands_on_hips(a, HB.env(t, T["e2n082"][1], None))
    # 허니: 더미 앞에서 우물우물 → 납작한 상자 위에 앉아 거북을 통째로 문 채
    if t < w2:
        S.place(h, H58[0] + 0.25, H58[1] - 0.15, face_dir(-0.3, -1.0), PZ)
        chew(S, h, t, 10, 0.6)
        HB.reach(h, "r", (0.04, -0.2, 0.3), pole=(1, 0.2, -1))
        S.expr(h, "deadpan")
    else:
        HB.sit_at(S, h, H58[0], H58[1], PZ + 0.03, face_dir(-0.4, -1.0), style="knees_up", edge=False)
        S.expr(h, "deadpan")
        HB.head(h, up=10)
        # 거북 (닫힌 '돌')을 입에 물고 있음 → 머리 피벗 기준
        tu = K().turtle_at(S, (0, 0, 0), 0.0, neck=0.0, close=1.0)
        hm = HB.world_matrix(h.head)
        p = hm @ Vector((0.0, -0.13, -0.035))
        tu.root.location = tuple(p)
        tu.root.rotation_euler = (R(90), 0, h.root.rotation_euler.z)
        S.talk_override(h, 0.75 if not (T["e2n082"][0] < t < T["e2n082"][1]) else 0.75 + 0.1 * math.sin(t * 20))
        HB.arms_crossed(h, HB.env(t, w2 + 0.3, None))


def c58_cam(S, t):
    T = C58_T
    w1 = T["e2n079"][1] - 0.05
    w2 = T["e2n080"][1] - 0.05

    def whip(t0, c0, c1):
        return lambda t: cam_push(c0, c1, ease(lin(t, t0, t0 + 0.22)))
    return cams_at(t, [
        (0.0, Cam((-0.15, -1.55, PZ + 0.22), (-0.42, -0.35, PZ + 0.62), 30)),   # 위(천장 구멍) 보며 소리치는 아델 로우
        (T["e2n079"][0] - 0.05, A58),
        (w1 - 0.1, whip(w1 - 0.1, A58, MT58)),
        (T["e2n080"][0] - 0.05, whip(T["e2n080"][0] - 0.05, MT58, A58)),
        (w2 - 0.1, whip(w2 - 0.1, A58, MT58)),
        (T["e2n081"][0] + 0.25, Cam((0.55, -1.05, PZ + 0.42), (0.2, 0.6, PZ + 0.3), 40)),
    ])


# ================================================================ c59 — 퉤 · 맵네 · 판자 · 죽었어! · 소파는 내 거 · 습관이야 · 바닥이 없지
C59_L, C59_T, C59_END = seq(0.45, [("e2n083", 0.0), ("e2n084", 0.25), ("e2n085", 0.1), ("e2n086", 0.6),
                                  ("e2n087", 0.6)])
C59_DUR = round(C59_END + 0.31, 2)
H59 = (0.25, -0.15)
MED59 = Cam((-0.05, -1.75, PZ + 0.55), (0.0, -0.1, PZ + 0.35), 30)
H_CU59 = Cam((0.45, -1.45, PZ + 0.42), (0.22, -0.15, PZ + 0.38), 40)


def c59_pose(S, t):
    a, h = S.adele, S.honey
    G = _p2(S)
    T = C59_T
    pit_mode(S)
    fill(S, (0.1, 0.0, PZ + 0.5), mult=0.9)
    mountain(S, 0.0, flats=1.0)
    s83 = T["e2n083"]
    spit = 0.25
    # 거북 퉤 (0.25) → 바닥에 멀쩡히 (머리 쏙 내밀고 슬금)
    if t < spit:
        tu = K().turtle_at(S, (0, 0, 0), 0.0, neck=0.0, close=1.0)
    elif t < spit + 0.45:
        x_ = lin(t, spit, spit + 0.45)
        p = Vector((H59[0] - 0.05, H59[1] - 0.14, PZ + 0.42)).lerp(Vector((-0.1, -0.55, PZ)), x_)
        p.z += 0.25 * math.sin(math.pi * x_)
        K().turtle_at(S, tuple(p), x_ * 6, neck=0.0, close=1.0)
    else:
        nk = ease(lin(t, 2.0, 3.0))
        K().turtle_at(S, (-0.1, -0.55, PZ), R(-150), neck=0.6 * nk, close=1 - nk)
    # 허니: 핫소스 빈 병 손에서 툭 → 맵네 → 판자처럼 옆으로 쿵 → 코골이 → 눈 번쩍 → 습관이야
    fall0 = s83[1] + 0.12
    fall = lin(t, fall0, fall0 + 0.45)
    S.place(h, H59[0], H59[1], face_dir(-0.25, -1.0), PZ)
    if t < fall0:
        HB.reach(h, "r", (0.12, -0.15, 0.22), pole=(1, 0.2, -1))
        if t < s83[0] - 0.05:
            HB.hold(h, "r", G["sauce_empty"], (0, -0.02, -0.03), (R(180), 0, 0))
        S.expr(h, "deadpan")
        if t > s83[0]:
            S.expr(h, {"deadpan": 0.6, "shock": 0.4})
    ang = R(90) * (fall ** 2) if fall < 1 else R(90) + R(4) * wobble(t, 6, 1, 8, fall0 + 0.45)
    h.root.rotation_euler.y = ang
    h.root.location.z = PZ + 0.11 * math.sin(ang)
    HB.arms_rest(h, 1.0 if t > fall0 else 0.0)
    if t > fall0:
        S.expr(h, "sleepy")
        h._force_blink = 1.0
    if t > s83[0] - 0.05:
        S.show(G["sauce_empty"], (H59[0] + 0.15, H59[1] - 0.25, PZ + 0.025 + 0.12 * (1 - lin(t, s83[0] - 0.05, s83[0] + 0.2))),
               (R(90) * lin(t, s83[0] - 0.05, s83[0] + 0.2), 0, R(40)))
    snore = T["e2n085"][1] + 0.12
    if t > snore:
        S.talk_override(h, 0.4 * hop(t, snore, 0.35, 1.0))
    wake = T["e2n086"][0] - 0.15
    if t > wake:
        h._force_blink = None
        S.expr(h, {"wide": 1.0} if t < wake + 0.35 else "deadpan")
    # 아델: 허니가 죽었어! (날개 퍼덕, 허니에게 달려듦) → 래리 째려봄
    s84 = T["e2n084"]
    S.place(a, -0.3, -0.3, face_dir(0.8, -0.5), PZ)
    if t > fall0 + 0.2:
        S.expr(a, "scared")
        HB.adele_pose_flail(a, t, HB.env(t, s84[0] - 0.05, s84[1] + 0.2, fade=0.1))
        HB.look_at(a, (H59[0] + 0.2, H59[1], PZ + 0.1), 1.0)
    if t > T["e2n085"][0]:
        S.expr(a, "angry")
        HB.look_at(a, LARRY_HEAD_W, HB.env(t, T["e2n085"][0], T["e2n086"][0], fade=0.15))
    if t > wake:
        S.expr(a, {"shock": 0.6, "angry": 0.4})
        HB.look_at(a, (H59[0] + 0.2, H59[1], PZ + 0.1), 1.0)
    # 래리: 창턱 (소파는 내 거 — 뒤집힌 소파 가리킴)
    L = larry_sill(S, t, 1.0)
    S.SA.open_window(S.sd, 1.0)
    L.neck.rotation_euler.x += R(30)
    larry_arms(S, up=55 * HB.env(t, T["e2n085"][0], T["e2n085"][1] + 0.3), side="r")


def c59_cam(S, t):
    T = C59_T
    fall0 = T["e2n083"][1] + 0.12
    return cams_at(t, [
        (0.0, H_CU59),
        (fall0 - 0.05, lambda t: shake(MED59, t, fall0 + 0.4, 0.025, 0.4)),
        (T["e2n085"][0] - 0.05, LARRY_PIT),
        (T["e2n085"][1] + 0.05, Cam((0.6, -1.4, PZ + 0.34), (0.62, -0.15, PZ + 0.1), 34)),   # 허니 얼굴 (코골이·번쩍)
        (T["e2n087"][0] - 0.05, Cam((0.3, -2.3, PZ + 0.4), (0.2, 0.6, -0.2), 22)),             # 구덩이에서 올려다본 와이드
    ])


# ================================================================ c60 — 범퍼 ③ (다음 날 아침): 계단이 없다
C60_L, C60_T, C60_END = seq(0.3, [("e2n088", 0.0)])
C60_DUR = round(C60_END + 0.3, 2)


def c60_pose(S, t):
    G = _p2(S)
    k = K()
    # 계단 전체가 없음 (층계참만 덩그러니) + 계단 자리에 구덩이
    for o in G["stairs"]:
        o.location.z -= 50.0
    S.show(G["tape"], (40.0, 0.0, 0.0))
    S.show(G["hole2"], (40.0, -1.75, 0.004), (0, 0, 0), scale=(3.6, 4.6, 1.0))
    S.show(G["bumper_box"], (40.6, -4.1, 0.0), (0, 0, R(18)))


def c60_cam(S, t):
    return cam_push(Cam((40.6, -8.8, 1.25), (40.0, -1.0, 2.6), 22), Cam((40.55, -8.4, 1.3), (40.0, -1.0, 2.6), 23),
                    ease(lin(t, 0, C60_DUR)))


# ================================================================ c61 — 태그: 피해 내역서 (바닥 없는 거실, 아침)
C61_L, C61_T, C61_END = seq(0.15, [("e2n089", 0.0), ("e2n090", 0.1), ("e2n091", 0.1), ("e2n092", 0.6),
                                  ("e2n093", 0.1)])
C61_DUR = round(C61_END + 0.2, 2)
TA = (-2.12, 0.18)                  # 아델: 바닥 띠 끝 (다리 늘어뜨림)
TH = (-2.12, 0.82)                  # 허니
T_TURN_A = face_dir(1.0, -0.55)
T_TURN_H = face_dir(1.0, -0.45)
TAG_TWO = Cam((-1.3, -1.05, 0.42), (-2.08, 0.5, 0.22), 34)
TAG_WIDE = Cam((-0.35, -2.5, 0.95), (-0.8, 0.9, -0.35), 22)


def tag_set(S, t):
    G = _p2(S)
    pit_mode(S, couch=False)
    S.show(G["strip"], (0, 0, 0))
    if "ceil_plug" not in S.extra:
        x, y, z = ceil_hole_xyz()
        S.show(G["ceil_hole"], (x, y, z - 0.002))
    F = G["furn"]
    if "couch_root" in F:     # 구덩이 바닥에 뒤집힌 소파
        F["couch_root"].location = (-0.6, 0.9, PZ + 0.72)
        F["couch_root"].rotation_euler = (0, R(178), R(-12))
    # 거북: 깨지기 쉬움 상자 위에서 잠
    S.show(G["fragile_pkg"], (-1.2, 0.2, PZ), (0, 0, R(15)))
    K().turtle_at(S, (-1.2, 0.2, PZ + 0.2), R(-160), neck=0.15, close=0.6, blink=1.0)


def tag_pair(S, t, adele_sit=True):
    a, h = S.adele, S.honey
    HB.sit_at(S, h, TH[0], TH[1], 0.0, T_TURN_H, edge=False, legs=85)
    for lg, kn in ((h.leg_l, h.knee_l), (h.leg_r, h.knee_r)):     # 바닥 띠 끝에 걸터앉아 정강이를 구덩이로 늘어뜨림
        lg.rotation_euler.x = -R(80)
        kn.rotation_euler.x = R(85)
    HB.arms_rest(h, 1.0)
    HB.reach(h, "l", (-0.16, -0.05, 0.0), pole=(1, 0.3, -1))     # 두 손 바닥 띠 짚음
    HB.reach(h, "r", (0.16, -0.05, 0.0), pole=(1, 0.3, -1))
    if adele_sit:
        HB.adele_sit_at(S, a, TA[0], TA[1], 0.0, T_TURN_A, amt=1.0)
    return a, h


def c61_pose(S, t):
    G = _p2(S)
    T = C61_T
    tag_set(S, t)
    a, h = tag_pair(S, t)
    S.expr(h, "deadpan")
    S.expr(a, "sad")
    # 둘 다 천장 구멍(사르코)을 올려다봄 → 아델 작게
    HB.look_at(a, ceil_hole_xyz(), HB.env(t, 0.2, T["e2n090"][0] + 0.3))
    HB.look_at(h, ceil_hole_xyz(), HB.env(t, 0.5, T["e2n091"][0]) * 0.7)
    HB.look_at(h, head_pt(a), HB.env(t, T["e2n091"][0] + 0.1, T["e2n092"][0], fade=0.2) * 0.5)
    # 상자 (품에) → 경건하게 뜯음 → 돌 꺼냄 → 멈춤 → 이거 내 돌이잖아?!
    box = G["pebble_box_small"]
    S.show(box, (TA[0] + 0.24, TA[1] - 0.12, 0.0), (0, 0, T_TURN_A))
    s92, s93 = T["e2n092"], T["e2n093"]
    if t > s92[0]:
        S.expr(a, "happy")
        HB.adele_flip(a, "l", 60, 50, amt=HB.env(t, s92[0], s92[1], fade=0.2))
        HB.adele_flip(a, "r", 60, 50, amt=HB.env(t, s92[0], s92[1], fade=0.2))
    lift = ease(lin(t, s92[1] - 0.6, s92[1] - 0.1))
    if lift > 0:
        p = Vector((TA[0] + 0.24, TA[1] - 0.12, 0.15)).lerp(Vector(head_pt(a)) + Vector((0.08, -0.12, -0.04)), lift)
        S.show(G["pebble_tag"], tuple(p))
        HB.look_at(a, tuple(p), lift)
        HB.adele_flip(a, "r", 80 * lift, 70, amt=lift)
    if t > s92[1]:
        S.expr(a, {"deadpan": 1.0})
    if t > s93[0]:
        S.expr(a, "shock")
        a._lift = 0.04 * hop(t, s93[0] + 0.2, 0.3, 1.0)


def c61_cam(S, t):
    T = C61_T
    return cams_at(t, [
        (0.0, Cam((-1.15, -1.5, 0.62), (-1.9, 0.5, 0.48), 28)),          # 둘 + 구덩이 + 천장 쪽 (사르코 V.O.)
        (T["e2n090"][0] - 0.05, TAG_TWO),
        (T["e2n092"][1] - 0.6, Cam((-1.55, -0.85, 0.32), (-2.12, 0.18, 0.28), 45)),   # 아델 미디엄 (돌)
    ])


# ================================================================ c62 — 래리 정기배송 · 아델 돌진 → 추락 · 정적 · 배송 완료
C62_L, C62_T, C62_END = seq(0.15, [("e2n094", 0.0), ("e2n095", 0.8)])
C62_PAUSE = 1.0                                   # 의도된 정적 ② (허니 구덩이 → 카메라)
_l, _t, _e = seq(C62_END + C62_PAUSE, [("e2n096", 0.0)])
C62_L += _l
C62_T.update(_t)
C62_DUR = round(_e + 0.6, 2)
H_CU62 = Cam((-1.35, -0.55, 0.42), (-2.12, 0.82, 0.32), 48)


def c62_pose(S, t):
    a, h = S.adele, S.honey
    G = _p2(S)
    T = C62_T
    tag_set(S, t)
    # 래리 창문 쑥 (하이! ~ 할인!)
    pop = back(lin(t, -0.1, 0.3), 2.0)
    S.SA.open_window(S.sd, 1.0)
    L = larry_sill(S, t, pop)
    hi = HB.env(t, 0.1, T["e2n094"][1] + 0.2)
    larry_arms(S, up=95 * hi, spread=50 * hi)
    # 아델: 벌떡 → 날개 퍼덕 돌진 (래리 쪽 = +X) → 첫발이 허공 → 쑥
    run0 = T["e2n094"][1] + 0.15
    S.show(G["pebble_tag"], (TA[0] + 0.15, TA[1] - 0.2, 0.0))
    _, hh = tag_pair(S, t, adele_sit=False)
    if t < run0:
        HB.adele_sit_at(S, a, TA[0], TA[1], 0.0, T_TURN_A, amt=1.0)
        S.expr(a, "angry")
        HB.look_at(a, LARRY_HEAD_W, HB.env(t, 0.3, None))
    else:
        dt = t - run0
        x = TA[0] + min(0.25, dt * 0.9)
        fall = max(0.0, dt - 0.28)
        z = -4.9 * fall * fall * 1.2
        S.place(a, x, TA[1] + 0.05, face_dir(1.0, 0.4), max(PZ - 0.5, z))
        S.expr(a, "angry" if fall == 0 else "shock")
        HB.adele_pose_flail(a, t, 1.0, hz=7)
        if fall > 0:
            HB.adele_flip(a, "l", 160, 0)
            HB.adele_flip(a, "r", 160, 0)
    # 허니: 구덩이를 내려다보다가 → 천천히 카메라
    S.expr(h, "deadpan")
    look_down = HB.env(t, run0 + 0.3, None, fade=0.3)
    HB.look_at(h, (TA[0] + 0.4, TA[1], PZ + 0.3), look_down * (1 - ease(lin(t, T["e2n095"][1] + 0.5, T["e2n096"][0] - 0.1))))
    camv = H_CU62.loc
    HB.look_at(h, camv, ease(lin(t, T["e2n095"][1] + 0.5, T["e2n096"][0] - 0.05)))


def c62_cam(S, t):
    T = C62_T
    run0 = T["e2n094"][1] + 0.15
    return cams_at(t, [
        (0.0, Cam((0.75, 0.45, 0.95), (1.15, 2.45, 1.0), 30)),          # 래리 창문 (하이! 정기배송…)
        (run0 - 0.35, TAG_TWO),                                           # 둘: 아델 벌떡 → 돌진 → 쑥
        (T["e2n095"][1] + 0.35, lambda t: cam_push(H_CU62, Cam((-1.5, -0.3, 0.4), (-2.12, 0.82, 0.33), 55),
                                                    ease(lin(t, T["e2n095"][1] + 0.35, T["e2n096"][1])))),
    ])


# ================================================================ 컷 목록
CUTS = [
    Cut("c50", round(C50_END + 0.31, 2), c50_pose, c50_cam, set="stoop", light="night", lines=C50_L,
        music=[(0.0, "bumper")], note="범퍼 ② 브라운스톤 밤: 미끼 상자, 위층 창만 불 → Hey! 불 꺼! (불 탁)"),
    Cut("c51", C51_DUR, c51_pose, c51_cam, light="night", lines=C51_L,
        cues=[(C51_T["e2n049"][1], "laugh", 1.6), (C51_T["e2n051"][1], "laugh", 1.7)],
        note="2막 1장 밧줄: 아델 발목 밧줄 → 구멍 / 허니 구멍 노천탕 시리얼, '그건 내 대사야' 천천히 고개"),
    Cut("c52", C52_DUR, c52_pose, c52_cam, light="night", lines=C52_L,
        cues=[(C52_T["e2n054"][1], "laugh", 1.7)], sfx=[(0.12, "whoosh"), (0.42, "thud")],
        note="팽! 아델 앞으로 쿵, 1초에 1cm 끌려감 (유언 톤) / 허니 '걸어가는 게 빠르겠다'"),
    Cut("c53", C53_DUR, c53_pose, c53_cam, light="night", lines=C53_L,
        cues=[(C53_T["e2n056"][1], "laugh", 1.6), (C53_T["e2n059"][1], "laugh", 1.7)],
        sfx=[(C53_T["e2n057"][0] + 0.25, "window_slide"), (C53_T["e2n058"][1] + 0.3, "door_slam")],
        note="붙잡기 ① 허니 꼬리 → 가죽 안에서 빙글 / ② 래리 '돌 하나' → 받고 창문 탁 → 감사합니다~"),
    Cut("c54", C54_DUR, c54_pose, c54_cam, light="night", lines=C54_L,
        cues=[(C54_T["e2n063"][1], "laugh", 1.8)],
        sfx=[(C54_T["e2n060"][1] - 0.15, "wood_crack"), (C54_T["e2n061"][1] + 0.42, "thud")],
        note="냉장고 문 우지끈 → 엎어짐 쿵 → 꿀단지 데굴 / 꽈아아악 / 정적 1.2초 (허니 눈 커짐) / 꿀!!!"),
    Cut("c55", C55_DUR, c55_pose, c55_cam, light="night", lines=C55_L,
        cues=[(C55_T["e2n066"][0], "ooh", 1.3), (C55_T["e2n068"][1], "big_laugh", 2.6), (C55_T["e2n069"][1], "laugh", 1.7)],
        sfx=[(0.28, "thud"), (0.4, "wood_crack"), (C55_T["e2n065"][1], "wood_crack"), (C55_T["e2n066"][1], "wood_crack"),
             (C55_T["e2n067"][1] + 0.05, "bricks")],
        note="배치기 쾅 → 쩌억 금 / 셋. 넷. 하나. 큰 거. → 바닥 통째 붕괴(흙먼지) / 내 보증금! / 사르코 천장 구멍"),
    Cut("c56", C56_DUR, c56_pose, c56_cam, light="night", lines=C56_L,
        cues=[(C56_T["e2n071"][1], "aww", 1.0), (C56_T["e2n074"][1], "laugh", 1.7)],
        note="굴(무너진 바닥 밑): 택배 산 + 뒤집힌 소파, 래리 창턱에서 내려다봄 / 밧줄 끝 조약돌 상자 위 '돌'에서 머리"),
    Cut("c57", C57_DUR, c57_pose, c57_cam, light="night", lines=C57_L,
        cues=[(C57_T["e2n077"][1], "big_laugh", 2.6)],
        note="거북 ECU 천천히 한 번 깜빡 · 다큐 내레이션 3줄"),
    Cut("c58", C58_DUR, c58_pose, c58_cam, light="night", lines=C58_L,
        cues=[(C58_T["e2n082"][1], "big_laugh", 2.6)], sfx=[(C58_T["e2n079"][1] - 0.1, "whoosh"), (C58_T["e2n080"][1] - 0.1, "whoosh")],
        note="증거 있어?! → 휙팬 ×2: 더미 가득 → 절반 → 없음, 허니 입에 닫힌 거북 / 안 열려."),
    Cut("c59", C59_DUR, c59_pose, c59_cam, light="night", lines=C59_L,
        cues=[(C59_T["e2n085"][1], "laugh", 1.6), (C59_T["e2n086"][1], "laugh", 1.7), (C59_T["e2n087"][1], "laugh", 1.7)],
        sfx=[(0.25, "peck"), (C59_T["e2n083"][0] - 0.05, "knock"), (C59_T["e2n083"][1] + 0.55, "thud"),
             (C59_T["e2n085"][1] + 0.12, "snore")],
        note="거북 퉤 · 빈 핫소스 툭 · 맵네 · 판자처럼 쿵 / 허니가 죽었어! / 소파는 내 거 / 코골이 → 번쩍 / 바닥이 없지"),
    Cut("c60", C60_DUR, c60_pose, c60_cam, set="stoop", light="day", lines=C60_L, music=[(0.0, "bumper")],
        note="범퍼 ③ 다음 날 아침: 계단 없음 + 구덩이 + 출입금지 테이프 / 택배요~ …어? 계단이 없네?"),
    Cut("c61", C61_DUR, c61_pose, c61_cam, light="day", lines=C61_L,
        cues=[(C61_T["e2n091"][1], "laugh", 1.7)],
        note="태그: 바닥 없는 거실, 현관 앞 바닥 띠에 걸터앉은 둘 / 피해 내역서 / 상자 속 돌 = 내 돌"),
    Cut("c62", C62_DUR, c62_pose, c62_cam, light="day", lines=C62_L,
        cues=[(C62_T["e2n094"][1], "big_laugh", 2.6), (C62_T["e2n094"][1] + 0.2, "whoo", 1.4),
              (C62_T["e2n096"][1], "big_laugh", 2.8), (C62_T["e2n096"][1] + 0.3, "applause", 3.0)],
        sfx=[(0.0, "window_slide"), (C62_T["e2n095"][0] + 0.1, "slide_down")],
        note="래리 '정기배송 10% 할인' → 아델 돌진, 첫발 허공 → 쑥 / 정적 1.0 허니 카메라 응시 / …배송 완료."),
]
