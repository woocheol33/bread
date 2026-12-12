"""5화 — The One With the Pebble (조약돌 고백). 컷 정의 (engine.py 가 렌더).

컷 id 는 대본 컷 번호를 그대로 쓴다: c01~c03 콜드오픈 → (대본 컷 4 = 타이틀 카드, TITLE_AFTER="c03")
→ 1막 c05~c12 (이 파일) → 2막 이후 c13~c25 는 ep5_part2.py (CUTS 리스트) 에서 붙는다.

세트/소품/캐릭터는 setup(S) → ep5_assets.build_all(S) 가 만든다. 런타임 도우미는 ep5_assets 에 있다:
    import ep5_assets as X
    X.apt_base(S, nest_hole=False, dig_hole=0..1, window=0..1)  ★ 아파트 컷은 pose 첫 줄에서 호출 (창문/방석/구멍 리셋)
    X.laptop(S, fog=0..1, mark=0..1, loc=None, turn=0, glow=1)    노트북(스탠드 모드) 표시
    X.webcam_overlay(S, cam)                                      라이브캠 UI 를 카메라 앞에 붙이고 cam 반환
    X.dorothy_face(S, t, cut, expr, clock, dirt=0..1)            도로시 표정/깜빡임/립싱크/흙 (엔진이 자동 처리 안 함!)
    X.dust(S, "a"|"b"|"c", center, t, t0, dur, spread, rise)      흙먼지 터짐
    X.dryer(S, door=0..1, spin=rad) / X.washer(S, door=0..1)      빨래방 건조기 문·드럼 / 세탁기 문
    X.laundry_hole(S, amt) / X.zoo_hole(S, amt)                   0 멀쩡 → 1 불룩 → 2 쩍 갈라져 구멍

S.extra 내용 (모두 setup 에서 1번 생성)
  ── 아파트 추가물 (세트 좌표 그대로)
  laptop           노트북 루트 (S._props 등록: 매 프레임 자동 숨김 → X.laptop() 으로 표시). 화면 앞=-Y.
                   기본 자리 X.LAPTOP=(-0.80,0.53) 커피 테이블 앞 가장자리, z=0.44. laptop_lid / laptop_fog / laptop_mark / laptop_glow
  nest             조약돌 둥지(바닥, X.NEST=(-0.34,0.24)) — S.show(S.extra["nest"], (x,y,0))
  nest_hole        둥지 밑 마루 구멍 dict(pieces,pit,..) — X.apt_base(nest_hole=True) 로 열림 (러그도 같이 뚫림)
  dig_hole         컷 12 허니가 파는 구멍 (X.DIG=(0.45,0.35)) — X.apt_base(dig_hole=0..1)
  collection       아델의 조약돌 컬렉션 더미 (루트=바닥 중심), falling_pebbles [12개], backpack, honey_jar
  couch_cush_r/_l  소파 방석 실물(세트 오브젝트, 부모=couch_root 로컬좌표). 움직였으면 X.apt_base 가 원위치.
                   ★ 컷 21 "쿠션 펑": S.extra["couch_cush_r"].location.z += ... (오른쪽 방석 x=-0.59 세계)
  trash_bag, meatball(먹은 면 로컬 +X), wanted(수배 전단, 앞=-Y), menu_map(앞=지도 -Y / 뒤=미로 +Y),
  rent_sign(원점=젓가락 끝), tiny_pebble(깨알 돌 6mm 반짝), dorothy_pebble(반질반질), round_pebble,
  angular_pebble, used_pebble, sock, metrocard, keeper_hand(사육사 손: 원점=손목, 손가락 -Y),
  dust_a / dust_b / dust_c (흙먼지)       ← 전부 S._props 등록 (자동 숨김, S.show 로 표시)
  ── 도로시 (턱끈펭귄) : S.extra["dorothy"] — build_adele 리그(root, body, head, beak_low, flip_l/r, eyes...).
     S.rigs 에 들어 있어 매 프레임 자동으로 무대 밖 리셋됨 → 나오는 컷마다 S.place(S.extra["dorothy"], x, y, turn).
     표정·깜빡임·입은 엔진이 자동으로 안 해 준다 → pose 끝에서 X.dorothy_face(S, t, cut, expr, CLOCK, dirt=1.0)
     (CLOCK 은 이 파일의 CLOCK, cut 은 해당 Cut 객체). 흙투성이(컷 25)는 dirt=1.
  ── 동물원 펭귄사 (라이브캠 인서트) : 원점 X.ZOO=(80,0). 조약돌 바닥 z=0, 인공 바위 벽 y≈81.45, 물가 x<79.
     zoo_hole (구멍 루트, 세계 (80,0.35,0)) + X.zoo_hole(S, amt). 허니 등장 자리 = (80.0, 0.35).
     도로시 자리 예: (80.25, 0.45). 카메라:
        웹캠 와이드  Cam((80.2,-1.15,1.25),(80.15,0.45,0.2),30)  ← X.webcam_overlay(S, cam) 로 UI 붙이기
        웹캠 미디엄  Cam((80.15,-0.75,0.75),(80.1,0.4,0.25),32)
  ── 빨래방 : 원점 X.LAUN=(40,0). 바닥 z=0 (체커 타일), 기계 앞면 y=40.98→ 세계 y=0.98.
     dryer_hero dict(body,drum,hinge,glass,door_z=0.44,cx=0,front_y=0.98,door_r=0.22) 세계 문 중심 (40.0, 0.98, 0.44)
     washer_hero  문 중심 (41.25, 0.98, 0.5) — 아델 볼 붙이는 유리문. laun_chair 주황 의자 (40.0,0.35) 좌판 z=0.445
     laun_hole dict(center=(41.0,0.55,0), shards) — 허니 등장 타일 구멍 (세탁기 앞) + X.laundry_hole(S, amt)
     카메라:  와이드 Cam((40.35,-1.9,0.85),(40.45,0.7,0.5),26)
              의자 아델 미디엄 Cam((40.25,-0.55,0.72),(40.0,0.5,0.62),35)
              건조기 문 매크로 Cam((40.0,0.55,0.45),(40.0,1.0,0.44),50)
조명: 엔진 light="day"/"night" 는 아파트용. 동물원·빨래방은 지붕/벽으로 막혀 있고 자체 면광이 있어 어느 모드든 됨
(빨래방은 light="day" 권장).
"""
import math
import random
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, waddle, trot, hop, wobble, LineClock, mouth

R = math.radians
EP = 5
TITLE = "The One With the Pebble"
TITLE_KO = "5화 · 조약돌 고백"
LINES = "/home/user/dejalal/build/ep5/lines.json"
NEED_LARRY = True
BIPED = True
TITLE_AFTER = "c03"
CLOCK = LineClock(EP, LINES)


def setup(S):
    import ep5_assets as X
    X.build_all(S)


def _X():
    import ep5_assets as X
    return X


