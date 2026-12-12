"""래리(너구리) — 옆집 사기꾼 이웃. 실사풍 캐릭터 (시리즈 고정 디자인).

animals.py 의 허니와 같은 방식: 메타볼 → 메시, 파티클 털(Principled Hair BSDF).
색은 버텍스 컬러 속성 'furcol' 로 칠한다 (R=멜라닌, G=그리즐(띠무늬 보호털) 양, B=붉은기).
털 셰이더는 Hair Info(Intercept/Random)로 보호털 끝을 검게, 그 아래를 희게 띠를 넣어
너구리 특유의 희끗희끗한 회갈색을 만든다. 같은 속성으로 피부(털 아래)도 칠한다.

좌표: 미터. 정면은 로컬 -Y. 좌/우(_l/_r)는 animals.py(아델 flip_l=-X)와 같은 규칙:
_l = -X 쪽(카메라를 볼 때 화면 왼쪽), _r = +X 쪽.

    import larry as L
    rig = L.build_larry((0, 0, 0), turn=0.0, pose="upright")
    L.larry_talk(rig, 0.3)          # 턱 열기 0..1
    L.larry_pose(rig, 0.5)          # 0=네발(stand) .. 1=두발로 서기(upright) 사이 보간
    prop.parent = rig.hand_r        # 소품은 손바닥 그립 엠프티에
"""
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animals as A  # noqa: E402

R = math.radians

# 네발 높이 기준점 (root 로컬)
HIP = (0.0, 0.12, 0.17)          # 엉덩이 관절 = spine 피벗
SHOULDER = (0.058, -0.215, -0.017)  # spine 로컬, x 는 ±
NECK = (0.0, -0.272, 0.032)        # spine 로컬
TAIL = (0.0, 0.085, 0.035)        # spine 로컬
UPPER_ARM = 0.072
FOREARM = 0.066


def _ss(e0, e1, x):
    """smoothstep (e0>e1 도 허용)."""
    if e0 == e1:
        return 1.0 if x >= e0 else 0.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def _mix(a, b, t):
    return a + (b - a) * t


# ===================================================================== 재질
def _maprange(nt, src, a, b, smooth=True):
    m = nt.nodes.new("ShaderNodeMapRange")
    m.interpolation_type = "SMOOTHSTEP" if smooth else "LINEAR"
    m.inputs["From Min"].default_value = a
    m.inputs["From Max"].default_value = b
    nt.links.new(src, m.inputs["Value"])
    return m.outputs[0]


def _math(nt, op, a, b=None, clamp=False):
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = op
    m.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            nt.links.new(v, m.inputs[i])
    return m.outputs[0]


def _mix_val(nt, a, b, f):
    """a + (b-a)*f (소켓/숫자 혼용)."""
    return _math(nt, "ADD", a, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", b, a), f))


def raccoon_fur_material(name="larry_fur"):
    """Principled Hair. 멜라닌 = furcol.R 에 띠무늬(검은 끝 + 흰 띠) 보정, furcol.G 만큼."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    h.parametrization = "MELANIN"
    h.inputs["Roughness"].default_value = 0.34
    h.inputs["Radial Roughness"].default_value = 0.45
    h.inputs["Coat"].default_value = 0.12
    h.inputs["Random Color"].default_value = 0.1
    h.inputs["Random Roughness"].default_value = 0.25
    nt.links.new(h.outputs[0], out.inputs[0])
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "furcol"
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(at.outputs["Color"], sep.inputs[0])
    base, griz, red = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    hi = nt.nodes.new("ShaderNodeHairInfo")
    t = hi.outputs["Intercept"]
    # Hair Info.Random 은 분포가 고르지 않아서 해시로 한 번 더 흩뜨린다
    rnd = _math(nt, "FRACT", _math(nt, "MULTIPLY", hi.outputs["Random"], 7919.731))
    # 그리즐: 털 한 올마다 검은 털 / 밝은(버프) 털로 갈린다 → 멀리서 보면 소금-후추 회갈색.
    #   검은 털: 끝 아래 흰 띠(밴딩) / 밝은 털: 끝이 검다.
    # 밝은 털이 빛을 더 많이 돌려주므로, base 가 높을수록 검은 털 비율을 크게.
    frac = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", base, 0.1), 1.667, clamp=True)
    is_dark = _math(nt, "LESS_THAN", rnd, frac)
    band = _math(nt, "MULTIPLY", _maprange(nt, t, 0.52, 0.62), _maprange(nt, t, 0.8, 0.7))
    dark_h = _mix_val(nt, 0.93, 0.06, band)                          # 검은 털의 흰 띠
    tip = _maprange(nt, t, 0.74, 0.9)
    tipw = _math(nt, "MULTIPLY", tip, _math(nt, "MULTIPLY", frac, 3.0, clamp=True))   # 순백 부위는 끝도 희게
    light_h = _mix_val(nt, 0.03, 0.9, tipw)                           # 흰 털의 검은 끝
    griz_mel = _mix_val(nt, light_h, dark_h, is_dark)
    mel = _mix_val(nt, base, griz_mel, griz)
    nt.links.new(mel, h.inputs["Melanin"])
    nt.links.new(red, h.inputs["Melanin Redness"])
    return m


def raccoon_skin_material(name="larry_skin"):
    """털 아래 피부: furcol.R(멜라닌)로 흰색~검정. 가죽 범프."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.75
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "furcol"
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(at.outputs["Color"], sep.inputs[0])
    f = _maprange(nt, sep.outputs[0], 0.15, 0.85, smooth=False)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (0.62, 0.6, 0.56, 1)
    mix.inputs[7].default_value = (0.03, 0.026, 0.024, 1)
    nt.links.new(f, mix.inputs[0])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    _noise_bump(nt, b, 1400, 0.15)
    return m


def _noise_bump(nt, bsdf, scale, strength, dist=0.0006):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = scale
    noi.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = dist
    nt.links.new(noi.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])


