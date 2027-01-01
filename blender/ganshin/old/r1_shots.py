"""1편 새 버전 앞부분 컷. python r1_shots.py <폴더> [only=1,2] [step=6] [w= h= spp=]"""
from anim import *
import r1_script as Q
SH = []
def shot(f): SH.append(f); return f
def living():
    room('#F1E8D6', '#D9A566', '#2F7D5B', 20); sofa(-1.5, .9); box((1.3, 1, .5), '#8A5A34', None, (1.7, .7, .25)); box((1.6, .06, 1.2), '#8FD0F5', None, (.3, 2.5, 2.1), bev=.03, emit=.5); [box((1.7, .08, .08), '#FFFFFF', None, (.3, 2.46, z)) for z in (1.5, 2.7)]
    cyl(.16, .35, '#E8622C', None, (3.2, 1.6, .18), r2=.22); [box((.1, .05, .7), '#58B86B', None, (3.2+.1*k, 1.6, .65), (0, k*16, 0), bev=.04) for k in (-1, 0, 1)]; light()
CW = ((.1, -6.6, 1.7), (.1, 0, 1.05), 38)
def paper(x, y, z, r, s=(.5, .02, .65), t='계획'): e = empty(None, (x, y, z), r); box(s, '#FFF8E6', e, bev=0); text(t, .15, '#CF2127', e, (0, -.016, .15)); [box((s[0]*.7, .012, .03), '#B9B2A0', e, (0, -.014, .0-.09*i), bev=0) for i in range(3)]; return e
@shot
def s1(D):
    room('#39415F', '#8A6A4C', None, 20); box((2.7, 1.5, .4), '#FFFFFF', None, (0, .6, .35), bev=.1); box((.3, 1.6, 1.2), '#8A5A34', None, (-1.5, .6, .6)); box((1.5, .06, 1.3), '#F7B267', None, (1.6, 2.5, 2.1), bev=.03, emit=.9); light(330, .5, (1, .85, .7), (.75, .75, 1))
    ck = empty(None, (-2.3, -.1, .75)); box((.6, .5, .7), '#8A5A34', None, (-2.3, .1, .35)); cyl(.26, .14, '#CF2127', ck, (0, 0, .28), (90, 0, 0)); cyl(.21, .16, '#FFFFFF', ck, (0, -.01, .28), (90, 0, 0)); box((.03, .02, .15), K_, ck, (0, -.1, .34), bev=0); box((.1, .02, .03), K_, ck, (.04, -.1, .28), bev=0); [ball(.08, '#F2C230', ck, (k*.17, 0, .54)) for k in (-1, 1)]
    bl = box((1.7, 1.45, .36), '#4FA3E0', None, (.35, .6, .72), bev=.15); a = .75
    g = Actor([(0, dict(x=.85, y=.6, z=.72, rx=-90, turn=90)), (a, dict()), (a+.1, dict(hu=18), 'out'), (a+.45, dict(x=.1, z=1.15, rx=0, turn=10, lo=150, ro=150, lb=4, rb=4, sq=1.12), 'out'), (a+.7, dict(z=.56, sq=.82), 'io'), (a+.85, dict(sq=1.03)), (a+1.2, dict(z=.95, sq=1.08), 'out'), (a+1.45, dict(z=.56, sq=.85)), (a+1.6, dict(sq=1, ro=150, rf=20))], [(a+.3, D-.15)])
    return [g, mover(bl, [(0, {}), (a+.1, {}), (a+.6, dict(loc=(2.6, -.6, 1.9), rot=(40, 140, 60)), 'out'), (a+1.0, dict(loc=(3.0, -1.2, .2), rot=(0, 190, 70)), 'io')]), lambda t: setattr(ck, 'rotation_euler', (0, R(14*math.sin(t*70)) if t < a else 0, 0)) or setattr(ck.location, 'z', .75+(.06*abs(math.sin(t*35)) if t < a else 0))], \
        [(0, a, ((-2.2, -2.0, 1.25), (-2.25, 0, 1.0), 45), ((-2.2, -1.7, 1.2), (-2.25, 0, 1.0), 45)), (a, D, ((0, -6.2, 1.5), (0, .3, 1.35), 38), ((0, -5.2, 1.3), (0, .3, 1.6), 38), .1)]
