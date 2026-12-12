"""3화 파트 2 (작가 2): 2막 c10~c16 / 클라이맥스(옥상) c17~c21 / 결말 c22~c23 / 태그 c24~c25.

ep3_cuts.py 가 맨 끝에서 이 모듈을 import 해 CUTS 에 이어 붙인다 (도우미는 ep3_cuts 에서 가져온다).
테스트:  python engine.py -- ep=3 cuts=c10,c11 test=1 tframes=1.0,3.0 pct=15 samples=4 fur=0

두발 시트콤 재연출 (BIPED = True, honey_biped API = HB)
* 허니는 두 발로 걷고 서고 앉는다 (HB.walk / sit_at / arms_crossed ...). 물고 매달리기·천장 경보기 같은
  몸개그는 그대로 두되, '두발 캐릭터가 이빨로 매달린' 자세(몸은 수직으로 늘어지고 다리 대롱대롱)로 한다.
* 아델 날개: 예전 포즈 값(옛 부호 관례)은 FL() 이 그 자리에서 보정해서 넣는다 (예전 _fx/_flip_fix 와 같은 결과).
  새 제스처는 HB.adele_* (point/shrug/hands_on_hips/arms_crossed/flail) — 둘을 섞어 써도 된다.
  (_fx 래퍼는 더 이상 쓰지 않는다: HB 날개 값까지 뒤집어 버리기 때문.)
* 결말(c22~c25): 허니·아델은 소파에 '사람처럼' 앉고(sit_at / adele_sit_at), 래리는 커피 테이블 왼쪽 끝에
  서서 상차림 호스트 역할. c24 허니 식곤증 = 소파에 앉은 채 뒤로 벌러덩(팔다리 하늘로).

스테이징 메모 (대본과 다른 점)
* c10 냉장고 컷은 방 안에서 +X 로 냉장고 정면을 본다. 뜯긴 문은 냉장고 앞쪽 오른벽에 기대 세운다(체인 감긴 채)
  → c22 첫 숏(문 없는 냉장고 + 벽에 기댄 문)에서 콜백. (FRIDGE_DOOR_LEAN)
* c11/c12/c13 은 커피 테이블('식탁') 위 (카운터 0.94 m 는 캐릭터보다 높음). 아델은 흥분하면 테이블 위로 올라간다.
  c11: 아델이 테이블 위에서 제럴드를 들어야 허니가 공중에 대롱대롱 매달릴 높이가 나온다.
* c15 래리는 카운터 위(오븐 옆)에 서 있다. 허니는 바닥 → 래리 머리 → 천장(2.95 m) 경보기로 점프.
* c13/c16/c17/c18: 제럴드를 펭귄처럼 '세워' 둔다(gerald_up). c18 아델 돌진 때 쿵 쓰러져 c19~ 는 눕혀 둠.
* 분장 제럴드는 흰 몸에 매직 얼룩뿐이라 '펭귄 얼굴'이 안 읽혀서, 파트 2 에서 분장 위에 아델 같은
  흰 눈테/눈동자 데칼(+부리)을 더한다 (_ensure, gerald_paint / gerald_bite 공통; bite 는 물린 쪽 눈 생략).
* 암전(c25 끝) = 멀리 둔 검은 상자 안에 카메라. 뱃속 '삡' = ("fire_alarm", 0.18) 짧은 한 번.
* 밤 거실 컷(c22~c25)은 보조 필 조명 p2_nightfill 을 켠다(그 외 컷에서는 _ensure 가 끔).
"""
import math

from engine import Cut, Cam, ease, back, lin, lerp, vlerp, face_dir, hop, wobble
from ep3_cuts import (base, X, gerald, napkin, larry_arms, cam_blend,
                      GERALD_SPOT, TABLE_Z, COUCH_Z, ROOF_OFF, OVEN_POS, SMOKE_DET_HOME, R, _reg)
import honey_biped as HB

BEEP = ("fire_alarm", 0.18)          # 뱃속 '삡'
BLACK_BOX = (300.0, 300.0, -100.0)

# ====================================================================== 파트 2 전용 에셋 (처음 쓸 때 생성)
def _penguin_face(S, state):
    """분장 제럴드 윗면(목 쪽)에 아델 같은 눈 (검은 테 + 흰 눈테 + 눈동자) + 짧은 검은 부리."""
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

    def hit(x, y):   # (메타볼 메시는 ray_cast 가 구멍으로 빠질 때가 있어 find_nearest 사용)
        p, n, _, _ = tree.find_nearest(Vector((x, y, 0.3)))
        if p is None:
            return None, None
        n = (Vector((x, y, 0.3)) - p).normalized()
        return p, n
    eyes = []
    for s in (1, -1):        # 아델 눈: 검은 테두리 + 흰 눈테 + 검은 눈동자 (표면에 겹겹이)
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
    if p is not None and not (state == "bite" and (p - bite).length < 0.08):   # 부리 (두 눈 사이, 목 끝 쪽)
        n = ((eyes[0][1] + eyes[1][1]) / 2 + Vector((-0.4, 0, 0))).normalized()
        bk = A.cone("p2_beak", 0.014, 0.002, 0.035, blk, tuple(p + n * 0.01), body)
        bk.rotation_euler = n.to_track_quat("Z", "Y").to_euler()


def _big_chain(S):
    """굵은 자전거 체인 (문을 두 바퀴) + 큰 자물쇠. ep3_cuts 의 'chain' 은 링크가 가늘어 화면에서 안 읽혀서 새로 만든다.
    로컬 원점 = 고리 중심 (ep3_cuts chain 과 같은 자리: 냉장고 문 피벗 기준 CHAIN_ON_DOOR)."""
    import bmesh
    import bpy
    import animals as A
    import props as P
    from mathutils import Matrix
    steel = A.principled("p2_chain_steel", (0.2, 0.2, 0.22), rough=0.3)
    steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    bm = bmesh.new()
    hx, hy, Rl, rl = 0.065, 0.43, 0.019, 0.006
    n = 56
    pts = []
    for k in range(n):
        u = k / n * 2 * math.pi
        pts.append((hx * math.copysign(abs(math.cos(u)) ** 0.3, math.cos(u)),
                    hy * math.copysign(abs(math.sin(u)) ** 0.3, math.sin(u))))
    for loop, dz in enumerate((0.0, 0.11)):
        for k in range(n):
            x0, y0 = pts[k]
            x1, y1 = pts[(k + 1) % n]
            a = math.atan2(y1 - y0, x1 - x0)
            M = (Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, dz + 0.035 * k / n)) @ Matrix.Rotation(a, 4, "Z") @
                 (Matrix.Rotation(math.pi / 2, 4, "X") if k % 2 else Matrix.Identity(4)) @ Matrix.Diagonal((1.7, 1.0, 1.0, 1.0)))
            seg, ring = 12, 6
            rows = []
            for i in range(seg):
                al = 2 * math.pi * i / seg
                row = []
                for j in range(ring):
                    be = 2 * math.pi * j / ring
                    v = M @ __import__("mathutils").Vector(((Rl + rl * math.cos(be)) * math.cos(al), (Rl + rl * math.cos(be)) * math.sin(al), rl * math.sin(be)))
                    row.append(bm.verts.new(v))
                rows.append(row)
            for i in range(seg):
                for j in range(ring):
                    bm.faces.new((rows[i][j], rows[(i + 1) % seg][j], rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]))
    me = bpy.data.meshes.new("p2_chain")
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    me.materials.append(steel)
    ob = A.link(bpy.data.objects.new("p2_chain", me))
    lock = P.padlock(loc=(hx + 0.03, 0.0, -0.09), parent=ob)
    lock.scale = (2.0, 2.0, 2.0)
    lock.rotation_euler = (0, 0, math.pi / 2)
    return ob


def _ensure(S, night_fill=False, win_fill=False):
    ex = S.extra
    if not ex.get("p2_ready"):
        import bpy
        import animals as A
        import assets_ep3 as E3
        from mathutils import Vector
        blk = A.principled("p2_black", (0.0, 0.0, 0.0), rough=1.0)   # 암전용 검은 상자
        blk.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
        E3.box("p2_blackbox", (2.0, 2.0, 2.0), BLACK_BOX, blk, None, bev=0)
        wm = A.principled("p2_water", (0.55, 0.7, 0.8), rough=0.04)   # 물탱크 물
        b = wm.node_tree.nodes["Principled BSDF"]
        b.inputs["Transmission Weight"].default_value = 0.85
        b.inputs["IOR"].default_value = 1.33
        for i in range(16):
            r = 0.035 + 0.025 * ((i * 7) % 5) / 4.0
            _reg(S, f"p2_drop{i}", A.sphere(f"p2_drop{i}", r, wm, (0, 0, 0), None, scale=(1, 1, 1.5), seg=12))
        pm = A.principled("p2_puddle", (0.2, 0.2, 0.2), rough=0.3, coat=0.6)   # 밤하늘을 거울처럼 비춰 검은 구멍 → 거칠게   # (연출 검수) 너무 검어 구멍처럼 보임 → 젖은 광택
        _reg(S, "p2_puddle", A.sphere("p2_puddle", 0.5, pm, (0, 0, 0), None, scale=(1.0, 0.8, 0.012), seg=32))
        for i in range(8):
            _reg(S, f"p2_drip{i}", A.sphere(f"p2_drip{i}", 0.012, wm, (0, 0, 0), None, scale=(1, 1, 1.4), seg=8))
        for st in ("paint", "bite"):
            _penguin_face(S, st)
        ld = bpy.data.lights.new("p2_nightfill", "AREA")   # 밤 거실 보조 필
        ld.energy, ld.color, ld.size = 60.0, (1.0, 0.8, 0.6), 2.5
        lo = A.link(bpy.data.objects.new("p2_nightfill", ld))
        lo.location = (-0.2, -2.2, 2.3)
        lo.rotation_euler = (Vector((-0.4, 1.4, 0.5)) - Vector(lo.location)).to_track_quat("-Z", "Y").to_euler()
        ex["p2_nightfill"] = lo
        ld = bpy.data.lights.new("p2_winfill", "AREA")    # c25 창문(칠면조) 비춤
        ld.energy, ld.color, ld.size = 45.0, (1.0, 0.82, 0.62), 0.8
        lo = A.link(bpy.data.objects.new("p2_winfill", ld))
        lo.location = (0.75, 1.55, 1.6)
        lo.rotation_euler = (Vector((1.15, 2.6, 0.95)) - Vector(lo.location)).to_track_quat("-Z", "Y").to_euler()
        ex["p2_winfill"] = lo
        _reg(S, "p2_chain", _big_chain(S))
        # (연출 검수) 옥상 세트의 큰 물웅덩이(물탱크 앞, 반지름 0.9)가 밤하늘을 비춰 c19 탱크 샷에서 검은 구멍처럼 보임 → 작게
        for ob in bpy.data.objects:
            if ob.name.startswith("puddle") and ob.scale.x > 0.8:
                ob.scale = (ob.scale.x * 0.35, ob.scale.y * 0.35, ob.scale.z)
        ex["p2_ready"] = True
    ex["p2_nightfill"].hide_render = not night_fill
    ex["p2_winfill"].hide_render = not win_fill


# ====================================================================== 공통 도우미
def FL(f, e):
    """아델 날개 하나를 '예전 포즈 값'(옛 부호 관례: flip_l Y- / flip_r Y+ = 들어올림)으로 넣는다.
    예전 _flip_fix 와 같은 보정(Y 부호 반전 + 든 만큼 칼날 비틀기)을 그 자리에서 적용 → HB 날개 포즈와 섞어 써도 된다."""
    from mathutils import Euler, Matrix
    y = -e[1]
    tw = math.copysign(R(70) * min(1.0, abs(y) / R(100)), y)
    m = Euler((e[0], y, e[2]), 'XYZ').to_matrix() @ Matrix.Rotation(tw, 3, 'Z')
    f.rotation_euler = m.to_euler('XYZ')


def flap(S, t, hz=7.0, amp=55.0, base_up=40.0):
    """아델 날개 파닥파닥 (흥분/꽈아아악). 위로 base_up..base_up+amp 도."""
    s = math.sin(t * 2 * math.pi * hz)
    up = base_up + amp * (0.5 + 0.5 * s)
    HB.adele_flip(S.adele, "l", up, 10)
    HB.adele_flip(S.adele, "r", up, 10)


def flips_rest(a, up=12.0):
    HB.adele_flip(a, "l", up)
    HB.adele_flip(a, "r", up)


FRIDGE_DOOR_LEAN = ((2.42, -1.38, 0.0), (0, R(5), 0))   # 뜯긴 냉장고 문: 냉장고 앞쪽 오른벽에 기대 세움 (y -1.38→-2.17)
CHAIN_ON_DOOR = (-0.035, -0.4, 0.95)


def fridge_door_leaning(S):
    fp = S.rig_set["fridge_door_pivot"]
    fp.location, fp.rotation_euler = FRIDGE_DOOR_LEAN
    S.show(X(S, "p2_chain"), CHAIN_ON_DOOR, (0, 0, 0), parent=fp)


def jaw_tip(h):
    """허니 앞니(아래턱 끝) 월드 위치."""
    from mathutils import Vector
    return HB.world_matrix(h.jaw) @ Vector((0.0, -0.085, 0.004))


def honey_hang(S, jaw, turn, t=0.0, swing=0.0, up=38.0, kick=1.0, roll=0.0):
    """두발 허니가 이빨로 jaw(월드 점)에 매달림: 몸은 수직으로 늘어지고(swing = 앞뒤 진자, 라디안)
    주둥이는 위로(up 도), 짧은 다리 대롱대롱(kick), 팔은 축 늘어뜨림."""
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
    """월드 점 pt 로 허니 손(IK)."""
    HB.reach(h, side, HB._hips_local(h, pt), pole=pole, amt=amt, roll=roll)


def fwd_of(turn):
    """리그 정면(-Y) 의 월드 방향 (x, y)."""
    return math.sin(turn), -math.cos(turn)