# ---------------------------------------------------------------- 공통 자리
TABLE_Z = 0.43
LAP = (-0.80, 0.53)                  # 노트북 (ep5_assets.LAPTOP)
ADELE_LAP = (-0.70, 0.30)            # 노트북 앞 아델 (테이블 앞, 화면 오른쪽 부분을 봄 = +Y)
NEST = (-0.42, 0.26)                 # 둥지 중심 (ep5_assets.NEST)
CROWN = (-0.53, 0.29)                # 둥지 왼쪽 가장자리: 허니 정수리 솟는 자리 (= 구멍 ep5_assets.NEST_HOLE)
FACE_SCREEN = math.pi                # 아델이 +Y(화면)를 봄


def honey_pitch(S, x, y, z, turn=0.0, pitch=0.0):
    """허니 루트 배치 + 몸 전체 앞뒤 기울기(머리 들기 = 음수)."""
    S.place(S.honey, x, y, turn, z)
    S.honey.root.rotation_euler = (pitch, 0, turn)


def flip(rig, side, up=0.0, fwd=0.0, out=0.0):
    """아델 날개: up=바깥으로 들기(도), fwd=앞(-Y)으로 내밀기(도), out=비틀기."""
    f = rig.flip_l if side == "l" else rig.flip_r
    # flip_r 은 거울(스케일 -1) 리그라 y/z 회전 부호가 반대다 (engine.waddle 도 l=-35 / r=+35).
    # 부호를 맞추지 않으면 오른 날개가 'up' 에 배 앞으로 접혀 들어간다.
    s = 1.0 if side == "l" else -1.0
    f.rotation_euler = (R(fwd), s * R(up), s * R(out))



import honey_biped as HB
BIPED = True


def AF(a, side, up=0.0, fwd=0.0, twist=None, amt=1.0):
    """아델 날개 (새 API: up=옆으로 들기, fwd + = 앞으로)."""
    HB.adele_flip(a, side, up, fwd, twist=twist, amt=amt)


def head_pt(S, rig, fwd=0.09, up=0.0):
    """머리(허니 head / 아델 head) 앞쪽 점의 세계 좌표 (입/부리 근처)."""
    S.bpy.context.view_layer.update()
    return HB.world_matrix(rig.head) @ S.V((0, -fwd, up))


# ================================================================ 콜드 오픈 (밤)
CAM_C01A = lambda t: Cam(vlerp((-1.62, -0.06, 0.58), (-1.45, 0.06, 0.57), ease(lin(t, 0, 4.4))), (-0.72, 0.36, 0.50), 28)
def cam_pov(z=0.6, x=-0.80, lens=20, tx=None, tz=0.46):
    """노트북 웹캠 시점 (화면 바로 앞에서 아델 쪽 -Y 를 봄). 배경 = 카메라 전용 4번째 벽."""
    return Cam((x, 0.5, z), (tx if tx is not None else x + 0.01, -0.2, tz), lens)


def c01_pose(S, t):
    X = _X()
    X.apt_base(S)
    S.show(S.extra["nest"], (NEST[0], NEST[1], 0.0))
    a = S.adele
    # 0~2.0 굳음 + 김 서림 / 2.0 깜짝 / 2.3~3.5 배로 박박 / 3.6 물러남 → 배 자국
    fog = 0.25 * ease(lin(t, 0.3, 0.9)) + 0.45 * ease(lin(t, 1.0, 1.6)) + 0.35 * ease(lin(t, 1.7, 2.0))
    fog *= 1 - ease(lin(t, 2.4, 3.3))
    mark = ease(lin(t, 2.6, 3.4))
    X.laptop(S, fog=fog, mark=mark)
    pressed = 1 - ease(lin(t, 1.95, 2.15))          # 부리 바짝
    back_off = ease(lin(t, 3.5, 3.9))
    y = ADELE_LAP[1] + 0.04 * pressed - 0.09 * back_off
    x = ADELE_LAP[0]
    if 2.2 < t < 3.5:   # 배 문지르기: 까치발 + 좌우로 (발은 제자리 걸음)
        ph = (t - 2.2) * 2 * math.pi * 3.2
        x += 0.035 * math.sin(ph)
        y += 0.05 * ease(lin(t, 2.2, 2.35))
        S.place(a, x, y, FACE_SCREEN)
        HB.adele_step(S, a, ph, 0.6, flips=False)
        S.adele_body(roll=R(9) * math.sin(ph), lift=0.09 * ease(lin(t, 2.2, 2.35)) * (1 - ease(lin(t, 3.3, 3.5))),
                     tilt=R(4))
        AF(a, "l", 70 + 15 * math.sin(ph * 2), 20)
        AF(a, "r", 70 - 15 * math.sin(ph * 2), 20)
        S.expr(a, {"shock": 0.7, "angry": 0.3})
        a.head.rotation_euler = (R(-25), 0, 0)
        return
    S.place(a, x, y, FACE_SCREEN)
    S.adele_body(tilt=R(7) * pressed)
    if t < 2.0:
        S.expr(a, {"wide": 0.6, "sleepy": 0.3})
        AF(a, "l", 8)
        AF(a, "r", 8)
    elif t < 2.25:
        k = back(lin(t, 1.95, 2.15))
        S.expr(a, {"shock": 1.0})
        AF(a, "l", 8 + 70 * k, 10 * k)
        AF(a, "r", 8 + 70 * k, 10 * k)
        a.head.rotation_euler = (R(-6) * k, 0, 0)
    else:
        # 물러나서 배 자국 확인 → 다시 넋 나감 (두 날개 모아 가슴 앞)
        S.expr(a, {"wide": 0.5, "sleepy": 0.5} if t > 4.3 else {"shock": 0.5})
        k = ease(lin(t, 4.3, 4.8))
        AF(a, "l", lerp(12, 35, k), lerp(0, 45, k))
        AF(a, "r", lerp(12, 35, k), lerp(0, 45, k))
        a.head.rotation_euler = (0, R(8) * ease(lin(t, 4.4, 5.0)), 0)


def c01_cam(S, t):
    if t < 4.3:
        return CAM_C01A(t)
    return cam_pov(0.6, -0.70, 20, tz=0.5)


def c02_pose(S, t):
    X = _X()
    X.apt_base(S, nest_hole=True)
    S.show(S.extra["nest"], (NEST[0], NEST[1], 0.0))
    X.laptop(S, mark=1.0)
    X.fill(S, (0.05, 0.0, 0.45), (CROWN[0], CROWN[1], 0.22), 14.0, (0.7, 0.8, 1.0), 0.4)
    a, h = S.adele, S.honey
    S.place(a, ADELE_LAP[0], ADELE_LAP[1], FACE_SCREEN)
    S.expr(a, {"wide": 0.5, "sleepy": 0.5})
    # 허니(두발, 선 채로 구멍 속): 정수리가 돌처럼 솟음 (0.3~1.4), 눈 뜨고(4.6) 조금 더 올라와 말함
    rise = ease(lin(t, 0.3, 1.4))
    up2 = ease(lin(t, 4.7, 5.6))
    emerge = 0.17 * rise + 0.06 * up2
    S.place(h, CROWN[0], CROWN[1] + 0.01, face_dir(0.75, -0.55), -0.62 + emerge)
    HB.arms_rest(h)
    HB.head(h, up=-8 + 8 * up2)
    S.expr(h, {"deadpan": 1.0} if t > 4.6 else {"sleepy": 1.0})
    h._force_blink = 1.0 if t < 4.6 else None
    # 아델: 화면에서 눈 안 떼고 왼쪽 날개(세계 +X = 허니 쪽)로 정수리 토닥토닥 (1.9~4.4)
    pat = ease(lin(t, 1.6, 1.9)) * (1 - ease(lin(t, 4.4, 4.7)))
    tap = abs(math.sin((t - 1.9) * 2 * math.pi * 1.6)) if 1.9 < t < 4.4 else 0.0
    AF(a, "l", lerp(10, 40, pat) - 12 * tap * pat, lerp(0, -10, pat))
    AF(a, "r", 10)
    S.adele_body(roll=R(-17) * pat, lift=-0.02 * tap * pat)


