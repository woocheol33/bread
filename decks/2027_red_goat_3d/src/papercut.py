"""Layered paper sculptures of the horse and the goat, rendered with Blender Cycles.   papercut.py <job>...
Silhouettes are cut into parts; every part is a stack of ever smaller sheets, so light models the body.  100 px = 1 unit"""
import os, sys, math, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import measure
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','product_tumbler_film','src'))
import bpy, render3d as R; from render3d import mat, light, cam, lin, Vector
R.OUT=OUT=os.path.join(HERE,'..','assets')
RED=['5E0A12','8E0F16','B81A17','D92B1B','EE4A22','FA7436']; GOLD=['7A4306','B9720C','E29A16','F6C03A','FFDF7C']
def sil(n,w):
    a=Image.open(f'{HERE}/silhouettes/{n}.png').convert('RGBA').getchannel('A'); a=a.crop(a.getbbox()); a=a.resize((w,round(w*a.height/a.width)),Image.LANCZOS); m=np.pad(np.array(a)/255.,40); return ndi.gaussian_filter(m,w/260)          # smooth, clean scissor cuts
def poly(shape,ps,u):
    i=Image.new('L',(shape[1]*2,shape[0]*2)); d=ImageDraw.Draw(i)
    for p in ps:
        if len(p)==3 and not hasattr(p[0],'__len__'): x,y,r=p; d.ellipse([((x-r)*u+40)*2,((y-r)*u+40)*2,((x+r)*u+40)*2,((y+r)*u+40)*2],fill=255)
        else: d.polygon([((x*u+40)*2,(y*u+40)*2) for x,y in p],fill=255)
    return np.array(i.resize((shape[1],shape[0]),Image.LANCZOS))/255.
