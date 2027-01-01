"""The deck on a monitor at night: the editor, F5, the show. The screen lights the room.   desk.py out.mp4 [second,...]"""
import sys, math, json, os, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
DK=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','desk'); FPS=60; TC=5.33; sm=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u))); lin=lambda a:(a/255.)**2.2

"""This version shows screen recordings: REC/e%05d.jpg (the editor, 30 fps) and REC/s%05d.jpg (the slide show, 120 per second of the show)."""
REC=os.environ['REC']
def init():
    global LAMP,GLOW,KEY,Q,NE,NS
    import glob
    rd=lambda n:lin(np.asarray(Image.open(f'{DK}/{n}.png').convert('RGB')).astype(np.float32)); LAMP=rd('lamp'); GLOW=[rd(f'glow{i}') for i in range(3)]; KEY=[rd('key0'),rd('key1')]; Q=np.array(json.load(open(f'{DK}/quad.json'))); NE,NS=len(glob.glob(REC+'/e*.jpg')),len(glob.glob(REC+'/s*.jpg'))
pic=lambda k,i,n:Image.open(f'{REC}/{k}{min(n,max(1,int(i)+1)):05d}.jpg').convert('RGB')
def persp(src,dst):
    A=[];b=[]
    for (x,y),(u,v) in zip(dst,src): A+= [[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; b+=[u,v]
    return np.linalg.solve(np.array(A,float),np.array(b,float))
NOISE=np.random.RandomState(2).randn(1080,1920,1).astype(np.float32)
def room(scr,z,dx=0,dy=0,lamp=1.,aim=(.5,.5),glow=1.25):
    'z: how far we have moved in on the monitor'
    c=(Q[0]*(1-aim[0])+Q[1]*aim[0])*(1-aim[1])+(Q[3]*(1-aim[0])+Q[2]*aim[0])*aim[1]; tx,ty=960+(c[0]-960)*min(1,(z-1)*2.2),540+(c[1]-540)*min(1,(z-1)*2.2); w,h=1920/z,1080/z; x0=min(max(tx-w/2+dx,0),1920-w); y0=min(max(ty-h/2+dy,0),1080-h)
    a=lin(np.asarray(scr.resize((96,54),Image.BOX)).astype(np.float32)); col=[a[:,i*32:(i+1)*32].mean((0,1)) for i in range(3)]; L=LAMP*lamp+sum(g*c_ for g,c_ in zip(GLOW,col))*glow
    q0=[tuple(p) for p in Q]; m0=Image.new('L',(1920,1080)); ImageDraw.Draw(m0).polygon(q0,fill=255); m0=np.asarray(m0)[...,None]>0; L=np.where(m0,LAMP*lamp,L); out=Image.fromarray((np.clip(L,0,1)**(1/2.2)*255).astype(np.uint8)).resize((1920,1080),Image.BICUBIC,(x0,y0,x0+w,y0+h)); q=(Q-[x0,y0])*z; sw=min(1920,int(np.hypot(*(q[1]-q[0]))*1.0)); s=scr.resize((sw,round(sw*9/16)),Image.LANCZOS); k=persp([(0,0),(s.width,0),(s.width,s.height),(0,s.height)],q); wr=s.transform((1920,1080),Image.PERSPECTIVE,k,Image.BICUBIC); m=Image.new('L',s.size,255).transform((1920,1080),Image.PERSPECTIVE,k,Image.BILINEAR)
    O=lin(np.asarray(out).astype(np.float32)); S=lin(np.asarray(wr).astype(np.float32)); M=np.asarray(m).astype(np.float32)[...,None]/255; O=O*(1-M)+(S*.90+O*.8)*M; sm_=Image.fromarray((np.clip(S*M,0,1)**(1/2.2)*255).astype(np.uint8)).resize((240,135),Image.BOX).filter(ImageFilter.GaussianBlur(7)).resize((1920,1080),Image.BICUBIC); O=O+lin(np.asarray(sm_).astype(np.float32))*.10
    Y,X=np.mgrid[0:1080,0:1920]; vg=1-.32*np.clip(np.hypot((X-960)/1100,(Y-540)/720)-.45,0,1)[...,None]; return Image.fromarray(((np.clip(O*vg,0,1)**(1/2.2))*255+NOISE*1.4).clip(0,255).astype(np.uint8))
ES=json.load(open(REC+'/../lo/edit.json')) if os.path.exists(REC+'/../lo/edit.json') else []; EO=float(os.environ.get('EOFF','.7'))   # what was done in the editor and when
TE=(ES[-1][1]-ES[0][1]-.1) if ES else 8.; TK,EV=.80,1.38; E0=EO+(ES[0][1] if ES else 0)
def plan():
    J=[('e',i*EV/FPS) for i in range(int(TE/EV*FPS))]+[('k',i/FPS) for i in range(int(TK*FPS))]; t=0.
    while t<13.75: v=1.25 if .9<t<4.2 else 1.0 if t<TC-.10 else .42 if t<TC+.26 else 1.0; J.append(('f',t)); t+=v/FPS
    return J
def cues(J,out):
    'the same timeline, for the sound'
    import anatomy as N
    F=[(i/FPS,t) for i,(m,t) in enumerate(J) if m=='f']; at=lambda x:float(np.interp(x,[f[1] for f in F],[f[0] for f in F])); D=json.load(open(REC+'/../lo/film.json')); k0=TE/EV+.33; e0=ES[0][1]; h=[]
    c=D['TC']-.9
    while c<D['TX']-.05:
        for d,g in ((.0,.30),(.09,.24),(.19,.34)): h.append([at(c+d),g*min(1,.25+(c-D['TC']+1)*.7),-.5+.5*min(1,max(0,(c-1)/1.2))])
        c+=.5
    json.dump(dict(len=len(J)/FPS,clicks=[(t-e0)/EV for n,t in ES if n=='click'],ticks=[(t-e0)/EV for n,t in ES if n in('tab','scroll')],f5=k0,show=F[0][0],change=at(D['TF']),hooves=h,digits=[at(x) for x in D['digits']],lands=[at(x) for x in D['lands']],letters=[at(x) for x in D['letters']]),open(out,'w'))
CUTS=json.load(open(REC+'/../lo/cuts.json')) if os.path.exists(REC+'/../lo/cuts.json') else []
def clean(t):
    'the recorder can catch a picture change half done: hold the last finished one for that instant'
    import bisect
    i=bisect.bisect_right(CUTS,t)-1; return CUTS[i]-.004 if i>=0 and t-CUTS[i]<.0165 else t
def make(a):
    m,t=a
    if m=='e':                                               # a dark room, the screen; in to the list while it is used; out again for the run through every picture
        C=[x[1]-ES[0][1] for x in ES if x[0]=='click']; u=sm((t-C[0]+.75)/.8)*(1-sm((t-C[1]-.35)/.7)); w=1-sm(t/.5); im=room(pic('e',(E0+t)*30,NE),1.10+.10*sm(t/2.2)+.62*u+.16*sm((t-C[2])/1.6),aim=(.5+.235*u,.5-.10*u)); return Image.blend(im,Image.new('RGB',im.size),w) if w>0 else im
    if m=='k':
        p=sm((t-.30)/.05)*(1-sm((t-.52)/.08)); L=(KEY[0]*(1-p)+KEY[1]*p)*(1+.25*p); im=Image.fromarray((np.clip(L,0,1)**(1/2.2)*255).astype(np.uint8)); z=1.04+.10*sm(t/TK)+.03*p; w,h=1920/z,1080/z; return im.resize((1920,1080),Image.BICUBIC,(960-w/2,560-h/2,960+w/2,560+h/2) if 560+h/2<=1080 else (960-w/2,1080-h,960+w/2,1080))
    d=max(0,t-TC); k=math.exp(-d*9)*(t>=TC); z=1.04+.12*sm(t/3.5)+.34*sm((t-4.0)/1.25)-.26*sm((t-6.6)/3.4)-.24*sm((t-10.6)/2.6)+.05*k; im=room(pic('s',clean(t)*120,NS),z,10*k*math.sin(d*70),8*k*math.cos(d*83),1+.8*k,glow=1.25+1.9*k+.35*sm((t-TC)/2)); return im
def _b(a): return make(a).tobytes()
if __name__=='__main__':
    out=sys.argv[1]; init(); J=plan(); cues(J,out+'.json'); print('seconds',len(J)/FPS,flush=True)
    if len(sys.argv)>2:
        S=[float(s) for s in sys.argv[2].split(',')]; c=min(3,len(S)); w=Image.new('RGB',(800*c,450*math.ceil(len(S)/c))); [w.paste(make(J[min(len(J)-1,int(s*FPS))]).resize((800,450),Image.LANCZOS),(i%c*800,i//c*450)) for i,s in enumerate(S)]; w.save(out,quality=93); sys.exit()
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with Pool(4) as q:
        for b in q.imap(_b,J,4): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print('DONE',flush=True)
