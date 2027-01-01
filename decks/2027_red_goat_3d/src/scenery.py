"""Cut-paper scenery: seven mountain sheets in two moods, skies, sun, moon, clouds, trees, gold dust (numpy / Pillow)."""
import os, math, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
from multiprocessing import Pool
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets'); hx=lambda s:np.array([int(s[i:i+2],16) for i in (0,2,4)],float)
def fibre(h,w,seed):
    rs=np.random.RandomState(seed); n=rs.randn(h,w); g=ndi.gaussian_filter(n,.7)*1.6+ndi.gaussian_filter(n,(1,5))*2.2+ndi.gaussian_filter(rs.randn(h,w),(4,2))*2.5+ndi.gaussian_filter(rs.randn(h,w),40)*18; return g/g.std()
def paper(m,top,bot,seed,sh=(0,-10),blur=18,dark=.55,rim=None,tex=3.2):
    """a sheet of paper with the coverage m: fibre, a bright cut edge, and a soft shadow thrown on whatever lies behind"""
    h,w=m.shape; t=np.linspace(0,1,h)[:,None,None]; ys=np.nonzero(m.max(1)>.5)[0]; t=np.clip((t*h-ys[0])/(h-ys[0]),0,1); rgb=(hx(top)*(1-t)+hx(bot)*t)*np.ones((1,w,1))+fibre(h,w,seed)[...,None]*tex
    b=ndi.gaussian_filter(m,1.2); gy,gx=np.gradient(b); e=np.clip(gy*3.2+gx*.8,0,1)[...,None]; rgb=rgb*(1-e*.75)+(hx(rim) if rim else 255)*e*.75; d=np.clip(-(gy*2-gx*1),0,1)[...,None]; rgb*=1-d*.35
    s=np.clip(ndi.gaussian_filter(ndi.shift(m,sh,order=0,mode='nearest'),blur)*dark+ndi.gaussian_filter(ndi.shift(m,(sh[0]*.3,sh[1]*.3),order=0,mode='nearest'),4)*.35,0,.8); a=m+(1-m)*s; rgb=(rgb*m[...,None]+np.array([10,6,26])*((1-m)*s)[...,None])/np.maximum(a,1e-4)[...,None]
    return Image.fromarray(np.dstack([rgb,a*255]).clip(0,255).astype('uint8'))
def ridge(w,seed,amp,rough,peaks):
    rs=np.random.RandomState(seed); x=np.arange(w)/w; y=np.zeros(w)
    for k in range(peaks): c=rs.rand()*1.1-.05; s=.05+rs.rand()*.11; h=.35+rs.rand()*.65; u=np.abs(x-c)/s; y=np.maximum(y,h*np.clip(1-u**(.85+.3*rs.rand()),0,1))
    o=sum(np.interp(x*2**k*6,np.arange(0,2**k*6+2),rs.randn(2**k*6+2))*.5**k for k in range(6)); return (y+o*rough)*amp
