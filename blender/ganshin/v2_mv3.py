"""3편 컷별 동작. 대사가 말하는 일이 화면에서 그대로 일어나게 한다.
N 신입, B 소장, A 개미들, S 스피커(사장님 방송), F 소파, K 운동화(사장님 발), W 무전기(AI님)."""
from v2_move3 import *
TILE, NG, DJ = '#E6BE84', T.NG, T.DJ
ring = MM.E.torus_
def sight(c, *a): c.pan = list(a)

# ═════════ 1. 첫 출근 ═════════
@mv('a4')
def _(c):
    D = c.D; t = c.at('공사장'); c.off(c.r('sign'), [(0, {'dz': 4, 'db': -14}), (t-.25, {}), (t+.05, {'dz': -.1, 'db': 5}), (t+.25, {'dz': .06, 'db': -3}), (t+.45, {'dz': 0, 'db': 0})]); c.hit(t+.05, 'B', .12); boom_(c, (0, 2.2, 3.0), t+.05, GOLD, 24, 3, .09, .8, 6, life=.9)
    for a in c.A: v = math.copysign(2.4, a.p['turn']); a.pose(turn=math.copysign(78, v)); c.runs[a] = (v, -5, 5)
    for i, q in enumerate(c.R['crane']): c.off(q['r'], [(0, {'dc': -28+50*i}), (D, {'dc': 14-20*i})])
    c.key(c.N, [(0, {'x': -4.2}), (D*.72, {'x': -1}, 'lin'), (D*.8, {'sq': .92}), (D*.9, {'sq': 1}, 'back')]); c.walk(c.N, (0, D*.72)); c.snd(0, 'F'); sight(c, (0, dict(f=3.6, u=1.5, r=-1.5)), (D*.55, dict(f=-.2, u=.1), 'out'), (D, dict(f=.4)))
@mv('a5')
def _(c):
    n, D = c.N, c.D; t = .3; c.delay[n] = -1; c.rayt, c.rayz = t, t+.55; c.walk(n, (0, t)); c.key(n, [(0, {'x': -2.6, 'bow': 14}), (t, {'x': -.33, 'bow': 30}, 'lin'), (t+.08, {'x': -.5, 'sq': .84, 'hro': 14}), (t+.4, {'x': -.95, 'bow': -14, 'hu': 10, 'sq': 1, 'lf': 60, 'rf': 60, 'lo': 50, 'ro': 50}, 'out'), (t+.75, {'x': -1.05, 'sit': 1, 'bow': 0, 'sq': .86, 'hu': 4, 'hro': -8}), (t+.95, {'sq': 1}, 'back'), (D, {'hro': 4})])
    c.plus(n, lambda u: dict(hr=9*math.sin((u-1)*7)) if u > 1 else {}); c.hit(t, 'B', .2); c.hit(t+.72, 't', .06); wave(c, (.4, -.3, 1.45), t, '#FFFFFF', 1.9, False); boom_(c, (.35, -.4, 1.5), t, GOLD+('#D9455F',), 26, 3.4, .09, .9, life=.9); puff(c, (.9, -.2, .1), t, 10, 1.4)
    for o in [o for o in c.tops if abs(o.location.x-.9) < .01 and abs(o.location.y) < .01]: c.off(o, [(0, {}), (t, {}), (t+.05, {'db': 3.5}), (t+.15, {'db': -2.5}), (t+.26, {'db': 1.5}), (t+.4, {'db': 0})])
    c.plus(c.B, hop(t+.02, .16)); c.key(c.B, [(0, {'lb': 30, 'rb': 30, 'lo': 12, 'ro': 12, 'lf': 10, 'rf': 10}), (t, {}), (t+.2, {'lb': 100, 'rb': 100, 'lo': -18, 'ro': -18, 'lf': 55, 'rf': 55, 'eo': 1.15}, 'back'), (D-.4, {}), (D-.15, {'eo': .2, 'hu': -8})]); c.snd(0, 'w')
    for i in range(3): o = ball(.07, '#FFD24A', None, (0, 0, 0), emit=1.5); c.fs.append(lambda u, o=o, i=i: (setattr(o, 'hide_render', u < 1.1), setattr(o, 'location', (-1.05+.5*math.cos(u*6+i*2.1), -.1+.35*math.sin(u*6+i*2.1), 1.72))))
@mv('a6')
def _(c):
    b = c.B; D = c.D; c.key(b, [(0, {'rf': 20, 'rb': 20}), (.35, {'rf': 95, 'rb': 95, 'ro': -6}, 'back'), (D*.5, {'hu': -8}), (D*.6, {'hu': 6, 'eo': .85}), (D, {'rf': 90})]); [c.snd(.4+.22*i, 'r') for i in range(2)]; c.plus(b, lambda t: dict(rb=12*math.sin(t*14)) if .4 < t < 1.0 else {})
    card(c, "10년째", -1.3, 1.85, c.at('10년째'), '#2F62B5', size=.25, rot=-6); boom_(c, (.1, -.6, 1.15), .5, ('#EDE6DA', '#D9C3A4'), 10, 1.5, .05, .8, life=.6); sight(c, (0, dict(f=-1.1, r=-.1)), (D, dict(f=-.8, r=-.35)))
@mv('a7')
def _(c):
    n = c.N; D = c.D; t = c.at('생각을'); c.plus(n, hop(.15, .22, 2, .45), hop(t, .3)); c.key(n, [(0, {'lf': 10, 'eo': .9}), (.3, {'lf': 150, 'eo': 1.1}, 'back'), (t, {}), (t+.25, {'rf': 120, 'rb': 30, 'ro': 20, 'hr': 10}, 'back'), (D, {'hr': -6})])
    b = ball(.17, '#FFE27A', None, (1.05, -.3, 1.8), emit=3); q = cyl(.08, .13, '#8A95A8', None, (1.05, -.3, 1.59)); pops(c, [b, q], t, 0); c.snd(t, 'd'); c.fs.append(lambda u: setattr(b.location, 'z', 1.8+.05*math.sin(u*5))); c.fs.append(lambda u: setattr(q.location, 'z', 1.59+.05*math.sin(u*5))); mark(c, '?', -1.05, -.2, 1.75, D-.55, size=.6, rot=-12); sight(c, (0, dict(f=-.8)), (D, dict(f=-.55, r=.05)))
@mv('a9')
def _(c):
    n, b, D = c.N, c.B, c.D; t = c.at('삽 들어'); o = c.r('shovel3'); L = o.location.copy(); c.plus(b, noo(.05, .75, 18)); c.key(b, [(0, {'rf': 15, 'lf': 15}), (c.at('길을'), {}), (c.at('길을')+.25, {'lf': 60, 'lo': 30}), (t-.15, {'rf': -40, 'lf': 15, 'bow': -8}), (t+.1, {'rf': 105, 'bow': 12}, 'out'), (D, {'rf': 40, 'bow': 0})])
    ca = t+.38
    def f(u): q = min(1, max(0, (u-t)/.38)); o.location = (1.35-1.95*q, -.55-.2*q, .85+1.1*q*(1-q)*2-.05*q); o.rotation_euler = (0, R(-12-276*q if q < 1 else 72+5*math.sin(u*3)), 0)
    c.fs.append(f); c.key(n, [(0, {'lf': 15, 'rf': 15, 'bz': .4}), (t, {}), (ca, {'lf': 68, 'rf': 68, 'lb': 25, 'rb': 25}, 'out'), (ca+.06, {'sq': .84, 'bow': 16}), (ca+.3, {'sq': 1, 'bow': -4}, 'back'), (D, {'bow': 2})]); c.snd(t, 'w'); c.hit(ca, 't', .06); c.plus(n, jolt(ca, .1)); boom_(c, (-.6, -.75, 1.15), ca, GOLD, 10, 1.8, .05, .8, life=.4)
@mv('a2')
def _(c):
    m, D = c.men[0], c.D; t = c.at('소파를'); m.hk = [(0, {'t': -62}), (t-.1, {}), (t+.25, {'t': 6}, 'out'), (D, {'t': 0})]; s = c.F[0]; c.plus(s, lambda u: dict(z=.1*abs(math.sin((u-t)*9))*math.exp(-(u-t)*2)) if u > t else {}); g = T.glow((2.3, -.6, 2.2), 1, (1, .8, .5)); c.fs.append(lambda u: setattr(g.data, 'energy', 1+130*eio((u-t)/.4))); c.fs.append(lambda u: setattr(m.root.location, 'x', -.9+.02*math.sin(u*9)*(u < t)))
    sunrays(c, 2.7, 2.35, 1.2, t+.1, '#FFE9A8', 14, 2.6, .5, 14); c.snd(t+.1, 'd'); boom_(c, (2.3, .4, 1.4), t+.15, ('#FFD24A', '#FFFFFF'), 14, 2, .06, 1, 4, life=1); sight(c, (0, dict(f=-.3, r=-.3)), (t-.1, dict(f=-.3, r=-.3)), (t+.45, dict(f=-1.0, r=1.0), 'io'), (D, dict(f=-.8, r=1.15)))
@mv('a10')
def _(c):
    s, D = c.S[0], c.D; siren(c, e=700); pops(c, [o for o in c.tops if o.type == 'MESH' and abs(o.location.y-.2) < .01 and abs(abs(o.location.x)-1.75) < .01], .35, .03); c.key(s, [(0, {'z': 5, 'siren': 0}), (.3, {'z': 1.85, 'siren': 1}, 'out'), (.5, {'z': 1.95}), (D, {})]); c.snd(.1, 'A'); c.snd(D*.55, 'A'); t = c.at('딱'); c.hit(.32, 'B', .14); [c.hit(t+.24*i, None, .09) for i in range(8) if t+.24*i < D]; c.plus(s, lambda u: dict(roll=7*math.sin(u*17), k=.05*math.sin(u*22)) if u > t else dict(roll=3*math.sin(u*8)))
    for i in range(6): wave(c, (0, -.75, 1.65), t+.3*i, ('#FFD21A', '#FF6A4A')[i % 2], 3.4, False, .6, .035)
    sight(c, (0, dict(f=-1.2)), (t-.05, dict(f=-.7)), (t+.15, dict(f=.1), 'out'), (D, dict(f=.5, w=4)))
def rush(c, d=1, v=5.5, P=(), hz=17):
    """다 같이 달린다: 개미는 화면을 가로지르고, 주인공은 카메라가 따라간다."""
    c.dir = d; c.spv = 15; c.run(c.A, d*v, -5.6, 5.6); [c.walk(p, (0, c.D), hz=hz) for p in P]; r = random.Random(3)
    for i in range(int(c.D/.16)): puff(c, (r.uniform(-3.2, 3.2), r.uniform(-.3, 1.6), .05), .16*i, 3, .8, '#F3D3D0' if c.name in ('a12', 'a13') else '#D9C3A4', .22, seed=i, d=.6, up=.4)
    for i in range(int(c.D/.25)): c.snd(.25*i, 't')
@mv('a12')
def _(c):
    D = c.D; rush(c, 1, 6); n = c.N; c.delay[n] = -1; c.key(n, [(0, {'x': -1.6, 'z': .7}), (D, {'x': .9, 'z': .72}, 'lin')]); c.plus(n, lambda t: dict(z=.14*abs(math.sin(t*13)), rx=5*math.sin(t*13), lf=25*math.sin(t*15), rf=25*math.cos(t*15))); c.snd(0, 'F'); c.snd(.1, 'A'); [c.hit(.13*i, None, .035) for i in range(int(D/.13))]; siren(c, e=260)
    t = c.at('전원'); c.hit(t, 'B', .12); card(c, "뛰어!", 1.9, 2.35, c.at('뛰어'), '#D8322F', size=.5, rot=-7); sight(c, (0, dict(f=-.5, r=-1.2, w=-3)), (t, dict(f=-.3, r=-.2)), (t+.2, dict(f=.5, r=.2, w=2), 'out'), (D, dict(f=.3, r=.9, w=4)))
@mv('a13')
def _(c):
    D = c.D; rush(c, 1, 5, [c.N, c.B]); t = c.at('다 갑니까'); c.key(c.N, [(0, {'x': -2.1}), (D*.5, {'x': -1.3}), (t, {'bz': .5}), (t+.25, {'bz': 1.6, 'eo': 1.2, 'hu': 6}), (D, {'x': -1.2})]); c.plus(c.N, lambda u: dict(rf=26*math.sin(u*14))); c.key(c.B, [(0, {'x': .7, 'ht': 0}), (D*.45, {'ht': 0}), (D*.6, {'ht': -62}), (D, {'x': 1.05})]); mark(c, '?', -1.3, -.2, 2.15, t, size=.5); c.snd(0, 'F')
@mv('a11')
def _(c):
    D = c.D; b = c.B; [c.runs.__setitem__(a, (4.5, -5, 5)) for a in c.A]; [a.pose(turn=78) for a in c.A]; siren(c, e=420); t = c.at('제일'); c.key(b, [(0, {'lf': 90, 'eo': .8, 'bow': 0}), (.2, {}), (.4, {'lf': 165, 'eo': 1.15}, 'back'), (t-.1, {}), (t, {'sq': .88}), (t+.15, {'sq': 1.08, 'z': .22, 'bow': 12}, 'out'), (t+.35, {'z': 0, 'sq': .92}), (t+.5, {'sq': 1}), (D, {})]); c.plus(b, lambda u: dict(lf=16*math.sin(u*13), rf=14*math.cos(u*11)) if u > .4 else {}); c.shake(b, (t, D)); c.hit(t+.3, 'B', .13); c.snd(0, 'A'); wave(c, (0, -.1, .06), t+.3, '#FFD21A', 2.8)
    card(c, "한 번", -1.35, 2.15, c.at('한 번'), '#F2C230', INK_, .28, rot=-7); card(c, "제일 바쁨", 1.35, 2.2, t, '#D8322F', size=.28, rot=6); sight(c, (0, dict(f=-.7)), (t-.1, dict(f=-.6)), (t+.2, dict(f=-.15), 'out'), (D, dict(f=0, w=3)))
@mv('a14')
def _(c):
    n, D = c.N, c.D; e = c.r('outsign'); e.location = (.3, -.35, .25); e.rotation_euler = (0, R(44), 0); t = .55; c.delay[n] = -1; c.walk(n, (0, .35)); [setattr(o, 'hide_render', True) for o in c.tops if o.type == 'MESH' and abs(o.location.y-.1) < .01 and o.location.z < .5 and o.location.x < -1]
    c.key(n, [(0, {'x': -4.2, 'rx': 0, 'z': 0, 'hu': 0, 'lf': 30, 'rf': 30}), (.35, {'x': -2.9}, 'lin'), (t, {'x': -2.2, 'rx': 60, 'z': .6, 'lf': 150, 'rf': 150}, 'out'), (t+.18, {'x': -1.95, 'rx': 80, 'z': .33, 'sq': .9}, 'lin'), (t+.7, {'x': -1.3, 'sq': 1}, 'out'), (c.at('쓰러진')-.1, {'hu': -6, 'eo': .15}), (c.at('쓰러진')+.25, {'hu': 44, 'eo': 1.15}, 'back'), (D, {'x': -1.25})]); c.hit(t+.16, 'B', .14); c.snd(0, 'w'); c.gust(t+.16, .35); puff(c, (-1.9, -.3, .1), t+.16, 14, 1.6, '#D9C3A4', .3); boom_(c, (-1.7, -.4, .1), t+.18, DIRT+('#58B85A',), 30, 3.2, .09, 1, life=1)
    w = c.at('밖.'); c.off(e, [(0, {}), (t+.16, {}), (t+.25, {'db': -14}), (t+.5, {'db': 4}), (t+.7, {'db': 0}), (w, {}), (w+.15, {'k': 1.12}), (w+.35, {'k': 1})]); c.snd(w, 'd'); sunrays(c, 1.15, .2, 1.1, w, '#FFE9A8', 12, 1.3, .7, 20); sight(c, (0, dict(f=-.6, r=-.5)), (t+.2, dict(f=-.2)), (c.at('쓰러진'), dict(f=-.1)), (w, dict(f=1.1, r=1.15, u=-.1), 'io'), (D, dict(f=1.45, r=1.3, u=-.05, w=9)))
@mv('a15')
def _(c):
    D = c.D; c.dir = 1; c.spv = 5; c.walk(c.B, (0, D), hz=11); c.walk(c.N, (0, D), hz=11); c.key(c.B, [(0, {'x': .5}), (D, {'x': 2.0}, 'lin')]); c.key(c.N, [(0, {'x': -.85, 'ht': -95}), (D*.45, {'px': -.9}), (D*.75, {'ht': -60, 'br': -12}), (D, {'x': .75, 'ht': -98}, 'lin')]); c.swa = .09; c.off(c.r('outsign'), [(0, {}), (D*.5, {'db': -5}), (D, {'db': 2})]); c.snd(.1, 'F')
    w = empty(None, (0, 0, 0)); r = random.Random(4); [cyl(.02, .7, ('#B98A4A', '#9C7038')[i % 2], w, rot=(r.uniform(0, 180), r.uniform(0, 180), 0), seg=6) for i in range(14)]
    def f(t): u = (t-.3)/max(.1, D-.3); w.hide_render = u < 0; w.location = (-3.6+6.2*u, -.75, .36+.3*abs(math.sin(u*11))); w.rotation_euler = (0, u*14, 0)
    c.fs.append(f); sight(c, (0, dict(r=-.3, f=-.3)), (D, dict(r=.35, f=-.2)))

# ═════════ 2. 소파 고속도로 ═════════
def bigroad(k=3.1):
    """분홍 세상 끝까지 뻗은 8차선과 그 끝의 소파"""
    T.mind(1, y=17); T.sunsetwall(15); T.highway(8, 9, -6, 14); return T.SofaC(x=0, y=11.5, k=k, eo=.45)
