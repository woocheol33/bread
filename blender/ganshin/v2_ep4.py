"""4편(장롱) v2 캐릭터·세트·스토리보드 그림.
GT=1 python v2_ep4.py <PNG폴더> [only=이름,이름] [w=960 h=540 spp=6]

캐릭터는 모두 Toon. c.pose(x=…, lid=…, mo=…) 로 숫자를 바로 바꾸고, c.keys([(0,{…}),(.5,{…},'back')], talk=[(a,b)]) 뒤에는
c(t) 로 움직인다(anim.py 의 render 에 [c, …] 그대로 넣으면 됨).
공통 포즈: x y z turn(좌우) bow(앞뒤) roll(옆) sq(찌그러짐) s(크기)
얼굴: lid 0~1(눈 감김) px pz(눈동자) es(눈 크기) br(눈썹 각, +화남 -슬픔) bz(눈썹 높이) sm(-1 울상 ~ 1 웃음) mo 0~1(입 벌림) mw(입 폭)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
from anim import track, sample, mover
INK, CREAM, RED, WOOD, WOOD2 = '#17181C', '#FFF1D6', '#CF2127', '#8A5A34', '#6B4327'
NEON = '#8FE3FF'

# ───────── 얼굴과 캐릭터
FACE = dict(lid=0, px=0, pz=0, es=1, br=0, bz=0, sm=.4, mo=0, mw=1)
class Face:
    def __init__(s, par, loc=(0, 0, 0), k=1, gap=.17, ink=INK, white='#FFFFFF', glow=.35, brow=True):
        s.e = empty(par, loc); s.e.scale = (k,)*3; s.gap = gap; s.ey = []; s.pu = []; s.bw = []
        for x in (-1, 1):
            e = empty(s.e, (x*gap, 0, .1)); box((.2, .05, .26), white, e, bev=.08, emit=glow); p = empty(e, (0, -.035, 0))
            box((.1, .03, .15), INK, p, bev=.045); box((.035, .02, .04), '#FFFFFF', p, (.02, -.016, .035), bev=.01, emit=.8)
            s.ey.append(e); s.pu.append(p); b = box((.2, .05, .045), ink, s.e, (x*gap, -.01, .29), bev=.018); b.hide_render = not brow; s.bw.append(b)
        s.seg = [box((.05, .04, .042), ink, s.e, bev=.018) for _ in range(9)]
        s.open = ball(.1, '#7A2A22', s.e, (0, 0, -.16)); s.tong = ball(.055, '#F08A8A', s.e, (0, -.03, -.2))
    def set(s, p):
        for i, (e, u, b) in enumerate(zip(s.ey, s.pu, s.bw)):
            x = -1 if i == 0 else 1; e.scale = (p['es'], 1, max(.12, 1-p['lid'])*p['es']); u.location = (p['px']*.05, -.035, p['pz']*.06)
            b.location.z = .29+.05*p['bz']+.13*(p['es']-1); b.rotation_euler.y = R(p['br']*x)
        m = p['mo']; w = .15*p['mw']
        for i, o in enumerate(s.seg): u = (i-4)/4; o.location = (u*w, 0, -.15+p['sm']*.06*(u*u-.5)); o.rotation_euler.y = R(-p['sm']*30*u); o.scale = (p['mw'], 1, 1); o.hide_render = m > .08
        for o in (s.open, s.tong): o.hide_render = m <= .08
        s.open.scale = (.95*p['mw'], .25, .25+1.0*m); s.tong.scale = (p['mw'], .4, .2+.6*m); s.tong.location.z = -.16-.055*m
BASE = dict(x=0, y=0, z=0, turn=0, bow=0, roll=0, sq=1, s=1, **FACE)
class Toon:
    D = {}
    def start(s, /, **k): s.p = {**BASE, **s.D}; s.talk = (); s.r = None; s.pose(**k); return s
    def pose(s, /, **k): s.p = {**s.p, **k}; s.apply(s.p); return s
    def keys(s, ks, talk=()): s.r = track(ks, s.p); s.talk = talk; return s
    def __call__(s, t):
        p = sample(s.r, t) if s.r else dict(s.p)
        if any(a <= t < b for a, b in s.talk): p['mo'] = max(0, .35+.55*math.sin(t*23)+.3*math.sin(t*37)); p['bow'] += 2*math.sin(t*11); p['bz'] += .5*(math.sin(t*6) > .3)
        elif int(t*12) % 37 in (0, 1): p['lid'] = 1
        p['roll'] += .8*math.sin(t*2.2+s.p['x']); s.apply(p)
    def apply(s, p):
        q = p['sq']; s.root.location = (p['x'], p['y'], p['z']); s.root.rotation_euler = (R(p['bow']), R(p['roll']), R(p['turn'])); s.root.scale = (p['s']/math.sqrt(q), p['s']/math.sqrt(q), p['s']*q)
        if hasattr(s, 'face'): s.face.set(p)
        s.limbs(p)
    def limbs(s, p): pass

class Padding(Toon):
    """패딩. 기준점 = 옷걸이 고리(위). lf lo lb / rf ro rb = 팔 앞·옆·굽힘, puff = 빵빵함, head/hroll = 모자 돌림·기울임, hand 1 = 왼 소매에 주인 손, len = 왼팔 늘이기."""
    D = dict(z=2.72, lf=0, lo=10, lb=6, rf=0, ro=10, rb=6, puff=1, head=0, hroll=0, hand=0, len=1, br=4)
    C, C2 = '#2F6FE8', '#2459C2'
    def __init__(s, /, **k):
        s.root = empty(); r = s.root; cyl(.02, .3, '#C9CFD8', r, (0, 0, -.08)); cyl(.022, 1.0, '#C9CFD8', r, (0, .02, -.9), (0, 90, 0))
        s.puffs = []
        for i, w in enumerate((1.02, 1.16, 1.22, 1.2)): e = empty(r, (0, 0, -1.08-.31*i)); box((w, .62, .37), s.C, e, bev=.16); s.puffs.append(e)
        box((.07, .04, 1.2), '#F2C230', r, (0, -.318, -1.55), bev=.015); s.zip = box((.1, .05, .14), '#F2C230', r, (0, -.35, -1.02), bev=.03)
        s.arms = {}
        for n, x in (('l', -1), ('r', 1)):
            sh = empty(r, (x*.56, 0, -1.0)); el = empty(sh, (0, 0, -.42)); box((.36, .42, .32), s.C, sh, (0, 0, -.08), bev=.14); box((.34, .4, .3), s.C, sh, (0, 0, -.33), bev=.13)
            box((.33, .39, .3), s.C, el, (0, 0, -.13), bev=.13); box((.3, .36, .12), s.C2, el, (0, 0, -.31), bev=.05); box((.22, .27, .04), '#10131C', el, (0, 0, -.365), bev=.01); s.arms[n] = (sh, el, x)
        s.hh = empty(s.arms['l'][1], (0, 0, -.5)); box((.2, .2, .22), SKIN, s.hh, bev=.06); [box((.055, .1, .17), SKIN, s.hh, (-.075+.05*i, -.03, -.16), bev=.02) for i in range(4)]; box((.06, .08, .14), SKIN, s.hh, (.13, -.03, -.03), (0, -35, 0), bev=.02)
        h = s.head = empty(r, (0, 0, -.9)); box((.98, .66, .84), s.C, h, (0, .02, .4), bev=.24); box((.86, .12, .7), '#F7E6C4', h, (0, -.3, .4), bev=.055); box((.72, .1, .56), '#FFD9B0', h, (0, -.34, .4), bev=.045)
        s.face = Face(h, (0, -.41, .39), 1, .17); s.start(**k)
    def limbs(s, p):
        for n in 'lr': sh, el, x = s.arms[n]; sh.rotation_euler = (R(-p[n+'f']), R(-x*p[n+'o']), 0); el.rotation_euler = (R(-p[n+'b']), 0, 0)
        s.arms['l'][0].scale.z = p['len']; s.head.rotation_euler = (0, R(p['hroll']), R(p['head']))
        for o in s.puffs: o.scale = (p['puff'], p['puff'], 1)
        for o in s.hh.children: o.hide_render = not p['hand']

def prism(w, h, d, c, par, loc):
    """아래로 뾰족한 삼각 끝."""
    v = [(a, b, 0) for b in (-d/2, d/2) for a in (-w/2, w/2)]+[(0, -d/2, -h), (0, d/2, -h)]
    me = bpy.data.meshes.new("p"); me.from_pydata(v, [], [(0, 1, 4), (2, 5, 3), (0, 4, 5, 2), (1, 3, 5, 4), (0, 2, 3, 1)]); me.materials.append(mat(c)); o = link(bpy.data.objects.new("p", me), par, loc); m = o.modifiers.new("v", 'BEVEL'); m.width = .02; m.segments = 3; return o
class Tie(Toon):
    """넥타이. 기준점 = 고리(위). la ra = 짧은 끈 팔 벌림(0 내림, 90 수평, 160 위), laf raf = 앞으로, bend = 몸통 휨, head/hroll, stain 1 = 양념 자국."""
    D = dict(z=2.72, la=12, ra=12, laf=0, raf=0, bend=0, head=0, hroll=0, stain=0, br=8)
    C, C2 = '#F5C22E', '#1F3F8F'
    def __init__(s, /, **k):
        r = s.root = empty(); cyl(.02, .3, '#C9CFD8', r, (0, 0, -.08)); cyl(.022, .62, '#C9CFD8', r, (0, .05, -.24), (0, 90, 0)); [box((.13, .1, .42), s.C, r, (x*.16, .02, -.34), (0, x*18, 0), bev=.03) for x in (-1, 1)]
        h = s.head = empty(r, (0, 0, -.98)); box((.82, .42, .66), s.C, h, (0, 0, .33), bev=.15); box((.66, .4, .14), s.C2, h, (0, 0, .03), bev=.05); s.face = Face(h, (0, -.235, .35), .95, .17)
        s.seg = []; par = r; z = -1.0
        for i, w in enumerate((.46, .54, .62, .68)):
            e = empty(par, (0, 0, z)); box((w, .16, .33), s.C, e, (0, 0, -.16), bev=.035); box((w*.96, .175, .09), s.C2, e, (0, 0, -.16), (0, 0, 0), bev=.03); s.seg.append(e); par = e; z = -.31
        prism(.66, .32, .15, s.C, par, (0, 0, -.31))
        s.spot = [ball(q, '#B3160F', s.seg[1], (x, -.1, z)) for q, x, z in ((.13, .02, -.12), (.07, .15, -.24), (.06, -.13, -.03), (.05, .05, -.3))]
        for o in s.spot: o.scale.y = .22
        s.arms = {}
        for n, x in (('l', -1), ('r', 1)): a = empty(r, (x*.36, -.02, -.72)); box((.15, .1, .58), s.C, a, (0, 0, -.25), bev=.03); prism(.15, .14, .1, s.C2, a, (0, 0, -.53)); s.arms[n] = (a, x)
        s.start(**k)
    def limbs(s, p):
        for n in 'lr': a, x = s.arms[n]; a.rotation_euler = (R(-p[n+'af']), R(-x*p[n+'a']), 0)
        for o in s.seg: o.rotation_euler.y = R(p['bend'])
        s.head.rotation_euler = (0, R(p['hroll']), R(p['head']))
        for o in s.spot: o.hide_render = not p['stain']

class Sock(Toon):
    """양말 한 짝. 기준점 = 발바닥. toe = 발끝 들기, flat 1 = 납작하게 눌림, mirror -1 = 반대쪽 발."""
    D = dict(toe=0, flat=0, br=-14, es=1.05, sm=.1)
    def __init__(s, /, c='#F4F1EA', c2='#E2553D', mirror=1, **k):
        r = s.root = empty(); g = s.g = empty(r); m = mirror; box((.66, .5, .86), c, g, (0, 0, .62), bev=.16); box((.7, .54, .2), c2, g, (0, 0, 1.06), bev=.08); box((.69, .53, .07), c2, g, (0, 0, .87), bev=.03)
        box((.7, .5, .4), c, g, (m*.12, 0, .21), bev=.15); t = s.toe = empty(g, (m*.36, 0, .05)); box((.4, .48, .36), c2, t, (m*.14, 0, .15), bev=.15); s.m = m
        s.face = Face(g, (0, -.27, .6), .95, .155); s.start(**k)
    def limbs(s, p): s.toe.rotation_euler.y = R(-s.m*p['toe']); s.g.scale = (1+.12*p['flat'], 1-.8*p['flat'], 1)

class Owner(Toon):
    """주인. 어둠 속 눈 두 개. tear 1 = 눈물, star 1 = 반짝이는 눈."""
    D = dict(z=1.75, x=2.25, y=.35, sm=0, tear=0, star=0)
    def __init__(s, /, **k):
        r = s.root = empty(); s.ey = []; s.pu = []; s.st = []
        for x in (-1, 1):
            e = empty(r, (x*.24, 0, 0)); box((.34, .08, .42), '#FFFFFF', e, bev=.13, emit=1.1); p = empty(e, (0, -.05, 0)); box((.17, .05, .25), INK, p, bev=.07); box((.06, .03, .07), '#FFFFFF', p, (.035, -.03, .06), bev=.02, emit=2); s.ey.append(e); s.pu.append(p)
            s.st.append(box((.05, .03, .05), '#FFFFFF', p, (-.035, -.03, -.06), bev=.015, emit=2)); 
        s.tr = [box((.1, .06, .26), NEON, r, (x*.26, -.06, -.34), bev=.045, emit=.7) for x in (-1, 1)]; s.start(**k)
    def limbs(s, p):
        for i, (e, u) in enumerate(zip(s.ey, s.pu)): e.scale = (p['es'], 1, max(.1, 1-p['lid'])*p['es']); e.rotation_euler.y = R(p['br']*(-1 if i == 0 else 1)); u.location = (p['px']*.08, -.05, p['pz']*.09)
        for o in s.tr: o.hide_render = not p['tear']
        for o in s.st: o.hide_render = not p['star']

class Hand(Toon):
    """주인 손. 기준점 = 손목, 손가락은 위(+z). curl 0 폄 ~ 1 주먹, point 1 = 검지만 폄, a b c = 회전, slen = 빨간 소매 길이."""
    D = dict(curl=.2, point=0, a=0, b=0, c=0)
    def __init__(s, /, slen=1.2, **k):
        r = s.root = empty(); box((.3, .17, .3), SKIN, r, (0, 0, .17), bev=.07); box((.38, .3, slen), RED, r, (0, 0, -slen/2), bev=.08); box((.42, .34, .1), '#E3B23C', r, (0, 0, -.06), bev=.04); s.f = []
        for i in range(4): e = empty(r, (-.11+.075*i, 0, .3)); box((.07, .1, .17), SKIN, e, (0, 0, .07), bev=.03); q = empty(e, (0, 0, .15)); box((.066, .095, .15), SKIN, q, (0, 0, .05), bev=.03); s.f.append((e, q))
        s.th = empty(r, (.15, 0, .12)); box((.08, .1, .2), SKIN, s.th, (0, 0, .08), bev=.035); s.start(**k)
    def apply(s, p): Toon.apply(s, p); s.root.rotation_euler = (R(p['a']), R(p['b']), R(p['c']))
    def limbs(s, p):
        for i, (e, q) in enumerate(s.f): c = 0 if p['point'] and i == 0 else (1 if p['point'] else p['curl']); e.rotation_euler.x = R(85*c); q.rotation_euler.x = R(95*c)
        s.th.rotation_euler.y = R(38-60*max(p['curl'], p['point']))

class Phone(Toon):
    """휴대폰 = AI님. 화면이 로봇 얼굴. glow = 불빛 세기(W)."""
    D = dict(x=1.75, y=-.25, z=.62, glow=26, sm=.5)
    def __init__(s, /, **k):
        r = s.root = empty(); box((.84, .12, 1.12), '#E9EDF2', r, (0, 0, .56), bev=.13); box((.7, .05, .94), '#10151E', r, (0, -.055, .56), bev=.09, rough=.15); cyl(.018, .16, '#B9C2CE', r, (0, 0, 1.18)); ball(.065, '#F28A2E', r, (0, 0, 1.29), emit=.5); s.ey = []
        for x in (-1, 1): s.ey.append(box((.13, .03, .2), NEON, r, (x*.16, -.09, .68), bev=.04, emit=2.2))
        s.mo = box((.2, .03, .05), NEON, r, (0, -.09, .42), bev=.02, emit=2.2); l = bpy.data.lights.new("p", 'AREA'); l.size = .7; l.color = (.5, .85, 1); s.l = l; o = link(bpy.data.objects.new("p", l), r, (0, -.35, .6)); o.rotation_euler = (R(90), 0, R(180)); o.visible_camera = False
        l2 = bpy.data.lights.new("p2", 'POINT'); l2.color = (.5, .85, 1); l2.shadow_soft_size = .3; s.l2 = l2; link(bpy.data.objects.new("p2", l2), r, (0, -.9, 1.0)); s.start(**k)
    def limbs(s, p): 
        s.l.energy = 0; s.l2.energy = p['glow']; s.mo.scale = (p['mw'], 1, 1+3*p['mo'])
        for o in s.ey: o.scale.z = max(.15, 1-p['lid'])*p['es']; o.scale.x = p['es']

class Pigeon(Toon):
    """비둘기. head = 고개 돌림, nod = 숙임, wing = 날개 펼침, card 1 = 명함 묾."""
    D = dict(head=0, nod=0, wing=0, card=0)
    def __init__(s, /, **k):
        e = s.root = empty(); b = box((.52, .8, .52), '#8B95A8', e, (0, .05, .46), bev=.22); box((.24, .4, .09), '#5A6478', e, (0, .55, .5), (18, 0, 0), bev=.03); box((.34, .3, .34), '#3F8F7C', e, (0, -.24, .76), bev=.12); s.w = []
        for x in (-1, 1): w = empty(e, (x*.26, 0, .6)); box((.08, .56, .34), '#6C7690', w, (x*.03, .06, -.12), bev=.035); s.w.append(w); cyl(.025, .22, '#F2602B', e, (x*.12, 0, .11)); box((.13, .2, .03), '#F2602B', e, (x*.12, -.05, .015), bev=.01)
        h = s.h = empty(e, (0, -.26, .88)); box((.4, .38, .36), '#77829A', h, (0, 0, .14), bev=.13); cyl(.07, .2, '#F2A03D', h, (0, -.26, .09), (90, 0, 0), r2=.01, seg=8)
        for x in (-1, 1): box((.11, .03, .12), '#FFFFFF', h, (x*.1, -.19, .2), bev=.045); box((.05, .03, .06), INK, h, (x*.1, -.205, .19), bev=.02)
        s.cd = bcard(h, (0, -.36, .0), (0, 0, 0), .6); s.start(**k)
    def limbs(s, p):
        s.h.rotation_euler = (R(p['nod']), 0, R(p['head']))
        for i, w in enumerate(s.w): w.rotation_euler.y = R((1 if i == 0 else -1)*p['wing'])
        for o in s.cd.children: o.hide_render = not p['card']

class Chicken(Toon):
    """치킨 상자. lid2 = 뚜껑 열림 각도, steam = 김."""
    D = dict(lid2=0, steam=0)
    def __init__(s, /, **k):
        e = s.root = empty(); box((.95, .74, .46), RED, e, (0, 0, .23), bev=.04); text("치킨", .27, '#FFFFFF', e, (0, -.385, .22)); s.lid = empty(e, (0, .37, .47)); box((1.0, .8, .1), '#FFFFFF', s.lid, (0, -.37, .04), bev=.03)
        s.in_ = [ball(.14, '#C77B2B', e, (-.28+.19*i, -.05+.1*(i % 2), .46)) for i in range(4)]; s.sm = [ball(.07+.02*i, '#FFFFFF', e, (-.2+.2*i, -.1, .75+.14*i), emit=.3) for i in range(3)]; s.start(**k)
    def limbs(s, p):
        s.lid.rotation_euler.x = R(-p['lid2'])
        for o in s.in_: o.hide_render = p['lid2'] < 20
        for o in s.sm: o.hide_render = not p['steam']

# ───────── 소품
def bcard(par=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1, t="간신"):
    e = empty(par, loc, rot); e.scale = (s,)*3; box((.62, .03, .38), '#FFF8E6', e, bev=.012); box((.62, .034, .07), RED, e, (0, -.002, -.155), bev=.01); text(t, .19, RED, e, (0, -.022, .05), ext=.003); return e
def leg(par=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1): e = empty(par, loc, rot); e.scale = (s,)*3; b = ball(.18, '#B5591D', e, (0, 0, .2)); b.scale = (1, .9, 1.25); cyl(.045, .3, '#F7EBD3', e, (0, 0, -.08)); ball(.06, '#F7EBD3', e, (0, 0, -.24)); return e
def laptop(rows, loc=(0, 0, 0), rot=(0, 0, 0), s=1, button=None, glow=30, bar='#1E5BD6'):
    """화면이 카메라를 보는 노트북. rows = [(글, 크기, z, 색)]"""
    e = empty(None, loc, rot); e.scale = (s,)*3; box((2.5, .1, 1.6), '#3B4252', e, (0, 0, .85), bev=.06); box((2.32, .05, 1.42), '#FFFFFF', e, (0, -.045, .85), bev=.02, emit=.5); box((2.32, .055, .16), bar, e, (0, -.048, 1.48), bev=.01, emit=.3); box((2.5, 1.1, .08), '#4A5266', e, (0, -.55, .02), bev=.03)
    for i in range(10):
        for j in range(3): box((.17, .17, .03), '#2A303C', e, (-.95+.21*i, -.3-.22*j, .07), bev=.02)
    for t, z_, z, c in rows: text(t, z_, c, e, (0, -.085, z), ext=.004)
    if button: box((.95, .05, .3), RED, e, (.55, -.08, .36), bev=.06, emit=.2); text(button, .17, '#FFFFFF', e, (.55, -.115, .36), ext=.004)
    l = bpy.data.lights.new("lt", 'AREA'); l.size = 1.6; l.energy = glow; l.color = (.85, .93, 1); o = link(bpy.data.objects.new("lt", l), e, (0, -.25, .95)); o.rotation_euler = (R(90), 0, 0); o.visible_camera = False; return e
def bubblebox(t, x, y, z, s=.2, c='#FFFFFF', w=None, rot=(0, 0, 0), h=None):
    e = empty(None, (x, y, z), rot); n = max(len(a) for a in t.split('\n')); w = w or s*(n*.78+1); box((w, .08, h or s*1.25*(t.count('\n')+1)+s*.7), c, e, bev=.07, emit=.35); text(t, s, INK, e, (0, -.06, 0), ext=.004); return e
def heart(x, y, z, s=1, rot=0):
    e = empty(None, (x, y, z), (0, rot, 0)); e.scale = (s,)*3; [ball(.12, '#FF4D5E', e, (k*.085, 0, .06), emit=.5) for k in (-1, 1)]; o = box((.2, .14, .2), '#FF4D5E', e, (0, 0, -.02), (0, 45, 0), bev=.04, emit=.5); return e

# ───────── 세트
def area(loc, look, e, size, col):
    l = bpy.data.lights.new("a", 'AREA'); l.energy = e; l.size = size; l.color = col; o = link(bpy.data.objects.new("a", l), None, loc); o.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
def world(c, e):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = e
LIT = {  # 문틈빛, 앞 보조빛, 주변빛
    'dark': (60, 42, .2), 'dim': (30, 24, .13), 'phone': (55, 34, .18), 'on': (70, 190, .6), 'day': (380, 120, .55), 'sunset': (330, 90, .4)}
SET = {}
def inside(mode='dark', gap=.1, extra=True):
    """장롱 안. 왼쪽 뒤가 문틈(gap = 폭), 오른쪽 어둠이 주인 자리."""
    wall, side, fl = ('#4A3247', '#3C2839', '#5A3D48') if mode != 'on' else ('#9A6B45', '#855A38', '#B98550')
    box((9, .1, 4.4), wall, None, (0, 1.5, 1.6), bev=0); box((9, 5, .1), fl, None, (0, -.9, -.06), bev=0); box((.1, 4, 4.4), side, None, (3.55, -.2, 1.6), bev=0); box((.1, 4, 4.4), side, None, (-3.75, -.2, 1.6), bev=0)
    for x in (-1.4, .1, 1.6, 3.0): box((.06, .05, 4.2), side, None, (x, 1.44, 1.6), bev=.01)
    SET.clear(); SET.update(mode=mode, gap=gap)
    SET['doors'] = [box((.66, .08, 4.2), WOOD if mode in ('on', 'day', 'sunset') else '#6B4A3C', None, (x, 1.4, 1.6), bev=.02) for x in (-2.72-gap/2-.34, -2.72+gap/2+.34)]
    warm = (1, .62, .35) if mode == 'sunset' else (1, .9, .68); SET['slit'] = box((gap, .05, 4.2), '#FFB36B' if mode == 'sunset' else '#FFEFC2', None, (-2.72, 1.42, 1.6), bev=0, emit=2.2)
    cyl(.035, 7.2, '#C9CFD8', None, (0, 0, 2.7), (0, 90, 0)); k, f, a = LIT[mode]
    if extra:
        for x, c in ((1.62, '#54375F'), (2.9, '#3E4A6B')): box((.34, .5, 1.5), c, None, (x, .85, 1.85), bev=.12); cyl(.015, .2, '#C9CFD8', None, (x, .6, 2.64))
    SET['key'] = area((-3.3, -1.6, 2.6), (.6, 0, 1.2), k, .8, warm); SET['fill'] = area((.6, -5.5, 3.2), (.2, 0, 1.3), f, 3.5, (.86, .84, 1) if mode not in ('on', 'day', 'sunset') else (1, .95, .86)); world((.55, .45, .8) if mode not in ('on', 'day', 'sunset') else (1, .9, .8), a)
def drawer(x=.98, h=.5, w=.95): box((w, .8, h), '#7A5240', None, (x, .1, h/2), bev=.05); ball(.05, '#E3B23C', None, (x, -.33, h/2))
def trio(pad={}, tie={}, sock={}, d=True):
    """세 옷의 기본 자리."""
    if d: drawer()
    return Padding(**{**dict(x=-1.5), **pad}), Tie(**{**dict(x=-.1), **tie}), Sock(**{**dict(x=.95, y=-.02, z=.5), **sock})
def wide(x=0, z=1.12, y=-6.5, h=1.55, lens=38): camera((x, y, h), (x*.9, 0, z), lens)
def cu(x, z, d=2.6, h=None, dx=0, lens=40): d *= 1.16; camera((x+dx, -d, h or z), (x, 0, z-.17), lens)
def cardpile(n=150, seed=4, hi=.95, w=3.0, y0=-1.1):
    r = random.Random(seed)
    for i in range(n): x = r.uniform(-w, w); y = r.uniform(y0, .5); z = r.uniform(.02, hi)*(.45+.55*math.cos(x*.5))*(.55+.45*(y-y0)/(.5-y0)); bcard(None, (x, y, z), (r.randint(-70, 20), r.randint(-35, 35), r.randint(-50, 50)), .6)
def cabinets(mode):
    """온 동네 장롱. mode 'type' = 같은 글을 쓰는 중, 'open' = 문틈마다 빛."""
    SET.clear(); SET['mode'] = 'town'; box((26, .1, 14), '#1B2140', None, (0, 2.4, 3), bev=0); r = random.Random(5); cs = ('#9C5F3C', '#7E4C73', '#3F7F78', '#B5803A', '#5A6AA8')
    for j in range(3):
        for i in range(5):
            x, z = (i-2)*1.72, j*1.5-.35; e = empty(None, (x, 1, z)); c = cs[(i+j*2) % 5]; me = (i == 2 and j == 1); g = .5 if mode == 'type' else .62
            box((1.56, 1.0, 1.36), '#2A1C22' if mode == 'type' else '#FFD98A', e, (0, .55, .68), bev=.02, emit=0 if mode == 'type' else 1.0)
            for k in (-1, 1): box((.08, 1.1, 1.42), c, e, (k*.78, .45, .7), bev=.02); d = empty(e, (k*.76, -.1, 0), (0, 0, k*(66 if mode == 'type' else 46+12*((i+j) % 3)))); SET.setdefault('dr', []).append((d, i, j)); box((.72, .06, 1.34), c, d, (-k*.36, 0, .7), bev=.03); ball(.04, '#E3B23C', d, (-k*.62, -.06, .7))
            box((1.64, 1.1, .08), c, e, (0, .45, 1.42), bev=.02); box((1.64, 1.1, .08), c, e, (0, .45, 0), bev=.02)
            o = Owner(x=x, y=.42, z=z+.98, s=.62, px=0 if mode == 'type' else r.uniform(-1, 1), pz=-.8 if mode == 'type' else .2, es=1 if mode == 'type' else 1.15)
            if mode == 'type': s = empty(None, (x, .12, z+.38)); SET.setdefault('sg', []).append((s, i, j)); box((1.0, .05, .52), '#DDE9FF', s, bev=.03, emit=.9); text("포기하지\n마세요", .17, RED, s, (0, -.035, 0), ext=.003)
            else: SET.setdefault('sg', []).append((bubblebox("네?" if r.random() < .5 else "저도요", x, .05, z+.36, .17, '#FFFFFF'), i, j))
    area((0, -5, 7), (0, 0, 2), 260 if mode == 'type' else 200, 5, (.7, .8, 1)); world((.45, .55, 1), .45)
def hall(light_='day', door=0, box_=False, note=False):
    """현관. 장롱 쪽에서 본 현관문. door = 열린 각도."""
    sun = light_ == 'sunset'; room('#F2DFC4' if not sun else '#F0BE93', '#C9A074', None, 14); box((14, .06, .18), '#FFFFFF', None, (0, 2.5, .09), bev=.01)
    SUN = box((1.9, .06, 3.0), '#FFF6D2' if not sun else '#FFC07A', None, (0, 2.52, 1.5), bev=0, emit=2.2 if door else .1)
    for k in (-1, 1): box((.16, .3, 3.05), '#FFFFFF', None, (k*.98, 2.4, 1.52), bev=.02)
    box((2.12, .3, .16), '#FFFFFF', None, (0, 2.4, 3.1), bev=.02); SET.clear(); SET['mode'] = 'hall'; d = SET['door'] = empty(None, (-.9, 2.32, 0), (0, 0, -door)); box((1.8, .1, 2.96), '#2F7D5B', d, (.9, 0, 1.5), bev=.03)
    for z in (.85, 2.1): box((1.25, .03, .85), '#256448', d, (.9, -.055, z), bev=.03)
    ball(.09, '#E3B23C', d, (1.6, -.12, 1.4)); box((1.9, .9, .05), '#7A4A3A', None, (0, 1.75, .03), bev=.01)
    for x, c in ((1.6, '#CF2127'), (1.95, '#CF2127')): box((.24, .5, .16), c, None, (x, 1.9, .08), bev=.06)
    box((.12, .1, .2), '#FFFFFF', None, (1.5, 2.5, 1.75), bev=.03); ball(.035, '#F2602B', None, (1.5, 2.43, 1.78), emit=1)
    light(330, .55, (1, .93, .82) if not sun else (1, .62, .35), (.9, .88, 1) if not sun else (1, .75, .6))
    if door: SET['glow'] = area((.6, 2.3, 3.4), (.2, -1.5, 0), 130, 1.4, (1, .9, .65) if not sun else (1, .5, .22))
def back_ganshin(loc, turn=180): g = Man(loc, turn, top=RED, robe=True, hair=False, mouth='flat'); return g
def note_big(rows, z=1.45, s=1, sz=.2, c='#FFF2A0'):
    e = empty(None, (0, 0, z), (0, -3, 0)); e.scale = (s,)*3; box((3.3, .05, 1.9), c, e, bev=.02); box((.7, .03, .26), '#9BC7F0', e, (0, -.03, .95), (0, 4, 0), bev=0)
    for i, t in enumerate(rows): text(t, sz, '#2B3E66', e, (0, -.035, (len(rows)-1)*sz*.8-i*sz*1.6), ext=.003)
    return e
def calendar(x, z, t, y=1.2, rot=0, s=1): e = empty(None, (x, y, z), (0, rot, 0)); e.scale = (s,)*3; box((.9, .06, 1.0), '#FFFFFF', e, bev=.03); box((.9, .07, .24), RED, e, (0, -.003, .4), bev=.02); text(t, .34, INK, e, (0, -.045, -.06)); return e
def msg(other, typing=None, who="치킨집 사장님", c='#BFD6F5', pad={}, tie={}):
    """큰 휴대폰 문자 화면. 양옆에서 패딩과 넥타이가 들여다본다."""
    inside('dim', extra=False); e = empty(None, (0, -.1, -.55)); SET['msg'] = e; box((2.9, .16, 4.3), '#15171B', e, (0, .1, 1.5), bev=.14); box((2.66, .05, 4.05), c, e, (0, 0, 1.5), bev=.06, emit=.45); box((2.66, .06, .4), '#3C5AA0', e, (0, -.005, 3.25), bev=.02, emit=.3); text(who, .2, '#FFFFFF', e, (0, -.05, 3.25), emit=.5)
    b = SET['other'] = empty(e, (-.2, -.03, 2.6)); box((2.1, .05, .7), '#FFFFFF', b, bev=.09, emit=.5); text(other, .22 if '\n' in other else .42, INK, b, (0, -.04, 0))
    box((2.5, .05, .62), '#FFFFFF', e, (0, -.03, 1.62), bev=.06, emit=.5); box((.5, .05, .42), '#F2C230', e, (.92, -.06, 1.62), bev=.06, emit=.3); text("전송", .15, INK, e, (.92, -.1, 1.62))
    if typing is not None: SET['typed'] = text(typing, .44, RED, e, (-1.1, -.07, 1.62), align='LEFT'); SET['cur'] = box((.035, .02, .44), INK, e, (-1.04+.4*len(typing), -.07, 1.62), bev=0)
    Padding(**{**dict(x=-2.12, z=2.45, px=1, pz=-.2, head=16), **pad}); Tie(**{**dict(x=2.05, z=2.5, px=-1, pz=-.2, head=-16, stain=1), **tie}); area((-1, -5, 4), (0, 0, 1.5), 90, 3, (1, .96, .92)); camera((.15, -5.9, 1.6), (0, 0, 1.43), 40)

PIC = {}
def pic(f): PIC[f.__name__] = f; return f

# ───────── 스토리보드 그림. 자막 자리로 아래 20% 는 비운다
W8 = dict(es=1.18, bz=1, br=-4)                      # 놀람
@pic
def doze(): inside('dim'); trio(dict(lid=.95, roll=3, hroll=12, sm=0, mo=.12), dict(lid=.95, hroll=-12, bend=2, sm=0), dict(lid=.95, roll=-6, sm=0)); wide()
@pic
def alert(): inside('dark'); trio(dict(W8, px=-1, sm=-.2, head=-10), dict(W8, px=-1, sm=-.2, la=40, ra=40), dict(W8, px=-1, sm=-.3, toe=18)); wide(-.3, 1.2, -5.6)
@pic
def pad_come(): inside('dark', .14); trio(dict(px=-1, br=10, sm=-.2, mo=.35, mw=.8, head=-14), dict(px=-1)); cu(-1.45, 2.12, 2.9, 1.9)
@pic
def tie_count(): inside('dark', .14); trio(dict(px=-1, br=10), dict(px=-.6, mo=.6, ra=150, la=30, hroll=6, br=12, sm=.5), dict(px=-1)); cu(-.05, 2.0, 3.0, 1.85)
@pic
def slam():
    inside('dark', .05); trio(dict(W8, roll=10, px=1, lo=40, ro=30, sm=-.3), dict(W8, roll=14, bend=5, px=1, la=70, ra=60, sm=-.3), dict(W8, px=1, roll=5, sm=-.3)); Owner(x=2.25, z=1.75, es=1.15, px=-.6)
    for a in (-40, -15, 15, 40): box((.05, .03, .28), '#FFE27A', None, (2.25+.75*math.sin(R(a)), .3, 1.85+.62*math.cos(R(a))), (0, a, 0), bev=.01, emit=1.2)
    wide(.3, 1.12)
@pic
def sock_ask(): inside('dark'); trio(dict(px=1), dict(px=1), dict(px=.9, pz=.5, mo=.35, mw=.7, sm=.2, toe=10)); cu(.98, 1.2, 2.9, 1.35)
@pic
def phone_talk(): inside('phone'); trio(dict(px=1, lid=.1), dict(px=1), dict(px=1)); Owner(px=-.8, pz=-.6, x=2.85, z=2.1); Phone(x=2.0, z=.78, turn=-8); Hand(x=2.1, y=-.1, z=.75, c=-10, curl=.7, slen=.9); bubblebox("치킨 왔어요", 1.45, -.5, 2.3, .22, '#8FE3FF', rot=(0, -4, 0)); cu(1.75, 1.72, 4.1, 1.72)
@pic
def owner_shh(): inside('phone'); Owner(x=1.8, z=1.95, es=1.12, px=-1, br=-4); Hand(x=1.8, y=-.35, z=1.0, point=1, c=180, slen=1.1); Phone(x=2.65, y=-.1, z=.75, turn=-22, lid=.3); drawer(.55); Sock(x=.55, z=.5, px=1); cu(1.8, 1.8, 3.4, 1.8)
@pic
def owner_deny(): inside('phone'); Owner(x=2.1, z=1.95, lid=.45, px=-.9, br=-6); Phone(x=1.35, y=-.15, z=.8, turn=14, es=1.05); Hand(x=2.75, y=-.2, z=1.05, curl=0, b=14, c=170, slen=1.0); cu(1.95, 1.75, 3.5, 1.8)
@pic
def owner_angry(): inside('phone'); Owner(x=2.0, z=2.0, es=1.12, br=14, px=-.6, pz=-.4); Phone(x=1.15, y=-.15, z=.8, turn=14, lid=.35); Hand(x=2.85, y=-.25, z=1.1, point=1, b=-24, c=150, slen=1.0); cu(1.95, 1.8, 3.6, 1.8)
@pic
def arm_out(): inside('dark', .5); trio(dict(W8, x=-1.35, hand=1, lo=72, lb=0, len=1.25, px=-1, sm=-.5, head=-22, hroll=-6), dict(W8, px=-1, sm=-.2), dict(W8, px=-1, sm=0)); Owner(x=1.9, z=1.95, px=-1, es=1.1); wide(-.35, 1.2, -6.0)
@pic
def pad_why(): inside('dark', .5); Padding(**{**W8, **dict(x=-1.35, hand=1, lo=72, len=1.25, px=1, sm=-.9, mo=.6, head=14, br=-14)}); Tie(x=-.1, px=-1); cu(-1.5, 2.05, 3.3, 1.9)
@pic
def owner_sly(): inside('phone'); Padding(x=.15, hand=0, px=1, lid=.5, br=12, sm=-.7); Owner(x=1.75, z=1.95, lid=.35, br=8, px=-.8); Phone(x=2.6, y=-.1, z=.8, turn=-20); cu(1.25, 1.85, 3.7, 1.85)
@pic
def box_in():
    inside('dark', .07); Padding(x=-1.35, hand=1, lo=0, lf=48, lb=30, rf=48, rb=30, br=12, lid=.5, px=.5, sm=-.8, roll=4, pz=-.4); Chicken(x=-1.35, y=-.82, z=.78, s=.9, steam=1); Tie(x=-.05, px=-1, pz=-.5, la=40, **W8); drawer(); Sock(x=.95, z=.5, px=-1, **{k: v for k, v in W8.items()}); Owner(x=2.15, z=1.95, px=-1, es=1.12, star=1); wide(-.1, 1.15, -6.0)
@pic
def crunch(): inside('dim'); Owner(x=.55, z=1.95, lid=.5, pz=-1); leg(None, (.95, -.35, 1.3), (0, 24, 0), 1.3); Hand(x=1.0, y=-.15, z=.55, c=180, curl=.8, slen=1.0); Chicken(x=-.35, y=-.1, z=.55, s=.85, lid2=70, steam=1); box((1.2, .9, .55), '#7A5240', None, (-.35, -.05, .27), bev=.05); [bubblebox(t, x, -.2, z, .17, '#FFE27A', rot=(0, a, 0)) for t, x, z, a in (("바삭", 1.75, 1.95, 10), ("바삭", -.45, 2.0, -12))]; cu(.45, 1.6, 4.0, 1.6)
@pic
def wish(): inside('phone'); Owner(x=1.55, z=1.95, pz=.9, px=-.3, star=1, br=-10, es=1.1); Phone(x=.65, y=-.15, z=.8, turn=12); leg(None, (2.45, -.3, 1.2), (0, 20, 0), 1.1); Hand(x=2.5, y=-.1, z=.45, c=180, curl=.8, slen=1.0); cu(1.5, 1.75, 3.6, 1.75)
@pic
def look(): inside('dark'); trio(dict(W8, px=1, head=22, sm=0, mo=.2, mw=.6), dict(W8, px=-1, head=-18, sm=0), dict(W8, px=-.8, pz=.8, turn=-14, sm=0, mo=.2, mw=.6)); wide(-.25, 1.3, -5.0, 1.7)
@pic
def secret(): inside('dim'); Owner(x=.6, z=1.9, lid=.3, px=-.7, es=1.3, br=6); Hand(x=1.5, y=-.2, z=1.05, curl=0, b=-30, c=200, slen=1.0); Phone(x=-.35, y=-.05, z=.85, turn=14, glow=16); cu(.55, 1.75, 3.1, 1.75)
@pic
def crime():
    inside('phone'); Phone(x=.2, y=-.4, z=.75, mo=.4, es=.9, s=1.2, glow=22)
    for i in range(7): box((.09, .09, 2.6), '#39415A', None, (1.05+.24*i, -.25, 1.5), bev=.03)
    Owner(x=1.8, y=.3, z=1.95, es=1.18, br=-8, px=-.5); cu(1.0, 1.75, 4.0, 1.75)
@pic
def summer(): inside('dark'); p = Padding(x=-1.2, px=.9, lid=.35, sm=-.5, mo=.25, br=-10, head=14, rf=20, rb=80, puff=.92); box((1.36, .78, .1), '#9AA3AD', None, (-1.2, 0, .98), bev=.03); Tie(x=.25, px=1, lid=.4, sm=-.4, br=-8); Owner(x=1.5, z=1.95, lid=.5, px=-1); cu(-.2, 1.9, 4.2, 1.8)
@pic
def article():
    inside('phone', extra=False); e = empty(None, (0, 0, .55)); box((3.5, .14, 2.2), '#15171B', e, (0, 0, 1.0), bev=.12); box((3.3, .05, 2.0), '#FFFFFF', e, (0, -.07, 1.0), bev=.05, emit=.75); text("내향인이\n이름 알리는 법", .42, INK, e, (-.35, -.11, 1.25)); box((2.2, .03, .07), '#C4CBD6', e, (-.35, -.1, .55), bev=.01); box((1.7, .03, .07), '#C4CBD6', e, (-.6, -.1, .36), bev=.01)
    Hand(x=1.95, y=-.35, z=.55, b=-20, c=10, curl=.15, slen=.9); camera((.25, -5.1, 1.75), (.15, 0, 1.35), 40)
@pic
def owner_star(): inside('phone'); Owner(x=1.4, z=1.95, star=1, es=1.3, pz=.3); Hand(x=.55, y=-.2, z=1.15, b=12, curl=1, c=180); Hand(x=2.3, y=-.2, z=1.15, b=-12, curl=1, c=180); drawer(-.45); Sock(x=-.45, z=.5, px=1, sm=.9, mo=.3, **{k: v for k, v in W8.items()}); Phone(x=3.0, y=-.1, z=.75, turn=-28, glow=30); cu(1.3, 1.75, 3.9, 1.8)
@pic
def dark_room():
    inside('phone'); Phone(x=-.95, y=-.3, z=.72, s=1.1, turn=10, glow=20); Owner(x=2.1, z=2.0, s=.85, px=-1, pz=-.1, es=1.1); e = SET['pic'] = empty(None, (.62, -.25, 1.72)); box((1.9, .1, 1.5), '#F2C230', e, (0, .06, 0), bev=.04, emit=.25); box((1.74, .06, 1.34), '#6F7FB8', e, bev=.01, emit=.45)
    SET['night'] = box((1.74, .05, 1.34), '#0B0E1C', e, (0, -.03, 0), bev=.01); SET['lamp'] = ball(.1, '#FFE27A', e, (0, -.1, .5), emit=2.5); cyl(.012, .2, INK, e, (0, -.08, .62)); box((1.1, .1, .07), '#8A5A34', e, (0, -.14, -.42), bev=.01, emit=.2); box((.5, .05, .32), '#C9D2E0', e, (0, -.2, -.22), bev=.03, emit=.35)
    SET['gl'] = box((.66, .02, .46), NEON, e, (0, -.1, -.2), bev=.05, emit=.9); SET['wr'] = Owner(x=.62, y=-.4, z=1.83, s=.55, pz=-.8); cu(.55, 1.72, 4.0, 1.75)
@pic
def tie_boast(): inside('dark'); trio(dict(px=1, lid=.5, sm=-.3), dict(mo=.7, sm=.9, br=14, lid=.2, la=130, ra=65, hroll=-8, pz=.4), dict(px=-1, pz=.8, **W8)); cu(-.05, 1.75, 3.7, 1.85)
@pic
def tie_sad(): inside('dim'); trio(dict(px=1, lid=.35, br=-6), dict(lid=.45, pz=-1, sm=-.9, br=-20, la=4, ra=4, bend=-4, hroll=10), dict(px=-1, pz=.5)); spot(-.1, 160, (.75, .8, 1)); cu(-.05, 1.75, 3.7, 1.85)
@pic
def tie_proud(): inside('dark'); trio(dict(px=1, **W8), dict(mo=.25, sm=1, br=14, lid=.3, la=65, ra=65, pz=.5, head=16, px=.7, sq=1.05), dict(px=.6, pz=.7)); Hand(x=1.55, y=-.55, z=1.85, b=-78, c=10, curl=.25, slen=1.6); [ball(.045, '#C22A12', None, (1.0+.05*i, -.7, 1.84+.05*i)) for i in range(3)]; cu(.2, 1.85, 3.9, 1.85)
@pic
def tie_wipe(): inside('dark'); trio(dict(px=1, **W8), dict(W8, stain=1, sm=-.9, mo=.35, px=.6, pz=-1, la=80, ra=80, bend=-6), dict(px=-.6, pz=.8, **W8)); Hand(x=.72, y=-.5, z=1.12, b=-82, curl=.35, slen=1.6); cu(.2, 1.75, 3.9, 1.8)
@pic
def tie_stained(): inside('dark'); trio(dict(px=1, lid=.3), dict(stain=1, lid=.5, pz=-1, sm=-.7, br=-10, la=10, ra=100), dict(px=-1, pz=.6)); cu(-.05, 1.65, 3.3, 1.75)
@pic
def red_idea(): inside('phone'); Tie(x=.2, stain=1, **{**W8, 'px': 1, 'sm': -.4}); Owner(x=1.45, z=1.95, star=1, es=1.3, px=-.8, pz=-.6); Hand(x=1.35, y=-.45, z=1.0, b=-68, point=1, slen=1.2); Phone(x=2.6, y=-.1, z=.75, turn=-20); cu(1.0, 1.75, 3.9, 1.8)
@pic
def logo3w():
    inside('on'); box((1.9, .08, 1.9), '#FFFFFF', None, (-.1, .3, 1.55), bev=.03); [cyl(r, .05, c, None, (-.1, .24-.02*i, 1.55), (90, 0, 0)) for i, (r, c) in enumerate(((.72, RED), (.6, '#FFFFFF')))]; text("간", .75, RED, None, (-.1, .16, 1.55)); [box((.07, .04, .3-.06*i), RED, None, (-.5+.35*i, .17, .8-.03*i), bev=.02) for i in range(3)]
    Hand(x=.95, y=-.25, z=1.0, b=-40, curl=.75, slen=1.3); cyl(.03, .9, WOOD, None, (.6, -.35, 1.5), (0, -42, 0)); ball(.09, RED, None, (.3, -.35, 1.83)); [calendar(x, z, t, .5, a) for x, z, t, a in ((-2.1, 2.15, "1주", -6), (-1.75, 1.35, "2주", 7), (2.0, 2.0, "3주", 5))]; Phone(x=2.15, y=-.3, z=.45, turn=-16, lid=.5, glow=6); camera((.1, -5.3, 1.65), (0, 0, 1.25), 38)
@pic
def not_dry(): inside('on'); box((1.5, .08, 1.5), '#FFFFFF', None, (-.55, .1, 1.6), (0, -5, 0), bev=.03); cyl(.58, .05, RED, None, (-.55, .03, 1.6), (90, 0, 0)); cyl(.47, .05, '#FFFFFF', None, (-.55, .01, 1.6), (90, 0, 0)); text("간", .6, RED, None, (-.55, -.03, 1.6)); [box((.07, .04, .34-.08*i), RED, None, (-.9+.3*i, -.02, .95), bev=.02) for i in range(3)]; Owner(x=1.15, z=1.95, lid=.2, px=-1, es=1.12, br=-6); Hand(x=.5, y=-.35, z=1.1, b=-50, curl=0, slen=1.2); Phone(x=2.25, y=-.2, z=.7, turn=-20, lid=.55, glow=8); cu(.5, 1.7, 4.3, 1.7)
@pic
def cards(): inside('on'); cardpile(170, 4, 1.15); Padding(x=-1.6, z=2.4, px=.6, pz=-.6, lo=50, ro=50, **{k: v for k, v in W8.items()}); Tie(x=.0, z=2.3, stain=1, la=150, ra=150, sm=-.4, mo=.4, **W8); Sock(x=1.35, z=.72, y=-.35, px=-.5, pz=-.8, mo=.25, mw=.7, **W8); bcard(None, (1.25, -1.05, .92), (-20, 0, -4), .95); wide(0, 1.15, -6.0, 1.7)
@pic
def card_read(): inside('on'); cardpile(120, 8, .75); Sock(x=.35, z=.55, y=-.1, px=-1, pz=-.3, sm=.1, mo=.3, mw=.7, **W8); bcard(None, (-.62, -.3, 1.25), (0, -6, 8), 1.7); cu(-.1, 1.35, 3.5, 1.45)
@pic
def pad_ten(): inside('on'); cardpile(110, 9, .8); Padding(x=-.65, z=2.62, lid=.4, px=.9, sm=-.3, mo=.25, br=4, head=12, rf=50, rb=70); bcard(None, (-.25, -.3, 2.52), (-20, 12, 0), .7); Tie(x=.75, stain=1, px=-.4, pz=-.5, lid=.2); cu(-.2, 1.85, 3.9, 1.85)
@pic
def brand(): inside('phone'); cardpile(110, 10, .75); Phone(x=-.1, y=-.3, z=.72, s=1.25, mo=.5, glow=24); Owner(x=1.3, z=1.95, px=-1, pz=-.2, es=1.1); Sock(x=-1.3, z=.6, px=1, pz=.1, **W8); cu(.2, 1.65, 4.2, 1.7)
@pic
def ask_me(): inside('phone'); cardpile(90, 11, .6); Owner(x=.9, z=1.95, star=1, px=-.9, pz=-.3, es=1.22, br=-10); Hand(x=1.75, y=-.25, z=1.1, point=1, b=-38, c=190, slen=1); Phone(x=-.3, y=-.2, z=.72, turn=14, s=1.1, glow=24); cu(.6, 1.7, 3.9, 1.75)
@pic
def putdown(): inside('phone'); cardpile(90, 11, .6); Owner(x=.9, z=1.95, lid=.5, px=.4, pz=-1, br=-10); leg(None, (1.5, -.55, .95), (0, 50, 0), 1.15); Hand(x=2.0, y=-.45, z=.95, b=-62, curl=.7, slen=1.2); Phone(x=-.3, y=-.2, z=.72, turn=14, s=1.1, glow=24, lid=.1); cu(.6, 1.6, 3.9, 1.7)
@pic
def cards_hold(): inside('phone', .3); Padding(x=-1.15, px=1, br=-8, sm=-.6, **{'es': 1.15}); Owner(x=1.45, z=1.95, star=1, es=1.25, px=-.8); Hand(x=.6, y=-.5, z=.85, c=180, curl=.5, slen=1.0); [bcard(None, (.3+.12*i, -.7-.012*i, 1.5), (0, -36+14*i, 0), .8) for i in range(6)]; Phone(x=2.6, y=-.1, z=.75, turn=-20); cu(.35, 1.75, 4.2, 1.8)
@pic
def pad_again(): inside('dark', .4); Padding(x=-1.0, hand=1, lo=42, len=1.15, lid=.5, px=1, sm=-.9, br=12, head=10, mo=.15); Tie(x=.3, stain=1, px=-1, sm=.6, lid=.2); drawer(1.35); Sock(x=1.35, z=.5, px=-1, **W8); cu(-.6, 1.9, 3.9, 1.85)
def street():
    box((20, .1, 10), '#9ADBFF', None, (0, 5, 3), bev=0, emit=.3); [box((1.9, .8, h), c, None, (x, 4.2, h/2-1.4), bev=.03) for x, h, c in ((-1.2, 2.6, '#F2D08A'), (.8, 3.3, '#E7A9B5'), (2.9, 2.7, '#9CC3B2'), (5, 3.5, '#8FA9D6'))]; [box((.34, .05, .4), '#FFF3C4', None, (x+d, 3.78, z), bev=.01) for x in (-1.2, .8, 2.9) for d in (-.45, .45) for z in (.0, .75)]
    box((3.2, 2, 6), '#D98B6A', None, (-2.9, 1.0, 1.5), bev=.03); [box((.9, .03, .05), '#B56F50', None, (-3.9+.95*(i % 3)+.4*((i//3) % 2), -.02, -.8+.42*(i//3)), bev=0) for i in range(27)]
    box((1.7, .14, 1.9), '#FFFFFF', None, (-2.35, -.02, 1.65), bev=.03); box((1.45, .1, 1.65), '#2A1F33', None, (-2.35, -.07, 1.65), bev=.01); box((.72, .08, 1.65), '#8FC7E8', None, (-2.72, -.12, 1.65), bev=.02); box((.95, .07, 1.7), '#8FC7E8', None, (-2.45, -.62, 1.65), bev=.02); [box((.8, .03, .06), '#FFFFFF', None, (-2.45, -.67, 1.1+.28*i), bev=.01) for i in range(5)]; box((2.1, .8, .12), '#FFFFFF', None, (-2.25, -.3, .66), bev=.03); light(520, .7)
def sleeve(x, z, b, y=-.3, hand=True, curl=.2):
    """창밖으로 나온 패딩 팔."""
    e = empty(None, (x, y, z), (0, b, 0)); [box((.4-.01*i, .44, .34), Padding.C, e, (0, 0, .3*i), bev=.14) for i in range(5)]; box((.34, .4, .12), Padding.C2, e, (0, 0, 1.4), bev=.05)
    if hand: box((.24, .2, .24), SKIN, e, (0, 0, 1.56), bev=.07); [box((.055, .1, .22), SKIN, e, (-.09+.06*i, 0, 1.76), (0, -14+9*i, 0), bev=.025) for i in range(4)]; box((.07, .1, .18), SKIN, e, (.16, 0, 1.58), (0, 50, 0), bev=.03)
    return e
@pic
def throw():
    street(); sleeve(-2.0, 1.5, 62); r = random.Random(2); [bcard(None, (-.1+r.uniform(0, 3.2), r.uniform(-.8, .6), 2.7-r.uniform(0, 2.3)), (r.randint(-50, 50), r.randint(-60, 60), r.randint(-50, 50)), .6) for i in range(26)]; camera((0, -6.2, 1.5), (-.1, 0, 1.15), 38)
@pic
def pigeon1(): street(); sleeve(-2.35, 1.3, 30, curl=0); Pigeon(x=-1.45, y=-.35, z=.72, turn=38, s=.95, nod=10, card=1); camera((-1.1, -4.2, 1.7), (-1.5, 0, 1.15), 38)
@pic
def coo(): street(); Pigeon(x=-1.55, y=-.35, z=.72, turn=14, s=1.15, head=-8); bcard(None, (-2.45, -.45, .76), (-75, 0, 12), .8); bubblebox("구구.", -.55, -.3, 2.05, .26); camera((-1.1, -3.9, 1.6), (-1.35, 0, 1.25), 38)
@pic
def pad99(): inside('day', .5); Padding(x=-.95, px=-1, lid=.3, sm=-.2, mo=.3, br=4, head=-16, rf=30, rb=90); Tie(x=.3, stain=1, px=-1, **W8); drawer(1.35); Sock(x=1.35, z=.5, px=-1, **W8); cu(-.4, 1.9, 4.0, 1.85)
@pic
def returned():
    inside('day', .9); cardpile(150, 6, .95, 2.6); [Pigeon(x=x, y=y, z=z, turn=t, s=.72, wing=w, card=c) for x, y, z, t, w, c in ((-2.3, .3, 1.6, 40, 75, 1), (-1.35, .2, 1.85, 20, 80, 0), (-.55, -.35, .62, 15, 0, 1), (.75, -.4, .55, -25, 0, 1))]; Owner(x=2.1, z=1.95, star=1, es=1.3, px=-.8, pz=-.3); wide(-.2, 1.15, -6.0, 1.7)
@pic
def revisit(): inside('phone', .3); cardpile(130, 7, .8); Owner(x=.9, z=1.95, star=1, es=1.35, px=-.5); [Hand(x=x, y=-.25, z=1.25, b=b, curl=0, c=180, slen=1.1) for x, b in ((.0, -14), (1.8, 14))]; Phone(x=2.65, y=-.2, z=.72, turn=-20, lid=.3); Pigeon(x=-1.15, y=-.4, z=.62, turn=35, s=.8, head=15); cu(.7, 1.7, 4.2, 1.8)
@pic
def noface(): inside('phone'); cardpile(80, 12, .55); Phone(x=.1, y=-.3, z=.72, s=1.25, mo=.5, glow=24); Owner(x=1.45, z=1.95, px=-1, pz=-.3, es=1.25, br=-4); cu(.6, 1.65, 3.8, 1.7)
@pic
def typing(): inside('phone'); laptop([("포기하지", .4, 1.1, RED), ("마세요!", .4, .6, RED)], (.1, .1, .5), (-4, 0, 0), .92, glow=16); box((3.2, 1.6, .5), '#7A5240', None, (.1, -.2, .24), bev=.04); [Hand(x=x, y=-1.05, z=.72, a=40, b=b, curl=.35, slen=.9) for x, b in ((-.55, 14), (.75, -14))]; Owner(x=2.15, y=.2, z=1.95, star=1, es=1.1, px=-1, pz=-.4); camera((.3, -4.9, 2.0), (.45, 0, 1.15), 38)
def view(n, a, b, c):
    inside('phone'); laptop([("포기하지 마세요!", .2, 1.2, INK), ("조회수  %d" % n, .44, .68, RED if n else '#5A6478')], (.15, .5, .78), (-4, 0, 0), 1.0, glow=20); box((3.2, 1.2, .78), '#7A5240', None, (.15, .3, .38), bev=.04)
    Padding(x=-1.75, z=2.6, y=-.1, head=22, turn=12, **a); Tie(x=1.95, z=2.72, y=-.1, stain=1, head=-22, turn=-10, **b); Sock(x=1.15, y=-.75, z=.6, s=.7, turn=-20, **c); camera((.1, -6.1, 1.85), (.1, 0, 1.38), 38)
@pic
def view0(): view(0, dict(px=1, pz=-.5, sm=-.3, **W8), dict(px=-1, pz=-.5, sm=-.3, **W8), dict(px=-1, sm=-.3, **W8))
@pic
def view1(): view(1, dict(px=1, sm=1, mo=.5, lo=60, ro=40, **W8), dict(px=-1, sm=1, mo=.9, la=150, ra=150, **W8), dict(px=-1, sm=1, mo=.5, toe=35, **W8))
@pic
def its_me(): inside('phone'); Phone(x=.4, y=-.3, z=.75, s=1.2, lid=.3, sm=.5, mo=.3, glow=24); Tie(x=-.95, stain=1, px=1, lid=.45, sm=-.7, br=-8, la=10, ra=10, head=14); Owner(x=1.6, z=1.95, lid=.35, px=-1, br=-10); cu(.35, 1.75, 4.0, 1.75)
@pic
def anyone(): inside('phone'); Phone(x=-.1, y=-.35, z=.75, s=1.25, mo=.45, glow=24); Owner(x=1.3, z=1.95, lid=.1, pz=-.7, px=-.6, br=-12, es=1.1); drawer(-1.45); Sock(x=-1.45, z=.5, px=1, pz=.1, sm=-.3); cu(.2, 1.65, 4.0, 1.7)
@pic
def listen(): inside('dark'); [bubblebox("타닥", x, .6, z, .15, '#FFE27A', rot=(0, a, 0)) for x, z, a in ((2.3, 2.35, 8), (2.65, 1.75, -6), (2.2, 1.2, 5))]; Padding(x=-.9, roll=-7, head=30, px=1, lid=.2, sm=-.1); Tie(x=.45, roll=-9, head=32, px=1, stain=1, ra=120, lid=.1, sm=-.1); drawer(1.45); Sock(x=1.5, z=.5, roll=8, turn=16, px=1, mo=.25, mw=.7, **W8); wide(.5, 1.2, -5.3)
@pic
def town(): cabinets('type'); camera((0, -6.6, 2.1), (0, .8, 1.55), 38)
@pic
def same(): cabinets('type'); camera((-.3, -5.2, 1.9), (0, .8, 1.62), 38)
@pic
def nothing(): inside('phone'); Owner(x=1.2, z=1.95, lid=.4, px=.9, pz=.3); Hand(x=2.05, y=-.25, z=1.15, b=26, curl=0, c=180, slen=1.0); Phone(x=.1, y=-.3, z=.75, turn=12, s=1.15, glow=24); drawer(-1.2); Sock(x=-1.2, z=.5, px=1, lid=.2); cu(.5, 1.7, 4.0, 1.75)
@pic
def msg_in(): msg("내일 여섯 시 배달\n괜찮으세요?", "", pad=W8, tie=W8)
@pic
def msg_ne(): msg("내일 여섯 시 배달\n괜찮으세요?", "네", pad=dict(sm=.2), tie=dict(sm=.6, la=60))
@pic
def msg_nep(): msg("내일 여섯 시 배달\n괜찮으세요?", "넵", pad=dict(sm=-.2, br=12), tie=dict(sm=-.1, **W8))
@pic
def msg_bang(): msg("내일 여섯 시 배달\n괜찮으세요?", "넵!", pad=dict(W8, sm=.9, lo=50), tie=dict(W8, sm=1, la=150, ra=150))
@pic
def hush(): inside('phone'); Padding(x=-.75, px=.8, lid=.25, sm=-.1, mo=.2, mw=.6, br=8, head=12, rf=62, ro=-22, rb=70); Tie(x=.5, stain=1, px=-.8, **W8); drawer(1.5); Sock(x=1.5, z=.5, px=-1, pz=.5, **W8); cu(.05, 1.85, 4.1, 1.8)
def crowd(a, b, c, fx=()):
    """화면 앞에 붙은 세 얼굴. 빛은 앞 아래 휴대폰에서."""
    inside('dim', extra=False); Padding(x=-1.05, z=2.62, y=-.1, **a); Tie(x=.15, z=2.55, y=-.35, stain=1, **b); drawer(1.25, .85); Sock(x=1.2, z=.85, y=-.25, **c); area((.1, -2.6, .7), (.1, 0, 1.8), 34, 1.2, (.65, .88, 1)); camera((.1, -4.3, 1.5), (.1, 0, 1.5), 38)
    for t, x, z, r in fx: bubblebox(t, x, -.4, z, .22, '#FFE27A', rot=(0, r, 0))
@pic
def c_ne(): crowd(dict(pz=-.8, px=.3, sm=.1, **W8), dict(mo=.9, sm=.9, pz=-.6, ra=155, la=60, **W8), dict(pz=-.5, px=-.3, sm=.3, **W8))
@pic
def c_nep(): crowd(dict(pz=-.8, px=.3, sm=-.2, **W8), dict(pz=-.8, sm=-.2, la=70, ra=70, **W8), dict(mo=.7, sm=.8, pz=-.3, roll=-6, toe=30, **W8))
@pic
def c_bang(): crowd(dict(pz=-.6, sm=.9, mo=.4, lo=60, ro=30, **W8), dict(mo=1, sm=1, ra=165, la=165, pz=-.4, **W8), dict(mo=.5, sm=.9, toe=35, **W8))
@pic
def c_gone(): msg("내일 여섯 시 배달\n괜찮으세요?", "넵!", pad=dict(lid=.45, pz=-1, sm=-.9, br=-12, hroll=8), tie=dict(lid=.5, pz=-1, sm=-1, br=-20, la=5, ra=5, bend=-5, hroll=12))
@pic
def hour():
    inside('phone'); Padding(x=-1.35, lid=.95, hroll=14, roll=-5, sm=0, mo=.2, mw=.6); Tie(x=-.3, lid=.95, roll=5, hroll=-18, sm=0, stain=1); drawer(.7); Sock(x=.6, z=.5, lid=.95, roll=-12, sm=0); cyl(.42, .08, '#FFFFFF', None, (2.55, .5, 2.15), (90, 0, 0)); cyl(.46, .06, RED, None, (2.55, .53, 2.15), (90, 0, 0)); box((.04, .03, .3), INK, None, (2.55, .44, 2.28), bev=.01); box((.04, .03, .2), INK, None, (2.62, .44, 2.1), (0, 120, 0), bev=.01)
    Owner(x=1.75, z=1.75, lid=.25, pz=-1, px=-.1, s=.9); Phone(x=1.8, y=-.6, z=.55, turn=175, s=.85, glow=24); Hand(x=1.8, y=-.75, z=.35, curl=.6, slen=.7); Chicken(x=2.75, y=-.3, z=.3, s=.75, lid2=60); wide(.3, 1.15, -6.0)
@pic
def replying():
    """생각보다 더 좋아했대요: 내 짐작 막대와 실제 막대."""
    inside('phone'); Phone(x=-1.45, y=-.25, z=.7, s=1.0, turn=12, glow=24); Owner(x=2.02, z=2.05, s=.85, es=1.1, px=-1, br=-10)
    for k, (x, h, c, t) in enumerate(((.0, .5, '#8B95A8', "내 짐작"), (1.12, 1.1, '#FF6B7A', "실제"))): e = empty(None, (x, -.1, 1.14)); SET['bar%d' % k] = e; box((.62, .4, h), c, e, (0, 0, h/2), bev=.06, emit=.4); SET['lb%d' % k] = bubblebox(t, x, -.45, .93, .17, '#FFF1D6')
    cu(.35, 1.62, 4.2, 1.7)
@pic
def ne_ai(): inside('dim'); Phone(x=.2, y=-.4, z=.65, s=1.45, mo=.25, glow=24); Owner(x=1.55, z=1.95, px=-1, pz=-.1, es=1.3); cu(.55, 1.65, 3.4, 1.65)
@pic
def ne_mad(): inside('phone'); Owner(x=.75, z=1.95, px=-1, pz=-.4, es=1.42, br=10); Hand(x=.55, y=-.6, z=.95, b=-72, point=1, slen=1.5); Phone(x=-.95, y=-.3, z=.75, s=1.15, turn=14, glow=24, es=1.2); cu(.1, 1.65, 3.7, 1.7)
@pic
def wave_mad(): inside('phone'); Owner(x=.6, z=1.95, px=-.8, es=1.35, br=16); [Hand(x=x, y=-.3, z=1.25, b=b, curl=0, c=180, slen=1.2) for x, b in ((-.25, -18), (1.45, 18))]; text("~", 1.1, NEON, None, (2.3, -.2, 1.75), emit=1.5, ext=.02); Phone(x=-1.15, y=-.3, z=.75, s=1.1, turn=16, glow=24, lid=.1, es=1.15); cu(.35, 1.7, 4.0, 1.75)
def board(rows, face=False):
    inside('on'); p = Padding(x=-.15, y=.1, z=3.35, s=1.35, turn=180, lo=34, ro=34); [text(t, s, '#FFFFFF', None, (-.15, -.44, z), emit=.5) for t, s, z in rows]
    Tie(x=-1.95, y=-.1, head=22, px=1, stain=1, **W8); drawer(1.75); Sock(x=1.75, z=.5, turn=-16, px=-1, pz=.6, **W8)
@pic
def board1(): board([("네. = 벽", .32, 1.72)]); Hand(x=.95, y=-.65, z=.95, b=-22, curl=.7, slen=1.2); cyl(.03, .28, '#FFFFFF', None, (.72, -.78, 1.48), (0, 30, 0)); camera((0, -5.6, 1.7), (-.05, 0, 1.25), 38)
@pic
def board2(): board([("네. = 벽", .25, 1.95), ("넵 = 군대", .25, 1.62), ("네네 = 끝", .25, 1.28)]); Hand(x=.98, y=-.65, z=.6, b=-16, curl=.7, slen=1.2); camera((.35, -5.0, 1.45), (0, 0, 1.3), 38)
@pic
def board3(): inside('on'); Padding(x=-.5, y=.1, z=3.35, s=1.35, turn=180, lo=34, ro=34); text("넹", .62, '#FFE27A', None, (-.5, -.44, 1.6), emit=.8); [cyl(r, .02, RED, None, (-.5, -.4+.008*i, 1.6), (90, 0, 0)) for i, r in enumerate((.48,))]; cyl(.43, .03, Padding.C, None, (-.5, -.405, 1.6), (90, 0, 0)); Owner(x=1.1, y=-.3, z=1.9, es=1.25, br=12, px=-.8); Hand(x=.95, y=-.75, z=.8, b=-46, point=1, slen=1.3); box((1.5, .4, 2.6), '#54375F', None, (1.35, .2, 1.5), bev=.15); cu(.1, 1.6, 4.3, 1.65)
@pic
def gasp(): inside('on'); trio(dict(mo=.9, lf=70, rf=70, lb=75, rb=75, lo=-8, ro=-8, px=.2, sm=-.3, es=1.3, bz=1, br=-8), dict(mo=.9, la=150, ra=150, es=1.3, bz=1, br=-4, stain=1), dict(mo=.7, es=1.3, bz=1, br=-18, toe=25, px=-.3)); wide(-.3, 1.3, -5.2, 1.7)
@pic
def sock_tell(): inside('dark'); trio(dict(px=1, pz=-.5, br=-6), dict(px=.9, pz=-.7, stain=1, br=-8, head=14), dict(lid=.35, pz=-.9, px=-.2, sm=-.7, mo=.2, mw=.6, br=-22, toe=-4)); spot(.95, 120, (1, .92, .8)); cu(.8, 1.35, 3.3, 1.5)
@pic
def pad_period(): inside('dark'); trio(dict(px=1, pz=-.6, mo=.3, br=8, head=18, bow=-4, **{'es': 1.1}), dict(px=.9, pz=-.7, stain=1, **W8), dict(px=-.8, pz=.6, br=-20)); cu(-.95, 1.95, 3.6, 1.9)
@pic
def sock_yes(): inside('dim'); drawer(.2); Sock(x=.2, z=.5, lid=.5, pz=-1, sm=-.9, br=-24, roll=-4); box((.2, .2, .2), '#FFFFFF', None, (.95, -.3, .62), bev=.09, emit=.4); spot(.25, 150, (.8, .85, 1)); cu(.3, 1.25, 2.9, 1.35)
@pic
def pat(): inside('dark'); Padding(x=-1.0, lid=.4, px=1, pz=-.6, br=-16, sm=-.6, head=14); Tie(x=.35, z=2.6, stain=1, ra=42, la=10, lid=.35, px=1, pz=-.9, br=-16, sm=-.5, head=14, bend=-3, roll=-4); drawer(1.2); Sock(x=1.25, z=.5, lid=.55, pz=-1, sm=-.8, br=-24, roll=-5); cu(.25, 1.7, 4.1, 1.7)
@pic
def half_hour(): inside('phone'); Phone(x=-.1, y=-.35, z=.75, s=1.25, mo=.5, es=1.12, glow=24); Owner(x=1.3, z=1.95, px=-1, es=1.25, br=-6); box((.34, .5, .2), '#FFFFFF', None, (1.0, -.4, .95), (0, 20, 0), bev=.05); Hand(x=1.75, y=-.35, z=.7, b=-50, curl=.7, slen=1); cu(.5, 1.65, 3.9, 1.7)
@pic
def writeit(): inside('phone'); Phone(x=.1, y=-.45, z=.62, s=1.5, mo=.45, glow=26, sm=.8); Owner(x=1.65, z=2.0, star=1, px=-1, pz=-.2, es=1.2); cu(.5, 1.65, 3.6, 1.65)
@pic
def whosee(): inside('phone'); Owner(x=.8, z=1.95, lid=.35, px=-.5, pz=-.7, br=-14); Hand(x=1.7, y=-.25, z=1.1, b=20, curl=.1, c=180, slen=1.0); Phone(x=-.35, y=-.3, z=.75, s=1.15, turn=12, glow=24); cu(.5, 1.7, 3.7, 1.75)
@pic
def audience(): inside('phone'); Padding(x=-1.25, z=2.45, pz=.1, px=1, sm=0, rf=55, lf=55, lb=60, rb=60, lo=-4, ro=-4, **W8); Tie(x=-.05, z=2.45, px=1, sm=0, stain=1, la=25, ra=25, **W8); drawer(1.05); Sock(x=1.05, z=.5, px=1, pz=.5, sm=0, **W8); [ball(.06, NEON, None, (x, -.55, z), emit=.4) for x, z in ((-.78, 1.95), (.42, 1.85), (1.42, 1.3))]; cu(-.05, 1.65, 4.5, 1.7)
@pic
def lonely(): inside('phone'); Owner(x=1.0, z=1.95, lid=.3, px=-1, pz=-.5, br=-16, es=1.15, tear=0); Hand(x=.55, y=-.5, z=1.15, b=-62, curl=.1, slen=1.4); Phone(x=-.45, y=-.25, z=.75, s=1.15, turn=10, lid=.35, glow=24); cu(.3, 1.7, 3.8, 1.75)
def upload(pt, btn="올리기", h=.0, rows=None):
    inside('phone'); laptop(rows or [("네와 넵 사이에서", .26, 1.2, INK), ("한 시간째인 사람에게", .26, .86, INK)], (0, .1, .5), (-4, 0, 0), 1.18, button=btn, glow=18); box((4.2, 1.6, .5), '#7A5240', None, (0, 0, .24), bev=.04); Hand(x=1.35+pt, y=-.55+h*.3, z=.42+h, b=-50, a=-8, point=1, slen=1.3); camera((.15, -4.5, 1.75), (.1, 0, 1.28), 38)
@pic
def btn_shake(): upload(.12, h=.06)
@pic
def onlyme(): inside('phone'); Owner(x=.9, z=1.95, px=-.8, pz=-.6, es=1.28, br=-14); Hand(x=.15, y=-.4, z=.85, b=-20, point=1, c=10, slen=1); Phone(x=2.1, y=-.2, z=.72, turn=-18, s=1.1, glow=26); [Owner(x=x, y=1.2, z=z, s=.34, px=p) for x, z, p in ((-.9, 2.4, 1), (-1.4, 1.7, 1), (-.4, 1.9, 1), (2.9, 2.4, -1), (2.0, 2.55, -1))]; cu(.65, 1.7, 3.9, 1.75)
@pic
def tshirt():
    """민망한 티셔츠를 입은 사람(몸만)과, 둘러싼 눈들."""
    inside('dim', extra=False); P = '#FF8FB1'; e = SET['shirt'] = empty(None, (.3, 0, 2.35)); cyl(.02, .3, '#C9CFD8', e, (0, 0, .0)); cyl(.02, .9, '#C9CFD8', e, (0, 0, -.16), (0, 90, 0)); box((1.05, .3, 1.15), P, e, (0, 0, -.75), bev=.08, emit=.15); [box((.5, .29, .36), P, e, (k*.62, 0, -.38), (0, k*34, 0), bev=.08, emit=.15) for k in (-1, 1)]; box((.34, .32, .1), '#D9628A', e, (0, -.01, -.2), bev=.04)
    text("나만 봐", .3, RED, e, (0, -.17, -.62), emit=.3); h = heart(0, 0, 0, 1.1); h.parent = e; h.location = (0, -.16, -1.02)
    SET['eyes'] = [Owner(x=x, y=.3, z=z, s=s, px=(1 if x < .3 else -1), pz=(.6 if z < 1.3 else -.2)) for x, z, s in ((-1.55, 2.35, .55), (-1.75, 1.6, .62), (-1.05, 1.15, .5), (-.85, 1.95, .5), (1.5, 2.45, .5), (2.15, 1.95, .6), (1.55, 1.5, .55), (2.25, 1.15, .5))]; cu(.3, 1.72, 4.1, 1.75)
@pic
def regret(): inside('phone'); Owner(x=.7, z=1.95, lid=.5, pz=-.8, px=.5, br=-20); Phone(x=-.6, y=-.25, z=.75, s=1.1, turn=12, lid=.3, glow=24); Padding(x=2.05, px=-1, lid=.5, br=14, sm=-.6, head=-14); cu(.7, 1.75, 4.0, 1.75)
@pic
def onlyone(): inside('dark'); Padding(x=-.5, px=.9, lid=.45, br=16, sm=-.8, mo=.35, head=12, rf=40, ro=16, rb=90); Tie(x=.75, stain=1, px=-1, lid=.15); Owner(x=1.85, z=1.95, lid=.5, px=-1, s=.9); cu(.2, 1.9, 4.0, 1.85)
@pic
def count2(): inside('phone'); trio(dict(px=1, sm=-.2, **W8), dict(mo=.9, sm=.7, la=70, ra=158, px=.8, stain=1, br=14, hroll=-8), dict(px=1, sm=-.2, **W8)); Owner(x=2.15, z=1.95, lid=.1, es=1.2, px=-.6, br=-14); wide(.15, 1.3, -5.4, 1.7)
@pic
def when(): inside('phone'); trio(dict(px=1, lid=.3, sm=-.6, br=14), dict(px=1, sm=-.5, stain=1, ra=158, lid=.3, head=14), dict(mo=.35, mw=.7, px=-.9, pz=.8, toe=20, **W8)); cu(.6, 1.45, 3.7, 1.6)
@pic
def hide():
    inside('dim', .03); Padding(x=-.9, lid=.95, lf=95, rf=95, lo=-12, ro=-12, lb=55, rb=55, sm=-.8, br=-16); Tie(x=.3, lid=.95, la=160, ra=160, stain=1, sm=-.9, br=-16); drawer(1.3); Sock(x=1.3, z=.5, lid=.95, sm=-.8, br=-22); Owner(x=-1.95, y=.3, z=1.5, s=.75, lid=.55, px=1); Phone(x=2.15, y=-.3, z=.4, s=.8, turn=-14, lid=.9, glow=12); wide(0, 1.2, -5.6)
@pic
def curse(): inside('phone'); Padding(x=-1.0, lf=95, lo=-12, lb=55, rf=20, lid=.5, px=1, sm=-.5, br=-14); Tie(x=.1, la=150, ra=20, lid=.4, px=1, sm=-.6, br=-14, stain=1); drawer(1.1); Sock(x=1.1, z=.5, lid=.3, px=.9, sm=-.5, mo=.2, mw=.6, br=-24); Phone(x=2.15, y=-.25, z=.6, turn=-14, glow=26); cu(.7, 1.45, 4.0, 1.6)
def noti(rows, es=1):
    """깜깜한 데서 휴대폰만 번쩍인다."""
    inside('dim', .05); Phone(x=-1.15, y=-.2, z=.66, s=1.15, turn=8, glow=34, sm=1); SET['nt'] = [bubblebox(t, x, -.35, z, .2, c, rot=(0, a, 0)) for t, x, z, c, a in rows]; Owner(x=1.55, z=1.3, es=es, px=-.9, pz=.5, star=1); cu(.35, 1.72, 4.1, 1.75)
@pic
def noti1(): noti([("저도 한 시간 걸려요", .85, 2.15, '#FFFFFF', -3)], 1.3)
@pic
def noti2(): noti([("저는 넵을 네로\n고치다 잠들었어요", .85, 2.15, '#FFE27A', 3)], 1.25)
@pic
def noti3(): noti([("저도요", -.05, 2.5, '#FFFFFF', -5), ("저는 퇴사했어요", .85, 2.02, '#FF9DB0', -3), ("저도", 1.9, 2.52, '#FFFFFF', 4)], 1.3)
@pic
def toofar(): inside('phone'); Owner(x=.9, z=1.95, es=1.4, px=-.9, br=-12); Hand(x=.15, y=-.3, z=1.2, b=-12, curl=0, c=180, slen=1.1); Phone(x=-.95, y=-.25, z=.75, s=1.1, turn=12, glow=28); Tie(x=2.1, stain=1, px=-1, sm=-.4, mo=.3, **W8); cu(.55, 1.75, 4.0, 1.75)
@pic
def town_open(): cabinets('open'); camera((0, -6.6, 2.1), (0, .8, 1.55), 38)
@pic
def notalone(): inside('phone', .28); Owner(x=.6, z=1.95, star=1, pz=.5, px=-.6, br=-12, es=1.2); [Owner(x=x, y=1.25, z=z, s=.42, px=-.1, star=1) for x, z in ((-1.3, 2.4), (-.9, 1.55), (1.9, 2.45), (2.5, 1.6))]; Phone(x=-.4, y=-.25, z=.62, s=1.0, turn=12, glow=34, lid=.1); cu(.6, 1.75, 4.0, 1.75)
def pot(x=0, y=-.1, z=.5):
    cyl(.85, .75, '#3A4050', None, (x, y, z+.38)); cyl(.9, .08, '#C9CFD8', None, (x, y, z+.76)); cyl(.78, .04, '#F7EBD3', None, (x, y, z+.79)); [box((.25, .14, .1), '#C9CFD8', None, (x+k*.98, y, z+.58), bev=.04) for k in (-1, 1)]
@pic
def soup():
    inside('on', .22); box((2.6, 1.6, .5), '#7A5240', None, (.1, 0, .24), bev=.04); pot(.1); [text("네", .36, c, None, (.1+x, -.55+y, 1.42+z), (78, a, 0), ext=.03) for x, y, z, a, c in ((-.42, 0, .0, -14, RED), (.0, .1, .08, 8, '#1E5BD6'), (.45, .05, 0, 18, RED))]; cyl(.035, 1.1, '#C9CFD8', None, (.95, .1, 1.75), (0, 32, 0)); Hand(x=1.35, y=-.05, z=2.3, b=205, curl=.8, slen=1.0); [ball(.09+.03*i, '#FFFFFF', None, (-.35+.3*i, .2, 1.95+.18*i)) for i in range(3)]
    Padding(x=-1.75, px=1, pz=-.6, lid=.2, head=18); Tie(x=2.3, px=-1, pz=-.5, lid=.45, stain=1, sm=-.2, br=8, head=-18, mo=.2); camera((.1, -5.5, 2.2), (.15, 0, 1.3), 38)
@pic
def bigidea(): inside('on', .22); Phone(x=-.3, y=-.3, z=.72, s=1.2, mo=.5, glow=8); box((1.3, 1.0, .5), '#7A5240', None, (1.25, 0, .24), bev=.04); e = empty(None, (1.25, 0, .5)); e.scale = (.62,)*3; n = set(bpy.data.objects); pot(0, 0, 0); [setattr(o, 'parent', e) for o in set(bpy.data.objects)-n]; [text(t, .2, RED, None, (x, -.2, z), (90, a, 0), ext=.01, emit=.2) for t, x, z, a in (("네~", .75, 1.5, -12), ("넵!", 1.3, 1.75, 4), ("네?", 1.85, 1.5, 12), ("네…", 1.0, 2.1, -6), ("넹", 1.65, 2.15, 9))]; cu(.45, 1.6, 4.2, 1.65)
@pic
def sagol(): inside('on', .22); Padding(x=-.5, lid=.45, sm=.7, mo=.25, px=.8, br=2, head=12, lf=45, rf=45, lb=65, rb=65, lo=-6, ro=-6); cyl(.2, .18, '#2A2A2E', None, (-.5, -.85, 1.5), r2=.3); cyl(.27, .02, '#F7EBD3', None, (-.5, -.85, 1.59)); [ball(.07+.02*i, '#FFFFFF', None, (-.15+.1*(i % 2), -.85, 1.8+.16*i)) for i in range(3)]; Tie(x=.85, stain=1, px=-1, lid=.3); cu(.05, 1.8, 4.0, 1.8)
@pic
def mom(): msg("그래.", "", "엄마", '#F6D9D5', pad=W8, tie=W8)
@pic
def freeze(): inside('phone', .22); trio(dict(px=1, sm=-.7, **W8), dict(px=1, sm=-.8, stain=1, la=30, ra=30, **W8), dict(px=1, sm=-.8, **W8)); Owner(x=2.1, z=1.9, es=1.35, pz=-.9, br=-14); Phone(x=2.1, y=-.6, z=.5, turn=178, s=.8, glow=22); wide(.25, 1.25, -5.5, 1.6)
@pic
def today(): inside('phone', .22); Padding(x=-.4, mo=.4, sm=.9, br=6, px=.9, head=12, rf=65, ro=4, rb=12); Tie(x=.9, stain=1, px=1, sm=.5, **W8); Owner(x=1.95, z=1.95, star=1, es=1.15, pz=-.5); cu(.45, 1.85, 4.0, 1.8)
@pic
def stack():
    inside('on', .55); box((2.6, 1.2, .5), '#7A5240', None, (.45, 0, .24), bev=.04)
    for i, (t, c) in enumerate((("네와 넵 사이", '#FFFFFF'), ("엄마의 그래", '#FFE2E0'), ("읽고 사라진 사람", '#E3F0FF'), ("점 세 개의 밤", '#FFF2C4'), ("느낌표 하나의 무게", '#E4F7DF'))): box((2.3, .9, .28), c, None, (.45+.06*(-1)**i, -.1, .65+.3*i), (0, 0, 2*(-1)**i), bev=.03); text(t, .19, INK, None, (.45+.06*(-1)**i, -.58, .65+.3*i), ext=.003)
    Hand(x=2.1, y=-.4, z=1.65, b=-60, curl=.3, slen=1.2); Padding(x=-1.75, px=1, lid=.15, sm=.6, head=14); camera((.15, -5.3, 1.9), (.1, 0, 1.25), 38)
@pic
def dont_say(): inside('day', .6); Padding(x=-.95, px=.8, lid=.2, sm=.3, br=-4, mo=.15, mw=.6, head=14, rf=62, ro=-22, rb=70); Tie(x=.3, stain=1, px=-1, sm=.5, **W8); drawer(1.35); Sock(x=1.35, z=.5, px=-1, sm=.6, **W8); cu(-.25, 1.85, 4.2, 1.85)
@pic
def zero():
    inside('on', .6); Phone(x=-1.35, y=-.3, z=.72, s=1.05, turn=10, glow=8); SET['bars'] = []
    for x, h, c in ((.05, .06, '#8FD0F5'), (.5, .3, '#8FD0F5'), (.95, .6, '#58B86B'), (1.4, .95, '#F2C230'), (1.85, 1.35, RED)): e = empty(None, (x, .1, .45)); box((.34, .3, h), c, e, (0, 0, h/2), bev=.05); SET['bars'].append(e)
    box((2.5, .7, .45), '#7A5240', None, (.95, .1, .22), bev=.04); SET['t0'] = text("0명", .28, INK, None, (.05, -.1, .78)); SET['t1'] = text("20만 명", .34, RED, None, (1.6, -.1, 2.08)); cu(.3, 1.6, 4.3, 1.7)
@pic
def day30(): inside('on', .6); calendar(-1.1, 1.65, "30일", .4, -5, 1.35); Phone(x=.2, y=-.3, z=.72, s=1.15, mo=.4, glow=8, lid=.2); Owner(x=1.6, y=-.2, z=1.9, lid=.2, star=1, px=-1); box((1.3, .4, 2.6), '#54375F', None, (1.65, .3, 1.5), bev=.15); cu(.2, 1.6, 4.1, 1.65)
@pic
def milky(): inside('on', .6); box((2.0, 1.4, .5), '#7A5240', None, (.75, -.1, .24), bev=.04); pot(.75, -.2); cyl(.79, .05, '#FFFFFF', None, (.75, -.2, 1.3)); text("네", .4, '#F2C230', None, (.75, -.7, 1.5), (75, 6, 0), ext=.03); [ball(.1+.03*i, '#FFFFFF', None, (.5+.25*i, 0, 1.85+.16*i)) for i in range(3)]; Padding(x=-1.0, px=1, pz=-.5, lid=.3, sm=1, mo=.3, head=18); camera((.1, -4.8, 2.1), (.0, 0, 1.4), 38)
@pic
def crawl(): inside('phone', .5); drawer(-.5, .5); Sock(x=-.5, z=.5, px=.8, pz=-.8, **W8); Phone(x=.95, y=-.7, z=.42, s=1.1, roll=12, mo=.7, es=1.15, glow=34); [box((.05, .03, .26), NEON, None, (.95+k*(.85+.12*i), -.7, 1.1-.25*i), (0, k*62, 0), bev=.01, emit=1) for k in (-1, 1) for i in range(2)]; [bubblebox("띠링", x, -.3, z, .15, '#FFE27A', rot=(0, a, 0)) for x, z, a in ((2.15, 2.15, 8), (-.1, 2.2, -9))]; Padding(x=-1.85, px=1, pz=-.7, **W8); cu(.3, 1.5, 4.5, 1.65)
@pic
def myname(): inside('phone', .5); Owner(x=.6, z=1.95, star=1, es=1.42, pz=.2); [Hand(x=x, y=-.3, z=1.3, b=b, curl=1, c=180, slen=1.2) for x, b in ((-.3, -14), (1.5, 14))]; Phone(x=2.2, y=-.25, z=.7, turn=-16, s=1.1, glow=30, sm=1); Sock(x=-1.3, z=.5, sm=1, mo=.5, px=1, **W8); drawer(-1.3); cu(.5, 1.75, 4.1, 1.75)
@pic
def cheer(): inside('on', .6); trio(dict(puff=1.15, lo=150, ro=150, mo=.8, sm=1, **W8), dict(la=165, ra=165, mo=.9, sm=1, roll=10, bend=5, stain=1, **W8), dict(mo=.7, sm=1, z=.72, toe=35, roll=-8, **W8)); confetti(46, 7); wide(-.25, 1.25, -5.9, 1.6)
def fan(rows):
    inside('phone', .5); Phone(x=-1.5, y=-.25, z=.62, s=1.05, turn=10, mo=.6, glow=26, sm=1); e = empty(None, (.45, .1, 1.72), (0, -2, 0)); box((3.3, .08, 1.35), '#FFE27A', e, bev=.05, emit=.12); [text(t, s, c, e, (0, -.06, z), ext=.004) for t, s, z, c in rows]
@pic
def fan1(): fan([("문 앞에 두고 가세요 님", .29, .3, RED), ("사랑해요!", .36, -.28, INK)]); [heart(x, -.2, z, s, a) for x, z, s, a in ((-1.1, 2.5, 1, -10), (2.15, 2.5, 1.2, 10), (2.25, 1.15, .9, 6))]; camera((.1, -5.6, 1.75), (.1, 0, 1.45), 38)
@pic
def request():
    inside('phone', .5); Phone(x=-1.6, y=-.25, z=.62, s=1.05, turn=10, mo=.3, es=.9, glow=24); e = empty(None, (.1, .1, 1.6)); box((2.3, .08, 1.5), '#FFFFFF', e, bev=.04, emit=.3); text("이름", .22, '#5A6478', e, (-.85, -.06, .45)); box((2.0, .04, .5), '#E3F0FF', e, (0, -.05, .02), bev=.04); text("문 앞에 두고 가세요", .22, RED, e, (0, -.08, .02)); text("이 이름으로 올렸어요", .13, '#5A6478', e, (0, -.06, -.48)); Owner(x=2.1, z=1.95, es=1.4, px=-1, pz=-.3, br=-10); cu(.35, 1.65, 4.4, 1.7)
@pic
def turn_head(): inside('dark', .5); trio(dict(px=1, lid=.4, sm=-.4, head=26, br=6), dict(px=1, lid=.35, sm=-.5, head=24, stain=1, br=6), dict(px=1, pz=.5, lid=.2, sm=-.3, turn=22)); Owner(x=2.2, z=1.9, lid=.2, px=-1, pz=-.5, br=-16, es=1.15); wide(.2, 1.25, -5.6, 1.6)
@pic
def fan2(): fan([("문 앞에 두고 가세요 님", .29, .3, RED), ("결혼했어요?", .36, -.28, INK)]); Pigeon(x=2.1, y=-.5, z=.6, turn=-25, s=.75, card=0); box((.9, .7, .6), '#7A5240', None, (2.1, -.4, .3), bev=.04); [heart(x, -.2, z, s, a) for x, z, s, a in ((-1.1, 2.5, 1, -10), (.9, 2.6, 1, 8))]; camera((.2, -5.6, 1.75), (.15, 0, 1.45), 38)
@pic
def famous_door(): inside('dark', .5); Tie(x=-.1, mo=.35, lid=.4, sm=-.2, br=10, stain=1, ra=75, la=20, head=-12, px=-1); Padding(x=-1.5, px=1, lid=.35); d = empty(None, (1.35, .4, .45)); box((1.0, .1, 1.75), '#2F7D5B', d, (0, 0, .87), bev=.03); [box((.7, .03, .5), '#256448', d, (0, -.06, z), bev=.02) for z in (.5, 1.25)]; ball(.06, '#E3B23C', d, (.36, -.1, .85)); box((1.3, .1, .16), '#F2C230', d, (0, -.02, 1.9), bev=.03); [cyl(.09, .3, '#F2C230', d, (x, -.02, 2.05), r2=.01, seg=4) for x in (-.5, -.17, .17, .5)]; cu(.15, 1.8, 4.3, 1.8)
@pic
def granted(): inside('dark', .5); Padding(x=-.2, lid=.35, sm=.3, mo=.3, px=.9, head=12, rf=20, ro=70, rb=10, br=0); Owner(x=1.6, z=1.95, lid=.5, pz=-.8, br=-16); drawer(-1.5); Sock(x=-1.5, z=.5, px=1, pz=.6); cu(.2, 1.85, 4.1, 1.8)
@pic
def fix(): inside('phone', .5); Phone(x=.0, y=-.4, z=.68, s=1.3, mo=.35, glow=26); Owner(x=1.5, z=1.95, px=-1, pz=-.5, es=1.1, br=-10); cu(.6, 1.65, 3.8, 1.65)
@pic
def mycard(): inside('phone', .5); Owner(x=1.2, z=2.05, pz=-1, px=-.7, br=-16, lid=.15, es=1.1); Hand(x=.65, y=-.45, z=.55, b=-8, curl=.45, slen=1.0, c=6); bcard(None, (.55, -.68, 1.15), (0, -5, 0), 1.35); Phone(x=-.75, y=-.25, z=.7, s=1.05, turn=12, glow=26); cu(.5, 1.65, 3.6, 1.7)
@pic
def cheer_ne(): inside('phone', .5); Phone(x=.0, y=-.4, z=.66, s=1.4, mo=.35, glow=30, sm=1); heart(.78, -.45, 2.2, 1.1, 8); Owner(x=1.6, z=1.95, px=-1, star=1, es=1.2, br=-10, pz=.1); cu(.6, 1.65, 3.6, 1.65)
@pic
def rename(): inside('phone', .6); laptop([("이름", .2, 1.22, '#5A6478'), ("간신", .58, .8, RED)], (-.35, .2, .5), (-4, 0, 0), 1.05, button="바꾸기", glow=18); box((4.2, 1.4, .5), '#7A5240', None, (0, 0, .24), bev=.04); bcard(None, (1.45, -.2, .8), (-8, 0, -10), 1.1); Hand(x=1.0, y=-.6, z=.5, b=-55, point=1, slen=1.1); camera((.15, -4.7, 1.8), (.1, 0, 1.28), 38)
@pic
def clap1(): inside('dark', .5); drawer(.3); Sock(x=.3, z=.5, mo=.25, mw=.7, px=-.5, pz=.3, toe=48, sm=.5, br=-16, bow=6); Tie(x=-.85, stain=1, px=1, pz=-.7, sm=.4, head=14); cu(.1, 1.35, 3.3, 1.5)
@pic
def wait_(): inside('day', .6); trio(dict(W8, px=-1, sm=-.2, head=-18), dict(W8, px=-1, sm=-.2, ra=60, stain=1, head=-16), dict(W8, px=-1, sm=-.2, turn=-20)); Owner(x=2.2, z=1.95, es=1.15, px=-1, br=-12); wide(-.1, 1.25, -6.0, 1.6)
@pic
def peek():
    box((20, .1, 9), '#F2DFC4', None, (0, 1.6, 3), bev=0); box((20, 6, .1), '#C9A074', None, (0, 0, -.05), bev=0); [box((1.75, .12, 4.6), WOOD, None, (k*1.42, .3, 1.9), bev=.04) for k in (-1, 1)]; [box((1.25, .05, 3.6), '#A06C40', None, (k*1.48, .22, 1.9), bev=.03) for k in (-1, 1)]; [ball(.08, '#E3B23C', None, (k*.78, .1, 1.5)) for k in (-1, 1)]; box((1.2, .05, 4.6), '#2A1C26', None, (0, 1.3, 1.9), bev=0)
    Padding(x=-.02, y=.62, z=3.15, px=-.9, sm=0, **W8); Tie(x=.06, y=.5, z=2.62, px=-.9, sm=0, stain=1, la=20, ra=20, **W8); Sock(x=.0, y=.05, z=.28, px=-.9, pz=.3, sm=0, **W8); light(260, .55, (1, .93, .82)); camera((-.9, -4.9, 1.7), (0, 0, 1.45), 36)
@pic
def doorback(): hall('day', 0); g = back_ganshin((.1, .8, .02)); g.arm('l', 62, 16, 20).arm('r', 6, 8, 8).bow(4); camera((-.95, -4.1, 1.75), (.1, 1.2, 1.25), 36)
@pic
def dooropen(): hall('day', 92); Chicken(x=.05, y=1.75, z=.06, s=.85); SET['nt'] = box((.5, .02, .34), '#FFF2A0', None, (.05, 1.4, .72), (-14, 4, 0), bev=0); g = back_ganshin((1.35, -.1, .02), 180); g.nod(-6); camera((1.45, -4.5, 1.9), (.65, 1.2, 1.15), 36)
@pic
def note1(): room('#F2DFC4', '#C9A074', None, 14); note_big(["'문 앞에 두고 가세요' 님 맞죠?", "글 잘 읽었어요."], 1.45, .84, .24); Hand(x=1.5, y=-.15, z=.35, b=-12, curl=.35, slen=1); light(420, .7); camera((.1, -4.9, 1.6), (.1, 0, 1.22), 38)
@pic
def note2(): room('#F2DFC4', '#C9A074', None, 14); note_big(["저도 내향인이라", "벨만 누르고 갑니다.", "답장은 '네', 한 글자면 돼요."], 1.45, .84, .24); Hand(x=1.5, y=-.15, z=.35, b=-12, curl=.35, slen=1); light(420, .7); camera((-.05, -4.9, 1.6), (.1, 0, 1.22), 38)
@pic
def backtell(): hall('day', 92); Chicken(x=-.55, y=1.75, z=.06, s=.8); g = back_ganshin((.25, .6, .02)); g.arm('l', 50, 2, 60).arm('r', 50, 2, 60).bow(6).nod(-14); e = empty(None, (.95, .2, 1.55), (0, 0, 0)); p = Phone(x=1.15, y=.3, z=.95, s=.55, glow=4); p2 = g.arm('r', 20, 40, 70); camera((.2, -3.7, 1.75), (.15, .8, 1.15), 36)
@pic
def perfect(): hall('day', 92); g = back_ganshin((0, .5, .02)); g.arm('l', 30, 100, 40).arm('r', 30, 100, 40).nod(16); Chicken(x=-.95, y=1.75, z=.06, s=.75); camera((.12, -3.7, 1.5), (.0, .6, 1.3), 36)
@pic
def crouch(): hall('sunset', 92); g = back_ganshin((.3, 1.0, -.3)); g.bow(16).nod(-20).arm('r', 50, 10, 40).arm('l', 50, 10, 40); Chicken(x=-.6, y=1.65, z=.06, s=.8); SET['pb'] = [ball(.1, '#FFF8E6', None, (x, y, .1)) for i, (x, y) in enumerate(((1.3, .6), (1.0, .2), (1.55, 1.1), (-.35, .3), (.75, -.1), (1.8, .4)))]; camera((.3, -4.0, 1.9), (.25, 1, .9), 36)
@pic
def leave(): inside('sunset', .9); Padding(x=-.6, lid=.3, px=-.7, sm=.7, mo=.25, head=-14, br=-4, rf=20); Tie(x=.6, stain=1, px=-1, lid=.15, sm=.2, head=-14, ra=60); drawer(1.65); Sock(x=1.65, z=.5, px=-1, sm=.2, **W8); cu(.1, 1.85, 4.2, 1.8)
@pic
def reply():
    hall('sunset', 0); e = empty(None, (0, .6, 1.55), (0, -4, 0)); box((1.9, .05, 1.25), '#FFF2A0', e, bev=.02); text("네~", .72, RED, e, (0, -.035, 0), ext=.006); box((.5, .03, .2), '#9BC7F0', e, (0, -.03, .62), (0, 5, 0), bev=0); Hand(x=1.25, y=.3, z=.75, b=-34, curl=.3, slen=1.0); camera((.15, -3.4, 1.6), (.1, .6, 1.3), 38)
@pic
def found():
    hall('sunset', 92); Chicken(x=.1, y=1.0, z=1.2, s=1.0, roll=-5); [Hand(x=.1+k*.72, y=.85, z=1.25, b=k*-62, curl=.5, slen=1.1) for k in (-1, 1)]; s = Sock(x=.1, y=.8, z=.1, bow=-70, flat=1, lid=.1, sm=-.2, es=1.1, s=.95); [box((.05, .03, .24), '#FFE27A', None, (.1+.85*math.sin(R(a)), .6, .55+.5*math.cos(R(a))), (0, a, 0), bev=.01, emit=1) for a in (-75, -50, 50, 75)]; camera((.1, -2.9, 2.3), (.1, .9, .62), 36)
@pic
def sock_see(): inside('sunset', .9); drawer(.2); Sock(x=.2, z=.5, es=1.4, bz=1, br=-20, mo=.3, mw=.6, sm=-.1, px=-1, toe=14); Padding(x=-1.15, px=-1, **W8); Tie(x=1.35, stain=1, px=-1, **W8); cu(.15, 1.35, 3.2, 1.5)
def mates(a, b, gap=.5, mode='sunset', d=3.5):
    inside(mode, .9); box((2.8, .9, .5), '#7A5240', None, (.1, .1, .25), bev=.05); m = Sock(mirror=-1, x=.1-gap, z=.5, y=-.02, **a); s = Sock(x=.1+gap, z=.5, y=-.02, **b); [box((.12, .02, .1), '#B9AE9A', m.g, (x, -.262, z), bev=.01) for x, z in ((.2, .95), (-.22, .32))]; return m, s
@pic
def mate1(): mates(dict(px=1, lid=.35, sm=-.5, mo=.3, flat=.35, br=6), dict(px=-1, sm=-.1, **W8), .62); Hand(x=-1.55, y=-.4, z=.75, b=62, curl=.3, slen=1.1); Padding(x=-1.9, y=.5, px=1, pz=-.8, **W8); Tie(x=1.9, y=.3, stain=1, px=-1, pz=-.8, **W8); cu(.05, 1.35, 3.9, 1.55)
@pic
def mate2(): mates(dict(px=1, lid=.15, sm=-.3, mo=.25, flat=.2, br=-16, mw=.7), dict(px=-1, sm=-.4, br=-22, es=1.15), .6); cu(.1, 1.3, 3.0, 1.45)
@pic
def mate3(): mates(dict(px=1, sm=.5, br=-10, es=1.12), dict(px=-1, sm=1, mo=.45, br=-14, toe=25, es=1.1), .58); text("~", .8, '#FFF2A0', None, (1.55, -.3, 1.95), (90, -10, 0), emit=1, ext=.02); cu(.15, 1.35, 3.1, 1.5)
@pic
def pair():
    inside('day', .9); drawer(.35, .5, 2.4); m = Sock(mirror=-1, x=-.02, z=.5, y=-.1, lid=.95, sm=1, roll=6, toe=20); s = Sock(x=.7, z=.5, y=-.1, lid=.95, sm=1, roll=-6, toe=20); [box((.06, .03, .3), '#FFE27A', None, (.34+.72*math.sin(R(a)), -.2, 1.55+.62*math.cos(R(a))), (0, a, 0), bev=.015, emit=1) for a in (-52, -26, 0, 26, 52)]; text("짝!", .42, RED, None, (.36, -.35, 2.3), (90, -4, 0), ext=.03, emit=.4)
    Padding(x=-1.35, px=1, pz=-.6, sm=1, lo=18, lid=.1, head=18); Tie(x=1.95, stain=1, px=-1, pz=-.6, sm=1, lid=.1, head=-18); camera((.2, -5.6, 1.75), (.25, 0, 1.42), 38)

def render_pics(out, only=None, w=960, h=540, spp=6):
    os.makedirs(out, exist_ok=True)
    for n in only or PIC:
        f = os.path.abspath(f'{out}/{n}.png')
        if os.path.exists(f): continue
        reset(); setup(w, h, spp)
        try: PIC[n]()
        except Exception as e: import traceback; traceback.print_exc(); print('ERR', n, flush=True); continue
        bpy.context.scene.render.filepath = f; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    o = dict(a.split('=') for a in sys.argv[2:]); render_pics(sys.argv[1], o['only'].split(',') if 'only' in o else None, int(o.get('w', 960)), int(o.get('h', 540)), int(o.get('spp', 6)))
