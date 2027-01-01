"""Every part of the animal and what it does at any moment: herd facets, mane that winds into horns, tail, beard, wool.
state(t...) -> array [part, (cx, cy, w, h, angle)] in animal units; shapes are drawn in a unit box and only ever moved, sized and turned."""
import math, colorsys, numpy as np, herd as H
ss=H.ss; rs=np.random.RandomState(27)
def mixc(a,b,u): return tuple(int(round(a[i]*(1-u)+b[i]*u)) for i in range(3))
def ramp(l,C=((92,10,34),(168,18,38),(222,38,38),(250,78,44),(255,136,70))): l=min(.9999,max(0,l))*(len(C)-1); i=int(l); return mixc(C[i],C[i+1],l-i)
GOLD=((150,70,10),(222,132,22),(250,182,48),(255,222,120),(255,240,180))
CYC=.52; OM=2*math.pi/CYC
# ---- extra points that ride along
NMA=46; q=np.linspace(0,1,NMA); ro=np.stack([.05*np.sin(q*40),-3.62+1.75*q,6.86-1.62*q+.10*np.sin(q*3.1)],1)
mb=[{'Head':max(0,1-3*a),'Neck':min(1,3*a)*(1-a),'Shoulders':min(1,3*a)*a} for a in q]; I_mane=H.extra(ro,mb)
NT=20; I_tail=H.extra(np.array([[.1*math.sin(k*2.1),2.75+.25*(k%5)/5,4.95-.10*(k%4)] for k in range(NT)]),[{'Tail1':1}]*NT)
def horn(side,n):
    s=np.linspace(0,1,n); a=np.radians(-28)+np.radians(440)*s; r=1.02*(1-.60*s**1.1); c=np.array([-2.86,5.62]); return [(side*(.30+.55*s[i]),c[0]+.62-math.cos(a[i])*r[i]*-1*1.0-.0,c[1]+math.sin(a[i])*r[i]) for i in range(n)],a,s
NH=23; hn,ha,hs=horn(-1,NH); hf,_,_=horn(1,NH); I_hn=H.extra(np.array([H.goat_to_horse(p,'Head') for p in hn]),[{'Head':1}]*NH); I_hf=H.extra(np.array([H.goat_to_horse(p,'Head') for p in hf]),[{'Head':1}]*NH)
NB=9; I_beard=H.extra(np.array([H.goat_to_horse((.14*math.sin(k*3),-4.02+.05*k,4.02+.03*k),'Head') for k in range(NB)]),[{'Head':1}]*NB)
I_eye=H.extra(np.array([[-.46,-3.98,6.22]]),[{'Head':1}]); I_face=H.extra(np.array([[-.30,-5.02,5.28],[-.34,-4.66,5.20],[-.30,-5.04,5.14],[-.42,-4.02,6.42],[-.42,-3.72,6.34]]),[{'Head':1}]*5); I_ear=H.extra(np.array([[-.34,-3.42,6.78],[.34,-3.46,6.78]]),[{'Head':1}]*2)
def leg(i): w=H.W[H.POLY[i]].mean(0); return sum(w[H.ix(n)] for n in H.NM if 'Low' in n or 'Foot' in n or 'UpLeg' in n)
def bone(i): return H.NM[int(np.argmax(H.W[H.POLY[i]].mean(0)))]
BASE=H.view(H.pose('Stand',0,0)); END0=H.view(H.pose('Stand',0,1)); LIGHT=np.array([.30,-.80,.52]); LIGHT/=np.linalg.norm(LIGHT)
SAMP=[H.view(H.pose('Run',k/12,u)) for u in(0,1) for k in range(12)]+[H.view(H.pose('Jump',k/6,1)) for k in range(7)]
def box(p): lo,hi=p.min(0),p.max(0); return (lo+hi)/2,np.maximum(hi-lo,1e-3)
def R(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s],[s,c]])
def fit(M,prev):
    'nearest turn-and-stretch to a 2x2 map'
    best=None
    for th in np.linspace(-math.pi,math.pi,73):
        c,s=math.cos(th),math.sin(th); a=c*M[0,0]+s*M[1,0]; b=-s*M[0,1]+c*M[1,1]; v=max(a,0)**2+max(b,0)**2
        if best is None or v>best[0]: best=(v,th)
    th=best[1]
    for st in (.04,.012,.004):
        for _ in range(3):
            e=[]
            for d in(-st,0,st): c,s=math.cos(th+d),math.sin(th+d); a=c*M[0,0]+s*M[1,0]; b=-s*M[0,1]+c*M[1,1]; e.append(max(a,0)**2+max(b,0)**2)
            th+=(-st,0,st)[int(np.argmax(e))]
    c,s=math.cos(th),math.sin(th); return th,max(.0,c*M[0,0]+s*M[1,0]),max(.0,-s*M[0,1]+c*M[1,1])
