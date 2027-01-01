"""1편 새 버전 뒷부분. 장면 하나가 여러 대사를 이어서 연기한다. python r2_shots.py <폴더> [only=shop,desk] [step=6]"""
from anim import *
from r1_shots import living, paper, eyes, K_
from stage import pitch, goal, court
import r2_script as Q
SH = {}
def scene(n):
    def d(f): SH[n] = f; return f
    return d
class TL:
    """대사 타임라인. t[i] 시작, e[i] 끝(쉬는 시간 포함), say(이름) 말하는 구간."""
    def __init__(s, n):
        s.x = dict(Q.SC)[n]; s.t, s.e, a = [], [], 0
        for w, l, _, h in s.x: f = Q.frames(l, h)/12; s.t.append(a); a += f; s.e.append(a)
        s.D = a
    def say(s, *w): return [(s.t[i]+.04, s.e[i]-s.x[i][3]-.12) for i in range(len(s.x)) if s.x[i][0] in w]
def cam(x, z=1.15, d=5.4, h=1.5, lens=38, ox=0): return ((x+ox, -d, h), (x, 0, z), lens)
def push(x, z=1.4, d=3.6, e=3.1, h=1.5, ox=0): return (cam(x, z, d, h, 40, ox), cam(x, z, e, h, 40, ox))
def robo(keys, say, eyes_='happy', scale=1.15): return BotA(keys, say, eyes_, scale)
def switch(T, m, sh=()):
    """m[i] = (카메라, 끝 카메라) 를 대사 i 시작에 맞춰 이어 붙인다."""
    r = []
    for i, c in sorted(m.items()): r.append((T.t[i] if isinstance(i, int) else T.t[int(i)]+(i-int(i))*(T.e[int(i)]-T.t[int(i)]), c))
    return [(a, (r[k+1][0] if k+1 < len(r) else T.D), c[0], c[1], .1 if k in sh else 0) for k, (a, c) in enumerate(r)]
@scene('shop')
def _(T):
    t, e = T.t, T.e; room('#DCE8F5', '#B9C4D0', '#1E5BD6', 24); light(); box((3.0, .9, .95), '#FFFFFF', None, (1.2, .3, .48), bev=.06); box((3.1, 1.0, .1), '#1E5BD6', None, (1.2, .3, .98), bev=.03); sign("나 교환 환불", .42, 3.4, .8, '#1E5BD6', '#FFFFFF', None, (.9, 2.2, 3.0))
    for i in range(3): cyl(.05, .9, '#8B95A8', None, (-2.9+i*.9, -.9, .45)); 
    cyl(.025, 1.8, '#CF2127', None, (-2.0, -.9, .8), (0, 90, 0)); tk = sign("47", .3, .5, .5, '#FFFFFF', '#CF2127', None, (-.2, 2.3, 2.1)); gt = empty(None, (0, 0, 0)); sign("반품", .17, .55, .3, '#F2C230', '#CF2127', gt); cyl(.01, .3, '#8A5A34', gt, (0, .03, .25))
    g = Actor([(0, dict(x=-4.6, y=-.5, turn=80)), (.75, dict(x=-.95), 'lin'), (.9, dict(turn=40, bow=6)), (t[2], dict(hu=4)), (t[2]+.2, dict(lf=60, rf=60, lo=-4, ro=-4, lb=80, rb=80, hu=10), 'back'), (t[3], {}), (t[4], dict(lf=10, rf=10, lo=60, ro=60, lb=70, rb=70, hr=-10), 'back'), (t[5]+.3, dict(lo=10, ro=10, lb=10, rb=10, hr=0)), (t[5]+1.2, dict(hu=-10, bow=14)), (t[6]+.1, dict(turn=10, lo=45, ro=45, lb=95, rb=95, hu=-16)), (t[7], dict(turn=36, hu=0, lo=10, ro=10, lb=10, rb=10)), (e[7]-.5, {}), (e[7]-.3, dict(hu=18, sq=1.06), 'back')], T.say('간신'), walk=[(0, .8)])
    b = robo([(0, dict(x=1.3, y=1.0, z=.45, turn=-24)), (t[1], dict(hu=-4)), (t[3], dict(hu=-14, rf=80)), (t[4], dict(hu=0, rf=0)), (t[5], dict(hr=-8)), (t[5]+1.1, dict(hr=8, sq=1.05), 'back'), (t[7], dict(hr=0, sq=1, ht=-8))], T.say('AI님'))
    def tag(u): p = g.m.root.matrix_world if 0 else None; gt.location = (g.m.root.location.x+.12, g.m.root.location.y-.34, .9+.04*math.sin(u*5)); gt.rotation_euler = (0, R(14*math.sin(u*6)), R(20))
    return [g, b, tag], switch(T, {0: (cam(-.6, 1.2, 6.6), cam(0, 1.2, 6.2)), 1: push(1.3, 1.65), 2: push(-.95, 1.5, 3.4, 2.7), 3: push(1.3, 1.65, 3.4, 3.2), 4: (cam(-.5, 1.3, 4.4, 1.2, 38, -1.0), cam(-.5, 1.3, 4.0, 1.2, 38, -1.0)), 5: push(1.3, 1.65, 3.8, 2.7), 6: push(-.95, 1.45, 3.4, 3.1), 7: (cam(.2, 1.25, 5.6), cam(.1, 1.25, 5.2))})
def desk_set(): table(-.35); cyl(.05, .02, '#FFFFFF', None, (0, -.3, .84)); box((.7, .5, .02), '#FFFFFF', None, (-.2, -.45, .85), bev=0); cyl(.025, .5, '#F2C230', None, (.45, -.5, .86), (0, 90, 30))
@scene('desk')
def _(T):
    t, e = T.t, T.e; living(); desk_set(); g = Actor([(0, dict(x=-.1, y=.6, z=.1, hu=-10)), (t[1], dict(hu=6, lf=20, rf=20, lo=50, ro=50, lb=70, rb=70), 'back'), (t[2], dict(lo=10, ro=10, lb=30, rb=30)), (t[3]+.1, dict(ht=-40, hr=10, hu=6, lf=70, rf=70, lo=-8, ro=-8, lb=100, rb=100)), (t[4], dict(ht=30)), (t[5], dict(ht=0, hu=12, lf=0, rf=40, ro=70, rb=90, lb=10, lo=8), 'back'), (t[5]+.9, {}), (e[5]-.15, dict(hu=34, lo=130, ro=130, lb=5, rb=5, x=.1, z=.3), 'out')], T.say('간신'))
    b = robo([(0, dict(x=3.2, y=.2, z=.0, turn=-40)), (.4, dict(x=1.95), 'out'), (t[2], dict(hr=6)), (t[2]+1, dict(hr=-4, hu=-6)), (t[4], dict(x=1.5, hr=0, turn=-50)), (t[4]+.3, dict(hu=-8, sq=.94)), (t[5], dict(hu=0, sq=1))], T.say('AI님'), scale=1.2)
    return [g, b], switch(T, {0: (cam(.5, 1.2, 5.6), cam(.4, 1.2, 5.3)), 1: push(-.1, 1.6), 2: push(1.9, 1.3, 3.6, 3.1), 3: push(-.1, 1.55, 3.2, 2.8), 4: (cam(.9, 1.35, 4.2, 1.0), cam(.9, 1.4, 3.2, 1.0)), 5: (cam(.3, 1.4, 4.6), cam(.1, 1.4, 4.2))})
