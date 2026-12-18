"""6화 "98%" 2부: 슥(c08~c11) · 래리(c12~c13) · 사고/죽은 척(c14~c17) · 꿀(c18~c21) · 밤 엔딩(c22~c24, iv63) · 태그(c25).
공용 도구·자리·세트 상태는 ep6_cuts, 소품은 ep6_kit."""
import math
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, hop, wobble
import honey_biped as HB
import ep6_kit as K6
from ep6_cuts import (R, L, Beats, COUCH, COUCH_Z, SEAT, JAR, MOUNT, DOCK, H1, HOLE1_Y, HOLE2_Y, WALL_X, DOOR_PT, IV_CAM,
                      INBOX, G0_FEED, cams, push, shake, drift, cheat, toward, beat, V3, hand_pt, head_pt, flip_pt,
                      reach_world, in_hand, alive, larry_arms, larry_carry, larry_chest, fall_curve, honey_plank,
                      honey_dead_face, adele_plank, larry_plank, office, honey_eyes, dock, spit, spit_kick, hold_stamp,
                      honey_on_couch, paper_floor, work_spit)

HBUR = (-1.7, -0.45)                 # 종이에 묻힌 허니 자리 (종이 산 왼쪽 자락, 구멍1 가까이)
ST = (-2.28, -0.7)                   # 도장 찍은 종이 더미 (구멍1 바로 앞 — 너구리 손이 닿는 곳)
G4 = (-1.2, -1.15)                   # 허니 옆 제럴드 4번 (빨간 펜)
HD0 = (-0.4, -0.15)                  # 허니가 죽은 척 쓰러지는 자리
HD_TURN = face_dir(-1.0, -0.12)      # 쓰러질 때 몸 방향 (뒤 = +X 로 쿵)
BANG = [(-0.8 + 0.31 * (i % 6), 2.33 - 0.33 * (i // 6)) for i in range(12)]     # 벽 박치기 대형
CAM_ST = Cam((-1.0, -2.0, 0.7), (-1.95, -0.6, 0.33), 32)
LP = (-4.1, -1.5)                    # 래리 (자기 사무실)
LH = (-3.2, -1.95)                   # 구멍2 로 들어온 허니
LCAM = Cam((-4.9, -3.9, 0.7), (-3.85, -1.3, 0.5), 26)


def mountain(S, k=1.0, col=0.0, mid=True):
    """종이 산 (k: 크기 0..1, col: 무너진 정도 0..1) + 허니 자리의 작은 더미."""
    if k > 0.02:
        K6.heap(S, "big", (MOUNT[0], MOUNT[1], 0.0), (k * (1 + 0.1 * col), k * (1 + 0.1 * col), k * (1 - 0.3 * col)))
    if mid:
        K6.heap(S, "mid", (HBUR[0], HBUR[1], 0.0), (1.0, 1.0, 1.05), rz=1.0)


def honey_buried(S, h, t, out=1.0, turn=None):
    """종이에 묻힌 허니: out 0 = 완전히 묻힘, 1 = 머리와 팔이 나옴."""
    S.place(h, HBUR[0], HBUR[1] - 0.05, face_dir(0.35, -1) if turn is None else turn, -0.13 - 0.42 * (1 - out))


def larry_mark(S, pop=1.0):
    """래리 이마의 '확인' 도장."""
    K6.mark(S, 9, (0.0, -0.062, 0.034), (R(50), 0, 0), parent=S.larry.head, pop=pop, scale=0.4)


def gerald_bang(S, t, t0, on=True, look=None):
    """12대가 한 방향(뒷벽)으로 박치기."""
    for i in range(12):
        x, y = BANG[i]
        u = ease(lin(t, t0 + 0.03 * i, t0 + 0.7 + 0.03 * i))
        px, py = vlerp(DOCK[i], (x, y), u)
        ph = (t - t0 - 0.8) * 2.4
        b = abs(math.sin(math.pi * ph)) if (u >= 1 and on) else 0.0
        hit = max(0.0, 1 - b * 5) if (u >= 1 and on) else 0.0
        K6.gerald(S, i, px, py - 0.16 * b * (1 if i < 6 else 0.8), R(180), squash=hit * 0.9, tilt=(R(-9) * hit, 0),
                  look=look or (0.0, 0.3), eye_wig=R(10) * hit)


# ================================================================ c08 — 돌 열 개! 앱으로! → 종이 폭포 · -₩30,000 연타 → 열 개 줬는데 천 장
B08 = Beats(0.5)
B08.say(20)
T08_POUR = B08.s(20) + 0.25
T08_FALL = T08_POUR + 1.15                   # 종이 폭포 시작
B08.say(21, at=T08_FALL + 1.75)
C08_END = B08.end(0.9)
A8 = (-0.25, 1.65)
CAM08_W = Cam((-0.75, -0.95, 1.55), (0.5, 1.35, 0.15), 24)
CAM08_J = Cam((-0.35, -0.75, 0.7), (JAR[0], JAR[1], 0.3), 34)
CAM08_H = Cam((-1.0, -1.9, 0.62), (HBUR[0], HBUR[1], 0.36), 38)
CAM08_HW = Cam((-0.85, -2.3, 0.95), (-1.35, -0.2, 0.5), 28)


def c08_cam(S, t):
    s21 = B08.s(21)
    if t < T08_FALL + 0.5:
        return shake(drift(push(CAM08_W, 0.1 * ease(lin(t, 0, T08_FALL))), t), t, T08_POUR + 0.6, 0.006)
    if t < T08_FALL + 1.2:
        return drift(CAM08_J, t)
    if t < s21 - 0.1:
        return drift(CAM08_HW, t)
    return drift(push(CAM08_H, 0.12 * ease(lin(t, s21, s21 + 1.0))), t)


def c08_pose(S, t):
    s20, e20, s21, e21 = B08.s(20), B08.e(20), B08.s(21), B08.e(21)
    fl = lin(t, T08_FALL, e21)
    lad = abs(math.sin((t - T08_FALL) * math.pi * 2.2)) if t > T08_FALL - 0.2 else 0.0
    office(S, t, mon=1.0, jar=(JAR, max(0.25, 0.8 - 0.5 * fl), lad))
    h, a = S.honey, S.adele
    K = S.extra["k6"]
    # ---- 아델: 보드를 번쩍 들어 돌을 쏟음
    S.place(a, A8[0], A8[1], face_dir(0.9, -0.45))
    pour = ease(lin(t, T08_POUR, T08_POUR + 0.3))
    fp = HB.world_matrix(a.root) @ V3((0, -0.22, 0.52 + 0.05 * pour))
    K6.board(S, tuple(fp), (R(60) + R(95) * pour, 0, a.root.rotation_euler.z), stones=[], scale=0.62)
    HB.adele_flip(a, "l", up=95, fwd=45)
    HB.adele_flip(a, "r", up=95, fwd=45)
    a.root.location.z += hop(t, T08_POUR - 0.1, 0.3, 0.1) + 0.03 * abs(math.sin(t * 6)) * (t > T08_FALL)
    S.adele_body(tilt=R(18) * pour)
    S.adele_face({"wide": 0.5, "happy": 0.5} if t < T08_FALL else "happy")
    if t > T08_FALL + 0.4:
        HB.adele_pose_flail(a, t, 0.5)
    # ---- 돌 열 개 → 제럴드 1~10 입으로
    for k in range(10):
        i = k + 1
        ts = T08_POUR + 0.12 + 0.05 * k
        u = lin(t, ts, ts + 0.5)
        x, y = DOCK[i]
        mp = K6.gerald_mouth_pt(x, y, 0.0)
        if 0 < u < 1:
            p = V3(tuple(fp)).lerp(V3(mp), u)
            p.z += 0.35 * math.sin(math.pi * u)
            K6.stone(S, k, tuple(p), (u * 7, u * 3, k))
        elif u <= 0:
            K6.stone(S, k, (fp.x + 0.05 * (k % 5 - 2), fp.y, fp.z + 0.03 * (k // 5)), (R(60), 0, k))
    for i in range(12):
        x, y = DOCK[i]
        ts = T08_POUR + 0.12 + 0.05 * (i - 1) + 0.5
        fed = 1 <= i <= 10
        m = beat(t, ts - 0.4, ts + 0.05, 0.08) if fed else 0.0
        kick = hop(t, ts, 0.22, 1.0) * fed
        if t > T08_FALL:
            kick = max(kick, 0.6 * abs(math.sin((t - T08_FALL) * 9 + i * 1.3)) ** 4)
        K6.gerald(S, i, x, y, R(5) * math.sin(t * 0.7 + i * 2.1) if t < T08_FALL else R(180) + R(25) * math.sin(t * 2 + i),
                  mouth=m, squash=kick, look=(0.0, 0.8) if t < T08_FALL else (math.sin(t * 7 + i), 0.3))
    # ---- 종이 폭포 (대기 자리 → 허니 쪽), 제럴드끼리도 주고받음
    if t > T08_FALL:
        k = 0
        for i in range(1, 11):
            x, y = DOCK[i]
            for r in range(8):
                ts = T08_FALL + 0.12 * i * 0.37 % 0.5 + r * 0.52 + 0.05 * i
                u = (t - ts) / 0.85
                if r % 3 == 2:       # 옆 제럴드에게 패스
                    j = DOCK[(i % 10) + 1]
                    K6.arc_sheet(S, k, K6.gerald_slot_pt(x, y, R(180)), (j[0], j[1], 0.1), (t - ts) / 0.45, h=0.3, seed=k)
                else:
                    K6.arc_sheet(S, k, K6.gerald_slot_pt(x, y, R(180)),
                                 (HBUR[0] + 0.3 * math.sin(k * 2.1), HBUR[1] + 0.25 * math.cos(k * 1.7), 0.3), u, h=1.0, seed=k)
                k = (k + 1) % K6.N_SHEET
    for j in range(5):
        K6.pop_money(S, j, (JAR[0] - 0.2 + 0.2 * (j % 3), JAR[1] - 0.2, 0.36 + 0.17 * (j % 2)),
                     lin(t, T08_FALL + 0.1 + 0.42 * j, T08_FALL + 0.95 + 0.42 * j), c08_cam(S, t).loc, 1.0)
    # ---- 허니: 도장을 든 채 종이에 묻혀 감
    grow = ease(lin(t, T08_FALL + 0.3, e21 + 0.6))
    K6.heap(S, "big", (MOUNT[0], MOUNT[1], 0.0), max(0.02, 0.85 * grow))
    K6.heap(S, "mid", (HBUR[0], HBUR[1], 0.0), (1.0, 1.0, max(0.03, 1.15 * grow)), rz=1.0)
    S.place(h, HBUR[0], HBUR[1] - 0.05, face_dir(0.35, -1), -0.13 * grow)
    HB.arm(h, "r", fwd=60 + 60 * grow, out=10, bend=40)
    hold_stamp(S, h, "r")
    hd = math.sin(t * 2.3)
    HB.look_at(h, (0.4, 1.2, 1.2), 0.7 * (1 - beat(t, s21 - 0.2, None, 0.2)))      # 쏟아지는 종이를 올려다봄
    h.neck.rotation_euler.z += R(12) * hd * (t < s21)
    HB.look_at(h, CAM08_H.loc, beat(t, s21 - 0.15, None, 0.15))
    S.expr(h, "deadpan")
    # 머리에 한 장 얹힘
    if t > s21 - 0.4:
        hp = head_pt(h, 0.115)
        K6.sheet(S, 55, (hp.x, hp.y, hp.z), (R(12), R(-8), 0.6))
    alive(S, t)


# ================================================================ iv22 — 인터뷰(아델): 허니는 지금 쉬고 있어요. (뒤에서 종이 산이 무너지고 앞발만 나와 한 장 넘김)
B22 = Beats(0.5)
B22.say(22)
C22_END = B22.end(1.0)
T22_COL = B22.s(22) + 1.0
T22_PAW = T22_COL + 0.85
PAW22 = (MOUNT[0] + 0.5, MOUNT[1] - 0.25)


def adele_on_couch(S, a, t):
    HB.adele_sit_at(S, a, SEAT[0], SEAT[1] - 0.02, COUCH_Z, 0.0)
    HB.look_at(a, IV_CAM.loc, 1.0)


def iv_bg_geralds(S, t, n=6, t0=0.0):
    """인터뷰 배경: 대기 자리의 제럴드들이 계속 종이를 뱉는다."""
    for i in range(12):
        x, y = DOCK[i]
        K6.gerald(S, i, x, y, R(180) + R(20) * math.sin(t * 1.5 + i), squash=0.5 * abs(math.sin(t * 5 + i * 1.3)) ** 6,
                  look=(math.sin(t * 3 + i), 0.3))
    for k in range(n):
        i = (k * 5) % 12
        x, y = DOCK[i]
        ph = ((t - t0) * 0.9 + k * 0.31) % 1.0
        K6.arc_sheet(S, k, K6.gerald_slot_pt(x, y, R(180)), (MOUNT[0] + 0.4 * math.sin(k * 2.2), MOUNT[1] + 0.2, 0.75), ph, h=0.8, seed=k)


def iv22_pose(S, t):
    s, e = B22.s(22), B22.e(22)
    office(S, t, mon=1.0, jar=(JAR, 0.3, 0.0))
    h, a = S.honey, S.adele
    col = fall_curve(t, T22_COL, 0.4)
    K6.heap(S, "big", (MOUNT[0], MOUNT[1], 0.0), (1 + 0.1 * col, 1 + 0.1 * col, 1 - 0.3 * col))
    iv_bg_geralds(S, t, 5)
    # 무너지며 흩날리는 종이
    for k in range(10):
        u = (t - T22_COL - 0.02 * k) / 0.7
        K6.arc_sheet(S, 20 + k, (MOUNT[0] + 0.1 * math.sin(k), MOUNT[1], 1.0 - 0.05 * k),
                     (MOUNT[0] + 0.9 * math.cos(k * 0.7 + 2.2), MOUNT[1] - 0.6 * abs(math.sin(k * 0.7 + 2.2)) - 0.2, 0.02), u, h=0.15, seed=k)
    # 앞발만 쑥 → 한 장 넘김
    up = back(lin(t, T22_PAW, T22_PAW + 0.25))
    S.place(h, PAW22[0], PAW22[1], face_dir(0.2, -1), -0.22 + 0.05 * up - 0.5 * (up < 0.05))
    K6.heap(S, "small", (PAW22[0] - 0.06, PAW22[1] - 0.02, 0.0), (1.0, 1.0, 2.9))
    flipu = lin(t, T22_PAW + 0.6, T22_PAW + 1.0)
    HB.arm(h, "r", fwd=176 - 45 * math.sin(math.pi * flipu), out=24 + 20 * math.sin(math.pi * flipu), bend=8)
    hp = hand_pt(h, "r")
    if up > 0.5:
        K6.sheet(S, 40, (hp.x - 0.04 + 0.12 * ease(flipu), hp.y - 0.02, hp.z + 0.02 + 0.08 * math.sin(math.pi * flipu)),
                 (R(20), R(-170) * ease(flipu), 0.3))
    # 아델: 카메라 보며 뿌듯 — 뒤에서 쿵 소리에 눈만 한번 굴림
    adele_on_couch(S, a, t)
    mid = s + 0.52 * (e - s)
    HB.adele_pose_point(a, "r", (MOUNT[0], MOUNT[1], 0.8), beat(t, s + 0.2, mid - 0.1, 0.15) * 0.7, look=False)
    HB.adele_flip(a, "l", up=55, fwd=70, amt=beat(t, mid, e + 0.3, 0.15))           # 제가(가슴에 날개)
    gl = beat(t, T22_COL + 0.1, T22_COL + 0.55, 0.08)
    S.adele_face({"smug": 0.8, "happy": 0.2}, look=(0.9 * gl, 0.0) if gl > 0.05 else None)
    a.head.rotation_euler.y += R(6) * math.sin(t * 2.2)
    alive(S, t, h=False)


# ================================================================ c09 — 전부 100점이래. 채점도 자기가 했어. / 이거 틀렸어.
B09 = Beats(0.8)
B09.say(23)
B09.say(24, 0.55)
C09_END = B09.end(0.7)
CAM09 = Cam((-1.0, -1.95, 0.6), (-1.52, -0.6, 0.3), 34)
CAM09_G = Cam((-1.05, -2.1, 0.45), (G4[0], G4[1] - 0.1, 0.06), 44)
CAM09_H = Cam((-1.25, -1.5, 0.5), (HBUR[0], HBUR[1] - 0.05, 0.42), 44)


def c09_cam(S, t):
    s23, e23, s24 = B09.s(23), B09.e(23), B09.s(24)
    mid = s23 + 0.5 * (e23 - s23)
    if t < s23 + 0.15:
        return drift(CAM09, t)
    if t < mid:
        return drift(push(CAM09_H, 0.1 * ease(lin(t, s23, mid))), t)
    if t < e23 + 0.35:
        return drift(push(CAM09_G, 0.1 * ease(lin(t, mid, e23))), t)
    return drift(push(CAM09, 0.22 * ease(lin(t, s24 - 0.2, s24 + 0.6)), dz=0.05), t)


def g4_pen(S, t, write=1.0, yaw=R(15), turn=0.0, score=1.0):
    """제럴드 4: 자기 종이에 빨간 펜으로 100점."""
    K = S.extra["k6"]
    yw = yaw + turn
    g = K6.gerald(S, 4, G4[0], G4[1], yw, look=(0.3 * math.sin(t * 9) * write, -0.8 if turn == 0 else 0.6),
                  tilt=(0, R(4) * math.sin(t * 14) * write))
    S.show(K["pen"], (K6.GR * 0.8, -0.03, 0.05), (0, 0, R(-60) + R(8) * math.sin(t * 15) * write), parent=g["root"])
    px, py = G4[0] + 0.27 * math.sin(yaw) + 0.05, G4[1] - 0.27 * math.cos(yaw)
    K6.sheet(S, 50, (px, py, 0.005), (0, 0, yaw))
    K6.mark(S, 0, (px, py, 0.008), (0, 0, yaw), kind="100", pop=score, scale=0.9)


def c09_pose(S, t):
    s23, e23, s24, e24 = B09.s(23), B09.e(23), B09.s(24), B09.e(24)
    office(S, t, mon=1.0, jar=(JAR, 0.25, 0.0))
    h = S.honey
    mountain(S, 1.0, 1.0)
    for i in range(12):
        if i == 4:
            continue
        x, y = DOCK[i]
        K6.gerald(S, i, x, y, R(180) + R(20) * math.sin(t * 1.5 + i), squash=0.5 * abs(math.sin(t * 5 + i * 1.3)) ** 6)
    mid = s23 + 0.5 * (e23 - s23)
    caught = HB.env(t, e23 - 0.35, s24 + 0.3, 0.1)
    g4_pen(S, t, write=1 - caught, turn=R(150) * ease(caught), score=lin(t, 0.3, mid))
    # 허니: 머리만 쑥
    out = back(lin(t, 0.25, 0.6))
    honey_buried(S, h, t, min(1.0, out))
    hp = head_pt(h, 0.115)
    K6.sheet(S, 55, (hp.x, hp.y, hp.z - 0.3 * (1 - min(1, out))), (R(12) + R(40) * lin(t, s23 - 0.2, s23 + 0.2), R(-8), 0.6),
             scale=1.0 if t < s23 + 0.2 else 0.0001)
    HB.look_at(h, CAM09_H.loc, beat(t, s23 - 0.1, mid, 0.15))
    HB.look_at(h, (G4[0], G4[1], 0.1), beat(t, mid - 0.05, s24 - 0.1, 0.12))
    # 이거 틀렸어 — X표 친 종이를 내밂
    show = back(lin(t, s24 - 0.3, s24 - 0.02))
    HB.arm(h, "l", fwd=85 * min(1.0, show), out=-12, bend=30)
    if show > 0.1:
        lp = hand_pt(h, "l")
        sh = K6.sheet(S, 51, (lp.x + 0.02, lp.y - 0.06, lp.z + 0.06), (R(72), 0, face_dir(0.45, -1)), scale=1.25)
        S.show(S.extra["k6"]["scribx"], (0, 0, 0.002), (0, 0, 0), parent=sh, scale=0.72)
    HB.look_at(h, (G4[0], G4[1], 0.1), beat(t, s24 - 0.1, e24, 0.12) * 0.6)
    HB.look_at(h, CAM09.loc, beat(t, e24, None, 0.12))
    S.expr(h, "deadpan")
    alive(S, t, a=False)


# ================================================================ c10 / c23 — 제럴드가 뱉은 종이 클로즈업: 정확한 지적이십니다! ✅ 100점.
DOC_P = (0.55, -0.55, 0.42)
CAM_DOC = Cam((DOC_P[0], DOC_P[1] - 0.72, 0.44), (DOC_P[0], DOC_P[1], 0.41), 40)


def doc_cut(lid_n, x_kind):
    B = Beats(0.5)
    B.say(lid_n)
    end = B.end(0.25)

    def pose(S, t):
        night = x_kind == "stamp"
        office(S, t, mon=1.0, jar=(JAR, 0.25, 0.0) if not night else None, night=night)
        K = S.extra["k6"]
        if night:
            night_mount(S)
        # 제럴드가 아래에서 종이를 위로 쑥 뱉음
        up = back(lin(t, 0.05, 0.4), 1.2)
        K6.gerald(S, 4, DOC_P[0], DOC_P[1] + 0.05, R(180), squash=hop(t, 0.02, 0.25, 1.0), look=(0, 1), tilt=(R(-14), 0))
        z = lerp(-0.1, DOC_P[2], up)
        d = K6.doc(S, (DOC_P[0], DOC_P[1], z), (R(84) + R(3) * math.sin(t * 2.1), 0, R(2) * math.sin(t * 1.3)),
                   reply=lin(t, 0.35, 0.4), check=lin(t, 1.0, 1.2), s100=lin(t, 1.3, 2.0),
                   scribx=1.0 if x_kind == "scrib" else 0.0, xstamp=1.0 if x_kind == "stamp" else 0.0)
        # 빨간 펜이 100점을 써 나감
        w = lin(t, 1.3, 2.0)
        if 0 < w < 1 or 1.2 < t < 2.3:
            S.show(K["pen"], (-0.02 + 0.19 * w, -0.065 + 0.012 * math.sin(t * 40), 0.21), (R(-90), 0, R(20)), parent=d, scale=0.9)
        dock(S, t, skip=(4,))

    def cam(S, t):
        return shake(push(CAM_DOC, 0.06 * ease(lin(t, 0.4, end))), t, 0.05, 0.006)
    return B, end, pose, cam


B10, C10_END, c10_pose, c10_cam = doc_cut(25, "scrib")
B23c, C23_END, c23_pose, c23_cam = doc_cut(59, "stamp")


# ================================================================ c11 — ……슥. 쾅 쾅 쾅(점점 안 보고, 한 방은 제럴드 이마) → 쾅, 슥, 쾅, 슥 (너구리 손) → 좋은 물건 들어왔어요~
B11 = Beats(0.6)
B11.say(26)
T11 = [B11.e(26) + 0.35 + 0.62 * k for k in range(3)]          # 쾅 ×3 (셋째는 제럴드 이마)
T11B = [T11[-1] + 0.95 + 0.95 * k for k in range(3)]           # 쾅, (슥), 쾅, (슥), 쾅, (슥)  — 무음 3초
T11_L = T11B[-1] + 0.75                                         # 래리 얼굴
B11.say(27, at=T11_L + 0.45)
C11_END = B11.end(0.6)
DESK = (HBUR[0] + 0.1, HBUR[1] - 0.33, 0.27)                    # 허니 앞 '책상' (종이 뭉치)
G4B = (HBUR[0] + 0.42, HBUR[1] - 0.3)                           # 이마에 도장 맞는 제럴드 자리
CAM11 = Cam((-1.2, -1.85, 0.66), (-1.95, -0.62, 0.33), 36)
CAM11_H = Cam((-1.15, -1.6, 0.6), (HBUR[0] + 0.1, HBUR[1] - 0.2, 0.4), 40)
CAM11_P = Cam((-1.55, -1.75, 0.55), (-2.4, -0.72, 0.18), 36)
CAM11_L = Cam((-1.45, -1.25, 0.45), (-2.5, -0.75, 0.36), 40)


def c11_cam(S, t):
    if t < T11[0] - 0.25:
        return drift(push(CAM11_H, 0.1 * ease(lin(t, 0, T11[0])), ), t)
    c = CAM11 if t < T11B[0] - 0.45 else (CAM11_P if (t < T11_L - 0.15 and ((t - T11B[0] + 0.45) % 0.95) > 0.5) else CAM11)
    if t >= T11_L - 0.15:
        c = push(CAM11_L, 0.12 * ease(lin(t, T11_L, T11_L + 1.0)))
    for tp in T11 + T11B:
        c = shake(c, t, tp, 0.01)
    return drift(c, t)


def stamp_arm(S, h, t, times, target, side="r"):
    """도장 쾅: times 의 각 시각에 target(월드) 로 내리찍음. 반환: 내리찍기 진행(0=들고 있음, 1=찍힘)."""
    down = 0.0
    for tp in times:
        down = max(down, math.sin(math.pi * lin(t, tp - 0.16, tp + 0.14)) ** 0.7 if tp - 0.16 < t < tp + 0.14 else 0.0)
    return down


def c11_pose(S, t):
    s26, s27, e27 = B11.s(26), B11.s(27), B11.e(27)
    office(S, t, mon=1.0, jar=(JAR, 0.22, 0.0))
    h, Lr = S.honey, S.larry
    K = S.extra["k6"]
    mountain(S, 1.0, 1.0)
    dock(S, t, skip=(4,), yaw=R(180))
    honey_buried(S, h, t, 1.0)
    alls = T11 + T11B
    n_done = sum(1 for tp in alls if t >= tp)
    # 제럴드 4: 셋째 방에 이마 맞음
    hitg = t >= T11[2]
    K6.gerald(S, 4, G4B[0], G4B[1], R(150), squash=hop(t, T11[2], 0.25, 1.0), look=(0, 0.9) if not hitg else (0.0, 0.0),
              eye_wig=R(12) * wobble(t, 8, 1, 5, T11[2]))
    if hitg:
        g = K["geralds"][4]
        K6.mark(S, 8, (0, 0.045, K6.GH + 0.03), (0, 0, R(180)), parent=g["root"], pop=lin(t, T11[2], T11[2] + 0.15), scale=0.8)
    # 책상 + 찍을 종이 / 찍은 종이 더미(구멍 앞) — 너구리 손이 한 장씩 슥
    K6.stack(S, "b", (DESK[0], DESK[1], 0.0), DESK[2], rz=0.3)
    taken = sum(1 for tp in T11B if t >= tp + 0.72)
    pile = max(0, sum(1 for tp in alls if t >= tp + 0.3 and tp != T11[2]) - taken)
    K6.stack(S, "a", (ST[0], ST[1], 0.0), 0.012 + 0.02 * pile, rz=-0.2)
    if pile > 0:
        K6.mark(S, 0, (ST[0], ST[1], 0.016 + 0.02 * pile), (0, 0, -0.2), pop=1.0, scale=0.9)
    # 찍은 종이가 더미로 휙
    for k, tp in enumerate(alls):
        if tp == T11[2]:
            continue
        u = lin(t, tp + 0.08, tp + 0.3)
        if 0 < u < 1:
            sh = K6.arc_sheet(S, 30 + k, (DESK[0], DESK[1], DESK[2] + 0.02), (ST[0], ST[1], 0.03 + 0.02 * pile), u, h=0.12, spin=0.4, seed=k)
    # 너구리 손: 쾅 뒤마다 구멍에서 나와 맨 위 한 장을 슥
    for k, tp in enumerate(T11B):
        u = lin(t, tp + 0.4, tp + 0.9)
        if 0 < u < 1:
            src = V3((WALL_X - 0.05, HOLE1_Y + 0.02, 0.12))
            tg = V3((ST[0] - 0.02, ST[1], 0.05 + 0.02 * pile))
            p = src.lerp(tg, ease(u / 0.6)) if u < 0.6 else tg.lerp(src, ease((u - 0.6) / 0.4))
            K6.paw(S, tuple(p), yaw=R(4), grab=1.0 if u > 0.55 else 0.15, pitch=R(-6))
            if u > 0.6:
                K6.sheet(S, 45, (p.x + 0.06, p.y, p.z - 0.01), (0, 0, -0.2))
                K6.mark(S, 5, (p.x + 0.06, p.y, p.z - 0.006), (0, 0, -0.2), scale=0.9)
    # ---- 허니: 슥. → 쾅쾅쾅 (점점 고개가 돌아가고, 눈이 감기고, 꾸벅꾸벅)
    down = stamp_arm(S, h, t, alls, None)
    tired = lin(t, T11[0], T11B[0])
    tg_x = 0.0 if t < T11[2] - 0.3 or t > T11[2] + 0.3 else 1.0                      # 셋째는 옆(제럴드)으로
    gx = ease(lin(t, T11[2] - 0.3, T11[2] - 0.1)) * (1 - ease(lin(t, T11[2] + 0.15, T11[2] + 0.35)))
    hand_up = V3((DESK[0] + 0.02 + 0.3 * gx, DESK[1] + 0.03, DESK[2] + 0.36))
    hand_dn = V3((DESK[0] + 0.02 + 0.3 * gx, DESK[1] + 0.02, DESK[2] + 0.145 - 0.12 * gx))
    hpw = hand_up.lerp(hand_dn, down)
    reach_world(h, "r", tuple(hpw), pole=(1.0, 0.3, -0.3))
    hold_stamp(S, h, "r")
    _ = tg_x
    if n_done > 0 and down < 0.3:      # 책상 위 종이에 남은 자국 (다음 장으로 넘어가기 전 잠깐)
        last = max(tp for tp in alls if t >= tp)
        if t - last < 0.1 and last != T11[2]:
            K6.mark(S, 3, (DESK[0] + 0.02, DESK[1] + 0.0, DESK[2] + 0.006), (0, 0, 0.3), pop=lin(t, last, last + 0.08), scale=0.9)
    look_paper = 1 - ease(lin(t, s26 + 0.2, T11[1]))
    HB.look_at(h, (DESK[0], DESK[1], DESK[2]), look_paper)
    HB.look_at(h, CAM11.loc, beat(t, T11[1] - 0.1, T11[2] + 0.2, 0.2) * 0.9)                # 둘째부터는 카메라를 봄(안 봄)
    nod = max(0.0, math.sin((t - T11B[0] + 0.5) * 2 * math.pi / 0.95)) * HB.env(t, T11B[0] - 0.5, T11_L, 0.3)
    h.neck.rotation_euler.x += R(26) * nod * 1.0 + R(10) * tired
    h.neck.rotation_euler.y += R(10) * tired
    sl = ease(lin(t, T11[1], T11B[0]))
    S.expr(h, {"deadpan": 1 - sl, "sleepy": sl})
    if t > T11B[0] - 0.3 and t < T11_L + 0.3:
        h._force_blink = 0.85 + 0.15 * nod
    if t > T11_L + 0.2:
        HB.look_at(h, (WALL_X, HOLE1_Y, 0.4), beat(t, T11_L + 0.3, T11_L + 0.9, 0.15) * 0.5)
    # ---- 래리: 구멍으로 얼굴 → 품에 전구 돌과 도장 종이 한 아름
    if t > T11_L - 0.3:
        u = back(lin(t, T11_L - 0.2, T11_L + 0.25), 1.2)
        HB.larry_upright(S, Lr, lerp(-3.2, -2.42, u), HOLE1_Y + 0.02, face_dir(1, -0.75))
        larry_carry(S)
        Lr.neck.rotation_euler.z += R(14) * math.sin((t - T11_L) * 5) * beat(t, T11_L + 0.2, s27, 0.15)
        cp = larry_chest(S)
        K6.stack(S, "c", (cp.x, cp.y, cp.z - 0.035), 0.045, rz=0.5)
        K6.mark(S, 6, (cp.x, cp.y, cp.z + 0.012), (0, 0, 0.5), scale=0.9)
        K6.stone(S, 5, (cp.x + 0.03, cp.y - 0.02, cp.z + 0.012), (0, 0, 1.0))
        K6.stone(S, 6, (cp.x - 0.05, cp.y + 0.03, cp.z + 0.015), (0.2, 0, 2.0))
        Lr.root.location.z += 0.02 * abs(math.sin((t - s27) * 9)) * beat(t, s27, e27, 0.1)
    alive(S, t, a=False)


# ================================================================ c12 — ……그거 내 돌이야? / 지금은 우리 신제품. 옆 사무실 래리야. / 노크는?! / 노크는 유료야.
B12 = Beats(0.5)
B12.say(28)
B12.say(29, 0.3)
B12.say(30, 0.2)
B12.say(31, 0.2)
C12_END = B12.end(0.6)
L12 = (-2.05, -0.95)
A12 = (-1.4, -1.3)
T12_STK = B12.e(28) + 0.12
CAM12_TWO = Cam((-1.6, -3.0, 0.5), (-1.75, -1.1, 0.32), 32)
CAM12_L = Cam((-1.5, -1.9, 0.42), (L12[0], L12[1], 0.3), 44)
CAM12_A = Cam((-1.55, -2.45, 0.48), (A12[0], A12[1], 0.4), 42)


def c12_cam(S, t):
    s28, s29, s30, s31 = (B12.s(n) for n in (28, 29, 30, 31))
    if t < s28 - 0.1:
        return drift(CAM12_TWO, t)
    if t < T12_STK - 0.1:
        return drift(push(CAM12_A, 0.08 * ease(lin(t, s28, s28 + 0.8))), t)
    if t < s29 + 1.3:
        return drift(push(CAM12_L, 0.12 * ease(lin(t, T12_STK, s29 + 0.6))), t)
    if t < s30 - 0.1:
        return drift(CAM12_TWO, t)
    if t < s31 - 0.1:
        return drift(push(CAM12_A, 0.08 * ease(lin(t, s30, s30 + 0.4))), t)
    return drift(push(CAM12_L, 0.1 * ease(lin(t, s31, s31 + 0.6))), t)


def larry_goods(S, t, sticker="raccoon", n_stone=2, hold_one=None):
    cp = larry_chest(S)
    K6.stack(S, "c", (cp.x, cp.y, cp.z - 0.035), 0.045, rz=0.5)
    K6.mark(S, 6, (cp.x, cp.y, cp.z + 0.012), (0, 0, 0.5), scale=0.9)
    if n_stone > 1:
        K6.stone(S, 6, (cp.x - 0.05, cp.y + 0.03, cp.z + 0.015), (0.2, 0, 2.0), sticker="bulb")
    if hold_one is None:
        K6.stone(S, 5, (cp.x + 0.03, cp.y - 0.02, cp.z + 0.012), (0, 0, 1.0), sticker=sticker)
    return cp


def c12_pose(S, t):
    s28, s29, s30, s31 = (B12.s(n) for n in (28, 29, 30, 31))
    e28, e29, e30, e31 = (B12.e(n) for n in (28, 29, 30, 31))
    office(S, t, mon=1.0, jar=(JAR, 0.22, 0.0))
    h, a, Lr = S.honey, S.adele, S.larry
    K = S.extra["k6"]
    mountain(S, 1.0, 1.0)
    dock(S, t, skip=(4,), yaw=R(180))
    K6.gerald(S, 4, G4B[0], G4B[1], R(150), look=(-0.8, 0.3))
    K6.mark(S, 8, (0, 0.045, K6.GH + 0.03), (0, 0, R(180)), parent=K["geralds"][4]["root"], scale=0.8)
    K6.stack(S, "b", (DESK[0], DESK[1], 0.0), DESK[2], rz=0.3)
    # 허니: 꾸벅꾸벅 졸며 도장을 든 채
    honey_buried(S, h, t, 1.0)
    HB.arm(h, "r", fwd=60, out=10, bend=60)
    hold_stamp(S, h, "r")
    h.neck.rotation_euler.x += R(18) + R(8) * math.sin(t * 1.6)
    S.expr(h, "sleepy")
    h._force_blink = 0.9
    # 래리: 구멍에서 걸어 나와 자리 잡고, 전구 스티커를 떼고 너구리 스티커를 탁
    HB.larry_walk_upright(S, Lr, (-2.42, HOLE1_Y + 0.02), L12, 0.0, 0.6, t, turn_to=face_dir(0.75, -0.8))
    larry_carry(S)
    swap = lin(t, T12_STK, T12_STK + 0.9)
    stk = "bulb" if swap < 0.6 else "raccoon"
    cp = larry_goods(S, t, hold_one=True)
    # 한 손으로 돌을 들어 보이며 스티커 교체
    lift = beat(t, T12_STK - 0.1, s29 + 1.1, 0.15)
    larry_arms(S, "r", (lerp(62, 95, lift), 18, -10), (lerp(-58, -30, lift), 0, 0))
    sp = (cp.x + 0.06 * lift, cp.y - 0.04 - 0.06 * lift, cp.z + 0.012 + 0.11 * lift)
    slap = hop(t, T12_STK + 0.55, 0.14, 1.0)
    K6.stone(S, 5, sp, (R(55) * lift, 0, 1.0), sticker=stk, scale=1.25 - 0.12 * slap)
    if 0.15 < swap < 0.6:       # 떼어낸 전구 스티커가 팔랑
        pass
    larry_arms(S, "l", (62 + 25 * slap, -18, 10), (-58, 0, 0))
    Lr.neck.rotation_euler.z += R(10) * math.sin(t * 3.1) * beat(t, s29, e29, 0.2) + R(-16) * beat(t, s31, e31 + 0.3, 0.15)
    Lr.root.location.z += 0.012 * abs(math.sin(t * 7)) * (beat(t, s29, e29, 0.1) + beat(t, s31, e31, 0.1))
    # 엄지로 옆 사무실(구멍)을 가리킴
    if t > s29 + 1.3:
        larry_arms(S, "l", (lerp(62, 20, beat(t, s29 + 1.35, e29 + 0.3, 0.12)), lerp(-18, -70, beat(t, s29 + 1.35, e29 + 0.3, 0.12)), 10), (-58, 0, 0))
    # 아델
    HB.adele_walk(S, a, (-0.95, -2.0), A12, 0.0, 0.5, t, rate=3.6, turn_to=face_dir(-0.4, -1), flips=False)
    HB.look_at(a, (L12[0], L12[1], 0.33), 0.9)
    if t < s29:
        S.adele_face({"whisper": 0.6, "scared": 0.4}, look=tuple(sp))
        HB.adele_pose_point(a, "r", tuple(sp), beat(t, s28 + 0.3, e28 + 0.4, 0.15) * 0.8, look=False)
        S.adele_body(tilt=R(10) * beat(t, s28, e28 + 0.3, 0.2))
    elif t < s30 - 0.1:
        S.adele_face({"shock": 0.7, "angry": 0.3}, look=Lr)
    elif t < s31:
        S.adele_face("shout", look=Lr)
        a.root.location.z += hop(t, s30 - 0.05, 0.28, 0.1)
        HB.adele_pose_point(a, "l", (WALL_X, HOLE1_Y, 0.4), beat(t, s30, e30 + 0.25, 0.08), look=False)
    else:
        S.adele_face({"shock": 0.6, "deadpan": 0.4}, look=Lr)
        a.head.rotation_euler.y += R(12) * beat(t, s31 + 0.4, None, 0.2)
    alive(S, t, h=False)


# ================================================================ c13 — 그거 안 읽었어.(안 보고 쾅 → 래리 이마) / 괜찮아. 나도 안 읽어. → 인서트: 옆 사무실 기계에 종이 뭉치를 통째로
B13 = Beats(0.5)
B13.say(32)
T13_ST = B13.e(32) + 0.22
B13.say(33, at=T13_ST + 0.65)
T13_EXIT = B13.e(33) + 0.1
T13_INS = T13_EXIT + 0.85
C13_END = round(T13_INS + 2.1, 3)
L13 = (HBUR[0] - 0.2, HBUR[1] - 0.47)
CAM13 = Cam((-1.55, -2.3, 0.6), (-1.8, -0.8, 0.36), 34)
CAM13_L = Cam((-1.45, -1.75, 0.42), (L13[0], L13[1], 0.32), 46)
CAM13_INS = Cam((-3.95, -2.35, 0.62), (-4.95, -0.62, 0.4), 30)


def c13_cam(S, t):
    s33 = B13.s(33)
    if t < s33 - 0.1:
        return shake(drift(CAM13, t), t, T13_ST, 0.012)
    if t < T13_EXIT + 0.1:
        return drift(push(CAM13_L, 0.1 * ease(lin(t, s33, s33 + 0.8))), t)
    if t < T13_INS:
        return drift(CAM13, t)
    return shake(drift(push(CAM13_INS, 0.1 * ease(lin(t, T13_INS, C13_END))), t), t, T13_INS + 1.0, 0.012, 11, 3)


def c13_pose(S, t):
    s32, e32, s33, e33 = B13.s(32), B13.e(32), B13.s(33), B13.e(33)
    ins = t >= T13_INS
    office(S, t, mon=1.0, jar=(JAR, 0.2, 0.0))
    h, a, Lr = S.honey, S.adele, S.larry
    K = S.extra["k6"]
    mountain(S, 1.0, 1.0)
    dock(S, t, skip=(4,), yaw=R(180))
    K6.gerald(S, 4, G4B[0], G4B[1], R(150), look=(-0.8, 0.3))
    K6.mark(S, 8, (0, 0.045, K6.GH + 0.03), (0, 0, R(180)), parent=K["geralds"][4]["root"], scale=0.8)
    K6.stack(S, "b", (DESK[0], DESK[1], 0.0), DESK[2], rz=0.3)
    stamped = t >= T13_ST
    if not ins:
        # 래리: 허니 책상에서 한 뭉치 더 집으려고 몸을 숙임 → 이마에 쾅 → 그대로 퇴장
        if t < T13_EXIT:
            HB.larry_walk_upright(S, Lr, (-2.05, -0.95), L13, 0.0, 0.45, t, turn_to=face_dir(0.9, 0.35))
            larry_carry(S)
            Lr.root.rotation_euler.x += R(16) * beat(t, e32 - 0.3, T13_ST + 0.3, 0.12)
            Lr.root.location.z -= 0.03 * hop(t, T13_ST, 0.25, 1.0)
            Lr.neck.rotation_euler.z += R(40) * beat(t, s33 - 0.1, e33, 0.15)       # 카메라 쪽으로 고개
        else:
            HB.larry_walk_upright(S, Lr, L13, (-3.1, HOLE1_Y), T13_EXIT, T13_EXIT + 0.7, t, rate=3.2)
            larry_carry(S)
        larry_goods(S, t)
        if stamped:
            larry_mark(S, lin(t, T13_ST, T13_ST + 0.12))
        # 허니: 안 보고 옆으로 쾅
        honey_buried(S, h, t, 1.0)
        down = math.sin(math.pi * lin(t, T13_ST - 0.18, T13_ST + 0.16)) ** 0.7 if T13_ST - 0.18 < t < T13_ST + 0.16 else 0.0
        lh = head_pt(Lr, 0.03)
        hand_up = V3((DESK[0] + 0.02, DESK[1] + 0.03, DESK[2] + 0.36))
        reach_world(h, "r", tuple(hand_up.lerp(V3((lh.x + 0.07, lh.y + 0.02, lh.z + 0.1)), down)), pole=(1.0, 0.3, -0.3))
        hold_stamp(S, h, "r")
        HB.look_at(h, CAM13.loc, 0.9)
        h.neck.rotation_euler.x += R(10)
        S.expr(h, {"sleepy": 0.7, "deadpan": 0.3})
        # 아델: 옆에서 입만 벌림
        S.place(a, -1.2, -1.5, face_dir(-0.5, -1))
        HB.look_at(a, (L13[0], L13[1], 0.35), 0.9)
        S.adele_face("shock" if stamped else {"angry": 0.6, "shock": 0.4}, look=Lr)
        a.root.location.z += hop(t, T13_ST + 0.05, 0.25, 0.08)
        HB.adele_pose_point(a, "r", tuple(lh), beat(t, T13_ST + 0.2, s33 + 0.6, 0.1) * 0.8, look=False)
    else:
        # ---- 인서트 2초: 옆 사무실 — 종이 뭉치를 자기 기계에 통째로 밀어 넣음
        u = t - T13_INS
        sl = K["machine_slot"]
        LS = (sl[0] + 0.5, sl[1] - 0.36)
        HB.larry_upright(S, Lr, LS[0], LS[1], toward(LS, sl))
        shove = ease(lin(u, 0.35, 0.95))
        larry_arms(S, "l", (62 + 30 * shove, -18, 10), (-58 + 40 * shove, 0, 0))
        larry_arms(S, "r", (62 + 30 * shove, 18, -10), (-58 + 40 * shove, 0, 0))
        Lr.root.rotation_euler.x += R(14) * shove
        larry_mark(S)
        cp = larry_chest(S)
        p = V3((cp.x, cp.y, cp.z - 0.02)).lerp(V3((sl[0] - 0.06, sl[1] + 0.02, sl[2] - 0.05)), shove)
        if shove < 0.97:
            K6.stack(S, "c", tuple(p), 0.09 * (1 - 0.5 * shove), rz=toward(LS, sl))
        mach = K["machine"]
        j = wobble(u, 9, 1.0, 2.5, 0.95)
        mach.rotation_euler = (R(3) * j, R(3) * math.cos(u * 40) * abs(j), R(-35))
        mach.location.z = 0.012 * abs(j)
        for k in range(6):       # 기계가 뱉는 종이 조각
            K6.arc_sheet(S, k, (sl[0] + 0.05, sl[1] + 0.05, 0.85), (sl[0] + 0.6 * math.cos(k * 1.1), sl[1] - 0.4 * abs(math.sin(k * 1.1)) - 0.2, 0.02),
                         (u - 1.05 - 0.06 * k) / 0.7, h=0.3, seed=k)
        Lr.neck.rotation_euler.z += R(-50) * beat(u, 1.2, None, 0.15)      # 카메라를 슬쩍
    if not ins:
        K["machine"].rotation_euler = (0, 0, R(-35))
        K["machine"].location.z = 0.0
    alive(S, t, h=False)


# ================================================================ c14 — 빨간불?! (경광등, 12대 벽 박치기) / 손님 얼굴이 전부 거꾸로야! (모니터 CU) / 누가 도장 찍었어?!
B14 = Beats(0.75)
B14.say(34)
B14.wait(0.85)
B14.say(35, 0.1)
B14.wait(1.3)
B14.say(36, 0.1)
C14_END = B14.end(0.45)
A14 = (-0.05, 0.6)
T14_FLIP = B14.s(35) - 0.25
CAM14_W = Cam((-0.25, -1.0, 0.62), (-0.05, 2.0, 0.95), 24)
CAM14_M = Cam((0.08, 0.55, 1.42), (0.08, 2.45, 1.5), 36)
CAM14_A = Cam((0.3, -0.5, 0.5), (A14[0], A14[1], 0.42), 40)
CAM14_G = Cam((-0.9, 0.9, 0.5), (0.1, 2.3, 0.1), 28)


def flips14(t, t0=None):
    t0 = T14_FLIP if t0 is None else t0
    order = (4, 0, 8, 2, 6, 1, 5, 3, 7)
    fl, st = [0.0] * 9, [0.0] * 9
    for k, i in enumerate(order):
        ts = t0 + 0.2 * k
        fl[i] = back(lin(t, ts, ts + 0.22))
        st[i] = lin(t, ts + 0.3, ts + 0.42)
    return fl, st


def c14_cam(S, t):
    s34, e34, s35, e35, s36 = B14.s(34), B14.e(34), B14.s(35), B14.e(35), B14.s(36)
    if t < s34 - 0.12:
        return drift(CAM14_W, t)
    if t < e34 + 0.15:
        return drift(push(CAM14_A, 0.08 * ease(lin(t, s34, e34))), t)
    if t < T14_FLIP - 0.1:
        c = CAM14_G
        return shake(drift(c, t), t, e34 + 0.3, 0.008, 2.4, 0)
    if t < s36 - 0.12:
        c = push(CAM14_M, 0.1 * ease(lin(t, T14_FLIP, s36)))
        for k in range(9):
            c = shake(c, t, T14_FLIP + 0.2 * k + 0.3, 0.005)
        return c
    return drift(push(CAM14_A, 0.12 * ease(lin(t, s36, s36 + 0.6))), t)


def c14_pose(S, t):
    s34, e34, s35, e35, s36, e36 = B14.s(34), B14.e(34), B14.s(35), B14.e(35), B14.s(36), B14.e(36)
    fl, st = flips14(t)
    T_ON = 0.3
    office(S, t, mon=1.0, flips=fl, stamps=st, beacon=float(t >= T_ON), jar=(JAR, 0.18, 0.0))
    h, a = S.honey, S.adele
    mountain(S, 1.0, 1.0)
    gerald_bang(S, t, T_ON + 0.1)
    # 허니: 종이 산 자락에서 도장 들고 (아직 졸음)
    S.place(h, HD0[0], HD0[1], face_dir(0.3, -1))
    HB.arm(h, "r", fwd=55, out=8, bend=60)
    hold_stamp(S, h, "r")
    wake = HB.env(t, s36 - 0.1, None, 0.1)
    S.expr(h, {"sleepy": 1 - wake, "deadpan": wake})
    HB.look_at(h, K6.MON, 0.6 * beat(t, s35, s36, 0.3))
    HB.look_at(h, (A14[0], A14[1], 0.5), wake * 0.7)
    # 아델
    S.place(a, A14[0], A14[1], face_dir(0.75, -0.55) if t < s36 - 0.2
            else lerp(face_dir(0.75, -0.55), cheat(A14, HD0, 0.9), ease(lin(t, s36 - 0.2, s36 + 0.05))))
    if t < s36 - 0.2:
        HB.look_at(a, (K6.MON[0], K6.MON[1], K6.MON[2] + 0.4) if t < T14_FLIP else K6.MON, HB.env(t, T_ON, None, 0.1))
        a.root.location.z += hop(t, s34 - 0.08, 0.3, 0.12) + hop(t, s35 - 0.05, 0.3, 0.1)
        S.adele_face("shock" if t < s35 - 0.2 else "scream")
        HB.adele_pose_point(a, "r", (K6.MON[0], K6.MON[1], K6.MON[2] + 0.45), beat(t, s34, e34 + 0.3, 0.1), look=False)
        HB.adele_pose_flail(a, t, beat(t, s35 - 0.1, e35 + 0.2, 0.1) * 0.8)
    else:
        S.adele_face("scream" if t < e36 else "angry", look=h)
        HB.adele_pose_point(a, "l", K6.MON, beat(t, s36 - 0.1, e36 + 0.3, 0.1), look=False)
        a.root.location.z += hop(t, s36 - 0.05, 0.3, 0.1)
    alive(S, t)


# ================================================================ c15 — ……나. (도장 든 앞발을 봄 → 뻣뻣하게 뒤로 쿵, 혀)
B15 = Beats(1.15)
B15.say(37)
T15_FALL = B15.e(37) + 0.5
C15_END = round(T15_FALL + 1.5, 3)
CAM15 = Cam((-0.25, -1.0, 0.5), (HD0[0] + 0.12, HD0[1], 0.3), 36)
CAM15_H = Cam((-0.4, -0.9, 0.5), (HD0[0], HD0[1], 0.44), 50)
ALL_FL = [1.0] * 9


def c15_cam(S, t):
    if t < T15_FALL - 0.18:
        return drift(push(CAM15_H, 0.14 * ease(lin(t, 0.2, T15_FALL - 0.3))), t)
    return shake(drift(CAM15, t), t, T15_FALL + 0.22, 0.02)


def honey_dead(S, t, t0, limbs=0.0, rock=0.0):
    c = honey_plank(S, HD0, HD_TURN, fall_curve(t, t0), limbs_up=limbs, rock=rock)
    honey_dead_face(S, t, t0)
    return c


def c15_pose(S, t):
    s37, e37 = B15.s(37), B15.e(37)
    office(S, t, mon=1.0, flips=ALL_FL, stamps=ALL_FL, beacon=1.0, jar=(JAR, 0.18, 0.0))
    h, a = S.honey, S.adele
    mountain(S, 1.0, 1.0)
    gerald_bang(S, t, -5.0)
    K = S.extra["k6"]
    if t < T15_FALL:
        turn = lerp(face_dir(0.3, -1), HD_TURN, ease(lin(t, T15_FALL - 0.12, T15_FALL)))
        S.place(h, HD0[0], HD0[1], turn)
        # 도장 든 앞발을 천천히 들어 봄
        up = ease(lin(t, 0.3, 0.9))
        HB.arm(h, "r", fwd=55 + 40 * up, out=8, bend=60 + 30 * up)
        hold_stamp(S, h, "r")
        hp = hand_pt(h, "r")
        HB.look_at(h, tuple(hp), up * (1 - beat(t, e37 + 0.1, None, 0.1)))
        HB.look_at(h, CAM15_H.loc, beat(t, e37 + 0.1, None, 0.1))
        wd = beat(t, e37 + 0.05, None, 0.08)
        S.expr(h, {"deadpan": 1 - wd, "wide": wd})
    else:
        honey_dead(S, t, T15_FALL)
        dr = lin(t, T15_FALL, T15_FALL + 0.5)       # 도장이 손에서 떨어져 구름
        S.show(K6.stamp(S, "ok"), (HD0[0] - 0.25 - 0.2 * dr, HD0[1] - 0.25, 0.055 + 0.25 * math.sin(math.pi * min(1, dr * 1.0)) * (dr < 1)),
               (R(90) * ease(dr), R(200) * dr, 0.3))
    # 아델 (뒤에서 굳음)
    A15 = (0.05, 0.8)
    S.place(a, A15[0], A15[1], cheat(A15, HD0, 0.9))
    S.adele_face("angry" if t < T15_FALL else "shock", look=h)
    a.root.location.z += hop(t, T15_FALL + 0.2, 0.3, 0.12)
    alive(S, t, h=t < T15_FALL)


# ================================================================ iv38 — 인터뷰(아델): 저희는 수평적인 회사예요. 책임만 빼고요. (뒤에서 허니가 네 발을 들고 뻗어 있음)
B38 = Beats(0.5)
B38.say(38)
C38_END = B38.end(1.0)


def iv38_pose(S, t):
    s, e = B38.s(38), B38.e(38)
    office(S, t, mon=1.0, flips=ALL_FL, stamps=ALL_FL, beacon=1.0, jar=(JAR, 0.18, 0.0))
    h, a = S.honey, S.adele
    mountain(S, 1.0, 1.0)
    gerald_bang(S, t, -5.0)
    tw = wobble(t, 9, 1.0, 5, s + 1.0)
    honey_plank(S, HD0, HD_TURN, 1.0, limbs_up=1.0, rock=tw)
    honey_dead_face(S, t, -1.0)
    S.show(K6.stamp(S, "ok"), (HD0[0] - 0.45, HD0[1] - 0.25, 0.055), (R(90), 0, 0.3))
    adele_on_couch(S, a, t)
    mid = s + 0.55 * (e - s)
    HB.adele_flip(a, "l", up=60, fwd=40, amt=beat(t, s + 0.2, mid, 0.15))
    HB.adele_flip(a, "r", up=60, fwd=40, amt=beat(t, s + 0.2, mid, 0.15))
    HB.adele_pose_shrug(a, beat(t, mid + 0.1, e + 0.4, 0.15))
    S.adele_face({"smug": 0.7, "happy": 0.3} if t < mid else {"smug": 0.5, "sly": 0.5})
    a.head.rotation_euler.y += R(7) * math.sin(t * 2.0)
    alive(S, t, h=False)


# ================================================================ c16 — 죽지 마! 결재 라인에 너밖에 없어! / 경위서는 누가 써?! / 100점짜리였잖아!
B16 = Beats(0.4)
B16.say(39)
B16.say(40, 0.3)
B16.say(41, 0.35)
C16_END = B16.end(0.5)
CH = (HD0[0] + 0.3, HD0[1])                   # 누운 허니 가슴 (대략)
A16 = (CH[0] + 0.02, CH[1] + 0.3)
CAM16 = Cam((-0.3, -1.05, 0.62), (CH[0], CH[1], 0.2), 32)
CAM16_C = Cam((-0.55, -0.85, 0.5), (CH[0] - 0.05, CH[1] + 0.1, 0.3), 40)


def c16_cam(S, t):
    s40, s41 = B16.s(40), B16.s(41)
    c = push(CAM16, 0.12 * ease(lin(t, 0, s41)))
    for k in range(3):
        c = shake(c, t, s40 + 0.1 + 0.33 * k, 0.008)
    return drift(c, t)


def c16_pose(S, t):
    s39, e39, s40, e40, s41, e41 = B16.s(39), B16.e(39), B16.s(40), B16.e(40), B16.s(41), B16.e(41)
    office(S, t, mon=1.0, flips=ALL_FL, stamps=ALL_FL, beacon=1.0, jar=(JAR, 0.18, 0.0))
    h, a = S.honey, S.adele
    mountain(S, 1.0, 1.0)
    gerald_bang(S, t, -5.0)
    S.show(K6.stamp(S, "ok"), (HD0[0] - 0.45, HD0[1] - 0.25, 0.055), (R(90), 0, 0.3))
    jumps = [s40 + 0.1 + 0.33 * k for k in range(3)]
    sq = sum(hop(t, tj, 0.2, 1.0) for tj in jumps)
    chest = honey_plank(S, HD0, HD_TURN, 1.0, rock=wobble(t, 9, 1, 9, e39 - 0.2))
    h.hips.scale = (1 + 0.1 * sq, 1, 1 - 0.14 * sq)
    honey_dead_face(S, t, -1.0)
    # 팔 들었다 놓기 (툭)
    T_UP, T_DROP = s39 + 0.25, e39 - 0.3
    lift = ease(lin(t, T_UP, T_UP + 0.3))
    dt = t - T_DROP
    if dt > 0:
        lift = max(0.0, 1 - (dt / 0.12) ** 2) if dt < 0.12 else 0.15 * abs(math.sin((dt - 0.12) * 14)) * math.exp(-(dt - 0.12) * 9)
    HB.arm(h, "l", fwd=85, out=4, bend=8 + 50 * (1 - lift) * (lift > 0.02), amt=lift)
    hand = hand_pt(h, "l")
    # 아델
    if t < s40 - 0.15:
        S.place(a, A16[0], A16[1], face_dir(-0.1, -1))
        HB.adele_pose_point(a, "l", tuple(hand), ease(lin(t, T_UP - 0.1, T_UP + 0.25)) * (t < T_DROP), look=False)
        HB.adele_pose_point(a, "r", tuple(hand), ease(lin(t, T_UP - 0.1, T_UP + 0.25)) * (t < T_DROP), look=False)
        HB.look_at(a, tuple(hand) if t < T_DROP else tuple(chest), 1.0)
        S.adele_face("scream" if t < T_DROP else "scared")
        S.adele_body(tilt=R(14) * (t < T_DROP))
        if t > T_DROP:
            HB.adele_flip(a, "l", up=40, fwd=95)
            HB.adele_flip(a, "r", up=40, fwd=95)
    elif t < s41 - 0.15:
        # 가슴 위에서 뜀
        u = ease(lin(t, s40 - 0.15, s40 + 0.08))
        px, py = vlerp(A16, (chest.x + 0.02, chest.y + 0.02), u)
        z = lerp(0.0, chest.z - 0.02, u)
        for tj in jumps:
            z += 0.11 * math.sin(math.pi * lin(t, tj - 0.24, tj)) - 0.03 * hop(t, tj, 0.2, 1.0)
        S.place(a, px, py, face_dir(-0.5, -1), z)
        k = abs(math.sin((t - s40) * math.pi / 0.33))
        HB.adele_flip(a, "l", up=60 + 70 * k, fwd=10)
        HB.adele_flip(a, "r", up=60 + 70 * k, fwd=10)
        HB.look_at(a, tuple(head_pt(h)), 0.9)
        S.adele_face("scream")
    else:
        # 내려와서 100점 종이를 흔듦
        u = ease(lin(t, s41 - 0.15, s41 + 0.1))
        px, py = vlerp((chest.x + 0.02, chest.y + 0.02), (CH[0] - 0.3, CH[1] + 0.32), u)
        S.place(a, px, py, face_dir(0.0, -1), (chest.z - 0.02) * (1 - u) + 0.1 * math.sin(math.pi * u))
        w = math.sin((t - s41) * 2 * math.pi * 3.2)
        HB.adele_flip(a, "r", up=120 + 22 * w, fwd=35)
        fp = flip_pt(a, "r")
        sh = K6.sheet(S, 52, (fp.x, fp.y - 0.03, fp.z + 0.1), (R(80), R(12) * w, 0.0), scale=1.3)
        K6.mark(S, 1, (0, 0.0, 0.002), (0, 0, 0), parent=sh, kind="100", scale=0.85)
        HB.look_at(a, tuple(head_pt(h)), 0.8)
        S.adele_face("scream" if t < e41 else {"angry": 0.6, "sad": 0.4})
        a.root.location.z += 0.03 * abs(w)
    alive(S, t, h=False)


# ================================================================ c17 — 채점도 쟤들이 했어. ……슥 했어. / 되돌렸어. 고친 건 아냐. / 또 습관이야?! / 이번엔 진심이었어.
B17 = Beats(0.6)
B17.say(42)
T17_TOE = B17.e(42) + 0.45
T17_BACK = T17_TOE + 0.2                      # 얼굴들이 바로 섬
B17.say(43, at=T17_BACK + 0.95)
B17.say(44, 0.2)
B17.say(45, 0.25)
C17_END = B17.end(0.6)
UNDO = (HD0[0] - 0.1, HD0[1] - 0.36)
CAM17_H = Cam((-0.52, -0.62, 0.42), (HD0[0] + 0.5, HD0[1], 0.16), 44)
CAM17_T = Cam((-1.25, -0.95, 0.42), (UNDO[0] + 0.1, UNDO[1] + 0.05, 0.1), 38)
CAM17_M = CAM14_M
CAM17_TWO = Cam((-0.3, -1.1, 0.6), (CH[0] - 0.05, CH[1] + 0.05, 0.22), 32)
CAM17_A = Cam((-0.6, -0.75, 0.5), (CH[0] - 0.3, CH[1] + 0.32, 0.42), 42)


def c17_cam(S, t):
    s43, s44, s45 = B17.s(43), B17.s(44), B17.s(45)
    if t < T17_TOE - 0.35:
        return drift(push(CAM17_H, 0.1 * ease(lin(t, 0.3, T17_TOE))), t)
    if t < T17_BACK + 0.05:
        return shake(CAM17_T, t, T17_TOE, 0.006)
    if t < s43 - 0.12:
        return push(CAM17_M, 0.08 * ease(lin(t, T17_BACK, s43)))
    if t < s44 - 0.1:
        return drift(push(CAM17_H, 0.1 * ease(lin(t, s43, s43 + 1.0))), t)
    if t < s45 - 0.1:
        return drift(CAM17_A, t)
    return drift(push(CAM17_TWO, 0.1 * ease(lin(t, s45, s45 + 0.8))), t)


def c17_pose(S, t):
    s42, e42, s43, e43, s44, e44, s45, e45 = (f(n) for n in (42, 43, 44, 45) for f in (B17.s, B17.e))
    order = (4, 0, 8, 2, 6, 1, 5, 3, 7)
    fl = [1.0 - back(lin(t, T17_BACK + 0.09 * k, T17_BACK + 0.09 * k + 0.2)) for k in range(9)]
    fl = [fl[order.index(i)] for i in range(9)]
    st = [float(t < T17_BACK + 0.09 * order.index(i)) for i in range(9)]
    office(S, t, mon=1.0, flips=fl, stamps=st, beacon=float(t < T17_BACK + 0.9), jar=None if t > s43 else (JAR, 0.18, 0.0), receipt=True)
    h, a = S.honey, S.adele
    mountain(S, 1.0, 1.0)
    gerald_bang(S, t, -5.0, on=t < T17_BACK + 0.9, look=(0, 0.6))
    S.show(K6.stamp(S, "ok"), (HD0[0] - 0.45, HD0[1] - 0.45, 0.055), (R(90), 0, 0.3))
    press = math.sin(math.pi * lin(t, T17_TOE - 0.1, T17_TOE + 0.25)) if T17_TOE - 0.1 < t < T17_TOE + 0.25 else 0.0
    K6.undo_button(S, (UNDO[0], UNDO[1], 0.0), press, rz=R(-25))
    # 허니: 누운 채. 한쪽 눈만 뜸 → 발가락으로 버튼
    honey_plank(S, HD0, HD_TURN, 1.0)
    h = S.honey
    h.leg_l.rotation_euler.x = -R(62) * ease(lin(t, T17_TOE - 0.4, T17_TOE - 0.1)) * (1 - ease(lin(t, T17_TOE + 0.25, T17_TOE + 0.6)) * 0.8) \
        + R(22) * press
    h.leg_l.rotation_euler.y = R(-28) * beat(t, T17_TOE - 0.4, T17_TOE + 0.5, 0.15)
    S.expr(h, {"deadpan": 1.0})
    h._force_blink = 1.0
    wk = HB.env(t, s42 - 0.25, None, 0.12)
    h._wink = (1, 1.0 - 0.6 * wk)
    talking = (s42 < t < e42) or (s43 < t < e43) or (s45 < t < e45)
    if not talking:
        S.talk_override(h, 0.3 * (1 - ease(lin(t, s42 - 0.3, s42 - 0.1))))
    K6.tongue(S, "honey", h, 1 - ease(lin(t, s42 - 0.3, s42 - 0.12)))
    h.neck.rotation_euler.z += R(-22) * beat(t, s42, None, 0.2)          # 고개만 카메라 쪽으로 살짝
    # 아델
    AP = (CH[0] - 0.3, CH[1] + 0.32)
    S.place(a, AP[0], AP[1], face_dir(0.1, -1))
    if t < T17_TOE:
        HB.look_at(a, tuple(head_pt(h)), 0.9)
        S.adele_face({"angry": 0.5, "shock": 0.5}, look=h)
        HB.adele_pose_hands_on_hips(a, beat(t, s42 + 0.3, T17_TOE, 0.2))
    elif t < s44 - 0.15:
        HB.look_at(a, K6.MON, 0.9 * beat(t, T17_BACK - 0.05, s43 + 0.3, 0.12))
        S.adele_face({"wide": 0.7, "shock": 0.3} if t < s43 else "deadpan", look=K6.MON if t < s43 else h)
    elif t < s45:
        S.adele_face("shout", look=h)
        HB.look_at(a, tuple(head_pt(h)), 0.9)
        a.root.location.z += hop(t, s44 - 0.05, 0.28, 0.1)
        HB.adele_pose_point(a, "r", tuple(head_pt(h)), beat(t, s44, e44 + 0.2, 0.08), look=False)
    else:
        S.adele_face({"deadpan": 0.7, "angry": 0.3}, look=h)
        HB.look_at(a, tuple(head_pt(h)), 0.9)
        HB.adele_pose_arms_crossed(a, HB.env(t, s45 + 0.3, None, 0.2))
    alive(S, t, h=False)


# ================================================================ c18 — 꿀 없어. / 상관있어. / 제2조!! / 문은 느려. → 벽을 뚫고 돌진, 아델도 배로 미끄러져
B18 = Beats(1.0)
B18.say(46)
B18.wait(1.6)                                 # 꿀 자국을 따라 구멍까지 — 너구리 꼬리
B18.say(47, 0.1)
B18.say(48, 0.3)
B18.say(49, 0.25)
T18_RUN = B18.e(49) + 0.2
T18_HIT = T18_RUN + 0.5
C18_END = round(T18_HIT + 1.75, 3)
H18 = (JAR[0] - 0.05, JAR[1] - 0.45)
HW = (-1.75, HOLE2_Y)                         # 멀쩡한 벽 앞 (웅크림)
A18 = (-1.25, -2.35)
TRAIL = [(JAR[0] - 0.1, JAR[1] - 0.05), (-0.6, 0.2), (-1.3, -0.35), (-1.9, -0.55), (-2.55, HOLE1_Y)]
CAM18_J = Cam((JAR[0] - 0.25, -1.0, 0.75), (JAR[0], JAR[1] - 0.1, 0.12), 32)
CAM18_H = Cam((H18[0] - 0.25, H18[1] - 0.85, 0.5), (H18[0], H18[1], 0.45), 46)
CAM18_WALL = Cam((-0.85, -2.85, 0.5), (-2.45, -1.75, 0.32), 30)
CAM18_HC = Cam((-2.2, -2.85, 0.3), (HW[0], HW[1], 0.22), 40)
CAM18_A = Cam((-1.0, -3.2, 0.5), (A18[0], A18[1], 0.4), 44)


def c18_cam(S, t):
    s46, e46, s47, s48, s49 = B18.s(46), B18.e(46), B18.s(47), B18.s(48), B18.s(49)
    if t < s46 - 0.2:
        return push(CAM18_J, 0.1 * ease(lin(t, 0, s46)))
    if t < e46 + 0.3:
        return push(CAM18_H, 0.15 * ease(lin(t, s46 - 0.2, e46)))
    if t < s47 - 0.3:       # 꿀 자국을 따라 팬
        k = ease(lin(t, e46 + 0.3, s47 - 0.75))
        tg = vlerp((JAR[0] - 0.1, JAR[1] - 0.1, 0.0), (-2.5, HOLE1_Y, 0.08), k)
        return Cam(vlerp((JAR[0] + 0.3, -0.9, 0.9), (-1.2, -1.05, 0.5), k), tg, 32)
    if t < s48 - 0.1:
        return push(CAM18_HC, 0.18 * ease(lin(t, s47 - 0.3, s47 + 1.0)))
    if t < s49 - 0.1:
        return drift(CAM18_A, t)
    return shake(drift(CAM18_WALL, t), t, T18_HIT, 0.035)


def adele_slide(S, a, p0, p1, u, turn=None):
    """아델 배 미끄럼 (엎드려 쭉). u 0..1."""
    x, y = vlerp(p0, p1, u)
    tr = toward(p0, p1) if turn is None else turn
    S.place(a, x, y, tr, 0.11)
    a.root.rotation_euler = (R(82), 0, tr)
    HB.adele_flip(a, "l", up=25, fwd=-60)
    HB.adele_flip(a, "r", up=25, fwd=-60)
    a.head.rotation_euler.x = R(-62)


def c18_pose(S, t):
    s46, e46, s47, e47, s48, e48, s49, e49 = (f(n) for n in (46, 47, 48, 49) for f in (B18.s, B18.e))
    hit = t >= T18_HIT
    office(S, t, mon=1.0, jar=None, hole2=hit, rub2=(t - T18_HIT) if hit else None)
    h, a = S.honey, S.adele
    K = S.extra["k6"]
    mountain(S, 1.0, 1.0)
    dock(S, t, yaw=R(180))
    K6.undo_button(S, (UNDO[0], UNDO[1], 0.0), 0.0, rz=R(-25))
    K6.trail(S, TRAIL)
    # 꿀단지 자리: 영수증만 남음, 구멍 끝에 너구리 꼬리 (쏙 사라짐)
    tl = 1 - ease(lin(t, s47 - 1.0, s47 - 0.6))
    if tl > 0.01:
        K6.tail(S, (WALL_X - 0.1 - 0.4 * (1 - tl), HOLE1_Y + 0.1, 0.06), R(15), R(25) * math.sin(t * 9))
    # ---- 허니
    if t < s47 - 0.35:
        S.place(h, H18[0], H18[1], face_dir(0.15, -1) if t < e46 + 0.2 else lerp(face_dir(0.15, -1), face_dir(-1, -0.5), ease(lin(t, e46 + 0.2, e46 + 0.7))))
        HB.look_at(h, (JAR[0], JAR[1], 0.0), 1 - HB.env(t, s46 - 0.25, None, 0.15))
        HB.look_at(h, CAM18_H.loc, beat(t, s46 - 0.2, e46 + 0.2, 0.12))
        HB.arm(h, "r", fwd=40, out=20, bend=40, amt=beat(t, 0.2, s46, 0.2))       # 빈 자리를 더듬
        S.expr(h, "wide")                                                         # 눈이 두 번째로 커짐
        HB.look_at(h, (-2.5, HOLE1_Y, 0.1), HB.env(t, e46 + 0.3, None, 0.2))
    elif t < T18_RUN:
        # 멀쩡한 쪽 벽 앞에서 웅크림 (낮게)
        S.place(h, HW[0], HW[1], face_dir(-1, -0.7) if t < s49 else face_dir(-1, 0))
        cr = ease(lin(t, s47 - 0.35, s47 + 0.3))
        HB.dig(h, cr, t, hz=0.0)
        h.root.location.x += 0.03 * math.sin(t * 9) * beat(t, s48, T18_RUN, 0.2)            # 엉덩이 실룩 (돌진 준비)
        HB.look_at(h, CAM18_HC.loc, beat(t, s47 - 0.1, e47 + 0.3, 0.15) * 0.8)
        ang = HB.env(t, s47 - 0.1, None, 0.15)
        S.expr(h, {"angry": 0.8 * ang, "wide": 0.2 * ang, "deadpan": 1 - ang})
    else:
        u = lin(t, T18_RUN, T18_HIT + 0.25)
        HB.walk(S, h, HW, (-3.4, HOLE2_Y), T18_RUN, T18_HIT + 0.3, t, rate=4.2)
        HB.lean(h, 1.0, deg=55)
        S.expr(h, "angry")
        _ = u
    # ---- 아델: 피자 상자를 흔듦 '제2조!!' → 따라 미끄러져 들어감 (못 멈춤)
    T_SL = T18_HIT + 0.3
    if t < T_SL:
        HB.adele_walk(S, a, (-0.6, -2.3), A18, s47, s48 - 0.15, t, rate=4.0, turn_to=face_dir(-0.6, -0.8), flips=False)
        if t > s47:
            m = HB.world_matrix(a.root)
            w = math.sin((t - s48) * 2 * math.pi * 4.5) * beat(t, s48 - 0.1, e48 + 0.35, 0.08)
            cp = m @ V3((0.02, -0.19, 0.42 + 0.03 * abs(w)))
            K6.contract(S, tuple(cp), (R(80), R(14) * w, face_dir(-0.1, -1)), c3=False)
            HB.adele_flip(a, "l", up=75, fwd=60)
            HB.adele_flip(a, "r", up=75, fwd=60)
        S.adele_face("scream" if s48 - 0.1 < t < e48 + 0.1 else {"angry": 0.6, "shock": 0.4}, look=h)
        a.root.location.z += hop(t, s48 - 0.05, 0.3, 0.12) + hop(t, T18_HIT, 0.3, 0.1)
        if t > T18_RUN:     # 달려가다 철퍼덕
            HB.adele_walk(S, a, A18, (-1.6, HOLE2_Y), T18_RUN + 0.1, T_SL, t, rate=5.0, flips=False)
    else:
        u = lin(t, T_SL, T_SL + 0.75)
        adele_slide(S, a, (-1.6, HOLE2_Y), (-3.6, HOLE2_Y), u)
        S.adele_face("scream")
    alive(S, t, a=t < T_SL)


# ================================================================ c19 — ……노크는? (래리 사무실: 경광등, 거꾸로 얼굴) / 벽에 했어. (이빨) → 아델 볼링, 꿀단지 공중 → 입으로 받음
B19L = Beats(1.5)
B19L.say(50)
B19L.say(51, 0.35)
T19_STRIKE = B19L.e(51) + 0.55
T19_CATCH = T19_STRIKE + 0.75
C19L_END = round(T19_CATCH + 1.0, 3)
LCAM_L = Cam((-3.35, -2.85, 0.5), (LP[0] - 0.1, LP[1] + 0.35, 0.62), 30)       # 래리 + 뒤에 모니터
LCAM_H = Cam((-4.15, -2.75, 0.42), (LH[0], LH[1], 0.4), 44)                    # 허니 (구멍 앞)
LCAM_W = Cam((-4.75, -3.75, 0.85), (-3.7, -1.5, 0.45), 26)
LMON_ALL = dict(on=1.0, flips=[1.0] * 9, stamps=[1.0] * 9)
SL0, SL1 = (-2.9, HOLE2_Y), (LP[0] - 0.75, LP[1] + 0.05)


def c19_cam(S, t):
    s50, s51 = B19L.s(50), B19L.s(51)
    if t < s51 - 0.15:
        return drift(push(LCAM_L, 0.14 * ease(lin(t, 0.2, s50 + 0.5))), t)
    if t < T19_STRIKE - 0.5:
        return drift(push(LCAM_H, 0.12 * ease(lin(t, s51, s51 + 0.6))), t)
    c = LCAM_W
    if t > T19_STRIKE + 0.35:
        c = Cam(vlerp(LCAM_W.loc, (-4.3, -3.2, 0.6), ease(lin(t, T19_STRIKE + 0.35, T19_CATCH))),
                vlerp(LCAM_W.target, (LH[0] - 0.1, LH[1] + 0.1, 0.5), ease(lin(t, T19_STRIKE + 0.35, T19_CATCH))), 30)
    return shake(shake(c, t, T19_STRIKE, 0.03), t, T19_CATCH, 0.012)


def larry_office(S, t, **kw):
    office(S, t, mon=1.0, jar=None, hole2=True, rub2=kw.pop("rub2", 99.0), lmon=LMON_ALL, lbeacon=1.0, **kw)


def c19_pose(S, t):
    s50, e50, s51, e51 = B19L.s(50), B19L.e(50), B19L.s(51), B19L.e(51)
    larry_office(S, t, rub2=t + 0.6)
    h, a, Lr = S.honey, S.adele, S.larry
    struck = t >= T19_STRIKE
    # ---- 래리: 꿀단지를 든 채 굳음 (이마에 도장)
    if not struck:
        HB.larry_upright(S, Lr, LP[0], LP[1], face_dir(0.85, -0.6))
        larry_carry(S)
        cp = larry_chest(S, 0.0)
        K6.jar(S, (cp.x, cp.y, cp.z - 0.1), level=0.18, receipt=False, rot=(0, 0, 0.6), scale=0.8)
        Lr.neck.rotation_euler.z += R(-28) * HB.env(t, 0.5, None, 0.1)             # 구멍 쪽으로 고개만
        Lr.root.rotation_euler.y += R(2.5) * math.sin(t * 31) * beat(t, 0.5, s50, 0.1)       # 덜덜
        jp = None
    else:
        u = lin(t, T19_STRIKE, T19_STRIKE + 0.6)
        larry_plank(S, (LP[0] - 0.55 * ease(u), LP[1] + 0.25 * ease(u)), face_dir(0.85, -0.6) + 7.0 * u * (u < 1), min(1.0, u * 1.6))
        Lr.root.location.z += 0.45 * math.sin(math.pi * u) * (u < 1)
        K6.tongue(S, "larry", Lr, 0.0)
        # 꿀단지: 공중으로 → 허니 입
        ju = lin(t, T19_STRIKE, T19_CATCH)
        hm = head_pt(h, 0.0)
        p0 = V3((LP[0], LP[1] - 0.1, 0.3))
        jp = p0.lerp(V3((hm.x - 0.12, hm.y - 0.02, hm.z - 0.08)), ju)
        jp.z += 0.95 * math.sin(math.pi * ju)
    larry_mark(S)
    # ---- 허니: 벽에 했어. (이빨)
    HB.walk(S, h, (-2.75, HOLE2_Y), LH, 0.0, 0.5, t, rate=3.8, turn_to=face_dir(-1, -0.55))
    HB.lean(h, 1 - ease(lin(t, 0.3, 0.7)), deg=45)
    if t < T19_STRIKE:
        HB.look_at(h, (LP[0], LP[1], 0.4), 0.8)
        gr = HB.env(t, s51 - 0.25, None, 0.12)
        S.expr(h, {"angry": gr, "deadpan": 1 - gr})
        if not (s51 < t < e51):
            S.talk_override(h, 0.3 * gr)                                             # 이빨을 드러냄
        HB.arm(h, "r", fwd=70, out=25, bend=20, amt=beat(t, s51 + 0.1, e51 + 0.2, 0.1))      # 뒤(벽)를 엄지로
    else:
        ju = lin(t, T19_STRIKE, T19_CATCH)
        HB.look_at(h, tuple(jp), 1.0 if ju < 1 else 0.0)
        S.expr(h, "wide" if ju < 1 else "deadpan")
        S.talk_override(h, 0.9 * ease(lin(t, T19_CATCH - 0.3, T19_CATCH - 0.05)) if ju < 1 else 0.55)
        HB.lean(h, math.sin(math.pi * lin(t, T19_CATCH - 0.2, T19_CATCH + 0.3)), deg=-14)
        if ju >= 1:
            HB.look_at(h, c19_cam(S, t).loc, HB.env(t, T19_CATCH + 0.2, None, 0.15) * 0.7)
    if struck:
        if lin(t, T19_STRIKE, T19_CATCH) < 1:
            K6.jar(S, tuple(jp), level=0.18, receipt=False, rot=(t * 9, t * 5, 0.6), scale=0.8)
        else:       # 입에 문 꿀단지
            K6.jar(S, (0.0, -0.2, -0.27), level=0.18, receipt=False, rot=(R(8), 0, 0), parent=h.head, scale=0.72)
    # ---- 아델: 배로 미끄러져 와서 래리를 볼링핀처럼
    u = lin(t, T19_STRIKE - 0.55, T19_STRIKE + 0.75)
    if u > 0:
        adele_slide(S, a, SL0, (SL1[0] - 0.9, SL1[1] + 0.3), ease(u) if u > 0.5 else u * 1.0 * (0.5 + u), turn=toward(SL0, SL1))
        a.root.rotation_euler.z += 2.5 * max(0.0, u - 0.42) * (1 - u)
        S.adele_face("scream")
    alive(S, t, a=False)


# ================================================================ c20 — ……너네 도장 믿었는데. / 나도 쟤네 100점 믿었어. (구멍 너머 제럴드 12대가 일제히 고개를 돌림)
B20 = Beats(0.6)
B20.say(52)
B20.say(53, 0.4)
T20_TURN = B20.e(53) + 0.25
C20_END = round(T20_TURN + 1.25, 3)
LD = (LP[0] - 0.55, LP[1] + 0.25)            # 쓰러진 래리
AD = (LD[0] + 0.12, LD[1] - 0.02)            # 그 위의 아델
LCAM_D = Cam((-3.75, -2.5, 0.3), (LD[0] + 0.1, LD[1] + 0.25, 0.5), 30)       # 깔린 래리 + 위에 모니터
LCAM_DC = Cam((-4.2, -2.05, 0.22), (LD[0] + 0.05, LD[1] - 0.1, 0.16), 44)
LCAM_HJ = Cam((-3.95, -2.85, 0.48), (LH[0], LH[1], 0.44), 46)
LCAM_HOLE = Cam((-3.75, -2.5, 0.45), (-2.0, -1.85, 0.14), 36)
PEEK = [(-2.2 + 0.34 * (i // 4) + 0.1 * (i % 2), HOLE2_Y - 0.5 + 0.33 * (i % 4)) for i in range(12)]


def c20_cam(S, t):
    s52, e52, s53, e53 = B20.s(52), B20.e(52), B20.s(53), B20.e(53)
    if t < s53 - 0.12:
        return drift(push(LCAM_D, 0.1 * ease(lin(t, s52 + 0.5, e52 + 0.3))), t)
    if t < e53 + 0.02:
        return drift(push(LCAM_HJ, 0.1 * ease(lin(t, s53, e53))), t)
    return push(LCAM_HOLE, 0.2 * ease(lin(t, e53, C20_END)))


def pile_up(S, t, look_mon=1.0):
    """아델 밑에 깔린 래리."""
    a, Lr = S.adele, S.larry
    larry_plank(S, LD, face_dir(0.2, -1), 1.0)
    larry_mark(S)
    S.place(a, AD[0], AD[1], face_dir(0.9, -0.3), 0.15)
    a.root.rotation_euler = (R(80), 0, face_dir(0.9, -0.3))
    HB.adele_flip(a, "l", up=50, fwd=-20)
    HB.adele_flip(a, "r", up=50, fwd=-20)
    a.head.rotation_euler.x = R(-55)
    Lr.neck.rotation_euler.x += R(-22) * look_mon


def c20_pose(S, t):
    s52, e52, s53, e53 = B20.s(52), B20.e(52), B20.s(53), B20.e(53)
    larry_office(S, t)
    h, a, Lr = S.honey, S.adele, S.larry
    pile_up(S, t, beat(t, s52 - 0.2, e52 + 0.4, 0.2))
    Lr.neck.rotation_euler.z += R(10) * math.sin(t * 2.3)
    S.adele_face({"scared": 0.5, "deadpan": 0.5}, look=(0.5 * math.sin(t * 1.7), 0.2))
    a.head.rotation_euler.z += R(20) * math.sin(t * 1.3)
    # 허니: 꿀단지를 문 채
    S.place(h, LH[0], LH[1], face_dir(-1, -0.55))
    K6.jar(S, (0.0, -0.2, -0.27), level=0.18, receipt=False, rot=(R(8), 0, 0), parent=h.head, scale=0.72)
    if not (s53 < t < e53):
        S.talk_override(h, 0.55)
    else:
        S.talk_override(h, 0.55 + 0.12 * math.sin(t * 22))
    HB.look_at(h, (LD[0], LD[1], 0.2), 0.7 * (1 - beat(t, s53 + 0.6, None, 0.2)))
    HB.look_at(h, LCAM_HJ.loc, beat(t, s53 + 0.6, None, 0.2) * 0.8)
    HB.arm(h, "l", fwd=60, out=30, bend=30, amt=beat(t, s53 + 0.2, e53, 0.15))        # 구멍 너머 제럴드들을 가리킴
    S.expr(h, "deadpan")
    # 구멍 너머 제럴드 12대: 일제히 고개(몸)를 돌림
    tu = back(lin(t, T20_TURN, T20_TURN + 0.25), 2.0)
    for i in range(12):
        x, y = PEEK[i]
        K6.gerald(S, i, x, y, lerp(R(200) + 0.6 * math.sin(i * 2.3), toward((x, y), (-4.2, HOLE2_Y)), tu),
                  look=(0, 0.2) if tu > 0.5 else (math.sin(t * 2 + i), 0.0), squash=hop(t, T20_TURN, 0.2, 0.5))
    alive(S, t, a=False)


# ================================================================ c21 — 소음! 투자 깎는다! (뚜껑·지팡이 쿵 → 허니·아델·래리·제럴드 12대 동시에 뻣뻣, 혀 셋) / ……이거 되네.
B21 = Beats(0.35)
B21.say(54)
T21_TH = 0.95
T21_UP = (T21_TH + 2.9, T21_TH + 3.4)
B21.say(55, at=T21_TH + 1.75)
C21_END = round(T21_UP[1] + 0.4, 3)
HT2 = (-3.75, -1.55)
LCAM_UP = Cam((-4.2, -3.3, 0.25), (HT2[0], HT2[1], 2.2), 22)
LCAM_ALL = Cam((-4.45, -3.85, 0.95), (-3.7, -1.6, 0.3), 26)
LCAM_G = LCAM_HOLE
LCAM_LR = Cam((-4.35, -2.7, 0.32), (LD[0], LD[1] + 0.1, 0.14), 46)
HD21 = (LH[0] - 0.1, LH[1] - 0.05)
AD21 = (-3.55, -1.25)


def c21_cam(S, t):
    s55 = B21.s(55)
    if t < T21_TH - 0.05:
        return shake(LCAM_UP, t, 0.05, 0.004, 9, 2)
    if t < T21_TH + 0.75:
        return shake(LCAM_ALL, t, T21_TH, 0.03)
    if t < s55 - 0.25:
        return shake(LCAM_G, t, T21_TH + 0.95, 0.008)
    if t < T21_UP[0] - 0.1:
        return push(LCAM_LR, 0.12 * ease(lin(t, s55 - 0.25, s55 + 0.8)))
    return LCAM_ALL


def c21_pose(S, t):
    s55, e55 = B21.s(55), B21.e(55)
    larry_office(S, t)
    h, a, Lr = S.honey, S.adele, S.larry
    drop = lin(t, 0.25, T21_TH) ** 1.3 if t < T21_UP[0] else 1 - ease(lin(t, *T21_UP))
    op = back(lin(t, 0.0, 0.3))
    K6.hatch(S, HT2[0], HT2[1], op, drop, tag_sw=R(14) * wobble(t, 2.2, 1, 1.5, T21_TH))
    f = fall_curve(t, T21_TH + 0.03)
    # 허니 (꿀단지를 문 채 쿵)
    honey_plank(S, HD21, face_dir(-1, -0.4), f)
    K6.jar(S, (0.0, -0.2, -0.27), level=0.18, receipt=False, rot=(R(8), 0, 0), parent=h.head, scale=0.72)
    S.talk_override(h, 0.55)
    S.expr(h, "deadpan")
    if f > 0.3:
        h._force_blink = 1.0
        K6.tongue(S, "honey", h, back(lin(t, T21_TH + 0.15, T21_TH + 0.35)), side=-1.0)
    # 아델: 벌떡 섰다가 그대로 뒤로
    if t < T21_TH - 0.5:
        pile_up(S, t, 0.0)
    else:
        up = ease(lin(t, T21_TH - 0.5, T21_TH - 0.2))
        adele_plank(S, AD21, face_dir(-0.2, -1), f)
        a.root.location.z += 0.1 * math.sin(math.pi * up) * (up < 1)
        S.adele_face("shock" if f < 0.5 else "deadpan", jaw=0.5 * f, look=(0, 0.9) if f < 0.5 else None)
        if f > 0.5:
            a._force_blink = 1.0
            K6.tongue(S, "adele", a, back(lin(t, T21_TH + 0.2, T21_TH + 0.4)))
    # 래리
    if t < T21_TH - 0.5:
        pass
    else:
        larry_plank(S, LD, face_dir(0.2, -1), max(f, 1.0 if t < T21_TH - 0.2 else f))
        larry_plank(S, LD, face_dir(0.2, -1), 1.0)
        larry_mark(S)
    S.L.larry_talk(Lr, 0.0)
    if t > T21_TH:
        if not (s55 < t < e55):
            S.talk_override(Lr, 0.5)
        K6.tongue(S, "larry", Lr, back(lin(t, T21_TH + 0.2, T21_TH + 0.4)) * (1 - beat(t, s55 - 0.1, e55 + 0.1, 0.1) * 0.6))
        Lr.neck.rotation_euler.z += R(25) * math.sin((t - s55) * 4.0) * beat(t, s55 - 0.3, e55 + 0.3, 0.15)     # 눈만(고개만) 굴림
    # 제럴드 12대: 동시에 벌렁
    for i in range(12):
        x, y = PEEK[i]
        fl = ease(lin(t, T21_TH + 0.05, T21_TH + 0.3))
        K6.gerald(S, i, x, y, toward((x, y), (-4.2, HOLE2_Y)), flip=fl, dead=fl > 0.3, z=0.16 * math.sin(math.pi * fl) * (fl < 1))
    alive(S, t, h=False, a=False)


# ================================================================ c22 (밤) — ……내일은 돌 한 개만 줄게. / (끝까지 읽음, X 도장) 틀렸어. / 한 장인데?!
B22n = Beats(0.6)
B22n.say(56)
T22_FEED = B22n.s(56) + 0.9
T22_SPIT = B22n.e(56) + 0.45
T22_READ = (T22_SPIT + 0.95, T22_SPIT + 3.35)      # 눈동자가 줄을 따라
T22_X = T22_READ[1] + 0.4
B22n.say(57, at=T22_X + 0.35)
B22n.say(58, 0.3)
C22N_END = B22n.end(0.5)
HN = (0.55, -0.5)
AN = (1.1, -0.42)
GN = (0.82, -0.95, R(160))
CAM22_TWO = Cam((0.85, -2.25, 0.55), (0.8, -0.55, 0.3), 34)
CAM22_H = Cam((0.72, -1.25, 0.62), (HN[0], HN[1], 0.45), 50)
CAM22_OTS = Cam((0.2, -0.05, 0.75), (HN[0] + 0.1, HN[1] - 0.3, 0.25), 36)
CAM22_A = Cam((0.9, -1.5, 0.48), (AN[0], AN[1], 0.4), 44)


def c22_cam(S, t):
    s57, s58 = B22n.s(57), B22n.s(58)
    if t < T22_SPIT + 0.7:
        return drift(push(CAM22_TWO, 0.1 * ease(lin(t, 0, T22_SPIT))), t)
    if t < T22_X - 0.3:
        return push(CAM22_H, 0.16 * ease(lin(t, T22_READ[0], T22_READ[1])))
    if t < s58 - 0.1:
        return shake(drift(CAM22_TWO, t), t, T22_X, 0.014)
    return drift(push(CAM22_A, 0.1 * ease(lin(t, s58, s58 + 0.5))), t)


def night_mount(S):
    mountain(S, 1.2, 0.2, mid=False)


def night_office(S, t, **kw):
    kw.setdefault("jar", (JAR, 0.18, 0.0))
    office(S, t, mon=1.0, night=True, hole2=True, **kw)
    HB.face_light(S.honey, 2.4)


def c22_pose(S, t):
    s56, e56, s57, e57, s58, e58 = (f(n) for n in (56, 57, 58) for f in (B22n.s, B22n.e))
    night_office(S, t)
    h, a = S.honey, S.adele
    K = S.extra["k6"]
    night_mount(S)
    dock(S, t, skip=(7,), yaw=R(180))
    # 제럴드 7: 돌 하나 꿀꺽 → 종이 한 장
    K6.gerald(S, 7, GN[0], GN[1], GN[2], mouth=beat(t, T22_FEED - 0.1, T22_FEED + 0.5, 0.08),
              squash=hop(t, T22_FEED + 0.5, 0.25, 1.0) + spit_kick(t, T22_SPIT), look=(0.5, 0.8))
    # 아델
    S.place(a, AN[0], AN[1], cheat(AN, HN, 0.8))
    fu = lin(t, T22_FEED - 0.4, T22_FEED + 0.5)
    HB.adele_flip(a, "r", up=40 + 25 * math.sin(math.pi * fu), fwd=65, amt=beat(t, s56, T22_FEED + 0.6, 0.15))
    fp = flip_pt(a, "r")
    mp = K6.gerald_mouth_pt(*GN)
    if fu < 0.6:
        K6.stone(S, 0, (fp.x, fp.y - 0.02, fp.z - 0.02), (0, 0, 1.0))
    elif fu < 1:
        u = (fu - 0.6) / 0.4
        K6.stone(S, 0, tuple(V3(tuple(fp)).lerp(V3(mp), u) + V3((0, 0, 0.08 * math.sin(math.pi * u)))), (u * 4, 0, 1.0))
    if t < T22_SPIT:
        S.adele_face({"whisper": 0.6, "sad": 0.4}, look=h if t < T22_FEED - 0.3 else (GN[0], GN[1], 0.1))
    elif t < s58 - 0.1:
        S.adele_face({"whisper": 0.5, "happy": 0.5} if t < T22_X else "shock", look=h)
        S.adele_body(tilt=R(8) * beat(t, T22_READ[0], T22_X, 0.4))           # 기대하며 들여다봄
        a.root.location.z += hop(t, T22_X + 0.02, 0.25, 0.08)
    else:
        S.adele_face("scream" if t < e58 else "shock", look=h)
        a.root.location.z += hop(t, s58 - 0.05, 0.3, 0.12)
        HB.adele_pose_flail(a, t, beat(t, s58, e58 + 0.2, 0.08) * 0.7)
    # 허니: 종이 한 장을 받아 끝까지 읽음 (눈동자가 줄을 따라) → X 도장 쾅
    S.place(h, HN[0], HN[1], face_dir(0.3, -1))
    got = lin(t, T22_SPIT, T22_SPIT + 0.7)
    rd = lin(t, *T22_READ)
    stamped = t >= T22_X
    held = t > T22_SPIT + 0.7 and t < T22_X + 1.3
    if 0 < got < 1:
        K6.arc_sheet(S, 3, K6.gerald_slot_pt(*GN), (HN[0] + 0.1, HN[1] - 0.2, 0.36), got, h=0.4, spin=0.6)
    HB.arm(h, "l", fwd=58, out=-4, bend=62, amt=HB.env(t, T22_SPIT + 0.5, T22_X + 1.3, 0.15))
    down = math.sin(math.pi * lin(t, T22_X - 0.18, T22_X + 0.16)) ** 0.7 if T22_X - 0.18 < t < T22_X + 0.16 else 0.0
    if held:
        lp = hand_pt(h, "l")
        dp = (lp.x + 0.07, lp.y - 0.06, lp.z - 0.07)
        d = K6.doc(S, dp, (R(38), 0, face_dir(-0.5, -1) + R(180)), xstamp=lin(t, T22_X, T22_X + 0.12) if stamped else 0.0, scale=0.45)
        _ = d
        if t > T22_READ[1] + 0.05:
            HB.arm(h, "r", fwd=lerp(120, 62, down), out=-12, bend=lerp(50, 60, down))
            hold_stamp(S, h, "r", "x")
        HB.look_at(h, dp, 1.0 - beat(t, s57 - 0.05, None, 0.12))
        if 0 < rd < 1:
            nl = 4
            ln = min(nl - 1, int(rd * nl))
            lu = rd * nl - ln
            honey_eyes(S, -0.9 + 1.8 * ease(lu), 0.35 - 0.25 * ln)
            h.neck.rotation_euler.z += R(7) * (-1 + 2 * ease(lu))
            h.neck.rotation_euler.x += R(3) * ln
    HB.look_at(h, CAM22_TWO.loc, beat(t, s57 - 0.05, e57 + 0.3, 0.12) * 0.8)
    HB.look_at(h, (AN[0], AN[1], 0.5), beat(t, e57 + 0.3, None, 0.15) * 0.6)
    S.expr(h, "deadpan" if not (0 < rd < 1) else {"neutral": 0.6, "deadpan": 0.4})
    alive(S, t, h=not (0 < rd < 1))


# ================================================================ c24 (밤) — ……그럼 저 천 장은? / …… (종이 산을 봄 → 뻣뻣하게 쿵, 혀) + 자막 카드 62
B24 = Beats(0.7)
B24.say(60)
B24.say(61, 0.8)
T24_FALL = B24.s(61) + 0.75
B24.say(62, at=T24_FALL + 1.0)
C24_END = B24.end(0.2)
CAM24_TWO = Cam((1.55, -1.7, 0.42), (0.6, -0.4, 0.5), 30)        # 둘 + 뒤로 종이 산이 치솟음
CAM24_MT = Cam((0.9, -1.55, 0.22), (MOUNT[0] + 0.2, MOUNT[1], 0.85), 24)
CAM24_H = Cam((0.4, -1.4, 0.45), (HN[0] - 0.1, HN[1], 0.42), 46)
CAM24_D = Cam((1.0, -1.75, 0.55), (HN[0] - 0.2, HN[1] + 0.1, 0.18), 32)
HN_TURN = face_dir(0.9, -0.42)


def c24_cam(S, t):
    s60, e60, s61 = B24.s(60), B24.e(60), B24.s(61)
    if t < e60 + 0.1:
        return drift(push(CAM24_TWO, 0.08 * ease(lin(t, 0, e60))), t)
    if t < s61 - 0.1:
        return push(CAM24_MT, 0.12 * ease(lin(t, e60, s61)), dz=0.15)
    if t < T24_FALL - 0.12:
        return push(CAM24_H, 0.14 * ease(lin(t, s61 - 0.1, T24_FALL)))
    return shake(push(CAM24_D, 0.08 * ease(lin(t, T24_FALL + 0.5, C24_END))), t, T24_FALL + 0.22, 0.02)


def c24_pose(S, t):
    s60, e60, s61 = B24.s(60), B24.e(60), B24.s(61)
    night_office(S, t)
    h, a = S.honey, S.adele
    night_mount(S)
    dock(S, t, skip=(7,), yaw=R(180))
    K6.gerald(S, 7, GN[0], GN[1], GN[2], look=(0.5, 0.8))
    top = (MOUNT[0], MOUNT[1], 1.3)
    # 아델
    S.place(a, AN[0], AN[1], lerp(cheat(AN, HN, 0.8), face_dir(-0.8, -0.2), ease(lin(t, s60 + 0.2, s60 + 0.7))) if t < T24_FALL
            else cheat(AN, HN, 0.6))
    if t < T24_FALL:
        HB.look_at(a, top, HB.env(t, s60 + 0.3, None, 0.25))
        S.adele_face({"whisper": 0.5, "scared": 0.5}, look=top if t > s60 + 0.3 else h)
        HB.adele_pose_point(a, "l", top, beat(t, s60 + 0.4, e60 + 0.4, 0.2) * 0.8, look=False)
    else:
        HB.look_at(a, (HN[0] - 0.3, HN[1], 0.1), 0.9)
        S.adele_face({"deadpan": 0.6, "sad": 0.4}, look=h)
        # 발끝으로 콕
        k = math.sin(math.pi * lin(t, T24_FALL + 0.9, T24_FALL + 1.15)) + math.sin(math.pi * lin(t, T24_FALL + 1.9, T24_FALL + 2.15))
        a.feet[0].rotation_euler.x -= R(50) * k
        a.feet[0].location.z += 0.04 * k
        S.adele_body(tilt=R(-8) * k)
        a.head.rotation_euler.y += R(10) * math.sin(t * 1.4)
    # 허니
    if t < T24_FALL:
        S.place(h, HN[0], HN[1], lerp(face_dir(0.3, -1), HN_TURN, ease(lin(t, T24_FALL - 0.1, T24_FALL))))
        HB.look_at(h, top, HB.env(t, s60 + 0.5, s61 + 0.45, 0.3))
        HB.look_at(h, CAM24_H.loc, beat(t, s61 + 0.4, None, 0.1))
        HB.arm(h, "r", fwd=45, out=6, bend=55)
        hold_stamp(S, h, "r", "x")
        S.expr(h, "deadpan")
        S.talk_override(h, 0.0)
    else:
        rock = wobble(t, 8, 1, 9, T24_FALL + 1.0) + wobble(t, 8, 1, 9, T24_FALL + 2.0)
        honey_plank(S, HN, HN_TURN, fall_curve(t, T24_FALL), rock=rock)
        honey_dead_face(S, t, T24_FALL)
        dr = lin(t, T24_FALL, T24_FALL + 0.5)
        S.show(K6.stamp(S, "x"), (HN[0] + 0.3 + 0.2 * dr, HN[1] - 0.3, 0.055 + 0.2 * math.sin(math.pi * dr) * (dr < 1)), (R(90) * ease(dr), R(200) * dr, 0.3))
    alive(S, t, h=t < T24_FALL)


# ================================================================ iv63 (밤) — 인터뷰(허니): 쉬고 있어. (눈 밑이 퀭함. 뒤에 종이 산)
B63 = Beats(1.1)
B63.say(63)
C63_END = B63.end(1.0)


def iv63_pose(S, t):
    s, e = B63.s(63), B63.e(63)
    night_office(S, t)
    h = S.honey
    K = S.extra["k6"]
    night_mount(S)
    dock(S, t, yaw=R(180))
    for k in range(3):
        i = (k * 5 + 2) % 12
        x, y = DOCK[i]
        K6.arc_sheet(S, k, K6.gerald_slot_pt(x, y, R(180)), (MOUNT[0] + 0.3, MOUNT[1] + 0.2, 0.8), (t * 0.55 + k * 0.33) % 1.0, h=0.7, seed=k)
    honey_on_couch(S, h)
    HB.arm(h, "r", fwd=48, out=6, bend=58)
    hold_stamp(S, h, "r", "x")
    HB.look_at(h, IV_CAM.loc, 1.0)
    h.neck.rotation_euler.x += R(6) + R(7) * max(0.0, math.sin((t - 0.2) * 2 * math.pi / 2.6)) * (t < s - 0.2)      # 꾸벅
    S.expr(h, {"sleepy": 0.75, "deadpan": 0.25})
    for i, c in enumerate(h.eye_ctls):       # 눈 밑 다크서클
        p = c.location
        S.show(K["eyebags"][i], (p.x * 1.02, p.y - 0.012, p.z - 0.026), (R(-8), 0, 0), parent=c.parent)
    # 왼쪽 눈꺼풀이 파르르
    if e < t < e + 0.8:
        h._wink = (-1, 0.74 + 0.2 * abs(math.sin(t * 30)))
    alive(S, t, a=False)


# ================================================================ c25 — 태그: 제4조! 래리는 노크할 것! / 반품이요. / ……퇴근.
B25 = Beats(1.0)
B25.say(64)
T25_KNOCK = B25.e(64) + 0.55
B25.say(65, at=T25_KNOCK + 0.75)
T25_OPEN = B25.s(65) - 0.25
T25_FLOOD = B25.e(65) + 0.1
B25.say(66, at=T25_FLOOD + 2.3)
C25_END = B25.end(1.0)
A25 = (-2.15, -0.2)
CAM25_W = Cam((0.35, -3.0, 0.85), (-1.35, -1.0, 0.36), 28)
CAM25_F = Cam((-1.2, -1.95, 0.55), (-2.5, -0.65, 0.42), 32)
CAM25_C = Cam((SEAT[0] + 0.5, SEAT[1] - 1.9, 0.85), (SEAT[0] - 0.05, SEAT[1], 0.5), 34)


def c25_cam(S, t):
    s66 = B25.s(66)
    if t < T25_OPEN - 0.05:
        c = push(CAM25_F, 0.1 * ease(lin(t, 0, T25_KNOCK)))
        for k in range(3):
            c = shake(c, t, T25_KNOCK + 0.17 * k, 0.005)
        return drift(c, t)
    if t < s66 - 0.9:
        return shake(drift(CAM25_W, t), t, T25_FLOOD + 0.2, 0.012, 9, 2)
    return push(CAM25_C, 0.1 * ease(lin(t, s66 - 0.9, s66 + 0.6)))


def c25_pose(S, t):
    s64, e64, s65, e65, s66, e66 = (f(n) for n in (64, 65, 66) for f in (B25.s, B25.e))
    office(S, t, mon=1.0, hole2=True, jar=(JAR, 0.18, 0.0))
    h, a = S.honey, S.adele
    mountain(S, 1.0, 1.0, mid=False)
    dock(S, t, yaw=R(180))
    # 제4조 문짝: 척 붙임 → 똑똑 흔들 → 뿌듯하게 열어 줌
    T_STICK = s64 - 0.45
    op = ease(lin(t, T25_OPEN, T25_OPEN + 0.35))
    kn = sum(wobble(t, 12, 1.0, 14, T25_KNOCK + 0.17 * k) for k in range(3))
    if t > T_STICK:
        f = K6.flap(S, op + 0.012 * kn)
        f.location.x += 0.25 * (1 - back(lin(t, T_STICK, T_STICK + 0.18)))
    # 아델
    S.place(a, A25[0], A25[1], face_dir(-1, -0.3) if t < s64 - 0.2 else cheat(A25, (-0.5, -2.5), 0.4))
    pr = beat(t, T_STICK - 0.15, T_STICK + 0.25, 0.1)
    HB.adele_flip(a, "l", up=30, fwd=85, amt=pr)
    HB.adele_flip(a, "r", up=30, fwd=85, amt=pr)
    if t < T25_KNOCK:
        HB.adele_pose_hands_on_hips(a, HB.env(t, s64 + 0.2, None, 0.2))
        HB.adele_pose_point(a, "r", (WALL_X, HOLE1_Y, 0.6), beat(t, s64 + 0.5, e64 + 0.2, 0.12), look=False)
        S.adele_face({"angry": 0.4, "smug": 0.6} if t < e64 else {"smug": 0.6, "happy": 0.4})
        a.root.location.z += hop(t, s64 - 0.05, 0.3, 0.08)
        a.head.rotation_euler.x += R(-12) * HB.env(t, e64, None, 0.2)          # 뿌듯 (턱 치켜듦)
    elif t < T25_FLOOD:
        HB.look_at(a, (WALL_X, HOLE1_Y, 0.4), 0.9)
        HB.adele_pose_point(a, "l", (WALL_X + 0.3, HOLE1_Y + 0.45, 0.4), op, look=False)
        S.adele_face({"happy": 0.6, "smug": 0.4})
    else:
        # 종이 사태에 휩쓸려 빙글
        u = lin(t, T25_FLOOD, T25_FLOOD + 0.8)
        a.root.location.z += 0.15 * math.sin(math.pi * u) * (u < 1)
        a.root.rotation_euler.z += 6.0 * ease(u)
        S.adele_face("shock" if u < 1 else "deadpan")
        HB.adele_pose_flail(a, t, 1 - ease(lin(t, T25_FLOOD + 0.8, T25_FLOOD + 1.4)))
    # 종이 사태: 구멍 → 소파
    fu = lin(t, T25_FLOOD, T25_FLOOD + 1.3)
    if fu > 0:
        e = ease(fu)
        K6.heap(S, "flood", (lerp(-2.3, SEAT[0] - 0.05, e), lerp(HOLE1_Y, SEAT[1] + 0.05, e), 0.0),
                (0.5 + 0.75 * e, 0.5 + 0.6 * e, 0.4 + 1.1 * e), rz=1.0 + e)
        K6.heap(S, "small", (-2.2, HOLE1_Y, 0.0), (1.6, 1.6, 1.5 * min(1.0, fu * 3)))
        for k in range(40):
            u = (t - T25_FLOOD - 0.03 * k) / 0.8
            K6.arc_sheet(S, k, (WALL_X + 0.05, HOLE1_Y + 0.25 * math.sin(k), 0.3 + 0.25 * abs(math.sin(k * 1.7))),
                         (SEAT[0] + 0.7 * math.sin(k * 2.3), SEAT[1] + 0.5 * math.cos(k * 1.3), 0.3 + 0.3 * abs(math.sin(k))), u, h=0.5, seed=k)
    # 허니: 소파에서 (도장 든 채) → 덮임 → 앞발만 나와 흔듦
    honey_on_couch(S, h)
    if t < T25_FLOOD + 0.9:
        HB.arm(h, "r", fwd=48, out=6, bend=58)
        hold_stamp(S, h, "r")
        HB.look_at(h, (WALL_X, HOLE1_Y, 0.4), beat(t, T25_KNOCK, T25_FLOOD + 0.3, 0.15) * 0.8)
        HB.look_at(h, CAM25_W.loc, beat(t, T25_FLOOD + 0.3, None, 0.1) * 0.8)
        S.expr(h, "deadpan" if t < T25_FLOOD + 0.25 else "wide")
    else:
        up = back(lin(t, s66 - 0.75, s66 - 0.4))
        HB.arm(h, "r", fwd=178, out=12, bend=6)
        h.root.location.z -= 0.12 * (1 - min(1.0, up)) + 0.05
        if up > 0.9:
            HB.wave(h, "r", t, beat(t, s66 - 0.1, None, 0.15), hz=1.6)
        S.expr(h, "deadpan")
    alive(S, t, h=False)


CUTS2 = [
    Cut("c08", C08_END, c08_pose, c08_cam, lines=B08.lines,
        sfx=[(T08_POUR + 0.2, "pebble_clatter", 1.0), (T08_POUR + 0.75, "gulp"), (T08_FALL, "whoosh", 0.5), (T08_FALL + 0.5, "flap"),
             (T08_FALL + 0.3, "lock_click"), (T08_FALL + 0.72, "lock_click"), (T08_FALL + 1.14, "lock_click"), (T08_FALL + 1.56, "lock_click"),
             (T08_FALL + 1.5, "flap"), (T08_FALL + 2.6, "flap")], note="돌 열 개 → 종이 폭포, -₩30,000 연타, 허니 묻힘"),
    Cut("iv22", C22_END, iv22_pose, IV_CAM, lines=B22.lines, sfx=[(T22_COL, "slide_down"), (T22_COL + 0.3, "thud"), (T22_PAW + 0.7, "flap")],
        note="인터뷰(아델): 종이 산 무너짐, 앞발만 나와 한 장 넘김"),
    Cut("c09", C09_END, c09_pose, c09_cam, lines=B09.lines, sfx=[(0.3, "flap"), (1.0, "scrub", 1.2)], note="머리만 내밂 · 제럴드 빨간 펜 100점 · 이거 틀렸어"),
    Cut("c10", C10_END, c10_pose, c10_cam, lines=B10.lines, sfx=[(0.05, "whoosh", 0.4), (1.0, "camera_beep"), (1.3, "scrub", 0.7)],
        note="종이 CU(25): 정확한 지적이십니다! ✅ 100점."),
    Cut("c11", C11_END, c11_pose, c11_cam, lines=B11.lines,
        sfx=[(tp, "stamp") for tp in T11 + T11B] + [(tp + 0.62, "whoosh", 0.3) for tp in T11B] + [(T11_L - 0.1, "sniff")],
        note="슥. 쾅쾅쾅(제럴드 이마) → 쾅, 슥 ×3 (너구리 손) → 래리 등장"),
    Cut("c12", C12_END, c12_pose, c12_cam, lines=B12.lines, sfx=[(T12_STK + 0.2, "tape_rip"), (T12_STK + 0.55, "stamp")],
        note="그거 내 돌이야? 스티커 바꿔치기, 노크는 유료야"),
    Cut("c13", C13_END, c13_pose, c13_cam, lines=B13.lines,
        sfx=[(T13_ST, "stamp"), (T13_INS + 0.5, "whoosh", 0.5), (T13_INS + 0.95, "dryer_tumble", 1.1), (T13_INS + 1.0, "thud")],
        note="안 보고 쾅 → 래리 이마 도장 · 인서트: 옆 사무실 기계"),
    Cut("c14", C14_END, c14_pose, c14_cam, lines=B14.lines,
        sfx=[(0.3, "fire_alarm", 1.6)] + [(1.25 + 0.42 * k, "thud") for k in range(5)] + [(T14_FLIP + 0.2 * k + 0.3, "stamp") for k in range(9)]
        + [(B14.s(34) - 0.05, "squawk")], note="빨간불, 12대 벽 박치기, 모니터 얼굴 뒤집힘 + 도장"),
    Cut("c15", C15_END, c15_pose, c15_cam, lines=B15.lines, sfx=[(T15_FALL + 0.22, "thud"), (T15_FALL + 0.4, "wilt")], note="……나. 죽은 척 2"),
    Cut("iv38", C38_END, iv38_pose, IV_CAM, lines=B38.lines, sfx=[(0.2, "fire_alarm", 1.2)], note="인터뷰(아델): 수평적인 회사, 뒤에 뻗은 허니"),
    Cut("c16", C16_END, c16_pose, c16_cam, lines=B16.lines,
        sfx=[(B16.e(39) - 0.18, "thud")] + [(B16.s(40) + 0.1 + 0.33 * k, "thud") for k in range(3)] + [(B16.s(41), "flap")],
        note="죽지 마! 팔 들었다 놓기, 가슴 위 점프, 100점 종이"),
    Cut("c17", C17_END, c17_pose, c17_cam, lines=B17.lines,
        sfx=[(T17_TOE, "lock_click"), (T17_BACK, "whoosh", 0.6), (T17_BACK + 0.9, "ac_die")], note="한쪽 눈, 발가락으로 되돌리기 버튼, 얼굴들이 바로 섬"),
    Cut("c18", C18_END, c18_pose, c18_cam, lines=B18.lines,
        sfx=[(B18.s(47) - 0.9, "sniff"), (T18_HIT, "bricks"), (T18_HIT, "thud"), (T18_HIT + 0.35, "slide_down"), (B18.s(48) - 0.05, "squawk")],
        note="꿀 없어 · 꿀 자국 · 제2조!! · 벽 돌진 + 아델 배 미끄럼"),
    Cut("c19", C19L_END, c19_pose, c19_cam, lines=B19L.lines,
        sfx=[(0.0, "fire_alarm", 1.2), (T19_STRIKE - 0.5, "slide_down"), (T19_STRIKE, "bowling_strike"), (T19_CATCH, "gulp")],
        note="래리 사무실: 노크는? / 벽에 했어 → 볼링, 꿀단지를 입으로"),
    Cut("c20", C20_END, c20_pose, c20_cam, lines=B20.lines, sfx=[(T20_TURN, "whoosh", 0.3), (T20_TURN + 0.05, "lock_click")],
        note="너네 도장 믿었는데 / 100점 믿었어 → 제럴드 12대 일제히 돌아봄"),
    Cut("c21", C21_END, c21_pose, c21_cam, lines=B21.lines,
        sfx=[(0.0, "creak"), (T21_TH, "thud"), (T21_TH + 0.25, "bowling_strike"), (T21_TH + 0.3, "pebble_clatter", 0.8), (T21_UP[1], "door_slam")],
        note="사르코 2: 전원 죽은 척 (혀 셋 + 제럴드 12대)"),
    Cut("c22", C22N_END, c22_pose, c22_cam, light="night", lines=B22n.lines,
        sfx=[(T22_FEED + 0.5, "gulp"), (T22_SPIT, "whoosh", 0.4), (T22_X, "stamp")], note="밤: 돌 한 개 → 한 장을 끝까지 읽음 → X 도장"),
    Cut("c23", C23_END, c23_pose, c23_cam, light="night", lines=B23c.lines, sfx=[(0.05, "whoosh", 0.4), (1.0, "camera_beep"), (1.3, "scrub", 0.7)],
        note="종이 CU(59): X 맞은 종이에 100점"),
    Cut("c24", C24_END, c24_pose, c24_cam, light="night", lines=B24.lines, sfx=[(T24_FALL + 0.22, "thud"), (T24_FALL + 0.4, "wilt")],
        music=[(T24_FALL + 0.9, "sad_cue")], note="저 천 장은? → 죽은 척 4 + 자막 카드 62"),
    Cut("iv63", C63_END, iv63_pose, IV_CAM, light="night", lines=B63.lines, note="인터뷰(허니): 쉬고 있어. 다크서클"),
    Cut("c25", C25_END, c25_pose, c25_cam, lines=B25.lines,
        sfx=[(B25.s(64) - 0.45, "stamp"), (T25_KNOCK, "knock"), (T25_OPEN, "creak"), (T25_FLOOD, "slide_down"), (T25_FLOOD + 0.2, "flap"),
             (T25_FLOOD + 0.9, "thud")], music=[(B25.e(66) + 0.2, "tag_outro")], note="태그: 제4조 문짝, 반품 종이 사태, 퇴근"),
]