def gerald_up(S, state, x, y, face=0.0, z=0.0, lean=0.0):
    """제럴드를 펭귄처럼 세움 (목 쪽이 위, 가슴(분장 얼굴)이 face 방향). (x,y) = 대략 중심."""
    from mathutils import Euler, Vector
    m = Euler((0, 0, face), "XYZ").to_matrix() @ Euler((lean, 0, 0), "XYZ").to_matrix() @ \
        Euler((0, R(90), R(-90)), "XYZ").to_matrix()
    off = m @ Vector((0.0, 0.0, 0.11))          # 루트(바닥 중심) → 몸통 중심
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
    """t0 에서 한 번 끄덕 (도, + = 숙임)."""
    return deg * math.sin(math.pi * lin(t, t0, t0 + dur)) if t0 < t < t0 + dur else 0.0


# ====================================================================== 2막
# ---- c10: 체인 → 허니가 걸어와 경첩째 냉장고 문을 두 손으로 뜯어 벽에 기대 세움 → "봐! 자물쇠는 멀쩡해!" / "응."
ADELE_C10 = (1.12, -0.02)
HONEY_C10_IN = (1.15, 0.75)
HGRAB10 = (1.8, -0.3)          # 경첩 옆에 서서 -Y(문 쪽, 화면 오른쪽)를 보고 문 모서리를 잡음
HONEY_C10_END = (1.6, -1.12)
CAM_C10 = Cam((-0.5, -0.98, 0.78), (2.0, -0.34, 0.47), 22)   # (연출 검수) 아델이 왼쪽 끝에 잘림 → 뒤로 빼고 살짝 위에서
ENTER10, ARRIVE10, RIP10, DRAG10, TURN10, DRAG10B = 0.45, 1.6, 1.9, 2.05, 2.55, 3.0
L030, L031 = 3.05, 4.7


def c10_pose(S, t):
    base(S)
    _ensure(S)
    a, h = S.adele, S.honey
    fp = S.rig_set["fridge_door_pivot"]
    home_loc, home_rot = S.extra["fridge_home"]
    S.show(X(S, "p2_chain"), CHAIN_ON_DOOR, (0, 0, 0), parent=fp)
    gerald(S, "plain", (2.22, -0.92, 0.56), R(90))                 # 냉장고 가운데 선반
    pA = (home_loc[0] - 0.22, home_loc[1] + 0.05, home_loc[2] + 0.04)
    pB = (1.66, -1.38, 0.03)
    # ---- 냉장고 문
    if t < RIP10:
        fp.location, fp.rotation_euler = home_loc, home_rot
        if 0.05 < t < 0.5:   # 아델이 체인 '탁' → 문 덜컹
            fp.rotation_euler = (0, 0, R(-2) * math.sin(math.pi * lin(t, 0.05, 0.5)))
        if ARRIVE10 + 0.1 < t:      # 허니가 잡고 당김 → 덜컥덜컥
            fp.rotation_euler = (0, 0, R(-3) * abs(math.sin(t * 30)))
    elif t < DRAG10:          # 빠각! 경첩에서 떨어져 나옴
        u = back(lin(t, RIP10, RIP10 + 0.15), 2.0)
        fp.location = vlerp(home_loc, pA, u)
        fp.rotation_euler = (R(-4) * u, R(-6) * u, R(-10) * u)
    elif t < TURN10:          # 허니가 문을 밀고 앞쪽(-Y) 으로
        u = ease(lin(t, DRAG10, TURN10))
        loc = vlerp(pA, pB, u)
        fp.location = (loc[0], loc[1], loc[2] + 0.02 * abs(math.sin((t - DRAG10) * 14)))
        fp.rotation_euler = (R(-4) * (1 - u), R(-6) * (1 - u) + R(3) * math.sin(t * 16), R(-10) * (1 - u))
    else:                     # 툭 밀어 벽 쪽(+X) 에 기대 세움
        u = ease(lin(t, TURN10, DRAG10B))
        settle = R(2) * wobble(t, 5, 1, 9, DRAG10B) if t > DRAG10B else 0.0
        fp.location = vlerp(pB, FRIDGE_DOOR_LEAN[0], u)
        fp.rotation_euler = (0, FRIDGE_DOOR_LEAN[1][1] * u + settle, 0)
    door_c = (fp.location.x - 0.04, fp.location.y - 0.4, 0.85)
    # ---- 아델 (냉장고 앞, 카메라 쪽 3/4)
    to_cam = face_dir(-1.0, -0.45)
    S.place(a, ADELE_C10[0], ADELE_C10[1], to_cam)
    if t < 0.5:   # 체인 끝을 날개로 '탁' (냉장고 쪽으로 돌아 있다가)
        k = math.sin(math.pi * lin(t, 0.0, 0.5))
        S.place(a, ADELE_C10[0], ADELE_C10[1], face_dir(1.0, -0.4))
        HB.adele_flip(a, "r", 40 + 40 * k, 30 * k)
        HB.adele_flip(a, "l", 14)
        S.adele_body(tilt=R(10) * k)
        S.expr(a, {"angry": 0.6})
    elif t < RIP10:  # 돌아서 "체인이다! 못 열지?" — 허리에 손, 가슴 펴고
        k = back(lin(t, 0.5, 0.75))
        S.place(a, ADELE_C10[0], ADELE_C10[1], lerp(face_dir(1.0, -0.4), to_cam, k))
        HB.adele_pose_hands_on_hips(a, ease(lin(t, 0.6, 0.85)))
        a.head.rotation_euler.z += R(8) * math.sin(t * 5)
        S.expr(a, {"smug": 1.0})
    elif t < L030:  # 빠각 — 굳음. 고개만 문을 따라감
        S.expr(a, {"wide": 1.0})
        S.adele_body(lift=hop(t, RIP10, 0.25, 0.06), tilt=R(-6))
        HB.adele_flip(a, "l", 55, 20)
        HB.adele_flip(a, "r", 55, 20)
        HB.look_at(a, door_c, ease(lin(t, RIP10 + 0.1, RIP10 + 0.4)))
    else:           # 날개로 문(화면 오른쪽)을 가리키며 의기양양 → 카메라
        pt = back(lin(t, L030, L030 + 0.22))
        HB.adele_pose_point(a, "r", door_c, pt, look=False)
        HB.adele_pose_hands_on_hips(a, 0.0)
        HB.adele_flip(a, "l", 20)
        S.adele_body(tilt=R(-12) * pt, lift=hop(t, L030, 0.25, 0.05))
        HB.look_at(a, door_c, 1.0 - ease(lin(t, L030 + 0.6, L030 + 0.9)))
        S.expr(a, {"smug": 0.7, "wide": 0.3})
        if t > L031:   # '응.' 에 만족스럽게 끄덕
            a.head.rotation_euler.x += R(nod(t, L031 + 0.1, 0.35, 12))
            S.expr(a, {"smug": 1.0})
    # ---- 허니
    S.expr(h, {"deadpan": 1.0})
    grab_turn = face_dir(0.0, -1.0)
    if t < ENTER10:
        h.root.location = S.OFF
    elif t < ARRIVE10:   # 체인은 쳐다보지도 않고 경첩 쪽으로 걸어옴
        HB.walk(S, h, HONEY_C10_IN, HGRAB10, ENTER10, ARRIVE10, t, turn_to=grab_turn)
    elif t < DRAG10:     # 문 모서리를 두 손으로 잡고 확 당김
        S.place(h, HGRAB10[0], HGRAB10[1], grab_turn)
        g = ease(lin(t, ARRIVE10, ARRIVE10 + 0.15))
        yank = back(lin(t, RIP10, RIP10 + 0.15), 2.0)
        HB.lean(h, 1.0, 6 * g - 22 * yank)
        h.root.location.y += 0.06 * yank
        jig = 0.012 * math.sin(t * 30) * (t < RIP10)
        ex = fp.location.x
        ey = fp.location.y + 0.02
        paw_to(h, "l", (ex - 0.06, ey, 0.4 + jig), amt=g)
        paw_to(h, "r", (ex + 0.03, ey, 0.43 + jig), amt=g)
        HB.head(h, up=-6)
    elif t < TURN10 + 0.15:   # 문을 안고 밀며 걸어감 (-Y)
        piv = fp.location
        S.place(h, piv.x - 0.02, piv.y + 0.21, grab_turn)
        HB.step_cycle(h, (t - DRAG10) * 2 * math.pi * 2.4, 12, 0)
        paw_to(h, "l", (piv.x - 0.08, piv.y + 0.0, 0.42))
        paw_to(h, "r", (piv.x + 0.02, piv.y + 0.0, 0.45))
    else:   # 마지막에 한 손으로 툭 → 돌아서 카메라 → 팔짱 "응."
        S.place(h, HONEY_C10_END[0], HONEY_C10_END[1],
                lerp(grab_turn, face_dir(-1.0, -0.35), ease(lin(t, DRAG10B, DRAG10B + 0.4))))
        push = math.sin(math.pi * lin(t, TURN10 + 0.15, DRAG10B))
        HB.arm(h, "r", 70 * push, -10 * push, 10, amt=push)
        HB.arms_crossed(h, HB.env(t, DRAG10B + 0.35, None))
        if t > DRAG10B + 0.4:
            HB.look_at(h, CAM_C10.loc, 0.35)
        h.neck.rotation_euler.x += R(nod(t, L031, 0.4, 9))


# ---- c11: 제럴드를 물고 대롱대롱 (커피 테이블)
G11 = (-0.74, 0.62)            # 테이블 위 (드럼스틱 = +X, 테이블 오른쪽 끝 너머로 삐죽)
G11_UP = (-0.67, 0.58)         # 아델이 들어 올린 자리
G11_ROT = R(-22)
ADELE_C11 = (-0.98, 0.78)
HONEY_C11 = (-0.3, 0.48)
CAM_C11 = Cam((-0.55, -1.45, 0.8), (-0.62, 0.6, 0.66), 28)
LIFT0, LIFT1, TWIST0, POP = 0.45, 0.8, 2.6, 3.35


def _g11_tip(gx, gy, gz, rz):
    return (gx + 0.185 * math.cos(rz), gy + 0.185 * math.sin(rz), gz + 0.085)


def c11_pose(S, t):
    base(S)
    _ensure(S)
    a, h = S.adele, S.honey
    S.expr(h, {"deadpan": 1.0})
    # ---- 제럴드
    rz = G11_ROT
    if t < LIFT0:
        gx, gy, gz, grot = G11[0], G11[1], TABLE_Z, (0, 0, rz)
    else:
        up = back(lin(t, LIFT0, LIFT1), 1.4)
        shake = 0.07 * math.sin((t - LIFT1) * 2 * math.pi * 2.6) if LIFT1 < t < TWIST0 else 0.0
        twist = R(25) * math.sin((t - TWIST0) * 2 * math.pi * 2.2) * lin(t, TWIST0, POP) if TWIST0 < t < POP + 0.2 else 0.0
        gx = lerp(G11[0], G11_UP[0], up)
        gy = lerp(G11[1], G11_UP[1], up)
        gz = TABLE_Z + 0.42 * up + shake
        if t > POP:
            gz += 0.06 * wobble(t, 4, 1, 6, POP)
        rz = G11_ROT + twist
        grot = (R(6) * up, 0, rz)
    gerald(S, "plain", (gx, gy, gz), rot=grot)
    # ---- 아델 (흥분해서 테이블 위로 올라감)
    S.place(a, ADELE_C11[0], ADELE_C11[1], face_dir(0.35, -1.0), TABLE_Z)
    if t < LIFT0:
        S.expr(a, {"shock": 1.0})
        S.adele_body(tilt=R(20) * ease(lin(t, 0.15, 0.4)))
        HB.adele_flip(a, "l", 50, 25)
        HB.adele_flip(a, "r", 50, 25)
    else:
        up = back(lin(t, LIFT0, LIFT1), 1.4)
        # 오른날개(화면 오른쪽)로 제럴드 밑을 받치고 왼날개는 옆으로 쫙 (역도 자세)
        _sv = math.sin((t - LIFT1) * 2 * math.pi * 2.6) if LIFT1 < t < TWIST0 else 0.0
        HB.adele_flip(a, "l", 50 + 70 * up, 10)
        HB.adele_flip(a, "r", 55 + 60 * up + 18 * _sv, 25 * up)
        a.head.rotation_euler = (R(-15) * up, 0, R(20) * up)
        sh = 0.05 * _sv
        S.adele_body(lift=max(0.0, sh), tilt=R(-6) * up)
        S.expr(a, {"angry": 1.0})
        if TWIST0 < t < POP + 0.2:      # 온몸 비틀기
            a.root.rotation_euler.z += R(22) * math.sin((t - TWIST0) * 2 * math.pi * 2.2) * lin(t, TWIST0, POP)
        if t > POP + 0.2:
            S.expr(a, {"smug": 0.7, "angry": 0.3})
            HB.adele_flip(a, "l", 30)
    # ---- 허니
    PROF = face_dir(-1.0, -0.45)        # 제럴드 쪽(-X) + 카메라 쪽 3/4
    tip = _g11_tip(gx, gy, gz, rz)
    if t < LIFT0:      # 테이블 옆에 서서 몸을 숙여 드럼스틱 끝을 '빠각'
        bite = ease(lin(t, 0.0, 0.15))
        S.place(h, HONEY_C11[0], HONEY_C11[1], PROF)
        HB.lean(h, 1.0, 26 * bite)
        HB.head(h, up=10 * bite)
        jp = jaw_tip(h)
        h.root.location.x += tip[0] - jp.x
        h.root.location.y += tip[1] - jp.y
        HB.arm(h, "l", 25, 20, 40)
        HB.arm(h, "r", 25, 20, 40)
        S.talk_override(h, 0.7 * (1 - bite))
    elif t < POP:      # 공중에 매달림 + 진자 흔들림 (무표정)
        u = ease(lin(t, LIFT0, LIFT1))
        sw = R(9) * math.sin((t - LIFT0) * 2 * math.pi * 1.3) * (1.0 if t < TWIST0 else 1.8)
        honey_hang(S, tip, PROF, t, swing=sw, up=lerp(10, 40, u), kick=u)
        S.talk_override(h, 0.05 if 1.2 < t < 2.3 else 0.0)        # 문 채로 웅얼
    else:              # 뽁 → 바닥에 툭 (두 발로 착지) → 카메라 보고 무표정
        u = lin(t, POP, POP + 0.34)
        land = (tip[0] + 0.1, tip[1] - 0.06)
        if u < 1:
            p = honey_hang(S, tip, PROF, t, up=40 - 30 * u, kick=1.0)
            p.z = max(0.0, p.z - 0.6 * u * u)
            HB.arm(h, "l", 60 * u, 40 * u, 20)
            HB.arm(h, "r", 60 * u, 40 * u, 20)
        else:
            sq = 1 - 0.18 * math.sin(math.pi * lin(t, POP + 0.34, POP + 0.52)) if t < POP + 0.52 else 1.0
            S.place(h, land[0], land[1], lerp(PROF, face_dir(-0.25, -1.0), ease(lin(t, POP + 0.7, POP + 1.0))))
            h.root.scale = (1 / sq ** 0.5, 1 / sq ** 0.5, sq)
            HB.lean(h, 1.0, 14 * (1 - sq) / 0.18)
            HB.hands_on_hips(h, HB.env(t, POP + 0.8, None))