K_ = '#15171B'
@shot
def s2(D):
    living(); b = BotA([(0, dict(x=1.7, y=.6, z=.5, turn=-20, ht=-20)), (.5, dict(sq=1.12, hu=8), 'out'), (.7, dict(sq=1))], scale=1.1)
    g = Actor([(0, dict(x=-5, y=-.3, turn=78, bow=14)), (D*.5, dict(x=.15), 'lin'), (D*.5+.15, dict(x=.5, bow=-16, turn=62, sq=.9), 'out'), (D*.5+.4, dict(bow=10, turn=40, sq=1, lf=95, rf=95, lo=-6, ro=-6), 'back')], [(D*.3, D-.1)], walk=[(0, D*.5)])
    return [b, g], [(0, D*.5, ((-2.2, -6, 1.4), (-2, 0, 1.0), 38), ((.3, -6, 1.5), (.6, 0, 1.05), 38)), (D*.5, D, ((.8, -4.6, 1.5), (.9, 0, 1.15), 38), ((.8, -4.2, 1.5), (.9, 0, 1.15), 38), .06)]
@shot
def s3(D):
    living(); b = BotA([(0, dict(x=1.7, y=.6, z=.5, turn=-8)), (.15, dict(sq=.85)), (.35, dict(sq=1.12), 'out'), (.5, dict(sq=1)), (D*.6, dict(hr=10))], [(.1, D*.7)], scale=1.1); strip = []
    for i in range(16): e = empty(None, (1.7, -.05, .9)); box((.62, .3, .015), '#FFF8E6', e, bev=0); text("할 일", .12, '#CF2127', e, (0, 0, .01), (0, 0, 0)); strip.append(e)
    def roll(t):
        for i, e in enumerate(strip):
            d = max(0, t*6.5-i*.3); e.hide_render = d <= 0
            for c in e.children: c.hide_render = d <= 0
            d0 = .75; 
            if d < d0: u = d/d0; e.location = (1.7, .1-.55*u, .95-.9*u*u); e.rotation_euler = (R(60*u), 0, 0)
            else: e.location = (1.7-.55*(d-d0), -.5-.35*(d-d0), .03+.01*(i % 2)); e.rotation_euler = (0, 0, R(32))
    g = Actor([(0, dict(x=.2, y=-.2, turn=45, lf=90, rf=90, lo=-6, ro=-6)), (.5, dict(hu=-6)), (D, dict(x=-.2, hu=-24, lf=40, rf=40, lo=40, ro=40))])
    return [b, g, roll], [(0, D*.45, ((1.5, -3.4, 1.5), (1.6, 0, 1.25), 40), ((1.5, -3.1, 1.5), (1.6, 0, 1.25), 40)), (D*.45, D, ((.3, -5.2, 2.9), (.5, 0, .7), 38), ((.1, -5.6, 2.9), (.3, 0, .7), 38))]
@shot
def s4(D):
    living(); g = Actor([(0, dict(x=-.1, y=-.3, turn=12, lf=20, rf=20, lb=60, rb=60)), (.25, dict(hu=10, hr=-8, rf=70, ro=-10, rb=70)), (D*.5, dict(hr=6, ht=12)), (D*.5+.15, dict(sq=.9)), (D*.5+.35, dict(sq=1.08, rf=10, ro=70, rb=95, lf=10, lo=70, lb=95, hu=14, hr=-6), 'back'), (D, dict(sq=1))], [(.1, D-.15)])
    return [g], [(0, D*.5, ((.3, -3.3, 1.6), (-.05, 0, 1.45), 40), None), (D*.5, D, ((-.9, -3.0, .9), (-.05, 0, 1.45), 36), ((-.8, -2.8, .9), (-.05, 0, 1.45), 36))]
