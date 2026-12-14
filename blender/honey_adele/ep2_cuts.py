"""2화 — The One With the Porch Pirate (택배 도둑). 새 대본 (/home/user/dejalal/series/ep2.md) 컷 정의.

작가 1 (이 파일): 콜드오픈 c01~c03 (TITLE_AFTER="c03") + 범퍼① c05 + 1막 c06~c12 (…엘리베이터네. 까지).
작가 2 (ep2_part2.py): 범퍼② (Hey! 불 꺼!, e2n045) 부터 끝까지. 파일 끝에서 CUTS += ep2_part2.CUTS.
대사 id: e2n001~e2n044 = 이 파일, e2n045~ = part2.

================================================================ 파트 2 가 import 해서 쓰는 것
  타이밍 : D(lid) 음성 길이, lay(t0, spec) 시트콤 대사 배치 (아래 설명), seq(t0, [(lid, gap)]) (옛 형식)
  카메라 : two_cam(p, q, ...), single(p, ...), cam_push(c0, c1, x), cam_cuts(t, [(t_switch, Cam), ...])
  연기   : cheat_face(p, q), head_pt(rig), chew(S, rig, t), adele_flap, adele_point, adele_display, adele_puff,
           honey_floor(S, x, y, turn, paw, drop) (바닥에 퍼질러 앉음), honey_crown(S, x, y, turn, crown_z) (구멍/소파/냉장고에서 머리만),
           larry_sill(S, pop) (창틀에 상반신), larry_arms(S, up, spread, side), larry_up(S, x, y, turn, z)
  세트   : apt_state(S, floor=, ceiling=, couch=, fridge_hole=, fridge_door=, window=, wb=)  ← 아파트 컷마다 맨 처음 호출
             floor   : 0 = 멀쩡(러그 조각 제자리) / 1 = 구멍 열림 (HOLE 중심 반지름 0.24, 아래 흙 구덩이)
             ceiling : 0 = 멀쩡 / 1 = 구멍 (CEIL_HOLE, HOLE 바로 위)
             couch   : 0 = 멀쩡 / 1 = 오른쪽 방석 튀어 나가 바닥에, 좌판에 검은 구멍 (COUCH_HOLE)
             fridge_hole : 냉장고 바닥 검은 구멍
             fridge_door : 0..1 열림, sag=경첩 하나 풀려 처짐(도)  → fridge_door(S, open_amt, sag)
           apt_aftermath(S) = 1막 끝 상태 (바닥·천장·소파·냉장고 구멍 전부, 냉장고 문 경첩 덜렁)
           stoop_day(S) / stoop_night(S): 계단 세트 국소 조명 (매 프레임 night 로 리셋됨)
  마크   : HOLE, CEIL_HOLE, COUCH_HOLE, FRIDGE_IN, WIN_SILL, A_WIN(창 앞 아델), WB(화이트보드), TRAP(덫 자리)
  소품   : S.extra["wb"] 화이트보드, ["stick"] 막대기, ["bait"] 미끼 조약돌, ["lid"] 씹는 골판지, ["fish"] 생선,
           ["rope"] 밧줄 묶음, ["plaster"] 석고 조각 list, ["rug_patch"] 러그 원판, ["floor_pieces"],
           (ep2_kit 그대로) box_small / box_fragile(+K.fragile_eyes) / trash_bag / doorbell / phone / dust / turtle /
           stoop(x+40) / burrow(x+80) 등 — ep2_kit.py 머리말 참고.
  part 2 전용 에셋이 필요하면 ep2_part2.py 에 setup2(S) 를 두면 setup() 끝에서 불린다.

lay(t0, spec): spec 원소
    "e2n001"                 → 직전 대사 끝 + GAP(0.12) 에 시작
    ("e2n001", gap)          → 직전 대사 끝 + gap (음수 = 끼어들기 겹침)
    ("laugh"|"big_laugh"|"applause"|"whoo"|"ooh"|"aww", hold[, dur])
                             → 직전 대사 끝에 큐, 다음 대사는 hold 뒤 (웃음 꼬리 위로 말함)
    ("pause", s)             → 의도된 정적
  반환 (lines, cues, T{lid:(start,end)}, end)
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, waddle, trot, hop, wobble  # noqa: E402,F401
import honey_biped as HB  # noqa: E402
from mathutils import Vector  # noqa: E402

R = math.radians
EP = 2
TITLE = "The One With the Porch Pirate"
TITLE_KO = "2화 · 택배 도둑"
LINES = "/home/user/dejalal/build/ep2/lines.json"
NEED_LARRY = True
BIPED = True
VOICE = "/home/user/dejalal/build/ep2/voice"
TITLE_AFTER = "c03"

# ================================================================ 타이밍
_DUR = {}
GAP = 0.10
CUE_DUR = dict(laugh=1.9, big_laugh=2.8, applause=2.4, whoo=1.2, ooh=1.3, aww=1.2, chuckle=1.3)


def D(lid):
    """음성 길이(초)."""
    if lid not in _DUR:
        p = f"{VOICE}/{lid}.wav"
        try:
            import soundfile as sf
            i = sf.info(p)
            _DUR[lid] = i.frames / i.samplerate
        except Exception:
            try:
                import wave
                with wave.open(p) as w:
                    _DUR[lid] = w.getnframes() / w.getframerate()
            except Exception:
                _DUR[lid] = 2.0
    return _DUR[lid]


def lay(t0, spec):
    lines, cues, T = [], [], {}
    cur = t0
    after_cue = True          # 첫 대사는 t0 에 바로
    for it in spec:
        if isinstance(it, str):
            it = (it,)
        k = it[0]
        if k in CUE_DUR:
            hold = it[1] if len(it) > 1 else 0.6
            dur = it[2] if len(it) > 2 else CUE_DUR[k]
            cues.append((round(cur + 0.02, 2), k, dur))
            cur += hold
            after_cue = True
        elif k == "pause":
            cur += it[1]
            after_cue = True
        else:
            gap = it[1] if len(it) > 1 else (0.0 if after_cue else GAP)
            s = round(cur + gap, 2)
            lines.append((k, s))
            T[k] = (s, s + D(k))
            cur = s + D(k)
            after_cue = False
    return lines, cues, T, round(cur, 2)


def seq(t0, items):
    """옛 형식 호환: [(lid, gap_before)] → ([(lid, start)], {lid: (start, end)}, end)."""
    out, tab, t = [], {}, t0
    for lid, gap in items:
        t += gap
        out.append((lid, round(t, 2)))
        tab[lid] = (t, t + D(lid))
        t += D(lid)
    return out, tab, t


# ================================================================ 마크 (아파트 좌표, 카메라 = 관객석 -Y)
COUCH_Z = 0.47
HOLE = (-0.05, 0.5)                 # 거실 바닥 구멍 (러그 오른쪽 끝, 커피테이블 오른쪽)
HOLE_R = 0.24
CEIL_Z = 2.95
CEIL_HOLE = (HOLE[0], HOLE[1], CEIL_Z)   # 바로 위 (엘리베이터)
COUCH_HOLE = (-0.59, 1.70, 0.35)    # 오른쪽 방석 자리 (좌판 바닥 윗면)
FRIDGE_X = 1.88                     # 냉장고 앞면 x (-X 를 봄), y -1.32~-0.52
FRIDGE_IN = (2.2, -0.92, 0.142)     # 냉장고 바닥 구멍 중심
WIN_SILL = (1.15, 2.42, 0.72)       # 오른쪽 창(비상계단) 창턱
LARRY_HEAD = (1.15, 2.36, 1.02)
WB = (1.12, 0.3)                    # 화이트보드 (구멍 오른쪽 앞, 창 쪽 카메라 시야 밖)
A_WB = (0.62, 0.32)                 # 화이트보드 옆 아델
A_WIN = (0.5, 1.92)                 # 창 왼쪽 아델 (흥정: 래리와 옆으로 마주 보고 3/4 치팅)
TRAP = (-2.12, 0.22)                # 콜드오픈 덫 (현관 옆, 문 앞쪽)
DOOR_OUT = (-3.0, 0.55)
DOOR_IN = (-2.25, 0.55)
HONEY_CO = (-1.3, 1.62)             # 콜드오픈 허니: 소파 왼쪽 방석
A_CO = (-1.74, 1.08)                # 콜드오픈 아델 마크 (소파 왼쪽 팔걸이 앞)
HONEY_LIE = HOLE                    # 1막: 허니가 엎드린 자리 = 구멍 자리


# ================================================================ 카메라 도구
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


def cam_push(c0, c1, x):
    return Cam(vlerp(c0.loc, c1.loc, x), vlerp(c0.target, c1.target, x), lerp(c0.lens, c1.lens, x), c1.fstop, c1.focus)


def cam_cuts(t, shots):
    """[(t_from, Cam), ...] — 시간대별 앵글 전환(멀티캠 커팅). 첫 항목 t_from 은 무시."""
    c = shots[0][1]
    for t0, cc in shots:
        if t >= t0:
            c = cc
    return c


# ================================================================ 연기 도구
def cheat_face(p, q, k=0.85):
    """p 에 선 캐릭터가 q 를 보되 카메라(-Y) 쪽으로 3/4 치팅한 방향(라디안)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy) or 1.0
    return face_dir(dx / n, dy / n - k)


def head_pt(rig, z=None):
    p = HB.world_matrix(rig.head).translation
    return (p.x, p.y, p.z if z is None else z)


def chew(S, rig, t, speed=9.0, amt=0.35):
    S.talk_override(rig, amt * abs(math.sin(t * speed)))


def adele_flap(S, t, t0, t1, hz=5.0, amp=55, base=20):
    a = S.adele
    if t0 <= t <= t1:
        k = math.sin((t - t0) * 2 * math.pi * hz)
        env = math.sin(math.pi * lin(t, t0, t1)) ** 0.4
        u = base + amp * (0.5 + 0.5 * k) * env
        HB.adele_flip(a, "l", u, 10)
        HB.adele_flip(a, "r", u, 10)
        return True
    return False


def adele_point(S, amt, side="r", up=0.0, fwd=0.0):
    HB.adele_flip(S.adele, side, 95 + up, fwd, amt=amt)