LAY=[(2150,560,1,330,.05,13),(2350,520,2,300,.06,12),(2600,480,3,270,.07,11),(2900,430,4,240,.07,10),(3300,370,5,190,.08,9),(3800,290,6,120,.10,8)]    # width, height, seed, amp, rough, peaks (far -> near)
NIGHT=[('4A4F8C','6B5E98'),('3A4180','564F8C'),('2C3470','443F7C'),('20285C','332F68'),('161C48','242353'),('0D1130','151640')]
DAWN=[('F6A77E','FFD3A0'),('EE8266','FBB888'),('DE5C4C','F59A70'),('B93A40','E5704F'),('86233A','BD3E40'),('4E1530','7E2238')]
def mountain(a):
    i,mood=a; w,h,seed,amp,ro,pk=LAY[i]; y=h-(amp*.35+ridge(w,seed,amp,ro,pk)+40); y=np.clip(ndi.gaussian_filter1d(y,1.1),24,h-10); m=np.clip(np.arange(h)[:,None]-y[None]+.5,0,1); c=(NIGHT if mood=='n' else DAWN)[i]; snow=None
    img=paper(m,c[0],c[1],seed+(50 if mood=='d' else 0),(-6,-14),20,.5,'FFE0A8' if mood=='d' else 'A9B6F0')
    # snow caps: a second, smaller sheet glued on the summits
    if i<4:
        rs=np.random.RandomState(seed+9); z=np.interp(np.arange(w),np.arange(0,w+30,15),rs.rand(len(np.arange(0,w+30,15)))); line=np.percentile(y,34)+z*46-10; cm=m*np.clip(line[None]-np.arange(h)[:,None]+.5,0,1); cm=ndi.gaussian_filter(cm,1); cap=paper(cm,*(('FFF3E0','FFD9B8') if mood=='d' else ('C9D2F6','96A2DC')),seed+80,(5,-3),5,.5,'FFFFFF',2.2); img.alpha_composite(cap)
    img.save(f'{A}/m{mood}{i}.png')
def sky(mood):
    w,h=1920,1080; y=np.linspace(0,1,h); st=[(0,'0B0F33'),(.45,'25265E'),(.8,'6A4A86'),(1,'A8678E')] if mood=='n' else [(0,'D9503F'),(.35,'F58A58'),(.7,'FFC98A'),(1,'FFE9BE')]; rgb=np.stack([np.interp(y,[a for a,_ in st],[hx(c)[k] for _,c in st]) for k in range(3)],-1)[:,None]*np.ones((1,w,1))+fibre(h,w,7)[...,None]*2.6
    if mood=='d':                                                       # concentric paper rings round the sun
        Y,X=np.mgrid[0:h,0:w]; r=np.hypot(X-960,Y-470); 
        for k,R in enumerate((1120,900,700,520)): q=np.clip((R-r)+.5,0,1)[...,None]; s=(np.exp(-np.clip(r-R,0,None)/26)*(r>R)*.30)[...,None]; rgb=rgb*(1-s)+np.array([120,20,20])*s; rgb=rgb*(1-q*.20)+np.array([255,214+k*8,140+k*18])*q*.20
    Image.fromarray(rgb.clip(0,255).astype('uint8')).save(f'{A}/sky_{mood}.jpg',quality=94)
