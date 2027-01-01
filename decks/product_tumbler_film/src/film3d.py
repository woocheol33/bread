"""온기 tumbler, photographic version: one slide, one continuous take.  film3d.py -> pptx   film3d.py video out.mp4 [fps] [width]
No object ever gets a spin and a motion path at the same time, and no spin/grow is stacked on another: turns are real 3D renders shown frame by frame."""
import os, sys, math, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','2027_red_goat_film','src'))
from kit import Film, render, W, H, Image
A=os.path.join(HERE,'..','assets3d'); OUT=os.path.join(HERE,'..','product_tumbler_3d.pptx'); rs=np.random.RandomState(11); FLM=json.load(open(f'{A}/flights.json')); DT=1/24
INK,CRM='1C2340','FFF4E2'; hop=lambda h:[(0,0),(0,-h),(0,-h),(0,-h),(0,-h*.25),(0,h*.14),(0,0)]; squash=lambda d:[(0,0),(0,d),(0,d),(0,d),(0,-d*.3),(0,-d*.3),(0,0)]
def film():
    f=Film(A); CX,CY=960,500; f.cur=None
    def still(n,name,cx,cy,s): return f.pic(n,name,cx-180*s,cy-380*s,360*s,'온기 텀블러')
    def plate(n,t,d,name,dur,k=1.07):
        o=f.pic('bg_'+n+'.jpg',name,-60,-34,2040); v={'up':(0,1160),'left':(2060,0),'down':(0,-1160),'right':(-2060,0),None:None}[d]
        if v: f.show(o,t); f.path(o,t,.40,[v,(0,0)],.35,.5); sp=f.pic('speed','속도선',-340,90,2600) if v[0] else None
        if v and sp: f.show(sp,t); f.path(sp,t,.42,[(v[0]*1.3,0),(-v[0]*1.5,0)],.2,.1); f.hide(sp,t+.40)
        f.scale(o,t+.45 if v else 0,dur,k); f.bg=o; return o
    f.hits=[]
    def shake(t,a=16):
        f.hits.append((t,a)); f.path(f.bg,t,.30,[(0,0),(a,-a*.7),(-a,a*.6),(a*.5,a*.5),(-a*.4,-a*.3),(a*.2,-a*.1),(0,0)],0,.3)
    f.fl=[]
    def fly(k,t,dt=DT):
        f.fl.append((k,t))
        n=sum(1 for q in FLM if q.startswith('fl_'+k)); last=None
        if f.cur: f.hide(f.cur,t)
        for i in range(n):
            q=f'fl_{k}{i:02d}.png'; x,y,w=FLM[q]; o=f.pic(q,f'비행 {k}-{i+1:02d}',x,y,w,'온기 텀블러'); f.blink(o,t+i*dt,dt+.004) if i<n-1 else f.show(o,t+i*dt)
            last=o
        f.cur=last; return last,t+(n-1)*dt
    def say(t,o,dx=-70,dy=0,d=.45): f.show(o,t,d*.7); f.path(o,t,d,[(dx,dy),(0,0)],0,.85)
    def burst(t,cx,cy,n,kind='spark',r=1250,size=(40,150)):
        for i in range(n):
            th=rs.rand()*6.283; c=np.array([math.cos(th),math.sin(th)]); e=np.array([cx,cy])+c*(r+rs.rand()*250); s=size[0]+rs.rand()**2*(size[1]-size[0]); o=f.pic(f'{kind}{rs.randint(5)}','빛',e[0]-s/2,e[1]-s/2,s); v=np.array([cx,cy])-e; q=t+rs.rand()*.08; f.show(o,q); f.path(o,q,.6+rs.rand()*.9,[v,v*.3,v*.12,(0,0)],0,.6)
    def dust(t,cx,cy,w=150,n=5):
        for i in range(n): s=w*(.6+rs.rand()*.7); d=(i-(n-1)/2)/n*2; o=f.pic(f'dust{i%3}','먼지',cx-s/2+d*w*.5,cy-s*.55,s); f.show(o,t,.05); f.path(o,t,.55,[(0,0),(d*w*.9,-rs.rand()*30)],0,.9); f.hide(o,t+.14,.42)
    def steam(t,cx,cy,n,s=1.,every=.5):
        for i in range(n): o=f.pic(f'steam{i%3}',f'김 {i+1}',cx-130*s+(i%3-1)*22,cy-520*s,260*s); q=t+i*every; f.show(o,q,.5); f.path(o,q,1.9,[(0,70),(0,-90)],0,.2); f.hide(o,q+1.0,.9)
    def shadow(t,cx,y,w,a=.25): o=f.pic('shadow','바닥 그림자',cx-w/2,y-w*.15,w); f.show(o,t,a); return o
    # ======================================================== 1. beans pour in and build the shape
    TB=3.55; plate('forest',0,None,'어두운 스튜디오',6.3,1.10); gl=f.pic('glow','온기 빛',CX-650,CY-650,1300); f.show(gl,1.5,2.0)
    al=np.array(Image.open(f'{A}/t_terra.png').getchannel('A').resize((360,760)))>128; al=al&(np.arange(760)[:,None]>78); q=np.argwhere(al)[:,::-1].astype(float); q=q[rs.permutation(len(q))[:9000]]; d=np.full(len(q),1e9); i=0; P=[]
    for _ in range(170): P.append(q[i]); d=np.minimum(d,((q-q[i])**2).sum(1)); i=int(d.argmax())
    P=np.array(P)+[CX-180,CY-380]; order=np.argsort(-P[:,1]+rs.rand(len(P))*150)
    for k,j in enumerate(order):
        p=P[j]; s=54+rs.rand()*14; o=f.pic(f'bean{rs.randint(3)}',f'원두 {k+1:03d}',p[0]-s/2,p[1]-s/2,s); side=(-1)**k; v=np.array([side*(1050+rs.rand()*200),-500+rs.rand()*600]) if k%3 else np.array([rs.randint(-700,700),-p[1]-120.]); t=.02+2.35*(k/len(P))**.8+rs.rand()*.06; dd=.75+rs.rand()*.3
        f.show(o,t); f.path(o,t,dd,[v,v*.55+[0,-190],v*.16+[-side*60,-130],(0,0)],.1,.5); e=p-[CX,CY]; f.path(o,TB-.28,.26,[(0,0),-e*.16],.2,.5)     # breathes in ...
        e=e/np.linalg.norm(e+1e-6)*(1150+rs.rand()*400)+rs.randn(2)*140; f.path(o,TB+rs.rand()*.03,.45+rs.rand()*.35,[-(p-[CX,CY])*.16,e*.5,e*.8,e],0,.35)                  # ... and bursts
    for i in range(9): s=[150,210,280][i%3]; x=rs.randint(0,1700); o=f.pic(f'bean{i%3}','가까운 원두',x,-320,s); f.path(o,.1+i*.3,.62,[(0,0),(rs.randint(-200,200),1500)],.2,0)   # big ones right at the lens
    a=f.text('추운 아침,',150,400,520,90,42,CRM); say(.1,a); b=f.text('따뜻함이 모이면',1290,500,560,90,42,'FFC95C'); say(1.2,b,70); f.hide(a,3.1,.2); f.hide(b,3.1,.2)
    # ======================================================== 2. the product flies at the lens, then the name lands
    fl=f.pic('flash','섬광',CX-900,CY-900,1800); f.pop(fl,TB-.02,.24,1.15); f.hide(fl,TB+.2,.35); nm=[f.pic(f'name{i}',c,x,218,600,c) for i,(c,x) in enumerate((('온',110),('기',1210)))]
    burst(TB,CX,CY,46); hero,t=fly('A',TB); shake(TB+.22,26)
    for i,o in enumerate(nm): q=TB+.62+i*.17; f.show(o,q,.05); f.path(o,q,.26,[((-1)**(i+1)*900,0),(0,0)],.1,.1); f.path(o,q+.26,.22,[(0,0),((-1)**i*26,0),((-1)**i*26,0),((-1)**i*26,0),((-1)**(i+1)*8,0),(0,0),(0,0)]); shake(q+.24,10)
    tg=f.text('손안의 작은 난로',560,962,800,76,32,CRM,'c'); say(TB+1.25,tg,0,50); steam(TB+1.0,CX,118,3,.9,.45)
    # ======================================================== 3. taken apart
    t=6.05; plate('cream',t,'up','밝은 스튜디오',5.6,1.04); S=.98; x,y,w=FLM['fl_A21.png']; c=f.pic('fl_A21.png','온기 텀블러',x,y,w); f.show(c,t); f.hide(hero,t+.01); f.scale(c,t+.1,.34,S/1.16,.2,.5)
    sh=shadow(t+.38,CX,CY+318*S,420); ti=f.text('하나하나 이유가 있습니다',360,40,1200,90,40,INK,'c'); say(t+.4,ti,0,-60)
    col=[200,510,810,1110,1410,1720]; info=[('inner',3,'스테인리스 안쪽','음료가 닿는 면'),('copper',4,'구리 단열층','열을 되돌려 보냄'),('shell',5,'겉면','매트한 도장'),('base',6,'고무 바닥','미끄럼 방지'),('ring',2,'밀폐 링','틈을 꽉 막음'),('lid',1,'손잡이 뚜껑','가방에 쏙 걸기')]; midy=dict(lid=78,ring=153,inner=388,copper=408,shell=412,base=670); ob={}; back={}; t3=t+.62
    for n,num,_,_ in info: x=col[num-1]; y=455-(midy[n]-380)*S; o=ob[n]=f.pic('p_'+n,n,x-180*S,y-380*S,360*S); o.x0=x; back[n]=np.array([CX-x,CY-y]); f.show(o,t3)
    f.hide(c,t3+.02); f.hide(sh,t3+.3,.3); lab={}
    for k,n in enumerate(['lid','base','ring','shell','copper','inner']):
        o=ob[n]; num,a1,a2=[(q[1],q[2],q[3]) for q in info if q[0]==n][0]; B=back[n]; q=t3+.05+k*.23; f.path(o,t3,q-t3,[B,B]); lift={'lid':-230,'ring':-170,'base':60}.get(n,-80)
        f.path(o,q,.36,[B,B*[.75,1]+[0,lift],B*[.2,.35]+[0,lift*.5],(0,0)],.25,.35); f.path(o,q+.36,.24,[(0,0),(-B[0]*.05,10),(-B[0]*.05,10),(-B[0]*.05,10),(B[0]*.015,-4),(0,0),(0,0)])
        x=o.x0; g=q+.28; bd=f.pic(f'num{num}',f'번호 {num}',x-34,722,68); f.pop(bd,g,.3,1.35); l1=f.text(a1,x-155,800,310,56,22,INK,'c'); l2=f.text(a2,x-155,858,310,44,16,'5B5346','c'); say(g+.06,l1,0,34,.3); say(g+.12,l2,0,34,.3); lab[n]=(bd,l1,l2); shb=shadow(q+.3,x,706,230); lab[n]+=(shb,)
    t4=t3+.05+6*.23+.42
    for k,n in enumerate(['lid','ring','inner','copper','shell','base']): f.path(ob[n],t4+k*.06,.42,hop(46),.1,.1)
    t5=t4+.95
    for k,n in enumerate(['inner','copper','shell','base','ring','lid']):
        o=ob[n]; B=back[n]; q=t5+k*.13; up=np.array([0,{'base':150}.get(n,-210)]); [f.hide(z,q-.05,.12) for z in lab[n]]; f.path(o,q,.24,[(0,0),B*.3+up,B*.9+up,B],.4,.05)
        for m in ['inner','copper','shell','base','ring','lid'][:k+1]: f.path(ob[m],q+.245,.10,[back[m],back[m]+[0,16],back[m]+[0,16],back[m]])
        shake(q+.24,7)
    f.hide(ti,t5+.3,.2); t6=t5+5*.13+.36; f2=f.pic('flash','섬광',CX-600,CY-600,1200); f.pop(f2,t6-.02,.16,1.2); f.hide(f2,t6+.12,.3); burst(t6,CX,CY,20)
    # ======================================================== 4. warm from morning to night
    t=t6+.36; plate('day',t,'left','눈 덮인 숲, 아침',3.1,1.09); day=f.bg; ng=f.pic('bg_night.jpg','눈 덮인 숲, 밤',-60,-34,2040); f.show(ng,t+1.25,1.3); f.scale(ng,t+.45,3.1,1.09); [f.hide(o,t) for o in ob.values()]
    for i in range(54):
        L=i%9; s,dd=((230,.75),(120,1.3))[L] if L<2 else (14+rs.rand()*26,2.2+rs.rand()*1.3); o=f.pic(f'flake{2 if L<2 else rs.randint(2)}','눈송이',rs.randint(0,2200),-240,s); f.path(o,t+.1+rs.rand()*2.6,dd,[(0,0),(-dd*60,420),(-dd*130,860),(-dd*190,1420)],0,0)
    TX=1330; ck=[f.pic(n,l,1560,350,330) for n,l in (('clock','시계'),('hand_h','시침'),('hand_m','분침'))]; [f.pop(o,t+.5,.36,1.2) for o in ck]; f.rot(ck[1],t+.95,1.8,330); f.rot(ck[2],t+.95,1.8,360*11)
    sh=shadow(t+.75,TX,CY+314*S,480); w4,te=fly('B',t); shake(te-.15,14); dust(te-.12,TX,CY+310*S,200,7); steam(te-.05,TX,140,5,1.05,.42)
    vs=f.pic('shadow','글자 뒤 그늘',-260,330,1300); f.show(vs,t+.4,.4)
    c1=f.text('아침에 담아\n저녁까지 따뜻하게',150,410,800,272,50,'FFFFFF',name='보온 문구'); say(t+.5,c1); c2=f.text('밖이 추울수록 더 고마운 온기',150,700,800,64,26,'FFE3BC'); say(t+.7,c2); f.path(w4,t+2.0,.38,hop(54),.1,.1); dust(t+2.28,TX,CY+310*S,150,5)
    # ======================================================== 5. upside down above a laptop
    t=t+3.0; plate('aqua',t,'down','청록 스튜디오',3.3,1.07); UX=540; w5,te=fly('C',t); shake(te-.2,16); sl=shadow(t+.5,UX,1050,900); lp=f.pic('laptop','노트북',UX-290,742,580,'노트북'); f.show(lp,t+.32); f.path(lp,t+.32,.34,[(-1100,0),(0,0)],.1,.3); f.path(lp,t+.66,.2,[(0,0),(22,0),(22,0),(0,0)])
    f.o.remove(lp); f.o.insert(f.o.index(f.pic('drop','물방울 자리',-200,-200,10)),lp); f.o.pop()
    for k in range(6): f.path(w5,te+.14+k*.14,.14,[(0,0),(0,52),(0,52),(0,52),(0,-8),(0,-8),(0,0)],.2,.2)
    c1=f.text('거꾸로 흔들어도\n한 방울도',980,252,840,272,50,'FFFFFF',name='밀폐 문구'); say(t+.55,c1,70); c2=f.text('0',980,545,210,300,140,'FFD45A'); f.pop(c2,t+1.45,.4,1.5); shake(t+1.65,12); c3=f.text('가방 속 노트북도 안심',1195,672,660,64,28,'E2F8F4'); say(t+1.75,c3,70); dr=f.pic('drop','물방울',1130,-130,90); f.path(dr,t+1.15,.34,[(0,0),(-85,690)],.5,0); f.hide(dr,t+1.47,.04)
    # ======================================================== 6. outweighed by a feather
    t=t+2.85; plate('must',t,'right','겨자색 스튜디오',4.2,1.06); PX_,PY=1250,760; LX=PX_-300; rad=math.radians(8); sh=shadow(t+.4,PX_,945,900); fc=f.pic('fulcrum','받침',PX_-115,PY-8,230); f.pop(fc,t+.3,.3,1.2); pi=Image.open(f'{A}/plank_l.png'); pw=900*pi.width/1800; ph=pw*pi.height/pi.width
    pl=f.pic('plank_l','널빤지',PX_-pw/2,PY-ph/2-2,pw); f.show(pl,t+.3,.12); pr=f.pic('plank_r','널빤지 (기운 뒤)',PX_-pw/2,PY-ph/2-2,pw); w6,te=fly('D',t); dust(te-.1,LX,PY+30,130,5); shake(te-.1,12); TF=t+1.95
    ft=f.pic('feather','깃털',PX_+300-170,PY-150,340); q=[np.array(z,float) for z in ((-60,-900),(230,-760),(230,-690),(30,-620),(-170,-550),(-190,-470),(20,-400),(190,-340),(170,-260),(20,-200),(-90,-150),(-60,-60),(0,-76))]; f.show(ft,t+.5); f.path(ft,t+.5,TF-t-.5,q,0,.1)
    f.rot(pl,TF,.12,16); f.show(pr,TF+.12); f.hide(pl,TF+.13); f.path(ft,TF,.12,[(0,-76),(0,8)]); w7,te=fly('E',TF); shake(TF+.38,24); dust(te-.12,LX,PY-45,140,6); burst(TF+.02,LX,PY-60,14,size=(30,90)); f.path(ft,te-.1,.34,[(0,8),(0,-50),(0,-50),(0,8)])
    c1=f.text('깃털만큼\n가볍게',150,270,640,300,56,INK,name='무게 문구'); say(t+.5,c1); c2=f.text('들고 있는 걸 잊을 정도로',150,590,700,64,26,'5E3A08'); say(t+.7,c2)
    # ======================================================== 7. the whole family
    t=te+.5; plate('coral',t,'up','하늘색 스튜디오',6.0,1.05); X=[360,660,960,1260,1560]; K=['navy','forest','terra','mustard','cream']; s7=.66; BY=930; cy=719; nm=[f.pic(f'name{i}',c,x,0,330,c) for i,(c,x) in enumerate((('온',665),('기',925)))]; fam={}
    for i,x in enumerate(X): shadow(t+.5+abs(i-2)*.12,x,BY+2,300,.2)
    for i in (1,3,0,4):
        o=fam[i]=still('t_'+K[i],f'온기 {K[i]}',X[i],cy,s7); q=t+.16+abs(i-2)*.14+(i>2)*.06; sd=-1 if i<2 else 1; f.show(o,q); f.path(o,q,.46,[(sd*1000,-80),(sd*600,-560),(sd*130,-560),(0,0)],.05,.0); f.path(o,q+.46,.24,squash(18)); dust(q+.44,X[i],BY,130,5); shake(q+.45,7)
    w8,te=fly('F',t); f.path(w8,te+.02,.2,squash(14)); dust(te-.05,CX,BY,150,6)
    for i,o in enumerate(nm): q=t+1.0+i*.13; f.show(o,q,.05); f.path(o,q,.22,[(0,-420),(0,0)],.3,0); f.path(o,q+.22,.26,[(0,0),(0,-30),(0,-30),(0,0)]); shake(q+.2,8)
    c1=f.text('당신의 하루에, 온기 한 잔',360,322,1200,90,40,INK,'c'); say(t+1.4,c1,0,46); c2=f.text('다섯 가지 색으로 만나보세요',460,972,1000,70,28,'24507A','c'); say(t+1.65,c2,0,46); tw=t+2.1
    for i in (0,1,2,3,4): f.path(w8 if i==2 else fam[i],tw+i*.09,.40,hop(70),.1,.1)
    w9,te=fly('G',tw+.85); f.path(w9,te+.02,.2,squash(14)); dust(te-.05,CX,BY,150,6)
    for i in (0,1,3,4): f.path(fam[i],te+.0+abs(i-2)*.08,.36,hop(40),.1,.1)
    for i in range(46):
        s=34+rs.rand()*46; near=i%15==0; s=120 if near else s; dd=1.6 if near else 3.2+rs.rand()*2.6; o=f.pic(f'conf{i%6}','색종이',rs.randint(0,1900),-200,s); f.path(o,t+1.0+rs.rand()*2.6,dd,[(0,0),(110,420),(-110,840),(50,1420)],0,0,'inf')
    return f,te+2.3
NOTE='슬라이드 쇼(F5)를 시작하면 처음부터 끝까지 자동으로 재생됩니다. 온기는 가상의 제품이고 문구는 예시입니다. 큰 글자 "온기"와 제품에 인쇄된 로고를 뺀 문구는 글상자라 바로 고쳐 쓸 수 있습니다.'
if __name__=='__main__':
    F,END=film()
    if sys.argv[1:2]==['video']: render(F,END,sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 60,int(sys.argv[4]) if len(sys.argv)>4 else 1920)
    else: F.save(OUT,'온기 텀블러 소개',NOTE,'0E2F27'); print(len(F.o),'objects',len(F.fx),'effects',os.path.getsize(OUT)//1024,'KB, seconds',round(END,1))