@shot
def s5(D): burst('#22304F', '#2C3D63'); light(); b = BotA([(0, dict(z=.1)), (.35, {}), (.5, dict(hr=9), 'back')], [(.1, D-.35)], 'flat', 1.5); return [b], [(0, D, ((0, -4.2, 1.8), (0, 0, 1.55), 40), ((0, -2.7, 1.75), (0, 0, 1.65), 40))]
@shot
def s6(D):
    living(); r = random.Random(3); an = []
    g = Actor([(0, dict(x=0, y=-.2, hu=4, lo=70, ro=70, lb=95, rb=95)), (.3, dict(hu=34, lo=12, ro=12, lb=10, rb=10)), (.5, dict(sq=.8, hu=20, lo=120, ro=120)), (.7, dict(sq=.62, hu=-10, lo=100, ro=100), 'io'), (D, dict(sq=.55))], [(.05, .3)], 'flat')
    for i in range(46):
        x, y = r.uniform(-1.3, 1.3), r.uniform(-1.0, .5); h = max(.06, (1.05-.75*abs(x))*r.uniform(.2, 1)); e = paper(x*.6, y*.5, 4.5, (r.uniform(-60, 60), r.uniform(-50, 50), r.uniform(-90, 90))); t0 = .22+i*.012
        an.append(mover(e, [(0, {}), (t0, {}), (t0+.28, dict(loc=(x, y-.25, h), rot=(r.uniform(-80, -40), r.uniform(-40, 40), r.uniform(-90, 90))), 'io')]))
    return [g]+an, [(0, .3, ((0, -3.0, 1.5), (0, 0, 1.5), 40), None), (.3, D, ((0, -5.4, 1.4), (0, 0, .95), 38), ((0, -5.0, 1.4), (0, 0, .85), 38), .16)]
@shot
def s7(D):
    living(); a = D*.36; r = random.Random(4); an = []
    for i in range(14): e = paper(r.uniform(-1, 1.6), r.uniform(-1.2, .2), .03, (-88, 0, r.uniform(-90, 90)))
    g = Actor([(0, dict(x=-.3, y=-.1, turn=10)), (.3, dict(lo=75, ro=75, lb=80, rb=80, hr=10)), (a, dict(lo=10, ro=10, lb=8, rb=8, turn=0)), (a+.45, dict(x=-1.0, y=.1, turn=40)), (D*.6, dict(hu=16, lo=90, ro=90, lb=4, rb=4)), (D*.6+.3, dict(x=-.75, y=.75, z=1.0, rx=-60, turn=90), 'io'), (D*.6+.5, dict(x=-.7, y=.85, z=.62, rx=-90, sq=1), 'bounce'), (D*.6+.75, dict(z=.74), 'out'), (D*.6+.95, dict(z=.64), 'io'), (D-.1, dict(lo=130, ro=130, lb=60, rb=60))], [(.05, a-.1), (a+.1, D-.5)], walk=[(a, a+.45)])
    return [g], [(0, a, ((-.1, -3.4, 1.5), (-.25, 0, 1.4), 40), None), (a, D*.6, ((-.6, -5.6, 1.5), (-.8, 0, 1.0), 38), None), (D*.6+.1, D, ((-1.2, -4.8, 1.3), (-1.3, .6, .85), 38), ((-1.3, -3.9, 1.5), (-1.4, .6, .85), 38), .14)]
@shot
def s8(D):
    dark('#4A4A66', '#3A4468'); night(); sofa(-1.2, .9); g = Actor([(0, dict(x=-.4, y=.85, z=.64, rx=-90, turn=90, lo=130, ro=130, lb=60, rb=60)), (D, {})], mouth='flat'); an = []
    box((1.7, .1, 1.9), '#FFFFFF', None, (1.5, .9, 1.35), bev=.04); box((1.7, .12, .4), '#CF2127', None, (1.5, .88, 2.2), bev=.04); text("1월", .28, '#FFFFFF', None, (1.5, .8, 2.2)); text("4", 1.0, '#222222', None, (1.5, .83, 1.3))
    for i in range(3): e = empty(None, (1.5, .8-.03*(2-i), 2.0)); box((1.6, .015, 1.5), '#FFFFFF', e, (0, 0, -.75), bev=0); text(str(i+1), 1.0, '#222222', e, (0, -.02, -.7)); e.location.y = .78-.03*(2-i); t0 = .1+i*.3; an.append(mover(e, [(0, {}), (t0, {}), (t0+.18, dict(rot=(-100, 0, 0)), 'io'), (t0+.5, dict(loc=(3.5, -1.5, 3.6), rot=(-160, 60, 80)), 'out')]))
    return [g]+an, [(0, D*.6, ((1.3, -4.0, 1.6), (1.4, .8, 1.35), 40), None), (D*.6, D, ((.2, -6.0, 1.6), (.1, .6, 1.1), 38), ((.2, -5.6, 1.6), (.1, .6, 1.1), 38))]
