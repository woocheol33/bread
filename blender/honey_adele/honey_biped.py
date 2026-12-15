"""두발로 서서 걷는 허니 + 시트콤 포즈 라이브러리 (허니 / 아델 / 래리).

animals.build_honey 로 머리(표정·턱·눈)를 그대로 만들고 네발 몸통을 버린 뒤, 직립 몸통 + 관절 있는
팔(어깨·팔꿈치)·다리(엉덩이)를 새로 붙인다. 은회색 망토는 정수리 → 목 옆/뒤 → 어깨 → 등·옆구리로
이어져 정면에서도 '후드'처럼 보인다 (앞가슴·배·팔·다리는 검정).

좌표 규칙 (모든 리그 공통): 리그 로컬 -Y = 캐릭터 정면, +X = 캐릭터의 오른쪽(_r)
(= 카메라를 마주 볼 때 화면 오른쪽), -X = 왼쪽(_l). 각도는 모두 '도(degree)'.
모든 포즈 함수는 (rig, ..., amt=1.0) — amt 0..1 로 '현재 상태'에서 포즈로 섞는다.
엔진이 매 프레임 리셋하므로 pose(S,t) 안에서 순서대로 호출하면 된다(나중 호출이 앞 호출 위에 섞임).
에피소드 모듈에 BIPED = True 를 두면 engine.Stage 가 S.honey 를 이 두발 허니로 만든다.
'world 점' = 세트 좌표 (x,y,z) m, 바닥 z=0. turn(라디안)은 engine.face_dir(dx,dy) 로 만든다.

── 공용 ────────────────────────────────────────────────────────────────────────
env(t, t0, t1, fade=0.25, fade_out=None) -> 0..1   포즈 세기 봉투. t1=None 이면 들어간 채 유지.
    예) HB.arms_crossed(h, HB.env(t, 1.0, 3.0))
head(rig, turn=0, up=0, roll=0, amt=1)   허니/아델 고개. turn +=리그 +X(자기 오른쪽, 정면일 때 화면 오른쪽),
    up +=주둥이/부리 듦(-=숙임), roll +=정수리가 +X 로 기욺. (허니 직접 조작: rig.neck.rotation_euler.z 도 계속 됨)
look_at(rig, point, amt=1, max_turn=80, up=True)   허니/아델 고개를 world 점으로 (상대 머리, 카메라 Cam.loc).
    '카메라 보고 얼음' = look_at(rig, CAM.loc, env(t, t_freeze, None, fade=0.12))
walk_path(S, rig, pts, times, t, turn_to=None, **kw)   여러 점 경유 걷기(가구 돌아가기). 리그 종류 자동.
world_matrix(ob)   depsgraph 업데이트 없이 오브젝트 월드 행렬.

── 허니 (BIPED) ────────────────────────────────────────────────────────────────
build_honey_biped(loc, turn, fur, fur_density)  (엔진이 호출)  rig 추가 속성:
    hips(엉덩이 관절, rig.hip_z 높이) > chest > neck > head ; leg_l/leg_r(엉덩이, x회전 -=허벅지 앞) >
    knee_l/knee_r(무릎, x회전 +=굽힘: 정강이가 뒤로; 선 자세 기본 5도) ; thigh_len≈0.078, shin_len≈0.085 ;
    arm_l/arm_r(어깨) > fore_l/fore_r(팔꿈치, ZXY) > hand_l/hand_r(손바닥 엠프티: 소품 부모) ;
    leg_len, torso_zmin, biped=True. 키 ≈0.61m, 어깨 높이 ≈0.37m, 엉덩이 관절 ≈0.16m.
arm(rig, side, fwd=0, out=8, bend=15, twist=0, amt=1, roll=0)   FK. side 'l'|'r'.
    fwd +=앞으로 들기(90 수평, 180 머리 위, -=뒤), out +=바깥으로 벌림(-=몸 안쪽), bend +=팔꿈치 굽힘(아래팔 앞/위),
    twist +=팔 전체를 세로축으로 돌려 아래팔이 가슴 앞으로, roll=아래팔 비틀기.
arms_rest(rig, amt)   기본 늘어뜨림.
reach(rig, side, target, pole=(0,0.6,-1), amt=1, roll=0)   IK: 손바닥을 hips 로컬 target 으로.
    hips 로컬: x +=오른쪽, y +=뒤(-=앞), z +=위, 원점=엉덩이 관절, 어깨=(±0.132, 0, 0.215), 팔 길이 0.217.
    pole: 팔꿈치 방향 (x 는 '바깥 +' 로 적음: 좌우 자동).
arms_crossed(rig, amt)            팔짱 (오른팔 위).
hands_on_hips(rig, amt)           양손 허리 + 가슴 펴고 턱 듦.     hand_on_hip(rig, side='l', amt)  한 손.
shrug(rig, amt, side='both')      으쓱 (어깨 올림, 손바닥 위로 펼침, 고개 갸웃). side='l'|'r' 한쪽만.
point(rig, side='r', target=None, amt=1, local_dir=None, look=True)   target=world 점을 가리킴(look=True 면 고개도).
    target 없으면 local_dir(리그 로컬 방향 벡터 (x 오른쪽+, y 뒤+, z 위+), 기본 정면).
wave(rig, side='r', t, amt=1, hz=2)    손 흔들기 (t=컷 시간 매 프레임).
facepalm(rig, side='r', amt)      손바닥으로 눈 가리고 고개 숙임.
lean(rig, amt, deg=18)            상체 기울이기: deg + 앞(들이대기), - 뒤(놀라 물러남). 발은 바닥 고정.
rear_up(rig, amt)                 '덤벼' 위협: 뒤로 젖히고 까치발, 두 팔 앞으로 들어 발톱.
dig(rig, amt, t=0, hz=3.5)        네발 웅크려 땅파기(앞발 번갈아 긁기, 뒷다리 무릎 굽혀 쪼그림). amt 로 서기↔웅크림 전환.
sit(rig, amt, legs=85, knee=None, style='auto', edge='auto')   앉은 자세 (엉덩이 바닥 = 리그 원점 높이, 허벅지 앞으로
    legs 도, 무릎 굽혀 정강이를 좌판 앞으로 늘어뜨림, 손 무릎). style: auto | knees_up(발바닥 좌판, 무릎 세움; 바닥이면
    자동) | tuck(양반다리) | out(다리 쭉). auto 는 좌판 앞 모서리를 광선으로 찾아 무릎을 걸치며, 필요하면 몸을 최대
    0.15m 앞으로 당긴다(edge=False: 탐색/당김 없음, 숫자: 모서리까지 거리 m).
sit_at(S, rig, x, y, seat_z, turn=0, amt=1, hop_h=0.12, legs=85, knee=None, style='auto', edge='auto')
    좌판 높이 seat_z 에 앉히기. amt 0→1 = 폴짝 올라앉기.
    소파: x,y,z = S.AN['couch_seat_left'] → sit_at(S, h, x+0.12, y-0.1, z-0.03, R(18)). 앉은 뒤 팔 포즈 덧불러도 됨.
hold(rig, side, prop_obj, loc=(0,0,0), rot=(0,0,0), scale=None)   소품을 손 엠프티에 붙임(매 프레임).
    손 로컬: -Z=손끝(아래팔 연장), -Y=손바닥/발톱 쪽. 예) 꿀단지: hold(h,'r',jar,(0,-0.03,-0.01),(R(90),0,0))
walk(S, rig, p0, p1, t0, t1, t, rate=1.9, turn_to=None, z=0, turn_from=None)   두발 걷기 (engine.trot 과 같은 꼴).
    보폭은 속도로 자동(발 미끄러짐 최소), 앞으로 가는 다리는 무릎을 굽혀 들림, 팔은 반대로 흔듦. 반환: 걷는 중?
step_cycle(rig, ph, stride=14, swing=22)   제자리 걸음 한 프레임 (ph=위상 rad).

── 아델 (animals.build_adele 그대로) ──────────────────────────────────────────
adele_flip(rig, side, up=0, fwd=0, twist=None, amt=1)   날개. up +=옆으로 들기(90 수평, 150 머리 위),
    fwd +=앞으로(-=뒤로 젖힘), twist=None 이면 든 만큼 넓은 면을 카메라 쪽으로 자동 비틂(검은 바깥 면이 보임).
adele_flip_aim(rig, side, d, face=(0,-1,0), amt)   방향 조준: d=날개 끝 방향, face=검은 바깥 면이 향할 방향.
    둘 다 '왼날개 기준' 몸 로컬(x -=바깥, +=몸 앞 가로지름, y -=앞, z +=위); 오른날개는 자동 거울.
adele_flip_dir(rig, side, d, amt, twist)   몸 로컬 실제 방향 d(x +=오른쪽)로 (up/fwd 로 분해).
adele_walk(S, rig, p0, p1, t0, t1, t, rate=2.4, turn_to=None, flips=True, turn_from=None)   뒤뚱 걷기:
    발 번갈아 들기, 디딘 발 미끄러짐 없음, 디딘 발 쪽으로 몸 기욺. flips=False 면 날개 안 건드림(걸으며 가리키기 등).
adele_step(S, rig, ph, amp=1, stride=0, flips=True)   걸음 한 프레임 (stride 0 = 제자리 걸음/동동거림).
adele_pose_hands_on_hips(rig, amt)   날개 바깥·뒤로 벌린 '허리에 손' + 가슴 내밂.
adele_pose_point(rig, side='r', target=None, amt, local_dir=None, look=True)   world 점 가리키기.
adele_pose_shrug(rig, amt)           으쓱 (흰 안쪽 면이 위, 몸 솟음, 갸웃).
adele_pose_flail(rig, t, amt, hz=5)  허둥지둥 퍼덕 (t=컷 시간).
adele_pose_arms_crossed(rig, amt)    팔짱 흉내 (날개를 배 앞으로 가로질러 겹침).
adele_pose_wave(rig, side='r', t, amt, hz=2.2)   손 흔들기.
adele_sit_at(S, rig, x, y, seat_z, turn=0, amt=1, hop_h=0.1)   앉기 (몸 뒤로 기대고 분홍 발바닥 앞으로).
    소파: x,y,z = S.AN['couch_seat_right'] → adele_sit_at(S, a, x-0.15, y-0.12, z-0.03, R(-18)).
    (몸 기울기/들림은 rig._tilt/_lift 로 넣으므로 S.adele_body 를 뒤에 따로 부르면 덮어씀.)

── 래리 ────────────────────────────────────────────────────────────────────────
larry_upright(S, rig, x, y, turn=0)  두 발로 세워 놓기 (larry.larry_pose 'upright').
larry_walk_upright(S, rig, p0, p1, t0, t1, t, rate=2.2, turn_to=None, turn_from=None)   두발 종종걸음
    (몸 상하·좌우, 팔·꼬리 흔들기, 발 번갈아; 다리 메시가 하나라 무릎 동작은 없음).
"""
import math
import bpy
from mathutils import Vector, Matrix, Euler, Quaternion
import animals as A

