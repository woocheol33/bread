"""Photographic renders for the tumbler film (Blender Cycles).  render3d.py <job>...   coordinates: 100 px = 1 unit on a 360 x 760 canvas"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..','assets3d'); FILM=os.path.join(HERE,'..','..','2027_red_goat_film','src'); TMP=os.environ.get('TMPDIR','/tmp')
lin=lambda h:tuple((lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in (0,2,4))
C=bpy.context
def reset(w,h,samples=56,world=(1,1,1),ws=.35,film=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.max_bounces=6; s.render.threads_mode='FIXED'; s.render.threads=int(os.environ.get('NT','2'))
    s.render.resolution_x,s.render.resolution_y=w,h; s.render.film_transparent=film; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True; b=wd.node_tree.nodes['Background']; b.inputs[0].default_value=(*world,1); b.inputs[1].default_value=ws; return s
def look(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def cam(loc,t,ortho=None,lens=50,f=None,focus=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=loc; look(o,t); c.lens=lens; c.clip_end=2000
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=focus
    bpy.context.scene.camera=o
def light(loc,t,sx,sy,p,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=p; l.color=col; o=bpy.data.objects.new('l',l); bpy.context.collection.objects.link(o); o.location=loc; look(o,t); return o
def mat(col,metal=0,rough=.4,coat=0,bump=0,scale=300,aniso=0,img=None,sss=0,emit=None):
    m=bpy.data.materials.new('m'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*(lin(col) if isinstance(col,str) else col),1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.12
    if aniso: b.inputs['Anisotropic'].default_value=aniso
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.1,.06,.03)
    if emit: b.inputs['Emission Color'].default_value=(*lin(emit),1); b.inputs['Emission Strength'].default_value=1
    if bump:
        t=n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=3; co=n.nodes.new('ShaderNodeTexCoord'); n.links.new(co.outputs['Object'],t.inputs['Vector']); bp=n.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.01; n.links.new(t.outputs[0],bp.inputs['Height']); n.links.new(bp.outputs[0],b.inputs['Normal'])
    if img: t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); n.links.new(t.outputs['Color'],b.inputs['Base Color'])
    return m
def obj(v,f,m,uv=None,sm=True):
    me=bpy.data.meshes.new('m'); me.from_pydata([tuple(x) for x in v],[],[tuple(x) for x in f]); 
    if uv is not None: l=me.uv_layers.new(); l.data.foreach_set('uv',np.array(uv,'f').ravel())
    me.update(); o=bpy.data.objects.new('o',me); bpy.context.collection.objects.link(o); me.materials.append(m)
    if sm: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def rnd(P,r=.05,n=5):
    'round the corners of a profile'
    P=[np.array(p,float) for p in P]; out=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        u,v=a-b,c-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); k=min(r,lu*.45,lv*.45); p,q=b+u/lu*k,b+v/lv*k
        for t in np.linspace(0,1,n): out.append((1-t)**2*p+2*t*(1-t)*b+t*t*q)
    return out+[P[-1]]
def lathe(prof,m,r=.05,seg=160,ribs=0,depth=0):
    'prof: (radius px, y px) from the canvas'
    P=rnd([(a/100,(380-b)/100) for a,b in prof],r); dense=[P[0]]
    for a,b in zip(P,P[1:]):
        k=max(1,int(np.linalg.norm(b-a)/.25)); dense+= [a+(b-a)*(i+1)/k for i in range(k)]
    P=dense; n=len(P); v=[];f=[];uv=[]
    for i in range(seg):
        a=2*math.pi*i/seg; k=1-depth*(.5+.5*math.cos(a*ribs)) if ribs else 1
        for p in P: q=p[0]*(k if .6<p[0] else 1); v.append((math.sin(a)*q,-math.cos(a)*q,p[1]))
    for i in range(seg):
        j=(i+1)%seg
        for k in range(n-1): f.append((i*n+k,i*n+k+1,j*n+k+1,j*n+k)); u0,u1=(i/seg+.5),((i+1)/seg+.5); z=lambda q:(P[q][1]+3.8)/7.6; uv+=[(u0,z(k)),(u0,z(k+1)),(u1,z(k+1)),(u1,z(k))]
    return obj(v,f,m,uv)
def tube(pts,r,m,flat=1):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=8; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for b,p in zip(s.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); c.materials.append(m); o.scale=(1,flat,1); return o
def box(c,d,m,bev=.03,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=d; bpy.ops.object.transform_apply(scale=True); b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; o.data.materials.append(m)
    if rot: o.rotation_euler=rot
    bpy.ops.object.shade_smooth_by_angle() if hasattr(bpy.ops.object,'shade_smooth_by_angle') else None; return o
def save(n): bpy.context.scene.render.filepath=os.path.join(OUT,n+'.png'); bpy.ops.render.render(write_still=True)
COL={'terra':'C8381C','navy':'1D3768','forest':'1C5542','mustard':'E3A01E','cream':'EFE3CB'}
def art(col):
    'printed artwork wrapped round the body'
    p=os.path.join(TMP,f'wrap_{col}.png'); W,H=3570,4800; i=Image.new('RGB',(W,H),'#'+COL[col]); d=ImageDraw.Draw(i); ink='#FFF3DC' if col!='cream' else '#B5371D'; ac='#F4B63A' if col not in('mustard','cream') else '#C8381C'
    cx=W/2; X=lambda a:cx+a/ (2*math.pi*.9*100)*W; Y=lambda y:(y/760)*H          # a: px along the surface, y: canvas px
    def line(P,w): P=[(X(a),Y(y)) for a,y in P]; d.line(P,fill=ink,width=w,joint='curve'); [d.ellipse([x-w/2,y-w/2,x+w/2,y+w/2],fill=ink) for x,y in P]
    line([(-64,520),(-34,462),(-22,478),(8,412),(38,470),(50,455),(78,520)],26); line([(-8,446),(2,456),(9,445),(18,457),(26,447)],18); d.ellipse([X(48)-62,Y(392)-62,X(48)+62,Y(392)+62],fill=ac)
    f=ImageFont.truetype(os.path.join(FILM,'BlackHanSans-Regular.ttf'),215); d.text((X(6),Y(556)),'온기',font=f,fill=ink,anchor='mm'); i.save(p); return p
def studio(k=1.0):
    light((-5.5,-5,2.5),(0,0,0),1.5,8,330*k,(1,.97,.93)); light((6,-2.5,1),(0,0,0),1.1,8,300*k,(1,.95,.9)); light((0,-4,8),(0,0,1),5,3,260*k); light((1.5,-12,0),(0,0,0),6,8,120*k); light((-6,4,0),(0,0,0),1,7,200*k); light((6,5,2),(0,0,0),1,7,160*k)
steel=lambda:mat((.74,.76,.78),1,.2,0,.05,40,.7)
def P_lid(c='navy',metal=True):
    m=mat({'navy':'1B2A4E','cocoa':'5A3423'}[c],0,.42,.15,.12); lathe([(0,84),(78,84),(84,92),(94,140),(90,146),(0,146)],m,.07,240,60,.022); lathe([(0,82),(60,82),(62,84.5),(0,84.5)],steel(),.01)
    g=mat('20242C' if c=='navy' else '3A2117',0,.5,0,.1); tube([(-.66,0,2.93),(-.70,0,3.3),(-.42,0,3.56),(0,0,3.62),(.42,0,3.56),(.70,0,3.3),(.66,0,2.93)],.085,g,1.9); [lathe_pin(x) for x in (-.66,.66)]
def lathe_pin(x): bpy.ops.mesh.primitive_cylinder_add(radius=.12,depth=.44,location=(x,0,2.98),rotation=(math.pi/2,0,0),vertices=48); o=bpy.context.object; o.data.materials.append(steel()); b=o.modifiers.new('b','BEVEL'); b.width=.02; b.segments=3
def P_ring(c='F0A81E'): lathe([(80,147),(92,147),(95,153),(92,160),(80,160)],mat(c,0,.38,.1,0,300,0,None,.15),.03)
def P_inner(): lathe([(0,640),(50,640),(60,628),(60,175),(64,172),(64,132),(60,128),(55,132),(55,600),(0,604)],mat((.80,.82,.84),1,.17,0,.04,30,.75),.05); [lathe([(63,y),(66,y+3),(63,y+6)],steel(),.01) for y in (142,152,162)]
def P_copper(): lathe([(0,636),(58,636),(68,622),(79,182),(76,178),(73,184),(63,600),(0,604)],mat((.93,.42,.22),1,.2,0,.06,26,.5),.05)
def P_shell(col='terra',open_=True):
    m=mat(COL[col],0,.40,.18,.22,260,0,art(col)); lathe([(70,648),(75,648),(78,640),(96,182),(95,176)],m,.05); lathe([(95.5,177),(95,169),(88,168),(86,174),(86,240)] if open_ else [(95.5,177),(95.5,164),(92,161),(80,160)],steel(),.02)
    if open_: lathe([(86,200),(72,630),(0,634)],mat((.55,.57,.6),1,.35),.03)
def P_base(c='20242C'): lathe([(0,650),(76,650),(79,655),(78,680),(72,686),(0,686)],mat(c,0,.6,0,.25,120),.05)
def product(w=792,h=1672,ortho=7.6,el=7.5): e=math.radians(el); cam((0,-30*math.cos(e),30*math.sin(e)),(0,0,0),ortho)
PARTS={'lid':P_lid,'ring':P_ring,'inner':P_inner,'copper':P_copper,'shell':P_shell,'base':P_base}
def part(n): reset(792,1672); studio(); PARTS[n](); product(); save('p_'+n)
def whole(col):
    reset(792,1672,64); studio(); P_base('3A2117' if col=='cream' else '20242C'); P_shell(col,False); P_ring('C8381C' if col=='mustard' else 'F0A81E'); P_lid('cocoa' if col=='cream' else 'navy'); product(); save('t_'+col)
    if col=='terra': Image.open(os.path.join(OUT,'t_terra.png')).transpose(Image.ROTATE_180).save(os.path.join(OUT,'t_terra_flip.png'))
def beans():
    for v in range(3):
        reset(200,200,48); n=90; U,T=np.meshgrid(np.linspace(0,2*math.pi,n,endpoint=False),np.linspace(0,math.pi,n),indexing='ij'); x=np.sin(T)*np.cos(U); y=np.cos(T); z=np.sin(T)*np.sin(U); s=.10*np.sin(y*3.1); gr=np.exp(-((x-s)/.085)**2)*np.clip(z,0,1)*np.clip((1-np.abs(y))*6,0,1); z2=np.where(z>0,z*.62,z*.75)-gr*.30; X=np.stack([x*.70,y*.98,z2*.72],-1).reshape(-1,3); i=np.arange(n*n).reshape(n,n); j=np.roll(i,-1,0); F=np.stack([i[:,:-1],i[:,1:],j[:,1:],j[:,:-1]],-1).reshape(-1,4)
        o=obj(X,F,mat([(.20,.075,.028),(.27,.105,.04),(.15,.052,.02)][v],0,.3,.35,.35,9)); o.rotation_euler=[(.35,.3,.6),(-.3,-.35,-.7),(.5,-.2,1.5)][v]; light((-3,-2,5),(0,0,0),2,2,260,(1,.9,.78)); light((4,2,3),(0,0,0),1,3,160,(1,.75,.5)); light((0,-5,1),(0,0,0),3,2,70); cam((0,0,10),(0,0,0),2.15); save(f'bean{v}')
def letters():
    for k,ch in enumerate('온기'):
        reset(1000,1040,56,(1,.95,.9),.4); c=bpy.data.curves.new('t','FONT'); c.body=ch; c.font=bpy.data.fonts.load(os.path.join(FILM,'BlackHanSans-Regular.ttf')); c.size=4; c.extrude=.42; c.bevel_depth=.07; c.bevel_resolution=6; c.align_x='CENTER'; c.align_y='CENTER'; o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); c.materials.append(mat('F7E9CF',0,.28,.5,0))
        light((-5,-7,6),(0,0,0),4,4,800,(1,.93,.84)); light((6,-3,-2),(0,0,0),2,6,420,(1,.6,.36)); light((0,-9,0),(0,0,0),7,5,160); cam((1.9,-14,1.7),(0,0,0),4.7); save(f'name{k}')
def backdrop(col,spot,pw,gloss=.35,y=8):
    'seamless paper sweep'
    P=[(-9,-3.06)]+[(y-3+3*math.sin(a),-.06-3*math.cos(a)) for a in np.linspace(0,math.pi/2,24)]+[(y,14)]; v=[(x,p[0],p[1]) for p in P for x in (-30,30)]; f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(P)-1)]; obj(v,f,mat(col,0,gloss,0,.08,60)); light((spot,-4,9),(spot*.6,4,-1.5),3,3,pw,(1,.93,.84)); light((-9,-6,6),(0,2,-2),5,5,pw*.45); cam((0,-17,1.1),(0,0,.25),None,42)
def plate(a): n,col,spot,pw,g=a; reset(1920,1080,40,(1,.96,.92),.22,False); backdrop(col,spot,pw,g); save('bg_'+n)
def snow(night):
    s=reset(1920,1080,56,(1,1,1),1,False); nt=s.world.node_tree; bg=nt.nodes['Background']; g=nt.nodes.new('ShaderNodeTexGradient'); co=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); r=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(co.outputs['Generated'],sep.inputs[0]); nt.links.new(sep.outputs['Z'],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs[0]); e=r.color_ramp.elements
    st=[(.0,'16234A'),(.05,'2A3A70'),(.35,'0B1230')] if night else [(.0,'FFC68F'),(.07,'F8D9BE'),(.35,'8FB7DC')]; e[0].position=st[0][0]; e[0].color=(*lin(st[0][1]),1); e[1].position=st[2][0]; e[1].color=(*lin(st[2][1]),1); q=e.new(st[1][0]); q.color=(*lin(st[1][1]),1); bg.inputs[1].default_value=.9 if night else .8
    rs=np.random.RandomState(3); N=420; X,Y=np.meshgrid(np.linspace(-34,34,N),np.linspace(-15,60,N),indexing='ij'); import scipy.ndimage as ndi; nz=lambda a:ndi.gaussian_filter(rs.randn(N,N),a,mode='wrap')*a; Z=-3.15+nz(40)*1.0+nz(14)*.16+nz(2)*.014+np.clip(Y-8,0,99)*.035; i=np.arange(N*N).reshape(N,N); obj(np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4),mat((.86,.90,.96),0,.55,0,.5,30,0,None,.2))
    gm,sm,tm=mat((.018,.05,.035),0,.8),mat((.86,.9,.97),0,.6,0,.3,8),mat((.07,.035,.02),0,.9); pos=[(rs.uniform(-26,26),rs.uniform(9,44)) for _ in range(46)]+[(-7.6,5.5),(8.6,7),(-11,8),(12.5,10)]
    vg,fg,vs,fs=[],[],[],[]
    for x,y in pos:
        h=rs.uniform(3.6,6.5); z0=float(np.interp(y,Y[0],Z[int((x+34)/68*N)%N]))
        for k in range(7):                                    # drooping tiers: ragged skirt + snow on top
            t=k/7; zt=z0+.35+h*(.12+.88*(k+1.25)/8.2); R=h*.27*(1-t)+.10; n=22; ph=rs.rand()*6; b=len(vg); vg.append((x,y,zt)); b2=len(vs); vs.append((x,y,zt+.03))
            for q in range(n): a=ph+q*2*math.pi/n; rr=R*(1.0 if q%2 else .68)*rs.uniform(.86,1.12); dz=h*.17*(1.1 if q%2 else .8); vg.append((x+rr*math.cos(a),y+rr*math.sin(a),zt-dz)); vs.append((x+rr*.80*math.cos(a),y+rr*.80*math.sin(a),zt-dz*.70+.05))
            for q in range(n): fg.append((b,b+1+q,b+1+(q+1)%n)); fs.append((b2,b2+1+q,b2+1+(q+1)%n))
    obj(vg,fg,gm,sm=False); obj(vs,fs,sm)
    l=bpy.data.lights.new('s','SUN'); l.energy=.5 if night else 3.2; l.color=(.55,.68,1) if night else (1,.72,.45); l.angle=.03; o=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(o); o.rotation_euler=Vector((-.75,.55,-.30) if not night else (.5,.4,-.6)).to_track_quat('-Z','Y').to_euler()
    if night: light((3.4,-3,2),(3.0,0,-2.5),1,1,120,(1,.62,.3))
    cam((0,-17,.9),(0,0,.3),None,42,.16,17); save('bg_night' if night else 'bg_day')
def props():
    reset(700,700,48); wf=mat('F6EFE0',0,.5); lathe([(0,372),(128,372),(128,380),(0,380)],wf,.01); lathe([(126,362),(140,362),(146,372),(146,388),(126,388)],mat('1B2A4E',0,.3,.4),.04); dk=mat('1C2340',0,.5)
    for k in range(12): a=k*math.pi/6; L=.20 if k%3==0 else .1; box((math.sin(a)*(1.14-L/2),math.cos(a)*(1.14-L/2),.10),(.045 if k%3==0 else .025,L,.02),dk,.004,(0,0,-a))
    light((-3,2,5),(0,0,0),3,3,170); light((4,-3,4),(0,0,0),2,2,70); cam((0,0,10),(0,0,0),3.4); save('clock')
    for n,L,w,c in (('hand_h',.66,.085,'1C2340'),('hand_m',.98,.055,'C8381C')): reset(700,700,32); box((0,L/2-.1,.16),(w,L+.2,.03),mat(c,0,.35,.3),.012); lathe([(0,360),(7,360),(7,366),(0,366)],mat(c,0,.35),.005); light((-3,2,5),(0,0,0),3,3,170); cam((0,0,10),(0,0,0),3.4); save(n)
    reset(1800,200,40); m=mat((.45,.22,.09),0,.45,.1); nt=m.node_tree; w=nt.nodes.new('ShaderNodeTexNoise'); mp=nt.nodes.new('ShaderNodeMapping'); co=nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Scale'].default_value=(.5,6,9); w.inputs['Scale'].default_value=2.2; w.inputs['Detail'].default_value=9; r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.65; r.color_ramp.elements[0].color=(.24,.10,.035,1); r.color_ramp.elements[1].color=(.60,.33,.14,1); nt.links.new(co.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],w.inputs['Vector']); nt.links.new(w.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    box((0,0,0),(8.6,1.6,.24),m,.05); light((-4,-5,5),(0,0,0),4,3,420,(1,.95,.88)); light((5,-4,3),(0,0,0),2,2,160); cam((0,-12,1.6),(0,0,0),9.0); save('plank')
    reset(460,420,40); mm=mat('1B2A4E',0,.35,.3,.1); o=obj([(-1.0,-.7,-.95),(1.0,-.7,-.95),(0,-.7,.95),(-1.0,.7,-.95),(1.0,.7,-.95),(0,.7,.95)],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)],mm,sm=False); b=o.modifiers.new('b','BEVEL'); b.width=.07; b.segments=5; light((-4,-5,4),(0,0,0),3,3,330); light((4,-3,2),(0,0,0),1,3,160,(1,.8,.6)); cam((0,-12,1.2),(0,0,0),2.3); save('fulcrum')
    reset(900,450,64,(1,1,1),.5); pts=[];rad=[]; rs=np.random.RandomState(2)                                                    # a feather, barb by barb
    for side in (-1,1):
        for t in np.linspace(.13,1,620):
            x=-2.6+5.2*t; y=.38*math.sin(t*2.6)-.25; q=(math.sin(min(1,(t-.09)*1.25)*math.pi)**.55)*.78*(1 if side>0 else .72)+.03
            if rs.rand()<.02: continue
            j=rs.randn()*.015; P=[(x+q*(.95*s-.10*s*s)+j*s,y+side*q*(s*.86+.14*s*s),.10*s*(1-s)+rs.randn()*.008+(.12*s*s)) for s in np.linspace(0,1,8)]; pts+=P; rad+=list(np.linspace(.011,.003,8))
    n0=len(pts)//8; stem=[(-2.95+5.55*t,.38*math.sin((t*1.066-.066)*2.6)-.25,.03) for t in np.linspace(0,1,40)]; h=bpy.data.hair_curves.new('h'); h.add_curves([8]*n0); h.position_data.foreach_set('vector',np.array(pts,'f').ravel()); ra=h.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.array(rad,'f')); h.materials.append(mat('FBFAF6',0,.6)); o=bpy.data.objects.new('h',h); bpy.context.collection.objects.link(o); tube(stem[::6]+[stem[-1]],.022,mat('E9DFC8',0,.35)); light((-3,3,5),(0,0,0),3,3,260,(1,.97,.92)); light((4,-4,3),(0,0,0),2,2,100,(.8,.88,1)); cam((0,-3,10),(0,0,0),6.2); save('feather')
def laptop():
    reset(1300,760,56); al=mat((.62,.63,.66),1,.32,0,.05,300); dk=mat('15171C',0,.5); box((0,0,0),(6,4,.14),al,.06); box((0,.35,.075),(5.3,2.0,.02),mat('2A2D34',0,.6),.01); box((0,-1.3,.075),(1.9,1.0,.012),mat((.52,.53,.56),1,.4),.02)
    for r in range(5):
        for k in range(14): box((-2.46+k*.378,1.16-r*.39,.10),(.33,.33,.04),dk,.03)
    a=math.radians(18); up=lambda d:(0,2.0+d*math.sin(a),.07+d*math.cos(a)); box(up(1.95),(6,.11,3.9),al,.05,(-a,0,0)); i=Image.new('RGB',(1200,760)); d=ImageDraw.Draw(i)
    for y in range(760): t=y/760; d.line([(0,y),(1200,y)],fill=(int(30+210*t),int(60+90*t),int(110-10*t)))
    d.ellipse([700,330,900,530],fill=(255,214,140)); d.polygon([(0,760),(0,560),(230,400),(420,560),(640,350),(860,590),(1010,480),(1200,620),(1200,760)],fill=(28,40,70)); p=os.path.join(TMP,'scr.png'); i.save(p); m=mat('000000',0,.15,.3); t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p); m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Emission Color']); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.9
    q=lambda x,d:(x,2.0+d*math.sin(a)-.062,.07+d*math.cos(a)); o=obj([q(-2.8,.2),q(2.8,.2),q(2.8,3.72),q(-2.8,3.72)],[(0,1,2,3)],m,[(0,0),(1,0),(1,1),(0,1)]); light((-6,-4,8),(0,0,0),4,4,800); light((6,-5,5),(0,0,0),3,3,300); cam((0,-16,7.5),(0,.9,1.35),7.4); save('laptop')

# ---- flights: the product really turns in 3D and passes close to the lens, with camera motion blur.
# key = (frame, x px, y px, size, pitch, roll, yaw)   position/size exactly as on the slide
FL={'A':(22,[(0,960,500,.25,-40,60,-500),(6,985,560,2.9,62,-28,-250),(10,930,500,1.9,24,10,-90),(15,960,492,1.10,-5,-3,0),(18,960,502,1.19,2,1,6),(21,960,500,1.16,0,0,0)]),
 'B':(20,[(0,960,500,.98,0,0,0),(3,900,520,.94,0,-10,-20),(8,1130,420,2.5,40,48,150),(13,1400,400,1.5,-10,20,300),(17,1330,506,.97,0,-3,356),(19,1330,500,.98,0,0,360)]),
 'C':(22,[(0,1330,500,.98,0,0,0),(3,1370,480,.98,0,8,0),(9,980,600,3.3,58,-80,-60),(14,600,330,1.5,20,-150,-20),(18,540,402,.83,0,-184,0),(21,540,395,.84,0,-180,0)]),
 'D':(20,[(0,540,395,.84,0,-180,0),(3,520,360,.84,0,-172,0),(9,760,360,2.1,-50,-290,120),(14,960,330,1.0,10,-345,250),(17,950,620,.60,0,-362,350),(19,950,611,.60,0,-360,360)]),
 'E':(30,[(0,950,611,.60,0,0,0),(3,950,360,.72,-20,16,40),(10,1010,300,2.5,-75,100,170),(16,1020,330,3.0,-40,215,260),(22,965,230,1.2,-10,322,330),(27,950,535,.60,0,362,360),(29,950,527,.60,0,360,360)]),
 'F':(20,[(0,950,527,.60,0,0,0),(3,930,560,.60,0,-10,0),(9,1120,470,2.7,45,70,160),(14,1000,420,1.1,5,20,300),(17,960,728,.65,0,-3,358),(19,960,719,.66,0,0,360)]),
 'G':(18,[(0,960,719,.66,0,0,0),(5,960,560,.90,-10,0,110),(10,960,540,.95,-6,0,250),(15,960,722,.66,0,0,356),(17,960,719,.66,0,0,360)])}
def flight(a):
    from scipy.interpolate import PchipInterpolator as PI
    nm,part,of=a; n,keys=FL[nm]; s=reset(1920,1080,22); studio(); before=set(bpy.data.objects); P_base(); P_shell('terra',False); P_ring(); P_lid(); E=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(E)
    for o in bpy.data.objects:
        if o not in before and o is not E and o.parent is None: o.parent=E
    k=np.array(keys,float); f=PI(k[:,0],k[:,1:]); e=math.radians(7.5); cp=Vector((0,-30*math.cos(e),30*math.sin(e))); fw=Vector((0,math.cos(e),-math.sin(e))); up=Vector((0,math.sin(e),math.cos(e)))
    # lights travel with the product so that it stays lit when it comes close to the lens
    L=bpy.data.objects.new('L',None); bpy.context.collection.objects.link(L)
    for o in before:
        if o.type=='LIGHT': o.parent=L
    E.rotation_mode='XYZ'
    for i in np.arange(-1,n+.01,.5):
        x,y,z,rx,ry,rz=f(min(max(i,0),n-1)); d=30/z; p=cp+fw*d+Vector((1,0,0))*((x-960)/100*d/30)+up*((540-y)/100*d/30); E.location=p; E.rotation_euler=[math.radians(q) for q in (rx,ry,rz)]; L.location=p
        for o,q in ((E,'location'),(E,'rotation_euler'),(L,'location')): o.keyframe_insert(q,frame=i+10)
    cam(cp,cp+fw,None,36*30/19.2); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.55
    os.makedirs(os.path.join(OUT,'fl'),exist_ok=True)
    for i in range(part,n,of):
        s.cycles.samples=64 if i==n-1 else 22; s.render.use_motion_blur=i not in(0,n-1); s.frame_set(i+10); save(f'fl/{nm}{i:02d}')
J={**{f'fl_{n}{k}':(flight,(n,k,2)) for n in FL for k in (0,1)},**{'p_'+n:(part,n) for n in PARTS},**{'t_'+n:(whole,n) for n in COL},'beans':(beans,),'letters':(letters,),'props':(props,),'laptop':(laptop,),'day':(snow,False),'night':(snow,True),
 'bg1':(plate,('forest','0E3B30',0,1500,.3)),'bg2':(plate,('cream','E9DCC3',0,1300,.5)),'bg3':(plate,('aqua','17706D',-3,1500,.3)),'bg4':(plate,('must','D9951A',2,1300,.45)),'bg5':(plate,('coral','D5573D',0,1400,.3))}
if __name__=='__main__':
    for a in sys.argv[1:]: J[a][0](*J[a][1:]); print('OK',a,flush=True)