PARTS=[]                                                     # dict(name, pts in a unit box, fill, z, kind, ...)
ERR=[]; LIM=.15
def facets():
    for i,pv in enumerate(H.POLY):
        vis=[H.normal(s[pv]) for s in SAMP]; f=[v[2]/(np.linalg.norm(v)+1e-9) for v in vis]
        if sum(x>.02 for x in f)<3: continue
        bn=bone(i)
        if 'LowLeg' in bn or 'Foot' in bn: continue                            # limbs() draws the lower legs
        g=END0[pv]; gn=H.normal(g); p0=(g if gn[2]>.25*np.linalg.norm(gn) else BASE[pv])[:,:2]; c=p0.mean(0); q=Q=p0-c; r=np.eye(2); inv=np.linalg.pinv(Q)      # drawn as it stands at the end, so that it lies straight on the slide
        bn=bone(i)
        if bn in('Body','Torso','Hips','Shoulders','Back','Neck') or 'Tail' in bn:          # the wool covers these in the end, so they may lie whichever way fits the run best
            p0=BASE[pv][:,:2]; Q=p0-p0.mean(0); inv=np.linalg.pinv(Q); Ms=[((inv@(s[pv][:,:2]-s[pv][:,:2].mean(0))).T) for s,x in zip(SAMP[:12],f) if x>.02] or [np.eye(2)]; best=None
            for a in np.linspace(0,math.pi/2,10)[:-1]:
                e=0
                for M in Ms: N=M@R(a); th,sx,sy=fit(N,None); e+=np.abs(N-R(th)@np.diag([sx,sy])).sum()
                if best is None or e<best[0]: best=(e,a)
            r=R(best[1]); q=Q@r; e=[]
            for z_,x_ in zip(SAMP[:12],f):
                if x_>.12: g_=z_[pv][:,:2]; g_=g_-g_.mean(0); th,sx,sy=fit((inv@g_).T@r,None); e.append(np.abs((q*[sx,sy])@R(th).T-g_).max())
            if e and max(e)>.24: continue
        if 'Leg' in bn or 'Foot' in bn:                                       # a piece that cannot follow the leg by turning and stretching sticks out: leave it to its neighbours
            e=[]
            for z_,x_ in zip(SAMP,f):
                if x_>.12: g_=z_[pv][:,:2]; g_=g_-g_.mean(0); th,sx,sy=fit((inv@g_).T@r,None); e.append(np.abs((q*[sx,sy])@R(th).T-g_).max())
            er=max(e) if e else 9; ERR.append((round(float(er),2),i,bn))
            if er>(.9 if 'FrontLeg' in bn else LIM): continue
        n=np.mean([v/(np.linalg.norm(v)+1e-9) for v,x in zip(vis,f) if x>.02],0); n/=np.linalg.norm(n); b=bone(i); far='.L' in b and ('Leg' in b or 'Foot' in b); l=.50+.46*float(n@LIGHT)+.05*rs.randn()
        hoof=('Foot' in b) ; tail=b in('Tail2','Tail3','Tail4'); z=np.mean([s[pv,2].mean() for s in SAMP]); nearleg='.R' in b and('Leg' in b or 'Foot' in b); layer=0 if far else 1 if tail else 4 if nearleg else 3
        if far: l*=.52
        PARTS.append(dict(kind='facet',**({'tb':1} if 'Tail' in b else {}),pv=pv,r=r,inv=inv,q=q,z=(layer,z),fill=ramp(l*.9,GOLD) if tail or (hoof and RSTz(pv)<.42) else ramp(l),fill2=ramp(l-.10),name='말발굽' if hoof and RSTz(pv)<.42 else '다리' if 'Leg' in b or 'Foot' in b else '꼬리' if tail else '머리' if b=='Head' else '목' if b=='Neck' else '몸'))