R = math.radians
L_UP, L_LO = 0.105, 0.112        # 허니 위팔(어깨→팔꿈치), 아래팔(팔꿈치→손바닥 중심)
SHOULDER_X, SHOULDER_Z = 0.132, 0.215
LEG_X = 0.07
KNEE_Z = 0.078                    # 엉덩이 관절 → 무릎 (허벅지 길이). 무릎 → 발바닥 ≈ 0.085
REST_KNEE = 5.0                   # 선 자세 기본 무릎 굽힘(도)
DIG_THIGH, DIG_SHIN = 45.0, 32.0  # dig 쪼그림: 허벅지 앞으로 / 정강이 뒤로 (세계 기준, 도)
SIT_SLIDE = 0.03                  # 앉을 때 허벅지 관절이 앞으로 나오는 양(m) — 앉으면 살이 앞으로 퍼짐
SIT_MAX_SHIFT = 0.15              # 무릎을 좌판 앞 모서리에 걸치려고 몸을 앞으로 당기는 최대 거리(m)
EYE_SCALE = 1.8                   # 원래 머리보다 눈을 크게 (표정 읽기; 1.55 → 1.8)
FACE_LIGHT_W = 1.6                # 얼굴 전용 보조광 기본 세기(W) — face_light(rig, k) 로 컷마다 배율 조절
NECK_UP = 7.0                     # 기본으로 주둥이를 살짝 든다(도)


# ====================================================================== 공용 수학
def _ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def _lerp(a, b, x):
    return a + (b - a) * x


def _alerp(a, b, x):
    """각도 보간 (짧은 쪽으로)."""
    d = (b - a + math.pi) % (2 * math.pi) - math.pi
    return a + d * x


def _turn(t, t0, t1, d, turn_from, turn_to, settle):
    """걷는 동안의 방향: 시작 0.25초 동안 turn_from→d, 도착 후 settle 초 동안 d→turn_to."""
    from engine import ease, lin
    if t <= t1:
        return d if turn_from is None else _alerp(turn_from, d, ease(lin(t, t0, t0 + 0.25)))
    return d if turn_to is None else _alerp(d, turn_to, ease(lin(t, t1, t1 + settle)))


def env(t, t0, t1, fade=0.25, fade_out=None):
    """포즈 세기 봉투(0..1): t0 부터 fade 초 동안 들어가고, t1 직전 fade_out 초 동안 풀린다.
    예) HB.arms_crossed(h, HB.env(t, 1.0, 3.0))   — t1=None 이면 들어간 채 유지."""
    a = _ease((t - t0) / fade) if fade > 0 else float(t >= t0)
    if t1 is None:
        return a
    fo = fade if fade_out is None else fade_out
    b = 1.0 - (_ease((t - (t1 - fo)) / fo) if fo > 0 else float(t >= t1))
    return max(0.0, min(a, b))


def _local(ob, upto=None):
    """ob 의 (upto 기준) 로컬 행렬: 부모 체인의 matrix_basis 곱 (depsgraph 업데이트 없이 계산)."""
    m = Matrix.Identity(4)
    o = ob
    while o is not None and o is not upto:
        m = o.matrix_basis @ m
        if o.parent is not None:
            m = o.matrix_parent_inverse @ m
        o = o.parent
    return m


def world_matrix(ob):
    return _local(ob, None)


def _set_rot(ob, q, amt=1.0):
    """현재 회전에서 쿼터니언 q 로 amt 만큼 섞어 euler 로 넣는다."""
    cur = ob.rotation_euler.to_quaternion()
    if cur.dot(q) < 0:
        q = -q
    r = cur.slerp(q, amt) if amt < 1.0 else q
    ob.rotation_euler = r.to_euler(ob.rotation_euler.order, ob.rotation_euler)


def _set_euler(ob, xyz, amt=1.0):
    e = ob.rotation_euler
    ob.rotation_euler = tuple(_lerp(e[i], xyz[i], amt) for i in range(3))


# ====================================================================== 모델
def _mantle_torso(ob, zlo):
    """망토(은회색) 가중치: 등·옆구리 + 어깨 위 + 목 둘레(정면에서 얼굴을 감싸는 후드)."""
    top = ob.vertex_groups.new(name="mantle")
    rest = ob.vertex_groups.new(name="black")
    chest = ob.vertex_groups.new(name="chest")
    ws, cs = [], []
    for v in ob.data.vertices:
        n, c = v.normal, v.co
        # 높을수록 앞쪽까지 감싼다 (목 둘레는 n.y>-0.55 까지, 허리는 n.y>-0.1)
        hz = A._smooth((c.z - 0.1) / 0.14)
        thr = _lerp(-0.15, -0.78, hz)
        w = A._smooth((n.y - thr) / 0.18)
        # 어깨 위(바깥쪽) 는 정면이어도 회색
        sh = A._smooth((n.z - 0.25) / 0.3) * A._smooth((abs(c.x) - 0.035) / 0.05) * A._smooth((c.z - 0.17) / 0.04)
        w = max(w, sh)
        # 엉덩이 아래/앞은 검정 (등 쪽 꼬리는 회색 유지)
        w *= max(A._smooth((c.z - zlo) / 0.06), A._smooth((n.y - 0.45) / 0.2))
        # 앞가슴·배: 살짝 갈색 도는 검정 (정면 실루엣/얼굴이 몸통과 구분되게)
        ch = (1 - w) * A._smooth((-n.y - 0.2) / 0.35) * A._smooth((c.z - zlo + 0.02) / 0.06) \
            * A._smooth((0.25 - c.z) / 0.05)
        ws.append(w)
        cs.append(ch)
        top.add([v.index], w, "REPLACE")
        rest.add([v.index], (1 - w) * (1 - ch), "REPLACE")
        chest.add([v.index], ch, "REPLACE")
    for p in ob.data.polygons:
        n = len(p.vertices)
        if sum(ws[i] for i in p.vertices) / n > 0.5:
            p.material_index = 3
        elif sum(cs[i] for i in p.vertices) / n > 0.5:
            p.material_index = 4
        else:
            p.material_index = 0


def _mantle_upperarm(ob):
    top = ob.vertex_groups.new(name="mantle")
    rest = ob.vertex_groups.new(name="black")
    ws = []
    for v in ob.data.vertices:
        w = A._smooth((v.normal.z - 0.35) / 0.3) * A._smooth((v.normal.y + 0.1) / 0.4) * A._smooth((v.co.z + 0.005) / 0.03)
        ws.append(w)
        top.add([v.index], w, "REPLACE")
        rest.add([v.index], 1 - w, "REPLACE")
    for p in ob.data.polygons:
        p.material_index = 3 if sum(ws[i] for i in p.vertices) / len(p.vertices) > 0.5 else 0


def _mantle_head(rig):
    """머리 망토를 다시 칠한다: 눈 위 정수리 + 옆머리(귀 높이) + 뒤통수 전체 → 목 망토와 이어짐."""
    head = rig.head
    gm, gb = head.vertex_groups.get("mantle"), head.vertex_groups.get("black")
    if gm is None or gb is None:
        return
    eye_z = sum(c.location.z for c in rig.eye_ctls) / len(rig.eye_ctls)
    rad = 0.0085 * EYE_SCALE * 1.25
    nose = Vector((0, -0.17, 0.0))
    ws, ms = [], []
    gz = head.vertex_groups.get("muzzle") or head.vertex_groups.new(name="muzzle")
    for v in head.data.vertices:
        n, c = v.normal, v.co
        k = A._smooth(((c - nose).length - 0.02) / 0.012)       # 코 주변 털 없음
        for ctl in rig.eye_ctls:                                  # 눈 주변 털 없음 (옮긴 눈 기준)
            d = (c - ctl.location).length
            k *= A._smooth((d - rad) / (rad * 0.7))
        w = A._smooth((n.z + 0.5) / 0.35) * A._smooth((c.z - eye_z - 0.006) / 0.01)
        w = max(w, A._smooth((n.y - 0.05) / 0.3))                 # 뒤통수/목덜미
        w *= A._smooth((c.y + 0.115) / 0.03) if c.z < eye_z + 0.02 else 1.0  # 주둥이 옆은 검정
        # 주둥이 + 눈두덩(눈 주변): 갈색 기운의 짧은 털 → 검은 얼굴에서 눈·주둥이 윤곽이 읽힌다
        mz = A._smooth((-c.y - 0.115) / 0.035)
        for ctl in rig.eye_ctls:
            d = (c - ctl.location).length
            mz = max(mz, A._smooth((rad * 2.1 - d) / (rad * 0.9)))
        mz *= (1 - w)
        ws.append(w)
        ms.append(mz)
        gm.add([v.index], w * k, "REPLACE")
        gb.add([v.index], (1 - w) * (1 - mz) * k, "REPLACE")
        gz.add([v.index], mz * k, "REPLACE")
    has_mz = len(head.data.materials) > 4
    for p in head.data.polygons:
        n_ = len(p.vertices)
        if sum(ws[i] for i in p.vertices) / n_ > 0.5:
            p.material_index = 3
        elif has_mz and sum(ms[i] for i in p.vertices) / n_ > 0.45:
            p.material_index = 4
        else:
            p.material_index = 0