CAM_C02 = Cam((0.3, 0.02, 0.4), (-0.6, 0.36, 0.42), 30)


def c03_pose(S, t):
    X = _X()
    X.apt_base(S, nest_hole=True)
    S.show(S.extra["nest"], (NEST[0], NEST[1], 0.0))
    X.laptop(S, mark=1.0)
    a, h = S.adele, S.honey
    S.place(a, ADELE_LAP[0], ADELE_LAP[1] - 0.06, FACE_SCREEN)
    S.expr(a, {"wide": 0.5, "sleepy": 0.5})
    AF(a, "l", 10)
    AF(a, "r", 10)
    X.fill(S, (-0.45, 0.45, 0.62), (-0.49, 0.1, 0.4), 10.0, (0.65, 0.78, 1.0), 0.4)
    # 허니: (둥지에서 나와) 화면 밖 오른쪽(세계 +X)에서 두 발로 걸어 들어와 아델 어깨 너머로 화면을 봄
    H_OTS = (-0.50, 0.03)
    HB.walk(S, h, (-0.05, 0.12), H_OTS, 0.0, 1.2, t, rate=2.2, turn_to=FACE_SCREEN + R(12))
    lean_k = ease(lin(t, 1.2, 1.6))
    HB.lean(h, lean_k, 16)
    HB.hands_on_hips(h, ease(lin(t, 1.3, 1.7)) * 0.0)
    HB.arms_crossed(h, ease(lin(t, 2.6, 3.1)))
    S.expr(h, {"deadpan": 1.0})
    # --- 아델 갸웃 (도로시 따라) 5.5~
    tilt = back(lin(t, 5.45, 5.75)) * (1 - ease(lin(t, 8.3, 8.6)))
    a.head.rotation_euler = (0, R(-24) * tilt, 0)
    S.adele_body(roll=R(-4) * tilt)
    if t > 5.4:
        S.expr(a, {"wide": 0.4, "sleepy": 0.3, "smug": 0.3})
    # 허니: 아델 갸웃에 천천히 고개 돌려 아델을 봄 (6.8~) — 테이크
    if t > 6.8:
        HB.look_at(h, head_pt(S, a, 0.0, 0.03), ease(lin(t, 6.8, 7.6)))
    # --- 인서트 (3.5~5.3): 동물원 도로시
    d = S.extra["dorothy"]
    S.place(d, 80.22, 0.42, R(-8))
    dtilt = back(lin(t, 4.1, 4.4)) * (1 - ease(lin(t, 5.6, 5.9)))
    d.head.rotation_euler = (0, R(-24) * dtilt, 0)
    d.body.rotation_euler = (0, R(-4) * dtilt, 0)
    X.dorothy_face(S, t, None, {"neutral": 1.0})
    X.zoo_hole(S, 0.0)


def c03_cam(S, t):
    X = _X()
    if 3.5 <= t < 5.3:
        return X.webcam_overlay(S, Cam((80.18, -0.45, 0.66), (80.21, 0.42, 0.45), 40))
    return cam_pov(0.6, -0.64, 18, tx=-0.63, tz=0.42)


# ================================================================ 1막 — 완벽한 돌 (낮)
# 무대: 허니는 소파 오른쪽 자리에 사람처럼 앉아 꿀단지를 핥는다. 아델은 커피 테이블 오른쪽 끝 바닥에 서서
# 테이블 위 조약돌 더미를 감정한다. 래리는 화면 오른쪽(테이블 오른쪽 앞)에 두 발로 선다.
SPOT_A = (-0.31, 1.10)               # 아델 작업 자리 (테이블 오른쪽 끝 옆 바닥)
A_FRONT = face_dir(-0.45, -1.0)      # 아델: 카메라 쪽 3/4 (더미/허니 쪽으로 살짝)
PILE = (-0.63, 0.93)                 # 테이블 위 조약돌 더미 (오른쪽 뒤)
H_SEAT = (-0.68, 1.60)               # 소파 오른쪽 방석 앞쪽 (허니 엉덩이)
H_SEAT_Z = 0.47
H_TURN = R(28)                       # 소파의 허니: 정면에서 아델/래리(화면 오른쪽) 쪽으로 살짝
LARRY_SPOT = (0.07, 0.80)            # 래리 서는 자리
COUCH_Z = 0.47
HONEY_HEAD = (-0.66, 1.56, 0.93)     # (근사) 앉은 허니 머리
LARRY_FLOOR = LARRY_SPOT
ADELE_TBL = SPOT_A


def couch_honey(S, t, jar=True, lick=0.0, look=None, look_amt=1.0, paw_up=None):
    """허니: 소파 오른쪽에 앉음. 오른손에 꿀단지, lick=왼손 발톱 핥기(0..1). paw_up=왼손 입가에 고정(0..1, 핥기 정지).
    look: 세계 좌표를 보면 그쪽으로 고개."""
    h = S.honey
    HB.sit_at(S, h, H_SEAT[0], H_SEAT[1], H_SEAT_Z, H_TURN)
    if jar:
        HB.reach(h, "r", (0.08, -0.16, 0.10), pole=(1.0, 0.5, -0.8))
        HB.hold(h, "r", S.extra["honey_jar"], loc=(0, -0.03, -0.01), rot=(R(90), 0, 0))
    k = max(lick, paw_up or 0.0)
    if k > 0:
        bob = 0.0 if paw_up else 0.025 * math.sin(t * 2 * math.pi * 1.3)
        HB.reach(h, "l", (-0.03, -0.15, 0.31 + bob), pole=(1.0, 0.3, -1.0), amt=k)
    if lick > 0 and not paw_up:
        S.talk_override(h, lick * (0.25 + 0.25 * abs(math.sin(t * 2 * math.pi * 1.3))))
    if look is not None:
        HB.look_at(h, look, look_amt)
    S.expr(h, {"deadpan": 1.0})
    # 소파 허니 얼굴 보조광 (검은 털이라 얼굴이 뭉개짐) — 앞 왼쪽 위에서 따뜻하게
    _X().fill(S, (H_SEAT[0] + 0.30, H_SEAT[1] - 0.85, 1.15), HONEY_HEAD, 14.0, (1.0, 0.92, 0.82), 0.7)
    return h


def table_scene(S, t):
    X = _X()
    X.apt_base(S)
    S.show(S.extra["collection"], (PILE[0], PILE[1], TABLE_Z + 0.004), scale=1.0)


def adele_tbl(S, x=None, y=None, turn=A_FRONT):
    S.place(S.adele, x if x is not None else SPOT_A[0], y if y is not None else SPOT_A[1], turn)