@scene('b1')
def _(): bigroad(); T.N_(x=-1, y=-1.4, turn=180, hat=.2); b = T.B_(x=1, y=-1.4, turn=180); T.holdN(b); T.lit('dusk'); T.cam((0, -6.9, 2.9), (0, 3, 1.75), 32)
@mv('b1')
def _(c):
    D = c.D; c.key(c.B, [(0, {'rf': 20}), (D*.3, {}), (D*.5, {'lf': 100, 'lo': -10}, 'back')]); c.plus(c.N, hop(D*.55, .25)); c.key(c.N, [(0, {}), (D*.5, {'bow': -6, 'hu': 12, 'lo': 50, 'ro': 50}, 'back')]); c.snd(.1, 'F'); sight(c, (0, dict(f=3.4, u=-1.3)), (D*.7, dict(f=.1, u=.5), 'io'), (D, dict(f=0, u=.9))); c.fit = False
    for i, o in enumerate(sorted([o for o in c.tops if o.type == 'MESH' and abs(o.location.z-2.8) < .01], key=lambda o: o.location.y)): t = .15+D*.5*(i//2)/5; c.off(o, [(0, {'k': .01}), (t, {}), (t+.15, {'k': 1}, 'back')]); i % 2 and c.snd(t, 'p')
@scene('b2')
def _(): bigroad(2.3); T.N_(y=-1.0, turn=8, hat=.05, mouth='open', mo=1.5, eo=1.15, bz=1.8, pz=.4, lf=20, lo=35, rf=20, ro=35); T.ants(8, -4.2, 4.2, 1, 6, 4, turn=180); T.lit('dusk'); T.cam((0, -4.6, 1.5), (0, -1, 1.15), 32, -.15)
@mv('b2')
def _(c):
    D = c.D; t = .5; n = c.N; c.key(n, [(0, {'eo': .9, 'mo': .4, 'lo': 12, 'ro': 12}), (t-.15, {'sq': .88}), (t+.1, {'z': .45, 'sq': 1.14, 'eo': 1.25, 'mo': 1.5, 'lo': 95, 'ro': 95}, 'out'), (t+.35, {'z': 0, 'sq': .86}), (t+.5, {'sq': 1}, 'back')]); c.mouth(n, (0, 'oh'), (t, 'open')); c.hit(t, 'B', .16); c.snd(t-.1, 'F'); wave(c, (0, -1, .09), t+.33, '#FFE27A', 4); c.fit = False
    for i, a in enumerate(c.A): c.key(a, [(0, {'x': -3.94+1.125*i, 'y': -1}), (D, {'y': 9}, 'lin')]); c.walk(a, (0, D), hz=18)
    for i in range(8): o = text(str(i+1), .75, '#FFE27A', None, (-3.94+1.125*i, .2, .42), (62, 0, 0), emit=1.2); u = t+.1+.07*i; c.off(o, [(0, {'k': 0}), (u, {}), (u+.2, {'k': 1}, 'back')]); c.snd(u, 'p')
    sight(c, (0, dict(f=.7)), (t-.1, dict(f=.8)), (t+.55, dict(f=-3.0, u=1.3), 'out'), (D, dict(f=-3.4, u=1.6)))
@scene('b3')
def _():
    T.sunsetwall(11); T.highway(8, 12, -5, 10, lamps=False); T.SofaC(x=-1.25, y=2.2, k=1.35, eo=.45); m = T.ganshin(mouth='flat'); m.root.scale = (1.15,)*3; m.lie((-.05, 1.95, 1.27), 90); m.arm('l', 20, 20, 30); m.arm('r', 150, 20, 60); b = T.B_(x=1.35, y=-.2, turn=-34, px=-.6, rf=35, rb=40); T.holdN(b, rot=(20, 0, 0)); T.lit('dusk'); T.cam((0, -5.0, 1.75), (0, 0, 1.15), 38)
@mv('b3')
def _(c):
    D = c.D; m = c.men[0]; t = c.at('누워서'); c.key(c.B, [(0, {'lf': 10}), (.3, {'lf': 95, 'lo': 20}, 'back'), (t, {}), (t+.3, {'lf': 20, 'hu': -8, 'eo': .4})]); c.plus(c.B, nod([t+.35, t+.7], 10)); z0 = m.root.location.z; c.fs.append(lambda u: setattr(m.root.location, 'z', z0+.03*math.sin(u*3)+.25*bump((u-t)/.35))); c.hit(t+.33, 't', .06); puff(c, (-1.3, 1.2, 1.1), t+.33, 7, 1.1, '#CFE0F7', .2); c.key(c.F[0], [(0, {}), (t, {}), (t+.1, {'eo': 0}), (t+.35, {'eo': .9}, 'back')]); sight(c, (0, dict(r=.5, f=.3)), (D, dict(r=-.05, f=.45), 'io')); c.snd(D-.3, 'n')
@mv('b4')
def _(c):
    D = c.D; rol = [o for o in c.tops if o.type == 'MESH' and abs(o.location.x-.3) < .01 and 1.3 < o.location.y < 3.2]; drv = c.A[0]
    dy = lambda t: 3.0-3.1*eio(t/(D*.42))+1.3*eio((t-D*.5)/(D*.2))-1.3*eio((t-D*.74)/(D*.24))
    for o in rol: o.rotation_mode = 'ZYX' if abs(o.location.y-1.4) < .01 else 'XYZ'; L = o.location.copy(); cy = abs(L.y-1.4) < .01; c.fs.append(lambda t, o=o, L=L, cy=cy: (setattr(o, 'location', (L.x, L.y+dy(t), L.z+.012*math.sin(t*50))), cy and setattr(o, 'rotation_euler', (-dy(t)/.55, R(90), 0))))
    for i in range(4): s_ = box((1.5, .06, .05), '#8A95A8', rol[[abs(o.location.y-1.4) < .01 for o in rol].index(True)], (.55*math.cos(i*1.57), .55*math.sin(i*1.57), 0), (0, 90, math.degrees(i*1.57)), bev=.01)
    c.key(drv, [(0, {})]); y0 = drv.p['y']; c.plus(drv, lambda t: dict(y=dy(t), z=.02*math.sin(t*50))); slab = [o for o in c.tops if o.type == 'MESH' and abs(o.location.z-.09) < .005 and abs(o.location.y-.1) < .01][0]; scaleto(c, slab, (.3, 3.2, .09), one, ramp(.1, D*.42, .2, 1), one)
    for i in range(3): g = box((2.3, .09, .01), '#FFFFFF', None, (.3, .5-.4*i, .118), (0, 0, 8), bev=0, emit=.9); c.off(g, [(0, {'k': 0}), (D*.44+.1*i, {}), (D*.5+.1*i, {'k': 1}, 'out'), (D*.62+.1*i, {'k': 0})])
    c.snd(D*.46, 'd'); [dig(c, a, .1*i, per=.55, snd=i == 0) for i, a in enumerate(c.A[1:])]; [c.hit(.2*i, None, .018) for i in range(int(D/.2))]; c.snd(0, 't'); c.snd(D*.5, 't'); c.key(c.N, [(0, {'rf': 15, 'eo': 1}), (.3, {'rf': 75}, 'back'), (c.at('그게'), {}), (c.at('그게')+.3, {'rf': 20, 'hr': 14, 'bz': 1.4})]); mark(c, '?', -1.9, -.1, 1.9, c.at('그게')+.2, size=.5)
@mv('b6')
def _(c):
    D = c.D; q = nums(c); t1 = c.at('3,650'); seq = [(0, '3,640')]+[(.15+(t1-.25)*((i+1)/9)**1.3, f'3,64{i+1}') for i in range(9)]+[(t1+.1, '3,650')]; flip(c, q, seq); c.hit(t1+.1, 'B', .1); boom_(c, (0, 1.2, 2.3), t1+.1, GOLD, 24, 3, .08, .7, 6, life=.9); c.key(c.B, [(0, {'lf': 20, 'lo': 30}), (.35, {'lf': 75, 'lo': 105}, 'back'), (t1, {}), (D, {'hu': 6})]); c.plus(c.N, hop(t1+.12, .2)); c.key(c.N, [(0, {'hu': 8}), (D, {'hu': 18, 'eo': 1.15})]); sight(c, (0, dict(f=-.2)), (t1, dict(f=.3, u=.2)), (t1+.2, dict(f=.5, u=.15), 'out'), (D, dict(f=.6, u=.17)))
@mv('b7')
def _(c):
    D = c.D; t = .28; flip(c, nums(c), [(0, '3,650'), (t, '3,651')]); c.hit(t, 'B', .15); wave(c, (.1, 1.4, 2.4), t, '#FFB52E', 2.6, False); boom_(c, (.1, 1.2, 2.4), t, GOLD, 36, 4, .09, .8, 6, life=1); c.plus(c.N, hop(t+.02, .3)); c.key(c.N, [(0, {'ht': 120, 'eo': 1}), (.75, {}), (1.1, {'ht': 0, 'eo': .9}, 'back'), (D, {'hr': -8})]); c.key(c.B, [(0, {'lb': 100}), (.8, {}), (1.15, {'hu': -2, 'eo': .35, 'lf': 25, 'rf': 25, 'lb': 20, 'rb': 20, 'ro': 10, 'lo': 10})]); sight(c, (0, dict(f=1.0, u=.45)), (t, dict(f=1.1, u=.45)), (t+.35, dict(f=-.1, u=.1), 'out'), (D, dict(f=.1, u=.05)))
@mv('b9')
def _(c):
    n, b, D = c.N, c.B, c.D; t = c.at('소장님도'); h = b.hand('r'); g = empty(h, (0, -.1, -.2), (0, 0, 0)); cyl(.03, .3, '#8A5A34', g, (0, 0, -.1)); ring(.19, .03, '#F2C230', g, (0, 0, -.42), emit=0); cyl(.17, .01, '#CFEFFF', g, (0, 0, -.42), (90, 0, 0), rough=.1)
    c.key(n, [(0, {'lf': 20, 'hr': 0}), (.3, {'lf': 130, 'hr': 14}, 'back'), (t, {}), (t+.3, {'lf': 30, 'hr': -6, 'px': .9})]); mark(c, '?', -.95, -.2, 2.0, .3, size=.55, t1=t+.2); c.key(b, [(0, {'rf': 20, 'ro': 10, 'rb': 10}), (t, {}), (t+.3, {'rf': 88, 'rb': 62, 'ro': -18, 'eo': 1.05, 'bow': 8}, 'back')]); c.plus(b, lambda u: dict(ht=34*math.sin((u-t)*3.6), bow=6*math.sin((u-t)*2.2), roll=4*math.sin((u-t)*3.6)) if u > t+.2 else {}); card(c, "10년째 찾는 중", -.35, 2.45, c.at('10년째'), '#2F62B5', size=.22, rot=4); c.snd(t+.4, 'r'); c.snd(t+1.0, 'r'); sight(c, (0, dict(f=-.7)), (D, dict(f=-.9, r=.15)))
@mv('b8')
def _(c):
    D = c.D; t = c.at('하이패스'); [setattr(o, 'hide_render', True) for q in c.R['speed'] for o in q['new']]; m = T.ganshin(mouth='flat'); m.lie((.9, -9, .34), 0); m.root.scale = (1,)*3; pill = box((.9, .7, .2), '#F2C230', None, (0, -9, .2), bev=.09); r = random.Random(2); c.snd(0, 'F')
    for i in range(44): x = -4.2+1.2*(i % 8)+r.uniform(-.3, .3); z = r.uniform(.3, 2.2); u0 = r.uniform(0, 1); o = box((.035, 2.6, .035), ('#FFFFFF', '#FFE27A', '#8FE3FF')[i % 3], None, (x, 0, z), bev=0, emit=1); c.fs.append(lambda u, o=o, u0=u0: setattr(o.location, 'y', -7+20*((u*1.25+u0) % 1)))
    def f(u): y = -5.4+15*max(0, (u-t+.5)/1.5)**1.5; m.root.location = (0, y if u > t-.5 else -30, .62+.03*math.sin(u*40)); pill.location = (0, m.root.location.y+.9, .4)
    c.fs.append(f); gt = t+.25; c.hit(gt, 'B', .12); c.snd(gt-.15, 'F'); c.snd(gt, 'd'); wave(c, (0, 2.2, 1.3), gt, '#58E07B', 3.4, False)
    for p, s_ in ((c.N, 1), (c.B, -1)): c.plus(p, lambda u, s_=s_: dict(roll=12*s_*bump((u-gt+.25)/.5), bow=8*bump((u-gt+.1)/.4)))
    c.key(c.N, [(0, {'htw': 0, 'hat': .2}), (gt-.1, {}), (gt+.9, {'htw': 740, 'hat': .2}, 'out')]); c.key(c.B, [(0, {'rf': 20, 'rb': 10}), (gt-.2, {}), (gt, {'rf': 135, 'rb': 50, 'ro': -12}, 'back')]); c.swa = .1; sight(c, (0, dict(f=-.3)), (gt, dict(f=.4, u=.1)), (D, dict(f=.9, u=.15)))
@scene('b10')
def _():
    T.roomset(x=-2.0); T.SofaC(x=1.35, y=.75, k=1.2, face=False); m = T.huh(T.sneak(T.ganshin((-1.2, .6, 0), -25, 'flat'))); m.arm('l', 20, 10, 20).arm('r', 20, 10, 20); T.lit('out'); T.cam((-.1, -5.2, 1.7), (-.1, 0, 1.15), 38)
@mv('b10')
def _(c):
    D = c.D; m = c.men[0]; t = c.at('정신'); u1 = c.at('누워'); manmove(c, m, [(0, {'x': .05, 'y': -.35, 'turn': -62}), (t-.25, {'x': -1.35, 'y': .3}, 'lin'), (t, {}), (t+.01, {'x': 2.25, 'y': .5, 'z': 1.22, 'rx': -90, 'roll': 0, 'turn': 90}, 'cut'), (D, {})], [(0, t-.25)]); m.hk = [(0, {'aw': 1}), (t, {}), (u1, {}), (u1+.2, {'t': -50, 'h': -10}, 'out')]
    c.expk = [(0, {'e': 0}), (t-.15, {}), (t, {'e': -9}), (t+.3, {}), (t+.45, {'e': 0}), (t+.55, {'e': -5}), (t+.68, {'e': 0})]; c.snd(t-.05, 'w'); c.hit(t+.35, 't', .08); c.plus(c.F[0], lambda u: dict(k=-.04*math.exp(-(u-t-.3)*5)*math.cos((u-t-.3)*18)) if u > t+.3 else {}); mark(c, '?', .25, -.2, 2.25, u1, size=.55); sight(c, (0, dict(f=-.2, r=-.5)), (t, dict(f=0, r=-.7)), (t+.02, dict(f=.5, r=.75), 'cut'), (D, dict(f=.9, r=.95)))

# ═════════ 3. 다짐 창고 ═════════
@mv('c1')
def _(c):
    n, D = c.N, c.D; t = c.at('딱'); c.key(n, [(0, {'rf': 20, 'rb': 20, 'lb': 20}), (t-.2, {'bow': 10, 'sq': .9}), (t, {'rf': 150, 'rb': 40, 'ro': 10, 'bow': -6, 'sq': 1.08, 'eo': 1.15}, 'out'), (t+.25, {'sq': 1, 'bow': 0}), (D-.5, {}), (D-.3, {'rf': 80, 'rb': 80})]); c.plus(n, hop(t-.05, .22)); h = heart(None, (-.05, -.6, 1.15), 1.5); c.off(h, [(0, {'k': 0}), (t, {}), (t+.25, {'k': 1.2, 'dz': .55}, 'back'), (t+.7, {'k': 1}), (D, {'dz': .65})]); c.snd(t, 'd'); boom_(c, (-.3, -.5, 1.6), t, ('#FF4F6E', '#FFD24A'), 14, 2.2, .06, 1, 5, life=.7); c.key(c.B, [(0, {'px': -.5}), (D-.55, {'eo': .5}), (D-.3, {'px': .9, 'eo': .35, 'ht': 20})])
@mv('c2')
def _(c):
    b, D = c.B, c.D; t = .55; c.delay[b] = .1; c.key(b, [(0, {'eo': .7}), (t+.15, {}), (t+.25, {'eo': 0, 'sq': .93}), (t+.45, {'sq': 1}, 'back')])
    for o in c.R['muff'][0]['new']: c.off(o, [(0, {'dz': 1.4}), (t-.2, {}), (t, {'dz': 0}, 'lin')])
    c.snd(t, 'P')
    for i, a in enumerate(c.A):
        u = t+.3+.22*i; M_ = mat('#4FA3E0'); c.snd(u, 'P'); c.plus(a, lambda q, u=u: dict(k=-.1*bump((q-u)/.2)))
        for o in T.kids(a.head):
            if o.type == 'MESH' and o.data.materials and o.data.materials[0] == M_: c.off(o, [(0, {'dz': 1.5}), (u-.18, {}), (u, {'dz': 0}, 'lin')])
    c.key(c.N, [(0, {'px': .9, 'br': 8}), (t+.3, {}), (t+.55, {'br': -14, 'hr': 10})]); c.plus(c.N, noo(t+.8, D, 10, 8)); sight(c, (0, dict(f=-.25, r=-.25)), (D, dict(f=-.1, r=.2)))
@mv('c3')
def _(c):
    s, D = c.S[0], c.D; ts = [c.at('내일은'), c.at('눈'), c.at('밖으로')]; c.conf_ = 1.6
    for i, t in enumerate(ts): t = max(.12, t); c.hit(t, 'B' if i == 2 else 't', .1+.05*i); wave(c, (0, -.8, 1.55), t, ('#FFFFFF', '#FFE27A', '#FF5A7A')[i], 2.8+.6*i, False, .55); boom_(c, (0, -.6, 1.6), t, CONF, 22+10*i, 4+i, .09, .8, 5, seed=i, life=1.2); c.plus(s, lambda u, t=t, i=i: dict(k=(.08+.05*i)*math.exp(-max(0, u-t)*6)*(u >= t), roll=(7 if i % 2 else -7)*math.exp(-max(0, u-t)*3)*(u >= t)))
    for o in [o for o in c.tops if abs(abs(o.location.x)-1.55) < .01]: c.off(o, [(0, {})]+[q for t in ts for q in ((max(.1, t)-.02, {'k': 1}), (max(.1, t)+.08, {'k': 1.35}, 'out'), (max(.1, t)+.4, {'k': 1}))])
    sight(c, (0, dict(f=-.9)), (ts[1]-.05, dict(f=-.6, w=-3)), (ts[1]+.12, dict(f=-.3, w=3), 'out'), (ts[2]-.05, dict(f=-.3, w=3)), (ts[2]+.15, dict(f=.35, w=-2), 'out'), (D, dict(f=.5, w=-3))); c.snd(ts[2], 'd')
@mv('c4')
def _(c):
    n, D = c.N, c.D; c.delay[n] = -1; t = .3; c.dir = 1; c.spv = 12; c.walk(n, (t, D), hz=20); n.pose(turn=68); c.key(n, [(0, {'x': -.9, 'z': 0, 'sq': .84, 'bow': -14}), (t-.05, {}), (t+.15, {'sq': 1.1, 'bow': 16, 'z': .12}, 'out'), (t+.1, {}), (D, {'x': 4.6, 'sq': 1, 'z': .05}, 'lin')]); c.snd(t, 'F'); c.hit(t, 't', .06); [puff(c, (-.9+3.6*i*.13, -.1, .05), t+.15+.13*i, 5, .7, '#F3D3D0', .28, seed=i) for i in range(9)]
    for i, a in enumerate(c.A): c.key(a, [(0, {'ht': -25}), (t, {}), (t+.5, {'ht': 45, 'px': .9})]); c.plus(a, puls([t+.75+.1*i], .5, rf=45, hu=8))
    sight(c, (0, dict(f=-.2, r=-.5)), (t+.2, dict(r=-.4)), (D, dict(f=-.1, r=-.1)))
@mv('c5')
def _(c):
    n, D = c.N, c.D; ts = [.25, .25+D*.42]; [c.snd(t+.2, 'n') for t in ts]
    for i, a in enumerate(c.A): c.plus(a, puls([t+.05*i for t in ts], .7, rf=36, hu=16))
    c.plus(c.B, puls([t+.1 for t in ts], .7, rb=26, hu=10)); c.walk(n, (0, .7), hz=10); c.key(n, [(0, {'x': -3.4, 'turn': 60, 'ht': 0}), (.7, {'x': -1.3}, 'lin'), (.95, {'turn': 20, 'ht': 30, 'bow': 12, 'sq': .94}), (D, {'px': .9})]); c.plus(n, lambda t: dict(bow=5*math.sin(t*9), sq=.03*math.sin(t*9)) if t > .8 else {}); sweat(c, n, .9, 1)
    for i in range(6): o = ball(.06, '#FFFFFF', None, (0, 0, 0), emit=.3); x = [.1, .72, 1.34, 2.2, .1, 1.34][i]; c.fs.append(lambda t, o=o, x=x, i=i: (setattr(o, 'location', (x-.1+.05*math.sin(t*4+i), .3, 1.35+.5*((t*.7+i*.17) % 1))), setattr(o, 'scale', (max(.01, bump((t*.7+i*.17) % 1)),)*3)))
@mv('c6')
def _(c):
    n, D = c.N, c.D; t = .5; m = c.r('memo'); m.location = (.98, -.15, 1.62); m.scale = (.85,)*3; p = c.R['plane'][0]['r']; c.key(n, [(0, {'hu': 0, 'pz': 0}), (t, {}), (t+.06, {'sq': .93, 'eo': .2}), (t+.3, {'sq': 1, 'eo': 1.15, 'hu': 4, 'pz': 1.2}, 'back'), (D*.65, {'hr': 0}), (D, {'hr': 9, 'bz': .4, 'pz': .8, 'px': .7})])
    c.off(p, [(0, {'dx': 3.2, 'dy': -1.8, 'dz': 1.0, 'dc': 20}), (t-.02, {'dx': 0, 'dy': 0, 'dz': 0, 'dc': 0}, 'lin'), (t+.1, {'da': 12}), (t+.2, {'da': -6}), (t+.32, {'da': 0})]); c.snd(.1, 'w'); c.snd(t, 'p'); c.off(m, [(0, {'dz': 1.6, 'dx': -.5, 'db': -25}), (D*.3, {'dz': 1.0, 'dx': .1, 'db': 22}), (D*.55, {'dz': .45, 'dx': -.12, 'db': -16}), (D*.8, {'dz': 0, 'dx': 0, 'db': 5}), (D, {'dz': -.06, 'db': 0})]); sight(c, (0, dict(f=-.55, r=.15)), (D, dict(f=-.45, r=.2)))
def swarm(c, n, src, dst, t0, dt, s=(.26, .42), up=1.2, life=None, seed=1, spin=7):
    """종이비행기 떼: src(r)에서 dst(r)로 쏟아져 그 자리에 쌓인다."""
    r = random.Random(seed); me = T.mesh([(0, -1, 0), (-.62, .7, .16), (-.06, .7, .02), (0, .7, -.3), (.06, .7, .02), (.62, .7, .16)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)], '#FFFFFF', rough=.8); m2 = me.data.copy(); m2.materials.clear(); m2.materials.append(mat('#FFF0C8', .8)); L = []
    for i in range(n): o = link(bpy.data.objects.new('pl', me.data if i % 3 else m2)); L.append((o, Vector(src(r)), Vector(dst(r)), t0+dt*(i/n)**.8+r.uniform(0, .08), r.uniform(.45, .8), [r.uniform(-spin, spin) for _ in range(3)], [r.uniform(-.5, .5), r.uniform(-.4, .4), r.uniform(0, 6.28)], r.uniform(*s)))
    me.hide_render = True
    def f(t):
        for o, a, b, t_, d, w, e, k in L:
            u = (t-t_)/d; o.hide_render = u < 0; q = min(1, max(0, u)); p = a.lerp(b, q); p.z += up*4*q*(1-q)*.5-(q*q-q)*0; o.location = p; o.rotation_euler = [e[j]+w[j]*(1-q) for j in range(3)]; o.scale = (k,)*3
    c.fs.append(f)