def leather_material(name, color, rough=0.5, scale=900, strength=0.35, coat=0.0, sss=0.0):
    m = A.principled(name, color, rough=rough, coat=coat, sss=sss)
    _noise_bump(m.node_tree, m.node_tree.nodes["Principled BSDF"], scale, strength)
    return m


# ===================================================================== 칠하기
def paint(ob, fn):
    """fn(co, normal) -> (melanin, grizzle, redness, length_w, density_w)."""
    me = ob.data
    ca = me.color_attributes.new("furcol", "BYTE_COLOR", "CORNER")
    gl = ob.vertex_groups.new(name="flen")
    gd = ob.vertex_groups.new(name="fden")
    vals = []
    for v in me.vertices:
        mel, gz, red, ln, dn = fn(v.co, v.normal)
        vals.append((mel, gz, red))
        gl.add([v.index], max(0.0, min(1.0, ln)), "REPLACE")
        gd.add([v.index], max(0.0, min(1.0, dn)), "REPLACE")
    for i, l in enumerate(me.loops):
        mel, gz, red = vals[l.vertex_index]
        ca.data[i].color = (mel, gz, red, 1.0)
    me.color_attributes.active_color = ca
    return ca


def fur(ob, count, length, comb=(0, 0.6, -0.2), children=7, seed=0, clump=0.25, root=0.0005,
        length_random=0.35, rough=1.0):
    """A.add_fur + 길이/밀도 버텍스 그룹 + 결(comb: 오브젝트 로컬, 길이 대비 눕는 정도)."""
    ps = A.add_fur(ob, "fden", 2, max(1, int(count)), length, children=children, root=root,
                   seed=seed, clump=clump)
    ps.vertex_group_length = "flen"
    s = ps.settings
    # hair_length 는 normal_factor*4. 오브젝트 정렬 벡터도 같은 단위(×4)로 더해진다.
    s.object_align_factor = tuple(c * length / 4.0 for c in comb)
    s.length_random = length_random
    s.roughness_1 *= rough
    s.roughness_2 *= rough
    s.roughness_endpoint *= rough
    return ps


def _add_mats(ob, skin, furm):
    ob.data.materials.append(skin)
    ob.data.materials.append(furm)


def ellipsoid(name, center, radii, mat, parent, rot=(0, 0, 0), seg=16):
    """스케일을 메시에 굽는다 (Object 좌표 텍스처가 미터 단위가 되도록)."""
    from mathutils import Matrix
    ob = A.sphere(name, 1.0, mat, center, parent, seg=seg, rot=rot)
    ob.data.transform(Matrix.Diagonal((*radii, 1.0)))
    return ob


K_META = 1 / 0.575   # threshold 0.6, stiffness 2 → 단독 요소 표면 = 0.575 × 반지름


def meta_t(name, elems, **kw):
    """A.meta 와 같지만 반지름/크기를 '실제 표면 크기'로 받는다 (블렌딩으로 조금 더 커질 수 있음)."""
    out = []
    for t, co, r, size, rot, st in elems:
        if t == "ELLIPSOID":
            size = tuple(c * K_META for c in size)
        else:
            r = r * K_META
        out.append((t, co, r, size, rot, st))
    return A.meta(name, out, **kw)


# ===================================================================== 리그
class Raccoon:
    pass


