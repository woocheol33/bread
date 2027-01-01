"""Hand painted cut-outs for the film. Everything is drawn here (numpy, scipy, Pillow). Art scale: K pixels per slide pixel."""
import os, math, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(H,'..','assets'); K=1.5
hx=lambda s:np.array([int(s[i:i+2],16) for i in (0,2,4)],float)
RED,DRED,YEL,ORG,COB,NAVY,BLU,GRN,DGRN,LGRN,TRUNK,SNOW,CREAM=map(hx,('E5361C','A81C18','FFC52B','F58A1F','1E4FA6','14285C','6FAAD2','1E4D2B','12331F','3C7A3A','5B1E2B','FBFBFF','FFF7E3'))
def noise(h,w,s,rs,ang=None):
    if ang is None: n=ndi.gaussian_filter(rs.randn(h,w),s,mode='wrap')
    else:                                                    # streaks along ang (degrees)
        q=int(math.hypot(h,w))+4; n=ndi.gaussian_filter(rs.randn(q,q),(s,s*26),mode='wrap'); n=ndi.rotate(n,ang,reshape=False,order=1,mode='wrap')[(q-h)//2:(q-h)//2+h,(q-w)//2:(q-w)//2+w]
    return n/(n.std()+1e-9)
def rough(m,rs,amp=3,s=9):
    h,w=m.shape; y,x=np.mgrid[0:h,0:w]; return ndi.map_coordinates(m,[y+noise(h,w,s,rs)*amp+noise(h,w,2,rs)*amp*.3,x+noise(h,w,s,rs)*amp],order=1)
class Canvas:
    def __init__(s,w,h,seed=0): s.w,s.h=int(w*K),int(h*K); s.rgb=np.zeros((s.h,s.w,3)); s.a=np.zeros((s.h,s.w)); s.rs=np.random.RandomState(seed)
    def put(s,m,col,var=10,ang=-20,dry=0,amp=2.5,inside=None):
        'lay paint over the mask m: wobbly edge, bristle streaks, optional dry-brush gaps'
        m=rough(m,s.rs,amp); st=noise(s.h,s.w,1.6,s.rs,ang)
        if dry: m=m*np.clip(1.25-dry*np.clip(st+.2,0,3),0,1)
        if inside is not None: m=m*inside
        c=np.clip(col+st[...,None]*var+noise(s.h,s.w,30,s.rs)[...,None]*var*.5,0,255); a=s.a+m-s.a*m; q=(m/np.maximum(a,1e-6))[...,None]; s.rgb=s.rgb*(1-q)+c*q; s.a=a; return m
    def mask(s,f):
        i=Image.new('L',(s.w*2,s.h*2)); f(ImageDraw.Draw(i)); return np.array(i.resize((s.w,s.h),Image.LANCZOS))/255.
    def poly(s,p): return s.mask(lambda d:d.polygon([(x*K*2,y*K*2) for x,y in p],fill=255))
    def strokes(s,L): # L: list of (points, width0, width1)
        def f(d):
            for p,a,b in L:
                p=np.array(p,float); n=max(2,int(np.abs(np.diff(p,axis=0)).sum()/2)); t=np.linspace(0,len(p)-1,n); i=np.minimum(t.astype(int),len(p)-2); q=p[i]+(p[i+1]-p[i])*(t-i)[:,None]
                for (x,y),u in zip(q,t/(len(p)-1)): r=(a+(b-a)*u)*K; d.ellipse([x*K*2-r,y*K*2-r,x*K*2+r,y*K*2+r],fill=255)
        return s.mask(f)
    def model(s,m,base,k=1.0,w=1.0):
        'gouache modelling: break the form into lit, warm, shaded and bounced planes with bristly borders'
        d=np.sqrt(ndi.distance_transform_edt(m>.5)); d=ndi.gaussian_filter(d*(7*K/max(d.max(),1)),5*K)*6; gy,gx=np.gradient(d); n=np.sqrt(1+gx*gx+gy*gy); l=(gx*-.45+gy*.95)/n*1.0; br=noise(s.h,s.w,1.5,s.rs,-14)*.07+noise(s.h,s.w,9,s.rs)*.07; l=(l+br)*w
        for lo,col,a in ((.30,base*.3+hx('FF7433')*.7,.75),(.62,hx('FFA45E'),.8)): z=np.clip((l-lo)*9,0,1)*m*a*k; s.rgb=s.rgb*(1-z[...,None])+col*z[...,None]
        for lo,col,a in ((.26,base*.45+DRED*.5,.8),(.60,hx('6E1020'),.75)): z=np.clip((-l-lo)*9,0,1)*m*a*k; s.rgb=s.rgb*(1-z[...,None])+col*z[...,None]
        e=ndi.binary_erosion(m>.5,iterations=int(2.5*K)); z=(m*(~e)*np.clip(-l*3,0,1)*.5*np.clip(noise(s.h,s.w,12,s.rs)+.6,0,1))[...,None]; s.rgb=s.rgb*(1-z)+hx('8C6BC0')*z
    def scribble(s,x,y,l,w,ang=158,n=9,width=9,col=BLU):
        'blue zigzag shadow running away from (x,y)'
        a=math.radians(ang); u=np.array([math.cos(a),math.sin(a)]); P=[]
        for i in range(n*2+1):
            t=i/(n*2); half=w/2*(1-.45*t)*(.75+.5*s.rs.rand()); o=half if i%2 else -half; P.append([x+u[0]*l*t+o*.62,y+u[1]*l*t+o*.27])
        s.put(s.strokes([(P,width*.9,width*.7)]),col,7,-18,.10,1.8)
    def save(s,n): Image.fromarray(np.dstack([s.rgb,np.clip(s.a,0,1)*255]).clip(0,255).astype('uint8')).save(f'{A}/{n}.png')

# ---------------------------------------------------------------- trees
def tree(v):
    c=Canvas(330,410,10+v); rs=c.rs; x0=205; base=318; H_=[285,255,295,235][v]; T=[6,5,6,5][v]
    c.scribble(x0-6,base-2,138,86,160,8,8)
    c.put(c.strokes([([(x0,base),(x0+2,base-H_*.5)],9,6)]),TRUNK,12)
    dark,mid,lit,sn,sb=[],[],[],[],[]
    for k in range(T):
        t=k/(T-1); y=base-38-(H_-62)*t; r=(92-72*t)*(.92+rs.rand()*.16); n=int(13-6*t)
        for j in range(n):
            q=-1+2*j/(n-1)+rs.randn()*.04; ex=x0+q*r; ey=y+18-abs(q)*3+rs.rand()*12; sy=y-40*(1-.3*t); dark.append(([(x0+q*r*.15,sy),(x0+q*r*.62,(sy+ey)/2-2),(ex,ey)],7.5,2.2))
            if rs.rand()<.8: mid.append(([(x0+q*r*.2,sy+10),(ex*.9+x0*.1,ey-5)],3.2,1.2))
            if rs.rand()<.35: lit.append(([(x0+q*r*.35,sy+16),(ex*.85+x0*.15,ey-8)],2,.8))
        for q in np.linspace(-.95,.95,int(8-3*t)):
            q+=rs.randn()*.05; sy=y-37*(1-.3*t); p=[(x0+q*r*.10,sy-3),(x0+q*r*.48,sy+13),(x0+q*r*.86,sy+30*(1-.25*t))]; sn.append((p,8.5-3*t,3.2)); sb.append(([(a,b+6) for a,b in p],6-2*t,2.4))
    c.put(c.strokes(dark),DGRN,9,-60,0,2); c.put(c.strokes(mid),GRN*1.15,12,-60,0,1.5); c.put(c.strokes(lit),LGRN,10,-60,0,1.5); c.put(c.strokes(sb),hx('B9B6E6'),8,-20,0,2); c.put(c.strokes(sn),SNOW,3,-20,0,2)
    c.put(c.strokes([([(x0,base-H_-2),(x0,base-H_+24)],3,8)]),SNOW,3); c.save(f'tree{v}')

# ---------------------------------------------------------------- animals (paper puppets cut from the silhouettes)
def sil(n,w):
    a=Image.open(f'{H}/silhouettes/{n}.png').convert('RGBA').getchannel('A'); a=a.crop(a.getbbox()); return a.resize((int(w*K),int(w*K*a.height/a.width)),Image.LANCZOS)
PAD=70
def part(n,w,polys,cut=None):
    'the piece of silhouette n inside polys (unit: 1/1500 of its width)'
    a=sil(n,w); u=w/1500*K; m=Image.new('L',(a.width*2,a.height*2)); d=ImageDraw.Draw(m)
    for p in polys:
        if len(p)==3: x,y,r=p; d.ellipse([(x-r)*u*2,(y-r)*u*2,(x+r)*u*2,(y+r)*u*2],fill=255)
        else: d.polygon([(x*u*2,y*u*2) for x,y in p],fill=255)
    m=np.array(m.resize(a.size,Image.LANCZOS))/255.*(np.array(a)/255.); lb,_=ndi.label(m>.3); big=lb==1+np.argmax(ndi.sum(m,lb,range(1,lb.max()+1))); m=m*ndi.binary_dilation(big,iterations=3); return np.pad(m,int(PAD*K))
HW=560
# pivot, polygon of each leg (silhouette units), far side?
HL={'hb':((330,650),[[(300,640),(460,640),(470,800),(350,960),(360,1300),(150,1300),(180,900),(255,800)],(330,690,125)],0),'hf':((560,690),[[(450,740),(700,690),(760,1200),(600,1200),(450,900)],(560,705,100)],1),
    'fb':((1050,680),[[(975,740),(1130,740),(1125,1300),(950,1300)],(1055,715,85)],0),'ff':((1165,670),[[(1090,660),(1240,640),(1400,800),(1290,1080),(1140,1080),(1230,830)],(1165,700,75)],1)}
def accents(c,L,col,**k): c.put(c.strokes(L),col,8,-20,.05,1.5,**k)
def horse():
    u=HW/1500; pw=HW+2*PAD; ph=int(HW*1295/1500)+2*PAD; P=lambda *q:[(x*u+PAD,y*u+PAD) for x,y in q]
    c=Canvas(pw,ph,1); fit=lambda m:np.pad(m,((0,max(0,c.h-m.shape[0])),(0,max(0,c.w-m.shape[1]))))[:c.h,:c.w]
    b=fit(part('horse',HW,[[(285,300),(900,300),(1100,0),(1500,0),(1500,440),(1260,440),(1260,640),(1130,765),(980,765),(680,735),(600,790),(420,800),(300,700)]])); m=c.put(b,RED,9,-15,0,1.4); c.model(m,RED)
    accents(c,[(P((330,720),(520,760),(700,720),(980,750),(1120,720)),11,7),(P((1120,640),(1200,480),(1205,330)),9,5),(P((300,640),(310,520),(360,430)),8,4)],DRED,inside=m)
    accents(c,[(P((420,350),(560,350),(800,400)),5,2),(P((1180,120),(1290,60)),5,2),(P((1400,180),(1440,330)),4,2)],hx('FF7A4D'),inside=m)
    c.put(c.poly(P((600,335),(880,345),(900,560),(760,640),(610,560)))*(b>.3),YEL,10,-15,0,2); accents(c,[(P((615,548),(760,622),(893,548)),6,6),(P((740,350),(752,600)),5,5)],COB,inside=m)   # blanket
    mane=[(P((1330-300*t,20+220*t+30*math.sin(t*3)),(1270-310*t,40+235*t),(1195-310*t+c.rs.randn()*12,20+250*t+c.rs.rand()*50)),11,3) for t in np.linspace(0,1,12)]; c.put(c.strokes(mane),COB,13,-30,.05,2); c.put(c.strokes([(P((1385,40),(1400,80),(1395,120)),8,3)]),COB,10)
    c.put(c.strokes([(P((1375,150),(1380,158)),9,9)]),SNOW,0,amp=.3); c.put(c.strokes([(P((1380,152),(1384,159)),6,5.5)]),NAVY,2,amp=.6); c.put(c.strokes([(P((1385,395),(1440,402)),2.5,2)]),NAVY,2,amp=.6)
    c.save('horse_body')
    c=Canvas(pw,ph,2); c.put(c.strokes([(P((320,430),(200,410-20+i*14),(90-i*4,440+i*52),(-60-i*8+c.rs.rand()*40,430+i*85)),12,3) for i in range(7)]),COB,14,20,.06,2.5); c.save('horse_tail')
    for n,(pv,ps,far) in HL.items(): leg('horse_'+n,'horse',HW,pv,ps,far,{'hb':28,'hf':10,'fb':10,'ff':30}[n],1160 if n in('hb','fb') else None)
    c=Canvas(600,170,3); c.scribble(500,50,400,110,170,15,10); c.save('shadow')
def leg(out,n,w,pv,ps,far,pre,hoof):
    'a leg centred on its pivot, so that a PowerPoint spin turns it about the hip'
    u=w/1500; m=part(n,w,ps); R=int(w*.56); c=Canvas(2*R,2*R,abs(hash(out))%99 if 0 else len(out)+far); px,py=int((pv[0]*u+PAD)*K),int((pv[1]*u+PAD)*K); r=int(R*K); m=np.pad(m,r)[py:py+c.h,px:px+c.w]
    g=c.put(m,(RED*.66 if far else RED*.97),9,70,0,1.2); c.model(g,RED*(.66 if far else 1),.45 if far else 1,np.clip((np.arange(c.h)[:,None]-c.h/2)/(95*K)-.25,0,1)); ys=np.nonzero(m.max(1)>.5)[0].max(); y=np.arange(c.h)[:,None]; c.put(m*(y>ys-34*K*w/560),NAVY if n=='horse' else hx('4A2118'),8,0,0,1)
    i=Image.fromarray(np.dstack([c.rgb,c.a*255]).clip(0,255).astype('uint8')).rotate(-pre,Image.BICUBIC); i.save(f'{A}/{out}.png')
GW=620
GL={'hb':((235,600),[[(90,760),(330,620),(330,740),(230,880),(300,1194),(90,1194)],(240,640,120)]),'fb':((800,660),[[(685,760),(900,700),(900,800),(880,1194),(650,1194)],(800,690,105)])}
def goat_img(pose,out):
    u=GW/1500; M=150; c=Canvas(GW+2*M,int(GW*1194/1500)+2*M,5); P=lambda *q:[(x*u+M,y*u+M) for x,y in q]
    def piece(ps): m=part('goat',GW,ps)[int(PAD*K):,int(PAD*K):]; o=np.zeros((c.h,c.w)); q=int(M*K); mm=m[:c.h-q,:c.w-q]; o[q:q+mm.shape[0],q:q+mm.shape[1]]=mm; return o
    def turn(m,pv,a,dx=0):
        t=math.radians(a); px,py=(pv[0]*u+M)*K,(pv[1]*u+M)*K; C,S=math.cos(t),math.sin(t); mt=np.array([[C,S],[-S,C]]); ce=np.array([py,px]); return ndi.affine_transform(m,mt,ce-mt@(ce+[0,dx*u*K]),order=1)
    A_={'stand':(0,0,-9,11),'leap':(-46,50,-62,68)}[pose]; hm,fm=piece(GL['hb'][1]),piece(GL['fb'][1]); gy=np.arange(c.h)[:,None]
    def leg_(m,pv,a,dx,col):
        ys=np.nonzero(m.max(1)>.5)[0].max(); hoof=m*(gy>ys-30*K); mm=c.put(turn(m,pv,a,dx),col,9,70,0,1.2); c.model(mm,col,.45 if dx else 1); c.put(turn(hoof,pv,a,dx),hx('3A1A18'),8,0,0,1)
    leg_(hm,GL['hb'][0],A_[2],95,RED*.70); leg_(fm,GL['fb'][0],A_[3],70,RED*.70); leg_(hm,GL['hb'][0],A_[0],0,RED*.97); leg_(fm,GL['fb'][0],A_[1],0,RED*.97)
    b=piece([[(0,250),(300,100),(960,150),(1010,245),(1262,228),(1262,190),(1320,40),(1500,300),(1500,620),(1240,620),(1240,450),(940,720),(680,720),(350,700),(240,760),(110,640)]]); m=c.put(b,RED,9,-10,0,1.8); c.model(m,RED)
    accents(c,[(P((150,660),(360,665),(640,655),(880,690),(1100,530),(1220,420)),13,8),(P((140,560),(120,440),(60,380)),8,4)],DRED,inside=m)
    fur=[(P((x,y),(x-52,y+22+c.rs.rand()*14)),4.5,1.5) for x,y in [(230+c.rs.rand()*960,250+c.rs.rand()*330) for _ in range(46)]]; accents(c,fur[:26],DRED,inside=m); accents(c,fur[26:],hx('FF7A4D'),inside=m)
    accents(c,[(P((300,195),(560,190),(880,215)),6,3),(P((1352,120),(1400,260),(1445,370)),6,3)],hx('FF7A4D'),inside=m)
    horn=piece([[(930,0),(1330,0),(1318,90),(1300,222),(1252,222),(1245,180),(1150,135),(1030,190),(1005,250),(930,250)]]); horn=ndi.maximum_filter(horn,int(5*K)); hm_=c.put(horn,YEL,14,-30,0,2)
    accents(c,[(P((1140+118*math.cos(t),205+112*math.sin(t)),(1140+200*math.cos(t),205+195*math.sin(t))),3.4,3) for t in np.radians(np.linspace(192,350,13))],ORG*.86,inside=hm_)
    c.put(c.strokes([(P((1300,250),(1215,262),(1130,300)),15,5)]),DRED,8); c.put(c.strokes([(P((1290,254),(1215,268),(1150,294)),6,2)]),hx('FF9A78'),6)
    c.put(c.strokes([(P((1350+i*20,490),(1352+i*18,560),(1340+i*16,640+(i%2)*30)),8,2) for i in range(5)]),CREAM,6,80,0,1.5)                      # beard
    c.put(c.strokes([(P((1352,268),(1357,275)),10,10)]),SNOW,0,amp=.3); c.put(c.strokes([(P((1357,270),(1361,276)),6.5,6)]),NAVY,2,amp=.5); c.put(c.strokes([(P((1415,455),(1462,462)),2.6,2)]),NAVY,2,amp=.5)
    c.put(c.strokes([(P((1120,290),(1150,400),(1235,470)),19,17)]),COB,12,60,0,2); c.put(c.strokes([(P((1130,330),(1000,340),(880,300),(770,330)),15,7),(P((1130,350),(1010,410),(900,400),(810,440)),13,6)]),COB*1.12,12,0,0,2)        # scarf

    c.put(c.strokes([(P((60,345),(10,290),(-5,235)),13,4)]),RED,10); c.save(out)

# ---------------------------------------------------------------- lettering
def glyph(c,ch,font,size,cx,cy):
    f=ImageFont.truetype(f'{H}/{font}-Regular.ttf',int(size*K*2)); i=Image.new('L',(c.w*2,c.h*2)); ImageDraw.Draw(i).text((cx*K*2,cy*K*2),ch,font=f,fill=255,anchor='mm'); return np.array(i.resize((c.w,c.h),Image.LANCZOS))/255.
DW,DHH=470,500
def digit(a):
    ch,out,front,side=a; c=Canvas(DW,DHH,ord(ch)+len(out)); c.scribble(250,415,190,210,164,11,11)
    i=Image.open(os.path.join(H,'..','..','2027_red_goat','assets',f'd{ch}.png')) if 0 else None
    m=glyph(c,ch,'BlackHanSans',440,268,250); ys=np.nonzero(m.max(1)>.5)[0]; h0=360*K/(ys[-1]-ys[0]); xs=np.nonzero(m.max(0)>.5)[0]; w=int((xs[-1]-xs[0])*h0*1.18); g=Image.fromarray((m[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]*255).astype('uint8')).resize((w,int(360*K)),Image.LANCZOS)
    m=np.zeros((c.h,c.w)); x0=int(280*K-w/2); y0=int(75*K); m[y0:y0+g.height,x0:x0+w]=np.array(g)/255.; m=rough(m,c.rs,2.2,14)
    ext=m.copy()
    for k in range(1,int(34*K)): ext=np.maximum(ext,ndi.shift(m,(k*.42,-k),order=0))
    c.put(ext,side,11,-25,0,1.5); f=c.put(m,front,12,-60,0,1.5)
    up=m*(1-ndi.shift(m,(26*K,0),order=1)); up=ndi.gaussian_filter(up,4*K); cap=np.clip((up-.34)*9,0,1); lo=np.clip((ndi.shift(up,(7*K,-2*K),order=1)-.34)*9,0,1)*np.maximum(m,ext)
    c.put(lo,hx('A9B8E8'),7,-15,0,3); c.put(cap,SNOW,3,-15,0,3.5); c.save(out)
def letter(a):
    i,ch=a; c=Canvas(150,160,60+i); m=glyph(c,ch,'Jua',118,78,78); o=ndi.maximum_filter(m,int(9*K)); c.put(ndi.shift(o,(7*K,-7*K),order=1)*.999,BLU,7,-18,0,1.5); c.put(o,SNOW,3,-18,0,1.5); c.put(m,[RED,COB][i%2] if i>1 else RED,11,-50,0,1); c.save(f'let{i:02d}')
TEXT='새해 복 많이 받으세요'

# ---------------------------------------------------------------- big pieces
def paper(n):
    c=Canvas(1920,1080,7); w=n=='paper2'; base=hx('FFE6C4') if w else hx('E3E6DA'); full=np.ones((c.h,c.w)); c.put(full,base,2.2,-11,0,0); c.a[:]=1
    L=lambda x,o:1005-.17*x+o   # the track runs parallel to the camera move
    def band(o0,o1,col,v): c.put(c.poly([(-20,L(-20,o0))]+[(x,L(x,o0)+8*math.sin(x/90.)) for x in range(0,1941,40)]+[(x,L(x,o1)+7*math.sin(x/70.+1)) for x in range(1940,-21,-40)]),col,v,-9.6,0,2.5)
    band(-88,128,hx('FFF6EA') if w else hx('F4F4FC'),2.5); band(-46,86,hx('FFE0A0') if w else hx('FFF6DF'),3.5)
    for o in (-18,22,52): c.put(c.strokes([([(x+s,L(x+s,o)+c.rs.randn()*3) for s in range(0,int(140+c.rs.rand()*260),30)],1.4,1) for x in range(-50,1900,430)]),hx('E2C9A0'),4,amp=1)
    for _ in range(16): x,y=c.rs.rand()*1900,c.rs.rand()*560; c.put(c.strokes([([(x,y),(x+40+c.rs.rand()*70,y-9)],3,2)]),hx('FFF3DE') if w else hx('F6F7F2'),3,-10,.3,2)
    Image.fromarray(c.rgb.clip(0,255).astype('uint8')).save(f'{A}/{n}.jpg',quality=93)
def sweep():
    global K; K0=K; K=.8; c=Canvas(3500,1700,8); h,w=c.h,c.w; y=np.linspace(-1,1,h)[:,None]; x=np.arange(w)[None]/w
    for k,(col,l,r,t) in enumerate(((YEL,.02,.99,.97),(ORG,.06,.955,.96),(RED,.10,.92,.99))):
        br=ndi.gaussian_filter1d(c.rs.randn(h),2.2)[:,None]; br/=br.std(); br2=ndi.gaussian_filter1d(c.rs.randn(h),22)[:,None]; br2/=br2.std()
        m=np.clip((x-(l+.045*br+.03*br2))*60,0,1)*np.clip(((r-.02*np.abs(br)-.018*br2-.05*y**2)-x)*90,0,1)*np.clip((t-np.abs(y)+.02*noise(h,w,40,c.rs))*40,0,1); c.put(m,col,15,0,0,2)
    st=noise(h,w,2.2,c.rs,0); c.rgb=np.clip(c.rgb+np.clip(st-1,0,2)[...,None]*np.array([22,34,10]),0,255); c.save('sweep'); K=K0
def bits():
    c=Canvas(460,460,9); t=np.linspace(0,2*math.pi,80); c.put(c.poly([(230+185*math.cos(a),230+185*math.sin(a)) for a in t]),hx('FFF6DC'),5,-15,0,4); c.put(c.strokes([([(110+i*12,140+i*32),(330-i*6,105+i*34)],12,7) for i in range(7)]),hx('FFD27A'),8,-10,.5,2,inside=(c.a>.9)*1.); c.save('sun')
    for i in range(3): c=Canvas(64,64,30+i); c.put(c.strokes([([(30,32),(34,31)],[22,17,13][i],[20,18,12][i])]),SNOW,2,amp=2.5); c.save(f'snow{i}')
    for i,col in enumerate((SNOW,BLU,YEL,RED,COB)): c=Canvas(110,64,40+i); c.put(c.strokes([([(18,36),(60,30),(94,32)],12,5)]),col,8,-8,.12,2); c.save(f'dab{i}')
def morph(N=10):
    'horse -> goat as one flat paper shape, for the moment on the red stroke'
    ga=np.array(Image.open(f'{A}/goat_leap.png').getchannel('A'))/255.; h,w=ga.shape; a=sil('horse',532/.88).rotate(5,Image.BICUBIC,expand=True); i=Image.new('L',(w,h)); i.paste(a,((w-a.width)//2,(h-a.height)//2)); ha=np.array(i)/255.
    sd=lambda m:ndi.distance_transform_edt(m>.5)-ndi.distance_transform_edt(m<=.5); s0,s1=sd(ha),sd(ga)
    for k in range(N):
        t=k/(N-1); b=4*t*(1-t); d=(1-t)*s0+t*s1+5*K*b; d=np.maximum(d,np.maximum(s0-17*K*(t/.62)**2,s1-17*K*((1-t)/.62)**2)); d=ndi.gaussian_filter(d,.8+5*b); c=Canvas(w/K,h/K,50+k); m=np.clip(d/2+.5,0,1)
        c.put(ndi.shift(ndi.maximum_filter(m,int(5*K)),(9*K,-9*K),order=0),hx('7E0F16'),8,0,0,2); c.put(m,hx('FFF6DC'),5,-10,0,2+4*b); c.save(f'morph{k}')
JOBS=[(tree,v) for v in range(4)]+[(paper,'paper1'),(paper,'paper2'),(sweep,),(bits,),(horse,),(goat_img,'stand','goat_stand'),(goat_img,'leap','goat_leap')]+[(digit,(ch,f'a{ch}',COB*1.08,NAVY*1.15)) for ch in '026']+[(digit,(ch,f'b{ch}',YEL,hx('E4571E'))) for ch in '027']+[(letter,(i,ch)) for i,ch in enumerate(TEXT.replace(' ',''))]
def run(j): j[0](*j[1:])
if __name__=='__main__':
    J=[j for j in JOBS if len(sys.argv)<2 or j[0].__name__ in sys.argv[1:]]
    with Pool(4) as p: p.map(run,J,1)
    if len(sys.argv)<2 or 'morph' in sys.argv: morph()                # needs goat_leap.png
