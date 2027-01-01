"""4편 컷. 사용: python ep4_shots.py <출력폴더> [w=1280 h=720 spp=12] [only=1,2,5-9] [one=1]"""
from stage import *
from ep4_script import L

# ---- 4편 전용 세트·소품
WD, WD2 = '#8A5A34', '#6B4327'
def closet(x=0, y=.6, open_=70, w=2.0, h=2.75, half=None):
    """장롱. open_ = 문이 열린 각도. half 를 주면 왼쪽 문은 half 만큼만."""
    e = empty(None, (x, y, 0)); box((w, .08, h), '#3A2618', e, (0, .5, h/2), bev=.02)
    for k in (-1, 1): box((.1, 1.1, h), WD2, e, (k*w/2, 0, h/2), bev=.02)
    box((w+.25, 1.2, .14), WD2, e, (0, 0, h+.05)); box((w+.1, 1.1, .12), WD2, e, (0, 0, .06)); cyl(.03, w, '#C9CFD8', e, (0, .05, h-.3), (0, 90, 0))
    for k in (-1, 1):
        a = open_ if k > 0 or half is None else half; d = empty(e, (k*w/2, -.56, .08), (0, 0, k*a)); box((w/2-.02, .07, h-.1), WD, d, (-k*w/4, 0, h/2), bev=.03); box((w/2-.3, .03, h-.6), '#A06C40', d, (-k*w/4, -.045, h/2), bev=.02); ball(.06, '#E3B23C', d, (-k*(w/2-.13), -.1, h/2))
    return e
def clothes(x, y, z, cs=('#1E5BD6', '#F2C230', '#58B86B', '#7B4FC9'), dx=.3):
    for i, c in enumerate(cs): X = x+dx*i; box((.1, .5, 1.1), c, None, (X, y, z-.72), bev=.05); cyl(.012, .22, '#C9CFD8', None, (X, y, z-.08))
def frontdoor(x=0, y=1.4, a=0, c='#2F7D5B', light_=False):
    e = empty(None, (x, y, 0)); box((1.75, .1, 2.85), '#FFF3C4' if light_ else '#15171B', e, (0, .12, 1.42), bev=0, emit=3 if light_ else 0)
    for k in (-1, 1): box((.14, .25, 2.9), '#F4EFE4', e, (k*.87, 0, 1.45), bev=.02)
    box((1.9, .25, .16), '#F4EFE4', e, (0, 0, 2.93), bev=.02); d = empty(e, (-.8, -.05, 0), (0, 0, -a)); box((1.6, .09, 2.8), c, d, (.8, 0, 1.42), bev=.03)
    for z in (.8, 2.0): box((1.1, .03, .75), '#256448', d, (.8, -.05, z), bev=.03)
    ball(.08, '#E3B23C', d, (1.42, -.1, 1.35)); return d
def chicken(x, y, z=0, s=1, note=None):
    e = empty(None, (x, y, z), (0, 0, 8)); e.scale = (s,)*3; box((.9, .7, .5), '#CF2127', e, (0, 0, .25), bev=.03); box((.94, .74, .1), '#FFFFFF', e, (0, 0, .52), bev=.02); text("치킨", .24, '#FFFFFF', e, (0, -.37, .23)); return e
def bubble(t, x, z, w, h, s=.3, y=.6, fg='#222222', c='#FFFFFF', tail=-1, tilt=0):
    e = empty(None, (x, y, z), (0, tilt, 0)); box((w, .08, h), c, e, bev=.04); box((.24, .07, .24), c, e, (tail*w*.25, .0, -h/2), (0, 45, 0), bev=.01); text(t, s, fg, e, (0, -.06, 0)); return e
def think(x, z, r=.5, y=.7):
    for dx, dz, q in ((0, 0, 1), (-.75, -.05, .75), (.75, -.05, .75), (-.35, .3, .75), (.4, .3, .72)): o = ball(r*q, '#FFFFFF', None, (x+dx*r*1.5, y, z+dz*r)); o.scale.y = .35
def bald(x, y, z, s, cut=False):
    """거대한 머리(모자 쓴 간신). cut = 앞이 뚫려 안이 보임."""
    e = empty(None, (x, y, z)); e.scale = (s,)*3; box((1.5, .9 if not cut else .1, 1.35), SKIN, e, (0, .2 if not cut else .5, .7), bev=.08)
    if cut:
        for k in (-1, 1): box((.14, .9, 1.35), SKIN, e, (k*.72, .1, .7), bev=.04)
        box((1.5, .9, .14), SKIN, e, (0, .1, .08), bev=.04); box((1.25, .05, 1.15), '#F29CB0', e, (0, .4, .7), bev=0)
    box((1.7, 1.1, .3), '#15161A', e, (0, .1, 1.5), bev=.06); box((1.2, .8, .5), '#15161A', e, (0, .1, 1.85), bev=.08)
    for k in (-1, 1): box((1.0, .1, .32), '#15161A', e, (k*1.3, .2, 1.55), (0, k*-6, 0), bev=.03)
    return e
def pigeon(x, y, s=1, turn=0, head=0):
    e = empty(None, (x, y, 0), (0, 0, turn)); e.scale = (s,)*3; b = ball(.3, '#8B95A8', e, (0, .05, .42)); b.scale = (.85, 1.25, .9); box((.2, .4, .08), '#5A6478', e, (0, .45, .42), (20, 0, 0), bev=.03)
    cyl(.15, .2, '#4F8A7A', e, (0, -.22, .66), (20, 0, 0), r2=.12); h = empty(e, (0, -.27, .85), (0, 0, head)); ball(.17, '#6F7A90', h); cyl(.05, .16, '#F2A03D', h, (0, -.2, -.02), (90, 0, 0), r2=.005, seg=6)
    for k in (-1, 1): ball(.035, '#F2602B', h, (k*.12, -.11, .04)); cyl(.02, .2, '#F2602B', e, (k*.1, 0, .1)); box((.1, .18, .02), '#F2602B', e, (k*.1, -.05, .01), bev=0)
def plaza():
    for i in range(12):
        for j in range(5): box((1.18, 1.18, .1), '#D8CFBE' if (i+j) % 2 else '#C6BBA6', None, (-6.6+1.2*i, -3+1.2*j, -.05), bev=.01)
    box((20, .1, 9), '#9ADBFF', None, (0, 4.6, 4), bev=0, emit=.25)
    for i, (x, h, c) in enumerate(((-4, 3, '#E59B7A'), (-2.2, 2.2, '#F2D08A'), (.2, 2.7, '#9CC3B2'), (2.3, 2.1, '#E7A9B5'), (4.2, 3.1, '#8FA9D6'))):
        box((1.9, .8, h), c, None, (x, 3.9, h/2), bev=.03)
        for a in (-.5, .5): [box((.35, .05, .4), '#FFF3C4', None, (x+a, 3.48, z), bev=.01) for z in (1.1, 1.8)]
def tripod(x, y, turn=0):
    for a in (90, 210, 330): cyl(.025, 1.35, '#22252B', None, (x+.2*math.cos(R(a)), y+.2*math.sin(R(a)), .62), (math.sin(R(a))*18, -math.cos(R(a))*18, 0))
    e = empty(None, (x, y, 1.5), (0, 0, turn)); box((.34, .06, .6), '#15171B', e, bev=.03); ball(.06, '#4FC3F7', e, (.08, .05, .2), emit=1); return e
def cell():
    """취조실."""
    box((20, 10, .1), '#3C4652', None, (0, 0, -.05), bev=0); box((20, .1, 7), '#55636F', None, (0, 2.6, 3), bev=0); box((20, .12, .5), '#2C343D', None, (0, 2.55, .25), bev=0)
def hang(x=0, y=-.1, z=2.75): cyl(.012, 2, '#15171B', None, (x, y, z+1.1)); cyl(.42, .3, '#2F7D5B', None, (x, y, z), r2=.1); ball(.13, '#FFE9A8', None, (x, y, z-.14), emit=5)
def steel(x=0, y=-.5): box((2.5, .8, .09), '#A7B2BF', None, (x, y, .85), bev=.02); [box((.1, .6, .82), '#6C7784', None, (x+k*1.1, y, .41)) for k in (-1, 1)]
def cop(loc, turn, m): g = ganshin(loc, turn, m, '#2B3E66'); box((.2, .03, .2), '#E3B23C', g.body, (-.2, -.21, .5), (0, 45, 0), bev=.01); return g
def paperball(x, y, z, r=.14, seed=0):
    q = random.Random(seed); box((r*2, r*1.8, r*1.9), '#FFF8E6', None, (x, y, z), (q.randint(0, 90), q.randint(0, 90), q.randint(0, 90)), bev=r*.5)