@scene('tunnel')
def _(T):
    D = T.D; box((40, .1, 30), '#0E0B24', None, (0, 14, 0), bev=0); light(260, .2); rings = []
    for i in range(12):
        e = empty(None, (0, 0, 1.3))
        for a in range(20): box((.5, .12, .1), ['#4FC3F7', '#7B4FC9', '#F2C230'][i % 3], e, (1.9*math.cos(R(a*18)), 0, 1.9*math.sin(R(a*18))), (0, -a*18-90, 0), bev=0, emit=1.3)
        rings.append(e)
    def fly(t):
        for i, e in enumerate(rings): y = 12-((t*9+i*1.3) % 15.6); e.location = (.5*math.sin(y*.5+t*2), y, 1.3+.3*math.cos(y*.4+t)); e.rotation_euler = (0, R(t*60+i*12), 0); e.scale = (1, 1, 1)
    cl = empty(None, (1.6, .5, 2)); cyl(.3, .1, '#FFFFFF', cl, (0, 0, 0), (90, 0, 0)); box((.03, .02, .2), K_, cl, (0, -.07, .08), bev=0); pp = paper(-1.5, .3, 1.5, (0, 0, 0)); ch = empty(None, (-1.2, 1, 2.3)); box((.5, .4, .3), '#CF2127', ch, bev=.03); text("치킨", .16, '#FFFFFF', ch, (0, -.21, 0))
    g = Actor([(0, dict(x=0, y=0, z=.5, bow=20, lo=120, ro=120, hu=20)), *[(D*k/6, dict(x=.5*math.sin(k*2), z=.5+.35*math.cos(k*1.7), lf=90*(k % 2), rf=90*((k+1) % 2), lo=110, ro=110, hr=16*(-1)**k)) for k in range(1, 7)]], [(0, D)], 'open')
    def spin(t): g(t); g.m.root.rotation_euler = (R(-25), R(200*t), 0); cl.rotation_euler = (0, R(-300*t), 0); cl.location = (1.5*math.cos(t*3), .4, 1.4+1.0*math.sin(t*3)); pp.location = (1.7*math.cos(t*2.5+2), .4, 1.4+1.1*math.sin(t*2.5+2)); ch.location = (1.6*math.cos(t*2.2+4), .6, 1.4+1.0*math.sin(t*2.2+4))
    return [spin, fly], [(0, D, ((0, -4.6, 1.3), (0, 0, 1.3), 34), ((0, -3.6, 1.3), (0, 0, 1.3), 30), .1)]
def web(x, y, z, s=1, flip=1):
    for a in range(0, 91, 18): cyl(.006, 1.0*s, '#FFFFFF', None, (x+flip*.5*s*math.sin(R(a)), y, z-.5*s*math.cos(R(a))), (0, -a*flip, 0), seg=5)
