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
I_eye=H.extra(np.array([[-.46,-3.98,6.22]]),[{'Head':1}]); I_ear=H.extra(np.array([[-.34,-3.42,6.78],[.34,-3.46,6.78]]),[{'Head':1}]*2)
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
def facets():
    for i,pv in enumerate(H.POLY):
        vis=[H.normal(s[pv]) for s in SAMP]; f=[v[2]/(np.linalg.norm(v)+1e-9) for v in vis]
        if sum(x>.02 for x in f)<3: continue
        g=END0[pv]; gn=H.normal(g); p0=(g if gn[2]>.25*np.linalg.norm(gn) else BASE[pv])[:,:2]; c=p0.mean(0); q=Q=p0-c; r=np.eye(2); inv=np.linalg.pinv(Q)      # drawn as it stands at the end, so that it lies straight on the slide
        bn=bone(i)
        if bn in('Body','Torso','Hips','Shoulders','Back','Neck') or 'Tail' in bn:          # the wool covers these in the end, so they may lie whichever way fits the run best
            p0=BASE[pv][:,:2]; Q=p0-p0.mean(0); inv=np.linalg.pinv(Q); Ms=[((inv@(s[pv][:,:2]-s[pv][:,:2].mean(0))).T) for s,x in zip(SAMP[:12],f) if x>.02] or [np.eye(2)]; best=None
            for a in np.linspace(0,math.pi/2,10)[:-1]:
                e=0
                for M in Ms: N=M@R(a); th,sx,sy=fit(N,None); e+=np.abs(N-R(th)@np.diag([sx,sy])).sum()
                if best is None or e<best[0]: best=(e,a)
            r=R(best[1]); q=Q@r
        n=np.mean([v/(np.linalg.norm(v)+1e-9) for v,x in zip(vis,f) if x>.02],0); n/=np.linalg.norm(n); b=bone(i); far='.L' in b and ('Leg' in b or 'Foot' in b); l=.50+.46*float(n@LIGHT)+.05*rs.randn()
        hoof=('Foot' in b) ; tail=b in('Tail2','Tail3','Tail4'); z=np.mean([s[pv,2].mean() for s in SAMP]); nearleg='.R' in b and('Leg' in b or 'Foot' in b); layer=0 if far else 1 if tail else 4 if nearleg else 3
        if far: l*=.52
        PARTS.append(dict(kind='facet',pv=pv,r=r,inv=inv,q=q,z=(layer,z),fill=ramp(l*.9,GOLD) if tail or (hoof and RSTz(pv)<.42) else ramp(l),fill2=ramp(l-.10),name='말발굽' if hoof and RSTz(pv)<.42 else '다리' if 'Leg' in b or 'Foot' in b else '꼬리' if tail else '머리' if b=='Head' else '목' if b=='Neck' else '몸'))
def RSTz(pv): return H.RST[pv][:,2].mean()
LEAF=[(-.5,0)]+[(-.5+t,-.5*math.sin(math.pi*t**.75)**.9) for t in np.linspace(.08,.92,9)]+[(.5,0)]+[(-.5+t,.5*math.sin(math.pi*t**.75)**.9) for t in np.linspace(.92,.08,9)]
CORE=[('엉덩이 바탕',('Hips','Back'),(.86,.80),.40),('몸통 바탕',('Torso','Hips'),(.80,.74),.52),('가슴 바탕',('Shoulders','Torso'),(.74,.76),.50),('목 바탕',('Neck',),(.66,.74),.56),('허벅지 바탕',('BackLeg.R','BackUpLeg.R'),(.62,.62),.50)]
def cores():
    'plain rounds under the facets, so that nothing shines through a seam'
    for nm,bs,k,l in CORE:
        v=[i for i in range(347) if H.NM[int(np.argmax(H.W[i]))] in bs]; PARTS.append(dict(kind='core',v=v,k=k,z=(2.5,len(PARTS)*.001),q=None,fill=ramp(l),fill2=ramp(l),name=nm))
