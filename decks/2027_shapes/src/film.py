"""2027: a horse gathers itself out of the stars, runs past 2026, and turns into a goat as it runs into the dawn.
Everything is a PowerPoint shape or text; there is not one picture in the file.    film.py | film.py look out.jpg s,s,.."""
import sys, os, math, numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
import cast as C, herd as H
from deck import Deck, W, HH
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..','2027_shapes.pptx'); CY=C.CYC; ss=C.ss
TA=CY*5; TM=CY*9; TG=CY*13; TJ=CY*15; TL=TJ+.98; TS=TL+.50; END=TS+5.2; TE=TS+4.6; GROUND=942; S0=93; S1=60; TOP=488
def glyph(ch,px,font='Montserrat-ExtraBold.ttf'):
    'outline of a letter as rings of points in 0..1, and its size'
    from skimage import measure
    f=ImageFont.truetype(HERE+'/'+font,1400); b=f.getbbox(ch); m=Image.new('L',(b[2]-b[0]+40,b[3]-b[1]+40)); ImageDraw.Draw(m).text((20-b[0],20-b[1]),ch,font=f,fill=255); m=np.array(m)/255.; w,h=b[2]-b[0],b[3]-b[1]
    R=[measure.approximate_polygon(c,1.1)[:-1,::-1] for c in measure.find_contours(m,.5) if len(c)>120]; R.sort(key=lambda r:-np.ptp(r[:,0])*np.ptp(r[:,1])); k=px/1000*1.0; return [((r+.5-20)/[w,h]).tolist() for r in R],w*k,h*k
def ridge(rs,w,n,lo,hi,peaks=()):
    'peaks and valleys, 0..1 in the box'
    n=n|1; x=np.linspace(0,1,n)+np.r_[0,(rs.rand(n-2)-.5)*.55/(n-1),0]; y=np.where(np.arange(n)%2==1,lo+(hi-lo)*.62*rs.rand(n)**1.3,hi-(hi-lo)*.30*rs.rand(n)); return x,y
