"""3편 v2 '딱 한 번만, 머릿속 공사장' 캐릭터·세트·스토리보드 그림.
캐릭터는 전부 숫자 포즈: c.pose(**값) 을 아무 때나 다시 불러도 된다. anim.py 의 track/sample 로 만든 값을 그대로 넣으면 움직인다
(Puppet(캐릭터, 키들, talk=[(시작,끝)]) 참고).
사용: python v2_ep3.py <출력폴더> [w=960 h=540 spp=6] [only=a1,b2] [part=0/4]   → <출력폴더>/a1.png …"""
from stage import *
import anim as AN
FUR, FUR2 = '#A8714A', '#8C7468'          # 신입 / 소장 털
PK, YEL, CY = '#F29BB0', '#FFC21A', '#8FE3FF'

# ───────── 공통 ─────────
def part(obs, on):
    for o in obs: o.hide_render = not on
def kids(o): return [o, *[k for c in o.children for k in kids(c)]]
def eye(par, x, y, z, r=.13, white='#FFFFFF', iris='#1B1C22'):
    """눈 하나. (묶음, 눈동자, 감은 선, 웃는 선)"""
    e = empty(par, (x, y, z)); w = ball(r, white, e); w.scale = (1, .5, 1.12)
    p = empty(e, (0, -r*.5, 0)); q = ball(r*.56, iris, p); q.scale = (1, .4, 1.1); h = ball(r*.2, '#FFFFFF', p, (-r*.18, -r*.22, r*.24), emit=1); h.scale.y = .4
    c = [box((r*1.7, .03, r*.26), iris, par, (x, y-.03, z-.02), bev=.01)]
    a = [box((r*1.05, .03, r*.28), iris, par, (x+k*r*.42, y-.03, z), (0, k*34, 0), bev=.01) for k in (-1, 1)]
    return e, p, c, a
def set_eye(E, eo, px, pz, happy, r):
    e, p, c, a = E; shut = eo < .15 and not happy
    part(kids(e), not happy and not shut); part(c, shut); part(a, bool(happy)); e.scale = (1, 1, max(.2, eo)); p.location.x = px*r*.38; p.location.z = pz*r*.4
def shovel3(par, loc=(0, -.02, -.12), rot=(80, 0, 0), s=1):
    """손에 드는 삽. rot x 90 = 손 앞으로 눕힘"""
    e = empty(par, loc, rot); e.scale = (s,)*3; cyl(.032, 1.15, '#B9793F', e, (0, 0, .2)); box((.3, .05, .36), '#AEB8C8', e, (0, 0, .92), bev=.02, rough=.25); box((.2, .05, .05), '#B9793F', e, (0, 0, -.38)); return e
def cup(par, loc=(0, 0, 0), s=1):
    e = empty(par, loc); e.scale = (s,)*3; cyl(.08, .2, '#FFFFFF', e, r2=.1, seg=20); cyl(.095, .02, '#6B3F26', e, (0, 0, .1), seg=20); cyl(.094, .08, '#CF2127', e, seg=20, r2=.097); return e
def hathat(par, loc, s=1, c='#FF5FA2'):
    e = empty(par, loc); e.scale = (s,)*3; cyl(.2, .46, c, e, (0, 0, .2), r2=.02, seg=24); cyl(.155, .07, '#FFFFFF', e, (0, 0, .16), r2=.135, seg=24); ball(.07, YEL, e, (0, 0, .45)); return e

# ───────── 두더지 ─────────
M0 = dict(x=0, y=0, z=0, turn=0, rx=0, bow=0, roll=0, hu=0, ht=0, hr=0, lf=0, lo=10, lb=12, rf=0, ro=10, rb=12,
          eo=1, px=0, pz=0, br=0, bz=0, mo=1, hat=0, htw=0, hro=0, tear=0, blush=0, sq=1, sit=0)
class Mole:
    """두더지. boss=True 소장(흰 안전모, 흰 눈썹·콧수염, 수건) / False 신입(노란 안전모, 앞니 두 개).
    숫자: 팔 lf lo lb rf ro rb(앞/옆/굽힘), 머리 hu ht hr, 눈 eo(뜬 정도) px pz(시선), 눈썹 br bz, 입 벌림 mo,
    안전모 hat(0 맞음 → 1 눈을 덮음) htw(뱅글) hro(기울임), tear 눈물, sq 찌그러짐, sit 앉음. 이름값: mouth, happy"""
    MOUTHS = ('flat', 'grin', 'open', 'sad', 'oh', 'wave')
    def __init__(s, boss=False, hat='own', **p):
        if isinstance(hat, (int, float)): p['hat'] = hat; hat = 'own'      # hat=.3 처럼 숫자를 주면 안전모가 눈을 덮은 정도
        s.boss = boss; F = FUR2 if boss else FUR; s.F = F; L_ = '#D9C6B8' if boss else '#F0CDA4'; V = '#2F62B5' if boss else '#F2702E'
        s.root = empty(); s.feet = []
        for x in (-.2, .2): f = empty(s.root, (x, 0, 0)); box((.3, .44, .15), PK, f, (0, -.08, .08), bev=.06); s.feet.append(f)
        s.body = empty(s.root, (0, 0, .12)); b = s.body
        box((.88, .7, .84), F, b, (0, 0, .42), bev=.28); box((.56, .1, .5), L_, b, (0, -.32, .3), bev=.045)
        for k in (-1, 1):
            box((.3, .76, .56), V, b, (k*.33, 0, .5), bev=.1); box((.09, .78, .5), '#F4FF8A', b, (k*.3, 0, .5), bev=.03, emit=.35)
        box((.5, .1, .56), V, b, (0, .34, .5), bev=.04); text('소장' if boss else '신입', .17, '#FFFFFF', b, (0, .402, .5), (90, 0, 180))
        box((.26, .03, .13), '#FFFFFF', b, (.3, -.4, .6), bev=.01); text('소장' if boss else '신입', .1, '#222222', b, (.3, -.42, .6))
        if boss: box((.62, .68, .13), '#FFF4DC', b, (0, -.03, .82), bev=.06); box((.13, .06, .34), '#FFF4DC', b, (-.14, -.41, .64), (0, 6, 0), bev=.03)
        s.arms = {}
        for k, x in (('l', -1), ('r', 1)):
            sh = empty(b, (x*.47, -.02, .7)); box((.23, .25, .36), F, sh, (0, 0, -.13), bev=.09); el = empty(sh, (0, 0, -.28)); box((.21, .23, .26), F, el, (0, 0, -.08), bev=.08)
            hd = empty(el, (0, 0, -.24)); box((.25, .17, .22), PK, hd, bev=.07)
            for i in (-1, 0, 1): cyl(.028, .1, '#FFF8EC', hd, (i*.075, 0, -.14), (180, 0, 0), r2=.01, seg=10)
            s.arms[k] = (sh, el, x, hd)
        s.head = empty(b, (0, 0, .8)); h = s.head; box((.86, .68, .62), F, h, (0, 0, .3), bev=.2)
        box((.5, .26, .27), L_, h, (0, -.38, .15), bev=.1); n = ball(.115, '#FF6F8E', h, (0, -.52, .255), rough=.2); n.scale = (1.15, .8, .85)
        for k in (-1, 1): o = ball(.085, '#F58FA0', h, (k*.345, -.31, .2)); o.scale = (1, .4, .75)
        s.er = .125 if boss else .15; s.eyes = [eye(h, k*.215, -.335, .405, s.er) for k in (-1, 1)]
        bc = '#FFFFFF' if boss else '#5B3620'; bs = (.25, .08, .085) if boss else (.19, .05, .05)
        s.brows = [(box(bs, bc, h, (k*.215, -.39, .59), bev=.02), k) for k in (-1, 1)]; s.mz = .045 if boss else .075
        s.mst = []
        if boss: s.mst = [box((.27, .1, .11), '#FFFFFF', h, (k*.125, -.5, .155), (0, k*17, 0), bev=.045) for k in (-1, 1)]
        s.mouths = {n: empty(h, (0, -.505, s.mz)) for n in s.MOUTHS}; K = '#3A1E1E'; m = s.mouths
        box((.17, .03, .035), K, m['flat'], bev=.01)
        for k in (-1, 1): box((.12, .03, .035), K, m['grin'], (k*.05, 0, .0), (0, -k*24, 0), bev=.01); box((.12, .03, .035), K, m['sad'], (k*.05, 0, -.01), (0, k*26, 0), bev=.01)
        for i in range(4): box((.07, .03, .032), K, m['wave'], (-.09+.06*i, 0, 0), (0, 28*(-1)**i, 0), bev=.01)
        box((.27, .05, .2), '#7A2230', m['open'], (0, 0, -.03), bev=.07); box((.16, .05, .07), '#FF8A9A', m['open'], (0, -.012, -.085), bev=.03)
        box((.13, .05, .16), '#7A2230', m['oh'], (0, 0, -.02), bev=.06)
        if not boss:
            for n, z in (('open', .035), ('flat', -.045), ('grin', -.05)):
                for k in (-1, 1): box((.055, .04, .065), '#FFFFFF', m[n], (k*.032, -.02, z), bev=.012)
        s.tears = [empty(h, (k*.25, -.4, .26)) for k in (-1, 1)]
        for t in s.tears: ball(.055, '#8FD8FF', t, rough=.05); cyl(.05, .1, '#8FD8FF', t, (0, 0, .05), r2=.005, seg=16)
        s.tuft = [cyl(.03, .16, F if not boss else '#FFFFFF', h, (k*.05, 0, .66), (0, k*25, 0), r2=.005, seg=8) for k in (-1, 0, 1)]
        s.helm = None; c = {'own': '#FFFFFF' if boss else YEL, 'white': '#FFFFFF', 'yellow': YEL}.get(hat)
        if c: s.helm = helmet3(h, c); part(s.tuft, False)
        s.p = dict(M0); s.mouth, s.happy = 'flat', False; s.pose(**p)
    def pose(s, mouth=None, happy=None, **kw):
        if mouth is not None: s.mouth = mouth
        if happy is not None: s.happy = happy
        s.p.update(kw); p = s.p; q = p['sq']
        s.root.location = (p['x'], p['y'], p['z']); s.root.rotation_euler = (R(p['rx']), 0, R(p['turn'])); s.root.scale = (1/math.sqrt(q), 1/math.sqrt(q), q)
        s.body.rotation_euler = (R(p['bow']), R(p['roll']), 0); s.body.location.z = .12-.08*p['sit']
        for f in s.feet: f.location.y = -.3*p['sit']; f.rotation_euler.x = R(-70*p['sit']); f.location.z = .1*p['sit']
        s.head.rotation_euler = (R(-p['hu']), R(p['hr']), R(p['ht']))
        for k in 'lr':
            sh, el, x, _ = s.arms[k]; sh.rotation_euler = (R(-p[k+'f']), R(-x*p[k+'o']), 0); el.rotation_euler = (R(-p[k+'b']), 0, 0)
        for E in s.eyes: set_eye(E, p['eo'], p['px'], p['pz'], s.happy, s.er)
        for o, k in s.brows: o.rotation_euler.y = R(k*p['br']); o.location.z = .6+.06*p['bz']
        for n, e in s.mouths.items(): part(kids(e), n == s.mouth); e.scale = (1, 1, p['mo'] if n in ('open', 'oh') else 1)
        for t in s.tears: part(kids(t), p['tear'] > .02); t.scale = (max(.01, p['tear']),)*3; t.location.z = .29-.07*p['tear']
        if s.helm: s.helm.location.z = .5-.245*p['hat']; s.helm.location.y = -.03*p['hat']; s.helm.rotation_euler = (R(4*p['hat']), R(p['hro']), R(p['htw']))
        return s
    def hand(s, k='r'): return s.arms[k][3]
def helmet3(par=None, c=YEL, loc=(0, 0, .5), rot=(0, 0, 0), towel=False):
    e = empty(par, loc, rot); box((.94, .84, .46), c, e, (0, 0, .2), bev=.22, rough=.22); box((1.04, .94, .07), c, e, (0, 0, .03), bev=.03, rough=.22); box((.14, .88, .1), '#FFE48A' if c == YEL else '#E3E8EF', e, (0, 0, .405), bev=.04, rough=.25)
    box((.84, .34, .06), c, e, (0, -.46, .04), bev=.03, rough=.22); cyl(.07, .03, '#2E9E5B', e, (0, -.425, .22), (90, 0, 0), seg=24)
    if towel: box((.6, .5, .1), '#F7D9A0', e, (0, 0, -.03), bev=.04)
    return e
N_ = lambda **p: Mole(False, **p)     # 신입
B_ = lambda **p: Mole(True, **{**dict(eo=.72, bz=-.3), **p})  # 소장: 평소에 눈이 반쯤 감김

# ───────── 개미 인부 ─────────
A0 = dict(x=0, y=0, z=0, turn=0, bow=0, lf=10, lo=25, rf=10, ro=25, hu=0, hr=0, ht=0, eo=1, px=0, pz=0, mo=1, run=0, k=1)
class Ant:
    """개미. item: shovel / cup / muff(귀마개) / cone(고깔). run = 다리 벌림 각도(뛸 때 ±)"""
    def __init__(s, item='', c='#7B3B34', mouth='grin', happy=False, **p):
        s.root = empty(); s.legs = [empty(s.root, (k*.08, 0, .24)) for k in (-1, 1)]
        for l in s.legs: cyl(.03, .24, c, l, (0, 0, -.11), seg=10); box((.1, .17, .07), '#3A2530', l, (0, -.03, -.2), bev=.03)
        s.body = empty(s.root, (0, 0, .24)); b = s.body; o = ball(.19, c, b, (0, .13, .1)); o.scale = (1, 1.15, .95); box((.26, .22, .28), '#F2702E', b, (0, 0, .17), bev=.09); box((.27, .23, .05), '#F4FF8A', b, (0, 0, .17), bev=.02, emit=.35)
        s.arms = {}
        for k, x in (('l', -1), ('r', 1)): a = empty(b, (x*.14, -.02, .26)); cyl(.028, .24, c, a, (0, 0, -.1), seg=10); ball(.045, c, a, (0, 0, -.23)); s.arms[k] = (a, x)
        s.head = empty(b, (0, 0, .33)); h = s.head; o = ball(.22, c, h, (0, 0, .15)); o.scale = (1.1, .95, .95)
        s.eyes = [eye(h, k*.095, -.19, .18, .075) for k in (-1, 1)]
        for k in (-1, 1): cyl(.012, .22, c, h, (k*.1, -.08, .44), (20, k*25, 0), seg=8); ball(.035, c, h, (k*.145, -.12, .54))
        m = {n: empty(h, (0, -.2, .06)) for n in ('flat', 'grin', 'open', 'sad')}; s.mouths = m; K = '#2A1214'
        box((.08, .03, .02), K, m['flat'], bev=.005); [box((.06, .03, .02), K, m[n], (k*.025, 0, 0), (0, k*a, 0), bev=.005) for k in (-1, 1) for n, a in (('grin', -25), ('sad', 25))]; box((.1, .04, .08), '#5A1420', m['open'], bev=.03)
        if item != 'cone': box((.42, .4, .15), YEL, h, (0, .01, .31), bev=.07, rough=.25); box((.3, .14, .03), YEL, h, (0, -.2, .26), bev=.012, rough=.25)
        else: hathat(h, (0, 0, .3), .75, random.choice(['#FF5FA2', '#3FA0F2', '#58B86B']))
        hd = s.arms['r'][0]
        if item == 'shovel': shovel3(hd, (0, 0, -.22), (85, 0, 0), .55)
        if item == 'cup': cup(hd, (0, -.06, -.24), .7).rotation_euler.x = R(75)
        if item == 'muff': [ball(.09, '#4FA3E0', h, (k*.235, 0, .15)) for k in (-1, 1)]; box((.5, .05, .04), '#4FA3E0', h, (0, .0, .41), bev=.01)
        s.p = dict(A0); s.mouth, s.happy = mouth, happy; s.pose(**p)
    def pose(s, mouth=None, happy=None, **kw):
        if mouth is not None: s.mouth = mouth
        if happy is not None: s.happy = happy
        s.p.update(kw); p = s.p; s.root.location = (p['x'], p['y'], p['z']); s.root.rotation_euler.z = R(p['turn']); s.root.scale = (p['k'],)*3
        s.body.rotation_euler.x = R(p['bow']); s.head.rotation_euler = (R(-p['hu']), R(p['hr']), R(p['ht']))
        for k in 'lr': a, x = s.arms[k]; a.rotation_euler = (R(-p[k+'f']), R(-x*p[k+'o']), 0)
        for l, k in zip(s.legs, (-1, 1)): l.rotation_euler.x = R(k*p['run'])
        for E in s.eyes: set_eye(E, p['eo'], p['px'], p['pz'], s.happy, .075)
        for n, e in s.mouths.items(): part(kids(e), n == s.mouth); e.scale.z = p['mo'] if n == 'open' else 1
        return s
