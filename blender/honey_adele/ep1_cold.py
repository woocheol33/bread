"""1화 콜드오픈 (0:00~0:25.5) — 프레임 단위 파이썬 애니메이션 → Cycles 렌더.

python ep1_cold.py -- pct=50 samples=16 fur=0.5 start=1 end=612 step=2 out=/home/user/dejalal/build/ep1/frames
"""
import math, os, sys, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import animals as A
import set_apartment as S
import props as P

R = math.radians
args = dict(a.split("=", 1) for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []))
PCT = int(args.get("pct", 50)); SAMPLES = int(args.get("samples", 16)); FUR = float(args.get("fur", 0.5))
START = int(args.get("start", 1)); END = int(args.get("end", 612)); STEP = int(args.get("step", 2))
OUT = args.get("out", "/home/user/dejalal/build/ep1/frames")
ONLY = args.get("frames")  # 콤마 리스트(테스트용)
FPS = 24
os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------- 시간 도구
def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lin(t, t0, t1):
    return cl((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t1)


def ease(x):
    x = cl(x); return x * x * (3 - 2 * x)


def back(x, s=1.70158):  # 오버슈트
    x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1


def lerp(a, b, x):
    return a + (b - a) * x


def vlerp(a, b, x):
    return tuple(lerp(p, q, x) for p, q in zip(a, b))


# ---------------------------------------------------------------- 대사 (lines.json 과 동일 타이밍)
LINES = [
    ("c01", "adele", "브루클린! 내 새 둥지다!", 5.6, 7.2, "shout"),
    ("c02", "adele", "그거 내 돌이야?", 8.3, 9.5, "neutral"),
    ("c03", "adele", "……그거 내 돌이야?", 12.6, 14.0, "happy"),
    ("c04", "adele", "꽈아아악! 덤벼!", 17.3, 18.9, "shout"),
    ("c05", "honey", "……새 룸메이트?", 19.3, 20.8, "deadpan"),
    ("c06", "adele", "문 있잖아! 문으로 와!", 21.0, 22.6, "angry"),
    ("c07", "honey", "문은 느려.", 23.0, 24.0, "deadpan"),
]


def flap(t, speaker):
    """말할 때 입 벌림 0..1 (초당 ~7음절 리듬)."""
    for _id, sp, text, t0, t1, _e in LINES:
        if sp == speaker and t0 <= t <= t1:
            n = max(1, len([c for c in text if '가' <= c <= '힣']))
            ph = (t - t0) / (t1 - t0) * n
            v = abs(math.sin(math.pi * ph)) ** 0.7
            return 0.25 + 0.75 * v if (t1 - t) > 0.05 else 0.0
    return 0.0


# ---------------------------------------------------------------- 씬
bpy.ops.wm.read_factory_settings(use_empty=True)
sd = S.build_apartment("day")
AN = sd["anchors"]
HOLE = AN["floor_hole_spot"]
pieces = S.make_floor_hole(sd, HOLE, radius=0.26)
piece_home = [(p.location.copy(), p.rotation_euler.copy()) for p in pieces]
rnd = random.Random(7)
piece_vel = [(rnd.uniform(-1.2, 1.2), rnd.uniform(-0.2, 1.0), rnd.uniform(2.0, 3.4),
              rnd.uniform(-14, 14), rnd.uniform(-14, 14)) for _ in pieces]

DOOR = AN["door"]
ADELE_MARK = (-0.35, -0.05)
TABLE_SPOT = (AN["coaster"][0] + 0.36, AN["coaster"][1] - 0.02)
PECK_SPOT = (HOLE[0] - 0.26, HOLE[1] - 0.08)

adele = A.build_adele((DOOR[0], DOOR[1], 0), turn=0)
honey = A.build_honey((HOLE[0], HOLE[1], -0.6), turn=R(20), fur=FUR > 0, fur_density=FUR)

# 배낭 (아델 등, +Y 쪽)
pack = P.adele_backpack(loc=(0, 0.1, 0.3), parent=adele.body)
pack.scale = (0.85, 0.85, 0.85)
# 컵받침 (테이블 위) / 벌집 / 벌
coaster = P.coaster(loc=AN["coaster"])
comb = P.honeycomb_chunk(loc=(0, -0.2, -0.04), rot=(0, 0, R(10)), parent=honey.head, a=0.035, b=0.026)
bee = P.bee(scale=1.6)

# 카메라
def cam(name, loc, target, lens, fstop=None, focus=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36.0
    cd.clip_start = 0.02
    o = A.link(bpy.data.objects.new(name, cd)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
    return o


wl, wt, wlen = sd["cams"]["wide"]
CAMS = {
    "wide": cam("c_wide", wl, wt, wlen),
    "close": cam("c_close", (TABLE_SPOT[0] - 0.1, TABLE_SPOT[1] - 1.45, 0.5), (TABLE_SPOT[0] - 0.12, TABLE_SPOT[1], 0.38), 40, 3.2, (TABLE_SPOT[0], TABLE_SPOT[1], 0.45)),
    "hole": cam("c_hole", (PECK_SPOT[0] + 0.35, PECK_SPOT[1] - 1.35, 0.5), (HOLE[0] - 0.1, HOLE[1], 0.22), 38, 4.0),
    "two": cam("c_two", (HOLE[0] - 0.12, HOLE[1] - 1.15, 0.62), (HOLE[0] - 0.12, HOLE[1], 0.24), 34, 5.6),
}
# 컷 (초)
CUTS = [(0.0, "wide"), (7.6, "close"), (10.6, "hole"), (16.9, "two")]
DUR = 25.5
s = bpy.context.scene
s.render.engine = "CYCLES"; s.cycles.device = "CPU"
s.cycles.samples = SAMPLES; s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True
s.render.resolution_x = 1080; s.render.resolution_y = 1920; s.render.resolution_percentage = PCT
s.render.use_persistent_data = False
s.render.threads_mode = "FIXED"; s.render.threads = os.cpu_count()
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
s.render.fps = FPS


def face_dir(dx, dy):
    return math.atan2(dx, -dy)


# ---------------------------------------------------------------- 포즈 (시간 t 의 전체 상태)
def pose(t):
    # ---- 컷
    camkey = [k for c0, k in CUTS if t >= c0][-1]
    s.camera = CAMS[camkey]

    # ---- 문: 0.2~0.6 쾅 열림 (오버슈트), 이후 살짝 떨림
    dp = sd["rig"].get("door_pivot")
    if dp is not None:
        o = back(lin(t, 0.2, 0.6), 2.5)
        wob = math.sin(t * 30) * math.exp(-(t - 0.6) * 5) * 0.08 if t > 0.6 else 0
        dp.rotation_euler = (0, 0, R(-95) * o + wob)

    # ---- 아델 경로
    ar, ab = adele.root, adele.body
    talk = flap(t, "adele")
    expr = {"neutral": 1.0}
    ab.rotation_euler = (0, 0, 0)
    adele.flip_l.rotation_euler = (0, R(-10), 0); adele.flip_r.rotation_euler = (0, R(10), 0)
    adele.head.rotation_euler = (0, 0, 0)
    roll = 0.0; bob = 0.0; lift_z = 0.0; tilt_x = 0.0
    if t < 3.0:     # 문에서 뒤뚱뒤뚱 질주
        x = ease(lin(t, 0.5, 3.0))
        p0 = (DOOR[0] + 0.1, DOOR[1]); p1 = ADELE_MARK
        px, py = vlerp(p0, p1, x)
        ar.rotation_euler = (0, 0, face_dir(p1[0] - p0[0], p1[1] - p0[1]) * (1 - ease(lin(t, 2.6, 3.0))))
        if 0.5 < t < 3.0:
            ph = (t - 0.5) * 2 * math.pi * 3.2
            roll = R(16) * math.sin(ph); bob = 0.015 * abs(math.sin(ph))
            adele.flip_l.rotation_euler = (0, R(-40 - 10 * math.sin(ph * 2)), 0)
            adele.flip_r.rotation_euler = (0, R(40 + 10 * math.sin(ph * 2)), 0)
        ar.location = (px, py, 0)
    elif t < 7.6:   # 박수 → 인사 → 배낭 때문에 발라당 → 버둥 → 벌떡 → 브루클린!
        ar.location = (ADELE_MARK[0], ADELE_MARK[1], 0)
        ar.rotation_euler = (0, 0, 0)
        bow = ease(lin(t, 3.2, 3.6)) * (1 - lin(t, 3.6, 3.75))
        fall = ease(lin(t, 3.65, 4.05)) * (1 - back(lin(t, 5.0, 5.35)))
        tilt_x = R(35) * bow - R(85) * fall
        lift_z = 0.17 * fall
        if 4.05 < t < 5.0:  # 버둥버둥
            k = math.sin((t - 4.05) * 2 * math.pi * 4)
            adele.flip_l.rotation_euler = (R(30 * k), R(-60), 0)
            adele.flip_r.rotation_euler = (R(-30 * k), R(60), 0)
            roll = R(10) * k
            expr = {"shock": 1.0}
        if t > 5.35:  # 브루클린! 날개 쫙
            up = back(lin(t, 5.4, 5.7))
            adele.flip_l.rotation_euler = (0, R(-10 - 100 * up), 0)
            adele.flip_r.rotation_euler = (0, R(10 + 100 * up), 0)
            adele.head.rotation_euler = (R(-15) * up, 0, 0)
            expr = {"wide": 1.0}
    elif t < 10.6:  # 클로즈업: 컵받침 발견
        ar.location = (TABLE_SPOT[0], TABLE_SPOT[1], 0)
        ar.rotation_euler = (0, 0, face_dir(AN['coaster'][0] - TABLE_SPOT[0], AN['coaster'][1] - TABLE_SPOT[1]) + R(35) * (1 - ease(lin(t, 7.7, 8.1))))
        look = ease(lin(t, 7.7, 8.1))
        adele.head.rotation_euler = (R(18) * look, 0, R(-20) * look)
        expr = {"wide": ease(lin(t, 7.9, 8.2))}
        # 9.7~10.1 부리로 콕 집어 → 머리 뒤로 휙 (배낭에 넣음)
        grab = ease(lin(t, 9.7, 9.95)) * (1 - ease(lin(t, 9.95, 10.3)))
        take = ease(lin(t, 8.2, 8.45)) * (1 - ease(lin(t, 9.5, 9.7)))  # 카메라 쳐다보며 '그거 내 돌이야?'
        adele.head.rotation_euler = (R(18) * look * (1 - take) + R(35) * grab - R(40) * ease(lin(t, 10.0, 10.3)) * (1 - lin(t, 10.3, 10.6)),
                                     0, R(70) * take)
        tilt_x = R(20) * grab
    else:          # 구멍 앞
        x = ease(lin(t, 12.0, 12.8))
        p0 = (PECK_SPOT[0] - 0.35, PECK_SPOT[1] - 0.05)
        px, py = vlerp(p0, PECK_SPOT, x)
        ar.location = (px, py, 0)
        ar.rotation_euler = (0, 0, face_dir(HOLE[0] - px, HOLE[1] - py))
        if 12.0 < t < 12.8:
            ph = (t - 12.0) * 2 * math.pi * 3.2
            roll = R(12) * math.sin(ph); bob = 0.012 * abs(math.sin(ph))
        expr = {"wide": 1.0} if t < 15.0 else {"shock": 1.0}
        # 콕콕 쪼기 14.2~14.9 (두 번)
        if 14.2 < t < 14.9:
            k = abs(math.sin((t - 14.2) / 0.35 * math.pi))
            tilt_x = R(32) * k
        # 15.2 눈 마주침 → 16.0 펄쩍 뒤로
        if t > 15.4:
            j = back(lin(t, 15.4, 15.7)) * (1 - ease(lin(t, 16.2, 16.6)))
            lift_z = 0.06 * math.sin(math.pi * lin(t, 15.4, 15.8))
            tilt_x = -R(15) * j
        # 꽈아아악 디스플레이 17.2~18.4: 머리 젖히고 부리 활짝, 날개 파닥
        if 17.15 < t < 18.5:
            d = ease(lin(t, 17.15, 17.4)) * (1 - ease(lin(t, 18.2, 18.5)))
            adele.head.rotation_euler = (R(-55) * d, 0, 0)
            k = math.sin((t - 17.15) * 2 * math.pi * 6)
            adele.flip_l.rotation_euler = (0, R(-20 - (50 + 25 * k) * d), 0)
            adele.flip_r.rotation_euler = (0, R(20 + (50 + 25 * k) * d), 0)
            talk = max(talk, 0.9 * d)
            expr = {"angry": 1.0}
        if 18.4 < t < 21.0:  # 덤벼! 복서 자세
            bx = math.sin((t - 18.4) * 2 * math.pi * 2.2)
            lift_z = 0.012 * abs(bx)
            adele.flip_l.rotation_euler = (R(-50), R(-55), 0)
            adele.flip_r.rotation_euler = (R(-50), R(55), 0)
            expr = {"angry": 1.0}
        if 21.0 < t < 22.8:  # 문 쪽을 날개로 가리킴
            p = back(lin(t, 21.0, 21.25))
            adele.flip_l.rotation_euler = (R(-20), R(-10 - 95 * p), 0)
            adele.head.rotation_euler = (0, 0, R(-25) * p * (1 - lin(t, 22.4, 22.8)))
            expr = {"angry": 1.0}
        if t > 23.0:
            expr = {"shock": 0.6}
    ab.rotation_euler = (tilt_x, roll, 0)
    ab.location.z = adele._base_z + bob + lift_z
    # 컵받침: 9.85 이후 사라짐(배낭으로)
    coaster.hide_render = t > 9.9
    A.set_expression_mix(adele, expr)
    A.adele_talk(adele, talk)
    bl = 1.0 if (t % 3.7) < 0.12 else 0.0
    A.blink(adele, bl)

    # ---- 마루 불룩 → 터짐 (11.0~11.9 불룩, 11.9 폭발)
    T0 = 11.9
    for p, (hl, hr), v in zip(pieces, piece_home, piece_vel):
        if t < T0:
            b = 0.05 * ease(lin(t, 11.0, T0)) * (1 + 0.3 * math.sin(t * 40)) if t > 11.0 else 0.0
            d = (Vector((hl.x, hl.y, 0)) - Vector((HOLE[0], HOLE[1], 0))).length
            p.location = (hl.x, hl.y, hl.z + b * max(0.0, 1 - d / 0.35))
            p.rotation_euler = hr
        else:
            dt = t - T0
            z = hl.z + v[2] * dt - 4.9 * dt * dt
            if z < 0.01:   # 바닥에 떨어지면 멈춤
                tl = (v[2] + math.sqrt(v[2] ** 2 + 4 * 4.9 * hl.z)) / (2 * 4.9)
                dt = tl; z = 0.012
            p.location = (hl.x + v[0] * dt * 0.6, hl.y + v[1] * dt * 0.6, z)
            p.rotation_euler = (hr.x + v[3] * dt, hr.y + v[4] * dt, hr.z)

    # ---- 허니: 12.2 정수리가 '돌'처럼 슬그머니 / 15.0 눈 뜸 / 23.6~24.6 엘리베이터처럼 하강
    look_up = ease(lin(t, 15.0, 15.4)) * (1 - ease(lin(t, 23.5, 23.9)) * 0.0)
    honey.hips.rotation_euler = (R(-62), 0, 0)
    honey.neck.rotation_euler = (R(-20) + R(70) * look_up, 0, R(-15) * look_up)
    honey.root.location = (HOLE[0], HOLE[1] + 0.05, 0.0)
    bpy.context.view_layer.update()
    head_z0 = honey.head.matrix_world.translation.z
    if t < 12.2:
        target = -0.45
    elif t < 13.2:
        target = lerp(-0.45, -0.02, ease(lin(t, 12.2, 13.2)))
    elif t < 23.8:
        target = -0.02 + (0.09 * back(lin(t, 15.0, 15.4)) if t > 15.0 else 0.0)
    else:
        target = lerp(0.07, -0.45, ease(lin(t, 23.8, 24.9)))
    honey.root.location = (HOLE[0], HOLE[1] + 0.05, target - head_z0)
    hexpr = {"sleepy": 1.0} if t < 15.0 else {"deadpan": 1.0}
    A.set_expression_mix(honey, hexpr)
    chew = 0.25 * abs(math.sin(t * 2 * math.pi * 1.6)) if 15.4 < t < 23.6 else 0.0
    A.honey_talk(honey, max(flap(t, "honey") * 0.8, chew))
    A.blink(honey, 1.0 if t < 15.0 else (1.0 if (t % 4.3) < 0.1 else 0.0))
    comb.hide_render = t < 12.0

    # ---- 벌: 허니 머리 주위 궤도
    hp = honey.head.matrix_world.translation if t > 12.0 else Vector((HOLE[0], HOLE[1], -1))
    a = t * 2 * math.pi * 0.7
    bee.location = (hp.x + 0.13 * math.cos(a), hp.y + 0.1 * math.sin(a), hp.z + 0.12 + 0.03 * math.sin(a * 3.1))
    bee.rotation_euler = (0, 0, a + math.pi / 2)
    try:
        P.bee_flap(bee, int(t * FPS))
    except Exception:
        pass
    bee.hide_render = t < 12.5


adele._base_z = adele.body.location.z

frames = [int(f) for f in ONLY.split(",")] if ONLY else list(range(START, END + 1, STEP))
for f in frames:
    t = (f - 1) / FPS
    if t > DUR:
        break
    pose(t)
    s.frame_set(f)
    bpy.context.view_layer.update()
    s.render.filepath = os.path.join(OUT, f"{f:04d}.png")
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"frame {f} t={t:.2f} cam={s.camera.name} {time.time() - t0:.1f}s", flush=True)