def _eye_material():
    """허니 눈: 밝은 호박색 홍채 + 검은 동공 + 가장자리 흰자(조금). 눈알 로컬 -Y = 시선."""
    m = bpy.data.materials.new("badger_eye_iris")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.04
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.02
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nrm = nt.nodes.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"
    nt.links.new(tc.outputs["Object"], nrm.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(nrm.outputs[0], sep.inputs[0])
    fwd = nt.nodes.new("ShaderNodeMath"); fwd.operation = "MULTIPLY"; fwd.inputs[1].default_value = -1.0
    nt.links.new(sep.outputs["Y"], fwd.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.42; cr.elements[0].color = (0.5, 0.45, 0.39, 1)       # 흰자(따뜻한 회백)
    cr.elements[1].position = 0.5; cr.elements[1].color = (0.16, 0.06, 0.012, 1)      # 홍채 가장자리(어두운 갈색)
    for pos, col in ((0.68, (0.5, 0.23, 0.035, 1)), (0.83, (0.42, 0.17, 0.025, 1)), (0.86, (0.002, 0.002, 0.002, 1))):
        e = cr.elements.new(pos); e.color = col
    nt.links.new(fwd.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    em = nt.nodes.new("ShaderNodeMixRGB"); em.blend_type = "MULTIPLY"; em.inputs[0].default_value = 1.0
    nt.links.new(ramp.outputs[0], em.inputs[1]); em.inputs[2].default_value = (0.1, 0.1, 0.1, 1)
    nt.links.new(em.outputs[0], b.inputs["Emission Color"])      # 그늘에서도 홍채가 죽지 않게 아주 약한 자체발광
    b.inputs["Emission Strength"].default_value = 1.0
    return m


def _face_look(rig):
    """얼굴이 읽히게: 호박색 눈 + 캐치라이트, 갈색 눈꺼풀·주둥이·눈두덩, 얼굴 전용 보조광(라이트 링킹)."""
    head = rig.head
    eye_m = _eye_material()
    glint = bpy.data.materials.new("badger_eye_glint"); glint.use_nodes = True
    gb = glint.node_tree.nodes["Principled BSDF"]
    gb.inputs["Base Color"].default_value = (1, 1, 1, 1)
    gb.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    gb.inputs["Emission Strength"].default_value = 6.0
    lid_m = bpy.data.materials.get("badger_lid")
    if lid_m is not None:
        b = lid_m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.09, 0.055, 0.034, 1)
        b.inputs["Roughness"].default_value = 0.55
        b.inputs["Sheen Weight"].default_value = 0.5
        b.inputs["Sheen Tint"].default_value = (0.9, 0.75, 0.6, 1)
    r = 0.0085
    for ctl, (piv, sx) in zip(rig.eye_ctls, rig.lids):
        for ch in ctl.children:
            if ch.type == "MESH" and ch.name.startswith("eye") and not ch.name.startswith("eyelid"):
                ch.data.materials[0] = eye_m
                d = Vector((-sx * 0.28, -0.93, 0.2)).normalized()
                g = A.sphere("eye_glint", r * 0.17, glint, tuple(d * r * 0.97), ch, seg=10)
                g.visible_shadow = False
    # 주둥이·눈두덩 재질 (머리 슬롯 4 = 피부, 5 = 털)
    mz_skin = A.principled("badger_skin_muzzle", (0.05, 0.032, 0.022), rough=0.7, spec=0.3)
    b = mz_skin.node_tree.nodes["Principled BSDF"]
    b.inputs["Sheen Weight"].default_value = 0.6
    b.inputs["Sheen Roughness"].default_value = 0.3
    b.inputs["Sheen Tint"].default_value = (0.85, 0.72, 0.6, 1)
    mz_hair = A.hair_material("fur_muzzle", 0.8, 0.5, 0.36, 0.12)
    head.data.materials.append(mz_skin)
    head.data.materials.append(mz_hair)
    for ch in rig.jaw.children:
        if ch.type == "MESH" and ch.name.startswith("honey_jawmesh"):
            ch.data.materials[0] = mz_hair
    # 얼굴 전용 보조광: 머리(목 피벗)에 붙어 다니고, 라이트 링킹으로 머리 오브젝트만 비춘다
    try:
        coll = bpy.data.collections.new("honey_face_recv")
        stack = [rig.neck]
        while stack:
            o = stack.pop()
            stack.extend(o.children)
            if o.type == "MESH":
                coll.objects.link(o)
        ld = bpy.data.lights.new("honey_face_light", "AREA")
        ld.shape = "DISK"; ld.size = 0.22
        ld.energy = FACE_LIGHT_W
        ld.color = (1.0, 0.93, 0.84)
        ld.use_shadow = False
        lo = bpy.data.objects.new("honey_face_light", ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.parent = rig.neck
        lo.location = (0.0, -0.46, 0.2)
        lo.rotation_euler = (Vector((0, -0.1, 0.02)) - Vector(lo.location)).to_track_quat("-Z", "Y").to_euler()
        lo.visible_glossy = False
        lo.light_linking.receiver_collection = coll
        rig.face_light = lo
    except Exception as e:      # 라이트 링킹 없는 빌드: 그냥 생략
        print("honey face light skipped:", e)
        rig.face_light = None


def face_light(rig, k=1.0, color=None):
    """허니 얼굴 보조광 세기 배율 (1 = 기본, 0 = 끔, 2~3 = 어두운 컷/클로즈업). 엔진이 매 프레임 1 로 되돌린다."""
    lo = getattr(rig, "face_light", None)
    if lo is not None:
        lo.data.energy = FACE_LIGHT_W * k
        if color is not None:
            lo.data.color = color


def _all_black(ob):
    g = ob.vertex_groups.new(name="black")
    g.add([v.index for v in ob.data.vertices], 1.0, "REPLACE")


def build_honey_biped(loc=(0, 0, 0), turn=0.0, fur=True, fur_density=1.0):
    rig = A.build_honey(loc, turn, fur=fur, fur_density=fur_density)
    mats = list(rig.body.data.materials)
    skin, black, silver, skin_top = mats
    # 털 사이로 비치는 망토 피부를 밝게 (털 없는 미리보기에서도 망토가 읽히게)
    skin_top.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.45, 0.45, 0.43, 1)
    claw = bpy.data.materials.get("claw")
    claw_dark = bpy.data.materials.get("claw_dark")
    # 네발 몸통 제거 (발톱 포함)
    old = rig.body
    for c in list(old.children):
        if c is not rig.neck:
            bpy.data.objects.remove(c, do_unlink=True)
    rig.neck.parent = None
    bpy.data.objects.remove(old, do_unlink=True)

    hips = rig.hips
    hips.location = (0, 0, 0.2)
    hips.rotation_euler = (0, 0, 0)
    # 직립 몸통: 길쭉한 족제비과 몸 — 낮고 넓은 엉덩이, 살짝 나온 배, 굵은 목이 머리로 이어짐
    torso = A.meta("honey_torso", [
        ("ELLIPSOID", (0, 0.008, 0.03), 1.0, (0.152, 0.14, 0.13), None, 2.0),
        ("ELLIPSOID", (0, -0.012, 0.115), 1.0, (0.158, 0.145, 0.14), None, 2.0),
        ("ELLIPSOID", (0, 0.0, 0.21), 1.0, (0.14, 0.122, 0.12), None, 2.0),
        ("ELLIPSOID", (0, 0.005, 0.29), 1.0, (0.1, 0.095, 0.1), None, 2.0),
        ("CAPSULE", (0, 0.11, 0.0), 0.05, (0.035, 0, 0), (0, R(35), R(90)), 2.0),   # 꼬리(짧고 굵게)
    ], res=0.009, parent=hips)
    for m in mats:
        torso.data.materials.append(m)
    # 앞가슴 전용 재질 (슬롯 5 = 피부, 6 = 털): 갈색 기운의 검정 — 은회색 망토 디자인은 그대로
    chest_skin = A.principled("badger_skin_chest", (0.04, 0.028, 0.02), rough=0.8, spec=0.3)
    chest_hair = A.hair_material("fur_chest", 0.74, 0.45, 0.36, 0.12)
    torso.data.materials.append(chest_skin)
    torso.data.materials.append(chest_hair)
    # 은은한 테두리광(시트콤 조명의 림 흉내): 검정 피부에 sheen → 정면에서도 실루엣·얼굴 윤곽이 읽힘
    for m in (skin, chest_skin):
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Sheen Weight"].default_value = 0.6
        b.inputs["Sheen Roughness"].default_value = 0.3
        b.inputs["Sheen Tint"].default_value = (0.75, 0.7, 0.66, 1)
    zs = [v.co.z for v in torso.data.vertices]
    rig.torso_zmin = min(zs)
    _mantle_torso(torso, rig.torso_zmin + 0.05)
    rig.body = torso
    top = max(zs)

    rig.chest = A.empty("honey_chest", (0, 0, 0.2), hips)
    rig.neck.parent = rig.chest
    rig.neck.location = (0, 0.0, top - 0.2 - 0.005)
    rig.neck.rotation_euler = (R(-NECK_UP), 0, 0)
    rig.neck.scale = (1.0, 1.0, 1.0)
    # 눈: 조금 더 앞쪽(정면에서도 보이게)으로 옮기고 키운다. 표정 시스템은 eye_ctl 스케일/눈꺼풀 피벗을 쓰므로
    # ctl 의 위치·방향만 바꾸고 그 아래 눈알·눈꺼풀 메시를 키운다.
    tree = A.bvh_of(rig.head)
    for ctl, (piv, sx) in zip(rig.eye_ctls, rig.lids):
        p, n = A.surf_hit(rig.head, (sx * 0.02, -0.1, 0.03), (sx * 0.6, -0.86, 0.34), tree)
        look = (n * 0.55 + Vector((sx * 0.12, -1.0, -0.22))).normalized()      # 시선은 거의 정면·수평
        ctl.location = p - n * 0.0085 * EYE_SCALE * 0.5
        ctl.rotation_quaternion = A._quat_look(look)
        for ch in ctl.children:
            ch.scale = tuple(s * EYE_SCALE for s in ch.scale)
    _face_look(rig)
    _mantle_head(rig)
    if fur:
        ps = A.add_fur(rig.head, "muzzle", 6, int(2400 * fur_density), 0.008, children=6, seed=6)
        A.comb_fur(rig.head, ps, 0.008, 0.8, (0, 0.7, 0.05))

    limbs = []
    # 다리: 엉덩이 관절(leg_*) > 허벅지 메시 + 무릎(knee_*, x회전 +=굽힘: 정강이가 뒤로) > 정강이·발 메시
    for sx, nm in ((-1, "l"), (1, "r")):
        piv = A.empty("honey_leg_" + nm, (sx * LEG_X, 0.0, 0.0), hips)
        thigh = A.meta("honey_thigh_" + nm, [
            ("ELLIPSOID", (0, 0.005, -0.02), 1.0, (0.085, 0.09, 0.08), None, 2.0),     # 허벅지(엉덩이와 이어짐)
            ("CAPSULE", (0, 0, -0.036), 0.08, (0.02, 0, 0), (0, R(90), 0), 2.0),
        ], res=0.009, parent=piv)
        knee = A.empty("honey_knee_" + nm, (0.0, 0.0, -KNEE_Z), piv)
        shin = A.meta("honey_shin_" + nm, [
            ("BALL", (0, 0.002, 0.0), 0.075, None, None, 2.0),                          # 무릎
            ("CAPSULE", (0, 0, -0.012), 0.072, (0.02, 0, 0), (0, R(90), 0), 2.0),
            ("ELLIPSOID", (0, -0.03, -0.14 + KNEE_Z), 1.0, (0.066, 0.1, 0.038), None, 2.0),   # 발
        ], res=0.009, parent=knee)
        for ob in (thigh, shin):
            for m in mats:
                ob.data.materials.append(m)
            _all_black(ob)
            limbs.append(ob)
        zmin = min(v.co.z for v in shin.data.vertices)
        ymin = min(v.co.y for v in shin.data.vertices)
        for k in range(4):
            A.claw_mesh("claw_back", 0.016, 0.0038, claw_dark, shin,
                        (((k - 1.5) * 0.013), ymin + 0.008, zmin + 0.012), rot=(0, 0, (k - 1.5) * R(-6)), a0=25, a1=80)
        setattr(rig, "leg_" + nm, piv)
        setattr(rig, "knee_" + nm, knee)
        rig.leg_len = KNEE_Z - zmin
        # 선 자세: 무릎 아주 살짝 굽힘 (발은 엉덩이 아래 그대로)
        piv.rotation_euler.x = R(-REST_KNEE * 0.5)
        knee.rotation_euler.x = R(REST_KNEE)
    rig.thigh_len = KNEE_Z
    rig.shin_len = rig.leg_len - KNEE_Z
    # 팔 (어깨 + 팔꿈치 + 손 엠프티). 팔꿈치는 ZXY: z=아래팔 비틀기, x=굽힘
    for sx, nm in ((-1, "l"), (1, "r")):
        sh = A.empty("honey_arm_" + nm, (sx * SHOULDER_X, 0.0, SHOULDER_Z), hips)
        up = A.meta("honey_armup_" + nm, [
            ("BALL", (0, 0, 0.0), 0.075, None, None, 2.0),
            ("CAPSULE", (0, 0, -0.052), 0.062, (0.05, 0, 0), (0, R(90), 0), 2.0),
        ], res=0.008, parent=sh)
        el = A.empty("honey_fore_" + nm, (0, 0, -L_UP), sh)
        el.rotation_mode = "ZXY"
        lo = A.meta("honey_armlo_" + nm, [
            ("CAPSULE", (0, 0, -0.045), 0.058, (0.045, 0, 0), (0, R(90), 0), 2.0),
            ("ELLIPSOID", (0, -0.006, -0.1), 1.0, (0.06, 0.066, 0.05), None, 2.0),
        ], res=0.008, parent=el)
        for ob in (up, lo):
            for m in mats:
                ob.data.materials.append(m)
            limbs.append(ob)
        _mantle_upperarm(up)
        _all_black(lo)
        zmin = min(v.co.z for v in lo.data.vertices)
        for k in range(4):
            A.claw_mesh("claw", 0.04, 0.0055, claw, lo, ((k - 1.5) * 0.011, -0.02, zmin + 0.016),
                        rot=(R(-55), 0, (k - 1.5) * R(-7)), a0=8, a1=60)
        hand = A.empty("honey_hand_" + nm, (0, -0.012, -L_LO), el)
        setattr(rig, "arm_" + nm, sh)
        setattr(rig, "fore_" + nm, el)
        setattr(rig, "hand_" + nm, hand)
        setattr(rig, "_upmesh_" + nm, up)
    rig.limbs = limbs
    rig.biped = True
    rig.kind_body = "honey_biped"
    # 발바닥이 z=0 에 닿게
    hips.location.z = rig.leg_len - 0.006
    rig.hip_z = hips.location.z
    rig.sh_z = SHOULDER_Z

    if fur:
        d = fur_density
        ps = A.add_fur(torso, "black", 2, int(6500 * d), 0.026, children=7, seed=11, clump=0.35)
        A.comb_fur(torso, ps, 0.026, 0.85, (0, 0.1, -0.7))
        ps = A.add_fur(torso, "mantle", 3, int(6500 * d), 0.03, children=8, seed=12, clump=0.25)
        A.comb_fur(torso, ps, 0.03, 0.75, (0, 0.2, -0.75))
        ps = A.add_fur(torso, "chest", 6, int(2600 * d), 0.024, children=7, seed=13, clump=0.35)
        A.comb_fur(torso, ps, 0.024, 0.85, (0, -0.1, -0.7))
        for i, ob in enumerate(limbs):
            n_f = 750 if ("thigh" in ob.name or "shin" in ob.name) else 1300
            ps = A.add_fur(ob, "black", 2, int(n_f * d), 0.02, children=6, seed=20 + i, clump=0.3)
            A.comb_fur(ob, ps, 0.02, 0.85, (0, 0.05, -0.7))
        for i, nm in enumerate(("l", "r")):
            ob = getattr(rig, "_upmesh_" + nm)
            ps = A.add_fur(ob, "mantle", 3, int(500 * d), 0.022, children=6, seed=40 + i, clump=0.25)
            A.comb_fur(ob, ps, 0.022, 0.75, (0, 0.05, -0.7))
    arms_rest(rig)
    return rig


# ====================================================================== 허니: 관절 도우미
def _sx(side):
    return -1.0 if side == "l" else 1.0


def _sides(side):
    return ("l", "r") if side in ("both", "lr", None) else (side,)


def arm(rig, side, fwd=0.0, out=8.0, bend=15.0, twist=0.0, amt=1.0, roll=0.0):
    """FK 팔. fwd: 앞으로 들기(도; 0=아래로 늘어뜨림, 90=수평 앞, 180=머리 위, 음수=뒤로),
    out: 옆(바깥)으로 벌리기(도; 음수=몸 안쪽), bend: 팔꿈치 굽힘(도; +=아래팔이 앞/위로),
    twist: 팔 전체를 세로축으로 돌림(도; +=아래팔이 몸 안쪽(가슴 앞)으로), roll: 아래팔 비틀기(도)."""
    s = 1.0 if side == "l" else -1.0
    sh = getattr(rig, "arm_" + side)
    el = getattr(rig, "fore_" + side)
    _set_euler(sh, (R(-fwd), s * R(out), s * R(twist)), amt)
    _set_euler(el, (R(-bend), 0.0, s * R(roll)), amt)


def arms_rest(rig, amt=1.0):
    arm(rig, "l", 5, 11, 16, amt=amt)
    arm(rig, "r", 5, 11, 16, amt=amt)


def reach(rig, side, target, pole=(0.0, 0.6, -1.0), amt=1.0, roll=0.0):
    """IK: 손바닥 중심(rig.hand_*)을 target 으로. target/pole 은 허니 hips 로컬 좌표
    (x: 오른쪽 +, y: 뒤 +, z: 위 +; hips 원점 = 엉덩이 관절, 어깨는 z≈0.215, x=±0.132).
    pole: 팔꿈치가 향할 방향 (바깥쪽 x 부호는 자동: pole x 는 '바깥 +' 로 적는다)."""
    s = _sx(side)
    sh = getattr(rig, "arm_" + side)
    el = getattr(rig, "fore_" + side)
    S = Vector(sh.location)
    T = Vector(target)
    p = Vector((pole[0] * s, pole[1], pole[2]))
    d = T - S
    dist = max(0.03, min(L_UP + L_LO - 1e-4, d.length))
    dh = d.normalized() if d.length > 1e-6 else Vector((0, 0, -1))
    ca = (L_UP ** 2 + dist ** 2 - L_LO ** 2) / (2 * L_UP * dist)
    a = math.acos(max(-1.0, min(1.0, ca)))
    ce = (L_UP ** 2 + L_LO ** 2 - dist ** 2) / (2 * L_UP * L_LO)
    bend = math.pi - math.acos(max(-1.0, min(1.0, ce)))
    pp = p - dh * p.dot(dh)
    if pp.length < 1e-5:
        pp = Vector((0, 1, 0)) - dh * dh.y
    pp.normalize()
    u = dh * math.cos(a) + pp * math.sin(a)
    E = S + u * L_UP
    f = (S + dh * dist) - E
    fp = f - u * f.dot(u)
    if fp.length < 1e-6:
        fp = -pp
    fp.normalize()
    Z = -u
    Y = -fp
    X = Y.cross(Z)
    m = Matrix((X, Y, Z)).transposed()
    _set_rot(sh, m.to_quaternion(), amt)
    _set_euler(el, (-bend, 0.0, s * R(roll)), amt)


def _hips_local(rig, world_pt):
    return world_matrix(rig.hips).inverted() @ Vector(world_pt)


def _lean_core(rig, deg, amt, lift=0.0):
    """상체(hips) 앞/뒤로 기울이고 다리는 반대로 돌려 발이 바닥에 남게."""
    x = R(deg) * amt
    rig.hips.rotation_euler.x += x
    rig.leg_l.rotation_euler.x -= x
    rig.leg_r.rotation_euler.x -= x
    rig.hips.location.z += lift * amt


def head(rig, turn=0.0, up=0.0, roll=0.0, amt=1.0):
    """고개: turn +=리그 오른쪽(+X)으로 돌림, up +=주둥이/부리 들기(음수=숙임), roll +=정수리가 오른쪽(+X)으로 기욺.
    허니(rig.neck)·아델(rig.head) 공용. 허니는 기본 주둥이 들림(NECK_UP)이 더해져 있다."""
    if getattr(rig, "kind", "") == "honey":
        tgt = (R(-NECK_UP - up), R(roll), R(turn))
        _set_euler(rig.neck, tgt, amt)
    else:
        _set_euler(rig.head, (R(-up), R(roll), R(turn)), amt)


def look_at(rig, point, amt=1.0, max_turn=80.0, up=True):
    """고개를 월드 점(카메라 위치, 상대 캐릭터 머리 등)으로 돌린다. 허니/아델.
    '카메라 보고 얼어붙기': HB.look_at(S.honey, CAM.loc)."""
    piv = rig.neck if getattr(rig, "kind", "") == "honey" else rig.head
    par = piv.parent
    m = world_matrix(par) @ Matrix.Translation(piv.location)
    p = m.inverted() @ Vector(point)
    ang = math.degrees(math.atan2(p.x, -p.y))
    ang = max(-max_turn, min(max_turn, ang))
    el = math.degrees(math.atan2(p.z, math.hypot(p.x, p.y))) if up else 0.0
    el = max(-25.0, min(25.0, el))
    if getattr(rig, "kind", "") == "honey":
        _set_euler(piv, (R(-NECK_UP - el), piv.rotation_euler.y, R(ang)), amt)
    else:
        _set_euler(piv, (R(-el), piv.rotation_euler.y, R(ang)), amt)


# ====================================================================== 허니: 포즈 라이브러리
def arms_crossed(rig, amt=1.0):
    """팔짱 (시트콤 기본 '못마땅' 포즈). 오른팔이 위."""
    reach(rig, "l", (0.075, -0.125, 0.17), pole=(1.0, 0.2, -0.6), amt=amt)
    reach(rig, "r", (-0.07, -0.145, 0.19), pole=(1.0, 0.25, -0.5), amt=amt)


def hands_on_hips(rig, amt=1.0):
    """양손 허리 (팔꿈치 바깥으로, 가슴 펴고 턱 살짝 듦)."""
    for s in ("l", "r"):
        reach(rig, s, (_sx(s) * 0.128, 0.012, 0.08), pole=(1.0, 0.55, 0.3), amt=amt, roll=-30)
    _lean_core(rig, -4, amt)
    _set_euler(rig.neck, (rig.neck.rotation_euler.x - R(5) * amt, rig.neck.rotation_euler.y, rig.neck.rotation_euler.z), 1.0)


def hand_on_hip(rig, side="l", amt=1.0):
    """한 손만 허리."""
    reach(rig, side, (_sx(side) * 0.128, 0.012, 0.08), pole=(1.0, 0.55, 0.3), amt=amt, roll=-30)


def shrug(rig, amt=1.0, side="both"):
    """으쓱: 어깨 올리고 팔꿈치 옆구리, 아래팔 바깥·앞으로 펼쳐 손바닥 위, 고개 갸웃."""
    for s in _sides(side):
        sh = getattr(rig, "arm_" + s)
        sh.location.z += 0.022 * amt
        reach(rig, s, (_sx(s) * 0.215, -0.12, 0.15 + 0.022), pole=(0.3, 0.6, -1.0), amt=amt, roll=-70)
    rig.neck.rotation_euler.y += R(9) * amt
    rig.neck.location.z -= 0.008 * amt


def point(rig, side="r", target=None, amt=1.0, local_dir=None, look=True):
    """가리키기: 팔을 거의 쭉 펴서 target(월드 xyz 점)을 가리킨다.
    target=None 이면 local_dir(리그 로컬 방향 벡터, 기본 정면 (0,-1,0.1))로. look=True 면 고개도 같이."""
    s = _sx(side)
    sh = getattr(rig, "arm_" + side)
    S = Vector(sh.location)
    if target is not None:
        d = _hips_local(rig, target) - S
    else:
        ld = Vector(local_dir or (s * 0.15, -1.0, 0.12))
        d = rig.hips.matrix_basis.to_3x3().inverted() @ ld
    d.normalize()
    reach(rig, side, S + d * (L_UP + L_LO) * 0.97, pole=(0.6, 0.3, -1.0), amt=amt)
    if look and target is not None:
        look_at(rig, target, amt * 0.8)


def wave(rig, side="r", t=0.0, amt=1.0, hz=2.0):
    """손 흔들기: 손을 어깨 위 바깥으로 들고 좌우로 흔든다 (t: 컷 시간, 매 프레임 넘겨줄 것)."""
    s = _sx(side)
    w = math.sin(2 * math.pi * hz * t)
    tgt = (s * (0.2 + 0.045 * w), -0.06, 0.38 - 0.012 * abs(w))
    reach(rig, side, tgt, pole=(1.0, 0.2, -0.4), amt=amt, roll=40)


def facepalm(rig, side="r", amt=1.0):
    """얼굴에 손 (한숨): 손바닥을 눈 위에, 고개 숙임."""
    rig.neck.rotation_euler.x += R(14) * amt
    eyes = [world_matrix(e).translation for e in rig.eyes]
    c = sum(eyes, Vector()) / len(eyes)
    hl = _hips_local(rig, c)
    tgt = hl + Vector((_sx(side) * 0.01, -0.04, -0.005))
    reach(rig, side, tgt, pole=(0.4, -0.1, -1.0), amt=amt, roll=-20)


def _leg_aim(rig, side, thigh_dir, shin_dir, amt=1.0):
    """다리 2관절 조준 (hips 로컬 방향): 허벅지가 thigh_dir, 정강이가 shin_dir 를 향하게.
    무릎은 경첩 하나(knee x +=굽힘)라 정강이는 허벅지 기준 '뒤(+Y)' 로만 접힌다."""
    lg = getattr(rig, "leg_" + side)
    kn = getattr(rig, "knee_" + side)
    T = Vector(thigh_dir).normalized()
    Sd = Vector(shin_dir).normalized()
    yv = Sd - T * Sd.dot(T)
    if yv.length < 1e-4:
        yv = Vector((0, 1, 0)) - T * T.y
        a = 0.0
    else:
        a = T.angle(Sd)
    Y = yv.normalized()
    Z = -T
    X = Y.cross(Z)
    m = Matrix((X, Y, Z)).transposed()
    _set_rot(lg, m.to_quaternion(), amt)
    kn.rotation_euler.x = _lerp(kn.rotation_euler.x, a, amt)


# ---- 좌판 앞 모서리 찾기 (세트 메시에 아래로 광선; 결과 캐시)
_BVH_CACHE = {}
_EDGE_CACHE = {}
_CHAR_ROOTS = ("honey_root", "adele_root", "larry_root")


def _seat_candidates(x0, x1, y0, y1, z0, z1):
    out = []
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        top = ob
        while top.parent is not None:
            top = top.parent
        if top.name.split(".")[0] in _CHAR_ROOTS:
            continue
        mw = world_matrix(ob)
        cs = [mw @ Vector(c) for c in ob.bound_box]
        if (max(c.x for c in cs) < x0 or min(c.x for c in cs) > x1 or max(c.y for c in cs) < y0
                or min(c.y for c in cs) > y1 or max(c.z for c in cs) < z0 or min(c.z for c in cs) > z1):
            continue
        out.append((ob, mw))
    return out


def _bvh(ob):
    from mathutils.bvhtree import BVHTree
    k = ob.as_pointer()
    if k not in _BVH_CACHE:
        dg = bpy.context.evaluated_depsgraph_get()
        _BVH_CACHE[k] = BVHTree.FromObject(ob, dg)
    return _BVH_CACHE[k]


def _probe_edge(px, py, z, fx, fy, maxd=0.42, step=0.01, drop=0.06):
    """(px,py) 에서 (fx,fy) 방향으로 나가며 좌판 윗면(높이 >= z-drop)이 끝나는 거리(m).
    None = maxd 까지 계속 좌판(바닥/깊은 소파), 0 = 출발점 아래에 아무것도 없음(공중)."""
    ex, ey = px + fx * maxd, py + fy * maxd
    objs = _seat_candidates(min(px, ex) - 0.02, max(px, ex) + 0.02, min(py, ey) - 0.02, max(py, ey) + 0.02,
                            z - 0.3, z + 0.15)
    if not objs:
        return 0.0
    rays = []
    for ob, mw in objs:
        inv = mw.inverted()
        d = (inv.to_3x3() @ Vector((0, 0, -1))).normalized()
        rays.append((_bvh(ob), mw, inv, d))
    s = 0.0
    while s <= maxd + 1e-6:
        o = Vector((px + fx * s, py + fy * s, z + 0.15))
        tz = None
        for bvh, mw, inv, d in rays:
            hit = bvh.ray_cast(inv @ o, d)
            if hit[0] is not None:
                hz = (mw @ hit[0]).z
                tz = hz if tz is None else max(tz, hz)
        if tz is None or tz < z - drop:
            return s
        s += step
    return None


def _sit_plan(rig, x, y, z, turn, legs=85.0, style="auto", edge="auto", knee=None):
    """앉은 다리 계획: 모드(dangle=무릎을 좌판 모서리에 걸치고 정강이 늘어뜨림 / knees_up=좌판(바닥)에
    발바닥 대고 무릎 세움 / out=다리 앞으로 쭉 / tuck=양반다리), 몸을 앞으로 당길 거리(shift), 다리별 여유(gap)."""
    Lt = rig.thigh_len
    reach_k = SIT_SLIDE + Lt * math.sin(R(legs))
    plan = dict(mode="dangle", shift=0.0, gap={"l": 0.0, "r": 0.0}, legs=legs, knee=knee)
    if style in ("tuck", "cross", "out", "knees_up"):
        plan["mode"] = "tuck" if style == "cross" else style
        return plan
    if edge is False or edge is None:
        return plan
    if isinstance(edge, (int, float)) and not isinstance(edge, bool):
        edges = {"l": float(edge), "r": float(edge)}
    else:
        if z < 0.06:                      # 바닥에 앉음: 발이 내려갈 곳이 없다
            plan["mode"] = "knees_up"
            return plan
        key = (round(x, 3), round(y, 3), round(z, 3), round(turn, 3))
        edges = _EDGE_CACHE.get(key)
        if edges is None:
            fx, fy = math.sin(turn), -math.cos(turn)
            rx, ry = math.cos(turn), math.sin(turn)
            edges = {}
            for s in ("l", "r"):
                hx, hy = x + rx * _sx(s) * LEG_X, y + ry * _sx(s) * LEG_X
                edges[s] = _probe_edge(hx, hy, z, fx, fy)
            _EDGE_CACHE[key] = edges
    if any(e is None for e in edges.values()):
        plan["mode"] = "knees_up"
        return plan
    need = max(edges.values()) - 0.012 - reach_k
    if need > SIT_MAX_SHIFT + 0.03:       # 너무 깊은 좌판: 발바닥을 방석에 대고 무릎 세움
        plan["mode"] = "knees_up"
        return plan
    sh = max(0.0, min(SIT_MAX_SHIFT, need))
    plan["shift"] = sh
    plan["gap"] = {s: e - 0.012 - reach_k - sh for s, e in edges.items()}
    return plan


def _sit_legs_dirs(rig, plan, s):
    """rig 로컬(엉덩이 회전 전) 허벅지/정강이 방향."""
    sx = _sx(s)
    mode = plan["mode"]
    th = R(plan["legs"])
    if mode == "knees_up":
        T = Vector((sx * 0.2, -math.sin(R(122)), -math.cos(R(122))))
        Sd = Vector((sx * 0.03, -math.sin(R(12)), -math.cos(R(12))))
    elif mode == "out":
        T = Vector((sx * 0.12, -math.sin(th), -math.cos(th)))
        Sd = Vector((sx * 0.12, -math.sin(th - R(12)), -math.cos(th - R(12))))
    elif mode == "tuck":     # 양반다리: 무릎 바깥·앞, 정강이는 몸 앞으로 엇갈림 (왼쪽이 조금 앞)
        T = Vector((sx * 0.64, -0.74, 0.1))
        Sd = Vector((-sx * 0.92, -0.34 if s == "l" else -0.22, -0.2))
    else:                    # dangle
        gap = plan["gap"].get(s, 0.0)
        phi = R(10.0 + 50.0 * max(0.0, min(1.0, gap / 0.04)))
        T = Vector((sx * 0.1, -math.sin(th), -math.cos(th)))
        Sd = Vector((sx * 0.04, -math.sin(phi), -math.cos(phi)))
    if plan.get("knee") is not None and mode in ("dangle", "out"):
        a = th - R(plan["knee"])
        Sd = Vector((sx * 0.04, -math.sin(a), -math.cos(a)))
    return T, Sd


def sit(rig, amt=1.0, legs=85.0, knee=None, style="auto", edge="auto"):
    """앉기(소파/의자/바닥): 엉덩이 바닥을 리그 원점 높이로 내리고 허벅지 앞으로(legs: 수직 아래 기준 앞으로 든
    각도, 85≈수평), 무릎 굽혀 정강이를 좌판 앞으로 늘어뜨림. 손은 무릎 위.
    style: 'auto'(기본: 좌판 앞 모서리를 찾아 무릎을 걸치고 정강이 늘어뜨림 — 모서리가 무릎보다 멀면 몸을
           최대 SIT_MAX_SHIFT 만큼 앞으로 당김; 바닥이나 아주 깊은 좌판이면 'knees_up'),
           'knees_up'(발바닥 좌판에, 무릎 세움), 'tuck'/'cross'(양반다리), 'out'(예전처럼 다리 앞으로 쭉).
    knee: 무릎 굽힘(도) 직접 지정 (None=자동). edge: 'auto' | False(탐색·당김 없이 늘어뜨림) | 숫자(엉덩이에서
    앞 모서리까지 m). 실제 자리 잡기는 sit_at() 사용. 팔은 이 뒤에 다른 포즈(arms_crossed 등)를 덧불러도 된다."""
    if isinstance(edge, dict):
        plan = edge
    else:
        lo = rig.root.location
        plan = _sit_plan(rig, lo.x, lo.y, lo.z, rig.root.rotation_euler.z, legs, style, edge, knee)
    sh = plan["shift"] * amt
    if sh:
        tz = rig.root.rotation_euler.z
        rig.root.location.x += math.sin(tz) * sh
        rig.root.location.y -= math.cos(tz) * sh
    hz = -rig.torso_zmin - 0.01
    rig.hips.location.z = _lerp(rig.hips.location.z, hz, amt)
    rig.hips.rotation_euler.x += R(-6) * amt
    hinv = rig.hips.matrix_basis.to_3x3().inverted()
    for s in ("l", "r"):
        lg = getattr(rig, "leg_" + s)
        lg.location.y -= SIT_SLIDE * amt
        T, Sd = _sit_legs_dirs(rig, plan, s)
        _leg_aim(rig, s, hinv @ T, hinv @ Sd, amt)
        paw = (_sx(s) * 0.12, -0.1, 0.045) if plan["mode"] == "tuck" else (_sx(s) * 0.11, -0.13, 0.03)
        reach(rig, s, paw, pole=(0.8, 0.6, -0.2), amt=amt)
    return plan


def sit_at(S, rig, x, y, seat_z, turn=0.0, amt=1.0, hop_h=0.12, legs=85.0, knee=None, style="auto", edge="auto"):
    """앉은 자세로 (x,y) 의 좌판 높이 seat_z 에 놓는다 (turn 라디안: 정면 방향, 0=카메라(-Y) 쪽).
    amt 0→1 로 바닥에서 뛰어올라 앉는 전환(hop_h 높이 포물선). 소파: S.AN['couch_seat_left'] 등
    (x, y-0.08, z-0.02 정도가 방석 앞쪽). 아델에게는 adele_sit_at 을 쓸 것.
    legs/knee/style/edge 는 sit() 과 같음. 기본(auto)은 무릎을 좌판 앞 모서리에 걸치고 정강이를 늘어뜨리며,
    그러려고 (x,y) 에서 최대 SIT_MAX_SHIFT(0.15m) 앞으로 당겨 앉힐 수 있다 (edge=False 면 그대로)."""
    k = _ease(amt)
    plan = _sit_plan(rig, x, y, seat_z, turn, legs, style, edge, knee)
    z = seat_z * k + hop_h * math.sin(math.pi * min(1.0, amt))
    S.place(rig, x, y, turn, z)
    sit(rig, k, edge=plan)
    return plan


def lean(rig, amt=1.0, deg=18.0):
    """상체 기울이기: deg + = 앞으로(속삭이기/들이대기), - = 뒤로(놀라 물러남). 발은 바닥에 남는다."""
    _lean_core(rig, deg, amt)


def rear_up(rig, amt=1.0):
    """일어서 위협/'덤벼' 자세: 몸 뒤로 젖히고 까치발, 두 팔 앞으로 들어 발톱 펼침, 주둥이 듦."""
    _lean_core(rig, -10, amt, lift=0.018)
    for s in ("l", "r"):
        reach(rig, s, (_sx(s) * 0.17, -0.17, 0.3), pole=(1.0, 0.3, -0.6), amt=amt, roll=0)
    rig.neck.rotation_euler.x -= R(8) * amt


def dig(rig, amt=1.0, t=0.0, hz=3.5):
    """땅파기: 네발 웅크림(상체 앞으로 ~75도, 뒷다리는 무릎 굽혀 쪼그림), 앞발로 번갈아 긁기 (t: 컷 시간).
    amt 로 서기↔웅크림 전환."""
    pitch = 75.0 * amt
    x = R(pitch)
    rig.hips.rotation_euler.x += x
    # 쪼그려 앉기: 허벅지는 앞-아래(세계 기준 앞으로 th), 정강이는 뒤로(sh) → 무릎 굽힘 th+sh, 엉덩이 내려감
    th, sh = R(DIG_THIGH) * amt, R(DIG_SHIN) * amt
    for s in ("l", "r"):
        lg = getattr(rig, "leg_" + s)
        lg.rotation_euler.x -= x + th
        getattr(rig, "knee_" + s).rotation_euler.x += th + sh
    Lt, Ls = rig.thigh_len, rig.shin_len
    rig.hips.location.z -= Lt * (1 - math.cos(th)) + Ls * (1 - math.cos(sh)) + 0.004 * amt
    # 목: 머리가 앞(약간 아래)을 보게
    rig.neck.rotation_euler.x -= x * 0.8
    # 앞발: 어깨 앞 바닥 위를 번갈아 긁기 (hips 로컬로 변환)
    mh = rig.hips.matrix_basis.copy()
    mh_inv = mh.inverted()
    for i, s in enumerate(("l", "r")):
        ph = 2 * math.pi * hz * t + (0 if s == "l" else math.pi)
        sc = math.sin(ph)
        floor_pt = Vector((_sx(s) * 0.1, -0.33 - 0.04 * sc, 0.035 + 0.03 * max(0.0, math.cos(ph))))
        reach(rig, s, mh_inv @ floor_pt, pole=(0.5, 1.0, 0.0), amt=amt, roll=0)   # floor_pt: 리그 로컬(바닥 z=0)


def hold(rig, side, prop_obj, loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    """소품을 손(rig.hand_l/r)에 붙인다 (매 프레임 호출; 엔진 리셋이 부모를 푼다).
    손 엠프티 로컬: -Z = 손끝 방향(아래팔 연장), -Y = 손바닥 앞(발톱 쪽), 단위 m."""
    hand = getattr(rig, "hand_" + side)
    if prop_obj.parent is not hand:
        prop_obj.parent = hand
        prop_obj.matrix_parent_inverse.identity()
    prop_obj.location = loc
    prop_obj.rotation_euler = rot
    if scale is not None:
        prop_obj.scale = scale if hasattr(scale, "__len__") else (scale,) * 3
    return prop_obj


# ====================================================================== 허니: 걷기
def step_cycle(rig, ph, stride=14.0, swing=22.0):
    """ph: 걸음 위상(rad). stride: 다리 앞뒤 각도(도), swing: 팔 흔들기(도). 앞으로 가는 다리는 무릎을 굽혀 들림."""
    s, c = math.sin(ph), math.cos(ph)
    a_l, a_r = -R(stride) * s, R(stride) * s          # 음수 = 앞으로
    # 앞으로 가는(들린) 다리는 무릎을 굽혀 발을 든다; 디딘 다리는 무릎 살짝만.
    kb = R(10.0 + 2.0 * stride) * min(1.0, stride / 8.0)
    sw_l, sw_r = max(0.0, c), max(0.0, -c)
    rig.leg_l.rotation_euler.x = a_l - kb * 0.45 * sw_l
    rig.leg_r.rotation_euler.x = a_r - kb * 0.45 * sw_r
    rig.knee_l.rotation_euler.x = R(REST_KNEE) + kb * sw_l
    rig.knee_r.rotation_euler.x = R(REST_KNEE) + kb * sw_r
    arm(rig, "l", -swing * s + 5, 11, 18 + 14 * max(0.0, -s))
    arm(rig, "r", swing * s + 5, 11, 18 + 14 * max(0.0, s))
    L = rig.leg_len
    rig.hips.location.z = rig.hip_z - L * (1 - math.cos(R(stride) * abs(s))) - 0.006 * abs(c)
    rig.hips.rotation_euler = (R(3), R(3) * s, R(5) * s)
    rig.neck.rotation_euler.z = -R(4) * s


def _path_speed(p0, p1, t0, t1, t, posfn):
    dt = 1.0 / 48
    a, b = posfn(max(t0, t - dt)), posfn(min(t1, t + dt))
    span = max(1e-4, min(t1, t + dt) - max(t0, t - dt))
    return math.hypot(b[0] - a[0], b[1] - a[1]) / span


def walk(S, rig, p0, p1, t0, t1, t, rate=1.9, turn_to=None, z=0.0, turn_from=None):
    """허니 두발 걷기 p0→p1 (t0..t1 초). 끝나면 turn_to(라디안, face_dir 결과) 쪽으로 0.3초 동안 돈다.
    turn_from: 출발 때 이 방향에서 진행 방향으로 0.25초 동안 돌아섬(None=처음부터 진행 방향).
    보폭은 이동 속도로 자동 계산(발 미끄러짐 최소). rate: 초당 걸음 사이클 수(한 사이클 = 양발 한 번씩)."""
    from engine import ease, lin, lerp, vlerp, face_dir

    def pos(tt):
        x = lin(tt, t0, t1)
        x = x * x * (3 - 2 * x) * 0.35 + x * 0.65
        return vlerp(p0, p1, x)
    px, py = pos(t)
    walking = t0 < t < t1
    d = face_dir(p1[0] - p0[0], p1[1] - p0[1])
    turn = _turn(t, t0, t1, d, turn_from, turn_to, 0.3)
    S.place(rig, px, py, turn, z)
    if walking:
        v = _path_speed(p0, p1, t0, t1, t, pos)
        L = rig.leg_len
        st = math.degrees(math.asin(min(0.6, v / (4 * rate * L)))) * 1.1
        amp = min(1.0, (t - t0) / 0.2, (t1 - t) / 0.2)
        st = max(st, 6.0) * amp
        step_cycle(rig, (t - t0) * 2 * math.pi * rate, st, (12 + st) * amp)
    return walking


# ====================================================================== 아델 (모델은 animals.build_adele 그대로)
def adele_flip(rig, side, up=0.0, fwd=0.0, twist=None, amt=1.0):
    """아델 날개. up: 바깥(옆)으로 들기(도; 0=늘어뜨림, 90=수평, 150=머리 위),
    fwd: 앞으로 들기(도; +=앞(-Y), -=뒤로 젖힘). twist: 날개를 길이 축으로 비틀기(도; None=자동:
    든 만큼 넓은 면을 앞(카메라)쪽으로 돌려 '선'처럼 안 보이게). 좌우 대칭은 자동."""
    f = rig.flip_l if side == "l" else rig.flip_r
    s = 1.0 if side == "l" else -1.0
    y = s * R(up)
    if twist is None:
        tw = s * R(75) * min(1.0, abs(up) / 90.0 + abs(fwd) / 180.0)
    else:
        tw = s * R(twist)
    m = Euler((R(-fwd), y, 0), 'XYZ').to_matrix() @ Matrix.Rotation(tw, 3, 'Z')
    _set_rot(f, m.to_quaternion(), amt)


def adele_flip_dir(rig, side, d, amt=1.0, twist=None):
    """날개 끝이 몸(body) 로컬 방향 d 를 향하게. d 는 (x: 오른쪽+, y: 뒤+, z: 위+)."""
    d = Vector(d).normalized()
    x = math.asin(max(-1.0, min(1.0, d.y)))
    y = math.atan2(-d.x, -d.z)
    s = 1.0 if side == "l" else -1.0
    up = math.degrees(y) * s
    adele_flip(rig, side, up, -math.degrees(x), twist=twist, amt=amt)


_MX = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, 1)))


