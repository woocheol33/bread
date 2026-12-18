"""허니 & 아델 — 컷 엔진.

에피소드는 '컷' 리스트로 정의한다 (epN_cuts.py 의 CUTS). 각 컷은 독립적으로 렌더/재렌더 가능.

    from engine import Cut, Cam, ease, back, lin, lerp, vlerp, waddle, trot, face_dir, hop
    CUTS = [
        Cut("c06", dur=7.0, set="apartment", light="day",
            cam=Cam((x,y,z), (tx,ty,tz), lens=35, fstop=None),          # 또는 cam=lambda S,t: Cam(...)
            lines=[("l008", 0.4), ("l010", 2.6)],                        # (대사 id, 컷 안 시작초) — 길이는 음성 wav 로 자동
            cues=[(3.4, "laugh", 2.2)],                                  # laugh | big_laugh | chuckle | ooh | applause
            sfx=[(0.3, "door_slam")],                                    # ep_post.SFX 이름
            pose=fn),                                                    # fn(S, t) — 컷 안 시간 t 의 모든 상태 설정
    ]
    TITLE_AFTER = "c04"   # 이 컷 뒤에 5초 타이틀 카드
    LINES = "/home/user/dejalal/build/ep1/lines.json"   # [{id,speaker,text,emotion}]

pose(S, t) 안에서 쓸 수 있는 것 (S = Stage):
  S.honey, S.adele, S.larry  — 리그 (animals.build_honey / build_adele / larry.build_larry)
  S.place(rig, x, y, turn=0, z=0)           — 리그를 바닥 위치에 세움(보이게)
  S.prop(name, **kw)                         — props.py 함수로 만든 소품(처음 호출 때 생성·캐시), 매 프레임 자동 숨김 → 보이려면 S.show(obj, loc, rot)
  S.show(obj, loc=None, rot=None, parent=None) / S.hide(obj)
  S.expr(rig, name_or_dict), S.talk_override(rig, amt), S.blink(rig, amt)
  S.AN (세트 앵커), S.sd (세트 dict), S.rig_set (문/냉장고/창문 피벗)
  S.extra[name] — 에피소드별 세트/캐릭터 (setup 훅에서 만든 것)
대사 립싱크·눈 깜빡임은 엔진이 자동으로 처리(대사 시간 동안 해당 화자 입이 움직인다).
표정 자동: 컷이 S.expr / S.adele_face 를 부르지 않으면, 말하는 동안 lines.json 의 emotion 으로 표정을 잡고
  (아델: 눈테 크기·눈썹·눈동자·부리·몸 부풀림, 허니: 눈꺼풀·귀), 듣는 동안은 말하는 캐릭터를 본다.
  S.adele_face(mood, amount=1, look=None, **over)  — 아델 표정 직접 지정 (컷 우선). mood: neutral deadpan angry shout
        shock scream scared smug sly sad happy sleepy wide whisper (또는 {mood: weight} 섞기).
        look=(x, z) 눈동자 방향 -1..1 또는 월드 점/리그, over: pupil= ring= jaw= brow= cheek= crest= body_w= body_h= ...
  S.look(rig_or_point)                              — 아델 눈동자(와 살짝 고개)가 볼 대상
  S.auto_face(False)                                — 이 프레임 자동 표정 끔
  HB.face_light(S.honey, k)                         — 허니 얼굴 전용 보조광 배율 (기본 1, 매 프레임 리셋)
매 프레임 시작 시 모든 캐릭터는 무대 밖(보이지 않음)으로 리셋되므로 컷에 나오는 캐릭터는 반드시 S.place 할 것.

렌더:  python engine.py -- ep=1 cuts=c06,c07 pct=33 samples=10 fur=0.4 step=2 [test=1: 컷마다 가운데 1프레임만]
출력:  /home/user/dejalal/build/ep{N}/cuts/{cut_id}/{frame:04d}.png  (+ timeline.json)
"""
import importlib, json, math, os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FPS = 24
R_ = math.radians
BUILD = "/home/user/dejalal/build"