def sheet(m,level,z,col,u,pv,t=.035,mats={}):
    'one sheet of paper: the contour of m at level, lying at height z towards the camera'
    cs=[c for c in measure.find_contours(m,level) if len(c)>24]
    if not cs: return None
    c=bpy.data.curves.new('p','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=t/2; c.bevel_depth=.009; c.bevel_resolution=1
    for q in cs:
        k=max(1,int(len(q)/260)); q=ndi.gaussian_filter1d(q,1.6,axis=0,mode='wrap')[::k]; s=c.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=True; co=np.ones((len(q),4)); co[:,0]=((q[:,1]-40)/u-pv[0])/100; co[:,1]=-((q[:,0]-40)/u-pv[1])/100; co[:,2]=0; s.points.foreach_set('co',co.ravel())
    o=bpy.data.objects.new('p',c); bpy.context.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=(0,-z,0)
    if col not in mats: mats[col]=mat(col,0,.72,0,.35,60,0,None,.06)
    c.materials.append(mats[col]); return o
def stack(m,cols,u,pv,z0=0,step=.085,inset=None,mats={},dirx=-.18,diry=-.35):
    'contour terraces; upper sheets creep towards the light'
    d=ndi.distance_transform_edt(m>.5)/u; d=ndi.gaussian_filter(d,5*u); mx=d.max(); E=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(E); inset=inset or [0,.10,.24,.42,.62,.80]
    for i,c in enumerate(cols):
        o=sheet(m,.5,z0,c,u,pv,mats=mats) if i==0 else sheet(np.pad(d,0),inset[i]*mx,z0+i*step,c,u,pv,mats=mats)
        if o: o.parent=E; k=inset[i]*mx/100; o.location.x+=dirx*-k*.5*(i>0); o.location.z+=-diry*k*.5*(i>0)
    return E
def strip(P,w,col,z,pv,mats,t=.03):
    'a curled paper ribbon: tapered outline around the curve P (px)'
    P=np.array(P,float); n=40; t_=np.linspace(0,1,n); k=np.linspace(0,1,len(P)); from_=lambda a:np.interp(t_,k,a); Q=np.stack([from_(P[:,0]),from_(P[:,1])],-1); Q=ndi.gaussian_filter1d(Q,3.2,axis=0,mode='nearest'); T=np.gradient(Q,axis=0); N=np.stack([-T[:,1],T[:,0]],-1)/np.linalg.norm(T,axis=1)[:,None]; W=w*np.sin(np.pi*np.clip(t_*.92+.08,0,1))**.7*.5; O=np.vstack([Q+N*W[:,None],(Q-N*W[:,None])[::-1]])
    c=bpy.data.curves.new('s','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=t/2; c.bevel_depth=.008; s=c.splines.new('POLY'); s.points.add(len(O)-1); s.use_cyclic_u=True
    for p,(x,y) in zip(s.points,O): p.co=((x-pv[0])/100,-(y-pv[1])/100,0,1)
    o=bpy.data.objects.new('s',c); bpy.context.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=(0,-z,0)
    if col not in mats: mats[col]=mat(col,0,.6,0,.35,60,0,None,.06)
    c.materials.append(mats[col]); return o
def dot(x,y,r,col,z,pv,mats):
    a=np.linspace(0,2*math.pi,24); c=bpy.data.curves.new('d','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.012; c.bevel_depth=.006; s=c.splines.new('POLY'); s.points.add(23); s.use_cyclic_u=True
    for p,t in zip(s.points,a): p.co=((x+r*math.cos(t)-pv[0])/100,-(y+r*math.sin(t)*.9-pv[1])/100,0,1)
    o=bpy.data.objects.new('d',c); bpy.context.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=(0,-z,0)
    if col not in mats: mats[col]=mat(col,0,.35,.4)
    c.materials.append(mats[col]); return o
W0=1100; U=W0/1500                         # silhouette pixels per unit "1/1500 of the width"
def rig(kind):
    """returns root empty and dict of joints {name:(empty)}; root origin = body centre; model coordinates are the 1500-wide silhouette units"""
    mats={}; m=sil(kind,W0); sh=m.shape; root=bpy.data.objects.new('root',None); bpy.context.collection.objects.link(root); J={}
    if kind=='horse':
        C=(760,560); legs={'hb':((345,640),[[(300,600),(470,620),(480,800),(355,960),(365,1300),(150,1300),(185,900),(262,800)],(350,660,120)],(215,905),.0),'hf':((560,670),[[(455,720),(690,690),(760,1210),(600,1210),(455,900)],(560,690,105)],(500,865),-.55),
          'fb':((1060,650),[[(975,720),(1135,720),(1125,1300),(950,1300)],(1058,690,95)],(1020,960),.0),'ff':((1165,660),[[(1090,640),(1235,640),(1400,800),(1290,1080),(1140,1080),(1230,830)],(1165,690,80)],(1290,800),-.55)}
        body=[[(300,290),(900,300),(1100,0),(1500,0),(1500,440),(1262,440),(1262,640),(1135,775),(980,775),(680,745),(600,790),(430,800),(300,700)]]
    else:
        C=(740,560); legs={'hb':((240,590),[[(90,720),(330,600),(335,740),(235,880),(300,1194),(90,1194)],(245,640,125)],(165,880),.0),'fb':((800,650),[[(685,740),(905,690),(905,800),(885,1194),(650,1194)],(800,690,110)],(760,880),.0)}; legs['hf']=(*legs['hb'][:3],-.6); legs['ff']=(*legs['fb'][:3],-.6)
        body=[[(0,250),(300,100),(960,150),(1010,245),(1262,228),(1262,190),(1320,40),(1500,300),(1500,640),(1240,640),(1240,450),(945,735),(680,735),(350,710),(240,770),(110,650)]]
    def at(e,par,p,z=0): e.parent=par; e.location=p; return e
    off=lambda a,b:((a[0]-b[0])/100,0,-(a[1]-b[1])/100)
    b=stack(ndi.gaussian_filter(m*poly(sh,body,U),2),RED,U,C,0,.10,mats=mats); at(b,root,(0,0,0)); J['body']=b
    for n,(pv,ps,kn,zz) in legs.items():
        far=zz<0; cols=RED[:4] if far else RED[:5]; lm=ndi.gaussian_filter(m*poly(sh,ps,U),1.5); lb,_=ndi.label(lm>.4); lm=np.maximum(lm,ndi.binary_fill_holes(lm>.5)*1.0); lm=ndi.gaussian_filter(lm,1.2); lm=lm*ndi.binary_dilation(lb==1+np.argmax(ndi.sum(lm,lb,range(1,lb.max()+1))),iterations=3)
        cut=lambda y0,y1:poly(sh,[[(-50,y0),(1600,y0),(1600,y1),(-50,y1)]],U); up=lm*cut(-50,kn[1]+28); lo=lm*np.maximum(cut(kn[1]-4,1400),poly(sh,[(kn[0],kn[1],46)],U))
        e=stack(up,cols,U,pv,0,.06,mats=mats); at(e,root,(off(pv,C)[0],-(.30 if not far else -.45),off(pv,C)[2])); J[n]=e; k=stack(lo,cols[:4],U,kn,-.05,.05,mats=mats); at(k,e,off(kn,pv)); J[n+'k']=k
        ys=np.nonzero(lm.max(1)>.5)[0].max(); hf=sheet(lm*cut((ys-40)/U-70,1400),.5,.17,'2A1210' if kind=='goat' else GOLD[2],U,kn,mats=mats); hf.parent=k
    S=lambda *a:setattr(strip(*a,C,mats),'parent',root); rs=np.random.RandomState(6)
    if kind=='horse':
        for L in range(3):                                                                     # a mane of flame
            for i in range(11): t=(i+L*.33)/10.6; x,y=1345-345*t,18+255*t+35*math.sin(t*3); l=250+60*math.sin(i*2.1+L); S([(x+12,y+46),(x-l*.30,y-22+L*14),(x-l*.68,y+6+L*22+rs.randn()*16),(x-l,y-30+L*36+rs.randn()*26)],40-L*5,[GOLD[1],GOLD[2],GOLD[3]][L],.52+L*.07+i*.006)
        for L in range(3):
            for i in range(6): a=-.20+i*.16+L*.05; l=470-L*70+rs.randn()*30; S([(318,415),(230,390+i*6),(318-l*.62*math.cos(a),420+l*.5*math.sin(a)-40),(318-l*math.cos(a),420+l*math.sin(a)+20*math.sin(i*2))],52-L*8,[GOLD[1],GOLD[2],GOLD[3]][L],-.10+L*.07+i*.006)
        S([(1395,20),(1408,62),(1400,120)],40,RED[4],.60); dot(1385,150,17,'FFF3DC',.62,C,mats).parent=root; dot(1389,152,11,'14090A',.66,C,mats).parent=root; dot(1386,148,3.5,'FFFFFF',.69,C,mats).parent=root; S([(1440,340),(1452,362),(1440,385)],14,RED[0],.34)
        for i in range(5): S([(600+i*12,352+i*3),(640,470),(760,560-i*10),(880-i*10,360+i*4)],9,GOLD[3] if i%2==0 else GOLD[1],.60+i*.004) if i<0 else None
    else:
        hm=ndi.gaussian_filter(m*poly(sh,[[(930,-20),(1330,-20),(1318,90),(1302,226),(1250,226),(1245,180),(1150,135),(1030,190),(1005,252),(930,252)]],U),1.5); hm=np.clip(ndi.gaussian_filter(hm,4)*1.5,0,1); h=stack(hm,GOLD[:4],U,C,.52,.07,[0,.16,.40,.66],mats); h.parent=root
        for k,t in enumerate(np.radians(np.linspace(190,350,15))): S([(1140+112*math.cos(t),208+104*math.sin(t)),(1140+160*math.cos(t),205+152*math.sin(t)),(1140+206*math.cos(t),203+198*math.sin(t))],15,GOLD[4] if k%2 else GOLD[1],.80)
        for r,(y0,n) in enumerate(((270,12),(360,12),(450,11),(540,10),(630,8))):              # fleece: rows of small curls
            for i in range(n): x=215+i*82+(r%2)*40; top=ndi.map_coordinates(m,[[y0*U+40],[x*U+40]],order=1)[0]; S([(x+44,y0-16),(x+8,y0-10),(x-34,y0+16),(x-58,y0+52+rs.randn()*6)],32,RED[min(5,2+(i+r)%3)],.60-.02*r+.004*i) if top>.5 and x<1120-r*45 else None
        for i in range(7): S([(1345+i*15,478),(1350+i*13,540),(1338+i*12,600),(1322+i*14,650+(i%3)*26)],20,['FFF0D0','F2D9A6','FFF8E8'][i%3],.50+i*.01)
        S([(1305,236),(1235,246),(1150,276),(1105,318)],60,RED[3],.86); S([(1292,246),(1235,258),(1165,284)],26,RED[5],.90)
        dot(1356,270,19,'FFF3DC',.66,C,mats).parent=root; dot(1361,272,12,'14090A',.70,C,mats).parent=root; dot(1357,267,4,'FFFFFF',.73,C,mats).parent=root; S([(1446,400),(1458,416),(1452,436)],14,RED[0],.34); S([(95,345),(40,290),(20,225)],60,RED[4],.2)
    return root,J
def lights():
    bpy.context.scene.view_settings.look='AgX - Punchy'
    light((-7,-9,9),(0,0,0),3.5,3.5,1750,(1,.93,.82)); light((9,2,5),(0,0,0),2,7,1050,(1,.66,.34)); light((-9,3,1),(0,0,0),2,7,420,(.55,.68,1)); light((0,-14,-3),(0,0,0),9,5,520,(1,.80,.68))
HORSE0={'hf':-6,'ff':30,'ffk':-35}                     # brings the cut-out's own pose back to neutral
def gallop(J,ph,kind='horse',amp=1.):
    'swing (deg, + = backwards) and knee fold of a gallop at phase ph'
    for n,p,A,o in (('hb',0,40,4),('hf',.12,38,0),('fb',.48,38,-6),('ff',.62,40,-8)):
        a=2*math.pi*(ph+p); hip=o+A*amp*math.cos(a); fold=max(0,math.sin(a-.35))*(78 if n[0]=='f' else 58)*amp; z=HORSE0 if kind=='horse' else {}
        J[n].rotation_euler=(0,math.radians(hip+z.get(n,0)),0); J[n+'k'].rotation_euler=(0,math.radians(fold*(1 if n[0]=='f' else .9)+z.get(n+'k',0)),0)
def pose(J,q,kind='goat'):
    z=HORSE0 if kind=='horse' else {}
    for n in ('hb','hf','fb','ff'): J[n].rotation_euler=(0,math.radians(q.get(n,0)+z.get(n,0)),0); J[n+'k'].rotation_euler=(0,math.radians(q.get(n+'k',0)+z.get(n+'k',0)),0)
STAND=dict(hb=4,hf=-10,fb=4,ff=-9); LEAP=dict(hb=52,hf=40,fb=-58,ff=-42,hbk=12,hfk=20,fbk=22,ffk=40); TUCK=dict(hb=-34,hf=-22,fb=-46,ff=-30,hbk=42,hfk=48,fbk=88,ffk=96); LAND=dict(hb=-30,hf=-40,fb=-20,ff=-6,hbk=34,hfk=30,fbk=8,ffk=4)
mix=lambda a,b,t:{k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in set(a)|set(b)}
def curve(keys,t):
    from scipy.interpolate import PchipInterpolator as PI
    k=np.array([q[:7] for q in keys],float); return PI(k[:,0],k[:,1:])(min(max(t,k[0,0]),k[-1,0]))
def poses(keys,t):
    k=[(q[0],q[7]) for q in keys]; i=max([j for j,(a,_) in enumerate(k) if a<=t] or [0]); 
    if i==len(k)-1: return k[i][1]
    u=(t-k[i][0])/(k[i+1][0]-k[i][0]); return mix(k[i][1],k[i+1][1],u*u*(3-2*u))
el=math.radians(5); CP=Vector((0,-30*math.cos(el),30*math.sin(el))); FW=Vector((0,math.cos(el),-math.sin(el))); UP=Vector((0,math.sin(el),math.cos(el)))
def spot(x,y,z): d=30/z; return CP+FW*d+Vector((1,0,0))*((x-960)/100*d/30)+UP*((540-y)/100*d/30)
SC=.5                                                   # size 1 = 750 px wide
def setup(samples=20):
    s=R.reset(1920,1080,samples,(1,.92,.86),.34); lights(); L=bpy.data.objects.new('L',None); bpy.context.collection.objects.link(L); [setattr(o,'parent',L) for o in bpy.data.objects if o.type=='LIGHT']; cam(CP,CP+FW,None,36*30/19.2); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; os.makedirs(f'{OUT}/fl',exist_ok=True); return s,L
def play(nm,kind,n,part,of,at,leg):
    'at(t)->x,y,size,pitch,roll,yaw   leg(J,t)'
    s,L=setup(); root,J=rig(kind); root.scale=(SC,)*3
    for o in [root,L]+list(J.values()): o.rotation_mode='XYZ'
    for i in np.arange(-1,n+.01,.5):
        x,y,z,rx,ry,rz=at(i); root.location=L.location=spot(x,y,z); root.rotation_euler=[math.radians(q) for q in (rx,ry,rz)]; leg(J,i)
        for o,q in [(root,'location'),(root,'rotation_euler'),(L,'location')]+[(e,'rotation_euler') for k,e in J.items() if k!='body']: o.keyframe_insert(q,frame=i+10)
    for i in range(part,n,of): s.cycles.samples=48 if i==n-1 else 20; s.frame_set(i+10); R.save(f'fl/{nm}{i:02d}')
GY=905                                                  # hoof line on the slide
# H1: out of the distance, towards us     CY: the running cycle      X: the leap in which the horse turns into the goat     K: hops over the numbers
CYN=12
def H1(p,of): n=34; play('H',"horse",n,p,of,lambda t:(lambda u,b:(-260+1220*u**1.15,470+145*u-b*18*(.35+.65*u),.16+.79*u**1.9,0,-6+5*math.sin(2*math.pi*(t/CYN))-2,-38*(1-u)**1.0))(min(max(t/(n-1),0),1),abs(math.sin(math.pi*t/CYN*1))),lambda J,t:gallop(J,t/CYN))
def CY(p,of): e=33; play('C','horse',CYN,p,of,lambda t:(960,615-18*abs(math.sin(math.pi*(t+e)/CYN)),.95,0,-8+5*math.sin(2*math.pi*(t+e)/CYN),0),lambda J,t:gallop(J,(t+e)/CYN))
XN=30
XK=[(0,960,615,.95,0,-6,0),(4,900,668,.93,0,9,-12),(9,960,560,1.12,0,-16,8),(14,985,505,1.62,4,-12,150),(18,985,500,1.72,0,-6,330),(23,975,520,1.45,-3,-6,520),(29,960,545,1.15,0,-4,720)]
def XB(p,of): X(p,of,True)
def XD(p,of): X(p,of,'two')          # the turns seen from behind, with a second sculpture on the back
def X(p,of,only=False):
    'spin: 0-11 horse, 12-20 the sheets themselves change outline, 21-29 goat'
    from scipy.interpolate import PchipInterpolator as PI
    f=PI([q[0] for q in XK],[q[1:] for q in XK]); at=lambda t:f(min(max(t,0),XN-1)); TU=dict(hb=46,hf=34,fb=-52,ff=-34,hbk=10,hfk=20,fbk=60,ffk=70); CR=dict(hb=-24,hf=-30,fb=14,ff=6,hbk=26,hfk=26,fbk=6,ffk=8)
    fr=[i for i in range(p,XN,of)]; a=[i for i in fr if i<12]; b=[i for i in fr if 12<=i<=20]; c=[i for i in fr if i>20]
    if only=='two': a=[i for i in a if i>=10]; b=[]; c=[i for i in c if i<=27]
    elif only: a=[]; c=[]
    def run(kind,idx,leg):
        if not idx: return
        s,L=setup(); root,J=rig(kind); root.scale=(SC,)*3; back=[]
        if only=='two': r2,J2=rig(kind); r2.scale=(SC,-SC,SC); back=[(r2,J2)]
        for i in np.arange(-1,XN+.01,.5):
            x,y,z,rx,ry,rz=at(i); root.location=L.location=spot(x,y,z); root.rotation_euler=[math.radians(q) for q in (rx,ry,rz)]; leg(J,i); [o.keyframe_insert(q,frame=i+10) for o,q in [(root,'location'),(root,'rotation_euler'),(L,'location')]+[(e,'rotation_euler') for k,e in J.items() if k!='body']]
            for r_,j_ in back: r_.location=root.location; r_.rotation_euler=root.rotation_euler; leg(j_,i); [o.keyframe_insert(q,frame=i+10) for o,q in [(r_,'location'),(r_,'rotation_euler')]+[(e,'rotation_euler') for k,e in j_.items() if k!='body']]
        for i in idx: s.frame_set(i+10); R.save(f'fl/X{i:02d}')
    G0={k:v*1. for k,v in LEAP.items()}
    run('horse',a,lambda J,t:pose(J,mix(mix(STAND,CR,min(max(t/4,0),1)),TU,min(max((t-4)/5,0),1)),'horse')); run('goat',c,lambda J,t:pose(J,G0))
    if b:
        # flat outlines of both animals in their leap, rendered once as masks
        s,L=setup(4); masks=[]
        for kind,q in (('horse',TU),('goat',G0)):
            s,L=setup(4); root,J=rig(kind); root.scale=(SC,)*3; pose(J,q,kind); root.location=spot(960,540,1.2); s.render.use_motion_blur=False; R.save(f'fl/_m_{kind}{p}'); masks.append(np.array(Image.open(f'{OUT}/fl/_m_{kind}{p}.png').getchannel('A'))/255.); os.remove(f'{OUT}/fl/_m_{kind}{p}.png')
        sd=[ndi.distance_transform_edt(m>.5)-ndi.distance_transform_edt(m<=.5) for m in masks]
        for i in b:
            t=(i-11)/10; d=(1-t)*sd[0]+t*sd[1]+22*t*(1-t); d=np.maximum(d,np.maximum(sd[0]-26*(t/.6)**2,sd[1]-26*((1-t)/.6)**2)); m=1/(1+np.exp(-ndi.gaussian_filter(d,3)/1.5)); m=np.pad(m,40)
            s,L=setup(); mats={}; E=stack(m,['8E0F16','B81A17','E2401C','F58A2A','FFC648','FFF0B8'],1.,(960,540),0,.16,mats=mats); q=bpy.data.objects.new('q',None); bpy.context.collection.objects.link(q); E.parent=q; E2=stack(np.fliplr(m),['8E0F16','B81A17','E2401C','F58A2A','FFC648','FFF0B8'],1.,(m.shape[1]-80-960,540),0.04,.16,mats=mats); E2.parent=q; E2.rotation_euler=(0,0,math.pi); x0=at(i)[2]/1.2; q.scale=(x0*30/30,)*3
            q.scale=(1/1.2,)*3
            for j in (i-.5,i,i+.5): x,y,z,rx,ry,rz=at(j); q.location=L.location=spot(x,y,z); q.rotation_euler=[math.radians(v) for v in (rx,ry,rz)]; [o.keyframe_insert(k,frame=j+10) for o,k in ((q,'location'),(q,'rotation_euler'),(L,'location'))]
            s.frame_set(i+10); R.save(f'fl/X{i:02d}')
CX=[390+380*i for i in range(4)]; TOP=430; KS=.46; KY=TOP-1194*SC*KS*.5*0-298*KS+14     # goat centre when it stands on a number
def K(p,of):
    hop=lambda a,x0,x1,y0,y1,h,q:[(a,x0,y0,q,0,0,0,STAND),(a+2,x0-6,y0+12,q,0,4,0,LAND),(a+6,x0+(x1-x0)*.35,min(y0,y1)-h,q*1.12,0,-20,16,LEAP),(a+10,x0+(x1-x0)*.80,min(y0,y1)-h*.75,q*1.06,0,6,8,TUCK),(a+13,x1,y1+10,q,0,6,0,LAND)]
    Y=KY; k=[(0,960,545,1.15,0,-4,0,LEAP),(4,880,470,1.25,0,2,-10,TUCK),(10,560,110,.95,0,-14,-26,TUCK),(16,CX[0],Y+10,KS,0,8,0,LAND)]+hop(19,CX[0],CX[1],Y,Y,150,KS)+hop(34,CX[1],CX[2],Y,Y,150,KS)+hop(49,CX[2],CX[3],Y,Y,190,KS)+[(66,CX[3],Y,KS,0,0,0,STAND)]
    play('K','goat',67,p,of,lambda t:curve(k,t),lambda J,t:pose(J,poses(k,t)))
def glyph(ch,font,size,pad=60):
    from PIL import ImageFont
    f=ImageFont.truetype(os.path.join(HERE,'..','..','2027_red_goat_film','src',font+'-Regular.ttf'),size); b=f.getbbox(ch); i=Image.new('L',(b[2]-b[0]+2*pad,b[3]-b[1]+2*pad)); ImageDraw.Draw(i).text((pad-b[0],pad-b[1]),ch,font=f,fill=255); return ndi.gaussian_filter(np.array(i)/255.,2.2)
def number(ch,n,cols,foil):
    m=glyph(ch,'BlackHanSans',1000); h,w=m.shape; s=R.reset(round(w*.9),round(h*.9),56,(1,.93,.86),.34); lights(); mats={}
    if foil: mats={cols[-1]:mat((1.,.62,.16),1,.24,0,.25,30),cols[1]:mat((.95,.48,.10),1,.3,0,.2,30)}
    E=stack(np.pad(m,40),cols,1.,(w/2,h/2),0,.20,[0,.14,.34,.58],mats); cam((-4,-60,7),(0,0,0),max(w,h)/100); R.save(n)
def digits(): [number(c,'n6_'+c,['0E1838','22386F','3D5FA6','7C9BD0'],False) for c in '026']; [number(c,'n7_'+c,['7E0F12','F0A526','C22A17','FFC83C'],True) for c in '027']
def words():
    for i,c in enumerate('새해복많이받으세요'):
        m=glyph(c,'BlackHanSans',420,40); h,w=m.shape; R.reset(w,h,44,(1,.93,.86),.34); lights(); mats={'FFF4DC':mat('FFF4DC',0,.6,0,.3,60),'C22A17':mat('C22A17',0,.6,0,.3,60)}; stack(np.pad(m,40),['7A0E10','C22A17','FFF4DC'],1.,(w/2,h/2),0,.11,[0,.0001,.26],mats); cam((-4,-60,7),(0,0,0),max(w,h)/100); R.save(f'w{i}')
def still(k,pose=None):
    R.reset(1100,900,40,(1,.92,.86),.28); lights(); root,J=rig(k); pose and [setattr(J[n],'rotation_euler',(0,math.radians(a),0)) for n,a in pose.items()]; cam((1.2,-60,5),(0,0,-.6),None,110 if 0 else 118); R.save('test_'+k)
if __name__=='__main__':
    G=globals()
    for a in sys.argv[1:]:
        q=a.split(':'); G[q[0]](int(q[1]),2) if len(q)>1 else (G[a]() if a in('digits','words') else still(a)); print('OK',a,flush=True)
