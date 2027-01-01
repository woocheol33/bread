"""1편 v2 '계획표가 주인을 반품하러 왔다': 물건 캐릭터, 세트, 스토리보드 그림.
  GT=1 python v2_ep1.py <폴더> [only=1,5-9 | name=run,fold] [w=960 h=540 spp=6]   그림 뽑기
  python v2_ep1.py list                                                          번호와 이름 보기
캐릭터는 모두 Prop. c.pose(lf=90, mo=1, br=20) 처럼 숫자로 자세를 바꾸고,
c.act([(0, {...}), (.5, {...}, 'back')], talk=[(0, 1)], walk=[...]) 는 anim.py 엔진에 넣을 f(t) 를 준다.
공통 값: x y z turn(몸 방향) bow(앞으로 숙임) roll(옆 기울임) sq(찌그러짐)
  eo 눈 뜸(0 감음~1.3 놀람) ex ey 시선(-1~1) br 눈썹(+ 화남, - 슬픔) bh 눈썹 높이 mc 입꼬리(-1~1) mo 입 벌림(0~1.5) tear 눈물(0/1)
  lf lo lb / rf ro rb 팔 앞·옆·굽힘(각도)  st 걸음(-1~1)  gl gr 왼·오른 다리 각도(-82 = 주저앉기)  k 크기 배율(뽁/두둥)
c.p 에 지금 자세가 남아 있어 다음 컷의 act 를 거기서 이어 시작하면 포즈가 끊기지 않는다."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
INK = '#17181C'; CREAM = '#FFF6E0'
NAMES, FNS, STATE = [], {}, [False]
def im(f): NAMES.append(f.__name__); FNS[f.__name__] = f; return f

# ───────────── 얼굴 ─────────────
class Face:
    """앞(-Y)을 보는 얼굴. 눈 2, 눈썹 2, 입(숫자로 모양이 변하는 곡선), 눈물."""
    N = 16
    def __init__(s, par, loc=(0, 0, 0), k=1, gap=.2, r=.12, eye='#FFFFFF', bag=None, mouth=True, brow=True):
        s.e = empty(par, loc); s.e.scale = (k,)*3; s.r, s.gap, s.mouth, s.off = r, gap, mouth, False; s.eyes = []
        for x in (-1, 1):
            a = empty(s.e, (x*gap, 0, 0)); cyl(r*1.14, .02, INK, a, (0, -.005, 0), (90, 0, 0)); cyl(r, .02, eye, a, (0, -.014, 0), (90, 0, 0))
            p = empty(a, (0, -.028, 0)); cyl(r*.52, .012, INK, p, (0, 0, 0), (90, 0, 0)); cyl(r*.17, .012, '#FFFFFF', p, (-r*.18, -.006, r*.2), (90, 0, 0))
            c = box((r*2.1, .03, .04), INK, s.e, (x*gap, -.02, -.02), bev=.012); b = box((r*2, .04, .055), INK, s.e, (x*gap, -.03, r*1.6), bev=.015) if brow else None
            t = ball(r*.42, '#6FC7FF', s.e, (x*(gap+r*.4), -.05, -r*1.5)); t.scale = (.8, .6, 1.25)
            if bag: box((r*1.9, .02, .05), bag, s.e, (x*gap, -.01, -r*1.3), bev=.01)
            s.eyes.append((a, p, c, b, t, x))
        if mouth:
            n = s.N; me = bpy.data.meshes.new('mo'); me.from_pydata([(0, 0, 0)]*(2*n+2), [], [(i, i+1, n+2+i, n+1+i) for i in range(n)]); me.materials.append(mat('#8A2B24')); s.hole = link(bpy.data.objects.new('mo', me), s.e, (0, -.012, 0))
            cu = bpy.data.curves.new('ml', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(2*n+1); sp.use_cyclic_u = True; cu.bevel_depth = .016; cu.bevel_resolution = 1; cu.materials.append(mat(INK)); s.line = link(bpy.data.objects.new('ml', cu), s.e, (0, -.018, 0))
        s.set({})
    def hide(s, h):
        s.off = h
        for o in s.e.children_recursive: o.hide_render = h
    def set(s, p):
        if s.off: return s.hide(True)
        g = lambda k, d: p.get(k, d); r = s.r; eo = max(0, g('eo', 1)); shut = eo < .13
        for a, q, c, b, t, x in s.eyes:
            a.scale = (1+max(0, eo-1)*.5, 1, max(.05, eo)); q.location = (g('ex', 0)*r*.42, -.028, g('ey', 0)*r*.4); q.scale = (1, 1, 1/max(.5, eo) if eo < 1 else 1)
            for o in a.children_recursive: o.hide_render = shut
            c.hide_render = not shut; t.hide_render = g('tear', 0) < .5
            if b: b.hide_render = False; b.location.z = r*1.55+g('bh', 0)*r+max(0, eo-1)*r; b.rotation_euler.y = R(-x*g('br', 0))
        if s.mouth:
            n, w, mc, mo = s.N, .15*g('mw', 1), g('mc', .4), max(0, g('mo', 0)); zz = -r*2.15
            for i in range(n+1):
                u = -1+2*i/n; up = mc*.13*(u*u-.5); lo = up-mo*.2*math.sqrt(max(0, 1-u*u)); X = u*w
                s.hole.data.vertices[i].co = (X, 0, zz+up); s.hole.data.vertices[n+1+i].co = (X, 0, zz+lo); s.line.data.splines[0].points[i].co = (X, 0, zz+up, 1); s.line.data.splines[0].points[2*n+1-i].co = (X, 0, zz+lo, 1)
            s.hole.data.update(); s.hole.hide_render = mo < .04; s.line.hide_render = False

PG = ("1일 새 삶 시작!", "2일 조금 졸림", "3일 하면 잘함")
# ───────────── 물건 캐릭터 공통 ─────────────
D0 = dict(x=0, y=0, z=0, turn=0, bow=0, roll=0, sq=1, eo=1, ex=0, ey=0, br=0, bh=0, mc=.4, mo=0, mw=1, tear=0, lf=0, lo=14, lb=10, rf=0, ro=14, rb=10, st=0, gl=0, gr=0, k=1)
class Prop:
    LEG = .3; EXTRA = {}
    def __init__(s, scale=1, **v):
        s.k = scale; s.p = {**D0, **s.EXTRA}; s.root = empty(); s.body = empty(s.root, (0, 0, s.LEG)); s.arms, s.legs, s.faces = {}, [], []; s.build(); s.pose(**v)
    def limbs(s, w, h, c, hand='#FFFFFF', leg=INK, lx=.2, al=.26, th=.1, y=0, legs=True):
        for k, x in (('l', -1), ('r', 1)):
            sh = empty(s.body, (x*w, y, h)); box((th, th, al+.06), c, sh, (0, 0, -al/2), bev=.03); el = empty(sh, (0, 0, -al)); box((th*.95, th*.95, al+.02), c, el, (0, 0, -al/2), bev=.03); ball(th*.82, hand, el, (0, 0, -al-.03)); s.arms[k] = (sh, el, x)
        if legs:
            for x in (-1, 1): l = empty(s.root, (x*lx, 0, s.LEG)); box((.1, .1, s.LEG), c, l, (0, 0, -s.LEG/2+.04), bev=.02); box((.17, .26, .11), leg, l, (0, -.05, -s.LEG+.055), bev=.04); s.legs.append((l, x))
    def pose(s, **v):
        s.p.update(v); p = s.p; s.root.location = (p['x'], p['y'], p['z']); s.root.rotation_euler = (0, 0, R(p['turn'])); q = p['sq']; K = s.k*p['k']; s.root.scale = (K/math.sqrt(q), K/math.sqrt(q), K*q)
        s.body.rotation_euler = (R(p['bow']), R(p['roll']), 0)
        for k, (sh, el, x) in s.arms.items(): sh.rotation_euler = (R(-p[k+'f']), R(-x*p[k+'o']), 0); el.rotation_euler = (R(-p[k+'b']), 0, 0)
        for l, x in s.legs: l.rotation_euler = (R(32*p['st']*x+p['gl' if x < 0 else 'gr']), 0, 0)
        for f in s.faces: f.set(p)
        s.extra(p); return s
    def extra(s, p): pass
    def act(s, keys, talk=(), walk=(), shake=()):
        r = track(keys, s.p); s.__class__.BL = (getattr(s.__class__, 'BL', len(s.__class__.__name__)*.37)+.83) % 2.6; ph = .3+s.__class__.BL
        def f(t):
            p = sample(r, t); on = any(a <= t < b for a, b in talk); w = any(a <= t < b for a, b in walk)
            if on: p['mo'] = max(0, .55+.5*math.sin(t*23)+.3*math.sin(t*37)); p['bow'] += 2.5*math.sin(t*11); p['lf'] += 7*math.sin(t*9); p['rf'] -= 7*math.sin(t*9)
            if ((t+ph) % 3.3) < .12: p['eo'] = 0      # 눈 깜빡임: 캐릭터마다 어긋나게
            if w: p['st'] = math.sin(t*15); p['z'] += .05*abs(math.cos(t*15)); p['roll'] += 4*math.sin(t*15)
            if any(a <= t < b for a, b in shake): p['x'] += .03*math.sin(t*75)
            s.pose(**p)
        return f

class Plan(Prop):
    """계획표. fold=0 온장, 1 반, 2 반의 반(작은 쪽지는 Note)."""
    def __init__(s, fold=0, dusty=False, **v): s.fold, s.dusty = fold, dusty; super().__init__(**v)
    def build(s):
        b = s.body; C = '#D9D2C0' if s.dusty else CREAM; w, h = ((1.2, 1.55), (1.2, .85), (.72, .85))[s.fold]; s.w, s.h = w, h
        for i in range(1+2*s.fold): box((w-.02*i, .06, h-.015*i), C if i == 0 else '#E8DCC0', b, (0, .065*i, h/2), bev=.02)
        red = '#9A5A55' if s.dusty else '#D8322F'; box((w, .07, .25), red, b, (0, -.004, h-.125), bev=.02); text("새해 계획" if s.fold < 2 else "계획", .17, '#FFFFFF', b, (0, -.045, h-.13))
        if s.fold < 2:
            for x in (-.35, .35): cyl(.05, .1, '#8B95A8', b, (x, 0, h+.01), (0, 0, 0), seg=16)
        n = (4, 1, 0)[s.fold]
        for j in range(n):
            for i in range(7): box((.135, .012, .1), '#F7C948' if (i+7*j) < 3 and not s.fold else '#DCD3BD', b, (-.48+.16*i, -.036, .5-.14*j if n > 1 else .1), bev=0)
        if not s.fold:
            for i in range(3): text("v", .11, '#D8322F', b, (-.48+.16*i, -.048, .5))
        s.faces = [Face(b, (0, -.035, (1.05, .45, .42)[s.fold]), 1, .21 if s.fold < 2 else .17)]; s.limbs(w/2+.03, h*.55, C if s.dusty else '#F3E3BC', lx=w*.27)
        if s.dusty: [ball(r, '#8D8A86', b, (x, -.02, z)) for x, z, r in ((-.5, 1.56, .05), (.1, 1.57, .07), (.45, 1.56, .05))]
class Note(Prop):
    """접힌 계획표. 보이는 칸은 하나."""
    LEG = .12
    def build(s):
        b = s.body
        for i in range(4): box((.72-.02*i, .035, .74-.015*i), CREAM if i == 0 else '#E8DCC0', b, (0, .036*i, .37), bev=.01)
        box((.72, .045, .1), '#D8322F', b, (0, -.003, .69), bev=.01); s.faces = [Face(b, (0, -.022, .47), .72, .2)]; box((.6, .012, .15), '#F7C948', b, (0, -.022, .105), bev=0); text("오늘: 메일 보내기", .078, INK, b, (0, -.032, .105)); s.limbs(.38, .36, '#F3E3BC', lx=.17, al=.13, th=.06)
class Diary(Prop):
    """다이어리. op 0 덮음~1 펼침. page: 펼쳤을 때 왼쪽 글."""
    EXTRA = dict(op=0)
    def __init__(s, page=PG, c='#8C2F45', dusty=False, blank='', day4='', tagt='2026', mark=False, **v): s.page, s.c, s.dusty, s.blank, s.day4, s.tagt, s.mark = page, c, dusty, blank, day4, tagt, mark; super().__init__(**v)
    def build(s):
        b, c = s.body, s.c; gold = '#9C8A5A' if s.dusty else '#E3B23C'; w, h = .98, 1.28
        box((w, .05, h), c, b, (0, .12, h/2), bev=.02); box((w-.08, .15, h-.08), '#FBF3DF', b, (.01, .035, h/2), bev=0); box((.07, .24, h), c, b, (-w/2, .02, h/2), bev=.02)
        s.hinge = empty(b, (-w/2, -.07, 0)); f = s.hinge; box((w, .05, h), c, f, (w/2, 0, h/2), bev=.02)
        for x in (.09, w-.07): [box((.15, .07, .15), gold, f, (x, 0, z), bev=.01) for z in (.07, h-.07)]
        s.tag = text(s.tagt+" 다이어리", .115, gold, f, (w/2, -.032, h-.17)); s.out = [s.tag]
        scratch = [box((.2, .012, .018), '#C98A96', f, (x, -.028, z), (0, a, 0), bev=0) for x, z, a in ((.24, .2, 35), (.72, .3, -40), (.66, .24, -40))]
        s.fc = Face(f, (w/2, -.03, .78), 1, .2, .115, bag='#6E2034')
        # 펼친 왼쪽(표지 안쪽)과 오른쪽 면
        box((w-.1, .03, h-.1), '#FBF3DF', f, (w/2, .035, h/2), bev=0); s.inn = []
        for i, t in enumerate(s.page): s.inn.append(text(t, .125, INK, f, (w/2, .056, h-.3-.25*i), (90, 0, 180)))
        s.inn += [box((w-.24, .006, .012), '#D9CBA8', f, (w/2, .052, h-.38-.25*i), bev=0) for i in range(4)]
        # 넷째 쪽: '오늘은' + 침 자국. day4 를 주면 뒤에 이어 쓴다. mark = 셋째 줄 강조
        z = h-.3-.75; s.inn.append(text("4일 오늘은", .105, INK, f, (w-.08, .056, z), (90, 0, 180), 'LEFT'))
        if s.day4: s.inn.append(text(s.day4, .108, '#D8322F', f, (w-.08-.49, .058, z), (90, 0, 180), 'LEFT'))
        if s.mark: box((w-.16, .004, .17), '#FFE27A', f, (w/2, .0515, h-.3-.5), bev=0)
        for x, k, c_ in ((.24, .085, '#BFE0EE'), (.15, .05, '#BFE0EE'), (.27, .045, '#D8EEF6')): o = cyl(k, .006, c_, f, (x, .0505 if k > .05 else .0515, z-.1-(k < .06)*.05), (90, 0, 0)); o.scale = (1.25, .8, 1); s.inn.append(o)
        s.fo = Face(b, (.03, -.045, .78), 1, .2, .115); s.bl = text(s.blank, .12, INK, b, (.03, -.045, .26)) if s.blank else None; s.faces = [s.fc, s.fo]; s.limbs(w/2+.06, .7, '#6E2034', lx=.24, y=.04)
        if s.dusty: [ball(r, '#8D8A86', b, (x, .02, h+.01)) for x, r in ((-.3, .06), (.05, .08), (.3, .05))]
    def extra(s, p): s.hinge.rotation_euler = (0, 0, R(-168*p['op'])); o = p['op'] > .3; s.fc.off, s.fo.off = o, not o; s.fc.set(p); s.fo.set(p); s.arms['l'][0].location.x = -.55-.98*max(0, p['op']-.2)*1.15 if o else -.55
class Card(Prop):
    """헬스장 회원권."""
    def build(s):
        b = s.body; box((1.34, .07, .9), '#F2B705', b, (0, 0, .46), bev=.03); box((1.34, .08, .17), '#22252B', b, (0, .0, .115), bev=.01); text("1년 회원권", .125, '#F2C230', b, (-.28, -.05, .115))
        for i in range(4): cyl(.05, .02, '#D8322F' if i == 0 else '#4A4F59', b, (.27+.11*i, -.045, .115), (90, 0, 0), seg=20)
        box((1.38, .12, .13), '#D8322F', b, (0, 0, .87), bev=.03); box((.3, .125, .05), '#FFFFFF', b, (0, 0, .87), bev=.01); s.faces = [Face(b, (0, -.038, .64), .9, .24, .115)]; s.limbs(.7, .5, '#D99C00', hand='#D8322F', leg='#D8322F', lx=.3)
class Tread(Prop):
    """러닝머신. 머리(ht 로 돌림)에 얼굴, 앞으로 벨트(bt 를 키우면 돌아감). lau 빨래(1 걸림, 0 날아감)."""
    LEG = .02; EXTRA = dict(ht=0, hn=0, bt=.05)
    def __init__(s, lau=True, **v): s.lau = lau; super().__init__(**v)
    def build(s):
        b = s.body; box((.98, 2.1, .16), '#3A404C', b, (0, -.75, .1), bev=.04); box((.72, 2.0, .05), '#15171B', b, (0, -.78, .17), bev=.01)
        s.slat = [box((.7, .03, .012), '#3A404C', b, (0, -1.65+.27*i, .198), bev=0) for i in range(7)]
        for x in (-1, 1): box((.09, .1, 1.1), '#8B95A8', b, (x*.45, .1, .68)); box((.07, 1.0, .07), '#8B95A8', b, (x*.45, -.35, .98), bev=.03)
        s.head = empty(b, (0, .1, 1.22)); h = s.head; box((1.12, .22, .72), '#4C5668', h, (0, 0, .34), bev=.1); box((.98, .04, .58), '#CFE9DC', h, (0, -.105, .34), bev=.04); s.faces = [Face(h, (0, -.13, .44), .95, .2)]
        for x in (-1, 1): sh = empty(h, (x*.6, 0, .25)); box((.09, .09, .3), '#8B95A8', sh, (0, 0, -.12), bev=.03); el = empty(sh, (0, 0, -.26)); box((.085, .085, .28), '#8B95A8', el, (0, 0, -.12), bev=.03); ball(.08, '#FFFFFF', el, (0, 0, -.28)); s.arms['l' if x < 0 else 'r'] = (sh, el, x)
        s.cl = empty(b)
        if s.lau: shirt(s.cl, (0, -.02, .86), '#4FA3E0'); towel(s.cl, (.45, -.45, .8), '#F7A8B8'); sock(s.cl, (-.45, -.25, .8), '#58B86B'); sock(s.cl, (-.45, -.55, .8), '#F28A2E'); sock(s.cl, (.3, -.0, 1.98), '#FFFFFF')
    def extra(s, p):
        s.head.rotation_euler = (R(p['hn']), 0, R(p['ht']))
        for i, o in enumerate(s.slat): o.location.y = -1.7+(.27*i+p['bt']) % 1.89
def shirt(par, loc, c, rot=(0, 0, 0), k=1):
    e = empty(par, loc, rot); e.scale = (k,)*3; box((.46, .05, .5), c, e, (0, 0, -.12), bev=.02); [box((.2, .05, .18), c, e, (x*.28, 0, .03), (0, x*28, 0), bev=.02) for x in (-1, 1)]; box((.16, .055, .05), '#FFFFFF', e, (0, 0, .12), bev=.01); return e
def towel(par, loc, c, rot=(0, 0, 0), k=1):
    e = empty(par, loc, rot); e.scale = (k,)*3; box((.1, .44, .55), c, e, (0, 0, -.06), bev=.03); [box((.105, .445, .04), '#FFFFFF', e, (0, 0, z), bev=0) for z in (-.2, -.27)]; return e
def sock(par, loc, c, rot=(0, 0, 0), k=1):
    e = empty(par, loc, rot); e.scale = (k,)*3; box((.1, .14, .34), c, e, (0, 0, .0), bev=.03); box((.1, .26, .13), c, e, (0, -.07, -.15), bev=.04); box((.108, .148, .05), '#FFFFFF', e, (0, 0, .14), bev=.01); return e
class Alarm(Prop):
    LEG = .16
    def build(s):
        b = s.body; cyl(.44, .3, '#E4453E', b, (0, 0, .44), (90, 0, 0)); cyl(.37, .02, '#FFFFFF', b, (0, -.155, .44), (90, 0, 0)); [box((.02, .01, .05), '#8B95A8', b, (.33*math.sin(a), -.167, .44+.33*math.cos(a)), (0, math.degrees(a), 0), bev=0) for a in [math.pi*i/6 for i in range(12)]]
        for x in (-1, 1): e = empty(b, (x*.27, 0, .9), (0, x*32, 0)); ball(.17, '#F2C230', e).scale = (1, 1, .75); cyl(.03, .14, '#8B95A8', e, (0, 0, -.12))
        cyl(.022, .2, '#8B95A8', b, (0, 0, .95)); ball(.055, '#8B95A8', b, (0, 0, 1.06)); [box((.3, .05, .085), '#F3CBA2', b, (.25, -.15, .74), (0, a, 0), bev=.02) for a in (70, -20)]
        s.faces = [Face(b, (0, -.168, .52), .82, .17, .115)]; s.limbs(.46, .42, '#B93430', lx=.2, al=.17, th=.075)
class Sofa(Prop):
    LEG = .14
    def build(s):
        b, c, d = s.body, '#3E6FB0', '#345F98'; box((2.5, 1.1, .4), c, b, (0, 0, .2), bev=.12); box((2.5, .4, 1.5), c, b, (0, .45, .85), bev=.16)
        for x in (-1, 1): box((1.0, .85, .22), '#4C80C6', b, (x*.52, -.12, .48), bev=.09); box((.16, .16, .2), '#6B4327', b, (x*.95, -.35, -.04), bev=.02)
        s.faces = [Face(b, (0, .235, 1.2), 1.5, .2)]
        for k, x in (('l', -1), ('r', 1)): sh = empty(b, (x*1.28, .1, .35)); box((.34, .95, .6), d, sh, (0, -.05, .2), bev=.12); s.arms[k] = (sh, empty(sh), x)
    def pose(s, **v): super().pose(**{'lo': 0, 'ro': 0, 'lb': 0, 'rb': 0, **v}); return s
class Guard(Prop):
    """가슴속 경비원."""
    LEG = .2
    def build(s):
        b = s.body; n = '#2C4A86'; box((.62, .42, .55), n, b, (0, 0, .27), bev=.08); box((.34, .03, .2), '#F2C230', b, (.0, -.215, .36), bev=.02) ; text("망신 방지", .078, INK, b, (0, -.235, .36)); box((.64, .44, .07), '#15171B', b, (0, 0, .08), bev=.02)
        h = empty(b, (0, 0, .58)); s.head = h; box((.86, .6, .58), '#C7D0DB', h, (0, 0, .29), bev=.12); box((.72, .04, .4), '#F4EEE2', h, (0, -.29, .27), bev=.06); s.faces = [Face(h, (0, -.315, .33), .9, .18, .12, eye='#FF9C90', bag='#8C7AA8')]
        cyl(.44, .17, n, h, (0, .02, .65), r2=.47); box((.84, .32, .05), '#15171B', h, (0, -.36, .56), (-8, 0, 0), bev=.02); ball(.07, '#F2C230', h, (0, -.5, .68)); s.limbs(.37, .46, n, lx=.16, al=.2, th=.11)
class Crate(Prop):
    """주인이 든 상자. 숨구멍 셋이 얼굴이 된다. k_eye 눈 보임, hand 손 길이(0~1), legs 발 길이(0~1), lid 뚜껑 열림(0~1)."""
    LEG = 0; EXTRA = dict(k_eye=0, hand=0, legs=0, lid=0, hx=0, hz=0, mo=0, mc=-.3)
    def __init__(s, c='#CF9A58', old=False, **v): s.c, s.old = c, old; super().__init__(**v)
    def build(s):
        b, c = s.body, s.c; w, d, h, t = 1.6, 1.15, 1.1, .05; s.h = h; dk = '#A87A42' if not s.old else '#6B5A48'
        box((w, t, h), c, b, (0, -d/2, h/2), bev=.01); box((w-.02, t, h), c, b, (0, d/2, h/2), bev=.01); [box((t, d-.06, h), c, b, (x*(w/2-t/2), 0, h/2), bev=.01) for x in (-1, 1)]; box((w-.12, d-.08, .04), dk, b, (0, 0, .03), bev=0)
        for x, z in ((-.24, .72), (.24, .72), (0, .36)): cyl(.15, .012, '#3B2A1B', b, (x, -d/2-.03, z), (90, 0, 0))
        s.in_ = Face(b, (0, -d/2-.036, .72), 1, .24, .105, mouth=False, brow=False); s.faces = [s.in_]
        y = -d/2-.03
        if not s.old: box((.34, .012, .2), '#D8322F', b, (-.56, y, .22), (0, -6, 0), bev=0); text("반품", .12, '#FFFFFF', b, (-.56, y-.01, .22))
        lab = empty(b, (.5, y, .24), (0, 2, 0)); box((.54, .012, .34), '#FFFDF5' if not s.old else '#B8AE98', lab, bev=0); text("품명: 주인", .1, INK, lab, (0, -.012, .075)); text("이름: 간신", .1, INK, lab, (0, -.012, -.07))      # 송장
        s.stamp = empty(b, (0, y-.004, .975), (0, -2.5, 0)); box((1.06, .01, .2), '#D8322F', s.stamp, bev=0); box((1.03, .014, .17), '#FFF1EC', s.stamp, bev=0); text("불량 아님. 겁 많음.", .115, '#D8322F', s.stamp, (0, -.012, 0))
        [setattr(o, 'hide_render', s.old or not STATE[0]) for o in s.stamp.children]
        s.lids = [(empty(b, (0, y*d/2, h)), y) for y in (-1, 1)]; [box((w, d/2-.005, t*.7), '#DBAA6A' if not s.old else c, e, (0, -y*d/4, .012), bev=.008) for e, y in s.lids]
        s.tape = [box((w+.02, .2, .012), '#EBD9A8' if not s.old else '#A39A80', b, (0, 0, h+.034), bev=0)]+[box((.012, .2, .3), '#EBD9A8' if not s.old else '#A39A80', b, (x*(w/2+.006), 0, h-.13), bev=0) for x in (-1, 1)]
        s.hnd = empty(b, (0, -d/2-.02, .36)); box((.15, .5, .15), '#CF2127', s.hnd, (0, .2, 0), bev=.04); box((.17, .2, .13), SKIN, s.hnd, (0, -.12, 0), bev=.04); [box((.04, .13, .05), SKIN, s.hnd, (x, -.25, 0), bev=.015) for x in (-.055, 0, .055)]
        for x in (-1, 1): l = empty(s.root, (x*.3, 0, .0)); box((.22, .26, .5), '#22252B', l, (0, 0, .27), bev=.03); box((.26, .42, .14), '#15171B', l, (0, -.06, .06), bev=.04); s.legs.append((l, x))
        if s.old: web(b, w, h, d); [ball(r, '#8D8A86', b, (x, .0, h+.03)) for x, r in ((-.5, .07), (-.1, .1), (.35, .08), (.6, .05))]
    def extra(s, p):
        L = .42*p['legs']; s.body.location.z = L; [setattr(l, 'hide_render', p['legs'] < .05) for e, _ in s.legs for l in e.children_recursive]
        for e, x in s.legs: e.location.z = -.0
        s.in_.off = p['k_eye'] < .5; s.in_.set(p)
        s.hnd.location.y = -.595-.34*p['hand']+.3*(1-p['hand']); s.hnd.rotation_euler = (R(p['hz']), 0, R(p['hx'])); [setattr(o, 'hide_render', p['hand'] < .05) for o in s.hnd.children_recursive]
        for e, y in s.lids: e.rotation_euler = (R(-y*-215*p['lid']), 0, 0)
        for o in s.tape: o.hide_render = p['lid'] > .05
def crate_state(name):
    """이야기 순서에 따라 상자에 도장이 찍혀 있는지."""
    STATE[0] = NAMES.index(name) >= NAMES.index('stamp_')
def web(par, w, h, d, c='#D9DEE6'):
    """거미줄: 앞면 오른쪽 위 모서리."""
    o = Vector((w/2-.02, -d/2-.05, h-.02)); a = [Vector((-math.cos(t), 0, -math.sin(t))) for t in [math.pi/2*i/4 for i in range(5)]]
    def th(p, q): v = q-p; m = (p+q)/2; e = cyl(.007, v.length, c, par, m, seg=6); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = v.to_track_quat('Z', 'Y')
    for v in a: th(o, o+v*.55)
    for r in (.2, .36, .5): [th(o+a[i]*r, o+a[i+1]*r) for i in range(4)]

def owner(x=0, y=0, z=0, turn=0, mouth='flat', **k): return ganshin((x, y, z), turn, mouth, **k)
def ai(x=0, y=0, z=0, turn=0, eyes='happy', s=1.1, hu=0, ht=0, hr=0, lf=0, lo=8, rf=0, ro=8):
    b = Bot((x, y, z), turn, eyes, s); b.head.rotation_euler = (R(-hu), R(hr), R(ht)); b.arm('l', lf, lo); b.arm('r', rf, ro); return b

# ───────────── 카메라·세트 ─────────────
def cam(loc, look, lens=38, sh=-.078, back=1.16):
    """자막 자리(아래 20%)를 비우도록 뒤로 물리고 화면을 올린 카메라."""
    a, b = Vector(loc), Vector(look); c = camera(b+(a-b)*back, look, lens); c.data.shift_y = sh; return c
def center(no="47", day="4", dim=False, op=0):
    """반품센터. 왼쪽 접수대(x -2.6), 오른쪽 뒷문(x 3.6)."""
    box((18, 9, .1), '#E9DCC6', None, (0, 0, -.05), bev=0); box((18, .1, 6), '#BFDDEA', None, (0, 2.6, 3), bev=0); box((18, .12, .7), '#2E6FB7', None, (0, 2.55, .35), bev=0)
    for i in range(9): box((.02, 9, .004), '#D9C9AE', None, (-8+2*i, 0, .003), bev=0)
    sign("반품센터", .5, 2.9, .8, '#2E6FB7', '#FFFFFF', None, (-2.5, 2.45, 3.0)); sign("새해 반품 성수기", .3, 2.9, .5, '#D8322F', '#FFFFFF', None, (.95, 2.48, 3.05), (0, -2, 0))
    c = empty(None, (-.55, 2.5, 2.25)); cyl(.34, .08, INK, c, (0, 0, 0), (90, 0, 0)); cyl(.3, .09, '#FFFFFF', c, (0, -.01, 0), (90, 0, 0)); box((.035, .02, .2), INK, c, (0, -.07, .08), bev=0); box((.03, .02, .15), INK, c, (-.05, -.07, -.04), (0, 55, 0), bev=0)
    k = empty(None, (.5, 2.5, 2.2)); box((.72, .06, .84), '#FFFFFF', k, bev=.02); box((.72, .08, .22), '#D8322F', k, (0, 0, .32), bev=.01); text("1월", .15, '#FFFFFF', k, (0, -.055, .32)); text(day, .5, INK, k, (0, -.045, -.1)); text("(월)" if day == '4' else "(화)", .09, '#8B95A8', k, (.24, -.045, -.34))
    box((.8, .1, .5), '#15171B', None, (-3.95, 2.45, 2.2), bev=.04); text(no, .36, '#FF5A4A', None, (-3.95, 2.38, 2.2), emit=1.5)
    door(3.35, op)
    if not dim: light(430, .6)
    else: night()
def door(x, op=0):
    box((1.5, .12, 2.5), '#6B7686', None, (x, 2.52, 1.25), bev=.02); e = empty(None, (x-.62, 2.46, 0), (0, 0, -op)); box((1.24, .08, 2.3), '#4C5668' if not op else '#3A4250', e, (.62, 0, 1.17), bev=.02); ball(.06, '#E3B23C', e, (1.1, -.08, 1.1)); sign("수리 안 하신 분들", .19, 1.65, .34, '#F2C230', INK, None, (x, 2.46, 2.72))
    if op: box((1.24, .02, 2.3), '#0B0D14', None, (x, 2.45, 1.16), bev=0)
def counter(x=-2.7, y=.35): box((2.1, .7, 1.0), '#FFFFFF', None, (x, y, .5), bev=.04); box((2.3, .85, .1), '#2E6FB7', None, (x, y, 1.03), bev=.03); box((1.5, .03, .4), '#F2C230', None, (x, y-.355, .52), bev=.02); text("접수", .28, INK, None, (x, y-.38, .52)); box((1.5, .6, .6), '#BFC8D4', None, (x, y+.8, .3), bev=.02)
def clerk(**k): return ai(**{**dict(x=-2.7, y=1.1, z=.58, turn=24), **k})
def rope(x0, x1, y=1.5):
    n = 3
    for i in range(n): x = x0+(x1-x0)*i/(n-1); cyl(.035, .85, '#C9CED6', None, (x, y, .43)); cyl(.14, .04, '#8B95A8', None, (x, y, .02)); ball(.06, '#E3B23C', None, (x, y, .88))
    for i in range(n-1): x = x0+(x1-x0)*(i+.5)/(n-1); box(((x1-x0)/(n-1), .03, .07), '#D8322F', None, (x, y, .72), bev=.01)
def storage(near=True):
    """어두운 창고. 2032년 팻말과 끝없는 선반."""
    box((26, 20, .1), '#39415A', None, (0, 4, -.05), bev=0); box((26, .1, 9), '#1B2036', None, (0, 9, 4), bev=0); r = random.Random(5)
    for x in (-4.3, 4.3):
        for y in (0, 2.6, 5.2):
            if near or y: shelf(x, y, r)
    for y in (.5, 3, 5.5, 8): box((1.8, .2, .08), '#F4FAFF', None, (0, y, 3.95), bev=.01, emit=3.5); l = bpy.data.lights.new('f', 'AREA'); l.energy = 75; l.size = 1.6; l.color = (.8, .9, 1); link(bpy.data.objects.new('f', l), None, (0, y-.3, 3.8))
    light(120, .3, (.8, .88, 1), (.5, .6, 1))
def shelf(x, y, r, w=2.2):
    for z in (.1, 1.25, 2.4): box((w, .9, .08), '#6A7389', None, (x, y, z), bev=.01)
    for a in (-1, 1): box((.08, .9, 3.3), '#525A70', None, (x+a*w/2, y, 1.65), bev=.01)
    for z in (.14, 1.29, 2.44):
        for i in (-1, 0, 1): h = r.uniform(.4, .75); box((.55, .55, h), r.choice(['#8C7350', '#7A6446', '#94805E']), None, (x+i*.66, y-.05, z+h/2), (0, 0, r.uniform(-8, 8)), bev=.02)
def plate(x, y, z): sign("2032년, 그냥 화요일", .25, 2.9, .5, '#E8E2D0', INK, None, (x, y, z)); [cyl(.012, 1.5, '#8B95A8', None, (x+k*1.1, y, z+1.0), seg=8) for k in (-1, 1)]
def lab():
    box((18, 10, .1), '#2B3A5C', None, (0, 0, -.05), bev=0); box((18, .1, 7), '#22304F', None, (0, 2.8, 3), bev=0); [box((.06, .05, 7), '#2E4470', None, (-8+2*i, 2.74, 3), bev=0) for i in range(9)]; light(300, .5, (.8, .9, 1), (.55, .7, 1))
def xray(x, z, y=1.9, k=1, glow=True):
    """엑스레이 화면: 상자 안에서 자는 주인과 가슴속 불빛."""
    e = empty(None, (x, y, z)); e.scale = (k,)*3; box((3.5, .14, 2.3), '#C9D2DD', e, bev=.06); box((3.3, .05, 2.1), '#0A2740', e, (0, -.07, 0), bev=.02, emit=.5); L = '#7FE3FF'; q = dict(emit=.9)
    for a, b_, sx, sz in ((0, .85, 2.9, .03), (0, -.85, 2.9, .03), (-1.45, 0, .03, 1.7), (1.45, 0, .03, 1.7)): box((sx, .02, sz), L, e, (a, -.105, b_), bev=0, **q)
    M_ = '#3FA3C8'; box((1.25, .03, .42), M_, e, (.02, -.11, -.5), bev=.02, emit=.6); box((.42, .03, .42), M_, e, (-.86, -.11, -.46), bev=.02, emit=.6); box((.1, .035, .62), '#2A7C9E', e, (-1.12, -.112, -.46), bev=.01, emit=.5); box((.2, .035, .36), '#2A7C9E', e, (-1.24, -.114, -.46), bev=.01, emit=.5); box((.62, .03, .26), M_, e, (.92, -.11, -.52), bev=.02, emit=.5); box((.11, .03, .34), M_, e, (1.25, -.113, -.42), bev=.02, emit=.6)
    box((.13, .02, .025), '#0A2740', e, (-.84, -.13, -.32), (0, 90, 0), bev=0); text("Z", .2, L, e, (-.7, -.11, .05), emit=.8); text("Z", .3, L, e, (-.45, -.11, .35), emit=.8)
    if glow: cyl(.22, .02, '#FF7A3A', e, (-.25, -.13, -.48), (90, 0, 0), emit=1.4); cyl(.13, .02, '#FFE27A', e, (-.25, -.142, -.48), (90, 0, 0), emit=2)
    return e
def booth(alarm=False, mon=True):
    """주인 가슴속 경비실."""
    w = '#7A2333' if not alarm else '#B3202A'; box((10, 7, .1), '#5A2030', None, (0, 0, -.05), bev=0); box((10, .1, 6), w, None, (0, 2, 3), bev=0); [box((.16, .1, 6), '#8E3043' if not alarm else '#D13A3A', None, (-4.5+.9*i, 1.94, 3), bev=.03) for i in range(11)]
    for i, (t, c) in enumerate(() if not mon else (("1일째", '#2F6B4A'), ("2일째", '#A9812A'), ("3일째!", '#B5322C'))): box((1.0, .12, .72), '#15171B', None, (-1.75+1.15*i, 1.7, 2.1), bev=.04); box((.88, .05, .6), c, None, (-1.75+1.15*i, 1.63, 2.1), bev=.02, emit=.8); text(t, .22, '#FFFFFF', None, (-1.75+1.15*i, 1.58, 2.1), emit=.6)
    light(300, .5, (1, .85, .8) if not alarm else (1, .5, .45), (1, .8, .85))
    if alarm: cyl(.2, .12, '#8B95A8', None, (1.7, 1.5, 2.9)); ball(.22, '#FF3A2A', None, (1.7, 1.5, 3.0), emit=4)
def desk(x=-.1, y=-.15): box((1.7, .6, .1), '#4C5668', None, (x, y, .62), bev=.02); [box((.1, .5, .6), '#3A404C', None, (x+k*.72, y, .3), bev=.01) for k in (-1, 1)]; cyl(.1, .2, '#FFFFFF', None, (x-.55, y-.05, .77)); cyl(.085, .01, '#4A2D1A', None, (x-.55, y-.05, .872))
def lever(x=1.5, y=.2, on=0): box((.5, .5, .55), '#8B95A8', None, (x, y, .27), bev=.04); e = empty(None, (x, y, .5), (0, -35+80*on, 0)); cyl(.045, .9, '#C9CED6', e, (0, 0, .45)); ball(.13, '#D8322F', e, (0, 0, .92)); text("취침", .15, INK, None, (x, y-.26, .3))
def workshop():
    box((18, 10, .1), '#3B3350', None, (0, 0, -.05), bev=0); box((18, .1, 7), '#2C2742', None, (0, 2.9, 3), bev=0); r = random.Random(2)
    box((6.4, .06, 1.5), '#4A4166', None, (0, 2.82, 2.45), bev=.03)
    for i in range(7): x = -2.7+.9*i; cyl(.045, .7, '#8B95A8', None, (x, 2.7, 2.45)); box((.22, .08, .22), ['#D8322F', '#F2C230', '#4FA3E0'][i % 3], None, (x, 2.68, 2.85), (0, 0, 0), bev=.03)
    light(210, .4, (1, .92, .8), (.7, .7, 1)); spot(0, 520, y=-1.0, z=5)
def bench(y=-.1, h=.5, w=2.6): box((w, 1.5, .12), '#B9793F', None, (0, y, h-.06), bev=.03); [box((.16, .16, h-.1), '#7A4E28', None, (a*(w/2-.2), y+b*.55, (h-.1)/2), bev=.02) for a in (-1, 1) for b in (-1, 1)]
def leaf(x, y, z, lines=(), s=1, rot=(0, 0, 0), w=.9, h=1.1, size=.13, ink=INK):
    e = empty(None, (x, y, z), rot); e.scale = (s,)*3; box((w, .015, h), '#FFFDF5', e, bev=0); [text(t, size, ink, e, (0, -.014, h/2-.2-i*size*1.6)) for i, t in enumerate(lines)]; return e
def pen(x, y, z, rot=(0, 30, 0), s=1, par=None): e = empty(par, (x, y, z), rot); e.scale = (s,)*3; cyl(.035, .5, '#1E5BD6', e, (0, 0, .28), seg=16); cyl(.004, .1, INK, e, (0, 0, -.02), r2=.035, seg=16); cyl(.037, .06, '#F2C230', e, (0, 0, .5), seg=16); return e
def snack(x, y, n=5, seed=1):
    r = random.Random(seed); [ball(.06, '#F2A03D', None, (x+r.uniform(-.22, .22), y+r.uniform(-.14, .14), .05)) for _ in range(n)]
def lamp_ok(x, y, z, k=1): e = empty(None, (x, y, z)); e.scale = (k,)*3; cyl(.16, .1, '#23262C', e, (0, 0, 0), (90, 0, 0)); ball(.13, '#3BE477', e, (0, -.05, 0), emit=2.2); return e
def lines(x, y, z, n=8, r0=.5, r1=.8, c='#FFFFFF', a0=0, a1=360):
    """만화식 강조선."""
    for i in range(n): a = R(a0+(a1-a0)*i/max(1, n-1 if a1-a0 < 360 else n)); m = (r0+r1)/2; box((r1-r0, .02, .05), c, None, (x+m*math.cos(a), y, z+m*math.sin(a)), (0, -math.degrees(a), 0), bev=.01, emit=.4)
def mailphone(e=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1, title="새 메일", body=("안녕하세요.", "제가 만든 걸", "보내 드려요."), btn="보내기", c='#1E5BD6'):
    p = empty(e, loc, rot); p.scale = (s,)*3; box((1.1, .1, 1.9), '#15171B', p, bev=.09); box((.98, .04, 1.72), '#FFFFFF', p, (0, -.045, 0), bev=.04, emit=.25); box((.98, .045, .28), c, p, (0, -.05, .7), bev=.02, emit=.3); text(title, .16, '#FFFFFF', p, (0, -.08, .7)); [text(t, .12, INK, p, (0, -.07, .35-.2*i)) for i, t in enumerate(body)]
    if btn: box((.8, .05, .3), '#F2B705', p, (0, -.07, -.58), bev=.06); text(btn, .16, INK, p, (0, -.1, -.58))
    return p

# ───────────── 그림 ─────────────
def gang(x0=0, y=0, gap=1.25, turn=0, skip=(), **mood):
    """피해자 모임을 한 줄로."""
    r = {}
    for i, (n, C_) in enumerate((('plan', Plan), ('diary', Diary), ('card', Card), ('alarm', Alarm))):
        if n not in skip: r[n] = C_(**{**dict(x=x0+gap*i, y=y, turn=turn), **mood})
    return r
def desk_set(**k): center(**{a: k.pop(a) for a in ('no', 'day', 'dim') if a in k}); counter(); return clerk(**k)
SAD = dict(br=-20, mc=-.6); MAD = dict(br=22, mc=-.6); WOW = dict(eo=1.3, br=-8, bh=.6, mc=0, mo=.7, mw=.6); HAP = dict(mc=1, br=-6, bh=.3); CALM = dict(eo=.6, mc=-.1)
# 그림에서 같이 쓰는 도우미
def rope_line(a, b, c='#8A5A34'): a, b = Vector(a), Vector(b); v = b-a; e = cyl(.03, v.length, c, None, (a+b)/2, seg=10); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = v.to_track_quat('Z', 'Y')
def ring(y=.9, skip=()):
    r = {}
    if 'd' not in skip: r['d'] = Diary(x=-1.45, y=y, turn=22, ex=.7, ey=-.6, br=16, mc=-.5, eo=.8)
    if 'p' not in skip: r['p'] = Plan(x=-.1, y=y+.5, turn=0, ey=-.8, br=22, mc=-.6)
    if 'c' not in skip: r['c'] = Card(x=1.5, y=y, turn=-22, ex=-.7, ey=-.6, br=24, mc=-.6)
    if 'a' not in skip: r['a'] = Alarm(x=2.55, y=y-.3, turn=-32, ex=-.7, ey=-.2, br=-14, mc=-.4)
    return r
def scanner(x, y, z, turn=0): e = empty(None, (x, y, z), (0, 0, turn)); box((.14, .32, .16), '#23262C', e, bev=.03); box((.12, .1, .24), '#23262C', e, (0, .08, -.16), bev=.03); box((.1, .02, .1), '#FF5A4A', e, (0, -.17, 0), bev=.01, emit=2); return e
def belt(x=0, y=.2, w=5): box((w, 1.3, .3), '#4C5668', None, (x, y, .35), bev=.04); box((w+.02, 1.1, .06), '#15171B', None, (x, y, .52), bev=.02); [box((.03, 1.1, .008), '#3A404C', None, (x-w/2+.3+.4*i, y, .555), bev=0) for i in range(int(w/.4))]; [box((.14, 1.0, .3), '#23262C', None, (x+k*w*.42, y, .12), bev=.02) for k in (-1, 1)]
def fly_laundry(): shirt(None, (-1.5, -.6, 2.3), '#4FA3E0', (20, 35, 20)); towel(None, (.2, .6, 2.55), '#F7A8B8', (30, 50, 60)); sock(None, (-.6, -.9, 2.1), '#58B86B', (30, 70, 40)); sock(None, (1.9, -.7, 2.2), '#F28A2E', (-20, -50, 20)); sock(None, (-2.1, .2, 1.5), '#FFFFFF', (10, 100, 40))
def sis_shelf(eo=(0,)*5, up=None):
    for z in (.62, 2.35): box((7, .9, .1), '#6A7389', None, (1.0, 1.0, z), bev=.01)
    return [Diary(x=-1.2+1.12*i, y=.85, z=.67, c=('#7A4A52', '#6E4A5C', '#75524A', '#6A4650', '#7A5A50')[i], dusty=True, tagt=str(2028+i), eo=eo[i], br=-12, mc=.1, turn=-8, scale=.95*(.78 if i == 4 else 1), ex=-.6, ey=-.3, **(dict(ro=165, rb=0, bh=.4) if up == i else {})) for i in range(5)]
def scrib(full=.5, x=0, y=-.3, z=.535, s=1.0):
    e = empty(None, (x, y, z)); e.scale = (s,)*3; box((1.5, 1.1, .012), '#FFFDF5', e, bev=0); r = random.Random(8); T = ["4시 기상", "운동 3번", "매일 시!", "건조기", "영어", "저축", "물 2L", "5시 명상", "독서"]
    for i in range(int(46*full)): text(r.choice(T), r.uniform(.1, .17), r.choice([INK, '#1E3A8A', '#8C2F45', '#D8322F']), e, (r.uniform(-.55, .55), r.uniform(-.45, .45), .01+.001*i), (0, 0, r.uniform(-35, 35)))
    return e
def boxed(mouth='flat', bow=0, nod=0, turn=0, x=0, pose=None, **g):
    """뚜껑 열린 상자에서 가슴까지 나온 주인. 오른손 휴대폰. 왼쪽에서 로봇이 엑스레이 판을 가슴 앞에 든다."""
    bench(.1, .3, 2.4); c = Crate(x=x, y=.1, z=.32, lid=1, scale=.9); m = owner(x, .15, .82, 0, mouth); m.body.rotation_euler.x = R(bow); m.nod(nod, turn); [setattr(o, 'hide_render', True) for o in m.root.children if o.type == 'MESH']
    m.arm('r', 30, 50, 75); m.arm('l', 10, 12, 10)
    e = empty(None, (x+.64, -.5, 1.84), (-8, 0, -20)); box((.42, .06, .7), '#15171B', e, bev=.04); box((.37, .03, .6), '#FFFFFF', e, (0, -.025, 0), bev=.02, emit=.4); box((.3, .03, .14), '#F2B705', e, (0, -.035, -.18), bev=.02)
    b = ai(x-1.75, -.5, .1, 20, 'happy', 1.1, rf=88, ro=26); return c, m, b, panel(x-.6, -1.02, 1.38, .8, **g)
def finger(e, loc, rot=(0, 0, 0), k=1): f = empty(e, loc, rot); f.scale = (k,)*3; box((.5, .3, .42), '#CF2127', f, (.0, .0, -.72), bev=.06); box((.42, .26, .4), SKIN, f, (0, 0, -.36), bev=.08); box((.14, .15, .46), SKIN, f, (-.12, 0, .0), bev=.06); [box((.1, .17, .16), SKIN, f, (x, -.06, -.13), bev=.04) for x in (.02, .14)]; return f
def thumb(p, z=.33, w=.86, h=.52):
    """직접 만든 영상 그림: 파란 하늘, 주인 얼굴, 재생 단추."""
    box((w, .02, h), '#7CC7F2', p, (0, -.072, z), bev=.01, emit=.3); box((w, .022, h*.28), '#58B86B', p, (0, -.073, z-h*.36), bev=0, emit=.2); x = -.24
    for a, b, c, dx, dz in ((.2, .2, SKIN, 0, .02), (.24, .07, '#15161A', 0, .13), (.15, .1, '#15161A', 0, .19), (.2, .05, '#0B0C0F', 0, .05), (.26, .14, '#CF2127', 0, -.14)): box((a, .02+.006*(c == '#0B0C0F'), b), c, p, (x+dx, -.088, z+dz), bev=.005)
    cyl(.12, .02, '#FFFFFF', p, (.17, -.09, z), (90, 0, 0), emit=.3); cyl(.07, .02, '#D8322F', p, (.165, -.105, z), (90, 0, 0), seg=3)
def mail3(par=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1, more=False):
    p = mailphone(par, loc, rot, s, "보관함", (), None); thumb(p, .24 if more else .22); text("안 보낸 메일 1통", .135, INK, p, (0, -.075, -.17 if more else -.25)); text("3주째", .2 if more else .27, '#D8322F', p, (0, -.075, -.36 if more else -.5))
    if more: [text(t, .09, '#5A6072', p, (0, -.075, -.56-.13*i)) for i, t in enumerate(("받는 사람: 완성되면", "꼭 보여 달라던 친구"))]
    return p
def hand_hold(x, y, z, s=1): e = empty(None, (x, y, z)); e.scale = (s,)*3; box((.3, .3, .34), '#CF2127', e, (0, .1, -.38), bev=.05); box((.26, .22, .22), SKIN, e, (0, .05, -.15), bev=.06); box((.08, .1, .24), SKIN, e, (-.38, -.02, .02), (0, 12, 0), bev=.03); box((.3, .1, .1), SKIN, e, (-.24, .02, -.1), (0, 20, 0), bev=.03); box((.3, .1, .1), SKIN, e, (.24, .02, -.1), (0, -20, 0), bev=.03); [box((.08, .1, .1), SKIN, e, (.38, -.02, .0+.12*i), bev=.03) for i in range(3)]; return e
def wallsix():
    dark('#22304F', '#1B2640'); light(260, .45, (.85, .92, 1)); box((7.0, .1, 2.9), '#15171B', None, (0, 1.9, 2.0), bev=.06); box((6.8, .05, 2.7), '#31518C', None, (0, 1.83, 2.0), bev=.02, emit=.5)
    for i in range(6): Plan(x=-2.65+1.06*i, y=1.66, z=.95, scale=.78, eo=.9, mc=.9, br=10); text(str(2021+i), .2, '#FFFFFF', None, (-2.65+1.06*i, 1.7, 3.0), emit=.5)
OPEN = (.7, .9, .6, .7, .9)
def heart(par, loc, s=1): e = empty(par, loc); e.scale = (s,)*3; box((.15, .08, .15), '#FF5A7A', e, (0, 0, 0), (0, 45, 0), bev=.02); [cyl(.075, .07, '#FF5A7A', e, (k*.053, 0, .053), (90, 0, 0)) for k in (-1, 1)]; return e
def pok(x, k, z=.52, y=-.35, w="뽁"): Crate(x=x, y=y, z=z, scale=k, k_eye=1, eo=1.2, ey=.4, ex=-.5); text(w, .24, '#FFE27A', None, (x, y-.1, z+1.2*k+.22), (90, -10, 0), emit=.5); [box((.12, .02, .03), '#FFE27A', None, (x+a*(.95*k+.12), y-.1, z+.5*k+b*.16), (0, -a*b*25, 0), bev=.01, emit=.4) for a in (-1, 1) for b in (-1, 1)]
def panel(x, y, z, s=1, on=True, rot=(0, 0, 0), **g):
    """휴대용 엑스레이 판. 안에 경비원이 산다(g = Guard 자세). 돌려주는 값: (판, 경비원)"""
    e = empty(None, (x, y, z), rot); e.scale = (s,)*3; box((1.0, .08, 1.0), '#E9EDF2', e, bev=.07); box((.86, .03, .86), '#7A2333' if on else '#0A2740', e, (0, -.04, 0), bev=.02, emit=.5); box((.3, .07, .2), '#4C5668', e, (0, 0, -.58), bev=.03); ball(.035, '#FF3A2A', e, (.43, -.045, .45), emit=3)
    if not on: return e, None
    h = empty(e, (0, -.06, -.4)); h.scale = (.52, .07, .52); q = Guard(**g); q.root.parent = h; return e, q
def bezel(c):
    W_ = '#E9EDF2'; z0 = -.078*.947
    for a, b, x, y in ((1.2, .11, 0, z0+.285), (1.2, .15, 0, z0-.245), (.1, .8, -.475, z0), (.1, .8, .475, z0)): box((a, b, .02), W_, c, (x, y, -1), bev=.015)
    ball(.012, '#FF3A2A', c, (.4, z0+.245, -.985), emit=3); [box((.07, .02, .02), q, c, (x, z0-.2, -.985), bev=.006) for x, q in ((-.34, '#4C5668'), (-.24, '#4C5668'), (.34, '#D8322F'))]
# 1장 ─ 반품센터
@im
def busy():
    desk_set(rf=150, ro=20, turn=14, hu=6); rope(-1.0, 4.6, -.25); q = dict(turn=-30); Plan(x=-.55, y=.9, ex=-.6, br=18, mc=-.4, **q); Crate(x=.8, y=1.0, turn=-10, scale=.85); Alarm(x=1.85, y=.75, eo=.3, mc=-.3, **q); Diary(x=2.75, y=.9, eo=.55, **q); Card(x=3.95, y=.8, br=18, mc=-.4, lo=40, lb=100, **q); Tread(x=5.5, y=1.5, eo=.4, **q)
    cam((1.0, -6.9, 1.9), (.9, 0, 1.45), 32)
@im
def call47(): desk_set(rf=150, ro=20, turn=14, hu=6); box((.3, .3, .12), '#E3B23C', None, (-1.9, .3, 1.14)); cam((-1.5, -3.9, 1.9), (-2.75, .8, 1.75), 36)
@im
def walkin(): desk_set(ht=10); rope(-1.3, .3); Plan(x=-.2, y=-.3, turn=-48, bow=14, st=.8, lf=20, lb=20, rf=-50, ro=20, rb=0, **MAD); Crate(x=1.9, y=-.1, turn=-8); rope_line((.28, -.05, .86), (1.1, -.5, .55)); cam((.1, -7.2, 1.7), (.0, 0, 1.4), 38)
@im
def what(): desk_set(hr=14, turn=18, ht=6); cam((-1.9, -2.3, 1.85), (-2.65, 1.1, 1.72), 42)
@im
def owner_(): center(); Crate(x=1.15, y=.15, turn=-6); Plan(x=-.45, y=-.1, turn=-6, rf=0, ro=88, rb=0, lf=10, lo=45, lb=90, mo=.6, ex=-.7, **{**MAD, 'mc': -.3}); cam((.5, -4.9, 1.6), (.4, 0, 1.25), 38)
@im
def since(): desk_set(turn=36, ht=6, hu=-6); Plan(x=-.7, y=.1, turn=-50, ex=-.6, br=14, mc=-.4); Crate(x=1.05, y=.2, turn=-10); cam((-.3, -5.6, 1.9), (-.7, .3, 1.35), 38)
@im
def return_(): desk_set(ht=8); Plan(x=-.95, y=.1, turn=-32, bow=8, lf=80, lo=-10, lb=10, rf=10, ro=40, rb=60, mo=.8, br=20, mc=-.3); cam((-.1, -4.3, 1.75), (-1.5, .3, 1.4), 36)
@im
def day4(): center(); ai(-.45, 1.0, .0, 6, 'flat', 1.2, rf=0, ro=130, ht=12, hu=10); Plan(x=1.75, y=.7, turn=-25, ey=.9, ex=-.9, eo=1.1, mc=-.2); cam((.5, -4.2, 1.7), (.55, 1, 1.65), 36)
@im
def stopped(): center(); Plan(x=0, y=-.1, turn=-8, lf=40, lo=-10, lb=62, ro=40, rb=80, mo=.5, br=14, ey=-.4, mc=-.3); cam((-.35, -3.3, 1.55), (0, 0, 1.25), 40)
@im
def reboot(): desk_set(turn=26, rf=95, ro=-6, hr=-8, ht=6); cam((-1.55, -2.6, 1.9), (-2.45, 1.0, 1.72), 40)
@im
def alarm_peek(): center(); Plan(x=-.3, y=.2, turn=-10, ex=.9, ey=-.6, br=6, mc=-.2); Alarm(x=.75, y=-.15, turn=-12, roll=12, lo=50, lb=40, br=-20, mc=-.3, mo=.4, mw=.6, eo=1.1); cam((.5, -3.9, 1.35), (.3, 0, 1.15), 38)
@im
def react(): center(); ai(-.95, .1, 0, 34, 'flat', 1.15, hu=-16, lf=30, rf=30); Alarm(x=.75, y=-.1, turn=-24, ex=-.7, ey=.8, eo=.7, br=-22, mc=-.7, lo=6, ro=6, bow=6); cam((.0, -4.0, 1.45), (-.1, 0, 1.1), 38)
@im
def alarm_cu(): center(); Alarm(x=0, y=0, turn=-6, lf=40, lo=10, lb=110, rf=10, rb=100, tear=1, br=-24, mc=-.8, mo=.35, ey=.3); cam((-.25, -2.6, 1.0), (0, 0, .72), 40)
@im
def peek(): center(); Crate(x=.5, y=0, turn=-4); b = ai(-.75, -.75, 0, 62, 'flat', 1.0, hu=-4); text("드르렁", .3, '#2E6FB7', None, (.62, -.3, 1.42), (90, -8, 0)); [ball(r, '#FFFFFF', None, p) for p, r in (((-.02, -.85, .95), .07), ((-.12, -.9, 1.12), .1), ((-.2, -.95, 1.34), .05))]; cam((.1, -4.2, 1.3), (.0, 0, 1.0), 38)
@im
def plan_mad(): center(); Plan(x=0, y=0, turn=6, bow=6, lf=30, lo=70, lb=60, rf=30, ro=70, rb=60, mo=1.2, br=26, mc=-.4, eo=1.15, mw=1.2); lines(0, .5, 1.35, 12, 1.15, 1.5, '#D8322F'); cam((0, -3.5, 1.3), (0, 0, 1.25), 38)
@im
def promise(): desk_set(turn=30, lf=70, hr=-4); box((.1, .3, .34), '#23262C', None, (-2.15, .55, 1.3), (0, 0, 0)); Plan(x=-.6, y=.1, turn=-42, lo=35, lb=90, ro=35, rb=90, ex=-.5, br=12, mc=-.5); cam((-.7, -4.6, 1.8), (-1.5, .4, 1.5), 38)
# 2장 ─ 다 같은 주인
@im
def hand_up(): center(); rope(-2.3, 3.0, .5); Diary(x=.1, y=1.1, turn=-8, ro=168, rb=0, rf=8, mo=.5, mc=.2, bh=.4, eo=.95); Card(x=1.5, y=1.2, turn=-35, ex=-.8, br=10); Alarm(x=-1.3, y=1.1, turn=25, ex=.9, eo=1.1, mc=-.1); Tread(x=3.0, y=1.6, turn=-25, eo=.45, mc=-.1); cam((.3, -4.9, 1.7), (.4, .6, 1.45), 36)
@im
def diary_open(): center(); Diary(x=.55, y=0, op=.97, turn=4, rf=10, ro=75, rb=30, eo=.55, mo=.3, br=-14, mc=.5); r = random.Random(3); [leaf(1.5+.5*i, .3+.1*i, 1.5+.22*i, (), .7, (r.uniform(-40, 30), r.uniform(-30, 40), r.uniform(-30, 30))) for i in range(3)]; cam((.1, -3.9, 1.5), (.15, 0, 1.1), 38)
@im
def card_jump(): center(); Diary(x=-1.35, y=.5, turn=20, ex=.9, eo=1.2, mc=-.1, roll=-8); Card(x=.35, y=-.3, z=.22, turn=-4, lo=120, ro=150, lb=20, rb=10, mo=1.1, br=20, mc=.3, st=.8); lines(.35, .3, .85, 10, 1.05, 1.4, '#FFFFFF'); cam((.0, -4.0, 1.25), (.0, 0, 1.05), 38)
@im
def card_bot(): center(); ai(-1.0, .1, 0, 30, 'flat', 1.1, hr=8); Card(x=.75, y=0, turn=-22, lo=30, lb=70, ro=60, rb=90, mo=.4, br=16, ex=-.6); cam((.0, -4.0, 1.5), (-.05, 0, 1.1), 38)
@im
def card_proud(): center(); Card(x=0, y=0, bow=-8, lo=60, lb=100, ro=60, rb=100, mo=1.2, mc=1, br=12, mw=1.3); [box((.06, .06, .06), c, None, (x, -.1, z), (20, 40, 10), bev=.01) for x, z, c in ((-1, 1.5, '#F2C230'), (.95, 1.45, '#FFFFFF'), (1.1, .9, '#D8322F'), (-1.1, .8, '#FFFFFF'))]; cam((.1, -3.0, .95), (0, 0, .85), 38)
@im
def tread_in(): center(); Tread(x=1.15, y=.9, turn=-24, ht=10, lo=30, ro=30, **CALM); Card(x=-.95, y=0, turn=35, ex=.9, eo=1.15, mc=.1, br=-6); Diary(x=-2.2, y=.5, turn=35, ex=.9, eo=.8); cam((-.1, -5.6, 1.75), (-.1, 0, 1.3), 38)
@im
def card_ask(): center(); Tread(x=1.3, y=1.0, turn=-24, ht=-10, **CALM, ex=-.8); Card(x=-.15, y=-.3, turn=30, mo=.8, mc=.8, eo=1.25, lf=50, rf=50, lb=60, rb=60, bh=.5, ex=.7); cam((-.2, -4.3, 1.4), (.35, 0, 1.15), 38)
@im
def tread_cu(): center(); Tread(x=0, y=.4, turn=-6, hn=0, ro=40, rb=70, eo=.5, mc=-.15, br=-6, mo=.15); cam((.35, -3.5, 1.6), (.0, .3, 1.22), 38)
@im
def gossip(): center(); Diary(x=-.6, y=0, turn=18, ex=.8, ey=-.5, eo=.7, mc=-.2, rf=40, ro=-6, rb=100); Alarm(x=.55, y=-.1, turn=-24, ex=-.8, ey=.7, mo=.3, mw=.6, br=-8, lf=40, lb=90); cam((.0, -3.5, 1.3), (.0, 0, 1.0), 38)
@im
def sofa_happy():
    box((18, 9, .1), '#D9A566', None, (0, 0, -.05), bev=0); box((18, .1, 6), '#F4DDBB', None, (0, 2.6, 3), bev=0); Sofa(x=0, y=.6, eo=.0, mc=1); owner(.85, .25, .78).lie((.85, .25, .8), 90); light(380, .6, (1, .9, .75)); text("z", .25, '#FFFFFF', None, (-1.0, 0, 1.75)); text("Z", .4, '#FFFFFF', None, (-.75, 0, 2.05)); cam((.2, -4.9, 1.7), (0, .3, 1.15), 38)
@im
def phone_hand(): center(); Crate(x=-.1, y=.75); mail3(None, (.25, -.95, 1.02), (-8, 0, 4), .66); hand_hold(.25, -.82, .5, 1.03); cam((.2, -3.3, 1.35), (.12, 0, 1.02), 40)
@im
def snack_(): center(); ring(1.1, 'a'); Alarm(x=-1.55, y=-.6, turn=42, ex=.8, ey=-.3, br=-18, eo=1.25, mo=.5, mw=.6, mc=-.2, rf=70, ro=0, rb=0); Crate(x=.1, y=-.3, hand=.75, hx=26, hz=10); snack(.82, -1.25, 7); mailphone(None, (-.6, -1.3, .06), (90, 0, 20), .36, "", ()); cam((-.1, -5.0, 2.0), (-.05, 0, .85), 36)
@im
def plan_bad(): center(); Crate(x=1.1, y=.1, turn=-8); snack(1.3, -.8, 4); Plan(x=-.45, y=0, turn=-14, rf=30, ro=70, rb=0, lo=30, lb=90, mo=.9, br=24, mc=-.2, ex=-.7); cam((.2, -4.1, 1.5), (.25, 0, 1.15), 36)
@im
def check_plan(): center(); ai(-1.15, .1, 0, 40, 'flat', 1.15, rf=75, ro=-4); scanner(-.72, -.5, .98, 60); Plan(x=.5, y=0, turn=-12, ex=-.9, eo=1.2, mo=.2, mw=.7, rf=40, ro=10, rb=110, br=-16, mc=-.2, bow=-5); cam((-.2, -4.1, 1.5), (-.25, 0, 1.2), 38)
@im
def perfect(): burst('#F2B81F', '#F7CF55'); light(); Plan(x=0, y=0, bow=-6, lo=55, lb=100, ro=150, rb=0, mo=.9, mc=1, br=10, eo=.9, ey=.5); [text(t, .2, '#FFFFFF', None, (x, .3, z), (90, a, 0)) for t, x, z, a in (("5:00 기상", -1.5, 2.0, 8), ("5:01 명상", -1.6, 1.35, 4), ("5:02 깨달음", 1.65, 1.0, -6))]; cam((0, -4.0, 1.3), (0, 0, 1.25), 36)
@im
def greens():
    center(); q = dict(ey=.9, mc=.7, br=-6, bh=.3); ai(-3.1, .0, 0, 34, 'happy', 1.1, rf=85, ro=0); scanner(-2.75, -.55, .98, 60); b = empty(None, (-.1, -.9, .5), (0, 0, 0)); box((5.0, .02, .05), '#7BFFB0', b, (.2, 0, 0), bev=0, emit=1.5)
    for C_, x, y, z in ((Plan, -1.75, .6, 2.2), (Diary, -.5, .55, 1.95), (Card, .85, .5, 1.55), (Alarm, 1.95, .2, 1.6), (Tread, 3.1, 1.2, 2.45)): C_(x=x, y=y, turn=-6, **q); lamp_ok(x, y, z, 1.1)
    cam((.1, -6.0, 1.75), (.0, 0, 1.4), 36)
@im
def suspect():
    center(); q = dict(ex=.9, mc=-.1, br=-6); Plan(x=-2.3, y=.6, turn=14, **q); Diary(x=-1.1, y=.5, turn=14, **q); Card(x=2.95, y=.6, turn=-24, **{**q, 'ex': -.9}); Crate(x=1.15, y=.3, turn=-4); Alarm(x=-.35, y=-.45, turn=30, ex=.9, br=-22, eo=1.2, mo=.4, mw=.6, mc=-.4, rf=70, rb=10); [lamp_ok(x, .5, z) for x, z in ((-2.3, 2.15), (-1.1, 1.85), (2.95, 1.5))]
    e = empty(None, (1.15, .3, 1.6)); cyl(.2, .12, '#23262C', e, (0, 0, 0), (90, 0, 0)); ball(.16, '#6A7080', e, (0, -.06, 0)); text("?", .3, '#D8322F', None, (1.55, .2, 1.75)); cam((.3, -5.6, 1.7), (.3, 0, 1.15), 36)
# 3장 ─ 검사실
@im
def xray_cu(): lab(); xray(.1, 1.75, .8, 1.15); Card(x=-1.5, y=-.3, turn=28, rf=20, ro=120, rb=0, mo=.9, eo=1.3, mc=.2, ex=.8, ey=.6, bh=.5); cam((.0, -4.4, 1.5), (-.1, .3, 1.35), 36)
@im
def xray_bot(): lab(); xray(.6, 1.85, 1.0, .95); ai(-1.35, -.4, 0, 22, 'happy', 1.15, rf=40, ro=80, hr=6); cam((-.3, -4.2, 1.6), (-.3, .3, 1.4), 36)
@im
def monitor():
    booth(mon=False); box((3.0, .14, 2.0), '#15171B', None, (.35, 1.2, 1.42), bev=.06); box((2.84, .05, 1.84), '#10233A', None, (.35, 1.12, 1.42), bev=.02, emit=.5)
    for i in range(3): x = -.55+.9*i; box((.8, .03, .62), '#2FA45A', None, (x, 1.07, 1.95), bev=.03, emit=.6); text(f"{i+1}일", .2, '#FFFFFF', None, (x, 1.04, 2.08), emit=.6); text("성공", .2, '#FFFFFF', None, (x, 1.04, 1.84), emit=.6)
    box((2.7, .03, .48), '#D8322F', None, (.35, 1.07, 1.3), bev=.03, emit=.7); text("경고: 본인이 기대하기 시작함", .185, '#FFFFFF', None, (.35, 1.04, 1.3), emit=.7); text("메일 보내기: 차단 중, 3주째", .125, '#9FD8FF', None, (.35, 1.06, 0.87), emit=.6)
    Guard(x=-1.15, y=-.25, turn=24, lf=30, lb=90, rf=60, ro=10, rb=40, eo=1.15, br=-10, mc=-.4, ex=.8, ey=.5); cam((-.1, -4.4, 1.6), (.0, 0, 1.38), 38)
@im
def lever_(): booth(); Guard(x=.35, y=.0, turn=6, roll=-10, scale=1.25, rf=0, ro=118, rb=0, lf=60, lo=-30, lb=20, br=24, mc=-.7, mo=.7, eo=1.1); lever(1.85, .0, -.1); cam((.8, -4.2, 1.4), (.9, 0, 1.15), 38)
@im
def lab_plan(): lab(); xray(1.3, 1.9, 1.6, .8, False); Plan(x=-.4, y=-.2, turn=8, lo=50, ro=50, lb=70, rb=70, **WOW); cam((-.1, -3.8, 1.5), (.1, 0, 1.3), 38)
@im
def lab_bot(): lab(); xray(-1.3, 1.9, 1.6, .8); ai(.3, -.2, 0, -8, 'happy', 1.25, lf=50, rf=50, hu=-4); cam((.1, -3.3, 1.6), (.05, 0, 1.3), 38)
@im
def lab_near(): lab(); ai(0, 0, 0, 6, 'happy', 1.3, hu=-8, rf=60, ro=-20, lf=10, hr=-4); cam((.35, -2.9, 1.6), (0, 0, 1.4), 40)
@im
def lab_two(): lab(); Plan(x=.8, y=0, turn=-22, ex=-.8, eo=1.1, br=-12, mc=-.2, mo=.4, mw=.6, rf=30, rb=90); ai(-.95, .1, 0, 24, 'happy', 1.15, hr=-4, lf=10); cam((.0, -4.2, 1.5), (-.05, 0, 1.2), 38)
@im
def shrug(): lab(); ai(0, 0, 0, -4, 'flat', 1.3, hr=13, lf=40, lo=75, rf=40, ro=75); cam((.1, -3.4, 1.6), (0, 0, 1.3), 38)
@im
def oh_my(): lab(); Diary(x=.55, y=0, op=.97, turn=4, mark=True, eo=1.25, br=-20, bh=.5, mo=.5, mw=.6, mc=-.1, rf=60, ro=-10, rb=100); cam((.1, -3.8, 1.5), (.1, 0, 1.05), 38)
@im
def alarm_ok(): lab(); ai(-.85, .1, 0, 30, 'happy', 1.15, hu=-10, ht=-14, rf=70, ro=10); Alarm(x=.65, y=-.1, turn=-16, sq=1.06, lo=30, lb=100, ro=30, rb=100, rf=10, ex=-.5, ey=.7, eo=1.15, br=-16, bh=.4, mc=1); cam((.0, -3.9, 1.35), (-.1, 0, 1.05), 38)
@im
def card_sad(): lab(); Card(x=0, y=0, turn=-10, lf=50, lo=-14, lb=60, rf=50, ro=-14, rb=60, br=-22, mc=-.6, ey=-.7, mo=.2, mw=.7); cam((-.3, -2.9, 1.05), (0, 0, .78), 38)
@im
def sign_up(): lab(); Card(x=.85, y=-.1, turn=-24, br=-22, mc=-.5, ex=-.7, ey=.5, lo=20, ro=20); ai(-.85, .1, 0, 16, 'happy', 1.2, rf=40, ro=50, hr=5); cam((.0, -4.0, 1.5), (-.05, 0, 1.15), 38)
@im
def towel_(): lab(); Card(gl=-82, gr=-82, x=-.55, y=-.3, z=-.24, turn=12, bow=-10, br=-24, mc=-.9, ey=.4, ex=.6, lo=40, ro=40, tear=1); t = Tread(x=1.25, y=.9, turn=-38, ht=-8, lf=70, lo=30, lb=0, eo=.7, br=-16, mc=.3, ex=-.6, ey=-.5); towel(None, (.35, -.1, .95), '#F7A8B8', (0, 0, 40)); cam((.2, -4.6, 1.5), (.25, 0, .95), 38)
@im
def stamp_(): lab(); belt(.3, .5, 4.2); Crate(x=.45, y=.45, z=.55); ai(-1.25, -.15, .05, 26, 'happy', 1.2, rf=95, ro=20, hr=5); e = empty(None, (-.42, -.85, 1.62), (-70, 0, 20)); box((.5, .22, .09), '#D8322F', e, (0, 0, -.1), bev=.02); cyl(.06, .34, '#8A5A34', e, (0, 0, .1)); ball(.1, '#8A5A34', e, (0, 0, .28)); text("쾅", .42, '#FFE27A', None, (1.62, -.2, 1.72), (90, -10, 0), emit=.5); cam((.15, -3.9, 1.6), (.1, 0, 1.25), 38)
@im
def plan_hope(): lab(); Plan(x=0, y=0, turn=10, lf=45, rf=45, lo=-14, ro=-14, lb=60, rb=60, eo=1.2, br=-24, mc=-.3, mo=.3, mw=.6, ex=-.5); cam((.1, -3.4, 1.5), (0, 0, 1.2), 40)
@im
def collapse():
    lab(); ai(-.05, .7, .0, 0, 'happy', 1.2, lf=30, rf=30, hr=5); q = dict(br=-26, mc=-.9, lo=35, ro=35, sq=.92, ey=.2, gl=-82, gr=-82, z=-.24)
    Plan(x=-1.75, y=-.3, turn=20, bow=-8, roll=-6, ex=.5, **q); Diary(x=1.35, y=-.4, turn=-14, bow=-8, roll=5, ex=-.5, **q); Card(x=2.6, y=-.3, turn=-24, bow=-8, ex=-.6, **q); Alarm(x=-.75, y=-1.0, turn=10, roll=14, **{**q, 'z': -.1}); cam((.45, -5.8, 1.9), (.45, 0, 1.0), 36)
@im
def fake_(): lab(); belt(0, .3, 4); Crate(x=0, y=.2, z=.55, k_eye=1, ey=1, ex=.1, eo=1.1, sq=1.02); text("드르렁?", .2, '#FFFFFF', None, (1.35, -.3, 1.5), (90, -10, 0), emit=.3); cam((.0, -3.3, 1.45), (.05, 0, 1.2), 38)
# 4장 ─ 바꿀 게 이쪽이네
@im
def exchange(): desk_set(turn=32, hr=4); Crate(x=.95, y=.5, turn=-8); Plan(x=-.75, y=.0, turn=-36, lf=75, lo=0, lb=10, rf=20, ro=40, rb=80, mo=.7, br=18, mc=-.3, ex=-.4); cam((-.4, -4.9, 1.75), (-.9, .3, 1.4), 38)
@im
def stock1(): desk_set(turn=34, rf=60, ro=20, hr=-4); Crate(x=-.25, y=.45, turn=-16, scale=.95); box((1.5, .08, .8), '#15171B', None, (-.35, .9, 1.95), bev=.04); text("주인 재고: 1", .19, '#FFD24A', None, (-.35, .84, 2.1), emit=1); text("계획표: 7장째", .17, '#FF7A6A', None, (-.35, .84, 1.8), emit=1); cam((-.7, -4.2, 1.8), (-1.25, .3, 1.4), 38)
@im
def allme(): wallsix(); Plan(x=.1, y=-.9, turn=6, eo=1.3, br=-22, mc=-.4, mo=.4, mw=.6, ex=.1, sq=.97, lf=40, rf=40, lb=90, rb=90); cam((.1, -5.5, 1.6), (.1, 0, 1.6), 36)
@im
def card_point(): center(); Crate(x=1.1, y=.1, turn=-8); Card(x=-.65, y=-.2, turn=22, rf=35, ro=65, rb=0, lo=20, mo=.4, mw=.6, mc=-.1, br=-12, ex=.8, eo=1.15); text("드르렁...", .2, '#2E6FB7', None, (1.25, 0, 1.45), (90, -8, 0)); cam((.2, -4.2, 1.45), (.25, 0, 1.0), 38)
@im
def pat(): center(); Crate(x=.35, y=.05, turn=-6); ai(-.85, .1, 0, 24, 'happy', 1.2, rf=35, ro=105, hr=6); lines(.0, -.1, 1.38, 4, .1, .24, '#FFFFFF', 30, 150); cam((-.2, -4.0, 1.55), (-.1, 0, 1.08), 38)
@im
def allhow(): center(); q = dict(eo=1.35, br=-10, bh=.7, mc=0, mo=1.3, mw=.8, lo=60, ro=60, lb=70, rb=70); Diary(x=-1.5, y=.3, turn=12, **q); Plan(x=-.1, y=.5, turn=0, **q); Card(x=1.35, y=.1, turn=-12, **q); Alarm(x=-.75, y=-.7, turn=6, **q); Tread(x=2.9, y=1.5, turn=-22, **{**q, 'eo': 1.1}); cam((.3, -4.7, 1.35), (.3, 0, 1.25), 36)
@im
def crate_eyes(): center(); ring(1.3, 'a'); Crate(x=0, y=-.5, k_eye=1, eo=1.25, sq=1.02); cam((0, -3.7, 1.15), (0, 0, .8), 38)
@im
def feet(): center(); q = dict(ex=.9, ey=-.6, eo=.85, br=-4, mc=-.2); Diary(x=-2.3, y=.9, turn=28, **q); Plan(x=-.9, y=1.1, turn=22, **q); Alarm(x=.2, y=1.0, turn=18, **q); Crate(x=1.55, y=-.3, legs=1, k_eye=1, ex=1, eo=.9, turn=30, st=.7); ai(-3.4, .5, 0, 30, 'flat', 1.1); cam((.0, -5.5, 1.6), (-.1, 0, 1.15), 36)
@im
def run(): center(); Tread(x=1.2, y=.3, turn=-88, lau=False, ht=62, eo=1.2, mo=.7, mc=.5, br=-10, bh=.4); Crate(x=.35, y=.3, z=.2, legs=1, turn=52, roll=8, k_eye=1, eo=1.3, st=1); fly_laundry(); [box((.7, .03, .035), '#FFFFFF', None, (-1.9+.1*i, -.1, .55+.35*i), bev=.01, emit=.3) for i in range(4)]; Alarm(x=-2.7, y=-.3, turn=35, ex=.9, eo=1.3, mo=.9, mw=.7, mc=0, lo=130, ro=130); cam((-.2, -5.4, 1.5), (-.2, 0, 1.25), 36)
@im
def tread_joy(): center(); Tread(x=.3, y=.6, turn=-12, lau=False, ht=6, tear=1, eo=1.15, br=-22, mc=.8, mo=.7, bh=.4, lf=40, rf=40, lb=90, rb=90); [sock(None, p, c, a) for p, c, a in (((-1.1, .2, 1.9), '#58B86B', (30, 70, 40)), ((1.5, .1, 1.3), '#F28A2E', (0, 50, 20)))]; cam((.1, -3.6, 1.6), (.2, .3, 1.3), 38)
@im
def cheer(): center(); Card(x=.1, y=-.2, z=.2, lo=150, ro=150, lb=5, rb=5, mo=1.3, mc=1, br=-8, bh=.6, mw=1.2, tear=1); Diary(x=-1.35, y=.4, turn=12, ex=.6, eo=1.1, mc=.9, lo=110, ro=110, lb=50, rb=50); Alarm(x=1.45, y=.1, turn=-14, lo=130, ro=130, mo=.7, mc=.9); confetti(0); sock(None, (.9, .1, 2.05), '#F28A2E', (0, 60, 20)); cam((.05, -4.0, 1.3), (.05, 0, 1.1), 36)
@im
def fly():
    center(op=100); c = Crate(x=3.2, y=1.0, z=1.15, legs=1, turn=0, roll=24, scale=.72, k_eye=0); c.root.rotation_euler = (R(-20), R(24), R(160)); [box((.9, .03, .04), '#FFFFFF', None, (1.5+.12*i, .6, 1.2+.28*i), (0, 0, 20), bev=.01, emit=.4) for i in range(4)]
    Tread(x=-.2, y=.5, turn=-60, lau=False, ht=50, eo=1.3, mo=.5, mw=.6, mc=0, br=-16); ai(1.4, -.9, 0, 120, 'flat', 1.0, rf=80, ht=10); cam((1.4, -6.0, 1.75), (1.75, 0, 1.35), 36)
# 5장 ─ 창고
@im
def storage_wide():
    storage(); plate(0, 2.6, 2.75); c = Crate(x=0, y=0, legs=1); c.root.rotation_euler = (R(180), R(10), R(10)); c.root.location = (.45, .0, 1.55); text("쿵", .4, '#FFFFFF', None, (1.6, -.1, 1.3), emit=.5); q = dict(eo=1.2, br=-18, mc=-.4); ai(-1.0, .5, 0, 20, 'flat', 1.1, rf=40, ro=40); Plan(x=-2.5, y=-.2, turn=35, ex=.6, **q, scale=.9); Card(x=2.75, y=-.3, turn=-35, ex=-.6, **q); cam((.1, -6.2, 1.9), (.1, 0, 1.45), 36)
@im
def sib_wake(): storage(False); sis_shelf((0, .75, 0, 0, 0)); cam((.0, -3.0, 1.75), (-.05, .5, 1.45), 36)
@im
def sisters(): storage(False); sis_shelf((0, .9, 0, 0, 0)); Diary(x=-2.0, y=-.5, turn=32, ex=.7, ey=.6, eo=1.3, br=-22, mc=-.2, mo=.5, mw=.6, lf=40, lo=-10, lb=90); cam((-.2, -5.0, 1.75), (-.35, .3, 1.4), 36)
@im
def sib_five(): storage(False); sis_shelf(OPEN); cam((1.0, -4.5, 1.8), (1.0, .5, 1.5), 36)
@im
def sis_cu(): storage(False); sis_shelf(OPEN); Diary(x=-1.35, y=-.5, turn=24, scale=.9, ex=.7, ey=.6, eo=1.1, br=-20, mc=-.1, mo=.3, mw=.6, z=.15, lf=40, rf=40, lb=90, rb=90); cam((-.4, -3.6, 1.6), (-.35, .5, 1.35), 38)
@im
def sib_youngest(): storage(False); sis_shelf((.7, .9, .6, .7, 1.1), 4); cam((2.6, -3.2, 1.75), (2.75, .5, 1.45), 36)
@im
def wow4(): storage(); Diary(x=0, y=-.2, turn=12, eo=1.35, mo=.6, mw=.6, mc=.6, br=-10, bh=.7, lf=50, rf=50, lb=95, rb=95, ey=.3); cam((.2, -3.2, 1.35), (0, 0, 1.05), 40)
@im
def sis_proud(): storage(False); s = sis_shelf(OPEN); s[1].pose(eo=.5, mc=.9, mo=.25, br=-4, bh=.4, lo=50, lb=110, ro=50, rb=110, y=.55); cam((-.3, -2.8, 1.75), (-.08, .7, 1.45), 42)
@im
def mirror_(): storage(); Plan(x=-.95, y=0, turn=32, eo=1.15, ex=.6, br=-10, mc=-.2, mo=.4, rf=60, rb=20, ro=0); Plan(x=.95, y=0, turn=-32, dusty=True, eo=.45, ex=-.6, br=-10, mc=-.2, lf=10); text("2032", .16, '#8D8A86', None, (1.35, -.62, 1.98), (90, 0, -32)) if 0 else None; cam((0, -4.6, 1.5), (0, 0, 1.25), 38)
@im
def what5(): storage(); Plan(x=-.1, y=0, turn=18, eo=1.25, br=-20, mc=-.5, mo=.5, mw=.7, lf=50, rf=50, lb=70, rb=70, ex=.5); cam((.1, -3.4, 1.5), (0, 0, 1.25), 40)
@im
def future_plan(): storage(); Plan(x=.2, y=0, turn=-12, dusty=True, eo=.35, br=-14, mc=-.1, mo=.3, mw=.4, ro=60, rb=40, rf=20, lo=10); rr = random.Random(6); [ball(rr.uniform(.03, .1), '#C4C0B8', None, (.2+(1 if i % 2 else -1)*rr.uniform(.72, 1.25), rr.uniform(-.6, -.2), rr.uniform(.9, 1.95))) for i in range(34)]; text("풀썩", .2, '#FFFFFF', None, (1.02, -.75, 2.02), (90, -10, 0), emit=.4); cam((-.1, -3.5, 1.5), (.1, 0, 1.3), 40)
@im
def oldbox():
    box((26, 20, .1), '#2B3048', None, (0, 4, -.05), bev=0); box((26, .1, 9), '#14182A', None, (0, 5, 4), bev=0); light(60, .22, (.8, .88, 1), (.5, .6, 1)); spot(0, 330, (.8, .9, 1), -1.0, 5); r = random.Random(4); shelf(-3.2, 2.4, r); shelf(3.2, 2.4, r)
    Crate(x=0, y=.2, c='#8C7350', old=True, scale=1.25); text("z", .22, '#C9D6EE', None, (-.5, -.5, 1.65)); text("Z", .32, '#C9D6EE', None, (-.85, -.4, 1.95)); cam((.15, -4.1, 1.25), (0, 0, 1.05), 36)
@im
def alarm_fear(): storage(); Alarm(x=0, y=0, turn=-14, lf=40, lo=-10, lb=110, rf=40, ro=-10, rb=110, eo=1.3, br=-26, mc=-.7, mo=.3, mw=.8, ex=-.7); Plan(x=1.2, y=.5, turn=-20, br=-20, mc=-.5, ex=-.7, eo=1.1); cam((-.1, -3.0, 1.05), (.2, 0, .85), 38)
@im
def backoff(): storage(); Crate(x=1.1, y=.9, c='#8C7350', old=True, scale=1.15, turn=-10); ai(-.62, -.5, 0, 10, 'flat', 1.1, hu=-8, ht=-20); Crate(x=-1.75, y=.3, legs=.5, k_eye=1, eo=1.3, ex=.9, turn=14, roll=-4, scale=.9); cam((-.35, -5.1, 1.6), (-.4, 0, 1.05), 36)
@im
def sidedoor():
    dark('#39415A', '#1B2036'); light(90, .25, (.8, .88, 1), (.5, .6, 1)); box((2.0, .1, 2.8), '#8792A6', None, (.9, 2.3, 1.4), bev=.02); box((1.7, .1, 2.6), '#F6C66A', None, (.9, 2.27, 1.3), bev=0, emit=.35); box((1.5, .02, .1), '#8A5A34', None, (.9, 2.2, .75), bev=0); [box((.1, .02, .7), '#6B4327', None, (.9+k*.6, 2.2, .36), bev=0) for k in (-1, 1)]; cyl(.32, .2, '#23262C', None, (.9, 2.15, 2.25), r2=.08); cyl(.3, .03, '#FFF6D0', None, (.9, 2.15, 2.14), emit=5); cyl(.62, 1.25, '#FFDf90', None, (.9, 2.215, 1.5), seg=40, r2=.2, emit=.5).scale = (1, .02, 1)
    l = bpy.data.lights.new('d', 'AREA'); l.energy = 160; l.size = 1.6; l.color = (1, .85, .55); o = link(bpy.data.objects.new('d', l), None, (.9, 1.9, 1.6)); o.rotation_euler = (R(-75), 0, 0)
    ai(-.75, .9, 0, 20, 'happy', 1.15, rf=40, ro=80); Crate(x=.95, y=-.1, legs=.5, scale=.62, k_eye=0, turn=168); text("탁", .28, '#FFE27A', None, (2.15, 2.0, 2.2), emit=.5); cam((.3, -4.6, 1.6), (.3, 0, 1.25), 36)
# 6장 ─ 수리대
@im
def bench_wide(): workshop(); bench(.1); Crate(x=-.25, y=.1, z=.52, k_eye=1, eo=1, scale=.9); leaf(.72, -.5, .535, (), .55, (-90, 0, 8)); pen(1.05, -.5, .58, (80, 0, 40), .8); q = dict(mc=.2, br=-4, ey=.3); Plan(x=-2.0, y=0, turn=30, ex=.7, **q); Diary(x=-3.2, y=.4, turn=30, ex=.7, **q); Card(x=3.1, y=.3, turn=-30, ex=-.7, **q); Alarm(x=1.95, y=-.5, turn=-30, ex=-.7, **q); ai(1.75, 1.1, 0, -22, 'happy', 1.1); cam((0, -6.3, 1.9), (0, 0, 1.35), 36)
@im
def crate_ask(): workshop(); bench(0); Crate(x=0, y=0, z=.52, k_eye=1, eo=1.1, ey=.7, sq=.96); cam((-.2, -3.2, 1.55), (0, 0, 1.1), 38)
@im
def plug():
    workshop(); ai(-1.45, .1, 0, 20, 'happy', 1.2, rf=60, ro=50, hr=-5); p = empty(None, (.55, -.1, 1.35), (0, 3, 0)); box((2.2, .05, 1.75), '#8A5A34', p, bev=.02); box((2.05, .02, 1.6), '#FFF6D8', p, (0, -.03, 0), bev=0)
    m = owner(0, 0, 0, 0, 'grin'); m.root.parent = p; m.root.location = (-.35, -.06, -.68); m.root.scale = (.68, .1, .68); m.arm('l', 0, 130, 0); m.arm('r', 0, 130, 0)
    box((.3, .03, .36), '#FFFFFF', p, (.72, -.055, .05), bev=.02); [box((.04, .03, .09), INK, p, (.72+k*.06, -.075, .05), bev=.005) for k in (-1, 1)]; pts = [(-.1, -.3), (.15, -.42), (.4, -.3), (.55, -.05), (.72, .0)]
    for a, b in zip(pts, pts[1:]): v = Vector((b[0]-a[0], 0, b[1]-a[1])); e = cyl(.022, v.length+.03, INK, p, ((a[0]+b[0])/2, -.1, (a[1]+b[1])/2), seg=10); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = v.to_track_quat('Z', 'Y')
    text("100%", .2, '#2FA45A', p, (.65, -.06, .5)); cam((-.2, -4.1, 1.5), (-.2, 0, 1.25), 38)
@im
def dream(): workshop(); ai(0, 0, .1, -6, 'happy', 1.3, hr=10, lf=70, lo=-24, rf=70, ro=-24); p = empty(None, (0, -.75, .98), (-6, 4, 0)); box((.92, .03, .74), '#8A5A34', p, bev=.02); box((.82, .02, .64), '#FFF6D8', p, (0, -.02, 0), bev=0); [box((a, .02, b), c_, p, (x-.12, -.035-.004*i, z), bev=.005) for i, (a, b, c_, x, z) in enumerate(((.2, .26, '#CF2127', 0, -.1), (.17, .15, SKIN, 0, .1), (.2, .05, '#15161A', 0, .19), (.13, .06, '#15161A', 0, .23), (.17, .035, '#15161A', 0, .12), (.26, .025, INK, .24, -.12), (.1, .13, '#FFFFFF', .38, -.05)))]; [heart(None, (x, -.2, z), s) for x, z, s in ((-.95, 1.9, .9), (.95, 1.95, 1.2), (1.2, 1.5, .7))]; cam((.1, -3.4, 1.6), (0, 0, 1.3), 38)
@im
def scrib_plan(): workshop(); bench(-.3, .5, 3.4); scrib(.12, -.55, -.6, s=.8); Plan(x=-.6, y=.5, z=.1, turn=-4, bow=10, rf=60, ro=-24, rb=10, lo=75, lb=60, mo=1.1, br=26, mc=-.2, ey=-.5); pen(-.7, -.15, .6, (30, -30, 0)); pok(1.05, .58); cam((.1, -4.0, 1.9), (.15, 0, 1.2), 36)
@im
def scrib_card(): workshop(); bench(-.3, .5, 3.4); scrib(.4, -.55, -.6, s=.8); Card(x=-.75, y=.35, z=.35, turn=4, rf=60, ro=-14, rb=10, lo=130, lb=10, mo=1.2, br=22, mc=.3); pen(-.25, -.2, .6, (20, 20, 0)); pok(1.05, .42); cam((.1, -4.0, 1.9), (.1, 0, 1.1), 36)
@im
def scrib_tread(): workshop(); bench(-.9, .5, 3.2); scrib(.8, -.45, -1.0, s=.8); Tread(x=-.55, y=1.0, turn=0, lau=True, rf=20, ro=150, rb=0, mo=.15, **CALM, ey=-.3); Diary(x=-1.95, y=.6, turn=26, roll=-10, ex=.7, br=16, mc=-.5, eo=.8, lf=60, rf=60); pok(1.0, .28, y=-.9); cam((-.1, -4.6, 1.95), (-.05, .3, 1.3), 36)
@im
def shrink(): workshop(); bench(-.1, .5, 2.6); scrib(1, -.35, -.3, s=.85); Crate(x=.72, y=-.4, z=.52, scale=.17, k_eye=1, eo=1.3, ey=.5); Alarm(x=1.75, y=-.1, turn=-45, ex=-.6, ey=-.3, br=-24, eo=1.25, mo=.5, mw=.6, mc=-.3, z=.1, lf=60, lb=10, scale=.95); cam((.35, -3.5, 1.7), (.45, 0, .95), 36)
@im
def stop_(): workshop(); bench(.0, .5, 2.4); scrib(1, -.4, -.25, s=.6); Crate(x=.5, y=-.35, z=.52, scale=.17, k_eye=1, ey=.6, eo=1.2); ai(0, 1.15, .1, 0, 'flat', 1.2, lf=30, rf=50, hu=-10); q = dict(ey=-.7, eo=1.2, br=-16, mc=-.2); Plan(x=-1.95, y=.2, turn=28, ex=.6, **q); Card(x=2.0, y=.1, turn=-28, ex=-.6, **q); cam((0, -4.9, 1.75), (0, 0, 1.2), 36)
@im
def hands_up(): workshop(); q = dict(br=-22, mc=-.3, eo=.9, ex=.2, ey=.4, lf=40, lo=-8, lb=100); Plan(x=-1.75, y=.3, turn=10, ro=150, rb=20, **q); Diary(x=-.45, y=.2, turn=4, ro=150, rb=20, **q); Card(x=.95, y=.1, turn=-6, ro=140, rb=20, **q); Tread(x=2.5, y=1.2, turn=-14, lau=True, ro=140, rb=20, **{**q, 'lb': 60}); Alarm(x=-1.1, y=-.7, turn=6, **{**q, 'lf': 5, 'lb': 5}); cam((.3, -5.4, 1.6), (.3, 0, 1.2), 36)
@im
def hand_pen():
    dark('#3B3350', '#1D1930'); light(70, .2, amb=(.6, .6, 1)); spot(0, 420, y=-1.4, z=4.5); bench(-.2, .5, 2.8); Crate(x=-.1, y=.35, z=.52, hand=1, hx=8, hz=14, scale=1.02, sq=1.05); pen(-.02, -.78, .77, (35, 22, 0), .9); leaf(.05, -.66, .535, (), .8, (-90, 0, 4)); text("두둥!", .42, '#E2352B', None, (1.32, -.2, 1.35), (90, -12, 0), emit=.6); cam((.35, -3.5, 1.75), (.1, 0, 1.0), 38)
@im
def read1(): workshop(); Diary(x=0, y=.1, z=.3, turn=-4, lf=55, lo=-6, lb=20, rf=55, ro=-6, rb=20, ex=-.1, ey=-.9, eo=.9, mo=.3, mc=.4, br=-16); leaf(.0, -.62, .68, ("화요일", "내가 만든 걸", "사람들한테", "보여 준다"), .6, (-14, 0, 0), w=1.3, h=1.1, size=.17); cam((-.1, -3.3, 1.45), (0, 0, 1.0), 38)
@im
def phone_out(): workshop(); bench(-.1, .5, 2.8); Crate(x=.75, y=.2, z=.52, k_eye=1, eo=.8, ex=-.6, ey=-.3, turn=-6, scale=.9); mail3(None, (.2, -.95, 1.2), (-8, 0, 0), .68, True); hand_hold(.2, -.82, .68, .95); ai(-1.55, .25, .1, 32, 'happy', 1.15, hu=-8, hr=6, lf=20); leaf(-.62, -.75, .98, ('내가 만든 걸', '사람들한테', '보여 준다'), .72, (-8, 0, -3), w=1.0, h=.85, size=.16); cam((-.15, -4.0, 1.6), (-.2, 0, 1.2), 38)
@im
def crate_shy(): workshop(); bench(0); Crate(x=0, y=0, z=.52, k_eye=1, eo=.65, ey=-.8, ex=-.5, sq=.93, roll=3); cam((.1, -3.0, 1.45), (0, 0, 1.05), 38)
@im
def today(): workshop(); bench(.1, .5, 2.2); ai(-.95, .3, .1, 24, 'happy', 1.2, rf=100, ro=10, hr=6); Crate(x=.6, y=.1, z=.52, k_eye=1, ex=-.8, ey=.6, turn=-14, scale=.85); cam((-.2, -4.0, 1.7), (-.1, 0, 1.25), 38)
@im
def too_small(): workshop(); Plan(x=0, y=0, turn=8, bow=5, lf=50, lo=20, lb=40, rf=10, ro=80, rb=60, mo=1.0, br=-6, bh=.5, mc=-.4, eo=1.25, ex=-.3); cam((.1, -3.4, 1.4), (-.05, 0, 1.25), 38)
@im
def shut_up(): workshop(); Plan(x=.75, y=0, turn=-14, ex=-.6, ey=-.2, eo=1.25, br=-18, mc=-.1, mw=.35, lo=4, ro=4, lb=0, rb=0, sq=1.04); ai(-.95, 0, .05, 28, 'happy', 1.2, rf=95, ro=6, hr=6); cam((-.1, -3.9, 1.5), (-.1, 0, 1.2), 38)
# 7장 ─ 한 칸
@im
def one_box(): workshop(); bench(.8, .5, 3.4); Crate(x=1.25, y=.6, z=.52, k_eye=1, ex=-.8, turn=-14, scale=.8); Plan(x=-.45, y=-.35, turn=14, rf=35, ro=-12, rb=75, lo=20, ex=.9, ey=-.1, br=-20, mc=.1, mo=.2, mw=.6, eo=1.1); cam((.1, -4.0, 1.5), (.3, 0, 1.2), 38)
@im
def fold2(): workshop(); Card(x=1.25, y=.1, turn=-26, lo=120, ro=120, lb=50, rb=50, mo=1.3, eo=1.35, br=-18, mc=-.3, ex=-.7, bh=.5); Plan(fold=1, x=-.45, y=-.1, turn=12, lo=40, ro=40, lb=90, rb=90, br=14, mc=.6, ex=.3); text("착", .34, '#F7C948', None, (-1.1, 0, 1.5), (90, 10, 0), emit=.5); cam((.2, -3.9, 1.3), (.25, 0, .95), 38)
@im
def note_(): workshop(); Note(x=0, y=0, lo=50, lb=95, ro=50, rb=95, mc=1, br=6, scale=1.25, ey=.4); spot(0, 200, y=-1.5); cam((.0, -2.6, .85), (0, 0, .62), 38)
@im
def soft(): workshop(); Alarm(x=.45, y=0, turn=-18, lf=40, lo=-6, lb=100, mo=.25, mw=.6, mc=.5, br=-16, ex=-.6, ey=-.3); Note(x=-.5, y=-.25, turn=18, mc=.9, ex=.7, ey=.5); cam((.0, -3.0, 1.05), (.05, 0, .7), 38)
@im
def whatdo(): workshop(); Card(x=.55, y=0, turn=-20, lo=40, ro=40, lb=80, rb=80, mo=.5, br=-10, ex=-.6, ey=.5); ai(-.95, .1, 0, 26, 'happy', 1.1, lf=20); cam((-.1, -3.8, 1.4), (-.15, 0, 1.05), 38)
@im
def wait_bot(): workshop(); ai(-.2, 0, .1, 12, 'happy', 1.3, rf=70, ro=-4, hr=6, hu=-6); cam((.1, -3.4, 1.6), (0, 0, 1.3), 38)
@im
def waitpro(): workshop(); Card(gl=-82, gr=-82, x=0, y=0, z=-.24, turn=-6, bow=-8, lo=55, lb=110, ro=55, rb=110, mo=.5, mc=.9, br=14, eo=.7); cam((-.2, -3.0, 1.0), (0, 0, .6), 38)
@im
def pop(): workshop(); boxed('flat', nod=-8, turn=14, eo=.5, mc=-.1, lo=10); cam((.0, -5.0, 1.9), (-.35, 0, 1.68), 36)
@im
def guard_alarm(): booth(True, False); Guard(x=-.1, y=.2, lo=130, ro=130, lb=20, rb=20, mo=1.3, eo=1.3, br=18, mc=-.5, mw=1.2); text("망신 감지!", .34, '#FFFFFF', None, (-.1, 1.2, 2.02), emit=1); bezel(cam((-.1, -4.2, 1.5), (0, 0, 1.25), 36))
@im
def tomorrow(): workshop(); boxed('open', nod=6, turn=28, br=10, mc=-.4, rf=60); Alarm(x=1.55, y=-.3, z=.1, turn=-28, ex=-.7, ey=.8, br=-20, mc=-.2, lf=40, lb=90); cam((.0, -4.9, 1.9), (-.1, 0, 1.68), 36)
@im
def crack():
    workshop(); box((1.7, .1, 2.6), '#8792A6', None, (0, 2.3, 1.3), bev=.02); box((1.4, .1, 2.35), '#05060B', None, (0, 2.27, 1.18), bev=0); e = empty(None, (-.7, 2.2, 0), (0, 0, -58)); box((1.35, .08, 2.35), '#4C5668', e, (.68, 0, 1.18), bev=.02); ball(.06, '#E3B23C', e, (1.2, -.08, 1.1)); sign("수리 안 하신 분들", .2, 1.75, .36, '#F2C230', INK, None, (0, 2.2, 2.8)); Crate(x=.35, y=1.75, c='#8C7350', old=True, scale=.5, turn=-6); text("내일부터...", .22, '#C9D6EE', None, (.7, 1.3, 1.1), (90, -6, 0), emit=.8); cam((.5, -2.5, 1.6), (.2, 2, 1.38), 36)
@im
def note_help(): workshop(); bench(-.1, .5, 2.6); p = mail3(None, (0, .1, 1.5), (0, 0, 0), .98); box((.8, .05, .22), '#F2B705', p, (0, -.1, -.79), bev=.05); text("보내기", .16, INK, p, (0, -.135, -.79)); finger(None, (.5, -.3, .74), (0, -62, 0), .7); Note(x=-.62, y=-.5, z=.5, scale=.66, lo=60, ro=120, lb=20, rb=20, mc=.9, mo=.4, ey=.9, ex=.8); cam((.1, -3.5, 1.6), (.08, 0, 1.3), 38)
@im
def silence(): workshop(); boxed('flat', nod=-12, eo=1.3, mc=0, br=-10, mw=.4, lo=4, ro=4); q = dict(eo=1.3, mc=0, br=-10, bh=.5, mw=.4); Note(x=-.55, y=-1.3, **q, ex=.3, ey=.8); Diary(x=-2.9, y=.3, turn=25, ex=.6, ey=.5, **q); Card(x=1.75, y=-.4, turn=-25, ex=-.6, ey=.6, **q); Tread(x=3.0, y=1.1, turn=-25, lau=False, ex=-.5, ey=-.6, **q); sock(None, (2.6, -.6, .28), '#F28A2E', (0, 20, 30)); text("툭", .22, '#FFFFFF', None, (3.0, -.6, .6), emit=.4); cam((.1, -6.1, 2.0), (.0, 0, 1.5), 34)
@im
def ding(): workshop(); Diary(x=-.45, y=0, z=.12, turn=14, ex=.7, ey=.1, eo=1.3, mo=.7, mc=.8, br=-10, bh=.6, lo=70, ro=60, lb=50, rb=30, st=.5, roll=-4); p = mailphone(None, (.85, 0, 1.15), (0, 9, -10), .85, "띠링!", (), None, '#2FA45A'); text("새 답장 1", .2, INK, p, (0, -.075, 0)); lines(.87, .1, 1.15, 10, 1.0, 1.25, '#FFE27A'); cam((.1, -3.8, 1.45), (.1, 0, 1.15), 38)
@im
def reply(): workshop(); Diary(x=-.75, y=.1, turn=18, ex=.6, ey=.3, eo=1.25, mo=.5, mw=.7, mc=-.2, br=-14, rf=70, ro=10, rb=10); mailphone(None, (.65, 0, 1.12), (0, 4, -8), .95, "친구 답장", ("야, 드디어!", "", "근데... 영상이", "안 붙어 있는데?"), None, '#2FA45A'); cam((.0, -3.8, 1.45), (-.05, 0, 1.15), 38)
@im
def booth_boom(): booth(True, False); Guard(x=.0, y=-.1, z=.15, turn=-6, lf=20, lo=150, ro=150, rb=0, lb=0, mo=1.5, eo=1.35, br=-20, mc=-.3, mw=1.2, st=.7); text("망신 발생!!", .36, '#FFFFFF', None, (-.1, 1.2, 2.02), emit=1); lines(0, .4, 1.2, 12, 1.2, 1.55, '#FFE27A'); bezel(cam((.1, -4.1, 1.3), (0, 0, 1.25), 36))
@im
def again(): workshop(); boxed('grin', nod=-8, turn=10, x=.15, st=1, rf=90, ro=20, eo=1.3, mo=.8, br=20); q = dict(eo=1.3, br=-16, bh=.4, mc=-.2); Card(x=1.75, y=-.1, z=.2, turn=-35, ex=-.7, ey=.5, lf=80, lo=10, lb=10, **q); cam((.0, -5.0, 1.9), (-.1, 0, 1.66), 36)
@im
def guard_done(): booth(mon=False); Guard(x=.35, y=.0, turn=2, scale=1.25, rf=0, ro=125, rb=0, lo=8, eo=1.3, br=-18, mc=-.1, mo=.35, mw=.6, ex=-.5); lever(1.85, .0, -.1); text("?", .5, '#FFFFFF', None, (-.5, .2, 1.45), (90, -12, 0), emit=.6); bezel(cam((.75, -4.9, 1.4), (.85, 0, 1.2), 38))
@im
def reply2():
    workshop(); c = empty(None, (-1.55, 1.2, 1.75)); c.scale = (.85,)*3; cyl(.5, .1, INK, c, (0, 0, 0), (90, 0, 0)); cyl(.44, .11, '#FFFFFF', c, (0, -.01, 0), (90, 0, 0)); box((.05, .02, .32), INK, c, (.05, -.08, .12), (0, 24, 0), bev=0); box((.045, .02, .22), INK, c, (.08, -.08, -.04), (0, 115, 0), bev=0)
    for i in range(12): a = math.pi*(.1+1.3*i/12); box((.13, .02, .02+.05*i/12), '#F7C948', c, (.62*math.cos(a), -.05, .62*math.sin(a)), (0, -math.degrees(a)+90, 0), bev=0, emit=.4)
    Diary(x=-.55, y=.0, turn=18, ex=.6, ey=.3, mo=.5, mc=1, br=-10, bh=.4, rf=70, ro=10, rb=10, tear=1, scale=.9); p = mailphone(None, (.8, 0, 1.15), (0, 4, -8), .98, "친구 답장", (), None, '#2FA45A'); thumb(p, .22); text("잘 봤어.", .2, INK, p, (0, -.075, -.26)); text("다음 편은?", .2, '#2FA45A', p, (0, -.075, -.54)); cam((.0, -3.9, 1.5), (-.05, 0, 1.25), 38)
@im
def guard_end(): booth(mon=False); Guard(x=.1, y=-.1, turn=-4, scale=1.15, lo=8, ro=8, lb=2, rb=2, bow=6, eo=1.1, br=-24, mc=-.3, mo=.3, mw=.6, ex=.2, ey=.4, sq=.96); lever(1.6, .2, .0); bezel(cam((-.1, -3.9, 1.4), (.45, 0, 1.1), 38))
@im
def offwork(): workshop(); ai(.5, .1, .1, -14, 'happy', 1.25, rf=10, lf=88, lo=-4, hr=-6, ht=-10, hu=-8); panel(-.35, -.55, 1.15, 1.05, rot=(0, 0, 14), eo=1, br=-22, mc=-.3, ex=.5); cam((.0, -3.7, 1.55), (.05, 0, 1.3), 38)
@im
def guard_cry(): booth(mon=False); Guard(x=0, y=.1, turn=-4, lf=45, lo=-16, lb=70, rf=45, ro=-16, rb=70, eo=1.1, tear=1, br=-26, mc=-.3, mo=.2, mw=.6, ey=.3); bezel(cam((-.15, -3.0, 1.35), (0, 0, 1.05), 40))
# 8장 ─ 반품 안 해요
@im
def page4(): workshop(); Diary(x=.55, y=0, op=.97, day4="보냈다", turn=4, eo=1.3, mo=.4, mw=.7, mc=.9, br=-20, bh=.5, rf=40, rb=100, tear=1); cam((.1, -3.5, 1.4), (.1, 0, 1.0), 38)
@im
def noleap(): workshop(); Alarm(x=.55, y=-.1, turn=-16, mo=.5, mw=.7, eo=1.25, br=-12, mc=.8, bh=.5, ex=-.6, lo=60, ro=60, lb=80, rb=80); Diary(x=-.8, y=.2, turn=18, eo=.0, mc=1, br=-16, tear=1); cam((.0, -3.4, 1.2), (-.05, 0, .95), 38)
@im
def stretch(): workshop(); m = owner(.2, .3, 0, 0, 'grin'); m.arm('l', 0, 165, 10); m.arm('r', 0, 165, 10); m.bow(-6); Crate(x=1.7, y=.9, lid=1, scale=.9); Note(x=-.85, y=-.3, turn=18, mo=.3, eo=1.1, ex=.6, ey=.8, mc=.5, rf=60, rb=20); cam((.1, -4.6, 1.6), (.2, 0, 1.4), 36)
@im
def onebox_bot(): workshop(); ai(-.3, 0, .05, 8, 'happy', 1.25, rf=110, ro=6, hr=5); Note(x=1.0, y=-.3, z=0, scale=1.1, turn=-24, ex=-.7, ey=.8, mc=.3, eo=1.1); cam((.1, -3.8, 1.5), (.2, 0, 1.2), 38)
@im
def card_why(): workshop(); Card(x=.2, y=0, turn=-18, lo=90, ro=90, lb=60, rb=60, mo=1.2, br=20, mc=-.2, eo=1.2, ex=-.6); cam((-.1, -3.0, 1.15), (.05, 0, .85), 38)
@im
def honest(): workshop(); ai(-.85, .0, .05, 20, 'happy', 1.2, rf=60, ro=40, hr=6); m = owner(.75, .1, 0, -16, 'grin'); m.nod(0, -12); m.arm('l', 60, 0, 70); m.arm('r', 6, 8, 8); panel(.0, -.5, .95, .5, rot=(0, 0, 8), eo=1, br=-14, mc=-.2); cam((.0, -4.0, 1.55), (.0, 0, 1.25), 38)
@im
def leave():
    desk_set(turn=40, ht=8, rf=60, ro=30); m = owner(.5, .2, 0, 38, 'grin'); m.arm('l', 30, 6, 20); m.arm('r', -25, 6, 10); Diary(x=-.75, y=.0, turn=36, st=.6, mc=.9, eo=.8); Alarm(x=1.35, y=-.5, turn=36, st=-.6, mc=1, lo=40, ro=40); Card(x=2.4, y=.1, turn=36, st=.7, mc=.9, br=8); Tread(x=3.9, y=.9, turn=24, lau=False, mc=1, mo=.5, eo=1.15, bh=.4, lo=90, ro=90, lb=60, rb=60); n = Note(scale=.62); n.root.parent = m.body; n.root.location = (0, -.235, .1); cam((.7, -7.2, 1.75), (.75, 0, 1.3), 36)
@im
def pocket(): center(); m = owner(0, 0, 0, 0, 'grin'); n = Note(scale=.66, mc=1, mo=.5, lo=70, ro=70, lb=40, rb=40, br=-6, ey=.3); n.root.parent = m.body; n.root.location = (0, -.24, .06); cam((.15, -2.6, 1.45), (0, 0, 1.28), 38)
@im
def call1():
    desk_set(no="1", day="5", turn=16, rf=150, ro=20, hu=4); [box((9, .08, .22), '#7F8A9C' if i % 2 else '#99A4B5', None, (-1.5, -1.0, 3.3-.21*i), bev=.03) for i in range(5)]; cam((-1.2, -5.0, 1.8), (-1.7, .8, 1.6), 36)
@im
def sofa_in(): desk_set(no="1", day="5", turn=40, ht=6, hu=8); Sofa(x=1.2, y=.2, turn=-22, z=.12, roll=5, br=26, mc=-.6, mo=.8, eo=.95, lf=12, rf=-12); [ball(r, '#F4EBDA', None, p) for p, r in (((-.3, -.7, .12), .15), ((-.55, -.5, .08), .1), ((2.6, -.9, .12), .14), ((2.9, -.7, .1), .1))]; text("쿵", .45, '#D8322F', None, (-.55, -.2, 1.35), (90, 12, 0)); cam((-.3, -6.2, 1.9), (-.3, 0, 1.45), 36)
@im
def bot_ask(): desk_set(no="1", day="5", turn=26, hr=9, ht=8); Sofa(x=.35, y=.1, turn=-50, br=16, mc=-.5, ex=-.4); cam((-1.6, -4.0, 2.0), (-1.7, .6, 1.5), 36)
@im
def sofa_cry(): center(no="1", day="5"); Sofa(x=0, y=0, turn=-5, sq=.96, br=-28, mc=-1, mo=.5, mw=.9, eo=1.1, tear=1, ey=.3); cam((-.1, -3.7, 1.5), (0, 0, 1.15), 36)
@im
def look(): desk_set(no="1", day="5", turn=8, eyes='happy', hr=2); Sofa(x=.1, y=.6, turn=-50, br=-20, mc=-.8, ex=-.3); cam((-2.45, -1.9, 1.85), (-2.6, 1.1, 1.72), 40)

# ───────────── 덧붙인 큰 장면 (131, 132) ─────────────
def torus_(r, th, c, par=None, loc=(0, 0, 0), rot=(0, 0, 0), emit=2, n=48):
    """빛나는 고리."""
    v, f = [], []; m = 8
    for i in range(n):
        a = 2*math.pi*i/n
        for j in range(m): b = 2*math.pi*j/m; q = r+th*math.cos(b); v.append((q*math.cos(a), th*math.sin(b), q*math.sin(a))); f.append((i*m+j, ((i+1) % n)*m+j, ((i+1) % n)*m+(j+1) % m, i*m+(j+1) % m))
    me = bpy.data.meshes.new('ring'); me.from_pydata(v, [], f); me.materials.append(mat(c, emit=emit)); return link(bpy.data.objects.new('ring', me), par, loc, rot)
@im
def tunnel():
    """5년을 건너뛰는 시간 터널. 고리와 연도가 카메라로 쏟아진다."""
    box((200, .1, 200), '#0B0D24', None, (0, 46, 0), bev=0); light(200, .5, (.9, .9, 1), (.5, .5, 1))
    for i in range(15): torus_(2.5, .06, ('#35E0FF', '#FF4FA3', '#FFD24A')[i % 3], None, (0, i*3.0, 1.3), emit=3)
    for i, y in enumerate(range(2027, 2033)): text(str(y), .95, '#FFFFFF', None, ((-1.25, 1.25)[i % 2], 6+i*5.0, 1.75 if i % 3 else .75), emit=2)
    Crate(x=0, y=1.2, z=.7, legs=1, k_eye=1, eo=1.3, scale=.8); cam((0, -4.4, 1.3), (0, 1, 1.3), 30, 0)
@im
def skymail():
    """보낸 메일이 종이비행기가 되어 밤 도시 위를 난다."""
    box((80, .1, 50), '#141B45', None, (0, 30, 6), bev=0); light(260, .5, (.8, .86, 1), (.45, .5, 1)); r = random.Random(7)
    for i in range(60): ball(r.uniform(.03, .07), '#FFFFFF', None, (r.uniform(-16, 16), 26, r.uniform(1, 13)), emit=4)
    ball(1.5, '#FFF1B8', None, (6.0, 25, 7.6), emit=1.6)
    for i in range(34):
        x, y, h = -16+i*.98, r.uniform(7, 17), r.uniform(1.6, 5.2); box((.95, .9, h), r.choice(['#26306B', '#2F3A7D', '#1F2858']), None, (x, y, h/2-3), bev=.03)
        for k in range(int(h*2)):
            for q in (-.25, 0, .25):
                if r.random() < .5: box((.13, .02, .18), '#FFD97A', None, (x+q, y-.47, k*.45-2.6), bev=0, emit=2)
    p = empty(None, (0, 0, 1.5)); p.name = 'plane'
    for k in (-1, 1): me = bpy.data.meshes.new('w'); me.from_pydata([(1.25, 0, 0), (-.9, k*.85, .16), (-.9, 0, 0), (-.9, 0, -.34)], [], [(0, 1, 2), (0, 2, 3)]); me.materials.append(mat('#FFFFFF' if k > 0 else '#E8EEFF', emit=.25)); link(bpy.data.objects.new('w', me), p)
    box((.5, .02, .2), '#F2B705', p, (-.35, -.05, -.02), bev=0); cam((-.4, -6.0, 1.5), (0, 0, 1.6), 34, -.03)

# 내레이션판에서 새로 쓰는 장면 (133~137)
@im
def article():
    dark('#1C2450', '#0E1330'); light(240, .45, (.85, .92, 1)); p = mailphone(None, (0, .6, 1.75), (-4, 0, 0), 1.75, "", ("", "", ""), None)
    for w, s_, c_, z in (("조회수", .13, '#5A6072', .42), ("5억+", .4, '#D8322F', .13), ("하루 만에", .165, INK, -.22), ("인생 전체를", .165, INK, -.43), ("고치는 법", .165, '#1E5BD6', -.64)): text(w, s_, c_, p, (0, -.08, z))
    q = dict(ey=.9, eo=1.25, bh=.5, mo=.4, mc=.2); Plan(x=-1.9, y=.1, turn=30, ex=.6, scale=.8, **q); Alarm(x=1.75, y=.0, turn=-30, ex=-.6, scale=.9, **q); cam((.1, -5.8, 1.5), (0, 0, 1.65), 36)
@im
def tuesdays():
    dark('#2A3670', '#1A2250'); light(300, .5, (1, .96, .88))
    for j in range(4):
        for i in range(7):
            e = empty(None, (-3.6+1.2*i, .8, 3.35-.98*j), (0, ((i*7+j*5) % 5-2)*1.6, 0)); e.name = 'cal'; box((1.0, .07, .82), '#FFFFFF', e, bev=.02); box((1.0, .08, .22), '#D8322F', e, (0, 0, .3), bev=.01); text("화요일", .135, '#FFFFFF', e, (0, -.05, .3)); text("화", .4, INK, e, (0, -.05, -.1))
    cam((.0, -6.4, 1.9), (0, .8, 1.75), 34)
@im
def gymstat(): burst('#1F7A55', '#2B9468'); light(); Card(x=0, y=0, lo=30, ro=30, lb=40, rb=40, scale=1.15); cam((0, -5.0, 1.5), (0, 0, 1.35), 36)
@im
def whenstat():
    burst('#7B4FC9', '#8C62D6'); light(); [cyl(1.0, .06, '#FFFFFF', None, (x, .3, .0)) for x in (-1.15, 1.15)]
    for x, h, c_ in ((-1.15, .55, '#AAB2C0'), (1.15, 1.95, '#37C871')): e = empty(None, (x, .3, .0)); box((.95, .7, h), c_, e, (0, 0, h/2), bev=.04)
    Alarm(x=-2.75, y=-.1, turn=28, ex=.7, eo=.7, mc=-.3, scale=.9); Plan(x=2.85, y=.0, turn=-28, ex=-.7, ey=.7, eo=1.2, mc=1, mo=.4, scale=.85, lo=110, ro=110); cam((0, -6.3, 1.7), (0, 0, 1.55), 36)
@im
def patcard(): storage(); Crate(x=0, y=0, legs=.6, k_eye=1, eo=1.1); cam((.1, -4.9, 1.55), (0, 0, 1.35), 36)
@im
def judge():
    """끝까지 해냈는데 심사위원이 0점을 든다."""
    dark('#3A2A5E', '#20163C'); light(190, .35, (1, .95, .9), (.7, .6, 1)); spot(-1.1, 330, (1, .95, .8), -1.5, 5); box((3.3, .8, .85), '#8C2F45', None, (1.55, .1, .42), bev=.05); box((3.4, .9, .08), '#E3B23C', None, (1.55, .1, .87), bev=.02)
    q = dict(mc=-.6, br=18, eo=.6, ex=-.7, lo=20, ro=20); Plan(x=.55, y=.75, z=.42, scale=.78, **q); Alarm(x=1.6, y=.7, z=.62, scale=.95, **q); Card(x=2.6, y=.7, z=.62, scale=.7, **q)
    for x in (.55, 1.55, 2.5): e = empty(None, (x+.3, .35, 1.95)); e.name = 'score'; cyl(.04, .95, '#B9793F', e, (0, .03, -.45)); cyl(.3, .05, '#FFFFFF', e, (0, 0, .2), (90, 0, 0)); text("0점", .26, '#D8322F', e, (0, -.04, .2))
    owner(-1.35, -.1, 0, 12, 'grin'); cam((.35, -6.4, 1.8), (.4, 0, 1.4), 36)
@im
def nojudge():
    """안 하면 영원히 '하면 잘하는 사람'."""
    dark('#3A2A5E', '#20163C'); light(230, .4, (1, .95, .9), (.7, .6, 1)); Sofa(x=0, y=.6, eo=.35, mc=1); owner(.85, .25, .78).lie((.85, .25, .8), 90); cam((.1, -5.4, 1.8), (0, .2, 1.45), 36)

def main():
    if sys.argv[1:2] == ['list']:
        for i, n in enumerate(NAMES, 1): print(f'{i:03d}', n)
        return
    d = sys.argv[1]; o = dict(a.split('=', 1) for a in sys.argv[2:]); os.makedirs(d, exist_ok=True); ids = list(range(1, len(NAMES)+1))
    if 'only' in o: ids = [n for t in o['only'].split(',') for n in (range(int(t.split('-')[0]), int(t.split('-')[1])+1) if '-' in t else [int(t)])]
    if 'name' in o: ids = [NAMES.index(n)+1 for n in o['name'].split(',')]
    for n in ids:
        f = os.path.abspath(f'{d}/{n:03d}.png')
        if os.path.exists(f) and not o.get('force'): continue
        reset(); setup(int(o.get('w', 960)), int(o.get('h', 540)), int(o.get('spp', 6))); crate_state(NAMES[n-1]); FNS[NAMES[n-1]](); bpy.context.scene.render.filepath = f; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
