"""3편 움직임 엔진. 장면(v2_ep3.py)을 세우고 그 위에 동작을 얹는다. 시각은 모두 실제 재생 초.
  c.key(누구, [(초, {값}, 이징)])   자세 키(절대값)      c.plus(누구, f)   그 위에 더하는 작은 동작(hop, nod, noo …)
  c.off(물체, 키)  물체 이동      c.at('말')  그 말이 나오는 시각      c.pan  카메라 키 f r u o w      c.snd / c.hit  소리·흔들림
앞 컷의 표정·팔에서 이어지는 시작, 웅크렸다 튀는 동작, 숨·깜빡임은 모두에게 저절로 붙는다. 컷별 동작은 v2_mv3.py."""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2_move as MM, v2_ep3 as T, v2_narr3 as Q
from v2_move import wave, boom_, puff, trail, siren, pops, track, sample, eio, out, bk, bounce, GOLD, CONF, FPS, INK_
from v2_move import card_ as _card, rays as sunrays
from kit import *
_puff = MM.puff
def puff(c, loc, t, n=14, R1=1.3, col='#EDE6DA', k=.2, seed=2, d=.9, up=.3): _puff(c, loc, t, max(2, int(n*1.25)), R1, col, k*.68, seed, d, up)
from mathutils import Matrix
MM.NARR[0] = True
HERE = os.path.dirname(os.path.abspath(__file__)); MV, SC = {}, {}
def mv(*n): return lambda f: [MV.__setitem__(q, f) for q in n] and f
def scene(n): return lambda f: SC.__setitem__(n, f)
EXPM = ('bow', 'roll', 'hu', 'ht', 'hr', 'lf', 'lo', 'lb', 'rf', 'ro', 'rb', 'eo', 'px', 'pz', 'br', 'bz', 'hat')
DIRT = ('#8A5A3C', '#B07A50', '#6E4630'); WOW = {'a5', 'a12', 'a11', 'b2', 'c4', 'c7', 'd4', 'f5', 'f6', 'g8', 'h5', 'h10', 'h11', 'i1', 'j8', 'f8'}      # 입을 벌린 채(놀람·환호)로 두는 컷

# ───────── 장면이 만든 물건을 이름별로 기억 ─────────
REC = {}
def rec(n):
    f = getattr(T, n)
    def g(*a, **k): q = set(bpy.data.objects); r = f(*a, **k); new = [o for o in bpy.data.objects if o not in q]; top = [o for o in new if o.parent is None]; REC.setdefault(n, []).append(dict(r=r if r is not None else top[0] if top else None, a=a, k=k, new=new, top=top)); return r
    setattr(T, n, g)
for n in ('speed', 'confetti', 'rays', 'grassm', 'planes', 'plane', 'memo', 'board', 'sign', 'outsign', 'footprint', 'signal', 'shovel3', 'helmet3', 'cup', 'lunch', 'torch', 'cab', 'crane', 'glow', 'lamp', 'path', 'toll', 'brainside', 'muff', 'hathat', 'conehead', 'cone', 'highway', 'pipes'): rec(n)
WHO = {k: [] for k in ('Mole', 'Ant', 'Speaker', 'SofaC', 'Sneaker', 'Radio')}; MEN = []
for n in WHO:
    def w(cls, n):
        f = cls.__init__
        def init(s, *a, **k): f(s, *a, **k); WHO[n].append(s)
        cls.__init__ = init
    w(getattr(T, n), n)
_gan = T.ganshin
def gan(*a, **k):
    f = kit_Man.face; bx = []
    def face(s, m): q = set(bpy.data.objects); f(s, m); bx.extend(set(bpy.data.objects)-q)
    kit_Man.face = face
    try: m = _gan(*a, **k)
    finally: kit_Man.face = f
    m.rest_ = [o for o in bx if abs(o.location.z-.12) < .03]; q = set(bpy.data.objects); f(m, 'open'); new = set(bpy.data.objects)-q; m.open_ = [o for o in new if abs(o.location.z-.11) < .03]; [bpy.data.objects.remove(o) for o in new-set(m.open_)]; MEN.append(m); return m
