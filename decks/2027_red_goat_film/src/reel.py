"""Vertical clip with no words: the run, the change, its motion paths for a moment, then the finished picture over its skeleton.
reel.py deck.pptx out.mp4 [still,seconds,...]"""
import sys, math, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
import anatomy as N
from kit import Player, bez, W, H
VW,VH,FPS=1080,1920,60; TC=5.33
def init(p):
    global BIG,MID
    N.init(p,''); BIG=Player(N.F,2200); MID=Player(N.F,1296); N.PL=MID
rgb=lambda c:tuple(int(c[i:i+2],16) for i in (0,2,4)); sm=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)))
def wires(im,t,k,a,lw):
    lay=Image.new('RGBA',im.size); q=ImageDraw.Draw(lay); seen=set()
    for e in N.EV:
        if e['t']>t: break
        if t>=e['t']+max(.14,e['d']*(1 if e.get('n',1)=='inf' else e.get('n',1))) and e.get('n',1)!='inf': continue
        o=e['o']; c=rgb(N.KO[N.key(e)][1])
        if o.w>1900: continue
        x,y=N.where(o,t)
        if e['kind']=='path': P=[((o.x+o.w/2+z[0])*k,(o.y+o.h/2+z[1])*k) for z in (bez(e['pts'],w) for w in np.linspace(0,1,26))]; q.line(P,fill=c+(int(200*a),),width=lw)
        if id(o) not in seen: seen.add(id(o)); q.rectangle([(o.x+x)*k,(o.y+y)*k,(o.x+o.w+x)*k,(o.y+o.h+y)*k],outline=(255,255,255,int(215*a)) if e['kind']=='path' else c+(int(235*a),),width=lw)
    im.paste(lay,(0,0),lay); return im
def shot(t,width,wa,dy=0):
    'width = how many slide pixels fill the phone'
    f=BIG.frame(t); k=f.width/W
    if wa>0: f=Image.blend(f,Image.new('RGB',f.size,(8,10,18)),.5*wa); f=wires(f,t,k,wa,3)
    w=min(width,1e9)*k; cx=f.width*.505; h=w*VH/VW; y0=f.height/2-h/2+dy*k
    if h<=f.height: return f.resize((VW,VH),Image.BICUBIC,(cx-w/2,max(0,min(f.height-h,y0)),cx+w/2,max(0,min(f.height-h,y0))+h))
    hh=round(f.height*VW/w); g=f.resize((VW,hh),Image.BICUBIC,(cx-w/2,0,cx+w/2,f.height)); z=f.height*VW/VH; bg=f.resize((VW//6,VH//6),Image.BILINEAR,(cx-z/2,0,cx+z/2,f.height)).filter(ImageFilter.GaussianBlur(9)).resize((VW,VH)); bg=Image.blend(bg,Image.new('RGB',bg.size),.25)
    m=Image.new('L',(VW,hh),255); d=ImageDraw.Draw(m); n=70
    for i in range(n): v=int(255*sm(i/n)); d.line([(0,i),(VW,i)],fill=v); d.line([(0,hh-1-i),(VW,hh-1-i)],fill=v)
    bg.paste(g,(0,(VH-hh)//2),m); return bg
PW=1620; PHH=round(1080*VW/PW); GAP=22
def pair(t):
    k=MID.w/W; f=MID.frame(t); g=wires(Image.blend(f,Image.new('RGB',f.size,(8,10,18)),.72),t,k,1,2); x=(W-PW)/2*k; b=(x,0,x+PW*k,f.height); im=Image.new('RGB',(VW,VH),(9,10,15)); y=(VH-2*PHH-GAP)//2; im.paste(f.resize((VW,PHH),Image.BICUBIC,b),(0,y)); im.paste(g.resize((VW,PHH),Image.BICUBIC,b),(0,y+PHH+GAP)); return im,y
def plan():
    J=[]; t=1.25
    while t<11.35:
        v=1.55 if t<4.3 else 1.0 if t<TC-.05 else .24 if t<TC+.24 else .9 if t<6.3 else 1.25; J.append(t); t+=v/FPS
    return J+[J[-1]]*int(.5*FPS)
def make(t):
    if t<TC+.62:
        w=1100-50*sm((t-1.25)/3)-443*sm((t-4.35)/.85); wa=sm((t-TC-.03)/.07)*(1-sm((t-TC-.30)/.2)); k=math.exp(-max(0,t-TC)*16)*(t>=TC); return shot(t,w*(1-.12*k),wa)
    im,y=pair(t); u=sm((t-TC-.62)/.34)
    if u<1:
        h=round(VH+(PHH-VH)*u); yy=round(y*u); f=BIG.frame(t); w=f.height*VW/h; cx=f.width*(.505-.005*u); o=Image.new('RGB',(VW,VH),(9,10,15))     # the camera pulls back to the whole slide
        o.paste(im.crop((0,y+PHH,VW,VH)),(0,yy+h)); o.paste(f.resize((VW,h),Image.BICUBIC,(max(0,cx-w/2),0,min(f.width,cx+w/2),f.height)),(0,yy)); return o
    return im
def _b(t): return make(t).tobytes()
if __name__=='__main__':
    p,out=sys.argv[1:3]; init(p); J=plan(); print('seconds',len(J)/FPS)
    if len(sys.argv)>3:
        S=sys.argv[3].split(','); w=Image.new('RGB',(432*len(S),768)); [w.paste(make(float(s)).resize((432,768)),(432*i,0)) for i,s in enumerate(S)]; w.save(out,quality=92); sys.exit()
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{VW}x{VH}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with Pool(4) as q:
        for b in q.imap(_b,J,4): ff.stdin.write(b)
    ff.stdin.close(); ff.wait()
