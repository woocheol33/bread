"""F5, the show, and the slide coming apart in space while it plays: every picture on its own level, each on its own path.   hero.py out.mp4 [second,...]"""
import os, sys, math, json, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','2027_red_goat_3d','src')); os.environ.setdefault('REC','/nonexistent')
import desk as D; from kit import Player, bez, ease, W, H
FPS=60; sm=D.sm
def init():
    global F,P,C,Z,BIG,SRC,KS
    _a=sys.argv; sys.argv=['x']; import film as M; F,_=M.film(); sys.argv=_a; C=F.cue; P=Player(F,1920); KS=.75; SRC={}
    D.LAMP,D.GLOW,D.KEY=[None]*3; rd=lambda n:D.lin(np.asarray(Image.open(f'{D.DK}/{n}.png').convert('RGB')).astype(np.float32)); D.LAMP=rd('lamp'); D.GLOW=[rd(f'glow{i}') for i in range(3)]; D.KEY=[rd('key0'),rd('key1')]; D.Q=np.array(json.load(open(f'{D.DK}/quad.json')))
    BIG={o for o in F.o if o.w>1900}; Z={}; z=0.                       # levels: a sheet of scenery is a storey, small things lie close together
    for o in F.o:
        n=o.name; z+=1. if o in BIG and '하늘' not in n else 0 if '하늘' in n else .9 if n.startswith('숫자') and n.endswith(('6','7')) else .5 if n in('해','달') else .012 if n.startswith(('적마','적양')) else .006; Z[o]=z
def state(t):
    'what the slide show shows at t, back to front: object, centre, scale, turn, opacity, the path it is on'
    L=[]
    for o in F.o:
        E=P.ev[o]; v=next((e['kind']=='out' for e in E if e['kind'] in('in','out','pop','blink')),True); al=1.; z=1.; r=0.; x=y=0.; on=None
        for e in E:
            if t<e['t']: break
            n=e.get('n',1); per=e['d']*(2 if e.get('rev') else 1); u=(t-e['t'])/per if per else 1; live=n=='inf' or u<n; u=(u%1 if live else 1); k=e['kind']
            if k=='in': v=True; al=u if e['d'] else 1
            elif k=='out': al=1-u; v=v and u<1
            elif k=='blink': v=live; al=1.
            elif k=='pop': v=True; al=1; z=np.interp(u,[0,.6,.82,1],[e['start'],e['over'],.96,1])
            elif k=='scale': z*=1+(e['k']-1)*ease(u,e['acc'],e['dec'])
            elif k=='rot': r+=e['deg']*u
            else: x,y=bez(e['pts'],ease(u,e['acc'],e['dec'])); on=(e,u) if live and np.ptp(np.array(e['pts']),axis=0).max()>40 else None
        if v and al>.01 and z>.01: L.append((o,o.x+o.w/2+x,o.y+o.h/2+y,z,r,al,on))
    sk=max([i for i,q in enumerate(L) if '하늘' in q[0].name and q[5]>.98] or [0]); return L[sk:]
def src(o):
    if o not in SRC: SRC[o]=Image.open(os.path.join(F.A,o.f)).convert('RGBA').resize((max(2,round(o.w*KS)),max(2,round(o.h*KS))),Image.LANCZOS)
    return SRC[o]
