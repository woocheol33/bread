"""3화 파트 2 (작가 2): 새 대본 (series/ep3.md) 2막 ~ 태그.  컷 id c50~c67.

    c50  외경 범퍼(오후)        "제럴드, 숨 참아! 돌 들어간다!" (창 안에서 V.O.)
    c51  거실: 펭귄 분장 제럴드   속엔 돌, 겉은 펭귄 / 몇 도에 구워? (OOH) / 펭귄은 존중해!
    c52  거실: 소파              허니! 말 좀 해! / [정적 0.8] 상관있어 / 허니…… / 난 미디엄 레어. (BIG)
    c53  거실: 냅킨 3번          삼 번. 제럴드 / 메뉴가 아니야! / 둘 다 돼 (LAUGH) / 감사하면서? / 그게 추수감사절이야 (BIG)
    c54  주방: 경보기            경보다! / 래리 머리 밟고 경보기 먹음 / 안 울려 + 삡 (LAUGH) / 청구한다 / 꿀로 줄게 / 꿀은 하나로 쳐! (LAUGH)
    c55  거실 와이드             Hey! 냄새로 안다 / 다음은 코 / 제럴드, 튀어! (썰매 → 창밖)
    c56  외경(해 질 녘)          비상계단 '오르막' 썰매 + 내레이터 / 오르막이야아아! (LAUGH)
    c57  옥상                    계속 추워 줘 / 청혼 / (물탱크 O.S.) 식장은 오븐 (LAUGH)
    c58  옥상                    래리 등장 장부 ③ (LAUGH)
    c59  옥상 물탱크              계단 있잖아 / 계단은 느려 (LAUGH) / 식수야! / 간 됐어 (BIG)
    c60  옥상                    한 입 / 제럴드!!! (OOH) / 돌 퉤 / 내 돌이야? / 두부야 (LAUGH) / 비건이었어?!
    c61  옥상                    라벨 인서트 / 브루클린 (BIG) / 환불해야 돼 / 환불은 느려 (BIG)
    c62  외경 범퍼(밤)          위층 창에서 물 폭포 + 사르코 "천장에서 물 샌다!"
    c63  거실(밤)                감사한 거 하나씩 (LAUGH) / 두부라서 감사해 / 먹고 있어 (LAUGH)
    c64  거실(밤)                석고 덩어리 / 나도 감사한 거 있다 … 계약 만료! (BIG+OOH)
    c65  거실(밤)                냅킨 '시끄러운 거' (AWW) / 그거 나야? [정적 0.6] 화재경보기 + 삡 (BIG) / 냅킨 먹음
    c66  태그                    야생 칠면조 / 이 새는 내가 지킨다 / 몇 도에 구워요? (BIG) / 다리 선불 / 팔지 마!!
    c67  태그                    이 나라 미쳤어(카메라) (BIG) / 먹으면 돼 / 선불 받을걸 / 지켜준 거야? / 넌 디저트야 (BIG+APPLAUSE) / 암전 삡

페이싱: beats() 가 음성 wav 실측 길이로 대사를 이어 붙인다 (기본 간격 0.18 s, 웃음 큐 뒤 0.8 s 안팎).
ep3_cuts 의 도우미(base, X, gerald ...)만 쓰고, 파트 2 전용 소품(새 냅킨, 장부 메모장, 외경 연장 벽 등)은
처음 쓸 때 _ensure() 가 만든다.
"""
import math
import os

from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, hop, wobble
import ep3_cuts as _E
from ep3_cuts import base, X, gerald, napkin, notepad, MK, CAMS, COUCH_Z, GERALD_TABLE, ahop
import honey_biped as HB

R = math.radians
ROOF_OFF = getattr(_E, "ROOF_OFF", (80.0, 0.0, 0.0))
TABLE_Z = getattr(_E, "TABLE_Z", 0.437)
OVEN_POS = getattr(_E, "OVEN_POS", (2.3, -0.17, 0.94))
SMOKE_DET_HOME = getattr(_E, "SMOKE_DET_HOME", (1.6, 0.1, 2.925))
BEEP = ("fire_alarm", 0.18)          # 뱃속 '삡'
BLACK_BOX = (300.0, 300.0, -100.0)


def _reg(S, key, ob):
    f = getattr(_E, "_reg", None)
    if f is not None:
        return f(S, key, ob)
    S._props[key] = ob
    ob.location = S.OFF
    S.extra.setdefault("_homes", {})[key] = (tuple(ob.rotation_euler), tuple(ob.scale))


# ====================================================================== 타이밍 (음성 실측)
VOICE = "/home/user/dejalal/build/ep3/voice"
_DUR = {}


def D(lid):
    if lid not in _DUR:
        try:
            import soundfile as sf
            i = sf.info(f"{VOICE}/{lid}.wav")
            _DUR[lid] = i.frames / i.samplerate
        except Exception:
            _DUR[lid] = 1.2
    return _DUR[lid]


GAP = 0.15          # 대사 사이 기본 간격
LAUGH_GAP = 0.75     # 웃음 큐 뒤 다음 대사까지 (웃음 꼬리 위로)
CUE_LEN = dict(laugh=2.0, big_laugh=2.8, ooh=1.3, aww=1.5, applause=2.6, whoo=1.4)


class Beats:
    pass


def beats(spec, t0=0.1, tail=0.3):
    """spec 항목:
         "e3nNNN"                기본 간격 뒤 대사 (웃음 큐 직후면 LAUGH_GAP)
         ("e3nNNN", gap)         직전 대사 끝에서 gap 뒤 (음수 = 겹침)
         ("laugh"|"big_laugh"|"ooh"|"aww"|..., [dur], [gap])  직전 대사 끝에 큐. 다음 대사 간격 = gap(기본 LAUGH_GAP)
         ("pause", s)            의도된 정적 (다음 간격에 더함)
         ("wait", s)             커서를 s 만큼 (예: 삡 뒤 웃음)
       반환: B.T[id] 시작, B.E[id] 끝, B.lines, B.cues, B.dur, B.cue_t[i]"""
    B = Beats()
    B.T, B.E, B.lines, B.cues, B.cue_t = {}, {}, [], [], []
    cur = t0
    nxt = None          # None = 첫 대사 (t0 에서 시작)
    last_cue = 0.0
    for it in spec:
        if isinstance(it, str):
            it = (it,)
        k = it[0]
        if k.startswith("e3n"):
            if len(it) > 1:
                st = cur + it[1]
            else:
                st = cur + (nxt if nxt is not None else 0.0)
            B.T[k], B.E[k] = st, st + D(k)
            B.lines.append((k, round(st, 3)))
            cur = st + D(k)
            nxt = GAP
        elif k == "pause":
            nxt = (nxt if nxt is not None else 0.0) + it[1]
        elif k == "wait":
            cur += it[1]
        else:
            d = it[1] if len(it) > 1 else CUE_LEN.get(k, 2.0)
            g = it[2] if len(it) > 2 else LAUGH_GAP
            B.cues.append((round(cur, 3), k, d))
            B.cue_t.append(cur)
            last_cue = cur
            nxt = g
    B.end = max(cur, last_cue)
    B.dur = round(B.end + tail, 3)
    return B


# ====================================================================== 파트 2 전용 에셋 (처음 쓸 때 생성)
def _penguin_face(S, state):
    """분장 제럴드 윗면에 아델 같은 눈(검은 테+흰 눈테+눈동자) + 짧은 검은 부리."""
    import animals as A
    import assets_ep3 as E3
    from mathutils import Vector
    g = S.extra["gerald"][state]
    body = g["body"]
    tree = A.bvh_of(body)
    blk = A.principled("p2_marker_black", (0.008, 0.008, 0.01), rough=0.35)
    wht = A.principled("p2_marker_white", (0.92, 0.92, 0.9), rough=0.4)
    zoff = body.location.z
    bite = Vector(g["anchors"]["bite"]) - Vector((0, 0, zoff))

    def hit(x, y):
        p, n, _, _ = tree.find_nearest(Vector((x, y, 0.3)))
        if p is None:
            return None, None
        n = (Vector((x, y, 0.3)) - p).normalized()
        return p, n
    eyes = []
    for s in (1, -1):
        p, n = hit(-0.085, s * 0.056)
        if p is None:
            continue
        eyes.append((p, n))
        if state == "bite" and (p - bite).length < 0.08:
            continue
        q = tuple(n.to_track_quat("Z", "Y").to_euler())
        E3.cyl("p2_eye_rim", 0.034, 0.003, blk, tuple(p + n * 0.002), body, rot=q, seg=24)
        E3.cyl("p2_eye_ring", 0.026, 0.003, wht, tuple(p + n * 0.004), body, rot=q, seg=24)
        E3.cyl("p2_eye_dot", 0.011, 0.003, blk, tuple(p + n * 0.006), body, rot=q, seg=16)
    p = (eyes[0][0] + eyes[1][0]) / 2 + Vector((-0.035, 0, -0.008)) if len(eyes) == 2 else None
    if p is not None and not (state == "bite" and (p - bite).length < 0.08):
        n = ((eyes[0][1] + eyes[1][1]) / 2 + Vector((-0.4, 0, 0))).normalized()
        bk = A.cone("p2_beak", 0.014, 0.002, 0.035, blk, tuple(p + n * 0.01), body)
        bk.rotation_euler = n.to_track_quat("Z", "Y").to_euler()


def _ext_build(S):
    """외경: 우리 건물 뒤(비상계단 쪽) 벽을 위아래로 연장 + 다른 층 창(안쪽 커튼 빛) + 다른 층 비상계단 + 옆 건물 + 보도."""
    import bpy
    import animals as A
    import assets_ep2 as E2
    import set_apartment as SA
    M = S.sd["mats"]
    before = set(bpy.data.objects)
    brick = M["brick"]
    iron = M["iron"]
    stone = A.principled("p2_ext_stone", (0.42, 0.36, 0.3), rough=0.8)
    sash = A.principled("p2_ext_sash", (0.08, 0.1, 0.09), rough=0.5)
    curt = A.principled("p2_ext_curtain", (0.75, 0.62, 0.42), rough=0.9)
    bsdf = curt.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.62, 0.3, 1)
    bsdf.inputs["Emission Strength"].default_value = 0.0
    S.extra["p2_ext_curtain"] = bsdf
    y0, y1 = SA.BACK_Y, SA.BACK_Y + SA.WALL_T
    X0, X1 = -6.85, 6.85
    WR, WL = SA.WIN_R, SA.WIN_L
    cols = [(WR["cx"] - WR["w"] / 2, WR["cx"] + WR["w"] / 2), (WL["cx"] - WL["w"] / 2, WL["cx"] + WL["w"] / 2),
            (3.5, 4.42), (-4.2, -3.28)]
    up = [(4.02, 5.62), (7.32, 8.92)]
    lo = [(-2.58, -0.98), (-5.88, -4.28)]
    holes_up = [(a, b, z0, z1) for (a, b) in cols for (z0, z1) in up]
    holes_lo = [(a, b, z0, z1) for (a, b) in cols for (z0, z1) in lo]
    E2.wall_with_holes("p2_ext_wall_up", X0, X1, 3.8, 10.6, y0, y1, holes_up, brick)
    E2.wall_with_holes("p2_ext_wall_lo", X0, X1, -7.6, -0.4, y0, y1, holes_lo, brick)
    # 같은 층 바깥 칸(3.5/-4.2) 창: 기존 벽이 있으니 창틀/돌 장식만 (커튼 판을 벽 바로 앞에)
    win_list = holes_up + holes_lo
    S.extra["p2_sarko_win"] = (WR["cx"], up[0][0], up[0][1])
    for (a, b, z0, z1) in win_list + [(c[0], c[1], WR["z0"], WR["z1"]) for c in cols[2:]]:
        cx, w, h = (a + b) / 2, b - a, z1 - z0
        inner = z0 > -0.5 and z1 < 3.8     # 우리 층 바깥 칸: 구멍이 없다 → 벽 앞에 어두운 유리
        SA.box("p2_ext_sill", (w + 0.16, 0.16, 0.07), (cx, y1 + 0.06, z0 - 0.035), stone, 0.01)
        SA.box("p2_ext_lintel", (w + 0.2, 0.1, 0.2), (cx, y1 + 0.04, z1 + 0.1), stone, 0.01)
        if inner:
            SA.box("p2_ext_fakeglass", (w, 0.02, h), (cx, y1 + 0.011, (z0 + z1) / 2), sash, 0.0)
        else:
            SA.box("p2_ext_curtain", (w, 0.02, h), (cx, y0 + 0.2, (z0 + z1) / 2), curt, 0.0)
            for nm, size, loc in (("L", (0.05, 0.06, h), (a + 0.025, y0 + 0.08, (z0 + z1) / 2)),
                                  ("R", (0.05, 0.06, h), (b - 0.025, y0 + 0.08, (z0 + z1) / 2)),
                                  ("M", (w, 0.05, 0.04), (cx, y0 + 0.08, z0 + h * 0.5))):
                SA.box("p2_ext_sash" + nm, size, loc, sash, 0.003)
    SA.box("p2_ext_cornice", (X1 - X0 + 0.3, 0.55, 0.45), (0, y1 + 0.2, 10.5), M.get("cornice", stone), 0.03)
    SA.box("p2_ext_band", (X1 - X0 + 0.1, 0.2, 0.18), (0, y1 + 0.08, -0.48), stone, 0.01)
    # 다른 층 비상계단 (발판 + 난간)
    fx0, fx1 = -0.35, 2.55
    fy0, fy1 = y1 + 0.04, y1 + 1.05
    for zf in (SA.FE_Z + 3.3 * k for k in (-2, -1, 1, 2)):
        if abs(zf - (SA.FE_Z + 3.1)) > 0.3:
            SA.box("p2_ext_fe_deck", (fx1 - fx0, fy1 - fy0, 0.04), ((fx0 + fx1) / 2, (fy0 + fy1) / 2, zf), iron, 0.003)
        rz = zf + 0.95
        SA.tube("p2_ext_fe_rail", [(fx0, fy0, rz), (fx0, fy1, rz), (fx1, fy1, rz), (fx1, fy0, rz)], 0.016, iron)
        SA.tube("p2_ext_fe_rail2", [(fx0, fy1, zf + 0.5), (fx1, fy1, zf + 0.5)], 0.01, iron)
        for i in range(13):
            xx = fx0 + i * (fx1 - fx0) / 12
            SA.box("p2_ext_fe_bal", (0.014, 0.014, 0.95), (xx, fy1, zf + 0.475), iron, 0.0)
        if zf < 3.0 or zf > 3.5:   # 층 사이 사선 계단
            ys = fy1 - 0.32
            for dy in (-0.25, 0.25):
                SA.tube("p2_ext_fe_str", [(1.2, ys + dy, zf), (-0.25, ys + dy, zf + 3.0)], 0.03, iron)
    # 옆 건물 + 보도
    SA.box("p2_ext_bldgL", (8.0, 10.0, 19.0), (X0 - 4.0, y0 + 5.2, 1.9), M.get("facade_red", brick), 0.0)
    SA.box("p2_ext_bldgR", (8.0, 10.0, 17.0), (X1 + 4.0, y0 + 5.4, 0.9), M.get("facade_brown", brick), 0.0)
    SA.box("p2_ext_sidewalk", (40.0, 4.0, 0.2), (0, y1 + 2.0, -7.6), M.get("concrete", stone), 0.0)
    S.extra["p2_ext_objs"] = [o for o in bpy.data.objects if o not in before]


def _ext_lights(S):
    import bpy
    import animals as A
    from mathutils import Vector

    def L(name, typ, loc, tgt, e, col, size):
        ld = bpy.data.lights.new(name, typ)
        ld.energy, ld.color = e, col
        if typ == "AREA":
            ld.size = size
        else:
            ld.shadow_soft_size = size
            if typ == "SPOT":
                ld.spot_size = R(70)
                ld.spot_blend = 0.6
        lo = A.link(bpy.data.objects.new(name, ld))
        lo.location = loc
        lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        lo.hide_render = True
        return lo
    S.extra["p2_ext_lights"] = {
        "day_fill": L("p2_ext_dayfill", "AREA", (1.0, 11.0, 2.0), (0.8, 2.8, 1.5), 900.0, (1.0, 0.95, 0.88), 6.0),
        "dusk": L("p2_ext_dusk", "AREA", (-5.0, 9.0, 3.0), (0.6, 2.8, 1.6), 1400.0, (1.0, 0.5, 0.22), 4.0),
        "dusk_fill": L("p2_ext_duskfill", "AREA", (4.0, 10.0, 1.0), (0.6, 2.8, 1.6), 350.0, (0.55, 0.6, 1.0), 6.0),
        "lamp": L("p2_ext_lamp", "SPOT", (3.5, 7.5, -1.5), (0.8, 2.8, 2.5), 2600.0, (1.0, 0.6, 0.28), 0.3),
        "moon": L("p2_ext_moon", "AREA", (-3.0, 10.0, 8.0), (0.8, 2.8, 3.0), 700.0, (0.45, 0.58, 1.0), 6.0),
        "win": L("p2_ext_win", "AREA", (1.15, 4.3, 5.0), (1.15, 2.8, 4.6), 60.0, (1.0, 0.7, 0.4), 1.0),
    }


