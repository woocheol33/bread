"""1화 — The One With the Roommate Agreement (룸메이트 계약서). 컷 정의 (engine.py 가 렌더).

새 대본(series/ep1.md) 기준. 이 파일 = 콜드오픈(c01~c04) + 타이틀(c04 뒤) + 1막(c06~c10) + 범퍼(c11).
2막 이후는 ep1_part2.py (CUTS) — 파일 끝에서 이어 붙인다. (예전 ep1_part_a/b/c 는 더 이상 쓰지 않음)

두발 시트콤 연출 (BIPED): 허니·아델·래리 모두 두 발. 세트는 3면 거실, 카메라는 '관객석'(-Y)에서 +Y.
대사 시각은 실제 음성 길이(build/ep1/voice/*.wav)로 Beats 가 계산한다 — 대사 사이 0.1~0.15초,
펀치라인 뒤 웃음 큐는 대사 끝에 바로, 다음 대사는 0.65초(LAUGH) / 0.9초(BIG LAUGH) 뒤.

공용 (ep1_part2 에서 import 해서 쓰기):
  Beats            대사 타임라인 빌더 (say / laugh / cue / at / end)
  vdur(lid)        음성 길이(초)
  base(S, ...)     컷마다 세트 상태 리셋 (마루 구멍, 창문, 보조광, 외경 조명)
  cheat_face, idle, beat, chew, two_cam, single, reach_world, place_pitched, adele_puff, flip_out,
  larry_arms, larry_stand_arms, couch_scene, lap_jar, backpack, backpack_floor, water_bowl, contract
  자리: HOLE, COUCH_Z, TABLE_Z, HONEY_SEAT, ADELE_TABLE, CONTRACT, RIP, A_FLOOR, BP_FLOOR, BOWL, L_TRADE,
        WIN_SILL, WIN_OUT, WIN_FLOOR
  카메라: WIDE_MASTER, TWO_COUCH, MED_HONEY_SEAT, MED_ADELE_TABLE, CAM_WIN
  외경 범퍼: bumper_cut(id, mode, lines, music_t=0.0) — 브라운스톤 계단 외경(x+40), mode='day'|'sunset'|'night'
"""
import math
import os
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, hop, wobble
import honey_biped as HB

R = math.radians
EP = 1
TITLE = "The One With the Roommate Agreement"
TITLE_KO = "1화 · 룸메이트 계약서"
LINES = "/home/user/dejalal/build/ep1/lines.json"
NEED_LARRY = True
BIPED = True
TITLE_AFTER = "c04"
TITLE_LEN = 5.0

# ================================================================ 대사 타이밍
# 음성 클립은 앞(~0.05초)·뒤(~0.08초, -40dB 기준) 무음을 달고 있다. 대본의 간격/웃음 홀드는 '들리는' 간격이므로
# 클립 사이 간격에서 CLIP_PAD 를 뺀다 (0.1초 간격 → 클립 0.03초 + 무음 0.13초 = 실제 ~0.16초).
CLIP_PAD = 0.07
_VD = {}


def vdur(lid):
    """음성 파일 실제 길이(초). soundfile 없으면 글자 수로 추정."""
    if lid not in _VD:
        p = f"/home/user/dejalal/build/ep{EP}/voice/{lid}.wav"
        try:
            import soundfile as sf
            i = sf.info(p)
            _VD[lid] = i.frames / i.samplerate
        except Exception:
            _VD[lid] = 1.2
    return _VD[lid]


class Beats:
    """컷 안 대사 타임라인.  b = Beats(t0); b.say(id); b.say(id, gap); b.laugh(); ... ; b.lines, b.cues, b.T[id]=(s,e)
    gap = 앞 대사(또는 웃음 홀드) 끝에서 다음 대사 시작까지."""
    GAP = 0.12

    def __init__(self, t0=0.0):
        self.t = t0
        self.lines, self.cues, self.T = [], [], {}
        self._first = True
        self._hold = None

    def say(self, lid, gap=None, at=None):
        if at is not None:
            s = at
        elif self._first:
            s = self.t
        else:
            g = self._hold if (gap is None and self._hold is not None) else (self.GAP if gap is None else gap)
            if g > 0:       # 간격 = '들리는' 간격: 음성 파일 앞뒤 무음(~0.13초) 중 CLIP_PAD 만큼 뺀다
                g = max(0.03, g - CLIP_PAD)
            s = self.t + g
        self._first = False
        self._hold = None
        e = s + vdur(lid)
        self.lines.append((lid, round(s, 3)))
        self.T[lid] = (s, e)
        self.t = e
        return s

    def laugh(self, kind="laugh", dur=None, hold=None, at=None):
        """펀치라인 끝에 웃음 큐. 다음 say 는 hold 뒤 (LAUGH 0.65 / BIG 0.9)."""
        t = self.t if at is None else at
        d = dur or {"laugh": 2.0, "big_laugh": 3.0, "ooh": 1.6, "applause": 2.2, "aww": 2.0, "whoo": 1.4}.get(kind, 2.0)
        self.cues.append((round(t, 3), kind, d))
        self._hold = hold if hold is not None else (0.78 if kind == "big_laugh" else 0.6)
        return t

    def cue(self, t, kind, dur=2.0):
        self.cues.append((round(t, 3), kind, dur))

    def s(self, lid):
        return self.T[lid][0]

    def e(self, lid):
        return self.T[lid][1]

    def end(self, tail=0.3):
        return round(self.t + tail, 3)


# ================================================================ 세트 자리 (set_apartment 앵커)
COUCH_Z = 0.47              # 소파 쿠션 윗면
TABLE_Z = 0.43              # 커피 테이블 윗면 (테이블: x -1.525..-0.475, y 0.47..1.03)
CONTRACT = (-0.95, 0.74)    # 계약서(피자 상자 뚜껑) 자리 — 테이블 위
ADELE_TABLE = (-1.3, 0.8)   # 테이블 위에 선 아델 (발표자 연단)
A_HOLD = (-0.8, 0.98)       # c07: 테이블 뒤 오른쪽 모서리 — 허니 코앞에 계약서를 들이댐
HONEY_SEAT = (-0.5, 1.52)   # 소파 오른쪽 방석 앞쪽 (허니 앉는 자리)
HOLE = (0.45, 0.35)         # 콜드오픈 마루 구멍
DOOR_OUT = (-2.95, 0.55)    # 현관 밖
DOOR_IN = (-2.1, 0.55)
A_MARK = (0.04, 0.16)       # 콜드오픈 아델 자리 (구멍 바로 왼쪽 앞)
PECK_SPOT = (0.1, 0.2)      # 일어선 아델 (구멍을 봄)
RIP = (-0.3, 0.64)          # 테이블 오른쪽 끝 옆 (서 있는 허니 자리)
# 1막 중고거래 존 (테이블 앞 바닥) — 아델 / 배낭 / 래리 / 물그릇, 허니는 뒤 소파
A_FLOOR = (-0.92, 0.12)
BP_FLOOR = (-0.64, 0.3)
L_TRADE = (-0.36, 0.2)
BOWL = (-0.2, 0.02)
# 창문 (비상계단)
WIN_OUT = (1.15, 3.02)
WIN_SILL = (1.15, 2.62)
WIN_FLOOR = (1.0, 2.0)
SILL_Z = 0.74


