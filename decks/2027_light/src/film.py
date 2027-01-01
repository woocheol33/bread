"""2027: a red horse of light runs out of the dark and becomes a red goat as it runs.
film.py frames k n | film.py | film.py video out.mp4 | film.py look out.jpg s,s,..      The slide shows the animal as pictures, 24 a second; the video draws it at 60."""
import os, sys, math, json, glob, subprocess, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','2027_red_goat_film','src'))
from kit import Film, Player, W, H, Image
import stage as S
A=os.path.join(HERE,'..','assets'); OUT=os.path.join(HERE,'..','2027_light.pptx'); DT=1/24; F0=S.T0+.22; NF=int((S.TS+.25-F0)/DT)+1
def beast(t,w=1920,sub=3):
    import beast as B, scipy.ndimage as n
    p=S.at(t); rf=p.pop('refl'); h=w*9//16; b=np.zeros((h,w,3)); m=np.zeros_like(b); B.draw(b,wd=m,gain=.55,sub=sub,**p); k=w/1920; b+=n.gaussian_filter(m,(3*k,2*k,0))*rf*.9; f=B.finish(b); q=B.body((h,w),**p)*B.ss(p['asm']*3-2)*.80; a=np.maximum(f.max(-1),q); return Image.fromarray((np.dstack([f/np.maximum(a,1e-4)[...,None],a])*255).clip(0,255).astype('uint8'))
def frames(k,n):
    os.makedirs(f'{A}/fr',exist_ok=True)
    for i in range(k,NF,n): beast(F0+i*DT,1280 if i<NF-1 else 1920,3).save(f'{A}/fr/{i:03d}.png')
def crop(f):
    i=Image.open(f); b=i.getchannel('A').point(lambda v:255 if v>5 else 0).getbbox(); n='b_'+os.path.basename(f)
    if not b: return n,None
    q=np.array(i.crop(b)); al=q[...,3].astype(float); q[...,3]=al*np.clip((al-5)/22,0,1); q[...,:3]=q[...,:3]&0xF8|4; q[...,3]=np.minimum(255,np.round(q[...,3]/2.)*2); q[q[...,3]==0]=0; k=1920/i.width; Image.fromarray(q).save(f'{A}/{n}'); return n,[b[0]*k,b[1]*k,(b[2]-b[0])*k]