def _ensure(S):
    ex = S.extra
    if ex.get("p2_ready"):
        return
    import bpy
    import animals as A
    import assets_ep3 as E3
    from mathutils import Vector
    blk = A.principled("p2_black", (0.0, 0.0, 0.0), rough=1.0)
    blk.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    E3.box("p2_blackbox", (2.0, 2.0, 2.0), BLACK_BOX, blk, None, bev=0)
    wm = A.principled("p2_water", (0.55, 0.7, 0.8), rough=0.04)
    b = wm.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 0.85
    b.inputs["IOR"].default_value = 1.33
    ex["p2_water_mat"] = wm
    for i in range(24):
        r = 0.035 + 0.025 * ((i * 7) % 5) / 4.0
        _reg(S, f"p2_drop{i}", A.sphere(f"p2_drop{i}", r, wm, (0, 0, 0), None, scale=(1, 1, 1.5), seg=12))
    pm = A.principled("p2_puddle", (0.3, 0.31, 0.33), rough=0.35, coat=0.2)
    for ob in bpy.data.objects:   # 옥상 세트의 큰 웅덩이가 밤하늘을 비춰 검은 구멍처럼 보임 → 작게
        if ob.name.startswith("puddle") and ob.scale.x > 0.8:
            ob.scale = (ob.scale.x * 0.35, ob.scale.y * 0.35, ob.scale.z)
    _reg(S, "p2_puddle", A.sphere("p2_puddle", 0.5, pm, (0, 0, 0), None, scale=(1.0, 0.8, 0.012), seg=32))
    for i in range(8):
        _reg(S, f"p2_drip{i}", A.sphere(f"p2_drip{i}", 0.012, wm, (0, 0, 0), None, scale=(1, 1, 1.4), seg=8))
    for st in ("paint", "bite"):
        try:
            if not any(c.name.startswith("p2_eye") for c in ex["gerald"][st]["body"].children):
                _penguin_face(S, st)
        except Exception as e:
            print("penguin face skipped", e)
    for nm, loc, tgt, e, col, size in (("p2_nightfill", (-0.2, -2.2, 2.3), (-0.4, 1.4, 0.5), 150.0, (1.0, 0.8, 0.6), 2.5),
                                       ("p2_winfill", (0.75, 1.55, 1.6), (1.15, 2.6, 0.95), 45.0, (1.0, 0.82, 0.62), 0.8),
                                       ("p2_dayfill", (-0.5, -2.0, 1.6), (-0.6, 1.0, 0.6), 60.0, (1.0, 0.92, 0.82), 2.5)):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.color, ld.size = e, col, size
        lo = A.link(bpy.data.objects.new(nm, ld))
        lo.location = loc
        lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        lo.visible_glossy = False
        ex[nm] = lo
    # 조약돌 빈 그릇 / 석고 덩어리 / 경보기 전선 / 뱉는 전선 조각
    bowl = A.empty("p2_bowl")
    cer = A.principled("p2_bowl_mat", (0.55, 0.62, 0.7), rough=0.3, coat=0.4)
    E3.lathe("p2_bowl_mesh", [(0.0, 0.0), (0.05, 0.0), (0.075, 0.02), (0.085, 0.05), (0.08, 0.052), (0.068, 0.022),
                              (0.0, 0.008)], cer, (0, 0, 0), bowl)
    _reg(S, "p2_bowl", bowl)
    tofu = A.principled("p2_tofu", (0.86, 0.8, 0.62), rough=0.7)
    leg = A.empty("p2_leg")
    A.sphere("p2_leg_meat", 0.04, tofu, (0, 0, 0.03), leg, scale=(1.0, 1.0, 1.6), seg=12)
    E3.cyl("p2_leg_bone", 0.009, 0.05, tofu, (0, 0, -0.035), leg, seg=8)
    _reg(S, "p2_leg", leg)
    plaster = A.principled("p2_plaster", (0.85, 0.84, 0.8), rough=0.95)
    _reg(S, "p2_chunk", A.sphere("p2_chunk", 0.05, plaster, (0, 0, 0), None, scale=(1.3, 1.0, 0.55), seg=8))
    dust = A.principled("p2_dust", (0.9, 0.88, 0.84), rough=1.0)
    dn = dust.node_tree.nodes["Principled BSDF"]
    dn.inputs["Alpha"].default_value = 0.35
    for i in range(10):
        _reg(S, f"p2_dust{i}", A.sphere(f"p2_dust{i}", 0.04 + 0.02 * (i % 3), dust, (0, 0, 0), None, seg=8))
    wire = A.empty("p2_wires")
    import set_apartment as SA
    wr = A.principled("p2_wire_red", (0.7, 0.05, 0.03), rough=0.5)
    wb = A.principled("p2_wire_blk", (0.02, 0.02, 0.02), rough=0.5)
    SA.tube("p2_wire_a", [(0, 0, 0), (0.01, 0.0, -0.08), (0.03, 0.01, -0.16)], 0.003, wr).parent = wire
    SA.tube("p2_wire_b", [(0.02, 0, 0), (0.0, 0.01, -0.1), (-0.02, 0.0, -0.13)], 0.003, wb).parent = wire
    E3.cyl("p2_wire_plate", 0.03, 0.006, A.principled("p2_wire_plate", (0.85, 0.85, 0.82), rough=0.5), (0.01, 0, -0.003), wire)
    _reg(S, "p2_wires", wire)
    spit = A.empty("p2_spitwire")
    SA.tube("p2_spit_a", [(0, 0, 0), (0.02, 0.0, 0.01), (0.04, 0.01, -0.005)], 0.003, wr).parent = spit
    _reg(S, "p2_spitwire", spit)
    _ext_build(S)
    _ext_lights(S)
    _waterfall(S)
    ex["p2_ready"] = True


def _waterfall(S):
    """위층(사르코) 창턱에서 쏟아지는 물줄기: 하얗게 부서지는 굵은 줄기 (포물선 튜브 3가닥) + 떨어지는 물방울."""
    import animals as A
    import set_apartment as SA
    wm = A.principled("p2_fall", (0.82, 0.9, 0.97), rough=0.15, coat=0.5)
    b = wm.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 0.35
    b.inputs["Emission Color"].default_value = (0.6, 0.75, 1.0, 1)
    b.inputs["Emission Strength"].default_value = 0.25
    root = A.empty("p2_waterfall")
    for k, (dx, r, v) in enumerate(((0.0, 0.09, 1.0), (-0.18, 0.05, 0.85), (0.17, 0.06, 1.12))):
        pts = []
        for i in range(26):
            u = i / 25
            tt = u * 1.35
            pts.append((dx + 0.08 * dx * tt * 6, 0.05 + 0.55 * v * tt, -4.9 * tt * tt))
        SA.tube(f"p2_fall_{k}", pts, r, wm).parent = root
    _reg(S, "p2_waterfall", root)
    for i in range(24, 40):
        _reg(S, f"p2_spray{i}", A.sphere(f"p2_spray{i}", 0.05 + 0.02 * (i % 3), wm, (0, 0, 0), None, seg=10))


def _sky(S, mode):
    """apt 'day' 월드의 하늘을 오후/해 질 녘으로 (외경 범퍼). 다른 컷에선 기본값 복귀."""
    w = S.bpy.context.scene.world
    if w is None or not w.use_nodes:
        return
    for n in w.node_tree.nodes:
        if n.bl_idname == "ShaderNodeTexSky":
            if mode == "dusk":
                n.sun_elevation, n.sun_rotation = R(3.5), R(250)
            else:
                n.sun_elevation, n.sun_rotation = R(38), R(160)
        if n.bl_idname == "ShaderNodeBackground" and S.light_mode == "day":
            n.inputs[1].default_value = 0.35 if mode == "dusk" else 0.12


def B(S, where="apt", window=0.0, smoke_det=True, fill=None, ext=None):
    """모든 파트 2 pose 의 첫 줄."""
    try:
        base(S, where=where, window=window, smoke_det=smoke_det)
    except TypeError:
        base(S, where=where, window=window)
    _ensure(S)
    ex = S.extra
    for k in ("p2_nightfill", "p2_winfill", "p2_dayfill"):
        ex[k].hide_render = True
    if fill:
        for k in fill:
            ex["p2_" + k].hide_render = False
    for k, lo in ex["p2_ext_lights"].items():
        lo.hide_render = not (ext and k in ext)
    if where == "apt":
        _sky(S, "dusk" if ext and "dusk" in ext else "day")
    ex["p2_ext_curtain"].inputs["Emission Strength"].default_value = 3.0 if S.light_mode == "night" else 0.0


# ====================================================================== 공통 도우미
def FL(f, e):
    """아델 날개 하나를 '예전 포즈 값'(옛 부호 관례)으로 넣는다 (HB 날개 포즈와 섞어 써도 된다)."""
    from mathutils import Euler, Matrix
    y = -e[1]
    tw = math.copysign(R(70) * min(1.0, abs(y) / R(100)), y)
    m = Euler((e[0], y, e[2]), 'XYZ').to_matrix() @ Matrix.Rotation(tw, 3, 'Z')
    f.rotation_euler = m.to_euler('XYZ')


def flap(S, t, hz=7.0, amp=55.0, base_up=40.0):
    s = math.sin(t * 2 * math.pi * hz)
    up = base_up + amp * (0.5 + 0.5 * s)
    HB.adele_flip(S.adele, "l", up, 10)
    HB.adele_flip(S.adele, "r", up, 10)


def flips_rest(a, up=12.0):
    HB.adele_flip(a, "l", up)
    HB.adele_flip(a, "r", up)


def larry_arms(S, l=None, r=None):
    """래리 팔 (upright 기준에 더하는 회전, 도): x+ = 팔 앞으로/위로."""
    L = S.larry
    for side, v in (("l", l), ("r", r)):
        if v is None:
            continue
        arm = getattr(L, f"arm_{side}")
        e = arm.rotation_euler
        arm.rotation_euler = (e.x + R(v[0]), e.y + R(v[1]), e.z + R(v[2]))


def larry_up(S, x, y, turn, z=0.0):
    HB.larry_upright(S, S.larry, x, y, turn)
    if z:
        S.larry.root.location.z = z


def larry_pad(S, t, write=False, parts=(), read=1.0):
    """래리: 왼손에 장부(가슴 앞), 오른손 볼펜으로 끄적 (ep3_cuts 메모장/볼펜, 1막과 같은 손 위치)."""
    L = S.larry
    sc = 6 * math.sin(t * 20) if write else 0.0
    larry_arms(S, l=(35 * read, 0, 30 * read), r=(30 * read + sc, 0, 25 * read))
    S.L.larry_grab(L, "l", 0.6)
    S.L.larry_grab(L, "r", 0.8)
    notepad(S, (0.0, -0.02, 0.01), (R(70), 0, R(180)), parts, parent=L.hand_l)
    S.show(X(S, "pen"), (0.0, -0.02, 0.0), (R(80), 0, 0), parent=L.hand_r)
    if write:
        L.neck.rotation_euler.x += R(14)


def jaw_tip(h):
    from mathutils import Vector
    return HB.world_matrix(h.jaw) @ Vector((0.0, -0.085, 0.004))


def honey_hang(S, jaw, turn, t=0.0, swing=0.0, up=38.0, kick=1.0, roll=0.0):
    """두발 허니가 이빨로 jaw(월드 점)에 매달림."""
    from mathutils import Vector
    h = S.honey
    S.place(h, 0.0, 0.0, turn)
    h.root.rotation_euler = (swing, roll, turn)
    HB.head(h, up=up)
    k = math.sin(t * 2 * math.pi * 1.7)
    h.leg_l.rotation_euler.x = R(-6 + 16 * k) * kick
    h.leg_r.rotation_euler.x = R(-6 - 16 * k) * kick
    h.leg_l.rotation_euler.y, h.leg_r.rotation_euler.y = R(6), R(-6)
    HB.arm(h, "l", 8 + 6 * k * kick, 16, 12)
    HB.arm(h, "r", 8 - 6 * k * kick, 16, 12)
    p = jaw_tip(h)
    h.root.location = Vector(jaw) - p
    return h.root.location


def paw_to(h, side, pt, pole=(1.0, 0.3, -0.6), amt=1.0, roll=0.0):
    HB.reach(h, side, HB._hips_local(h, pt), pole=pole, amt=amt, roll=roll)


def fwd_of(turn):
    return math.sin(turn), -math.cos(turn)


def gerald_up(S, state, x, y, face=0.0, z=0.0, lean=0.0, parent=None):
    """제럴드를 펭귄처럼 세움 (목 쪽이 위, 분장 얼굴이 face 방향)."""
    from mathutils import Euler, Vector
    m = Euler((0, 0, face), "XYZ").to_matrix() @ Euler((lean, 0, 0), "XYZ").to_matrix() @ \
        Euler((0, R(90), R(-90)), "XYZ").to_matrix()
    off = m @ Vector((0.0, 0.0, 0.11))
    loc = Vector((x, y, z + 0.215)) - Vector((off.x, off.y, 0.0))
    ob = X(S, "gerald_" + state)
    S.show(ob, tuple(loc), tuple(m.to_euler("XYZ")))
    return ob


def honey_wet_drips(S, origin, t, t0, n=8, spread=0.18):
    for i in range(n):
        ph = ((t - t0) * 1.6 + i / n) % 1.0
        ang = i * 2.4
        x = origin[0] + spread * math.cos(ang) * 0.6
        y = origin[1] + spread * math.sin(ang) * 0.4
        z = origin[2] - 0.5 * 9.8 * (ph * 0.3) ** 2
        if z > 0.01 and t > t0:
            S.show(X(S, f"p2_drip{i}"), (x, y, z))


def nod(t, t0, dur=0.4, deg=10.0):
    return deg * math.sin(math.pi * lin(t, t0, t0 + dur)) if t0 < t < t0 + dur else 0.0


def _lap(h, dy=-0.19, dz=0.085):
    from mathutils import Vector
    return HB.world_matrix(h.hips) @ Vector((0.0, dy, dz))


def CA(target, az, dist, dz, lens, fstop=None):
    """target 을 az(도, 0 = 정면 -Y 쪽에서, + = 오른쪽(+X)에서) 방향 dist 거리, 높이 차 dz 에서 본다."""
    tx, ty, tz = target
    return Cam((tx + math.sin(R(az)) * dist, ty - math.cos(R(az)) * dist, tz + dz), target, lens, fstop, target if fstop else None)


def shake(c, t, t0, dur=0.5, amp=0.012):
    if not (t0 < t < t0 + dur):
        return c
    k = (1 - lin(t, t0, t0 + dur))
    dx = amp * k * math.sin(t * 73)
    dz = amp * k * math.sin(t * 61 + 1)
    return Cam((c.loc[0] + dx, c.loc[1], c.loc[2] + dz), c.target, c.lens, c.fstop, c.focus)


def ceiling_dust(S, t, t0, center, n=10, spread=0.6, z0=2.9):
    """천장 쾅 → 석고 가루가 솔솔."""
    if t < t0:
        return
    for i in range(n):
        u = t - t0 - 0.05 * i
        if u < 0:
            continue
        ang = i * 2.3
        x = center[0] + spread * math.cos(ang) * (0.3 + 0.07 * i)
        y = center[1] + spread * math.sin(ang) * (0.3 + 0.07 * i) * 0.6
        z = z0 - 0.9 * u - 0.5 * u * u
        if z > 0.05:
            S.show(X(S, f"p2_dust{i % 10}"), (x, y, z), scale=1.0 + 1.5 * u)


# ====================================================================== 블로킹 (거실 낮) — 1막(ep3_cuts MK)과 같은 자리
HC = MK["honey_couch"]                 # 허니: 소파 오른쪽 방석
LT = MK["larry_table"]                 # 래리: 테이블 오른쪽 앞
LT_TURN = face_dir(-0.75, -0.6)
GT = GERALD_TABLE                      # 제럴드: 테이블 오른쪽 반
AT = MK["adele_table"]                 # 아델: 테이블 위
BOWL = (-1.38, 0.6)