import kit; kit_Man = kit.Man; T.ganshin = gan
LOOK = [None]; _cam = T.cam
def cam3(loc, look, *a, **k): LOOK[0] = Vector(look); return _cam(loc, look, *a, **k)
T.cam = cam3

# ───────── 더하는 동작 ─────────
def bump(u): return math.sin(math.pi*u) if 0 < u < 1 else 0
def hop(t0, h=.25, n=1, gap=.42, d=.32):
    """제자리 뜀 n 번. 뛰기 전 웅크리고 내려와서 눌린다."""
    def g(t):
        z = s = 0
        for i in range(n):
            u = t-t0-i*gap; z += 4*h*(u/d)*(1-u/d) if 0 < u < d else 0; s += -.1*bump((u+.14)/.16)+.07*bump(u/d)-.12*bump((u-d)/.16)
        return dict(z=z, sq=s)
    return g
def nod(ts, a=14, w=.3): return lambda t: dict(hu=-sum(a*bump((t-q)/w) for q in ts))
def noo(t0, t1, a=16, hz=13): return lambda t: dict(ht=a*math.sin((t-t0)*hz)*min(1, (t-t0)*6, (t1-t)*6)) if t0 < t < t1 else {}
def sway(a=4, hz=2.4, k='roll', ph=0): return lambda t: {k: a*math.sin(t*hz+ph)}
def puls(ts, w=.3, **v): return lambda t: {k: sum(x*bump((t-q)/w) for q in ts) for k, x in v.items()}
def jolt(t0, x=.1, d=.5): return lambda t: dict(x=x*math.exp(-(t-t0)*8)*math.sin((t-t0)*40)) if t0 < t < t0+d else {}
M0, A0, S0, F0 = T.M0, T.A0, T.S0, T.F0