def strands():
    for k in range(NMA):
        near=k%2==0; PARTS.append(dict(kind='mane',k=k,near=near,z=(5.2 if near else 2.,k*.01),q=np.array(LEAF),fill=ramp((.50+.34*((k*7)%5)/4)*(1 if near else .62),GOLD),fill2=ramp((.30+.3*((k*3)%5)/4)*(1 if near else .6),GOLD),name='갈기에서 뿔로'))
    for k in range(NT): PARTS.append(dict(kind='tail',k=k,z=(1.5,k*.01),q=np.array(LEAF),fill=ramp(.40+.45*((k*7)%5)/4,GOLD),fill2=ramp(.25+.3*((k*3)%5)/4,GOLD),name='꼬리털'))
    for k in range(NB): PARTS.append(dict(kind='beard',k=k,z=(4.9,k*.01),q=np.array(LEAF),fill=ramp(.62+.3*(k%3)/2,GOLD),fill2=ramp(.42,GOLD),name='수염'))
    for k in range(2): PARTS.append(dict(kind='ear',k=k,z=(5.1 if k==0 else 2.1,0),q=np.array(LEAF),fill=ramp(.72 if k==0 else .4),fill2=ramp(.45 if k==0 else .25),name='귀'))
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
        nn=H.normal(B[H.POLY[i]]); nn/=np.linalg.norm(nn); l=.64-.42*(p[1]-lo)/(hi-lo)+.10*rs.randn(); d=.70+.20*rs.rand(); d*=.82 if b=='Neck' else 1
        PARTS.append(dict(kind='wool',pv=H.POLY[i],u=u,d=d,o=rs.rand(),y=H.RST[H.POLY[i]][:,1].mean(),z=(4.6 if 'UpLeg' not in b else 4.55,-p[1]),q=None,fill=ramp(l+.24),fill2=ramp(l-.03),name='양털'))
cores(); facets(); strands(); wool(); PARTS.sort(key=lambda p:p['z'])
def state(kind,ph,u,clock,stream=1.,prev=None,P=None):
    'one moment of the animal'
    P=H.view(H.pose(kind,ph,u)) if P is None else P; O=np.zeros((len(PARTS),5)); w=lambda y:float(ss(u*1.8-.8*np.clip((y+5)/8.5,0,1)))
    for i,p in enumerate(PARTS):
        k=p['kind']
        if k=='facet':
            s=P[p['pv']]; c=s[:,:2].mean(0); M=(p['inv']@(s[:,:2]-c)).T@p['r']; n=H.normal(s); th,sx,sy=fit(M,None)
            if n[2]<=0: f=0.
            else: f=1.
            bc,bs=box(p['q']); cc=c+R(th)@(bc*np.array([sx,sy])); O[i]=(*cc,bs[0]*sx*f,bs[1]*sy*f,th)
        elif k=='mane':
            j=p['k']; a=q_(j); wv=math.sin(clock*OM-a*4.2+j*.9)*.20*stream+math.sin(clock*2*OM+j*1.7)*.07*stream; r=P[I_mane[j]][:2]; th=math.pi+.16-.42*a+wv-(.10 if not p['near'] else 0); L=(1.25+1.05*math.sin(math.pi*min(1,a*.8+.18)))*(.86+.28*((j*5)%7)/6); wd=.30; c=r+np.array([math.cos(th),math.sin(th)])*L*.46
            m=j//2; hp=P[(I_hn if p['near'] else I_hf)[m]][:2]; o=P[(I_hn if p['near'] else I_hf)]; d=o[min(NH-1,m+1)][:2]-o[max(0,m-1)][:2]; s=m/(NH-1); th2=math.atan2(d[1],d[0])+math.pi/2; L2=.80*(1-s)**.62+.12; w2=max(.16,np.hypot(*d)*.95); t=float(ss(w(-4.4+1.2*a)*1.25-.25*s)); dt=(th2-th+math.pi)%(2*math.pi)-math.pi; lift=np.array([-.5,-.55])*math.sin(math.pi*t); O[i]=(*(c*(1-t)+hp*t+lift),L*(1-t)+L2*t,wd*(1-t)+w2*t,th+dt*t)
        elif k=='tail':
            j=p['k']; r=P[I_tail[j]][:2]; f=j/(NT-1); wv=math.sin(clock*OM+j*.5)*.16*stream; th=math.pi+.30-.62*f+wv-.1; L=(1.9+1.1*math.sin(math.pi*f))*(.8+.3*((j*5)%7)/6); t=w(2.8); L0=L; L=L*(1-t)+.85*t; th=th*(1-t)+(math.pi+.9-1.1*f)*t; O[i]=(*(r+np.array([math.cos(th),math.sin(th)])*L*.46),L,.40*L/L0**.0*(1/(2.4+.5*((j*5)%7)/6)) ,th)
        elif k=='beard': j=p['k']; t=w(-4.6); r=P[I_beard[j]][:2]; th=math.pi/2+.35*stream+.10*math.sin(clock*OM+j); L=(.95-.07*abs(j-3))*t; O[i]=(*(r+np.array([math.cos(th),math.sin(th)])*L*.45),L,.18*L,th)
        elif k=='ear': t=w(-4.2); r=P[I_ear[p['k']]][:2]; th=-1.25*(1-t)+(-math.pi+.02)*t-.06*math.sin(clock*OM); L=.62*(1-t)+.72*t; O[i]=(*(r+np.array([math.cos(th),math.sin(th)])*L*.4),L,L*.36,th)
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