def crops():
    from multiprocessing import Pool
    for f in glob.glob(f'{A}/b_*.png'): os.remove(f)
    with Pool(4) as q: M={n:b for n,b in q.map(crop,sorted(glob.glob(f'{A}/fr/*.png'))) if b}
    json.dump(M,open(f'{A}/frames.json','w')); print(len(M),'frames',sum(os.path.getsize(f'{A}/{n}') for n in M)//1024,'KB')
def film(pics=True):
    rs=np.random.RandomState(27); f=Film(A); T0,TM,TG,TJ,TL,TS=S.T0,S.TM,S.TG,S.TJ,S.TL,S.TS; f.split=None
    def fly(o,t,d,P,a=0,b=0): f.show(o,t); f.path(o,t,d,P,a,b)
    f.pic('sky0.jpg','어둠',0,0,W); o=f.pic('sky1.jpg','붉은 여명',0,0,W); f.show(o,1.2,3.2); o=f.pic('sky2.jpg','새벽',0,0,W); f.show(o,TM+.5,3.4)
    # ---------------------------------------------- behind the animal
    x=-60
    for i,c in enumerate('2026'): w=Image.open(f'{A}/y6_{c}.png'); w=w.width*640/560*.80; o=f.pic(f'y6_{c}',f'지나가는 {c}',-2300+x,178,w,c); fly(o,1.55,4.6,[(4500,0),(0,0)],.05,0); x+=w-34
    def streak(t,y,far,tone):
        w=(420 if far else 900)*(.6+.9*rs.rand()); o=f.pic(f'streak{tone}','빛줄기',-w-60,y-w/60,w); fly(o,t,(.95 if far else .42)*(.75+.6*rs.rand()),[(W+w+160,0),(0,0)])
    for i in range(96): t=.9+(TJ-.9)*rs.rand(); streak(t,120+780*rs.rand(),True,[0,3,0,1,2][rs.randint(5)] if t>TM+.8 else [0,3,3,0][rs.randint(4)])
    Y7=[]; ws=[Image.open(f'{A}/y7_{c}.png').size for c in '2027']; k=.635; tot=sum(a*k for a,_ in ws)-3*57; x=960-tot/2
    for i,c in enumerate('2027'): w=ws[i][0]*k; h=ws[i][1]*k; o=f.pic(f'y7_{c}',f'2027의 {c}',x,S.TOPY-38,w,c); Y7.append((o,x+w/2)); t=TJ-.42+i*.10; f.show(o,t,.55); f.path(o,t,.75,[(0,150),(0,60),(0,8),(0,0)],0,.8); x+=w-57
    for i in range(150):                                                  # points of light that run together into the number
        o_,cx=Y7[i%4]; px,py=cx+rs.randn()*95,S.TOPY+170+rs.randn()*95; s=26+rs.rand()**2*60; th=rs.rand()*6.283; r=620+rs.rand()*620; v=np.array([math.cos(th)*r,math.sin(th)*r*.7]); n_=np.array([-v[1],v[0]])*.55; o=f.pic(f'dot{[0,1,1,2][i%4]}','모여드는 빛',px-s/2,py-s/2,s); t=TJ-1.05+rs.rand()*.75+.06*(i%4); d=.75+rs.rand()*.5; f.show(o,t,.2); f.path(o,t,d,[v,v*.72+n_,v*.25+n_*.6,(0,0)],.25,.1); f.hide(o,t+d-.05,.35)
    fl=f.pic('flash','섬광',960-620,S.TOPY-560,1240); f.show(fl,TL-.02,.07); f.hide(fl,TL+.10,.8)
    f.split=len(f.o)
    if pics:
        M=json.load(open(f'{A}/frames.json'))
        for i in range(NF):
            q=f'b_{i:03d}.png'
            if q in M: x,y,w=M[q]; t=F0+i*DT; o=f.pic(q,f'{"적마" if t<TM else "적마에서 적양으로" if t<TG else "적양"} {i+1:03d}',x,y,w,'빛으로 짠 붉은 말' if t<TM else '빛으로 짠 붉은 산양'); f.blink(o,t,(round((F0+(i+1)*DT)*1000)-round(t*1000))/1000) if i<NF-1 else f.show(o,t)
    f.front=len(f.o)
    # ---------------------------------------------- in front of it
    for i in range(40): t=1.0+(TJ-1.1)*(i+rs.rand())/40; streak(t,[60+rs.rand()*190,985+rs.rand()*80,300+rs.rand()*560][i%3],False,[0,3,1][i%3] if t<TM+.8 else [1,2,0][i%3])
    c=S.T0+1.15
    while c<TJ-.05:                                                       # sparks where the hooves meet the floor
        for j in range(5): s=18+rs.rand()**2*46; o=f.pic(f'dot{[0,1,2][j%3]}','발굽 불티',-90,S.FL-20-s/2,s); x=760+rs.rand()*330; l=x+90+rs.rand()*200; fly(o,c+rs.rand()*.10,.55+rs.rand()*.4,[(x,10),(x-l*.3,-90-rs.rand()*130),(x-l*.75,-70*rs.rand()),(0,8)],0,0)
        c+=1/2.05/2
    for i in range(104):                                                  # silk coming loose while it changes, head first
        u=i/104; s=150+rs.rand()*260; x0,y0=1230-640*u+rs.randn()*50,300+rs.rand()*330; o=f.pic(f'silk{[2,0,1,5,3,4][i%6]}','풀리는 실',-s-60,y0-s*.21-120+rs.rand()*260,s); dx,dy=x0-s/2-o.x,y0-s*.21-o.y; a=(rs.rand()-.5)*340; t=TM+.1+1.55*u+rs.rand()*.12; f.show(o,t,.22); f.path(o,t,1.0+rs.rand()*.7,[(dx,dy),(dx*.74,dy-60+a),(dx*.34,dy*.4+a),(0,0)],.2,0)
    rg=f.pic('ring','착지의 빛',960-900,S.TOPY-112,1800); f.show(rg,TL-.01,.05); f.hide(rg,TL+.06,.55)
    for i in range(46): s=22+rs.rand()**2*56; o=f.pic(f'dot{[1,2,0][i%3]}','착지 불티',960+rs.randn()*130-s/2,1110,s); y=S.TOPY-1110; dx=rs.randn()*420; fly(o,TL+rs.rand()*.05,.8+rs.rand()*.8,[(0,y),(dx*.5,y-130-rs.rand()*230),(dx,y-40),(dx*1.25,0)],0,0)
    for j,(o,_) in enumerate(Y7): f.path(o,TL,.5,[(0,0),(0,20),(0,20),(0,20),(0,-5),(0,-3),(0,0)],0,.3)
    txt='새해 복 많이 받으세요'; G=[]; sz=.62; gap=40; W_=[Image.open(f'{A}/g{i}.png').width*sz-140*sz for i in range(9)]; sp=9; tot=sum(W_)+8*sp+3*gap; x=960-tot/2; i=0; TT=TL+.42
    for ch in txt:
        if ch==' ': x+=gap; continue
        im=Image.open(f'{A}/g{i}.png'); w=im.width*sz; cy=849; o=f.pic(f'g{i}',f'글자 {ch}',x-70*sz,cy-im.height*sz/2,w,ch); t=TT+i*.065; f.show(o,t,.55); f.path(o,t,.80,[(0,62),(0,22),(0,3),(0,0)],0,.85); G.append(o); x+=W_[i]+sp; i+=1
    sw=f.pic('streak2','글자를 스치는 빛',-1300,885,1200); f.path(sw,TT+1.15,1.25,[(0,0),(3400,0)],.2,.1)
    for i in range(44): s=12+rs.rand()**2*40; o=f.pic(f'dot{[0,1,2][i%3]}','떠오르는 빛',rs.randint(20,1900),1100,s); a=(rs.rand()-.5)*260; f.path(o,TL+.2+rs.rand()*4,6+rs.rand()*6,[(0,0),(a,-400),(-a,-800),(a*.5,-1240)],0,0,'inf')
    f.cue=dict(T0=T0,TM=TM,TG=TG,TJ=TJ,TL=TL,TT=TT,hooves=[S.T0+1.15+i/4.1 for i in range(int((TJ-.05-S.T0-1.15)*4.1)+1)]); return f,TT+4.6
def init():
    global F,END,P,BK,FR; F,END=film(False); P=Player(F,1920); BK,FR=F.o[:F.split],F.o[F.split:]
def picture(t):
    im=P.frame(t,Image.new('RGBA',(1920,1080),(0,0,0,255)),BK)
    if t>F0: im.alpha_composite(beast(t))
    return P.frame(t,im,FR).convert('RGB')
def _b(t): return picture(t).tobytes()
if __name__=='__main__':
    from multiprocessing import Pool
    c=sys.argv[1] if len(sys.argv)>1 else ''
    if c=='frames': frames(int(sys.argv[2]),int(sys.argv[3]))
    elif c=='crops': crops()
    elif c in('look','video'):
        init()
        if c=='look':
            T=[float(x) for x in sys.argv[3].split(',')]; im=Image.new('RGB',(2400,450*((len(T)+2)//3)))
            with Pool(4) as q: [im.paste(a.resize((800,450),Image.LANCZOS),(i%3*800,i//3*450)) for i,a in enumerate(q.imap(picture,T))]
            im.save(sys.argv[2],quality=93); print('end',END)
        else:
            out=sys.argv[2]; N=int(END*60); ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE); json.dump(dict(F.cue,len=END),open(out+'.json','w'))
            with Pool(4) as q:
                for b in q.imap(_b,[i/60 for i in range(N)],3): ff.stdin.write(b)
            ff.stdin.close(); ff.wait(); print('DONE',END,flush=True)
    else: f,e=film(); f.save(OUT,'2027 적마에서 적양으로','슬라이드 쇼(F5)를 시작하면 끝까지 자동으로 재생됩니다.','000000'); print(len(f.o),'objects',len(f.fx),'effects',os.path.getsize(OUT)//1024,'KB, seconds',round(e,1))
