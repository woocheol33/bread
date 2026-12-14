"""5화 — The One With the Pebble (조약돌 고백). 컷 정의 (engine.py 가 렌더) — 1부: 콜드오픈 + 타이틀 + 1막.

대본: /home/user/dejalal/series/ep5.md (새 대본, 대사 id e5n001~e5n100).
컷 id = 대본 컷 리스트 번호: c01~c03 콜드오픈 → 타이틀(TITLE_AFTER="c03", 내레이션 e5n013 은 c03 끝 뒤에 얹음)
→ 1막 c05~c13 (이 파일). 범퍼 1(대본 컷 14)부터 끝까지는 ep5_part2.py 의 CUTS 를 맨 끝에서 붙인다.

★ 페이싱: 대사 시작 시각은 손으로 적지 않는다. 아래 PLAN 을 _layout() 이 실제 음성 길이(CLOCK.dur)로 펼쳐
   T[lid] = (컷 안 시작, 컷 안 끝) 을 만들고, 포즈/카메라는 모두 T 를 기준으로 움직인다.
   간격 상수: G(보통 0.15) / GL(웃음 뒤 0.65) / GB(큰 웃음 뒤 0.9) / GA(박수 뒤 0.8) / GO(오오 뒤 0.6).
   ep5_part2 도 같은 도구를 쓰면 된다:  from ep5_cuts import layout, G, GL, GB, GA, GO
       P2 = layout([("c14", [("L", "e5n045", 0.7), ("C", "laugh", 1.8), ...], 0.3), ...], prev_tail=0.5)
       P2["c14"] -> dict(lines=[...], cues=[...], dur=..., T={lid: (s, e)})   (전역 T 에도 합쳐짐)
   1부 마지막 컷 c13 의 꼬리(마지막 웃음 큐 뒤 여백)는 PART1_TAIL 초 — 2부 첫 대사 간격 계산에 쓴다.

세트/소품: setup(S) → ep5_assets.build_all(S) + 이 파일의 _build_extras(S):
  S.extra["remote"]        TV 리모컨 (원점=가운데, 길이 Y)
  S.extra["ant_bag"]       'ANTARCTICA' 라벨 조약돌 봉지 (원점=봉지 바닥, 라벨 -Y)
  S.extra["rent_sign_ko"]  골판지 팻말 "월세 $5 / 맨해튼 직통" + 나무젓가락 (원점=젓가락 아래 끝, 글씨 -Y).
                           ★ 태그(아델이 구멍에 빨려 들어가는 컷)에서도 이 팻말을 쓸 것 (영문 rent_sign 대신)
  S.extra["poop_drops"]    도로시 포물선용 흰 방울 40개 (poop_arc() 로 표시)
  S.extra["ep5_key"]       관객석 정면 소프트박스 (key_light(S) 가 낮/밤 세기 맞춤; apt() 가 매 컷 호출)
  수배 전단(S.extra["wanted"])은 "$500 REWARD" 로 고쳐 동물원 바위벽 ZOO_POSTER 에 붙인다(c03).
공용 자리/카메라 도구: apt(), couch_honey(), two_cam(), single(), cheat_face(), idle(), chew(), says()
  H_SEAT/H_SEAT_Z/H_TURN (소파 허니), HONEY_HEAD, SPOT_A (테이블 끝 아델), A8 (1막 후반 아델),
  L_SPOT (래리), LAP_CO/LAP_TURN (콜드오픈 노트북), DIG/HOLE (마루 구멍), PILE (테이블 조약돌 더미).
"""
import math
import random
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, waddle, trot, hop, wobble, LineClock, mouth
import honey_biped as HB

R = math.radians
EP = 5
TITLE = "The One With the Pebble"
TITLE_KO = "5화 · 조약돌 고백"
LINES = "/home/user/dejalal/build/ep5/lines.json"
NEED_LARRY = True
BIPED = True
TITLE_AFTER = "c03"
CLOCK = LineClock(EP, LINES)


def _X():
    import ep5_assets as X
    return X


# ================================================================ 페이싱 (대사 배치)
G, GL, GB, GA, GO = 0.1, 0.55, 0.8, 0.7, 0.55
T = {}            # lid -> (컷 안 시작, 끝)
CUT_OF = {}       # lid -> cut id
_CUT_LINES = {}   # cut id -> [(lid, s, e, speaker)]


def layout(plan, prev_tail=0.0):
    """plan: [(cut_id, items, tail) 또는 (cut_id, items, tail, fresh)].
    items: ("L", lid, gap)  — 직전 대사 끝 + gap 에서 시작 (컷의 첫 대사는 '이전 컷 마지막 대사 끝' 기준;
                               fresh=True 면 컷 시작 기준)
           ("C", kind, dur[, dt]) — 반응 큐: 직전 대사 끝 + dt(기본 0)
           ("S", name, dt[, dur]) — 효과음: 직전 대사 끝 + dt (대사가 아직 없으면 컷 시작 + dt)
    tail: 마지막 대사 끝 뒤 컷 여백. 반환 {cut_id: dict(lines, cues, sfx, dur, T)}."""
    out = {}
    carry = prev_tail
    for spec in plan:
        cid, items, tail = spec[:3]
        fresh = spec[3] if len(spec) > 3 else False
        lines, cues, sfx, loc = [], [], [], {}
        cur = None
        for it in items:
            k = it[0]
            if k == "L":
                _, lid, gap = it
                s = (gap if fresh else gap - carry) if cur is None else cur + gap
                assert s >= 0.0, (cid, lid, s)
                d = CLOCK.dur(lid)
                lines.append((lid, round(s, 3)))
                loc[lid] = (s, s + d)
                cur = s + d
            elif k == "C":
                dt = it[3] if len(it) > 3 else 0.0
                cues.append((round((cur or 0.0) + dt, 3), it[1], it[2]))
            elif k == "S":
                e = [round((cur or 0.0) + it[2], 3), it[1]] + list(it[3:])
                sfx.append(tuple(e))
        dur = round((cur or 0.0) + tail, 3)
        carry = tail
        out[cid] = dict(lines=lines, cues=cues, sfx=sfx, dur=dur, T=loc)
        T.update(loc)
        for lid in loc:
            CUT_OF[lid] = cid
        _CUT_LINES[cid] = [(lid, loc[lid][0], loc[lid][1], CLOCK.speaker(lid)) for lid, _ in lines]
    return out


def says(cid, who, t, pad=0.0):
    """컷 cid 에서 who 가 t 에 말하는 중인가."""
    for lid, s, e, sp in _CUT_LINES.get(cid, ()):
        if sp == who and s - pad <= t <= e + pad:
            return True
    return False


def s_(lid):
    return T[lid][0]


def e_(lid):
    return T[lid][1]


