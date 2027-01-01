"""1편 v2 움직임. 스토리보드 장면(v2_ep1.py)을 그대로 세우고 그 위에 동작을 얹는다.
  python v2_move.py info                              동작표(소리 시각, 이어질 자세)를 만든다. 먼저 한 번.
  GT=1 python v2_move.py <폴더> <i/n> [w h spp]       n 개로 나눠 i 번째 몫을 그린다(0부터). ONLY=3,60 은 그 컷만.
기본 동작: 앞 컷의 표정·팔에서 이어서 시작 → 살짝 웅크림 → 이번 자세로 튕겨 나옴 → 숨쉬기·눈 깜빡임·말하기.
특별한 컷은 아래 @mv('이름') 함수에서 동작을 바꾼다."""
import sys, os, json, math, random, inspect, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim, v2_ep1 as E
from anim import *
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(f'{HERE}/../../ganshin/v2/ep1_board.json')); INFO = f'{HERE}/../../ganshin/v2/ep1_move.json'
POPS = {'드르렁', '드르렁?', '드르렁...', '쾅', '쿵', '탁', '뽁', '두둥!', '착', '툭', '풀썩', 'z', 'Z', '?', '망신 감지!', '망신 발생!!', '내일부터...'}
EXP = ('eo', 'ex', 'ey', 'br', 'bh', 'mc', 'mw', 'lf', 'lo', 'lb', 'rf', 'ro', 'rb', 'bow', 'roll')
HOLD = re.compile(r'(pen|leaf|phone|mail3|scanner|panel|hand_hold)\(')
WHO = {'계획표': ('Plan', 'Note'), '다이어리': ('Diary',), '회원권': ('Card',), '러닝머신': ('Tread',), '알람시계': ('Alarm',), '경비원': ('Guard',), '소파': ('Sofa',), '미래 계획표': ('Plan',), '동생': ('Diary',), '미래 상자': ('Crate',), '간신': ('Crate',)}
pan_up = {137: (.3, -1.0), 136: (.2, -.3), 40: (.06, -1.35), 42: (.1, -.75), 125: (.12, -.75), 124: (.1, 0), 81: (.24, -.5), 90: (.1, -.35), 103: (.24, -.9), 105: (.24, -.9), 108: (.2, -.6), 112: (.24, -.9), 61: (.08, -.2), 24: (.1, -.3), 58: (.05, -.3)}
MV = {}; AFTER = {50}; NARR = [False]      # 내레이션판이면 True: 물건은 입을 다물고 간신만 말한다
def mv(n): return lambda f: MV.__setitem__(n, f)
INK_ = '#17181C'
def times(x):
    """대사가 시작하는 시각과 끝나는 시각."""
    D = x['sec']; n = len([c for c in x['line'] if c.isalnum()])
    if not n: return D, D
    sp = max(.7, .115*n+.25); a = .2 if x['cut'] in AFTER else max(.12, D-sp-.25); return a, min(D-.05, a+sp)
REC = dict(p=[], b=[], m=[], conf=[])
_pi = E.Prop.__init__
def pi(s, *a, **k): _pi(s, *a, **k); REC['p'].append(s)
E.Prop.__init__ = pi; _ai, _ow, _cf = E.ai, E.owner, E.confetti
def ai2(*a, **k): b = _ai(*a, **k); REC['b'].append(b); return b
def ow2(*a, **k):
    f = E.kit.Man.face if hasattr(E, 'kit') else kit.Man.face; box_ = []
    def face(s, m): q = set(bpy.data.objects); f(s, m); box_.extend(set(bpy.data.objects)-q)
    kit.Man.face = face
    try: m = _ow(*a, **k)
    finally: kit.Man.face = f
    m.rest_ = [o for o in box_ if abs(o.location.z-.12) < .03]; q = set(bpy.data.objects); f(m, 'open'); m.open_ = [o for o in set(bpy.data.objects)-q if abs(o.location.z-.11) < .03]; [bpy.data.objects.remove(o) for o in set(bpy.data.objects)-q-set(m.open_)]; REC['m'].append(m); return m
def cf2(*a, **k): q = set(bpy.data.objects); r = _cf(*a, **k); REC['conf'] = list(set(bpy.data.objects)-q); return r
E.ai, E.owner, E.confetti = ai2, ow2, cf2; _cam = E.cam; LOOK = [None]
def cam2(loc, look, *a, **k): LOOK[0] = Vector(look); return _cam(loc, look, *a, **k)
E.cam = cam2
class C:
    """컷 하나를 세우고 동작을 모은다."""
    def __init__(s, i, prev):
        for k in REC: REC[k] = []
        s.x = B[i-1]; s.i = i; s.name = E.NAMES[i-1]; s.D = s.x['sec']; s.a, s.z = times(s.x); E.crate_state(s.name); E.FNS[s.name]()
        s.P, s.B, s.M, s.conf = REC['p'], REC['b'], REC['m'], REC['conf']; s.fs, s.ov, s.skip, s.delay, s.bot, s.sfx, s.hits, s.pan, s.popt, s.expk = [], {}, set(), {}, {}, [], [], None, {}, None
        s.tops = [o for o in bpy.data.objects if o.parent is None and o.type != 'CAMERA']; s.hold = bool(HOLD.search(inspect.getsource(E.FNS[s.name]))); s.prev = prev
        w = s.x['who']; names = WHO.get(w, ()); c = [p for p in s.P if type(p).__name__ in names]
        if w in ('미래 계획표', '동생'): c = [p for p in c if p.dusty]
        elif w in ('계획표', '다이어리'): c = [p for p in c if not getattr(p, 'dusty', False)]
        elif w == '미래 상자': c = [p for p in c if p.old]
        elif w == '간신': c = [] if s.M else [p for p in c if not p.old]
        s.say = set(s.P) if w == '전부' else {c[1] if w == '동생' and len(c) > 1 and i != 69 else c[-1]} if c else set()
        if w == '동생' and i == 67: s.say = set(c)
        s.posed = {id(p): dict(p.p) for p in s.P}
        if NARR[0]:
            for p in s.P:
                if type(p).__name__ in WHO.get(s.x.get('ow'), ()): s.posed[id(p)]['mo'] = min(.06, p.p['mo']); p.p['mo'] = s.posed[id(p)]['mo']
        s.pin = {p: p.root.location-Vector((p.p['x'], p.p['y'], p.p['z'])) for p in s.P if p.root.parent}
        if s.name in MV: MV[s.name](s)
        s.auto()
    def one(s, n, k=0): return [p for p in s.P if type(p).__name__ == n][k]
    def near(s, x, y, z): return min(s.tops, key=lambda o: (o.location-Vector((x, y, z))).length)
    def snd(s, t, k): s.sfx.append((round(t, 2), k))
    def hit(s, t, k='t', g=.06): s.hits.append((t, g)); s.snd(t, k)
    def key(s, p, keys, walk=(), shake=()): s.ov[p] = (keys, walk, shake)
    def off(s, o, keys, spin=None):
        """물체 하나를 지금 자리 기준으로: dx dy dz 이동, da db dc 회전, k 크기 배율."""
        L, r0, s0 = o.location.copy(), o.rotation_euler.copy(), o.scale.copy(); r = track(keys, dict(dx=0, dy=0, dz=0, da=0, db=0, dc=0, k=1)); eu = o.rotation_mode != 'QUATERNION'
        def f(t):
            p = sample(r, t); o.location = L+Vector((p['dx'], p['dy'], p['dz'])); o.scale = s0*max(.001, p['k'])
            if eu: o.rotation_euler = (r0.x+R(p['da']), r0.y+R(p['db']), r0.z+R(p['dc']))
        s.fs.append(f)
    def auto(s):
        D, a, z = s.D, s.a, s.z; cnt = {}
        for j, p in enumerate(s.P):
            n = type(p).__name__+('o' if getattr(p, 'dusty', False) or getattr(p, 'old', False) else ''); k = cnt.get(n, 0); cnt[n] = k+1
            if p in s.skip: continue
            T = s.posed[id(p)]; say = p in s.say; q = (s.prev.get(n) or [None])[min(k, len(s.prev.get(n) or [0])-1)]
            S = {**T, **({} if not q and n.endswith('o') else {e: (q[e] if q else E.D0.get(e, 0)) for e in EXP if e in T})}
            if s.hold or T['gl']: S.update({e: T[e] for e in ('lf', 'lo', 'lb', 'rf', 'ro', 'rb', 'bow', 'roll')})
            d = s.delay.get(p, .05+.09*(j % 4)) if not say else min(s.delay.get(p, .05), max(.0, a-.3)); mid = d+.42
            keys = [(0, S), (d, S), (d+.13, {'sq': T['sq']*.93, 'bow': S['bow']+4}), (mid, {**{e: T[e] for e in EXP if e in T}, 'sq': T['sq']*1.03}, 'back'), (mid+.16, {'sq': T['sq']})]
            if D > 2.2: g = 1 if j % 2 else -1; keys += [(mid+.5, {}), (min(D, mid+1.1), {'turn': T['turn']+4*g, 'roll': T['roll']-2*g}), (max(mid+1.2, D-.1), {'turn': T['turn']-2*g, 'roll': T['roll']+g})]
            walk = shake = ()
            if p in s.ov: kk, walk, shake = s.ov[p]; keys = kk
            s.fs.append(s.prop(p, T, keys, say, walk, shake, j))
        for j, b in enumerate(s.B): s.fs.append(s.botf(b, s.x['who'] == 'A' and j == 0, s.bot.get(b), j))
        for m in s.M:
            if m not in s.skip: s.fs.append(s.manf(m))
        for o in s.tops:
            if o.type == 'FONT' and o.data.body in POPS:
                t0 = s.popt.get(o.data.body, .35 if o.data.body != 'Z' else .7); s.off(o, [(0, {'k': 0}), (t0, {'k': 0}), (t0+.2, {'k': 1}, 'back'), (D, {'dz': .08, 'k': 1.05})])
        for o in s.conf: u = random.Random(o.name).random(); s.off(o, [(0, {'dz': 1.5+u, 'db': -400*u}), (D, {'dz': -.7-u, 'db': 400*u}, 'lin')])
        cam = bpy.context.scene.camera; LK = LOOK[0]; L, e0 = cam.location.copy(), cam.rotation_euler.copy(); fw = cam.matrix_world.to_3x3() if 0 else e0.to_matrix(); v, rt = fw@Vector((0, 0, -1)), fw@Vector((1, 0, 0)); st = s.i % 3; g = L.length*.045
        pan = s.pan or [(0, [dict(f=-g), dict(f=-g*.3, r=-.14), dict(f=g*.7)][st]), (D, [dict(f=g), dict(f=g*.4, r=.14), dict(f=-g*.5)][st], 'io')]; uu, ff = pan_up.get(s.i, (0, 0)); r = track(pan, dict(f=0, r=0, u=0, o=0, w=0))
        def cf(t):
            p = sample(r, t); k = sum(w*math.exp(-(t-h)*7)*math.sin((t-h)*55) for h, w in s.hits if h <= t < h+.6); cam.location = L+v*(p['f']+ff)+rt*p['r']+Vector((0, 0, p['u']+uu+k)); cam.rotation_euler = (e0.x+k*.12, e0.y, e0.z)
            if p['o'] or p['w']: rz = Matrix.Rotation(R(p['o']), 4, 'Z'); cam.location = LK+rz@(cam.location-LK); m = rz@cam.rotation_euler.to_matrix().to_4x4()@Matrix.Rotation(R(p['w']), 4, 'Z'); cam.rotation_euler = m.to_euler()
        s.fs.append(cf); nm = s.i; ex = 1.2 if 65 <= nm <= 71 or nm == 75 else .75 if 64 <= nm <= 77 else .3 if 78 <= nm <= 123 else .25 if 34 <= nm <= 51 else 0; ek = track(s.expk or [(0, {})], dict(e=ex)); vs = bpy.context.scene.view_settings; s.fs.append(lambda t: setattr(vs, 'exposure', sample(ek, t)['e']))
    def prop(s, p, T, keys, say, walk, shake, j):
        r = track(keys, T); a, z = s.a, s.z; big = type(p).__name__ in ('Crate', 'Sofa'); ph = j*.83+s.i*.37
        def f(t):
            q = sample(r, t); on = say and a <= t < z
            if say and not big: q['mo'] = max(0, .55+.5*math.sin(t*23+ph)+.3*math.sin(t*37)) if on else min(q['mo'], .08)
            if on:
                w = 2.5 if s.hold else 7; q['bow'] += 2.5*math.sin(t*11); q['lf'] += w*math.sin(t*9); q['rf'] -= w*math.sin(t*9); q['roll'] += 1.5*math.sin(t*6)
                if big: q['sq'] *= 1+.022*math.sin(t*16)
                if type(p).__name__ == 'Sofa': q['mo'] = max(0, .5+.5*math.sin(t*21))
            q['sq'] *= 1+.007*math.sin(t*3.4+ph); q['bow'] += .7*math.sin(t*2.2+ph)
            if t > .5 and q['eo'] > .3 and (t+ph) % 2.9 < .11: q['eo'] = 0
            if any(u <= t < w for u, w in walk): q['st'] = math.sin(t*15+ph); q['z'] += .05*abs(math.cos(t*15+ph)); q['roll'] += 4*math.sin(t*15+ph)
            if any(u <= t < w for u, w in shake): q['x'] += .025*math.sin(t*75)
            p.pose(**q)
            if p in s.pin: p.root.location += s.pin[p]      # 남의 몸에 꽂힌 쪽지
            if hasattr(p, 'cl'): p.cl.rotation_euler.y = R(3*math.sin(t*4))
        return f
    def botf(s, b, say, sp, j):
        L, r0, h0, hz = b.root.location.copy(), b.root.rotation_euler.copy(), b.head.rotation_euler.copy(), b.head.location.z; A = {k: o.rotation_euler.copy() for k, (o, x) in b.arms.items()}; eyes = [(o, o.scale.copy()) for o in b.head.children if abs(abs(o.location.x)-.16) < .01 and o.location.y < -.3]; a, z = s.a, s.z; hold = s.hold; mth = [(o, o.scale.copy()) for o in b.head.children if abs(o.location.x) < .01 and abs(o.location.z-.2) < .01]
        def f(t):
            on = say and a <= t < z; u = bk((t-.08)/.4); w = .25+.75*u; q = sp(t) if sp else {}
            b.head.rotation_euler = (h0.x*w+R((4*math.sin(t*12) if on else 0)+q.get('hu', 0)), h0.y*w+R(2.5*math.sin(t*8) if on else 1.2*math.sin(t*2)), h0.z*w+R(q.get('ht', 0))); b.head.location.z = hz+(.03*abs(math.sin(t*12)) if on else .012*math.sin(t*3)); b.root.location = L+Vector((q.get('dx', 0), q.get('dy', 0), q.get('dz', 0))); b.root.rotation_euler = (r0.x, r0.y, r0.z+R(q.get('tr', 0)))
            v = 1 if hold else w; g = R((2 if hold else 6)*math.sin(t*9)) if on else 0
            for k, (o, x) in b.arms.items(): e = A[k]; c = 1 if k == 'l' else -1; o.rotation_euler = (e.x*v+g*c+R(q.get(k+'f', 0)), e.y*v, e.z)
            bl = .1 if t > .5 and (t+1.1+s.i*.4) % 3.1 < .11 else 1
            for o, c in eyes: o.scale = (c.x, c.y, c.z*bl)
            for o, c in mth: v = max(0, .5+.5*math.sin(t*23)+.3*math.sin(t*37)) if on else 0; o.scale = (c.x*(1-.15*v), c.y, c.z*(1+3.2*v))      # 말할 때 입이 열린다
        return f
    def manf(s, m):
        y0, b0, h0 = m.body.location.z, m.body.rotation_euler.copy(), m.head.rotation_euler.copy(); A = {k: (sh.rotation_euler.copy(), el.rotation_euler.copy()) for k, (sh, el, x) in m.arms.items()}; say = NARR[0] or s.x['who'] == '간신'; a, z = (0, s.D-.15) if NARR[0] else (s.a, s.z); hk = track(getattr(m, 'hk', [(0, {})]), dict(h=0, t=0, aw=1))
        def f(t):
            q = sample(hk, t); on = say and a <= t < z; op = on and math.sin(t*23)+.6*math.sin(t*37) > -.35
            for o in m.rest_: o.hide_render = op
            for o in m.open_: o.hide_render = not op
            m.body.location.z = y0+(.02*abs(math.sin(t*11)) if on else .008*math.sin(t*3)); m.head.rotation_euler = (h0.x-R(q['h'])+(R(4*math.sin(t*13)) if on else 0), h0.y+(R(3*math.sin(t*7)) if on else 0), h0.z+R(q['t']))
            for k, (sh, el, x) in m.arms.items(): e, l = A[k]; w = q['aw']; sh.rotation_euler = (e.x*w, e.y*w, e.z*w); el.rotation_euler = l
        return f