def bin_(x, y, s=1): cyl(.42*s, 1.0*s, '#7F8FA3', None, (x, y, .5*s), r2=.55*s); cyl(.58*s, .08*s, '#5A6878', None, (x, y, 1.0*s))
def bung(x, y, z, s=1, rot=(0, 0, 0), par=None):
    """붕어빵."""
    e = empty(par, (x, y, z), rot); e.scale = (s,)*3; b = ball(.3, '#D58A35', e); b.scale = (1.25, .45, .8); cyl(.05, .1, '#D58A35', e, (.42, 0, 0), (0, 90, 0)); box((.22, .12, .42), '#C77B2B', e, (.52, 0, 0), (0, 0, 0), bev=.05)
    ball(.04, '#4A2A1A', e, (-.22, -.12, .06)); [box((.03, .03, .2), '#B06A22', e, (-.02+.13*i, -.135+.01*i, 0), (0, 20, 0), bev=.01) for i in range(2)]; return e
def factory():
    box((20, 10, .1), '#8C8F96', None, (0, 0, -.05), bev=0); box((20, .1, 7), '#4C6A80', None, (0, 2.8, 3), bev=0)
    for x in (-3.6, -1.2, 1.2, 3.6): cyl(.12, 7, '#E08A2E', None, (x, 2.5, 3)); 
    cyl(.16, 14, '#C9CFD8', None, (0, 2.4, 2.95), (0, 90, 0))
def bell(p):
    box((20, .1, 9), '#C98F6B', None, (0, .6, 3), bev=0)
    for i in range(9):
        for j in range(8): box((.86, .06, .36), '#B87A56' if (i+j) % 3 else '#D39B78', None, (-3.8+.95*i+(.45 if j % 2 else 0), .53, .2+.42*j), bev=.02)
def porch(c='#CFE0EA'): room(c, '#B9A78C', '#8FA9B8', 20)

# ---- 1. 장롱 속
@shot
def _(p):
    room('#DCD3EA', '#C79A68', '#7B5FA8', 20); closet(0, .6, 72, half=58); clothes(-.75, .75, 2.45, ('#1E5BD6', '#58B86B'), 1.5); g = ganshin((0, .1, .12), 0, M(p, 'flat')); g.bow(10).arm('l', 20, 42, 80).arm('r', 20, 42, 80); day(); camera((.35, -5.2, 1.5), (0, 0, 1.3), 36)
@shot
def _(p):
    dark('#3A2618', '#3A2618'); clothes(-1.75, -.3, 2.95, ('#1E5BD6', '#58B86B', '#CF2127', '#F2C230'), .24); clothes(1.0, -.3, 2.95, ('#7B4FC9', '#F29CB0', '#1FA38A', '#FFFFFF'), .24); cyl(.03, 7, '#C9CFD8', None, (0, -.3, 2.95), (0, 90, 0)); box((1.5, .1, 4), '#FFF3C4', None, (0, 2.7, 1.5), bev=0, emit=1)
    Bot((0, .3, .2), 0, 'flat', 1.5); light(200, .45); camera((0, -3.9, 1.75), (0, 0, 1.7), 40)
@shot
def _(p):
    porch(); frontdoor(-.9, 1.7); g = ganshin((0, 0, 0), 0, M(p, 'sad')); g.root.rotation_euler = (R(84), 0, R(-62)); g.root.location = (.9, .35, .28); g.arm('l', 150, 12, 10).arm('r', 150, 12, 10).nod(62); text("딩동", .36, '#CF2127', None, (.95, 1.5, 1.75+.08*p), (90, -8, 0), emit=.3); day(); camera((-.4, -4.4, 1.5), (0, .4, .95), 36)
@shot
def _(p):
    box((20, 10, .1), '#9AA3AD', None, (0, 0, -.05), bev=0); box((20, .1, 7), '#D9B79A', None, (0, 1.6, 3), bev=0); frontdoor(-.6, 1.45, 0, '#B5322C'); box((1.5, .7, .05), '#7A5A3A', None, (-.6, .8, .03), bev=.01); text("쉿", .2, '#FFF8E6', None, (-.6, .7, .07), (0, 0, 0)); chicken(-.5, .1, .05); Bot((1.1, .3, 0), -16, 'happy', 1.15).arm('l', 60+15*p, 10); light(460, .6); W(.1, 5.2, 1.15)
@shot
def _(p):
    porch('#F3DCC8'); box((1.6, 1.0, .5), '#7A95C9', None, (-2.2, 1.6, .25), bev=.1); g = ganshin((.2, .5, -.25), 0, 'flat'); g.bow(10).arm('r', 120, -24, 40).arm('l', 20, 30, 40).nod(0, 25-50*p); cyl(.2, .34, '#C96A42', None, (.2, -.35, .17), r2=.27)
    for i in range(7): a = -60+20*i; box((.09, .03, .62), '#3FA45A', None, (.2+.25*math.sin(R(a)), -.35, .33+.28*math.cos(R(a))), (0, a, 0), bev=.03)
    day(); W(.1, 5.2, 1.05)
# ---- 2. 내 얘기 같은 글
@shot
def _(p):
    dark('#2B2447', '#1F1A38'); [box((3.4, 1.6, .07), '#6E5BB5', None, (k*1.25, 1.6, 1.55), (0, k*48, 0), bev=.03) for k in (-1, 1)]; phone(.75, "", "내향인이\n퍼스널 브랜드\n만드는 법", .2, .1, 0, '#1E5BD6', 0, .8); g = ganshin((-.75, .1, -.3), 32, M(p, 'flat')); g.arm('r', 60, 0, 40); light(330, .6, (.8, .85, 1), (.7, .7, 1)); spot(.3, 260, (.8, .88, 1)); W(0, 5.4, 1.1)
@shot
def _(p):
    burst('#F7CF55', '#F2B81F'); think(.75, 2.55, .55); text("?", .8+.1*p, '#CF2127', None, (.75, .35, 2.58), ext=.03); g = ganshin((-.95, -.1, 0), 20, M(p)); g.arm('r', 30, 60, 120).arm('l', 10, 48, 90).nod(12); [ball(r, '#FFFFFF', None, (x, .3, z)) for x, z, r in ((-.3, 1.95, .1), (-.12, 2.2, .14))]; day(); W(0, 6.3, 1.5)
@shot
def _(p):
    burst('#8E1C2A', '#A82637'); g = ganshin((0, 0, -.1), 0, 'sad'); g.arm('l', 20, 130, 110).arm('r', 20, 130, 110).bow(8)
    for i, (x, z, a) in enumerate(((-1.95, 2.3, 120), (1.95, 2.3, -120), (-2.05, 1.05, 80), (1.95, 1.05, -80))): e = empty(None, (x, 0, z), (0, a, 0)); cyl(.5, .8, ['#F2C230', '#FFFFFF', '#4FC3F7', '#58B86B'][i], e, (0, 0, .2+.1*((i+p) % 2)), r2=.14); cyl(.13, .35, '#22252B', e, (0, 0, .7)); box((.1, .1, .35), '#22252B', e, (.15, 0, .55))
    for k in (-1, 1): text("뒤처진다!", .26, '#FFFFFF', None, (k*1.0, -.4, 2.75-.1*p), (90, k*10, 0), emit=.4)
    day(); W(0, 6.3, 1.5)
@shot
def _(p):
    plaza(); box((2.7, .8, .9), '#CF2127', None, (.2, -.2, .45), bev=.03); box((2.9, 1, .08), '#FFFFFF', None, (.2, -.2, .93)); Bot((.2, .5, .55), 0, 'happy', 1.05).arm('r', 110+20*p, 20); [cyl(.04, 2.6, '#FFFFFF', None, (.2+k*1.35, .1, 1.3)) for k in (-1, 1)]
    for i in range(7): box((.43, 1.3, .07), '#CF2127' if i % 2 else '#FFFFFF', None, (-1.09+.43*i, -.05, 2.62), (14, 0, 0), bev=.01)
    text("글쓰기 프로그램 팝니다", .2, '#FFFFFF', None, (.2, -.63, .55)); [box((.3, .2, .36), c, None, (x, -.35, 1.14), bev=.02) for x, c in ((-.85, '#1E5BD6'), (1.15, '#F2C230'), (-.5, '#58B86B'))]; light(520, .7); W(.2, 6, 1.3)
