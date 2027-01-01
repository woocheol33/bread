"""Play the deck's timeline into an MP4 (a simulation, not PowerPoint). Usage: preview.py out.mp4 regular.ttf bold.ttf [fps] [still_dir]"""
import sys, os, subprocess, numpy as np, build_deck as B
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
K=2/3; W,H=1280,720; out,REG,BOLD=sys.argv[1:4]; FPS=int(sys.argv[4]) if len(sys.argv)>4 else 30
S=B.deck(); END=[1.6,1.6,.1,1.4,4.0]
@lru_cache(None)
def base(si,i):
    o=S[si].o[i]
    if o.kind=='pic': return Image.open(os.path.join(B.A,o.k['file'])).convert('RGBA').resize((max(1,round(o.w*K)),max(1,round(o.h*K))),Image.LANCZOS)
    im=Image.new('RGBA',(round(o.w*K),round(o.h*K))); d=ImageDraw.Draw(im); f=ImageFont.truetype(BOLD if o.k['bold'] else REG,round(o.k['size']*2*K)); c=o.k['align']=='c'
    d.text((im.width/2 if c else 0,im.height/2),o.k['text'],font=f,fill='#'+o.k['color'],anchor='mm' if c else 'lm'); return im
def ease(u,a,d):
    if a+d<=0: return u
    v=1/(1-a/2-d/2)
    if u<a: return v*u*u/(2*a)
    if u<=1-d: return v*(u-a/2)
    return 1-v*(1-u)**2/(2*d)
def frame(a):
    si,t=a; s=S[si]; starts=CL[si]; st={}
    for g,t0 in zip(s.fx,starts):
        for e in sorted(g,key=lambda e:e['t']):
            i=IDX[si][id(e['o'])]; q=st.setdefault(i,dict(v=None,a=1,x=0,y=0,sx=1,sy=1,r=0)); u=(t-t0-e['t'])/e['d']; k=e['kind']
            if k in('fade_in','stamp') and q['v'] is None: q['v']=False
            if u<0: continue
            if e.get('repeat'): u%=1
            u=min(u,1)
            if k=='fade_in': q['v']=True; q['a']=u
            elif k=='fade_out': q['a']=1-u
            elif k=='stamp': q['v']=True; z=e['k']+(1-e['k'])*u; q['zs']=z
            elif k=='rot': q['r']+=e['deg']*u
            else:
                w=ease(u,e['acc'],e['dec'])
                if k=='scale': q['sx']*=1+(e['sx']-1)*w; q['sy']*=1+(e['sy']-1)*w
                else:
                    p=np.array(e['pts']); m=1-w; q['x'],q['y']=m**3*p[0]+3*m*m*w*p[1]+3*m*w*w*p[2]+w**3*p[3]
    F=Image.new('RGBA',(W,H),(8,8,20,255))
    for i,o in enumerate(s.o):
        q=st.get(i)
        if q and (q['v'] is False or q['a']<=0): continue
        im=base(si,i); cx,cy=(o.x+o.w/2)*K,(o.y+o.h/2)*K
        if q:
            z=q.get('zs',1); sx,sy=q['sx']*z,q['sy']*z; cx+=q['x']*W; cy+=q['y']*H
            if abs(sx-1)+abs(sy-1)>1e-3:
                nw,nh=max(1,o.w*K*sx),max(1,o.h*K*sy); l,tp=cx-nw/2,cy-nh/2; x0,y0,x1,y1=max(0,l),max(0,tp),min(W,l+nw),min(H,tp+nh)
                if x1-x0<1 or y1-y0<1: continue
                f=(im.width/nw,im.height/nh); im=im.resize((round(x1-x0),round(y1-y0)),Image.BILINEAR,((x0-l)*f[0],(y0-tp)*f[1],min(im.width,(x1-l)*f[0]),min(im.height,(y1-tp)*f[1]))); cx,cy=(x0+x1)/2,(y0+y1)/2
            if abs(q['r'])>.05: im=im.rotate(-q['r'],Image.BICUBIC,expand=True)
            if q['a']<1: im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v,a=q['a']:int(v*a)))
        x,y=round(cx-im.width/2),round(cy-im.height/2)
        if x>=W or y>=H or x+im.width<=0 or y+im.height<=0: continue
        F.alpha_composite(im,(max(x,0),max(y,0)),(max(-x,0),max(-y,0)))
    return F.convert('RGB')
IDX=[{id(o):i for i,o in enumerate(s.o)} for s in S]; CL=[]; LEN=[]
for s,e in zip(S,END):
    t=0; c=[]
    for g in s.fx: c.append(t); t+=max(x['t']+x['d'] for x in g if not x.get('repeat'))+.35
    CL.append(c); LEN.append(t+e)
TR=.7
def job(a):
    si,n=a; t=n/FPS; f=frame((si,max(0,t-TR)))
    if t<TR: p=frame((si-1,LEN[si-1])) if si else Image.new('RGB',(W,H)); f=Image.blend(p,f,t/TR)
    return f.tobytes()
if __name__=='__main__':
    J=[(i,n) for i in range(len(S)) for n in range(int((LEN[i]+TR)*FPS))]; print('seconds',len(J)/FPS)
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(job,J,8): ff.stdin.write(b)
    ff.stdin.close(); ff.wait()
