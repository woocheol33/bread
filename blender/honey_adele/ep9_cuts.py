"""9화(테스트): 두발 시트콤 연기 검증 — 허니/아델/래리 걷기 + 포즈 라이브러리 전부.
렌더 예) python engine.py -- ep=9 cuts=c02 test=1 tframes=1.0,2.3,3.6 pct=20 samples=6 fur=0
세트는 3면 거실, 카메라는 '관객석'(-Y)에서 +Y 를 본다. 캐릭터는 3/4 로 카메라 쪽으로 치팅.
"""
import math
from engine import Cut, Cam, ease, lin, lerp, vlerp, face_dir, hop
import honey_biped as HB
R = math.radians
BIPED = True
NEED_LARRY = True
TITLE = "biped test"; TITLE_KO = "두발 테스트"

H_MARK = (0.32, 0.35)            # 허니 서는 자리 (화면 오른쪽)
A_MARK = (-0.32, 0.3)            # 아델 서는 자리 (화면 왼쪽)
H_FACE = face_dir(-0.55, -1.0)   # 허니: 아델 쪽 + 카메라 쪽 3/4
A_FACE = face_dir(0.55, -1.0)
DOOR_OUT = (-2.85, 0.55)
DOOR_IN = (-2.2, 0.5)
H_HEAD = (H_MARK[0], H_MARK[1], 0.5)   # 시선/가리키기 목표 (머리 높이)
A_HEAD = (A_MARK[0], A_MARK[1], 0.52)

MASTER = Cam((0.0, -1.55, 0.55), (0.0, 0.35, 0.42), 30)               # 2인 마스터 (관객석 정면)
def WIDE_PAN(x0, x1, t0, t1, back=1.45, lens=30):
    """등장 팬: 낮은 마스터가 문(x0)에서 무대 중앙(x1)으로 따라간다. back: 카메라 y(-), lens: 화각."""
    def cam(S, t):
        x = lerp(x0, x1, ease(lin(t, t0, t1)))
        return Cam((x + 0.2, -back, 0.55 + 0.05 * (back - 1.45)), (x, 0.55, 0.47), lens)
    return cam
MED_H = Cam((H_MARK[0] - 0.35, -0.85, 0.5), (H_MARK[0], H_MARK[1], 0.38), 38)
MED_A = Cam((A_MARK[0] + 0.35, -0.85, 0.5), (A_MARK[0], A_MARK[1], 0.36), 38)
OTS_A = Cam((-0.62, -0.62, 0.66), (0.12, 0.35, 0.36), 30)   # 아델 어깨 너머(관객석 쪽) → 허니
COUCH = Cam((-0.95, -0.75, 0.95), (-1.0, 1.55, 0.55), 30)


def stand(S):
    S.place(S.honey, H_MARK[0], H_MARK[1], H_FACE)
    S.place(S.adele, A_MARK[0], A_MARK[1], A_FACE)


# ---------------------------------------------------------------- c01 등장 (문 열고 박수)
def p01(S, t):
    door = S.rig_set["door_pivot"]
    door.rotation_euler.z = R(85) * ease(lin(t, 0.2, 0.8)) * (1 - ease(lin(t, 3.6, 4.2)))
    h = S.honey
    HB.walk(S, h, DOOR_OUT, H_MARK, 0.5, 3.6, t, turn_to=H_FACE)
    if t > 3.7:
        HB.hands_on_hips(h, HB.env(t, 3.8, None))
        HB.look_at(h, MASTER.loc, HB.env(t, 3.8, None) * 0.6)
    S.expr(h, "smug" if t > 3.8 else "neutral")
    a = S.adele
    HB.adele_walk(S, a, (1.6, 0.7), A_MARK, 1.2, 4.0, t, turn_to=A_FACE)
    if t > 4.0:
        HB.adele_pose_wave(a, "l", t, HB.env(t, 4.1, None))
        S.expr(a, "wide")


# ---------------------------------------------------------------- c02 허니 포즈 모음 (미디엄 싱글)
def p02(S, t):
    stand(S)
    h = S.honey
    HB.look_at(h, A_HEAD, 0.8)
    HB.arms_crossed(h, HB.env(t, 0.2, 1.5))
    HB.hands_on_hips(h, HB.env(t, 1.5, 2.8))
    HB.shrug(h, HB.env(t, 2.8, 4.1))
    HB.point(h, "l", A_HEAD, HB.env(t, 4.1, 5.4))
    HB.facepalm(h, "r", HB.env(t, 5.4, 6.7))
    HB.wave(h, "r", t, HB.env(t, 6.7, 8.0))
    S.expr(h, "deadpan" if t < 1.5 else "angry" if t < 2.8 else "smug" if t < 4.1 else "angry" if t < 5.4
           else "sleepy" if t < 6.7 else "wide")


# ---------------------------------------------------------------- c03 아델 포즈 모음
def p03(S, t):
    stand(S)
    a = S.adele
    HB.look_at(a, H_HEAD, 0.8)
    HB.adele_pose_hands_on_hips(a, HB.env(t, 0.2, 1.5))
    HB.adele_pose_point(a, "r", H_HEAD, HB.env(t, 1.5, 2.8))
    HB.adele_pose_shrug(a, HB.env(t, 2.8, 4.1))
    HB.adele_pose_flail(a, t, HB.env(t, 4.1, 5.4))
    HB.adele_pose_arms_crossed(a, HB.env(t, 5.4, 6.7))
    HB.adele_pose_wave(a, "r", t, HB.env(t, 6.7, 8.0))
    S.expr(a, "angry" if t < 1.5 else "smug" if t < 2.8 else "deadpan" if t < 4.1 else "shock" if t < 5.4
           else "deadpan" if t < 6.7 else "wide")


