"""움직이는 컷 엔진. 컷 = build() 가 세트를 한 번 만들고 (anim(t), cams) 를 돌려준다. 12fps 로 모든 프레임을 렌더링.
포즈 키: [(시각, {값}), …]. x y z turn rx(눕기 -90) bow roll  hu ht hr(머리 위/돌림/기울임)  lf lo lb rf ro rb(팔 앞/옆/굽힘)  sq(찌그러짐)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from stage import *
FPS = 12
def eio(u): u = min(1, max(0, u)); return u*u*(3-2*u)
def out(u): u = min(1, max(0, u)); return 1-(1-u)**3
def bk(u): u = min(1, max(0, u)); return 1+2.7*(u-1)**3+1.7*(u-1)**2
def bounce(u):
    u = min(1, max(0, u))
    for a, b, c in ((1/2.75, 0, 0), (2/2.75, 1.5/2.75, .75), (2.5/2.75, 2.25/2.75, .9375), (9, 2.625/2.75, .984375)):
        if u < a: return 7.5625*(u-b)**2+c
    return 1
EZ = {'io': eio, 'out': out, 'back': bk, 'bounce': bounce, 'lin': lambda u: min(1, max(0, u)), 'cut': lambda u: 1 if u >= 1 else 0}
def track(keys, base):
    """부분 키를 채워 완전한 키 목록으로."""
    cur = dict(base); r = []
    for k in keys: cur = {**cur, **k[1]}; r.append((k[0], cur, k[2] if len(k) > 2 else 'io'))
    return r
def sample(r, t):
    if t <= r[0][0]: return dict(r[0][1])
    for (a, p, _), (b, q, e) in zip(r, r[1:]):
        if t < b: u = EZ[e]((t-a)/max(1e-6, b-a)); return {k: p[k]+(q[k]-p[k])*u for k in q}
    return dict(r[-1][1])
P0 = dict(x=0, y=0, z=0, turn=0, rx=0, bow=0, roll=0, hu=0, ht=0, hr=0, lf=0, lo=8, lb=10, rf=0, ro=8, rb=10, sq=1, br=0)
class Actor:
    """간신 한 명. talk = [(시작, 끝)] 동안 입이 움직이고 몸이 까딱인다."""
    def __init__(s, keys, talk=(), mouth='grin', walk=(), shake=(), tear=False, **k):
        f = kit.Man.face; kit.Man.face = lambda *a: None
        try: s.m = ganshin(mouth=mouth, **k)
        finally: kit.Man.face = f
        s.mouths = {}
        for n in {mouth, 'open', 'flat'}: a = set(bpy.data.objects); s.m.face(n); s.mouths[n] = list(set(bpy.data.objects)-a)
        s.brows = [o for o in s.m.head.children if abs(o.location.z-.435) < .01]; s.feet = [o for o in s.m.root.children if o.location.z < .33 and o.location.z > .03 and abs(o.location.x) > .1]
        s.rest, s.talk, s.walk, s.shake = mouth, talk, walk, shake; s.r = track(keys, {**P0, 'br': 8 if mouth != 'sad' else -14}); s.fb = [(o, o.location.copy()) for o in s.feet]
    def __call__(s, t):
        p = sample(s.r, t); m = s.m; on = any(a <= t < b for a, b in s.talk); w = any(a <= t < b for a, b in s.walk); op = on and math.sin(t*23)+.6*math.sin(t*37) > -.35
        for n, obs in s.mouths.items():
            for o in obs: o.hide_render = n != ('open' if op else s.rest)
        bob = .025*abs(math.sin(t*11)) if on else .006*math.sin(t*3); hz = 15; st = math.sin(t*hz) if w else 0; j = .03*math.sin(t*75) if any(a <= t < b for a, b in s.shake) else 0
        m.root.location = (p['x']+j, p['y'], p['z']+(.07*abs(math.cos(t*hz)) if w else 0)); m.root.rotation_euler = (R(p['rx']), R(st*7), R(p['turn'])); m.root.scale = (1/math.sqrt(p['sq']), 1/math.sqrt(p['sq']), p['sq'])
        for i, (o, l) in enumerate(s.fb): o.location = l+Vector((0, st*.16*(1 if l.x > 0 else -1), max(0, st*(1 if l.x > 0 else -1))*.08))
        m.body.rotation_euler = (R(p['bow']+(3*math.sin(t*11) if on else 0)), R(p['roll']), 0); m.body.location.z = .62+bob
        m.head.rotation_euler = (R(-p['hu']+(4*math.sin(t*13) if on else 0)), R(p['hr']+(3*math.sin(t*7) if on else 0)), R(p['ht']))
        g = 7*math.sin(t*9) if on else 0; sw = 32*st if w else 0
        m.arm('l', p['lf']+g+sw, p['lo'], p['lb']+abs(sw)); m.arm('r', p['rf']-g-sw, p['ro'], p['rb']+abs(sw))
        for o in s.brows: o.rotation_euler.y = R(p['br']*(1 if o.location.x > 0 else -1)); o.location.z = .435+(.025 if on and math.sin(t*6) > .3 else 0)
B0 = dict(x=0, y=0, z=0, turn=0, hu=0, ht=0, hr=0, lf=0, lo=8, rf=0, ro=8, sq=1)
class BotA:
    def __init__(s, keys, talk=(), eyes='happy', scale=1): s.b = Bot((0, 0, 0), 0, eyes, scale); s.sc = scale; s.talk = talk; s.r = track(keys, B0); s.ant = [o for o in s.b.head.children if o.location.z > .6]
    def __call__(s, t):
        p = sample(s.r, t); b = s.b; on = any(a <= t < c for a, c in s.talk); b.root.location = (p['x'], p['y'], p['z']); b.root.rotation_euler = (0, 0, R(p['turn'])); q = p['sq']; b.root.scale = (s.sc/math.sqrt(q), s.sc/math.sqrt(q), s.sc*q)
        b.head.rotation_euler = (R(-p['hu']+(3*math.sin(t*12) if on else 0)), R(p['hr']+(2.5*math.sin(t*8) if on else 1.2*math.sin(t*2))), R(p['ht'])); b.head.location.z = .76+(.03*abs(math.sin(t*12)) if on else .01*math.sin(t*3)); b.arm('l', p['lf'], p['lo']); b.arm('r', p['rf'], p['ro'])
def mover(ob, keys):
    """물체 하나: loc rot scale 을 키로."""
    r = track([(k[0], {**({a: v for a, v in zip(('x', 'y', 'z'), k[1].get('loc', ()))}), **({a: v for a, v in zip(('a', 'b', 'c'), k[1].get('rot', ()))}), **({'s': k[1]['s']} if 's' in k[1] else {}), **({'sx': k[1]['sx']} if 'sx' in k[1] else {})}, *k[2:]) for k in keys],
              dict(x=ob.location.x, y=ob.location.y, z=ob.location.z, a=math.degrees(ob.rotation_euler.x), b=math.degrees(ob.rotation_euler.y), c=math.degrees(ob.rotation_euler.z), s=ob.scale.x, sx=1))
    def f(t): p = sample(r, t); ob.location = (p['x'], p['y'], p['z']); ob.rotation_euler = (R(p['a']), R(p['b']), R(p['c'])); ob.scale = (p['s']*p['sx'], p['s'], p['s'])
    return f
def set_cam(cam, cams, t):
    """cams = [(시작, 끝, (위치, 바라보는 곳, 렌즈), (끝 위치, 끝 바라보는 곳, 렌즈) 또는 None, 흔들림)]"""
    c = [c for c in cams if c[0] <= t] or [cams[0]]; a, b, p, q, *sh = c[-1]; q = q or p; u = eio((t-a)/max(.01, b-a)); L_ = [Vector(p[0]).lerp(Vector(q[0]), u), Vector(p[1]).lerp(Vector(q[1]), u), p[2]+(q[2]-p[2])*u]
    k = (sh[0] if sh else 0)*max(0, 1-(t-a)/.45); L_[1] += Vector((k*math.sin(t*61), 0, k*math.cos(t*53))); cam.location = L_[0]; cam.rotation_euler = (L_[1]-L_[0]).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = L_[2]
def render(shots, durs, outdir, w=768, h=432, spp=5, only=None, step=1):
    for n, b in enumerate(shots, 1):
        if only and n not in only: continue
        N = max(6, round(durs[n-1]*FPS)); todo = [k for k in range(0, N, step) if not os.path.exists(f'{outdir}/{n:03d}_{k:03d}.png')]
        if not todo: continue
        reset(); setup(w, h, spp); D = N/FPS; an, cams = b(D); camera((0, -6, 1.5), (0, 0, 1)); sc = bpy.context.scene; sc.render.use_persistent_data = True
        for k in todo:
            t = k/FPS
            for f in an: f(t)
            set_cam(sc.camera, cams, t); bpy.context.view_layer.update(); sc.render.filepath = os.path.abspath(f'{outdir}/{n:03d}_{k:03d}.png'); bpy.ops.render.render(write_still=True)
