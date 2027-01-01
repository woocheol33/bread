"""2027: the red horse leaps, spins, and lands as the red goat. Layered paper, one slide, one continuous take.
film.py crops | film.py | film.py video out.mp4 [fps] [width]     Turns are real 3D renders shown frame by frame; no object is spun and moved at once."""
import os, sys, math, json, glob, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','2027_red_goat_film','src'))
from kit import Film, render, W, H, Image
A=os.path.join(HERE,'..','assets'); OUT=os.path.join(HERE,'..','2027_red_goat_3d.pptx'); DT=1/24
def crops():
    M={}
    for f in sorted(glob.glob(f'{A}/fl/*.png')):
        i=Image.open(f); b=i.getchannel('A').point(lambda v:255 if v>3 else 0).getbbox()
        if not b: continue                                            # still outside the picture
        c=i.crop(b); n='fl_'+os.path.basename(f); num=int(n[4:6])
        if n[3]=='X' and num>20:                                       # the bare back of the sculpture: lift it from near-black to lacquer red
            a=np.asarray(c).astype(float); w=a[...,3]>200; l=a[...,:3][w].mean() if w.any() else 99
            if l<58: k=min(3.0,92/max(l,1)); q=a[...,:3]*k; q[...,0]*=1.18; a[...,:3]=255*(1-np.exp(-q/190)); c=Image.fromarray(a.clip(0,255).astype('uint8'))
        if n[3:6] not in ('X29','K66') and n[3] != 'M' and c.width>500: c=c.resize((int(c.width*.82),int(c.height*.82)),Image.LANCZOS)
        c.save(f'{A}/{n}'); M[n]=[b[0],b[1],b[2]-b[0]]
    for f in glob.glob(f'{A}/n[67]_*.png')+glob.glob(f'{A}/w[0-9].png'):
        raw=f'{A}/raw/'+os.path.basename(f); os.makedirs(f'{A}/raw',exist_ok=True)
        if not os.path.exists(raw): Image.open(f).save(raw)
        i=Image.open(raw); b=i.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox(); a=np.asarray(i.crop(b)).astype(float); n=os.path.basename(f); R_,G_,B_=a[...,0],a[...,1],a[...,2]; l=(R_*.3+G_*.59+B_*.11)/255
        if n[0]=='n' and n[1]=='7':                                    # real gold: remap the metallic sheets by brightness
            m=np.clip((G_/np.maximum(R_,1)-.46)*7,0,1)[...,None]; t=np.clip((l-.22)/.58,0,1); C=np.array([(96,42,4),(196,112,14),(246,178,38),(255,222,104),(255,250,214)]); g=np.stack([np.interp(t,[0,.3,.58,.82,1],C[:,k]) for k in range(3)],-1); a[...,:3]=a[...,:3]*(1-m)+g*m
        elif n[0]=='w': m=np.clip((G_/np.maximum(R_,1)-.55)*6,0,1)[...,None]; q=np.clip(l/np.percentile(l[m[...,0]>.8],70),0,1.15)[...,None]; a[...,:3]=a[...,:3]*(1-m)+np.array([255,246,222])*q*m
        else: a[...,:3]=a[...,:3]*1.18
        Image.fromarray(a.clip(0,255).astype('uint8')).save(f)
    json.dump(M,open(f'{A}/flights.json','w')); print(len(M),'frames')