@scene('c7')
def _():
    T.store(2, False); T.planes(330, -.1, 5.0, 3.6, 3.2, 2, .34); T.N_(x=-.5, y=.1, z=0, turn=10, hat=.1, mouth='open', bz=1.5, eo=1.1); T.B_(x=2.75, y=.1, turn=-30, rf=20, ro=60, px=-.6)
    for k in (-1, 1): e = empty(None, (k*2.0, 1.9, 0)); e.name = 'door'; box((2.0, .14, 3.1), '#9C6238', e, (-k*1.0, 0, 1.55), bev=.04); [box((1.7, .05, .14), '#7A4A2A', e, (-k*1.0, -.09, z), bev=.02) for z in (.5, 1.5, 2.5)]; ball(.08, T.YEL, e, (-k*1.8, -.14, 1.3))
    for k in (-1, 1): box((3.6, .3, 4.6), '#E0A97F', None, (k*3.95, 1.95, 2.3), bev=.03)
    box((4.4, .3, 1.6), '#E0A97F', None, (0, 1.95, 3.9), bev=.03); sign("다짐 창고", .4, 2.5, .66, '#8A5A34', '#FFFFFF', None, (0, 1.72, 3.5)); T.lit(); T.cam((.3, -6.4, 2.0), (.3, 0, 1.55), 35)
@mv('c7')
def _(c):
    n, D = c.N, c.D; t = c.at('제')-.1; ds = [o for o in c.tops if o.name.startswith('door')]; c.swa = 0
    for o in ds: k = 1 if o.location.x > 0 else -1; c.off(o, [(0, {}), (t-.45, {}), (t-.38, {'dc': k*3}), (t-.3, {'dc': -k*2}), (t-.2, {'dc': k*4}), (t-.1, {}), (t+.12, {'dc': k*112}, 'out'), (t+.3, {'dc': k*100})])
    c.key(n, [(0, {'turn': 170, 'rf': 90, 'rb': 30, 'lf': 90}), (t-.25, {}), (t, {'turn': 20, 'eo': 1.25, 'rf': 20, 'lf': 20}), (t+.3, {'y': -.35, 'bow': 20, 'lf': 165, 'rf': 165, 'lo': 25, 'ro': 25}), (t+.75, {'z': -.3, 'y': -.5, 'bow': 0, 'turn': 8}), (D, {'z': -.34})]); c.plus(n, lambda u: dict(lf=14*math.sin(u*17), rf=14*math.cos(u*17)) if u > t else {}); c.mouth(n, (0, 'grin'), (t-.1, 'open'))
    c.key(c.B, [(0, {'lf': 10}), (t-.1, {}), (t+.3, {'x': 3.0, 'eo': .9, 'rf': 60, 'rb': 90, 'ro': 0}, 'back')]); [c.snd(t-.45+.1*i, 'c') for i in range(3)]; c.hit(t, 'B', .22); c.snd(t, 'F'); [c.snd(t+.2+.11*i, 'r') for i in range(9)]; [c.hit(t+.15*i, None, .05) for i in range(1, 7)]
    swarm(c, 190, lambda r: (r.uniform(-1.6, 1.6), r.uniform(1.6, 3.0), r.uniform(.6, 3.0)), lambda r: (lambda a, d: (-.5+2.3*d*math.cos(a), -.35+1.15*d*math.sin(a), max(.05, .95*(1-d)+.03)))(r.uniform(0, 6.28), .28+.72*math.sqrt(r.random())), t, .9, up=.9); swarm(c, 26, lambda r: (r.uniform(-1, 1), 1.8, r.uniform(1, 2.6)), lambda r: (r.uniform(-4, 4), -6.2, r.uniform(1.2, 3.4)), t, .7, seed=5, up=.6)
    p = T.planes(150, -.5, -.3, 1.9, .92, 9, .34); new = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('g')][-2:]; [scaleto(c, o, (-.5, .6, 0), ramp(t+.3, t+1.0, .3), ramp(t+.3, t+1.0, .1), ramp(t+.25, t+1.05, .0)) for o in new]; puff(c, (-.3, .6, .2), t+.05, 14, 2.6, '#F7E6CF', .4, up=.9); sight(c, (0, dict(f=.6)), (t-.1, dict(f=.8)), (t+.3, dict(f=-.5), 'out'), (D, dict(f=.5, r=-.35)))
@mv('c8')
def _(c):
    n, D = c.N, c.D; w = [('올해부터', -1.25, 1.75, -7), ('다음 주부터', 1.3, 1.85, 6), ('진짜로', -1.2, 1.2, 5), ('진짜 진짜로', 1.3, 1.25, -5)]; ts = [c.at('올해'), c.at('다음'), c.at('진짜로'), c.at('진짜 진짜')]; c.key(n, [(0, {'z': -.55, 'eo': .9}), (.3, {'z': -.3}, 'back')]+[q for i, t in enumerate(ts) for q in ((t+.05, {}), (t+.25, {'ht': (-26, 24, -22, 24)[i], 'px': (-.9, .9, -.9, .9)[i], 'hr': (-5, 5)[i % 2]}, 'out'))]+[(D, {'eo': .8, 'br': -10})])
    for (s_, x, z, a), t in zip(w, ts): m = T.memo(s_, None, (x, -.3, z+(.08 if z > 1.5 else -.08)), (0, a, 0), 1.0 if len(s_) > 4 else .9, .19 if len(s_) < 5 else .165); c.off(m, [(0, {'k': 0, 'dz': -.8, 'dx': -x*.6}), (t, {}), (t+.25, {'k': 1, 'dz': 0, 'dx': 0}, 'back'), (D, {'dz': .05, 'db': 3})]); c.snd(t, 'P')
    c.snd(.1, 'r'); sight(c, (0, dict(f=.1)), (ts[1], dict(f=-.5)), (D, dict(f=-.6, u=.05)))
def counter(c, x, z, head, seq, col='#FFB52E', s=.5):
    """작은 계수판. 대사에 맞춰 철컥철컥 센다."""
    e = T.board(head, seq[0][1], x, -.1, z, s, col, legs=False); c.off(e, [(0, {'k': 0}), (.1, {}), (.35, {'k': 1}, 'back')]); flip(c, [o for o in e.children if o.type == 'FONT'][1], seq); return e
@mv('c9')
def _(c):
    b, D = c.B, c.D
    if c.nth == 0: t = c.at('횟수만'); seq = [(0, '3,651')]+[(t+.12+.2*i, f'3,65{2+i}') for i in range(4) if t+.12+.2*i < D-.1]; counter(c, 1.15, 1.75, '횟수', seq)
    else: t = c.at('세니까')-.1; seq = [(0, '65')]+[(t+.16*i, str(66+i)) for i in range(4) if t+.16*i < D-.05]; counter(c, 1.15, 1.75, '밖으로', seq, '#7CF29A')
    c.key(b, [(0, {'rf': 150, 'rb': 100, 'ro': 20, 'lf': 10}), (t-.25, {}), (t, {'rf': 60, 'rb': 55, 'ro': 30, 'px': .7}, 'back')]); c.plus(b, noo(.15, t-.3, 14, 9 if c.nth == 0 else 6), *[lambda u, q=q: dict(rb=18*bump((u-q)/.16)) for q, _ in seq[1:]]); c.plus(b, nod([q for q, _ in seq[1:]], 6, .18)); sight(c, (0, dict(f=-.75, r=.2)), (D, dict(f=-.45, r=.32)))
@mv('c11')
def _(c):
    b, n, D = c.B, c.N, c.D; p = c.R['plane'][0]['r']; t = c.at('쓸 때는'); c.off(p, [(0, {'dz': -.1}), (t*.5, {'dz': .02, 'da': 12}), (t, {'da': 0}), (t+.6, {'dz': -.2, 'dy': .28, 'k': .8}), (D, {})]); c.key(b, [(0, {}), (t, {}), (t+.6, {'lf': 52, 'rf': 52, 'lb': 72, 'rb': 72, 'hu': -18, 'eo': .3}), (D, {})]); c.plus(b, puls([.3, .7, 1.1], .35, rf=8, rb=-10)); [c.snd(q, 'r') for q in (.35, .75, 1.15)]; c.key(n, [(0, {'eo': 1}), (t+.2, {'bow': 6, 'pz': -.3}), (D, {'eo': .9, 'hr': 7})]); c.plus(n, nod([t+.7], 8, .5)); sight(c, (0, dict(f=-.35)), (D, dict(f=.15, r=-.05)))
@mv('c12')
def _(c):
    n, D = c.N, c.D; t = c.at('한 번도'); c.key(n, [(0, {'bow': -2, 'lf': 15, 'rf': 15, 'lb': 20, 'rb': 20}), (.35, {'lf': 45, 'rf': 45, 'lb': 75, 'rb': 75}, 'back'), (t, {}), (t+.3, {'bow': 11, 'hu': 10, 'x': .12, 'eo': 1.15}, 'out'), (D, {'bow': 9})]); swarm(c, 5, lambda r: (r.uniform(-.8, .9), -.2, 3.2), lambda r: (r.uniform(-1.5, 1.5), -.7, .1), .2, 1.2, up=.1, spin=3); mark(c, '?', 1.0, -.2, 1.9, t+.15, size=.5, rot=10); sight(c, (0, dict(f=-.55)), (D, dict(f=-.2)))
@mv('c13')
def _(c):
    b, D = c.B, c.D; t = c.at('손전등을')+.25; c.key(b, [(0, {'rf': 15, 'rb': 10, 'eo': .5, 'hu': -8}), (t-.45, {}), (t-.05, {'rf': 84, 'rb': 5, 'hu': 0, 'eo': .8}, 'back'), (D, {'rf': 82})]); g = c.r('glow'); h = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0].name and o.parent == c.R['torch'][0]['r']][-1]; c.fs.append(lambda u: (setattr(g.data, 'energy', 38 if u >= t and not t+.09 < u < t+.17 else 1), setattr(h, 'hide_render', u < t))); c.snd(t, 'c'); c.expk = [(0, {'e': .35}), (t-.02, {}), (t, {'e': .75}, 'cut')]; sunrays(c, -.1, -.95, .86, t, '#FFF6C8', 10, .3, 1.2, 20); sight(c, (0, dict(f=-.5)), (D, dict(f=-.25, r=-.1)))

# ═════════ 4. 풀숲 ═════════
@mv('d1')
def _(c):
    D = c.D; c.walk(c.N, (0, D*.7), hz=10); c.walk(c.B, (0, D*.7), hz=10); c.key(c.N, [(0, {'y': -1.5}), (D*.7, {'y': -.3}, 'lin'), (D, {'ht': -14})]); c.key(c.B, [(0, {'y': -1.6, 'rf': 60}), (D*.7, {'y': -.3}, 'lin'), (D, {'rf': 78})]); g = c.r('glow'); c.fs.append(lambda t: setattr(g, 'location', (.3+1.3*math.sin(t*2.6)*(1-t/D), -.2, 1.6))); c.fs.append(lambda t: setattr(g.data, 'energy', 190)); c.swa = .06; [c.snd(.25+.35*i, 'r') for i in range(int(D*.7/.35))]; card(c, "한 번", 0, 2.3, c.at('한'), '#F2C230', INK_, .34, rot=-4); sight(c, (0, dict(f=-.3)), (D, dict(f=.7, r=.1)))
@mv('d2')
def _(c):
    D = c.D; t = c.at('발자국'); e = c.r('footprint'); c.r('signal').location = (1.12, -.5, 0); c.off(c.r('signal'), [(0, {'dz': .9, 'da': -20}), (.15, {}), (.35, {'dz': -.04, 'da': 4}), (.5, {'dz': 0, 'da': 0})]); c.hit(.34, 't', .05); g = c.r('glow'); c.fs.append(lambda u: setattr(g.data, 'energy', 70+190*eio((u-t+.1)/.3)+30*math.sin(u*8)*(u > t)))
    for o in [o for o in e.children]: o.data.materials[0] = mat('#5A3120' if o.scale.x != 1 else '#3A1E14', .9)
    rim = T.footprint(0, .55, .98, 0, '#F6C98A'); rim.location.z = -.006; c.off(rim, [(0, {'k': .01}), (t, {}), (t+.25, {'k': 1}, 'back')]); [setattr(o, 'hide_render', True) for o in rim.children if o.scale.x == 1]; wave(c, (0, .5, .12), t, '#FFE27A', 1.9); boom_(c, (0, .5, .2), t, GOLD, 16, 1.8, .05, 1.2, 4, life=.9); c.snd(t, 'd'); sight(c, (0, dict(f=-.3, u=.2)), (t, dict(f=-.1, r=.1)), (D, dict(f=.35, r=.2)))
@mv('d4')
def _(c):
    D = c.D; t = c.at('만세'); c.conf_ = 1.5; P = c.A+[c.B]; e = c.r('footprint')
    for i, p in enumerate(P): L = .22 if p is c.B else .12; T_ = {k: p.p[k] for k in ('lf', 'rf')}; c.key(p, [(0, {'lf': 15, 'rf': 15, 'z': 0}), (.18, {}), (.35, {**T_}, 'back')]); c.plus(p, hop(.25+.05*(i % 5), .42 if p is c.B else .36, 6, .42)); c.plus(p, lambda u, i=i: dict(lf=12*math.sin(u*12+i), rf=12*math.cos(u*12+i)) if u > .4 else {})
    c.hit(.3, 'B', .1); [boom_(c, (x, .6, .5), q, CONF, 30, 5, .09, 1.3, 6, seed=j, life=1.8) for j, (x, q) in enumerate(((-2.6, .25), (2.6, .45), (.3, .7)))]; [wave(c, (0, -.3, .07), .3+.42*i, '#FFFFFF', 2.2+.3*i) for i in range(3)]; sunrays(c, 0, 5.2, 1.6, .2, '#FFF1C0', 16, 7, .7, 22); [c.snd(.45+.42*i, 't') for i in range(4)]; c.snd(.3, 'd'); sight(c, (0, dict(f=1.4)), (.25, dict(f=1.5)), (.6, dict(f=-.1, u=.1), 'out'), (D, dict(f=.3, o=7)))
@mv('d5')
def _(c):
    D = c.D; t = c.at('조용히'); c.swa = 0
    for i, p in enumerate(c.A+[c.B]): q = t+.03*(i % 6); T_ = {k: p.p[k] for k in ('lf', 'rf', 'hu', 'eo')}; c.key(p, [(0, {'lf': 165, 'rf': 165, 'hu': 4, 'eo': 1}), (q, {}), (min(D-.1, q+.75), T_)]); c.delay[p] = -1
    for i in range(4): o = box((.09, .02, .07), CONF[i], None, (-.9+.9*i, -.5, 0), bev=0); c.fs.append(lambda u, o=o, i=i: (setattr(o.location, 'z', max(.03, 2.6-.95*u-.3*i)), setattr(o.location, 'x', -.9+.9*i+.2*math.sin(u*3+i)), setattr(o, 'rotation_euler', (u*2+i, u*2.4, 0))))
    c.expk = [(0, {'e': .05}), (D, {'e': -.55})]; c.snd(.1, 'n'); c.snd(D-.4, 'n'); sight(c, (0, dict(f=-.15)), (D, dict(f=.5, r=-.2)))
@mv('d6')
def _(c):
    n, b, D = c.N, c.B, c.D; c.plus(n, hop(.15, .2, 5, .5)); c.plus(n, lambda u: dict(lf=14*math.sin(u*9), rf=14*math.cos(u*9), lo=10*math.sin(u*4))); t = c.at('깔아')-.2; r = []
    for i in range(7): o = box((.42, .3, .05), TILE, None, (-.45+.16*i, -1.0-.02*i, .06), (0, 0, -6), bev=.02, emit=.25); o.location = (-.15+.3*i, -.35+.12*i, 1.95+.34*math.sin(i*.45)); o.rotation_euler = (R(28), R(-14+9*i), 0); u = t+.13*i; c.off(o, [(0, {'k': 0, 'dz': .6}), (u, {}), (u+.18, {'k': 1, 'dz': 0}, 'out')]); c.snd(u+.12, 'p')
    c.key(b, [(0, {'px': -.5, 'pz': 0}), (t+.3, {'pz': .9, 'hu': 8}), (c.at('신입이'), {}), (D-.4, {'px': .8, 'pz': .3, 'hu': 2, 'eo': .4, 'ht': 16})]); sight(c, (0, dict(f=-.6)), (D, dict(f=-.4, r=.1)))
@mv('d7')
def _(c):
    b, D = c.B, c.D; b.pose(hat=.08); t = c.at('번쩍')-.15; pt = c.R['path'][0]['new'][0]; scaleto(c, pt, (1.1, -4, .05), one, ramp(.2, t, .05), one); c.snd(.2, 'w'); balls = [o for o in c.tops if o.type == 'MESH' and abs(o.location.z-.15) < .001]
    for i, o in enumerate(balls): u = t+.07*i; c.off(o, [(0, {'k': 0}), (u, {}), (u+.15, {'k': 1.7}, 'out'), (u+.35, {'k': .5}), (u+.6, {'k': 1.5}), (u+.85, {'k': .7}), (u+1.1, {'k': 1.4})])
    c.key(b, [(0, {'bow': 24, 'rf': 60}), (t-.1, {}), (t+.2, {'bow': -6, 'lf': 30, 'rf': 30, 'lb': 100, 'rb': 100, 'lo': 40, 'ro': 40, 'hu': 8}, 'back')]); c.plus(b, lambda u: dict(rf=26*math.sin(u*15), roll=5*math.sin(u*15)) if u < t-.1 else {}); [c.snd(.25+.2*i, 'r') for i in range(int((t-.3)/.2))]; c.snd(t, 'd'); wave(c, (1.1, .2, .1), t, '#FFFFFF', 2.6); g = T.glow((1.2, .5, 1.2), 1, (1, .95, .8)); c.fs.append(lambda u: setattr(g.data, 'energy', 40*eio((u-t)/.25))); c.hits.append((t, .05)); sight(c, (0, dict(f=-.1)), (D, dict(f=.35, r=.25)))
@mv('d8')
def _(c):
    b, D = c.B, c.D; b.pose(hat=.08); t = c.at('풀이'); g2 = c.R['grassm'][1]['new']; g1 = c.R['grassm'][0]['new']; keep = lambda o, a, e: c.grow.__setitem__(o, ramp(a, e, .05, 1))
    for i, o in enumerate(g1): keep(o, t-.5+.1*i, t+.55)
    for i, o in enumerate(g2): keep(o, t-.1+.15*i, D-.15)
    c.key(b, [(0, {'hu': 2, 'pz': .3, 'eo': .9, 'br': 0}), (t-.2, {'px': .9}), (t+.5, {'hu': -12, 'pz': -.8, 'eo': .6, 'br': -20, 'bow': 8, 'sq': .95})]); [c.snd(t-.4+.16*i, 'r') for i in range(int((D-t+.3)/.16))]; c.expk = [(0, {'e': .1}), (D, {'e': -.35})]; sight(c, (0, dict(f=-.1)), (D, dict(f=.3, r=.15)))
@scene('d9')
def _(): T.jungle(8, lambda x, y: y < .9, 2.5, cs=NG); T.B_(turn=-22, mouth='flat', eo=.6, br=-10); T.glow((-.6, -1.8, 1.7), 45); T.lit('night'); T.cam((0, -5.5, 2.7), (0, 0, .78), 38)
@mv('d9')
def _(c):
    b, D = c.B, c.D; t = c.at('다녀야'); b.pose(turn=62); c.walk(b, (0, D-.35), hz=9); c.key(b, [(0, {'x': -1.9, 'y': -.1, 'px': .4}), (D-.35, {'x': 1.1}, 'lin'), (D-.1, {'turn': 10, 'pz': -.3})]); X = lambda u: -1.9+3.0*min(1, u/(D-.35))
    for i in range(9): x = -2.0+.37*i; u = (x+1.9)/3.0*(D-.35)+.05; o = box((.36, .62, .04), TILE, None, (x, -.3, .05), bev=.015); c.off(o, [(0, {'k': 0}), (max(0, u), {}), (max(0, u)+.15, {'k': 1}, 'back')]); q = ball(1, '#7A4A34', None, (x, -.42 if i % 2 else -.2, .08), rough=.9); q.scale = (.13, .07, .02); c.off(q, [(0, {'k': 0}), (max(0, u)+.1, {}), (max(0, u)+.2, {'k': 1}, 'out')]); c.snd(u, 't' if i % 2 else 'r')
    c.snd(D-.25, 'd'); g = T.glow((0, -1.6, 2), 60, (1, .8, .55)); c.fs.append(lambda u: setattr(g.location, 'x', X(u))); sight(c, (0, dict(f=0, r=-.4)), (D, dict(f=.3, r=.2)))