@shot
def s9(D):
    dark('#4A4A66', '#3A4468'); night(); sofa(0, .9); g = Actor([(0, dict(x=.8, y=.85, z=.64, rx=-90, turn=90)), (.25, dict(hu=-42, ht=-20), 'back'), (D-.35, {}), (D-.1, dict(hu=4, ht=0), 'bounce')], [(.1, D-.4)], 'flat'); return [g], [(0, D, ((-1.6, -2.9, 1.7), (-.5, .7, .85), 38), ((-1.5, -2.6, 1.6), (-.55, .7, .85), 38))]
@shot
def s10(D):
    dark('#4A4A66', '#3A4468'); night(); sofa(0, .9); e = phone(-.7, "", "", s=.34, y=.5); e.location = (-.72, .55, 4)
    g = Actor([(0, dict(x=.8, y=.85, z=.64, rx=-90, turn=90)), (.3, {}), (.38, dict(hu=-20, lo=120, ro=120, sq=.95), 'out'), (.7, dict(hu=0, lo=8, ro=8)), (1.0, dict(x=.2, y=.5, z=.42, rx=0, turn=10, lf=70, rf=70, lo=-8, ro=-8, lb=60, rb=60, hu=-16), 'back'), (D, dict(hu=-10, bow=8))], [(1.0, D-.1)], 'flat')
    l = bpy.data.lights.new("p", 'POINT'); l.energy = 0; l.color = (.6, .75, 1); lo = link(bpy.data.objects.new("p", l), None, (.25, -.5, 1.3))
    return [g, mover(e, [(0, dict(rot=(0, 90, 0))), (.3, dict(loc=(-.75, .5, .95)), 'io'), (.5, dict(loc=(-.6, .3, 1.35), rot=(40, 200, 30)), 'out'), (.75, dict(loc=(-.4, .0, .9), rot=(20, 300, 10)), 'io'), (1.0, dict(loc=(.22, -.18, .72), rot=(-60, 360, 190)), 'back')]), lambda t: setattr(l, 'energy', 22 if t > .9 else 0)], \
        [(0, .95, ((-.6, -3.6, 1.3), (-.5, .6, .9), 38), None, .05), (.95, D, ((.9, -3.9, 1.4), (.2, .3, 1.35), 40), ((.6, -3.3, 1.5), (.2, .3, 1.45), 40))]
def eyes(e, br=0): r = []; [r.append(ball(.16, '#FFFFFF', e, (k*.32, -.16, 2.05), emit=.5)) for k in (-1, 1)]; [r.append(ball(.07, '#15171B', e, (k*.3, -.31, 2.03))) for k in (-1, 1)]; [box((.36, .05, .08), '#15171B', e, (k*.33, -.2, 2.3), (0, k*-br, 0), bev=.02) for k in (-1, 1)]; return r
@shot
def s11(D):
    dark('#0E1326', '#0E1326'); light(260, .35, (.7, .8, 1)); e = phone(1.1, "", "하루 만에\n인생\n고치는 법", .24); cr = []
    for i in range(18): c = empty(None, (-4+.48*i, 1.9+.3*(i % 2), 0)); box((.34, .3, .6), ['#3C5AA0', '#5A4A8C', '#3A6C7A'][i % 3], c, (0, 0, .35), bev=.08); ball(.17, SKIN, c, (0, 0, .82)); cr.append(c)
    a = D*.45; g = Actor([(0, dict(x=-1.0, y=-.3, turn=35, hu=8)), (a, dict(hu=14, lo=40, ro=40)), (a+.2, dict(sq=.85)), (a+.45, dict(z=.45, sq=1.1, lo=150, ro=150, turn=5), 'out'), (a+.7, dict(z=0, sq=.88)), (a+.95, dict(z=.3, sq=1.06), 'out'), (a+1.2, dict(z=0, sq=.92)), (D, dict(sq=1))], [(.05, a-.1), (a+.1, D-.15)])
    return [g, lambda t: [setattr(c.location, 'z', -1.2*(1-bk((t-a-.02*i)/.3))+.12*abs(math.sin(t*9+i))) for i, c in enumerate(cr)]], [(0, a, ((-.6, -4.4, 1.3), (0, 0, 1.3), 38), None), (a, D, ((0, -5.4, 1.5), (0, .3, 1.15), 36), ((0, -6.2, 1.6), (0, .3, 1.15), 36), .08)]