def build_larry(loc=(0, 0, 0), turn=0.0, fur=True, fur_density=1.0, pose="stand"):
    """래리: 너구리. 몸길이 ~0.45m + 꼬리 ~0.27m, 두 발로 서면 귀 끝까지 ~0.5m.

    반환 rig 속성:
      root            위치/방향 (z 회전 turn)
      hips / spine    엉덩이 관절 피벗 = 상체 일으키기 (rotation_euler.x 음수 = 상체가 일어남)
      torso           몸통 메시
      legs            뒷다리 메시 (root 고정, 발바닥 지면)
      neck            목 피벗 (머리 돌리기/끄덕) ; head = 머리 메시 (neck 의 자식)
      jaw             아래턱 피벗 (larry_talk)
      eyes            [눈 메시 2개] (A.blink 사용 가능)
      ears            [귀 피벗 2개]
      arm_l/arm_r     어깨 피벗, elbow_l/elbow_r 팔꿈치, wrist_l/wrist_r 손목
      hand_l/hand_r   손바닥 그립 엠프티 (소품 부모로 쓰기)
      fingers_l/_r    손가락 피벗 5개씩 (rotation_euler.x 양수 = 오므리기)
      tail            꼬리 피벗 (tail_mid: 꼬리 중간 피벗)
    """
    rig = Raccoon()
    d = fur_density
    skin = raccoon_skin_material()
    furm = raccoon_fur_material()
    pad = leather_material("larry_pad", (0.011, 0.0095, 0.009), rough=0.62, scale=1800, strength=0.4)
    claw = leather_material("larry_claw", (0.06, 0.05, 0.045), rough=0.3, scale=600, strength=0.1)
    nose = leather_material("larry_nose", (0.012, 0.01, 0.01), rough=0.28, scale=2600, strength=0.5, coat=0.5)
    eye = A.principled("larry_eye", (0.006, 0.0035, 0.0025), rough=0.04, coat=1.0)
    lid = A.principled("larry_lid", (0.015, 0.012, 0.012), rough=0.4)
    mouth = A.principled("larry_mouth", (0.32, 0.07, 0.08), rough=0.35, sss=0.3)
    tongue = A.principled("larry_tongue", (0.6, 0.22, 0.24), rough=0.3, sss=0.4)
    teeth = A.principled("larry_teeth", (0.88, 0.84, 0.74), rough=0.3)
    lip = A.principled("larry_lip", (0.02, 0.016, 0.016), rough=0.35)

    rig.root = A.empty("larry_root", loc, rot=(0, 0, turn))

    # ------------------------------------------------------------ 뒷다리 (root 고정)
    legs = A.meta("larry_legs", [
        e for sx in (-1, 1) for e in (
            ("ELLIPSOID", (sx * 0.058, 0.115, 0.125), 1.0, (0.042, 0.06, 0.06), None, 2.0),   # 허벅지
            ("CAPSULE", (sx * 0.06, 0.135, 0.07), 0.028, (0.03, 0, 0), (0, R(80), 0), 2.0),   # 정강이
            ("ELLIPSOID", (sx * 0.06, 0.13, 0.03), 1.0, (0.022, 0.03, 0.025), None, 2.0),     # 발목
        )
    ], res=0.008, parent=rig.root)
    _add_mats(legs, skin, furm)
    rig.legs = legs

    def leg_paint(co, n):
        lo = _ss(0.09, 0.03, co.z)
        return (_mix(0.55, 0.8, lo), _mix(1.0, 0.75, lo), 0.1, _mix(1.0, 0.45, lo), 1.0)
    paint(legs, leg_paint)

    # 뒷발 (발바닥 전체가 땅에 닿는 척행성, 발가락 5개)
    rig.feet = []
    for sx in (-1, 1):
        ft = A.empty("larry_foot", (sx * 0.06, 0.125, 0.0), rig.root, rot=(0, 0, sx * R(-8)))
        ellipsoid("sole", (0, -0.022, 0.011), (0.022, 0.048, 0.011), pad, ft)
        ellipsoid("heel", (0, 0.012, 0.016), (0.02, 0.022, 0.016), pad, ft)
        for k in range(5):
            a = R(-34 + k * 17)
            ln = (0.013, 0.017, 0.019, 0.017, 0.013)[k]
            base = Vector((math.sin(a) * 0.016, -0.062 + abs(k - 2) * 0.004, 0.008))
            dvec = Vector((math.sin(a), -math.cos(a), -0.15)).normalized()
            c = base + dvec * ln * 0.5
            rot = dvec.to_track_quat("Y", "Z").to_euler()
            ellipsoid("toe", tuple(c), (0.0052, ln * 0.6, 0.0048), pad, ft, rot=tuple(rot), seg=12)
            tipp = base + dvec * (ln + 0.002)
            A.cone("claw", 0.0022, 0.0002, 0.008, claw, tuple(tipp + Vector((0, 0, -0.002))), ft,
                   rot=tuple(dvec.to_track_quat("Z", "Y").to_euler()), seg=8)
        rig.feet.append(ft)

    # ------------------------------------------------------------ 몸통 (spine 피벗)
    rig.hips = A.empty("larry_spine", HIP, rig.root)
    rig.spine = rig.hips
    torso = A.meta("larry_torso", [
        ("ELLIPSOID", (0, 0.005, 0.0), 1.0, (0.106, 0.105, 0.102), None, 2.0),       # 엉덩이(높고 둥글다)
        ("ELLIPSOID", (0, -0.1, -0.016), 1.0, (0.112, 0.13, 0.098), None, 2.0),   # 배
        ("ELLIPSOID", (0, -0.2, -0.018), 1.0, (0.082, 0.075, 0.085), None, 2.0),    # 가슴
        ("BALL", (-0.05, -0.205, -0.02), 0.058, None, None, 2.0),                   # 어깨
        ("BALL", (0.05, -0.205, -0.02), 0.058, None, None, 2.0),
        ("ELLIPSOID", (0, -0.275, 0.022), 1.0, (0.052, 0.06, 0.058), (R(-30), 0, 0), 2.0),  # 목
    ], res=0.009, parent=rig.hips)
    _add_mats(torso, skin, furm)
    rig.torso = torso

    def torso_paint(co, n):
        belly = _ss(-0.35, -0.75, n.z)
        throat = _ss(-0.24, -0.3, co.y) * _ss(-0.2, -0.6, n.z)
        mel = _mix(0.55, 0.4, belly)
        mel = _mix(mel, 0.3, throat * 0.6)
        back = _ss(0.3, 0.8, n.z)
        mel = _mix(mel, 0.6, back * 0.5)          # 등줄기가 조금 더 어둡다
        return (mel, _mix(1.0, 0.92, belly), 0.12, _mix(1.0, 0.7, belly), 1.0)
    paint(torso, torso_paint)

    # ------------------------------------------------------------ 앞다리 / 손
    rig.arm_l = rig.arm_r = None
    for side, sx in (("l", -1), ("r", 1)):
        arm = A.empty(f"larry_arm_{side}", (sx * SHOULDER[0], SHOULDER[1], SHOULDER[2]), rig.hips)
        up = A.meta(f"larry_upperarm_{side}", [
            ("ELLIPSOID", (0, 0.0, -0.03), 1.0, (0.032, 0.036, 0.045), None, 2.0),
            ("CAPSULE", (0, 0.0, -0.05), 0.022, (0.025, 0, 0), (0, R(90), 0), 2.0),
        ], res=0.006, parent=arm)
        _add_mats(up, skin, furm)
        paint(up, lambda co, n: (0.55, 1.0, 0.1, 0.75, 1.0))
        elbow = A.empty(f"larry_elbow_{side}", (0, 0, -UPPER_ARM), arm)
        fa = A.meta(f"larry_forearm_{side}", [
            ("CAPSULE", (0, 0.0, -0.03), 0.02, (0.03, 0, 0), (0, R(90), 0), 2.0),
            ("BALL", (0, 0.004, -0.004), 0.022, None, None, 2.0),
        ], res=0.005, parent=elbow)
        _add_mats(fa, skin, furm)

        def fa_paint(co, n):
            lo = _ss(-0.02, -0.058, co.z)
            return (_mix(0.55, 0.9, lo), _mix(1.0, 0.15, lo), 0.1, _mix(0.8, 0.3, lo), 1.0)
        paint(fa, fa_paint)
        wrist = A.empty(f"larry_wrist_{side}", (0, 0, -FOREARM), elbow)
        # 손: 로컬 손바닥 = XY 평면(바닥 -Z), 손가락 -Y
        ellipsoid("palm", (0, -0.013, -0.005), (0.016, 0.019, 0.0075), pad, wrist)
        ellipsoid("wristpad", (0, 0.002, -0.004), (0.013, 0.01, 0.009), pad, wrist)
        fingers = []
        for k in range(5):
            a = R((-44, -18, 0, 17, 38)[k]) * sx * -1
            ln = (0.017, 0.024, 0.027, 0.024, 0.019)[k]
            fp = A.empty("finger", (math.sin(a) * 0.012, -0.024 - (0.002 if k in (1, 2, 3) else -0.004), -0.005),
                         wrist, rot=(0, 0, a))
            ellipsoid("phal1", (0, -ln * 0.28, 0), (0.0044, ln * 0.33, 0.0042), pad, fp, seg=12)
            tip = A.empty("finger_tip", (0, -ln * 0.55, 0), fp, rot=(R(10), 0, 0))
            ellipsoid("phal2", (0, -ln * 0.22, 0), (0.0039, ln * 0.28, 0.0036), pad, tip, seg=12)
            A.cone("claw", 0.0022, 0.0002, 0.007, claw, (0, -ln * 0.5, 0.0006), tip, rot=(R(-100), 0, 0), seg=8)
            fp.rotation_euler.x = R(8)
            fingers.append(fp)
        grip = A.empty(f"larry_hand_{side}", (0, -0.022, -0.016), wrist)
        setattr(rig, f"arm_{side}", arm)
        setattr(rig, f"elbow_{side}", elbow)
        setattr(rig, f"wrist_{side}", wrist)
        setattr(rig, f"hand_{side}", grip)
        setattr(rig, f"fingers_{side}", fingers)
        setattr(rig, f"_arm_meshes_{side}", (up, fa))

    # ------------------------------------------------------------ 꼬리
    rig.tail = A.empty("larry_tail", TAIL, rig.hips)
    tail_elems = []
    n_seg = 9
    for i in range(n_seg):
        t = i / (n_seg - 1)
        y = 0.02 + t * 0.21
        r = _mix(0.021, 0.016, t)
        tail_elems.append(("ELLIPSOID", (0, y, 0.0), 1.0, (r, r * 1.15, r), None, 2.0))
    tail = meta_t("larry_tailmesh", tail_elems, res=0.007, parent=rig.tail)
    _add_mats(tail, skin, furm)
    TL = 0.255

    def tail_paint(co, n):
        t = max(0.0, (co.y - 0.005) / TL)
        # 검은 고리 5개 + 검은 끝
        ph = (t * 5.6 + 0.35) % 1.0
        ring = _ss(0.38, 0.47, ph) * _ss(0.88, 0.8, ph)
        ring = max(ring, _ss(0.9, 0.95, t))
        ring *= _ss(0.06, 0.14, t)
        mel = _mix(0.42, 0.95, ring)
        under = _ss(-0.3, -0.8, n.z)
        mel = _mix(mel, mel * 0.85 + 0.05, under)
        return (mel, _mix(0.9, 0.25, ring), _mix(0.18, 0.05, ring), 1.0, 1.0)
    paint(tail, tail_paint)
    rig.tail_mesh = tail

    # ------------------------------------------------------------ 머리
    rig.neck = A.empty("larry_neck", NECK, rig.hips)
    rig.neck.scale = (1.1, 1.1, 1.1)      # 머리 비율 (털 길이도 같이 커진다)
    head = meta_t("larry_head", [
        ("ELLIPSOID", (0, 0.0, 0.01), 1.0, (0.041, 0.043, 0.035), None, 2.0),      # 두개골
        ("BALL", (-0.029, -0.026, -0.009), 0.023, None, None, 2.0),               # 광대/볼
        ("BALL", (0.029, -0.026, -0.009), 0.023, None, None, 2.0),
        ("ELLIPSOID", (0, -0.036, 0.004), 1.0, (0.029, 0.03, 0.027), None, 2.0),   # 이마-눈 앞 얼굴
        ("ELLIPSOID", (0, -0.07, -0.009), 1.0, (0.0165, 0.034, 0.0155), (R(5), 0, 0), 2.0),  # 주둥이
        ("ELLIPSOID", (0, -0.097, -0.012), 1.0, (0.0102, 0.015, 0.0092), None, 2.0),  # 주둥이 끝
    ], res=0.0035, parent=rig.neck, loc=(0, -0.04, 0.018))
    _add_mats(head, skin, furm)
    rig.head = head

    # 머리 표면을 찾아 눈/코 자리를 잡는다
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([v.co for v in head.data.vertices], [p.vertices for p in head.data.polygons])

    def surf(origin, direction):
        hit = bvh.ray_cast(Vector(origin) + Vector(direction).normalized() * 0.3, -Vector(direction).normalized())
        return hit[0], hit[1]

    EX, EZ = 0.021, 0.011
    eye_pos = []
    for sx in (-1, 1):
        p, nrm = surf((sx * EX, -0.03, EZ), (sx * 0.38, -1.0, 0.08))
        eye_pos.append((p, nrm))
    eyc = eye_pos[1][0]          # +X 쪽 눈 (|x| 기준)
    nose_p, _ = surf((0, -0.1, -0.008), (0, -1, 0.08))

    def head_paint(co, n):
        ax = abs(co.x)
        front = _ss(0.0, -0.035, co.y)
        mel, gz, red, ln, dn = 0.5, 1.0, 0.12, 0.6, 1.0
        # 아래 얼굴/턱밑 흰색 (마스크 아래 볼 테두리)
        lowface = _ss(eyc.z - 0.016, eyc.z - 0.03, co.z) * _ss(0.01, -0.03, co.y)
        mel = _mix(mel, 0.03, lowface)
        red = _mix(red, 0.03, lowface)
        # 볼 갈기: 옆으로 길게 (마스크 뒤쪽 아래)
        cheek = _ss(0.022, 0.045, ax) * _ss(0.025, 0.0, co.z) * _ss(0.02, -0.01, co.y)
        ln = _mix(ln, 1.0, cheek)
        # 흰 눈썹
        dz = co.z - eyc.z
        dx = ax - eyc.x
        brow = _ss(0.003, 0.011, dz) * _ss(0.034, 0.022, dz) * _ss(-0.028, -0.014, dx) * _ss(0.04, 0.026, dx)
        brow *= _ss(0.02, -0.01, co.y)
        mel = _mix(mel, 0.025, brow)
        red = _mix(red, 0.03, brow)
        # 흰 주둥이 (윗면 가운데는 회색 줄)
        muz = _ss(-0.058, -0.074, co.y) * _ss(eyc.z - 0.006, eyc.z - 0.016, co.z)
        muz_top = _ss(0.012, 0.005, ax) * _ss(-0.15, 0.35, n.z)
        mel = _mix(mel, _mix(0.03, 0.6, muz_top), muz)
        red = _mix(red, 0.03, muz * (1 - muz_top))
        # 검은 마스크: 눈을 지나 옆-아래(볼)로 비스듬히
        mx = dx - 0.004
        mz = dz + 0.004 + 0.32 * max(0.0, dx)
        dm = (mx / 0.03) ** 2 + (mz / 0.0165) ** 2 if mx > 0 else (mx / 0.022) ** 2 + (mz / 0.0145) ** 2
        mask = _ss(1.15, 0.75, dm) * front
        # 미간 연결부 + 이마 가운데 어두운 줄
        bridge = _ss(0.016, 0.008, ax) * _ss(-0.016, -0.006, dz) * _ss(0.012, 0.0, dz) * _ss(eyc.y + 0.012, eyc.y + 0.002, co.y)
        mask = max(mask, bridge)
        stripe = _ss(0.012, 0.005, ax) * _ss(0.0, 0.01, dz) * _ss(0.045, 0.03, dz) * front
        # 코 바로 뒤 콧등 윗면은 회갈색
        dnose = (co - nose_p).length
        snout_top = _ss(0.024, 0.012, dnose) * _ss(nose_p.z - 0.004, nose_p.z + 0.003, co.z) * _ss(0.012, 0.006, ax)
        mel = _mix(mel, 0.62, snout_top)
        mel = _mix(mel, 0.97, mask)
        gz = _mix(gz, 0.12, mask ** 3)   # 경계에서 중간 멜라닌(금빛)이 생기지 않도록
        red = _mix(red, 0.05, mask)
        mel = _mix(mel, 0.8, stripe * (1 - mask))
        # 정수리/뒤통수 조금 진하게
        crown = _ss(0.03, 0.055, co.z) * _ss(-0.02, 0.02, co.y)
        mel = _mix(mel, 0.6, crown * 0.6)
        # 얼굴 앞은 털 짧게, 눈/코 주변은 털 없음
        ln = _mix(ln, 0.3, _ss(-0.04, -0.065, co.y))
        ln = _mix(ln, 0.42, mask * (1 - cheek))
        for p, _n in eye_pos:
            de = (co - p).length
            dn = min(dn, _ss(0.0095, 0.0125, de))
            ln = min(ln, _mix(0.15, ln, _ss(0.011, 0.02, de)))
        dn = min(dn, _ss(0.013, 0.02, (co - nose_p).length))
        return (mel, gz, red, ln, dn)
    paint(head, head_paint)

    # 코 / 콧구멍
    nb = nose_p + Vector((0, 0.003, 0.0))
    ellipsoid("nose", tuple(nb), (0.0082, 0.0068, 0.0062), nose, head, seg=20)
    for sx in (-1, 1):
        ellipsoid("nostril", tuple(nb + Vector((sx * 0.0041, -0.0064, -0.0006))), (0.0021, 0.0013, 0.0015),
                  A.principled("nostril", (0, 0, 0), 0.8), head, rot=(0, R(sx * 25), 0), seg=10)
    # 코 아래 인중 줄 + 윗입술 (검은 입술)
    ellipsoid("philtrum", tuple(nb + Vector((0, 0.002, -0.008))), (0.001, 0.0035, 0.0045), lip, head, seg=8)

    # 눈 (검은 마스크 속 반짝이는 눈) + 눈꺼풀 테
    rig.eyes = []
    for p, nrm in eye_pos:
        nn = (Vector(nrm) + Vector((0, -0.25, 0.0))).normalized()
        rot = nn.to_track_quat("Z", "Y").to_euler()
        c = p - nn * 0.0035
        e = A.sphere("eye", 0.0078, eye, tuple(c), head, (1, 0.82, 0.9), rot=tuple(rot))
        A.torus("lid", 0.0078, 0.0022, lid, tuple(c + nn * 0.0012), head, rot=tuple(rot), scale=(1, 0.82, 0.7))
        rig.eyes.append(e)

    # 귀: 둥글고 흰 테두리
    rig.ears = []
    for sx in (-1, 1):
        ep = A.empty("larry_ear", (sx * 0.033, 0.01, 0.034), head, rot=(R(-10), R(sx * 30), R(sx * -15)))
        ear = meta_t("larry_earmesh", [
            ("ELLIPSOID", (0, 0, 0.013), 1.0, (0.0135, 0.0038, 0.0145), None, 2.0),
            ("BALL", (0, 0.003, 0.0), 0.008, None, None, 2.0),
        ], res=0.002, parent=ep)
        _add_mats(ear, skin, furm)

        def ear_paint(co, n, _sx=sx):
            rr = math.sqrt((co.x / 0.0135) ** 2 + ((co.z - 0.012) / 0.0155) ** 2)
            rim = _ss(0.6, 0.85, rr) * _ss(0.0, 0.01, co.z)
            inner = _ss(-0.2, -0.6, n.y) * (1 - rim)
            back_base = _ss(0.012, 0.0, co.z) * _ss(0.2, 0.6, n.y)
            mel = _mix(0.75, 0.03, rim)
            mel = _mix(mel, 0.12, inner)
            mel = _mix(mel, 0.9, back_base)
            return (mel, _mix(0.95, 0.05, rim) * (1 - 0.6 * inner), 0.03, _mix(0.5, 1.0, rim), _mix(1.0, 0.55, inner))
        paint(ear, ear_paint)
        rig.ears.append(ep)

    # 아래턱
    rig.jaw = A.empty("larry_jaw", (0, -0.03, -0.019), head)
    jaw = meta_t("larry_jawmesh", [
        ("ELLIPSOID", (0, -0.032, -0.003), 1.0, (0.0105, 0.03, 0.0065), (R(-4), 0, 0), 2.0),
        ("ELLIPSOID", (0, -0.002, 0.0), 1.0, (0.017, 0.016, 0.009), None, 2.0),
    ], res=0.0025, parent=rig.jaw)
    _add_mats(jaw, skin, furm)

    def jaw_paint(co, n):
        under = _ss(0.0, -0.6, n.z)
        top = _ss(0.2, 0.7, n.z)       # 입술선(윗면)은 털 없이
        return (_mix(0.06, 0.5, under * _ss(-0.04, -0.01, co.y)), 1.0, 0.04, 0.3, 1.0 - top)
    paint(jaw, jaw_paint)
    rig.jaw_mesh = jaw
    ellipsoid("mouth_in", (0, -0.033, 0.004), (0.0095, 0.031, 0.0035), mouth, rig.jaw)
    ellipsoid("tongue", (0, -0.034, 0.0055), (0.007, 0.024, 0.0025), tongue, rig.jaw)
    ellipsoid("lip_lo", (0, -0.035, 0.0035), (0.0108, 0.0335, 0.0022), lip, rig.jaw)
    for sx in (-1, 1):
        A.cone("canine", 0.0017, 0.0002, 0.0055, teeth, (sx * 0.0058, nose_p.y + 0.019, -0.0225), head, rot=(R(180), 0, 0), seg=10)
    for sx in (-1, 1):
        A.cone("canine_lo", 0.0014, 0.0002, 0.0045, teeth, (sx * 0.0052, -0.056, 0.004), rig.jaw, seg=10)
    ellipsoid("incisors", (0, nose_p.y + 0.012, -0.0205), (0.0055, 0.0018, 0.0022), teeth, head)

    # ------------------------------------------------------------ 털
    if fur:
        fur_fn = globals()["fur"]
        fur_fn(torso, 14000 * d, 0.042, comb=(0, 0.85, -0.25), children=8, seed=11, clump=0.3)
        fur_fn(legs, 5000 * d, 0.034, comb=(0, 0.3, -0.7), children=7, seed=12)
        for side in ("l", "r"):
            up, fa = getattr(rig, f"_arm_meshes_{side}")
            fur_fn(up, 2200 * d, 0.028, comb=(0, 0.2, -0.8), children=7, seed=13)
            fur_fn(fa, 2200 * d, 0.02, comb=(0, 0.1, -0.9), children=6, seed=14)
        fur_fn(tail, 6500 * d, 0.05, comb=(0, 0.9, 0.0), children=8, seed=15, clump=0.35, rough=1.4)
        fur_fn(head, 9000 * d, 0.03, comb=(0, 0.9, 0.05), children=7, seed=16, clump=0.15, root=0.0004)
        for i, ep in enumerate(rig.ears):
            fur_fn(ep.children[0], 900 * d, 0.012, comb=(0, 0.0, 0.6), children=6, seed=17 + i, root=0.0003)
        fur_fn(jaw, 1200 * d, 0.01, comb=(0, 0.6, -0.4), children=6, seed=19, root=0.0003)
        _whiskers(head, nose_p)

    larry_pose(rig, pose)
    larry_talk(rig, 0.0)
    return rig