@mv('d10')
def _(c):
    n, D = c.N, c.D; t = c.at('발자국'); c.walk(n, (0, .55), hz=12); c.key(n, [(0, {'x': -2.6, 'bow': 6}), (.55, {'x': -1.3}, 'lin'), (t, {}), (t+.3, {'bow': 7, 'hu': 17, 'eo': 1.15, 'x': -1.15}, 'back'), (c.at('깎여'), {}), (c.at('깎여')+.25, {'bow': 11, 'hu': 17, 'rf': 85})]); mark(c, '!', -.25, -.5, 1.55, t+.1, size=.5); c.snd(t+.1, 'd'); g = c.r('glow'); c.fs.append(lambda u: setattr(g.data, 'energy', 110+170*eio((u-t)/.3)))
    e = c.r('footprint'); [setattr(o.data, 'materials', o.data.materials) for o in ()]; rim = T.footprint(.3, .7, .95, 0, '#FFE9B8'); rim.location.z = -.004; [setattr(o, 'hide_render', True) for o in rim.children if o.scale.x == 1]; c.off(rim, [(0, {'k': 0}), (t, {}), (t+.25, {'k': 1}, 'back')]); k = c.at('깎여'); boom_(c, (.3, .5, .15), k, ('#7CC96B', '#8FD67C', '#58B85A'), 26, 2, .05, 1.2, 4, life=1); c.snd(k, 'r'); sight(c, (0, dict(f=-.2, r=-.3)), (t, dict(f=0)), (D, dict(f=1.0, r=.15, u=-.15)))
@mv('d12')
def _(c):
    b, n, D = c.B, c.N, c.D; t = c.at('가위'); c.rayt = t; e = [o for o in b.body.children if o.type == 'EMPTY' and abs(o.location.y-.44) < .01][0]; e.location = (-.2, .46, .5); [setattr(o.location, 'z', o.location.z+.28) or setattr(o.location, 'x', o.location.x+.42) for q in c.R['rays'] for o in q['new']]; c.off(e, [(0, {'dz': -.32}), (t-.15, {}), (t+.05, {'dz': 0}, 'back'), (t+.2, {'db': 14}), (t+.35, {'db': -10}), (t+.5, {'db': 0})]); c.snd(t, 'd'); c.snd(t+.2, 'c'); c.key(n, [(0, {'hr': 0, 'px': .7}), (t, {}), (t+.25, {'hr': 12, 'bow': 12, 'eo': 1.15}, 'back'), (D-.45, {'eo': .9, 'bow': 4})]); c.smile(n, (D-.5, True)); c.key(b, [(0, {'rf': 130}), (t+.45, {'roll': 0}), (t+.6, {'rf': 20, 'hu': 4, 'sq': 1.05}, 'out'), (D, {'sq': 1, 'hr': -6})]); sight(c, (0, dict(f=-.1)), (t-.1, dict(f=0)), (t+.3, dict(f=.7, r=.3, u=-.3), 'out'), (D, dict(f=.8, r=.3, u=-.28)))
@mv('d14')
def _(c):
    n, b, D = c.N, c.B, c.D; t = c.at('저를'); c.plus(n, hop(.2, .2), hop(c.at('기다리기'), .16)); c.hit(c.at('기다리기')+.33, 't', .05); c.key(n, [(0, {'x': -.3, 'turn': 30}), (.2, {}), (.52, {'x': -.95}), (t, {'turn': 8, 'px': 0}), (D, {'lf': 20, 'rf': 20, 'lb': 20, 'rb': 20, 'lo': 10, 'ro': 10, 'br': 8})]); c.key(b, [(0, {'px': -.6}), (.4, {'lf': 75, 'x': .3, 'lo': 6}), (.9, {}), (1.1, {'lf': 20}), (1.4, {'turn': 60}), (D, {'x': 2.3}, 'lin')]); c.plus(b, puls([.5, .72], .2, lf=-18), nod([.5], 8)); c.walk(b, (1.4, D), hz=9); [c.snd(.58+.22*i, 'p') for i in range(2)]; c.off(c.r('outsign'), [(0, {}), (.5, {}), (.6, {'db': 5}), (.8, {'db': 0})])

# ═════════ 5. 무전 ═════════
@mv('e1')
def _(c):
    n, D = c.N, c.D; n.pose(hat=.12); m = ball(.17, '#FFF3C4', None, (0, .3, 2), emit=2.2); g = T.glow((0, -1, 2.4), 40, (.6, .7, 1)); c.fs.append(lambda t: (setattr(m, 'location', (-1.9+3.2*t/D, .3, 1.85+.3*math.sin(math.pi*t/D))), setattr(g.location, 'x', -2.5+5*t/D))); c.key(n, [(0, {}), (D*.35, {'hu': -6, 'eo': .5}), (D*.55, {'hu': -20, 'eo': 0}), (D*.62, {'hu': 8, 'eo': 1.2}, 'out'), (D, {'hu': 0, 'eo': .8})]); [c.snd(D*.35, 'n')]; sight(c, (0, dict(f=-.3, r=-.2)), (D, dict(f=.6, r=.15)))
@mv('e3')
def _(c):
    n, w, D = c.N, c.W[0], c.D; t = c.at('뇌에'); c.key(n, [(0, {'rf': 20, 'bow': 0}), (.3, {'rf': 85, 'rb': 10}, 'back'), (.75, {'rf': 50, 'rb': 50}), (t, {}), (t+.3, {'bow': 16, 'hr': 12, 'hu': 6, 'lf': 70, 'lb': 90}, 'back')]); c.plus(w, lambda u: dict(roll=8*math.sin((u-.4)*20)*math.exp(-(u-.4)*4), ant=30*math.sin((u-.4)*18)*math.exp(-(u-.4)*3)) if u > .4 else {}); c.snd(.4, 'c'); c.snd(.5, 'r'); mark(c, '?', -.55, -.3, 1.95, t+.1, size=.5); c.snd(D-.6, 'd')
    for i in range(3): wave(c, (.5, -.3, 1.55), t+.5+.25*i, '#8FE3FF', .75, False, .6, .02)
    sight(c, (0, dict(f=-.35)), (D, dict(f=.1, r=.1)))
@mv('e4')
def _(c):
    D = c.D; e = c.R['cab'][0]['r']; t = c.at('길을'); u1 = c.at('2만'); k = .75; wh = [o for o in e.children if o.type == 'MESH' and abs(abs(o.location.x)-.95) < .01]; X = lambda u: 5-5.2*out(u/1.0)-1.0*eio((u-1.5)/(D-1.5))
    def f(u): e.location.x = X(u); e.location.z = .015*abs(math.sin(u*19)); [setattr(o.rotation_euler, 'y', -X(u)/(.34*k)*-1) for o in wh]
    c.fs.append(f); c.snd(.1, 'F'); c.snd(.9, 'd'); s = c.r('sign'); s.location = (-1.0, -.2, 2.3); c.fit = False; tx = [o for o in s.children if o.type == 'FONT'][0]; tx.data.body = '외울 길  25,000개'; c.off(s, [(0, {'dz': 2}), (t-.2, {}), (t+.1, {'dz': 0}, 'back')]); c.snd(t, 'w'); N_ = [(0, '외울 길  1개')]+[(t+.25+(u1-t+.2)*i/9, f'외울 길  {v:,}개') for i, v in enumerate((12, 160, 900, 2800, 6400, 11000, 17000, 22000, 25000))]; flip(c, tx, N_, None); [c.snd(q, 'c') for q, _ in N_[1:]]; c.hit(N_[-1][0], 't', .07)
    r = random.Random(4); L = [(-7+1.75*i+.0, .0) for i in range(8)]; n = 90
    for i in range(n):      # 길마다 노란 불이 켜진다
        if i % 2: x, y = -6.1+1.75*r.randrange(8)-.87, r.uniform(0, 7)
        else: x, y = r.uniform(-6, 6), .45+1.75*r.randrange(4)
        o = box((.34, .1, .05) if i % 2 == 0 else (.1, .34, .05), '#FFC21A', None, (x, y, .08), bev=.01, emit=1.4); q = t+.2+(u1+.5-t)*i/n; c.off(o, [(0, {'k': 0}), (q, {}), (q+.12, {'k': 1}, 'back')])
    w = c.at('면허가'); b = sign("면허증", .2, 1.0, .5, '#58B86B', '#FFFFFF', None, (1.45, -1.3, 2.05), (0, -6, 0)); c.off(b, [(0, {'k': 0}), (w, {}), (w+.25, {'k': 1}, 'back'), (D, {'db': 4})]); c.snd(w, 'd'); boom_(c, (1.3, -1.2, 1.8), w, CONF, 18, 2.4, .06, .8, 5, life=.9); sight(c, (0, dict(f=1.1, r=.3, u=-.2)), (t, dict(f=.8, u=0)), (u1, dict(f=.1, u=.35)), (D, dict(f=.45, u=.2, r=-.1)))
@mv('e5')
def _(c):
    D = c.D; t = c.at('합격한'); g = c.at('커져'); hot = [o for q in c.R['brainside'] for o in q['new'] if o.type == 'MESH' and o.data.materials[0] == mat('#FFD21A', emit=1.8)]; sg = [q['r'] for q in c.R['sign']]
    for i, o in enumerate(hot): L = [(0, {'k': .5}), (g-.1, {})]+[(g+.18*(j+1), {'k': (.9, .7, 1.15, .95, 1.1)[j]}) for j in range(5)]; c.off(o, L)
    for o, q in zip(sg, (t, t+.5)): c.off(o, [(0, {'k': 0}), (q, {}), (q+.25, {'k': 1}, 'back')]); c.snd(q, 'p')
    for w, q, x, fg in (('해마 뒤쪽이 커짐', g, -1.55, '#FFD21A'), ('변화가 안 보임', g+.45, 1.55, '#FFFFFF')): c.font(w).hide_render = True; card(c, w, x, 1.02, q, '#16203A', fg, .2, wd=1.75, y=-.35)
    c.hit(g, 'd', .05); wave(c, (-1.2, .1, 1.75), g, '#FFD21A', 1.5, False); sc = box((.05, .04, 1.9), '#8FE3FF', None, (0, -.1, 1.75), bev=0, emit=3); c.fs.append(lambda u: (setattr(sc, 'hide_render', u > t+.1), setattr(sc.location, 'x', -2.8+5.6*min(1, u/max(.4, t))))); c.snd(.1, 'r')
    for j, q in enumerate(c.R['brainside']): e = q['r']; c.off(e, [(0, {'k': .96}), (D*.25, {'k': 1.02}), (D*.5, {'k': .98}), (D*.75, {'k': 1.02}), (D, {'k': .99})])
    sight(c, (0, dict(f=-.2)), (g-.2, dict(f=-.1)), (g+.3, dict(f=.3, r=-.3), 'out'), (D, dict(f=-.2, r=0)))
@mv('e6')
def _(c):
    n, D = c.N, c.D; t = c.at('신입이'); u = c.at('조금씩은'); mound = [o for o in c.tops if o.type == 'MESH' and abs(o.location.z-.04) < .001][0]; balls = [o for o in c.tops if o.type == 'MESH' and abs(o.location.y+.75) < .01]; c.mouth(n, (0, 'flat'), (t, 'grin')); n.pose(hat=.05)
    c.key(n, [(0, {'bow': 4, 'px': .9, 'pz': .2, 'rf': 20, 'br': -12, 'hr': 8}), (t-.3, {'hu': -12, 'pz': -.6, 'eo': .7}), (t, {}), (t+.3, {'bow': -4, 'hu': 6, 'eo': 1.1, 'br': 12, 'rf': 75, 'rb': 30, 'lf': 50, 'lb': 50, 'sq': 1.05}, 'back'), (t+.6, {'sq': 1}), (u-.1, {}), (u+.15, {'bow': 14, 'rf': 50, 'hu': -8, 'pz': -.9})]); c.plus(n, hop(t+.1, .15)); c.snd(t+.2, 'c'); dig(c, n, u+.1, D-.1, .46); scaleto(c, mound, (-.1, -.5, .04), ramp(u+.3, D-.2, .15), ramp(u+.3, D-.2, .2), one); pops(c, balls, u+.4, .25); c.plus(c.W[0], lambda q: dict(roll=5*math.sin(q*5), ant=12*math.sin(q*9)) if q > u else {}); c.eyes_[c.W[0]] = ((0, 'think'), (t, 'happy')); sight(c, (0, dict(f=-.3, r=.3)), (t, dict(f=-.3, r=.2)), (u, dict(f=-1.3, r=.1, u=.45)), (D, dict(f=-1.1, r=.05, u=.5)))
@mv('e7')
def _(c):
    D = c.D; c.W[0].pose(x=1.95); [setattr(o, 'hide_render', True) for o in T.kids(c.r('outsign'))]; bar = [o for o in c.tops if o.type == 'MESH' and abs(o.location.y-.82) < .001][0]; x0 = -2.95; f = lambda d: x0+5.2*d/270; q = {66: c.at('중간이'), 18: c.at('빠르면'), 254: c.at('느리면')}; a0 = c.at('며칠')
    for d, w in ((18, '빠르면'), (66, '중간'), (254, '느리면')):
        dot = min((o for o in c.tops if o.type == 'MESH'), key=lambda o: abs(o.location.x-f(d))+abs(o.location.y-.78)*9+abs(o.location.z-1.75)); k = 1.35 if d == 66 else 1
        for o in (dot, c.font(f'{d}일'), c.font(w)): c.off(o, [(0, {'k': 0}), (q[d], {}), (q[d]+.25, {'k': k}, 'back'), *([(q[d]+.6, {'k': 1})] if d == 66 else [])])
        c.snd(q[d], 'd' if d == 66 else 'p'); wave(c, (f(d), .7, 1.75), q[d], '#FFD21A' if d == 66 else '#8FE3FF', .8, False, .5, .03)
    L, S = bar.location.copy(), bar.scale.copy(); a, b = f(18), f(254)
    def g(t): e = a+(b-a)*(.203*eio((t-q[18]-.1)/.5)+.797*eio((t-q[254]+.25)/.6)); e = max(a+.01, e); bar.location.x = (a+e)/2; bar.scale.x = (e-a)/(b-a); bar.hide_render = t < q[18]
    c.fs.append(g); mark(c, '며칠?', -.3, -.1, 2.25, .15, '#FFFFFF', .62, t1=q[66]-.1); run = ball(.13, '#8FE3FF', None, (x0, .7, 1.75), emit=2.5); c.fs.append(lambda t: (setattr(run.location, 'x', x0+5.2*eio((t-.2)/(a0+.6))*.244), setattr(run, 'hide_render', t > q[66]))); c.hits.append((q[66], .06)); c.plus(c.W[0], nod([0], 0) if 0 else (lambda t: dict(roll=6*math.sin(t*4)))); [c.snd(.25+.22*i, 'c') for i in range(4)]
    sight(c, (0, dict(f=-.1, r=0)), (q[66]-.3, dict(f=.1, r=-.1)), (q[66], dict(f=.7, r=-.8), 'out'), (q[18]-.1, dict(f=.6, r=-.7)), (q[254]+.1, dict(f=-.35, r=.0), 'io'), (D, dict(f=-.3, r=.05)))
@mv('e8')
def _(c):
    w, D = c.W[0], c.D; t = c.at('무전기가')-.3; c.key(w, [(0, {'ant': -8, 'roll': 0}), (t, {}), (t+.5, {'ant': 78, 'roll': -6}, 'bounce'), (D, {})]); c.eyes_[w] = ((0, 'happy'), (t-.35, 'think'), (t+.15, 'flat'), (t+.6, 'sad')); c.snd(t+.25, 'c'); c.swa = .02
    for i in range(3): o = ball(.065, '#CFE4FF', None, (.75+.2*i, -.4, 1.75), emit=1.5); u = t+.3+.3*i; c.off(o, [(0, {'k': 0}), (u, {}), (u+.15, {'k': 1}, 'back')]); c.snd(u, 'p')
    sight(c, (0, dict(f=-.45)), (t, dict(f=-.3)), (D, dict(f=.25)))
@mv('e9')
def _(c):
    b, n, D = c.B, c.N, c.D; t = .9; L = [q['r'] for q in c.R['lunch']]; [setattr(o.location, 'z', o.location.z-.36) for o in L]; b.pose(lf=48, rf=48, lb=42, rb=42); X = lambda u: 1.9*(1-eio(u/t)); c.walk(b, (0, t), hz=10); c.key(b, [(0, {'x': .55+1.9, 'px': -.6}), (t, {'x': .55}), (c.at('길을 잘못'), {}), (c.at('길을 잘못')+.25, {'px': .95, 'pz': .5, 'ht': 24, 'eo': .5}), (c.at('10년'), {}), (D, {'ht': 30, 'hr': 5})])
    for j, o in enumerate(L): P = o.location.copy(); c.fs.append(lambda u, o=o, P=P, j=j: (setattr(o, 'location', (P.x+X(u), P.y, P.z+.04*abs(math.sin(u*10))*(u < t)*(1+j))), setattr(o.rotation_euler, 'y', R((3+3*j)*math.sin(u*10))*(u < t))))
    c.gust(.5, .2); [c.snd(.1+.2*i, 'r') for i in range(4)]; c.key(n, [(0, {'turn': 10, 'eo': .8}), (.4, {}), (.65, {'turn': 48, 'eo': 1.2}, 'back'), (c.at('10년'), {'eo': 1.1}), (D-.4, {'hr': 12, 'eo': .95})]); c.plus(n, hop(.45, .22)); c.mouth(n, (0, 'flat'), (.5, 'oh'), (D-.9, 'grin')); sweat(c, b, c.at('잘못')+.3, 1); mark(c, '!', -1.1, -.3, 1.95, .5, size=.5, t1=1.5); sight(c, (0, dict(f=-.35, r=.2)), (D, dict(f=.05)))
@mv('e10')
def _(c):
    n, b, D = c.N, c.B, c.D; t = c.at('왜'); L = [q['r'] for q in c.R['lunch']]; 
    for i, o in enumerate(L): c.off(o, [(0, {'k': 1}), (t+.2*i, {}), (t+.12+.2*i, {'k': 1.25, 'dz': .1}, 'out'), (t+.3+.2*i, {'k': 1, 'dz': 0})]); c.snd(t+.2*i, 'P')
    egg = [o for o in c.tops if o.type == 'MESH' and abs(o.location.z-.98) < .01][0]; c.off(egg, [(0, {'dx': .55, 'dz': -.25}), (.25, {}), (.7, {'dx': -.3, 'dz': .12}, 'out'), (1.0, {'dx': -.38, 'dz': -.22}), (D, {})]); c.plus(b, puls([.3], .9, lf=30)); c.key(b, [(0, {'px': -.8}), (t, {}), (t+.3, {'px': .9, 'ht': 22, 'pz': .5})]); c.plus(n, lambda u: dict(hu=5*math.sin(u*10), sq=.02*math.sin(u*10)) if u > .9 else {}); sight(c, (0, dict(f=-.3)), (D, dict(f=.25)))

# ═════════ 6. 첫 발 ═════════
@mv('f1')
def _(c):
    n, b, D = c.N, c.B, c.D; c.expk = [(0, {'e': -1.6}), (D*.75, {'e': 0})]; c.delay[n] = c.delay[b] = -1; br = lambda s_: (lambda t: dict(sq=.03*math.sin(t*3.2+s_), hu=3*math.sin(t*3.2+s_))); c.plus(n, br(0)); c.plus(b, br(1)); c.snd(.15, 'n'); c.snd(D*.6, 'n'); z = text("z", .28, '#FFFFFF', None, (-.9, -.3, 1.7), emit=1); c.off(z, [(0, {'k': 0}), (.2, {}), (.6, {'k': 1}), (D, {'dz': .5, 'dx': -.25, 'k': 1.3})]); sight(c, (0, dict(f=-.3)), (D, dict(f=.1)))
@mv('f2')
def _(c):
    D = c.D; t = .55; cup = c.R['cup'][0]['r']; rp = [o for o in c.tops if o.type == 'MESH' and abs(o.location.x-.55) < .001 and .6 < o.location.z < .7]; c.hit(t, 'B', .26); c.hit(t+.75, 't', .05); c.gust(t, .5)
    for i, o in enumerate(rp):
        S = o.scale.copy(); c.fs.append(lambda u, o=o, S=S, i=i: (setattr(o, 'scale', (S.x*((1+.22*math.sin((u-t)*26-i*1.5)*math.exp(-(u-t)*2)) if u > t else .9), S.y*((1+.22*math.sin((u-t)*26-i*1.5)*math.exp(-(u-t)*2)) if u > t else .9), S.z)), setattr(o, 'hide_render', i > 0 and not t < u < t+1.1), setattr(o.location, 'z', .66+.006*i+(.35*bump((u-t)/.3)))))
    c.off(cup, [(0, {}), (t, {}), (t+.13, {'dz': .35, 'db': 7}, 'out'), (t+.3, {'dz': 0, 'db': -4}), (t+.42, {'db': 3}), (t+.55, {'db': 0})]); boom_(c, (.55, -1.1, .75), t, ('#6B3F26', '#A8714A'), 22, 2.6, .07, 1.5, seed=3, life=.9); wave(c, (.55, -1.1, .05), t, '#FFFFFF', 3.4)
    for p, eo in ((c.N, 1.2), (c.B, 1.15)): c.key(p, [(0, {'eo': 0, 'hu': -12, 'bz': 0}), (t, {}), (t+.15, {'eo': eo, 'hu': 4, 'bz': 1.5}, 'out'), (D, {'px': p.p['px']})]); c.plus(p, hop(t, .4)); c.delay[p] = -1
    c.mouth(c.N, (0, 'flat'), (t, 'oh')); sight(c, (0, dict(f=.35)), (t, dict(f=.4)), (t+.12, dict(f=-.1), 'out'), (D, dict(f=.15)))
