"""2편 움직임(내레이션판). 장면(v2_ep2.py)을 세우고 그 위에 동작을 얹는다. 실행은 v2_go2.py.
기본 동작: 앞 컷의 표정·팔에서 이어서 시작 → 살짝 웅크렸다 튕김 → 숨쉬기·눈 깜빡임·천천히 도는 카메라.
특별한 동작은 아래 @mv('장면') 함수. c.at('낱말') 은 그 낱말이 들리는 시각(초). 물건·동물은 입을 다물고 간신만 말한다."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, v2_ep2 as E2, v2_narr2 as Q, v2_move as MM
from anim import *
from mathutils import Matrix
from v2_move import wave, boom_, puff, rays, trail, siren, pops, GOLD, CONF
MV = {}
def mv(*n): return lambda f: [MV.__setitem__(k, f) for k in n] and f
FACE = ('eo', 'ex', 'ey', 'br', 'bz', 'ms'); ARM = ('lf', 'lo', 'lb', 'rf', 'ro', 'rb', 'hu', 'ht', 'hr', 'bow'); EXP = FACE+ARM
RIGID = ('Lift', 'Fridge', 'Mirror')
HOLD = {'bot_call', 'gor_hand', 'pat', 'cab_note', 'bot_flat3', 'label', 'replay', 'st_chicken', 'st_mon', 'st_love'}      # 팔이 물건을 쥐고 있어 이어받지 않는 컷
OPEN = {'dent', 'dust_blast', 'vac_clean', 'bulb_know', 'bot_ah', 'trophy_up', 'jj_burst', 'jj_arrive', 'fall6', 'fall4', 'cctv_shout', 'gor_hi'}      # 놀라서 입을 벌린 채 멈춘 컷. 나머지는 입을 다문다
FR = dict(elev_model=(-.35, .08), cop1=(-.6, 0), cop2=(-.6, 0), cop3=(-.6, 0), jjajang=(-.5, 0), note_give=(-.9, -.02), baby_soft=(-.7, -.06), f2_elev=(-1.3, .05), fr_open=(-.4, 0), fr_dark=(-.3, 0), bulb_proud=(-.6, 0), bulb_ok=(-.5, 0), eggs=(-.6, .08), bulb_know=(-.5, .02), f3_elev=(-1.0, .05), vac_ask=(-1.3, .05), vac_ask2=(-1.7, 0), bot_stern=(-1.1, 0), bot_dusty=(-.9, 0), ctrl_wide=(-.6, 0), cctv_proud=(-.1, .2), cctv_shout=(-.7, .16), bot_who=(-.9, .12), cctv_coil=(0, .2), cctv_droop=(-.1, .12), bot_bars=(-.35, .1), mir_no=(-1.2, .25), mir_look=(-.4, .2), mir_scary=(-.5, .2), mir_hand=(-.2, .1), mir_sorry=(-.5, .15), shop_all=(-.7, .15), cab_note=(-.4, .05), f5_elev=(-1.0, .05), f6_elev=(-1.0, .05), bot_ah=(-1.0, 0), bot_low=(-1.8, .2), bot_exp=(-.4, .2), note_me=(-.5, .06), trophy_up=(-.6, .2), cat_box=(-.5, .1), fall6=(-.5, .05), fall4=(-.5, .05), gan_pick=(-.5, .3), gan_walk=(-.7, .32), gan_hole=(-.6, .15), bot_call=(0, .15), gor_hand=(0, .15), pat=(-1.2, .05), bot_cat=(-.7, 0), cat_floor=(-1.2, 0), cat_boxq=(-1.4, .1), sit_wide=(1.3, -.1), cop_jj1=(-1.2, .22), baby_end=(-1.1, 0))
# ───────────── 장면에서 캐릭터를 거둔다 ─────────────
REC = []; _st = E2.Char.start
def st2(s, face, pos): _st(s, face, pos); REC.append(s)
E2.Char.start = st2; LOOK = [None]; _cam = E2.cam
def cam2(x, y, z, tx=0, ty=0, tz=1.1, *a, **k): LOOK[0] = Vector((tx, ty, tz)); return _cam(x, y, z, tx, ty, tz, *a, **k)
E2.cam = cam2; _gan = E2.ganshin
def gan2(*a, **k):
    """간신: 입 모양 둘(다문 입·벌린 입)을 만들어 말할 때 번갈아 보인다."""
    f = kit.Man.face; got = []
    def face(s, m): q = set(bpy.data.objects); f(s, m); got.extend(set(bpy.data.objects)-q)
    kit.Man.face = face
    try: m = _gan(*a, **k)
    finally: kit.Man.face = f
    q = set(bpy.data.objects); f(m, 'open'); m.rest_, m.open_, m.talk_ = got, list(set(bpy.data.objects)-q), True; return m
E2.ganshin = gan2
def words(t): return Q.speech(t) if sum(ch.isalnum() for ch in t) > 4 else .118*Q.syl(t)+.16*t.count(',')+.22*sum(t.count(x) for x in '.?!…')
class C(MM.C):
    """컷 하나. key(캐릭터, 키, 걷기, 떨기) / off(물건, 키) / man(사람, 키) / show(물건, 켜짐, 꺼짐) / pan 카메라 / hits 흔들림 / sfx 소리."""
    def __init__(s, k, prev):
        REC.clear(); E2.TAG.clear(); s.i = k+1; s.name, s.line, _ = Q.N[k]; s.D = Q.dur(k); s.prev = prev; E2.SHOTS[s.name](); s.T = dict(E2.TAG)
        s.P = [p for p in REC if not (type(p).__name__ == 'Parcel' and p.root.parent and p.root.parent.name.startswith('e') and any(getattr(q, 'parcel', 0) is p for q in REC))]
        s.fs, s.late, s.ov, s.skip, s.sfx, s.hits, s.pan, s.expk = [], [], {}, set(), [], [], None, None
        for p in s.P:
            if 'mo' in p.p and s.name not in OPEN: p.p['mo'] = 0
        s.posed = {id(p): dict(p.p) for p in s.P}; s.tops = [o for o in bpy.data.objects if o.parent is None and o.type != 'CAMERA']
        if s.name in MV: MV[s.name](s)
        s.auto()
    def at(s, w, n=0):
        i = -1
        for _ in range(n+1): i = s.line.index(w, i+1)
        return min(s.D-.1, .08+words(s.line[:i])) if i else .08
    def man(s, m, keys, walk=(), shake=(), root=True):
        b = s.fs; A0 = dict(P0); A0.update(x=m.root.location.x, y=m.root.location.y, z=m.root.location.z, turn=math.degrees(m.root.rotation_euler.z), lo=8, ro=8); r = track(keys, A0); feet = [(o, o.location.copy()) for o in m.root.children if .03 < o.location.z < .33 and abs(o.location.x) > .1]; y0 = m.body.location.z; talk = getattr(m, 'talk_', False)
        def f(t):
            q = sample(r, t); on = talk and bool(s.line) and t < s.D-.12; op = on and math.sin(t*23)+.6*math.sin(t*37) > -.35; w = any(a <= t < z for a, z in walk); st_ = math.sin(t*15) if w else 0; sw = 30*st_; j = .02*math.sin(t*75) if any(a <= t < z for a, z in shake) else 0
            if talk:
                for o in m.rest_: o.hide_render = op
                for o in m.open_: o.hide_render = not op
            if root: m.root.location = (q['x']+j, q['y'], q['z']+(.06*abs(math.cos(t*15)) if w else 0)); m.root.rotation_euler = (R(q['rx']), R(st_*5+q['roll']), R(q['turn'])); k = q['sq']*(1+.007*math.sin(t*3.3)); m.root.scale = (1/math.sqrt(k), 1/math.sqrt(k), k)
            for i, (o, l) in enumerate(feet): g = 1 if l.x > 0 else -1; o.location = l+Vector((0, st_*.15*g, max(0, st_*g)*.08))
            m.body.location.z = y0+(.015*abs(math.sin(t*11)) if on else .006*math.sin(t*3)); m.body.rotation_euler = (R(q['bow']), 0, 0); m.head.rotation_euler = (R(-q['hu']+(3*math.sin(t*13) if on else math.sin(t*2))), R(q['hr']+(2.5*math.sin(t*7) if on else 0)), R(q['ht'])); g = 4*math.sin(t*9) if on else 0
            m.arm('l', q['lf']+g+sw, q['lo'], q['lb']); m.arm('r', q['rf']-g-sw, q['ro'], q['rb'])
        b.append(f)
    def show(s, o, t0=0, t1=99):
        for q in o if isinstance(o, list) else [o]: s.late.append(lambda t, q=getattr(q, 'root', q): E2.vis(q, t0 <= t < t1))
    def pop(s, o, t, k='p', d=.25, **x):
        for q in o if isinstance(o, list) else [o]: s.off(q, [(0, {'k': 0, **{a: v for a, v in x.items()}}), (t, {}), (t+d, {'k': 1, **{a: 0 for a in x}}, 'back'), (max(s.D, t+d+.1), {})])
        if k: s.snd(t, k)
    def auto(s):
        cnt = {}; D = s.D
        for j, p in enumerate(s.P):
            n = type(p).__name__; k = cnt.get(n, 0); cnt[n] = k+1
            if p in s.skip: continue
            T = s.posed[id(p)]; L = s.prev.get(n) or []; q = L[min(k, len(L)-1)] if L else None; keys, walk, shake = s.ov.get(p, (None, (), ()))
            if not keys:
                g = 1 if j % 2 else -1; keys = [(0, {}), (.55, {}), (min(D, 1.3), {'turn': T['turn']+4*g, 'roll': T['roll']-1.6*g}), (max(1.4, D-.05), {'turn': T['turn']-3*g, 'roll': T['roll']+1.2*g})] if n not in RIGID+('Bulb', 'Cctv') else [(0, {})]
            s.fs.append(s.prop(p, n, T, keys, walk, shake, q, j))
        s.fs += s.late; cam = bpy.context.scene.camera; LK = LOOK[0]; L, e0, l0 = cam.location.copy(), cam.rotation_euler.copy(), cam.data.lens; M = e0.to_matrix(); v, rt = M@Vector((0, 0, -1)), M@Vector((1, 0, 0)); g = (LK-L).length*.05; i = s.i % 4
        pan = s.pan or [(0, [dict(f=-g), dict(f=-g*.3, r=-.16), dict(f=g*.7), dict(r=.16, u=.08)][i]), (D, [dict(f=g), dict(f=g*.5, r=.16), dict(f=-g*.5), dict(r=-.14, f=g*.6)][i], 'io')]; r = track(pan, dict(f=0, r=0, u=0, o=0, w=0, l=1)); ff, uu = FR.get(s.name, (0, 0))
        def cf(t):
            p = sample(r, t); k = sum(w*math.exp(-(t-h)*7)*math.sin((t-h)*55) for h, w in s.hits if h <= t < h+.6); cam.location = L+v*(p['f']+ff)+rt*p['r']+Vector((0, 0, p['u']+uu+k)); cam.rotation_euler = (e0.x+k*.12, e0.y, e0.z); cam.data.lens = l0*p['l']
            if p['o'] or p['w']: rz = Matrix.Rotation(R(p['o']), 4, 'Z'); cam.location = LK+rz@(cam.location-LK); m = rz@cam.rotation_euler.to_matrix().to_4x4()@Matrix.Rotation(R(p['w']), 4, 'Z'); cam.rotation_euler = m.to_euler()
        s.fs.append(cf); ek = track(s.expk or [(0, {})], dict(e=0)); vs = bpy.context.scene.view_settings; s.fs.append(lambda t: setattr(vs, 'exposure', sample(ek, t)['e']))
    def prop(s, p, n, T, keys, walk, shake, q0, j):
        r = track([(k[0], {a: v for a, v in k[1].items() if a in T}, *k[2:]) for k in keys], T); ph = j*.83+s.i*.37; rigid = n in RIGID; hold = s.name in HOLD or T.get('box', 0) > .5 or T.get('news', 0) > .5; carry = [e for e in (FACE if hold else EXP) if e in T and q0 and e in q0]; feet = [(o, o.location.copy()) for o in p.root.children if o.type == 'MESH' and .03 < o.location.z < .33 and .1 < abs(o.location.x) < .2] if n in ('Courier', 'Gorilla') else []
        def f(t):
            q = sample(r, t)
            if t < .36:
                u = out(t/.36)
                for e in carry: q[e] = q0[e]+(q[e]-q0[e])*u      # 앞 컷의 표정과 팔에서 이어서
            if not rigid and n != 'Cctv': d = (t-.02*j % .1)/.5; q['sq'] *= 1+.008*math.sin(t*3.4+ph)+(-.055*math.sin(d*2*math.pi)*(1-d) if 0 < d < 1 else 0); q['roll'] += .5*math.sin(t*2.2+ph)
            if n == 'Courier': q['hr'] += 1.3*math.sin(t*2+ph); q['hu'] += 1.2*math.sin(t*2.7+ph); k = 0 if hold else 2; q['lf'] += k*math.sin(t*2.5); q['rf'] += k*math.sin(t*2.5+1)
            elif n == 'Gorilla': q['hu'] += 1.5*math.sin(t*1.9+ph); q['hr'] += math.sin(t*1.5)
            elif n == 'Cat': q['tail'] += 12*math.sin(t*3.2); q['hr'] += 1.5*math.sin(t*2.1)
            elif n == 'Cctv': q['hz'] += .02*math.sin(t*2.6); q['ht'] += 1.5*math.sin(t*1.7)
            elif n == 'Specs': q['z'] += .018*math.sin(t*4+ph)
            elif n == 'Bulb': q['glow'] *= 1+.05*math.sin(t*9)
            if 'eo' in q and t > .5 and q['eo'] > .3 and (t+ph) % 2.7 < .11: q['eo'] = 0
            w = any(a <= t < z for a, z in walk); st_ = math.sin(t*15+ph) if w else 0
            if w: q['z'] += .05*abs(math.cos(t*15+ph)); q['roll'] += 4*st_
            for o, l in feet: g = 1 if l.x > 0 else -1; o.location = l+Vector((0, st_*.13*g, max(0, st_*g)*.07))
            if any(a <= t < z for a, z in shake): q['x'] += .022*math.sin(t*75)
            p.pose(**q)
        return f
# ───────────── 도우미 ─────────────
INK = '#17181C'; RED, BLU, GRN, YEL = '#D8322F', '#2E6FB7', '#2FA45A', '#F2C230'
def card(c, w, x, z, t, bg=RED, fg='#FFFFFF', size=.26, wd=1.2, h=.44, rot=0, y=-.25, t1=None, k='p'):
    """말에 맞춰 튀어나오는 글자판."""
    e = sign(w, size, wd, h, bg, fg, None, (x, y, z), (0, rot, 0)); c.off(e, [(0, {'k': 0}), (t, {}), (t+.25, {'k': 1}, 'back')]+([(t1, {}), (t1+.15, {'k': 0})] if t1 else [(max(c.D, t+.3), {'dz': .04})])); k and c.snd(t, k); return e
def qm(c, w, x, z, t, col='#E8542E', size=.5, y=-.2, t1=None, rot=0):
    o = text(w, size, col, None, (x, y, z), (90, rot, 0), emit=.7); c.off(o, [(0, {'k': 0, 'dz': -.3}), (t, {}), (t+.25, {'k': 1, 'dz': 0}, 'back')]+([(t1, {}), (t1+.15, {'k': 0})] if t1 else [(max(c.D, t+.3), {'dz': .08, 'db': 8})])); c.snd(t, 'p'); return o
def star(r):
    """노란 별."""
    v = [((r if i % 2 == 0 else r*.45)*math.sin(i*math.pi/5), 0, (r if i % 2 == 0 else r*.45)*math.cos(i*math.pi/5)) for i in range(10)]; me = bpy.data.meshes.new('st'); me.from_pydata(v, [], [tuple(range(10))]); me.materials.append(mat('#FFD24A', emit=1)); return link(bpy.data.objects.new('st', me))
def hop(t, h=.3, z=0, **k): return [(t, {}), (t+.1, {'sq': .88}), (t+.28, {'z': z+h, 'sq': 1.08, **k}, 'out'), (t+.46, {'z': z, 'sq': .9}), (t+.62, {'sq': 1}, 'back')]
def spark(c, loc, t, n=18, v=2.8, size=.06): boom_(c, loc, t, GOLD, n, v, size, 1, 6, 3, .9)
def elev(c, title, t=.12, bg=RED, x=-1.5, z=1.75, walk=True, size=.46, wd=1.5):
    """문이 열리고 로봇이 걸어 나온다. 층 이름이 크게 뜬다."""
    l = c.one('Lift'); c.key(l, [(0, {'o': 0, 'eo': 1}), (.12, {}), (.55, {'o': 1}, 'out'), (c.D, {})]); c.snd(.05, 'd'); c.snd(.15, 'w'); b = c.one('Courier'); T = b.p
    if walk: c.key(b, [(0, {'x': l.p['x']-.4, 'y': 2.15, 'turn': 0}), (.4, {}), (min(c.D-.15, 1.5), {'x': T['x'], 'y': T['y'], 'turn': T['turn']}, 'lin'), (c.D, {})], walk=[(.4, min(c.D-.15, 1.5))]); [c.snd(.55+.3*k, 'p') for k in range(3)]
    if title: card(c, title, x, z, max(.3, t), bg, size=size, wd=wd, h=.66, y=.6, rot=-3)
    c.pan = [(0, dict(f=-.35)), (c.D, dict(f=.35, r=-.1), 'io')]
# ───────────── 1. 로비 ─────────────
@mv('label')
def _(c):
    D = c.D; t = .3; b = c.one('Courier'); w = c.at('제일'); c.key(b, [(0, {'z': .5, 'sq': 1.05}), (t, {'z': 0, 'sq': .84}, 'lin'), (t+.25, {'sq': 1.03}, 'back'), (D, {'sq': 1})]); c.hits = [(t, .09)]; c.snd(t, 'B'); puff(c, (0, -.4, .1), t, 22, 1.5, '#E8D9BF', .1); wave(c, (0, -.5, .3), t, '#FFE27A', 1.6)
    o = c.T['line']; c.off(o, [(0, {'k': 0}), (w, {}), (w+.3, {'k': 1}, 'out'), (D, {})]); c.snd(w, 'r'); c.pan = [(0, dict(f=-.5)), (t+.1, dict(f=-.3)), (w, dict(f=.3), 'io'), (D, dict(f=.75, u=-.02))]
@mv('door_box')
def _(c):
    D = c.D; w = c.at('저한테'); b = c.one('Courier'); c.key(b, [(0, {'x': -.2, 'y': 2.2, 'turn': 0}), (w, {'x': -.45, 'y': -.5}, 'lin'), (w+.12, {'sq': .93}), (w+.35, {'sq': 1, 'turn': 8}), (w+.6, {'turn': -14, 'x': -.62, 'ex': .8, 'eo': 1.4, 'br': -22}, 'back'), (D, {})], walk=[(0, w)]); [c.snd(.2+.34*k, 'p') for k in range(int(w/.34))]
    c.man(c.T['g'], [(0, {'x': 3.4, 'turn': -60, 'lf': 0}), (w-.35, {}), (w+.12, {'x': .82, 'turn': -42, 'sq': .9}, 'out'), (w+.3, {'sq': 1.04, 'rf': 60, 'rb': 95, 'ro': -12, 'lf': 62, 'lb': 12}, 'back'), (w+.7, {'hu': 8, 'rf': 46}), (D, {'rf': 62, 'sq': 1})], walk=[(w-.35, w+.1)]); c.snd(w-.3, 'w'); puff(c, (1.0, -.4, .03), w+.1, 14, 1.0); c.hit(w+.12, 't', .05); c.pan = [(0, dict(f=-.3, r=-.2)), (w, dict(f=-.1, r=0, u=.1)), (D, dict(f=-.15, r=.1, u=.15))]
@mv('lobby_bot')
def _(c):
    D = c.D; w = c.at('곤란'); b = c.one('Courier'); c.key(b, [(0, {'ht': -18}), (.5, {'ht': -18, 'ex': -.8}), (.85, {'ht': 20, 'ex': .8}), (w, {'ht': 20}), (w+.3, {'ht': 0, 'ex': 0, 'hu': -10, 'sq': .94}), (D, {'hr': 9, 'hu': -12})]); o = c.T['sw']; c.off(o, [(0, {'k': 0}), (w, {}), (w+.2, {'k': 1.5}, 'back'), (D, {'dz': -.3, 'k': 1.2})]); c.snd(w, 'p'); qm(c, '?', -.75, 1.55, .5, size=.5); qm(c, '?', .8, 1.75, .95, '#2E6FB7', .42)
def icom(c, ts, chars):
    """버튼 누르기 → 불 → 화면에 등장."""
    h = c.T['hand']; c.off(h, [(0, {'dx': -1.5, 'dy': -.6}), (ts[0]-.02, {'dx': 0, 'dy': .0}, 'out'), (ts[0]+.08, {'dy': .1}), (ts[0]+.3, {'dy': -.2}), (ts[0]+.7, {'dx': -1.6, 'dy': -.6})])
    for o, t in zip([c.T[k] for k in sorted(c.T) if k[0] == 'b' and k[1:].isdigit()], ts): c.off(o, [(0, {'k': 0}), (t, {}), (t+.04, {'k': 1.6}), (t+.25, {'k': 1}), (c.D, {})]); c.snd(t, 'd')
    for p, t in chars: s = p.p['s']; c.key(p, [(0, {'s': .01, 'eo': 1.2, 'glow': 0}), (t, {}), (t+.28, {'s': s, 'glow': .6}, 'back'), (t+.5, {}), (t+.62, {'sq': 1.1, 'roll': -7}, 'out'), (t+.8, {'sq': .94, 'roll': 6}), (t+1.0, {'sq': 1, 'roll': 0}), (max(t+1.1, c.D), {'sq': 1.03})]); c.snd(t+.05, 'p')
@mv('ic_copier', 'ic_bulb')
def _(c): p = c.one('Copier' if c.name == 'ic_copier' else 'Bulb'); icom(c, [.22], [(p, .42)]); w = c.at('전데요'); qm(c, '!', 1.68, 1.95, w, size=.42, y=.8); c.pan = [(0, dict(f=-.35, u=.1)), (c.D, dict(f=0, r=.1, u=.1))]
@mv('ic_glass')
def _(c):
    icom(c, [.2, .5, .8], [(p, .3+.2*i) for i, p in enumerate(c.P)]); w = c.at('자기가'); [c.pop(c.T[f'c{i}'], .25+.2*i, None) for i in range(6)]
    for i in range(6): qm(c, '나!', .5+.62*(i % 3), 2.1-.66*(i//3), w+.1*i, '#FF2D2D', .24, y=.72)
    c.hits = [(w+.1*i, .03) for i in range(6)]; c.pan = [(0, dict(f=-.35, u=.1)), (w, dict(f=-.2, u=.1)), (c.D, dict(f=.1, r=.2, u=.12))]
@mv('bot_building')
def _(c):
    D = c.D; w = c.at('7층'); gap = (w+.25-.5)/6
    for n in range(7): t = .5+gap*n; c.pop(c.T[f'w{n}'], t, 'd' if n in (0, 3, 6) else 'p', .18); c.pop(c.T[f'n{n}'], t, None, .2)
    c.off(c.T['sg'], [(0, {'dz': 2.2}), (.1, {}), (.4, {'dz': 0}, 'bounce'), (D, {})]); c.snd(.35, 't'); c.hits = [(.35, .06), (w+.25, .08)]; spark(c, (0, .2, 4.0), w+.25, 30, 3.6, .08); c.pan = [(0, dict(f=2.6, u=-.5)), (w+.3, dict(f=0, u=0), 'io'), (D, dict(f=.5, u=.05))]
@mv('elev_model')
def _(c):
    D = c.D; a, b, u = c.at('세상'), c.at('일곱'), c.at('한 층'); c.pop(c.T['m1'], c.at('아니'), 'p'); z0 = .62
    for n in range(7): e = c.T[f'f{n}']; c.off(e, [(0, {'dz': -.045*n-.05, 'k': 1}), (b+.05*n, {}), (b+.3+.05*n, {'dz': .05, 'k': 1.04}, 'back'), (b+.5+.05*n, {'dz': 0, 'k': 1}), (D, {})]); c.snd(b+.05*n, 'p') if n % 2 == 0 else 0
    for n in range(7):
        y, q = c.T[f'e{n}'], c.T[f'q{n}']; t = b+.25+.07*n; h = u+.1+(D-u-.9)*n/7; c.off(y, [(0, {'k': .01}), (t, {}), (t+.2, {'k': 1}, 'back'), (h, {}), (h+.12, {'k': 1.35}, 'out'), (h+.35, {'k': 1}), (D+.5, {})]); c.fs.append(lambda s, q=q, n=n: setattr(q.location, 'x', .045*math.sin(s*2+n*.9)))
    m = c.T['mini']; k = [(0, {'k': 0, 'dx': -1.2, 'dz': -.25}), (b, {}), (b+.05, {'k': 1}), (u-.1, {'dx': 0, 'dz': -.18}, 'out')]
    for n in range(7): h = u+.1+(D-u-.9)*n/7; w = (D-u-.9)/7; k += [(h, {'dz': -.18+.25*max(0, n-1)}), (h+w*.45, {'dz': .02+.25*n}, 'out'), (h+w*.8, {'dz': -.18+.25*n})]; c.snd(h, 'p')
    c.off(m, k+[(D, {})]); e = empty(None, (0, 0, 0)); p = c.one('Courier'); c.key(p, [(0, {'hu': 0}), (a, {'hu': 0}), (b, {'hu': -4, 'ey': -.3}), (b+.4, {'hu': 8, 'eo': 1.4}, 'back'), (u, {'hu': -8}), (D, {'hu': 14, 'ey': .8})]); c.pan = [(0, dict(f=-.3)), (b, dict(f=.3)), (D, dict(f=.1, o=-9), 'io')]
@mv('bot_count')
def _(c):
    D = c.D; w = c.at('저도'); b = c.one('Courier'); qm(c, '?', .45, 1.95, .3, size=.55, t1=w); c.key(b, [(0, {'hu': 2}), (.4, {'hu': 14}), (w, {}), (w+.15, {'hu': 0, 'turn': 60, 'br': 0}), (D, {'x': 1.9}, 'lin')], walk=[(w+.15, D)])
    c.man(c.T['g'], [(0, {'x': -1.75, 'z': -.7, 'bow': 10}), (w-.3, {}), (w, {'z': -.1, 'ht': -10}, 'back'), (w+.25, {'z': -.05, 'turn': 62, 'lf': 50, 'lb': 70, 'rf': 50, 'rb': 70, 'bow': 16}), (D, {'x': -.2, 'y': -.1}, 'lin')], walk=[(w+.3, D)]); [c.snd(w+.3+.28*k, 'p') for k in range(int((D-w-.3)/.28))]; c.pan = [(0, dict(f=.3, r=.15)), (w, dict(f=.1)), (D, dict(f=-.35, r=.2, u=.05))]
@mv('cab_push')
def _(c):
    D = c.D; t = D-.25; b = c.one('Courier'); c.key(b, [(0, {'x': -.75, 'turn': 20}), (.35, {'x': -.35, 'turn': 40}, 'out'), (.6, {'roll': 3}), (D, {'roll': 0})]); c.key(c.one('Lift'), [(0, {'es': 0, 'ms': .4}), (.4, {}), (.5, {'es': 1, 'ms': 1.2}), (D, {})]); w = c.at('문')
    for n, s in (('dl', -1), ('dr', 1)): c.off(c.T[n], [(0, {'dx': s*1.35}), (w-.25, {}), (t, {'dx': 0}, 'io'), (D, {})])
    c.snd(.2, 'd'); c.snd(w-.2, 'w'); c.hit(t, 't', .09); c.expk = [(0, {}), (t-.3, {}), (D, {'e': -.9})]; c.pan = [(0, dict(f=.1)), (D, dict(f=-.15))]
# ───────────── 2. 1층 ─────────────
@mv('f1_elev')
def _(c):
    elev(c, '1층 각본', size=.4, wd=1.7); w = c.at('받은')
    for i in range(3): c.pop(c.T[f'p{i}'], w+.16*i, 'p', dz=-.5)
def hero(c, k):
    """복사기 k 번이 뽐내고, 앞 집과 똑같은 글자판이 붙는다."""
    D = c.D; w = c.at('독창적') if '독창적' in c.line else .35
    for i, p in enumerate(c.P):
        if i == k: c.key(p, [(0, {'eo': .5}), *hop(.12, .32, roll=-4), (w, {'roll': 0}), (w+.15, {'lid': 16, 'sq': 1.07}, 'out'), (w+.4, {'lid': 0, 'sq': 1, 'ms': 1}), (D, {'roll': 3})]); c.hit(.58, 't', .035)
        else: c.key(p, [(0, {}), (w, {}), (w+.3, {'ex': .9 if i < k else -.9, 'roll': 2 if i < k else -2}), (D, {})])
        if i <= k: card(c, '독창적', p.p['x'], 2.02, -.3 if i < k else w, RED, size=.27, wd=1.0, h=.4, rot=-4+4*i, y=0, k='d' if i == k else None)
    spark(c, (c.P[k].p['x'], -.1, 1.8), w, 20)
    c.pan = [(0, dict(f=-.7, u=.28)), (D, dict(f=-.45, u=.28, r=.1))]
mv('cop1')(lambda c: hero(c, 0)); mv('cop2')(lambda c: hero(c, 1)); mv('cop3')(lambda c: hero(c, 2))
@mv('jjajang')
def _(c):
    D = c.D
    for i, p in enumerate(c.P): t = c.at('짜장', i); c.key(p, [(0, {'paper': 0, 'es': 0, 'eo': .9}), (t-.1, {}), (t, {'sq': .9}), (t+.2, {'paper': 1, 'sq': 1.07, 'es': 1, 'z': .12}, 'out'), (t+.36, {'z': 0, 'sq': .95}), (t+.5, {'sq': 1}), (D, {})]); c.snd(t, 'P'); c.hits.append((t, .04)); spark(c, (p.p['x'], -.2, .7), t, 10, 2.2, .05)
@mv('baby_jjam')
def _(c):
    D = c.D; p = c.one('BabyPrinter'); t = c.at('짬'); c.key(p, [(0, {'paper': 0, 'ex': 0, 'eo': 1, 'br': 0, 'ms': .6}), (t-.5, {}), (t-.35, {'sq': .94}), (t+.15, {'paper': .95, 'sq': 1.05}, 'out'), (t+.3, {'sq': 1}), (t+.45, {'ex': -1, 'eo': 1.35, 'br': -24, 'ms': -.4}, 'cut'), (D, {'x': .34, 'roll': 3})], shake=[(t-.35, t+.15), (t+.5, D)]); [c.snd(t-.3+.15*k, 'r') for k in range(3)]; c.snd(t+.3, 'c'); c.key(c.one('Copier'), [(0, {'ex': 0}), (t+.4, {'roll': 0}), (D, {'roll': 3})]); c.pan = [(0, dict(f=-.1)), (t+.2, dict(f=.1)), (t+.5, dict(f=.5, r=.12), 'out'), (D, dict(f=.6, r=.14))]
@mv('baby_hide')
def _(c):
    D = c.D; p = c.one('BabyPrinter'); w, t = c.at('도로'), c.at('짜장'); c.key(p, [(0, {'paper': .9, 'ex': 0, 'sweat': 1, 'ms': -.3}), (.3, {'ex': -1, 'roll': -4}), (w-.25, {}), (w, {'ex': .9, 'ey': 0, 'roll': 2}), (t-.25, {'paper': .02, 'sq': .95}, 'io'), (t-.1, {}), (t+.15, {'paper': 1, 'sq': 1.06, 'ex': .6, 'ms': .6, 'ey': .6}, 'out'), (t+.35, {'sq': 1}), (D, {})]); tx = [o for o in p.sheet.children if o.type == 'FONT'][0]; c.fs.append(lambda s: setattr(tx.data, 'body', '짬..' if s < t-.15 else '짜장')); c.snd(w+.1, 'r'); c.snd(t, 'P')
@mv('bot_lines')
def _(c):
    D = c.D; a, b, w = c.at('앞사람'), c.at('대답'), c.at('하나는'); P = [p for p in c.P if type(p).__name__ == 'Copier']; y = c.one('BabyPrinter')
    for i, p in enumerate(P): t = a+.3*i; c.key(p, [(0, {}), (t, {}), (t+.12, {'sq': .9}), (t+.3, {'paper': 1, 'sq': 1.06}, 'out'), (t+.45, {'sq': 1}), (D, {})]); c.snd(t+.15, 'p')
    c.pop(c.T['ring'], a+.35, 'r'); c.pop(c.T['ok'], c.at('사람도'), 'd'); c.key(y, [(0, {'paper': 0, 'ex': -.9}), (a, {}), (b-.5, {'ex': -1, 'sweat': 1}), (b, {'ex': -.4, 'ey': 1}), (w, {}), (w+.25, {'paper': 1, 'sq': 1.07}, 'out'), (w+.4, {'sq': 1}), (D, {})], shake=[(b-.4, w)]); c.snd(w+.1, 'P'); card(c, '셋 중 하나는 따라 틀림', .6, .98, w+.1, RED, size=.2, wd=2.2, h=.36, y=.1)
    c.key(c.one('Courier'), [(0, {'rf': 0, 'ro': 8, 'ht': 0}), (c.at('사람도'), {}), (c.at('사람도')+.3, {'rf': 98, 'ro': 26}, 'back'), (b, {'rf': 90}), (b+.3, {'rf': 20, 'ht': -20, 'br': -18}), (D, {})]); c.pan = [(0, dict(f=-.1)), (b, dict(f=.0)), (D, dict(f=.2, r=.25, u=.05), 'io')]
@mv('baby_ask')
def _(c):
    D = c.D; w = c.at('같은'); m1, m2, g = c.T['m1'], c.T['m2'], c.T['g']; L = {'lo': 8, 'ro': 8}
    for m, t, x in ((m1, .25, -1.35), (m2, .5, 1.35)): c.man(m, [(0, L), (t, {}), (t+.25, {'rf': 20, 'ro': 150}, 'back'), (w, {}), (w+.4, {'ro': 10, 'rf': 40, 'rb': 60}), (D, {'hu': 4})]); card(c, '짜장', x, 2.15, t+.1, '#3A2A1E', size=.3, wd=.95, h=.46, y=.1)
    c.man(g, [(0, {'ht': -30}), (.35, {}), (.7, {'ht': 30}), (w-.15, {'ht': 0}), (w+.15, {'rf': 20, 'ro': 155, 'sq': 1.05}, 'back'), (w+.35, {'sq': 1}), (D, {'hr': 6})]); th = card(c, '짬뽕?', 0, 2.62, .75, '#FFFFFF', RED, .2, .8, .36, y=.3, t1=w-.1); card(c, '저도 짜장', 0, 2.64, w+.05, RED, size=.3, wd=1.5, h=.48, y=.05)
    for i in range(3): t = (.35, .6, w+.3)[i]; c.off(c.T[f'b{i}'], [(0, {'dy': -1.6, 'k': 0}), (t, {'k': 1}), (t+.3, {'dy': .06}, 'out'), (t+.42, {'dy': 0}), (D, {})]); c.snd(t+.25, 't')
    c.pan = [(0, dict(f=-1.1, u=.38)), (D, dict(f=-.85, u=.4))]
@mv('note_give')
def _(c):
    D = c.D; w = c.at('쥐여'); z = c.at('짬뽕'); o = [o for o in c.tops if o.type == 'EMPTY' and abs(o.location.z-.78) < .01][0]; p = c.one('BabyPrinter'); b = c.one('Courier'); c.key(p, [(0, {'x': 1.9, 'lf': 20}), (w-.2, {'x': .6}, 'lin'), (w, {'sq': .92}), (w+.25, {'lf': 105, 'sq': 1.05, 'z': .06}, 'back'), (w+.45, {'z': 0, 'sq': 1}), (D, {'ms': .8})], walk=[(0, w-.2)]); c.off(o, [(0, {'dx': 1.3, 'dz': -.35}), (w-.2, {'dx': .3, 'dz': -.35}, 'lin'), (w+.25, {'dx': 0, 'dz': 0}, 'back'), (z-.1, {}), (z+.2, {'k': 1.7, 'dz': .12, 'dy': -.1}, 'back'), (D, {})]); c.snd(w+.1, 'w'); c.snd(z, 'd')
    c.key(b, [(0, {'x': -.1, 'turn': -70, 'ht': 0}), (w-.3, {'x': -.55}, 'lin'), (w, {}), (w+.3, {'turn': 8, 'ht': 20, 'eo': 1.3}, 'back'), (D, {})], walk=[(0, w-.3)]); c.pan = [(0, dict(f=-.1)), (z-.1, dict(f=0)), (z+.3, dict(f=.4, r=.05, u=.04), 'out'), (D, dict(f=.55, r=.05, u=.04))]
@mv('baby_soft')
def _(c): D = c.D; w = c.at('했나'); c.key(c.one('BabyPrinter'), [(0, {'ey': -.5, 'ex': .2, 'ms': 0}), (.4, {}), (.9, {'ey': .9, 'roll': -5, 'eo': 1.25}), (w, {'roll': 5}), (w+.3, {'es': 1, 'ms': 1, 'sq': 1.05, 'roll': 0}, 'back'), (D, {'sq': 1, 'roll': 4})]); [c.pop(E2.heart(.11-.02*i, .03, '#F0578A', None, (.75+.16*i, -.3, 1.0+.2*i)), w+.15*i, 'p') for i in range(3)]
@mv('cab_note')
def _(c):
    D = c.D; w = c.at('주머니'); c.off(c.T['memo'], [(0, {'dz': -.06, 'k': 1.1}), (w, {'dz': -.04, 'k': 1.1}), (w+.4, {'dz': -.16, 'dy': .28, 'k': .55}, 'io'), (w+.5, {'k': .01})]); c.snd(w+.35, 'p'); c.key(c.one('Courier'), [(0, {'rf': 55}), (w, {}), (w+.4, {'rf': 44, 'lf': 44}), (w+.6, {'rf': 30}), (w+.72, {'rf': 46}), (w+.84, {'rf': 30}), (w+.96, {'rf': 46, 'es': 1, 'ms': 1, 'hu': 4}), (D, {})]); c.snd(w+.72, 'p'); c.snd(w+.96, 'p')
# ───────────── 3. 2층 ─────────────
@mv('f2_elev')
def _(c): elev(c, '2층 틈', bg=BLU, size=.46, wd=1.6, walk=False); w = c.at('어?'); qm(c, '어?', 2.1, 1.75, w, '#FFD24A', .7, y=.5); c.key(c.one('Courier'), [(0, {'y': 2.15, 'x': .4}), (.5, {}), (1.0, {'y': .9, 'x': .45}, 'lin'), (w, {}), (w+.15, {'z': .14, 'eo': 1.4}, 'out'), (w+.3, {'z': 0}), (c.D, {'ex': .8})]); c.hit(w, 't', .04); c.expk = [(0, {'e': .35})]
@mv('dent')
def _(c):
    D = c.D; t = .42; l = c.one('Lift'); c.key(l, [(0, {'o': 1, 'ey': 0, 'eo': .8}), (t-.24, {}), (t, {'o': .42, 'eo': 1.4}, 'lin'), (t+.09, {'o': .56}), (t+.18, {'o': .44}), (D, {})]); b = c.one('Courier'); c.key(b, [(0, {'y': 1.25, 'mo': 0, 'eo': 1, 'br': 0}), (t, {'y': .72}, 'lin'), (t+.05, {'sq': .8, 'mo': .7, 'eo': 1.5, 'br': -24}), (t+.28, {'sq': 1.08, 'z': .1}, 'out'), (t+.45, {'sq': 1, 'z': 0}), (D, {})], walk=[(0, t)], shake=[(t, t+.4)])
    c.show(c.T['pre'], 0, t); c.late.append(lambda u: E2.vis(b.parcel.root, u >= t)); c.hits = [(t, .24)]; c.snd(t-.2, 'w'); c.snd(t, 'B'); wave(c, (.6, -.1, .75), t, '#FFE27A', 2.3, False, .4); boom_(c, (.6, -.1, .85), t, ('#CF9A58', '#DBAA6A', '#FFD24A'), 36, 4.2, .1, 1.1); puff(c, (.6, -.1, .05), t, 20, 1.8, '#AAB3CC', .2)
    for k, o in c.T.items():
        if k[0] == 'z': c.off(o, [(0, {'k': 0}), (t, {}), (t+.1, {'k': 1}), (t+.55, {}), (t+.7, {'k': 0})])
    c.expk = [(0, {'e': .3})]; c.pan = [(0, dict(f=-.35)), (t-.03, dict(f=-.2)), (t+.12, dict(f=.15, u=.08, w=4), 'out'), (D, dict(f=.35, u=.08, w=2))]
@mv('bot_hide')
def _(c):
    D = c.D; w = c.at('못 본'); p = c.one('Parcel'); b = c.one('Courier'); c.key(p, [(0, {'turn': 0}), (w, {}), (w+.45, {'turn': 180}, 'back'), (D, {})]); c.snd(w, 'w'); c.key(b, [(0, {'hu': -16, 'ht': 0, 'ey': -1, 'ex': .3, 'eo': 1.3}), (w-.45, {}), (w-.25, {'hu': 0, 'ht': -30, 'ey': 0, 'ex': -1}), (w-.05, {'ht': 30, 'ex': 1}), (w+.45, {'ht': 0, 'ex': 0, 'eo': .9}), (w+.8, {'hu': 10, 'ey': 1, 'ht': -26, 'ex': -.8}), (D, {'hr': 5})]); qm(c, '딴청', .95, 1.55, w+.75, '#8FE3FF', .32); c.pan = [(0, dict(f=.25, u=-.1)), (w, dict(f=.1)), (D, dict(f=.3, u=.05))]
@mv('fr_open')
def _(c): D = c.D; w = .25; c.key(c.one('Fridge'), [(0, {'door': 0, 'eggo': 0}), (w, {}), (w+.55, {'door': 118}, 'out'), (w+.75, {'door': 112}), (w+.9, {'eggo': 1}), (D, {})]); u = c.at('불이'); b = c.one('Bulb'); c.key(b, [(0, {'glow': 1, 'eo': 0, 'sq': .9}), (u-.1, {}), (u+.1, {'eo': 1.2, 'sq': 1.15, 'glow': 1.5, 'es': 0}, 'back'), (u+.35, {'sq': 1, 'glow': 1}), (D, {'roll': 5})]); c.snd(w, 'w'); c.snd(u, 'd'); c.key(c.one('Courier'), [(0, {'x': 1.5, 'lf': 70}), (w, {}), (w+.45, {'x': 1.95, 'lf': 10}, 'out'), (D, {})]); c.pan = [(0, dict(f=-.2)), (D, dict(f=.5, r=-.1))]
@mv('bulb_proud')
def _(c): D = c.D; w = c.at('한 번도'); c.key(c.one('Bulb'), [(0, {'sq': .9}), (.4, {'sq': 1.12, 'roll': -5}, 'back'), (w, {'roll': 5}), (w+.2, {'glow': 1.7, 'sq': 1.15, 's': 1.08}, 'out'), (w+.5, {'glow': 1}), (w+.75, {'glow': 1.7}), (D, {'glow': 1.1, 'roll': 0})]); c.key(c.one('Fridge'), [(0, {'egg': 0}), (w, {'egg': -.8, 'egy': .6}), (w+.6, {'egg': .8}), (D, {})]); rays(c, .45, .82, 2.02, w, '#FFE9A0', 14, .66, .3, 50); c.snd(w, 'd'); spark(c, (.45, .2, 2.05), w, 16, 1.4, .03)
@mv('fr_dark')
def _(c):
    D = c.D; t = c.at('닫아')+.15; c.key(c.one('Fridge'), [(0, {'door': 112}), (t-.45, {}), (t, {'door': 0}, 'lin'), (D, {})]); c.key(c.one('Bulb'), [(0, {'glow': 1.2, 'eo': 1, 'ms': 1, 'es': 1}), (t-.35, {}), (t-.25, {'es': 0, 'eo': 1.5, 'ms': -.5}), (D, {})]); b = c.one('Courier'); c.key(b, [(0, {'turn': -40, 'lf': 20, 'lo': 30}), (t-.5, {}), (t-.3, {'lf': 85}), (t, {'lf': 95, 'lo': -20, 'x': 1.8}), (t+.3, {'lf': 0, 'lo': 8, 'x': 1.95, 'turn': -8}), (t+.55, {'eo': 0}), (t+.65, {'eo': 1.2}), (D, {'ex': -.7})]); c.hits = [(t, .12)]; c.snd(t-.3, 'w'); c.snd(t, 'B'); c.expk = [(0, {'e': .6}), (t-.05, {'e': .6}), (t+.02, {'e': -2.2}), (D-.3, {'e': -1.2}), (D, {'e': -1.0})]; c.snd(t+.05, 'c'); c.pan = [(0, dict(f=-.1)), (D, dict(f=.4, r=.1))]
@mv('bulb_ok')
def _(c): D = c.D; w = c.at('봐요'); c.key(c.one('Fridge'), [(0, {'door': 20, 'eggo': 1}), (.08, {}), (.5, {'door': 112}, 'out'), (D, {})]); c.key(c.one('Bulb'), [(0, {'es': 0, 'eo': 1.3}), (.5, {}), (.6, {'es': 1}), (w, {}), (w+.12, {'sq': .88}), (w+.3, {'sq': 1.16, 'glow': 1.7, 's': 1.1}, 'out'), (w+.5, {'sq': 1, 'glow': 1.1}), (w+.7, {'roll': -8}), (w+.95, {'roll': 8}), (D, {'roll': 0})]); c.snd(.1, 'w'); c.snd(w, 'd'); rays(c, .45, .82, 2.02, w, '#FFE9A0', 14, .66, .3, 50); c.expk = [(0, {'e': -.8}), (.5, {'e': .1})]
@mv('bulb_none')
def _(c): D = c.D; w = c.at('네가'); c.key(c.one('Bulb'), [(0, {'es': 1, 'ms': 1, 'br': 0, 'eo': 1, 'roll': 0}), (w-.3, {}), (w-.2, {'es': 0, 'eo': 1.5, 'br': -26, 'ms': -.5}, 'cut'), (w+.1, {'glow': .3, 'roll': -6}), (w+.25, {'glow': 1.4}), (w+.45, {'glow': .2, 'ex': -.9}), (w+.6, {'glow': 1.3, 'ex': .9}), (D, {'roll': 5, 'ex': 0, 'glow': 1})]); c.snd(w+.1, 'c'); c.snd(w+.45, 'c'); qm(c, '?', .98, 2.2, w, '#FF5A3D', .3, y=.0); c.key(c.one('Courier'), [(0, {'lf': 20, 'lo': 20}), (.15, {}), (.45, {'lf': 86, 'lo': 6}, 'back'), (w+.3, {'lf': 80}), (w+.5, {'lf': 88}), (D, {})])
@mv('eggs')
def _(c):
    D = c.D; w = .45; f = c.one('Fridge'); c.key(c.one('Bulb'), [(0, {'ey': -.8, 'ex': -.8}), (w, {'ex': .8}), (D-.6, {'ex': -.8}), (D, {'br': -26, 'ex': 0})]); dr = (-1, 1, -1, 1, 1); c.snd(w, 'p'); c.snd(w+.35, 'p'); c.snd(w+.7, 'p')
    def g(t):
        for i, e in enumerate(f.eggs): u = eio((t-w-.14*i)/.2); k = math.sin(t*2.4+i) if t > w+1.3 else 0; e.pose({**E2.Face.BASE, 'ex': .95*dr[i]*u*(1 if k < .93 else -.4), 'ey': .5*(1-u)+.3*u, 'eo': 0 if (t+i*.7) % 2.6 < .11 else 1, 'ms': -.3*u})
    c.late.append(g); c.pan = [(0, dict(f=-.1, u=.1)), (w+.9, dict(f=.25, u=.02), 'io'), (D, dict(f=.35, u=.04, r=.12))]
@mv('bulb_know')
def _(c): D = c.D; w = c.at('갑자기'); z = c.at('그게'); c.key(c.one('Bulb'), [(0, {'ms': .6, 'mo': 0, 'br': 0, 'ey': 0, 'roll': 0, 'eo': 1}), (w, {}), (w+.12, {'eo': 1.6, 'br': -28, 'ms': -.8, 'mo': .45, 'glow': .35}, 'cut'), (w+.3, {'glow': 2.4}), (w+.45, {'glow': .3}), (w+.65, {'glow': 1.6, 'roll': -8}), (z, {'glow': 1}), (D, {'roll': -5})], shake=[(w+.1, w+1.0)]); c.key(c.one('Fridge'), [(0, {'egg': 0}), (w, {}), (w+.3, {'egg': -1, 'eggo': 1.4}), (D, {})]); c.snd(w, 'B'); c.hits = [(w, .07)]; c.expk = [(0, {}), (w, {}), (w+.15, {'e': -.5}), (D, {'e': -.1})]; c.pan = [(0, dict(f=-.1, l=1)), (w, dict(f=.1)), (w+1.1, dict(f=-1.3, l=1.72, w=-9), 'io'), (z+.3, dict(f=-1.45, r=.42, l=1.66, w=0), 'io'), (D, dict(w=4))]; card(c, '2층 = 틈', 1.38, 1.9, z, YEL, INK, size=.2, wd=.92, h=.32, y=-.2)
# ───────────── 4. 3층 ─────────────
@mv('f3_elev')
def _(c):
    elev(c, '3층 질문', bg='#8A5A34', size=.4, wd=1.7, walk=False); w = c.at('계속'); c.key(c.one('Courier'), [(0, {'y': 2.15}), (.5, {}), (1.1, {'y': 1.0}, 'lin'), (1.3, {'z': .1, 'eo': 1.5}, 'out'), (1.45, {'z': 0}), (c.D, {})], walk=[(.5, 1.1)])
    for i, (x, z) in enumerate(((2.35, 2.35), (-1.9, 1.15), (2.5, 1.35), (-.25, 2.3))): qm(c, '왜?', x, z, w+.22*i, (RED, BLU, '#B5622E', GRN)[i], .46, y=.6)
@mv('dust_wide')
def _(c): D = c.D; b = c.one('Courier'); c.key(b, [(0, {'x': -1.95, 'turn': 60}), (1.5, {'x': -1.05}, 'lin'), (1.8, {'turn': 30}), (D, {'hu': -14, 'ey': -.8})], walk=[(0, 1.5)]); [puff(c, (-2.0+.4*k, -.9, .25), .2+.4*k, 9, .7, '#C6B79C', .16, seed=k) for k in range(4)]; [c.snd(.2+.35*k, 'w') for k in (0, 2)]; v = c.one('Vac'); c.key(v, [(0, {'eo': .2}), (1.5, {}), (1.9, {'eo': .75, 'ex': -.9}), (D, {'roll': -4})]); w = c.at('로봇'); qm(c, '?', -1.05, 1.75, w, size=.45)
def drop(c, x, y, z0, z1, t, r=.3, seed=0): o = ball(r, ('#B7A78C', '#C6B79C')[seed % 2], None, (x, y, z1)); c.off(o, [(0, {'dz': z0-z1}), (t-.35, {}), (t, {'dz': 0}, 'lin'), (t+.1, {'dz': .08}), (t+.2, {'dz': 0}), (c.D, {})]); puff(c, (x, y-.1, z1-.1), t, 10, .6, '#D6CAB2', .14, seed=seed); c.snd(t, 't'); return o
@mv('vac_ask')
def _(c): D = c.D; w = c.at('또'); qm(c, '왜?', -1.05, 1.6, c.at('왜'), size=.5, y=-.6); drop(c, .1, -.3, 3.6, 1.72, w+.2, .26); drop(c, 1.05, -.5, 3.6, 1.0, w+.5, .3, 1); c.key(c.one('Vac'), [(0, {'ey': 0, 'roll': 6}), (.4, {'ey': .8}), (w, {'roll': -6, 'ex': .5}), (w+.2, {}), (w+.26, {'sq': .84, 'eo': .1}, 'out'), (w+.5, {'sq': 1, 'eo': .5}, 'back'), (D, {'ex': .9, 'roll': 3})])
@mv('vac_ask2')
def _(c):
    D = c.D; a, b = c.at('왜'), c.at('왜', 1); o = E2.bowl(None, (-1.0, -.75, .95), .8, '#FFFFFF'); c.pop(o, .1); e = empty(None, (1.05, -.75, 1.1)); box((.72, .2, .4), '#22262E', e, bev=.05); box((.08, .16, .2), '#22262E', e, (.4, 0, 0), bev=.02); [box((.14, .05, .28), '#5CFF8F', e, (-.22+.2*i, -.1, 0), bev=.02, emit=1) for i in range(3)]; c.pop(e, c.at('충전'))
    qm(c, '왜?', -1.0, 1.68, a, size=.42, y=-.75); qm(c, '왜?', 1.05, 1.68, b, BLU, .42, y=-.75); c.key(c.one('Vac'), [(0, {'roll': 0, 'ex': 0}), (.3, {'roll': -14, 'ex': -.9}), (c.at('충전')-.1, {}), (c.at('충전')+.25, {'roll': 14, 'ex': .9}, 'back'), (D, {})])
@mv('bot_stern')
def _(c):
    D = c.D; w = c.at('충전'); b = c.one('Courier'); e = empty(b.root, (0, -.52, .5)); box((.62, .26, .36), '#22262E', e, bev=.05); box((.08, .2, .18), '#22262E', e, (-.35, 0, 0), bev=.02); [box((.13, .05, .26), '#5CFF8F', e, (-.19+.18*i, -.12, 0), bev=.02, emit=1) for i in range(3)]; c.pop(e, w-.15, 'p')
    c.key(b, [(0, {'br': 0, 'eo': 1, 'ms': 0, 'lo': 8, 'ro': 8, 'lf': 0, 'rf': 0}), (.25, {}), (.35, {'br': 26, 'eo': .55, 'ms': -.6, 'sq': 1.06}, 'cut'), (w-.1, {'sq': 1}), (w+.15, {'lf': 62, 'rf': 62, 'lo': -18, 'ro': -18, 'z': .08}, 'back'), (D-.9, {}), (D-.7, {'ht': -14}), (D-.45, {'ht': 14}), (D-.2, {'ht': -8}), (D, {'ht': 0})]); c.hits = [(.35, .1)]; c.snd(.33, 'B'); c.expk = [(0, {}), (.3, {}), (.42, {'e': -.75}), (D, {'e': -.45})]; c.pan = [(0, dict(f=-.5)), (.28, dict(f=-.3)), (.45, dict(f=.35), 'out'), (w-.05, {}), (w+.25, dict(f=-.15, u=.05)), (D, dict(f=-.05, u=.05))]
@mv('vac_ask3')
def _(c):
    D = c.D; w = c.at('왜'); g = c.T['g']; c.man(g, [(0, {'lo': 40, 'ro': 40}), (w, {'ht': 0}), (w+.4, {'ht': 16}), (D, {'ht': -10})], root=False); qm(c, '왜 살지?', -.35, 1.62, w, size=.4, y=-.3); c.key(c.one('Vac'), [(0, {'tilt': 20, 'eo': .9}), (.8, {'tilt': 58, 'eo': .6}), (w, {}), (w+.3, {'ey': 1, 'roll': 8}), (D, {'roll': -4})]); puff(c, (1.35, -.5, .7), .75, 12, .8, '#D6CAB2', .15); c.snd(.75, 't'); c.pan = [(0, dict(f=-.2, r=-.2)), (D, dict(f=.1, r=-.12, u=.1))]
@mv('vac_buried')
def _(c):
    D = c.D; a = c.at('무너')-.2; L = sorted(c.T['fall'], key=lambda o: o.location.z); r = random.Random(2)
    for i, o in enumerate(L): t = a+.15+(min(D-.7, a+1.25)-a)*i/len(L); c.off(o, [(0, {'dz': 3.2, 'dx': r.uniform(-.5, .5), 'dy': .8}), (t-.3, {}), (t, {'dz': 0, 'dx': 0, 'dy': 0}, 'lin'), (t+.08, {'dz': .07}), (t+.16, {'dz': 0}), (D+.2, {})])
    c.key(c.one('Vac'), [(0, {'eo': .5}), (a-.15, {}), (a, {'eo': 1.5, 'br': -24}), (a+.5, {'roll': 8}), (D, {'z': .1})], shake=[(a-.2, a+1.3)]); [c.hits.append((a+.12*k, .07)) for k in range(11)]; c.snd(a-.1, 'F'); c.snd(a+.5, 't'); c.snd(a+.8, 't'); c.snd(a+1.2, 'B'); [puff(c, (x, -.7, .3), a+t, 20, 1.7, '#D9CDB4', .15, d=1.1, up=1.1, seed=k) for k, (x, t) in enumerate(((-.5, .35), (.5, .6), (0, 1.15)))]
    l = ball(.05, '#FF5A4A', None, (.05, -.72, 1.5), emit=5); cyl(.018, .34, '#22262E', l, (0, .02, -.17)); c.off(l, [(0, {'k': 0, 'dz': -.4}), (D-.75, {}), (D-.5, {'k': 1, 'dz': 0}, 'back'), (D, {})]); c.snd(D-.6, 'p'); c.pan = [(0, dict(f=.3)), (a+.1, dict(f=.2)), (a+1.2, dict(f=-.3, u=.15), 'io'), (D, dict(f=-.1, u=.1))]
@mv('vac_clean')
def _(c):
    D = c.D; a, w = c.at('위잉'), c.at('어?'); v = c.one('Vac'); c.key(v, [(0, {'eo': .5, 'ey': 0, 'mo': 0, 'br': 0}), (a, {}), (a+.15, {'eo': .2}), (w-.1, {'roll': 1080}, 'io'), (w, {'eo': 1.5, 'mo': .6, 'br': -20, 'ey': -.8}, 'cut'), (w+.25, {'z': .2, 'sq': 1.08}, 'out'), (w+.4, {'z': 0, 'sq': .95}), (w+.55, {'sq': 1}), (D, {})], shake=[(a, w)]); L = c.T['suck']; r = random.Random(6)
    for o in L: t = a+.1+r.random()*(w-a-.5); L0 = o.location; c.off(o, [(0, {}), (t, {}), (t+.35, {'dx': -L0.x*.9, 'dy': (-.45-L0.y), 'dz': .45-L0.z, 'k': .02, 'dc': 300}, 'io'), (t+.36, {'k': 0}), (D+.5, {})])
    c.snd(a-.05, 'F'); [c.snd(a+.25*k, 'w') for k in range(1, 4)]; wave(c, (0, -.4, .2), a+.1, '#FFFFFF', 2.0); c.hits = [(a+.1*k, .03) for k in range(int((w-a)/.1))]; c.snd(w, 'd'); [c.pop(c.T[f's{i}'], w+.1+.15*i, None) for i in range(3)]; c.pan = [(0, dict(f=-.1)), (w, dict(f=.1)), (w+.3, dict(f=.5, u=.1), 'out'), (D, dict(f=.6, u=.1, w=4))]
@mv('bot_flat3')
def _(c):
    D = c.D; w = c.at('손도'); e = c.T['broom']; b = c.one('Courier'); c.key(b, [(0, {'rf': 20, 'lf': 10, 'hu': 4}), (.4, {'hu': -8}), (.65, {'hu': 6}), (w-.2, {'hu': -8, 'rf': 50, 'lf': 40}), *[(w+.3*k, {'turn': 34 if k % 2 else -14, 'x': -.55+.1*(k % 2)}) for k in range(1, int((D-w)/.3)+1)]]); c.off(e, [(0, {'k': 0}), (w-.35, {}), (w-.1, {'k': 1}, 'back'), *[(w+.3*k, {'db': 16 if k % 2 else -16}) for k in range(1, int((D-w)/.3)+1)]]); [c.snd(w+.3*k, 'r') for k in range(1, int((D-w)/.3))]; c.key(c.one('Vac'), [(0, {'eo': .8}), (w, {}), (w+.4, {'eo': 1.35, 'ms': 1}), (D, {'roll': -5})]); n = len(c.T['sw'])
    for i, o in enumerate(sorted(c.T['sw'], key=lambda o: -o.location.x)): t = w+.2+(D-w-.9)*i/n; c.off(o, [(0, {}), (t, {}), (t+.35, {'dx': 2.2, 'dz': .5, 'dc': 200, 'k': .3}, 'out'), (t+.45, {'k': 0}), (D+1, {})])
@mv('dust_blast')
def _(c):
    D = c.D; v = c.one('Vac'); b = c.one('Courier'); r = random.Random(4); px = lambda t: 2.2*math.sin(t*5.2); k = [(0, {'x': 2.6, 'turn': -60})]; n = int(D/.1)
    k += [(.1*i, {'x': 2.0*math.cos(.1*i*4.6), 'y': -.45+.5*math.sin(.1*i*4.6), 'turn': 50*math.sin(.1*i*4.6), 'roll': 9*math.sin(i*1.9)}, 'lin') for i in range(1, n)]; c.key(v, k, shake=[(0, D)]); X = lambda t: (2.0*math.cos(t*4.6), -.3+.5*math.sin(t*4.6), .3); trail(c, X, .05, D, ('#D6CAB2', '#C6B79C', '#EDE6DA', '#D6CAB2'), 60, .3); w = D-.75
    for i, o in enumerate(c.T['fly']): t = w-.5+.55*i/30+r.uniform(0, .1); L = o.location; c.off(o, [(0, {}), (t-.4, {}), (t-.2, {'dz': .5, 'dx': .3}, 'out'), (t+.25, {'dx': -.9-L.x+r.uniform(-.2, .2), 'dy': -.75-L.y, 'dz': 1.1-L.z+r.uniform(-.25, .25), 'dc': 300}, 'lin'), (D+.5, {})])
    c.key(b, [(0, {'eo': 1, 'ex': .8, 'lo': 8, 'ro': 8, 'mo': 0, 'hu': 0, 'lf': 0, 'rf': 0}), (.4, {'ex': -.8}), (.9, {'ex': .8}), (w-.25, {}), (w, {'eo': 1.5, 'mo': .7, 'lo': 75, 'ro': 75, 'hu': 10, 'br': -24}, 'back'), (D, {'x': -1.05})]); [c.hits.append((.2*i, .05)) for i in range(int(D/.2))]; c.snd(0, 'F'); [c.snd(.35+.45*i, 'w') for i in range(4)]; c.snd(D-.5, 'F'); c.pan = [(0, dict(r=.4, w=-5, f=-.1)), (w, dict(r=-.1, w=4, f=.1)), (D, dict(r=-.5, f=1.0, w=-3), 'io')]
@mv('bot_dusty')
def _(c):
    D = c.D; t = .22; b = c.one('Courier'); c.key(b, [(0, {'dust': 0, 'eo': 1.5, 'br': -20}), (t, {'dust': 1, 'sq': .88, 'eo': 0, 'br': 0}, 'cut'), (t+.3, {'sq': 1.03}, 'back'), (1.1, {'sq': 1}), (1.15, {'eo': 1.1}), (1.55, {}), (1.6, {'eo': 0}), (1.72, {'eo': 1.1}), (1.95, {}), (2.0, {'eo': 0}), (2.12, {'eo': 1.1}), (D, {'ex': .6})]); puff(c, (0, -.7, 1.1), t, 44, 1.9, '#B7A78C', .34, d=1.2, up=.5); boom_(c, (0, -.7, 1.1), t, ('#B7A78C', '#8A7C66', '#D6CAB2'), 40, 4.0, .12, 1.1); c.hits = [(t, .2)]; c.snd(t, 'B'); c.snd(t, 'P'); c.pan = [(0, dict(f=.3)), (t, dict(f=-.3), 'out'), (1.2, dict(f=-.1)), (D, dict(f=.45))]
    o = ball(.07, '#6A5D4E', None, (.3, -.72, .96)); c.off(o, [(0, {'k': 0}), (1.3, {'k': 1}), (2.0, {}), (2.4, {'dz': -.9}, 'lin')]); c.snd(2.35, 'c')
# ───────────── 5. 4층 ─────────────
@mv('ctrl_wide')
def _(c):
    D = c.D; w = c.at('누가'); q = sorted([o for o in c.tops if o.location.y > 2.05 and o.location.y < 2.25 and .8 < o.location.z < 3.3 and o.type in ('MESH', 'FONT')], key=lambda o: o.location.x)
    for o in q: k = round((o.location.x+2.7)/1.08); z = 0 if o.location.z > 2.3 else 1; t = .15+.09*k+.2*z; c.off(o, [(0, {'k': 0}), (t, {}), (t+.2, {'k': 1}, 'back'), (D, {})])
    [c.snd(.15+.18*k, 'p') for k in range(5)]; c.key(c.one('Cctv'), [(0, {'ht': 30, 'hu': 0, 'ex': 0, 'eo': .5}), (w, {}), (w+.45, {'ht': -38, 'hu': -10, 'eo': 1.1}, 'back'), (D, {'hz': -.45, 'hy': -1.95})]); c.snd(w, 'w'); card(c, '4층 설계', 1.0, 1.08, .3, '#7B5FD0', size=.38, wd=1.6, h=.56, y=.3, rot=-2); c.expk = [(0, {'e': -.3}), (1.2, {'e': .25})]; c.pan = [(0, dict(f=-.3, r=.2)), (D, dict(f=.35, r=-.05))]
@mv('cctv_proud')
def _(c): D = c.D; w = c.at('다 보고'); c.key(c.one('Cctv'), [(0, {'ht': 0, 'eo': .9}), (.3, {'ht': -46, 'ex': -.8}), (.75, {'ht': 46, 'ex': .8}, 'io'), (w+.1, {}), (w+.4, {'ht': 4, 'ex': 0, 'eo': .5, 'hr': 7, 'ms': 1, 'hy': -2.25}, 'back'), (D, {'hr': -4})]); c.snd(.1, 'w'); c.snd(.55, 'w'); c.snd(w+.2, 'd')
@mv('mon_dent')
def _(c):
    D = c.D; w = c.at('여섯')-.35; gap = .2
    for i in range(6):
        t = .02 if i == 0 else w+gap*(i-1); e = c.T[f'm{i}']; c.pop(e, t, None, .2); L, Rr, q, x = (c.T[f'{n}{i}'] for n in 'LRB!'); c.snd(t+.2, 't')
        def f(u, t=t, L=L, Rr=Rr, q=q, x=x):
            v = ((u-t-.1)/.85) % 1 if u > t+.1 else 0; h = eio(v/.25) if v < .25 else 1 if v < .8 else 1-(v-.8)/.2; L.location.x, Rr.location.x = -.5+.27*h, .5-.27*h; q.scale = (1-.42*max(0, (h-.6)/.4), 1, 1+.18*max(0, (h-.6)/.4)); q.rotation_euler.y = R(10*h); k = 1 if .25 < v < .8 else .001; x.scale = (k, k, k)
        c.fs.append(f)
    c.key(c.one('Courier'), [(0, {'hu': 10, 'eo': 1.3}), (.6, {}), (w, {'hu': 0, 'ht': -20}), (w+.6, {'hu': -18, 'ht': 14, 'ey': -1, 'z': -.05}), (D, {'x': 2.1, 'ht': 20, 'hu': -22, 'sq': .93})]); c.key(c.one('Cctv'), [(0, {'ms': 1}), (w, {'ht': -50}), (D, {'ht': -14})]); c.pan = [(0, dict(f=1.3, r=-1.2, u=.35)), (w, dict(f=1.0, r=-1.0, u=.3)), (w+.5, dict(f=0, r=0, u=0), 'io'), (D, dict(f=.1))]; c.hits = [(w+gap*k+.2, .025) for k in range(5)]
@mv('sub_screen')
def _(c):
    D = c.D; a, b = c.at('대문'), c.at('해지'); j = c.T['join']; c.off(j, [(0, {'k': .12}), (.35, {'k': .2}, 'back'), (a-.1, {}), (a+.18, {'k': 1.08}, 'back'), (a+.35, {'k': 1}), (D, {})]); c.hits = [(a+.15, .14)]; c.snd(.15, 'p'); c.snd(a+.12, 'B'); boom_(c, (-.7, 1.5, 1.8), a+.12, ('#CF2127', '#FFFFFF', '#FFD24A'), 26, 3.6, .09); c.pop(c.T['quit'], b, 'c'); z = c.at('깨알'); c.pop(c.T['ring'], z+.25, 'r'); c.key(c.one('Cctv'), [(0, {'ms': 1}), (a, {'ex': -.9}), (b, {'ey': -.8, 'ex': -.5}), (D, {})]); c.pan = [(0, dict(f=.1)), (b-.1, dict(f=-.1)), (z+.25, dict(f=3.55, r=1.1, u=-.47), 'io'), (D, dict(f=3.9, r=1.1, u=-.49))]
@mv('bot_bars')
def _(c):
    D = c.D; a, b, u = c.at('37'), c.at('86'), c.at('가만')
    for i, (t, d) in enumerate(((a-.1, .5), (b-.1, .8))): c.off(c.T[f'bar{i}'], [(0, {'k': 1})]); o = c.T[f'bar{i}']; c.fs.append(lambda s, o=o, t=t, d=d: setattr(o, 'scale', Vector((1, 1, max(.02, bk((s-t)/d)))))); c.pop(c.T[f'num{i}'], t+d*.7, 'd' if i else 'p')
    c.pop(c.T['auto'], u, 'p'); c.snd(b-.1, 'w'); boom_(c, (1.4, 1.1, 2.1), b+.5, CONF, 30, 3.0, .06); c.hits = [(b+.45, .09)]; c.snd(b+.45, 't'); m = c.at('미국'); r = random.Random(3)
    for i in range(7): t = m+.15*i; o = cyl(.1, .03, '#FFD24A', None, (.0+.1*(i % 2), 1.3, 1.16+.0*i), (0, 0, 0), rough=.2); c.off(o, [(0, {'k': 0, 'dz': 1.3}), (t, {}), (t+.05, {'k': 1}), (t+.4, {'dz': 0}, 'lin'), (t+.45, {'k': 0})]); c.snd(t+.4, 'c') if i % 2 else 0
    c.key(c.one('Courier'), [(0, {'rf': 20, 'ro': 20, 'ht': -10}), (.9, {'rf': 30, 'ro': 30}), (1.3, {'hu': 6}), (1.6, {'hu': -6}), (1.9, {'hu': 2}), (m, {}), (m+.35, {'rf': 92, 'ro': 14, 'ht': 10}, 'back'), (u, {'rf': 84}), (b, {}), (b+.5, {'rf': 112, 'eo': 1.45, 'z': .12}, 'out'), (b+.7, {'z': 0}), (D, {})]); c.pan = [(0, dict(f=-.1, r=-.2)), (m, dict(f=.1)), (b-.2, dict(f=.35, r=.15), 'io'), (b+.6, dict(f=.75, r=.3), 'out'), (D, dict(f=.85, r=.32))]
@mv('cctv_shout')
def _(c):
    D = c.D; w = c.at('이걸'); v = c.one('Cctv'); k = [(0, {'mo': 0, 'ms': 1, 'eo': 1, 'hz': -.1})]; t = .05
    while t < D-.3: n = len(k) % 2; k += [(t+.16, {'hz': .22, 'hr': 14 if n else -14, 'mo': .9, 'sq': 1}, 'out'), (t+.34, {'hz': -.08, 'hr': -6 if n else 6})]; t += .36
    c.key(v, k); rays(c, 0, 2.0, 1.85, w, '#FFD24A', 16, 4, .8, 60); boom_(c, (-1.0, .2, 1.3), .15, CONF, 40, 3.8, .07, 1.1, 5); boom_(c, (1.0, .2, 1.3), w, CONF, 40, 3.8, .07, 1.1, 5, 4); card(c, '나뿐이라고!', 0, 1.42, c.at('나뿐'), RED, size=.24, wd=1.4, h=.38, y=-.3, rot=-4); c.hits = [(.2+.36*i, .05) for i in range(int(D/.36))]; c.snd(.1, 'd'); c.snd(w, 'A'); [c.snd(.35+.36*i, 't') for i in range(int((D-.4)/.36))]; c.pan = [(0, dict(f=-.3, w=-5)), (D, dict(f=.15, w=6), 'io')]
@mv('bot_who')
def _(c): D = c.D; w = c.at('그 자리'); c.key(c.one('Cctv'), [(0, {'ht': 10, 'hz': .15, 'ms': 1, 'eo': .8}), (.3, {}), (w, {'ht': -26, 'hz': -.05}), (w+.8, {'eo': 1.4, 'ms': -.3}), (D, {'hr': -7, 'hz': -.12})]); c.key(c.one('Courier'), [(0, {'rf': 0, 'ro': 8, 'ht': 20}), (w-.15, {}), (w+.25, {'rf': 120, 'ro': 6}, 'back'), (D, {'rf': 114})]); c.snd(w+.1, 'w'); qm(c, '?', .2, 1.95, D-.75, '#FFD24A', .45); c.expk = [(0, {'e': .1}), (D, {'e': -.35})]; c.pan = [(0, dict(f=-.1)), (D, dict(f=.25, r=.1), 'io')]
@mv('cctv_coil')
def _(c):
    D = c.D; a, b, z = c.at('돌려요'), c.at('더'), c.at('꼬였'); c.key(c.one('Cctv'), [(0, {'coil': 0, 'hx': 1.1, 'hy': -1.7, 'ht': 0, 'ex': -.5, 'hr': 0, 'br': 0, 'ms': 0}), (a-.2, {}), (a+.45, {'coil': 1, 'hx': 1.5, 'hy': -1.3, 'ht': -60, 'ex': -1}), (b, {}), (b+.5, {'coil': 2, 'hx': 1.8, 'hr': 180}), (z-.1, {'coil': 2.2}), (z+.2, {'coil': 3.2, 'hr': 372, 'hx': 1.6, 'hy': -1.1, 'eo': 1.5}, 'back'), (z+.5, {'hr': 352, 'br': -18, 'ms': -.7}), (D, {'hr': 366})], shake=[(z-.1, z+.4)]); c.snd(a, 'w'); c.snd(b, 'w'); c.snd(z+.05, 'B'); c.hits = [(z+.1, .1)]; spark(c, (0, .6, 1.8), z+.1, 26, 3.2, .07)
    for i in range(5):
        s = star(.13); c.fs.append(lambda t, s=s, i=i: (setattr(s, 'hide_render', t < z+.25), setattr(s, 'location', (.55+.5*math.cos(t*5+i*1.257), .9+.3*math.sin(t*5+i*1.257), 2.28)))[0])
    c.snd(z+.4, 'd'); c.pan = [(0, dict(f=-.3, r=-.1)), (z, dict(f=.1)), (D, dict(f=.35, w=-5))]
@mv('sticker')
def _(c): D = c.D; w = c.at('대충'); c.off(c.T['st'], [(0, {'db': 30, 'k': .9}), (w, {'db': 14}), (w+.2, {'db': 0, 'k': 1.18}, 'back'), (D, {'k': 1.12})]); c.snd(.15, 'w'); c.snd(w, 't'); c.hit(w, 't', .05); c.key(c.one('Cctv'), [(0, {'eo': 1, 'ex': 0, 'br': 0}), (.4, {'ex': -1}), (w, {}), (w+.15, {'eo': 1.6, 'hz': .32, 'ms': -.6}, 'out'), (D, {'hz': .15})]); c.key(c.one('Courier'), [(0, {'rf': 0}), (.2, {}), (.5, {'rf': 96}, 'back'), (D, {'rf': 90})]); c.pan = [(0, dict(f=-.1)), (w-.25, dict(f=.1)), (w+.2, dict(f=1.7, r=.3, u=.05), 'out'), (D, dict(f=2.0, r=.32, u=.05))]
@mv('cctv_droop')
def _(c):
    D = c.D; w = c.at('내 설계'); c.key(c.one('Cctv'), [(0, {'hz': 0, 'hu': 0, 'eo': 1.1, 'ms': -.2, 'led': 1, 'hr': 0, 'ey': 0, 'br': -10}), (.5, {}), (w, {'hz': -.35, 'eo': .8}), (w+.9, {'hz': -.9, 'hu': -28, 'hr': -10, 'eo': .4, 'br': -28, 'ms': -1, 'ey': -.8}, 'bounce'), (w+1.0, {'led': 0}, 'cut'), (D, {})]); c.snd(w+.4, 'n'); q = [o for o in c.tops if abs(o.location.y-2.09) < .005]; L = [(o, o.location.x, o.scale.copy()) for o in q]
    def f(t):
        r = random.Random(int(t*12))
        for o, x, s in L: o.location.x = x+r.uniform(-.05, .05); o.scale = (s.x*r.uniform(.5, 1.05), s.y, s.z)
    c.fs.append(f); [c.snd(.1+.5*k, 'r') for k in range(3)]; c.expk = [(0, {'e': .2}), (w, {}), (D, {'e': -.35})]; c.pan = [(0, dict(f=-.1, u=.1)), (D, dict(f=.5, u=-.15))]
# ───────────── 6. 5층 ─────────────
@mv('f5_elev')
def _(c):
    elev(c, '5층 거울', bg='#B98A22', size=.4, wd=1.7); w = c.at('제일')-.3
    for i, p in enumerate((E2.Copier(ms=-.5, br=-24, eo=1.4, s=.62), E2.BabyPrinter(eo=1.4, br=-24, s=.85))): c.P.append(p); c.posed[id(p)] = dict(p.p); c.key(p, [(0, {'x': 3.7, 'y': -.75, 'turn': -50}), (w+.3*i, {}), (w+1.35+.3*i, {'x': -4.2}, 'lin')], walk=[(0, c.D)]); c.snd(w+.2+.3*i, 'w'); X = lambda t, i=i: (3.7-7.9*min(1, max(0, (t-w-.3*i)/1.35)), -.7, .08); trail(c, X, w+.3*i, w+1.35+.3*i, ('#F4EFE6',)*4, 24, .15, seed=i)
    b = c.one('Courier'); k, wk, sh = c.ov[b]; c.key(b, k[:-1]+[(w+.5, {}), (w+.8, {'ex': -1, 'ht': -20, 'eo': 1.4}), (c.D, {})], walk=wk)
@mv('mir_no')
def _(c): D = c.D; w = c.at('꼭대기'); t = c.at('아니')+.1; m = c.one('Mirror'); c.key(m, [(0, {'ex': 0}), (.3, {'ex': -.9}), (.55, {'ex': .9}), (.8, {'ex': -.9}), (1.05, {'ex': .9}), (t, {'ex': 0}), (t+.3, {'ey': -.9}), (c.at('그냥'), {'ey': 0}), (c.at('그냥')+.15, {'arms': 0, 'es': 1, 'ms': .9}, 'cut'), (D, {})]); c.off(c.T['pl'], [(0, {}), (t-.15, {'db': 4}), (t, {'db': -18}), (t+.5, {'dz': -2.6, 'db': -80, 'dy': -.4}, 'lin'), (D, {})]); c.snd(t, 'c'); c.hit(t+.45, 't', .05); g = c.at('그냥'); c.off(c.T['gl'], [(0, {'k': 0}), (g-.01, {}), (g, {'k': 1}), (g+.5, {'dx': .9}, 'io'), (g+.51, {'k': 0})]); c.snd(g+.1, 'd')
def pair(c, keys, **k):
    """밖의 로봇과 거울 속 로봇이 같은 동작을 좌우로 뒤집어 한다."""
    sw = dict(lf='rf', rf='lf', lo='ro', ro='lo'); neg = ('ht', 'hr', 'ex'); c.key(c.T['in'], keys, **k); c.key(c.T['out'], [(q[0], {sw.get(a, a): (-v if a in neg else v) for a, v in q[1].items()}, *q[2:]) for q in keys], **k)
@mv('mir_look')
def _(c): D = c.D; w = c.at('웬'); pair(c, [(0, {'eo': 1, 'hr': 0}), (w, {'ht': 0}), (w+.2, {'eo': 1.5, 'br': -20}, 'back'), (w+.7, {'hr': 16}), (D, {'hr': -12})]); qm(c, '?', -.55, 2.0, w+.1, size=.5, y=-.6); c.snd(w, 'w'); c.pan = [(0, dict(f=-.2)), (D, dict(f=.5, r=.15))]
@mv('mir_scary')
def _(c): D = c.D; w = c.at('저기'); pair(c, [(0, {'rf': 0, 'ro': 8, 'br': 0, 'ms': 0, 'eo': 1}), (w-.1, {}), (w+.2, {'rf': 92, 'ro': 4, 'br': 18, 'ms': -.7, 'eo': .7}, 'back'), (w+.9, {'rf': 84}), (w+1.1, {'rf': 94}), (D, {'hr': 8})]); qm(c, '누구?', -.9, 2.05, c.at('누구'), size=.4, y=-.6); c.snd(w, 'w'); c.pan = [(0, dict(f=-.2, r=-.1)), (D, dict(f=.55, r=.12))]
@mv('mir_hand')
def _(c): D = c.D; a, w = c.at('손'), c.at('저쪽'); pair(c, [(0, {'rf': 0, 'ro': 8, 'eo': 1}), (.15, {}), (.45, {'rf': 10, 'ro': 152}, 'back'), (w, {}), (w+.15, {'ro': 120}), (w+.3, {'ro': 155}), (w+.45, {'ro': 120}), (w+.6, {'ro': 152, 'eo': 1.5}), (D, {})]); c.snd(.25, 'w'); c.snd(w+.1, 'p'); c.snd(w+.4, 'p')
@mv('bot_ah')
def _(c): D = c.D; c.key(c.one('Courier'), [(0, {'mo': 0, 'eo': 1.3, 'ro': 150, 'br': 0}), (.35, {}), (.45, {'mo': .35, 'eo': 1.7, 'br': -26}, 'cut'), (.8, {}), (D, {'ro': 30, 'sq': .93, 'hu': -6, 'eo': 1.2})]); c.hits = [(.42, .05)]; c.snd(.42, 'B'); c.expk = [(0, {}), (.4, {}), (.5, {'e': -.7}), (D, {'e': -.25})]; c.pan = [(0, dict(f=-.3)), (.4, dict(f=-.2)), (.55, dict(f=.7), 'out'), (D, dict(f=.9))]; o = ball(.06, '#6A5D4E', None, (-.28, -.8, .92)); c.off(o, [(0, {}), (.9, {}), (1.3, {'dz': -.9}, 'lin')])
@mv('mir_wipe')
def _(c):
    D = c.D; w = c.at('내 얘기'); k = [(0, {'dust': 1, 'es': 1, 'ms': 1, 'rf': 20, 'ro': 20, 'br': 0})]+[(.15*i, {'sq': 1.04 if i % 2 else .97, 'hr': 5*(-1)**i}) for i in range(1, int((w-.2)/.15))]+[(w, {'sq': 1, 'hr': 0}), (w+.1, {'es': 0, 'ms': -.3, 'eo': 1.2, 'br': -22}, 'cut'), (w+.45, {'rf': 140, 'ro': -30}), (w+.65, {'ro': -8}), (w+.72, {'dust': 2}, 'cut'), (w+.9, {'ro': -34}), (w+1.1, {'ro': -8}), (w+1.3, {'ro': -34}), (D, {'rf': 60, 'ro': 0, 'hu': -8})]; pair(c, k); [c.snd(w+.5+.2*i, 'r') for i in range(4)]; c.expk = [(0, {}), (w, {}), (w+.3, {'e': -.3}), (D, {'e': -.15})]; c.pan = [(0, dict(f=-.2)), (w, dict(f=0)), (D, dict(f=.7, r=.15), 'io')]
@mv('mir_sorry')
def _(c):
    D = c.D; a, w = c.at('인정'), c.at('역시'); pair(c, [(0, {'hu': 0, 'tilt': 0, 'eo': 1}), (a-.35, {}), (a, {'tilt': -16, 'hu': -24, 'eo': .5}), (w-.1, {}), (w+.3, {'tilt': 0, 'hu': 0, 'eo': 1.4}, 'back'), (D, {'hu': -4})]); z = c.at('빠르')
    c.man(c.T['g'], [(0, {'x': 4.2}), (w-.25, {}), (w+.1, {'x': 1.75, 'sq': .88}, 'out'), (w+.3, {'sq': 1.05, 'lo': 150, 'ro': 150, 'z': .15}, 'back'), (w+.5, {'z': 0, 'sq': 1}), *[(w+.65+.14*i, {'lo': -8 if i % 2 else 14, 'ro': -8 if i % 2 else 14, 'lf': 72, 'rf': 72, 'lb': 30, 'rb': 30}) for i in range(int((D-w-.65)/.14))]]); [c.snd(w+.79+.28*i, 'p') for i in range(int((D-w-.8)/.28))]; c.snd(w-.15, 'w'); c.snd(w+.25, 'd'); boom_(c, (1.7, -.5, 1.4), w+.2, CONF, 44, 4.4, .08, 1.2, 5); boom_(c, (-1.9, -.3, .4), z, CONF, 36, 5.4, .08, 1.2, 6, 5); c.pan = [(0, dict(f=.5, r=-.35)), (w-.15, dict(f=.6, r=-.35)), (w+.2, dict(f=-.1, r=.1), 'out'), (D, dict(f=.2, r=.1))]
# ───────────── 7. 6층 ─────────────
@mv('f6_elev')
def _(c):
    elev(c, '6층 안경', bg='#7B4FC9', size=.4, wd=1.7); w = c.at('내가'); e = empty(None, (0, -4.0, 1.66))
    for k in (-1, 1): o = MM.E.torus_(.66, .05, '#F28A2E', e, (k*.76, 0, 0), (0, 0, 0))
    box((.22, .07, .07), '#F28A2E', e, (0, 0, .1), bev=.02); c.off(e, [(0, {'dz': 2.2, 'k': 1.1}), (w-.1, {}), (w+.35, {'dz': -.06, 'k': 1}, 'out'), (w+.5, {'dz': 0}), (c.D, {})]); c.snd(w, 'w'); c.snd(w+.35, 'c')
def arc(c, p, a, b, t, d=.55, h=.9, **end):
    """안경이 a 에서 b 로 포물선을 그리며 난다."""
    k = [(0, {**a}), (t, {})]+[(t+d*i/6, {e: a[e]+(b[e]-a[e])*i/6+(h*4*(i/6)*(1-i/6) if e == 'z' else 0) for e in b}, 'lin') for i in range(1, 7)]; c.key(p, k+[(t+d+.12, {**end}), (max(c.D, t+d+.2), {})])
@mv('shop_hungry')
def _(c): D = c.D; w = c.at('써'); G = [p for p in c.P if type(p).__name__ == 'Specs']; b = c.one('Courier'); T = b.p; arc(c, G[0], dict(x=-1.5, y=.6, z=1.02, s=1), dict(x=.35, y=-1.47, z=.84, s=.62), w-.35, .5, .6); c.hit(w+.15, 'P', .05); c.snd(w-.35, 'w'); spark(c, (.35, -1.6, 1.2), w+.15, 16, 2.2, .05); c.key(b, [(0, {'ex': -.8, 'ht': -24}), (w-.35, {}), (w+.1, {'ex': 0, 'ht': 0, 'hu': 0}), (w+.17, {'eo': 0, 'hr': -6}, 'cut'), (w+.2, {'hr': 0, 'ms': 1}), (D, {})]); g = G[0]; c.key(g, [*c.ov[g][0][:-1], (D, {})]); c.pan = [(0, dict(f=-.2)), (w, dict(f=.1)), (D, dict(f=.9, r=.1), 'io')]
@mv('st_chicken')
def _(c):
    D = c.D; ts = [c.at(w) for w in ('약국', '은행', '치과')]; r = random.Random(5)
    for x, t in zip((-2.25, 0, 2.25), ts): q = [o for o in c.tops if abs(o.location.x-x) < .1 and abs(o.location.z-1.75) < .01 and o.location.y < 1.6]; [c.off(o, [(0, {'k': 0}), (t, {}), (t+.05, {'k': 1.5}), (t+.28, {'k': 1}, 'back'), (D, {})]) for o in q]; c.hits.append((t+.05, .1)); c.snd(t, 'P'); spark(c, (x, 1.2, 1.75), t, 18, 3)
    for i, o in enumerate(c.T['dr']): t = .25+i*.17; c.off(o, [(0, {'dz': 4.5, 'da': 400}), (t, {}), (t+.45, {'dz': 0, 'da': 0}, 'lin'), (t+.55, {'dz': .14}), (t+.65, {'dz': 0}), (D+2, {})]); c.snd(t+.45, 't') if i % 2 else 0
    for i in range(22): o = E2.drum(None, (r.uniform(-3, 3), r.uniform(.2, 1.2), 0), (0, 0, 0), r.uniform(.6, .95)); t = r.uniform(0, D-.3); c.off(o, [(0, {'dz': 4.6}), (t, {}), (t+.8, {'dz': -.6, 'da': 500, 'db': 300}, 'lin')])
    b = c.one('Courier'); c.key(b, [(0, {'lo': 12, 'ro': 12}), (.2, {'lo': 120, 'ro': 120}, 'back'), *[q for i in range(int(D/.5)) for q in ((.3+.5*i, {'z': .2, 'sq': 1.06}, 'out'), (.5+.5*i, {'z': 0, 'sq': .92}))], (D+.3, {'sq': 1})]); c.pan = [(0, dict(f=-.5, w=-4)), (D, dict(f=.35, w=4), 'io')]
@mv('st_mon')
def _(c):
    D = c.D
    for i in range(3): o = c.T[f'd{i}']; n = int(D/.25); c.off(o, [(0, {'dx': 1.3})]+[(.25*k, {'dx': 1.3-1.5*k*.25/D, 'dz': .07*(k % 2), 'db': 4*(-1)**k}, 'lin') for k in range(1, n+1)])
    c.key(c.one('Courier'), [(0, {'x': -.4, 'sq': 1}), (D, {'x': -1.15, 'sq': .94}, 'lin')], walk=[(0, D)]); [c.snd(.2+.3*k, 't') for k in range(int(D/.3))]; r = random.Random(2)
    for i in range(26): o = box((.02, .02, .3), '#C4CCD8', None, (r.uniform(-3.4, 3.4), r.uniform(-1.9, .6), 0), bev=0); p = r.random(); c.fs.append(lambda t, o=o, p=p: setattr(o.location, 'z', 3.6-((t*1.9+p) % 1)*3.8))
@mv('st_love')
def _(c):
    D = c.D; w = c.at('윙크'); t_ = c.one('Trash'); c.key(t_, [(0, {'wk': 0, 'eo': 1, 'roll': 0}), (w-.15, {'roll': -5}), (w, {'wk': 1, 'roll': 7, 'sq': 1.07}, 'back'), (w+.4, {}), (w+.45, {'wk': 0}, 'cut'), (w+.7, {}), (w+.75, {'wk': 1}, 'cut'), (D, {'roll': -4, 'sq': 1})]); c.snd(w-.05, 'd'); r = random.Random(4)
    for i in range(9): t = w+.07*i; o = E2.heart(r.uniform(.1, .2), .04, ('#F0578A', '#FF2D5A')[i % 2], None, (.95, -1.55, 1.3), emit=.3); c.off(o, [(0, {'k': 0}), (t, {}), (t+.12, {'k': 1, 'dx': -.2, 'dz': .2}), (t+.65, {'dx': -1.7+r.uniform(-.2, .2), 'dz': r.uniform(-.3, .4)}, 'io'), (t+.75, {'k': 0})])
    for o in c.T['pt']: u = r.random(); c.off(o, [(0, {'dz': .5*u+.3, 'db': 200*u}), (D, {'dz': -.7-u*.4, 'dx': .4*u-.2, 'db': -200*u}, 'lin')])
    b = c.one('Courier'); c.key(b, [(0, {'ro': 20, 'rf': 20}), (w+.5, {}), (w+.6, {'z': .22, 'ro': 145}, 'out'), (w+.8, {'z': 0}), (D, {'hr': 10})]); g = [o for o in b.head.children if o.type == 'EMPTY' and len(o.children) > 5][-1]; s0 = g.scale.copy(); c.fs.append(lambda t: setattr(g, 'scale', s0*(1+.16*max(0, math.sin(t*9))*(t > w)))); c.snd(w+.55, 'p'); c.pan = [(0, dict(f=-.2, r=.2)), (w-.1, dict(f=.3, r=.35)), (D, dict(f=.1, r=0), 'io')]
@mv('shop_all')
def _(c):
    D = c.D; w = c.at('다들'); z = c.at('싸워'); G = c.P; X = (-1.5, 0, 1.5)
    for i, (p, s, col) in enumerate(zip(G, ('치킨!', '월요일!', '사랑!'), ('#F28A2E', '#5A6478', '#F0578A'))): card(c, s, X[i]*1.02, 2.2, .35+.2*i, col, size=.27, wd=1.1, h=.42, y=.1)
    k = [[(0, {'eo': 1})] for _ in G]; t = z-.75
    while t < D-.2:
        for i, d in ((0, .28), (2, -.28)): k[i] += [(t, {'x': X[i], 'roll': 0}), (t+.13, {'x': X[i]+d, 'roll': 10*(1 if d > 0 else -1), 'z': 1.12, 'br': 18, 'eo': .8}, 'out'), (t+.3, {'x': X[i], 'z': 1.02})]
        k[1] += [(t+.1, {'sq': 1}), (t+.17, {'sq': .84, 'br': 20, 'z': 1.1}), (t+.32, {'sq': 1.05, 'z': 1.02})]; c.hit(t+.13, 't', .06); spark(c, (-.7, -.1, 1.5), t+.13, 8, 2, .05); spark(c, (.7, -.1, 1.5), t+.13, 8, 2, .05); t += .42
    [c.key(p, q) for p, q in zip(G, k)]
@mv('bot_off6')
def _(c):
    D = c.D; w = c.at('벗고'); G = [p for p in c.P if type(p).__name__ == 'Specs']; X = (-1.5, 0, 1.5)
    for i, p in enumerate(G): t = max(.35, w-.35+.28*i); arc(c, p, dict(x=.0, y=-1.4-.09*(2-i), z=.84, s=.62), dict(x=X[i], y=.8, z=1.02, s=1), t, .5, .7); c.snd(t, 'P')
    t = max(.35, w-.35)+.6; c.key(c.one('Courier'), [(0, {'eo': 0, 'lf': 130, 'rf': 130, 'lo': -20, 'ro': -20}), (w-.2, {}), (w+.25, {'lo': 70, 'ro': 70, 'lf': 60, 'rf': 60}, 'out'), (t+.15, {'eo': 1.2, 'lf': 10, 'rf': 10, 'lo': 14, 'ro': 14}), (t+.45, {'z': .14, 'es': 1, 'ms': 1}, 'out'), (t+.6, {'z': 0}), (D+.2, {})])
@mv('st_boxes')
def _(c):
    D = c.D
    for i, w in enumerate(('집도', '나무도', '구름도')):
        t = c.at(w)+.05; a, b = c.T['htc'[i]+'0'], c.T['htc'[i]+'1']; [c.off(o, [(0, {}), (t-.02, {}), (t+.06, {'k': 0}), (D+.3, {})]) for o in a]
        for j, p in enumerate(b): s = p.p['s']; c.key(p, [(0, {'s': .01}), (t+.05*j, {}), (t+.25+.05*j, {'s': s}, 'back'), (D+.5, {})]); puff(c, (p.p['x'], p.p['y']-.9, p.p['z']+.5), t+.02, 12, .9, '#FFFFFF', .2, seed=i*3+j)
        c.hits.append((t, .08)); c.snd(t, 'P'); c.snd(t+.02, 't')
    c.key(c.one('Courier'), [(0, {'ht': -20, 'hu': 4}), (c.at('나무도'), {'ht': 20, 'hu': 8}), (c.at('구름도'), {'hu': 8}), (c.at('구름도')+.25, {'hu': 26, 'ht': 0, 'z': .15}, 'out'), (c.at('구름도')+.45, {'z': 0}), (D, {'lo': 60, 'ro': 60})]); c.pan = [(0, dict(f=.3)), (D, dict(f=-.15, o=6), 'io')]
@mv('shop_notme')
def _(c):
    D = c.D; w = c.at('원래'); G = [p for p in c.P if type(p).__name__ == 'Specs']
    for i, p in enumerate(G): c.key(p, [(0, {'roll': 0}), *[(.15+.16*k, {'roll': 9*(-1)**k, 'ex': .6*(-1)**k}) for k in range(8)], (1.55, {'roll': 0}), (w, {}), (w+.2, {'ex': (.9, .5, -.8)[i], 'ey': -.3, 'eo': 1.35}, 'back'), (D, {})])
    o = c.T['wear']; t = c.at('쓰고'); c.pop(o, t, 'd', .3); spark(c, (.5, -1.5, 1.15), t, 20, 2.2, .05); c.hits = [(t, .05)]; c.key(c.one('Courier'), [(0, {'eo': 1, 'br': 0, 'ht': -20}), (w, {}), (w+.2, {'ht': 0, 'eo': 1.3}), (t, {}), (t+.05, {'eo': 0, 'sq': .93}, 'cut'), (t+.3, {'sq': 1.04}, 'back'), (D, {'rf': 60, 'lf': 60, 'hr': 8, 'sq': 1})]); c.pan = [(0, dict(f=.3, r=-.3)), (w, dict(f=.1)), (t+.1, dict(f=.9, r=.3), 'out'), (D, dict(f=1.2, r=.35))]
@mv('bot_touch')
def _(c): D = c.D; w = c.at('제일'); c.key(c.one('Courier'), [(0, {'lf': 40, 'rf': 40, 'lo': 10, 'ro': 10}), (.5, {'lf': 122, 'rf': 122, 'lo': -24, 'ro': -24}, 'back'), *[(.6+.13*k, {'hr': 4*(-1)**k, 'sq': 1+.015*(-1)**k}) for k in range(int((w-.6)/.13))], (w, {'hr': 0}), (w+.25, {'sq': .9, 'lo': -34, 'ro': -34}), (D, {'hu': -5})], shake=[(w, D)]); o = c.T['wear']; c.off(o, [(0, {}), *[(.6+.13*k, {'dx': .025*(-1)**k, 'dz': .012*(-1)**k}) for k in range(int((w-.6)/.13))], (w, {'dx': 0, 'dz': 0}), (w+.15, {'k': 1.1}), (D, {'k': 1.18})]); [c.snd(.6+.26*k, 'c') for k in range(int((w-.6)/.26))]; c.snd(w, 'B'); c.expk = [(0, {}), (w, {'e': -.2}), (w+.15, {'e': -1.0}), (D, {'e': -.7})]; c.pan = [(0, dict(f=-.3)), (w, dict(f=0)), (w+.2, dict(f=.5, w=-4), 'out'), (D, dict(f=.7, w=-5))]
@mv('all_look')
def _(c):
    D = c.D; w = c.at('다 같이'); G = [p for p in c.P if type(p).__name__ == 'Specs']
    for i, p in enumerate(G): c.key(p, [(0, {'ex': 0, 'ey': -.4, 'eo': 1, 'ms': .4, 'br': 0, 'turn': 0}), (w+.1*i, {}), (w+.2+.1*i, {'ex': 1, 'ey': .2, 'eo': 1.4, 'ms': -.2, 'br': -14, 'turn': 22}, 'back'), (D, {})]); c.snd(w+.1*i, 'p')
    c.key(c.one('Courier'), [(0, {'ht': 0, 'ex': 0, 'br': 0, 'eo': 1}), (w+.5, {}), (w+1.0, {'ht': 30, 'ex': .9, 'eo': 1.35, 'br': -16}, 'io'), (D, {})]); c.pan = [(0, dict(r=-.75, f=.5)), (w+.4, dict(r=-.7, f=.5)), (D, dict(r=.75, f=.1), 'io')]; c.expk = [(0, {}), (D, {'e': -.25})]
@mv('gor_hi')
def _(c):
    D = c.D; w = c.at('고릴라'); g = c.one('Gorilla'); b = c.one('Courier'); N = dict(news=1, lf=62, rf=62, lb=44, rb=44, lo=2, ro=2, es=0, ms=0, mo=0); c.key(g, [(0, N), (w-.1, {}), (w+.05, {'lf': 34, 'rf': 34}), (w+.1, {'news': 0}, 'cut'), (w+.35, {'rf': 10, 'ro': 150, 'rb': 8, 'lf': 12, 'lo': 10, 'lb': 12, 'es': 1, 'ms': 1.2, 'sq': 1.05}, 'back'), *[(w+.5+.16*k, {'ro': 125 if k % 2 else 158, 'sq': 1}) for k in range(int((D-w-.5)/.16))]])
    c.key(b, [(0, {'turn': 10, 'ht': 20, 'eo': 1.2, 'mo': 0}), (w, {}), (w+.1, {'sq': .84}), (w+.3, {'z': .45, 'turn': 60, 'eo': 1.7, 'mo': .5, 'sq': 1.12, 'lo': 70, 'ro': 70, 'x': -1.1}, 'out'), (w+.5, {'z': 0, 'sq': .88}), (w+.7, {'sq': 1, 'lo': 30, 'ro': 30}, 'back'), (D, {})]); rays(c, .75, .9, 1.35, w, '#FFD24A', 16, 4.5, .9, 45); boom_(c, (.75, -.3, 1.3), w+.05, CONF, 60, 5.0, .09, 1.1, 5, 3, 1.8); wave(c, (.75, -.3, .05), w+.05, '#FFFFFF', 3.4); c.hits = [(w+.05, .2)]; c.snd(w, 'B'); c.snd(w+.05, 'A'); c.snd(w+.3, 'd'); c.pan = [(0, dict(f=-.1)), (w-.02, dict(f=.1)), (w+.15, dict(f=.3, r=.1, u=.08, w=-3), 'out'), (D, dict(f=.05, u=.08, w=2), 'io')]
@mv('replay')
def _(c):
    D = c.D; ts = [-.16, .7, 1.35, 1.95]; X, Z = (-1.33, 1.33), (2.14, .72)
    for i in range(4): t = ts[i]; c.off(c.T[f'c{i}'], [(-.5, {'k': .001, 'dy': -2}), (t, {}), (t+.22, {'k': 1, 'dy': 0}, 'back'), (D+.3, {})]); o = c.T[f'r{i}']; c.off(o, [(0, {'k': 0}), (t+.28, {}), (t+.3, {'k': 2.2}), (t+.48, {'k': .95}, 'out'), (t+.55, {'k': 1}), (D+.3, {})]); c.snd(max(0, t), 'w'); c.snd(t+.42, 'd'); c.hits.append((t+.45, .04))
    w = D-.75; c.pan = [(0, dict(f=2.5, r=-1.33, u=.62)), (.7, dict(f=2.5)), (.9, dict(r=1.33), 'io'), (1.3, {}), (1.5, dict(r=-1.33, u=-.75), 'io'), (1.9, {}), (2.1, dict(r=1.33), 'io'), (2.55, {}), (2.95, dict(f=-1.0, r=0, u=-.12), 'io'), (D, dict(f=-.85))]
    for p in c.P:
        if type(p).__name__ == 'Gorilla': c.key(p, [(0, {}), (w, {}), (w+.15, {'hu': 10}), (w+.35, {'hu': -4}), (w+.5, {'hu': 0}), (D+.1, {})])
@mv('bot_exp')
def _(c):
    D = c.D; a, w, z = c.at('공 패스'), c.at('9초'), c.at('절반'); M = [c.T[f'm{i}'] for i in range(4)]; P1 = [(-1.55, -.35, 1.15), (1.55, -.35, 1.15)]; P2 = [(-.75, 1.1, 1.2), (.75, 1.1, 1.2)]; d = .62
    for o, P_, ph in ((c.T['ball'], P1, 0), (c.T['ball2'], P2, .3)):
        def f(t, o=o, P_=P_, ph=ph): u = (t+ph)/d; i = int(u) % 2; v = u-int(u); A, B_ = Vector(P_[i]), Vector(P_[1-i]); o.location = A.lerp(B_, v)+Vector((0, 0, .55*4*v*(1-v))); o.rotation_euler.y = t*9
        c.fs.append(f)
    for i, m in enumerate(M): ph = 0 if i < 2 else .3; k = []; c.man(m, [(0, {'lf': 60, 'rf': 60, 'lb': 20, 'rb': 20})]+[(t, {'lf': 95 if n % 2 == (i % 2) else 55, 'rf': 95 if n % 2 == (i % 2) else 55}) for n, t in enumerate([d*j-ph for j in range(1, int(D/d)+2)]) if t > 0])
    [c.snd(d*j, 'p') for j in range(1, int(D/d))]; g = c.one('Gorilla'); q = [(0, {'x': 3.9, 'turn': -60}), (a, {}), (w+.1, {'x': .1}, 'lin'), (w+.25, {'turn': 0})]; q += [(w+.3+.14*k, {'lf': 70 if k % 2 else 40, 'rf': 40 if k % 2 else 70, 'lb': 95, 'rb': 95, 'lo': -10, 'ro': -10}) for k in range(7)]; q += [(w+1.4, {'turn': 60, 'lf': 10, 'rf': 10, 'lb': 12, 'rb': 12, 'lo': 12, 'ro': 12}), (max(w+2.6, D), {'x': -3.9}, 'lin')]; c.key(g, q, walk=[(a, w+.1), (w+1.4, D)]); [c.snd(w+.3+.28*k, 't') for k in range(4)]; card(c, '패스 몇 번?', -1.6, 2.45, a, BLU, size=.26, wd=1.5, h=.42, y=.3, t1=z-.15); card(c, '9초', 1.5, 2.45, w, RED, size=.34, wd=.95, h=.5, y=.3); card(c, '절반이 못 봄', -.75, 2.45, z, INK, '#FFD24A', .36, 2.2, .56, y=.3); c.pan = [(0, dict(f=-.1)), (w, dict(f=.1)), (D, dict(f=.3))]
@mv('bot_low')
def _(c):
    D = c.D; w = c.at('딱'); e = sign('딱 보면 안다', .24, 1.5, .4, YEL, INK, None, (0, -.7, 1.95)); c.snd(.25, 'p'); c.off(e, [(0, {'k': 0}), (.25, {}), (.5, {'k': 1}, 'back'), (w, {}), (w+.15, {'db': -14}), (w+.5, {}), (w+.95, {'dz': -2.4, 'db': -75, 'dy': -.3}, 'lin')]); c.snd(w, 'c'); c.hit(w+.9, 't', .06); c.key(c.one('Courier'), [(0, {'hu': -4, 'br': -10, 'eo': 1}), (w, {}), (w+.5, {'hu': 8, 'ey': .9}), (w+.95, {'hu': -18, 'ey': -1, 'sq': .9, 'eo': .8, 'br': -26}), (D, {'hr': 5})]); c.expk = [(0, {}), (D, {'e': -.2})]
@mv('pat')
def _(c): D = c.D; w = c.at('토닥'); ks = []; t = w-.35; c.key(c.one('Gorilla'), [(0, {'lf': 20, 'lo': 10}), (t-.15, {}), (t, {'lf': 118, 'lo': -14, 'lb': 20}), *[(t+.16*k, {'lf': 100 if k % 2 else 118}) for k in range(1, int((D-t)/.16))]]); [c.snd(t+.16*k, 'p') for k in range(1, int((D-t)/.16), 2)]; c.key(c.one('Courier'), [(0, {'br': -24, 'ms': -.5}), (t, {}), *[(t+.16*k, {'sq': .95 if k % 2 else 1, 'hu': -15 if k % 2 else -10}) for k in range(1, int((D-t)/.16))], (D, {'ms': .7, 'br': 0})])
@mv('note_me')
def _(c):
    D = c.D; w = c.at('나.'); o = [o for o in bpy.data.objects if o.type == 'FONT' and o.data.body == '나'][0]; p = c.T['pen']; L = p.location.copy(); c.off(o, [(0, {'k': 0}), (w-.5, {}), (w, {'k': 1}, 'out'), (w+.12, {'k': 1.9}, 'back'), (w+.4, {'k': 1.5}), (D, {})]); b = c.at('자기가'); tt = [(0, {'dx': 1.6, 'dz': -.3}), (.5, {'dx': .3, 'dz': .0}, 'out'), (w-.5, {}), (w-.45, {'dx': 0})]
    def f(t): k = 1 if w-.5 < t < w else 0; p.location = L+Vector((1.5*(1-eio(t/.6))+.5*(1-eio((t-w+.9)/.3))+.07*math.sin(t*33)*k+.5*eio((t-w-.05)/.3), 0, .05*math.sin(t*47)*k-.25*(1-eio(t/.6)))); p.rotation_euler = (0, R(-40+5*math.sin(t*33)*k), 0)
    c.fs.append(f); [c.snd(w-.5+.12*k, 'r') for k in range(5)]; c.hit(w+.03, 'B', .07); spark(c, (.1, -.6, .75), w+.03, 16, 2, .05); c.pan = [(0, dict(f=-.2, u=.1)), (w-.6, dict(f=.1, u=.05)), (w+.1, dict(f=1.0, u=-.28), 'io'), (D, dict(f=1.15, u=-.3))]
# ───────────── 8. 7층 ─────────────
@mv('cab_first')
def _(c):
    D = c.D; w, z = c.at('처음'), c.at('다들'); l = c.one('Lift'); n = [o for o in l.root.children if o.type == 'FONT' and o.data.body == '7'][0]; t = .35; c.fs.append(lambda u: setattr(n.data, 'body', '6' if u < t else '7')); c.off(n, [(0, {}), (t, {'k': 1}), (t+.05, {'k': 1.5}), (t+.3, {'k': 1}, 'back'), (D, {})]); c.snd(t, 'd'); c.hits = [(t, .05)]; c.key(l, [(0, {'es': 0, 'eo': 1}), (t, {}), (w, {'eo': 1.4}), (w+.1, {'es': 1, 'ms': 1.3}, 'cut'), (z, {}), (z+.1, {'es': 0, 'eo': .5, 'ms': .2}, 'cut'), (D, {'ex': -.6})]); boom_(c, (-1.0, -.6, 1.9), w, CONF, 36, 3.2, .07, .8, 5); boom_(c, (1.0, -.6, 1.9), w+.15, CONF, 36, 3.2, .07, .8, 5, 4); c.snd(w, 'P'); c.expk = [(0, {'e': .4})]
    g = c.one('Gorilla'); c.key(g, [(0, {'es': 0, 'lo': 10, 'ro': 10, 'lf': 20, 'rf': 20}), (w, {}), *[(w+.12*k, {'es': 1, 'lf': 66, 'rf': 66, 'lo': -18 if k % 2 else 6, 'ro': -18 if k % 2 else 6}) for k in range(1, int((z-w)/.12))], (z+.1, {'lo': 10, 'ro': 10, 'lf': 20, 'rf': 20}), (D, {})]); c.key(c.one('Courier'), [(0, {'hu': 2, 'es': 0}), (t, {'hu': 14}), (w, {}), (w+.1, {'z': .14, 'es': 1}, 'out'), (w+.3, {'z': 0}), (z, {}), (z+.1, {'es': 0, 'eo': 1.3}, 'cut'), (D, {'ex': .8})]); gp = (D-z-.5)/5; [c.pop(c.T[f'p{i}'], z+.15+gp*i, 'p') for i in range(5)]
@mv('f7_roof')
def _(c):
    D = c.D; w = c.at('그냥'); [c.off(c.T[n], [(0, {'dx': -s*.01}), (.15, {}), (.75, {'dx': s*1.9}, 'io'), (D, {})]) for n, s in (('dl', -1), ('dr', 1))]; c.snd(.05, 'd'); c.snd(.2, 'w'); c.expk = [(0, {'e': .3}), (.3, {'e': 1.3}), (.9, {'e': .8}), (w, {'e': .1}), (D, {'e': 0})]; rays(c, 0, 4.0, 1.6, .2, '#FFF6D0', 18, 7, 1.0, 30); r_ = bpy.data.objects['ray']; c.fs.append(lambda t: setattr(r_, 'hide_render', not .2 <= t < w)); cloth(c)
    c.key(c.one('Courier'), [(0, {'hu': 4}), (.8, {'hu': 10, 'z': .1}, 'out'), (1.0, {'z': 0}), (w, {}), (w+.3, {'ht': -24, 'hu': 0}), (D, {'ht': 24})]); c.key(c.one('Gorilla'), [(0, {}), (w+.2, {}), (w+.6, {'ht': 20}), (D, {'ht': -14})]); c.pan = [(0, dict(f=-.3)), (1.0, dict(f=.1)), (D, dict(f=.5, r=.1, u=.1))]
def cloth(c):
    """옥상 빨래가 바람에 나부끼고 구름이 흐른다."""
    L = [(o, o.rotation_euler.copy(), i) for i, o in enumerate([o for o in c.tops if o.type == 'MESH' and abs(o.location.y-2.98) < .01])]; S = [(o, o.location.x) for o in c.tops if o.type == 'MESH' and abs(o.location.y-11) < .01]
    def f(t):
        for o, e, i in L: o.rotation_euler = (R(9+9*math.sin(t*3+i*.8)), 0, e.z+R(5*math.sin(t*2.3+i)))
        for o, x in S: o.location.x = x+.12*t
    c.fs.append(f)
@mv('cat_chase')
def _(c):
    D = c.D; o = c.T['cap']; L = o.location.copy(); X = lambda t: 1.45*math.cos(t*2.6+.3); Y = lambda t: -.55+.45*math.sin(t*2.6+.3); cloth(c)
    def f(t): o.location = (X(t+.28), Y(t+.28), .16+.1*abs(math.sin(t*9))); o.rotation_euler = (0, -t*16, 0)
    c.fs.append(f); k = []
    for i in range(int(D/.12)+2): t = .12*i; dx, dy = X(t+.1)-X(t), Y(t+.1)-Y(t); a = math.degrees(math.atan2(dx, -dy)); k.append((t, {'x': X(t), 'y': Y(t), 'z': .26*abs(math.sin(t*8)), 'turn': a, 'pw': .9*abs(math.sin(t*8)), 'sq': 1+.1*math.sin(t*16)}, 'lin'))
    for i in range(1, len(k)):
        a, b = k[i-1][1], k[i][1]
        while b['turn']-a['turn'] > 180: b['turn'] -= 360
        while b['turn']-a['turn'] < -180: b['turn'] += 360
    c.key(c.one('Cat'), k); [c.snd(.2+.39*i, 'p') for i in range(int((D-.2)/.39))]; c.snd(.1, 'w'); [c.snd(.1+.5*i, 'c') for i in range(int(D/.5))]
@mv('bot_cat')
def _(c): D = c.D; w = c.at('제일'); cloth(c); c.key(c.one('Courier'), [(0, {'x': -1.9, 'hu': 0}), (.6, {'x': -.55}, 'lin'), (.75, {'sq': .94}), (w, {'sq': 1}), (w+.35, {'tilt': -12, 'hu': -16, 'turn': 34}), (D, {'tilt': -14})], walk=[(0, .6)]); c.key(c.one('Cat'), [(0, {'ex': .6, 'hu': -4, 'pw': .7}), (.3, {'pw': .9}), (.45, {'pw': .6}), (.6, {'pw': .9}), (.75, {'pw': 0}), (w, {'ex': -.7, 'hu': 12, 'eo': 1.1}), (D, {'hr': -10})]); qm(c, '?', .5, 1.5, D-.75, size=.46)
@mv('cat_floor')
def _(c):
    D = c.D; w = c.at('여기'); cloth(c); z = c.at('바닥'); c.key(c.one('Cat'), [(0, {'hu': 0, 'ey': 0, 'hr': 0}), (.15, {'hu': 24, 'ey': 1, 'eo': 1.2}), (w-.1, {}), (w+.1, {'hu': -12, 'ey': -.9, 'eo': .7, 'pw': .7}), (z-.02, {'pw': .7}), (z+.06, {'pw': 0}), (z+.2, {'pw': .7}), (z+.3, {'pw': 0}), (D, {'hu': 2, 'ey': 0, 'hr': -6, 'eo': .5})]); [c.snd(z+t, 't') for t in (.05, .29)]; puff(c, (.2, -.75, .03), z+.05, 10, .7, '#EDEBE0', .12); puff(c, (.2, -.75, .03), z+.3, 10, .7, '#EDEBE0', .12, seed=5); wave(c, (.2, -.7, .04), z+.05, '#FFFFFF', .9)
@mv('cat_boxq')
def _(c): D = c.D; w = c.at('상자'); cloth(c); c.key(c.one('Cat'), [(0, {'ex': 0, 'eo': .8, 'x': -.8, 'pw': 0}), (w-.25, {'ex': .8}), (w, {'eo': 1.7, 'sq': 1.1, 'z': .15}, 'out'), (w+.15, {'z': 0, 'sq': .86}), *[(w+.25+.09*k, {'roll': 5*(-1)**k, 'x': -.72+.02*k}) for k in range(int((D-w-.25)/.09))], (D+.1, {'pw': .6})]); qm(c, '!', -.45, 1.5, w, size=.5); c.snd(w, 'd')
@mv('trophy_up')
def _(c):
    D = c.D; t = .5; o = c.T['tr']; w = c.at('당신'); cloth(c); c.show(c.T['shut'], 0, t); c.show(c.T['open'], t); c.key(c.T['shut'], [(0, {}), *[(.08*k, {'roll': 4*(-1)**k, 'sq': 1+.05*(-1)**k}) for k in range(1, 6)], (t, {'sq': 1.12, 'roll': 0})]); c.off(o, [(0, {'dz': -.7, 'k': .3}), (t, {}), (t+.35, {'dz': .5, 'k': 1.15, 'dc': 360}, 'out'), (w-.1, {'dz': .2, 'dc': 720}), (w+.15, {'k': 1.45, 'dz': .16, 'dy': -.3}, 'back'), (D, {'k': 1.4, 'dc': 726})]); rays(c, .1, 1.1, 1.5, t, '#FFD24A', 16, 5, 1.0, 40); boom_(c, (.1, 0, .8), t, CONF, 70, 5.2, .09, 1.3, 5, 3, 2.2); wave(c, (.1, .1, .7), t, '#FFE27A', 3.0); wave(c, (.1, .1, .05), t, '#FFFFFF', 3.4); c.hits = [(t, .2), (w+.05, .08)]; c.snd(.1, 'c'); c.snd(t, 'B'); c.snd(t+.1, 'd'); c.snd(t+.05, 'F'); c.snd(w, 'd')
    for n, a in (('Cat', {'hu': 12}), ('Courier', {'ro': 20})): p = c.one(n); c.key(p, [(0, {'eo': 1, 'mo': 0}), (t, {}), (t+.2, {'z': .3, 'eo': 1.6, 'sq': 1.1, **({'mo': .6, 'ro': 80, 'lo': 80, 'br': -18} if n == 'Courier' else {})}, 'out'), (t+.4, {'z': 0, 'sq': .9}), (t+.6, {'sq': 1}), (w, {}), (D, {'hu': 10})])
    c.pan = [(0, dict(f=.6, u=-.15)), (t, dict(f=.5)), (t+.25, dict(f=-.3, u=.15), 'out'), (w-.1, dict(f=-.1)), (w+.25, dict(f=.9, u=.05), 'out'), (D, dict(f=1.05, w=3))]
@mv('trophy_edge')
def _(c):
    D = c.D; a, b, z = c.at('툭'), c.at('툭', 1), c.at('떨어'); o = c.T['tr']; c.off(o, [(0, {'dx': 0}), (a+.05, {}), (a+.12, {'dx': .26, 'db': 8}, 'out'), (a+.25, {'db': 0}), (b+.05, {}), (b+.12, {'dx': .55, 'db': 14}, 'out'), (b+.3, {'db': 3}), (z-.15, {}), (z, {'dx': .8, 'db': 40}), (z+.2, {'dx': 1.0, 'db': 80, 'dz': -.35}), (z+.65, {'dx': 1.15, 'db': 230, 'dz': -4.2}, 'lin')]); p = c.one('Cat'); c.key(p, [(0, {'pw': .5, 'ex': .6, 'eo': .8}), (a-.05, {'pw': .5}), (a+.1, {'pw': 1.0, 'x': -.68}, 'out'), (a+.3, {'pw': .5}), (a+.35, {'ex': -.4, 'ey': .2}), (b-.05, {'pw': .5, 'ex': .6}), (b+.1, {'pw': 1, 'x': -.45}, 'out'), (b+.3, {'pw': .5}), (z-.25, {}), (z-.05, {'pw': 1.05, 'x': -.15}, 'out'), (z+.25, {'pw': .2, 'hu': -18, 'ey': -1, 'ex': .8}), (D, {'eo': .5})]); [c.hit(t+.1, 't', .04) for t in (a, b, z-.1)]; c.snd(z+.1, 'F'); c.pan = [(0, dict(f=.1)), (z, dict(f=.3, r=.1)), (D, dict(f=.0, r=.35, u=.15), 'io')]
@mv('cat_box')
def _(c):
    D = c.D; t = c.at('쏙')-.1; w = c.at('턱'); p = c.one('Cat'); b = c.one('Parcel'); cloth(c); g = empty(None); J = [(0, {'body': 1, 'x': -2.0, 'y': -.1, 'z': 0, 'turn': 70, 'es': 0, 'eo': 1.4, 'hr': 0, 'ht': 0, 'hu': 0}), (t-.5, {'x': -1.35}), (t-.38, {'sq': .78})]+[(t-.38+.38*i/5, {'x': -1.35+1.4*i/5, 'z': .5*i/5+.95*4*(i/5)*(1-i/5), 'sq': 1.1, 'turn': 70-70*i/5}, 'lin') for i in range(1, 6)]
    c.key(p, J+[(t+.02, {'body': 0, 'x': .05, 'y': 0, 'z': .5, 'sq': 1}, 'cut'), (t+.15, {'z': -.25}), (t+.45, {'z': .5}, 'back'), (t+.7, {'z': .42, 'eo': 1}), (w-.1, {}), (w+.3, {'x': .3, 'z': .34, 'hr': 15, 'ht': -6, 'y': -.18}), (w+.35, {'es': 1}, 'cut'), (D, {'hr': 12, 'z': .32})]); c.key(b, [(0, {}), (t, {}), (t+.1, {'sq': .84}, 'out'), (t+.35, {'sq': 1.05}, 'back'), (t+.5, {'sq': 1}), (D+.1, {})]); c.snd(t-.38, 'w'); c.hit(t, 'P', .1); puff(c, (0, -.3, .9), t, 16, 1.1, '#E8D9BF', .15); c.snd(w+.3, 'n'); c.pan = [(0, dict(f=-.2, r=-.2)), (t, dict(f=0, r=0)), (D, dict(f=.9, u=.05, r=.1), 'io')]
def falling(c, t0, t1, x=.95, y=-.8, z=1.2, spin=420):
    """트로피가 창밖으로 떨어진다."""
    o = c.T['tr']; L = o.location.copy(); e = o.rotation_euler.copy(); P = lambda t: (L.x+.12*math.sin(t*5), L.y, 3.6-4.6*((t-t0)/(t1-t0))**1.35 if t > t0 else 3.9)
    c.fs.append(lambda t: (setattr(o, 'location', P(t)), setattr(o, 'rotation_euler', (e.x, e.y+R(spin*t), .3*math.sin(t*4))))); trail(c, lambda t: Vector(P(t))+Vector((0, .1, .5)), t0, t1, ('#FFFFFF', '#FFE27A', '#FFFFFF', '#FFF4D0'), 40, .1); c.snd(t0, 'F'); return P
@mv('fall6')
def _(c):
    D = c.D; a, b = c.at('내 거'), c.at('내 거', 1); falling(c, .5, D-.15); S = [p for p in c.P if type(p).__name__ == 'Specs']
    for i, p in enumerate(S): x, z = p.p['x'], p.p['z']; c.key(p, [(0, {'eo': .8, 'ey': 0, 'mo': 0, 'ex': -.3}), (.55, {}), (.75, {'eo': 1.5, 'ey': 1, 'ex': .6}, 'back'), (a+.06*i, {'ey': .2}), (a+.2+.06*i, {'mo': .9, 'y': -.55, 'x': x+.22, 'z': z+.12, 'roll': 12}, 'out'), (a+.4, {'y': -.2, 'x': x, 'z': z}), (b+.06*i, {'ey': -.6}), (b+.2+.06*i, {'y': -.6, 'x': x+.3, 'z': z+.1, 'roll': 16}, 'out'), (D, {'y': -.35, 'ey': -1})])
    card(c, '내 거!', -1.35, 1.95, a, '#F28A2E', size=.3, wd=.95, h=.46, rot=-6); card(c, '내 거!', -1.35, 1.35, b, '#F0578A', size=.3, wd=.95, h=.46, rot=5); c.hits = [(a+.1, .06), (b+.1, .06)]; c.pan = [(0, dict(f=-.1, u=.25)), (D, dict(f=.1, u=-.15), 'io')]
@mv('fall4')
def _(c): D = c.D; w = .45; falling(c, .15, D-.15, spin=520); c.key(c.one('Cctv'), [(0, {'hy': -1.4, 'mo': 0, 'ey': .6, 'eo': 1}), (w-.1, {}), (w+.2, {'hy': -2.7, 'hx': .55, 'mo': .9, 'eo': 1.5, 'ey': 0, 'ht': 10}, 'back'), (D-.3, {'hz': -.25, 'hu': -18, 'ey': -.8}), (D, {})]); card(c, '접니다!', -1.15, 1.95, w, BLU, size=.3, wd=1.15, h=.46, rot=-5); c.hits = [(w+.1, .07)]; c.snd(w, 'w'); c.pan = [(0, dict(f=-.1, u=.2)), (D, dict(f=.15, u=-.15), 'io')]
@mv('gan_pick')
def _(c):
    D = c.D; t = c.at('톡')+.02; w, z = c.at('당신이'), c.at('역시'); g, o = c.T['g'], c.T['tr']; c.man(g, [(0, {'x': -1.2, 'turn': 50}), (t-.25, {'x': 0, 'turn': 20}, 'lin'), (t, {'turn': 4}), (t+.06, {'sq': .74}, 'out'), (t+.35, {'sq': 1.05}, 'back'), (w-.1, {'sq': 1}), (w+.15, {'rf': 75, 'rb': 65, 'ro': 2, 'ht': 14, 'hu': -4}), (z-.1, {}), (z+.2, {'rf': 20, 'ro': 165, 'rb': 0, 'lf': 20, 'lo': 120, 'hu': 12, 'ht': 0, 'z': .2, 'sq': 1.05}, 'back'), (z+.4, {'z': 0, 'sq': .95}), (z+.6, {'sq': 1}), (D, {'hr': 6})], walk=[(0, t-.25)])
    P = [(0, (0, -.6, 5.5), 0), (t, (0, -.6, 2.14), 0), (t+.3, (.3, -.85, 2.75), 200), (w, (.44, -1.25, 1.05), 360), (z-.1, (.44, -1.25, 1.08), 360), (z+.2, (.66, -.78, 2.12), 360), (D, (.68, -.78, 2.1), 368)]
    def f(u):
        for (a, p, r), (b, q, s) in zip(P, P[1:]):
            if u <= b: v = min(1, max(0, (u-a)/(b-a))); v = v*v if b == t else eio(v); o.location = Vector(p).lerp(Vector(q), v); o.rotation_euler = (0, R(r+(s-r)*v), 0); return
    c.fs.append(f); c.hits = [(t, .18), (z+.15, .12)]; c.snd(.15, 'F'); c.snd(t, 't'); c.snd(t, 'P'); spark(c, (0, -.7, 2.2), t, 30, 3.2, .08); wave(c, (0, -.7, 2.2), t, '#FFE27A', 1.7, False); rays(c, .1, .9, 1.6, z, '#FFD24A', 16, 5, .9); boom_(c, (0, -.5, 1.2), z+.1, CONF, 60, 5.2, .09, 1.2, 5, 4, 2); c.snd(w, 'd'); c.snd(z+.1, 'B'); c.snd(z+.15, 'd'); c.pan = [(0, dict(f=-.3, u=.1)), (w-.2, dict(f=0)), (w+.1, dict(f=1.6, r=.15, u=-.02), 'out'), (z-.1, dict(f=1.7)), (z+.2, dict(f=-.1, r=0, u=.15), 'out'), (D, dict(f=.2))]
@mv('gan_walk')
def _(c): D = c.D; g, o = c.T['g'], c.T['tr']; X = lambda t: -1.5+2.1*t/D; c.man(g, [(0, {'x': -1.5, 'turn': 62, 'hu': 34, 'ro': 165, 'rf': 20, 'lf': 20}), (D, {'x': .6}, 'lin')], walk=[(0, D)]); c.fs.append(lambda t: (setattr(o, 'location', (X(t)+.1, -1.3, 2.28+.05*abs(math.cos(t*15)))), setattr(o, 'rotation_euler', (0, R(6*math.sin(t*9)), 0)))); [c.snd(.2+.21*k, 'p') for k in range(int((D-.2)/.21))]; c.pan = [(0, dict(f=.3, r=-.5)), (D*.6, dict(f=.2, r=-.1)), (D, dict(f=.5, r=.6, u=-.3), 'io')]
@mv('gan_hole')
def _(c): D = c.D; t = .5; c.man(c.T['g'], [(0, {'z': .15, 'lo': 140, 'ro': 140, 'hu': 10}), (.12, {'z': .28}), (t, {'z': -3.2}, 'lin'), (D, {})]); wave(c, (.1, -.9, .05), t-.1, '#FFFFFF', 2.2); puff(c, (.1, -.9, .05), t, 26, 1.7, '#E8E0D0', .24, d=1.0, up=1.0); c.hits = [(t+.1, .2)]; c.snd(0, 'w'); c.snd(t-.1, 'P'); c.snd(t+.12, 'B'); h = c.T['hand']; c.off(h, [(0, {'dz': -1.6}), (t+.35, {}), (t+.65, {'dz': .08}, 'back'), (t+.8, {'dz': 0}), (D-.1, {'db': 7})]); c.snd(t+.5, 'd'); c.pop(c.T['b1'], t+.45, 'p'); c.pop(c.T['pole'], t+.45, None); c.pan = [(0, dict(f=-.3)), (t, dict(f=-.1)), (D, dict(f=.5), 'io')]
@mv('roof_ask')
def _(c):
    D = c.D; a, w, z = c.at('믿는'), c.at('거기가'), c.at('더는'); b = c.one('Courier'); cloth(c); k = [(0, {'x': -2.6, 'z': 0, 'turn': 60, 'es': 0})]; T0 = .15; n = (a+.1-T0)/3
    for i in range(3): t = T0+n*i; k += [(t, {}), (t+n*.45, {'x': -2.03+.56*i, 'z': .24*(i+1)+.28, 'sq': 1.08}, 'out'), (t+n*.75, {'x': -1.75+.56*i, 'z': .24*(i+1), 'sq': .9}), (t+n*.95, {'sq': 1})]; c.snd(t+n*.7, 'p')
    c.key(b, k+[(w-.1, {'turn': 10}), (w+.05, {'ro': 110, 'rf': 40}), (w+.25, {'es': 1, 'ms': 1.1, 'ro': 20, 'rf': 10}, 'back'), (z, {}), (z+.35, {'sq': .84, 'turn': -12}), (D, {'hu': 10, 'hr': 6})]); o = c.T['flag']; c.off(o, [(0, {'dz': 2.6}), (w, {}), (w+.22, {'dz': 0}, 'lin'), (w+.3, {'db': 9}), (w+.42, {'db': -6}), (w+.55, {'db': 0}), (D, {'db': 2})]); c.hit(w+.2, 't', .1); c.snd(w, 'w'); puff(c, (-.42, .2, .75), w+.2, 12, .7)
    for i in range(3, 7): s = c.T[f's{i}']; t = z+.1+.14*(i-3); c.off(s, [(0, {}), (t, {}), (t+.12, {'dz': .1}, 'out'), (t+.28, {'dz': 0}), (D+.4, {})]); c.snd(t, 'c')
    c.key(c.one('Cat'), [(0, {}), (z, {'hu': -12}), (z+.5, {'hr': 12, 'eo': .5}), (D, {'pw': .5})]); c.pan = [(0, dict(f=.3, r=-.5)), (w, dict(f=.7, r=-.45, u=-.05)), (z-.1, dict(f=.8, r=-.45)), (z+.6, dict(f=-.1, r=0, u=.05), 'io'), (D, dict(f=0))]
@mv('sit_wide')
def _(c):
    D = c.D; cloth(c)
    for j, p in enumerate(c.P): T = p.p; n = type(p).__name__; c.key(p, [(0, {})]+[(.6*k, {'roll': T['roll']+3*(-1)**k}) for k in range(1, int(D/.6)+2)]) if n != 'Parcel' else None
    for i in range(3): o = empty(None, (0, 9, 0)); [box((.34, .03, .05), '#3A4254', o, (k*.15, 0, .05), (0, k*-22, 0), bev=0) for k in (-1, 1)]; c.fs.append(lambda t, o=o, i=i: (setattr(o, 'location', (-5.5+2.6*t+.8*i, 9, 3.0+.3*i+.12*math.sin(t*6+i))), setattr(o, 'scale', (1, 1, 1+.8*math.sin(t*14+i)))))
    c.snd(.4, 'n'); c.pan = [(0, dict(f=-.2, o=-5)), (D, dict(f=.35, o=5), 'io')]
@mv('bot_call')
def _(c):
    D = c.D; a, b = c.at('짬뽕'), c.at('하나는'); cloth(c); [c.pop(c.T[f'b{i}'], a+.15+.25*i, 'P', .3, dz=.5) for i in range(2)]; x, z = .6, 1.95; e = sign('1층', .22, .6, .34, BLU, '#FFFFFF', c.T['b1'], (0, -.45, .1)); c.off(e, [(0, {'k': 0}), (b+.1, {}), (b+.35, {'k': 1.3}, 'back'), (D, {})]); c.snd(b+.1, 'd'); c.key(c.one('Courier'), [(0, {'rf': 20, 'ro': 10, 'es': 0}), (.35, {'rf': 150, 'ro': -16}, 'back'), (a, {}), (a+.2, {'hu': 14, 'es': 1}), (b, {'hr': 5}), (b+.3, {'hr': -5}), (D, {})]); c.snd(.1, 'c'); g = c.one('Gorilla'); c.key(g, [(0, {'ht': 0, 'ex': 0}), (b, {}), (b+.4, {'ht': -26, 'ex': -.9, 'eo': 1.35}), (D, {})])
@mv('gor_hand')
def _(c): D = c.D; w = c.at('세'); cloth(c); t = .15; c.key(c.one('Gorilla'), [(0, {'rf': 20, 'ro': 10, 'ms': 0}), (t, {}), (t+.25, {'rf': 10, 'ro': 166, 'sq': 1.06}, 'back'), (t+.5, {'sq': 1}), (D, {'ro': 156})]); c.snd(t, 'w'); c.pop(c.T['b2'], max(w, t+.35), 'P', .3, dz=.5); c.key(c.one('Courier'), [(0, {'ht': 10, 'es': 1, 'ex': 0}), (t+.15, {}), (t+.35, {'ht': 42, 'es': 0, 'ex': .7}, 'back'), (D, {})]); c.pan = [(0, dict(f=.1)), (D, dict(f=.3, r=.15))]
@mv('jj_arrive')
def _(c):
    D = c.D; w = c.at('도착')-.15; o = c.T['bowl']; c.off(o, [(0, {'dx': -3.4}), (w-.5, {}), (w, {'dx': .1, 'db': 7}, 'out'), (w+.15, {'dx': 0, 'db': 0}), (D, {})]); c.snd(w-.45, 'w'); c.hit(w, 't', .05); c.snd(w+.1, 'd'); steam(c, o, w); p = c.one('BabyPrinter'); c.key(p, [(0, {'eo': .8, 'ey': 0, 'ex': -.5, 'mo': 0, 'br': 0, 'ms': -.2}), (w-.4, {'ex': -.9}), (w, {'ex': 0, 'ey': -.8}), (w+.15, {'eo': 1.6, 'mo': .4, 'br': -20, 'z': .3, 'sq': 1.1}, 'out'), (w+.35, {'z': .1, 'sq': .92}), (w+.5, {'sq': 1}), (D, {'roll': 3})]); rays(c, 0, .75, .9, w+.1, '#FFE27A', 14, 2.6, .6, 30)
def steam(c, o, t0=0):
    q = [x for x in o.children if x.type == 'CURVE' and x.data.bevel_depth > .0179 and len(x.data.splines[0].points) == 4]
    for i, x in enumerate(q): L = x.location.copy(); c.fs.append(lambda t, x=x, L=L, i=i: (setattr(x, 'location', L+Vector((.03*math.sin(t*5+i), 0, .05*math.sin(t*4+i*2)))), setattr(x, 'scale', (1+.3*math.sin(t*6+i), 1, .85+.2*math.sin(t*3+i)))))
@mv('jj_burst')
def _(c):
    D = c.D; ts = [c.at('짬뽕', i) for i in range(3)]; L = c.T['pp']; r = random.Random(8); p = c.one('BabyPrinter'); k = [(0, {'paper': 0, 'lo': 30, 'ro': 30, 'mo': 0, 'es': 0})]
    for j, t in enumerate(ts): k += [(t, {'sq': .86, 'z': .45}), (t+.16, {'paper': 1, 'sq': 1.14, 'z': .75, 'lo': 150, 'ro': 150, 'mo': .9, 'es': 1}, 'out'), (t+.32, {'z': .45, 'sq': .95})]; c.hits.append((t, .12)); c.snd(t, 'B' if j == 2 else 'P'); c.snd(t+.05, 'w'); boom_(c, (0, -.4, .7), t, ('#CF2127', '#FFFFFF', '#FFD24A'), 22, 4.2, .08, 1.2, 6, j)
    c.key(p, k+[(D, {'sq': 1, 'roll': 4})])
    for i, o in enumerate(L): t = ts[min(2, i//10)]+.03+.02*(i % 10); d = o.location; c.off(o, [(0, {'k': 0, 'dx': -d.x, 'dy': -.45-d.y, 'dz': .7-d.z}), (t, {}), (t+.3, {'k': 1, 'dx': 0, 'dy': 0, 'dz': .3+.5*r.random(), 'db': r.uniform(-60, 60)}, 'out'), (t+1.8, {'dz': -.9, 'da': r.uniform(-90, 90), 'dx': r.uniform(-.3, .3), 'db': r.uniform(-120, 120)}, 'io'), (t+3, {})])
    rays(c, 0, 1.9, 1.1, ts[0], '#FFD24A', 16, 5, .7, 50); [c.key(q, [(0, {'eo': 1, 'br': 0}), (ts[0], {}), (ts[0]+.2, {'eo': 1.5, 'br': -22, 'sq': 1.06}, 'back'), (D, {'roll': 4 if q.p['x'] < 0 else -4})]) for q in c.P if type(q).__name__ == 'Copier']; c.pan = [(0, dict(f=.3)), (ts[0], dict(f=.3)), (ts[2]+.2, dict(f=-.15, u=.15), 'io'), (D, dict(f=.1, w=3))]
@mv('cop_jj1')
def _(c):
    D = c.D; w, z = c.at('짬뽕'), c.at('독창적'); P = [p for p in c.P if type(p).__name__ == 'Copier']; x = P[0].p['x']; c.key(P[0], [(0, {'paper': 0}), (w-.25, {'ex': .8}), (w-.1, {'sq': .9}), (w+.15, {'paper': 1, 'sq': 1.08, 'z': .12}, 'out'), (w+.35, {'z': 0, 'sq': 1}), (z-.1, {}), (z+.1, {'lid': 16, 'sq': 1.07, 'eo': .5, 'ms': 1.1}, 'out'), (z+.35, {'lid': 0, 'sq': 1}), (D, {'roll': -4})]); c.snd(w, 'P'); card(c, '독창적', x, 2.05, z, RED, size=.27, wd=1.0, h=.4, y=0, k='d'); spark(c, (x, -.1, 1.9), z, 18); c.key(c.one('BabyPrinter'), [(0, {'ex': 0}), (w, {'ex': -.8, 'ey': .8}), (z+.3, {}), (z+.5, {'eo': .5, 'br': 12}), (D, {'ex': .2, 'ey': 0})])
@mv('baby_end')
def _(c): D = c.D; w = [o for o in c.tops if o.type == 'EMPTY' and abs(o.location.x-.95) < .01 and abs(o.location.y+.8) < .01]; steam(c, w[0]); c.key(c.one('BabyPrinter'), [(0, {'eo': .8, 'ex': -.9, 'ey': .5, 'ms': -.2}), (.5, {}), (.7, {'ex': .9}), (1.15, {}), (1.3, {'ex': 0, 'ey': 0, 'eo': .5}), (1.7, {'ms': .7}), (D, {'roll': 4, 'ms': .9})]); [c.key(p, [(0, {'paper': 0}), (.15, {}), (.4, {'paper': 1, 'sq': 1.05}, 'out'), (.55, {'sq': 1}), (D, {'roll': 3*(-1)**j})]) for j, p in enumerate(q for q in c.P if type(q).__name__ == 'Copier')]; c.snd(.2, 'P'); c.snd(1.3, 'c'); c.pan = [(0, dict(f=-.3)), (1.2, dict(f=-.1)), (D, dict(f=.6))]
