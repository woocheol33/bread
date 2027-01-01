"""1편 v2 움직임. 스토리보드 장면(v2_ep1.py)을 그대로 세우고 그 위에 동작을 얹는다.
  python v2_move.py info                              동작표(소리 시각, 이어질 자세)를 만든다. 먼저 한 번.
  GT=1 python v2_move.py <폴더> <i/n> [w h spp]       n 개로 나눠 i 번째 몫을 그린다(0부터). ONLY=3,60 은 그 컷만.
기본 동작: 앞 컷의 표정·팔에서 이어서 시작 → 살짝 웅크림 → 이번 자세로 튕겨 나옴 → 숨쉬기·눈 깜빡임·말하기.
특별한 컷은 아래 @mv('이름') 함수에서 동작을 바꾼다."""
import sys, os, json, math, random, inspect, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim, v2_ep1 as E
from anim import *
HERE = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(f'{HERE}/../../ganshin/v2/ep1_board.json')); INFO = f'{HERE}/../../ganshin/v2/ep1_move.json'
POPS = {'드르렁', '드르렁?', '드르렁...', '쾅', '쿵', '탁', '뽁', '두둥!', '착', '툭', '풀썩', 'z', 'Z', '?', '망신 감지!', '망신 발생!!', '내일부터...'}
EXP = ('eo', 'ex', 'ey', 'br', 'bh', 'mc', 'mw', 'lf', 'lo', 'lb', 'rf', 'ro', 'rb', 'bow', 'roll')
HOLD = re.compile(r'(pen|leaf|phone|mail3|scanner|panel|hand_hold)\(')
WHO = {'계획표': ('Plan', 'Note'), '다이어리': ('Diary',), '회원권': ('Card',), '러닝머신': ('Tread',), '알람시계': ('Alarm',), '경비원': ('Guard',), '소파': ('Sofa',), '미래 계획표': ('Plan',), '동생': ('Diary',), '미래 상자': ('Crate',), '간신': ('Crate',)}
pan_up = {40: (.06, -1.35), 42: (.1, -.75), 125: (.12, -.75), 124: (.1, 0), 81: (.24, -.5), 90: (.1, -.35), 103: (.24, -.9), 105: (.24, -.9), 108: (.2, -.6), 112: (.24, -.9), 61: (.08, -.2), 24: (.1, -.3), 58: (.05, -.3)}
MV = {}; AFTER = {50}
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
E.ai, E.owner, E.confetti = ai2, ow2, cf2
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
        s.posed = {id(p): dict(p.p) for p in s.P}; s.pin = {p: p.root.location-Vector((p.p['x'], p.p['y'], p.p['z'])) for p in s.P if p.root.parent}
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
        cam = bpy.context.scene.camera; L, e0 = cam.location.copy(), cam.rotation_euler.copy(); fw = cam.matrix_world.to_3x3() if 0 else e0.to_matrix(); v, rt = fw@Vector((0, 0, -1)), fw@Vector((1, 0, 0)); st = s.i % 3; g = L.length*.045
        pan = s.pan or [(0, [dict(f=-g), dict(f=-g*.3, r=-.14), dict(f=g*.7)][st]), (D, [dict(f=g), dict(f=g*.4, r=.14), dict(f=-g*.5)][st], 'io')]; uu, ff = pan_up.get(s.i, (0, 0)); r = track(pan, dict(f=0, r=0, u=0))
        def cf(t):
            p = sample(r, t); k = sum(w*math.exp(-(t-h)*7)*math.sin((t-h)*55) for h, w in s.hits if h <= t < h+.6); cam.location = L+v*(p['f']+ff)+rt*p['r']+Vector((0, 0, p['u']+uu+k)); cam.rotation_euler = (e0.x+k*.12, e0.y, e0.z)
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
        y0, b0, h0 = m.body.location.z, m.body.rotation_euler.copy(), m.head.rotation_euler.copy(); A = {k: (sh.rotation_euler.copy(), el.rotation_euler.copy()) for k, (sh, el, x) in m.arms.items()}; say = s.x['who'] == '간신'; a, z = s.a, s.z; hk = track(getattr(m, 'hk', [(0, {})]), dict(h=0, t=0, aw=1))
        def f(t):
            q = sample(hk, t); on = say and a <= t < z; op = on and math.sin(t*23)+.6*math.sin(t*37) > -.35
            for o in m.rest_: o.hide_render = op
            for o in m.open_: o.hide_render = not op
            m.body.location.z = y0+(.02*abs(math.sin(t*11)) if on else .008*math.sin(t*3)); m.head.rotation_euler = (h0.x-R(q['h'])+(R(4*math.sin(t*13)) if on else 0), h0.y+(R(3*math.sin(t*7)) if on else 0), h0.z+R(q['t']))
            for k, (sh, el, x) in m.arms.items(): e, l = A[k]; w = q['aw']; sh.rotation_euler = (e.x*w, e.y*w, e.z*w); el.rotation_euler = l
        return f

