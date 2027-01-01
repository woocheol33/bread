"""공용 무대: 세트·소품·카메라와 컷 렌더러. 편마다 epN_shots.py 에서 from stage import * 로 쓴다.
@shot 함수 하나 = 대사 한 줄. p = 0/1 두 자세(말할 때 입·손이 바뀜). S.append(None) = 2D 모션그래픽 컷."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
S = []
def shot(f): S.append(f); return f
def M(p, rest='grin'): return 'open' if p else rest
CUR = [1]; AZ = (0, -17, 13, 0, 20, -11, 7, -22); HI = (0, .5, -.7, .9, 0, -.5, 1.3, .2)
def W(x=0, d=6.4, z=.98, h=1.5, lens=38):
    """와이드. 컷 번호마다 각도·높이를 바꿔 같은 구도가 이어지지 않게 한다."""
    a = R(AZ[CUR[0] % 8]); camera((x+d*math.sin(a), -d*math.cos(a), h+HI[CUR[0]*3 % 8]), (x, 0, z), lens)
def C(x=0, d=3.5, z=1.42, h=1.5, lens=40): a = R(AZ[CUR[0] % 8]*1.2); camera((x+d*math.sin(a), -d*math.cos(a), h-.4*(CUR[0] % 2)), (x, 0, z), lens)          # 클로즈업
def sofa(x=0, y=.5, c='#3E6FB0', s=1):
    e = empty(None, (x, y, 0)); e.scale = (s,)*3
    box((1.9, .9, .42), c, e, (0, 0, .25), bev=.1); box((1.9, .3, .9), c, e, (0, .42, .6), bev=.1)
    for k in (-1, 1): box((.25, .95, .62), c, e, (k*.95, 0, .34), bev=.1)
def lying(p, z=.68, y=.1, x=.75, mouth=None, blanket='#F2C230', **k):
    g = ganshin(mouth=mouth or M(p, 'flat'), **k); g.lie((x, y, z), 90)
    if blanket: box((1.0, .82, .36), blanket, None, (x-.45, y, z+.1), bev=.15)
    return g
def scroll(x, y, w, h, z0=.2, title=None, rows=(), ts=.2, rs=.11, c='#CF2127'):
    box((w, .04, h), '#FFF8E6', None, (x, y, z0+h/2), bev=0)
    for z in (z0, z0+h): cyl(.07, w+.25, '#B5322C', None, (x, y, z), (0, 90, 0))
    if title: text(title, ts, c, None, (x, y-.04, z0+h-.28))
    for i, r in enumerate(rows): text(r, rs, '#222222', None, (x, y-.04, z0+h-.58-i*rs*1.5))
def phone(x, t, q, qs=.19, y=.5, tilt=0, c='#1E5BD6', z=0, s=1):
    e = empty(None, (x, y, z), (0, tilt, 0)); e.scale = (s,)*3
    box((1.55, .14, 2.6), '#15171B', e, (0, 0, 1.33), bev=.12); box((1.38, .05, 2.36), c, e, (0, -.07, 1.33), bev=.05, emit=.5)
    if t: text(t, .42, '#FFFFFF', e, (0, -.12, 2.05), emit=.7)
    if q: box((1.26, .05, 1.1), '#FFFFFF', e, (0, -.1, 1.1), bev=.06); text(q, qs, '#222222', e, (0, -.15, 1.1))
    return e
def post(x, s, c='#F2C230', fg='#222222', z=1.5, size=.28, w=1.5, h=.6, tilt=0, y=.3):
    e = empty(None, (x, y, 0), (0, tilt, 0)); cyl(.05, z, '#8A5A34', e, (0, .05, z/2)); sign(s, size, w, h, c, fg, e, (0, 0, z)); return e
def confetti(n=40, seed=1, p=0):
    r = random.Random(seed)
    for i in range(n): box((.1, .02, .07), r.choice(['#F2C230', '#CF2127', '#1E5BD6', '#58B86B', '#FFFFFF']), None, (r.uniform(-3, 3), r.uniform(-.8, 1.5), (r.uniform(.2, 3)-.18*p)), (r.randint(0, 180), r.randint(0, 180), r.randint(0, 180)), bev=0)
def dark(floor='#23283D', wall='#1A1E30'):
    box((20, 10, .1), floor, None, (0, 0, -.05), bev=0); box((20, .1, 9), wall, None, (0, 3, 4), bev=0)
def spot(x=0, e=420, c=(1, .95, .85), y=-1.2, z=4.6):
    l = bpy.data.lights.new("s", 'SPOT'); l.energy = e; l.spot_size = R(38); l.spot_blend = .35; l.color = c; o = link(bpy.data.objects.new("s", l), None, (x, y, z))
    o.rotation_euler = (Vector((x, 0, .7))-o.location).to_track_quat('-Z', 'Y').to_euler()
def night(): light(170, .32, amb=(.45, .55, 1))
def day(): light()
def brush(par, loc=(0, -.02, -.42), rot=(90, 0, 0), s=1):
    e = empty(par, loc, rot); e.scale = (s,)*3; box((.07, .07, .9), '#4FA3E0', e, (0, 0, .2)); box((.1, .13, .26), '#FFFFFF', e, (0, -.07, .55), bev=.02); return e
def cat(x, y, z=0, turn=0, sleep=False):
    e = empty(None, (x, y, z), (0, 0, turn)); c = '#F2A03D'
    box((.34, .6, .3), c, e, (0, 0, .2), bev=.12); box((.38, .32, .32), c, e, (0, -.36, .38), bev=.1)
    for k in (-1, 1):
        cyl(.09, .15, c, e, (k*.12, -.34, .58), r2=.01, seg=4); box((.06, .03, .02 if sleep else .08), '#17181C', e, (k*.09, -.53, .42), bev=.008)
    box((.05, .03, .03), '#E0708C', e, (0, -.535, .34), bev=.01); box((.08, .08, .45), c, e, (.1, .33, .35), (-30, 20, 0), bev=.03)
def screen(x, z, w, h, c='#31415E', y=1.4):
    box((w+.14, .1, h+.14), '#15171B', None, (x, y, z), bev=.05); box((w, .05, h), c, None, (x, y-.06, z), bev=.02, emit=.4)
def tree(x, y, s=1): cyl(.08*s, .9*s, '#8A5A34', None, (x, y, .45*s)); ball(.5*s, '#58B86B', None, (x, y, 1.2*s))
def park():
    box((20, 12, .1), '#7CCB6B', None, (0, 0, -.05), bev=0); box((20, .1, 9), '#9ADBFF', None, (0, 4, 4), bev=0, emit=.25)
    for x, y, s in ((-3.4, 2.5, 1.2), (-2.2, 3, 1), (2.6, 2.8, 1.3), (3.8, 2.2, 1)): tree(x, y, s)
    ball(.45, '#FFE27A', None, (2.3, 3.6, 3.2), emit=1.5)
def court(): 
    box((20, 10, .1), '#8A5A34', None, (0, 0, -.05), bev=0); box((20, .1, 7), '#5A3A26', None, (0, 2.6, 3), bev=0)
    for x in range(-4, 5): box((.12, .1, 5), '#744C31', None, (x*1.1, 2.5, 2.5), bev=.02)
def pitch():
    for i in range(10): box((1.6, 12, .1), '#3FA45A' if i % 2 else '#4DB96A', None, (-7.2+1.6*i, 1, -.05), bev=0)
    box((20, .1, 1.6), '#22304F', None, (0, 4.4, 1.6), bev=0); box((20, .1, 6), '#7CC7F2', None, (0, 4.8, 4), bev=0, emit=.3)
    r = random.Random(3)
    for i in range(44): box((.3, .2, .34), r.choice(['#CF2127', '#1E5BD6', '#F2C230', '#FFFFFF']), None, (-6+.56*(i % 22), 4.25, 2.55+.36*(i//22)), bev=.08)
def goal(x=0, y=1.2):
    for k in (-1, 1): cyl(.06, 2, '#FFFFFF', None, (x+k*1.7, y, 1))
    cyl(.06, 3.4, '#FFFFFF', None, (x, y, 2), (0, 90, 0))
    for i in range(9): cyl(.008, 3.4, '#E9EDF2', None, (x, y+.5, .22*i+.1), (0, 90, 0), seg=6)
    for i in range(15): cyl(.008, 2, '#E9EDF2', None, (x-1.68+.24*i, y+.5, 1), seg=6)
def gym():
    room('#DDE3EA', '#5A626E', '#CF2127', 20)
    for x in (-2.6, 2.6):
        box((.8, 1.5, .18), '#23262C', None, (x, 1, .1)); box((.85, .12, .4), '#23262C', None, (x, 1.6, 1.35))
        for s in (-1, 1): box((.07, .07, 1.15), '#8B95A8', None, (x+s*.36, 1.6, .7))
def card(par=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    e = empty(par, loc, rot); e.scale = (s,)*3; box((.62, .03, .4), '#F2C230', e, bev=.02, rough=.15); text("회원증", .14, '#222222', e, (0, -.025, .06)); text("간신", .1, '#CF2127', e, (0, -.025, -.1)); return e
def buff(loc, turn, m): return ganshin(loc, turn, m, wide=1.45)
def table(y=-.35, c='#8A5A34'):
    box((2.6, .9, .1), c, None, (0, y, .78))
    for x in (-1.1, 1.1): box((.12, .7, .75), '#6B4327', None, (x, y, .37))

def main(L):
    assert len(S) == len(L), (len(S), len(L))
    o = dict(a.split('=') for a in sys.argv[2:]); ids = range(1, len(S)+1)
    if 'only' in o: ids = [n for t in o['only'].split(',') for n in (range(int(t.split('-')[0]), int(t.split('-')[1])+1) if '-' in t else [int(t)])]
    ps = (1,) if o.get('one') else (0, 1)
    for n in ids:
        if S[n-1] is None: continue
        CUR[0] = n
        for p in ps:
            f = os.path.abspath(f"{sys.argv[1]}/{n:03d}_{p}.png")
            if os.path.exists(f): continue
            reset(); setup(int(o.get('w', 1280)), int(o.get('h', 720)), int(o.get('spp', 12)))
            try: S[n-1](p)
            except Exception as e: print('ERR', n, repr(e), flush=True); continue
            bpy.context.scene.render.filepath = f; bpy.ops.render.render(write_still=True)