@shot
def _(p):
    room('#F2D9A8', '#8A5A34', '#B5322C', 20); table(-.5, '#B98550'); sign("국밥", .4, 1.3, .6, '#CF2127', '#FFFFFF', None, (-1.75, 2.3, 2.0)); sign("7,000원", .22, 1.1, .4, '#FFFFFF', '#222222', None, (1.75, 2.3, 2.1)); g = ganshin((0, .35, .1), 0, M(p)); g.arm('r', 72+14*p, -6, 50).arm('l', 50, -10, 40)
    cyl(.3, .24, '#2A2A2E', None, (-.05, -.55, .95), r2=.42); cyl(.38, .03, '#F4E6CF', None, (-.05, -.55, 1.06)); [cyl(.05, .03, '#58B86B', None, (-.05+.18*math.cos(i*2), -.55+.15*math.sin(i*2), 1.09)) for i in range(5)]; cyl(.2, .16, '#FFFFFF', None, (.75, -.55, .92), r2=.26); ball(.2, '#FFFFFF', None, (.75, -.55, .99)); [ball(.1+.03*i, '#FFFFFF', None, (-.62+.1*(i % 2), -.3, 1.3+.28*i+.08*p)) for i in range(2)]; cyl(.02, .4, '#D8DEE6', g.arms['r'][1], (0, -.12, -.42), (70, 0, 0)); day(); camera((.5, -3.9, 2.1), (0, 0, 1.3), 36)
# ---- 3. 로고만 3주
def logo(par, loc, s=1, rot=(0, 0, 0)): e = empty(par, loc, rot); e.scale = (s,)*3; cyl(.5, .05, '#CF2127', e, (0, 0, 0), (90, 0, 0)); cyl(.42, .06, '#F2C230', e, (0, -.01, 0), (90, 0, 0)); text("간", .5, '#1D3A78', e, (0, -.06, 0)); return e
@shot
def _(p):
    room('#E9EFEA', '#B98550', None, 20); [box((.09, .09, 2.5), WD, None, (.95+k*.5, .35, 1.2), (0, k*-8, 0)) for k in (-1, 1)]; box((1.7, .07, 1.5), '#FFFFFF', None, (.95, .15, 1.65), bev=.02); logo(None, (.95, .08, 1.65), 1.2); [box((.5, .05, .5), c, None, (x, 2.5, z), bev=.02) for x, z, c in ((-2.4, 2.3, '#F29CB0'), (-1.7, 1.6, '#8FD3F5'), (2.7, 2.2, '#8CEBCB'))]
    g = ganshin((-.9, 0, 0), 26, M(p)); g.arm('r', 88+10*p, 0, 0).arm('l', 50, 20, 70); cyl(.025, .6, WD, g.arms['r'][1], (0, -.15, -.45), (60, 0, 0)); box((.5, .34, .04), '#C79A68', g.arms['l'][1], (0, -.15, -.45), (20, 0, 0), bev=.1); day(); W(.05, 5.7, 1.25)
@shot
def _(p):
    burst('#1FA38A', '#2DBBA0'); Bot((0, .2, .1), 0, 'flat', 1.45)
    for x, c, h in ((-1.5, '#CF2127', .7), (-1.05, '#F2C230', .5), (1.15, '#1E5BD6', .8), (1.65, '#7B4FC9', .55)): cyl(.25, h, '#E9EDF2', None, (x, -.3, h/2+.3)); cyl(.26, .1, c, None, (x, -.3, h+.3)); box((.1, .05, .3), c, None, (x+.1, -.54, h+.12), bev=.02)
    day(); camera((0, -4, 1.7), (0, 0, 1.3), 40)
@shot
def _(p):
    room('#F6C9B0', '#C7875A', '#C2436B', 20); r = random.Random(4); g = ganshin((0, .3, -.25), 0, M(p)); g.arm('l', 20, 118+10*p, 20).arm('r', 20, 118-10*p, 20); logo(g.head, (0, -.4, .95), .01)
    for i in range(150): a = r.uniform(-1, 1); z = r.uniform(.03, 1.0)*(1-a*a); c = r.choice(['#FFFFFF', '#FFF8E6', '#FFFFFF', '#F2C230']); e = empty(None, (a*2.6, r.uniform(-.75, .05), z), (r.randint(-40, 40), r.randint(-30, 30), r.randint(-50, 50))); box((.46, .02, .28), c, e, bev=0); text("간신", .11, '#CF2127', e, (0, -.015, 0), ext=.002)
    day(); W(0, 5.6, 1.15)
@shot
def _(p):
    room('#CBD7E6', '#7C8797', '#3C5AA0', 20)
    for k in (-1, 1): g = ganshin((k*1.25, 0, 0), k*-82, 'open' if (k > 0) == bool(p) else 'grin'); g.bow(24+6*p).arm('l', 62, -6, 10).arm('r', 62, -6, 10); e = empty(None, (k*.24, -.1, .98), (0, 0, k*6)); box((.4, .03, .26), '#FFFFFF' if k < 0 else '#F2C230', e, bev=.01); text("간신", .13, '#CF2127', e, (0, -.025, 0))
    day(); camera((0, -5.2, 1.5), (0, 0, 1.15), 38)
@shot
def _(p):
    dark('#4B2C5E', '#5E3A75'); bald(.55, .5, .05, 1.45, True); g = ganshin((.55, .35, .3), 0, 'grin'); g.root.scale = (.62,)*3; g.arm('r', 0, 130+20*p, 10); Bot((-1.9, 0, 0), 20, 'happy', 1.05).arm('r', 85, 10); light(360, .5); W(-.05, 7.0, 1.5)
@shot
def _(p): burst('#5A6478', '#6B768B'); g = ganshin((-.1, 0, 0), 14, M(p, 'flat')); g.arm('l', -35, 14, 20).arm('r', -35, 14, 20).bow(8); logo(None, (.62, .35, .95), .95, (0, 18, 0)); logo(None, (.62, .35, .95), .01); day(); camera((.9, -4.0, 1.5), (.1, 0, 1.3), 38)
@shot
def _(p):
    burst('#22304F', '#2C3D63'); Bot((0, 0, 0), 0, 'happy', 1.25)
    for k in (-1, 1): e = empty(None, (k*(.13 if p else .5), 0, 2.45), (0, k*(4 if p else 16), 0)); box((.2, .42, .52), SKIN, e, bev=.07); [box((.15, .09, .34), SKIN, e, (0, -.16+.11*i, .38), bev=.04) for i in range(4)]; box((.24, .48, .25), '#CF2127', e, (0, 0, -.35), bev=.04)
    [box((.06, .05, .3), '#FFE27A', None, (.95*math.sin(R(a)), 0, 2.5+.75*math.cos(R(a))), (0, a, 0), emit=1) for a in (-95, -60, 60, 95)]; day(); W(0, 6.3, 1.5)
@shot
def _(p): dark('#5A3A10', '#7A5218'); g = ganshin((0, 0, 0), 0, M(p, 'sad')); g.arm('l', 62, 4, 88).arm('r', 62, 4, 88).nod(-16); light(150, .3, (1, .9, .7)); spot(0, 620, (1, .88, .55)); camera((0, -3.9, 2.3), (0, 0, 1.4), 38)
# ---- 4. 비둘기 앞 공연
@shot
def _(p): plaza(); g = ganshin((-.3, .5, .12*p), 10, 'open'); g.arm('l', 10, 150 if p else 60, 20).arm('r', 10, 60 if p else 150, 20).nod(0, 0, 14-28*p); g.body.rotation_euler.y = R(10-20*p); tripod(1.35, -.7, 30); light(540, .7); W(.2, 6, 1.15)
@shot
def _(p): plaza(); g = ganshin((-.1, 1.4, 0), 0, 'grin'); g.arm('l', 0, 100, 60).arm('r', 0, 100, -40); g.root.scale = (.95,)*3; pigeon(1.15, -1.1, 1.35, 150, 35-70*p); light(540, .7); camera((.6, -4.3, 1.15), (.2, 0, 1.15), 34)
@shot
def _(p):
    park(); box((2.5, .6, .1), WD, None, (.2, .5, .55)); box((2.5, .1, .5), WD, None, (.2, .8, 1.0)); [box((.1, .5, .55), '#22252B', None, (.2+k*1.05, .5, .27)) for k in (-1, 1)]; Bot((-.3, .35, .6), 8, 'happy', 1.1).arm('r', 70, 10); box((.7, .1, .5), '#FFF8E6', None, (.75, .4, .86), (-20, 0, -8), bev=.02); text("글", .32, '#CF2127', None, (.77, .32, .88), (70, 0, -8)); pigeon(1.9, -.4, .9, -40, 20*p); light(520, .8); W(.2, 5.6, 1.15)
@shot
def _(p):
    plaza(); g = ganshin((0, .2, -.5), 0, 'open' if p else 'sad'); g.arm('l', 10, 80, 10).arm('r', 10, 80, 10)
    for k in (-1, 1): box((1.15, .3, .26), '#22252B', None, (k*.75, .2, .14), bev=.05); box((.14, .32, .38), '#15171B', None, (k*1.38, .15, .2), bev=.04)
    text("찌익", .34, '#CF2127', None, (1.3, -.1, 1.0+.1*p), (90, -14, 0), emit=.3); light(540, .7); W(0, 5.4, .95)