WIDE_TBL = Cam((-0.40, -0.80, 0.88), (-0.48, 1.25, 0.52), 30)       # 1막 마스터 (관객석 정면)
TWO_TBL = Cam((-1.02, 0.00, 0.82), (-0.37, 1.36, 0.60), 29)        # 왼쪽 앞에서: 아델(옆얼굴)↔허니
CAM_C08 = Cam((-0.02, -0.62, 0.80), (-0.12, 1.02, 0.52), 30)        # 아델-래리 (허니 뒤)


def c05_pose(S, t):
    X = _X()
    X.apt_base(S)
    a = S.adele
    H_LOOK = (HONEY_HEAD[0], HONEY_HEAD[1], HONEY_HEAD[2])
    # 아델: 0~1.2 더미 쪽으로 서서 배낭 쏟기 → 카메라 쪽 / 6.9 허니 쪽으로 홱 + 세 걸음
    if t < 6.9:
        turn = lerp(face_dir(-1.0, -0.2), A_FRONT, ease(lin(t, 1.2, 1.5)))
        adele_tbl(S, turn=turn)
    else:
        # 홱 돌아서 (6.9~7.15) 제자리에서 발 구르며 따짐
        adele_tbl(S, turn=lerp(A_FRONT, face_dir(-1.0, 0.4), back(lin(t, 6.9, 7.15))))
        if 7.2 < t < 7.8 or 8.55 < t < 8.9 or 9.55 < t < 9.9:
            HB.adele_step(S, a, t * 2 * math.pi * 3.0, 0.8, flips=False)
    couch_honey(S, t, lick=1.0 if t < 5.2 or t > 7.2 else 0.0,
                look=(SPOT_A[0], SPOT_A[1], 0.5) if t > 7.0 else None, look_amt=ease(lin(t, 7.0, 7.4)) * 0.7)
    if 5.2 <= t < 7.2:
        S.expr(S.honey, {"sleepy": 0.7, "deadpan": 0.3})
    # --- 배낭 와르르 (0~1.1)
    bp = S.extra["backpack"]
    tip = back(lin(t, 0.15, 0.45))
    hold = (PILE[0] + 0.06, PILE[1] + 0.03, TABLE_Z + 0.30)
    if t < 1.3:
        S.show(bp, hold, (R(180) * tip, 0, R(30)))
        AF(a, "l", 70, 75)
        AF(a, "r", 70, 75)
        S.adele_body(tilt=R(12))
        S.expr(a, {"wide": 0.6, "smug": 0.4})
    else:   # 배낭 휙 던져 둠 (테이블 왼쪽)
        S.show(bp, (-1.42, 0.62, TABLE_Z + 0.02), (R(-90), 0, R(70)))
    rnd = random.Random(3)
    for i, p_ in enumerate(S.extra["falling_pebbles"]):
        t0 = 0.4 + i * 0.05
        x = lin(t, t0, t0 + 0.3)
        tx = PILE[0] + rnd.uniform(-0.12, 0.12)
        ty = PILE[1] + rnd.uniform(-0.1, 0.1)
        if t < t0:
            continue
        z = lerp(hold[2] - 0.05, TABLE_Z + 0.015, x * x)
        S.show(p_, (lerp(hold[0], tx, x), lerp(hold[1] + 0.05, ty, x), z), (x * 4 + i, x * 3, i))
    g = ease(lin(t, 0.45, 1.05))
    if g > 0:
        S.show(S.extra["collection"], (PILE[0], PILE[1], TABLE_Z + 0.004), scale=(1.0, 1.0, max(0.05, g)))
    # --- 대사 연기
    if 1.3 <= t < 3.1:      # 고백법은 딱 하나야 — 날개 하나 '검지'처럼 세움
        k = back(lin(t, 1.35, 1.6))
        AF(a, "r", lerp(15, 150, k), 15)
        AF(a, "l", 15)
        S.expr(a, {"smug": 0.7, "angry": 0.3})
        a.head.rotation_euler = (R(-8), 0, R(-10))
    elif 3.1 <= t < 5.3:    # 완벽한 돌을 바치는 거! — 두 날개 활짝, 몸 젖힘
        k = back(lin(t, 3.2, 3.45))
        AF(a, "l", lerp(15, 125, k), 20 * k)
        AF(a, "r", lerp(15, 125, k), 20 * k)
        S.adele_body(tilt=R(-10) * k, lift=hop(t, 3.2, 0.3, 0.05))
        S.expr(a, {"wide": 0.8, "smug": 0.2})
        a.head.rotation_euler = (R(-15) * k, 0, 0)
    elif 5.3 <= t < 6.9:    # 허니 말에 굳음 → 천천히 고개만 허니 쪽
        AF(a, "l", 125 - 105 * ease(lin(t, 6.0, 6.5)), 20)
        AF(a, "r", 125 - 105 * ease(lin(t, 6.0, 6.5)), 20)
        S.expr(a, {"shock": ease(lin(t, 6.2, 6.5))})
        HB.look_at(a, H_LOOK, ease(lin(t, 6.2, 6.7)) * 0.8)
    elif t >= 6.9:          # 홱 돌아 허니에게 폭발 (계단식 3단)
        step = 0 if t < 8.6 else (1 if t < 9.6 else 2)
        if step == 0:
            HB.adele_pose_point(a, "l", H_LOOK, ease(lin(t, 7.0, 7.2)))
        else:
            HB.adele_pose_flail(a, t, 0.6 + 0.4 * (step - 1), hz=4.5)
        S.adele_body(tilt=R(10), lift=hop(t, 8.6, 0.25, 0.04) + hop(t, 9.6, 0.25, 0.07))
        S.expr(a, {"angry": 1.0} if step < 2 else {"angry": 0.6, "wide": 0.4})
        HB.look_at(a, H_LOOK, 0.8)


def c05_cam(S, t):
    return WIDE_TBL if t < 6.9 else TWO_TBL


# ---- c06 돌 감정 3연타
TOSS = [  # (집기, 던짐, 받음, 돌 key)
    (0.1, 2.25, 2.7, "round_pebble"),
    (2.85, 5.3, 5.75, "angular_pebble"),
    (5.95, 6.45, 6.9, "used_pebble"),
]


def _flip_tip(S, side="r"):
    f = S.adele.flip_r if side == "r" else S.adele.flip_l
    S.bpy.context.view_layer.update()
    return f.matrix_world @ S.V((-0.016, 0.01, -0.15))