class C3:
    """컷 하나."""
    def __init__(s, k, prev=None, bare=False):
        for q in WHO.values(): q.clear()
        REC.clear(); MEN.clear(); s.k, s.i = k, k+1; s.name, s.line, _ = Q.N[k]; s.nth = sum(q[0] == s.name for q in Q.N[:k]); s.D = Q.dur(k); s.a, s.z = 0, s.D-.1; s.x = dict(who=''); s.hold = False
        (SC.get(s.name) or T.G[s.name])(); s.R = {n: list(v) for n, v in REC.items()}; s.M, s.A, s.S, s.F, s.K, s.W = [list(WHO[n]) for n in ('Mole', 'Ant', 'Speaker', 'SofaC', 'Sneaker', 'Radio')]; s.men = list(MEN)
        s.N = next((m for m in s.M if not m.boss), None); s.B = next((m for m in s.M if m.boss), None)
        s.fs, s.ov, s.lay, s.wk, s.sh, s.delay, s.sfx, s.hits, s.mth, s.hap, s.runs, s.grow, s.gusts, s.eyes_ = [], {}, {}, {}, {}, {}, [], [], {}, {}, {}, {}, [], {}
        s.free = []; s.fitt = None; s.pan = None; s.expk = None; s.fit = True; s.rayt, s.rayz = .3, 99; s.dir = 1; s.spv = 9; s.conf_ = 1; s.swa = .035; s.prev = prev or {}; s.noexp = False
        for p in s.M+s.A:
            if p.mouth == 'open' and s.name not in WOW and not p.p['mo'] > 1: p.pose(mouth='grin' if p not in s.M or not p.boss else 'flat')
        s.tops = [o for o in bpy.data.objects if o.parent is None and o.type != 'CAMERA']
        if bare: return
        if s.name in ('e1', 'e2', 'e6', 'f1', 'f2'): s.r('outsign').location.x += .32      # 팻말이 화면 끝에 반만 걸리지 않게
        if s.name == 'e9': T.part(T.kids(s.r('outsign')), False)
        MV[s.name](s) if s.name in MV else None; s.posed = {id(p): dict(p.p) for p in s.M}; s.auto()
    # 찾기
    def r(s, n, i=0): return s.R[n][i]['r']
    def near(s, x, y, z): return min(s.tops, key=lambda o: (o.location-Vector((x, y, z))).length)
    def font(s, w, i=0): return [o for o in bpy.data.objects if o.type == 'FONT' and o.data.body == w][i]
    def at(s, w, d=0):
        """그 말이 시작하는 시각"""
        q = s.line[:s.line.index(w)]; return .118*Q.syl(q)+.16*q.count(',')+.216*sum(q.count(v) for v in '.?!…')+d
    # 넣기
    def snd(s, t, k): s.sfx.append((round(max(0, t), 2), k))
    def hit(s, t, k='t', g=.06): s.hits.append((t, g)); k and s.snd(t, k)
    def key(s, p, keys): s.ov[p] = keys
    def plus(s, p, *f): [s.lay.setdefault(q, []).extend(f) for q in (p if isinstance(p, (list, tuple)) else [p])]
    def walk(s, p, *w, hz=14): s.wk[p] = (w, hz)
    def shake(s, p, *w): s.sh[p] = w
    def mouth(s, p, *m): s.mth[p] = m
    def smile(s, p, *m): s.hap[p] = m
    off = MM.C.off; manf = MM.C.manf
    def run(s, A, v=4, lo=-5.5, hi=5.5):
        for a in A: s.runs[a] = (v, lo, hi)
    def loose(s, o, t, hw, hh):
        """나중에 화면 안쪽으로 밀어 넣을 글자판"""
        P = empty(); o.parent = P; s.free.append((o, P, t, hw, hh))
    def ground(s): return [p for p in s.M+s.A if p.p['z'] < .25]
    def gust(s, t, g=.4): s.gusts.append((t, g))
    def auto(s):
        D = s.D; kind = {}
        for j, p in enumerate(s.M): s.fs.append(s.body(p, M0, j, s.prev.get('B' if p.boss else 'N')))
        for j, p in enumerate(s.A): s.fs.append(s.body(p, A0, j+3, None))
        for p in s.S: s.fs.append(s.speak(p))
        for p in s.F: s.fs.append(s.sofa(p))
        for p in s.K: s.fs.append(s.foot(p))
        for p in s.W: s.fs.append(s.radio(p))
        for m in s.men: s.fs.append(s.manf(m))
        for q in s.R.get('speed', ()):
            for o in q['new']:
                L = o.location.copy(); v = s.spv*random.Random(o.name).uniform(.8, 1.3); s.fs.append(lambda t, o=o, L=L, v=v: setattr(o.location, 'x', (L.x-s.dir*v*t+5.5) % 11-5.5))
        for q in s.R.get('confetti', ()):
            for o in q['new']:
                u = random.Random(o.name).random(); L = o.location.copy(); e = o.rotation_euler.copy()
                def cf(t, o=o, L=L, u=u, e=e): z = L.z+1.2*s.conf_-(.8+.7*u)*t*s.conf_; o.location = (L.x+.15*math.sin(t*3+u*6), L.y, .03 if z < .03 else z); w = min(t, (L.z+1.2)/(.8+.7*u)) if s.conf_ else 0; o.rotation_euler = (e.x+4*u*w, e.y+5*w, e.z)
                s.fs.append(cf)
        for q in s.R.get('rays', ()):
            for i, o in enumerate(q['new']):
                S = o.scale.copy(); s.fs.append(lambda t, o=o, S=S, i=i: (setattr(o, 'hide_render', not s.rayt <= t < s.rayz), setattr(o, 'scale', S*max(.01, bk((t-s.rayt)/.25)*(1+.25*math.sin(t*9+i*1.7))))))
        s.grass(); s.lens()
    def grass(s):
        """풀은 바람에 눕고 일어난다(기울이기만 해서 가볍다). c.grow[물체] = 자란 정도 함수"""
        for j, o in enumerate([o for q in s.R.get('grassm', ()) for o in q['new']]):
            e = empty(); o.parent = e; g = s.grow.get(o)
            def f(t, o=o, j=j, g=g):
                a = s.swa*(math.sin(t*1.7+j*.9)+.5*math.sin(t*3.1+j)); w = sum(k*math.exp(-(t-h)*3)*math.cos((t-h)*9+j*.3) for h, k in s.gusts if t >= h); M = Matrix.Identity(4); M[0][2] = a+w; M[1][2] = a*.3+w*.4; M[2][2] = max(.001, g(t)) if g else 1; o.matrix_parent_inverse = M
            s.fs.append(f)
    def body(s, p, base, j, S):
        T_ = dict(p.p); r = track(s.ov.get(p) or [(0, {})], T_); d = s.delay.get(p, .03+.05*(j % 4)); ph = j*.83+s.i*.37; lay = s.lay.get(p, ()); wk, hz = s.wk.get(p, ((), 14)); sh = s.sh.get(p, ()); mole = p in s.M; rm, rh = p.mouth, p.happy; run = s.runs.get(p); party = mole and p.helm and any(q['a'][0] is p for q in s.R.get('conehead', ())); d0 = [(f, f.location.copy()) for f in p.feet] if mole else 0; am = 1 if mole else .6
        def f(t):
            q = sample(r, t); u = t-d
            if S and u < .4:
                w = bk(u/.4) if u > 0 else 0
                for e in EXPM: q[e] = S[e]+(q[e]-S[e])*w
            if 'sq' in q: q['sq'] *= 1-.07*bump((u+.03)/.17)+.045*bump((u-.14)/.26)+.008*math.sin(t*3.4+ph)
            else: q['k'] *= 1+.05*bump((u-.1)/.3)
            q['ht'] += am*(2.6*math.sin(t*1.3+ph)); q['hr'] += am*1.8*math.sin(t*1.9+ph*2); q['bow'] += .8*math.sin(t*2.2+ph); q['px'] += .12*math.copysign(1, math.sin(t*2.1+ph))*am
            for g in lay:
                for a, v in g(t).items():
                    if a in q: q[a] += v
            if t > .5 and q['eo'] > .3 and (t+ph) % 2.7 < .11: q['eo'] = 0
            st = 0; on = any(a <= t < b for a, b in wk)
            if on or run:
                st = math.sin(t*hz+ph*3); q['z'] += .06*abs(math.cos(t*hz+ph*3))
                if mole: q['roll'] += 5*st; q['lf'] += 26*st; q['rf'] -= 26*st
                else: q['run'] = 42*st; q['lf'] += 30*st; q['bow'] += 4
            elif not mole: q['run'] = T_['run']*.0
            if run: v, lo, hi = run; q['x'] = lo+(q['x']-lo+v*(.85+.3*((ph*7) % 1))*t) % (hi-lo)
            if any(a <= t < b for a, b in sh): q['x'] += .022*math.sin(t*75+ph)
            m, h = rm, rh
            for a, v in s.mth.get(p, ()): m = v if t >= a else m
            for a, v in s.hap.get(p, ()): h = v if t >= a else h
            q['eo'] = max(0, q['eo'])
            for k in 'lr':      # 팔을 번쩍 들면 머리 뒤로 숨지 않게 바깥으로 벌린다
                if q[k+'f'] > 100 and q.get(k+'b', 0) <= 32: q[k+'o'] += (-36-q[k+'o'])*min(1, (q[k+'f']-100)/35)
            p.pose(mouth=m, happy=h, **q)
            if mole and p.helm and not party:      # 눈썹은 안전모 챙 바로 아래에, 표정이 셀 때만
                z = p.helm.location.z-.075; b = abs(q['br']) > 7
                for o, _ in p.brows: o.hide_render = not b; o.location.z = z; o.location.y = -.435
            if mole and st:
                for (o, l), k in zip(d0, (1, -1)): o.location.y += .2*st*k; o.location.z += .12*max(0, st*k)
        return f
    def speak(s, p):
        """스피커: 말소리에 맞춰 울린다. siren 이 켜진 그림이면 경광등이 깜빡인다."""
        T_ = dict(p.p); r = track(s.ov.get(p) or [(0, {})], T_); lay = s.lay.get(p, ())
        def f(t):
            q = sample(r, t); v = abs(math.sin(t*11))*(.6+.4*math.sin(t*29)) if t < s.z and s.line else 0; q['mo'] = q['mo']*(.35+.85*max(0, v)); q['tilt'] += 1.2*math.sin(t*2.1); q['roll'] += 1.6*math.sin(t*2.7+1); q['k'] *= 1+.018*max(0, v)
            for g in lay:
                for a, x in g(t).items(): q[a] += x
            if q['siren'] > .1: q['siren'] = 1 if math.sin(t*14) > -.2 else 0
            if q['eo'] > .3 and (t+.7) % 2.6 < .1: q['eo'] = 0
            p.pose(**q)
        return f
    def sofa(s, p):
        r = track(s.ov.get(p) or [(0, {})], dict(p.p)); lay = s.lay.get(p, ()); rm = p.mouth
        def f(t):
            q = sample(r, t); q['lean'] += 1.6*math.sin(t*1.9); q['k'] *= 1+.006*math.sin(t*2.4)
            for g in lay:
                for a, x in g(t).items(): q[a] = q.get(a, 0)+x
            if (t+.4) % 2.4 < .12: q['eo'] = 0
            p.pose(**({'mouth': rm} if p.face else {}), **q)
        return f
    def foot(s, p):
        r = track(s.ov.get(p) or [(0, {})], dict(p.p)); return lambda t: p.pose(**sample(r, t))
    def radio(s, p):
        r = track(s.ov.get(p) or [(0, {})], dict(p.p)); lay = s.lay.get(p, ()); re = p.eyes
        def f(t):
            q = sample(r, t); q['ant'] += 5*math.sin(t*5); q['roll'] += 1.5*math.sin(t*2.3)
            for g in lay:
                for a, x in g(t).items(): q[a] += x
            e = re
            for a, v in s.eyes_.get(p, ()): e = v if t >= a else e
            if e == 'happy' and (t+.3) % 2.5 < .1: e = 'flat'
            p.pose(eyes=e, **q)
        return f
    # ── 카메라 ──
    def tips(s):
        """화면 위로 잘리면 안 되는 점들"""
        P = []
        for m in s.M: h = 1.32 if any(q['a'][0] is m for q in s.R.get('conehead', ())) else .98 if m.helm else .74; P.append(m.head.matrix_world@Vector((0, 0, h)))
        P += [a.head.matrix_world@Vector((0, 0, .6)) for a in s.A if a.p['k'] > 1.4]+[p.body.matrix_world@Vector((x, 0, .98)) for p in s.S for x in (-.4, .4)]+[p.back.matrix_world@Vector((0, 0, 1.1)) for p in s.F]+[m.head.matrix_world@Vector((0, 0, .93)) for m in s.men]+[w.root.matrix_world@Vector((-.1, 0, 1.3)) for w in s.W]
        for q in s.R.get('board', ()): P += [q['r'].matrix_world@Vector((x, 0, .78)) for x in (-1.45, 1.45)]
        fr = {q for o, *_ in s.free if o.type != 'FONT' for q in T.kids(o)}
        for o in bpy.data.objects:
            if o.type == 'FONT' and o not in fr and o.data.size > .13 and not o.hide_render and o.matrix_world.to_scale().x > .3: P += [o.matrix_world@Vector(b) for b in o.bound_box]
        return P
    def ndc(s, v):
        cam = bpy.context.scene.camera; q = cam.matrix_world.inverted()@v
        if q.z > -.3: return None
        k = cam.data.lens/36; return .5+k*q.x/-q.z, .5+(k*q.y/-q.z-cam.data.shift_y)*16/9, -q.z
    def lens(s):
        cam = bpy.context.scene.camera; LK = LOOK[0]; L, e0 = cam.location.copy(), cam.rotation_euler.copy(); fw = e0.to_matrix(); v, rt = fw@Vector((0, 0, -1)), fw@Vector((1, 0, 0)); st = s.i % 3; g = (L-LK).length*.04; D = s.D
        pan = s.pan or [(0, [dict(f=-g), dict(f=-g*.3, r=-.13), dict(f=g*.9)][st]), (D, [dict(f=g), dict(f=g*.5, r=.13), dict(f=-g*.5)][st], 'io')]; r = track(pan, dict(f=0, r=0, u=0, o=0, w=0)); back = [0]
        def cf(t):
            p = sample(r, t); k = sum(w*math.exp(-(t-h)*7)*math.sin((t-h)*55) for h, w in s.hits if h <= t < h+.6); cam.location = L+v*(p['f']-back[0])+rt*p['r']+Vector((0, 0, p['u']+k)); cam.rotation_euler = (e0.x+k*.12, e0.y, e0.z)
            if p['o'] or p['w']: rz = Matrix.Rotation(R(p['o']), 4, 'Z'); cam.location = LK+rz@(cam.location-LK); m = rz@cam.rotation_euler.to_matrix().to_4x4()@Matrix.Rotation(R(p['w']), 4, 'Z'); cam.rotation_euler = m.to_euler()
        s.fs.append(cf)
        if s.fit:      # 머리·글자가 위로 잘리면 화면을 올리고, 그래도 모자라면 물러난다
            s0 = cam.data.shift_y; lim = .11
            for _ in range(4):
                top = 0
                for t in s.fitt or (D*.35, D*.55, D*.75, D*.97):
                    [f(t) for f in s.fs]; bpy.context.view_layer.update(); top = max([top]+[q[1] for q in map(s.ndc, s.tips()) if q and -.05 < q[0] < 1.05 and q[1] < 1.6])
                if top <= .965: break
                sh = min(lim-(cam.data.shift_y-s0), (top-.95)*9/16); cam.data.shift_y += sh; top -= sh*16/9
                if top > .965: back[0] += (top-.95)*(L-LK).length*.9
            s.back = back[0]
        for o, P, t0, hw, hh in s.free:
            for _ in range(3):
                dx = dz = 0
                for t in (min(t0+.35, D-.04), (t0+D)/2, D-.04):
                    [f(t) for f in s.fs]; bpy.context.view_layer.update(); q = [s.ndc(o.matrix_world@Vector((a*hw, 0, b*hh) if o.type != 'FONT' else (a*hw, b*hh, 0))) for a in (-1, 1) for b in (-1, 1)]
                    if not all(q): continue
                    m = q[0][2]*36/cam.data.lens; L_, H_, B_, T_ = min(a[0] for a in q), max(a[0] for a in q), min(a[1] for a in q), max(a[1] for a in q); dx = max(dx, (.015-L_)*m) if L_ < .015 else min(dx, (.985-H_)*m) if H_ > .985 else dx; dz = min(dz, (.975-T_)*m*9/16) if T_ > .975 else dz
                P.location.x += dx; P.location.z += dz
                if not dx and not dz: break
        ek = track(s.expk or [(0, {})], dict(e=s.base())); vs = bpy.context.scene.view_settings; s.fs.append(lambda t: setattr(vs, 'exposure', sample(ek, t)['e']))
    def base(s):
        import inspect; src = inspect.getsource(SC.get(s.name) or T.G[s.name]); return .75 if "lit('night')" in src else .3 if "lit('red')" in src else .15 if "lit('dusk')" in src else 0