@shot
def _(p): dark('#08090F', '#0B0D16'); table(-.4, '#2A2230'); e = empty(None, (.8, -.35, .85), (0, 0, 205)); box((.9, .6, .05), '#3A404C', e); box((.9, .05, .62), '#3A404C', e, (0, -.3, .32)); box((.84, .02, .56), '#BFE3FF', e, (0, -.265, .32), bev=0, emit=3); Bot((-.45, .5, .35), 14, 'happy', 1.15).arm('r', 60+14*p, 0); light(75, .2, amb=(.5, .6, 1)); spot(.2, 190, (.6, .8, 1)); W(.1, 5.2, 1.25)
@shot
def _(p):
    dark('#12141F', '#171A29'); sofa(-.75, .5, '#2C3A5E'); g = ganshin(mouth='sad' if p else 'flat'); g.lie((-.1, .15, .68), 90); g.root.rotation_euler = (R(-90), 0, R(-90)); g.root.location = (-1.5, .15, .68); g.arm('r', 172+6*p, 10, 0).arm('l', 20, 20, 30); box((.5, .06, .7), '#F4EFE4', None, (1.75, 2.5, 1.55), bev=.03); box((.2, .08, .34), '#FFE27A', None, (1.75, 2.45, 1.55), bev=.02, emit=1.2); text("불", .2, '#FFE27A', None, (1.75, 2.44, 2.1), emit=1); light(330, .8, amb=(.55, .65, 1)); W(.1, 5.8, 1.05)
@shot
def _(p):
    box((20, 12, .1), '#9CCB8A', None, (0, 0, -.05), bev=0); box((20, .1, 9), '#BFE6FF', None, (0, 4, 4), bev=0, emit=.25); box((1.9, 1.2, 2.5), '#F4EFE4', None, (.9, 1, 1.25), bev=.04); box((2.1, 1.4, .14), '#1E5BD6', None, (.9, 1, 2.55)); box((1.2, .05, .75), '#4A90D9', None, (.9, .38, 1.75), bev=.02); box((.65, .05, 1.1), WD, None, (.9, .38, .58), bev=.02)
    sign("1인 회사", .28, 1.5, .45, '#1E5BD6', '#FFFFFF', None, (.9, .3, 2.2)); text("직원 1명", .2, '#FFFFFF', None, (.9, .33, 1.72)); Bot((-1.3, -.1, 0), 20, 'happy', 1.15).arm('r', 95+15*p, 10); tree(2.9, 1.6, 1.3); light(520, .75); W(0, 6.1, 1.3)
@shot
def _(p):
    room('#4B4F66', '#5A3F30', None, 20); table(-.3, '#7A4E2E'); g = ganshin((-1.35, .5, .05), 40, M(p, 'flat')); g.arm('r', 60, 0, 60).arm('l', 40, 0, 40); b = ball(.72, '#17181C', None, (1.2, .55, 1.3)); b.scale = (1, .8, 1.1); [ball(.1, '#FFFFFF', None, (1.0+k*.17, -.02, 1.55)) for k in (-1, 1)]; [ball(.045, '#17181C', None, (.97+k*.17, -.12, 1.55)) for k in (-1, 1)]; text("죄책감", .24, '#FFFFFF', None, (1.1, -.12, 1.18), emit=.4)
    cyl(.05, .3, '#FFFFFF', None, (-.1, -.3, 1.0)); ball(.06, '#FFB03A', None, (-.1, -.3, 1.2+.02*p), emit=8); [cyl(.22, .03, '#FFFFFF', None, (x, -.45, .85)) for x in (-.8, .65)]; light(200, .35, (1, .85, .7)); W(0, 5.6, 1.15)
@shot
def _(p):
    room('#9A9DA3', '#7F8287', '#8B8E94', 20); g = Man((0, 0, 0), 0, top='#8D9096', legs='#5B5E63', robe=False, hair=False, mouth=M(p, 'flat'), skin='#B9BBBE'); g.arm('l', 0, 6, 4).arm('r', 0, 6, 4); box((.64, .56, .17), '#5B5E63', g.head, (0, 0, .57), bev=.04); box((.46, .4, .3), '#5B5E63', g.head, (0, .06, .76), bev=.04); [box((.4, .05, .15), '#5B5E63', g.head, (x*.5, .1, .62), (0, x*-6, 0), bev=.02) for x in (-1, 1)]
    sign("특징 없음", .24, 1.3, .42, '#C4C6CA', '#4A4C50', None, (1.45, .4, 1.4)); cyl(.03, 1.2, '#6B6E73', None, (1.45, .45, .6)); light(380, .6, (1, 1, 1), (1, 1, 1)); W(.3, 5.8, 1.2)
def ring():
    dark('#22304F', '#1A1E30'); box((5.2, 3.2, .3), '#E9EDF2', None, (0, .4, -.1), bev=.03); [cyl(.09, 1.7, '#CF2127' if k < 0 else '#1E5BD6', None, (k*2.4, 1.8, .85)) for k in (-1, 1)]; [cyl(.03, 4.8, c, None, (0, 1.8, z), (0, 90, 0)) for z, c in ((.6, '#FFFFFF'), (1.0, '#CF2127'), (1.4, '#1E5BD6'))]
@shot
def _(p):
    ring(); b = Bot((0, .2, .05), 0, 'happy', 1.35); b.arm('l', 100, -10).arm('r', 70+40*p, -10); [ball(.24, '#CF2127', b.arms[k][0], (0, -.02, -.42)) for k in 'lr']; light(280, .4); spot(0, 300); camera((0, -4.2, .9), (0, 0, 1.25), 38)
@shot
def _(p):
    ring(); g = ganshin(mouth='sad' if p else 'open'); g.lie((.9, .1, .28), 90); g.arm('l', 10, 80, 10).arm('r', 10, 80, 10); [ball(.09, '#FFE27A', None, (-.95+.42*math.cos(R(a+30*p)), .1+.3*math.sin(R(a+30*p)), 1.0), emit=2) for a in range(0, 360, 60)]; text("위로 1승", .3, '#FFE27A', None, (.8, 1.2, 2.15), emit=.8); light(280, .4); spot(0, 300); W(0, 5.6, .95)
# ---- 5. 명언 공장
@shot
def _(p):
    box((20, .1, 12), '#8FD0F5', None, (0, 5, 3), bev=0, emit=.3); ball(.6, '#FFE27A', None, (-2.3, 4.4, 2.9), emit=2); cyl(3.6, 2.4, '#7E8A99', None, (0, 1.2, -.85), r2=.9, seg=7); cyl(1.05, .25, '#FFFFFF', None, (0, 1.2, .3), r2=.9, seg=7); [cyl(1.8, 2.4, '#A8B6C6', None, (x, 3.6, .2), r2=.02, seg=6) for x in (-3.2, 3.3)]
    g = ganshin((-.15, 1.0, .42), 0, 'open'); g.root.scale = (.85,)*3; g.arm('r', 0, 120, 0).arm('l', 10, 48, 100); cyl(.035, 2.0, WD, None, (.75, .9, 1.45)); box((1.5, .04, .6), '#CF2127', None, (1.52, .9, 2.25), (0, 0, 8*p), bev=.01); text("포기하지 마세요", .19, '#FFFFFF', None, (1.52, .84, 2.25), (90, 0, 8*p)); light(480, .7); W(.3, 6.4, 1.3)
@shot
def _(p): burst('#F29A1F', '#F7B347'); box((.62, .5, 2.5), '#CF2127', None, (1.0, .6, 1.3), bev=.06); box((.6, .5, .34), '#CF2127', None, (.66, .6, 2.3), (0, -38, 0), bev=.05); box((1.3, .5, .3), '#CF2127', None, (1.0, .6, .15), bev=.05); text("조회수", .28, '#FFFFFF', None, (1.0, .3, .17)); g = ganshin((-.8, 0, .15*p), 12, 'open'); g.arm('l', 0, 150, 4).arm('r', 0, 150, 4); confetti(40, 5, p); day(); W(.1, 6.2, 1.3)
@shot
def _(p): burst('#22304F', '#2C3D63'); b = Bot((0, .2, .05), 0, 'flat', 1.4); [cyl(r, .06, c, None, (.35, -.62, 1.62), (90, 0, 0), emit=q) for r, c, q in ((.38, '#E3B23C', 0),)]; o = cyl(.31, .07, '#8FE3FF', None, (.35, -.64, 1.62), (90, 0, 0), emit=.9); text("1", .42, '#CF2127', None, (.35, -.7, 1.62)); cyl(.05, .6, WD, None, (.72, -.6, 1.1), (0, -40, 0)); day(); camera((0, -3.9, 1.6), (.1, 0, 1.4), 40)
@shot
def _(p):
    factory(); box((8, .9, .2), '#22252B', None, (0, -.3, .65), bev=.05); [cyl(.12, 1.0, '#C9CFD8', None, (-3.6+.6*i, -.3, .5), (90, 0, 0)) for i in range(13)]
    for i in range(5): e = empty(None, (-2.6+1.3*i+.3*p, -.35, 1.0)); box((1.05, .5, .5), '#F2C230', e, bev=.03); text("포기하지\n마라", .17, '#222222', e, (0, -.27, 0))
    g = ganshin((.35, .75, .3), 0, 'open', '#3C5AA0'); g.arm('l', 10, 115+15*p, 20).arm('r', 10, 115+15*p, 20); box((.7, .6, .16), '#F2C230', g.head, (0, 0, .72), bev=.07) if 0 else None; sign("명언 공장", .28, 1.5, .45, '#CF2127', '#FFFFFF', None, (-1.9, 2.1, 2.3)); light(460, .6); W(0, 6.2, 1.3)
