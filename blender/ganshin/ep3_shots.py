"""3편 컷. 사용: python ep3_shots.py <출력폴더> [w=1280 h=720 spp=12] [only=1,2,5-9] [one=1]"""
from stage import *
from ep3_script import L
YEL = '#F2C230'; PINK = '#F2A7B5'

# ── 3편 세트·소품 ──
def helmet(g, c='#FFC21A'):
    box((.68, .6, .34), c, g.head, (0, .03, .68), bev=.13, rough=.25); box((.5, .26, .07), c, g.head, (0, -.34, .56), bev=.03, rough=.25); box((.12, .62, .1), '#FFFFFF', g.head, (0, .03, .84), bev=.04)
def worker(loc=(0, 0, 0), turn=0, mouth='grin', boss=False, hat=True, s=1):
    g = ganshin(loc, turn, mouth, '#3B5B8C' if boss else '#F28A2E'); g.root.scale = (s,)*3
    for k in (-1, 1): box((.1, .03, .5), '#EAF27A', g.body, (k*.24, -.2, .36), bev=.01, emit=.4)
    if hat: helmet(g, '#FFFFFF' if boss else '#FFC21A')
    return g
def shovel(g, k='r'): e = empty(g.arms[k][1], (0, 0, -.33), (75, 0, 0)); cyl(.03, 1.1, '#8A5A34', e, (0, 0, .2)); box((.28, .05, .34), '#8B95A8', e, (0, 0, .85), bev=.02); return e
def mind(seed=1, hi=1):
    """머릿속: 분홍 주름 벽과 공사장 바닥"""
    box((24, 16, .1), '#D98A93', None, (0, 2, -.05), bev=0); box((24, .1, 10), '#C9707F', None, (0, 5, 4), bev=0); r = random.Random(seed)
    for i in range(46): x, z = -7+.66*(i % 23)+r.uniform(-.2, .2), 1.0+2.3*(i//23)+r.uniform(-.7, .7); o = ball(.62+r.uniform(-.12, .22), PINK if i % 3 else '#F7BCC6', None, (x, 4.6, z*hi)); o.scale = (1, .6, 1.5)
def cone(x, y, s=1): cyl(.17*s, .5*s, '#F2602B', None, (x, y, .27*s), r2=.03*s); cyl(.125*s, .1*s, '#FFFFFF', None, (x, y, .3*s), r2=.1*s); box((.42*s, .42*s, .05), '#F2602B', None, (x, y, .03))
def road(w=5, lanes=8, c='#4A4F5C', line='#FFFFFF', y0=-5, y1=12, x=0, z=.02):
    box((w, y1-y0, .03), c, None, (x, (y0+y1)/2, z), bev=0)
    for i in range(1, lanes):
        for j in range(int((y1-y0)/1.3)): box((.05, .7, .02), YEL if i == lanes//2 else line, None, (x-w/2+w*i/lanes, y0+.5+1.3*j, z+.02), bev=0)
def grass(x0, x1, y0, y1, n, h=.8, seed=1, gap=None, flat=False):
    r = random.Random(seed); C_ = ('#4FA854', '#3F9148', '#6CBF5E')
    for i in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if gap and abs(x-gap[0](y)) < gap[1]: continue
        k = h*r.uniform(.7, 1.3); cyl(.07+.03*k, k, r.choice(C_), None, (x, y, .08 if flat else k/2), (88, 0, r.uniform(-50, 50)) if flat else (r.uniform(-12, 12), r.uniform(-12, 12), 0), seg=5, r2=.005)
def taxi(x=0, y=0, turn=0, s=1, lit=True):
    """검은 런던 택시. 앞이 -X."""
    e = empty(None, (x, y, 0), (0, 0, turn)); e.scale = (s,)*3; K = '#1B1D24'
    box((3.1, 1.4, .62), K, e, (0, 0, .68), bev=.16, rough=.15); box((1.75, 1.3, .8), K, e, (.3, 0, 1.28), bev=.2, rough=.15)
    for a in (-.14, .74): box((.72, 1.34, .46), '#BFE3F5', e, (a, 0, 1.36), bev=.06, rough=.1)
    box((.05, 1.1, .46), '#BFE3F5', e, (-.57, 0, 1.36), bev=.02, rough=.1); box((.62, .3, .2), '#FFB52E', e, (.1, 0, 1.79), bev=.06, emit=1.2 if lit else 0); text("TAXI", .16, '#22252B', e, (.1, -.17, 1.79))
    for a in (-.95, .95):
        for b in (-.66, .66): cyl(.34, .2, '#0B0C0F', e, (a, b, .34), (90, 0, 0)); cyl(.17, .22, '#C9D1DB', e, (a, b, .34), (90, 0, 0))
    for b in (-.45, .45): ball(.13, '#FFF2B0', e, (-1.54, b, .74), emit=1.5)
    return e
def london(rain=False):
    sky = '#8FA3B8' if rain else '#A9D5EE'; box((24, 14, .1), '#6B717D', None, (0, 1, -.05), bev=0); box((24, .1, 12), sky, None, (0, 6, 5), bev=0, emit=.3); box((24, 1.4, .16), '#B9B4A8', None, (0, 2.3, .05), bev=.02)
    for i, (x, h, c) in enumerate(((-5.4, 3, '#A8553A'), (-3.7, 2.6, '#C98A5E'), (-2.1, 3.1, '#8E4A38'), (-.4, 2.5, '#C2A078'), (1.3, 2.9, '#A8553A'), (5.4, 2.9, '#8E4A38'))):
        box((1.6, 1, h), c, None, (x, 4, h/2), bev=.03); [box((.3, .05, .42), '#FFE9A8', None, (x+a, 3.48, b), bev=.01, emit=.3) for a in (-.4, .4) for b in (.9, 1.7, 2.3) if b < h-.3]
    box((.9, .9, 4.2), '#C9A866', None, (3.3, 4.2, 2.1), bev=.03); cyl(.36, .08, '#FFFFFF', None, (3.3, 3.72, 3.5), (90, 0, 0), emit=.5); box((.03, .03, .26), '#222222', None, (3.3, 3.66, 3.6)); box((.2, .03, .03), '#222222', None, (3.38, 3.66, 3.5)); cyl(.64, 1.2, '#55634F', None, (3.3, 4.2, 4.8), (0, 0, 45), seg=4, r2=.02)
    if rain: r = random.Random(4); [cyl(.008, .3, '#DDF1FF', None, (r.uniform(-3.5, 3.5), r.uniform(-1.5, 1.5), r.uniform(.2, 3.6)), (0, 10, 0), seg=5, emit=.5) for _ in range(90)]
def brain(x, y, z, s=1, back=True):
    """옆에서 본 뇌. 앞이 왼쪽, 뒤쪽 해마가 빛남"""
    e = empty(None, (x, y, z)); e.scale = (s,)*3; r = random.Random(6)
    for i in range(44): a = r.uniform(0, 6.28); m = math.sqrt(r.uniform(0, 1)); o = ball(.27, '#F2A7B5' if i % 2 else '#E992A3', e, (1.0*m*math.cos(a), .25-.12*(1-m), .68*m*math.sin(a)+.05)); o.scale = (1.3, .5, .8)
    box((.3, .2, .6), '#E992A3', e, (.3, .3, -.75), (0, -14, 0), bev=.1); ball(.34, '#D97F91', e, (.72, .25, -.55)).scale = (1.2, .5, .8)
    if back:
        for i in range(9): t = i/8; c = '#FFD21A' if i > 5 else '#B65A74'; ball(.1+(.05 if i > 5 else 0), c, e, (-.42+.95*t, -.12, -.12+.2*math.sin(t*3.1)), emit=1.6 if i > 5 else 0)
    return e
def seahorse(x, y, z, s=1, rot=0):
    e = empty(None, (x, y, z), (0, rot, 0)); e.scale = (s,)*3; c = '#F2903D'
    for i in range(15):
        t = i/14; px = .16*math.sin(t*3.4)+(.0 if t < .7 else -.9*(t-.7)); pz = .45-1.15*t+(0 if t < .8 else .5*(t-.8)); ball(.17*(1-abs(t-.35))*(1 if t < .5 else 1.25-.9*t)+.02, c if i % 2 else '#FFB36B', e, (px, 0, pz))
    ball(.17, c, e, (0, 0, .6)); cyl(.06, .3, c, e, (-.22, 0, .56), (0, 80, 0), r2=.045); ball(.045, '#17181C', e, (-.06, -.15, .65)); [cyl(.05, .16, '#FFD21A', e, (-.06+.08*i, 0, .8-.03*i), (0, 20*i, 0), r2=.005, seg=6) for i in range(3)]; box((.2, .03, .24), '#FFD21A', e, (.3, 0, .12), (0, 20, 0), bev=.01); return e
def bath(c='#CFEAF0', z=True):
    room(c, '#9CCAD6', '#4FA3E0', 20); [box((20, .02, .02), '#FFFFFF', None, (0, 2.53, 1.1+.45*i), bev=0) for i in range(8)]
    box((1.5, .06, 1.5), '#E9F8FF', None, (1.6, 2.4, 2.1), bev=.03, rough=.05); box((1.5, .7, .25), '#FFFFFF', None, (1.6, 1.9, .9), bev=.1); cyl(.14, .8, '#FFFFFF', None, (1.6, 1.9, .4)); cyl(.04, .3, '#B9C2CE', None, (1.6, 2.1, 1.15))
def brushing(g, p, foam=5):
    g.arm('r', 95, -24, 78+14*p); e = brush(g.head, (.22+.07*p, -.34, .12), (0, 90, 0), .6)
    for i in range(foam): ball(.05+.02*(i % 3), '#FFFFFF', g.head, (-.12+.07*i, -.3, .08-.03*(i % 2)))
def steps(x, y0, y1, n, c='#3A2530', lr=.13, s=1):
    for i in range(n):
        t = i/max(1, n-1); dx, dy = x(t+.01)-x(t-.01), (y1-y0)*.02; l = math.hypot(dx, dy); k = lr if i % 2 else -lr
        o = ball(.1*s, c, None, (x(t)+k*dy/l, y0+(y1-y0)*t-k*dx/l, .045)); o.scale = (.75, 1.4, .15); o.rotation_euler.z = -math.atan2(dx, dy)
def calendar(x, z, w, h, t='1월', miss=(), n=21, y=1.5, mark=True):
    box((w, .08, h), '#FFFFFF', None, (x, y, z), bev=.03); box((w, .1, h*.18), '#CF2127', None, (x, y-.02, z+h*.41), bev=.03); text(t, h*.12, '#FFFFFF', None, (x, y-.09, z+h*.41)); cw = w*.9/7
    for i in range(n):
        a, b = x-w*.45+cw*(i % 7+.5), z+h*.2-h*.235*(i//7)
        if i in miss: text("?", h*.15, '#CF2127', None, (a, y-.08, b)); continue
        box((cw*.82, .03, h*.19), '#E6F4E8', None, (a, y-.05, b), bev=.01)
        if mark: box((.05, .03, h*.07), '#3FA45A', None, (a-.05, y-.08, b-.01), (0, -45, 0), bev=.01); box((.05, .03, h*.14), '#3FA45A', None, (a+.03, y-.08, b+.015), (0, 35, 0), bev=.01)
def tent():
    box((20, 10, .1), '#E8C07A', None, (0, 0, -.05), bev=0)
    for i in range(20): box((.7, .1, 9), '#CF2127' if i % 2 else '#FFF3DC', None, (-6.65+.7*i, 3, 4), bev=0)
    cyl(1.9, .25, '#1E5BD6', None, (0, .2, .1)); [ball(.07, '#FFE27A', None, (1.9*math.cos(a*.3), .2+1.9*math.sin(a*.3), .22), emit=3) for a in range(21)]
def sunset():
    box((24, 14, .1), '#7A4A5E', None, (0, 1, -.05), bev=0)
    for i, c in enumerate(('#FFD27A', '#FFB06A', '#F5896A', '#D76A7E', '#9A5A92')): box((26, .1, 1.3), c, None, (0, 6, .6+1.25*i), bev=0, emit=.45)
    cyl(1.1, .05, '#FFF0B0', None, (.6, 5.8, 1.1), (90, 0, 0), emit=1.5)
def bubbles(seed=2, n=18):
    r = random.Random(seed); [ball(r.uniform(.03, .09), '#DDF6FF', None, (r.uniform(-2.4, 2.4), r.uniform(-.5, 1.2), r.uniform(.4, 2.9)), rough=.05) for _ in range(n)]

# ── 1 소파가 안 떨어져요 ──
@shot
def _(p):
    room(w=20); g = ganshin((0, -.1, .05*p), 28, M(p, 'flat')); g.bow(10).arm('l', 15, 45, 20).arm('r', 15, 45+20*p, 20); e = empty(g.body, (0, .28, .1), (90, 0, 180)); c = '#3E6FB0'
    box((1.9, .9, .42), c, e, (0, .0, -.25), (0, 0, 0), bev=.1); box((1.9, .3, .9), c, e, (0, .48, .1), bev=.1); [box((.25, .95, .62), c, e, (k*.95, 0, -.1), bev=.1) for k in (-1, 1)]
    for k in (-1, 1): box((.5, .05, .06), '#CF2127', None, (k*1.9, .2, 1.9), (0, k*30, 0))
    day(); W(0, 5.4, 1.15)
@shot
def _(p):
    room('#DDEBDD', '#C79A68', '#3C7A9E', 20); Bot((1.25, 0, 0), -22, 'flat', 1.3); g = ganshin((-.6, -.1, -.3), 38, M(p, 'sad')); g.arm('l', 85, -6, 0).arm('r', 85+8*p, -6, 0); e = empty(g.body, (0, .3, .15), (14, 0, 0)); c = '#3E6FB0'
    box((1.7, .3, 1.5), c, e, (0, .1, 0), bev=.1); box((1.7, .55, .35), c, e, (0, .2, -.7), bev=.1); [box((.25, .5, 1.2), c, e, (k*.85, -.05, -.1), bev=.1) for k in (-1, 1)]
    day(); W(.1, 5.4, 1.05)
@shot
def _(p):
    burst('#22304F', '#2C3D63'); Bot((-1.35, 0, 0), 16, 'happy', 1.35).arm('r', 88+10*p, 14); box((2.1, .06, 1.7), '#E3B23C', None, (.95, 0, 1.45), (0, 4, 0), bev=.03); box((1.9, .05, 1.5), '#FFF8E6', None, (.95, -.04, 1.45), (0, 4, 0), bev=.01)
    for t, s, z, c in (("개 근 상", .3, 1.9, '#CF2127'), ("소파 눕기 부문", .19, 1.52, '#222222'), ("10년 연속", .25, 1.15, '#1E5BD6')): text(t, s, c, None, (.95+(z-1.45)*.07, -.09, z), (90, 4, 0))
    confetti(26, 21, p); day(); W(0, 5.6, 1.2)
@shot
def _(p): burst('#1FA38A', '#2DBBA0'); ganshin((0, 0, 0), 0, M(p, 'flat')).arm('r', 70, 10, 110).arm('l', 15, 70, 90).nod(4, 0, 10*p-4); day(); C(0, 3.3, 1.45)
@shot
def _(p):
    room('#3A2A4E', '#5A3F35', None, 20); box((4.3, .8, .5), '#744C31', None, (.45, .6, .25), bev=.04)
    for i, (t, c) in enumerate((("눕기", '#E3B23C'), ("미루기", '#E3B23C'), ("배달 앱", '#E3B23C'))):
        x = -.95+1.4*i; cyl(.28, .18, '#22252B', None, (x, .55, .6)); cyl(.06, .35, c, None, (x, .55, .85), rough=.15); cyl(.13, .55, c, None, (x, .55, 1.25), r2=.36, rough=.15); [cyl(.03, .4, c, None, (x+k*.38, .55, 1.3), (0, k*18, 0), rough=.15) for k in (-1, 1)]; sign(t, .2, 1.15, .32, '#FFF8E6', '#CF2127', None, (x, .12, .28)); ball(.07, '#FFFFFF', None, (x+.15, .25, 1.45+.05*p), emit=3)
    Bot((-2.2, 0, 0), 20, 'happy', 1.15).arm('r', 90+20*p, 10); light(230, .4); spot(.5, 420); W(-.1, 6, 1.15)
@shot
def _(p):
    room(w=20); sofa(1.1, .4, '#3E6FB0', 1.15); g = ganshin((-.35, 0, .55), 0, 'open'); g.root.rotation_euler = (0, R(62), R(-10)); g.arm('l', 0, 155, 0).arm('r', 20, 40, 20); brush(g.arms['l'][1], (0, -.05, -.4), (180, 0, 0), .8)
    for i in range(5): box((.7+.2*(i % 2), .03, .04), '#FFFFFF', None, (-1.9+.3*(i % 3)+.2*p, -.2, .45+.4*i), emit=.6)
    day(); W(.1, 6.2, 1.3)
# ── 2 제목만 읽은 글 ──
@shot
def _(p):
    dark('#151A30', '#0E1224'); box((3.6, 1.6, 1.2), '#2F4A7A', None, (0, .6, .35), bev=.5); g = ganshin((0, .1, -.35), 0, M(p, 'flat')); g.arm('l', 60, -14, 50).arm('r', 60, -14, 50); g.nod(-10)
    o = box((1.7, .5, .55), '#3B5B94', None, (0, .05, .42), bev=.22); box((.36, .05, .5), '#15171B', None, (0, -.5, .72), (40, 0, 0), bev=.03); l = bpy.data.lights.new("p", 'POINT'); l.energy = 12+4*p; l.color = (.6, .8, 1); link(bpy.data.objects.new("p", l), None, (0, -.75, 1.0)); light(60, .18, amb=(.4, .5, 1)); camera((.9, -3.1, 1.5), (0, 0, 1.1), 38)
@shot
def _(p):
    dark('#0E1326', '#0E1326'); phone(.75, "", "반복이 조용히\n네가\n누가 될지\n정한다", .22, .5, 0, '#7B4FC9', 0, 1.12); g = ganshin((-1.35, -.3, 0), 205, 'flat'); g.nod(12).arm('r', 20, 40+12*p, 90); light(260, .35, (.8, .75, 1)); W(-.1, 5.6, 1.35)
@shot
def _(p):
    box((20, 10, .1), '#2E4A3E', None, (0, 0, -.05), bev=0); box((20, .1, 9), '#1C2547', None, (0, 4, 4), bev=0); e = empty(None, (-.5, .8, 0), (0, 5-10*p, 0)); box((2.2, 1.3, 1.5), '#F1E8D6', e, (0, 0, .75), bev=.04); [box((1.75, 1.6, .12), '#CF4A3A', e, (k*.68, 0, 1.85), (0, k*40, 0), bev=.03) for k in (-1, 1)]; box((.5, .05, .5), '#FFD45A', e, (-.5, -.67, .9), bev=.02, emit=1.5); box((.45, .05, .85), '#8A5A34', e, (.5, -.67, .43), bev=.02)
    for i in range(4): text("드르렁", .25+.09*i, '#FFE27A', None, (.9+.5*i, 0-.1*i, 1.0+.52*i+.06*p), (90, -12, 0), emit=.8)
    ball(.35, '#FFF2C0', None, (-2.8, 3.5, 3), emit=1.5); [box((.05, .05, .5), '#FFFFFF', None, (-.5+k*1.6, .2, .5), (0, k*20, 0), emit=.5) for k in (-1, 1)]; night(); W(.3, 6.4, 1.4)
@shot
def _(p):
    burst('#C98A2E', '#DDA044'); g = ganshin((0, 0, 0), 0, M(p)); g.arm('l', 15, 50, 90).arm('r', 88, 4, 0); cyl(.08, .4, '#22252B', g.arms['r'][1], (0, -.05, -.45)); cyl(.1, .1, '#FFF2B0', g.arms['r'][1], (0, -.05, -.7), r2=.16, emit=1.2); cyl(.07, .12, '#FFF2B0', g.head, (0, -.32, .6), (90, 0, 0), emit=4); cyl(.11, .1, '#22252B', g.head, (0, -.29, .6), (90, 0, 0))
    for i in range(5): cyl(.33+.01*i, .05, '#E6D3A0', g.body, (.08, 0, .55-.1*i), (0, 32, 0))
    day(); camera((.5, -4, .7), (0, 0, 1.3), 38)
# ── 3 머릿속 공사장 ──
@shot
def _(p):
    box((20, 12, .1), '#8FC7E8', None, (0, 0, -.05), bev=0); box((20, .1, 9), '#BFE3F5', None, (0, 4, 4), bev=0, emit=.25); e = empty(None, (.35, .9, -.2)); e.scale = (1, 1, .9)
    box((2.1, 1.7, 2.0), SKIN, e, (0, 0, 1.1), bev=.2); box((2.2, .2, .5), '#0B0C0F', e, (0, -.85, 1.35), bev=.08, rough=.1); box((.6, .1, .1), '#7A2A22', e, (0, -.86, .55), bev=.03); [box((.55, .1, .12), '#17181C', e, (k*.35, -.87, .78), (0, k*12, 0), bev=.03) for k in (-1, 1)]
    h = empty(e, (1.1, 0, 2.2), (0, 42+8*p, 0)); box((2.5, 2.0, .3), '#15161A', h, (-1.1, 0, .1), bev=.1); box((1.7, 1.4, .7), '#15161A', h, (-1.1, 0, .5), bev=.1); [box((.7, .1, .35), '#15161A', h, (-1.1+k*1.5, .1, .15), bev=.05) for k in (-1, 1)]
    box((1.8, 1.4, .1), '#FF9DB5', e, (0, 0, 2.1), bev=.03, emit=1.2); [cyl(.04, 2.9, '#E3B23C', None, (-1.35+k*.18, -.1, 1.15), (0, 18, 0)) for k in (-1, 1)]; [cyl(.03, .4, '#E3B23C', None, (-1.72+.085*i, -.1, .15+.27*i), (0, 90, 0)) for i in range(9)]
    g = ganshin((-1.25, -.4, .95+.12*p), 150, 'grin'); g.root.scale = (.5,)*3; g.arm('l', 130, 0, 20).arm('r', 130, 0, 20); light(480, .7); W(.1, 7.6, 1.75)
@shot
def _(p):
    mind(2); [cone(x, y) for x, y in ((-2.2, -.4), (2.3, -.3), (1.6, 1.2))]; box((1.5, .9, .7), YEL, None, (2.0, 2.0, .6), bev=.08); box((.7, .8, .8), YEL, None, (1.6, 2.0, 1.3), bev=.08); box((.2, .2, 1.8), YEL, None, (2.9, 1.9, 1.5), (0, 35, 0)); cyl(.3, 1, '#22252B', None, (2.0, 2, .3), (90, 0, 0)); g = worker((0, -.1, 0), 0, 'open', True); g.arm('l', 20, 120+15*p, 20).arm('r', 20, 120+15*p, 20); day(); W(.1, 5.8, 1.3)
@shot
def _(p):
    mind(3); ganshin((-1.9, -.5, 0), 62, M(p, 'flat')).arm('l', 15, 20, 20).arm('r', 15, 20, 110)
    for i, (x, y) in enumerate(((-.4, .7), (.9, -.1), (2.0, .9))): g = worker((x, y, 0), (-40, 25, -20)[i], 'grin'); q = (i+p) % 2; g.bow(18+12*q).arm('r', 60+20*q, -14, 20).arm('l', 60+20*q, -14, 20); shovel(g); o = ball(.45, '#B65A74', None, (x+.4, y-.5, 0)); o.scale = (1, 1, .6)
    cone(2.9, -.5); day(); W(.1, 6, 1.1)
@shot
def _(p):
    mind(4); road(5.2, 8, y1=4.2); sofa(0, 3.2, '#3E6FB0', 1.9); sign("소파  직진", .34, 2.3, .6, '#1F8A4C', '#FFFFFF', None, (0, 2.0, 3.1)); [cyl(.05, 3, '#8B95A8', None, (k*2.75, 2.0, 1.5)) for k in (-1, 1)]; cyl(.05, 5.5, '#8B95A8', None, (0, 2.05, 2.75), (0, 90, 0))
    g = worker((-1.9, -.9, 0), 18, M(p), True); g.arm('r', 60, 60+10*p, 0); [cone(x, -1.1, .8) for x in (2.3, 1.5)]; light(520, .6); camera((.4, -6.6, 2.3), (0, 0, 1.45), 36)
@shot
def _(p):
    mind(5); road(7, 4, y0=-4, y1=4.4); cyl(.62, 1.5, '#8B95A8', None, (.1, .2, .62), (0, 90, 0), rough=.25); box((1.5, 1.5, .5), YEL, None, (.1, 1.2, .9), bev=.08); box((1.3, .1, 1), YEL, None, (.1, 1.9, 1.5), bev=.03); g = worker((.1, 1.25, .75), 0, 'open', True); g.arm('l', 60, 0, 30).arm('r', 60, 20+30*p, 30); cyl(.25, .04, '#22252B', None, (.1, .75, 1.55), (60, 0, 0))
    post(-1.75, "소파 휴게소", '#1F8A4C', '#FFFFFF', 1.9, .26, 1.7, .5, 0, .4); post(2.2, "하루 12번", '#FFFFFF', '#CF2127', 1.6, .26, 1.5, .5, 0, .4); day(); W(0, 6.2, 1.25)
@shot
def _(p): mind(6); g = ganshin((0, 0, 0), 30-60*p, M(p, 'flat')); g.arm('l', 110, -20, 70).arm('r', 15, 45, 90).nod(0, 20-40*p); [cone(x, 1) for x in (-1.5, 1.5)]; day(); C(0, 3.9, 1.35)
def toothsign(x, y, s=.5): e = empty(None, (x, y, 0), (0, -8, 0)); e.scale = (s,)*3; cyl(.05, 1.3, '#8A5A34', e, (0, .05, .6)); sign("칫솔", .3, .95, .5, '#FFFFFF', '#1E8FC6', e, (0, 0, 1.35))
@shot
def _(p):
    mind(7); grass(-4, 4, -.6, 3.6, 420, 1.7, 7); toothsign(.9, -.85, .62); g = worker((-1.5, -1.3, 0), 40, 'open', True); g.arm('r', 84, 18+5*p, 0); day(); W(0, 6, 1.15)
@shot
def _(p): mind(8); grass(-4, 4, .1, 3, 330, 1.9, 8); g = ganshin((0, -.05, 0), 0, M(p, 'sad')); g.arm('l', 20, 130+10*p, 20).arm('r', 20, 100, 60); grass(-4, 4, -1.3, -.35, 190, 1.25, 9); day(); camera((-.5, -4.6, 2.2), (0, 0, 1.3), 38)
@shot
def _(p):
    mind(9); table(-.3, '#9A6A44'); g = worker((0, .5, .1), 0, M(p), True); g.arm('r', 60, 20, 60).arm('l', 80, 30, 50); r = random.Random(3)
    for k, (x, n, t, c) in enumerate(((-.85, 15, "소파", '#CF2127'), (.9, 1, "칫솔", '#1E8FC6'))):
        for i in range(n): box((.7, .5, .05), '#FFF8E6' if i % 2 else '#F2E3BE', None, (x+r.uniform(-.05, .05), -.35, .87+.055*i), (0, 0, r.uniform(-8, 8)), bev=0)
        sign(t, .22, .75, .36, c, '#FFFFFF', None, (x, -.82, .62))
    box((.4, .02, .5), '#FFFFFF', g.arms['l'][1], (0, -.1, -.5), (70, 0, 0)); day(); W(0, 5.2, 1.25)
@shot
def _(p): mind(10); ganshin((-.72, 0, 0), 58, 'open').bow(8).arm('r', 88+8*p, 0, 0).arm('l', 15, 40, 80); worker((.85, 0, 0), -52, 'flat', True).arm('l', 15, 45, 100).arm('r', 15, 45, 100); cone(2.1, .8); day(); W(.05, 4.7, 1.25)
@shot
def _(p):
    box((24, 16, .1), '#D98A93', None, (0, 2, -.05), bev=0); sofa(1.9, 2.3, '#3E6FB0', 1.3); r = random.Random(7)
    for k in range(5): steps(lambda t, k=k: -2.7+1.15*k*(1-t)*1.15+(4.3-.1*k)*t, -1.35-.1*k, 1.35, 12, '#7A3548', .11, .95)
    g = ganshin((-.5, 1.1, 0), -20, 'sad'); g.nod(-26).arm('l', 20, 60, 90).arm('r', 20, 60, 90); w = worker((-1.9, 1.3, 0), 40, 'open', True); w.arm('r', 60, 10+8*p, 0); day(); camera((.2, -5.2, 4.7), (0, .4, .75), 36)
# ── 4 런던 택시 ──
@shot
def _(p):
    room('#E7DDF0', '#C79A68', '#7B4FC9', 20); Bot((1.3, .1, 0), -20, 'flat', 1.25); g = ganshin((-.6, 0, 0), 10, M(p, 'flat')); g.arm('l', 0, 155, 20).arm('r', 0, 155, 20); cyl(.44, .07, YEL, g.head, (0, .03, .76), r2=.44); [box((.02, .02, .06), '#222222', g.head, (.44*math.sin(a*.3), .03-.445*math.cos(a*.3), .77), (0, 0, 0), bev=0) for a in range(-4, 5)]; box((.1, .03, .7), YEL, g.head, (.4, -.3, .5), (0, 8+8*p, 0), bev=.01); day(); W(0, 5.4, 1.35)
@shot
def _(p): london(); taxi(.5, .3, 14); Bot((-2.0, -.6, 0), 24, 'happy', 1.15).arm('r', 90+15*p, 10); sign("외울 길 25,000개", .3, 2.9, .55, '#FFFFFF', '#CF2127', None, (-.9, 2, 2.75)); light(560, .75); W(-.1, 6.6, 1.45)
@shot
def _(p):
    room('#E6EFE0', '#C7B08A', '#5FA36A', 20); box((1.3, .9, 2.4), '#DCE3EA', None, (.8, .8, 1.2), bev=.08); box((1.1, .1, 2.15), '#FFF6D8', None, (.8, .33, 1.2), bev=.02, emit=.9); [box((1.05, .25, .04), '#B9D9E8', None, (.8, .25, z)) for z in (.65, 1.2, 1.75)]; box((.1, .9, 2.3), '#DCE3EA', None, (1.48, -.05, 1.2), (0, 0, 12), bev=.04)
    ball(.1, '#CF2127', None, (.6, .15, 1.34)); box((.22, .2, .3), '#58B86B', None, (1.0, .15, 1.38)); text("?", .6, '#CF2127', None, (-.55, -.2, 2.6+.05*p), emit=.5, ext=.05); g = ganshin((-.55, -.2, 0), 52, M(p, 'flat')); g.arm('r', 10, 20, 20).arm('l', 50, 20, 120); day(); W(.2, 6.0, 1.55)
@shot
def _(p):
    room('#B9C8B4', '#6B4A33', '#3A5A44', 20); table(-.35, '#6B4327'); g = ganshin((0, .5, .15), 0, M(p, 'flat'), '#3A3F4C'); g.arm('r', 100, 26, 40+25*p).arm('l', 50, 0, 40); r = random.Random(2)
    for x, n in ((-.95, 9), (.95, 13)):
        for i in range(n): cyl(.06, .9, '#FFF3D0' if i % 2 else '#DCEBFA', None, (x+.14*(i % 4-1.5), -.35, .9+.11*(i//4)), (90, 0, 0)); cyl(.03, .92, '#8A5A34', None, (x+.14*(i % 4-1.5), -.35, .9+.11*(i//4)), (90, 0, 0))
    box((3.4, .05, 1.3), '#FFF3D0', None, (0, 2.5, 2.9), bev=.01); [cyl(.02, r.uniform(.6, 2), r.choice(['#CF2127', '#1E5BD6', '#58B86B', '#8B95A8']), None, (r.uniform(-1, 1), 2.46, 2.9+r.uniform(-.35, .35)), (0, r.uniform(30, 130), 0)) for _ in range(34)]; sign("시험관", .17, .7, .25, '#FFFFFF', '#222222', None, (0, -.82, .93)); day(); W(0, 5.6, 1.5)
@shot
def _(p):
    dark('#15233A', '#1B2D4A'); brain(.7, .6, 1.65, 1.45); cyl(.5, .25, '#22252B', None, (.95, .8, .12)); cyl(.04, .5, '#B9C2CE', None, (1.1, .9, .4)); Bot((-2.0, 0, 0), 18, 'happy', 1.1).arm('r', 95+15*p, 10); text("앞", .3, '#FFFFFF', None, (-.7, -.1, 2.35), emit=.5); text("뒤", .34, '#FFD21A', None, (2.35, -.1, 2.3), emit=.8); light(300, .4); W(.1, 6.0, 1.3)
@shot
def _(p):
    dark('#123B52', '#0F5573'); box((1.9, 1, 1.7), '#4FB8D8', None, (.85, .9, 1.45), bev=.05, emit=.35); box((2.1, 1.3, .5), '#22304F', None, (.85, .6, .3), bev=.05); [cyl(.03, 1.7, '#DDF6FF', None, (.85+k*.97, .3, 1.45)) for k in (-1, 1)]; seahorse(.9, .25, 1.5+.06*p, .95, 4-8*p); [ball(.05, '#FFFFFF', None, (.3+.1*(i % 2), .3, 1.2+.25*i)) for i in range(4)]
    grass(.1, 1.6, .28, .4, 12, .4, 3) if 0 else None; g = ganshin((-.95, -.2, 0), 48, 'open'); g.bow(10).arm('l', 20, 60, 60).arm('r', 20, 60, 60); light(330, .45); W(.1, 5.2, 1.25)
@shot
def _(p):
    dark('#3A3126', '#51442F'); g = ganshin((0, 0, 0), -8, 'open', '#9A7B4F'); box((.74, .66, .3), '#B08A56', g.head, (0, .03, .7), bev=.14); box((.5, .3, .07), '#8E6C40', g.head, (0, -.36, .6), bev=.03); e = empty(None, (.5, -.75, 1.5+.03*p), (0, 20, 0)); cyl(.03, .5, '#6B4327', e, (0, 0, -.55)); [cyl(.3, .06, '#E3B23C', e, (0, 0, 0), (90, 0, 0), r2=.3), cyl(.25, .07, '#CFEFFF', e, (0, -.01, 0), (90, 0, 0), rough=.05), ball(.15, '#FFFFFF', e, (0, -.02, 0)), ball(.08, '#17181C', e, (0, -.13, 0))]
    g.arm('r', 72, 2, 40).arm('l', 88, 16+6*p, 0); light(260, .35, (1, .9, .75)); spot(0, 350); camera((-.5, -3.9, 1.3), (.05, 0, 1.35), 40)
@shot
def _(p):
    london(); taxi(-1.9, .2, 0, .85)
    for i in range(4): g = ganshin((.1+.8*i, .1+.15*i, .1*((i+p) % 2)), -62, 'open' if (i+p) % 2 else 'flat', ('#1E5BD6', '#CF2127', '#58B86B', '#7B4FC9')[i]); g.root.scale = (.78,)*3; g.bow(8).arm('l', 50 if (i+p) % 2 else -30, 6, 50).arm('r', -30 if (i+p) % 2 else 50, 6, 50); sign(str(i+1) if i < 3 else "79", .2, .36, .3, '#FFFFFF', '#222222', g.body, (0, -.27, .3))
    light(560, .75); W(.1, 6.6, 1.3)
S.append(None)  # 모션그래픽: 훈련생 79명
@shot
def _(p):
    london(True); g = ganshin((0, -.3, 0), 8, M(p, 'sad')); g.nod(-14).arm('r', 70, -10, 30).arm('l', 10, 10, 10); box((.75, .03, .95), '#FFFFFF', None, (.5, -.95, 1.15), (0, 8, 0), bev=0); text("불합격", .2, '#CF2127', None, (.5, -.98, 1.25), (90, 8, 0)); text("뇌: 그대로", .12, '#222222', None, (.48, -.98, .95), (90, 8, 0)); [box((.05, .04, .22), '#8FE3FF', g.head, (k*.14, -.27, .1-.04*p), bev=.02, emit=.5) for k in (-1, 1)]; light(300, .6, amb=(.7, .8, 1)); W(.1, 5.2, 1.3)
def brainbox(x, y, z, t="새 뇌", rot=0): e = empty(None, (x, y, z), (0, rot, 0)); box((1.0, .7, .75), '#C99A5E', e, bev=.03); sign(t, .24, .8, .36, '#FFFFFF', '#CF2127', e, (0, -.37, 0)); [ball(.2, PINK if i % 2 else '#E992A3', e, (-.3+.2*i, -.05+.1*(i % 2), .42)) for i in range(4)]; return e
@shot
def _(p): burst('#F2B81F', '#F7CF55'); g = ganshin((0, 0, .12*p), 0, 'open'); g.arm('l', 62, 4, 40).arm('r', 62, 4, 40); brainbox(0, -.68, 1.02+.12*p, rot=5-10*p); confetti(36, 5, p); day(); W(0, 4.9, 1.3)
@shot
def _(p): burst('#3A4468', '#444F78'); Bot((0, 0, .1), 8, 'flat', 1.5); day(); camera((.9, -3.1, 1.5), (0, 0, 1.6), 42)
@shot
def _(p): dark('#4A4A66', '#3A4468'); g = ganshin((0, 0, 0), 0, M(p, 'sad')); g.nod(-4).arm('l', 62, 4, 40).arm('r', 62, 4, 40); brainbox(0, -.68, .95); light(200, .35, amb=(.55, .65, 1)); camera((0, -4.1, 1.9), (0, -.2, 1.25), 40)
# ── 5 저글링 ──
@shot
def _(p):
    tent(); g = ganshin((0, .2, .22), 0, 'open', '#7B4FC9'); g.arm('l', 60, 26, 50+20*p).arm('r', 60, 26, 70-20*p)
    for i, c in enumerate(('#CF2127', YEL, '#1E5BD6')): a = R(30+60*i+25*p); ball(.17, c, None, (-.85*math.cos(a), -.2, 1.55+1.25*math.sin(a)), rough=.2)
    Bot((-2.3, 0, 0), 22, 'happy', .95).arm('r', 90, 10); light(300, .45); spot(0, 350); W(-.1, 6.2, 1.45)
@shot
def _(p):
    tent(); g = ganshin((0, .1, .22), 0, 'open'); g.bow(14).nod(-10).arm('l', 30, 110, 20).arm('r', 30, 110, 20)
    for t, x, y, z, c in (("빨래", .62, -.3, 2.5-.15*p, '#1E5BD6'), ("답장", -1.3, -.6, .95-.3*p, '#CF2127'), ("설거지", 1.35, -.6, 1.25-.3*p, '#3FA45A')): ball(.34, c, None, (x, y, z)); text(t, .2, '#FFFFFF', None, (x, y-.38, z), emit=.5)
    [box((.04, .04, .35), '#FFFFFF', None, (x, -.4, z), emit=.5) for x, z in ((-1.3, 1.6), (1.35, 1.9), (-1.1, 1.5), (1.15, 1.8))]; day(); camera((0, -6, 1.7), (0, 0, 1.45), 38)
S.append(None)  # 모션그래픽: 저글링 전·후·멈춘 뒤
@shot
def _(p):
    mind(12); box((3.4, .12, 2.5), '#F7D9C4', None, (.5, 1.2, 1.25), bev=.03); box((1.0, .1, 1.9), '#8A5A34', None, (1.2, 1.1, .95), bev=.02); sign("방 뺌", .28, .85, .42, '#FFFFFF', '#CF2127', None, (1.2, .98, 1.35), (0, -8, 0)); sign("저글링 방", .22, 1.3, .36, '#22304F', '#FFFFFF', None, (.2, .98, 2.2))
    for i, c in enumerate(('#CF2127', YEL, '#1E5BD6')):
        x = .1+.72*i; ball(.24, c, None, (x, -.5-.15*i+.0, .3+.08*((i+p) % 2))); [ball(.035, '#17181C', None, (x+k*.08, -.73-.15*i, .36+.08*((i+p) % 2))) for k in (-1, 1)]; cyl(.02, .5, '#8A5A34', None, (x+.2, -.5-.15*i, .68), (0, 40, 0)); ball(.13, '#58B86B', None, (x+.37, -.5-.15*i, .86))
    g = ganshin((-1.35, -.2, 0), 32, 'open'); g.arm('l', 20, 60, 90).arm('r', 60, 30+10*p, 10); day(); W(0, 5.6, 1.15)
# ── 6 며칠 ──
@shot
def _(p):
    room('#3B2455', '#4A2A3A', None, 20); [box((1.1, .1, 4), c, None, (x, 2.3, 2), bev=.04) for x, c in ((-3.2, '#7A2F57'), (-2.3, '#8E3A66'), (2.3, '#8E3A66'), (3.2, '#7A2F57'))]; cyl(.9, .75, '#7B4FC9', None, (.1, -.1, .38), r2=.8); cyl(.16, .1, '#E3B23C', None, (.1, -.2, .8)); ball(.28, '#BFA8FF', None, (.1, -.2, 1.08), emit=.9+.6*p, rough=.05); Bot((1.3, .2, .25), -28, 'happy', 1.15).arm('l', 90, -10); box((.7, .7, .25), '#7B4FC9', None, (1.3, .2, .12)); cyl(.45, .75, '#22304F', None, (1.2, .25, 2.05), r2=.02) if 0 else None
    g = ganshin((-1.15, -.1, -.1), 52, M(p, 'sad')); g.bow(12).clasp(0); sign("칫솔 점집", .28, 1.8, .5, '#22252B', '#FFE27A', None, (1.0, 1.9, 2.75)); light(230, .35, (1, .85, 1)); W(.05, 6, 1.45)
S.append(None)  # 모션그래픽: 18·66·254일
@shot
def _(p):
    box((24, 30, .1), '#7FB7DD', None, (0, 8, -.05), bev=0); box((40, .1, 26), '#BFE3F5', None, (0, 16, 8), bev=0, emit=.3)
    for i in range(24): box((2.6, .5, .28+.28*i), '#FFFFFF' if i % 2 else '#E3EAF2', None, (.5, .6+.5*i, .14+.14*i), bev=.02)
    for i, t in ((0, "1일"), (4, "18일"), (9, "66일"), (16, "254일")): z = .28+.28*i; cyl(.04, .7+.03*i, '#8A5A34', None, (1.35, .6+.5*i, z+.3)); sign(t, .24+.018*i, .8+.05*i, .36+.025*i, '#FFFFFF', '#CF2127' if i == 16 else '#1E5BD6', None, (1.35, .5+.5*i, z+.7+.02*i))
    g = ganshin((-1.0, -.6, 0), 170, 'sad'); g.root.scale = (.8,)*3; g.nod(20).arm('l', 10, 20+10*p, 10).arm('r', 10, 20+10*p, 10); light(600, .75); camera((-1.2, -6.4, 2.2), (.25, 1.5, 2.2), 30)
@shot
def _(p): burst('#1F7A55', '#2A9468'); calendar(.75, 1.6, 2.7, 2.1, "습관 달력", (10,), 21, .9); Bot((-1.6, 0, 0), 20, 'happy', 1.2).arm('r', 95+15*p, 12); day(); W(-.05, 5.7, 1.25)
@shot
def _(p): burst('#E2356B', '#F0588A'); g = ganshin((0, 0, .35*p), 0, 'open'); g.arm('l', 0, 150, 4).arm('r', 0, 150, 4); confetti(70, 31, p); day(); W(0, 5.6, 1.35)
@shot
def _(p): room('#D5DCEA', '#9AA5B8', '#5A6BA0', 20); Bot((0, 0, .4), -6, 'flat', 1.5); day(); camera((-.6, -3.0, .5), (0, 0, 1.75), 38)
# ── 7 운전석에 내가 없다 ──
@shot
def _(p):
    dark('#22304F', '#2B3C62'); cyl(.95, .1, '#FFFFFF', None, (.9, 1.1, 1.75), (90, 0, 0)); cyl(1.03, .08, '#E3B23C', None, (.9, 1.16, 1.75), (90, 0, 0))
    me = bpy.data.meshes.new("w"); n = 40; pts = [(0, 0, 0)]+[(.9*math.sin(6.2832*.43*i/n), 0, .9*math.cos(6.2832*.43*i/n)) for i in range(n+1)]; me.from_pydata(pts, [], [(0, i+1, i) for i in range(1, n+1)]); me.materials.append(mat('#F2602B', emit=.4)); link(bpy.data.objects.new("w", me), None, (.9, 1.03, 1.75))
    text("43%", .42, '#22304F', None, (1.12, .93, 1.7)); Bot((-1.5, 0, 0), 18, 'happy', 1.2).arm('r', 90+15*p, 12); light(330, .45); W(0, 5.6, 1.25)
def drive(p):
    box((24, 14, .1), '#5A6068', None, (0, 1, -.05), bev=0); box((24, .1, 9), '#A9D5EE', None, (0, 6, 4), bev=0, emit=.3); [box((1, .12, .02), '#FFFFFF', None, (-6+2*i+.7*p, -1.3, .02), bev=0) for i in range(8)]; box((24, 3, .05), '#7CCB6B', None, (0, 4, .01), bev=0); [tree(x+.3*p, 3.4, 1.3) for x in (-4, -1.6, 1.2, 3.9)]
@shot
def _(p):
    drive(p); K = '#1B1D24'; box((4.2, 1.5, .75), K, None, (0, .3, .75), bev=.16, rough=.15); box((3.0, .1, 1.15), '#CFE3EE', None, (.3, 1.0, 1.65), bev=.02, emit=.2); box((3.1, 1.4, .12), K, None, (.3, .3, 2.3), bev=.05, rough=.15); [box((.12, 1.3, 1.2), K, None, (x, .3, 1.7), (0, r, 0), bev=.03) for x, r in ((-1.35, 24), (1.8, -6))]; box((.1, .1, 1.1), K, None, (.3, -.38, 1.7), bev=.03)
    box((.7, .28, .26), '#FFB52E', None, (.3, .2, 2.5), bev=.06, emit=1.2); text("TAXI", .2, '#22252B', None, (.3, .04, 2.5)); box((.2, .9, 1.05), '#5A3A2E', None, (-.05, .35, 1.4), (0, 8, 0), bev=.08); cyl(.3, .05, '#3A3F4C', None, (-.95, .2, 1.4), (0, 62+6*p, 0))
    for x in (-1.3, 1.3): cyl(.42, .2, '#0B0C0F', None, (x, -.42, .42), (90, 0, 0)); cyl(.2, .22, '#C9D1DB', None, (x, -.42, .42), (90, 0, 0))
    g = ganshin((1.0, .2, .55), -35, M(p, 'flat')); g.root.scale = (.78,)*3; text("빈 자리", .2, '#CF2127', None, (-.42, -.35, 1.95) if 0 else (-.55, -.45, 2.02), emit=.3); light(560, .75); W(.1, 6.6, 1.5)
@shot
def _(p):
    dark('#101624', '#101624'); screen(.1, 1.65, 4.4, 2.5, '#22304F', 1.2); pts = [(-1.6, .85), (-1.0, 1.5), (-.2, 1.1), (1.2, 1.9)]
    for (a, b), (c, d) in zip(pts, pts[1:]): l = math.hypot(c-a, d-b); box((l+.1, .04, .12), '#4FC3F7', None, ((a+c)/2+.1, 1.08, (b+d)/2), (0, -math.degrees(math.atan2(d-b, c-a)), 0), bev=.03, emit=1)
    for i, ((a, b), t) in enumerate(zip(pts, ("집", "소파", "소파", "소파", "소파"))): 
        if i == 4: continue
        q = i == 1+p; ball(.13, '#FF5A4A' if i else '#58B86B', None, (a+.1, .98, b), emit=1); sign(t, .24, .75, .36, '#FFFFFF' if i else '#58B86B', '#CF2127' if i else '#FFFFFF', None, (a+.1, .95, b+.38))
    text("목적지: 소파", .28, '#FFE27A', None, (.1, 1.05, 2.68), emit=.7); cat(1.4, .0, .0, -20) if 0 else None; light(260, .4); camera((0, -4.9, 1.7), (.1, 0, 1.5), 36)
def stone(t, x=.7, y=.5): box((2.3, .5, 2.0), '#8F949C', None, (x, y, 1.0), bev=.12, rough=.9); box((2.7, .8, .25), '#767B84', None, (x, y, .1), bev=.05, rough=.9); text(t, .42, '#2B2E34', None, (x, y-.27, 1.5), ext=.02); text("이런 사람", .32, '#2B2E34', None, (x, y-.27, .85), ext=.02)
@shot
def _(p): park(); stone("원래"); g = ganshin((-1.15, -.1, -.33), 28, M(p, 'sad')); g.nod(-8).arm('l', 50, 0, 60).arm('r', 50, 0, 60); light(300, .5, (1, .8, .7), (.6, .65, 1)); W(0, 5.5, 1.1)
@shot
def _(p):
    park(); stone(""); sign("자주", .5, 1.6, .72, YEL, '#CF2127', None, (.7, .17, 1.5), (0, -5+5*p, 0)); [ball(.04, '#22252B', None, (.7+k*.7, .1, 1.75)) for k in (-1, 1)]; g = ganshin((-1.0, -.3, 0), 38, 'open'); g.arm('r', 120-40*p, 0, 20).arm('l', 15, 45, 90); e = empty(g.arms['r'][1], (0, 0, -.35)); box((.06, .6, .06), '#6B4327', e, (0, -.2, 0)); box((.18, .18, .34), '#8B95A8', e, (0, -.5, 0), bev=.03)
    light(520, .8); W(0, 5.3, 1.2)
# ── 8 칫솔길 66일 ──
@shot
def _(p): mind(14); grass(-4, 4, .5, 3.4, 330, 1.8, 14); g = ganshin((0, -.4, 0), 0, 'open'); g.arm('r', 0, 148+6*p, 0).arm('l', 15, 50, 90); brush(None, (.88+.02*p, -.45, 1.98), (0, 14, 0), 1.0); light(500, .6); camera((0, -5.2, .6), (0, 0, 1.55), 35)
@shot
def _(p):
    bath(); x = -1.05
    [cyl(.75, .14, '#8A5A34', None, (x, .5, z)) for z in (.12, 2.6)]; cyl(.62, 1.15, '#DDF1F8', None, (x, .5, .76), r2=.07, rough=.05); cyl(.07, 1.15, '#DDF1F8', None, (x, .5, 1.94), r2=.62, rough=.05); cyl(.64, .3, '#E8B64A', None, (x, .48, .35), r2=.5); cyl(.35, .65, '#E8B64A', None, (x, .46, 2.06), r2=.645); [cyl(.05, 2.4, '#8A5A34', None, (x+k*.68, .45, 1.35)) for k in (-1, 1)]
    g = ganshin((.65, 0, 0), -14, 'sad'); brushing(g, p); g.arm('l', 10, 10, 10); text("3초", .4, '#CF2127', None, (.7, .6, 2.72), emit=.3); day(); W(-.1, 6.5, 1.55)
@shot
def _(p):
    room('#F7E3C4', '#B98A5A', '#C9683F', 20); table(-.4); cyl(.16, .14, '#FFFFFF', None, (-.35, -.5, .9), r2=.26); cyl(.16, .14, '#FFFFFF', None, (.35, -.5, .9), r2=.26); ball(.2, '#FFFFFF', None, (-.35, -.5, .98)).scale = (1, 1, .5); g = ganshin((0, .45, .12), 0, M(p)); g.arm('l', 30, 112, 40-20*p).arm('r', 30, 112, 40)
    e = empty(None, (-1.12, .1, 1.35+.08*(1-p)), (0, -12, 0)); cyl(.03, .6, '#C9D1DB', e, (0, 0, .25), rough=.15); ball(.13, '#C9D1DB', e, (0, 0, .62), rough=.15).scale = (1, .4, 1.3); brush(None, (1.12, .05, 1.3), (0, 12, 0), .9); day(); W(0, 5.2, 1.35)
@shot
def _(p):
    mind(15); grass(-4, 4, 1.5, 3.4, 190, 1.6, 15); grass(-2.6, 2.6, -1.3, 1.4, 190, .8, 16, flat=True); g = ganshin((0, 0, 0), -10, M(p)); g.arm('l', 15, 50, 95).arm('r', 15, 50, 95).nod(10); sign("5일째", .28, 1.1, .45, '#FFFFFF', '#1E8FC6', None, (-1.6, .3, 1.6)); cyl(.04, 1.5, '#8A5A34', None, (-1.6, .36, .7)); day(); W(-.1, 5.5, 1.2)
@shot
def _(p):
    room('#2E3554', '#4A3A3A', None, 20); sofa(0, .9, '#56628F', 1.1); box((1.3, .9, .5), '#CF2127', None, (.1, -.35, .25), bev=.03); text("치킨", .34, '#FFFFFF', None, (.1, -.82, .25)); g = ganshin((.1, .62, -.1), 0, 'flat'); g.bow(68).nod(-20, 0, 14).arm('l', 110, 24, 10).arm('r', 110, 24, 10); [box((.3, .22, .2), '#C77B30', None, (-.55+.33*i, -.5, .56), (0, i*25, 20*i), bev=.08) for i in range(5)]
    [text("Z", .2+.1*i, '#FFE27A', None, (.75+.27*i, 0, 1.3+.32*i+.06*p), (90, 12, 0), emit=.7) for i in range(3)]; sign("12일째", .26, 1.1, .42, '#FFFFFF', '#CF2127', None, (-1.6, 1.0, 1.75)); night(); spot(.1, 220, (1, .8, .5)); camera((.5, -5, 2.3), (0, 0, 1.0), 37)
@shot
def _(p):
    dark('#4A4A66', '#3A4468'); sofa(0, .5, '#56628F', 1.1); g = lying(p, .72, .1, .8, 'grin', None); calendar(.25, 0, 1.6, 1.5, "다음 달 1일부터", (), 21, 0, False); o = [x for x in bpy.context.scene.collection.objects][-45:]  # 달력을 이불처럼 덮음
    e = empty(None, (.15, -.35, 1.0), (-58, 0, 0)); [setattr(x, 'parent', e) for x in o if x.type in ('MESH', 'CURVE') and x.parent is None and abs(x.location.y) < .2 and -.8 < x.location.z < .8 and abs(x.location.x-.25) < .85 and x.location.y <= .01]
    night(); camera((-.3, -4.2, 2.6), (-.1, .1, .8), 38)
@shot
def _(p):
    mind(16); grass(-4, 4, -.8, 3.6, 520, 1.5, 17, (lambda y: .25*math.sin(y), .42)); box((.9, 7, .02), '#B9826A', None, (0, 1, .02), bev=0); g = ganshin((.05, -.3+.25*p, 0), 180, 'flat'); g.arm('l', 30-60*p, 6, 20).arm('r', 60*p-30, 6, 20); brush(g.arms['r'][1], (0, -.05, -.4), (170, 0, 0), .8); ball(.6, '#FFE27A', None, (.1, 4.2, 2.5), emit=2); light(280, .45, (1, .85, .7), (.7, .7, 1)); W(0, 5.6, 1.3)
@shot
def _(p):
    mind(17); 
    for i, (x, y, b) in enumerate(((-1.7, .5, 0), (0, -.2, 1), (1.7, .5, 0))): g = worker((x, y, .12*((i+p) % 2)), -x*8, 'open', bool(b)); g.arm('r', 0, 150, 0).arm('l', 15, 50, 90) if not b else g.arm('r', 88, 16, 0).arm('l', 0, 140+12*p, 20); not b and (cyl(.035, 1.0, '#8A5A34', None, (x+.82, y-.05, 2.2+.12*((i+p) % 2)))  , box((.32, .06, .4), '#8B95A8', None, (x+.82, y-.05, 2.85+.12*((i+p) % 2)), bev=.03))
    day(); W(.1, 7.2, 1.75)
@shot
def _(p):
    box((24, 16, .1), '#D98A93', None, (0, 2, -.05), bev=0); f = lambda y: .9*math.sin(y*.8); grass(-5, 5, -3, 5, 900, .75, 18, (f, .5)); [cyl(.5, .03, '#C9926F', None, (f(y), y, .02+.003*i)) for i, y in enumerate([-3+.3*i for i in range(28)])]; steps(lambda t: .9*math.sin((-2.6+5*t)*.8), -2.6, 2.4, 14, '#7A4A35'); g = ganshin((f(.2), .2, 0), 0, 'open'); g.arm('l', 0, 145+8*p, 4).arm('r', 0, 145+8*p, 4).nod(25); light(560, .7); camera((1.0, -4.8, 5.2), (0, .5, .4), 36)
def neon(p):
    dark('#2A2F45', '#15182B'); road(3.2, 4, '#3A3F4C', y0=-5, y1=2.9, x=1.0); sofa(1.0, 1.9, '#3E6FB0', 1.35); [cyl(.06, 2.6, '#5A6478', None, (1.0+k*1.5, 2.3, 1.3)) for k in (-1, 1)]; sign("24시 소파 휴게소", .32, 3.0, .6, '#22153A', '#FF6FB0', None, (1.0, 2.2, 2.75))
    for k, z in ((-1, 2.4), (1, 3.1)): box((3.0, .05, .05), '#4FF3E0', None, (1.0, 2.12, z), emit=3)
    l = bpy.data.lights.new("p", 'POINT'); l.energy = 90; l.color = (1, .4, .8); link(bpy.data.objects.new("p", l), None, (1, 0, 2.6))
@shot
def _(p): neon(p); g = worker((-.95, -.4, 0), 14, 'grin', True); g.arm('l', 0, 130+22*p, 20).arm('r', 50, 40, 0); light(170, .3, amb=(.5, .5, 1)); W(.3, 6.3, 1.5)
@shot
def _(p): dark('#2A1F45', '#2A1740'); [box((.06, .05, 2.6), c, None, (x, 2.6, 1.6), emit=3) for x, c in ((-1.9, '#FF6FB0'), (-1.5, '#4FF3E0'), (1.6, '#FF6FB0'), (2.0, '#4FF3E0'))]; g = ganshin((0, .1+.2*p, 0), -14, 'sad'); g.bow(-10).arm('l', 50, 30, 90).arm('r', 50, 30, 90); light(190, .3, (1, .6, .9), (.5, .5, 1)); C(0, 3.7, 1.35)
@shot
def _(p):
    bath('#B9D6E8'); [box((.12, .2, 3.1), '#8A5A34', None, (.1+k*1.0, .9, 1.5)) for k in (-1, 1)]; box((2.1, .2, .14), '#8A5A34', None, (.1, .9, 3.05)); box((1.9, .05, 3), '#3A3F55', None, (.1, 1.2, 1.5), bev=0); phone(.1, "9:00", "지금 이걸 하면서\n뭘 피하고\n있지?", .165, .1, 5-10*p, '#CF2127', .1)
    for x, z, a in ((-1.45, 2.4, 35), (-1.5, 1.7, 0), (1.65, 2.4, -35), (1.7, 1.7, 0)): box((.4, .05, .06), '#CF2127', None, (x, 0, z), (0, a, 0))
    day(); W(.1, 5.6, 1.5)
@shot
def _(p): bath(); g = ganshin((0, 0, 0), 12, 'grin'); brushing(g, p, 7); g.arm('l', 10, 48, 100).nod(0, 0, 6*p); day(); C(0, 3.2, 1.45)
@shot
def _(p):
    sunset(); phone(-.1, "퇴근", "", .2, .2, 8-16*p, '#3C5AA0', .25, .85); e = -.1
    for k in (-1, 1): cyl(.06, .4, '#15171B', None, (e+k*.3, .2, .2), (0, 22*k*(1 if p else -1), 0)); box((.3, .3, .1), '#CF2127', None, (e+k*.3, .1, .05)); cyl(.05, .6, '#15171B', None, (e+k*.8, .2, 1.1), (0, -k*24, 0))
    box((.65, .2, .45), '#6B3A24', None, (1.05, .1, .6+.04*p), bev=.05); cyl(.1, .04, '#3A2018', None, (1.05, .1, .87), (90, 0, 0)); box((.15, .05, .5), '#22252B', None, (-.1, .02, 1.05), bev=.02); ball(.03, '#8FE3FF', None, (.35, .0, 1.3)) if 0 else None
    light(320, .5, (1, .75, .55), (.9, .7, .9)); W(.1, 5.7, 1.35)
@shot
def _(p):
    pitch(); screen(0, 3.0, 3.4, .95, '#15171B', 2.3); text("간신 1 : 0 소파", .4, '#FFE27A', None, (0, 2.1, 3.12), emit=.9); text("경기 시간 10년", .19, '#FF5A4A', None, (0, 2.1, 2.72), emit=.8); goal(.9, .9); brush(None, (1.5, .9, .95), (0, 70, 0), 1.3); g = ganshin((-1.3, -.2, .25*p), 10, 'open'); g.arm('l', 0, 150, 4).arm('r', 0, 150, 4); sofa(.55, .6, '#3E6FB0', .6); confetti(24, 8, p); light(600, .7); W(0, 6.6, 1.55)
# ── 9 반전 ──
@shot
def _(p):
    dark('#0B0D17', '#07080F')
    for k in (-1, 1): e = empty(None, (k*(.17 if p else .55), 0, 1.35), (0, -k*(6 if p else 24), 0)); box((.24, .5, .62), SKIN, e, (0, 0, .1), bev=.09); [box((.2, .11, .3), SKIN, e, (0, -.18+.12*i, .5), bev=.05) for i in range(4)]; box((.5, .62, .5), '#F28A2E', e, (k*.12, 0, -.45), bev=.08)
    if p: [box((.05, .05, .35), '#FFF2B0', None, (.85*math.sin(R(a)), -.1, 1.75+.85*math.cos(R(a))), (0, a, 0), emit=3) for a in range(-60, 61, 30)]
    light(40, .06); spot(0, 620); camera((0, -3.9, 1.5), (0, 0, 1.4), 42)
@shot
def _(p):
    bath('#4A5A78'); g = ganshin((0, 0, 0), 150-20*p, 'open'); g.nod(0, -50).arm('r', 50, 20, 60); brush(g.arms['r'][1], (0, -.05, -.4), (170, 0, 0), .7); light(110, .2, amb=(.5, .6, 1)); spot(0, 420); camera((1.3, -4.0, 2.1), (.1, 0, 1.25), 38)
@shot
def _(p):
    mind(20)
    for i, (x, y) in enumerate(((-2.1, .9), (-.72, .9), (.72, .9), (2.1, .9), (-1.4, -.2), (1.4, -.2), (0, -.3))): g = worker((x, y, 0), -x*9, 'open' if (i+p) % 2 else 'grin', i == 6); g.root.scale = (.86,)*3; g.clasp(0 if p else 20)
    [ball(.07, '#FFE27A', None, (x, 3.6, z), emit=4) for x, z in ((-2.6, 2.9), (-1, 3.2), (1, 3.2), (2.6, 2.9))]; light(420, .5, (1, .9, .78)); W(0, 6.3, 1.3)
@shot
def _(p): dark('#1B2038', '#0C0F1C'); g = ganshin((0, 0, 0), -6, M(p, 'sad')); g.clasp(0).nod(-4); brush(g.body, (0, -.52, .5), (0, 0, 0), .55); box((.06, .04, .2), '#8FE3FF', g.head, (-.14, -.27, .12-.05*p), bev=.03, emit=.6); light(120, .16, (1, .88, .75)); spot(0, 650); C(0, 3.2, 1.45)
@shot
def _(p): dark('#22304F', '#2B3C62'); text("7,200", 1.15, '#8FA3C8', None, (-1.0, 1.3, 2.3), ext=.1); text("1", .9, '#FFD21A', None, (1.75, .2, .85+.08*p), ext=.1, emit=1.2); cyl(.5, .3, '#E3B23C', None, (1.75, .2, .15)); Bot((0, -.1, 0), 12, 'happy', 1.15).arm('r', 90+10*p, 14); light(300, .42); W(0, 5.9, 1.35)
@shot
def _(p):
    box((24, 16, .1), '#D9A08C', None, (0, 2, -.05), bev=0); grass(-5, 5, 1.1, 5, 380, .8, 21); o = ball(.3, '#8A5040', None, (.55, -.35, .05)); o.scale = (.75, 1.45, .14); cyl(.55, .02, '#FFE9A8', None, (.55, -.35, .012), emit=.8); g = ganshin((-.55, 0, -.36), 46, M(p)); g.bow(20).nod(-14).arm('r', 66, -8+6*p, 0).arm('l', 40, 10, 70); light(460, .6, (1, .88, .75)); camera((.9, -4.4, 2.2), (0, 0, .55), 38)
@shot
def _(p): burst('#1E5BD6', '#3C7BF0'); b = Bot((0, 0, .1), -6, 'happy', 1.5); b.arm('l', 78, -52 if p else 20).arm('r', 78, -52 if p else 20); [box((.05, .05, .3), '#FFF2B0', None, (1.25*math.sin(R(a)), -.2, 1.5+1.15*math.cos(R(a))), (0, a, 0), emit=2) for a in ((-75, -50, 50, 75) if p else ())]; day(); camera((.5, -3.8, 1.3), (0, 0, 1.4), 40)
@shot
def _(p):
    burst('#F2B81F', '#FFE27A'); g = ganshin((0, 0, .5+.25*p), 0, 'open'); g.clasp(0 if p else 36).nod(10); [cyl(.16, .5, '#FFB03A', None, (k*.16, 0, .3+.25*p), (180, 0, 0), r2=.02, emit=2) for k in (-1, 1)]
    for a in range(0, 360, 45): text("짝", .28, '#CF2127', None, (1.55*math.cos(R(a+10*p)), .2, 1.75+1.05*math.sin(R(a+10*p))), (90, a % 30-15, 0))
    day(); W(0, 5.8, 1.5)
@shot
def _(p):
    mind(22); road(9, 16, '#D9A521', '#FFF6D0', y0=-6, y1=4.3); Bot((0, 3.0, 0), 0, 'happy', 2.1); sign("아부 대로", .36, 2.1, .6, '#CF2127', '#FFFFFF', None, (-2.5, 1.9, 2.6)); cyl(.06, 2.3, '#8B95A8', None, (-2.5, 2.0, 1.15)); g = worker((1.35, -.8, 0), -16, 'open', True); g.arm('l', 10, 140+12*p, 10).arm('r', 10, 140+12*p, 10); light(540, .6); camera((-.3, -6.5, 2.5), (0, 0, 1.5), 36)
# ── 10 공사 중 ──
@shot
def _(p): sunset(); [cone(x, .8) for x in (-2.5, 2.5)]; Bot((.95, 0, 0), -26, 'happy', 1.25).arm('l', 70+12*p, 8); ganshin((-.8, 0, 0), 30, 'flat').arm('l', 10, 8, 10).arm('r', 10, 8, 10); light(330, .5, (1, .78, .6), (.9, .75, .95)); W(0, 5.3, 1.2)
@shot
def _(p):
    sunset(); g = ganshin((0, -.1, 0), 0, M(p)); helmet(g); g.arm('l', 42, 40, 40).arm('r', 42, 40, 40); e = empty(None, (0, -.6, .92), (0, 3-6*p, 0)); box((1.5, .06, .72), YEL, e, bev=.03); [box((1.5, .03, .09), '#22252B', e, (0, -.03, z), bev=0) for z in (-.3, .3)]; text("공사 중", .29, '#22252B', e, (0, -.05, 0)); [cone(x, -.2) for x in (-1.3, 1.3)]; light(400, .55, (1, .85, .7), (.9, .8, .95)); W(0, 4.8, 1.25)
@shot
def _(p):
    park(); box((9, 1.1, .02), '#E8D3A0', None, (0, -.2, .02), bev=0); r = random.Random(3)
    for i in range(9): x = -3.6+.9*i; cyl(.03, 1.0, '#3F9148', None, (x, 1.7, .5)); cyl(.26, .05, '#FFC21A', None, (x, 1.65, 1.1), (90, 0, 0), seg=10); cyl(.13, .07, '#6B3A24', None, (x, 1.63, 1.1), (90, 0, 0))
    for x, t, c in ((-1.9, "하루", '#CF2127'), (-.65, "거울", '#4FA3E0'), (1.95, "매일", '#3FA45A')): cyl(.04, 1.7, '#8A5A34', None, (x, .75, .8)); sign(t, .3, 1.05, .5, c, '#FFFFFF', None, (x, .7, 1.95+.0))
    g = ganshin((.6+.2*p, -.35, 0), 62, 'grin'); g.arm('l', 40-80*p, 6, 20).arm('r', 80*p-40, 6, 20); brush(g.arms['l'][1], (0, -.05, -.4), (170, 0, 0), .8); light(540, .8); W(0, 6, 1.25)
@shot
def _(p):
    bath(); box((.14, .2, 2.9), '#8A5A34', None, (-1.0, 1.4, 1.45)); box((1.4, .1, 2.9), '#2A2F45', None, (-1.75, 1.6, 1.45), bev=0); sofa(-1.75, 1.0, '#3E6FB0', .72); [ball(.11, '#FFFFFF', None, (-1.72+k*.2, .92, .78), emit=.4) for k in (-1, 1)]; [ball(.05, '#17181C', None, (-1.69+k*.2, .82, .78)) for k in (-1, 1)]; g = ganshin((.25, -.1, 0), -8, 'grin'); brushing(g, p); g.arm('l', 10, 48, 100); helmet(g); bubbles(); day(); W(-.25, 4.9, 1.25)


if __name__ == '__main__': main(L)