# ───────── 자주 쓰는 사건 ─────────
def card(c, w, x, z, t, bg='#D8322F', fg='#FFFFFF', size=.24, wd=None, rot=0, y=None):
    """말에 맞춰 튀어나오는 글자판"""
    e = sign(w, size, wd or size*(len(w)*.88+.7), size*1.9, bg, fg, None, (x, -.6 if y is None else y, z), (0, rot, 0)); c.loose(e, t, (wd or size*(len(w)*.88+.7))/2, size*.95); c.off(e, [(0, {'k': 0}), (t, {'k': 0}), (t+.25, {'k': 1}, 'back'), (c.D, {'dz': .05})]); c.snd(t, 'p'); return e
def flip(c, o, seq, snd='c'):
    """전광판 숫자가 철컥 넘어간다. seq = [(0,'처음'), (초,'다음') …]"""
    S = o.scale.copy(); [c.snd(t, snd) for t, _ in seq[1:] if snd]
    def f(u):
        w = [x for t, x in seq if t <= u][-1]
        if o.data.body != w: o.data.body = w
        k = min([1]+[abs(u-t)/.09 for t, _ in seq[1:]]); b = max([0]+[bump((u-t-.05)/.25) for t, _ in seq[1:]]); o.scale = (S.x*(1+.12*b), S.y*max(.04, k)*(1+.2*b), S.z)
    c.fs.append(f)