def adele_flip_aim(rig, side, d, face=(0, -1, 0), amt=1.0):
    """날개를 방향+면으로 조준 (왼쪽 기준 좌표로 적으면 오른쪽은 자동 거울).
    d: 날개 끝 방향 (몸 로컬, '왼쪽 날개' 기준: x -=바깥, +=몸 안쪽(가슴 앞 가로지름), y -=앞, z +=위).
    face: 날개 바깥 면(검은 면)이 향할 방향 (같은 좌표; 기본 (0,-1,0)=정면/카메라). 흰 안쪽 면을 보이려면 반대로."""
    f = rig.flip_l if side == "l" else rig.flip_r
    d = Vector(d).normalized()
    fc = Vector(face)
    fp = fc - d * fc.dot(d)
    if fp.length < 1e-5:
        fp = Vector((-1, 0, 0)) - d * (-d.x)
    fp.normalize()
    Z = -d
    X = -fp                 # 왼날개: 바깥(검은) 면 노멀 = 로컬 -X
    Y = Z.cross(X)
    m = Matrix((X, Y, Z)).transposed()
    if side != "l":
        m = _MX @ m @ _MX
    _set_rot(f, m.to_quaternion(), amt)


def adele_step(S, rig, ph, amp=1.0, stride=0.0, flips=True):
    """아델 두발 걸음 한 프레임: 발을 번갈아 들고 내딛으며 디딘 발 쪽으로 뒤뚱.
    ph: 위상(rad), amp: 0..1 세기, stride: 디딘 발이 리그 기준 뒤로 미끄러지는 거리(m; adele_walk 가 속도로 계산,
    0 이면 제자리 걸음). 발: rig.feet[0]=왼(-X), [1]=오른(+X)."""
    for foot, off in zip(rig.feet, (0.0, math.pi)):
        u = ((ph + off) / (2 * math.pi)) % 1.0
        if u < 0.5:          # 디딤: 바닥에 붙어 뒤로 (몸이 앞으로 가므로 세계에선 정지)
            k = u / 0.5
            dy = _lerp(-0.5, 0.5, k) * stride
            lift = 0.0
            rot = 0.0
        else:                # 들기: 앞으로 옮기며 들어올림
            k = (u - 0.5) / 0.5
            dy = _lerp(0.5, -0.5, _ease(k)) * stride
            lift = math.sin(math.pi * k)
            rot = lift
        foot.location.y += dy * amp
        foot.location.z += 0.032 * lift * amp
        foot.rotation_euler.x += R(14) * rot * amp
    s = math.sin(ph)
    S.adele_body(roll=-R(8) * s * amp, bob=0.012 * abs(math.cos(ph)) * amp)
    if flips:
        adele_flip(rig, "l", 22 + 12 * s * amp)
        adele_flip(rig, "r", 22 - 12 * s * amp)
    rig.head.rotation_euler.y = R(5) * s * amp