# ================================================================ 공용 연기 도구
def cheat_face(p, q, k=0.85):
    """p 에 선 캐릭터가 q 를 보되 카메라(-Y) 쪽으로 3/4 치팅한 방향(라디안)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy) or 1.0
    return face_dir(dx / n, dy / n - k)


def idle(rig, t, seed=0.0, amt=1.0):
    """서 있는 동안 살아 있게: 고개 미세 흔들림."""
    if getattr(rig, "kind", "") == "honey":
        rig.neck.rotation_euler.z += R(3) * math.sin(t * 0.8 + seed) * amt
    else:
        rig.head.rotation_euler.z += R(3) * math.sin(t * 0.8 + seed) * amt
        rig.head.rotation_euler.x += R(1.5) * math.sin(t * 1.9 + seed) * amt


def chew(t, hz=2.3, base=0.1, amp=0.35):
    return base + amp * abs(math.sin(t * math.pi * hz))


def beat(t, t0, t1, fade=0.15):
    return HB.env(t, t0, t1, fade=fade)


def AF(a, side, up=0.0, fwd=0.0, twist=None, amt=1.0):
    """아델 날개 (up=옆으로 들기, fwd + = 앞으로)."""
    HB.adele_flip(a, side, up, fwd, twist=twist, amt=amt)


def flip(rig, side, up=0.0, fwd=0.0, out=0.0):
    """(구 API 호환) 아델 날개."""
    HB.adele_flip(rig, side, up, fwd)


def head_pt(S, rig, fwd=0.09, up=0.0):
    """머리 앞쪽 점의 세계 좌표 (입/부리 근처)."""
    S.bpy.context.view_layer.update()
    return HB.world_matrix(rig.head) @ S.V((0, -fwd, up))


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


def push(c0, c1, x):
    """두 Cam 사이 보간 (줌인/돌리)."""
    return Cam(vlerp(c0.loc, c1.loc, x), vlerp(c0.target, c1.target, x), lerp(c0.lens, c1.lens, x))


def switch(t, *pairs):
    """pairs: (t0, cam_or_fn), ... — t 이후 마지막으로 시작한 카메라. fn 이면 fn(t)."""
    cur = pairs[0][1]
    for t0, c in pairs:
        if t >= t0:
            cur = c
    return cur(t) if callable(cur) else cur


# ================================================================ 세트 / 소품
TABLE_Z = 0.43
COUCH_Z = 0.47
LAP = (-0.80, 0.53)                  # (구) 노트북 기본 자리
ADELE_LAP = (-0.70, 0.30)            # (구 API 호환)
FACE_SCREEN = math.pi
NEST = (-0.42, 0.26)
LAP_CO = (-0.60, 0.86)               # 콜드오픈 노트북: 커피 테이블 오른쪽 끝, 화면이 +X(오른쪽)
LAP_TURN = face_dir(1.0, -0.12)
A_LAP = (-0.31, 0.83)                # 노트북 화면 앞 아델 (화면을 보면 왼쪽 프로필)
A_LAP_TURN = face_dir(-1.0, 0.1)
SPOT_A = (-0.31, 1.10)               # 1막: 아델 작업 자리 (테이블 오른쪽 끝 옆 바닥)
A_FRONT = face_dir(-0.45, -1.0)
PILE = (-0.68, 0.90)                 # 테이블 위 조약돌 더미
H_SEAT = (-0.68, 1.60)               # 소파 오른쪽 방석 앞쪽 (허니 엉덩이)
H_SEAT_Z = 0.47
H_TURN = R(28)
HONEY_HEAD = (-0.62, 1.50, 0.92)     # (근사) 앉은 허니 머리
A8 = (-0.22, 0.86)                   # 1막 후반 아델 자리
L_SPOT = (0.28, 1.06)                # 래리 서는 자리
LARRY_SPOT = L_SPOT
DIG = (0.45, 0.35)                   # 마루 구멍 (ep5_assets.DIG)
HOLE = DIG
ZOO_POSTER = (80.62, 1.02, 0.56)     # 동물원 바위벽 수배 전단
CAM_WEB = Cam((80.15, -0.78, 0.74), (80.12, 0.42, 0.30), 32)   # 펭귄사 라이브캠 미디엄
CAM_WEB_W = Cam((80.32, -1.30, 0.92), (80.40, 0.45, 0.30), 28)  # 라이브캠 와이드 (포물선)


def setup(S):
    X = _X()
    X.build_all(S)
    _build_extras(S)


def _build_extras(S):
    import bpy
    import animals as A
    X = _X()
    P = S.P
    # ---- 관객석 정면 소프트박스 (시트콤 조명: 밝고 고르게)
    d = bpy.data.lights.new("ep5_key", "AREA")
    d.shape = "RECTANGLE"; d.size = 4.5; d.size_y = 1.8; d.energy = 240.0
    o = bpy.data.objects.new("ep5_key", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = (-0.2, -3.1, 2.3)
    o.rotation_euler = (S.V((-0.2, 1.2, 0.35)) - S.V(o.location)).to_track_quat("-Z", "Y").to_euler()
    o.visible_glossy = False
    S.extra["ep5_key"] = o
    # ---- TV 리모컨
    blk = X.pm("ep5_remote", (0.015, 0.015, 0.017), rough=0.35)
    btn = X.pm("ep5_remote_btn", (0.5, 0.5, 0.52), rough=0.5)
    redb = X.pm("ep5_remote_red", (0.7, 0.05, 0.04), rough=0.4)
    r = A.empty("ep5_remote_root", (0, 0, 0))
    X.box("ep5_remote_body", (0.05, 0.17, 0.02), (0, 0, 0), blk, 0.006, r)
    for i in range(3):
        for j in range(3):
            X.box("ep5_remote_b", (0.01, 0.008, 0.004), (-0.014 + 0.014 * i, -0.02 + 0.016 * j, 0.011), btn, 0.001, r)
    X.cyl("ep5_remote_pw", 0.006, 0.004, (0.0, -0.06, 0.011), redb, 12, parent=r)
    S.extra["remote"] = X.register(S, "ep5_remote", r)
    # ---- ANTARCTICA 조약돌 봉지 (투명 비닐 + 돌 + 라벨)
    bag = A.empty("ep5_antbag", (0, 0, 0))
    film = X.pm("ep5_antbag_film", (0.9, 0.93, 0.95), rough=0.15, alpha=0.35)
    A.sphere("ep5_antbag_shell", 1.0, film, (0, 0, 0.06), bag, (0.06, 0.035, 0.07), seg=16)
    rnd = random.Random(44)
    for i in range(9):
        p_ = P.pebble(seed=7100 + i, size=rnd.uniform(0.016, 0.024), detail=2, name="ep5_antbag_peb")
        p_.parent = bag
        p_.location = (rnd.uniform(-0.03, 0.03), rnd.uniform(-0.012, 0.012), 0.02 + rnd.uniform(0, 0.07))
    lab = X.pm("ep5_antbag_label", (0.96, 0.96, 0.94), rough=0.6)
    ink = X.pm("ep5_antbag_ink", (0.03, 0.12, 0.5), rough=0.5)
    X.box("ep5_antbag_lab", (0.1, 0.002, 0.04), (0, -0.037, 0.07), lab, 0.0, bag)
    X.text("ep5_antbag_t", "ANTARCTICA", 0.0145, ink, (0, -0.0392, 0.074), (R(90), 0, 0), bag)
    X.text("ep5_antbag_t2", "100% REAL", 0.008, X.pm("ep5_antbag_red", (0.7, 0.04, 0.03), 0.5),
           (0, -0.0392, 0.058), (R(90), 0, 0), bag)
    X.cyl("ep5_antbag_tie", 0.012, 0.012, (0, 0, 0.132), X.pm("ep5_antbag_twist", (0.8, 0.6, 0.05), 0.5), 10, parent=bag)
    S.extra["ant_bag"] = X.register(S, "ep5_ant_bag", bag)
    # ---- 한글 팻말 "월세 $5 / 맨해튼 직통"
    sg = A.empty("ep5_rent_ko", (0, 0, 0))
    card = P.mat_cardboard()
    wood = X.pm("ep5_chop2", (0.62, 0.48, 0.3), rough=0.7)
    X.cyl("ep5_stick2", 0.005, 0.34, (0, 0.004, 0.17), wood, 8, parent=sg, r2=0.004)
    X.box("ep5_board2", (0.27, 0.005, 0.17), (0, 0, 0.33), card, 0.001, sg, rot=(0, R(2), 0))
    mk = X.pm("ep5_marker2", (0.02, 0.02, 0.025), rough=0.4)
    rd = X.pm("ep5_marker_red2", (0.65, 0.02, 0.02), rough=0.4)
    for nm, body, size, mat, x, z, font in (("ep5_rentko1a", "월세", 0.058, rd, -0.048, 0.35, X.FONT_KO),
                                             ("ep5_rentko1b", "$5", 0.062, rd, 0.066, 0.35, X.FONT_SANS),
                                             ("ep5_rentko2a", "맨해튼", 0.036, mk, -0.040, 0.283, X.FONT_KO),
                                             ("ep5_rentko2b", "직통", 0.036, mk, 0.072, 0.283, X.FONT_KO)):
        X.text(nm, body, size, mat, (x, -0.0042, z), (R(90), R(-2), 0), sg, font=font)
    S.extra["rent_sign_ko"] = X.register(S, "ep5_rent_sign_ko", sg)
    # ---- 도로시 포물선 (흰 방울)
    wm = X.pm("ep5_poop", (0.93, 0.93, 0.9), rough=0.25, coat=0.5)
    drops = []
    for i in range(40):
        dr = A.sphere(f"ep5_poop{i}", 1.0, wm, (0, 0, 0), None, (0.011, 0.011, 0.024), seg=10)
        drops.append(X.register(S, f"ep5_poop{i}", dr))
    S.extra["poop_drops"] = drops
    # ---- 수배 전단: $500
    for nm in ("ep5_w_t3", "ep5_w_t4"):
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            ob.hide_render = True
    w = S.extra["wanted"]
    red = X.pm("ep5_wanted_red2", (0.55, 0.03, 0.02), rough=0.6)
    X.text("ep5_w_500", "$500", 0.03, red, (0, -0.0016, -0.084), (R(90), 0, 0), w,
           font="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf")
    X.text("ep5_w_rw", "REWARD", 0.009, X.pm("ep5_wanted_ink2", (0.03, 0.025, 0.02), 0.6), (0, -0.0016, -0.1),
           (R(90), 0, 0), w)


def key_light(S, amt=1.0):
    o = S.extra.get("ep5_key")
    if o is not None:
        night = S.light_mode == "night"
        o.data.energy = amt * (90.0 if night else 240.0)
        o.data.color = (0.82, 0.86, 1.0) if night else (1.0, 0.96, 0.9)


def apt(S, window=0.0, dig=0.0, pile=False, key=1.0):
    """아파트 컷 첫 줄: 창문/방석/구멍 리셋 + 정면광 + (pile) 테이블 위 조약돌 더미."""
    X = _X()
    X.apt_base(S, dig_hole=dig, window=window)
    key_light(S, key)
    if pile:
        S.show(S.extra["collection"], (PILE[0], PILE[1], TABLE_Z + 0.004), scale=1.0)


def couch_honey(S, t, cid=None, jar=True, lick=0.0, look=None, look_amt=1.0, paw_up=None, chew_amt=0.0, fill=True):
    """허니: 소파 오른쪽에 앉음. 오른손에 꿀단지, lick=왼손 발톱 핥기(0..1, 말할 땐 입은 립싱크).
    paw_up=왼손 입가에 고정(0..1). chew_amt: 말 안 할 때 씹기."""
    h = S.honey
    HB.sit_at(S, h, H_SEAT[0], H_SEAT[1], H_SEAT_Z, H_TURN)
    if jar:
        HB.reach(h, "r", (0.08, -0.16, 0.10), pole=(1.0, 0.5, -0.8))
        HB.hold(h, "r", S.extra["honey_jar"], loc=(0, -0.03, -0.01), rot=(R(90), 0, 0))
    talking = cid is not None and says(cid, "honey", t, 0.05)
    cyc = 0.5 - 0.5 * math.cos(t * 2 * math.pi / 1.6)          # 발 들었다(핥기) 내렸다(단지)
    up = (0.15 + 0.85 * ease(cl01(cyc * 1.6 - 0.3))) if not talking else 0.0
    k = max(lick * up, paw_up or 0.0)
    if k > 0:
        HB.reach(h, "l", (-0.04, -0.17, 0.27), pole=(1.0, 0.3, -1.0), amt=k)
    if not talking:
        if lick > 0 and not paw_up:
            S.talk_override(h, lick * up * (0.2 + 0.3 * abs(math.sin(t * 2 * math.pi * 2.6))))
        elif chew_amt > 0:
            S.talk_override(h, chew_amt * chew(t))
    if look is not None:
        HB.look_at(h, look, look_amt)
    S.expr(h, {"deadpan": 1.0})
    if fill:
        _X().fill(S, (H_SEAT[0] + 0.30, H_SEAT[1] - 0.85, 1.15), HONEY_HEAD, 14.0, (1.0, 0.92, 0.82), 0.7)
    return h


def cl01(x):
    return max(0.0, min(1.0, x))


def adele_at(S, p, turn):
    S.place(S.adele, p[0], p[1], turn)
    return S.adele


def _flip_tip(S, side="r"):
    f = S.adele.flip_r if side == "r" else S.adele.flip_l
    S.bpy.context.view_layer.update()
    return f.matrix_world @ S.V((-0.016, 0.01, -0.15))


def hand_world(S, side="r"):
    S.bpy.context.view_layer.update()
    return (S.larry.hand_r if side == "r" else S.larry.hand_l).matrix_world.translation.copy()


def larry_at(S, p, turn):
    HB.larry_upright(S, S.larry, p[0], p[1], turn)
    return S.larry


def larry_arm(L, side, fwd=0.0, out=0.0):
    """래리 팔: fwd + = 앞으로 들기(도), out + = 바깥으로 벌리기(도)."""
    sx = 1 if side == "r" else -1
    a = L.arm_r if side == "r" else L.arm_l
    a.rotation_euler.x += R(-fwd)
    a.rotation_euler.y += R(out) * sx


def dorothy_walk(S, d, p0, p1, t0, t1, t, rate=2.4, turn_to=None):
    """도로시 뒤뚱 걸음 (S.adele_body 를 쓰지 않고 도로시 몸에 직접)."""
    x = ease(lin(t, t0, t1))
    px, py = vlerp(p0, p1, x)
    dd = face_dir(p1[0] - p0[0], p1[1] - p0[1])
    turn = dd
    if t >= t1 and turn_to is not None:
        turn = lerp(dd, turn_to, ease(lin(t, t1, t1 + 0.3)))
    S.place(d, px, py, turn)
    roll = 0.0
    if t0 < t < t1:
        ph = (t - t0) * 2 * math.pi * rate
        roll = R(9) * math.sin(ph)
        for foot, off in zip(d.feet, (0.0, math.pi)):
            u = ((ph + off) / (2 * math.pi)) % 1.0
            if u >= 0.5:
                foot.location.z += 0.03 * math.sin(math.pi * (u - 0.5) / 0.5)
        HB.adele_flip(d, "l", 25 + 10 * math.sin(ph))
        HB.adele_flip(d, "r", 25 - 10 * math.sin(ph))
    return roll


def poop_arc(S, p0, dirx, t, ts, length=1.3, h=0.32):
    """도로시 포물선: p0(꼬리) 에서 dirx(+1/-1) 쪽으로 length 만큼 날아가 바닥(z=0)에 떨어지는 흰 줄."""
    drops = S.extra["poop_drops"]
    head = ease(lin(t, ts, ts + 0.8))
    tail = lin(t, ts + 0.7, ts + 1.3)
    if head <= 0:
        return
    z0 = p0[2]

    def P_(u):
        return (p0[0] + dirx * length * u, p0[1] - 0.05 * u, z0 * (1 - u) + 4 * h * u * (1 - u))
    n = len(drops)
    for i, dr in enumerate(drops):
        u = i / (n - 1)
        if not (tail <= u <= head):
            continue
        a, b = P_(u), P_(min(1.0, u + 0.02))
        rot = (S.V(b) - S.V(a)).to_track_quat("Z", "Y").to_euler()
        S.show(dr, a, rot, scale=(0.016, 0.016, 0.03))


def cam_pov(z=0.6, x=-0.80, lens=20, tx=None, tz=0.46):
    """(구 API 호환) 노트북 웹캠 시점."""
    return Cam((x, 0.5, z), (tx if tx is not None else x + 0.01, -0.2, tz), lens)


def zoo_scene(S):
    X = _X()
    X.zoo_hole(S, 0.0)
    w = S.extra["wanted"]
    S.show(w, ZOO_POSTER, (R(-3), 0, R(4)), scale=1.5)


def webcam(S, cam):
    return _X().webcam_overlay(S, cam)


def cold_room(S, t):
    """콜드오픈 공통: 밤 거실, 테이블 위 노트북(화면이 오른쪽)."""
    apt(S)
    _X().laptop(S, loc=(LAP_CO[0], LAP_CO[1], 0.432), turn=LAP_TURN)
    zoo_scene(S)


# ================================================================ PLAN (대사·큐 배치)
PART1_TAIL = 0.4
PLAN = layout([
    # ---- 콜드 오픈 (밤)
    ("c01", [("L", "e5n001", 0.2), ("L", "e5n002", G), ("C", "laugh", 1.8),
             ("L", "e5n003", GL), ("L", "e5n004", G), ("L", "e5n005", G), ("C", "laugh", 1.8)], 0.3, True),
    ("c02", [("L", "e5n006", GL), ("L", "e5n007", 0.15), ("L", "e5n008", 0.15), ("L", "e5n009", G),
             ("L", "e5n010", G), ("C", "big_laugh", 2.8)], 0.35),
    ("c03", [("L", "e5n011", GB), ("L", "e5n012", 0.75), ("C", "big_laugh", 3.0)], 0.5),
    # ---- 1막 (낮)
    ("c05", [("S", "pebble_clatter", 0.0, 1.0), ("L", "e5n014", 0.3), ("L", "e5n015", G), ("L", "e5n016", G),
             ("C", "laugh", 2.0)], 0.3, True),
    ("c06", [("L", "e5n017", GL), ("L", "e5n018", G), ("L", "e5n019", G), ("L", "e5n020", G), ("C", "laugh", 1.8),
             ("L", "e5n021", GL), ("L", "e5n022", G), ("C", "big_laugh", 2.8)], 0.35),
    ("c07", [("L", "e5n023", GB), ("L", "e5n024", G), ("C", "laugh", 1.8)], 0.3),
    ("c08", [("L", "e5n025", GL), ("C", "applause", 2.0), ("C", "whoo", 1.0, 0.1),
             ("L", "e5n026", GA), ("L", "e5n027", G), ("L", "e5n028", G), ("C", "laugh", 2.0)], 0.3),
    ("c09", [("L", "e5n029", GL), ("L", "e5n030", G), ("L", "e5n031", G), ("L", "e5n032", 1.0),
             ("C", "ooh", 1.6)], 0.3),
    ("c10", [("L", "e5n033", GO), ("L", "e5n034", G), ("L", "e5n035", G), ("L", "e5n036", G),
             ("C", "laugh", 1.8)], 0.3),
    ("c11", [("L", "e5n037", GL), ("L", "e5n038", 0.3), ("C", "laugh", 1.8)], 0.3),
    ("c12", [("L", "e5n039", 0.95), ("C", "applause", 2.0), ("C", "whoo", 1.0, 0.1),
             ("L", "e5n040", GA), ("L", "e5n041", G), ("L", "e5n042", G), ("C", "big_laugh", 2.8)], 0.35),
    ("c13", [("L", "e5n043", GB), ("C", "big_laugh", 2.6), ("L", "e5n044", GB), ("C", "laugh", 2.0)], PART1_TAIL),
])


def _cut(cid, pose, cam, light, sfx=(), music=(), note="", extra_lines=()):
    p = PLAN[cid]
    return Cut(cid, p["dur"], pose, cam, light=light, lines=p["lines"] + list(extra_lines), cues=p["cues"],
               sfx=sorted(p["sfx"] + list(sfx)), music=list(music), note=note)


# ================================================================ c01 — 결혼 발표
def c01_pose(S, t):
    cold_room(S, t)
    a = S.adele
    whip = back(lin(t, s_("e5n003") - 0.05, s_("e5n003") + 0.2))
    turn = lerp(A_LAP_TURN, cheat_face(A_LAP, H_SEAT, 1.25), whip)
    adele_at(S, (A_LAP[0] + 0.05 * whip, A_LAP[1] - 0.03 * whip), turn)
    hp = HONEY_HEAD
    if t < s_("e5n003") - 0.05:
        # 부리를 화면에 바짝: 몸 앞으로, 날개 모아 가슴 앞, 넋 나감
        S.adele_body(tilt=R(12))
        AF(a, "l", 18, 35)
        AF(a, "r", 18, 35)
        S.expr(a, {"wide": 0.6, "sleepy": 0.4})
        idle(a, t, 0.3, 0.6)
    elif t < s_("e5n005") - 0.1:
        # 에어컨은 친구였고!(허니 가리킴) 도로시는 사랑이야!(두 날개 활짝, 폴짝)
        mid = s_("e5n003") + 0.95
        if t < mid:
            HB.adele_pose_point(a, "r", hp, back(lin(t, s_("e5n003"), s_("e5n003") + 0.2)))
            AF(a, "l", 15)
            S.expr(a, {"angry": 1.0})
        else:
            k = back(lin(t, mid, mid + 0.2))
            AF(a, "l", lerp(20, 135, k), 15 * k)
            AF(a, "r", lerp(40, 135, k), 15 * k)
            S.adele_body(tilt=R(-8) * k, lift=hop(t, mid, 0.3, 0.05))
            S.expr(a, {"wide": 0.7, "smug": 0.3})
        HB.look_at(a, hp, 0.8)
    else:
        # ……냉장고는 동거였어 — 날개 축 처지고 고개 숙임, 곁눈질
        k = ease(lin(t, s_("e5n005") - 0.1, s_("e5n005") + 0.25))
        AF(a, "l", lerp(40, 8, k), 25 * k)
        AF(a, "r", lerp(40, 8, k), 25 * k)
        HB.look_at(a, hp, 0.8 * (1 - 0.5 * k))
        a.head.rotation_euler.x += R(-12) * k
        S.adele_body(tilt=R(6) * k)
        S.expr(a, {"sleepy": 0.6, "shock": 0.2, "deadpan": 0.2})
    # 허니: 꿀 핥기, 004 에서만 아델 쪽 흘끗
    lk = ease(lin(t, s_("e5n004") - 0.1, s_("e5n004") + 0.2)) * (1 - ease(lin(t, e_("e5n004"), e_("e5n004") + 0.4)))
    couch_honey(S, t, "c01", lick=1.0, look=(A_LAP[0], A_LAP[1], 0.6), look_amt=0.15 + 0.6 * lk)


A_MED = Cam((-0.68, -0.04, 0.76), (-0.27, 0.86, 0.52), 30)      # 콜드오픈 아델 미디엄 (허니 뒤 배경)
A_CU = Cam((-0.74, 0.40, 0.70), (-0.36, 0.84, 0.60), 32)       # 노트북 옆 아델 CU


def c01_cam(S, t):
    wide = Cam((-0.78, -0.72, 0.88), (-0.45, 1.12, 0.55), 27)
    a_med = A_MED
    h_med = Cam((-0.44, 0.62, 0.88), (-0.66, 1.56, 0.80), 34)
    return switch(t, (0, wide), (s_("e5n003") - 0.05, a_med), (s_("e5n004") - 0.05, h_med), (s_("e5n005") - 0.05, a_med))


# ================================================================ c02 — 걷는 거 봐 / 똥 쏘는 거 봐
def c02_zoo(S, t):
    d = S.extra["dorothy"]
    X = _X()
    t6, t7, t8 = s_("e5n006"), s_("e5n007"), s_("e5n008")
    roll = 0.0
    if t < t8 + 0.1:
        roll = dorothy_walk(S, d, (79.86, 0.5), (80.14, 0.44), t6 - 0.2, t7 + 0.1, t, rate=2.2,
                            turn_to=face_dir(0.6, -1.0))
        # 고개 돌리는 거 봐: 카메라 쪽으로 천천히 → 다시
        k = ease(lin(t, t7, t7 + 0.6)) * (1 - ease(lin(t, t8 - 0.1, t8 + 0.15)))
        HB.look_at(d, CAM_WEB.loc, 0.9 * k)
        d.head.rotation_euler.y += R(-10) * k
    else:
        # 뒤돌아(왼쪽을 보고) 허리 숙여 엉덩이 듦 → 포물선
        k = back(lin(t, t8 + 0.1, t8 + 0.4))
        S.place(d, 80.14, 0.44, lerp(face_dir(0.6, -1.0), face_dir(-1.0, -0.15), k))
        bow = ease(lin(t, t8 + 0.35, t8 + 0.6))
        d.body.rotation_euler = (R(13) * bow, 0, 0)
        HB.adele_flip(d, "l", 35 * bow, -20 * bow)
        HB.adele_flip(d, "r", 35 * bow, -20 * bow)
        S.bpy.context.view_layer.update()
        tp = HB.world_matrix(d.tail) @ S.V((0, 0.05, 0))
        poop_arc(S, tuple(tp), 1.0, t, t8 + 0.6, length=1.3, h=0.3)
    if t < t8 + 0.1:
        d.body.rotation_euler = (0, roll, 0)
    X.dorothy_face(S, t, None, {"neutral": 1.0})


def c02_pose(S, t):
    cold_room(S, t)
    c02_zoo(S, t)
    a = S.adele
    t7, t9, t10 = s_("e5n007"), s_("e5n009"), s_("e5n010")
    if t < t10 - 0.05:
        adele_at(S, A_LAP, A_LAP_TURN)
        S.adele_body(tilt=R(10))
        AF(a, "l", 18, 35)
        AF(a, "r", 18, 35)
        S.expr(a, {"wide": 0.5, "sleepy": 0.5})
        # 도로시 따라 고개 돌리기 (같은 박자)
        k = ease(lin(t, t7 + 0.05, t7 + 0.65)) * (1 - ease(lin(t, e_("e5n007"), e_("e5n007") + 0.3)))
        HB.look_at(a, (A_LAP[0] - 0.3, A_LAP[1] - 0.6, 0.6), 0.9 * k)
        a.head.rotation_euler.y += R(-12) * k
        if t > s_("e5n008"):   # 스포츠 중계 톤: 날개 주먹 쥐듯 흔들기
            ex = ease(lin(t, s_("e5n008"), s_("e5n008") + 0.15))
            w = math.sin(t * 2 * math.pi * 3.0)
            AF(a, "l", lerp(18, 70 + 25 * w, ex), 35)
            AF(a, "r", lerp(18, 70 - 25 * w, ex), 35)
            S.expr(a, {"wide": 0.8, "smug": 0.2})
        if t > t9 - 0.1:       # 허니 말에 고개만 휙
            HB.look_at(a, HONEY_HEAD, ease(lin(t, t9 - 0.1, t9 + 0.15)) * 0.7)
    else:
        # 1.3미터야! 천재야! — 허니 쪽으로 돌아서 두 날개 번쩍, 폴짝폴짝
        whip = back(lin(t, t10 - 0.05, t10 + 0.15))
        adele_at(S, A_LAP, lerp(A_LAP_TURN, cheat_face(A_LAP, H_SEAT, 1.25), whip))
        k = back(lin(t, t10, t10 + 0.2))
        AF(a, "l", lerp(20, 145, k), 10)
        AF(a, "r", lerp(20, 145, k), 10)
        S.adele_body(lift=hop(t, t10 + 0.05, 0.3, 0.06) + hop(t, t10 + 0.75, 0.3, 0.06))
        S.expr(a, {"wide": 0.9, "smug": 0.1})
        HB.look_at(a, HONEY_HEAD, 0.7)
    couch_honey(S, t, "c02", lick=1.0, look=(A_LAP[0], A_LAP[1], 0.6),
                look_amt=0.15 + 0.6 * ease(lin(t, t9 - 0.2, t9 + 0.1)))


def c02_cam(S, t):
    h_med = Cam((-0.44, 0.62, 0.88), (-0.66, 1.56, 0.80), 34)
    c = switch(t, (0, "zoo"), (s_("e5n007") - 0.03, A_CU), (s_("e5n008") - 0.03, "zoo2"),
               (s_("e5n009") - 0.05, h_med), (s_("e5n010") - 0.05, A_MED))
    if c == "zoo":
        return webcam(S, CAM_WEB)
    if c == "zoo2":
        return webcam(S, CAM_WEB_W)
    return c


# ================================================================ c03 — 수배 전단 / 작년엔 천 달러였어
def c03_pose(S, t):
    cold_room(S, t)
    d = S.extra["dorothy"]
    S.place(d, 79.90, 0.40, face_dir(0.3, -1.0))
    _X().dorothy_face(S, t, None, {"neutral": 1.0})
    a = S.adele
    adele_at(S, A_LAP, A_LAP_TURN)
    S.adele_body(tilt=R(8))
    AF(a, "l", 18, 35)
    AF(a, "r", 18, 35)
    S.expr(a, {"shock": 0.6, "wide": 0.4})
    te = e_("e5n011")
    stop = t > te + 0.05
    h = couch_honey(S, t, "c03", lick=1.0 if not stop else 0.0, paw_up=1.0 if stop else None)
    if stop:
        k = ease(lin(t, te + 0.05, te + 0.35))
        if not says("c03", "honey", t, 0.05):
            S.talk_override(h, 0.35 * k)         # 혀 멈춤 (입 반쯤)
        S.expr(h, {"sleepy": 0.55 * k, "angry": 0.35 * k, "deadpan": 1 - 0.9 * k})
        HB.head(h, up=-5 * k, turn=-6 * k)


H_CU0 = Cam((-0.44, 0.80, 0.90), (-0.64, 1.56, 0.80), 33)       # 소파 허니 CU (천천히 밀어 들어감)
H_CU1 = Cam((-0.46, 0.90, 0.90), (-0.64, 1.56, 0.82), 37)


def c03_cam(S, t):
    te = e_("e5n011")
    if t < te + 0.05:
        x = ease(lin(t, 0.0, te - 0.2))
        c = push(CAM_WEB, Cam((80.56, 0.42, 0.60), (ZOO_POSTER[0], ZOO_POSTER[1], ZOO_POSTER[2] - 0.01), 40), x)
        return webcam(S, c)
    x = ease(lin(t, te + 0.05, te + 1.2))
    return push(H_CU0, H_CU1, x)


# ================================================================ 1막 — 완벽한 돌 (낮)
WIDE_TBL = Cam((-0.40, -0.80, 0.88), (-0.48, 1.25, 0.52), 30)     # 1막 마스터 (관객석 정면)
TWO_TBL = Cam((-0.62, -0.02, 0.84), (-0.46, 1.32, 0.58), 30)     # 아델↔허니 투샷 (정면 약간 왼쪽)
H_SINGLE = Cam((-0.44, 0.62, 0.88), (-0.66, 1.56, 0.80), 34)     # 소파 허니 미디엄


def c05_pose(S, t):
    apt(S)
    a = S.adele
    t14, t15, t16 = s_("e5n014"), s_("e5n015"), s_("e5n016")
    # --- 배낭 와르르 (0~0.9)
    bp = S.extra["backpack"]
    tip = back(lin(t, 0.0, 0.25))
    hold_p = (PILE[0] + 0.12, PILE[1] + 0.02, TABLE_Z + 0.30)
    if t < 1.0:
        S.show(bp, hold_p, (R(180) * tip, 0, R(30)))
    else:
        S.show(bp, (-1.40, 0.62, TABLE_Z + 0.02), (R(-90), 0, R(70)))
    rnd = random.Random(3)
    for i, p_ in enumerate(S.extra["falling_pebbles"]):
        t0 = 0.15 + i * 0.04
        x = lin(t, t0, t0 + 0.28)
        tx = PILE[0] + rnd.uniform(-0.14, 0.14)
        ty = PILE[1] + rnd.uniform(-0.1, 0.1)
        if t < t0:
            continue
        z = lerp(hold_p[2] - 0.05, TABLE_Z + 0.015, x * x)
        S.show(p_, (lerp(hold_p[0], tx, x), lerp(hold_p[1] + 0.03, ty, x), z), (x * 4 + i, x * 3, i))
    g = ease(lin(t, 0.2, 0.85))
    if g > 0:
        S.show(S.extra["collection"], (PILE[0], PILE[1], TABLE_Z + 0.004), scale=(1.0, 1.0, max(0.05, g)))
    if t < t16 - 0.05:
        turn = lerp(face_dir(-1.0, -0.2), A_FRONT, ease(lin(t, 0.8, 1.05)))
        adele_at(S, SPOT_A, turn)
        if t < 0.9:
            AF(a, "l", 70, 75)
            AF(a, "r", 70, 75)
            S.adele_body(tilt=R(12))
            S.expr(a, {"wide": 0.6, "smug": 0.4})
        elif t < t14 + 1.2:            # 딱 하나! — 날개 하나 세움
            k = back(lin(t, 0.95, 1.15))
            AF(a, "r", lerp(15, 150, k), 15)
            AF(a, "l", 15)
            S.expr(a, {"smug": 0.7, "angry": 0.3})
            a.head.rotation_euler.x += R(-8)
        elif t < t15:                  # 완벽한 돌! — 두 날개 활짝, 폴짝
            k = back(lin(t, t14 + 1.2, t14 + 1.4))
            AF(a, "l", lerp(15, 130, k), 20 * k)
            AF(a, "r", lerp(150, 130, k), 20 * k)
            S.adele_body(tilt=R(-10) * k, lift=hop(t, t14 + 1.2, 0.3, 0.05))
            S.expr(a, {"wide": 0.8, "smug": 0.2})
        else:                          # 아무거나 줘 — 굳음, 고개만 천천히 허니
            k = ease(lin(t, t15 + 0.3, t15 + 0.8))
            AF(a, "l", lerp(130, 60, k), 20)
            AF(a, "r", lerp(130, 60, k), 20)
            S.expr(a, {"shock": 0.4 + 0.6 * k})
            HB.look_at(a, HONEY_HEAD, 0.8 * k)
    else:
        # 아무거나?! 돌은 반지야! 집이야! 연금이야!! — 허니에게 계단식 폭발
        whip = back(lin(t, t16 - 0.05, t16 + 0.15))
        adele_at(S, SPOT_A, lerp(A_FRONT, cheat_face(SPOT_A, H_SEAT, 1.1), whip))
        d16 = e_("e5n016") - t16
        b1, b2, b3 = t16 + 0.3 * d16, t16 + 0.55 * d16, t16 + 0.75 * d16
        if t < b1:
            HB.adele_pose_point(a, "r", HONEY_HEAD, ease(lin(t, t16, t16 + 0.15)))
            AF(a, "l", 20)
            S.expr(a, {"shock": 0.5, "angry": 0.5})
        elif t < b3:
            k = back(lin(t, b1, b1 + 0.15))
            AF(a, "l", lerp(20, 110, k), 25)
            AF(a, "r", lerp(20, 110, k), 25)
            S.expr(a, {"angry": 1.0})
        else:
            HB.adele_pose_flail(a, t, 1.0, hz=4.5)
            S.expr(a, {"angry": 0.6, "wide": 0.4})
        S.adele_body(tilt=R(8), lift=hop(t, b1, 0.22, 0.04) + hop(t, b2, 0.22, 0.05) + hop(t, b3, 0.25, 0.07))
        HB.look_at(a, HONEY_HEAD, 0.8)
    lick = 0.0 if t15 - 0.1 < t < e_("e5n015") + 0.1 else 1.0
    couch_honey(S, t, "c05", lick=lick, look=(SPOT_A[0], SPOT_A[1], 0.6),
                look_amt=0.6 * ease(lin(t, t16, t16 + 0.4)))
    if t15 - 0.1 < t < e_("e5n015") + 0.1:
        S.expr(S.honey, {"sleepy": 0.7, "deadpan": 0.3})


def c05_cam(S, t):
    return switch(t, (0, WIDE_TBL), (s_("e5n015") - 0.05, H_SINGLE), (s_("e5n016") - 0.05, TWO_TBL))


# ---- c06 돌 감정 3단 (아델 앞, 허니 뒤 초점)
A6 = (-0.40, 1.24)
A6_TURN = face_dir(-0.55, -1.0)
CAM_C06 = Cam((-0.30, -0.28, 0.82), (-0.50, 1.40, 0.66), 36)


def c06_pose(S, t):
    apt(S, pile=True)
    a, h = S.adele, S.honey
    adele_at(S, A6, A6_TURN)
    couch_honey(S, t, "c06", jar=True)
    tosses = [(s_("e5n017") - 0.25, e_("e5n017") - 0.32, e_("e5n017") + 0.06, "round_pebble"),
              (s_("e5n019") - 0.25, e_("e5n019") - 0.32, e_("e5n019") + 0.06, "angular_pebble")]
    S.expr(a, {"angry": 0.5, "deadpan": 0.5})
    AF(a, "l", 12)
    AF(a, "r", 12)
    mouth_pt = head_pt(S, h, 0.1, -0.02)
    chew_k, snap = 0.0, 0.0
    for t_pick, t_toss, t_catch, key in tosses:
        ob = S.extra[key]
        if t_pick <= t < t_toss:
            u = back(lin(t, t_pick, t_pick + 0.25))
            AF(a, "l", lerp(12, 35, u), lerp(0, 80, u))
            a.head.rotation_euler.x += R(10) * u
            a.head.rotation_euler.y += R(-12) * u
            S.expr(a, {"deadpan": 0.6, "angry": 0.4})
            S.show(ob, tuple(_flip_tip(S, "l")))
        elif t_toss <= t < t_catch:
            w = back(lin(t, t_toss, t_toss + 0.12))
            AF(a, "l", lerp(35, 120, w), lerp(80, -40, w))
            x = lin(t, t_toss, t_catch)
            p0 = S.V((a.root.location.x + 0.05, a.root.location.y + 0.05, 0.62))
            p = p0.lerp(mouth_pt, x)
            p.z += 0.28 * math.sin(math.pi * x)
            S.show(ob, tuple(p), (x * 9, x * 7, 0))
            snap = max(snap, ease(lin(t, t_catch - 0.25, t_catch - 0.03)))
        elif t >= t_catch:
            dt = t - t_catch
            if dt < 0.5:
                chew_k = max(chew_k, 0.5 + 0.5 * abs(math.sin(dt * 2 * math.pi * 3.5)))
            snap = max(snap, 1 - ease(lin(dt, 0.0, 0.3)))
    # --- 세 번째: '완벽한 돌' 빛에 비춰 감탄 → 허니가 목 쭉 빼서 날개 위 돌을 낼름
    t21, t22 = s_("e5n021"), s_("e5n022")
    perfect = S.extra["dorothy_pebble"]
    grab = e_("e5n021") - 0.05
    lean = ease(lin(t, t21 + 0.35, grab)) * (1 - ease(lin(t, grab + 0.15, grab + 0.55)))
    if t >= t21 - 0.3:
        k = back(lin(t, t21 - 0.3, t21))
        AF(a, "l", lerp(12, 112, k), 25 * k)          # 허니 쪽(화면 왼쪽) 날개 높이
        AF(a, "r", 12)
        HB.look_at(a, tuple(_flip_tip(S, "l")), 0.8 * k)
        S.expr(a, {"wide": 0.7, "sleepy": 0.3} if t < grab + 0.4 else {"shock": 1.0})
    HB.lean(h, lean, 46)
    tip = _flip_tip(S, "l") + S.V((0, 0, 0.016))
    if lean > 0:
        HB.look_at(h, tuple(tip), lean)
    mp = head_pt(S, h, 0.11, -0.025)
    if t21 - 0.3 <= t < grab + 0.5:
        u = ease(lin(t, grab - 0.1, grab))           # 낼름: 날개 끝 → 입
        S.show(perfect, tuple(tip.lerp(mp, u)), (0, t * 0.6, 0), scale=1.5)
    if t >= grab:
        dt = t - grab
        snap = max(snap, 1 - ease(lin(dt, 0.0, 0.2)))
        if dt < 0.6:
            chew_k = max(chew_k, 0.6)
        else:
            chew_k = max(chew_k, 0.3 + 0.3 * abs(math.sin(dt * 2 * math.pi * 3)))
        if t > e_("e5n022"):
            # 큰 웃음 동안: 아델 빈 날개 위를 내려다봄
            S.expr(a, {"shock": 0.6, "angry": 0.4})
    HB.head(h, up=18 * snap, turn=-10 * snap)
    S.expr(h, {"deadpan": 1.0})
    if not says("c06", "honey", t, 0.03):
        if snap > 0.3:
            S.talk_override(h, 0.9 * snap)
        elif chew_k > 0:
            S.talk_override(h, 0.45 * chew_k)


# ---- c07 거꾸로 들고 털기
A7 = (-0.02, 1.00)
A7_TURN = face_dir(-0.5, -1.0)


def c07_pose(S, t):
    apt(S, pile=True)
    a, h = S.adele, S.honey
    adele_at(S, A7, A7_TURN)
    shake = 0.0 if t > e_("e5n023") + 0.25 else 1.0
    ph = t * 2 * math.pi * 4.2
    sx = 0.035 * math.sin(ph) * shake
    # 아델: 오른 날개(화면 왼쪽)를 높이 들어 허니 발목을 쥠, 몸통째 흔듦
    AF(a, "r", 40 + 30 * math.sin(ph) * shake, 20)
    S.adele_body(roll=R(6) * math.sin(ph) * shake, tilt=R(-4))
    S.expr(a, {"angry": 1.0} if t < e_("e5n023") + 0.3 else {"deadpan": 0.6, "angry": 0.4})
    HB.look_at(a, (A7[0] - 0.25, A7[1], 0.35), 0.6)
    # 허니: 거꾸로 (발이 위 = 아델 날개 끝, 얼굴은 카메라)
    AF(a, "l", 118 + 8 * math.sin(ph) * shake, 10)
    tip = _flip_tip(S, "l")
    hx, hy, hz = tip.x - 0.05 + sx, tip.y + 0.02, tip.z + 0.03
    S.place(h, hx, hy, 0.0)
    h.root.location.z = hz
    h.root.rotation_euler = (math.pi, R(5) * math.sin(ph) * shake, math.pi - R(20))
    HB.arm(h, "l", fwd=175, out=25 + 10 * math.sin(ph + 1) * shake, bend=5)
    HB.arm(h, "r", fwd=175, out=25 + 10 * math.sin(ph) * shake, bend=5)
    HB.head(h, up=-15)
    S.expr(h, {"deadpan": 1.0})
    # 리모컨 툭
    rm = S.extra["remote"]
    tf = e_("e5n023") - 0.15
    if t >= tf:
        x = lin(t, tf, tf + 0.18)
        p0 = (hx - 0.02, hy - 0.06, 0.12)
        S.show(rm, (p0[0], p0[1] - 0.04 * x, lerp(p0[2], 0.01, x * x)), (0, R(80) * (1 - x), R(30)))


def c07_cam(S, t):
    return two_cam((A7[0] - 0.26, A7[1]), A7, z=0.40, pad=0.66, lens=32)


# ---- c08 래리 창문 진입 / 남극산 조약돌
WIN = (1.12, 2.56, 0.72)


def c08_pose(S, t):
    apt(S, window=ease(lin(t, 0.0, 0.3)), pile=True)
    L, a = S.larry, S.adele
    t25, t26, t27, t28 = s_("e5n025"), s_("e5n026"), s_("e5n027"), s_("e5n028")
    hop_t, walk0, walk1 = e_("e5n025") + 0.05, e_("e5n025") + 0.4, e_("e5n025") + 1.3
    bag = S.extra["trash_bag"]
    if t < hop_t:
        rise = ease(lin(t, 0.0, 0.3))
        S.place(L, WIN[0], 2.62, face_dir(-0.2, -1.0), lerp(0.25, WIN[2], rise))
        S.L.larry_pose(L, "upright")
        # 하이! — 두 팔 쫙
        k = back(lin(t, t25, t25 + 0.2))
        larry_arm(L, "l", 50 * k, 55 * k)
        larry_arm(L, "r", 50 * k, 55 * k)
    elif t < walk0:
        x = lin(t, hop_t, walk0)
        S.place(L, WIN[0], lerp(2.62, 2.15, x), face_dir(-0.2, -1.0), lerp(WIN[2], 0.0, x * x) + hop(t, hop_t, walk0 - hop_t, 0.1))
        S.L.larry_pose(L, "upright")
    else:
        HB.larry_walk_upright(S, L, (WIN[0], 2.15), L_SPOT, walk0, walk1, t, rate=4.5, turn_to=cheat_face(L_SPOT, A8, 0.5))
    # 쓰레기봉투: 따라 끌려옴
    if t >= walk0:
        lx, ly = L.root.location.x, L.root.location.y
        S.show(bag, (lx + 0.2, ly + 0.18, 0.0), (0, 0, R(30)))
        S.L.larry_grab(L, "r", 1.0)
    # 남극산 조약돌 봉지: 봉투에서 꺼내 자랑
    ab = S.extra["ant_bag"]
    if t > t26 - 0.1:
        k = back(lin(t, t26 - 0.1, t26 + 0.25))
        larry_arm(L, "l", 52 * k, 18)
        S.L.larry_grab(L, "l", 0.9)
        p = hand_world(S, "l")
        S.show(ab, (p.x, p.y - 0.03, p.z - 0.02), (0, 0, L.root.rotation_euler.z + R(10)))
        if t > t28 - 0.1:     # 지점 늘렸어 — 가슴 펴고 오른팔 으쓱
            k2 = back(lin(t, t28 + 0.8, t28 + 1.0))
            larry_arm(L, "r", 40 * k2, 40 * k2)
            L.spine.rotation_euler.x += R(-6) * k2
    # 아델: 창 쪽으로 휙 → 래리 마주봄 → (남극 어디?) 실눈 + 몸 앞으로
    adele_at(S, A8, lerp(A_FRONT, cheat_face(A8, L_SPOT, 0.5), ease(lin(t, 0.2, 0.55))))
    lp = (L.root.location.x, L.root.location.y, max(0.45, L.root.location.z + 0.45))
    HB.look_at(a, lp, 0.8)
    if t < t27 - 0.1:
        S.expr(a, {"wide": 0.6, "shock": 0.4})
        HB.adele_pose_hands_on_hips(a, ease(lin(t, walk1 - 0.3, walk1)))
    else:
        k = ease(lin(t, t27 - 0.1, t27 + 0.15))
        S.expr(a, {"deadpan": 0.6, "angry": 0.4})
        HB.adele_pose_arms_crossed(a, k)
        S.adele_body(tilt=R(10) * k * (1 - ease(lin(t, e_("e5n027"), e_("e5n027") + 0.3))))
        if t > t28 + 0.9:
            S.expr(a, {"deadpan": 1.0})
    couch_honey(S, t, "c08", chew_amt=0.0, lick=0.5,
                look=(L.root.location.x, L.root.location.y, 0.6), look_amt=0.5 * ease(lin(t, 0.3, 0.8)))


TWO_AL = two_cam(A8, L_SPOT, z=0.36, pad=0.62, lens=32, dy=0.05, dx=0.04, h=0.5, tz=0.42)   # 아델-래리 투샷 (허니 배경)


def c08_cam(S, t):
    win = Cam((0.40, 0.98, 0.98), (1.08, 2.45, 0.98), 30)
    return switch(t, (0, win), (e_("e5n025") + 0.6, TWO_AL))


# ---- c09 동물원 단골 → 정적 1초 → 들어가는 건 안 해 봤네
def c09_pose(S, t):
    apt(S, pile=True)
    L, a, h = S.larry, S.adele, S.honey
    t29, t30, t31, t32 = s_("e5n029"), s_("e5n030"), s_("e5n031"), s_("e5n032")
    larry_at(S, L_SPOT, cheat_face(L_SPOT, A8, 0.5))
    S.show(S.extra["trash_bag"], (L_SPOT[0] + 0.2, L_SPOT[1] + 0.18, 0.0), (0, 0, R(30)))
    hp = HONEY_HEAD
    if t30 - 0.1 < t < e_("e5n030") + 0.4:      # 엄지로 허니 가리킴
        k = back(lin(t, t30 - 0.1, t30 + 0.15))
        L.root.rotation_euler.z = lerp(cheat_face(L_SPOT, A8, 0.5), face_dir(-0.6, -0.5), k)
        larry_arm(L, "r", 70 * k, 35 * k)
        L.neck.rotation_euler.z += R(25) * k
    else:
        larry_arm(L, "l", 20, 10)
    a_turn = cheat_face(A8, L_SPOT, 0.5)
    if t > t31 - 0.1:
        a_turn = lerp(a_turn, cheat_face(A8, H_SEAT, 0.6), back(lin(t, t31 - 0.1, t31 + 0.1)))
    adele_at(S, A8, a_turn)
    if t < t30:
        HB.adele_pose_shrug(a, back(lin(t, t29, t29 + 0.25)))
        S.expr(a, {"angry": 0.6, "wide": 0.4})
        HB.look_at(a, (L_SPOT[0], L_SPOT[1], 0.5), 0.7)
    elif t < t31 - 0.1:
        S.expr(a, {"deadpan": 0.5, "shock": 0.5})
        HB.look_at(a, hp, ease(lin(t, t30 + 0.2, t30 + 0.5)) * 0.8)
        AF(a, "l", 15)
        AF(a, "r", 15)
    else:
        d31 = e_("e5n031") - t31
        mid = t31 + 0.45 * d31
        if t < mid:      # 탈출 단골이지! — 날개로 허니 가리킴
            HB.adele_pose_point(a, "r", hp, back(lin(t, t31, t31 + 0.15)))
            AF(a, "l", 20)
        else:            # 들어가는 건 못 해! — 날개 X
            HB.adele_pose_arms_crossed(a, back(lin(t, mid, mid + 0.15)))
            S.adele_body(tilt=R(6))
        S.expr(a, {"angry": 0.8, "smug": 0.2})
        HB.look_at(a, hp, 0.8)
    # 허니: 씹는 중 → 정적에 멈춤 → 눈만 천천히 아델 쪽
    stop = e_("e5n031") + 0.08
    couch_honey(S, t, "c09", chew_amt=1.0 if t < stop else 0.0)
    if t >= stop:
        if not says("c09", "honey", t, 0.03):
            S.talk_override(h, 0.15)
        k = ease(lin(t, stop + 0.1, t32 - 0.05))
        HB.look_at(h, (A8[0], A8[1], 0.6), 0.55 * k)
        S.expr(h, {"deadpan": 0.8, "sleepy": 0.2 * (1 - k), "smug": 0.2 * k})
        h._force_blink = 0.0


def c09_cam(S, t):
    stop = e_("e5n031") + 0.05
    if t < stop:
        return TWO_AL
    x = ease(lin(t, stop, e_("e5n032")))
    return push(H_CU0, H_CU1, x)


# ---- c10 바닥 파기 → 강 밑으로 → 쑥
HD = (DIG[0] - 0.01, DIG[1] + 0.27)      # 파기 자리 (구멍 뒤, 카메라를 보고 팜)
A10 = (0.10, 0.50)
CAM_C10 = Cam((0.14, -1.05, 0.88), (0.08, 0.80, 0.36), 27)


def c10_pose(S, t):
    X = _X()
    t33, t34, t35, t36 = s_("e5n033"), s_("e5n034"), s_("e5n035"), s_("e5n036")
    d0 = 0.95                                   # 파기 시작
    apt(S, dig=ease(lin(t, d0, d0 + 0.55)), pile=True)
    a, h, L = S.adele, S.honey, S.larry
    # 허니: 소파에서 폴짝 → 전력 질주 → 구멍 자리에서 파기
    P0 = (H_SEAT[0] + 0.04, H_SEAT[1] - 0.24)
    if t < 0.25:
        k = 1 - lin(t, 0.0, 0.25)
        HB.sit_at(S, h, lerp(P0[0], H_SEAT[0], k), lerp(P0[1], H_SEAT[1], k), H_SEAT_Z, H_TURN, amt=k, hop_h=0.08)
        S.expr(h, {"deadpan": 1.0})
    elif t < d0:
        HB.walk_path(S, h, [P0, (-0.22, 1.22), (0.18, 0.86), HD], [0.25, 0.5, 0.75, d0], t, turn_to=0.0, rate=4.2)
        HB.lean(h, 1.0, 22)
        S.expr(h, {"deadpan": 0.6, "angry": 0.4})
    elif t < t35:
        S.place(h, HD[0], HD[1], 0.0, 0.0)
        speak = beat(t, t34 - 0.05, e_("e5n034"))
        HB.dig(h, ease(lin(t, d0, d0 + 0.25)) * (1 - 0.5 * speak), t)
        if speak > 0:
            HB.look_at(h, CAM_C10.loc, speak)
        S.expr(h, {"deadpan": 1.0})
        X.dust(S, "a", (DIG[0], DIG[1], 0.0), t, d0, dur=1.0, spread=0.4, rise=0.3)
    else:
        # 이미 허리까지 땅속: 구멍 한가운데로 미끄러져 들어가며 똑바로 → 036 → 쑥
        k = ease(lin(t, t35, t36 - 0.05))
        dive = ease(lin(t, e_("e5n036") - 0.05, e_("e5n036") + 0.25))
        S.place(h, lerp(HD[0], DIG[0], k), lerp(HD[1], DIG[1] + 0.04, k), 0.0, lerp(0.0, -0.33, k) - 0.5 * dive)
        HB.dig(h, (1 - k) + 0.25 * k, t)
        if dive == 0:
            HB.look_at(h, CAM_C10.loc, k * 0.7)
        S.expr(h, {"deadpan": 1.0})
        X.dust(S, "a", (DIG[0], DIG[1], 0.0), t, d0, dur=1.0, spread=0.4, rise=0.3)
        X.dust(S, "b", (DIG[0], DIG[1], 0.0), t, e_("e5n036"), dur=0.9, spread=0.3, rise=0.4)
    # 아델: 따라 뛰며 퍼덕 → 구멍 옆
    walking = HB.adele_walk(S, a, A8, A10, 0.3, 1.2, t, rate=3.6, turn_to=cheat_face(A10, DIG, 0.4), flips=False)
    S.expr(a, {"angry": 0.7, "shock": 0.3})
    if t < t34 - 0.05 or walking:
        HB.adele_pose_flail(a, t, 1.0, hz=4.5)
    elif t < t35 - 0.05:
        HB.adele_pose_hands_on_hips(a, 0.8)
    else:
        k = back(lin(t, t35 - 0.05, t35 + 0.15))
        AF(a, "l", lerp(20, 95, k), 30 * k)
        AF(a, "r", lerp(20, 95, k), 30 * k)
        S.adele_body(tilt=R(14) * k)
        S.expr(a, {"shock": 1.0})
    hx, hy = h.root.location.x, h.root.location.y
    HB.look_at(a, (hx, hy, 0.25), 0.7)
    # 래리: 뒤에서 구경 (팔짱 흉내)
    larry_at(S, L_SPOT, cheat_face(L_SPOT, DIG, 0.4))
    S.show(S.extra["trash_bag"], (L_SPOT[0] + 0.2, L_SPOT[1] + 0.18, 0.0), (0, 0, R(30)))
    L.neck.rotation_euler.x += R(15)


def c10_cam(S, t):
    return CAM_C10 if t < 0.95 else Cam((0.28, -0.52, 0.72), (0.27, 0.64, 0.36), 28)


# ---- c11 구멍에 대고: 왼쪽! 아니, 네 왼쪽!
A11 = (DIG[0] - 0.02, DIG[1] + 0.32)


def c11_pose(S, t):
    apt(S, dig=1.0, pile=True)
    a, L = S.adele, S.larry
    t37, t38 = s_("e5n037"), s_("e5n038")
    adele_at(S, A11, 0.0)
    S.adele_body(tilt=R(26) * ease(lin(t, 0.0, 0.25)) * (1 - 0.6 * ease(lin(t, t38 - 0.25, t38 + 0.1))))
    d37 = e_("e5n037") - t37
    m1 = t37 + 0.42 * d37
    if t < m1:                         # 허니! 왼쪽! — 자기 왼쪽
        HB.adele_pose_point(a, "l", (A11[0] + 0.6, A11[1] - 0.3, 0.1), back(lin(t, t37 + 0.25, t37 + 0.4)), look=False)
        AF(a, "r", 20)
        S.expr(a, {"angry": 0.8, "wide": 0.2})
    elif t < t38 - 0.25:               # 아니, 네 왼쪽! — 반대쪽
        HB.adele_pose_point(a, "r", (A11[0] - 0.6, A11[1] - 0.3, 0.1), back(lin(t, m1, m1 + 0.15)), look=False)
        AF(a, "l", 20)
        S.expr(a, {"angry": 1.0})
    else:                              # 멈칫 → 땅속에서 왼쪽이 어디야?! (으쓱, 고개 갸웃)
        HB.adele_pose_shrug(a, back(lin(t, t38 - 0.1, t38 + 0.15)))
        S.expr(a, {"shock": 0.7, "wide": 0.3})
        a.head.rotation_euler.y += R(-14) * ease(lin(t, t38, t38 + 0.3))
    # 래리: 구멍 건너편에서 같이 들여다봄
    larry_at(S, (DIG[0] + 0.36, DIG[1] + 0.12), face_dir(-1.0, -0.4))
    L.spine.rotation_euler.x += R(14)
    L.neck.rotation_euler.x += R(20)


def c11_cam(S, t):
    return Cam((0.38, -0.36, 1.22), (0.48, 0.47, 0.18), 30)


# ---- c12 사르코 등장 (바닥 밑 빗자루 쿵쿵)
A12 = (0.40, 0.70)
L12 = (0.70, 0.86)
THUMPS = (0.05, 0.3, 0.55)


def thump_k(t, extra=()):
    k = 0.0
    for tt in tuple(THUMPS) + tuple(extra):
        k = max(k, hop(t, tt, 0.16, 1.0))
    return k


def c12_pose(S, t):
    apt(S, dig=1.0)
    a, L = S.adele, S.larry
    t39, t40, t41, t42 = s_("e5n039"), s_("e5n040"), s_("e5n041"), s_("e5n042")
    jk = thump_k(t, (t42 + 0.25,))
    S.show(S.extra["collection"], (PILE[0], PILE[1], TABLE_Z + 0.004 + 0.035 * jk), scale=1.0)
    for i, p_ in enumerate(S.extra["falling_pebbles"][:6]):
        rr = random.Random(i)
        S.show(p_, (PILE[0] + rr.uniform(-0.18, 0.18), PILE[1] + rr.uniform(-0.12, 0.12),
                    TABLE_Z + 0.015 + 0.05 * jk * rr.uniform(0.6, 1.4)), (jk * i, jk * 2, i))
    # 아델/래리: 쿵마다 폴짝, 바닥 내려다봄 → 041 구멍 쪽 → 042 서로 봄
    adele_at(S, A12, cheat_face(A12, L12, 0.6))
    S.adele_body(lift=0.05 * jk)
    larry_at(S, L12, cheat_face(L12, A12, 0.6))
    L.root.location.z += 0.04 * jk
    look_dn = (DIG[0], DIG[1], 0.0)
    if t < t40:
        k = 1.0 if t < t39 else 0.6
        AF(a, "l", 60 * k + 20 * jk, 20)
        AF(a, "r", 60 * k + 20 * jk, 20)
        S.expr(a, {"shock": 1.0})
        HB.look_at(a, look_dn, 0.6)
        larry_arm(L, "l", 60, 30)
        larry_arm(L, "r", 60, 30)
    else:
        S.expr(a, {"shock": 0.5, "wide": 0.5} if t < t42 else {"shock": 1.0})
        HB.look_at(a, look_dn, 0.8)
        HB.adele_pose_shrug(a, beat(t, t40, e_("e5n040") + 0.2))
        L.neck.rotation_euler.x += R(25)
        if t > t42:
            AF(a, "l", 70 + 30 * jk, 15)
            AF(a, "r", 70 + 30 * jk, 15)
            larry_arm(L, "l", 60 * jk + 20, 25)
            larry_arm(L, "r", 60 * jk + 20, 25)


def c12_cam(S, t):
    wide = Cam((0.02, -1.30, 1.0), (0.02, 0.72, 0.36), 24)
    med = two_cam(A12, L12, z=0.34, pad=0.7, lens=30)
    return switch(t, (0, wide), (s_("e5n040") - 0.05, med))


# ---- c13 월세 $5 맨해튼 직통 / 반 내놔
L13 = (DIG[0] + 0.27, DIG[1] + 0.10)
SIGN13 = (DIG[0] + 0.06, DIG[1] - 0.12)
A13 = (DIG[0] - 0.22, DIG[1] + 0.22)


def c13_pose(S, t):
    apt(S, dig=1.0)
    a, L = S.adele, S.larry
    t43, t44 = s_("e5n043"), s_("e5n044")
    # 래리: 팻말 쾅 꽂기 (0~0.35) → 엄지 척 (초역세권) → 사르코에 폴짝 → 손가락 셈
    larry_at(S, L13, cheat_face(L13, A13, 0.7))
    sg = S.extra["rent_sign_ko"]
    k = back(lin(t, 0.0, 0.3))
    S.show(sg, (SIGN13[0], SIGN13[1], lerp(0.22, -0.03, min(1.0, k))), (0, 0, R(-6)))
    if t < 0.35:
        larry_arm(L, "r", 60, -20)
        L.spine.rotation_euler.x += R(18)
    elif t < t44 - 0.05:
        d43 = e_("e5n043") - t43
        thumb = beat(t, t43 + 0.55 * d43, t44 - 0.4)
        larry_arm(L, "r", 85 * thumb, 30 * thumb)
        S.L.larry_grab(L, "r", thumb)
        larry_arm(L, "l", 25, 15)
    else:
        jump = hop(t, t44, 0.3, 0.07)
        L.root.location.z += jump
        k2 = back(lin(t, t44, t44 + 0.2))
        larry_arm(L, "l", 80 * k2, 50 * k2)
        larry_arm(L, "r", 80 * k2, 50 * k2)
        L.neck.rotation_euler.x += R(25) * ease(lin(t, t44 + 0.4, t44 + 0.7))
    # 아델: 팔짱, 래리 째려봄 → 사르코에 폴짝
    adele_at(S, A13, cheat_face(A13, L13, 0.7))
    HB.adele_pose_arms_crossed(a, 1.0 if t < t44 else 1 - ease(lin(t, t44, t44 + 0.2)))
    if t >= t44:
        S.adele_body(lift=hop(t, t44, 0.3, 0.06))
        AF(a, "l", 80 * back(lin(t, t44, t44 + 0.2)), 15)
        AF(a, "r", 80 * back(lin(t, t44, t44 + 0.2)), 15)
        S.expr(a, {"shock": 1.0})
        HB.look_at(a, (DIG[0], DIG[1], 0.0), 0.7)
    else:
        S.expr(a, {"deadpan": 0.8, "angry": 0.2})
        HB.look_at(a, (L13[0], L13[1], 0.5), 0.8)


def c13_cam(S, t):
    return two_cam(A13, L13, z=0.40, pad=0.6, lens=30, dx=0.02, dy=-0.05)


# ================================================================ CUTS
CUTS = [
    # ---------------- 콜드 오픈 (밤)
    _cut("c01", c01_pose, c01_cam, "night",
         sfx=[(0.1, "slurp", 1.6), (s_("e5n003") - 0.05, "whoosh", 0.3)],
         note="노트북에 붙은 아델 / 에어컨이랑? / 냉장고는… 동거였어"),
    _cut("c02", c02_pose, c02_cam, "night",
         sfx=[(s_("e5n008") + 0.6, "whoosh", 0.6), (s_("e5n010") - 0.05, "flap")],
         note="라이브캠 도로시 걷기·고개(아델 따라함)·포물선 / 1.3미터야! 천재야!"),
    _cut("c03", c03_pose, c03_cam, "night",
         extra_lines=[("e5n013", PLAN["c03"]["dur"] + 0.3)],
         note="수배 전단 $500 줌인 / 혀 멈춤 정적 0.7 / 작년엔 천 달러였어 (+ 타이틀 내레이션)"),
    # ---------------- 1막 (낮)
    _cut("c05", c05_pose, c05_cam, "day",
         sfx=[(0.0, "rip"), (0.8, "thud"), (s_("e5n016") - 0.05, "squawk")],
         music=[(0.0, "bumper")],
         note="조약돌 와르르 / 아무거나 줘 / 반지야! 집이야! 연금이야!!"),
    _cut("c06", c06_pose, CAM_C06, "day",
         sfx=[(e_("e5n017") - 0.32, "whoosh", 0.35), (e_("e5n017") + 0.06, "chew", 0.5),
              (e_("e5n019") - 0.32, "whoosh", 0.35), (e_("e5n019") + 0.06, "chew", 0.5),
              (e_("e5n021") - 0.05, "chew", 0.7)],
         note="착한 척(와작) / 전과(와작) / 완벽해 → 날개 위에서 낼름 / 맛도 완벽해"),
    _cut("c07", c07_pose, c07_cam, "day",
         sfx=[(0.0, "flap"), (e_("e5n023") + 0.03, "thud")],
         note="거꾸로 들고 탈탈 / 리모컨 툭 / 소화 중"),
    _cut("c08", c08_pose, c08_cam, "day",
         sfx=[(0.0, "window_slide"), (e_("e5n025") + 0.4, "thud"), (s_("e5n026") - 0.1, "rip", 0.3)],
         note="래리 창문 (노크 없음) / 사랑 특가 / 남극… 퀸즈점"),
    _cut("c09", c09_pose, c09_cam, "day",
         note="얘 보내 / 탈출 단골이지! / 정적 1.0 / ……들어가는 건 안 해 봤네"),
    _cut("c10", c10_pose, c10_cam, "day",
         sfx=[(0.25, "thud"), (0.95, "wood_crack"), (1.0, "scrub", 2.6), (e_("e5n036") - 0.05, "whoosh", 0.4)],
         note="소파에서 질주 → 마루 파기 / 밑으로 / 지하철도 하는데 / 쑥"),
    _cut("c11", c11_pose, c11_cam, "day",
         note="구멍 하이앵글 / 왼쪽! 아니, 네 왼쪽! / 땅속에서 왼쪽이 어디야?!"),
    _cut("c12", c12_pose, c12_cam, "day",
         sfx=[(THUMPS[0], "thud"), (THUMPS[1], "thud"), (THUMPS[2], "thud"),
              (s_("e5n042") + 0.25, "thud")],
         note="바닥 밑 빗자루 쿵쿵 / 사르코 Hey! 소음! / 지나가는 중 / 월요일에 지나가!"),
    _cut("c13", c13_pose, c13_cam, "day",
         sfx=[(0.25, "thud"), (s_("e5n044") - 0.02, "thud")],
         note="월세 $5 맨해튼 직통 팻말 / 초역세권 / 내 천장이야! 반 내놔!"),
]


# ---- 2부 (범퍼 1 ~ 태그): ep5_part2.py 의 CUTS 를 붙인다
try:
    from ep5_part2 import CUTS as _P2
    CUTS += _P2
except ImportError:
    pass
