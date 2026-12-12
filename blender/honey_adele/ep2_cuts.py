"""2화 — The One With the Porch Pirate (택배 도둑). 컷 정의 (engine.py 가 렌더).

작가 1: 콜드오픈 c01~c05 (TITLE_AFTER="c05") + 1막 c06~c16.  작가 2: ep2_part2.py (2막 + 태그, c17~).

================================================================ setup(S) 가 만드는 것 (S.extra)
에셋 빌더/헬퍼는 ep2_kit.py (import ep2_kit as K). 매 프레임 S.reset() 직후 K.kit_reset(S) 가 자동으로 돌아
아래 '움직이는' 에셋을 전부 기본 위치(대부분 무대 밖 S.OFF)로 되돌린다 → 컷마다 필요한 것만 S.show / 헬퍼로 배치.

[아파트 (원점)]
  K.cab(S, open_amt)            싱크대 밑 가운데 찬장 문 (경첩 x=1.983,y=0.04; 0..1 → -X 쪽으로 105° 열림)
  K.cab(S, loc=, rot=)          경첩째 뜯긴 문을 월드 좌표로 자유 배치 (원점 = 경첩 모서리, 문은 로컬 +Y 로 0.45m, 높이 0.08~0.68)
                                ※ 1막 c07 에서 뜯겨 나감 → 이후 아파트 컷은 K.cab(S, loc=(0.95,0.95,0.0), rot=(R(-90),0,R(30))) 등으로 바닥에 둘 것
  S.extra["pots"]               냄비 5개 (기본: 찬장 안). K.pots_spill(S, t, t0) = t0 에 와르르 쏟아짐 (바닥 x1.3~1.8)
  S.extra["dirt_spill"]         찬장 앞 흙 자국 (S.show(.., (1.75, 0.265, 0)))
  S.extra["peanut_bag"], ["peanut"], ["peanut_crumbs"]  땅콩 봉지 / 땅콩 1알 / 부스러기
  S.extra["phone"]              휴대폰 (화면 = 배송 사진, 앞 -Y; 원점 = 중심)
  S.extra["laptop"]             dict(root, lid, img, frames) — K.laptop_frame(S, 0..15) 야간투시 타임랩스 (15 = 아침, 거북 이동)
  S.extra["trash_bag"], ["doorbell"]   래리 쓰레기봉투 / 먼지 낀 초인종 카메라 (원점 중심, 앞 -Y)
  S.extra["box_small"]          작은 상자(위·아래 뚫림 0.34x0.32x0.26, 원점=바닥 중심)
  S.extra["box_fridge"]         냉장고 상자 (0.62x0.56x1.05, 위 뚫림)
  S.extra["box_fragile"]        "깨지기 쉬움" 상자 (0.38x0.36x0.68, 아래 뚫림 = 아델을 덮어씀, 앞(-Y)면 눈구멍 2개 z=0.575)
                                K.fragile_eyes(S, on, blink, tear, look=(dx,dz), wide)  ← 구멍 속 흰 눈테. 상자 보일 땐 아델은 place 하지 말 것
  S.extra["pebble2"], ["pebble_gift"]  조약돌 (두 번째로 예쁜 돌 / 태그 선물용)
  K.honey_dirt(S)               허니 등에 흙덩이 (1막 c06~c09 + 굴에서 나온 뒤)
  S.extra["screen_glow"]        노트북 화면 빛(초록, AREA). S.show(.., loc, rot) + .data.energy 는 컷에서 설정 (기본 0)

[계단 세트 STOOP = x+40 (밤 조명 내장; Cut(light="night") 로 쓸 것)]
  sd = S.extra["stoop"]  (assets_ep2.build_ep2_set 결과를 +40 이동) — sd["anchors"], sd["cams"], sd["rig"]
     층계참 z = 1.08 (K.Z_LAND). 계단 정면 = -Y. 앵커(월드): landing (40,-0.65,1.08), planter (39.28,-0.28,1.08),
     turtle_mark (40.22,-1.02,1.08), stoop_bottom (40,-3.2,0), step_tops[0..4] (아래→위), mailbox_3a, secam
     sd["rig"]["packages"] (택배 루트 5개, 기본 숨김; p["home"] = 원래 자리), sd["rig"]["pebble_box"], sd["rig"]["door_pivot"]
     위층 창(사르코): 2층 창 x 39.5~40.5, z 4.7~6.7 (y=0)
  좋은 카메라 (월드): 와이드  Cam((40.7,-7.2,1.55),(40.0,-1.0,1.6),24)
                      투샷    Cam((40.6,-3.6,1.55),(40.0,-0.8,1.35),32)
                      상자/돌 로우 Cam((40.05,-1.75,1.2),(39.7,-0.6,1.2),35)
                      계단 아래 구멍 Cam((40.6,-4.6,0.7),(40.0,-2.65,0.2),30)
  K.step_break(S, amt)          맨 아래 계단 무너짐 (amt>=0.5 → 부서진 조각 + 검은 구멍, 중심 S.extra["stoop_hole_xy"] = (40.0,-2.64))
  K.dust(S, center, x)          흙먼지 퍼프 x 0..1

[굴 세트 BURROW = x+80]  흙 돔(꼭대기 구멍) + 택배 상자로 쌓은 벽 + 거북 베개(조약돌 상자) + 고스트페퍼 핫소스 3병
  S.extra["burrow"] = dict(center=(80,0,0), pebble_box, lights, cams={"high","turtle_cu","low_wide"})
     cams 값은 (loc, target, lens) → Cam(*S.extra["burrow"]["cams"]["high"])
  K.burrow_pile(S, amt)         1=가득 / 0.5=절반 / 0=다 먹음(납작한 상자만, 핫소스도 사라짐)
  S.extra["sauce_empty"]        빈 핫소스 병 (허니 손/입에)

[거북]  K.turtle_at(S, loc, turn, neck=0..1, close=0..1('돌'), blink, head=(rx,ry,rz), mouth)
        등딱지 길이 15cm, 앞 = -Y. close=1 이면 동그란 '돌'.

그 외 공용 헬퍼(이 파일, `from ep2_cuts import ...` 로 재사용 가능): D(lid)=음성 길이, seq(t0,[(lid,gap)])=대사 자동 배치,
  adele_flap, adele_point, adele_display(과시 울음 포즈), honey_on_couch, chew, cam_push, apt_aftermath(1막 이후 아파트 연속성:
  뜯긴 찬장 문 바닥 (1.05,0.95), 쏟아진 냄비, 흙 자국 — 태그의 아파트 컷에서도 호출할 것), larry_floor, larry_arms(up, spread, side)

메모
  * 조명: 아파트는 Cut(light="day"|"night") 로 바뀐다. 계단/굴 세트 조명은 항상 켜져 있고(국소광) 아파트와 40m 떨어져 서로 영향 없음.
    단, 아파트 'day' 의 SUN 이 계단 세트도 비추므로 계단/굴 컷은 light="night" 로 쓸 것 (2막은 밤).
  * 창문 새시는 매 프레임 닫힘으로 리셋 → 열려 있어야 하면 S.SA.open_window(S.sd, 0.8).
  * 화면 텍스처는 ep2_screens.py (bpy) + ep2_screens_post.py (PIL) 로 이미 만들어 둠 (/home/user/dejalal/build/ep2/tex).
  * 음성: e2l001~e2l067 전부 생성됨 (lines.json / lines_tts.json / voice/*.wav). 2막은 e2l037~, 태그 e2l063~e2l067.
  * 러닝타임: 이 파일(콜드오픈+타이틀+1막) = 116.8초. 전체 3:15(195초) 이하가 되려면 2막+태그 ≈ 78초 이내.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, waddle, trot, hop, wobble  # noqa: E402
import honey_biped as HB  # noqa: E402  (bpy 를 먼저 import → mathutils 사용 가능)
from mathutils import Vector  # noqa: E402

R = math.radians
EP = 2
TITLE = "The One With the Porch Pirate"
TITLE_KO = "2화 · 택배 도둑"
LINES = "/home/user/dejalal/build/ep2/lines.json"
NEED_LARRY = True
BIPED = True          # 허니 = 두발 (honey_biped). 2화는 미국 멀티캠 시트콤 연기로 재연출.
VOICE = "/home/user/dejalal/build/ep2/voice"

_DUR = {}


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


def seq(t0, items):
    """[(lid, gap_before)] → ([(lid, start)], {lid: (start, end)}, end)."""
    out, tab, t = [], {}, t0
    for lid, gap in items:
        t += gap
        out.append((lid, round(t, 2)))
        tab[lid] = (t, t + D(lid))
        t += D(lid)
    return out, tab, t


def setup(S):
    import ep2_kit as K
    K.build_all(S)
    # 노트북 화면 빛
    import bpy
    import animals as A
    ld = bpy.data.lights.new("screen_glow", "AREA")
    ld.energy, ld.color, ld.size = 0.0, (0.45, 1.0, 0.55), 0.3
    ob = A.link(bpy.data.objects.new("screen_glow", ld))
    S.extra["screen_glow"] = K._park(S, ob)


def K():
    import ep2_kit
    return ep2_kit


# ---------------------------------------------------------------- 공용 연기 헬퍼 (두발 시트콤 연기)
# 세트는 3면 거실, 카메라는 '관객석'(-Y)에서 +Y 를 본다. 캐릭터는 서로 보면서도 3/4 로 카메라 쪽으로 치팅.
COUCH_Z = 0.47
HONEY_Z = 0.55                    # 허니 자리 (오른쪽 방석 + 담요 윗면)
TABLE_Z = 0.43
HONEY_SEAT = (-0.4, 1.6)          # 허니: 소파 오른쪽 자리 (좌판 앞쪽, 팔걸이 쪽)
HONEY_SEAT_TURN = R(24)           # 아델 쪽(화면 오른쪽)으로 살짝
A_CO = (0.26, 1.46)               # 콜드오픈 아델 마크: 소파 오른쪽 팔걸이 옆 (허니와 같은 깊이 → 마주 보며 3/4 치팅)
A_CO_TURN = face_dir(-1.0, -0.8)   # 허니 쪽 + 카메라 쪽 3/4


def honey_on_couch(S, turn=HONEY_SEAT_TURN, x=HONEY_SEAT[0], y=HONEY_SEAT[1], amt=1.0):
    """허니를 소파 오른쪽 자리에 앉힌다 (두발 허니: 엉덩이 좌판, 다리 앞으로, 손 무릎).
    오른쪽 방석 위엔 담요(윗면 z≈0.555, x -0.53~-0.03)가 깔려 있다 → 담요 위에 앉혀야 다리가 담요를 뚫지 않는다."""
    k = ease(amt)
    sz = HONEY_Z if x > -0.5 else 0.5    # 담요 밖(가운데 쪽)이면 방석 윗면
    S.place(S.honey, x, y, turn, sz * k + 0.12 * math.sin(math.pi * min(1.0, amt)))
    HB.sit(S.honey, k, legs=74)
    return S.honey


def honey_dirt(S):
    """허니 등에 흙덩이 — 두발 몸통에 맞게 등줄기를 따라 세로로 붙인다 (원래 kit 은 네발 등 기준)."""
    d = K().honey_dirt(S)
    S.show(d, (0.0, 0.125, -0.01), (R(-90), 0, 0), parent=S.honey.hips, scale=0.72)
    return d


def chew(S, rig, t, speed=9.0, amt=0.35):
    S.talk_override(rig, amt * abs(math.sin(t * speed)))


def adele_flap(S, t, t0, t1, hz=5.0, amp=55, base=20):
    """날개 퍼덕 (양쪽, 옆으로). 두발 API(adele_flip) 기반."""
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
    """날개로 가리키기(옛 헬퍼 호환): amt 0..1, up=수평 위로 더 들기(도), fwd=앞으로(도)."""
    HB.adele_flip(S.adele, side, 95 + up, fwd, amt=amt)


def adele_display(S, amt):
    """과시 울음 포즈: 고개 하늘로, 가슴 내밀고(뒤로 젖힘), 날개 뒤로 쫙."""
    a = S.adele
    HB.head(a, up=60, amt=amt)
    a._tilt = lerp(a._tilt, R(-9), amt)
    HB.adele_flip(a, "l", 40, -45, amt=amt)
    HB.adele_flip(a, "r", 40, -45, amt=amt)


def cam_push(c0, c1, x):
    return Cam(vlerp(c0.loc, c1.loc, x), vlerp(c0.target, c1.target, x), lerp(c0.lens, c1.lens, x), c1.fstop, c1.focus)


def head_pt(rig, z=None):
    """리그 머리 근처 월드 점 (look_at 목표)."""
    piv = rig.head
    p = HB.world_matrix(piv).translation
    return (p.x, p.y, p.z if z is None else z)


def larry_up(S, x, y, turn=0.0, z=0.0):
    """래리 두 발로 서기 (z 지정 가능: 계단 층계참 등)."""
    L = S.larry
    S.place(L, x, y, turn, z)
    S.L.larry_pose(L, "upright")
    return L


# ================================================================= 콜드 오픈
# c01 — 마스터 와이드: 아델 고속 왕복(두발 뒤뚱) / 허니 소파에 앉아 땅콩 껍질째 (고개로 아델을 테니스 관람하듯 따라감)
C01_L, C01_T, C01_END = seq(0.25, [("e2l001", 0.0), ("e2l002", 0.25), ("e2l003", 0.2)])
PA, PB = (-0.08, 1.1), (0.55, 0.98)      # 소파 앞 ~ 오른쪽(주방 쪽) 왕복: 마스터 프레임 안
C01_LEGS = [(0.0, 0.7, PA, PB), (0.8, 1.5, PB, PA), (1.6, 2.3, PA, PB), (2.4, 3.2, PB, A_CO)]


def peanut_snack(S, t, h, crunch_times=(), held=True, raise_at=()):
    """허니 오른손에 땅콩. raise_at=[(t0,t1)] 동안 손을 입으로. crunch_times 직후 땅콩 사라짐 + 부스러기."""
    pn = S.extra["peanut"]
    up = 0.0
    for a0, a1 in raise_at:
        up = max(up, HB.env(t, a0, a1, fade=0.2))
    for ct in crunch_times:
        up = max(up, HB.env(t, ct - 0.35, ct + 0.25, fade=0.2))
    mouth = HB._hips_local(h, HB.world_matrix(h.head) @ Vector((0.0, -0.15, -0.065)))
    rest = Vector((0.06, -0.19, 0.16))
    HB.reach(h, "r", rest.lerp(mouth, up), pole=(1.0, 0.2, -0.7), roll=-40)
    show = held
    for ct in crunch_times:
        if ct <= t < ct + 0.6:
            show = False
            cr = S.extra["peanut_crumbs"]
            x = lin(t, ct, ct + 0.5)
            S.show(cr, (0, -0.2, -0.02 - 0.08 * x), parent=h.head, scale=0.6 + 0.6 * x)
        if t >= ct + 0.6 and not held:
            show = False
    if show:
        HB.hold(h, "r", pn, (0.0, -0.025, -0.03), (R(90), 0, R(20)))
    return up


def c01_pose(S, t):
    a, h = S.adele, S.honey
    honey_on_couch(S)
    S.expr(h, "deadpan")
    S.show(S.extra["peanut_bag"], (-0.98, 1.55, COUCH_Z), (0, 0, R(15)))
    # 아델 왕복을 고개로 따라감 (무표정 테니스 관람) — 대답 '뭐가.' 때는 아델 정면
    HB.look_at(h, head_pt(a), 0.75)
    peanut_snack(S, t, h, crunch_times=(1.5, 5.2))
    if not (C01_T["e2l002"][0] <= t <= C01_T["e2l002"][1]):
        chew(S, h, t)
    leg = C01_LEGS[-1]
    for L_ in C01_LEGS:
        if t <= L_[1] + 0.04:
            leg = L_
            break
    last = leg is C01_LEGS[-1]
    HB.adele_walk(S, a, leg[2], leg[3], leg[0], leg[1], t, rate=4.6, turn_to=A_CO_TURN if last else None)
    S.expr(a, {"angry": 1.0})
    if 0.0 < t < 3.2:   # 왕복 중 날개 뒤로 젖히고 씩씩 (생각하며 서성임)
        HB.adele_flip(a, "l", 25, -40, amt=0.8)
        HB.adele_flip(a, "r", 25, -40, amt=0.8)
    s0, s1 = C01_T["e2l003"]
    if t > 3.2:   # 멈춰서 허니에게: 내 택배! — 날개 허둥 → '조약돌!' 에 두 날개 펼쳐 강조
        HB.look_at(a, head_pt(h), 0.9)
        HB.adele_pose_flail(a, t, HB.env(t, s0 - 0.1, s0 + 1.1, fade=0.15))
        HB.adele_pose_shrug(a, HB.env(t, s0 + 1.1, s1 + 0.5, fade=0.2))
    # 첫 대사 '세 번째!' 두 번째에서 펄쩍
    a._lift += hop(t, 1.25, 0.3, 0.06)


C01_CAM = Cam((0.03, -1.0, 0.8), (-0.01, 1.3, 0.56), 30)   # 허니(왼쪽 소파)~아델 왕복 오른쪽 끝까지, 바닥 덜

# c02 — 투샷 미디엄: 브루클린에서 남극 돌을 사? / 여기 돌은 다 시멘트 맛이야!
C02_L, C02_T, C02_END = seq(0.15, [("e2l004", 0.0), ("e2l005", 0.15)])
ADELE_TABLE = A_CO                 # (옛 이름 호환)
HONEY_HEAD = (HONEY_SEAT[0], HONEY_SEAT[1] - 0.05, 0.86)


def c02_pose(S, t):
    a, h = S.adele, S.honey
    honey_on_couch(S)
    S.expr(h, "deadpan")
    S.show(S.extra["peanut_bag"], (-0.98, 1.55, COUCH_Z), (0, 0, R(15)))
    q0, q1 = C02_T["e2l004"]
    s0, s1 = C02_T["e2l005"]
    HB.look_at(h, head_pt(a), 0.9)
    # '남극 돌을 사?' — 땅콩 든 손을 펼쳐 보임 (한 손 으쓱)
    peanut_snack(S, t, h, crunch_times=(4.4,))
    HB.shrug(h, HB.env(t, q0 + 0.4, q1 + 0.2) * 0.8, side="l")
    if t > q1:
        chew(S, h, t)
    S.place(a, A_CO[0], A_CO[1], A_CO_TURN)
    HB.look_at(a, head_pt(h), 0.9)
    # 허니 질문 동안 아델은 '헉' 하고 뒤로 젖힘 + 가슴에 날개 → 대답 때 폭발 (허둥 + 발 구름)
    lean = back(lin(t, s0 - 0.6, s0 - 0.2)) * (1 - ease(lin(t, s0 + 0.05, s0 + 0.3)))
    a._tilt = R(-12) * lean
    HB.adele_flip_aim(a, "l", (0.55, -0.6, -0.1), face=(0.2, -1, 0.3), amt=lean)
    HB.adele_pose_flail(a, t, HB.env(t, s0, s1 + 0.1, fade=0.12), hz=5.5)
    if s0 < t < s1:
        HB.adele_step(S, a, (t - s0) * 2 * math.pi * 3.5, amp=0.9, flips=False)   # 발 동동
    S.expr(a, {"angry": 0.4, "shock": 0.6} if t < s0 else {"angry": 1.0})


C02_CAM = Cam((0.0, 0.05, 0.74), (-0.07, 1.52, 0.6), 31, 5.6)

# c03 — 휴대폰 인서트 (허니 시점): 아델이 소파 팔걸이로 폴짝 올라와 허니 코앞에 폰을 들이민다 / 기사님 사진! 계단 위에 멀쩡히!
C03_L, C03_T, C03_END = seq(0.25, [("e2l006", 0.0)])
ARM_Z = 0.68                      # 소파 오른쪽 팔걸이 윗면
A_ARM = (-0.07, 1.5)              # 팔걸이 위 아델
A_ARM_TURN = face_dir(-0.75, -1.0)
PHONE = (-0.29, 1.37, 0.94)
C03_EYE = (-0.52, 1.12, 0.95)      # 허니 코끝 옆(왼쪽 앞)에서 폰을 봄 — 폰 너머로 팔걸이 위 아델


def adele_on_arm(S, t, t_hop=None):
    """아델: 바닥(A_CO) → (t_hop 동안) 팔걸이 위로 폴짝. t_hop=None 이면 이미 팔걸이 위."""
    a = S.adele
    if t_hop is None:
        S.place(a, A_ARM[0], A_ARM[1], A_ARM_TURN, ARM_Z)
        return a
    x = lin(t, *t_hop)
    p = vlerp(A_CO, A_ARM, ease(x))
    z = ARM_Z * ease(x) + 0.16 * math.sin(math.pi * x)
    S.place(a, p[0], p[1], HB._alerp(A_CO_TURN, A_ARM_TURN, ease(x)), z)
    if 0 < x < 1:
        HB.adele_flip(a, "l", 110, 0)
        HB.adele_flip(a, "r", 110, 0)
    return a


def c03_pose(S, t):
    a, h = S.adele, S.honey
    honey_on_couch(S)
    S.expr(h, "deadpan")
    HB.look_at(h, PHONE, 0.7)
    adele_on_arm(S, t, (0.0, 0.3))
    S.expr(a, {"angry": 1.0})
    thrust = back(lin(t, 0.3, 0.55), 2.0)
    ph = S.extra["phone"]
    p = vlerp((PHONE[0] + 0.14, PHONE[1] - 0.04, PHONE[2] - 0.12), PHONE, thrust)
    jig = 0.004 * math.sin(t * 23) * (C03_T["e2l006"][0] < t < C03_T["e2l006"][1])
    d = face_dir(C03_EYE[0] - PHONE[0], C03_EYE[1] - PHONE[1])
    S.show(ph, (p[0] + jig, p[1], p[2] + jig), (R(-8), R(4) * math.sin(t * 3), d))
    # 오른날개를 쭉 뻗어 폰을 들이민다, 왼날개는 '봐봐!' 퍼덕
    if t > 0.3:
        HB.look_at(a, head_pt(h), 1.0)
        adele_flap(S, t, C03_T["e2l006"][0], C03_T["e2l006"][1], hz=4.0, amp=30, base=30)
        HB.adele_pose_point(a, "r", p, thrust, look=False)
        a._tilt = R(10) * thrust


def c03_cam(S, t):
    x = ease(lin(t, 0.5, 3.9))
    c0 = Cam(C03_EYE, PHONE, 30, 4.0)
    c1 = Cam(vlerp(C03_EYE, PHONE, 0.25), (PHONE[0], PHONE[1], PHONE[2] + 0.005), 40, 5.6)
    return cam_push(c0, c1, x)


# c04 — 아델 CU(팔걸이 위에서 내려다봄) → 허니 CU: …그거 내 돌이야? / 땅콩. (아삭)
C04_L, C04_T, C04_END = seq(0.7, [("e2l007", 0.0), ("e2l008", 0.6)])
C04_CRUNCH = C04_T["e2l008"][1] + 0.12
C04_WHIP = (C04_T["e2l007"][1] + 0.05, C04_T["e2l007"][1] + 0.3)


def c04_pose(S, t):
    a, h = S.adele, S.honey
    honey_on_couch(S)
    S.expr(h, "deadpan")
    HB.look_at(h, head_pt(a), 0.7)
    # 땅콩 든 손을 '이거?' 하듯 들어 보였다가 → 입으로 → 아삭
    peanut_snack(S, t, h, crunch_times=(C04_CRUNCH,), held=t < C04_CRUNCH)
    if t > C04_CRUNCH:
        chew(S, h, t, 11, 0.4)
    adele_on_arm(S, t)
    # 말 멈추고 땅콩을 봄: 고개 천천히 숙이며 앞으로 (배신당한 얼굴), 몸 떨림, 날개 한쪽 가슴에
    look = ease(lin(t, 0.0, 0.7))
    pn = HB.world_matrix(h.hand_r).translation
    HB.look_at(a, (pn.x, pn.y, pn.z), look)
    a._tilt = R(9) * look
    a._roll = R(1.2) * math.sin(t * 40) * (t > 0.6)
    HB.adele_flip_aim(a, "l", (0.55, -0.6, -0.05), face=(0.2, -1, 0.3), amt=look)
    S.expr(a, {"shock": 1.0} if t < C04_CRUNCH else {"shock": 1.0, "wide": 0.6})
    if t > C04_CRUNCH:   # 아삭 → 날개 털썩, 몸 휘청
        k = ease(lin(t, C04_CRUNCH, C04_CRUNCH + 0.2))
        HB.adele_flip(a, "l", 4, 0, amt=k)
        a._tilt += R(-8) * k


def c04_cam(S, t):
    w = ease(lin(t, *C04_WHIP))
    ac = (A_ARM[0], A_ARM[1], ARM_Z + 0.48)
    adele_cu = Cam((ac[0] - 0.12, ac[1] - 0.62, ac[2] + 0.02), ac, 45, 4.0)
    adele_cu2 = Cam((ac[0] - 0.11, ac[1] - 0.55, ac[2] + 0.01), (ac[0], ac[1], ac[2] + 0.01), 48, 4.0)
    honey_cu = Cam((HONEY_SEAT[0] + 0.17, HONEY_SEAT[1] - 0.64, 0.95), (HONEY_SEAT[0] + 0.02, HONEY_SEAT[1] - 0.02, 0.83), 42, 4.0)
    if w <= 0:
        return cam_push(adele_cu, adele_cu2, ease(lin(t, 0.2, C04_WHIP[0])))
    return cam_push(adele_cu2, honey_cu, w)


# c05 — 마스터: 오늘 밤, 잠복한다! / 난 잔다. / 꽈아아악!
C05_L, C05_T, C05_END = seq(0.2, [("e2l009", 0.0), ("e2l010", 0.2), ("e2l011", 0.25)])


def c05_pose(S, t):
    a, h = S.adele, S.honey
    honey_on_couch(S)
    z0, z1 = C05_T["e2l010"]
    S.expr(h, "sleepy" if t > z0 - 0.3 else "deadpan")
    # 난 잔다: 팔짱 끼고 등받이로 털썩, 고개 옆으로 툭
    dn = ease(lin(t, z1 - 0.2, z1 + 0.4))
    HB.arms_crossed(h, HB.env(t, z0 - 0.4, None))
    HB.lean(h, dn, -14)
    HB.look_at(h, head_pt(a), 0.7 * (1 - dn))
    HB.head(h, turn=38, up=-14, roll=-20, amt=dn)   # 옆(프로필)으로 고개 툭 — 정면 검은 얼굴 덩어리 피함
    s0, s1 = C05_T["e2l009"]
    # 아델: 앞으로 한 발 나와 관객 쪽으로 선언 — 날개를 하늘로 쭉
    # 팔걸이에서 관객 쪽으로 폴짝 뛰어내려 선언 자리로
    jx = lin(t, s0 - 0.15, s0 + 0.3)
    jp = vlerp(A_ARM, (0.18, 1.12), ease(jx))
    S.place(a, jp[0], jp[1], HB._alerp(A_ARM_TURN, face_dir(0.1, -1), ease(jx)),
            ARM_Z * (1 - ease(jx)) + 0.15 * math.sin(math.pi * jx))
    up = HB.env(t, s0 + 0.3, s1 + 0.45, fade=0.15)
    HB.adele_flip_dir(a, "r", (0.35, -0.25, 0.9), amt=up)   # 날개로 하늘(천장)을 찌름
    HB.adele_flip(a, "l", 40, -30, amt=up)
    a._lift += hop(t, s0 + 0.5, 0.3, 0.08)
    S.expr(a, {"angry": 1.0})
    # 난 잔다 듣고 → 홱 돌아 허니 째려봄 (더블테이크)
    if t > z0:
        g = back(lin(t, z0 + 0.3, z0 + 0.5))
        a.root.rotation_euler.z = lerp(face_dir(0.1, -1), face_dir(-1.0, -0.2), g)
        HB.look_at(a, head_pt(h), g)
        HB.adele_pose_hands_on_hips(a, HB.env(t, z0 + 0.35, None, fade=0.15))
    d0, d1 = C05_T["e2l011"]
    if t > d0 - 0.25:   # 꽈아아악! — 관객 쪽으로 돌아 과시 울음 + 퍼덕
        x = back(lin(t, d0 - 0.25, d0 + 0.05))
        a.root.rotation_euler.z = lerp(face_dir(-1.0, -0.2), face_dir(0.15, -1.0), ease(lin(t, d0 - 0.25, d0)))
        adele_display(S, x)
        if t > d0:
            adele_flap(S, t, d0, d1 + 0.5, hz=6, amp=55, base=40)
        S.talk_override(a, 1.0 if d0 < t < d1 else 0.2)
        S.expr(a, {"wide": 1.0})


C05_CAM = Cam((-0.04, -0.62, 0.76), (-0.1, 1.35, 0.5), 33)

# ================================================================= 1막 1장 — 찬장 문 (저녁)
# c06 — 주방 와이드: 득득득 → 찬장 벌컥, 냄비 와르르, 허니 네발로 기어 나와 → 일어서서 흙 털기
#        / 현관문 있잖아! / 문은 너무 쉬워. / 그것도 문이잖아! 찬장 문!
C06_BURST = 1.5
C06_L, C06_T, C06_END = seq(3.25, [("e2l012", 0.0), ("e2l013", 0.25), ("e2l014", 0.25)])
ADELE_K = (1.0, -0.02)
HONEY_K = (1.46, 0.3)
H_K_TURN = face_dir(-1.0, -0.55)      # 허니 → 아델 쪽 + 카메라 3/4
A_K_TURN = face_dir(1.0, -0.6)
DOOR_PT = (-2.4, 0.55, 0.9)            # 현관문 (왼쪽 벽)
CAB_PT = (1.75, -0.02, 0.4)            # 찬장 문


def honey_emerge(S, t, t0, t1):
    """찬장 속 구멍에서 네발로 기어올라 문밖으로 → (t1 뒤) 두 발로 일어선다."""
    h = S.honey
    x = lin(t, t0, t1)
    turn = face_dir(-1, 0)
    if x <= 0:
        S.place(h, 2.45, 0.265, turn, -0.5)
        HB.dig(h, 1.0, 0.0)
        return
    p = vlerp((2.42, 0.265, -0.4), (2.2, 0.265, 0.12), ease(lin(x, 0, 0.45)))
    if x > 0.45:
        p = vlerp((2.2, 0.265, 0.12), (HONEY_K[0], HONEY_K[1], 0.0), ease(lin(x, 0.45, 1.0)))
    stand = ease(lin(t, t1 + 0.05, t1 + 0.55))
    tt = lerp(turn, H_K_TURN, ease(lin(t, t1 + 0.4, t1 + 0.8)))
    S.place(h, p[0], p[1], tt, p[2])
    HB.dig(h, 1.0 - stand, t * (1.0 if x < 1 else 0.0), hz=3.0)
    if 0 < x < 1:
        h.root.location.z += 0.01 * abs(math.sin(t * 16))


def c06_pose(S, t):
    k = K()
    a, h = S.adele, S.honey
    # 찬장 문 벌컥
    o = 0.0 if t < C06_BURST else back(lin(t, C06_BURST, C06_BURST + 0.18), 3.0)
    o = min(o, 1.08) - 0.08 * wobble(t, 3.0, 1.0, 4.0, C06_BURST + 0.18)
    k.cab(S, o)
    if t < C06_BURST:
        k.cab(S, 0.025 * abs(math.sin(t * 22)) * (t > 0.2))
    k.pots_spill(S, t, C06_BURST + 0.02)
    t_up = C06_BURST + 1.9
    honey_emerge(S, t, C06_BURST + 0.35, t_up)
    honey_dirt(S)
    S.expr(h, "deadpan")
    if t > t_up + 0.5:
        # 일어서서 가슴 흙 탁탁 (오른손) → 아델 봄
        brush = HB.env(t, t_up + 0.55, t_up + 1.3, fade=0.15)
        bx = 0.02 * math.sin(t * 22)
        HB.reach(h, "r", (-0.02 + bx, -0.16, 0.22), pole=(1.0, 0.3, -0.6), amt=brush)
        HB.look_at(h, head_pt(a), HB.env(t, t_up + 0.6, None))
        q0, q1 = C06_T["e2l013"]
        HB.shrug(h, HB.env(t, q0 + 0.1, q1 + 0.1, fade=0.15) * 0.7)   # 문은 너무 쉬워 (어깨 으쓱)
        u0, u1 = C06_T["e2l014"]
        HB.hands_on_hips(h, HB.env(t, u1 - 0.3, None))
    if t > C06_BURST + 1.0:
        S.show(S.extra["dirt_spill"], (1.75, 0.265, 0.0))
    # 아델: 고개 갸웃 갸웃 → 펄쩍 → 현관 가리킴 → 찬장 문 가리킴
    S.place(a, ADELE_K[0], ADELE_K[1], A_K_TURN)
    gy = 18 * ease(lin(t, 0.3, 0.55)) - 36 * ease(lin(t, 0.85, 1.1))
    if t < C06_BURST:
        HB.head(a, roll=gy, turn=12)
    else:
        HB.look_at(a, head_pt(h), 0.9)
    jump = hop(t, C06_BURST + 0.03, 0.35, 0.14)
    a._lift += jump
    a._tilt = R(-12) * (C06_BURST < t < C06_BURST + 0.6)
    S.expr(a, "neutral" if t < C06_BURST else ("shock" if t < C06_T["e2l012"][0] else "angry"))
    HB.adele_pose_flail(a, t, HB.env(t, C06_BURST, C06_BURST + 0.9, fade=0.1), hz=6)
    s0, s1 = C06_T["e2l012"]
    if s0 - 0.25 < t < s1 + 0.35:   # 현관문 있잖아! — 몸 틀어 왼쪽(현관)을 쭉 가리킴
        x = back(lin(t, s0 - 0.25, s0 + 0.05)) * (1 - ease(lin(t, s1, s1 + 0.35)))
        a.root.rotation_euler.z = lerp(A_K_TURN, face_dir(-0.5, -1.0), x)
        HB.adele_pose_point(a, "l", DOOR_PT, x)
    q0, q1 = C06_T["e2l013"]
    if q0 < t < q1:   # 허니 말 듣는 동안 날개 허리
        HB.adele_pose_hands_on_hips(a, HB.env(t, q0, q1 + 0.1))
    u0, u1 = C06_T["e2l014"]
    if t > u0 - 0.2:   # 그것도 문이잖아! 찬장 문! — 찬장 문을 날개로 찌르듯
        x = back(lin(t, u0 - 0.2, u0 + 0.05))
        HB.adele_pose_point(a, "r", CAB_PT, x, look=False)
        a._lift += hop(t, u0 + 1.0, 0.25, 0.05)
        HB.adele_step(S, a, (t - u0) * 2 * math.pi * 3.0, amp=0.6 * HB.env(t, u0 + 0.8, u1, fade=0.1), flips=False)


C06_CAM = Cam((1.0, -1.4, 0.62), (1.3, 0.2, 0.42), 26)   # 아델(왼쪽) 프레임 안으로

# c07 — 시각 개그: 허니가 찬장 문으로 걸어가 두 손으로 문 모서리를 잡고 → 경첩째 뜯어 → 어깨 너머 뒤로 휙
#        → 손 탁탁 털고 다시 아델을 봄 (대사 없음)
C07_TURN = (0.25, 1.15)
C07_BITE = 1.35       # (이제 '잡기')
C07_RIP = 1.75
C07_TOSS = (2.05, 2.75)
C07_BACK = (3.05, 3.75)
C07_END = 6.2
DOOR_LAND = (1.05, 0.95, 0.02)
H07 = (1.36, 0.02)                   # 문 끝(1.55,-0.08) 왼쪽 옆에 섬
H07_TURN = face_dir(1.0, -0.35)


def c07_door(S, t):
    """찬장 문 위치 (시간에 따라). 반환: 경첩 오브젝트."""
    k = K()
    if t < C07_RIP:
        return k.cab(S, 1.0)
    if t < C07_TOSS[0]:
        y = ease(lin(t, C07_RIP, C07_RIP + 0.2))
        base = (1.983, 0.04, 0.0)
        return k.cab(S, loc=(base[0] - 0.12 * y, base[1] - 0.06 * y, 0.05 * y), rot=(R(4) * y, R(-6) * y, R(105) + R(10) * y))
    u = lin(t, *C07_TOSS)
    p0 = (1.983 - 0.12, 0.04 - 0.06, 0.05)
    p = vlerp(p0, DOOR_LAND, ease(u) if u < 1 else 1)
    zz = p[2] + 0.75 * math.sin(math.pi * min(1, u)) if u < 1 else 0.0
    spin = min(1, u)
    rot = (R(25) * math.sin(math.pi * spin), R(90) * ease(spin), R(115) + R(265) * spin)
    if u >= 1:
        rot = (0, R(90), R(380))
        zz = 0.02 + 0.012 * abs(math.sin((t - C07_TOSS[1]) * 20)) * math.exp(-(t - C07_TOSS[1]) * 8)
    return k.cab(S, loc=(p[0], p[1], zz), rot=rot)


def c07_pose(S, t):
    k = K()
    a, h = S.adele, S.honey
    honey_dirt(S)
    S.show(S.extra["dirt_spill"], (1.75, 0.265, 0.0))
    k.pots_spill(S, 10.0, 0.0)
    hinge = c07_door(S, t)
    # 허니: 아델 보던 자세에서 천천히 문 쪽으로 걸어가 섬 → 다 던지고 다시 아델 쪽으로 돌아섬
    if t < C07_BACK[0]:
        HB.walk(S, h, HONEY_K, H07, C07_TURN[0], C07_TURN[1], t, rate=1.6, turn_to=H07_TURN, turn_from=H_K_TURN)
    else:
        S.place(h, H07[0], H07[1], HB._alerp(H07_TURN, H_K_TURN, ease(lin(t, *C07_BACK))))
    S.expr(h, "deadpan")
    # 잡기: 두 손으로 문 끝 모서리 → 뜯을 때 뒤로 젖힘 → 던질 때 머리 위로 휘둘러 놓음
    hm = HB.world_matrix(hinge)
    grip = HB.env(t, C07_BITE - 0.25, C07_TOSS[0] + 0.3, fade=0.2, fade_out=0.1)
    yank = back(lin(t, C07_RIP, C07_RIP + 0.15)) * (1 - ease(lin(t, C07_TOSS[0], C07_TOSS[0] + 0.2)))
    HB.lean(h, yank, -12)
    for side, z in (("l", 0.3), ("r", 0.46)):
        p = hm @ Vector((0.0, 0.43, z))
        HB.reach(h, side, HB._hips_local(h, p), pole=(0.8, 0.4, -0.8), amt=grip)
    fl = math.sin(math.pi * lin(t, C07_TOSS[0] + 0.1, C07_TOSS[0] + 0.75))
    for side in ("l", "r"):
        HB.arm(h, side, 165, 20, 25, amt=fl * (t > C07_TOSS[0]))
    HB.lean(h, fl, -10)
    if t < C07_BACK[0]:
        door_c = hm @ Vector((0.0, 0.22, 0.38))
        HB.look_at(h, (door_c.x, door_c.y, door_c.z), HB.env(t, C07_TURN[1] - 0.3, C07_TOSS[0] + 0.3))
    # 다시 아델: 손바닥 탁탁 털기 → 무표정으로 아델 응시
    clap = HB.env(t, C07_BACK[1] + 0.1, C07_BACK[1] + 1.0, fade=0.12)
    cx = 0.025 * abs(math.sin((t - C07_BACK[1]) * 14))
    HB.reach(h, "l", (-0.02 - cx, -0.17, 0.2), pole=(1.0, 0.3, -0.6), amt=clap)
    HB.reach(h, "r", (0.02 + cx, -0.17, 0.2), pole=(1.0, 0.3, -0.6), amt=clap)
    HB.look_at(h, head_pt(a), HB.env(t, C07_BACK[0] + 0.2, None))
    HB.hands_on_hips(h, HB.env(t, C07_BACK[1] + 1.1, None))
    # 아델: 입 쩍 → 문 날아가는 걸 고개로 따라감 → 문 떨어진 곳 홱 → 다시 허니 (더블테이크)
    S.place(a, ADELE_K[0], ADELE_K[1], A_K_TURN)
    HB.adele_pose_point(a, "r", CAB_PT, 1.0 - ease(lin(t, 0.0, 0.35)), look=False)
    gasp = ease(lin(t, C07_RIP, C07_RIP + 0.1))
    S.expr(a, {"shock": gasp, "angry": 1 - gasp})
    S.talk_override(a, 0.55 * gasp)
    a._tilt = R(-10) * gasp
    a._lift += hop(t, C07_TOSS[1], 0.2, 0.05)
    tgt = head_pt(h)
    if C07_TOSS[0] < t < C07_TOSS[1] + 0.55:
        dp = hm.translation
        tgt = (dp.x, dp.y, dp.z + 0.3)
    HB.look_at(a, tgt, 1.0)
    HB.adele_flip_aim(a, "l", (0.5, -0.65, 0.2), face=(0.2, -1, 0.3), amt=gasp * 0.9)   # 날개로 입(부리) 가림
    HB.adele_flip_aim(a, "r", (0.5, -0.65, 0.12), face=(0.2, -1, 0.3), amt=gasp * 0.9)


C07_CAM = Cam((0.82, -1.62, 0.6), (1.25, 0.3, 0.45), 27)


def apt_aftermath(S):
    """c07 이후 아파트 연속성: 뜯긴 찬장 문(바닥), 쏟아진 냄비, 흙 자국."""
    k = K()
    k.cab(S, loc=DOOR_LAND, rot=(0, R(90), R(380)))
    k.pots_spill(S, 10.0, 0.0)
    S.show(S.extra["dirt_spill"], (1.75, 0.265, 0.0))


# c08 — 아델 어깨 너머 → 허니: 지하실부터 거실까지 파는 중. / 어디로 파는지는 알고?! / 몰라. 파면 나와.
C08_L, C08_T, C08_END = seq(0.3, [("e2l015", 0.0), ("e2l016", 0.2), ("e2l017", 0.3)])
H08 = H07
H08_TURN = face_dir(-1.0, -0.7)
A08 = (ADELE_K[0] - 0.05, ADELE_K[1] - 0.02)


def c08_pose(S, t):
    apt_aftermath(S)
    a, h = S.adele, S.honey
    S.place(h, H08[0], H08[1], H08_TURN)
    honey_dirt(S)
    S.expr(h, "deadpan")
    HB.look_at(h, head_pt(a), 0.85)
    s0, s1 = C08_T["e2l015"]
    # '지하실부터' 발밑을 가리켰다가 → '거실까지' 거실 쪽으로 팔 쓱
    HB.point(h, "r", (H08[0] - 0.1, H08[1] - 0.25, 0.0), HB.env(t, s0 + 0.1, s0 + 1.1, fade=0.2), look=False)
    HB.point(h, "l", (-1.0, 1.2, 0.5), HB.env(t, s0 + 1.1, s1 + 0.2, fade=0.2), look=False)
    # 흙 털기 (머리 부르르) — 대사 사이
    sh = wobble(t, 7.0, 18.0, 5.0, s1 + 0.05) * (t < C08_T["e2l016"][1])
    h.neck.rotation_euler.z += R(sh)
    q0, q1 = C08_T["e2l017"]
    HB.shrug(h, HB.env(t, q0 + 0.15, None, fade=0.2))   # 몰라. 파면 나와. (으쓱)
    S.place(a, A08[0], A08[1], face_dir(1.0, -0.1))
    S.expr(a, {"angry": 1.0})
    HB.look_at(a, head_pt(h), 1.0)
    HB.adele_pose_hands_on_hips(a, HB.env(t, 0.2, C08_T["e2l016"][0]))
    u0, u1 = C08_T["e2l016"]
    HB.adele_pose_flail(a, t, HB.env(t, u0, u1, fade=0.12))
    a._lift += hop(t, u0 + 0.05, 0.3, 0.07)
    if t > q1:
        S.expr(a, {"deadpan": 0.6, "angry": 0.4})
        HB.adele_pose_arms_crossed(a, HB.env(t, q1, None))


def c08_cam(S, t):
    c0 = Cam((0.6, -0.78, 0.78), (1.3, 0.04, 0.4), 30, 5.0)
    c1 = Cam((0.7, -0.66, 0.76), (1.33, 0.03, 0.42), 36, 5.0)
    return cam_push(c0, c1, ease(lin(t, C08_T["e2l017"][0] - 0.2, C08_T["e2l017"][1])))


# c09 — 창문 와이드: 래리 등장 (박수) / 하이, 룸메이트들! / 제4조! / 노크하면 박수를 못 받잖아.
C09_WIN = 0.3
C09_POP = (0.5, 0.85)
C09_L, C09_T, C09_END = seq(2.0, [("e2l018", 0.0), ("e2l019", 0.25), ("e2l020", 0.25)])
SILL = (1.15, 2.6, 0.72)
ADELE_W = (1.5, 1.98)
A_W_TURN = face_dir(-1.0, -0.3)
LARRY_HEAD_W = (1.15, 2.35, 1.0)


def larry_sill(S, t, pop):
    """창턱에 걸터앉은 래리(상반신을 들이밂). pop 0..1 = 밖에서 쑥."""
    L = S.larry
    x, y, z = SILL
    y = lerp(3.15, 2.42, pop)          # 창턱 안쪽 끝까지 들어와 앉음 (유리 뒤로 숨지 않게)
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


def c09_pose(S, t):
    apt_aftermath(S)
    a, h = S.adele, S.honey
    S.SA.open_window(S.sd, min(1.0, back(lin(t, C09_WIN, C09_WIN + 0.3))))
    pop = back(lin(t, *C09_POP), 2.2)
    L = larry_sill(S, t, pop)
    s0, s1 = C09_T["e2l018"]
    hi = back(lin(t, C09_POP[1], C09_POP[1] + 0.3)) * (1 - ease(lin(t, s1, s1 + 0.4)))
    larry_arms(S, up=95 * hi, spread=50 * hi)      # 짜잔! (박수 받는 등장 포즈)
    L.neck.rotation_euler.z = R(10) * math.sin(t * 2.5)
    q0, q1 = C09_T["e2l020"]
    if t > q0 - 0.2:   # 당연하다는 듯 어깨 으쓱 + 관객 쪽 윙크 각
        sh = math.sin(math.pi * lin(t, q0, q0 + 0.7))
        larry_arms(S, up=35 * sh, spread=40 * sh)
    # 허니: 흘끗 → 팔짱
    S.place(h, H08[0], H08[1], lerp(H08_TURN, face_dir(-0.2, 1.0), ease(lin(t, 0.9, 1.5))))
    honey_dirt(S)
    S.expr(h, "deadpan")
    HB.look_at(h, LARRY_HEAD_W, HB.env(t, 1.0, None))
    HB.arms_crossed(h, HB.env(t, 1.6, None))
    # 아델: 휙 돌아봄 → 창 밑으로 쿵쿵 진군 → 날개로 삿대질
    a0 = A08
    m0, m1 = 2.0, C09_T["e2l019"][0] - 0.05
    if t < m0:
        S.place(a, a0[0], a0[1], lerp(face_dir(1, -0.1), face_dir(0.4, 1.0), back(lin(t, 0.7, 0.95))))
        S.expr(a, {"shock": 1.0})
        HB.look_at(a, LARRY_HEAD_W, HB.env(t, 0.75, None, fade=0.12))
        HB.adele_pose_flail(a, t, HB.env(t, 0.8, 1.7, fade=0.12))
    else:
        HB.adele_walk(S, a, a0, ADELE_W, m0, m1, t, rate=3.4, turn_to=A_W_TURN, turn_from=face_dir(0.4, 1.0))
        S.expr(a, {"angry": 1.0})
        u0, u1 = C09_T["e2l019"]
        x = back(lin(t, u0, u0 + 0.25)) * (1 - ease(lin(t, u1, u1 + 0.3)))
        HB.look_at(a, LARRY_HEAD_W, HB.env(t, m1 - 0.3, None))
        HB.adele_pose_point(a, "l", LARRY_HEAD_W, x, look=False)
        if t > u1:
            HB.adele_pose_hands_on_hips(a, HB.env(t, u1 + 0.1, None))
        if t > q1:
            S.expr(a, {"angry": 0.5, "deadpan": 0.5})


def C09_CAM(S, t):
    """허니(오른쪽 앞, 등) 너머로 창문 → 래리 '하이' 직전 창문/아델 쪽으로 푸시인."""
    c0 = Cam((1.02, -1.35, 0.9), (1.25, 1.6, 0.8), 34)
    c1 = Cam((0.7, -0.2, 0.95), (1.3, 2.05, 0.82), 30)     # 허니 머리 프레임 밖, 아델 시선 확보 (안락의자 왼쪽)
    return cam_push(c0, c1, ease(lin(t, 1.7, 2.7)))

# c10 — 투샷 아델/래리: 너지? 택배 도둑. / 모욕이야… / 나도 털렸어! 고스트페퍼 핫소스! / 자작극이야!
C10_L, C10_T, C10_END = seq(0.25, [("e2l021", 0.0), ("e2l022", 0.25), ("e2l023", 0.2), ("e2l024", 0.2)])


def c10_pose(S, t):
    apt_aftermath(S)
    a = S.adele
    S.SA.open_window(S.sd, 1.0)
    L = larry_sill(S, t, 1.0)
    # 모욕이야: 가슴에 손(오른손) / 털렸어!: 두 팔 휘두름
    m0, m1 = C10_T["e2l022"]
    hurt = ease(lin(t, m0, m0 + 0.3)) * (1 - ease(lin(t, m1 - 0.2, m1 + 0.1)))
    larry_arms(S, up=45 * hurt, spread=-25 * hurt, side="r")
    L.neck.rotation_euler.x += R(-12) * hurt
    n0, n1 = C10_T["e2l023"]
    if n0 < t < n1 + 0.2:
        f = math.sin((t - n0) * 2 * math.pi * 2.2)
        larry_arms(S, up=60 + 25 * f, spread=40 - 20 * f)
        L.root.location.z += 0.02 * abs(f)
    S.place(a, ADELE_W[0], ADELE_W[1], A_W_TURN)
    HB.look_at(a, LARRY_HEAD_W, 1.0)
    S.expr(a, {"angry": 1.0})
    s0, s1 = C10_T["e2l021"]
    x = back(lin(t, s0, s0 + 0.2)) * (1 - ease(lin(t, s1, s1 + 0.3)))
    HB.adele_pose_point(a, "l", LARRY_HEAD_W, x, look=False)          # 너지?
    HB.adele_pose_arms_crossed(a, HB.env(t, s1 + 0.1, n0 + 0.1))        # 모욕이야 — 팔짱 끼고 의심
    HB.adele_pose_hands_on_hips(a, HB.env(t, n0 + 0.1, C10_T["e2l024"][0] - 0.1))
    j0, j1 = C10_T["e2l024"]
    if t > j0 - 0.15:   # 자작극이야! — 펄쩍 + 양 날개
        a._lift += hop(t, j0 - 0.1, 0.35, 0.12)
        a._tilt = R(-8)
        adele_flap(S, t, j0 - 0.1, j1 + 0.3, hz=6, amp=55, base=40)
    if n0 < t < n1:   # 래리 하소연 듣는 동안 의심의 눈초리 (고개 갸웃)
        S.expr(a, {"deadpan": 0.7, "angry": 0.3})
        a.head.rotation_euler.y += R(10)


C10_CAM = Cam((0.88, 0.62, 0.66), (1.36, 2.2, 0.76), 28, 5.0)

# c11 — 판매 (래리 바닥으로 내려와 두 발로 섬): 그래서 팝니다. 초인종 카메라. / 살게. 두 번째로 예쁜 돌.
C11_L, C11_T, C11_END = seq(0.25, [("e2l025", 0.0), ("e2l026", 0.45)])
LARRY_F = (1.38, 1.95)          # 래리 바닥 자리 (라디에이터 앞)
ADELE_F = (0.86, 1.86)
BAG_F = (1.68, 2.1, 0.0)
PEB_F = (1.1, 1.86)
L_F_TURN = face_dir(-1.0, -0.55)
A_F_TURN = face_dir(1.0, -0.45)


def larry_floor(S, turn=None):
    return larry_up(S, LARRY_F[0], LARRY_F[1], L_F_TURN if turn is None else turn)


def c11_pose(S, t):
    apt_aftermath(S)
    a = S.adele
    S.SA.open_window(S.sd, 0.8)
    L = larry_floor(S)
    S.show(S.extra["trash_bag"], BAG_F, (0, 0, R(20)))
    # 봉투 뒤적 → 카메라 꺼내 짠! (오른손, 관객 쪽으로 들어 보임)
    dig = math.sin(math.pi * lin(t, 0.0, 1.0))
    L.root.rotation_euler.z += R(-70) * dig
    present = back(lin(t, 1.05, 1.35))
    larry_arms(S, up=55 * present, spread=-10 * present, side="r")
    if t > 1.0:
        S.show(S.extra["doorbell"], (0, -0.015, 0.03), (R(80), 0, R(180)), parent=L.hand_r)
    # 아델: 날개 뒤로 모으고 공손히 허리 숙여 부리로 돌을 바닥에 밀어 내밀기
    S.place(a, ADELE_F[0], ADELE_F[1], A_F_TURN)
    b0, b1 = C11_T["e2l026"]
    S.expr(a, {"smug": 0.6} if t > b0 else {"neutral": 1.0})
    HB.look_at(a, (LARRY_F[0], LARRY_F[1], 0.4), 0.8)
    bow = ease(lin(t, b0 - 0.6, b0 - 0.25)) * (1 - ease(lin(t, b0 + 0.1, b0 + 0.45)))
    a._tilt = R(40) * bow
    HB.adele_flip(a, "l", 25, -55, amt=max(bow, 0.0))
    HB.adele_flip(a, "r", 25, -55, amt=max(bow, 0.0))
    HB.head(a, up=-25, amt=bow)
    if t > b0 - 0.4:
        push = ease(lin(t, b0 - 0.4, b0 - 0.1))
        S.show(S.extra["pebble2"], (lerp(ADELE_F[0] + 0.14, PEB_F[0], push), lerp(ADELE_F[1] - 0.06, PEB_F[1], push), 0.012),
               (0, 0, R(30)))
    if t > b0 + 0.45:   # 돌 내밀고 날개로 '자, 보세요' (손바닥 위로)
        HB.adele_pose_shrug(a, HB.env(t, b0 + 0.45, None) * 0.7)


C11_CAM = Cam((1.04, 0.62, 0.5), (1.12, 1.95, 0.34), 30, 5.0)

# c12 — 감정: 앞니로 깨물어 → 멈칫 / …이거 내가 너한테 판 돌인데. / 그러니까 정품이지. / …거래.
C12_BITE = (0.55, 1.0)
C12_L, C12_T, C12_END = seq(1.35, [("e2l027", 0.0), ("e2l028", 0.25), ("e2l029", 0.35)])


def c12_pose(S, t):
    apt_aftermath(S)
    a = S.adele
    S.SA.open_window(S.sd, 0.8)
    L = larry_floor(S)
    S.show(S.extra["trash_bag"], BAG_F, (0, 0, R(20)))
    g0, g1 = C12_T["e2l029"]
    slide = ease(lin(t, g0, g0 + 0.5))
    S.show(S.extra["doorbell"], (lerp(LARRY_F[0] - 0.14, ADELE_F[0] + 0.2, slide), lerp(LARRY_F[1] - 0.12, ADELE_F[1] - 0.12, slide),
                                 0.012), (R(-90), 0, R(70)))
    # 왼손: 돌을 입으로 (앞니로 깨물어 감정)
    lift = ease(lin(t, 0.05, 0.45)) * (1 - ease(lin(t, C12_T["e2l027"][1], C12_T["e2l027"][1] + 0.4)))
    larry_arms(S, up=60 * lift, spread=30 * lift, side="l")
    L.neck.rotation_euler.x += R(8) * lift
    from mathutils import Vector as V
    mw = HB.world_matrix(L.head)
    mouth = mw @ V((0.0, -0.11, -0.03))
    held = vlerp((LARRY_F[0] - 0.1, LARRY_F[1] - 0.1, 0.25), tuple(mouth), lift)
    S.show(S.extra["pebble2"], held, (0, 0, R(30)))
    bite = 1.0 if (C12_BITE[0] < t < C12_BITE[1] and int((t - C12_BITE[0]) * 10) % 2 == 0) else 0.0
    q0, q1 = C12_T["e2l027"]
    if t < q0:
        S.talk_override(L, 0.15 + 0.45 * bite)
    # 멈칫: 고개만 아델에게 → 굳음
    L.neck.rotation_euler.z += R(-15) * ease(lin(t, 1.0, 1.12))
    if t > g0 - 0.1:   # 거래: 어깨 축 처짐
        L.root.location.z -= 0.015 * ease(lin(t, g0 - 0.1, g0 + 0.2))
        larry_arms(S, up=-10 * ease(lin(t, g0 - 0.1, g0 + 0.2)))
    S.place(a, ADELE_F[0], ADELE_F[1], A_F_TURN)
    HB.look_at(a, (LARRY_F[0], LARRY_F[1], 0.45), 0.9)
    w0, w1 = C12_T["e2l028"]
    S.expr(a, {"smug": 1.0} if t > w0 - 0.2 else {"neutral": 1.0})
    HB.adele_pose_hands_on_hips(a, HB.env(t, w0 - 0.1, g1 + 0.1))   # 그러니까 정품이지 (당당)
    if t > w0:
        HB.head(a, up=14, turn=-10, amt=ease(lin(t, w0, w0 + 0.3)))
    if t > g1:   # 이겼다: 제자리 뒤뚱 승리 춤 + 날개 파닥
        HB.adele_step(S, a, (t - g1) * 2 * math.pi * 3.0, amp=1.0)
        HB.adele_pose_wave(a, "r", t, HB.env(t, g1, None, fade=0.15), hz=3.0)
        HB.adele_pose_wave(a, "l", t + 0.2, HB.env(t, g1, None, fade=0.15), hz=3.0)


def c12_cam(S, t):
    c0 = Cam((1.2, 1.25, 0.5), (1.36, 1.95, 0.42), 40, 4.0)
    c1 = Cam((1.06, 0.55, 0.5), (1.1, 1.92, 0.36), 32, 5.0)
    return cam_push(c0, c1, ease(lin(t, C12_T["e2l028"][0] - 0.35, C12_T["e2l028"][0])))


# ================================================================= 1막 2장 — 1일차 영상 (밤)
# c13 — 노트북 인서트: 야간투시 16배속 → 해 뜸 → '돌'이 옮겨감 / 아무도 없잖아. / 돌이 움직였어.
C13_L, C13_T, C13_END = seq(1.25, [("e2l030", 0.0), ("e2l031", 0.6)])
LAPTOP = (-0.9, 0.78, TABLE_Z)
ADELE_SEAT = (-1.12, 1.58)


def couch_night(S, t):
    """노트북 앞 소파: 둘 다 앉아 노트북을 봄 (아델 왼쪽 자리, 허니 오른쪽 자리)."""
    apt_aftermath(S)
    lap = S.extra["laptop"]
    S.show(lap["root"], LAPTOP, (0, 0, R(180)))
    lap["lid"].rotation_euler = (R(-15), 0, 0)
    g = S.extra["screen_glow"]
    S.show(g, (LAPTOP[0], LAPTOP[1] - 0.06, LAPTOP[2] + 0.13), (R(90), 0, 0))
    g.data.energy = 2.5
    h = honey_on_couch(S, turn=R(-6), x=-0.6)
    HB.adele_sit_at(S, S.adele, ADELE_SEAT[0], ADELE_SEAT[1], COUCH_Z, R(10))
    scr = (LAPTOP[0], LAPTOP[1] + 0.05, LAPTOP[2] + 0.12)
    HB.look_at(h, scr, 0.9)
    HB.look_at(S.adele, scr, 0.9)
    return scr


def c13_pose(S, t):
    k = K()
    couch_night(S, t)
    k.laptop_frame(S, min(15, int(t / 3.0 * 15)))
    a, h = S.adele, S.honey
    S.expr(a, "angry")
    S.expr(h, "deadpan")
    HB.arms_crossed(h, 1.0)
    HB.adele_pose_arms_crossed(a, HB.env(t, 0.2, C13_T["e2l030"][0]))
    s0, s1 = C13_T["e2l030"]
    HB.adele_pose_shrug(a, HB.env(t, s0, s1 + 0.1))     # 아무도 없잖아 (날개 펼쳐 으쓱)
    q0, q1 = C13_T["e2l031"]
    HB.point(h, "r", (LAPTOP[0] + 0.02, LAPTOP[1] - 0.05, LAPTOP[2] + 0.12), HB.env(t, q0, None), look=False)


def c13_cam(S, t):
    c0 = Cam((-0.9, 1.12, 0.86), (-0.9, 0.66, 0.53), 32, 2.8)
    c1 = Cam((-0.92, 0.86, 0.6), (-0.92, 0.675, 0.538), 55, 2.8)   # 화면 속 '돌' 쪽으로
    return cam_push(c0, c1, ease(lin(t, C13_T["e2l031"][0] - 0.3, C13_T["e2l031"][1] + 0.2)))


# c14 — 아델 CU 푸시인 (화면 빛 받은 흰 눈테): …그거 내 돌이야?
C14_L, C14_T, C14_END = seq(1.4, [("e2l032", 0.0)])


def c14_pose(S, t):
    k = K()
    couch_night(S, t)
    k.laptop_frame(S, 15)
    a = S.adele
    S.expr(a, {"shock": 1.0, "wide": 0.3})
    x = ease(lin(t, 0, 1.2))
    a._tilt = lerp(a._tilt, R(10), x)                       # 화면 쪽으로 천천히 몸을 뺌
    a._roll = R(1.0) * math.sin(t * 38) * (t > 1.2)
    HB.head(a, up=-18, roll=4, amt=x)
    HB.adele_flip_aim(a, "l", (0.5, -0.6, 0.15), face=(0.2, -1, 0.3), amt=x)   # 날개로 가슴 움켜쥠
    S.expr(S.honey, "deadpan")
    HB.arms_crossed(S.honey, 1.0)


def c14_cam(S, t):
    c0 = Cam((-1.05, 0.55, 0.92), (-1.1, 1.55, 0.92), 35, 3.5)
    c1 = Cam((-1.08, 0.98, 0.95), (-1.12, 1.56, 0.95), 55, 3.5)
    return cam_push(c0, c1, ease(lin(t, 0.2, C14_T["e2l032"][0] + 0.5)))


# c15 — 상자 오디션 (고정 와이드, 점프컷 느낌): ① 작은 상자 뒤뚱 ② 냉장고 상자 쏙 + …꽈악 ③ 깨지기 쉬움 딱 맞음 → 눈 번쩍
C15_J1, C15_J2 = 2.45, 4.95
C15_L, C15_T, C15_END = seq(C15_J1 + 1.25, [("e2l033", 0.0)])
C15_END = 7.0
BOX_SPOT = (-0.1, -0.05)


def c15_pose(S, t):
    k = K()
    apt_aftermath(S)
    a, h = S.adele, S.honey
    # 허니: 뒤 소파에서 팔짱 끼고 심사위원처럼 관람
    honey_on_couch(S, turn=R(-4), x=-0.6)
    HB.arms_crossed(h, 1.0)
    S.expr(h, "deadpan")
    HB.look_at(h, (a.root.location.x if t < C15_J1 else BOX_SPOT[0], BOX_SPOT[1], 0.4), 0.8)
    if t < C15_J1:   # ① 작은 상자 입고 화면을 가로질러 두발 뒤뚱 (머리·발만 나옴)
        HB.adele_walk(S, a, (-0.85, -0.15), (0.75, -0.05), 0.1, C15_J1 - 0.1, t, rate=3.6, flips=False)
        b = S.extra["box_small"]
        rr = a.root.rotation_euler.z
        S.show(b, (a.root.location.x, a.root.location.y, 0.17), (0, a._roll * 1.5, rr))
        S.expr(a, {"angry": 1.0})
        HB.adele_flip(a, "l", 0, 0)
        HB.adele_flip(a, "r", 0, 0)
    elif t < C15_J2:   # ② 냉장고 상자: 폴짝 → 쏙 사라짐 → 상자 흔들
        fb = S.extra["box_fridge"]
        wob = wobble(t, 4.0, R(4), 3.0, C15_J1 + 0.75)
        S.show(fb, (BOX_SPOT[0], BOX_SPOT[1], 0.0), (wob, 0, R(4)))
        u = lin(t, C15_J1 + 0.2, C15_J1 + 0.75)
        if u < 1:
            x = ease(lin(u, 0.0, 0.55))
            px, py = lerp(BOX_SPOT[0] - 0.6, BOX_SPOT[0], x), lerp(BOX_SPOT[1] - 0.05, BOX_SPOT[1], x)
            z = 1.25 * math.sin(math.pi / 2 * u / 0.5) if u < 0.5 else 1.25 * (1 - ((u - 0.5) / 0.5) ** 2)
            S.place(a, px, py, face_dir(1, 0.1), max(0.0, z))
            S.expr(a, {"angry": 1.0})
            HB.adele_flip(a, "l", 150, 10)        # 다이빙: 두 날개 머리 위로
            HB.adele_flip(a, "r", 150, 10)
            a._tilt = R(25) * math.sin(math.pi * u)
    else:   # ③ 깨지기 쉬움: 딱 맞음, 구멍 속 눈 번쩍
        gb = S.extra["box_fragile"]
        land = back(lin(t, C15_J2, C15_J2 + 0.2))
        S.show(gb, (BOX_SPOT[0], BOX_SPOT[1], 0.25 * (1 - land)), (0, 0, R(3)))
        on = back(lin(t, C15_J2 + 0.65, C15_J2 + 0.8), 2.5)
        bl = 1.0 if C15_J2 + 1.3 < t < C15_J2 + 1.42 else 0.0
        k.fragile_eyes(S, on, blink=bl, look=(0.0, 0.0))


C15_CAM = Cam((-0.12, -1.85, 0.8), (-0.18, 0.4, 0.52), 31)   # 조금 더 타이트: 소파 위 허니 판정단 + 상자 크게

# c16 — 투샷 상자/허니: 오늘은 내가 미끼다. / 펭귄이 상자에? / 펭귄은 원래 포장돼 나와. (턱시도를 툭)
C16_L, C16_T, C16_END = seq(0.25, [("e2l034", 0.0), ("e2l035", 0.25), ("e2l036", 0.25)])
BOX16 = (0.0, 0.95)


def c16_pose(S, t):
    k = K()
    apt_aftermath(S)
    a, h = S.adele, S.honey
    honey_on_couch(S, turn=R(22))
    S.expr(h, "deadpan")
    HB.look_at(h, (BOX16[0], BOX16[1], 0.5), 0.9)
    q0, q1 = C16_T["e2l035"]
    # 앉은 팔짱은 정면에서 T 실루엣 → 손은 무릎(sit 기본) 으로 느긋하게 심드렁
    HB.point(h, "r", (BOX16[0], BOX16[1], 0.45), HB.env(t, q0, q1 + 0.15), look=False)   # 펭귄이 상자에?
    gb = S.extra["box_fragile"]
    s0, s1 = C16_T["e2l034"]
    talk = s0 < t < s1
    bounce = 0.015 * abs(math.sin((t - s0) * 18)) if talk else 0.0
    p0, p1 = C16_T["e2l036"]
    lift = ease(lin(t, p0 - 0.4, p0 - 0.05))   # 상자를 위로 쑥 벗어 뒤로 던짐 → 턱시도 공개
    S.show(gb, (BOX16[0], BOX16[1] + 0.42 * lift, bounce + 0.4 * math.sin(math.pi * lift)),
           (R(-88) * lift, 0, R(-12)))
    k.fragile_eyes(S, 1.0 - lift, blink=1.0 if 3.0 < t < 3.12 else 0.0)
    if lift > 0.01:
        S.place(a, BOX16[0], BOX16[1] - 0.05, face_dir(-0.35, -1))
        S.expr(a, {"smug": 1.0})
        HB.adele_flip(a, "l", 150, 0, amt=1 - ease(lin(t, p0, p0 + 0.3)))   # 상자 벗을 때 두 날개 위로
        HB.adele_flip(a, "r", 150, 0, amt=1 - ease(lin(t, p0, p0 + 0.3)))
        HB.adele_pose_hands_on_hips(a, HB.env(t, p0 + 0.3, None))
        tap = math.sin(math.pi * lin(t, p0 + 1.0, p0 + 1.3)) + math.sin(math.pi * lin(t, p0 + 1.35, p0 + 1.65))
        HB.adele_flip_aim(a, "r", (0.55, -0.6, 0.05), face=(0.2, -1, 0.3), amt=min(1.0, tap))   # 턱시도 가슴 툭툭
        HB.look_at(a, head_pt(h), 0.7)
        HB.head(a, up=12, amt=0.6)


C16_CAM = Cam((0.08, -0.55, 0.68), (-0.22, 1.25, 0.56), 30, 5.0)
# ================================================================= 컷 목록
CUTS = [
    # --- 콜드 오픈
    Cut("c01", round(C01_END + 0.35, 2), c01_pose, C01_CAM, light="day", lines=C01_L,
        sfx=[(0.0, "step"), (1.5, "chew", 0.4), (C01_LEGS[1][0], "step"), (C01_LEGS[2][0], "step"), (C01_LEGS[3][0], "step"),
             (5.2, "chew", 0.5)],
        note="아델 고속 왕복, 허니 소파에서 땅콩 껍질째"),
    Cut("c02", round(C02_END + 0.5, 2), c02_pose, C02_CAM, light="day", lines=C02_L,
        cues=[(C02_END + 0.05, "laugh", 2.2)], sfx=[(C02_T["e2l005"][0] + 0.1, "flap"), (4.4, "chew", 0.4)],
        note="브루클린에서 남극 돌 / 시멘트 맛"),
    Cut("c03", round(C03_END + 0.4, 2), c03_pose, c03_cam, light="day", lines=C03_L,
        sfx=[(0.1, "whoosh")], note="폰 들이밀기 → 배송 사진 (화분 옆 '돌')"),
    Cut("c04", round(C04_CRUNCH + 1.0, 2), c04_pose, c04_cam, light="day", lines=C04_L,
        cues=[(C04_CRUNCH + 0.15, "laugh", 2.4)], sfx=[(C04_WHIP[0], "whoosh"), (C04_CRUNCH, "chew", 0.6)],
        note="그거 내 돌이야? → 땅콩. (아삭)"),
    Cut("c05", round(C05_END + 0.75, 2), c05_pose, C05_CAM, light="day", lines=C05_L,
        cues=[(C05_END + 0.1, "laugh", 2.6)], sfx=[(C05_T["e2l011"][0], "squawk"), (C05_T["e2l011"][0] + 0.1, "flap")],
        music=[(C05_END + 0.6, "bumper")], note="잠복한다 / 난 잔다 / 꽈아아악"),
    # --- 1막 1장 (저녁)
    Cut("c06", round(C06_END + 0.35, 2), c06_pose, C06_CAM, light="day", lines=C06_L,
        cues=[(C06_BURST + 1.3, "laugh", 2.0)],
        sfx=[(0.2, "scrub", 1.2), (C06_BURST, "door_slam"), (C06_BURST + 0.15, "metal_slide"),
             (C06_BURST + 0.3, "pebble_clatter"), (C06_BURST + 0.6, "thud"), (C06_BURST + 0.6, "step")],
        note="찬장 벌컥, 냄비 와르르, 흙투성이 허니 / 현관문 / 문은 너무 쉬워 / 찬장 문!"),
    Cut("c07", C07_END, c07_pose, C07_CAM, light="day",
        cues=[(C07_BACK[0] + 0.2, "big_laugh", 3.2)],
        sfx=[(C07_BITE, "creak"), (C07_RIP, "wood_crack"), (C07_RIP + 0.05, "rip"), (C07_TOSS[0] + 0.1, "whoosh"),
             (C07_TOSS[1], "thud")],
        note="시각 개그: 찬장 문 경첩째 뜯어 뒤로 던짐"),
    Cut("c08", round(C08_END + 0.45, 2), c08_pose, c08_cam, light="day", lines=C08_L,
        cues=[(C08_END + 0.05, "laugh", 2.2)], sfx=[(C08_T["e2l015"][1] + 0.05, "sniff")],
        note="지하실부터 거실까지 / 몰라. 파면 나와."),
    Cut("c09", round(C09_END + 0.45, 2), c09_pose, C09_CAM, light="day", lines=C09_L,
        cues=[(C09_POP[0] + 0.2, "applause", 2.6), (C09_END + 0.05, "laugh", 2.2)],
        sfx=[(C09_WIN, "window_slide")], note="래리 창문 등장 (박수) / 제4조 / 노크하면 박수 못 받아"),
    Cut("c10", round(C10_END + 0.45, 2), c10_pose, C10_CAM, light="day", lines=C10_L,
        cues=[(C10_END + 0.05, "laugh", 2.2)], sfx=[(C10_T["e2l024"][0], "flap")],
        note="너지? / 택배는 너무 깨끗해 / 핫소스 / 자작극"),
    Cut("c11", round(C11_END + 0.3, 2), c11_pose, C11_CAM, light="day", lines=C11_L,
        sfx=[(0.15, "rip"), (1.2, "box_thud"), (C11_T["e2l026"][0] - 0.15, "pebble_clatter")],
        note="초인종 카메라 판매 / 두 번째로 예쁜 돌"),
    Cut("c12", round(C12_END + 0.6, 2), c12_pose, c12_cam, light="day", lines=C12_L,
        cues=[(C12_END + 0.05, "laugh", 2.4)], sfx=[(C12_BITE[0], "peck"), (C12_BITE[0] + 0.2, "peck")],
        note="앞니 감정 → 멈칫 / 판 돌인데 / 정품이지 / 거래"),
    # --- 1막 2장 (밤)
    Cut("c13", round(C13_END + 0.35, 2), c13_pose, c13_cam, light="night", lines=C13_L,
        sfx=[(0.0, "camera_beep")], music=[(0.0, "tension_cue")], note="야간투시 타임랩스, 돌 10cm 이동"),
    Cut("c14", round(C14_END + 0.55, 2), c14_pose, c14_cam, light="night", lines=C14_L,
        cues=[(C14_END + 0.05, "laugh", 2.4)], note="화면 빛 받은 흰 눈테 / 그거 내 돌이야?"),
    Cut("c15", C15_END, c15_pose, C15_CAM, light="night", lines=C15_L,
        cues=[(1.4, "chuckle", 1.4), (C15_T["e2l033"][1] + 0.1, "laugh", 1.8), (C15_J2 + 0.9, "chuckle", 1.4)],
        sfx=[(0.1, "step"), (C15_J1 + 0.2, "whoosh"), (C15_J1 + 0.75, "box_thud"), (C15_J2, "box_thud")],
        note="상자 오디션 삼세번"),
    Cut("c16", round(C16_END + 0.6, 2), c16_pose, C16_CAM, light="night", lines=C16_L,
        cues=[(C16_END + 0.05, "laugh", 2.6)], sfx=[(C16_T["e2l036"][0] - 0.3, "box_thud")],
        note="오늘은 내가 미끼다 / 펭귄은 원래 포장돼 나와"),
]
TITLE_AFTER = "c05"

# ---- 2막 + 태그 (작가 2): ep2_part2.py 의 CUTS 를 이어 붙인다
import importlib as _il  # noqa: E402
for _m in ("ep2_part2",):
    try:
        CUTS += _il.import_module(_m).CUTS
    except ModuleNotFoundError:
        pass