# ───────────── 큰 효과 ─────────────
def wave(c, loc, t, col='#FFFFFF', R1=2.6, flat=True, d=.45, th=.05):
    """퍼져 나가는 충격파 고리."""
    o = E.torus_(1, th, col, None, loc, (90, 0, 0) if flat else (0, 0, 0), emit=2)
    def f(u): q = (u-t)/d; o.hide_render = not 0 <= q <= 1; g = .15+R1*out(q); o.scale = (g, max(.05, 1-q), g)
    c.fs.append(f)
def boom_(c, loc, t, cols, n=26, v=3.2, size=.1, up=1.0, g=7, seed=1, life=1.4):
    """사방으로 튀는 조각."""
    r = random.Random(seed+c.i); L = []
    for i in range(n): a = r.uniform(0, 6.283); w = v*r.uniform(.45, 1); k = size*r.uniform(.5, 1.3); L.append((box((k, k*.6, k*r.uniform(.6, 1.6)), cols[i % len(cols)], None, loc, bev=.01), Vector((math.cos(a)*w, -abs(math.sin(a))*w*.5, r.uniform(.3, 1)*v*up)), r.uniform(-9, 9)))
    b = Vector(loc)
    def f(u):
        q = u-t
        for o, w, s_ in L:
            o.hide_render = not 0 <= q < life
            if 0 <= q < life: z = b.z+w.z*q-g*q*q/2; o.location = (b.x+w.x*q, b.y+w.y*q, max(.04, z)); o.rotation_euler = (s_*q, s_*q*.7, 0); o.scale = (max(.01, 1-q/life),)*3
    c.fs.append(f)
def puff(c, loc, t, n=14, R1=1.3, col='#EDE6DA', k=.2, seed=2, d=.9, up=.3):
    """바닥에 퍼지는 먼지구름."""
    n, k = int(n*2.4), k*.5; r = random.Random(seed+c.i); L = [(ball(k*r.uniform(.5, 1.5), col, None, loc), r.uniform(0, 6.283), r.uniform(.6, 1), r.uniform(0, up)) for i in range(n)]
    def f(u):
        q = (u-t)/d
        for o, a, w, z in L: o.hide_render = not 0 <= q < 1; h = out(q)*R1*w; o.location = (loc[0]+math.cos(a)*h, loc[1]+math.sin(a)*h*.6, loc[2]+z*out(q)+.05); o.scale = (max(.01, math.sin(math.pi*min(1, q*.9+.1))),)*3
    c.fs.append(f)
def rays(c, x, y, z, t, col='#FFD24A', n=12, R1=3.6, emit=1.1, spin=40):
    """뒤에서 도는 빛살."""
    v, fa = [(0, 0, 0)], []
    for i in range(n): a = 2*math.pi*i/n; h = math.pi/n*.5; v += [(R1*math.cos(a-h), 0, R1*math.sin(a-h)), (R1*math.cos(a+h), 0, R1*math.sin(a+h))]; fa.append((0, 2*i+1, 2*i+2))
    me = bpy.data.meshes.new('ray'); me.from_pydata(v, [], fa); me.materials.append(mat(col, emit=emit)); o = link(bpy.data.objects.new('ray', me), None, (x, y, z))
    def f(u): o.hide_render = u < t; g = max(.01, bk((u-t)/.35)); o.scale = (g, 1, g); o.rotation_euler.y = R(spin*u)
    c.fs.append(f)
def trail(c, pos, t0, t1, cols=('#FFB02E', '#FF6A2A', '#F4F0E8', '#D9D4CC'), n=26, k=.16, seed=3):
    """지나간 자리에 남는 불꽃과 연기."""
    n, k = int(n*1.7), k*.55; r = random.Random(seed+c.i)
    for i in range(n):
        t = t0+(t1-t0)*i/n; j = Vector((r.uniform(-.13, .13), r.uniform(-.1, .1), r.uniform(-.13, .13))); fire = i % 2 == 0; o = ball(k*r.uniform(.7, 1.3), cols[r.randrange(2)+(0 if fire else 2)], None, (0, 0, -9), emit=2 if fire else 0)
        def f(u, o=o, t=t, j=j, d=.3 if fire else .75, fire=fire): q = (u-t)/d; o.hide_render = not 0 <= q < 1; o.location = Vector(pos(t))+j*(1+4*max(0, q))+Vector((0, 0, .35*max(0, q))); o.scale = (max(.01, (1-q) if fire else .4+1.3*math.sin(math.pi*min(1, max(0, q)))*1),)*3
        c.fs.append(f)
def siren(c, col=(1, .12, .08), e=420, hz=9):
    l = bpy.data.lights.new('sir', 'POINT'); l.color = col; l.shadow_soft_size = .4; o = link(bpy.data.objects.new('sir', l), None, (0, -1.5, 2.6)); c.fs.append(lambda t: (setattr(l, 'energy', e*max(0, math.sin(t*hz))), setattr(o.location, 'x', 2.2*math.sin(t*hz*.5))))
GOLD = ('#FFD24A', '#FFFFFF', '#FF8A3D'); CONF = ('#FFD24A', '#FF5A7A', '#4FC3FF', '#7BE08A', '#FFFFFF')
# ───────────── 특별한 컷 ─────────────
@mv('article')
def _(c):
    D = c.D; o = c.near(0, .6, 1.75); c.off(o, [(0, {'dz': -2.2, 'dc': -130}), (.6, {'dz': .12, 'dc': 0}, 'out'), (.8, {'dz': 0}), (D, {'db': 3})]); rays(c, 0, 1.6, 1.8, .5, '#4FC3FF', 14, 5.5, .8); wave(c, (0, .2, .04), .6, '#8FE3FF', 3.2)
    for w, t in (("5억+", .30), ("조회수", .22), ("하루 만에", .62), ("인생 전체를", .7), ("고치는 법", .78)): q = [x for x in bpy.data.objects if x.type == 'FONT' and x.data.body == w][0]; c.off(q, [(0, {'k': 0}), (D*t, {'k': 0}), (D*t+.25, {'k': 1}, 'back')]); c.snd(D*t, 'p')
    boom_(c, (0, .1, 2.2), D*.3, CONF, 30, 3.8, .08, .9, 5, 3, 1.8); c.hits = [(.95, .1), (D*.3, .1)]; c.pan = [(0, dict(f=-.8, u=-.5)), (1.0, dict(f=0, u=0), 'out'), (D*.58, dict(f=.3)), (D*.66, dict(f=1.0, u=-.1), 'out'), (D, dict(f=1.25, w=3))]; c.snd(.1, 'F')
