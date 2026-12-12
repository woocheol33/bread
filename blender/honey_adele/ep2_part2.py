"""2화 — 작가 2: 2막(잠복 / 땅속의 돌) + 태그.  c17 ~ c28.  ep2_cuts.py 끝에서 CUTS 로 이어 붙는다.

대본 컷 14~25 = 여기 c17~c28.
  c17 잠복 와이드 (사르코 V.O.: 상자 치워 / 펭귄이에요 / 펭귄 치워)
  c18 눈싸움 (구멍 속 눈 CU ↔ '돌' CU, 눈물·파르르·깜빡 → 상자 분해서 부르르) → 쿵쿵 / 허니? / (땅속) 몰라. 파면 나와.
  c19 앞발 톡톡 → 상자 폭발, 아델이 래리를 쪼아댐 / 나를?! / 펭귄은 중고가 얼마야?
  c20 맨 아래 계단 붕괴 + 흙먼지, 허니 머리 쑥 / …나왔네.
  c21 굴 하이앵글 → 돌에서 머리가 천천히 / 내 돌에… 머리가 났어. (큰 웃음)
  c22 거북 CU 다큐 내레이션 → 풀백
  c23 구멍 가장자리: 내 핫소스! / 내 돌! → 거북이 조약돌 상자 끌어안음(인서트) → 사르코 / 증거가 산더미예요!
  c24 휙팬 삼세번: 보세요 → 굴(절반, 우물우물) → 잠깐만요! → 굴(없음, 꿀 범벅 + 빈 핫소스) / 먹으면 돼.
  c25 판자처럼 굳어 쓰러지는 허니 → 죽었어! / 반품은 안 되겠지? → 코골이, 눈 번쩍 / 습관이야. 한 박스 더 있어?
  c26 증거는?! / 허니 배 속에요 / 가서 자라! (창 불 꺼짐) → 거북 등딱지 딸깍
  c27 태그: 라디에이터 옆 상자 속 거북 + 선물 돌 / 무리가 셋 / 상관없어 / 택배요~! → 빈 상자
  c28 창밖: 거북이 새 택배를 끌고 감(등에 조약돌) / 잠복할까? / …난 잔다.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, waddle, trot, hop, wobble  # noqa: E402
from ep2_cuts import (D, seq, adele_flap, adele_point, adele_display, cam_push, apt_aftermath,  # noqa: E402
                      larry_arms, chew, honey_dirt, larry_up, head_pt)
import honey_biped as HB  # noqa: E402  (두발 허니/아델/래리 포즈 API)
from mathutils import Vector  # noqa: E402

R = math.radians
ZL = 1.08                       # 층계참 높이
SX = 40.0                       # 계단 세트 x
BOXP = (40.22, -0.62)           # 미끼 상자 (층계참)
ROCK = (39.62, -1.0, ZL)        # 화분 옆 '돌' (오늘 밤 위치)
HOLE = (40.0, -2.64)            # 무너진 맨 아래 계단 구멍
BC = (80.0, 0.0, 0.0)           # 굴 중심


def K():
    import ep2_kit
    return ep2_kit


def speech_end(T, lid):
    """음성 wav 뒤 무음(약 0.2초, 2막 음성은 꼬리 무음을 잘라 둠) 을 뺀 실제 말 끝."""
    return T[lid][1] - 0.2


# ---------------------------------------------------------------- 이 파트 전용 소품 (처음 쓸 때 만듦)
def extras(S):
    if "p2" in S.extra:
        return S.extra["p2"]
    import bpy
    import animals as A
    import set_apartment as SA
    k = K()
    out = {}
    glaze = A.principled("honey_glaze", (0.55, 0.26, 0.02), rough=0.05, sss=0.6, coat=1.0)
    g = k._empty("p2_glaze")
    rnd = random.Random(4)
    for i in range(7):
        A.sphere("p2_glaze_drop", rnd.uniform(0.007, 0.012), glaze,
                 (rnd.uniform(-0.03, 0.03), rnd.uniform(-0.04, 0.02), rnd.uniform(-0.035, -0.005)), g, scale=(1, 1.2, 1.6))
    out["glaze"] = k._park(S, g)
    kraft = bpy.data.materials.get("kraft") or A.principled("p2_kraft", (0.45, 0.3, 0.16), rough=0.8)
    scrap = SA.box("p2_scrap", (0.12, 0.09, 0.004), (0, 0, 0), kraft, rot=(R(10), R(20), 0))
    out["scrap"] = k._park(S, scrap)
    # 위층(사르코) 창 커튼: 밤엔 빛남 → '쾅' 뒤 꺼짐
    cur = [o for o in bpy.data.objects if o.name.startswith("win3_curtain") and o.location.x > 30]
    out["curtain"] = cur[0] if cur else None
    out["curtain_glow"] = cur[0].material_slots[0].material if cur else None
    out["curtain_dark"] = A.principled("p2_curtain_off", (0.03, 0.022, 0.015), rough=0.9)
    ld = bpy.data.lights.new("p2_fill", "AREA")
    ld.energy, ld.color, ld.size = 12.0, (1.0, 0.78, 0.55), 0.5
    fo = A.link(bpy.data.objects.new("p2_fill", ld))
    out["fill"] = k._park(S, fo)
    S.extra["p2"] = out
    return out


def fill_at(S, loc, target, energy=12.0):
    """얼굴 보조광 (굴 속 CU 용)."""
    from mathutils import Vector
    f = extras(S)["fill"]
    f.data.energy = energy
    S.show(f, loc, (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler())


def stoop_base(S, broken=False, lights_on=True):
    k = K()
    e = extras(S)
    if e["curtain"] is not None:
        m = e["curtain_glow"] if (lights_on or e["curtain_dark"] is None) else e["curtain_dark"]
        e["curtain"].material_slots[0].material = m
    if broken:
        k.step_break(S, 1.0)


def burrow_roots(S, show=True):
    """굴 천장 뿌리 표시/숨김 (c25 허니 CU 에서 카메라 앞을 가로막음). 굴 쓰는 컷은 매 프레임 상태를 지정."""
    rs = S.extra.get("p2_roots")
    if rs is None:
        import bpy
        rs = S.extra["p2_roots"] = [o for o in bpy.data.objects if o.name.startswith("burrow_root")]
    for o in rs:
        o.hide_render = not show
        o.hide_viewport = not show


def turtle_rock(S, loc=ROCK, turn=R(35)):
    return K().turtle_at(S, loc, turn, neck=0.0, close=1.0)


def fbox(S, loc, rot=(0, 0, 0)):
    return S.show(S.extra["box_fragile"], loc, rot)


# =================================================================== 2막 1장 — 잠복 (계단, 밤)
# c17 — 와이드 → 상자 미디엄: Hey! 계단에 상자 치워! / 상자 아니에요. 펭귄이에요. / …펭귄 치워!
C17_L, C17_T, C17_END = seq(0.25, [("e2l037", 0.0), ("e2l038", 0.12), ("e2l039", 0.45)])
C17_CUT = C17_T["e2l038"][0] - 0.05


def c17_pose(S, t):
    k = K()
    stoop_base(S)
    turtle_rock(S)
    s0, s1 = C17_T["e2l038"]
    q0, q1 = C17_T["e2l039"]
    # 상자: 대답할 때 자존심 있게 들썩, '펭귄 치워' 에 움찔 → 털썩
    bob = 0.012 * abs(math.sin((t - s0) * 14)) if s0 < t < s1 - 0.4 else 0.0
    flinch = back(lin(t, q0 + 0.1, q0 + 0.3)) * (1 - ease(lin(t, q1 - 0.3, q1 + 0.2)))
    slump = ease(lin(t, q1 - 0.3, q1 + 0.1))
    fbox(S, (BOXP[0], BOXP[1], ZL + bob + 0.03 * flinch), (R(-5) * flinch + R(4) * slump, 0, R(-6) * slump))
    up = ease(lin(t, 0.15, 0.5)) * (1 - ease(lin(t, s0 + 0.3, s0 + 0.6)))
    up2 = back(lin(t, q0 + 0.05, q0 + 0.25))
    look_up = max(up, up2 * (1 - slump))
    bl = 1.0 if (s1 - 0.6 < t < s1 - 0.48) else 0.0
    k.fragile_eyes(S, 1.0, blink=bl * (1 - slump) + 0.45 * slump, look=(0.0, 0.009 * look_up - 0.004 * slump),
                   wide=1.0 + 0.3 * flinch)


def c17_cam(S, t):
    if t < C17_CUT:   # 와이드: 위층 창(사르코)에서 계단 위 상자로 틸트다운
        x = ease(lin(t, 0.6, C17_T["e2l037"][1] - 0.1))
        return Cam((40.55, -7.4, 1.6), (40.05, -0.6, lerp(3.6, 2.2, x)), 24)
    x = ease(lin(t, C17_CUT, C17_CUT + 3.5))
    return cam_push(Cam((40.3, -3.2, 1.5), (39.95, -0.75, 1.42), 30), Cam((40.28, -2.85, 1.52), (39.98, -0.75, 1.45), 32), x)


# c18 — 눈싸움: 눈구멍 CU ↔ '돌' CU (눈물·파르르·깜빡) → 분해서 부르르 → 쿵쿵 / 허니? 어디야? / (땅속) 몰라. 파면 나와.
C18_SH = (0.7, 1.4, 2.1)               # 컷 전환: 눈 → 돌 → 눈 → (깜빡) ...
C18_BLINK = 2.4
C18_SHUD = (2.55, 3.0)
C18_THUD = (3.15, 3.45)
C18_L, C18_T, C18_END = seq(3.7, [("e2l040", 0.0), ("e2l041", 0.3)])


def c18_pose(S, t):
    k = K()
    stoop_base(S)
    turtle_rock(S)
    shud = math.sin(math.pi * lin(t, *C18_SHUD))
    jolt = hop(t, C18_THUD[0], 0.16, 0.035) + hop(t, C18_THUD[1], 0.16, 0.045)
    rz = R(3.5) * math.sin(t * 60) * shud
    fbox(S, (BOXP[0], BOXP[1], ZL + jolt + 0.004 * abs(math.sin(t * 50)) * shud), (R(2) * jolt * 20, rz, rz * 0.5))
    tear = ease(lin(t, 1.4, 2.3))
    trem = 0.0
    if C18_SH[2] < t < C18_BLINK:
        trem = 0.25 + 0.2 * abs(math.sin(t * 47))
    bl = 1.0 if C18_BLINK <= t < C18_BLINK + 0.12 else trem
    if C18_SHUD[0] < t < C18_SHUD[1]:
        bl = 0.55   # 분해서 찡그림
    look = (-0.006, -0.003)
    if t > C18_THUD[0]:   # 쿵 → 발밑 내려다봄
        look = (0.0, -0.009)
    if t > C18_T["e2l040"][0]:
        look = (0.004 * math.sin(t * 3), -0.008)
    tr = tear if t < C18_BLINK else 0.5 + 0.5 * ease(lin(t, C18_BLINK, C18_BLINK + 0.6))
    k.fragile_eyes(S, 1.0, blink=bl, tear=tr if t < C18_THUD[0] else 0.0,
                   look=look, wide=1.0 + 0.25 * (t > C18_THUD[0]) * ease(lin(t, C18_THUD[0], C18_THUD[0] + 0.1)))


def c18_cam(S, t):
    eye = Cam((40.27, -1.32, 1.645), (40.22, -0.8, 1.648), 40)
    eye_tight = Cam((40.26, -1.22, 1.648), (40.22, -0.8, 1.65), 40)
    rock = Cam((39.98, -0.8, 1.22), (39.62, -1.0, 1.1), 45)
    if t < C18_SH[0]:
        return eye
    if t < C18_SH[1]:
        return rock
    if t < C18_THUD[0] - 0.05:
        return cam_push(eye, eye_tight, ease(lin(t, C18_SH[1], C18_BLINK)))
    return Cam((40.4, -2.55, 1.28), (39.95, -0.75, 1.36), 30)


# c19 — 앞발 톡톡 → 상자 폭발 / 덤벼! 꽈아아악! / 아야! 나야! 상자 주우러 왔어! / 나를?! / …펭귄은 중고가 얼마야?
C19_TAPS = (0.3, 0.62)
C19_BURST = 0.95
C19_L, C19_T, C19_END = seq(1.1, [("e2l042", 0.0), ("e2l043", 0.0), ("e2l044", 0.05), ("e2l045", 0.3)])
LARRY19 = (40.66, -0.95)
L19_TURN = face_dir(-1.0, -0.35)       # 아델 쪽 + 관객 쪽 3/4


def c19_pose(S, t):
    k = K()
    stoop_base(S)
    turtle_rock(S)
    a, L = S.adele, S.larry
    p0, p1 = C19_T["e2l043"]
    n0, n1 = C19_T["e2l044"]
    m0, m1 = C19_T["e2l045"]
    # 래리: 두 발로 서서 앞발로 상자 톡톡 → 쪼이자 두 팔로 머리 감싸고 뒷걸음 → 턱 쓰다듬으며 계산
    rec = ease(lin(t, p0 - 0.3, p0 + 0.2)) * (1 - ease(lin(t, n1, n1 + 0.4)))
    lx = LARRY19[0] + 0.04 * rec        # 뒷걸음은 관객 쪽 대각선 (난간 기둥 뒤로 숨지 않게)
    larry_up(S, lx, LARRY19[1] - 0.08 * rec, L19_TURN, ZL)
    if t < C19_BURST:
        tap = sum(math.sin(math.pi * lin(t, c, c + 0.2)) for c in C19_TAPS)
        larry_arms(S, up=45 + 22 * tap, spread=-12, side="r")
    else:
        jump = hop(t, C19_BURST, 0.3, 0.08)
        L.root.location.z += jump
        guard = max(rec, math.sin(math.pi * lin(t, C19_BURST, C19_BURST + 0.6)))
        larry_arms(S, up=95 * guard, spread=25 * guard)
        L.root.rotation_euler.x = R(-10) * guard
        if guard > 0.1:
            L.neck.rotation_euler.z += R(14) * math.sin(t * 21) * (p0 < t < p1)
        if t > m0 - 0.2:   # 턱 쓰다듬으며 계산 (관객 쪽 3/4)
            c = ease(lin(t, m0 - 0.2, m0 + 0.15))
            larry_arms(S, up=80 * c, spread=-35 * c, side="r")
            L.root.rotation_euler.z = HB._alerp(L19_TURN, face_dir(-0.4, -1.0), c)
            L.neck.rotation_euler.x += R(-8) * c
            L.neck.rotation_euler.z += R(-12) * c
    # 상자 → 폭발해 뒤로 날아감
    if t < C19_BURST:
        tapj = sum(hop(t, c + 0.02, 0.12, 0.012) for c in C19_TAPS)
        fbox(S, (BOXP[0], BOXP[1], ZL), (0, R(-3) * tapj * 60, 0))
        look = (0.008, 0.0) if t > C19_TAPS[0] + 0.1 else (0.0, 0.0)
        k.fragile_eyes(S, 1.0, look=look, wide=1.0 + 0.3 * (t > C19_TAPS[1] + 0.1))
    else:
        u = lin(t, C19_BURST, C19_BURST + 0.75)
        if u < 1:
            px, py = lerp(BOXP[0], 39.55, u), lerp(BOXP[1], -0.15, u)
            pz = ZL + 1.5 * math.sin(math.pi * u) * (1 - 0.3 * u)
            fbox(S, (px, py, pz), (R(-300) * u, R(80) * u, R(40) * u))
        else:
            fbox(S, (39.55, -0.12, ZL + 0.19), (R(-90), 0, R(40)))
    if t < C19_BURST:
        return
    # 아델: 상자에서 튀어나와 관객 쪽으로 과시 울음 → 래리 쪽으로 돌아 미친 듯이 쪼기 → 나를?! 굳음
    turn0 = face_dir(0.2, -1)
    turnL = face_dir(1, -0.35)
    s0, s1 = C19_T["e2l042"]
    g = ease(lin(t, s1 - 0.4, s1 - 0.15))
    S.place(a, BOXP[0] + 0.1 * rec, BOXP[1] - 0.06, HB._alerp(turn0, turnL, g), ZL)
    pop = back(lin(t, C19_BURST, C19_BURST + 0.25), 2.5)
    a._lift += 0.1 * math.sin(math.pi * lin(t, C19_BURST, C19_BURST + 0.35))
    if t < s1 - 0.3:
        adele_display(S, pop)
        adele_flap(S, t, C19_BURST + 0.1, s1 - 0.3, hz=6, amp=50, base=40)
        S.expr(a, {"wide": 1.0})
        S.talk_override(a, 1.0 if s0 < t < s1 - 0.2 else 0.3)
    elif t < n0 - 0.05:   # 쪼기 (발 동동 + 날개 허둥)
        S.expr(a, {"angry": 1.0})
        ph = (t - s1) * 7.5
        pk = abs(math.sin(math.pi * ph)) ** 0.6
        a._tilt = R(10) + R(34) * pk
        HB.head(a, up=-15 * pk, roll=8 * math.sin(ph * 1.7))
        HB.adele_pose_flail(a, t, 0.8, hz=4.5)
        HB.adele_step(S, a, ph * 2.0, amp=0.7, flips=False)
    else:   # 나를?! → 굳음 (날개 쫙, 뒤로 젖힘)
        S.expr(a, {"shock": 1.0, "wide": 0.6})
        sh = back(lin(t, n0 - 0.05, n0 + 0.15))
        a._tilt = R(-12) * sh
        a._lift += hop(t, n0 - 0.02, 0.3, 0.1)
        HB.adele_flip(a, "l", 100, 10, amt=sh)
        HB.adele_flip(a, "r", 100, 10, amt=sh)
        HB.look_at(a, head_pt(L), sh)
        if t > m0 + 0.3:   # 펭귄은 중고가 얼마야? → 서서히 날개 허리 (어이없음)
            HB.adele_pose_hands_on_hips(a, HB.env(t, m0 + 0.3, None))
            S.expr(a, {"angry": 0.6, "deadpan": 0.4})


def c19_cam(S, t):
    c0 = Cam((40.62, -2.55, 1.47), (40.5, -0.75, 1.42), 32)
    c1 = Cam((40.6, -2.25, 1.42), (40.5, -0.75, 1.38), 34)
    return cam_push(c0, c1, ease(lin(t, C19_T["e2l044"][0], C19_T["e2l045"][1])))


# =================================================================== 2막 2장 — 땅속의 돌
# c20 — 맨 아래 계단 우지끈 + 흙먼지 → 허니 머리 쑥, 두리번 / …나왔네.
C20_BREAK = 0.3
C20_UP = (0.9, 1.25)
C20_L, C20_T, C20_END = seq(2.3, [("e2l046", 0.0)])


def honey_in_hole(S, up, look=0.0, center=HOLE, z_extra=0.0, rim=1.0):
    """구멍에서 상반신을 내민 허니 (두 발로 선 채 구멍 속; 앞발은 구멍 가장자리에 턱). up 0..1."""
    h = S.honey
    S.place(h, center[0], center[1] + 0.02, face_dir(0, -1), lerp(-0.66, -0.25, up) + z_extra)
    honey_dirt(S)
    HB.head(h, turn=math.degrees(look), up=-4)
    k = ease(lin(up, 0.55, 1.0)) * rim
    for side, sx in (("l", -1), ("r", 1)):
        p = (center[0] + sx * 0.17, center[1] - 0.1, 0.04)
        HB.reach(h, side, HB._hips_local(h, p), pole=(1.0, 0.3, -0.2), amt=k)
    S.expr(h, "deadpan")
    return h


def c20_pose(S, t):
    k = K()
    stoop_base(S, broken=t >= C20_BREAK)
    a, L = S.adele, S.larry
    if t < C20_BREAK:   # 우지끈 직전 덜덜
        for o in S.extra["stoop_step_intact"]:
            o.location.z += 0.006 * math.sin(t * 70) * (t > C20_BREAK - 0.2)
    k.dust(S, (HOLE[0], HOLE[1], 0.05), lin(t, C20_BREAK, C20_BREAK + 1.6), spread=0.6)
    up = back(lin(t, *C20_UP), 1.4)
    if t > C20_UP[0]:
        lk = R(35) * ease(lin(t, 1.4, 1.6)) - R(70) * ease(lin(t, 1.8, 2.0)) + R(35) * ease(lin(t, 2.15, 2.3))
        honey_in_hole(S, up, lk)
    # 계단 위: 아델·래리가 펄쩍 (서로 붙잡음) → 몸 숙여 내려다봄
    jump = hop(t, C20_BREAK, 0.35, 0.12)
    look = ease(lin(t, 1.0, 1.4))
    S.place(a, 39.74, -1.15, face_dir(0.25, -1), ZL + jump)
    S.expr(a, {"shock": 1.0})
    HB.adele_pose_flail(a, t, HB.env(t, C20_BREAK, C20_BREAK + 0.8, fade=0.1), hz=6)
    a._tilt = R(24) * look
    HB.head(a, up=-28, amt=look)
    larry_up(S, 40.36, -1.12, face_dir(-0.25, -1), ZL + hop(t, C20_BREAK + 0.05, 0.3, 0.1))
    larry_arms(S, up=90 * (C20_BREAK < t < C20_BREAK + 0.7), spread=30 * (C20_BREAK < t < C20_BREAK + 0.7))
    L.root.rotation_euler.x = R(16) * look
    L.neck.rotation_euler.x += R(20) * look


def c20_cam(S, t):
    c0 = Cam((40.4, -4.3, 0.42), (40.08, -2.3, 0.55), 32)
    c1 = Cam((40.18, -3.55, 0.26), (40.02, -2.55, 0.2), 34)
    return cam_push(c0, c1, ease(lin(t, C20_UP[0] - 0.1, C20_UP[1] + 0.5)))


# c21 — 굴 하이앵글: 상자 굴, 가운데 '돌' 에서 머리가 아주 천천히 → 깜빡 → 더 천천히 깜빡 / 내 돌에… 머리가 났어.
C21_OUT = (0.5, 2.1)
C21_B1 = (2.2, 2.5)
C21_B2 = (2.75, 3.5)
C21_L, C21_T, C21_END = seq(3.55, [("e2l047", 0.0)])
TURTLE_B = (80.0, -0.06, 0.0)


def blink_curve(t, a, b):
    return math.sin(math.pi * lin(t, a, b)) if a < t < b else 0.0


def c21_pose(S, t):
    k = K()
    k.burrow_pile(S, 1.0)
    burrow_roots(S, True)
    out = ease(lin(t, *C21_OUT))
    bl = max(blink_curve(t, *C21_B1), blink_curve(t, *C21_B2))
    k.turtle_at(S, TURTLE_B, 0.0, neck=1.0, close=1.0 - out, blink=bl, head=(R(-12) * out, 0, 0))


def c21_cam(S, t):
    hi = Cam(*S.extra["burrow"]["cams"]["high"])
    cu = Cam((80.03, -0.42, 0.17), (80.0, -0.08, 0.04), 38)
    return cam_push(hi, cu, ease(lin(t, 0.0, 1.9)))


# c22 — 거북 CU, 다큐 내레이션 → 천천히 풀백(상자 단열재 공개)
C22_L, C22_T, C22_END = seq(0.3, [("e2l048", 0.0), ("e2l049", 0.25)])


def c22_pose(S, t):
    k = K()
    k.burrow_pile(S, 1.0)
    burrow_roots(S, True)
    bl = blink_curve(t, 1.8, 2.7) + blink_curve(t, 6.0, 6.9)
    m = 0.35 * max(0.0, math.sin(t * 2.2)) * (3.0 < t < 5.5)
    k.turtle_at(S, TURTLE_B, 0.0, neck=1.0, blink=bl, head=(R(-12), R(4) * math.sin(t * 0.7), R(10) * math.sin(t * 0.5)),
                mouth=m)


def c22_cam(S, t):
    cu = Cam((79.96, -0.4, 0.1), (80.0, -0.06, 0.055), 50)
    cu2 = Cam((79.97, -0.36, 0.095), (80.0, -0.06, 0.055), 58)
    wide = Cam((80.0, -0.7, 0.28), (80.0, 0.05, 0.12), 22)
    if t < C22_T["e2l049"][0]:
        return cam_push(cu, cu2, ease(lin(t, 0.0, C22_T["e2l049"][0])))
    return cam_push(cu2, wide, ease(lin(t, C22_T["e2l049"][0] + 0.2, C22_T["e2l049"][0] + 2.4)))


# c23 — 구멍 가장자리 투샷: 내 핫소스! / 내 돌! → (인서트) 거북이 조약돌 상자를 끌어안음 → 사르코 / 증거가 산더미예요!
C23_L = [("e2l050", 0.25)]
_t51 = 0.25 + 0.55
C23_L.append(("e2l051", round(_t51, 2)))   # 거의 동시에 (의도된 겹침)
C23_INS = (_t51 + D("e2l051") - 0.15, _t51 + D("e2l051") + 0.85)
_l2, C23_T2, C23_END = seq(C23_INS[1] - 0.35, [("e2l052", 0.0), ("e2l053", 0.12)])
C23_L += _l2
C23_T = {"e2l050": (0.25, 0.25 + D("e2l050")), "e2l051": (_t51, _t51 + D("e2l051")), **C23_T2}
RIM_A = (39.7, -2.3)
RIM_L = (40.33, -2.32)
RIM_Z = 0.36


WINDOW_UP = (40.05, -0.4, 3.4)   # 위층 사르코 창


def adele_up_window(a, amt=1.0):
    """위층 창(뒤쪽 위)에 대고 말함 — 시트콤 치팅: 몸은 관객 쪽, 고개만 창 쪽으로 3/4 들어 얼굴이 읽히게."""
    HB.head(a, turn=22, up=24, amt=amt)
    a._tilt = lerp(a._tilt, R(-6), amt)


def adele_point_hole(a, amt, side="r"):
    """구멍(아델 오른쪽 앞 아래)을 옆으로 가리킴 — 카메라 쪽으로 겨누면 날개가 단축돼 안 보이므로 옆-아래로."""
    HB.adele_pose_point(a, side, local_dir=(1.0 if side == "r" else -1.0, -0.35, -0.55), amt=amt, look=False)


def rim_pair(S, t, lean_a=1.0, lean_l=1.0):
    """구멍 앞 계단(둘째 칸): 아델·래리(두 발)가 구멍을 내려다봄 — 구멍이 관객 쪽이라 얼굴이 카메라로 향한다."""
    a, L = S.adele, S.larry
    S.place(a, RIM_A[0], RIM_A[1], face_dir(0.3, -1), RIM_Z)
    a._tilt = R(26) * lean_a
    HB.head(a, up=-30 * lean_a)
    larry_up(S, RIM_L[0], RIM_L[1], face_dir(-0.3, -1), RIM_Z)
    L.root.rotation_euler.x = R(16) * lean_l
    L.neck.rotation_euler.x += R(18) * lean_l
    return a, L


def hole_pov_cam(t=0.0):
    """구멍 너머 투샷 (래리·아델이 계단 둘째 칸에서 구멍을 내려다봄)."""
    return Cam((40.05, -3.85, 0.4), (40.02, -2.45, 0.6), 28)


def c23_pose(S, t):
    k = K()
    stoop_base(S, broken=True)
    turtle_hug(S, t - C23_INS[0])
    a, L = rim_pair(S, t, 1.0, 1.0)
    l0, l1 = C23_T["e2l050"]
    d0, d1 = C23_T["e2l051"]
    q0, q1 = C23_T["e2l053"]
    s0, s1 = C23_T["e2l052"]
    # 내 핫소스! — 래리 두 팔 번쩍
    hs = back(lin(t, l0 - 0.1, l0 + 0.15)) * (1 - ease(lin(t, l1, l1 + 0.4)))
    larry_arms(S, up=125 * hs, spread=45 * hs)          # 두 팔 번쩍 (머리 위로)
    L.root.rotation_euler.x *= (1 - 0.7 * hs)
    # 내 돌! — 아델 날개로 구멍 삿대질
    st = back(lin(t, d0 - 0.1, d0 + 0.12)) * (1 - ease(lin(t, d1, d1 + 0.4)))
    adele_point_hole(a, st)
    S.expr(a, {"angry": 1.0})
    if t > s0 - 0.1:   # 위층 창(사르코)으로 휙 고개 들고 몸 젖힘
        u = back(lin(t, s0 + 0.2, s0 + 0.4))
        S.place(a, RIM_A[0], RIM_A[1], lerp(face_dir(0.3, -1), face_dir(0.2, -1), u), RIM_Z)
        a._tilt = lerp(R(26), R(-6), u)
        HB.head(a, up=-30 * (1 - u))
        adele_up_window(a, u)
        S.expr(a, {"angry": 0.6, "wide": 0.4})
        L.root.rotation_euler.x = R(16) * (1 - u)
        L.neck.rotation_euler.x += R(-40) * u
        if t > q0 - 0.1:   # 증거가 산더미예요! — 한 날개로 구멍, 한 날개 번쩍 (펄쩍)
            x = back(lin(t, q0 - 0.1, q0 + 0.15))
            adele_point_hole(a, x)                                   # 한 날개: 구멍(증거)
            HB.adele_flip(a, "l", 140, 10, amt=x)                    # 한 날개: 창에 대고 번쩍
            HB.adele_pose_wave(a, "l", t, HB.env(t, q0 + 1.2, q1 - 0.4, fade=0.15), hz=4.5)
            a._lift += hop(t, q0 + 0.9, 0.3, 0.07)
            S.expr(a, {"angry": 1.0})


def turtle_hug(S, tl):
    """굴 속 거북이 조약돌 상자를 베고 앞발로 슬금슬금 끌어안음. tl = 인서트 기준 시간."""
    k = K()
    k.burrow_pile(S, 1.0)
    burrow_roots(S, True)
    pb = S.extra["burrow"]["pebble_box"]
    g = ease(lin(tl, 0.15, 0.9))
    hx, hy = 80.2 - 0.17, 0.18 - 0.07
    pb.location.x -= 0.035 * g
    pb.location.y -= 0.02 * g
    t_ = k.turtle_at(S, (hx - 0.05 * g, hy - 0.08, 0.0), face_dir(0.9, 0.55), neck=0.8, blink=0.35 + 0.65 * ease(lin(tl, 0.7, 1.0)),
                     head=(R(8), 0, R(-10)))
    for key in ("fl", "fr"):
        lg = t_.legs.get(key)
        if lg is not None:
            lg.rotation_euler = (R(-35) * g, 0, R(25 if key == "fl" else -25) * g)
    return t_


def c23_cam(S, t):
    if t < C23_INS[0]:
        return hole_pov_cam(t)
    if t < C23_INS[1]:
        x = ease(lin(t, C23_INS[0], C23_INS[1]))
        return cam_push(Cam((79.72, -0.32, 0.24), (80.05, 0.08, 0.07), 34), Cam((79.76, -0.27, 0.22), (80.05, 0.08, 0.07), 38), x)
    return ADELE_MED


ADELE_MED = Cam((40.1, -3.7, 0.8), (39.9, -2.3, 0.7), 32)   # 아델 눈높이 미디엄 (래리 화면 오른쪽)


# c24 — 휙팬 삼세번: 보세요, 여기 증거가— → 굴(절반, 허니 우물우물) → 잠깐만요! → 굴(없음, 꿀 + 빈 핫소스) / 먹으면 돼.
C24_L1, C24_T1, _e = seq(0.15, [("e2l054", 0.0)])
C24_W1 = C24_T1["e2l054"][1] - 0.25        # 말 끊기는 순간 휙
C24_B1 = (C24_W1 + 0.12, C24_W1 + 1.4)     # 굴 (절반)
C24_L2, C24_T2, _e = seq(C24_B1[1] + 0.12, [("e2l055", 0.0)])
C24_W2 = C24_T2["e2l055"][1] - 0.12
C24_B2 = C24_W2 + 0.12
C24_L3, C24_T3, C24_END = seq(C24_B2 + 0.6, [("e2l056", 0.0)])
C24_L = C24_L1 + C24_L2 + C24_L3
C24_T = {**C24_T1, **C24_T2, **C24_T3}
HONEY_B = (79.75, 0.2)
HONEY_TURN = face_dir(-0.69, -0.72)
TURTLE_P = (80.3, -0.2, 0.0)


def honey_burrow_eat(S, t, amt):
    """굴 바닥에 철퍼덕 앉은 허니 (다리 앞으로)."""
    h = S.honey
    HB.sit_at(S, h, HONEY_B[0], HONEY_B[1], 0.0, HONEY_TURN, 1.0, hop_h=0.0)
    S.expr(h, "deadpan")
    honey_dirt(S)
    return h


def c24_pose(S, t):
    k = K()
    stoop_base(S, broken=True)
    e = extras(S)
    in_b1 = C24_B1[0] <= t < C24_B1[1]
    in_b2 = t >= C24_B2
    burrow_roots(S, True)
    if in_b1 or in_b2:
        k.burrow_pile(S, 0.5 if in_b1 else 0.0)
        k.turtle_at(S, TURTLE_P, face_dir(0.3, -1), neck=0.9, blink=0.6)
        h = honey_burrow_eat(S, t, 0.5)
        fill_at(S, (79.0, -0.45, 0.45), (79.4, 0.1, 0.1), 14.0)
        if in_b1:   # 상자 조각을 두 손으로 들고 우물우물
            chew(S, h, t, 11, 0.55)
            HB.head(h, up=-8 + 8 * math.sin(t * 9), roll=6 * math.sin(t * 4.5))
            S.show(e["scrap"], (0.0, -0.215, -0.04), (R(70), R(15) * math.sin(t * 9), R(10)), parent=h.head)
            mouth = HB._hips_local(h, HB.world_matrix(h.head) @ Vector((0.0, -0.17, -0.07)))
            for side, sx in (("l", -1), ("r", 1)):
                HB.reach(h, side, mouth + Vector((sx * 0.045, 0.01, -0.01)), pole=(1.0, 0.2, -0.7))
        else:       # 꿀 범벅 얼굴, 빈 핫소스 병을 들고 → '먹으면 돼.' (병 흔들어 보임)
            S.show(e["glaze"], (0.0, -0.2, -0.055), parent=h.head, scale=0.6)
            q0, q1 = C24_T3["e2l056"]
            HB.head(h, up=4)
            HB.look_at(h, (79.13, -0.45, 0.25), HB.env(t, q0 - 0.3, None))   # 카메라(관객) 쪽 보고 태연하게
            HB.reach(h, "r", (0.13, -0.17, 0.22 + 0.015 * math.sin(t * 14) * (t > q0)), pole=(1.0, 0.3, -0.6))
            HB.hold(h, "r", S.extra["sauce_empty"], (0.0, -0.02, -0.02), (R(-90), 0, 0))
            HB.shrug(h, HB.env(t, q0, None) * 0.8, side="l")
            if t < q0:
                chew(S, h, t, 8, 0.3)
    # 계단 쪽 (아델 미디엄)
    a, L = rim_pair(S, t, 0.0, 0.0)
    S.place(a, RIM_A[0], RIM_A[1], face_dir(0.2, -1), RIM_Z)
    adele_up_window(a)
    L.neck.rotation_euler.x += R(-30)
    S.expr(a, {"angry": 0.5, "smug": 0.5})
    s0, s1 = C24_T["e2l054"]
    x = back(lin(t, s0 + 0.3, s0 + 0.55))
    adele_point_hole(a, x)                       # 보세요 → 구멍
    HB.adele_flip(a, "l", 40, 25, amt=x)         # 다른 날개는 창 쪽으로 '보세요' 펼침
    if t > C24_W1 - 0.05:   # 휙 내려다봄
        g = back(lin(t, C24_W1 - 0.05, C24_W1 + 0.1))
        HB.head(a, turn=-22 * g, up=-64 * g)
        a._tilt = lerp(R(-6), R(28), g)
        S.expr(a, {"shock": 1.0})
    w0, w1 = C24_T["e2l055"]
    if t > w0 - 0.15:   # 잠깐만요! — 위층으로 한 날개 쳐들고 ('잠깐!') 고개는 다시 위로
        a._tilt = R(-4)
        HB.head(a, turn=0, up=0, roll=10 * math.sin(t * 9))
        HB.adele_flip(a, "r", 150, 15, amt=back(lin(t, w0 - 0.15, w0 + 0.1)))
        S.expr(a, {"shock": 0.6, "angry": 0.4})


def c24_cam(S, t):
    burrow = Cam(*S.extra["burrow"]["cams"]["high"])
    front = Cam((79.2, -0.48, 0.34), (79.6, 0.05, 0.24), 26)
    if t < C24_W1:
        return ADELE_MED
    if t < C24_B1[0]:   # 휙 (아래로)
        x = ease(lin(t, C24_W1, C24_B1[0]))
        c = ADELE_MED
        return Cam(c.loc, vlerp(c.target, (40.0, -2.6, -0.6), x), c.lens)
    if t < C24_B1[1]:
        x = 1 - ease(lin(t, C24_B1[0], C24_B1[0] + 0.15))
        return Cam(burrow.loc, (burrow.target[0], burrow.target[1], burrow.target[2] + 0.5 * x), burrow.lens)
    if t < C24_W2:
        x = ease(lin(t, C24_B1[1], C24_B1[1] + 0.12))
        return Cam(ADELE_MED.loc, vlerp((40.0, -2.6, -0.6), ADELE_MED.target, x), ADELE_MED.lens)
    if t < C24_B2:
        x = ease(lin(t, C24_W2, C24_B2))
        return Cam(ADELE_MED.loc, vlerp(ADELE_MED.target, (40.0, -2.6, -0.6), x), ADELE_MED.lens)
    x = 1 - ease(lin(t, C24_B2, C24_B2 + 0.15))
    p = ease(lin(t, C24_B2 + 0.4, C24_END))
    b2 = cam_push(front, Cam((79.2, -0.45, 0.36), (79.62, 0.08, 0.26), 30), p)
    return Cam(b2.loc, (b2.target[0], b2.target[1], b2.target[2] + 0.5 * x), b2.lens)


# c25 — 쓰러지는 나무: 판자처럼 굳음 → 천천히 옆으로 쿵 / 허니! 죽었어! / …반품은 안 되겠지? → 코골이 → 눈 번쩍 / 습관이야. 한 박스 더 있어?
C25_STIFF = 0.15
C25_FALL = (0.55, 1.65)
C25_CUT1 = 2.0
C25_L1, C25_T1, _e = seq(C25_CUT1 + 0.05, [("e2l057", 0.0), ("e2l058", 0.22)])
C25_CUT2 = C25_T1["e2l058"][1] + 0.15
C25_SNORE = (C25_CUT2 + 0.08, C25_CUT2 + 0.7)
C25_WAKE = C25_SNORE[1] + 0.1
C25_L2, C25_T2, C25_END = seq(C25_WAKE + 0.2, [("e2l059", 0.0)])
C25_L = C25_L1 + C25_L2
C25_T = {**C25_T1, **C25_T2}


def honey_plank(S, t):
    """판자처럼 뻣뻣하게 선 채로 옆으로 천천히 넘어감 — 두발이라 발끝을 축으로 나무처럼."""
    h = S.honey
    e = extras(S)
    stiff = back(lin(t, C25_STIFF, C25_STIFF + 0.15), 3.0)
    x = lin(t, *C25_FALL)
    fall = x ** 2.6 if x < 1 else 1.0
    bounce = 0.0
    if t > C25_FALL[1]:
        bounce = R(5) * math.sin((t - C25_FALL[1]) * 22) * math.exp(-(t - C25_FALL[1]) * 9)
    th = -(R(88) * fall - bounce)       # 자기 왼쪽(-X)으로 쓰러짐 → 화면 왼쪽 (빈 바닥 쪽)
    turn = HONEY_TURN
    S.place(h, HONEY_B[0], HONEY_B[1], turn, 0.13 * abs(math.sin(th)))
    h.root.rotation_euler = (0, th, turn)
    for s in ("l", "r"):                # 차렷: 팔 몸통에 딱 붙임
        HB.arm(h, s, 0, 2, 2, amt=stiff)
    HB.head(h, up=8, amt=stiff)
    S.expr(h, {"wide": 1.0 * stiff} if stiff > 0.01 else "deadpan")
    S.show(e["glaze"], (0.0, -0.2, -0.055), parent=h.head, scale=0.6)
    honey_dirt(S)
    return h


def c25_pose(S, t):
    k = K()
    stoop_base(S, broken=True)
    k.burrow_pile(S, 0.0)
    burrow_roots(S, t < C25_CUT2)     # 누운 허니 CU: 카메라 앞 뿌리 치움
    k.turtle_at(S, TURTLE_P, face_dir(0.3, -1), neck=0.9, blink=0.6)
    S.show(S.extra["sauce_empty"], (79.55, -0.15, 0.0), (0, 0, R(20)))
    h = honey_plank(S, t)
    if t < C25_CUT2:
        fill_at(S, (79.1, -0.4, 0.45), (79.5, 0.3, 0.15), 10.0)
    else:   # CU: 누운 허니 얼굴에 보조광 (검은 얼굴이 읽히게)
        hp = HB.world_matrix(h.head).translation
        fill_at(S, (hp.x - 0.3, hp.y - 0.45, hp.z + 0.3), (hp.x, hp.y, hp.z), 16.0)
    k.dust(S, (HONEY_B[0] - 0.3, HONEY_B[1] + 0.25, 0.0), lin(t, C25_FALL[1], C25_FALL[1] + 1.0), spread=0.25)
    if t > C25_CUT2:
        sn = math.sin(math.pi * lin(t, *C25_SNORE))
        S.talk_override(h, 0.3 * sn)
        h.chest.scale = (1 + 0.04 * sn, 1 + 0.04 * sn, 1)
        h._force_blink = 1.0 if t < C25_WAKE else None
        if t >= C25_WAKE:
            pop = back(lin(t, C25_WAKE, C25_WAKE + 0.12), 3)
            S.expr(h, {"wide": 1.0 - 0.6 * ease(lin(t, C25_WAKE + 0.5, C25_WAKE + 0.9)),
                       "deadpan": 0.6 * ease(lin(t, C25_WAKE + 0.5, C25_WAKE + 0.9))})
            q0, q1 = C25_T["e2l059"]
            # '한 박스 더 있어?' — 누운 채 고개만 들어 카메라(관객) 쪽, 한 손 번쩍
            m = (q0 + q1) / 2
            up = ease(lin(t, m - 0.2, m + 0.2))
            # 누운 채 (왼쪽 옆구리 바닥) 얼굴을 카메라 쪽으로: up - = 턱 당김(얼굴이 관객 쪽), turn + = 천장 쪽으로 고개 듦
            HB.head(h, turn=18 * pop + 12 * up, up=-14 * pop, roll=0)
            HB.arm(h, "r", 150 * up, 10, 30, amt=up)     # 위쪽(오른)팔 번쩍 — '한 박스 더?'
        else:
            S.expr(h, "sleepy")
    # 구멍 가장자리 (CUT1 ~ CUT2)
    a, L = rim_pair(S, t, 1.0, 1.0)
    u0, u1 = C25_T["e2l057"]
    S.expr(a, {"shock": 1.0})
    HB.adele_pose_flail(a, t, HB.env(t, u0 - 0.1, u1, fade=0.12), hz=6)
    a._lift += hop(t, u0, 0.3, 0.08)
    v0, v1 = C25_T["e2l058"]
    if t > v0 - 0.2:   # 래리: 턱 만지며 진지하게 → 아델이 홱 래리를 봄 (더블테이크)
        c = ease(lin(t, v0 - 0.2, v0 + 0.1))
        larry_arms(S, up=80 * c, spread=-35 * c, side="r")
        S.expr(a, {"shock": 0.4, "deadpan": 0.6})
        HB.look_at(a, head_pt(L), ease(lin(t, v0 + 0.6, v0 + 0.9)))
        HB.adele_pose_hands_on_hips(a, HB.env(t, v0 + 0.6, None))


def c25_cam(S, t):
    if t < C25_CUT1:
        return Cam((79.12, -0.5, 0.3), (79.55, 0.3, 0.25), 20)   # 정면: 선 허니 전신 + 화면 왼쪽으로 쓰러질 자리
    if t < C25_CUT2:
        return hole_pov_cam(t)
    hd = S.world(S.honey.head)
    x = ease(lin(t, C25_CUT2, C25_WAKE))
    d = lerp(0.8, 0.7, x)      # 굴 돔(반경 x1.25 y1.05 z0.75) 안에 머물게 — 거리 대신 화각으로 여유
    return Cam((hd.x - 0.35 * d - 0.02, hd.y - 0.92 * d, hd.z + 0.12), (hd.x + 0.07, hd.y - 0.02, hd.z - 0.02), lerp(26, 30, x))


# c26 — 계단 와이드: 증거는?! / …허니 배 속에요. / …가서 자라! (창 쾅, 불 꺼짐) → 거북 등딱지 딸깍
C26_L, C26_T, C26_END = seq(0.3, [("e2l060", 0.0), ("e2l061", 0.35), ("e2l062", 0.45)])
C26_SLAM = speech_end(C26_T, "e2l062") + 0.05
C26_INS = C26_SLAM + 0.3
C26_CLICK = C26_INS + 0.4
C26_END = C26_CLICK + 0.9


def c26_pose(S, t):
    k = K()
    stoop_base(S, broken=True, lights_on=t < C26_SLAM)
    a, L = S.adele, S.larry
    k.burrow_pile(S, 0.0)
    burrow_roots(S, True)
    cl = back(lin(t, C26_CLICK - 0.25, C26_CLICK), 1.2)
    k.turtle_at(S, TURTLE_P, face_dir(0.3, -1), neck=1.0, close=min(1.0, cl), blink=0.5)
    # 허니: 구멍에서 상반신만 (꿀 범벅) — '배 속에요' 에 배를 통통
    h = honey_in_hole(S, 1.0, R(-10))
    S.show(extras(S)["glaze"], (0.0, -0.2, -0.055), parent=S.honey.head, scale=0.6)
    s0, s1 = C26_T["e2l060"]
    d0, d1 = C26_T["e2l061"]
    g0, g1 = C26_T["e2l062"]
    pat = HB.env(t, d0 + 0.3, d1 + 0.4, fade=0.15)
    HB.reach(h, "r", (0.03, -0.16, 0.15 + 0.02 * abs(math.sin(t * 12))), pole=(1.0, 0.3, -0.6), amt=pat)
    S.place(a, RIM_A[0], RIM_A[1], face_dir(0.2, -1), RIM_Z)
    larry_up(S, RIM_L[0], RIM_L[1], face_dir(-0.2, -1), RIM_Z)
    L.neck.rotation_euler.x += R(-30)
    # 아델: 위를 보며 → '배 속에요' 기죽어 고개 푹, 날개로 허니 가리킴 → 가서 자라에 어깨 축
    look_up = 1 - ease(lin(t, d0 - 0.2, d0 + 0.2))
    HB.head(a, up=-25 * (1 - look_up))
    a._tilt = R(12) * (1 - look_up)
    adele_up_window(a, look_up)
    S.expr(a, {"angry": 0.6, "wide": 0.4} if look_up > 0.5 else {"sleepy": 0.5, "deadpan": 0.5})
    pt = ease(lin(t, d0 + 0.1, d0 + 0.4)) * (1 - ease(lin(t, d1, d1 + 0.4)))
    adele_point_hole(a, pt)
    if t > g1 - 0.2:   # 축 처짐
        HB.adele_flip(a, "l", 3, 0, amt=ease(lin(t, g1 - 0.2, g1 + 0.2)))
        HB.adele_flip(a, "r", 3, 0, amt=ease(lin(t, g1 - 0.2, g1 + 0.2)))
    # 쾅: 둘 다 움찔
    a._lift += hop(t, C26_SLAM, 0.2, 0.05)
    L.root.location.z += hop(t, C26_SLAM, 0.2, 0.04)


def c26_cam(S, t):
    if t < C26_INS:   # 위층 창(사르코) ↔ 구멍 앞 셋 — 틸트
        d0 = C26_T["e2l061"][0]
        g0 = C26_T["e2l062"][0]
        down = ease(lin(t, d0 - 0.45, d0 - 0.05)) * (1 - ease(lin(t, g0 - 0.35, g0 + 0.05)))
        # 위층 창(멀리, 와이드) ↔ 구멍 앞 셋(크레인으로 내려오며 다가감 → 인물 크게)
        return Cam(vlerp((40.55, -6.4, 1.05), (40.1, -4.3, 0.8), down),
                   vlerp((40.05, -1.5, 4.2), (40.0, -2.4, 0.6), down), lerp(26, 33, down))
    return Cam((80.4, -0.56, 0.07), (80.31, -0.23, 0.04), 45)


# =================================================================== 태그 — 셋 (아파트, 다음 날 아침)
# c27 — 라디에이터 옆: 상자 속 거북 + 선물 돌 / 무리가 셋이 됐어. / 상관없어. / (문밖) 택배요~! → 빈 상자
BOXT = (0.55, 1.55)
C27_L, C27_T, _e = seq(0.35, [("e2l063", 0.0), ("e2l064", 0.35), ("e2l065", 0.3)])
C27_TURN = C27_T["e2l065"][0] + 0.25
C27_BACK = C27_T["e2l065"][1] - 0.1
C27_END = C27_BACK + 1.4
ADELE_T = (0.18, 1.42)    # 상자 왼쪽 (둘이 상자를 사이에 두고 3/4 로 섬)
HONEY_T = (0.93, 1.45)    # 상자 오른쪽 옆 (상자 입구를 가리지 않게)


def c27_pose(S, t):
    k = K()
    apt_aftermath(S)
    a, h = S.adele, S.honey
    fbox(S, (BOXT[0], BOXT[1], 0.18), (R(-90), 0, 0))
    fill_at(S, (0.59, 1.15, 0.45), (BOXT[0], BOXT[1] + 0.1, 0.06), 6.0)   # 상자 속 거북/돌이 읽히게
    gone = t > C27_TURN + 0.3
    if not gone:
        k.turtle_at(S, (BOXT[0], BOXT[1] + 0.2, 0.0), R(15), neck=0.6, close=0.0, blink=1.0, head=(R(10), 0, 0))
        S.show(S.extra["pebble_gift"], (BOXT[0] + 0.02, BOXT[1] - 0.08, 0.012), (0, 0, R(20)))
    box_pt = (BOXT[0], BOXT[1] + 0.1, 0.1)
    door_pt = (-2.3, 0.55, 0.7)
    a_face = face_dir(0.8, -0.7)
    h_face = face_dir(-0.8, -0.7)
    door = face_dir(-1, -0.25)
    turn = back(lin(t, C27_TURN, C27_TURN + 0.18)) * (1 - back(lin(t, C27_BACK, C27_BACK + 0.18)))
    S.place(a, ADELE_T[0], ADELE_T[1], HB._alerp(a_face, door, turn))
    S.place(h, HONEY_T[0], HONEY_T[1], HB._alerp(h_face, door + R(25), turn))
    S.expr(h, "deadpan")
    HB.look_at(h, box_pt if turn < 0.5 else door_pt, 0.9)
    HB.look_at(a, box_pt if turn < 0.5 else door_pt, 0.9)
    s0, s1 = C27_T["e2l063"]
    fond = 1 - turn
    HB.head(a, roll=-14, amt=fond * 0.8)
    S.expr(a, {"smug": 0.5, "sleepy": 0.5})
    HB.adele_pose_arms_crossed(a, HB.env(t, 0.2, s1 + 0.2) * 0.8)    # 두 날개 모으고 흐뭇
    hq0, hq1 = C27_T["e2l064"]
    HB.arms_crossed(h, HB.env(t, 0.1, None))                         # 상관없어 (팔짱)
    if hq0 < t < C27_TURN:   # 허니도 흘끗 — 무심한 척 고개 돌림
        HB.head(h, turn=25, up=10, amt=HB.env(t, hq0, C27_TURN))
    if t > C27_BACK:   # 빈 상자 → 더블테이크
        dt = back(lin(t, C27_BACK + 0.35, C27_BACK + 0.5))
        S.expr(a, {"shock": 1.0, "wide": 0.6 * dt})
        HB.look_at(a, box_pt, 1.0)
        a._tilt = R(-10) * dt
        a._lift += hop(t, C27_BACK + 0.35, 0.25, 0.06)
        HB.adele_pose_flail(a, t, dt, hz=5)
        HB.look_at(h, box_pt, 1.0)
        HB.lean(h, dt, -12)
        S.expr(h, {"deadpan": 0.6, "wide": 0.4 * dt})


C27_CAM = Cam((0.56, 0.12, 0.82), (0.56, 1.75, 0.32), 24, 5.0)   # 약간 높게: 허니 머리 너머로 상자 속 거북이 보이게


# c28 — 창 너머: 등 뒤 OTS → 계단 (거북이 새 택배를 입에 물고 끌고 감, 등딱지 위에 조약돌) → 둘의 얼굴 / 잠복할까? / …난 잔다.
C28_POV = (0.95, 3.15)
C28_L, C28_T, _e = seq(C28_POV[1] + 0.35, [("e2l066", 0.0), ("e2l067", 0.45)])
C28_END = C28_T["e2l067"][1] + 1.3
RAD_Z = 0.665           # 라디에이터 윗면
WIN_H = (1.0, 2.33)     # 허니: 라디에이터 위에 올라섬 (두 손은 창턱)
WIN_A = (1.32, 2.36)    # 아델: 라디에이터 위


def c28_pose(S, t):
    k = K()
    apt_aftermath(S)
    S.SA.open_window(S.sd, 0.8)
    a, h = S.adele, S.honey
    # 둘: 라디에이터 위에 올라서서 창밖을 봄 (허니는 두 손을 창턱에)
    S.place(h, WIN_H[0], WIN_H[1], face_dir(0.15, 1), RAD_Z)
    S.expr(h, "deadpan")
    for side, sx in (("l", -1), ("r", 1)):
        HB.reach(h, side, HB._hips_local(h, (WIN_H[0] + sx * 0.15, 2.5, RAD_Z + 0.33)), pole=(1.0, 0.4, -0.6))
    S.place(a, WIN_A[0], WIN_A[1], face_dir(-0.2, 1), RAD_Z)
    HB.head(a, up=8)
    S.expr(a, {"shock": 0.5, "wide": 0.5})
    if t > C28_POV[1]:
        q0, q1 = C28_T["e2l066"]
        adm = ease(lin(t, C28_POV[1] + 0.1, q0))
        S.expr(h, {"deadpan": 1 - 0.55 * adm, "wide": 0.55 * adm})
        ask = ease(lin(t, q0 - 0.2, q0 + 0.2))
        HB.head(h, turn=-75 * ask, up=12 * adm)                       # 잠복할까? — 아델 쪽으로
        r0, r1 = C28_T["e2l067"]
        if t > r0 - 0.45:   # 아델: 카메라(관객) 쪽으로 휙 돌아섬 — 허니 흉내, 무표정 (테이크)
            g = back(lin(t, r0 - 0.45, r0 - 0.15))
            a.root.rotation_euler.z = lerp(face_dir(-0.2, 1), face_dir(0.05, -1) + R(360), g)
            S.expr(a, {"deadpan": g, "sleepy": 0.5 * g})
            HB.adele_pose_arms_crossed(a, g)
            HB.head(a, up=8 - 14 * g)
        if t > r1 - 0.1:   # 눈 감고 선 채로 그대로 잠 (꾸벅)
            g2 = ease(lin(t, r1 - 0.1, r1 + 0.6))
            S.expr(a, {"sleepy": 1.0})
            a._force_blink = g2
            HB.head(a, up=-6 - 22 * g2, roll=8 * g2)
            a._tilt = R(6) * g2
    # 계단 (창밖, 아침): 거북이 택배를 물고 끌고 감
    turn = face_dir(-1, -0.15)
    u = lin(t, C28_POV[0], C28_POV[1])
    tx = lerp(40.55, 40.25, u) + 0.012 * math.sin(t * 9)
    ty = -3.55
    tt = k.turtle_at(S, (tx, ty, 0.0), turn, neck=1.0, close=0.0, head=(R(10), 0, R(6) * math.sin(t * 5)))
    pk = S.extra["stoop"]["rig"]["packages"][2]
    S.show(pk, (tx + 0.21, ty + 0.03, 0.0), (0, R(2) * math.sin(t * 9), turn + R(80)))
    S.show(S.extra["pebble_gift"], (tx, ty, 0.083), (0, 0, R(30)))
    k.step_break(S, 1.0)
    for lg in ("fl", "fr", "hl", "hr"):
        p = tt.legs.get(lg)
        if p is not None:
            p.rotation_euler = (R(25) * math.sin(t * 9 + (0 if lg in ("fl", "hr") else math.pi)), 0, 0)


def c28_cam(S, t):
    if t < C28_POV[0]:   # 둘의 뒷모습 너머 창
        return Cam((1.22, 1.05, 0.95), (1.18, 2.6, 1.05), 28)
    if t < C28_POV[1]:   # 창밖 (계단 POV, 높은 곳에서)
        x = ease(lin(t, C28_POV[0], C28_POV[1]))
        return cam_push(Cam((41.6, -5.4, 2.4), (40.42, -3.5, 0.05), 55), Cam((41.5, -5.25, 2.3), (40.36, -3.52, 0.05), 62), x)
    x = ease(lin(t, C28_POV[1], C28_T["e2l066"][0] + 0.3))
    return cam_push(Cam((1.22, 1.05, 0.95), (1.18, 2.6, 1.05), 28), Cam((1.2, 1.22, 0.95), (1.16, 2.6, 1.0), 29), x)


# ================================================================= 컷 목록
CUTS = [
    Cut("c17", round(speech_end(C17_T, "e2l039") + 0.6, 2), c17_pose, c17_cam, set="stoop", light="night", lines=C17_L,
        cues=[(speech_end(C17_T, "e2l039") + 0.05, "laugh", 2.4)], music=[(0.0, "tension_cue")],
        note="잠복: 상자 치워 / 펭귄이에요 / 펭귄 치워"),
    Cut("c18", round(speech_end(C18_T, "e2l041") + 0.6, 2), c18_pose, c18_cam, set="stoop", light="night", lines=C18_L,
        cues=[(C18_SHUD[0] + 0.1, "laugh", 1.6), (speech_end(C18_T, "e2l041") + 0.05, "laugh", 2.2)],
        sfx=[(C18_BLINK, "wilt"), (C18_SHUD[0], "box_thud"), (C18_THUD[0], "thud"), (C18_THUD[1], "thud")],
        note="눈싸움 → 쿵쿵 → 몰라. 파면 나와."),
    Cut("c19", round(speech_end(C19_T, "e2l045") + 0.6, 2), c19_pose, c19_cam, set="stoop", light="night", lines=C19_L,
        cues=[(speech_end(C19_T, "e2l045") + 0.05, "laugh", 2.4)],
        sfx=[(C19_TAPS[0], "knock"), (C19_TAPS[1], "knock"), (C19_BURST, "rip"), (C19_BURST + 0.05, "whoosh"),
             (C19_T["e2l042"][0] + 0.55, "squawk"), (C19_BURST + 0.75, "box_thud")]
        + [(C19_T["e2l042"][1] - 0.3 + i * 0.27, "peck") for i in range(8)],
        note="상자 폭발, 래리 쪼기 / 나를?! / 펭귄은 중고가"),
    Cut("c20", round(speech_end(C20_T, "e2l046") + 0.65, 2), c20_pose, c20_cam, set="stoop", light="night", lines=C20_L,
        cues=[(speech_end(C20_T, "e2l046") + 0.05, "laugh", 2.2)],
        sfx=[(C20_BREAK, "wood_crack"), (C20_BREAK + 0.05, "bricks"), (C20_UP[0], "slide_down"), (C20_UP[1] + 0.3, "sniff")],
        note="계단 붕괴 + 흙먼지, 허니 머리 쑥 / 나왔네"),
    Cut("c21", round(speech_end(C21_T, "e2l047") + 0.7, 2), c21_pose, c21_cam, set="burrow", light="night", lines=C21_L,
        cues=[(speech_end(C21_T, "e2l047") + 0.05, "big_laugh", 3.2)], music=[(0.0, "tension_cue")],
        note="굴 하이앵글, 돌에서 머리가 / 내 돌에 머리가 났어"),
    Cut("c22", round(speech_end(C22_T, "e2l049") + 0.6, 2), c22_pose, c22_cam, set="burrow", light="night", lines=C22_L,
        cues=[(speech_end(C22_T, "e2l049") + 0.05, "laugh", 2.4)], music=[(0.2, "sad_cue")],
        note="다큐 내레이션 / 단열재는 당일 배송"),
    Cut("c23", round(speech_end(C23_T, "e2l053") + 0.35, 2), c23_pose, c23_cam, set="stoop", light="night", lines=C23_L,
        cues=[(C23_INS[0] + 0.1, "laugh", 1.8)], sfx=[(C23_INS[0] + 0.2, "slide_down")],
        note="내 핫소스! / 내 돌! / 거북 포옹 / 사르코 / 증거가 산더미"),
    Cut("c24", round(speech_end(C24_T, "e2l056") + 0.6, 2), c24_pose, c24_cam, set="stoop", light="night", lines=C24_L,
        cues=[(C24_B1[0] + 0.3, "chuckle", 1.2), (C24_B2 + 0.2, "laugh", 1.2), (speech_end(C24_T, "e2l056") + 0.05, "laugh", 2.4)],
        sfx=[(C24_W1 - 0.05, "whoosh"), (C24_B1[0], "chew", 1.2), (C24_B1[1], "whoosh"), (C24_W2 - 0.05, "whoosh"),
             (C24_B2 + 0.1, "gulp")],
        note="휙팬 삼세번 / 먹으면 돼"),
    Cut("c25", round(speech_end(C25_T, "e2l059") + 0.6, 2), c25_pose, c25_cam, set="burrow", light="night", lines=C25_L,
        cues=[(C25_FALL[1] + 0.1, "chuckle", 1.0), (speech_end(C25_T, "e2l058") + 0.05, "laugh", 1.8),
              (speech_end(C25_T, "e2l059") + 0.05, "laugh", 2.4)],
        sfx=[(C25_STIFF, "wilt"), (C25_FALL[1], "thud"), (C25_SNORE[0], "snore", C25_SNORE[1] - C25_SNORE[0])],
        note="쓰러지는 나무 / 죽었어 / 반품 / 코골이 / 습관이야"),
    Cut("c26", round(C26_END, 2), c26_pose, c26_cam, set="stoop", light="night", lines=C26_L,
        cues=[(speech_end(C26_T, "e2l061") + 0.05, "chuckle", 1.2), (C26_CLICK + 0.05, "laugh", 2.6)],
        sfx=[(C26_SLAM, "door_slam"), (C26_CLICK, "lock_click")],
        note="증거는 / 배 속에요 / 가서 자라 / 등딱지 딸깍"),
    # --- 태그
    Cut("c27", round(C27_END, 2), c27_pose, C27_CAM, light="day", lines=C27_L,
        cues=[(C27_BACK + 0.45, "ooh", 1.4)], sfx=[(C27_T["e2l065"][0] - 0.25, "knock"), (C27_TURN, "whoosh"), (C27_BACK, "whoosh")],
        music=[(0.0, "bumper")], note="무리가 셋 / 상관없어 / 택배요~ → 빈 상자"),
    Cut("c28", round(C28_END, 2), c28_pose, c28_cam, light="day", lines=C28_L,
        cues=[(speech_end(C28_T, "e2l067") + 0.05, "laugh", 2.6), (speech_end(C28_T, "e2l067") + 0.6, "applause", 4.0)],
        sfx=[(C28_POV[0] + 0.2, "box_thud")], music=[(speech_end(C28_T, "e2l067") + 0.3, "tag_outro")],
        note="거북이 택배를 끌고 감 / 잠복할까? / 난 잔다"),
]