@mv('f3')
def _(c):
    k = c.K[0]; D = c.D; t = .8; k.pose(z=0, tilt=0, y=1.5); stomp(c, k, t, 7, g=.3); sh = cyl(1.7, .01, '#3F6B3A', None, (.3, 1.2, .07)); c.fs.append(lambda u: (setattr(sh, 'scale', (.3+.7*min(1, u/t),)*2+(1,)), setattr(sh, 'hide_render', u > t))); c.swa = .05; puff(c, (-.8, .4, .1), t, 14, 2.8, '#E9D6B8', .45, up=1.2, d=1.2); sunrays(c, .3, 4.6, 2.2, t, '#FFF1C0', 18, 7, .8, 16); boom_(c, (.3, .5, .3), t, GOLD, 30, 4.5, .09, 1.3, 6, seed=9, life=1.4)
    for p, s_ in ((c.N, -1), (c.B, 1)): c.key(p, [(0, {'hu': 30}), (t, {}), (t+.3, {'x': p.p['x']+.25*s_, 'bow': -14, 'lo': 80, 'ro': 80, 'hu': 24}, 'out'), (D, {'bow': -4, 'hu': 20})])
    c.snd(.1, 'F'); c.snd(t+.25, 'd'); sight(c, (0, dict(f=.2, u=.3)), (t-.05, dict(f=.4, u=0)), (t+.15, dict(f=-.5, u=-.1), 'out'), (D, dict(f=.1, u=-.1, o=-5)))
@mv('f6')
def _(c):
    b, D = c.B, c.D; t = c.at('소파'); u = c.at('이쪽'); b.pose(turn=-10); c.key(b, [(0, {'lf': 20, 'rf': 20, 'ro': 20, 'sq': .88}), (.15, {'lf': 168, 'sq': 1.1, 'z': .2}, 'out'), (.35, {'z': 0, 'sq': .95}), (t, {'sq': 1}), (t+.2, {'rf': 75, 'ro': 80, 'lf': 40}), (u, {}), (u+.18, {'rf': 20, 'ro': 30, 'lf': 95, 'lo': 75, 'bow': 8, 'turn': -40}, 'back')]); c.plus(b, noo(t, u-.05, 14)); c.hit(.3, 'B', .1); c.hit(u+.1, 't', .07); cups = [q['r'] for q in c.R['cup']]
    for i, o in enumerate(cups): x, y, z = o.location; c.fs.append(lambda q, o=o, x=x, y=y, i=i: (setattr(o, 'location', (x+1.2*max(0, q-.2)*(.6+.3*i), y, .75+3.9*max(0, q-.2)-3.1*max(0, q-.2)**2)), setattr(o, 'rotation_euler', (max(0, q-.2)*9, max(0, q-.2)*7+i, 0)), setattr(o, 'hide_render', o.location.z < .05)))
    for i, a in enumerate(c.A): a.pose(turn=-10); c.key(a, [(0, {'lf': 20, 'rf': 20}), (.2, {}), (.4, {'lf': 155, 'rf': 155}, 'back'), (u, {}), (u+.2, {'turn': -78, 'lf': 40, 'rf': 40}), (D, {'x': a.p['x']-1.5})]); c.plus(a, hop(.3+.06*i, .3, 2, .38)); c.walk(a, (u+.2, D), hz=18)
    c.snd(.25, 'w'); boom_(c, (1.6, .2, 1.4), .25, ('#6B3F26', '#FFFFFF'), 16, 2.8, .07, 1, life=.9); card(c, "이쪽!", -2.0, 2.15, u, '#2FA45A', size=.34, rot=-6, y=.9); sight(c, (0, dict(f=-.4)), (u, dict(f=-.5)), (D, dict(f=-.8, r=-.5), 'out'))
@mv('f7')
def _(c):
    D = c.D; t = .5; big = c.A[-1]; rest = c.A[:-1]
    for i, a in enumerate(rest): x = a.p['x']; c.key(a, [(0, {'x': x+3.2, 'turn': -75, 'bow': 12, 'lo': 25, 'ro': 25}), (t+.02*i, {'x': x+.1, 'bow': 12}, 'lin'), (t+.15+.02*i, {'x': x, 'bow': -16, 'lo': 75, 'ro': 75}, 'out'), (t+.6, {'bow': 0, 'lo': 30, 'ro': 30, 'turn': -20, 'px': -.5})]); c.walk(a, (0, t+.02*i), hz=19); puff(c, (x-.2, a.p['y']-.1, .05), t+.03*i, 2, .5, '#D9C3A4', .25, seed=i)
    c.snd(0, 'F'); c.hit(t+.1, 'w', .07); u = c.at('여긴'); c.key(big, [(0, {'x': 2.8, 'turn': -75}), (t, {'x': .2}, 'lin'), (t+.2, {'x': .05, 'bow': -12}), (t+.5, {'bow': 0, 'turn': -22}), (u, {}), (u+.25, {'lo': 75, 'ro': 80, 'lf': 50, 'rf': 50, 'hr': 14, 'eo': 1.2}, 'back'), (D, {'hr': 8})]); c.walk(big, (0, t), hz=15); big.pose(k=1.45); c.plus(big, noo(u+.3, u+1.0, 16, 9)); mark(c, '?', .85, -1.4, 1.75, u+.1, size=.45); c.key(c.N, [(0, {'rf': 120}), (t, {}), (t+.4, {'rf': 20, 'ro': 20, 'bz': 1.2})]); sight(c, (0, dict(f=-.4, r=.3)), (D, dict(f=-.1)))
@mv('f5')
def _(c):
    n, k, D = c.N, c.K[0], c.D; t = c.at('발이'); c.key(n, [(0, {'z': 0, 'lf': 20, 'rf': 20, 'ro': 20}), (.12, {'sq': .88}), (.3, {'rf': 95, 'ro': 70, 'lf': 165, 'sq': 1}, 'back')]); c.plus(n, hop(.05, .2), hop(t-.1, .45), hop(t+.38, .3)); c.hit(t, 'd', .1); c.key(k, [(0, {}), (t-.1, {}), (t+.05, {'tilt': 16}, 'out'), (t+.25, {'tilt': 0}), (t+.45, {'tilt': 11}), (t+.62, {'tilt': 0})]); c.hit(t+.25, 't', .06); c.snd(t+.62, 't'); sunrays(c, 1.6, 2.2, 1.0, t, '#FFE27A', 16, 3.4, .9, 24); wave(c, (1.6, .6, .07), t+.25, '#FFFFFF', 2.2); boom_(c, (1.5, -.5, .6), t, GOLD, 24, 3.2, .08, 1.1, 5, life=1); c.gust(t+.25, .25); sight(c, (0, dict(f=-.25, r=-.3)), (t, dict(f=-.1, r=-.2)), (t+.25, dict(f=-.3, r=.25), 'out'), (D, dict(f=0, r=.35)))
@mv('f8')
def _(c):
    D = c.D; c.N.pose(x=-1.75, y=-.55, turn=118); c.B.pose(x=1.75, y=-.55, turn=-118); fa = [a for a in c.A if a.p['y'] < -.6]; [a.pose(z=-3) for a in fa]; c.A = [a for a in c.A if a not in fa]; s = [o for o in c.tops if o.type == 'MESH' and abs(o.location.z-.04) < .001][0]; scaleto(c, s, (0, .2, .04), ramp(.4, D-.3, .1), ramp(.4, D-.3, .1), one); r = random.Random(3); [dig(c, a, 0, per=.34, off=r.uniform(0, .3), snd=i % 4 == 0, dirt=i % 2 == 0) for i, a in enumerate(c.A)]; dig(c, c.N, 0, per=.42); dig(c, c.B, 0, per=.42, off=.2, snd=False)
    for i in range(5): puff(c, (r.uniform(-.8, .8), r.uniform(-.3, 1.2), .1), .1+D*.17*i, 7, 1.3, '#E9D6B8', .32, seed=i, up=.9)
    [c.hit(.34*i, 't' if i % 2 else None, .04) for i in range(int(D/.34))]; c.gust(.1, .15); t = D-.35; c.hit(t, 'd', .08); wave(c, (0, .2, .1), t, '#FFE27A', 2.4); sight(c, (0, dict(f=.7, o=-12)), (D, dict(f=.3, o=10), 'io'))
@mv('f9')
def _(c):
    D = c.D; sp = [o for o in c.tops if o.type == 'MESH' and abs(o.location.z-.15) < .001 and o.location.y > -.9]; tile = [o for o in c.tops if o.type == 'MESH' and abs(o.location.z-.05) < .001 and abs(o.location.y-.1) < .01][0]; t = .25 if c.nth == 0 else c.at('1입')
    c.off(tile, [(0, {'k': .02}), (t-.1, {}), (t+.15, {'k': 1.12}, 'out'), (t+.3, {'k': 1})] if c.nth == 0 else [(0, {}), (.2, {'dz': .0}), (.4, {'dz': .1}), (.6, {'dz': 0})]); pops(c, sp, t+.1, .06); [c.fs.append(lambda u, o=o, i=i: o.scale.x > .1 and setattr(o, 'scale', (max(.3, 1+.6*math.sin(u*8+i*2)),)*3)) for i, o in enumerate(sp)]; c.snd(t+.1, 'd'); wave(c, (0, .1, .1), t+.1, '#FFE27A', 1.9)
    if c.nth == 0:
        u = c.at('한 발 나왔'); w = c.at('한 발만큼'); c.key(c.N, [(0, {'bow': 0}), (.4, {'bow': 14}, 'back'), (u, {}), (u+.25, {'bow': 2, 'rf': 88, 'rb': 10, 'hu': -4}), (w, {'rf': 80}), (D, {})]); c.plus(c.N, nod([w, w+.35], 12)); c.plus(c.B, nod([w+.1, w+.5], 10)); [c.plus(a, nod([w+.05*i], 14)) for i, a in enumerate(c.A)]
        fo = T.footprint(0, .15, .42, 0, '#B98A54'); fo.location.z = .07; c.off(fo, [(0, {'k': 0}), (u, {}), (u+.2, {'k': 1}, 'back')]); c.snd(u, 't'); sight(c, (0, dict(f=-.1)), (u, dict(f=.4)), (D, dict(f=.9, u=-.1)))
    else:
        fo = T.footprint(0, .15, .42, 0, '#B98A54'); fo.location.z = .07; c.off(fo, [(0, {'k': 0}), (.3, {}), (.45, {'k': 1}, 'back')]); c.hit(.35, 't', .06); o = text("1", 1.0, '#7CF29A', None, (0, .1, 1.05), emit=1.6); c.off(o, [(0, {'k': 0, 'dz': -.5}), (t, {}), (t+.25, {'k': 1, 'dz': 0}, 'back'), (D, {'db': 6})]); boom_(c, (0, .1, 1.0), t, CONF, 30, 3.4, .07, 1, 5, life=1.1); [c.plus(p, hop(t+.05+.03*i, .25)) for i, p in enumerate(c.A+[c.N])]; c.plus(c.B, nod([t+.2], 12)); c.smile(c.N, (t, True)); sight(c, (0, dict(f=.3)), (D, dict(f=.6, o=6)))
@mv('f10')
def _(c):
    m, D = c.men[0], c.D; t = c.at('바로'); rain = [o for o in c.tops if o.type == 'MESH' and len(o.data.vertices) == 10]; [c.fs.append(lambda u, o=o, L=o.location.copy(): setattr(o, 'location', (L.x-.12*((7*u) % 3.6)+.2, L.y, (L.z-7*u) % 3.9))) for o in rain]; c.snd(0, 'r'); [c.snd(.2*i, 'r') for i in range(1, int(D/.2))]
    manmove(c, m, [(0, {}), (t-.3, {}), (t, {'turn': 185}), (t+.6, {'y': 1.55}, 'lin'), (D, {})], [(t-.1, t+.6)]); m.hk = [(0, {'h': -18}), (.35, {'h': 0}, 'out'), (t-.35, {}), (t-.1, {'h': -14})]; door = [o for o in c.tops if o.type == 'EMPTY' and abs(o.location.x-.42) < .01][0]; c.off(door, [(0, {}), (t+.5, {}), (t+.75, {'dc': -106+0}, 'lin')]); c.hit(t+.74, 't', .09); sight(c, (0, dict(f=-.3)), (D, dict(f=.35)))
@mv('f12')
def _(c):
    n, D = c.N, c.D; t = c.at('1.')-.05; flip(c, nums(c), [(0, '0'), (t, '1')]); c.hit(t, 'B', .12); wave(c, (.75, .9, 2.0), t, '#7CF29A', 2.4, False); boom_(c, (.75, .8, 2.0), t, ('#7CF29A', '#FFFFFF', '#FFD24A'), 34, 3.6, .08, .8, 6, life=1.1); g = c.r('glow'); c.fs.append(lambda u: setattr(g.data, 'energy', 10+120*(u > t))); lev = [o for o in c.tops if o.type == 'MESH' and abs(o.location.x+.85) < .01 and abs(o.location.z-1.75) < .01]; [c.off(o, [(0, {'db': -35}), (t-.15, {}), (t, {'db': 30}, 'lin')]) for o in lev]
    c.key(n, [(0, {'rf': 130, 'eo': 1}), (t-.15, {}), (t, {'rf': 85}, 'lin'), (t+.25, {'rf': 160, 'lf': 160}, 'back')]); c.smile(n, (0, False), (t, True)); c.plus(n, hop(t+.05, .35)); [c.plus(a, hop(t+.08+.06*i, .25)) for i, a in enumerate(c.A)]; sight(c, (0, dict(f=-.1)), (t, dict(f=.1)), (t+.2, dict(f=.5, u=.15, r=.2), 'out'), (D, dict(f=.55, u=.15, r=.2)))
@mv('f13')
def _(c):
    n, b, D = c.N, c.B, c.D; c.key(b, [(0, {'lf': 165, 'rf': 165, 'eo': 1, 'px': 0}), (D*.5, {}), (D*.58, {'px': -1.1, 'eo': 1.25}), (D, {})]); c.smile(b, (0, True), (D*.5, False)); c.plus(b, hop(.05, .3, 2, .4)); c.snd(.35, 't'); c.key(n, [(0, {'ht': -8, 'px': -.3}), (.35, {}), (.6, {'ht': 14, 'px': .9, 'bz': 1.5, 'eo': 1.15}, 'back'), (D*.6, {'bow': 8}), (D, {'hr': 10})]); mark(c, '!', .8, -.3, 2.25, D*.55, size=.45); sight(c, (0, dict(f=-.3)), (D, dict(f=.15, r=.15)))
@mv('f14')
def _(c):
    b, n, D = c.B, c.N, c.D; c.key(b, [(0, {'lf': 168, 'rf': 168, 'roll': 0, 'eo': 1, 'turn': -6}), (.15, {}), (.5, {'lf': 168, 'rf': 150, 'roll': 12, 'eo': 0, 'turn': 22, 'sq': 1.07}, 'io'), (D-.35, {}), (D, {'lf': 40, 'rf': 40, 'sq': .97, 'roll': 2})]); c.mouth(b, (0, 'flat'), (.25, 'oh')); c.plus(b, lambda u: dict(mo=.5*bump((u-.25)/1.0))); c.snd(.3, 'n'); c.plus(n, lambda u: dict(sq=.025*math.sin(u*22), bow=3*math.sin(u*22)) if u > .6 else {})

# ═════════ 7. 12일째 ═════════
@mv('g1')
def _(c):
    D = c.D; e = c.r('board'); e.location = (-1.95, -.55, 1.75); W = ['2', '3', '5', '8', '11']; ts = [max(.05, c.at(w)) for w in ('2,', '3,', '5,', '8,', '11')]; flip(c, nums(c), [(0, '1')]+list(zip(ts, W))); Y = [1.0, 1.6, 2.4, 3.4, 4.6]; pt = c.R['path'][0]['new'][0]; c.N.pose(hat=.1)
    for o in [o for q in c.R['grassm'] for o in q['new']]: bpy.data.objects.remove(o)
    c.R['grassm'] = []; T.REC_ = 0; T.grassm(-7, 7, -.3, 7, 3400, 2.0, 34, (lambda x, y: abs(x-.3-.18*y) >= .62), cs=DJ)
    for i in range(5):
        a = Y[i-1] if i else .5; b = Y[i]; T.grassm(-.6, 1.8, a, b+(0 if i < 4 else 0), 260, 1.5, 50+i, (lambda x, y: abs(x-.3-.18*y) < .6), cs=DJ); L = REC['grassm'][-1]['new']; [c.grow.__setitem__(o, ramp(ts[i]-.1, ts[i]+.22, 1, 0)) for o in L]; puff(c, (.3+.18*(a+b)/2, (a+b)/2, .1), ts[i], 5, .8, '#E9D6B8', .3, seed=i); c.snd(ts[i], 't')
    c.R['grassm'] = REC['grassm'][-6:]; bpy.data.objects.remove(pt); tiles = []
    for i in range(6): a = -3 if i == 0 else Y[i-1]; b = Y[min(i, 4)] if i < 5 else 7; 
    for i in range(6):
        a, b = ((-3, .5), (.5, 1.0), (1.0, 1.6), (1.6, 2.4), (2.4, 3.4), (3.4, 4.8))[i]; o = box((1.1, b-a+.02, .04), TILE, None, (.3+.18*(a+b)/2, (a+b)/2, .05), (0, 0, -10 if i else -4), bev=0, rough=.9); t = 0 if i == 0 else ts[i-1]; i and c.off(o, [(0, {'k': 0, 'dz': .5}), (t, {}), (t+.2, {'k': 1, 'dz': 0}, 'out')])
    c.N.pose(hu=6, bow=10); dig(c, c.N, 0, per=.5); [c.key(a, [(0, {'y': .2}), (D, {'y': 3.2})]) for a in c.A]; c.A[0].pose(x=-.05); c.A[1].pose(x=1.15); [dig(c, a, 0, per=.4, off=.1*i, snd=False, dirt=False) for i, a in enumerate(c.A)]; [c.hits.append((t, .05)) for t in ts]; sight(c, (0, dict(f=-.3, u=.3)), (D, dict(f=-.3, u=.6, r=-.05)))
@scene('g3')
def _(): T.morning(36, .9, sgn=False); T.N_(x=-.72, turn=30, hat=None, mouth='grin', eo=1, px=.7, pz=.5, hu=2); T.B_(x=.85, turn=-38, mouth='flat', eo=.55, px=-.4, pz=-.5, lf=45, rf=45, lb=40, rb=40, lo=-8, ro=-8); T.lit('dusk'); T.two(4.3, 1.55, 0, 0, 1.15, 42)
def crown(c, h, n, t0, t1, hand, tilt=150, pz=0):
    """안전모를 들고 있다가 상대 머리에 씌운다. hand = 손 위치"""
    bpy.context.view_layer.update(); n.pose(hr=0); tr = lambda: n.head.matrix_world@Matrix.Translation((0, 0, .5))
    P = Vector(hand)
    def f(t):
        u = eio((t-t0)/(t1-t0)); bpy.context.view_layer.update(); M = tr(); q = P.lerp(M.translation, u); q.z += .75*math.sin(math.pi*u)*(.6 if u < 1 else 0); q.y -= .35*math.sin(math.pi*u); e = M.to_euler(); a = R(tilt)*(1-eio((t-t0)/(t1-t0)*1.25)); h.location = q; h.rotation_euler = (e.x*u+a, e.y*u+.06*math.sin(t*5)*(1-u), e.z*u+R(20)*(1-u))
    c.fs.append(f)
@mv('g3')
def _(c):
    n, b, D = c.N, c.B, c.D; h = T.helmet3(None, T.YEL, (0, 0, 0)); hp = (.2, -.72, .68); tw = box((.5, .42, .12), '#F7D9A0', None, (0, 0, 0), bev=.05); box((.5, .1, .125), '#FF8A5A', tw, (0, .1, 0), bev=.01); t0 = c.at('이제')-.75; t1 = t0+.65; i0 = .75; i1 = 1.15; crown(c, h, n, t0, t1, hp, 155)
    c.fs.append(lambda t: (setattr(tw, 'location', Vector((.55, -.85, 1.75)).lerp(Vector((.2, -.72, .8)), eio((t-i0)/(i1-i0)))), setattr(tw, 'rotation_euler', (0, .5*math.sin(t*6)*(t < i1), 0)), T.part(T.kids(tw), t < i1+.3), setattr(tw, 'scale', (1, 1, 1-.5*eio((t-i1+.1)/.2)))))
    c.key(b, [(0, {'rf': 62}), (.25, {'rf': 95, 'rb': 60}), (i1, {'rf': 62, 'rb': 40}), (i1+.1, {'rf': 72}), (i1+.25, {'rf': 62}), (i1+.35, {'rf': 72}), (i1+.5, {'rf': 62}), (t0, {}), (t1, {'lf': 105, 'rf': 105, 'lb': 15, 'rb': 15, 'bow': 8}), (t1+.5, {'lf': 20, 'rf': 20, 'bow': 0}), (D, {'px': .6, 'ht': 12})]); c.snd(i1, 'p'); c.snd(i1+.25, 'r'); c.hit(t1, 'P', .04); c.key(n, [(0, {'pz': .2}), (t0, {'pz': .9, 'eo': 1}), (t1-.03, {'eo': .3}), (t1, {'sq': .92}), (t1+.2, {'sq': 1.03, 'eo': 1.25, 'bz': 1}, 'back'), (D, {'sq': 1})]); c.fs.append(lambda t: [setattr(o, 'hide_render', t > t1-.2) for o, _ in n.brows]+[setattr(o, 'hide_render', t > t1-.2) for o in n.tuft]); c.smile(n, (D-.55, True)); c.snd(t1+.2, 'd'); boom_(c, (-.7, -.5, 1.75), t1+.1, GOLD, 12, 1.6, .05, 1, 4, life=.7); sight(c, (0, dict(f=-.1, r=.12)), (t0, dict(f=.15)), (D, dict(f=.35, r=-.25)))