def adele_display(S, amt):
    """과시 울음 포즈: 고개 하늘로, 가슴 내밀고, 날개 뒤로 쫙."""
    a = S.adele
    HB.head(a, up=60, amt=amt)
    a._tilt = lerp(a._tilt, R(-9), amt)
    HB.adele_flip(a, "l", 40, -45, amt=amt)
    HB.adele_flip(a, "r", 40, -45, amt=amt)


def adele_puff(S, amt, jitter=0.0):
    """깃털 곤두세워 몸 부풀리기 (놀랐어!)."""
    a = S.adele
    sx = 1 + 0.55 * amt + jitter
    sz = 1 + 0.18 * amt + jitter * 0.5
    a.body.scale = (sx, sx, sz)


def adele_bounce(S, t, amt=1.0, hz=3.0):
    S.adele._lift += 0.012 * amt * abs(math.sin(t * math.pi * hz))


def idle(rig, t, seed=0.0, amt=1.0):
    if getattr(rig, "biped", False):
        rig.neck.rotation_euler.z += R(3) * math.sin(t * 0.8 + seed) * amt
    elif hasattr(rig, "head"):
        rig.head.rotation_euler.z += R(3) * math.sin(t * 0.8 + seed) * amt


def honey_prone(S, x, y, turn, chin=1.0, paw=0.0, t=0.0, z=0.0, drop=0.0):
    """허니 배 깔고 엎드림. (x,y) = 몸통 가운데. turn = 머리가 향하는 방향(face_dir).
    paw 0..1 = 오른 앞발 들어 발톱 '척'. drop = 아래로 꺼짐(m)."""
    h = S.honey
    d = Vector((math.sin(turn), -math.cos(turn), 0))           # 머리 방향 (월드)
    feet = Vector((x, y, 0)) - d * 0.3
    S.place(h, feet.x, feet.y, turn, 0.075 + z - drop)
    h.root.rotation_euler = (R(84), 0, turn)
    HB.head(h, up=62 * chin, turn=0)
    HB.arm(h, "l", fwd=165, out=18, bend=40)
    HB.arm(h, "r", fwd=165, out=18, bend=40)
    if paw > 0:
        HB.arm(h, "r", fwd=120, out=30, bend=75, amt=paw)
    for s in ("l", "r"):
        getattr(h, "leg_" + s).rotation_euler.x = R(8)
    return h


def honey_floor(S, x, y, turn, paw=0.0, drop=0.0):
    """허니 바닥(러그)에 퍼질러 앉음 (무릎 세움). paw 0..1 = 오른 앞발 들어 발톱 '척'. drop = 아래로 꺼짐(m)."""
    h = S.honey
    HB.sit_at(S, h, x, y, 0.0, turn, style="knees_up", edge=False)
    h.root.location.z -= drop
    if paw > 0:
        HB.arm(h, "r", fwd=105, out=25, bend=70, amt=paw)
        h.hand_r.rotation_euler.x += R(-30) * paw
    return h


def honey_crown(S, x, y, turn, crown_z, head_up=0.0, look=None, look_amt=1.0):
    """구멍/소파/냉장고 속 허니: 정수리가 crown_z 가 되도록 루트를 내린다 (몸은 세트가 가림)."""
    h = S.honey
    S.place(h, x, y, turn, 0.0)
    HB.head(h, up=head_up)
    if look is not None:
        HB.look_at(h, look, look_amt)
    top = S.world(h.head).z + 0.075
    h.root.location.z = crown_z - top
    return h


def larry_sill(S, pop=1.0, x=None):
    """창턱에 걸터앉아 상반신을 들이민 래리. pop 0..1 = 밖에서 쑥."""
    L = S.larry
    sx, sy, sz = WIN_SILL
    y = lerp(3.15, sy, pop)
    z = lerp(0.5, sz, min(1.0, pop))
    S.place(L, sx if x is None else x, y, face_dir(-0.55, -1), z)
    S.L.larry_pose(L, 0.7)
    return L


def larry_arms(S, up=0.0, spread=0.0, side="both"):
    L = S.larry
    for s, sx in (("l", -1), ("r", 1)):
        if side not in ("both", s):
            continue
        arm = getattr(L, f"arm_{s}")
        arm.rotation_euler = (arm.rotation_euler.x + R(-up), arm.rotation_euler.y, arm.rotation_euler.z + R(-sx * spread))


def larry_up(S, x, y, turn=0.0, z=0.0):
    L = S.larry
    S.place(L, x, y, turn, z)
    S.L.larry_pose(L, "upright")
    return L


def honey_dirt(S):
    """허니 등에 흙덩이 (두발 몸통 등줄기)."""
    import ep2_kit as K
    d = K.honey_dirt(S)
    S.show(d, (0.0, 0.125, -0.01), (R(-90), 0, 0), parent=S.honey.hips, scale=0.72)
    return d


# ================================================================ 세트 상태
def fridge_door(S, open_amt=0.0, sag=0.0):
    p = S.rig_set["fridge_door_pivot"]
    p.rotation_euler = (R(sag), 0, -R(105) * open_amt)


def stoop_lights(S, k):
    for ob, e0 in S.extra.get("_stoop_lights", []):
        ob.data.energy = e0 * k
    sun = S.extra.get("stoop_daylight")
    if sun is not None:
        sun.data.energy = 1600.0 * (1 - k) / 0.75 if k < 1 else 0.0


def stoop_day(S):
    stoop_lights(S, 0.25)


def stoop_night(S):
    stoop_lights(S, 1.0)


def apt_state(S, floor=0.0, ceiling=0.0, couch=0.0, fridge_hole=0.0, fridge_door_open=0.0, fridge_sag=0.0,
              window=0.0, wb=True):
    """아파트 세트 상태를 컷마다 명시적으로 맞춘다 (어느 컷을 단독 렌더해도 같게)."""
    X = S.extra
    if floor < 0.5:
        S.show(X["rug_patch"], X["rug_patch_home"])
        for p, (hl, hr) in zip(X["floor_pieces"], X["floor_home"]):
            p.location, p.rotation_euler = hl.copy(), hr.copy()
    else:
        S.hide(X["rug_patch"])
        for p, (hl, hr) in zip(X["floor_pieces"], X["floor_home"]):
            p.location = (hl.x, hl.y, hl.z - 0.45)
        S.show(X["hole_rim"], (HOLE[0], HOLE[1], 0.0))
    if ceiling < 0.5:
        S.show(X["ceil_plug"], X["ceil_plug_home"])
    else:
        S.hide(X["ceil_plug"])
    cush = X["couch_cush"]
    if couch >= 0.5:
        cush.location = (-0.2, 1.05, 0.08)       # 바닥에 떨어진 방석 (소파 앞-오른쪽) — 월드 위치
        cush.rotation_euler = (R(6), R(-8), R(-24))
        S.show(X["couch_hole"], COUCH_HOLE)
    if fridge_hole >= 0.5:
        S.show(X["fridge_hole"], FRIDGE_IN)
    fridge_door(S, fridge_door_open, fridge_sag)
    S.SA.open_window(S.sd, window)
    if wb:
        S.show(X["wb"], (WB[0], WB[1], 0.0), (0, 0, R(24)))
    fl = X.get("front_fill")
    if fl is not None:
        night = S.light_mode == "night"
        fl.data.energy = 60.0 if night else 240.0
        fl.data.color = (0.75, 0.82, 1.0) if night else (1.0, 0.96, 0.9)


def apt_aftermath(S, **kw):
    """1막 이후 아파트: 바닥·천장 구멍, 방석 날아감, 냉장고 바닥 구멍, 냉장고 문 경첩 하나 덜렁."""
    args = dict(floor=1.0, ceiling=1.0, couch=1.0, fridge_hole=1.0, fridge_door_open=0.08, fridge_sag=-6.0, wb=True)
    args.update(kw)
    apt_state(S, **args)


# ================================================================ setup
def _copy_intersect(S, src, cutter, name):
    """src 를 복사해 cutter 와 교집합 → 구멍을 정확히 메우는 조각 (텍스처 좌표 동일)."""
    import bpy
    ob = src.copy()
    ob.data = src.data.copy()
    ob.name = name
    for m in list(ob.modifiers):
        ob.modifiers.remove(m)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new("isect", "BOOLEAN")
    md.operation, md.object = "INTERSECT", cutter
    try:
        md.solver = "EXACT"
    except Exception:
        pass
    return ob


def _bool_cut(ob, cutter):
    md = ob.modifiers.new("cut_" + cutter.name, "BOOLEAN")
    md.operation, md.object = "DIFFERENCE", cutter
    try:
        md.solver = "EXACT"
    except Exception:
        pass
    cutter.hide_render = True
    cutter.hide_viewport = True