def RSTz(pv): return H.RST[pv][:,2].mean()
LEAF=[(-.5,0)]+[(-.5+t,-.5*math.sin(math.pi*t**.75)**.9) for t in np.linspace(.08,.92,9)]+[(.5,0)]+[(-.5+t,.5*math.sin(math.pi*t**.75)**.9) for t in np.linspace(.92,.08,9)]
CORE=[('엉덩이 바탕',('Hips','Back'),(.86,.80),.40),('몸통 바탕',('Torso','Hips'),(.80,.74),.52),('가슴 바탕',('Shoulders','Torso'),(.74,.76),.50),('목 바탕',('Neck',),(.66,.74),.56),('허벅지 바탕',('BackLeg.R','BackUpLeg.R'),(.62,.62),.50)]
def cores():
    'plain rounds under the facets, so that nothing shines through a seam'
    for nm,bs,k,l in CORE:
        v=[i for i in range(347) if H.NM[int(np.argmax(H.W[i]))] in bs]; PARTS.append(dict(kind='core',v=v,k=k,z=(2.5,len(PARTS)*.001),q=None,fill=ramp(l),fill2=ramp(l),name=nm))
    v=[i for i in range(347) if -3.95<H.RST[i,1]<-2.85 and 4.8<H.RST[i,2]<6.35]; PARTS.append(dict(kind='core',v=v,k=(.78,.74),z=(2.5,.9),q=None,fill=ramp(.58),fill2=ramp(.58),name='턱 바탕'))
LJ={}
def _pt(x,y,z,b): return H.extra(np.array([[x,y,z]]),[b])[0]
for _s,_x in (('R',-.86),('L',.84)):
    u,lo_,ft=f'FrontUpLeg.{_s}',f'FrontLowLeg.{_s}',f'FrontFoot.{_s}'; LJ['Front',_s]=[_pt(_x,-1.86,3.10,{u:1}),_pt(_x,-1.97,1.80,{u:.5,lo_:.5}),_pt(_x,-1.97,.52,{lo_:1}),_pt(_x,-2.05,.24,{ft:1}),_pt(_x,-1.80,.03,{ft:1}),_pt(_x,-2.36,.03,{ft:1})]
    u,lo_,ft=f'BackUpLeg.{_s}',f'BackLowLeg.{_s}',f'BackFoot.{_s}'; LJ['Back',_s]=[_pt(_x,2.25,3.30,{u:1}),_pt(_x,2.84,2.22,{u:.5,lo_:.5}),_pt(_x,2.84,.60,{lo_:1}),_pt(_x,2.64,.26,{ft:1}),_pt(_x,2.89,.03,{ft:1}),_pt(_x,2.33,.03,{ft:1})]
