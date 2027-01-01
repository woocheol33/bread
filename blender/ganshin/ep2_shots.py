"""2편 컷. 사용: python ep2_shots.py <출력폴더> [w=1280 h=720 spp=12] [only=1,2,5-9] [one=1]
S.append(None) = 모션그래픽(23, 44, 59번). 고릴라가 숨은 컷은 3, 19, 30번."""
from stage import *
from ep2_script import L

# ---------- 2편 전용 세트 · 소품 ----------
def cam(x, y, z, tx=0, ty=0, tz=1.2, lens=38): camera((x, y, z), (tx, ty, tz), lens)
def gorilla(loc=(0, 0, 0), turn=0, mouth='flat', s=1):
    G = '#35323C'; g = Man(loc, turn, top=G, legs=G, hair=False, shades=False, mouth='flat', wide=1.5, skin=G); g.root.scale = (s,)*3; h = g.head
    box((.6, .52, .2), G, h, (0, .02, .56), bev=.09); box((.44, .05, .3), '#A08D80', h, (0, -.24, .33), bev=.04); box((.46, .16, .24), '#A08D80', h, (0, -.27, .12), bev=.07)
    for k in (-1, 1):
        box((.1, .03, .11), '#FFFFFF', h, (k*.11, -.27, .36), bev=.02); box((.05, .03, .06), '#17181C', h, (k*.1, -.285, .35), bev=.01); box((.04, .03, .03), '#4A3F3A', h, (k*.05, -.35, .19), bev=.01); ball(.1, '#A08D80', h, (k*.3, 0, .3))
    box((.24, .03, .08) if mouth == 'open' else (.2, .03, .03), '#4A2A26', h, (0, -.355, .07), bev=.01); box((.62, .05, .46), '#4B4753', g.body, (0, -.18, .4), bev=.04)
    return g