def adele_walk(S, rig, p0, p1, t0, t1, t, rate=2.4, turn_to=None, flips=True, turn_from=None):
    """아델 뒤뚱 걷기 p0→p1 (t0..t1). 발이 번갈아 들리고 디딘 발은 미끄러지지 않는다.
    turn_to: 도착 후 0.25초 동안 돌아설 방향(라디안). rate: 초당 걸음 사이클 수.
    flips=False 면 날개는 건드리지 않음(걸으며 다른 날개 포즈를 쓸 때)."""
    from engine import ease, lin, lerp, vlerp, face_dir

    def pos(tt):
        x = lin(tt, t0, t1)
        x = x * x * (3 - 2 * x) * 0.3 + x * 0.7
        return vlerp(p0, p1, x)
    px, py = pos(t)
    walking = t0 < t < t1
    d = face_dir(p1[0] - p0[0], p1[1] - p0[1])
    turn = _turn(t, t0, t1, d, turn_from, turn_to, 0.25)
    S.place(rig, px, py, turn)
    if walking:
        v = _path_speed(p0, p1, t0, t1, t, pos)
        amp = min(1.0, (t - t0) / 0.15, (t1 - t) / 0.15)
        adele_step(S, rig, (t - t0) * 2 * math.pi * rate, amp, stride=v / (2 * rate), flips=flips)
    return walking


