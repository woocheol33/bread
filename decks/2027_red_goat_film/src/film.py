"""2027: the red horse runs in, one brush stroke, and it is the red goat. One slide, one continuous take.
film.py -> ../2027_red_goat_film.pptx      film.py preview out.mp4 [fps]"""
import os, sys, math, subprocess, numpy as np
from multiprocessing import Pool
from kit import Film, Player, W, H
HERE=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(HERE,'..','assets'); OUT=os.path.join(HERE,'..','2027_red_goat_film.pptx')
SL=.17; L=lambda x,o=0:1005-SL*x+o; rs=np.random.RandomState(5); V=np.array([-3000,3000*SL])
PAD=70
def film():
    f=Film(A); T1,T2=2.7,6.5                                    # camera move
    SW=7.25; TS=SW+.50; TR=SW+.92                                          # brush stroke, and the moment hidden under it
    f.pic('paper1.jpg','눈밭',0,0,W)
    tree=lambda o,x,y,s: f.pic(f'tree{o%4}',f'나무 {o+1:02d}',x-205*s,y-318*s,330*s)
    # ---- trees. rest: where they stand when the camera stops, first: already there in the opening shot
    first=sorted([(150,250,.8),(430,170,.66),(760,330,.86),(1010,190,.7),(1290,420,.92),(1560,230,.78),(1790,330,.9),(330,560,1.0),(620,690,1.05),(1450,110,.6)],key=lambda q:q[1])
    rest=sorted([(95,330,.86),(300,210,.72),(560,150,.62),(860,135,.6),(1180,95,.55),(1800,205,.8),(1860,470,.95),(1480,150,.62),(90,640,1.0)],key=lambda q:q[1])
    passing=sorted([(x+rs.randint(-60,60),max(140,L(x)-170-rs.randint(0,520)),.7+rs.rand()*.35) for x in np.linspace(-2500,-250,12)],key=lambda q:q[1]); n=0
    for i,(x,y,s) in enumerate(first): o=tree(n,x,y,s); n+=1; f.pop(o,.05+.10*((i*7)%10)+rs.rand()*.06,.5,1.2); f.path(o,T1,T2-T1,[(0,0),V],.3,.35)
    back=[q+(1,) for q in rest]+[q+(0,) for q in passing]
    for x,y,s,_ in sorted(back,key=lambda q:q[1]): o=tree(n,x,y,s); n+=1; f.show(o,T1); f.path(o,T1,T2-T1,[-V,(0,0)],.3,.35)
    # ---- 2026
    CX=[390+385*i for i in range(4)]; BASE=[L(x,-113) for x in CX]; dig=lambda a,i,c:f.pic(a+c,f'숫자 {c}',CX[i]-280,BASE[i]-435,470,c)
    old=[dig('a',i,c) for i,c in enumerate('2026')]
    for o in old: f.show(o,T1); f.path(o,T1,T2-T1,[-V,(0,0)],.3,.35)
    for i,o in enumerate(old): f.path(o,T2+.02+i*.07,.34,[(0,0),(0,-34),(0,-34),(0,-34),(0,-10),(0,4),(0,0)],.1,.1)
    # ---- the horse: a paper puppet of seven pieces
    S=.95; HW=560; u=HW/1500; bx,by=960-(HW/2+PAD)*S,L(960,62)-(HW*1235/1500+PAD)*S; R=HW*.56; pv={'hb':(330,650),'hf':(560,690),'fb':(1050,680),'ff':(1165,670)}
    sh=f.pic('shadow','말 그림자',bx-10,L(960,62)-95,600*S*.98)
    q=lambda n,lab:f.pic('horse_'+n,lab,bx+((pv[n][0]*u+PAD)-R)*S,by+((pv[n][1]*u+PAD)-R)*S,2*R*S)
    tail=f.pic('horse_tail','말 꼬리',bx,by,(HW+2*PAD)*S); hf=q('hf','말 뒷다리 (뒤)'); ff=q('ff','말 앞다리 (뒤)'); body=f.pic('horse_body','적마',bx,by,(HW+2*PAD)*S,'붉은 말'); hb=q('hb','말 뒷다리 (앞)'); fb=q('fb','말 앞다리 (앞)')
    horse=[tail,hf,ff,body,hb,fb]; T0=1.45; RUN=1.25; ST=.21; f.show(horse+[sh],T0); rl=(-1450,1450*SL)
    f.path(horse+[sh],T0,RUN,[rl,(0,0)],0,.35)
    nb=int((T2+.05-T0-RUN)/(2*ST)); f.path(horse,T0+RUN,2*ST,[(0,0),(3,-24),(8,-24),(8,-6),(8,10),(-2,10),(0,0)],0,0,nb); TE=T0+RUN+nb*2*ST
    nl=(SW-.1-T0)/(2*ST)
    for o,d,t in ((hb,-58,0),(hf,-44,.05),(fb,-52,.13),(ff,-46,.18)): f.rot(o,T0+t,ST,d,True,math.ceil(nl))
    f.rot(tail,T0,ST*1.5,7,True,int(nl/1.5))
    f.path(horse+[sh],TE,SW-TE,[(0,0),(-105,18)],.2,.7)           # pulls back ...
    JP=.46                                                       # ... and leaps, the stroke catches it in the air
    f.path(horse,SW-.06,JP,[(-105,18),(-70,-60),(-20,-150),(25,-175)],.25,.25); f.path(sh,SW-.06,JP,[(-105,18),(25,10)],.2,.3); f.rot(body,SW-.06,JP,-5)
    for i in range(14):                                          # snow kicked up by the hooves
        s=.5+rs.rand()*.8; x=bx+130+rs.rand()*260; y=L(x,50)+rs.randint(-20,24); o=f.pic(f'dab{i%2}',f'튀는 눈 {i+1:02d}',x,y,110*s); t=T0+.5+rs.rand()*.5; d=.38+rs.rand()*.25; l=230+rs.rand()*330
        f.show(o,t); f.path(o,t,d,[(0,0),(-l*.4,-60-rs.rand()*70),(-l*.8,-20),(-l,l*SL)],0,.3,int((SW+.3-t)/d)); f.hide(o,SW+.35)
    # ================================================================ under the stroke everything changes
    g=f.pic('paper2.jpg','아침 눈밭',0,0,W); f.show(g,TS)
    sun=f.pic('sun','해',1270,-110,600); f.show(sun,TS); f.path(sun,TR,1.5,[(0,420),(0,0)],0,.8)
    for i,(x,y,s) in enumerate(rest): o=tree(n,x,y,s); n+=1; f.show(o,TS); f.rot(o,TR+.12,.10,(-1)**i*4,True,2)
    new=[dig('b',i,c) for i,c in enumerate('2027')]
    for i,o in enumerate(new): f.pop(o,TR+.04+i*.06,.42,1.28)
    for i in range(54):                                          # burst
        th=rs.rand()*2*math.pi; c=np.array([math.cos(th),math.sin(th)]); e=np.array([960,560])+c*(1220+rs.rand()*200); s=.8+rs.rand()*1.3; o=f.pic(f'dab{i%5}',f'물감 {i+1:02d}',e[0]-55*s,e[1]-32*s,110*s); v=np.array([960,560])-e
        t=TR-.04+rs.rand()*.12; f.show(o,t); f.path(o,t,.65+rs.rand()*.8,[v,v*.3,v*.12,(0,0)],0,.55)
    # ---- the goat: a big leaping one, then hops along the numbers
    gw=810; gy=-1300; big=f.pic('goat_leap','적양 (등장)',960-gw/2,gy,gw,'뛰어오르는 붉은 산양');  t=SW+1.03
    hc=np.array([960+25,by+(PAD+HW*1295/1500/2)*S-175]); mid=np.array([960,gy+big.h/2]); D=hc-mid          # the goat is born exactly where the horse was
    f.pop(big,t,.40,1.16,1); f.path(big,t,1.6,[D,D+[0,-45],D+[0,-30],D+[0,-5]],0,.75); t+=1.65
    k=.5; top=[b-360+42 for b in BASE]; gs=gw*k; foot=(150+493)*k; cx0=gs/2+8
    rx,ry=CX[3]-cx0,top[3]-foot; stand=f.pic('goat_stand','적양',rx,ry,gs,'숫자 7 위에 선 붉은 산양'); leap=f.pic('goat_leap','적양 (도약)',rx,-700,gs); P=lambda i:np.array([CX[i]-CX[3],top[i]-top[3]]); up=np.array([0,ry+700])
    def land(i,t):
        f.path(new[i],t,.34,[(0,0),(0,20),(0,20),(0,20),(0,-5),(0,-5),(0,0)],0,.2); a=P(i); f.show(stand,t); f.path(stand,t,.34,[a,a+[0,20],a+[0,20],a+[0,20],a+[0,-5],a+[0,-5],a],0,.2)
        for j in range(7):
            x=CX[i]-130+j*42; s=.45+rs.rand()*.5; o=f.pic(f'snow{j%3}',f'숫자 눈 {i+1}-{j+1}',x,1100,64*s); dx=(j-3)*34; y=top[i]-1100; f.show(o,t); f.path(o,t,.9+rs.rand()*.3,[(0,y),(dx*.6,y-120),(dx,y-60),(dx*1.5,0)],0,0)
    E=np.array([CX[0]-cx0+gs/2,top[0]-foot+stand.h/2])-mid; B=D+[0,-5]; HOP=.52
    f.path(big,t,HOP+.06,[B,B+[-130,-300],E+[130,-260],E],.1,.1); f.scale(big,t,HOP+.06,gs/gw); f.rot(big,t,.2,-10); f.rot(big,t+.22,.34,14); t+=HOP+.06; f.hide(big,t); land(0,t)
    for i in range(3):
        t+=.5 if i<2 else .62; a,b=P(i)+up,P(i+1)+up; h=150 if i<2 else 120; f.hide(stand,t); f.show(leap,t); f.path(leap,t,HOP,[a,a+(b-a)*.25+[0,-h-40],a+(b-a)*.7+[0,-h],b],.1,.1); f.rot(leap,t,.22,-14); f.rot(leap,t+.24,.28,14); t+=HOP; f.hide(leap,t); land(i+1,t)
    # ---- greeting, one letter at a time
    x=640; i=0; t+=.15; let=[]
    for ch in '새해 복 많이 받으세요':
        if ch==' ': x+=52; continue
        o=f.pic(f'let{i:02d}',f'글자 {ch}',x-78,L(x,22)-80,156,ch); f.pop(o,t,.4,1.3); t+=.1; let.append(o); x+=124; i+=1
    t+=.45
    for j,o in enumerate(let): f.path(o,t+j*.06,.4,[(0,0),(0,-30),(0,-30),(0,-30),(0,-8),(0,4),(0,0)],.1,.1)
    f.path(stand,t+.1,.4,[(0,0),(0,-46),(0,-46),(0,-46),(0,-10),(0,0),(0,0)],.1,.1)
    # ---- falling snow, all the way through, on top of everything
    for i in range(44):
        s=.22+rs.rand()**2*1.0; o=f.pic(f'snow{i%3}',f'눈송이 {i+1:02d}',rs.randint(0,2100),-90,64*s); d=5+rs.rand()*5-s*1.5; dx=-120-rs.rand()*260; f.path(o,rs.rand()*6,d,[(0,0),(dx*.1,400),(dx*1.1,800),(dx,1260)],0,0,'inf')
    # ---- the stroke itself
    w=3700; sw=f.pic('sweep','붓질',1960,540-w*17/70-150,w); f.show(sw,SW); X=lambda x:np.array([x-1960,(1960-x)*SL*.35])
    f.path(sw,SW,.36,[X(-w-20),X(-900)],.1,.3); f.path(sw,SW+.36,.52,[X(-900),X(-700)]); f.path(sw,SW+.88,.36,[X(-700),X(1960)],.35,0)
    # ---- on the red: the horse's shape turns into the goat's
    ms=[f.pic(f'morph{i}',f'변신 {i+1:02d}',960-gw/2,gy,gw) for i in range(10)]; q=SW+.27
    for i,o in enumerate(ms):
        d=.17 if i==0 else .048; f.show(o,q); f.path(o,q,d+(.03 if i<9 else .5),[D,D+[0,-3]]); f.hide(o,q+d+.012 if i<9 else SW+1.05,.01 if i<9 else .12); q+=d
    f.o.remove(big); f.o.insert(f.o.index(ms[0]),big)
    return f,t+1
NOTE='슬라이드 쇼(F5)를 시작하면 처음부터 끝까지 자동으로 재생됩니다. 클릭할 필요가 없습니다. 끝난 뒤에도 눈은 계속 내리니 그대로 띄워 두셔도 됩니다. 다시 보려면 슬라이드 쇼를 다시 시작하세요.'
F,END=film(); PL=Player(F); FPS=30
def job(n): return PL.frame(n/FPS).tobytes()
if __name__=='__main__':
    if sys.argv[1:2]==['preview']:
        FPS=int(sys.argv[3]) if len(sys.argv)>3 else 30; N=int((END+2.5)*FPS); print('seconds',N/FPS)
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{PL.w}x{PL.h}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(job,range(N),6): ff.stdin.write(b)
        ff.stdin.close(); ff.wait()
    else: F.save(OUT,'2027 적마에서 적양으로',NOTE,'E3E6DA'); print(len(F.o),'objects',len(F.fx),'effects',os.path.getsize(OUT)//1024,'KB, ends',round(END,1))