def honey_sofa(S, t, parts=("w1", "w1b", "w2"), write=0.0, up=0.0):
    """허니: 소파 + 무릎 냅킨 + 반 토막 크레용 (1막 c07~c09 와 같은 자세). up 0..1 = 고개를 들어 냅킨에서 눈을 뗌."""
    h = _E.honey_couch(S, nap=parts)
    HB.hold(h, "r", X(S, "crayon_half"), loc=(0.0, -0.02, -0.02), rot=(R(150), 0, 0))
    _E.honey_write(S, t, write * (1 - up), 1.0)
    S.expr(h, {"deadpan": 1.0})
    return h


def nap_world(S):
    return HB.world_matrix(X(S, "napkin")).translation


def larry_table(S, t, write=False, parts=()):
    L = S.larry
    larry_up(S, LT[0], LT[1], LT_TURN)
    larry_pad(S, t, write=write, parts=parts)
    return L


# ---------------------------------------------------------------------- c50 외경 범퍼 (오후)
B50 = beats(["e3n083"], t0=0.35, tail=0.15)
CAM_EXT_A = Cam((2.2, 9.5, -1.2), (0.9, 2.8, 2.2), 30)
CAM_EXT_B = Cam((2.0, 9.0, -0.7), (0.9, 2.8, 1.5), 34)


def c50_pose(S, t):
    B(S, window=1.0, ext=("day_fill",))
    a = S.adele
    # 열린 창 안쪽으로 아델 뒤통수가 살짝 (돌 와르르)
    S.place(a, 1.15, 2.15, face_dir(0.0, -1.0))
    S.adele_body(tilt=R(25) + R(8) * math.sin(t * 9))
    gerald_up(S, "paint", 0.95, 2.1, face=R(180))


def c50_cam(S, t):
    return cam_blend(CAM_EXT_A, CAM_EXT_B, ease(lin(t, 0.0, B50.dur)))


def cam_blend(c0, c1, x):
    return Cam(vlerp(c0.loc, c1.loc, x), vlerp(c0.target, c1.target, x), lerp(c0.lens, c1.lens, x), c1.fstop or c0.fstop, c1.focus)


# ---------------------------------------------------------------------- c51 펭귄 분장 제럴드 / 몇 도에 구워? / 펭귄은 존중해!
B51 = beats(["e3n029", "e3n030", ("ooh", 1.3, 0.55), "e3n084"], t0=0.1, tail=0.15)
INS51 = B51.T["e3n029"] + 1.35
G51 = (GT[0] + 0.02, GT[1] - 0.02)
A51 = (AT[0] + 0.06, AT[1] - 0.04)
CAM51_INS = Cam((-0.9, -0.22, 0.86), (-0.96, 0.76, 0.7), 32)
CAM51_3 = Cam((-0.62, -0.75, 0.92), (-0.68, 1.1, 0.62), 26)
CAM51_L = CA((LT[0], LT[1], 0.42), -30, 1.25, 0.12, 34)
CAM51_AG = Cam((-1.0, -0.5, 0.65), (-1.0, 0.78, 0.75), 30)


def c51_pose(S, t):
    B(S, fill=("dayfill",))
    a, L = S.adele, S.larry
    T = B51.T
    l30, l84 = T["e3n030"], T["e3n084"]
    ooh = B51.cue_t[0]
    gerald_up(S, "paint", G51[0], G51[1], face=R(-8), z=TABLE_Z)
    S.show(X(S, "p2_bowl"), (BOWL[0], BOWL[1], TABLE_Z))
    honey_sofa(S, t, write=0.7 + 0.3 * math.sin(t * 2.1))
    # 아델: 제럴드 옆 차렷 (판박이) — 배를 토닥 → 허리에 손
    S.place(a, A51[0], A51[1], face_dir(0.12, -1.0), TABLE_Z)
    if t < l30:
        pat = abs(math.sin(t * 9)) * HB.env(t, 0.2, INS51 - 0.1, 0.15)
        HB.adele_pose_point(a, "r", (G51[0], G51[1] - 0.06, TABLE_Z + 0.2 + 0.03 * pat), HB.env(t, 0.15, INS51, 0.15), look=False)
        HB.adele_pose_hands_on_hips(a, HB.env(t, INS51 + 0.1, None, 0.2))
        a.head.rotation_euler.x += R(-10) * HB.env(t, INS51 + 0.1, None)
        S.expr(a, {"smug": 1.0})
    elif t < l84 - 0.1:   # 래리 질문 — 아델 고개만 래리 쪽, 서서히 얼굴이 굳음
        HB.adele_pose_hands_on_hips(a, 1.0 - ease(lin(t, ooh, ooh + 0.3)))
        HB.look_at(a, (LT[0], LT[1], 0.45), ease(lin(t, l30 + 0.4, l30 + 0.7)))
        S.expr(a, {"smug": 0.5, "wide": 0.5} if t < ooh else {"wide": 1.0})
    else:                 # "펭귄은 안 구워! 펭귄은 존중해!" — 폭발 → 날개로 제럴드와 자기를 가리킴
        S.expr(a, {"angry": 1.0})
        ahop(S, hop(t, l84, 0.25, 0.06))
        if t < l84 + 1.0:
            HB.adele_pose_flail(a, t, 1.0 - ease(lin(t, l84 + 0.7, l84 + 1.0)))
        else:
            k = ease(lin(t, l84 + 1.0, l84 + 1.2))
            HB.adele_pose_point(a, "r", (G51[0], G51[1] - 0.05, TABLE_Z + 0.25), k, look=False)
            HB.adele_flip(a, "l", 25 + 40 * k, 50 * k)
            a.head.rotation_euler.x += R(-12)
    # 래리: 장부에 진지하게 메모
    larry_table(S, t, write=(t < l30 or ooh < t < l84 + 0.6))
    if t > l84:
        L.neck.rotation_euler.x += R(-12) * ease(lin(t, l84, l84 + 0.3))


def c51_cam(S, t):
    T = B51.T
    if t < INS51:
        return CAM51_INS
    if T["e3n030"] - 0.1 <= t < B51.cue_t[0] + 0.3:
        return CAM51_L
    if t >= T["e3n084"] - 0.05:
        return CAM51_AG
    return CAM51_3


# ---------------------------------------------------------------------- c52 허니! 말 좀 해! / [정적] 상관있어 / 허니…… / 난 미디엄 레어.
B52 = beats(["e3n031", ("pause", 0.62), "e3n032", ("e3n033", 0.12), ("e3n034", 0.12), ("big_laugh", 2.8)], t0=0.1, tail=0.45)
A52 = (-1.02, 0.98)                         # 테이블 뒤 가장자리, 소파(허니) 쪽을 봄
A52_TURN = face_dir(0.4, 0.64)
CAM52_A = Cam((-0.42, 1.72, 1.02), (-1.02, 0.95, 0.78), 28)       # 아델 싱글 (허니 쪽에서)
CAM52_H = Cam((-1.02, 0.45, 0.98), (-0.62, 1.62, 0.8), 32)      # 허니 싱글 (아델 어깨 너머)
CAM52_2 = Cam((-1.35, -0.55, 1.0), (-0.82, 1.25, 0.62), 26)       # 투샷 마스터


def c52_pose(S, t):
    B(S, fill=("dayfill",))
    a, h, L = S.adele, S.honey, S.larry
    T = B52.T
    l31, l32, l33, l34 = T["e3n031"], T["e3n032"], T["e3n033"], T["e3n034"]
    lol = B52.cue_t[0]
    gerald_up(S, "paint", G51[0], G51[1], face=R(-8), z=TABLE_Z)
    S.show(X(S, "p2_bowl"), (BOWL[0], BOWL[1], TABLE_Z))
    larry_table(S, t, write=t < lol)
    # 허니: 냅킨 → (정적 0.8) 천천히 고개 듦 → 진지 → 그대로
    up = ease(lin(t, B52.E["e3n031"] + 0.05, l32 + 0.1))
    honey_sofa(S, t, write=1.0, up=up)
    if up > 0.05:
        HB.look_at(h, (A52[0], A52[1], TABLE_Z + 0.42), up)
    # 아델
    S.place(a, A52[0], A52[1], A52_TURN, TABLE_Z)
    if t < l32:
        S.expr(a, {"angry": 1.0} if t < B52.E["e3n031"] else {"wide": 0.6})
        if t < B52.E["e3n031"]:
            HB.adele_pose_flail(a, t, 1.0 - ease(lin(t, l31 + 0.8, B52.E["e3n031"])))
            ahop(S, hop(t, l31 + 0.1, 0.25, 0.05))
        else:
            HB.adele_pose_hands_on_hips(a, 0.6)
    elif t < l34 + 0.3:   # 감동 직전 — 날개를 가슴에 모음, 눈 반짝
        k = ease(lin(t, l32 + 0.3, l33))
        FL(a.flip_l, (R(-30) * k, R(-20), R(40) * k))
        FL(a.flip_r, (R(-30) * k, R(20), R(-40) * k))
        S.adele_body(tilt=R(-6) * k, lift=0.02 * k)
        a.head.rotation_euler = (R(-8) * k, R(8) * k, 0)
        S.expr(a, {"sleepy": 0.35 * k, "wide": 0.65})
        a._force_blink = 0.25 * k
    else:                 # 미디엄 레어 — 날개가 툭 떨어지고 → 웃음 속에 뒤로 뻣뻣하게 쿵
        flips_rest(a, 8)
        S.expr(a, {"deadpan": 1.0})
        fall = ease(lin(t, lol + 0.35, lol + 0.75))
        S.adele_body(tilt=R(-85) * fall, lift=0.1 * fall)
        fx, fy = fwd_of(A52_TURN)
        a.root.location.x -= 0.12 * fall * fx
        a.root.location.y -= 0.12 * fall * fy


def c52_cam(S, t):
    T = B52.T
    if t < B52.E["e3n031"] + 0.05:
        return CAM52_A
    if t < T["e3n033"] - 0.05:
        return CAM52_H
    if t < T["e3n034"] - 0.05:
        return CAM52_A
    if t < B52.cue_t[0] + 0.2:
        return CAM52_H
    return CAM52_2


# ---------------------------------------------------------------------- c53 삼 번. 제럴드 / 메뉴가 아니야! / 둘 다 돼 / 감사하면서? / 그게 추수감사절이야
B53 = beats([("e3n035", 0.0), "e3n085", "e3n086", ("laugh", 2.0, 0.7), "e3n036", "e3n037", ("big_laugh", 2.8)], t0=0.45, tail=0.4)
A53 = (-1.17, 1.62)  # (연출 검수) 허니와 몸이 겹쳐서 왼쪽으로       # 소파 왼쪽 방석 오른쪽 끝에 선 아델 (허니 옆)
A53_TURN = face_dir(0.8, -0.55)
CAM53_2 = Cam((-0.32, 0.72, 0.98), (-0.86, 1.6, 0.75), 28)
CAM53_L = CA((LT[0], LT[1], 0.42), -32, 1.2, 0.15, 34)
CAM53_W = Cam((-0.72, -0.72, 0.98), (-0.72, 1.15, 0.62), 26)


def c53_pose(S, t):
    B(S, fill=("dayfill",))
    a, h, L = S.adele, S.honey, S.larry
    T = B53.T
    l35, l85, l86, l36, l37 = T["e3n035"], T["e3n085"], T["e3n086"], T["e3n036"], T["e3n037"]
    gerald_up(S, "paint", G51[0], G51[1], face=R(-8), z=TABLE_Z)
    S.show(X(S, "p2_bowl"), (BOWL[0], BOWL[1], TABLE_Z))
    parts = ("w1", "w1b", "w2") + (("w3",) if t > l35 + 0.9 else ())
    writing = t < l35 + 1.6
    honey_sofa(S, t, parts=parts, write=1.0 if writing else 0.0, up=0.0 if writing else 0.7)
    nw = nap_world(S)
    if not writing:
        HB.look_at(h, (A53[0], A53[1], COUCH_Z + 0.45), 0.75 if t < l36 + 0.6 else 0.0)
    # 아델 (소파 방석 위에 서서 허니 쪽으로)
    S.place(a, A53[0], A53[1], A53_TURN, COUCH_Z - 0.05)
    if t < l85:
        S.expr(a, {"wide": 1.0})
        HB.look_at(a, nw, 0.8)
        flips_rest(a, 20)
    elif t < l86 + 0.2:   # 냅킨을 날개로 탕탕
        S.expr(a, {"angry": 1.0})
        bang = abs(math.sin((t - l85) * 9))
        S.adele_body(tilt=R(16) + R(8) * bang)
        HB.adele_pose_point(a, "r", (nw.x, nw.y, nw.z + 0.04 + 0.06 * bang), 1.0, look=False)
        HB.adele_flip(a, "l", 30, 10)
        HB.look_at(a, nw, 0.6)
    elif t < l36:         # 둘 다 돼 → 굳음
        S.expr(a, {"wide": 1.0})
        flips_rest(a, 25)
        S.adele_body(tilt=R(-6))
    elif t < l37:         # 감사하면서 먹겠다고?!
        S.expr(a, {"angry": 1.0})
        HB.adele_pose_flail(a, t, 1.0)
        ahop(S, hop(t, l36, 0.25, 0.06))
    else:                 # 래리 쪽으로 고개 휙 (더블테이크)
        S.expr(a, {"wide": 1.0})
        k = back(lin(t, l37 + 0.5, l37 + 0.7))
        HB.look_at(a, (LT[0], LT[1], 0.45), k)
        flips_rest(a, 40 * (1 - ease(lin(t, l37, l37 + 0.4))) + 15)
    # 래리: 친절한 문화 해설자 — 두 팔 벌려
    larry_up(S, LT[0], LT[1], LT_TURN)
    if t < l37 - 0.1:
        larry_pad(S, t, write=False, read=1.0)
    else:
        k = back(lin(t, l37, l37 + 0.25))
        larry_arms(S, l=(55 * k + 35, 0, -35 * k + 30), r=(55 * k + 30, 0, -35 * k + 25))
        notepad(S, (0.0, -0.02, 0.01), (R(70), 0, R(180)), (), parent=L.hand_l)
        L.neck.rotation_euler.z += R(-10) * k


def c53_cam(S, t):
    T = B53.T
    if t < T["e3n035"] + 1.75:   # 냅킨 인서트 ("3. 제럴드")
        m = HB.world_matrix(X(S, "napkin"))
        c = m.translation
        nrm = m.to_3x3() @ S.V((0.0, 0.0, 1.0))
        up = m.to_3x3() @ S.V((0.0, 1.0, 0.0))
        return Cam((c.x + nrm.x * 0.42 - up.x * 0.06, c.y + nrm.y * 0.42 - up.y * 0.06, c.z + nrm.z * 0.42 - up.z * 0.06),
                   (c.x, c.y, c.z), 40)
    if T["e3n037"] - 0.05 <= t < B53.cue_t[1] + 0.15:
        return CAM53_L
    if t >= B53.cue_t[1] + 0.15:
        return CAM53_W
    return CAM53_2


# ---------------------------------------------------------------------- c54 주방: 경보다! / 래리 머리 계단 / 안 울려 + 삡 / 청구 / 꿀로 / 꿀은 하나로 쳐!
B54 = beats([("e3n038", 0.0), ("e3n039", 0.12), "e3n040", ("wait", 0.3), ("laugh", 2.0, 0.65),
             "e3n087", "e3n088", ("e3n089", 0.12), ("laugh", 2.2)], t0=0.45, tail=0.4)
# 이벤트 (대사에 묶임)
T54 = B54.T
SMOKE54 = 0.05
HOP54 = T54["e3n038"] + 0.55                  # 허니가 래리 머리 위로 폴짝
JUMP54 = T54["e3n039"] + 0.35                 # 천장으로 발사
CLAMP54 = JUMP54 + 0.3
RIP54 = CLAMP54 + 0.4
CU54 = RIP54 + 0.35                           # 래리 머리 위에서 우적 (클로즈업)
BEEP54 = B54.E["e3n040"] + 0.1
LARRY54 = (2.3, 0.52)
COUNTER_Z = 0.94
A54 = (1.25, -0.35)
H54_FLOOR = (1.78, 0.32)
CAM54_K = Cam((0.55, -1.05, 1.2), (1.95, 0.25, 1.35), 24)
CAM54_UP = Cam((0.8, -0.9, 1.45), (1.7, 0.15, 2.45), 26)
CAM54_CU = Cam((1.2, -0.75, 1.85), (2.28, 0.55, 1.68), 30)
CAM54_A = CA((A54[0], A54[1], 0.42), 30, 1.1, 0.15, 32)