def _to_left(side, d):
    d = Vector(d)
    return Vector((-d.x, d.y, d.z)) if side != "l" else d


def adele_pose_hands_on_hips(rig, amt=1.0):
    """아델 '허리에 손': 날개를 바깥·뒤로 벌려(검은 면이 앞) 팔꿈치 벌린 실루엣, 가슴 내밀고 몸 뒤로, 턱 듦."""
    for s in ("l", "r"):
        adele_flip_aim(rig, s, (-0.6, 0.22, -0.77), face=(-0.25, -1, 0), amt=amt)
    rig._tilt = _lerp(rig._tilt, R(-7), amt)
    rig.head.rotation_euler.x += R(-8) * amt


def adele_pose_point(rig, side="r", target=None, amt=1.0, local_dir=None, look=True):
    """아델 가리키기: 날개를 target(월드 점) 쪽으로 쭉 뻗음 (검은 면이 앞). target 없으면
    local_dir(몸 로컬 방향, x +=오른쪽; 기본 앞-옆-약간 위)."""
    s = _sx(side)
    if target is not None:
        piv = rig.flip_l if side == "l" else rig.flip_r
        mw = world_matrix(rig.body)
        p = mw.inverted() @ Vector(target)
        d = p - Vector(piv.location)
    else:
        d = Vector(local_dir or (s * 0.75, -0.6, 0.25))
    adele_flip_aim(rig, side, _to_left(side, d), face=(0, -1, 0.35), amt=amt)
    if look and target is not None:
        look_at(rig, target, amt * 0.8)


