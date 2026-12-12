"""3화 — The One With the Thanksgiving Turkey (추수감사절). 컷 정의 (engine.py 가 렌더).

    python engine.py -- ep=3 cuts=c01,c02 test=1 tframes=1.0,3.0 pct=20 samples=6 fur=0

이 파일 = 작가 1: setup(S) (에피소드 전체에 필요한 세트/소품/게스트) + 콜드오픈 c01~c04 + 1막 c06~c09.
작가 2 는 ep3_part2.py 에 CUTS (c10~c25) 를 쓰고, 이 파일의 도우미를 import 해서 쓴다:

    from ep3_cuts import (base, X, gerald, napkin, flap_flippers, adele_walk, larry_arms, hang_from_beak,
                          ROOF_OFF, GERALD_SPOT, TABLE_Z, COUCH_Z, R)

================================================================ 공통 규칙 (중요)
* 모든 pose(S, t) 는 맨 처음에 base(S, where="apt"|"roof", window=0..1) 를 부른다.
  - where="roof" 면 아파트 오브젝트/조명을 렌더에서 숨기고 옥상 세트·옥상 월드를 켠다 (반대도 마찬가지).
    (옥상 컷은 Cut(..., light="night") 으로 둘 것: 아파트 조명은 어차피 꺼진다.)
  - window = 비상계단 창문 새시 열림 0..1 (엔진 reset 이 새시를 되돌리지 않으므로 매 프레임 지정).
  - 냉장고 문 피벗 위치/회전, 우편 투입구 덮개, 물탱크 뚜껑, 스모크 디텍터 등 세트 변경을 '원위치' 시킨다.
    → 냉장고 문을 뜯는 컷(c10~)은 base() 뒤에 S.rig_set["fridge_door_pivot"] 의 location/rotation 을 바꾸면 된다.
      (문 없는 냉장고 = base(S, fridge_door="gone") : 문을 무대 밖으로 치움. "wall" = 문을 냉장고 옆 벽에 세워 둠.)
* 움직이는 소품은 전부 S._props 에 등록돼 있다 → 엔진 reset 이 매 프레임 무대 밖(OFF)으로 치운다.
  보이려면 S.show(X(S, key), loc, rot, parent=...) . (base 가 회전/스케일/hide_render 도 초기화)

================================================================ S.extra / 소품 키 (X(S, key))
  gerald_plain   제럴드 원본 (냉동, 성에, 빨간 그물, 등쪽(+Y) 라벨 "100% 식물성")  root=X(S,'gerald_plain')
  gerald_paint   펭귄 분장 (검은 매직 턱시도 + 흰 눈 테두리)                         (c13~c22)
  gerald_bite    펭귄 분장 + 한 입 뜯김(두부 단면)                                    (c20~c25)
     → 상세 dict: S.extra["gerald"][state] (anchors: top, beak_kiss, bite, hug_l, hug_r, label, sled_seat, dims)
     → 크기: 길이(로컬 X) 0.40, 폭(Y) 0.29, 높이 0.22. 드럼스틱 +X. 루트 = 바닥 중심.  gerald(S, state, loc, turn)
  flyer          분홍 전단지 (바닥에 눕힌 평면 0.21x0.28, 글씨 위(+Z)).  "추수감사절 / 칠면조 조심 / 화재경보 = 퇴거 / 사르코"
  chestnut       밤 (지름 3cm)
  bag            대형 검은 쓰레기봉투 (높이 ~0.5, 바닥 중심 루트). 뒤(+Y)에 라벨 스티커 "HARVEST GOBBLER 100% 식물성 칠면조"
  bag_label      쓰레기봉투 라벨 클로즈업용 평면 카드 (0.16x0.10, 정면 -Y) — 컷 21 인서트
  napkin         냅킨 (0.2x0.2, 바닥에 눕힘). napkin(S, loc, rot, parts=...) 로 글씨 선택:
                   parts ⊆ {"w1","w2","w3","wish","strike","loud"}  (번호 1. 2. 3. 과 밑줄은 항상)
                   w1/w2 = "꿀", w3 = "조용함", wish = "(희망 사항)", strike = 3번 줄 취소선, loud = "3. 시끄러운 거"
  crayon         노란 크레용 (길이 9cm, 로컬 +Z 가 끝)
  marker         검은 매직 (길이 13cm, 로컬 +Z 가 펜촉)
  chain          자전거 체인 자물쇠: 냉장고 문을 두 바퀴 감는 고리 (문 판 0.72(y) x 0.1(x) 둘레, 로컬 원점=고리 중심)
                   + 자물쇠. 냉장고 문에 감으려면 parent=S.rig_set["fridge_door_pivot"], loc=(-0.035,-0.4,0.95)
  smoke_det      천장 화재경보기 (지름 12cm). 기본 위치 = 주방 천장 SMOKE_DET_HOME. LED: S.extra["smoke_led"] (emission 노드)
  oven           카운터 위 낡은 오븐 (월드 고정 세트 소품, 주방 카운터 OVEN_POS). S.extra["oven_glow"] = 내부 빛 (Principled 노드: .inputs["Emission Strength"])
                   (base 가 0 으로). S.extra["oven_door"] = 문 힌지 empty (rotation_euler.y 음수 = 열림)
  smoke          회색 연기 뭉치 (지름 ~0.25). 오븐 연기 / 콜드 김 (S.show(..., scale=s))
  frost_puff     하얀 냉기 김 (제럴드 성에 김)
  roast_pan      로스팅 팬 (0.42x0.3x0.08)
  baster         칠면조 스포이트 (길이 0.3, 로컬 +Z = 노즐 끝, 빨간 고무 벌브 -Z)
  feather        야생 칠면조 깃털 (길이 0.18, 로컬 +Y 방향)
  pebbles_N      조약돌 N=0..11 (props.pebble) — 칠면조 속 채우기 / 허니가 뱉는 돌
  wild_turkey    야생 칠면조 게스트 리그: S.extra["turkey"] = dict(root, body, neck, head, beak_low, eyes)
                   키 ~0.75 m, 정면 -Y. 루트 = 발 바닥. 보이려면 S.show(S.extra["turkey"]["root"], loc, rot)
                   (root 도 S._props["wild_turkey"] 에 등록 → 매 프레임 자동으로 숨겨짐)
  beak_hang      아델 부리 끝에 붙는 empty (hang_from_beak 이 사용)

================================================================ 세트 2: 옥상 (밤)  — assets_ep3.build_rooftop("night")
  ROOF_OFF = (80, 0, 0) 만큼 옮겨져 있다. S.extra["roof"] = sd (anchors/cams 는 이미 오프셋이 더해진 값)
  anchors: honey_mark, adele_mark, larry_mark, gerald_spot, tank_hatch(물탱크 위 뚜껑, z≈4.7!),
           tank_drop(허니 착지점), fire_escape_top(래리 등장), chimney, crate_top
  S.extra["roof"]["tank_lid"] = 뚜껑 힌지 (rotation_euler.x 를 기본값보다 음수로 → 열림; base 가 원위치)
  좋은 카메라 (loc, target, lens) = S.extra["roof"]["cams"][...]:
     wide, two_shot, huddle(아델+제럴드), tank, larry_entry, gerald_insert, table_insert
  옥상 바닥 z=0. 스카이라인은 +Y. 물탱크는 (80-2.6, 4.6) 에 다리 2.2m 위.

================================================================ 아파트 추가물
  현관문 우편 투입구 (문 가운데 z=0.62, 0.26x0.07) — base(..., slot=0..1) 로 덮개 열림
  주방 카운터 오븐 OVEN_POS (주전자/과일그릇은 숨김), 천장 화재경보기 SMOKE_DET_HOME
  제럴드 기본 자리 GERALD_SPOT = 커피 테이블 위 (아파트 '식탁' 역할; 카운터 0.94m 는 캐릭터보다 높아서 안 씀)

좋은 아파트 카메라 (이 파일에서 테스트됨):
  CAM_DOOR (현관 미디엄), CAM_WINDOW_WIDE (창문+거실), CAM_TABLE_WIDE (커피 테이블 와이드),
  CAM_COUCH_TWO (소파 투샷), CAM_TABLE_HERO (테이블 위 아델 로우앵글)
"""
import math
import os
import sys

from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, waddle, trot, hop, wobble
import engine as _eng


import honey_biped as HB

R = math.radians
EP = 3
TITLE = "The One With the Thanksgiving Turkey"
TITLE_KO = "3화 · 추수감사절"
LINES = "/home/user/dejalal/build/ep3/lines.json"
NEED_LARRY = True
BIPED = True               # 허니 = 두발 리그 (honey_biped). 시트콤 연기: 서서 말하고, 걷고, 소파에 앉는다.
TITLE_AFTER = "c04"

ROOF_OFF = (80.0, 0.0, 0.0)
TABLE_Z = 0.437             # 커피 테이블 윗면 (잡지 위)
COUCH_Z = 0.47
GERALD_SPOT = (-1.0, 0.78)  # 커피 테이블 위
SLOT = (-2.6, 0.52, 0.62)   # 우편 투입구 (문 안쪽 면 x≈-2.6)
OVEN_POS = (2.3, -0.17, 0.94)
SMOKE_DET_HOME = (1.6, 0.1, 2.925)
OFF = (40.0, 40.0, -20.0)
FONT_PEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "NanumPenScript-Regular.ttf")


# ====================================================================== setup: 에셋 만들기
def _mat(name, color, rough=0.5, **kw):
    import animals as A
    return A.principled(name, color, rough=rough, **kw)


def _reg(S, key, ob):
    """움직이는 소품 등록: 엔진 reset 이 매 프레임 무대 밖으로 치움 + base 가 회전/스케일 초기화."""
    S._props[key] = ob
    ob.parent = None
    ob.location = S.OFF
    S.extra.setdefault("_homes", {})[key] = (tuple(ob.rotation_euler), tuple(ob.scale))
    return ob


def _flyer():
    import animals as A
    import assets_ep3 as E3
    root = A.empty("flyer")
    pink, _ = E3.pbr("flyer_pink", (0.95, 0.45, 0.62), (0.98, 0.55, 0.7), rough=0.8, scale=40, bump=0.08)
    E3.box("flyer_paper", (0.21, 0.28, 0.0012), (0, 0, 0.0006), pink, root, bev=0)
    ink = _mat("flyer_ink", (0.05, 0.03, 0.05), 0.6)
    red = _mat("flyer_red", (0.55, 0.02, 0.03), 0.6)
    for txt, y, sz, m in (("HAPPY THANKSGIVING", 0.105, 0.017, red), ("추수감사절", 0.07, 0.03, ink),
                          ("칠면조 조심!", 0.025, 0.032, red), ("화재경보 울리면", -0.03, 0.022, ink),
                          ("즉시 퇴거", -0.06, 0.026, ink), ("— 관리인 사르코", -0.11, 0.017, ink)):
        E3.text_obj("flyer_t", txt, sz, (0, y, 0.0014), m, font=E3.FONT_PRINT, align="CENTER", parent=root)
    # 칠면조 낙서
    A.sphere("flyer_doodle", 0.012, red, (0.07, -0.09, 0.0013), root, scale=(1, 1, 0.05))
    return root


def _chestnut():
    import animals as A
    import assets_ep3 as E3
    m, _ = E3.pbr("chestnut", (0.17, 0.06, 0.025), (0.26, 0.1, 0.04), rough=0.22, rough2=0.35, scale=30,
                  bump=0.05, coat=0.5)
    base = _mat("chestnut_base", (0.62, 0.52, 0.38), 0.8)
    root = A.empty("chestnut")
    A.sphere("chestnut_body", 0.016, m, (0, 0, 0.014), root, scale=(1.0, 0.8, 0.9))
    A.sphere("chestnut_hilum", 0.0125, base, (0, 0, 0.004), root, scale=(1.0, 0.75, 0.35))
    A.cone("chestnut_tip", 0.004, 0.0005, 0.008, m, (0, 0, 0.03), root)
    return root