def build():
    rs=np.random.RandomState(4); d=Deck(); d.bg=[(0,(10,10,44)),(55,(44,30,110)),(100,(120,52,140))]
    # -------------------------------------------------------- sky
    dawn=d.shape('새벽 하늘',(960,540,1924,1084,0),grad=[(0,(70,44,140),100),(38,(226,84,110),100),(66,(255,150,96),100),(100,(255,222,150),100)]); d.fade(dawn,TM-.1,3.0)
    for i in range(70): s=3+rs.rand()**3*7; o=d.shape('별',(rs.rand()*W,rs.rand()*620,s,s,0),prst='ellipse',fill=(255,240,210) if i%3 else (190,200,255)); d.out(o,TM+.1+rs.rand()*1.2,.8)
    mg=d.shape('달무리',(1510,215,430,430,0),prst='ellipse',grad=[(0,(255,236,180),34),(32,(220,190,255),12),(68,(200,170,255),0),(100,(200,170,255),0)],radial=1); d.out(mg,TM+.3,1.4)
    R1,R2,dd=.5,.41,.25; co=(dd*dd+R1*R1-R2*R2)/(2*dd); al=math.acos(co/R1); be=math.atan2(math.sin(al)*R1,co-dd); out=[(.5+R1*math.cos(q),.5-R1*math.sin(q)) for q in np.linspace(al,2*math.pi-al,34)]; inn=[(.5+dd+R2*math.cos(q),.5-R2*math.sin(q)) for q in np.linspace(-be,-2*math.pi+be,30)]
    mn=d.shape('초승달',(1510,-215,150,150,0),pts=[(x,y) for x,y in out+inn],grad=[(0,(255,250,225),100),(100,(255,212,120),100)]); d.path(mn,0,TG,[(0,430),(-40,440)]); d.path(mn,TM+.2,2.2,[(-40,440),(-60,490),(-70,730),(-80,1190)],.5,0); d.out(mn,TM+1.3,.7)
    gl=d.shape('햇무리',(960,560,1500,1500,0),prst='ellipse',grad=[(0,(255,250,210),90),(22,(255,214,130),55),(68,(255,170,90),0),(100,(255,170,90),0)],radial=1); d.fade(gl,TM+1.0,2.4)
    su=d.shape('해',(960,520,560,560,0),prst='ellipse',grad=[(0,(255,255,236),100),(100,(255,222,130),100)]); d.fade(su,TM+.5,.4); d.path(su,TM+.5,3.3,[(0,660),(0,300),(0,40),(0,0)],0,.7)
    S4=[(.5+.5*math.cos(k*math.pi/4-math.pi/2)*(1 if k%2==0 else .17),.5+.5*math.sin(k*math.pi/4-math.pi/2)*(1 if k%2==0 else .17)) for k in range(8)]
    def sparkle(x,y,s,t,dd,c,mv=(0,0),nm='반짝임'): U=[0,.25,.45,1]; o=d.shape(nm,(x,y,s,s,0),pts=S4,fill=c); d.keys(o,t,dd,U,[[x+mv[0]*u,y+mv[1]*u,s*z,s*z,a] for u,z,a in zip(U,(0,1,.72,0),(0,.25,.4,.9))],enter=True); return o
    for k in range(13): sparkle(rs.rand()*1860+30,rs.rand()*420+30,26+rs.rand()*26,.2+k*.33+rs.rand()*.2,.9,(255,248,225),nm='별 반짝임')
    for x,y,t,l in ((1250,60,.55,330),(520,90,3.3,260)):
        o=d.shape('별똥별',(x,y,l,5,0),pts=[(0,.5),(.96,0),(1,.5),(.96,1)],grad=[(0,(255,255,255),0),(100,(255,250,225),100)],ang=0); d.keys(o,t,.62,[0,.2,.8,1],[[x+430*u,y+210*u,l*z,5,math.atan2(210,430)] for u,z in ((0,.05),(.2,1),(.8,1),(1,.05))],enter=True); d.out(o,t+.5,.12)
    def cloud(x,y,w,v,c,t0=None,t1=None):
        n=26; X=np.linspace(0,1,n); ph=rs.rand()*6; top=.95-.9*np.sin(np.pi*X)**.7*(.62+.38*np.abs(np.sin(X*9.4+ph))); o=d.shape('구름',(x,y,w,w*.20,0),pts=[(0,.95)]+[(float(a),float(b)) for a,b in zip(X,top)]+[(1,.95)],grad=[(0,c,92),(100,c,30)],curve=False)
        if t0: d.fade(o,t0,1.6)
        d.path(o,t0 or 0,END-(t0 or 0),[(0,0),(-v,0)])
        if t1: d.out(o,t1,1.2)
    for x,y,w,v in ((380,170,330,120),(1020,110,230,90),(1830,330,420,170),(760,360,300,140)): cloud(x,y,w,v,(150,130,220),None,TM+.3)
    for x,y,w,v in ((260,190,420,90),(1690,250,460,130),(1150,90,260,70),(2050,430,380,150)): cloud(x,y,w,v,(255,240,225),TM+1.2)
    # -------------------------------------------------------- mountains: a night set and a dawn set that fade over while they travel
    def range_(name,sd,wd,top,bot,lo,hi,n,night,day,v,caps):
        r=np.random.RandomState(sd); x,y=ridge(r,wd/1920,n,lo,hi); box=(wd/2-10,(top+HH+20)/2,wd,HH+20-top,0); h=HH+20-top; pts=[(0,1)]+list(zip(x.tolist(),y.tolist()))+[(1,1)]; res=[]
        for k,(c,cap) in enumerate((night,day)):
            o=d.shape(f'{name} {"밤" if k==0 else "새벽"}',box,pts=pts,grad=[(0,c[0],100),(100,c[1],100)]); L=[o]
            snow=[]; shade=[]; P=lambda i:np.array([x[i]*wd-10,top+y[i]*h])
            for i in range(1,n-1):
                if y[i]<y[i-1] and y[i]<y[i+1]:
                    p,l,r_=P(i),P(i-1),P(i+1); dn=max(l[1],r_[1])-p[1]; m=[p,r_,[r_[0],max(r_[1],l[1])+dn*.55],[p[0]+(r_[0]-p[0])*.30,p[1]+dn*1.25],[p[0]-(p[0]-l[0])*.10,p[1]+dn*.86],[p[0]+(r_[0]-p[0])*.20,p[1]+dn*.50]]; shade.append(np.array(m,float))
                    if y[i]<lo+(hi-lo)*.66: dl,dr=p[0]-l[0],r_[0]-p[0]; yl,yr=l[1]-p[1],r_[1]-p[1]; f_=.46; snow.append(np.array([p,(p[0]+dr*f_,p[1]+yr*f_),(p[0]+dr*f_*.62,p[1]+yr*f_*.72),(p[0]+dr*f_*.38,p[1]+max(yl,yr)*f_*.98),(p[0],p[1]+max(yl,yr)*f_*.62),(p[0]-dl*f_*.36,p[1]+max(yl,yr)*f_*.95),(p[0]-dl*f_*.6,p[1]+yl*f_*.70),(p[0]-dl*f_,p[1]+yl*f_)],float))
            for nm,G_,g_ in (('산 그늘',shade,[(0,mix(c[1],(20,8,50),.25),62),(70,c[1],20),(100,c[1],0)]),('눈',snow,[(0,cap[0],100),(100,cap[1],100)])):
                A=np.vstack(G_); q0,q1=A.min(0),A.max(0); L.append(d.shape(nm,((q0[0]+q1[0])/2,(q0[1]+q1[1])/2,q1[0]-q0[0],q1[1]-q0[1],0),pts=[((z-q0)/(q1-q0)).tolist() for z in G_],grad=g_))
            sh_=[]
            for z in snow: p,rr,r2,r3,mid=z[0],z[1],z[2],z[3],z[4]; sh_.append(np.array([p,rr,r2,r3,mid]))
            A=np.vstack(sh_); q0,q1=A.min(0),A.max(0); L.append(d.shape('눈 그늘',((q0[0]+q1[0])/2,(q0[1]+q1[1])/2,q1[0]-q0[0],q1[1]-q0[1],0),pts=[((z-q0)/(q1-q0)).tolist() for z in sh_],fill=mix(cap[1],c[0],.45),alpha=62))
            res.append(L)
        for k,L in enumerate(res):
            for o in L: travel(o,v,k)
    def travel(o,v,k):
        t0=TM+.2; sp=v/(TJ+.5)
        if k: D=(TJ+.5-t0)/(1-.15); x0=-sp*t0; d.fade(o,t0,2.4); d.path(o,t0,D,[(x0,0),(x0-sp*D*(1-.15),0)],0,.30)
        else: d.path(o,0,TM+3.,[(0,0),(-sp*(TM+3.),0)]); d.out(o,TM+2.7,.3)
    range_('먼 산',11,3000,455,0,.02,.44,21,(((92,74,168),(66,46,130)),((226,222,255),(170,160,230))),(((236,120,120),(206,84,110)),((255,246,232),(255,206,176))),420,True)
    Y6=[]; gx=[]; x=2120
    for ch in '2026': R,w,h=glyph(ch,400); o=d.shape(f'2026의 {ch}',(x+w/2,600,w,h,0),pts=R,grad=[(0,(132,150,255),100),(100,(70,62,176),100)],line=(176,190,255),lw=4); d.path(o,CY*3.2,CY*8.6,[(0,0),(-3900,0)]); x+=w+34
    m0=d.shape('산안개 밤',(960,800,1924,300,0),grad=[(0,(130,110,220),0),(70,(130,110,220),46),(100,(130,110,220),0)]); d.out(m0,TM+.4,1.8); m1=d.shape('산안개 새벽',(960,800,1924,300,0),grad=[(0,(255,214,170),0),(70,(255,206,160),60),(100,(255,200,160),0)]); d.fade(m1,TM+.6,2.2)
    range_('가까운 산',23,3400,665,0,.02,.52,23,(((60,44,128),(34,22,86)),((206,206,255),(140,130,214))),(((206,66,92),(150,34,72)),((255,232,210),(255,170,140))),1100,True)
    for k in range(6):
        x0,y0=1990+k%3*70+rs.rand()*40,300-abs(k-2)*26+rs.rand()*26; s=46-3*k; o=d.shape('새',(x0,y0,s,s*.42,0),pts=[(0,.15),(.28,0),(.5,.55),(.72,0),(1,.15),(.74,.22),(.5,1),(.26,.22)],fill=(96,24,74)); n=40; U=np.linspace(0,1,n+1); T0_=TG-.3+k*.07; D_=END-T0_
        d.keys(o,T0_,D_,U,[[x0-(1500+60*k)*u,y0-120*u+14*math.sin(u*9+k),s,s*(.42+.34*math.sin(u*D_*10+k)),0] for u in U])
    FW=((330,250,TL+.15,(255,214,110),250),(1610,210,TL+.55,(255,128,92),270),(640,170,TL+1.25,(255,244,214),200),(1330,330,TL+1.75,(255,190,84),210),(1760,420,TL+2.5,(255,226,150),190),(190,430,TL+2.9,(255,140,110),200))
    for x_,y_,t,c,rr in FW:
        for ring_,n_ in ((1.,16),(.55,10)):
            for j in range(n_):
                th=j/n_*2*math.pi+ring_; e=np.array([math.cos(th),math.sin(th)]); R_=rr*ring_*(.92+.16*rs.rand()); l=54*ring_+10; U=[0,.18,.45,1]; K=[]
                for u,d_,z in ((0,.02,.15),(.18,.62,1.),(.45,.90,.8),(1,1.04,.06)): p=np.array([x_,y_])+e*R_*d_+[0,46*u*u]; K.append([p[0],p[1],l*z,7*(1-.5*u),th+(.35*math.cos(th))*u])
                o=d.shape('불꽃',(x_,y_,l,7,0),pts=[(0,.5),(.8,0),(1,.5),(.8,1)],grad=[(0,c,0),(100,mix(c,(255,255,255),.35),100)],ang=0); d.keys(o,t,1.15,U,K,enter=True)
        o=d.shape('불꽃 중심',(x_,y_,rr*.9,rr*.9,0),prst='ellipse',grad=[(0,(255,255,240),85),(25,c,40),(68,c,0),(100,c,0)],radial=1); d.keys(o,t,.5,[0,.2,1],[[x_,y_,rr*z,rr*z,0] for z in (.1,1.1,.02)],enter=True)
    Y7=[]; tot=0; G=[]
    for ch in '2027': R,w,h=glyph(ch,330); G.append((ch,R,w,h)); tot+=w
    tot+=3*26; x=960-tot/2
    for i,(ch,R,w,h) in enumerate(G):
        cx=x+w/2; cy=TOP+h/2; t=TJ-.75+i*.11; L=[]
        for nm,dx,dy,gr,ln,lw,sh in (('그림자 층',0,13,[(0,(150,34,30),100),(100,(112,16,40),100)],(150,34,30),12,None),('',0,0,[(0,(255,248,200),100),(45,(255,206,84),100),(100,(240,128,34),100)],(255,236,170),5,None)):
            o=d.shape(f'2027의 {ch} {nm}'.strip(),(cx+dx,cy+dy,w,h,0),pts=R,grad=gr,line=ln,lw=lw); y0=HH+300; U=[0,.34,.52,.66,.82,1]; K=[[cx,y0,w,h,0],[cx,cy-34+dy,w*.96,h*1.07,0],[cx,cy+12+dy,w*1.04,h*.95,0],[cx,cy-5+dy,w*.99,h*1.015,0],[cx,cy+dy,w,h,0],[cx,cy+dy,w,h,0]]; d.keys(o,t,.95,U,K,enter=True); L.append((o,dy))
        Y7.append((L,cx,cy,w,h)); x+=w+26
    for k in range(9):                                                                    # pines
        x=300+k*430+rs.rand()*120; h=250+rs.rand()*130; near=k%3==0; yb=985; w=h*.56; L=[]
        for j in range(3): a=j/3; ww=w*(.50+.25*j); y=yb-h*(1-.28*j)+h*.22; L.append((x,y,ww,h*.46,[(.5,0),(.82,.62),(1,1),(.5,.86),(0,1),(.18,.62)]))
        for q in L[::-1]:
            c=(52+k%3*8,46,140); o=d.shape('소나무',(q[0]+2400,q[1],q[2],q[3],0),pts=q[4],grad=[(0,mix(c,(120,120,230),.25),100),(100,mix(c,(16,10,60),.45),100)]); d.path(o,0,TG+.8,[(-2400,0),(-6700,0)])
    fl=[]
    for k,(c,t) in enumerate((((26,16,74),None),((112,20,62),TM+.2))):
        xx=np.linspace(0,1,40); yy=.30+.10*np.sin(xx*21)+.07*np.sin(xx*47+1); o=d.shape(f'땅 {"밤" if k==0 else "새벽"}',(1900,1000,3820,220,0),pts=[(0,1)]+list(zip(xx.tolist(),yy.tolist()))+[(1,1)],grad=[(0,mix(c,(255,140,120),.18),100),(100,c,100)]); 
        travel(o,1700,k)
    # -------------------------------------------------------- the animal
    for k in range(22): y=430+rs.rand()*440; l=180+rs.rand()*380; t=TA-.4+rs.rand()*(TJ-TA-.1); o=d.shape('속도선',(2050+l/2,y,l,2.5+rs.rand()*3,0),pts=[(0,.5),(.25,0),(1,.5),(.25,1)],fill=(255,226,190),alpha=46); d.path(o,t,.42+.2*rs.rand(),[(0,0),(-2300-l,0)])
    sh=d.shape('그림자',(900,GROUND+12,700,26,0),prst='ellipse',fill=(14,6,44),alpha=42); nc=round((TJ-TA)/CY); U=np.linspace(0,1,nc*4+1); d.keys(sh,TA-.3,TJ-TA+.3,np.r_[0,(.3+U*(TJ-TA))/(TJ-TA+.3)],[[900,GROUND+12,1,1,0]]+[[900,GROUND+12,700*z,26*z,0] for z in [(1,.8,.92,1.05)[i%4] for i in range(nc*4+1)]],enter=True); d.out(sh,TJ+.1,.3)
    FR=24; prev=None; seq=[]
    bx=np.array([900,GROUND]); gy=max(H.view(H.pose('Run',k/24,0))[:347,1].max() for k in range(24)); gg=max(H.view(H.pose('Run',k/24,1))[:347,1].max() for k in range(24)); gst=H.view(H.pose('Stand',0,1))[:347,1].max(); BK=[]
    N=len(C.PARTS); sc=np.stack([rs.rand(N)*1900+10,rs.rand(N)*640+20],1); dl=rs.rand(N)*.45; spin=(rs.rand(N)-.5)*9; tw=rs.rand(N)*6.3; arc=(rs.rand(N)-.5)*520
    def place(O,x,y,s): Q=O.copy(); Q[:,:4]*=s; Q[:,0]+=x; Q[:,1]+=y; return Q
    def at(t):
        nonlocal prev
        ph=t/CY
        if t<TJ: u=min(1,max(0,(t-TM)/(TG-TM))); g=gy*(1-ss(u))+gg*ss(u); O=C.state('Run',ph,u,t,1,prev); z_=S0*(1-.10*ss((TA+.3-t)/1.2)+.17*ss((t-TM+.1)/.9)*ss((TG+.5-t)/1.1)); Q=place(O,900+20*math.sin(t*1.3)*ss(t-TA)-26*(z_/S0-1)*10,GROUND-g*z_,z_); prev=Q
        else:
            v=min(1,(t-TJ)/(TL-TJ)); br=ss((t-TS)/.4)*ss((TE-t)/.5)*math.sin((t-TS)*3.1); rn=H.pose('Run',ph,1); jp=H.pose('Jump',.12+.62*v,1); st=H.pose('Stand',0,1); a=ss(v*4); b=ss((t-TL+.16)/.42); P=(rn*(1-a)+jp*a)*(1-b)+st*b; P=H.view(P); O=C.state('Jump',0,1,t,1-.65*b,prev,P=P); s=S0+(S1-S0)*ss(v*1.1); gr=gg*(1-a)+(P[:347,1].max())*a; y0=GROUND; y1=TOP-4; yy=y0*(1-v)+y1*v-4*v*(1-v)*190; sq=(1-.10*math.sin(math.pi*min(1,max(0,(t-TL)/.26)))) if t>TL else 1; Q=place(O,900*(1-v)+952*v,yy-gr*s*sq,s); Q[:,1]=yy-(yy-Q[:,1])*(1+.014*br); Q[:,0]+=(yy-Q[:,1])*.012*br; Q[:,1]=yy+(Q[:,1]-yy)*sq if t<=TL else yy-(yy-Q[:,1]); prev=Q
        if t<TA:
            e=ss(((t-.55)/(TA-.62)-dl)/(1-.45)); m=1-e; z=.10+.90*ss((e-.25)/.75); Z=Q.copy(); tk=.75+.25*np.sin(t*5+tw); Z[:,0]=Q[:,0]*e+sc[:,0]*m+arc*np.sin(np.pi*e); Z[:,1]=Q[:,1]*e+sc[:,1]*m-.6*np.abs(arc)*np.sin(np.pi*e)*.6; wd=np.maximum(Q[:,2],0); Z[:,2]=np.where(Q[:,2]>0,Q[:,2]*z*(1-m*(1-tk)),0); Z[:,3]=np.where(Q[:,3]>0,Q[:,3]*z*(1-m*(1-tk)),0); Z[:,4]=Q[:,4]+spin*m; prev=Q; return Z
        return Q
    def span(t0,t1,n): T=np.linspace(t0,t1,n+1); return T,np.array([at(t-1e-7 if i==n else t) for i,t in enumerate(T)])
    A=span(0,TA,34); L1=span(TA,TA+CY,13); M=span(TM,TG,52); J=span(TG,TS,int((TS-TG)*24)); J2=span(TS,TE,30); J=(np.r_[J[0],J2[0][1:]],np.r_[J[1],J2[1][1:]]); rest=J[1][-1]
    L1[1][-1][:,4]=L1[1][-1][:,4]
    def style(o,p):
        if p['kind'] in('wool','mane','tail','beard'): o.grad=[(0,C.mixc(p['fill'],(255,214,150),.38 if p['kind']=='wool' else .18),100),(100,p['fill2'],100)]; o.radial=2 if p['kind']=='wool' else False; o.ang=0
    secs=((A,1),(L1,round((TM-TA)/CY)),(M,1),(J,1))
    for i,p in enumerate(C.PARTS):
        kd=p['kind']; z=rest[i].copy()
        def put(nm,rs_,pts,S,th0=0.,ent=None,w0=None):
            'S = the sections to play; th0 = the angle already drawn into the shape'
            o=d.shape(nm,rs_,pts=pts,prst='ellipse' if pts is None else None,fill=p['fill'],line=p['fill'] if kd=='facet' else None,lw=4 if kd=='facet' else 0); style(o,p); first=True
            if kd in('mane','tail','beard','goatear'): o.ang=math.degrees(th0)
            TT,KK=[],[]
            for (T,K),n in S:                                     # one effect per shape, from its first moment to its last
                for c in range(n):
                    j=1 if TT else 0; TT.append(T[j:]+c*(T[-1]-T[0])); KK.append(K[j:,i])
            T=np.concatenate(TT); k=np.concatenate(KK).copy(); k[:,4]=np.unwrap(k[:,4])-th0; k[:,4]-=round(k[-1,4]/(2*math.pi))*2*math.pi
            if w0 is not None: m=k[:,2]/max(w0,1e-6); k[:,2]=m*rs_[2]; k[:,3]=m*rs_[3]
            d.keys(o,T[0],T[-1]-T[0],(T-T[0])/(T[-1]-T[0]),k,enter=ent is not None)
            return o
        if kd=='facet': bc,bs=C.box(p['q']); put(p['name'],(z[0],z[1],bs[0]*S1,bs[1]*S1,0),unit(p['q']),secs)
        elif kd in('wool','eye','glint','core','nostril'): put(p['name'],(z[0],z[1],z[2],z[3],0),None,secs)
        else:
            if kd=='ear': z[2:4]*=.62*S1/z[2]                      # drawn at the size it has on the horse; on the goat it folds away
            th=z[4]; v=(p['q']*z[2:4])@C.R(th).T; c,bs=C.box(v); pts=((v-c)/bs+.5).tolist(); rr=(z[0]+c[0],z[1]+c[1],bs[0],bs[1],0)
            if kd in('mane','tail'):                                       # the mane waits beside the slide; once it has wound up, the horn itself takes over
                k=p['k']+(46 if kd=='tail' else 0); o=put('갈기' if kd=='mane' else '꼬리',(-170-250*(k//17),90+(k%17)*56,230,34,0),unit(p['q']),secs[:3]); d.cut(o,TG); put('뿔' if kd=='mane' else '꼬리 (적양)',rr,pts,secs[3:],th,ent=1,w0=z[2])
            else: put(p['name'],rr,pts,secs,th,w0=z[2])
    for k in range(15):                                                                   # grass and stones close to the camera
        t=.15+k*(TJ-.5)/15+rs.rand()*.2; c=mix((22,12,62),(92,14,54),ss((t-TM)/2.2)); w_=170+rs.rand()*210
        if k%3<2:
            m=9; P_=[(0,1)]
            for j in range(m): u=(j+.5)/m; hh=.25+.75*math.sin(math.pi*u)*(.6+.4*rs.rand()); P_+=[(u-.03+.05*(rs.rand()-.2),1-hh),(min(1,(j+1)/m),.86)]
            P_+=[(1,1)]; o=d.shape('앞 풀',(2150,1040,w_,120+rs.rand()*60,0),pts=P_,fill=c)
        else: o=d.shape('앞 바위',(2150,1056,w_,90,0),pts=[(0,1),(.12,.45),(.36,.08),(.63,0),(.86,.38),(1,1)],grad=[(0,mix(c,(255,160,150),.20),100),(100,c,100)])
        d.path(o,t,.62,[(0,0),(-2500,0)])
    for k in range(64):                                                                   # the change itself: light bursts off the body as it runs through, head first
        u=k/64; sx,sy=1280-640*u+rs.randn()*60,470+rs.rand()*300; sparkle(sx,sy,24+rs.rand()**2*64,TM+.12+1.55*u+rs.rand()*.15,.55+.35*rs.rand(),((255,232,150),(255,196,84),(255,250,232))[k%3],(-160-rs.rand()*260,-60-rs.rand()*160),'변신 빛')
    for nm,x_,y_,t,r0,asp,c in (('변신 파동',1210,420,TM+.42,900,.94,(255,226,140)),('변신 파동',1000,600,TM+1.0,1250,.9,(255,190,110)),('착지 파동',952,TOP+2,TL,1300,.17,(255,246,214))):
        o=d.shape(nm,(x_,y_,r0,r0*asp,0),prst='donut',fill=c,alpha=66); d.keys(o,t,.55,[0,.3,1],[[x_,y_,r0*z,r0*asp*z,0] for z in (.05,.6,1)],enter=True); d.out(o,t+.12,.43)
    # -------------------------------------------------------- hoof dust, curls of light, landing, confetti, greeting
    for k in range(54): t=TA+rs.rand()*(TJ-TA-.3); s=8+rs.rand()*20; x=640+rs.rand()*560; c=((255,206,96),(255,120,70),(200,190,255))[k%3]; o=d.shape('흙먼지',(-60,GROUND,s,s,0),prst='ellipse',fill=c); d.path(o,t,.6+.4*rs.rand(),[(x+60,0),(x-60,-50-rs.rand()*90),(x-380,-30-rs.rand()*60),(x-760,10)],0,.3); d.out(o,t+.5,.3)
    t=TL
    for (L,cx,cy,w,h),z in zip(Y7,(1,1.4,1.4,1)):
        for o,dy in L: d.keys(o,t,.42,[0,.28,.62,1],[[cx,cy+dy,w,h,0],[cx,cy+dy+9*z,w*1.02,h*(1-.05*z),0],[cx,cy+dy-4*z,w*.995,h*1.02,0],[cx,cy+dy,w,h,0]])
    col=((235,40,48),(255,206,84),(255,120,60),(255,170,60),(190,26,60))
    for k in range(62):
        s=12+rs.rand()*16; th=-math.pi/2+(rs.rand()-.5)*2.5; r=260+rs.rand()*520; x0,y0=960+(rs.rand()-.5)*420,TOP+40; x1,y1=x0+math.cos(th)*r*1.3,y0+math.sin(th)*r*.8; x2=x1+(rs.rand()-.5)*260; n=16; U=np.linspace(0,1,n); g=np.minimum(1,U*4.2); e1=1-(1-g)**2; fall=np.clip((U-.18)/.82,0,1); X=x0+(x1-x0)*e1+(x2-x1)*fall+26*np.sin(U*14+k); Yy=y0+(y1-y0)*e1+(HH+80-y1)*fall**1.25; K=np.stack([X,Yy,s*(.25+.75*np.abs(np.cos(U*17+k))),np.full(n,s*1.5),U*(rs.rand()-.5)*16],1); K[0]=K[1]=[x0,y0,.5,.5,0] if 0 else K[1]; o=d.shape('색종이',(K[-1][0],K[-1][1],s,s*1.5,0),fill=col[k%5]); d.keys(o,TL+rs.rand()*.10,2.6+rs.rand()*2.2,U,K,enter=True)
    for k,(x_,y_) in enumerate(((402,548),(1540,506),(862,700),(1130,520),(560,800),(1420,770),(640,540),(980,800))): sparkle(x_,y_,70+rs.rand()*46,TL+1.5+k*.36,.8,(255,255,240),nm='숫자 반짝임')
    txt='새해 복 많이 받으세요'; f=ImageFont.truetype(HERE+'/NotoSansKR-Bold.ttf',124); ws=[124*.30 if c==' ' else f.getlength(c) for c in txt]; x=960-(sum(ws)+6*len(txt))/2
    for i,(c,w) in enumerate(zip(txt,ws)):
        if c!=' ':
            b=f.getbbox(c,anchor='ls'); R,gw,gh=glyph(c,124,'NotoSansKR-Bold.ttf'); cx,cy=x+(b[0]+b[2])/2,1016+(b[1]+b[3])/2; o=d.shape(f'글자 {c}',(cx,cy,b[2]-b[0],b[3]-b[1],0),pts=R,fill=(255,250,236)); tt=TL+.45+i*.065; d.fade(o,tt,.28); d.path(o,tt,.62,[(0,90),(0,10),(0,-16),(0,0)],0,.5)
        x+=w+6
    return d
def mix(a,b,u): return tuple(int(a[i]*(1-u)+b[i]*u) for i in range(3))
def unit(q): bc,bs=C.box(q); return ((q-bc)/bs+.5).tolist()
if __name__=='__main__':
    d=build()
    if len(sys.argv)>1:
        T=[float(x) for x in sys.argv[3].split(',')]; im=Image.new('RGB',(2400,450*((len(T)+2)//3)))
        for i,t in enumerate(T): im.paste(d.frame(t,1.).resize((800,450),Image.LANCZOS),(i%3*800,i//3*450))
        im.save(sys.argv[2],quality=93); print('end',END,dict(TA=TA,TM=TM,TG=TG,TJ=TJ,TL=TL,TS=TS))
    else: n,e=d.save(OUT,'2027 적마에서 적양으로','윈도우는 F5, 맥은 Command+Shift+Return을 누르면 처음부터 끝까지 자동으로 재생됩니다. 그림 파일 없이 전부 도형과 글자입니다.'); print(n,'objects',e,'effects',d.nk,'keyframes',os.path.getsize(OUT)//1024,'KB')
