"""온기 tumbler: one slide, one continuous take.   film.py -> pptx    film.py video out.mp4 [fps] [width]   (KR_FONT = a Korean bold .ttf for the video)"""
import os, sys, math, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','2027_red_goat_film','src'))
from kit import Film, render, W, H, Image
A=os.path.join(HERE,'..','assets'); OUT=os.path.join(HERE,'..','product_tumbler_film.pptx'); rs=np.random.RandomState(11)
INK,CRM,TER='1C2340','FFF7E6','C63F1E'; hop=lambda h:[(0,0),(0,-h),(0,-h),(0,-h),(0,-h*.25),(0,h*.14),(0,0)]; squash=lambda d:[(0,0),(0,d),(0,d),(0,d),(0,-d*.3),(0,-d*.3),(0,0)]
def film():
    f=Film(A); CX,CY=960,500
    def tum(n,name,cx,cy,s): return f.pic('t_'+n,name,cx-180*s,cy-380*s,360*s,'보온 텀블러')
    def sheet(n,t,d,name):            # a painted sheet of paper slides over everything
        o=f.pic('sheet_'+n,name,-320,-240,2560); v={'up':(0,1500),'left':(2450,120),'down':(0,-1500),'right':(-2450,-120)}[d]; f.show(o,t); f.path(o,t,.52,[v,(0,0)],.12,.7); return o
    def say(t,o,dx=-70,dy=0,d=.5): f.show(o,t,d*.8); f.path(o,t,d,[(dx,dy),(0,0)],0,.85)
    def unsay(t,o): f.hide(o,t,.25)
    def burst(t,cx,cy,n,r=1250,size=(.6,1.6)):
        for i in range(n):
            th=rs.rand()*6.283; c=np.array([math.cos(th),math.sin(th)]); e=np.array([cx,cy])+c*(r+rs.rand()*250); s=size[0]+rs.rand()*(size[1]-size[0]); o=f.pic(f'dab{rs.randint(5)}','물감',e[0]-55*s,e[1]-32*s,110*s); v=np.array([cx,cy])-e; q=t+rs.rand()*.1; f.show(o,q); f.path(o,q,.7+rs.rand()*.8,[v,v*.35,v*.14,(0,0)],0,.55)
    def puff(t,cx,cy,n=6,up=70,sp=170):   # little splashes that drop below the slide
        for i in range(n):
            s=.4+rs.rand()*.7; o=f.pic(f'dab{[2,1,3][i%3]}','튐',cx-55*s,1120,110*s); dx=(i-(n-1)/2)/n*2*sp; y=cy-1120; f.show(o,t); f.path(o,t,.6+rs.rand()*.35,[(0,y),(dx*.5,y-up*2),(dx,y-up),(dx*1.7,0)])
    def steam(t,cx,cy,n,s=1.,loop=1,every=.42):
        for i in range(n):
            x=cx+(i%3-1)*34*s; o=f.pic(f'steam{i%3}',f'김 {i+1}',x-60*s,cy-250*s,120*s); q=t+i*every
            for k in range(loop if loop!='inf' else 1): f.show(o,q+k*n*every,.45); f.path(o,q+k*n*every,1.5,[(0,50),(12,-20),(-12,-80),(0,-130)],0,.2); f.hide(o,q+k*n*every+.85,.65)
    # ======================================================== 1. beans gather into the shape of the product
    f.pic('sheet_forest','짙은 초록 종이',-320,-240,2560)
    for i in range(26):
        s=.25+rs.rand()*.6; o=f.pic(f'snow{i%3}','눈송이',rs.randint(0,1950),-80,64*s); f.path(o,rs.rand()*2.2,3.6+rs.rand()*2.6,[(0,0),(-60,420),(-130,820),(-180,1240)],0,0,2)
    a=f.text('추운 아침,',150,410,520,90,40,CRM); say(.05,a); b=f.text('따뜻함이 모이면',1290,500,560,90,40,'FFC95C'); say(1.5,b,70)
    al=np.array(Image.open(f'{A}/t_terra.png').getchannel('A').resize((360,760)))>128; al=al&(np.arange(760)[:,None]>78); q=np.argwhere(al)[:,::-1].astype(float); q=q[rs.permutation(len(q))[:9000]]; d=np.full(len(q),1e9); i=0; P=[]
    for _ in range(165): P.append(q[i]); d=np.minimum(d,((q-q[i])**2).sum(1)); i=int(d.argmax())
    P=np.array(P)+[CX-180,CY-380]; order=np.argsort(-P[:,1]+rs.rand(len(P))*150); TB=3.95
    for k,j in enumerate(order):
        p=P[j]; s=52+rs.rand()*14; o=f.pic(f'bean{k%3}',f'원두 {k+1:03d}',p[0]-s/2,p[1]-s/2,s); th=rs.rand()*6.28; side=(-1)**k; v=np.array([side*(1050+rs.rand()*200),-500+rs.rand()*600]) if k%3 else np.array([rs.randint(-700,700),-p[1]-120.]); t=.05+2.6*k/len(P)+rs.rand()*.08; dd=.85+rs.rand()*.35
        f.show(o,t); f.path(o,t,dd,[v,v*.55+[0,-190],v*.16+[-side*60,-130],(0,0)],0,.45); f.rot(o,t,dd,side*(180+rs.randint(0,2)*180))
        e=(p-[CX,CY]); e=e/np.linalg.norm(e+1e-6)*(1150+rs.rand()*300)+rs.randn(2)*120; f.path(o,TB+rs.rand()*.05,.6+rs.rand()*.35,[(0,0),e*.5,e*.8,e],0,.3)
    unsay(3.55,a); unsay(3.55,b); [(f.o.remove(z),f.o.append(z)) for z in (a,b)]          # captions above the beans
    # ======================================================== 2. the product and its name
    t=TB; ds=f.pic('disc','노란 원',CX-470,CY-470,940); f.pop(ds,t,.5,1.12); nm=[f.pic(f'name{i}',c,x,265,560,c) for i,(c,x) in enumerate((('온',150),('기',1235)))]
    hero=tum('terra','온기 텀블러',CX,CY,1.16); f.pop(hero,t-.03,.45,1.2); burst(t,CX,CY,34)
    for i,o in enumerate(nm): f.pop(o,t+.28+i*.2,.42,1.22)
    f.rot(hero,t+.5,.11,-4,True,1); f.rot(hero,t+.72,.10,3,True,1); tg=f.text('손안의 작은 난로',560,965,800,76,30,CRM,'c'); say(t+.85,tg,0,50)
    steam(t+.75,CX,120,5,1.1); f.path(hero,t+1.35,.36,hop(40),.1,.1); [f.path(o,t+1.45+i*.1,.36,hop(46),.1,.1) for i,o in enumerate(nm)]
    # ======================================================== 3. taken apart, piece by piece
    t=6.55; sheet('cream',t,'up','크림색 종이'); h2=tum('terra','온기 텀블러 (분해 전)',CX,CY,1.16); f.show(h2,t); f.hide(hero,t); f.scale(h2,t+.3,.4,.98/1.16,.2,.4)
    ti=f.text('하나하나 이유가 있습니다',360,48,1200,90,38,INK,'c'); say(t+.5,ti,0,-60)
    S=.98; col=[200,510,810,1110,1410,1720]; info=[('inner',3,'스테인리스 안쪽','음료가 닿는 면'),('copper',4,'구리 단열층','열을 되돌려 보냄'),('shell',5,'겉면','눈 덮인 산 그림'),('base',6,'고무 바닥','미끄럼 방지'),('ring',2,'밀폐 링','틈을 꽉 막음'),('lid',1,'손잡이 뚜껑','가방에 쏙 걸기')]; midy=dict(lid=78,ring=153,inner=388,copper=408,shell=412,base=670)
    ob={}; t3=t+.98
    for k,(n,num,_,_) in enumerate(info): x=col[num-1]; y=455-(midy[n]-380)*S; ob[n]=f.pic('p_'+n,n,x-180*S,y-380*S,360*S); ob[n].x0=x; ob[n].y0=y
    f.hide(h2,t3); back={}
    for n,o in ob.items(): back[n]=np.array([CX-o.x0,CY-o.y0]); f.show(o,t3)
    lab={}
    for k,n in enumerate(['lid','base','ring','shell','copper','inner']):
        o=ob[n]; num,a1,a2=[(q[1],q[2],q[3]) for q in info if q[0]==n][0]; B=back[n]; q=t3+.06+k*.30; f.path(o,t3,q-t3,[B,B]) if q-t3>.02 else None
        lift={'lid':-210,'ring':-160,'base':60}.get(n,-60); f.path(o,q,.5,[B,B*[.75,1]+[0,lift],B*[.2,.35]+[0,lift*.5],(0,0)],.2,.5); f.rot(o,q,.25,(-1)**k*7,True,1); f.path(o,q+.5,.24,squash(12))
        x=o.x0; g=q+.36; bd=f.pic(f'num{num}',f'번호 {num}',x-34,722,68); f.pop(bd,g,.34,1.3); l1=f.text(a1,x-155,800,310,56,22,INK,'c'); l2=f.text(a2,x-155,858,310,44,16,'5B5346','c'); say(g+.08,l1,0,34,.35); say(g+.16,l2,0,34,.35); lab[n]=(bd,l1,l2); puff(g,x,700,4,40,90)
    t4=t3+.06+6*.30+.55
    for k,n in enumerate(['lid','ring','inner','copper','shell','base']): f.path(ob[n],t4+k*.07,.42,hop(34),.1,.1); f.path(lab[n][0],t4+.1+k*.07,.36,hop(18),.1,.1)
    t5=t4+1.0                                                                                     # and back together
    for k,n in enumerate(['inner','copper','shell','base','ring','lid']):
        o=ob[n]; B=back[n]; q=t5+k*.19; up=np.array([0,{'base':150}.get(n,-190)]); [f.hide(z,q-.05,.14) for z in lab[n]]; f.path(o,q,.34,[(0,0),B*.3+up,B*.9+up,B],.25,.15)
        if n=='lid': f.rot(o,q,.34,-360)
        for m in ['inner','copper','shell','base','ring','lid'][:k+1]: f.path(ob[m],q+.345,.12,[back[m],back[m]+[0,14],back[m]+[0,14],back[m]])
    unsay(t5+.5,ti); t6=t5+5*.19+.36
    # ======================================================== 4. warm from morning to night
    h3=tum('terra','온기 텀블러 (완성)',CX,CY,S); f.pop(h3,t6,.34,1.14,1); [f.hide(o,t6) for o in ob.values()]; burst(t6,CX,CY,22)
    t=t6+.62; sheet('snow',t,'left','눈 오는 날 종이')
    sun=f.pic('sun','해',150,-330,290); moon=f.pic('moon','달',150,-330,270)
    arc=lambda:[(-420,1200),(-120,420),(260,330),(760,330),(1150,330),(1560,460),(1900,1200)]; f.show(sun,t+.25); f.path(sun,t+.25,1.65,arc(),.05,0); f.show(moon,t+1.75); f.path(moon,t+1.75,1.15,[(-420,1200),(-160,700),(40,420),(330,400)],0,.6)
    for i,(x,y,s) in enumerate([(170,330,.7),(420,240,.6),(700,300,.66),(960,230,.55),(1230,290,.62),(1840,420,.8),(90,960,1.1),(880,1040,1.15),(1020,930,.9),(1850,1010,1.15)]): o=f.pic(f'tree{i%4}','나무',x-205*s,y-318*s,330*s); f.pop(o,t+.22+.05*i,.42,1.2); f.rot(o,t+1.2+rs.rand(),.12,(-1)**i*4,True,2)
    for i in range(40): s=.25+rs.rand()*.8; o=f.pic(f'snow{i%3}','눈송이',rs.randint(0,2100),-80,64*s); q=t+.1+rs.rand()*1.3; f.path(o,q,2.2+rs.rand()*1.2,[(0,0),(-60,420),(-190,820),(-300,1240)],0,0,1)
    TX=1330; fl=f.pic('floor','그림자',TX-330,815,440); f.show(fl,t+.5,.3); ck=f.pic('clock','시계',1575,390,300); f.pop(ck,t+.45,.45,1.2); hh=f.pic('hand_h','시침',1575,390,300); hm=f.pic('hand_m','분침',1575,390,300); [f.pop(o,t+.55,.35,1.1) for o in (hh,hm)]; f.rot(hh,t+.95,1.95,330); f.rot(hm,t+.95,1.95,360*11)
    h4=tum('terra','온기 텀블러 (보온)',TX,CY,S); f.show(h4,t); f.hide(h3,t); f.path(h4,t,.04,[(CX-TX,0)]*2); f.path(h4,t+.04,.55,[(CX-TX,0),(CX-TX+120,-190),(-90,-190),(0,0)],.2,.2); f.rot(h4,t+.04,.55,360); f.path(h4,t+.6,.24,squash(16)); puff(t+.6,TX,830); steam(t+.75,TX,150,6,1.15,1,.38)
    c1=f.text('아침에 담아\n저녁까지 따뜻하게',150,420,760,262,48,INK,name='보온 문구'); say(t+.5,c1); c2=f.text('밖이 추울수록 더 고마운 온기',150,696,800,64,25,'2B4A6B'); say(t+.75,c2); f.path(h4,t+2.2,.4,hop(44),.1,.1)
    for k in range(3): f.rot(h4,t+1.15+k*.45,.1,(-1)**k*2.5,True,1)
    # ======================================================== 5. upside down
    t=t+3.45; sheet('aqua',t,'down','청록 종이'); UX,UY=540,395; h5=tum('terra','온기 텀블러 (거꾸로)',UX,UY,.84); f.show(h5,t); f.hide(h4,t); B=np.array([TX-UX,CY-UY]); f.path(h5,t,.05,[B,B]); f.path(h5,t+.05,.62,[B,B*.7+[0,-330],B*.2+[0,-260],(0,0)],.15,.2); f.scale(h5,t,.01,S/.84); f.scale(h5,t+.05,.6,.84/S); f.rot(h5,t+.05,.62,-540); f.path(h5,t+.68,.24,squash(18))
    gs=.50; gp=f.pic('goat_stand','걱정하는 산양',UX-500*gs,1050-643*gs,920*gs,'텀블러 아래에서 올려다보는 산양'); f.show(gp,t+.45); f.path(gp,t+.45,.55,[(-900,0),(-600,-190),(-200,-190),(0,0)],.1,.2); f.path(gp,t+1.0,.22,squash(14)); puff(t+1.0,UX,1040,5)
    for k in range(5): f.path(h5,t+1.15+k*.2,.2,[(0,0),(0,44),(0,44),(0,44),(0,-8),(0,-8),(0,0)],.2,.2)
    for k in range(2):
        for j,x in enumerate((UX-250,UX+150)): o=f.pic(f'shake{j}','흔들림',x,250,110); f.show(o,t+1.2+k*.5,.05); f.hide(o,t+1.42+k*.5,.15)
    c1=f.text('거꾸로 흔들어도\n한 방울도',980,262,820,262,48,'FFFFFF',name='밀폐 문구'); say(t+.55,c1,70); c2=f.text('0',980,540,200,300,130,'FFD45A'); f.pop(c2,t+1.5,.45,1.35); c3=f.text('가방 속 노트북도 안심',1185,668,660,64,26,'EAFBF7'); say(t+1.75,c3,70); f.path(gp,t+2.2,.42,hop(90),.1,.1); f.path(gp,t+2.64,.36,hop(60),.1,.1); f.path(c2,t+2.25,.4,hop(40),.1,.1)
    # ======================================================== 6. light as a feather
    t=t+3.35; sheet('must',t,'right','겨자색 종이'); PX_,PY=1250,760; LX=PX_-300; s6=.60; rest=8; rad=math.radians(rest); hy=PY-math.sin(rad)*300-8-310*s6; lo=PY+math.sin(rad)*300-8-310*s6
    fc=f.pic('fulcrum','받침',PX_-105,PY+2,210); pl=f.pic('plank','널빤지',PX_-430,PY-43,860); f.pop(fc,t+.3,.35,1.2); f.show(pl,t+.38,.1); f.rot(pl,t+.38,.01,-rest); h6=tum('terra','온기 텀블러 (가벼움)',LX,hy,s6); dn=np.array([0,lo-hy]); f.show(h6,t); f.hide(h5,t); f.scale(h6,t,.01,.84/s6); f.scale(h6,t+.05,.55,s6/.84); B=np.array([UX-LX,UY-hy]); f.path(h6,t,.05,[B,B]); f.path(h6,t+.05,.6,[B,B*.7+[0,-260],dn*.5+B*.1+[0,-420],dn],.15,.1); f.rot(h6,t+.05,.6,540); f.rot(h6,t,.01,180); puff(t+.66,LX,PY,5)
    ft=f.pic('feather','깃털',PX_+300-150,PY-105-36+42,300); TF=t+2.0; f.show(ft,t+.62); q=[np.array(z,float) for z in ((-60,-900),(230,-760),(230,-690),(30,-620),(-170,-550),(-190,-470),(20,-400),(190,-340),(170,-260),(20,-200),(-90,-150),(-60,-60),(0,-72))]; f.path(ft,t+.62,TF-t-.62,q,0,.15); [f.rot(ft,t+.62+i*.34,.34,a) for i,a in enumerate((16,-30,26,-12))]
    f.rot(pl,TF,.16,2*rest); f.path(ft,TF,.16,[(0,-72),(0,math.sin(rad)*300-30)]); f.path(h6,TF,.95,[dn,(0,-560),(0,-560),(0,0)],0,0); f.rot(h6,TF+.04,.86,360); f.path(h6,TF+.96,.24,squash(14)); f.rot(pl,TF+.96,.1,-3,True,1); puff(TF+.96,LX,PY-40,6); f.path(ft,TF+.98,.3,[(0,math.sin(rad)*300-30),(0,math.sin(rad)*300-80),(0,math.sin(rad)*300-80),(0,math.sin(rad)*300-30)])
    c1=f.text('깃털만큼\n가볍게',150,290,620,280,52,INK,name='무게 문구'); say(t+.5,c1); c2=f.text('들고 있는 걸 잊을 정도로',150,584,700,64,25,'6B4410'); say(t+.75,c2); burst(TF+.02,PX_+300,PY-20,10,1300,(.4,.9))
    # ======================================================== 7. the whole family
    t=TF+1.75; sheet('coral',t,'up','산호색 종이'); nm=[f.pic(f'name{i}',c,x,8,310,c) for i,(c,x) in enumerate((('온',690),('기',925)))]
    K=['navy','forest','terra','mustard','cream']; X=[360,660,960,1260,1560]; s7=.66; BY=930; cy=BY-310*s7-6; fam=[]
    for i,x in enumerate(X): o=f.pic('floor','그림자',x-215,BY-48,300); f.show(o,t+.55+abs(i-2)*.16,.2)
    for i in (2,1,3,0,4):
        o=tum(K[i],f'온기 {K[i]}',X[i],cy,s7); fam.append((i,o)); q=t+.06+abs(i-2)*.17+(i>2)*.07
        if i==2: f.show(o,t); f.hide(h6,t); f.scale(o,t,.01,s6/s7); f.scale(o,q,.5,s7/s6); B=np.array([LX-X[2],hy-cy]); f.path(o,t,q-t,[B,B]); f.path(o,q,.5,[B,B*.7+[0,-300],[0,-330],(0,0)],.15,.15); f.rot(o,q,.5,360)
        else: f.show(o,q); sd=-1 if i<2 else 1; f.path(o,q,.56,[(sd*900,60),(sd*560,-420),(sd*120,-420),(0,0)],.1,.1); f.rot(o,q,.56,-sd*360)
        f.path(o,q+.57,.24,squash(16)); puff(q+.55,X[i],BY,5,50,110)
    for i,o in enumerate(nm): f.pop(o,t+1.0+i*.14,.42,1.25)
    c1=f.text('당신의 하루에, 온기 한 잔',360,318,1200,90,38,'FFFFFF','c'); say(t+1.3,c1,0,46); c2=f.text('다섯 가지 색으로 만나보세요',460,978,1000,70,27,'5A1A10','c'); say(t+1.6,c2,0,46); burst(t+1.05,CX,300,40)
    fam.sort(key=lambda q:q[0])
    for r in range(2):
        for i,o in fam: f.path(o,t+2.15+r*.95+i*.1,.42,hop(58),.1,.1)
    f.rot(fam[2][1],t+4.1,.5,360); f.path(fam[2][1],t+4.1,.5,[(0,0),(0,-170),(0,-170),(0,0)]); f.path(fam[2][1],t+4.61,.24,squash(16)); [f.path(o,t+4.3+i*.1,.38,hop(26),.1,.1) for i,o in enumerate(nm)]
    for i in range(30): s=.35+rs.rand()*.6; o=f.pic(f'dab{i%5}','색종이',rs.randint(0,1900),-90,110*s); dd=3.5+rs.rand()*3; f.path(o,t+1.1+rs.rand()*3,dd,[(0,0),(90,400),(-90,800),(40,1240)],0,0,'inf'); f.rot(o,t+1.1,1.3+rs.rand(),360,False,'inf')
    return f,t+6.4
NOTE='슬라이드 쇼(F5)를 시작하면 처음부터 끝까지 자동으로 재생됩니다. 온기는 가상의 제품이고 문구는 예시입니다. 큰 글자 "온기"를 뺀 모든 문구는 글상자라 바로 고쳐 쓸 수 있습니다(홈 > 선택 > 선택 창에서 이름으로 찾기).'
if __name__=='__main__':
    F,END=film()
    if sys.argv[1:2]==['video']: render(F,END,sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 60,int(sys.argv[4]) if len(sys.argv)>4 else 1920)
    else: F.save(OUT,'온기 텀블러 소개',NOTE,'17493D'); print(len(F.o),'objects',len(F.fx),'effects',os.path.getsize(OUT)//1024,'KB, seconds',round(END,1))