@shot
def s12(D):
    dark('#0E1326', '#0E1326'); light(260, .35, (.7, .8, 1)); e = phone(.9, "", "또\n때려치울\n거지?", .25); eyes(e, 14); g = Actor([(0, dict(x=-1.1, y=-.3, turn=40, lo=150, ro=150)), (.3, dict(lo=20, ro=20, hu=8)), (D*.5, dict(bow=-14, x=-1.35)), (D, dict(bow=-20, x=-1.5))], mouth='flat')
    return [g, mover(e, [(0, dict(rot=(0, 0, 0))), (.25, dict(rot=(0, 10, -10), loc=(1.1, .5, 0)), 'out'), (.6, dict(rot=(0, -20, -22), loc=(.35, .2, 0)), 'back'), (D, dict(rot=(0, -24, -24), loc=(.15, .1, 0)))])], [(0, .6, ((0, -5.0, 1.5), (0, 0, 1.3), 38), None), (.6, D, ((-.5, -4.0, 1.2), (-.2, 0, 1.4), 36), ((-.5, -3.5, 1.1), (-.3, 0, 1.45), 36))]
@shot
def s13(D):
    living(); a = D*.28; g = Actor([(0, dict(x=0, y=-.2, hu=4)), (.15, dict(ht=-50), 'back'), (a, {}), (a+.15, dict(ht=55), 'back'), (D*.6, dict(turn=150, bow=12), 'io'), (D*.85, dict(turn=360, bow=0, hu=20, lf=30, rf=30, lo=50, ro=50), 'io')], [(.05, D-.1)], 'flat'); return [g], [(0, a, ((0, -2.7, 1.5), (0, 0, 1.5), 40), None), (a, D, ((1.6, -4.4, 3.3), (0, 0, .95), 36), ((1.0, -4.8, 3.3), (0, 0, .95), 36))]
@shot
def s14(D):
    burst('#1E5BD6', '#3C7BF0'); light(); e = phone(0, "", "너부터\n바꿔.", .36); eyes(e, 8); an = [mover(e, [(0, dict(loc=(0, .5, 3.5))), (.25, dict(loc=(0, .5, 0)), 'io'), (D*.5, {}), (D*.5+.12, dict(rot=(14, 0, 0), loc=(0, -.5, 0)), 'back')])]
    return an, [(0, D*.5, ((0, -5.4, 1.3), (0, 0, 1.3), 38), ((0, -5.0, 1.3), (0, 0, 1.3), 38)), (D*.5, D, ((0, -4.5, 1.1), (0, 0, 1.4), 38), ((0, -4.0, 1.1), (0, 0, 1.4), 38), .14)]
@shot
def s15(D):
    living(); g = Actor([(0, dict(x=0, y=-.2, lf=40, lb=95, lo=-20)), (.2, dict(rf=40, rb=95, ro=-20, hu=-14)), (D*.4, dict(turn=0)), (D*.75, dict(turn=360, lo=55, ro=55, lb=70, rb=70, lf=0, rf=0), 'io'), (D, dict(hr=-12, hu=8), 'back')], [(.05, D-.15)], 'flat'); return [g], [(0, D*.4, ((-.3, -3.1, 1.3), (0, 0, 1.4), 40), None), (D*.4, D, ((0, -5.0, 1.5), (0, 0, 1.15), 38), ((0, -4.4, 1.5), (0, 0, 1.2), 38))]