yy,xx=np.mgrid[0:1080,0:1920]
def backdrop(c0,c1): r=np.hypot((xx-960)/1250,(yy-600)/800)[...,None]; q=np.clip(1-r,0,1)**1.3; return Image.fromarray((np.array(c0)*(1-q)+np.array(c1)*q+np.random.RandomState(3).randn(1080,1920,1)*1.1).clip(0,255).astype(np.uint8)).convert('RGBA')
BACK={}
def space(t,e,turn):
    'the same instant with the levels pulled apart by e (0 = the flat slide)'
    L=state(t); dawn='새벽' in L[0][0].name; z0=Z[L[0][0]]; th=math.radians(turn*e); S=1-.455*e; q=1-.44*e; HH=88*e; cs,sn=math.cos(th),math.sin(th); cx,cy=960+15*e,540+205*e
    M=np.array([[cs*S,-sn*S],[sn*S*q,cs*S*q]]); pr=lambda x,y,z:(cx+M[0,0]*(x-960)+M[0,1]*(y-540),cy+M[1,0]*(x-960)+M[1,1]*(y-540)-z*HH)
    if dawn not in BACK: BACK[dawn]=backdrop((16,6,12),(120,44,40)) if dawn else backdrop((5,6,14),(38,42,92))
    im=BACK[dawn].copy(); d=ImageDraw.Draw(im,'RGBA')
    if e>.02:                                                            # the slide itself: a white card with an edge and a shadow
        sh=Image.new('L',(480,270)); ImageDraw.Draw(sh).polygon([tuple(c/4 for c in pr(x,y,-.9)) for x,y in ((0,0),(W,0),(W,H),(0,H))],fill=int(190*e)); im.paste((0,0,0,255),(0,0),sh.filter(ImageFilter.GaussianBlur(13)).resize((1920,1080)))
        for g in range(10,0,-1): d.polygon([pr(x,y,-.022*g) for x,y in ((-14,-14),(W+14,-14),(W+14,H+14),(-14,H+14))],fill=(188,190,200,255) if g>1 else (250,250,252,255))
    fr=sm((e-.25)/.5); last=None; tot=0
    for o,x,y,zz,r,al,on in L:
        s=src(o); z=Z[o]-z0; w,h=o.w*zz,o.h*zz; x0,y0,x1,y1=x-w/2,y-h/2,x+w/2,y+h/2; big=o in BIG; c0=(x0,y0,x1,y1)
        if big and not o.f.startswith('rays'): x0,x1,y0,y1=max(x0,0),min(x1,W),max(y0,-200),min(y1,H+(0 if '하늘' in o.name else 0))
        elif o.f.startswith('rays'): x0,x1,y0,y1=0,W,0,H
        if x1-x0<1 or y1-y0<1: continue
        C4=[pr(a,b,z) for a,b in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; X=[c[0] for c in C4]; Y=[c[1] for c in C4]; bx0,by0,bx1,by1=max(0,math.floor(min(X))),max(0,math.floor(min(Y))),min(1920,math.ceil(max(X))),min(1080,math.ceil(max(Y)))
        if bx1<=bx0 or by1<=by0: continue
        if abs(r)>.05 and (big or o.f.startswith('rays')): s=s.rotate(-r,Image.BILINEAR); 
        # output pixel -> slide -> picture pixel
        I=np.linalg.inv(M); kx,ky=s.width/w,s.height/h; ox,oy=bx0+.5-cx,by0+.5-cy+z*HH; ax=I[0,0]*ox+I[0,1]*oy+960-(x-w/2); ay=I[1,0]*ox+I[1,1]*oy+540-(y-h/2)
        g=s.transform((bx1-bx0,by1-by0),Image.AFFINE,(I[0,0]*kx,I[0,1]*kx,ax*kx,I[1,0]*ky,I[1,1]*ky,ay*ky),Image.BICUBIC if not big else Image.BILINEAR)
        if c0!=(x0,y0,x1,y1): m=Image.new('L',g.size); ImageDraw.Draw(m).polygon([(a-bx0,b-by0) for a,b in C4],fill=255); g.putalpha(Image.fromarray((np.asarray(g.getchannel('A')).astype(np.uint16)*np.asarray(m)//255).astype(np.uint8)))
        if al<1: g.putalpha(g.getchannel('A').point(lambda v:int(v*al)))
        if fr>.02 and on and not big:                                    # the path it is travelling on
            pts=[pr(o.x+o.w/2+p[0],o.y+o.h/2+p[1],z) for p in (bez(on[0]['pts'],v) for v in np.linspace(0,1,18))]; d.line(pts,fill=(255,236,190,int(120*fr)),width=2); a=pts[-1]; d.ellipse([a[0]-4,a[1]-4,a[0]+4,a[1]+4],fill=(255,120,80,int(230*fr)))
        im.alpha_composite(g,(bx0,by0))
        if fr>.02:
            tot+=1; col=(255,255,255,int((150 if big else 205)*fr)); d.line(C4+[C4[0]],fill=col,width=2)
            if min(w,h)>34:
                for a,b in C4: d.rectangle([a-4,b-4,a+4,b+4],fill=(255,255,255,int(255*fr)),outline=(70,74,90,int(200*fr)))
    return im.convert('RGB')
TK=.58
def tilt(t):
    a=sm((t-2.55)/.75)*(1-sm((t-4.55)/.42)); b=sm((t-C['TF']-.10)/.34)*(1-sm((t-7.15)/.6)); return a,b
def plan():
    J=[('k',i/FPS) for i in range(int(TK*FPS))]; t=.12; f=C['TF']
    while t<13.2: v=1.25 if .9<t<2.6 else .72 if 2.6<=t<4.6 else 1. if t<f-.10 else .34 if t<f+.75 else .62 if t<7.1 else 1.05; J.append(('f',t)); t+=v/FPS
    return J
def cues(J,out):
    Fm=[(i/FPS,t) for i,(m,t) in enumerate(J) if m=='f']; at=lambda x:float(np.interp(x,[a[1] for a in Fm],[a[0] for a in Fm])); h=[]; c=C['TC']-.9
    while c<C['TX']-.05:
        for d,g in ((.0,.30),(.09,.24),(.19,.34)): h.append([at(c+d),g*min(1,.25+(c-C['TC']+1)*.7),-.5+.5*min(1,max(0,(c-1)/1.2))])
        c+=.5
    json.dump(dict(len=len(J)/FPS,clicks=[],ticks=[],f5=.2,show=TK,change=at(C['TF']),hooves=h,**{k:[at(x) for x in C[k]] for k in('digits','lands','letters')},rush=[at(2.55),at(4.55),at(7.1)]),open(out,'w'))
def make(a):
    m,t=a
    if m=='k':
        p=sm((t-.17)/.045)*(1-sm((t-.38)/.07)); L=(D.KEY[0]*(1-p)+D.KEY[1]*p)*(1+.25*p)*sm(t/.08+.3); im=Image.fromarray((np.clip(L,0,1)**(1/2.2)*255).astype(np.uint8)); z=1.06+.12*sm(t/TK)+.04*p; w,h=1920/z,1080/z; y=min(560-h/2,1080-h); return im.resize((1920,1080),Image.BICUBIC,(960-w/2,y,960+w/2,y+h))
    a_,b_=tilt(t); e=max(a_,b_)
    if e>.002: turn=(-20-9*(t-2.55)/2.) if a_>=b_ else (18+10*(t-5.4)/1.8); im=space(t,e,turn)
    else: im=P.frame(t)
    d=max(0,t-C['TF']); k=math.exp(-d*9)*(t>=C['TF'])
    if k>.01: z=1+.06*k; w,h=1920/z,1080/z; x=min(max(960-w/2+13*k*math.sin(d*70),0),1920-w); y=min(max(540-h/2+10*k*math.cos(d*83),0),1080-h); im=im.resize((1920,1080),Image.BICUBIC,(x,y,x+w,y+h))
    o=sm((t-10.9)/1.5); return D.room(im,1.02,glow=1.75,fill=1-o) if o>0 else im
def _b(a): return make(a).tobytes()
if __name__=='__main__':
    out=sys.argv[1]; init(); J=plan(); cues(J,out+'.json'); print('seconds',len(J)/FPS,flush=True)
    if len(sys.argv)>2:
        T=[float(s) for s in sys.argv[2].split(',')]; c=3; w=Image.new('RGB',(800*c,450*math.ceil(len(T)/c))); [w.paste(make(('f',s)).resize((800,450),Image.LANCZOS),(i%c*800,i//c*450)) for i,s in enumerate(T)]; w.save(out,quality=93); sys.exit()
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with Pool(4) as q:
        for b in q.imap(_b,J,4): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print('DONE',flush=True)