def nums(c, i=0): return [o for o in c.r('board', i).children if o.type == 'FONT'][1]
def dig(c, p, t0=0, t1=None, per=.5, snd=True, dirt=True, off=0):
    """삽질. 내리꽂고 퍼 올릴 때마다 흙이 튄다."""
    t1 = t1 or c.D; n = max(1, int((t1-t0-off)/per))
    def g(t): u = ((t-t0-off)/per) % 1 if t0+off <= t < t0+off+n*per else 0; a = math.sin(2*math.pi*u); return dict(bow=13*max(0, a)-7*max(0, -a), rf=-22*max(0, a)+34*max(0, -a), lf=-15*max(0, a)+20*max(0, -a), hu=-4*a)
    c.plus(p, g); a = R(p.p['turn']); k = p.p.get('k', 1); m = .75 if p in c.M else .5*k
    for i in range(n):
        t = t0+off+per*(i+.45)
        if snd: c.snd(t, 'r')
        if dirt: boom_(c, (p.p['x']+m*math.sin(a), p.p['y']-m*math.cos(a), .1), t, DIRT, 7, 2.2, .075, 1.1, seed=i*7+int(p.p['x']*10), life=.6)
def heart(par=None, loc=(0, 0, 0), s=1, col='#FF4F6E', emit=.8):
    h = empty(par, loc); h.scale = (s,)*3; [ball(.1, col, h, (k*.065, 0, .05), emit=emit) for k in (-1, 1)]; q = cyl(.145, .2, col, h, (0, 0, -.06), (180, 0, 0), r2=.01, seg=16, emit=emit); q.scale.y = .6; return h