def _seg(w0,w1,bulge,half=0):
    'a limb from 0 to 1 with round ends; half = only the lit side of it'
    t=np.linspace(0,1,9); w=(w0*(1-t)+w1*t+bulge*np.sin(np.pi*t**.8))/2; up=np.stack([t,-w],1); dn=np.stack([t,w],1)[::-1]; e1=[(1+w1/2*math.cos(a),w1/2*math.sin(a)) for a in np.linspace(-1.3,1.3,6)]; e0=[(-w0/2*math.cos(a),-w0/2*math.sin(a)) for a in np.linspace(-1.3,1.3,6)]
    if half: return np.vstack([up*[1,.96],[(1,w1*.02)],np.stack([t,w*.16*np.sin(t*9)],1)[::-1]]) if half<0 else np.vstack([dn[::-1]*[1,.96],[(1,-w1*.02)],np.stack([t,w*.16*np.sin(t*9)],1)[::-1]])
    return np.vstack([up,e1,dn,e0])
HOOF=np.array([(0,.02),(1,.02),(.80,-.50),(.66,-.60),(.10,-.56)])
def limbs():
    for (fb,sd),J_ in LJ.items():
        near=sd=='R'; lay=4.2 if near else -.4; k=1 if near else .50; nm='앞다리' if fb=='Front' else '뒷다리'
        sg=[(0,1,(.50,.27,.06) if fb=='Front' else (.72,.34,.10)),(1,3,(.205,.150,-.03) if fb=='Front' else (.200,.145,-.03))]
        for j,(a_,b_,(w0,w1,bu)) in enumerate(sg):
            for half,l in ((0,.62),(-1 if j!=2 else 0,.80)):
                if half==0 and l>.7: continue
                q=_seg(w0,w1,bu,half); bc,bs=box(q); PARTS.append(dict(kind='limb',a=J_[a_],b=J_[b_],bc=bc,bs=bs,q=(q-bc)/bs,z=(lay,-j*.1+(.01 if half else 0)),fill=ramp(l*k),fill2=ramp(l*k),name=nm))
        bc,bs=box(HOOF); PARTS.append(dict(kind='limb',a=J_[4],b=J_[5],bc=bc,bs=bs,q=(HOOF-bc)/bs,z=(lay,.2),fill=ramp(.66 if near else .34,GOLD),fill2=ramp(.5,GOLD),name='발굽'))
_e=H.view(H.pose('Stand',0,1)); HREF=[_e[I_hn][:,:2],_e[I_hf][:,:2]]
def _core():
    s=np.linspace(0,1,NH); c=HREF[0]; d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.stack([-d[:,1],d[:,0]],1); h=((.80*(1-s)**.62+.12)*.50)[:,None]; u=np.linspace(0,NH-1,70); f=lambda q:np.stack([np.interp(u,np.arange(NH),q[:,i]) for i in(0,1)],1); return np.vstack([f(c+n*h),f(c-n*h)[::-1]])