@mv('g4')
def _(c):
    s, D = c.S[0], c.D; t = c.at('오늘'); siren(c, e=260, hz=7); c.key(s, [(0, {'siren': 0, 'z': 5}), (t-.35, {}), (t, {'z': 2.55, 'siren': 1}, 'back')]); s.pose(z=2.55, siren=1); c.snd(t-.1, 'A'); c.hit(t-.05, 't', .06); wave(c, (0, .4, 2.3), t, '#FF8A6A', 2.4, False)
    for i, p in enumerate(c.M+c.A): c.key(p, [(0, {'hu': -4}), (t-.2, {}), (t+.1, {'hu': 20}, 'back'), (D-.6, {}), (D-.25, {'hu': -12, 'bow': 9, **({'sq': .93} if p in c.M else {})})])
    dig(c, c.B, 0, t-.3, .45); [dig(c, a, 0, t-.3, .45, off=.1*i, snd=False) for i, a in enumerate(c.A)]; c.hits.append((D-.3, .03)); sight(c, (0, dict(f=.2, u=-.1)), (t, dict(f=-.3, u=.15), 'io'), (D, dict(f=-.1, u=.12)))
@mv('g5')
def _(c):
    D = c.D; big = c.A[-1]; rest = c.A[:-1]; t = c.at('오시면')
    for i, a in enumerate(rest): c.key(a, [(0, {}), (D, {'x': a.p['x']+2.6}, 'lin')]); c.walk(a, (0, D), hz=9); c.plus(a, lambda u, i=i: dict(ht=-70*bump((u-.5-.1*i)/.8)))
    big.pose(k=1.5, y=-.5); c.key(big, [(0, {'lf': 15, 'bow': 0}), (.15, {}), (.45, {'bow': 34, 'hu': -16}, 'out'), (.95, {}), (1.2, {'bow': 0, 'hu': -4}), (t+.4, {}), (t+.7, {'turn': 70, 'lf': 20, 'eo': .4}), (D, {'x': 1.7})]); c.walk(big, (t+.7, D), hz=9); c.key(c.N, [(0, {'rf': 20}), (.3, {}), (t, {'rf': 70, 'ro': 15}), (D-.3, {'rf': 20, 'hu': -12}), (D, {'px': .95})]); [c.snd(.3+.3*i, 't') for i in range(int(D/.3)-1)]; sight(c, (0, dict(f=-.2, r=-.1)), (D, dict(f=.05, r=.1)))
@mv('g6')
def _(c):
    n, b, D = c.N, c.B, c.D; w = c.W[0]; t = c.at('처음부터'); c.key(n, [(0, {'eo': .9, 'hu': -10}), (.3, {'hu': 0, 'eo': 1.1}), (t, {}), (t+.25, {'lf': 130, 'rf': 130, 'lb': 60, 'rb': 60, 'lo': 15, 'ro': 15, 'sq': .95}, 'back')]); c.plus(n, noo(t+.3, D, 9, 11)); c.key(w, [(0, {'x': .7, 'z': .6, 'roll': 20}), (t-.1, {}), (t+.35, {'x': .08, 'z': .98, 'roll': 0}, 'back')]); c.key(b, [(0, {'lf': 40, 'lb': 20}), (t-.1, {}), (t+.35, {'lf': 92, 'lb': 5}, 'back')]); c.eyes_[w] = ((0, 'flat'), (t+.4, 'happy')); c.snd(t+.35, 'd'); mark(c, '?', -.7, -.2, 2.1, .6, size=.5)
@mv('e2')
def _(c):
    w, D = c.W[0], c.D; t = c.at('하루'); u = c.at('큰'); c.plus(w, lambda q: dict(roll=16*math.sin(q*13)*(q < t-.1)*min(1, q*8), z=.14*abs(math.sin((q-u)*8))*math.exp(-(q-u)*2)*(q > u))); c.snd(.1, 'd'); W = []
    for i in range(7):      # 하루 빠진 줄도 그대로 이어진다
        x = -1.5+.5*i; gap = i == 3; o = box((.38, .05, .38), '#3A4A5C' if gap else '#58B86B', None, (x, -.55, 1.84), bev=.04, emit=0 if gap else .5); q = t+.1*i-.1; c.off(o, [(0, {'k': 0}), (q, {}), (q+.18, {'k': 1}, 'back')]); c.loose(o, D*.8, .2, .2) if 0 else None; W.append(o)
        if not gap: [link_(o, a) for a in ((-.05, -.04, 45), (.05, .0, -45))]
        i % 2 == 0 and c.snd(q, 'p')
    w.pose(k=1.25); wave(c, (0, -.4, .95), u, '#58E07B', 1.6, False); c.snd(u, 'd'); c.fitt = (D*.9,); sight(c, (0, dict(f=-1.7, u=.3)), (D, dict(f=-1.4, u=.3)))
def link_(o, a): x, z, r = a; box((.07, .03, .16 if r > 0 else .25), '#FFFFFF', o, (x, -.04, z), (0, -r if r > 0 else -r-5, 0), bev=.01, emit=.5)
@mv('g7')
def _(c):
    n, D = c.N, c.D; e = c.r('outsign'); e.location = (.78, -.3, .05); t = c.at('불을')+.2; l = [o for o in c.R['lamp'][0]['new'] if o.type == 'LIGHT'][0]; bulb = [o for o in c.R['lamp'][0]['new'] if o.type == 'MESH'][-1]; c.expk = [(0, {'e': -.5}), (t, {}), (t+.02, {'e': .95}, 'cut'), (D, {'e': 1.0})]; c.fs.append(lambda u: (setattr(l.data, 'energy', 230 if u > t and not t+.1 < u < t+.2 else 0), setattr(bulb, 'hide_render', u < t))); c.snd(t, 'c'); c.snd(t+.15, 'd'); wave(c, (.9, .1, 1.6), t, '#FFE7A0', 1.6, False)
    c.key(n, [(0, {'eo': .8, 'hr': 0, 'hu': 4, 'rf': 110}), (t, {}), (t+.3, {'rf': 60, 'eo': .7}), (t+.9, {'hr': 14, 'hu': -10, 'eo': 0}), (D, {})]); c.plus(n, lambda u: dict(sq=.03*math.sin(u*3)) if u > t+.8 else {}); c.snd(D-.6, 'n'); zt = t+1.0
    for w, q in (('Z', zt), ('z', zt+.3)): c.off(c.font(w), [(0, {'k': 0}), (q, {}), (q+.25, {'k': 1}, 'back'), (D, {'dz': .15})])
    fl = [ball(.03, '#FFF2A0', None, (0, 0, 0), emit=5) for _ in range(9)]; r = random.Random(3); A = [(r.uniform(-2.6, 2.6), r.uniform(-.6, .6), r.uniform(.8, 2.4), r.uniform(0, 6)) for _ in fl]; c.fs.append(lambda u: [(setattr(o, 'location', (x+.3*math.sin(u*1.3+p), y, z+.2*math.sin(u*1.9+p))), setattr(o, 'hide_render', u < t)) for o, (x, y, z, p) in zip(fl, A)]); sight(c, (0, dict(f=.1)), (D, dict(f=1.0, r=.15)))
@mv('g8')
def _(c):
    n, k, D = c.N, c.K[0], c.D; t = c.at('쿵'); stomp(c, k, t, 6, g=.24); w = c.at('왔어요'); c.expk = [(0, {'e': -.7}), (t, {'e': -.35}), (t+.25, {'e': .1}, 'out')]; c.key(n, [(0, {'eo': .25, 'hu': -14, 'tear': 0, 'bz': 0, 'pz': -.5}), (t, {}), (t+.15, {'eo': 1.25, 'hu': 10, 'bz': 1.4, 'pz': .7}, 'out'), (w, {}), (w+.25, {'lf': 155, 'rf': 155, 'tear': .5}, 'back'), (D, {'tear': .95})]); c.mouth(n, (0, 'flat'), (t, 'oh'), (w, 'open')); c.plus(n, hop(w, .42, 3, .4)); sunrays(c, 1.9, 2.3, 1.2, w, '#FFE9A8', 16, 4, .8, 20); boom_(c, (1.8, -.4, .7), w, GOLD, 26, 3.6, .08, 1.2, 5, life=1.2); c.snd(w, 'd'); sight(c, (0, dict(f=-.1, r=-.5)), (t, dict(f=0, r=-.3)), (t+.3, dict(f=-.3, r=.2), 'out'), (D, dict(f=.1, r=.1)))
@mv('g9')
def _(c):
    n, b, D = c.N, c.B, c.D; c.key(n, [(0, {'hat': .05, 'lf': 20, 'rf': 20, 'lb': 20, 'rb': 20, 'tear': .8}), (.25, {'lf': 150, 'rf': 150, 'lb': 60, 'rb': 60}, 'back'), (.55, {'hat': 1.1, 'tear': 0, 'sq': .93}, 'out'), (D, {'sq': .97})]); c.snd(.5, 'p'); c.plus(n, lambda u: dict(sq=.025*math.sin(u*24)) if u > .6 else {}); c.key(b, [(0, {'bow': 4}), (.5, {}), (.8, {'bow': 18, 'ht': -6}, 'back')])
@mv('g10')
def _(c):
    n, b, D = c.N, c.B, c.D; c.key(b, [(0, {'turn': -10, 'rf': 20, 'rb': 20, 'tear': .5, 'eo': .6}), (.15, {}), (.5, {'turn': 48, 'rf': 112, 'rb': 68, 'eo': 0, 'tear': .8}, 'out'), (D, {})]); c.plus(b, lambda u: dict(rf=9*math.sin(u*17), sq=.02*math.sin(u*17)) if u > .5 else {}); c.snd(.6, 'n'); c.key(n, [(0, {'px': .3}), (.5, {'px': .9}), (D, {'hr': 10, 'x': -.85})])

# ═════════ 8. 소파의 반격 ═════════
@mv('h1')
def _(c):
    s, D = c.F[0], c.D; [setattr(o.location, 'z', o.location.z-(.55 if o.location.y < 6 else 1.9)) for o in c.tops if o.location.z > 4.4 and (4.7 < o.location.y < 5 or abs(o.location.y-10) < .01) and o.type != 'EMPTY']; t = c.at('소파')+.1; u = c.at('네온사인이'); bn = [o for o in c.tops if o.location.z > 3.8 and 4.7 < o.location.y < 5]; bulbs = [o for o in c.tops if o.type == 'MESH' and abs(o.location.z-4.6) < .01]; fw = [o for o in c.tops if o.type == 'MESH' and abs(o.location.y-10) < .01]; c.expk = [(0, {'e': -1.5}), (t, {}), (t+.03, {'e': .3}, 'cut'), (u, {}), (u+.05, {'e': .75}, 'cut')]
    for o in bn: o not in bulbs and c.off(o, [(0, {'dz': 3}), (u-.25, {}), (u, {'dz': 0}, 'bounce')])
    for i, o in enumerate(bulbs): c.fs.append(lambda q, o=o, i=i: setattr(o, 'hide_render', q < u or (int(q*8)+i) % 3 == 0))
    for o in fw: cx, cz = [(-4.6, 4.5), (4.4, 5.1), (-1.2, 5.9)][min(range(3), key=lambda j: math.hypot(o.location.x-(-4.6, 4.4, -1.2)[j], o.location.z-(4.5, 5.1, 5.9)[j]))]; L = o.location.copy(); ph = {-4.6: 0, 4.4: .35, -1.2: .7}[cx]; c.fs.append(lambda q, o=o, L=L, cx=cx, cz=cz, ph=ph: (lambda v: (setattr(o, 'location', (cx+(L.x-cx)*1.25*out(v), L.y, cz+(L.z-cz)*1.25*out(v)-.4*v*v)), setattr(o, 'scale', (max(.01, 1.3*(1-v)),)*3), setattr(o, 'hide_render', q < u+ph)))(((q-u-ph)/.95) % 1))
    c.key(s, [(0, {'eo': .1, 'larm': 0, 'rarm': 0}), (u, {}), (u+.25, {'eo': .8, 'larm': 26, 'rarm': 26}, 'back'), (D, {'larm': 14, 'rarm': 14})]); c.plus(s, lambda q: dict(z=.18*abs(math.sin((q-u)*9))*math.exp(-(q-u)*1.5)) if q > u else {}); g = c.r('glow'); c.fs.append(lambda q: setattr(g.data, 'energy', 0 if q < u else 320+140*math.sin(q*16))); c.hit(u, 'B', .14); [c.snd(u+.3+.35*i, 'P') for i in range(3)]; c.snd(t, 'c'); c.fit = False; sight(c, (0, dict(f=1.0)), (u-.1, dict(f=1.3)), (u+.2, dict(f=-1.0, u=.1), 'out'), (D, dict(f=-.2, u=.15)))
@scene('h2')
def _(): T.neon(); T.SofaC(x=0, y=4.6, k=1.5, eo=.7); T.N_(x=-1.55, y=-.4, turn=40, hat=.05, mouth='flat', br=10, px=.7); T.B_(x=1.55, y=-.4, turn=-38, px=-.6, mouth='flat', eo=.55); T.glow((1.5, -2.4, 2), 40, (1, .55, .85)); T.glow((-2, -2, 2), 30, (.6, .8, 1)); T.glow((0, 2.6, 3), 160, (1, .5, .8)); T.lit('night'); T.cam((0, -5.4, 1.75), (0, 0, 1.3), 38)
@mv('h2')
def _(c):
    s, n, b, D = c.F[0], c.N, c.B, c.D; t = c.at('불'); c.plus(s, lambda u: dict(rarm=22+22*math.sin(u*6), larm=8)); c.key(s, [(0, {'eo': .5}), (t, {}), (t+.3, {'eo': .95}, 'back')]); c.key(n, [(0, {'turn': 30}), (.3, {}), (.7, {'turn': 130, 'hu': 4}), (t-.1, {}), (t+.25, {'turn': 50, 'eo': 1.15}, 'back')]); c.key(b, [(0, {}), (.5, {'hu': -8, 'eo': .4}), (t, {'turn': -60}), (D, {'turn': -120, 'hu': 4})]); c.plus(b, noo(.4, 1.2, 10, 8)); B = []
    for k in (-1, 1):
        for i in range(8): o = ball(.1, ('#FF6FA8', '#FFE27A', '#7CE0FF')[i % 3], None, (k*1.95, 4.3, .5+.34*i), emit=5); B.append(o); c.fs.append(lambda u, o=o, i=i: setattr(o, 'hide_render', (int(u*9)-i) % 4 == 0))
    for i in range(7): o = ball(.1, ('#FF6FA8', '#FFE27A', '#7CE0FF')[i % 3], None, (-1.62+.54*i, 4.3, 3.15), emit=5); c.fs.append(lambda u, o=o, i=i: setattr(o, 'hide_render', (int(u*9)-i) % 4 == 0))
    g = c.r('glow', 2); c.fs.append(lambda u: setattr(g.data, 'energy', 160+110*math.sin(u*9))); c.snd(t, 'c'); c.snd(t+.1, 'd'); sight(c, (0, dict(f=-.2)), (D, dict(f=.5)))
@mv('h3')
def _(c):
    s, D = c.F[0], c.D; s.mouth = 'smile'; t = c.at('딱'); c.key(s, [(0, {'eo': .9, 'lean': -4}), (.5, {'eo': .35}), (c.at('밖에'), {'larm': 20, 'rarm': 20}), (c.at('춥잖'), {'larm': -6, 'rarm': -6}), (t, {'eo': .6}), (t+.2, {'rarm': 42, 'eo': .95}, 'back'), (D-.3, {'eo': .3})]); c.plus(s, lambda u: dict(rarm=11*math.sin(u*9)) if u > t+.2 else dict(rarm=3*math.sin(u*25), larm=3*math.sin(u*25)) if c.at('밖에') < u < t else {}); fl = [o for o in c.tops if o.type == 'MESH' and abs(o.location.y-.5) < .001]; [c.fs.append(lambda u, o=o, L=o.location.copy(), i=i: setattr(o, 'location', (L.x+.2*math.sin(u*1.5+i), L.y-.9, 1+(L.z-1+.55*u) % 2.6))) for i, o in enumerate(fl)]; r = random.Random(6)
    for i in range(7):
        h = empty(None); [ball(.1, '#FF5A8A', h, (k*.065, 0, .05), emit=.8) for k in (-1, 1)]; q = cyl(.145, .2, '#FF5A8A', h, (0, 0, -.06), (180, 0, 0), r2=.01, seg=16, emit=.8); q.scale.y = .6; x = (-1, 1)[i % 2]*r.uniform(1.25, 1.9); p = r.random(); c.fs.append(lambda u, h=h, x=x, p=p, q0=t+.12*i: (setattr(h, 'location', (x+.15*math.sin(u*4+p*6), -.7, 1.4+1.3*max(0, u-q0))), setattr(h, 'scale', (max(.001, 1.2*bk((u-q0)/.25)) if u > q0 else .001,)*3)))
    cl = [o for o in c.tops if o.type == 'MESH' and o.data.materials and o.data.materials[0] == mat('#C9B2EC', 1)]; [c.fs.append(lambda u, o=o, L=o.location.copy(), i=i: setattr(o.location, 'x', L.x+.12*math.sin(u*1.2+i))) for i, o in enumerate(cl)]; c.snd(.2, 'd'); c.snd(t, 'P'); sight(c, (0, dict(f=-.3)), (D, dict(f=.7, w=-3)))
@mv('h4')
def _(c):
    s, D = c.S[0], c.D; siren(c, e=330, hz=5); t = c.at('딱'); c.snd(.1, 'A'); c.key(s, [(0, {'z': 2.05, 'roll': 4, 'eo': .9}), (t, {'eo': .55}), (D, {'z': 1.8, 'roll': -9, 'eo': .25, 'tilt': 7})]); c.expk = [(0, {'e': .3}), (t, {}), (t+.1, {'e': -.3}), (t+.2, {'e': .2}), (D*.75, {}), (D*.78, {'e': -.5}), (D*.82, {'e': .1}), (D, {'e': -.2})]; [wave(c, (0, -.75, 1.6), t+.5*i, '#FF9A7A', 2.0, False, .9, .025) for i in range(3)]; c.snd(t+.6, 'n'); sight(c, (0, dict(f=-.6)), (D, dict(f=.2, w=5)))
@scene('h5')
def _(): T.mind(9, '#C9586E', '#E27A8D', '#EE97A6'); T.ants(13, .6, 4.2, -.2, 2.2, 5, turn=20); T.B_(x=1.0, y=.1, turn=10, eo=.6); T.N_(x=-3.2, y=-.1, turn=50, hat=.05, eo=1.1); T.sign("소파", .36, 1.2, .55, '#1F8A4C', '#FFFFFF', None, (-1.7, 1.2, 1.9)); cyl(.05, 1.7, '#8A95A8', None, (-1.7, 1.27, .85)); text("←", .01, '#FFFFFF'); T.lit('red'); T.cam((.3, -5.6, 1.6), (.3, 0, 1.1), 37)
@mv('h5')
def _(c):
    D = c.D; t = .55; siren(c, e=260)
    for i, a in enumerate(c.A): q = t+.03*i; c.key(a, [(0, {'turn': 20}), (q, {}), (q+.2, {'turn': -72, 'bow': 8}, 'back'), (q+.45, {}), (D, {'x': a.p['x']-2.2}, 'lin')]); c.walk(a, (q+.45, D), hz=10)
    c.hit(t+.25, 't', .08); c.snd(t, 'w'); c.key(c.B, [(0, {}), (t+.3, {}), (t+.7, {'turn': -60, 'eo': .5, 'hu': -6}), (D, {'x': .1}, 'lin')]); c.walk(c.B, (t+.7, D), hz=8); c.key(c.N, [(0, {}), (D-.95, {}), (D, {'x': -2.0, 'eo': 1.2}, 'out')]); c.walk(c.N, (D-.95, D-.2), hz=18); c.off(c.r('sign'), [(0, {}), (t, {}), (t+.2, {'k': 1.25}, 'back'), (t+.5, {'k': 1}), (D, {'k': 1.1})]); c.key_ = 0; [c.snd(t+.5+.28*i, 't') for i in range(int((D-t-.5)/.28))]; sight(c, (0, dict(f=-.2, r=.4)), (D, dict(f=-.1, r=-.6)))