# ───────────── 특별한 컷 ─────────────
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
def _(c): c.key(c.one('Plan'), [(0, {'mw': 1, 'mo': .7, 'lo': 50, 'ro': 50}), (c.z-.3, {}), (c.z, {'mw': .35, 'mo': 0, 'lo': 4, 'ro': 4, 'sq': 1.05}, 'back')])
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
def _(c): c.popt['망신 발생!!'] = .25; c.key(c.one('Guard'), [(0, {'z': -.1, 'sq': .8}), (.3, {}), (.5, {'z': .6, 'sq': 1.15}, 'out'), (.75, {'z': 0, 'sq': .85}), (.95, {'sq': 1}, 'back'), (1.2, {}), (c.D, {'x': 1.5}, 'lin')], walk=[(1.2, c.D)]); c.snd(.25, 'A'); c.hit(.75)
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

def build(i, prev): reset(); return C(i, prev)
if __name__ == '__main__':
    if sys.argv[1] == 'info':
        P, last, out = [], {}, {}
        for i in range(1, len(B)+1):
            P = dict(last); c = build(i, P); out[i] = dict(name=c.name, a=c.a, z=c.z, sfx=sorted(c.sfx), prev=P); cur = {}
            for p in c.P: n = type(p).__name__+('o' if getattr(p, 'dusty', False) or getattr(p, 'old', False) else ''); cur.setdefault(n, []).append({e: c.posed[id(p)].get(e, 0) for e in EXP})
            for t in (0, c.D*.3, c.D*.7, c.D-.05): [f(t) for f in c.fs]
            last = {**last, **cur}
        json.dump(out, open(INFO, 'w'), ensure_ascii=False); print('ok', len(out))
    else:
        d = sys.argv[1]; i0, n = map(int, sys.argv[2].split('/')); w, h, spp = [int(v) for v in sys.argv[3:6]] or (640, 360, 4); I = json.load(open(INFO)); os.makedirs(d, exist_ok=True); only = os.environ.get('ONLY'); only = [int(v) for v in only.split(',')] if only else range(1, len(B)+1)
        for i in [v for k, v in enumerate(only) if k % n == i0]:
            N = max(6, round(B[i-1]['sec']*FPS)); st = int(os.environ.get('STEP', 1)); todo = [k for k in range(0, N, st) if not os.path.exists(f'{d}/{i:03d}_{k:03d}.jpg')]
            if not todo: continue
            reset(); setup(w, h, spp); c = C(i, I[str(i)]['prev']); sc = bpy.context.scene; sc.render.use_persistent_data = True; sc.cycles.denoising_quality = 'FAST'; sc.cycles.denoising_prefilter = 'NONE'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO'; sc.cycles.max_bounces = 2; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
            for k in todo:
                for f in c.fs: f(k/FPS)
                bpy.context.view_layer.update(); f = os.path.abspath(f'{d}/{i:03d}_{k:03d}.jpg'); sc.render.filepath = f[:-4]+'.part.jpg'; bpy.ops.render.render(write_still=True); os.replace(f[:-4]+'.part.jpg', f)