# ------------------------------------------------------------------ 시간 도구 (bpy 없이도 import 가능)
def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lin(t, t0, t1):
    return cl((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t1)


def ease(x):
    x = cl(x); return x * x * (3 - 2 * x)


def back(x, s=1.70158):
    x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1


def lerp(a, b, x):
    return a + (b - a) * x


def vlerp(a, b, x):
    return tuple(lerp(p, q, x) for p, q in zip(a, b))


def face_dir(dx, dy):
    """앞(-Y)이 (dx,dy)를 보게 하는 z 회전."""
    return math.atan2(dx, -dy)


def wobble(t, hz, amp, decay=0.0, t0=0.0):
    if t < t0:
        return 0.0
    return amp * math.sin((t - t0) * 2 * math.pi * hz) * math.exp(-(t - t0) * decay)


def hop(t, t0, dur, h):
    x = lin(t, t0, t0 + dur)
    return h * math.sin(math.pi * x) if 0 < x < 1 else 0.0


class Cam:
    def __init__(self, loc, target, lens=35.0, fstop=None, focus=None):
        self.loc, self.target, self.lens, self.fstop, self.focus = loc, target, lens, fstop, focus


class Cut:
    def __init__(self, id, dur, pose, cam, set="apartment", light="day", lines=(), cues=(), sfx=(), music=(), note=""):
        self.id, self.dur, self.pose, self.cam = id, dur, pose, cam
        self.set, self.light = set, light
        self.lines, self.cues, self.sfx, self.music, self.note = list(lines), list(cues), list(sfx), list(music), note


# ------------------------------------------------------------------ 걷기 (S 를 받아 리그 포즈 적용)
def waddle(S, rig, p0, p1, t0, t1, t, rate=3.2, roll=16.0, turn_to=None):
    """아델 뒤뚱걸음: p0→p1 (t0..t1). 끝나면 p1 에 서서 turn_to(라디안) 방향."""
    x = ease(lin(t, t0, t1))
    px, py = vlerp(p0, p1, x)
    walking = t0 < t < t1
    d = face_dir(p1[0] - p0[0], p1[1] - p0[1])
    turn = d if (walking or turn_to is None) else turn_to
    if t >= t1 and turn_to is not None:
        turn = lerp(d, turn_to, ease(lin(t, t1, t1 + 0.25)))
    S.place(rig, px, py, turn)
    if walking:
        ph = (t - t0) * 2 * math.pi * rate
        S.adele_body(roll=math.radians(roll) * math.sin(ph), bob=0.014 * abs(math.sin(ph)))
        rig.flip_l.rotation_euler = (0, math.radians(35 + 10 * math.sin(ph * 2)), 0)
        rig.flip_r.rotation_euler = (0, math.radians(-35 - 10 * math.sin(ph * 2)), 0)
    return walking


def trot(S, rig, p0, p1, t0, t1, t, rate=2.6, turn_to=None, z=0.0):
    """허니/래리 종종걸음: 몸 상하·좌우 흔들림."""
    x = ease(lin(t, t0, t1))
    px, py = vlerp(p0, p1, x)
    walking = t0 < t < t1
    d = face_dir(p1[0] - p0[0], p1[1] - p0[1])
    turn = d if (walking or turn_to is None) else lerp(d, turn_to, ease(lin(t, t1, t1 + 0.3)))
    S.place(rig, px, py, turn, z)
    if walking:
        ph = (t - t0) * 2 * math.pi * rate
        rig.root.location.z += 0.012 * abs(math.sin(ph))
        rig.root.rotation_euler.y = math.radians(4) * math.sin(ph)
    return walking


# ------------------------------------------------------------------ 무대
class Stage:
    def __init__(self, ep, fur=0.4, setup=None, need_larry=True, biped=False):
        import bpy
        from mathutils import Vector
        import animals as A
        import set_apartment as SA
        import props as P
        self.bpy, self.A, self.P, self.SA, self.V = bpy, A, P, SA, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.sd = SA.build_apartment("day")
        self.AN = self.sd["anchors"]
        self.rig_set = self.sd["rig"]
        self.light_mode = "day"
        self.OFF = (40.0, 40.0, -20.0)
        if biped:
            import honey_biped as HB
            self.HB = HB
            self.honey = HB.build_honey_biped(self.OFF, 0, fur=fur > 0, fur_density=fur)
        else:
            self.honey = A.build_honey(self.OFF, 0, fur=fur > 0, fur_density=fur)
        self.adele = A.build_adele(self.OFF, 0)
        self.adele._base_z = self.adele.body.location.z
        self.larry = None
        if need_larry:
            import larry as L
            self.L = L
            self.larry = L.build_larry(self.OFF, 0, fur=fur > 0, fur_density=fur)
        self.rigs = [r for r in (self.honey, self.adele, self.larry) if r is not None]
        for r in self.rigs:
            r._home = {o.name: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in self._rig_objs(r)}
        self._props, self._prop_home = {}, {}
        self.extra = {}
        self._overrides = {}
        if setup:
            setup(self)
        self.scene = bpy.context.scene
        self.cam_obj = None

    # ---- 리그 관리
    def _rig_objs(self, r):
        out, stack = [], [r.root]
        while stack:
            o = stack.pop()
            if o.type == "EMPTY":
                out.append(o)
            stack.extend(o.children)
        return out

    def reset(self):
        for r in self.rigs:
            for o in self._rig_objs(r):
                h = r._home.get(o.name)
                if h:
                    o.location, o.rotation_euler, o.scale = h[0].copy(), h[1].copy(), h[2].copy()
            r.root.location = self.OFF
        self.adele._roll = 0.0; self.adele._bob = 0.0; self.adele._tilt = 0.0; self.adele._lift = 0.0
        for name, ob in self._props.items():
            ob.parent = None
            ob.location = self.OFF
        self._overrides = {}
        self._expr = {}
        self._mood = None
        self._look = None
        self._auto = True
        fl = getattr(self.honey, "face_light", None)
        if fl is not None:
            fl.data.energy = self.HB.FACE_LIGHT_W
            fl.data.color = (1.0, 0.93, 0.84)
        for k in ("door_pivot", "fridge_door_pivot"):
            p = self.rig_set.get(k)
            if p is not None:
                p.rotation_euler.z = 0.0
        if self.larry is not None:
            self.L.larry_pose(self.larry, "stand")

    def place(self, rig, x, y, turn=0.0, z=0.0):
        rig.root.location = (x, y, z)
        rig.root.rotation_euler = (0, 0, turn)

    def adele_body(self, roll=None, bob=None, tilt=None, lift=None):
        a = self.adele
        if roll is not None: a._roll = roll
        if bob is not None: a._bob = bob
        if tilt is not None: a._tilt = tilt
        if lift is not None: a._lift = lift

    # ---- 소품
    def prop(self, name, key=None, **kw):
        key = key or name
        if key not in self._props:
            fn = getattr(self.P, name)
            ob = fn(**kw)
            self._props[key] = ob
            ob.location = self.OFF
        return self._props[key]

    def show(self, ob, loc=None, rot=None, parent=None, scale=None):
        if parent is not None and ob.parent is not parent:
            ob.parent = parent
            ob.matrix_parent_inverse.identity()
        if loc is not None: ob.location = loc
        if rot is not None: ob.rotation_euler = rot
        if scale is not None: ob.scale = scale if hasattr(scale, "__len__") else (scale,) * 3
        return ob

    def hide(self, ob):
        ob.parent = None; ob.location = self.OFF

    # ---- 표정/입
    def expr(self, rig, e, amt=1.0):
        self._expr[id(rig)] = e if isinstance(e, dict) else {e: amt}

    def talk_override(self, rig, amt):
        self._overrides[id(rig)] = amt

    def adele_face(self, mood, amount=1.0, look=None, **over):
        """아델 표정 직접 지정 (자동 감정보다 우선). mood: 이름 또는 {이름: 가중치}. look: (x, z) 또는 월드 점/리그.
        over: 얼굴 값 덮어쓰기 (pupil, ring, ring_h, jaw, brow, brow_tilt, cheek, crest, lid, body_w, body_h, look_x, look_z)."""
        mix = dict(mood) if isinstance(mood, dict) else {mood: amount}
        if isinstance(mood, dict) and amount != 1.0:
            mix = {k: v * amount for k, v in mix.items()}
        self._mood = (mix, over)
        if look is not None:
            self._look = look

    def look(self, target):
        """아델 눈동자가 볼 대상: 리그, 월드 점 (x,y,z), 또는 (x, z) 눈동자 방향 -1..1."""
        self._look = target

    def auto_face(self, on=True):
        self._auto = on

    def world(self, ob):
        self.bpy.context.view_layer.update()
        return ob.matrix_world.translation.copy()

    # ---- 조명
    def set_light(self, mode):
        if mode != self.light_mode:
            self.SA.light_set(mode, self.sd)
            self.light_mode = mode

    # ---- 카메라
    def set_cam(self, c):
        bpy, V = self.bpy, self.V
        if self.cam_obj is None:
            cd = bpy.data.cameras.new("shot")
            cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36.0; cd.clip_start = 0.02; cd.clip_end = 300
            self.cam_obj = self.A.link(bpy.data.objects.new("shot", cd))
            self.scene.camera = self.cam_obj
        o = self.cam_obj; cd = o.data
        o.location = c.loc
        o.rotation_euler = (V(c.target) - V(c.loc)).to_track_quat("-Z", "Y").to_euler()
        cd.lens = c.lens
        if c.fstop:
            cd.dof.use_dof = True; cd.dof.aperture_fstop = c.fstop
            cd.dof.focus_distance = (V(c.focus or c.target) - V(c.loc)).length
        else:
            cd.dof.use_dof = False


# ------------------------------------------------------------------ 립싱크
class LineClock:
    def __init__(self, ep, lines_json):
        self.meta = {d["id"]: d for d in json.load(open(lines_json))} if os.path.exists(lines_json) else {}
        self.voice_dir = f"{BUILD}/ep{ep}/voice"
        self._dur = {}

    def dur(self, lid):
        if lid not in self._dur:
            p = os.path.join(self.voice_dir, f"{lid}.wav")
            try:
                import soundfile as sf
                info = sf.info(p); self._dur[lid] = info.frames / info.samplerate
            except Exception:
                m = self.meta.get(lid, {})
                txt = m.get("text", "")
                # 음성 없는 줄(자막 카드·종이 글씨 등)은 lines.json 의 "dur"(화면에 머무는 초)를 쓴다
                self._dur[lid] = float(m["dur"]) if "dur" in m else 0.5 + 0.16 * len(txt)
        return self._dur[lid]

    def speaker(self, lid):
        return self.meta.get(lid, {}).get("speaker", "")

    def text(self, lid):
        return self.meta.get(lid, {}).get("text", "")


def mouth(clock, cut, speaker, t):
    for lid, t0 in cut.lines:
        if clock.speaker(lid) != speaker:
            continue
        d = clock.dur(lid)
        a, b = t0 + 0.06, t0 + d - 0.12
        if a <= t <= b:
            txt = clock.text(lid)
            n = max(1, len([c for c in txt if '가' <= c <= '힣']))
            ph = (t - a) / max(0.2, b - a) * n
            return 0.2 + 0.8 * abs(math.sin(math.pi * ph)) ** 0.7
    return 0.0


# ------------------------------------------------------------------ 표정 (감정 → 얼굴)
# lines.json emotion → animals.EXPRESSIONS 섞기
EMO_ADELE = {
    "neutral": {}, "deadpan": {"deadpan": 1.0}, "angry": {"angry": 1.0}, "shout": {"shout": 1.0},
    "scream": {"scream": 1.0}, "shock": {"shock": 1.0}, "scared": {"scared": 1.0}, "smug": {"smug": 1.0},
    "sly": {"sly": 1.0}, "sad": {"sad": 1.0}, "happy": {"happy": 1.0}, "sleepy": {"sleepy": 1.0},
    "wide": {"wide": 1.0}, "whisper": {"whisper": 1.0},
}
EMO_HONEY = {
    "neutral": {"deadpan": 0.5}, "deadpan": {"deadpan": 1.0}, "sleepy": {"sleepy": 1.0}, "angry": {"angry": 1.0},
    "shout": {"shout": 1.0}, "scream": {"scream": 1.0}, "shock": {"shock": 1.0}, "scared": {"scared": 1.0},
    "smug": {"smug": 1.0}, "sly": {"sly": 1.0}, "sad": {"sad": 1.0}, "happy": {"happy": 1.0},
    "wide": {"wide": 1.0}, "whisper": {"whisper": 1.0},
}
HONEY_REST = {"deadpan": 0.45}      # 허니 기본 얼굴: 반쯤 내린 눈꺼풀


def adele_face(S, mood, amount=1.0, look=None, **over):
    """= S.adele_face(...). 컷 pose 안에서 아델 표정을 직접 지정."""
    S.adele_face(mood, amount, look, **over)


def line_mood(clock, cut, speaker, t, lead=0.1, tail=0.45):
    """t 에 speaker 가 말하는(직전·직후 포함) 대사의 (emotion, 가중치 0..1). 없으면 (None, 0)."""
    best = (None, 0.0)
    for lid, t0 in cut.lines:
        if clock.speaker(lid) != speaker:
            continue
        d = clock.dur(lid)
        w = min(lin(t, t0 - lead, t0 + 0.08), 1.0 - lin(t, t0 + d, t0 + d + tail))
        if w > best[1]:
            best = (clock.meta.get(lid, {}).get("emotion") or "neutral", w)
    return best


def speaking_rig(S, clock, cut, t, exclude):
    """t 에 말하고 있는 (exclude 가 아닌) 무대 위 캐릭터 리그."""
    for lid, t0 in cut.lines:
        sp = clock.speaker(lid)
        if sp == exclude or not (t0 <= t <= t0 + clock.dur(lid) + 0.25):
            continue
        rig = {"honey": S.honey, "adele": S.adele, "larry": S.larry}.get(sp)
        if rig is not None and abs(rig.root.location.x - S.OFF[0]) > 1.0:
            return rig
    return None


def _head_point(S, rig):
    """리그 머리의 월드 위치 (depsgraph 갱신 없이)."""
    from mathutils import Matrix
    ob = getattr(rig, "neck", None) if getattr(rig, "kind", "") == "honey" else getattr(rig, "head", None)
    if ob is None:
        ob = rig.root
    import honey_biped as HB
    M = HB.world_matrix(ob)
    p = M.translation.copy()
    p.z += 0.06
    return p, M


def _adele_look(S, target):
    """대상 → (look_x, look_z, 머리 로컬 방향)."""
    from mathutils import Vector
    a = S.adele
    if hasattr(target, "root"):
        target = _head_point(S, target)[0]
    if len(target) == 2:
        return float(target[0]), float(target[1]), None
    _, M = _head_point(S, a)
    d = M.inverted() @ Vector(target)
    d.z -= 0.045
    if d.length < 1e-5:
        return 0.0, 0.0, None
    d.normalize()
    return cl(d.x * 1.6, -1, 1), cl(d.z * 1.6, -1, 1), d


def apply_faces(S, clock, cut, t):
    """포즈 뒤에 호출: 입·눈꺼풀·표정(자동 감정/직접 지정)·눈동자·몸 부풀림."""
    A = S.A
    for rig, sp in ((S.honey, "honey"), (S.adele, "adele"), (S.larry, "larry")):
        if rig is None:
            continue
        amt = S._overrides.get(id(rig), mouth(clock, cut, sp, t) if cut is not None else 0.0)
        if sp == "larry":
            S.L.larry_talk(rig, amt)
            continue
        table = A.EXPRESSIONS[rig.kind]
        over = {}
        explicit = S._expr.get(id(rig))
        if sp == "adele" and S._mood is not None:
            e, over = S._mood
        elif explicit is not None:
            e = explicit
        else:
            e = dict(HONEY_REST) if sp == "honey" else {}
            if S._auto and cut is not None:
                emo, w = line_mood(clock, cut, sp, t)
                if emo is not None and w > 0:
                    m = (EMO_HONEY if sp == "honey" else EMO_ADELE).get(emo, {})
                    e = {k: v * (1 - w) for k, v in e.items()}
                    for k, v in m.items():
                        e[k] = e.get(k, 0.0) + v * w
        e = {k: v for k, v in e.items() if k in table}
        try:
            A.set_expression_mix(rig, e)
        except Exception:
            pass
        if sp == "adele":
            f = rig.face
            tgt = S._look
            talking = cut is not None and line_mood(clock, cut, "adele", t, 0.0, 0.0)[1] > 0
            auto_tgt = False
            if tgt is None and S._auto and cut is not None and not talking:
                tgt = speaking_rig(S, clock, cut, t, "adele")
                auto_tgt = tgt is not None
            if tgt is not None and abs(rig.root.location.x - S.OFF[0]) > 1.0:
                lx, lz, d = _adele_look(S, tgt)
                f["look_x"] = cl(f.get("look_x", 0.0) + lx, -1, 1)
                f["look_z"] = cl(f.get("look_z", 0.0) + lz, -1, 1)
                # 컷이 고개를 건드리지 않았으면 고개도 살짝 따라간다
                hh = rig._home.get(rig.head.name)
                if auto_tgt and d is not None and hh is not None and \
                        all(abs(a_ - b_) < 1e-5 for a_, b_ in zip(rig.head.rotation_euler, hh[1])):
                    rig.head.rotation_euler.z += cl(math.atan2(d.x, -d.y), -0.6, 0.6) * 0.45
            for k, v in over.items():
                f[k] = v
        (A.honey_talk if sp == "honey" else A.adele_talk)(rig, amt)
        period = 3.9 if sp == "adele" else 4.6
        bl = 1.0 if ((t + (0.7 if sp == "honey" else 0)) % period) < 0.11 else 0.0
        if getattr(rig, "_force_blink", None) is not None:
            bl = rig._force_blink
        A.blink(rig, bl)
        wk = getattr(rig, "_wink", None)       # (side, 감김 0..1): 한쪽 눈만 따로 (컷이 매 프레임 지정, 쓰고 나면 지움)
        if wk is not None:
            for piv, side in rig.lids:
                if side == wk[0]:
                    piv.rotation_euler.x = R_(A.LID_OPEN + (A.LID_CLOSED - A.LID_OPEN) * wk[1])
            rig._wink = None
    a = S.adele
    a.body.rotation_euler = (a._tilt, a._roll, 0)
    a.body.location.z = a._base_z + a._bob + a._lift
    f = a.face
    bw, bh = f.get("body_w", 1.0), f.get("body_h", 1.0)
    sx, sy, sz = a.body.scale
    a.body.scale = (sx * bw, sy * bw, sz * bh)


# ------------------------------------------------------------------ 메인
def load_episode(ep):
    mod = importlib.import_module(f"ep{ep}_cuts")
    return mod


def timeline_json(ep, mod, clock):
    """컷 순서·시작시각·대사·큐·효과음을 에피소드 전체 시간축으로 펼친다 (ep_post.py 가 읽음)."""
    t = 0.0
    out = dict(ep=ep, fps=FPS, cuts=[], lines=[], cues=[], sfx=[], music=[], title_at=None,
               title=getattr(mod, "TITLE", ""), title_ko=getattr(mod, "TITLE_KO", ""))
    pre = getattr(mod, "PRE_SEGMENTS", [])  # [(id, dur, frames_dir)] 이미 렌더된 구간 (1화 콜드오픈)
    for sid, dur, fdir, extra in pre:
        out["cuts"].append(dict(id=sid, start=t, dur=dur, frames=fdir))
        for lid, t0 in extra.get("lines", []):
            out["lines"].append(dict(id=lid, start=t + t0, dur=clock.dur(lid), speaker=clock.speaker(lid), text=clock.text(lid)))
        for k in ("cues", "sfx", "music"):
            for e in extra.get(k, []):
                out[k].append([t + e[0]] + list(e[1:]))
        t += dur
        if getattr(mod, "TITLE_AFTER", None) == sid:
            out["title_at"] = t; t += 5.0
    for c in mod.CUTS:
        out["cuts"].append(dict(id=c.id, start=t, dur=c.dur, frames=f"{BUILD}/ep{ep}/cuts/{c.id}"))
        for lid, t0 in c.lines:
            out["lines"].append(dict(id=lid, start=t + t0, dur=clock.dur(lid), speaker=clock.speaker(lid), text=clock.text(lid)))
        for e in c.cues:
            out["cues"].append([t + e[0]] + list(e[1:]))
        for e in c.sfx:
            out["sfx"].append([t + e[0]] + list(e[1:]))
        for e in c.music:
            out["music"].append([t + e[0]] + list(e[1:]))
        t += c.dur
        if getattr(mod, "TITLE_AFTER", None) == c.id:
            out["title_at"] = t; t += 5.0
    out["total"] = t
    return out


_GIDX = {}


def main():
    args = dict(a.split("=", 1) for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []))
    ep = int(args.get("ep", 1))
    pct = int(args.get("pct", 33)); samples = int(args.get("samples", 10)); fur = float(args.get("fur", 0.4))
    step = int(args.get("step", 2)); test = args.get("test", "0") == "1"
    mod = load_episode(ep)
    lines_json = getattr(mod, "LINES", f"{BUILD}/ep{ep}/lines.json")
    clock = LineClock(ep, lines_json)
    tl = timeline_json(ep, mod, clock)
    os.makedirs(f"{BUILD}/ep{ep}", exist_ok=True)
    json.dump(tl, open(f"{BUILD}/ep{ep}/timeline.json", "w"), ensure_ascii=False, indent=1)
    if args.get("timeline_only") == "1":
        print("timeline", tl["total"]); return
    want = set(args["cuts"].split(",")) if "cuts" in args else None
    cuts = [c for c in mod.CUTS if want is None or c.id in want]
    S = Stage(ep, fur=fur, setup=getattr(mod, "setup", None), need_larry=getattr(mod, "NEED_LARRY", True), biped=getattr(mod, "BIPED", False))
    sc = S.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True
    sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = pct
    sc.render.use_persistent_data = False
    sc.render.threads_mode = "FIXED"; sc.render.threads = os.cpu_count()
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    A = S.A
    for c in cuts:
        out = f"{BUILD}/ep{ep}/{'test' if test else 'cuts'}/{c.id}"
        os.makedirs(out, exist_ok=True)
        n = int(round(c.dur * FPS))
        frames = [n // 2] if test else list(range(0, n, step))
        if not test and "nshard" in args:
            ns, si = int(args["nshard"]), int(args["shard"])
            frames = [f for f in frames if (gidx := _GIDX.setdefault((c.id, f), len(_GIDX))) % ns == si]
        if test and "tframes" in args:
            frames = [int(round(float(x) * FPS)) for x in args["tframes"].split(",")]
        S.set_light(c.light)
        for f in frames:
            t = f / FPS
            if not test and os.path.exists(f"{out}/{f:04d}.png") and args.get("force") != "1":
                continue
            S.reset()
            c.pose(S, t)
            apply_faces(S, clock, c, t)       # 자동 입/눈/표정
            S.set_cam(c.cam(S, t) if callable(c.cam) else c.cam)
            sc.frame_set(f + 1)
            S.bpy.context.view_layer.update()
            sc.render.filepath = f"{out}/{f:04d}.png"
            t0 = time.time()
            S.bpy.ops.render.render(write_still=True)
            print(f"[{c.id}] frame {f}/{n} t={t:.2f} {time.time() - t0:.1f}s", flush=True)
            for r in S.rigs:
                r._force_blink = None


if __name__ == "__main__":
    main()