def _whiskers(head, nose_p):
    """주둥이 옆 수염: 가늘고 흰 긴 털."""
    g = head.vertex_groups.new(name="whisker")
    for v in head.data.vertices:
        co = v.co
        w = _ss(0.005, 0.009, abs(co.x)) * _ss(-0.072, -0.085, co.y) * _ss(-0.024, -0.015, co.z) * _ss(-0.002, -0.009, co.z)
        if w > 0:
            g.add([v.index], w, "REPLACE")
    wm = A.hair_material("larry_whisker", 0.12, 0.05, 0.2, 0.1)
    head.data.materials.append(wm)
    md = head.modifiers.new("whiskers", "PARTICLE_SYSTEM")
    ps = md.particle_system
    ps.seed = 7
    s = ps.settings
    s.type = "HAIR"
    s.count = 26
    s.hair_length = 0.055
    s.use_advanced_hair = False
    s.emit_from = "FACE"
    s.material = len(head.data.materials)
    s.root_radius = 0.00035
    s.tip_radius = 0.0
    s.radius_scale = 1.0
    s.child_type = "NONE"
    s.length_random = 0.4
    s.object_align_factor = (0, 0.4 * 0.055 / 4, -0.05 * 0.055 / 4)
    s.roughness_endpoint = 0.004
    s.render_step = 4
    ps.vertex_group_density = "whisker"


