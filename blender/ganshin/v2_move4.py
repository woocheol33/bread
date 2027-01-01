"""4편 움직임. 장면(v2_ep4.py)을 그대로 세우고 그 위에 동작을 얹는다. 명령은 v2_go4.py 에 있다.
기본: 앞 컷의 표정·팔에서 이어서 시작 → 웅크림 → 이번 자세로 튕겨 나옴 → 흔들리며 멎음 → 숨쉬기·눈 깜빡임. 입은 말하지 않는다.
장면마다 @mv('이름') 함수가 대사 속 낱말이 나오는 시각(c.at('낱말'))에 맞춰 일을 일으킨다."""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2_move as MM, v2_ep4 as E, v2_narr4 as Q
from v2_move import track, sample, eio, out, bk, bounce, GOLD, CONF, FPS
from kit import *
from mathutils import Matrix, Euler
MV = {}; INK = '#17181C'; RED = '#CF2127'; YEL = '#FFE27A'; NEON = '#8FE3FF'
def mv(*ns):
    def g(f):
        for n in ns: MV[n] = f
        return f
    return g
REC = dict(P=[]); _st = E.Toon.start
def start(s, /, **k): r = _st(s, **k); REC['P'].append(s); return r
E.Toon.start = start
def rec(n):
    f = getattr(E, n)
    def g(*a, **k): o = f(*a, **k); REC.setdefault(n, []).append(o); return o
    setattr(E, n, g)
