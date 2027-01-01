"""2편 '제일 위에 사시는 분, 택배요' 캐릭터·세트·스토리보드 그림.
실행: python v2_ep2.py <png폴더> [only=키,키] [w= h= spp=] [part=0/3]
캐릭터는 모두 .pose(**숫자) 로 움직인다. 안 준 값은 지금 값 유지, 기본값은 각 클래스의 BASE.
움직이는 영상: Act(캐릭터, [(시각, {값}), …], talk=[(시작, 끝)]) 를 anim.render 의 an 목록에 넣으면 된다.
얼굴 값: eo 눈 뜬 정도(0 감음) ex ey 시선(-1~1) es 웃는 눈(.5 넘으면) wk 오른눈 윙크 br 눈썹(+화남 -슬픔) bz 눈썹 높이 mo 입 벌림 ms 입꼬리(+웃음) mw 입 너비
카메라는 shift_y 로 화면 아래 20%(자막 자리)를 비운다."""
from anim import *
K = '#15171B'; BOXC = '#C98F4E'
SHOTS = {}
TAG = {}      # 장면 안 물건 이름표. 움직임 코드(v2_move2.py)가 찾아 쓴다
def tag(n, o): TAG[n] = o; return o
def im(f): SHOTS[f.__name__] = f; return f
def cam(x, y, z, tx=0, ty=0, tz=1.1, lens=38, roll=0):
    c = camera((x, y, z), (tx, ty, tz), lens); c.data.shift_y = -.05
    if roll: c.rotation_euler.rotate_axis('Z', R(roll))
    return c
def tube(pts, r, c, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), **k):
    cu = bpy.data.curves.new('tb', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts)-1); cu.materials.append(mat(c, **k)); o = link(bpy.data.objects.new('tb', cu), parent, loc, rot); retube(o, pts); return o
def retube(o, pts):
    for q, p in zip(o.data.splines[0].points, pts): q.co = (*p, 1)
    o.data.update_tag()
def disc(r, d, c, parent, loc, **k): return cyl(r, d, c, parent, loc, (90, 0, 0), **k)
def vis(o, on):
    o.hide_render = not on
    for c in o.children: vis(c, on)
def paper(t, size, w, h, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), c='#222222', bg='#FFFDF3'):
    e = empty(parent, loc, rot); box((w, .012, h), bg, e, bev=0); text(t, size, c, e, (0, -.012, 0)) if t else None; return e

# ---------- 얼굴과 캐릭터 ----------
class Face:
    BASE = dict(eo=1, ex=0, ey=0, es=0, wk=0, br=0, bz=0, mo=0, ms=0, mw=1)
    def __init__(s, p, y, dx, z, r, mz, mw, kind='white', c=K, brow=None, pup=.55, cx=0):
        s.r, s.dx, s.z, s.y, s.mz, s.w, s.kind = r, dx, z, y, mz, mw, kind; s.cx = cx; g = kind == 'glow'; em = dict(emit=2.5) if g else {}
        s.eyes, s.arcs, s.brows = [], [], []
        for x in (-1, 1):
            e = empty(p, (cx+x*dx, y, z))
            if g: a = box((r*1.35, .03, r*2), c, e, bev=r*.4, **em); q = None
            else: a = disc(r, .03, '#FFFFFF', e, (0, 0, 0)); q = empty(e, (0, -.02, 0)); disc(r*pup, .02, K, q, (0, 0, 0)); disc(r*.17, .02, '#FFFFFF', q, (r*.18, -.008, r*.2))
            s.eyes.append((e, a, q)); s.arcs.append(tube([(0, 0, 0)]*9, r*.2, c if g else K, p, (cx+x*dx, y-.02, z), **em))
            if brow: s.brows.append((x, box((r*1.9, .04, r*.42), brow, p, (cx+x*dx, y-.035, z+r*1.55), bev=.01)))
        s.line = tube([(0, 0, 0)]*9, max(.011, mw*.07), c if g else K, p, (cx, y-.015, mz), **em)
        s.hole = empty(p, (cx, y-.01, mz)); disc(mw*.5, .025, c if g else '#6E1F22', s.hole, (0, 0, 0), **em)
        if not g: disc(mw*.27, .02, '#F08A8A', s.hole, (0, -.01, -mw*.18))
    def pose(s, p):
        r = s.r
        for i, (e, a, q) in enumerate(s.eyes):
            hap = p['es'] > .5 or (i and p['wk'] > .5); eo = max(0, p['eo']); shut = eo < .12; vis(e, not hap and not shut); vis(s.arcs[i], hap or shut)
            e.scale = (1, 1, max(.05, eo)); g = s.kind == 'glow'
            if g: e.location = (s.cx+s.dx*(2*i-1)+p['ex']*r*.7, s.y, s.z+p['ey']*r*.6)
            else: q.location = (p['ex']*r*.42, -.02, p['ey']*r*.42); q.scale = (1, 1, min(1.5, 1/max(.35, eo)))
            retube(s.arcs[i], [(r*1.05*(k/4-1), 0, (r*.9*(.5-(k/4-1)**2) if hap else 0)) for k in range(9)])
        for x, b in s.brows: b.rotation_euler.y = R(-x*p['br']); b.location.z = s.z+r*1.55+p['bz']*r
        op = p['mo'] > .08; vis(s.hole, op); vis(s.line, not op); s.hole.scale = (p['mw'], 1, max(.1, p['mo'])); w = s.w*p['mw']
        retube(s.line, [(w*.5*(k/4-1), 0, p['ms']*w*.32*((k/4-1)**2-.5)) for k in range(9)])
class Char:
    """공통: root 위치와 얼굴. 하위 클래스는 apply(p) 에서 몸을 움직인다."""
    ROOT = dict(x=0, y=0, z=0, turn=0, tilt=0, roll=0, sq=1, s=1, sy=1); BASE = {}
    def start(s, face, pos): s.face = face; s.p = {**s.ROOT, **(Face.BASE if face else {}), **s.BASE}; s.pose(**pos)
    def pose(s, /, **k):
        s.p.update(k); p = s.p; q = math.sqrt(p['sq']); s.root.location = (p['x'], p['y'], p['z']); s.root.rotation_euler = (R(-p['tilt']), R(p['roll']), R(p['turn'])); s.root.scale = (p['s']/q, p['s']/q*p['sy'], p['s']*p['sq'])
        if s.face: s.face.pose(p)
        s.apply(p); return s
    def apply(s, p): pass
class Act:
    """anim.py 키프레임으로 캐릭터를 움직인다. talk 동안 입과 몸이 까딱인다."""
    def __init__(s, ch, keys, talk=()): s.ch, s.talk, s.r = ch, talk, track(keys, ch.p)
    def __call__(s, t):
        p = sample(s.r, t)
        if any(a <= t < b for a, b in s.talk): p['mo'] = max(0, .25+.45*math.sin(t*23)+.25*math.sin(t*37)); p['sq'] *= 1+.02*math.sin(t*12)
        s.ch.pose(**p)
class Courier(Char):
    """택배 모자 쓴 AI님. hu ht hr 머리, lf lo rf ro 팔(앞/옆), dust 얼굴 먼지(1 전체, 2 가운데만 닦임), cap 모자, box 상자 들기, wear 쓴 안경."""
    BASE = dict(hu=0, ht=0, hr=0, lf=0, lo=8, rf=0, ro=8, dust=0, cap=1, box=0)
    def __init__(s, /, wear=None, dent=0, **pos):
        b = s.b = Bot(); s.root = b.root; h = s.head = b.head
        for o in list(h.children):
            if o.location.y < -.3: bpy.data.objects.remove(o)
        s.cap = cap(h, (0, 0, .6)); s.parcel = Parcel(dent=dent); s.parcel.root.parent = s.root; s.parcel.pose(y=-.56, z=.34, s=.78)
        s.d1 = empty(h); s.d2 = empty(h); D = '#6A5D4E'; r = random.Random(5)
        box((.68, .02, .42), D, s.d1, (0, -.297, .32), bev=.01)
        for x in (-.24, .24): box((.2, .02, .42), D, s.d2, (x, -.297, .32), bev=.01)
        for d in (s.d1, s.d2):
            for _ in range(16): x = r.uniform(-.4, .4); z = r.choice([.08, .12, .55, .6]) if d is s.d1 or abs(x) < .2 else r.uniform(.1, .6); ball(r.uniform(.03, .07), D, d, (x, -.28, z))
        s.hands = {k: empty(a, (0, -.02, -.36)) for k, (a, _) in b.arms.items()}
        if wear: specs(wear, h, (0, -.37, .36), .62)
        s.start(Face(h, -.312, .16, .36, .075, .19, .17, 'glow', '#8FE3FF', brow='#8FE3FF'), pos)
    def apply(s, p):
        s.head.rotation_euler = (R(-p['hu']), R(p['hr']), R(p['ht'])); s.b.arm('l', p['lf'], p['lo']); s.b.arm('r', p['rf'], p['ro'])
        vis(s.d1, p['dust'] == 1); vis(s.d2, p['dust'] == 2); vis(s.cap, p['cap'] > .5); s.parcel.show(p['box'] > .5)
        for _, b in s.face.brows: vis(b, abs(p['br']) > 2)