def ants(n, x0, x1, y0, y1, seed=1, item='shovel', avoid=(), **kw):
    """줄을 맞추되 조금씩 어긋난 개미 떼"""
    r = random.Random(seed); random.seed(seed); c = max(1, round(math.sqrt(n*(x1-x0)/max(.1, y1-y0)))); k = math.ceil(n/c); L = []
    for i in range(n):
        x = x0+(x1-x0)*((i % c)+.5)/c+r.uniform(-.1, .1)+(.25 if (i//c) % 2 else 0); y = y0+(y1-y0)*((i//c)+.5)/k+r.uniform(-.08, .08)
        if any(math.hypot(x-a, y-b) < d for a, b, d in avoid): continue
        q = {a: (v(r, x, y) if callable(v) else v) for a, v in kw.items()}; L.append(Ant(item if isinstance(item, str) else r.choice(item), x=x, y=y, **q))
    return L

# ───────── 스피커 ─────────
S0 = dict(x=0, y=0, z=2.2, turn=0, tilt=0, roll=0, eo=1, px=0, pz=0, br=0, mo=.3, siren=0, k=1)
class Speaker:
    """사장님 방송 스피커. mo 입(콘) 크기, siren 0~1 경광등, br 눈썹, c 몸통 색"""
    def __init__(s, c='#3E4C66', happy=False, chain=True, **p):
        s.root = empty(); b = s.body = empty(s.root); box((1.5, .7, 1.3), c, b, bev=.16); box((1.34, .06, 1.14), '#2A3346', b, (0, -.34, 0), bev=.03)
        s.cone = empty(b, (0, -.38, -.24)); cyl(.36, .06, '#F2C230', s.cone, rot=(90, 0, 0)); cyl(.31, .08, '#15171F', s.cone, rot=(90, 0, 0)); s.core = ball(.14, '#CF2127', s.cone, (0, -.03, 0), rough=.3)
        s.eyes = [eye(b, k*.33, -.39, .33, .16) for k in (-1, 1)]; s.brows = [(box((.3, .06, .06), '#F2C230', b, (k*.33, -.42, .57), bev=.02), k) for k in (-1, 1)]
        s.dome = cyl(.17, .26, '#FF2A2A', b, (0, 0, .8), emit=.1); s.hot = cyl(.172, .262, '#FF1A10', b, (0, 0, .8), emit=2.2); box((.5, .4, .06), '#15171F', b, (0, 0, .67), bev=.02)
        for k in (-1, 1): box((.14, .3, .5), '#F2C230', b, (k*.79, 0, 0), bev=.04)
        if chain: [cyl(.03, 4, '#AEB8C8', s.root, (k*.6, .1, 2.6), seg=10) for k in (-1, 1)]
        s.p = dict(S0); s.happy = happy; s.pose(**p)
    def pose(s, happy=None, **kw):
        if happy is not None: s.happy = happy
        s.p.update(kw); p = s.p; s.root.location = (p['x'], p['y'], p['z']); s.root.rotation_euler.z = R(p['turn']); s.root.scale = (p['k'],)*3; s.body.rotation_euler = (R(p['tilt']), R(p['roll']), 0)
        for E in s.eyes: set_eye(E, p['eo'], p['px'], p['pz'], s.happy, .16)
        for o, k in s.brows: o.rotation_euler.y = R(k*p['br'])
        k = .75+.5*p['mo']; s.cone.scale = (k, 1, k); s.core.location.y = -.03-.1*p['mo']; s.hot.hide_render = p['siren'] < .5; s.dome.hide_render = p['siren'] >= .5; return s

# ───────── 소파 ─────────
F0 = dict(x=0, y=0, z=0, turn=0, k=1, eo=.5, px=0, pz=0, br=0, mo=.6, larm=0, rarm=0, lean=0)
class SofaC:
    """말하는 소파. eo 눈꺼풀, larm/rarm 팔걸이를 바깥으로 벌림(손짓), lean 등받이 기울기. mouth: smile/talk/sad"""
    def __init__(s, c='#3E6FB0', c2='#5E8FD0', mouth='smile', face=True, **p):
        s.root = empty(); r = s.root; box((2.0, 1.1, .46), c, r, (0, 0, .36), bev=.14)
        for k in (-1, 1): box((.94, 1.0, .24), c2, r, (k*.48, -.06, .66), bev=.1); [cyl(.06, .2, '#C98A3E', r, (k*.85, y, .08), seg=16) for y in (-.4, .35)]
        s.back = empty(r, (0, .42, .5)); box((2.05, .38, 1.15), c, s.back, (0, 0, .5), bev=.17); s.arm = []
        for k in (-1, 1): a = empty(r, (k*1.06, 0, .2)); box((.34, 1.15, .74), c, a, (0, 0, .36), bev=.16); cyl(.13, .03, c2, a, (0, -.58, .5), (90, 0, 0)); s.arm.append((a, k))
        s.face = face; s.eyes = []; s.mouths = {}
        if face:
            b = s.back; s.eyes = [eye(b, k*.36, -.21, .72, .19, iris='#3A1E4A') for k in (-1, 1)]; s.lids = []
            for k in (-1, 1):
                l = empty(b, (k*.36, -.25, .72)); box((.44, .15, .25), '#8E6FD0', l, (0, -.02, .125), bev=.06); [box((.03, .05, .12), '#22182E', l, (k*(.08+.07*i), -.1, .0), (0, k*(25+14*i), 0), bev=.008) for i in range(3)]; s.lids.append(l)
                o = ball(.12, '#FF8FB0', b, (k*.66, -.17, .4)); o.scale = (1, .4, .7)
            m = s.mouths = {n: empty(b, (0, -.21, .44)) for n in ('smile', 'talk', 'sad')}; [box((.19, .05, .06), '#B3214A', m[n], (k*.08, 0, 0), (0, k*a, 0), bev=.02) for k in (-1, 1) for n, a in (('smile', -20), ('sad', 20))]; box((.32, .06, .22), '#B3214A', m['talk'], bev=.09); box((.2, .07, .1), '#5A1028', m['talk'], (0, -.01, 0), bev=.04)
        s.p = dict(F0); s.mouth = mouth; s.pose(**p)
    def pose(s, mouth=None, **kw):
        if mouth is not None: s.mouth = mouth
        s.p.update(kw); p = s.p; s.root.location = (p['x'], p['y'], p['z']); s.root.rotation_euler.z = R(p['turn']); s.root.scale = (p['k'],)*3; s.back.rotation_euler.x = R(-p['lean'])
        for (a, k), v in zip(s.arm, (p['larm'], p['rarm'])): a.rotation_euler.y = R(k*v)
        if s.face:
            for E in s.eyes: set_eye(E, 1, p['px'], p['pz'], False, .19)
            for l in s.lids: l.location.z = .72-.16+.34*p['eo']
            for n, e in s.mouths.items(): part(kids(e), n == s.mouth); e.scale.z = .5+p['mo']*.8 if n == 'talk' else 1
        return s

# ───────── 거대한 운동화 / 무전기 ─────────
class Sneaker:
    """하늘에서 내려오는 발. z 높이, tilt 앞코 들림(도), turn 방향(0 = 앞코가 카메라 쪽), k 크기"""
    def __init__(s, c='#FFFFFF', c2='#2E8BE0', leg=True, **p):
        s.root = empty(); e = s.foot = empty(s.root); box((1.16, 2.7, .3), '#F2F4F7', e, (0, -.45, .15), bev=.12); box((1.19, 2.73, .08), '#CF2127', e, (0, -.45, .17), bev=.03)
        box((1.08, 1.5, .62), c, e, (0, -.95, .5), bev=.28); box((1.06, 1.35, 1.0), c, e, (0, .2, .74), bev=.24); box((1.0, .5, .3), c2, e, (0, -1.5, .42), bev=.13); box((1.1, .42, .62), c2, e, (0, .66, .6), bev=.16)
        for k in (-1, 1): box((.06, .8, .15), c2, e, (k*.535, -.1, .72), (-24, 0, 0), bev=.03)
        for i in range(4): box((.66, .09, .08), '#FFD21A', e, (0, -.98+.24*i, .84+.1*i), (22, 0, 0), bev=.03)
        for k in (-1, 1): box((.36, .1, .14), '#FFD21A', e, (k*.2, -.28, 1.24), (20, k*24, 0), bev=.05)
        if leg: box((.72, .66, .36), '#FFFFFF', e, (0, .25, 1.35), bev=.08); box((.92, .84, 7), '#22252B', e, (0, .25, 4.95), bev=.1)
        s.p = dict(x=0, y=0, z=0, turn=0, tilt=0, k=1); s.pose(**p)
    def pose(s, **kw): s.p.update(kw); p = s.p; s.root.location = (p['x'], p['y'], p['z']); s.root.rotation_euler.z = R(p['turn']); s.root.scale = (p['k'],)*3; s.foot.rotation_euler.x = R(-p['tilt']); return s
class Radio:
    """AI님이 들어 있는 무전기. ant 안테나 기울기, eyes happy/flat/sad/think"""
    def __init__(s, par=None, cone=False, eyes='happy', **p):
        s.root = empty(par); e = s.root; box((.56, .34, .86), '#E9EDF2', e, (0, 0, .43), bev=.12); box((.44, .05, .36), '#10151E', e, (0, -.16, .58), bev=.06, rough=.15); [box((.3, .04, .03), '#8A95A8', e, (0, -.165, .15+.07*i), bev=.01) for i in range(3)]; cyl(.05, .06, '#F28A2E', e, (.3, 0, .6), (0, 90, 0))
        s.ant = empty(e, (-.17, 0, .84)); cyl(.025, .46, '#8A95A8', s.ant, (0, 0, .22), seg=12); ball(.06, '#F28A2E', s.ant, (0, 0, .47)); s.face = {}
        for n in ('happy', 'flat', 'sad', 'think'):
            f = empty(e, (0, -.19, .6)); s.face[n] = f
            for k in (-1, 1): box((.07, .03, {'flat': .03}.get(n, .11)), CY, f, (k*.1, 0, .03 if n != 'think' else .06), (0, {'sad': k*22}.get(n, 0), 0), bev=.012, emit=2.5)
            box((.09, .03, .022), CY, f, (0, 0, -.09), bev=.008, emit=2.5)
        if cone: hathat(e, (.06, 0, .8), .7)
        s.p = dict(x=0, y=0, z=0, turn=0, roll=0, k=1, ant=0); s.eyes = eyes; s.pose(**p)
    def pose(s, eyes=None, **kw):
        if eyes is not None: s.eyes = eyes
        s.p.update(kw); p = s.p; s.root.location = (p['x'], p['y'], p['z']); s.root.rotation_euler = (0, R(p['roll']), R(p['turn'])); s.root.scale = (p['k'],)*3; s.ant.rotation_euler.y = R(-p['ant'])
        for n, f in s.face.items(): part(kids(f), n == s.eyes)
        return s
class Puppet:
    """anim.py 키프레임 연결: Puppet(mole, [(0, dict(x=-2)), (.5, dict(x=0), 'back')], talk=[(.2, 1.4)]) → f(t)"""
    def __init__(s, c, keys, talk=(), rest=None, talkmouth='open'): s.c, s.r, s.talk, s.rest, s.tm = c, AN.track(keys, c.p), talk, rest or getattr(c, 'mouth', None), talkmouth
    def __call__(s, t):
        p = AN.sample(s.r, t); on = any(a <= t < b for a, b in s.talk); w = .5+.5*math.sin(t*23)*math.sin(t*37+1)
        if on and 'mo' in p: p['mo'] = .35+.9*w
        if on and 'hu' in p: p['hu'] += 3*math.sin(t*13)
        k = {'mouth': s.tm if on and w > .25 else s.rest} if s.rest else {}; s.c.pose(**p, **k)

# ───────── 세트 ─────────
def mesh(v, f, c, **k):
    me = bpy.data.meshes.new("g"); me.from_pydata(v, [], f); me.materials.append(mat(c, **k)); return link(bpy.data.objects.new("g", me))
def grassm(x0, x1, y0, y1, n, h=1.5, seed=1, keep=None, w=.085, flat=0, cs=('#3F9F4C', '#58B85A', '#2F8443')):
    """풀 덩어리(색마다 메시 하나). keep(x,y) 가 참인 곳만. flat 0~1 눕는 정도"""
    r = random.Random(seed); D = {c: ([], []) for c in cs}
    for i in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if keep and not keep(x, y): continue
        v, f = D[r.choice(cs)]; k = h*r.uniform(.65, 1.25); a = r.uniform(0, 6.28); lx, ly = .28*k*math.cos(a)*r.random(), .28*k*math.sin(a)*r.random(); z = k*(1-.85*flat); lx += flat*k*.8; b = len(v); u = w*r.uniform(.8, 1.3); t = r.uniform(-.5, .5)
        for q, g in ((0, 1), (.5, .85), (1, .02)):
            for s_ in (-1, 1): v.append((x+lx*q*q+s_*u*g*math.cos(t), y+ly*q*q+s_*u*g*math.sin(t), z*q))
            v.append((x+lx*q*q-u*.7*g*math.sin(t)*-1, y+ly*q*q-u*.7*g, z*q))
        for j in (0, 3): f += [(b+j, b+j+2, b+j+5, b+j+3), (b+j+2, b+j+1, b+j+4, b+j+5), (b+j+1, b+j, b+j+3, b+j+4)]
    for c, (v, f) in D.items():
        if v: mesh(v, f, c, rough=.7)
def mind(seed=1, wall='#E58AA0', fold='#F7AFC0', fold2='#FBC6D2', floor='#E8919F', hills=True, y=6):
    """분홍 공사장: 뇌 주름 벽, 낮은 언덕, 머리 위 파이프"""
    box((40, 26, .1), floor, None, (0, 4, -.05), bev=0); box((40, .1, 16), wall, None, (0, y+1, 6), bev=0); r = random.Random(seed)
    for i in range(60):
        o = ball(.95+r.uniform(-.1, .25), fold if i % 3 else fold2, None, (-11+1.13*(i % 20)+r.uniform(-.2, .2), y+.5, .9+2.1*(i//20)+r.uniform(-.5, .5)), rough=.55); o.scale = (.75, .5, 1.35); o.rotation_euler.y = r.uniform(-.7, .7)
    if hills:
        for x, yy, s in ((-5.2, 4.2, 1.7), (5.4, 4.4, 2), (-8, 3, 1.5), (8.2, 3.2, 1.7)): o = ball(s, '#EF9DB0', None, (x, yy, -.3)); o.scale = (1.3, .8, .7)
def pipes(z=3.9, y=3.6):
    for k, (c, r, dz) in enumerate((('#D9455F', .17, 0), ('#F2A33C', .11, .42), ('#5B86D6', .13, .78))):
        cyl(r, 30, c, None, (0, y+.25*k, z+dz), (0, 90, 0), rough=.25); [cyl(r*1.35, .22, '#FFFFFF' if k else '#F7C6CF', None, (x+k*.7, y+.25*k, z+dz), (0, 90, 0), rough=.3) for x in (-6, -3, 0, 3, 6)]
def crane(x, y, s=1, turn=0, load=True):
    e = empty(None, (x, y, 0), (0, 0, turn)); e.scale = (s,)*3; box((.9, .9, .3), '#4A5568', e, (0, 0, .15), bev=.06)
    for k in (-1, 1): box((.1, .1, 4), YEL, e, (k*.2, 0, 2.2), bev=.02)
    for i in range(7): box((.56, .08, .07), YEL, e, (0, 0, .7+.52*i), (0, 38*(-1)**i, 0), bev=.01)
    box((.6, .6, .55), '#4FA3E0', e, (0, 0, 4.2), bev=.08); box((3.6, .16, .16), YEL, e, (1.1, 0, 4.62), bev=.03); box((.6, .4, .4), '#8A95A8', e, (-.9, 0, 4.5), bev=.06)
    if load: cyl(.015, 1.2, '#22252B', e, (2.5, 0, 4), seg=8); box((.6, .4, .3), '#D9455F', e, (2.5, 0, 3.3), bev=.05)
def cone(x, y, s=1): cyl(.17*s, .5*s, '#F2602B', None, (x, y, .29*s), r2=.03*s, seg=24); cyl(.13*s, .1*s, '#FFFFFF', None, (x, y, .3*s), r2=.105*s, seg=24); box((.42*s, .42*s, .06*s), '#F2602B', None, (x, y, .035*s))
def board(t, n, x=0, y=1.5, z=2.3, s=1, c='#FFB52E', legs=True, turn=0):
    """전광판. t 글자, n 숫자"""
    e = empty(None, (x, y, z), (0, 0, turn)); e.scale = (s,)*3; box((2.9, .26, 1.5), '#22252B', e, bev=.08); box((2.7, .05, 1.3), '#0B0D12', e, (0, -.13, 0), bev=.03); text(t, .34, '#FFFFFF', e, (0, -.17, .38), emit=.8); text(n, .66, c, e, (0, -.17, -.2), emit=2.2)
    if legs: [cyl(.07, z/s, '#8A95A8', e, (k*1.1, .1, -z/2/s), seg=16) for k in (-1, 1)]
    return e
def outsign(x, y, fallen=False, turn=0, s=1, z=0):
    e = empty(None, (x, y, z), (0, 78 if fallen else 0, turn)); e.scale = (s,)*3; box((.12, .1, 1.3), '#9A6238', e, (0, .04, .6), bev=.02); box((.95, .1, .56), '#C98A4E', e, (0, -.03, 1.2), bev=.04); text("밖", .44, '#FFFFFF', e, (0, -.095, 1.2)); return e
def footprint(x, y, s=1, turn=0, c='#7A4A34'):
    e = empty(None, (x, y, 0), (0, 0, turn)); e.scale = (s, s, 1)
    for p, r in (((0, -.95), (.5, .78)), ((0, .45), (.4, .5)), ((0, -.2), (.34, .5))): o = ball(1, c, e, (*p, .02), rough=.9); o.scale = (*r, .035)
    for i in range(5): box((.66-.1*abs(i-2), .09, .03), '#5E3626', e, (0, -1.5+.27*i, .06), bev=.01)
    return e
def highway(lanes=8, w=9, y0=-6, y1=11, c='#454B5A', lamps=True, x=0):
    box((w+.9, y1-y0, .04), '#F7E6C8', None, (x, (y0+y1)/2, .02), bev=0); box((w, y1-y0, .04), c, None, (x, (y0+y1)/2, .045), bev=0, rough=.25)
    for i in range(1, lanes): [box((.07, .8, .02), YEL if i == lanes//2 else '#FFFFFF', None, (x-w/2+w*i/lanes, y0+.6+1.5*j, .075), bev=0, emit=.3) for j in range(int((y1-y0)/1.5))]
    if lamps:
        for j in range(5):
            for k in (-1, 1): yy = -.6+2.3*j; cyl(.06, 2.9, '#F2F4F7', None, (x+k*(w/2+.7), yy, 1.45), seg=14); box((.9, .1, .1), '#F2F4F7', None, (x+k*(w/2+.3), yy, 2.9), bev=.03); ball(.17, '#FFE9A0', None, (x+k*(w/2-.1), yy, 2.8), emit=4)
def sunsetwall(y=11, z0=0):
    for i, c in enumerate(('#FFE08A', '#FFC06A', '#FF9A66', '#F47A80', '#C95E9A', '#8A4F9E')): box((60, .1, 1.7), c, None, (0, y+.02*i, z0+.85+1.68*i), bev=0, emit=.55)
    cyl(2.3, .05, '#FFF6C8', None, (0, y-.2, z0+3.1), (90, 0, 0), emit=1.6)
def toll(x=0, y=2, n=8, w=9, s='하이패스', z=2.7):
    box((w+1.2, 1, .5), '#F2F4F7', None, (x, y, z), bev=.1); box((w+1.3, .2, .12), '#2E8BE0', None, (x, y-.5, z-.2), bev=.03)
    for i in range(n+1): box((.2, .8, z), '#DDE3EA', None, (x-w/2+w*i/n, y, z/2), bev=.05); ball(.07, '#58E07B', None, (x-w/2+w*i/n, y-.45, 1.2), emit=3)
    for i in range(n): a = x-w/2+w*(i+.5)/n; box((w/n*.86, .08, .36), '#1E5BD6', None, (a, y-.55, z+.03), bev=.03); text(s, w/n*.2, '#FFFFFF', None, (a, y-.61, z+.03), emit=.6)
def planes(n, x, y, r, h, seed=1, s=.3):
    """종이비행기 산(메시 하나)"""
    q = random.Random(seed); v, f = [], []; v2, f2 = [], []
    for i in range(n):
        a = q.uniform(0, 6.28); d = math.sqrt(q.random()); px, py = x+r*d*math.cos(a), y+r*.7*d*math.sin(a); pz = max(.03, h*(1-d)**.8*q.uniform(.9, 1.05)+.06); yaw = q.uniform(0, 6.28); pit = q.uniform(-.5, .5); k = s*q.uniform(.8, 1.3); V, F_ = (v, f) if i % 3 else (v2, f2); b = len(V)
        for lx, ly, lz in ((0, -1, 0), (-.62, .7, .16), (-.1, .7, .0), (0, .7, -.3), (.1, .7, 0), (.62, .7, .16)):
            ly, lz = ly*math.cos(pit)-lz*math.sin(pit), ly*math.sin(pit)+lz*math.cos(pit); V.append((px+k*(lx*math.cos(yaw)-ly*math.sin(yaw)), py+k*(lx*math.sin(yaw)+ly*math.cos(yaw)), pz+k*lz+.08))
        F_ += [(b, b+1, b+2), (b, b+2, b+3), (b, b+3, b+4), (b, b+4, b+5)]
    mesh(v, f, '#FFFFFF', rough=.8); v2 and mesh(v2, f2, '#FFF0C8', rough=.8)
def plane(par=None, loc=(0, 0, 0), rot=(0, 0, 0), s=.5, c='#FFFFFF', t=None):
    e = empty(par, loc, rot); e.scale = (s,)*3; o = mesh([(0, -1, 0), (-.62, .7, .16), (-.06, .7, .02), (0, .7, -.3), (.06, .7, .02), (.62, .7, .16)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)], c, rough=.8); o.parent = e
    return e
def memo(s, par=None, loc=(0, 0, 0), rot=(0, 0, 0), k=1, size=.17):
    e = empty(par, loc, rot); e.scale = (k,)*3; box((1.05, .02, .62), '#FFFFFF', e, bev=.01); box((1.05, .024, .01), '#D8DEE8', e, (0, 0, .0), bev=0); text(s, size, '#CF2127', e, (0, -.02, .0)); return e
def lamp(x, y, h=1.7, e=60):
    cyl(.05, h, '#8A5A34', None, (x, y, h/2), seg=14); box((.5, .08, .08), '#8A5A34', None, (x-.2, y, h), bev=.02); ball(.15, '#FFE7A0', None, (x-.4, y-.02, h-.2), emit=7); glow((x-.4, y-.35, h-.3), e)
def glow(loc, e=60, c=(1, .82, .5), r=.25): l = bpy.data.lights.new("p", 'POINT'); l.energy = e; l.color = c; l.shadow_soft_size = r; return link(bpy.data.objects.new("p", l), None, loc)
def sun(e=2.5, rot=(40, 0, -25), c=(1, .96, .9)): l = bpy.data.lights.new("s", 'SUN'); l.energy = e; l.color = c; l.angle = R(8); return link(bpy.data.objects.new("s", l), None, (0, 0, 9), rot)
def lit(m='day'):
    """분위기별 조명. 겹치지 않게 key 하나 + sun 하나"""
    P = dict(day=(170, .62, (1, .97, .94), (1, .9, .94), 2.1), red=(90, .34, (1, .5, .45), (1, .45, .5), 1.0), night=(40, .2, (.6, .7, 1), (.42, .5, 1), .5), dusk=(120, .42, (1, .75, .6), (.95, .7, .9), 1.3), dawn=(150, .5, (1, .85, .7), (1, .82, .85), 1.8), sepia=(150, .5, (1, .85, .6), (1, .88, .65), 1.6), out=(200, .7, (1, .97, .93), (.8, .9, 1), 2.3), rain=(90, .6, (.8, .88, 1), (.7, .8, 1), .9))[m]
    light(P[0], P[1], P[2], P[3]); sun(P[4], c=P[2])
def cam(loc, look, lens=40, shift=-.05): c = camera(loc, look, lens); c.data.shift_y = shift; return c
def two(d=5, h=1.45, az=0, x=0, z=1.0, lens=42): a = R(az); cam((x+d*math.sin(a), -d*math.cos(a), h), (x, 0, z), lens)
def speed(n=14, seed=1, x0=-3, x1=3, z0=.4, z1=3, y=-.2, c='#FFFFFF', l=1.3):
    r = random.Random(seed); [box((l*r.uniform(.5, 1.3), .02, .03), c, None, (r.uniform(x0, x1), y+r.uniform(-.4, 1), r.uniform(z0, z1)), bev=0, emit=.8) for _ in range(n)]
def rays(c='#FFE27A', n=8, r0=.75, r1=1.05, loc=(0, 0, 0), y=-.05):
    for i in range(n): a = 2*math.pi*i/n; box((r1-r0, .03, .06), c, None, (loc[0]+(r0+r1)/2*math.cos(a), loc[1]+y, loc[2]+(r0+r1)/2*math.sin(a)), (0, -math.degrees(a), 0), bev=.01, emit=1)
def jungle(seed=1, hole=None, h=2.1, n=2600, x=(-7, 7), y=(.3, 5), front=None, floor='#9C6B52', **k):
    """풀숲. hole(x,y) 참이면 비움. front=(y0,y1,개수,높이) 앞쪽 낮은 풀"""
    mind(seed, hills=False); box((30, 9, .03), floor, None, (0, 1.2, .02), bev=0, rough=.9); grassm(*x, *y, n, h, seed, (lambda a, b: not hole(a, b)) if hole else None, **k)
    if front: grassm(-5, 5, front[0], front[1], front[2], front[3], seed+5, (lambda a, b: not hole(a, b)) if hole else None)
def path(w=.9, y0=-3, y1=5, x=0, c='#D9AE78'): box((w, y1-y0, .03), c, None, (x, (y0+y1)/2, .05), bev=0, rough=.9)
def roomset(door='shut', gap=0, x=-.9):
    """현관과 거실: 왼쪽에 문, 오른쪽에 소파 자리"""
    box((16, 9, .1), '#D9A566', None, (0, 0, -.05), bev=0); box((16, .1, 6), '#F1E3CB', None, (0, 2.6, 3), bev=0); box((16, .14, .22), '#FFFFFF', None, (0, 2.53, .11), bev=.02); box((2.2, 1.5, .03), '#8A95A8', None, (x, 1.7, .03), bev=.01)
    box((1.55, .16, 2.75), '#FFFFFF', None, (x, 2.5, 1.37), bev=.03)
    if door == 'shut': box((1.3, .14, 2.55), '#3C8C6E', None, (x, 2.42, 1.28), bev=.03); [box((.95, .05, .8), '#4FA583', None, (x, 2.34, z), bev=.03) for z in (.75, 1.85)]; ball(.07, YEL, None, (x+.48, 2.27, 1.25), rough=.2)
    else: box((1.3, .05, 2.55), '#BFE6FA', None, (x, 2.41, 1.28), bev=0, emit=1.0); e = empty(None, (x-.65, 2.35, 0), (0, 0, -gap)); box((1.3, .1, 2.55), '#3C8C6E', e, (.65, 0, 1.28), bev=.03); ball(.07, YEL, e, (1.15, -.1, 1.25), rough=.2)
def sneak(g, c='#FFFFFF'): [box((.3, .5, .2), c, g.root, (x, -.07, .1), bev=.08) for x in (-.15, .15)]; [box((.31, .2, .08), '#2E8BE0', g.root, (x, -.14, .13), bev=.03) for x in (-.15, .15)]; return g
def huh(g):
    """간신의 '어?' 얼굴: 눈썹 번쩍, 입 동그랗게"""
    for o in g.head.children:
        if abs(o.location.z-.435) < .01: o.location.z = .47; o.rotation_euler.y = 0
    return g
def street(rain=False):
    sky = '#9DB2C6' if rain else '#A9DDF7'; box((30, 18, .1), '#8D94A3' if rain else '#B9BEC9', None, (0, 2, -.05), bev=0); box((40, .1, 16), sky, None, (0, 9, 6), bev=0, emit=.45)
    for x, h, c in ((-6.3, 3.6, '#E88F6A'), (-4, 3, '#F2C66B'), (3.9, 3.3, '#7FB7A0'), (6.2, 3.9, '#D9839A')):
        box((2, 2, h), c, None, (x, 5.5, h/2), bev=.05); box((2.2, 2.2, .22), '#FFFFFF', None, (x, 5.5, h+.08), bev=.04); [box((.5, .06, .55), '#FFF3C4' if rain else '#DDF3FF', None, (x+a, 4.48, z), bev=.02, emit=.4) for a in (-.5, .5) for z in (1.1, 2.1, 3.0) if z < h-.4]

# ───────── 스토리보드 그림 ─────────
G = {}
def g(f): G[f.__name__] = f; return f
def E_(**p): return N_(**{**dict(hat=.3), **p})                     # 아직 안전모가 큰 신입
def holdN(m, k='r', **kw): return shovel3(m.hand(k), **kw)
# 1 첫 출근
@g
def a1(): roomset(); m = sneak(ganshin((-.9, 1.15, 0), 180, 'flat')); m.arm('r', 62, 14, 10); SofaC(x=2.7, y=1.2, turn=-22, k=1.0, face=False); lit('out'); cam((.5, -4.9, 1.9), (.5, 1, 1.2), 36)
@g
def a2(): roomset(); m = sneak(ganshin((-.9, 1.15, 0), 180, 'flat')); m.arm('r', 62, 14, 10); m.nod(0, 62); SofaC(x=2.7, y=1.2, turn=-22, k=1.0, face=False); lit('out'); cam((.2, -3.2, 1.9), (.55, 1, 1.3), 36)
@g
def a3():
    roomset(); m = ganshin((-.9, 1.15, 0), 180, 'flat'); m.nod(0, 62); cyl(.2, .05, '#FFB3C6', m.head, (0, .335, .75), (90, 0, 0), emit=3); cyl(.14, .06, '#FF7FA3', m.head, (0, .335, .75), (90, 0, 0), emit=2)
    glow((-.9, .2, 2.2), 15, (1, .6, .75)); lit('dusk'); cam((-.5, -1.1, 2.25), (-.9, 1.1, 1.98), 40)
@g
def a4():
    mind(2); pipes(); crane(-4.3, 3, .95, 12); crane(4.4, 3.4, .9, 170); sign("머릿속 현장", .42, 3, .8, YEL, '#22252B', None, (0, 2.6, 3.1)); [cyl(.08, 3.1, '#8A95A8', None, (k*1.35, 2.7, 1.55), seg=14) for k in (-1, 1)]
    ants(7, -3.8, 3.8, 1, 2.6, 3, run=18, turn=lambda r, x, y: r.choice((-50, 50)), avoid=((-.9, 0, 1.1),)); m = E_(x=-1, y=-.4, turn=55, hat=1, mouth='grin', lf=40, rf=-40, lb=50, bow=10); [cone(x, -.6) for x in (1.9, 2.6, -3.2)]; lit(); cam((0, -7.2, 2.3), (0, 0, 1.55), 34)
@g
def a5():
    mind(3); crane(-3.6, 3.2); box((.8, .8, 5), '#D9455F', None, (.9, 0, 2.5), bev=.08); [box((.84, .84, .22), '#FFFFFF', None, (.9, 0, z), bev=.03) for z in (.5, 1.9, 3.3)]; m = E_(x=-.35, y=0, turn=82, hat=1, mouth='open', bow=30, hu=6); rays(n=7, loc=(.33, -.5, 1.55), r0=.18, r1=.4); B_(x=2.5, y=.3, turn=-50, lf=55, rf=55, lb=100, rb=100, lo=-18, ro=-18); lit(); cam((.6, -5.4, 1.7), (.6, 0, 1.1), 40)
@g
def a6(): mind(4); pipes(); B_(turn=-12, mouth='open', rf=75, ro=20, rb=35, mo=.8, px=-.5); lit(); two(3.5, 1.5, 0, 0, 1.15, 42)
@g
def a7(): mind(5); m = E_(turn=14, mouth='oh', hat=.1, hro=-8, bz=1.5, lf=150, lb=35, lo=10, px=.5); lit(); two(3.3, 1.35, 0, 0, 1.2, 42)
@g
def a8(): mind(6); pipes(); crane(3.6, 3, 1, 180); E_(x=-.75, turn=18, mouth='open', hu=20, pz=1, eo=1.1, hat=.05, lf=55, rf=55, lb=70, rb=70, lo=0, ro=0); B_(x=.95, turn=-25, px=-.7); lit(); cam((0, -5.2, .95), (0, 0, 1.35), 38)
@g
def a9(): mind(7); pipes(); m = E_(x=-.9, turn=42, mouth='oh', px=.6, lf=65, rf=65, lb=30, rb=30, bz=1); b = B_(x=.95, turn=-42, mouth='open', mo=.7, rf=80, lf=40, lb=20); e = shovel3(None, (0, -.55, 1.0), (0, 72, 0), 1.15); lit(); two(4.6, 1.4, 0, 0, 1.05, 42)
@g
def a10(): mind(8, '#B8485E', '#D9657A', '#E07E8F'); pipes(4.6); Speaker(z=1.95, k=1.25, siren=1, mo=1, br=-10, px=.3, pz=-.3); [box((.7, .05, .1), '#FFD21A', None, (k*(1.75+.0*i), .2, 1.75+.38*i), (0, -k*18*i, 0), bev=.03, emit=.8) for k in (-1, 1) for i in (-1, 0, 1)]; lit('red'); cam((0, -5.2, 1.3), (0, 0, 1.75), 40)
@g
def a11(): mind(9, '#C9586E', '#E27A8D', '#EE97A6'); ants(6, -3.6, 3.4, 1.3, 2.4, 2, mouth='open', turn=40, run=25); m = B_(turn=20, eo=1.1, br=20, bz=0, mouth='open', mo=1.25, rf=40, ro=85, rb=5, lf=160, lo=10, lb=15, bow=6); holdN(m, 'l', rot=(150, 0, 0)); lit('red'); two(4.1, 1.3, 0, .15, 1.2, 40)
def stampede(d=1, m=None, seed=4, **k): return ants(26, -4.4, 4.4, -.5, 2.6, seed, turn=lambda r, x, y: d*r.uniform(55, 80), run=lambda r, x, y: r.choice((-38, 38)), bow=12, mouth=lambda r, x, y: r.choice(('open', 'grin')), z=lambda r, x, y: r.choice((0, .1)), lf=-50, **k)
@g
def a12(): mind(10); pipes(); stampede(1, avoid=((0, -.2, .7),)); N_(x=0, y=-.1, z=.72, rx=-78, turn=100, hat=.6, mouth='oh', bz=1.6, lf=160, rf=160); speed(12, 2, -4, 4, .3, 2.8, .5); lit('dusk'); cam((0, -6.3, 2.0), (0, 0, 1.0), 38)
@g
def a13(): mind(11); pipes(); ants(9, -4, 4, 1.2, 2.6, 6, turn=65, run=35); E_(x=-1.35, y=.2, turn=62, hat=.45, mouth='open', lf=-45, rf=60, rb=40, bow=12, hr=5); b = B_(x=.9, turn=35, ht=-62, mouth='open', eo=1, mo=1.2, lf=60, rf=-50, lb=50, bow=10); speed(8, 5); lit(); cam((-.2, -5.6, 1.6), (-.1, 0, 1.05), 40)
@g
def a14(): jungle(2, lambda x, y: y < 1.1 and x < 1.9, 2.2); outsign(1.0, .05, True, 25, 1.15, .2); N_(x=-1.5, y=-.1, z=.35, rx=78, turn=90, hat=.15, hu=42, mouth='oh', bz=1, lf=150, rf=150, px=.4); [ball(.12, '#F7D9C0', None, (-2.4+.3*i, .1, .2+.1*(i % 2))) for i in range(4)]; lit(); cam((-.3, -5.2, 1.9), (-.2, 0, .8), 40)
@g
def a15(): jungle(3, lambda x, y: y < 1.0, 2.3, x=(-7, 2.2)); outsign(-2.2, .2, True, 10, 1, .2); b = B_(x=1.35, turn=52, mouth='open', lf=-60, rf=50, rb=40, bow=12); E_(x=.1, turn=60, ht=-95, bow=-12, mouth='oh', px=-.3, rf=70, ro=-5, lf=-10, lo=45, z=.08); speed(6, 3, 1, 3); lit(); cam((-.2, -5.6, 1.7), (-.1, 0, 1.05), 38)
# 2 소파 고속도로
@g
def b1(): mind(1); sunsetwall(14); highway(8, 9, -6, 13); SofaC(x=0, y=11.5, k=3.1, eo=.45); N_(x=-1, y=-1.4, turn=180, hat=.2); b = B_(x=1, y=-1.4, turn=180); holdN(b); ants(6, -3.5, 3.5, 2, 5, 3, turn=180, run=20); lit('dusk'); cam((0, -6.9, 2.9), (0, 3, 1.75), 32)
@g
def b2(): sunsetwall(5); highway(8, 9, -3, 4); N_(turn=8, hat=0, mouth='open', mo=1.7, eo=1.15, bz=1.8, pz=.4, lf=20, lo=35, rf=20, ro=35); lit('dusk'); two(3.0, 1.35, 0, 0, 1.2, 40)
@g
def b3(): sunsetwall(8); highway(8, 12, -5, 7, lamps=False); SofaC(x=-2.6, y=6, k=1.7); m = B_(x=.5, turn=-28, mouth='open', mo=.5, eo=.5, px=-.6, rf=35, rb=70); holdN(m, rot=(20, 0, 0)); lit('dusk'); two(3.9, 1.45, 0, 0, 1.15, 40)
@g
def b4():
    mind(2); highway(8, 11, -5, 7); cyl(.55, 1.7, '#AEB8C8', None, (.3, 1.4, .62), (0, 90, 0), rough=.2); box((1.5, 1.5, .5), YEL, None, (.3, 2.5, .95), bev=.1); box((1.3, .12, .9), YEL, None, (.3, 3.1, 1.6), bev=.03); Ant('', x=.3, y=2.2, z=1.15, lf=60, rf=60, k=1.1)
    for i, (x, y) in enumerate(((1.9, .5), (2.9, 1.0), (3.7, .3), (-3.9, .9))): Ant('shovel', x=x, y=y, turn=-40+20*i, bow=22, rf=55, lf=50, happy=i % 2)
    box((2.4, 1.3, .04), '#2A2E39', None, (.3, .1, .09), bev=.01); E_(x=-1.9, y=.1, turn=40, mouth='open', rf=75, ro=5, rb=10, px=.6, bz=.8); lit('dusk'); cam((.4, -5.8, 2.1), (.4, 0, 1.05), 38)
@g
def b5(): mind(3); highway(8, 11, -5, 7); E_(x=-.95, turn=38, mouth='flat', px=.7, br=-12); b = B_(x=.9, turn=-30, mouth='open', mo=.8, lf=65, lo=10, lb=60, px=-.6); ants(4, 2, 4, 1, 2.3, 2, bow=20, rf=50); lit('dusk'); two(4.6, 1.45, 6, 0, 1.1, 42)
def count(n, bm='flat', nm='flat', **k): mind(4); highway(8, 13, -5, 5, lamps=False); board('딱 한 번만', n, 0, 1.6, 2.35, 1.05); E_(x=-1.9, y=.1, turn=150, ht=-10, hu=14, mouth=nm, **k); return B_(x=1.95, y=.1, turn=-28, mouth=bm, rf=20, ro=40, lf=100, lo=50, mo=.6)
@g
def b6(): b = count('3,650'); b.pose(lf=70, lo=100, lb=0); holdN(b, 'l', rot=(150, 0, 0), s=.8); lit('dusk'); cam((0, -6.0, 1.7), (0, 0, 1.55), 38)
@g
def b7(): mind(4); highway(8, 13, -5, 5, lamps=False); board('딱 한 번만', '3,651', .1, 1.7, 2.55, 1.05); E_(x=-1.15, y=-.5, turn=28, mouth='wave', br=-15, eo=.9, px=.9); B_(x=1.2, y=-.5, turn=-14, mouth='open', mo=.5, hu=10, pz=.9, eo=.6, lf=50, rf=50, lb=100, rb=100, lo=-15, ro=-15); lit('dusk'); cam((0, -5.8, 1.55), (0, 0, 1.5), 40)
@g
def b8(): mind(5, hills=False); sunsetwall(12); highway(8, 9.6, -6, 11, lamps=False); toll(0, 2.6, 8, 9.6); SofaC(y=10.5, k=2.3); m = N_(x=-1.6, y=-.6, turn=10, hat=.5, htw=140, mouth='oh', lo=70, ro=70); b = B_(x=1.6, y=-.6, turn=-10, hu=-4, rf=130, ro=-12, rb=50); speed(26, 6, -5, 5, .3, 2.5, 0, l=2.2); lit('dusk'); cam((0, -6.9, 2.0), (0, 0, 1.45), 34)
@g
def b9(): mind(6); highway(8, 11, -5, 5, lamps=False); N_(x=-.9, turn=25, hat=.25, htw=175, hro=10, mouth='open', bz=1.3, px=.7, lf=130, lo=12, lb=40); B_(x=.9, turn=-25, mouth='open', mo=.6, eo=.5, px=-.5, rf=30, ro=70, rb=20); lit('dusk'); two(4.5, 1.45, -5, 0, 1.15, 42)
def slide(mir=1): pass
@g
def b10():
    roomset(x=-3.2); s = SofaC(x=1.5, y=.7, k=1.25, face=False); m = huh(sneak(ganshin((.1, -.1, .08), 32, 'open'))); m.bow(-16).arm('l', 35, 40, 30).arm('r', 40, 45, 20); m.nod(0, -22); m.root.rotation_euler.y = R(14); [box((.9+.25*(i % 2), .03, .05), '#FFFFFF', None, (-1.5-.2*(i % 3), .2, .5+.42*i), bev=.01, emit=.6) for i in range(4)]; lit('out'); cam((.35, -4.6, 1.5), (.35, 0, 1.15), 40)
@g
def b11(): mind(7); highway(8, 11, -5, 5, lamps=False); B_(turn=-10, mouth='open', mo=.5, eo=.45, lf=35, rf=35, lo=45, ro=45, lb=60, rb=60, hr=8, br=-10); lit('dusk'); two(3.5, 1.45, 0, 0, 1.15, 42)
# 3 다짐 창고
@g
def c1(): mind(8); pipes(); E_(x=-.8, turn=32, mouth='open', br=14, px=.6, rf=80, rb=75, ro=-5, lf=30, lb=60); B_(x=.95, turn=-20, eo=.5, px=-.5); cone(2.4, .7); lit(); two(4.5, 1.4, 5, 0, 1.1, 42)
def muff(m): [ball(.17, '#4FA3E0', m.head, (k*.47, 0, .3)) for k in (-1, 1)]; box((1.06, .1, .07), '#4FA3E0', m.head, (0, .1, .62 if not m.helm else .98), bev=.02); [box((.07, .1, .6), '#4FA3E0', m.head, (k*.52, .1, .66), bev=.02) for k in (-1, 1)]
@g
def c2(): mind(9); pipes(); E_(x=-1.3, turn=35, mouth='flat', px=.9, br=-12, bz=1); b = B_(x=.35, turn=0, lf=125, rf=125, lb=45, rb=45, lo=18, ro=18, eo=0); muff(b); [Ant('muff', x=1.7+.62*i, y=.1+.3*(i % 2), eo=0 if i % 2 else 1, mouth='flat', k=1.1) for i in range(3)]; lit(); cam((.5, -5.0, 1.5), (.5, 0, 1.1), 40)
@g
def c3(): burst('#F2A32E', '#FFC24A', z=1.9); Speaker(c='#C93A6A', z=1.85, k=1.3, mo=1.3, br=16, siren=0); confetti(60, 4); [cyl(.02, .9, YEL, None, (k*1.55, .1, 1.5), (0, k*70, 0), r2=.24, seg=24, rough=.2) for k in (-1, 1)]; lit(); cam((0, -5.2, 1.4), (0, 0, 1.7), 40)
@g
def c4(): mind(10); pipes(); m = E_(x=.1, turn=48, mouth='open', mo=1.3, br=10, rf=150, lf=-40, lb=40, bow=14, z=.12, eo=1.1); holdN(m, rot=(150, 0, 0)); speed(8, 2, -3, -.8); [Ant('cup', x=x, y=1.6, turn=20, rf=70, mouth='flat', px=.6) for x in (-2.8, -2.1, -1.4)]; confetti(14, 3); lit(); two(4.6, 1.35, 0, 0, 1.15, 40)
@g
def c5():
    mind(11); pipes(); box((3.3, .5, .12), '#C98A4E', None, (1.3, 1.0, .42), bev=.03); [box((.15, .4, .36), '#8A5A34', None, (x, 1.0, .18), bev=.02) for x in (.1, 2.5)]; [Ant('cup', x=.1+.62*i, y=.85, z=.3, rf=95, rb=0, ro=-10, mouth='flat', eo=.6, k=1.15, px=-.6) for i in range(3)]
    b = B_(x=2.45, y=.3, turn=-20, eo=.5, px=-.8, rf=55, rb=80, ro=-10); cup(b.hand(), (0, -.14, -.05), 1.4).rotation_euler.x = R(130); m = E_(x=-1.3, turn=130, ht=-72, mouth='flat', br=-14, lf=10, rf=20, bz=.8); holdN(m, rot=(60, 0, 0)); lit(); cam((.5, -5.6, 1.6), (.5, 0, 1.1), 38)
@g
def c6(): mind(12); m = N_(turn=6, hat=.1, mouth='oh', px=.0, pz=1.2, eo=1.1, bz=1, hu=4); e = plane(m.helm, (0, -.42, .36), (-38, 0, 200), .42); memo("내일은 반드시", None, (1.05, -.1, 1.75), (0, 8, -8), 1.1, .15); lit(); two(3.0, 1.45, 0, .25, 1.35, 40)
def store(seed=1, pile=True):
    box((30, 20, .1), '#C98E6A', None, (0, 3, -.05), bev=0); box((30, .1, 12), '#E0A97F', None, (0, 6, 5), bev=0); [box((.25, .2, 10), '#B97A54', None, (-7+2*i, 5.9, 4), bev=.03) for i in range(8)]
    if pile: planes(420, -.1, 3.4, 4.6, 3.3, seed, .34); planes(40, 0, .8, 4.2, .1, seed+3, .3)
@g
def c7(): store(2); B_(x=2.5, y=-.2, turn=-30, rf=20, ro=60, px=-.6); planes(150, -1.2, .4, 1.9, 1.0, 9, .34); N_(x=-1.2, y=.2, z=-.35, turn=10, hat=.3, mouth='open', bz=1.5, lf=165, rf=165, eo=1.1); [plane(None, (-2.6+.8*i, -.3+.2*(i % 2), 2.2+.35*(i % 3)), (20, 30*i, 40*i), .33) for i in range(7)]; sign("다짐 창고", .32, 2.1, .6, '#8A5A34', '#FFFFFF', None, (2.4, 3.2, 3.4)); lit(); cam((.4, -6.2, 2.3), (.4, 0, 1.45), 36)
@g
def c8(): store(3); planes(190, 0, .3, 1.6, .95, 5, .33); N_(y=.2, z=-.3, turn=8, hat=.25, mouth='open', px=.5, bz=1, lf=165, rf=165, lo=25, ro=25); [plane(None, (x, -.5, z), (20, 10, a), .28) for x, z, a in ((-.85, .75, 40), (.9, .8, -60))]; lit(); two(3.8, 1.6, 0, 0, 1.15, 40)
@g
def c9(): store(4); b = B_(x=0, y=-.1, turn=-8, mouth='open', mo=.6, rf=95, rb=45, ro=8); lit(); two(3.5, 1.5, 0, 0, 1.15, 42)
@g
def c10():
    store(5); m = N_(x=-.9, turn=18, hat=.25, mouth='open', px=.5, pz=-.4, rf=62, lf=62, lb=35, rb=35, ro=-8, lo=-8); [memo(t, None, (x, y, z), (0, a, 0), k, .17) for t, x, y, z, a, k in (("올해부터", .6, .2, 2.3, -6, 1.15), ("다음 주부터", 1.75, .3, 1.75, 5, 1.15), ("진짜로", .65, .0, 1.35, 4, 1.15), ("진짜 진짜로", 1.8, .1, .9, -5, 1.15))]; lit(); two(4.4, 1.5, 0, .4, 1.3, 40)
@g
def c11(): store(6); b = B_(x=.25, turn=-10, mouth='flat', eo=.55, pz=-1, hu=-14, lf=72, rf=72, lb=40, rb=40, lo=-12, ro=-12, br=-16); plane(None, (.1, -.98, .98), (-35, 0, 0), .42); E_(x=-1.35, y=.5, turn=42, mouth='flat', hat=.1, px=.5, bz=.6); glow((.1, -1.6, 1.6), 14); lit(); two(3.9, 1.55, 0, -.2, 1.1, 42)
@g
def c12(): store(7); E_(turn=22, mouth='open', hat=.12, br=-16, bz=.8, px=.6, lf=45, rf=45, lb=75, rb=75, lo=-10, ro=-10); lit(); two(3.3, 1.4, 0, 0, 1.15, 42)
def torch(m, k='r', e=900):
    h = m.hand(k); t = empty(h, (0, -.05, -.1), (0, 0, 0)); cyl(.07, .4, '#CF2127', t, (0, 0, -.15)); cyl(.08, .12, '#F2F4F7', t, (0, 0, -.38), r2=.07); cyl(.1, .02, '#FFF6C8', t, (0, 0, -.46), emit=6); return t
@g
def c13(): store(8); b = B_(x=.1, turn=-32, mouth='open', mo=.45, eo=.6, px=-.3, rf=82, ro=5, rb=5, br=-12); torch(b); glow((-.6, -1.6, 1.3), 40); lit('night'); two(3.5, 1.45, 0, 0, 1.15, 42)
# 4 풀숲
NG = ('#2F7A55', '#3F9A66', '#256447')
@g
def d1(): jungle(4, lambda x, y: y < 1.3, 2.7, cs=NG); outsign(.15, .55, True, 15, 1.2, .2); N_(x=-1.5, y=-.3, turn=160, hat=.3, lo=20); b = B_(x=1.5, y=-.3, turn=-165, rf=75); torch(b); glow((.3, -.2, 1.7), 90); lit('night'); cam((0, -5.6, 1.9), (0, .3, 1.35), 38)
HOLE = lambda x, y: abs(x) < .95 and -1.3 < y < 1.5
def signal(t, x, y, turn=0, s=1): e = empty(None, (x, y, 0), (0, 0, turn)); e.scale = (s,)*3; cyl(.03, .5, '#8A5A34', e, (0, .03, .25), seg=10); box((1.25, .05, .36), '#FFF8E6', e, (0, 0, .58), bev=.02); text(t, .15, '#222222', e, (0, -.04, .58)); return e
@g
def d2(): jungle(5, lambda x, y: abs(x) < 1.25 and y < 2.0, 1.7, y=(-.2, 5), cs=NG); footprint(0, .55, .85); signal("1월 2일 다녀가심", .72, -.75, -6, 1.15); glow((-.3, -.3, 2.2), 110); lit('night'); cam((0, -3.6, 3.5), (0, .25, .25), 38)
@g
def d3(): jungle(6, lambda x, y: y < .5, 2.5, cs=NG); E_(x=-.75, turn=14, mouth='sad', br=-16, pz=-.8, hu=-8, hat=.15); b = B_(x=.85, turn=-10, eo=.5, pz=-.8, hu=-6); grassm(-3, 3, -.9, -.45, 260, .75, 3, cs=NG); glow((0, -2, 1.5), 45); lit('night'); two(4.1, 1.6, 0, 0, 1.15, 42)
SE = dict(wall='#D9A766', fold='#E8BE82', fold2='#F0CD98', floor='#DDAE72')
@g
def d4(): mind(3, **SE); footprint(0, -.3, .7, c='#8A5A34'); ants(12, -3.4, 3.4, .9, 2.4, 2, '', mouth='open', happy=True, lf=165, rf=165, z=lambda r, x, y: r.choice((0, .15))); B_(x=-1.6, y=.2, turn=18, happy=True, mouth='open', lf=165, rf=165, mo=1.3, z=.15); confetti(36, 7); lit('sepia'); cam((0, -5.6, 2.2), (0, 0, 1.15), 36)
@g
def d5(): mind(3, **SE); footprint(0, -.3, .7, c='#8A5A34'); ants(12, -3.4, 3.4, .9, 2.4, 2, '', mouth='sad', hu=-12, pz=-.6, eo=.7); B_(x=-1.6, y=.2, turn=18, mouth='flat', eo=.45, br=-18, hu=-10, pz=-.6, bow=6); [box((.1, .07, .012), c, None, (-2.5+.42*i, -.9+.33*(i % 4), .01), (0, 0, 40*i), bev=0) for i, c in enumerate(['#F2C230', '#CF2127', '#1E5BD6', '#58B86B']*3)]; lit('sepia'); cam((0, -5.6, 2.2), (0, 0, 1.15), 36)
@g
def d6(): jungle(7, lambda x, y: y < .6, 2.4, cs=NG); m = E_(x=-.75, turn=35, mouth='open', hat=.12, br=10, bz=1, lf=80, rf=80, lb=70, rb=70, lo=-4, ro=-4, px=.6, z=.1); B_(x=.95, turn=-18, eo=.5, px=-.5); glow((0, -2, 1.7), 50); lit('night'); two(4.3, 1.45, 0, 0, 1.15, 42)
@g
def d7(): mind(3, **SE); path(2.2, -4, 6.5, 1.1, '#FFF3D0'); [ball(.05, '#FFFFFF', None, (1.1+.8*math.sin(i*2.1), -1+.6*i, .15), emit=4) for i in range(9)]; grassm(-6, -.3, 1.5, 5, 500, 1.5, 3, cs=('#B89A4A', '#C9AC5A', '#A88838')); grassm(2.6, 7, 1.5, 5, 500, 1.5, 4, cs=('#B89A4A', '#C9AC5A', '#A88838')); m = B_(x=-.9, turn=35, hat='own', mouth='grin', eo=1.05, bz=.5, lf=45, rf=45, lb=80, rb=80, lo=-10, ro=-10, px=.5); m.pose(hat=.35); part(m.mst, False); lit('sepia'); cam((.3, -5.3, 1.8), (.3, 0, 1.1), 38)
@g
def d8(): mind(3, **SE); path(2.2, -4, 6.5, 1.1, '#FFF3D0'); grassm(-6, 7, .55, 5, 1800, 2.1, 3, cs=('#B89A4A', '#C9AC5A', '#A88838')); grassm(.1, 3.2, -1.2, .5, 190, 1.0, 6, cs=('#B89A4A', '#C9AC5A', '#A88838')); m = B_(x=-.9, turn=35, mouth='sad', eo=.7, pz=-.7, px=.4, hu=-10, br=-20); m.pose(hat=.35); part(m.mst, False); lit('sepia'); cam((.3, -5.3, 1.8), (.3, 0, 1.1), 38)
@g
def d9(): jungle(8, lambda x, y: y < .7, 2.5, cs=NG); B_(turn=-22, mouth='open', mo=.45, eo=.5, br=-14, px=-.4, pz=-.3); glow((-.6, -1.8, 1.7), 45); lit('night'); two(3.3, 1.45, 0, 0, 1.15, 42)
@g
def d10(): jungle(9, lambda x, y: abs(x-.3) < 1.0 and y < 2.0, 1.5, y=(-.4, 5), cs=NG, n=3400); box((1.95, 2.7, .03), '#C99A6E', None, (.3, .65, .03), bev=0); grassm(-.62, 1.22, -.6, 1.95, 420, .1, 5, cs=('#7CC96B', '#8FD67C')); footprint(.3, .7, .8); m = E_(x=-1.25, y=-.75, turn=52, hat=0, bow=22, hu=-6, mouth='oh', pz=-.6, px=.5, rf=55); glow((.3, -.5, 2.3), 110); lit('night'); cam((.1, -4.5, 3.2), (.1, .1, .6), 38)
@g
def d11(): jungle(10, lambda x, y: y < .7, 2.4, cs=NG); E_(x=-.95, turn=38, mouth='flat', hat=.1, eo=.8, px=.8, br=10); B_(x=.9, turn=40, ht=12, mouth='oh', mo=.6, eo=.7, px=.9, pz=.6, lf=-25, rf=-25, lb=30, rb=30); [ball(.05, '#FFFFFF', None, (1.75+.17*i, -.5, 1.38+.06*i), emit=.6) for i in range(2)]; glow((0, -2, 1.7), 50); lit('night'); two(4.3, 1.45, 0, 0, 1.15, 42)
@g
def d12():
    jungle(11, lambda x, y: y < .7, 2.4, cs=NG); m = B_(x=.75, turn=188, lf=12, rf=130, rb=55, ro=-6); e = empty(m.body, (.22, .44, .22), (0, 0, 0)); [cyl(.03, .34, '#DDE3EA', e, (k*.02, .02, .12), (0, k*12, 0), r2=.008, seg=10) for k in (-1, 1)]; [cyl(.085, .05, '#F2602B', e, (k*.09, .02, -.12), (90, 0, 0)) for k in (-1, 1)]; [cyl(.045, .06, FUR2, e, (k*.09, .02, -.12), (90, 0, 0)) for k in (-1, 1)]; box((.3, .05, .2), '#244E93', m.body, (.22, .42, .3), bev=.02) if 0 else None
    E_(x=-.9, y=-.1, turn=45, mouth='grin', hat=.08, px=.8, pz=-.5, eo=.9); rays('#FFF6C8', 6, .3, .42, (.55, -.5, .45)); glow((.3, -2, 1.6), 55); lit('night'); two(4.2, 1.4, 0, 0, 1.05, 42)
@g
def d13(): jungle(12, lambda x, y: y < .7, 2.4, cs=NG); outsign(.75, -.1, False, -8, 1.15); m = N_(x=-.55, turn=35, hat=None, happy=True, mouth='grin', bow=14, rf=55, rb=20, ro=-10); helmet3(None, YEL, (.55, -.45, .2), (10, 0, 30)); [ball(.06, '#C99A6E', None, (.55+.35*math.cos(i), -.6, .15+.12*(i % 3))) for i in range(6)]; glow((0, -2, 1.7), 50); lit('night'); two(4.1, 1.5, 0, .1, 1.05, 42)
@g
def d14(): jungle(13, lambda x, y: y < .8, 2.4, cs=NG); outsign(-1.95, .2, False, 8, 1.1); E_(x=-.7, turn=30, hat=.12, mouth='flat', eo=1.05, br=12, px=.6, lf=45, rf=45, lb=100, rb=100, lo=-15, ro=-15); B_(x=1.05, turn=-28, mouth='open', mo=.5, px=-.6, rf=30, ro=40); glow((0, -2, 1.7), 50); lit('night'); cam((-.2, -4.9, 1.5), (-.2, 0, 1.15), 42)
# 5 무전
def nightspot(seed, hole=.9): jungle(seed, lambda x, y: y < hole, 2.5, cs=NG); outsign(-2.1, .3, False, 8, 1.1)
@g
def e1():
    nightspot(14); lamp(1.55, .35); m = E_(x=-.3, turn=10, sit=1, hat=.1, mouth='flat', pz=-.5, px=.3, lf=62, rf=62, lb=62, rb=62, lo=-12, ro=-12); r = ball(.15, '#FFFFFF', None, (-.22, -.78, .93)); r.scale = (1, .8, .9); box((.14, .05, .12), '#22302A', None, (-.22, -.9, .86), bev=.02); Radio(x=.85, y=-.35, turn=-12, k=.75, ant=-5); lit('night'); cam((-.1, -5.3, 1.7), (-.1, 0, 1.0), 38)
@g
def e2(): nightspot(15, .6); Radio(y=-.2, turn=-6, k=1.5, ant=-8); [cyl(.5+.22*i, .03, '#8FE3FF', None, (-.35, .45+.05*i, 2.25), (90, 0, 0), emit=.25) for i in range(0)]; lamp(1.5, .2); lit('night'); two(3.5, 1.1, 0, 0, .98, 42)
@g
def e3(): nightspot(16); lamp(1.9, .3); m = E_(x=-.6, turn=42, hat=.1, mouth='open', bz=1.3, px=.7, pz=-.3, bow=10, lf=40, rf=60, lb=60, rb=40); Radio(x=.7, y=-.3, turn=-32, k=1.15, ant=-8); glow((-.2, -1.8, 1.4), 16); lit('night'); two(4.0, 1.4, 0, .1, 1.05, 42)
def cab(x, y, turn=0, s=1):
    e = empty(None, (x, y, 0), (0, 0, turn)); e.scale = (s,)*3; K = '#23252E'; box((3.0, 1.4, .62), K, e, (0, 0, .68), bev=.18, rough=.15); box((1.75, 1.3, .8), K, e, (.3, 0, 1.28), bev=.22, rough=.15); [box((.72, 1.34, .46), '#BFE3F5', e, (a, 0, 1.36), bev=.06, rough=.1) for a in (-.14, .74)]; box((.62, .3, .22), '#FFB52E', e, (.1, 0, 1.8), bev=.06, emit=1); text("TAXI", .17, '#22252B', e, (.1, -.17, 1.8))
    for a in (-.95, .95): cyl(.34, 1.5, '#0B0C0F', e, (a, 0, .34), (90, 0, 0)); cyl(.17, 1.54, '#C9D1DB', e, (a, 0, .34), (90, 0, 0))
    ball(.13, '#FFF2B0', e, (-1.5, -.45, .74), emit=2); return e
@g
def e4():
    box((40, 20, .1), '#DCE6EE', None, (0, 4, -.05), bev=0); box((40, .1, 14), '#2C3D63', None, (0, 9, 5), bev=0); r = random.Random(5)
    for i in range(9): box((.5, 16, .03), '#7B8698', None, (-7+1.75*i, 4, .02), bev=0)
    for j in range(7): box((40, .45, .03), '#7B8698', None, (0, -1.3+1.75*j, .035), bev=0)
    for i in range(8):
        for j in range(5): h = r.uniform(.4, 1.5); box((1.0, 1.05, h), r.choice(['#E88F6A', '#F2C66B', '#7FB7A0', '#D9839A', '#8FB3E0']), None, (-6.1+1.75*i, 1.3+1.75*j, h/2), bev=.06)
    cab(-.4, -.95, 0, .75); pts = [(-3.6, -1.3), (-1.75, -1.3)]; Radio(x=2.35, y=-1.1, turn=-16, k=1.35, eyes='happy', ant=-10); sign("외울 길  25,000개", .36, 3.5, .66, '#FFFFFF', '#CF2127', None, (-.9, 1.2, 2.75)); lit(); cam((.1, -7.2, 3.4), (.1, 0, 1.25), 38)
def brainside(x, z, s, big):
    e = empty(None, (x, .6, z)); e.scale = (s,)*3; r = random.Random(6)
    for i in range(46): a = r.uniform(0, 6.28); m = math.sqrt(r.random()); o = ball(.27, '#F2A7B5' if i % 2 else '#E992A3', e, (m*math.cos(a), .25-.12*(1-m), .68*m*math.sin(a)+.05)); o.scale = (1.3, .5, .8)
    o = ball(.34, '#D97F91', e, (.72, .2, -.55)); o.scale = (1.2, .5, .8); box((.24, .2, .5), '#E992A3', e, (.3, .25, -.72), (0, -14, 0), bev=.08)
    for i in range(9): t = i/8; hot = big and i > 5; ball(.1+(.06 if hot else 0), '#FFD21A' if hot else '#A8506A', e, (-.42+.95*t, -.12, -.12+.2*math.sin(t*3.1)), emit=1.8 if hot else 0)
@g
def e5(): dark('#22304F', '#2A3B63'); brainside(-1.55, 1.75, 1.25, True); brainside(1.55, 1.75, 1.25, False); sign("합격한 사람들", .24, 1.9, .42, '#FFD21A', '#22252B', None, (-1.55, .2, 2.95)); sign("떨어진 사람들", .24, 1.9, .42, '#C9D1DB', '#22252B', None, (1.55, .2, 2.95)); text("해마 뒤쪽이 커짐", .2, '#FFD21A', None, (-1.55, .1, .62), emit=1); text("변화가 안 보임", .2, '#DDE3EA', None, (1.55, .1, .62), emit=.8); light(260, .5); cam((0, -5.9, 1.7), (0, 0, 1.6), 40, -.07)
@g
def e6(): nightspot(17); lamp(1.7, .4); m = E_(x=-.35, turn=16, hat=.05, mouth='grin', eo=.95, pz=-.9, px=.4, hu=-8, bow=14, rf=50, rb=25, ro=-6, lf=20); holdN(m, rot=(20, 0, 0), s=.62); box((.9, .6, .05), '#D9AE78', None, (-.1, -.8, .04), bev=.02); [ball(.05, '#C99A6E', None, (.1+.14*i, -.75, .1+.05*(i % 2))) for i in range(4)]; Radio(x=1.0, y=-.1, turn=-22, k=.8); glow((-.2, -1.9, 1.5), 16); lit('night'); two(4.0, 1.5, 0, .1, .98, 42)
@g
def e7():
    nightspot(18, 1.6); box((6.2, .08, 1.5), '#22304F', None, (-.35, .9, 2.0), bev=.06); W_ = 5.2; x0 = -2.95; box((W_, .05, .1), '#5B6B94', None, (x0+W_/2, .84, 1.75), bev=.02)
    f = lambda d: x0+W_*d/270
    box((f(254)-f(18), .05, .12), '#8FE3FF', None, ((f(18)+f(254))/2, .82, 1.75), bev=.02, emit=.5)
    for d, c, t in ((18, '#FFFFFF', '빠르면'), (66, '#FFD21A', '중간'), (254, '#FFFFFF', '느리면')): ball(.11, c, None, (f(d), .78, 1.75), emit=1.5); text(f"{d}일", .34 if d == 66 else .25, c, None, (f(d)+(.1 if d == 66 else 0), .8, 2.1), emit=1); text(t, .17, c, None, (f(d)+(.1 if d == 66 else 0), .8, 2.47), emit=.8)
    Radio(x=2.3, y=-.4, turn=-22, k=1.2, ant=-8); E_(x=-1.2, y=-.35, turn=150, hat=.1, hu=12) if 0 else None; glow((0, -1.5, 2.2), 40); lit('night'); cam((-.1, -5.9, 1.5), (-.1, 0, 1.45), 40)
@g
def e8(): nightspot(19, .6); Radio(y=-.2, turn=10, k=1.5, ant=75, eyes='sad', roll=-5); lamp(1.6, .2); lit('night'); two(3.5, 1.1, 0, 0, .98, 42)
def lunch(par, loc, c='#CF2127', s=1): e = empty(par, loc); e.scale = (s,)*3; box((.46, .34, .2), c, e, bev=.04); box((.48, .36, .05), '#FFE48A', e, (0, 0, .1), bev=.02); ball(.06, '#FFE48A', e, (0, 0, .16)); return e
@g
def e9(): nightspot(20, .55); lamp(-1.5, .1); m = B_(x=.55, y=-.05, turn=-20, mouth='flat', eo=.6, px=.9, lf=70, rf=70, lb=25, rb=25, lo=-6, ro=-6); lunch(None, (.28, -.78, 1.0), '#CF2127', 1.15); lunch(None, (.28, -.78, 1.24), '#2E8BE0', 1.15); E_(x=-1.15, y=-.1, turn=45, hat=.08, mouth='oh', bz=1.3, px=.8); grassm(1.2, 3, -.5, .5, 260, 2.1, 4, cs=NG); glow((0, -2, 1.5), 35); lit('night'); cam((-.1, -4.7, 1.5), (-.1, 0, 1.1), 42)
@g
def e10():
    nightspot(21); lamp(1.9, .35); m = E_(x=-.6, turn=22, sit=1, hat=.05, happy=True, mouth='grin', lf=50, rf=50, lb=60, rb=60, lo=-10, ro=-10); b = B_(x=.65, turn=-22, sit=1, eo=.5, px=-.8, lf=62, rf=45, lb=25, rb=60, lo=-26, ro=-8); [lunch(None, (x, -.82, .62), c, .95) for x, c in ((-.42, '#CF2127'), (.48, '#2E8BE0'))]; box((.17, .12, .09), '#FFD84A', None, (-.02, -.95, .98), (0, 20, 0), bev=.03); glow((.1, -2, 1.4), 24); lit('night'); two(4.2, 1.45, 0, .1, .98, 42)
# 6 첫 발
DJ = ('#4FAE5A', '#6BC46A', '#3A9450')
def morning(seed, hole=.9, sgn=True, **k): jungle(seed, lambda x, y: y < hole, 2.4, cs=DJ, **k); sgn and outsign(-2.1, .3, False, 8, 1.1)
@g
def f1(): morning(22); E_(x=-.46, turn=8, sit=1, roll=10, hr=10, eo=0, hat=.15, mouth='oh', mo=.5); B_(x=.5, turn=-6, sit=1, roll=-8, hr=-9, eo=0, mouth='flat'); cup(None, (1.55, -.3, .16), 1.6); Radio(x=-1.5, y=-.2, k=.7, eyes='flat'); lit('dawn'); two(4.4, 1.4, 0, .05, .95, 42)
@g
def f2(): morning(23, 1.4); c = cup(None, (.55, -1.1, .33), 3.2); [cyl(r, .012, c_, None, (.55, -1.1, .66+.006*i), seg=40) for i, (r, c_) in enumerate(((.27, '#A8714A'), (.2, '#6B3F26'), (.13, '#A8714A'), (.06, '#6B3F26')))]; E_(x=-.75, y=.25, turn=22, sit=1, hat=.1, mouth='oh', bz=1.5, px=.7, pz=-.6, eo=1.1); B_(x=1.75, y=.5, turn=-22, sit=1, eo=1, mouth='flat', px=-.6, pz=-.6); lit('dawn'); cam((.35, -4.1, 1.75), (.35, 0, .85), 40)
@g
def f3(): morning(24, 1.0, sgn=False); Sneaker(x=.3, y=2.0, z=1.75, turn=-22, k=1.75, tilt=12); E_(x=-2.15, y=-.3, turn=152, hat=.2, hu=18, lo=40); B_(x=2.5, y=-.3, turn=-155, hu=18); lit('dawn'); cam((0, -6.3, 1.4), (0, 0, 2.0), 34)
@g
def f4(): morning(25, .6, sgn=False); B_(turn=-8, mouth='open', mo=.9, eo=1.2, bz=1.2, br=-10, pz=.8, hu=8); lit('dawn'); two(2.9, 1.45, 0, 0, 1.25, 42)
@g
def f5(): morning(26, .9, sgn=False); Sneaker(x=1.6, y=1.2, z=0, turn=-20, k=1.25); E_(x=-.9, turn=10, z=.3, hat=.1, mouth='open', mo=1.5, eo=1.1, bz=1, lf=165, rf=100, ro=45); rays('#FFE27A', 8, .9, 1.1, (-.9, .3, 1.35)) if 0 else None; lit('dawn'); cam((.1, -5.2, 1.3), (.1, 0, 1.3), 38)
@g
def f6(): mind(5); pipes(); m = B_(x=-.6, turn=20, mouth='open', mo=1.3, eo=1.1, br=16, rf=70, ro=70, lf=150, lb=20); [Ant('', x=.9+.75*i, y=.5+.2*(i % 2), mouth='open', lf=150, rf=150, run=25, turn=-30, k=1.1) for i in range(3)]; [cup(None, (1.0+.7*i, .2, 1.55+.25*(i % 2)), 1).rotation_euler.__setitem__(1, R(60+40*i)) for i in range(3)]; lit('dawn'); cam((.4, -4.9, 1.5), (.4, 0, 1.2), 40)
@g
def f7(): morning(27, .8, sgn=False, x=(-7, 7)); stop = ants(11, -2.2, 3.6, -.2, .7, 3, mouth='flat', bow=-12, turn=lambda r, x, y: r.uniform(-20, 20)+150, lo=70, ro=70); Ant('shovel', x=-.4, y=-1.5, turn=-22, mouth='open', k=1.9, lf=40, lo=60, eo=1.1, px=-.6); E_(x=-2.0, y=-.7, turn=40, mouth='open', hat=.1, px=.6, br=10, rf=30, ro=70); lit('dawn'); cam((-.3, -5.3, 1.7), (-.3, 0, 1.05), 38)
@g
def f8(): jungle(28, lambda x, y: y < 2.4, 2.2, cs=DJ); box((1.7, 3, .04), '#C99A6E', None, (0, .2, .04), bev=.01); footprint(0, .3, .85); [Ant('shovel', x=1.75*math.cos(a)*1.05, y=.25+1.6*math.sin(a), turn=math.degrees(math.atan2(-math.cos(a), math.sin(a))), bow=22, rf=55, lf=45, k=1.1) for a in [6.28*i/12 for i in range(12) if i not in (8, 10)]]; m = E_(x=-1.15, y=-1.2, turn=140, bow=20, hat=.1, rf=50); holdN(m); b = B_(x=1.2, y=-1.2, turn=-140, bow=20, rf=50); holdN(b); lit('dawn'); cam((0, -5.3, 4.2), (0, 0, .7), 36)
@g
def f9(): jungle(29, lambda x, y: y < 1.9, 2.2, cs=DJ); box((1.15, 1.9, .06), '#F2CF94', None, (0, .1, .05), bev=.03); [ball(.05, '#FFFFFF', None, (.5*math.cos(i*1.7), .1+.8*math.sin(i*2.3), .15), emit=4) for i in range(7)]; [Ant('shovel', x=x, y=y, turn=-math.degrees(math.atan2(x, 1.2)), pz=-.5, mouth=m_, happy=m_ == 'grin') for x, y, m_ in ((-2.2, 1.1, 'grin'), (-1.5, 1.5, 'flat'), (-.75, 1.7, 'grin'), (.1, 1.75, 'flat'), (.9, 1.7, 'grin'), (1.6, 1.5, 'flat'), (2.3, 1.1, 'grin'))]; E_(x=-1.45, y=-.1, turn=40, mouth='oh', hat=.1, pz=-.9, px=.4, hu=-10, bz=1); B_(x=1.5, y=-.1, turn=-35, px=-.5, pz=-.5); lit('dawn'); cam((0, -5.3, 2.6), (0, 0, .85), 37)
@g
def f10():
    street(True); box((6, .3, 5), '#F1E3CB', None, (-2.0, 1.4, 2.5), bev=.03) if 0 else None; box((3.4, .4, 5), '#E9D2B0', None, (-2.9, 1.2, 2.5), bev=.03); box((3, .4, 5), '#E9D2B0', None, (1.9, 1.2, 2.5), bev=.03); box((2, .4, 1.9), '#E9D2B0', None, (-.4, 1.2, 4.0), bev=.03); box((1.7, .3, 3.0), '#5A3F35', None, (-.4, 1.5, 1.5), bev=0); box((2.3, .9, .12), '#C9CED6', None, (-.4, .7, .05), bev=.03); e = empty(None, (.42, 1.0, 0), (0, 0, -70)); box((1.4, .1, 2.8), '#3C8C6E', e, (.7, 0, 1.45), bev=.03); box((2.6, 1.3, .14), '#CF4A3A', None, (-.4, .8, 3.15), (-10, 0, 0), bev=.04)
    m = huh(sneak(ganshin((-.45, .0, .08), 6, 'sad'))); m.nod(24).arm('l', 20, 30, 20).arm('r', 60, 30, 70); r = random.Random(4); [cyl(.012, .34, '#E6F4FF', None, (r.uniform(-3.5, 3.5), r.uniform(-1.6, .2), r.uniform(.3, 3.6)), (0, 8, 0), seg=5, emit=.6) for _ in range(80)]; lit('rain'); cam((.1, -4.8, 1.5), (.0, 0, 1.25), 38)
@g
def f11(): morning(30, .9, sgn=False); E_(x=-.62, turn=10, hat=.1, mouth='sad', br=-16, px=.5); B_(x=.5, turn=-30, mouth='open', mo=.7, lf=75, lo=18, lb=12, px=-.7, eo=.8); lit('dawn'); two(3.9, 1.45, 0, 0, 1.15, 42)
@g
def f12(): morning(31, 2.2, sgn=False); board('밖으로', '1', .75, 1.1, 2.0, .95, '#7CF29A'); glow((.75, .4, 1.9), 20, (.5, 1, .6)); m = E_(x=-1.55, y=.1, turn=42, hat=.05, happy=True, mouth='open', rf=125, ro=25, lf=20); box((.16, .2, .3), '#CF2127', None, (-.85, .8, 1.75), bev=.04); [Ant('shovel', x=.3+.75*i, y=-.1, turn=-175, lf=150, rf=40) for i in range(3)]; lit('dawn'); cam((-.1, -5.4, 1.6), (-.1, 0, 1.4), 38)
@g
def f13(): morning(32, .9, sgn=False); E_(x=-.95, turn=38, hat=.05, mouth='grin', px=.8, pz=.3, eo=1); B_(x=.8, turn=-6, lf=168, rf=168, lo=12, ro=12, mouth='oh', mo=.7, eo=1.15, bz=1, px=-1.1); lit('dawn'); cam((0, -4.8, 1.4), (0, 0, 1.3), 40)
@g
def f14(): morning(33, .9, sgn=False); E_(x=-.95, turn=38, hat=.05, happy=True, mouth='grin'); B_(x=.8, turn=22, lf=168, rf=150, lo=-8, ro=28, lb=35, rb=45, mouth='open', mo=.8, eo=0, roll=10, px=.9); lit('dawn'); cam((0, -4.8, 1.4), (0, 0, 1.3), 40)
# 7 12일째
def strip(n, L_, seed, mode='day'): jungle(seed, lambda x, y: abs(x-.3-.18*y) < .62 and y < L_, 2.0, y=(-.3, 7), cs=DJ, n=3600); path(1.15, -3, L_, .55, '#E6BE84'); board('밖으로', str(n), -2.3, .1, 2.05, .78, '#7CF29A', turn=12)
@g
def g1(): strip(3, 1.0, 34); m = E_(x=1.9, y=-.5, turn=-30, hat=.12, bow=18, rf=52, mouth='grin'); holdN(m); [Ant('shovel', x=x, y=.3, turn=t, bow=18, rf=50) for x, t in ((-.4, 50), (1.3, -60))]; lit(); cam((.1, -5.8, 2.7), (.1, 0, 1.15), 38)
@g
def g2(): strip(11, 4.5, 35); m = E_(x=1.7, y=-.5, turn=-24, hat=.03, happy=True, mouth='open', rf=150); holdN(m, rot=(150, 0, 0)); [Ant('shovel', x=x, y=y, turn=t, bow=10, rf=50, happy=True) for x, y, t in ((-.55, .6, 50), (1.6, 1.3, -60), (.0, 2.2, 30))]; lit('dusk'); cam((.1, -5.8, 2.7), (.1, 0, 1.15), 38)
@g
def g3(): morning(36, .9, sgn=False); m = N_(x=-.62, turn=34, hat=None, mouth='grin', eo=1, px=.7, pz=.7, hu=6); b = B_(x=.75, turn=-38, mouth='flat', eo=.55, px=-.3, pz=-.6, lf=75, rf=75, lb=18, rb=18, lo=-8, ro=-8); helmet3(None, YEL, (.05, -.72, 1.28), (115, 0, 0), towel=True); lit('dusk'); two(3.8, 1.5, 0, 0, 1.15, 42)
@g
def g4(): jungle(37, lambda x, y: y < 1.3, 2.2, cs=NG); lamp(-2.6, .5); Speaker(x=0, y=1.1, z=3.0, k=.85, siren=1, br=-22, mo=.5, eo=.7, pz=-.7); N_(x=-.95, y=-.2, turn=150, hu=16, hat=0); m = B_(x=1.0, y=-.2, turn=-150, hu=16); holdN(m); [Ant('shovel', x=x, y=.1, turn=180, hu=16) for x in (-2.3, 2.1, 2.8)]; lit('dusk'); cam((0, -5.9, 1.4), (0, 0, 1.75), 37)
@g
def g5(): morning(38, 1.2); ants(8, .8, 4.2, .2, 1.3, 4, turn=75, hu=-12, mouth='sad', eo=.6, run=12); Ant('shovel', x=.55, y=-.7, turn=-30, k=1.75, mouth='open', eo=.8, hu=-6, px=-.6, lf=130, lo=-10); N_(x=-1.3, y=-.1, turn=42, hat=0, mouth='sad', br=-18, px=.7); lit('dusk'); cam((0, -5.1, 1.5), (0, 0, 1.05), 38)
@g
def g6(): morning(39, .9); N_(x=-.7, turn=24, hat=0, mouth='sad', br=-20, bz=.5, eo=1, px=.8, tear=.0); b = B_(x=.95, turn=-38, eo=.75, px=-.5, lf=92, lo=6, lb=5); Radio(x=.08, y=-.62, z=.98, turn=-5, k=.62, ant=-5); lamp(2.1, .3); glow((0, -2, 1.5), 15); lit('dusk'); two(3.9, 1.45, 0, 0, 1.15, 42)
@g
def g7(): nightspot(40) if 0 else jungle(40, lambda x, y: y < .9, 2.5, cs=NG); lamp(1.3, .2, 1.8, 75); N_(x=-.15, turn=8, sit=1, hat=0, eo=0, mouth='oh', mo=.5, hr=14, hu=-8, lf=60, rf=60, lb=50, rb=50, lo=-14, ro=-14); outsign(.12, -.62, False, 4, .95, .05); text("Z", .3, '#CFE4FF', None, (-.95, -.2, 1.95), (90, 12, 0), emit=1); text("z", .24, '#CFE4FF', None, (-1.3, -.2, 2.25), (90, 20, 0), emit=1); lit('night'); cam((0, -5.9, 1.9), (0, 0, 1.15), 38)
@g
def g8(): morning(41, .9, sgn=False); Sneaker(x=2.0, y=1.0, turn=-28, k=1.15); N_(x=-.85, turn=32, hat=0, mouth='open', mo=.6, eo=1.1, bz=1.3, px=.7, pz=.7, hu=10, tear=.9); glow((1.4, -1.2, 2.4), 40, (1, .8, .55)); lit('dawn'); cam((.1, -4.7, 1.4), (.1, 0, 1.25), 38)
@g
def g9(): morning(42, .9, sgn=False); N_(x=-.85, turn=5, hat=1.15, mouth='wave', lf=150, rf=150, lb=60, rb=60, lo=-2, ro=-2, tear=.0, hu=-6); b = B_(x=1.0, turn=-42, mouth='open', mo=.7, eo=.9, px=-.6, bow=16, lf=40, rf=40, lb=30, rb=30); [ball(.05, '#8FD8FF', None, (1.5+.2*i, -.3, 1.9+.15*(i % 2))) for i in range(3)]; lit('dawn'); two(4.1, 1.45, 0, .05, 1.1, 42)
@g
def g10(): morning(43, .9, sgn=False); N_(x=-1.0, turn=30, hat=.15, mouth='grin', px=.8, eo=.9, tear=.5); B_(x=.75, turn=48, eo=0, mouth='wave', rf=112, rb=68, ro=-20, hu=-5, tear=.8); lit('dawn'); two(4.1, 1.45, 0, .0, 1.15, 42)
# 8 소파의 반격
def neon():
    box((40, 30, .1), '#3A2B5C', None, (0, 4, -.05), bev=0); box((40, .1, 16), '#241B45', None, (0, 12, 6), bev=0); highway(8, 9, -6, 11, '#2A2B45'); r = random.Random(3)
    for cx, cz, c in ((-4.6, 6.4, '#FF6FA8'), (4.4, 7, '#7CE0FF'), (-1.2, 7.8, '#FFE27A')):
        for i in range(16): a = 6.283*i/16; [ball(.07, c, None, (cx+d*math.cos(a), 10, cz+d*math.sin(a)), emit=5) for d in (.6, 1.05, 1.5)]
@g
def h1():
    neon(); SofaC(y=5.2, k=2.0, eo=.7, larm=14, rarm=14); box((7.4, .1, .95), '#CF2127', None, (0, 4.9, 4.55), bev=.03); text("단골손님 감사 대축제", .55, '#FFE27A', None, (0, 4.8, 4.55), emit=1.6)
    for i in range(18): ball(.1, ('#FF6FA8', '#7CE0FF', '#FFE27A')[i % 3], None, (-3.6+.424*i, 4.75, 5.15), emit=4)
    glow((0, 2.5, 3), 220, (1, .5, .8)); lit('night'); cam((0, -5.6, 2.6), (0, 2, 2.3), 34)
@g
def h2(): neon(); SofaC(x=2.6, y=8, k=1.5, eo=.7); N_(x=-.9, y=-.4, turn=28, hat=0, mouth='open', br=10, px=.6, rf=65, ro=40); B_(x=.85, y=-.4, turn=-25, px=-.5, mouth='flat', eo=.55); glow((1.5, -2.4, 2), 40, (1, .55, .85)); glow((-2, -2, 2), 30, (.6, .8, 1)); lit('night'); two(5, 1.5, 0, 0, 1.25, 40)
@g
def h2b(): neon(); SofaC(x=2.6, y=8, k=1.5, eo=.7); N_(x=-.8, y=-.4, turn=40, ht=25, hat=0, mouth='flat', eo=.8, px=.6, br=-12); B_(x=.85, y=-.4, turn=-32, px=-.8, mouth='flat', eo=.85, bz=.4); glow((1.5, -2.4, 2), 40, (1, .55, .85)); glow((-2, -2, 2), 30, (.6, .8, 1)); lit('night'); two(4.2, 1.45, 0, 0, 1.2, 42)
@g
def h3():
    box((40, 30, .1), '#6B4A8C', None, (0, 4, -.05), bev=0); box((40, .1, 16), '#3A2B5C', None, (0, 7, 6), bev=0); SofaC(y=.4, k=1.35, eo=.45, mouth='talk', rarm=32, larm=6, px=-.3); r = random.Random(2)
    for i in range(26): o = ball(r.uniform(.3, .6), '#C9B2EC', None, (r.uniform(-4, 4), r.choice((-1.1, 1.6, 2)), r.uniform(-.25, .12)), rough=1); o.scale = (1.5, 1, .55)
    [ball(.06, '#FFB3D9', None, (r.uniform(-3, 3), .5, r.uniform(1, 3.4)), emit=3) for _ in range(16)]; glow((0, -2.2, 2.2), 70, (1, .7, .85)); lit('dusk'); cam((.1, -5.1, 1.5), (.1, 0, 1.2), 40)
@g
def h4(): mind(8, '#A83E58', '#C95970', '#D67184'); Speaker(z=1.95, k=1.25, siren=1, mo=.5, br=-24, eo=.55, pz=-.6, roll=-5); lit('red'); cam((0, -5.2, 1.3), (0, 0, 1.75), 40)
@g
def h5(): mind(9, '#C9586E', '#E27A8D', '#EE97A6'); ants(13, .9, 4.4, -.2, 2.2, 5, turn=-62, run=25, mouth='open', eo=1); N_(x=-.55, turn=42, hat=1, mouth='open', mo=1.3, lf=10, rf=10, lo=92, ro=92, lb=0, rb=0, bow=-4); sign("소파", .34, 1.2, .5, '#1F8A4C', '#FFFFFF', None, (-2.3, .9, 1.9)); cyl(.05, 1.9, '#8A95A8', None, (-2.3, .97, .95)); lit('red'); cam((.4, -5.3, 1.5), (.4, 0, 1.1), 38)
@g
def h6(): mind(10, '#C9586E', '#E27A8D', '#EE97A6'); m = N_(x=-.85, turn=40, hat=.05, mouth='open', br=18, mo=1.2, px=.7, rf=90, ro=10, rb=8, lf=20, bow=6); b = B_(x=.95, turn=-38, mouth='flat', eo=.9, px=-.6, br=8, bow=-5); holdN(b); lit('red'); two(4.2, 1.45, 0, .05, 1.15, 42)
@g
def h6b(): mind(10, '#C9586E', '#E27A8D', '#EE97A6'); m = N_(x=-.95, turn=45, hat=.6, mouth='flat', lo=85, ro=85); b = B_(x=.8, turn=-34, mouth='open', mo=1, eo=.9, px=-.6, br=18, lf=70, lo=15, lb=40); holdN(b); lit('red'); two(4.2, 1.45, 0, .05, 1.15, 42)
@g
def h7(): mind(11, hills=False); N_(x=-.55, y=-.1, hat=0, turn=6, hu=42, pz=1.2, mouth='oh', eo=1.1, bz=.8); b = B_(x=.65, y=-.1, turn=-6, hu=42, pz=1.2, mouth='flat', eo=1.05, bz=.6); ants(14, -3.2, 3.2, .8, 2.6, 7, hu=42, pz=1.2, mouth='flat'); [Ant('shovel', x=x, y=-.3, hu=42, pz=1.2, mouth='flat') for x in (-1.7, 1.8)]; lit('red'); cam((0, -3.9, 4.4), (0, .25, .95), 36)
@g
def h8(): burst('#FFB84A', '#FFD27A', z=1.95); Speaker(z=1.95, k=1.35, siren=0, mo=1.1, br=-8, eo=1.1, c='#3E6FB0'); [ball(.07, '#FFFFFF', None, (k*(1.5+.25*i), 0, 2.4+.3*i), emit=3) for k in (-1, 1) for i in range(3)]; lit(); cam((0, -5.0, 1.5), (0, 0, 1.8), 40)
@g
def h9(): mind(12); N_(x=-1.25, y=.3, turn=30, hat=0, mouth='oh', eo=1.1, bz=1, px=.6); B_(x=.3, turn=-6, mouth='oh', eo=1.25, bz=1.6, lf=12, rf=12, lo=24, ro=24); shovel3(None, (.7, -1.05, .12), (90, 0, 60), 1); rays('#FFE27A', 7, .2, .36, (.95, -1.2, .4)); [Ant('shovel', x=1.5+.7*i, y=.5, mouth='open', eo=1.1, pz=.8, hu=10) for i in range(3)]; lit('dawn'); cam((.2, -4.7, 1.5), (.2, 0, 1.1), 40)
@g
def h10(): burst('#FF7A5A', '#FF9A6A', z=1.3); m = B_(turn=6, mouth='open', mo=1.5, eo=1.15, bz=1, br=10, lf=165, rf=60, ro=75, z=.15, tear=.6); holdN(m, 'l', rot=(150, 0, 0)); lit(); two(3.9, 1.2, 0, 0, 1.3, 40)
@g
def h11(): jungle(44, lambda x, y: y < 2.9, 2.2, cs=DJ, y=(2.5, 6)); stampede(-1, seed=6, avoid=((-.9, -.5, 1.0), (.4, -.5, .9)), happy=True); b = B_(x=-1.3, y=-.7, turn=-55, mouth='open', happy=True, mo=1.3, lf=150, rf=-35, ro=12, bow=10, z=.1); N_(x=.25, y=-.75, turn=-55, mouth='open', happy=True, hat=.0, htw=-20, mo=1.3, lf=60, rf=-50, bow=12, z=.2); confetti(40, 9); speed(8, 4); lit('dawn'); cam((-.4, -6, 1.9), (-.4, 0, 1.1), 37)
@g
def h12(): neon(); SofaC(y=1, k=1.35, eo=1.1, mouth='sad', rarm=30, px=.6, pz=.2); [ball(.1, c, None, (x, -.4, .1)) for x, c in ((-2.6, '#FF6FA8'), (2.4, '#FFE27A'))]; hathat(None, (-2.0, .1, 0), 1.1); glow((0, -2.2, 2.4), 60, (.75, .7, 1)); lit('night'); cam((0, -5.3, 1.6), (0, 0, 1.3), 38)
# 9 66일째
def party(seed=45, flag=True):
    strip_ = lambda x, y: abs(x) < 1.35; jungle(seed, strip_, 1.9, y=(.9, 6), cs=DJ); path(2.2, -3, 8, 0, '#E6BE84')
    if flag: [cyl(.05, 3.2, '#8A5A34', None, (k*2.5, .7, 1.6), seg=12) for k in (-1, 1)]; box((5, .05, .75), '#FFF8E6', None, (0, .68, 2.85), bev=.02); text("축  개통", .48, '#CF2127', None, (0, .64, 2.85)); [box((.34, .04, .34), ('#FF5FA2', '#3FA0F2', '#FFC21A', '#58B86B')[i % 4], None, (-2.3+.46*i, .6, 2.32), (0, 45, 0), bev=.01) for i in range(11)]
def conehead(m): part(kids(m.helm), False); return hathat(m.head, (0, 0, .58), 1.25)
@g
def i1():
    party(); m = N_(x=-.1, y=-.1, turn=4, mouth='open', happy=True, mo=1.2, rf=70, rb=35, ro=-4, lf=150); conehead(m).location.x = .08; s_ = empty(m.hand(), (0, -.1, -.15), (70, 0, 0)); [box((.06, .03, .5), '#DDE3EA', s_, (k*.06, 0, .25), (0, k*12, 0), bev=.01) for k in (-1, 1)]; box((4.6, .04, .16), '#CF2127', None, (0, -.75, .55), bev=.02); [cyl(.05, .7, YEL, None, (k*2.3, -.72, .35), seg=14) for k in (-1, 1)]
    b = B_(x=1.55, y=.1, turn=-18, eo=.55); conehead(b); [Ant('cone', x=x, y=.1, happy=True, mouth='open', lf=150, rf=150) for x in (-1.3, -2.0, 2.6)]; confetti(26, 5); lit(); cam((.1, -5.6, 1.6), (.1, 0, 1.4), 38)
@g
def i2(): party(46, False); Sneaker(y=1.1, z=.75, turn=-12, k=1.35, tilt=16); box((4.6, .04, .16), '#CF2127', None, (0, -1.5, .6), bev=.02); [cyl(.05, .75, YEL, None, (k*2.3, -1.48, .37), seg=14) for k in (-1, 1)]; text("?", .7, '#FFD21A', None, (-1.5, -.2, 2.3), emit=1); m = N_(x=-2.0, y=-.5, turn=130, hu=15); conehead(m); lit(); cam((0, -6.0, 1.5), (0, 0, 1.55), 37)
@g
def i3(): burst('#7B8CCB', '#8FA0DB', z=1.95); Speaker(z=1.95, k=1.3, mo=.4, br=-20, px=1, pz=.3, eo=.9, roll=8); text("나갈까", .34, '#FFFFFF', None, (-2.0, -.1, 2.5), (90, -8, 0), emit=.6); text("말까", .34, '#FFE27A', None, (2.0, -.1, 1.6), (90, 8, 0), emit=.6); lit(); cam((0, -5.3, 1.5), (0, 0, 1.8), 39)
@g
def i4(): party(47); m = N_(x=-.5, turn=10, mouth='wave', eo=1.1, br=-18, px=.4, pz=.9, rf=70, rb=35, ro=-4); conehead(m); s_ = empty(m.hand(), (0, -.1, -.15), (70, 0, 0)); [box((.06, .03, .5), '#DDE3EA', s_, (k*.06, 0, .25), (0, k*12, 0), bev=.01) for k in (-1, 1)]; [Ant('cone', x=x, y=.2, mouth='flat', pz=.8, lf=150, rf=150, k=1.1) for x in (-1.9, .9, 1.6)]; lit(); two(4.2, 1.5, 0, .1, 1.25, 40)
@g
def i5(): party(48, False); Radio(x=.5, y=-.5, turn=-10, k=1.5, cone=True, ant=12); N_(x=-1.2, y=.1, turn=40, mouth='flat', px=.7) if 0 else None; m = N_(x=-1.15, y=.1, turn=42, mouth='sad', br=-14, px=.7); conehead(m); lit(); cam((-.1, -4.4, 1.4), (-.1, 0, 1.1), 40)
@g
def i6():
    party(49); b = B_(x=.1, turn=-6, mouth='open', mo=.6, eo=.6, lf=35, rf=35, lo=14, ro=14, bow=4); conehead(b); o = ball(.62, '#3E9E8C', None, (.1, -1.0, .5)); o.scale = (1.15, .8, .8); [cyl(.13, .42, '#3E9E8C', None, (.1+k*.18, -1.0, 1.1), (0, k*42, 0), r2=.02, seg=16) for k in (-1, 1)]; [ball(.07, '#FFFFFF', None, (.1+.5*math.cos(i*1.05), -1.44+.12*abs(math.cos(i*1.05)), .5+.3*math.sin(i*1.05))) for i in range(6)]
    m = N_(x=-1.5, y=.1, turn=38, mouth='oh', px=.8, pz=-.4); conehead(m); [Ant('cone', x=x, y=.2, mouth='open', px=-.6, turn=-25, k=1.1) for x in (1.5, 2.2)]; lit(); two(4.9, 1.5, 0, .1, 1.1, 40)
@g
def i7():
    party(50, False); board('밖으로', '65', -2.5, 1.0, 2.35, .85, '#7CF29A', turn=10); Sneaker(x=1.0, y=3.2, z=.1, turn=160, k=1.4, tilt=0); box((4.2, 1.2, .04), '#FFFFFF', None, (.1, -.9, .09), bev=.01); [box((.3, 1.2, .045), '#FF9DB5', None, (-1.7+.6*i, -.9, .093), bev=0) for i in range(7)]; [lunch(None, (x, -1.0, .24), c, .8) for x, c in ((-1.1, '#CF2127'), (-.1, '#2E8BE0'), (.9, '#58B86B'))]
    m = N_(x=-.75, y=.0, turn=14, sit=1, happy=True, mouth='grin', lf=50, rf=50, lb=60, rb=60); conehead(m); b = B_(x=.75, y=.0, turn=-14, sit=1, eo=.5, px=-.7, lf=50, rf=50, lb=60, rb=60); conehead(b); [Ant('cone', x=x, y=-.1, happy=True, mouth=q, turn=-15*x/abs(x)) for x, q in ((1.8, 'open'), (2.4, 'grin'), (-1.75, 'open'))]; lit(); cam((0, -6.0, 2.3), (0, 0, 1.2), 38)
@g
def i8(): party(51, False); m = N_(x=-.75, turn=20, mouth='open', happy=False, px=.2, lf=45, rf=45, lb=65, rb=65, eo=1); conehead(m); b = B_(x=.75, turn=-32, eo=.8, px=-.7, mouth='grin', br=-14, tear=.0); conehead(b); lit('dusk'); two(3.9, 1.5, 0, 0, 1.2, 42)
@g
def i9(): party(52, False); board('밖으로', '65', .2, 1.3, 2.35, .9, '#7CF29A'); Ant('cone', x=-.9, y=-1.2, turn=18, mouth='open', k=1.9, px=.5, pz=.8, rf=110, ro=15); m = N_(x=1.4, y=-.3, turn=-30, mouth='flat', px=-.5); conehead(m); lit(); cam((.1, -5.2, 1.6), (.1, 0, 1.4), 38)
# 10 하이패스
def smallroad(tg=True): mind(13); highway(2, 1.9, -6, 9, lamps=False); grassm(-7, -1.7, 1, 5.5, 900, .7, 4, cs=DJ); grassm(1.7, 7, 1, 5.5, 900, .7, 5, cs=DJ); r = random.Random(3); [ball(.09, r.choice(['#FFFFFF', '#FFE27A', '#FF9DB5']), None, (k*r.uniform(1.7, 5), r.uniform(.6, 3.5), .5)) for k in (-1, 1) for _ in range(14)]
@g
def j1(): mind(14); path(1.9, -6, 9, 0, '#EFCF98'); grassm(-7, -1.2, .4, 5.5, 1300, .8, 4, cs=DJ, flat=.5); grassm(1.2, 7, .4, 5.5, 1300, .8, 5, cs=DJ, flat=.5); [Ant('shovel', x=x, y=y, turn=t, rf=50, bow=14, mouth='flat') for x, y, t in ((-1.3, .3, 50), (1.4, .6, -50), (-1.2, 1.6, 40))]; m = N_(x=-1.9, y=-.6, turn=40, rf=45, bow=10, mouth='grin'); holdN(m); b = B_(x=1.9, y=-.6, turn=-35, eo=.6, rf=45); holdN(b); lit(); cam((0, -5.9, 2.5), (0, 0, 1.0), 38)
@g
def j2():
    street(); m = huh(sneak(ganshin((.1, -.1, .08), -32, 'open'))); m.bow(4).arm('l', 35, 40, 30).arm('r', 40, 45, 20); m.nod(0, 22); [box((.9+.25*(i % 2), .03, .05), '#FFFFFF', None, (1.7+.2*(i % 3), .2, .5+.42*i), bev=.01, emit=.6) for i in range(4)]; tree(-2.9, 2.8, 1.5); tree(2.6, 3.2, 1.3); lit('out'); cam((-.15, -4.6, 1.5), (-.15, 0, 1.15), 40)
@g
def j3(): smallroad(); toll(0, 1.9, 1, 1.9, z=2.5); m = N_(x=-1.75, y=-.6, turn=16, hat=.3, htw=140, mouth='oh', lo=65, ro=65); b = B_(x=1.75, y=-.6, turn=-16, rf=130, ro=-12, rb=50, eo=1); speed(18, 8, -2.5, 2.5, .3, 2.3, 0, l=1.8); lit(); cam((0, -6.1, 1.9), (0, 0, 1.4), 37)
@g
def j4(): smallroad(); N_(x=-.85, y=-.4, turn=26, hat=.2, htw=170, mouth='open', mo=.7, eo=1.15, bz=1.4, px=.7); B_(x=.85, y=-.4, turn=-24, mouth='open', mo=.5, eo=1, bz=.5, px=.3, pz=.4); lit(); two(4.5, 1.45, 0, 0, 1.2, 42)
@g
def j5(): smallroad(); m = N_(x=-.85, y=-.4, turn=30, mouth='oh', eo=1.1, px=.8, bz=1, hat=0); b = B_(x=.8, y=-.4, turn=-30, hat=None, mouth='grin', eo=.7, px=-.4, lf=72, rf=72, lb=22, rb=22, lo=-6, ro=-6, br=-12); helmet3(None, '#FFFFFF', (.27, -1.2, 1.2), (118, 0, -14), towel=True); glow((.1, -2.4, 1.8), 14); lit('dawn'); cam((0, -4.9, 1.6), (0, 0, 1.2), 42)
@g
def j6(): smallroad(); N_(turn=10, hat='white', mouth='grin', eo=1.1, br=-10, bz=.8, tear=.8, px=.3, pz=.3); glow((-.5, -2.3, 2), 20); lit('dawn'); two(3.2, 1.45, 0, 0, 1.2, 42)
@g
def j6b(): smallroad(); m = N_(x=-.8, y=-.4, turn=26, hat='white', happy=True, mouth='open', lf=150, rf=30); b = B_(x=.85, y=-.4, turn=-24, hat=None, mouth='open', mo=.5, eo=.55, px=-.5, rf=60, rb=30); shovel3(None, (0, -1.0, 1.0), (0, 72, 0), 1.1) if 0 else holdN(b, rot=(20, 0, 0)); lit('dawn'); two(4.4, 1.45, 0, 0, 1.15, 42)
@g
def j7(): mind(8); Speaker(z=1.95, k=1.3, siren=1, mo=1, br=-6, c='#3E6FB0', eo=1.05, happy=False); N_(x=-2.3, y=-.9, turn=150, hat='white', hu=18); lit('dawn'); cam((0, -5.4, 1.4), (0, 0, 1.75), 39)
@g
def j8(): smallroad(); ants(12, -1.2, 1.4, .6, 5, 5, turn=lambda r, x, y: 180+r.uniform(-25, 25), run=lambda r, x, y: r.choice((-35, 35)), happy=True); N_(x=-.75, y=-.9, turn=150, hat='white', ht=-60, happy=True, mouth='open', rf=150, bow=8); B_(x=.85, y=-.9, turn=-155, ht=50, hat=None, mouth='grin', eo=.5, px=-.4, bow=8); Ant('shovel', x=2.1, y=-.7, turn=-120, happy=True, mouth='open', run=35, k=1.2); lit('dawn'); cam((0, -6.1, 2.2), (0, 0, 1.15), 37)
@g
def j9():
    street(); box((3.4, 14, .03), '#E9D9BE', None, (0, 2, .01), bev=0); m = sneak(ganshin((.1, .3, 0), 180, 'flat')); m.arm('l', 32, 8, 20).arm('r', -28, 8, 10); cyl(.17, .04, '#FFB3C6', m.head, (0, .34, .76), (90, 0, 0), emit=3); tree(-2.7, 2.6, 1.5); tree(2.8, 2.9, 1.4); [text("♪", .01, '#FFFFFF') for _ in range(0)]; [box((.06, .05, .2), '#FFC21A', None, (.1+k*(.55+.12*i), .2, 2.35+.1*i), (0, k*40, 0), bev=.02, emit=.6) for k in (-1, 1) for i in range(2)]; ball(.55, '#FFF0B0', None, (2.0, 8.5, 4.2), emit=1.6); lit('out'); cam((.1, -5.0, 1.9), (.1, 0, 1.35), 38)
@g
def j10(): roomset('open', 62, -1.3); SofaC(x=1.3, y=.9, turn=-52, k=1.05, eo=.8, mouth='sad', px=-.8, pz=.1); glow((-1.0, .6, 1.9), 45, (.85, .95, 1)); lit('dusk'); cam((.1, -4.9, 1.6), (.1, 0, 1.2), 38)
@g
def j11(): roomset('shut', 0, -1.3); SofaC(x=1.3, y=.9, turn=-52, k=1.05, eo=.35, mouth='smile', px=-.8); rays('#FFFFFF', 6, .12, .26, (-.72, 1.9, 1.25)); lit('dusk'); cam((.1, -4.9, 1.6), (.1, 0, 1.2), 38)

if __name__ == '__main__':
    o = dict(a.split('=') for a in sys.argv[2:]); ks = o['only'].split(',') if 'only' in o else list(G); a, b = map(int, o.get('part', '0/1').split('/')); os.makedirs(sys.argv[1], exist_ok=True)
    for k in ks[a::b]:
        f = os.path.abspath(f'{sys.argv[1]}/{k}.png')
        if os.path.exists(f) and 'only' not in o: continue
        reset(); setup(int(o.get('w', 960)), int(o.get('h', 540)), int(o.get('spp', 6)))
        try: G[k]()
        except Exception as e: import traceback; print('ERR', k, traceback.format_exc()[-600:], flush=True); continue
        bpy.context.scene.render.filepath = f; bpy.ops.render.render(write_still=True)