@mv('tuesdays')
def _(c):
    q = sorted([o for o in c.tops if o.name.startswith('cal')], key=lambda o: (o.location.x*.5-o.location.z)); pops(c, q, .1, .075); [c.snd(.1+.15*k, 'p') for k in range(len(q)//2)]; c.pan = [(0, dict(f=3.2, r=-1.2)), (1.4, dict(f=2.4, r=-.6)), (c.D*.62, dict(f=-.6, r=0), 'io'), (c.D, dict(f=.5, w=4))]
@mv('gymstat')
def _(c): D = c.D; card_(c, "한 달에 4번쯤", -1.25, 2.05, D*.38, '#2E6FB7', size=.2, wd=1.45, rot=-5); card_(c, "한 번에 17달러", 1.25, 2.05, D*.68, '#D8322F', size=.2, wd=1.5, rot=5); boom_(c, (1.2, -.2, 1.6), D*.7, ('#F2C230', '#FFD24A'), 36, 3.6, .13, 1, 6, 4, 2); c.key(c.one('Card'), [(0, {'eo': 1, 'mc': .2}), (D*.38, {}), (D*.42, {'z': .2, 'eo': 1.3, 'br': -14}, 'out'), (D*.46, {'z': 0}), (D*.68, {}), (D*.72, {'z': .35, 'mo': .9, 'eo': 1.4}, 'out'), (D*.77, {'z': 0}), (D, {'mc': -.7})]); c.snd(D*.68, 'd')
@mv('whenstat')
def _(c):
    D = c.D; a, b = [min((o for o in c.tops if o.type == 'EMPTY' and o.children), key=lambda o: (o.location-Vector((x, .3, 0))).length) for x in (-1.15, 1.15)]; c.off(a, [(0, {'k': .01}), (D*.25, {}), (D*.4, {'k': 1}, 'back')])
    L0 = b.scale.copy(); c.fs.append(lambda t: setattr(b, 'scale', Vector((1, 1, max(.02, .12+.88*bk((t-D*.72)/.6) if t > D*.72 else .12*eio((t-D*.5)/.3))))))
    card_(c, "의욕만", -1.15, 1.25, D*.3, '#8B95A8', size=.22, wd=1.1); card_(c, "언제, 어디서", 1.15, 2.4, D*.74, '#2FA45A', size=.2, wd=1.5); boom_(c, (1.15, 0, 2.2), D*.78, CONF, 34, 3.8, .08, 1, 6, 2, 2); wave(c, (1.15, .2, .04), D*.74, '#FFFFFF', 2.2); c.hits = [(D*.74, .1)]; c.snd(D*.74, 'B')
@mv('patcard')
def _(c):
    D = c.D; p = c.one('Crate'); t = D*.62; card_(c, "1. 가기 싫은 5년 뒤", 0, 2.35, .15, '#D8322F', size=.22, wd=2.3); c.key(p, [(0, {'eo': .7, 'sq': .94, 'ey': -.6}), (t-.2, {'eo': 1.3}), (t, {'sq': .8}), (t+.3, {'sq': 1.15, 'z': .5, 'eo': 1.4}, 'out'), (D, {'z': .62})], shake=[(t-.5, D)]); trail(c, lambda u: (.35*math.sin(u*31), .1, .12), t-.55, D, n=60, k=.17); c.snd(t-.5, 'F')
@mv('tunnel')
def _(c):
    c.skip.update(c.P); p = c.P[0]; D = c.D; mv_ = [o for o in c.tops if o.name.startswith('ring') or (o.type == 'FONT')]; L = [(o, o.location.copy()) for o in mv_]; sp = lambda t: 6*t+5.5*t*t/2
    def f(t):
        for o, l in L:
            y = l.y-sp(t)
            if o.type != 'FONT': y = (y+5) % 45-5
            o.location = (l.x, y, l.z); o.hide_render = y < -3.2
            if o.type != 'FONT': o.rotation_euler.y = t*2+l.y; o.location.x = .35*math.sin(t*3+y*.25); o.location.z = l.z+.3*math.cos(t*2.3+y*.2)
        p.root.rotation_euler = (t*3.1, t*4.3, t*2.2); p.root.location = (.45*math.sin(t*3.1), 1.2, 1.2+.3*math.cos(t*2.7))
        for k, (l, x) in enumerate(p.legs): l.rotation_euler.x = R(45)*math.sin(t*15+k*3)
    c.fs.append(f); c.pan = [(0, dict(w=-25, f=-.5)), (D, dict(w=45, f=1.2), 'io')]; c.snd(0, 'F'); [c.snd(.35+.42*k, 'd') for k in range(6)]; c.hits = [(.05+.3*k, .05) for k in range(9)]
@mv('skymail')
def _(c):
    o = bpy.data.objects['plane']; D = c.D
    def P(t):
        u = t/D; a = eio((u-.28)/.38)*2*math.pi; return Vector((-6.5+13.5*u**1.05+1.0*math.sin(a), -.6*math.sin(a), 1.35+1.2*u+.75*(1-math.cos(a))))
    def f(t): q = P(t); d = P(t+.03)-q; o.location = q; o.rotation_euler = (R(18*math.sin(t*5)), -math.atan2(d.z, d.x), 0); k = .72 if t < D*.75 else max(.1, .72-.9*(t/D-.75)*2.4); o.scale = (k,)*3
    c.fs.append(f); trail(c, lambda t: P(t)+Vector((-.5, .1, 0)), 0, D, ('#FFE27A', '#FFFFFF', '#9BD8FF', '#FFE27A'), 46, .07); c.pan = [(0, dict(r=-1.6, w=-5)), (D, dict(r=1.4, u=.7, w=5), 'io')]; c.snd(.1, 'F'); c.snd(1.0, 'w'); c.snd(D-.5, 'd')
def card_(c, w, x, z, t, bg, fg='#FFFFFF', size=.2, wd=1.0, rot=0):
    """말에 맞춰 튀어나오는 글자판."""
    e = sign(w, size, wd, .42, bg, fg, None, (x, -.25, z), (0, rot, 0)); c.off(e, [(0, {'k': 0}), (t, {'k': 0}), (t+.25, {'k': 1}, 'back'), (c.D, {'dz': .05})]); c.snd(t, 'p'); return e
@mv('lab_near')
def _(c): d = c.z-c.a; card_(c, "끝까지 했는데", -1.2, 1.9, c.a, '#2E6FB7', size=.15, wd=1.05, rot=-4); card_(c, "별로면?", -1.15, 1.38, c.a+d*.32, '#F2C230', INK_, .2, .95, 3); card_(c, "진짜 못하는 사람", 1.22, 1.66, c.a+d*.55, '#D8322F', size=.145, wd=1.16, rot=4)
@mv('shrug')
def _(c): d = c.z-c.a; card_(c, "안 해서 그렇지", -1.3, 1.9, c.a, '#2E6FB7', size=.17, wd=1.2, rot=-5); card_(c, "하면 잘해", 1.3, 1.9, c.a+d*.55, '#2FA45A', size=.21, wd=1.15, rot=5)
@mv('perfect')
def _(c):
    d = c.z-c.a
    for w, u in (("5:00 기상", .42), ("5:01 명상", .6), ("5:02 깨달음", .82)):
        o = [o for o in c.tops if o.type == 'FONT' and o.data.body == w][0]; o.data.materials[0] = mat('#D8322F'); o.data.size = .27; c.off(o, [(0, {'k': 0}), (c.a+d*u, {'k': 0}), (c.a+d*u+.2, {'k': 1}, 'back')]); c.snd(c.a+d*u, 'p')
@mv('call1')
def _(c):
    c.expk = [(0, {'e': -4}), (1.1, {}), (2.2, {'e': -.6}), (3.0, {'e': 0})]; q = [o for o in c.tops if abs(o.location.x+1.5) < .01 and abs(o.location.y+1) < .01 and o.location.z > 2]
    for i, o in enumerate(sorted(q, key=lambda o: -o.location.z)): c.off(o, [(0, {'dz': -.45*i}), (1.2, {}), (2.6, {'dz': 0})])
    [c.snd(1.2+.14*k, 'r') for k in range(10)]; c.snd(.3, 't'); c.snd(c.a-.2, 'd')
def pulse(t, ts, w=.28, g=20): return sum(g*math.sin(math.pi*(t-a)/w) for a in ts if a <= t < a+w)
def snore(c, p, k=.04, upto=None, extra=()):
    n = max(1, int(c.D/1.1)); ks = [(0, {'sq': 1-k})]
    for i in range(n+1):
        if upto and i*1.1+.6 > upto: break
        ks += [(i*1.1+.6, {'sq': 1+k}), (i*1.1+1.1, {'sq': 1-k})]
    c.key(p, ks+list(extra))
def fall(c, p, t, T):
    d = {'gl': 0, 'gr': 0, 'z': 0, 'sq': 1, 'roll': 0, 'bow': 0}; c.key(p, [(0, d), (t, d), (t+.1, {'sq': 1.06}), (t+.35, {'gl': T['gl'], 'gr': T['gr'], 'z': T['z'], 'sq': .82, 'roll': T['roll'], 'bow': T['bow']}, 'out'), (t+.55, {'sq': T['sq']}, 'back')]); c.hit(t+.3, 't', .03)
def pops(c, objs, t0, gap):
    for i, o in enumerate(objs): t = t0+gap*i; c.off(o, [(0, {'k': 0}), (t, {'k': 0}), (t+.22, {'k': 1}, 'back')])
@mv('busy')
def _(c): c.pan = [(0, dict(r=2.6, f=.6)), (c.D*.75, dict(r=0, f=0)), (c.D, dict(f=.15))]; c.snd(.15, 'd'); c.bot[c.B[0]] = lambda t: dict(dz=.03*abs(math.sin(t*6)))
@mv('call47')
def _(c): c.snd(.1, 'd')
@mv('walkin')
def _(c):
    w = c.a; c.key(c.one('Plan'), [(0, {'x': 2.3}), (w, {'x': -.2}, 'lin'), (w+.15, {'sq': .92, 'bow': 4}), (w+.4, {'sq': 1, 'bow': 10, 'rf': 20}, 'back')], walk=[(0, w)]); c.key(c.one('Crate'), [(0, {'x': 4.4}), (w+.1, {'x': 1.9}, 'lin'), (w+.3, {'sq': .96}), (w+.5, {'sq': 1}, 'back')]); c.off(c.near(.69, -.27, .7), [(0, {'dx': 2.5}), (w, {'dx': 0}, 'lin')])
    for k in range(int(w/.42)): c.hit(.2+k*.42, 't', .02)
@mv('owner_')
def _(c): p = c.one('Crate'); t = c.D-.5; c.key(p, [(0, {}), (t, {}), (t+.08, {'sq': .9, 'z': 0}), (t+.2, {'sq': 1.08, 'z': .1}, 'out'), (t+.38, {'sq': 1, 'z': 0})]); c.snd(t, 'n')
@mv('reboot')
def _(c): c.bot[c.B[0]] = lambda t: dict(rf=-pulse(t, (.35, .8), .3, 22)); c.snd(.5, 'p'); c.snd(.95, 'p')
@mv('alarm_peek')
def _(c): c.key(c.one('Alarm'), [(0, {'x': -.25, 'y': .5}), (.25, {}), (.6, {'x': .45, 'roll': 24}, 'out'), (.9, {'x': .75, 'y': -.15, 'roll': 10}, 'back')])
@mv('peek')
def _(c):
    snore(c, c.one('Crate')); c.popt['드르렁'] = .5; c.snd(.5, 'n'); c.bot[c.B[0]] = lambda t: dict(dx=(-.28*bk((t-1.0)/.3) if t > 1 else .12*eio(t/.7)), hu=14*pulse(t, (1.0,), .7, 1))
    for i, (x, y, z) in enumerate(((-.02, -.85, .95), (-.12, -.9, 1.12), (-.2, -.95, 1.34))): c.off(c.near(x, y, z), [(0, {'k': 0, 'dx': .5}), (.9, {'k': 0}), (1.3+.1*i, {'k': 1, 'dx': 0}, 'out'), (2.1, {'k': 0, 'dx': -.5, 'dz': .3})])
@mv('hand_up')
def _(c): c.key(c.one('Diary'), [(0, {'ro': 14, 'mc': 0}), (.35, {}), (.65, {'ro': 168, 'z': .12}, 'back'), (.85, {'z': 0}), (c.D, {'roll': 3})])
@mv('diary_open')
def _(c):
    p = c.one('Diary'); c.key(p, [(0, {'op': 0, 'eo': .8}), (.7, {}), (1.5, {'op': .97, 'eo': .55}, 'out'), (c.D, {'turn': 0})]); c.snd(.8, 'w')
    for i in range(3): c.off(c.near(1.5+.5*i, .3+.1*i, 1.5+.22*i), [(0, {'k': 0, 'dx': -1-.5*i, 'dz': -.6}), (1.2+.35*i, {}), (1.9+.35*i, {'k': 1, 'dx': 0, 'dz': 0}, 'out'), (c.D, {'dx': .6, 'dz': .5, 'dc': 70})])
@mv('card_jump')
def _(c): c.key(c.one('Card'), [(0, {'z': -.0, 'x': 1.9, 'sq': .85}), (.3, {'z': .95, 'x': .8, 'sq': 1.12}, 'out'), (.55, {'z': 0, 'x': .35, 'sq': .82}), (.8, {'sq': 1}, 'back'), (1.4, {}), (1.6, {'z': .25}, 'out'), (1.8, {'z': 0}), (2.0, {'z': .2}, 'out'), (2.2, {'z': 0})]); c.hit(.55)
@mv('tread_in')
def _(c): c.key(c.one('Tread'), [(0, {'x': 4.6}), (.15, {}), (1.2, {'x': 1.0}, 'out'), (1.4, {'x': 1.15})]); c.snd(.2, 'w')
@mv('card_ask')
def _(c): c.key(c.one('Card'), [(0, {}), (.2, {'z': .18}, 'out'), (.4, {'z': 0}), (.6, {'z': .18}, 'out'), (.8, {'z': 0}), (1, {'z': .12}, 'out'), (1.2, {'z': 0})])
@mv('sofa_happy')
def _(c): snore(c, c.one('Sofa'), .03)
@mv('phone_hand')
def _(c):
    for o in (c.near(.25, -.95, 1.02), c.near(.25, -.82, .5)): c.off(o, [(0, {'dz': -1.5}), (.2, {}), (.75, {'dz': .06}, 'out'), (.95, {'dz': 0}), (1.7, {}), (1.75, {'dx': .03}), (1.8, {'dx': -.03}), (1.85, {'dx': .03}), (1.9, {'dx': 0})])
    c.snd(.8, 'd')
@mv('snack_')
def _(c):
    c.key(c.one('Crate'), [(0, {'hand': 0}), (.3, {'hand': .9, 'hx': -10}, 'out'), (.6, {'hx': 26}), (.9, {'hand': .9}), (1.15, {'hand': 0}), (1.3, {'sq': .96}), (1.45, {'sq': 1.02}), (1.6, {'sq': .97}), (1.75, {'sq': 1})]); c.snd(.3, 'w'); c.snd(1.35, 'n'); c.snd(1.6, 'n')
    c.off(c.near(-.6, -1.3, .06), [(0, {'da': -170, 'dz': .3}), (.25, {'da': 0, 'dz': 0}, 'out')])
@mv('greens')
def _(c):
    c.off(c.near(.1, -.9, .5), [(0, {'dz': -.5}), (.7, {'dz': 1.5}), (1.2, {'dz': -.5}), (1.3, {'k': 0})]); q = [c.near(x, y, z) for x, y, z in ((-1.75, .6, 2.2), (-.5, .55, 1.95), (.85, .5, 1.55), (1.95, .2, 1.6), (3.1, 1.2, 2.45))]; pops(c, q, 1.15, .05); c.snd(.2, 'w'); c.snd(1.2, 'd')
@mv('monitor')
def _(c):
    q = sorted([o for o in c.tops if o.location.y > 1 and o.location.z > 1.7 and o.location.y < 1.1], key=lambda o: o.location.x)
    for o in q: i = min(2, int((o.location.x+.95)/.9)); t = .2+.4*i; c.off(o, [(0, {'k': 0}), (t, {'k': 0}), (t+.2, {'k': 1}, 'back')])
    for i in range(3): c.snd(.2+.4*i, 'd')
    for o in [o for o in c.tops if 1 < o.location.y < 1.1 and .8 < o.location.z < 1.4]: t = 1.7 if o.location.z > 1 else 2.3; c.off(o, [(0, {'k': 0}), (t, {'k': 0}), (t+.2, {'k': 1}, 'back')])
    c.hit(1.7, 't'); g = c.one('Guard'); c.key(g, [(0, {'eo': .8, 'br': 0}), (1.7, {}), (1.9, {'eo': 1.35, 'z': .12, 'br': -16}, 'out'), (2.1, {'z': 0})], shake=[(2.2, c.D)])
@mv('lever_')
def _(c): t = c.D-.55; c.key(c.one('Guard'), [(0, {}), (t-.25, {}), (t-.1, {'roll': -18}), (t+.15, {'roll': 16, 'x': .75, 'ro': 95}, 'out')]); c.off(c.near(1.85, 0, .5), [(0, {}), (t-.05, {}), (t+.15, {'db': 78}, 'out')]); c.hit(t+.1)
@mv('oh_my')
def _(c): c.key(c.one('Diary'), [(0, {'op': 0}), (.9, {}), (1.5, {'op': .97}, 'out')]); c.snd(.95, 'w')
@mv('alarm_ok')
def _(c): c.key(c.one('Alarm'), [(0, {'br': -24, 'mc': -.6, 'sq': .94, 'rf': 70, 'rb': 90}), (1.3, {}), (1.6, {'br': -6, 'mc': 1, 'sq': 1.1, 'rf': 10}, 'back'), (1.9, {'z': .15}, 'out'), (2.1, {'z': 0})]); c.bot[c.B[0]] = lambda t: dict(ht=18*math.sin((t-.5)*13) if .5 < t < 1.3 else 0)
@mv('towel_')
def _(c): p = c.one('Card'); fall(c, p, .3, p.p); c.off(c.near(.35, -.1, .95), [(0, {'dx': 1.0, 'dz': .2}), (1.1, {}), (1.6, {'dx': 0, 'dz': 0}, 'out')])
@mv('stamp_')
def _(c):
    t = .8; c.off(c.near(-.42, -.85, 1.62), [(0, {'dz': .5, 'dx': -.2}), (t-.25, {'dz': .9}), (t, {'dx': .75, 'dz': -.42}), (t+.2, {}), (t+.5, {'dx': -.1, 'dz': .2}, 'out')]); p = c.one('Crate'); c.key(p, [(0, {}), (t, {}), (t+.08, {'sq': .72}, 'out'), (t+.35, {'sq': 1.05}, 'back'), (t+.5, {'sq': 1})]); c.popt['쾅'] = t; c.hit(t, 't', .12); ch = list(p.stamp.children)
    def f(u):
        for o in ch: o.hide_render = u < t
    c.fs.append(f); c.bot[c.B[0]] = lambda u: dict(rf=pulse(u, (.3,), .6, 50))
@mv('collapse')
def _(c):
    for i, p in enumerate(c.P): fall(c, p, 1.25+.22*i, p.p)
@mv('fake_')
def _(c): t = c.D-.75; c.key(c.one('Crate'), [(0, {'k_eye': 0, 'sq': 1.03}), (.45, {}), (.5, {'k_eye': 1, 'ey': 1}), (1.1, {}), (1.3, {'ey': -.9}), (t-.05, {'eo': 1.3}), (t, {'k_eye': 0}), (t+.2, {'sq': 1.1}), (t+.5, {'sq': .94})]); c.popt['드르렁?'] = t+.1; c.snd(t+.1, 'n')
@mv('exchange')
def _(c): c.key(c.one('Plan'), [(0, {'sq': .6, 'bow': 30}), (.3, {'sq': 1.15, 'bow': 0, 'z': .35}, 'out'), (.5, {'z': 0, 'sq': .9}), (.7, {'sq': 1}, 'back')]); c.snd(.1, 'w')
@mv('allme')
def _(c):
    for i, p in enumerate(c.P[:6]): c.key(p, [(0, {'k': .01}), (.15+.17*i, {}), (.35+.17*i, {'k': 1}, 'back')]); c.snd(.15+.17*i, 'p')
    c.key(c.P[6], [(0, {'turn': 150, 'eo': 1}), (1.3, {}), (1.75, {'turn': 6, 'eo': 1.35}, 'back')])
@mv('card_point')
def _(c): snore(c, c.one('Crate')); c.popt['드르렁...'] = c.D-.8; c.snd(c.D-.8, 'n')
@mv('pat')
def _(c): c.bot[c.B[0]] = lambda t: dict(rf=-pulse(t, (.2, .55), .3, 24)); snore(c, c.one('Crate'), .02); c.snd(.35, 'p'); c.snd(.7, 'p')
@mv('allhow')
def _(c):
    for i, p in enumerate(c.P): c.key(p, [(0, {'sq': .88, 'eo': 1, 'lo': 14, 'ro': 14}), (.12+.02*i, {}), (.35, {'z': .35, 'sq': 1.1, 'eo': 1.35, 'lo': 60, 'ro': 60}, 'out'), (.58, {'z': 0, 'sq': .92}), (.75, {'sq': 1}, 'back')])
    c.hit(.58)
@mv('crate_eyes')
def _(c): c.key(c.one('Crate'), [(0, {'k_eye': 0, 'sq': 1.03}), (c.a-.3, {'sq': 1}), (c.a-.25, {'k_eye': 1, 'eo': .3}), (c.a, {'eo': 1.25}, 'back')]); c.snd(c.a-.3, 'p')
@mv('feet')
def _(c): c.key(c.one('Crate'), [(0, {'legs': 0, 'k_eye': 0, 'x': .9, 'st': 0}), (.6, {}), (.85, {'legs': 1, 'k_eye': 1}, 'back'), (1.2, {'st': .8}), (1.5, {'x': 1.2, 'st': -.8}), (1.8, {}), (2.1, {'x': 1.55, 'st': .8}), (2.35, {}), (2.65, {'x': 1.75, 'st': -.8})]); [c.snd(t, 'p') for t in (.7, 1.45, 2.05, 2.6)]
def laundry(c, pts, v=2.2):
    for i, q in enumerate(pts): c.off(c.near(*q), [(0, {'dx': 1.6-q[0]*.6, 'dz': -1.0, 'k': .5}), (.35+.1*i, {'dz': 0, 'dx': 0, 'k': 1}, 'out'), (c.D, {'dx': -1.3-.2*i, 'dz': .7-.5*(i % 3), 'da': 200, 'dc': 260}, 'lin')])
@mv('run')
def _(c):
    c.key(c.one('Crate'), [(0, {'x': -2.4, 'z': 0}), (.35, {'x': .1, 'z': .5}, 'lin'), (.5, {'x': .35, 'z': .2})], walk=[(0, c.D)]); c.key(c.one('Tread'), [(0, {'bt': 0, 'eo': 1}), (.45, {'eo': 1.3}), (c.D, {'bt': 14}, 'lin')], shake=[(.5, c.D)]); laundry(c, ((-1.5, -.6, 2.3), (.2, .6, 2.55), (-.6, -.9, 2.1), (1.9, -.7, 2.2), (-2.1, .2, 1.5))); [c.snd(.5+.21*k, 'p') for k in range(int((c.D-.5)/.21))]; c.hit(.5, 'w')
    for i in range(4): c.off(c.near(-1.9+.1*i, -.1, .55+.35*i), [(k*.17, {'dx': -.8 if k % 2 else .5}, 'lin') for k in range(int(c.D/.17)+1)])
@mv('tread_joy')
def _(c): laundry(c, ((-1.1, .2, 1.9), (1.5, .1, 1.3))); c.key(c.one('Tread'), [(0, {'hn': 24, 'tear': 0, 'bt': 0}), (.6, {}), (.9, {'hn': -4, 'tear': 1}, 'back'), (c.D, {'bt': 8}, 'lin')])
@mv('cheer')
def _(c):
    for j, p in enumerate(c.P):
        k = [(0, {'z': 0, 'sq': .9})]; t = .05+.1*j
        while t < c.D: k += [(t+.2, {'z': .42, 'sq': 1.08}, 'out'), (t+.4, {'z': 0, 'sq': .9})]; t += .42
        c.key(p, k)
    laundry(c, ((.9, .1, 2.05),)); c.snd(.1, 'w')
@mv('fly')
def _(c):
    c.bot[c.B[0]] = lambda t: dict(tr=-92*bk((t-c.a+.45)/.4))
    p = c.one('Crate'); c.skip.add(p); c.off(p.root, [(0, {'dx': -3.3, 'dy': -.4, 'dz': -.5, 'k': 1.35}), (.6, {'dx': -3.3}), (1.1, {'dx': -.3, 'dy': .4, 'dz': .3, 'k': 1, 'db': 200}, 'lin'), (1.35, {'dx': .1, 'dy': 1.45, 'dz': -.2, 'k': .25, 'db': 330}, 'lin'), (1.37, {'k': 0})]); c.snd(.6, 'w'); c.hit(1.35, 't', .12)
    for i in range(4): c.off(c.near(1.5+.12*i, .6, 1.2+.28*i), [(0, {'k': 0}), (.75, {'k': 0}), (.85, {'k': 1}), (1.3, {'dx': .8, 'k': 0})])
@mv('storage_wide')
def _(c):
    p = c.one('Crate'); c.skip.add(p); t = .9; c.off(p.root, [(0, {'dz': 4, 'dx': -2, 'db': -120}), (t-.35, {}), (t, {'dz': 0, 'dx': 0, 'db': 0}), (t+.15, {'dz': .25, 'db': -6}, 'out'), (t+.3, {'dz': 0, 'db': 0})]); c.popt['쿵'] = t; c.hit(t, 't', .12); base = [(l, l.rotation_euler.copy()) for l, x in p.legs]
    def f(u):
        for k, (l, e) in enumerate(base): l.rotation_euler = (e.x+R(28*math.sin(u*11+k*2.4)), 0, 0)
    c.fs.append(f)
    for i, q in enumerate([q for q in c.P if q is not p]): x = q.p['x']; c.key(q, [(0, {'x': x*1.9}), (t+.5, {}), (t+1.4+.15*i, {'x': x}, 'out')], walk=[(t+.5, t+1.4)])
@mv('sib_wake')
def _(c): c.key(c.P[1], [(0, {'eo': 0}), (.8, {}), (1.0, {'eo': .3}), (1.2, {'eo': .15}), (1.55, {'eo': .8}), (c.D, {'ex': -.3, 'roll': -4})])
@mv('sib_five')
def _(c):
    for i, p in enumerate(c.P): e = p.p['eo']; c.key(p, [(0, {'eo': e if i == 1 else 0}), (.15+.2*i, {}), (.35+.2*i, {'eo': e+.25, 'sq': 1.06}, 'back'), (.6+.2*i, {'eo': e, 'sq': 1})]); c.snd(.15+.2*i, 'p')
@mv('mirror_')
def _(c):
    for p, g in zip(c.P, (1, -1)): c.key(p, [(0, {'roll': 0}), (.4, {}), (.7, {'roll': 12*g}, 'back'), (1.1, {}), (1.45, {'roll': -12*g}, 'back'), (1.8, {}), (2.0, {'roll': 0})])
@mv('future_plan')
def _(c):
    t = c.z-.35; c.popt['풀썩'] = t; c.key(c.one('Plan'), [(0, {'ex': .8}), (.6, {}), (.9, {'ex': 0}), (t-.1, {'sq': .95}), (t, {'sq': .86}), (t+.25, {'sq': 1.03}, 'back')]); c.snd(t, 'n')
    for o in [o for o in c.tops if o.type == 'MESH' and .6 < abs(o.location.x-.2) < 1.3 and -.7 < o.location.y < -.1]: d = o.location.x-.2; c.off(o, [(0, {'k': 0, 'dx': -d*.8}), (t, {}), (t+.3, {'k': 1, 'dx': 0}, 'out'), (c.D, {'dx': d*.4, 'dz': .25, 'k': .6})])
@mv('oldbox')
def _(c): snore(c, c.one('Crate'), .035); c.snd(.4, 'n')
@mv('backoff')
def _(c): p = c.P[1]; c.key(p, [(0, {'x': .0, 'y': -.5, 'ex': .9, 'legs': .5}), (.7, {}), (.9, {'ex': -.2, 'ey': -1}), (1.4, {}), (1.6, {'ex': .9, 'ey': 0, 'eo': 1.35}), (1.9, {}), (2.8, {'x': -1.75, 'y': .3}, 'io')], walk=[(1.9, 2.8)], shake=[(2.9, c.D)])
@mv('sidedoor')
def _(c): l = bpy.data.lights.get('d'); c.popt['탁'] = .8; c.hit(.8, 'p', .02); c.fs.append(lambda t: setattr(l, 'energy', 160 if t > .8 else 3)) if l else None; c.key(c.one('Crate'), [(0, {'turn': 20}), (.9, {}), (1.3, {'turn': 168}, 'back')])
@mv('bench_wide')
def _(c): c.key(c.one('Crate'), [(0, {'x': -.25, 'y': -1.3, 'z': 0, 'sq': .9}), (.35, {'sq': .75}), (.7, {'z': 1.1, 'y': -.4, 'sq': 1.12}, 'out'), (1.0, {'z': .52, 'y': .1, 'sq': .8}), (1.25, {'sq': 1}, 'back'), (1.6, {'roll': 4}), (1.8, {'roll': -4}), (2, {'roll': 0})]); c.hit(1.0)
@mv('plug')
def _(c): c.skip.update(c.M); c.off(c.near(.55, -.1, 1.35), [(0, {'dz': -1.9, 'dc': 90}), (.5, {}), (1.1, {'dz': .1, 'dc': 0}, 'back'), (1.3, {'dz': 0}), (c.D, {'db': -4})]); c.snd(1.0, 'd')
@mv('dream')
def _(c):
    for x, z in ((-.95, 1.9), (.95, 1.95), (1.2, 1.5)): c.off(c.near(x, -.2, z), [(0, {'k': 0, 'dz': -.4}), (.3+abs(z-1.9), {}), (.7+abs(z-1.9), {'k': 1, 'dz': 0}, 'back'), (c.D, {'dz': .25, 'db': 14})])
def pokk(c, k0, pen=None):
    p = [q for q in c.P if type(q).__name__ == 'Crate'][-1]; t = c.D-.5; c.key(p, [(0, {'k': k0}), (t-.08, {'k': k0*1.06}), (t+.1, {'k': .85, 'sq': .85}, 'out'), (t+.3, {'k': 1, 'sq': 1}, 'back')]); c.popt['뽁'] = t; c.snd(t, 'P')
    for o in [o for o in c.tops if o.type == 'MESH' and abs(abs(o.rotation_euler.y)-R(25)) < .01]: c.off(o, [(0, {'k': 0}), (t, {'k': 0}), (t+.15, {'k': 1.2}), (c.D, {'k': .6})])
    if pen:
        o = c.near(*pen); L, r0 = o.location.copy(), o.rotation_euler.copy()
        def f(u): w = 1 if u < t else 0; o.location = L+Vector((.14*math.sin(u*17)*w, .07*math.sin(u*29)*w, 0)); o.rotation_euler = (r0.x, r0.y+.2*math.sin(u*17)*w, r0.z)
        c.fs.append(f)
@mv('scrib_plan')
def _(c): pokk(c, 1.5, (-.7, -.15, .6))
@mv('scrib_card')
def _(c): pokk(c, 1.38, (-.25, -.2, .6))
@mv('scrib_tread')
def _(c): pokk(c, 1.5)
@mv('hands_up')
def _(c):
    for i, p in enumerate(c.P): T = p.p; c.key(p, [(0, {'ro': 14}), (.2+.25*i, {}), (.55+.25*i, {'ro': T['ro']}, 'back'), (c.D-.45, {}), (c.D-.15, {'ro': 20, 'mc': -.5, 'ey': -.6})])
@mv('hand_pen')
def _(c):
    t = 2.2; p = c.one('Crate'); c.key(p, [(0, {'k': .22, 'hand': 0}), (1.3, {}), (1.7, {'hand': 1}, 'back'), (t, {'k': .2}), (t+.25, {'k': 1.08, 'sq': 1.15}, 'back'), (t+.5, {'k': 1, 'sq': 1})]); c.popt['두둥!'] = t; c.hit(t, 'B', .1); o = c.near(-.02, -.78, .77); L = o.location.copy()
    def f(u): w = 1 if u > t+.8 else 0; o.location = L+Vector((.07*math.sin(u*19)*w, .04*math.sin(u*31)*w, 0))
    c.fs.append(f); [c.snd(t+.9+.18*k, 'r') for k in range(6)]
@mv('phone_out')
def _(c):
    for o in (c.near(.2, -.95, 1.2), c.near(.2, -.82, .68)): c.off(o, [(0, {'dz': -1.5}), (.5, {}), (1.2, {'dz': 0}, 'back')])
    c.snd(1.0, 'd')
@mv('crate_shy')
def _(c): c.key(c.one('Crate'), [(0, {'ex': .6, 'ey': .3, 'eo': 1, 'sq': 1}), (.4, {}), (.9, {'ex': -.5, 'ey': -.8, 'eo': .65, 'sq': .93, 'roll': 3}), (c.D, {'sq': .9})])
@mv('shut_up')
def _(c): c.key(c.one('Plan'), [(0, {'mw': 1, 'mo': .7, 'lo': 50, 'ro': 50}), (c.D*.42, {}), (c.D*.5, {'mw': .35, 'mo': 0, 'lo': 4, 'ro': 4, 'sq': 1.05}, 'back')])
@mv('one_box')
def _(c): c.key(c.one('Plan'), [(0, {'ex': 0, 'ey': -1, 'bow': 8}), (.7, {}), (.95, {'ex': .9, 'ey': .2, 'bow': 0}), (1.5, {}), (1.7, {'ex': 0, 'ey': -1, 'bow': 6}), (c.a-.25, {}), (c.a, {'ex': .6, 'ey': .5, 'bow': 0}, 'back')])
@mv('fold2')
def _(c): c.key(c.one('Plan'), [(0, {'sq': 1.7}), (.25, {'sq': 1.75}), (.5, {'sq': .75}, 'out'), (.75, {'sq': 1}, 'back'), (1.1, {'sq': 1.1}), (1.25, {'sq': .85}, 'out'), (1.5, {'sq': 1}, 'back')]); c.popt['착'] = .5; c.hit(.5, 'p', .03); c.snd(1.25, 'p')
@mv('note_')
def _(c): c.key(c.one('Note'), [(0, {'sq': 1.3, 'turn': -360, 'z': 0}), (.35, {'sq': .7, 'z': .12}, 'out'), (.95, {'turn': 0, 'sq': 1.05, 'z': .15}), (1.15, {'z': 0, 'sq': .85}), (1.4, {'sq': 1}, 'back')]); c.hit(.35, 'p', .03); c.snd(1.3, 'd')
@mv('waitpro')
def _(c): p = c.one('Card'); fall(c, p, .15, p.p)
def rise(c, t=.5, z=-.9):
    m = c.M[0]; c.off(m.root, [(0, {'dz': z}), (t, {}), (t+.45, {'dz': .06}, 'out'), (t+.6, {'dz': 0})]); c.off(c.near(.64, -.5, 1.84), [(0, {'dz': -.5, 'k': 0}), (t+.3, {}), (t+.7, {'dz': 0, 'k': 1}, 'back')])
@mv('pop')
def _(c): rise(c); c.snd(.5, 'w'); g = c.one('Guard'); c.key(g, [(0, {'eo': .3}), (2.8, {}), (3.0, {'eo': 1.3, 'z': .2}, 'out'), (3.2, {'z': 0})])
@mv('guard_alarm')
def _(c): c.popt['망신 감지!'] = .1; c.key(c.one('Guard'), [(0, {'z': 0, 'sq': .85}), (.25, {'z': .4, 'sq': 1.1}, 'out'), (.5, {'z': 0, 'sq': .9}), (.7, {'z': .25, 'sq': 1.05}, 'out'), (.9, {'z': 0, 'sq': 1})], shake=[(1, c.D)]); c.snd(.1, 'A')
@mv('tomorrow')
def _(c): c.M[0].hk = [(0, {'h': 0}), (1.0, {'h': -42}), (1.6, {}), (1.75, {'h': 8}, 'back'), (2, {'h': 0})]; c.snd(1.6, 'd')
@mv('crack')
def _(c): c.off(c.near(-.7, 2.2, 0), [(0, {'dc': 55}), (.15, {}), (1.0, {'dc': 0}, 'out')]); c.popt['내일부터...'] = c.a; c.key(c.one('Crate'), [(0, {'k': .01}), (.45, {}), (.8, {'k': 1, 'sq': 1}), (1.1, {'sq': .95}), (1.6, {'sq': 1.04}), (2, {'sq': .97})])
@mv('note_help')
def _(c):
    t = c.D-.55; c.key(c.one('Note'), [(0, {'x': -1.9}), (.3, {}), (1.1, {'x': -.62}, 'lin'), (1.3, {'sq': .9}), (1.5, {'sq': 1}, 'back')], walk=[(.3, 1.1)]); o = c.near(.5, -.3, .74); k = [(0, {'dx': .3})]+[(.4+.07*i, {'dx': .3+(.025 if i % 2 else -.025)}, 'lin') for i in range(int((t-1.1)/.07))]+[(t-.5, {'dx': .3}), (t, {'dx': -.02, 'dy': .06}), (t+.15, {}), (t+.4, {'dx': .12})]; c.off(o, k); c.hit(t, 'c', .02)
@mv('silence')
def _(c):
    for p in c.P: c.key(p, [(0, {'ex': -.6}), (1.0, {}), (1.1, {'ex': .6}), (1.8, {}), (1.9, {'ex': -.2})])
    t = c.D-.9; c.off(c.near(2.6, -.6, .28), [(0, {'dz': 1.3, 'dy': 1}), (t-.3, {}), (t, {'dz': 0, 'dy': 0}), (t+.1, {'dz': .08}), (t+.2, {'dz': 0})]); c.popt['툭'] = t; c.snd(t, 'p'); c.skip.add(c.M[0])
@mv('ding')
def _(c): c.off(c.near(.85, 0, 1.15), [(0, {'k': .3}), (.25, {'k': 1.1}, 'back'), (.4, {'k': 1, 'db': 6}), (.5, {'db': -6}), (.6, {'db': 5}), (.7, {'db': 0})]); c.snd(.08, 'd')
@mv('reply')
def _(c): c.key(c.one('Diary'), [(0, {'mc': .9, 'br': -6, 'eo': 1.2}), (1.4, {}), (1.9, {'mc': -.5, 'br': -20, 'eo': 1.3, 'bow': 6})])
@mv('booth_boom')
def _(c): c.popt['망신 발생!!'] = .25; c.key(c.one('Guard'), [(0, {'z': -.1, 'sq': .8}), (.3, {}), (.5, {'z': .3, 'sq': 1.12}, 'out'), (.75, {'z': 0, 'sq': .85}), (.95, {'sq': 1}, 'back'), (1.2, {}), (c.D, {'x': 1.5}, 'lin')], walk=[(1.2, c.D)]); c.snd(.25, 'A'); c.hit(.75)
@mv('again')
def _(c): c.M[0].hk = [(0, {'h': -10}), (.5, {}), (.8, {'h': 0}, 'back')]; c.snd(c.D-.15, 'c')
@mv('guard_done')
def _(c): c.key(c.one('Guard'), [(0, {'x': -1.3, 'eo': 1.1}), (.5, {'x': .35}, 'lin'), (.65, {'roll': 8}), (.8, {'roll': 0}), (1.2, {}), (1.5, {'turn': -20, 'ex': -.8}), (c.D, {})], walk=[(0, .5)]); c.popt['?'] = 1.0; c.hit(.5, 'p', .03)
@mv('reply2')
def _(c):
    k = c.near(-1.55, 1.2, 1.75); hs = [o for o in k.children if o.location.y < -.07]; r = [(o, o.location.copy(), o.rotation_euler.copy()) for o in hs]
    def f(t):
        g = eio(t/.9)*2*math.pi*(2)-4*math.pi
        for i, (o, L, e) in enumerate(r): a = g*(1 if i == 0 else .5); o.rotation_euler = (e.x, e.y+a, e.z); o.location = (L.x*math.cos(a)+L.z*math.sin(a), L.y, L.z*math.cos(a)-L.x*math.sin(a))
    c.fs.append(f); c.snd(.1, 'w'); c.snd(1.0, 'd')
@mv('guard_end')
def _(c): c.key(c.one('Guard'), [(0, {'ro': 70, 'rf': 20, 'eo': 1.3, 'sq': 1}), (.5, {}), (1.1, {'ro': 8, 'rf': 0, 'sq': .95}), (1.6, {'bow': 6}), (c.D, {'bow': 9})])
@mv('guard_cry')
def _(c): c.key(c.one('Guard'), [(0, {'tear': 0}), (c.a, {}), (c.z, {'tear': 1}, 'cut'), (c.D, {'roll': 6, 'ey': .5})])
@mv('page4')
def _(c): c.snd(.3, 'r'); c.snd(.5, 'r'); c.snd(.7, 'r')
@mv('noleap')
def _(c): c.key(c.one('Alarm'), [(0, {}), (.25, {'z': .3}, 'out'), (.45, {'z': 0, 'sq': .88}), (.65, {'sq': 1}, 'back')])
@mv('stretch')
def _(c): c.M[0].hk = [(0, {'aw': 0, 'h': 0}), (.3, {}), (1.0, {'aw': 1, 'h': 8}, 'back')]; c.key(c.one('Note'), [(0, {'x': -2.4}), (.6, {}), (1.4, {'x': -.85}, 'lin')], walk=[(.6, 1.4)])
@mv('card_why')
def _(c): c.key(c.one('Card'), [(0, {'sq': .9}), (.2, {'z': .35, 'sq': 1.08}, 'out'), (.4, {'z': 0, 'sq': .88}), (.6, {'z': .25, 'sq': 1.05}, 'out'), (.8, {'z': 0, 'sq': .92}), (1, {'sq': 1}, 'back')]); c.hit(.4, 't', .03)
@mv('leave')
def _(c):
    t = c.a-.1
    for p in c.P:
        if type(p).__name__ == 'Note': continue
        T = p.p; c.key(p, [(0, {'x': T['x']-1.5, 'y': T['y']+1.0}), (t, {'x': T['x'], 'y': T['y']}, 'lin'), (t+.15, {'sq': .95}), (t+.35, {'sq': 1}, 'back')], walk=[(0, t)])
    m = c.M[0]; n = int(t/.2); c.off(m.root, [(0, {'dx': -1.5, 'dy': 1.0})]+[(t*i/n, {'dx': -1.5*(1-i/n), 'dy': 1-i/n, 'dz': .05*(i % 2), 'db': 3*(1 if i % 2 else -1)}, 'lin') for i in range(1, n)]+[(t, {'dx': 0, 'dy': 0, 'dz': 0, 'db': 0}, 'lin')])
@mv('sofa_in')
def _(c):
    p = c.one('Sofa'); x = p.p['x']; k = [(0, {'x': x+3.6, 'z': 0, 'roll': 0})]
    for i in range(3): t = .25+.65*i; k += [(t, {}), (t+.25, {'x': x+3.6-1.2*i-.7, 'z': .45, 'roll': 7*(-1)**i, 'sq': 1.05}, 'out'), (t+.45, {'x': x+3.6-1.2*(i+1), 'z': 0, 'roll': 0, 'sq': .84}), (t+.6, {'sq': 1}, 'back')]; c.hit(t+.45, 'B', .16)
    c.key(p, k); c.popt['쿵'] = 2.0; c.bot[c.B[0]] = lambda t: dict(dz=sum(pulse(t, (.7+.65*i,), .2, .12) for i in range(3)))
    for q in ((-.3, -.7, .12), (-.55, -.5, .08), (2.6, -.9, .12), (2.9, -.7, .1)): c.off(c.near(*q), [(0, {'k': 0}), (2.0, {'k': 0}), (2.25, {'k': 1}, 'out'), (2.9, {'dx': -.5 if q[0] < 0 else .5, 'k': 0})])
@mv('sofa_cry')
def _(c): c.key(c.one('Sofa'), [(0, {'br': 24, 'mc': -.5, 'tear': 0, 'sq': 1}), (.5, {}), (1.0, {'br': -28, 'mc': -1, 'sq': .95}), (1.2, {'tear': 1}, 'cut'), (c.D, {'sq': .98})])
@mv('look')
def _(c): c.bot[c.B[0]] = lambda t: dict(ht=34*(1-eio((t-.8)/.7)))

def more(n):
    def g(f):
        a = MV.get(n); MV[n] = (lambda c: (a(c), f(c))) if a else f
    return g
@more('lever_')
def _(c): t = c.D-.45; boom_(c, (1.75, -.1, .95), t, GOLD, 30, 3.6, .07); wave(c, (1.8, -.2, .9), t, '#FFE27A', 1.9, False); c.pan = [(0, dict(f=-.1)), (t-.15, dict(f=.15)), (t+.1, dict(f=.95, r=.25, w=-7), 'out'), (c.D, dict(f=1.0, w=-8))]; siren(c)
@more('stamp_')
def _(c):
    t = .8; c.fs.append(lambda u: [setattr(o.children[0].parent, 'scale', Vector((2.1,)*3)) for o in [c.near(-.42, -.85, 1.62)] if 0]); wave(c, (.45, -.1, .62), t, '#FFE27A', 3.2); wave(c, (.45, -.55, 1.15), t, '#FFFFFF', 2.2, False, .35); puff(c, (.45, .2, .55), t, 20, 2.1, '#B9C6E8', .2); boom_(c, (.45, -.5, 1.3), t, GOLD, 24, 3.4, .08); c.hits = [(t, .2)]; c.pan = [(0, dict(f=-.9, u=.35)), (t-.1, dict(f=-.6, u=.3)), (t+.1, dict(f=.35, u=0, w=4), 'out'), (c.D, dict(f=.1, w=0))]; c.snd(t, 'B')
@more('allme')
def _(c): c.pan = [(0, dict(f=2.3, u=-.1)), (.9, dict(f=1.6)), (1.9, dict(f=-.5, u=.15), 'io'), (c.D, dict(f=-.3))]
@more('allhow')
def _(c): c.pan = [(0, dict(f=-.5)), (.25, dict(f=-.3)), (.55, dict(f=1.0), 'back'), (c.D, dict(f=1.15, w=3))]; wave(c, (.2, .2, .03), .58, '#FFFFFF', 3.4); puff(c, (.2, .3, .02), .58, 14, 2.9, k=.11)
@more('run')
def _(c):
    c.pan = [(0, dict(o=-30, f=-.6)), (.5, dict(o=-22, f=0)), (c.D, dict(o=24, f=1.3, u=-.35, w=5), 'io')]; trail(c, lambda t: (-.35-.25*math.sin(t*40), .25, .28), .5, c.D, n=60, k=.13)
    for k in range(5): boom_(c, (-.2, .1, .3), .6+.45*k, GOLD, 12, 3.2, .05, .7, seed=k, life=.6)
    c.hits += [(.5+.21*k, .03) for k in range(int((c.D-.5)/.21))]
@more('cheer')
def _(c): rays(c, .1, 1.6, 1.0, 0, '#FFE27A', 14, 5, .9); boom_(c, (-1.2, -.3, .3), .1, CONF, 30, 5.2, .09, 1.2, 6, 5, 2.2); boom_(c, (1.4, -.3, .3), .35, CONF, 30, 5.2, .09, 1.2, 6, 6, 2)
@more('fly')
def _(c):
    o = c.one('Crate').root; A0, A1, A2 = Vector((-.1, .6, .65)), Vector((2.9, 1.4, 1.45)), Vector((3.3, 2.45, .95)); pos = lambda t: A0.lerp(A1, min(1, max(0, (t-.6)/.5))) if t < 1.1 else A1.lerp(A2, min(1, (t-1.1)/.25)); trail(c, lambda t: pos(t)+Vector((-.2, 0, .3)), .6, 1.35, n=60, k=.24); t = 1.35; boom_(c, (3.35, 2.2, 1.2), t, ('#6B7686', '#4C5668', '#FFD24A', '#FFFFFF'), 46, 4.6, .17, 1.0, 7, 4, 1.7); wave(c, (3.35, 2.2, 1.2), t, '#FFFFFF', 2.8, False, .4, .07); puff(c, (3.3, 2.0, .1), t, 26, 2.0, '#F4EFE6', .32, d=1.3, up=1.6); c.hits = [(t, .3)]
    c.pan = [(0, dict(r=-1.4, f=.9)), (.6, dict(r=-1.2, f=1.0)), (1.3, dict(r=1.2, f=.7, w=-7), 'io'), (1.5, dict(r=.9, f=.3, w=0), 'out'), (c.D, dict(r=.3, f=.9))]; c.snd(.55, 'F'); c.snd(t, 'B')
@more('storage_wide')
def _(c): t = .9; wave(c, (.45, 0, .04), t, '#BFD4FF', 4.2); puff(c, (.45, 0, .03), t, 30, 3.0, '#AAB3CC', .26, d=1.3, up=.7); boom_(c, (.45, -.1, .2), t, ('#CF9A58', '#DBAA6A', '#8C93A8'), 30, 3.8, .12, 1.1); c.hits = [(t, .28)]; c.pan = [(0, dict(f=-1.6, u=1.4)), (t, dict(f=-.9, u=.3), 'lin'), (t+.3, dict(f=.2, u=0), 'out'), (c.D, dict(f=.7, o=7))]; c.snd(t, 'B')
@more('future_plan')
def _(c): t = c.z-.35; puff(c, (.2, -.2, 1.2), t, 44, 2.6, '#C4C0B8', .28, d=1.3, up=.9); c.hits.append((t, .12)); c.snd(t, 'B')
@more('hand_pen')
def _(c): t = 2.2; rays(c, -.1, 1.8, 1.15, t, '#FFC93A', 14, 5, 1.2); wave(c, (-.1, -.3, .56), t, '#FFE27A', 3.2); wave(c, (-.1, -.6, 1.1), t, '#FFFFFF', 2.6, False, .4); boom_(c, (-.1, -.3, .9), t, CONF, 44, 4.6, .09, 1.2, 6, 3, 2); c.hits = [(t, .22)]; c.pan = [(0, dict(f=.5, u=-.1)), (t-.1, dict(f=1.5, u=-.15)), (t+.15, dict(f=-.7, u=.2), 'out'), (c.D, dict(f=-.2, o=5))]; c.snd(t, 'w')
@more('note_')
def _(c): rays(c, 0, 1.2, .6, .9, '#FFC93A', 12, 3.4, 1.0); boom_(c, (0, -.1, .6), .95, CONF, 26, 3.4, .06, 1.1, 6, 2, 1.6); wave(c, (0, -.1, .55), .95, '#FFFFFF', 1.7, False)
@more('guard_alarm')
def _(c): siren(c, e=700, hz=13); boom_(c, (1.6, .6, 1.6), .2, GOLD, 24, 3.2, .06, .6, seed=7); boom_(c, (-1.7, .6, 1.6), .8, GOLD, 24, 3.2, .06, .6, seed=8); c.hits += [(.15*k, .05) for k in range(12)]; c.pan = [(0, dict(f=-.1)), (.4, dict(f=.1, w=3), 'back'), (c.D, dict(f=.2, w=-3))]
@more('booth_boom')
def _(c): siren(c, e=900, hz=16); boom_(c, (0, .5, .3), .5, GOLD, 40, 4.6, .08, 1.1, seed=9); puff(c, (0, .3, .02), .75, 20, 2.2, '#D9B8B8'); wave(c, (0, .3, .05), .75, '#FFE27A', 3); boom_(c, (-1.6, .8, 2.0), 1.1, GOLD, 24, 3, .06, .4, seed=4); boom_(c, (1.6, .8, 2.0), 1.5, GOLD, 24, 3, .06, .4, seed=5); c.hits += [(.12*k, .05) for k in range(19)]; c.pan = [(0, dict(f=.4, w=-4)), (.5, dict(f=-.25, w=3), 'out'), (1.2, {}), (c.D, dict(r=.3, f=-.15, w=-2))]
@more('note_help')
def _(c): t = c.D-.55; wave(c, (0, -.15, .74), t, '#FFE27A', 2.4, False, .5); boom_(c, (0, -.15, .8), t, GOLD, 26, 3.2, .06, 1.1, seed=3); c.pan = [(0, dict(f=-.2)), (t-.2, dict(f=.9, u=-.25)), (t+.1, dict(f=1.15, u=-.25), 'out'), (c.D, dict(f=1.15))]
@more('reply2')
def _(c): rays(c, .1, 2.0, 1.2, 1.0, '#FFC93A', 14, 5, .8); boom_(c, (0, -.2, .4), 1.05, CONF, 44, 5.0, .08, 1.2, 6, 3, 1.9)
@more('bench_wide')
def _(c): card_(c, "2. 살고 싶은 3년 뒤", 0, 2.5, .5, '#2E6FB7', size=.24, wd=2.5)
@more('today')
def _(c): card_(c, "3. 오늘은 딱 하나", 0, 2.35, .25, '#2FA45A', size=.2, wd=2.0)
@more('sofa_in')
def _(c):
    x = c.one('Sofa').p['x']
    for i in range(3): t = .7+.65*i; X = x+2.4-1.2*i; wave(c, (X, .2, .04), t, '#FFFFFF', 3.4); puff(c, (X, -.1, .02), t, 22, 2.3, '#F4EBDA', .24, seed=i); boom_(c, (X, -.5, .1), t, ('#E9DCC6', '#CDBB9C', '#FFFFFF'), 22, 3.6, .11, 1.1, seed=i)
    c.pan = [(0, dict(f=-.3, u=-.5)), (2.1, dict(f=.1, u=-.7, r=.5), 'lin'), (2.4, dict(f=.8, u=-.5, r=.8, w=-3), 'out'), (c.D, dict(f=1.0))]; c.hits = [(h, .26) for h, _ in c.hits]

# ───── 내레이션판: 말하는 내용이 그대로 보이게 ─────
def fist(c, x, y, z):
    """주인 손(빨간 소매)."""
    e = empty(None, (x, y, z)); box((.34, .36, .7), '#CF2127', e, (0, 0, .62), bev=.06); box((.42, .46, .34), E.SKIN, e, (0, 0, .12), bev=.1); return e
@mv('stopped')
def _(c):
    D = c.D; p = c.one('Plan'); k = [(0, {'mc': .9, 'eo': 1.1, 'br': -6, 'lo': 60, 'ro': 20})]; t = .1
    for i in range(3): k += [(t+.14, {'z': .22, 'lo': 20+60*(i % 2), 'ro': 80-60*(i % 2), 'sq': 1.06}, 'out'), (t+.3, {'z': 0, 'sq': .93})]; c.snd(t+.3, 'd'); t += (D*.5-.1)/3
    u = D*.6; c.key(p, k+[(u-.05, {'sq': 1}), (u+.1, {'eo': .45, 'mc': -.3, 'lo': 4, 'ro': 4, 'lb': 0, 'rb': 0}), (u+.5, {'bow': 24, 'eo': 0, 'sq': .93}, 'bounce'), (D, {'bow': 26})]); puff(c, (0, -.1, 1.75), u+.15, 12, .7, '#9AA3B5', .13, d=1.1, up=.9); c.snd(u, 'n'); c.hit(u+.45, 't', .05)
@mv('alarm_cu')
def _(c):
    D = c.D; p = c.one('Alarm'); k = [(0, {'tear': 0, 'mo': .5, 'br': 10})]; a = D*.42; n = 5
    for i in range(n): t = .05+(a-.05)*i/n; k += [(t+.1, {'z': .16, 'roll': 9*(-1)**i}, 'out'), (t+.22, {'z': 0, 'roll': -6*(-1)**i})]; c.snd(t, 'd')
    w = (D-a-.35)/n; f = fist(c, 0, -.02, 1.25); h = [(0, {'dz': 2.2}), (a, {})]
    for i in range(n):
        t = a+.12+w*i; h += [(t, {'dz': 0 if i == 0 else 0}), (t+.06, {'dz': -.28}), (t+w*.6, {'dz': .55}, 'out')]; k += [(t, {'sq': 1, 'tear': 0 if i < 2 else 1, 'mo': .2}), (t+.06, {'sq': .62, 'roll': 5*(-1)**i, 'eo': .2}), (t+w*.65, {'sq': 1.06, 'eo': 1.1, 'br': -24, 'mc': -.8}, 'back')]; c.hit(t+.05, 't', .1); boom_(c, (0, -.2, 1.05), t+.05, GOLD, 9, 2.6, .06, .8, seed=i, life=.5)
    c.pan = [(0, dict(f=-.3, u=.05)), (a, dict(f=-.9, u=.3), 'io'), (D, dict(f=-.7, u=.28))]; c.off(f, h+[(D-.1, {'dz': 2.2})]); c.key(p, k, shake=[(.05, a)])
@mv('tread_cu')
def _(c):
    D = c.D; r = random.Random(4); T = [E.shirt(None, (0, -.3, 1.3), '#58B86B'), E.towel(None, (-.3, -.5, 1.25), '#FFD24A'), E.sock(None, (.3, -.5, 1.3), '#D8322F'), E.shirt(None, (.1, -.35, 1.75), '#F28A2E'), E.sock(None, (-.2, -.2, 2.05), '#4FA3E0')]
    for i, o in enumerate(T): t = .1+(D-.5)*i/len(T); c.off(o, [(0, {'dz': 2.4, 'db': 80}), (t, {}), (t+.25, {'dz': 0, 'db': r.uniform(-25, 25)}), (t+.33, {'dz': .08}), (t+.42, {'dz': 0})]); c.snd(t+.25, 'p')
    c.key(c.one('Tread'), [(0, {'hn': 0})]+[q for i in range(len(T)) for q in ((.3+(D-.5)*i/len(T), {'hn': 3*i, 'sq': 1}), (.38+(D-.5)*i/len(T), {'sq': .94, 'hn': 3*i+5}), (.5+(D-.5)*i/len(T), {'sq': 1}))])
@mv('xray_cu')
def _(c): D = c.D; c.pan = [(0, dict(f=-.2)), (D*.45, dict(f=0)), (D*.62, dict(f=1.9, r=.22, u=.22), 'out'), (D, dict(f=2.5, r=.25, u=.24))]; c.snd(D*.45, 'w'); c.key(c.one('Card'), [(0, {'ro': 20}), (.2, {}), (.45, {'ro': 120, 'z': .12}, 'back'), (.6, {'z': 0})])
@mv('lab_plan')
def _(c): D = c.D; c.key(c.one('Plan'), [(0, {'eo': .8, 'lo': 10, 'ro': 10}), (.15, {'sq': .85}), (.35, {'z': .4, 'sq': 1.12, 'eo': 1.45, 'lo': 95, 'ro': 95}, 'out'), (.55, {'z': 0, 'sq': .88}), (.75, {'sq': 1}, 'back'), (D, {'roll': 5})], shake=[(.8, D)]); c.hit(.55, 't', .06); c.pan = [(0, dict(f=-.3)), (.2, dict(f=-.2)), (.5, dict(f=.35, u=.1), 'out'), (D, dict(f=.5, u=.1, w=5))]
@more('oh_my')
def _(c): D = c.D; c.pan = [(0, dict(f=-.3)), (D*.6, dict(f=0)), (D*.72, dict(f=1.5, r=-.62, u=-.12), 'out'), (D, dict(f=1.7, r=-.64, u=-.12))]; c.hit(D*.7, 't', .05)
@mv('card_sad')
def _(c):
    D = c.D; n = 12
    for i in range(n): a = math.pi*(1.08-1.16*i/(n-1)); t = .1+D*.62*i/n; e = sign(f"{i+1}월", .17, .46, .32, ('#D8322F', '#F2C230', '#2E6FB7')[i % 3], '#FFFFFF' if i % 3 != 1 else INK_, None, (1.28*math.cos(a), .15, .72+1.02*math.sin(a)), (0, 8*(-1)**i, 0)); c.off(e, [(0, {'k': 0, 'dz': .5}), (t, {}), (t+.2, {'k': 1, 'dz': 0}, 'back')]); c.snd(t, 'p')
    c.key(c.one('Card'), [(0, {'eo': 1, 'mc': .3}), (D*.3, {'ex': -.8}), (D*.65, {'ex': .8, 'eo': 1.35}), (D*.75, {'sq': .9, 'mc': -.8, 'br': -24, 'ex': 0}), (D, {'sq': .86})]); c.pan = [(0, dict(f=-.2, u=.15)), (D*.4, dict(f=-1.3, u=.3)), (D, dict(f=-1.2, u=.3))]
@more('gymstat')
def _(c):
    D = c.D
    for i in range(4): o = text(str(i+1), .5, '#FFE27A', None, (-1.35+.9*i, -.3, .32), emit=.6); t = D*(.4+.055*i); c.off(o, [(0, {'k': 0}), (t, {'k': 0}), (t+.2, {'k': 1}, 'back')]); c.snd(t, 'p')
    c.pan = [(0, dict(f=1.4)), (D*.36, dict(f=1.0)), (D*.42, dict(f=0), 'out'), (D*.66, dict(f=.1)), (D*.71, dict(f=.55, r=.3), 'out'), (D, dict(f=.3, r=.2, w=4))]
@mv('stock1')
def _(c): D = c.D; c.pan = [(0, dict(f=-.2)), (.4, dict(f=1.9, r=.85, u=.5), 'io'), (D*.48, dict(f=2.0, r=.86, u=.5)), (D*.6, dict(f=.1, r=.1, u=0), 'io'), (D, dict(f=.5))]; c.snd(.35, 'w'); c.snd(.5, 'd'); c.key(c.one('Crate'), [(0, {}), (D*.66, {}), (D*.7, {'z': .15, 'sq': 1.06}, 'out'), (D*.76, {'z': 0, 'sq': .92}), (D*.82, {'sq': 1}, 'back')])
@more('card_point')
def _(c): D = c.D; c.pan = [(0, dict(f=.5, r=-.45)), (D*.55, dict(f=.6, r=-.4)), (D*.7, dict(f=1.7, r=.75, u=-.12), 'io'), (D, dict(f=2.1, r=.8, u=-.14))]; c.snd(D*.58, 'w')
@more('pat')
def _(c): D = c.D; card_(c, "단, 하루!", -.1, 2.05, D*.55, '#D8322F', size=.28, wd=1.5, rot=-4); rays(c, -.1, 1.9, 1.3, D*.55, '#FFE27A', 14, 5, .7); c.hit(D*.55, 't', .08); c.pan = [(0, dict(f=.3)), (D*.5, dict(f=.5)), (D*.6, dict(f=-.8, u=.35), 'out'), (D, dict(f=-.6, u=.35))]
@mv('crate_ask')
def _(c):
    D = c.D; r = random.Random(3)
    for i in range(7): x = -1.25+.42*i; t = .1+D*.5*i/7; o = text("?", r.uniform(.3, .5), ('#FFD24A', '#FF8A3D', '#8FE3FF')[i % 3], None, (x, .3, 1.95+.14*(i % 2)), emit=.6); c.off(o, [(0, {'k': 0, 'dz': -.5}), (t, {}), (t+.25, {'k': 1, 'dz': 0}, 'back'), (D*.68, {'db': r.uniform(-20, 20)}), (D*.78, {'k': 0, 'dz': .5})]); c.snd(t, 'p')
    c.key(c.one('Crate'), [(0, {'ex': -.8, 'ey': .8}), (D*.2, {'ex': .8, 'roll': 4}), (D*.4, {'ex': -.8, 'roll': -4}), (D*.6, {'ex': .3, 'sq': .9, 'eo': .8, 'roll': 0}), (D*.74, {'sq': 1.1, 'eo': 1.35, 'ey': .9, 'z': .66}, 'out'), (D*.82, {'z': .52, 'sq': .95}), (D, {'sq': 1})]); c.pan = [(0, dict(f=-1.3, u=.35)), (D*.7, dict(f=-1.0, u=.35)), (D, dict(f=-.2, u=.1), 'io')]
@mv('too_small')
def _(c): D = c.D; c.key(c.one('Plan'), [(0, {'eo': .9, 'mo': .1}), (.2, {'sq': .9}), (.4, {'sq': 1.08, 'eo': 1.45, 'mo': .9, 'bow': 10}, 'back'), (D, {'bow': 14, 'roll': 5})]); c.pan = [(0, dict(f=-.4)), (.2, dict(f=-.3)), (.45, dict(f=1.1, u=.15), 'out'), (D, dict(f=1.35, u=.16, w=-5))]; c.snd(.2, 'w')
@more('tomorrow')
def _(c): D = c.D; c.expk = [(0, {'e': .3}), (D*.2, {'e': -1.2}), (D*.34, {'e': .1}), (D*.48, {'e': -1.8}), (D*.6, {'e': -.4}), (D, {'e': .3})]; c.pan = [(0, dict(f=.3)), (D*.5, dict(f=1.5, r=.15, u=.25, w=-9)), (D, dict(f=1.9, r=.2, u=.3, w=6))]
@more('reply')
def _(c): D = c.D; c.pan = [(0, dict(f=-.2)), (D*.45, dict(f=0)), (D*.58, dict(f=1.45, r=.5, u=.0), 'out'), (D, dict(f=1.65, r=.52))]; c.hit(D*.55, 't', .07)
@more('again')
def _(c): D = c.D; c.pan = [(0, dict(f=.9, u=.3)), (D*.55, dict(f=1.1, u=.3)), (D*.72, dict(f=2.0, r=.35, u=.3), 'out'), (D, dict(f=2.1, r=.36, u=.3))]; boom_(c, (.7, -.7, 1.9), D-.3, GOLD, 18, 2.6, .06, 1, seed=3)
@mv('offwork')
def _(c): D = c.D; boom_(c, (-.3, -.6, 1.6), D*.35, CONF, 36, 3.6, .08, 1.1, 6, 3, 2); c.snd(D*.35, 'd'); c.pan = [(0, dict(f=-.3)), (D, dict(f=.5, r=-.2))]; c.key(c.one('Guard'), [(0, {'lo': 8, 'ro': 8}), (D*.4, {}), (D*.55, {'ro': 150, 'eo': 1.35}, 'back')])
@more('honest')
def _(c): D = c.D; c.pan = [(0, dict(f=-.2)), (D*.5, dict(f=.1)), (D*.66, dict(f=.75, r=-.1), 'out'), (D, dict(f=.95, r=-.1))]
@more('pocket')
def _(c): boom_(c, (-.9, .4, .3), .15, CONF, 30, 5, .08, 1.2, 6, 3, 2); boom_(c, (.9, .4, .3), .4, CONF, 30, 5, .08, 1.2, 6, 4, 2)

@more('crate_eyes')
def _(c): D = c.D; k, w, _s = c.ov[c.one('Crate')]; c.key(c.one('Crate'), k, shake=[(c.a, D)]); c.pan = [(0, dict(f=-.1)), (c.a-.1, dict(f=.1)), (c.a+.15, dict(f=.75, u=-.05), 'out'), (D, dict(f=.95, u=-.05))]
@mv('shrink')
def _(c):
    D = c.D; p = c.one('Crate'); ks = [5.0, 3.6, 2.3, 1.0]; k = [(0, {'k': ks[0], 'eo': 1, 'ex': -.5})]
    for i in range(3):
        t = D*(.24+.2*i); k += [(t-.06, {'k': ks[i]*1.05}), (t+.12, {'k': ks[i+1]*.82, 'eo': 1.35}, 'out'), (t+.28, {'k': ks[i+1], 'eo': 1.2}, 'back')]; c.snd(t, 'P'); z = .55+ks[i+1]*.2; o = text("뽁", .2, '#FFE27A', None, (.72+.12*i, -.55, .85+.2*ks[i+1]), (90, -10+10*i, 0), emit=.5); c.off(o, [(0, {'k': 0}), (t, {}), (t+.15, {'k': 1.1}, 'back'), (t+.45, {'k': 0, 'dz': .15})]); boom_(c, (.72, -.5, .6+.1*ks[i+1]), t, GOLD, 8, 1.8, .05, .8, seed=i, life=.4)
    c.key(p, k); c.pan = [(0, dict(f=-.2, u=.1)), (D*.7, dict(f=.1, u=.05)), (D, dict(f=1.5, r=.3, u=-.15), 'io')]
@mv('judge')
def _(c):
    D = c.D; m = c.M[0]; m.hk = [(0, {'aw': 1, 'h': 8}), (D*.34, {}), (D*.42, {'h': -26, 'aw': .2}, 'out'), (D, {'h': -32})]; m.arm('l', 0, 160, 8); m.arm('r', 0, 160, 8); boom_(c, (-1.35, -.2, .4), .1, CONF, 36, 4.6, .08, 1.2, 6, 2, 1.5); wave(c, (-1.35, -.1, .04), .1, '#FFE27A', 1.8); c.snd(.1, 'd')
    for i, o in enumerate(sorted([o for o in c.tops if o.name.startswith('score')], key=lambda o: o.location.x)): t = D*(.3+.055*i); c.off(o, [(0, {'dz': -1.0}), (t, {}), (t+.2, {'dz': 0}, 'back')]); c.hit(t+.1, 't', .04)
    e = sign("진짜 못하는 사람", .2, 1.5, .44, '#D8322F', '#FFFFFF', None, (-1.35, -.45, 2.28), (0, -4, 0)); t = D*.6; c.off(e, [(0, {'dz': 2.5}), (t-.2, {}), (t, {'dz': -.12}), (t+.15, {'dz': .05}, 'out'), (t+.3, {'dz': 0})]); c.hit(t, 'B', .16); m0 = m.root.scale.copy()
    c.fs.append(lambda u: setattr(m.root, 'scale', Vector((1+.14*math.exp(-(u-t)*9), 1+.14*math.exp(-(u-t)*9), 1-.26*math.exp(-(u-t)*9))) if u >= t else m0)); c.pan = [(0, dict(f=.9, r=-.75)), (D*.26, dict(f=.9, r=-.7)), (D*.36, dict(f=.1, r=.1), 'out'), (D*.55, dict(f=.2, r=.1)), (D*.66, dict(f=1.1, r=-.8, u=.1), 'out'), (D, dict(f=1.4, r=-.85, u=.1))]
@mv('nojudge')
def _(c):
    D = c.D; snore(c, c.one('Sofa'), .025); e = sign("하면 잘하는 사람", .27, 2.3, .56, '#E3B23C', INK_, None, (0, -.1, 2.35)); t = D*.55; c.off(e, [(0, {'k': 0}), (t, {}), (t+.3, {'k': 1}, 'back'), (D, {'dz': .08, 'db': 3})]); rays(c, 0, 1.9, 1.5, t, '#FFD24A', 16, 5.5, .9); boom_(c, (0, .2, 1.3), t, CONF, 40, 4.4, .08, 1.2, 5, 4, 2); wave(c, (0, .2, .04), t, '#FFE27A', 3.4); c.hit(t, 'd', .08)
    o = sign("아무것도 안 함", .17, 1.35, .36, '#4C5668', '#FFFFFF', None, (-.95, -.35, 1.95), (0, 4, 0)); c.off(o, [(0, {'k': 0}), (.25, {}), (.5, {'k': 1}, 'back'), (t-.15, {}), (t, {'k': 0})]); c.snd(.3, 'p'); c.pan = [(0, dict(f=1.2, u=-.1)), (t-.1, dict(f=1.0)), (t+.15, dict(f=-.35, u=.2), 'out'), (D, dict(f=-.1, u=.2))]

def build(i, prev): reset(); return C(i, prev)
if __name__ == '__main__':
    if sys.argv[1] == 'info':
        P, last, O_ = [], {}, {}
        for i in range(1, len(B)+1):
            P = dict(last); c = build(i, P); O_[i] = dict(name=c.name, a=c.a, z=c.z, sfx=sorted(c.sfx), prev=P); cur = {}
            for p in c.P: n = type(p).__name__+('o' if getattr(p, 'dusty', False) or getattr(p, 'old', False) else ''); cur.setdefault(n, []).append({e: c.posed[id(p)].get(e, 0) for e in EXP})
            for t in (0, c.D*.3, c.D*.7, c.D-.05): [f(t) for f in c.fs]
            last = {**last, **cur}
        json.dump(O_, open(INFO, 'w'), ensure_ascii=False); print('ok', len(O_))
    else:
        d = sys.argv[1]; i0, n = map(int, sys.argv[2].split('/')); w, h, spp = [int(v) for v in sys.argv[3:6]] or (640, 360, 4); I = json.load(open(INFO)); os.makedirs(d, exist_ok=True); only = os.environ.get('ONLY'); only = [int(v) for v in only.split(',')] if only else range(1, len(B)+1)
        for i in [v for k, v in enumerate(only) if k % n == i0]:
            N = max(6, round(B[i-1]['sec']*FPS)); st = int(os.environ.get('STEP', 1)); todo = [k for k in range(0, N, st) if not os.path.exists(f'{d}/{i:03d}_{k:03d}.jpg')]
            if not todo: continue
            reset(); setup(w, h, spp); c = C(i, I[str(i)]['prev']); sc = bpy.context.scene; sc.render.use_persistent_data = True; sc.cycles.denoising_quality = 'FAST'; sc.cycles.denoising_prefilter = 'NONE'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO'; sc.cycles.max_bounces = 2; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
            for k in todo:
                for f in c.fs: f(k/FPS)
                bpy.context.view_layer.update(); f = os.path.abspath(f'{d}/{i:03d}_{k:03d}.jpg'); sc.render.filepath = f[:-4]+'.part.jpg'; bpy.ops.render.render(write_still=True); os.replace(f[:-4]+'.part.jpg', f)
