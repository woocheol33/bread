"""The deck on a monitor at night: objects are picked one by one, F5, the show. The screen lights the room.
desk.py deck.pptx out.mp4 [second,second,...]        everything on the screen is read from the .pptx"""
import sys, math, json, os, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
import anatomy as N, reel as R, reel_edit as E
from kit import bez, ease, W, H, Player
E.VW,E.VH=1920,1080; DK=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','desk'); FPS=60; TC=5.33; sm=R.sm; lin=lambda a:(a/255.)**2.2
BW=2760; C0=(960,545)
HERO=[('n7_7','숫자 7',(0,1)),('w2','글자 복',(1,0)),('pine','소나무',(1,1)),('bit','종이 조각',(0,0))]
def init(p):
    global LAMP,GLOW,KEY,Q,HS,FILM
    E.init(p); FILM=Player(N.F,1600); rd=lambda n:lin(np.asarray(Image.open(f'{DK}/{n}.png').convert('RGB')).astype(np.float32)); LAMP=rd('lamp'); GLOW=[rd(f'glow{i}') for i in range(3)]; KEY=[rd('key0'),rd('key1')]; Q=np.array(json.load(open(f'{DK}/quad.json')))
    by={}; [by.setdefault(o.name,o) for o in N.F.o if E.FIRST.get(id(o))]; big=[o for o in N.F.o if o.name=='터지는 종이' or o.name=='종이 조각']; big=max((o for o in big if id(o) in E.FIRST and -300<o.y<1300 and -400<o.x<2200 and not(0<o.x<1700 and 0<o.y<900)),key=lambda o:o.w)
    HS=[by['숫자 7'],by['글자 복'],by['글자 새'],big]
def board(s,bw):
    h=bw*1080/1920; x0,y0=E.BOARD.info['o']; L=((C0[0]-bw/2-x0)*E.BK,(C0[1]-h/2-y0)*E.BK); return E.BOARD.resize((1920,1080),Image.BICUBIC,(L[0],L[1],L[0]+bw*E.BK,L[1]+h*E.BK))
