"""Show what is really inside a .pptx: play it from its own XML next to the list of the effects on every object.
anatomy.py deck.pptx out.mp4 seconds title   (KR_FONT bold, KR_FONT_R regular)"""
import sys, os, re, math, tempfile, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from kit import Film, Pic, Text, Player, bez, ease, W, H, PX
NS='{http://schemas.openxmlformats.org/presentationml/2006/main}'
def load(p):
    tmp=tempfile.mkdtemp(); pr=Presentation(p); sl=pr.slides[0]; f=Film(tmp); by={}
    for s in sl.shapes:
        g=[v/PX for v in (s.left,s.top,s.width,s.height)]
        if s.shape_type==13:
            n=s.image.sha1[:12]+'.'+s.image.ext; q=os.path.join(tmp,n); os.path.exists(q) or open(q,'wb').write(s.image.blob); o=Pic(n,s.name,*g,'')
        else: r=s.text_frame.paragraphs[0].runs[0]; o=Text('\n'.join(x.text for x in s.text_frame.paragraphs),s.name,*g,r.font.size.pt,str(r.font.color.rgb),'c' if s.text_frame.paragraphs[0].alignment==2 else 'l')
        f.o.append(o); by[s.shape_id]=o
    for c in sl._element.iter(NS+'cTn'):
        if c.get('presetClass') is None: continue
        t=int(c.find(f'{NS}stCondLst/{NS}cond').get('delay'))/1000; ch=list(c.find(NS+'childTnLst')); o=by[int(next(c.iter(NS+'spTgt')).get('spid'))]; n=c.get('repeatCount','1000'); n='inf' if n=='indefinite' else int(n)/1000
        k=dict(acc=int(c.get('accel',0))/1e5,dec=int(c.get('decel',0))/1e5); D=lambda e:next(e.iter(NS+'cTn')); pid=c.get('presetID'); A=lambda **q:f.fx.append(dict(o=o,t=t,**q))
        if pid=='1': A(kind='in' if c.get('presetClass')=='entr' else 'out',d=0); continue
        for e in ch:
            g=e.tag[len(NS):]
            if g=='animEffect': A(kind=e.get('transition'),d=int(D(e).get('dur'))/1000)
            elif g=='animMotion': v=[float(x) for x in re.findall(r'-?\d*\.?\d+(?:e-?\d+)?',e.get('path'))]; A(kind='path',d=int(D(e).get('dur'))/1000,pts=[np.array(v[i:i+2])*[W,H] for i in range(0,len(v),2)],n=n,**k)
            elif g=='animRot': A(kind='rot',d=int(D(e).get('dur'))/1000,deg=int(e.get('by'))/6e4,rev=D(e).get('autoRev')=='1',n=n,**k)
            elif g=='animScale': A(kind='scale',d=int(D(e).get('dur'))/1000,k=int(e.find(NS+'by').get('x'))/1e5,**k)
            elif g=='anim' and 'ppt_w' in ''.join(x.text or '' for x in e.iter(NS[:0]+NS+'attrName')): m=[(lambda s:0 if s=='0' else float((re.findall(r'\*([\d.]+)',s) or ['1'])[0]))(x.get('val')) for x in e.iter(NS+'strVal')]; A(kind='pop',d=int(D(e).get('dur'))/1000,start=m[0],over=m[1])
    return f
KO={'in0':('나타내기','33B36B'),'in':('밝기 변화','33B36B'),'pop':('확대/축소','33B36B'),'path':('이동 경로','4C8DFF'),'rot':('회전','F2B431'),'scale':('크게/작게','F2B431'),'out0':('사라지기','E5533D'),'out':('사라지기','E5533D')}
SW,SH,SX,SY=1260,709,36,150; PNL=1332
def init(p,title):
    global F,PL,EV,T0,FB,FR,TITLE,CNT
    F=load(p); PL=Player(F,SW); EV=sorted(F.fx,key=lambda e:e['t']); T0=[e['t'] for e in EV]; TITLE=title; fb,fr=os.environ['KR_FONT'],os.environ.get('KR_FONT_R',os.environ['KR_FONT']); FB=lambda s:ImageFont.truetype(fb,s); FR=lambda s:ImageFont.truetype(fr,s)
    CNT={k:sum(KO[key(e)][0]==k for e in EV) for k in dict.fromkeys(v[0] for v in KO.values())}
key=lambda e:e['kind']+('0' if e['kind'] in('in','out') and not e['d'] else '')
def where(o,t):
    x=y=0
    for e in PL.ev[o]:
        if e['t']>t: break
        if e['kind']=='path': u=(t-e['t'])/e['d']; u=u%1 if e['n']=='inf' or u<e['n'] else 1; x,y=bez(e['pts'],ease(u,e['acc'],e['dec']))
    return x,y