HCORE=_core()
def strands():
    for k in range(NMA):
        near=k%2==0; PARTS.append(dict(kind='mane',k=k,near=near,z=(5.2 if near else 2.,k*.01),q=np.array(LEAF),fill=ramp((.50+.34*((k*7)%5)/4)*(1 if near else .62),GOLD),fill2=ramp((.30+.3*((k*3)%5)/4)*(1 if near else .6),GOLD),name='갈기에서 뿔로'))
    for k in range(NT): PARTS.append(dict(kind='tail',k=k,z=(1.5,k*.01),q=np.array(LEAF),fill=ramp(.40+.45*((k*7)%5)/4,GOLD),fill2=ramp(.25+.3*((k*3)%5)/4,GOLD),name='꼬리털'))
    for k in range(NB): PARTS.append(dict(kind='beard',k=k,z=(4.9,k*.01),q=np.array(LEAF),fill=ramp(.62+.3*(k%3)/2,GOLD),fill2=ramp(.42,GOLD),name='수염'))
    for k in range(2): PARTS.append(dict(kind='ear',k=k,z=(5.1 if k==0 else 2.1,0),q=np.array(LEAF),fill=ramp(.72 if k==0 else .4),fill2=ramp(.45 if k==0 else .25),name='귀'))
    PARTS.append(dict(kind='nostril',z=(5.14,0),q=None,fill=(92,10,34),fill2=(92,10,34),name='콧구멍')); PARTS.append(dict(kind='mouth',z=(5.14,1),q=np.array(LEAF),fill=(120,14,36),fill2=(120,14,36),name='입')); PARTS.append(dict(kind='lid',z=(5.17,0),q=np.array(LEAF),fill=(150,18,38),fill2=(150,18,38),name='눈썹'))
    for k in range(2): PARTS.append(dict(kind='goatear',k=k,z=(5.3 if k==0 else 1.9,0),q=np.array(LEAF),fill=ramp(.70 if k==0 else .36),fill2=ramp(.45 if k==0 else .22),name='적양 귀'))
    for k in range(2): PARTS.append(dict(kind='hcore',k=k,z=(5.1 if k==0 else 1.95,5),q=(HCORE-box(HCORE)[0])/box(HCORE)[1],fill=ramp(.50 if k==0 else .30,GOLD),fill2=ramp(.30 if k==0 else .15,GOLD),name='뿔 바탕'))
    PARTS.append(dict(kind='eye',z=(5.15,0),q=None,fill=(30,8,20),fill2=(30,8,20),name='눈')); PARTS.append(dict(kind='glint',z=(5.16,0),q=None,fill=(255,250,235),fill2=(255,250,235),name='눈빛'))
def wool(n=118):
    C=[]; B=H.view(H.pose('Run',.25,1)); T=[]
    for i,pv in enumerate(H.POLY):
        b=bone(i); nn=H.normal(B[pv]); A=np.linalg.norm(nn)/2
        if b in('Body','Torso','Hips','Shoulders','Back','Neck','Tail1') or (b in('BackUpLeg.R','BackLeg.R','FrontLeg.R')): 
            if nn[2]>-.02*A: T.append((i,A*(.35+nn[2]/(2*A+1e-9)),b))
    w=np.array([a for _,a,_ in T]); 
    for _ in range(6000):
        i,a,b=T[rs.choice(len(T),p=w/w.sum())]; pv=H.POLY[i]; u=rs.dirichlet(np.ones(len(pv))); p=(B[pv]*u[:,None]).sum(0)
        if b=='Neck' and H.RST[pv][:,1].mean()<-2.45: continue
        if all(np.hypot(*(p[:2]-c[1][:2]))>.325 for c in C): C.append((i,p,u,b))
        if len(C)>=n: break
    print('wool',len(C)); ys=[c[1][1] for c in C]; lo,hi=min(ys),max(ys)
    for i,p,u,b in sorted(C,key=lambda c:-c[1][1]):
        nn=H.normal(B[H.POLY[i]]); nn/=np.linalg.norm(nn); l=.64-.42*(p[1]-lo)/(hi-lo)+.055*rs.randn(); d=.70+.20*rs.rand(); d*=.82 if b=='Neck' else 1
        PARTS.append(dict(kind='wool',pv=H.POLY[i],u=u,d=d,o=rs.rand(),y=H.RST[H.POLY[i]][:,1].mean(),z=(4.6 if 'UpLeg' not in b else 4.55,-p[1]),q=None,fill=ramp(l+.24),fill2=ramp(max(.30,l-.02)),name='양털'))