def c06_pose(S, t):
    table_scene(S, t)
    a, h = S.adele, S.honey
    A_TURN = face_dir(-0.6, -1.0)
    adele_tbl(S, turn=A_TURN)
    couch_honey(S, t, jar=True)
    mouth_pt = head_pt(S, h, 0.1, -0.02)
    S.expr(a, {"angry": 0.5, "deadpan": 0.5})
    AF(a, "l", 12)
    AF(a, "r", 12)
    chew = 0.0
    snap = 0.0
    look_pt = None
    for k, (t_pick, t_toss, t_catch, key) in enumerate(TOSS):
        ob = S.extra[key]
        if t_pick <= t < t_toss:
            # 눈앞에 들고 감정: 왼 날개 앞으로, 고개 갸웃, 실눈
            u = back(lin(t, t_pick, t_pick + 0.3))
            AF(a, "l", lerp(12, 35, u), lerp(0, 80, u))
            a.head.rotation_euler = (R(10) * u, R(-12) * u, R(-14) * u)
            S.expr(a, {"deadpan": 0.6, "angry": 0.4})
            S.show(ob, tuple(_flip_tip(S, "l")))
        elif t_toss <= t < t_catch:
            # 어깨 너머로 휙 — 날개 뒤로 젖힘 + 포물선 (허니 입으로)
            w = back(lin(t, t_toss, t_toss + 0.15))
            AF(a, "l", lerp(35, 120, w), lerp(80, -40, w))
            x = lin(t, t_toss, t_catch)
            p0 = S.V((a.root.location.x - 0.08, a.root.location.y + 0.05, 0.62))
            p = p0.lerp(mouth_pt, x)
            p.z += 0.30 * math.sin(math.pi * x)
            S.show(ob, tuple(p), (x * 9, x * 7, 0))
            snap = max(snap, ease(lin(t, t_catch - 0.3, t_catch - 0.05)))
            look_pt = p
        elif t >= t_catch:
            dt = t - t_catch
            if k < 2:
                if dt < 0.7:
                    chew = max(chew, 0.5 + 0.5 * abs(math.sin(dt * 2 * math.pi * 3.5)))
                snap = max(snap, 1 - ease(lin(dt, 0.0, 0.4)))
            else:
                # 세 번째: 받자마자 한 번 씹고 퉤 (0.45) → 바닥 데굴데굴
                if dt < 0.45:
                    chew = max(chew, 0.4 + 0.4 * abs(math.sin(dt * 2 * math.pi * 2.5)))
                    snap = max(snap, 1 - ease(lin(dt, 0.0, 0.3)))
                else:
                    if dt < 0.6:
                        chew = 1.0
                        snap = 0.4
                    f = S.V((-0.52, 1.33, 0.0))
                    g = S.V((-0.02, 1.34, 0.0))
                    if dt < 0.95:   # 퉤 → 낙하
                        x = lin(dt, 0.45, 0.95)
                        p = mouth_pt.lerp(f, x)
                        p.z = lerp(mouth_pt.z, 0.018, x * x) + 0.12 * math.sin(math.pi * x)
                        S.show(ob, tuple(p), (x * 8, 0, 0))
                    else:           # 데굴데굴
                        x = ease(lin(dt, 0.95, 2.2))
                        p = f.lerp(g, x)
                        p.z = 0.018 + hop(dt, 0.95, 0.25, 0.05)
                        S.show(ob, tuple(p), (0, x * 18, 0))
    # 허니: 안 보고 받음 — 고개만 휙 들어 입 벌림, 씹기
    HB.head(h, up=22 * snap, turn=-12 * snap)
    S.expr(h, {"deadpan": 1.0})
    if snap > 0.3:
        S.talk_override(h, 0.9 * snap)
    elif chew > 0:
        S.talk_override(h, 0.45 * chew)
    if t > 9.6:     # 중고는 안 먹어 — 카메라 쪽으로 한마디
        HB.look_at(h, CAM_C06.loc, ease(lin(t, 9.5, 9.8)) * 0.6)
    if t > 7.8:
        S.expr(a, {"deadpan": 0.7, "smug": 0.3})
        HB.adele_pose_arms_crossed(a, ease(lin(t, 7.8, 8.1)))


CAM_C06 = Cam((-0.30, -0.30, 0.82), (-0.47, 1.35, 0.64), 36)


# ---- c07 래리 창문 진입
WIN = (1.15, 2.57, 0.72)
L_C07 = (0.72, 1.70)


def c07_pose(S, t):
    X = _X()
    X.apt_base(S, window=ease(lin(t, 0.0, 0.55)))
    S.show(S.extra["collection"], (PILE[0], PILE[1], TABLE_Z + 0.004), scale=1.0)
    L = S.larry
    bag = S.extra["trash_bag"]
    # 래리: 비상계단(창밖) → 창턱 → 바닥 → 두 발로 일어나 봉투 끌며 종종걸음
    if t < 1.0:
        x = ease(lin(t, 0.35, 1.0))
        S.place(L, 1.12, lerp(3.05, 2.66, x), R(180), lerp(0.2, WIN[2], x) + hop(t, 0.35, 0.65, 0.12))
        S.L.larry_pose(L, 0.6)
    elif t < 1.75:
        x = lin(t, 1.3, 1.7)
        S.place(L, 1.12, lerp(2.66, 2.1, x), R(180), lerp(WIN[2], 0.0, x * x) + hop(t, 1.3, 0.4, 0.08))
        S.L.larry_pose(L, 0.6 if t < 1.3 else lerp(0.6, 1.0, x))
    elif t < 2.2:
        HB.larry_upright(S, L, 1.12, 2.1, lerp(R(180), face_dir(-1.0, -0.9), ease(lin(t, 1.8, 2.2))))
    else:
        HB.larry_walk_upright(S, L, (1.12, 2.1), L_C07, 2.2, 3.4, t, rate=4.5, turn_to=face_dir(-1.0, -0.55))
    S.L.larry_grab(L, "r", 1.0)
    # 쓰레기봉투: 창틀 넘어 끌려 들어와 쿵 → 래리 뒤를 따라 끌림
    if t < 1.5:
        pass
    elif t < 2.1:
        x = lin(t, 1.5, 2.1)
        p = S.V((1.18, 2.95, 0.55)).lerp(S.V((1.18, 2.2, 0.0)), x)
        p.z = lerp(0.62, 0.0, x * x) + 0.18 * math.sin(math.pi * x)
        S.show(bag, tuple(p), (R(-40) * (1 - x), 0, 0))
    else:
        lx, ly = L.root.location.x, L.root.location.y
        d = S.V((lx - 1.12, ly - 2.1, 0))
        back_dir = d.normalized() if d.length > 0.01 else S.V((-1, -1, 0)).normalized()
        bx, by = lx - back_dir.x * 0.3 + 0.1, ly - back_dir.y * 0.3
        S.show(bag, (bx, by, 0.0), (0, R(8) * math.sin(t * 9) if t < 3.4 else 0, face_dir(back_dir.x, back_dir.y)))
        L.arm_r.rotation_euler.x += R(35)   # 봉투 끄는 손: 뒤로
    if t > 3.4:
        # 정면을 보고 영업 미소 + 팔 벌림
        L.neck.rotation_euler.z = R(-15)
        if t > 5.2:
            L.arm_l.rotation_euler.y -= R(35) * ease(lin(t, 5.2, 5.5))
            L.arm_l.rotation_euler.x -= R(40) * ease(lin(t, 5.2, 5.5))
    # 아델/허니 리액션: 창 쪽으로 고개
    a = S.adele
    adele_tbl(S, turn=lerp(A_FRONT, face_dir(1, 0.3), ease(lin(t, 0.3, 0.7))))
    HB.look_at(a, (L.root.location.x, L.root.location.y, 0.45), 0.8)
    S.expr(a, {"angry": 0.4, "wide": 0.6} if t > 1.2 else {"neutral": 1.0})
    HB.adele_pose_hands_on_hips(a, ease(lin(t, 3.6, 4.0)))
    couch_honey(S, t, look=(L.root.location.x, L.root.location.y, 0.45), look_amt=ease(lin(t, 0.6, 1.2)) * 0.8)