def banana(par, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    e = empty(par, loc, rot); e.scale = (s,)*3
    for i in range(5): a = -40+20*i; box((.13, .13, .15), '#FFD93B', e, (.34*math.sin(R(a)), 0, .34-.34*math.cos(R(a))), (0, -a+90, 0), bev=.04)
    box((.05, .05, .1), '#6B4A1E', e, (.34*math.sin(R(50)), 0, .34-.34*math.cos(R(50))), (0, 40, 0), bev=.01)
def bath(wall=True):
    box((20, 8, .1), '#9CCAD6', None, (0, 0, -.05), bev=0)
    if wall:
        box((20, .1, 5), '#CFEAF0', None, (0, 2.6, 2.5), bev=0); [box((.03, .02, 5), '#B4D8E2', None, (-5+.8*i, 2.54, 2.5), bev=0) for i in range(13)]; [box((20, .02, .03), '#B4D8E2', None, (0, 2.54, .6*i+.3), bev=0) for i in range(8)]
def sink(x, y): box((1.0, .7, .25), '#FFFFFF', None, (x, y, .9), bev=.1); cyl(.14, .8, '#FFFFFF', None, (x, y+.05, .4)); cyl(.03, .3, '#B9C2CE', None, (x, y+.25, 1.15)); box((.06, .26, .05), '#B9C2CE', None, (x, y+.14, 1.3))
def mirror(x, z=1.9, w=1.3, h=1.5, y=2.4): box((w+.12, .06, h+.12), '#FFFFFF', None, (x, y, z), bev=.03); box((w, .06, h), '#A9DDF0', None, (x, y-.03, z), bev=.01, rough=.08)
def foam(g, n=7):
    r = random.Random(1); [ball(r.uniform(.04, .07), '#FFFFFF', g.head, (-.13+.045*i, -.28, .07+r.uniform(-.04, .03))) for i in range(n)]
def theater(c='#8E1626', floor='#B5793F', back='#2A1420', open_=3.0):
    box((20, 9, .1), floor, None, (0, 0, -.05), bev=0); [box((.02, 9, .01), '#8A5A2E', None, (-5+.7*i, 0, .005), bev=0) for i in range(15)]; box((20, .1, 8), back, None, (0, 3, 4), bev=0)
    for k in (-1, 1): [cyl(.17, 7, c if i % 2 else '#B32034', None, (k*(open_+.28*i), 1.7+.08*(i % 2), 3.5), seg=16) for i in range(9)]
    for i in range(36): cyl(.16, .7, c if i % 2 else '#B32034', None, (-5+.28*i, 1.5, 3.75), seg=14)
def lamps(z=3.3, y=1.3):
    cyl(.04, 8, '#3A3A44', None, (0, y, z), (0, 90, 0)); [(cyl(.16, .35, '#22252B', None, (x, y-.1, z-.25), (-35, 0, 0), r2=.1), ball(.1, '#FFF2C0', None, (x, y-.22, z-.38), emit=4)) for x in (-2.4, -1.2, 0, 1.2, 2.4)]
def book(loc, rot=(0, 0, 0), s=1, title=True):
    e = empty(None, loc, rot); e.scale = (s,)*3; box((1.4, .22, 1.9), '#FFF8E6', e, (.03, .02, 0), bev=.02); [box((1.5, .05, 2.0), '#CF2127', e, (0, y, 0), bev=.03) for y in (-.12, .14)]; box((.08, .28, 2.0), '#9A161C', e, (-.74, .01, 0), bev=.03)
    if title: box((1.1, .03, .8), '#F2C230', e, (0, -.15, .3), bev=.02); text("간신의\n하루", .3, '#222222', e, (0, -.175, .3)); text("대본", .2, '#FFFFFF', e, (0, -.16, -.55))
    return e
def page(rows, loc, rot=(0, 0, 0), w=2.6, h=1.9, size=.17, c='#222222', gap=1.6):
    e = empty(None, loc, rot); box((w+.14, .08, h+.1), '#CF2127', e, (0, .05, -.02), bev=.02); box((w, .05, h), '#FFF8E6', e, bev=.01)
    for i, r in enumerate(rows): text(r, size, '#CF2127' if r.startswith('간신,') else c, e, (-w/2+.2, -.04, h/2-.3-i*size*gap), align='LEFT')
    return e
def puff(x, y, z, n=12, c='#E9DCC4', s=.2, sd=1):
    r = random.Random(sd); [ball(r.uniform(.5, 1)*s, c, None, (x+r.uniform(-1, 1), y+r.uniform(-.3, .3), z+r.uniform(-.1, .5))) for _ in range(n)]
def elev(x=0, y=1.2, n="1", o=1, inside='#F2D9A0'):
    box((2.7, .3, 3.0), '#8B95A8', None, (x, y+.3, 1.5), bev=.03); box((1.9, .2, 2.4), inside, None, (x, y+.12, 1.2), bev=0, emit=.6); [box((.95, .1, 2.4), '#C9D1DC', None, (x+k*(.475+.72*o), y-.02, 1.2), bev=.01, rough=.2) for k in (-1, 1)]
    box((.8, .1, .44), '#15171B', None, (x, y+.08, 2.72), bev=.04); text(n+"층", .3, '#FF5A4A', None, (x, y+.01, 2.72), emit=1.5)
def resto():
    room('#B8322B', '#7A4A2E', '#7E1C19', 20); [(ball(.24, '#E8392B', None, (x, 1.9, 2.95), emit=.5), cyl(.1, .06, '#F2C230', None, (x, 1.9, 3.18)), cyl(.03, .25, '#F2C230', None, (x, 1.9, 2.62))) for x in (-2.7, 2.7)]
    box((2.6, .08, .6), '#1B1512', None, (0, 2.45, 2.75), bev=.03); text("간신반점", .4, '#F2C230', None, (0, 2.38, 2.75), emit=.4)
def bowl(x, y, z, soup, s=1, top=None):
    cyl(.24*s, .22*s, '#FFFFFF', None, (x, y, z+.11*s), r2=.38*s); cyl(.33*s, .03*s, soup, None, (x, y, z+.215*s))
    for i in range(4): box((.1*s, .1*s, .06*s), (top or ['#F28A2E', '#58B86B', '#FFFFFF', '#CF2127'])[i % len(top or [1]*4)], None, (x+.14*s*math.cos(i*1.6), y+.14*s*math.sin(i*1.6), z+.25*s), (0, 0, 40*i), bev=.02)
def hall():
    box((20, 10, .1), '#2A2D40', None, (0, 0, -.05), bev=0); box((20, .1, 6), '#3A3F5C', None, (0, 2.4, 3), bev=0); box((20, .12, .5), '#2A2D40', None, (0, 2.36, .25), bev=0)
def crack(x=0, y=2.3, w=1, p=0):
    pts = [(-.1, 3.3), (.18, 2.8), (-.12, 2.3), (.2, 1.8), (-.1, 1.3), (.1, .8), (-.05, .35)]
    for (a, z1), (b, z2) in zip(pts, pts[1:]): box((.26*w, .05, math.hypot(a-b, z1-z2)+.1), '#FFF2B0', None, (x+(a+b)/2, y, (z1+z2)/2), (0, math.degrees(math.atan2(a-b, z1-z2)), 0), bev=0, emit=5+2*p)
    l = bpy.data.lights.new("q", 'POINT'); l.energy = 130; l.color = (1, .9, .55); link(bpy.data.objects.new("q", l), None, (x, y-.6, 1.8))
def subway():
    box((20, 8, .1), '#6B7280', None, (0, 0, -.05), bev=0); box((20, .1, 5), '#D8DEE6', None, (0, 1.6, 2.5), bev=0); box((20, .6, .4), '#2F8F6B', None, (0, 1.2, .5), bev=.08); box((20, .14, .6), '#2F8F6B', None, (0, 1.5, 1.05), bev=.08)
    [(box((1.9, .06, .95), '#8B95A8', None, (x, 1.55, 2.15), bev=.08), box((1.75, .06, .8), '#121829', None, (x, 1.52, 2.15), bev=.06, rough=.08)) for x in (-2.1, 0.1)]
    box((1.3, .1, 3.1), '#AEB7C4', None, (2.5, 1.5, 1.55), bev=.03); box((.03, .12, 3.1), '#5A6478', None, (2.5, 1.46, 1.55), bev=0); [box((.42, .1, .9), '#121829', None, (2.5+k*.31, 1.46, 2.1), bev=.06) for k in (-1, 1)]
    cyl(.03, 12, '#E9EDF2', None, (0, .5, 3.05), (0, 90, 0)); [(cyl(.012, .3, '#FFFFFF', None, (x, .5, 2.9)), cyl(.1, .03, '#F2C230', None, (x, .5, 2.72), (90, 0, 0))) for x in (-2.6, -1.7, -.8, .1, 1.0)]
def sit(x, y, z=.1, turn=0, mouth='flat', **k):
    g = ganshin((x, y, z), turn, mouth, **k); box((.64, .6, .3), g_top(k), None, (x, y-.3, z+.58), bev=.08); g.arm('l', 32, -4, 40).arm('r', 32, -4, 40); return g
def g_top(k): return k.get('top', '#CF2127')
def cell():
    box((20, 10, .1), '#3A4048', None, (0, 0, -.05), bev=0); box((20, .1, 6), '#4D5660', None, (0, 2.3, 3), bev=0); [box((.03, .02, 6), '#414952', None, (-5+1.1*i, 2.24, 3), bev=0) for i in range(10)]
    cyl(.015, 1.4, '#15171B', None, (0, -.1, 3.5)); cyl(.34, .24, '#1F6B4A', None, (0, -.1, 2.82), r2=.1); ball(.1, '#FFF2C0', None, (0, -.1, 2.7), emit=6)
def det(loc, turn, m, **k):
    g = ganshin(loc, turn, m, top='#8A6A42', **k); return g
def sus(loc, turn, m):
    g = ganshin(loc, turn, m, top='#8B95A8'); box((.5, .03, .2), '#FFFFFF', g.body, (0, -.235, .28), bev=.01); text("1004", .15, '#222222', g.body, (0, -.26, .28)); return g
def blue():
    box((20, 10, .1), '#123A7A', None, (0, 0, -.05), bev=0); box((20, .1, 8), '#1B4C9C', None, (0, 2.8, 3.5), bev=0, emit=.2)
    [box((.015, .02, 8), '#3F6FC0', None, (-5+.5*i, 2.73, 3.5), bev=0) for i in range(21)]; [box((20, .02, .015), '#3F6FC0', None, (0, 2.73, .5*i), bev=0) for i in range(12)]; [box((.015, 9, .01), '#3F6FC0', None, (-5+.5*i, 0, .005), bev=0) for i in range(21)]
def line(x1, z1, x2, z2, y=2.65, c='#FFFFFF', w=.045, **k): box((w, .03, math.hypot(x2-x1, z2-z1)), c, None, ((x1+x2)/2, y, (z1+z2)/2), (0, math.degrees(math.atan2(x2-x1, z2-z1)), 0), bev=0, emit=k.get('emit', .6))
def helmet(g): box((.72, .66, .22), '#F2C230', g.head, (0, 0, .78), bev=.1); box((.84, .8, .07), '#F2C230', g.head, (0, -.04, .68), bev=.03); box((.16, .68, .1), '#FFFFFF', g.head, (0, 0, .87), bev=.03)
def frame(x, y=1.2, w=1.5, h=2.6, turn=0, c='#E3B23C'):
    """거울: 뒤판 + 금테. 안에 비친 간신은 y+.05 앞에 작게 세운다."""
    e = empty(None, (x, y, 0), (0, 0, turn)); box((w, .06, h), '#9CC8DC', e, (0, .5, h/2+.1), bev=0, rough=.1); [box((.14, .7, h+.28), c, e, (k*(w/2+.05), .2, h/2+.1), bev=.04) for k in (-1, 1)]; [box((w+.26, .72, .15), c, e, (0, .2, z), bev=.04) for z in (.08, h+.18)]; return e
def mroom(): box((20, 10, .1), '#4B3B6B', None, (0, 0, -.05), bev=0, rough=.12); box((20, .1, 7), '#2C2145', None, (0, 2.8, 3), bev=0)
def glasses(x=0, y=1.0, z=1.5, s=1, tint='#F5A623'):
    for k in (-1, 1):
        [box((.22*s, .25*s, .42*s), '#15171B', None, (x+k*1.15*s+.95*s*math.cos(R(a)), y, z+.8*s*math.sin(R(a))), (0, -a, 0), bev=.05) for a in range(0, 360, 20)]
        c = cyl(.92*s, .04, tint, None, (x+k*1.15*s, y+.05, z), (90, 0, 0), emit=.35); c.scale.y = .85
    box((.5*s, .25*s, .18*s), '#15171B', None, (x, y, z+.15*s), bev=.05)
def street(p=0, signs=("치킨", "약국 치킨", "치킨은행", "치킨")):
    box((20, 10, .1), '#8C93A0', None, (0, 0, -.05), bev=0); box((20, .1, 9), '#FFC46B', None, (0, 4, 4), bev=0, emit=.3); [box((.9, .12, .01), '#FFFFFF', None, (-4+1.5*i, -1.2, .01), bev=0) for i in range(7)]
    for i, (s, c, h) in enumerate(zip(signs, ('#E8622C', '#F7F2E4', '#5A7FC4', '#58B86B'), (2.9, 3.3, 3.0, 3.4))):
        x = -3+2*i; box((1.85, 1, h), c, None, (x, 2, h/2), bev=.03); [box((.4, .05, .4), '#FFF2B0', None, (x+k*.45, 1.48, 1.55), bev=.02, emit=.4) for k in (-1, 1)]; box((.5, .05, 1.0), '#4A3A30', None, (x, 1.48, .5), bev=.02); sign(s, .3, 1.7, .5, '#CF2127', '#FFE27A', None, (x, 1.42, 2.45), (0, 3*p*(-1)**i, 0))
def roof():
    box((20, 12, .1), '#F2D58A', None, (0, 0, -.05), bev=0); box((20, .1, 9), '#8FD8FF', None, (0, 4.5, 4), bev=0, emit=.3); [(ball(.35, '#FFFFFF', None, (x, 4.2, z), emit=.3), ball(.28, '#FFFFFF', None, (x+.35, 4.2, z-.05), emit=.3), ball(.25, '#FFFFFF', None, (x-.35, 4.2, z-.06), emit=.3)) for x, z in ((-3, 3.1), (1.2, 3.5), (3.6, 2.9))]
    [(box((1.0, .8, h), c, None, (x, 3.8, h/2-.1), bev=.02)) for x, h, c in ((-4.4, 1.5, '#A9B8D8'), (-3.2, 1.0, '#C4B8DC'), (-.6, 1.2, '#A9B8D8'), (.6, .8, '#C4B8DC'), (4.2, 1.6, '#A9B8D8'))]
def slide(x=0, y=.8):
    box((1.0, .9, .1), '#1E5BD6', None, (x, y, 1.6)); [cyl(.05, 1.6, '#CF2127', None, (x+a, y+b, .8)) for a in (-.42, .42) for b in (-.4, .4)]; [box((.1, .8, .06), '#F2C230', None, (x-.55-.12*i, y, 1.4-.32*i), bev=.01) for i in range(5)]
    box((2.3, .8, .08), '#F2C230', None, (x+1.35, y, .88), (0, 40, 0), bev=.02); [box((2.3, .08, .22), '#E8622C', None, (x+1.35, y+k*.42, .95), (0, 40, 0), bev=.02) for k in (-1, 1)]
def castle(x, y, s=1, fall=False):
    c = '#D9A94E'; r = random.Random(3)
    if fall:
        for i in range(26): ball(r.uniform(.1, .26)*s, c, None, (x+r.uniform(-.9, .9)*s, y+r.uniform(-.4, .4)*s, r.uniform(0, .25)*s))
        cyl(.25*s, .4*s, c, None, (x-.5*s, y-.1, .3*s), (0, 65, 0)); cyl(.01, .7*s, '#8A5A34', None, (x+.3*s, y, .5*s), (0, 50, 0)); box((.25*s, .02, .16*s), '#CF2127', None, (x+.55*s, y, .65*s), (0, 50, 0), bev=0); return
    box((1.3*s, .8*s, .5*s), c, None, (x, y, .25*s), bev=.04); box((.28*s, .05, .34*s), '#7A5620', None, (x, y-.4*s, .17*s), bev=.02)
    for a in (-.6, 0, .6): h = (.75 if a else 1.05)*s; cyl(.24*s, h, c, None, (x+a*s, y, h/2), r2=.2*s); cyl(.27*s, .3*s, '#C08E36', None, (x+a*s, y, h+.15*s), r2=.01)
    cyl(.012, .4*s, '#8A5A34', None, (x, y, 1.5*s)); box((.25*s, .02, .16*s), '#CF2127', None, (x+.13*s, y, 1.62*s), bev=0)
def spag(x, y, h, lean=0):
    e = empty(None, (x, y, 0), (0, lean, 0)); n = max(2, int(h/.45)); s = h/n
    for i in range(n):
        for a, b in ((-.25, .25), (.25, -.25), (-.25, -.25), (.25, .25)): l = math.hypot(a-b, s); box((.03, .03, l), '#F4D57A', e, ((a+b)/2, 0, s*i+s/2), (0, math.degrees(math.atan2(b-a, s)), 0), bev=0)
        box((.56, .03, .03), '#F4D57A', e, (0, 0, s*(i+1)), bev=0)
    cyl(.17, .22, '#FFFFFF', e, (0, 0, h+.12)); return e
def sandy(g):
    r = random.Random(6); [ball(r.uniform(.03, .06), '#D9A94E', par, (r.uniform(-.25, .25), y, r.uniform(a, b))) for par, y, a, b in [(g.head, -.24, 0, .25)]*6+[(g.body, -.25, .1, .6)]*8+[(g.head, -.2, .6, .9)]*7]

# ---------- 1. 화장실 ----------
@shot
def _(p): bath(); mirror(1.45); sink(1.45, 1.9); g = ganshin((-.15, 0, .06*p), 6, M(p)); g.arm('l', 0, 150+8*p, 4).arm('r', 12, 46, 100); foam(g); brush(None, (-1.0, -.1, 2.0+.08*p), (0, -12, 0), .8); day(); W(.1, 5.6, 1.25)
@shot
def _(p):
    dark('#9CCAD6', '#120D1C'); lamps(3.5, 2.4); e = empty(None, (0, 1.2, 0), (-38-22*p, 0, 0)); box((6, .12, 3.0), '#CFEAF0', e, (0, 0, 1.5), bev=.02); [box((.03, .14, 3.0), '#B4D8E2', e, (-2.8+.8*i, -.01, 1.5), bev=0) for i in range(8)]; box((1.4, .08, 1.4), '#FFFFFF', e, (1.3, -.06, 1.8), bev=.03); box((1.25, .08, 1.25), '#A9DDF0', e, (1.3, -.09, 1.8), bev=.01)
    puff(-1.6, 1.0, .1, 9); puff(1.8, 1.0, .1, 9, sd=4); g = ganshin((-.2, -.5, 0), 0, 'open' if p else 'flat'); g.nod(0, 24*(1-2*p)); foam(g); g.arm('r', 10, 50, 90); day(); W(0, 5.8, 1.35)
# ---------- 2. 무대 위 ----------
@shot
def _(p):
    box((20, 12, .1), '#4A1A22', None, (0, 0, -.05), bev=0); box((20, .1, 9), '#1C0F18', None, (0, 5.2, 4), bev=0)
    for r_ in range(4):
        y, z = 1.3+.85*r_, .05+.42*r_; box((12, .85, z+.1), '#35131B', None, (0, y, z/2), bev=0)
        for i in range(11): x = -4.5+.9*i+.45*(r_ % 2); box((.72, .16, .8), '#C2293A', None, (x, y+.25, z+.72), bev=.08); box((.72, .5, .16), '#A01E2D', None, (x, y, z+.4), bev=.05)
    gorilla((2.25, 3.55, 1.0), -14, s=.72); g = ganshin((-.5, -.3, 0), 150, 'open'); g.arm('l', 30, 75+10*p, 30).arm('r', 30, 75+10*p, 30); light(330, .5); W(0, 6.2, 1.35)
@shot
def _(p): theater(); book((.75, .2, 1.05), (-6, 0, -8), 1.05); ganshin((-1.15, -.1, 0), 34, M(p)).bow(8).arm('r', 72+8*p, 0, 10); light(200, .4); spot(.3, 500); W(-.1, 5.6, 1.15)
@shot
def _(p): theater(); page(["아침. 간신, 알람을 끈다.", "간신, 5분만 더를 외친다.", "50분을 잔다.", "간신, 벌떡 일어난다."], (.3, .1, 1.65), (-4, 0, -4), 3.0, 1.7, .2, gap=1.75); ganshin((-1.75, -.3, 0), 28, M(p, 'flat')).arm('r', 88+6*p, -4, 0); light(260, .45); spot(.3, 350); cam(.6, -5.2, 1.7, -.15, 0, 1.25)
@shot
def _(p): theater(); g = ganshin((0, .1, 0), 0, M(p, 'flat')); g.bow(10).nod(-16).arm('l', 62, 4, 48).arm('r', 62, 4, 48); e = empty(None, (0, -.62, 1.15+.03*p), (-32, 0, 0)); box((1.25, .05, .8), '#CF2127', e, bev=.02); box((.06, .07, .8), '#9A161C', e, bev=.01); text("대본", .26, '#F2C230', e, (.3, -.04, 0)); light(250, .45); spot(0, 300); cam(.9, -3.4, 1.9, 0, 0, 1.42)
@shot
def _(p): burst('#F2B81F', '#CF2127', 30); g = ganshin((0, 0, .1*p), 0, 'open'); g.arm('l', 30, 105, 30).arm('r', 30, 105, 30).nod(6); day(); cam(0, -2.7, 1.5, 0, 0, 1.5, 32)
@shot
def _(p): theater(); e = page(["간신,"], (.55, .2, 1.75), (-4, 0, 3), 2.7, 2.1, .24); text("헉!", 1.1, '#CF2127', e, (.1, -.06, -.2), ext=.05); ganshin((-1.55, -.2, 0), 26, 'open').bow(-12).arm('l', 50, 50, 90).arm('r', 50+20*p, 50, 90); light(270, .45); spot(.5, 350); W(-.15, 5.6, 1.35)
@shot
def _(p): theater(); lamps(); sink(.75, 0); g = ganshin((-.35, 0, 0), 10, 'grin'); g.arm('r', 95, -24, 78+14*p).arm('l', 10, 48, 100).nod(8); brush(g.head, (.22+.07*p, -.34, .12), (0, 90, 0), .6); foam(g, 5); light(160, .35); spot(0, 600); W(.1, 5.8, 1.3)
@shot
def _(p): theater(); z = .85+.12*p; [cyl(.025, 4, '#E3B23C', None, (k*.42, .1, z+3.0)) for k in (-1, 1)]; b = Bot((0, 0, z-.1), 0, 'flat', 1.15); b.arm('l', 20, 60+10*p).arm('r', 20, 60+10*p); b.root.rotation_euler.y = R(7-14*p); light(260, .45); spot(0, 300); cam(.7, -5.2, .9, 0, 0, 1.6, 36)
@shot
def _(p): dark('#3A2430', '#120D1C'); g = ganshin((0, 0, -.38), 0, M(p, 'sad')); g.nod(20).arm('l', 20, 60+8*p, 30).arm('r', 20, 60+8*p, 30); book((1.5, .3, .1), (-90, 20, 0), .8); light(40, .1); spot(0, 900); cam(-1.4, -5.4, 2.4, .2, 0, .9, 38)
# ---------- 3. 엘리베이터 ----------
@shot
def _(p): theater('#1E3F8A', open_=3.4); text("9,230만", .95, '#FFE27A', None, (.55, 1, 2.0), ext=.1, emit=.5); text("현실의 7단계", .34, '#FFFFFF', None, (.55, .9, 1.2), emit=.5); Bot((-2.0, -.1, 0), 18, 'happy', 1.1).arm('r', 90+20*p, 12); light(360, .5); W(0, 6, 1.35)
@shot
def _(p):
    dark('#B9C2CE', '#3A4468'); r = random.Random(4)
    for i in range(6): x = (-2.7, -1.7, 1.5, 2.6, -3.3, 3.4)[i]; e = empty(None, (x, .9+.4*(i % 3), 0), (-50-10*(i % 2), 0, r.uniform(-25, 25))); box((1.1, .1, 1.7), ('#CFEAF0', '#F4D7DF', '#DDF0CF')[i % 3], e, (0, 0, .85), bev=.02); box((.55, .1, .55), '#FFFFFF', e, (0, -.05, 1.1), bev=.03); box((.45, .1, .45), '#A9DDF0', e, (0, -.07, 1.1), bev=.01)
    for x in (-1.5, 1.35): box((.5, .6, .35), '#FFFFFF', None, (x, -.3, .22), bev=.12); box((.5, .25, .6), '#FFFFFF', None, (x, .05, .6), bev=.08); cyl(.24, .05, '#E9EDF2', None, (x, -.4, .42))
    ganshin((0, -.3, 0), 0, M(p, 'flat')).arm('l', 15, 70+14*p, 50).arm('r', 15, 70+14*p, 50).nod(0, 14-28*p); day(); cam(1.3, -5.4, 2.3, 0, .2, .95)
@shot
def _(p):
    box((20, 10, .1), '#4A505E', None, (0, 0, -.05), bev=0); box((20, .1, 7), '#9AA4B4', None, (0, 2, 3), bev=0, rough=.25); box((3.1, .1, 2.75), '#C9D1DC', None, (.5, 1.2, 1.85), bev=.06, rough=.2)
    for i, t in enumerate(("각본", "틈", "질문자", "설계", "거울", "필터", "아이")): z = .78+.36*i; on = i == (0 if not p else 6); cyl(.15, .1, '#FFE27A' if on else '#FFFFFF', None, (-.55, 1.1, z), (90, 0, 0), emit=1 if on else 0); text(str(i+1), .2, '#CF2127', None, (-.55, 1.03, z)); text(t, .26, '#222222', None, (-.15, 1.13, z), align='LEFT')
    Bot((-1.9, 0, 0), 20, 'happy', 1.1).arm('r', 90+20*p, 10); day(); cam(.3, -6.1, 1.8, -.1, .5, 1.62, 38)
@shot
def _(p):
    room('#F6D77A', '#C98A4B', '#E8622C', 20); cyl(1.0, .9, '#D9B43A', None, (.75, 0, .65), rough=.2); cyl(1.06, .08, '#B8942A', None, (.75, 0, 1.12)); cyl(.93, .05, '#D8502A', None, (.75, 0, 1.14)); [box((.35, .12, .12), '#B8942A', None, (.75+k*1.15, 0, .95), bev=.03) for k in (-1, 1)]; cyl(.8, .2, '#3C6BD0', None, (.75, 0, .1))
    r = random.Random(2); [cyl(.028, .5, '#FFE27A', None, (.75+r.uniform(-.6, .6), r.uniform(-.6, .4), 1.19), (90, 0, r.randint(0, 180))) for _ in range(26)]; cyl(.28, .05, '#FFFFFF', None, (.75, -.35, 1.22)); ball(.13, '#F5A623', None, (.75, -.35, 1.24)); [ball(.14+.03*i, '#FFFFFF', None, (.3+.45*(i % 3), .2, 1.55+.25*i+.1*p)) for i in range(5)]
    ganshin((-1.2, -.1, 0), 30, M(p, 'flat')).arm('r', 70, 10, 20+20*p).arm('l', 10, 46, 100); day(); cam(-.5, -5.2, 2.2, -.1, 0, 1.15)
@shot
def _(p):
    room('#DCE8F5', '#B98A58', '#4FA3E0', 20); box((3.5, .1, 1.9), '#8A5A34', None, (.6, 1.6, 2.0), bev=.03); box((3.3, .1, 1.7), '#1F5A43', None, (.6, 1.56, 2.0), bev=.01); text("과학", .46, '#FFFFFF', None, (-.2, 1.48, 2.3), emit=.3); [line(-.7, 1.98, .3, 2.62, 1.44, '#FF5A4A', .07), line(-.7, 2.62, .3, 1.98, 1.44, '#FF5A4A', .07)]
    text("한 사람의", .3, '#FFE27A', None, (1.4, 1.48, 2.42), emit=.3); text("모델", .46, '#FFE27A', None, (1.4, 1.48, 1.95), emit=.3); text("(과학 아님)", .17, '#FFFFFF', None, (1.4, 1.48, 1.5), emit=.3); Bot((-1.9, 0, 0), 18, 'flat', 1.15).arm('r', 95+15*p, 10); day(); cam(.2, -5.7, 1.5, -.1, .5, 1.45)
@shot
def _(p):
    dark('#1B1830', '#2A1F4A'); box((1.7, 7, .3), '#F4F4FA', None, (0, 0, .12), bev=.03, emit=.25); [ball(.05, '#FFE27A', None, (k*.95, -2.6+.5*i, .25), emit=5) for i in range(11) for k in (-1, 1)]; [text("모델", .7, '#FF6FA5', None, (k*2.3, 2.6, 3.0), emit=1.2, ext=.04) for k in (-1, 1)]
    for k in (-1, 1):
        for i in range(3): x = k*(1.7+.5*(i % 2)); y = -.6+.9*i; box((.35, .3, .3), '#15171B', None, (x, y, .9+.1*i), bev=.05); cyl(.1, .2, '#8B95A8', None, (x-k*.2, y, .9+.1*i), (0, 90, 0)); ball(.11, '#FFFFFF', None, (x-k*.05, y-.1, 1.18+.1*i), emit=9 if (i+p) % 2 else .5); cyl(.02, .8, '#8B95A8', None, (x, y, .4))
    g = ganshin((0, -.4-.3*p, .28), 10-20*p, 'grin'); g.arm('l', -24 if p else 30, 14, 10).arm('r', 14, 48, 100).nod(8, 0, 8); g.body.rotation_euler.y = R(7-14*p); light(260, .35); spot(0, 500); cam(0, -5.6, .95, 0, 0, 1.45, 36)
# ---------- 4. 1층 각본 ----------
@shot
def _(p): resto(); elev(0, 1.4, "1", .5+.5*p); ganshin((-.05, 0, 0), 0, M(p)).arm('r', 20, 80+12*p, 10).arm('l', 15, 46, 100); post(1.9, "각본", '#F2C230', '#CF2127', 1.5, .36, 1.2, .6, 0, 0); day(); W(.2, 6.2, 1.5, 1.6)
@shot
def _(p):
    resto(); table(-.3, '#5A2A1E'); g = ganshin((-.35, .55, .1), 0, M(p, 'flat')); g.arm('r', 90, 10, 95+8*p).arm('l', 40, 0, 40); cyl(.03, .3, '#FFFFFF', None, (.7, -.3, .95)); box((.5, .03, .6), '#FFF8E6', None, (.95, -.4, 1.1), (-8, 0, -10), bev=.01); text("짬뽕", .17, '#CF2127', None, (.95, -.43, 1.12), (82, 0, -10))
    box((.9, .6, .08), '#8A5A34', None, (2.15, 1.5, .7)); cyl(.05, .7, '#6B4327', None, (2.15, 1.5, .35)); gorilla((2.2, 2.05, 0), -12, s=.78).arm('r', 50, 0, 60+10*p); bowl(2.15, 1.4, .74, '#2B1710', .6); day(); cam(.5, -5.6, 1.75, .1, .2, 1.3)
@shot
def _(p):
    resto(); cyl(1.35, .1, '#8A2A1E', None, (0, -.3, .78)); cyl(.55, .06, '#C98A4B', None, (0, -.3, .87)); cyl(.12, .75, '#5A1A12', None, (0, -.3, .38)); [cyl(.1, .16, '#FFFFFF', None, (x, -.75, .91)) for x in (-.7, 0, .7)]
    for i, x in enumerate((-1.45, 0, 1.45)): u = i % 2 == p; g = ganshin((x, .75 if i == 1 else .3, .12), -x*14, 'open' if u else 'flat', top=('#2F7D5B', '#3C5AA0', '#7B4FC9')[i]); g.arm('r', 0, 158 if u else 10, 4); g.root.scale = (.92,)*3
    day(); cam(-.4, -5.7, 1.8, 0, 0, 1.25)
@shot
def _(p): burst('#4A4250', '#5A5162'); g = ganshin((0, 0, 0), 0, 'open' if p else 'flat'); g.nod(-10, 0, 7).arm('r', 60, 0, 110); day(); cam(-.7, -3.1, 1.3, 0, 0, 1.45, 42)
@shot
def _(p):
    room('#E7DCC2', '#9A7B52', '#7A5A3A', 20); box((3.9, .08, 2.1), '#FFFFFF', None, (.55, 1.5, 1.85), bev=.03)
    line(-.8, 1.15, -.8, 2.45, 1.44, '#222222', .09, emit=0); box((.02, .02, 1.7), '#C4C9D2', None, (-.3, 1.44, 1.85), bev=0)
    for x, h, t in ((.35, .8, "가"), (1.15, 1.3, "나"), (1.95, 1.6, "다")): line(x, 1.15, x, 1.15+h, 1.44, '#1E5BD6' if t == "나" and p else '#222222', .09, emit=0); text(t, .22, '#CF2127', None, (x, 1.43, .97))
    Bot((-2.1, -.1, 0), 18, 'happy', 1.1).arm('r', 92+18*p, 10); day(); cam(.3, -5.8, 1.6, -.1, .4, 1.4)
S.append(None)  # 모션그래픽: 애쉬 동조 실험
@shot
def _(p):
    dark('#2B2430', '#3A2F3C'); box((1.9, .8, .8), '#F4F0E6', None, (.7, .5, .4), bev=.04); bowl(.7, .2, .8, '#D8502A', 1.0); box((1.15, .1, 1.35), '#15171B', None, (.7, .9, 1.95), bev=.04); box((.95, .1, 1.1), '#E9EDF2', None, (.7, .86, 1.95), bev=.02); text("故" if 0 else "짬뽕", .34, '#CF2127', None, (.7, .78, 2.1)); text("못 먹음", .18, '#222222', None, (.7, .78, 1.72))
    [(cyl(.02, .5, '#FFFFFF', None, (.7+k*.78, .3, 1.05)), ball(.06, '#FFC04A', None, (.7+k*.78, .3, 1.36+.02*p), emit=5)) for k in (-1, 1)]; [ball(.13, '#FFFFFF', None, (.7+k*(.72+.02*i), .75, 1.65+.28*i)) for k in (-1, 1) for i in range(3)]
    g = ganshin((-1.1, -.2, 0), 40, M(p, 'sad')); g.bow(16+6*p).clasp(0).nod(-14); light(160, .3); spot(.4, 420); W(0, 5.6, 1.2)
@shot
def _(p):
    theater('#4A3A7A', back='#1A1430'); g = ganshin((0, 0, .5+.08*p), 0, M(p, 'flat')); g.root.scale = (.85,)*3; g.arm('l', 10, 105-30*p, 50).arm('r', 10, 75+30*p, 50).nod(0, 0, 10-20*p); box((2.4, .14, .1), '#8A5A34', None, (0, -.1, 2.9), (0, 5-10*p, 0)); 
    for x1, x2, z in ((-1.05, -.75, 1.55), (1.05, .75, 1.55), (0, 0, 2.35)): line(x1*.95, 2.85, x2, z, -.15, '#FFFFFF', .018)
    sign("옆집", .24, .9, .4, '#F2C230', '#222222', None, (-1.75, -.1, 2.55), (0, -6, 0)); sign("점수", .24, .9, .4, '#CF2127', '#FFFFFF', None, (1.75, -.1, 2.55), (0, 6, 0)); light(260, .4); spot(0, 400); cam(-.5, -6.1, 1.3, 0, 0, 1.5)
@shot
def _(p): burst('#E8622C', '#F2A03D'); g = ganshin((0, 0, .05*p), 0, 'open'); g.arm('r', 0, 150+6*p, 4).arm('l', 14, 46, 100); [cyl(.022, .85, '#8A5A34', None, (.78+.1*k, -.1, 2.4), (0, 10*k, 0)) for k in (-1, 1)]; box((.28, .2, .2), '#D98A3A', None, (.78, -.12, 2.86), (10, 20, 0), bev=.06); day(); cam(.9, -6.2, 1.1, .1, 0, 1.68)
@shot
def _(p):
    resto(); table(-.5, '#5A2A1E'); cyl(.7, .08, '#FFFFFF', None, (.1, -.55, .87), r2=.85); r = random.Random(5); [box((.3, .22, .2), '#D98A3A', None, (.1+r.uniform(-.5, .5), -.55+r.uniform(-.25, .25), .98+.1*(i % 3)), (r.randint(0, 40), r.randint(0, 40), i*33), bev=.07) for i in range(14)]
    cyl(.72, .05, '#B8321A', None, (.1, -.55, .93), rough=.08); [cyl(.13, .05, '#B8321A', None, (.1+.42*math.cos(i*1.05), -.6+.24*math.sin(i*1.05), 1.1+.1*(i % 2)), (12, 8, 0), rough=.08) for i in range(6)]; [cyl(.03, .25, '#B8321A', None, (.1+.5*math.cos(i*1.3), -.82+.1*math.sin(i*1.3), 1.0), rough=.08) for i in range(5)]; Bot((0, .55, .28), 0, 'flat', 1.1).arm('r', 20, 30+8*p); day(); cam(.6, -3.9, 2.1, 0, 0, 1.2)
# ---------- 5. 2층 틈 ----------
@shot
def _(p): hall(); crack(.85, 2.3, 1, p); sign("2층 틈", .3, 1.4, .5, '#15171B', '#FFE27A', None, (-1.75, 2.2, 2.75)); g = ganshin((-.45, .2, 0), 70, M(p)); g.bow(6).arm('r', 60, 10, 60); light(120, .3, amb=(.5, .6, 1)); cam(-.2, -5.7, 1.5, -.2, 0, 1.5)
@shot
def _(p):
    box((20, 10, .1), '#7A828E', None, (0, 0, -.05), bev=0); box((20, .1, 7), '#2B3140', None, (0, 4, 3), bev=0); e = empty(None, (.8, 1.4-.5*p, 0), (0, 0, -6)); box((2.9, 2.2, 2.7), '#DDE3EA', e, (0, .6, 1.5), bev=.2); box((2.95, 2.2, .5), '#2F8F6B', e, (0, .58, .6), bev=.1); box((2.3, .1, .95), '#121829', e, (0, -.52, 1.65), bev=.08, rough=.1); box((1.7, .1, .42), '#15171B', e, (0, -.52, 2.42), bev=.03); text("월요일행", .3, '#FF9A3A', e, (0, -.6, 2.42), emit=1.5); [ball(.15, '#FFF6D0', e, (k*1.05, -.52, .75), emit=6) for k in (-1, 1)]
    box((20, 1.6, .25), '#C9CED6', None, (0, -1.1, .05), bev=.02); box((20, .2, .02), '#F2C230', None, (0, -.5, .19), bev=0); g = ganshin((-1.6, -.8, .18), 26, 'flat'); g.nod(-14, 0, 10*p).arm('r', 30, 0, 40); light(330, .45); W(-.1, 6.0, 1.4)
@shot
def _(p):
    subway(); gorilla((2.62, .95, 0), -8, s=.9).arm('l', 10, 8, 20)
    for i, x in enumerate((-2.35, -1.35, -.35, .65)): g = sit(x, .75, .12, 0, 'flat', top=('#3C5AA0', '#CF2127', '#2F7D5B', '#7B4FC9')[i]); g.root.scale = (.9,)*3; g.nod(-14-6*((i+p) % 2), 0, 22); ball(.07+.03*p, '#BFE8FF', g.head, (.08, -.32, .14), rough=.1)
    light(380, .6, (.95, 1, 1)); cam(-.2, -5.6, 1.7, 0, .5, 1.3, 36)
@shot
def _(p):
    box((20, 8, .1), '#6B7280', None, (0, 0, -.05), bev=0); box((20, .1, 6), '#D8DEE6', None, (0, 1.4, 3), bev=0); box((3.9, .12, 2.5), '#8B95A8', None, (.3, 1.32, 1.95), bev=.12); box((3.6, .12, 2.2), '#0E1424', None, (.3, 1.28, 1.95), bev=.1)
    g = ganshin((.6, .95, .55), 0, M(p, 'flat'), top='#5A3A5A', skin='#8FA3C4'); g.root.scale = (.95,)*3; g.arm('r', 85+10*p, 10, 10); [box((.03, .02, 1.6), '#4A6A9A', None, (.3+x, .9 if 0 else 1.2, 2.1), (0, 25, 0), bev=0, emit=.6) for x in (-1.4, -1.25, 1.5)]; light(260, .5, (.8, .9, 1)); cam(-1.3, -3.9, 1.7, .3, .9, 1.72, 40)
@shot
def _(p): subway(); g = ganshin((-.2, -.3, 0), 12, M(p, 'sad')); g.arm('l', 0, 160, 5).nod(0, 0, 10); cyl(.02, .6, '#FFFFFF', None, (-.82, -.3, 2.65)); cyl(.14, .04, '#F2C230', None, (-.82, -.32, 2.3), (90, 0, 0)); [text("?", .5+.1*i, '#F2C230', None, (.65+.35*i, -.4, 1.5+.28*i+.05*p), (90, 12*i, 0), emit=.6, ext=.03) for i in range(3)]; light(380, .55); cam(.5, -3.9, 1.5, .15, 0, 1.5, 36)
@shot
def _(p): hall(); crack(.55, 2.3, 1, p); phone(.75, "", "짧은 영상\n딱 하나만\n더 볼까?", .22, 1.5, 5-10*p, '#7B4FC9'); g = ganshin((-.95, 1.35, 0), 74, M(p)); g.bow(20).arm('l', 84, 0, 0).arm('r', 84, 0, 0); light(260, .4, amb=(.5, .6, 1)); cam(.2, -4.9, 1.5, -.05, .6, 1.4)
# ---------- 6. 3층 질문자 ----------
@shot
def _(p):
    cell(); g = det((0, -.2, 0), 0, M(p)); g.arm('r', 88, -16, 30).arm('l', 14, 46, 100).bow(8); e = empty(None, (.28, -1.0, 1.72), (0, 0, 0)); [box((.12, .06, .09), '#E3B23C', e, (.3*math.cos(R(a)), 0, .3*math.sin(R(a))), (0, -a+90, 0), bev=.02) for a in range(0, 360, 24)]; cyl(.05, .5, '#6B4327', e, (.18, 0, -.5), (0, -18, 0)); cyl(.24, .03, '#FFFFFF', e, (0, .05, 0), (90, 0, 0)); cyl(.12, .03, '#17181C', e, (.05-.1*p, .02, 0), (90, 0, 0)); cyl(.04, .03, '#FFFFFF', e, (.08-.1*p, 0, .04), (90, 0, 0)); sign("3층 질문자", .25, 1.7, .45, '#15171B', '#FFE27A', None, (-1.7, 2.1, 2.45)); light(200, .35); spot(0, 350); cam(-.5, -4.6, 1.5, -.1, 0, 1.45)
@shot
def _(p): cell(); table(-.4, '#5A6478'); g = det((0, .5, 0), 0, 'open'); g.bow(18).arm('r', 50-30*p if p else 120, 10, 20).arm('l', 52, 10, 10); [box((.06, .04, .22), '#FFE27A', None, (.45+.2*k, -.8, 1.05), (0, 30*k, 0), bev=.01, emit=1) for k in (-1, 0, 1) if p]; light(160, .3); spot(0, 450); cam(.9, -4.3, 1.1, 0, .2, 1.4)
@shot
def _(p): cell(); table(-.5, '#5A6478'); g = sus((0, .35, 0), 0, M(p, 'sad')); g.nod(-6, 0, 6*p).arm('l', 40, -10, 60).arm('r', 40, -10, 60); light(90, .2); spot(0, 700); cam(-1.5, -4.0, 2.2, 0, .1, 1.3)
@shot
def _(p): cell(); g = det((-.1, 0, 0), 12, 'open'); g.bow(20+6*p).nod(14).arm('r', 90, 0, 10); light(200, .3); spot(0, 350); cam(.35, -2.6, 1.25, 0, -.25, 1.4, 34)
@shot
def _(p): cell(); g = sus((0, 0, 0), -10, M(p, 'sad')); g.arm('l', 30, 60+14*p, 70).arm('r', 30, 60+14*p, 70).nod(0, 0, -10); s = box((.34, .5, .3), '#8A5A34', None, (1.2, .2, .55)); box((.5, .5, .08), '#8A5A34', None, (1.2, .2, .75)); light(120, .25); spot(0, 600); cam(1.0, -4.0, 1.4, .1, 0, 1.3)
@shot
def _(p):
    cell(); box((3.9, .1, 2.3), '#B98A58', None, (.3, 1.8, 2.0), bev=.04); 
    for x, z, t, c in ((-.85, 2.1, "회사", '#FFFFFF'), (1.45, 2.1, "월세", '#F2C230')): sign(t, .32, 1.0, .6, c, '#222222', None, (x, 1.56, z)); ball(.06, '#CF2127', None, (x, 1.5, z+.25))
    for k in (-1, 1): [line(.3+1.15*math.cos(R(a)), 2.1+.75*math.sin(R(a)), .3+1.15*math.cos(R(a+k*14)), 2.1+.75*math.sin(R(a+k*14)), 1.62, '#CF2127', .035) for a in (range(20, 165, 14) if k > 0 else range(-20, -165, -14))]
    for a, x, z in ((-90, .35, 2.86), (90, .25, 1.35)): cyl(.13, .22, '#CF2127', None, (x, 1.6, z), (0, -a, 0), r2=.01)
    g = det((-2.1, .2, 0), 40, 'open' if p else 'flat'); g.arm('r', 60, 20, 110).nod(10, 0, 12*p-6); light(240, .4); cam(.2, -5.4, 1.5, -.2, .6, 1.45)
@shot
def _(p): cell(); box((3.2, .2, 1.8), '#22262E', None, (0, 1.0, 1.75), bev=.05); box((2.9, .2, 1.5), '#8FB4C8', None, (0, .95, 1.75), bev=.02, emit=.3); Bot((0, .55, .9), 0, 'flat', 1.0).arm('r', 10, 10+14*p); [box((.05, .12, 1.6), '#22262E', None, (x, .1, 1.75), bev=.01) for x in (-1.5, 1.5)]; box((3.2, .3, .12), '#22262E', None, (0, .1, .95), bev=.02); light(260, .4); cam(-.8, -3.9, 1.5, 0, .5, 1.55)
# ---------- 7. 4층 설계 ----------
@shot
def _(p):
    blue(); 
    for a in ((-.2, .8, -.2, 2.2), (-.2, 2.2, 2.6, 2.2), (2.6, 2.2, 2.6, .8), (-.2, .8, 2.6, .8), (-.2, 2.2, 1.2, 3.1), (1.2, 3.1, 2.6, 2.2), (.9, .8, .9, 1.6), (.9, 1.6, 1.5, 1.6), (1.5, 1.6, 1.5, .8)): line(*a)
    text("4층 설계", .3, '#FFFFFF', None, (-1.7, 2.6, 2.8), emit=.5); g = ganshin((-1.2, -.1, 0), 22, M(p)); helmet(g); g.arm('r', 95+10*p, 14, 0).arm('l', 20, 30, 70); cyl(.07, .9, '#FFFFFF', None, (-1.75, -.3, 1.05), (0, 70, 0)); day(); W(.2, 6.0, 1.45)
@shot
def _(p):
    room('#DDE3EA', '#7A828E', '#5A6478', 20); box((1.4, .1, 2.2), '#FFF2B0', None, (-1.9, 1.9, 1.1), bev=0, emit=1); box((.9, .1, 2.2), '#58B86B', None, (-2.9, 1.5, 1.1), (0, 0, 60), bev=.02); sign("가입 환영", .28, 1.6, .5, '#58B86B', '#FFFFFF', None, (-1.9, 1.7, 2.55))
    box((1.5, .15, 2.2), '#4A505E', None, (1.5, 1.8, 1.1), bev=.03); [[box((.16, .07, .1), '#C9D1DC', None, (1.5+k*(-.75+.15*i), 1.66, .5+.13*i), (0, -k*41, 0), bev=.03) for i in range(11)] for k in (-1, 1)]; box((.45, .16, .36), '#F2C230', None, (1.5, 1.58, 1.15), bev=.04); cyl(.06, .03, '#222222', None, (1.5, 1.48, 1.17), (90, 0, 0)); sign("해지", .28, 1.1, .5, '#CF2127', '#FFFFFF', None, (1.5, 1.6, 2.55))
    g = ganshin((-.15, .1, 0), 35, M(p, 'sad')); g.bow(10).arm('r', 70+10*p, 20, 10).arm('l', 40, 20, 60); day(); cam(-.3, -5.7, 1.5, -.1, .6, 1.4)
@shot
def _(p):
    burst('#1F7A55', '#2A9468'); box((2.9, .4, 1.3), '#E9EDF2', None, (.6, .5, 1.5), bev=.15); box((1.3, .2, .55), '#F2C230' if p else '#8B95A8', None, (.6, .3, 1.35), bev=.25); ball(.26, '#FFFFFF', None, (.25+.7*p, .12, 1.35)); text("가만있으면 가입", .25, '#222222', None, (.6, .27, 1.88)); [box((.2, .3, .9), '#8B95A8', None, (.6+k*.9, .6, .45)) for k in (-1, 1)]
    Bot((-1.75, -.1, 0), 20, 'happy', 1.15).arm('r', 95, 12); day(); cam(.6, -5.5, 1.3, -.1, 0, 1.2)
S.append(None)  # 모션그래픽: 자동 가입 37% → 86%
@shot
def _(p):
    room('#3D7A5E', '#C79A68', '#2C5A45', 20); r = random.Random(4); [box((.62, .32, .12), '#6FCF8A', None, (r.uniform(-1.9, 1.9), r.uniform(-.9, .6), .06+.12*(i % 3)+.0021*i), (0, 0, r.randint(-40, 40)), bev=.01) for i in range(40)]; [cyl(.13, .03, '#F2C230', None, (r.uniform(-2, 2), r.uniform(-1.2, 0), .42+.05*i % .3), (r.randint(0, 50), 0, 0)) for i in range(12)]
    g = ganshin(mouth=M(p)); g.lie((.8, -.1, .85+.1*p), 90); g.arm('l', 150, 30, 60).arm('r', 150, 30, 60); box((2.3, .9, .3), '#3E6FB0', None, (0, -.1, .52), bev=.12); [box((.45, .02, .22), '#6FCF8A', None, (-1.8+.75*i, -.3, 1.9+.3*(i % 2)-.15*p), (20*i, 25*i, 10), bev=0) for i in range(6)]; day(); cam(-.5, -4.6, 2.3, 0, 0, .95)
@shot
def _(p):
    blue(); [line(-1.3+a, .7, -1.3+a, 2.9) for a in (0, 2.6)]; line(-1.3, 2.9, 1.3, 2.9); line(-1.3, .7, 1.3, .7); text("눕는 자리", .32, '#FFFFFF', None, (-2.1, 2.6, 2.3), emit=.5); text("더 눕는 자리", .32, '#FFFFFF', None, (2.3, 2.6, 2.3), emit=.5); line(1.35, 2.0, 2.1, 2.15, 2.6, '#FFE27A'); line(-1.35, 2.0, -1.8, 2.15, 2.6, '#FFE27A')
    g = ganshin((0, -.5-.2*p, 0), 0, 'open'); g.bow(10).arm('r', 90, 30, 0).arm('l', 20, 60, 70); day(); cam(.8, -4.9, .9, .05, 0, 1.45, 36)
@shot
def _(p): burst('#2C3D63', '#22304F'); b = Bot((0, 0, .1), 0, 'flat', 1.5); b.head.rotation_euler.y = R(5-10*p); day(); cam(.5, -3.2, 2.2, 0, 0, 1.6, 42)
@shot
def _(p):
    room(w=20); box((1.1, .9, 2.25), '#BFE0EA', None, (1.5, 1.0, 1.13), bev=.1, rough=.2); box((1.12, .92, .03), '#8FB4C0', None, (1.5, .99, 1.5), bev=0); [box((.06, .08, .4), '#8B95A8', None, (1.15, .5, z), bev=.02) for z in (1.15, 1.8)]; box((.24, .5, .1), '#222222', None, (1.5, .75, 2.33), (18, 0, 20), bev=.03); [ball(.03, '#CF2127', None, (1.5+.04*i, .6+.1*i, 2.42)) for i in range(2)]
    sofa(-1.1, .7); brush(None, (-1.5, .35, .6), (0, 90, 0), .9); g = ganshin((.35, -.4, 0), 24, M(p)); g.arm('r', 30, 128+8*p, 10).arm('l', 20, 50, 20).nod(12); day(); cam(-.3, -5.7, 1.8, .1, .2, 1.2)
@shot
def _(p): room(w=20); sofa(0, .4); g = ganshin(mouth='open'); g.lie((.75, .05, .75+.4*p), 90); g.arm('l', 60, 50, 20).arm('r', 60, 50, 20); brush(None, (.1, -.15, .62+.2*p), (0, -75, 0), .9); [line(-.5+.35*i, 1.55+.3*p, -.6+.42*i, 1.85+.3*p, -.2, '#FFD93B', .06) for i in range(4)]; day(); cam(.4, -4.6, 1.6, 0, 0, .95)
# ---------- 8. 5층 거울 ----------
@shot
def _(p):
    mroom()
    for x, t in ((-2.3, 24), (0, 0), (2.3, -24)): frame(x, 1.3, turn=t); ganshin((x-.012*t*0, 1.55, .15), -x*6, 'open' if p else 'flat').root.scale = (.95,)*3
    g = ganshin((-1.35, -1.1, 0), 170, 'flat'); g.root.scale = (.8,)*3; g.arm('l', 10, 40, 30).arm('r', 10, 40, 30); light(300, .45, (1, .9, 1)); cam(1.3, -6.2, 2.0, 0, .3, 1.35, 36)
@shot
def _(p): mroom(); frame(.9, .8, 1.7, 2.6); m = ganshin((.9, 1.0, .15), -28, 'open'); m.arm('r', 90+4*p, -6, 0); m.arm('l', 10, 46, 100); g = ganshin((-1.1, -.5, 0), 130, 'open'); g.arm('r', 90+4*p, 0, 0).arm('l', 10, 46, 100); light(300, .45, (1, .9, 1)); cam(-.4, -5.3, 1.6, 0, 0, 1.35)
@shot
def _(p): burst('#4B3B6B', '#5E4A86'); g = ganshin((0, 0, 0), 14, M(p)); g.arm('l', 52, -14, 100).arm('r', 46, -14, 100).nod(14+4*p, -12); day(); cam(.6, -3.5, 1.1, 0, 0, 1.4, 38)
@shot
def _(p):
    mroom(); frame(.95, .7, 2.9, 2.6); Bot((1.9, .9, .15), -50, 'happy', .95); m = ganshin((.45, .85, .15), 74, 'grin'); m.root.scale = (.95,)*3; m.bow(62+14*p).arm('l', 120, 0, 0).arm('r', 120, 0, 0)
    g = ganshin((-1.7, -.5, 0), 26, M(p, 'flat')); g.arm('r', 88, 0, 0).arm('l', 10, 46, 100); light(320, .5, (1, .9, 1)); cam(0, -5.6, 1.6, -.05, 0, 1.35)
@shot
def _(p): mroom(); frame(0, .3, 1.6, 2.1, c='#E3B23C'); Bot((.1*p, .1, .35), 0, 'flat', 1.15).arm('l', 20, 40).arm('r', 20, 40+10*p); light(320, .5, (1, .9, 1)); cam(-1.0, -4.3, 1.5, 0, 0, 1.3)
# ---------- 9. 6층 필터 ----------
@shot
def _(p): park(); glasses(.35, .9, 1.75, 1.05); g = ganshin((-1.3, -.8, 0), 30, M(p)); g.arm('r', 80+14*p, 20, 0).nod(10); g.root.scale = (.85,)*3; light(480, .75); cam(.2, -6.3, 1.6, .05, 0, 1.55)
@shot
def _(p): street(p); g = ganshin((.1, -.6, 0), 0, M(p)); g.arm('l', 40, 40, 60).arm('r', 40, 40, 60).nod(0, 20-40*p); [box((.24, .05, .2), '#F5A623', g.head, (k*.14, -.285, .32), bev=.05, emit=.5) for k in (-1, 1)]; light(420, .65, (1, .9, .7)); W(0, 6.3, 1.45)
@shot
def _(p):
    room('#C9B38A', '#D9924E', '#8A5A34', 20); cyl(.9, .01, '#CF2127', None, (.5, -.1, .006)); 
    for i, (x, y) in enumerate(((-.55, .1), (1.75, .1), (.6, 1.3))): g = ganshin((x, y, 0), (30, -30, 0)[i], 'grin', top='#F4F4FA' if i != 2 else '#2B2E38'); g.root.scale = (.82,)*3; g.arm('l', 72, -6, 24).arm('r', 72, -6, 24)
    b = ball(.19, '#E8622C', None, (.1+1.0*p, -.35, 1.15+.15*p)); text("패스 몇 번?", .32, '#FFFFFF', None, (.6, 2.45, 2.75), emit=.4); Bot((-2.2, -.4, 0), 20, 'happy', 1.0).arm('r', 80+20*p, 10); day(); cam(0, -6.0, 1.9, -.1, .2, 1.3)
@shot
def _(p): room('#C9B38A', '#D9924E', '#8A5A34', 20); g = gorilla((.75, .95, .25), -8, 'open', 1.25); g.arm('l', 52, -30, 100 if p else 60).arm('r', 52, -30, 60 if p else 100); box((1.5, .9, .25), '#8A5A34', None, (.75, .95, .12)); h = ganshin((-.55, -.4, 0), 8, M(p)); h.arm('l', 10, 46, 100).arm('r', 10, 46, 100).nod(12); day(); cam(-.2, -4.6, 1.4, .1, 0, 1.45)
S.append(None)  # 모션그래픽: 숨은 고릴라 3마리 다시 보기
def ban2(g, n=1): [banana(g.head, (.02, -.04, .9+.1*i), (0, 0, 15+40*i), .75) for i in range(n)]
@shot
def _(p):
    pitch(); e = empty(None, (.45, -.25, 1.15+.05*p), (0, 8-16*p, 0)); box((.45, .45, 1.9), '#F2C230', e, (-.3, 0, .2), bev=.08); box((1.2, .47, .47), '#F2C230', e, (.07, 0, -.61), bev=.08); g = ganshin((-.75, 0, 0), 24, M(p, 'sad')); g.bow(-8).arm('r', 70, -4, 20).arm('l', 60, -20, 30).nod(-4); ban2(g); light(560, .7); W(0, 5.7, 1.25)
@shot
def _(p):
    room('#C9B38A', '#D9924E', '#8A5A34', 20); screen(.6, 1.95, 3.5, 2.0, '#F0E3C4'); [box((.34, .05, 1.9), ('#CF2127', '#E8622C')[p] if i % 2 else ('#B01A20', '#D2521F')[p], None, (-1.0+.34*i+.06, 1.28, 1.95), bev=.05) for i in range(3)]; [box((.34, .05, 1.9), ('#CF2127', '#E8622C')[p] if i % 2 else ('#B01A20', '#D2521F')[p], None, (1.52+.34*i, 1.28, 1.95), bev=.05) for i in range(3)]
    g = gorilla((.65, 1.05, 1.15), 0, s=.62); g.arm('l', 52, -30, 90).arm('r', 52, -30, 90); text("커튼 색은?", .24, '#222222', None, (.6, 1.2, 2.7)); Bot((-2.0, -.2, 0), 18, 'flat', 1.1).arm('r', 90+14*p, 10); day(); cam(.3, -5.7, 1.6, -.1, .4, 1.4)
@shot
def _(p): burst('#2F8F6B', '#39A67D'); g = ganshin((0, 0, 0), 0, M(p, 'sad')); ban2(g); g.nod(0, 26-52*p).arm('l', 30, 50, 80).arm('r', 30, 50, 80); day(); cam(-.3, -3.7, 1.7, 0, 0, 1.6, 38)
@shot
def _(p): burst('#8E1C2A', '#A82637'); g = ganshin((-.35, -.2, 0), 0, 'sad'); ban2(g, 2); g.nod(16); k = gorilla((.72, .1, .1), -40, 'open', 1.1); k.arm('l', 138+8*p, -6, 20).arm('r', 10, 20, 30); day(); cam(.3, -4.9, 1.6, .05, 0, 1.55)
# ---------- 10. 7층 아이 ----------
@shot
def _(p):
    roof(); slide(2.2, 1.7); [post(x, t, c, f, z, .34, 1.2, .55, tl, .9) for x, t, c, f, z, tl in ((-1.75, "낙타", '#C98A4B', '#FFFFFF', 1.35, -4), (-.3, "사자", '#F28A2E', '#FFFFFF', 1.85, 3), (1.15, "아이", '#FFFFFF', '#CF2127', 2.4, -3))]; g = ganshin((-.9, -.7, 0), 14, M(p)); g.arm('r', 10, 120+12*p, 10); g.root.scale = (.85,)*3; light(480, .75); cam(-.3, -6.1, 1.6, 0, 0, 1.45)
@shot
def _(p):
    box((20, 10, .1), '#E3BC74', None, (0, 0, -.05), bev=0); box((20, .1, 9), '#F7C98A', None, (0, 3.5, 4), bev=0, emit=.3); [cyl(1.6, 1.2, '#D9AC60', None, (x, 2.8, .5), r2=.05, seg=4) for x in (-3, 0, 3.2)]
    g = ganshin((-1.25, 0, 0), 20, 'sad', top='#B98A58'); g.bow(12); g.root.scale = (.82,)*3; [ball(.3, '#B98A58', g.body, (k*.22, .3, .6)) for k in (-1, 1)]; [box((.8-.08*i, .6, .33), ('#8A5A34', '#3C5AA0', '#CF2127')[i], g.body, (.03*i, .25, 1.5+.34*i), (0, 6*(-1)**i, 0), bev=.04) for i in range(3)]; [text(t, .2, '#FFFFFF', g.body, (.03*i, -.07, 1.5+.34*i)) for i, t in enumerate(("숙제", "야근", "효도"))]; [box((.12, .05, .2), '#B98A58', g.head, (k*.3, 0, .62), bev=.03) for k in (-1, 1)]
    l = ganshin((1.2, -.1, .06*p), -14, 'open', top='#E8A23A'); [box((.3, .2, .3), '#B5581E', l.head, (.42*math.cos(R(a)), .12, .3+.42*math.sin(R(a))), (0, -a, 0), bev=.08) for a in range(0, 360, 30)]; l.arm('l', 40, 90, 60).arm('r', 40, 90, 60); text("싫어!", .42, '#CF2127', None, (1.3, .4, 2.75), (90, 6, 0), ext=.04); light(480, .7, (1, .92, .8)); cam(.2, -6.1, 1.5, 0, 0, 1.5)
@shot
def _(p): roof(); slide(-.9, .5); x = -.05+.7*p; g = ganshin((x+.1, .3, .72-.55*p), 62, 'open'); g.bow(-24); g.arm('l', 20, 135, 5).arm('r', 20, 135, 5); g.root.scale = (.9,)*3; light(480, .75); cam(.9, -5.6, 1.5, .2, 0, 1.25)
@shot
def _(p):
    room('#F4D7DF', '#D9A566', '#E0708C', 20); [box((1.5, .9, .5), c, None, (x, .5, .25), bev=.04) for x, c in ((-.3, '#3C5AA0'), (1.7, '#F2C230'))]; e = spag(-.3, .5, .7, 10+6*p); e.location.z = .5; f = spag(1.7, .5, 1.75); f.location.z = .5; text("경영대 졸업생", .2, '#FFFFFF', None, (-.3, .02, .27)); text("유치원 졸업생", .2, '#222222', None, (1.7, .02, .27)); Bot((-2.1, 0, 0), 18, 'happy', 1.05).arm('r', 85+20*p, 10); day(); cam(.2, -6.0, 1.7, -.1, .3, 1.35)
@shot
def _(p):
    room('#C4CCDA', '#7A5A44', '#3C4A6B', 20); table(-.5); cyl(.17, .14, '#FFFFFF', None, (1.0, -.5, .9)); [cyl(.012, .8, '#F4D57A', None, (.75, -.6+.05*i, .85), (0, 90, 8*i)) for i in range(6)]; cz = 2.3+.1*p; cyl(.24, .16, '#F2C230', None, (.05*(1-2*p), -.1, cz), rough=.2); [cyl(.06, .16, '#F2C230', None, (.05*(1-2*p)+.19*math.cos(i*1.26), -.1+.19*math.sin(i*1.26), cz+.14), r2=.005, seg=6) for i in range(5)]
    for k in (-1, 1): g = ganshin((k*.85, .35, 0), -k*34, 'open' if (k > 0) == bool(p) else 'flat', top='#2B2E38' if k > 0 else '#3C5AA0'); g.arm('r' if k < 0 else 'l', 20, 132, 5).arm('l' if k < 0 else 'r', 60, 10, 30)
    day(); cam(-.3, -5.0, 1.4, 0, 0, 1.4)
@shot
def _(p): roof(); castle(.65, -.2, .95); g = ganshin((-.95, 0, -.3), 48, M(p)); g.bow(18).arm('r', 74+10*p, -4, 10).arm('l', 50, 10, 30); cyl(.16, .28, '#CF2127', None, (-.2, -.9, .14), r2=.21); cyl(.2, .3, '#1E5BD6', None, (1.9, -.6, .15), r2=.25); light(480, .75); cam(-.5, -5.0, 2.0, 0, 0, .95)
@shot
def _(p): roof(); castle(.7, -.5, 1.0, True); puff(.7, .1, .5, 8, '#EFD9A0', .16); g = ganshin((-.7, 0, .12*p), 10, 'open'); g.arm('l', 0, 150, 4).arm('r', 0, 150, 4); light(480, .75); cam(.5, -5.3, 1.1, 0, 0, 1.3)
@shot
def _(p): roof(); b = Bot((0, 0, .0), 0, 'sad', 1.35); r = random.Random(9); [ball(r.uniform(.06, .13), '#D9A94E', b.head, (r.uniform(-.35, .35), r.uniform(-.2, .1), .63)) for _ in range(12)]; [ball(r.uniform(.15, .3), '#D9A94E', None, (r.uniform(-.8, .8), r.uniform(-.5, 0), .02)) for _ in range(14)]; box((.3, .02, .2), '#CF2127', b.head, (.25, 0, .95), (0, 12*p, 0), bev=0); cyl(.01, .5, '#8A5A34', b.head, (.1, 0, .82)); light(480, .7); cam(-.7, -4.7, 1.5, 0, 0, 1.3)
@shot
def _(p): burst('#4FC3F7', '#7AD3FA'); g = ganshin((0, 0, .06*p), 0, M(p)); sandy(g); g.arm('l', 30, 70, 60).arm('r', 30, 70, 60).nod(8); day(); cam(.5, -3.2, 1.4, 0, 0, 1.45, 38)
# ---------- 11. 마지막 장 ----------
@shot
def _(p): roof(); box((2.4, .6, .1), '#B5723A', None, (0, .2, .52)); box((2.4, .1, .5), '#B5723A', None, (0, .5, .95)); [box((.1, .5, .5), '#3A3A44', None, (k*1.0, .2, .25)) for k in (-1, 1)]; g = gorilla((0, .25, .18), 0, 'open' if p else 'flat', 1.05); box((.95, .55, .3), '#35323C', None, (0, -.1, .75), bev=.1); g.clasp(0 if p else 34); banana(None, (.95, .1, .58), (0, 0, 20), .9); light(480, .75); cam(-.6, -4.4, 1.5, 0, 0, 1.3)
@shot
def _(p): burst('#F2B81F', '#F7CF55'); g = ganshin((0, 0, 0), -8, M(p, 'sad')); sandy(g); [box((.07, .04, .2+.1*p), '#6FC8F0', g.head, (k*.14, -.27, .14-.03*p), bev=.03, emit=.5) for k in (-1, 1)]; g.clasp(0).nod(4); day(); cam(-.3, -3.0, 1.5, 0, 0, 1.5, 40)
@shot
def _(p):
    roof(); g = gorilla((1.5, .5, 0), -22, s=1.05); g.arm('l', 84, 0, 0).arm('r', 84, 0, 0); e = book((.45, -.1, 1.3), (0, 0, 0), .95); text("쓴 사람", .2, '#FFFFFF', None, (.45, -.27, .98)) if 0 else None; box((1.15, .05, .42), '#FFFFFF', e, (0, -.18, -.52), bev=.02); text("쓴 사람 간신", .2, '#CF2127', e, (0, -.22, -.52)); h = ganshin((-1.15, -.2, 0), 34, 'open'); h.bow(12+6*p).arm('r', 60, 40, 60).arm('l', 60, 40, 60); light(480, .75); cam(-.1, -5.0, 1.5, .05, 0, 1.3)
@shot
def _(p):
    dark('#4A3A3A', '#2E2433'); r = random.Random(7)
    for i in range(34): a = r.uniform(0, 1); s = r.choice((-1, 1)); e = empty(None, (s*a*2.7, r.uniform(-.3, .9), r.uniform(.1, 1.1)*(1-a*.75)), (r.randint(-25, 15), r.randint(-25, 25), r.randint(-20, 20))); box((1.0, .02, .6), '#FFF8E6', e, bev=0); text("위와 같음", .19, '#222222', e, (0, -.02, 0))
    for i, (x, z) in enumerate(((-1.9, 2.3), (1.8, 2.45), (-1.1, 2.8), (1.1, 2.9))): e = empty(None, (x, 0, z-.12*p), (0, 14*(-1)**i, 10)); box((1.0, .02, .6), '#FFF8E6', e, bev=0); text("위와 같음", .19, '#222222', e, (0, -.02, 0))
    g = ganshin((0, .1, .55), 0, M(p, 'sad')); g.arm('l', 40, 30, 70).arm('r', 40, 30, 70).nod(-10); light(260, .4); spot(0, 300); cam(.4, -6.0, 1.7, 0, 0, 1.4)
@shot
def _(p): theater(); b = Bot((-1.3, 0, 0), 20, 'happy', 1.25); b.arm('r', 90+6*p, 8); e = page(["내일"], (.65, .2, 1.45), (-3, 0, -6), 1.9, 1.9, .3); [box((1.4, .01, .02), '#C4B8A0', e, (0, -.035, .1-.3*i), bev=0) for i in range(3)]; light(260, .45); spot(0, 400); cam(.3, -5.0, 1.5, -.05, 0, 1.3)
@shot
def _(p): theater(); e = page(["내일"], (.6, .3, 1.6), (-3, 0, 4), 2.4, 1.9, .26); text("양치, 모래성", .3, '#1E5BD6', e, (0, -.05, .15)); text("모레: 위와 같음", .27, '#1E5BD6', e, (0, -.05, -.4)) if p else None; g = ganshin((-1.3, -.3, 0), 50, M(p)); g.arm('r', 86+8*p, 10, 0).arm('l', 10, 46, 100); brush(None, (-.5, -.7, 1.35+.1*p), (0, 58, 0), .7); confetti(20, 5, p); light(280, .5); spot(0, 400); cam(-.3, -5.3, 1.4, -.1, 0, 1.35)
@shot
def _(p): bath(); mirror(1.45); sink(1.45, 1.9); g = ganshin((-.15, 0, 0), 6, 'open' if p else 'flat'); g.arm('l', 0, 150, 4).arm('r', 12, 46, 100); foam(g); brush(None, (-1.0, -.1, 2.0), (0, -12, 0), .8); day(); cam(.5, -3.6, 1.7, -.15, 0, 1.55, 34)
@shot
def _(p):
    theater(open_=1.9-.5*p); sign("3편 · 반복이 나를 만든다".replace(" · ", "  "), .27, 3.5, .6, '#F2C230', '#222222', None, (0, 1.1, 2.72)); b = Bot((-.45, -.4, 0), 0, 'happy', 1.15); b.root.rotation_euler.x = R(6+10*p); b.arm('l', 20, 30).arm('r', 20, 30); g = gorilla((1.15, -.1, 0), -14, s=.85); g.clasp(0 if p else 34); light(300, .5); spot(0, 400); cam(0, -6.3, 1.5, 0, 0, 1.5)


if __name__ == '__main__': main(L)