def _bag():
    import animals as A
    import assets_ep3 as E3
    m, _ = E3.pbr("trash_bag", (0.012, 0.012, 0.014), (0.03, 0.03, 0.034), rough=0.18, rough2=0.35, scale=9,
                  detail=8, bump=0.9, bump_dist=0.012, coat=0.4)
    root = A.empty("bag")
    E = [("ELLIPSOID", (0, 0, 0.2), 1.0, (0.24, 0.21, 0.2), None, 2.0),
         ("ELLIPSOID", (0.05, 0.03, 0.12), 1.0, (0.2, 0.17, 0.12), None, 2.0),
         ("ELLIPSOID", (-0.06, -0.04, 0.3), 1.0, (0.15, 0.14, 0.12), None, 2.0),
         ("ELLIPSOID", (0.0, 0.0, 0.4), 1.0, (0.07, 0.07, 0.08), None, 2.0),
         ("CAPSULE", (0.0, 0.0, 0.47), 0.03, (0.03, 0, 0), (0, R(80), 0), 2.0)]
    b = A.meta("bag_body", E, res=0.012, parent=root)
    b.data.materials.append(m)
    zmin = min(v.co.z for v in b.data.vertices)
    b.location.z = -zmin
    for a in (R(30), R(150)):
        ear = A.sphere("bag_ear", 0.04, m, (0.035 * math.cos(a), 0.035 * math.sin(a), 0.52 - zmin), root,
                       scale=(0.5, 0.25, 1.0), rot=(0, R(35) * (1 if a < 1 else -1), a))
    # 라벨 스티커 (뒤 +Y)
    lab_m = _mat("bag_label", (0.93, 0.9, 0.8), 0.5)
    ink = _mat("bag_label_ink", (0.45, 0.06, 0.03), 0.5)
    ink2 = _mat("bag_label_ink2", (0.05, 0.25, 0.08), 0.5)
    lab = A.empty("bag_label_root", (0.0, 0.215, 0.2 - zmin), root, rot=(R(-90), 0, R(180)))
    E3.box("bag_label_card", (0.13, 0.08, 0.001), (0, 0, 0), lab_m, lab, bev=0)
    E3.text_obj("bag_label_t1", "HARVEST GOBBLER", 0.014, (0, 0.022, 0.0012), ink, font=E3.FONT_PRINT, align="CENTER", parent=lab)
    E3.text_obj("bag_label_t2", "100% 식물성 칠면조", 0.012, (0, -0.002, 0.0012), ink2, font=E3.FONT_PRINT, align="CENTER", parent=lab)
    E3.text_obj("bag_label_t3", "PLANT-BASED · TOFU", 0.008, (0, -0.024, 0.0012), ink2, font=E3.FONT_PRINT, align="CENTER", parent=lab)
    return root


def _bag_label():
    """클로즈업용 라벨 카드: 정면 -Y (세워진 카드)."""
    import animals as A
    import assets_ep3 as E3
    root = A.empty("bag_label_card_root")
    lab = A.empty("bag_label_card_face", (0, 0, 0), root, rot=(R(90), 0, 0))
    E3.box("bag_label_big", (0.16, 0.1, 0.001), (0, 0, 0), _mat("bag_label2", (0.93, 0.9, 0.8), 0.5), lab, bev=0)
    ink = _mat("bag_label2_ink", (0.45, 0.06, 0.03), 0.5)
    ink2 = _mat("bag_label2_ink2", (0.05, 0.25, 0.08), 0.5)
    E3.text_obj("bl_t1", "HARVEST GOBBLER", 0.016, (0, 0.03, -0.0012), ink, font=E3.FONT_PRINT, align="CENTER", parent=lab,
                rot=(0, R(180), 0))
    E3.text_obj("bl_t2", "100% 식물성 칠면조", 0.016, (0, 0.0, -0.0012), ink2, font=E3.FONT_PRINT, align="CENTER", parent=lab,
                rot=(0, R(180), 0))
    E3.text_obj("bl_t3", "PLANT-BASED · TOFU ROAST", 0.009, (0, -0.03, -0.0012), ink2, font=E3.FONT_PRINT, align="CENTER",
                parent=lab, rot=(0, R(180), 0))
    return root


def _napkin(S):
    import animals as A
    import assets_ep3 as E3
    root = A.empty("napkin")
    paper, _ = E3.pbr("napkin_paper", (0.93, 0.92, 0.88), (0.98, 0.97, 0.94), rough=0.9, scale=60, bump=0.25,
                      bump_dist=0.0008)
    nap = E3.box("napkin_sheet", (0.2, 0.2, 0.0015), (0, 0, 0.00075), paper, root, bev=0)
    # 냅킨 엠보싱 테두리
    for s in (-1, 1):
        E3.box("napkin_emb", (0.19, 0.003, 0.0004), (0, s * 0.093, 0.0017), paper, root, bev=0)
        E3.box("napkin_emb", (0.003, 0.19, 0.0004), (s * 0.093, 0, 0.0017), paper, root, bev=0)
    yel = _mat("crayon_ink", (0.85, 0.6, 0.02), 0.85)
    dark = _mat("napkin_print", (0.25, 0.22, 0.2), 0.8)
    parts = {}
    rows = (0.053, 0.012, -0.03)   # (연출 검수) 0.06 이면 1번 '꿀' 윗부분이 엠보싱 테두리(0.093)에 묻혔다
    for i, y in enumerate(rows):
        E3.text_obj("napkin_num", f"{i + 1}.", 0.026, (-0.085, y, 0.0018), dark, font=FONT_PEN, parent=root)
        E3.box("napkin_line", (0.12, 0.0018, 0.0003), (0.0, y - 0.013, 0.0017), dark, root, bev=0)
    for key, txt, x, y, sz in (("w1", "꿀", -0.045, rows[0], 0.04), ("w2", "꿀", -0.045, rows[1], 0.04),
                               ("w3", "조용함", -0.05, rows[2], 0.036), ("wish", "(희망 사항)", 0.0, rows[2] - 0.028, 0.019),
                               ("loud", "3. 시끄러운 거", -0.085, -0.077, 0.03)):
        parts[key] = E3.text_obj("napkin_" + key, txt, sz * 0.85, (x, y, 0.0024), yel, font=E3.FONT_HAND, parent=root)
    parts["strike"] = E3.box("napkin_strike", (0.15, 0.004, 0.0004), (-0.0, rows[2] - 0.004, 0.0027), yel, root, bev=0,
                             rot=(0, 0, R(4)))
    S.extra["napkin_parts"] = parts
    return root


def _crayon():
    import animals as A
    import assets_ep3 as E3
    root = A.empty("crayon")
    wax = _mat("crayon_wax", (0.85, 0.6, 0.02), 0.6)
    pap = _mat("crayon_paper", (0.9, 0.72, 0.08), 0.8)
    E3.cyl("crayon_body", 0.0055, 0.075, wax, (0, 0, 0.0375), root, seg=12)
    E3.cyl("crayon_wrap", 0.0058, 0.055, pap, (0, 0, 0.03), root, seg=12)
    E3.cyl("crayon_tip", 0.0055, 0.014, wax, (0, 0, 0.082), root, seg=12, r2=0.0015)
    return root


def _marker():
    import animals as A
    import assets_ep3 as E3
    root = A.empty("marker")
    blk = _mat("marker_body", (0.02, 0.02, 0.022), 0.35, coat=0.4)
    wht = _mat("marker_print", (0.85, 0.85, 0.85), 0.5)
    E3.cyl("marker_body", 0.008, 0.11, blk, (0, 0, 0.055), root, seg=16, bev=0.002)
    E3.cyl("marker_band", 0.0082, 0.025, wht, (0, 0, 0.06), root, seg=16)
    E3.cyl("marker_tip", 0.004, 0.018, blk, (0, 0, 0.119), root, seg=10, r2=0.0012)
    return root


def _chain():
    import animals as A
    import assets_ep3 as E3
    root = A.empty("chain_lock")
    steel = E3.pbr("chain_steel", (0.55, 0.56, 0.58), rough=0.25, rough2=0.4, scale=40, bump=0.1, metal=1.0)[0]
    sleeve = _mat("chain_sleeve", (0.75, 0.05, 0.05), 0.4, coat=0.3)
    # 문 판(0.72 x 0.1)을 두 바퀴: 둥근 사각형 경로를 따라 고리
    hx, hy, rr = 0.07, 0.38, 0.03
    pts = []
    n = 70
    for k in range(n):
        u = k / n * 2 * math.pi
        x = hx * math.copysign(abs(math.cos(u)) ** 0.25, math.cos(u))
        y = hy * math.copysign(abs(math.sin(u)) ** 0.25, math.sin(u))
        pts.append((x, y))
    for wrap, dz in enumerate((0.0, 0.12)):
        for k in range(n):
            x0, y0 = pts[k]
            x1, y1 = pts[(k + 1) % n]
            a = math.atan2(y1 - y0, x1 - x0)
            A.torus("chain_link", 0.011, 0.0028, steel, ((x0 + x1) / 2, (y0 + y1) / 2, dz + 0.03 * k / n), root,
                    rot=(R(90) * (k % 2), 0, a), scale=(1.6, 1, 1))
    import props as P
    lock = P.padlock(loc=(hx + 0.03, 0.0, -0.04), parent=root)
    E3.cyl("chain_sleeve_end", 0.012, 0.05, sleeve, (hx + 0.012, 0.0, 0.02), root, seg=12)
    return root


def _smoke_det(S):
    import animals as A
    import assets_ep3 as E3
    root = A.empty("smoke_det")
    wht = _mat("sd_white", (0.85, 0.84, 0.8), 0.4)
    E3.cyl("sd_base", 0.06, 0.012, wht, (0, 0, -0.006), root, seg=32, bev=0.003)
    E3.cyl("sd_dome", 0.05, 0.022, wht, (0, 0, -0.023), root, seg=32, r2=0.035, bev=0.004)
    for k in range(8):
        a = k * math.pi / 4
        E3.box("sd_vent", (0.018, 0.003, 0.012), (0.042 * math.cos(a), 0.042 * math.sin(a), -0.02), _mat("sd_slot", (0.2, 0.2, 0.2)),
               root, rot=(0, 0, a), bev=0)
    led = E3.emissive("sd_led", (1.0, 0.05, 0.02), 0.0)
    A.sphere("sd_led", 0.004, led, (0.02, -0.02, -0.035), root)
    S.extra["smoke_led"] = led.node_tree.nodes["Principled BSDF"]
    return root