@shot
def s16(D):
    dark('#2A2F4A', '#1B2038'); light(280, .4); e = empty(None, (.75, 1.3, 1.6)); box((3.0, .1, 1.8), '#15171B', e, bev=.05); box((2.85, .05, 1.65), '#31415E', e, (0, -.05, 0), bev=.02, emit=.4); box((1.3, .05, .3), '#3E6FB0', e, (0, -.1, -.45), bev=.05); m = empty(e, (0, -.14, -.22)); box((.85, .06, .22), '#CF2127', m, (.1, 0, 0), bev=.04); box((.22, .06, .24), SKIN, m, (-.45, 0, 0), bev=.03); box((.14, .06, .32), '#15161A', m, (-.62, 0, 0), bev=.02); text("간신님 거실", .15, '#FFFFFF', e, (-.9, -.1, .65), emit=.5); ball(.05, '#FF3A2A', e, (1.2, -.1, .65), emit=3)
    b = BotA([(0, dict(x=-1.5, turn=14)), (.2, dict(rf=100, sq=1.05), 'back'), (D*.55, {}), (D*.7, dict(turn=0, ht=10, hr=8))], [(.05, D-.2)], 'flat', 1.15)
    return [b, lambda t: setattr(m.location, 'z', -.22+.015*math.sin(t*5)), mover(e, [(0, dict(loc=(.75, 1.3, 4.4))), (.3, dict(loc=(.75, 1.3, 1.6)), 'bounce')])], [(0, D*.55, ((0, -5.4, 1.5), (0, 0, 1.25), 38), None), (D*.55, D, ((-1.1, -3.4, 1.5), (-.9, 0, 1.3), 38), ((-1.1, -3.1, 1.5), (-.9, 0, 1.3), 38))]
@shot
def s17(D):
    living(); sofa(0, .9) if 0 else None; g = Actor([(0, dict(x=-.7, y=.75, z=.64, rx=-90, turn=90, rf=40, rb=60)), (D*.5, dict(hu=-26, ht=-14), 'back'), (D*.5+.2, dict(rf=150, rb=4)), (D*.7, dict(rf=100, rb=100)), (D*.9, dict(rf=150, rb=4))], [(.05, D-.15)]); e = phone(0, "", "", s=.3); e.location = (-1.75, .0, 1.15); e.rotation_euler = (R(-60), 0, R(150)); [cyl(.13, .1, '#22252B', g.m.arms['r'][1], (k*.26, 0, -.36), (0, 90, 0)) for k in (-1, 1)]; cyl(.03, .55, '#8B95A8', g.m.arms['r'][1], (0, 0, -.36), (0, 90, 0))
    return [g, lambda t: setattr(e.location, 'z', 1.15+.03*math.sin(t*7))], [(0, D*.5, ((-1.2, -3.8, 1.6), (-1.4, .6, .95), 38), None), (D*.5, D, ((-2.6, -2.5, 1.5), (-1.5, .7, .95), 36), ((-2.5, -2.3, 1.5), (-1.5, .7, .95), 36))]
@shot
def s18(D): living(); b = BotA([(0, dict(x=1.7, y=.6, z=.5, turn=-4)), (D*.35, dict(ht=18, hr=10)), (D*.65, dict(ht=-18, hr=-10)), (D, dict(ht=0, hr=0, sq=1.04))], [(.05, D-.25)], 'flat', 1.15); return [b], [(0, D, ((1.6, -3.4, 1.4), (1.7, 0, 1.4), 40), ((1.6, -2.7, 1.4), (1.7, 0, 1.45), 40))]
def strap(y=.6): [box((.1, 1.0, .1), '#F2C230', None, (x, y, .98), bev=.02) for x in (-.45, .05, .5)]
@shot
def s19(D):
    burst('#7B4FC9', '#8F66D8'); light(); sofa(.6, .8, '#3E6FB0', 1.15); [box((.1, 1.1, .1), '#F2C230', None, (x, .7, 1.12), bev=.02) for x in (.1, .65, 1.2)]
    g = Actor([(0, dict(x=1.5, y=.7, z=.76, rx=-90, turn=90)), *[(.15*i, dict(lf=70*(i % 2), rf=70*((i+1) % 2), hr=14*(-1)**i, ht=10*(-1)**i)) for i in range(1, int(D/.15)+1)]], (), 'sad', shake=[(0, D)], wide=1.45); b = BotA([(0, dict(x=-2.1, y=-.2, turn=22)), (.25, dict(rf=100), 'back'), (D*.55, dict(rf=20, turn=8)), (D*.7, dict(rf=100, turn=24))], [(.05, D-.2)], scale=1.1)
    return [g, b], [(0, D*.5, ((-.9, -4.2, 1.5), (-1.2, 0, 1.15), 38), None), (D*.5, D, ((0, -5.6, 1.7), (0, .2, 1.0), 38), ((.2, -5.0, 1.7), (.3, .2, 1.0), 38))]
