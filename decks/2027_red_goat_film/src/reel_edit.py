"""Vertical clip that reads as a slide at first sight: the objects of the deck parked on and around the slide, handles, order tags and dashed
motion paths, F5, the show, then show and edit view running together. Positions and effects all come from the .pptx.
reel_edit.py deck.pptx out.mp4 [film seconds or eN for the edit part]"""
import sys, math, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw
import anatomy as N, reel as R
from kit import bez, W, H
VW,VH,FPS,TC=1080,1920,60,5.33; sm=R.sm; GREY=(226,227,231)
def init(p):
    global FIRST,NO,BOARD,BK,OBJ
    R.init(p); NO={}; FIRST={}
    for i,e in enumerate(N.EV): NO.setdefault(id(e['o']),i+1); e['kind']=='path' and FIRST.setdefault(id(e['o']),e)
    # the pasteboard: everything where it rests in the file, also what is parked outside the slide
    BK=.62; x0,y0,x1,y1=-1250,-1400,3200,2500; BOARD=Image.new('RGBA',(int((x1-x0)*BK),int((y1-y0)*BK)),GREY+(255,)); d=ImageDraw.Draw(BOARD)
    for s in range(22,0,-2): d.rectangle([(-x0)*BK-s,(-y0)*BK-s+5,(W-x0)*BK+s,(H-y0)*BK+s+5],fill=tuple(c-int(34*(1-s/22)) for c in GREY)+(255,))
    fb=N.PL; OBJ=[]
    for o in N.F.o:
        from PIL import Image as I
        im=I.open(N.F.A+'/'+o.f).convert('RGBA').resize((max(1,round(o.w*BK)),max(1,round(o.h*BK))),I.BILINEAR); X,Y=round((o.x-x0)*BK),round((o.y-y0)*BK)
        if X+im.width<=0 or Y+im.height<=0 or X>=BOARD.width or Y>=BOARD.height: continue
        BOARD.alpha_composite(im,(max(0,X),max(0,Y)),(max(0,-X),max(0,-Y))); OBJ.append(o)
    BOARD=BOARD.convert('RGB'); BOARD.info['o']=(x0,y0)
def dash(q,P,col,w):
    acc=0; P=[np.array(p,float) for p in P]
    for a,b in zip(P,P[1:]):
        L=np.hypot(*(b-a)); s=0
        while s<L:
            m=min(L,s+(9-acc%16 if acc%16<9 else 16-acc%16)); on=acc%16<9
            if m<=s: m=s+.5
            if on: q.line([tuple(a+(b-a)*s/L),tuple(a+(b-a)*m/L)],fill=col,width=w)
            acc+=m-s; s=m
def tri(q,p,v,col,s=9):
    v=np.array(v,float); n=np.hypot(*v); v=v/n if n>1e-6 else np.array([1.,0]); u=np.array([-v[1],v[0]]); p=np.array(p); q.polygon([tuple(p+v*s),tuple(p-v*s*.7+u*s*.8),tuple(p-v*s*.7-u*s*.8)],fill=col)
def handles(q,b,a,tag=None,size=5):
    x0,y0,x1,y1=b; g=(95,99,112,int(235*a)); q.rectangle(b,outline=g,width=2)
    for x in (x0,(x0+x1)/2,x1):
        for y in (y0,(y0+y1)/2,y1):
            if (x,y)!=((x0+x1)/2,(y0+y1)/2) and (x1-x0>34 or x!=(x0+x1)/2) and (y1-y0>34 or y!=(y0+y1)/2): q.ellipse([x-size,y-size,x+size,y+size],fill=(255,255,255,int(255*a)),outline=g,width=2)
    if tag: f=N.FB(17); s=str(tag); w=q.textlength(s,font=f)+10; q.rectangle([x0-w-4,y0,x0-4,y0+23],fill=(255,255,255,int(255*a)),outline=(196,78,24,int(255*a)),width=2); q.text((x0-w/2-4,y0+11),s,font=f,fill=(196,78,24,int(255*a)),anchor='mm')