def _oven(S):
    """카운터 위 낡은 오븐 (토스터 오븐형 대형): 폭(y) 0.42, 깊이(x) 0.36, 높이 0.3. 정면 -X (방 쪽)."""
    import animals as A
    import assets_ep3 as E3
    root = A.empty("oven", OVEN_POS, rot=(0, 0, R(90)))   # 로컬 -Y → 월드 -X
    shell, _ = E3.pbr("oven_shell", (0.55, 0.5, 0.36), (0.42, 0.36, 0.22), rough=0.45, rough2=0.7, scale=8, bump=0.2, coat=0.2)
    chrome = _mat("oven_chrome", (0.7, 0.7, 0.72), 0.2)
    chrome.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    blk = _mat("oven_black", (0.02, 0.02, 0.02), 0.3)
    glass = _mat("oven_glass", (0.05, 0.04, 0.03), 0.05, coat=1.0)
    W, D, H = 0.42, 0.36, 0.3
    E3.box("oven_body", (W, D, H), (0, 0, H / 2 + 0.03), shell, root, bev=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            E3.cyl("oven_foot", 0.015, 0.03, blk, (sx * 0.17, sy * 0.14, 0.015), root, seg=10)
    hinge = A.empty("oven_door_hinge", (-0.04, -D / 2 - 0.005, 0.06), root)
    E3.box("oven_door", (0.3, 0.02, 0.2), (0, 0, 0.1), shell, hinge, bev=0.01)
    E3.box("oven_window", (0.24, 0.006, 0.13), (0, -0.011, 0.105), glass, hinge, bev=0.004)
    E3.cyl("oven_handle", 0.008, 0.24, chrome, (0, -0.03, 0.18), hinge, rot=(0, R(90), 0), seg=10)
    glow = E3.emissive("oven_glow", (1.0, 0.35, 0.08), 0.0)
    E3.box("oven_inside", (0.28, 0.25, 0.012), (-0.04, 0.0, 0.25), glow, root, bev=0)
    E3.box("oven_inside_lo", (0.28, 0.25, 0.012), (-0.04, 0.0, 0.07), glow, root, bev=0)
    for k in range(3):
        E3.cyl("oven_knob", 0.02, 0.025, blk, (0.16, -D / 2 - 0.01, 0.25 - k * 0.075), root, rot=(R(90), 0, 0), seg=16, bev=0.004)
    E3.text_obj("oven_brand", "Hot-Point", 0.018, (0.0, -D / 2 - 0.002, 0.285), chrome, rot=(R(90), 0, 0),
                font=E3.FONT_PRINT, align="CENTER", parent=root)
    S.extra["oven_glow"] = glow.node_tree.nodes["Principled BSDF"]
    S.extra["oven_door"] = hinge
    S.extra["oven"] = root
    return root


def _puff(name, color, alpha):
    import animals as A
    m = _mat(name + "_m", color, 0.9)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Alpha"].default_value = alpha
    try:
        m.blend_method = "BLEND"
    except Exception:
        pass
    root = A.empty(name)
    for (x, y, z, r) in ((0, 0, 0.06, 0.07), (0.07, 0.02, 0.1, 0.055), (-0.06, -0.01, 0.11, 0.06), (0.01, 0.0, 0.16, 0.06),
                         (0.04, -0.03, 0.05, 0.045)):
        A.sphere(name + "_ball", r, m, (x, y, z), root, seg=16)
    return root


def _roast_pan():
    import animals as A
    import assets_ep3 as E3
    root = A.empty("roast_pan")
    en, _ = E3.pbr("roast_enamel", (0.03, 0.03, 0.05), (0.05, 0.05, 0.08), rough=0.2, scale=30, bump=0.05, coat=0.6)
    speck = _mat("roast_rim", (0.6, 0.6, 0.6), 0.3)
    E3.lathe  # noqa
    # 바닥 + 4벽 (얇은 상자)
    E3.box("pan_floor", (0.4, 0.28, 0.008), (0, 0, 0.004), en, root, bev=0.004)
    for sx in (-1, 1):
        E3.box("pan_wall", (0.012, 0.3, 0.08), (sx * 0.205, 0, 0.04), en, root, rot=(0, R(-8) * sx, 0), bev=0.004)
        E3.box("pan_wall", (0.42, 0.012, 0.08), (0, sx * 0.145, 0.04), en, root, rot=(R(8) * sx, 0, 0), bev=0.004)
        E3.box("pan_handle", (0.03, 0.12, 0.012), (sx * 0.23, 0, 0.075), speck, root, bev=0.004)
    return root


def _baster():
    import animals as A
    import assets_ep3 as E3
    root = A.empty("baster")
    glass = _mat("baster_tube", (0.85, 0.88, 0.85), 0.05)
    b = glass.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 0.9
    rub = _mat("baster_bulb", (0.65, 0.04, 0.03), 0.45)
    E3.cyl("baster_tube", 0.011, 0.22, glass, (0, 0, 0.11), root, seg=16, r2=0.006)
    A.sphere("baster_bulb", 0.025, rub, (0, 0, -0.03), root, scale=(1, 1, 1.5))
    return root


def _feather():
    import animals as A
    m, _ = __import__("assets_ep3").pbr("turkey_feather", (0.16, 0.09, 0.04), (0.3, 0.2, 0.1), rough=0.6, scale=25, bump=0.1)
    root = A.empty("feather")
    v = A.sphere("feather_vane", 0.09, m, (0, 0.09, 0), root, scale=(0.28, 1.0, 0.02))
    A.sphere("feather_tip", 0.025, _mat("feather_white", (0.8, 0.78, 0.72), 0.6), (0, 0.17, 0.0005), root, scale=(0.8, 0.5, 0.03))
    A.cone("feather_quill", 0.002, 0.0008, 0.2, _mat("quill", (0.75, 0.7, 0.6), 0.4), (0, 0.08, 0.0), root, rot=(R(-90), 0, 0))
    return root


def _wild_turkey():
    """야생 칠면조 (키 ~0.75m). rig dict: root, body, neck, head, beak_low, eyes."""
    import animals as A
    import assets_ep3 as E3
    bronze, _ = E3.pbr("wt_bronze", (0.06, 0.035, 0.02), (0.16, 0.09, 0.04), rough=0.35, rough2=0.55, scale=60,
                       fine=0.6, fine_scale=180, bump=0.5, bump_dist=0.003, coat=0.5, sheen=0.4)
    bar = _mat("wt_bar", (0.55, 0.5, 0.42), 0.6)
    skin_b = _mat("wt_head_blue", (0.35, 0.5, 0.75), 0.4, sss=0.2)
    skin_r = _mat("wt_wattle", (0.65, 0.04, 0.04), 0.35, sss=0.3)
    leg = _mat("wt_leg", (0.45, 0.32, 0.3), 0.5)
    beak = _mat("wt_beak", (0.55, 0.5, 0.42), 0.35)
    eye = _mat("wt_eye", (0.01, 0.008, 0.006), 0.05, coat=1.0)
    root = A.empty("wild_turkey")
    body = A.empty("wt_body", (0, 0, 0), root)
    E = [("ELLIPSOID", (0, 0.04, 0.38), 1.0, (0.19, 0.28, 0.2), (R(-12), 0, 0), 2.0),
         ("ELLIPSOID", (0, -0.14, 0.42), 1.0, (0.16, 0.15, 0.18), None, 2.0),
         ("ELLIPSOID", (0, 0.32, 0.42), 1.0, (0.14, 0.2, 0.05), (R(-35), 0, 0), 2.0),     # 접힌 꼬리
         ("ELLIPSOID", (0.15, 0.05, 0.39), 1.0, (0.05, 0.22, 0.12), (R(-10), 0, 0), 2.0),   # 날개
         ("ELLIPSOID", (-0.15, 0.05, 0.39), 1.0, (0.05, 0.22, 0.12), (R(-10), 0, 0), 2.0)]
    bm = A.meta("wt_body_mesh", E, res=0.014, parent=body)
    bm.data.materials.append(bronze)
    for s in (1, -1):   # 날개 흰 줄
        for k in range(4):
            A.sphere("wt_wingbar", 0.05, bar, (s * 0.19, 0.1 + k * 0.05, 0.36 - k * 0.01), body, scale=(0.08, 0.35, 1.2),
                     rot=(R(-10), 0, 0))
    # 다리
    for s in (1, -1):
        A.cone("wt_leg", 0.018, 0.013, 0.24, leg, (s * 0.06, 0.02, 0.12), body)
        for a in (R(-25), 0, R(25)):
            A.cone("wt_toe", 0.008, 0.004, 0.07, leg, (s * 0.06 + 0.03 * math.sin(a), 0.02 - 0.03 * math.cos(a), 0.01), body,
                   rot=(R(90), 0, a))
    neck = A.empty("wt_neck", (0, -0.22, 0.5), body)
    A.cone("wt_neck_mesh", 0.042, 0.025, 0.2, skin_b, (0, -0.01, 0.09), neck, rot=(R(-8), 0, 0))
    A.sphere("wt_beard", 0.012, bronze, (0, -0.05, -0.08), neck, scale=(1, 1, 5))
    head = A.empty("wt_head", (0, -0.03, 0.2), neck)
    A.sphere("wt_head_mesh", 0.036, skin_b, (0, -0.01, 0.0), head, scale=(0.9, 1.2, 1.0))
    A.sphere("wt_wattle", 0.022, skin_r, (0, -0.02, -0.05), head, scale=(0.8, 0.9, 1.6))
    A.sphere("wt_snood", 0.008, skin_r, (0, -0.06, 0.01), head, scale=(1, 1, 3.5), rot=(R(-20), 0, 0))
    A.cone("wt_beak", 0.012, 0.002, 0.04, beak, (0, -0.06, -0.005), head, rot=(R(95), 0, 0))
    blow = A.empty("wt_beak_low", (0, -0.045, -0.012), head)
    A.cone("wt_beak_low_m", 0.008, 0.002, 0.03, beak, (0, -0.012, 0), blow, rot=(R(95), 0, 0))
    eyes = []
    for s in (1, -1):
        eyes.append(A.sphere("wt_eye", 0.007, eye, (s * 0.029, -0.022, 0.012), head))
    return dict(root=root, body=body, neck=neck, head=head, beak_low=blow, eyes=eyes)


def _mail_slot(S):
    """현관문에 우편 투입구 구멍 + 놋쇠 테 + 안쪽 덮개(힌지)."""
    import animals as A
    import assets_ep3 as E3
    piv = S.rig_set["door_pivot"]
    slab = S.sd["objects"]["door"]
    py = SLOT[1] - piv.location.y          # 피벗 로컬 y
    pz = SLOT[2] - piv.location.z
    cut = E3.box("mail_slot_cut", (0.3, 0.26, 0.07), (0, py, pz), None, piv, bev=0)
    cut.hide_render = True
    cut.display_type = "WIRE"
    md = slab.modifiers.new("mail_slot", "BOOLEAN")
    md.object, md.operation = cut, "DIFFERENCE"
    try:
        md.solver = "EXACT"
    except Exception:
        pass
    brass = S.sd["mats"]["brass"]
    for sx in (1, -1):
        x = sx * 0.026
        E3.box("slot_frame", (0.006, 0.31, 0.014), (x, py, pz + 0.042), brass, piv, bev=0.002)
        E3.box("slot_frame", (0.006, 0.31, 0.014), (x, py, pz - 0.042), brass, piv, bev=0.002)
        E3.box("slot_frame", (0.006, 0.014, 0.098), (x, py + 0.148, pz), brass, piv, bev=0.002)
        E3.box("slot_frame", (0.006, 0.014, 0.098), (x, py - 0.148, pz), brass, piv, bev=0.002)
    hinge = A.empty("slot_flap_hinge", (0.031, py, pz + 0.036), piv)
    E3.box("slot_flap", (0.004, 0.27, 0.075), (0, 0, -0.037), brass, hinge, bev=0.002)
    E3.text_obj("slot_letters", "LETTERS", 0.012, (0.0035, 0, -0.05), S.sd["mats"]["walnut"] if "walnut" in S.sd["mats"] else brass,
                rot=(R(90), 0, R(90)), font=E3.FONT_PRINT, align="CENTER", parent=hinge)
    S.extra["slot_flap"] = hinge


def setup(S):
    import bpy
    import animals as A
    import props as P
    import assets_ep3 as E3
    from mathutils import Vector
    scene = bpy.context.scene
    apt_world = scene.world
    before = set(bpy.data.objects)
    rig_objs = set()
    for r in S.rigs:
        st = [r.root]
        while st:
            o = st.pop(); rig_objs.add(o); st.extend(o.children)
    S.extra["_homes"] = {}

    # ---- 아파트 추가물 (고정)
    _mail_slot(S)
    _oven(S)
    for o in bpy.data.objects:   # 카운터 위 주전자/과일그릇 치우기 (오븐 자리)
        if o.name.split(".")[0] in ("kettle", "kettle_lid", "kettle_handle", "fruit_bowl", "apple"):
            o.hide_render = True
    S.extra["apt_hidden"] = [o for o in bpy.data.objects if o.name.split(".")[0] in
                             ("kettle", "kettle_lid", "kettle_handle", "fruit_bowl", "apple")]

    # ---- 움직이는 소품
    S.extra["gerald"] = {}
    for key, kw in (("plain", dict(paint=False, cut=None)), ("paint", dict(paint=True, cut=None)),
                    ("bite", dict(paint=True, cut="bite"))):
        g = E3.build_gerald(**kw, net=(key == "plain"), label=True)
        S.extra["gerald"][key] = g
        _reg(S, "gerald_" + key, g["root"])
    _reg(S, "flyer", _flyer())
    _reg(S, "chestnut", _chestnut())
    _reg(S, "bag", _bag())
    _reg(S, "bag_label", _bag_label())
    _reg(S, "napkin", _napkin(S))
    _reg(S, "crayon", _crayon())
    _reg(S, "marker", _marker())
    _reg(S, "chain", _chain())
    _reg(S, "smoke_det", _smoke_det(S))
    _reg(S, "smoke", _puff("smoke", (0.35, 0.34, 0.33), 0.55))
    _reg(S, "frost_puff", _puff("frost_puff", (0.92, 0.95, 1.0), 0.25))
    _reg(S, "roast_pan", _roast_pan())
    _reg(S, "baster", _baster())
    _reg(S, "feather", _feather())
    for i in range(12):
        _reg(S, f"pebbles_{i}", P.pebble(seed=i + 3, size=0.03))
    tk = _wild_turkey()
    S.extra["turkey"] = tk
    _reg(S, "wild_turkey", tk["root"])
    _reg(S, "beak_hang", A.empty("beak_hang"))
    S.extra["turkey_home"] = {k: tuple(tk[k].rotation_euler) for k in ("neck", "head", "beak_low", "body")}

    # ---- 세트 2: 옥상 (밤) → ROOF_OFF 로 이동
    pre_roof = set(bpy.data.objects)
    rsd = E3.build_rooftop("night")
    S.extra["roof_world"] = scene.world
    scene.world = apt_world
    off = A.empty("roof_offset", ROOF_OFF)
    roof_objs = [o for o in bpy.data.objects if o not in pre_roof]
    for o in roof_objs:
        if o.parent is None and o is not off:
            o.parent = off
            o.matrix_parent_inverse.identity()
    ox, oy, oz = ROOF_OFF
    rsd["anchors"] = {k: (v[0] + ox, v[1] + oy, v[2] + oz) for k, v in rsd["anchors"].items()}
    rsd["cams"] = {k: ((l[0] + ox, l[1] + oy, l[2] + oz), (t[0] + ox, t[1] + oy, t[2] + oz), lens)
                   for k, (l, t, lens) in rsd["cams"].items()}
    S.extra["roof"] = rsd
    S.extra["roof_objs"] = [o for o in roof_objs if o.type != "EMPTY"]
    S.extra["tank_lid_home"] = tuple(rsd["tank_lid"].rotation_euler)

    # 아파트 오브젝트 목록 (옥상 컷에서 숨김): 캐릭터·소품 제외
    reg_objs = set()
    for ob in S._props.values():
        st = [ob]
        while st:
            o = st.pop(); reg_objs.add(o); st.extend(o.children)
    S.extra["apt_objs"] = [o for o in before if o.type not in ("EMPTY", "CAMERA", "LIGHT") and o not in rig_objs and o not in reg_objs]
    # 아파트 쪽에서 새로 만든 고정물(오븐, 투입구)도 포함
    S.extra["apt_objs"] += [o for o in pre_roof - before if o.type not in ("EMPTY", "CAMERA", "LIGHT") and o not in reg_objs]
    S.extra["apt_objs"] = [o for o in S.extra["apt_objs"] if not o.hide_render]   # 원래 숨은 커터 등은 제외
    S.extra["roof_objs"] = [o for o in S.extra["roof_objs"] if not o.hide_render]
    S.extra["apt_world"] = apt_world
    S.extra["fridge_home"] = (tuple(S.rig_set["fridge_door_pivot"].location), tuple(S.rig_set["fridge_door_pivot"].rotation_euler))
    S.extra["_where"] = "apt"
    for o in S.extra["roof_objs"]:
        o.hide_render = True

    # set_apartment.light_set 은 scene.world 를 '재사용'해 노드를 덮어쓴다 → 옥상 월드가 오염되지 않게
    # 렌더가 끝날 때마다 아파트 월드로 되돌려 둔다 (다음 컷의 set_light 가 아파트 월드를 고치도록).
    def _restore_world(*_a):
        sc = bpy.context.scene
        if sc.world is S.extra["roof_world"]:
            sc.world = S.extra["apt_world"]
    bpy.app.handlers.render_post.append(_restore_world)


# ====================================================================== 공통 도우미
def X(S, key):
    return S._props[key]


def base(S, where="apt", window=0.0, slot=0.0, fridge_door="on", smoke_det=True):
    """모든 pose 의 첫 줄. 세트 전환·세트 변경 원위치·등록 소품 회전/스케일 초기화."""
    import set_apartment as SA
    bpy = S.bpy
    sc = bpy.context.scene
    ex = S.extra
    # 등록 소품: 회전/스케일/표시 초기화
    for key, (rot, scl) in ex["_homes"].items():
        ob = S._props[key]
        ob.rotation_euler = rot
        ob.scale = scl
    for p in ex["napkin_parts"].values():
        p.hide_render = False
    tk = ex["turkey"]
    for k, r in ex["turkey_home"].items():
        tk[k].rotation_euler = r
    # 세트 변경 원위치
    SA.open_window(S.sd, window)
    ex["slot_flap"].rotation_euler = (0, -R(80) * slot, 0)
    fp = S.rig_set["fridge_door_pivot"]
    fp.location, fp.rotation_euler = ex["fridge_home"]
    if fridge_door == "gone":
        fp.location = S.OFF
    elif fridge_door == "wall":   # 냉장고 왼쪽 벽(주방 앞)에 기대 세운 문
        fp.location = (1.74, -1.42, 0.0)
        fp.rotation_euler = (0, R(-8), R(-90))
    ex["oven_door"].rotation_euler = (0, 0, 0)
    if ex["oven_glow"] is not None:
        ex["oven_glow"].inputs["Emission Strength"].default_value = 0.0
    if ex.get("smoke_led") is not None:
        ex["smoke_led"].inputs["Emission Strength"].default_value = 0.0
    if smoke_det:
        S.show(X(S, "smoke_det"), SMOKE_DET_HOME)
    ex["roof"]["tank_lid"].rotation_euler = ex["tank_lid_home"]
    # 세트 전환
    if where != ex["_where"]:
        roof = where == "roof"
        for o in ex["roof_objs"]:
            o.hide_render = not roof
        for o in ex["apt_objs"]:
            o.hide_render = roof
        ex["_where"] = where
    for o in ex["apt_hidden"]:
        o.hide_render = True
    roof = where == "roof"
    for o in list(S.sd["lights"].values()):
        try:
            o.hide_render = roof
        except ReferenceError:
            pass
    if roof:
        if sc.world is not ex["roof_world"]:
            ex["apt_world"] = sc.world
            sc.world = ex["roof_world"]
    else:
        if sc.world is ex["roof_world"]:
            sc.world = ex["apt_world"]
        else:
            ex["apt_world"] = sc.world


def gerald(S, state, loc, turn=0.0, rot=None, parent=None, scale=None):
    """state: 'plain' | 'paint' | 'bite'. loc=바닥 중심."""
    ob = X(S, "gerald_" + state)
    return S.show(ob, loc, rot if rot is not None else (0, 0, turn), parent=parent, scale=scale)


def napkin(S, loc, rot=(0, 0, 0), parts=(), parent=None, scale=None):
    ob = X(S, "napkin")
    for k, p in S.extra["napkin_parts"].items():
        p.hide_render = k not in parts
    return S.show(ob, loc, rot, parent=parent, scale=scale)


def flap_flippers(S, t, hz=7.0, amp=55.0, base_up=40.0):
    """아델 날개 파닥파닥 (흥분/꽈아아악)."""
    a = S.adele
    s = math.sin(t * 2 * math.pi * hz)
    a.flip_l.rotation_euler = (0, R(-base_up - amp * (0.5 + 0.5 * s)), 0)
    a.flip_r.rotation_euler = (0, R(base_up + amp * (0.5 + 0.5 * s)), 0)


def adele_walk(S, t, rate=3.2, roll=16.0, flip=True):
    """제자리 뒤뚱 (위치는 직접 S.place)."""
    ph = t * 2 * math.pi * rate
    S.adele_body(roll=R(roll) * math.sin(ph), bob=0.014 * abs(math.sin(ph)))
    if flip:
        a = S.adele
        a.flip_l.rotation_euler = (0, R(-35 - 10 * math.sin(ph * 2)), 0)
        a.flip_r.rotation_euler = (0, R(35 + 10 * math.sin(ph * 2)), 0)


def larry_arms(S, l=None, r=None):
    """래리 팔 (upright 기준에 더하는 회전, 도): l/r = (x, y, z). x+ = 팔 앞으로/위로 든다."""
    L = S.larry
    for side, v in (("l", l), ("r", r)):
        if v is None:
            continue
        arm = getattr(L, f"arm_{side}")
        e = arm.rotation_euler
        arm.rotation_euler = (e.x + R(v[0]), e.y + R(v[1]), e.z + R(v[2]))


def hang_from_beak(S, ob, swing=0.0, local=(0.0, -0.16, -0.235), rot_z=R(90)):
    """제럴드 등을 아델 부리 끝에 '얼어붙게' 매단다. swing = 앞뒤 흔들림(라디안)."""
    h = X(S, "beak_hang")
    S.show(h, (0, -0.075, -0.01), (swing, 0, 0), parent=S.adele.head)
    S.show(ob, local, (0, 0, rot_z), parent=h)
    return h


# ====================================================================== 카메라
CAM_DOOR = Cam((-1.25, -1.05, 0.66), (-2.12, 0.5, 0.4), 30)
CAM_WINDOW_WIDE = Cam((0.86, -0.6, 0.66), (0.92, 1.95, 0.72), 25)   # (연출 검수) 아델이 왼쪽 끝에 잘려 뒤로 뺌
CAM_TABLE_WIDE = Cam((-2.2, -1.25, 0.72), (-1.05, 0.55, 0.42), 26)
CAM_COUCH_TWO = Cam((0.3, 0.6, 1.05), (-0.92, 1.42, 0.5), 30)   # (두발 재연출) 소파 오른쪽 앞에서 3/4 투샷 (테이블에 안 가림)
CAM_TABLE_HERO = Cam((-0.95, -1.12, 0.55), (-0.55, 0.42, 0.6), 26)


def cam_blend(c0, c1, x):
    return Cam(vlerp(c0.loc, c1.loc, x), vlerp(c0.target, c1.target, x), lerp(c0.lens, c1.lens, x), c1.fstop or c0.fstop,
               c1.focus)


# ====================================================================== 두발 시트콤 연기 도우미
def _l2w(px, py, turn, lx, ly, lz=0.0):
    """리그 로컬 (lx, ly) → 월드 (리그가 (px,py) 에 turn 으로 서 있을 때)."""
    c, s = math.cos(turn), math.sin(turn)
    return (px + lx * c - ly * s, py + lx * s + ly * c, lz)


def honey_prone(S, x, y, z, heading=R(90), pitch=0.0, rise=1.0, scl=(1.0, 1.0, 1.0)):
    """두발 허니를 엎드린(배가 바닥) 판자 자세로 눕힌다. 루트(=발)가 (x,y,z), 머리 쪽이 heading 방향(face_dir 값;
    기본 +X). pitch + = 머리 쪽이 아래로 처짐. rise 1 = 완전히 엎드림, 0 = 발을 축으로 일어선 상태(판자처럼 '벌떡')."""
    from mathutils import Matrix
    h = S.honey
    S.place(h, x, y, 0.0, z)
    m = (Matrix.Rotation(heading - R(90), 3, 'Z') @ Matrix.Rotation(pitch, 3, 'Y') @ Matrix.Rotation(R(90), 3, 'Z')
         @ Matrix.Rotation(R(90) * rise, 3, 'X'))
    h.root.rotation_euler = m.to_euler('XYZ')
    h.root.scale = scl


def adele_head_pt(S):
    a = S.adele
    return (a.root.location.x, a.root.location.y, 0.5 + a.root.location.z)


def honey_head_pt(S, z=0.52):
    h = S.honey
    return (h.root.location.x, h.root.location.y, z + h.root.location.z)


# ====================================================================== 콜드 오픈
ADELE_START = (-1.2, 0.5)
ADELE_READ = (-1.98, 0.9)
FLYER_LAND = (-2.0, 0.6)
FLY_PICK = (0.0, -0.25, 0.15)     # 아델 몸(body) 로컬: 바닥 집는 자리 (몸 30도 숙였을 때 바닥)
FLY_HOLD = (0.0, -0.17, 0.31)     # 아델 몸 로컬: 두 날개로 들고 읽는 자리
FLY_DROP = 8.42                   # 으쓱하며 전단지를 툭 떨어뜨림
FLY_Z = 0.016                     # 바닥 전단지 높이 (러그 위)


def c01_pose(S, t):
    """전단지가 우편 투입구로 → 아델이 뒤뚱 걸어가 부리로 집어 들고 두 날개로 펼쳐 읽음 →
    카메라 쪽으로 돌아서 '칠면조? 그게 뭔데.' (으쓱, 전단지 툭) → 바닥 전단지를 부리로 콕."""
    base(S, slot=ease(lin(t, 0.12, 0.25)) * (1 - ease(lin(t, 0.55, 0.7))) + 0.25 * wobble(t, 6, 1, 8, 0.7) ** 2)
    a = S.adele
    fl = X(S, "flyer")
    d_read = face_dir(FLYER_LAND[0] - ADELE_READ[0], FLYER_LAND[1] - ADELE_READ[1])
    d_cam = face_dir(0.6, -1.0)
    # ---- 아델 위치/방향
    if t < 0.7:
        S.place(a, ADELE_START[0], ADELE_START[1], face_dir(-0.6, -0.5))
        a.head.rotation_euler = (0, 0, R(-20) * ease(lin(t, 0.2, 0.45)))   # 덜컥 소리에 고개
        S.expr(a, {"neutral": 1.0})
    elif t < 7.0:
        HB.adele_walk(S, a, ADELE_START, ADELE_READ, 0.7, 1.55, t, rate=3.2, turn_to=d_read,
                      turn_from=face_dir(-0.6, -0.5))
    else:
        tt = ease(lin(t, 7.0, 7.4))
        S.place(a, ADELE_READ[0], ADELE_READ[1], lerp(d_read, d_cam, tt))
    turn = a.root.rotation_euler.z
    # ---- 집기 (1.75~2.35): 몸 숙여 부리로 → 들고 일어남
    pick = ease(lin(t, 1.62, 1.88)) * (1 - ease(lin(t, 2.0, 2.35)))
    hold = ease(lin(t, 2.0, 2.35)) * (1 - ease(lin(t, FLY_DROP, FLY_DROP + 0.12)))
    if 1.7 < t < 7.4:
        read = ease(lin(t, 2.2, 2.6)) * (1 - ease(lin(t, 7.0, 7.3)))
        S.adele_body(tilt=R(30) * pick + R(6) * read)
        a.head.rotation_euler = (R(22) * pick + R(16) * read, 0, R(6) * math.sin((t - 2.2) * 1.5) * read)
        S.expr(a, {"deadpan": 0.4} if t < 4.3 else {"angry": 0.35})
    for s in ("l", "r"):
        HB.adele_flip_aim(a, s, (0.25, -0.75, -0.6), face=(0, -1, 0.3), amt=pick)
        HB.adele_flip_aim(a, s, (0.5, -0.62, -0.6), face=(0.2, -1, 0.4), amt=hold)
    # ---- 전단지
    if t < 0.15:
        pass
    elif t < 1.15:
        x = lin(t, 0.15, 1.15)
        px = lerp(SLOT[0] + 0.05, FLYER_LAND[0], ease(x)) + 0.05 * math.sin(x * 9) * (1 - x)
        py = lerp(SLOT[1], FLYER_LAND[1], x) + 0.04 * math.sin(x * 7)
        pz = lerp(SLOT[2], FLY_Z, x ** 1.3)
        rx = R(-90) * (1 - ease(lin(t, 0.15, 0.4))) + R(25) * math.sin(x * 11) * (1 - x)
        ry = R(30) * math.sin(x * 8) * (1 - x)
        S.show(fl, (px, py, pz), (rx, ry, lerp(0.0, d_read, x)))
    elif t < 2.0:
        S.show(fl, (FLYER_LAND[0], FLYER_LAND[1], FLY_Z), (0, 0, d_read))
    elif t < FLY_DROP:
        u = ease(lin(t, 2.0, 2.35))
        loc = vlerp(FLY_PICK, FLY_HOLD, u)
        rot = (lerp(R(-30), R(-78), u), 0, 0)   # 바닥에 평평 → 세워서 글씨가 아델 쪽(+Y)
        S.show(fl, loc, rot, parent=a.body)
    else:   # 툭 떨어뜨림: 들고 있던 자리에서 팔랑 → 발 앞 바닥
        x = lin(t, FLY_DROP, FLY_DROP + 0.45)
        p0 = _l2w(ADELE_READ[0], ADELE_READ[1], d_cam, FLY_HOLD[0], FLY_HOLD[1], FLY_HOLD[2])
        p1 = _l2w(ADELE_READ[0], ADELE_READ[1], d_cam, 0.03, -0.24, FLY_Z)
        px, py = vlerp(p0[:2], p1[:2], x)
        pz = lerp(p0[2], FLY_Z, x ** 1.6)
        S.show(fl, (px + 0.03 * math.sin(x * 10) * (1 - x), py, pz),
               (lerp(R(-78), 0.0, x) + R(20) * math.sin(x * 9) * (1 - x), 0, d_cam))
    # ---- 7.0~ : 카메라 쪽으로 돌아서 "칠면조? 그게 뭔데." — 으쓱
    if t > 7.0:
        shrug = back(lin(t, 8.4, 8.62)) * (1 - ease(lin(t, 9.6, 9.9)))
        HB.adele_pose_shrug(a, shrug)
        S.expr(a, {"smug": 0.6 * (1 - shrug), "angry": 0.4 * shrug})
        if t < 8.4:
            HB.look_at(a, CAM_DOOR.loc, 0.6 * ease(lin(t, 7.2, 7.5)))
        if t > 9.95:   # 바닥 전단지를 부리로 콕 (마무리)
            pk = hop(t, 9.95, 0.3, 1.0)
            S.adele_body(tilt=R(32) * pk)
            a.head.rotation_euler.x += R(20) * pk


CAM_C01_MED = Cam((-1.62, -0.42, 0.6), (-1.98, 0.86, 0.36), 34)   # (연출 검수) 전단지 읽기/대사용 미디엄 싱글


def c01_cam(S, t):
    return CAM_DOOR if t < 2.3 else CAM_C01_MED   # 와이드로 상황 → 집어 들면 미디엄으로 컷인


# ---- c02: 허니가 우편 투입구로 치약처럼 (머리부터 '슈퍼맨' 자세로 쭈욱) → 퐁 → 철퍼덕 엎드림
HONEY_FEET = (-2.42, 0.5)          # 엎드렸을 때 발(루트) 자리, 머리는 +X 쪽
PRONE_Z = 0.1                      # 엎드린 허니 루트 높이 (배가 바닥에 닿게)
ADELE_C02 = (-1.4, 0.2)
CAM_SLOT_CLOSE = Cam((-1.85, 1.0, 0.95), (-2.45, 0.45, 0.48), 28)
CAM_SLOT_MED = Cam((-1.74, -1.6, 0.62), (-1.83, 0.35, 0.28), 30)


def _superman(h, amt=1.0):
    """두 팔을 머리 위(몸 축 앞)로 쭉 — 투입구 통과/엎드림 자세."""
    for s in ("l", "r"):
        HB.arm(h, s, fwd=172, out=4, bend=4, amt=amt)


def c02_pose(S, t):
    POP = 2.75
    if t < POP + 0.15:
        flap = 1.0 if t > 0.15 else ease(lin(t, 0.0, 0.15))
    else:
        flap = (1 - ease(lin(t, POP + 0.15, POP + 0.3))) + 0.2 * abs(wobble(t, 7, 1, 9, POP + 0.3))
    base(S, slot=flap)
    h = S.honey
    sx, sy, sz = 0.62, 0.32, 1.38      # 납작(폭 x, 두께 y) + 길쭉(키 z) — 투입구 0.26 x 0.07
    Lh = 0.6 * sz                       # 발(루트)~머리 끝 길이
    if t < POP:
        # 꾸역꾸역: 밀었다 멈췄다
        k = lin(t, 0.25, POP)
        e = max(0.0, (Lh + 0.02) * (k + 0.025 * math.sin(k * 40) * (1 - k)))
        pitch = R(26) * min(1.0, e / 0.6)
        dx, dz = math.cos(pitch), -math.sin(pitch)
        s = e - Lh
        honey_prone(S, SLOT[0] + dx * s, SLOT[1], SLOT[2] + dz * s, pitch=pitch, scl=(sx, sy, sz))
        for s in ("l", "r"):   # 팔은 몸에 딱 붙여 '치약' 실루엣, 머리(얼굴)가 먼저 나온다
            HB.arm(h, s, fwd=-8, out=-4, bend=5)
        HB.head(h, up=48 + 6 * math.sin(t * 12))     # 앞(카메라 쪽)을 보며 밀어냄
        S.expr(h, {"deadpan": 1.0})
    else:
        # 퐁! → 원래 모양으로 튕겨 돌아오고 바닥에 철퍼덕
        u = lin(t, POP, POP + 0.32)
        z = lerp(SLOT[2] - 0.05, PRONE_Z, u ** 2)
        x = lerp(SLOT[0] + 0.02, HONEY_FEET[0], ease(u))
        rs = back(lin(t, POP, POP + 0.22), 2.5)
        scl = (lerp(sx, 1.0, rs), lerp(sy, 1.0, rs), lerp(sz, 1.0, rs))
        if t > POP + 0.32:   # 착지 스쿼시 (납작)
            q = lin(t, POP + 0.32, POP + 0.6)
            sq = math.sin(math.pi * q) * 0.3 if q < 1 else 0.0
            scl = (1 + sq * 0.4, 1 - sq, 1 + sq * 0.15)
        honey_prone(S, x, HONEY_FEET[1], z, pitch=R(26) * (1 - ease(u)), scl=scl)
        _superman(h)
        # 엎드린 채 턱만 들어 아델을 봄 (무표정)
        HB.head(h, up=lerp(35, 62, ease(lin(t, POP + 0.5, POP + 0.9))), turn=-8 * ease(lin(t, 5.2, 5.6)))
        S.expr(h, {"deadpan": 1.0})
    # ---- 아델
    a = S.adele
    S.place(a, ADELE_C02[0], ADELE_C02[1], face_dir(SLOT[0] - ADELE_C02[0], SLOT[1] - ADELE_C02[1]))
    jump = hop(t, POP + 0.05, 0.3, 0.09)
    S.adele_body(lift=jump, tilt=R(-10) * ease(lin(t, POP, POP + 0.1)) * (1 - ease(lin(t, POP + 0.5, POP + 0.8))))
    S.expr(a, {"wide": 1.0} if t < 3.4 else {"angry": 1.0})
    HB.adele_pose_flail(a, t, 0.45 * ease(lin(t, POP, POP + 0.1)) * (1 - ease(lin(t, POP + 0.5, POP + 0.8))), hz=6)
    if 3.35 < t < 5.4:     # "문 안 잠겼는데!" — 날개로 문고리를 쭉 가리킴
        p = back(lin(t, 3.35, 3.55)) * (1 - ease(lin(t, 5.1, 5.4)))
        knob = S.sd["objects"]["door_knob"]
        kp = HB.world_matrix(knob).translation
        HB.adele_pose_point(a, "r", (kp.x, kp.y, kp.z), p)
        HB.adele_flip(a, "l", 30, -10, amt=p)
        S.adele_body(tilt=R(-6) * p)
    if t > 5.2:   # 허니를 내려다봄 → 날개 허리에
        k = ease(lin(t, 5.2, 5.5))
        HB.look_at(a, (HONEY_FEET[0] + 0.5, HONEY_FEET[1], 0.1), k)
        HB.adele_pose_hands_on_hips(a, ease(lin(t, 5.5, 5.9)))


def c02_cam(S, t):
    return CAM_SLOT_CLOSE if t < 2.8 else CAM_SLOT_MED


# ---- c03: 허니가 판자처럼 벌떡 일어나 몸 털기 → 밤 또르르 → "그거 내 돌이야?" / 홱 낚아채 "밤이야." 우적
NUT_STOP = (-1.6, 0.17)
HONEY_SNATCH = (-1.92, 0.22)      # 밤 앞에서 웅크리는 자리 (앞발이 밤에 닿게)
CAM_C03 = Cam((-1.9, -1.85, 0.5), (-1.9, 0.35, 0.3), 27)
CAM_C03_TIGHT = Cam((-1.6, -1.15, 0.5), (-1.66, 0.25, 0.35), 30, 4.0, (-1.66, 0.25, 0.4))


def c03_pose(S, t):
    base(S)
    h, a = S.honey, S.adele
    hx, hy = HONEY_FEET
    face_a = face_dir(ADELE_C02[0] - hx, ADELE_C02[1] - hy)
    cheat = face_dir(0.75, -1.0)     # 아델 쪽 + 카메라 3/4
    nut = X(S, "chestnut")
    # ---- 허니
    if t < 0.6:   # 발을 축으로 판자처럼 '벌떡'
        r = 1 - back(lin(t, 0.1, 0.5), 1.2)
        honey_prone(S, hx, hy, PRONE_Z * max(0.0, r), rise=r)
        _superman(h, max(0.0, min(1.0, r * 1.5)))
        HB.head(h, up=62 * max(0.0, r))
    elif t < 3.9:
        S.place(h, hx, hy, face_a)
        # 몸 털기 (0.6~1.4): 개처럼 상체를 좌우로 비틀어 턴다
        sh = wobble(t, 7.5, 1.0, 3.5, 0.6) * (1 - lin(t, 1.2, 1.45))
        h.hips.rotation_euler.z += R(22) * sh
        h.hips.rotation_euler.y += R(8) * sh
        h.neck.rotation_euler.z -= R(16) * sh
        for s in ("l", "r"):
            HB.arm(h, s, fwd=20, out=35 + 15 * sh * (1 if s == "l" else -1), bend=30)
        if t > 1.45:   # 밤이 굴러가는 걸 / 아델을 무표정으로 봄
            HB.look_at(h, (NUT_STOP[0], NUT_STOP[1], 0.05) if t < 2.6 else adele_head_pt(S), ease(lin(t, 1.45, 1.8)))
            HB.arms_crossed(h, ease(lin(t, 2.0, 2.4)) * (1 - ease(lin(t, 3.7, 3.9))))
    else:
        HB.arms_rest(h)
        walking = HB.walk(S, h, (hx, hy), HONEY_SNATCH, 3.9, 4.15, t, rate=3.4, turn_to=face_dir(1.0, -0.15))
        crouch = ease(lin(t, 4.05, 4.25)) * (1 - ease(lin(t, 4.4, 4.7)))
        if crouch > 0:
            HB.dig(h, crouch, 0.0, hz=0.0)
        if t > 4.4:
            k = ease(lin(t, 4.6, 4.95))
            S.place(h, HONEY_SNATCH[0], HONEY_SNATCH[1], lerp(face_dir(1.0, -0.15), cheat, k))
            # 밤을 든 앞발을 들어 아델에게 보여줌 → 5.9 입에 쏙
            show = ease(lin(t, 4.45, 4.75)) * (1 - ease(lin(t, 6.15, 6.4)))
            HB.reach(h, "r", (0.06, -0.19, 0.2), pole=(1.0, 0.4, -0.8), amt=show * (1 - ease(lin(t, 5.75, 5.95))))
            HB.reach(h, "r", (0.02, -0.12, 0.33), pole=(1.0, 0.2, -0.6), amt=show * ease(lin(t, 5.75, 5.95)))
            HB.look_at(h, adele_head_pt(S), 0.7 * (1 - ease(lin(t, 5.6, 5.9))))
            if t > 6.0:   # 씹으며 카메라 쪽을 멍하니
                HB.look_at(h, CAM_C03.loc, 0.5 * ease(lin(t, 6.2, 6.6)))
    S.expr(h, {"deadpan": 1.0})
    # ---- 밤: 털 때 옆구리에서 또르르 → 아델 발 앞
    if t < 0.95:
        pass
    elif t < 4.22:
        x = lin(t, 0.95, 1.9)
        p0 = (hx + 0.08, hy - 0.1)
        px, py = vlerp(p0, NUT_STOP, 1 - (1 - x) ** 2)
        pz = 0.25 * (1 - lin(t, 0.95, 1.1)) ** 2 + hop(t, 1.1, 0.22, 0.04)
        S.show(nut, (px, py, pz), (0, R(900) * (1 - (1 - x) ** 2), R(30)), scale=1.5)
    elif t < 6.0:   # 앞발 안
        HB.hold(h, "r", nut, loc=(0, -0.025, -0.03), rot=(0, 0, 0), scale=1.5)
    elif t < 7.6:   # 입속 (씹는 중)
        S.show(nut, (0, -0.05, -0.012), (0, 0, 0), parent=h.jaw, scale=1.2)
    # ---- 아델
    S.place(a, ADELE_C02[0], ADELE_C02[1], face_dir(-1.0, -0.35))
    look = ease(lin(t, 1.3, 1.7))
    HB.look_at(a, (NUT_STOP[0], NUT_STOP[1], 0.0), look * (1 - ease(lin(t, 4.1, 4.4))))
    if t < 1.3:
        S.expr(a, {"angry": 0.5})
        HB.adele_pose_hands_on_hips(a, 1 - ease(lin(t, 0.8, 1.2)))
    elif t < 4.1:
        S.expr(a, {"wide": 1.0})
        S.adele_body(tilt=R(10) * look)
        # "그거 내 돌이야?" — 밤을 가리킴
        HB.adele_pose_point(a, "l", (NUT_STOP[0], NUT_STOP[1], 0.02), back(lin(t, 1.75, 1.95)) * (1 - ease(lin(t, 3.6, 3.9))),
                            look=False)
    else:   # 허니가 낚아챔 → 충격 → 허니를 노려봄
        k = back(lin(t, 4.15, 4.35))
        S.expr(a, {"shock": 1.0} if t < 5.0 else {"angry": 1.0})
        S.adele_body(tilt=R(-12) * k * (1 - ease(lin(t, 5.0, 5.4))), lift=hop(t, 4.15, 0.25, 0.05))
        for s in ("l", "r"):
            HB.adele_flip(a, s, 70 * k * (1 - ease(lin(t, 5.0, 5.4))), 20)
        HB.adele_pose_hands_on_hips(a, ease(lin(t, 5.2, 5.6)))
        HB.look_at(a, honey_head_pt(S, 0.45), ease(lin(t, 4.3, 4.6)))
    # 허니 씹기 (6.05~)
    if t > 6.0:
        S.talk_override(h, 0.35 + 0.35 * math.sin(t * 22))


def c03_cam(S, t):
    return CAM_C03 if t < 4.45 else CAM_C03_TIGHT


# ---- c04: 래리가 창문으로 쓰레기봉투를 끌고 들어옴
ADELE_C04 = (0.3, 1.45)
HONEY_C04 = (1.4, 1.22)
LARRY_IN = (0.92, 1.9)
BAG_IN = (1.28, 1.86)


def c04_pose(S, t):
    win = back(lin(t, 0.15, 0.45), 1.3)
    base(S, window=min(1.05, win))
    L, a, h = S.larry, S.adele, S.honey
    lx, ly = 1.15, 2.6
    if t < 0.95:      # 창턱 밖에서 쑥 올라옴
        z = lerp(-0.1, 0.72, back(lin(t, 0.45, 0.85)))
        S.place(L, lx, ly + 0.15 * (1 - lin(t, 0.45, 0.85)), 0.0, z)
        S.L.larry_pose(L, "upright")
    elif t < 1.65:    # 창턱 위에서 '짠'
        S.place(L, lx, ly, 0.0, 0.72)
        S.L.larry_pose(L, "upright")
        up = back(lin(t, 0.95, 1.15))
        larry_arms(S, l=(80 * up, 0, -30 * up), r=(80 * up, 0, -30 * up))
    elif t < 2.05:    # 뛰어내림 (라디에이터 넘어)
        u = lin(t, 1.65, 2.05)
        x, y = vlerp((lx, ly), LARRY_IN, ease(u))
        z = lerp(0.72, 0.0, u) + hop(t, 1.65, 0.4, 0.25)
        S.place(L, x, y, lerp(0.0, face_dir(0.2, 1.0), u), z)
        S.L.larry_pose(L, lerp(1.0, 0.4, math.sin(math.pi * u)))
    elif t < 2.75:    # 돌아서 봉투를 끌어당김
        S.place(L, LARRY_IN[0], LARRY_IN[1], face_dir(0.25, 1.0))
        S.L.larry_pose(L, "upright")
        pull = ease(lin(t, 2.1, 2.55))
        larry_arms(S, l=(60 - 40 * pull, 0, 0), r=(60 - 40 * pull, 0, 0))
        S.L.larry_grab(L, "l", 1.0); S.L.larry_grab(L, "r", 1.0)
        L.root.rotation_euler.x = R(-10) * pull
    else:             # 카메라 보고 "해피 땡스기빙!"
        k = ease(lin(t, 2.75, 3.0))
        S.place(L, LARRY_IN[0], LARRY_IN[1], lerp(face_dir(0.25, 1.0), face_dir(-0.45, -1.0), k))
        S.L.larry_pose(L, "upright")
        spread = back(lin(t, 2.8, 3.05)) * (1 - ease(lin(t, 5.2, 5.6)))
        larry_arms(S, l=(70 * spread, 0, -45 * spread), r=(70 * spread, 0, -45 * spread))
        if 7.5 < t < 9.0:   # "굽는 새." — 봉투 툭툭
            pat = abs(math.sin((t - 7.5) * 9)) * (1 - ease(lin(t, 8.7, 9.0)))
            larry_arms(S, r=(35 + 15 * pat, 0, 25))
            L.root.rotation_euler.z += R(20)
    # 봉투
    bag = X(S, "bag")
    if t < 2.1:
        S.show(bag, (lx, ly + 0.45, -0.2), (0, 0, 0))   # 창밖 (안 보임)
    else:
        u = lin(t, 2.1, 2.55)
        x, y = vlerp((lx, ly + 0.3), BAG_IN, ease(u))
        z = lerp(0.55, 0.0, u) + hop(t, 2.1, 0.45, 0.35)
        sq = 1 - 0.18 * math.sin(math.pi * lin(t, 2.55, 2.8)) if t > 2.55 else 1.0
        S.show(bag, (x, y, max(0.0, z)), (R(-30) * (1 - u), 0, R(15)), scale=(1 / sq ** 0.5, 1 / sq ** 0.5, sq))
    # ---- 아델: 창문을 보다가 "칠면조가… 뭔데?"(으쓱) → "굽는 새." 에 굳음 → "꽈아아악?!" (카메라 쪽 허둥지둥)
    d_larry = face_dir(LARRY_IN[0] - ADELE_C04[0], LARRY_IN[1] - ADELE_C04[1])
    d_cheat = face_dir(0.75, -0.55)     # 래리 쪽이되 몸을 카메라로 3/4 열어 둠 (고개만 래리)
    S.place(a, ADELE_C04[0], ADELE_C04[1], lerp(d_larry, d_cheat, ease(lin(t, 2.9, 3.3))))
    if t < 9.0:
        HB.look_at(a, (LARRY_IN[0], LARRY_IN[1], 0.6), 0.8 * ease(lin(t, 0.3, 0.6)))
    if t < 0.5:
        S.expr(a, {"neutral": 1.0})
    elif t < 5.6:
        S.expr(a, {"wide": 0.7})
        HB.adele_pose_arms_crossed(a, ease(lin(t, 3.6, 4.0)) * (1 - ease(lin(t, 5.4, 5.65))))
    elif t < 9.05:
        S.expr(a, {"deadpan": 0.3} if t < 7.6 else {"wide": 1.0})
        HB.adele_pose_shrug(a, back(lin(t, 5.65, 5.9)) * (1 - ease(lin(t, 7.2, 7.5))))
        if t > 7.6:   # "굽는 새." — 그대로 굳음
            S.adele_body(lift=0.012 * ease(lin(t, 7.7, 7.9)))
    else:
        # 꽈아아악은 카메라 쪽으로 휙 돌아서 — 허둥지둥 날개가 정면 실루엣으로 읽히게
        k = back(lin(t, 9.0, 9.2), 2.0)
        S.place(a, ADELE_C04[0], ADELE_C04[1], lerp(d_cheat, face_dir(0.15, -1.0), k))
        S.expr(a, {"shock": 1.0})
        fl = 1 - ease(lin(t, 10.1, 10.6))
        HB.adele_pose_flail(a, t, fl, hz=7)
        S.adele_body(lift=hop(t, 9.1, 0.45, 0.14) + hop(t, 9.55, 0.4, 0.08),
                     tilt=R(-12) * (1 - ease(lin(t, 10.0, 10.5))))
        a.head.rotation_euler = (R(-25) * (1 - ease(lin(t, 10.0, 10.5))), 0, 0)
    # ---- 허니: 뒤에 서서 팔짱, 아직 밤을 우물우물 (무관심) → 꽈아아악에 천천히 카메라를 봄
    S.place(h, HONEY_C04[0], HONEY_C04[1], face_dir(-0.95, -0.65))   # 3/4: 은색 망토 옆줄이 보이게
    HB.arms_crossed(h)
    S.expr(h, {"deadpan": 1.0} if t < 9.3 else {"sleepy": 0.5, "deadpan": 0.5})
    S.talk_override(h, max(0.0, 0.25 * math.sin(t * 9)) if t < 2.5 else 0.0)
    if t < 9.3:
        HB.look_at(h, (LARRY_IN[0], LARRY_IN[1], 0.55), 0.7 * ease(lin(t, 0.5, 1.0)))
    else:
        HB.look_at(h, CAM_WINDOW_WIDE.loc, ease(lin(t, 9.4, 9.9)))


def c04_cam(S, t):
    return CAM_WINDOW_WIDE


# ====================================================================== 1막
ADELE_C06 = (-1.78, 0.22)
LARRY_C06 = (-0.5, 0.3)


def c06_pose(S, t):
    """봉투 벗기기 → 냉동 칠면조 → 3단 상승 → 기절(배부터 쿵) → 허니가 앞을 걸어 지나가며 '상관없어.'"""
    base(S)
    L, a, h = S.larry, S.adele, S.honey
    gerald(S, "plain", (GERALD_SPOT[0], GERALD_SPOT[1], TABLE_Z), R(8))
    # 봉투: 0.25 에 확 벗겨 오른쪽 위로 날아감
    bag = X(S, "bag")
    if t < 0.75:
        u = lin(t, 0.25, 0.75)
        S.show(bag, (lerp(GERALD_SPOT[0], 0.6, u), lerp(GERALD_SPOT[1], 0.3, u), TABLE_Z - 0.02 + 1.4 * u - 0.6 * u * u),
               (0, R(-200) * u, 0), scale=(1.0, 1.0, 1.0 + 0.5 * u))
    # 냉기 김
    if t > 0.3:
        ph = ((t - 0.3) * 0.3) % 1.0
        S.show(X(S, "frost_puff"), (GERALD_SPOT[0] + 0.05 * math.sin(t), GERALD_SPOT[1], TABLE_Z + 0.12 + 0.25 * ph), (0, 0, t * 0.3),
               scale=(0.3 + 0.6 * ph) * (1 - ph))
    # 래리: 테이블 오른쪽, 레시피 낭독
    S.place(L, LARRY_C06[0], LARRY_C06[1], face_dir(-1.0, -0.35))
    S.L.larry_pose(L, "upright")
    if t < 0.75:
        yank = ease(lin(t, 0.0, 0.25)) * (1 - ease(lin(t, 0.3, 0.75)))
        larry_arms(S, l=(60 + 60 * yank, 0, 20), r=(60 + 60 * yank, 0, 20))
        S.L.larry_grab(L, "l", 1.0); S.L.larry_grab(L, "r", 1.0)
    if 2.6 < t < 4.0 or 5.4 < t < 7.1:   # 손가락 하나 들고 설명
        k = back(lin(t, 2.6 if t < 4.5 else 5.4, (2.6 if t < 4.5 else 5.4) + 0.2))
        larry_arms(S, r=(70 * k, 0, -10 * k))
    # 아델: "새를?! 굽는다고?!" / "네 시간?!" — 두 번 펄쩍, 날개 번쩍 → "350도." 에 굳음 → 판자처럼 앞으로 쿵
    lean = ease(lin(t, 0.9, 1.1)) * 0.6 + ease(lin(t, 4.15, 4.35)) * 0.4
    d = face_dir(LARRY_C06[0] - ADELE_C06[0], LARRY_C06[1] - ADELE_C06[1] - 0.25)
    if t < 7.55:
        stepx = 0.12 * ease(lin(t, 4.15, 4.4))
        S.place(a, ADELE_C06[0] + stepx, ADELE_C06[1], d)
        S.adele_body(tilt=R(-8) * lean, lift=hop(t, 0.9, 0.25, 0.05) + hop(t, 4.15, 0.25, 0.08))
        up = back(lin(t, 0.9, 1.1)) * (1 - ease(lin(t, 2.5, 2.8))) + back(lin(t, 4.15, 4.35)) * (1 - ease(lin(t, 5.4, 5.7)))
        for s in ("l", "r"):
            HB.adele_flip(a, s, 15 + 110 * up, 15 * up)
        HB.look_at(a, (LARRY_C06[0], LARRY_C06[1], 0.6), 0.7)
        if t < 0.9:
            S.expr(a, {"wide": ease(lin(t, 0.3, 0.6))})
        elif t < 5.4:
            S.expr(a, {"shock": 1.0})
        else:   # "350도." — 굳어서 흰 눈 테두리 최대 (날개 꼿꼿이 옆으로)
            S.expr(a, {"wide": 1.0})
            for s in ("l", "r"):
                HB.adele_flip(a, s, 8, 0, amt=ease(lin(t, 5.6, 5.9)))
            a.head.rotation_euler.z += R(-6) * math.sin(t * 40) * lin(t, 6.8, 7.5)  # 파르르
    else:   # 7.55 배부터 앞으로 쿵 (판자처럼)
        S.place(a, ADELE_C06[0] + 0.12, ADELE_C06[1], d)
        f = lin(t, 7.55, 7.95)
        fall = f * f
        bounce = hop(t, 7.95, 0.18, 0.03)
        S.adele_body(tilt=R(90) * fall, lift=0.13 * fall + bounce)
        S.expr(a, {"wide": 1.0} if t < 8.0 else {"sleepy": 0.0, "shock": 0.3})
        a._force_blink = 1.0 if t > 8.0 else None
        flut = math.sin(t * 45) * (1 - lin(t, 8.0, 9.6)) if t > 8.0 else 0.0
        for s in ("l", "r"):
            HB.adele_flip(a, s, 10 + 14 * flut, 0, twist=0)
    # 허니: 전경을 왼→오 걸어 지나가며 (쓰러진 아델을 흘끗) "상관없어."
    if t > 8.5:
        HB.walk(S, h, (-2.45, 0.05), (-0.75, -0.55), 8.6, 11.8, t, rate=1.8)
        HB.look_at(h, (ADELE_C06[0] + 0.4, ADELE_C06[1], 0.05), HB.env(t, 8.85, 10.3, fade=0.3) * 0.8)
        S.expr(h, {"deadpan": 1.0})


def c06_cam(S, t):
    return CAM_TABLE_WIDE


# ---- c07: 소파 — 감사한 거 세 개. 허니는 소파에 사람처럼 앉아 무릎 위 냅킨에 크레용으로 쓴다.
HONEY_C07 = (-0.66, 1.62)         # 소파 오른쪽 자리 (방석 앞쪽)
HONEY_C07_TURN = R(-28)          # 래리 쪽 + 카메라 3/4
LARRY_C07 = (-0.98, 1.27)        # 커피 테이블과 소파 사이 바닥에 서서
NAP_LOCAL = (0.0, -0.17, 0.035)   # 냅킨: 허니 hips 로컬 (무릎/허벅지 위)


def c07_pose(S, t):
    base(S)
    L, h = S.larry, S.honey
    HB.sit_at(S, h, HONEY_C07[0], HONEY_C07[1], COUCH_Z - 0.03, HONEY_C07_TURN)
    S.expr(h, {"deadpan": 1.0})
    S.place(L, LARRY_C07[0], LARRY_C07[1], face_dir(0.8, 0.55))
    S.L.larry_pose(L, "upright")
    # 냅킨 글씨: 꿀(3.35) / 꿀(6.75) — 허니 무릎 위
    parts = []
    if t > 3.35: parts.append("w1")
    if t > 6.75: parts.append("w2")
    napkin(S, NAP_LOCAL, (R(6), 0, 0), parts, parent=h.hips)   # 글씨 위쪽이 허니 쪽 → 앞(관객)에서 읽힘
    # 크레용: 래리가 허니에게 쥐여 줌 (0.15~0.75)
    cr = X(S, "crayon")
    give = back(lin(t, 0.15, 0.55)) * (1 - ease(lin(t, 0.75, 1.0)))
    if t < 0.7:
        S.show(cr, (0.0, -0.03, 0.0), (R(90), 0, 0), parent=L.hand_r)
        larry_arms(S, r=(40 + 50 * give, 0, -25 * give))
        S.L.larry_grab(L, "r", 1.0)
    else:
        HB.hold(h, "r", cr, loc=(0.0, -0.02, -0.02), rot=(R(150), 0, 0))
    # 허니: 크레용 받기 (0.4~0.8) → 무릎 위 냅킨에 쓰기 (2.95 / 6.0 / 6.5)
    take = ease(lin(t, 0.35, 0.6)) * (1 - ease(lin(t, 0.75, 1.05)))
    HB.reach(h, "r", (-0.02, -0.25, 0.22), pole=(1.0, 0.3, -0.6), amt=take)
    write = 0.0
    for t0 in (2.95, 6.0, 6.5):
        if t0 - 0.15 < t < t0 + 0.6:
            write = max(write, math.sin(math.pi * lin(t, t0 - 0.15, t0 + 0.6)))
    hold = ease(lin(t, 0.9, 1.3)) * (1 - ease(lin(t, 11.7, 12.05)))   # 인서트 땐 손을 치워 글씨가 보이게
    scrib = 0.012 * math.sin(t * 30) * write
    HB.reach(h, "r", (0.04 + scrib, -0.17 - 0.02 * write, 0.12 - 0.05 * write), pole=(1.0, 0.3, -0.5), amt=hold)
    HB.reach(h, "l", (-0.08, -0.19, 0.06), pole=(1.0, 0.3, -0.5), amt=hold * 0.8)    # 냅킨 귀퉁이 누름
    HB.head(h, up=-24 * write, turn=6 * write)
    # 래리 제스처
    if 0.75 < t < 2.4:
        larry_arms(S, r=(50, 0, -10))
    if 3.75 < t < 5.0:   # "두 개 더." 손가락 둘
        larry_arms(S, r=(75 * back(lin(t, 3.75, 3.95)), 0, -15))
    if 7.25 < t < 8.6:   # "꿀 말고!" 두 팔 번쩍
        k = back(lin(t, 7.25, 7.45)) * (1 - ease(lin(t, 8.3, 8.6)))
        larry_arms(S, l=(95 * k, 0, -35 * k), r=(95 * k, 0, -35 * k))
        L.neck.rotation_euler.x += R(-12) * k
    if t > 9.6:   # "그럼 없어." 에 래리 손으로 얼굴 (한숨)
        k = ease(lin(t, 10.3, 10.7))
        larry_arms(S, r=(120 * k, 0, -40 * k))
        L.neck.rotation_euler.x += R(14) * k
    # 8.6~9.6: 정적 — 허니 천천히 래리를 올려다봄 → "……그럼 없어."
    if 1.2 < t < 2.9:
        HB.look_at(h, (LARRY_C07[0], LARRY_C07[1], 0.65), ease(lin(t, 1.2, 1.5)) * (1 - ease(lin(t, 2.6, 2.9))))
    HB.look_at(h, (LARRY_C07[0], LARRY_C07[1], 0.7), ease(lin(t, 8.6, 9.5)))


def c07_cam(S, t):
    if t > 12.1:   # 냅킨 인서트 (허니 무릎 위)
        m = HB.world_matrix(X(S, "napkin"))
        c = m.translation
        fwd = m.to_3x3() @ S.V((0.0, 1.0, 0.0))     # 냅킨 로컬 +Y = 글씨 위쪽
        return Cam((c.x - fwd.x * 0.2, c.y - fwd.y * 0.2, c.z + 0.42), (c.x, c.y, c.z), 42)
    return CAM_COUCH_TWO


# ---- c08: 아델이 칠면조 앞을 막아섬
ADELE_GUARD = (-0.7, 0.62)


def c08_pose(S, t):
    base(S)
    L, a = S.larry, S.adele
    gerald(S, "plain", (GERALD_SPOT[0], GERALD_SPOT[1], TABLE_Z), R(8))
    # 래리: 테이블 오른쪽에서 손을 뻗음
    S.place(L, -0.28, 0.18, face_dir(-0.8, 0.9))
    S.L.larry_pose(L, "upright")
    if t < 3.4:
        up = back(lin(t, 0.45, 0.65)) * (1 - ease(lin(t, 1.3, 1.6)))      # "윗집" 위를 가리킴
        reach = ease(lin(t, 2.2, 3.2))
        larry_arms(S, l=(110 * up + 55 * reach, 0, -10), r=(55 * reach, 0, 0))
        S.L.larry_grab(L, "l", 0.0)
    else:               # 아델에 막혀 움찔
        k = ease(lin(t, 3.4, 3.7))
        larry_arms(S, l=(55 - 30 * k, 0, 0), r=(55 - 30 * k, 0, 0))
        S.place(L, -0.28 + 0.05 * k, 0.18 - 0.05 * k, face_dir(-0.8, 0.9))
        if t > 6.0:
            larry_arms(S, r=(40 * back(lin(t, 6.0, 6.2)), 0, -20))
    # 아델: 3.35 화면 밖에서 크게 점프 → 테이블 위 착지, 날개 활짝 ("이 새는 내가 지킨다!")
    if t < 3.35:
        S.place(a, -2.2, 0.3, 0.0)   # 화면 밖
    else:
        u = lin(t, 3.35, 3.75)
        x, y = vlerp((-1.55, 0.25), ADELE_GUARD, ease(u))
        z = lerp(0.0, TABLE_Z, u) + hop(t, 3.35, 0.4, 0.35)
        S.place(a, x, y, face_dir(0.35, -1.0), z)    # 3/4 정면: 래리와 카메라 사이를 보고 날개를 활짝
        spread = back(lin(t, 3.7, 3.95), 2.4)
        for s in ("l", "r"):
            HB.adele_flip(a, s, 15 + 90 * spread, 5 * spread)
        land = math.sin(math.pi * lin(t, 3.75, 3.95)) if t < 3.95 else 0.0
        S.adele_body(tilt=R(-10) * spread, bob=-0.03 * land)
        S.expr(a, {"angry": 1.0} if t < 6.0 else {"angry": 0.6, "shock": 0.4})
        if t < 6.0:
            HB.look_at(a, (-0.28, 0.18, 0.7), ease(lin(t, 3.8, 4.1)))
        else:   # "깃털도 없어." — 래리 말에 고개 돌려 제럴드를 내려다봄
            look = ease(lin(t, 7.0, 7.5))
            HB.look_at(a, (-0.28, 0.18, 0.7), 1 - look)
            a.head.rotation_euler.x += R(20) * look
            a.head.rotation_euler.z += R(110) * look


def c08_cam(S, t):
    return CAM_TABLE_HERO


# ---- c09: 끌어안기 → 부리가 얼어붙음 → 칠면조 매단 채 거실 한 바퀴 (두발 뒤뚱)
ADELE_HUG = (-1.0, 0.99)
CAM_HUG = Cam((-0.92, 0.0, 0.86), (-1.0, 0.85, 0.74), 36, 4.0, (-1.0, 0.85, 0.8))
CAM_LAP = Cam((-0.95, -1.35, 0.68), (-0.95, 0.45, 0.4), 24)
LAP_C = (-1.0, 0.02)
LAP_R = 0.42
LAP_RX = 0.3                      # 9:16 화면 안에 들도록 가로는 좁은 타원
HONEY_C09 = (-0.6, 1.62)


def c09_pose(S, t):
    base(S)
    a, h = S.adele, S.honey
    gp = (GERALD_SPOT[0], GERALD_SPOT[1] - 0.08, TABLE_Z)
    d = face_dir(gp[0] - ADELE_HUG[0], gp[1] - ADELE_HUG[1])
    # 허니: 소파에 앉아 팔짱 끼고 구경
    HB.sit_at(S, h, HONEY_C09[0], HONEY_C09[1], COUCH_Z - 0.03, R(-12))
    HB.arms_crossed(h)
    S.expr(h, {"deadpan": 1.0})
    if t < 5.9:
        S.place(a, ADELE_HUG[0], ADELE_HUG[1], d, TABLE_Z)
        gerald(S, "plain", gp, R(8))
        hug = ease(lin(t, 0.0, 0.5))
        rub = math.sin(t * 5) * (1 - lin(t, 2.6, 3.0)) * hug
        S.adele_body(tilt=R(38) * hug, roll=R(4) * rub)
        a.head.rotation_euler = (R(20) * hug, R(10) * rub, R(8) * rub)
        for s in ("l", "r"):    # 날개로 칠면조를 와락 감싸 안음
            HB.adele_flip_aim(a, s, (0.55, -0.75, -0.35), face=(-0.3, -0.5, 1.0), amt=hug)
        S.expr(a, {"sleepy": 1.0} if t < 4.9 else {"wide": 1.0})
        if t > 4.9:   # 고개를 떼려는데 — 안 떨어짐 (당김, 당김)
            tug = math.sin(math.pi * lin(t, 5.0, 5.3)) * (t < 5.3) + math.sin(math.pi * lin(t, 5.4, 5.75)) * (5.4 < t < 5.75)
            S.adele_body(tilt=R(38) - R(9) * tug)
            g = X(S, "gerald_plain")
            g.location.z += 0.015 * tug
            g.rotation_euler.x = R(-6) * tug
            for s in ("l", "r"):
                HB.adele_flip(a, s, 40 + 30 * tug, -20, amt=ease(lin(t, 4.9, 5.05)))
    else:
        # 뽑힘 → 테이블에서 뛰어내림 → 두발로 뒤뚱뒤뚱 한 바퀴
        g = X(S, "gerald_plain")
        if t < 6.5:
            u = lin(t, 6.0, 6.45)
            x, y = vlerp(ADELE_HUG, (LAP_C[0] + LAP_RX, LAP_C[1] + 0.1), ease(u))
            z = lerp(TABLE_Z, 0.0, u) + hop(t, 6.0, 0.45, 0.12)
            S.place(a, x, y, lerp(d, face_dir(0, -1), u), z)
            S.adele_body(tilt=R(12))
            sw = R(25) * math.sin(math.pi * u)
            HB.adele_pose_flail(a, t, 0.8, hz=5)
        else:
            ang = (t - 6.5) / 4.0 * 2 * math.pi   # 한 바퀴 (반시계)
            px = LAP_C[0] + LAP_RX * math.cos(ang)
            py = LAP_C[1] + LAP_R * math.sin(ang)
            tang = face_dir(-LAP_RX * math.sin(ang), LAP_R * math.cos(ang))
            if t > 10.5:
                px, py = LAP_C[0] + LAP_RX, LAP_C[1]
                tang = lerp(face_dir(0, 1), face_dir(0.2, -1.0) + 2 * math.pi, ease(lin(t, 10.5, 10.8)))
            S.place(a, px, py, tang)
            rate = 3.0
            if t < 10.5:
                v = (LAP_R + LAP_RX) * math.pi / 4.0
                amp = min(1.0, (10.5 - t) / 0.15)
                HB.adele_step(S, a, (t - 6.5) * 2 * math.pi * rate, amp, stride=v / (2 * rate), flips=False)
            sw = R(14) * math.sin((t - 6.5) * 2 * math.pi * 1.8) * (1 if t < 10.5 else math.exp(-(t - 10.5) * 3))
            HB.adele_pose_flail(a, t, 0.55 if t < 10.5 else 0.55 * (1 - ease(lin(t, 10.5, 10.9))), hz=4)
            S.adele_body(tilt=R(14))
            if t > 10.6:
                HB.adele_pose_hands_on_hips(a, ease(lin(t, 10.8, 11.2)))
        hang_from_beak(S, g, swing=sw)
        a.head.rotation_euler.x += R(-10)
        S.expr(a, {"wide": 0.5, "angry": 0.5})
        if t > 10.6:
            S.expr(a, {"deadpan": 0.8})
    # 허니: 고개만 따라감 → "먹을 거에 이름 붙이지 마." (7.4)
    if t > 6.0:
        HB.look_at(h, adele_head_pt(S), ease(lin(t, 6.0, 6.4)) * 0.9)
    else:
        HB.look_at(h, (ADELE_HUG[0], ADELE_HUG[1], 0.8), 0.6)


CAM_HONEY_C09 = Cam((-0.22, 0.5, 0.95), (-0.62, 1.6, 0.76), 32)   # 소파 허니 미디엄 싱글 (대사)


def c09_cam(S, t):
    if 7.25 < t < 8.75:
        return CAM_HONEY_C09
    return CAM_HUG if t < 4.9 else CAM_LAP


# ====================================================================== 컷 목록
def _fx1(pose):
    """(구버전 호환용; 두발 재연출 후 이 파일의 컷은 쓰지 않는다 — 날개는 honey_biped.adele_* 로 직접 지정)
    (연출 검수) 날개 부호 보정 — ep3_part2._fx 와 동일. flip_r 은 X 거울(scale -1)이라
    실제로 flip_l 은 +Y, flip_r 은 -Y 가 '바깥으로 들어올림'. 위 포즈들은 반대 부호 관례로 쓰여 있어
    날개가 몸통 속으로 파고들었다 → 포즈 뒤에 두 날개의 Y 회전 부호를 뒤집는다."""
    def wrapped(S, t):
        pose(S, t)
        _flip_fix(S)
    wrapped.__name__ = pose.__name__
    return wrapped


def _flip_fix(S):
    """두 날개의 Y 부호를 뒤집고(위 설명), 들어 올린 만큼 날개 칼날을 긴 축으로 비틀어(최대 70°)
    정면 카메라에서 날개 '면'이 보이게 한다 (안 비틀면 정면에서 1cm 두께 모서리만 보여 퍼덕임/들기가 안 읽힘)."""
    from mathutils import Euler, Matrix
    for f in (S.adele.flip_l, S.adele.flip_r):
        e = f.rotation_euler
        y = -e.y
        tw = math.copysign(R(70) * min(1.0, abs(y) / R(100)), y)
        m = Euler((e.x, y, e.z), 'XYZ').to_matrix() @ Matrix.Rotation(tw, 3, 'Z')
        f.rotation_euler = m.to_euler('XYZ')


CUTS = [
    Cut("c01", 10.6, c01_pose, c01_cam,
        lines=[("e3l001", 1.9), ("e3l002", 4.4), ("e3l003", 7.35)],
        cues=[(9.6, "laugh", 2.0)],
        sfx=[(0.12, "metal_slide"), (1.15, "slide_down"), (10.05, "peck")],
        note="전단지 → 아델 낭독 / 칠면조? 그게 뭔데."),
    Cut("c02", 7.4, c02_pose, c02_cam,
        lines=[("e3l004", 3.45), ("e3l005", 5.75)],
        cues=[(6.5, "laugh", 2.2)],
        sfx=[(0.05, "metal_slide"), (0.4, "creak"), (1.5, "creak"), (2.75, "gulp"), (2.9, "lock_click"), (3.07, "thud")],
        note="허니 우편 투입구 치약 통과 / 문 안 잠겼는데! / 알아."),
    Cut("c03", 7.6, c03_pose, c03_cam,
        lines=[("e3l006", 1.75), ("e3l007", 4.35)],
        cues=[(6.15, "laugh", 2.3)],
        sfx=[(0.2, "scrub", 0.8), (0.8, "pebble_clatter"), (4.1, "whoosh"), (6.0, "chew", 1.3)],
        note="밤 또르르 / 그거 내 돌이야? / 밤이야. 우적"),
    Cut("c04", 11.4, c04_pose, c04_cam,
        lines=[("e3l008", 2.8), ("e3l009", 5.65), ("e3l010", 7.6), ("e3l011", 9.1)],
        cues=[(0.45, "applause", 3.0), (9.4, "ooh", 1.4), (10.2, "laugh", 2.2)],
        sfx=[(0.12, "window_slide"), (2.55, "box_thud"), (9.1, "flap")],
        note="래리 창문 진입 + 쓰레기봉투 / 굽는 새 / 꽈아아악?!"),
    # ---- 타이틀 카드 (5초) ----
    Cut("c06", 11.9, c06_pose, c06_cam,
        lines=[("e3l012", 0.9), ("e3l013", 2.7), ("e3l014", 4.2), ("e3l015", 5.55), ("e3l016", 8.9)],
        cues=[(8.05, "chuckle", 1.2), (10.85, "laugh", 2.3)],
        sfx=[(0.25, "rip"), (7.97, "thud"), (8.1, "flap")],
        music=[],
        note="냉동 칠면조 공개 / 3단 상승 / 기절 / 상관없어."),
    Cut("c07", 14.6, c07_pose, c07_cam,
        lines=[("e3l017", 0.3), ("e3l018", 2.5), ("e3l019", 3.8), ("e3l020", 5.3), ("e3l021", 7.3), ("e3l022", 9.7)],
        cues=[(5.2, "chuckle", 1.0), (11.6, "laugh", 2.4), (12.6, "chuckle", 1.6)],
        sfx=[(3.0, "scrub", 0.4), (6.0, "scrub", 0.35), (6.5, "scrub", 0.35)],
        note="감사한 거 세 개 / 꿀. 꿀. / 그럼 없어. → 냅킨 인서트"),
    Cut("c08", 9.6, c08_pose, c08_cam,
        lines=[("e3l023", 0.4), ("e3l024", 3.8), ("e3l025", 6.1)],
        cues=[(8.4, "laugh", 2.2)],
        sfx=[(3.35, "whoosh"), (3.75, "thud"), (3.8, "flap")],
        note="선불 받았어 / 이 새는 내가 지킨다! / 깃털도 없어"),
    Cut("c09", 11.8, c09_pose, c09_cam,
        lines=[("e3l026", 0.7), ("e3l027", 2.85), ("e3l028", 7.4)],
        cues=[(6.0, "chuckle", 1.4), (10.0, "laugh", 2.4)],
        sfx=[(5.05, "creak"), (5.45, "creak"), (5.85, "wood_crack"), (6.42, "thud")],
        note="차가워 너무 좋아 / 제럴드 / 부리 얼어붙어 한 바퀴 / 이름 붙이지 마"),
]


# ---- 파트 2 (작가 2): ep3_part2.py (c10~c25)
import importlib as _il
for _m in ("ep3_part2",):
    try:
        CUTS += _il.import_module(_m).CUTS
    except ModuleNotFoundError:
        pass


# ---- 셋업 확인용 (환경변수 EP3_SETTEST=1 일 때만): 옥상 세트 / 소품 진열
if os.environ.get("EP3_SETTEST") == "1":
    def _zroof(S, t):
        base(S, where="roof")
        an = S.extra["roof"]["anchors"]
        S.place(S.adele, *an["adele_mark"][:2], face_dir(0.3, -1))
        gerald(S, "paint", an["gerald_spot"], R(20))
        S.place(S.honey, *an["honey_mark"][:2], face_dir(1, -0.5))
        S.place(S.larry, *an["larry_mark"][:2], face_dir(-1, -0.5)); S.L.larry_pose(S.larry, "upright")
        S.show(X(S, "roast_pan"), (an["larry_mark"][0] - 0.3, an["larry_mark"][1] - 0.2, 0))
        S.show(X(S, "baster"), (an["larry_mark"][0] - 0.1, an["larry_mark"][1] - 0.35, 0.02), (R(90), 0, R(90)))

    def _zprops(S, t):
        base(S, fridge_door="wall")
        y = 0.1
        gerald(S, "bite", (-1.2, 0.3, 0), R(-60))
        tk = S.extra["turkey"]; S.show(tk["root"], (-0.4, 0.6, 0), (0, 0, R(-20)))
        S.show(X(S, "chain"), (0.0, 0.0, 0.3))
        S.show(X(S, "smoke"), (2.25, -0.1, 1.3))
        S.show(X(S, "feather"), (-0.75, -0.1, 0.01), (0, 0, R(30)))
        S.show(X(S, "marker"), (-0.6, -0.2, 0.01), (R(90), 0, 0))
        S.show(X(S, "bag_label"), (-0.95, -0.25, 0.1))
        napkin(S, (-1.3, -0.25, 0.002), (0, 0, 0), ("w1", "w2", "w3", "wish", "strike", "loud"))
        S.extra["oven_glow"].inputs["Emission Strength"].default_value = 8.0
        S.extra["oven_door"].rotation_euler.y = R(-60)

    CUTS += [Cut("zroof", 2.0, _zroof, lambda S, t: Cam(*S.extra["roof"]["cams"]["wide"]), light="night"),
             Cut("zprops", 2.0, _zprops, Cam((-0.55, -1.25, 0.75), (-0.6, 0.15, 0.2), 30))]