def adele_pose_shrug(rig, amt=1.0):
    """아델 으쓱: 양 날개 바깥·앞 아래로 벌리고 흰 안쪽 면이 위(손바닥 위), 몸 살짝 솟고 고개 갸웃."""
    for s in ("l", "r"):
        adele_flip_aim(rig, s, (-0.72, -0.4, -0.56), face=(0.35, 0.3, -1.0), amt=amt)
    rig._lift = _lerp(rig._lift, 0.012, amt)
    rig.head.rotation_euler.y += R(-12) * amt
    rig.head.location.z -= 0.006 * amt


def adele_pose_flail(rig, t, amt=1.0, hz=5.0):
    """아델 허둥지둥: 양 날개를 엇박으로 크게 퍼덕, 몸 흔들림 (t: 컷 시간). 표정 'shock'/'angry' 와 같이."""
    for s, off in (("l", 0.0), ("r", math.pi * 0.85)):
        w = math.sin(2 * math.pi * hz * t + off)
        adele_flip(rig, s, 85 + 55 * w, 15 * math.cos(2 * math.pi * hz * t + off), amt=amt)
    rig._roll = _lerp(rig._roll, R(6) * math.sin(2 * math.pi * hz * 0.5 * t), amt)
    rig._lift = _lerp(rig._lift, 0.01 * abs(math.sin(2 * math.pi * hz * t)), amt)


