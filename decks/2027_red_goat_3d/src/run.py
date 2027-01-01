"""2027, in one run: the red horse gallops through the night, turns into the red goat as it goes, and arrives with the dawn.
run.py crops | run.py | run.py video out.mp4      Built on film.py: same paper, no spin, no cut."""
import os, sys, math, json, numpy as np
import film as B
from film import A, DT, LAY, LY, LH, hop, squash, Film, render, W, H, Image
OUT=os.path.join(B.HERE,'..','2027_red_goat_run.pptx')
def film():
    rs=np.random.RandomState(21); FLM=json.load(open(f'{A}/flights.json')); f=Film(A); cur=[None]; NAME=dict(H='적마 질주',C='적마 달리기',M='달리며 적양으로',G='적양 달리기',N='적양 도약',K='적양 도약')
    TH=.5; TC=TH+33*DT; TM=TC+36*DT; TG=TM+36*DT; TK=TG+36*DT; k=lambda i:TK+i*DT; S0,S1=.85,TK+.25
    def frames(key,idx,t,rep=1,stay=False):
        O=[]
        for i in idx:
            q=f'fl_{key}{i:02d}.png'
            if q not in FLM: O.append(None); continue
            x,y,w=FLM[q]; y+=250*(1-min(1,i/33)**.8) if key=='H' else 0; O.append(f.pic(q,f'{NAME[key]} {i+1:02d}',x,y,w,'붉은 말' if key in 'HC' else '붉은 산양'))
        for r in range(rep):
            for j,o in enumerate(O):
                if o is not None:
                    if stay and r==rep-1 and j==len(O)-1: f.show(o,t)
                    else: f.blink(o,t,DT+.004)
                t+=DT
        return O
    def up(o,i): d=LAY[i]-1950; t=.02+i*.06; f.show(o,t); f.path(o,t,.55,[(d,760),(d,-46),(d,-46),(d,-46),(d,14),(d,0),(d,0)],0,.35)
    scroll=lambda o,i:f.path(o,S0,S1-S0,[(LAY[i]-1950,0),(0,0)],.12,.22)
    layer=lambda i,m:f.pic(f'm{m}{i}',f'{"밤" if m=="n" else "새벽"} 산 {i+1}',1950-LAY[i],LY[i]-LH[i]*.55,LAY[i])
    def fly(o,t,d,P,a=0,b=.5): f.show(o,t); f.path(o,t,d,P,a,b)
    def spark(t,cx,cy,n,sp=260,up_=240):
        for i in range(n): s=26+rs.rand()*50; o=f.pic(f'gold{i%3}','금빛',cx-s/2,1120,s); dx=(rs.rand()-.5)*2*sp; y=cy-1120; fly(o,t,.7+rs.rand()*.5,[(0,y),(dx*.5,y-up_*(.6+rs.rand()*.8)),(dx,y-up_*.4),(dx*1.5,0)],0,0)
    # ------------------------------------------------------------ sky: the night turns into morning while they run
    f.pic('sky_n.jpg','밤하늘',0,0,W)
    for i in range(54): s=10+rs.rand()**2*34; o=f.pic(f'gold{i%2}','별',rs.randint(0,1900),rs.randint(0,540),s); f.pop(o,.02+rs.rand()*.6,.35,1.6); f.hide(o,TM+.1+rs.rand()*1.1,.7)
    mo=f.pic('moon','달',1390,60,290); f.show(mo,.05); f.path(mo,.05,.8,[(160,420),(120,60),(30,-20),(0,0)],0,.7); f.path(mo,TM,2.6,[(0,0),(120,80),(220,300),(260,760)],.4,0); f.hide(mo,TM+1.5,.9)
    for i,(x,y,w) in enumerate(((120,120,460),(760,60,340),(1180,300,420))): o=f.pic(f'cloud_n{i}','밤 구름',x-420,y,w); f.show(o,.15+i*.1,.3); f.path(o,.15+i*.1,TG-.3,[(460+i*60,0),(0,0)],0,.1); f.hide(o,TM+.3+i*.25,.9)
    sk=f.pic('sky_d.jpg','새벽하늘',0,0,W); f.show(sk,TM-.25,2.5)
    ry=f.pic('rays','햇살',-340,-830,2600); f.show(ry,TG+.1,1.6); f.rot(ry,TG+.1,80,360)
    sun=f.pic('sun','해',520,20,880); f.show(sun,TM+.5,1.2); f.path(sun,TM+.5,3.5,[(0,700),(0,420),(0,60),(0,0)],.1,.7)
    for i,(x,y,w) in enumerate(((40,130,470),(1420,70,440),(1340,330,330))): o=f.pic(f'cloud_d{i}','새벽 구름',x,y,w); f.show(o,TM+1.0+i*.3,1.2); f.path(o,TM+1.0+i*.3,8,[(330+i*60,0),(0,0)],0,.5)
    # ------------------------------------------------------------ the paper hills, each in both lights; the years stand between them
    CX=[390+380*i for i in range(4)]; TOP=430; D6=[]; D7=[]; Dn=[]
    def hills(i):
        n=layer(i,'n'); up(n,i); scroll(n,i); d=layer(i,'d'); f.show(d,TM+.05+i*.10,2.0); f.path(d,S0,S1-S0,[(LAY[i]-1950,0),(0,0)],.12,.22); Dn.append(d)
    def years():
        for y,L in (('6','2026'),('7','2027')):
            for j,c in enumerate(L):
                im=Image.open(f'{A}/n{y}_{c}.png'); w=400*im.width/im.height; o=f.pic(f'n{y}_{c}',f'{L}의 {c}',CX[j]-w/2,TOP,w,c)
                if y=='6': D6.append(o); fly(o,TC-.55,3.9,[(2300+j*40,0),(-2300+j*40,0)],.0,.0)
                else: D7.append(o); fly(o,TM+.95,S1-TM-.95,[(2350+j*70,0),(0,0)],.05,.55); f.path(o,S1+j*.05,.36,[(0,0),(-26,0),(-26,0),(-26,0),(8,0),(0,0),(0,0)],0,.2)
    for i in range(3): hills(i)
    years(); hills(3); hills(4)
    for i in range(24):                                                     # trees rush by: blue in the night, red in the morning
        s=230+rs.rand()*200; t=S0+.05+i*.225; m='n' if t<TM+.35 else 'd'; o=f.pic(f'pine_{m}{i%3}','소나무',-760,960-s*1.45,s); f.path(o,t,.88-.2*(s/430),[(2760,0),(0,0)])
    sh=f.pic('shade','그림자',960-330,872,660); f.show(sh,TC,.2); f.hide(sh,TK+4*DT,.2)
    # ------------------------------------------------------------ the run
    frames('H',range(33),TH); frames('C',range(12),TC,3); frames('M',range(36),TM); frames('G',range(12),TG,3); frames('N',range(16),TK); goat=frames('K',range(16,67),k(16),1,True)[-1]
    for i in range(64):                                                     # paper thrown up by the hooves, all the way
        s=34+rs.rand()*80; t=TC-.35+(TK-TC+.3)*(i+rs.rand())/64; o=f.pic(f'bit{i%5}' if i%3 else f'gold{i%3}','발굽 조각',560+rs.rand()*420,1110,s); y=-205+rs.rand()*30; l=420+rs.rand()*560; fly(o,t,.55+rs.rand()*.35,[(0,y),(-l*.35,y-160-rs.rand()*130),(-l*.8,y-90),(-l,0)],0,0)
    for i in range(110):                                                    # and what the horse sheds as it changes: a stream of gold and red behind it, head first
        u=i/110; s=26+rs.rand()**2*90; x,y=1180-620*u+rs.randn()*60,430+rs.rand()*240; o=f.pic(['bit1','gold0','bit0','gold1','bit3','bit2'][i%6],'흩날리는 갈기',-220-rs.rand()*80,y-260+rs.rand()*520,s); dx,dy=x-o.x,y-o.y; a=(rs.rand()-.5)*300; fly(o,TM+.12+1.25*u+rs.rand()*.1,.85+rs.rand()*.75,[(dx,dy),(dx*.72,dy-120+a),(dx*.36,dy*.5+a*1.1),(0,0)],.15,0)
    hills(5)
    for i in range(8): t=S0+.45+i*.66; m='n' if t<TM+.35 else 'd'; o=f.pic(f'pine_{m}{i%3}','눈앞의 소나무',-1000,-60,860); f.path(o,t,.34,[(3100,0),(0,0)])
    # ------------------------------------------------------------ arrival
    def shake(t,a=14,d=.28): [f.path(o,t,d,[(0,0),(a*q,-a*.7*q),(-a*q,a*.6*q),(a*.5*q,a*.5*q),(-a*.4*q,-a*.3*q),(a*.2*q,0),(0,0)],0,.3) for o,q in zip(Dn,(.35,.5,.65,.8,.95,1.2))]
    for j,i in enumerate((16,32,47,62)): f.path(D7[j],k(i)-.02,.36,squash(30),0,.2); shake(k(i),15); spark(k(i),CX[j],TOP+10,14,330,300)
    txt='새해 복 많이 받으세요'; adv=146; gap=58; x=960-(9*adv+3*gap)/2; i=0; L=[]
    for ch in txt:
        if ch==' ': x+=gap; continue
        im=Image.open(f'{A}/w{i}.png'); s=.335; w=im.width*s; h=im.height*s; o=f.pic(f'w{i}',f'글자 {ch}',x+adv/2-w/2,946-h/2,w,ch); q=k(34)+i*.13; f.show(o,q); f.path(o,q,.44,[(0,-1000),(0,-400),(0,-60),(0,0)],.55,0); f.path(o,q+.44,.26,[(0,0),(0,-44),(0,-44),(0,0)]); spark(q+.44,x+adv/2,960,4,120,130); L.append(o); x+=adv; i+=1
    tq=k(67)+.35
    for j,o in enumerate(L): f.path(o,tq+j*.05,.40,hop(40),.1,.1)
    for j,o in enumerate(D7): f.path(o,tq+.35+j*.07,.42,hop(36),.1,.1)
    f.path(goat,tq+.56,.42,hop(36),.1,.1); shake(tq+.9,10)
    for i in range(60):
        th=rs.rand()*6.283; c=np.array([math.cos(th),math.sin(th)]); e=np.array([960,420])+c*(1250+rs.rand()*250); s=46+rs.rand()**1.6*100; o=f.pic(f'bit{i%5}' if i%3 else f'gold{i%3}','새해 종이',e[0]-s/2,e[1]-s/2,s); v=np.array([960,420])-e; n=np.array([-v[1],v[0]])*.25; fly(o,tq+.5+rs.rand()*.1,.8+rs.rand()*.9,[v,v*.3+n,v*.1+n*.5,(0,0)],0,.6)
    for i in range(46): near=i%8==0; s=150 if near else 26+rs.rand()*52; o=f.pic(f'bit{[1,3,0][i%3]}' if i%2 else f'gold{i%3}','금박',rs.randint(0,1900),-180,s); d=1.9 if near else 3.6+rs.rand()*3; f.path(o,TG+rs.rand()*3,d,[(0,0),(130,420),(-140,840),(40,1420)],0,0,'inf')
    f.cue=dict(TC=TC,TM=TM,TG=TG,TK=TK,lands=[k(i) for i in (16,32,47,62)],letters=[k(34)+i*.13+.44 for i in range(9)],digits=[S1+j*.05 for j in range(4)],final=tq+.5)
    return f,tq+3.0
if __name__=='__main__':
    c=sys.argv[1:2]
    if c==['crops']: B.crops()
    else:
        F,END=film()
        if c==['video']: render(F,END,sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 60,int(sys.argv[4]) if len(sys.argv)>4 else 1920)
        else: F.save(OUT,'2027 적마에서 적양으로',B.NOTE,'0B0F33'); print(len(F.o),'objects',len(F.fx),'effects',os.path.getsize(OUT)//1024,'KB, seconds',round(END,1))
