"""3화 — The One With the Thanksgiving Turkey (추수감사절). 컷 정의 (engine.py 가 렌더).
대본: /home/user/dejalal/series/ep3.md (2차 개정: 웃음 위주 · 속사포 시트콤 템포)

    python engine.py -- ep=3 cuts=c01,c02 test=1 tframes=0.5,2.0 pct=15 samples=4 fur=0

이 파일 = 파트 1: setup(S) (에피소드 전체 세트/소품/게스트) + 공용 도우미/카메라/마크 +
          콜드 오픈 c01~c03 (+ 타이틀 카드: TITLE_AFTER="c03", 타이틀 위 O.S. 4줄은 c03 에 cut.dur 너머 시각으로 얹음)
          + 1막 c05~c09 (대본 컷 리스트 번호 그대로; 4번 = 타이틀 카드).
파트 2 (ep3_part2.py) 는 c10~ (대본 컷 10 = 2막 첫 브라운스톤 범퍼) 을 CUTS 로 내보내고 이 파일의 도우미를 import 한다:

    from ep3_cuts import (base, X, gerald, napkin, notepad, larry_arms, cam_blend, seq, D,
                          GERALD_SPOT, GERALD_TABLE, TABLE_Z, COUCH_Z, ROOF_OFF, OVEN_POS, SMOKE_DET_HOME, R,
                          MK, CAMS, _reg)

================================================================ 대사 배치 도우미 (페이싱)
  D(lid)            -> 음성 클립 실제 길이(초) (build/ep3/voice/<lid>.wav)
  seq(t0, *items)   -> (lines, start, end): items = "e3n001" (앞 줄 끝 + GAP 0.12s 에 시작) | ("e3n001", gap)
                       | ("e3n001", "@", 절대시각). start/end = {lid: 초}. 컷 Cut(lines=lines) 에 그대로 넣는다.
  → 줄 사이 0.1~0.3 s, 펀치라인 끝에 laugh 큐 + 다음 줄은 0.6~1.2 s 뒤.

================================================================ 공통 규칙 (중요)
* 모든 pose(S, t) 는 맨 처음에 base(S, where="apt"|"roof", window=0..1) 를 부른다.
  - where="roof" 면 아파트 오브젝트/조명을 렌더에서 숨기고 옥상 세트·옥상 월드를 켠다 (반대도 마찬가지).
    (옥상 컷은 Cut(..., light="night") 으로 둘 것: 아파트 조명은 어차피 꺼진다.)
  - window = 비상계단 창문 새시 열림 0..1 (엔진 reset 이 새시를 되돌리지 않으므로 매 프레임 지정).
  - door = 현관문 열림 각도(도, + = 방 안쪽). c01 에서 허니를 낀 채 155도까지 벌컥 → c02 도 열린 채.
  - 냉장고 문 피벗 위치/회전, 우편 투입구 덮개, 물탱크 뚜껑, 스모크 디텍터 등 세트 변경을 '원위치' 시킨다.
* 움직이는 소품은 전부 S._props 에 등록돼 있다 → 엔진 reset 이 매 프레임 무대 밖(OFF)으로 치운다.
  보이려면 S.show(X(S, key), loc, rot, parent=...) . (base 가 회전/스케일/hide_render 도 초기화)

================================================================ S.extra / 소품 키 (X(S, key))
  gerald_plain   제럴드 원본 (냉동, 성에, 빨간 그물, 등쪽(+Y) 라벨 "100% 식물성")  root=X(S,'gerald_plain')
  gerald_paint   펭귄 분장 (검은 매직 턱시도 + 흰 눈 테두리)
  gerald_bite    펭귄 분장 + 한 입 뜯김(두부 단면)
     → 상세 dict: S.extra["gerald"][state] (anchors: top, beak_kiss, bite, hug_l, hug_r, label, sled_seat, dims)
     → 크기: 길이(로컬 X) 0.40, 폭(Y) 0.29, 높이 0.22. 드럼스틱 +X. 루트 = 바닥 중심.  gerald(S, state, loc, turn)
  bag            대형 검은 쓰레기봉투 (높이 ~0.5, 바닥 중심 루트). 뒤(+Y)에 라벨 "HARVEST GOBBLER 100% 식물성 칠면조"
  bag_label      쓰레기봉투 라벨 클로즈업용 평면 카드 (0.16x0.10, 정면 -Y)
  napkin         냅킨 (0.2x0.2, 바닥에 눕힘). napkin(S, loc, rot, parts=...) 로 글씨 선택 (번호 1. 2. 3. 과 밑줄은 항상):
                   "w1"  = 1번 칸 "꿀"           "w1b" = 1번 칸 뒤에 덧쓴 "꿀 꿀" (허니가 세 번 씀)
                   "w2"  = 2번 칸 "크레용"        "w3"  = 3번 칸 "제럴드"
                   "strike" = 3번 칸 취소선       "loud" = 그 밑 "3. 시끄러운 거"
  crayon         노란 크레용 (길이 9cm, 로컬 +Z 가 끝)   crayon_half  허니가 깨문 반 토막 (길이 ~4.5cm, 이빨 자국)
  notepad        래리 메모장 (0.11 x 0.15, 바닥에 눕힘, 글씨 위(+Z), 위쪽 = 로컬 +Y). notepad(S, loc, rot, parts, parent)
                   그림: 칠면조 실루엣 + 부위 점선. 글씨: "다리-비둘기(선불)" "날개-쥐" "목-?" (항상)
                   parts ⊆ {"circle"(목-? 에 빨간 동그라미), "sarko"("→ 사르코 (현금)"), "feather"(깃털 끼움)}
  pen            래리 볼펜 (길이 0.12, 로컬 +Z = 펜촉)
  marker         검은 매직 (길이 13cm, 로컬 +Z 가 펜촉)
  chain / flyer / chestnut  (예전 소품, 안 써도 됨)
  smoke_det      천장 화재경보기 (지름 12cm). 기본 위치 = 주방 천장 SMOKE_DET_HOME. LED: S.extra["smoke_led"]
  oven           카운터 위 낡은 오븐 (OVEN_POS). S.extra["oven_glow"] (Emission Strength), S.extra["oven_door"] (rot.y 음수 = 열림)
  smoke / frost_puff / dust   회색 연기 / 하얀 냉기 김 / 석고 가루 (S.show(..., scale=s))
  roast_pan, baster, feather, pebbles_0..11, wild_turkey (S.extra["turkey"]), beak_hang

================================================================ 세트 2: 옥상 (밤)  — assets_ep3.build_rooftop("night")
  ROOF_OFF = (80, 0, 0) 만큼 옮겨져 있다. S.extra["roof"] = sd (anchors/cams 는 이미 오프셋이 더해진 값)
  anchors: honey_mark, adele_mark, larry_mark, gerald_spot, tank_hatch, tank_drop, fire_escape_top, chimney, crate_top
  S.extra["roof"]["tank_lid"] = 뚜껑 힌지 (rotation_euler.x 를 기본값보다 음수로 → 열림; base 가 원위치)
  카메라 S.extra["roof"]["cams"][...]: wide, two_shot, huddle, tank, larry_entry, gerald_insert, table_insert

================================================================ 아파트 마크 / 카메라 (MK / CAMS, 파트 2 공용)
  거실 '식탁' = 커피 테이블 (중심 (-1.0, 0.75), 윗면 TABLE_Z). 제럴드 기본 자리 GERALD_TABLE (테이블 오른쪽 반).
  소파 = 뒤쪽 (y≈1.72), 허니 자리 MK["honey_couch"] (오른쪽 방석), 래리 MK["larry_table"] (테이블 오른쪽 앞).
  CAMS["master"] (관객석 쪽 거실 마스터), CAMS["couch_two"], CAMS["honey_couch"], CAMS["table_wide"] 등.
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
TITLE_AFTER = "c03"       # 콜드 오픈 마지막 컷 (래리 등장 / 꽈아아악)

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
    for key, txt, x, y, sz in (("w1", "꿀", -0.05, rows[0], 0.04), ("w1b", "꿀 꿀", 0.002, rows[0], 0.04),
                               ("w2", "크레용", -0.05, rows[1], 0.036),
                               ("w3", "제럴드", -0.05, rows[2], 0.036),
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


def _crayon_half():
    """허니가 깨문 반 토막 크레용: 길이 ~4.5cm, 위쪽 끝이 들쭉날쭉 (로컬 +Z 가 깨문 쪽)."""
    import animals as A
    import assets_ep3 as E3
    root = A.empty("crayon_half")
    wax = _mat("crayon_wax_h", (0.85, 0.6, 0.02), 0.6)
    pap = _mat("crayon_paper_h", (0.9, 0.72, 0.08), 0.8)
    E3.cyl("crayon_h_body", 0.0055, 0.04, wax, (0, 0, 0.02), root, seg=12)
    E3.cyl("crayon_h_wrap", 0.0058, 0.03, pap, (0, 0, 0.015), root, seg=12)
    for k in range(4):   # 이빨 자국 (울퉁불퉁)
        a = k * math.pi / 2
        A.sphere("crayon_h_chip", 0.0035, wax, (0.003 * math.cos(a), 0.003 * math.sin(a), 0.041 + 0.002 * (k % 2)), root)
    return root


def _pen():
    import animals as A
    import assets_ep3 as E3
    root = A.empty("pen")
    body = _mat("pen_body", (0.05, 0.12, 0.55), 0.35, coat=0.3)
    E3.cyl("pen_body", 0.0045, 0.1, body, (0, 0, 0.05), root, seg=12)
    E3.cyl("pen_tip", 0.0045, 0.018, _mat("pen_tip", (0.75, 0.75, 0.78), 0.25), (0, 0, 0.109), root, seg=12, r2=0.001)
    E3.cyl("pen_cap", 0.0048, 0.015, body, (0, 0, 0.0), root, seg=12)
    return root


def _notepad(S):
    """래리 메모장: 0.11(x) x 0.15(y), 바닥에 눕힌 상태(글씨 +Z), 위쪽 = +Y. 노란 줄 종이 + 위쪽 스프링."""
    import animals as A
    import assets_ep3 as E3
    root = A.empty("notepad")
    paper, _ = E3.pbr("notepad_paper", (0.97, 0.92, 0.62), (0.99, 0.95, 0.7), rough=0.85, scale=50, bump=0.15,
                      bump_dist=0.0006)
    back = _mat("notepad_back", (0.35, 0.22, 0.12), 0.7)
    E3.box("np_back", (0.112, 0.152, 0.004), (0, 0, -0.002), back, root, bev=0.001)
    E3.box("np_sheet", (0.11, 0.15, 0.002), (0, 0, 0.001), paper, root, bev=0)
    line = _mat("notepad_line", (0.45, 0.6, 0.85), 0.8)
    for k in range(9):
        E3.box("np_rule", (0.1, 0.0007, 0.0003), (0, 0.055 - k * 0.0145, 0.0022), line, root, bev=0)
    wire = _mat("notepad_wire", (0.7, 0.7, 0.72), 0.25)
    for k in range(8):
        A.torus("np_ring", 0.005, 0.0011, wire, (-0.045 + k * 0.013, 0.075, 0.001), root, rot=(0, R(90), 0))
    ink = _mat("notepad_ink", (0.05, 0.08, 0.35), 0.5)
    red = _mat("notepad_red", (0.75, 0.04, 0.03), 0.5)
    # 칠면조 실루엣 (몸통 타원 + 드럼스틱 둘 + 목) — 볼펜 선
    import bmesh
    def ring(name, cx, cy, rx, ry, n=28, dash=False, mat=ink, w=0.0012):
        for k in range(n):
            if dash and k % 2:
                continue
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            x0, y0 = cx + rx * math.cos(a0), cy + ry * math.sin(a0)
            x1, y1 = cx + rx * math.cos(a1), cy + ry * math.sin(a1)
            L = math.hypot(x1 - x0, y1 - y0)
            E3.box(name, (L, w, 0.0003), ((x0 + x1) / 2, (y0 + y1) / 2, 0.0026), mat, root,
                   rot=(0, 0, math.atan2(y1 - y0, x1 - x0)), bev=0)
    ring("np_body", 0.0, 0.03, 0.03, 0.022)
    ring("np_leg", 0.033, 0.016, 0.011, 0.007, n=16, dash=True)
    ring("np_leg", 0.033, 0.044, 0.011, 0.007, n=16, dash=True)
    ring("np_neck", -0.034, 0.03, 0.009, 0.006, n=16, dash=True)
    ring("np_wing", 0.0, 0.03, 0.016, 0.008, n=18, dash=True)
    for txt, y in (("다리-비둘기(선불)", -0.008), ("날개-쥐", -0.03), ("목-?", -0.052)):
        E3.text_obj("np_t", txt, 0.0135, (-0.05, y, 0.0026), ink, font=E3.FONT_HAND, parent=root)
    parts = {}
    circ = A.empty("np_circle_root", (0, 0, 0), root)
    for k in range(22):
        a0, a1 = 2 * math.pi * k / 22, 2 * math.pi * (k + 1) / 22
        x0, y0 = -0.037 + 0.019 * math.cos(a0), -0.0475 + 0.011 * math.sin(a0)
        x1, y1 = -0.037 + 0.019 * math.cos(a1), -0.0475 + 0.011 * math.sin(a1)
        E3.box("np_circ", (math.hypot(x1 - x0, y1 - y0) * 1.1, 0.0016, 0.0003), ((x0 + x1) / 2, (y0 + y1) / 2, 0.0029), red,
               circ, rot=(0, 0, math.atan2(y1 - y0, x1 - x0)), bev=0)
    parts["circle"] = circ
    parts["sarko"] = E3.text_obj("np_sarko", "사르코(현금)", 0.011, (-0.012, -0.052, 0.0026), red, font=E3.FONT_HAND, parent=root)
    fe = _feather()
    fe.parent = root
    fe.location, fe.rotation_euler, fe.scale = (0.035, 0.02, 0.004), (0, 0, R(-20)), (0.7, 0.7, 0.7)
    parts["feather"] = fe
    S.extra["notepad_parts"] = parts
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
    _reg(S, "crayon_half", _crayon_half())
    _reg(S, "pen", _pen())
    _reg(S, "notepad", _notepad(S))
    _reg(S, "dust", _puff("dust", (0.93, 0.91, 0.86), 0.35))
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


def base(S, where="apt", window=0.0, slot=0.0, fridge_door="on", smoke_det=True, door=0.0):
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
    _np_parts(S, ())
    S.rig_set["door_pivot"].rotation_euler.z = R(door)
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


def _hide_tree(ob, hide):
    st = [ob]
    while st:
        o = st.pop(); st.extend(o.children)
        if o.type != "EMPTY":
            o.hide_render = hide


def _np_parts(S, parts):
    for k, p in S.extra["notepad_parts"].items():
        _hide_tree(p, k not in parts)


def notepad(S, loc, rot=(0, 0, 0), parts=(), parent=None, scale=None):
    """래리 메모장. parts ⊆ {"circle", "sarko", "feather"}."""
    _np_parts(S, parts)
    return S.show(X(S, "notepad"), loc, rot, parent=parent, scale=scale)


def napkin(S, loc, rot=(0, 0, 0), parts=(), parent=None, scale=None):
    ob = X(S, "napkin")
    for k, p in S.extra["napkin_parts"].items():
        p.hide_render = k not in parts
    return S.show(ob, loc, rot, parent=parent, scale=scale)


def ahop(S, h):
    """(연출 검수) 아델 깡충: 몸통(_lift)만 올리면 분홍 발이 바닥에 남는다 → 리그 루트째 올린다. S.place 뒤에 호출."""
    if h:
        S.adele.root.location.z += h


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



# ====================================================================== 대사 배치 (페이싱)
VOICE_DIR = "/home/user/dejalal/build/ep3/voice"
GAP = 0.12                       # 기본: 앞 줄 끝 → 다음 줄 시작 (속사포)
_DUR = {}


def D(lid):
    """음성 클립 실제 길이(초)."""
    if lid not in _DUR:
        try:
            import soundfile as sf
            inf = sf.info(os.path.join(VOICE_DIR, lid + ".wav"))
            _DUR[lid] = inf.frames / inf.samplerate
        except Exception:
            _DUR[lid] = 1.0
    return _DUR[lid]


def seq(t0, *items):
    """대사 연쇄 배치. 첫 줄은 t0 에, 이후는 앞 줄 끝 + gap. items: "id" | ("id", gap) | ("id", "@", 절대시각).
    반환 (lines, start, end)."""
    lines, st, en = [], {}, {}
    t = None
    for it in items:
        if isinstance(it, str):
            lid, s = it, (t0 if t is None else t + GAP)
        elif len(it) == 3:
            lid, s = it[0], it[2]
        else:
            lid, s = it[0], (t0 if t is None else t + it[1])
        lines.append((lid, round(s, 3)))
        st[lid] = s
        en[lid] = s + D(lid)
        t = en[lid]
    return lines, st, en


def chew(S, rig, t, t0, t1, hz=4.5, amt=0.45):
    """대사 없는 동안 우물우물 (t0..t1)."""
    if t0 < t < t1:
        S.talk_override(rig, amt * (0.5 + 0.5 * math.sin((t - t0) * 2 * math.pi * hz)))


def _talking(st, en, lid, t, pre=0.0, post=0.0):
    return st[lid] - pre <= t <= en[lid] + post


# ====================================================================== 마크 / 카메라 (파트 2 공용)
GERALD_TABLE = (-0.8, 0.77)             # 커피 테이블 오른쪽 반 (제럴드 '식탁' 자리)
MK = dict(
    honey_couch=(-0.62, 1.62), honey_couch_turn=R(-28),     # 소파 오른쪽 방석 (테이블 쪽 + 관객 3/4)
    honey_couch_turn_r=face_dir(0.55, -1.0),                # 래리(오른쪽) 쪽 + 관객 3/4
    larry_couch=(-0.18, 1.3),                               # 소파 오른쪽 팔걸이 앞 (허니에게 냅킨)
    larry_table=(-0.38, 0.33),                              # 테이블 오른쪽 앞 (상차림 호스트)
    adele_table=(-1.22, 0.8),                               # 테이블 위 (z=TABLE_Z) 제럴드 껴안기
    adele_front=(-1.65, 0.3),                               # 테이블 왼쪽 앞 바닥
)
NAP_LOCAL = (0.0, -0.17, 0.035)          # 냅킨: 허니 hips 로컬 (무릎/허벅지 위)

CAMS = dict(
    master=Cam((-0.95, -1.4, 0.78), (-1.0, 0.55, 0.42), 26),          # 거실 마스터 (관객석, 테이블 중심)
    couch_two=Cam((-0.4, 0.42, 0.74), (-0.4, 1.5, 0.52), 27),         # 소파 정면 투샷 (허니 + 오른쪽 래리)
    honey_couch=Cam((-0.22, 0.5, 0.95), (-0.62, 1.6, 0.76), 32),      # 소파 허니 미디엄 싱글
    larry_couch=Cam((-0.55, 0.72, 0.62), (-0.18, 1.3, 0.55), 38),     # 래리 싱글 (소파 오른쪽 앞)
    table_wide=CAM_TABLE_WIDE, table_hero=CAM_TABLE_HERO, door=CAM_DOOR, window_wide=CAM_WINDOW_WIDE,
)


def honey_couch(S, write=0.0, look=None, look_amt=0.0, nap=(), hold_nap=True, turn=None):
    """허니: 소파에 앉아 무릎 위 냅킨 (+오른손 크레용 자리). write 0..1 = 쓰는 동작 세기."""
    h = S.honey
    HB.sit_at(S, h, MK["honey_couch"][0], MK["honey_couch"][1], COUCH_Z - 0.03,
              MK["honey_couch_turn"] if turn is None else turn)
    if hold_nap:
        napkin(S, NAP_LOCAL, (R(6), 0, 0), nap, parent=h.hips)
    return h


def honey_write(S, t, write, hold=1.0):
    """허니가 무릎 위 냅킨에 오른손으로 쓰는 팔 (write 0..1)."""
    h = S.honey
    scrib = 0.012 * math.sin(t * 30) * write
    HB.reach(h, "r", (0.04 + scrib, -0.17 - 0.02 * write, 0.12 - 0.05 * write), pole=(1.0, 0.3, -0.5), amt=hold)
    HB.reach(h, "l", (-0.08, -0.19, 0.06), pole=(1.0, 0.3, -0.5), amt=hold * 0.8)
    HB.head(h, up=-24 * write, turn=6 * write)


def ceiling_dust(S, t, t0, spots, dur=1.4):
    """천장 쾅쾅 → 석고 가루가 솔솔 떨어짐 (spots = [(x, y)])."""
    if t < t0:
        return
    du = X(S, "dust")
    k = lin(t, t0, t0 + dur)
    if k >= 1:
        return
    x, y = spots[0]
    S.show(du, (x, y, 2.5 - 1.6 * k), (0, 0, t), scale=(0.7 + 1.3 * k) * (1 - k * 0.6))


# ====================================================================== 콜드 오픈
# ---- c01: 우편 투입구에 앞 절반이 낀 허니 / 아델 문손잡이 탁탁 / 벌컥 → 문짝째 155도 → 벽에 납작
C01_L, C01_S, C01_E = seq(0.15, "e3n001", "e3n002", ("e3n003", 0.6), ("e3n004", 0.14))
C01_YANK = C01_E["e3n003"] - 0.38        # "반쯤 꼈잖아!" 끝에 문을 벌컥
C01_SLAM = C01_YANK + 0.26
C01_DUR = round(C01_E["e3n004"] + 0.33, 2)
DOOR_OPEN = 160.0                        # 벽에 쾅 (허니 머리가 벽과 문 사이에)
SLOT_LOCAL = (0.0, -0.46, 0.615)         # 문 피벗 로컬 투입구 중심
DOOR_HINGE = (-2.62, 0.98)
ADELE_C01 = (-2.28, 0.12)


def door_angle_c01(t):
    if t < C01_YANK:
        return 0.0
    x = lin(t, C01_YANK, C01_SLAM)
    a = DOOR_OPEN * x * x                      # 가속하며 휙
    if t > C01_SLAM:                           # 쾅 → 튕김
        a = DOOR_OPEN - 9 * abs(wobble(t, 6, 1.0, 9, C01_SLAM))
    return a


def slot_world(theta_deg):
    th = R(theta_deg)
    lx, ly, lz = SLOT_LOCAL
    return (DOOR_HINGE[0] + lx * math.cos(th) - ly * math.sin(th),
            DOOR_HINGE[1] + lx * math.sin(th) + ly * math.cos(th), lz), (math.cos(th), math.sin(th))


def honey_in_slot(S, t, theta, e0=0.34, sx=0.88, sy=0.72, sz=1.15, squash_to=None):
    """허니가 투입구에 낀 모습: 머리 쪽(앞 절반 e0 m)이 문 안쪽(방), 엉덩이·다리는 문 밖.
    theta = 문 각도(도). 벽에 막히면 앞 절반이 아코디언처럼 짜부라짐."""
    h = S.honey
    (px, py, pz), (nx, ny) = slot_world(theta)
    e = e0
    k = 1.0
    if nx < -0.05:                              # 머리가 벽(x=-2.6) 쪽으로
        avail = (px - (-2.585)) / (-nx)
        if avail < e0:
            k = max(0.35, avail / e0)
    Lh = 0.6 * sz * k
    e = e0 * k
    fx, fy = px - nx * (Lh - e), py - ny * (Lh - e)
    heading = face_dir(nx, ny)
    bulge = 1.0 + (1 - k) * 0.9
    honey_prone(S, fx, fy, pz, heading=heading, pitch=0.0, scl=(sx * bulge, sy * (1 + (1 - k) * 0.5), sz * k))
    return h, k


def c01_pose(S, t):
    th = door_angle_c01(t)
    base(S, door=th)
    S_, E_ = C01_S, C01_E
    h, k = honey_in_slot(S, t, th)
    a = S.adele
    # ---- 허니 (낀 채 무표정): 팔은 바닥 쪽으로 대롱, 고개 들어 앞을 봄. 문 밖 다리는 버둥
    for s, ph in (("l", 0.0), ("r", 1.7)):
        HB.arm(h, s, fwd=78 + 6 * math.sin(t * 2.2 + ph), out=10, bend=12)
    sw = 1.0 if t > C01_YANK else 0.25
    h.leg_l.rotation_euler.x += R(18) * math.sin(t * 9) * sw
    h.leg_r.rotation_euler.x += R(18) * math.sin(t * 9 + 2.4) * sw
    if t < C01_YANK:
        HB.head(h, up=52, turn=18 + 6 * math.sin(t * 0.9))
        S.expr(h, {"deadpan": 1.0})
    else:
        HB.head(h, up=40, turn=0)
        S.expr(h, {"deadpan": 0.6, "sleepy": 0.4} if t > C01_SLAM else {"wide": 0.5})
    # ---- 아델
    knob = (-2.545, 0.19, 0.985)
    d_door = face_dir(-0.6, -1.0)
    d_honey = face_dir(-0.2, -0.4)
    if t < C01_YANK:
        if t < E_["e3n001"] + 0.05:
            # "문 열려 있다니까!" — 껑충 뛰며 날개로 문손잡이 탁탁
            S.place(a, ADELE_C01[0], ADELE_C01[1], d_door)
            jump = sum(hop(t, t0, 0.3, 0.16) for t0 in (0.12, 0.45, 0.78))
            S.adele_body(lift=jump)
            HB.adele_pose_point(a, "r", knob, 1.0, look=True)
            HB.adele_flip(a, "l", 60, 10)
            S.expr(a, {"angry": 1.0})
        else:
            turn = lerp(d_door, d_honey, ease(lin(t, E_["e3n001"], E_["e3n001"] + 0.3)))
            S.place(a, ADELE_C01[0], ADELE_C01[1], turn)
            hpt = (-2.3, 0.52, 0.62)
            HB.look_at(a, hpt, 0.9)
            if t < S_["e3n003"]:
                HB.adele_pose_hands_on_hips(a, ease(lin(t, E_["e3n001"] + 0.1, E_["e3n001"] + 0.4)))
                S.expr(a, {"deadpan": 0.7, "angry": 0.3})
            else:
                # "이게 빨라?! 반쯤 꼈잖아!" — 허니를 가리키며 펄쩍 → 손잡이로 점프해 매달림
                grab = ease(lin(t, C01_YANK - 0.35, C01_YANK - 0.12))
                pt = back(lin(t, S_["e3n003"], S_["e3n003"] + 0.2)) * (1 - grab)
                HB.adele_pose_point(a, "l", (hpt[0], hpt[1], hpt[2] - 0.05), pt, look=False)
                HB.adele_flip(a, "r", 40 * pt, 0)
                ahop(S, hop(t, S_["e3n003"] + 0.05, 0.25, 0.06))
                S.expr(a, {"angry": 1.0})
                if grab > 0:
                    S.place(a, ADELE_C01[0], ADELE_C01[1], lerp(turn, d_door, grab))
                    S.adele_body(lift=0.2 * grab, tilt=R(-12) * grab)
                    for s in ("l", "r"):
                        HB.adele_pose_point(a, s, knob, grab, look=False)
    else:
        # 벌컥! — 손잡이를 놓치며 뒤로 휘청, 착지 → 쾅에 굳음 (흰 눈테 최대)
        u = lin(t, C01_YANK, C01_YANK + 0.35)
        x = lerp(ADELE_C01[0], ADELE_C01[0] + 0.18, ease(u))
        y = lerp(ADELE_C01[1], ADELE_C01[1] - 0.1, ease(u))
        turn = lerp(d_door, face_dir(-1.0, -0.25), ease(lin(t, C01_YANK, C01_SLAM + 0.2)))
        S.place(a, x, y, turn)
        z = 0.2 * (1 - u) ** 2
        S.adele_body(lift=z, tilt=R(-25) * math.sin(math.pi * u))
        fl = 1 - ease(lin(t, C01_SLAM + 0.1, C01_SLAM + 0.5))
        HB.adele_pose_flail(a, t, fl, hz=6)
        if t > C01_SLAM:
            HB.look_at(a, (-2.3, 1.25, 0.45), ease(lin(t, C01_SLAM, C01_SLAM + 0.2)))
            for s in ("l", "r"):
                HB.adele_flip(a, s, 70, 25, amt=ease(lin(t, C01_SLAM + 0.15, C01_SLAM + 0.4)))
        S.expr(a, {"shock": 1.0} if t < C01_SLAM + 0.6 else {"wide": 1.0})


CAM_C01 = Cam((-1.12, -0.22, 0.74), (-2.33, 0.38, 0.6), 30)
CAM_C01_SLAM = Cam((-1.5, 0.35, 0.8), (-2.32, 1.38, 0.52), 30)
CAM_C01_SLAM_W = Cam((-0.95, -0.65, 0.9), (-2.25, 0.85, 0.58), 24)


def c01_cam(S, t):
    if t < C01_YANK + 0.05:
        return CAM_C01
    return CAM_C01_SLAM_W if t < C01_S["e3n004"] - 0.05 else CAM_C01_SLAM


# ---- c02: 퐁 → 털기 → 가죽 주름에서 조약돌 또르르 → "그거 내 돌이야?" / 우적 "네 돌은 맛없었어." /
#           "청혼용 돌이었어!" / "그래서 질겼구나." → 퉤
C02_L, C02_S, C02_E = seq(0.85, "e3n005", "e3n006", "e3n072", "e3n073")
C02_DUR = round(C02_E["e3n073"] + 0.65, 2)
HONEY_C02 = (-2.17, 0.9)
ADELE_C02 = (-1.66, 0.84)
PEB_STOP = (-1.93, 0.72)
C02_GRAB = C02_S["e3n006"] - 0.1
C02_SPIT = C02_E["e3n073"] + 0.12


def c02_pose(S, t):
    base(S, door=DOOR_OPEN)
    h, a = S.honey, S.adele
    peb = X(S, "pebbles_0")
    S_, E_ = C02_S, C02_E
    hx, hy = HONEY_C02
    d_ad = face_dir(ADELE_C02[0] - hx, ADELE_C02[1] - hy)
    cheat_h = lerp(d_ad, face_dir(0.3, -1.0), 0.35)
    # ---- 허니: 문에서 퐁 → 바닥에 철퍼덕 (엎드림) → 판자처럼 벌떡 → 털기
    if t < 0.22:
        u = lin(t, 0.0, 0.22)
        honey_prone(S, hx - 0.3, hy + 0.05, lerp(0.42, 0.1, u * u), heading=face_dir(0.6, -0.8), scl=(1.15, 1.2, 0.85))
        HB.head(h, up=40)
    elif t < 0.55:
        r = 1 - back(lin(t, 0.24, 0.52), 1.2)
        honey_prone(S, hx - 0.3 + 0.3 * (1 - r), hy + 0.05 - 0.05 * (1 - r), 0.1 * max(0.0, r),
                    heading=face_dir(0.6, -0.8), rise=r)
        HB.head(h, up=50 * max(0.0, r))
    else:
        turn = cheat_h
        S.place(h, hx, hy, turn)
        sh = wobble(t, 7.5, 1.0, 4.0, 0.55) * (1 - lin(t, 0.95, 1.15))
        h.hips.rotation_euler.z += R(24) * sh
        h.hips.rotation_euler.y += R(8) * sh
        h.neck.rotation_euler.z -= R(16) * sh
        if t < 1.15:
            for s in ("l", "r"):
                HB.arm(h, s, fwd=20, out=35 + 15 * sh * (1 if s == "l" else -1), bend=30)
        # 조약돌을 집어(C02_GRAB) 입으로
        crouch = ease(lin(t, C02_GRAB - 0.2, C02_GRAB)) * (1 - ease(lin(t, C02_GRAB + 0.1, C02_GRAB + 0.35)))
        if t > 1.1:
            hp = (PEB_STOP[0], PEB_STOP[1], 0.03)
            HB.look_at(h, hp if t < C02_GRAB + 0.2 else adele_head_pt(S), 0.85 * ease(lin(t, 1.1, 1.35)))
        if crouch > 0:
            S.place(h, lerp(hx, PEB_STOP[0] - 0.1, crouch * 0.9), lerp(hy, PEB_STOP[1] + 0.12, crouch * 0.9), turn)
            HB.dig(h, crouch, 0.0, hz=0.0)
        to_mouth = ease(lin(t, C02_GRAB + 0.2, C02_GRAB + 0.45)) * (1 - ease(lin(t, C02_GRAB + 0.55, C02_GRAB + 0.8)))
        if to_mouth > 0:
            HB.reach(h, "r", (0.02, -0.12, 0.33), pole=(1.0, 0.2, -0.6), amt=to_mouth)
        # "네 돌은 맛없었어." — 음식 평론: 왼손 살짝 들어 '별로' 제스처
        rev = HB.env(t, S_["e3n006"] + 0.9, E_["e3n006"], fade=0.2)
        HB.arm(h, "l", fwd=55, out=25, bend=60, amt=rev)
        HB.head(h, roll=8 * rev)
        # "그래서 질겼구나." — 납득한 미식가: 천천히 끄덕
        if t > S_["e3n073"]:
            HB.head(h, up=-10 * abs(math.sin((t - S_["e3n073"]) * 3.2)) * (1 - lin(t, E_["e3n073"], E_["e3n073"] + 0.3)))
            HB.arms_crossed(h, ease(lin(t, S_["e3n073"], S_["e3n073"] + 0.3)))
        # 퉤 (C02_SPIT): 고개 앞으로 툭
        sp = hop(t, C02_SPIT - 0.05, 0.25, 1.0)
        h.neck.rotation_euler.x += R(14) * sp
    S.expr(h, {"deadpan": 1.0})
    if C02_GRAB + 0.55 < t < C02_SPIT:
        chew(S, h, t, C02_GRAB + 0.55, S_["e3n006"])
        chew(S, h, t, E_["e3n006"], S_["e3n073"], amt=0.35)
    # ---- 조약돌
    if 0.5 < t < C02_GRAB + 0.1:
        x = lin(t, 0.62, 1.1)
        p0 = (hx + 0.05, hy - 0.1)
        px, py = vlerp(p0, PEB_STOP, 1 - (1 - x) ** 2)
        pz = 0.22 * (1 - lin(t, 0.62, 0.75)) ** 2 + hop(t, 0.75, 0.18, 0.03) + 0.015
        S.show(peb, (px, py, pz), (0, R(720) * (1 - (1 - x) ** 2), R(30)), scale=1.3)
    elif C02_GRAB + 0.1 <= t < C02_GRAB + 0.62:
        HB.hold(h, "r", peb, loc=(0, -0.025, -0.03), rot=(0, 0, 0), scale=1.3)
    elif t < C02_SPIT:
        S.show(peb, (0, -0.05, -0.012), (0, 0, 0), parent=h.jaw, scale=0.9)
    else:   # 퉤 → 바닥에 똑
        u = lin(t, C02_SPIT, C02_SPIT + 0.4)
        hd = (hx + 0.1, hy - 0.12, 0.5)
        S.show(peb, (hd[0] + 0.35 * u, hd[1] - 0.25 * u, max(0.015, hd[2] + 0.6 * u - 1.6 * u * u)), (u * 9, 0, 0), scale=1.3)
    # ---- 아델
    S.place(a, ADELE_C02[0], ADELE_C02[1], lerp(face_dir(hx - ADELE_C02[0], hy - ADELE_C02[1]), face_dir(0, -1), 0.4))
    if t < S_["e3n005"] - 0.3:
        S.expr(a, {"wide": 0.6})
        HB.look_at(a, (hx, hy, 0.3), 0.7)
        ahop(S, hop(t, 0.2, 0.25, 0.04))
    elif t < S_["e3n072"]:
        # "……그거 내 돌이야?" — 배신당한 연인: 조약돌을 떨리는 날개로 가리킴
        S.expr(a, {"wide": 1.0} if t < S_["e3n006"] + 0.6 else {"shock": 1.0})
        tgt = (PEB_STOP[0], PEB_STOP[1], 0.02) if t < C02_GRAB + 0.2 else honey_head_pt(S, 0.45)
        HB.look_at(a, tgt, 0.85)
        p = ease(lin(t, S_["e3n005"] - 0.1, S_["e3n005"] + 0.2)) * (1 - ease(lin(t, C02_GRAB + 0.1, C02_GRAB + 0.35)))
        HB.adele_pose_point(a, "r", (PEB_STOP[0], PEB_STOP[1], 0.05), p, look=False)
        a.flip_r.rotation_euler.x += R(5) * math.sin(t * 50) * p
        if t > C02_GRAB + 0.35:   # 허니가 씹는 걸 보며 날개로 부리 가림
            k = ease(lin(t, C02_GRAB + 0.35, C02_GRAB + 0.6))
            for s in ("l", "r"):
                HB.adele_flip_aim(a, s, (0.5, -0.7, 0.5), face=(0.2, -1, 0.3), amt=k * 0.85)
    else:
        # "그거 청혼용 돌이었어!" — 날개를 바르르 / "그래서 질겼구나." 에 굳음
        S.expr(a, {"angry": 0.6, "shock": 0.4} if t < S_["e3n073"] else {"wide": 1.0})
        HB.look_at(a, honey_head_pt(S, 0.45), 0.9)
        if t < S_["e3n073"] + 0.1:
            HB.adele_pose_flail(a, t, 0.55, hz=9)
            ahop(S, hop(t, S_["e3n072"], 0.25, 0.07))
        else:
            for s in ("l", "r"):
                HB.adele_flip(a, s, 25, 0)
            a.head.rotation_euler.z += R(3) * math.sin(t * 45) * lin(t, E_["e3n073"], E_["e3n073"] + 0.4)


CAM_C02_TWO = Cam((-1.88, -0.38, 0.6), (-1.9, 0.86, 0.36), 28)
CAM_C02_ADELE = Cam((-2.0, 0.18, 0.52), (-1.66, 0.86, 0.37), 38)
CAM_C02_HONEY = Cam((-1.78, 0.22, 0.56), (-2.17, 0.9, 0.42), 38)


def c02_cam(S, t):
    if t < C02_S["e3n072"] - 0.05:
        return CAM_C02_TWO
    if t < C02_S["e3n073"] - 0.05:
        return CAM_C02_ADELE
    return CAM_C02_HONEY


# ---- c03: 창문 쾅 → 래리 + 쓰레기봉투 (APPLAUSE+WHOO 위에 대사) / "……나 새인데?" / 엄지·검지로 키 재기 / 꽈아아악!!
C03_L, C03_S, C03_E = seq(0.38, "e3n007", "e3n008", "e3n009", ("e3n010", 0.62))
C03_DUR = round(C03_E["e3n010"] + 0.3, 2)
# 타이틀 카드(5초) 위 O.S. 4줄: c03 끝 + 0.55 부터 (엔진 타임라인은 컷 시작 + t0 로 펼친다)
C03_TL, C03_TS, C03_TE = seq(C03_DUR + 0.5, "e3n011", "e3n012", "e3n074", "e3n075")
LARRY_SILL = (1.15, 2.62)
LARRY_IN = (0.9, 1.85)
LARRY_MEASURE = (0.72, 1.5)
BAG_IN = (1.32, 1.78)
ADELE_C03 = (0.33, 1.25)
HONEY_C03 = (0.08, 1.78)


def c03_pose(S, t):
    win = back(lin(t, 0.0, 0.25), 1.3)
    base(S, window=min(1.05, win))
    L, a, h = S.larry, S.adele, S.honey
    S_, E_ = C03_S, C03_E
    lx, ly = LARRY_SILL
    d_cam = face_dir(-0.35, -1.0)
    d_ad = face_dir(ADELE_C03[0] - LARRY_MEASURE[0], ADELE_C03[1] - LARRY_MEASURE[1])
    MS = S_["e3n009"] - 0.55
    if t < 0.4:      # 창턱 밖에서 쑥
        z = lerp(-0.1, 0.72, back(lin(t, 0.05, 0.38)))
        S.place(L, lx, ly + 0.15 * (1 - lin(t, 0.05, 0.38)), 0.0, z)
        S.L.larry_pose(L, "upright")
    elif t < 0.72:   # 창턱 위 '짠' — "해피 땡스기빙!"
        S.place(L, lx, ly, 0.0, 0.72)
        S.L.larry_pose(L, "upright")
        up = back(lin(t, 0.4, 0.55))
        larry_arms(S, l=(80 * up, 0, -30 * up), r=(80 * up, 0, -30 * up))
    elif t < 1.02:   # 뛰어내림
        u = lin(t, 0.72, 1.02)
        x, y = vlerp((lx, ly), LARRY_IN, ease(u))
        z = lerp(0.72, 0.0, u) + hop(t, 0.72, 0.3, 0.2)
        S.place(L, x, y, lerp(0.0, face_dir(0.3, 1.0), u), z)
        S.L.larry_pose(L, lerp(1.0, 0.5, math.sin(math.pi * u)))
    elif t < 1.45:   # 봉투 끌어당김
        S.place(L, LARRY_IN[0], LARRY_IN[1], face_dir(0.3, 1.0))
        S.L.larry_pose(L, "upright")
        pull = ease(lin(t, 1.05, 1.35))
        larry_arms(S, l=(60 - 40 * pull, 0, 0), r=(60 - 40 * pull, 0, 0))
        S.L.larry_grab(L, "l", 1.0); S.L.larry_grab(L, "r", 1.0)
        L.root.rotation_euler.x = R(-10) * pull
    elif t < MS:     # 관객 보고 "굽는 새 왔어!" — 봉투 툭툭 (홈쇼핑)
        k = ease(lin(t, 1.45, 1.65))
        S.place(L, LARRY_IN[0], LARRY_IN[1], lerp(face_dir(0.3, 1.0), d_cam, k))
        S.L.larry_pose(L, "upright")
        pat = abs(math.sin((t - 1.6) * 9)) * HB.env(t, 1.6, E_["e3n007"], fade=0.1)
        larry_arms(S, r=(35 + 25 * pat, 0, 35), l=(70, 0, -40))
        if t > E_["e3n007"]:   # 아델 쪽으로 몸을 돌림
            S.place(L, LARRY_IN[0], LARRY_IN[1], lerp(d_cam, d_ad, ease(lin(t, E_["e3n007"], E_["e3n007"] + 0.3))))
    else:            # 아델 앞으로 두 걸음 → 엄지·검지로 키 재기 (한 눈 찡그림 대신 고개 갸웃)
        HB.larry_walk_upright(S, L, LARRY_IN, LARRY_MEASURE, MS, MS + 0.45, t, turn_to=d_ad)
        if t > MS + 0.45:
            m = back(lin(t, MS + 0.45, MS + 0.65))
            larry_arms(S, r=(105 * m, 0, 25 * m))
            S.L.larry_grab(L, "r", 0.55)
            L.root.rotation_euler.x += R(8) * m
            L.neck.rotation_euler.y += R(14) * m
            L.neck.rotation_euler.x += R(-8) * m
            if t > E_["e3n009"] + 0.2:   # 만족스럽게 끄덕
                L.neck.rotation_euler.x += R(10) * abs(math.sin((t - E_["e3n009"]) * 6)) * (1 - lin(t, E_["e3n009"] + 0.2, E_["e3n009"] + 0.9))
    # 봉투
    bag = X(S, "bag")
    if t < 1.05:
        S.show(bag, (lx, ly + 0.45, -0.3), (0, 0, 0))
    else:
        u = lin(t, 1.05, 1.42)
        x, y = vlerp((lx, ly + 0.3), BAG_IN, ease(u))
        z = lerp(0.6, 0.0, u) + hop(t, 1.05, 0.37, 0.3)
        sq = 1 - 0.18 * math.sin(math.pi * lin(t, 1.42, 1.65)) if t > 1.42 else 1.0
        S.show(bag, (x, y, max(0.0, z)), (R(-30) * (1 - u), 0, R(15)), scale=(1 / sq ** 0.5, 1 / sq ** 0.5, sq))
    # ---- 아델: 래리 쪽 → "……나 새인데?" (자기 몸 내려다봄) → 재는 손에 굳음 → 꽈아아악!! (관객 쪽, 퍼덕)
    d_l = face_dir(LARRY_MEASURE[0] - ADELE_C03[0], LARRY_MEASURE[1] - ADELE_C03[1])
    d_cheat = lerp(d_l, face_dir(0.2, -1.0), 0.45)
    if t < S_["e3n010"] - 0.08:
        S.place(a, ADELE_C03[0], ADELE_C03[1], d_cheat)
        lp = (L.root.location.x, L.root.location.y, L.root.location.z + 0.55)
        S.expr(a, {"wide": 0.5})
        if t < S_["e3n008"]:
            HB.look_at(a, lp, 0.8 * ease(lin(t, 0.15, 0.4)))
        elif t < E_["e3n008"] + 0.15:
            # 자기 몸을 내려다봄: 고개 숙이고 날개 살짝 벌림
            k = ease(lin(t, S_["e3n008"], S_["e3n008"] + 0.25))
            a.head.rotation_euler.x += R(32) * k
            HB.adele_pose_shrug(a, k * 0.7)
            S.expr(a, {"deadpan": 0.5, "wide": 0.5})
        else:
            HB.look_at(a, lp, 0.9)
            S.expr(a, {"wide": 1.0})
            S.adele_body(lift=0.01 * ease(lin(t, S_["e3n009"], S_["e3n009"] + 0.3)))
            for s in ("l", "r"):
                HB.adele_flip(a, s, 6, 0)
    else:
        k = back(lin(t, S_["e3n010"] - 0.08, S_["e3n010"] + 0.1), 2.0)
        S.place(a, ADELE_C03[0], ADELE_C03[1], lerp(d_cheat, face_dir(0.1, -1.0), k))
        S.expr(a, {"angry": 1.0})
        HB.adele_pose_flail(a, t, 1.0, hz=8)
        ahop(S, hop(t, S_["e3n010"] - 0.05, 0.35, 0.14)); S.adele_body(tilt=R(-14))
        a.head.rotation_euler.x += R(-28)
    # ---- 허니: 왼쪽 뒤에서 팔짱, 래리를 봄 → "사이즈 괜찮네." 에 동의하듯 아델을 위아래로 훑고 끄덕
    S.place(h, HONEY_C03[0], HONEY_C03[1], face_dir(0.9, -0.55))
    HB.arms_crossed(h)
    S.expr(h, {"deadpan": 1.0})
    if t < S_["e3n009"]:
        HB.look_at(h, (LARRY_IN[0], LARRY_IN[1], 0.5), 0.75 * ease(lin(t, 0.2, 0.6)))
    else:
        HB.look_at(h, (ADELE_C03[0], ADELE_C03[1], 0.25 + 0.2 * math.sin((t - S_["e3n009"]) * 5)), 0.85)
        if t > E_["e3n009"]:
            HB.head(h, up=-9 * abs(math.sin((t - E_["e3n009"]) * 5)) * (1 - lin(t, E_["e3n009"], E_["e3n009"] + 0.8)))


CAM_C03_WIDE = Cam((0.4, -0.15, 0.8), (0.58, 1.85, 0.92), 26)
CAM_C03_TWO = Cam((0.18, 0.0, 0.58), (0.5, 1.45, 0.42), 32)
CAM_C03_LARRY = Cam((0.08, 0.55, 0.52), (0.72, 1.52, 0.5), 36)       # 아델 어깨 너머 래리


def c03_cam(S, t):
    if t < C03_S["e3n008"] - 0.05:
        return CAM_C03_WIDE
    if t < C03_S["e3n009"] - 0.05:
        return CAM_C03_TWO
    if t < C03_S["e3n010"] - 0.1:
        return CAM_C03_LARRY
    return CAM_C03_TWO


# ====================================================================== 1막 — 제럴드
# ---- c05: 봉투 벗기기 → 냉동 칠면조 (성에 김) / 레시피 낭독 / "……애도해?" / "감사해." → 아델 배부터 쿵 →
#           허니가 아델 등을 밟고 지나가며 "소스는?"
C05_L, C05_S, C05_E = seq(0.2, "e3n013", "e3n014", "e3n015", ("e3n016", 0.42))
C05_FALL = C05_E["e3n015"] + 0.02
C05_DUR = round(C05_E["e3n016"] + 0.3, 2)
ADELE_C05 = (-1.16, 0.2)
LARRY_C05 = (-0.4, 0.4)               # 테이블 오른쪽 앞 (관객 3/4): 홈쇼핑 호스트처럼 칠면조 소개


def c05_pose(S, t):
    base(S)
    L, a, h = S.larry, S.adele, S.honey
    S_, E_ = C05_S, C05_E
    gp = (GERALD_TABLE[0], GERALD_TABLE[1], TABLE_Z)
    gerald(S, "plain", gp, R(8))
    bag = X(S, "bag")
    if t < 0.75:
        u = lin(t, 0.12, 0.7)
        S.show(bag, (lerp(gp[0], 0.4, u), lerp(gp[1], 0.3, u), TABLE_Z - 0.02 + 1.3 * u - 0.9 * u * u),
               (0, R(-200) * u, 0), scale=(1.0, 1.0, 1.0 + 0.5 * u))
    if t > 0.25:   # 냉기 김
        ph = ((t - 0.25) * 0.35) % 1.0
        S.show(X(S, "frost_puff"), (gp[0] + 0.05 * math.sin(t), gp[1], TABLE_Z + 0.15 + 0.3 * ph), (0, 0, t * 0.3),
               scale=(0.35 + 0.6 * ph) * (1 - ph))
    # ---- 래리: 테이블 오른쪽, 레시피 낭독 (손가락 하나 / 두 팔 벌려 '온 가족')
    S.place(L, LARRY_C05[0], LARRY_C05[1], face_dir(-0.85, -0.55))
    S.L.larry_pose(L, "upright")
    if t < 0.7:
        yank = ease(lin(t, 0.0, 0.12)) * (1 - ease(lin(t, 0.15, 0.6)))
        larry_arms(S, l=(60 + 70 * yank, 0, 20), r=(60 + 70 * yank, 0, 20))
        S.L.larry_grab(L, "l", 1.0); S.L.larry_grab(L, "r", 1.0)
    elif t < E_["e3n013"]:
        k1 = HB.env(t, 0.75, 2.1, fade=0.15)                       # "350도에 네 시간 굽고" 손가락
        k2 = HB.env(t, 2.1, E_["e3n013"] + 0.2, fade=0.2)          # "온 가족이 둘러앉아서—" 두 팔 활짝
        larry_arms(S, r=(75 * k1 + 70 * k2, 0, -10 * k1 - 40 * k2), l=(70 * k2, 0, -40 * k2))
    elif t < E_["e3n015"] + 0.3:
        # "감사해." — 두 손 모아 (경건)
        k = HB.env(t, S_["e3n015"] - 0.1, None, fade=0.2)
        larry_arms(S, l=(55 * k, 0, 25 * k), r=(55 * k, 0, 25 * k))
        L.neck.rotation_euler.x += R(10) * k
    else:
        larry_arms(S, l=(40, 0, 20), r=(40, 0, 20))
        HB.look_at  # noqa (래리는 고개 고정)
    # ---- 아델: 날개 점점 위로 (3단 상승) → "……애도해?" 작게 → "감사해." 굳음 → 배부터 쿵
    d = face_dir(1.0, 0.0)
    d_cheat = lerp(face_dir(LARRY_C05[0] - ADELE_C05[0], LARRY_C05[1] - ADELE_C05[1]), face_dir(0.3, -1.0), 0.4)
    if t < C05_FALL:
        S.place(a, ADELE_C05[0], ADELE_C05[1], d_cheat)
        HB.look_at(a, (LARRY_C05[0], LARRY_C05[1], 0.6), 0.75)
        steps = (ease(lin(t, 0.9, 1.1)) + ease(lin(t, 1.8, 2.0)) + ease(lin(t, 2.7, 2.9))) / 3.0
        hope = ease(lin(t, S_["e3n014"] - 0.1, S_["e3n014"] + 0.2)) * (1 - ease(lin(t, S_["e3n015"] + 0.2, S_["e3n015"] + 0.4)))
        up = steps * (1 - hope)
        for s in ("l", "r"):
            HB.adele_flip(a, s, 15 + 105 * up, 15 * up)
        ahop(S, hop(t, 0.9, 0.22, 0.03) + hop(t, 1.8, 0.22, 0.05) + hop(t, 2.7, 0.22, 0.08)); S.adele_body(tilt=R(-6) * up)
        if hope > 0:   # 한 줄기 희망: 날개 모으고 몸 작게
            HB.adele_flip_aim(a, "l", (0.5, -0.8, -0.2), face=(0.2, -1, 0.3), amt=hope)
            HB.adele_flip_aim(a, "r", (0.5, -0.8, -0.2), face=(0.2, -1, 0.3), amt=hope)
            a.head.rotation_euler.y += R(10) * hope
        if t < 0.6:
            S.expr(a, {"wide": ease(lin(t, 0.3, 0.6))})
        elif t < S_["e3n014"] - 0.1:
            S.expr(a, {"shock": 1.0})
        elif t < S_["e3n015"] + 0.25:
            S.expr(a, {"sleepy": 0.3, "wide": 0.5})
        else:
            S.expr(a, {"wide": 1.0})
            for s in ("l", "r"):
                HB.adele_flip(a, s, 6, 0, amt=ease(lin(t, S_["e3n015"] + 0.3, S_["e3n015"] + 0.5)))
            a.head.rotation_euler.z += R(4) * math.sin(t * 40) * lin(t, S_["e3n015"] + 0.4, C05_FALL)
    else:   # 판자처럼 앞으로 쿵 + 날개만 파르르
        S.place(a, ADELE_C05[0], ADELE_C05[1], d)
        f = lin(t, C05_FALL, C05_FALL + 0.32)
        fall = f * f
        S.adele_body(tilt=R(90) * fall, lift=0.13 * fall + hop(t, C05_FALL + 0.32, 0.16, 0.025))
        # 허니가 밟을 때 눌림
        S.expr(a, {"wide": 1.0})
        a._force_blink = 1.0 if t > C05_FALL + 0.35 else None
        flut = math.sin(t * 45) if t > C05_FALL + 0.35 else 0.0
        for s in ("l", "r"):
            HB.adele_flip(a, s, 12 + 16 * flut, 0, twist=0)
    # ---- 허니: 왼쪽에서 걸어 들어와 아델 등을 밟고 지나감 (머리 쪽으로) → 래리를 보며 "소스는?"
    W0, W1 = C05_FALL - 0.3, C05_FALL + 1.35
    if t > W0 - 0.05:
        p0, p1 = (-2.05, 0.18), (-0.7, 0.14)
        HB.walk(S, h, p0, p1, W0, W1, t, rate=2.2, turn_to=face_dir(0.7, -0.5))
        x = h.root.location.x
        # 아델 몸통(누운) 위: x ∈ [ADELE.x-0.05, ADELE.x+0.5]
        on = max(0.0, min(1.0, (x - (ADELE_C05[0] - 0.12)) / 0.1)) * max(0.0, min(1.0, ((ADELE_C05[0] + 0.55) - x) / 0.1))
        h.root.location.z += 0.17 * on
        HB.look_at(h, (LARRY_C05[0], LARRY_C05[1], 0.65), 0.8 * ease(lin(t, S_["e3n016"] - 0.2, S_["e3n016"] + 0.1)))
        S.expr(h, {"deadpan": 1.0})
        if on > 0.2:   # 밟힌 아델 납작
            a.body.scale = (1.0, 1.0, 1.0)
            S.adele_body(lift=0.13 - 0.03 * on)
    else:
        S.place(h, -4.0, 0.0, 0.0)


CAM_C05_ADELE = Cam((-0.86, -0.46, 0.5), (-1.16, 0.22, 0.38), 40)
CAM_C05_LARRY = Cam((-0.88, -0.25, 0.6), (-0.4, 0.42, 0.5), 38)
CAM_C05_MASTER = Cam((-0.8, -0.98, 0.72), (-0.8, 0.6, 0.42), 26)


def c05_cam(S, t):
    if C05_S["e3n014"] - 0.08 < t < C05_S["e3n015"] - 0.05:
        return CAM_C05_ADELE
    if C05_S["e3n015"] - 0.05 <= t < C05_FALL - 0.02:
        return CAM_C05_LARRY
    return CAM_C05_MASTER


# ---- c06: 소파 — 래리가 냅킨·노란 크레용을 쥐여 줌 / 꿀. 꿀. 꿀. / 하나로 쳐! / 크레용 우적 / ……크레용. /
#           "방금 먹은 거잖아!" (냅킨 인서트) / "그래서 감사해." / "세 번째는 먹어 보고 쓸게." (제럴드 쪽을 봄)
C06_L, C06_S, C06_E = seq(0.45, "e3n017", "e3n018", "e3n019", ("e3n020", 0.38), "e3n076", "e3n077", "e3n021")
C06_BITE = C06_E["e3n019"] + 0.05
C06_DUR = round(C06_E["e3n021"] + 0.3, 2)
C06_INSERT = (C06_S["e3n076"] + 0.15, C06_E["e3n076"] - 0.1)


def c06_pose(S, t):
    base(S)
    L, h = S.larry, S.honey
    S_, E_ = C06_S, C06_E
    gerald(S, "plain", (GERALD_TABLE[0], GERALD_TABLE[1], TABLE_Z), R(8))
    parts = []
    if t > S_["e3n018"] + 0.25: parts.append("w1")
    if t > S_["e3n018"] + 0.95: parts.append("w1b")
    if t > E_["e3n020"] - 0.15: parts.append("w2")
    honey_couch(S, nap=parts, turn=MK["honey_couch_turn_r"])
    S.expr(h, {"deadpan": 1.0})
    lx, ly = MK["larry_couch"]
    S.place(L, lx, ly, face_dir(-0.9, 0.05))
    S.L.larry_pose(L, "upright")
    # 크레용: 래리 손 → 허니 손 → 깨물어 반 토막
    cr = X(S, "crayon") if t < C06_BITE else X(S, "crayon_half")
    give = back(lin(t, 0.05, 0.4)) * (1 - ease(lin(t, 0.6, 0.85)))
    if t < 0.55:
        S.show(cr, (0.0, -0.03, 0.0), (R(90), 0, 0), parent=L.hand_r)
        larry_arms(S, r=(40 + 50 * give, 0, -25 * give))
        S.L.larry_grab(L, "r", 1.0)
    else:
        HB.hold(h, "r", cr, loc=(0.0, -0.02, -0.02), rot=(R(150), 0, 0))
    take = ease(lin(t, 0.25, 0.45)) * (1 - ease(lin(t, 0.6, 0.85)))
    HB.reach(h, "r", (-0.02, -0.25, 0.22), pole=(1.0, 0.3, -0.6), amt=take)
    # 쓰기: 꿀×3 (n018 에 맞춰), 크레용 (n020)
    write = 0.0
    for t0 in (S_["e3n018"] + 0.1, S_["e3n018"] + 0.5, S_["e3n018"] + 0.9, S_["e3n020"] + 0.1):
        if t0 - 0.12 < t < t0 + 0.4:
            write = max(write, math.sin(math.pi * lin(t, t0 - 0.12, t0 + 0.4)))
    hold = ease(lin(t, 0.75, 1.1)) * (1 - ease(lin(t, C06_INSERT[0] - 0.25, C06_INSERT[0]))) \
        + ease(lin(t, C06_INSERT[1], C06_INSERT[1] + 0.2))
    bite = ease(lin(t, C06_BITE - 0.3, C06_BITE - 0.05)) * (1 - ease(lin(t, C06_BITE + 0.25, C06_BITE + 0.5)))
    honey_write(S, t, write, hold * (1 - bite))
    if bite > 0:   # 크레용을 입으로 → 우적
        HB.reach(h, "r", (0.02, -0.12, 0.33), pole=(1.0, 0.2, -0.6), amt=bite)
        h.neck.rotation_euler.x += R(8) * hop(t, C06_BITE, 0.15, 1.0)
    chew(S, h, t, C06_BITE, S_["e3n020"], hz=5, amt=0.5)
    chew(S, h, t, E_["e3n020"], S_["e3n077"], hz=4, amt=0.3)
    # 시선: 래리 (n017, n019, n076 때) / 냅킨 (쓸 때) / 제럴드 (n021 '세 번째는 먹어 보고')
    if t < S_["e3n018"]:
        HB.look_at(h, (lx, ly, 0.62), ease(lin(t, 0.1, 0.4)) * 0.8)
    elif S_["e3n019"] < t < E_["e3n019"]:
        HB.look_at(h, (lx, ly, 0.62), 0.7)
    elif S_["e3n077"] - 0.1 < t < S_["e3n021"] + 0.3:
        HB.look_at(h, (lx, ly, 0.62), 0.8)
    elif t >= S_["e3n021"] + 0.3:
        HB.look_at(h, (GERALD_TABLE[0], GERALD_TABLE[1], TABLE_Z + 0.1), ease(lin(t, S_["e3n021"] + 0.3, S_["e3n021"] + 0.6)))
    # ---- 래리 제스처
    if E_["e3n017"] - 1.0 < t < E_["e3n017"] + 0.1:   # "세 개" 손가락
        larry_arms(S, r=(75 * HB.env(t, E_["e3n017"] - 1.0, E_["e3n017"] + 0.1, 0.15), 0, -15))
    if S_["e3n019"] - 0.05 < t < E_["e3n019"] + 0.25:   # "꿀은 하나로 쳐!" 두 팔 번쩍
        k = back(lin(t, S_["e3n019"] - 0.05, S_["e3n019"] + 0.15)) * (1 - ease(lin(t, E_["e3n019"], E_["e3n019"] + 0.25)))
        larry_arms(S, l=(95 * k, 0, -35 * k), r=(95 * k, 0, -35 * k))
        L.neck.rotation_euler.x += R(-12) * k
    if C06_BITE - 0.1 < t < S_["e3n076"]:   # 크레용 우적에 움찔 (몸 뒤로)
        L.root.rotation_euler.x += R(-6) * ease(lin(t, C06_BITE - 0.1, C06_BITE + 0.15))
    if S_["e3n076"] - 0.05 < t < E_["e3n076"] + 0.2:   # 냅킨을 손가락으로 쿡쿡
        k = HB.env(t, S_["e3n076"] - 0.05, E_["e3n076"] + 0.2, 0.15)
        larry_arms(S, r=(70 * k + 8 * math.sin(t * 18) * k, 0, -30 * k))
    if t > S_["e3n077"] + 0.6:   # "그래서 감사해." → 말문 막힘: 손으로 얼굴
        k = ease(lin(t, S_["e3n077"] + 0.6, S_["e3n077"] + 1.0))
        larry_arms(S, r=(120 * k, 0, -40 * k))
        L.neck.rotation_euler.x += R(14) * k


def c06_cam(S, t):
    S_, E_ = C06_S, C06_E
    if C06_INSERT[0] < t < C06_INSERT[1]:   # 냅킨 인서트 (허니 무릎 위)
        m = HB.world_matrix(X(S, "napkin"))
        c = m.translation
        fwd = m.to_3x3() @ S.V((0.0, 1.0, 0.0))
        return Cam((c.x - fwd.x * 0.13, c.y - fwd.y * 0.13, c.z + 0.4), (c.x + fwd.x * 0.01, c.y + fwd.y * 0.01, c.z), 40)
    if t < S_["e3n018"] - 0.05:
        return CAMS["couch_two"]
    if t < S_["e3n019"] - 0.05:
        return CAMS["honey_couch"]
    if t < S_["e3n020"] - 0.05:
        return CAMS["larry_couch"]
    if t < S_["e3n076"]:
        return CAMS["honey_couch"]
    if t < S_["e3n021"] - 0.05:
        return CAMS["couch_two"]
    return CAMS["honey_couch"]


# ---- c07: 아델이 테이블 위로 올라가 칠면조를 와락 / "넌 이제 제럴드야." / (허니, 냅킨에서 눈도 안 떼고) /
#           "왜? 정 들까 봐?" / "맛 떨어져." BIG / 제럴드 '귀' 막아 주며 족보 / "열두 마리면 한 달 먹겠다." LAUGH
C07_L, C07_S, C07_E = seq(0.3, "e3n022", "e3n023", "e3n024", ("e3n025", 0.1), ("e3n078", 0.8), "e3n079")
C07_DUR = round(C07_E["e3n079"] + 0.35, 2)


def adele_hug(S, t, rub=True, amt=1.0):
    """아델: 테이블 위에서 제럴드를 와락 껴안고 볼을 비빔."""
    a = S.adele
    ax, ay = MK["adele_table"]
    d = face_dir(GERALD_TABLE[0] - ax, GERALD_TABLE[1] - ay)
    S.place(a, ax, ay, d, TABLE_Z)
    r = math.sin(t * 5) * amt if rub else 0.0
    S.adele_body(tilt=R(34) * amt, roll=R(5) * r)
    a.head.rotation_euler = (R(18) * amt, R(10) * r, R(8) * r)
    for s in ("l", "r"):
        HB.adele_flip_aim(a, s, (0.55, -0.75, -0.35), face=(-0.3, -0.5, 1.0), amt=amt)
    return a, d


def c07_pose(S, t):
    base(S)
    a, h = S.adele, S.honey
    S_, E_ = C07_S, C07_E
    gerald(S, "plain", (GERALD_TABLE[0], GERALD_TABLE[1], TABLE_Z), R(8))
    # ---- 허니: 소파, 냅킨에 계속 끄적 (눈도 안 뗌) → "맛 떨어져." 만 고개 들어
    honey_couch(S, nap=("w1", "w1b", "w2"))
    HB.hold(h, "r", X(S, "crayon_half"), loc=(0.0, -0.02, -0.02), rot=(R(150), 0, 0))
    wr = 0.6 + 0.4 * math.sin(t * 2.3)
    up = HB.env(t, S_["e3n025"] - 0.1, E_["e3n025"] + 0.5, fade=0.15)
    honey_write(S, t, wr * (1 - up))
    HB.look_at(h, adele_head_pt(S), up * 0.9)
    if t > S_["e3n079"] - 0.1:   # 손가락으로 세는 척: 고개만 들고
        HB.look_at(h, adele_head_pt(S), ease(lin(t, S_["e3n079"] - 0.1, S_["e3n079"] + 0.2)) * 0.8)
    S.expr(h, {"deadpan": 1.0})
    # ---- 아델
    if t < S_["e3n024"] - 0.1:   # 와락 + 볼 비비기 (황홀)
        adele_hug(S, t)
        S.expr(a, {"sleepy": 1.0})
    elif t < S_["e3n078"] - 0.15:   # 허니 쪽으로 고개: "왜? 정 들까 봐?" (도발) → "맛 떨어져." 에 충격
        adele_hug(S, t, rub=False, amt=0.7)
        HB.look_at(a, honey_head_pt(S, 0.95), 0.85 * ease(lin(t, S_["e3n024"] - 0.1, S_["e3n024"] + 0.15)))
        S.expr(a, {"smug": 0.8} if t < S_["e3n025"] + 0.3 else {"shock": 1.0})
        if t > S_["e3n025"] + 0.3:
            ahop(S, hop(t, S_["e3n025"] + 0.3, 0.25, 0.05)); S.adele_body(tilt=R(-10))
            for s in ("l", "r"):   # 제럴드를 감싸 막음
                HB.adele_flip_aim(a, s, (0.7, -0.6, -0.1), face=(-0.3, -0.5, 1.0), amt=1.0)
    else:
        # 제럴드 '귀'(없음)를 두 날개로 막아 주며 족보 (점점 빨라지며) — 관객 쪽으로 몸을 반쯤
        ax, ay = MK["adele_table"]
        d = face_dir(GERALD_TABLE[0] - ax, GERALD_TABLE[1] - ay)
        S.place(a, ax + 0.11, ay - 0.02, lerp(d, face_dir(0.3, -1.0), 0.35), TABLE_Z)
        S.adele_body(tilt=R(20), roll=R(4) * math.sin(t * 9))
        gx, gy = GERALD_TABLE
        for s in ("l", "r"):   # 두 날개를 앞으로 뻗어 제럴드 '귀' 자리를 덮음
            HB.adele_flip_aim(a, s, (0.35, -0.9, -0.05), face=(0.0, -1.0, 0.35), amt=1.0)
        HB.look_at(a, honey_head_pt(S, 0.95) if t < E_["e3n078"] - 1.2 else CAMS["master"].loc, 0.7)
        sp = lin(t, S_["e3n078"], E_["e3n078"])
        a.head.rotation_euler.z += R(8) * math.sin(t * (8 + 10 * sp))
        S.expr(a, {"angry": 0.6, "wide": 0.4} if t < E_["e3n078"] else {"shock": 1.0})


CAM_C07_WIDE = Cam((-0.42, -0.42, 0.92), (-1.0, 1.15, 0.6), 27)
CAM_C07_ADELE = Cam((-0.55, -0.05, 0.82), (-1.12, 0.8, 0.72), 36)


def c07_cam(S, t):
    S_, E_ = C07_S, C07_E
    if t < S_["e3n023"] - 0.05:
        return CAM_C07_WIDE
    if t < S_["e3n024"] - 0.05:
        return CAMS["honey_couch"]
    if t < S_["e3n025"] - 0.05:
        return CAM_C07_ADELE
    if t < S_["e3n078"] - 0.05:
        return CAMS["honey_couch"]
    if t < S_["e3n079"] - 0.05:
        return CAM_C07_ADELE
    return CAM_C07_WIDE


# ---- c08: 래리 장부 ① — 인서트(메모장) → 3샷 / "다리는 비둘기들이 선불…" / "할부로 팔았어?!" / "목은 아직 협상 중." LAUGH
C08_L, C08_S, C08_E = seq(0.28, "e3n080", "e3n081", "e3n082")
C08_DUR = round(C08_E["e3n082"] + 0.38, 2)
C08_INSERT_END = C08_S["e3n080"] + 1.7


def c08_pose(S, t):
    base(S)
    L, a, h = S.larry, S.adele, S.honey
    S_, E_ = C08_S, C08_E
    gerald(S, "plain", (GERALD_TABLE[0], GERALD_TABLE[1], TABLE_Z), R(8))
    honey_couch(S, nap=("w1", "w1b", "w2"))
    HB.hold(h, "r", X(S, "crayon_half"), loc=(0.0, -0.02, -0.02), rot=(R(150), 0, 0))
    honey_write(S, t, 0.5 + 0.5 * math.sin(t * 2.0), 1.0)
    S.expr(h, {"deadpan": 1.0})
    # ---- 래리: 테이블 오른쪽, 메모장 (왼손) + 볼펜 (오른손) — 홈쇼핑 완판 안내
    lx, ly = MK["larry_table"]
    S.place(L, lx, ly, face_dir(-0.75, -0.6))
    S.L.larry_pose(L, "upright")
    larry_arms(S, l=(35, 0, 30), r=(30, 0, 25))
    S.L.larry_grab(L, "l", 0.6); S.L.larry_grab(L, "r", 0.8)
    if t < C08_INSERT_END:   # 인서트: 메모장을 관객 쪽으로 들어 보임 (월드 고정) + 펜 끝이 부위를 짚음
        notepad(S, NP_INSERT, (R(90), 0, 0), ())
        k = lin(t, S_["e3n080"], C08_INSERT_END)
        tip = (NP_INSERT[0] + lerp(0.035, 0.0, k) + 0.004 * math.sin(t * 14), NP_INSERT[1] - 0.025,
               NP_INSERT[2] + lerp(0.02, 0.035, k))
        S.show(X(S, "pen"), (tip[0] + 0.05, tip[1] - 0.02, tip[2] - 0.09), (R(-20), R(-25), 0))
    else:
        notepad(S, (0.0, -0.02, 0.01), (R(70), 0, R(180)), (), parent=L.hand_l)
        S.show(X(S, "pen"), (0.0, -0.02, 0.0), (R(80), 0, 0), parent=L.hand_r)
    tap = 0.0
    if t > S_["e3n082"]:   # '목-?' 을 펜 끝으로 톡톡
        tap = abs(math.sin((t - S_["e3n082"]) * 10)) * (1 - lin(t, E_["e3n082"], E_["e3n082"] + 0.3))
        larry_arms(S, r=(12 * tap, 0, 8))
    if S_["e3n080"] + 1.8 < t < E_["e3n080"]:   # 쥐 '날개' → 엄지 척
        larry_arms(S, r=(45 * HB.env(t, S_["e3n080"] + 1.8, E_["e3n080"], 0.15), 0, -10))
    # ---- 아델: 테이블 위에서 제럴드를 안은 채 → "할부로 팔았어?!" 홱 돌아 래리에게
    turn_k = ease(lin(t, S_["e3n081"] - 0.25, S_["e3n081"] + 0.05))
    a, d = adele_hug(S, t, rub=t < S_["e3n081"] - 0.3, amt=1.0 - 0.6 * turn_k)
    HB.look_at(a, (lx, ly, 0.65), turn_k * 0.95)
    S.expr(a, {"sleepy": 1.0} if turn_k < 0.1 else ({"angry": 0.6, "shock": 0.4} if t < S_["e3n082"] + 0.3 else {"shock": 1.0}))
    if turn_k > 0:
        ahop(S, hop(t, S_["e3n081"], 0.25, 0.05))
    # 3샷 중 허니는 래리를 흘끗
    if t > S_["e3n082"]:
        HB.look_at(h, (lx, ly, 0.55), 0.5 * ease(lin(t, S_["e3n082"], S_["e3n082"] + 0.3)))


CAM_C08_THREE = Cam((-0.64, -0.72, 0.96), (-0.8, 1.0, 0.5), 22)   # (연출 검수) 높여서 허니가 칠면조 위로 보이고 래리가 프레임 안
NP_INSERT = (-0.34, 0.2, 0.58)            # 인서트 때 메모장 (월드, 글씨가 -Y)


def c08_cam(S, t):
    if t < C08_INSERT_END:   # 래리 메모장 인서트
        x, y, z = NP_INSERT
        return Cam((x + 0.01, y - 0.36, z + 0.03), (x, y, z), 55)
    return CAM_C08_THREE


# ---- c09: 천장 쾅쾅쾅 + 석고 가루 / 사르코 V.O. "Hey! 소음! 경보 울리면 퇴거야!" / 허니가 천장 화재경보기를 올려다보며 쩝 → "……알았어."
C09_L, C09_S, C09_E = seq(0.36, "e3n026", ("e3n027", 0.22))
C09_DUR = round(C09_E["e3n027"] + 0.35, 2)
C09_CLOSE = C09_E["e3n026"] - 0.35


def c09_pose(S, t):
    base(S)
    L, a, h = S.larry, S.adele, S.honey
    S_, E_ = C09_S, C09_E
    gerald(S, "plain", (GERALD_TABLE[0], GERALD_TABLE[1], TABLE_Z), R(8))
    honey_couch(S, nap=("w1", "w1b", "w2"))
    HB.hold(h, "r", X(S, "crayon_half"), loc=(0.0, -0.02, -0.02), rot=(R(150), 0, 0))
    honey_write(S, t, 0.0, 1.0 - 0.6 * ease(lin(t, 0.4, 0.8)))
    lx, ly = MK["larry_table"]
    S.place(L, lx, ly, face_dir(-0.75, -0.6))
    S.L.larry_pose(L, "upright")
    larry_arms(S, l=(35, 0, 30), r=(30, 0, 25))
    notepad(S, (0.0, -0.02, 0.01), (R(70), 0, R(180)), (), parent=L.hand_l)
    up = ease(lin(t, 0.1, 0.35))
    L.neck.rotation_euler.x += R(-30) * up
    S.L.larry_grab(L, "l", 0.6)
    # 천장 쾅! 쾅! 쾅! — 모두 움찔 & 위를 봄
    jolt = sum(hop(t, t0, 0.12, 1.0) for t0 in (0.0, 0.16, 0.32))
    a, d = adele_hug(S, t, rub=False, amt=0.6)
    HB.look_at(a, (-1.0, 0.8, 2.9), up)
    ahop(S, 0.03 * jolt)
    S.expr(a, {"shock": 1.0})
    ceiling_dust(S, t, 0.05, [(-1.05, 0.85)], dur=1.6)
    # 허니: 천장 화재경보기를 올려다봄 → 쩝 (입맛) → "……알았어." (메뉴를 정한 소리)
    det = SMOKE_DET_HOME
    HB.look_at(h, det, ease(lin(t, 0.6, 1.0)), max_turn=85)
    smack = sum(hop(t, t0, 0.18, 1.0) for t0 in (C09_CLOSE + 0.35, C09_CLOSE + 0.65))
    if smack > 0 and not _talking(S_, E_, "e3n027", t):
        S.talk_override(h, 0.45 * smack)
    S.expr(h, {"deadpan": 0.7, "sleepy": 0.3})
    led = S.extra.get("smoke_led")
    if led is not None:
        led.inputs["Emission Strength"].default_value = 6.0 if (t * 1.5) % 1.0 < 0.15 else 0.0


CAM_C09_HONEY = Cam((-0.25, 1.05, 0.52), (-0.6, 1.62, 0.78), 34)


def c09_cam(S, t):
    return CAM_C08_THREE if t < C09_CLOSE else CAM_C09_HONEY


# ====================================================================== 컷 목록 (파트 1)
CUTS = [
    Cut("c01", C01_DUR, c01_pose, c01_cam,
        lines=C01_L,
        cues=[(C01_E["e3n002"], "laugh", 1.6), (C01_E["e3n004"], "big_laugh", 2.6)],
        sfx=[(0.13, "knock"), (0.46, "knock"), (0.79, "knock"), (C01_YANK - 0.05, "creak"), (C01_YANK, "whoosh", 0.3),
             (C01_SLAM, "door_slam")],
        note="콜드 오픈: 우편 투입구에 낀 허니 / 문은 느려 / 문짝째 벽에 쾅 / ……빨라졌네."),
    Cut("c02", C02_DUR, c02_pose, c02_cam,
        lines=C02_L,
        cues=[(C02_E["e3n073"], "big_laugh", 2.6)],
        sfx=[(0.2, "thud"), (0.55, "scrub", 0.45), (0.65, "pebble_clatter", 0.4), (C02_GRAB + 0.55, "chew", 1.6),
             (C02_SPIT, "peck"), (C02_SPIT + 0.35, "pebble_clatter", 0.25)],
        note="퐁 → 조약돌 / 그거 내 돌이야? / 네 돌은 맛없었어 / 청혼용 돌 / 그래서 질겼구나 → 퉤"),
    Cut("c03", C03_DUR, c03_pose, c03_cam,
        lines=C03_L + C03_TL,
        cues=[(0.05, "applause", 2.2), (0.15, "whoo", 1.0), (C03_E["e3n009"], "big_laugh", 2.6)],
        sfx=[(0.02, "window_slide"), (1.42, "box_thud"), (C03_S["e3n010"], "flap"), (C03_S["e3n010"], "squawk")],
        note="래리 창문 진입 + 쓰레기봉투 / 굽는 새 왔어 / ……나 새인데? / ……사이즈 괜찮네. / 꽈아아악!! "
             "(+ 타이틀 카드 위 O.S. 4줄)"),
    # ---- 타이틀 카드 (5초, TITLE_AFTER = "c03") ----
    Cut("c05", C05_DUR, c05_pose, c05_cam,
        lines=C05_L,
        cues=[(C05_E["e3n016"], "big_laugh", 2.6)],
        sfx=[(0.12, "rip"), (C05_FALL + 0.3, "thud"), (C05_FALL + 0.4, "flap"), (C05_FALL + 0.75, "squawk")],
        note="냉동 칠면조 공개 / 레시피 / ……애도해? / 감사해. → 배부터 쿵 / 등 밟고 '소스는?'"),
    Cut("c06", C06_DUR, c06_pose, c06_cam,
        lines=C06_L,
        cues=[(C06_E["e3n021"], "laugh", 1.8)],
        sfx=[(S, "scrub", 0.3) for S in (C06_S["e3n018"] + 0.1, C06_S["e3n018"] + 0.5, C06_S["e3n018"] + 0.9)]
            + [(C06_BITE, "wood_crack"), (C06_BITE + 0.1, "chew", 1.1), (C06_S["e3n020"] + 0.1, "scrub", 0.35)],
        note="B플롯: 감사한 거 세 개 / 꿀 꿀 꿀 / 하나로 쳐 / 크레용 우적 / 그래서 감사해 / 세 번째는 먹어 보고"),
    Cut("c07", C07_DUR, c07_pose, c07_cam,
        lines=C07_L,
        cues=[(C07_E["e3n025"], "big_laugh", 2.6), (C07_E["e3n079"], "laugh", 1.8)],
        sfx=[(0.1, "scrub", 0.6)],
        note="넌 이제 제럴드야 / 이름 붙이지 마 / 정 들까 봐? / 맛 떨어져 / 아이오와 족보 / 열두 마리면 한 달"),
    Cut("c08", C08_DUR, c08_pose, c08_cam,
        lines=C08_L,
        cues=[(C08_E["e3n082"], "laugh", 1.6)],
        sfx=[(C08_S["e3n082"] + 0.1, "peck"), (C08_S["e3n082"] + 0.4, "peck"), (C08_DUR - 0.12, "thud")],
        note="래리 장부 ① (메모장 인서트) / 할부로 팔았어?! / 목은 아직 협상 중"),
    Cut("c09", C09_DUR, c09_pose, c09_cam,
        lines=C09_L,
        cues=[(0.05, "whoo", 0.8), (C09_E["e3n027"], "laugh", 1.8)],
        sfx=[(0.04, "thud"), (0.2, "thud"), (0.36, "thud"), (C09_CLOSE + 0.35, "slurp", 0.4)],
        note="사르코 V.O. 소음! 경보 울리면 퇴거 / 허니 화재경보기 보며 쩝 / ……알았어."),
]


# ---- 파트 2: ep3_part2.py (c10~)
try:
    from ep3_part2 import CUTS as _P2
    CUTS += _P2
except ImportError as _e:      # 파트 1 단독 테스트
    print("[ep3_cuts] part 2 not loaded:", _e, file=sys.stderr)