def disc(r,S=900): Y,X=np.mgrid[0:S,0:S]; return np.clip(r-np.hypot(X-S/2+.5,Y-S/2+.5)+.5,0,1)
def bits():
    s=paper(disc(330),'FFF2C4','FFC65A',3,(10,-10),26,.35,'FFFFFF',2.4); Image.alpha_composite(s,paper(disc(262),'FFF8DC','FFD97E',4,(8,-6),14,.3,'FFFFFF',2)).save(f'{A}/sun.png')
    m=disc(300)*(1-np.roll(np.roll(disc(262),95,1),-52,0)); paper(m,'FFF6DA','E9D6A4',5,(10,-8),18,.5,'FFFFFF',2).resize((450,450),Image.LANCZOS).save(f'{A}/moon.png')
    S=1600; Y,X=np.mgrid[0:S,0:S]; r=np.hypot(X-S/2,Y-S/2)/(S/2); th=np.arctan2(Y-S/2,X-S/2); k=np.clip(np.sin(th*18)*9+.5,0,1)*np.clip(1-r,0,1)**.8*np.clip(r*5,0,1); Image.fromarray(np.dstack([np.full((S,S),255),np.full((S,S),226),np.full((S,S),150),k*120]).astype('uint8')).save(f'{A}/rays.png')
    for v in range(3):
        i=Image.new('L',(900,300)); d=ImageDraw.Draw(i); rs=np.random.RandomState(v+2); d.rounded_rectangle([60,190,840,236],23,fill=255)
        for k in range(6): x=130+k*125+rs.randint(-20,20); q=rs.randint(40,84) if 0<k<5 else 36; d.ellipse([x-q,200-q,x+q,200+q],fill=255)
        d.rectangle([0,237,900,300],fill=0); m=ndi.gaussian_filter(np.array(i)/255.,1.3)
        for c,(a,b) in (('n',('7E86C4','5A5FA4')),('d',('FFF6E4','FFD2AC'))): paper(m,a,b,v+20,(12,-8),14,.45,'FFFFFF',2.4).save(f'{A}/cloud_{c}{v}.png')
    for v in range(3):                                                  # pines: folded tiers
        for c,T in (('n',('1B2A5E','131C48','2A3D7C')),('d',('7C1F38','5A142C','A83246'))):
            im=Image.new('RGBA',(360,560)); n=6
            for k in range(n): t=k/n; y=540-k*78; wd=158*(1-t*.78)*(1+.06*((v+k)%2)); q=Image.new('L',(360,560)); P=[(180,y-150*(1-.25*t))]+[(180+wd*f,y-(10 if j%2 else 0)-26*(1-abs(f))) for j,f in enumerate(np.linspace(1,-1,9))]; ImageDraw.Draw(q).polygon(P,fill=255); im.alpha_composite(paper(ndi.gaussian_filter(np.array(q)/255.,1),T[2],T[0] if k%2 else T[1],k+v*9,(9,-4),9,.6,'FFD9A0' if c=='d' else 'A9B6F0',2.4))
            im.save(f'{A}/pine_{c}{v}.png')
    rs=np.random.RandomState(8)
    for i in range(5):                                                  # slivers of red and gold paper
        q=Image.new('L',(180,180)); a=rs.rand()*3; c,s_=math.cos(a),math.sin(a); L,w=70,[20,34,13,26,42][i]; P=[(-L,0),(-L*.3,-w),(L,-w*.2),(L*.4,w*.8)]; ImageDraw.Draw(q).polygon([(90+x*c-y*s_,90+x*s_+y*c) for x,y in P],fill=255); paper(ndi.gaussian_filter(np.array(q)/255.,.9),*[('E8402A','A81A1C'),('FFD873','D9901E'),('FF7A3C','C43A1C'),('FFF0CC','F2C66A'),('B81A1C','7A0E16')][i],i,(5,-3),5,.4,'FFFFFF',2.4).save(f'{A}/bit{i}.png')
    r=np.hypot(*np.meshgrid((np.arange(120)+.5)/60-1,(np.arange(120)+.5)/60-1)); 
    for i,c in enumerate(('FFD26A','FFF0C0','FF9A4A')): k=np.clip(1-r/.3,0,1)**.5; g=np.clip(1-r,0,1)**2.3*.75; Image.fromarray(np.dstack([hx(c)*(1-k[...,None])+np.array([255,252,240])*k[...,None],np.clip(k+g,0,1)*255]).astype('uint8')).save(f'{A}/gold{i}.png')
    r=np.hypot(*np.meshgrid((np.arange(800)+.5)/400-1,(np.arange(800)+.5)/400-1)); Image.fromarray(np.dstack([np.full(r.shape,255),np.full(r.shape,244),np.full(r.shape,214),np.clip(np.clip(1-r,0,1)**1.1*1.25,0,1)*255]).astype('uint8')).save(f'{A}/flash.png')
    Y,X=np.mgrid[0:240,0:900]; d=np.hypot((X-450)/450,(Y-120)/120); Image.fromarray(np.dstack([np.full(d.shape,16),np.full(d.shape,6),np.full(d.shape,24),np.clip(1-d,0,1)**1.3*150]).astype('uint8')).save(f'{A}/shade.png')
if __name__=='__main__':
    with Pool(2) as p: p.map(mountain,[(i,m) for i in range(6) for m in 'nd']); p.map(sky,'nd')
    bits()