def c54_pose(S, t):
    B(S, window=1.0, smoke_det=False, fill=("dayfill",))
    L, h, a = S.larry, S.honey, S.adele
    ex = S.extra
    det = X(S, "smoke_det")
    T = B54.T
    if t > SMOKE54:
        ex["oven_glow"].inputs["Emission Strength"].default_value = 6.0 * ease(lin(t, SMOKE54, SMOKE54 + 0.3))
        pop = back(lin(t, SMOKE54 + 0.1, SMOKE54 + 0.3))
        S.show(X(S, "smoke"), (OVEN_POS[0] - 0.2, OVEN_POS[1], OVEN_POS[2] + 0.3 + 0.3 * lin(t, 0.2, 2.5)), (0, 0, t),
               scale=0.6 * pop + 0.6 * lin(t, 0.3, 3.0))
    if (0.3 < t < RIP54 + 0.1) and ex.get("smoke_led") is not None:
        ex["smoke_led"].inputs["Emission Strength"].default_value = 40.0 if (t * 2) % 1.0 < 0.5 else 0.0
    # 아델 (주방 앞 바닥): 경보다! 퇴거다!! — 허둥지둥, 제럴드는 옆에 세워 둠
    gerald_up(S, "paint", A54[0] - 0.3, A54[1] + 0.12, face=R(20))
    S.place(a, A54[0], A54[1], face_dir(0.5, -1.0))
    if t < T["e3n039"]:
        S.expr(a, {"shock": 1.0})
        HB.adele_pose_flail(a, t, ease(lin(t, 0.0, 0.2)), hz=6)
        ahop(S, hop(t, T["e3n038"], 0.25, 0.08) + hop(t, T["e3n038"] + 0.6, 0.25, 0.06))
    else:
        S.expr(a, {"wide": 1.0} if t < B54.E["e3n040"] else {"deadpan": 1.0})
        HB.look_at(a, (LARRY54[0], LARRY54[1], 1.6), 0.9)
        flips_rest(a, 25)
        if t > T["e3n087"]:
            HB.adele_pose_arms_crossed(a, HB.env(t, T["e3n087"], None))
    # 래리 (카운터 위): 노브 돌림 → 위를 봄 → 밟힘 → 장부
    larry_up(S, LARRY54[0], LARRY54[1], face_dir(-0.35, -1.0), COUNTER_Z)
    lsq = 1.0
    if t < 0.4:
        larry_arms(S, r=(55, 0, -25 * ease(lin(t, 0.0, 0.3))))
    elif t < HOP54 + 0.25:
        L.neck.rotation_euler.x += R(-30) * ease(lin(t, 0.4, 0.7))
        larry_arms(S, l=(20, 0, 0), r=(20, 0, 0))
    elif t < CU54:
        L.neck.rotation_euler.x += R(-20)
        k = abs(math.sin(t * 7))
        larry_arms(S, l=(80 + 20 * k, 0, -30), r=(80 + 20 * (1 - k), 0, -30))
        lsq = 1.0 - 0.15 * ease(lin(t, HOP54 + 0.25, HOP54 + 0.35)) * (t < JUMP54 + 0.1)
    else:
        lsq = 0.85
        if t < T["e3n087"] - 0.1:
            L.neck.rotation_euler.x += R(10)
            larry_arms(S, l=(30, 0, 0), r=(30, 0, 0))
        else:   # 장부를 꺼내 청구서 작성
            larry_pad(S, t, write=T["e3n087"] < t < B54.E["e3n087"])
            if t > T["e3n089"]:   # 꿀은 하나로 쳐! — 연필로 위(허니)를 가리킴
                larry_arms(S, r=(70 * back(lin(t, T["e3n089"], T["e3n089"] + 0.2)), 0, 0))
    head_top = (LARRY54[0], LARRY54[1] + 0.03, COUNTER_Z + 0.4 * lsq - 0.02)
    if lsq < 1.0:
        L.root.scale = (1.0 + (1 - lsq) * 0.45, 1.0 + (1 - lsq) * 0.45, lsq)
    # 허니
    S.expr(h, {"deadpan": 1.0})
    hturn = face_dir(-0.4, -1.0)
    DT = (SMOKE_DET_HOME[0], SMOKE_DET_HOME[1] - 0.02, SMOKE_DET_HOME[2] - 0.05)
    if t < HOP54 - 0.45:
        h.root.location = S.OFF
    elif t < HOP54:   # 걸어 들어와 웅크림
        HB.walk(S, h, (1.2, 0.6), H54_FLOOR, HOP54 - 0.45, HOP54 - 0.1, t, turn_to=hturn)
        HB.lean(h, ease(lin(t, HOP54 - 0.15, HOP54)), 25)
    elif t < JUMP54:  # 래리 머리 위로 폴짝 (두 발 착지)
        u = lin(t, HOP54, HOP54 + 0.28)
        if u < 1:
            p = vlerp((H54_FLOOR[0], H54_FLOOR[1], 0.0), head_top, ease(u))
            S.place(h, p[0], p[1], hturn, p[2] + hop(t, HOP54, 0.28, 0.35))
            HB.arm(h, "l", 120, 30, 20)
            HB.arm(h, "r", 120, 30, 20)
        else:
            S.place(h, head_top[0], head_top[1], hturn, head_top[2])
            wob = wobble(t, 4, 1, 4, HOP54 + 0.28)
            HB.arm(h, "l", 70, 60 + 20 * wob, 10)
            HB.arm(h, "r", 70, 60 - 20 * wob, 10)
            h.root.rotation_euler.y = R(8) * wob
            HB.lean(h, ease(lin(t, JUMP54 - 0.15, JUMP54)), 25)
    elif t < CU54:    # 천장으로 → 경보기를 물고 매달림 → 뜯겨 떨어짐
        if t < CLAMP54:
            u = lin(t, JUMP54, CLAMP54)
            uu = 1 - (1 - u) ** 2
            honey_hang(S, (lerp(head_top[0], DT[0], uu), lerp(head_top[1], DT[1], uu), lerp(head_top[2] + 0.5, DT[2], uu)),
                       hturn, t, up=30, kick=0.5)
            HB.arm(h, "l", 170, 20, 10)
            HB.arm(h, "r", 170, 20, 10)
        elif t < RIP54:
            honey_hang(S, DT, hturn, t, swing=R(14) * math.sin((t - CLAMP54) * 2 * math.pi * 1.6), up=40)
        else:
            u = lin(t, RIP54, CU54)
            p = vlerp(DT, (head_top[0], head_top[1], head_top[2] + 0.55), u)
            honey_hang(S, (p[0], p[1], p[2] + 0.2 * math.sin(math.pi * u)), hturn, t, swing=R(20) * u, up=40 - 30 * u)
            HB.arm(h, "l", 150, 40, 10)
            HB.arm(h, "r", 150, 40, 10)
        S.talk_override(h, 0.0)
    else:             # 래리 머리 위에 서서 경보기를 두 손으로 들고 우적
        S.place(h, head_top[0], head_top[1], face_dir(-0.55, -1.0), head_top[2])
        speaking = any(T[k] - 0.05 < t < B54.E[k] for k in ("e3n040", "e3n088"))
        if not speaking:
            S.talk_override(h, 0.35 * max(0.0, math.sin((t - CU54) * 11)))
        hic = math.sin(math.pi * lin(t, BEEP54 - 0.05, BEEP54 + 0.15)) if BEEP54 - 0.05 < t < BEEP54 + 0.15 else 0.0
        h.root.location.z += 0.035 * hic
        if t > BEEP54 and t < T["e3n087"] + 0.3:   # 자기 배를 내려다봄
            k = ease(lin(t, BEEP54 + 0.1, BEEP54 + 0.35)) * (1 - ease(lin(t, T["e3n087"], T["e3n087"] + 0.3)))
            HB.head(h, up=-25 * k)
        if t > T["e3n088"] - 0.1:   # 꿀로 줄게 — 아래(래리)를 내려다봄
            HB.head(h, up=-20)
    # 경보기
    if t < RIP54:
        S.show(det, SMOKE_DET_HOME)
        if CLAMP54 < t < RIP54:
            det.location.z -= 0.012 * abs(math.sin(t * 30))
    else:
        if t > RIP54:
            S.show(X(S, "p2_wires"), SMOKE_DET_HOME)
        if t < CU54:
            S.show(det, (0.0, -0.08, -0.02), (R(90), 0, 0), parent=h.jaw)
        elif t < B54.E["e3n040"] + 0.6:
            jp = jaw_tip(h)
            for s, dx in (("l", -0.04), ("r", 0.04)):
                HB.reach(h, s, HB._hips_local(h, (jp.x + dx, jp.y - 0.02, jp.z - 0.05)), pole=(1.0, 0.4, -0.6))
            sc = lerp(0.8, 0.35, lin(t, CU54, B54.E["e3n040"] + 0.6))
            S.show(det, (0.0, -0.05, 0.0), (R(75), R(15), 0), parent=h.jaw, scale=sc)


def c54_cam(S, t):
    T = B54.T
    if t < T["e3n039"] - 0.05:
        return CAM54_K if t < T["e3n038"] - 0.05 or t > T["e3n038"] + 0.9 else CAM54_A
    if t < JUMP54 + 0.05:
        return CAM54_K
    if t < CU54:
        return CAM54_UP
    return CAM54_CU


# ---------------------------------------------------------------------- c55 Hey! 냄새로 안다! / ……다음은 코. / 제럴드, 튀어! (썰매 → 창밖)
B55 = beats([("e3n090", 0.0), "e3n091", "e3n042"], t0=0.35, tail=1.0)
T55 = B55.T
SLAM55 = T55["e3n042"] + 0.15
SLIDE55 = SLAM55 + 0.25
LAUNCH55 = SLIDE55 + 0.5
LAND55 = LAUNCH55 + 0.35
A55 = (0.85, 0.85)
CAM55 = Cam((0.4, -1.3, 1.3), (1.55, 1.0, 1.2), 24)
CAM55_S = Cam((0.35, 0.05, 0.75), (1.15, 2.2, 0.55), 26)
CAM55_H = CAM54_CU


def c55_pose(S, t):
    B(S, window=1.0, smoke_det=False, fill=("dayfill",))
    a, h, L = S.adele, S.honey, S.larry
    T = T55
    S.show(X(S, "p2_wires"), SMOKE_DET_HOME)
    S.show(X(S, "smoke"), (2.2, -0.2, 1.25 + 0.1 * math.sin(t)), (0, 0, t * 0.3), scale=0.8)
    _E.ceiling_dust(S, t, 0.05, [(1.2, 0.6)], dur=1.6)
    # 래리 + 허니 (카운터 위, 머리 위)
    larry_up(S, LARRY54[0], LARRY54[1], face_dir(-0.35, -1.0), COUNTER_Z)
    L.root.scale = (1.07, 1.07, 0.85)
    larry_pad(S, t, write=False)
    L.neck.rotation_euler.x += R(-25) * HB.env(t, 0.05, T["e3n091"])
    head_top = (LARRY54[0], LARRY54[1] + 0.03, COUNTER_Z + 0.4 * 0.85 - 0.02)
    S.place(h, head_top[0], head_top[1], face_dir(-0.55, -1.0), head_top[2])
    S.expr(h, {"deadpan": 1.0})
    if t < T["e3n091"]:      # 천장을 올려다봄
        HB.head(h, up=35 * ease(lin(t, 0.1, 0.5)))
    else:                     # 전선 퉤 → 천장 보며 "……다음은 코."
        sp = lin(t, T["e3n091"] - 0.3, T["e3n091"] + 0.3)
        if sp < 1:
            jp = jaw_tip(h)
            S.show(X(S, "p2_spitwire"), (jp.x - 0.4 * sp, jp.y - 0.2 * sp, jp.z + 0.1 * math.sin(math.pi * sp) - 0.6 * sp * sp))
        HB.head(h, up=40, turn=-10)
        HB.arms_crossed(h, HB.env(t, T["e3n091"], None))
    # 아델: 제럴드를 안고 → 바닥에 쿵 눕히고 배 깔고 엎드려 → 창밖으로 쭉
    fwd_turn = face_dir(1.12 - A55[0], 1.82 - A55[1])
    if t < SLAM55:
        look = face_dir(0.6, -1.0)
        S.place(a, A55[0], A55[1], look)
        gerald_up(S, "paint", A55[0] - 0.15, A55[1] - 0.12, face=look, lean=R(6))
        FL(a.flip_l, (R(-20), R(-30), R(50)))
        FL(a.flip_r, (R(-20), R(30), R(-50)))
        S.expr(a, {"wide": 1.0} if t < T["e3n042"] else {"angry": 1.0})
        HB.look_at(a, (2.0, 0.4, 2.9), HB.env(t, 0.05, T["e3n042"] - 0.2))
        if t > T["e3n042"] - 0.1:
            S.place(a, A55[0], A55[1], lerp(look, fwd_turn, ease(lin(t, T["e3n042"] - 0.1, SLAM55))))
        return
    if t < SLIDE55:
        k = ease(lin(t, SLAM55, SLIDE55))
        fx, fy = fwd_of(fwd_turn)
        S.show(X(S, "gerald_paint"), (A55[0] + 0.3 * fx, A55[1] + 0.3 * fy, 0.0), (0, 0, fwd_turn + R(90)))
        S.place(a, A55[0], A55[1], fwd_turn)
        S.adele_body(tilt=R(90) * k * k, lift=0.32 * k + hop(t, SLAM55, 0.25, 0.12))
        FL(a.flip_l, (0, R(-60) * k, 0))
        FL(a.flip_r, (0, R(60) * k, 0))
        S.expr(a, {"angry": 1.0})
        return
    if t < LAUNCH55:
        u = lin(t, SLIDE55, LAUNCH55) ** 1.6
        feet = vlerp(A55, (1.12, 1.82), u)
        z, heading = 0.0, fwd_turn
    elif t < LAND55:
        u = lin(t, LAUNCH55, LAND55)
        feet = vlerp((1.12, 1.82), (1.18, 2.9), u)
        z = lerp(0.0, 0.13, u) + 1.05 * math.sin(math.pi * u) * (1 - 0.25 * u)
        heading = fwd_turn
    else:
        u = lin(t, LAND55, B55.dur)
        feet = vlerp((1.18, 2.9), (1.2, 3.4), u)
        z, heading = 0.13, fwd_turn
    S.place(a, feet[0], feet[1], heading, z)
    S.adele_body(tilt=R(90), lift=0.32)
    fx, fy = fwd_of(heading)
    S.show(X(S, "gerald_paint"), (feet[0] + 0.3 * fx, feet[1] + 0.3 * fy, z), (0, 0, heading + R(90)))
    FL(a.flip_l, (0, R(-70), 0))
    FL(a.flip_r, (0, R(70), 0))
    a.head.rotation_euler = (R(-50), 0, 0)
    S.expr(a, {"angry": 0.7, "wide": 0.3})


def c55_cam(S, t):
    T = T55
    c = CAM55
    if T["e3n091"] - 0.05 <= t < T["e3n042"] - 0.05:
        c = CAM55_H
    elif t >= T["e3n042"] - 0.05:
        c = CAM55_S
    return shake(c, t, 0.0, 0.6, 0.015)


# ---------------------------------------------------------------------- c56 외경(해 질 녘): 비상계단을 '오르막'으로 올라가는 썰매 + 내레이터
B56 = beats([("e3n043", 0.0), ("e3n044", 0.15), ("laugh", 2.2)], t0=0.1, tail=0.4)
T56 = B56.T
STAIR0 = (1.25, 3.53, 0.14)      # 계단 아래
STAIR1 = (-0.28, 3.53, 3.16)     # 계단 위 (윗층 발판)
OUT56 = 0.55                      # 창에서 발판으로 나옴
TURN56 = 0.95
CLIMB0, CLIMB1 = 1.05, T56["e3n044"] + 0.5
CAM56 = Cam((0.9, 9.2, 1.0), (0.55, 3.0, 1.75), 32)
CAM56_B = Cam((0.8, 9.0, 1.4), (0.35, 3.0, 2.3), 32)


def _sled(S, x, y, z, heading, pitch, t):
    """아델이 배를 깔고 제럴드 위에 엎드린 썰매. pitch + = 머리 쪽이 위로."""
    from mathutils import Matrix
    a = S.adele
    S.place(a, x, y, heading, z)
    m = Matrix.Rotation(heading, 3, "Z") @ Matrix.Rotation(-pitch, 3, "X")
    a.root.rotation_euler = m.to_euler("XYZ")
    S.adele_body(tilt=R(90), lift=0.32)
    S.show(X(S, "gerald_paint"), (0.0, -0.3, 0.0), (0, 0, R(90)), parent=a.root)
    FL(a.flip_l, (0, R(-70) + R(25) * math.sin(t * 14), 0))
    FL(a.flip_r, (0, R(70) - R(25) * math.sin(t * 14), 0))
    a.head.rotation_euler = (R(-50), 0, 0)