for n in ('bcard', 'leg', 'bubblebox', 'heart', 'calendar', 'laptop', 'text', 'sleeve', 'cyl', 'ball', 'box', 'back_ganshin', 'confetti_'): hasattr(E, n) and rec(n)
LOOK = [None]; _cam = E.camera
def cam2(loc, look, *a, **k): LOOK[0] = Vector(look); return _cam(loc, look, *a, **k)
E.camera = cam2
EXP = {'Padding': 'lid px pz es br bz sm lf lo lb rf ro rb head hroll bow roll', 'Tie': 'lid px pz es br bz sm la ra laf raf bend head hroll roll', 'Sock': 'lid px pz es br bz sm toe roll', 'Owner': 'lid px pz es br', 'Phone': 'lid es sm turn'}
EXP = {k: v.split() for k, v in EXP.items()}
OPEN = {'gasp', 'cheer', 'view1'}      # 깜짝·환호만 입을 벌린 채로 둔다(말하는 입이 아님)
LITE = {'dark': .75, 'dim': .85, 'phone': .7, 'on': .1, 'day': .15, 'sunset': .2, 'hall': .05, 'town': .35}
def glow(f, e):
    """효과를 어두운 장롱에서도 보이게 스스로 빛나게 한다."""
    def g(*a, **k):
        q = set(bpy.data.objects); r = f(*a, **k); M = {}
        for o in set(bpy.data.objects)-q:
            if o.type == 'MESH' and o.data.materials:
                m = o.data.materials[0]
                if m.name not in M: n = m.copy(); b = next(x for x in n.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = b.inputs['Base Color'].default_value; b.inputs['Emission Strength'].default_value = e; M[m.name] = n
                o.data.materials[0] = M[m.name]
        return r
    return g
wave, rays, trail, siren = MM.wave, MM.rays, MM.trail, MM.siren; boom_, puff = glow(MM.boom_, .7), glow(MM.puff, .35)
class C:
    """줄 하나(k: 0부터)를 세우고 동작을 모은다."""
    def __init__(s, k, prev):
        REC.clear(); REC['P'] = []; E.SET.clear(); s.k = k; s.i = k+1; s.name, s.line, _ = Q.N[k]; s.D = Q.dur(k); s.prev = prev; s.again = s.name in [q[0] for q in Q.N[:k]]
        E.PIC[s.name](); s.P = REC['P']; s.S = dict(E.SET); s.fs, s.ov, s.pl, s.skip, s.delay, s.sfx, s.hits, s.fl, s.pan, s.expk, s.litk = [], {}, {}, set(), {}, [], [], [], None, None, None; s.still = False; s.noent = set(); s.fit = []
        s.tops = [o for o in bpy.data.objects if o.parent is None and o.type not in ('CAMERA', 'LIGHT')]
        for p in s.P:
            if s.name not in OPEN: p.p['mo'] = 0
            p.apply(p.p)
        s.T = {id(p): dict(p.p) for p in s.P}; s.man = (REC.get('back_ganshin') or [None])[0]
        if s.name in MV: MV[s.name](s)
        s.auto(); s.tail()
    def n(s, kind): return REC.get(kind, [])
    def one(s, n, k=0): return [p for p in s.P if type(p).__name__ == n][k]
    def al(s, n): return [p for p in s.P if type(p).__name__ == n]
    def near(s, x, y, z): return min(s.tops, key=lambda o: (o.location-Vector((x, y, z))).length)
    def at(s, w, end=False):
        """대사에서 낱말 w 가 나오는(끝나는) 시각."""
        i = s.line.index(w)+(len(w) if end else 0); return min(s.D-.05, Q.speech(s.line[:i]) if i else .05)
    def snd(s, t, k): s.sfx.append((round(max(0, t), 2), k))
    def hit(s, t, k='t', g=.06): s.hits.append((t, g)); s.snd(t, k)
    def key(s, p, keys, shake=()): s.ov[p] = (keys, shake)
    def plus(s, p, f): s.pl.setdefault(p, []).append(f)      # 기본 동작 위에 더하기: f(t) -> {값: 더할 양}
    def force(s, p, f): s.pl.setdefault(p, []).append(lambda t: {('=', a): b for a, b in f(t).items()})
    off = MM.C.off
    def lit(s, keys): s.litk = track(keys, dict(v=1))
    def flash(s, t, col=(.6, .9, 1), e=260, loc=(.3, -2.2, 2.4), d=7): s.fl.append((t, col, e, loc, d))
    def door(s, keys):
        """문틈 폭을 움직인다."""
        g0 = s.S['gap']; r = track(keys, dict(g=g0)); sl, (a, b), k = s.S['slit'], s.S['doors'], s.S['key']; e0 = k.data.energy
        def f(t): g = max(.004, sample(r, t)['g']); sl.scale.x = g/g0; a.location.x = -2.72-g/2-.34; b.location.x = -2.72+g/2+.34; k['g'] = .35+.65*g/g0
        s.fs.append(f); k['g'] = 1.0
    def auto(s):
        D = s.D; cnt = {}
        for j, p in enumerate(s.P):
            n = type(p).__name__; k = cnt.get(n, 0); cnt[n] = k+1
            if p in s.skip: continue
            T = s.T[id(p)]; q = (s.prev.get(n) or [None])[min(k, len(s.prev.get(n) or [0])-1)] if n in EXP else None; S = {**T, **({e: q[e] for e in EXP[n] if e in q and not (e == 'turn' and abs(q[e]-T[e]) > 60)} if q and k < 2 and s.name not in ('town', 'same', 'town_open') else {})}
            d = s.delay.get(p, min(.05+.05*(j % 4), D*.15)); m = d+min(.38, D*.35)
            if n == 'Hand':
                M = Euler((R(T['a']), R(T['b']), R(T['c'])), 'XYZ').to_matrix(); v = M@Vector((0, 0, -1.15)); S = {**T, 'x': T['x']+v.x, 'y': T['y']+v.y, 'z': T['z']+v.z}
                if p in s.noent: S = T
                keys = [(0, S), (d, S), (m, T, 'back')]
            elif n in ('Chicken', 'Pigeon'): keys = [(0, S), (d, {'sq': .9}), (m, {'sq': 1.05}, 'back'), (m+.15, {'sq': 1})]
            else:
                hang = n in ('Padding', 'Tie'); keys = [(0, S), (d, S), (d+.1, {'sq': .93*T['sq'], 'bow': S['bow']+(0 if hang else 3)}), (m, {**T, 'sq': T['sq']*1.05}, 'back'), (m+.15, {'sq': T['sq']})]
            sh = ()
            if p in s.ov: kk, sh = s.ov[p]; keys = kk
            s.fs.append(s.toon(p, T, keys, sh, j, n, m))
        if s.man: s.fs.append(s.back(s.man))
        if hasattr(s, 'late'): s.late()
        s.tail = s.fitall
        st = s.i % 4; L = bpy.context.scene.camera.location.copy(); g = L.length*.04; pan = s.pan or [(0, [dict(f=-g), dict(f=-g*.3, r=-.16), dict(f=g*.6, u=.05), dict(f=-g*.3, r=.16)][st]), (D, [dict(f=g*1.2), dict(f=g*.5, r=.16), dict(f=-g*.5), dict(f=g*.5, r=-.14)][st], 'io')]
        cam = bpy.context.scene.camera; LK = LOOK[0]; e0 = cam.rotation_euler.copy(); fw = e0.to_matrix(); v, rt = fw@Vector((0, 0, -1)), fw@Vector((1, 0, 0)); r = track(pan, dict(f=0, r=0, u=0, o=0, w=0))
        def cf(t):
            p = sample(r, t); k = sum(w*math.exp(-(t-h)*7)*math.sin((t-h)*55) for h, w in s.hits if h <= t < h+.6); cam.location = L+v*p['f']+rt*p['r']+Vector((0, 0, p['u']+k)); cam.rotation_euler = (e0.x+k*.12, e0.y, e0.z)
            if p['o'] or p['w']: rz = Matrix.Rotation(R(p['o']), 4, 'Z'); cam.location = LK+rz@(cam.location-LK); m = rz@cam.rotation_euler.to_matrix().to_4x4()@Matrix.Rotation(R(p['w']), 4, 'Z'); cam.rotation_euler = m.to_euler()
        s.fs.append(cf); vs = bpy.context.scene.view_settings; ek = track(s.expk or [(0, {})], dict(e=0)); b0 = LITE.get(s.S.get('mode'), 0); s.fs.append(lambda t: setattr(vs, 'exposure', b0+sample(ek, t)['e']))
        LS = [(o, o.data.energy) for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type in ('AREA', 'SPOT')]; w = bpy.context.scene.world; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND') if w else None; w0 = b.inputs[1].default_value if b else 0; lk = s.litk
        def lf(t):
            v = sample(lk, t)['v'] if lk else 1
            for o, e in LS: o.data.energy = e*v*o.get('g', 1)
            if b: b.inputs[1].default_value = w0*max(.12, v)
        s.fs.append(lf)
        for t0, col, e, loc, d in s.fl: l = bpy.data.lights.new('fl', 'POINT'); l.color = col; l.shadow_soft_size = .5; o = link(bpy.data.objects.new('fl', l), None, loc); s.fs.append(lambda t, l=l, t0=t0, e=e, d=d: setattr(l, 'energy', e*math.exp(-(t-t0)*d) if t >= t0 else 0))
    def fitall(s):
        """글자판마다: 떠 있는 동안 카메라에 다 들어오도록 통째로 옮긴다(위 4%, 아래 자막 자리 20% 비움)."""
        from bpy_extras.object_utils import world_to_camera_view as W; sc = bpy.context.scene; cam = sc.camera
        for g, a, b in s.fit:
            a, b = min(a+.3, s.D-.06), min(b, s.D-.04); V = []
            for t in (a, (a+b)/2, b):
                if t < a: continue
                [f(t) for f in s.fs]; bpy.context.view_layer.update(); Z = [W(sc, cam, o.matrix_world@Vector(q)) for o in g.children_recursive if o.type in ('MESH', 'FONT') for q in o.bound_box]
                if not Z: continue
                d = sum(q.z for q in Z)/len(Z); fy = d*36/cam.data.lens*9/16; fx = d*36/cam.data.lens; V.append((min(q.x for q in Z), max(q.x for q in Z), min(q.y for q in Z), max(q.y for q in Z), fx, fy))
            if not V: continue
            x0, x1, y0, y1 = min(v[0] for v in V), max(v[1] for v in V), min(v[2] for v in V), max(v[3] for v in V); fx, fy = V[0][4], V[0][5]; dx = max(0, .025-x0)-max(0, x1-.975); dz = max(0, .22-y0)-max(0, y1-.955); g.location.x += dx*fx; g.location.z += dz*fy
    def toon(s, p, T, keys, shake, j, n, land):
        r = track(keys, T); ph = j*.83+s.i*.37; pl = s.pl.get(p, []); D = s.D; zz = T.get('lid', 0) > .8; say = Q.speech(s.line)
        def f(t):
            q = sample(r, t); u = max(0, t-land); br = math.sin(t*3.2+ph)
            q['sq'] *= 1+.008*br
            if n in ('Padding', 'Tie') and not s.still: q['roll'] += 3.2*math.exp(-u*1.6)*math.sin(u*7)*(1 if t > land else 0)+1.1*math.sin(t*1.7+ph); q['hroll'] += 1.3*math.sin(t*2.1+ph)
            elif n == 'Sock' and not s.still: q['roll'] += 1.2*math.sin(t*2+ph); q['toe'] += 7*max(0, math.sin(t*5+ph))
            elif n == 'Owner' and not s.still: q['z'] += .012*br+(.02*abs(math.sin(t*8.5)) if t < say else 0); q['px'] += .12*math.sin(t*1.9+ph)
            elif n == 'Phone' and not s.still: q['bow'] += 1.3*math.sin(t*2.4+ph); q['roll'] += 1.1*math.sin(t*1.8+ph); q['glow'] *= 1+.12*math.sin(t*5+ph)
            elif n == 'Hand': q['b'] += 1.5*math.sin(t*2.6+ph)
            elif n == 'Pigeon': q['nod'] += 12*max(0, math.sin(t*6+ph)); q['head'] += 10*math.sin(t*2+ph)
            if D > 1.9 and n in ('Padding', 'Tie', 'Sock') and not s.still and not zz: w = eio((t-D*.52)/.3)-eio((t-D*.9)/.3); q['px'] += .5*w*(-1 if T['px'] > 0 else 1); q['bz'] += .5*w
            for g in pl:
                for a, b in g(t).items():
                    if isinstance(a, tuple): q[a[1]] = b
                    else: q[a] += b
            if 'lid' in q and not zz and t > .4 and q['lid'] < .7 and (t+ph) % 2.7 < .1: q['lid'] = 1
            if any(a <= t < b for a, b in shake): q['x'] += .022*math.sin(t*75)
            q['stain'] = T['stain'] if 'stain' in T and ('=', 'stain') not in {k for g in pl for k in g(t)} else q.get('stain', 0); p.apply(q)
        return f
    def back(s, m):
        y0, b0, h0 = m.body.location.z, m.body.rotation_euler.copy(), m.head.rotation_euler.copy(); A = {k: (a.rotation_euler.copy(), b.rotation_euler.copy()) for k, (a, b, x) in m.arms.items()}; R0 = m.root.location.copy(); tz = m.root.rotation_euler.z; hk = track(getattr(s, 'mk', [(0, {})]), dict(h=0, t=0, lf=0, rf=0, lo=0, ro=0, b=0, x=0, y=0, z=0, j=0, tr=0))
        def f(t):
            q = sample(hk, t); J = q['j']*math.sin(t*60); m.body.location.z = y0+.01*math.sin(t*3.2); m.body.rotation_euler = (b0.x+R(q['b']), b0.y+R(.8*math.sin(t*1.7)), b0.z); m.head.rotation_euler = (h0.x-R(q['h']), h0.y, h0.z+R(q['t'])); m.root.location = R0+Vector((q['x']+J*.01, q['y'], q['z'])); m.root.rotation_euler.z = tz+R(q['tr'])
            for k, (sh, el, x) in m.arms.items(): e, l = A[k]; sh.rotation_euler = (e.x-R(q[k+'f']+J), e.y-R(x*q[k+'o']), e.z); el.rotation_euler = l
        return f

# ───────── 작은 도구
def pop(c, o, t, s='p', d=.22, end=None):
    """뽁 하고 나타나기(end 에 사라지기)."""
    k = [(0, {'k': 0}), (max(.001, t), {'k': 0}), (t+d, {'k': 1}, 'back')]
    if end: k += [(end, {}), (end+.15, {'k': 0})]
    else: k += [(max(t+d+.05, c.D), {'dz': .04})]
    if o.parent is None and (o.type == 'FONT' or any(q.type == 'FONT' for q in o.children)) and '간신' not in [q.data.body for q in o.children if q.type == 'FONT']: g = empty(); o.parent = g; c.fit.append((g, t+d, end or c.D))
    c.off(o, k); s and c.snd(t, s)
def card(c, w, x, z, t, bg=RED, fg='#FFFFFF', size=.24, wd=None, rot=0, y=-.6, end=None, s='p', e=.45):
    """말에 맞춰 튀어나오는 빛나는 글자판."""
    n = empty(None, (x, y, z), (0, rot, 0)); n_ = len(w.replace(' ', '')); wd = wd or size*(n_*.86+1.1); box((wd, .07, size*1.9), bg, n, bev=.06, emit=e); text(w, size, fg, n, (0, -.05, 0), ext=.004, emit=e); pop(c, n, t, s, end=end); return n
def big(c, w, x, z, t, size=.9, col=YEL, y=-.5, end=None, s='p', e=1.0, rot=0): o = text(w, size, col, None, (x, y, z), (90, rot, 0), ext=.03, emit=e); pop(c, o, t, s, end=end); return o
def hop(t, ts, h=.16, w=.3): return sum(h*math.sin(math.pi*(t-a)/w) for a in ts if a <= t < a+w)
def pul(t, a, b, r=.15): return eio((t-a)/r)-eio((t-b)/r)
def wob(t, a, f=40, k=6): return math.sin((t-a)*f)*math.exp(-(t-a)*k) if t >= a else 0
def lines(c, o, t0, s, d=.0): pass
def typed(c, o, seq):
    """글자가 쳐지고 지워진다. seq = [(시각, 글)]"""
    def f(t):
        b = ''
        for a, w in seq:
            if t >= a: b = w
        if o.data.body != (b or ' '): o.data.body = b or ' '
    c.fs.append(f); [c.snd(a, 'r') for a, w in seq[1:] or seq]
def steam(c, pts, t0=0):
    """피어오르는 김(장면에 이미 있는 하얀 공)."""
    for i, o in enumerate(pts):
        L = o.location.copy()
        def f(t, o=o, L=L, i=i): u = ((t-t0)*.55+i/len(pts)) % 1; o.location = (L.x*.4+L.x*.6+.12*math.sin(t*2+i*2), L.y, pts[0]['z0']+1.05*u); o.scale = (max(.01, math.sin(math.pi*u))*1.1,)*3
        c.fs.append(f)
    for o in pts: o['z0'] = min(q.location.z for q in pts)-.1
def follow(c, o, e, d, t0=0, t1=99):
    """물건이 손을 따라다닌다."""
    def f(t):
        if t0 <= t < t1: bpy.context.view_layer.update(); o.location = e.matrix_world.translation+Vector(d)
    c.fs.append(f)
def heartbeat(c, n=.62):
    t = .2
    while t < c.D-.1: c.snd(t, 't'); t += n
def rip(c, x, y, z, t, col=YEL, r=1.5): wave(c, (x, y, z), t, col, r, False, .6, .035); wave(c, (x, y, z), t+.16, col, r*.7, False, .6, .03)

# ───────── 딩동, 숨기, 치킨
@mv('doze')
def _(c):
    D = c.D
    if c.again:      # 마지막 딩동: 조용하게
        c.lit([(0, {'v': .75}), (D, {'v': .9})]); c.snd(.25, 'd'); rip(c, -2.6, 1.1, 1.8, .25, YEL, 1.0)
        for p in c.P: c.force(p, lambda t: dict(lid=.95*(1-eio((t-.45)/.5)))); c.plus(p, lambda t: dict(px=-1*eio((t-.7)/.4)))
        c.pan = [(0, dict(f=.3)), (D, dict(f=.9, r=-.25))]; return
    c.snd(.12, 'd'); c.snd(.12, 'n'); rip(c, -2.5, 1.0, 1.9, .12, YEL, 2.0); card(c, "딩동", -1.9, 2.62, .15, YEL, INK, .26, rot=-7, y=-.9)
    for j, p in enumerate(c.P): c.plus(p, lambda t, j=j: dict(z=hop(t, (.3+.05*j,), .1, .25), roll=5*wob(t, .3+.05*j, 30, 5))); c.force(p, lambda t, j=j: dict(lid=.95*(1-eio((t-.75-.12*j)/.1)), es=1+.2*eio((t-.75-.12*j)/.1), px=-eio((t-.9)/.2)))
    c.pan = [(0, dict(f=-.3)), (D*.55, dict(f=-.1)), (D, dict(f=.7, r=-.3))]
@mv('alert')
def _(c):
    for j, p in enumerate(c.P): c.plus(p, lambda t, j=j: dict(z=hop(t, (.12+.03*j,), .22, .32)))
    c.hit(.12, 't', .1); c.snd(.1, 'P'); c.pan = [(0, dict(f=-.4)), (.3, dict(f=.35), 'back'), (c.D, dict(f=.5, r=-.25))]; c.door([(0, {'g': .1}), (.5, {'g': .17})])
@mv('tie_count')
def _(c):
    q = c.again; T = [c.at('셋'), c.at('둘'), c.at('하나')]; T[0] = .12; p = c.one('Tie'); p_ = c.P
    for i, t in enumerate(T): big(c, str(3-i), .98, 2.18, t, .8 if not q else .55, YEL if not q else '#FFF1D6', -.55, end=(T[i+1]-.08 if i < 2 else None), s='P' if not q else 't', e=1.2 if not q else .7)
    c.plus(p, lambda t: dict(z=hop(t, T, .12 if not q else .0, .28), ra=-45*sum(pul(t, a+.15, b, .1) for a, b in zip(T, T[1:]+[9])), roll=(.8*math.sin(t*42) if q else 0)))
    for o in p_:
        if o is not p: c.plus(o, lambda t: dict(z=-.07*sum(eio((t-a)/.12) for a in T), roll=(.8*math.sin(t*39) if q else 0)))
    c.pan = [(0, dict(f=-.35, r=.35, u=.06)), (T[1], dict(f=-.2, r=.35, u=.06)), (c.D, dict(f=.05 if q else .15, r=.35, u=.08, w=0 if q else 3))]
    if q: c.lit([(0, {'v': .9})])
    else: [c.hits.append((t, .05)) for t in T]
@mv('slam')
def _(c):
    t = .3; c.door([(0, {'g': .75}), (t-.14, {'g': .7}), (t, {'g': .05}, 'lin'), (t+.08, {'g': .09}), (t+.18, {'g': .04})]); c.lit([(0, {'v': 1.5}), (t-.02, {'v': 1.5}), (t+.02, {'v': .12}, 'cut'), (t+.45, {'v': .12}), (1.3, {'v': 1.05})]); c.hits = [(t, .3)]; c.snd(t, 'B'); c.snd(.02, 'w')
    wave(c, (-2.5, .9, 1.6), t, YEL, 3.4, False, .5, .07); puff(c, (-2.3, .6, .05), t, 24, 2.6, '#B8A9C4', .28, d=1.1, up=1.3); boom_(c, (-2.5, .8, 1.7), t, GOLD, 26, 4.2, .09)
    for j, p in enumerate(c.P):
        if type(p).__name__ == 'Owner': c.force(p, lambda t: dict(lid=1-eio((t-.95)/.1), es=1.15*bk((t-.9)/.25)+.001)); c.plus(p, lambda t: dict(px=.9*math.sin((t-1)*5) if 1.2 < t < 2 else 0)); continue
        c.plus(p, lambda u, j=j: dict(x=(-.5*(1-eio(u/.28))), roll=16*wob(u, t+.05*j, 11, 2.4), z=hop(u, (t+.03*j,), .2, .3))); c.force(p, lambda u, j=j: dict(lid=1-bk((u-.55-.14*j)/.12) if u > t else 0))
    for o in c.n('box')[-4:]: pop(c, o, 1.15, None)
    c.snd(1.0, 'p'); c.pan = [(0, dict(f=.1, r=-.6)), (t, dict(f=.3, r=-.5)), (.95, dict(f=.1, r=0)), (c.D, dict(f=.15, r=.12, u=.05))]
@mv('owner_deny')
def _(c):
    o, p, h = c.one('Owner'), c.one('Phone'), c.one('Hand'); t = c.at('없는'); c.force(o, lambda u: dict(lid=.35+.65*eio((u-t)/.18), es=max(.01, 1-bk((u-t-.35)/.25)) if u < c.D-.45 else bk((u-c.D+.45)/.2)+.01)); c.force(o, lambda u: dict(lid=.35 if u > c.D-.45 else .3+.7*eio((u-t)/.18), px=-1 if u > c.D-.4 else -.3))
    c.plus(h, lambda u: dict(b=14*math.sin(u*7)*(1-eio((u-t)/.2)), z=-1.7*eio((u-t-.1)/.4))); puff(c, (2.1, .1, 1.7), t+.35, 16, .8, '#CFC3E8', .2, up=.5); c.snd(t+.3, 'w'); c.snd(c.D-.4, 'p'); c.plus(p, lambda u: dict(turn=-32*pul(u, t+.55, t+1.1)+26*pul(u, t+1.15, 9), es=.15*eio((u-t-.4)/.2))); c.pan = [(0, dict(f=-.1)), (t, dict(f=.1)), (c.D, dict(f=.6, r=.25))]
@mv('phone_talk')
def _(c):
    p = c.one('Phone'); pop(c, c.n('bubblebox')[0], c.at('치킨')-.1, 'd'); c.plus(p, lambda t: dict(x=.03*math.sin(t*70)*pul(t, .1, .55), z=hop(t, (c.at('치킨')-.15,), .14, .3))); c.snd(.1, 'd'); c.flash(.1); c.flash(c.at('치킨')); rip(c, 2.0, -.5, 1.4, .1, NEON, .9)
    for q in c.P[:3]: c.plus(q, lambda t: dict(px=.6*eio((t-.2)/.2), head=14*eio((t-.25)/.3)) if 'head' in c.T[id(q)] else dict(px=.5*eio((t-.2)/.2)))
    c.plus(c.one('Owner'), lambda t: dict(es=.3*eio((t-c.at('치킨'))/.12), px=-.3))
@mv('owner_angry')
def _(c):
    T = [c.at('저죠'), c.at('벨을'), c.at('눌러요'), c.at('문 앞'), c.at('두고')]; h, p, o = c.one('Hand'), c.one('Phone'), c.one('Owner'); c.plus(h, lambda t: dict(b=-34*hop(t, T, 1, .3), x=-.25*hop(t, T, 1, .3))); c.plus(p, lambda t: dict(lid=.5*hop(t, T, 1, .3), bow=-7*hop(t, T, 1, .3), x=-.1*hop(t, T, 1, .3))); c.plus(o, lambda t: dict(z=hop(t, T, .09, .25), br=6*eio((t-T[1])/.2)))
    [c.hit(t, 't', .03) for t in T]; card(c, "문 앞에 두고 가세요", 1.5, 2.75, T[3]-.05, YEL, INK, .2, rot=-3); c.pan = [(0, dict(f=-.1)), (T[1], dict(f=.1)), (T[3]-.1, dict(f=-.3, u=.22)), (c.D, dict(f=-.15, u=.22))]
@mv('arm_out')
def _(c):
    p = c.one('Padding'); a, b = .35, c.at('받습니다'); ch = E.Chicken(x=-9, z=0, s=.62, steam=1); c.door([(0, {'g': .12}), (a-.05, {'g': .5}, 'out'), (b+.7, {}), (b+.95, {'g': .2})]); T = c.T[id(p)]
    c.key(p, [(0, {'lo': 12, 'len': 1, 'head': 0, 'hroll': 0}), (a-.1, {'sq': .9, 'lo': 24, 'len': .8}), (a+.12, {'sq': 1.06, 'lo': 74, 'len': 1.5, 'head': -22}, 'out'), (a+.3, {'len': 1.38, 'sq': 1}), (b-.45, {'lo': 64}), (b-.2, {'lo': 80}), (b, {'lo': 70, 'len': 1.5}), (b+.12, {'sq': .92}), (b+.5, {'len': 1.0, 'lo': 46, 'sq': 1.06, 'hroll': 8, 'head': 6}, 'out'), (b+.75, {'sq': 1, 'px': .8, 'sm': .3}), (c.D, {'lo': 42})])
    c.fs.append(lambda t: None); c.late = lambda: follow(c, ch.root, p.hh, (-.02, -.3, -.62), 0); c.snd(a, 'w'); c.snd(a+.1, 'F'); c.snd(b+.1, 'w'); c.hit(b+.5, 't', .09)
    c.skip.add(ch); c.fs.append(lambda t: setattr(ch.root, 'scale', (.62*(1 if t > b-.02 else .001),)*3)); trail(c, lambda t: (-3.1+1.3*out((t-b-.1)/.4), -.5, 1.0), b+.1, b+.5, (YEL, '#FFFFFF', '#FFFFFF', '#F4EBDA'), 14, .09); c.one('Owner'); c.plus(c.one('Owner'), lambda t: dict(es=.25*eio((t-b-.4)/.15)))
    for q in c.P[1:3]: c.plus(q, lambda t: dict(z=hop(t, (a+.05, b+.5), .1, .25)))
    c.plus(c.one('Owner'), lambda t: dict(x=-.62, z=.24)); c.pan = [(0, dict(r=-.5, f=.3)), (a+.1, dict(r=-.85, f=0, u=.05), 'out'), (b, dict(r=-.8, f=.1, u=.06)), (c.D, dict(r=-.5, f=.3, u=.08), 'io')]
@mv('box_in')
def _(c):
    b = c.one('Chicken'); c.plus(b, lambda t: dict(z=hop(t, (.05,), .25, .3), lid2=26*eio((t-.35)/.2))); c.hit(.33, 'd', .05); c.plus(c.one('Owner'), lambda t: dict(es=.2*eio((t-.3)/.15), x=-.55)); boom_(c, (-1.35, -.9, 1.2), .33, GOLD, 18, 2.6, .06); c.pan = [(0, dict(r=-.45, f=.2, u=.05)), (c.D, dict(r=-.4, f=.6, u=.05))]
@mv('crunch')
def _(c):
    t, u = .12, c.at('밖에'); h, o = c.one('Hand'), c.one('Owner'); L = c.n('leg')[0]; A, B_ = c.n('bubblebox')[:2]; mv_ = lambda t: pul(t, 0, .45, .12)
    c.off(L, [(0, {'dx': -.1, 'dz': -.5}), (t, {'dx': -.38, 'dz': .32}, 'out'), (t+.1, {'dx': -.34}), (t+.2, {'dx': -.4}), (t+.5, {'dx': 0, 'dz': 0}, 'io'), (u, {}), (u+.2, {'dx': .25, 'dz': -.5})]); c.noent.add(h); c.key(h, [(0, {'z': .05, 'x': .9}), (t, {'x': .62, 'z': .87}, 'out'), (t+.2, {}), (t+.5, {'x': 1.0, 'z': .55}), (u, {}), (u+.2, {'x': 1.25, 'z': .05})])
    pop(c, A, t+.05, None, end=u); pop(c, B_, t+.3, None, end=u); c.hit(t, 'r', .07); c.snd(t, 'c'); c.snd(t+.25, 'r'); boom_(c, (.55, -.5, 1.6), t, ('#C77B2B', '#E8A54A', '#8A4A1A'), 22, 2.6, .07, .7)
    c.force(o, lambda q: dict(lid=.9 if q < t+.3 else .2 if q < u else 0, es=1+.35*eio((q-u)/.1), px=-1*eio((q-u)/.15)+.0 if q < u+.7 else math.cos((q-u-.7)*6)*-1, pz=-.6+.6*eio((q-u)/.1))); c.lit([(0, {'v': 1.1}), (u, {}), (u+.15, {'v': .65})]); c.pan = [(0, dict(f=.5)), (u, dict(f=.3)), (u+.2, dict(f=.95, u=.1), 'out'), (c.D, dict(f=1.15, u=.1))]
# ───────── 소원과 글
@mv('wish')
def _(c):
    t = c.at('유명'); o, p = c.one('Owner'), c.one('Phone'); rays(c, 1.55, 1.2, 1.95, t, '#FFC93A', 16, 4.5, .8); boom_(c, (1.55, -.2, 1.5), t, CONF, 36, 4.0, .08, 1.2, 5, 3, 1.8); c.hit(t, 'd', .08); c.snd(t, 'w'); c.flash(t, (1, .8, .4), 300); c.plus(o, lambda u: dict(es=.3*bk((u-t)/.25)-.1, z=hop(u, (t,), .1, .35)-.12*eio((u-t)/.2))); c.plus(p, lambda u: dict(turn=-26*eio((u-t)/.25), lid=.3*pul(u, .3, t))); L = c.n('leg')[0]; c.off(L, [(0, {}), (t, {}), (t+.25, {'dz': .35, 'db': 12}, 'back'), (c.D, {'db': -8})]); c.plus(c.one('Hand'), lambda u: dict(z=.35*bk((u-t)/.25)))
    c.lit([(0, {'v': .7}), (t, {}), (t+.2, {'v': 1.5})]); card(c, "유명해지고 싶다", 1.55, 2.85, t, '#E3B23C', INK, .22, rot=-3); c.pan = [(0, dict(f=.6)), (t-.1, dict(f=.8)), (t+.2, dict(f=-.7, u=.3), 'out'), (c.D, dict(f=-.45, u=.28, w=3))]
@mv('secret')
def _(c): o = c.one('Owner'); c.lit([(0, {'v': 1.2}), (.25, {'v': .45})]); c.plus(o, lambda t: dict(px=1.5*math.sin(t*6), s=.3*eio(t/.5), y=-.5*eio(t/.5))); c.plus(c.one('Hand'), lambda t: dict(x=-.25*eio(t/.4))); c.snd(.05, 'w'); c.pan = [(0, dict(f=0)), (c.D, dict(f=.5))]
@mv('owner_sly')
def _(c):
    t, u = c.at('아무도'), c.at('서운'); o = c.one('Owner'); c.force(o, lambda q: dict(br=8-26*eio((q-u)/.25), lid=.35-.15*eio((q-t)/.2)+.3*eio((q-u)/.3), px=-.9+1.6*pul(q, t, u, .2), pz=-.9*eio((q-u)/.25))); c.plus(o, lambda q: dict(x=-.25*pul(q, .2, .7, .2)-.05*pul(q, .75, 9, .2), z=-.12*eio((q-u)/.3))); c.plus(c.one('Padding'), lambda q: dict(px=.0, lid=.25*eio((q-u)/.2), head=10*eio((q-u)/.2))); card(c, "나가기 싫음", 1.45, 2.8, .2, '#2E6FB7', size=.19, rot=-4); card(c, "서운함", 2.45, 2.72, u, RED, size=.22, rot=5); c.pan = [(0, dict(f=-.4, u=.22)), (c.D, dict(f=-.25, u=.22))]
@mv('crime')
def _(c):
    t = c.at('범인'); B = [o for o in c.n('box') if abs(o.dimensions.z-2.6) < .05 or abs(o.location.y+.25) < .01 and o.location.x > 1]
    for i, b in enumerate(B): a = t-.3+.09*i; c.off(b, [(0, {'dz': 3}), (a-.1, {}), (a, {'dz': 0}, 'lin'), (a+.07, {'dz': .06}), (a+.13, {'dz': 0})]); c.hit(a, 't', .05)
    siren(c, e=260, hz=10) if 0 else c.fs.append(lambda q: None); c.hit(t+.3, 'B', .14); c.snd(t, 'A'); c.flash(t, (1, .15, .1), 420, (1.8, -2, 2.4), 2); c.flash(t+.45, (.2, .35, 1), 420, (.2, -2, 2.4), 2)
    c.plus(c.one('Owner'), lambda q: dict(es=.3*eio((q-t)/.1), x=.03*math.sin(q*60)*(q > t))); c.pan = [(0, dict(f=-.1)), (t, dict(f=0)), (c.D, dict(f=.6, r=.3, w=-3), 'out')]
@mv('article')
def _(c):
    e = c.near(0, 0, .55); c.off(e, [(0, {'dz': -2.4, 'da': -40}), (.45, {'dz': .1, 'da': 0}, 'out'), (.6, {'dz': 0})]); t = c.at('내향인'); w = c.n('text')[0]; G = [('돈 잘 버는 법', .42), ('말 잘하는 법', .72), ('잘 자는 법', 1.0), ('친구 만드는 법', 1.25)]; c.fs.append(lambda q: w.data.materials.__setitem__(0, mat('#9AA3B2') if q < t-.02 else mat(INK))); typed(c, w, [(0, '')]+[(b, a) for a, b in G if b < t-.15]+[(t, '내향인이'), (c.at('이름'), '내향인이\n이름 알리는 법')]); c.snd(.05, 'F'); c.hit(t, 'd', .07); rays(c, 0, 1.3, 1.7, t, '#4FC3FF', 14, 4.6, .6); wave(c, (0, -.3, 1.6), t, '#8FE3FF', 3, False, .6)
    hl = box((2.5, .02, .42), '#FFE27A', e, (-.35, -.098, .97), bev=.01, emit=.5); hl.scale.x = .001; c.fs.append(lambda q: (setattr(hl.scale, 'x', max(.001, eio((q-c.at('이름')-.1)/.35))))); c.plus(c.one('Hand'), lambda q: dict(b=10*math.sin(q*6)*pul(q, t, 9), x=-.1)); c.pan = [(0, dict(f=-.5)), (t, dict(f=0), 'out'), (c.D, dict(f=.5, w=2))]
@mv('dark_room')
def _(c):
    t = c.at('깜깜'); S = c.S; n, l, g = S['night'], S['lamp'], S['gl']; c.skip.add(S['wr']); w = S['wr']; a = S['pic']
    def f(q): on = q < t; n.hide_render = on; l.hide_render = not on; g.hide_render = on or math.sin(q*31) > .93; w.apply({**c.T[id(w)], 'px': .8*math.sin(q*9) if not on else 0, 'lid': 1 if (q % 1.7) < .09 else 0, 'z': 1.83+.01*math.sin(q*14)})
    c.fs.append(f); pop(c, a, .12); L = w.root; c.fs.append(lambda q: setattr(L, 'scale', (max(.001, .55*bk((q-.14)/.22)),)*3)); c.snd(t, 'c'); [c.snd(t+.25+.13*i, 'r') for i in range(int((c.D-t-.3)/.13))]; c.lit([(0, {'v': 1.2}), (t, {'v': 1.2}), (t+.03, {'v': .5}, 'cut')]); c.hits = [(t, .05)]; c.plus(c.one('Owner'), lambda q: dict(es=.25*eio((q-t)/.12)) if 1 else {}); c.pan = [(0, dict(f=-.1)), (t, dict(f=.2)), (c.D, dict(f=.45, r=.1, u=.05))]
@mv('owner_star')
def _(c):
    t, u = c.at('장롱'), c.at('저도'); o = c.one('Owner'); H = c.al('Hand'); c.force(o, lambda q: dict(star=1 if q > u else 0, px=(-1+2*eio((q-.3)/.5)) if q < u else 0, es=1+.35*bk((q-u)/.2)-.2*pul(q, t, u)))
    for h in H: c.plus(h, lambda q: dict(z=-1.1*(1-bk((q-u)/.25))+hop(q, (u+.35, u+.65), .2, .28)))
    wave(c, (1.4, 0, 1.9), u, YEL, 2.6, False); boom_(c, (1.4, -.1, 1.5), u, CONF, 30, 4, .08, 1.1, 5, 4, 1.6); c.hit(u, 'd', .1); c.snd(u, 'w'); c.flash(u, (1, .85, .5), 300); c.plus(c.one('Sock'), lambda q: dict(z=hop(q, (u+.05, u+.4), .2, .3))); c.pan = [(0, dict(f=.3)), (u, dict(f=.5)), (u+.2, dict(f=-.3), 'out'), (c.D, dict(f=.2, w=-3))]
# ───────── 넥타이와 로고
@mv('tie_boast')
def _(c):
    t, u = c.at('유명'), c.at('나를'); p = c.one('Tie'); c.key(p, [(0, {'la': 20, 'ra': 20, 'hroll': 0, 'lid': 0}), (.25, {'sq': .9}), (.5, {'sq': 1.1, 'la': 60, 'ra': 60, 'hroll': -8, 'lid': .25}, 'back'), (t, {'sq': 1, 'hroll': 6}), (t+.3, {'la': 120, 'ra': 20}, 'back'), (u-.15, {'sq': .88}), (u+.1, {'sq': 1.14, 'la': 30, 'ra': 30, 'laf': 60, 'raf': 60, 'z': 2.82}, 'out'), (u+.3, {'z': 2.72, 'sq': 1.02, 'la': 140, 'ra': 140, 'laf': 0, 'raf': 0}, 'back'), (c.D, {'hroll': -8})]); boom_(c, (-.1, -.3, 1.8), u+.1, GOLD, 24, 3.2, .07); c.hit(u+.1, 'd', .07); c.flash(u+.1, (1, .85, .4), 220); c.plus(c.one('Padding'), lambda q: dict(lid=.25*eio((q-u-.2)/.2))); c.pan = [(0, dict(f=-.1)), (u, dict(f=.1)), (c.D, dict(f=.45, w=3))]
@mv('tie_sad')
def _(c):
    t, u = c.at('딱'), c.at('여기'); p = c.one('Tie'); card(c, "면접 1회", .95, 2.2, t, '#E9EDF2', INK, .2, end=u); c.key(p, [(0, {'la': 100, 'ra': 100, 'sm': .8, 'lid': .2, 'bend': 0, 'hroll': -6, 'br': 12}), (t, {}), (t+.35, {'la': 40, 'ra': 40, 'sm': 0, 'hroll': 0, 'br': -8}), (u, {}), (u+.35, {'la': 4, 'ra': 4, 'sm': -.9, 'bend': -5, 'hroll': 12, 'lid': .5, 'pz': -1, 'sq': .94}, 'out'), (c.D, {'hroll': 15})]); puff(c, (-.1, -.2, 2.3), u+.1, 18, .9, '#A9A2B5', .2, up=.5); c.snd(u+.1, 'n'); c.lit([(0, {'v': 1.3}), (u, {}), (u+.3, {'v': .75})]); c.plus(c.one('Sock'), lambda q: dict(sm=-.7*eio((q-u)/.3), br=-6)); c.pan = [(0, dict(f=-.1)), (c.D, dict(f=.6, u=.05))]
@mv('tie_wipe')
def _(c):
    t, u = c.at('잡았'), c.at('손 닦'); p, h = c.one('Tie'), c.one('Hand'); W = [u+.18*i for i in range(6) if u+.18*i < c.D]; c.key(h, [(0, {'x': 2.6, 'curl': .1}), (t-.1, {}), (t+.08, {'x': .6, 'curl': .8}, 'out'), (u, {})]); c.plus(h, lambda q: dict(z=.16*math.sin((q-u)*17) if q > u else 0, x=-.12*math.sin((q-u)*11) if q > u else 0)); c.force(p, lambda q: dict(stain=1 if q > u+.1 else 0, es=1+.35*eio((q-t)/.1), br=-4-16*eio((q-u)/.2), sm=.5-1.4*eio((q-t)/.15))); c.plus(p, lambda q: dict(roll=7*math.sin((q-u)*17) if q > u else 6*wob(q, t, 30, 4), bend=5*math.sin((q-u)*17) if q > u else 0)); c.hit(t+.05, 't', .09); c.snd(t-.1, 'w'); [c.snd(w, 'r') for w in W]; boom_(c, (.1, -.5, 1.35), u+.1, ('#C22A12', '#E2553D'), 16, 2.2, .06, .7); c.plus(c.one('Sock'), lambda q: dict(z=hop(q, (t+.05,), .15, .3))); c.pan = [(0, dict(f=-.1)), (u, dict(f=.1)), (c.D, dict(f=.7, u=-.03, w=-3))]
@mv('red_idea')
def _(c):
    t, u = c.at('양념색'), c.at('로고죠'); o, h, p = c.one('Owner'), c.one('Hand'), c.one('Tie'); c.force(o, lambda q: dict(star=1 if q > t else 0, es=1.0+.3*bk((q-t)/.2)+.1*eio((q-u)/.1))); c.plus(h, lambda q: dict(x=.12*hop(q, (t-.2, t+.15), 1, .28)-.0, z=.7*eio((q-u+.15)/.2), b=40*eio((q-u+.15)/.2))); c.plus(p, lambda q: dict(z=hop(q, (u,), .14, .3)))
    e = empty(None, (1.4, -.75, 2.0)); [cyl(r, .05, k, e, (0, -.02*i, 0), (90, 0, 0), emit=.5) for i, (r, k) in enumerate(((.62, RED), (.5, '#FFFFFF')))]; text("로고!", .36, RED, e, (0, -.08, 0), emit=.5); pop(c, e, u, 'B', .3); c.plus(o, lambda q: dict(z=.0, x=.0)); rays(c, 1.4, .6, 2.0, u, '#FF6A4A', 16, 4.5, .9); boom_(c, (1.4, -.6, 1.9), u, ('#E2553D', '#FFFFFF', '#FFD24A'), 40, 4.4, .09, 1.1, 5, 4, 1.6); wave(c, (1.4, -.5, 2.0), u, '#FF8A6A', 2.6, False); c.hits = [(u, .14)]; c.flash(u, (1, .5, .35), 320); c.snd(t, 'd'); c.pan = [(0, dict(f=.2, r=-.3)), (t, dict(f=.5, r=-.2)), (u, dict(f=.3, r=0)), (u+.2, dict(f=-.15, u=.1), 'out'), (c.D, dict(f=.15, u=.1))]
@mv('logo3w')
def _(c):
    K = sorted(c.n('calendar'), key=lambda o: ((-2.1, -1.75, 2.0).index(min((-2.1, -1.75, 2.0), key=lambda v: abs(v-o.location.x))))); [pop(c, o, .15+.45*i) for i, o in enumerate(K)]; h = c.one('Hand'); c.noent.add(h); b = [o for o in c.tops if (o.location-Vector((.6, -.35, 1.5))).length < .01 or (o.location-Vector((.3, -.35, 1.83))).length < .01]; M = [(o, o.location.copy()) for o in b]; A = lambda t: (.33*math.cos(t*13)-.1, .33*math.sin(t*13))
    c.fs.append(lambda t: [setattr(o, 'location', l+Vector((A(t)[0], 0, A(t)[1]))) for o, l in M]); c.plus(h, lambda t: dict(x=A(t)[0], z=A(t)[1])); [c.snd(.1+.24*i, 'r') for i in range(int(c.D/.24))]; c.plus(c.one('Phone'), lambda t: dict(lid=.4*eio(t/1.2))); R0 = [o for o in c.n('cyl') if abs(o.location.x+.1) < .01]
    for o in [q for q in c.n('box') if abs(q.location.y-.17) < .01]: o.scale.z = .1; c.fs.append(lambda t, o=o, z=o.location.z: (setattr(o.scale, 'z', .1+.9*eio((t-.5)/1)), setattr(o.location, 'z', z+.12*(1-eio((t-.5)/1)))))
    c.pan = [(0, dict(f=-.1)), (c.D, dict(f=.3, w=-3))]
@mv('not_dry')
def _(c):
    u = c.at('로고가'); h, o, p = c.one('Hand'), c.one('Owner'), c.one('Phone'); c.plus(h, lambda t: dict(b=24*math.sin(t*12)*eio((t-.35)/.2), x=.18*math.sin(t*12), z=.05*math.sin(t*9))); [c.snd(.4+.5*i, 'w') for i in range(int(c.D/.5))]; c.plus(o, lambda t: dict(px=1.6*pul(t, .15, u-.1, .15), lid=.2*pul(t, .15, u, .1))); c.plus(p, lambda t: dict(turn=14*math.sin(t*3), lid=.3*pul(t, u, 9)))
    for i, q in enumerate([q for q in c.n('box') if abs(q.location.y+.02) < .005 and q.location.z < 1]): c.fs.append(lambda t, q=q, z=q.location.z, i=i: (setattr(q.scale, 'z', 1+1.1*eio((t-.4*i)/1.5)), setattr(q.location, 'z', z-.17*eio((t-.4*i)/1.5))))
@mv('cards')
def _(c):
    r = random.Random(3); K = c.n('bcard'); K = K[:-1]
    for i, o in enumerate(K): t = .05+1.2*(i/len(K))+r.uniform(0, .1); x = r.uniform(-.5, .5); c.off(o, [(0, {'dz': 3.2, 'dx': -o.location.x*.75+x, 'da': r.uniform(-300, 300), 'db': r.uniform(-200, 200)}), (max(0, t-.35), {}), (t, {'dz': 0, 'dx': 0, 'da': 0, 'db': 0}, 'lin'), (t+.08, {'dz': .06}), (t+.15, {'dz': 0})])
    for j, p in enumerate(c.P): c.plus(p, lambda t, j=j: dict(z=-.35*(1-eio(t/1.2))+hop(t, (.2+.1*j, .55+.1*j, .95+.1*j), .12, .28), roll=2.5*math.sin(t*17+j)))
    c.snd(0, 'F'); c.hit(.25, 'B', .1); c.hit(.8, 't', .08); c.hits += [(.3+.1*i, .04) for i in range(12)]; [c.snd(.2+.11*i, 'r') for i in range(11)]; boom_(c, (0, -.8, .8), .3, ('#FFF8E6', RED, '#FFF8E6'), 40, 5, .16, 1.0, 5, 3, 1.6); card(c, "1000장", 0, 2.72, c.at('천 장'), RED, size=.34, rot=-4, y=-1.0); c.pan = [(0, dict(f=.9, u=.5)), (.5, dict(f=.3, u=.25), 'out'), (c.D, dict(f=-.35, u=.1))]
@mv('card_read')
def _(c):
    b = c.n('bcard')[-1]; s = c.one('Sock'); t, u = c.at('10년'), c.at('제 이름'); c.off(b, [(0, {'dz': -1.3, 'db': -60, 'k': .5}), (.5, {'dz': .08, 'db': 0, 'k': 1}, 'back'), (t, {}), (u, {'dx': .1}), (u+.15, {'k': 1.18}, 'back'), (c.D, {'k': 1.12})]); c.force(s, lambda q: dict(px=-1+.9*abs(math.sin(q*3.2)) if q < u else (-1 if q < u+.5 else 0), es=1+.45*bk((q-u)/.15), lid=.35 if .5 < q < u else 0)); c.plus(s, lambda q: dict(z=hop(q, (u,), .3, .35))); c.snd(.1, 'w'); c.hit(u, 'd', .06); boom_(c, (-.6, -.5, 1.3), u, GOLD, 18, 2.6, .05)
@mv('brand')
def _(c):
    t, u = c.at('아니래요'), c.at('머릿속'); n = card(c, "로고", 1.95, 2.72, .2, RED, size=.26, end=t+.7); big(c, "✕", 1.95, 2.72, t, .01, s=None); x = empty(n, (0, -.12, 0)); [box((.9, .05, .1), '#FFFFFF', x, (0, 0, 0), (0, a, 0), emit=1) for a in (28, -28)]; pop(c, x, t, 't', d=.12)
    for i, (px, pz, r) in enumerate(((-1.0, 1.72, .05), (-.95, 1.9, .08), (-.9, 2.1, .11))): o = ball(r, '#FFFFFF', None, (px, -.5, pz), emit=.6); pop(c, o, u-.2+.08*i, None)
    e = empty(None, (-.55, -.45, 2.52)); [ball(r, '#FFFFFF', e, (x, .1, z), emit=.6) for x, z, r in ((-.45, 0, .26), (0, .06, .33), (.45, 0, .26))]; text("간신?", .27, RED, e, (0, -.28, .02), emit=.3); pop(c, e, u+.05, 'd', .3); c.plus(c.one('Sock'), lambda q: dict(pz=1.0*eio((q-u)/.2), px=.0, es=.2*eio((q-u)/.2))); c.plus(c.one('Owner'), lambda q: dict(pz=.4*eio((q-u)/.2), es=.25*eio((q-u)/.15))); c.pan = [(0, dict(f=-.35, u=.2)), (t, dict(f=-.2, u=.2)), (c.D, dict(f=.0, u=.22, r=-.1))]
@mv('ask_me')
def _(c): h, o, p = c.one('Hand'), c.one('Owner'), c.one('Phone'); t = c.at('저는'); c.plus(h, lambda q: dict(b=-22*hop(q, (t, t+.3), 1, .25), x=-.15*hop(q, (t, t+.3), 1, .25))); c.plus(o, lambda q: dict(z=hop(q, (t,), .1, .3), es=.15*math.sin(q*5)*eio((q-t)/.1), x=-.25*eio((q-t)/.3))); c.plus(p, lambda q: dict(turn=-34*eio((q-t-.25)/.25), bow=-4*eio((q-t-.25)/.25))); [(pop(c, x, t+.1*i), 0) for i, x in enumerate([E.heart(.3, -.3, 2.25, .8, -10), E.heart(1.5, -.3, 2.4, 1.0, 10)])]; c.pan = [(0, dict(f=0)), (c.D, dict(f=.5))]
@mv('putdown')
def _(c): t = .15; card(c, "바삭", .6, 1.2, t, YEL, INK, .24, rot=-6, s='c'); c.snd(t, 'r'); o = c.one('Owner'); c.force(o, lambda q: dict(es=1.2-.25*eio((q-.45)/.2), lid=.55*eio((q-.45)/.2), br=-10-10*eio((q-.45)/.2))); c.plus(o, lambda q: dict(z=-.15*eio((q-.5)/.4))); c.off(c.n('leg')[0], [(0, {'dz': .25}), (.5, {}), (.8, {'dz': -.15, 'db': 14})]); c.noent.add(c.one('Hand')); c.key(c.one('Hand'), [(0, {'z': 1.2}), (.5, {}), (.8, {'z': .8})]); c.plus(c.one('Phone'), lambda q: dict(z=hop(q, (t,), .1, .25))); c.hits = [(t, .05)]
def flock(c, cards, src, t0, t1, seed=5, sp=3.4):
    """명함이 손에서 날아가 팔랑거리며 떨어진다."""
    r = random.Random(seed)
    for i, o in enumerate(cards):
        t = t0+(t1-t0)*i/len(cards); v = Vector((r.uniform(.6, 6.2), r.uniform(-4.2, .4), r.uniform(-.6, 2.0)))*(sp/3.4); w = (r.uniform(-9, 9), r.uniform(-7, 7), r.uniform(-7, 7)); e0 = o.rotation_euler.copy(); s0 = o.scale.x
        def f(u, o=o, t=t, v=v, w=w, e0=e0, s0=s0, k=r.uniform(0, 6)):
            q = u-t; o.scale = (s0 if q > 0 else .001,)*3; q = max(0, q); d = (1-math.exp(-1.6*q))/1.6; p = Vector(src(max(t, 0))); o.location = p+Vector((v.x*d+.14*math.sin(u*7+k), v.y*d, v.z*d-.9*q*q)); o.rotation_euler = (e0.x+w[0]*q, e0.y+w[1]*q, e0.z+w[2]*q)
        c.fs.append(f)
@mv('throw')
def _(c):
    a, t = .15, c.at('뿌렸'); s = c.n('sleeve')[0]; c.off(s, [(0, {'dx': -2.0, 'db': 10}), (a, {}), (a+.25, {'dx': .1, 'db': -40}, 'out'), (t-.12, {'db': -52}), (t+.12, {'db': 14}, 'out'), (t+.45, {'db': -30}), (t+.65, {'db': 12}, 'out'), (c.D, {'db': 0})]); r = random.Random(9); K = c.n('bcard')+[E.bcard(None, (0, 0, -9), (r.randint(-50, 50), r.randint(-60, 60), 0), .62) for i in range(44)]; flock(c, K, lambda t: (-.5, -.35, 2.0), t, t+.6); c.snd(a, 'w'); c.snd(t, 'F'); c.snd(t+.5, 'w'); c.hit(t+.05, 'P', .1); wave(c, (-.5, -.4, 2.2), t, '#FFFFFF', 2.4, False); c.pan = [(0, dict(f=.9, r=-.7)), (t-.1, dict(f=.8, r=-.6)), (t+.3, dict(f=-.2, r=.1), 'out'), (c.D, dict(f=-.1, r=.35))]
@mv('pigeon1')
def _(c):
    p, t = c.one('Pigeon'), .75; x, z = c.T[id(p)]['x'], c.T[id(p)]['z']; c.key(p, [(0, {'x': x+3.2, 'z': z+1.3, 'y': -.6}), (t, {'x': x, 'z': z, 'y': -.35}, 'out'), (t+.1, {'sq': .85}), (t+.25, {'sq': 1}, 'back')]); c.plus(p, lambda q: dict(wing=(50+45*math.sin(q*38)) if q < t else 0, nod=0 if q < t else 26*hop(q, (1.15, 1.5), 1, .28))); c.off(c.n('sleeve')[0], [(0, {'db': 0}), (t+.3, {}), (t+.6, {'db': 6, 'dz': -.35, 'dx': -.35}, 'out')]); [c.snd(.05+.17*i, 'w') for i in range(4)]; c.hit(t, 't', .05); c.snd(1.2, 'p'); c.pan = [(0, dict(f=-.9, r=.5)), (t, dict(f=-.2, r=.1), 'out'), (c.D, dict(f=.3))]
@mv('returned')
def _(c):
    c.snd(0, 'F')
    for j, p in enumerate(c.al('Pigeon')): T = c.T[id(p)]; c.key(p, [(0, {'x': -3.4, 'z': 2.6}), (.08+.14*j, {}), (.6+.14*j, {'x': T['x'], 'z': T['z']}, 'out')]); c.plus(p, lambda q, j=j, T=T: dict(wing=40*math.sin(q*40+j)+(0 if T['wing'] or q > .6+.14*j else 50))); c.snd(.1+.14*j, 'w')
    r = random.Random(4); K = c.n('bcard')
    for i, o in enumerate(K): t = .15+.95*i/len(K); c.off(o, [(0, {'dz': 2.6, 'dx': -1.0-o.location.x*.4, 'da': r.uniform(-300, 300)}), (max(0, t-.3), {}), (t, {'dz': 0, 'dx': 0, 'da': 0}, 'lin')])
    c.hit(.35, 'B', .1); c.hits += [(.4+.12*i, .04) for i in range(8)]; [c.snd(.3+.13*i, 'r') for i in range(8)]; boom_(c, (-1.6, .2, 1.9), .2, ('#FFFFFF', '#8B95A8', '#D9DEE8'), 30, 3.4, .09, .8, 2.5, 2, 1.6); c.force(c.one('Owner'), lambda q: dict(star=0, es=1.15+.3*eio((q-.3)/.1), px=-.8+.4*math.sin(q*9))); c.expk = [(0, {'e': -.25})]; c.pan = [(0, dict(f=.8, r=-.4)), (.6, dict(f=-.2, r=.1), 'out'), (c.D, dict(f=-.4, r=.1))]
# ───────── 첫 글
@mv('noface')
def _(c): t, u = c.at('얼굴은'), c.at('글만'); t = .1; card(c, "얼굴 X", 1.5, 1.2, t, '#5A6478', size=.24, rot=-4, end=u-.05); card(c, "글 O", 1.55, 1.02, u, '#2FA45A', size=.3, rot=4, s='d'); c.plus(c.one('Owner'), lambda q: dict(es=.3*bk((q-u)/.2)-.1, z=-.12)); c.plus(c.one('Phone'), lambda q: dict(z=hop(q, (t, u), .12, .28)-.08, bow=6*hop(q, (u+.2, u+.45), 1, .22))); rip(c, 1.5, -.4, 1.2, u, '#7BE08A', 1.3); c.flash(u, (.6, 1, .7), 160); c.pan = [(0, dict(f=-.3, u=.14)), (c.D, dict(f=.0, u=.14))]
@mv('typing')
def _(c):
    t = c.at('바로'); a, b = [o for o in c.n('text')[:2]]; F1, F2 = '포기하지', '마세요!'; n = 7; d = (c.at('포기')+.15-t)/8; typed(c, a, [(0, '')]+[(t+d*i, F1[:i+1]) for i in range(4)]); typed(c, b, [(0, '')]+[(t+d*(4+i), F2[:i+1]) for i in range(4)]); H = c.al('Hand')
    for j, h in enumerate(H): c.plus(h, lambda q, j=j: dict(z=.13*max(0, math.sin(q*26+j*3.1))*(t-.2 < q < c.D-.5), x=.1*math.sin(q*7+j)*(t < q < c.D-.5)))
    u = t+d*7.3; c.hit(u, 'B', .1); c.flash(u, (1, .6, .5), 220); [boom_(c, (x, -.3, .9), u, CONF, 14, 3.2, .07, seed=4+i) for i, x in enumerate((-1.3, 1.5))]; [c.snd(.9*t+.1*i, 'r') for i in range(int((u-t)/.1)+1)]; c.off(c.n('laptop')[0], [(0, {}), (u, {}), (u+.08, {'k': 1.05}), (u+.25, {'k': 1}, 'back')]); c.pan = [(0, dict(f=-.2)), (t, dict(f=0)), (c.D, dict(f=.7, r=-.15))]
@mv('view0')
def _(c):
    x = [o for o in c.n('text') if '조회수' in o.data.body][0]; typed(c, x, [(0, '조회수  ?'), (.25, '조회수  ...'), (.6, '조회수  0')]); c.hit(.62, 't', .1); c.off(x, [(0, {}), (.6, {}), (.68, {'k': 1.35}), (.85, {'k': 1}, 'back')]); c.snd(.95, 'n')
    for j, p in enumerate(c.P): c.plus(p, lambda q, j=j: dict(z=-.1*eio((q-.75-.06*j)/.2), br=-16*eio((q-.7)/.2), sm=-.6*eio((q-.7)/.2), lid=.4*eio((q-.8)/.25)))
    c.lit([(0, {'v': 1.2}), (.65, {}), (.8, {'v': .7})]); c.pan = [(0, dict(f=.1)), (.6, dict(f=.3)), (c.D, dict(f=.8))]
@mv('view1')
def _(c):
    x = [o for o in c.n('text') if '조회수' in o.data.body][0]; typed(c, x, [(0, '조회수  0'), (.12, '조회수  1')]); c.off(x, [(0, {}), (.1, {}), (.2, {'k': 1.5}), (.45, {'k': 1.12}, 'back')]); c.hit(.15, 'd', .1); c.snd(.2, 'P')
    for j, p in enumerate(c.P): c.plus(p, lambda q, j=j: dict(z=hop(q, [.18+.05*j+.34*i for i in range(4)], .24, .32)))
    rays(c, .15, 1.1, 1.6, .15, '#FFC93A', 16, 4.6, .9); boom_(c, (-.9, -.9, 1.0), .15, CONF, 30, 4.4, .08, 1.2, 5, 2, 1.8); boom_(c, (1.1, -.9, 1.0), .35, CONF, 30, 4.4, .08, 1.2, 5, 3, 1.8); c.flash(.15, (1, .85, .5), 320); c.pan = [(0, dict(f=.6)), (.35, dict(f=-.1), 'back'), (c.D, dict(f=.1, w=3))]
@mv('its_me')
def _(c): p = c.one('Phone'); card(c, "저예요", .4, 2.62, .15, NEON, INK, .27, rot=-4, s='d'); c.plus(p, lambda q: dict(z=-.08-.05*eio((q-.3)/.2), turn=18*math.sin(q*5)*eio((q-.3)/.2), sq=-.05*eio((q-.4)/.2))); c.key(c.one('Tie'), [(0, {'la': 150, 'ra': 150, 'sm': 1, 'lid': 0, 'br': 8}), (.3, {}), (.6, {'la': 6, 'ra': 6, 'sm': -.8, 'lid': .5, 'bend': -5, 'br': -12, 'sq': .93}, 'out')]); c.plus(c.one('Owner'), lambda q: dict(lid=.25*eio((q-.4)/.2))); c.snd(.55, 'n'); c.pan = [(0, dict(u=.12)), (c.D, dict(f=.3, u=.12))]
@mv('anyone')
def _(c):
    t = c.at('아무나'); Z = [(-1.35, 2.5, -7), (-1.0, 2.05, 5), (1.9, 2.55, 6), (2.3, 1.3, -5), (1.2, 1.15, 4), (-1.5, 1.55, 3), (.9, 2.62, -4)]
    for i, (x, z, r) in enumerate(Z): card(c, "포기하지 마세요", x, z, t-.35+.13*i, ('#AEB6C4', '#C7CDD8')[i % 2], INK, .13, rot=r, y=-.55-.02*i, e=.3)
    c.plus(c.one('Owner'), lambda q: dict(px=.9*math.sin((q-t)*6)*(q > t), es=.15*eio((q-t)/.2))); big(c, "누구?", 1.3, 2.55, .5, .01, s=None); c.plus(c.one('Phone'), lambda q: dict(turn=16*math.sin(q*4)*pul(q, .3, t), z=-.06)); c.pan = [(0, dict(f=.3)), (t, dict(f=.1)), (c.D, dict(f=-.35, u=.08))]
@mv('listen')
def _(c):
    t = c.at('옆집'); K = c.n('bubblebox')
    for i, o in enumerate(K): pop(c, o, .25+.35*i, None)
    [c.snd(.2+.1*i, 'r') for i in range(int((c.D-.3)/.1)) if i % 5 < 4]
    for j, p in enumerate(c.al('Padding')+c.al('Tie')+c.al('Sock')): c.plus(p, lambda q, j=j: dict(x=.28*eio((q-t-.07*j)/.35), roll=(-5 if j < 2 else 5)*eio((q-t-.07*j)/.35)))
    c.off(K[0], [(0, {})]) if 0 else None; c.hits = [(.25+.1*i, .008) for i in range(18)]; c.pan = [(0, dict(f=-.3, r=-.2, u=.05)), (c.D, dict(f=.0, r=.4, u=.08))]
def clear_wall(c, t, d=.5):
    """장롱 벽이 투명해진다."""
    m = bpy.data.materials.new('wl'); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.2, .09, .16, 1); b.inputs['Roughness'].default_value = .6; L = []
    for i in range(12): o = box((.98, .06, 9), '#4A3247', None, (-5.4+.99*i, -.9, 2), bev=.02); o.data.materials[0] = m; L.append(o)
    def f(u): a = 1-eio((u-t)/d); b.inputs['Alpha'].default_value = a; [setattr(o, 'hide_render', a < .01) for o in L]
    c.fs.append(f)