# ---- c12: 조약돌 속 채우기 (테이블 위의 아델 교수님 + 래리)
G12 = (-0.9, 0.8)
ADELE_C12 = (-1.33, 0.8)
LARRY_C12 = (-0.42, 0.33)
PILE = [(-1.3 + 0.035 * (i % 3), 0.57 + 0.035 * (i // 3) + 0.012 * (i % 2)) for i in range(9)]
STUFF = [2.1, 2.35, 2.6, 3.55]     # 조약돌 넣는 시각
CAVITY = (G12[0] - 0.26, G12[1], TABLE_Z + 0.1)
CAM_C12 = Cam((-0.85, -1.15, 0.8), (-0.87, 0.6, 0.58), 23)
L034, L035, L036 = 2.2, 4.1, 6.35


def c12_pose(S, t):
    base(S)
    _ensure(S)
    a, L = S.adele, S.larry
    gerald(S, "plain", (G12[0], G12[1], TABLE_Z), 0.0)
    for i, (px, py) in enumerate(PILE):
        k = len(PILE) - 1 - i
        if k < len(STUFF):
            t0 = STUFF[k]
            if t > t0 + 0.22:
                continue
            if t > t0 - 0.06:   # 부리로 집어 구멍에 쏙
                u = ease(lin(t, t0 - 0.06, t0 + 0.2))
                p = vlerp((px, py, TABLE_Z), CAVITY, u)
                S.show(X(S, f"pebbles_{i}"), (p[0], p[1], p[2] + 0.1 * math.sin(math.pi * u)))
                continue
        S.show(X(S, f"pebbles_{i}"), (px, py, TABLE_Z))
    # 아델 (테이블 위 강단)
    S.place(a, ADELE_C12[0], ADELE_C12[1], face_dir(0.25, -1.0), TABLE_Z)
    peck = 0.0
    for t0 in STUFF:
        if t0 - 0.12 < t < t0 + 0.2:
            peck = max(peck, math.sin(math.pi * lin(t, t0 - 0.12, t0 + 0.2)))
    if peck > 0:
        S.place(a, ADELE_C12[0], ADELE_C12[1], face_dir(0.9, -0.5), TABLE_Z)
        S.adele_body(tilt=R(35) * peck)
    if t < 2.0:          # 교수처럼 "새는 원래 돌을 삼켜. 소화용!" — 날개 검지 들고 강의
        lect = back(lin(t, 0.15, 0.35))
        HB.adele_pose_point(a, "r", None, lect, local_dir=(0.45, -0.35, 0.85))
        HB.adele_flip(a, "l", 15)
        a.head.rotation_euler = (R(-8) * lect, 0, R(8) * math.sin(t * 3))
        if 1.45 < t:     # "소화용!" 폭발
            k = back(lin(t, 1.45, 1.6))
            HB.adele_flip(a, "l", 25 + 95 * k, 10)
            HB.adele_flip(a, "r", 25 + 95 * k, 10)
            S.adele_body(lift=hop(t, 1.45, 0.25, 0.05))
        S.expr(a, {"smug": 0.6, "angry": 0.4 if t > 1.45 else 0.0})
    elif t < L035 + 0.3:  # 넣고 토닥 + "돌 든 새는 아무도 못 먹어." (뿌듯하게 허리에 손)
        S.expr(a, {"smug": 1.0})
        if peck <= 0:
            HB.adele_pose_hands_on_hips(a, HB.env(t, 2.85, 3.45, 0.15) + HB.env(t, 3.85, None, 0.15))
        if 3.75 < t < 4.2:
            S.place(a, ADELE_C12[0], ADELE_C12[1], face_dir(0.9, -0.5), TABLE_Z)
            FL(a.flip_r, (R(-40), R(30 + 25 * abs(math.sin(t * 18))), 0))
    elif t < L036 - 0.4:  # 래리 "오, 속 재료. 맛있겠다." → 아델 굳음, 고개만 래리 쪽 (더블테이크)
        S.expr(a, {"wide": 1.0})
        a.head.rotation_euler = (0, 0, R(-45) * back(lin(t, L035 + 0.9, L035 + 1.1)))
        HB.adele_pose_hands_on_hips(a, 1.0 - ease(lin(t, L035 + 0.9, L035 + 1.1)))
        flips_rest(a, 15 * ease(lin(t, L035 + 0.9, L035 + 1.1)))
    else:                 # 천천히 카메라로 — "……이 나라 미쳤어." (어깨 축)
        k = ease(lin(t, L036 - 0.4, L036))
        a.head.rotation_euler = (0, 0, R(-45) * (1 - k))
        S.place(a, ADELE_C12[0], ADELE_C12[1], lerp(face_dir(0.25, -1.0), face_dir(0.05, -1.0), k), TABLE_Z)
        S.expr(a, {"deadpan": 1.0})
        HB.adele_pose_shrug(a, 0.5 * ease(lin(t, L036 + 0.2, L036 + 0.6)))
    # 래리: 테이블 오른쪽 앞에 두 발로 서서, 몸을 숙여 킁킁 → 배 문지름
    S.L.larry_pose(L, "upright")
    lean = ease(lin(t, L035 - 0.1, L035 + 0.25)) * (1 - ease(lin(t, L036 - 0.6, L036 - 0.2)))
    S.place(L, LARRY_C12[0] - 0.08 * lean, LARRY_C12[1], face_dir(-1.0, -0.35))
    L.root.rotation_euler.x = R(16) * lean
    if t > L035 - 0.1:
        rub = math.sin(t * 12) * lin(t, L035 + 0.9, L035 + 1.1)
        larry_arms(S, l=(25 + 12 * rub, 0, 25), r=(25 - 12 * rub, 0, 25))
    else:
        larry_arms(S, l=(10, 0, 0), r=(10, 0, 0))
    if t > L036 - 0.2:   # 순수한 얼굴로 카메라
        L.neck.rotation_euler.z += R(-30) * ease(lin(t, L036 - 0.2, L036 + 0.1))


# ---- c13: 매직으로 펭귄 분장 → 나란히
G13 = (-0.95, 0.75)
ADELE_C13 = (-1.22, 0.74)
LARRY_C13 = (-0.42, 0.33)
CAM_C13_INS = Cam((-0.78, 0.18, 0.95), (-0.97, 0.72, 0.5), 32)
CAM_C13 = Cam((-0.72, -1.12, 0.76), (-0.73, 0.62, 0.6), 23)   # (연출 검수) 래리 오른쪽 잘림 → 오른쪽으로, 약간 넓게
INS13, PAINT13, L038, SNAP13, L039 = 1.2, 0.8, 2.85, 4.6, 4.7


def c13_pose(S, t):
    base(S)
    _ensure(S)
    a, L = S.adele, S.larry
    if t < INS13:   # 인서트: 매직 쓱쓱 (부리에 문 매직)
        gerald(S, "plain" if t < PAINT13 else "paint", (G13[0], G13[1], TABLE_Z), R(-15))
        S.place(a, G13[0] - 0.08, G13[1] + 0.3, face_dir(0.2, -1.0), TABLE_Z)
        S.adele_body(tilt=R(40))
        zig = math.sin(t * 26)
        a.head.rotation_euler = (R(15), 0, R(18) * zig)
        a.root.location.x += 0.05 * math.sin(t * 9)
        S.show(X(S, "marker"), (0.0, -0.06, -0.012), (R(100), 0, 0), parent=a.head)
        S.expr(a, {"angry": 0.8})
        return
    # 투샷: 아델과 세운 제럴드 (같은 차렷 자세) + 래리
    gerald_up(S, "paint", G13[0] + 0.1, G13[1], face=R(-6), z=TABLE_Z)
    S.place(a, ADELE_C13[0], ADELE_C13[1], face_dir(0.05, -1.0), TABLE_Z)
    S.place(L, LARRY_C13[0], LARRY_C13[1], face_dir(-1.0, -0.3))
    S.L.larry_pose(L, "upright")
    if t < L038:   # "이제 얘도 아델리펭귄이다." — 짠! 하고 제럴드를 소개
        pose = back(lin(t, INS13 + 0.05, INS13 + 0.3))
        HB.adele_pose_point(a, "r", (G13[0] + 0.1, G13[1], TABLE_Z + 0.3), pose, look=False)
        HB.adele_flip(a, "l", 10 + 22 * pose)
        S.expr(a, {"smug": 1.0})
        a.head.rotation_euler = (R(-10) * pose, 0, R(8) * pose)
    elif t < SNAP13:  # 래리 "펭귄은 몇 도에 구워?" (턱 톡톡, 악의 0) — 아델 차렷 자세로 뿌듯
        S.expr(a, {"smug": 0.6})
        flips_rest(a, 10)
        larry_arms(S, r=(70 + 6 * math.sin(t * 14), 0, -15))
        L.neck.rotation_euler.x += R(-8)
    else:          # 고개 휙 → "덤벼!!"
        snap = back(lin(t, SNAP13, SNAP13 + 0.15), 2.5)
        S.place(a, ADELE_C13[0], ADELE_C13[1], lerp(face_dir(0.05, -1.0), face_dir(1.0, -0.4), snap), TABLE_Z)
        S.expr(a, {"angry": 1.0})
        flap(S, t, 8, 60 * (1 - ease(lin(t, 5.6, 6.0))), 40)
        S.adele_body(tilt=R(-14) * snap, lift=hop(t, L039, 0.3, 0.1))
        a.head.rotation_euler = (R(-15) * snap, 0, 0)
        recoil = back(lin(t, L039, L039 + 0.2))
        larry_arms(S, l=(60 * recoil, 0, -30 * recoil), r=(60 * recoil, 0, -30 * recoil))
        S.place(L, LARRY_C13[0] + 0.06 * recoil, LARRY_C13[1] - 0.02 * recoil, face_dir(-1.0, -0.3))
        L.root.rotation_euler.x = R(-10) * recoil


def c13_cam(S, t):
    return CAM_C13_INS if t < INS13 else CAM_C13


# ---- c14: 소파에 앉아 무릎 위 냅킨에 "조용함" → 화면 밖 꽈아아악 → 2초 정지 → "(희망 사항)"
HONEY_C14 = (-1.0, 1.6)
SEAT_Z = 0.45
W3_AT, FREEZE, BACK14, WISH_AT = 1.2, 1.5, 3.6, 4.1


def _lap(h, dy=-0.19, dz=0.085):
    from mathutils import Vector
    return HB.world_matrix(h.hips) @ Vector((0.0, dy, dz))


def c14_pose(S, t):
    base(S)
    _ensure(S)
    h = S.honey
    turn = face_dir(0.12, -1.0)
    HB.sit_at(S, h, HONEY_C14[0], HONEY_C14[1], SEAT_Z, turn)
    S.expr(h, {"deadpan": 1.0})
    HB.lean(h, 1.0, 10)
    parts = ["w1", "w2"]
    if t > W3_AT: parts.append("w3")
    if t > WISH_AT: parts.append("wish")
    lap = _lap(h)
    S.extra["p2_nap14"] = tuple(lap)
    napkin(S, tuple(lap), (R(-18), 0, turn), parts)
    # 왼손은 냅킨 모서리를 누르고, 오른손(크레용)으로 끄적
    fx, fy = fwd_of(turn)
    rx, ry = -fy, fx                     # 오른쪽 (+X 리그)
    paw_to(h, "l", (lap.x - 0.07 * rx + 0.04 * fx, lap.y - 0.07 * ry + 0.04 * fy, lap.z + 0.03))
    writing = t < FREEZE or (BACK14 < t)
    sc = math.sin(t * 22) * writing
    wy = -0.02 if t < FREEZE else -0.065
    px = lap.x + (0.03 + 0.03 * sc) * rx + wy * fx
    py = lap.y + (0.03 + 0.03 * sc) * ry + wy * fy
    paw_to(h, "r", (px, py, lap.z + 0.045), pole=(1.0, 0.2, -0.4))
    HB.hold(h, "r", X(S, "crayon"), (0.0, -0.01, -0.02), (R(160), 0, 0))
    DIP = 22.0
    if t < FREEZE:   # 머리 숙여 끄적끄적
        HB.head(h, up=-DIP * ease(lin(t, 0.0, 0.2)), turn=4 * math.sin(t * 20))
    elif t < BACK14:   # 그대로 굳음 (2초). 끝에 눈만 화면 밖(현관 쪽)으로 → 다시 냅킨
        side = ease(lin(t, 2.5, 2.8)) * (1 - ease(lin(t, 3.25, 3.5)))
        HB.head(h, up=-DIP + 18 * side, turn=-35 * side)
    else:              # 작게 덧붙임
        HB.head(h, up=-DIP + 4 * ease(lin(t, WISH_AT, WISH_AT + 0.3)))


def c14_cam(S, t):
    n = S.extra.get("p2_nap14", (-0.99, 1.47, 0.56))
    if FREEZE + 0.2 < t < BACK14:
        return Cam((n[0] + 0.12, n[1] - 0.95, n[2] + 0.36), (n[0], n[1] + 0.12, n[2] + 0.3), 40, 2.8, (n[0], n[1] + 0.1, n[2] + 0.35))
    return Cam((n[0] + 0.02, n[1] - 0.42, n[2] + 0.5), (n[0], n[1] + 0.02, n[2] + 0.02), 36)


# ---- c15: 오븐 연기 → 화재경보 → 허니가 래리 머리 밟고 경보기를 먹음
LARRY_C15 = (2.3, 0.52)
COUNTER_Z = 0.94
CAM_C15_K = Cam((0.85, -0.85, 1.25), (2.15, 0.3, 1.42), 26)
CAM_C15_UP = Cam((0.8, -0.9, 1.45), (1.7, 0.15, 2.45), 26)
CAM_C15_CU = Cam((1.35, -0.45, 1.65), (2.25, 0.55, 1.62), 34)
HOP15, JUMP0, CLAMP, RIPOFF, CU15 = 0.85, 1.25, 1.6, 1.95, 2.3
L041, L042, BEEP15 = 2.4, 3.75, 4.85
H15_FLOOR = (1.78, 0.32)


def c15_pose(S, t):
    base(S, smoke_det=False)
    _ensure(S)
    fridge_door_leaning(S)
    L, h = S.larry, S.honey
    ex = S.extra
    det = X(S, "smoke_det")
    if t > 0.15:   # 오븐 켬 → 연기 퐁
        ex["oven_glow"].inputs["Emission Strength"].default_value = 6.0 * ease(lin(t, 0.15, 0.45))
    if t > 0.4:
        pop = back(lin(t, 0.4, 0.6))
        S.show(X(S, "smoke"), (OVEN_POS[0] - 0.2, OVEN_POS[1], OVEN_POS[2] + 0.3 + 0.3 * lin(t, 0.4, 2.5)), (0, 0, t),
               scale=0.6 * pop + 0.6 * lin(t, 0.6, 3.0))
    if 0.65 < t < RIPOFF + 0.1 or t > CU15:   # LED 깜빡
        ex["smoke_led"].inputs["Emission Strength"].default_value = 40.0 if (t * 2) % 1.0 < 0.5 else 0.0
    # 래리 (카운터 위)
    S.place(L, LARRY_C15[0], LARRY_C15[1], face_dir(-0.3, -1.0), COUNTER_Z)
    S.L.larry_pose(L, "upright")
    lsq = 1.0
    if t < 0.45:   # 노브 돌림
        larry_arms(S, r=(55, 0, -25 * ease(lin(t, 0.05, 0.35))))
    elif t < JUMP0:  # 위를 봄 (경보)
        L.neck.rotation_euler.x += R(-30) * ease(lin(t, 0.7, 0.95))
        larry_arms(S, l=(20, 0, 0), r=(20, 0, 0))
        if t > HOP15 + 0.28:
            lsq = 1 - 0.18 * ease(lin(t, HOP15 + 0.28, HOP15 + 0.36))
    elif t < CU15:
        L.neck.rotation_euler.x += R(-35)
        larry_arms(S, l=(20, 0, 0), r=(20, 0, 0))
        lsq = 0.88
    else:
        lsq = 0.82
    head_top = (LARRY_C15[0], LARRY_C15[1] + 0.03, COUNTER_Z + 0.4 * lsq - 0.02)
    # 허니
    S.expr(h, {"deadpan": 1.0})
    hturn = face_dir(-0.4, -1.0)
    if t < HOP15 - 0.3:
        h.root.location = S.OFF
    elif t < HOP15:   # 화면 아래에서 웅크림
        S.place(h, H15_FLOOR[0], H15_FLOOR[1], hturn)
        HB.lean(h, ease(lin(t, HOP15 - 0.3, HOP15)), 25)
    elif t < JUMP0:   # 바닥에서 래리 머리 위로 폴짝 (두 발 착지, 팔 벌려 균형)
        u = lin(t, HOP15, HOP15 + 0.3)
        if u < 1:
            p = vlerp((H15_FLOOR[0], H15_FLOOR[1], 0.0), head_top, ease(u))
            S.place(h, p[0], p[1], hturn, p[2] + hop(t, HOP15, 0.3, 0.35))
            HB.sit(h, 0.5 * math.sin(math.pi * u))
            HB.arm(h, "l", 120, 30, 20)
            HB.arm(h, "r", 120, 30, 20)
        else:
            S.place(h, head_top[0], head_top[1], hturn, head_top[2])
            wob = wobble(t, 4, 1, 4, HOP15 + 0.3)
            HB.arm(h, "l", 70, 60 + 20 * wob, 10)
            HB.arm(h, "r", 70, 60 - 20 * wob, 10)
            h.root.rotation_euler.y = R(8) * wob
            HB.lean(h, ease(lin(t, JUMP0 - 0.15, JUMP0)), 25)   # 웅크렸다가
    elif t < CU15:    # 천장으로 발사 → 경보기를 물고 매달림 → 뜯겨 떨어짐
        DT = (SMOKE_DET_HOME[0], SMOKE_DET_HOME[1] - 0.02, SMOKE_DET_HOME[2] - 0.05)
        if t < CLAMP:
            u = lin(t, JUMP0, CLAMP)
            uu = 1 - (1 - u) ** 2
            jz = lerp(head_top[2] + 0.5, DT[2], uu)
            honey_hang(S, (lerp(head_top[0], DT[0], uu), lerp(head_top[1], DT[1], uu), jz), hturn, t, up=30, kick=0.5)
            HB.arm(h, "l", 170, 20, 10)
            HB.arm(h, "r", 170, 20, 10)
            S.talk_override(h, 0.9)
        elif t < RIPOFF:
            sw = R(14) * math.sin((t - CLAMP) * 2 * math.pi * 1.6)
            honey_hang(S, DT, hturn, t, swing=sw, up=40)
        else:
            u = lin(t, RIPOFF, RIPOFF + 0.35)
            honey_hang(S, (DT[0], DT[1], DT[2] - 2.2 * u * u), hturn, t, swing=R(25) * u, up=40 - 30 * u)
            HB.arm(h, "l", 150, 40, 10)
            HB.arm(h, "r", 150, 40, 10)
    else:             # 클로즈업: 래리 머리 위에 서서 경보기를 두 손으로 들고 우적우적
        S.place(h, head_top[0], head_top[1], face_dir(-0.55, -1.0), head_top[2])
        chewing = (t < L042 - 0.05) or (L042 + 0.95 < t)
        if chewing:
            S.talk_override(h, 0.35 * max(0.0, math.sin((t - CU15) * 11)))
        hic = math.sin(math.pi * lin(t, BEEP15 - 0.05, BEEP15 + 0.15)) if BEEP15 - 0.05 < t < BEEP15 + 0.15 else 0.0
        h.root.location.z += 0.035 * hic           # 뱃속 '삡' 딸꾹
        L.root.scale = (1.08, 1.08, lsq - 0.03 * hic)
        if t > BEEP15:   # 자기 배를 내려다봄 + 배에 손
            k = ease(lin(t, BEEP15 + 0.1, BEEP15 + 0.4))
            HB.head(h, up=-25 * k)
            for s in ("l", "r"):
                HB.reach(h, s, (HB._sx(s) * 0.06, -0.11, 0.1), pole=(1.0, 0.5, -0.3), amt=k)
    # 래리 스쿼시 / 항의
    if t >= CU15:
        L.neck.rotation_euler.x += R(12)
        if L041 - 0.1 < t < L042:   # 눌린 채 항의 (팔 허우적)
            k = abs(math.sin(t * 7))
            larry_arms(S, l=(80 + 20 * k, 0, -30), r=(80 + 20 * (1 - k), 0, -30))
        else:
            larry_arms(S, l=(30, 0, 0), r=(30, 0, 0))
    if lsq < 1.0:
        L.root.scale = (1.0 + (1 - lsq) * 0.45, 1.0 + (1 - lsq) * 0.45, L.root.scale.z if t >= CU15 else lsq)
    # 경보기
    if t < RIPOFF:
        S.show(det, SMOKE_DET_HOME)
        if CLAMP < t < RIPOFF:
            det.location.z -= 0.012 * abs(math.sin(t * 30))
    elif t < CU15:
        S.show(det, (0.0, -0.08, -0.02), (R(90), 0, 0), parent=h.jaw)
    else:
        jp = jaw_tip(h)
        if t < BEEP15:   # 두 손으로 경보기를 입에 (샌드위치처럼)
            for s, dx in (("l", -0.04), ("r", 0.04)):
                HB.reach(h, s, HB._hips_local(h, (jp.x + dx, jp.y - 0.02, jp.z - 0.05)), pole=(1.0, 0.4, -0.6))
        S.show(det, (0.0, -0.05, 0.0), (R(75), R(15), 0), parent=h.jaw, scale=0.8 if t < 3.3 else 0.55)


def c15_cam(S, t):
    if t < JUMP0 + 0.08:
        return CAM_C15_K
    if t < CU15:
        return CAM_C15_UP
    return CAM_C15_CU


# ---- c16: "Hey! 이 냄새 뭐야!" → 제럴드 썰매로 창밖 탈출
ADELE_C16 = (0.78, 0.75)
CAM_C16_A = Cam((0.35, -0.6, 0.78), (0.95, 1.4, 0.55), 26)
CAM_C16_B = Cam((-0.2, 1.1, 0.75), (1.2, 2.45, 0.6), 28)   # 뒤에서 보던 썰매를 3/4 옆모습으로
DECIDE, SLAM, SLIDE0, LAUNCH, LAND, GONE = 1.6, 1.95, 2.25, 2.95, 3.35, 3.85


def c16_pose(S, t):
    base(S, window=1.0)
    _ensure(S)
    a = S.adele
    fwd_turn = face_dir(1.12 - ADELE_C16[0], 1.82 - ADELE_C16[1])
    S.show(X(S, "smoke"), (1.7, 0.35, 1.2 + 0.1 * math.sin(t)), (0, 0, t * 0.3), scale=1.6)   # 연기가 스멀스멀
    if t < SLAM:   # 제럴드(세워 둠)를 안고 현관 쪽을 보며 굳음 → 휙
        door_look = face_dir(-1.0, -0.4)
        S.place(a, ADELE_C16[0], ADELE_C16[1], door_look)
        gerald_up(S, "paint", ADELE_C16[0] - 0.15, ADELE_C16[1] - 0.12, face=door_look, lean=R(6))
        FL(a.flip_l, (R(-20), R(-30), R(50)))
        FL(a.flip_r, (R(-20), R(30), R(-50)))
        S.expr(a, {"wide": 1.0})
        a.head.rotation_euler = (0, 0, R(-30) * back(lin(t, 0.25, 0.45)))
        if t > DECIDE:
            S.place(a, ADELE_C16[0], ADELE_C16[1], lerp(door_look, fwd_turn, ease(lin(t, DECIDE, DECIDE + 0.25))))
            S.expr(a, {"angry": 1.0})
            a.head.rotation_euler = (0, 0, 0)
        return
    if t < SLIDE0:   # 제럴드 바닥에 쿵 → 배 깔고 엎드림
        k = ease(lin(t, SLAM, SLIDE0))
        fx, fy = math.sin(fwd_turn), -math.cos(fwd_turn)
        S.show(X(S, "gerald_paint"), (ADELE_C16[0] + 0.3 * fx, ADELE_C16[1] + 0.3 * fy, 0.0), (0, 0, fwd_turn + R(90)))
        S.place(a, ADELE_C16[0], ADELE_C16[1], fwd_turn)
        S.adele_body(tilt=R(90) * k * k, lift=(0.13 + 0.19) * k + hop(t, SLAM, 0.3, 0.12))
        FL(a.flip_l, (0, R(-60) * k, 0))
        FL(a.flip_r, (0, R(60) * k, 0))
        S.expr(a, {"angry": 1.0})
        return
    if t < LAUNCH:     # 미끄러짐 (가속)
        u = lin(t, SLIDE0, LAUNCH) ** 1.6
        feet = vlerp(ADELE_C16, (1.12, 1.82), u)
        z, heading = 0.0, fwd_turn
    elif t < LAND:     # 라디에이터 넘어 창밖으로 점프
        u = lin(t, LAUNCH, LAND)
        feet = vlerp((1.12, 1.82), (1.18, 2.9), u)
        z = lerp(0.0, 0.13, u) + 1.05 * math.sin(math.pi * u) * (1 - 0.25 * u)
        heading = fwd_turn
    else:              # 비상계단 위에서 오른쪽(+X)으로 쭉
        u = lin(t, LAND, GONE)
        feet = vlerp((1.18, 2.9), (2.6, 3.0), u * u)
        z = 0.13
        heading = lerp(fwd_turn, face_dir(1.0, 0.05), ease(lin(t, LAND, LAND + 0.25)))
    S.place(a, feet[0], feet[1], heading, z)
    S.adele_body(tilt=R(90), lift=0.13 + 0.19)
    fx, fy = math.sin(heading), -math.cos(heading)      # 로컬 -Y(앞) 의 월드 방향
    S.show(X(S, "gerald_paint"), (feet[0] + 0.3 * fx, feet[1] + 0.3 * fy, z), (0, 0, heading + R(90)))
    FL(a.flip_l, (0, R(-70), 0))
    FL(a.flip_r, (0, R(70), 0))
    a.head.rotation_euler = (R(-50), 0, 0)
    S.expr(a, {"angry": 0.7, "wide": 0.3})


def c16_cam(S, t):
    if t < SLIDE0:
        return CAM_C16_A
    return cam_blend(CAM_C16_A, CAM_C16_B, ease(lin(t, SLIDE0, LAUNCH + 0.1)))


# ====================================================================== 클라이맥스: 옥상 (밤)
def RO(x, y, z=0.0):
    return (x + ROOF_OFF[0], y + ROOF_OFF[1], z + ROOF_OFF[2])


GR = (0.42, 1.72)     # 세운 제럴드 (로컬, ROOF_OFF 더하기 전)
AR = (0.72, 1.78)     # 아델
LR = (1.32, 1.5)      # 래리 멈추는 곳
GLY = (0.40, 1.64)    # 눕힌 제럴드
CAM_R_WIDE = Cam(RO(0.35, -1.3, 0.95), RO(-0.8, 3.5, 1.75), 22)
CAM_R_HUDDLE = Cam(RO(0.62, 0.55, 0.5), RO(0.57, 1.75, 0.36), 34, 3.2, RO(0.57, 1.75, 0.38))
CAM_R_TWO = Cam(RO(0.95, -0.25, 0.58), RO(0.95, 1.65, 0.4), 25)


def roof_cast(S, gerald_state=None):
    S.place(S.adele, *RO(*AR)[:2], face_dir(-0.25, -1.0))
    if gerald_state:
        gerald(S, gerald_state, RO(GLY[0], GLY[1]), R(-10))


# ---- c17: 와이드 (물탱크·스카이라인) → 붙어 있는 아델과 제럴드
W17, L046, WIND17 = 1.4, 2.25, 3.75


def c17_pose(S, t):
    base(S, where="roof")
    _ensure(S)
    a = S.adele
    gerald_up(S, "paint", *RO(*GR)[:2], face=R(14), lean=R(3) * math.sin(t * 1.3))
    S.place(a, *RO(GR[0] + 0.26, GR[1] + 0.04)[:2], face_dir(-0.2, -1.0))
    a.root.rotation_euler.y = R(-8)   # 제럴드 쪽으로 기댐
    FL(a.flip_l, (R(-20), R(-30), R(55)))      # 제럴드를 감싸 안음
    FL(a.flip_r, (0, R(15), 0))
    S.expr(a, {"smug": 0.6} if t < 0.5 else {"sleepy": 0.75})
    a.head.rotation_euler = (R(-6), 0, R(12))
    if 0.5 < t < L046:   # "여기 춥지? 남극 같지?" — 제럴드에게 속삭임
        a.head.rotation_euler = (0, 0, R(32))
    if t > L046:         # "펭귄은 원래 붙어서 자." — 카메라에 행복하게
        k = ease(lin(t, L046, L046 + 0.3))
        a.head.rotation_euler = (R(-6), R(-14) * k, R(32) * (1 - k))
        S.expr(a, {"sleepy": 1.0})
    if t > WIND17:       # 바람 휘잉 → 황홀한 부르르
        shiver = math.sin(t * 45) * math.sin(math.pi * lin(t, WIND17, WIND17 + 0.8))
        S.adele_body(roll=R(3) * shiver)
    S.show(X(S, "frost_puff"), RO(GR[0] - 0.05, GR[1] - 0.14, 0.5 + 0.15 * ((t * 0.4) % 1)), scale=0.3)


def c17_cam(S, t):
    return CAM_R_WIDE if t < W17 else CAM_R_HUDDLE


# ---- c18: 래리(두 발) 로스팅 팬 + 스포이트 / 아델 돌진 → 이마 눌려 제자리 다다다
L_IN = (2.25, 1.25)
DROP18, L048, CHARGE0, TOPPLE, CONTACT = 2.05, 2.15, 2.45, 2.55, 2.75


def c18_pose(S, t):
    base(S, where="roof")
    _ensure(S)
    a, L = S.adele, S.larry
    if t < TOPPLE:   # 제럴드: 아델이 떠나자 쿵 쓰러짐
        gerald_up(S, "paint", *RO(*GR)[:2], face=R(14))
    else:
        u = lin(t, TOPPLE, TOPPLE + 0.3)
        if u < 1:
            gerald_up(S, "paint", *RO(*GR)[:2], face=R(14), lean=R(85) * u * u)
        else:
            gerald(S, "paint", RO(GLY[0], GLY[1]), R(-10))
    pan, bst = X(S, "roast_pan"), X(S, "baster")
    l_turn = face_dir(-1.0, -0.35)
    if not HB.larry_walk_upright(S, L, RO(*L_IN)[:2], RO(*LR)[:2], 0.0, 0.85, t, rate=2.6, turn_to=l_turn):
        HB.larry_upright(S, L, *RO(*LR)[:2], l_turn if t > 0.85 else face_dir(-1.0, 0.3))
    if t < DROP18:   # 팬을 쟁반처럼 들고 흔듦
        wave = math.sin(t * 9) * (0.3 < t < 1.9)
        larry_arms(S, l=(60 + 12 * wave, 0, -10), r=(45, 0, -10))
        S.show(pan, (0.0, -0.05, -0.02), (R(-90), 0, 0), parent=L.hand_l)
        S.show(bst, (0.0, 0.0, 0.0), (R(-90), 0, 0), parent=L.hand_r)
        S.L.larry_grab(L, "l", 1.0); S.L.larry_grab(L, "r", 1.0)
    else:
        u = lin(t, DROP18, DROP18 + 0.25)   # 팬은 바닥에 툭
        S.show(pan, RO(LR[0] + 0.12, LR[1] - 0.3, 0.3 * (1 - u * u) + 0.02 * wobble(t, 8, 1, 10, DROP18 + 0.25)),
               (R(8) * (1 - u), 0, R(30)))
        S.show(bst, (0.0, 0.0, 0.0), (R(-90), 0, 0), parent=L.hand_r)
        S.L.larry_grab(L, "r", 1.0)
        if t > CONTACT - 0.1:   # 한 손(왼)으로 이마를 누르고, 다른 손으로 스포이트 쭉쭉 (지루)
            larry_arms(S, l=(85, 0, 12), r=(60, 0, -35))
            L.neck.rotation_euler.z += R(30)
            sq = 1.0 - 0.35 * max(0.0, math.sin((t - CONTACT) * 9))
            for c in bst.children:
                if c.name.startswith("baster_bulb"):
                    c.scale = (1.0 / sq ** 0.5, 1.0 / sq ** 0.5, 1.5 * sq)
        else:
            larry_arms(S, l=(20, 0, 0), r=(45, 0, -10))
    # 아델
    at_l = face_dir(1.0, -0.35)
    contact = RO(LR[0] - 0.36, LR[1] + 0.1)
    if t < CHARGE0:
        S.place(a, *RO(*AR)[:2], at_l if t > 0.5 else face_dir(-0.25, -1.0))
        if t < 0.5:
            FL(a.flip_l, (R(-20), R(-30), R(55)))
            S.expr(a, {"sleepy": 1.0})
        else:
            S.expr(a, {"angry": 1.0})
            S.adele_body(tilt=R(-10) * ease(lin(t, 0.5, 0.7)))
            HB.adele_pose_hands_on_hips(a, HB.env(t, 0.55, L048, 0.2, 0.1))
            if t > L048:   # "덤벼!"
                flap(S, t, 8, 50, 30)
                S.adele_body(lift=hop(t, L048, 0.25, 0.06), tilt=R(18) * ease(lin(t, L048 + 0.1, CHARGE0)))
    else:
        if t < CONTACT:
            HB.adele_walk(S, a, RO(*AR)[:2], contact[:2], CHARGE0, CONTACT, t, rate=6.0, flips=False)
            S.place(a, a.root.location.x, a.root.location.y, at_l)
        else:   # 제자리 다다다
            jit = 0.008 * math.sin(t * 60)
            S.place(a, contact[0] + jit, contact[1], at_l)
            HB.adele_step(S, a, (t - CONTACT) * 2 * math.pi * 9, 1.0, stride=0.0, flips=False)
        S.adele_body(tilt=R(24))
        flap(S, t, 10, 45, 20)
        S.expr(a, {"angry": 1.0})


# ---- c19: 물탱크에서 젖은 허니 → (엉덩이로 원뿔 지붕 미끄럼) → "계단 있잖아!" / "계단은 느려."
POP19, OUT19, FALL0, SPLAT, CUT19, L050 = 0.3, 0.45, 1.15, 1.65, 2.45, 3.55
CAM_C19_TANK = Cam(RO(-1.0, -1.3, 3.9), RO(-2.6, 3.4, 4.75), 46)
CAM_C19_TANK2 = Cam(RO(-1.0, -1.3, 2.2), RO(-2.4, 2.6, 0.4), 30)
CAM_C19_TWO = Cam(RO(0.3, -0.55, 0.56), RO(0.3, 1.7, 0.38), 26)
H19_IN, H19_MARK = (-1.05, 1.95), (-0.12, 1.6)
SLOPE19 = math.atan2(1.02, 1.42)


def cone_z(S, y):
    """물탱크 원뿔 지붕 표면 높이 (월드 y, 탱크 정면 쪽)."""
    ty = S.extra["roof"]["tank"].matrix_world.translation.y
    r = abs(ty - y)
    return 4.78 + max(0.0, (1.42 - r)) / 1.42 * 1.02


def c19_pose(S, t):
    base(S, where="roof")
    _ensure(S)
    a, h = S.adele, S.honey
    an = S.extra["roof"]["anchors"]
    hatch, drop = an["tank_hatch"], an["tank_drop"]
    lid, home = S.extra["roof"]["tank_lid"], S.extra["tank_lid_home"]
    if t > 0.08:
        jolt = R(-12) * math.sin(math.pi * lin(t, 0.08, 0.22)) if t < POP19 else R(-115) * back(lin(t, POP19, POP19 + 0.2), 1.5)
        lid.rotation_euler = (home[0] + jolt, home[1], home[2])
    roof_cast(S, gerald_state="paint")
    S.expr(h, {"deadpan": 1.0})
    S.expr(a, {"sleepy": 1.0} if t < 0.3 else {"wide": 1.0})
    if t > SPLAT - 0.05:   # 물 웅덩이
        g = ease(lin(t, SPLAT - 0.05, SPLAT + 0.6))
        S.show(X(S, "p2_puddle"), (drop[0], drop[1], 0.004), scale=(0.15 + 0.15 * g, 0.8 * (0.15 + 0.15 * g), 0.012))
    if POP19 < t < SPLAT + 0.7:   # 쏟아지는 물 (해치 → 원뿔 → 바닥)
        for i in range(16):
            ph = ((t - POP19) * 1.3 + i / 16.0) % 1.0
            if t - POP19 < ph * 0.9:
                continue
            p0 = (hatch[0] + 0.05 * math.sin(i), hatch[1] - 0.45, hatch[2] - 0.33)
            if ph < 0.35:
                p = vlerp((hatch[0], hatch[1], hatch[2]), p0, ph / 0.35)
            else:
                u = (ph - 0.35) / 0.65
                p = (lerp(p0[0], drop[0] + 0.15 * math.sin(i * 3), u), lerp(p0[1], drop[1] + 0.3, u) - 0.3 * u, p0[2] - p0[2] * u * u)
            S.show(X(S, f"p2_drop{i}"), p, scale=1.0 if t < SPLAT + 0.3 else 1.0 - lin(t, SPLAT + 0.3, SPLAT + 0.7))
    # 허니
    to_cam = face_dir(0.15, -1.0)
    y0 = hatch[1] - 0.68
    if t < OUT19:
        h.root.location = S.OFF
    elif t < 0.75:   # 해치 구멍에서 맨홀처럼 쑥 올라옴 (두 손으로 테두리 짚고)
        u = back(lin(t, OUT19, 0.75), 1.2)
        S.place(h, hatch[0], hatch[1] - 0.05, to_cam, hatch[2] - 0.62 + 0.5 * u)
        HB.arm(h, "l", 75, 45, 20)
        HB.arm(h, "r", 75, 45, 20)
    elif t < FALL0:   # 앉은 채로 원뿔 지붕을 미끄럼틀처럼 (팔짱 — 무표정)
        u = ease(lin(t, 0.75, FALL0))
        y = lerp(hatch[1] - 0.15, y0, u)
        HB.sit_at(S, h, hatch[0] + 0.03 * u, y, cone_z(S, y) - 0.02, to_cam)
        h.root.rotation_euler.x = SLOPE19
        HB.arms_crossed(h, ease(lin(t, 0.75, 0.95)))
    elif t < SPLAT:   # 지붕 끝에서 그대로 낙하 (앉은 자세·팔짱 유지)
        u = lin(t, FALL0, SPLAT)
        HB.sit_at(S, h, lerp(hatch[0] + 0.03, drop[0], u), lerp(y0, drop[1], u), lerp(cone_z(S, y0) - 0.02, 0.0, u * u), to_cam)
        h.root.rotation_euler.x = SLOPE19 * (1 - u)
        HB.arms_crossed(h)
    elif t < CUT19:   # 철퍽 (엉덩방아) → 일어나 → 개처럼 털기
        sq = 1 - 0.3 * math.sin(math.pi * lin(t, SPLAT, SPLAT + 0.2)) if t < SPLAT + 0.2 else 1.0
        up = ease(lin(t, 1.85, 2.1))
        HB.sit_at(S, h, drop[0], drop[1], 0.0, to_cam, amt=1.0 - up, hop_h=0.0)
        h.root.scale = (1 / sq ** 0.5, 1 / sq ** 0.5, sq)
        HB.arms_crossed(h, 1.0 - up)
        if t > 2.0:   # 털기
            sh = math.sin((t - 2.0) * 40) * (1 - lin(t, 2.0, 2.4))
            h.hips.rotation_euler.z += R(25) * sh
            h.neck.rotation_euler.z += R(-30) * sh
    else:             # 투샷: 젖은 채 무심하게 걸어 들어옴
        HB.walk(S, h, RO(*H19_IN)[:2], RO(*H19_MARK)[:2], CUT19, 4.3, t, turn_to=face_dir(1.0, -0.8))
        if t > 4.3:
            HB.look_at(h, RO(AR[0], AR[1], 0.45), HB.env(t, 4.3, None) * 0.8)
    if t > SPLAT:
        honey_wet_drips(S, (h.root.location.x, h.root.location.y, 0.32), t, SPLAT, n=8, spread=0.22)
    if t > CUT19:   # 투샷: 아델이 비상계단 쪽(화면 오른쪽)을 날개로 가리킴 "계단 있잖아!"
        fe = an["fire_escape_top"]
        pt = back(lin(t, CUT19 + 0.05, CUT19 + 0.25)) * (1 - ease(lin(t, L050 + 0.5, L050 + 0.8)))
        S.place(a, *RO(*AR)[:2], face_dir(-0.45, -1.0))
        HB.adele_pose_point(a, "r", (fe[0], fe[1], 0.9), pt, look=False)
        HB.adele_flip(a, "l", 20)
        HB.look_at(a, (h.root.location.x, h.root.location.y, 0.5), 1.0)
        S.adele_body(lift=hop(t, CUT19 + 0.05, 0.25, 0.05), tilt=R(-8) * pt)
        if t > L050 + 0.5:   # 어이없어서 허리에 손
            HB.adele_pose_hands_on_hips(a, HB.env(t, L050 + 0.6, None))
        S.expr(a, {"angry": 1.0} if t < L050 else {"deadpan": 0.7})


def c19_cam(S, t):
    if t < CUT19:
        return cam_blend(CAM_C19_TANK, CAM_C19_TANK2, ease(lin(t, FALL0 - 0.1, SPLAT)))
    return CAM_C19_TWO


# ---- c20: 제럴드를 두 손으로 들고 한 입 → 조약돌 퉤 → "그거 내 돌이야?" / "속 재료야. ……이건 두부고."
BITE20, CU20, CRUNCH, SPIT = 0.3, 0.75, 1.75, 2.0
L052, L053, L054 = 2.65, 4.1, 6.1
HONEY20 = RO(GLY[0] - 0.5, GLY[1] - 0.1)
H20_TURN = face_dir(1.0, -0.75)
CAM_C20_CU = Cam(RO(0.3, 0.55, 0.56), RO(-0.06, 1.52, 0.42), 32)
CAM_C20_TWO = Cam(RO(0.32, 0.2, 0.52), RO(0.32, 1.68, 0.36), 27)


def honey_hold_gerald(S, state, t, lift=0.0, bite_dip=0.0):
    """허니가 제럴드를 가슴 앞에 두 손으로 가로로 들고 있음 (lift: 입 쪽으로 들어올림 0..1)."""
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


def c20_pose(S, t):
    base(S, where="roof")
    _ensure(S)
    a, h = S.adele, S.honey
    roof_cast(S)
    S.place(h, HONEY20[0], HONEY20[1], H20_TURN)
    S.expr(h, {"deadpan": 1.0})
    state = "paint" if t < BITE20 else "bite"
    if t < BITE20:      # 입 쩍 → 덥석
        k = ease(lin(t, 0.0, BITE20))
        honey_hold_gerald(S, state, t, lift=1.0, bite_dip=14 * k)
        S.talk_override(h, 1.0 * k)
    elif t < BITE20 + 0.3:   # 우득 뜯고 고개 젖힘
        k = back(lin(t, BITE20, BITE20 + 0.2))
        honey_hold_gerald(S, state, t, lift=1.0 - 0.3 * k, bite_dip=14 - 30 * k)
        S.talk_override(h, 0.15)
    else:
        lift = 0.7 * (1 - ease(lin(t, SPIT + 0.5, SPIT + 0.9))) + 0.6 * HB.env(t, L054 - 0.3, L054 + 1.2)
        chew = max(0.0, math.sin((t - BITE20) * 10))
        talking = (L053 - 0.05 < t < L053 + 1.1) or (L054 - 0.05 < t < L054 + 1.1)
        if not talking and not (CRUNCH < t < SPIT + 0.25):
            S.talk_override(h, 0.3 * chew)
        dip = 0.0
        if CRUNCH < t < SPIT:   # 우드득 — 멈칫
            S.talk_override(h, 0.0)
            dip = 4 * math.sin(t * 50)
        honey_hold_gerald(S, state, t, lift=lift, bite_dip=dip)
        if SPIT < t < SPIT + 0.25:  # 퉤 (아델 쪽으로)
            k = math.sin(math.pi * lin(t, SPIT, SPIT + 0.25))
            HB.head(h, up=15 * k, turn=25 * k)
            S.talk_override(h, 0.7 * k)
        if t > SPIT + 0.4:          # 아델을 봄 (말할 땐 반쯤 카메라 쪽)
            HB.look_at(h, RO(AR[0], AR[1], 0.5), ease(lin(t, SPIT + 0.4, SPIT + 0.7)) * (0.5 if talking else 0.9))
    peb = X(S, "pebbles_0")   # 뱉은 조약돌: 아델 발 앞으로 데굴
    if t > SPIT:
        u = lin(t, SPIT, SPIT + 0.45)
        p0 = (HONEY20[0] + 0.25, HONEY20[1] - 0.1, 0.48)
        p1 = RO(AR[0] - 0.1, AR[1] - 0.25)
        z = max(0.0, lerp(p0[2], 0.0, u) + 0.3 * math.sin(math.pi * u)) + 0.04 * abs(wobble(t, 5, 1, 8, SPIT + 0.45))
        S.show(peb, (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u), z), (t * 8 * (1 - lin(t, SPIT + 0.45, SPIT + 0.9)), 0, 0))
    # 아델
    if t < CU20 - 0.2:
        S.expr(a, {"sleepy": 0.5})
    elif t < SPIT + 0.5:   # "제럴드!!!" — 두 날개 번쩍 (손 머리 위로)
        S.expr(a, {"shock": 1.0})
        k = back(lin(t, CU20 - 0.2, CU20))
        HB.adele_flip(a, "l", 20 + 120 * k, 15)
        HB.adele_flip(a, "r", 20 + 120 * k, 15)
        a.head.rotation_euler = (R(-20) * k, 0, 0)
        S.adele_body(lift=hop(t, CU20 - 0.2, 0.3, 0.1), tilt=R(-12) * k)
    else:   # 돌을 내려다봄 → 떨리는 "그거 내 돌이야?" → 멍
        look = ease(lin(t, SPIT + 0.5, SPIT + 0.75))
        S.place(a, *RO(*AR)[:2], lerp(face_dir(-0.25, -1.0), face_dir(-0.2, -0.6), look))
        a.head.rotation_euler = (R(30) * look, 0, R(4) * math.sin(t * 35) * (L052 < t < L052 + 1.3))
        flips_rest(a, 15)
        S.expr(a, {"wide": 1.0})
        if L052 < t < L053:   # 떨리는 날개로 돌을 가리킴
            HB.adele_pose_point(a, "l", RO(AR[0] - 0.1, AR[1] - 0.25, 0.02), HB.env(t, L052, L053, 0.2), look=False)
        if t > L053 - 0.1:   # 허니 쪽으로 고개
            k = ease(lin(t, L053 - 0.1, L053 + 0.2))
            a.head.rotation_euler = (R(30) * (1 - k), 0, 0)
            HB.look_at(a, (HONEY20[0], HONEY20[1], 0.5), k)
            S.expr(a, {"wide": 0.6, "shock": 0.4})
        if t > L054:
            S.expr(a, {"deadpan": 0.6, "wide": 0.4})
            HB.adele_pose_hands_on_hips(a, HB.env(t, L054 + 0.4, None))


def c20_cam(S, t):
    return CAM_C20_CU if t < CU20 else CAM_C20_TWO


# ---- c21: 라벨 인서트 → "새가… 아니야?" → "……여기 브루클린이잖아." → "넌 처음부터 콩이었구나." → 삡
INS21, ADL21, LRY21, L057, GRV21, L058, BEEP21 = 0.75, 2.45, 3.3, 4.05, 6.3, 6.95, 9.0
BAG21 = (LR[0] + 0.22, LR[1] - 0.05)
CAM_C21_FLIP = Cam(RO(1.25, 0.05, 0.5), RO(1.4, 1.5, 0.33), 30)
CAM_C21_INS = Cam(RO(1.36, 0.85, 0.36), RO(1.36, 1.25, 0.33), 38)
CAM_C21_ADELE = Cam(RO(0.6, 0.85, 0.6), RO(0.72, 1.8, 0.52), 36, 2.8, RO(0.72, 1.78, 0.55))
CAM_C21_LARRY = Cam(RO(1.18, 0.65, 0.46), RO(1.32, 1.5, 0.4), 38, 2.8, RO(1.32, 1.5, 0.4))
CAM_C21_GRAVE = Cam(RO(0.3, 0.15, 0.95), RO(0.3, 1.65, 0.25), 28)


def c21_pose(S, t):
    base(S, where="roof")
    _ensure(S)
    a, L, h = S.adele, S.larry, S.honey
    roof_cast(S, gerald_state="bite")
    S.place(h, HONEY20[0], HONEY20[1], H20_TURN)
    S.expr(h, {"deadpan": 1.0})
    S.talk_override(h, 0.3 * max(0.0, math.sin(t * 10)) if t < GRV21 else 0.0)
    HB.arms_crossed(h)
    HB.look_at(h, RO(LR[0], LR[1], 0.45), 0.6 if t < GRV21 else 0.0)
    HB.larry_upright(S, L, *RO(*LR)[:2], face_dir(-0.15, -1.0))
    bag = X(S, "bag")
    if t < INS21:   # 봉투를 휙 뒤집어 라벨을 봄
        k = back(lin(t, 0.1, 0.5))
        S.show(bag, RO(BAG21[0], BAG21[1] + 0.05, 0.12 * math.sin(math.pi * lin(t, 0.1, 0.6))), (0, 0, R(180) * k))
        larry_arms(S, l=(40 + 30 * k, 0, 0), r=(40 + 30 * k, 0, 0))
        L.neck.rotation_euler.x += R(15) * k
    elif t < ADL21:   # 라벨 인서트 (래리 두 손이 양옆에서 잡음)
        S.show(bag, RO(BAG21[0], BAG21[1] + 0.05, 0.0), (0, 0, R(180)))
        S.show(X(S, "bag_label"), RO(1.36, 1.25, 0.33), (R(-6), 0, R(180)))
        larry_arms(S, l=(55, 0, 15), r=(55, 0, 15))
        S.L.larry_grab(L, "l", 0.6); S.L.larry_grab(L, "r", 0.6)
    else:
        S.show(bag, RO(BAG21[0], BAG21[1] + 0.05, 0.0), (0, 0, R(180)))
        if t < GRV21:   # "……여기 브루클린이잖아." — 체념한 어깨 으쓱
            shrug = back(lin(t, L057 + 0.15, L057 + 0.4)) * (1 - ease(lin(t, 5.8, 6.2)))
            larry_arms(S, l=(40 + 30 * shrug, 0, -40 * shrug), r=(40 + 30 * shrug, 0, -40 * shrug))
            L.neck.rotation_euler.z += R(-12) * shrug
            L.neck.rotation_euler.x += R(-8) * shrug
    # 아델
    if t < ADL21:
        S.expr(a, {"wide": 0.6})
        a.head.rotation_euler = (0, 0, R(-50))
    elif t < LRY21:   # "새가… 아니야?" — 날개 으쓱
        S.expr(a, {"wide": 1.0})
        a.head.rotation_euler = (R(-5), 0, R(-10) * ease(lin(t, ADL21, ADL21 + 0.3)))
        HB.adele_pose_shrug(a, HB.env(t, ADL21, LRY21 + 0.2, 0.2))
    elif t < GRV21:
        S.expr(a, {"deadpan": 0.6, "wide": 0.4})
        HB.look_at(a, RO(LR[0], LR[1], 0.45), 0.8)
    else:             # 제럴드를 내려다봄 — 추도사 (날개를 가슴에)
        S.place(a, *RO(*AR)[:2], face_dir(-0.6, -0.5))
        a.head.rotation_euler = (R(35), 0, 0)
        FL(a.flip_l, (R(-30), R(-20), R(30)))
        FL(a.flip_r, (R(-30), R(20), R(-30)))
        S.adele_body(tilt=R(12))
        S.expr(a, {"sleepy": 0.7})
        if t > BEEP21 + 0.1:   # 삡 — 고개가 허니 쪽으로 휙
            k = back(lin(t, BEEP21 + 0.1, BEEP21 + 0.25))
            a.head.rotation_euler = (R(35) - R(25) * k, 0, R(35) * k)
            S.expr(a, {"deadpan": 1.0})
    if BEEP21 - 0.05 < t < BEEP21 + 0.2:
        h.root.location.z += 0.03 * math.sin(math.pi * lin(t, BEEP21 - 0.05, BEEP21 + 0.2))
    if t > BEEP21:   # 허니: 자기 배를 내려다봄
        HB.head(h, up=-25 * ease(lin(t, BEEP21 + 0.1, BEEP21 + 0.35)))


def c21_cam(S, t):
    if t < INS21:
        return CAM_C21_FLIP
    if t < ADL21:
        return CAM_C21_INS
    if t < LRY21:
        return CAM_C21_ADELE
    if t < GRV21:
        return CAM_C21_LARRY
    return CAM_C21_GRAVE


# ====================================================================== 결말: 거실 (밤) — 소파에 나란히 앉은 허니·아델, 테이블 끝에 선 래리(호스트)
HONEY_C22 = (-1.12, 1.6)
ADELE_C22 = (-0.6, 1.58)
LARRY_C22 = (-1.42, 0.28)
H_SEAT, A_SEAT = 0.45, 0.41   # (연출 검수) 아델이 방석 위에 '서 있는' 것처럼 보임 → 방석에 파묻히게
H22_TURN = face_dir(0.12, -1.0)
A22_TURN = face_dir(-0.2, -1.0)
L22_TURN = face_dir(0.6, -0.6)
NAP_MID = (-0.87, 1.5, 0.505)      # 두 사람 사이 방석 위
CAM_C22_FRIDGE = Cam((0.3, -0.8, 0.85), (2.2, -1.3, 0.7), 22)
CAM_C22 = Cam((-1.0, -1.25, 0.95), (-1.0, 1.2, 0.6), 26)
CAM_C22_ADELE = Cam((-0.72, 0.42, 0.78), (-0.66, 1.58, 0.78), 36, 2.8, (-0.62, 1.55, 0.8))
CUT22, L060, L061 = 1.1, 2.6, 4.15


def dinner_cast(S, t, gerald_state="bite", window=0.0, win_fill=False, adele_seated=True):
    base(S, window=window)
    _ensure(S, night_fill=True, win_fill=win_fill)
    fridge_door_leaning(S)
    a, L, h = S.adele, S.larry, S.honey
    if gerald_state:
        gerald(S, gerald_state, (GERALD_SPOT[0], GERALD_SPOT[1] - 0.06, TABLE_Z), R(-6))
    HB.larry_upright(S, L, LARRY_C22[0], LARRY_C22[1], L22_TURN)
    if adele_seated:
        HB.adele_sit_at(S, a, ADELE_C22[0], ADELE_C22[1], A_SEAT, A22_TURN)
    HB.sit_at(S, h, HONEY_C22[0], HONEY_C22[1], H_SEAT, H22_TURN)
    S.expr(h, {"deadpan": 1.0})


def c22_pose(S, t):
    dinner_cast(S, t)
    a, L, h = S.adele, S.larry, S.honey
    g = (GERALD_SPOT[0], GERALD_SPOT[1] - 0.06, TABLE_Z + 0.12)
    if t < L060:   # "자, 감사한 거 하나씩." — 두 팔 벌려 진행 (호스트)
        k = back(lin(t, CUT22, CUT22 + 0.25)) * (1 - ease(lin(t, L060 - 0.3, L060)))
        larry_arms(S, l=(60 * k, 0, -30 * k), r=(60 * k, 0, -30 * k))
        HB.look_at(a, (L.root.location.x, L.root.location.y, 0.45), 0.7)
    elif t < L061:   # 아델 "제럴드가 새가 아닌 거." — 날개를 가슴에, 감격
        k = ease(lin(t, L060, L060 + 0.25))
        FL(a.flip_l, (R(-30) * k, R(-20), R(40) * k))
        FL(a.flip_r, (R(-30) * k, R(20), R(-40) * k))
        S.expr(a, {"sleepy": 0.5})
        a.head.rotation_euler = (R(-8), 0, R(10))
    else:            # 래리 진심 "비둘기들이 맛 구분 못 하는 거." — 손을 가슴에 / 아델 천천히 래리 쪽으로 고개
        k = ease(lin(t, L061, L061 + 0.3))
        larry_arms(S, r=(45 * k, 0, 35 * k))
        L.neck.rotation_euler.x += R(-12) * k
        S.expr(a, {"deadpan": 0.8})
        HB.look_at(a, (L.root.location.x, L.root.location.y, 0.45), ease(lin(t, L061 + 1.2, L061 + 1.5)))
        HB.adele_pose_arms_crossed(a, HB.env(t, L061 + 1.3, None))
    # 허니: 제럴드만 봄 (팔짱, 살짝 앞으로)
    HB.lean(h, 1.0, 8)
    HB.arms_crossed(h)
    HB.look_at(h, g, 1.0)


def c22_cam(S, t):
    if t < CUT22:
        return CAM_C22_FRIDGE
    if L060 - 0.05 <= t < L061 - 0.05:
        return CAM_C22_ADELE
    return CAM_C22


# ---- c23: 냅킨 접기 → 낚아채 펼침 → 인서트 → "'시끄러운 거'?" → 날개 벌림 → "……꿀이야." → 냅킨 먹음
SNATCH, INS23, ADL23, HUG23, L063, EAT23 = 0.5, 0.95, 2.4, 3.45, 4.6, 5.7
CAM_C23 = Cam((-0.88, -0.35, 0.9), (-0.88, 1.5, 0.74), 30)
CAM_C23_INS = Cam((NAP_MID[0] + 0.01, NAP_MID[1] - 0.12, 0.95), (NAP_MID[0], NAP_MID[1] - 0.01, NAP_MID[2]), 38)
CAM_C23_ADELE = Cam((-0.7, 0.7, 0.9), (-0.62, 1.58, 0.88), 36, 2.8, (-0.6, 1.55, 0.88))
ALL_PARTS = ("w1", "w2", "w3", "wish", "strike", "loud")


def c23_pose(S, t):
    dinner_cast(S, t)
    a, L, h = S.adele, S.larry, S.honey
    lap = _lap(h)
    if t < SNATCH:     # 허니가 무릎 위 냅킨을 슬쩍 반으로 접음
        f = ease(lin(t, 0.05, 0.4))
        napkin(S, tuple(lap), (0, 0, H22_TURN), ALL_PARTS, scale=(1.0, 1.0 - 0.5 * f, 1.0))
        for s in ("l", "r"):
            paw_to(h, s, (lap.x + (0.07 if s == "r" else -0.07), lap.y + 0.04 - 0.06 * f, lap.z + 0.03))
        HB.head(h, up=-25)
    elif t < INS23:    # 아델이 낚아채서 방석 위에 펼침
        u = ease(lin(t, SNATCH, SNATCH + 0.25))
        p = vlerp(tuple(lap), NAP_MID, u)
        napkin(S, (p[0], p[1], p[2] + 0.15 * math.sin(math.pi * u)), (0, 0, H22_TURN * (1 - u)), ALL_PARTS,
               scale=(1.0, 0.5 + 0.5 * ease(lin(t, SNATCH + 0.25, INS23)), 1.0))
        k = math.sin(math.pi * lin(t, SNATCH - 0.1, INS23))
        a.root.rotation_euler.z = lerp(A22_TURN, face_dir(-1.0, -0.4), k)
        S.adele_body(roll=R(-14) * k)
        HB.adele_flip(a, "l", 60 * k, 40 * k)
        HB.head(h, up=-25 * (1 - u), turn=-20 * u)
        S.expr(h, {"deadpan": 0.7, "angry": 0.3})
    elif t < EAT23:
        napkin(S, NAP_MID, (0, 0, 0), ALL_PARTS)
    else:              # 허니가 휙 빼앗아 그대로 입에 넣고 씹음
        u = ease(lin(t, EAT23, EAT23 + 0.25))
        jp = jaw_tip(h)
        if t < EAT23 + 0.25:   # 손을 뻗어 집음
            paw_to(h, "l", vlerp((lap.x - 0.05, lap.y, lap.z + 0.05), (NAP_MID[0], NAP_MID[1] - 0.03, NAP_MID[2] + 0.03),
                                 math.sin(math.pi * u)))
        k = ease(lin(t, EAT23 + 0.15, EAT23 + 0.4))
        p = vlerp(NAP_MID, (jp.x, jp.y - 0.02, jp.z - 0.03), k)
        s = 1.0 - 0.85 * ease(lin(t, EAT23 + 0.35, EAT23 + 1.0))
        if s > 0.18:
            napkin(S, p, (R(-70) * k, 0, R(30) * k), ALL_PARTS, scale=(s, s * 0.7, 1.0))
        if k > 0.3:
            paw_to(h, "l", (jp.x - 0.03, jp.y - 0.03, jp.z - 0.06), amt=min(1.0, k) * (1 - ease(lin(t, EAT23 + 0.9, EAT23 + 1.2))))
        S.talk_override(h, 0.4 * max(0.0, math.sin((t - EAT23) * 12)) if t > EAT23 + 0.35 else 0.6 * u)
    # 아델
    if INS23 <= t < HUG23:   # 냅킨을 내려다봄 → 눈테 촉촉
        S.expr(a, {"wide": 1.0})
        a.head.rotation_euler = (R(30), 0, R(-30))
        if t > ADL23 - 0.1:   # 고개 살짝 갸웃, 허니를 봄
            a.head.rotation_euler = (R(-4), R(10) * ease(lin(t, ADL23, ADL23 + 0.6)), 0)
            HB.look_at(a, jaw_tip(h), 0.8)
            a._force_blink = 0.35
            HB.adele_flip(a, "l", 20, 40)
            HB.adele_flip(a, "r", 20, 40)
    elif t >= HUG23:   # 허니 쪽으로 날개 활짝 벌려 기울임 → (냅킨 먹힘) 그대로 정지
        k = back(lin(t, HUG23, HUG23 + 0.35))
        a.root.rotation_euler.z = lerp(A22_TURN, face_dir(-0.8, -1.0), k)
        HB.adele_flip(a, "l", 20 + 95 * k, 15)
        HB.adele_flip(a, "r", 20 + 95 * k, 15)
        S.adele_body(tilt=R(-8) * k, roll=R(-12) * k)
        HB.look_at(a, jaw_tip(h), 0.7)
        S.expr(a, {"sleepy": 0.5, "wide": 0.5} if t < EAT23 + 0.3 else {"wide": 1.0})
    # 허니: 아델이 다가오면 정면만 보다가 (L063 "……꿀이야.") 휙 빼앗기
    if INS23 <= t < EAT23:
        HB.arms_crossed(h, HB.env(t, INS23, EAT23, 0.3, 0.1))
        HB.head(h, turn=-25 * HB.env(t, ADL23, HUG23, 0.3))
    if t > 3.0:   # 래리: 감동한 척 손을 가슴에
        larry_arms(S, r=(45, 0, 35))


def c23_cam(S, t):
    if INS23 <= t < ADL23:
        return CAM_C23_INS
    if ADL23 <= t < HUG23:
        return CAM_C23_ADELE
    return CAM_C23


# ---- c24 (태그): 남은 제럴드 꿀꺽 → 소파에 앉은 채 뒤로 벌러덩(팔다리 하늘로) → 삡 → 대화
GULP24, FALL24, BEEP24, L064, L065, L066, L067 = 0.4, 0.6, 1.1, 1.3, 2.55, 4.7, 5.7
CAM_C24 = Cam((-1.08, -0.95, 1.22), (-1.05, 1.4, 0.52), 27)   # (연출 검수) 벌러덩 누운 허니 얼굴/배가 보이게 살짝 위에서
FALL_DEG = 42.0


def honey_on_back(S, u=1.0, t=0.0, bounce=0.0):
    """소파에 앉은 채 뒤로 벌러덩: 엉덩이를 축으로 상체가 등받이로, 다리는 하늘로, 팔은 축 늘어져 위로."""
    h = S.honey
    HB.sit_at(S, h, HONEY_C22[0], HONEY_C22[1] - 0.1 * u, H_SEAT + bounce, H22_TURN)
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


def c24_pose(S, t):
    dinner_cast(S, t, gerald_state=None)
    a, L, h = S.adele, S.larry, S.honey
    if t < GULP24:   # 마지막 한 조각 꿀꺽 (두 손으로 입에)
        s = lerp(0.35, 0.12, lin(t, 0.0, GULP24))
        S.show(X(S, "gerald_bite"), (0.0, -0.08, -0.04), (0, 0, R(90)), parent=h.jaw, scale=s)
        jp = jaw_tip(h)
        for sd, dx in (("l", -0.04), ("r", 0.04)):
            HB.reach(h, sd, HB._hips_local(h, (jp.x + dx, jp.y - 0.03, jp.z - 0.05)), pole=(1.0, 0.4, -0.6))
        S.talk_override(h, 0.5 * abs(math.sin(t * 12)))
        HB.head(h, up=10)
    elif t < FALL24:
        HB.head(h, up=10)
    else:            # 뒤로 쿵: 팔다리 하늘로
        u = ease(lin(t, FALL24, FALL24 + 0.3))
        bounce = hop(t, FALL24 + 0.3, 0.18, 0.03)
        honey_on_back(S, u, t, bounce)
        if BEEP24 - 0.05 < t < BEEP24 + 0.15:
            h.root.location.z += 0.03 * math.sin(math.pi * lin(t, BEEP24 - 0.05, BEEP24 + 0.15))
        if L067 < t < L067 + 2.6:   # 잠꼬대 (눈 감은 채)
            h.neck.rotation_euler.z += R(6) * math.sin(t * 2)
    # 아델
    if L064 - 0.2 < t < L065:    # 들여다봄 "허니? 또 뱀이야?"
        k = ease(lin(t, L064 - 0.2, L064 + 0.1))
        a.root.rotation_euler.z = lerp(A22_TURN, face_dir(-1.0, -0.3), k)
        S.adele_body(roll=R(-16) * k, tilt=R(10) * k)
        HB.look_at(a, jaw_tip(h), k)
        S.expr(a, {"wide": 0.7})
    elif t >= L065:
        HB.look_at(a, (LARRY_C22[0], LARRY_C22[1], 0.45), 0.9 if t < L066 else 0.0)
        S.expr(a, {"deadpan": 0.6} if t < L066 else {"angry": 1.0})
        if L066 < t < L066 + 1.3:   # "두부였잖아!" — 날개 퍼덕
            HB.adele_pose_flail(a, t, 1.0 - ease(lin(t, L066 + 0.9, L066 + 1.3)))
            S.adele_body(lift=hop(t, L066, 0.25, 0.06))
        if t > L067:   # 허니 쪽으로 고개, 팔짱
            S.expr(a, {"deadpan": 1.0})
            HB.look_at(a, jaw_tip(h), ease(lin(t, L067, L067 + 0.3)))
            HB.adele_pose_arms_crossed(a, HB.env(t, L067 + 0.2, None))
    if L065 < t < L066:   # 래리: "칠면조 먹으면 원래 졸려." — 전문가처럼 손가락
        k = back(lin(t, L065, L065 + 0.2))
        larry_arms(S, r=(75 * k, 0, -10 * k))


# ---- c25: 야생 칠면조 → "먹으면 돼." → 0.5초 만에 사라짐 → 깃털 → 꽈아아악 → 암전 → 삡
WIN25, POKE, L068, HON25, L069, BACK25, VANISH, ADL25, BLACK, BEEP25 = 0.1, 0.35, 2.0, 3.5, 3.65, 5.0, 5.12, 7.1, 9.4, 10.0
TK_ROOT = (1.16, 2.84, 0.42)
CAM_C25 = Cam((0.55, 0.75, 0.78), (1.1, 2.55, 0.9), 34)
CAM_C25_HONEY = Cam((-0.98, 0.95, 1.6), (-1.12, 1.68, 0.62), 30)   # (연출 검수) 누운 허니를 위에서 — 다리에 얼굴이 가려 검은 덩어리였음
CAM_BLACK = Cam(BLACK_BOX, (BLACK_BOX[0], BLACK_BOX[1] + 1.0, BLACK_BOX[2]), 30)
ADELE_C25 = (0.9, 1.82)


def c25_pose(S, t):
    win = 0.0 if t < WIN25 else min(0.85, 0.85 * back(lin(t, WIN25, WIN25 + 0.25)))
    dinner_cast(S, t, gerald_state=None, window=win, win_fill=True, adele_seated=False)
    a, h = S.adele, S.honey
    tk = S.extra["turkey"]
    honey_on_back(S, 1.0, t)
    if POKE - 0.05 < t < VANISH:   # 칠면조: 창문으로 고개 쑥
        if t < BACK25:
            poke = back(lin(t, POKE, POKE + 0.3), 2.0)
            S.show(tk["root"], (TK_ROOT[0], TK_ROOT[1] + 0.15 * (1 - poke), TK_ROOT[2]), (0, 0, R(-6)))
            tk["neck"].rotation_euler = (R(60) * poke, 0, 0)
            tk["head"].rotation_euler = (R(-55) * poke, 0, R(12) * math.sin(t * 2.3) * (t > 1.2))
            if L068 < t < L068 + 1.4:   # 들뜬 파티 손님 (말할 때 고개 까딱 + 부리)
                tk["head"].rotation_euler.x += R(10) * math.sin(t * 9)
                tk["beak_low"].rotation_euler.x = R(18) * abs(math.sin(t * 11))
        else:   # 놀라서 휙
            u = lin(t, BACK25, VANISH)
            S.show(tk["root"], (TK_ROOT[0] + 0.1 * u, TK_ROOT[1] + 0.6 * u, TK_ROOT[2] + 0.2 * u), (0, 0, R(-6) + R(40) * u))
            tk["neck"].rotation_euler = (R(60) * (1 - u), 0, 0)
    if t > BACK25:   # 깃털 하나 팔랑팔랑
        u = lin(t, BACK25, BACK25 + 2.4)
        fx = 1.3 + 0.09 * math.sin((t - BACK25) * 4.2)
        fy = lerp(2.45, 2.1, ease(min(1.0, u * 2.5)))
        fz = lerp(1.0, 0.02, u) if u < 1 else 0.02
        rock = R(35) * math.sin((t - BACK25) * 4.2) * (1 - u)
        S.show(X(S, "feather"), (fx, fy, fz), (rock, 0, R(80) + R(20) * math.sin(t * 2)), scale=1.6)
    # 아델 (전경, 등 돌리고 창문을 봄)
    win_look = face_dir(0.3, 1.0)
    S.place(a, ADELE_C25[0], ADELE_C25[1], win_look)
    if t < BACK25:
        S.expr(a, {"wide": 1.0})
        a.head.rotation_euler = (R(-15) * ease(lin(t, POKE, POKE + 0.3)), 0, 0)
        HB.adele_flip(a, "l", 35 * ease(lin(t, POKE, POKE + 0.3)), 20)
        HB.adele_flip(a, "r", 35 * ease(lin(t, POKE, POKE + 0.3)), 20)
        if t < POKE + 0.4:
            S.adele_body(lift=hop(t, POKE, 0.3, 0.06))
    elif t < ADL25:   # 깃털을 따라 고개가 내려감 (얼음)
        S.expr(a, {"wide": 1.0})
        a.head.rotation_euler = (R(-15) + R(40) * ease(lin(t, BACK25 + 0.4, BACK25 + 2.2)), 0, 0)
        HB.adele_flip(a, "l", 35, 20)
        HB.adele_flip(a, "r", 35, 20)
    else:            # 카메라 쪽으로 휙 — "꽈아아악! 이번 건 진짜 새야!" (허둥지둥)
        k = back(lin(t, ADL25 - 0.15, ADL25 + 0.05), 2.0)
        S.place(a, ADELE_C25[0] - 0.1 * k, ADELE_C25[1] - 0.15 * k, lerp(win_look, face_dir(-0.3, -1.0), k))
        S.expr(a, {"shock": 1.0})
        HB.adele_pose_flail(a, t, 1.0, hz=6.0)
        S.adele_body(lift=hop(t, ADL25, 0.3, 0.12) + hop(t, ADL25 + 0.9, 0.3, 0.08), roll=R(6) * math.sin(t * 30))
        a.head.rotation_euler = (R(-25) * (t < ADL25 + 0.9), 0, 0)


def c25_cam(S, t):
    if t >= BLACK:
        return CAM_BLACK
    if HON25 <= t < BACK25:
        return CAM_C25_HONEY
    return CAM_C25


# ====================================================================== 컷 목록
CUTS = [
    Cut("c10", 5.6, c10_pose, CAM_C10,
        lines=[("e3l029", 0.2), ("e3l030", L030), ("e3l031", L031)],
        cues=[(4.95, "laugh", 2.2)],
        sfx=[(0.1, "lock_click"), (ARRIVE10, "creak"), (RIP10, "wood_crack"), (DRAG10, "metal_slide", 0.9), (DRAG10B, "thud")],
        music=[(0.0, "bumper")],
        note="체인이다! 못 열지? / 경첩째 냉장고 문 뜯음 / 자물쇠는 멀쩡해! / 응."),
    Cut("c11", 4.9, c11_pose, CAM_C11,
        lines=[("e3l032", 1.1)],
        cues=[(3.85, "laugh", 2.3)],
        sfx=[(0.1, "wood_crack"), (LIFT0, "whoosh", 0.35), (POP, "peck"), (POP + 0.37, "thud")],
        note="이빨로 매달려 대롱대롱 / 녹으면 돼 / 뽁"),
    Cut("c12", 7.9, c12_pose, CAM_C12,
        lines=[("e3l033", 0.1), ("e3l034", L034), ("e3l035", L035), ("e3l036", L036)],
        cues=[(7.45, "laugh", 2.2)],
        sfx=[(STUFF[0], "pebble_clatter", 0.25), (STUFF[1], "pebble_clatter", 0.25), (STUFF[2], "pebble_clatter", 0.25),
             (STUFF[3], "pebble_clatter", 0.25), (L035 + 0.15, "sniff")],
        note="새는 원래 돌을 삼켜 / 속 재료 / 이 나라 미쳤어"),
    Cut("c13", 6.0, c13_pose, c13_cam,
        lines=[("e3l037", 1.3), ("e3l038", L038), ("e3l039", L039)],
        cues=[(4.85, "ooh", 1.2), (5.4, "laugh", 2.2)],
        sfx=[(0.05, "scrub", 0.75), (0.85, "scrub", 0.3), (L039, "flap")],
        note="매직 펭귄 분장 / 얘도 아델리펭귄 / 몇 도에 구워? / 덤벼!!"),
    Cut("c14", 5.0, c14_pose, c14_cam,
        lines=[("e3l040", 1.45)],
        cues=[(4.35, "laugh", 2.2)],
        sfx=[(0.05, "scrub", 1.15), (BACK14 + 0.05, "scrub", 0.45)],
        note="냅킨 '조용함' → (화면 밖) 꽈아아악 → 2초 정지 → '(희망 사항)'"),
    Cut("c15", 5.8, c15_pose, c15_cam,
        lines=[("e3l041", L041), ("e3l042", L042)],
        cues=[(5.05, "laugh", 2.4)],
        sfx=[(0.05, "creak"), (0.42, "whoosh", 0.3), (0.65, "fire_alarm", RIPOFF - 0.65), (HOP15 + 0.28, "thud"),
             (JUMP0, "whoosh", 0.35), (CLAMP, "peck"), (RIPOFF, "wood_crack"), (CU15, "chew", 1.0), (L042 + 0.95, "chew", 0.6),
             (BEEP15,) + BEEP],
        note="오븐 연기 / 경보 / 래리 머리 밟고 경보기를 먹음 / 퇴거야! / 안 울려. (뱃속 삡)"),
    Cut("c16", 4.4, c16_pose, c16_cam,
        lines=[("e3l043", 0.3), ("e3l044", 1.85)],
        cues=[(3.55, "laugh", 2.3)],
        sfx=[(0.05, "sniff"), (0.2, "knock"), (SLAM, "thud"), (SLIDE0, "slide_down"), (LAUNCH, "whoosh", 0.45), (LAND, "thud"),
             (LAND + 0.05, "metal_slide", 0.5)],
        note="사르코 Hey! / 제럴드, 도망쳐! / 썰매 터보건 탈출"),
    Cut("c17", 4.9, c17_pose, c17_cam, light="night",
        lines=[("e3l045", 0.55), ("e3l046", L046)],
        cues=[(4.0, "laugh", 2.2)],
        sfx=[(0.0, "whoosh", 1.4), (WIND17, "whoosh", 1.0)],
        note="옥상 와이드 / 남극 같지? / 붙어서 자"),
    Cut("c18", 4.6, c18_pose, lambda S, t: CAM_R_TWO, light="night",
        lines=[("e3l047", 0.15), ("e3l048", L048)],
        cues=[(3.3, "laugh", 2.4)],
        sfx=[(0.0, "step"), (0.35, "step"), (DROP18 + 0.2, "metal_slide", 0.4), (TOPPLE + 0.3, "thud"), (CONTACT, "peck")],
        note="제럴드 내놔! / 덤벼! / 이마 눌려 제자리 다다다 + 스포이트"),
    Cut("c19", 5.4, c19_pose, c19_cam, light="night",
        lines=[("e3l049", 2.5), ("e3l050", L050)],
        cues=[(1.8, "chuckle", 1.0), (4.7, "laugh", 2.3)],
        sfx=[(0.08, "creak"), (POP19, "thud"), (POP19 + 0.05, "splash"), (SPLAT, "splash"), (SPLAT + 0.02, "thud"), (1.85, "scrub", 0.45)],
        note="물탱크에서 젖은 허니 / 계단 있잖아! / 계단은 느려."),
    Cut("c20", 7.7, c20_pose, c20_cam, light="night",
        lines=[("e3l051", 0.65), ("e3l052", L052), ("e3l053", L053), ("e3l054", L054)],
        cues=[(0.8, "ooh", 1.3), (7.2, "laugh", 2.4)],
        sfx=[(BITE20, "rip", 0.3), (0.6, "chew", 1.1), (CRUNCH, "wood_crack"), (SPIT, "whoosh", 0.3), (SPIT + 0.45, "pebble_clatter", 0.3),
             (5.3, "chew", 0.6), (7.2, "chew", 0.6)],
        note="한 입 / 제럴드!!! / 조약돌 퉤 / 그거 내 돌이야? / 속 재료야 / 이건 두부고"),
    Cut("c21", 9.5, c21_pose, c21_cam, light="night",
        lines=[("e3l055", 0.8), ("e3l056", 2.5), ("e3l057", L057), ("e3l058", L058)],
        cues=[(5.7, "big_laugh", 3.0), (9.2, "laugh", 2.3)],
        sfx=[(0.1, "rip", 0.35), (BEEP21,) + BEEP],
        note="100% 식물성 라벨 / 새가… 아니야? / 브루클린이잖아 / 콩이었구나 / 삡"),
    Cut("c22", 6.8, c22_pose, c22_cam, light="night",
        lines=[("e3l059", 1.05), ("e3l060", L060), ("e3l061", L061)],
        cues=[(6.3, "laugh", 2.2)],
        note="문 없는 냉장고 / 감사한 거 하나씩 / 새가 아닌 거 / 맛 구분 못 하는 거"),
    Cut("c23", 7.3, c23_pose, c23_cam, light="night",
        lines=[("e3l062", 2.45), ("e3l063", L063)],
        cues=[(5.95, "ooh", 1.2), (6.3, "laugh", 2.4)],
        sfx=[(0.1, "scrub", 0.3), (SNATCH, "whoosh", 0.3), (0.8, "rip", 0.2), (EAT23, "whoosh", 0.25), (EAT23 + 0.3, "chew", 0.8),
             (EAT23 + 1.1, "gulp")],
        note="냅킨 '3. 시끄러운 거' / 꿀이야 / 냅킨 먹음"),
    Cut("c24", 8.8, c24_pose, lambda S, t: CAM_C24, light="night",
        lines=[("e3l064", L064), ("e3l065", L065), ("e3l066", L066), ("e3l067", L067)],
        cues=[(5.6, "chuckle", 1.0), (8.35, "laugh", 2.2)],
        sfx=[(GULP24, "gulp"), (FALL24 + 0.28, "thud"), (BEEP24,) + BEEP],
        note="식곤증 벌러덩 / 또 뱀이야? / 졸려 / 두부였잖아! / 한 마리 더 있어?"),
    Cut("c25", 10.4, c25_pose, c25_cam, light="night",
        lines=[("e3l068", L068), ("e3l069", L069), ("e3l070", ADL25 + 0.1)],
        cues=[(0.45, "applause", 2.6), (8.9, "laugh", 2.4), (9.0, "applause", 3.0)],
        sfx=[(WIN25, "window_slide"), (BACK25 + 0.02, "flap"), (BACK25 + 0.05, "whoosh", 0.3), (BEEP25,) + BEEP],
        music=[(BLACK, "tag_outro")],
        note="야생 칠면조 / 두부 파티 맞죠? / 먹으면 돼 / 깃털 / 진짜 새야! / 암전 삡"),
]


# ---- 테스트 전용 (환경변수 EP3P2_TEST=1): 분장 제럴드 확인
import os as _os
if _os.environ.get("EP3P2_TEST") == "1":
    def _zg(S, t):
        base(S)
        _ensure(S)
        gerald(S, "paint", (0.25, 0.3, 0.0), R(-90))
        gerald_up(S, "bite", 0.9, 0.3, face=0.0)
    CUTS += [Cut("zg", 1.0, _zg, lambda S, t: Cam((0.9, -0.3, 0.4), (0.9, 0.3, 0.3), 40) if t < 0.5 else
                 Cam((0.25, 0.1, 0.75), (0.25, 0.32, 0.1), 40))]