@mv('h6')
def _(c):
    n, b, D = c.N, c.B, c.D; t = .7; u = c.at('말씀'); n.pose(hat=.05); c.walk(n, (0, .5), hz=18); c.key(n, [(0, {'x': -3.4, 'lo': 10, 'rf': 20}), (.5, {'x': -.95}, 'lin'), (t, {'lo': 88, 'ro': 88, 'rf': 0, 'lf': 0, 'bow': -4, 'sq': .9}, 'back'), (t+.25, {'sq': 1}), (u, {}), (u+.15, {'bow': 12, 'eo': 1.2, 'rf': 95, 'ro': 8}, 'out'), (D, {'bow': 9})]); c.walk(b, (0, t), hz=9); c.key(b, [(0, {'x': 1.9, 'eo': .5}), (t, {'x': .95}, 'lin'), (t+.12, {'bow': -14, 'eo': 1.1, 'bz': .6}, 'out'), (t+.45, {'bow': -4}), (D, {'hr': 4})]); c.hit(t, 't', .1); puff(c, (-.9, -.2, .05), t, 7, 1.0, '#F3C0C4', .28); c.hit(u, 'B', .1); wave(c, (-.5, -.5, 1.25), u, '#FFFFFF', 1.8, False); c.shake(n, (u, u+.6)); c.mouth(n, (0, 'flat'), (u, 'open')); c.fs.append(lambda q: None); sight(c, (0, dict(f=-.45)), (u, dict(f=-.3)), (u+.2, dict(f=.15, r=-.1), 'out'), (D, dict(f=.25, r=-.1)))
@mv('h7')
def _(c):      # 정적. 다 멈추고 위만 본다.
    D = c.D; P = c.M+c.A; c.fit = False
    for i, p in enumerate(P): d = .1+.02*(i % 7); c.key(p, [(0, {'hu': 0, 'pz': 0}), (d, {}), (d+.35, {'hu': 42, 'pz': 1.2}, 'out')])
    c.expk = [(0, {'e': .15}), (.5, {'e': -.55}), (D, {'e': -.75})]; c.snd(D-.35, 'c'); sight(c, (0, dict(f=-.35)), (D, dict(f=.75, u=.1), 'lin'))
@mv('h8')
def _(c):
    s, D = c.S[0], c.D; t = c.at('나갔다'); s.pose(siren=0); c.key(s, [(0, {'eo': .25, 'br': 0, 'roll': -6, 'z': 1.85}), (t-.2, {}), (t-.05, {'z': 1.75, 'k': 1.22}), (t+.12, {'z': 2.0, 'k': 1.5, 'eo': 1.2, 'br': 10, 'roll': 4}, 'out'), (t+.35, {'k': 1.35, 'z': 1.95, 'roll': 0}, 'back')]); c.expk = [(0, {'e': -2.2}), (t-.15, {'e': -1.7}), (t, {'e': .2}, 'out'), (t+.35, {'e': -.25})]
    for i in range(4): wave(c, (0, -.8, 1.7), t+.16*i, ('#FFFFFF', '#FFE27A', '#58E0A0', '#FFFFFF')[i], 3.6, False, .6)
    boom_(c, (0, -.6, 1.7), t, CONF+GOLD, 90, 6, .1, .9, 5, life=1.6); sunrays(c, 0, 2.7, 1.9, t, '#FFD23A', 18, 9, .75, 46); [c.off(o, [(0, {'k': 0}), (t+.05*i, {}), (t+.2+.05*i, {'k': 1.4}, 'back')]) for i, o in enumerate([o for o in c.tops if o.type == 'MESH' and o.location.z > 2.3 and abs(o.location.y) < .01])]; c.hit(t, 'B', .26); c.snd(t, 'd'); c.snd(t-.35, 'F'); o = text("밖으로", .01, '#FFFFFF') if 0 else None; sight(c, (0, dict(f=.5)), (t-.1, dict(f=.75)), (t+.15, dict(f=-.9), 'out'), (D, dict(f=-.35, w=5)))
@scene('h9')
def _(): T.mind(12); T.N_(x=-1.35, y=.45, turn=30, hat=.02, mouth='oh', eo=1.1, bz=1, px=.6); T.B_(x=.1, y=.1, turn=-6, mouth='oh', eo=1.25, bz=1.6, lf=12, rf=35, lo=24, ro=24); [T.Ant('shovel', x=1.55+.7*i, y=.6, mouth='open', eo=1.1, pz=.8, hu=10) for i in range(3)]; T.lit('dawn'); T.cam((.1, -4.9, 1.45), (.1, 0, 1.1), 40)
@mv('h9')
def _(c):
    b, D = c.B, c.D; t = .75; o = T.shovel3(None, (.72, -.62, .95), (0, 0, 0), 1); c.delay[b] = -1; h = .42      # 손에서 스르르 → 바닥에 툭
    def f(u): q = (u-t)/h; v = min(1, max(0, q)); w = (u-t-h); k = 78*(1-math.exp(-w*9)*math.cos(w*16)) if w > 0 else 0; o.location = (.72+.15*v, -.62-.1*v, .95-.5*v*v if w < 0 else max(.1, .45-.35*min(1, w/.16))); o.rotation_euler = (R(-4*(u < t)*math.sin(u*9)), R(k if w < 0 else min(86, k)), R(-20*v))
    c.fs.append(f); c.key(b, [(0, {'rf': 48, 'eo': .9, 'bz': .4}), (t-.3, {'eo': 1.1}), (t, {'rf': 40, 'eo': 1.3, 'bz': 1.6}), (t+.3, {'rf': 14, 'ro': 20}), (D, {'eo': 1.35})]); c.plus(b, lambda u: dict(rf=2.5*math.sin(u*40)) if u < t else dict(sq=.012*math.sin(u*30))); c.hit(t+h, 't', .1); c.snd(t+h+.14, 'c'); boom_(c, (.95, -.8, .1), t+h, GOLD, 14, 2, .06, .9, life=.6); wave(c, (.9, -.75, .07), t+h, '#FFE27A', 1.5)
    for p in c.A+[c.N]: c.plus(p, hop(t+h, .12)); p in c.A and c.key(p, [(0, {'ht': -10}), (t+h, {}), (t+h+.2, {'ht': -50, 'eo': 1.25})])
    c.expk = [(0, {'e': -.35}), (t+h, {'e': -.2}), (D, {'e': .1})]; sight(c, (0, dict(f=.1)), (t, dict(f=.3)), (D, dict(f=.35, u=-.05)))
@mv('h10')
def _(c):
    b, D = c.B, c.D; t = .25; c.key(b, [(0, {'z': 0, 'sq': .8, 'lf': 20, 'rf': 20, 'bow': 18, 'eo': .2, 'tear': .2}), (t, {}), (t+.16, {'z': .75, 'sq': 1.18, 'lf': 168, 'rf': 150, 'ro': 40, 'bow': -8, 'eo': 1.2, 'tear': .7}, 'out'), (t+.42, {'z': 0, 'sq': .82}), (t+.6, {'sq': 1, 'bow': 0}, 'back')]); c.plus(b, hop(t+.75, .45, 4, .45), lambda u: dict(lf=14*math.sin(u*14), rf=18*math.cos(u*14)) if u > .5 else {}); c.hit(t, 'B', .2); c.hit(t+.42, 't', .12); [c.snd(t+.75+.32+.45*i, 't') for i in range(2)]; c.snd(t, 'F'); c.snd(t+.5, 'd')
    for i in range(3): wave(c, (0, -.1, .07), t+.42+.45*i, ('#FFFFFF', '#FFE27A', '#FFFFFF')[i], 3)
    boom_(c, (0, .3, .6), t, CONF+GOLD, 80, 6, .11, 1.2, 6, life=1.8); boom_(c, (0, .3, .6), t+.9, CONF, 50, 5.5, .1, 1.2, 6, seed=7, life=1.5); sunrays(c, 0, 2.7, 1.4, t, '#FFE27A', 16, 8, 1.0, 60); card(c, "떴다!", -1.75, 1.95, c.at('떴다!')+t, '#F2C230', INK_, .4, rot=-8, y=.8); card(c, "떴다!", 1.8, 1.75, c.at('딱')+.6, '#FFFFFF', '#D8322F', .4, rot=8, y=.8); sight(c, (0, dict(f=.6)), (t, dict(f=.7)), (t+.25, dict(f=-1.3), 'out'), (D, dict(f=-.9, w=-6)))
@scene('h11')
def _():
    T.jungle(44, lambda x, y: y < 2.9, 2.2, cs=DJ, y=(2.5, 6)); T.stampede(-1, seed=6, avoid=((-.9, -.5, .9), (.6, -.5, .8)), happy=True); T.B_(x=-1.15, y=-.8, turn=-62, mouth='open', happy=True, mo=1.3, lf=150, rf=-35, ro=12, bow=10, z=.1); T.N_(x=.85, y=-.85, turn=-62, mouth='open', happy=True, hat=.02, mo=1.3, lf=60, rf=-50, bow=12, z=.1); T.ants(12, -5.2, 5.2, 1.4, 2.7, 12, turn=-70, run=30, mouth='open', happy=True); T.ants(7, -5.2, 5.2, -1.75, -1.45, 15, turn=-70, run=30, mouth='grin', happy=True); T.confetti(40, 9); T.speed(14, 4); T.outsign(-3.4, 1.9, False, 8, 1.3); T.lit('dawn'); T.cam((-.3, -6.2, 1.9), (-.3, 0, 1.15), 37)
@mv('h11')
def _(c):
    n, b, D = c.N, c.B, c.D; t = .3; rush(c, -1, 7.5, [n, b], 19); c.conf_ = 1.5; c.swa = .12; c.runs.clear()      # 소파 쪽으로 가던 떼가 폭발하듯 반대로
    for i, a in enumerate(c.A): x = a.p['x']; u = t+.01*(i % 8); v = 7+.9*((i*7) % 5)/5; c.fs.append(lambda q: None); c.key(a, [(0, {'x': x+.6, 'turn': 70}), (u, {'x': x+.8}), (u+.1, {'turn': -70})]); c.walk(a, (u, D), hz=21); c.plus(a, lambda q, x=x, u=u, v=v: dict(x=(-5.6+(x+.8+5.6-v*max(0, q-u)) % 11.2)-(x+.8)) if q > u else {})
    for p, x0, x1 in ((b, 1.5, -1.9), (n, 3.2, .35)): c.delay[p] = -1; c.key(p, [(0, {'x': x0, 'turn': 20, 'sq': .84, 'bow': -8}), (t, {}), (t+.12, {'turn': -62, 'sq': 1.1, 'bow': 16}, 'out'), (D, {'x': x1, 'sq': 1, 'bow': 11}, 'lin')]); c.plus(p, lambda q, p=p: dict(z=.3*abs(math.sin(q*6.5+(p is n)))*(q > t)))
    c.hit(t, 'B', .3); c.snd(t, 'F'); [c.hit(t+.11*i, None, .045) for i in range(1, int((D-t)/.11))]; wave(c, (.2, .3, .08), t, '#FFFFFF', 5, d=.6, th=.09); wave(c, (.2, .3, .08), t+.12, '#FFE27A', 4, d=.6, th=.07); boom_(c, (.5, .6, .3), t, DIRT+GOLD+CONF, 110, 7, .11, 1.1, 6, life=1.7); puff(c, (.5, .5, .2), t, 22, 3.6, '#E9D6B8', .55, up=1.4, d=1.1); sunrays(c, -.3, 6.3, 1.6, t, '#FFF1C0', 20, 10, .9, 30); c.gust(t, .7); [c.snd(t+.5+.4*i, 'd' if i == 1 else 't') for i in range(4)]
    e = c.r('outsign'); c.off(e, [(0, {}), (t, {}), (t+.15, {'db': -16}), (t+.4, {'db': 9}), (t+.6, {'db': 0})]); card(c, "밖으로!", -2.5, 2.6, c.at('전원'), '#2FA45A', size=.42, rot=-6); sight(c, (0, dict(f=.9, r=.9)), (t-.02, dict(f=1.0, r=.9)), (t+.25, dict(f=-.9, r=.3, w=4), 'out'), (D, dict(f=-.5, r=-.5, w=-4)))
@mv('h12')
def _(c):
    s, D = c.F[0], c.D; t = c.at('저기요'); c.key(s, [(0, {'px': .8, 'rarm': 0, 'eo': .9}), (.5, {'px': .9}), (.9, {'px': -.8, 'eo': 1.1}), (t, {'px': 0}), (t+.2, {'rarm': 34, 'eo': 1.15}, 'back')]); c.plus(s, lambda u: dict(rarm=14*math.sin(u*10)) if u > t+.2 else {}); h = [o for o in c.tops if o.type == 'EMPTY' and abs(o.location.x+2.0) < .01][0]; c.off(h, [(0, {'dx': -.8, 'dz': .1, 'db': 0}), (D*.6, {'dx': .55, 'db': 250}, 'out'), (D, {'dx': .6, 'db': 255})]); c.snd(.3, 'r'); c.snd(.1, 'F'); g = c.r('glow'); c.fs.append(lambda u: setattr(g.data, 'energy', 60*(.55 if (int(u*9) % 5 == 0) else 1.2))); swarm(c, 7, lambda r: (r.uniform(-5, -3), -.6, r.uniform(.2, 1.4)), lambda r: (r.uniform(3.5, 5), -.8, r.uniform(.2, 1.2)), .1, 1.0, s=(.12, .18), up=.3); sight(c, (0, dict(f=.1)), (D, dict(f=-.5, u=.2)))

# ═════════ 9. 66일째 ═════════
@mv('i1')
def _(c):
    n, D = c.N, c.D; t = c.at('축'); bn = [o for o in c.tops if .5 < o.location.y < .69 and o.location.z > 2.2]; c.conf_ = 1.5
    for i, o in enumerate(bn): big = o.location.z > 2.7; c.off(o, [(0, {'dz': 2.5}), (t-.25, {}), (t, {'dz': -.08}), (t+.18, {'dz': .03}), (t+.3, {'dz': 0})] if big else [(0, {'k': 0}), (t+.05+.04*i, {}), (t+.25+.04*i, {'k': 1}, 'back'), (D, {'db': 12})])
    c.hit(t, 'B', .14); [boom_(c, (x, .5, .4), t+.15*j, CONF, 44, 6, .1, 1.3, 6, seed=j, life=1.9) for j, x in enumerate((-2.4, 2.4, 0))]; c.snd(t+.1, 'd'); sunrays(c, 0, 5.8, 1.8, t, '#FFF1C0', 18, 9, .8, 20); P = c.M+c.A; [c.plus(p, hop(t+.05+.05*(i % 4), .3, 4 if p is not c.B else 1, .42)) for i, p in enumerate(P)]; c.plus(n, lambda u: dict(rb=-22*abs(math.sin(u*9)))); [c.snd(t+.3+.35*i, 'c') for i in range(3)]; w = c.at('현수막'); c.key(c.B, [(0, {}), (w, {}), (w+.3, {'hu': 14, 'pz': .8, 'rf': 110, 'ro': 20}, 'back'), (D, {})]); sight(c, (0, dict(f=.6, u=-.2)), (t-.1, dict(f=.7, u=-.1)), (t+.3, dict(f=-.5, u=.2), 'out'), (D, dict(f=-.1, u=.1)))
@mv('i2')
def _(c):
    k, n, D = c.K[0], c.N, c.D; t = c.at('딱'); c.key(k, [(0, {'z': 4.5, 'y': 2.6, 'tilt': 14}), (t-.02, {'z': .68, 'y': 1.0, 'tilt': 14}, 'lin'), (t+.06, {'z': .8, 'tilt': 24}, 'out'), (t+.3, {'z': .75, 'tilt': 16}), (D, {'z': .78})]); L = []; c.fs.append(lambda u: u > t and k.pose(turn=-12+2.2*math.sin(u*21)*math.exp(-(u-t)*1.2), tilt=k.p['tilt']+2*math.sin(u*7))); c.hit(t, 'c', .12); c.snd(.05, 'F'); q = c.font('?'); q.location = (-1.1, -.9, 2.35); c.off(q, [(0, {'k': 0}), (t+.35, {}), (t+.6, {'k': 1}, 'back'), (D, {'db': 14})]); c.snd(t+.35, 'p'); tp = [o for o in c.tops if o.type == 'MESH' and abs(o.location.y+1.5) < .01]; [c.off(o, [(0, {}), (t, {}), (t+.05, {'dz': .05}), (t+.12, {'dz': -.04}), (t+.2, {'dz': 0})]) for o in tp]; c.key(n, [(0, {'hu': 26}), (t, {'hu': 14}), (t+.2, {'bow': -10, 'lo': 60, 'ro': 60}, 'back'), (D, {'bow': 4, 'lo': 20, 'ro': 20})]); c.gust(t, .25); n.pose(x=-1.75); sight(c, (0, dict(f=-.3)), (t, dict(f=-.1)), (D, dict(f=.25)))
@mv('i3')
def _(c):
    s, D = c.S[0], c.D; ts = [0.05, c.at('말까'), c.at('말까, 나')+.44, D*.76]; a, b = c.font('나갈까'), c.font('말까'); a.location, b.location = (-1.72, -.5, 2.2), (1.78, -.5, 2.2); a.data.size = b.data.size = .42; L = [(0, {'roll': 0, 'px': 0})]; A, B_ = [(0, {'k': .55})], [(0, {'k': .55})]
    for i, t in enumerate(ts): l = i % 2 == 0; L += [(t, {}), (t+.22, {'roll': -15 if l else 15, 'px': -1 if l else 1, 'x': -.14 if l else .14}, 'back')]; A += [(t, {}), (t+.18, {'k': 1.15 if l else .55}, 'back')]; B_ += [(t, {}), (t+.18, {'k': .55 if l else 1.15}, 'back')]; c.snd(t, 'P' if l else 'p'); c.hits.append((t+.1, .04))
    c.key(s, L); c.off(a, A); c.off(b, B_); sight(c, (0, dict(f=-.5)), (D, dict(f=-.2)))
@mv('i4')
def _(c):
    n, D = c.N, c.D; t = c.at('신입이'); c.key(n, [(0, {'eo': 1.1, 'pz': .9, 'br': -6}), (.2, {'lf': 120, 'lb': 30, 'bow': -4, 'hu': 10}, 'back'), (t, {}), (t+.3, {'lf': 130, 'rf': 110, 'lb': 70, 'rb': 60, 'eo': .9, 'br': -24, 'hu': -4, 'tear': .7, 'sq': .93})]); c.shake(n, (t+.2, D)); c.plus(n, hop(.15, .22, 3, .4)); [c.snd(.48+.4*i, 't') for i in range(2)]; c.snd(t+.3, 'n'); [c.key(a, [(0, {'lf': 150, 'rf': 150}), (t, {}), (t+.4, {'lf': 20, 'rf': 20, 'ht': 30 if a.p['x'] < 0 else -30, 'pz': 0})]) for a in c.A]; sweat(c, n, .5, 1); sweat(c, n, 1.1, -1)
@mv('i5')
def _(c):
    n, w, D = c.N, c.W[0], c.D; t = c.at('중간'); u = c.at('더'); card(c, "66일 = 중간", .1, 2.05, t, '#FFD21A', INK_, .26, rot=-3, y=-.75); c.plus(w, lambda q: dict(roll=7*math.sin(q*8)*(q < 1.2), z=.15*bump((q-t)/.3)+.15*bump((q-u)/.3))); c.key(n, [(0, {'eo': .8, 'hu': -10}), (t, {}), (t+.3, {'hu': 2, 'eo': 1, 'br': -4}), (u+.4, {'bz': 1, 'eo': 1.1})]); c.mouth(n, (0, 'sad'), (u+.5, 'flat')); c.snd(.1, 'd')
    for i in range(6): x = -1.45+.36*i; h = T.hathat(None, (x+1.4, .6, 1.3), .01) if 0 else None
    sight(c, (0, dict(f=-.5)), (D, dict(f=-.3, r=.08)))
@mv('i6')
def _(c):
    b, n, D = c.B, c.N, c.D; t = c.at('도시락을'); bag = [o for o in c.tops if o.type == 'MESH' and -1.5 < o.location.y < -.95]; c.B.pose(y=.35)
    for o in bag: c.off(o, [(0, {'dz': 5}), (t-.35, {}), (t, {'dz': -.06}, 'lin'), (t+.12, {'dz': .08}), (t+.25, {'dz': 0}), (t+.75, {}), (t+.9, {'k': .01})])
    c.hit(t, 'B', .14); wave(c, (.1, -1, .07), t, '#FFFFFF', 2.4); puff(c, (.1, -1, .1), t, 9, 1.5, '#E9D6B8', .3); [c.plus(p, hop(t+.02, .22)) for p in c.M+c.A]; q = t+.85; boom_(c, (.1, -1, .6), q, ('#3E9E8C', '#FFFFFF', '#FFD24A'), 34, 3.4, .09, 1, 6, life=1); c.snd(q, 'P')
    for i in range(7): x = (-.55, .1, .75, -.25, .45, .1, .1)[i]; z = (.2, .2, .2, .47, .47, .74, 1.0)[i]; o = T.lunch(None, (x, -1.0, z), ('#CF2127', '#2E8BE0', '#58B86B', '#FFC21A')[i % 4], 1.05); c.off(o, [(0, {'k': 0, 'dz': .4}), (q+.05*i, {}), (q+.2+.05*i, {'k': 1, 'dz': 0}, 'back')]); i % 2 == 0 and c.snd(q+.05*i, 'p')
    c.key(b, [(0, {'lf': 130, 'rf': 130}), (t-.3, {}), (t, {'lf': 40, 'rf': 40, 'bow': 12}), (t+.4, {'bow': 0}), (q, {'lf': 30, 'rf': 30, 'lo': 45, 'ro': 45}), (D, {})]); c.key(n, [(0, {'eo': .9}), (q, {}), (q+.2, {'eo': 1.25, 'lf': 70, 'rf': 70}, 'back')]); c.mouth(n, (0, 'sad'), (t, 'oh'), (q+.3, 'grin')); sight(c, (0, dict(f=-.45)), (D, dict(f=.05)))