@shot
def s20(D):
    burst('#7B4FC9', '#8F66D8'); light(); sofa(0, .8, '#3E6FB0', 1.15); [box((.1, 1.1, .1), '#F2C230', None, (x, .7, 1.12), bev=.02) for x in (-.5, .05, .6)]
    g = Actor([(0, dict(x=.9, y=.7, z=.76, rx=-90, turn=90)), *[(.13*i, dict(lf=90*(i % 2)+30, rf=90*((i+1) % 2)+30, lo=20, ro=20, hu=-30*(i % 2), ht=-16*(i % 2), hr=12*(-1)**i)) for i in range(1, int(D/.13)+1)]], [(.05, D-.1)], 'sad', shake=[(0, D)], wide=1.45)
    return [g], [(0, D*.5, ((-1.9, -2.9, 1.9), (-.5, .6, 1.0), 36), None, .05), (D*.5, D, ((-.4, -2.4, 2.6), (-.5, .6, .95), 34), ((-.5, -2.0, 2.3), (-.6, .6, .95), 34), .08)]
@shot
def s21(D):
    living(); g = Actor([(0, dict(x=-.7, y=.75, z=.64, rx=-90, turn=90)), (.3, dict(rx=-55, z=.6, lf=80, rf=80), 'out'), (.65, dict(rx=-42, hu=-10)), (.95, dict(rx=-90, z=.64, lf=0, rf=0, hu=0), 'bounce'), (D, dict(lo=100, ro=100))], [(.1, D-.2)], 'sad', shake=[(.3, .65)]); return [g], [(0, D, ((-1.2, -4.0, 1.4), (-1.35, .6, .95), 38), ((-1.3, -3.5, 1.4), (-1.45, .6, .95), 38))]
@shot
def s22(D):
    burst('#F2B81F', '#F7CF55'); light(); b = BotA([(0, dict(z=.0)), (.15, dict(sq=.88)), (.35, dict(sq=1.1, lf=60, rf=60, lo=40, ro=40), 'out'), (D*.5, dict(sq=1, lf=0, lo=100)), (D*.55+.2, dict(ro=100, rf=0, hr=8), 'back')], [(.05, D-.2)], scale=1.25); p1, p2 = empty(None, (-1.9, .2, 0)), empty(None, (1.9, .2, 0))
    sign("계획 차이", .3, 1.6, .62, '#8B95A8', '#FFFFFF', p1, (0, 0, 1.6)); cyl(.05, 1.5, '#8A5A34', p1, (0, .05, .75)); sign("사람 차이", .3, 1.6, .62, '#CF2127', '#FFFFFF', p2, (0, 0, 1.6)); cyl(.05, 1.5, '#8A5A34', p2, (0, .05, .75))
    return [b, mover(p1, [(0, dict(loc=(-1.9, .2, -2.3))), (D*.2, {}), (D*.2+.25, dict(loc=(-1.9, .2, 0)), 'back'), (D*.58, {}), (D*.58+.3, dict(rot=(0, -88, 0)), 'bounce')]), mover(p2, [(0, dict(loc=(1.9, .2, -2.6))), (D*.66, {}), (D*.66+.25, dict(loc=(1.9, .2, 0)), 'back')])], [(0, D*.6, ((0, -5.8, 1.5), (0, 0, 1.15), 38), None), (D*.6, D, ((.5, -4.8, 1.2), (.6, 0, 1.3), 38), ((.6, -4.2, 1.2), (.7, 0, 1.35), 38), .08)]