@mv('town')
def _(c):
    t = .45; u = c.at('온 동네'); clear_wall(c, t, .55); O = c.al('Owner'); r = random.Random(2); od = sorted(range(15), key=lambda i: abs(i % 5-2)+abs(i//5-1)+r.random()*.5)
    for g, i, j in c.S['sg']: g.scale = (.001,)*3
    for n, i in enumerate(od): a = u-.15+.085*n; c.force(O[i], lambda q, a=a: dict(lid=1-eio((q-a)/.08), es=.01+1.1*bk((q-a)/.2), pz=.1, px=0)); c.snd(a, 'p')
    c.snd(t, 'F'); c.hit(u, 'd', .05); wave(c, (0, -.7, 1.7), t, NEON, 6, False, .9, .05); c.lit([(0, {'v': .6}), (u, {}), (u+1, {'v': 1.5})]); c.pan = [(0, dict(f=3.0)), (t, dict(f=2.8)), (u+1.0, dict(f=.3), 'io'), (c.D, dict(f=0, w=2))]
@mv('same')
def _(c):
    t, u = c.at('똑같은'), c.at('포기'); S = c.S['sg']
    for g, i, j in S: a = t-.1+.07*(i+2*j); c.off(g, [(0, {'k': 0}), (a, {}), (a+.2, {'k': 1}, 'back'), (u, {}), (u+.1, {'k': 1.22}), (u+.3, {'k': 1}, 'back')]); c.snd(a, 'p')
    for k, o in enumerate(c.al('Owner')): c.force(o, lambda q, k=k: dict(pz=-.8 if q < u else .1, px=.7*math.sin(q*8+k*.2) if q < u else 0)); c.plus(o, lambda q: dict(z=hop(q, (u,), .08, .3)))
    [c.snd(.1+.1*i, 'r') for i in range(int((u-.1)/.1))]; c.hit(u, 'B', .12); c.flash(u, (.8, .9, 1), 500, (0, -3, 3)); c.pan = [(0, dict(f=1.0, r=-1.3)), (u-.1, dict(f=.8, r=.6)), (u+.15, dict(f=-.9, r=.3, u=.1), 'out'), (c.D, dict(f=-1.1, r=.3, u=.1))]
@mv('nothing')
def _(c): t = c.at('그런 게'); h, o, p = c.one('Hand'), c.one('Owner'), c.one('Phone'); pop(c, E.bubblebox("혼자만 오래 한 고민?", .1, -.5, 2.62, .17, NEON), .4, 'd'); c.plus(h, lambda q: dict(b=26*math.sin(q*13)*pul(q, t, 9), z=-.9*(1-eio((q-t+.3)/.25)))); c.force(o, lambda q: dict(px=-.9 if q < t-.6 else .9*math.cos((q-t+.6)*3.5) if q < t else .9, lid=.1+.3*eio((q-t)/.2))); c.plus(p, lambda q: dict(roll=8*eio((q-.3)/.3)-16*eio((q-t-.3)/.3), x=.12*eio((q-t-.3)/.3))); c.pan = [(0, dict(f=-.15, u=.1)), (c.D, dict(f=.2, u=.1))]
# ───────── 문자
def cursor(c):
    k = c.S['cur']; x = c.S['typed']
    def f(t): w = len(x.data.body.strip()); k.location.x = -1.04+.43*sum(.45 if q in '!~.' else 1 for q in x.data.body.strip()); k.hide_render = t*2.2 % 1 > .6
    c.late = lambda: c.fs.append(f)
def buzz(c, ts):
    L = c.S['msg']; l0 = L.location.copy(); c.fs.append(lambda t: setattr(L, 'location', l0+Vector((.03*math.sin(t*80)*sum(1 for a in ts if a <= t < a+.3), 0, hop(t, ts, .06, .3)))))
@mv('msg_in')
def _(c): cursor(c); pop(c, c.S['other'], .12, 'd', .3); c.snd(.4, 'd'); buzz(c, (.1,)); c.flash(.1, (.7, .85, 1), 260, (0, -2.4, 2)); wave(c, (0, -.3, 2.0), .12, '#FFFFFF', 2.4, False); c.pan = [(0, dict(f=-.5)), (.5, dict(f=.1), 'out'), (c.D*.6, dict(f=.3)), (c.D, dict(f=.3, u=-.04))]
def punch(c, seq, t, k=1.5, s='c', g=.06):
    x = c.S['typed']; cursor(c); typed(c, x, seq); c.off(x, [(0, {}), (t, {'k': 1}), (t+.07, {'k': k}), (t+.28, {'k': 1}, 'back')]); c.hit(t, s, g); c.fs.append(lambda q: None)
@mv('msg_ne')
def _(c): punch(c, [(0, ''), (.18, '네')], .18); c.pan = [(0, dict(f=.15, u=-.05)), (c.D, dict(f=.35, u=-.08))]
@mv('msg_nep')
def _(c): punch(c, [(0, '네'), (.12, ''), (.4, '넵')], .4, 1.6); c.pan = [(0, dict(f=.35, u=-.08)), (c.D, dict(f=.55, u=-.1))]
@mv('msg_bang')
def _(c): punch(c, [(0, '넵'), (.25, '넵!')], .25, 1.9, 'B', .14); boom_(c, (-.5, -.6, 1.1), .25, GOLD, 24, 3, .06); c.flash(.25, (1, .8, .5), 260, (0, -2.4, 2)); c.pan = [(0, dict(f=.55, u=-.1)), (.35, dict(f=.9, u=-.12, w=4), 'out'), (c.D, dict(f=.8, u=-.12, w=3))]
@mv('c_gone')
def _(c):
    x = c.S['typed']; cursor(c); typed(c, x, [(0, '넵!'), (.3, '넵'), (.55, '')]); c.pan = [(0, dict(f=.8, u=-.12)), (.6, dict(f=.4, u=-.06)), (c.D, dict(f=-.1))]; c.snd(.9, 'n'); c.lit([(0, {'v': 1.2}), (.6, {}), (.9, {'v': .75})])
    for p in c.P: c.delay[p] = .6
@mv('hour')
def _(c):
    K = [o for o in c.n('box') if abs(o.location.y-.44) < .01]; C0 = Vector((2.55, .44, 2.15)); R0 = [(o, o.location-C0, o.rotation_euler.y) for o in K]
    def f(t):
        for i, (o, l, e) in enumerate(R0): a = (eio(t/(c.D*.8))*2*math.pi*(1 if i else 12)) if 1 else 0; o.rotation_euler.y = e+a; o.location = C0+Vector((l.x*math.cos(a)+l.z*math.sin(a), 0, l.z*math.cos(a)-l.x*math.sin(a)))
    c.fs.append(f); [c.snd(.1+.22*i, 'c') for i in range(int(c.D*.8/.22))]; c.snd(.5, 'n'); c.snd(1.5, 'n')
    for j, p in enumerate(c.P[:3]): c.plus(p, lambda t, j=j: dict(sq=.05*math.sin(t*4+j), roll=4*math.sin(t*2+j)))
    u = c.at('치킨도'); card(c, "1시간째", 2.0, 2.78, .15, RED, size=.01, s=None); c.pan = [(0, dict(f=-.1, u=.08)), (u-.1, dict(f=.2, r=.25, u=.08)), (c.D, dict(f=.9, r=.95, u=.05))]; b = c.one('Chicken'); [pop(c, E.bubblebox(w, x, -.5, z, .16, '#BFE3FF'), u+.1+.12*i) for i, (w, x, z) in enumerate((("식음", 2.45, 1.02),))]; c.expk = [(0, {'e': .15})]
@mv('ne_ai')
def _(c):
    t = c.D-.62; o, p = c.one('Owner'), c.one('Phone'); b = E.bubblebox("네.", 1.55, -.6, 1.12, .27, NEON); pop(c, b, t, None, .18); c.hit(t, 'B', .09); c.plus(p, lambda q: dict(roll=7*pul(q, .3, 1.3)-4*pul(q, 1.5, t))); c.plus(o, lambda q: dict(px=.9*pul(q, .9, 1.9, .2), es=.2*eio((q-t-.1)/.08), br=14*eio((q-t-.15)/.1))); c.force(o, lambda q: dict(pz=-.8 if .9 < q < t-.3 else 0)); c.snd(.3, 'd'); [c.snd(1.0+.14*i, 'r') for i in range(6)]; c.still = False; c.lit([(0, {'v': 1}), (t-.5, {}), (t, {'v': .7})]); c.pan = [(0, dict(f=-.35, u=.1)), (t-.1, dict(f=0, u=.1)), (t+.1, dict(f=.0, u=.12), 'out'), (c.D, dict(f=.1, u=.12))]
@mv('ne_mad')
def _(c):
    o, h, p = c.one('Owner'), c.one('Hand'), c.one('Phone')
    if not c.again: T = [c.at('봐요'), c.at('지금'), c.at('그 네'), c.at('화났'), c.at('안 났')]; b = E.bubblebox("네.", .02, -.5, 1.4, .34, NEON); c.off(b, [(0, {}), (c.D, {'db': 4})])
    else:
        t = c.at('마침표'); T = [.1, t, t+.4, t+.8]; b = E.bubblebox("네", -.12, -.5, 1.42, .36, NEON, w=.8); d = ball(.11, RED, b, (.32, -.14, -.1), emit=.8); c.off(d, [(0, {}), (t, {}), (t+.15, {'k': 2.2, 'dx': .2, 'dy': -.2}, 'back'), (c.D, {'k': 2.6})]); c.hit(t, 'B', .1); rip(c, .35, -.6, 1.35, t, '#FF6A5A', 1.5)
    c.plus(h, lambda q: dict(x=-.3*hop(q, T, 1, .26), b=-10*hop(q, T, 1, .26))); c.plus(o, lambda q: dict(z=hop(q, T, .1, .25), x=.018*math.sin(q*50), br=5*hop(q, T, 1, .25))); c.plus(p, lambda q: dict(x=-.2*eio((q-T[1])/.2), turn=-10*hop(q, T, 1, .3), lid=.35*hop(q, T, 1, .26))); [c.hit(t, 't', .05) for t in T]; c.pan = [(0, dict(f=-.15, u=.12)), (c.D, dict(f=.4, u=.1, w=-4))]
@mv('wave_mad')
def _(c):
    w = [o for o in c.n('text') if o.data.body == '~'][0]; t = c.at('물결'); L = w.location.copy(); M = []
    for i in range(3): o = text('~', .6, NEON, None, (0, -.3, -9), emit=1.5, ext=.02); M.append(o)
    def f(q):
        for i, o in enumerate([w]+M): u = q-t-.13*i; o.scale = (max(.001, bk(u/.25))*(1.15 if i == 0 else 1),)*3; o.location = (1.85-1.05*i, -.35, 2.05+.1*math.sin(q*8-i*1.1)) if i else (1.85, -.35, 2.05+.1*math.sin(q*8)); o.rotation_euler.y = R(14*math.sin(q*6-i))
    c.fs.append(f); c.hit(t, 'd', .07); c.snd(t, 'w'); wave(c, (.6, -.2, 2.3), t, NEON, 3, False); c.flash(t)
    for j, h in enumerate(c.al('Hand')): c.plus(h, lambda q, j=j: dict(z=hop(q, (.3, t, t+.35, t+.7), .14, .3)-.25, b=8*math.sin(q*20)))
    c.plus(c.one('Owner'), lambda q: dict(z=-.3+hop(q, (.3, t), .1, .3), x=.015*math.sin(q*55))); c.plus(c.one('Phone'), lambda q: dict(lid=.25*eio((q-t)/.1), x=-.1)); c.pan = [(0, dict(f=0, u=.05)), (c.D, dict(f=.15, u=.1, w=4))]
@mv('replying')
def _(c):
    a, b, u = c.at('별로로'), c.at('실제로는'), c.at('더 좋아'); S = c.S; B = [(S['bar0'], a-.5, 1), (S['bar1'], b+.1, .34), ]; o = c.one('Owner')
    def f(q): [setattr(S[b_].scale, 'x', 1 if q > t_ else .001) for b_, t_ in (('bar0', a-.4), ('bar1', b+.1))]; S['bar0'].scale.z = max(.01, .9*bk((q-a+.4)/.35)+.1*math.sin(q*5)*.3*(q > a)); S['bar1'].scale.z = max(.01, .34*bk((q-b-.1)/.3)+.66*bk((q-u)/.35)*(q > u)); S['bar1'].scale.y = 1+.05*wob(q, u, 30, 5)
    c.fs.append(f); pop(c, S['lb0'], a-.6); pop(c, S['lb1'], b, 'd'); pop(c, E.bubblebox("나 별로였겠지...", .05, -.5, 2.35, .18, '#AEB6C4'), a-.2, 'p', end=b); H = [E.heart(1.15+.34*math.sin(i*2.4), -.5, 2.2+.1*(i % 3), .55+.1*(i % 3), 12*(-1)**i) for i in range(6)]
    for i, h in enumerate(H): pop(c, h, u+.1+.1*i, 'p' if i % 2 else None)
    for i, (x, w, z0) in enumerate(((.05, "안녕하세요", .3), (1.2, "네, 반가워요", 1.0))):
        p = E.Owner(x=x, y=-.1, z=1.55, s=.72, px=1-2*i, es=1.05); c.T[id(p)] = dict(p.p); c.force(p, lambda q, i=i: dict(s=max(.001, .72*(bk((q-.1-.15*i)/.25)-eio((q-a+.75)/.2))), px=1-2*i, star=i)); c.plus(p, lambda q, z0=z0: dict(z=hop(q, (z0, z0+.9), .1, .3))); pop(c, E.bubblebox(w, x, -.4, 2.2, .17, '#FFFFFF' if i else YEL), z0, 'p', end=a-.7)
    c.hit(u, 'd', .07); boom_(c, (1.15, -.4, 2.2), u, ('#FF6B7A', '#FFD24A', '#FFFFFF'), 26, 3.2, .07, 1, 5, 3, 1.6); c.flash(u, (1, .6, .6), 220); c.force(o, lambda q: dict(br=-16 if q < u else -4, lid=.35*pul(q, a-.2, b), es=1.05+.3*bk((q-u)/.2)*(q > u), star=1 if q > u else 0, px=-1, pz=-.6+.9*eio((q-u)/.3))); c.plus(c.one('Phone'), lambda q: dict(z=hop(q, (.3, b, u), .12, .3), roll=5*math.sin(q*2))); c.pan = [(0, dict(f=.1, r=-.3, u=.1)), (a, dict(f=.5, r=-.15, u=.1)), (b, dict(f=.3, r=.1, u=.12)), (u, dict(f=.1, r=.2, u=.12)), (c.D, dict(f=.5, r=.25, u=.16))]
# ───────── 등판 칠판 강의
def chalk(c, o, t0, t1, hand=None, stick=None):
    """분필로 왼쪽부터 쓰기. 손이 글자 끝을 따라간다."""
    w = o.data.body; n = len(w); typed(c, o, [(0, '')]+[(t0+(t1-t0)*i/n, w[:i+1]) for i in range(n)]); o.data.align_x = 'LEFT'; o.location.x -= n*o.data.size*.36; x0 = o.location.x; c.S.setdefault('wr', []).append((t0, t1, x0, n*o.data.size*.72, o.location.z)); [c.snd(t0+.09*i, 'r') for i in range(int((t1-t0)/.09)+1)]
def writer(c, h, st=None):
    W = c.S['wr']; T = c.T[id(h)]; off_ = None
    def g(t):
        x, z, on = T['x'], T['z'], 0
        for a, b, x0, w, zz in W:
            if a-.12 <= t < b+.05: u = min(1, max(0, (t-a)/(b-a))); x, z, on = x0+w*u+.28, zz-.72+.07*math.sin(t*34), 1
            elif t >= b+.05: x, z = T['x'], T['z']
        return x, z, on
    c.force(h, lambda t: dict(x=g(t)[0], z=g(t)[1], b=-22 if g(t)[2] else T['b']))
    if st:
        L = st.location.copy(); c.fs.append(lambda t: setattr(st, 'location', Vector((g(t)[0]-.22, -.8, g(t)[1]+.5))))
@mv('board1')
def _(c):
    p, h = c.one('Padding'), c.one('Hand'); x = [o for o in c.n('text') if '벽' in o.data.body][0]; st = [o for o in c.n('cyl') if abs(o.location.x-.72) < .01][0]; a, b = c.at('네, 마'), c.at('벽이'); c.key(p, [(0, {'turn': 0, 'lo': 10, 'ro': 10}), (.1, {'sq': .9}), (.5, {'turn': 190, 'sq': 1.05, 'lo': 40, 'ro': 40}, 'out'), (.7, {'turn': 180, 'sq': 1, 'lo': 34, 'ro': 34})]); c.snd(.1, 'w'); c.hit(.5, 't', .06); c.noent.add(h); chalk(c, x, max(.7, a), b+.1); writer(c, h, st)
    r = random.Random(4); t = b+.12      # 진짜 벽돌 벽이 쌓여 떨어진다
    for j in range(5):
        for i in range(3): o = box((.44, .3, .24), ('#C9573A', '#B5482E', '#D66B49')[(i+j) % 3], None, (1.28+.46*i+(.2 if j % 2 else 0), -.75, .72+.25*j), bev=.03); k = t-.25+.04*(j*3+i); c.off(o, [(0, {'dz': 3.5}), (k-.16, {}), (k, {'dz': 0}, 'lin'), (k+.06, {'dz': .05}), (k+.12, {'dz': 0})])
    c.hit(t, 'B', .18); c.snd(t+.2, 't'); puff(c, (1.7, -.9, .6), t+.1, 22, 1.5, '#F4EBDA', .24, up=.8); c.plus(c.one('Sock'), lambda q: dict(z=hop(q, (t,), .25, .35))); c.plus(c.one('Tie'), lambda q: dict(z=hop(q, (t,), .12, .3))); c.pan = [(0, dict(f=-.2)), (a, dict(f=.3)), (t-.1, dict(f=.3, r=.1)), (t+.15, dict(f=-.15, r=.2), 'out'), (c.D, dict(f=0, r=.25))]
@mv('board2')
def _(c):
    h = c.one('Hand'); X = [[o for o in c.n('text') if w in o.data.body][0] for w in ('군대', '끝')]; a, b = .05, c.at('네네'); chalk(c, X[0], a+.05, a+.55); chalk(c, X[1], b, b+.55); c.noent.add(h); writer(c, h); c.noent.add(c.one('Padding')); t = c.at('군대'); q = c.one('Tie'); c.key(q, [(0, {'la': 12, 'ra': 12}), (t-.05, {'sq': .94}), (t+.12, {'sq': 1.06, 'ra': 150, 'raf': 30, 'hroll': 0}, 'back'), (b, {}), (b+.3, {'ra': 12, 'raf': 0})]); c.hit(t+.1, 't', .07); u = c.at('끝난'); s = c.one('Sock'); c.plus(s, lambda q: dict(turn=-70*eio((q-u)/.3), lid=.3*eio((q-u)/.3))); c.hit(u, 't', .05); c.key(c.one('Padding'), [(0, {}), (t, {'sq': 1}), (t+.1, {'sq': 1.05}), (t+.3, {'sq': 1})]); c.pan = [(0, dict(f=.1)), (c.D, dict(f=.5, u=.05))]
@mv('board3')
def _(c):
    t, u, v = .12, c.at('위험'), c.at('나만'); x = [o for o in c.n('text') if o.data.body == '넹'][0]; R_ = [o for o in c.n('cyl') if abs(o.location.x+.5) < .01 and abs(o.location.z-1.6) < .01]; c.off(x, [(0, {'k': 2.6, 'dy': -1.2}), (t, {'k': 1, 'dy': 0}, 'lin'), (t+.08, {'k': 1.2}), (t+.25, {'k': 1}, 'back'), (u, {}), (u+.1, {'k': 1.15}), (c.D, {'k': 1.1})]); [c.off(o, [(0, {'k': 0}), (u-.3, {}), (u-.05, {'k': 1}, 'back')]) for o in R_]; c.hit(t, 'B', .14); c.hit(u-.1, 'r', .04); c.snd(u, 'A'); siren(c, e=380, hz=11); boom_(c, (-.5, -.6, 1.6), t, GOLD, 26, 3.6, .07)
    H = [E.heart(.28+.02*k, -.95, 2.15, 1.1, 0) for k in range(1)]; h = H[0]; c.off(h, [(0, {'k': 0}), (v, {}), (v+.2, {'k': 1}, 'back'), (c.at('뜻'), {}), (c.at('뜻')+.1, {'k': 1.2}), (c.at('뜻')+.12, {'k': 0})]); boom_(c, (.28, -.95, 2.35), c.at('뜻')+.1, ('#FF4D5E', '#C22A3A'), 20, 2.6, .09, .8); c.hit(c.at('뜻')+.1, 'P', .07); c.plus(c.one('Hand'), lambda q: dict(b=16*hop(q, (t, u, u+.35, v), 1, .28), x=-.2*hop(q, (t, u, u+.35, v), 1, .28))); c.plus(c.one('Owner'), lambda q: dict(z=hop(q, (t, u), .12, .3), es=.15*eio((q-u)/.1))); c.pan = [(0, dict(f=.6)), (t+.1, dict(f=.2), 'out'), (u, dict(f=.3)), (u+.2, dict(f=.0, u=.1, w=-5), 'out'), (c.D, dict(f=.3, u=.1, w=4))]
@mv('gasp')
def _(c):
    for j, p in enumerate(c.P): T = c.T[id(p)]; c.key(p, [(0, {'mo': 0, 'es': 1, 'la': 12, 'ra': 12, 'lf': 0, 'rf': 0, 'lb': 0, 'rb': 0} if type(p).__name__ != 'Sock' else {'mo': 0, 'es': 1}), (.12, {'sq': .84}), (.3, {**T, 'sq': 1.15, 'z': T['z']+.3}, 'out'), (.5, {'z': T['z'], 'sq': .9}), (.65, {'sq': 1}, 'back')], shake=[(.7, c.D)])
    c.hit(.28, 'B', .14); c.hit(.5, 't', .08); c.flash(.2, (.9, .95, 1), 1500, (-.3, -3, 3), 6); c.expk = [(0, {}), (.18, {}), (.2, {'e': 1.0}, 'cut'), (.5, {'e': 0})]; wave(c, (-.2, .3, .05), .5, '#FFFFFF', 3.4); c.pan = [(0, dict(f=-.3)), (.15, dict(f=-.35)), (.35, dict(f=.05, w=-4, u=.06), 'back'), (c.D, dict(f=.15, w=-5, u=.06))]
@mv('sock_tell')
def _(c):
    t = c.at('네, 였'); s = c.one('Sock'); c.expk = [(0, {'e': .25})]; c.lit([(0, {'v': 1.5}), (.5, {'v': 1.15})]); b = E.bubblebox("네", 2.0, -.35, 1.95, .34, '#E9EDF2', w=.75); d = ball(.06, INK, b, (.24, -.1, -.1)); pop(c, b, t-.05, 'p'); c.off(d, [(0, {'k': 0}), (t+.3, {'k': 1}, 'cut')]); c.hit(t+.3, 't', .05); tr = ball(.06, NEON, None, (1.12, -.42, 1.0), emit=.6); tr.scale.z = 1.3; c.off(tr, [(0, {'k': 0}), (t-.5, {'k': 0}), (t-.35, {'k': 1}), (t+.25, {'dz': -.42}), (t+.3, {'k': 0})]); c.plus(s, lambda q: dict(z=0, sq=-.1*eio((q-.8)/.5), pz=1.3*pul(q, .5, 1.1), lid=-.25*pul(q, .5, 1.1)+.15*eio((q-t)/.2), roll=-3*eio((q-1)/.5))); c.plus(c.one('Tie'), lambda q: dict(head=10*eio((q-.5)/.3), hroll=8*eio((q-.5)/.3))); c.pan = [(0, dict(f=-.3, r=-.1, u=.05)), (c.D, dict(f=.45, r=.25, u=.03))]
@mv('pad_period')
def _(c): p = c.one('Padding'); c.plus(p, lambda q: dict(roll=-10*bk((q-.08)/.25), x=.15*bk((q-.08)/.25), es=.15)); d = ball(.14, INK, None, (.95, -.9, 2.5)); w = E.bubblebox("마침표", .0, -.7, 2.72, .2, '#FFFFFF') if 0 else None; c.off(d, [(0, {'k': 0})]); big(c, ".", .95, 2.3, .25, 1.5, YEL, s='P', y=-.9); big(c, "?", 1.3, 2.3, .4, .7, YEL, y=-.9); c.hits = [(.28, .05)]; c.pan = [(0, dict(f=-.2, u=.1)), (c.D, dict(f=0, u=.1))]
@mv('sock_yes')
def _(c): s = c.one('Sock'); c.plus(s, lambda q: dict(bow=14*hop(q, (.12,), 1, .4), z=-.03*hop(q, (.12,), 1, .4))); o = [b for b in c.n('box') if abs(b.location.x-.95) < .01][0]; o.data.materials[0] = mat(INK); o2 = ball(.13, '#FFE27A', None, (.95, -.3, .64), emit=.5); o.hide_render = True; c.off(o2, [(0, {'dz': 1.8}), (.3, {'dz': 0}, 'lin'), (.42, {'dz': .22}, 'out'), (.54, {'dz': 0}, 'lin'), (c.D, {'dx': .35})]); c.expk = [(0, {'e': .45})]; c.hit(.3, 't', .07); c.snd(.54, 't'); c.pan = [(0, dict(f=-.2)), (c.D, dict(f=.1))]
@mv('half_hour')
def _(c):
    t = c.at('AI님'); W = ("넵", "네~", "넹", "ㅋㅋ", "네네", "넵!", "네?"); Z = []
    for i, w in enumerate(W):
        a = .1+(t-.3)*i/len(W); o = text(w, .3, (YEL, '#FFFFFF', '#FF9DB0', NEON)[i % 4], None, (0, -.5, -9), emit=.8)
        def f(q, o=o, a=a, i=i): u = (q-a)/1.3; o.scale = (max(.001, math.sin(math.pi*min(1, max(0, u)))**.5),)*3 if 0 < u < 1 else (.001,)*3; u = min(1, max(0, u)); o.location = (1.3-1.4*u, -.55, 2.2+.25*math.sin(math.pi*u)-.45*u+.1*math.sin(i*2)); o.rotation_euler.y = R(30*math.sin(i+q*5))
        c.fs.append(f); c.snd(a, 'p')
    p, o = c.one('Phone'), c.one('Owner'); c.plus(o, lambda q: dict(z=.05*abs(math.sin(q*13))*(q < t), br=10*math.sin(q*9)*(q < t))); c.plus(p, lambda q: dict(x=-.03*abs(math.sin(q*13))*(q < t), lid=.25*pul(q, .3, t), z=hop(q, (t+.05,), .15, .3)-.05, s=.08*eio((q-t)/.2))); c.plus(c.one('Hand'), lambda q: dict(b=18*math.sin(q*11)*(q < t))); c.snd(t, 'd'); c.flash(t); c.pan = [(0, dict(f=0, u=.08)), (t, dict(f=.15, u=.08)), (c.D, dict(f=.5, r=-.3, u=.08))]
@mv('writeit')
def _(c): p = c.one('Phone'); t = c.at('그거'); c.plus(p, lambda q: dict(s=.1*bk((q-t)/.25)-.08, z=-.05)); rays(c, .1, 1.1, 1.5, t, NEON, 14, 4.2, .5); pop(c, E.bubblebox("그거", 1.65, -.6, 1.15, .24, YEL), t, 'd'); c.flash(t); c.hits = [(t, .05)]; c.plus(c.one('Owner'), lambda q: dict(es=.25*eio((q-t)/.1), z=-.1)); c.pan = [(0, dict(f=-.35, u=.08)), (c.D, dict(f=-.15, u=.1))]
@mv('whosee')
def _(c): h, o = c.one('Hand'), c.one('Owner'); c.plus(h, lambda q: dict(b=20*math.sin(q*9), z=.1*abs(math.sin(q*9)))); c.plus(o, lambda q: dict(z=-.1*eio((q-.3)/.3), px=1.2*eio((q-.5)/.3))); c.plus(c.one('Phone'), lambda q: dict(turn=-24*eio((q-.7)/.2)))
@mv('audience')
def _(c):
    c.still = True
    for j, p in enumerate(c.P):
        t = .12+.1*j; T = c.T[id(p)]; c.key(p, [(0, {'px': -1, 'pz': -.5, 'lid': .2, **({'head': -40} if 'head' in T else {'turn': 40})}), (t, {}), (t+.25, {'px': 0, 'pz': 0, 'lid': 0, **({'head': 0} if 'head' in T else {'turn': 0})}, 'back')]); c.force(p, lambda q: dict(lid=1) if 1.25 < q < 1.36 or 1.5 < q < 1.6 else {}); c.snd(t+.1, 'p')
    for i, o in enumerate(c.n('ball')[-3:]): c.off(o, [(0, {'k': 0, 'dz': .15}), (.7+.15*i, {}), (.9+.15*i, {'k': 1}), (c.D, {'dz': -.3})])
    c.pan = [(0, dict(f=-.2)), (.6, dict(f=0)), (c.D, dict(f=1.0, u=.05))]
# ───────── 올리기
@mv('btn_shake')
def _(c):
    h = c.one('Hand'); A, B_ = [o for o in c.n('text') if o.data.body in ('네와 넵 사이에서', '한 시간째인 사람에게')]; t = c.at('한 시간째')+.5; w = A.data.body; v = B_.data.body; a = .2; d = (t-a)/(len(w)+len(v)); typed(c, A, [(0, '')]+[(a+d*i, w[:i+1]) for i in range(len(w))]); typed(c, B_, [(0, '')]+[(a+d*(len(w)+i), v[:i+1]) for i in range(len(v))]); T = c.T[id(h)]; c.key(h, [(0, {'x': T['x']+1.4, 'z': T['z']-.5}), (t, {}), (t+.45, {'x': T['x']+.05, 'z': T['z']}, 'out'), (c.D, {'x': T['x']-.02})]); c.plus(h, lambda q: dict(x=.035*math.sin(q*47), z=.03*math.sin(q*39))); c.snd(t+.3, 't'); c.snd(t+.8, 't'); c.pan = [(0, dict(f=-.1)), (t, dict(f=.1)), (c.D, dict(f=.45, r=.15, u=-.06))]
@mv('onlyme')
def _(c):
    t = c.at('다들'); O = c.al('Owner'); me = max(O, key=lambda o: o.p['s']); X = [o for o in O if o is not me]; r = random.Random(6); X += [E.Owner(x=x, y=1.1, z=z, s=r.uniform(.3, .46), px=(1 if x < .9 else -1), pz=(.5 if z < 1.5 else -.3)) for x, z in ((-1.3, 2.75), (-.2, 2.7), (.5, 2.75), (1.3, 2.85), (-.9, 1.2), (.35, 1.15), (1.6, 1.3), (2.8, 1.5), (-1.7, 2.1), (-.35, 1.5))]
    for p in X: c.T[id(p)] = dict(p.p)
    for i, p in enumerate(X): a = t-.15+.06*i; s0 = p.p['s']; c.force(p, lambda q, a=a, s0=s0: dict(lid=0, s=max(.001, s0*1.15*bk((q-a)/.2)))); c.snd(a, 'p')
    c.fl.append((t, (1, .95, .8), 260, (.9, -1.6, 3.2), .3)); c.hit(t+.6, 't', .05); c.plus(me, lambda q: dict(es=-.25*eio((q-t-.3)/.3), px=1.2*math.sin(q*9)*(q > t), z=-.1*eio((q-t-.3)/.3), x=.012*math.sin(q*55)*(q > t))); c.lit([(0, {'v': 1}), (t, {}), (t+.2, {'v': .6})]); c.pan = [(0, dict(f=.6)), (t, dict(f=.5)), (c.D, dict(f=-.5, w=4), 'out')]
@mv('tshirt')
def _(c):
    a0 = c.at('민망'); c.snd(.1, 'w'); c.snd(a0, 'w'); c.snd(a0+.4, 'd'); a, b, u = c.at('입혔'), c.at('다 봤'), c.at('실제론'); e = c.S['shirt']; c.off(e, [(0, {'dz': 2.2, 'dc': 180}), (.1, {}), (.4, {'dz': -.05}, 'out'), (.55, {'dz': 0}), (a0, {'db': 2}), (a0+.45, {'dc': 0}, 'back'), (a, {}), (a+.15, {'k': 1.1}), (a+.35, {'k': 1}), (b, {'db': 3}), (u, {'db': -3}), (c.D, {'db': 3})]); c.hit(a+.2, 't', .05); X = c.S['eyes']
    for i, p in enumerate(X):
        t = b-.25+.09*i; k = i not in (1, 5); s0 = c.T[id(p)]['s']; z = u+.25+.1*i; c.force(p, lambda q, t=t, k=k, z=z, s0=s0: dict(s=max(.001, s0*bk((q-t)/.2))*(1+.12*pul(q, b+.5, u)), lid=eio((q-z)/.12) if k else 0, es=max(.01, 1-(eio((q-z-.1)/.15) if k else 0)))); c.snd(t, 'p'); k and c.snd(z, 'p')
    card(c, "내 생각: 전부 봄", .3, 2.72, b, RED, size=.2, end=u); card(c, "실제: 몇 명만", .3, 2.72, u+.5, '#2FA45A', size=.22, s='d'); c.expk = [(0, {'e': .1})]; c.pan = [(0, dict(f=-.1, u=.1)), (b, dict(f=.0, u=.12)), (u-.2, dict(f=.5, u=.1)), (c.D, dict(f=-.1, u=.12))]
@mv('regret')
def _(c): o = c.one('Owner'); c.plus(o, lambda q: dict(z=-.12*eio((q-.2)/.4), lid=.1, px=-.9*pul(q, .5, 9))); c.plus(c.one('Padding'), lambda q: dict(lid=.25, head=-6, ro=18*hop(q, (.3,), 1, .5))); c.snd(.3, 'n')
@mv('count2')
def _(c):
    T = [.08, c.at('둘'), c.at('하나')]
    for i, t in enumerate(T): big(c, str(3-i), 1.15, 2.35, t, .8, YEL, -.6, end=(T[i+1]-.06 if i < 2 else None), s='P', e=1.2); c.hits.append((t, .07)); c.flash(t, (1, .85, .5), 120)
    for p in c.P: c.plus(p, lambda q: dict(z=-.05*sum(eio((q-t)/.1) for t in T)+hop(q, T, .1, .2), x=.012*math.sin(q*60)))
    c.pan = [(0, dict(f=0)), (c.D, dict(f=.2, w=5, u=.08))]
@mv('hide')
def _(c):
    c.hit(.06, 'c', .05); t = .42; c.door([(0, {'g': .4}), (t-.12, {'g': .4}), (t, {'g': .03}, 'lin')]); c.lit([(0, {'v': 1.8}), (t, {}), (t+.03, {'v': .22}, 'cut'), (1.0, {'v': .22}), (1.5, {'v': .8})]); c.hit(t, 'B', .26); wave(c, (-2.5, .9, 1.6), t, YEL, 3, False); puff(c, (-2.2, .5, .05), t, 20, 2.2, '#B8A9C4', .26, up=1); big(c, "!", -1.95, 2.6, .1, .7, YEL, end=.6, s=None)
    for j, p in enumerate(c.P):
        n = type(p).__name__; T = c.T[id(p)]
        if n in ('Padding', 'Tie', 'Sock'): U = {'lid': 0, 'es': 1.3, 'lf': 0, 'rf': 0, 'lb': 0, 'rb': 0} if n == 'Padding' else {'lid': 0, 'es': 1.3, 'la': 60, 'ra': 60} if n == 'Tie' else {'lid': 0, 'es': 1.3}; c.key(p, [(0, U), (.12, {'z': T['z']}), (.28, {'z': T['z']+.3}, 'out'), (.45, {**T, 'sq': .85}), (.65, {'sq': .96}, 'back')], shake=[(.65, c.D)])
    c.plus(c.one('Phone'), lambda q: dict(x=.02*math.sin(q*70)*(q > .6))); o = c.one('Owner'); c.force(o, lambda q: dict(lid=1 if q < 1.15 else .3, px=1 if q < 1.6 else -.6)); c.snd(1.15, 'p'); c.pan = [(0, dict(f=-.1)), (t, dict(f=.1)), (c.D, dict(f=.1, u=.06))]
@mv('curse')
def _(c): c.lit([(0, {'v': .45}), (1, {'v': .8})]); T = {'Padding': .2, 'Tie': .35, 'Sock': .5}; [c.force(p, lambda q, t=T[type(p).__name__]: dict(lid=1-.65*eio((q-t)/.15)) if 1 else {}) for p in c.P if type(p).__name__ in T]; c.plus(c.one('Phone'), lambda q: dict(x=.025*math.sin(q*75)*pul(q, .05, .4)+.02*math.sin(q*75)*pul(q, .9, 1.2))); c.snd(.05, 'd'); c.flash(.05, e=200, loc=(2, -2, 2)); c.flash(.9, e=200, loc=(2, -2, 2)); c.snd(.9, 'd'); big(c, "?", 2.1, 2.3, .35, .55, YEL); [c.plus(p, lambda q: dict(x=.14*eio((q-.6)/.4))) for p in c.P if type(p).__name__ in T]; c.pan = [(0, dict(f=-.7, u=.3)), (c.D, dict(f=-.4, r=.2, u=.3))]
@mv('noti1', 'noti2', 'noti3')
def _(c):
    N = c.S['nt']; T = [.06] if len(N) == 1 else [.05, .18, .4]; p, o = c.one('Phone'), c.one('Owner'); N = N if len(N) == 1 else [N[1], N[0], N[2]]; L = (1, .6, .75) if len(N) > 1 else (.6, .9, 1)
    for t, b in zip(T, N): pop(c, b, t, 'd'); c.flash(t, L, 520 if len(N) > 1 else 360, (-.6, -2.0, 2.2), 5); t == T[0] and rip(c, -1.15, -.5, 1.4, t, NEON, .85)
    c.lit([(0, {'v': .3}), (c.D, {'v': .6})]); c.plus(p, lambda q: dict(x=.03*math.sin(q*75)*sum(1 for t in T if t <= q < t+.3), z=hop(q, T, .18, .3), roll=5*wob(q, T[0], 24, 4))); c.plus(o, lambda q: dict(z=hop(q, [t+.1 for t in T], .14, .3), es=.2*eio((q-.1)/.1))); c.hits = [(t, .07) for t in T]; len(N) > 1 and (boom_(c, (.8, -.5, 1.8), .05, CONF, 30, 3.6, .07), c.snd(.05, 'P')); c.pan = [(0, dict(f=.3, r=-.15)), (c.D, dict(f=.15 if len(N) == 1 else -.15, r=0), 'out')]
@mv('toofar')
def _(c): h = c.one('Hand'); c.plus(h, lambda q: dict(b=18*math.sin(q*12), y=-.3*eio((q-.2)/.2))); c.plus(c.one('Owner'), lambda q: dict(x=.1*eio((q-.2)/.3), z=-.1, px=.5*math.sin(q*8))); d = ball(.08, NEON, None, (1.5, -.3, 2.25), emit=.6); d.scale.z = 1.35; c.off(d, [(0, {'k': 0}), (.3, {}), (.5, {'k': 1}, 'back'), (c.D, {'dz': -.35})]); c.plus(c.one('Phone'), lambda q: dict(turn=14*math.sin(q*6))); c.snd(.1, 'w')
@mv('town_open')
def _(c):
    O = c.al('Owner'); r = random.Random(8); od = sorted(range(15), key=lambda i: abs(i % 5-2)+abs(i//5-1)*1.1+r.random()*.3); t0 = .25; gap = (c.D-1.0)/15; A = {(i % 5, i//5): t0+gap*n for n, i in enumerate(od)}; LB = [b for b in c.n('box') if abs(b.dimensions.x-1.56) < .02 and abs(b.location.y-.55) < .01]
    for d, i, j in c.S['dr']: e = d.rotation_euler.z; a = A[i, j]; c.fs.append(lambda q, d=d, e=e, a=a: setattr(d.rotation_euler, 'z', e*bk((q-a)/.35) if q > a else 0))
    for g, i, j in c.S['sg']: pop(c, g, A[i, j]+.25, None)
    for k, p in enumerate(O): a = A[k % 5, k//5]; c.force(p, lambda q, a=a: dict(lid=1-eio((q-a-.1)/.1))); c.snd(a, 'c' if k % 2 else 'p'); c.flash(a+.1, (1, .8, .45), 60, ((k % 5-2)*1.72, -1.3, (k//5)*1.5+.5), .8)
    c.snd(t0, 'F'); c.snd(c.D-.9, 'd'); c.lit([(0, {'v': .5}), (c.D-.5, {'v': 1.3})]); c.pan = [(0, dict(f=2.9)), (.6, dict(f=2.6)), (c.D-.3, dict(f=.1), 'io'), (c.D, dict(f=0))]
@mv('notalone')
def _(c):
    O = c.al('Owner'); me = max(O, key=lambda o: o.p['s']); X = [o for o in O if o is not me]+[E.Owner(x=x, y=1.25, z=z, s=.36, star=1) for x, z in ((.1, 2.75), (1.2, 2.8), (-.1, 1.2), (1.5, 1.15), (2.75, 2.15), (-1.55, 2.0))]; c.door([(0, {'g': .28}), (c.D, {'g': .55})])
    for i, p in enumerate(X): T = c.T.setdefault(id(p), dict(p.p)); a = .1+.11*i; c.force(p, lambda q, a=a, s0=T['s']: dict(s=max(.001, s0*bk((q-a)/.25)))); c.snd(a, 'p')
    c.force(me, lambda q: dict(tear=1 if q > 1.0 else 0, es=1.1+.25*eio((q-.4)/.4), px=-.8+1.5*eio((q-.7)/.6))); c.fl.append((.2, (1, .8, .5), 120, (.3, -2, 2.6), .1)); c.pan = [(0, dict(f=.7)), (c.D, dict(f=-.3))]
# ───────── 사골
def white(c): return [o for o in c.n('ball') if o.data.materials[0] is mat('#FFFFFF')]
@mv('soup')
def _(c):
    steam(c, white(c)); N = [o for o in c.n('text') if o.data.body == '네']; h = c.one('Hand'); lad = [o for o in c.n('cyl') if abs(o.location.x-.95) < .01 and o.location.z > 1.7][0]; c.noent.add(h); g = lambda t: (.2*math.cos(t*6), .12*math.sin(t*6))
    for i, o in enumerate(N): L = o.location.copy(); c.fs.append(lambda t, o=o, L=L, i=i: (setattr(o, 'location', (L.x+.1*math.sin(t*3+i*2), L.y, L.z+.09*math.sin(t*6+i*2)-.5*(1-bk((t-.1-.15*i)/.3)))), setattr(o.rotation_euler, 'y', R(18*math.sin(t*4+i)))))
    c.off(lad, [(0.14*i, {'dx': g(.14*i)[0], 'dy': g(.14*i)[1]}, 'lin') for i in range(int(c.D/.14)+2)]); c.plus(h, lambda t: dict(x=g(t)[0], y=g(t)[1])); [c.snd(.2+.4*i, 'p') for i in range(4)]; c.snd(c.at('또'), 'P'); c.pan = [(0, dict(f=-.3, u=.2)), (c.D, dict(f=.1, u=.16))]
@mv('bigidea')
def _(c):
    u = c.at('천 가지'); N = [o for o in c.n('text')]; r = random.Random(5); W = ("네", "넵", "넹", "네?", "네~", "네!", "네...", "네네", "넵넵", "네에", "넴", "옙"); X = [text(W[i % 12], r.uniform(.17, .28), (RED, '#1E5BD6', '#FFF1D6', YEL)[i % 4], None, (0, 0, -9), ext=.01, emit=.4) for i in range(26)]
    for o in N: c.off(o, [(0, {'k': 0}), (.35, {}), (.6, {'k': 1}, 'back'), (u, {}), (u+.2, {'k': 1.15})])
    for i, o in enumerate(X):
        t = u-.1+.035*i; v = (r.uniform(-2.1, 1.3), r.uniform(-1.2, -.2), r.uniform(3.6, 5.2)); w = r.uniform(-200, 200)
        def f(q, o=o, t=t, v=v, w=w): s = q-t; o.hide_render = s < 0; s = max(0, s); o.location = (1.25+v[0]*s, -.3+v[1]*s, 1.05+v[2]*s-4.2*s*s); o.rotation_euler.y = R(w*s)
        c.fs.append(f)
    c.hit(u, 'B', .1); [c.snd(u+.07*i, 'p') for i in range(9)]; wave(c, (1.25, -.3, 1.05), u, YEL, 2.2, False); c.plus(c.one('Phone'), lambda q: dict(z=hop(q, (.1, u), .12, .3))); c.pan = [(0, dict(f=.3)), (u, dict(f=.3)), (c.D, dict(f=-.3, u=.1), 'out')]
@mv('sagol')
def _(c): steam(c, white(c)[-3:]); p = c.one('Padding'); c.plus(p, lambda q: dict(lf=14*eio((q-.2)/.3), rf=14*eio((q-.2)/.3), hroll=-4*eio((q-.2)/.3), sm=.3)); [c.off(o, [(0, {}), (.2, {}), (.5, {'dz': .12})]) for o in c.n('cyl') if abs(o.location.x+.5) < .01 and abs(o.location.y+.85) < .01]; c.snd(.3, 'P'); c.pan = [(0, dict(f=-.3, u=.12)), (c.D, dict(f=.1, u=.12))]
@mv('mom')
def _(c): t = c.at('그래.')-.12; cursor(c); pop(c, c.S['other'], .15, 'd', .25); w = [o for o in c.S['other'].children if o.type == 'FONT'][0]; typed(c, w, [(0, '.'), (.4, '. .'), (.65, '. . .'), (.9, '. .'), (1.1, '. . .'), (t, '그래.')]); c.snd(t, 'd'); buzz(c, (.15, t)); c.snd(.15, 'd'); c.flash(t, (1, .7, .7), 220, (0, -2.4, 2)); c.pan = [(0, dict(f=-.3)), (t, dict(f=0)), (c.D, dict(f=1.6, u=.38))]
@mv('freeze')
def _(c):
    t = .3; c.still = True; b = ball(.3, RED, None, (.62, -.9, .78), emit=.5); c.off(b, [(0, {'dz': 3.2}), (t-.18, {}), (t, {'dz': 0}, 'lin'), (t+.14, {'dz': .25}, 'out'), (t+.26, {'dz': 0}, 'lin')]); c.hit(t, 'B', .2); c.snd(t+.26, 't'); wave(c, (.62, -.9, .5), t, '#FF8A7A', 3.2); puff(c, (.62, -.8, .5), t, 16, 1.4, '#CFC3E8', .2); c.lit([(0, {'v': 1.2}), (t, {}), (t+.1, {'v': .7})]); c.flash(t, (.4, .6, 1), 420, (0, -2.5, 3), 1.2)
    for p in c.P: c.plus(p, lambda q: dict(z=hop(q, (t,), .22, .28)))
    c.pan = [(0, dict(f=-.2)), (t, dict(f=-.1)), (t+.15, dict(f=.1, w=-5, u=.05), 'out'), (c.D, dict(f=.25, w=-6, u=.05))]
@mv('today')
def _(c): t = .2; o = c.one('Owner'); c.plus(o, lambda q: dict(es=.3*bk((q-t)/.2)-.1, z=hop(q, (t, t+.4), .15, .32)-.05)); rays(c, 1.95, 1.2, 1.95, t, '#FFC93A', 14, 4, .8); c.hit(t, 'd', .07); c.flash(t, (1, .85, .5), 260); card(c, "오늘의 글", 1.8, 1.1, t+.1, RED, size=.26, rot=-4); [c.plus(p, lambda q: dict(z=hop(q, (t+.05, t+.4), .12, .3))) for p in c.P[:2]]; boom_(c, (1.9, -.2, 1.7), t, CONF, 24, 3.6, .07)
@mv('stack')
def _(c):
    K = [o for o in c.n('box') if abs(o.dimensions.z-.28) < .02 or abs(o.location.y+.1) < .01 and .6 < o.location.z < 2]; X = [o for o in c.n('text') if o.location.y < -.5]; T = [.05, c.at('엄마의'), c.at('읽고'), c.at('점 세'), c.at('점 세')+.5]; T[1] = .15; T[0] = -.5; K.sort(key=lambda o: o.location.z); X.sort(key=lambda o: o.location.z)
    for t, k, x in zip(T, K, X):
        for o in (k, x): c.off(o, [(0, {'dz': 2.6 if t > 0 else 0}), (max(0, t-.0), {}), (t+.22, {'dz': 0}, 'lin'), (t+.3, {'dz': .05}), (t+.38, {'dz': 0})])
        if t > 0: c.hit(t+.22, 't', .08); [puff(c, (.45+q*1.25, -.1, k.location.z-.12), t+.22, 4, .5, '#F4EBDA', .14, d=.5, seed=q+3) for q in (-1, 1)]
    h = c.one('Hand'); c.plus(h, lambda q: dict(z=-.25+hop(q, [t+.2 for t in T if t > 0], .2, .25), b=14*hop(q, [t+.2 for t in T if t > 0], 1, .25))); c.pan = [(0, dict(f=.6, u=-.25)), (c.D, dict(f=0, u=.02))]
@mv('dont_say')
def _(c):
    a, b = c.at('열려요'), c.at('저만'); S = [.2+.42*i for i in range(6)]; c.door([(0, {'g': .05})]+[q for i, t in enumerate(S) for q in ((t, {'g': .05+.11*i}), (t+.14, {'g': .05+.11*(i+1)}, 'back'))]); [c.snd(t, 'c') for t in S]; c.lit([(0, {'v': .6}), (S[-1], {'v': 1.15})])
    for p in c.P: c.plus(p, lambda q: dict(px=-1.6*pul(q, .5, a) if 'x' else 0, z=hop(q, (b,), .08, .3)))
    c.plus(c.one('Padding'), lambda q: dict(head=-26*pul(q, .5, a)+4*hop(q, (b,), 1, .3))); c.pan = [(0, dict(f=-.1, r=-.5)), (a, dict(f=-.1, r=-.45)), (c.D, dict(f=.35, r=.1))]
@mv('zero')
def _(c):
    a, b, d, u = c.at('0명'), c.at('일주일'), c.at('3년'), c.at('20만'); B = c.S['bars']; T = [a, b, (b+d)/2, d, u]; pop(c, c.S['t0'], a); c.S['t1'].hide_render = True; card(c, '20만 명!', 1.35, 2.3, u+.15, '#FFFFFF', RED, .34, s='d'); card(c, '제임스 클리어', .95, 2.15, .15, '#FFF1D6', INK, .2, end=a-.1); w = E.Owner(x=.95, y=-.2, z=1.55, s=.75, pz=-.7); c.T[id(w)] = dict(w.p); c.force(w, lambda q: dict(s=max(.001, .75*(bk((q-.2)/.25)-eio((q-a+.1)/.2))), px=.7*math.sin(q*7))); [c.snd(.3+.13*i, 'r') for i in range(int((a-.4)/.13))]
    for i, (e, t) in enumerate(zip(B, T)): c.fs.append(lambda q, e=e, t=t: setattr(e, 'scale', Vector((1, 1, max(.01, bk((q-t)/.35))))) if 1 else 0); c.snd(t, 'P')
    card(c, "일주일에 2번", .35, 2.5, b, '#1E5BD6', size=.19, rot=-4, end=d-.1); card(c, "3년 가까이", .4, 2.5, d, '#2FA45A', size=.22, rot=4, end=u); c.hit(u+.1, 'B', .12); boom_(c, (1.85, -.3, 1.9), u+.1, CONF, 44, 4.4, .08, 1.1, 5, 3, 1.8); rays(c, 1.6, 1.2, 1.6, u+.1, '#FFC93A', 16, 4.2, .7); c.plus(c.one('Phone'), lambda q: dict(z=hop(q, (a, b, d, u), .12, .3))); c.pan = [(0, dict(f=.5, r=-.35)), (b, dict(f=.4, r=0)), (u, dict(f=.3, r=.2)), (u+.25, dict(f=-.2, r=.1, u=.08), 'out'), (c.D, dict(f=.1, r=.15, u=.08))]
@mv('day30')
def _(c):
    k = c.n('calendar')[0]; x = [o for o in k.children if o.type == 'FONT'][0]; typed(c, x, [(0, '1일')]+[(.05+.035*i, f'{i}일') for i in range(3, 31, 2)]+[(.62, '30일')]); c.off(k, [(0, {}), (.6, {'db': 4}), (.7, {'k': 1.15}), (.9, {'k': 1}, 'back')]); c.hit(.64, 'd', .06); c.plus(c.one('Owner'), lambda q: dict(es=.2*eio((q-.62)/.12)))
@mv('milky')
def _(c):
    steam(c, white(c)); N = [o for o in c.n('text')][0]; c.off(N, [(0, {'dz': -.4}), (.4, {'dz': 0}, 'back'), (1.1, {'dz': .1, 'db': 14}), (c.D, {'dz': 0, 'db': -12})]); m = [o for o in c.n('cyl') if abs(o.location.z-1.3) < .01][0]; c.fs.append(lambda q: setattr(m, 'scale', (max(.01, eio((q-.3)/.9)),)*2+(1,))); c.plus(c.one('Padding'), lambda q: dict(x=.15*eio((q-.5)/.4), roll=-5*eio((q-.5)/.4), lid=.4*pul(q, .8, 1.5))); [c.snd(.3+.35*i, 'p') for i in range(4)]; c.pan = [(0, dict(f=-.35, u=.15)), (c.D, dict(f=.05, u=.15, r=.1))]
# ───────── 유명해지다
@mv('crawl')
def _(c):
    p = c.one('Phone'); t = c.at('사람들이'); x = c.T[id(p)]['x']; c.key(p, [(0, {'x': 3.6, 'roll': 24, 'z': .3})]+[q for i in range(6) for q in ((t*(i+.5)/6, {'x': 3.6-(3.6-x)*(i+.2)/6, 'roll': 24-14*(i % 2), 'sq': .9}), (t*(i+1)/6, {'x': 3.6-(3.6-x)*(i+1)/6, 'roll': 10+14*(i % 2), 'sq': 1.04}, 'out'))]+[(t+.2, {'z': .5, 'roll': 0, 'sq': 1.1, 's': 1.2}, 'back'), (t+.45, {'sq': 1})]); N = [.1+.27*i for i in range(int((c.D-.2)/.27))]; c.plus(p, lambda q: dict(x=.03*math.sin(q*80), z=.03*abs(math.sin(q*33))))
    W = [o for o in c.n('box') if o.data.materials[0] is mat(NEON, emit=1) and abs(o.location.y+.7) < .01]; [c.fs.append(lambda q, o=o: setattr(o, 'hide_render', q < t or int(q*10) % 2)) for o in W]; B_ = c.n('bubblebox')+[E.bubblebox("간신", x_, -.35, z, .18, k, rot=(0, r, 0)) for x_, z, r, k in ((.9, 2.55, 5, '#FFFFFF'),)][:0]+[E.bubblebox("띠링", x_, -.35, z, .15, k, rot=(0, r, 0)) for x_, z, r, k in ((-.9, 2.35, 6, '#FF9DB0'), (1.3, 2.5, -5, '#FFFFFF'), (.6, 2.15, 4, NEON), (1.9, 1.5, -8, '#FF9DB0'))]
    for i, o in enumerate(B_): pop(c, o, .2+.4*i, None)
    for i, a in enumerate(N): c.snd(a, 'd'); c.flash(a, ((.5, .9, 1), (1, .6, .75), (1, .85, .4))[i % 3], 260, (1.2-.6*(i % 3), -2.0, 2.0), 7)
    c.lit([(0, {'v': .45}), (c.D, {'v': .8})]); c.hits = [(a, .05) for a in N]; [c.plus(q, lambda u: dict(z=hop(u, (t,), .2, .3), px=.3)) for q in c.P if type(q).__name__ in ('Padding', 'Sock')]; c.pan = [(0, dict(f=-.1, r=.35)), (t, dict(f=.1, r=.1)), (c.D, dict(f=.6, r=0, w=-3))]
@mv('cheer')
def _(c):
    for j, p in enumerate(c.P): c.plus(p, lambda q, j=j: dict(z=hop(q, [.08+.07*j+.38*i for i in range(4)], .3, .36), roll=7*math.sin(q*9+j)))
    rays(c, -.1, 1.2, 1.5, .05, '#FFC93A', 18, 5, .9); [boom_(c, (x, -.5, .6), t, CONF, 34, 5.2, .09, 1.2, 5.5, i, 2) for i, (x, t) in enumerate(((-1.9, .05), (1.6, .25), (-.1, .6)))]; c.hit(.05, 'P', .08); c.snd(.1, 'd'); c.snd(.4, 'd'); c.hit(.45, 't', .07); wave(c, (-.1, .2, .05), .45, YEL, 3.6); c.fl.append((.05, (1, .85, .5), 260, (0, -2.5, 3), 1)); c.pan = [(0, dict(f=.3, u=.1)), (.3, dict(f=-.7, u=.16), 'back'), (c.D, dict(f=-.5, w=4, u=.16))]
    for i, o in enumerate([b for b in c.tops if b.type == 'MESH' and abs(b.dimensions.x-.1) < .03 and abs(b.dimensions.y) < .12]): c.off(o, [(0, {'dz': 1.5}), (c.D, {'dz': -.9, 'db': 300}, 'lin')])
@mv('fan1', 'fan2')
def _(c):
    e = [o for o in c.tops if o.type == 'EMPTY' and abs(o.location.x-.45) < .01 and abs(o.location.z-1.72) < .01][0]; t = c.at('사랑' if c.name == 'fan1' else '결혼'); c.off(e, [(0, {'k': .05, 'db': -20}), (.3, {'k': 1.04, 'db': 0}, 'back'), (c.D, {'k': 1.04, 'db': 2})]); X = [o for o in e.children if o.type == 'FONT'][1]; c.off(X, [(0, {'k': 0}), (t, {}), (t+.22, {'k': 1.1}, 'back')]); c.hit(t, 'd' if c.name == 'fan1' else 'P', .07); c.snd(.1, 'w'); H = c.n('heart')+[E.heart(-1.4+.55*i, -.3, .9+.1*(i % 2), .5+.12*(i % 3), 10*(-1)**i) for i in range(7)]
    for i, h in enumerate(H): a = t-.1+.09*i; c.off(h, [(0, {'k': 0}), (a, {}), (a+.2, {'k': 1}, 'back'), (c.D+.2, {'dz': .7 if h.location.z < 1.5 else .15, 'db': 20*(-1)**i})])
    c.flash(.1, (1, .8, .6), 180); c.flash(t, (1, .5, .6), 260); c.plus(c.one('Phone'), lambda q: dict(z=hop(q, (.1, t, t+.35), .16, .3), roll=4*math.sin(q*12)))
    if c.al('Pigeon'): c.plus(c.one('Pigeon'), lambda q: dict(head=-50*eio((q-t-.1)/.1), z=hop(q, (t+.1,), .2, .3), wing=40*hop(q, (t+.1,), 1, .3)))
    c.pan = [(0, dict(f=.4)), (c.D, dict(f=.15 if c.name == 'fan1' else .3, w=-2 if c.name == 'fan1' else 3))]
@mv('request')
def _(c):
    t = c.at('이름'); u = c.at('배달'); o = c.one('Owner'); b = [q for q in c.tops if q.type == 'EMPTY' and abs(q.location.x-.1) < .01 and abs(q.location.z-1.6) < .01][0]; f = [q for q in b.children if q.type == 'MESH' and q.location.z < .1 and q.location.y < -.04][0]; ring = [box((2.2, .03, .05), RED, b, (0, -.1, .02+k*.3), bev=.01, emit=.9) for k in (-1, 1)]+[box((.05, .03, .6), RED, b, (k*1.08, -.1, .02), bev=.01, emit=.9) for k in (-1, 1)]; [c.fs.append(lambda q, r=r: setattr(r, 'hide_render', q < u or int((q-u)*6) % 2 == 1 and q < u+.7)) for r in ring]; c.hit(u, 't', .1); c.snd(u+.05, 'B'); c.force(o, lambda q: dict(es=1+.55*eio((q-u)/.12), lid=.3*(1-eio((q-u)/.1)), px=-1)); c.plus(o, lambda q: dict(x=.1*eio((q-u)/.15)+.012*math.sin(q*60)*(q > u))); c.plus(c.one('Phone'), lambda q: dict(turn=-16*eio((q-.4)/.3))); c.pan = [(0, dict(f=-.1)), (u-.1, dict(f=.1)), (u+.2, dict(f=.35, r=.3, u=.03), 'out'), (c.D, dict(f=.5, r=.3, u=.03))]
@mv('famous_door')
def _(c):
    t = c.at('현관'); d = [o for o in c.tops if o.type == 'EMPTY' and abs(o.location.x-1.35) < .01][0]; cr = [o for o in d.children if o.location.z > 1.8]
    for o in cr: c.off(o, [(0, {'dz': 2.0}), (t-.2, {}), (t, {'dz': 0}, 'lin'), (t+.08, {'dz': .08}), (t+.16, {'dz': 0})])
    c.off(d, [(0, {}), (t, {}), (t+.06, {'dz': -.05}), (t+.2, {'dz': .04, 'db': 3}), (t+.35, {'dz': 0, 'db': -3}), (c.D, {'db': 2})]); rays(c, 1.35, 1.1, 1.6, t, '#FFC93A', 16, 3.6, .9); boom_(c, (1.35, -.2, 2.4), t, GOLD, 30, 3.6, .07); c.hit(t, 'd', .1); c.snd(t, 'B'); c.flash(t, (1, .85, .5), 300, (1.2, -2, 2.6)); c.plus(c.one('Tie'), lambda q: dict(ra=20*hop(q, (t,), 1, .4), lid=.2*eio((q-t-.2)/.2))); c.pan = [(0, dict(f=0, r=-.2, u=.05)), (t, dict(f=-.4, r=.15, u=.26)), (c.D, dict(f=-.25, r=.25, u=.26))]
@mv('granted')
def _(c): p = c.one('Padding'); c.key(p, [(0, {'ro': 10, 'rf': 0}), (.15, {'sq': .94}), (.4, {'sq': 1.06, 'ro': 74, 'lo': 60, 'rf': 20}, 'back'), (.8, {'sq': 1}), (c.D, {'ro': 30, 'lo': 24})]); c.plus(c.one('Owner'), lambda q: dict(px=.9*pul(q, .3, .9), lid=.15, z=-.08*eio((q-.5)/.3))); c.snd(.3, 'w')
@mv('mycard')
def _(c):
    b = c.n('bcard')[0]; h, o = c.one('Hand'), c.one('Owner'); t, u = c.at('멈췄'), c.at('진짜'); K = [(0, {'dz': -1.3}), (.5, {'dz': 0}, 'out'), (t, {}), (c.D, {'dz': .06})]; c.off(b, K); c.noent.add(h); z = c.T[id(h)]['z']; c.key(h, [(0, {'z': z-1.3}), (.5, {'z': z}, 'out'), (t, {}), (c.D, {'z': z+.06})]); L = [q for q in b.children if q.type == 'FONT'][0]; c.fs.append(lambda q: setattr(b.rotation_euler, 'z', R(1.6*math.sin(q*43)*(q > t)))); c.plus(h, lambda q: dict(b=1.6*math.sin(q*43)*(q > t))); c.force(o, lambda q: dict(pz=-1, px=-.7, lid=.15+.25*pul(q, t, u), es=1.1+.15*eio((q-u)/.2), br=-16)); L.data.materials[0] = mat(RED, emit=.5); c.fl.append((u, (1, .75, .45), 42, (.5, -1.9, 1.6), .15)); c.snd(t, 't'); c.snd(u, 't'); c.snd(u+.6, 't'); c.lit([(0, {'v': 1}), (u, {'v': .7})]); c.pan = [(0, dict(f=-.1)), (t, dict(f=.1)), (c.D, dict(f=.5, r=.05, u=.05))]
@mv('cheer_ne')
def _(c): t, u = c.at('네.'), c.at('응원'); p = c.one('Phone'); b = E.bubblebox("네", 1.6, -.6, 1.15, .28, NEON, w=.8); pop(c, b, t, 'd'); d = ball(.045, INK, b, (.22, -.08, -.08)); c.off(d, [(0, {'k': 0}), (t+.15, {'k': 1}, 'cut'), (u, {}), (u+.15, {'k': 0})]); h = c.n('heart')[0]; h.parent = b; h.location = (.3, -.12, .02); c.off(h, [(0, {'k': 0}), (u, {}), (u+.25, {'k': .6}, 'back'), (u+.6, {'k': .5}), (u+.85, {'k': .62}), (c.D, {'k': .55})]); c.snd(u, 'd'); c.flash(t); c.fl.append((u, (1, .65, .55), 150, (.6, -2, 2.4), .4)); H = [E.heart(x, -.5, z, .5, a) for x, z, a in ((-.95, 2.1, -12), (2.15, 2.25, 10), (1.05, 2.3, 6))]; [pop(c, q, u+.15+.12*i) for i, q in enumerate(H)]; c.force(c.one('Owner'), lambda q: dict(es=1.05+.25*eio((q-u)/.2), star=1 if q > u else 0, br=-6-8*eio((q-u)/.3), pz=.1, px=-1)); c.plus(p, lambda q: dict(bow=8*hop(q, (u+.1, u+.45), 1, .3), sm=.3, z=-.05)); c.pan = [(0, dict(f=-.3, u=.1)), (c.D, dict(f=.05, u=.1))]
@mv('rename')
def _(c):
    x = [o for o in c.n('text') if o.data.body == '간신' and o.parent in c.n('laptop')]; x = x[0] if x else c.n('text')[1]; a, b, t = .15, c.at('신.'), c.at('딸깍'); typed(c, x, [(0, ''), (a, '간'), (b, '간신')]); c.off(x, [(0, {}), (a, {'k': 1}), (a+.06, {'k': 1.35}), (a+.2, {'k': 1}), (b, {}), (b+.06, {'k': 1.35}), (b+.2, {'k': 1}), (t, {}), (t+.1, {'k': 1.15}), (c.D, {'k': 1.15})]); [c.hit(q, 't', .05) for q in (a, b)]; h = c.one('Hand'); T = c.T[id(h)]; c.key(h, [(0, {'x': T['x']+.5, 'z': T['z']-.1}), (t-.2, {}), (t, {'x': T['x']-.22, 'z': T['z']+.05}, 'out'), (t+.15, {'x': T['x']})]); c.hit(t, 'c', .04); c.snd(t+.15, 'd'); rays(c, -.35, 1.2, 1.5, t, '#FFC93A', 16, 4.2, .6); wave(c, (-.35, -.3, 1.3), t, YEL, 2.8, False); c.fl.append((t, (1, .8, .5), 200, (0, -2.4, 2.6), .8)); c.off(c.n('bcard')[0], [(0, {}), (t, {}), (t+.2, {'dz': .2, 'db': -6}, 'out'), (t+.4, {'dz': 0, 'db': 0})]); c.pan = [(0, dict(f=.3)), (t, dict(f=.5)), (c.D, dict(f=.15), 'out')]
# ───────── 마지막 딩동
@mv('wait_')
def _(c):
    t = .55; o = c.one('Owner'); c.still = True; heartbeat(c, .55); c.expk = [(0, {'e': -.15})]
    for j, p in enumerate(c.P[:3]): T = c.T[id(p)]; c.key(p, [(0, {}), (.25, {}), (t, {'lid': 1, 'sq': .88, 'es': .9, **({'la': 140, 'ra': 140} if 'la' in T else {'lf': 80, 'rf': 80, 'lb': 50, 'rb': 50} if 'lf' in T else {})}), (1.5, {}), (1.75, {'lid': 0, 'sq': 1, 'px': 1, 'es': 1.2, **({'head': 24} if 'head' in T else {'turn': 14}), **({'la': 20, 'ra': 20} if 'la' in T else {'lf': 20, 'rf': 20, 'lb': 30, 'rb': 30} if 'lf' in T else {})}, 'back')], shake=[(t, 1.5)])
    c.key(o, [(0, {'lid': .5, 'px': -1}), (.9, {'lid': 1}), (1.35, {'lid': 0, 'es': 1.05}), (c.D, {'x': 1.75, 'y': -.15, 'es': 1.2})], shake=[(0, c.D)]); c.force(o, lambda q: dict(px=-1)); c.lit([(0, {'v': .55}), (c.D, {'v': 1})]); c.door([(0, {'g': .35}), (c.D, {'g': .6})]); c.pan = [(0, dict(f=-.1)), (c.D, dict(f=.75, r=.35))]
@mv('doorback')
def _(c): D = c.D; c.mk = [(0, {'lf': -58, 'y': -.5, 'j': 0}), (.6, {'y': 0}), (1.0, {'lf': -8, 'j': 1.6}), (1.35, {}), (1.6, {'lf': 4, 'j': 1.0}), (D, {'j': .5})]; heartbeat(c, .6); c.lit([(0, {'v': .7})]); c.pan = [(0, dict(f=-.2)), (D, dict(f=1.1, r=.2, u=-.05))]; k = c.one; c.snd(D-.35, 'c')
@mv('dooropen')
def _(c):
    d = c.S['door']; e = d.rotation_euler.z; c.fs.append(lambda q: setattr(d.rotation_euler, 'z', e*(.02+.98*bk((q-.15)/.7)) if q > .15 else e*.02)); g = c.S.get('glow'); c.lit([(0, {'v': .75}), (.2, {}), (.8, {'v': 1.05})]); c.snd(.1, 'c'); c.snd(.2, 'F'); c.mk = [(0, {'y': .5, 'x': -.5}), (.3, {}), (.6, {'y': 0, 'x': 0, 'h': -4}, 'out'), (1.0, {'t': 10}), (1.35, {'t': -5}), (1.7, {'t': 3, 'h': -18, 'b': -6})]; n = c.S['nt']; c.off(n, [(0, {}), (1.5, {}), (1.6, {'db': 7}), (1.75, {'db': -5}), (1.9, {'db': 0})]); c.pan = [(0, dict(f=-.1)), (1.2, dict(f=.2)), (c.D, dict(f=.4, r=-.1))]
@mv('note1', 'note2')
def _(c):
    e = [o for o in c.tops if o.type == 'EMPTY' and abs(o.location.z-1.45) < .01 and len(o.children) > 3][0]; X = [o for o in e.children if o.type == 'FONT']; h = c.one('Hand')
    if c.name == 'note1': c.off(e, [(0, {'dz': -2.2, 'db': 12}), (.4, {'dz': .05, 'db': 0}, 'out'), (.55, {'dz': 0}), (c.D, {'db': 1.5})]); c.snd(.1, 'w'); T = [.5, c.at('글 잘')]
    else: c.off(e, [(0, {}), (c.D, {'db': -2})]); c.noent.add(h); T = [.1, c.at('벨만'), c.at('갑니다')]
    for t, x in zip(T, X): w = x.data.body; typed(c, x, [(0, '')]+[(t+.045*i, w[:i+1]) for i in range(len(w))])
    c.plus(h, lambda q: dict(z=.02*math.sin(q*5), x=.012*math.sin(q*37))); c.pan = [(0, dict(f=0)), (c.D, dict(f=.5, r=.05))]
@mv('perfect')
def _(c): t = c.at('완벽'); c.mk = [(0, {'lo': -90, 'ro': -90, 'h': -18, 'z': 0}), (t-.2, {'j': .5}), (t, {'z': -.06, 'j': 0}), (t+.2, {'lo': 30, 'ro': 30, 'h': 8, 'z': .22}, 'out'), (t+.4, {'z': 0}), (t+.6, {'z': .14}, 'out'), (t+.8, {'z': 0})]; boom_(c, (0, .5, 1.2), t+.15, CONF, 26, 3.2, .07); rip(c, 0, .9, 1.4, t+.15, YEL, 1.9); c.snd(t+.1, 'd'); c.hit(t+.4, 't', .03); c.pan = [(0, dict(f=.35, u=.1)), (t, dict(f=.5, u=.1)), (c.D, dict(f=-.1, u=.2))]
@mv('crouch')
def _(c):
    c.mk = [(0, {'z': .32, 'b': -14, 'h': 14}), (.5, {'z': 0, 'b': 0, 'h': 0}, 'out'), (.6, {'j': 2.2}), (c.D, {'j': 2.2})]; P = c.S['pb']
    for i, o in enumerate(P): t = .6+.3*i; L = o.location.copy(); c.fs.append(lambda q, o=o, L=L, t=t: (setattr(o, 'location', Vector((.35, .75, .75)).lerp(L, min(1, max(0, (q-t)/.35)))+Vector((0, 0, .55*math.sin(math.pi*min(1, max(0, (q-t)/.35)))))), setattr(o, 'hide_render', q < t))); t < c.D and c.snd(t+.33, 'p')
    [c.snd(.6+.12*i, 'r') for i in range(int((c.D-.7)/.12)) if i % 4 < 3]; c.pan = [(0, dict(f=-.2)), (c.D, dict(f=.6, r=.15))]
@mv('leave')
def _(c):
    a, b = c.at('안 보여'), c.at('나만'); c.door([(0, {'g': .5}), (c.D, {'g': 1.25})]); card(c, "네", -1.95, 1.75, b, RED, size=.5, rot=-4, y=-.3, s=None); c.snd(b, 'd'); c.fl.append((b, (1, .75, .4), 130, (-1.6, -1.6, 2.2), .1))
    for j, p in enumerate(c.P): c.plus(p, lambda q, j=j: dict(px=.9*pul(q, .8+.15*j, a), lid=.25*pul(q, a, b)))
    c.plus(c.one('Padding'), lambda q: dict(lo=70*eio((q-.4)/.3)*(1-eio((q-a)/.3))+14*math.sin(q*9)*pul(q, .5, a))); c.plus(c.one('Tie'), lambda q: dict(la=90*pul(q, .7, a, .25)+12*math.sin(q*9)*pul(q, .7, a))); c.pan = [(0, dict(f=.3, r=.2)), (b, dict(f=.0, r=-.5)), (c.D, dict(f=-.3, r=-.75, u=.05))]
@mv('reply')
def _(c): e = [o for o in c.tops if o.type == 'EMPTY' and abs(o.location.z-1.55) < .01 and abs(o.location.y-.6) < .01][0]; x = [o for o in e.children if o.type == 'FONT'][0]; a, b = c.at('네, '), c.at('물결'); typed(c, x, [(0, ''), (a, '네'), (b, '네~')]); x.data.align_x = 'LEFT'; x.location.x = -.55; h = c.one('Hand'); c.force(h, lambda q: dict(x=.55+.1*math.sin(q*21)+(0 if q < b else .35*eio((q-b)/.3)), z=.85+.09*math.sin(q*27)) if a-.3 < q < b+.4 else {}); [c.snd(a+.1*i, 'r') for i in range(3)]; [c.snd(b+.1*i, 'r') for i in range(3)]; pop(c, E.heart(1.02, .35, 2.05, .9, 10), b+.35, 'd'); c.plus(h, lambda q: dict(z=.1*abs(math.sin(q*7))*(q < a-.4))); c.off(e, [(0, {'dz': -.4}), (.35, {'dz': 0}, 'back')]); c.pan = [(0, dict(f=-.15)), (c.D, dict(f=.3))]
@mv('found')
def _(c):
    b, s = c.one('Chicken'), c.one('Sock'); t = c.at('양말이'); T = c.T[id(b)]; c.key(b, [(0, {'z': .2, 'roll': 0}), (.25, {}), (.7, {'z': T['z'], 'roll': -5}, 'back')]); H = c.al('Hand')
    for h in H: z = c.T[id(h)]['z']; c.noent.add(h); c.key(h, [(0, {'z': z-1.0}), (.25, {}), (.7, {'z': z}, 'back')])
    c.key(s, [(0, {'lid': 1, 'flat': 1, 'sq': .7}), (t-.1, {}), (t+.05, {'sq': .6}), (t+.25, {'flat': .15, 'bow': -38, 'sq': 1.1, 'lid': 0, 'es': 1.3, 'y': .55}, 'back'), (t+.45, {'sq': 1})]); [c.off(o, [(0, {'k': 0}), (t, {}), (t+.2, {'k': 1}, 'back'), (c.D, {'k': .7})]) for o in c.n('box') if o.data.materials[0] is mat(YEL, emit=1)]; c.hit(t+.05, 'P', .06); c.snd(t+.1, 'd'); c.snd(.3, 'w'); c.fl.append((t, (1, .8, .5), 90, (.1, -.6, 1.6), .5)); c.pan = [(0, dict(f=-.1, u=.1)), (c.D, dict(f=.45, u=-.05))]
@mv('mate2')
def _(c): a, b = c.al('Sock'); c.key(a, [(0, {'lid': 1, 'flat': .6}), (.15, {}), (.45, {'lid': .15, 'flat': .1}, 'back')]); c.plus(a, lambda q: dict(px=-.3, bow=5*hop(q, (.5,), 1, .5), roll=3*eio((q-.4)/.3))); c.plus(b, lambda q: dict(roll=-3, x=-.06*eio((q-.5)/.3), lid=.25*pul(q, .7, 9))); pop(c, E.bubblebox("네?", .1, -.45, 1.95, .2, '#FFFFFF'), .35, 'p'); c.pan = [(0, dict(f=-.5, u=.2)), (c.D, dict(f=-.2, u=.18))]
@mv('mate3')
def _(c):
    w = [o for o in c.n('text') if o.data.body == '~'][0]; t = c.at('물결'); w.location = (.45, -.5, 1.88); w.rotation_euler = (R(90), 0, 0); L = w.location.copy(); c.fs.append(lambda q: (setattr(w, 'scale', (max(.001, 1.2*bk((q-t)/.3)),)*3), setattr(w, 'location', L+Vector((-.5*eio((q-t)/.8), 0, .08*math.sin(q*8)))), setattr(w.rotation_euler, 'y', R(14*math.sin(q*7))))); a, b = c.al('Sock'); c.plus(b, lambda q: dict(turn=16*math.sin(q*14)*pul(q, .1, t), z=hop(q, (t,), .15, .3))); c.plus(a, lambda q: dict(z=hop(q, (t+.15, t+.5), .2, .3), sm=.5*eio((q-t)/.2), x=.1*eio((q-t-.2)/.3))); c.snd(t, 'd'); c.pan = [(0, dict(f=-.5, u=.2)), (c.D, dict(f=-.25, u=.2))]
@mv('pair')
def _(c):
    t = .62; m, s = c.al('Sock')
    for p, k in ((m, -1), (s, 1)): x = c.T[id(p)]['x']; c.key(p, [(0, {'x': x+k*1.0, 'lid': 0, 'roll': -k*4, 'es': 1.2, 'z': .5}), (.15, {'sq': .88}), (.38, {'z': .8, 'x': x+k*.45, 'sq': 1.12}, 'out'), (t, {'x': x-k*.03, 'z': .5, 'sq': .84, 'lid': .95, 'es': 1.05}, 'lin'), (t+.22, {'sq': 1.06, 'x': x}, 'back'), (t+.4, {'sq': 1, 'roll': -k*6}), (1.3, {'roll': -k*9}), (c.D, {'roll': -k*5})])
    w = [o for o in c.n('text') if '짝' in o.data.body][0]; w.hide_render = True; card(c, '짝!', .36, 2.35, t, RED, size=.36, rot=-4, s=None); [c.off(o, [(0, {'k': 0}), (t, {}), (t+.15, {'k': 1.3}, 'out'), (1.5, {'k': .0})]) for o in c.n('box') if o.data.materials[0] is mat(YEL, emit=1)]; c.hit(t, 'B', .1); c.snd(t, 'P'); c.snd(t+.3, 'd'); rays(c, .34, 1.1, 1.3, t, '#FFC93A', 16, 4.5, .7); boom_(c, (.34, -.3, 1.2), t, CONF, 44, 4.4, .08, 1.2, 4.5, 3, 2); wave(c, (.34, -.2, 1.2), t, '#FFFFFF', 2.8, False); H = [E.heart(.34+x, -.4, 1.9, .5+.1*i, 12*(-1)**i) for i, x in enumerate((-.7, .75, -.3, .4))]
    for i, h in enumerate(H): c.off(h, [(0, {'k': 0}), (t+.25+.15*i, {}), (t+.5+.15*i, {'k': 1}, 'back'), (c.D+.1, {'dz': .5})])
    for p in c.P: type(p).__name__ in ('Padding', 'Tie') and c.plus(p, lambda q: dict(z=hop(q, (t+.05, t+.45), .16, .32)))
    c.pan = [(0, dict(f=.3)), (t, dict(f=.5)), (t+.2, dict(f=.15), 'out'), (c.D, dict(f=.6))]