def sweat(c, p, t, side=1):
    """머리에서 튀는 땀방울"""
    for i in range(3):
        o = ball(.055, '#8FD8FF', None, (0, 0, 0), rough=.05); x0 = p.p['x']+side*.45; z0 = 1.5; a = .5+.35*i
        c.fs.append(lambda u, o=o, a=a: (setattr(o, 'hide_render', not t < u < t+.5), setattr(o, 'location', (x0+side*1.1*a*(u-t), p.p['y']-.35, z0+(1.5+a)*(u-t)-4.5*(u-t)**2))))
def mark(c, w, x, y, z, t, col='#FFD24A', size=.6, t1=None, rot=0):
    """머리 위 ? ! 표시"""
    o = text(w, size, col, None, (x, y, z), (90, rot, 0), emit=.9); c.loose(o, t, size*.3, size*.5); c.off(o, [(0, {'k': 0}), (t, {'k': 0}), (t+.2, {'k': 1}, 'back'), *([(t1, {}), (t1+.12, {'k': 0})] if t1 else [(c.D, {'dz': .06})])]); c.snd(t, 'p'); return o
def stomp(c, p, t, h=5, ease='lin', g=.2, dust=True, x=None, y=None, pre=None, hopper=True, post=()):
    """거대한 운동화가 쿵. 충격파·먼지·바람, 땅 위 모두가 튀어 오른다."""
    T_ = p.p; x, y = T_['x'] if x is None else x, T_['y'] if y is None else y; k = T_['k']
    c.key(p, [(0, {'z': T_['z']+h, 'tilt': 16}), (max(.01, t-.28), {}), (t, {'z': 0, 'tilt': 2}, 'lin'), (t+.1, {'tilt': -2}), (t+.3, {'tilt': 0}), *post]); c.hit(t, 'B', g); c.snd(t-.3, 'w'); c.gust(t, .45)
    wave(c, (x, y-.6*k, .06), t, '#FFFFFF', 3.6, d=.55, th=.06); wave(c, (x, y-.6*k, .06), t+.12, '#FFE9B8', 2.6, d=.5)
    if dust: puff(c, (x, y-.9*k, .1), t, 16, 2.4, '#D9C3A4', .34, up=.6, d=1.0); boom_(c, (x, y-1.0*k, .1), t, DIRT+('#6BC46A',), 26, 3.6, .09, 1.1, seed=4, life=1)
    if hopper: [c.plus(q, hop(t+.03+.02*(i % 4), .28)) for i, q in enumerate(c.ground())]