# ===================================================================== 포즈 / 연기
STAND = dict(spine=0.0, neck=0.0, tail=-22.0, tail_y=0.0,
             arm=(0.0, 0.0, 0.0), elbow=(0.0, 0.0, 0.0), wrist=None)
UPRIGHT = dict(spine=-70.0, neck=76.0, tail=57.0, tail_y=40.0,
               arm=(48.0, 0.0, 10.0), elbow=(-82.0, 0.0, 0.0), wrist=48.0)


def larry_pose(rig, pose="stand"):
    """pose: 'stand' | 'upright' | 0..1 (네발→두발 보간). 팔/손목/꼬리/목을 함께 맞춘다."""
    if pose == "stand":
        t = 0.0
    elif pose == "upright":
        t = 1.0
    else:
        t = float(pose)
    sp = _mix(STAND["spine"], UPRIGHT["spine"], t)
    rig.spine.rotation_euler = (R(sp), 0, 0)
    rig.neck.rotation_euler = (R(_mix(STAND["neck"], UPRIGHT["neck"], t)), 0, 0)
    rig.tail.rotation_euler = (R(_mix(STAND["tail"], UPRIGHT["tail"], t)), R(_mix(STAND["tail_y"], UPRIGHT["tail_y"], t)), 0)
    for side, sx in (("l", -1), ("r", 1)):
        a = [_mix(STAND["arm"][i], UPRIGHT["arm"][i], t) for i in range(3)]
        e = [_mix(STAND["elbow"][i], UPRIGHT["elbow"][i], t) for i in range(3)]
        getattr(rig, f"arm_{side}").rotation_euler = (R(a[0]), R(a[1] * sx), R(a[2] * -sx))
        getattr(rig, f"elbow_{side}").rotation_euler = (R(e[0]), R(e[1]), R(e[2]))
        # 손목: 네발일 때는 손바닥을 땅에 평평하게, 서면 손목을 앞으로 떨군다(너구리 특유 자세)
        world = _mix(0.0, UPRIGHT["wrist"], t)
        rel = world - (sp + a[0] + e[0])
        getattr(rig, f"wrist_{side}").rotation_euler = (R(rel), 0, R(-sx * 8 * t))
        for k, f in enumerate(getattr(rig, f"fingers_{side}")):
            f.rotation_euler.x = R(_mix(8, 30, t))
    rig.pose_t = t


def larry_talk(rig, amt):
    rig.jaw.rotation_euler = (R(26) * amt, 0, 0)


def larry_grab(rig, side, amt):
    """손가락 오므리기 0(폄)..1(움켜쥠)."""
    for f in getattr(rig, f"fingers_{side}"):
        f.rotation_euler.x = R(_mix(8, 75, amt))
        for c in f.children:
            if c.name.startswith("finger_tip"):
                c.rotation_euler.x = R(_mix(10, 70, amt))