T1,HD,T2=.45,.72,.45+.72*4; T3=T2+1.35                      # heroes one at a time, then all of them
def edit(s):
    bw=BW-260*sm(s/T3); im=board(s,bw); k=1920/bw; h=bw*1080/1920; T=lambda x,y:((x-C0[0]+bw/2)*k,(y-C0[1]+h/2)*k); lay=Image.new('RGBA',im.size); q=ImageDraw.Draw(lay)
    if s<T2:
        j=int((s-T1)//HD)
        for i in range(max(0,min(j,3))+1 if s>=T1 else 0):    # the ones already done keep their handles
            o=HS[i]; e=E.FIRST[id(o)]; u=(s-T1-i*HD)/HD; c=(o.x+o.w/2,o.y+o.h/2); cur=i==j
            P=[T(c[0]+z[0],c[1]+z[1]) for z in (bez(e['pts'],g) for g in np.linspace(0,1,40))]
            if cur:
                a=sm(u/.12); q.rectangle([0,0,1920,1080],fill=(236,237,241,int(150*a*(1-sm((u-.9)/.1))))); im.paste(lay,(0,0),lay); lay=Image.new('RGBA',im.size); q=ImageDraw.Draw(lay)
                mv=sm((u-.42)/.45); off=bez(e['pts'],mv) if u>.42 else np.zeros(2); pic=Image.open(N.F.A+'/'+o.f).convert('RGBA'); pic=pic.resize((max(1,round(o.w*k)),max(1,round(o.h*k))),Image.LANCZOS)
                gh=pic.copy(); gh.putalpha(gh.getchannel('A').point(lambda v:int(v*.35))); x,y=T(o.x,o.y); lay.alpha_composite(gh,(max(0,round(x)),max(0,round(y)))) if u>.42 else None
                n=max(2,int(40*sm((u-.14)/.26))); 
                if u>.14: E.dash(q,P[:n],(70,80,112,255),3); E.tri(q,P[0],np.subtract(P[1],P[0]),(40,165,80,255),13)
                if u>.38: E.tri(q,P[-1],np.subtract(P[-1],P[-2]),(222,58,40,255),13)
                x,y=T(o.x+off[0],o.y+off[1]); X,Y=round(x),round(y)
                if X<1920 and Y<1080 and X+pic.width>0 and Y+pic.height>0: lay.alpha_composite(pic,(max(0,X),max(0,Y)),(max(0,-X),max(0,-Y)))
                E.handles(q,[x,y,x+o.w*k,y+o.h*k],a,None,7); s1=f'{E.NO[id(o)]}  이동 경로'; f=N.FB(30); w=q.textlength(s1,font=f)+28; yy=y-56 if y>70 else y+o.h*k+14; xx=min(max(8,x),1910-w); q.rectangle([xx,yy,xx+w,yy+44],fill=(255,255,255,int(255*a)),outline=(208,74,20,int(255*a)),width=3); q.text((xx+w/2,yy+22),s1,font=f,fill=(208,74,20,int(255*a)),anchor='mm')
            else: E.dash(q,P,(112,120,142,170),2); E.handles(q,[*T(o.x,o.y),*T(o.x+o.w,o.y+o.h)],1,E.NO[id(o)],4)
    else:
        n=len(E.OBJ); u=min(1,(s-T2)/(T3-T2-.15)); m=int(n*u**1.6); sel=sorted(range(n),key=lambda i:(i*7919)%n)[:m]
        for r,i in enumerate(sel):
            o=E.OBJ[i]; e=E.FIRST.get(id(o)); c=(o.x+o.w/2,o.y+o.h/2); new=r>m-50
            if o.w<=1900 and e and (i%3==0 or new): P=[T(c[0]+z[0],c[1]+z[1]) for z in (bez(e['pts'],g) for g in np.linspace(0,1,16))]; E.dash(q,P,(112,120,142,185),2); E.tri(q,P[0],np.subtract(P[1],P[0]),(46,160,82,235)); E.tri(q,P[-1],np.subtract(P[-1],P[-2]),(214,60,44,235))
        for r,i in enumerate(sel):
            o=E.OBJ[i]
            if o.w<=1900: E.handles(q,[*T(o.x,o.y),*T(o.x+o.w,o.y+o.h)],1,E.NO.get(id(o)) if (i%2==0 or r>m-50) else None,4)
    im.paste(lay,(0,0),lay); return im
def persp(src,dst):
    A=[];b=[]
    for (x,y),(u,v) in zip(dst,src): A+= [[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; b+=[u,v]
    return np.linalg.solve(np.array(A,float),np.array(b,float))
NOISE=np.random.RandomState(2).randn(1080,1920,1).astype(np.float32)
def room(scr,z,dx=0,dy=0,lamp=1.):
    'z: how far we have moved in on the monitor'
    c=Q.mean(0); tx,ty=960+(c[0]-960)*min(1,(z-1)*1.6),540+(c[1]-540)*min(1,(z-1)*1.6); w,h=1920/z,1080/z; x0=min(max(tx-w/2+dx,0),1920-w); y0=min(max(ty-h/2+dy,0),1080-h)
    a=lin(np.asarray(scr.resize((96,54),Image.BOX)).astype(np.float32)); col=[a[:,i*32:(i+1)*32].mean((0,1)) for i in range(3)]; L=LAMP*lamp+sum(g*c_ for g,c_ in zip(GLOW,col))*1.25
    out=Image.fromarray((np.clip(L,0,1)**(1/2.2)*255).astype(np.uint8)).resize((1920,1080),Image.BICUBIC,(x0,y0,x0+w,y0+h)); q=(Q-[x0,y0])*z; sw=int(np.hypot(*(q[1]-q[0]))*1.0); s=scr.resize((sw,round(sw*9/16)),Image.LANCZOS); k=persp([(0,0),(s.width,0),(s.width,s.height),(0,s.height)],q); wr=s.transform((1920,1080),Image.PERSPECTIVE,k,Image.BICUBIC); m=Image.new('L',s.size,255).transform((1920,1080),Image.PERSPECTIVE,k,Image.BILINEAR)
    O=lin(np.asarray(out).astype(np.float32)); S=lin(np.asarray(wr).astype(np.float32)); M=np.asarray(m).astype(np.float32)[...,None]/255; O=O*(1-M)+(S*.96+O*.5)*M; sm_=Image.fromarray((np.clip(S*M,0,1)**(1/2.2)*255).astype(np.uint8)).resize((240,135),Image.BOX).filter(ImageFilter.GaussianBlur(7)).resize((1920,1080),Image.BICUBIC); O=O+lin(np.asarray(sm_).astype(np.float32))*.16
    Y,X=np.mgrid[0:1080,0:1920]; vg=1-.32*np.clip(np.hypot((X-960)/1100,(Y-540)/720)-.45,0,1)[...,None]; return Image.fromarray(((np.clip(O*vg,0,1)**(1/2.2))*255+NOISE*1.4).clip(0,255).astype(np.uint8))
TE,TK=T3+.12,.82                                            # end of the edit view, length of the key shot
def plan():
    J=[('e',i/FPS) for i in range(int(TE*FPS))]+[('k',i/FPS) for i in range(int(TK*FPS))]; t=0.
    while t<12.45: v=1.35 if .9<t<4.2 else 1.0 if t<TC-.08 else .45 if t<TC+.22 else 1.0; J.append(('f',t)); t+=v/FPS
    return J
def make(a):
    m,t=a
    if m=='e': return room(edit(t),1.0+.42*sm((t-.1)/2.2)-.10*sm((t-T2)/1.2))
    if m=='k':
        p=sm((t-.30)/.05)*(1-sm((t-.52)/.08)); L=KEY[0]*(1-p)+KEY[1]*p; L=L*(1+.25*p); im=Image.fromarray((np.clip(L,0,1)**(1/2.2)*255).astype(np.uint8)); z=1.04+.10*sm(t/TK)+.03*p; w,h=1920/z,1080/z; c=(960,560); return im.resize((1920,1080),Image.BICUBIC,(c[0]-w/2,c[1]-h/2,c[0]+w/2,c[1]+h/2))
    f=FILM.frame(t); b=1-sm(t/.25); f=Image.blend(f,Image.new('RGB',f.size),b) if b>0 else f; d=max(0,t-TC); k=math.exp(-d*9)*(t>=TC); z=1.06+.14*sm(t/3.5)+.36*sm((t-4.0)/1.25)-.34*sm((t-6.6)/3.6)+.05*k; return room(f,z,9*k*math.sin(d*70),7*k*math.cos(d*83))
def _b(a): return make(a).tobytes()
if __name__=='__main__':
    p,out=sys.argv[1:3]; init(p); J=plan(); print('seconds',len(J)/FPS,flush=True)
    if len(sys.argv)>3:
        S=[float(s) for s in sys.argv[3].split(',')]; c=min(3,len(S)); w=Image.new('RGB',(800*c,450*math.ceil(len(S)/c))); [w.paste(make(J[min(len(J)-1,int(s*FPS))]).resize((800,450),Image.LANCZOS),(i%c*800,i//c*450)) for i,s in enumerate(S)]; w.save(out,quality=93); sys.exit()
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with Pool(4) as q:
        for b in q.imap(_b,J,4): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print('DONE',flush=True)