hop=lambda h:[(0,0),(0,-h),(0,-h),(0,-h),(0,-h*.25),(0,h*.14),(0,0)]; squash=lambda d:[(0,0),(0,d),(0,d),(0,d),(0,-d*.35),(0,-d*.35),(0,0)]
LAY=[2150,2350,2600,2900,3300,3800]; LY=[700,760,830,900,965,1030]; LH=[560,520,480,430,370,290]
def film():
    rs=np.random.RandomState(9); FLM=json.load(open(f'{A}/flights.json')); f=Film(A); st=dict(cur=None)
    def frames(k,idx,t,dts=None,rep=1):
        objs=[]
        for i in idx:
            q=f'fl_{k}{i:02d}.png'
            if q not in FLM: objs.append(None); continue
            x,y,w=FLM[q]; y+=250*(1-min(1,i/33)**.8) if k=='H' else 0; objs.append(f.pic(q,f'{dict(H="적마 질주",C="적마 달리기",X="적마에서 적양으로",K="적양 도약")[k]} {i+1:02d}',x,y,w,'붉은 말' if k in 'HC' else '붉은 산양'))
        for r in range(rep):
            for j,o in enumerate(objs):
                if o is not None:
                    if st['cur'] is not None: f.hide(st['cur'],t); st['cur']=None
                    end=r==rep-1 and j==len(objs)-1 and k in 'XK'              # only the last picture of a flight stays
                    if end: f.show(o,t); st['cur']=o
                    else: f.blink(o,t,(dts[j] if dts else DT)+.004)
                t+=(dts[j] if dts else DT)
        return objs,t
    def layer(i,mood): return f.pic(f'm{mood}{i}',f'{"밤" if mood=="n" else "새벽"} 산 {i+1}',1920+30-LAY[i],LY[i]-LH[i]*.55,LAY[i])
    def bits(t,cx,cy,n,r=1250,kinds=('bit',5),size=(50,150),d0=.7):
        for i in range(n): th=rs.rand()*6.283; c=np.array([math.cos(th),math.sin(th)]); e=np.array([cx,cy])+c*(r+rs.rand()*250); s=size[0]+rs.rand()**1.6*(size[1]-size[0]); o=f.pic(f'{kinds[0]}{rs.randint(kinds[1])}','종이 조각',e[0]-s/2,e[1]-s/2,s); v=np.array([cx,cy])-e; nr=np.array([-v[1],v[0]])*.25; q=t+rs.rand()*.08; f.show(o,q); f.path(o,q,d0+rs.rand()*.9,[v,v*.3+nr,v*.1+nr*.5,(0,0)],0,.6)
    def spark(t,cx,cy,n,sp=260,up=240):
        for i in range(n): s=26+rs.rand()*50; o=f.pic(f'gold{i%3}','금빛',cx-s/2,1120,s); dx=(rs.rand()-.5)*2*sp; y=cy-1120; f.show(o,t); f.path(o,t,.7+rs.rand()*.5,[(0,y),(dx*.5,y-up*(.6+rs.rand()*.8)),(dx,y-up*.4),(dx*1.5,0)])
    TH=.75; TC=TH+33*DT; REP=5; TX=TC+12*DT*REP; dx=[DT]*30; dx[7:11]=[.062,.075,.075,.055]; XT=[TX+sum(dx[:i]) for i in range(31)]; TF=XT[13]      # TF: the moment of change
    # ======================================================== night
    f.pic('sky_n.jpg','밤하늘',0,0,W)
    for i in range(46): s=10+rs.rand()**2*34; o=f.pic(f'gold{i%2}','별',rs.randint(0,1900),rs.randint(0,520),s); f.pop(o,.02+rs.rand()*.8,.35,1.6)
    mo=f.pic('moon','달',1390,60,290); f.show(mo,.1); f.path(mo,.1,.8,[(160,420),(120,60),(30,-20),(0,0)],0,.7); S0,S1=1.15,TX+.2
    for i,(x,y,w) in enumerate(((120,120,460),(760,60,340),(1180,300,420))): o=f.pic(f'cloud_n{i}','구름',x-180,y,w); f.show(o,.25+i*.1,.3); f.path(o,.25+i*.1,S1,[(420+i*90,0),(0,0)],0,.3)
    N=[]
    def up(o,i,d): t=.05+i*.07; f.show(o,t); f.path(o,t,.62,[(d,760),(d,-46),(d,-46),(d,-46),(d,14),(d,0),(d,0)],0,.35)
    D6=[]; CX=[390+380*i for i in range(4)]; TOP=430
    for i in range(6):
        if i==3:                                                       # 2026 stands between the ridges and slides in with them
            for j,c in enumerate('2026'): im=Image.open(f'{A}/n6_{c}.png'); w=400*im.width/im.height; o=f.pic(f'n6_{c}',f'숫자 {c}',CX[j]-w/2,TOP,w,c); D6.append(o); t=TC+.15; f.show(o,t); f.path(o,t,1.9,[(2100+j*60,0),(0,0)],0,.55)
        if i==5: break
        o=layer(i,'n'); N.append(o); d=LAY[i]-1950; up(o,i,d); f.path(o,S0,S1-S0,[(d,0),(0,0)],.22,.3)
    sh=f.pic('shade','그림자',960-330,862,660); f.show(sh,TC,.2); f.hide(sh,TX+6*DT,.2)
    # ======================================================== the gallop
    for i in range(16): s=230+rs.rand()*190; o=f.pic(f'pine_n{i%3}','소나무',-700,960-s*1.45,s); t=S0+.1+i*.25; f.path(o,t,.85-.2*(s/420),[(2700,0),(0,0)])
    anchor=len(f.o); frames('H',range(33),TH); frames('C',range(12),TC,rep=REP)
    for i in range(34): s=34+rs.rand()*80; t=TC-.3+rs.rand()*(TX-TC+.1); o=f.pic(f'bit{i%5}' if i%3 else f'gold{i%3}','발굽 조각',560+rs.rand()*420,1110,s); y=-210+rs.rand()*30; l=420+rs.rand()*500; f.show(o,t); f.path(o,t,.5+rs.rand()*.35,[(0,y),(-l*.35,y-160-rs.rand()*120),(-l*.8,y-90),(-l,0)],0,0)
    fg=layer(5,'n'); d=LAY[5]-1950; up(fg,5,d); f.path(fg,S0,S1-S0,[(d,0),(0,0)],.22,.3)
    for i in range(5): o=f.pic(f'pine_n{i%3}','눈앞의 소나무',-1000,-60,860); f.path(o,S0+.55+i*.72,.34,[(3100,0),(0,0)])
    # ======================================================== paper is sucked in, the leap, the turn
    mid=np.array([975,520.])
    for i in range(70): s=44+rs.rand()*90; th=rs.rand()*6.28; v=np.array([math.cos(th),math.sin(th)*.8])*(900+rs.rand()*500); nr=np.array([-v[1],v[0]])*.75; q=mid+rs.randn(2)*30; o=f.pic(f'bit{i%5}','빨려드는 종이',q[0]-s/2,q[1]-s/2,s); t=TX-.15+rs.rand()*.55; f.show(o,t); f.path(o,t,max(.25,TF-t-.02),[v,v*.7+nr,v*.28+nr*.55,(0,0)],.45,0); f.hide(o,TF)
    for j,o in enumerate(D6): f.path(o,XT[9]+j*.03,.42,[(0,0),(0,-70),(0,-70),(0,900)],.1,0)
    # ======================================================== dawn: every sheet is replaced under the flash
    sk=f.pic('sky_d.jpg','새벽하늘',0,0,W); f.show(sk,TF); ry=f.pic('rays','햇살',-340,-830,2600); f.show(ry,TF,.6); f.rot(ry,TF,70,360)
    sun=f.pic('sun','해',520,20,880); f.show(sun,TF); f.path(sun,TF,.26,[(0,620),(0,120),(0,20),(0,0)],0,.8)
    for i,(x,y,w) in enumerate(((40,130,470),(1420,70,440),(1340,330,330))): o=f.pic(f'cloud_d{i}','구름',x,y,w); f.show(o,TF+.25,.3); f.path(o,TF+.25,8,[((-1)**(i+1)*260,0),(0,0)],0,.6)
    D=[]; D7=[]
    for i in range(6):
        if i==3:
            for j,c in enumerate('2027'): im=Image.open(f'{A}/n7_{c}.png'); w=400*im.width/im.height; o=f.pic(f'n7_{c}',f'숫자 {c}',CX[j]-w/2,TOP,w,c); D7.append(o); t=XT[19]+j*.11; f.show(o,t); f.path(o,t,.52,[(0,720),(0,-90),(0,-90),(0,-90),(0,22),(0,-6),(0,0)],0,.2)
        o=layer(i,'d'); D.append(o); f.show(o,TF); f.path(o,TF+.02+i*.05,.55,[(0,0),(0,130),(0,130),(0,130),(0,-34),(0,8),(0,0)],.1,.1)
    def shake(t,a=14,d=.28): [f.path(o,t,d,[(0,0),(a*k,-a*.7*k),(-a*k,a*.6*k),(a*.5*k,a*.5*k),(-a*.4*k,-a*.3*k),(a*.2*k,0),(0,0)],0,.3) for o,k in zip(D,(.35,.5,.65,.8,.95,1.2))]
    for j in range(4): shake(XT[19]+j*.11+.22,8,.10); spark(XT[19]+j*.11+.1,CX[j],780,7)
    fl=f.pic('flash','섬광',960-700,520-700,1400); f.pop(fl,TF-.03,.26,1.25,.25); f.hide(fl,TF+.24,.45); bits(TF,mid[0],mid[1],84); bits(TF+.03,mid[0],mid[1],40,kinds=('gold',3),size=(40,160))
    X,_=frames('X',range(30),TX,dx); last=X[-1]; t=XT[30]; f.path(last,t,.42,[(0,0),(0,-26),(0,-26),(0,0)],.2,.2); K,te=frames('K',range(67),t+.42); k=lambda i:t+.42+i*DT; goat=K[-1]
    for j,i in enumerate((16,32,47,62)): f.path(D7[j],k(i)-.02,.36,squash(30),0,.2); shake(k(i),16); spark(k(i),CX[j],TOP+10,13,330,300)
    for o in K[16:19]: pass
    # ======================================================== greeting
    txt='새해 복 많이 받으세요'; adv=146; gap=58; tot=9*adv+3*gap; x=960-tot/2; i=0; L=[]
    for ch in txt:
        if ch==' ': x+=gap; continue
        im=Image.open(f'{A}/w{i}.png'); s=.335; w=im.width*s; h=im.height*s; o=f.pic(f'w{i}',f'글자 {ch}',x+adv/2-w/2,946-h/2,w,ch); q=k(34)+i*.13; f.show(o,q); f.path(o,q,.44,[(0,-1000),(0,-400),(0,-60),(0,0)],.55,0); f.path(o,q+.44,.26,[(0,0),(0,-44),(0,-44),(0,0)]); spark(q+.44,x+adv/2,960,4,120,130); L.append(o); x+=adv; i+=1
    tq=k(67)+.35
    for j,o in enumerate(L): f.path(o,tq+j*.05,.40,hop(40),.1,.1)
    for j,o in enumerate(D7): f.path(o,tq+.35+j*.07,.42,hop(36),.1,.1)
    f.path(goat,tq+.35+.21,.42,hop(36),.1,.1); bits(tq+.5,960,420,46,size=(50,140)); shake(tq+.9,10)
    for i in range(44):                                                # gold leaf keeps falling
        near=i%8==0; s=150 if near else 26+rs.rand()*52; o=f.pic(f'bit{[1,3,0][i%3]}' if i%2 else f'gold{i%3}','금박',rs.randint(0,1900),-180,s); d=1.9 if near else 3.6+rs.rand()*3; f.path(o,TF+.8+rs.rand()*3,d,[(0,0),(130,420),(-140,840),(40,1420)],0,0,'inf')
    f.cue=dict(TC=TC,TX=TX,TF=TF,digits=[XT[19]+j*.11+.25 for j in range(4)],lands=[k(i) for i in (16,32,47,62)],letters=[k(34)+i*.13+.44 for i in range(9)])        # for the sound
    return f,tq+3.0
NOTE='슬라이드 쇼(F5)를 시작하면 처음부터 끝까지 자동으로 재생됩니다. 영상 파일이 아니라 그림마다 PowerPoint 애니메이션을 건 것입니다.'
if __name__=='__main__':
    c=sys.argv[1:2]
    if c==['crops']: crops()
    else:
        F,END=film()
        if c==['video']: render(F,END,sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 60,int(sys.argv[4]) if len(sys.argv)>4 else 1920)
        else: F.save(OUT,'2027 적마에서 적양으로',NOTE,'0B0F33'); print(len(F.o),'objects',len(F.fx),'effects',os.path.getsize(OUT)//1024,'KB, seconds',round(END,1))