EW0,EW1=2500,2150
def edit(s):
    'the opening: s seconds into the edit view'
    w=EW0+(EW1-EW0)*sm(s/2.4); h=w*VH/VW; cx,cy=960,560; x0,y0=BOARD.info['o']; k=VW/w; L=((cx-w/2-x0)*BK,(cy-h/2-y0)*BK); im=BOARD.resize((VW,VH),Image.BICUBIC,(max(0,L[0]),max(0,L[1]),min(BOARD.width,L[0]+w*BK),min(BOARD.height,L[1]+h*BK)))
    lay=Image.new('RGBA',(VW,VH)); q=ImageDraw.Draw(lay); T=lambda x,y:((x-cx+w/2)*k,(y-cy+h/2)*k); n=len(OBJ); u=max(0,(s-.25)/1.55); m=int(n*min(1,u)**1.8)
    sel=sorted(range(n),key=lambda i:(i*7919)%n)[:m]
    for r,i in enumerate(sel):
        o=OBJ[i]; 
        if o.w>1900: continue
        e=FIRST.get(id(o)); c=(o.x+o.w/2,o.y+o.h/2); new=r>m-60
        if e and (i%3==0 or new): P=[T(c[0]+z[0],c[1]+z[1]) for z in (bez(e['pts'],g) for g in np.linspace(0,1,16))]; dash(q,P,(112,120,142,185),2); tri(q,P[0],np.subtract(P[1],P[0]),(46,160,82,235)); tri(q,P[-1],np.subtract(P[-1],P[-2]),(214,60,44,235))
    for r,i in enumerate(sel):
        o=OBJ[i]
        if o.w<=1900: handles(q,[*T(o.x,o.y),*T(o.x+o.w,o.y+o.h)],1,NO.get(id(o)) if (i%2==0 or r>m-40) else None,4)
    im.paste(lay,(0,0),lay); return im
def key(im,s):
    'an F5 key cap, pressed at s=0.34'
    a=sm(s/.14)*(1-sm((s-.58)/.1)); p=sm((s-.28)/.07)*(1-sm((s-.44)/.08)); 
    if a<=0: return im
    lay=Image.new('RGBA',im.size,(12,14,20,int(120*a))); q=ImageDraw.Draw(lay); S=330; x,y=(VW-S)/2,VH/2-S/2+40*(1-a)+26*p; A=int(255*a); q.rounded_rectangle([x-16,VH/2-S/2+30,x+S+16,VH/2+S/2+54],54,fill=(38,41,50,A)); q.rounded_rectangle([x,y-14,x+S,y+S-14],46,fill=(246,247,250,A)); q.rounded_rectangle([x+16,y-4,x+S-16,y+S-44],36,fill=(255,255,255,A),outline=(214,217,225,A),width=3); q.text((x+S/2,y+S/2-26),'F5',font=N.FB(140),fill=(34,38,50,A),anchor='mm'); im=im.copy(); im.paste(lay,(0,0),lay); return im
PW,GAP=1800,24; PHH=round(1080*VW/PW)
def panel(t):
    'the edit view running: same moment, seen as objects'
    M=R.MID; k=M.w/W; f=Image.blend(M.frame(t),Image.new('RGB',(M.w,M.h),(246,246,248)),.58); lay=Image.new('RGBA',f.size); q=ImageDraw.Draw(lay); seen=set()
    for e in N.EV:
        if e['t']>t: break
        n=e.get('n',1)
        if n!='inf' and t>=e['t']+max(.14,e['d']*n): continue
        o=e['o']
        if o.w>1900: continue
        x,y=N.where(o,t)
        if e['kind']=='path': P=[((o.x+o.w/2+z[0])*k,(o.y+o.h/2+z[1])*k) for z in (bez(e['pts'],g) for g in np.linspace(0,1,16))]; dash(q,P,(92,104,136,210),2); tri(q,P[0],np.subtract(P[1],P[0]),(46,160,82,240),8); tri(q,P[-1],np.subtract(P[-1],P[-2]),(214,60,44,240),8)
        seen.add(id(o)) or handles(q,[(o.x+x)*k,(o.y+y)*k,(o.x+o.w+x)*k,(o.y+o.h+y)*k],1,NO[id(o)],4) if id(o) not in seen else None
    f.paste(lay,(0,0),lay); c=(W-PW)/2*k; return f.resize((VW,PHH),Image.BICUBIC,(c,0,c+PW*k,f.height))