def cap(par, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = empty(par, loc, rot); B = '#1F5FD0'; box((.88, .62, .2), B, e, (0, .01, .07), bev=.09); box((.7, .36, .05), '#174AA6', e, (0, -.42, .02), bev=.02); box((.3, .04, .15), '#F2C230', e, (0, -.3, .1), bev=.02); text("택배", .1, '#222222', e, (0, -.325, .1)); return e
class Parcel(Char):
    """택배 상자. dent 1 이면 오른쪽 위 모서리가 찌그러짐. open 이면 뚜껑이 열림."""
    W, D, H = 1.0, .7, .72
    def __init__(s, /, dent=0, open=0, label=True, **pos):
        s.root = e = empty(); W, D, H = s.W/2, s.D/2, s.H
        if open:
            for sz, l in (((s.W, .04, H), (0, -D, H/2)), ((s.W, .04, H), (0, D, H/2)), ((.04, s.D-.05, H), (-W+.02, 0, H/2)), ((.04, s.D-.05, H), (W-.02, 0, H/2)), ((s.W-.05, s.D-.05, .04), (0, 0, .03))): box(sz, BOXC, e, l, bev=.008)
            for x in (-1, 1): box((.42, s.D, .03), '#D9A566', e, (x*(W+.17), 0, H-.1), (0, x*35, 0), bev=.008)
            if dent: box((.3, .06, .1), '#D9A566', e, (W-.14, -D-.02, H-.05), (28, 18, 0), bev=.02)
        else:
            o = box((s.W, s.D, H), BOXC, e, (0, 0, H/2), bev=.025)
            if dent:
                for v in o.data.vertices:
                    if v.co.x > 0 and v.co.z > 0 and v.co.y < 0: v.co += Vector((-.3, .2, -.2))
                tube([(W-.34, -D+.0, H-.03), (W-.26, -D-.005, H-.16), (W-.15, -D-.005, H-.12), (W-.1, -D-.01, H-.3)], .012, '#7A5228', e); tube([(W-.2, -D-.01, H-.26), (W-.06, -D-.01, H-.42)], .01, '#7A5228', e)
            box((.13, s.D+.012, H+.012), '#E9CF9A', e, (-.18, 0, H/2), bev=.005)
        if label:
            p = empty(e, (-.02, -D-.025, H*.42)); box((.66, .02, .34), '#FFFFFF', p, bev=.01); text("받는 분", .07, '#CF2127', p, (-.19, -.015, .1)); text("제일 위에 사시는 분", .08, '#222222', p, (0, -.015, -.02)); box((.5, .01, .018), '#B9B2A0', p, (0, -.012, -.11), bev=0)
        s.start(None, pos)
    def show(s, on): vis(s.root, on)
class Copier(Char):
    """복사기. 똑같은 빨간 베레모. paper 나온 종이 길이(0~1), red 용지 없음 등."""
    BASE = dict(paper=0, lid=0, red=0)
    def __init__(s, /, t='짜장', **pos):
        s.root = e = empty(); box((1.05, .8, .95), '#C9D0DA', e, (0, 0, .5), bev=.06); box((1.12, .86, .5), '#F4F6FA', e, (0, 0, 1.2), bev=.08); s.lid = empty(e, (0, .4, 1.46)); box((1.06, .8, .09), '#5A6478', s.lid, (0, -.4, .05), bev=.03)
        box((.8, .04, .2), '#9AA4B4', e, (0, -.4, .3), bev=.02); box((.2, .05, .03), '#5A6478', e, (0, -.43, .3), bev=.01); box((.84, .05, .09), '#2A2E38', e, (0, -.4, .72), bev=.02)
        s.beret = empty(s.lid, (-.18, -.42, .12), (0, -10, 0)); cyl(.3, .1, '#CF2127', s.beret, (0, 0, .03), r2=.24); cyl(.24, .06, '#CF2127', s.beret, (0, 0, .1), r2=.1); cyl(.025, .1, '#9A161C', s.beret, (0, 0, .17))
        s.sheet = empty(e, (0, -.42, .7), (-12, 0, 0)); s.sh = empty(s.sheet); box((.62, .012, .62), '#FFFDF3', s.sh, (0, 0, -.31), bev=0); text(t, .25, '#222222', s.sh, (0, -.014, -.36))
        s.on = ball(.05, '#4FD06A', e, (.44, -.43, 1.37), emit=2); s.off = ball(.06, '#FF3B30', e, (.44, -.43, 1.37), emit=4)
        s.start(Face(e, -.445, .2, 1.26, .125, 1.04, .22, brow='#2A2E38'), pos)
    def apply(s, p): s.lid.rotation_euler.x = R(-p['lid']); vis(s.sheet, p['paper'] > .02); s.sh.scale.z = max(.01, p['paper']); vis(s.on, p['red'] < .5); vis(s.off, p['red'] > .5)
class BabyPrinter(Char):
    """아기 프린터. paper 길이, lf rf 팔 앞으로, sweat 땀."""
    BASE = dict(paper=0, lf=0, rf=0, lo=12, ro=12, sweat=0)
    def __init__(s, /, t='짜장', size=.2, w=.52, h=.5, c='#222222', **pos):
        s.root = e = empty(); M_ = '#7FE0C2'; box((.8, .6, .58), M_, e, (0, 0, .36), bev=.14); box((.62, .2, .28), '#58C4A4', e, (0, .22, .7), (-14, 0, 0), bev=.06); box((.56, .05, .06), '#2A2E38', e, (0, -.29, .17), bev=.02)
        for x in (-1, 1): box((.2, .26, .1), '#58C4A4', e, (x*.2, -.02, .05), bev=.04); disc(.05, .02, '#FF9DAE', e, (x*.3, -.305, .33))
        s.arms = []
        for x in (-1, 1): a = empty(e, (x*.43, 0, .44)); box((.12, .14, .28), M_, a, (0, 0, -.1), bev=.05); s.arms.append((x, a))
        s.sheet = paper('', .1, w, h, e, (0, -.33, .17), (-16, 0, 0)); [setattr(o.location, 'z', -h/2) for o in s.sheet.children]; text(t, size, c, s.sheet, (0, -.014, -h*.55))
        s.sw = ball(.05, '#8FD8FF', e, (.3, -.3, .6)); s.sw.scale = (.8, .6, 1.4)
        s.start(Face(e, -.305, .17, .47, .115, .29, .13, brow='#2C7D66', pup=.68), pos)
    def apply(s, p):
        vis(s.sheet, p['paper'] > .02); s.sheet.scale.z = max(.01, p['paper']); vis(s.sw, p['sweat'] > .5)
        for x, a in s.arms: a.rotation_euler = (R(-p['lf' if x < 0 else 'rf']), R(-x*p['lo' if x < 0 else 'ro']), 0)
class Bulb(Char):
    """냉장고 불(전구). glow 밝기, shk 떨림 각도."""
    BASE = dict(glow=1)
    def __init__(s, /, par=None, **pos):
        s.root = empty(par); e = s.root; cyl(.11, .16, '#9AA4B4', e, (0, 0, .28)); [cyl(.12, .02, '#6B7485', e, (0, 0, .24+.05*i)) for i in range(3)]; b = ball(.25, '#FFE27A', e, (0, 0, 0), emit=1.1); b.scale = (1, .9, 1.02)
        l = bpy.data.lights.new('bl', 'POINT'); l.color = (1, .85, .5); l.shadow_soft_size = .2; s.l = link(bpy.data.objects.new('bl', l), e, (0, -.5, -.05)); s.arms = []
        for x in (-1, 1): s.arms.append((x, tube([(x*.22, -.05, -.05), (x*.36, -.1, -.1), (x*.42, -.14, 0)], .02, '#8A6A20', e)))
        s.start(Face(e, -.235, .1, .04, .07, -.1, .12, brow='#8A6A20'), pos)
    def apply(s, p): s.l.data.energy = 30*p['glow']
class Fridge(Char):
    """냉장고. door 문 열린 각도(0~120). 안에 전구와 계란 여덟 알. egg 계란 시선(-1~1)."""
    BASE = dict(door=0, egg=0, egy=0, eggo=1)
    def __init__(s, /, **pos):
        s.root = e = empty(); W_ = '#E4EEF2'; C_ = '#6FC3C8'
        for sz, l in (((.1, .9, 2.5), (-.75, 0, 1.3)), ((.1, .9, 2.5), (.75, 0, 1.3)), ((1.6, .9, .1), (0, 0, 2.55)), ((1.6, .9, .1), (0, 0, .1))): box(sz, C_, e, l, bev=.03)
        box((1.4, .06, 2.36), W_, e, (0, .4, 1.32), bev=0); [box((1.38, .7, .04), '#BFE3EC', e, (0, .02, z), bev=.01) for z in (1.42, .8)]
        for x, c in ((-.4, '#CF2127'), (-.1, '#F2C230'), (.3, '#58B86B')): cyl(.12, .36, c, e, (x, .05, .34)); cyl(.08, .08, '#FFFFFF', e, (x, .05, .55))
        box((.5, .4, .28), '#FFFFFF', e, (-.35, .05, .97), bev=.03); text("김치", .14, '#CF2127', e, (-.35, -.17, .97)); cyl(.15, .3, '#F2F2F2', e, (.3, .05, .98)); text("물", .12, '#1E5BD6', e, (.3, -.11, .98))
        s.eggs = []
        for i in range(5): g = empty(e, (-.52+.26*i, -.14, 1.57)); b = ball(.12, '#F6DDBE', g); b.scale = (1, .9, 1.2); s.eggs.append(Face(g, -.108, .045, .03, .033, -.045, .04)); box((.24, .2, .07), '#9FB7BF', g, (0, 0, -.11), bev=.02)
        s.hinge = empty(e, (-.8, -.46, 1.3)); box((1.6, .1, 2.5), C_, s.hinge, (.8, -.02, 0), bev=.04); box((.07, .1, .8), '#FFFFFF', s.hinge, (1.42, -.1, .1), bev=.03); [box((1.3, .16, .22), W_, s.hinge, (.8, .12, z), bev=.03) for z in (-.7, .1)]; paper("꼭대기 집", .17, .9, .34, s.hinge, (.75, -.09, .75), c='#FFFFFF', bg='#CF2127')
        s.bulb = Bulb(e, z=2.02, y=-.12); s.start(None, pos)
    def apply(s, p):
        s.hinge.rotation_euler.z = R(-p['door'])
        for g in s.eggs: g.pose({**Face.BASE, 'ex': p['egg'], 'ey': p['egy'], 'eo': p['eggo'], 'ms': .2})
        if p['door'] < 4: s.bulb.pose(glow=0)
class Vac(Char):
    """로봇청소기. tilt 0 이면 얼굴이 앞, 90 이면 바닥에 납작. led 불빛."""
    BASE = dict(led=1)
    def __init__(s, /, **pos):
        s.root = e = empty(); disc(.56, .2, '#3A4254', e, (0, .06, .5)); disc(.5, .1, '#525D74', e, (0, -.05, .5)); disc(.58, .08, '#F28A2E', e, (0, .08, .5)); disc(.07, .05, '#22262E', e, (0, -.1, .86)); s.led = ball(.045, '#5CFF8F', e, (0, -.14, .86), emit=4)
        for x in (-1, 1): [box((.03, .03, .26), '#F2C230', e, (x*(.5+.03*k), .05, .1+.06*k), (0, x*(-50-25*k), 0), bev=.01) for k in range(3)]
        s.start(Face(e, -.115, .19, .56, .13, .29, .19, brow='#F28A2E'), pos)
    def apply(s, p): vis(s.led, p['led'] > .5)
class Cctv(Char):
    """CCTV. 벽 받침 (0,0,0)에서 목이 늘어나 머리가 hx hy hz 에. ht hu hr 머리 방향, coil 목 꼬임 바퀴, 눈은 렌즈 하나."""
    BASE = dict(hx=0, hy=-.9, hz=0, ht=0, hu=0, hr=0, coil=0, led=1)
    def __init__(s, /, **pos):
        s.root = e = empty(); box((.44, .1, .44), '#8B95A8', e, bev=.04); s.neck = tube([(0, 0, 0)]*33, .06, '#5A6478', e); h = s.head = empty(e); box((.66, .84, .5), '#F4F6FA', h, (0, .1, 0), bev=.1); box((.78, .8, .07), '#D5DBE5', h, (0, -.02, .28), bev=.03)
        disc(.22, .1, '#2A2E38', h, (0, -.34, .03)); s.eye = empty(h, (0, -.4, .03)); disc(.17, .03, '#FFFFFF', s.eye, (0, 0, 0)); s.pu = empty(s.eye, (0, -.02, 0)); disc(.1, .02, '#1E5BD6', s.pu, (0, 0, 0)); disc(.055, .02, K, s.pu, (0, -.01, 0)); disc(.025, .02, '#FFFFFF', s.pu, (.03, -.02, .035))
        s.brow = box((.34, .06, .06), '#2A2E38', h, (0, -.42, .25), bev=.02); s.led = ball(.035, '#FF3B30', h, (.27, -.32, .14), emit=4); s.m = Face(h, -.335, .1, 5, .001, -.19, .16); s.start(None, {**Face.BASE, **pos})
    def apply(s, p):
        h = Vector((p['hx'], p['hy'], p['hz'])); a = Vector((0, -.05, 0)); cl = min(1, max(0, p['coil'])); pts = []
        for i in range(33):
            u = i/32; b = a.lerp(h+Vector((0, .4, 0)), u); b.z -= .35*math.sin(math.pi*u)*(1-.8*cl); w = p['coil']*2*math.pi*u; rr = .3*math.sin(math.pi*u)*cl; pts.append((b.x+rr*math.cos(w), b.y-.3*cl*math.sin(math.pi*u), b.z+rr*math.sin(w)))
        retube(s.neck, pts); s.head.location = h; s.head.rotation_euler = (R(-p['hu']), R(p['hr']), R(p['ht'])); s.eye.scale = (1, 1, max(.06, p['eo'])); s.pu.location = (p['ex']*.06, -.02, p['ey']*.06); s.brow.rotation_euler.y = R(p['br']); s.brow.location.z = .25+.06*p['bz']; s.m.pose({**p, 'wk': 0}); vis(s.led, p['led'] > .5)
        for e, _, _ in s.m.eyes: vis(e, 0)
        for o in s.m.arcs: vis(o, 0)
class Mirror(Char):
    """거울. 얼굴은 꼭대기 장식에. 거울면은 뚫려 있고 뒤에 '거울 속' 캐릭터를 세운다. arms 1 팔짱, 0 내림."""
    BASE = dict(arms=1)
    def __init__(s, /, **pos):
        s.root = e = empty(); G = '#E3B23C'; w, h = 1.6, 2.15
        for sz, l in (((.14, .16, h+.1), (-w/2, 0, h/2+.1)), ((.14, .16, h+.1), (w/2, 0, h/2+.1)), ((w+.3, .2, .16), (0, 0, .09)), ((w+.3, .2, .16), (0, 0, h+.12))): box(sz, G, e, l, bev=.05)
        box((.95, .2, .46), G, e, (0, 0, h+.42), bev=.16); [ball(.1, '#F7D978', e, (x, 0, h+.26)) for x in (-.66, .66)]
        s.arms = [tube([(x*.86, -.05, 1.35), (x*1.12, -.14, 1.05), (x*.45, -.24, .92), (-x*.3, -.27-.05*(x > 0), 1.0)], .05, '#B98A22', e) for x in (-1, 1)]; s.hangs = [tube([(x*.86, -.05, 1.35), (x*1.08, -.1, 1.1), (x*1.1, -.12, .8)], .05, '#B98A22', e) for x in (-1, 1)]
        s.start(Face(e, -.115, .17, h+.5, .085, h+.31, .16, brow='#8A6414'), pos)
    def apply(s, p): [vis(a, p['arms'] > .5) for a in s.arms]; [vis(a, p['arms'] <= .5) for a in s.hangs]
def heart(r, d, c, par, loc, **k):
    n = 36; P = [(16*math.sin(t)**3/16*r, (13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/15*r) for t in [2*math.pi*i/n for i in range(n)]]
    me = bpy.data.meshes.new('h'); me.from_pydata([(x, -d/2, z) for x, z in P]+[(x, d/2, z) for x, z in P], [], [tuple(range(n)), tuple(range(n, 2*n))[::-1]]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]); me.materials.append(mat(c, **k)); return link(bpy.data.objects.new('h', me), par, loc)
GC = {'배고픈': ('#F28A2E', '#FFD08A'), '월요일': ('#6B7485', '#B9C2CE'), '사랑': ('#F0578A', '#FFC0D6'), '택배': ('#A8692E', '#E9C58E')}
def specs(kind, par, loc=(0, 0, 0), s=1, eyes=False):
    """안경 소품. 로봇이 쓸 때와 안경 캐릭터의 몸이 같다."""
    e = empty(par, loc); e.scale = (s,)*3; c, l = GC[kind]
    for x in (-1, 1):
        if kind == '사랑': heart(.34, .08, c, e, (x*.36, 0, .02)); heart(.25, .06, l, e, (x*.36, -.03, .02))
        elif kind in ('월요일', '택배'): box((.6, .08, .42), c, e, (x*.36, 0, 0), bev=.04); box((.48, .06, .3), l, e, (x*.36, -.03, 0), bev=.03)
        else: disc(.32, .08, c, e, (x*.36, 0, 0)); disc(.25, .06, l, e, (x*.36, -.03, 0))
        box((.05, .5, .06), c, e, (x*.68, .26, .08), bev=.02)
    box((.16, .07, .07), c, e, (0, 0, .06), bev=.02); return e
class Specs(Char):
    """안경 캐릭터. 렌즈 안에 눈, 다리 밑에 입."""
    def __init__(s, /, kind, **pos): s.root = empty(); c, _ = GC[kind]; specs(kind, s.root, (0, 0, .45)); box((.34, .06, .2), c, s.root, (0, -.02, .14), bev=.06); s.start(Face(s.root, -.085, .36, .45, .15, .15, .17, brow=c), pos)
class Cat(Char):
    """고양이. rx 앞발 뻗기 pw(0~1), tail 꼬리 각도, body 0 이면 몸 숨김(상자 속), hu ht hr 머리."""
    BASE = dict(pw=0, tail=0, body=1, hu=0, ht=0, hr=0)
    def __init__(s, /, **pos):
        s.root = e = empty(); c = '#F2A03D'; w = '#FFF4E0'; d = '#C9722A'; s.bd = empty(e); box((.5, .62, .52), c, s.bd, (0, .1, .3), bev=.2); box((.3, .06, .34), w, s.bd, (0, -.2, .28), bev=.03); [box((.52, .07, .07), d, s.bd, (0, .1+.15*k, .54), bev=.02) for k in (0, 1)]
        s.tail = tube([(0, .36, .12), (.3, .5, .12), (.48, .42, .3), (.44, .36, .55)], .065, c, s.bd); s.paws = []
        for x in (-1, 1): a = empty(e, (x*.15, -.16, .3)); box((.14, .15, .32), w, a, (0, 0, -.14), bev=.06); s.paws.append(a)
        h = s.head = empty(e, (0, -.08, .56)); box((.66, .5, .5), c, h, (0, -.02, .22), bev=.16); box((.3, .08, .17), w, h, (0, -.27, .1), bev=.05)
        for x in (-1, 1):
            cyl(.15, .24, c, h, (x*.21, 0, .53), (0, x*10, 0), r2=.02, seg=4); cyl(.09, .15, '#F7A8B8', h, (x*.205, -.045, .51), (0, x*10, 0), r2=.01, seg=4)
            for k in (-1, 1): tube([(x*.17, -.3, .11+.02*k), (x*.42, -.3, .11+.05*k)], .008, '#FFFFFF', h)
            box((.07, .02, .14), d, h, (x*.1, -.25, .41), (0, x*10, 0), bev=.008)
        box((.07, .05, .045), '#E0708C', h, (0, -.315, .16), bev=.015); s.start(Face(h, -.272, .165, .26, .085, .085, .1, pup=.72), pos)
    def apply(s, p):
        vis(s.bd, p['body'] > .5); s.head.rotation_euler = (R(-p['hu']), R(p['hr']), R(p['ht'])); s.paws[1].rotation_euler = (R(-95*p['pw']), 0, R(-12*p['pw'])); s.tail.rotation_euler.y = R(p['tail'])
class Gorilla(Char):
    """고릴라. lf lo lb rf ro rb 팔(앞/옆/굽힘), bow 숙임, hu ht hr 머리, news 신문 들기, dus 먼지떨이 들기."""
    BASE = dict(lf=0, lo=10, lb=12, rf=0, ro=10, rb=12, bow=0, hu=0, ht=0, hr=0, news=0, dus=0)
    def __init__(s, /, **pos):
        G = '#4A4656'; F = '#B9A596'; f = Man.face; Man.face = lambda *a: None
        try: m = s.m = Man((0, 0, 0), 0, top=G, legs=G, hair=False, shades=False, wide=1.5, skin=G)
        finally: Man.face = f
        h = m.head; s.root = m.root
        for o in list(h.children):
            if o.location.y < -.23: bpy.data.objects.remove(o)
        box((.6, .52, .2), G, h, (0, .02, .56), bev=.09); box((.46, .05, .3), F, h, (0, -.24, .34), bev=.04); box((.48, .16, .25), F, h, (0, -.27, .12), bev=.07); box((.64, .05, .46), '#6A6577', m.body, (0, -.19, .4), bev=.04)
        for x in (-1, 1): ball(.1, F, h, (x*.3, 0, .3)); box((.04, .03, .03), '#4A3F3A', h, (x*.05, -.35, .2), bev=.01)
        s.nw = empty(m.body, (0, -.52, .5), (-14, 0, 0))
        for x in (-1, 1):
            q = empty(s.nw, (0, 0, 0), (0, 0, x*14)); box((.56, .015, .72), '#EFEBDD', q, (x*.28, 0, 0), bev=0); text("신문" if x < 0 else "날씨", .15, '#222222', q, (x*.28, -.02, .24)); [box((.44, .01, .025), '#A9A493', q, (x*.28, -.012, .1-.09*i), bev=0) for i in range(5)]
        el = m.arms['r'][1]; s.du = empty(el, (0, -.05, -.38), (-80, 0, 0)); cyl(.025, .6, '#8A5A34', s.du, (0, 0, -.2)); [ball(.11, '#F2C230', s.du, (.06*math.cos(i), .06*math.sin(i), -.48-.05*(i % 3))) for i in range(7)]
        s.start(Face(h, -.275, .115, .37, .075, .08, .2, brow='#2B2834'), pos)
    def apply(s, p): s.m.arm('l', p['lf'], p['lo'], p['lb']).arm('r', p['rf'], p['ro'], p['rb']); s.m.bow(p['bow']).nod(p['hu'], p['ht'], p['hr']); vis(s.nw, p['news'] > .5); vis(s.du, p['dus'] > .5)
    NEWS = dict(news=1, lf=48, rf=48, lb=44, rb=44, lo=2, ro=2)
class Lift(Char):
    """엘리베이터. o 문 열린 정도(0~1). 얼굴은 문 위 전광판, 숫자는 층. 벽까지 같이 만든다. cab=True 면 안에서 본 모습."""
    BASE = dict(o=1)
    def __init__(s, /, n, wall='#E7D9BE', cab=False, **pos):
        s.root = e = empty(); I = '#D9C08A'; y = 0
        if cab:
            box((3.5, .1, 3.4), I, e, (0, 1.1, 1.7), bev=0); [box((.1, 4, 3.4), '#C4A970', e, (x*1.8, -.9, 1.7), bev=0) for x in (-1, 1)]; box((3.5, 4, .1), '#7A3A3A', e, (0, -.9, -.05), bev=0); [box((1.05, .03, 1.5), '#E6D09C', e, (x*1.12, 1.04, .95), bev=.02) for x in (-1, 0, 1)]; cyl(.035, 3.3, '#8B95A8', e, (0, .95, 1.05), (0, 90, 0)); y, z = 1.0, 2.3
        else:
            z = 2.68
            for sz, l in (((7, .2, 4.4), (-4.4, 0, 2.2)), ((7, .2, 4.4), (4.4, 0, 2.2)), ((1.8, .2, 2.1), (0, 0, 3.35))): box(sz, wall, e, l, bev=0)
            box((1.8, .1, 2.4), I, e, (0, 1.7, 1.2), bev=0); [box((.1, 1.6, 2.4), '#C4A970', e, (x*.93, .9, 1.2), bev=0) for x in (-1, 1)]; box((1.8, 1.7, .04), '#7A3A3A', e, (0, .9, .0), bev=0); box((1.8, 1.7, .05), '#FFF2D0', e, (0, .9, 2.38), bev=0, emit=1.2)
            for sz, l in (((.14, .3, 2.4), (-.96, -.02, 1.2)), ((.14, .3, 2.4), (.96, -.02, 1.2)), ((2.06, .3, .14), (0, -.02, 2.36))): box(sz, '#8B95A8', e, l, bev=.03)
            y = -.12
        s.doors = [] if cab else [box((.9, .08, 2.28), '#B9C2CE', e, (x*.45, .08, 1.15), bev=.01) for x in (-1, 1)]
        box((1.75, .12, .56), '#1D2230', e, (0, y, z), bev=.08); text(str(n), .44, '#FFB84D', e, (-.56, y-.07, z), emit=2)
        s.start(Face(e, y-.075, .17, z+.07, .07, z-.13, .24, 'glow', '#FFB84D', brow='#FFB84D', cx=.28), pos)
    def apply(s, p):
        for x, d in zip((-1, 1), s.doors): d.location.x = x*(.45+.86*p['o'])
        for _, b in s.face.brows: vis(b, abs(p['br']) > 2)
SMUG = dict(eo=.5, ms=.9, br=-9)

# ---------- 소품과 세트 ----------
def plate(t="꼭대기 집", par=None, loc=(0, 0, 0), s=1, bg='#CF2127'): e = empty(par, loc); e.scale = (s,)*3; box((1.1, .06, .36), '#F2C230', e, bev=.05); box((1.02, .06, .28), bg, e, (0, -.015, 0), bev=.03); text(t, .2, '#FFFFFF', e, (0, -.052, 0)); return e
def trophy(par=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    e = empty(par, loc, rot); e.scale = (s,)*3; G = '#F5BE2E'; box((.5, .36, .2), '#5A3A26', e, (0, 0, .1), bev=.03); cyl(.05, .3, G, e, (0, 0, .33)); cyl(.1, .5, G, e, (0, 0, .68), r2=.32, rough=.2); cyl(.33, .04, '#FFD95E', e, (0, 0, .94), rough=.2); box((.46, .02, .14), '#FFF4D0', e, (0, -.19, .1), bev=.01); text("당신이 제일 위", .065, '#222222', e, (0, -.205, .1))
    for x in (-1, 1): tube([(x*.26, 0, .85), (x*.46, 0, .82), (x*.44, 0, .6), (x*.17, 0, .55)], .03, G, e)
    return e
def bowl(par=None, loc=(0, 0, 0), s=1, c='#D9341F'):
    e = empty(par, loc); e.scale = (s,)*3; cyl(.16, .2, '#22252B', e, (0, 0, .12), r2=.34); cyl(.35, .04, '#F4F6FA', e, (0, 0, .23)); cyl(.32, .03, c, e, (0, 0, .25)); r = random.Random(2); [tube([(r.uniform(-.2, .2), r.uniform(-.2, .2), .27), (r.uniform(-.2, .2), r.uniform(-.2, .2), .3), (r.uniform(-.2, .2), r.uniform(-.2, .2), .27)], .018, '#FFE9A8', e) for _ in range(9)]
    for i in range(4): a = i*1.7; cyl(.07, .05, '#2A2E38', e, (.17*math.cos(a), .17*math.sin(a), .29), (20, 10*i, 0)); ball(.045, '#F7A03D', e, (.17*math.cos(a), .17*math.sin(a), .32))
    for x in (-.12, .1): tube([(x, .1, .45), (x+.07, .1, .58), (x-.03, .1, .7), (x+.05, .1, .84)], .018, '#FFFFFF', e, emit=.3)
    return e
def notebook(par, loc, rot, rows, s=1, hi=None):
    e = empty(par, loc, rot); e.scale = (s,)*3; box((.72, .04, .95), '#1E5BD6', e, (0, .02, 0), bev=.02); box((.66, .03, .88), '#FFFDF3', e, (0, -.012, 0), bev=.005); text("꼭대기라는 분", .085, '#CF2127', e, (0, -.04, .34)); [cyl(.02, .07, '#8B95A8', e, (-.27+.09*i, 0, .47)) for i in range(7)]
    for i, r in enumerate(rows): text(r, .1 if r != hi else .15, '#222222' if r != hi else '#1E5BD6', e, (0, -.04, .2-.115*i-(.03 if r == hi else 0)))
    return e
def dust(seed, n, x0, x1, y0, y1, hmax=.45, r0=.3, r1=.6):
    r = random.Random(seed); L = []
    for _ in range(n): x, y = r.uniform(x0, x1), r.uniform(y0, y1); q = r.uniform(r0, r1); b = ball(q, r.choice(['#B7A78C', '#C6B79C', '#A99A80']), None, (x, y, r.uniform(-.2, hmax-q*.5))); b.scale = (1.3, 1, .75); L.append(b)
    return L
def motes(n, seed, box_=(-2, 2, -1, .5, .4, 2.6), c='#C6B79C', s=(.03, .09)): r = random.Random(seed); [ball(r.uniform(*s), c, None, (r.uniform(box_[0], box_[1]), r.uniform(box_[2], box_[3]), r.uniform(box_[4], box_[5]))) for _ in range(n)]
def lobby(wall='#E7D9BE'): box((20, 12, .1), '#B98B5E', None, (0, 0, -.05), bev=0); box((20, .1, 5), wall, None, (0, 2.6, 2.5), bev=0); box((20, .14, .9), '#7C9A6A', None, (0, 2.55, .45), bev=0)
def mail(x=-2.6, z=1.6): [(box((.5, .14, .36), '#8B95A8', None, (x+.56*i, 2.45, z+.42*j), bev=.03), box((.3, .03, .04), K, None, (x+.56*i, 2.37, z+.42*j+.06), bev=.01), text(str(j*3+i+1), .1, '#FFFFFF', None, (x+.56*i, 2.37, z+.42*j-.07))) for i in range(3) for j in range(2)]
def office(): box((20, 12, .1), '#9AA4B4', None, (0, 0, -.05), bev=0); box((20, .1, 5), '#D5DBE5', None, (0, 2.2, 2.5), bev=0); box((20, .12, .5), '#7C889B', None, (0, 2.15, .25), bev=0); [box((1.3, .1, .05), '#FFFFFF', None, (x, 2.1, 3.1), bev=0, emit=2) for x in (-2.4, 0, 2.4)]
def copiers(k=-1, t='짜장', **p):
    r = []
    for i, x in enumerate((-1.45, 0, 1.45)): c = Copier(t, x=x, y=.5); c.pose(**{**dict(eo=.55, ms=.5, br=-6), **p}); r.append(c)
    if k >= 0: r[k].pose(mo=.8, eo=.8, br=-10, bz=.35, sq=1.05)
    return r
def kitchen(): box((20, 12, .1), '#3A4468', None, (0, 0, -.05), bev=0); box((20, .1, 5), '#2E3859', None, (0, 1.6, 2.5), bev=0); [box((1.5, .5, .9), '#3F4B75', None, (x, 1.2, .45), bev=.03) for x in (1.9, 3.5, -2.6, -4.2)]; [box((1.5, .4, .7), '#3F4B75', None, (x, 1.3, 2.6), bev=.03) for x in (2.1, -2.6)]
def dim(): light(60, .3, amb=(.5, .6, 1))
def liv(): box((20, 12, .1), '#B5723A', None, (0, 0, -.05), bev=0); box((20, .1, 5), '#D9C7A8', None, (0, 2.4, 2.5), bev=0); box((1.5, .08, 1.1), '#F4E3B0', None, (-1.6, 2.3, 2.2), bev=.03, emit=.5); plate(loc=(1.5, 2.3, 2.45)); [ball(.1, '#B7A78C', None, (1.0+.17*i, 2.24, 2.66)) for i in range(7)]
def ctrl(mode='floors', sel=None):
    box((20, 12, .1), '#2C3350', None, (0, 0, -.05), bev=0); box((20, .1, 6), '#1E2540', None, (0, 2.4, 3), bev=0); C_ = ['#3A6EA5', '#2F8F6B', '#8A6A2E', '#5A4A8C', '#A5573A', '#3A8C95']; r = random.Random(4)
    for i in range(12):
        x, z = (-2.7+1.08*(i % 6)), (2.75, 1.75)[i//6]; box((1.02, .12, .86), K, None, (x, 2.2, z), bev=.05); st = mode == 'static'; box((.9, .05, .72), '#8A93A5' if st else C_[i*5 % 6], None, (x, 2.13, z), bev=.02, emit=.7)
        if st: [box((r.uniform(.2, .8), .02, .03), r.choice(['#FFFFFF', '#22262E', '#C9D0DA']), None, (x+r.uniform(-.04, .04), 2.09, z-.3+.075*k), bev=0, emit=.6) for k in range(9)]
        elif mode == 'dent': box((.1, .04, .6), '#C9D0DA', None, (x-.3, 2.08, z), bev=0); box((.1, .04, .6), '#C9D0DA', None, (x+.3, 2.08, z), bev=0); box((.34, .05, .28), BOXC, None, (x+.05, 2.06, z-.08), (0, 14, 0), bev=.02); text("뻑", .2, '#FFE27A', None, (x-.05, 2.02, z+.2), (90, -10, 0), emit=1)
        else: text(f"{i % 6+1}층", .2, '#FFFFFF', None, (x, 2.08, z+.15), emit=.8); box((.5, .03, .14), '#FFFFFF', None, (x, 2.08, z-.15), bev=.03, emit=.4)
def console(y=.5): box((4.4, .6, .8), '#39415F', None, (0, y, .4), bev=.05); [ball(.05, c, None, (-1.6+.4*i, y-.1, .82), emit=1.5) for i, c in enumerate(['#FF3B30', '#F2C230', '#5CFF8F', '#4FC3F7']*2)]
def foyer(): box((20, 12, .1), '#B98B5E', None, (0, 0, -.05), bev=0)
def mset(x=.5, y=.9, **p):
    """거울 방: 벽에 구멍, 그 뒤가 거울 속 방."""
    foyer(); W_ = '#CFE0D2'
    for sz, l in (((8, .1, 5), (x-.72-4, y+.12, 2.5)), ((8, .1, 5), (x+.72+4, y+.12, 2.5)), ((1.44, .1, 2.8), (x, y+.12, 3.65))): box(sz, W_, None, l, bev=0)
    box((8, .1, 5), '#BFD9E6', None, (x, y+3, 2.5), bev=0, emit=.35); box((8, 2.9, .04), '#A9B7B0', None, (x, y+1.55, .0), bev=0); l = bpy.data.lights.new('m', 'AREA'); l.energy = 90; l.size = 1.5; o = link(bpy.data.objects.new('m', l), None, (x, y+.25, 2.6)); o.rotation_euler = (R(50), 0, 0)
    return Mirror(x=x, y=y, **p)
def shop(): box((20, 12, .1), '#7B4FC9', None, (0, 0, -.05), bev=0); box((20, .1, 5), '#FFD9E8', None, (0, 2.0, 2.5), bev=0); [box((.5, .05, 5), '#FFC4DA', None, (-4.8+1.2*i, 1.95, 2.5), bev=0) for i in range(9)]
def shelf(y=.5): box((4.6, .8, .14), '#FFFFFF', None, (0, y, .95), bev=.04); box((4.4, .7, .9), '#F2C230', None, (0, y+.02, .43), bev=.04)
def glasses3(k=-1, y=.4, **p):
    r = []
    for i, n in enumerate(('배고픈', '월요일', '사랑')): s = Specs(n, x=(-1.5, 0, 1.5)[i], y=y, z=1.02, **p); s.pose(**({'eo': .5, 'ms': -.4, 'br': -14} if i == 1 else {'ms': .6})) if not p else 0; r.append(s)
    return r
def bldg(x, c, t, w=1.75, h=3.2, roof=None, bg='#CF2127', win='#BFE7FF'):
    box((w, 1.2, h), c, None, (x, 2.2, h/2), bev=.04); box((w*.9, .12, .5), bg, None, (x, 1.52, 1.75), bev=.04); text(t, .29 if len(t) > 3 else .33, '#FFFFFF', None, (x, 1.44, 1.75), emit=.4); box((w*.62, .06, 1.15), '#5A3A26', None, (x, 1.58, .62), bev=.03); box((w*.5, .06, .9), win, None, (x, 1.55, .66), bev=.02); [box((.42, .06, .5), win, None, (x+k*.4, 1.58, 2.55), bev=.02) for k in (-1, 1)]
def street(m):
    sky, gr, rd = {'chicken': ('#9ADBFF', '#D9C7A8', '#8B95A8'), 'mon': ('#8B929E', '#9EA4AE', '#6F7580'), 'love': ('#FFC4E0', '#FFE3EE', '#F7A8C8')}[m]
    box((24, 12, .1), gr, None, (0, 0, -.05), bev=0); box((24, 2, .02), rd, None, (0, -1.6, .01), bev=0); box((24, .1, 9), sky, None, (0, 4, 4), bev=0, emit=.4)
    T = {'chicken': (('약국치킨', '#58B86B'), ('은행치킨', '#1E5BD6'), ('치과치킨', '#F28A2E'), ('치킨치킨', '#CF2127')), 'mon': (('월요일', '#5A6068'),)*4, 'love': (('약국', '#F0578A'), ('은행', '#E77BB0'), ('치과', '#F0578A'), ('분식', '#E77BB0'))}[m]; B = {'chicken': ('#F7E3B5', '#F2C98A', '#F7E3B5', '#F2B27A'), 'mon': ('#A9AFB9', '#979DA8', '#A9AFB9', '#979DA8'), 'love': ('#FFF0F6', '#FFD9E8', '#FFF0F6', '#FFD9E8')}[m]
    for i, (t, c) in enumerate(T[:3]): bldg(-2.25+2.25*i, B[i], t, 2.0, bg=c, win='#C9CED6' if m == 'mon' else '#BFE7FF')
def drum(par, loc, rot=(0, 0, 0), s=1): e = empty(par, loc, rot); e.scale = (s,)*3; b = ball(.2, '#C9722A', e); b.scale = (1, .9, 1.25); cyl(.045, .35, '#FFF4E0', e, (0, 0, -.36)); [ball(.055, '#FFF4E0', e, (x*.045, 0, -.55)) for x in (-1, 1)]; return e
def dog(x, y, s=1, turn=0, c='#B9A27E'):
    e = empty(None, (x, y, 0), (0, 0, turn)); e.scale = (s,)*3; box((.44, .4, .6), c, e, (0, .05, .42), bev=.14); [box((.16, .2, .2), c, e, (k*.13, 0, .1), bev=.05) for k in (-1, 1)]; h = empty(e, (0, 0, .7)); box((.56, .46, .46), c, h, (0, 0, .22), bev=.14); box((.28, .16, .2), '#EFE3CC', h, (0, -.25, .12), bev=.06); box((.1, .05, .07), K, h, (0, -.34, .19), bev=.02); [box((.14, .12, .34), '#7A6242', h, (k*.3, 0, .2), (0, k*-10, 0), bev=.05) for k in (-1, 1)]
    Face(h, -.235, .13, .3, .07, .07, .1, brow='#5A4630').pose({**Face.BASE, 'eo': .5, 'br': -16, 'ms': -.6}); box((.1, .03, .34), '#CF2127', e, (0, -.17, .47), bev=.01); box((.1, .04, .08), '#9A161C', e, (0, -.18, .64), bev=.01); box((.1, .3, .26), '#3A2A1E', e, (.36, -.02, .24), bev=.03); tube([(.36, -.1, .37), (.36, -.1, .45), (.36, .06, .45), (.36, .06, .37)], .015, '#3A2A1E', e); return e
class Trash(Char):
    """쓰레기통(사랑 안경으로 본)."""
    def __init__(s, /, **pos): s.root = e = empty(); cyl(.36, .95, '#58B86B', e, (0, 0, .5), r2=.42); cyl(.47, .1, '#3F9A55', e, (0, 0, 1.02)); cyl(.3, .12, '#3F9A55', e, (0, 0, 1.12), r2=.12); [disc(.06, .03, '#FF9DAE', e, (k*.25, -.375, .5)) for k in (-1, 1)]; s.start(Face(e, -.415, .14, .68, .1, .45, .18, brow='#22592F'), pos)
def petals(n=40, seed=3, y=(-1, 1)): r = random.Random(seed); return [(heart(r.uniform(.05, .11), .02, r.choice(['#F0578A', '#FF9DBE', '#FFFFFF']), None, (r.uniform(-3, 3), r.uniform(*y), r.uniform(.2, 3.2)))) for _ in range(n)]
def roof():
    box((14, 7, .1), '#C9CFC4', None, (0, .5, -.05), bev=0); box((40, .1, 16), '#8FD3FF', None, (0, 12, 4), bev=0, emit=.55); box((14, .25, .55), '#E7D9BE', None, (0, 3.8, .27), bev=.03); [(ball(q, '#FFFFFF', None, (x+dx, 11, z), emit=.5)) for x, z in ((-4.5, 5.4), (4.2, 6.2)) for dx, q in ((-.9, .6), (0, .9), (.9, .55))]
    for x in (-3.4, .2): cyl(.05, 2.3, '#8B95A8', None, (x, 3, 1.15))
    tube([(-3.4, 3, 2.25), (-1.6, 3, 2.12), (.2, 3, 2.25)], .015, '#FFFFFF')
    for x, c, w, h in ((-2.8, '#FFFFFF', .7, .85), (-1.95, '#F2C230', .55, .6), (-1.2, '#CF2127', .6, .7), (-.45, '#8FD0F5', .6, .9)): box((w, .03, h), c, None, (x, 2.98, 2.13-h/2), (0, 0, 6), bev=.01)
    for x, c in ((2.9, '#F0578A'), (3.5, '#F2C230')): cyl(.18, .34, '#C65A2E', None, (x, 2.6, .17), r2=.25); cyl(.02, .5, '#3F9A55', None, (x, 2.6, .55)); [ball(.09, c, None, (x+.12*math.cos(a), 2.55, .85+.12*math.sin(a))) for a in [i*1.256 for i in range(5)]]; ball(.07, '#8A5A34', None, (x, 2.5, .85))
def facade(n, c='#E7D9BE'):
    """건물 바깥: 창 하나 (2.0x1.5) 가 뚫린 벽. 안쪽은 어두운 방."""
    for sz, l in (((8, .3, 9), (-5.2, .3, 2)), ((8, .3, 9), (5.2, .3, 2)), ((2.4, .3, 4), (0, .3, 4.2)), ((2.4, .3, 4), (0, .3, -1.6))): box(sz, c, None, l, bev=0)
    for sz, l in (((.12, .5, 1.9), (-1.2, .2, 1.3)), ((.12, .5, 1.9), (1.2, .2, 1.3)), ((2.6, .7, .12), (0, .1, .4)), ((2.5, .5, .12), (0, .2, 2.22))): box(sz, '#FFFFFF', None, l, bev=.03)
    box((6, .1, 6), '#39415F', None, (0, 2.6, 1.5), bev=0); text(f"{n}층", .5, '#8A6A4C', None, (-1.85, .12, 1.1)); [box((.9, .03, .05), '#D3C3A4', None, (x, .13, z), bev=0) for x, z in ((-2.6, .6), (2.3, 1.1), (1.9, 2.5), (-2.1, 2.8), (2.7, .1))]
def streaks(x, z0, n=3): [box((.04, .03, .7+.2*(i % 2)), '#FFFFFF', None, (x+.22*(i-(n-1)/2), -.75, z0+.5+.15*(i % 2)), bev=.01, emit=.8) for i in range(n)]
def ring(x, y, z, r=.5): tube([(r*math.cos(a), 0, r*math.sin(a)) for a in [i*math.pi/16 for i in range(33)]], .035, '#FF2D2D', None, (x, y, z), emit=1)
def dlight(x, y, z, e, c=(1, .85, .5)): l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.color = c; l.shadow_soft_size = .3; link(bpy.data.objects.new('p', l), None, (x, y, z))

# ---------- 그림 (이야기 순서) ----------
WN = {1: '#D5DBE5', 2: '#3F4B75', 3: '#D9C7A8', 4: '#3A4468', 5: '#CFE0D2', 6: '#FFD9E8', 7: '#F4F6FA'}
def liftset(n, x=.9, o=1, gor=True, floor='#B98B5E', gp=None, pl=True, **face):
    box((20, 12, .1), floor, None, (0, -4.8, -.05), bev=0); l = Lift(n, WN.get(n, '#E7D9BE'), x=x, y=1.2, o=o); l.pose(**{**SMUG, **face})
    if gor: g = Gorilla(x=x+.3, y=2.25, turn=-4, s=.95); g.pose(**{**Gorilla.NEWS, **(gp or {})})
    if pl: plate(loc=(x-2.35, 1.05, 2.5), s=.9)
    return l
def cabset(n, **face): l = Lift(n, cab=True); l.pose(**{**SMUG, **face}); light(300, .55); return l
# 1. 로비
@im
def elev_open(): liftset(0, .7, 1, pl=False, es=1, ms=1, mo=0).pose(mo=0); Courier(x=-1.1, y=-.5, turn=140, lf=72, rf=72, lo=-4, ro=-4, box=1); light(460, .6); cam(-.3, -5.4, 1.6, .3, 0, 1.4)
@im
def elev_talk(): liftset('1', .2, 1, pl=False, mo=.7, eo=.6); light(460, .6); cam(.1, -3.0, 1.9, .25, 0, 2.02)
@im
def bot_sure(): liftset('1', 1.3, 1, pl=False); Parcel(x=.72, y=-.9); Courier(x=-.35, y=-.9, turn=6, rf=40, ro=-34, lf=0, lo=30, es=1, ms=1.1, hu=12, hr=-6); light(430, .6); cam(-.2, -3.7, 1.35, .1, 0, 1.1)
# 2. 1층
@im
def f1_plate(): office(); plate(loc=(.35, 2.0, 2.05), s=1.5); plate("1층", loc=(.35, 2.0, 1.45), s=1.1, bg='#39415F'); Courier(x=-1.0, y=.6, turn=40, ht=14, hu=12, ex=.9, ey=.7, br=-16, ms=-.3, lf=66, rf=66, lo=-4, ro=-4, box=1); light(); cam(.2, -3.6, 1.6, -.15, 0, 1.45)
def _cop(k): office(); plate(loc=(-2.7, 2.05, 2.4)); copiers(k); light(430, .6); cam((k-1)*.5, -4.1+.0*k, 1.75, (k-1)*.62, 0, 1.12)
@im
def cop1(): _cop(0)
@im
def cop2(): _cop(1)
@im
def cop3(): _cop(2)
@im
def bot_note1(): office(); copiers(x=0) if 0 else Copier(x=1.35, y=.7, eo=.55, ms=.5, br=-6); b = Courier(x=-.4, turn=10, lf=58, lo=-10, rf=62, ro=-22, hu=-4, mo=.5, br=-10); notebook(b.root, (.08, -.62, .52), (-18, 0, 0), ["1층 복사기"], .8); light(); cam(.1, -3.5, 1.5, .05, 0, 1.0)
@im
def cop_up1(): office(); c = copiers(0); c[0].pose(eo=1.3, ey=1, br=-20, mo=.55); light(430, .6); cam(-.9, -3.0, 1.6, -.95, 0, 1.15)
@im
def cop_up2(): office(); c = copiers(-1); c[1].pose(eo=1.35, red=1, mo=.3, br=-22, lid=14); [tube([(.55+.13*k, .1, 1.95+.1*k), (.7+.13*k, .1, 1.72+.1*k)], .025, '#FF3B30', emit=2) for k in range(3)]; paper("용지 없음", .13, .72, .24, None, (0, -.02, .5), c='#FFFFFF', bg='#CF2127'); light(400, .5); cam(.35, -3.1, 1.4, .05, 0, 1.15)
@im
def jjajang(): office(); copiers(-1, paper=1, es=1, ms=.8); cyl(.3, .06, '#F2C230', None, (0, 2.0, 2.7), (90, 0, 0)); ball(.07, '#CF2127', None, (0, 1.9, 2.52)); light(430, .6); cam(.5, -4.5, 1.9, 0, 0, 1.1)
@im
def baby_jjam(): office(); Copier(x=-1.3, y=.5, paper=1, es=1, ms=.8); box((1.5, 1.1, .5), '#F2C230', None, (.3, 0, .25), bev=.05); BabyPrinter('짬..', w=.52, h=.36, x=.3, y=-.1, z=.5, paper=1, ex=-1, ey=.5, eo=1.2, br=-18, ms=-.3, s=1.25); light(430, .6); cam(.25, -4.1, 1.35, -.1, 0, 1.02)
@im
def baby_hide(): office(); Copier(x=-1.3, y=.5, paper=1, es=1, ms=.8); box((1.5, 1.1, .5), '#F2C230', None, (.3, 0, .25), bev=.05); BabyPrinter('짜장', w=.52, h=.4, x=.3, y=-.1, z=.5, paper=1, ex=-.9, ey=.3, eo=1.1, br=-20, ms=.5, s=1.25, sweat=1); light(430, .6); cam(.25, -4.1, 1.35, -.1, 0, 1.02)
@im
def baby_jam(): office(); BabyPrinter('짜장', x=0, y=0, paper=.8, ex=.9, ey=-.6, eo=.9, br=-22, mo=.3, s=1.5, sweat=1, lf=30, rf=30, lo=-20, ro=-20); light(430, .6); cam(.3, -2.5, 1.0, .05, 0, .78)
@im
def note_give(): office(); b = Courier(x=-.55, y=.1, turn=-42, ht=46, hu=-14, ex=.6, ey=-.8, rf=30, ro=40); p = BabyPrinter(x=.6, y=-.15, turn=-26, s=1.1, lf=100, lo=34, rf=10, ex=-.6, ey=.8, br=-14, ms=.4); paper("짬뽕", .1, .34, .26, None, (-.02, -.62, .78), (-4, -8, -8), '#CF2127'); light(430, .6); cam(.25, -3.2, 1.2, .1, 0, .88)
@im
def baby_soft(): office(); BabyPrinter(x=0, y=0, ex=-.2, ey=.9, eo=1.1, br=-16, mo=.25, ms=.5, s=1.5, lf=40, rf=40, lo=-30, ro=-30); light(430, .6); cam(-.35, -2.4, 1.15, 0, 0, .78)
# 3. 2층
@im
def f2_elev(): liftset(2, .8, 1, floor='#3A4468', mo=.6, eo=1.1, br=-10, pl=False); Courier(x=.45, y=.9, turn=-8, lf=72, rf=72, lo=-4, ro=-4, box=1); light(200, .42, amb=(.6, .68, 1)); cam(.3, -4.6, 1.5, .5, 0, 1.5)
@im
def elev_yes(): liftset(2, .4, .36, pl=False, floor='#3A4468', eo=.5, ms=1.1, ey=-1, br=-10); light(260, .45, amb=(.6, .68, 1)); cam(.2, -2.6, 1.8, .45, 0, 2.15)
def _fr(door=112, b=None, **bulb): kitchen(); f = Fridge(x=.45, y=.5, door=door); f.bulb.pose(**bulb); return f
@im
def fr_open(): _fr(112, es=0, mo=.8, eo=1.1, br=10, bz=.3, ms=1); Courier(x=1.95, y=-.5, turn=-50, hu=10, ex=-.6, ey=.6, eo=1.2); Parcel(dent=1, x=2.6, y=.1, s=.7, turn=-30); dim(); cam(.75, -5.0, 1.6, .72, 0, 1.4)
@im
def bulb_proud(): _fr(112, eo=.55, br=12, ms=1.2, mo=.6, ey=.3); dim(); cam(.6, -1.9, 1.9, .45, 0, 1.95)
@im
def fr_dark(): _fr(0); b = Courier(x=1.95, y=-.5, turn=-8, eo=1.1, lf=0); light(14, .12, amb=(.4, .5, 1)); dlight(1.95, -1.3, 1.2, 4, (.5, .85, 1)); cam(.9, -4.6, 1.6, .85, 0, 1.3)
@im
def bulb_ok(): _fr(112, es=1, ms=1.2, br=0); dim(); cam(.25, -2.2, 1.9, .45, 0, 1.92)
@im
def bot_off(): f = _fr(112, eo=1.3, ex=.9, br=-8, ms=-.1); Courier(x=1.75, y=-.6, turn=-30, hu=6, ex=-.7, ey=.4, mo=.4, rf=10, lf=60, lo=10); dim(); cam(1.3, -3.6, 1.6, 1.15, 0, 1.35)
@im
def bulb_test(): _fr(70, eo=1.3, br=16, mo=.6); Courier(x=2.0, y=-.5, turn=-45, lf=70, lo=20, ex=-.5, ey=.5); dim(); cam(1.0, -3.9, 1.7, .85, 0, 1.5)
@im
def bot_truth(): _fr(112, eo=1.4, br=-24, ms=-.6); Courier(x=1.75, y=-.75, turn=-16, ex=-.6, ey=.4, mo=.4); dim(); cam(1.9, -3.1, 1.5, 1.6, 0, 1.18)
@im
def eggs(): f = _fr(112, eo=1.3, br=-20, ey=-1, ms=-.5); f.pose(egg=1, egy=.5); dim(); cam(.45, -1.9, 1.85, .45, 0, 1.72, 40)
@im
def bulb_know(): f = _fr(112, eo=1.2, br=-26, ey=-1, mo=.4, ms=-.8, roll=-6); f.pose(egg=-1, egy=-.4); dim(); cam(.1, -1.9, 1.5, .45, 0, 1.86, 42)
@im
def bulb_beg(): _fr(48, eo=1.5, br=-28, mo=.95, ex=.7, x=.25); Courier(x=2.0, y=-.5, turn=-55, lf=70, lo=14, hu=4, ex=-.5, br=-12); dim(); cam(1.3, -3.9, 1.7, .95, 0, 1.5)
@im
def dark_leak(): _fr(9, eo=1.3, glow=1.5); Courier(x=1.95, y=-.7, turn=-34, hu=-4, ex=-.7, br=-16, mo=.35); light(20, .16, amb=(.4, .5, 1)); dlight(1.5, -1.5, 1.4, 10); cam(1.3, -4.1, 1.5, 1.15, 0, 1.25)
# 4. 3층
@im
def f3_elev(): liftset(3, .8, 1, floor='#B5723A', mo=.55, eo=.45, br=-16, ms=-.3, pl=True); dust(3, 46, -3.5, 3.2, -1.6, .9, .55); Courier(x=.35, y=1.0, turn=-8, ey=-1, hu=-12, eo=1.3, lf=72, rf=72, lo=-4, ro=-4, box=1, dent=1); light(430, .6); cam(0, -5.0, 1.7, .2, 0, 1.45)
def _vac(vx=.9, vy=.3, vz=.62, **v): liv(); dust(8, 60, -3.6, 3.6, -.9, 1.9, .5); dust(2, 26, vx-.7, vx+.7, vy-.1, vy+.7, vz+.15, .35, .55); return Vac(x=vx, y=vy-.45, z=vz, s=1.05, **{**dict(tilt=14, eo=.5, br=0), **v})
@im
def dust_wide(): _vac(1.0); Courier(x=-1.05, y=-.5, z=-.3, turn=40, hu=-2, ex=.5, eo=1.2, br=-10, lf=30, lo=40, rf=30, ro=40); light(); cam(-.1, -5.2, 1.8, 0, 0, 1.15)
@im
def vac_ask(): _vac(0, mo=.5, ey=1, br=-10); light(); cam(.4, -2.9, 1.3, .05, 0, 1.15)
@im
def bot_ask3(): _vac(1.5, ex=-.6, ey=1); Courier(x=-.35, y=-.6, z=-.3, turn=16, ex=.4, mo=.5, rf=50, ro=16); light(); cam(-.2, -3.4, 1.3, .15, 0, .95)
@im
def vac_ask2(): _vac(0, mo=.5, ex=-.9, ey=.8, roll=-14, br=-14); light(); cam(-.5, -2.7, 1.5, -.05, 0, 1.15)
@im
def bot_stern(): _vac(2.1, 1.0); Courier(x=0, y=-.6, z=-.3, turn=0, eo=.62, br=24, ms=-.5, rf=40, ro=-36, lf=40, lo=-36); light(); cam(0, -2.5, 1.15, 0, 0, 1.02)
@im
def bot_dusty(): liv(); dust(8, 40, -3.6, 3.6, .2, 1.9, .45); motes(26, 4, (-1.4, 1.4, -.9, .3, .5, 2.2)); Courier(x=0, y=-.3, dust=1, eo=1.15, ms=0); light(); cam(0, -2.6, 1.35, 0, 0, 1.12)
# 5. 4층
@im
def cab_duster(): cabset(4, ex=-.9, br=-14); g = Gorilla(x=.65, y=.25, turn=-52, dus=1, rf=96, rb=30, ro=-4, lf=10, es=1, ms=1); Courier(x=-.55, y=-.3, turn=-16, dust=1, es=1, ms=.9, hu=8, lf=72, rf=72, lo=-4, ro=-4, box=1); motes(18, 9, (-.3, .5, -.5, .1, .7, 1.7)); cam(0, -4.3, 1.6, .05, 0, 1.25)
@im
def cab_smug4(): cabset(4, ex=-.8, eo=.45, ms=-.2, mo=.4, br=-18); cam(.1, -1.7, 2.15, .12, 0, 2.2)
@im
def ctrl_wide(): ctrl(); c = Cctv(x=.95, y=2.3, z=2.2, hy=-1.7, hz=-.35, ht=-38, hu=-10, mo=.5, br=6); console(1.2); plate(loc=(-2.85, 2.1, .95), s=.8); Courier(x=-.95, y=-.6, turn=34, dust=1, hu=12, ex=.5, ey=.6, lf=72, rf=72, lo=-4, ro=-4, box=1, dent=1); light(330, .5); cam(.3, -4.9, 1.6, .05, 0, 1.4)
@im
def cctv_proud(): ctrl(); Cctv(x=0, y=2.3, z=1.9, hy=-1.9, hz=.0, ht=8, hu=-6, eo=.7, mo=.5, br=8); light(330, .5); cam(.2, -2.2, 1.8, .05, 0, 1.78)
@im
def bot_askbox(): ctrl(); Courier(x=0, y=-.3, turn=-10, dust=1, ex=-.3, ey=.8, hu=12, mo=.45, lf=72, rf=72, lo=-4, ro=-4, box=1, dent=1); light(360, .5); cam(.3, -3.0, 1.4, .05, 0, .98)
@im
def cctv_pock(): ctrl('dent'); Cctv(x=-1.5, y=2.3, z=1.5, hy=-1.9, hz=.1, ht=24, eo=.5, br=14, mo=.3); light(330, .5); cam(0, -3.2, 1.9, -.2, 0, 1.85)
@im
def bot_deny(): ctrl('dent'); Courier(x=0, y=-.3, turn=8, ht=-24, dust=1, ex=-1, ey=.3, mw=1.3, mo=0, br=-10, lf=66, rf=66, lo=-8, ro=-8); Parcel(x=.05, y=-.75, z=.3, turn=188, s=.78, label=False); light(360, .5); cam(.1, -2.9, 1.4, .0, 0, 1.0)
@im
def cctv_point(): ctrl(); Cctv(x=1.9, y=2.3, z=2.0, hy=-1.7, hz=-.1, ht=-46, hu=-6, mo=.5, eo=1.2, br=-12); g = Gorilla(x=-1.35, y=.9, turn=20, rf=20, ro=150, rb=10, lf=10, es=1, ms=1); v = empty(g.m.arms['r'][1], (0, 0, -.44)); [box((.07, .09, .26), '#4A4656', v, (k*.06, 0, -.08), (0, k*-16, 0), bev=.03) for k in (-1, 1)]; Courier(x=-.15, y=-.5, turn=26, dust=1, hu=8, ex=.6, ey=.6, lf=66, rf=66, lo=-8, ro=-8, box=1, dent=0); light(360, .55); cam(.35, -4.5, 1.6, .05, 0, 1.35)
@im
def bot_nosub(): ctrl(); Gorilla(x=.95, y=.5, turn=-14, lf=20, lo=150, lb=10, es=1, ms=1); Courier(x=-.25, y=-.5, turn=12, dust=1, br=18, eo=.75, mo=.45, lf=60, lo=-10, rf=90, ro=14); light(360, .55); cam(.1, -3.4, 1.4, .15, 0, 1.18)
@im
def cctv_shout(): ctrl(); Cctv(x=0, y=2.3, z=1.9, hy=-2.3, hz=.05, hr=8, ht=-4, mo=1, br=24, eo=1.1, mw=1.5); [tube([(.55*k, -.1, 2.15), (.78*k, -.1, 2.35)], .03, '#FFE27A', emit=2) for k in (-1, 1)]; light(330, .5); cam(-.2, -2.2, 1.6, .0, 0, 1.8)
@im
def cctv_shock(): ctrl(); Cctv(x=0, y=2.3, z=1.85, hy=-1.9, hz=0, hr=-14, ht=-10, eo=1.4, br=-24, mo=.4, mw=.8); light(330, .5); cam(0, -2.0, 1.8, 0, 0, 1.78)
@im
def cctv_droop(): ctrl('static'); Cctv(x=.2, y=2.3, z=2.0, hy=-1.7, hz=-.85, ht=-6, hu=-26, hr=-10, eo=.45, br=-26, ms=-1, ey=-.8, led=0); light(260, .45); cam(.1, -3.3, 1.5, .15, 0, 1.62)
@im
def cctv_tip(): ctrl('static'); Cctv(x=1.3, y=2.3, z=1.9, hy=-1.9, hz=-.4, ht=-40, eo=.8, br=-20, mo=.4, hu=-4); Courier(x=-.55, y=-.4, turn=36, dust=1, ex=.6, ey=.3); light(320, .5); cam(.1, -3.8, 1.5, .25, 0, 1.28)
@im
def bot_proud(): ctrl('static'); Courier(x=0, y=-.4, turn=-6, dust=1, es=1, ms=1.1, hu=14, rf=40, ro=-34, lf=0, lo=30); motes(8, 6, (-.9, .9, -.6, 0, .9, 2)); light(360, .5); cam(.1, -2.7, 1.2, 0, 0, 1.08)
# 6. 5층
@im
def f5_elev(): liftset(5, .8, 1, mo=.5, eo=.55, pl=False); Courier(x=-.35, y=-.3, turn=-20, dust=1, lf=72, rf=72, lo=-4, ro=-4, box=1, dent=1); light(430, .6); cam(0, -5.2, 1.6, .1, 0, 1.5)
@im
def mir_wide(): m = mset(.75, 1.0, eo=.5, br=-6); Courier(x=.75, y=2.4, turn=-22, dust=1, s=.9); Courier(x=-1.15, y=-.3, turn=150, dust=1, ht=-10); light(420, .6); cam(-.1, -5.2, 1.6, -.05, 0, 1.55)
@im
def bot_first(): mset(1.9, 1.0); Courier(x=-.2, y=-.4, turn=26, dust=1, eo=1.35, mo=.5, ex=.4, ey=.6, lf=0, rf=20, ro=40); light(420, .6); cam(-.3, -3.2, 1.35, .1, 0, 1.1)
@im
def mir_talk(): mset(0, .5, eo=.4, ms=-.5, mo=0, br=-16, arms=1); light(420, .6); cam(-.3, -3.9, 1.8, 0, 0, 1.75)
@im
def bot_ah(): mset(2.3, 1.2); Courier(x=0, y=-.4, turn=8, dust=1, eo=1.5, mo=.35, mw=.7, br=-20, ro=150); light(420, .6); cam(0, -2.2, 1.3, .05, 0, 1.15)
@im
def mir_kind(): mset(0, .5, eo=.7, ms=.7, mo=.3, arms=0, br=-12); Courier(x=-.0, y=1.9, dust=2, s=.95, br=-16, eo=1.1); light(420, .6); cam(.25, -3.6, 1.9, 0, 0, 1.75)
@im
def mir_smile(): _ref(0, es=0, eo=1.9, mo=1, mw=2.6, ms=1, br=-26); cam(.35, -2.8, 1.5, .25, 0, 1.25)
@im
def mir_little(): mset(0, .5, eo=1.2, mo=.3, br=-22, arms=0, ey=-.8); Courier(x=-.0, y=1.9, s=.95, eo=1.6, mo=.9, mw=2.3, br=-26); light(420, .6); cam(-.3, -3.3, 1.9, 0, 0, 1.8)
@im
def mir_gor(): _ref(0, gor=dict(x=1.05, y=3.1, turn=-12, s=.95, rf=10, ro=150, lf=0, es=1, ms=1), es=1, ms=.7); cam(-.35, -3.9, 1.7, .05, 0, 1.4)
@im
def mir_back(): _ref(0, gor=dict(x=1.05, y=3.1, turn=-12, s=.95, rf=10, ro=130, lf=0, eo=.6, br=-18, ms=-.3), rf=150, ro=-44, hu=-14, es=1, ms=.5, mo=0); cam(.1, -3.4, 1.6, .15, 0, 1.32)
# 7. 6층
@im
def f6_elev(): liftset(6, .8, 1, floor='#7B4FC9', mo=.5, es=1); Courier(x=-.35, y=-.3, turn=-20, lf=72, rf=72, lo=-4, ro=-4, box=1, dent=1, es=1, ms=.5); light(430, .6); cam(0, -5.2, 1.6, .05, 0, 1.5)
@im
def shop_mon(): shop(); shelf(); g = glasses3(); g[1].pose(mo=.6, eo=.5, br=-20, z=1.08); light(430, .65); cam(.3, -2.5, 1.6, .05, 0, 1.4)
@im
def shop_love(): shop(); shelf(); g = glasses3(); g[2].pose(mo=.35, eo=.6, br=-12, ms=1.1, z=1.1, roll=6); petals(14, 5, (-.6, .2)); light(430, .65); cam(1.2, -2.6, 1.7, 1.45, 0, 1.4)
@im
def bot_whose(): shop(); [Parcel(x=x, y=1.3, s=1.3) for x in (-1.6, 1.5)]; Courier(x=0, y=-.8, turn=6, eo=1.3, hr=8, mo=.45, br=-12, rf=70, ro=30); light(430, .65); cam(.1, -3.2, 1.35, .05, 0, 1.1)
@im
def elev_lobby(): liftset(6, .3, 1, gor=False, floor='#7B4FC9', pl=False, eo=.45, ms=1.2, mo=.3, ex=-.5); light(460, .6); cam(.2, -2.7, 1.95, .35, 0, 2.1)
@im
def bot_low(): shop(); Courier(x=0, y=-.6, turn=-6, hu=-16, ey=-.9, eo=.9, br=-24, ms=-.6, lo=2, ro=2); light(430, .6); cam(.2, -2.7, 1.25, .05, 0, 1.08)
@im
def pat(): shop(); Gorilla(x=.62, y=-.25, turn=-34, lf=62, lo=-18, lb=10, rf=10, es=1, ms=.8, hu=-6); b = Courier(x=-.5, y=-.6, turn=8, lf=58, lo=-10, rf=62, ro=-24, hu=-12, ey=-1, ms=.3); notebook(b.root, (.05, -.66, .46), (-24, 0, 0), ["1층 복사기", "2층 냉장고 불", "3층 청소기", "4층 CCTV", "6층 안경"], .8); light(430, .65); cam(-.15, -3.5, 1.5, .0, 0, 1.1)
# 8. 7층
@im
def cab_talk(): cabset(6, eo=.9, ms=.5, br=0); Gorilla(x=.72, y=.25, turn=-8, **{**Gorilla.NEWS, 'lf': 30, 'rf': 30}); Courier(x=-.6, y=-.1, turn=6, hu=14, ey=.9, ex=.5, mo=.4, lf=72, rf=72, lo=-4, ro=-4, box=1, dent=1); cam(0, -4.3, 1.6, .05, 0, 1.3)
@im
def cab_yield(): liftset(6, .6, 1, gor=False, floor='#7B4FC9', pl=False, es=1, ms=.8); Gorilla(x=.5, y=.0, turn=160, lf=10, rf=10); Courier(x=-.75, y=-.4, turn=34, hu=6, es=1, ms=.7, rf=70, ro=-20, lf=0); Parcel(x=-1.6, y=-.2, s=.8, dent=1, turn=-14); light(430, .6); cam(-.2, -4.7, 1.6, -.05, 0, 1.4)
def capcap(x, y): cyl(.13, .06, '#CF2127', None, (x, y, .14), (80, 0, 20)); disc(.08, .07, '#FFFFFF', None, (x, y-.02, .14))
@im
def bot_cat(): roof(); Cat(x=.95, y=-.3, turn=-34, hu=12, ex=-.6, ey=.8, eo=.8); Courier(x=-.55, y=-.1, turn=30, hu=-14, ex=.5, ey=-.8, mo=.4, lf=66, rf=66, lo=-4, ro=-4, box=1, dent=1); light(520, .8); cam(.1, -4.2, 1.5, .15, 0, 1.0)
@im
def cat_floor(): roof(); Cat(x=0, y=-.3, turn=6, mo=.35, eo=.75, ey=-.2, hr=-6, s=1.3); capcap(.75, -.8); light(520, .8); cam(-.2, -2.9, 1.15, 0, 0, .8)
@im
def cat_boxq(): roof(); Parcel(x=.55, y=-.2, dent=1, turn=-6); Cat(x=-.6, y=-.4, turn=42, ex=.7, eo=1.5, mo=.3, hu=4, s=1.25, pw=.5); light(520, .8); cam(-.1, -3.2, 1.25, .05, 0, .78)
@im
def fall2(): facade(2, '#BFD0E6'); f = Fridge(x=-.1, y=1.3, z=-.72, door=110, eggo=0); f.bulb.pose(eo=.35, mo=.4, br=-14, hr=0, glow=1.3); trophy(None, (.95, -.5, .7), (0, -60, 0), .7); [tube([(.6+.12*k, -.6, 1.0+.1*k), (.5+.12*k, -.6, 1.25+.12*k)], .025, '#FFE27A', emit=2) for k in range(3)]; light(300, .55); cam(-.1, -3.3, 1.45, -.02, 0, 1.3)
@im
def cat_no(): roof(); Parcel(x=0, y=0, open=1, dent=1, s=1.25); Cat(x=.1, y=.0, z=.42, body=0, eo=.35, ex=-.6, ey=.5, mo=.3, s=1.15, ht=-10); light(520, .8); cam(-.2, -2.5, 1.5, .05, 0, 1.0)
def trio(gor=True, **b):
    roof(); Parcel(x=.45, y=.0, open=1, dent=1, s=1.05); Cat(x=.52, y=.0, z=.33, body=0, s=.98, **{'es': 1, 'ms': .8}); c = Courier(x=-.75, y=-.15, z=-.16, **{**dict(turn=6, cap=0, hu=10, es=1, ms=.5, lf=20, rf=20), **b}); [box((.17, .42, .15), '#B9C2CE', None, (-.75+k*.16, -.55, .09), bev=.05) for k in (-1, 1)]; cap(None, (-1.6, -.35, .05), (0, 0, 24)); light(520, .8); return c
def gsit(**p): g = Gorilla(x=1.75, y=.05, z=-.42, turn=-10, s=.95, **p); [box((.3, .62, .24), '#4A4656', None, (1.75+k*.17, -.5, .13), bev=.08) for k in (-1, 1)]; return g
@im
def sit3(): trio(); gsit(lf=30, rf=30, hu=8, ms=.5, es=1); cam(.3, -5.0, 1.5, .25, 0, 1.25)
@im
def sit_wide(): trio(); gsit(lf=30, rf=30, hu=8, ms=.5, es=1); cam(.8, -7.4, 2.4, .2, 0, 1.6)
@im
def elev_down(): liftset(7, .5, 1, gor=False, floor='#C9CFC4', pl=False, eo=1.1, mo=.4, br=-14, ex=-.8); box((3, .05, 3.5), '#8FD3FF', None, (-3.6, 1.05, 2), bev=0, emit=.4); light(480, .7); cam(.1, -3.2, 1.9, .3, 0, 1.95)
@im
def bot_later(): trio(es=1, mo=.35, hu=6, turn=10); cam(-.9, -3.0, 1.1, -.55, 0, .9)
@im
def bot_memo(): c = trio(es=0, hu=-14, ey=-1, ex=.2, eo=1.1, lf=62, lo=-18, rf=50, ro=-10, ms=.5); paper("짬뽕", .13, .44, .32, c.root, (.0, -.62, .62), (-12, 0, 0), '#CF2127'); cam(-.6, -2.7, 1.35, -.65, 0, .84)
@im
def cop_jj1(): office(); c = copiers(0, '짬뽕'); c[0].pose(paper=1, eo=.7); c[1].pose(ex=-.5); box((.8, .6, .4), '#F2C230', None, (-.5, -.6, .2), bev=.04); BabyPrinter(x=-.5, y=-.6, z=.4, turn=-16, s=.7, ex=-.8, ey=.8, eo=1.2); light(430, .6); cam(-.9, -3.5, 1.6, -.9, 0, 1.08)
@im
def cop_jj2(): office(); c = copiers(1, '짬뽕'); c[0].pose(paper=1); c[1].pose(paper=1, eo=.7); light(430, .6); cam(0, -3.7, 1.7, -.15, 0, 1.08)
@im
def baby_end(): office(); [Copier('짬뽕', x=x, y=1.2, paper=1, es=1, ms=.8) for x in (-1.3, 1.3)]; BabyPrinter(x=0, y=-.3, eo=.55, ex=-.8, ey=.5, br=-4, mo=.3, s=1.4); bowl(None, (.95, -.8, 0), 1.0); light(430, .65); cam(.1, -3.3, 1.2, .1, 0, .9)

# ---------- 내레이션 대본(v2_narr2.py)에 맞춰 새로 짠 그림 ----------
# 1. 로비
@im
def label(): lobby(); Courier(x=0, y=.1, lf=72, rf=72, lo=-4, ro=-4, box=1, hu=-16, ey=-1); tag('line', box((.5, .012, .03), '#FF2D2D', None, (-.0, -.79, .487), bev=0, emit=1)); light(); cam(.15, -2.75, .8, 0, -.5, .62, 42)
def gbench(x=2.3, y=1.9, **k):
    """로비 의자에 앉아 신문 보는 고릴라(밝히기 전까지 아무도 모른다)."""
    box((1.5, .5, .1), '#8A5A34', None, (x, y, .38), bev=.03); [box((.1, .4, .36), '#6B4327', None, (x+d, y, .18), bev=.02) for d in (-.6, .6)]; g = Gorilla(x=x, y=y-.02, z=-.16, turn=-8, s=.95, **{**Gorilla.NEWS, **k}); [box((.24, .5, .2), '#4A4656', None, (x+d, y-.3, .44), bev=.06) for d in (-.15, .15)]; return g
@im
def door_box():
    lobby(); mail(-3.2, 1.75); box((1.9, .1, 2.3), '#9ADBFF', None, (-.2, 2.52, 1.15), bev=.03, emit=.5)
    for k in (-1, 1): box((.95, .08, 2.25), '#6FA8C8', None, (-.2+k*1.3, 2.15, 1.13), (0, 0, k*55), bev=.03)
    sign("현실 아파트", .3, 2.2, .46, '#2A2E38', '#F2C230', None, (-.2, 2.35, 2.55)); gbench(2.9, 2.0); Courier(x=-.45, y=-.5, turn=8, lf=72, rf=72, lo=-4, ro=-4, box=1, eo=1.2); tag('g', ganshin((1.0, -.5, 0), -35, 'grin')); light(); cam(-.3, -5.5, 1.6, .3, 0, 1.2)
@im
def lobby_bot(): lobby(); mail(-3.0, 1.7); gbench(2.1, 2.0); Courier(x=0, lf=72, rf=72, lo=-4, ro=-4, box=1, turn=6, eo=1.1, br=-20, ms=-.6); tag('sw', ball(.06, '#8FD8FF', None, (.5, -.3, 1.5))).scale = (.8, .6, 1.4); light(); cam(.3, -4.3, 1.5, .1, 0, 1.03)
def intercom(lit, new, who):
    lobby(); box((3.9, .2, 2.3), '#8B95A8', None, (.2, 1.2, 1.5), bev=.1); box((2.0, .1, 1.5), K, None, (.95, 1.1, 1.62), bev=.06); box((1.84, .06, 1.34), '#9CC7D9', None, (.95, 1.06, 1.62), bev=.03, emit=.45)
    for i in range(7):
        z = 2.34-.25*i; n = 7-i; on = n in lit; cyl(.09, .08, '#FFD93B' if on else '#4A5160', None, (-.95, 1.06, z), (90, 0, 0), **({'emit': 1.6} if on else {})); text(str(n), .19, '#FFFFFF', None, (-1.28, 1.08, z))
        if n in new: tag(f'b{n}', cyl(.095, .09, '#FFD93B', None, (-.95, 1.05, z), (90, 0, 0), emit=1.6))
    [box((.9, .03, .03), '#5A6478', None, (.95, 1.08, .7-.06*i), bev=0) for i in range(3)]; h = tag('hand', empty(None, (-.95, .72, 2.34-.25*(7-new[0])))); box((.2, .5, .2), '#E9EDF2', h, bev=.07); box((.07, .2, .07), '#E9EDF2', h, (0, .26, 0), bev=.03); who(); light(330, .6); cam(-.35, -3.5, 1.6, .05, 0, 1.48)
@im
def ic_copier(): intercom([], [1], lambda: Copier(x=.95, y=1.0, z=1.0, s=.7, sy=.15, eo=.7, ms=.8, br=10))
@im
def ic_bulb(): intercom([1], [2], lambda: Bulb(x=.95, y=.95, z=1.5, eo=1, br=-6, ms=1, s=1.5))
@im
def ic_glass():
    def w():
        for i in range(6): box((.58, .05, .62), ('#9CC7D9', '#3A4468', '#D9C7A8', '#5A4A8C', '#FFD9E8', '#FFD9E8')[i], tag(f'c{i}', empty(None, (.33+.62*(i % 3), 1.02, 1.95-.66*(i//3)))), bev=.03, emit=.35)
        Copier(x=.33, y=.98, z=1.72, s=.31, sy=.15, ms=.8, br=10); Bulb(x=.95, y=.95, z=1.88, s=.7, ms=.8); Vac(x=1.57, y=.98, z=1.7, s=.44, sy=.3, ms=.8, br=8); Cctv(x=.33, y=.98, z=1.28, hy=-.25, s=.55); [Specs(n, x=.95+.62*i, y=.95, z=1.16, s=.33, ms=.8) for i, n in enumerate(('배고픈', '사랑'))]
    intercom([1, 2], [3, 4, 6], w)
FC = ('#C9D0DA', '#6FC3C8', '#D9B36A', '#5A6FB5', '#E3B23C', '#F08AB0', '#8FD3FF')
@im
def bot_building():
    """7층 아파트 바깥. 창문 불이 아래부터 켜진다."""
    box((40, 20, .1), '#8FBF7A', None, (0, 0, -.05), bev=0); box((40, 2.2, .02), '#8B95A8', None, (0, -1.4, .01), bev=0); box((50, .1, 24), '#7CC3EE', None, (0, 7, 8), bev=0, emit=.35); [tree(x, 1.6, s) for x, s in ((-3.2, 1.1), (3.1, 1.3), (-4.6, 1.4), (4.6, 1.0))]
    for x, z in ((-3.6, 4.2), (3.7, 3.7)): [ball(q, '#FFFFFF', None, (x+d, 5, z), emit=.4) for d, q in ((-.6, .35), (0, .55), (.6, .35))]
    box((2.9, 1.4, 3.56), '#EFE3CC', None, (0, 1, 1.78), bev=.05)
    for n in range(7):
        z = .25+.5*n; box((2.96, .05, .05), '#D3C3A4', None, (0, .29, z+.25), bev=0); text(str(n+1), .26, '#8A6A4C', None, (-1.2, .27, z)); [box((.52, .06, .34), '#3A4254', None, (x, .29, z), bev=.02) for x in ((-.62, .68, 1.13) if n == 0 else (-.62, .03, .68))[:2 if n == 0 else 3]]; w = tag(f'w{n}', empty(None, (0, .25, z))); [box((.5, .05, .32), FC[n], w, (x, 0, 0), bev=.02, emit=1.3) for x in ((-.62, .68) if n == 0 else (-.62, .03, .68))]; tag(f'n{n}', text(f"{n+1}층", .32, '#CF2127', None, (1.95, .2, z)))
    box((.5, .08, .44), '#6FA8C8', None, (.03, .28, .22), bev=.02); tag('sg', sign("현실 아파트", .3, 2.2, .44, '#2A2E38', '#F2C230', None, (0, .3, 3.82))); Courier(x=-.55, y=-.9, s=.42, turn=150, box=1, lf=72, rf=72, lo=-4, ro=-4, hu=18); Gorilla(x=1.45, y=-.25, s=.42, turn=-20, **Gorilla.NEWS); light(620, .75); cam(-1.0, -9.9, 1.3, .1, 0, 1.98)
@im
def elev_model():
    """책상 위 건물 모형. 층이 벌어지고 층마다 눈이 달렸다."""
    lobby('#F2E3C6'); box((1.9, .9, .1), '#8A5A34', None, (-.45, 0, .5), bev=.03); [box((.1, .7, .46), '#6B4327', None, (-.45+x, 0, .23), bev=.02) for x in (-.8, .8)]
    for n in range(7):
        e = tag(f'f{n}', empty(None, (-.45, 0, .7+.25*n))); box((1.15, .6, .2), FC[n], e, bev=.03); text(str(n+1), .15, '#22262E', e, (-.45, -.31, 0)); y = tag(f'e{n}', empty(e, (.12, -.32, 0))); b = ball(.085, '#FFFFFF', y); b.scale = (1.5, .3, 1); q = tag(f'q{n}', empty(y, (0, -.025, 0))); disc(.055, .03, K, q, (0, 0, 0)); ball(.014, '#FFFFFF', q, (.02, -.02, .02))
    tag('m1', sign("모형이에요", .2, 1.2, .36, '#CF2127', '#FFFFFF', None, (-1.68, .2, 1.95), (0, -5, 0))); g = tag('mini', empty(None, (-1.2, -.1, .8))); box((.14, .12, .16), '#E9EDF2', g, (0, 0, .1), bev=.04); box((.2, .15, .14), '#E9EDF2', g, (0, 0, .25), bev=.04); box((.16, .02, .08), '#10151E', g, (0, -.08, .25), bev=.01); [box((.025, .02, .04), '#8FE3FF', g, (k*.04, -.09, .25), bev=0, emit=2.5) for k in (-1, 1)]; box((.21, .17, .05), '#1F5FD0', g, (0, 0, .34), bev=.02); Courier(x=1.05, y=0, turn=-30, ex=-.6, eo=1.2, hu=4); light(); cam(-.1, -5.0, 1.6, -.1, 0, 1.5)
def plant(x, y): cyl(.3, .5, '#C65A2E', None, (x, y, .25), r2=.38); r = random.Random(3); [ball(r.uniform(.2, .34), r.choice(['#3F9A55', '#58B86B', '#2F7D45']), None, (x+r.uniform(-.34, .34), y+r.uniform(-.2, .2), .7+.1*i)) for i in range(9)]
@im
def bot_count(): lobby(); mail(-.3, 1.75); gbench(2.5, 2.0); tag('g', ganshin((-1.75, .35, 0), 40, 'grin')); plant(-1.6, -.25); Courier(x=.35, y=-.4, turn=14, lf=72, rf=72, lo=-4, ro=-4, box=1, hu=10, ey=.9, br=-10); light(); cam(.1, -5.0, 1.6, .0, 0, 1.2)
def cdoors(y=-2.3):
    """카메라 바로 앞의 엘리베이터 문 두 짝."""
    for k, n in ((-1, 'dl'), (1, 'dr')): e = tag(n, empty(None, (k*.75, y, 1.4))); box((1.5, .06, 3.4), '#B9C2CE', e, bev=.01); box((.05, .07, 3.4), '#8B95A8', e, (-k*.72, -.01, 0), bev=0); box((.5, .02, 2.6), '#C9D2DD', e, (k*.05, -.035, 0), bev=.01)
@im
def cab_push(): cabset(1, ex=-1); Gorilla(x=1.0, y=.6, turn=-14, s=.97, **Gorilla.NEWS); Courier(x=-.35, y=-.15, turn=40, lf=72, rf=72, lo=-4, ro=-4, box=1, es=1, ms=.8); cdoors(); cam(-.1, -5.0, 1.6, .05, 0, 1.38)
# 2. 1층
@im
def f1_elev(): liftset(1, .8, 1, floor='#9AA4B4'); Courier(x=-.35, y=-.3, turn=-10, lf=72, rf=72, lo=-4, ro=-4, box=1); [tag(f'p{i}', paper("각본", .2, .5, .6, None, (1.0+.52*i, -.5, .95), (0, 4*(i-1), 0), '#222222')) for i in range(3)]; light(460, .6); cam(0, -6.0, 1.6, 0, 0, 1.58)
@im
def bot_lines():
    office(); e = empty(None, (.6, .9, 1.62)); box((2.3, .06, 1.2), '#FFFFFF', e, bev=.03); box((2.42, .05, 1.32), '#1E5BD6', e, (0, .03, 0), bev=.03); box((.08, .03, .7), '#CF2127', e, (-.85, -.04, .13), bev=.01); [box((.08, .03, h), K, e, (x, -.04, .13-(.7-h)/2), bev=.01) for x, h in ((-.1, .4), (.35, .7), (.8, .88))]; [text(t, .2, '#222222', e, (x, -.04, -.42)) for t, x in (('?', -.85), ('1', -.1), ('2', .35), ('3', .8))]
    tag('ring', tube([(.15*math.cos(a), 0, .17*math.sin(a)) for a in [i*math.pi/10 for i in range(21)]], .022, '#CF2127', None, (.5, .82, 1.2))); tag('ok', tube([(.15*math.cos(a), 0, .17*math.sin(a)) for a in [i*math.pi/10 for i in range(21)]], .022, '#2FA45A', None, (.95, .82, 1.2)))
    Courier(x=-1.25, y=-.2, turn=20, rf=95, ro=26); [Copier(x=-.3+.6*i, y=-.2, s=.44, ms=.8, paper=0, t='1') for i in range(3)]; box((.8, .6, .3), '#F2C230', None, (1.62, -.2, .15), bev=.03); BabyPrinter('1', h=.34, x=1.62, y=-.25, z=.3, s=.66, br=-16, ms=-.3, turn=-10); light(430, .6); cam(.1, -5.2, 1.6, .1, 0, 1.18)
@im
def baby_ask():
    """간신의 회식. 다들 짜장이라 저도 같은 걸로요."""
    box((20, 12, .1), '#8A5A34', None, (0, 0, -.05), bev=0); box((20, .1, 5), '#E9C58E', None, (0, 1.9, 2.5), bev=0); box((20, .12, .9), '#B5322C', None, (0, 1.85, .45), bev=0); [box((.62, .05, .8), '#FFF8E6', None, (x, 1.8, 1.95), bev=.01) for x in (-2.1, 2.1)]; [text(t, .17, '#CF2127', None, (x, 1.75, 1.95)) for t, x in (('짜장', -2.1), ('짬뽕', 2.1))]
    box((4.4, .9, .1), '#6B4327', None, (0, -.55, .72), bev=.03); tag('m1', Man((-1.35, .25, 0), 10, top='#3E6FB0', shades=False, mouth='flat')); tag('m2', Man((1.35, .25, 0), -10, top='#58B86B', shades=False, mouth='flat')); tag('g', ganshin((0, .25, 0), 0, 'flat'))
    for i, x in enumerate((-1.35, 1.35, 0)): tag(f'b{i}', bowl(None, (x, -.6, .77), .8, '#2A1C14'))
    light(430, .6); cam(.1, -4.9, 1.9, 0, 0, 1.35)
# 3. 2층
@im
def cab_note(): cabset(1, ex=-.6); b = Courier(x=-.45, y=-.35, turn=12, lf=60, lo=-16, rf=40, ro=-10, hu=-12, ey=-1); tag('memo', paper("짬뽕", .12, .42, .32, b.root, (-.02, -.52, .66), (-10, 0, 0), '#CF2127')); Gorilla(x=.85, y=.5, turn=-14, s=.97, **Gorilla.NEWS); Parcel(x=-1.25, y=.35, turn=10, s=.75); cam(.0, -4.3, 1.6, -.05, 0, 1.32)
@im
def dent():
    liftset(2, .6, 1, gor=True, floor='#3A4468', pl=False, eo=1.3, mo=0, ms=0, br=0, ey=-1); b = Courier(dent=1, x=.6, y=.72, lf=72, rf=72, lo=-4, ro=-4, box=1, eo=1.4, mo=.5, br=-20); q = tag('pre', Parcel()); q.root.parent = b.root; q.pose(y=-.56, z=.34, s=.78)
    [tag(f'z{k*4+i}', tube([(.6+s*(.62+.1*k), -.15, .9+.16*k), (.6+s*(.86+.16*k), -.15, 1.0+.24*k)], .03, '#FFE27A', emit=2)) for i, s in enumerate((-1, 1)) for k in range(3)]; light(330, .55, amb=(.6, .68, 1)); cam(.9, -3.3, 1.35, .62, 0, 1.15)
@im
def bot_hide(): liftset(2, 1.7, .0, pl=False, floor='#3A4468', gor=False, ex=-1, ms=1); Gorilla(x=-1.75, y=.55, turn=14, s=.95, **Gorilla.NEWS); Courier(x=-.1, y=-.7, turn=4, ht=-26, ex=-1, lf=60, rf=60, lo=-12, ro=-12, ms=-.2, br=-12, mw=1.3); Parcel(x=-.1, y=-1.2, z=.34, turn=180, s=.78, dent=1); light(360, .58, amb=(.6, .68, 1)); cam(.0, -4.6, 1.5, 0, 0, 1.0)
@im
def bulb_none(): _fr(112, eo=1.45, br=-24, ey=-.4, roll=5); Courier(x=1.5, y=-.75, z=.45, turn=-38, ex=-.7, ey=.3, lf=84, lo=6); dim(); cam(.8, -3.2, 1.9, .75, 0, 1.72)
# 4. 3층
@im
def vac_ask3():
    """먼지 위에 누운 청소기와 간신."""
    liv(); dust(8, 60, -3.6, 3.6, -.2, 1.9, .5); dust(31, 46, -2.0, 2.0, -.5, .6, .62, .35, .55); tag('g', ganshin(mouth='flat')).lie((.55, -.35, .9), 90); Vac(x=1.35, y=-.35, z=.55, tilt=58, turn=-10, s=.95, ey=1, eo=.6, br=-14); light(); cam(.1, -4.2, 2.3, .05, 0, .95)
@im
def vac_buried():
    liv(); dust(8, 60, -3.6, 3.6, -.9, 1.9, .5); dust(5, 34, -1.6, 1.6, .5, 1.2, 1.7, .4, .7); Vac(x=0, y=-.2, z=.3, tilt=10, eo=.6, ey=1, br=-16); tag('fall', dust(12, 30, -1.1, 1.1, -.75, -.35, .75, .28, .46)+dust(15, 16, -.75, .75, -.55, -.1, 1.35, .28, .42)+dust(16, 7, -.4, .4, -.4, -.1, 1.7, .25, .36)); light(); cam(.2, -4.1, 1.5, 0, 0, 1.0)
def shiny(x, y, r=.95): return tag('shiny', cyl(r, .02, '#F2A65A', None, (x, y, .02), rough=.15))
@im
def vac_clean():
    liv(); shiny(0, -.6, 1.15); dust(8, 40, -3.6, 3.6, .7, 1.9, .5); dust(9, 26, -3.0, -1.35, -1.0, .7, .5); dust(10, 26, 1.35, 3.0, -1.0, .7, .5); tag('suck', dust(21, 46, -1.15, 1.15, -1.2, .2, .62, .24, .42)); Vac(x=0, y=-.3, z=.0, tilt=12, eo=1.45, ey=-.7, br=-16, mo=.6, ms=1, s=1.1)
    [(lambda e: [box((.05, .02, .24), '#FFFFFF', e, (0, 0, 0), (0, a, 0), bev=.01, emit=2) for a in (0, 90)])(tag(f's{i}', empty(None, (x, -1.1, z)))) for i, (x, z) in enumerate(((.8, .5), (-.85, .62), (.62, 1.1)))]; light(); cam(.2, -4.3, 1.9, 0, -.2, .75)
@im
def bot_flat3():
    liv(); dust(8, 50, -3.6, 3.6, .6, 1.9, .5); dust(9, 20, -3.2, -1.7, -1.0, .6, .5); shiny(-.1, -.75, 1.15); tag('sw', dust(23, 44, -1.2, 1.0, -1.25, -.45, .5, .2, .36)); b = Courier(x=-.55, y=-.2, turn=10, hu=-8, ex=.4, ey=-.5, rf=50, ro=10, lf=40); e = tag('broom', empty(b.root, (.42, -.5, .78))); cyl(.03, 1.2, '#8A5A34', e, (0, 0, -.1)); box((.5, .16, .12), '#CF2127', e, (0, 0, -.68), bev=.03); box((.48, .12, .14), '#F2D27A', e, (0, 0, -.78), bev=.02); Vac(x=1.45, y=-.1, z=.0, tilt=10, turn=-24, ex=-.8, eo=1, br=-10, ms=.5); light(); cam(.2, -4.6, 1.7, .2, 0, .98)
@im
def dust_blast(): liv(); dust(8, 40, -3.6, 3.6, .5, 1.9, .45); tag('fly', dust(25, 30, -2.6, 2.6, -1.0, .2, .45, .18, .34)); Vac(x=1.55, y=-.5, z=.0, turn=-40, tilt=10, es=1, mo=.7, ms=1); Courier(x=-.9, y=-.3, turn=24, hu=8, lf=50, lo=70, rf=50, ro=70, eo=1.4, mo=.6, br=-20); light(); cam(.2, -5.2, 1.6, .15, 0, 1.08)
# 5. 4층
@im
def mon_dent():
    """여섯 화면이 차례로 켜지며 상자가 끼는 장면을 되풀이한다."""
    box((20, 12, .1), '#2C3350', None, (0, 0, -.05), bev=0); box((20, .1, 6), '#1E2540', None, (0, 2.4, 3), bev=0)
    for i in range(6):
        x, z = -2.35+1.5*(i % 3), (2.32, 1.2)[i//3]; box((1.42, .12, 1.04), K, None, (x, 2.2, z), bev=.05); e = tag(f'm{i}', empty(None, (x, 2.12, z))); box((1.3, .05, .92), '#3A6EA5', e, bev=.02, emit=.5); [tag(f'{n}{i}', box((.3, .06, .8), '#C9D0DA', e, (s*.5, -.05, -.02), bev=.01)) for n, s in (('L', -1), ('R', 1))]; q = tag(f'B{i}', empty(e, (0, -.06, -.16))); box((.5, .06, .42), BOXC, q, bev=.03); box((.08, .07, .43), '#E9CF9A', q, bev=0); tag(f'!{i}', text("뻑!", .24, '#FFE27A', e, (.1, -.12, .28), (90, -8, 0), emit=1)); text(str(i+1), .16, '#FFFFFF', e, (-.56, -.12, .36), emit=1)
    Cctv(x=2.5, y=2.3, z=2.75, hy=-1.0, hz=-.2, ht=-20, hu=-14, eo=.6, br=8); Courier(x=1.95, y=-.2, turn=-34, dust=1, box=1, dent=1, lf=72, rf=72, lo=-4, ro=-4, br=-22, ms=-.6, eo=1.1); light(360, .55); cam(.1, -5.4, 1.7, .05, 0, 1.5)
@im
def sub_screen():
    ctrl(); box((3.7, .12, 2.0), K, None, (-.35, 1.9, 1.75), bev=.06); box((3.5, .06, 1.82), '#F4F6FA', None, (-.35, 1.83, 1.75), bev=.03, emit=.35); j = tag('join', empty(None, (-.7, 1.78, 1.8))); box((2.5, .08, 1.45), '#CF2127', j, bev=.12); text("가입", .8, '#FFFFFF', j, (0, -.06, 0)); q = tag('quit', empty(None, (1.12, 1.78, 1.12))); box((.17, .06, .08), '#B9C2CE', q, bev=.02); text("해지", .05, '#222222', q, (0, -.04, 0))
    Cctv(x=2.15, y=2.3, z=2.35, hy=-1.3, hz=-.15, ht=-34, ex=-.7, br=12, ms=.8); tag('ring', tube([(.17*math.cos(a), 0, .13*math.sin(a)) for a in [i*math.pi/10 for i in range(21)]], .012, '#1E5BD6', None, (1.12, 1.72, 1.12))); light(330, .5); cam(.1, -4.0, 1.75, .0, 0, 1.68)
@im
def bot_bars():
    ctrl(); box((3.1, .12, 1.9), K, None, (.7, 1.5, 1.72), bev=.06); box((2.92, .06, 1.72), '#FFFDF3', None, (.7, 1.43, 1.72), bev=.03, emit=.3); text("연금 가입한 사람", .17, '#1E5BD6', None, (.7, 1.38, 2.44))
    for i, (x, v, c) in enumerate(((.0, .37, '#8B95A8'), (1.4, .86, '#CF2127'))): e = tag(f'bar{i}', empty(None, (x, 1.37, 1.12))); box((.6, .08, v*1.1), c, e, (0, 0, v*.55), bev=.02); tag(f'num{i}', text(f"{int(v*100)}%", .26, '#222222', None, (x, 1.34, 1.12+v*1.1+.15)))
    text("신청해야 가입", .17, '#222222', None, (.0, 1.38, .98)); tag('auto', text("가만있으면 가입", .17, '#CF2127', None, (1.4, 1.38, .98))); Courier(x=-1.3, y=-.1, turn=22, dust=1, rf=92, ro=14); light(360, .5); cam(.1, -4.9, 1.6, .05, 0, 1.38)
@im
def bot_who(): ctrl(); Cctv(x=1.1, y=2.3, z=2.0, hy=-1.7, hz=-.05, ht=-26, hu=-8, eo=1.3, ex=-.4, ey=-.3, br=-10); Courier(x=-.7, y=-.3, turn=24, ht=10, dust=1, ex=.5, ey=.7, hu=10, rf=118, ro=6); light(360, .5); cam(-.0, -4.0, 1.4, .15, 0, 1.32)
@im
def cctv_coil(): ctrl(); Cctv(x=-1.1, y=2.3, z=1.75, hy=-1.0, hz=.0, hx=1.9, ht=-60, hr=0, coil=3, eo=1.3, ex=-1, br=-16, ms=-.5); light(360, .55); cam(.1, -3.5, 1.85, .0, 0, 1.68)
@im
def sticker(): ctrl(); box((1.5, .1, 1.3), '#8B95A8', None, (.5, 1.9, 1.7), bev=.05); Cctv(x=.5, y=1.85, z=2.1, hy=-.9, hx=1.25, hz=.2, ht=-70, eo=1.3, br=-20, ex=-1, ey=-.5, s=.9); tag('st', paper("대충 여기", .25, 1.25, .42, None, (.42, 1.78, 1.5), (0, -6, 0), '#222222', '#F2C230')); Courier(x=-1.0, y=-.1, turn=26, dust=1, rf=92, ro=8, ex=.5); light(360, .5); cam(.2, -4.3, 1.6, .1, 0, 1.42)
# 6. 5층
@im
def mir_no(): mset(0, .5, eo=.9, br=-8, ms=.2, arms=1); tag('pl', plate(loc=(0, .3, 2.05), s=1.1)); tag('gl', box((.16, .01, 1.5), '#FFFFFF', None, (-.45, .53, 1.35), (0, 24, 0), bev=0, emit=.5)); light(420, .6); cam(.15, -3.9, 1.9, 0, 0, 1.82)
def _ref(dust=1, dent=0, cx=0, **p):
    """거울 앞 로봇과 거울 속 로봇. 거울 속은 좌우가 바뀐다."""
    mset(.45, .8, eo=.45, br=-4, arms=0); m = Courier(x=.42, y=1.62, turn=-16, dust=dust, dent=dent, **p); q = {**p, **{a: p.get(b, d) for a, b, d in (('lf', 'rf', 0), ('lo', 'ro', 8), ('rf', 'lf', 0), ('ro', 'lo', 8))}, 'ht': -p.get('ht', 0), 'hr': -p.get('hr', 0), 'ex': -p.get('ex', 0)}; r = Courier(x=-1.05, y=-.7, turn=148, dust=dust, dent=dent, **q); tag('in', m); tag('out', r); light(420, .6); return m, r
@im
def mir_look(): _ref(eo=1.2, ms=-.2); cam(-.25, -5.0, 1.7, -.05, 0, 1.32)
@im
def mir_scary(): _ref(eo=.7, ms=-.7, br=16, rf=88, ro=4); cam(.1, -4.4, 1.6, .05, 0, 1.3)
@im
def mir_hand(): _ref(rf=10, ro=150, eo=1.35); cam(-.25, -4.9, 1.7, -.05, 0, 1.38)
@im
def mir_wipe(): _ref(2, rf=150, ro=-26, eo=1.2, br=-22, ms=-.3); cam(.15, -4.4, 1.6, .05, 0, 1.3)
@im
def mir_sorry(): _ref(2, box=1, dent=1, lf=72, rf=72, lo=-4, ro=-4, eo=.8, hu=-16, br=-24, ms=-.3); tag('g', ganshin((1.75, -.55, 0), -24, 'grin')); cam(.15, -5.1, 1.6, .25, 0, 1.35)
# 7. 6층
def face_wear(c, k): """로봇 얼굴에 쓴 안경."""; return specs(k, c.head, (0, -.37, .36), .62)
@im
def shop_hungry(): shop(); shelf(.7); glasses3(y=.6); Courier(x=.35, y=-1.1, turn=-4, hu=2, eo=1.2); light(430, .65); cam(.1, -4.7, 1.6, .05, 0, 1.22)
@im
def st_chicken(): street('chicken'); c = Courier(x=0, y=-1.1, turn=4, hu=8, eo=0, ms=1, lf=30, lo=50, rf=30, ro=50); face_wear(c, '배고픈'); tag('dr', [drum(None, (-2.5+.5*i, -.3-.35*(i % 3), .22), (80, 40*i, 0), .8) for i in range(11)]); light(430, .7); cam(.1, -6.0, 1.6, .05, 0, 1.45)
@im
def st_mon(): street('mon'); [tag(f'd{i}', dog(.55+.95*i, -1.1+.3*(i % 2), 1.15-.1*i, -24, ('#B9A27E', '#8A93A5', '#D9C7A8')[i])) for i in range(3)]; c = Courier(x=-1.0, y=-1.2, turn=-20, hu=-14, eo=0, ms=-1, lo=2, ro=2); face_wear(c, '월요일'); light(260, .6, (1, 1, 1), (.8, .85, .95)); cam(.1, -5.9, 1.5, .1, 0, 1.3)
@im
def st_love(): street('love'); Trash(x=.95, y=-1.1, wk=1, ms=1.2, s=1.1, turn=-14); tag('pt', petals(46, 3, (-2.0, .8))); c = Courier(x=-.85, y=-1.2, turn=24, hr=-8, eo=0, ms=1.1, rf=10, ro=140, lf=10); face_wear(c, '사랑'); light(430, .7, (1, .92, .95)); cam(.1, -5.6, 1.5, .05, 0, 1.25)
@im
def shop_all(): shop(); shelf(.3); glasses3(y=.2); light(430, .65); cam(.2, -4.6, 1.8, 0, 0, 1.45)
@im
def bot_off6(): shop(); shelf(.9); glasses3(y=.8); Courier(x=0, y=-1.0, eo=.9, ms=.1, lf=40, lo=30, rf=40, ro=30); light(430, .65); cam(0, -4.7, 1.6, 0, 0, 1.28)
@im
def st_boxes():
    """집, 나무, 구름이 차례로 택배로 바뀐다."""
    box((24, 12, .1), '#D9C7A8', None, (0, 0, -.05), bev=0); box((24, .1, 9), '#9ADBFF', None, (0, 4, 4), bev=0, emit=.4)
    def grp(f): q = set(bpy.data.objects); f(); return [o for o in set(bpy.data.objects)-q if o.parent is None]
    tag('h0', grp(lambda: [bldg(x, c, t, h=2.3, bg=b) for x, c, t, b in ((-2.3, '#F7E3B5', '약국', '#58B86B'), (.3, '#F2B27A', '은행', '#1E5BD6'), (2.7, '#E7D9BE', '분식', '#CF2127'))])); tag('h1', [Parcel(x=x, y=2.1, s=s) for x, s in ((-2.3, 2.1), (.3, 2.3), (2.7, 2.1))])
    tag('t0', grp(lambda: [tree(x, .7, .95) for x in (-1.45, 2.0)])); [cyl(.075, .8, '#8A5A34', None, (x, .7, .4)) for x in (-1.45, 2.0)]; tag('t1', [Parcel(x=x, y=.7, z=.75, s=.9, turn=12) for x in (-1.45, 2.0)])
    C_ = ((-2.2, 2.75), (.5, 2.95), (2.6, 2.7)); tag('c0', grp(lambda: [ball(q, '#FFFFFF', None, (x+d, 1.2, z), emit=.4) for x, z in C_ for d, q in ((-.34, .2), (0, .32), (.34, .2))])); tag('c1', [Parcel(x=x, y=1.2, z=z-.2, s=.62, roll=8, label=False) for x, z in C_])
    Courier(x=.1, y=-1.1, turn=170, lf=10, lo=34, rf=10, ro=34); light(430, .7); cam(.1, -6.4, 1.6, .05, 0, 1.62)
@im
def shop_notme(): shop(); shelf(.7); glasses3(y=.6, eo=1, ms=-.1); c = Courier(x=.5, y=-1.0, turn=-4, eo=1.3, br=-10); tag('wear', face_wear(c, '택배')); light(430, .65); cam(.1, -4.9, 1.7, .0, 0, 1.3)
@im
def bot_touch(): shop(); c = Courier(x=0, y=-.6, turn=0, eo=0, br=-22, lf=120, lo=-24, rf=120, ro=-24, hr=-6); tag('wear', face_wear(c, '택배')); light(430, .65); cam(0, -3.1, 1.3, 0, 0, 1.15)
@im
def all_look(): shop(); shelf(.9); glasses3(y=.8, ex=1, ey=.1, eo=1.3, br=-14, ms=-.2); Courier(x=-.55, y=-.9, turn=6, eo=1.3, ex=.9, br=-16, ht=24); Gorilla(x=2.15, y=-.3, turn=-16, **{**Gorilla.NEWS, 'lf': 66, 'rf': 66}); light(430, .65); cam(-.1, -5.0, 1.6, .2, 0, 1.3)
@im
def gor_hi(): shop(); shelf(1.1); glasses3(y=1.0, ex=.5, es=1, ms=1); Gorilla(x=.75, y=-.4, turn=-10, rf=10, ro=150, rb=8, lf=12, es=1, ms=1.1); Courier(x=-.95, y=-.7, turn=60, ht=10, eo=1.5, mo=.4, br=-20, ex=.4, hu=8); light(430, .65); cam(-.1, -5.0, 1.6, .05, 0, 1.35)
@im
def replay():
    """다시 보기: 지나온 네 장면의 모형. 고릴라마다 빨간 동그라미."""
    dark = '#15171B'; box((20, .1, 12), dark, None, (0, 1.5, 2), bev=0); box((20, 12, .1), dark, None, (0, 0, -1.2), bev=0)
    for i, (t, wl, fl, gx, cx, box_) in enumerate((('로비', '#E7D9BE', '#B98B5E', 1.0, -.7, 1), ('1층', '#D9C08A', '#7A3A3A', .85, -.55, 1), ('2층', '#8A94C0', '#3A4468', -1.0, .5, 1), ('3층', '#D9C7A8', '#B5723A', 1.0, -.6, 0))):
        e = tag(f'c{i}', empty(None, (-1.33+2.66*(i % 2), .3, 1.5-1.42*(i//2)))); e.scale = (.62,)*3; box((4.1, .1, 2.12), wl, e, (0, .9, 1.02), bev=0); box((4.1, 1.5, .08), fl, e, (0, .2, -.04), bev=0); box((1.0, .05, .36), '#2A2E38', e, (-1.45, .82, 1.8), bev=.03); text(t, .28, '#FFD24A', e, (-1.45, .76, 1.8), emit=.5); g = Gorilla(x=gx, y=.45, turn=-6, s=.84, **Gorilla.NEWS); c = Courier(x=cx, y=.0, turn=-20 if gx < 0 else 16, **(dict(box=1, lf=72, rf=72, lo=-4, ro=-4, dent=int(i > 1)) if box_ else {})); g.root.parent = e; c.root.parent = e; tag(f'r{i}', tube([(.66*math.cos(a), 0, .74*math.sin(a)) for a in [k*math.pi/16 for k in range(33)]], .06, '#FF2D2D', e, (gx, -.5, 1.1), emit=1.5))
    light(430, .8); cam(0, -6.6, 1.5, 0, 0, 1.36)
@im
def bot_exp():
    """공 패스를 세는 사이 고릴라가 지나간다."""
    box((20, 12, .1), '#C98F4E', None, (0, 0, -.05), bev=0); box((20, .1, 6), '#D5DBE5', None, (0, 2.4, 3), bev=0); box((20, .12, .7), '#3E6FB0', None, (0, 2.35, .35), bev=0)
    for i, (x, y, u, c) in enumerate(((-1.9, -.1, 50, '#FFFFFF'), (1.9, -.1, -50, '#FFFFFF'), (-1.1, 1.2, 20, '#22252B'), (1.1, 1.2, -20, '#22252B'))): tag(f'm{i}', Man((x, y, 0), u, top=c, legs='#3A4254', shades=False))
    tag('ball', ball(.17, '#F28A2E', None, (0, -.2, 1))); tag('ball2', ball(.15, '#F2C230', None, (0, 1.1, 1))); Gorilla(x=0, y=.55, turn=-4, lf=20, rf=20, lo=14, ro=14, ms=.6, es=1); light(430, .65); cam(.1, -5.8, 1.7, .0, 0, 1.4)
@im
def note_me(): shop(); notebook(None, (.0, -.2, 1.3), (-8, 0, 2), ["1층 복사기", "2층 냉장고 불", "3층 청소기", "4층 CCTV", "6층 안경", "나"], 1.75, hi="나"); a = tag('pen', empty(None, (.3, -.55, .62), (0, -40, 0))); cyl(.04, .75, '#F2C230', a, (0, 0, -.42)); cyl(.04, .12, '#FFE9C8', a, (0, 0, .01), r2=.005); light(430, .65); cam(.25, -3.6, 1.35, .1, 0, 1.17)
# 8. 7층
@im
def cab_first():
    cabset(7, eo=1, br=0, ms=.8); Gorilla(x=.8, y=.3, turn=-10, s=.97, lf=60, rf=60, lo=-14, ro=-14, lb=30, rb=30, es=1, ms=.8); Courier(x=-.65, y=-.1, turn=8, hu=12, ey=.9, ex=.3, lf=72, rf=72, lo=-4, ro=-4, box=1, dent=1, es=1, ms=.6)
    for i in range(5): tag(f'p{i}', plate(loc=((-1.35, -1.3, .1, 1.4, 1.45)[i], -1.15, (1.98, 1.66, 1.78, 2.0, 1.68)[i]), s=.5))
    cam(0, -5.1, 1.6, .05, 0, 1.5)
@im
def f7_roof(): roof(); Courier(x=-.7, y=-.9, turn=172, lf=72, rf=72, lo=-4, ro=-4, box=1, dent=1); Gorilla(x=.6, y=-.9, turn=184, lf=6, rf=6); cdoors(-4.7); light(520, .8); cam(-.1, -6.6, 1.7, -.05, 0, 1.45)
@im
def cat_chase(): roof(); Cat(x=.2, y=-.3, turn=-60, pw=.6, hu=-8, eo=1.3, ex=-.6, ey=-.7, ms=.8, s=1.15, tail=-20); e = tag('cap', empty(None, (-.95, -.75, .15))); cyl(.15, .06, '#CF2127', e, (0, 0, 0), (90, 0, 0)); [box((.05, .07, .05), '#9A161C', e, (.15*math.cos(a), 0, .15*math.sin(a)), (0, -math.degrees(a), 0), bev=.01) for a in [i*math.pi/5 for i in range(10)]]; disc(.1, .08, '#FFFFFF', e, (0, 0, 0)); light(520, .8); cam(.1, -5.0, 1.6, .05, 0, 1.0)
@im
def trophy_up():
    roof(); tag('shut', Parcel(x=.1, y=.2, dent=1)); tag('open', Parcel(x=.1, y=.2, open=1, dent=1)); tag('tr', trophy(None, (.1, -.05, .78), (0, 4, 0), 1.0)); Cat(x=1.0, y=-.3, turn=-40, ex=-.7, ey=.7, eo=1.2, s=1.05); Courier(x=-1.05, y=0, turn=36, eo=1.4, mo=.5, rf=60, ro=20, ex=.5); light(480, .7); cam(0, -5.2, 1.5, .05, 0, 1.2)
@im
def trophy_edge(): box((40, .1, 24), '#8FD3FF', None, (0, 12, 2), bev=0, emit=.55); box((5, 5, .5), '#C9CFC4', None, (-2.0, 1, .3), bev=.03); [box((.9, 1.2, h), c, None, (x, 8, h/2-3), bev=0) for x, h, c in ((1.2, 3.2, '#E7D9BE'), (2.3, 2.6, '#F2B27A'), (3.5, 3.5, '#9FC3D6'), (4.7, 2.8, '#E7D9BE'))]; Cat(x=-.75, y=-.3, z=.55, turn=54, pw=.95, eo=.5, ex=.5, s=1.15); tag('tr', trophy(None, (.0, -.5, .55), (0, 0, 0), .9)); light(520, .8); cam(.2, -4.8, 1.6, .05, 0, 1.12)
@im
def cat_box(): roof(); Parcel(x=0, y=0, open=1, dent=1, s=1.25, label=True); Cat(x=.1, y=.0, z=.42, body=0, hu=-4, es=1, ms=1, s=1.15, hr=6, ht=4); light(520, .8); cam(.2, -4.2, 1.8, .03, 0, 1.0)
@im
def fall6(): facade(6, '#FFD9E8'); [Specs(n, x=x, y=.05, z=z, s=.86, mo=.9, eo=1.4, ex=.3, ey=.2, br=-14) for n, x, z in (('배고픈', -.58, .52), ('월요일', .58, .62), ('사랑', 0, 1.3))]; tag('tr', trophy(None, (.95, -.8, 1.2), (10, 38, 0), .8)); light(430, .65); cam(.15, -4.7, 1.4, .1, 0, 1.35)
@im
def fall4(): facade(4, '#C9D0DA'); Cctv(x=-.6, y=1.6, z=1.3, hy=-2.0, hz=.1, hx=.2, ht=24, mo=.9, eo=1.4, ex=.6, ey=.0, br=-10); tag('tr', trophy(None, (.95, -.9, 1.1), (0, 130, 0), .8)); light(430, .65); dlight(-.2, -.6, 1.6, 12, (1, 1, 1)); cam(-.1, -4.7, 1.4, .1, 0, 1.35)
def road(hole=None): box((24, .1, 9), '#9ADBFF', None, (0, 6, 4), bev=0, emit=.4); box((24, 6, .1), '#D9C7A8', None, (0, 3, -.05), bev=0); box((24, 6, .1), '#8B95A8', None, (0, -3, -.06), bev=0); [bldg(-3.6+2.2*i, c, t, bg=b) for i, (c, t, b) in enumerate((('#F7E3B5', '세탁소', '#1E5BD6'), ('#F2B27A', '분식', '#CF2127'), ('#E7D9BE', '현실아파트', '#2A2E38'), ('#9FC3D6', '문구점', '#58B86B')))]
@im
def gan_pick(): road(); tag('g', ganshin((0, -.6, 0), 4, 'grin')); tag('tr', trophy(None, (0, -.6, 2.2), (0, 0, 0), .75)); light(460, .7); cam(-.1, -6.0, 1.6, .05, 0, 1.55)
@im
def gan_walk(): road(); cyl(.52, .03, K, None, (1.45, -.9, .01)); cyl(.6, .02, '#5A6068', None, (1.45, -.9, .0)); cyl(.5, .07, '#5A6068', None, (2.5, -.7, .05)); tag('g', ganshin((-1.2, -.8, 0), 52, 'grin')); tag('tr', trophy(None, (.18, -1.15, 2.0), (0, 0, 0), .6)); light(460, .7); cam(.2, -6.0, 1.7, .1, 0, 1.45)
@im
def gan_hole(): road(); cyl(.62, .03, K, None, (.1, -.9, .01)); cyl(.72, .02, '#5A6068', None, (.1, -.9, .0)); cyl(.55, .07, '#5A6068', None, (1.35, -.7, .05)); tag('g', ganshin((.1, -.9, 0), 10, 'sad')); h = tag('hand', empty(None, (.1, -.9, 0))); trophy(h, (0, 0, .55), (0, 0, 0), .75); box((.2, .22, .5), '#CF2127', h, (-.08, .05, .2), bev=.05); box((.2, .2, .18), SKIN, h, (-.08, 0, .5), bev=.04); tag('b1', sign("지하 1층", .24, 1.2, .42, '#1E5BD6', '#FFFFFF', None, (-1.15, -.9, 1.1), (0, -4, 0))); cyl(.03, .9, '#8B95A8', tag('pole', empty(None, (-1.15, -.85, .45)))); light(460, .7); cam(.1, -4.8, 2.0, .05, 0, .95)
@im
def roof_ask():
    """일곱 계단. 셋째 칸에 꼭대기 깃발을 꽂고 앉아 버린다."""
    roof(); [tag(f's{i}', box((.56, .9, .24*(i+1)), FC[i], None, (-1.75+.56*i, .3, .12*(i+1)), bev=.02)) for i in range(7)]; Courier(x=-.63, y=.2, z=.72, s=.6, turn=6, es=1, ms=1); f = tag('flag', empty(None, (-.42, .45, .72))); cyl(.02, 1.5, '#8A5A34', f, (0, 0, .75)); box((.72, .03, .34), '#CF2127', f, (.37, 0, 1.3), bev=.01); text("꼭대기", .19, '#FFFFFF', f, (.37, -.025, 1.3)); Cat(x=1.61, y=.2, z=1.68, s=.55, turn=-30, eo=.7, ex=-.6, ey=-.8, hu=-10); light(520, .8); cam(.0, -5.6, 1.6, .0, 0, 1.38)
@im
def bot_call():
    c = trio(es=1, rf=150, ro=-16, ht=10); p = empty(c.head, (.47, -.06, .3), (0, 8, 0)); box((.07, .22, .44), '#22252B', p, bev=.03); gsit(lf=30, rf=30, ht=-20, ex=-.8); [tag(f'b{i}', bowl(None, (-.4+1.0*i, -.3, 1.85), .75)) for i in range(2)]; cam(.3, -5.3, 1.5, .25, 0, 1.3)
@im
def gor_hand(): c = trio(es=0, eo=1.3, ht=42, ex=.7, rf=150, ro=-16); p = empty(c.head, (.47, -.06, .3), (0, 8, 0)); box((.07, .22, .44), '#22252B', p, bev=.03); gsit(lf=20, rf=10, ro=158, rb=4, eo=1.2, ex=-.8, ey=.2, br=-16, ms=.5); [tag(f'b{i}', bowl(None, (-.4+.95*i, -.3, 1.85), .7)) for i in range(3)]; cam(.3, -5.3, 1.5, .35, 0, 1.3)
@im
def jj_arrive(): office(); [Copier(x=x, y=.9, ex=e, eo=1.2, br=-12) for x, e in ((-1.6, .9), (1.6, -.9))]; tag('bowl', bowl(None, (.5, -.95, .28), 1.1)); box((2.3, .8, .24), '#F2C230', None, (.05, -.95, .14), bev=.05); box((1.3, .9, .3), '#F2C230', None, (-.35, .05, .15), bev=.05); BabyPrinter(x=-.35, y=.0, z=.3, ey=-.7, eo=1.5, mo=.35, br=-18, s=1.4, lf=40, rf=40, lo=30, ro=30); light(430, .65); cam(.2, -4.9, 1.9, 0, 0, .95)
@im
def jj_burst():
    office(); [Copier(x=x, y=.9, ex=e, eo=1.4, br=-20) for x, e in ((-1.6, .9), (1.6, -.9))]; BabyPrinter('짬뽕', c='#CF2127', h=.4, x=0, y=.1, z=.45, es=1, mo=.9, mw=1.3, s=1.25, lf=20, rf=20, lo=140, ro=140, paper=1); box((1.4, 1.0, .45), '#F2C230', None, (0, .15, .23), bev=.05)
    r = random.Random(3); tag('pp', [paper("짬뽕", .24, .62, .44, None, (r.uniform(-2.1, 2.1), r.uniform(.2, .48), r.uniform(.5, 2.4)), (r.uniform(-20, 20), r.uniform(-30, 30), r.uniform(-20, 20)), '#CF2127') for i in range(30)]); light(430, .65); cam(.1, -5.2, 1.9, 0, 0, 1.2)

KEYS = list(SHOTS)
def num(k): return KEYS.index(k)+1
def main():
    o = dict(a.split('=') for a in sys.argv[2:]); d = sys.argv[1]; ks = o['only'].split(',') if 'only' in o else KEYS; a, n = map(int, o.get('part', '0/1').split('/')); os.makedirs(d, exist_ok=True)
    for k in ks[a::n]:
        f = os.path.abspath(f'{d}/{k}.png')
        if os.path.exists(f): continue
        reset(); setup(int(o.get('w', 960)), int(o.get('h', 540)), int(o.get('spp', 6)))
        try: SHOTS[k]()
        except Exception as e: import traceback; print('ERR', k, repr(e), traceback.format_exc()[-400:], flush=True); continue
        bpy.context.scene.render.filepath = f; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