def setup(S):
    import bpy
    import animals as A
    import ep2_kit as K
    import props as P
    SA = S.SA
    K.build_all(S)
    M = S.sd["mats"]
    X = S.extra
    rnd = random.Random(21)

    # ---- 시트콤 정면 보조광 (관객석 위 큰 소프트박스)
    d = bpy.data.lights.new("ep2_front_fill", "AREA")
    d.shape = "RECTANGLE"; d.size = 5.0; d.size_y = 1.8; d.energy = 240.0
    o = bpy.data.objects.new("ep2_front_fill", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = (0.0, -3.3, 2.4)
    o.rotation_euler = (Vector((0.0, 1.0, 0.3)) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler()
    o.visible_glossy = False
    X["front_fill"] = o

    # ---- 계단 세트 조명 (낮 범퍼용으로 줄였다가 매 프레임 복구)
    st = X.get("stoop")
    if st:
        lights = [ob for ob in bpy.data.objects if ob.type == "LIGHT" and ob.location.x > 30 and ob.location.x < 60]
        X["_stoop_lights"] = [(ob, ob.data.energy) for ob in lights]
        dl = bpy.data.lights.new("stoop_daylight", "AREA")
        dl.shape = "RECTANGLE"; dl.size = 8.0; dl.size_y = 5.0; dl.energy = 0.0; dl.color = (1.0, 0.95, 0.88)
        do = bpy.data.objects.new("stoop_daylight", dl)
        bpy.context.scene.collection.objects.link(do)
        do.location = (41.5, -7.5, 6.0)
        do.rotation_euler = (Vector((40.0, -0.5, 2.0)) - Vector(do.location)).to_track_quat("-Z", "Y").to_euler()
        X["stoop_daylight"] = do

    # ---- 거실 바닥 구멍 (러그째): 바닥 불리언 + 러그 불리언, 메우는 러그 원판 + 널 조각
    pieces = SA.make_floor_hole(S.sd, (HOLE[0], HOLE[1], 0.0), radius=HOLE_R, seed=4)
    fh = S.sd["floor_hole"]
    rug = S.sd["objects"]["rug"]
    cut = SA._prism("rug_hole_cut", fh["outline"], -0.3, 0.1, [])
    patch = _copy_intersect(S, rug, cut, "rug_patch")
    _bool_cut(rug, cut)
    X["rug_patch"] = patch
    X["rug_patch_home"] = tuple(patch.location)
    K._mov(S, patch)
    X["floor_pieces"] = pieces
    X["floor_home"] = [(p.location.copy(), p.rotation_euler.copy()) for p in pieces]
    # 구멍 테두리: 찢긴 러그 술 + 부서진 널 가시
    rim = K._empty("hole_rim")
    for k in range(16):
        a = 2 * math.pi * k / 16 + rnd.uniform(-0.15, 0.15)
        rr = HOLE_R * (1.18 if abs(math.cos(a)) > 0.5 else 1.02)
        SA.box("hole_splinter", (rnd.uniform(0.04, 0.09), 0.02, 0.012),
               (rr * 1.15 * math.cos(a), rr * math.sin(a), 0.01), M["planks"], 0.002, 1, rim,
               rot=(R(rnd.uniform(-25, 5)), R(rnd.uniform(-20, 20)), a + R(90)))
    X["hole_rim"] = K._park(S, rim)

    # ---- 천장 구멍 (HOLE 바로 위) + 메우는 마개 + 위층 공간 + 석고 조각
    ceil = S.sd["objects"]["ceiling"]
    dome = bpy.data.objects.get("ceiling_dome")      # 천장등이 구멍 바로 옆이라 소파 위로 옮김
    if dome is not None:
        dome.location.x, dome.location.y = -1.0, 1.15
    outline = SA._jagged_hole_outline(CEIL_HOLE[0], CEIL_HOLE[1], 0.3, 0.26, random.Random(8), 22, 0.04)
    ccut = SA._prism("ceil_hole_cut", outline, CEIL_Z - 0.1, CEIL_Z + 0.2, [])
    plug = _copy_intersect(S, ceil, ccut, "ceil_plug")
    _bool_cut(ceil, ccut)
    X["ceil_plug"] = plug
    X["ceil_plug_home"] = tuple(plug.location)
    K._mov(S, plug)
    dark = A.principled("ceil_void", (0.05, 0.035, 0.025), rough=0.9)
    joist = M["walnut"]
    void = K._empty("ceil_void", (CEIL_HOLE[0], CEIL_HOLE[1], CEIL_Z))
    SA.box("ceil_void_top", (1.0, 1.0, 0.02), (0, 0, 0.42), dark, 0, 1, void)
    for sx in (-1, 1):
        SA.box("ceil_void_wall", (0.02, 1.0, 0.42), (sx * 0.5, 0, 0.21), dark, 0, 1, void)
        SA.box("ceil_void_wall", (1.0, 0.02, 0.42), (0, sx * 0.5, 0.21), dark, 0, 1, void)
        SA.box("ceil_joist", (1.0, 0.05, 0.2), (0, sx * 0.36, 0.13), joist, 0.003, 1, void)
    plaster_m = A.principled("plaster_chunk", (0.82, 0.8, 0.76), rough=0.85)
    X["plaster"] = []
    for k in range(9):
        c = SA.box(f"plaster_chunk{k}", (rnd.uniform(0.04, 0.11), rnd.uniform(0.04, 0.1), 0.03),
                   (0, 0, 0), plaster_m, 0.006, 1, rot=(rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3)))
        X["plaster"].append(K._park(S, c))
    X["plaster_seed"] = [(rnd.uniform(-0.25, 0.25), rnd.uniform(-0.2, 0.2), rnd.uniform(0, 0.25), rnd.uniform(3, 9))
                         for _ in range(9)]

    # ---- 소파 오른쪽 방석 (튀는 쿠션) + 좌판 구멍
    cush = bpy.data.objects.get("couch_cush1")
    if cush is not None:
        bpy.context.view_layer.update()
        mw = cush.matrix_world.copy()
        cush.parent = None
        cush.matrix_world = mw
        K._mov(S, cush)
    X["couch_cush"] = cush
    X["couch_cush_home"] = (tuple(cush.location), tuple(cush.rotation_euler))
    blk = A.principled("hole_black_ep2", (0.004, 0.003, 0.003), rough=1.0)
    ch = K._empty("couch_hole")
    A.sphere("couch_hole_disc", 0.2, blk, (0, 0, 0.004), ch, scale=(1.0, 0.75, 0.03))
    for k in range(10):
        a = 2 * math.pi * k / 10
        A.sphere("couch_stuffing", rnd.uniform(0.025, 0.04), A.principled("stuffing", (0.9, 0.88, 0.84), 0.9),
                 (0.21 * math.cos(a), 0.16 * math.sin(a), 0.015), ch, scale=(1, 1, 0.6))
    X["couch_hole"] = K._park(S, ch)
    ct = bpy.data.objects.get("coffee_root")
    if ct is not None:
        K._mov(S, ct)
        X["coffee_root"] = ct

    # ---- 냉장고 바닥 구멍
    fhx = K._empty("fridge_hole")
    A.sphere("fridge_hole_disc", 0.19, blk, (0, 0, 0.002), fhx, scale=(1.0, 1.0, 0.02))
    for k in range(10):
        a = 2 * math.pi * k / 10
        SA.box("fridge_shard", (0.05, 0.02, 0.01), (0.2 * math.cos(a), 0.2 * math.sin(a), 0.006),
               M["fridge_liner"], 0.002, 1, fhx, rot=(R(rnd.uniform(-20, 20)), 0, a + R(90)))
    X["fridge_hole"] = K._park(S, fhx)

    # ---- 화이트보드 (작전 회의): 계단 그림 + 빨간 동그라미
    white = A.principled("wb_white", (0.92, 0.92, 0.9), rough=0.18, coat=0.4)
    alu = P.mat_metal("wb_alu", (0.6, 0.6, 0.62), rough=0.3)
    ink = A.principled("wb_ink", (0.01, 0.01, 0.02), rough=0.4)
    red = A.principled("wb_red", (0.75, 0.02, 0.02), rough=0.4)
    wb = K._empty("wb")
    BW, BH, BZ = 0.7, 0.5, 0.78
    SA.box("wb_board", (BW, 0.02, BH), (0, 0, BZ), white, 0.004, 1, wb)
    for sz, loc in (((BW + 0.03, 0.03, 0.025), (0, 0, BZ + BH / 2)), ((BW + 0.03, 0.03, 0.025), (0, 0, BZ - BH / 2)),
                    ((0.025, 0.03, BH), (-BW / 2, 0, BZ)), ((0.025, 0.03, BH), (BW / 2, 0, BZ))):
        SA.box("wb_frame", sz, loc, alu, 0.004, 1, wb)
    SA.box("wb_tray", (BW * 0.8, 0.06, 0.015), (0, -0.03, BZ - BH / 2 - 0.01), alu, 0.003, 1, wb)
    for sx in (-1, 1):
        SA.cyl("wb_leg", 0.012, BZ, (sx * 0.28, 0.06, BZ / 2), alu, 10, rot=(R(-6), 0, 0), parent=wb)
    # 계단 (지그재그 선)
    x0, z0, st_w, st_h = -0.22, BZ - 0.17, 0.085, 0.06
    for k in range(5):
        SA.box("wb_step_h", (st_w, 0.004, 0.012), (x0 + st_w * (k + 0.5), -0.012, z0 + st_h * k), ink, 0, 1, wb)
        SA.box("wb_step_v", (0.012, 0.004, st_h), (x0 + st_w * (k + 1), -0.012, z0 + st_h * (k + 0.5)), ink, 0, 1, wb)
    A.torus("wb_circle", 0.15, 0.008, red, (-0.0, -0.013, BZ - 0.05), wb, rot=(R(90), 0, 0))
    SA.box("wb_x", (0.1, 0.004, 0.014), (0.22, -0.012, BZ + 0.14), red, 0, 1, wb, rot=(0, R(40), 0))
    SA.box("wb_x", (0.1, 0.004, 0.014), (0.22, -0.012, BZ + 0.14), red, 0, 1, wb, rot=(0, R(-40), 0))
    X["wb"] = K._park(S, wb)

    # ---- 덫 막대기 / 미끼 조약돌 / 씹는 골판지 / 생선 / 밧줄
    wood = M["walnut"]
    stick = K._empty("trap_stick")
    SA.cyl("trap_stick_m", 0.009, 0.4, (0, 0, 0.2), wood, 10, parent=stick)
    X["stick"] = K._park(S, stick)
    X["bait"] = K._park(S, P.pebble(seed=44, size=0.045, shiny=True, name="bait_pebble"))
    X["pay_pebble"] = K._park(S, P.pebble(seed=12, size=0.04, name="pay_pebble"))
    import assets_ep2 as E
    pm = E._pkg_mats()
    lid = K._empty("chew_lid")
    SA.box("chew_lid_m", (0.15, 0.1, 0.005), (0, -0.05, 0), pm["kraft"], 0.001, 1, lid, sag=0.01)
    SA.box("chew_lid_tape", (0.04, 0.1, 0.006), (0.0, -0.05, 0.0005), pm["tape"], 0.0, 1, lid)
    X["lid"] = K._park(S, lid)
    fish = K._empty("ep2_fish")
    fm = P.mat_sardine()
    A.sphere("ep2_fish_body", 0.03, fm, (0, 0, 0), fish, scale=(1, 3.6, 0.75))
    A.cone("ep2_fish_tail", 0.035, 0.002, 0.05, fm, (0, 0.12, 0), fish, rot=(R(-90), 0, 0), scale=(1, 1, 0.25))
    X["fish"] = K._park(S, fish)
    rope_m = A.principled("rope", (0.55, 0.42, 0.25), rough=0.85)
    rope = K._empty("rope_coil")
    for k in range(4):
        A.torus("rope_turn", 0.075 + 0.006 * (k % 2), 0.011, rope_m, (0, 0, 0.022 * k), rope)
    X["rope"] = K._park(S, rope)

    try:
        import ep2_part2 as P2
        if hasattr(P2, "setup2"):
            P2.setup2(S)
    except ImportError:
        pass

    # 매 프레임: 계단 조명 복구
    orig = S.reset

    def reset():
        orig()
        stoop_night(S)
        X["front_fill"].data.energy = 0.0      # apt_state() 가 켠다 (part2 의 밤 컷엔 영향 없게)
    S.reset = reset


# =====================================================================================================
# 콜드 오픈 — 세 번째 (거실, 낮)
# =====================================================================================================
def co_base(S, t, honey=True, box_on_couch=True):
    """콜드오픈 공통: 허니 소파 왼쪽 방석에서 빈 택배 상자 뚜껑 질겅질겅."""
    apt_state(S, wb=False)
    ct = S.extra.get("coffee_root")
    if ct is not None:
        ct.location.x = -0.62          # 콜드오픈: 테이블을 오른쪽으로 치팅 (아델·허니 투샷이 안 가리게)
    h = S.honey
    x, y, z = S.AN["couch_seat_left"]
    if honey:
        HB.sit_at(S, h, HONEY_CO[0], HONEY_CO[1], z - 0.03, R(-22))
        S.expr(h, "deadpan")
        lid = S.extra["lid"]
        S.show(lid, (0.0, -0.13, -0.075), (R(-12), 0, R(8) * math.sin(t * 7)), parent=h.head)
    if box_on_couch:
        S.show(S.extra["box_small"], (-0.82, 1.66, 0.49), (0, 0, R(12)))
    return h


def _speaker(lid):
    return {"e2n002", "e2n004", "e2n006", "e2n008", "e2n011", "e2n015", "e2n016", "e2n028", "e2n032", "e2n036",
            "e2n040", "e2n042"}.__contains__(lid) and "honey" or "other"


def honey_chew_unless_talking(S, t, T):
    for lid, (s, e) in T.items():
        if _speaker(lid) == "honey" and s - 0.05 <= t <= e + 0.05:
            return
    chew(S, S.honey, t, 8.0, 0.45)


def phone_in_flipper(S, a, wave=0.0, t=0.0):
    ph = S.extra["phone"]
    S.show(ph, (-0.01, -0.02, -0.16), (R(15 * wave * math.sin(t * 18)), 0, R(180)), parent=a.flip_l)
    return ph


# ---- c01: 현관 벌컥 → 아델 뛰어듦 / 또 없어! 세 번째야! / …난 아냐. [LAUGH]
C01_L, C01_C, C01_T, C01_E = lay(0.1, ["e2n001", "e2n002", ("laugh", 0.35)])
C01_DUR = C01_E


CO_MASTER = Cam((-1.0, -1.05, 0.8), (-1.95, 0.8, 0.48), 26)          # 현관 + 소파 (관객석 오른쪽)
CO_TWO = Cam((-1.42, -0.42, 0.72), (-1.52, 1.35, 0.5), 30)           # 아델(왼) + 소파 허니(오른)
CO_HONEY = Cam((HONEY_CO[0] - 0.28, HONEY_CO[1] - 0.95, 0.86), (HONEY_CO[0] - 0.03, HONEY_CO[1], 0.74), 42)
CO_ADELE = Cam((A_CO[0] + 0.12, A_CO[1] - 0.95, 0.58), (A_CO[0] + 0.03, A_CO[1], 0.45), 36)


def c01_pose(S, t):
    h = co_base(S, t)
    honey_chew_unless_talking(S, t, C01_T)
    a = S.adele
    door = S.rig_set["door_pivot"]
    o = back(lin(t, 0.0, 0.2), 2.2) * (1 - ease(lin(t, 0.55, 0.75)))      # 벌컥 → 뒤로 쾅 닫힘
    door.rotation_euler.z = R(85) * o + (math.sin(t * 28) * math.exp(-(t - 0.75) * 7) * 0.05 if t > 0.75 else 0)
    HB.adele_walk(S, a, DOOR_OUT, A_CO, 0.0, 1.05, t, rate=3.6, turn_to=cheat_face(A_CO, HONEY_CO, 0.9), flips=False)
    S.expr(a, {"angry": 0.7, "wide": 0.3})
    phone_in_flipper(S, a, 1.0, t)
    HB.adele_flip(a, "l", 75 + 15 * math.sin(t * 16), 70)         # 휴대폰 든 날개(왼) 앞으로 흔들기
    HB.adele_flip(a, "r", 50 + 30 * abs(math.sin(t * 9)), 10)
    if t > 1.0:
        HB.look_at(a, head_pt(h), HB.env(t, 1.0, None))
    # 허니: 문 쪽을 흘끗 → '…난 아냐.' (안 보고)
    s, e = C01_T["e2n002"]
    HB.look_at(h, (A_CO[0], A_CO[1], 0.6), HB.env(t, 0.2, s - 0.1) * 0.8)
    HB.head(h, turn=12, up=-4, amt=HB.env(t, s, None))


def c01_cam(S, t):
    return cam_cuts(t, [(0, CO_MASTER), (0.95, CO_TWO), (C01_T["e2n002"][0] - 0.12, CO_HONEY)])


# ---- c02: 남극산 프리미엄 조약돌! 4달러짜리! / 배송비는. / …89달러. [LAUGH] / 펭귄이 헤엄쳐서 오나 봐. [LAUGH]
C02_L, C02_C, C02_T, C02_E = lay(0.25, ["e2n003", "e2n004", "e2n005", ("laugh", 0.6), "e2n006", ("laugh", 0.35)])
C02_DUR = C02_E


def c02_pose(S, t):
    h = co_base(S, t)
    honey_chew_unless_talking(S, t, C02_T)
    a = S.adele
    S.place(a, A_CO[0], A_CO[1], cheat_face(A_CO, HONEY_CO, 0.9))
    HB.look_at(a, head_pt(h), 1.0)
    HB.look_at(h, head_pt(a), 0.85)
    s3, e3 = C02_T["e2n003"]
    s5, e5 = C02_T["e2n005"]
    s6, e6 = C02_T["e2n006"]
    # 4달러짜리! — 폰을 허니 코앞으로 흔들며 통통
    phone_in_flipper(S, a, HB.env(t, s3, e3), t)
    up = HB.env(t, s3 - 0.1, e3 + 0.1, fade=0.15)
    HB.adele_flip(a, "l", lerp(25, 75, up), lerp(10, 75, up))
    HB.adele_flip(a, "r", 40 + 40 * up * abs(math.sin(t * 8)), 10)
    adele_bounce(S, t, up, 3.2)
    S.expr(a, {"wide": 0.6, "smug": 0.4})
    # …89달러 — 작아짐: 날개 내리고 몸 움츠림, 시선 아래
    small = HB.env(t, s5 - 0.15, None, fade=0.2)
    if small > 0:
        S.expr(a, {"sleepy": 0.5 * small, "neutral": 1 - 0.5 * small})
        a.body.scale = (1, 1, 1 - 0.1 * small)
        HB.head(a, up=-24, turn=-12, amt=small * (1 - HB.env(t, s6 + 0.3, None)))
        HB.adele_flip(a, "l", 8, -10, amt=small)
        HB.adele_flip(a, "r", 8, -10, amt=small)
    # 허니: '배송비는.' 고개만 돌림 / '펭귄이 헤엄쳐서…' 골판지 한 입
    if t > s6 + 0.3:
        S.expr(a, {"angry": 0.8})
        HB.adele_pose_hands_on_hips(a, HB.env(t, s6 + 0.3, None))
    HB.head(h, up=8, amt=HB.env(t, s6, e6))


def c02_cam(S, t):
    a_single, h_single, two = CO_ADELE, CO_HONEY, CO_TWO
    return cam_cuts(t, [(0, two), (C02_T["e2n004"][0] - 0.1, h_single), (C02_T["e2n005"][0] - 0.1, a_single),
                        (C02_T["e2n006"][0] - 0.1, two)])


# ---- c03: 덫이야! / 미끼가 돌이야? / 돌 보고 참는 놈은 없어! / …어? 그거 내 돌이야? (뒤뚱 → 상자 툭)
#            / 참는 놈 없네. / (상자 속) …잡았다. [BIG LAUGH] + 테마 스팅
_C03_SPEC = ["e2n007", "e2n008", "e2n009", ("e2n010", 0.1)]
_l, _c, _T, _e = lay(0.25, _C03_SPEC)
C03_WALK = (_T["e2n010"][0] - 0.05, _T["e2n010"][1] - 0.05)     # 홀려서 상자 밑으로
C03_GRAB = C03_WALK[1] + 0.1
C03_DROP = C03_GRAB + 0.2                                       # 막대기 쓰러지고 상자 툭
C03_L, C03_C, C03_T, C03_E = lay(0.25, _C03_SPEC + [("e2n011", C03_DROP + 0.2 - _e), "e2n012", ("big_laugh", 0.35)])
C03_DUR = C03_E
BOX_S = 1.1     # 깨지기 쉬움 상자 (아델 덮개) 스케일


def trap_box(S, t, drop_t=None):
    """막대기로 받친 상자: 오른쪽(+X, 아델이 오는 쪽)이 들린 채 막대기로 받침. drop_t 이후 툭 덮음.
    상자 원점 = 바닥 중심, 앞(-Y)에 눈구멍."""
    import mathutils
    X = S.extra
    bx = X["box_fragile"]
    W_, D_, H_ = X["box_fragile_dims"]
    turn = R(38)
    lift = R(34)
    if drop_t is not None and t >= drop_t:
        x = lin(t, drop_t, drop_t + 0.12)
        lift = R(34) * (1 - x * x)
        if t > drop_t + 0.12:
            lift = -R(2.5) * math.sin((t - drop_t - 0.12) * 40) * math.exp(-(t - drop_t - 0.12) * 12)
    rot = mathutils.Euler((0, -lift, turn)).to_matrix()
    Rz = mathutils.Euler((0, 0, turn)).to_matrix()
    edge = Vector((-W_ * BOX_S / 2, 0, 0))                 # 왼쪽 아래 모서리 = 경첩
    piv = Vector((TRAP[0], TRAP[1], 0)) + Rz @ edge
    loc = piv - rot @ edge
    S.show(bx, tuple(loc), (0, -lift, turn), scale=BOX_S)
    st = X["stick"]
    tip = piv + rot @ Vector((W_ * BOX_S * 0.97, 0, 0))   # 들린 오른쪽 아래 모서리
    if drop_t is None or t < drop_t:
        foot = Vector((tip.x + 0.04, tip.y - 0.02, 0))
        d = tip - foot
        S.show(st, tuple(foot), tuple(d.to_track_quat("Z", "Y").to_euler()), scale=(1, 1, d.length / 0.4))
    else:
        fall = ease(lin(t, drop_t - 0.05, drop_t + 0.2))
        S.show(st, (tip.x + 0.06, tip.y - 0.04, 0.01), (0, R(90) * fall, turn + R(30)))
    return bx, tip


def c03_pose(S, t):
    h = co_base(S, t)
    honey_chew_unless_talking(S, t, C03_T)
    a = S.adele
    X = S.extra
    bx, front = trap_box(S, t, C03_DROP)
    bait_pos = (TRAP[0] + 0.02, TRAP[1] - 0.02, 0.02)
    s7, e7 = C03_T["e2n007"]
    s9, e9 = C03_T["e2n009"]
    s10, e10 = C03_T["e2n010"]
    s11, e11 = C03_T["e2n011"]
    s12, e12 = C03_T["e2n012"]
    HB.look_at(h, (A_CO[0], A_CO[1], 0.5), 0.6)
    if t < C03_GRAB:
        S.show(X["bait"], bait_pos)
    if t < C03_DROP + 0.12:
        # 아델: 마크 → (홀림) 상자 밑으로 뒤뚱
        under = (TRAP[0] + 0.03, TRAP[1] + 0.02)
        turn0 = cheat_face(A_CO, HONEY_CO, 0.9)
        if t < C03_WALK[0]:
            S.place(a, A_CO[0], A_CO[1], HB._alerp(turn0, face_dir(0.1, -1), ease(lin(t, s7, s7 + 0.3)) * (1 - ease(lin(t, e7, e7 + 0.3)))))
            # 덫이야! 날개로 덫 가리킴 → 돌 보고 참는 놈 없어! 가슴 펴고
            HB.adele_pose_point(a, "l", (TRAP[0], TRAP[1], 0.2), HB.env(t, s7 + 0.1, e7, fade=0.15), look=False)
            HB.look_at(a, head_pt(h), 1 - HB.env(t, s7 + 0.1, e7))
            HB.look_at(a, (TRAP[0], TRAP[1], 0.1), HB.env(t, s7 + 0.1, e7))
            HB.adele_pose_hands_on_hips(a, HB.env(t, s9, None))
            S.expr(a, {"smug": 1.0} if t > s9 else {"angry": 0.5, "wide": 0.5})
            # 돌 보고 참는 놈은… → 시선이 미끼로 꽂힘
            HB.look_at(a, bait_pos, HB.env(t, e9 - 0.25, None, fade=0.15))
        else:
            HB.adele_walk(S, a, A_CO, under, C03_WALK[0], C03_WALK[1], t, rate=3.2, turn_to=face_dir(-0.4, -1))
            HB.look_at(a, bait_pos, 1.0)
            S.expr(a, {"wide": 1.0})
            HB.adele_flip(a, "l", 30, 40)
            HB.adele_flip(a, "r", 30, 40)
            if t > C03_WALK[1] - 0.1:
                stoop = HB.env(t, C03_WALK[1] - 0.1, None, fade=0.15)
                a._tilt = R(38) * stoop
            if t > C03_GRAB:
                S.show(X["bait"], (0, -0.1, -0.01), parent=a.head)
    else:
        # 상자 속: 눈만
        import ep2_kit as K
        blink = 1.0 if (t - C03_DROP) % 1.7 < 0.1 else 0.0
        look = (0.0, 0.0)
        if s11 - 0.2 < t < e11:
            look = (0.006, 0.0)        # 허니 쪽 흘끗
        K.fragile_eyes(S, 1.0, blink, look=look, wide=1.0 + 0.15 * HB.env(t, s12, e12))
        # 상자가 뿌듯하게 들썩
        bx.location.z += 0.012 * abs(math.sin((t - s12) * 14)) * (s12 < t < e12)
    if C03_DROP < t:
        S.talk_override(a, 0.0)
    # 허니: '참는 놈 없네.' — 골판지 한 입 더 (고개 숙여 뜯기)
    HB.head(h, up=10, turn=-6, amt=HB.env(t, s11 - 0.3, s11 + 0.1, fade=0.15))


def c03_cam(S, t):
    wide = Cam((-1.5, -0.8, 0.66), (-2.0, 0.8, 0.44), 27)
    box = Cam((TRAP[0] + 0.8, TRAP[1] - 1.0, 0.5), (TRAP[0] + 0.1, TRAP[1] + 0.05, 0.33), 32)
    h_single = CO_HONEY
    return cam_cuts(t, [(0, wide), (C03_T["e2n008"][0] - 0.1, h_single), (C03_T["e2n009"][0] - 0.1, wide),
                        (C03_WALK[0] + 0.1, box), (C03_T["e2n011"][0] - 0.05, h_single),
                        (C03_T["e2n012"][0] - 0.1, box)])


# =====================================================================================================
# 범퍼 ① — 브라운스톤 외경 (낮): 계단 위 택배 툭 / 택배요~ 문 앞에 둘게요~
# =====================================================================================================
C05_L, C05_C, C05_T, C05_E = lay(0.15, ["e2n013"])
C05_DUR = round(C05_E + 0.12, 2)


def c05_pose(S, t):
    stoop_day(S)
    sd = S.extra["stoop"]
    pk = sd["rig"]["packages"][0]
    lx, ly, lz = sd["anchors"]["landing"]
    drop = 1.15
    z = lz + (0.0 if t > drop else 0.9 * (1 - ease(lin(t, 0.5, drop))) ** 2) if t > 0.5 else None
    if z is not None:
        S.show(pk, (lx + 0.45, ly - 0.05, z + 0.015 * math.sin((t - drop) * 30) * math.exp(-(t - drop) * 9) * (t > drop)),
               (0, 0, R(8)))


def c05_cam(S, t):
    sd = S.extra["stoop"]
    loc, tgt, lens = sd["cams"]["stoop_wide"]
    x = ease(lin(t, 0, C05_DUR))
    return Cam((loc[0], loc[1] + 0.9 * x, loc[2]), (tgt[0] + 0.2, tgt[1], tgt[2] - 0.1), lens)


# =====================================================================================================
# 1막 — 도둑 잡이 특가 (거실, 오후)
# =====================================================================================================
H_LIE_TURN = face_dir(0.75, -1.0)       # 바닥에 앉은 허니: 아델(오른쪽) + 카메라 쪽 3/4


def act1_base(S, t, floor=0.0, window=0.0, honey=True, paw=0.0):
    apt_state(S, floor=floor, window=window)
    if honey:
        honey_floor(S, HONEY_LIE[0], HONEY_LIE[1], H_LIE_TURN, paw=paw)
        S.expr(S.honey, "deadpan")


H_FLOOR_CAM = Cam((HONEY_LIE[0] + 0.3, HONEY_LIE[1] - 0.95, 0.5), (HONEY_LIE[0] + 0.02, HONEY_LIE[1], 0.3), 36)


def helmet(S, a):
    """덫 상자를 투구처럼 (작은 상자를 머리에)."""
    S.show(S.extra["box_small"], (0, 0.0, 0.075), (R(-6), 0, 0), parent=a.head, scale=0.33)


# ---- c06: 작전 회의! 계단을 지킨다! (화이트보드 탁) / 밑에서 지켜. / (앞발톱 척) 파면 돼. [LAUGH]
C06_L, C06_C, C06_T, C06_E = lay(0.15, ["e2n014", "e2n015", ("e2n016", 0.1), ("laugh", 0.35)])
C06_DUR = C06_E


def c06_pose(S, t):
    s16, e16 = C06_T["e2n016"]
    act1_base(S, t, paw=HB.env(t, s16 - 0.05, None, fade=0.1))
    a, h = S.adele, S.honey
    S.place(a, A_WB[0], A_WB[1], cheat_face(A_WB, HONEY_LIE, 0.6))
    helmet(S, a)
    s14, e14 = C06_T["e2n014"]
    s15, e15 = C06_T["e2n015"]
    # '작전 회의!' 화이트보드 탁 (오른날개) → '계단을 지킨다!' 동그라미 가리킴
    slap = HB.env(t, s14 + 0.05, s14 + 0.45, fade=0.1)
    HB.adele_flip(a, "r", 120, 10, amt=slap)
    S.place(a, A_WB[0], A_WB[1], lerp(cheat_face(A_WB, HONEY_LIE, 0.6), face_dir(1, -0.3), slap))
    HB.adele_pose_point(a, "r", (WB[0] - 0.05, WB[1], 0.72), HB.env(t, s14 + 0.6, e14 + 0.1), look=True)
    S.expr(a, {"angry": 0.4, "wide": 0.6})
    if t > e14 + 0.1:
        HB.look_at(a, head_pt(h), 1.0)
        HB.adele_pose_hands_on_hips(a, HB.env(t, e14 + 0.1, None))
    if t > e16:
        S.expr(a, {"deadpan": 0.8, "angry": 0.2})
    HB.look_at(h, head_pt(a), HB.env(t, s15 - 0.2, None) * 0.7)


def c06_cam(S, t):
    master = two_cam(HONEY_LIE, (A_WB[0] + 0.25, A_WB[1]), z=0.34, pad=0.4, lens=30, h=0.42, tz=0.6)
    honey = H_FLOOR_CAM
    return cam_cuts(t, [(0, master), (C06_T["e2n015"][0] - 0.1, honey)])


# ---- c07: (창문 드르륵) 하이! 래리 마트, 도둑 잡이 특가! [APPLAUSE][WHOO] / 제4조! 래리는 노크할 것!
#            / 노크하면 박수를 못 받잖아. [LAUGH]
C07_L, C07_C, C07_T, C07_E = lay(0.25, ["e2n017", ("applause", 0.05, 2.6), ("whoo", 0.65), "e2n018", "e2n019",
                                       ("laugh", 0.35)])
C07_DUR = C07_E
C07_POP = (0.0, 0.3)


def larry_bag(S, L):
    S.show(S.extra["trash_bag"], (0.06, 0.12, -0.05), (R(10), R(-30), 0), parent=L.hips if hasattr(L, "hips") else L.root,
           scale=0.7)


def c07_pose(S, t):
    act1_base(S, t, window=min(1.0, back(lin(t, 0.0, 0.25))))
    a, h = S.adele, S.honey
    pop = back(lin(t, *C07_POP), 2.0)
    L = larry_sill(S, pop)
    larry_bag(S, L)
    s17, e17 = C07_T["e2n017"]
    s18, e18 = C07_T["e2n018"]
    s19, e19 = C07_T["e2n019"]
    hi = back(lin(t, s17, s17 + 0.3)) * (1 - ease(lin(t, e17 + 0.5, e17 + 0.9)))
    larry_arms(S, up=100 * hi, spread=55 * hi)               # 짜잔! 박수 받는 포즈
    bow = HB.env(t, e17, e17 + 0.7, fade=0.2)
    L.root.rotation_euler.x += R(18) * bow                   # 박수에 인사
    sh = math.sin(math.pi * lin(t, s19, s19 + 0.9))
    if s19 < t < s19 + 0.9:
        larry_arms(S, up=35 * sh, spread=40 * sh)
    # 아델: 홱 돌아봄 → 창으로 쿵쿵 → 날개 삿대질
    HB.adele_walk(S, a, A_WB, A_WIN, s18 - 0.25, s18 + 0.6, t, rate=3.6, turn_to=cheat_face(A_WIN, LARRY_HEAD, 0.5),
                  turn_from=cheat_face(A_WB, LARRY_HEAD, 1.2))
    helmet(S, a)
    HB.look_at(a, LARRY_HEAD, HB.env(t, 0.15, None, fade=0.1))
    if t < s18 - 0.25:
        S.expr(a, "shock")
        HB.adele_pose_flail(a, t, HB.env(t, 0.1, s18 - 0.3, fade=0.1) * 0.6)
    else:
        S.expr(a, {"angry": 1.0})
        HB.adele_pose_point(a, "l", LARRY_HEAD, HB.env(t, s18 + 0.4, e18 + 0.1, fade=0.12), look=False)
        HB.adele_pose_hands_on_hips(a, HB.env(t, e18 + 0.1, None))
    HB.look_at(h, LARRY_HEAD, HB.env(t, 0.3, None) * 0.6)


WIN_TWO = Cam((0.66, 0.7, 0.8), (0.82, 2.15, 0.74), 31)              # 창(래리) + 왼쪽 아델 투샷
WIN_ADELE = Cam((1.05, 1.0, 0.62), (A_WIN[0], A_WIN[1], 0.5), 36)        # 아델 싱글 (오른쪽 앞에서)
WIN_LARRY = Cam((0.6, 1.25, 0.98), (1.13, 2.4, 1.0), 36)                 # 래리 싱글 (왼쪽 앞에서)


def c07_cam(S, t):
    wide = Cam((0.22, -0.85, 0.85), (0.72, 1.8, 0.75), 26)
    a_cam, larry = WIN_ADELE, WIN_LARRY
    return cam_cuts(t, [(0, wide), (C07_T["e2n018"][0] + 0.25, a_cam), (C07_T["e2n019"][0] - 0.1, larry)])


# ---- c08: 카메라! 밧줄! 미끼 상자! / 흥정 핑퐁 (얼마!~거래!) / 협상 잘한다. [LAUGH]
#            / (돌 깨물다 멈칫) …이거 내가 너한테 판 돌인데. / 그러니까 정품이지. [LAUGH]
_PP = 0.08
C08_L, C08_C, C08_T, C08_E = lay(0.25, ["e2n020", ("e2n021", 0.15), ("e2n022", _PP), ("e2n023", _PP), ("e2n024", _PP),
                                        ("e2n025", _PP), ("e2n026", _PP), ("e2n027", _PP), ("e2n028", 0.15),
                                        ("laugh", 0.6), "e2n029", "e2n030", ("laugh", 0.35)])
C08_DUR = C08_E


def c08_pose(S, t):
    act1_base(S, t, window=1.0)
    a, h = S.adele, S.honey
    X = S.extra
    L = larry_sill(S, 1.0)
    T = C08_T
    s20, e20 = T["e2n020"]
    # 카메라! 밧줄! 미끼 상자! — 하나씩 꺼내 들어 보임 (오른손)
    items = [(X["doorbell"], (0, -0.02, 0.03), (R(80), 0, R(180)), 1.2),
             (X["rope"], (0, -0.04, 0.0), (R(80), 0, 0), 0.8),
             (S.extra["stoop"]["rig"]["packages"][1], (0, -0.03, -0.05), (R(90), 0, 0), 0.42)]
    k = int(min(3, max(0, (t - s20) / (D("e2n020") / 3))))
    if t > e20 + 0.25:
        k = 3
    floor_spots = [((0.78, 2.05, 0.0), (R(-90), 0, R(30))), ((0.92, 2.1, 0.0), (0, 0, 0)), ((1.62, 2.12, 0.0), (0, 0, R(-15)))]
    if s20 - 0.1 < t:
        if k < 3:
            it, loc, rot, sc = items[k]
            S.show(it, loc, rot, parent=L.hand_r, scale=sc)
            larry_arms(S, up=55 + 15 * math.sin((t - s20) * 9.5), spread=45, side="r")
        for j in range(k):     # 이미 꺼낸 것들은 창 밑 바닥에 툭
            it2 = items[j][0]
            S.show(it2, floor_spots[j][0], floor_spots[j][1], scale=items[j][3] if j < 2 else 0.6)
    # 핑퐁: 아델 매번 이겼다는 얼굴(통통), 래리는 점점 차분
    ad = ["e2n021", "e2n023", "e2n025", "e2n027"]
    la = ["e2n022", "e2n024", "e2n026"]
    S.place(a, A_WIN[0], A_WIN[1], cheat_face(A_WIN, LARRY_HEAD, 0.5))
    helmet(S, a)
    HB.look_at(a, LARRY_HEAD, 1.0)
    S.expr(a, {"angry": 0.7, "smug": 0.3})
    for lid in ad:
        s, e = T[lid]
        k_ = HB.env(t, s - 0.05, e + 0.05, fade=0.08)
        a._lift += hop(t, s - 0.05, 0.3, 0.05)
        HB.adele_flip(a, "r", 100, 30, amt=k_)
        if k_ > 0:
            S.expr(a, {"smug": 0.8, "angry": 0.2})
    s27, e27 = T["e2n027"]
    adele_flap(S, t, s27 - 0.05, e27 + 0.15, hz=6, amp=50, base=40)        # 거래! 날개 탁
    for lid in la:
        s, e = T[lid]
        L.neck.rotation_euler.z += R(-8) * HB.env(t, s, e, fade=0.08)
    # …이거 내가 너한테 판 돌인데 — 돌 깨물다 멈칫
    s29, e29 = T["e2n029"]
    s30, e30 = T["e2n030"]
    bite = HB.env(t, s29 - 0.7, e29 + 0.2, fade=0.2)
    if bite > 0:
        larry_arms(S, up=65 * bite, spread=25 * bite, side="l")
        mw = HB.world_matrix(L.head)
        mouth = mw @ Vector((0.0, -0.11, -0.03))
        S.show(X["pay_pebble"], tuple(mouth))
        if t < s29:
            S.talk_override(L, 0.2 + 0.5 * (int(t * 12) % 2))
        L.neck.rotation_euler.z += R(-18) * ease(lin(t, s29 - 0.15, s29))
    # 그러니까 정품이지 — 아델 당당
    HB.adele_pose_hands_on_hips(a, HB.env(t, s30 - 0.1, None))
    if t > s30 - 0.1:
        S.expr(a, {"smug": 1.0})
        HB.head(a, up=12, turn=-12, amt=HB.env(t, s30, None))
    # 허니: 엎드려서 (협상 잘한다.)
    HB.look_at(h, (A_WIN[0], A_WIN[1], 0.5), 0.5)


def c08_cam(S, t):
    T = C08_T
    larry, two, a_cam = WIN_LARRY, WIN_TWO, WIN_ADELE
    honey = H_FLOOR_CAM
    larry_cu = Cam((0.78, 1.7, 1.02), (1.14, 2.4, 1.0), 40)
    return cam_cuts(t, [(0, larry), (T["e2n021"][0] - 0.08, two), (T["e2n028"][0] - 0.08, honey),
                        (T["e2n029"][0] - 0.8, larry_cu), (T["e2n030"][0] - 0.08, a_cam)])


# ---- c09: (콰직! 러그째 사라짐) 허니! 바닥에 구멍 내지 마! / (펑! 방석) …계단 아니네. / 내 소파! / 내가 판 소파지. [LAUGH]
C09_FALL = 0.0
C09_L0 = lay(0.15, ["e2n031"])
C09_POP = C09_L0[3] + 0.05
C09_L, C09_C, C09_T, C09_E = lay(0.15, ["e2n031", ("e2n032", C09_POP + 0.25 - C09_L0[3]), "e2n033", "e2n034",
                                        ("laugh", 0.35)])
C09_DUR = C09_E


def floor_break(S, t, t0):
    """러그째 바닥이 꺼짐: 러그 원판·널 조각이 허니와 같이 아래로 + 흙먼지."""
    X = S.extra
    if t < t0:
        apt_state(S, window=1.0)
        return 0.0
    x = lin(t, t0, t0 + 0.35)
    dz = 0.6 * x * x
    S.show(X["rug_patch"], (X["rug_patch_home"][0], X["rug_patch_home"][1], X["rug_patch_home"][2] - dz))
    for p, (hl, hr) in zip(X["floor_pieces"], X["floor_home"]):
        p.location = (hl.x, hl.y, hl.z - dz * 1.1)
        p.rotation_euler = (hr.x + 2 * x * (hl.x - HOLE[0]), hr.y, hr.z)
    S.show(X["hole_rim"], (HOLE[0], HOLE[1], 0.0))
    import ep2_kit as K
    K.dust(S, (HOLE[0], HOLE[1], 0.0), lin(t, t0 + 0.05, t0 + 1.4), spread=0.45)
    return dz


def c09_pose(S, t):
    a, h, L = S.adele, S.honey, S.larry
    apt_state(S, floor=1.0 if t > C09_FALL + 0.4 else 0.0, window=1.0)
    dz = floor_break(S, t, C09_FALL)
    if t < C09_FALL + 0.4:
        honey_floor(S, HONEY_LIE[0], HONEY_LIE[1], H_LIE_TURN, drop=dz * 1.3)
        S.expr(h, "deadpan")
    larry_sill(S, 1.0)
    s31, e31 = C09_T["e2n031"]
    s32, e32 = C09_T["e2n032"]
    s33, e33 = C09_T["e2n033"]
    s34, e34 = C09_T["e2n034"]
    # 아델: 구멍으로 홱 → 고함
    S.place(a, A_WIN[0], A_WIN[1], lerp(cheat_face(A_WIN, LARRY_HEAD, 0.5), cheat_face(A_WIN, HOLE, 0.4),
                                        back(lin(t, 0.05, 0.3))))
    helmet(S, a)
    S.expr(a, {"angry": 1.0})
    HB.look_at(a, (HOLE[0], HOLE[1], 0.0), HB.env(t, 0.05, C09_POP, fade=0.1))
    HB.adele_pose_point(a, "r", (HOLE[0], HOLE[1], 0.0), HB.env(t, s31 + 0.2, e31, fade=0.12), look=False)
    # 방석 펑 → 허니 머리 쑥 (소파 가운데)
    cush = S.extra["couch_cush"]
    ch, cr = S.extra["couch_cush_home"]
    if t >= C09_POP:
        u = t - C09_POP
        if u < 0.55:
            cush.location = (ch[0] + 0.6 * u, ch[1] - 1.2 * u, ch[2] + 3.2 * u - 4.9 * u * u)
            cush.rotation_euler = (cr[0] + 6 * u, cr[1] + 3 * u, cr[2] + 2 * u)
        else:
            apt_state(S, floor=1.0, couch=1.0, window=1.0)
        S.show(S.extra["couch_hole"], COUCH_HOLE)
        rise = back(lin(t, C09_POP + 0.05, C09_POP + 0.3), 2.0)
        look_l = HB.env(t, C09_POP + 0.4, s32 + 0.3) * (1 - HB.env(t, s32 + 0.3, None))
        honey_crown(S, COUCH_HOLE[0], COUCH_HOLE[1], face_dir(0.3 * math.sin((t - C09_POP) * 3), -1),
                    lerp(0.2, 0.66, rise))
        HB.head(h, turn=40 * math.sin((t - C09_POP - 0.3) * 4.5) * HB.env(t, C09_POP + 0.3, s32 - 0.05), amt=1)
        S.expr(h, "deadpan")
        HB.look_at(a, head_pt(h), HB.env(t, C09_POP + 0.1, None, fade=0.1))
        if t > s33 - 0.1:
            HB.adele_pose_flail(a, t, HB.env(t, s33 - 0.1, e33 + 0.2, fade=0.1))
            S.expr(a, {"shock": 0.6, "angry": 0.4})
    L = S.larry
    sh = math.sin(math.pi * lin(t, s34, s34 + 1.0))
    if s34 < t < s34 + 1.0:
        larry_arms(S, up=30 * sh, spread=35 * sh)
    HB.look_at(h, head_pt(a) if t > s33 else (0, -2, 0.6), 0.0)


def c09_cam(S, t):
    hole = Cam((0.45, -1.2, 0.85), (0.3, 1.1, 0.35), 26)
    couch = Cam((COUCH_HOLE[0] + 0.25, COUCH_HOLE[1] - 1.2, 0.75), (COUCH_HOLE[0], COUCH_HOLE[1], 0.55), 38)
    a_cam, larry = WIN_ADELE, WIN_LARRY
    return cam_cuts(t, [(0, hole), (C09_POP - 0.02, couch), (C09_T["e2n033"][0] - 0.08, a_cam),
                        (C09_T["e2n034"][0] - 0.08, larry)])


# ---- c10: (냉장고 문 벌컥, 생선 문 허니) 제2조! 냉장고 위칸은 내 생선! / 밑에서 왔으니까 아래칸. [LAUGH]
C10_L, C10_C, C10_T, C10_E = lay(0.25, ["e2n035", "e2n036", ("laugh", 0.35)])
C10_DUR = C10_E
A_FR0 = (0.8, -0.15)
A_FR = (1.28, -0.62)


def c10_pose(S, t):
    a, h = S.adele, S.honey
    s35, e35 = C10_T["e2n035"]
    s36, e36 = C10_T["e2n036"]
    dive = e36 + 0.15
    opened = back(lin(t, 0.0, 0.2), 1.6)
    sag = -6.0 * ease(lin(t, dive, dive + 0.3)) + 2.0 * math.sin(t * 9) * math.exp(-max(0, t - dive) * 3) * (t > dive)
    apt_state(S, floor=1.0, couch=1.0, fridge_hole=1.0, fridge_door_open=lerp(1.0, 0.92, ease(lin(t, dive, dive + 0.3))) * opened,
              fridge_sag=sag, window=1.0)
    # 허니: 냉장고 바닥 구멍에서 상반신, 생선 물고 우물우물 → 쏙
    crown = 0.47 - 0.55 * ease(lin(t, dive, dive + 0.25))   # 머리 전체가 유리 선반 아래
    honey_crown(S, FRIDGE_IN[0] - 0.02, FRIDGE_IN[1], face_dir(-1.0, -0.6), crown)
    HB.look_at(h, (A_FR[0], A_FR[1], 0.55), 0.7)
    S.expr(h, "deadpan")
    S.show(S.extra["fish"], (0.0, -0.16, -0.07), (0, 0, R(80)), parent=h.head)
    if not (s36 - 0.05 < t < e36):
        chew(S, h, t, 7.0, 0.35)
    # 아델: 쿵쿵 달려와서 생선 사수
    HB.adele_walk(S, a, A_FR0, A_FR, -0.2, s35 + 0.4, t, rate=3.8, turn_to=cheat_face(A_FR, (FRIDGE_IN[0], FRIDGE_IN[1]), 0.7))
    S.expr(a, {"angry": 1.0})
    HB.look_at(a, head_pt(h), HB.env(t, 0.2, None))
    HB.adele_pose_point(a, "r", (FRIDGE_X + 0.3, -0.92, 0.95), HB.env(t, s35 + 0.45, e35, fade=0.12), look=False)
    if t > e35:
        HB.adele_pose_hands_on_hips(a, HB.env(t, e35, None))
    if t > dive:
        S.expr(a, {"angry": 0.5, "shock": 0.5})


def c10_cam(S, t):
    two = Cam((0.45, -1.95, 0.75), (1.48, -0.8, 0.5), 28)
    fr = Cam((1.15, -1.55, 0.6), (2.05, -0.9, 0.4), 36)
    return cam_cuts(t, [(0, two), (C10_T["e2n036"][0] - 0.1, fr), (C10_T["e2n036"][1] + 0.1, two)])


# ---- c11: (날개 꼬고) 이제 어디서 나와도 안 놀라! / (쿵! 석고, 천장에 대롱 뒷다리) Hey! 소음! [WHOO]
#            / …그리고 내 욕조에 오소리! [BIG LAUGH] / 위로 팠네. / 놀랐어! 지금 놀랐어! / 상관없어. / 나는 상관있어! [LAUGH]
_c11a = lay(0.25, ["e2n037"])
C11_BOOM = _c11a[3] + 0.05
C11_L, C11_C, C11_T, C11_E = lay(0.25, ["e2n037", ("e2n038", 0.3), ("whoo", 0.4), "e2n039", ("big_laugh", 0.75),
                                        "e2n040", "e2n041", "e2n042", "e2n043", ("laugh", 0.25)])
C11_DUR = C11_E
A_C = (0.38, 0.12)          # 아델: 구멍 앞 (천장 아래)
L_C = (0.72, 0.95)          # 래리 (창에서 내려와 섬)


def plaster_fall(S, t, t0):
    X = S.extra
    for p, (dx, dy, dl, spin) in zip(X["plaster"], X["plaster_seed"]):
        u = t - t0 - dl * 0.4
        if u < 0:
            continue
        z = CEIL_Z - 0.03 - 4.9 * u * u
        if z < 0.015:
            z = 0.015
        S.show(p, (CEIL_HOLE[0] + dx * (1 + u), CEIL_HOLE[1] + dy * (1 + u), z), (spin * min(u, 0.7), spin * 0.5 * min(u, 0.7), 0))


def honey_ceiling(S, t, kick=True):
    """천장 구멍에 대롱대롱: 엉덩이가 천장 위, 뒷다리·꼬리만 아래로."""
    h = S.honey
    S.place(h, CEIL_HOLE[0], CEIL_HOLE[1], face_dir(0.2, -1), CEIL_Z - 0.33)
    if kick:
        k = math.sin(t * 2 * math.pi * 2.2)
        h.leg_l.rotation_euler.x = R(25) * k
        h.leg_r.rotation_euler.x = -R(25) * k
        h.knee_l.rotation_euler.x = R(30 + 25 * max(0, k))
        h.knee_r.rotation_euler.x = R(30 + 25 * max(0, -k))
    h.root.location.z += 0.02 * math.sin(t * 5)
    HB.arm(h, "l", fwd=170, out=10, bend=10)
    HB.arm(h, "r", fwd=170, out=10, bend=10)


def c11_pose(S, t):
    a, h = S.adele, S.honey
    boom = C11_BOOM
    apt_state(S, floor=1.0, couch=1.0, fridge_hole=1.0, fridge_door_open=0.08, fridge_sag=-6, ceiling=1.0 if t > boom else 0.0,
              window=1.0)
    T = C11_T
    s37, e37 = T["e2n037"]
    s40, e40 = T["e2n040"]
    s41, e41 = T["e2n041"]
    s42, e42 = T["e2n042"]
    s43, e43 = T["e2n043"]
    if t > boom:
        plaster_fall(S, t, boom)
        honey_ceiling(S, t)
        if s40 - 0.05 < t < e40 or s42 - 0.05 < t < e42:
            h.root.location.z += 0.015 * math.sin(t * 30)
    # 아델: 날개 꼬고 의기양양 → 석고에 얼음 → (놀랐어!) 깃털 두 배로 부풀어
    S.place(a, A_C[0], A_C[1], cheat_face(A_C, (HOLE[0], HOLE[1] + 0.3), 1.6))
    helmet(S, a)
    S.expr(a, {"smug": 1.0})
    HB.adele_pose_arms_crossed(a, 1 - HB.env(t, s41 - 0.15, None, fade=0.1))
    HB.head(a, up=14, turn=-20, amt=1 - HB.env(t, boom, None, fade=0.1))
    if t > boom:
        up_look = (CEIL_HOLE[0], CEIL_HOLE[1], CEIL_Z)
        HB.look_at(a, up_look, HB.env(t, boom + 0.05, None, fade=0.1), max_turn=90)
        S.expr(a, {"deadpan": 0.6, "shock": 0.4})
        a._lift += 0.05 * hop(t, boom, 0.25, 1.0)
    if t > s41 - 0.15:
        puff = back(lin(t, s41 - 0.15, s41 + 0.15))
        adele_puff(S, puff, 0.02 * math.sin(t * 40) * (t < e41))
        HB.adele_pose_flail(a, t, HB.env(t, s41 - 0.1, e41, fade=0.1))
        S.expr(a, {"shock": 1.0})
        HB.look_at(a, CEIL_HOLE, 1 - HB.env(t, s41, e41 - 0.2))
    if t > e41 + 0.1:
        S.expr(a, {"angry": 0.8, "shock": 0.2})
        HB.look_at(a, CEIL_HOLE, 1.0, max_turn=90)
    # 래리: 창에서 내려와 섬 (사르코 소리에 위를 봄)
    L = larry_up(S, L_C[0], L_C[1], cheat_face(L_C, A_C, 0.8))
    larry_bag(S, L)
    L.neck.rotation_euler.x += R(-28) * HB.env(t, boom + 0.15, None)


C11_LOW = Cam((0.3, -2.0, 0.3), (0.0, 0.5, 1.6), 20)


def c11_cam(S, t):
    T = C11_T
    adele = Cam((A_C[0] + 0.15, A_C[1] - 1.05, 0.42), (A_C[0] - 0.05, A_C[1], 0.5), 34)
    low = C11_LOW                                                          # 로우앵글 와이드 (천장 + 아델)
    ceil = Cam((0.28, -0.6, 1.0), (CEIL_HOLE[0], CEIL_HOLE[1], 2.72), 36)  # 천장 구멍 다리
    return cam_cuts(t, [(0, adele), (C11_BOOM - 0.05, low), (T["e2n039"][0] - 0.1, ceil), (T["e2n040"][0] - 0.1, low),
                        (T["e2n041"][0] - 0.1, adele), (T["e2n042"][0] - 0.08, ceil), (T["e2n043"][0] - 0.08, low)])


# ---- c12: (허니가 천장에서 쑥 빠져 수직으로 통과 → 러그 구멍으로) …엘리베이터네. [BIG LAUGH]
C12_DROP = (0.2, 0.62)
C12_L, C12_C, C12_T, C12_E = lay(0.64, ["e2n044", ("big_laugh", 0.55)])
C12_DUR = C12_E


def c12_pose(S, t):
    a, h = S.adele, S.honey
    apt_state(S, floor=1.0, couch=1.0, fridge_hole=1.0, fridge_door_open=0.08, fridge_sag=-6, ceiling=1.0, window=1.0)
    t0, t1 = C12_DROP
    if t < t0:
        honey_ceiling(S, t)
    elif t < t1 + 0.05:
        x = lin(t, t0, t1)
        z = (CEIL_Z - 0.24) - (CEIL_Z + 0.4) * x * x
        S.place(h, HOLE[0], HOLE[1], face_dir(0.2, -1), z)
        HB.arm(h, "l", fwd=175, out=6, bend=5)
        HB.arm(h, "r", fwd=175, out=6, bend=5)
        S.expr(h, "deadpan")
    hz = CEIL_Z - 2.6 * ease(lin(t, t0, t1))                # 둘이 따라 보는 높이
    S.place(a, A_C[0], A_C[1], cheat_face(A_C, (HOLE[0], HOLE[1] + 0.3), 1.6))
    helmet(S, a)
    adele_puff(S, 0.25)
    S.expr(a, {"shock": 0.5, "deadpan": 0.5})
    HB.look_at(a, (HOLE[0], HOLE[1], hz), 1.0, max_turn=90)
    L = larry_up(S, L_C[0], L_C[1], cheat_face(L_C, A_C, 0.8))
    larry_bag(S, L)
    L.neck.rotation_euler.x += R(-30) + R(55) * ease(lin(t, t0, t1))
    s, e = C12_T["e2n044"]
    if t > s:
        L.neck.rotation_euler.z += R(-25) * ease(lin(t, s, s + 0.3))       # 카메라 쪽으로
    import ep2_kit as K
    K.dust(S, (HOLE[0], HOLE[1], 0.0), lin(t, t1, t1 + 1.2), spread=0.35)


def c12_cam(S, t):
    return Cam((0.3, -1.6, 1.35), (0.15, 0.55, 1.4), 18)


# ================================================================= 컷 목록
CUTS = [
    # --- 콜드 오픈
    Cut("c01", C01_DUR, c01_pose, c01_cam, light="day", lines=C01_L, cues=C01_C,
        sfx=[(0.0, "door_slam"), (0.2, "step"), (0.6, "step"), (C01_T["e2n002"][1] + 0.05, "chew", 0.5)],
        note="문 벌컥, 아델 뛰어듦 / 또 없어 / 난 아냐 (골판지)"),
    Cut("c02", C02_DUR, c02_pose, c02_cam, light="day", lines=C02_L, cues=C02_C,
        sfx=[(C02_T["e2n003"][0] + 0.2, "flap"), (C02_T["e2n006"][1] + 0.1, "chew", 0.5)],
        note="4달러 / 배송비는 / 89달러 / 펭귄이 헤엄쳐서"),
    Cut("c03", C03_DUR, c03_pose, c03_cam, light="day", lines=C03_L, cues=C03_C,
        sfx=[(C03_WALK[0], "step"), (C03_WALK[0] + 0.35, "step"), (C03_GRAB, "pebble_clatter", 0.3),
             (C03_DROP - 0.05, "wood_crack"), (C03_DROP + 0.1, "box_thud"), (C03_T["e2n011"][0] - 0.3, "chew", 0.4)],
        note="덫 / 미끼가 돌 / 참는 놈 없어 / 그거 내 돌이야? → 상자 툭 / 참는 놈 없네 / …잡았다"),
    # --- 범퍼 ①
    Cut("c05", C05_DUR, c05_pose, c05_cam, light="day", lines=C05_L, music=[(0.0, "bumper")],
        sfx=[(1.15, "box_thud")], note="브라운스톤 외경 낮, 택배 툭 / 택배요~"),
    # --- 1막
    Cut("c06", C06_DUR, c06_pose, c06_cam, light="day", lines=C06_L, cues=C06_C,
        sfx=[(C06_T["e2n014"][0] + 0.2, "stamp"), (C06_T["e2n016"][0] - 0.02, "whoosh", 0.25)],
        note="화이트보드 탁 / 밑에서 지켜 / 파면 돼 (발톱 척)"),
    Cut("c07", C07_DUR, c07_pose, c07_cam, light="day", lines=C07_L, cues=C07_C,
        sfx=[(0.0, "window_slide")], note="래리 창문 등장 (박수·환호) / 제4조 / 노크하면 박수를 못 받잖아"),
    Cut("c08", C08_DUR, c08_pose, c08_cam, light="day", lines=C08_L, cues=C08_C,
        sfx=[(C08_T["e2n020"][0] + 0.1, "rip"), (C08_T["e2n027"][0], "flap"), (C08_T["e2n029"][0] - 0.6, "peck")],
        note="카메라·밧줄·미끼 상자 / 흥정 핑퐁 / 협상 잘한다 / 판 돌 / 정품"),
    Cut("c09", C09_DUR, c09_pose, c09_cam, light="day", lines=C09_L, cues=C09_C,
        sfx=[(0.0, "wood_crack"), (0.05, "thud"), (C09_POP, "thud"), (C09_POP + 0.02, "whoosh", 0.3)],
        note="두더지 ① 러그째 사라짐 / ② 소파 방석 펑 / 계단 아니네 / 내 소파 / 내가 판 소파지"),
    Cut("c10", C10_DUR, c10_pose, c10_cam, light="day", lines=C10_L, cues=C10_C,
        sfx=[(0.0, "fridge_open"), (0.05, "door_slam"), (C10_T["e2n036"][1] + 0.15, "creak")],
        note="두더지 ③ 냉장고 생선 / 제2조 / 아래칸 → 쏙, 경첩 덜렁"),
    Cut("c11", C11_DUR, c11_pose, c11_cam, light="day", lines=C11_L, cues=C11_C,
        sfx=[(C11_BOOM, "thud"), (C11_BOOM + 0.05, "bricks"), (C11_BOOM + 0.3, "thud"), (C11_BOOM + 0.55, "thud"),
             (C11_T["e2n039"][1] + 0.2, "thud")],
        note="안 놀라 / 천장 쿵 석고, 대롱 다리 / 소음 / 욕조에 오소리 / 위로 팠네 / 놀랐어 / 상관없어 / 상관있어"),
    Cut("c12", C12_DUR, c12_pose, c12_cam, light="day", lines=C12_L, cues=C12_C,
        sfx=[(C12_DROP[0], "whoosh", 0.4), (C12_DROP[1], "thud")], note="엘리베이터 (천장→바닥 수직 통과)"),
]

# ---- 2막 + 태그 (작가 2): ep2_part2.py 의 CUTS 를 이어 붙인다
try:
    from ep2_part2 import CUTS as _P2
    CUTS += _P2
except ImportError:
    pass
except Exception as _e:   # part2 작업 중 깨져 있어도 part1 단독 테스트는 돌게
    print("[ep2_cuts] ep2_part2 import failed:", repr(_e))