def c56_pose(S, t):
    B(S, window=1.0, smoke_det=False, ext=("dusk", "dusk_fill"))
    a = S.adele
    S.expr(a, {"angry": 0.7, "wide": 0.3})
    up_turn = face_dir(-1.0, 0.0)
    slope = math.atan2(STAIR1[2] - STAIR0[2], abs(STAIR1[0] - STAIR0[0]))
    if t < OUT56:     # 창에서 발판으로 쭉
        u = ease(lin(t, 0.0, OUT56))
        _sled(S, 1.18, lerp(2.95, 3.45, u), 0.14, face_dir(0.0, 1.0), 0.0, t)
    elif t < CLIMB0:  # 방향 전환 (계단 쪽, 위로)
        u = ease(lin(t, OUT56, TURN56))
        _sled(S, lerp(1.18, STAIR0[0] + 0.25, u), lerp(3.45, STAIR0[1], u), 0.14, lerp(face_dir(0.0, 1.0), up_turn, u), 0.0, t)
    else:             # 오르막을 버둥대며 올라감 (전진 - 미끄럼 - 전진)
        u = lin(t, CLIMB0, CLIMB1)
        prog = u - 0.03 * math.sin(u * 40) * (1 - u)
        prog = max(0.0, prog)
        p = vlerp(STAIR0, STAIR1, prog)
        pitch = slope * ease(lin(t, CLIMB0, CLIMB0 + 0.25))
        _sled(S, p[0] + 0.25 * (1 - ease(lin(t, CLIMB0, CLIMB0 + 0.2))), p[1], p[2] + 0.04, up_turn, pitch, t)
        if t > T56["e3n044"] + 0.5:
            a.root.location = S.OFF


def c56_cam(S, t):
    """썰매를 따라가는 미디엄 (계단 바깥 허공에서). 마지막 대사부터는 멈추고 아델이 프레임 위로 빠져나감."""
    tt = min(t, T56["e3n044"] + 0.1)
    if tt < CLIMB0:
        p = (1.2, 3.3, 0.14)
    else:
        p = vlerp(STAIR0, STAIR1, lin(tt, CLIMB0, CLIMB1))
    tgt = (lerp(1.0, p[0], 0.7), 3.45, p[2] + 0.45)
    return Cam((tgt[0] + 0.45, 5.5, tgt[2] - 0.1), tgt, 30)


# ====================================================================== 옥상 (밤)
def RO(x, y, z=0.0):
    return (x + ROOF_OFF[0], y + ROOF_OFF[1], z + ROOF_OFF[2])


GR = (0.42, 1.72)
AR = (0.72, 1.78)
LR = (1.32, 1.5)
GLY = (0.40, 1.64)
CAM57_TANK = Cam(RO(1.35, 0.55, 0.42), RO(-0.9, 3.4, 1.5), 24)   # 아델·제럴드 + 뒤에 물탱크
CAM_R_WIDE = Cam(RO(0.35, -1.3, 0.95), RO(-0.8, 3.5, 1.75), 22)
CAM_R_HUDDLE = Cam(RO(0.62, 0.55, 0.5), RO(0.57, 1.75, 0.36), 34, 3.2, RO(0.57, 1.75, 0.38))
CAM_R_TWO = Cam(RO(0.95, 0.3, 0.6), RO(0.92, 1.68, 0.42), 26)
CAM_R_ADELE = Cam(RO(0.6, 0.85, 0.6), RO(0.72, 1.8, 0.52), 36, 2.8, RO(0.72, 1.78, 0.55))
CAM_R_LARRY = Cam(RO(1.18, 0.65, 0.46), RO(1.32, 1.5, 0.4), 38, 2.8, RO(1.32, 1.5, 0.4))


def huddle(S, t, sleepy=1.0):
    a = S.adele
    gerald_up(S, "paint", *RO(*GR)[:2], face=R(14), lean=R(3) * math.sin(t * 1.3))
    S.place(a, *RO(GR[0] + 0.26, GR[1] + 0.04)[:2], face_dir(-0.2, -1.0))
    a.root.rotation_euler.y = R(-8)
    FL(a.flip_l, (R(-20), R(-30), R(55)))
    FL(a.flip_r, (0, R(15), 0))
    S.expr(a, {"sleepy": 0.8 * sleepy, "smug": 0.2})
    a.head.rotation_euler = (R(-6), 0, R(26))


# ---------------------------------------------------------------------- c57 계속 추워 줘 / 청혼 / 식장은 오븐으로 잡아 (O.S.)
B57 = beats([("e3n045", 0.0), "e3n092", "e3n093", ("laugh", 2.0)], t0=0.6, tail=0.4)
T57 = B57.T


def c57_pose(S, t):
    B(S, where="roof")
    a = S.adele
    T = T57
    huddle(S, t)
    if T["e3n045"] + 1.3 < t < T["e3n092"]:   # ……아니, 계속 추워 줘 — 황홀한 부르르
        S.adele_body(roll=R(3) * math.sin(t * 45))
    if T["e3n092"] <= t < T["e3n093"]:        # 청혼 — 제럴드 배 쓰다듬기
        FL(a.flip_l, (R(-35), R(-30) + R(12) * math.sin(t * 5), R(65)))
        a.head.rotation_euler = (R(-12), 0, R(40))
        S.expr(a, {"sleepy": 0.4, "wide": 0.3, "smug": 0.3})
    if t >= T["e3n093"] + 0.2:                # 어디서 웅웅 — 눈 번쩍, 두리번
        S.expr(a, {"wide": 1.0})
        k = ease(lin(t, T["e3n093"] + 0.2, T["e3n093"] + 0.5))
        a.head.rotation_euler = (R(-15) * k, 0, lerp(R(26), R(-40) + R(50) * math.sin((t - T["e3n093"]) * 3), k))
    S.show(X(S, "frost_puff"), RO(GR[0] - 0.05, GR[1] - 0.14, 0.5 + 0.15 * ((t * 0.4) % 1)), scale=0.3)


def c57_cam(S, t):
    T = T57
    if t < T["e3n045"] + 0.9:
        return CAM57_TANK
    if t < T["e3n093"] - 0.05:
        return CAM_R_HUDDLE
    return CAM57_TANK


# ---------------------------------------------------------------------- c58 래리 장부 ③
B58 = beats([("e3n046", 0.0), "e3n047", "e3n048", "e3n094", "e3n095", "e3n096", ("laugh", 2.0)], t0=0.45, tail=0.4)
T58 = B58.T
L_IN = (2.25, 1.25)


def c58_pose(S, t):
    B(S, where="roof")
    a, L = S.adele, S.larry
    T = T58
    gerald_up(S, "paint", *RO(*GR)[:2], face=R(14))
    pan, bst = X(S, "roast_pan"), X(S, "baster")
    l_turn = face_dir(-1.0, -0.35)
    if not HB.larry_walk_upright(S, L, RO(*L_IN)[:2], RO(*LR)[:2], 0.0, 0.8, t, rate=2.6, turn_to=l_turn):
        HB.larry_upright(S, L, *RO(*LR)[:2], l_turn if t > 0.8 else face_dir(-1.0, 0.3))
    if t < T["e3n048"]:   # 팬을 쟁반처럼 들고 흔듦
        wave = math.sin(t * 9) * (t < T["e3n047"])
        larry_arms(S, l=(60 + 12 * wave, 0, -10), r=(45, 0, -10))
        S.show(pan, (0.0, -0.05, -0.02), (R(-90), 0, 0), parent=L.hand_l)
        S.show(bst, (0.0, 0.0, 0.0), (R(-90), 0, 0), parent=L.hand_r)
        S.L.larry_grab(L, "l", 1.0)
        S.L.larry_grab(L, "r", 1.0)
    else:
        S.show(pan, RO(LR[0] + 0.15, LR[1] - 0.28, 0.0), (0, 0, R(30)))
        S.show(bst, RO(LR[0] + 0.3, LR[1] - 0.2, 0.02), (R(90), 0, R(70)))
        if t < T["e3n094"]:   # 어깨 으쓱
            sh = back(lin(t, T["e3n048"], T["e3n048"] + 0.25))
            larry_arms(S, l=(40 + 30 * sh, 0, -40 * sh), r=(40 + 30 * sh, 0, -40 * sh))
            L.neck.rotation_euler.z += R(-10) * sh
        else:                  # 장부 — '목-?'에 동그라미
            larry_pad(S, t, write=T["e3n094"] < t < T["e3n094"] + 1.0, parts=("circle", "sarko") if t > T["e3n094"] + 0.9 else ())
    # 아델
    at_l = face_dir(0.9, -0.5)
    S.place(a, *RO(*AR)[:2], face_dir(-0.25, -1.0) if t < 0.5 else at_l)
    if t < T["e3n047"]:
        S.expr(a, {"wide": 1.0})
        FL(a.flip_l, (R(-20), R(-30), R(55)))
        HB.look_at(a, (L.root.location.x, L.root.location.y, 0.45), ease(lin(t, 0.2, 0.5)))
    elif t < T["e3n048"]:   # 새가! 새를?!
        S.expr(a, {"shock": 1.0})
        HB.adele_pose_flail(a, t, 1.0)
        ahop(S, hop(t, T["e3n047"], 0.25, 0.08))
    elif t < T["e3n095"]:
        S.expr(a, {"wide": 0.6, "angry": 0.4})
        HB.adele_pose_hands_on_hips(a, HB.env(t, T["e3n048"] + 0.3, None))
    elif t < T["e3n096"]:   # 그 사람 웃지도 않잖아!
        S.expr(a, {"angry": 1.0})
        HB.adele_pose_point(a, "r", (L.root.location.x, L.root.location.y, 0.4), back(lin(t, T["e3n095"], T["e3n095"] + 0.2)), look=False)
        S.adele_body(tilt=R(-10))
    else:                   # 씹는 건 해 → 굳음
        S.expr(a, {"deadpan": 1.0})
        flips_rest(a, 10)


def c58_cam(S, t):
    T = T58
    if t < T["e3n046"] + 0.9:
        return CAM_R_TWO
    if T["e3n047"] - 0.05 <= t < T["e3n048"] - 0.05 or T["e3n095"] - 0.05 <= t < T["e3n096"] - 0.05:
        return CAM_R_ADELE
    if T["e3n094"] - 0.05 <= t < T["e3n095"] - 0.05 or T["e3n096"] - 0.05 <= t < B58.cue_t[0] + 0.3:
        return CAM_R_LARRY
    return CAM_R_TWO


# ---------------------------------------------------------------------- c59 물탱크: 계단 있잖아! / 계단은 느려 / 식수야! / 간 됐어
B59 = beats([("e3n049", 0.0), ("e3n050", 0.35), ("laugh", 2.0, 0.65), "e3n051", "e3n052", ("big_laugh", 2.8)], t0=0.5, tail=0.4)
T59 = B59.T
POP59, OUT59, SLD59, FALL59, SPLAT59 = 0.05, 0.18, 0.4, 0.68, 1.1
CUT59 = B59.E["e3n050"] + 0.2   # (연출) "계단은 느려" 는 철퍽 샷에서 허니가 말함 → 투샷은 웃음 위로
CAM59_TANK = Cam(RO(-1.0, -1.3, 3.9), RO(-2.6, 3.4, 4.75), 46)
CAM59_TANK2 = Cam(RO(-0.5, 0.2, 0.7), RO(-2.2, 3.4, 2.5), 22)
CAM59_TWO = Cam(RO(0.4, 0.15, 0.62), RO(0.4, 1.65, 0.42), 24)
H59_MARK = (-0.02, 1.45)
SLOPE59 = math.atan2(1.02, 1.42)


def cone_z(S, y):
    ty = S.extra["roof"]["tank"].matrix_world.translation.y
    r = abs(ty - y)
    return 4.78 + max(0.0, (1.42 - r)) / 1.42 * 1.02


def c59_pose(S, t):
    B(S, where="roof")
    a, h, L = S.adele, S.honey, S.larry
    T = T59
    an = S.extra["roof"]["anchors"]
    hatch, drop = an["tank_hatch"], an["tank_drop"]
    lid, home = S.extra["roof"]["tank_lid"], S.extra["tank_lid_home"]
    jolt = R(-12) * math.sin(math.pi * lin(t, 0.0, 0.1)) if t < POP59 else R(-115) * back(lin(t, POP59, POP59 + 0.18), 1.5)
    lid.rotation_euler = (home[0] + jolt, home[1], home[2])
    gerald_up(S, "paint", *RO(*GR)[:2], face=R(14))
    HB.larry_upright(S, L, *RO(*LR)[:2], face_dir(-1.0, -0.35))
    larry_pad(S, t, read=0.5, parts=("circle", "sarko"))
    S.expr(h, {"deadpan": 1.0})
    if t > SPLAT59 - 0.05:
        g = ease(lin(t, SPLAT59 - 0.05, SPLAT59 + 0.6))
        S.show(X(S, "p2_puddle"), (drop[0], drop[1], 0.004), scale=(0.15 + 0.2 * g, 0.8 * (0.15 + 0.2 * g), 0.012))
    if POP59 < t:   # 쏟아지는 물 (해치 → 원뿔 → 바닥), 계속 콸콸
        for i in range(24):
            ph = ((t - POP59) * 1.3 + i / 24.0) % 1.0
            if t - POP59 < ph * 0.9:
                continue
            p0 = (hatch[0] + 0.05 * math.sin(i), hatch[1] - 0.45, hatch[2] - 0.33)
            if ph < 0.35:
                p = vlerp((hatch[0], hatch[1], hatch[2]), p0, ph / 0.35)
            else:
                u = (ph - 0.35) / 0.65
                p = (lerp(p0[0], drop[0] + 0.15 * math.sin(i * 3), u), lerp(p0[1], drop[1] + 0.3, u) - 0.3 * u, p0[2] - p0[2] * u * u)
            S.show(X(S, f"p2_drop{i}"), p)
    to_cam = face_dir(0.15, -1.0)
    y0 = hatch[1] - 0.68
    if t < OUT59:
        h.root.location = S.OFF
    elif t < SLD59:
        u = back(lin(t, OUT59, SLD59), 1.2)
        S.place(h, hatch[0], hatch[1] - 0.05, to_cam, hatch[2] - 0.62 + 0.5 * u)
        HB.arm(h, "l", 75, 45, 20)
        HB.arm(h, "r", 75, 45, 20)
    elif t < FALL59:
        u = ease(lin(t, SLD59, FALL59))
        y = lerp(hatch[1] - 0.15, y0, u)
        HB.sit_at(S, h, hatch[0] + 0.03 * u, y, cone_z(S, y) - 0.02, to_cam)
        h.root.rotation_euler.x = SLOPE59
        HB.arms_crossed(h, ease(lin(t, SLD59, SLD59 + 0.15)))
    elif t < SPLAT59:
        u = lin(t, FALL59, SPLAT59)
        HB.sit_at(S, h, lerp(hatch[0] + 0.03, drop[0], u), lerp(y0, drop[1], u), lerp(cone_z(S, y0) - 0.02, 0.0, u * u), to_cam)
        h.root.rotation_euler.x = SLOPE59 * (1 - u)
        HB.arms_crossed(h)
    elif t < CUT59:   # 철퍽 → 일어남
        sq = 1 - 0.3 * math.sin(math.pi * lin(t, SPLAT59, SPLAT59 + 0.2)) if t < SPLAT59 + 0.2 else 1.0
        up = ease(lin(t, SPLAT59 + 0.2, SPLAT59 + 0.45))
        HB.sit_at(S, h, drop[0], drop[1], 0.0, to_cam, amt=1.0 - up, hop_h=0.0)
        h.root.scale = (1 / sq ** 0.5, 1 / sq ** 0.5, sq)
        HB.arms_crossed(h, 1.0 - up)
    else:             # 투샷: 젖은 채 걸어 들어와 섬 → 털기
        HB.walk(S, h, RO(-0.9, 1.75)[:2], RO(*H59_MARK)[:2], CUT59, CUT59 + 0.9, t, turn_to=face_dir(0.9, -0.8))
        if t > CUT59 + 0.9:
            HB.look_at(h, RO(AR[0], AR[1], 0.45), 0.6)
        if T["e3n052"] - 0.2 < t < T["e3n052"] + 0.9:   # 간 됐어 — 개처럼 털기
            sh = math.sin((t - T["e3n052"]) * 40) * HB.env(t, T["e3n052"] - 0.2, T["e3n052"] + 0.9, 0.1, 0.3)
            h.hips.rotation_euler.z += R(22) * sh
            h.neck.rotation_euler.z += R(-28) * sh
    if t > SPLAT59:
        honey_wet_drips(S, (h.root.location.x, h.root.location.y, 0.32), t, SPLAT59, n=8, spread=0.22)
    # 아델
    S.place(a, *RO(*AR)[:2], face_dir(-0.45, -1.0))
    if t < CUT59:
        S.expr(a, {"angry": 1.0})
        fe = an["fire_escape_top"]
        HB.adele_pose_point(a, "r", (fe[0], fe[1], 0.9), back(lin(t, T["e3n049"], T["e3n049"] + 0.2)), look=False)
        HB.look_at(a, hatch, 0.7)
        ahop(S, hop(t, T["e3n049"], 0.25, 0.06))
    else:
        S.expr(a, {"deadpan": 0.8} if t < T["e3n051"] else {"wide": 1.0})
        HB.adele_pose_hands_on_hips(a, HB.env(t, CUT59, None))
        HB.look_at(a, (h.root.location.x, h.root.location.y, 0.5), 0.8)