# ================================================================ 공용 도구
def cheat_face(p, q, k=0.85):
    """p 에 선 캐릭터가 q 를 보되 카메라(-Y) 쪽으로 3/4 치팅한 방향(라디안)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy) or 1.0
    return face_dir(dx / n, dy / n - k)


def idle(rig, t, seed=0.0, amt=1.0):
    """서 있는 동안 살아 있게: 고개 미세 흔들림."""
    if getattr(rig, "kind", "") == "honey":
        rig.neck.rotation_euler.z += R(3) * math.sin(t * 0.8 + seed) * amt
        rig.hips.scale = (1 + 0.01 * math.sin(t * 2.2 + seed), 1, 1 + 0.012 * math.sin(t * 2.2 + seed))
    else:
        rig.head.rotation_euler.z += R(3) * math.sin(t * 0.8 + seed) * amt
        rig.head.rotation_euler.x += R(1.5) * math.sin(t * 1.9 + seed) * amt


def beat(t, t0, t1, fade=0.18):
    """대사 속 강세 단어 동안의 제스처 봉투."""
    return HB.env(t, t0, t1, fade=fade)


def chew(t, hz=2.3, base=0.1, amp=0.35):
    return base + amp * abs(math.sin(t * math.pi * hz))


def two_cam(p, q, z=0.32, pad=0.75, lens=30, h=None, dy=0.0, dx=0.0, tz=None):
    """p,q 두 점을 세로 9:16 프레임에 넣는 투샷 (관객석 -Y 에서)."""
    cx, cy = (p[0] + q[0]) / 2 + dx, (p[1] + q[1]) / 2
    w = abs(p[0] - q[0]) + pad
    hfov = 2 * math.atan(18.0 * 9 / 16 / lens)
    d = (w / 2) / math.tan(hfov / 2)
    zz = z if h is None else h
    return Cam((cx, cy - d + dy, zz + 0.12), (cx, cy, tz if tz is not None else z), lens)


def single(p, z=0.32, d=0.95, lens=38, side=0.0, h=None):
    """미디엄 싱글: p 를 정면(약간 옆)에서."""
    return Cam((p[0] + side, p[1] - d, (h if h is not None else z + 0.1)), (p[0], p[1], z), lens)


def cams(t, table, default=None):
    """[(t_switch, cam), ...] — t 이후 마지막 cam (컷 안 앵글 전환)."""
    c = default if default is not None else table[0][1]
    for ts, cm in table:
        if t >= ts:
            c = cm
    return c


def push(c, k, dz=0.0):
    """카메라를 타깃 쪽으로 k(0..1)만큼 밀어 넣기 (펀치라인 푸시인). dz: 타깃을 위/아래로."""
    tg = (c.target[0], c.target[1], c.target[2] + dz)
    return Cam(vlerp(c.loc, tg, k), tg, c.lens, c.fstop, c.focus)


def reach_world(rig, side, p, amt=1.0, **kw):
    """월드 점으로 손 뻗기 (HB.reach 는 엉덩이 로컬)."""
    HB.reach(rig, side, tuple(HB._hips_local(rig, p)), amt=amt, **kw)


def place_pitched(rig, x, y, turn, z=0.0, pitch=0.0, piv=0.18, roll=0.0):
    """리그를 (x,y,z)에 두되, 로컬 (0,piv,0) 점을 축으로 앞뒤 기울임(pitch<0 = 앞이 들림)."""
    from mathutils import Matrix, Vector
    Rm = Matrix.Rotation(turn, 3, "Z") @ Matrix.Rotation(roll, 3, "Y") @ Matrix.Rotation(pitch, 3, "X")
    Rz = Matrix.Rotation(turn, 3, "Z")
    P = Vector((0, piv, 0))
    pw = Vector((x, y, z)) + Rz @ P
    rig.root.location = pw - Rm @ P
    rig.root.rotation_euler = (pitch, roll, turn)


def flip_out(a, lift, fwd=0.0, spin=None):
    """아델 지느러미 양쪽 대칭으로 옆으로 뻗기 (lift/fwd/spin 라디안)."""
    from mathutils import Matrix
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
    if amt > 0.05:
        flip_out(a, R(55) * amt, R(-15) * amt)


def larry_arms(S, side, arm=None, elbow=None, wrist=None):
    L = S.larry
    if arm is not None:
        getattr(L, f"arm_{side}").rotation_euler = tuple(R(v) for v in arm)
    if elbow is not None:
        getattr(L, f"elbow_{side}").rotation_euler = tuple(R(v) for v in elbow)
    if wrist is not None:
        getattr(L, f"wrist_{side}").rotation_euler = tuple(R(v) for v in wrist)


def larry_stand_arms(S):
    """두발로 선 래리 기본 팔 (가슴 앞 너구리 손)."""
    larry_arms(S, "l", (40, 10, 0), (-70, 0, 0))
    larry_arms(S, "r", (40, -10, 0), (-70, 0, 0))


def larry_arms_wide(S, amt):
    """'좋은 물건 들어왔어요~!' 두 팔 활짝 (시장 호객)."""
    larry_arms(S, "l", (lerp(40, -60, amt), lerp(10, 60, amt), 0), (lerp(-70, 0, amt), 0, 0))
    larry_arms(S, "r", (lerp(40, -60, amt), lerp(-10, -60, amt), 0), (lerp(-70, 0, amt), 0, 0))


# ================================================================ 세트 상태 (매 컷 처음에 호출)
def base(S, hole=True, window=0.0, light_fill=True, ext=False):
    """컷 사이에 남는 세트 상태를 컷마다 명시적으로 맞춘다 (어느 컷을 단독 렌더해도 같게).
    hole=True: 콜드오픈 이후 — 마루 구멍이 뚫려 있음. ext=True: 외경 범퍼 컷 (외경 조명 켜고 실내 조명 끔)."""
    co = S.sd["objects"].get("coaster")
    if co is not None:
        co.hide_render = True
        for ch in co.children_recursive:
            ch.hide_render = True
    S.SA.open_window(S.sd, window)
    floor_pieces(S, 99.0 if hole else None)
    fl = S.extra.get("ep1_fill")
    if fl is not None:
        night = S.light_mode == "night"
        fl.data.energy = 0.0 if (not light_fill or ext) else (55.0 if night else 260.0)
        fl.data.color = (0.75, 0.82, 1.0) if night else (1.0, 0.96, 0.9)
    for o in S.sd.get("lights", {}).values():
        try:
            o.hide_render = ext
        except ReferenceError:
            pass
    for o in S.extra.get("ext_lights", []):
        o.hide_render = not ext


def floor_pieces(S, t, T0=0.4, T1=1.3):
    """콜드오픈 마루 구멍 조각: t=None 이면 제자리(멀쩡한 바닥), 아니면 시간 t 의 폭발 상태 (불룩 T0~T1, 펑 T1)."""
    fp = S.extra.get("ep1_floor")
    if not fp:
        return
    for p, (hl, hr), v in zip(fp["pieces"], fp["home"], fp["vel"]):
        if t is None or t < T0:
            p.location, p.rotation_euler = hl.copy(), hr.copy()
            continue
        if t < T1:
            b = 0.05 * ease(lin(t, T0, T1)) * (1 + 0.3 * math.sin(t * 40))
            d = math.hypot(hl.x - HOLE[0], hl.y - HOLE[1])
            p.location = (hl.x, hl.y, hl.z + b * max(0.0, 1 - d / 0.35))
            p.rotation_euler = hr
        else:
            dt = t - T1
            z = hl.z + v[2] * dt - 4.9 * dt * dt
            if z < 0.01:
                tl = (v[2] + math.sqrt(v[2] ** 2 + 4 * 4.9 * hl.z)) / (2 * 4.9)
                dt, z = tl, 0.012
            # 아델(왼쪽) 쪽으로는 날아가지 않게 오른쪽·뒤로
            p.location = (hl.x + abs(v[0]) * dt * 0.6 + 0.15 * dt, hl.y + v[1] * dt * 0.6 + 0.3 * dt, z)
            p.rotation_euler = (hr.x + v[3] * dt, hr.y + v[4] * dt, hr.z)


def setup(S):
    """에피소드 전용 세트: 콜드오픈 마루 구멍, 관객석 정면 보조광, 소품(찢긴 조각, 부동산 전단), 브라운스톤 외경(x+40)."""
    import random
    bpy = S.bpy
    pieces = S.SA.make_floor_hole(S.sd, S.AN["floor_hole_spot"], radius=0.26)
    rnd = random.Random(7)
    S.extra["ep1_floor"] = dict(
        pieces=pieces, home=[(p.location.copy(), p.rotation_euler.copy()) for p in pieces],
        vel=[(rnd.uniform(-1.2, 1.2), rnd.uniform(-0.2, 1.0), rnd.uniform(2.0, 3.4),
              rnd.uniform(-14, 14), rnd.uniform(-14, 14)) for _ in pieces])
    # 시트콤 조명: 관객석 위에서 크게 덮는 정면 소프트박스 (밝고 고르게)
    d = bpy.data.lights.new("ep1_front_fill", "AREA")
    d.shape = "RECTANGLE"; d.size = 4.5; d.size_y = 1.6; d.energy = 260.0
    o = bpy.data.objects.new("ep1_front_fill", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = (0.0, -3.2, 2.3)
    o.rotation_euler = (S.V((0.0, 1.2, 0.3)) - S.V(o.location)).to_track_quat("-Z", "Y").to_euler()
    o.visible_glossy = False
    S.extra["ep1_fill"] = o
    import animals as A
    # 찢은 계약서 조각 (허니가 먹는 제3조)
    m = S.P.mat_cardboard()
    sc = A.sphere("ep1_scrap", 1.0, m, (0, 0, 0), seg=8)
    sc.scale = (0.05, 0.035, 0.004)
    S._props["ep1_scrap"] = sc
    sc.location = S.OFF
    # 부동산 전단 ('바닥 튼튼 / 이웃 조용') — 글씨 면 = -Y (아델이 들면 관객 쪽)
    paper = S.P.mat_paper("ep1_flyer_paper", (0.93, 0.9, 0.8))
    red = A.principled("ep1_flyer_red", (0.6, 0.04, 0.03), rough=0.5)
    ink = A.principled("ep1_flyer_ink", (0.02, 0.02, 0.03), rough=0.5)
    fr = A.empty("ep1_flyer", (0, 0, 0))
    S.SA.box("ep1_flyer_sheet", (0.17, 0.003, 0.23), (0, 0, 0), paper, parent=fr)
    S.SA.box("ep1_flyer_band", (0.17, 0.001, 0.045), (0, -0.0022, 0.085), red, parent=fr)
    fk = "/usr/share/fonts/truetype/nanum/NanumSquareB.ttf"
    S.SA.text("ep1_flyer_t0", "급매!", 0.032, (0, -0.0035, 0.083), paper, font=fk, parent=fr)
    S.SA.text("ep1_flyer_t1", "바닥 튼튼", 0.03, (0, -0.0025, 0.025), ink, font=fk, parent=fr)
    S.SA.text("ep1_flyer_t2", "이웃 조용", 0.03, (0, -0.0025, -0.025), ink, font=fk, parent=fr)
    S.SA.text("ep1_flyer_t3", "☎ 부동산", 0.018, (0, -0.0025, -0.08), red, font=fk, parent=fr)
    S._props["ep1_flyer"] = fr
    fr.location = S.OFF
    build_exterior(S)


# ---------------------------------------------------------------- 브라운스톤 외경 (범퍼용, x+40)
EXT = (40.0, 0.0, 0.0)


def build_exterior(S):
    """assets_ep2 의 브라운스톤 계단 외경을 x+40 에 세운다 (복도·택배·보안카메라 없이). 조명은 범퍼 컷에서만 켬."""
    try:
        import assets_ep2 as E
    except Exception as ex:   # noqa
        print("exterior build failed", ex)
        return
    bpy = S.bpy
    before = set(bpy.data.objects)
    world_keep = S.scene.world if hasattr(S, "scene") else bpy.context.scene.world
    sd = E.build_ep2_set("day", hallway=False, packages=False, camera_prop=False)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.parent is None:
            o.location = (o.location[0] + EXT[0], o.location[1] + EXT[1], o.location[2] + EXT[2])
    lights = [o for o in new if o.type == "LIGHT"]
    for o in lights:
        o.hide_render = True
    S.extra["ext_lights"] = lights
    S.extra["ext_sd"] = sd
    S.extra["ext_lightdata"] = {o.name: (o.data.energy, tuple(o.data.color)) for o in lights}
    # 아파트 월드 되살리기 (light_ep2 가 월드를 덮어씀)
    S.SA._world(S.light_mode)
    _ = world_keep


def ext_mode(S, mode="day"):
    """범퍼 조명 톤: day / sunset / night."""
    for o in S.extra.get("ext_lights", []):
        e0, c0 = S.extra["ext_lightdata"][o.name]
        e, c = e0, c0
        if mode == "sunset":
            if "sun" in o.name:
                e, c = e0 * 0.8, (1.0, 0.55, 0.3)
            elif "key" in o.name:
                e, c = e0 * 0.9, (1.0, 0.62, 0.42)
            elif "fill" in o.name:
                e, c = e0 * 0.6, (0.75, 0.6, 0.9)
        elif mode == "night":
            if "sun" in o.name:
                e = 0.0
            elif "key" in o.name:
                e, c = e0 * 0.35, (1.0, 0.65, 0.35)
            elif "fill" in o.name:
                e, c = e0 * 0.5, (0.45, 0.58, 1.0)
            elif "hall" in o.name:
                e = e0 * 2.5
        o.data.energy = e
        o.data.color = c


EXT_CAM = Cam((EXT[0] + 0.55, -6.4, 1.45), (EXT[0] + 0.0, -1.0, 2.05), 24)


def bumper_pose_fn(mode="day"):
    def pose(S, t):
        base(S, ext=True)
        ext_mode(S, mode)
    return pose


def bumper_cam(S, t):
    k = ease(lin(t, 0.0, 2.5))      # 아주 느린 푸시인
    c = EXT_CAM
    return Cam((c.loc[0], lerp(c.loc[1], c.loc[1] + 0.5, k), c.loc[2]), c.target, c.lens)


def bumper_cut(cid, mode, lines=(), dur=1.8, music_t=0.0, light=None, note=""):
    """브라운스톤 외경 범퍼 (프리랩 대사는 lines=[(id, t0)])."""
    return Cut(cid, dur, bumper_pose_fn(mode), bumper_cam, set="exterior",
               light=light or ("night" if mode == "night" else "day"),
               lines=list(lines), music=[(music_t, "bumper")], note=note or f"범퍼: 브라운스톤 외경({mode})")


# ---------------------------------------------------------------- 소품 도우미
def scrap(S, loc=None, parent=None, rot=(0, 0, 0)):
    sc = S._props["ep1_scrap"]
    sc.scale = (0.05, 0.035, 0.004)
    return S.show(sc, loc, rot, parent=parent)


def backpack(S):
    """아델이 멘 배낭."""
    pack = S.prop("adele_backpack")
    S.show(pack, (0, 0.1, 0.3), (0, 0, 0), parent=S.adele.body, scale=0.85)
    return pack


def backpack_floor(S, loc=BP_FLOOR, turn=R(200)):
    """바닥에 내려놓은 배낭 (1막) — 앞면이 관객 쪽."""
    pack = S.prop("adele_backpack")
    S.show(pack, (loc[0], loc[1], 0.118), (0, 0, turn), scale=0.85)
    return pack


def water_bowl(S, loc=BOWL):
    bowl = S.prop("water_bowl", key="ep1_bowl")
    S.show(bowl, (loc[0], loc[1], 0.0), (0, 0, R(200)))
    return bowl


def contract(S):
    """피자 상자 계약서 (+ 제3조 조각 원래 자리 기록)."""
    k = S.prop("pizza_box_contract")
    for nm in ("clause4", "stamp"):
        p = S.P.part(k, nm)
        if p is not None:
            p.hide_render = True
            for ch in p.children_recursive:
                ch.hide_render = True
    c3 = S.P.part(k, "clause3")
    if c3 is not None:
        if "ep1_c3_home" not in S.extra:
            S.extra["ep1_c3_home"] = c3.matrix_basis.copy()
        c3.matrix_basis = S.extra["ep1_c3_home"]
    return k, c3


def contract_torn(S, k, c3):
    if c3 is not None:
        c3.scale = (0.0005, 0.0005, 0.0005)


def couch_scene(S, t, jar=True, honey=True):
    """1막 공통: 허니는 소파 오른쪽에 앉아 꿀단지를 무릎에 끌어안음."""
    jo = S.prop("honey_jar", fill=0.7)
    h = S.honey
    if honey:
        HB.sit_at(S, h, HONEY_SEAT[0], HONEY_SEAT[1], COUCH_Z - 0.03, R(-22))
        if jar:
            lap_jar(S, h, jo)
    return jo


def lap_jar(S, h, jo, amt=1.0, right=True, left=True):
    """앉은 허니: 꿀단지를 무릎(허벅지) 위에 세우고 두 팔로 감싸 안음. 단지는 hips 에 붙는다."""
    if right:
        HB.reach(h, "r", (0.075, -0.17, 0.07), pole=(0.45, 0.25, -1.0), amt=amt)
    if left:
        HB.reach(h, "l", (-0.075, -0.17, 0.07), pole=(0.45, 0.25, -1.0), amt=amt)
    S.show(jo, (0.0, -0.16, 0.02), (0, 0, R(25)), parent=h.hips)


HONEY_HEAD_SEAT = (HONEY_SEAT[0], HONEY_SEAT[1] - 0.06, 0.95)
JAR_LOOK = (HONEY_SEAT[0] + 0.02, HONEY_SEAT[1] - 0.3, 0.5)
ADELE_HEAD_TABLE = (ADELE_TABLE[0], ADELE_TABLE[1], 0.95)

# ---- 1막 카메라 (공용)
WIDE_MASTER = Cam((-1.0, -0.7, 1.0), (-0.98, 1.15, 0.72), 30)           # 소파+테이블 마스터
TWO_COUCH = Cam((-0.55, -0.42, 1.0), (-0.78, 1.2, 0.76), 30)              # 아델(테이블)+허니(소파) 투샷
MED_ADELE_TABLE = Cam((-0.88, -0.15, 1.0), (ADELE_TABLE[0], ADELE_TABLE[1], 0.8), 38)
MED_HONEY_SEAT = Cam((-0.78, 0.5, 0.92), (HONEY_SEAT[0], HONEY_SEAT[1], 0.74), 40)
CAM_WIN = Cam((0.7, 1.15, 1.0), (1.13, 2.5, 1.04), 40)


# ================================================================ 콜드오픈
# c01 — 현관 쾅, 아델 입장(박수) → '안녕, 브루클린!' → 인사하다 배낭 무게로 발라당 → 버둥 '괜찮아! 계획된 거야!'
B01 = Beats(0.5)
B01.cue(0.12, "applause", 2.6)
B01.say("e1n001")
B01.say("e1n002", 0.1)
B01.laugh("laugh", 2.0, at=B01.e("e1n002") - 0.15)
B01.say("e1n003", 0.12)
B01.laugh("laugh", 2.2)
C01_END = B01.end(0.2)
T01_ARRIVE = 1.45
T01_BOW = B01.s("e1n002") - 0.05
T01_FALL = T01_BOW + 0.3


def c01_cam(S, t):
    x = lerp(-1.9, A_MARK[0] - 0.05, ease(lin(t, 0.15, T01_ARRIVE + 0.1)))
    push = ease(lin(t, T01_FALL - 0.1, T01_FALL + 0.6))
    sh = 0.02 * math.sin(t * 60) * math.exp(-(t - T01_FALL - 0.3) * 8) * (t > T01_FALL + 0.3)      # 쿵 — 카메라 흔들
    return Cam((x + 0.12, lerp(-0.92, -0.74, push), lerp(0.52, 0.44, push) + sh), (x, 0.35, lerp(0.43, 0.28, push) + sh), 32)


def adele_fallen(S, a, fall, t, kick=0.0):
    """배낭 무게로 뒤로 발라당 (fall 0..1) — 발을 축으로 통째로 뒤로. kick>0 이면 거북이 버둥."""
    a.root.rotation_euler.x = -R(78) * fall
    a.root.location.z += 0.07 * fall
    a.root.location.y += 0.04 * fall
    if kick > 0:
        k = max(0.0, math.sin(t * 2 * math.pi * 2.6))
        for i, ft in enumerate(a.feet):
            ft.rotation_euler.x += R(-40) * k * (1 if i == 0 else 0.6) * kick
            ft.location.z += 0.03 * k * kick
        w = math.sin(t * 2 * math.pi * 4)
        HB.adele_flip(a, "l", up=60 + 30 * w, fwd=20, amt=kick)
        HB.adele_flip(a, "r", up=60 - 30 * w, fwd=20, amt=kick)
        S.adele_body(roll=R(10) * w * kick)


def c01_pose(S, t):
    base(S, hole=False)
    door = S.rig_set["door_pivot"]
    o = back(lin(t, 0.0, 0.25), 2.5) * (1 - ease(lin(t, 2.0, 2.5)))
    door.rotation_euler.z = R(88) * o + (math.sin(t * 30) * math.exp(-(t - 0.25) * 5) * 0.06 if 0.25 < t < 2.0 else 0)
    a = S.adele
    backpack(S)
    HB.adele_walk(S, a, DOOR_IN, A_MARK, 0.12, T01_ARRIVE, t, rate=3.6, turn_to=face_dir(0.05, -1))
    S.expr(a, "wide")
    if t > T01_ARRIVE - 0.3:
        # 안녕, 브루클린! — 두 날개 활짝 (박수 받기)
        up = back(lin(t, T01_ARRIVE - 0.3, T01_ARRIVE + 0.05)) * (1 - ease(lin(t, T01_BOW - 0.1, T01_BOW + 0.1)))
        HB.adele_flip(a, "l", up=120 * up, fwd=10, amt=1)
        HB.adele_flip(a, "r", up=120 * up, fwd=10, amt=1)
        HB.look_at(a, c01_cam(S, t).loc, up * 0.8)
        a.head.rotation_euler.x += R(-14) * up
        S.expr(a, {"wide": 0.5, "smug": 0.5})
        S.adele._lift += 0.02 * abs(math.sin((t - T01_ARRIVE) * 8)) * up
    if t > T01_BOW:
        # 정중히 허리 숙여 인사 → 배낭 무게에 그대로 뒤로 발라당 → 버둥버둥
        bow = ease(lin(t, T01_BOW, T01_BOW + 0.25)) * (1 - lin(t, T01_FALL - 0.05, T01_FALL + 0.1))
        S.adele_body(tilt=R(40) * bow)
        HB.adele_flip(a, "l", up=20 * bow, fwd=-30 * bow)
        HB.adele_flip(a, "r", up=20 * bow, fwd=-30 * bow)
        # 예비동작(앞으로 기우뚱, 날개 풍차) → 중력 가속으로 쿵 → 한 번 튀고 납작(스쿼시) → 출렁
        fu = lin(t, T01_FALL, T01_FALL + 0.3)
        dtl = t - (T01_FALL + 0.3)
        fall = fu * fu if dtl < 0 else 1.0 - 0.1 * abs(math.sin(dtl * 11)) * math.exp(-dtl * 7)
        teeter = HB.env(t, T01_FALL - 0.22, T01_FALL + 0.12, fade=0.08)
        if teeter > 0:
            wm = (t - T01_FALL) * 2 * math.pi * 5
            HB.adele_flip(a, "l", up=95 + 50 * math.sin(wm), fwd=25 * math.cos(wm), amt=teeter)
            HB.adele_flip(a, "r", up=95 - 50 * math.sin(wm), fwd=-25 * math.cos(wm), amt=teeter)
        adele_fallen(S, a, fall, t, kick=HB.env(t, T01_FALL + 0.45, None, fade=0.15))
        sq = hop(t, T01_FALL + 0.28, 0.22, 1.0) - 0.4 * hop(t, T01_FALL + 0.5, 0.2, 1.0)
        st_ = math.sin(math.pi * fu) * (dtl < 0)
        a.body.scale = (1 + 0.14 * sq - 0.05 * st_, 1 + 0.14 * sq - 0.05 * st_, 1 - 0.2 * sq + 0.08 * st_)
        S.expr(a, "shock" if t < B01.s("e1n003") else {"angry": 0.6, "wide": 0.4})
        if t > B01.s("e1n003"):    # 뒤집힌 채 연설 톤 — 고개를 카메라 쪽으로
            HB.look_at(a, c01_cam(S, t).loc, 0.6)


# c02 — 발 두 번 차고 벌떡 → 발밑 마루 불룩 → 쩍 → 회백색 '돌' 솟음 → 황홀 '……그거 내 돌이야? 역대급이야.' 톡톡
B02 = Beats(0.36)
B02.say("e1n004")
C02_END = B02.end(0.12)
T02_UP = 0.25                      # 벌떡
T02_B0, T02_B1 = 0.25, 0.8         # 불룩 → 펑
T02_RISE = (0.85, 1.55)            # 정수리 솟음
T02_PECK = (B02.e("e1n004") - 0.85, B02.e("e1n004") - 0.15)


def c02_cam(S, t):
    k = ease(lin(t, T02_B1, T02_B1 + 1.2))
    return Cam((lerp(0.3, 0.3, k), lerp(-0.82, -0.72, k), lerp(0.54, 0.5, k)),
               (lerp(0.27, 0.3, k), HOLE[1] - 0.05, lerp(0.33, 0.3, k)), 32)


def honey_in_hole(S, t, crown_z, turn, head_up=0.0, look=None, look_amt=1.0):
    """구멍 속 허니: 정수리(머리 맨 위)가 바닥 기준 crown_z 높이가 되도록 루트를 아래로 내린다."""
    h = S.honey
    S.place(h, HOLE[0], HOLE[1] + 0.02, turn, 0.0)
    HB.head(h, up=head_up)
    if look is not None:
        HB.look_at(h, look, look_amt)
    top = S.world(h.head).z + 0.075        # 머리 피벗 → 정수리
    h.root.location.z = crown_z - top
    return h


def comb(S, h):
    """허니 입에 문 벌집 조각."""
    cb = S.prop("honeycomb_chunk", key="ep1_comb", a=0.035, b=0.026)
    S.show(cb, (0, -0.2, -0.04), (0, 0, R(10)), parent=h.head)


def c02_pose(S, t):
    base(S, hole=False)
    floor_pieces(S, t, T02_B0, T02_B1)
    a = S.adele
    backpack(S)
    face_hole = face_dir(HOLE[0] - PECK_SPOT[0], HOLE[1] - PECK_SPOT[1] - 0.35)
    up = back(lin(t, T02_UP, T02_UP + 0.3))
    S.place(a, lerp(A_MARK[0], PECK_SPOT[0], up), lerp(A_MARK[1], PECK_SPOT[1], up),
            lerp(face_dir(0.05, -1), face_hole, ease(lin(t, T02_UP + 0.1, T02_UP + 0.5))))
    adele_fallen(S, a, 1 - up, t, kick=1 - ease(lin(t, T02_UP - 0.1, T02_UP + 0.05)))
    a.root.location.z += hop(t, T02_UP, 0.32, 0.08)
    if t < T02_UP + 0.3:
        S.expr(a, {"angry": 0.5, "wide": 0.5})
        return_honey = False
    else:
        # 불룩한 바닥을 봄 → 펑에 움찔 → 정수리에 황홀 → 톡톡
        HB.look_at(a, (HOLE[0], HOLE[1], 0.05), 1.0)
        flinch = hop(t, T02_B1, 0.35, 1.0)
        S.adele_body(tilt=-R(12) * flinch)
        dreamy = HB.env(t, T02_RISE[0] + 0.2, T02_PECK[0], fade=0.3)
        HB.adele_flip(a, "l", up=22, fwd=55, amt=dreamy)
        HB.adele_flip(a, "r", up=22, fwd=55, amt=dreamy)
        S.adele_body(roll=R(6) * math.sin(t * 2.5) * dreamy)
        S.expr(a, {"shock": 1.0} if t < T02_RISE[0] + 0.2 else {"wide": 1.0})
        if T02_PECK[0] < t < T02_PECK[1]:
            k = abs(math.sin((t - T02_PECK[0]) / (T02_PECK[1] - T02_PECK[0]) * 2 * math.pi))
            S.adele_body(tilt=R(34) * k)
        return_honey = True
    if t > T02_RISE[0] - 0.05:
        crown = lerp(-0.12, 0.035, ease(lin(t, *T02_RISE)))
        h = honey_in_hole(S, t, crown, face_dir(-0.6, -1), head_up=-62)
        S.expr(h, "sleepy")
        h._force_blink = 1.0
        S.talk_override(h, 0.0)
    _ = return_honey


# c03 — '돌'이 눈을 뜸 = 허니 정수리. 벌집 우물우물 '노크는 그렇게 하는 거 아니야.' (BIG) → 꽈아아악! 넌 뭐야?! /
#        룸메이트. / 문으로 와! / 문은 느려. → 눈 뜬 채 구멍 속으로 쏙
B03 = Beats(0.32)
B03.say("e1n005")
B03.laugh("big_laugh", 3.0)
B03.say("e1n006")
B03.say("e1n007", 0.1)
B03.say("e1n008", 0.12)
B03.say("e1n009", 0.12)
B03.laugh("laugh", 2.2, at=B03.e("e1n009") + 0.1)
C03_END = B03.end(0.4)
T03_SINK = (B03.e("e1n009") - 0.1, B03.e("e1n009") + 0.45)

CU_HOLE = Cam((0.16, -0.42, 0.48), (HOLE[0] - 0.03, HOLE[1], 0.32), 36)              # 허니 정수리/얼굴 CU
SGL_A_HOLE = Cam((0.6, -0.68, 0.66), (PECK_SPOT[0] + 0.06, PECK_SPOT[1], 0.46), 30)   # 아델 미디엄
TWO_HOLE = Cam((0.3, -0.92, 0.6), (0.28, HOLE[1] - 0.02, 0.3), 32)                     # 아델+구멍 투샷


def c03_cam(S, t):
    return cams(t, [(0.0, CU_HOLE), (B03.s("e1n006") - 0.05, SGL_A_HOLE), (B03.s("e1n007") - 0.05, CU_HOLE),
                    (B03.s("e1n008") - 0.05, SGL_A_HOLE), (B03.s("e1n009") - 0.05, TWO_HOLE)])


def c03_pose(S, t):
    base(S)
    a, h = S.adele, S.honey
    backpack(S)
    face_hole = face_dir(HOLE[0] - PECK_SPOT[0], HOLE[1] - PECK_SPOT[1] - 0.35)
    S.place(a, PECK_SPOT[0], PECK_SPOT[1], face_hole)
    hh = (HOLE[0], HOLE[1], 0.3)
    HB.look_at(a, hh, 1.0)
    s6, e6 = B03.T["e1n006"]
    if t < s6:
        S.expr(a, {"wide": 1.0} if t < 0.4 else {"shock": 1.0})
        S.adele_body(tilt=R(20) * (1 - ease(lin(t, 0.0, 0.35))) - R(8) * ease(lin(t, 0.3, 0.5)))
    else:
        # 꽈아아악! — 깃털 곤두(부풂) + 머리 젖히고 날개 퍼덕 → 넌 뭐야?!
        puff = back(lin(t, s6 - 0.05, s6 + 0.2)) * (1 - ease(lin(t, e6, e6 + 0.5)) * 0.85)
        adele_puff(S, puff * 0.75, 0.02 * math.sin(t * 2 * math.pi * 13) * puff)
        d = HB.env(t, s6, s6 + 0.7, fade=0.1)
        a.head.rotation_euler.x += R(-45) * d
        if d > 0.01:
            k = math.sin((t - s6) * 2 * math.pi * 6)
            HB.adele_flip(a, "l", up=(70 + 30 * k), fwd=5, amt=d)
            HB.adele_flip(a, "r", up=(70 - 30 * k), fwd=5, amt=d)
        S.expr(a, "angry")
        # 문으로 와! — 왼 날개로 현관 쪽 삿대질
        s8, e8 = B03.T["e1n008"]
        HB.adele_pose_point(a, "l", (-2.4, 0.55, 0.9), HB.env(t, s8 - 0.1, e8 + 0.35, fade=0.12), look=False)
        jab = max(0.0, math.sin((t - s8) * 2 * math.pi * 3.0)) * HB.env(t, s8, e8)
        S.adele_body(tilt=R(10) * jab)
        if t > B03.s("e1n009"):     # 문은 느려. → 할 말 잃고 → 가라앉는 걸 내려다봄
            HB.adele_pose_hands_on_hips(a, HB.env(t, B03.s("e1n009") + 0.1, None, fade=0.25))
            S.expr(a, {"deadpan": 0.6, "shock": 0.4})
    # 허니: 눈 뜸(0~0.25) → 고개 들고 가슴까지 쑥(0.15~0.6), 벌집 우물우물
    rise = ease(lin(t, 0.12, 0.55))
    sink = ease(lin(t, *T03_SINK))
    crown = lerp(0.035, 0.33, rise) - lerp(0, 0.45, sink)
    up = lerp(-62, 0, ease(lin(t, 0.0, 0.3)))
    ax, ay = a.root.location.x, a.root.location.y
    hl = honey_in_hole(S, t, crown, face_dir(-0.6, -1), head_up=up, look=(ax, ay, 0.5), look_amt=ease(lin(t, 0.1, 0.4)))
    HB.arms_crossed(hl, HB.env(t, 0.5, None, fade=0.3))
    if B03.s("e1n009") - 0.1 < t:   # 문은 느려 — 카메라 한 번 흘끔
        HB.look_at(hl, TWO_HOLE.loc, HB.env(t, B03.s("e1n009"), T03_SINK[0] + 0.3, fade=0.12))
    S.expr(hl, "deadpan")
    if t < 0.22:
        hl._force_blink = 1.0 - lin(t, 0.05, 0.22)
    talking = any(s0 <= t <= s1 for lid, (s0, s1) in B03.T.items() if lid in ("e1n005", "e1n007", "e1n009"))
    if not talking:
        S.talk_override(hl, chew(t, 1.6, 0.05, 0.22))
    if t < B03.s("e1n006"):
        comb(S, hl)


# c04 — 배낭에서 부동산 전단 '"바닥 튼튼. 이웃 조용—"' → 천장 쿵쿵 'Hey! 소음!'(WHOO) → 아주 천천히 카메라로 → '……부동산 사기야.'(BIG)
B04 = Beats(0.22)
B04.say("e1n010")
B04.say("e1n011", -0.05)          # 사르코가 '조용—' 끝을 자름
B04.laugh("whoo", 1.5)
B04.say("e1n012", 0.75)           # 슬로 턴 (버튼)
B04.laugh("big_laugh", 3.6)
C04_END = B04.end(0.3)
T04_THUMP = (B04.s("e1n011") - 0.12, B04.s("e1n011") + 0.2)
T04_TURN = (B04.e("e1n011") + 0.15, B04.s("e1n012") - 0.05)
# 타이틀 카드(5초) 위 대사: 허니 V.O. 제목 읽기 / 아델 O.S. 항의 — c04 뒤(컷 길이 밖) 시각으로 둔다
T_TITLE_LINE = C04_END + 0.72
B04.say("e1n013", at=T_TITLE_LINE)
B04.say("e1n014", 0.12)
B04.laugh("laugh", 1.4, hold=0.0)
# 1막 첫 대사 "제1조!"는 타이틀 카드 끝에 프리랩(O.S.) — 웃음 0.6초 뒤 시작, 컷은 '이 집 돌은…'에서 쾅

C04_SGL = Cam((0.0, -0.62, 0.62), (PECK_SPOT[0] + 0.06, PECK_SPOT[1], 0.44), 34)


def c04_cam(S, t):
    k = ease(lin(t, T04_TURN[0], T04_TURN[1] + 0.8))
    c = C04_SGL
    shake = 0.004 * math.sin(t * 60) * HB.env(t, T04_THUMP[0], T04_THUMP[1] + 0.25, fade=0.05)
    return Cam((lerp(c.loc[0], 0.03, k), lerp(c.loc[1], -0.48, k), c.loc[2] + shake),
               (lerp(c.target[0], PECK_SPOT[0], k), c.target[1], lerp(c.target[2], 0.5, k) + shake), lerp(34, 40, k))


def c04_pose(S, t):
    base(S)
    a = S.adele
    backpack(S)
    turn0 = face_dir(0.15, -1)
    S.place(a, PECK_SPOT[0], PECK_SPOT[1], turn0)
    s10, e10 = B04.T["e1n010"]
    # 전단: 배낭에서 꺼내(0~0.35) 두 날개로 앞에 들고 낭독
    fly = S.prop("ep1_flyer")
    take = ease(lin(t, 0.0, 0.35))
    drop = ease(lin(t, T04_THUMP[0], T04_THUMP[0] + 0.25))
    S.show(fly, (lerp(0.12, 0.0, take) + 0.16 * drop, lerp(0.05, -0.2, take) + 0.05 * drop, lerp(0.42, 0.36, take) - 0.2 * drop),
           (R(-10) - R(10) * drop, R(-35) * drop, R(-30) * drop), parent=a.body)
    hold = take * (1 - drop)
    HB.adele_flip_dir(a, "l", (0.45, -0.85, 0.05), amt=hold)
    HB.adele_flip_dir(a, "r", (-0.45, -0.85, 0.05), amt=hold)
    a.head.rotation_euler.x += R(18) * take * (1 - drop)       # 내려다보며 읽기
    S.expr(a, {"smug": 0.6, "wide": 0.4})
    # 천장 쿵쿵 → 움찔, 천장 올려다봄
    if t > T04_THUMP[0]:
        jolt = hop(t, T04_THUMP[0], 0.15, 1.0) + hop(t, T04_THUMP[0] + 0.25, 0.15, 1.0)
        S.adele_body(lift=0.03 * jolt)
        look_up = HB.env(t, T04_THUMP[0], T04_TURN[0] + 0.1, fade=0.12)
        a.head.rotation_euler.x += R(-40) * look_up
        S.expr(a, {"shock": 1.0})
    # 아주 천천히 카메라 쪽으로 (버튼) → 세상 다 산 목소리
    if t > T04_TURN[0]:
        k = ease(lin(t, *T04_TURN))
        HB.look_at(a, c04_cam(S, t).loc, k)
        a.root.rotation_euler.z = lerp(turn0, face_dir(-0.02, -1), k)
        S.expr(a, {"deadpan": 0.8, "sleepy": 0.2 * k})


# ================================================================ 1막 — 조항 (소파)
# c06 — 피자 상자 계약서 쾅. 제1조! 이 집 돌은 전부 내 거! / 상관없어. / 제2조! 냉장고 위칸은 내 생선! / 상관없어.
_title_tail = TITLE_LEN - (B04.e("e1n014") - C04_END)
B06 = Beats(min(0.05, 0.6 - _title_tail))
B06.say("e1n015")
B06.say("e1n016", 0.1)
B06.say("e1n017", 0.12)
B06.say("e1n018", 0.1)
C06_END = B06.end(0.12)


def c06_cam(S, t):
    s16, s17, s18 = B06.s("e1n016"), B06.s("e1n017"), B06.s("e1n018")
    return cams(t, [(0.0, push(WIDE_MASTER, 0.12 + 0.1 * ease(lin(t, 0.0, s16)))),
                    (s16 - 0.05, push(MED_HONEY_SEAT, 0.22 * ease(lin(t, s16, s17)), 0.1)),       # 상관없어 — 푸시인
                    (s17 - 0.05, push(MED_ADELE_TABLE, 0.1 + 0.2 * ease(lin(t, s17 + 0.6, s18)), 0.08)),
                    (s18 - 0.05, push(MED_HONEY_SEAT, 0.2 + 0.25 * ease(lin(t, s18, s18 + 0.9)), 0.13))])  # 두 번째는 더 바짝


def c06_pose(S, t):
    base(S)
    jo = couch_scene(S, t)
    backpack_floor(S)
    water_bowl(S)
    k, c3 = contract(S)
    a, h = S.adele, S.honey
    # 계약서 쾅: 날개에 들고 있다가(0~0.15) 테이블에 탁
    slam = ease(lin(t, 0.0, 0.18))
    S.show(k, (lerp(ADELE_TABLE[0] + 0.12, CONTRACT[0], slam), lerp(ADELE_TABLE[1] - 0.12, CONTRACT[1], slam),
               TABLE_Z + 0.002 + 0.25 * (1 - slam)), (R(-70) * (1 - slam), 0, R(-8)))
    S.place(a, ADELE_TABLE[0], ADELE_TABLE[1], face_dir(0.75, -0.55), TABLE_Z)
    idle(a, t, 1.0)
    HB.look_at(a, HONEY_HEAD_SEAT, 0.7)
    HB.adele_flip(a, "r", up=20, fwd=60, amt=HB.env(t, 0.0, 0.3, fade=0.08))
    S.adele_body(tilt=R(16) * hop(t, 0.05, 0.3, 1.0))
    s15, e15 = B06.T["e1n015"]
    s17, e17 = B06.T["e1n017"]
    # 제1조! — 날개 번쩍 / 이 집 돌은 전부 내 거! — 두 날개로 집 전체를 쓸기
    HB.adele_flip(a, "r", up=150, fwd=10, amt=beat(t, s15 + 0.05, s15 + 0.75))
    sw = beat(t, s15 + 0.75, e15 + 0.1)
    sv = math.sin(math.pi * lin(t, s15 + 0.75, e15))
    HB.adele_flip(a, "l", up=60 + 40 * sv, fwd=30, amt=sw)
    HB.adele_flip(a, "r", up=60 + 40 * sv, fwd=30, amt=sw)
    HB.look_at(a, MED_ADELE_TABLE.loc, sw * 0.6)
    HB.adele_pose_hands_on_hips(a, HB.env(t, e15 + 0.1, s17 + 0.05))
    # 제2조! — 날개 번쩍 / 냉장고 위칸은 내 생선! — 냉장고(화면 오른쪽 앞) 가리킴
    HB.adele_flip(a, "r", up=150, fwd=10, amt=beat(t, s17 + 0.05, s17 + 0.7))
    HB.adele_pose_point(a, "r", (1.9, -1.0, 0.9), beat(t, s17 + 0.7, e17 + 0.1))
    HB.adele_pose_hands_on_hips(a, HB.env(t, e17 + 0.1, None))
    S.expr(a, {"angry": 0.6, "wide": 0.4})
    # 점점 커지는 퍼덕임: 제1조는 한 날개, 제2조는 폴짝 + 두 날개 + 깃털이 선다
    fl2 = beat(t, s17 + 0.05, s17 + 0.7, fade=0.08)
    HB.adele_flip(a, "l", up=140 + 25 * math.sin(t * 34), fwd=10, amt=fl2)
    a.root.location.z += hop(t, s17, 0.28, 0.07) + hop(t, s17 + 0.3, 0.22, 0.04)
    if t > s17:
        S.expr(a, {"shout": 0.8, "wide": 0.2})
    s18_, e18_ = B06.T["e1n018"]
    if t > s18_ + 0.25:     # 두 번째 '상관없어'에 부르르 — 깃털 부풀고 날개 파닥
        fz = ease(lin(t, s18_ + 0.25, s18_ + 0.6))
        adele_puff(S, 0.22 * fz, 0.012 * math.sin(t * 2 * math.pi * 12) * fz)
        HB.adele_flip(a, "l", up=70 + 35 * math.sin(t * 40), fwd=15, amt=fz)
        HB.adele_flip(a, "r", up=70 - 35 * math.sin(t * 40), fwd=15, amt=fz)
        S.expr(a, {"angry": 1.0})
    # 허니: 아델 쪽 한 번도 안 봄 — 꿀단지만. 상관없어 x2 (똑같은 작은 으쓱)
    HB.look_at(h, JAR_LOOK, 1.0)
    h.neck.rotation_euler.z += R(3) * math.sin(t * 0.7)
    for lid in ("e1n016", "e1n018"):
        s, e = B06.T[lid]
        HB.shrug(h, 0.35 * beat(t, s, e + 0.1), side="r")
    S.expr(h, {"deadpan": 1.0})
    # 제2조 동안: 듣지도 않고 발가락에 묻은 꿀을 핥는다 (오른 앞발 → 입, 우물우물)
    lick = HB.env(t, s17 + 0.15, s18_ - 0.12, fade=0.22)
    HB.reach(h, "r", (0.03, -0.14, 0.37), pole=(1.0, 0.2, -0.8), amt=lick)
    if lick > 0.6:
        S.talk_override(h, chew(t, 2.6, 0.05, 0.3))
        h.neck.rotation_euler.x += R(3) * math.sin(t * 2 * math.pi * 2.6)


# c07 — 제3조. 집 안에서…… 꿀 금지. (OOH) → 허니 천천히 고개 → 발톱으로 북 → 씹으며 '없는 조항이야.' (LAUGH) →
#        계약서를 먹어?! (깃털 두 배) / 피자 상자야. (LAUGH) / 그게 원본이야! / 사본도 줘. (BIG)
B07 = Beats(0.1)
B07.say("e1n019")
B07.laugh("ooh", 1.6, hold=0.9)
T07_TURN = (B07.e("e1n019") + 0.05, B07.e("e1n019") + 0.5)
T07_RIP = B07.e("e1n019") + 0.72
B07.say("e1n020")
B07.laugh("laugh", 2.0)
B07.say("e1n021")
B07.say("e1n022", 0.1)
B07.laugh("laugh", 2.0)
B07.say("e1n023")
B07.say("e1n024", 0.12)
B07.laugh("big_laugh", 3.2)
C07_END = B07.end(0.3)

A_COUCH = (-0.97, 1.5)      # c07: 소파 왼쪽 방석 위에 선 아델 (허니 바로 옆)
A_COUCH_Z = COUCH_Z - 0.02
TWO_C07 = Cam((-0.72, 0.34, 0.96), (-0.73, 1.45, 0.82), 28)        # 소파 위 아델 + 허니 투샷 (관객석 정면)
SGL_A_C07 = Cam((-0.66, 0.36, 1.02), (A_COUCH[0] + 0.06, A_COUCH[1], 0.84), 30)
SGL_H_C07 = Cam((-0.88, 0.62, 0.92), (HONEY_SEAT[0] + 0.02, HONEY_SEAT[1], 0.76), 38)
SGL_H2_C07 = Cam((-0.4, 0.6, 0.9), (HONEY_SEAT[0] - 0.02, HONEY_SEAT[1] - 0.05, 0.8), 38)     # 계약서에 안 가리는 허니 싱글


def c07_cam(S, t):
    s20, s21, s22, s23, s24 = (B07.s(k) for k in ("e1n020", "e1n021", "e1n022", "e1n023", "e1n024"))
    return cams(t, [(0.0, push(TWO_C07, 0.1 * ease(lin(t, 0.3, T07_TURN[0])))),
                    # 허니가 천천히 고개를 돌려 띠를 찢어 먹는다 — 허니 싱글, 씹는 동안 계속 밀고 들어감
                    (T07_TURN[0], push(SGL_H_C07, 0.3 * ease(lin(t, T07_TURN[0], s21 - 0.1)), 0.04)),
                    (s21 - 0.05, push(SGL_A_C07, 0.24 * back(lin(t, s21 - 0.05, s21 + 0.3)), 0.1)),   # 깃털 폭발 — 퀵 줌
                    (s22 - 0.05, push(SGL_H2_C07, 0.08 + 0.14 * ease(lin(t, s22, s23)), 0.02)),
                    (s23 - 0.05, push(SGL_A_C07, 0.3, 0.12)),
                    (s24 - 0.05, push(TWO_C07, 0.1 + 0.16 * ease(lin(t, s24, s24 + 1.2))))])


def c07_pose(S, t):
    base(S)
    jo = couch_scene(S, t, jar=False)
    backpack_floor(S)
    water_bowl(S)
    k, c3 = contract(S)
    a, h = S.adele, S.honey
    # ---- 아델: 테이블에서 소파 위(허니 옆)로 폴짝 (0~0.35) → 계약서를 표지판처럼 들고 관객 쪽으로 낭독
    hp = ease(lin(t, 0.0, 0.35))
    px, py = vlerp((-1.05, 0.95), A_COUCH, hp)
    face = cheat_face(A_COUCH, HONEY_SEAT, 1.5)
    S.place(a, px, py, face, lerp(TABLE_Z, A_COUCH_Z, hp) + hop(t, 0.0, 0.35, 0.14))
    s19, e19 = B07.T["e1n019"]
    s23, e23 = B07.T["e1n023"]
    shake = 0.015 * math.sin(t * 40) * beat(t, s23, e23)
    # 계약서: 아델 오른쪽(허니 쪽) 옆에 표지판처럼 — 글씨 면이 관객 쪽, 제3조 띠가 아래
    # (가슴 아래로 낮춰 들어 아델 얼굴과 허니 얼굴이 가리지 않게; '꿀 금지'에서 허니 쪽으로 쑥 내민다)
    shove = beat(t, e19 - 0.75, T07_RIP + 0.5, fade=0.2)
    S.show(k, (0.0 + 0.12 * shove + shake, -0.17 - 0.02 * shove, 0.27 + 0.01 * math.sin(t * 3)),
           (R(90), 0, R(-8 - 10 * shove)), parent=a.body, scale=0.75)
    HB.adele_flip_dir(a, "r", (0.35, -0.7, 0.2))
    HB.adele_flip_dir(a, "l", (0.6, -0.75, 0.25), amt=1 - beat(t, s19 + 0.9, e19 + 0.1))
    # 꿀 금지 — 왼 날개로 허니의 꿀단지를 콕
    HB.adele_pose_point(a, "l", (HONEY_SEAT[0], HONEY_SEAT[1] - 0.2, 0.55), beat(t, e19 - 0.75, e19 + 0.15), look=False)
    lean = beat(t, s19 + 0.9, e19 + 0.2, fade=0.3)
    S.adele_body(tilt=R(6) * lean)
    HB.look_at(a, HONEY_HEAD_SEAT if t > s19 + 0.9 else TWO_C07.loc, 1.0)
    if t >= T07_RIP:
        contract_torn(S, k, c3)
    S.expr(a, {"smug": 1.0} if t < T07_RIP else {"shock": 1.0})
    # 계약서를 먹어?! — 깃털 전부 곤두서 두 배로
    s21, e21 = B07.T["e1n021"]
    puff = back(lin(t, s21 - 0.1, s21 + 0.15)) * (1 - ease(lin(t, e21 + 0.2, e21 + 0.9)) * 0.75)
    if t > s21 - 0.1:
        adele_puff(S, puff * 0.6, 0.02 * math.sin(t * 2 * math.pi * 13) * puff)
        S.expr(a, {"scream": 0.8, "angry": 0.3} if t < e21 + 0.15 else {"angry": 0.7, "shock": 0.3})
        HB.look_at(a, HONEY_HEAD_SEAT, 1.0)
        a.root.location.z += hop(t, s21 - 0.1, 0.3, 0.08)
    if t > s23 - 0.05:
        S.expr(a, {"shout": 1.0})
        # 그게 원본이야! — 제자리에서 콩콩 뛰며 왼 날개로 계약서를 탁탁 침
        a.root.location.z += 0.05 * abs(math.sin((t - s23) * math.pi * 3.2)) * beat(t, s23, e23 + 0.1)
        HB.adele_flip(a, "l", up=75 + 45 * math.sin(t * 30), fwd=40, amt=beat(t, s23, e23 + 0.1, fade=0.08))
    if t > B07.s("e1n024") + 0.3:
        S.expr(a, {"shock": 0.6, "deadpan": 0.4})
    # ---- 허니: 오른팔로 꿀단지 안고. 제3조 동안 단지만 → 천천히 고개 → 왼발톱으로 띠를 북 → 입으로 → 씹음
    lap_jar(S, h, jo, left=False)
    HB.reach(h, "l", (-0.075, -0.17, 0.07), pole=(0.45, 0.25, -1.0), amt=1.0)
    turn = ease(lin(t, *T07_TURN))
    HB.look_at(h, JAR_LOOK, 1 - turn)
    S.bpy.context.view_layer.update()
    kw = k.matrix_world
    from mathutils import Vector
    c3w = kw @ Vector((0.13, -0.15, 0.03))          # 띠 오른쪽 끝 (허니 쪽)
    HB.look_at(h, tuple(c3w) if t < T07_RIP + 0.3 else (A_COUCH[0], A_COUCH[1], 1.0), turn)
    reach = HB.env(t, T07_TURN[1] - 0.05, T07_RIP + 0.08, fade=0.15)
    HB.lean(h, reach, 10)
    reach_world(h, "l", tuple(c3w), reach, pole=(1.0, 0.3, -0.6))
    to_mouth = HB.env(t, T07_RIP + 0.05, T07_RIP + 0.45, fade=0.12)
    HB.reach(h, "l", (-0.02, -0.13, 0.36), pole=(1.0, 0.2, -0.8), amt=to_mouth)
    if T07_RIP <= t < T07_RIP + 0.42:
        scrap(S, (0, -0.02, -0.03), parent=h.hand_l, rot=(R(90), 0, 0))
    s22, e22 = B07.T["e1n022"]
    HB.shrug(h, 0.6 * beat(t, s22, e22 + 0.15), side="l")
    # 사본도 줘. — 빈 앞발을 아델 쪽으로 내밂 (손바닥 위)
    s24, e24 = B07.T["e1n024"]
    give = HB.env(t, s24 - 0.05, None, fade=0.25)
    reach_world(h, "l", (A_COUCH[0] + 0.25, A_COUCH[1] - 0.18, 0.72), give, pole=(1.0, -0.2, -1.0), roll=R(80))
    if t > s24 - 0.05:
        HB.look_at(h, (A_COUCH[0], A_COUCH[1], 1.0), 1.0)
    S.expr(h, {"deadpan": 1.0})
    chewing = T07_RIP + 0.3 < t < B07.s("e1n021") + 0.6
    if chewing and not (B07.s("e1n020") < t < B07.e("e1n020")):
        S.talk_override(h, chew(t, 2.6, 0.12, 0.5))
    if chewing:      # 씹기: 턱만이 아니라 머리 전체가 우물우물 (볼 불룩)
        cw = math.sin(t * 2 * math.pi * 2.6)
        h.neck.rotation_euler.x += R(4) * cw
        h.neck.rotation_euler.y += R(3) * math.sin(t * 2 * math.pi * 1.3)
        h.neck.scale = (1 + 0.035 * abs(cw), 1, 1 - 0.02 * abs(cw))
    if abs(t - (B07.s("e1n021") + 0.6)) < 0.12:     # 꿀꺽
        h.neck.rotation_euler.x += R(10)


# ================================================================ c08 — 래리 창문 진입
# 창문 덜컥 → 노크 없이 비상계단에서 래리 '좋은 물건 들어왔어요~!' (APPLAUSE+WHOO) → 누구야?! 노크는?! → 옆집 래리. 노크는 유료야. (LAUGH)
B08 = Beats(0.45)
B08.say("e1n025")
B08.laugh("applause", 2.0, hold=0.55)
B08.cue(B08.e("e1n025") + 0.05, "whoo", 1.3)
B08.say("e1n026")
B08.say("e1n027", 0.1)
B08.laugh("laugh", 2.0)
C08_END = B08.end(0.25)
T08_POP = (0.12, 0.42)          # 창 아래에서 쏙
T08_SILL = (0.42, 0.67)        # 창턱 위로
T08_DOWN = (B08.s("e1n027") - 0.25, B08.s("e1n027") + 0.15)
L08_IN = (0.85, 1.55)          # 창턱에서 뛰어내린 자리 (라디에이터 앞)

SGL_A_C08 = Cam((-0.62, 0.12, 0.98), (ADELE_TABLE[0] + 0.02, ADELE_TABLE[1], 0.8), 36)
LARRY_MED = Cam((0.6, 0.78, 0.68), (0.84, 1.58, 0.48), 32)


def c08_cam(S, t):
    return cams(t, [(0.0, CAM_WIN), (B08.s("e1n026") - 0.05, SGL_A_C08), (B08.s("e1n027") - 0.1, LARRY_MED)])


def c08_pose(S, t):
    rattle = 0.006 * math.sin(t * 70) * (0.0 < t < 0.2)
    base(S, window=max(0.0, ease(lin(t, 0.15, 0.45)) + rattle))
    couch_scene(S, t)
    backpack_floor(S)
    water_bowl(S)
    k, c3 = contract(S)
    contract_torn(S, k, c3)
    S.show(k, (CONTRACT[0], CONTRACT[1], TABLE_Z + 0.002), (0, 0, R(-8)))
    h, a, L = S.honey, S.adele, S.larry
    s25, e25 = B08.T["e1n025"]
    # ---- 래리: 창턱 밖에서 쏙 → 창턱 위로 → 두 팔 활짝 (캐치프레이즈) → 관객석에 손 키스 → 뛰어내림 → 노크는 유료야
    if t < T08_SILL[0]:
        HB.larry_upright(S, L, WIN_OUT[0], WIN_OUT[1], 0.0)
        L.root.location.z = lerp(-0.25, 0.42, back(lin(t, *T08_POP), 1.2))
        larry_arms(S, "l", (-30, 0, 0), (-60, 0, 0))
        larry_arms(S, "r", (-30, 0, 0), (-60, 0, 0))
    elif t < T08_DOWN[0]:
        x = ease(lin(t, *T08_SILL))
        px, py = vlerp(WIN_OUT, WIN_SILL, x)
        HB.larry_upright(S, L, px, py, face_dir(-0.25, -1))
        L.root.location.z = lerp(0.42, SILL_Z, x) + hop(t, T08_SILL[0], 0.25, 0.1)
        wide = back(lin(t, s25 + 0.1, s25 + 0.4)) * (1 - ease(lin(t, e25 + 0.2, e25 + 0.5)))
        larry_arms_wide(S, wide)
        if t > e25 + 0.2:   # 박수에 손 키스
            kiss = HB.env(t, e25 + 0.25, T08_DOWN[0], fade=0.15)
            larry_arms(S, "r", (lerp(40, -110, kiss), -20, 0), (lerp(-70, -60, kiss), 0, 0))
            larry_arms(S, "l", (40, 10, 0), (-70, 0, 0))
        L.neck.rotation_euler.z = R(-6) + R(6) * math.sin(t * 3)
    else:
        x = ease(lin(t, *T08_DOWN))
        px, py = vlerp(WIN_SILL, L08_IN, x)
        HB.larry_upright(S, L, px, py, cheat_face(L08_IN, (A_FLOOR[0], A_FLOOR[1]), 0.6))
        L.root.location.z = lerp(SILL_Z, 0.0, x) + hop(t, T08_DOWN[0], T08_DOWN[1] - T08_DOWN[0], 0.18)
        larry_stand_arms(S)
        s27, e27 = B08.T["e1n027"]
        # '노크는 유료야' — 손바닥 내밀기 (돈 내)
        pay = beat(t, s27 + 0.8, e27 + 0.2)
        larry_arms(S, "r", (lerp(40, -55, pay), -15, 0), (lerp(-70, -20, pay), 0, 0))
        L.neck.rotation_euler.z = R(-8) + R(4) * math.sin(t * 2.5)
    S.expr(h, "deadpan")
    # ---- 허니: 소파에서 꿀 — 창 쪽은 보지도 않음 (리스너: 고개만 살짝)
    HB.look_at(h, JAR_LOOK, 1.0)
    # ---- 아델: 테이블 위 (찢긴 계약서 옆) → 창 소리에 돌아봄 → 누구야?! 노크는?! (날개 삿대질) → 바닥으로 폴짝
    s26, e26 = B08.T["e1n026"]
    hopd = ease(lin(t, e26 + 0.05, e26 + 0.4))
    px, py = vlerp(ADELE_TABLE, (A_FLOOR[0] - 0.05, A_FLOOR[1] + 0.2), hopd)
    S.place(a, px, py, cheat_face(ADELE_TABLE, (1.1, 2.3), 0.9), lerp(TABLE_Z, 0.0, hopd) + hop(t, e26 + 0.05, 0.35, 0.12))
    lx = L.root.location
    HB.look_at(a, (lx.x, lx.y, lx.z + 0.5), ease(lin(t, 0.2, 0.5)))
    S.expr(a, {"shock": 1.0} if t < s26 else {"angry": 1.0})
    HB.adele_pose_point(a, "r", (lx.x, lx.y, lx.z + 0.4), beat(t, s26, e26), look=False)
    adele_puff(S, 0.15 * HB.env(t, s26, e26 + 0.3), 0.0)


# ================================================================ c09 — 돌 세척 판매 (중고거래)
# 오늘의 특가! 수제 자갈, 세척 완료. / ……그거 내 돌이야? / 지금은 매물이야.(L) / 방금 내 가방에서 꺼냈잖아! /
# 그러니까 직거래지.(L) / ……얼마야? / 생선 한 마리. 네고 사절. / (정어리 내밂) ……쿨거래.(L)
B09 = Beats(0.35)
B09.say("e1n028")
B09.say("e1n029", 0.12)
B09.say("e1n030", 0.1)
B09.laugh("laugh", 2.0)
B09.say("e1n031")
B09.say("e1n032", 0.1)
B09.laugh("laugh", 2.0)
B09.say("e1n033")
B09.say("e1n034", 0.1)
B09.say("e1n035", 0.15)
B09.laugh("laugh", 2.2)
C09_END = B09.end(0.25)
T09_GRAB = (0.0, 0.35)                                         # 배낭에서 돌 하나 쓱
T09_SCRUB = (0.45, B09.e("e1n028") - 0.3)                      # 물그릇에 싹싹
T09_PAY = (B09.e("e1n034") - 0.15, B09.e("e1n034") + 0.35)     # 정어리 건넴
T09_GIVE = (B09.e("e1n034") + 0.3, B09.s("e1n035") + 0.2)      # 돌 받음

TRADE_TWO = Cam((-0.66, -1.0, 0.6), (-0.64, 0.4, 0.46), 29)                  # 아델·배낭·래리 + 뒤 소파 허니
SGL_A_TRADE = Cam((-0.52, -0.62, 0.62), (A_FLOOR[0] + 0.05, A_FLOOR[1], 0.44), 32)
SGL_L_TRADE = Cam((-0.78, -0.55, 0.6), (L_TRADE[0] - 0.02, L_TRADE[1], 0.42), 32)


def c09_cam(S, t):
    return cams(t, [(0.0, TRADE_TWO), (B09.s("e1n029") - 0.05, SGL_A_TRADE), (B09.s("e1n030") - 0.05, SGL_L_TRADE),
                    (B09.s("e1n031") - 0.05, SGL_A_TRADE), (B09.s("e1n032") - 0.05, SGL_L_TRADE),
                    (B09.s("e1n033") - 0.05, TRADE_TWO)])


def wash_peb(S):
    return S.prop("pebble", key="ep1_wpeb", seed=77, size=0.042)


def c09_pose(S, t):
    base(S)
    couch_scene(S, t)
    backpack_floor(S)
    bowl = water_bowl(S)
    k, c3 = contract(S)
    contract_torn(S, k, c3)
    S.show(k, (CONTRACT[0], CONTRACT[1], TABLE_Z + 0.002), (0, 0, R(-8)))
    h, a, L = S.honey, S.adele, S.larry
    peb = wash_peb(S)
    sard = S.prop("sardine")
    # ---- 래리: 배낭에서 하나 쓱(0~0.35) → 물그릇 앞 쪼그려 싹싹 → 보석상처럼 들어 보임 → 정어리 받고 돌 넘김
    L_TURN = cheat_face(L_TRADE, A_FLOOR, 0.55)
    HB.larry_upright(S, L, L_TRADE[0], L_TRADE[1], L_TURN)
    larry_stand_arms(S)
    grab = HB.env(t, T09_GRAB[0], T09_GRAB[1] + 0.1, fade=0.15)
    larry_arms(S, "r", (lerp(40, 10, grab), lerp(-10, 40, grab), 0), (lerp(-70, -20, grab), 0, 0))
    crouch = HB.env(t, T09_SCRUB[0] - 0.1, T09_SCRUB[1] + 0.15, fade=0.2)
    if crouch > 0.01:
        S.L.larry_pose(L, 1.0 - 0.45 * crouch)
        L.root.rotation_euler.z = lerp(L_TURN, face_dir(0.3, -1), crouch)
        sc = math.sin(t * 2 * math.pi * 4.5) * HB.env(t, T09_SCRUB[0], T09_SCRUB[1])
        larry_arms(S, "l", (lerp(40, 10, crouch) + 12 * sc, 15, 0), (lerp(-70, -20, crouch), 0, 0))
        larry_arms(S, "r", (lerp(40, 10, crouch) - 12 * sc, -15, 0), (lerp(-70, -20, crouch), 0, 0))
    show = HB.env(t, T09_SCRUB[1] + 0.15, T09_PAY[1], fade=0.2)
    if show > 0.01:
        larry_arms(S, "r", (lerp(40, -100, show), -20 * show, 0), (lerp(-70, -40, show), 0, 0))
    has_peb = t < T09_GIVE[0] + 0.15
    if has_peb:
        S.show(peb, (0, -0.01, -0.012), (0, 0, 0), parent=L.hand_r)
    L.neck.rotation_euler.z = R(-8) + R(4) * math.sin(t * 2.5)
    # 생선 한 마리. 네고 사절. — 왼손 손가락 하나 / 정어리 받기
    s34, e34 = B09.T["e1n034"]
    larry_arms(S, "l", (lerp(40, -60, beat(t, s34, T09_PAY[0])), 20, 0), (-50, 0, 0))
    if t > T09_PAY[1]:
        larry_arms(S, "l", (-20, 15, 0), (-60, 0, 0))
        S.show(sard, (0, -0.01, -0.02), (R(90), 0, 0), parent=L.hand_l)
    if T09_GIVE[0] - 0.1 < t:
        give = HB.env(t, T09_GIVE[0] - 0.1, T09_GIVE[1] + 0.2, fade=0.2)
        larry_arms(S, "r", (lerp(40, -60, give), -10, 0), (lerp(-70, -30, give), 0, 0))
    if t > C09_END - 0.5:       # 퇴장하며 돌아섬 (다음 컷 창문)
        L.root.rotation_euler.z = lerp(L.root.rotation_euler.z, face_dir(0.6, 1), ease(lin(t, C09_END - 0.5, C09_END)))
    # ---- 아델: 왼쪽에서. 돌을 보고 황홀 → 화남 → 부들부들 → 정어리 내밂 → 돌 꼭 끌어안음 (패배 인정)
    S.place(a, A_FLOOR[0], A_FLOOR[1], cheat_face(A_FLOOR, L_TRADE, 0.6))
    S.bpy.context.view_layer.update()
    pp = peb.matrix_world.translation if has_peb else S.world(a.body)
    HB.look_at(a, (pp.x, pp.y, pp.z) if has_peb else (L_TRADE[0], L_TRADE[1], 0.5), 1.0)
    s29, e29 = B09.T["e1n029"]
    s31, e31 = B09.T["e1n031"]
    s33, e33 = B09.T["e1n033"]
    want = beat(t, s29 - 0.2, e29 + 0.3, fade=0.3)
    HB.adele_flip_dir(a, "r", (0.6, -0.8, 0.25), amt=want)
    HB.adele_flip(a, "l", up=20, fwd=40, amt=want)
    S.adele_body(tilt=R(12) * want)
    # 방금 내 가방에서 꺼냈잖아! — 배낭 가리킴
    HB.adele_pose_point(a, "r", (BP_FLOOR[0], BP_FLOOR[1], 0.2), beat(t, s31 + 0.1, e31 + 0.1), look=False)
    # 그러니까 직거래지 → 얼마야? 부들부들
    shake = math.sin(t * 2 * math.pi * 11) * HB.env(t, B09.e("e1n032"), T09_PAY[0] + 0.1)
    S.adele_body(roll=R(3) * shake)
    HB.adele_pose_arms_crossed(a, HB.env(t, B09.e("e1n032") + 0.05, T09_PAY[0] - 0.2))
    # 정어리 내밂 (부리에 물고 이를 악물고)
    offer = HB.env(t, T09_PAY[0] - 0.35, T09_PAY[1], fade=0.2)
    if t < T09_PAY[1]:
        if t > T09_PAY[0] - 0.4:
            S.show(sard, (0, -0.15, -0.02), (0, 0, R(90)), parent=a.head)
        S.adele_body(tilt=R(16) * offer)
    hug = HB.env(t, T09_GIVE[1] - 0.1, None, fade=0.3)
    if t > T09_GIVE[0] + 0.15:
        HB.adele_pose_arms_crossed(a, hug)
        S.show(peb, (0, -0.19, 0.3), (0, 0, 0), parent=a.body)
        a.head.rotation_euler.x += R(10) * hug
    if t < s29 - 0.2:
        S.expr(a, {"deadpan": 1.0})
    elif t < e29 + 0.2:
        S.expr(a, {"wide": 1.0})
    elif t < T09_PAY[0]:
        S.expr(a, {"angry": 1.0})
    else:
        S.expr(a, {"angry": 0.3, "sleepy": 0.4, "deadpan": 0.3})
    # ---- 허니: 뒤 소파에서 꿀단지 — 가끔 흘끔 (보고는 있다)
    lx = L.root.location
    glance = HB.env(t, 0.1, 1.2) + HB.env(t, C09_END - 1.0, None)
    HB.look_at(h, JAR_LOOK, 1.0)
    HB.look_at(h, (lx.x, lx.y, 0.4), glance)
    S.expr(h, "deadpan")


# ================================================================ c10 — 래리 퇴장, 등 뒤로 돌 두 개 더
# (창턱에서 등 뒤로 슬쩍) 두 개 더 가져갔어. (허니, 보지도 않고) / 그거 내 돌이야!! → 창문 쾅 (LAUGH)
B10 = Beats(0.35)
B10.say("e1n036")
B10.say("e1n037", 0.12)
T10_SLAM = B10.e("e1n037") + 0.02
B10.laugh("laugh", 2.2, at=T10_SLAM + 0.05)
C10_END = round(T10_SLAM + 0.4, 3)

WIN_C10 = Cam((0.55, 0.95, 0.92), (1.12, 2.55, 0.9), 36)
SGL_H_C10 = Cam((-0.25, 0.62, 0.92), (HONEY_SEAT[0] - 0.02, HONEY_SEAT[1], 0.74), 42)
SGL_A_C10 = Cam((-0.6, -0.6, 0.62), (A_FLOOR[0] + 0.04, A_FLOOR[1], 0.46), 32)


def c10_cam(S, t):
    return cams(t, [(0.0, WIN_C10), (B10.s("e1n036") + 0.55, SGL_H_C10), (B10.s("e1n037") - 0.05, SGL_A_C10),
                    (T10_SLAM - 0.08, WIN_C10)])


def c10_pose(S, t):
    shut = ease(lin(t, T10_SLAM - 0.12, T10_SLAM))
    base(S, window=(1.0 - shut) + (0.01 * math.sin(t * 80) * math.exp(-(t - T10_SLAM) * 8) if t > T10_SLAM else 0.0))
    couch_scene(S, t)
    backpack_floor(S)
    water_bowl(S)
    k, c3 = contract(S)
    contract_torn(S, k, c3)
    S.show(k, (CONTRACT[0], CONTRACT[1], TABLE_Z + 0.002), (0, 0, R(-8)))
    h, a, L = S.honey, S.adele, S.larry
    sard = S.prop("sardine")
    p1 = S.prop("pebble", key="ep1_steal1", seed=31, size=0.038)
    p2 = S.prop("pebble", key="ep1_steal2", seed=32, size=0.035)
    # ---- 래리: 창턱 위로 (0~0.35) → 관객 쪽 보며 등 뒤로 돌 두 개를 주머니에 슬쩍 → 창 밖으로 쏙
    if t < 0.35:
        x = ease(lin(t, 0.0, 0.35))
        px, py = vlerp((WIN_FLOOR[0] - 0.1, WIN_FLOOR[1] + 0.2), WIN_SILL, x)
        HB.larry_upright(S, L, px, py, face_dir(0.1, 1))
        L.root.location.z = lerp(0.0, SILL_Z, x) + hop(t, 0.0, 0.35, 0.15)
        larry_stand_arms(S)
        out = 0.0
    else:
        out = ease(lin(t, B10.s("e1n037") - 0.25, B10.s("e1n037") + 0.15))
        px, py = vlerp(WIN_SILL, WIN_OUT, out)
        HB.larry_upright(S, L, px, py, lerp(face_dir(0.15, -1), face_dir(0.0, 1) - 2 * math.pi, out))
        L.root.location.z = SILL_Z - 0.05 * out
        sneak = HB.env(t, 0.4, B10.s("e1n037") - 0.2, fade=0.2)
        larry_arms(S, "l", (-20, 15, 0), (-60, 0, 0))
        larry_arms(S, "r", (lerp(40, 80, sneak), -25, 0), (lerp(-70, -10, sneak), 0, 0))     # 등 뒤 주머니로
        L.neck.rotation_euler.z = R(-20) * sneak       # 카메라 흘끔 (시치미)
    S.show(sard, (0, -0.01, -0.02), (R(90), 0, 0), parent=L.hand_l)
    if t < B10.s("e1n036") + 0.4:
        S.show(p1, (0, -0.01, -0.01), (0, 0, 0), parent=L.hand_r)
        S.show(p2, (0.02, -0.01, 0.01), (0, 0, 0), parent=L.hand_r)
    # ---- 허니: 소파에서 꿀단지에 코 박고 (보지도 않고)
    HB.look_at(h, JAR_LOOK, 1.0)
    h.neck.rotation_euler.x += R(6)
    S.expr(h, {"deadpan": 0.6, "sleepy": 0.4})
    # ---- 아델: 돌을 꼭 끌어안고 행복 → 두 개 더? → 그거 내 돌이야!! (날개 퍼덕)
    S.place(a, A_FLOOR[0], A_FLOOR[1], cheat_face(A_FLOOR, (1.1, 2.5), 1.6))
    peb = wash_peb(S)
    S.show(peb, (0, -0.19, 0.3), (0, 0, 0), parent=a.body)
    s37, e37 = B10.T["e1n037"]
    HB.adele_pose_arms_crossed(a, 1 - HB.env(t, s37 - 0.1, None, fade=0.12))
    HB.adele_pose_flail(a, t, HB.env(t, s37 - 0.05, None, fade=0.12), hz=6)
    HB.look_at(a, (1.1, 2.5, 0.9), 0.6 * ease(lin(t, s37 - 0.3, s37)))
    S.expr(a, {"smug": 0.5, "wide": 0.5} if t < B10.e("e1n036") else {"angry": 0.6, "shock": 0.4})


# ================================================================ c11 — 범퍼: 브라운스톤 외경(낮) + 베이스 스팅, '보안 1단계!' 프리랩
B11 = Beats(0.18)
B11.say("e1n038")
C11_END = B11.end(0.15)


CUTS = [
    # ---------------- 콜드오픈
    Cut("c01", C01_END, c01_pose, c01_cam, lines=B01.lines, cues=B01.cues,
        sfx=[(0.0, "door_slam"), (T01_FALL + 0.25, "thud"), (T01_FALL + 0.35, "flap")],
        note="현관 쾅 → 아델 입장(박수) '안녕, 브루클린!' → 인사하다 배낭 무게로 발라당 → 버둥 '괜찮아! 계획된 거야!'"),
    Cut("c02", C02_END, c02_pose, c02_cam, lines=B02.lines, cues=B02.cues,
        sfx=[(T02_B0, "creak"), (T02_B1, "wood_crack"), (T02_PECK[0] + 0.15, "peck"), (T02_PECK[0] + 0.5, "peck")],
        note="벌떡 → 발밑 마루 불룩 → 쩍 → 회백색 '돌' → '……그거 내 돌이야? 역대급이야.' 톡톡"),
    Cut("c03", C03_END, c03_pose, c03_cam, lines=B03.lines, cues=B03.cues,
        sfx=[(0.3, "chew", 1.8), (B03.s("e1n006"), "squawk"), (B03.s("e1n006") + 0.05, "flap"),
             (T03_SINK[0] + 0.05, "slide_down")],
        note="'돌' 눈 뜸 = 허니 / 노크는 그렇게… (BIG) / 꽈아아악! 넌 뭐야?! / 룸메이트. / 문으로 와! / 문은 느려. → 쏙"),
    Cut("c04", C04_END, c04_pose, c04_cam, lines=B04.lines, cues=B04.cues,
        sfx=[(T04_THUMP[0], "thud"), (T04_THUMP[0] + 0.25, "thud")],
        note="부동산 전단 낭독 → 천장 쿵쿵 'Hey! 소음!' → 슬로 턴 '……부동산 사기야.' (BIG) / 타이틀 위 V.O."),
    # ---------------- 1막 — 조항
    Cut("c06", C06_END, c06_pose, c06_cam, lines=B06.lines, cues=B06.cues,
        sfx=[(0.17, "box_thud")], note="피자 상자 계약서 쾅 / 제1조 / 상관없어 / 제2조 / 상관없어"),
    Cut("c07", C07_END, c07_pose, c07_cam, lines=B07.lines, cues=B07.cues,
        sfx=[(T07_RIP, "rip", 0.4), (T07_RIP + 0.4, "chew", 1.6), (B07.s("e1n021") + 0.55, "gulp")],
        note="제3조 꿀 금지 (OOH) → 허니 천천히 고개, 발톱으로 북 → 없는 조항이야 / 계약서를 먹어?! / 피자 상자야 / 원본 / 사본도 줘 (BIG)"),
    Cut("c08", C08_END, c08_pose, c08_cam, lines=B08.lines, cues=B08.cues,
        sfx=[(0.12, "window_slide"), (T08_DOWN[1] - 0.05, "thud")],
        note="창문 덜컥 → 래리 '좋은 물건 들어왔어요~!' (APPLAUSE+WHOO) / 누구야?! 노크는?! / 노크는 유료야"),
    Cut("c09", C09_END, c09_pose, c09_cam, lines=B09.lines, cues=B09.cues,
        sfx=[(T09_SCRUB[0], "scrub", T09_SCRUB[1] - T09_SCRUB[0])],
        note="래리가 아델 배낭의 돌을 물그릇에 세척해 판매 → 매물 → 직거래 → 생선 한 마리 → 쿨거래"),
    Cut("c10", C10_END, c10_pose, c10_cam, lines=B10.lines, cues=B10.cues,
        sfx=[(T10_SLAM, "window_slide"), (T10_SLAM + 0.02, "thud")],
        note="래리 창턱에서 등 뒤로 돌 두 개 더 슬쩍 / 두 개 더 가져갔어 / 그거 내 돌이야!! → 창문 쾅"),
    bumper_cut("c11", "day", lines=B11.lines, dur=C11_END, note="범퍼: 브라운스톤 외경(낮) + 스팅 / '보안 1단계!' 프리랩"),
]

# ---- 2막 이후 (ep1_part2.py). 거기 같은 id 의 컷이나, c11 범퍼의 프리랩 대사('보안 1단계!')를 가진 컷이 있으면 그쪽을 쓴다.
try:
    from ep1_part2 import CUTS as _P2
    _ids = {c.id for c in _P2}
    _p2_lines = {lid for c in _P2 for lid, _ in c.lines}
    CUTS = [c for c in CUTS if c.id not in _ids and not (c.id == "c11" and "e1n038" in _p2_lines)] + list(_P2)
except ImportError as _e:     # 파트 2 없이 단독 테스트 가능 (모듈은 있는데 깨졌으면 경고)
    if not (isinstance(_e, ModuleNotFoundError) and getattr(_e, "name", None) == "ep1_part2"):
        print("WARNING: ep1_part2 not loaded:", repr(_e))