@mv('i7')
def _(c):
    k, D = c.K[0], c.D; e = c.r('board'); e.location = (-1.9, 1.0, 2.35); k.pose(leg=0) if 0 else None; t = c.at('쿵'); ts = [t, t+.75]; X = [3.9, .7, -4.2]; k.pose(y=3.5, k=2.1, turn=-72, z=0)
    c.key(k, [(0, {'x': 6.5, 'z': 3, 'tilt': -12}), (t-.35, {'x': 5.4}), (t, {'x': 2.3, 'z': 0, 'tilt': 0}, 'lin'), (t+.28, {}), (t+.5, {'x': -.6, 'z': 1.9, 'tilt': -14}, 'out'), (t+.75, {'x': -2.6, 'z': 0, 'tilt': 0}, 'lin'), (t+.95, {}), (D+.3, {'x': -6.5, 'z': 2.4, 'tilt': -14})])
    for i, q in enumerate(ts): x = (2.3, -2.6)[i]; c.hit(q, 'B' if i == 0 else 't', .2-.06*i); wave(c, (x, 2.0, .07), q, '#FFFFFF', 3.2); puff(c, (x, 1.8, .1), q, 10, 1.7, '#E9D6B8', .34, up=.7); c.gust(q, .4); [c.plus(p, hop(q+.02, .2)) for p in c.M+c.A]; [0 for _ in ()]
    L = [q['r'] for q in c.R['lunch']]; [c.off(o, [(0, {})]+[z for q in ts for z in ((q, {}), (q+.12, {'dz': .22, 'db': 9*(-1)**i}, 'out'), (q+.27, {'dz': 0, 'db': 0}))]) for i, o in enumerate(L)]; flip(c, nums(c), [(0, '64'), (t+.1, '65')]); [c.plus(p, lambda u, i=i: dict(hu=5*math.sin(u*11+i), lf=8*math.sin(u*11+i)) if u < t-.1 else {}) for i, p in enumerate(c.M)]; c.key(c.B, [(0, {}), (t, {}), (t+.2, {'eo': 1.15, 'px': .9}), (t+.9, {'px': -.9}), (D, {'eo': .5})]); c.smile(c.N, (0, True), (t, False), (t+1.1, True)); c.snd(.2, 'n'); sight(c, (0, dict(f=.6)), (t-.2, dict(f=.4)), (t+.1, dict(f=-.3, u=.1), 'out'), (D, dict(f=-.1, u=.1)))
@mv('i9')
def _(c):
    a, n, D = c.A[0], c.N, c.D; t = c.at('65'); u = c.at('하루'); w = c.at('길은'); a.pose(k=1.35, x=-1.5, y=-.5); n.pose(x=1.75, y=-.1); nb = c.r('board'); nb.location.y = 2.2; nb.location.z = 2.5; c.key(a, [(0, {'rf': 20}), (t-.1, {}), (t+.15, {'rf': 135, 'ro': 20, 'hu': 10}, 'back'), (u, {}), (u+.25, {'rf': 60, 'hr': 12, 'eo': .8}), (w, {}), (w+.25, {'rf': 75, 'ro': -5, 'hr': 0, 'eo': 1.1}, 'back')]); flip(c, nums(c), [(0, '64'), (t, '65')]); c.hit(t, None, .05); wave(c, (.2, 1.1, 2.3), t, '#7CF29A', 2.0, False); r = random.Random(2)
    for i in range(12): o = ball(.045, '#FFFFFF', None, (r.uniform(-.9, .9), -.9+.45*i, .12), emit=4); q = w+.05*i; c.off(o, [(0, {'k': 0}), (q, {}), (q+.15, {'k': 1.6}, 'out'), (q+.4, {'k': .4}), (q+.65, {'k': 1.3}), (q+.9, {'k': .5})])
    c.snd(w, 'd'); c.key(n, [(0, {'hu': 8, 'pz': .6}), (u, {'br': -14, 'hu': -4}), (w, {}), (w+.3, {'br': 6, 'pz': -.5, 'px': -.9, 'bow': 10}, 'back')]); c.smile(n, (D-.7, True)); sight(c, (0, dict(f=-.3, u=.2)), (u, dict(f=-.4, u=.3)), (w+.3, dict(f=-.5, u=.6)), (D, dict(f=-.3, u=.7)))

# ═════════ 10. 하이패스 ═════════
@mv('j1')
def _(c):
    D = c.D; c.swa = .07; dig(c, c.N, 0, per=.62); dig(c, c.B, 0, per=.75, off=.2, snd=False); [dig(c, a, 0, per=.6, off=.12*i, snd=False, dirt=False) for i, a in enumerate(c.A)]; L = []
    for i in range(3): e = empty(None); w = [box((.16, .2, .01), ('#FFE27A', '#FF9DB5', '#FFFFFF')[i], e, (k*.08, 0, 0), bev=0, emit=.3) for k in (-1, 1)]; c.fs.append(lambda t, e=e, w=w, i=i: (setattr(e, 'location', (-2+1.8*i+.9*t, -.4+.5*i, 1.4+.3*math.sin(t*2.5+i*2))), setattr(w[0], 'rotation_euler', (0, .9*math.sin(t*22+i), 0)), setattr(w[1], 'rotation_euler', (0, -.9*math.sin(t*22+i), 0))))
    sight(c, (0, dict(f=-.4, u=.4)), (D, dict(f=.05, u=.1)))
@mv('j2')
def _(c):
    m, D = c.men[0], c.D; t = .45; c.spv = 0; [setattr(o, 'hide_render', True) for q in c.R.get('speed', ()) for o in q['new']]; st = [o for o in c.tops if o.type == 'MESH' and abs(o.location.y-.2) < .01 and 1.6 < o.location.x < 2.2]; [c.off(o, [(0, {'dx': 1.5}), (t, {'dx': .3}), (t+.2, {'k': .01})]) for o in st]; manmove(c, m, [(0, {'x': 2.6, 'turn': -70}), (t, {'x': .25}, 'lin'), (t+.1, {'x': .1, 'roll': -9}, 'out'), (t+.35, {'roll': 0, 'turn': -32}), (t+.6, {}), (t+.8, {'turn': 30}), (t+1.15, {}), (t+1.35, {'turn': -4})], [(0, t)]); m.hk = [(0, {'t': -22}), (t+.5, {}), (t+.7, {'t': 30}, 'out'), (t+1.0, {}), (t+1.15, {'t': -50}, 'out'), (D, {'t': -20, 'h': -6})]; c.hit(t, 'c', .06); mark(c, '?', -.95, -.2, 2.0, t+.35, size=.6, rot=-10); mark(c, '!', 1.0, -.2, 2.05, t+1.1, size=.6, rot=10); c.snd(.05, 'w'); sight(c, (0, dict(f=-.5, r=.3)), (t+.9, dict(f=-.3)), (t+1.15, dict(f=.3, u=.1), 'out'), (D, dict(f=.35, u=.1)))
@mv('j3')
def _(c):
    n, b, D = c.N, c.B, c.D; t = .75; c.spv = 0; [setattr(o, 'hide_render', True) for q in c.R['speed'] for o in q['new']]; k = T.Sneaker(leg=False, x=0, y=-7, turn=180, k=.62); c.snd(0, 'F')
    Y = lambda u: -6.5+13*max(0, (u-.35)/.8)
    def f(u): y = Y(u); h = abs(math.sin(max(0, u-.35)*9.5)); k.pose(y=y, z=.55*h, tilt=14*math.cos(max(0, u-.35)*9.5)); k.foot.hide_render = False
    c.fs.append(f); r = random.Random(2); gt = .35+.8*(1.9+6.5)/13; tl = c.R['toll'][0]; lights = [o for o in tl['new'] if o.type == 'MESH' and abs(o.location.z-1.2) < .01]
    for i in range(38): x = r.uniform(-1.1, 1.1); z = r.uniform(.2, 2.1); u0 = r.random(); o = box((.03, 2.2, .03), ('#FFFFFF', '#FFE27A', '#7CF29A')[i % 3], None, (x, 0, z), bev=0, emit=1); c.fs.append(lambda u, o=o, u0=u0: setattr(o.location, 'y', -7+17*((u*1.5+u0) % 1)))
    for o in lights: c.off(o, [(0, {'k': 1}), (gt-.05, {}), (gt+.1, {'k': 3}, 'out'), (gt+.5, {'k': 1.4})])
    top = [o for o in tl['top'] if o.location.z > 2.2]; c.hit(gt, 'B', .18); c.snd(gt-.2, 'F'); c.snd(gt+.05, 'd'); wave(c, (0, 1.3, 1.3), gt, '#58E07B', 2.6, False); boom_(c, (0, 1.4, 2.3), gt, CONF, 40, 4.6, .08, 1, 6, life=1.3); c.gust(gt, .6)
    for p, s_ in ((n, -1), (b, 1)): c.plus(p, lambda u, s_=s_: dict(roll=16*s_*bump((u-gt+.3)/.55), x=.25*s_*bump((u-gt+.3)/.7)), hop(gt+.25, .25))
    c.key(n, [(0, {'htw': 0, 'hat': .02}), (gt-.2, {}), (gt+.8, {'htw': 760}, 'out'), (D, {})]); c.key(b, [(0, {'rf': 20, 'rb': 10}), (gt-.15, {}), (gt+.05, {'rf': 130, 'rb': 50, 'eo': 1.2}, 'back')]); sight(c, (0, dict(f=-.2)), (gt, dict(f=.2)), (gt+.2, dict(f=.6, u=.1), 'out'), (D, dict(f=.9, u=.15)))
@mv('j4')
def _(c):
    n, b, D = c.N, c.B, c.D; t = c.at('생각도'); c.key(n, [(0, {'htw': 170, 'hat': .2, 'rf': 20}), (.3, {'htw': 0, 'hat': .02}, 'back'), (.45, {'rf': 120, 'ro': 50}, 'back'), (t, {}), (t+.2, {'rf': 160, 'lf': 160}, 'back')]); c.plus(n, hop(.35, .28, 2, .42), hop(t, .38, 4, .4)); c.mouth(n, (0, 'oh')); c.smile(n, (t+.3, True)); c.key(b, [(0, {'px': .6, 'ht': 20}), (.6, {}), (.9, {'px': -.6, 'ht': 0, 'eo': 1.15}), (t+.3, {'eo': .9}), (D, {'br': -12})]); c.mouth(b, (0, 'oh'), (t+.3, 'grin')); [c.snd(t+.32+.4*i, 't') for i in range(3)]; boom_(c, (-.8, -.5, 1.6), t+.1, GOLD, 16, 2.4, .06, 1, 5, life=.9); card(c, "생각 0초", .1, 2.5, t, '#2FA45A', size=.27, rot=-4, y=.6); sight(c, (0, dict(f=-.9)), (D, dict(f=-.7)))
@scene('j5')
def _(): T.smallroad(); n = T.N_(x=-.85, y=-.4, turn=30, mouth='oh', eo=1.1, px=.8, bz=1, hat=None, lf=45, rf=45, lb=45, rb=45, lo=-6, ro=-6); T.B_(x=.9, y=-.4, turn=-30, hat=None, mouth='grin', eo=.7, px=-.4, br=-12); T.lit('dawn'); T.two(4.9, 1.65, 0, 0, 1.2, 42)
@mv('j5')
def _(c):
    n, b, D = c.N, c.B, c.D; yh = T.helmet3(None, T.YEL, (-.5, -1.0, .42), (0, 0, 20)); h = T.helmet3(None, '#FFFFFF', (0, 0, 0)); t0, t1 = .75, D-.75
    def f(t):
        bpy.context.view_layer.update(); A = b.head.matrix_world@Matrix.Translation((0, 0, .5)); B = n.head.matrix_world@Matrix.Translation((0, 0, .5)); m = Vector((.25, -1.1, 1.3)); u = eio((t-.3)/(t0-.3)); v = eio((t-t0-.25)/(t1-t0-.25)); q = A.translation.lerp(m, u) if t < t0+.25 else m.lerp(B.translation, v); q.z += .22*math.sin(math.pi*v)+.25*math.sin(math.pi*u); ea, eb = A.to_euler(), B.to_euler(); h.location = q; h.rotation_euler = (ea.x*(1-u)+eb.x*v+R(18)*math.sin(math.pi*v), ea.y*(1-u)+eb.y*v, ea.z*(1-u)+eb.z*v)
    c.fs.append(f); c.key(b, [(0, {'lf': 20, 'rf': 20}), (.28, {'lf': 150, 'rf': 150, 'lb': 50, 'rb': 50, 'lo': 0, 'ro': 0}), (t0, {'lf': 75, 'rf': 75, 'lb': 20, 'rb': 20, 'hu': -4}), (t0+.25, {}), (t1, {'lf': 108, 'rf': 108, 'lb': 10, 'rb': 10, 'bow': 9}), (D-.35, {}), (D, {'lf': 30, 'rf': 30, 'bow': 0})]); c.key(n, [(0, {'eo': 1}), (t0, {'eo': 1.2, 'pz': .5}), (t1-.1, {'pz': 1}), (t1, {'sq': .92, 'eo': .3}), (t1+.2, {'sq': 1.02, 'eo': 1.15}, 'back'), (D, {'sq': 1, 'tear': .4})]); c.snd(.4, 'w'); c.hit(t1, 'P', .04); c.snd(t1+.1, 'd'); boom_(c, (-.8, -.8, 1.8), t1, GOLD, 14, 1.8, .05, 1, 4, life=.8); sight(c, (0, dict(f=-.3)), (D, dict(f=.15, r=-.15)))
@mv('j6')
def _(c):
    n, D = c.N, c.D; n.pose(mouth='grin'); c.key(n, [(0, {'tear': .2, 'eo': .9, 'lf': 20, 'rf': 20}), (.15, {}), (.45, {'lf': 142, 'rf': 142, 'lb': 62, 'rb': 62, 'lo': 12, 'ro': 12, 'eo': 1.15}, 'back'), (D, {'tear': .9, 'hr': 5})]); c.smile(n, (D-.6, True)); sunrays(c, 0, 1.2, 1.5, .25, '#FFF1C0', 16, 5, .8, 16); c.snd(.3, 'd'); boom_(c, (0, .2, 1.8), .3, GOLD, 24, 3, .06, .9, 4, life=1.3); sight(c, (0, dict(f=-.85)), (D, dict(f=-.45)))
@mv('j7')
def _(c):
    s, n, D = c.S[0], c.N, c.D; t = c.at('더'); n.pose(x=-1.95, y=-.7); s.pose(siren=0, k=1.15, x=.35); c.key(s, [(0, {'eo': .8, 'roll': -4}), (t-.1, {}), (t+.1, {'k': 1.28, 'eo': 1.15, 'roll': 4}, 'out'), (t+.35, {'k': 1.15, 'roll': 0})]); wave(c, (.35, -.75, 1.65), t, '#7CF29A', 2.8, False); wave(c, (.35, -.75, 1.65), t+.18, '#FFFFFF', 2.8, False); boom_(c, (.35, -.5, 1.7), t, CONF, 34, 4.4, .08, .9, 5, life=1.3); c.hit(t, 'd', .09); c.plus(n, hop(t+.05, .3, 2, .4)); c.key(n, [(0, {'hu': 10}), (t, {}), (t+.2, {'lf': 150, 'rf': 150, 'hu': 18}, 'back')]); sight(c, (0, dict(f=-.35)), (D, dict(f=-.1)))
@mv('j8')
def _(c):
    n, b, D = c.N, c.B, c.D; t = .3; n.pose(ht=0, turn=168); b.pose(ht=0, turn=-168); c.expk = [(0, {'e': 0}), (D, {'e': .25})]
    for i, a in enumerate(c.A): y = a.p['y']; c.key(a, [(0, {'turn': 180+8*(-1)**i}), (t, {}), (D, {'y': y+6.5}, 'lin')]); c.walk(a, (t, D), hz=20)
    for p, v in ((n, 5.2), (b, 4.6)): c.key(p, [(0, {'sq': .84}), (t-.05, {}), (t+.1, {'sq': 1.08, 'lf': 150, 'rf': 150}, 'out'), (t+.35, {'sq': 1, 'lf': 60, 'rf': 60}), (D, {'y': p.p['y']+v})]); c.walk(p, (t, D), hz=18); c.plus(p, lambda u, p=p: dict(z=.22*abs(math.sin(u*7+(p is b)))*(u > t)))
    for i in range(int((D-t)/.14)): puff(c, (.9*(-1)**i, -.6+.45*i, .05), t+.14*i, 4, .8, '#E9D6B8', .3, seed=i)
    c.hit(t, 'B', .2); c.snd(t, 'F'); [c.hit(t+.14*i, 't' if i % 2 else None, .035) for i in range(1, int((D-t)/.14))]; wave(c, (0, -.7, .1), t, '#FFFFFF', 3.4); boom_(c, (0, -.3, .3), t, CONF+GOLD, 60, 5.5, .09, 1.3, 6, life=1.8); ball(1.1, '#FFF6C8', None, (0, 16, 3.2), emit=2) if 0 else None; sunrays(c, 0, 5.9, 1.8, t, '#FFF1C0', 18, 9, .7, 18); sight(c, (0, dict(f=-.2)), (t, dict(f=-.3)), (D, dict(f=1.6, u=.5), 'io'))
@mv('j10')
def _(c):
    s, D = c.F[0], c.D; t = c.at('언제든'); c.key(s, [(0, {'eo': .8, 'larm': 0, 'rarm': 0}), (t, {}), (t+.25, {'larm': 30, 'eo': .95}, 'back')]); s.mouth = 'smile'; c.plus(s, lambda u: dict(larm=14*math.sin(u*9)) if u > t+.2 else {}); d = [o for o in c.tops if o.type == 'EMPTY' and abs(o.location.y-2.35) < .01][0]; c.off(d, [(0, {'dc': -8}), (D*.5, {'dc': 5}), (D, {'dc': -3})]); g = c.r('glow'); c.fs.append(lambda u: setattr(g.data, 'energy', 90+15*math.sin(u*2))); c.snd(.2, 'w'); c.snd(t, 'p'); sight(c, (0, dict(f=-.3)), (D, dict(f=.15, r=.25)))
    for i in range(10): r = random.Random(i); o = ball(.02, '#FFFFFF', None, (0, 0, 0), emit=2); a = [r.uniform(-1.9, .4), r.uniform(-.5, 1.5), r.uniform(.4, 2.3), r.uniform(0, 6)]; c.fs.append(lambda u, o=o, a=a: setattr(o, 'location', (a[0]+.3*math.sin(u*.8+a[3]), a[1], a[2]+.15*math.sin(u*1.1+a[3]))))
@mv('j11')
def _(c):      # 마지막: 닫힌 문의 손잡이가 달칵 돌아가고, 문틈으로 빛이 든다
    s, D = c.F[0], c.D; t = D*.42; c.rayt = t; k = [o for o in c.tops if o.type == 'MESH' and abs(o.location.y-2.27) < .01][0]; c.off(k, [(0, {}), (t, {}), (t+.06, {'dz': -.05, 'k': 1.5}, 'out'), (t+.2, {'dz': 0, 'k': 1.1}), (t+.35, {'dz': -.05, 'k': 1.5}), (t+.55, {'dz': 0, 'k': 1.2})]); c.snd(t, 'c'); c.snd(t+.3, 'c'); c.snd(t+.5, 'd'); q = box((.05, .02, 2.5), '#FFFFFF', None, (-.64, 2.32, 1.28), bev=0, emit=6); c.off(q, [(0, {'k': .001}), (t+.35, {}), (t+.6, {'k': 1}, 'out')]); g = T.glow((-.6, 1.6, 1.4), 1, (1, .97, .85)); c.fs.append(lambda u: setattr(g.data, 'energy', 55*eio((u-t-.3)/.3)))
    c.key(s, [(0, {'eo': .2, 'px': -.2}), (t, {}), (t+.25, {'eo': 1.1, 'px': -1}, 'back'), (D-.35, {}), (D, {'eo': .35})]); c.expk = [(0, {'e': .15}), (D-.45, {}), (D, {'e': -6})]; sight(c, (0, dict(f=-.1)), (t, dict(f=.1)), (D, dict(f=1.0, r=-.55)))
