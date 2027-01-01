"""AI간신 채널용 블록 캐릭터 키트: 간신 · 후드티 청년 · AI님(로봇) + 소품 도우미.
좌표: 바닥 z=0, 캐릭터 정면 = -Y. 각도는 도(degree)."""
import bpy, math, os
from mathutils import Vector
R = math.radians
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../honey_adele/fonts/BlackHanSans-Regular.ttf")
_M = {}

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _M.clear()

def mat(c, rough=.45, emit=0):
    k = (c, rough, emit)
    if k not in _M:
        m = bpy.data.materials.new("m"); m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        rgb = [(int(c[i:i+2], 16)/255)**2.2 for i in (1, 3, 5)] + [1]
        b.inputs['Base Color'].default_value = rgb
        b.inputs['Roughness'].default_value = rough
        if emit:
            b.inputs['Emission Color'].default_value = rgb
            b.inputs['Emission Strength'].default_value = emit
        _M[k] = m
    return _M[k]

def link(o, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.location = loc; o.rotation_euler = [R(a) for a in rot]
    return o

def empty(parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    return link(bpy.data.objects.new("e", None), parent, loc, rot)

def box(size, c, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bev=.03, **k):
    x, y, z = [s/2 for s in size]
    v = [(a*x, b*y, d*z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new("b"); me.from_pydata(v, [], f); me.materials.append(mat(c, **k))
    o = link(bpy.data.objects.new("b", me), parent, loc, rot)
    if bev:
        m = o.modifiers.new("v", 'BEVEL'); m.width = min(bev, min(size)*.45); m.segments = 4
        for p in me.polygons: p.use_smooth = True
    return o

def cyl(r, h, c, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=40, r2=None, **k):
    r2 = r if r2 is None else r2
    a = [2*math.pi*i/seg for i in range(seg)]
    v = [(r*math.cos(t), r*math.sin(t), -h/2) for t in a] + [(r2*math.cos(t), r2*math.sin(t), h/2) for t in a]
    f = [(i, (i+1) % seg, seg+(i+1) % seg, seg+i) for i in range(seg)] + [tuple(range(seg))[::-1], tuple(range(seg, 2*seg))]
    me = bpy.data.meshes.new("c"); me.from_pydata(v, [], f); me.materials.append(mat(c, **k))
    return link(bpy.data.objects.new("c", me), parent, loc, rot)

def ball(r, c, parent=None, loc=(0, 0, 0), **k):
    me = bpy.data.meshes.new("s"); import bmesh
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=r); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat(c, **k))
    return link(bpy.data.objects.new("s", me), parent, loc)

def text(s, size, c, parent=None, loc=(0, 0, 0), rot=(90, 0, 0), align='CENTER', ext=.008, **k):
    cu = bpy.data.curves.new("t", 'FONT'); cu.body = s; cu.size = size; cu.extrude = min(ext, size*.012) if size < .5 else ext
    cu.align_x = align; cu.align_y = 'CENTER'; cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.materials.append(mat(c, **k))
    return link(bpy.data.objects.new("t", cu), parent, loc, rot)

def sign(s, size, w, h, bg, fg, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = empty(parent, loc, rot)
    box((w, .06, h), bg, e); text(s, size, fg, e, (0, -.04, 0))
    return e

SKIN = '#EDBE93'

class Man:
    """블록 사람. arm('l'|'r', fwd, out, bend): fwd 앞으로 드는 각도, out 옆으로, bend 팔꿈치."""
    def __init__(s, loc=(0, 0, 0), turn=0, top='#F2C230', legs='#22252B', robe=False, hair=True, shades=True, mouth='flat', wide=1, skin=SKIN):
        s.root = empty(None, loc, (0, 0, turn)); s.body = empty(s.root, (0, 0, .62))
        for x in (-.15, .15):
            box((.24, .28, .6), legs, s.root, (x, 0, .32)); box((.26, .38, .12), '#15171B', s.root, (x, -.05, .06))
        box((.66*wide, .38, .74), top, s.body, (0, 0, .34), bev=.05)
        s.arms = {}
        for k, x in (('l', -1), ('r', 1)):
            sh = empty(s.body, (x*.43*wide, 0, .62)); box((.2*wide, .24, .4), top, sh, (0, 0, -.16), bev=.05)
            el = empty(sh, (0, 0, -.34)); box((.19*wide, .23, .3), top, el, (0, 0, -.12), bev=.05); box((.17, .19, .17), skin, el, (0, 0, -.33), bev=.05)
            s.arms[k] = (sh, el, x)
        s.head = empty(s.body, (0, 0, .73)); h = s.head; box((.2, .2, .2), skin, s.body, (0, 0, .7), bev=.03)
        box((.52, .46, .5), skin, h, (0, 0, .27), bev=.05)
        if hair:
            box((.57, .5, .18), '#17181C', h, (0, .01, .5), bev=.05); box((.57, .2, .34), '#17181C', h, (0, .17, .38), bev=.05)
        if shades:
            box((.56, .1, .14), '#0B0C0F', h, (0, -.22, .32), rough=.12)
        else:
            for x in (-.12, .12): box((.06, .03, .09), '#17181C', h, (x, -.235, .3), bev=.01)
        s.face(mouth)
        for x in (-1, 1): s.brow = box((.15, .03, .035), '#17181C', h, (x*.13, -.24, .435), (0, x*-14 if mouth in ('sad', 'open') else x*8, 0), bev=.01)
        if robe:
            box((.7, .48, .62), top, s.root, (0, 0, .4), bev=.05); box((.72, .44, .09), '#E3B23C', s.body, (0, 0, .04))
            box((.3, .03, .3), '#1D3A78', s.body, (0, -.2, .3)); box((.13, .03, .13), '#F2C230', s.body, (0, -.22, .3), (0, 45, 0), bev=.01)
            for x in (-1, 1):
                box((.1, .04, .32), '#FFFFFF', s.body, (x*.08, -.195-.006*(x > 0), .62), (0, x*28, 0), bev=.01)
                box((.14, .03, .03), '#17181C', h, (x*.09, -.245, .2), (0, x*16, 0), bev=.01)
            box((.06, .04, .12), '#17181C', h, (0, -.235, .03), bev=.01)
            box((.64, .56, .17), '#15161A', h, (0, 0, .57), bev=.04, rough=.6); box((.46, .4, .3), '#15161A', h, (0, .06, .76), bev=.04, rough=.6)
            for x in (-1, 1): box((.4, .05, .15), '#15161A', h, (x*.5, .1, .62), (0, x*-6, 0), bev=.02, rough=.6)
    def face(s, m):
        h = s.head
        if m == 'grin': box((.24, .03, .09), '#7A2A22', h, (0, -.235, .12), bev=.02); box((.2, .03, .035), '#FFFFFF', h, (0, -.245, .14), bev=.01)
        elif m == 'open': box((.13, .03, .14), '#7A2A22', h, (0, -.235, .11), bev=.05)
        elif m == 'sad':
            for x in (-1, 1): box((.1, .03, .03), '#17181C', h, (x*.04, -.235, .11), (0, x*24, 0), bev=.01)
        else: box((.14, .03, .03), '#17181C', h, (0, -.235, .12), bev=.01)
    def arm(s, k, fwd=0, out=6, bend=8):
        sh, el, x = s.arms[k]
        sh.rotation_euler = (R(-fwd), R(-x*out), 0); el.rotation_euler = (R(-bend), 0, 0); return s
    def clasp(s, gap=0):
        """박수/손 모으기. gap 0 = 맞닿음, 30 = 벌림."""
        for k in 'lr':
            sh, el, x = s.arms[k]; sh.rotation_euler = (R(-42), R(x*(12-gap*.5)), 0); el.rotation_euler = (R(-62), 0, R(-x*(58-gap*1.3)))
        return s
    def lie(s, loc, turn=90):
        """등을 대고 눕힘. turn 90 = 머리가 화면 왼쪽."""
        s.root.rotation_euler = (R(-90), 0, R(turn)); s.root.location = loc; return s
    def beard(s, n, c='#3A3430'):
        for i in range(n): box((.3-.03*i, .05, .12), c, s.head, (0, -.25, .03-.11*i), bev=.03)
        return s
    def bow(s, a): s.body.rotation_euler.x = R(a); return s
    def nod(s, up=0, turn=0, roll=0): s.head.rotation_euler = (R(-up), R(roll), R(turn)); return s

def ganshin(loc=(0, 0, 0), turn=0, mouth='grin', top='#CF2127', **k):
    return Man(loc, turn, top=top, robe=True, hair=False, mouth=mouth, **k)

class Bot:
    def __init__(s, loc=(0, 0, 0), turn=0, eyes='happy', scale=1):
        s.root = empty(None, loc, (0, 0, turn)); s.root.scale = (scale,)*3; W = '#E9EDF2'
        box((.6, .46, .62), W, s.root, (0, 0, .42), bev=.14); box((.3, .03, .16), '#8FD3F5', s.root, (0, -.23, .46), bev=.02)
        for x in (-1, 1):
            box((.2, .28, .14), '#B9C2CE', s.root, (x*.15, -.02, .07), bev=.05)
        s.arms = {}
        for k, x in (('l', -1), ('r', 1)):
            a = empty(s.root, (x*.36, 0, .62)); box((.14, .18, .38), W, a, (0, 0, -.15), bev=.06); s.arms[k] = (a, x)
        s.head = empty(s.root, (0, 0, .76)); box((.84, .58, .6), W, s.head, (0, 0, .32), bev=.15); box((.68, .05, .42), '#10151E', s.head, (0, -.28, .32), bev=.07, rough=.15)
        cyl(.02, .2, '#B9C2CE', s.head, (0, 0, .7)); ball(.07, '#F28A2E', s.head, (0, 0, .82))
        for x in (-1, 1):
            r = {'happy': 0, 'sad': x*22, 'angry': -x*22}.get(eyes, 0)
            box((.11, .03, .05 if eyes == 'flat' else .15), '#8FE3FF', s.head, (x*.16, -.31, .36), (0, r, 0), bev=.02, emit=2.5)
        box((.14, .03, .03), '#8FE3FF', s.head, (0, -.31, .2), bev=.01, emit=2.5)
    def arm(s, k, fwd=0, out=8):
        a, x = s.arms[k]; a.rotation_euler = (R(-fwd), R(-x*out), 0); return s

def room(wall='#F1E8D6', floor='#D9A566', strip='#2F7D5B', w=12):
    box((w, 8, .1), floor, None, (0, 0, -.05), bev=0); box((w, .1, 5), wall, None, (0, 2.6, 2.5), bev=0)
    if strip: box((w, .12, .9), strip, None, (0, 2.55, .45), bev=0)

def burst(c1, c2, n=28, y=3, z=1.2):
    box((16, 10, .1), c1, None, (0, 0, -.05), bev=0)
    for i in range(n):
        a, b = 2*math.pi*i/n, 2*math.pi*(i+1)/n
        me = bpy.data.meshes.new("r"); me.from_pydata([(0, 0, 0), (12*math.cos(a), 0, 12*math.sin(a)), (12*math.cos(b), 0, 12*math.sin(b))], [], [(0, 1, 2)])
        me.materials.append(mat(c1 if i % 2 else c2, emit=.35)); link(bpy.data.objects.new("r", me), None, (0, y, z))

def camera(loc, look, lens=40):
    sc = bpy.context.scene; cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); link(cam, None, loc)
    cam.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; sc.camera = cam; return cam

def light(key=420, fill=.55, col=(1, .96, .9), amb=(.75, .82, 1)):
    sc = bpy.context.scene
    l = bpy.data.lights.new("k", 'AREA'); l.energy = key; l.size = 3.5; l.color = col
    o = link(bpy.data.objects.new("k", l), None, (-3.2, -4.2, 5.2)); o.rotation_euler = (Vector((0, 0, .8))-o.location).to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (*amb, 1); b.inputs[1].default_value = fill

def setup(w=1280, h=720, samples=32):
    try: bpy.ops.preferences.addon_enable(module='cycles')
    except Exception: pass
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('GT', '2'))
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'