def c59_cam(S, t):
    if t < CUT59:   # 해치 쪽에서 → 떨어지는 허니를 따라 바닥(철퍽)으로 틸트 다운
        an = S.extra["roof"]["anchors"]
        hx, hy, hz = an["tank_hatch"]
        dx, dy, _ = an["tank_drop"]
        ca = Cam(RO(-0.6, 0.3, 1.7), (hx, hy, hz - 0.2), 28)
        cb = Cam(RO(-0.6, 0.3, 0.8), (dx, dy, 0.45), 26)
        if t > SPLAT59 + 0.25:   # (연출 검수) 철퍽 뒤 "계단은 느려" — 허니 미디엄으로 푸시인
            hx_, hy_ = S.honey.root.location.x, S.honey.root.location.y
            cc = Cam((hx_ + 0.3, hy_ - 1.05, 0.62), (hx_, hy_, 0.4), 30)
            return cam_blend(cb, cc, ease(lin(t, SPLAT59 + 0.25, SPLAT59 + 0.6)))
        return cam_blend(ca, cb, ease(lin(t, FALL59 - 0.05, SPLAT59 + 0.1)))
    if T59["e3n051"] - 0.05 <= t < T59["e3n052"] - 0.05:   # 래리 "건물 식수야!" 싱글
        return CAM_R_LARRY
    return CAM59_TWO


# ---------------------------------------------------------------------- c60 한 입 / 제럴드!!! / 돌 퉤 / 그거 내 돌이야? / 두부야 / 비건이었어?!
B60 = beats([("e3n053", 0.0), ("ooh", 1.3, 0.75), "e3n054", "e3n055", ("laugh", 2.0, 0.6), "e3n097"], t0=0.75, tail=0.15)
T60 = B60.T
BITE60 = 0.35
CRUNCH60 = B60.cue_t[0] + 0.25
SPIT60 = T60["e3n054"] - 0.35
HONEY60 = RO(0.2, 1.5)
H60_TURN = face_dir(1.0, -0.75)
CAM60_CU = Cam(RO(0.62, 0.72, 0.62), RO(0.22, 1.5, 0.45), 32)
CAM60_TWO = Cam(RO(0.46, 0.45, 0.6), RO(0.46, 1.65, 0.42), 26)


def honey_hold_gerald(S, state, t, lift=0.0, bite_dip=0.0):
    h = S.honey
    turn = h.root.rotation_euler.z
    fx, fy = fwd_of(turn)
    rx, ry = -fy, fx
    p = h.root.location
    d = 0.2 - 0.03 * lift
    c = (p.x + fx * d, p.y + fy * d, 0.24 + 0.08 * lift)
    gerald(S, state, c, rot=(0, R(-12) * lift, turn + R(90)))
    for s, sg in (("l", -1), ("r", 1)):
        paw_to(h, s, (c[0] + sg * 0.17 * rx, c[1] + sg * 0.17 * ry, c[2] + 0.1), pole=(1.0, 0.4, -0.3))
    HB.head(h, up=-8 - bite_dip)


def c60_pose(S, t):
    B(S, where="roof")
    a, h, L = S.adele, S.honey, S.larry
    T = T60
    S.place(a, *RO(*AR)[:2], face_dir(-0.25, -1.0))
    HB.larry_upright(S, L, *RO(*LR)[:2], face_dir(-1.0, -0.35))
    larry_pad(S, t, read=0.5, parts=("circle", "sarko"))
    S.place(h, HONEY60[0], HONEY60[1], H60_TURN)
    S.expr(h, {"deadpan": 1.0})
    state = "paint" if t < BITE60 else "bite"
    speaking = any(T[k] - 0.05 < t < B60.E[k] for k in ("e3n055",))
    if t < BITE60:
        k = ease(lin(t, 0.0, BITE60))
        honey_hold_gerald(S, state, t, lift=k, bite_dip=14 * k)
        S.talk_override(h, 1.0 * k)
    elif t < BITE60 + 0.3:
        k = back(lin(t, BITE60, BITE60 + 0.2))
        honey_hold_gerald(S, state, t, lift=1.0 - 0.3 * k, bite_dip=14 - 30 * k)
        S.talk_override(h, 0.15)
    else:
        lift = 0.7 * (1 - ease(lin(t, SPIT60 + 0.4, SPIT60 + 0.8)))
        chew = max(0.0, math.sin((t - BITE60) * 10))
        if not speaking and not (CRUNCH60 < t < SPIT60 + 0.25):
            S.talk_override(h, 0.3 * chew)
        dip = 0.0
        if CRUNCH60 < t < SPIT60:
            S.talk_override(h, 0.0)
            dip = 4 * math.sin(t * 50)
        honey_hold_gerald(S, state, t, lift=lift, bite_dip=dip)
        if SPIT60 < t < SPIT60 + 0.25:
            k = math.sin(math.pi * lin(t, SPIT60, SPIT60 + 0.25))
            HB.head(h, up=15 * k, turn=25 * k)
            S.talk_override(h, 0.7 * k)
        if t > SPIT60 + 0.4:
            HB.look_at(h, RO(AR[0], AR[1], 0.5), ease(lin(t, SPIT60 + 0.4, SPIT60 + 0.7)) * (0.5 if speaking else 0.85))
    peb = X(S, "pebbles_0")
    if t > SPIT60:
        u = lin(t, SPIT60, SPIT60 + 0.45)
        p0 = (HONEY60[0] + 0.25, HONEY60[1] - 0.1, 0.48)
        p1 = RO(AR[0] - 0.1, AR[1] - 0.25)
        z = max(0.0, lerp(p0[2], 0.0, u) + 0.3 * math.sin(math.pi * u)) + 0.04 * abs(wobble(t, 5, 1, 8, SPIT60 + 0.45))
        S.show(peb, (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u), z), (t * 8 * (1 - lin(t, SPIT60 + 0.45, SPIT60 + 0.9)), 0, 0))
    # 아델
    if t < T["e3n053"] - 0.15:
        S.expr(a, {"wide": 0.6})
        HB.look_at(a, HONEY60, 0.6)
    elif t < SPIT60 + 0.5:   # 제럴드!!! — 두 날개 번쩍
        S.expr(a, {"shock": 1.0})
        k = back(lin(t, T["e3n053"] - 0.15, T["e3n053"] + 0.05))
        HB.adele_flip(a, "l", 20 + 120 * k, 15)
        HB.adele_flip(a, "r", 20 + 120 * k, 15)
        a.head.rotation_euler = (R(-20) * k, 0, 0)
        ahop(S, hop(t, T["e3n053"] - 0.15, 0.3, 0.1)); S.adele_body(tilt=R(-12) * k)
    elif t < T["e3n097"]:    # 돌을 내려다봄 → 그거 내 돌이야? → 두부?
        look = ease(lin(t, SPIT60 + 0.5, SPIT60 + 0.75))
        S.place(a, *RO(*AR)[:2], lerp(face_dir(-0.25, -1.0), face_dir(-0.2, -0.6), look))
        a.head.rotation_euler = (R(30) * look, 0, R(4) * math.sin(t * 35) * (T["e3n054"] < t < B60.E["e3n054"]))
        flips_rest(a, 15)
        S.expr(a, {"wide": 1.0})
        if t > T["e3n055"]:
            k = ease(lin(t, T["e3n055"], T["e3n055"] + 0.3))
            a.head.rotation_euler = (R(30) * (1 - k), 0, 0)
            HB.look_at(a, (HONEY60[0], HONEY60[1], 0.5), k)
    else:                    # 비건이었어?! (충격) → 그래서 착했구나 (감동, 날개 가슴에)
        S.place(a, *RO(*AR)[:2], face_dir(-0.5, -1.0))
        mid = T["e3n097"] + 1.25
        if t < mid:
            S.expr(a, {"shock": 1.0})
            HB.adele_pose_flail(a, t, 1.0)
            ahop(S, hop(t, T["e3n097"], 0.25, 0.07))
        else:
            k = ease(lin(t, mid, mid + 0.3))
            FL(a.flip_l, (R(-30) * k, R(-20), R(40) * k))
            FL(a.flip_r, (R(-30) * k, R(20), R(-40) * k))
            S.expr(a, {"sleepy": 0.5, "wide": 0.5})
            a.head.rotation_euler = (R(-10), R(10), 0)
            a._force_blink = 0.3


def c60_cam(S, t):
    T = T60
    if t < T["e3n053"] - 0.1:
        return CAM60_CU
    if T["e3n097"] - 0.05 <= t:
        return CAM_R_ADELE
    return CAM60_TWO


# ---------------------------------------------------------------------- c61 라벨 / 브루클린 (BIG) / 환불해야 돼 / 환불은 느려 (BIG)
B61 = beats([("e3n056", 0.0), ("big_laugh", 2.8, 0.75), "e3n057", "e3n058", ("big_laugh", 2.8)], t0=0.15, tail=0.4)
T61 = B61.T
INS61 = T61["e3n056"] + 0.95
BAG61 = (LR[0] + 0.22, LR[1] - 0.05)
CAM61_INS = Cam(RO(1.36, 0.85, 0.36), RO(1.36, 1.25, 0.33), 38)
CAM61_3 = Cam(RO(0.85, 0.0, 0.75), RO(0.8, 1.6, 0.42), 24)
CAM61_GR = Cam(RO(0.72, 0.15, 0.72), RO(0.72, 1.6, 0.42), 25)


def c61_pose(S, t):
    B(S, where="roof")
    a, L, h = S.adele, S.larry, S.honey
    T = T61
    S.place(a, *RO(*AR)[:2], face_dir(-0.25, -1.0))
    S.place(h, HONEY60[0], HONEY60[1], H60_TURN)
    S.expr(h, {"deadpan": 1.0})
    if not (T["e3n058"] - 0.05 < t < B61.E["e3n058"]):
        S.talk_override(h, 0.3 * max(0.0, math.sin(t * 10)))
    honey_hold_gerald(S, "bite", t, lift=0.15)
    HB.look_at(h, RO(LR[0], LR[1], 0.45), 0.6)
    HB.larry_upright(S, L, *RO(*LR)[:2], face_dir(-0.15, -1.0))
    bag = X(S, "bag")
    S.show(bag, RO(BAG61[0], BAG61[1] + 0.05, 0.0), (0, 0, R(180)))
    if t < INS61:   # 라벨 인서트 (래리 두 손)
        S.show(X(S, "bag_label"), RO(1.36, 1.25, 0.33), (R(-6), 0, R(180)))
        larry_arms(S, l=(55, 0, 15), r=(55, 0, 15))
        S.L.larry_grab(L, "l", 0.6)
        S.L.larry_grab(L, "r", 0.6)
    elif t < T["e3n057"]:   # ……여기 브루클린이잖아 — 체념한 어깨 으쓱
        sh = back(lin(t, INS61, INS61 + 0.25))
        larry_arms(S, l=(40 + 30 * sh, 0, -40 * sh), r=(40 + 30 * sh, 0, -40 * sh))
        L.neck.rotation_euler.z += R(-12) * sh
        L.neck.rotation_euler.x += R(-8) * sh
    else:                   # 비둘기 선불 환불해야 돼! — 첫 진짜 패닉 (두 손 머리)
        k = back(lin(t, T["e3n057"], T["e3n057"] + 0.2))
        jit = math.sin(t * 30) * 8
        larry_arms(S, l=(150 * k + jit, 0, -20), r=(150 * k - jit, 0, -20))
        L.root.location.z += hop(t, T["e3n057"], 0.25, 0.05)
        S.L.larry_grab(L, "l", 1.0)
        S.L.larry_grab(L, "r", 1.0)
    # 아델
    if t < INS61:
        S.expr(a, {"wide": 0.6})
        HB.look_at(a, RO(LR[0], LR[1], 0.45), 0.8)
    elif t < T["e3n058"]:
        S.expr(a, {"deadpan": 0.6, "wide": 0.4})
        HB.look_at(a, RO(LR[0], LR[1], 0.45), 0.8)
        HB.adele_pose_arms_crossed(a, HB.env(t, INS61 + 0.3, None))
    else:
        S.expr(a, {"deadpan": 1.0})
        HB.adele_pose_arms_crossed(a, 1.0)
        HB.look_at(a, (HONEY60[0], HONEY60[1], 0.5), ease(lin(t, T["e3n058"], T["e3n058"] + 0.3)))


def c61_cam(S, t):
    T = T61
    if t < INS61:
        return CAM61_INS
    if t < T["e3n057"] - 0.05:
        return CAM_R_LARRY
    if t < T["e3n058"] - 0.05:
        return CAM61_3
    return CAM60_TWO


# ---------------------------------------------------------------------- c62 외경 범퍼(밤): 위층 창에서 물 폭포 + 사르코
B62 = beats([("e3n059", 0.0)], t0=0.45, tail=0.2)
CAM62 = Cam((2.4, 10.5, -1.6), (1.0, 2.8, 2.9), 30)
CAM62_B = Cam((2.2, 10.2, -1.2), (1.0, 2.8, 3.4), 32)


def c62_pose(S, t):
    B(S, window=0.0, smoke_det=False, ext=("lamp", "moon", "win"))
    cx, z0, z1 = S.extra["p2_sarko_win"]
    y = 2.82
    S.show(X(S, "p2_waterfall"), (cx, y, z0 + 0.02), scale=(1.0, 1.0, 1.0 + 0.03 * math.sin(t * 9)))
    for i in range(24, 40):   # 튀는 물보라 (줄기를 따라 떨어짐)
        ph = ((t * 0.9) + (i - 24) / 16.0) % 1.0
        tt = ph * 1.35
        vx = 0.3 * math.sin(i * 1.7)
        S.show(X(S, f"p2_spray{i}"), (cx + vx * tt, y + 0.05 + 0.6 * tt, z0 - 4.9 * tt * tt), scale=1.0 + 0.8 * ph)


def c62_cam(S, t):
    return cam_blend(CAM62, CAM62_B, ease(lin(t, 0.0, B62.dur)))


# ====================================================================== 결말: 거실 (밤)
HONEY_D = MK["honey_couch"]           # 허니: 소파 오른쪽 방석 (1막과 같은 자리)
ADELE_D = (-1.12, 1.58)                # 아델: 왼쪽 방석
LARRY_D = MK["larry_table"]            # 래리: 테이블 오른쪽 앞 (상차림 호스트)
H_SEAT_Z, A_SEAT_Z = COUCH_Z - 0.03, 0.41
HD_TURN = MK["honey_couch_turn"]
AD_TURN = face_dir(0.3, -1.0)
LD_TURN = face_dir(-0.75, -0.6)
NAP_MID = (-0.96, 1.5, 0.505)   # (연출 검수) 허니 발이 글씨를 덮어서 아델 쪽으로
CAM_D = Cam((-0.6, -0.8, 0.95), (-0.62, 1.15, 0.6), 26)
CAM_D_ADELE = Cam((-0.85, 0.45, 0.8), (-1.12, 1.58, 0.78), 36, 2.8, (-1.1, 1.55, 0.8))
CAM_D_HONEY = Cam((-0.28, 0.55, 0.92), (-0.62, 1.6, 0.8), 36, 2.8, (-0.62, 1.58, 0.85))
CAM_D_LARRY = CA((LARRY_D[0], LARRY_D[1], 0.42), -38, 1.1, 0.15, 34)
CAM_D_CEIL = Cam((-0.75, -0.95, 1.2), (-0.8, 1.1, 1.0), 24)