# ---------------------------------------------------------------- c04 소파에 앉기
def p04(S, t):
    h, a = S.honey, S.adele
    hx, hy, hz = S.AN["couch_seat_left"]
    ax, ay, az = S.AN["couch_seat_right"]
    HS = (hx + 0.12, hy - 0.1)       # 앉을 자리 (방석 앞쪽)
    AS = (ax - 0.15, ay - 0.12)
    LANE = 1.22                      # 커피테이블(y 0.47~1.03)과 소파(앞 y≈1.42) 사이 통로
    if t < 2.3:   # 테이블 오른쪽으로 돌아 통로를 따라 자기 자리 앞까지
        HB.walk_path(S, h, [H_MARK, (-0.2, LANE), (HS[0], LANE)], [0.0, 0.9, 2.3], t, turn_to=R(0))
    else:         # 뒤로 폴짝 올라앉기
        HB.sit_at(S, h, HS[0], lerp(LANE, HS[1], ease(lin(t, 2.3, 2.9))), hz - 0.03, R(18), amt=lin(t, 2.3, 2.9))
        HB.arms_crossed(h, HB.env(t, 3.2, None))
        HB.look_at(h, (AS[0], AS[1], 0.85), HB.env(t, 3.4, None))
        S.expr(h, "deadpan")
    if t < 2.6:
        HB.walk_path(S, a, [A_MARK, (-0.3, LANE - 0.04), (AS[0], LANE)], [0.6, 1.6, 2.6], t, turn_to=R(0))
    else:
        HB.adele_sit_at(S, a, AS[0], lerp(LANE, AS[1], ease(lin(t, 2.6, 3.2))), az - 0.03, R(-18), amt=lin(t, 2.6, 3.2))
        HB.adele_pose_point(a, "l", (HS[0], HS[1], 0.8), HB.env(t, 3.8, None))
        S.expr(a, "smug")


# ---------------------------------------------------------------- c05 래리 등장 (두발) — 허니 '덤벼', 아델 허둥
def p05(S, t):
    door = S.rig_set["door_pivot"]
    door.rotation_euler.z = R(85) * ease(lin(t, 0.0, 0.5))
    L = S.larry
    HB.larry_walk_upright(S, L, DOOR_OUT, (-1.25, 0.4), 0.3, 3.0, t, turn_to=face_dir(1.0, -0.5))
    stand(S)
    h, a = S.honey, S.adele
    HB.look_at(h, (-1.25, 0.4, 0.45), HB.env(t, 0.6, None))
    HB.rear_up(h, HB.env(t, 2.6, None))
    S.expr(h, "angry" if t > 2.6 else "deadpan")
    HB.look_at(a, (-1.25, 0.4, 0.45), HB.env(t, 0.5, None))
    HB.adele_pose_flail(a, t, HB.env(t, 2.0, None))
    S.expr(a, "shock" if t > 2.0 else "neutral")


# ---------------------------------------------------------------- c06 땅파기 (아델 어깨 너머)
def p06(S, t):
    stand(S)
    h, a = S.honey, S.adele
    HB.lean(h, HB.env(t, 0.3, 1.2), 20)
    HB.dig(h, HB.env(t, 1.0, 4.4, fade=0.4), t)
    S.expr(h, "angry")
    HB.adele_pose_hands_on_hips(a, HB.env(t, 0.5, None))
    S.expr(a, "deadpan")


# ---------------------------------------------------------------- c07 꿀단지 + 더블테이크 + 카메라 보고 얼음
def p07(S, t):
    stand(S)
    h, a = S.honey, S.adele
    jar = S.prop("honey_jar")
    k = HB.env(t, 0.1, None)
    HB.reach(h, "r", (0.1, -0.17, 0.12), pole=(1.0, 0.5, -0.8), amt=k)
    HB.hold(h, "r", jar, loc=(0, -0.03, -0.01), rot=(R(90), 0, 0))
    # 더블테이크: 아델 봤다가 → 딴 데 → 홱 다시
    look = A_HEAD if t < 1.0 or 1.4 < t < 2.6 else (1.5, 0.3, 0.5)
    HB.look_at(h, look, 1.0)
    # 얼음 + 카메라 보기
    HB.look_at(h, MASTER.loc, HB.env(t, 2.6, None, fade=0.12))
    HB.look_at(a, MASTER.loc, HB.env(t, 2.75, None, fade=0.12))
    HB.adele_pose_arms_crossed(a, HB.env(t, 0.3, 2.6))
    S.expr(h, "wide" if 1.4 < t < 2.6 else "deadpan")
    S.expr(a, "wide" if t > 2.75 else "angry")


CUTS = [
    Cut("c01", 5.5, p01, WIDE_PAN(-1.75, -0.05, 0.9, 3.9), cues=[(0.6, "applause", 2.6)], sfx=[(0.2, "creak")]),
    Cut("c02", 8.0, p02, MED_H, cues=[(1.6, "chuckle", 1.0), (6.0, "laugh", 1.5)]),
    Cut("c03", 8.0, p03, MED_A, cues=[(4.4, "big_laugh", 2.0)]),
    Cut("c04", 5.5, p04, COUCH, cues=[(4.2, "laugh", 1.2)]),
    Cut("c05", 5.0, p05, WIDE_PAN(-1.6, -0.5, 0.6, 3.2, back=2.2, lens=27), cues=[(0.4, "ooh", 1.5)], sfx=[(0.0, "creak")]),
    Cut("c06", 4.5, p06, OTS_A),
    Cut("c07", 4.0, p07, MASTER, cues=[(3.0, "big_laugh", 2.0)]),
]