cores(); facets(); limbs(); strands(); wool(); PARTS.sort(key=lambda p:p['z'])
def state(kind,ph,u,clock,stream=1.,prev=None,P=None):
    'one moment of the animal'
    P=H.view(H.pose(kind,ph,u)) if P is None else P; O=np.zeros((len(PARTS),5)); w=lambda y:float(ss(u*1.8-.8*np.clip((y+5)/8.5,0,1)))
    for i,p in enumerate(PARTS):
        k=p['kind']
        if k=='facet':
            s=P[p['pv']]; c=s[:,:2].mean(0); M=(p['inv']@(s[:,:2]-c)).T@p['r']; n=H.normal(s); th,sx,sy=fit(M,None)
            f=0. if n[2]<=0 else 1.
            if 'tb' in p: f*=1-float(ss((w(2.6)-.42)/.12))
            bc,bs=box(p['q']); cc=c+R(th)@(bc*np.array([sx,sy])); O[i]=(*cc,bs[0]*sx*f,bs[1]*sy*f,th)
        elif k=='limb': a_,b_=P[p['a']][:2],P[p['b']][:2]; d=b_-a_; L=np.hypot(*d); th=math.atan2(d[1],d[0]); O[i]=(*(a_+R(th)@(p['bc']*L)),p['bs'][0]*L,p['bs'][1]*L,th)
        elif k=='mane':
            j=p['k']; a=q_(j); wv=math.sin(clock*OM-a*4.2+j*.9)*.20*stream+math.sin(clock*2*OM+j*1.7)*.07*stream; r=P[I_mane[j]][:2]; th=math.pi+.16-.42*a+wv-(.10 if not p['near'] else 0); L=(1.25+1.05*math.sin(math.pi*min(1,a*.8+.18)))*(.86+.28*((j*5)%7)/6); wd=.30; c=r+np.array([math.cos(th),math.sin(th)])*L*.46
            m=j//2; hp=P[(I_hn if p['near'] else I_hf)[m]][:2]; o=P[(I_hn if p['near'] else I_hf)]; d=o[min(NH-1,m+1)][:2]-o[max(0,m-1)][:2]; s=m/(NH-1); th2=math.atan2(d[1],d[0])+math.pi/2; L2=(.80*(1-s)**.62+.12)*.90; w2=max(.16,np.hypot(*d)*.95); t=float(ss(w(-4.4+1.2*a)*1.25-.25*s)); dt=(th2-th+math.pi)%(2*math.pi)-math.pi; lift=np.array([-.5,-.55])*math.sin(math.pi*t); O[i]=(*(c*(1-t)+hp*t+lift),L*(1-t)+L2*t,wd*(1-t)+w2*t,th+dt*t)
        elif k=='tail':
            j=p['k']; r=P[I_tail[j]][:2]; f=j/(NT-1); wv=math.sin(clock*OM+j*.5)*.16*stream; th=math.pi+.30-.62*f+wv-.1; L=(1.9+1.1*math.sin(math.pi*f))*(.8+.3*((j*5)%7)/6); t=w(2.8); L0=L; L=L*(1-t)+.85*t; th=th*(1-t)+(math.pi+.9-1.1*f)*t; O[i]=(*(r+np.array([math.cos(th),math.sin(th)])*L*.46),L,.40*L/L0**.0*(1/(2.4+.5*((j*5)%7)/6)) ,th)
        elif k=='beard': j=p['k']; t=w(-4.6); r=P[I_beard[j]][:2]; th=math.pi/2+.35*stream+.10*math.sin(clock*OM+j); L=(.95-.07*abs(j-3))*t; O[i]=(*(r+np.array([math.cos(th),math.sin(th)])*L*.45),L,.18*L,th)
        elif k=='nostril': r=P[I_face[0]][:2]; O[i]=(*r,.13,.085,.0)
        elif k in('mouth','lid'): a_,b_=(P[I_face[1]][:2],P[I_face[2]][:2]) if k=='mouth' else (P[I_face[4]][:2],P[I_face[3]][:2]); d=b_-a_; O[i]=(*((a_+b_)/2),np.hypot(*d)*1.1,.075 if k=='mouth' else .10,math.atan2(d[1],d[0]))
        elif k=='goatear': t=w(-4.0); r=P[I_ear[p['k']]][:2]+np.array([-.10,.30]); th=math.pi-.42+.10*math.sin(clock*OM+1); L=.95*t; O[i]=(*(r+np.array([math.cos(th),math.sin(th)])*L*.45),L,L*.34,th)
        elif k=='hcore':
            o=P[I_hn if p['k']==0 else I_hf][:,:2]; f=HREF[p['k']]; A=f-f.mean(0); B=o-o.mean(0); th=math.atan2((A[:,0]*B[:,1]-A[:,1]*B[:,0]).sum(),(A*B).sum()); sc=np.sqrt((B**2).sum()/(A**2).sum()); g=float(ss((w(-3.4)-.55)/.45)); cb,bs=box(HCORE); cc=o.mean(0)+R(th)@((cb-HREF[0].mean(0))*sc*g); O[i]=(*cc,bs[0]*sc*g,bs[1]*sc*g,th)
        elif k=='ear': t=w(-4.2); r=P[I_ear[p['k']]][:2]; th=-1.25*(1-t)+(-math.pi+.02)*t-.06*math.sin(clock*OM); L=.62*(1-t)+.02*t; O[i]=(*(r+np.array([math.cos(th),math.sin(th)])*L*.4),L,L*.36,th)
        elif k in('eye','glint'): r=P[I_eye[0]][:2]; d=.21 if k=='eye' else .075; r=r+(0 if k=='eye' else np.array([.03,-.045])); O[i]=(*r,d,d,0)
        elif k=='core': c,b=box(P[p['v']][:,:2]); O[i]=(*c,b[0]*p['k'][0],b[1]*p['k'][1],0)
        elif k=='wool': c=(P[p['pv']]*p['u'][:,None]).sum(0)[:2]; t=float(ss(np.clip((w(p['y'])*1.35-.35*p['o']),0,1))); z=t*(1+.45*math.sin(math.pi*t)); O[i]=(*c,p['d']*z,p['d']*z,0)
    if prev is not None: O[:,4]=prev[:,4]+(O[:,4]-prev[:,4]+math.pi)%(2*math.pi)-math.pi
    return O