def dinner_cast(S, t, window=0.0, fill=("nightfill",), adele_seated=True, larry=True):
    B(S, window=window, smoke_det=False, fill=fill)
    a, L, h = S.adele, S.larry, S.honey
    S.show(X(S, "p2_wires"), SMOKE_DET_HOME)
    if larry:
        larry_up(S, LARRY_D[0], LARRY_D[1], LD_TURN)
    if adele_seated:
        HB.adele_sit_at(S, a, ADELE_D[0], ADELE_D[1], A_SEAT_Z, AD_TURN)
    HB.sit_at(S, h, HONEY_D[0], HONEY_D[1], H_SEAT_Z, HD_TURN)
    S.expr(h, {"deadpan": 1.0})
    if larry:
        notepad(S, (0.0, -0.02, 0.01), (R(70), 0, R(180)), ("circle", "sarko"), parent=L.hand_l)
        S.L.larry_grab(L, "l", 0.6)


def adele_hug_gerald(S, k=1.0, rock=0.0):
    """앉은 아델이 무릎 위 제럴드를 꼭 안음 (드럼스틱이 허니 쪽으로 삐죽)."""
    a = S.adele
    p = a.root.location
    fx, fy = fwd_of(AD_TURN)
    gerald(S, "bite", (p.x + 0.13 * fx + 0.02, p.y + 0.13 * fy, A_SEAT_Z + 0.08), rot=(0, R(-10), R(-10) + rock))
    FL(a.flip_l, (R(-30) * k, R(-25), R(55) * k))
    FL(a.flip_r, (R(-30) * k, R(25), R(-55) * k))
    a.head.rotation_euler = (R(12), 0, R(10))


def honey_gnaw(S, t, amt=1.0):
    """허니가 뜯은 제럴드 다리(두부)를 왼손에 쥐고 우물우물."""
    h = S.honey
    jp = jaw_tip(h)
    paw_to(h, "l", (jp.x - 0.03, jp.y - 0.05, jp.z - 0.07), pole=(1.0, 0.4, -0.6), amt=amt)
    if amt > 0.3:
        HB.hold(h, "l", X(S, "p2_leg"), (0.0, -0.03, -0.03), (R(40), 0, 0))
    HB.head(h, up=-4 * amt)
    S.talk_override(h, 0.3 * amt * max(0.0, math.sin(t * 11)))


# ---------------------------------------------------------------------- c63 감사한 거 하나씩 / 두부라서 감사해 / ……먹고 있어
B63 = beats([("e3n060", 0.0), ("laugh", 2.0, 0.65), "e3n098", "e3n099", ("laugh", 2.0)], t0=0.15, tail=0.4)
T63 = B63.T


def c63_pose(S, t):
    dinner_cast(S, t)
    a, L, h = S.adele, S.larry, S.honey
    T = T63
    S.show(X(S, "p2_bowl"), (-1.25, 0.65, TABLE_Z))
    adele_hug_gerald(S, 1.0, rock=R(4) * math.sin(t * 2))
    S.expr(a, {"sleepy": 0.7, "smug": 0.3})
    if t < T["e3n060"] + 0.2:
        pass
    if T["e3n060"] <= t < B63.cue_t[0]:   # 래리: 손을 가슴에, 진심
        k = ease(lin(t, T["e3n060"] + 1.2, T["e3n060"] + 1.5))
        larry_arms(S, l=(50 * (1 - k), 0, -30 * (1 - k)), r=(45 * k + 50 * (1 - k), 0, 35 * k - 30 * (1 - k)))
        L.neck.rotation_euler.x += R(-12) * k
    else:
        larry_arms(S, r=(45, 0, 35))
    # 허니: e3n098 동안 몰래 드럼스틱을 뜯어 우물우물
    g = ease(lin(t, T["e3n098"] + 0.8, T["e3n098"] + 1.2))
    if g > 0:
        honey_gnaw(S, t, g)
        if not (T["e3n099"] - 0.05 < t < B63.E["e3n099"]):
            S.talk_override(h, 0.3 * g * max(0.0, math.sin(t * 11)))
    else:
        HB.look_at(h, (a.root.location.x, a.root.location.y, 0.6), 0.7)
    if t > T["e3n099"]:
        S.expr(a, {"wide": 1.0})
        HB.look_at(a, jaw_tip(h), ease(lin(t, T["e3n099"] + 0.3, T["e3n099"] + 0.6)))


def c63_cam(S, t):
    T = T63
    if t < T["e3n060"] + 1.6:
        return CAM_D
    if t < B63.cue_t[0] + 0.3:
        return CAM_D_LARRY
    if t < T["e3n099"] - 0.05:
        return CAM_D_ADELE
    if t < B63.cue_t[1] + 0.2:
        return CAM_D_HONEY
    return CAM_D


# ---------------------------------------------------------------------- c64 천장 쾅 → 석고 덩어리 / 나도 감사한 거 있다 [0.3] 니들 계약 만료!
B64 = beats([("e3n061", 0.0), ("e3n062", 0.3), ("big_laugh", 2.8), ("ooh", 1.3)], t0=0.55, tail=0.4)
T64 = B64.T
CHUNK64 = 0.15


def c64_pose(S, t):
    dinner_cast(S, t)
    a, L, h = S.adele, S.larry, S.honey
    T = T64
    S.show(X(S, "p2_bowl"), (-1.25, 0.65, TABLE_Z))
    adele_hug_gerald(S, 1.0)
    honey_gnaw(S, t, 1.0 if t < T["e3n062"] else 0.0)
    _E.ceiling_dust(S, t, 0.0, [(LARRY_D[0], LARRY_D[1])], dur=1.2)
    top = (LARRY_D[0], LARRY_D[1], 0.55)
    if t > CHUNK64:   # 석고 덩어리가 래리 머리에 툭 → 굴러 떨어짐
        u = lin(t, CHUNK64, CHUNK64 + 0.33)
        if u < 1:
            S.show(X(S, "p2_chunk"), (top[0], top[1], lerp(2.9, top[2], u * u)), (t * 3, 0, 0))
        else:
            v = lin(t, CHUNK64 + 0.33, CHUNK64 + 0.7)
            S.show(X(S, "p2_chunk"), (top[0] + 0.25 * v, top[1] - 0.1 * v, max(0.03, top[2] + 0.15 * math.sin(math.pi * v) - 0.52 * v)), (t * 5, 0, 0))
    hit = CHUNK64 + 0.33
    if t > hit:
        sq = 1 - 0.15 * math.sin(math.pi * lin(t, hit, hit + 0.2)) if t < hit + 0.2 else 1.0
        L.root.scale = (1 / sq ** 0.5, 1 / sq ** 0.5, sq)
        L.neck.rotation_euler.x += R(-25) * ease(lin(t, hit + 0.2, hit + 0.5))
    S.expr(a, {"sleepy": 0.6})
    HB.look_at(a, (-1.0, 0.8, 2.9), ease(lin(t, 0.05, 0.3)))
    HB.look_at(h, (-1.0, 0.8, 2.9), ease(lin(t, 0.1, 0.35)) * (0.0 if t < T["e3n062"] else 1.0))
    if t > T["e3n062"]:   # 계약 만료! — 셋 다 굳음 / 아델 깜짝
        k = back(lin(t, T["e3n062"] + 0.1, T["e3n062"] + 0.3))
        S.expr(a, {"shock": 1.0})
        S.adele_body(lift=0.05 * k)
        HB.adele_flip(a, "l", 20 + 80 * k, 20)
        larry_arms(S, l=(40 * k, 0, -20 * k), r=(40 * k, 0, -20 * k))
        L.root.rotation_euler.x = R(-6) * k


def c64_cam(S, t):
    return shake(CAM_D_CEIL if t < T64["e3n062"] + 0.05 else CAM_D, t, 0.0, 0.5, 0.012)


# ---------------------------------------------------------------------- c65 '시끄러운 거' (AWW) / 그거 나야? [0.6] 화재경보기 + 삡 (BIG) / 냅킨 먹음
B65 = beats([("e3n063", 0.0), ("aww", 1.5, 0.35), "e3n064", ("pause", 0.42), "e3n065", ("wait", 0.3), ("big_laugh", 2.8)],
            t0=0.8, tail=0.62)
T65 = B65.T
SNATCH65 = 0.35
INS65 = 0.65
BEEP65 = B65.E["e3n065"] + 0.08
EAT65 = B65.cue_t[1] + 0.15
CAM65 = Cam((-0.85, -0.25, 0.95), (-0.85, 1.5, 0.7), 28)
CAM65_INS = Cam((NAP_MID[0] - 0.02, NAP_MID[1] - 0.2, 0.95), (NAP_MID[0] + 0.0, NAP_MID[1] - 0.01, NAP_MID[2]), 42)   # (연출 검수) 허니 다리가 "시끄러운 거" 를 가려서 왼쪽에서
NAP_ALL = ("w1", "w1b", "w2", "w3", "strike", "loud")


def c65_pose(S, t):
    dinner_cast(S, t)
    a, L, h = S.adele, S.larry, S.honey
    T = T65
    S.show(X(S, "p2_bowl"), (-1.25, 0.65, TABLE_Z))
    gerald(S, "bite", (-0.9, 0.78, TABLE_Z), R(-6))
    lap = _lap(h)
    larry_arms(S, r=(45, 0, 35))
    if t < SNATCH65:      # 허니가 냅킨을 슬쩍 반으로 접음
        f = ease(lin(t, 0.0, 0.3))
        napkin(S, tuple(lap), (0, 0, HD_TURN), NAP_ALL, scale=(1.0, 1.0 - 0.5 * f, 1.0))
        for s in ("l", "r"):
            paw_to(h, s, (lap.x + (0.07 if s == "r" else -0.07), lap.y + 0.04 - 0.06 * f, lap.z + 0.03))
        HB.head(h, up=-25)
    elif t < INS65:       # 아델이 낚아채서 방석 위에 펼침
        u = ease(lin(t, SNATCH65, SNATCH65 + 0.2))
        p = vlerp(tuple(lap), NAP_MID, u)
        napkin(S, (p[0], p[1], p[2] + 0.12 * math.sin(math.pi * u)), (0, 0, HD_TURN * (1 - u)), NAP_ALL,
                scale=(1.0, 0.5 + 0.5 * ease(lin(t, SNATCH65 + 0.2, INS65)), 1.0))
        k = math.sin(math.pi * lin(t, SNATCH65 - 0.1, INS65))
        a.root.rotation_euler.z = lerp(AD_TURN, face_dir(1.0, -0.4), k)
        S.adele_body(roll=R(14) * k)
        HB.adele_flip(a, "l", 60 * k, 40 * k)
    elif t < EAT65:
        napkin(S, NAP_MID, (0, 0, 0), NAP_ALL)
    else:                 # 허니가 휙 빼앗아 입에 넣고 우적
        u = ease(lin(t, EAT65, EAT65 + 0.2))
        jp = jaw_tip(h)
        k = ease(lin(t, EAT65 + 0.1, EAT65 + 0.35))
        p = vlerp(NAP_MID, (jp.x, jp.y - 0.02, jp.z - 0.03), k)
        s = 1.0 - 0.85 * ease(lin(t, EAT65 + 0.3, EAT65 + 0.9))
        if s > 0.18:
            napkin(S, p, (R(-70) * k, 0, R(30) * k), NAP_ALL, scale=(s, s * 0.7, 1.0))
        paw_to(h, "l", vlerp((lap.x - 0.05, lap.y, lap.z + 0.05), (jp.x - 0.03, jp.y - 0.03, jp.z - 0.06), k),
               amt=math.sin(math.pi * min(1.0, lin(t, EAT65, EAT65 + 0.9))) * 0.5 + 0.5 * (1 - lin(t, EAT65 + 0.9, EAT65 + 1.1)))
        S.talk_override(h, 0.45 * max(0.0, math.sin((t - EAT65) * 12)) if t > EAT65 + 0.3 else 0.6 * u)
    # 아델
    if INS65 <= t < T["e3n064"]:   # '시끄러운 거'? — 곱씹듯, 내려다봄 → 촉촉
        S.expr(a, {"wide": 1.0})
        a.head.rotation_euler = (R(30), 0, R(30))
        if t > B65.cue_t[0]:
            a.head.rotation_euler = (R(-4), R(-10) * ease(lin(t, B65.cue_t[0], B65.cue_t[0] + 0.4)), 0)
            HB.look_at(a, jaw_tip(h), 0.8)
            a._force_blink = 0.35
    elif t >= T["e3n064"]:         # 날개 벌리고 다가감 → (정적) → 화재경보기 → 그대로 굳음
        k = back(lin(t, T["e3n064"], T["e3n064"] + 0.35))
        a.root.rotation_euler.z = lerp(AD_TURN, face_dir(0.8, -1.0), k)
        HB.adele_flip(a, "l", 20 + 95 * k, 15)
        HB.adele_flip(a, "r", 20 + 95 * k, 15)
        S.adele_body(tilt=R(-8) * k, roll=R(12) * k)
        HB.look_at(a, jaw_tip(h), 0.7)
        S.expr(a, {"sleepy": 0.4, "wide": 0.6} if t < T["e3n065"] + 0.3 else {"wide": 1.0})
    # 허니
    if INS65 <= t < EAT65:
        HB.arms_crossed(h, HB.env(t, INS65, EAT65, 0.3, 0.1))
        if t < T["e3n065"]:
            HB.head(h, turn=25 * HB.env(t, T["e3n064"], None, 0.3))   # 시선 회피 (아델 반대쪽)
        else:
            HB.look_at(h, CAM_D_HONEY.loc, 0.6)
    if BEEP65 - 0.05 < t < BEEP65 + 0.15:
        h.root.location.z += 0.03 * math.sin(math.pi * lin(t, BEEP65 - 0.05, BEEP65 + 0.15))


def c65_cam(S, t):
    T = T65
    if INS65 <= t < T["e3n063"] + 1.0:
        return CAM65_INS
    if T["e3n063"] + 1.0 <= t < T["e3n064"] + 0.6:
        return CAM_D_ADELE
    if T["e3n065"] - 0.05 <= t < BEEP65 + 0.3:
        return CAM_D_HONEY
    return CAM65


# ====================================================================== 태그 (밤)
FALL_DEG = 42.0
TK_ROOT = (1.16, 2.84, 0.42)
ADELE_T = (0.95, 1.85)
LARRY_T = (0.45, 1.3)
LARRY_TAG = (ADELE_T[0] + 0.36, ADELE_T[1] - 0.22)
LARRY_TAG_TURN = face_dir(-1.0, -0.45)
CAM_T = Cam((0.4, 0.7, 0.8), (1.08, 2.4, 0.82), 30)
CAM_T_W = Cam((-0.1, -0.55, 1.05), (0.2, 1.8, 0.7), 24)
CAM_T_3 = Cam((0.42, 0.3, 0.85), (0.98, 1.95, 0.7), 26)
CAM_T_HONEY = Cam((0.0, 1.02, 1.2), (-0.62, 1.66, 0.62), 30)   # (연출 검수) 덜 부감 — 얼굴이 읽히게
CAM_T_ADELE = Cam((0.78, 1.05, 0.55), (0.92, 1.85, 0.48), 36, 2.8, (0.92, 1.85, 0.48))
CAM_T_LARRY = CA((LARRY_TAG[0], LARRY_TAG[1], 0.42), -25, 1.1, 0.15, 34)
CAM_BLACK = Cam(BLACK_BOX, (BLACK_BOX[0], BLACK_BOX[1] + 1.0, BLACK_BOX[2]), 30)


def honey_on_back(S, u=1.0):
    h = S.honey
    HB.sit_at(S, h, HONEY_D[0], HONEY_D[1] - 0.1 * u, H_SEAT_Z, HD_TURN)
    h.root.rotation_euler.x = -R(FALL_DEG) * u
    for s in ("l", "r"):
        lg = getattr(h, "leg_" + s)
        lg.rotation_euler.x += R(-45) * u
        lg.rotation_euler.y += HB._sx(s) * R(-14) * u
    HB.arm(h, "l", 95 * u, 35 * u, 30, amt=u)
    HB.arm(h, "r", 95 * u, 35 * u, 30, amt=u)
    HB.head(h, up=10 * u)
    S.expr(h, {"sleepy": u})
    if u > 0.5:
        h._force_blink = 1.0