CAM_C07 = Cam((0.05, 0.10, 0.75), (0.95, 2.2, 0.55), 28)


# ---- c08 미트볼 화강암
L_TURN = face_dir(-1.0, -0.75)


def larry_floor(S, t, turn=None, pose="upright"):
    L = S.larry
    HB.larry_upright(S, L, LARRY_SPOT[0], LARRY_SPOT[1], turn if turn is not None else L_TURN)
    if pose != "upright":
        S.L.larry_pose(L, pose)
    return L


def hand_world(S, side="r"):
    S.bpy.context.view_layer.update()
    return (S.larry.hand_r if side == "r" else S.larry.hand_l).matrix_world.translation.copy()


def c08_pose(S, t):
    table_scene(S, t)
    a = S.adele
    L = larry_floor(S, t)
    S.show(S.extra["trash_bag"], (LARRY_SPOT[0] + 0.28, LARRY_SPOT[1] + 0.14, 0), (0, 0, R(30)))
    adele_tbl(S, turn=face_dir(0.9, -0.6))
    couch_honey(S, t, lick=0.6)
    mb = S.extra["meatball"]
    # 0~0.9 봉투 뒤지기 → 꺼냄 / 0.9~2.0 엄지로 광내기 / 4.6~ 먹은 면 보여 주기
    dig = ease(lin(t, 0.0, 0.3)) * (1 - ease(lin(t, 0.7, 0.95)))
    L.neck.rotation_euler.x += R(25) * dig
    L.neck.rotation_euler.z = R(-40) * dig
    L.arm_r.rotation_euler.x += R(-30) * dig
    L.arm_r.rotation_euler.z += R(-35) * dig
    raise_ = back(lin(t, 0.95, 1.25))
    L.arm_r.rotation_euler.x += R(-45) * raise_
    S.L.larry_grab(L, "r", 0.85)
    if t > 0.9:
        p = hand_world(S, "r")
        spin = ease(lin(t, 4.9, 5.3))
        rub = math.sin(t * 2 * math.pi * 4) * (1.0 if 1.0 < t < 2.4 else 0.0)
        if 1.0 < t < 2.4:   # 왼손 엄지로 문지르기
            L.arm_l.rotation_euler.x += R(-50)
            L.arm_l.rotation_euler.z += R(25) + R(8) * rub
        S.show(mb, (p.x - 0.02, p.y - 0.04, p.z + 0.04), (0, R(10) * rub, R(-90) + R(180) * spin))
        if t > 2.0:
            L.neck.rotation_euler.z = R(-10)
    # 아델: 미트볼이잖아! (2.75) 날개로 가리킴 + 몸 앞으로
    mbp = (LARRY_SPOT[0], LARRY_SPOT[1], 0.45)
    HB.look_at(a, mbp, 0.7)
    if 2.7 < t < 4.6:
        k = back(lin(t, 2.75, 2.95))
        HB.adele_pose_point(a, "r", mbp, k)
        AF(a, "l", lerp(15, 60, k), 20 * k)
        S.adele_body(tilt=R(14) * k)
        S.expr(a, {"angry": 1.0})
    else:
        S.expr(a, {"deadpan": 0.6, "angry": 0.4} if t < 2.7 else {"shock": 0.4, "angry": 0.6})
        if t < 2.7:
            AF(a, "l", 15)
            AF(a, "r", 15)
        else:
            HB.adele_pose_arms_crossed(a, ease(lin(t, 4.6, 4.9)))


# ---- c09 넌 못 들어가 → 정적 2초 → 들어가는 건 안 해 봤어
def c09_pose(S, t):
    table_scene(S, t)
    a, h = S.adele, S.honey
    A_TURN = face_dir(-1.0, 0.1) if t > 4.15 else A_FRONT
    if 4.0 < t < 4.4:
        A_TURN = lerp(A_FRONT, face_dir(-1.0, 0.1), back(lin(t, 4.0, 4.25)))
    adele_tbl(S, turn=A_TURN)
    freeze = t > 5.35
    lick = 0.0 if freeze else (1.0 if t < 2.4 or t > 4.6 else 0.3)
    couch_honey(S, t, lick=lick, paw_up=1.0 if freeze else None)
    if freeze:      # 발톱을 입가에 댄 채 굳음 (입 반쯤)
        S.talk_override(h, 0.3)
    if t > 7.2:     # 생각하는 목소리: 아주 천천히 고개 들어 허공
        k = ease(lin(t, 7.2, 9.5))
        HB.head(h, up=14 * k, turn=-14 * k)
        S.expr(h, {"deadpan": 0.8, "wide": 0.2})
    if t < 2.4:     # 근데 어떻게 줘 — 날개 들었다 놓으며 투덜
        S.expr(a, {"sleepy": 0.3, "neutral": 0.7})
        HB.adele_pose_shrug(a, ease(lin(t, 0.4, 0.8)) * (1 - ease(lin(t, 2.0, 2.4))))
        a.head.rotation_euler.x += R(10)
    elif t < 4.2:
        S.expr(a, {"deadpan": 0.6})
        AF(a, "l", 15)
        AF(a, "r", 15)
        HB.look_at(a, HONEY_HEAD, ease(lin(t, 2.5, 2.9)) * 0.7)
    else:       # 넌 못 들어가! — 날개로 허니를 딱 가리킴
        k = back(lin(t, 4.25, 4.45))
        HB.adele_pose_point(a, "l", HONEY_HEAD, k)
        AF(a, "r", 15)
        S.adele_body(tilt=R(10) * k)
        S.expr(a, {"angry": 0.8, "smug": 0.2} if t < 7.0 else {"shock": 0.5, "angry": 0.5})


def c09_cam(S, t):
    if t < 5.6:
        return TWO_TBL
    k = ease(lin(t, 5.6, 10.6))
    return Cam((-0.52, 0.66 + 0.06 * k, 0.86), (-0.64, 1.6, 0.80), lerp(42, 50, k))


# ---- c10 수배 전단
L_C10 = (-0.30, 1.66)     # 래리: 소파 오른쪽 끝 방석 위 (허니 옆)