@shot
def _(p):
    factory(); g = ganshin(mouth=M(p, 'flat'), top='#3C5AA0'); g.lie((.9, -.1, .25), 90); g.arm('l', 10, 60, 10).arm('r', 10, 60, 10); r = random.Random(6)
    for i, (x, y, z) in enumerate(((-2.2, .8, .25), (-1.6, 1.1, .25), (-1.9, 1, .75), (1.9, .9, .25), (2.4, 1.2, .25), (2.1, 1, .75))): e = empty(None, (x, y, z), (0, r.randint(-5, 5), r.randint(-12, 12))); box((.55, .5, .48), '#F2C230', e, bev=.03); text("포기", .17, '#222222', e, (0, -.27, 0))
    sign("3일째 휴업", .24, 1.5, .45, '#FFFFFF', '#CF2127', None, (.1, 1.2, 1.45), (0, 5, 0)); light(420, .55); camera((0, -4.3, 2.3), (0, .2, .75), 36)
@shot
def _(p):
    dark('#3A1620', '#5A1E2C')
    for j in range(4):
        for i in range(9): x = -3.2+.8*i; y = -.9+.75*j; box((.6, .14, .6), '#B5322C', None, (x, y+.25, .55+.28*j), bev=.06); box((.6, .45, .12), '#CF2127', None, (x, y, .32+.28*j), bev=.04)
    Bot((0, .5, .75), 0, 'flat', .95).arm('r', 0, 140 if p else 10); light(160, .3); spot(0, 600); camera((.3, -5.2, 2.5), (0, .2, 1.05), 36)
# ---- 6. 취조실
@shot
def _(p): cell(); hang(); steel(); g = cop((0, .4, .1), 0, M(p, 'flat')); g.bow(16).arm('l', 48, 22, 10).arm('r', 48, 22, 10); light(190, .4, amb=(.6, .8, .9)); spot(0, 900, (1, .92, .7), -.9); camera((0, -4.3, 1.5), (0, 0, 1.4), 36)
@shot
def _(p): cell(); steel(0, .1); g = cop((.65, .9, 0), -14, M(p, 'flat')); g.arm('r', 105, 0, 30).arm('l', 30, 20, 60); ganshin((-.85, -1.2, -.2), 156, 'flat'); text("1", .9, '#F2C230', None, (1.9, 2.4, 2.2)); light(210, .45, amb=(.6, .8, .9)); spot(.5, 560, (1, .92, .7)); camera((-.35, -4.6, 1.7), (.1, 0, 1.3), 38)
@shot
def _(p):
    box((20, 10, .1), '#5A6068', None, (0, 0, -.05), bev=0); box((20, .1, 7), '#E4E6E0', None, (0, 1, 3), bev=0)
    for i in range(7): box((20, .03, .02), '#5A6068', None, (0, .93, .4+.4*i), bev=0); text(f"{100+20*i}" if 0 else f"{40*(i+1)}", .16, '#3A3F46', None, (1.6, .9, .5+.4*i))
    g = ganshin((0, .1, 0), 0, M(p)); g.arm('l', 40, -2, 62).arm('r', 40, -2, 62); e = empty(g.body, (0, -.62, .3)); box((1.15, .05, .5), '#15171B', e, bev=.01); text("간신", .2, '#FFFFFF', e, (0, -.04, .1)); text("집에 없음", .13, '#F2C230', e, (0, -.04, -.12)); light(430, .6, (1, 1, 1)); W(0, 5.2, 1.25)
@shot
def _(p): dark('#10141C', '#10141C'); screen(0, 1.75, 4.2, 2.2, '#5E7C8C', 1.2); g = cop((.3, .2, .0), 24, 'flat'); g.arm('l', 10, 48, 100).arm('r', 95+10*p, 0, 20); text("2", .9, '#F2C230', None, (-1.5, 1.05, 2.1), emit=.3); light(40, .12); spot(.3, 160, (.7, .85, 1)); W(0, 5.6, 1.35)
@shot
def _(p):
    cell(); steel(0, -.55); g = ganshin((0, .25, .05), 0, M(p, 'sad')); g.arm('l', 52, -9, 32).arm('r', 52, -9, 32).nod(-22); [cyl(.13, .07, '#D8DEE6', None, (k*.17, -.6, 1.02), (0, 90, 0)) for k in (-1, 1)]; cyl(.02, .3, '#D8DEE6', None, (0, -.6, 1.0), (0, 90, 0)); light(50, .16, amb=(.6, .8, .9)); spot(0, 640, (.8, .9, 1)); camera((0, -3.7, 1.9), (0, 0, 1.35), 38)
@shot
def _(p): cell(); steel(0, -.3); g = cop((-1.2, .2, 0), 62, 'open'); g.arm('r', 82, -4, 0).arm('l', 20, 10, 30); cyl(.24, .62, '#BFE9FF', None, (.05+.06*p, -.25, 1.4), r2=.32, rough=.05); cyl(.27, .06, '#4FC3F7', None, (.05+.06*p, -.25, 1.64)); ganshin((1.35, .2, 0), -50, 'sad').nod(-6); light(230, .45); spot(0, 480, (1, .92, .7)); W(0, 5.5, 1.2)
@shot
def _(p):
    room('#B98F62', '#4A3A30', None, 20); pts = ((-2.0, 2.4, "네"), (-.7, 2.75, "넵"), (.8, 2.5, "네네"), (2.0, 2.75, "넹"), (-1.9, 1.3, "읽음"), (2.1, 1.5, "...?"))
    for x, z, t in pts: sign(t, .24, .72, .5, '#FFFFFF', '#222222', None, (x, 2.45, z), (0, int(x*7) % 9-4, 0)); ball(.05, '#CF2127', None, (x, 2.36, z+.2))
    for (a, b, _), (c, d, _) in zip(pts, pts[1:]+pts[:1]): l = math.hypot(c-a, d-b); cyl(.012, l, '#CF2127', None, ((a+c)/2, 2.34, (b+d)/2), (0, math.degrees(math.atan2(c-a, d-b)), 0), seg=6)
    g = cop((.1, .2, 0), -20, M(p, 'flat')); g.arm('l', 0, 110+10*p, 10).arm('r', 50, 0, 60); box((.3, .05, .4), '#F2C230', g.arms['r'][1], (0, -.14, -.36), (-30, 0, 0), bev=.02); light(260, .4, (1, .9, .75)); W(0, 6.3, 1.5)
@shot
def _(p):
    burst('#A01018', '#CF2127'); g = ganshin((0, -.1, .1*p), 0, 'open'); g.arm('l', 40, 70, 30).arm('r', 40, 70, 30).bow(8); bubble("네", -1.75, 2.35, .9, .7, .42, .6, '#222222', '#FFFFFF', 1, -6); bubble("넵", 1.75, 2.5, .9, .7, .42, .6, '#222222', '#F2C230', -1, 6); bubble("네네", 1.95, 1.2, 1.2, .7, .42, .6, '#FFFFFF', '#22252B', -1, -4); day(); W(0, 6.3, 1.5)