def q_(j): return j/(NMA-1)
def draw(d,O,X,Y,S,im=None):
    for p,(cx,cy,w,h,a) in zip(PARTS,O):
        if w*S<.6 or h*S<.6: continue
        if p['q'] is None: n=20; g=np.array([(math.cos(t)*.5,math.sin(t)*.5) for t in np.linspace(0,2*math.pi,n,endpoint=False)])
        else: bc,bs=box(p['q']); g=(p['q']-bc)/bs
        v=(g*np.array([w,h]))@R(a).T; v=[(X+(cx+x)*S,Y+(cy+y)*S) for x,y in v]
        d.polygon(v,fill=p['fill']); 
        if p['kind']=='facet': d.line(v+[v[0]],fill=p['fill'],width=4,joint='curve')
        if p['kind']=='wool': v2=(g*.62*np.array([w,h])+np.array([w,h])*[-.07,-.12]); d.polygon([(X+(cx+x)*S,Y+(cy+y)*S) for x,y in v2],fill=mixc(p['fill'],(255,190,130),.28))
if __name__=='__main__':
    from PIL import Image, ImageDraw
    T=Image.new('RGB',(3840,2880),(34,30,84)); d=ImageDraw.Draw(T); print(len(PARTS),{k:sum(p['kind']==k for p in PARTS) for k in set(p['kind'] for p in PARTS)})
    for k,(kd,ph,u) in enumerate((('Run',0,0),('Run',.3,0),('Run',.7,0),('Run',.1,.35),('Run',.5,.6),('Run',.9,.85),('Run',.25,1),('Run',.65,1),('Jump',.4,1))): draw(d,state(kd,ph,u,k*.37),k%3*1280+640,k//3*960+880,104)
    T.resize((1920,1440),Image.LANCZOS).save('/tmp/claude-0/s/209586029915/scratchpad/h.png')