def c10_pose(S, t):
    table_scene(S, t)
    a, h, L = S.adele, S.honey, S.larry
    adele_tbl(S, turn=face_dir(-0.6, -0.4))
    S.expr(a, {"deadpan": 0.5, "angry": 0.5})
    HB.adele_pose_arms_crossed(a)
    look_cam = ease(lin(t, 2.9, 3.2))
    couch_honey(S, t, jar=False)
    HB.arms_crossed(h, 1.0)
    if look_cam > 0:
        HB.look_at(h, c10_cam(S, 3.0).loc, look_cam * 0.6)
    # 래리: 바닥(소파 앞)에서 소파 방석 위로 폴짝 (0~0.45), 두 발로 서서 자랑
    x = ease(lin(t, 0.0, 0.45))
    S.place(L, lerp(-0.10, L_C10[0], x), lerp(1.25, L_C10[1], x), face_dir(-0.25, -1.0),
            lerp(0.0, COUCH_Z - 0.03, x) + hop(t, 0.0, 0.45, 0.15))
    S.L.larry_pose(L, "upright")
    w = S.extra["wanted"]
    unf = ease(lin(t, 1.5, 2.3))
    if t > 1.3:
        S.L.larry_grab(L, "l", 0.9)
        S.L.larry_grab(L, "r", 0.9)
        L.arm_l.rotation_euler.x += R(-60) * unf
        L.arm_r.rotation_euler.x += R(-60) * unf
        hp = HB.world_matrix(h.head).translation
        if t < 2.9:
            p = hand_world(S, "r")
            S.show(w, (p.x - 0.05, p.y - 0.05, p.z + 0.08), (R(-10), 0, R(5)), scale=(lerp(0.25, 1, unf), 1, lerp(0.6, 1, unf)))
        else:   # 비교 샷: 허니 얼굴 바로 옆에 전단
            S.show(w, (hp.x + 0.19, hp.y - 0.10, hp.z + 0.0), (R(-4), 0, R(-6)), scale=1.0)
    if t > 2.9:
        L.neck.rotation_euler.z = R(-25)
    S.expr(h, {"deadpan": 1.0})


def c10_cam(S, t):
    if t < 2.9:
        return Cam((-0.72, 0.52, 0.88), (-0.48, 1.62, 0.80), 34)
    return Cam((-0.44, 0.72, 0.90), (-0.50, 1.62, 0.84), 31)


# ---- c11 크레용 지도
def c11_pose(S, t):
    table_scene(S, t)
    a = S.adele
    L = larry_floor(S, t)
    S.show(S.extra["trash_bag"], (LARRY_SPOT[0] + 0.28, LARRY_SPOT[1] + 0.14, 0), (0, 0, R(30)))
    adele_tbl(S, turn=face_dir(0.9, -0.6))
    couch_honey(S, t, jar=True, lick=0.5)
    m = S.extra["menu_map"]
    S.L.larry_grab(L, "r", 0.85)
    S.L.larry_grab(L, "l", 0.85)
    pres = back(lin(t, 0.2, 0.5))
    L.arm_r.rotation_euler.x += R(-45) * pres
    L.arm_l.rotation_euler.x += R(-45) * pres
    p = (hand_world(S, "r") + hand_world(S, "l")) * 0.5
    turn = L.root.rotation_euler.z
    fl = back(lin(t, 3.95, 4.35))      # 뒤집어 미로 보여 주기
    S.show(m, (p.x, p.y, p.z + 0.07), (R(-8), 0, turn + R(180) * fl))
    if t > 4.3:
        L.neck.rotation_euler.y = R(12)   # 윙크 톤 갸웃
    mp = (p.x, p.y, p.z + 0.07)
    HB.look_at(a, mp, 0.7)
    if 2.2 < t < 4.3:
        k = back(lin(t, 2.25, 2.45))
        HB.adele_pose_flail(a, t, k * 0.8, hz=4.0)
        S.adele_body(tilt=R(12) * k, lift=hop(t, 2.25, 0.25, 0.05))
        S.expr(a, {"angry": 1.0})
    else:
        S.expr(a, {"deadpan": 0.7, "angry": 0.3})
        HB.adele_pose_hands_on_hips(a, 1.0 if t > 4.3 else 0.0)


# ---- c12 강 밑으로 → 구멍 → FOR RENT $5
def c12_pose(S, t):
    X = _X()
    dig_open = ease(lin(t, 1.45, 2.0))
    X.apt_base(S, dig_hole=dig_open)
    S.show(S.extra["collection"], (PILE[0], PILE[1], TABLE_Z + 0.004), scale=1.0)
    a, h, L = S.adele, S.honey, S.larry
    DX, DY = X.DIG
    HD = (DX - 0.01, DY + 0.27)        # 허니 파기 자리 (구멍 뒤, 카메라 쪽을 보고 팜)
    m = S.extra["menu_map"]
    # 래리: 지도 들고 서 있다가 뺏김(0.95) → 팻말 꽂기(5.9)
    if t < 5.3:
        larry_floor(S, t)
        S.L.larry_grab(L, "r", 0.9)
        if t < 0.95:
            L.arm_r.rotation_euler.x += R(-40)
            p = hand_world(S, "r")
            S.show(m, (p.x, p.y, p.z + 0.06), (R(-8), 0, L.root.rotation_euler.z))
        else:   # 빈손 놀람
            L.neck.rotation_euler.z = R(30) * ease(lin(t, 1.0, 1.3))
    else:
        SIGN_AT = (DX - 0.22, DY - 0.08)
        HB.larry_walk_upright(S, L, LARRY_SPOT, SIGN_AT, 5.3, 5.85, t, rate=5.0, turn_to=face_dir(1, 0.2))
        S.L.larry_grab(L, "r", 0.9)
        L.arm_r.rotation_euler.x += R(-40) * (1 - ease(lin(t, 6.1, 6.4)))
        if t > 6.4:     # 사르코 씨 목소리 → 현관 쪽
            L.root.rotation_euler.z = lerp(face_dir(1, 0.2), face_dir(-1, -0.3), ease(lin(t, 6.5, 6.8)))
    # 허니: 소파에서 일어나(0~0.35) → 래리 앞을 지나며 지도 낚아챔(0.95) → 구멍 자리 → 파기
    P0 = (H_SEAT[0] + 0.02, H_SEAT[1] - 0.22)
    if t < 0.35:
        k = 1 - lin(t, 0.0, 0.35)
        HB.sit_at(S, h, lerp(P0[0], H_SEAT[0], k), lerp(P0[1], H_SEAT[1], k), H_SEAT_Z, H_TURN, amt=k, hop_h=0.06)
    elif t < 1.45:
        HB.walk_path(S, h, [P0, (-0.12, 1.30), (0.12, 1.02), HD], [0.35, 0.65, 0.95, 1.45], t, turn_to=0.0, rate=3.6)
    else:
        S.place(h, HD[0], HD[1], 0.0, 0.0)
        speak = ease(lin(t, 3.35, 3.55)) * (1 - ease(lin(t, 4.75, 4.95)))
        HB.dig(h, ease(lin(t, 1.45, 1.75)) * (1 - 0.55 * speak), t)
        if speak > 0:   # "강 밑으로." — 파다 말고 고개 들어 카메라에 한마디
            HB.look_at(h, CAM_C12.loc, speak)
        dive = ease(lin(t, 4.95, 5.45))
        if dive > 0:
            h.root.location.z -= 0.62 * dive
            h.root.location.y -= 0.22 * dive
            h.root.rotation_euler.x += R(35) * dive
    if 0.95 <= t < 5.5:   # 옆구리에 낀 지도
        S.show(m, (0.17, 0.0, 0.17), (R(90), 0, R(90)), parent=h.hips)
    S.expr(h, {"deadpan": 1.0} if t > 1.45 else {"angry": 0.3, "deadpan": 0.7})
    if t > 1.45:
        X.dust(S, "a", (DX, DY, 0.0), t, 1.45, dur=1.0, spread=0.4, rise=0.3)
    if t > 4.95:
        X.dust(S, "b", (DX, DY, 0.0), t, 4.95, dur=1.0, spread=0.35, rise=0.45)
    if t > 5.75:    # 래리 팻말
        k = back(lin(t, 5.8, 6.05))
        S.show(S.extra["rent_sign"], (DX + 0.05, DY - 0.05, lerp(0.25, 0.0, k)), (0, 0, R(-8)))
    # 아델: 자리에서 허니 쪽 보며 폭발 → 사르코에 현관 쪽 휙
    hx, hy = h.root.location.x, h.root.location.y
    a_turn = face_dir(1.0, -0.6) if t < 6.5 else lerp(face_dir(1.0, -0.6), face_dir(-1, -0.2), back(lin(t, 6.5, 6.75)))
    adele_tbl(S, turn=a_turn)
    if t < 6.5:
        HB.look_at(a, (hx, hy, 0.3), 0.7)
    if 1.2 < t < 3.8:
        HB.adele_pose_flail(a, t, 1.0, hz=4.0)
        S.adele_body(tilt=R(8))
        S.expr(a, {"angry": 1.0})
    elif t > 6.5:
        S.expr(a, {"shock": 1.0})
        AF(a, "l", 45, 20)
        AF(a, "r", 45, 20)
    else:
        S.expr(a, {"shock": 0.6, "angry": 0.4})
        HB.adele_pose_shrug(a, 0.5)