@shot
def _(p): cell(); steel(.3, .1); g = cop((-.2, -.35, .28), 18, M(p)); g.arm('l', 10, 48, 100).arm('r', 60, 10, 60); text("4", .9, '#F2C230', None, (1.7, 2.4, 2.1)); cyl(.12, .2, '#FFFFFF', None, (1.1, 0, 1.0)); light(200, .35, (1, .9, .75)); spot(0, 340, (1, .9, .7)); W(.2, 5.2, 1.35)
@shot
def _(p):
    dark('#2B3350', '#39415F'); [(cyl(.42, .08, '#FFFFFF', None, (x, 1.6, z), (90, 0, 0)), cyl(.46, .06, '#CF2127', None, (x, 1.64, z), (90, 0, 0)), box((.04, .03, .3), '#222222', None, (x+.1*math.sin(R(a)), 1.54, z+.12*math.cos(R(a))), (0, a, 0), bev=0), box((.05, .03, .2), '#222222', None, (x+.07*math.sin(R(a*3)), 1.54, z+.07*math.cos(R(a*3))), (0, a*3, 0), bev=0)) for x, z, a in ((-1.7, 2.3, 20+40*p), (0, 2.85, 110+40*p), (1.7, 2.3, 200+40*p))]
    g = ganshin((0, -.1, -.05), 0, 'sad' if p else 'open'); g.arm('l', 62, -12, 62).arm('r', 62, -12, 62).nod(-14); box((.34, .06, .6), '#15171B', None, (0, -.72, 1.02), (-30, 0, 0), bev=.03); light(260, .4); W(0, 6.0, 1.45)
@shot
def _(p):
    cell(); box((2.2, .06, 2.7), '#FFF8E6', None, (.75, 1.6, 1.65), bev=.02)
    for i in range(7):
        r = .13+.14*i
        for a in range(0, 360, 12):
            if (a*7+i*53) % 100 > 84: continue
            s = math.sin(R(a)); z = 1.65+r*1.25*math.cos(R(a)); x = .75+r*.95*s; box((.05, .03, r*.25+.02), '#22304F', None, (x, 1.55, z), (0, a+90, 0), bev=0)
    g = cop((-1.35, 0, 0), 30, M(p)); g.arm('r', 90+12*p, 0, 10).arm('l', 10, 48, 90); cyl(.16, .3, '#CF2127', g.arms['r'][1], (0, -.05, -.5)); light(240, .4); spot(.5, 360); W(0, 6.1, 1.45)
# ---- 7. 사골
@shot
def _(p):
    room('#6B4327', '#8A5A34', None, 20); [box((6.5, .5, .07), WD, None, (0, 2.1, z)) for z in (.35, 1.2, 2.05, 2.9)]; r = random.Random(9)
    for j, z in enumerate((.4, 1.25, 2.1)):
        for i in range(17): h = r.uniform(.52, .7); box((.27, .36, h), r.choice(['#F2C230', '#FFFFFF', '#4FA3E0', '#58B86B', '#E59B7A']), None, (-2.9+.36*i, 2.05, z+h/2), bev=.02); text("습\n관", .17, '#222222', None, (-2.9+.36*i, 1.85, z+h/2))
    Bot((.2, .2, 0), -6, 'happy', 1.25).arm('r', 120+15*p, 15); light(360, .5, (1, .9, .78)); W(0, 6.0, 1.3)
@shot
def _(p):
    box((20, 12, .1), '#7CCB6B', None, (0, 0, -.05), bev=0); box((20, .1, 9), '#FFD9A8', None, (0, 4, 4), bev=0, emit=.3); bald(.2, .8, 0, 1.15); box((.85, .05, .75), '#FFE9A8', None, (.2, .2, .98), bev=.02, emit=.8); e = empty(None, (.2, .1, .5)); e.scale = (.42,)*3; g = ganshin((.2, .05, .32), 0, M(p)); g.root.scale = (.42,)*3; g.arm('r', 0, 130+25*p, 10); box((1.05, .18, .1), '#FFFFFF', None, (.2, -.02, .58)); box((1.0, .16, .34), SKIN, None, (.2, .1, .36), bev=.02); [box((.1, .1, .95), '#FFFFFF', None, (.2+k*.48, .12, 1.02)) for k in (-1, 1)]
    sign("월세 0원", .26, 1.25, .42, '#F2C230', '#CF2127', None, (-1.75, -.2, .95)); cyl(.04, .8, WD, None, (-1.75, -.15, .4)); tree(2.6, 1.6, 1.2); light(480, .65); W(0, 5.9, 1.25)
S.append(None)  # 모션그래픽: '네' 하나로 글 일곱 개
@shot
def _(p):
    room('#3A2A22', '#5A3F30', None, 20); [box((.5, .4, .3), '#6C7784', None, (.35+.75*math.cos(R(a)), .0+.5*math.sin(R(a)), .15), (0, 0, a), bev=.06) for a in range(0, 360, 45)]; [cyl(.14, .4, c, None, (.35+x, -.3, .3), r2=.02, emit=3) for x, c in ((-.3, '#F2602B'), (0, '#FFB03A'), (.3, '#F2602B'))]; cyl(.7, .6, '#22252B', None, (.35, 0, .68), r2=.95); cyl(1.0, .1, '#3A3F46', None, (.35, 0, 1.0)); cyl(.9, .04, '#FFF8E6', None, (.35, 0, 1.05)); text("네", .55, '#CF2127', None, (.4, -.2, 1.3+.06*p), (70, 8, 0), ext=.05)
    [ball(.12+.04*i, '#FFFFFF', None, (.9+.12*(i % 2), .3, 1.7+.36*i+.1*p)) for i in range(3)]; g = ganshin((-1.15, .2, .12), 42, M(p)); g.arm('r', 74, -6, 20).arm('l', 66, -10, 30); cyl(.035, 1.5, WD, None, (-.3, -.1, 1.45), (0, -38+8*p, 0)); sign("10년째", .22, .9, .36, '#F2C230', '#222222', None, (2.0, 1.8, 2.0)); light(330, .5, (1, .85, .65)); W(0, 5.9, 1.25)
# ---- 8. 붕어빵
def cart(x=0, y=0):
    box((3.0, .9, .85), '#F29A1F', None, (x, y, .5), bev=.03); box((3.15, 1.05, .09), '#C9CFD8', None, (x, y, .96)); [cyl(.25, .1, '#22252B', None, (x+k*1.1, y-.5, .25), (90, 0, 0)) for k in (-1, 1)]; [cyl(.04, 2.0, '#FFFFFF', None, (x+k*1.45, y+.4, 1.9)) for k in (-1, 1)]
    for i in range(8): box((.42, 1.3, .07), '#CF2127' if i % 2 else '#FFFFFF', None, (x-1.47+.42*i, y+.1, 2.92), (10, 0, 0), bev=.01)
    text("붕어빵", .32, '#FFFFFF', None, (x, y-.48, .6))