def manmove(c, m, keys, walk=(), hz=13):
    """간신 몸 전체 이동. x y z turn rx roll"""
    e = m.root.rotation_euler; r = track(keys, dict(x=m.root.location.x, y=m.root.location.y, z=m.root.location.z, turn=math.degrees(e.z), rx=math.degrees(e.x), roll=math.degrees(e.y)))
    def f(t): p = sample(r, t); w = any(a <= t < b for a, b in walk); s_ = math.sin(t*hz) if w else 0; m.root.location = (p['x'], p['y'], p['z']+(.05*abs(math.cos(t*hz)) if w else 0)); m.root.rotation_euler = (R(p['rx']), R(p['roll']+5*s_), R(p['turn']))
    c.fs.append(f)
def scaleto(c, o, piv, kx, ky, kz):
    """기준점 piv 를 두고 늘어나기. kx ky kz = t → 배율"""
    L, S = o.location.copy(), o.scale.copy(); P = Vector(piv)
    def f(t): a = [max(.001, q(t)) for q in (kx, ky, kz)]; o.scale = (S.x*a[0], S.y*a[1], S.z*a[2]); o.location = [P[i]+(L[i]-P[i])*a[i] for i in range(3)]
    c.fs.append(f)
one = lambda t: 1
def ramp(t0, t1, a=0, b=1, e=eio): return lambda t: a+(b-a)*e((t-t0)/max(.01, t1-t0))
def wrong(c):
    """검사용: 화면 밖으로 잘린 글자와 머리"""
    bad = []
    for t in (c.D*.6, c.D*.95):
        [f(t) for f in c.fs]; bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o.type == 'FONT' and o.data.size > .13 and not o.hide_render and o.matrix_world.to_scale().x > .3:
                q = [c.ndc(o.matrix_world@Vector(b)) for b in o.bound_box]
                if all(q) and any(-.0 > a[0] or a[0] > 1 or a[1] > 1 or a[1] < .2 for a in q) and any(0 < a[0] < 1 and 0 < a[1] < 1 for a in q): bad.append((round(t, 1), o.data.body, [round(v, 2) for v in (min(a[0] for a in q), max(a[0] for a in q), min(a[1] for a in q), max(a[1] for a in q))]))
        for m in c.M:
            q = c.ndc(m.head.matrix_world@Vector((0, 0, .75)))
            if q and not (0 < q[0] < 1 and .25 < q[1] < 1): bad.append((round(t, 1), '소장' if m.boss else '신입', [round(v, 2) for v in q[:2]]))
    return bad
import v2_mv3      # 컷별 동작