def pair(t):
    M=R.MID; k=M.w/W; c=(W-PW)/2*k; im=Image.new('RGB',(VW,VH),GREY); y=372; im.paste(M.frame(t).resize((VW,PHH),Image.BICUBIC,(c,0,c+PW*k,M.h)),(0,y)); im.paste(panel(t),(0,y+PHH+GAP)); return im,y
ED=2.55
def plan():
    J=[('e',i/FPS) for i in range(int(ED*FPS))]; t=1.3
    while t<11.3: v=1.7 if t<4.3 else 1.0 if t<TC-.05 else .42 if t<TC+.2 else .95 if t<6.3 else 1.3; J.append(('f',t)); t+=v/FPS
    return J+[J[-1]]*int(.55*FPS)
def caption(im,a):
    'the words sit on the picture the way people write on a reel'
    m,t=a; L=['이건 다 powerpoint','애니메이션이다'] if m=='e' or t<2.0 else ['(모션그래픽이 없던 시대에는','이렇게 했지)'] if t<7.9 else ['해피 뉴이어']; d=ImageDraw.Draw(im); z=62 if len(L)==2 else 84
    for i,l in enumerate(L): d.text((VW/2,236+(i-(len(L)-1)/2)*z*1.28),l,font=N.FB(z),fill='white',stroke_width=7,stroke_fill=(18,18,24),anchor='mm')
    return im
def make(a): return caption(scene(a).copy(),a)
def scene(a):
    m,t=a
    if m=='e':
        im=key(edit(t),t-1.9); z=sm((t-2.38)/.17); return Image.blend(im,Image.new('RGB',im.size),z) if z>0 else im
    if t<TC+.62:
        w=1100-50*sm((t-1.3)/3)-443*sm((t-4.35)/.85); im=R.shot(t,w,0); z=1-sm((t-1.3)/.35); return Image.blend(im,Image.new('RGB',im.size),z) if z>0 else im
    im,y=pair(t); u=sm((t-TC-.62)/.34)
    if u<1: h=round(VH+(PHH-VH)*u); yy=round(y*u); f=R.BIG.frame(t); w=f.height*VW/h; cx=f.width*(.505-.005*u); o=Image.new('RGB',(VW,VH),GREY); o.paste(im.crop((0,y+PHH,VW,VH)),(0,yy+h)); o.paste(f.resize((VW,h),Image.BICUBIC,(max(0,cx-w/2),0,min(f.width,cx+w/2),f.height)),(0,yy)); return o
    return im
def _b(a): return make(a).tobytes()
if __name__=='__main__':
    p,out=sys.argv[1:3]; init(p); J=plan(); print('seconds',len(J)/FPS,'objects on the board',len(OBJ))
    if len(sys.argv)>3:
        S=[('e',float(s[1:])) if s[0]=='e' else ('f',float(s)) for s in sys.argv[3].split(',')]; w=Image.new('RGB',(480*len(S),853)); [w.paste(make(s).resize((480,853),Image.LANCZOS),(480*i,0)) for i,s in enumerate(S)]; w.save(out,quality=92); sys.exit()
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{VW}x{VH}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with Pool(4) as q:
        for b in q.imap(_b,J,4): ff.stdin.write(b)
    ff.stdin.close(); ff.wait()