@shot
def s23(D):
    dark('#4A4A66', '#3A4468'); light(260, .45, amb=(.6, .7, 1)); r = random.Random(7)
    for i in range(90): a = r.uniform(-2.3, 2.3); paper(a, r.uniform(-.7, .7), max(.05, (1.15-.5*abs(a))*r.uniform(.3, 1)), (r.uniform(-95, -35), r.uniform(-40, 40), r.uniform(-90, 90)), t=r.choice(['계획', '진짜 계획', '찐계획', '계획2']))
    g = Actor([(0, dict(y=.1, z=-1.2)), (.35, dict(z=.28, lo=110, ro=110, hu=10), 'back'), (.8, dict(lo=20, ro=20, hu=-14, rf=70, rb=50)), (D*.65, dict(ht=-25)), (D, dict(ht=10, hu=-24, hr=8))], [(.55, D-.2)], 'sad'); return [g], [(0, .7, ((0, -5.6, 2.1), (0, 0, 1.0), 38), None, .06), (.7, D, ((-.5, -3.6, 1.6), (0, 0, 1.4), 38), ((-.4, -3.0, 1.6), (0, 0, 1.5), 38))]
@shot
def s24(D):
    living(); b = BotA([(0, dict(x=3.5, y=-.2, turn=-60)), (.5, dict(x=1.1, turn=-45), 'out'), (.7, dict(rf=0, lf=95, hr=6), 'back'), (D*.6, {}), (D*.7, dict(sq=.92)), (D*.8, dict(sq=1.06, lo=30), 'back')], [(.2, D-.2)], scale=1.1); g = Actor([(0, dict(x=-.5, y=-.2, turn=40, hu=-20)), (.6, dict(hu=6, ht=6)), (D, dict(bow=-5))], mouth='flat')
    return [b, g], [(0, D*.55, ((.3, -5.0, 1.5), (.3, 0, 1.1), 38), None), (D*.55, D, ((-.5, -2.6, 1.6), (1.0, 0, 1.2), 38), ((-.4, -2.4, 1.6), (1.0, 0, 1.2), 38))]
@shot
def s25(D):
    living(); g = Actor([(0, dict(x=-.3, y=-.1, turn=30)), (.2, dict(bow=-8, lf=50, rf=50, lo=10, ro=10, lb=60, rb=60)), (D*.45, dict(x=-.75, turn=30)), (D*.85, dict(x=-1.1, y=.35, z=.08, bow=-14, turn=20), 'io'), (D, dict(z=.1, sq=.94))], [(.05, D-.25)], walk=[(.2, D*.8)]); b = BotA([(0, dict(x=1.1, y=-.2, turn=-45, lf=95)), (D, dict(x=.7))], scale=1.1); return [g, b], [(0, D, ((.1, -4.8, 1.4), (-.1, 0, 1.1), 38), ((-.3, -4.2, 1.4), (-.35, 0, 1.15), 38))]
@shot
def s26(D):
    burst('#22304F', '#2C3D63'); light(); b = BotA([(0, dict(z=.1)), (D*.3, dict(hu=-6), 'back'), (D*.4, dict(hu=0)), (D*.6, dict(lf=90, lo=-14, hr=-8), 'back')], [(.05, .35), (D*.35, D-.35)], 'flat', 1.5); return [b], [(0, D*.35, ((0, -3.8, 1.8), (0, 0, 1.5), 40), None), (D*.35, D, ((0, -3.4, 1.7), (0, 0, 1.5), 40), ((0, -2.5, 1.7), (0, 0, 1.7), 40))]
if __name__ == '__main__':
    assert len(SH) == len(Q.L), (len(SH), len(Q.L)); o = dict(a.split('=') for a in sys.argv[2:]); os.makedirs(sys.argv[1], exist_ok=True)
    only = [int(v) for v in o['only'].split(',')] if 'only' in o else None; render(SH, [Q.dur(a[1]) for a in Q.L], sys.argv[1], int(o.get('w', 768)), int(o.get('h', 432)), int(o.get('spp', 5)), only, int(o.get('step', 1)))