S.append(None)  # 모션그래픽: 생각 + 틀 = 글
@shot
def _(p):
    dark('#4A5470', '#2E3554'); cart(0, 0); g = ganshin((-.2, .85, .2), 0, M(p), '#58B86B'); g.arm('r', 20, 60+14*p, 110).arm('l', 50, 0, 40); [bung(.55+.3*(i % 3), -.15-.02*i, 1.16+.25*(i//3), .5, (0, -80, 0)) for i in range(5)]; box((.7, .5, .1), '#22252B', None, (-.85, -.1, 1.05)); bung(-.85, -.15, 1.17, .55, (-60, 0, 0)); light(300, .42, (1, .88, .7)); spot(0, 260, (1, .8, .5)); W(0, 6.3, 1.5)
@shot
def _(p):
    dark('#4A5470', '#2E3554'); r = random.Random(3); g = ganshin((0, .1, 0), 0, 'sad' if not p else 'open'); g.arm('l', 62, -4, 40).arm('r', 62, -4, 40); cyl(.3, .26, '#FFFFFF', None, (0, -.75, 1.06), r2=.45); [ball(.09, '#6B2A22', None, (r.uniform(-.28, .28), -.75+r.uniform(-.2, .2), 1.22+r.uniform(0, .08))) for _ in range(26)]
    for k in (-1, 1): [ball(.05, '#8FE3FF', g.head, (k*.15, -.29, .2-.16*i-.06*p), emit=.8) for i in range(3)]
    for i in range(24): ball(.03, '#FFFFFF', None, (r.uniform(-3, 3), r.uniform(.5, 2), r.uniform(.2, 3.1)-.1*p), emit=.6)
    light(260, .4, (1, .88, .7)); C(0, 3.9, 1.3)
@shot
def _(p):
    burst('#1E5BD6', '#3C7BF0'); Bot((-1.5, .1, 0), 18, 'happy', 1.2).arm('r', 100+12*p, 10)
    for i, (x, t, c) in enumerate(((-.05, "버릴 글 1", '#FFFFFF'), (1.0, "버릴 글 2", '#FFFFFF'), (2.05, "그나마", '#F2C230'))): e = empty(None, (x, .4, 1.55+(.2 if i == 2 else 0)), (0, (-6, 4, 0)[i], 0)); box((.95, .04, 1.35), c, e, bev=.01); text(t, .2, '#CF2127' if i == 2 else '#5A6478', e, (0, -.04, .42)); [box((.68-.2*(j == 3), .03, .05), '#8B95A8', e, (-.1*(j == 3), -.03, .15-.17*j), bev=0) for j in range(4)]
    day(); W(.25, 6.2, 1.35)
@shot
def _(p):
    room('#DCE8F5', '#B98550', '#4FA3E0', 20); bin_(0, 0, 1.45); g = ganshin((0, .02, 1.1), 0, 'sad'); g.root.rotation_euler = (R(8), R(180), R(180*0)); g.root.scale = (.84,)*3; g.root.location = (0, 0, 2.62); g.root.rotation_euler = (0, R(180+8*p-4), 0); [paperball(x, y, .14, .15, i) for i, (x, y) in enumerate(((-1.3, -.3), (-1.7, .3), (1.25, -.4), (1.6, .2), (2.1, -.2), (-2.3, -.2)))]; bubble("세 개 다요", 1.55, 1.75, 1.5, .5, .24, .2, '#222222', '#FFFFFF', -1); day(); W(.1, 6.1, 1.35)
@shot
def _(p):
    box((20, 20, .1), '#DCE8F5', None, (0, 0, 5), bev=0)
    for a in range(0, 360, 15): box((.3, .06, 2.4), '#7F8FA3' if (a//15) % 2 else '#6F7F93', None, (1.05*math.cos(R(a)), 1.05*math.sin(R(a)), 1.0), (0, 0, a+90), bev=.02)
    b = Bot((0, .9, 1.9), 0, 'flat', 1.15); b.root.rotation_euler = (R(62), 0, 0); b.root.location = (0, 1.35, 2.75); [paperball(.55*math.cos(i*1.3), .55*math.sin(i*1.3), 1.0+.1*i, .16, i) for i in range(4)]; light(300, .9); camera((0, -.25, .25), (0, .28, 2.6), 24)
@shot
def _(p):
    room('#D6E3CC', '#8A5A34', '#2F7D5B', 20); box((1.7, .8, .5), '#8B5E3C', None, (0, .5, .3), bev=.08); g = ganshin((0, .25, 0), 0, M(p, 'flat')); g.arm('l', 60, 12, 50).arm('r', 60, 12, 50); [box((.26, .06, .08), '#E07B2E', g.head, (k*.13, -.27, .16), (0, k*16, 0), bev=.03) for k in (-1, 1)]; ball(.09, '#F29CB0', g.head, (0, -.3, .26)); box((1.15, .03, .72), '#FFF8E6', None, (0, -.75, .98), (-16, 0, 0), bev=.01); text("간신의 글", .18, '#CF2127', None, (0, -.84, 1.12), (74, 0, 0)); [box((.85, .02, .04), '#8B95A8', None, (0, -.78-.0*i, .93-.12*i), (-16, 0, 0), bev=0) for i in range(3)]
    for i, (t, x, z) in enumerate((("내 얘기?", -1.7, 2.3), ("새롭나?", 1.7, 2.3), ("쉽나?", 1.75, 1.35))): bubble(t, x, z, 1.25, .5, .25, .9, '#222222', '#F2C230' if (i+p) % 2 else '#FFFFFF', -1 if x > 0 else 1)
    day(); W(0, 6.0, 1.3)
# ---- 9. 올리기 버튼
@shot
def _(p):
    box((30, .1, 16), '#5B3B8C', None, (0, 6, 3), bev=0, emit=.3); ball(1.1, '#FFB27A', None, (1.6, 5.5, 2.4), emit=1.2); box((5, 3, 1.4), '#4A3A55', None, (-.2, .6, -.72), bev=.1); cyl(.95, .3, '#D8DEE6', None, (.75, .4, .1)); cyl(.75, .35-.0*p, '#E5232B', None, (.75, .4, .4), rough=.2, emit=.3); text("올리기", .46, '#FFFFFF', None, (.75, .2, .72), (48, 0, 0), emit=.7)
    g = ganshin((-1.1, .2, 0), 48, M(p, 'sad')); g.bow(10).arm('r', 74+4*p, -6, 0).arm('l', 10, 20, 60); light(330, .5, (1, .8, .75)); camera((-.1, -4.7, 2.7), (-.05, .2, .95), 36)
@shot
def _(p):
    room('#DCD3EA', '#C79A68', '#7B5FA8', 20); closet(1.35, .7, 115); clothes(.85, 1.0, 2.5, ('#1E5BD6', '#F2C230'), .9); g = ganshin((-.9, -.1, .75), 90, 'open'); g.root.rotation_euler = (R(68), 0, R(90)); g.root.location = (-1.25, -.25, .75+.1*p); g.arm('l', 160, 10, 0).arm('r', 160, 10, 0).nod(40); [box((.7, .04, .05), '#FFFFFF', None, (-2.3, 0, z), bev=.01, emit=.5) for z in (.6, .95, 1.3)]; day(); W(0, 6.2, 1.25)
@shot
def _(p):
    box((40, 30, .1), '#E6C98F', None, (0, 8, -.05), bev=0); box((40, .1, 14), '#F7DDB0', None, (0, 16, 5), bev=0, emit=.35); b = ball(.28, '#B08A4A', None, (1.5+.5*p, .6, .28)); [cyl(.015, .6, '#8A6A34', None, (1.5+.5*p, .6, .28), (i*36, i*50, 0), seg=5) for i in range(7)]
    g = ganshin((-.3, 1.6, 0), 0, M(p, 'flat')); g.arm('l', 110, -10, 70).nod(0, 30-60*p); g.root.scale = (.8,)*3; light(480, .7, (1, .9, .7)); W(0, 7.6, 1.1, 1.8)
S.append(None)  # 모션그래픽: 조명 효과

@shot
def _(p): park(); g = ganshin((0, .1, .12*p), 0, 'open'); g.arm('l', 0, 110, 0).arm('r', 0, 110, 0).nod(20); [(box((.34, .03, .24), c, None, (x, y, z+.1*p), (20, a, a), bev=.01)) for x, y, z, a, c in ((-1.8, .5, 2.1, 20, '#FFFFFF'), (-1.1, .8, 2.6, -30, '#F2C230'), (1.3, .7, 2.5, 40, '#FFFFFF'), (1.9, .4, 1.8, -15, '#F29CB0'))]; light(560, .8); camera((.9, -4.7, .8), (0, 0, 1.35), 34)
S.append(None)  # 모션그래픽: 숨는 시간 막대
# ---- 10. 이름
S.append(None)  # 모션그래픽: 제임스 클리어

@shot
def _(p): dark('#0E1326', '#0E1326'); phone(0, "", "저만 그런 줄\n알았어요.\n저도 '네'에\n한 시간 떨었어요", .15, .2, 2-4*p, '#1FA38A'); text("댓글 1", .24, '#FFFFFF', None, (0, .03, 2.15), emit=.8); [ball(.05, '#8CEBCB', None, (x, .5, z+.1*p), emit=2) for x, z in ((-1.6, 1.0), (-1.2, 2.1), (1.4, 1.5), (1.8, 2.3), (-2.0, 1.7))]; light(420, .8, (.9, 1, .97)); W(0, 4.9, 1.3)
@shot
def _(p): dark('#0B1020', '#0E1428'); g = ganshin((0, 0, 0), -8, M(p, 'sad')); g.arm('l', 66, -10, 62).arm('r', 66, -10, 62); box((.34, .05, .56), '#15171B', None, (0, -.72, 1.2), (-20, 0, 0), bev=.03); [box((.06, .04, .2), '#8FE3FF', g.head, (k*.14, -.27, .14-.05*p), bev=.03, emit=.6) for k in (-1, 1)]; light(45, .14); l = bpy.data.lights.new("p", 'POINT'); l.energy = 45; l.color = (.5, 1, .9); link(bpy.data.objects.new("p", l), None, (0, -1.3, 1.3)); camera((.3, -3.0, 1.35), (0, 0, 1.5), 40)
@shot
def _(p):
    room('#39415F', '#6B4A33', None, 20); table(-.1); g = ganshin((0, .7, .05), 0, M(p, 'sad')); g.arm('l', 30, 30, 130).arm('r', 30, 30, 130).nod(-8); r = random.Random(11); [paperball((1 if i % 2 else -1)*r.uniform(.9, 2.7), r.uniform(-.9, .6), .13+r.uniform(0, .4), .17, i) for i in range(34)]; [paperball(-.9+.3*i, -.3, .96, .12, i+40) for i in range(2)]; box((.6, .5, .02), '#FFF8E6', None, (.3, -.25, .85), bev=0); text("네", .3, '#CF2127', None, (.3, -.28, .87), (0, 0, 0)); light(240, .35, (1, .88, .7)); W(0, 5.6, 1.15)
@shot
def _(p):
    dark('#151A33', '#10142A'); r = random.Random(12)
    for i in range(37): x, y = -2.9+.58*(i % 11)+.2*(i//11), -.9+.5*(i//11); box((.2, .05, .34), '#15171B', None, (x, y+.2, .45+.2*(i//11)+.08*((i+p) % 2)), bev=.02); box((.16, .02, .29), ['#8FE3FF', '#F2C230', '#FF7AA2'][i % 3], None, (x, y+.17, .45+.2*(i//11)+.08*((i+p) % 2)), bev=0, emit=2)
    Bot((0, 1.5, .6), 0, 'happy', 1.3).arm('l', 0, 120).arm('r', 0, 120); light(230, .4); spot(0, 900, y=-.6); W(0, 6.0, 1.25)
@shot
def _(p):
    plaza(); [cyl(.06, 3.3, '#C9CFD8', None, (k*2.35, .6, 1.65)) for k in (-1, 1)]; box((4.6, .04, 1.5), '#FFFFFF', None, (0, .5, 2.15), (0, 0, 1.5*p), bev=.01); text("문 앞에 두고 가세요 님!", .4, '#CF2127', None, (0, .42, 2.45)); text("오늘 글도 최고예요", .28, '#22304F', None, (0, .42, 1.85)); [pigeon(x, -.2, .9, a, 20*p) for x, a in ((-1.1, 20), (0, -10), (1.1, -25))]; light(540, .7); W(0, 6.3, 1.5)
@shot
def _(p): burst('#7B4FC9', '#8F66D8'); ganshin((0, 0, 0), 0, 'open' if p else 'flat').nod(0, 0, 10*p); day(); camera((0, -2.2, 1.5), (0, 0, 1.53), 40)
@shot
def _(p):
    dark('#22304F', '#1A2440'); screen(.5, 1.7, 3.7, 2.2, '#F4F6FA', 1.4); cyl(.36, .05, '#C9CFD8', None, (-.75, 1.28, 2.2), (90, 0, 0)); ball(.13, '#8B95A8', None, (-.75, 1.2, 2.28)); box((.42, .05, .2), '#8B95A8', None, (-.75, 1.24, 2.04), bev=.08); text("이름", .2, '#8B95A8', None, (-.05, 1.28, 2.42), align='LEFT'); text("문 앞에 두고 가세요", .27, '#CF2127', None, (-.05 if 0 else -.2, 1.28, 2.1), align='LEFT'); text("팬 37명", .24, '#22304F', None, (-1.1, 1.28, 1.5), align='LEFT'); text("글 30개", .24, '#22304F', None, (.3, 1.28, 1.5), align='LEFT'); box((3.0, .03, .03), '#C9CFD8', None, (.5, 1.28, 1.76), bev=0)
    Bot((-2.0, -.1, 0), 20, 'flat', 1.05).arm('r', 90+15*p, 10); light(330, .5); W(0, 6.0, 1.3)
@shot
def _(p):
    plaza(); g = ganshin((0, -.1, 0), 12, M(p, 'sad')); g.bow(20).arm('l', 55, -6, 100).arm('r', 55, -6, 100); e = empty(None, (.1, .55, .35), (16, 7, 0)); box((1.7, .12, 2.7), '#2F7D5B', e, (0, 0, 1.3), bev=.03); [box((.5, .04, .9), '#256448', e, (k*.5, -.07, z), bev=.03) for k in (-1, 1) for z in (.7, 1.9)]; ball(.08, '#E3B23C', e, (.7, -.12, 1.3)); sign("간신네 현관", .2, 1.25, .36, '#F2C230', '#222222', e, (0, -.1, 2.45)); light(520, .7); W(0, 6.3, 1.4)
@shot
def _(p):
    burst('#1FA38A', '#2DBBA0')
    for i, (x, t) in enumerate(((-.85, "간"), (.85, "신"))): d = .12 if (i == p) else 0; box((1.5, 1.5, .5), '#FFFFFF', None, (x, -.1, .25-d), bev=.1); text(t, .85, '#CF2127', None, (x, -.35, .52-d), (0, 0, 0), ext=.02)
    g = ganshin((0, .95, .0), 0, M(p, 'sad')); g.bow(20).arm('l', 50, 22, 10).arm('r', 50, 22, 10); day(); camera((0, -4.4, 3.2), (0, .2, .95), 36)
# ---- 11. 딩동
@shot
def _(p):
    bell(p); box((.95, .14, 1.35), '#E9EDF2', None, (0, .4, 1.4), bev=.06); cyl(.26, .1, '#22304F', None, (0, .3, 1.15), (90, 0, 0)); cyl(.19, .14, '#F2C230', None, (0, .3+.06*p, 1.15), (90, 0, 0), emit=.8); text("간신", .26, '#222222', None, (0, .31, 1.78)); [box((.3, .2, .3), SKIN, None, (.75-.12*p, -.15, 1.05), bev=.06), box((.5, .14, .13), SKIN, None, (.42-.12*p, -.05, 1.13), (0, 0, 0), bev=.05)] if 0 else None
    for k in (-1, 1): [box((.05, .05, .3), '#FFFFFF', None, (k*(.75+.18*i+.05*p), .3, 1.3), (0, k*12, 0), bev=.01, emit=1) for i in range(3)]
    day(); camera((.3, -3.3, 1.5), (0, 0, 1.35), 42)
@shot
def _(p):
    dark('#3A4256', '#4A536B'); frontdoor(1.2, 1.9, 0); g = ganshin(mouth=M(p, 'flat')); g.root.rotation_euler = (R(80), 0, R(-48)); g.root.location = (.55, .7, .3); g.arm('l', 60, 30, 70).arm('r', 60, 30, 70).nod(70); text("딩동", .34, '#F2C230', None, (1.2, 1.6, 3.1)) if 0 else None; light(190, .35, amb=(.6, .7, 1)); camera((-.3, -3.6, .75), (-.1, .2, .7), 34)
@shot
def _(p):
    dark('#4A536B', '#39415F'); frontdoor(.2, 1.3, 55+12*p, '#2F7D5B', True); g = ganshin((.95, .2, 0), 24, 'open' if p else 'grin'); g.arm('l', 70, 40, 10).arm('r', 20, 30, 30); box((1.5, 2.6, .02), '#FFF3C4', None, (.25, -.1, .02), bev=0, emit=1.2); light(140, .3); spot(.3, 420, (1, .93, .7)); W(.3, 6.2, 1.35)
@shot
def _(p):
    box((20, 10, .1), '#9AA3AD', None, (0, 0, -.05), bev=0); box((20, .1, 7), '#D9B79A', None, (0, 2.2, 3), bev=0); chicken(0, .9, 0, 2.3); e = empty(None, (0, -.1, 1.3), (0, -3+2*p, 0)); box((3.0, .04, 1.75), '#FFF2A0', e, bev=.01); text("늘 '문 앞에 두고 가세요'\n쓰시던 분 맞죠?\n글 잘 봤어요.\n저도 내향인이라 두고 갑니다.", .2, '#222222', e, (0, -.04, .2)); text("짝.", .32, '#CF2127', e, (1.05, -.04, -.62)); day(); camera((0, -4.5, 1.6), (0, 0, 1.15), 40)
@shot
def _(p):
    box((20, 10, .1), '#9AA3AD', None, (0, 0, -.05), bev=0); box((20, .1, 7), '#F0B48A', None, (0, 2.2, 3), bev=0); g = ganshin((0, .1, 0), 0, M(p, 'grin')); g.arm('l', 62, 2, 40).arm('r', 62, 2, 40).nod(-8, 0, 10); chicken(0, -.55, .78, .85); box((.34, .02, .26), '#FFF2A0', None, (.12, -.87, 1.22), (0, 8, 8), bev=0); [box((.06, .04, .2), '#8FE3FF', g.head, (k*.14, -.27, .14-.05*p), bev=.03, emit=.6) for k in (-1, 1)]; light(420, .55, (1, .85, .65)); C(0, 3.9, 1.35)
@shot
def _(p): room('#DCD3EA', '#C79A68', '#7B5FA8', 20); closet(0, .6, 105); clothes(-.75, .85, 2.45, ('#1E5BD6', '#F2C230', '#58B86B', '#7B4FC9'), .5); Bot((0, .1, .12), 0, 'happy', 1.15).arm('r', 0, 120+20*p).arm('l', 0, 20); confetti(30, 15, p); day(); W(0, 6.0, 1.3)
@shot
def _(p):
    burst('#F2B81F', '#FFE27A'); frontdoor(0, 1.6, 118, '#2F7D5B', True); g = ganshin((0, .1, .2*p), 0, 'open'); g.clasp(0 if p else 36).nod(10); chicken(1.5, .3, 0, .9); confetti(70, 13, p); day(); W(0, 5.8, 1.35)


if __name__ == '__main__': main(L)