@scene('old')
def _(T):
    t, e = T.t, T.e; room('#8C8A7A', '#7A6A52', '#4C5A4A', 24); sofa(1.0, .9, '#5A6C8C'); web(-3.2, 2.4, 3.6, 1.2); web(4.2, 2.4, 3.4, 1.0, -1); light(260, .42, (1, .9, .75), (.8, .85, .95)); sign("5년 뒤 화요일", .2, 1.7, .4, '#F2C230', '#222222', None, (-1.2, 2.4, 2.75)); r = random.Random(3)
    for i in range(14): box((.5, .4, .3), ['#CF2127', '#D8A45A', '#FFF8E6'][i % 3], None, (2.6+r.uniform(-.5, .7), 1.2+r.uniform(-.3, .4), .15+.28*(i//5)), (0, 0, r.uniform(-30, 30)), bev=.03)
    old = Actor([(0, dict(x=1.75, y=.85, z=.64, rx=-90, turn=90)), (t[1]-.1, {}), (t[1]+.25, dict(hu=-34, ht=-20, rf=120, rb=10), 'back'), (t[1]+.9, dict(rf=70, ro=20, rb=40)), (t[3], dict(hu=-20, rf=140, rb=4)), (t[3]+.5, dict(hu=0, rf=20)), (t[5], dict(hu=-30, rf=60, rb=100)), (e[5]-.35, {}), (e[5], dict(hu=4, rf=0, rb=10), 'bounce')], T.say('5년 뒤 간신'), 'flat'); old.m.beard(7, '#E4E4E4')
    g = Actor([(0, dict(x=-1.9, y=-.3, z=3.2, hu=10, lo=120, ro=120)), (.3, dict(z=0, sq=.7), 'io'), (.5, dict(sq=1.06, lo=20, ro=20)), (.65, dict(sq=1, ht=-40)), (1.3, dict(ht=40)), (t[1], dict(ht=10, turn=40)), (t[2], dict(x=-1.3, hu=4, bow=10)), (t[2]+.5, dict(bow=-10, x=-1.5)), (t[4], dict(rf=95, ro=-6, rb=10, bow=12, x=-1.2)), (t[5], dict(rf=20, rb=10)), (t[5]+.7, dict(x=-1.9, bow=-16, lo=60, ro=60, lb=90, rb=90)), (e[5], dict(x=-2.1))], T.say('간신'), 'flat')
    return [g, old], switch(T, {0: (cam(-.8, 1.4, 6.2), cam(-1.0, 1.3, 5.4)), 1: (((-.6, -3.6, 1.3), (.5, .7, .95), 38), ((-.7, -3.0, 1.3), (.3, .7, .95), 38)), 2: push(-1.5, 1.5, 3.4, 2.9), 3: (((-.9, -2.7, 1.7), (.35, .7, 1.0), 38), ((-.9, -2.4, 1.6), (.3, .7, 1.0), 38)), 4: (cam(-.2, 1.1, 5.6), cam(-.2, 1.1, 5.2)), 5: (((-.9, -2.8, 1.6), (.35, .7, .95), 38), ((-.9, -2.6, 1.6), (.35, .7, .95), 38)), 5.65: push(-2.0, 1.45, 3.4, 3.0)}, (0,))
@scene('door')
def _(T):
    t, e = T.t, T.e; room('#8C8A7A', '#7A6A52', '#4C5A4A', 40); light(260, .42, (1, .9, .75)); 
    for k in range(6): x = -5+k*2.3; box((1.2, .1, 2.3), '#8A5A34', None, (x, 2.3, 1.15), bev=.03); ball(.06, '#F2C230', None, (x+.42, 2.2, 1.1)); sign("내일", .2, .7, .34, '#F2C230', '#CF2127', None, (x, 2.2, 1.9))
    a = e[0]; g = Actor([(0, dict(x=-3.6, y=.2, turn=84, hu=10, lo=40, ro=40)), (a*.45, dict(x=.2), 'lin'), (a*.5, dict(turn=180, lo=150, ro=150)), (a*.62, dict(turn=-84, lo=40, ro=40)), (a*.95, dict(x=-2.6), 'lin'), (a+.1, dict(turn=0, x=-1.0, lo=80, ro=80, lb=70, rb=70)), (a+.5, dict(hu=-6, bow=10, lo=20, ro=20)), (e[1], dict(bow=6))], T.say('간신')+[(0, a*.9)], 'sad', walk=[(0, a*.5), (a*.62, a*1.0)], shake=[(a+.1, e[1])])
    b = robo([(0, dict(x=.9, y=.2, z=3.6, turn=-20)), (a-.05, {}), (a+.25, dict(z=.3), 'back'), (e[1], dict(z=.35, hr=6))], T.say('AI님')); 
    return [g, b], [(0, a*.5, cam(-3, 1.2, 5.8), cam(.2, 1.2, 5.8)), (a*.5, a, cam(0, 1.2, 5.8), cam(-2.4, 1.2, 5.8)), (a, e[1], cam(0, 1.35, 4.8), cam(0, 1.35, 4.2), .08)]
@scene('tue')
def _(T):
    t, e = T.t, T.e; burst('#F2B81F', '#F7CF55'); light(); cal = empty(None, (1.5, .8, 1.5)); box((2.3, .08, 2.5), '#FFFFFF', cal, bev=.04); box((2.3, .1, .45), '#CF2127', cal, (0, -.01, 1.05), bev=.04); text("요일", .28, '#FFFFFF', cal, (0, -.07, 1.05)); ps = []
    for i, d in enumerate(("화", "화", "화", "화", "수?", "화")): p = empty(None, (1.5, .74-.02*(5-i), 2.35)); box((2.1, .012, 1.9), '#FFF6E0', p, (0, 0, -1.0), bev=0); text(d, .95, '#CF2127' if d == '화' else '#1E5BD6', p, (0, -.02, -1.0)); ps.append(p)
    an = []; 
    for i, p in enumerate(reversed(ps[1:])): u = t[2]+.1+.26*i; p.location.y = .74-.03*(5-i); an.append(mover(p, [(0, {}), (u, {}), (u+.15, dict(rot=(-95, 0, 0)), 'io'), (u+.5, dict(loc=(3.8, -1.6, 3.8), rot=(-170, 50, 70)), 'out')]))
    g = Actor([(0, dict(x=-1.3, y=-.2, turn=10, lo=40, ro=40, lb=90, rb=90)), (t[1], dict(turn=30, lo=10, ro=10, lb=10, rb=10)), (t[2], dict(hu=8, turn=50)), (t[2]+.15, dict(rf=100, ro=10, rb=10)), *[(t[2]+.15+.13*k, dict(rf=100 if k % 2 else 130)) for k in range(1, 9)], (e[2]-.3, dict(rf=20, turn=6, hu=-4, hr=8))], T.say('간신')); b = robo([(0, dict(x=-3.1, y=.3, turn=24)), (t[1], dict(hu=6)), (t[1]+.3, dict(rf=70), 'back'), (t[2], dict(rf=0))], T.say('AI님'), scale=1.05)
    return [g, b]+an, switch(T, {0: (cam(-1.2, 1.4, 4.0), cam(-1.2, 1.4, 3.6)), 1: (cam(-1.4, 1.2, 5.0, 1.3), cam(-1.5, 1.2, 4.6, 1.3)), 2: (cam(.2, 1.3, 5.8), cam(.3, 1.35, 5.2))})
@scene('park')
def _(T):
    t, e = T.t, T.e; park(); light(520, .8); box((2.4, 1.6, .03), '#F29CB0', None, (1.9, .6, .02), bev=0); s = empty(None, (2.0, .9, 0)); box((1.5, .7, .36), '#58B86B', s, (0, 0, .22), bev=.1); box((1.5, .25, .75), '#58B86B', s, (0, .35, .5), bev=.1); ct = cat(1.1, -.1, .03, 30, True)
    new = Actor([(0, dict(x=2.0, y=-.1, z=-3)), (t[5]-.05, {}), (t[5]+.3, dict(z=0, sq=1.08), 'back'), (t[5]+.45, dict(sq=1)), (t[6], dict(rf=0, lf=0)), (t[7], dict(hu=8)), (t[7]+.3, dict(ro=150, rb=20), 'back'), *[(t[7]+.3+.2*k, dict(ro=150 if k % 2 else 125)) for k in range(1, 8)]], mouth='grin', top='#1E5BD6')
    g = Actor([(0, dict(x=-1.2, y=-.3, z=3.0, lo=130, ro=130)), (.6, dict(z=0, sq=.8), 'io'), (.8, dict(sq=1, lo=10, ro=10)), (t[1], dict(hu=10, rf=50, ro=-10, rb=110)), (t[1]+.8, dict(hr=10)), (t[3], dict(hr=-4, rf=10, ro=50, rb=60, lo=50, lb=60)), (t[3]+1, dict(ro=20, lf=60, lb=60, lo=10)), (t[4], dict(lf=10, ro=8, rb=10, lb=10)), (t[5], dict(hu=-6)), (t[5]+.4, dict(hr=8, hu=6, lo=40, ro=40)), (t[6], dict(turn=50, hr=0, lo=10, ro=10)), (t[7], dict(x=-.3, bow=12, hu=4)), (t[7]+.9, dict(bow=-4, lf=50, lb=110, lo=-10))], T.say('간신'), walk=[(t[6]+.3, t[7])])
    b = robo([(0, dict(x=-2.8, y=.2, turn=22)), (t[0], dict(rf=90)), (t[1], dict(rf=0)), (t[2], dict(hu=8)), (t[4], dict(ht=10)), (t[6], dict(sq=1.1, lf=90, rf=90, lo=40, ro=40), 'back'), (t[6]+.5, dict(sq=1, lf=0, rf=0, lo=8, ro=8))], T.say('AI님'))
    hide = lambda u: [setattr(o, 'hide_render', u < t[3]+.05) for o in ct.children]
    return [g, new, b, hide, mover(ct, [(0, dict(s=.01)), (t[3]+.05, {}), (t[3]+.3, dict(s=1), 'back')]), mover(s, [(0, dict(loc=(2.0, .9, -2))), (t[4]+.1, {}), (t[4]+.4, dict(loc=(2.0, .9, 0)), 'back')])], switch(T, {0: (cam(-1.2, 1.5, 6.4), cam(-1.2, 1.3, 5.8)), 1: push(-1.2, 1.5), 2: push(-2.8, 1.25, 3.4, 3.1), 3: (cam(0, 1.1, 5.4, 1.2), cam(.3, 1.1, 5.0, 1.2)), 4: (cam(1.0, 1.0, 5.6), cam(1.2, 1.0, 5.2)), 5: (cam(.5, 1.15, 5.4, 1.8), cam(.7, 1.2, 4.9, 1.8)), 6: push(-2.8, 1.25, 3.6, 2.9), 7: (cam(.9, 1.3, 4.8), cam(.9, 1.35, 4.2))})
@scene('fit')
def _(T):
    t, e = T.t, T.e; room('#F7E3EC', '#C9A58A', '#B04A78', 24); light(); cyl(.03, 3.2, '#8B95A8', None, (-2.9, 1.8, 2.3), (0, 90, 0)); [box((.34, .12, 1.0), c, None, (-4.1+.42*i, 1.8, 1.72), bev=.05) for i, c in enumerate(('#CF2127', '#1E5BD6', '#58B86B', '#F2C230', '#7B4FC9', '#22252B'))]; box((1.5, .1, 2.9), '#E3B23C', None, (2.5, 1.3, 1.5), (0, 0, -24), bev=.04); box((1.3, .05, 2.7), '#CFE8F5', None, (2.48, 1.23, 1.5), (0, 0, -24), bev=.02, rough=.04); sign("미래의 나 옷가게", .27, 2.7, .55, '#B04A78', '#FFFFFF', None, (-.2, 2.3, 3.0))
    g = Actor([(0, dict(x=0, y=-.1, lo=50, ro=50)), (.3, dict(lo=70, ro=70, hu=-14)), (t[1], dict(lo=30, ro=30, hu=4)), (t[2], dict(hu=-20, lo=45, ro=45)), (t[2]+.6, dict(hu=6)), (t[3]+.2, {}), (t[3]+.6, dict(hu=26, lo=10, ro=10, sq=1.0)), (t[3]+1.0, dict(sq=1.2, hu=30), 'io'), (e[3]-.1, dict(sq=.95), 'bounce'), (e[3], dict(sq=1))], T.say('간신'), 'sad', top='#1E5BD6')
    for k, x in (('l', -1), ('r', 1)): box((.3, .34, 1.15), '#1E5BD6', g.m.arms[k][1], (0, 0, -.55), bev=.07)
    box((1.25, .75, .95), '#1E5BD6', g.m.body, (0, .02, .2), bev=.1); box((1.45, .95, .7), '#1E5BD6', g.m.root, (0, .02, .36), bev=.1); sign("3년 뒤의 나", .13, .7, .22, '#FFFFFF', '#CF2127', g.m.body, (.25, -.42, .45), (0, 10, 0))
    b = robo([(0, dict(x=-1.9, y=.1, turn=24)), (t[1], dict(rf=60)), (t[1]+1, dict(rf=0, hr=6)), (t[2], dict(hr=0)), (t[3], dict(x=-1.35, hu=10)), (t[3]+.5, dict(rf=130), 'back'), (e[3], dict(rf=140))], T.say('AI님'))
    return [g, b], switch(T, {0: (cam(.3, 1.3, 5.6), cam(.2, 1.3, 4.9)), 1: push(-1.8, 1.3, 3.8, 3.3), 2: push(0, 1.5, 3.6, 3.1), 3: (cam(-.5, 1.3, 5.2), cam(-.4, 1.4, 4.6))})
@scene('noai')
def _(T):
    t, e = T.t, T.e; living(); desk_set(); ph = phone(0, "", "안 돼!", .4); eyes(ph, 16); ph2 = None
    g = Actor([(0, dict(x=-1.0, y=.6, z=.1, turn=30, lf=75, rf=75, lo=-8, ro=-8, lb=60, rb=60)), (t[1], dict(hu=6)), (t[2], {}), (t[2]+.15, dict(bow=-20, lo=90, ro=90, lf=0, rf=0, lb=20, rb=20, x=-1.3), 'out'), (t[4], dict(bow=0, lo=40, ro=40, lb=90, rb=90, turn=24)), (t[5], dict(lo=10, ro=10, lb=20, rb=20)), (t[6], dict(hu=4, bow=10, turn=44)), (t[7]+.5, dict(hr=10)), (t[8], dict(hr=0, bow=0, hu=10)), (t[8]+.3, dict(rf=90, ro=4, rb=4), 'back')], T.say('간신'))
    b = robo([(0, dict(x=1.5, y=.3, z=0, turn=-34)), (t[1], dict(rf=70, hu=-10)), (t[2], {}), (t[2]+.18, dict(x=2.3, hr=24, sq=.85), 'out'), (t[3], dict(x=2.1, hr=0, sq=1, rf=0, turn=-20)), (t[5], dict(hu=4)), (t[5]+1.3, dict(hr=6)), (t[6], dict(hr=0, ht=-10)), (t[7], dict(hu=-22, sq=.94)), (t[7]+.6, dict(hr=-8)), (t[8], dict(hu=0, hr=0, sq=1, turn=-40)), (t[8]+.4, dict(lf=90, lo=4), 'back')], T.say('AI님'), scale=1.2)
    return [g, b, mover(ph, [(0, dict(loc=(.5, -.2, 5))), (t[2]-.05, {}), (t[2]+.15, dict(loc=(.5, -.2, 0)), 'io'), (t[2]+.25, dict(rot=(0, 8, 0))), (t[2]+.4, dict(rot=(0, 0, 0)), 'back'), (t[3]+.2, dict(rot=(0, -8, 10))), (t[3]+1.0, dict(rot=(0, 8, -10))), (e[3]-.15, dict(rot=(0, 0, 0))), (e[3]+.1, dict(loc=(.5, 4.5, -3)), 'io')])], switch(T, {0: (cam(.2, 1.25, 5.2), cam(.1, 1.3, 4.7)), 1: push(1.5, 1.35, 3.6, 3.2), 2: (cam(.5, 1.35, 5.8), cam(.5, 1.35, 5.0)), 3: (cam(.5, 1.4, 4.4, 1.0), cam(.5, 1.45, 3.9, 1.0)), 4: push(-1.2, 1.55, 3.3, 3.1), 5: push(2.1, 1.35, 3.8, 3.0), 6: push(-1.1, 1.6, 3.4, 3.1), 7: push(2.1, 1.3, 3.2, 2.6), 8: (cam(.4, 1.3, 5.4), cam(.4, 1.35, 4.8))}, (2,))
@scene('alarm')
def _(T):
    t, e = T.t, T.e; room('#DCE8F5', '#D9A566', '#4FA3E0', 24); light(); sofa(-1.4, .9); ph = phone(1.1, "11:00", "지금 이거 하면서\n뭐 피하고\n있어?", .165); eyes(ph, 10); [setattr(o.location, 'z', o.location.z+.32) for o in ph.children if abs(o.location.z-2.05) < .28 and abs(o.location.x) > .2]; st = [cyl(.03, .1, '#8FE3FF', None, (0, 0, 0), r2=.002, emit=.6) for _ in range(3)]
    g = Actor([(0, dict(x=-.65, y=.75, z=.64, rx=-90, turn=90)), (t[1], dict(hu=-24, ht=-16), 'back'), (t[2]+.9, {}), (t[3], dict(x=-1.2, y=.1, z=.0, rx=0, turn=30, hu=0, ht=0, lo=100, ro=100), 'io'), (t[3]+.2, dict(sq=.9)), (t[3]+.4, dict(sq=1, bow=-16, lo=30, ro=30)), (t[4], dict(turn=0, ht=-40, lf=40, rf=40, lo=-12, ro=-12, lb=110, rb=110, bow=4)), (t[5], dict(ht=-30)), (t[6], dict(hu=-22, ht=-44)), (t[7]+.6, {}), (t[7]+.9, dict(hu=20, ht=0, bow=-10, lo=60, ro=60, lb=40, rb=40), 'back')], T.say('간신'), 'flat', shake=[(t[4], e[6])])
    b = robo([(0, dict(x=1.5, y=.2, turn=-30)), (t[2], dict(hu=6)), (t[2]+.9, dict(hr=10)), (e[2]-.1, {}), (t[3]+.15, dict(x=5.5, hr=40, sq=.8), 'out')], T.say('AI님'))
    def sweat(u):
        p = g.m.root.location
        for i, o in enumerate(st): c = (u*1.3+i*.33) % 1; o.hide_render = not (t[4] < u < t[7]); o.location = (p.x-.42+.4*i, p.y-.3, 2.15-c*.7)
    return [g, b, sweat, mover(ph, [(0, dict(loc=(1.1, .5, 5.5))), (e[2]-.05, {}), (t[3]+.15, dict(loc=(1.1, .5, 0)), 'io'), (t[3]+.3, dict(rot=(0, -6, -14)), 'back'), *[(t[3]+.3+.1*k, dict(rot=(0, -6+5*(-1)**k, -14))) for k in range(1, 8)], (t[3]+1.2, dict(rot=(0, -4, -16))), (t[5], dict(loc=(.6, .2, 0), rot=(8, -10, -22)), 'back'), (t[7], dict(loc=(.5, .1, 0), rot=(0, 0, -18))), (t[7]+.9, dict(rot=(10, -6, -18)), 'back')])], \
        switch(T, {0: (cam(.2, 1.1, 5.8), cam(.1, 1.1, 5.4)), 1: (((-2.0, -2.9, 1.5), (-1.5, .7, .9), 38), ((-2.0, -2.7, 1.5), (-1.5, .7, .9), 38)), 2: push(1.5, 1.3, 3.5, 3.0), 3: (cam(.1, 1.3, 5.8), cam(.2, 1.35, 5.2)), 4: push(-1.2, 1.5, 3.3, 2.9), 5: (cam(.5, 1.6, 3.8, 1.0), cam(.4, 1.6, 3.4, 1.0)), 6: push(-1.2, 1.5, 2.9, 2.6), 7: (cam(-.2, 1.35, 5.0), cam(-.2, 1.4, 4.5))}, (3,))
@scene('museum')
def _(T):
    t, e = T.t, T.e; dark('#3A2A22', '#4A1620'); light(240, .38, (1, .9, .8)); spot(1.9, 380); screen(.4, 2.0, 3.6, 2.0, '#31415E', 1.6); cyl(.42, .8, '#E9EDF2', None, (2.7, .3, .4)); paper(2.7, .25, 1.15, (0, 0, 14), t='답장'); sign("3주 전 유물", .15, 1.0, .26, '#E3B23C', '#222222', None, (2.7, -.18, .5)); cyl(.28, .06, '#15171B', None, (-2.9, .2, 1.5), (90, 0, 0))
    m = empty(None, (.4, 1.45, 1.55)); box((1.5, .06, .3), '#3E6FB0', m, (.3, 0, -.2), bev=.05); box((.9, .07, .24), '#CF2127', m, (.35, -.02, .08), bev=.04); box((.24, .07, .26), SKIN, m, (-.25, -.02, .08), bev=.03); box((.14, .07, .34), K_, m, (-.45, -.02, .08), bev=.02); ar = box((.5, .07, .1), '#CF2127', m, (-.75, -.03, .2), bev=.03); box((.16, .07, .16), '#FFFFFF', m, (-1.35, -.02, .3), bev=.03); text("충전기", .12, '#FFE27A', m, (-1.35, -.05, .5), emit=.5); hd = [box((.1, .07, .2), SKIN, m, (.3, -.06, .35), bev=.03) for _ in (0, 1)]; ball(.05, '#FF3A2A', None, (-1.2, 1.45, 2.8), emit=4); text("최근 2시간", .15, '#FFFFFF', None, (-.65, 1.45, 2.8), emit=.5)
    g = Actor([(0, dict(x=-1.3, y=-.4, turn=40, hu=10)), (t[1], dict(turn=10, hu=-4)), (t[1]+.3, dict(hr=12)), (t[2], dict(hr=0, turn=30)), (t[3], dict(turn=-14, hu=12)), (t[3]+.05, dict(lf=50, rf=50, lb=60, rb=60, lo=20, ro=20)), *[(t[3]+.05+.1*k, dict(lo=-16 if k % 2 else 24, ro=-16 if k % 2 else 24)) for k in range(1, int((e[3]-t[3])/.1))]], T.say('간신'))
    b = robo([(0, dict(x=-2.6, y=.0, turn=34)), (t[2], dict(turn=40, hu=-4)), (t[2]+.3, dict(rf=80, hr=8), 'back'), (t[3], dict(rf=0, hr=0)), (e[3]-.2, dict(hu=10))], T.say('AI님'), scale=1.05)
    def vid(u): ar.location.x = -.75-.14*abs(math.sin(u*4)); [setattr(h.location, 'x', .3+k*(.05+.13*abs(math.sin(u*14)))) for h, k in zip(hd, (-1, 1))]
    return [g, b, vid], switch(T, {0: (cam(.3, 1.4, 6.2, 1.5), cam(.3, 1.6, 5.0, 1.5)), 1: push(-1.3, 1.5, 3.4, 2.9), 2: (((.3, -3.4, 1.9), (.5, 1.4, 1.75), 42), ((.3, -2.8, 1.9), (.6, 1.4, 1.8), 42)), 2.6: push(-2.5, 1.25, 3.4, 3.1), 3: (cam(-1.7, 1.35, 4.6), cam(-1.7, 1.35, 4.1))})
@scene('soccer')
def _(T):
    t, e = T.t, T.e; pitch(); goal(-.3, 1.4); light(600, .7); sc = empty(None, (-.3, 3.2, 3.0)); box((3.2, .12, 1.0), K_, sc, bev=.04); text("0 : 0", .55, '#FFE27A', sc, (0, -.08, .12), emit=.9); text("경기 시간 10년", .17, '#FF5A4A', sc, (0, -.08, -.32), emit=.9); balls = []
    for i, (w, c) in enumerate((("평가", '#CF2127'), ("비교", '#1E5BD6'), ("눈치", '#22252B'))): o = empty(None, (4.5, -1.5, 1)); ball(.36, c, o); text(w, .24, '#FFFFFF', o, (0, -.38, 0), emit=.4); balls.append(o)
    g = Actor([(0, dict(x=-.5, y=.1, turn=14, hu=-8, lf=40, rf=40, lo=-10, ro=-10, lb=110, rb=110)), (t[1], dict(hu=-14, ht=-20)), (t[2], dict(ht=0, hu=6, lo=60, ro=60, lb=20, rb=20, lf=20, rf=20)), (t[2]+.5, dict(x=-1.2, roll=-20, lo=120, ro=120), 'out'), (t[2]+.9, dict(x=.4, roll=22), 'io'), (t[2]+1.35, dict(x=-.4, roll=0, z=.3), 'io'), (t[2]+1.6, dict(z=0)), (t[3], dict(lo=30, ro=30, lf=50, rf=50, lb=100, rb=100, hu=-12)), (t[4], dict(hu=8)), (t[4]+.4, dict(turn=170, hu=20), 'io'), (e[4], {})], T.say('간신'), 'flat'); [box((.27, .26, .28), '#58B86B', g.m.arms[k][1], (0, 0, -.34), bev=.08) for k in 'lr']
    b = robo([(0, dict(x=1.7, y=-.1, turn=-34)), (t[2], dict(hu=4)), (t[2]+1.4, dict(hr=6)), (t[4], dict(hr=0, hu=10, lf=130, lo=10), 'back')], T.say('AI님')); w = cyl(.05, .18, '#F2C230', None, (1.35, -.5, 1.15), (90, 0, 0)); an = []
    for i, o in enumerate(balls): u = t[2]+.25+.4*i; x = (-1.5, .9, -.3)[i]; an.append(mover(o, [(0, {}), (u, {}), (u+.25, dict(loc=(x, -.3, 1.5)), 'lin'), (u+.7, dict(loc=(x+(-3.5, 4, -1)[i], -2.5, 4.5)), 'out')]))
    return [g, b]+an, switch(T, {0: (cam(.5, 1.2, 5.8), cam(.5, 1.2, 5.4)), 1: push(-.5, 1.45, 3.4, 3.0), 2: (cam(0, 1.3, 6.0), cam(0, 1.3, 5.6)), 3: push(-.4, 1.45, 3.2, 2.7), 4: (cam(.2, 1.4, 6.0), ((.0, -6.4, 1.6), (-.1, 0, 1.75), 38))}, (2,))
def nightroom(): room('#2E3554', '#4A3A3A', None, 24); night(); box((1.5, .1, .6), K_, None, (-1.9, 2.4, 2.6), bev=.06); text("02:00", .36, '#FF5A4A', None, (-1.9, 2.32, 2.6), emit=1.5)
@scene('night')
def _(T):
    t, e = T.t, T.e; nightroom(); table(-.3, '#6B4A33'); box((.8, .55, .4), '#CF2127', None, (1.1, 2.0, .2), bev=.03); dr = box((1.1, .1, 2.3), '#8A5A34', None, (2.3, 2.3, 1.15), bev=.03); ck = empty(None, (4.5, .3, .0)); box((.7, .55, .4), '#CF2127', ck, (0, 0, .2), bev=.03); text("치킨", .22, '#FFFFFF', ck, (0, -.29, .2)); [box((.07, .07, .2), '#15171B', ck, (k*.2, 0, -.05)) for k in (-1, 1)]
    z = [text("Z", .22+.1*i, '#FFFFFF', None, (.1+.28*i, -.2, 1.7+.3*i), (90, 12, 0), emit=.7) for i in range(3)]; a = t[1]+(e[1]-t[1])*.5
    g = Actor([(0, dict(x=-.3, y=.55, z=.1, lf=50, rf=50, lb=40, rb=40)), (t[1], dict(hu=-10)), (t[1]+.9, dict(hu=4, rf=80, rb=70)), (a, dict(rf=50, hu=0)), (a+.3, dict(hu=-14)), (a+.45, dict(hu=-6)), (a+.9, dict(bow=40, hu=-24, hr=12), 'io'), (e[1], dict(bow=42))], [T.say('간신')[0][:1]+(a+.5,)], 'flat'); b = robo([(0, dict(x=1.7, y=.4, turn=-30)), (.3, dict(lf=80), 'back'), (t[1], dict(lf=0)), (e[1], dict(ht=-10))], T.say('AI님'), scale=1.05)
    zz = lambda u: [(setattr(o, 'hide_render', u < a+.9), setattr(o.location, 'z', 1.5+.3*i+.1*math.sin(u*4+i))) for i, o in enumerate(z)]
    def walkbox(u): k = min(1, max(0, (u-a-.2)/1.3)); ck.location = (4.5-3.4*k, -.9, .06+.08*abs(math.sin(u*16))*(k < 1)); ck.rotation_euler = (0, R(7*math.sin(u*16))*(k < 1), 0)
    return [g, b, zz, walkbox], [(0, t[1], cam(.5, 1.25, 5.2), cam(.5, 1.25, 4.9)), (t[1], a, *push(-.3, 1.55, 3.7, 3.3)), (a, e[1], cam(.2, 1.1, 5.8), cam(.2, 1.05, 5.2))]
@scene('chick')
def _(T):
    t, e = T.t, T.e; nightroom(); box((2.7, 1.4, .4), '#FFFFFF', None, (-.2, .5, .35), bev=.1); box((.3, 1.5, 1.1), '#8A5A34', None, (-1.7, .5, .55)); box((.5, .8, .2), '#E9EDF2', None, (-1.2, .5, .62), bev=.08); bl = box((1.6, 1.3, .36), '#4FA3E0', None, (.35, .5, 2.9), bev=.14); z = [text("Z", .22+.1*i, '#FFE27A', None, (0, 0, 0), (90, 12, 0), emit=.8) for i in range(3)]; a = t[1]+.9
    g = Actor([(0, dict(x=2.9, y=-.3, turn=-40)), (t[1], dict(x=1.6, turn=-60)), (t[1]+.35, dict(z=.9, y=.3, x=1.0, rx=-40, turn=40, lo=120, ro=120), 'out'), (a, dict(x=.6, y=.5, z=.78, rx=-90, turn=90, lo=8, ro=8), 'bounce'), (e[1], {})], [(t[1], a+.4)], walk=[(0, t[1])]); b = robo([(0, dict(x=-2.9, y=-.2, turn=30)), (t[0]+.1, dict(hu=6)), (e[1], dict(hu=-6))], T.say('AI님'), scale=1.05)
    def zz(u):
        for i, o in enumerate(z): c = ((u-a)*.7+i*.33) % 1; o.hide_render = u < a+.3; o.location = (-.9+.5*c, .1, 1.1+1.2*c); o.scale = (.4+c,)*3
    return [g, b, zz, mover(bl, [(0, {}), (a, {}), (a+.3, dict(loc=(.35, .5, .82)), 'bounce')])], [(0, t[1], *push(-2.8, 1.25, 3.6, 3.3)), (t[1], e[1], cam(0, 1.2, 5.8), cam(-.3, 1.0, 4.8))]
@scene('quit')
def _(T):
    t, e = T.t, T.e; burst('#E8622C', '#F58A3C'); light(); p = empty(None, (0, .9, 2.85)); f1 = empty(p); sign("야식 끊기", .36, 2.4, .7, K_, '#FFFFFF', f1); f2 = empty(p, (0, .1, 0), (0, 0, 180)); sign("9시에 이 닦기", .32, 2.6, .7, '#F2C230', '#222222', f2); pl = empty(None, (.9, -.6, -2)); cyl(.5, .07, '#FFFFFF', pl, (0, 0, .85), r2=.6); cyl(.28, .82, '#22304F', pl, (0, 0, .41)); r = random.Random(8)
    for i in range(6): box((.3, .25, .2), '#8CEBCB', pl, (-.25+.25*(i % 3), -.1+.2*(i//3), 1.0+.12*(i % 2)), (r.randint(0, 40), r.randint(0, 40), i*40), bev=.09)
    g = Actor([(0, dict(x=-.5, y=0, sq=.9)), (.15, dict(sq=1.08, ro=150, rb=30, hu=12), 'back'), *[(.15+.16*k, dict(ro=150 if k % 2 else 120, z=.12*(k % 2))) for k in range(1, 9)], (t[1], dict(ro=20, z=0, sq=1, hu=0, turn=30, rb=10)), (t[2], dict(turn=0, rf=50, ro=-10, rb=110, hr=8)), (t[2]+.9, dict(ro=40, rf=20, hr=0, hu=10)), (t[3]+.9, dict(turn=40, hu=-6)), (t[4], dict(x=-.1, rf=70, rb=30, ro=10)), (t[4]+.45, dict(rf=60, rb=110, ro=-14)), (t[4]+.9, dict(bow=-18, hu=10, lo=90, ro=90, rf=10, rb=30), 'back'), (e[4], dict(ht=50, bow=-22))], T.say('간신'))
    b = robo([(0, dict(x=3.8, y=.1, turn=-34)), (t[1]-.1, {}), (t[1]+.2, dict(x=1.9), 'out'), (t[1]+1.0, dict(lf=120, lo=10), 'back'), (t[1]+1.9, dict(lf=0)), (t[3], dict(hu=8, lf=60, rf=60, lo=30, ro=30), 'back'), (t[3]+.6, dict(lf=0, rf=0))], T.say('AI님'))
    return [g, b, mover(p, [(0, dict(loc=(0, .9, 4.6))), (.3, dict(loc=(0, .9, 2.85)), 'bounce'), (t[2]+.7, {}), (t[2]+1.1, dict(rot=(0, 0, 180)), 'back')]), mover(pl, [(0, {}), (t[3]+1.0, {}), (t[3]+1.3, dict(loc=(.9, -.6, 0)), 'back')])], switch(T, {0: (cam(-.2, 1.5, 6.0), cam(-.2, 1.55, 5.4)), 1: (cam(.9, 1.3, 5.0), cam(1.2, 1.3, 4.3)), 2: (cam(-.1, 1.55, 5.8), cam(-.1, 1.6, 5.3)), 3: (cam(1.1, 1.25, 4.8), cam(1.1, 1.25, 4.4)), 4: (cam(.1, 1.35, 4.4), cam(.1, 1.35, 3.8))})
@scene('who')
def _(T):
    t, e = T.t, T.e; living(); br = brush(None, (.2, -.9, .1), (0, 90, 0), .9) if 0 else None; h = empty(None, (1.9, 1.4, 0)); gm = h
    gh = Actor([(0, dict(x=1.9, y=1.0, z=-3)), (t[2]+.2, {}), (t[2]+.6, dict(z=0), 'back'), (t[3]+.9, {}), (t[3]+1.3, dict(rf=75, ro=10, rb=20), 'io')], mouth='grin', top='#1E5BD6'); box((.6, .1, .18), '#F2C230', gh.m.head, (0, -.24, .31), bev=.04)
    g = Actor([(0, dict(x=-.9, y=-.3, turn=30)), (.2, dict(rf=90, ro=0, rb=10), 'back'), (t[0]+1.2, dict(rf=10, lo=50, ro=50, lb=90, rb=90, hu=6)), (t[1], dict(lo=10, ro=10, lb=10, rb=10, hu=0)), (t[2], dict(hu=-8, rf=50, ro=-10, rb=110)), (t[2]+.9, dict(turn=60, hu=6)), (t[3], dict(rf=10, rb=10)), (t[3]+1.0, dict(turn=10, hu=-20)), (e[3], dict(rf=70, rb=10, hu=-16))], T.say('간신'), 'flat'); b = robo([(0, dict(x=.9, y=.0, turn=-40)), (t[1], dict(hr=8, hu=-4)), (t[2], dict(hr=0)), (t[3], dict(turn=-20, x=.6, hu=4)), (t[3]+.9, dict(rf=60, ro=10, hu=-10), 'back')], T.say('AI님'), scale=1.05)
    bb = brush(None, (-.1, -.7, 2.9), (0, 0, 0), .8); gl = ball(.45, '#FFF2A0', None, (-.1, -.5, 3.2), emit=1.5)
    def glow(u): k = bk((u-t[3]-.8)/.6) if u > t[3]+.8 else 0; z = 4.4-2.9*k; bb.location = (-.15, -.8, z); bb.rotation_euler = (0, 0, R(u*200)); gl.location = (-.15, -.3, z+.25); gl.scale = (.9+.1*math.sin(u*12),)*3
    return [g, b, gh, glow], switch(T, {0: (cam(-.4, 1.3, 4.9), cam(-.5, 1.35, 4.2)), 1: push(.9, 1.2, 3.5, 3.1), 2: (cam(.3, 1.3, 5.6), cam(.5, 1.35, 5.0)), 3: push(.6, 1.2, 3.6, 3.3), 3.45: (cam(-.1, 1.4, 5.2, 1.0), cam(-.15, 1.45, 4.3, 1.0))})
@scene('sword')
def _(T):
    D = T.D; dark('#1B1440', '#241A55'); light(260, .35, amb=(.6, .5, 1)); rock = empty(None, (0, -.1, 0)); box((1.3, 1.0, .5), '#8B95A8', rock, (.0, .1, .25), bev=.18); g = Actor([(0, dict(x=-.5, y=.3, z=.0, bow=30, rf=60, lf=60, hu=-10)), (.35, dict(bow=36, sq=.9)), (.55, dict(x=-.4, bow=-6, z=.5, rf=0, lf=0, ro=152, lo=60, lb=80, rb=0, hu=14, sq=1.06), 'back'), (D, dict(z=.52))], [(.5, 1.4)], 'grin', shake=[(0, .4)]); br = brush(None, (0, -.2, .8), (0, 0, 0), 1.0); gl = ball(.14, '#FFFFFF', None, (0, 0, 0), emit=9); bolts = []
    for s in range(3):
        r = random.Random(s+3); L_ = []
        for k in (-1, 1):
            x, z = k*1.7, 3.8
            for i in range(7): nx, nz = x+r.uniform(-.4, .4), z-.5; l = math.hypot(nx-x, nz-z); L_.append(box((.07, .05, l), '#FFF2A0', None, ((x+nx)/2, 1.5, (z+nz)/2), (0, math.degrees(math.atan2(nx-x, nz-z)), 0), bev=0, emit=7)); x, z = nx, nz
        bolts.append(L_)
    def fx(u):
        up = u > .5; p = g.m.root.location; br.location = (p.x+.82, -.1, p.z+1.95) if up else (0, -.2, .8); gl.location = (br.location.x, -.2, br.location.z+.75); gl.scale = (1+.5*math.sin(u*30),)*3; gl.hide_render = not up; n = int(u*9)
        for s, L_ in enumerate(bolts): [setattr(o, 'hide_render', not (up and n % 4 == s)) for o in L_]
    return [g, fx], [(0, .5, cam(-.1, .9, 3.6, .7), None, .08), (.5, D, ((0, -5.6, .5), (0, 0, 1.75), 36), ((0, -4.6, .5), (0, 0, 1.8), 36), .16)]
@scene('level')
def _(T):
    t, e = T.t, T.e; gamebg = None; box((20, 10, .1), '#58B86B', None, (0, 0, -.05), bev=0); box((24, .1, 9), '#5FB4F0', None, (0, 3.4, 4), bev=0, emit=.3); [box((.7, .7, .7), '#B5723A', None, (x, 2.2, .35)) for x in (-4.2, -3.5, 3.5, 4.2)]; light(); lv = empty(None, (0, 1.4, 5)); text("Lv.1", .7, '#FFE27A', lv, emit=.5, ext=.05); conf = [(box((.1, .02, .07), random.Random(i).choice(['#F2C230', '#CF2127', '#1E5BD6', '#FFFFFF']), None, (0, 0, 0), bev=0), random.Random(i+50)) for i in range(40)]; cs = [(o, r.uniform(-3, 3), r.uniform(-.8, 1.3), r.uniform(0, 4), r.uniform(1, 2)) for o, r in conf]; ar = empty(None, (2.6, .8, 0)); cyl(.05, 1.6, '#8A5A34', ar, (0, 0, .8)); aa = empty(ar, (0, -.05, 1.6)); box((1.4, .08, .42), '#F2C230', aa, bev=.02); text("되고 싶은 나", .2, '#222222', aa, (0, -.06, 0))
    g = Actor([(0, dict(x=-.9, y=0, ro=150, lo=150, z=.2)), *[(.16*k, dict(z=.25*(k % 2), sq=1.05 if k % 2 else .93)) for k in range(1, int(t[1]/.16))], (t[1]-.02, dict(z=0, sq=1)), (t[1]+.1, dict(ro=20, lo=20, lf=70, rf=70, lb=40, rb=40, hu=24, bow=-4), 'out'), (e[1], dict(lf=30, rf=30)), (t[2]+.6, dict(hu=0, turn=40, lf=10, rf=10, lb=10, rb=10)), (e[2], dict(turn=60, hu=4))], T.say('간신')); b = robo([(0, dict(x=1.1, y=-.1, turn=-24)), (.2, dict(lf=90, rf=90, lo=30, ro=30), 'back'), (1.2, dict(lf=0, rf=0)), (t[2], dict(hr=8)), (t[2]+.9, dict(hr=0, turn=20, rf=90), 'back')], T.say('AI님'))
    return [g, b, lambda u: [(setattr(o, 'location', (x, y, (z0-v*u) % 4)), setattr(o, 'rotation_euler', (u*5+x, u*7, x))) for o, x, y, z0, v in cs], mover(lv, [(0, {}), (.35, dict(loc=(0, 1.4, 2.75)), 'bounce'), (t[0]+1.3, {}), (t[0]+1.5, dict(s=1.5), 'out'), (t[0]+1.7, dict(s=1))]), mover(ar, [(0, dict(rot=(0, 0, -150))), (t[2]+.8, {}), (t[2]+1.3, dict(rot=(0, 0, 0)), 'back')])], switch(T, {0: (cam(0, 1.4, 6.0), cam(0, 1.4, 5.5)), 1: push(-.9, 1.5, 3.4, 2.9), 2: (cam(.9, 1.2, 5.4), cam(1.0, 1.2, 5.0))})
@scene('sofa')
def _(T):
    t, e = T.t, T.e; living(); sofa(.4, .7, '#E8622C', 1.0); g = Actor([(0, dict(x=-.1, y=.15, z=.2, turn=20)), (t[1], dict(hu=4)), (t[2], {}), (t[2]+.15, dict(z=.75, hu=24, lo=120, ro=120, sq=1.08), 'out'), (t[2]+.45, dict(z=.2, sq=.85)), (t[2]+.6, dict(sq=1, lo=60, ro=60, lb=80, rb=80)), (t[3]+.8, dict(lo=10, ro=10, lb=20, rb=20, hu=-8)), (t[4]+1.2, dict(hu=4, turn=34)), (t[5], dict(hu=6, lo=30, ro=30)), (t[6]+.8, dict(hu=-6, lo=10, ro=10)), (e[6], dict(hu=10))], T.say('간신')); b = robo([(0, dict(x=1.35, y=.2, z=.36, turn=-28)), (t[1], dict(turn=0)), (t[2], dict(hr=6)), (t[3], dict(hr=0, turn=-20)), (t[4], dict(hu=6)), (t[4]+1.3, dict(rf=0, lf=70, lo=0), 'back'), (t[5], dict(lf=0)), (t[6], dict(turn=-34, hr=4))], T.say('AI님'), scale=1.0); br = brush(None, (.55, -.55, 1.0), (30, 0, 0), .6)
    return [g, b], switch(T, {0: push(-.1, 1.6, 3.9, 3.5), 1: push(1.35, 1.45, 3.2, 2.9), 2: (cam(.4, 1.5, 5.2), cam(.3, 1.5, 4.8)), 3: push(1.35, 1.45, 3.7, 3.3), 4: (cam(.6, 1.35, 5.0), cam(.6, 1.35, 4.2)), 5: push(-.1, 1.6, 3.4, 3.2), 6: (cam(.7, 1.3, 4.6, 1.2), cam(.7, 1.3, 4.0, 1.2))}, (2,))
@scene('rec')
def _(T):
    t, e = T.t, T.e; dark(); light(330, .45); ph = phone(-2.5, "", "틀까?", .3, .2); eyes(ph, 10); sc = empty(None, (1.0, 1.4, 1.95)); box((3.6, .1, 2.1), K_, sc, bev=.05); box((3.45, .05, 1.95), '#3C5AA0', sc, (0, -.05, 0), bev=.02, emit=.35); ct = text("0", .5, '#FFE27A', sc, (.85, -.12, .5), emit=.7); text("번", .25, '#FFE27A', sc, (1.5, -.12, .5), emit=.7); text("AI님께 박수", .18, '#FFFFFF', sc, (.9, -.12, .85), emit=.5); z = empty(sc, (.85, -.12, -.45)); z1 = text("나한테", .18, '#FFFFFF', z, (0, 0, .32), emit=.5); z2 = text("0번", .5, '#FF7A6A', z, (0, 0, 0), emit=.7)
    mini = Actor([(0, dict(x=.15, y=1.05, z=1.12, lf=50, rf=50, lb=60, rb=60))]); mini.m.root.scale = (.55,)*3
    def clapv(u): mini(u); mini.m.root.scale = (.55,)*3; mini.m.clasp(15+15*math.sin(u*26)); show = u > t[2]-.1; [setattr(o, 'hide_render', not show) for o in mini.m.root.children_recursive if o.type == 'MESH' and o not in sum(mini.mouths.values(), [])]; [setattr(o, 'hide_render', not show or n != 'grin') for n, os_ in mini.mouths.items() for o in os_]; k = min(1, max(0, (u-t[2])/1.6)); ct.data.body = f'{int(7200*out(k)):,}'; zz = u > t[4]; z1.hide_render = z2.hide_render = not zz; z.scale = (1+.9*(1-out((u-t[4])/.25)),)*3
    g = Actor([(0, dict(x=-.9, y=-.5, turn=0)), (t[1], dict(hu=12, lo=45, ro=45, lb=95, rb=95, sq=1.05), 'back'), (t[2], dict(turn=40, sq=1)), (t[2]+1.0, dict(lo=20, ro=20, lb=20, rb=20, hu=0)), (t[3], dict(turn=60, hu=6)), (t[4], {}), (t[4]+.4, dict(hu=-22, bow=10, turn=20), 'io'), (e[4], dict(hu=-26))], T.say('간신')); b = robo([(0, dict(x=3.3, y=-.3, turn=-40)), (t[2], dict(lf=90), 'back'), (t[3], dict(lf=0)), (t[4], dict(hu=-8))], T.say('AI님'), scale=1.0)
    return [g, b, clapv, mover(ph, [(0, dict(loc=(-2.5, .2, 4))), (.2, dict(loc=(-2.5, .2, 0)), 'bounce'), (.5, dict(rot=(0, 8, 16)), 'back')])], switch(T, {0: (cam(-1.3, 1.35, 5.4), cam(-1.3, 1.35, 5.0)), 1: push(-.9, 1.5, 3.5, 2.9), 2: (cam(.7, 1.6, 5.6), cam(.9, 1.75, 4.6)), 3: push(-.9, 1.5, 3.1, 2.8), 4: (cam(.6, 1.6, 5.4), cam(.2, 1.55, 4.8))})
@scene('dark')
def _(T):
    t, e = T.t, T.e; dark('#1B2038', '#0C0F1C'); light(60, .12); spot(0, 900); tear = box((.06, .04, .16), '#8FE3FF', None, (0, 0, 0), bev=.03, emit=.7)
    g = Actor([(0, dict(x=-.5, y=0, hu=-24, lf=46, rf=46, lo=-4, ro=-4, lb=70, rb=70)), (1.2, dict(lf=54, rf=40)), (e[0]-.5, dict(lf=10, rf=10, lb=10, rb=10, lo=8, ro=8)), (t[1]+.6, dict(turn=40, hu=-4)), (t[2], dict(hu=-10)), (t[2]+.7, dict(hu=2)), (t[3]+.3, {}), (t[3]+.5, dict(hu=16, sq=1.05), 'back'), (e[3], dict(sq=1))], T.say('간신'), 'sad'); b = robo([(0, dict(x=4.5, y=0, turn=-40)), (e[0]-.4, {}), (t[1]+.3, dict(x=1.1), 'out'), (t[1]+.8, dict(hr=6)), (t[3]-.15, dict(hr=0, lf=78, rf=78, lo=22, ro=22)), (t[3]+.05, dict(lo=-52, ro=-52), 'lin'), (t[3]+.25, dict(lo=10, ro=10)), (e[3], dict(lf=60, rf=60))], T.say('AI님'), scale=1.2)
    def drop(u): m = g.m.head.matrix_world; k = ((u-t[2])*.8) % 1; tear.hide_render = not (t[2] < u < t[3]+.3); p = m @ Vector((.16, -.27, .22-.3*k)); tear.location = p
    return [g, b, drop], switch(T, {0: (cam(-.3, 1.2, 6.6, 1.9), cam(-.45, 1.3, 4.2, 1.7)), 1: (cam(.3, 1.25, 5.2), cam(.3, 1.3, 4.6)), 2: push(-.5, 1.5, 3.4, 2.7), 3: push(1.1, 1.25, 3.4, 3.1)})
@scene('gold')
def _(T):
    D = T.D; burst('#F2B81F', '#FFE27A'); light(); cs = [(box((.1, .02, .07), random.Random(i).choice(['#CF2127', '#1E5BD6', '#58B86B', '#FFFFFF']), None, (0, 0, 0), bev=0), random.Random(i).uniform(-3.2, 3.2), random.Random(i+9).uniform(-1, 1.3), random.Random(i+5).uniform(0, 4)) for i in range(60)]
    g = Actor([(0, dict(sq=.8)), *[(.17*k, dict(z=.45*(k % 2), sq=1.07 if k % 2 else .86)) for k in range(1, int(D/.17)+1)]], [(.05, 1.3)]); 
    def go(u): g(u); g.m.clasp(18+18*math.sin(u*34)); [(setattr(o, 'location', (x, y, (z-1.8*u) % 4)), setattr(o, 'rotation_euler', (u*6+x, u*8, x))) for o, x, y, z in cs]
    return [go], [(0, D, cam(0, 1.3, 5.6), cam(0, 1.35, 4.6), .1)]
@scene('nine')
def _(T):
    t, e = T.t, T.e; room('#CFEAF0', '#9CCAD6', '#4FA3E0', 24); light(); box((1.5, .06, 1.5), '#E9F8FF', None, (-2.3, 2.5, 1.9), bev=.03, rough=.05); box((1.3, .8, .2), '#FFFFFF', None, (-2.3, 1.9, .95), bev=.08); cyl(.16, .85, '#FFFFFF', None, (-2.3, 2.0, .42)); ph = phone(1.5, "9:00", "뭐 피하고\n있어?", .24); ph.location = (1.5, .5, 4)
    g = Actor([(0, dict(x=-.3, y=0, lf=50, rf=50, lb=60, rb=60, turn=0)), (.3, dict(hu=16, turn=30, lo=70, ro=70), 'back'), (t[1]-.2, dict(hu=-4, lo=20, ro=20)), (t[1], dict(turn=10)), (t[1]+.5, dict(lf=70, lo=-8, lb=70)), (t[1]+1.2, dict(lf=10, lo=8, lb=10, ro=150, rf=0, rb=10, hu=10), 'back'), (e[1]-.5, dict(ro=-22, rf=95, rb=82, hu=0), 'io'), (e[1], {}), *[(e[1]+.14*k, dict(rb=82+12*(k % 2), rf=95-6*(k % 2))) for k in range(1, int((e[2]-e[1])/.14))]], T.say('간신')); b = robo([(0, dict(x=4.2, y=0, turn=-30)), (t[2]-.2, {}), (t[2]+.15, dict(x=1.5, turn=-20), 'out'), (t[2]+.8, dict(turn=0, hu=2)), (e[2]-.5, dict(hr=10), 'back')], T.say('AI님')); br = brush(None, (0, 0, 0), (0, 0, 0), .6); fo = [ball(.05+.02*(i % 3), '#FFFFFF', g.m.head, (-.12+.07*i, -.3, .08-.03*(i % 2))) for i in range(5)]
    def hand(u):
        if u < t[1]+.9: br.hide_render = True; [setattr(c, 'hide_render', True) for c in br.children]; 
        else:
            [setattr(c, 'hide_render', False) for c in br.children]; mo = u > e[1]-.35
            if mo: p = g.m.head.matrix_world @ Vector((.2+.07*math.sin(u*22), -.36, .12)); br.location = p; br.rotation_euler = (0, R(90), 0)
            else: p = g.m.arms['r'][1].matrix_world @ Vector((0, 0, -.42)); br.location = p; br.rotation_euler = (0, 0, 0)
        [setattr(o, 'hide_render', u < e[1]-.1) for o in fo]
    return [g, b, hand, mover(ph, [(0, {}), (.2, dict(loc=(1.5, .5, 0)), 'bounce'), *[(.25+.1*k, dict(rot=(0, 5*(-1)**k, -14))) for k in range(8)], (1.2, dict(rot=(0, -6, -18))), (e[1]-.3, {}), (e[1], dict(loc=(4.8, .5, 0), rot=(0, 20, -18)), 'io')])], switch(T, {0: (cam(.5, 1.3, 5.6), cam(.6, 1.35, 5.0)), 1: push(-.3, 1.5, 4.0, 3.5), 2: (cam(.5, 1.3, 5.2), cam(.4, 1.35, 4.2))}, (0,))
def render2(outdir, w=768, h=432, spp=5, only=None, step=1):
    for n, (name, _) in enumerate(Q.SC, 1):
        if only and name not in only: continue
        T = TL(name); N = round(T.D*12); todo = [k for k in range(0, N, step) if not os.path.exists(f'{outdir}/{n:02d}_{k:04d}.png')]
        if not todo: continue
        reset(); setup(w, h, spp); CUR[0] = 1; an, cams = SH[name](T); camera((0, -6, 1.5), (0, 0, 1)); sc = bpy.context.scene; sc.render.use_persistent_data = True
        for k in todo:
            t = k/12
            for _ in (0, 1):
                for f in an: f(t)
                bpy.context.view_layer.update()
            set_cam(sc.camera, cams, t); bpy.context.view_layer.update(); sc.render.filepath = os.path.abspath(f'{outdir}/{n:02d}_{k:04d}.png'); bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    assert [n for n, _ in Q.SC] == [n for n, _ in Q.SC if n in SH], set(n for n, _ in Q.SC)-set(SH); o = dict(a.split('=') for a in sys.argv[2:]); os.makedirs(sys.argv[1], exist_ok=True)
    render2(sys.argv[1], int(o.get('w', 768)), int(o.get('h', 432)), int(o.get('spp', 5)), o['only'].split(',') if 'only' in o else None, int(o.get('step', 1)))