CAM_C12 = Cam((0.02, -1.10, 0.86), (0.0, 0.85, 0.40), 27)


# ================================================================ CUTS
CUTS = [
    Cut("c01", 7.2, c01_pose, c01_cam, light="night",
        lines=[("e5l001", 4.5)],
        cues=[(6.5, "laugh", 2.0)],
        sfx=[(0.5, "sniff"), (1.2, "sniff"), (2.0, "squawk"), (2.3, "scrub", 1.2)],
        note="라이브캠에 부리 / 김 서림 / 배로 박박 → 배 자국 / 웹캠 시점 속삭임"),
    Cut("c02", 8.3, c02_pose, CAM_C02, light="night",
        lines=[("e5l002", 1.85), ("e5l003", 5.95)],
        cues=[(7.75, "big_laugh", 2.4)],
        sfx=[(0.35, "pebble_clatter")],
        note="둥지에서 정수리 솟음, 토닥토닥 / 정적 1초 / 그거 내 대사야"),
    Cut("c03", 9.2, c03_pose, c03_cam, light="night",
        lines=[("e5l004", 1.75), ("e5l005", 3.45), ("e5l006", 6.15)],
        cues=[(8.7, "laugh", 2.2)],
        sfx=[(0.25, "pebble_clatter"), (0.45, "sniff")],
        note="허니 나와서 화면 / 인서트 도로시 갸웃 / 아델 똑같이 갸웃"),
    # ---------------- 1막 (낮)
    Cut("c05", 11.2, c05_pose, c05_cam, light="day",
        lines=[("e5l007", 1.0), ("e5l008", 3.15), ("e5l009", 5.2), ("e5l010", 6.85), ("e5l011", 8.6)],
        cues=[(10.4, "laugh", 2.2)],
        sfx=[(0.2, "rip"), (0.45, "pebble_clatter"), (0.75, "pebble_clatter"), (1.3, "thud"), (5.2, "slurp", 1.6), (6.9, "squawk")],
        music=[(0.0, "bumper")],
        note="조약돌 컬렉션 와르르 / 고백법 / 아무거나 줘 → 계단식 폭발"),
    Cut("c06", 12.4, c06_pose, CAM_C06, light="day",
        lines=[("e5l012", 0.3), ("e5l013", 3.1), ("e5l014", 7.9), ("e5l015", 9.75)],
        cues=[(2.95, "chuckle", 1.0), (6.0, "chuckle", 1.0), (11.6, "big_laugh", 2.6)],
        sfx=[(2.25, "whoosh"), (2.72, "chew", 0.7), (5.3, "whoosh"), (5.77, "chew", 0.7), (6.45, "whoosh"),
             (6.92, "chew", 0.4), (7.35, "fart"), (7.85, "pebble_clatter"), (8.2, "slide_down")],
        note="둥글어(와작) / 각졌어(와작) / 중고(퉤, 데굴데굴) — 허니 뒤 초점"),
    Cut("c07", 7.6, c07_pose, CAM_C07, light="day",
        lines=[("e5l016", 3.4), ("e5l017", 5.2)],
        cues=[(1.0, "applause", 3.0)],
        sfx=[(0.0, "window_slide"), (1.7, "thud"), (2.1, "box_thud"), (2.3, "scrub", 1.1)],
        note="래리 노크 없이 창문 + 쓰레기봉투"),
    Cut("c08", 7.2, c08_pose, CAM_C08, light="day",
        lines=[("e5l018", 0.9), ("e5l019", 2.75), ("e5l020", 4.0)],
        cues=[(6.3, "laugh", 2.4)],
        sfx=[(0.1, "rip"), (1.1, "scrub", 1.2)],
        note="브루클린산 화강암 = 반 먹은 미트볼"),
    Cut("c09", 10.6, c09_pose, c09_cam, light="day",
        lines=[("e5l021", 0.2), ("e5l022", 2.45), ("e5l023", 4.25), ("e5l024", 7.4)],
        cues=[(10.0, "big_laugh", 2.4)],
        sfx=[(0.2, "slurp", 2.2), (4.6, "slurp", 0.7)],
        note="넌 못 들어가! → 정적 2초 → 들어가는 건 안 해 봤어"),
    Cut("c10", 6.8, c10_pose, c10_cam, light="day",
        lines=[("e5l025", 0.2), ("e5l026", 4.2)],
        cues=[(5.9, "laugh", 2.4)],
        sfx=[(0.42, "thud"), (1.5, "rip")],
        note="수배 전단 = 지금과 똑같은 무표정 (나란히)"),
    Cut("c11", 6.8, c11_pose, CAM_C08, light="day",
        lines=[("e5l027", 0.3), ("e5l028", 2.2), ("e5l029", 4.2)],
        cues=[(6.0, "laugh", 2.2)],
        sfx=[(4.0, "whoosh")],
        note="동물원 지도 10달러 = 어린이 메뉴판 / 뒷면 미로"),
    Cut("c12", 9.8, c12_pose, CAM_C12, light="day",
        lines=[("e5l030", 1.2), ("e5l031", 3.55), ("e5l032", 6.5)],
        cues=[(9.1, "laugh", 2.4)],
        sfx=[(0.45, "thud"), (0.65, "whoosh"), (1.45, "wood_crack"), (1.5, "scrub", 3.4), (4.95, "whoosh"), (5.1, "bricks"),
             (6.0, "thud"), (6.4, "knock")],
        note="강 밑으로 — 바닥 속으로 사라짐 / FOR RENT $5 / 사르코 Hey!"),
]


# ---- 2부 (2막~태그): ep5_part2.py 의 CUTS 를 붙인다
import importlib as _il
for _m in ("ep5_part2",):
    try:
        CUTS += _il.import_module(_m).CUTS
    except ModuleNotFoundError:
        pass