def clockfn(n,fps): return n/fps
def frame(a):
    t,wire=a; im=Image.new('RGB',(1920,1080),(20,22,28)); d=ImageDraw.Draw(im,'RGBA'); st=PL.frame(t)
    if wire: st=Image.blend(st,Image.new('RGB',st.size,(14,16,24)),.42)
    im.paste(st,(SX,SY)); d.rectangle([SX-2,SY-2,SX+SW+1,SY+SH+1],outline=(70,76,92),width=2)
    d.text((SX,44),TITLE,font=FB(40),fill='white'); d.text((SX,98),'PPT 파일 안의 효과 데이터를 그대로 읽어 재생한 화면입니다',font=FR(22),fill=(150,158,176))
    act=[e for e in EV if e['t']<=t<e['t']+max(.12,e['d']*(1 if e.get('n',1)=='inf' else e.get('n',1)))]; k=SW/W; seen=set()
    if wire:
        lay=Image.new('RGBA',(SW,SH)); q=ImageDraw.Draw(lay)
        for e in act:
            o=e['o']
            if o.w>1900 or id(o) in seen: continue
            seen.add(id(o)); col=tuple(int(KO[key(e)][1][i:i+2],16) for i in (0,2,4)); x,y=where(o,t); q.rectangle([(o.x+x)*k,(o.y+y)*k,(o.x+o.w+x)*k,(o.y+o.h+y)*k],outline=col+(235,),width=2)
            if e['kind']=='path': P=[(c:=bez(e['pts'],w),((o.x+o.w/2+c[0])*k,(o.y+o.h/2+c[1])*k))[1] for w in np.linspace(0,1,22)]; q.line(P,fill=col+(150,),width=2); z=P[-1]; q.ellipse([z[0]-4,z[1]-4,z[0]+4,z[1]+4],fill=(229,83,61,220))
        im.paste(lay,(SX,SY),lay)
    # effect list
    d.rounded_rectangle([PNL,40,1884,SY+SH+2],14,fill=(31,34,43)); d.text((PNL+24,58),'애니메이션 목록',font=FB(28),fill='white'); i=int(np.searchsorted(T0,t,'right')); d.text((1860,64),f'{i:,} / {len(EV):,}',font=FB(24),fill=(120,200,255),anchor='ra')
    rows=22; lo=max(0,min(i-14,len(EV)-rows)); 
    for r in range(rows):
        j=lo+r
        if j>=len(EV): break
        e=EV[j]; nm,c=KO[key(e)]; col=tuple(int(c[q:q+2],16) for q in (0,2,4)); y=112+r*33.6; on=e['t']<=t; live=e in act
        if live: d.rounded_rectangle([PNL+12,y-2,1872,y+29],6,fill=col+(60,))
        d.ellipse([PNL+24,y+7,PNL+38,y+21],fill=col+(255 if on else 90,)); tc=(238,240,246) if on else (112,118,134); d.text((PNL+50,y+1),nm,font=FB(19),fill=tc); d.text((PNL+162,y+1),e['o'].name[:13],font=FR(19),fill=tc); d.text((1860,y+2),f"{e['t']:.2f}초",font=FR(17),fill=tc,anchor='ra')
    # density strip + counters
    X0,Y0,WW=SX,SY+SH+28,1848; d.rounded_rectangle([X0,Y0,X0+WW,Y0+92],10,fill=(31,34,43)); mx=EV[-1]['t']+.5
    for e in EV: x=X0+8+(WW-16)*e['t']/mx; h=hash((e['o'].name,round(e['t'],3)))%64; c=KO[key(e)][1]; col=tuple(int(c[q:q+2],16) for q in (0,2,4)); d.line([(x,Y0+12+h),(x+max(2,(WW-16)*min(e['d'],1.2)/mx*.5),Y0+12+h)],fill=col+(210 if e['t']<=t else 70,),width=2)
    x=X0+8+(WW-16)*min(1,t/mx); d.line([(x,Y0+2),(x,Y0+90)],fill=(255,255,255),width=3)
    x=X0
    for n,c in (('나타내기','33B36B'),('밝기 변화','33B36B'),('확대/축소','33B36B'),('이동 경로','4C8DFF'),('회전','F2B431'),('크게/작게','F2B431'),('사라지기','E5533D')):
        if CNT.get(n): col='#'+c; d.ellipse([x,Y0+117,x+16,Y0+133],fill=col); s=f'{n} {CNT[n]:,}'; d.text((x+24,Y0+110),s,font=FB(23),fill=(225,228,236)); x+=24+d.textlength(s,font=FB(23))+34
    s=f'그림 {len(F.o):,}개 · 효과 {len(EV):,}개 · 영상 파일 0개'; d.text((1884,Y0+108),s,font=FB(26),fill=(120,200,255),anchor='ra'); return im
def _j(a): return frame(a).tobytes()
if __name__=='__main__':
    p,out,sec,title=sys.argv[1:5]; init(p,title); FPS=30
    if out.endswith('.jpg'): frame((float(sec),True)).save(out,quality=93); sys.exit()
    sec=float(sec); J=[]; t=0.
    # first pass in slow motion around the change, outlines on; then once clean at full speed
    spans=eval(os.environ.get('SLOW','[]'))
    while t<sec: v=next((s for a,b,s in spans if a<=t<b),1.); J.append((t,True)); t+=v/FPS
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE); print('seconds',len(J)/FPS)
    with Pool(4) as q:
        for b in q.imap(_j,J,4): ff.stdin.write(b)
    ff.stdin.close(); ff.wait()