def adele_pose_arms_crossed(rig, amt=1.0):
    """아델 팔짱 흉내: 두 날개를 배 앞으로 가로질러 끝이 겹치게 (검은 면이 앞). 오른날개가 앞."""
    adele_flip_aim(rig, "l", (0.5, -0.8, -0.33), face=(0.15, -1, 0.3), amt=amt)
    adele_flip_aim(rig, "r", (0.5, -0.86, -0.25), face=(0.15, -1, 0.3), amt=amt)


def adele_pose_wave(rig, side="r", t=0.0, amt=1.0, hz=2.2):
    """아델 손 흔들기: 날개를 위·옆으로 들고 흔듦 (t: 컷 시간)."""
    w = math.sin(2 * math.pi * hz * t)
    adele_flip(rig, side, 125 + 22 * w, 10, amt=amt)


def adele_sit_at(S, rig, x, y, seat_z, turn=0.0, amt=1.0, hop_h=0.1):
    """아델 앉기: 엉덩이를 seat_z(좌판 높이)에, 몸 뒤로 기대고 발은 앞으로 내밀어 발바닥이 보이게.
    amt 0→1: 바닥에서 뛰어올라 앉기 전환. 소파 S.AN['couch_seat_right'] 등 (y 는 0.05~0.1 앞으로)."""
    k = _ease(amt)
    z = seat_z * k + hop_h * math.sin(math.pi * min(1.0, amt))
    S.place(rig, x, y, turn, z)
    rig._tilt = _lerp(rig._tilt, R(-12), k)
    rig._lift = _lerp(rig._lift, 0.01, k)
    for foot in rig.feet:
        foot.location.y -= 0.06 * k
        foot.location.z += 0.035 * k
        foot.rotation_euler.x += R(-55) * k


# ====================================================================== 래리 (두발)
def larry_walk_upright(S, rig, p0, p1, t0, t1, t, rate=2.2, turn_to=None, turn_from=None):
    """래리 두발 걷기: larry_pose('upright') + 몸 상하·좌우 뒤뚱, 팔 흔들기, 발 번갈아 내딛기, 꼬리 흔들기.
    (래리 다리 메시는 하나라 무릎 동작은 없다 — 짧은 종종걸음으로 보이게 보폭을 작게.)"""
    from engine import ease, lin, lerp, vlerp, face_dir
    import larry as L

    def pos(tt):
        x = lin(tt, t0, t1)
        x = x * x * (3 - 2 * x) * 0.3 + x * 0.7
        return vlerp(p0, p1, x)
    px, py = pos(t)
    walking = t0 < t < t1
    d = face_dir(p1[0] - p0[0], p1[1] - p0[1])
    turn = _turn(t, t0, t1, d, turn_from, turn_to, 0.3)
    S.place(rig, px, py, turn)
    L.larry_pose(rig, "upright")
    if walking:
        v = _path_speed(p0, p1, t0, t1, t, pos)
        amp = min(1.0, (t - t0) / 0.15, (t1 - t) / 0.15)
        ph = (t - t0) * 2 * math.pi * rate
        s = math.sin(ph)
        stride = min(0.05, v / (2 * rate))
        for foot, off in zip(rig.feet, (0.0, math.pi)):
            u = ((ph + off) / (2 * math.pi)) % 1.0
            if u < 0.5:
                dy, lift = _lerp(-0.5, 0.5, u / 0.5) * stride, 0.0
            else:
                k = (u - 0.5) / 0.5
                dy, lift = _lerp(0.5, -0.5, _ease(k)) * stride, math.sin(math.pi * k)
            foot.location.y += dy * amp
            foot.location.z += 0.014 * lift * amp
        rig.root.location.z += 0.01 * abs(math.cos(ph)) * amp
        rig.root.rotation_euler.y = -R(6) * s * amp
        rig.arm_l.rotation_euler.x += R(18) * s * amp
        rig.arm_r.rotation_euler.x -= R(18) * s * amp
        rig.tail.rotation_euler.y += R(15) * s * amp
        rig.neck.rotation_euler.y = R(4) * s * amp
    return walking


def walk_path(S, rig, pts, times, t, turn_to=None, **kw):
    """여러 점을 잇는 걷기 (가구 돌아가기). pts=[p0,p1,p2..], times=[t0,t1,t2..] (같은 개수).
    구간마다 걸음이 잠깐 느려지며 방향을 튼다. 리그 종류(허니/아델/래리)에 맞는 걷기를 자동 선택.
    kw 는 각 걷기 함수로 전달(rate 등). 반환: 걷는 중이면 True."""
    from engine import face_dir
    kind = getattr(rig, "kind", "")
    fn = walk if kind == "honey" else adele_walk if kind == "adele" else larry_walk_upright
    n = len(pts) - 1
    i = 0
    while i < n - 1 and t >= times[i + 1]:
        i += 1
    prev = None if i == 0 else face_dir(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
    nxt = turn_to if i == n - 1 else face_dir(pts[i + 2][0] - pts[i + 1][0], pts[i + 2][1] - pts[i + 1][1])
    return fn(S, rig, pts[i], pts[i + 1], times[i], times[i + 1], t, turn_to=nxt, turn_from=prev, **kw)


def larry_upright(S, rig, x, y, turn=0.0):
    """래리를 두 발로 세워 놓기 (가만히 서서 말할 때)."""
    import larry as L
    S.place(rig, x, y, turn)
    L.larry_pose(rig, "upright")


API_DOC = __doc__