def turkey(S, t, poke_t, gone_t, talk=None):
    tk = S.extra["turkey"]
    if t < poke_t - 0.05 or t > gone_t + 0.3:
        return
    if t < gone_t:
        poke = back(lin(t, poke_t, poke_t + 0.3), 2.0)
        S.show(tk["root"], (TK_ROOT[0], TK_ROOT[1] + 0.15 * (1 - poke), TK_ROOT[2]), (0, 0, R(-6)))
        tk["neck"].rotation_euler = (R(60) * poke, 0, 0)
        tk["head"].rotation_euler = (R(-55) * poke, 0, R(12) * math.sin(t * 2.3))
        if talk and talk[0] < t < talk[1]:
            tk["head"].rotation_euler.x += R(10) * math.sin(t * 9)
            tk["beak_low"].rotation_euler.x = R(18) * abs(math.sin(t * 11))
            # 위아래로 훑어봄
            tk["head"].rotation_euler.x += R(18) * math.sin((t - talk[0]) * 3.0)
    else:
        u = lin(t, gone_t, gone_t + 0.3)
        S.show(tk["root"], (TK_ROOT[0] + 0.1 * u, TK_ROOT[1] + 0.8 * u, TK_ROOT[2] + 0.2 * u), (0, 0, R(-6) + R(40) * u))
        tk["neck"].rotation_euler = (R(60) * (1 - u), 0, 0)


# ---------------------------------------------------------------------- c66 진짜 새다! / 몇 도에 구워요? (BIG) / 다리 선불 / 팔지 마!!
B66 = beats([("e3n066", 0.0), "e3n067", ("big_laugh", 2.8, 0.7), "e3n100", "e3n101"], t0=0.45, tail=0.12)
T66 = B66.T
WIN66, POKE66 = 0.0, 0.15


def c66_pose(S, t):
    T = T66
    win = min(0.85, 0.85 * back(lin(t, WIN66, WIN66 + 0.25)))
    dinner_cast(S, t, window=win, fill=("nightfill", "winfill"), adele_seated=False, larry=False)
    a, L, h = S.adele, S.larry, S.honey
    honey_on_back(S, 1.0)
    turkey(S, t, POKE66, 99.0, talk=(T["e3n067"], B66.E["e3n067"]))
    # 아델: 칠면조 앞을 막아섬 (날개 쫙) — 카메라 쪽 3/4
    guard = face_dir(-0.35, -1.0)
    S.place(a, ADELE_T[0], ADELE_T[1], guard)
    if t < T["e3n067"]:
        S.expr(a, {"angry": 0.6, "smug": 0.4})
        k = back(lin(t, T["e3n066"], T["e3n066"] + 0.3))
        HB.adele_flip(a, "l", 15 + 85 * k, 0)
        HB.adele_flip(a, "r", 15 + 85 * k, 0)
        ahop(S, hop(t, T["e3n066"], 0.3, 0.07)); S.adele_body(tilt=R(-8) * k)
    elif t < T["e3n100"]:   # 칠면조가 훑어봄 — 아델 고개만 뒤로, 굳음
        S.expr(a, {"wide": 1.0})
        HB.adele_flip(a, "l", 100, 0)
        HB.adele_flip(a, "r", 100, 0)
        HB.look_at(a, (TK_ROOT[0], TK_ROOT[1], 0.95), ease(lin(t, T["e3n067"] + 0.2, T["e3n067"] + 0.5)))
    else:
        S.expr(a, {"wide": 1.0} if t < T["e3n101"] else {"angry": 1.0})
        if t < T["e3n101"]:
            HB.adele_flip(a, "l", 100, 0)
            HB.adele_flip(a, "r", 100, 0)
            HB.look_at(a, (L.root.location.x, L.root.location.y, 0.3), 0.8)
        else:               # 나를 팔지 마아!!
            HB.adele_pose_flail(a, t, 1.0, hz=6.0)
            ahop(S, hop(t, T["e3n101"], 0.25, 0.08))
    # 래리: 장부를 들고 미끄러져 와서 아델 다리에 점선
    if t > T["e3n100"] - 0.5:
        # (연출 검수) 오른쪽에서 미끄러져 와 아델 오른편에 — 관객 쪽 3/4 (등지고 말하지 않게)
        p = vlerp((1.85, 0.95), LARRY_TAG, ease(lin(t, T["e3n100"] - 0.5, T["e3n100"] + 0.3)))
        larry_up(S, p[0], p[1], LARRY_TAG_TURN)
        larry_pad(S, t, write=True)
        L.root.rotation_euler.x = R(18) * HB.env(t, T["e3n100"] + 0.3, T["e3n101"] + 0.2)   # 몸 숙여 다리에 점선
        if t > T["e3n101"]:
            recoil = back(lin(t, T["e3n101"], T["e3n101"] + 0.2))
            L.root.location.x += 0.08 * recoil


def c66_cam(S, t):
    T = T66
    if t < T["e3n066"] + 0.9:
        return CAM_T_W
    if t < B66.cue_t[0] + 0.3:
        return CAM_T
    return CAM_T_3


# ---------------------------------------------------------------------- c67 이 나라 미쳤어 (BIG) / 먹으면 돼 / 선불 받을걸 / 지켜준 거야? / 넌 디저트야 / 암전 삡
B67 = beats([("e3n068", 0.0), ("big_laugh", 2.8, 0.7), "e3n069", ("e3n102", 0.45), "e3n070", "e3n071", ("big_laugh", 3.2), ("applause", 3.0, 0.0)],
            t0=0.12, tail=1.75)
T67 = B67.T
GONE67 = B67.E["e3n069"] + 0.05
BLACK67 = B67.cue_t[2] + 1.2
BEEP67 = BLACK67 + 0.25


def c67_pose(S, t):
    T = T67
    dinner_cast(S, t, window=0.85, fill=("nightfill", "winfill"), adele_seated=False, larry=False)
    a, L, h = S.adele, S.larry, S.honey
    honey_on_back(S, 1.0)
    if T["e3n069"] - 0.05 < t < B67.E["e3n069"] or T["e3n071"] - 0.05 < t < B67.E["e3n071"]:
        pass   # 잠꼬대 (입은 엔진이 자동)
    else:
        S.talk_override(h, 0.0)
    h.neck.rotation_euler.z += R(5) * math.sin(t * 2)
    turkey(S, t, -1.0, GONE67)
    if t > GONE67:   # 깃털 한 장 팔랑
        u = lin(t, GONE67, GONE67 + 1.6)
        fx = 1.15 + 0.09 * math.sin((t - GONE67) * 4.2)
        fy = lerp(2.5, 2.05, ease(min(1.0, u * 2.5)))
        fz = lerp(1.0, 0.02, u)
        S.show(X(S, "feather"), (fx, fy, fz), (R(35) * math.sin((t - GONE67) * 4.2) * (1 - u), 0, R(80)), scale=1.6)
        if t > T["e3n102"] + 0.3:   # 래리가 주워 장부에 끼움
            pass
    # 아델
    S.place(a, ADELE_T[0], ADELE_T[1], face_dir(-0.35, -1.0))
    if t < T["e3n069"]:   # ……이 나라 미쳤어 — 날개 편 채 천천히 카메라
        S.expr(a, {"deadpan": 1.0})
        HB.adele_flip(a, "l", 100, 0)
        HB.adele_flip(a, "r", 100, 0)
        HB.look_at(a, CAM_T_ADELE.loc, ease(lin(t, 0.0, 0.55)))
    elif t < T["e3n070"]:
        S.expr(a, {"wide": 1.0})
        flips_rest(a, 60 * (1 - ease(lin(t, GONE67, GONE67 + 0.4))) + 15)
        HB.look_at(a, (TK_ROOT[0], TK_ROOT[1], 0.9) if t < GONE67 + 0.5 else (HONEY_D[0], HONEY_D[1], 0.6), 0.9)
    else:                 # 허니 쪽으로 — 촉촉
        S.place(a, ADELE_T[0], ADELE_T[1], face_dir(-1.0, -0.5))
        S.expr(a, {"sleepy": 0.4, "wide": 0.6} if t < T["e3n071"] + 0.3 else {"deadpan": 1.0})
        FL(a.flip_l, (R(-30), R(-20), R(40)))
        FL(a.flip_r, (R(-30), R(20), R(-40)))
        a._force_blink = 0.3 if t < T["e3n071"] + 0.3 else None
    # 래리
    lp = LARRY_TAG
    larry_up(S, lp[0], lp[1], LARRY_TAG_TURN if t < GONE67 else face_dir(-0.6, -1.0))
    larry_pad(S, t, write=False)
    if t > T["e3n102"] - 0.1:
        L.neck.rotation_euler.x += R(15)


def c67_cam(S, t):
    T = T67
    if t >= BLACK67:
        return CAM_BLACK
    if t < B67.cue_t[0] + 0.5:
        return CAM_T_ADELE
    if t < B67.E["e3n069"] + 0.1:
        return CAM_T_HONEY
    if t < T["e3n102"] - 0.05:   # 칠면조 0.3초 도주 + 깃털
        return CAM_T
    if t < T["e3n070"] - 0.05:   # (연출 검수) "……선불 받을걸." 래리 싱글 (CAM_T 에선 프레임 밖이었다)
        return CAM_T_LARRY
    if t < T["e3n071"] - 0.05:
        return CAM_T_ADELE
    if t < B67.cue_t[1]:
        return CAM_T_HONEY
    return CAM_T_W


# ====================================================================== 컷 목록
def _cut(id, Bt, pose, cam, light="day", extra_cues=(), sfx=(), music=(), note=""):
    return Cut(id, Bt.dur, pose, cam, light=light, lines=Bt.lines, cues=list(Bt.cues) + list(extra_cues),
               sfx=list(sfx), music=list(music), note=note)


CUTS = [
    _cut("c50", B50, c50_pose, c50_cam, sfx=[(0.75, "pebble_clatter", 1.2)], music=[(0.0, "bumper")],
         note="외경 범퍼(오후): 제럴드, 숨 참아! 돌 들어간다! (V.O.)"),
    _cut("c51", B51, c51_pose, c51_cam,
         sfx=[(0.3, "scrub", 0.4), (B51.T["e3n030"] - 0.2, "scrub", 0.6), (B51.T["e3n084"] + 0.1, "flap")],
         note="속엔 돌 겉은 펭귄 / 펭귄은 몇 도에 구워? (OOH) / 펭귄은 존중해!"),
    _cut("c52", B52, c52_pose, c52_cam, sfx=[(B52.cue_t[0] + 0.7, "thud")],
         note="허니! 말 좀 해! / 정적 0.8 / 상관있어 / 허니…… / 난 미디엄 레어 (BIG) — 아델 뒤로 쿵"),
    _cut("c53", B53, c53_pose, c53_cam, sfx=[(0.5, "scrub", 1.4), (B53.T["e3n085"] + 0.2, "thud"), (B53.T["e3n085"] + 0.55, "thud")],
         note="삼 번. 제럴드 / 메뉴가 아니야! / 둘 다 돼 / 감사하면서?! / 그게 추수감사절이야 (BIG)"),
    _cut("c54", B54, c54_pose, c54_cam,
         sfx=[(0.0, "creak"), (0.2, "whoosh", 0.3), (0.35, "fire_alarm", RIP54 - 0.35), (HOP54 + 0.25, "thud"),
              (JUMP54, "whoosh", 0.35), (CLAMP54, "peck"), (RIP54, "wood_crack"), (CU54, "chew", 1.2), (BEEP54,) + BEEP,
              (B54.T["e3n087"] + 0.3, "scrub", 0.8)],
         note="경보다! / 래리 머리 밟고 경보기 먹음 / 안 울려 + 삡 (LAUGH) / 청구한다 / 꿀로 줄게 / 꿀은 하나로 쳐! (LAUGH)"),
    _cut("c55", B55, c55_pose, c55_cam,
         sfx=[(0.0, "knock"), (0.18, "knock"), (B55.T["e3n091"] - 0.3, "whoosh", 0.2), (SLAM55, "thud"), (SLIDE55, "slide_down"),
              (LAUNCH55, "whoosh", 0.45), (LAND55, "metal_slide", 0.5)],
         extra_cues=[(0.05, "whoo", 1.0)],
         note="Hey! 냄새로 안다 / 다음은 코 / 제럴드, 튀어! → 창밖"),
    _cut("c56", B56, c56_pose, c56_cam, sfx=[(0.1, "metal_slide", 0.6), (CLIMB0, "metal_slide", 1.5), (CLIMB0 + 1.8, "metal_slide", 1.5)],
         music=[(0.0, "bumper")],
         note="외경(해 질 녘): 비상계단 오르막 썰매 + 내레이터 / 오르막이야아아!"),
    _cut("c57", B57, c57_pose, c57_cam, light="night", sfx=[(0.0, "whoosh", 1.2)],
         note="옥상: 계속 추워 줘 / 청혼 / (물탱크 O.S.) 식장은 오븐으로 잡아"),
    _cut("c58", B58, c58_pose, c58_cam, light="night", sfx=[(0.0, "step"), (0.35, "step"), (B58.T["e3n048"] - 0.1, "metal_slide", 0.3),
                                                           (B58.T["e3n094"] + 0.9, "scrub", 0.3)],
         note="옥상: 래리 장부 ③ — 비둘기 선불 / 걔네는 상관없대 / 목은 사르코 씨 / 씹는 건 해"),
    _cut("c59", B59, c59_pose, c59_cam, light="night",
         sfx=[(0.0, "creak"), (POP59, "thud"), (POP59 + 0.05, "splash"), (SPLAT59, "splash"), (SPLAT59 + 0.02, "thud"),
              (B59.T["e3n052"] - 0.1, "scrub", 0.6)],
         note="물탱크 → 젖은 허니 철퍽 / 계단 있잖아 / 계단은 느려 / 식수야! / 간 됐어"),
    _cut("c60", B60, c60_pose, c60_cam, light="night",
         sfx=[(BITE60, "rip", 0.3), (0.6, "chew", 0.6), (CRUNCH60, "wood_crack"), (SPIT60, "whoosh", 0.3),
              (SPIT60 + 0.45, "pebble_clatter", 0.3)],
         note="한 입 / 제럴드!!! / 돌 퉤 / 그거 내 돌이야? / 두부야 / 비건이었어?!"),
    _cut("c61", B61, c61_pose, c61_cam, light="night", sfx=[(0.1, "rip", 0.2)],
         note="라벨 인서트 / 여기 브루클린이잖아 (BIG) / 환불해야 돼 / 환불은 느려 (BIG)"),
    _cut("c62", B62, c62_pose, c62_cam, light="night", sfx=[(0.0, "splash"), (0.4, "splash")], music=[(0.0, "bumper")],
         note="외경 범퍼(밤): 위층 창에서 물 폭포 + Hey! 천장에서 물 샌다!"),
    _cut("c63", B63, c63_pose, c63_cam, light="night", sfx=[(B63.T["e3n098"] + 1.0, "chew", 2.5)],
         note="감사한 거 하나씩 (LAUGH) / 두부라서 감사해 / ……먹고 있어 (LAUGH)"),
    _cut("c64", B64, c64_pose, c64_cam, light="night", sfx=[(0.0, "knock"), (0.15, "knock"), (CHUNK64 + 0.33, "thud")],
         note="천장 쾅 석고 / 나도 감사한 거 있다 [0.3] 니들 계약 만료! (BIG+OOH)"),
    _cut("c65", B65, c65_pose, c65_cam, light="night",
         sfx=[(0.05, "scrub", 0.3), (SNATCH65, "whoosh", 0.3), (0.55, "rip", 0.15), (BEEP65,) + BEEP, (EAT65, "whoosh", 0.25),
              (EAT65 + 0.3, "chew", 0.8)],
         note="'시끄러운 거' (AWW) / 그거 나야? [0.6] 화재경보기 + 삡 (BIG) / 냅킨 먹음"),
    _cut("c66", B66, c66_pose, c66_cam, light="night",
         sfx=[(WIN66, "window_slide")], extra_cues=[(0.15, "applause", 2.4), (0.25, "whoo", 1.4)],
         note="태그: 야생 칠면조 / 이 새는 내가 지킨다 / 몇 도에 구워요? (BIG) / 다리 선불 / 팔지 마!!"),
    _cut("c67", B67, c67_pose, c67_cam, light="night",
         sfx=[(GONE67, "flap"), (GONE67 + 0.02, "whoosh", 0.3), (BEEP67,) + BEEP], music=[(BLACK67, "tag_outro")],
         note="이 나라 미쳤어 (BIG) / 먹으면 돼 / 선불 받을걸 / 지켜준 거야? / 넌 디저트야 (BIG+APPLAUSE) / 암전 삡"),
]
