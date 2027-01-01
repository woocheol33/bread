"""Render every picture used by the deck. Usage: python render_assets.py <name>...  (needs bpy, numpy, scipy, Pillow)"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector
from PIL import Image
from scipy import ndimage as ndi
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,'..','assets'); os.makedirs(OUT,exist_ok=True)

def reset(w,h,samples=48,world=(0,0,0),ws=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=True
    s.cycles.max_bounces=5; s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True
    b=wd.node_tree.nodes['Background']; b.inputs[0].default_value=(*world,1); b.inputs[1].default_value=ws
    return s
def cam(loc,target,lens=50,ortho=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.clip_end=5000
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    bpy.context.scene.camera=o; return o
def area(loc,target,size,power,col):
    l=bpy.data.lights.new('a','AREA'); l.shape='DISK'; l.size=size; l.energy=power; l.color=col
    o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def sun(direction,power,col,angle=.02):
    l=bpy.data.lights.new('s','SUN'); l.energy=power; l.color=col; l.angle=angle
    o=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(o); o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
def mat(name,col,metal=0,rough=.4,coat=0,noise=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat
    if noise:
        t=n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=noise; t.inputs['Detail'].default_value=8
        bp=n.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.05
        n.links.new(t.outputs[0],bp.inputs['Height']); n.links.new(bp.outputs[0],b.inputs['Normal'])
    return m
def mesh(v,f,m,smooth=True):
    me=bpy.data.meshes.new('m'); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new('m',me); bpy.context.collection.objects.link(o)
    me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def box(c,d,m,bev=.03):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=d; bpy.ops.object.transform_apply(scale=True)
    b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; o.data.materials.append(m); return o
def render(n): bpy.context.scene.render.filepath=os.path.join(OUT,n); bpy.ops.render.render(write_still=True)
def trim(n,pad=6):
    p=os.path.join(OUT,n); i=Image.open(p); b=i.getchannel('A').point(lambda v:255 if v>6 else 0).getbbox()
    i.crop((max(0,b[0]-pad),max(0,b[1]-pad),min(i.width,b[2]+pad),min(i.height,b[3]+pad))).save(p)
GOLD=(1.0,.58,.16); RED=(.55,.012,.01)

def vnoise(x,y,seed):
    r=np.random.RandomState(seed).rand(256,256); xi=np.floor(x).astype(int); yi=np.floor(y).astype(int); a=x-xi; b=y-yi
    a=a*a*a*(a*(a*6-15)+10); b=b*b*b*(b*(b*6-15)+10); g=lambda i,j:r[(xi+i)%256,(yi+j)%256]
    return (g(0,0)*(1-a)+g(1,0)*a)*(1-b)+(g(0,1)*(1-a)+g(1,1)*a)*b
def ridged(x,y,seed,octv=9):
    h=0;amp=.5;w=1;f=1
    for o in range(octv):
        n=(1-np.abs(2*vnoise(x*f+o*17,y*f+o*9,seed+o)-1))**2; h=h+n*amp*w; w=np.clip(n*1.6,0,1); f*=2.03; amp*=.5
    return h

def terrain(name,mode):
    night=mode=='night'
    s=reset(1920,1080,40,(.03,.05,.14) if night else (.42,.22,.20),.5 if night else .55)
    N=900; X,Y=np.meshgrid(np.linspace(-90,90,N),np.linspace(4,170,N),indexing='ij')
    h=ridged(X/34+3.3,Y/34+1.7,5)*26
    # open a valley down the middle so that the subject has clear sky
    v=1-np.exp(-(X/(16+Y*.16))**2); h=h*(.28+.9*v)*np.clip(Y/50,.22,1.15)-5
    V=np.stack([X,Y,h],-1).reshape(-1,3); i=np.arange(N*N).reshape(N,N)
    F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    m=mat('rock',(.05,.045,.06) if night else (.10,.045,.045),0,.85,0,3.0); n=m.node_tree
    em=n.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(*((.018,.03,.085) if night else (1.0,.30,.14)),1); em.inputs[1].default_value=1.0 if night else .85
    cd=n.nodes.new('ShaderNodeCameraData'); mr=n.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=18; mr.inputs[2].default_value=190
    mr.inputs[3].default_value=0; mr.inputs[4].default_value=.93; pw=n.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=.75
    mx=n.nodes.new('ShaderNodeMixShader'); out=n.nodes['Material Output']
    n.links.new(cd.outputs['View Distance'],mr.inputs[0]); n.links.new(mr.outputs[0],pw.inputs[0]); n.links.new(pw.outputs[0],mx.inputs[0])
    n.links.new(n.nodes['Principled BSDF'].outputs[0],mx.inputs[1]); n.links.new(em.outputs[0],mx.inputs[2]); n.links.new(mx.outputs[0],out.inputs[0])
    mesh(V.tolist(),F.tolist(),m)
    if night: sun((.7,.35,-.45),1.6,(.45,.6,1))
    else: sun((-.55,-.75,-.30),5,(1,.50,.22)); sun((.8,.3,-.5),.5,(.5,.45,.9))
    cam((0,-6,7.5),(0,60,10.5),28); render(name)

def puff(name,src,w=1500):
    a=np.array(Image.open(os.path.join(H,'silhouettes',src)).convert('RGBA'))[...,3]; im=Image.fromarray(a)
    k=620/max(im.size); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
    a=np.pad(np.array(im)/255.,12); M=a>.5
    # inflate: solve laplacian(u) = -1 inside the outline, height ~ sqrt(u)
    u=np.zeros(a.shape)
    for sc in (8,4,2,1):
        m=ndi.zoom(M.astype(float),1/sc,order=1)>.5; u=ndi.zoom(u,(m.shape[0]/u.shape[0],m.shape[1]/u.shape[1]),order=1)*m
        for _ in range(1200): u=(np.roll(u,1,0)+np.roll(u,-1,0)+np.roll(u,1,1)+np.roll(u,-1,1)+sc*sc)/4*m
    d=np.sqrt(np.maximum(u,0)); d=ndi.gaussian_filter(d,1.2)*M; d=d/d.max()*.62
    hh,ww=a.shape; S=10/max(hh,ww)
    idx=-np.ones(a.shape,int); ys,xs=np.nonzero(M); idx[ys,xs]=np.arange(len(ys))
    V=np.stack([(xs-ww/2)*S,-d[ys,xs]*1.7,(hh/2-ys)*S],-1)
    q=M[:-1,:-1]&M[1:,:-1]&M[1:,1:]&M[:-1,1:]; y,x=np.nonzero(q)
    F=np.stack([idx[y,x],idx[y+1,x],idx[y+1,x+1],idx[y,x+1]],-1)
    W=w; s=reset(W,int(W*hh/ww),64,(.10,.02,.02),.6)
    o=mesh(V.tolist(),F.tolist(),mat('lacquer',(.62,.014,.010),.35,.27,.6))
    if name=='goat.png':   # gild the horns
        o.data.materials.append(mat('horn',GOLD,1,.24)); fx=(xs-xs.min())/np.ptp(xs); fy=(ys-ys.min())/np.ptp(ys)
        gap=np.maximum.accumulate((np.cumsum(M,0)>0)&~M,0)[ys,xs]  # below the hole of the horn = neck
        horn=(fx>.64)&(fx<.895)&(fy<.165)&~gap; o.data.polygons.foreach_set('material_index',horn[F[:,0]].astype(int).tolist())
    sm=o.modifiers.new('s','SMOOTH'); sm.iterations=6
    area((-5,-7,8),(0,0,0),5,900,(1,.72,.45)); area((8,-3,3),(0,0,0),3,700,(1,.50,.16)); area((-9,-2,-2),(0,0,0),3,350,(1,.25,.15)); area((0,-14,9),(0,0,0),14,500,(1,.6,.5))
    c=cam((0,-30,0),(0,0,0),50,ww*S if ww>hh else hh*S); render(name)

def digit(ch):
    s=reset(700,800,64,(.25,.12,.05),.5); c=bpy.data.curves.new('t','FONT'); c.body=ch; c.font=bpy.data.fonts.load(os.path.join(H,'Montserrat-ExtraBold.ttf'))
    c.size=3; c.extrude=.28; c.bevel_depth=.06; c.bevel_resolution=5; c.align_x='CENTER'; c.align_y='CENTER'
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); c.materials.append(mat('gold',GOLD,1,.2))
    area((-4,-5,5),(0,0,0),3,420,(1,.9,.7)); area((5,-3,-1),(0,0,0),2,200,(1,.35,.12)); area((0,-7,-5),(0,0,0),5,120,(1,.7,.4)); area((0,-3,6),(0,0,0),2,200,(1,.95,.85)); area((0,-13,4.5),(0,0,0),7,520,(1,.66,.28)); area((-6,-12,-3),(0,0,0),6,260,(1,.5,.2))
    cam((0,-12,-1.1),(0,0,0),100); render(f'd{ch}.png'); trim(f'd{ch}.png')

def gate(part):
    s=reset(1920,1080,64,(.20,.09,.06),.6); red=mat('r',RED,0,.38,.5,2); dk=mat('dk',(.18,.006,.006),0,.45,.3,2); gold=mat('g',GOLD,1,.25); grn=mat('gr',(.008,.10,.085),0,.45,.3)
    area((-5,-9,9),(0,0,2),5,1100,(1,.75,.5)); area((7,-8,2),(0,0,0),4,400,(1,.45,.2)); area((0,-10,-3),(0,0,0),6,140,(1,.6,.4))
    # the view is 16 x 9 units, the doorway x -4..4, z -4.5..2.6
    if part=='frame':
        for x in (-1,1):
            box((x*6.1,.5,-1),(3.8,.3,7.6),dk)
            for i in range(3):
                for j in range(4): box((x*(4.95+i*1.15),.28,-3.6+j*1.75),(.95,.16,1.5),red,.05)
            bpy.ops.mesh.primitive_cylinder_add(radius=.48,depth=7.6,location=(x*4.35,0,-1),vertices=64); o=bpy.context.object; o.data.materials.append(red); bpy.ops.object.shade_smooth()
            bpy.ops.mesh.primitive_cylinder_add(radius=.52,depth=.35,location=(x*4.35,0,2.3),vertices=64); bpy.context.object.data.materials.append(gold)
        box((0,0,3.0),(17,1.0,.8),red,.06); box((0,-.1,3.5),(17,1.1,.14),gold,.02); box((0,0,4.1),(17,1.3,1.0),grn,.05)
        for i in range(17): box((-8+i,-.72,4.1),(.34,.3,.6),red,.05); box((-8+i,-.9,4.1),(.2,.06,.4),gold,.03)
        for i in range(-6,7):
            if abs(i)>1:
                bpy.ops.mesh.primitive_torus_add(location=(i*1.2,-.52,3.0),major_radius=.2,minor_radius=.035,rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(gold)
        box((0,-1.1,3.35),(3.5,.25,1.5),gold,.08); box((0,-1.25,3.35),(3.2,.1,1.22),mat('b',(.012,.006,.006),0,.3,1),.03)
    else:
        box((-2,.3,-1),(3.98,.25,7.4),red,.05)
        for z in (-4.0,-1,2.1): box((-2,.14,z),(3.9,.1,.34),dk,.03)
        for z in (-3.1,-2.1,.1,1.1):
            for i in range(5):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=.17,location=(-3.5+i*.75,.17,z),segments=32,ring_count=16); bpy.context.object.data.materials.append(gold); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_cylinder_add(radius=.36,depth=.1,location=(-.55,.05,-1),rotation=(math.pi/2,0,0),vertices=64); bpy.context.object.data.materials.append(gold)
        bpy.ops.mesh.primitive_torus_add(location=(-.55,-.06,-1.22),major_radius=.3,minor_radius=.05,rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(gold); bpy.ops.object.shade_smooth()
    cam((0,-30,0),(0,0,0),50,16); n='gate_frame.png' if part=='frame' else 'door_l.png'; render(n)
    if part!='frame':
        i=Image.open(os.path.join(OUT,n)).crop((480,228,960,1080)); i.save(os.path.join(OUT,n)); i.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(OUT,'door_r.png'))

def rock(k):
    s=reset(1100,900,48,(.35,.16,.14),.6); N=260; U,Vv=np.meshgrid(np.linspace(0,2*math.pi,N,endpoint=False),np.linspace(0,1,N),indexing='ij')
    # a tall crag: flat top, tapering and breaking up towards the bottom
    R=np.where(Vv<.12,Vv/.12,1-.55*((Vv-.12)/.88)**1.3); cx,cy=np.cos(U),np.sin(U); Z=np.where(Vv<.12,0,-(Vv-.12)/.88*6.2)
    n=ridged(cx*1.5+k*7+10+Z*.1,cy*1.5+Z*.55+30,11+k,7); r=2.75*R*(.72+.62*n); z=Z+np.where(Vv<.12,.12*n,.35*n)
    V=np.stack([r*cx*1.15,r*cy*.8,z],-1).reshape(-1,3); i=np.arange(N*N).reshape(N,N); j=np.roll(i,-1,0)
    F=np.stack([i[:,:-1],i[:,1:],j[:,1:],j[:,:-1]],-1).reshape(-1,4)
    mesh(V.tolist(),F.tolist(),mat('rk',(.16,.055,.045),0,.8,0,4)); area((6,3,6),(0,0,-1),3,2600,(1,.5,.2)); area((-6,-7,4),(0,0,-2),5,600,(.9,.5,.5))
    cam((0,-22,3.2),(0,0,-2.6),62); n=f'rock{k}.png'; render(n); trim(n)

def flat():
    w,h=1920,1080; y=np.linspace(0,1,h)[:,None]; rs=np.random.RandomState(4)
    def grad(st): return np.stack([np.interp(y[:,0],[a for a,_ in st],[c[i] for _,c in st]) for i in range(3)],-1)[:,None,:]*np.ones((1,w,1))
    X,Y=np.meshgrid(np.arange(w),np.arange(h))
    fb=sum(vnoise(X/320*2**o,Y/70*2**o,40+o)*.5**o for o in range(6))/2
    n=grad([(0,(5,7,22)),(.45,(16,20,54)),(.75,(66,28,58)),(1,(110,36,44))])
    st=np.zeros((h,w)); ys=rs.randint(0,700,900); xs=rs.randint(0,w,900); st[ys,xs]=rs.rand(900)**3*255*(1-ys/760); st=ndi.gaussian_filter(st,.8)*5
    n=n+st[...,None]+np.clip(fb-.5,0,1)[...,None]*np.array([50,18,40]); Image.fromarray(np.clip(n,0,255).astype('uint8')).save(f'{OUT}/sky_night.png')
    d=grad([(0,(44,32,86)),(.25,(138,50,92)),(.48,(232,94,66)),(.66,(255,172,92)),(1,(255,214,150))])
    c=np.clip((fb-.47)*3.2,0,1)[...,None]*np.clip(1.2-y*1.5,0,1)[...,None]; d=d*(1-c*.55)+np.array([255,150,110])*c*.55
    Image.fromarray(np.clip(d+rs.randn(h,w,1)*1.5,0,255).astype('uint8')).save(f'{OUT}/sky_dawn.png')
    q=800; r=np.hypot(*np.meshgrid(np.arange(q)-q/2+.5,np.arange(q)-q/2+.5))/(q/2); core=1/(1+np.exp((r-.30)*90)); gl=np.clip(1-r,0,1)**2.6
    A=np.clip(core+gl*.9,0,1); rgb=np.array([255,246,214])*core[...,None]+np.array([255,176,84])*(1-core[...,None]); Image.fromarray(np.dstack([rgb,A*255]).astype('uint8')).save(f'{OUT}/sun.png')
    for i,(a,b) in enumerate([((255,236,170),(255,120,30)),((255,210,120),(255,60,24)),((255,250,225),(255,170,60))]):
        q=72; r=np.hypot(*np.meshgrid(np.arange(q)-q/2+.5,np.arange(q)-q/2+.5))/(q/2); c=np.clip(1-r/.34,0,1)**.6; g=np.clip(1-r,0,1)**2.2
        Image.fromarray(np.dstack([np.array(a)*c[...,None]+np.array(b)*(1-c[...,None]),np.clip(c+g*.75,0,1)*255]).astype('uint8')).save(f'{OUT}/ember{i}.png')
J={'flat':flat,'night':lambda:terrain('ridge_night.png','night'),'dawn':lambda:terrain('ridge_dawn.png','dawn'),'horse':lambda:puff('horse.png','horse.png'),'goat':lambda:puff('goat.png','goat.png'),
 'digits':lambda:[digit(c) for c in '0267'],'frame':lambda:gate('frame'),'door':lambda:gate('door'),'rocks':lambda:[rock(k) for k in range(4)]}
for a in sys.argv[1:] or J: J[a]()
