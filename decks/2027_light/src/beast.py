"""A creature woven from threads of light: silk strands run from the nose to the tail over a galloping skeleton; horse flows into goat,
its mane winds up into golden horns and its threads curl into wool.  Pure numpy, real 3D.
units: 1/1500 of the animal's length, x forward, y down, z towards the viewer, origin = body centre"""
import os, math, numpy as np
from scipy import ndimage as ndi
HERE=os.path.dirname(os.path.abspath(__file__)); Dt={k:v for k,v in np.load(HERE+'/anatomy.npz').items()}; _g={(n,q):Dt[f'goat_{n}_{q}'] for n in ('hb','ff') for q in ('up','lo','pv','kn')}
for n,m,d in (('hb','hb',-14),('hf','hb',34),('fb','ff',-14),('ff','ff',34)):      # hind legs become hind legs, fore legs fore legs
    for q in ('up','lo','pv','kn'): Dt[f'goat_{n}_{q}']=_g[m,q]+np.array([d,0]) if q in('pv','kn') else _g[m,q]
U=float(Dt['U']); rs=np.random.RandomState(2027)
ss=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1)); HC=Dt['horse_C'].astype(float); GC=Dt['goat_C'].astype(float); LEG=('hb','hf','fb','ff'); ZL={'hb':84,'hf':-84,'fb':70,'ff':-70}
XS=np.linspace(-780,780,521); YS=np.linspace(-60,780,281)
def shift(m,d): return ndi.shift(m.astype(float),(d[1]*U,d[0]*U),order=0)>.5
def tube(kind):
    'the trunk as a tube: for every x the middle and half height of the outline, thighs and shoulders included'
    m=Dt[kind+'_body'].copy(); C=Dt[kind+'_C']
    for n in LEG:
        up=Dt[f'{kind}_{n}_up'].copy(); h=up.shape[0]; up[int(h/2+95*U):]=0; m|=shift(up,Dt[f'{kind}_{n}_pv']-C)
    m=ndi.binary_closing(m,iterations=6); h,w=m.shape; col=np.clip(((XS*U)+w/2).astype(int),0,w-1); any_=m.any(0)[col]; t=m.argmax(0)[col]; b=h-1-m[::-1].argmax(0)[col]; x0,x1=XS[any_][0],XS[any_][-1]
    f=lambda v:ndi.gaussian_filter1d(np.interp(XS,XS[any_],((v-h/2)/U)[any_]),3.); top,bot=f(t),f(b); return (top+bot)/2,(bot-top)/2,x0,x1
def leg(kind,n):
    'a leg as a tube along y, hip at 0: centre line and half width, thigh and shank in one'
    u=Dt[f'{kind}_{n}_up']; l=shift(Dt[f'{kind}_{n}_lo'],Dt[f'{kind}_{n}_kn']-Dt[f'{kind}_{n}_pv']); m=ndi.binary_fill_holes(u|l); h,w=m.shape; row=np.clip((YS*U+h/2).astype(int),0,h-1); a=m.any(1)[row]; L=m.argmax(1)[row]; R=w-1-m[:,::-1].argmax(1)[row]; f=lambda v:ndi.gaussian_filter1d(np.interp(YS,YS[a],((v-w/2)/U)[a]),2.2 if kind=='horse' else 11,mode='nearest'); l_,r_=f(L),f(R); return (l_+r_)/2,np.maximum(7,(r_-l_)/2),YS[a][-1]
# the horse along its spine, rump to nostril: x y radius of the trunk, and half its breadth
SP=np.array([(292,500,40,30),(312,505,112,80),(370,512,176,118),(450,518,198,128),(560,520,178,120),(680,516,160,110),(800,535,176,120),(905,548,204,130),(1000,530,220,132),(1080,462,206,122),(1136,360,164,98),(1188,256,126,80),(1244,166,104,68),(1306,112,92,62),(1358,128,92,62),(1392,190,90,58),(1414,268,70,48),(1428,336,58,42),(1437,384,54,38),(1441,412,40,28),(1443,426,12,10)],float)
def spline(n=900):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(SP[:,:2],axis=0).T))]; t=np.linspace(0,d[-1],n); Z=np.stack([np.interp(t,d,SP[:,i]) for i in range(4)],1); Z=np.pad(Z,((90,90),(0,0)),mode='reflect',reflect_type='odd'); Z=ndi.gaussian_filter1d(Z,19,axis=0)[90:-90]; T=np.gradient(Z[:,:2],axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; dT=np.gradient(T,axis=0)/np.hypot(*np.gradient(Z[:,:2],axis=0).T)[:,None]; kap=dT[:,1]*T[:,0]-dT[:,0]*T[:,1]; return Z[:,0]-HC[0],Z[:,1]-HC[1],Z[:,2],Z[:,3],-T[:,1],T[:,0],kap
HSP=spline(); HV=np.linspace(0,1,len(HSP[0]))
TG=tube('goat'); LH={n:leg('horse',n) for n in LEG}; LG={n:leg('goat',n) for n in LEG}
NB,NL,NM=150000,15000,104000; STR=104
def build():
    global Bd,Lg,Mn
    k=rs.randint(0,STR,NB); dust=rs.rand(NB)<.24; Bd=dict(v=rs.rand(NB)**.93,phi=np.where(dust,rs.rand(NB),(k+.5)/STR)*2*np.pi,k=k,dust=dust,g=rs.randn(NB,3),q=rs.rand(STR)[k],w=(.45+1.3*rs.rand(STR)**2)[k])
    Lg={}
    for n in LEG: k=rs.randint(0,20,NL); dust=rs.rand(NL)<.25; Lg[n]=dict(v=rs.rand(NL),phi=np.where(dust,rs.rand(NL),(k+.5)/20)*2*np.pi,g=rs.randn(NL,3),w=(.6+.9*rs.rand(20))[k],q=rs.rand(20)[k])
    M=640; k=rs.randint(0,M,NM); s=rs.rand(NM)**.85; r=lambda:rs.rand(M)[k]; Mn=dict(k=k,s=s,mane=k<430,q=r(),ph=r()*6.28,len=.70+.55*r(),zs=(rs.randn(M)*.5)[k],th=rs.randn(NM),th2=rs.randn(NM),side=np.where(rs.rand(M)[k]>.5,1,-1),lane=(k%15)/15*2*np.pi,w=(.5+1.2*rs.rand(M)**2)[k],beard=(k<430)&(k%13==0))
build()
Er=dict(s=rs.rand(7000),sd=np.where(rs.rand(7000)>.5,1,-1),a=(rs.randint(0,14,7000)+.5)/14*2*np.pi)
wave=lambda x,u:ss(u*1.75-.75*(1-np.clip((x+760)/1500,0,1)))         # the head turns first, the tail last
H0={'hf':-6,'ff':30,'ffk':-35}
def swing(ph,u,amp,still,pose):
    o={}
    for n,p,A,c in (('hb',0,47,4),('hf',.13,45,0),('fb',.47,46,-8),('ff',.62,48,-12)):
        a=2*math.pi*(ph+p); hip=c+A*amp*(math.cos(a)+.16*math.cos(2*a+.6)); f=max(0,math.sin(a-.30))**1.15*(92 if n[0]=='f' else 70)*amp; w=1-float(wave(np.array(300. if n[0]=='f' else -300.),u)); ph_,pf=pose.get(n,(0,0)); o[n]=(math.radians((hip+0)*(1-still)+ph_*still+H0.get(n,0)*w),math.radians(f*(1-still)+pf*still+H0.get(n+'k',0)*w))
    return o
def R2(x,y,a): c,s=np.cos(a),np.sin(a); return x*c-y*s,x*s+y*c
def cloud(ph,u,amp=1.,still=0.,clock=0.,pose={}):
    'all particles of the animal; u 0 horse .. 1 goat, still 0 gallop .. 1 the given pose. returns P, rim light, gold, weight, run = place along its thread'
    a=2*math.pi*ph; am=amp*(1-still); ext=1+.060*am*math.cos(a+.2)
    def spine(x,y,z): return np.stack([x*ext,y-16*am*math.sin(a+.5)*(x/620)**2*np.sign(x+1e-9)*1.+13*am*math.cos(a)*(1-(x/500)**2)*.6,z],-1)
    b=Bd; v=b['v']; hx_,hy_,hr,hz,nx,ny,kp=[np.interp(v,HV,q_) for q_ in HSP]; xg=TG[2]+(TG[3]-44-TG[2])*v; t=wave(.5*(hx_+xg),u); I=lambda A,x:np.interp(x,XS,A); tp=4*t*(1-t)
    ph_=b['phi']+.30*np.sin(v*5.2+b['q']*.8)+.20*np.sin(v*9-clock*2.2)*(.35+tp); endg=np.sqrt(np.clip(1-np.abs(2*v-1)**7,0,1))*(1-.25*ss((v-.93)/.07)); ends=1-(1-np.clip(np.minimum(v,1-v)*40,0,1))*.5; r=1+tp*(.13*np.sin(v*16-clock*9+b['q']*6.3)+.07); cy,cz=np.cos(ph_),np.sin(ph_)
    off=hr*cy; J=np.clip(1-1.12*kp*off,0,1.3); lim=.80/np.maximum(np.abs(kp),1e-5); off=np.where(off*kp>0,np.sign(off)*np.minimum(np.abs(off),lim),off); A_=np.stack([hx_+nx*off*r,hy_+ny*off*r,hz*cz*r],-1); gm,gh=I(TG[0],xg),I(TG[1],xg); wool=ss((t-.45)/.55)*np.clip((430-xg)/130,0,1); B_=np.stack([xg,gm+gh*endg*cy*(r+.07*wool),np.minimum(gh*.94,165)*endg*cz*(r+.10*wool)],-1); Q=A_*(1-t[:,None])+B_*t[:,None]
    cu=b['q']*6.28+xg*.085+1.2*np.sin(xg*.021+b['k']); A=25*wool*(.7+.6*b['q']); x=Q[:,0]+A*.9*np.cos(cu+.8); y=Q[:,1]+A*np.sin(cu); z=Q[:,2]+A*np.cos(cu)*.9
    j=np.where(b['dust'],7.,1.5)[:,None]*b['g']; P=spine(x,y,z)+j; edge=np.abs(cy)**5; out=[(P,edge*.9+.05,0*v,b['w']*np.where(b['dust'],.55,1.)*(1+.25*wool)*(.45+.55*ends)*(J*np.clip(hr/95,.34,1)*(1-t)+np.clip(gh/95,.30,1)*t),v*6+b['q']*3)]
    sw=swing(ph,u,amp,still,pose)
    for n in LEG:
        h_,g_=Dt[f'horse_{n}_pv']-HC,Dt[f'goat_{n}_pv']-GC; tt=float(wave(np.array((h_[0]+g_[0])/2),u)); pv=h_*(1-tt)+g_*tt; kh,kg=Dt[f'horse_{n}_kn']-Dt[f'horse_{n}_pv'],Dt[f'goat_{n}_kn']-Dt[f'goat_{n}_pv']; kn=kh*(1-tt)+kg*tt; l=Lg[n]; v=l['v']; yh=-55+(LH[n][2]+55)*v; yg=-55+(LG[n][2]+55)*v; y=yh*(1-tt)+yg*tt
        cx=np.interp(yh,YS,LH[n][0])*(1-tt)+np.interp(yg,YS,LG[n][0])*tt; w=np.interp(yh,YS,LH[n][1])*(1-tt)+np.interp(yg,YS,LG[n][1])*tt; slim=(1-.30*ss((60-y)/120))*(1-(.34*(1-tt)+.16*tt)*ss((y-70)/130)*(1-.55*ss((v-.86)/.10))); c_=np.cos(l['phi']+.5*np.sin(v*4+l['q'])); s_=np.sin(l['phi']+.5*np.sin(v*4+l['q'])); x=cx+w*c_*slim*.94; z=np.minimum(w,46)*s_*slim
        h,f=sw[n]; kw=ss((y-kn[1]+44)/88); dx,dy=R2(x-kn[0],y-kn[1],f*kw); x,y2=dx+kn[0],dy+kn[1]; hw=ss((y+70)/150); x,y2=R2(x,y2,h*(.25+.75*hw)); root=spine(np.array([pv[0]]),np.array([pv[1]]),np.array([0.]))[0]; zz=ZL[n]; side=ss((y+20)/120); P=np.stack([x+root[0],y2+root[1],z+zz*(.72+.28*side)],-1)+2.*l['g']
        out.append((P,(np.abs(c_)**4*.9)*side+.03,np.full(NL,0.)+ss((v-.93)/.05)*(.85-.55*tt),l['w']*(.10+.90*side)*(1. if zz>0 else .55)*(1+ .5*ss((v-.93)/.05)),v*3+l['q']))
    m=Mn; s=m['s']; q=m['q']; fl=lambda f,k:np.sin(f*s*6.2-clock*10.5+m['ph']*.45+k)
    rx,ry=1352-370*q-HC[0],22+262*q+30*np.sin(q*3)-HC[1]; L=505*m['len']*(.50+.50*np.sin(np.pi*np.clip(q*.88+.10,0,1))); lag=.10*am*math.sin(a-.8); mane=np.stack([rx-L*s*(.95-.10*s),ry-L*(.30+lag)*np.sin(s*2.0)+62*s*fl(.95,0)+46*s*s*fl(1.9,1.1)+1.6*m['th'],(m['zs']*120+46*fl(.8,1.3))*s**.8+1.6*m['th2']],-1)
    L=640*m['len']; tail=np.stack([330-HC[0]-L*s*(.97-.12*s),418-HC[1]-L*(.20-lag)*np.sin(s*2.5+.1)+95*s*s*fl(.85,.4)+(q-.5)*200*s**.8+1.6*m['th'],(m['zs']*100+36*fl(.7,2))*s**.8+1.6*m['th2']],-1)
    hx=s**.95; turn=math.radians(-16)+np.radians(478)*hx; rr=(150+58*np.sin(np.pi*np.clip(hx*1.55,0,1)))*(1-.60*hx**1.15); tb=(66*(1-hx)**.62+4)*(1+.045*np.sin(hx*74)); ln=m['lane']+hx*1.6+.05*m['th']; bx,by=1188-GC[0],168-GC[1]; horn=np.stack([bx-20+np.cos(turn)*(rr+tb*np.cos(ln)),by-22-np.sin(turn)*(rr+tb*np.cos(ln))*1.02,m['side']*(52+190*hx**1.3)+tb*np.sin(ln)],-1)
    beard=np.stack([1370-GC[0]+(q-.5)*84-50*s+12*fl(.8,0)*s,492-GC[1]+210*s*m['len'],m['zs']*34*(1-.6*s)],-1); vv=(m['k']*.6180339)%1*.86; xg=TG[2]+(TG[3]-TG[2])*(vv+.05*s); pp=m['ph']; A=27.; cu=s*17+m['ph']; wl=np.stack([xg-60*s+A*np.cos(cu),np.interp(xg,XS,TG[0])+np.interp(xg,XS,TG[1])*np.cos(pp)*1.06+A*np.sin(cu),np.minimum(np.interp(xg,XS,TG[1]),165)*np.sin(pp)*1.08+A*np.cos(cu)*.6],-1)
    isb=m['beard']; st=np.where(m['mane'][:,None],mane,tail); go=np.where(isb[:,None],beard,np.where(m['mane'][:,None],horn,wl)); t=wave(np.where(m['mane'],rx+120,-420.),u); t=ss(t*1.5-.5*s*np.where(m['mane'],1,.4)); tp=4*t*(1-t); P=st*(1-t[:,None])+go*t[:,None]+tp[:,None]*np.stack([-40*s,(-120*np.sin(np.pi*s)-30)*m['mane'],50*np.sin(m['ph']+5*t)],-1)
    gold=np.where(m['mane'],np.where(isb,.62-.35*t,.20+.80*t),.20*(1-t)); ri=np.where(m['mane']&~isb,t*(np.abs(np.cos(ln))**3*.8+.25*np.clip(np.sin(hx*74),0,1))+(1-t)*(.30+.45*(1-s)),.30+.35*(1-s)); taper=np.where(m['mane'],((1-t)*(1.15-.80*s)*.80+t*.95),(1.15-.80*s)*.80*(1-t)+.34*t); out.append((spine(*P.T),ri,gold,m['w']*taper,s*3+q*4))
    E=Er; s=E['s']; sd=E['sd']; a_=E['a']; w=np.sin(np.pi*np.clip(.16+.84*s,0,1))**.8; eh=np.stack([1384-HC[0]+26*s+w*17*np.cos(a_)-8*s*s,62-HC[1]-88*s+w*6*np.cos(a_),sd*(40+14*s)+w*12*np.sin(a_)],-1); eg=np.stack([1268-GC[0]-120*s+w*7*np.cos(a_),262-GC[1]+58*s*s+w*24*np.cos(a_),sd*(96+40*s)+w*12*np.sin(a_)],-1); t=wave(np.full(len(s),620.),u)[:,None]; out.append((spine(*(eh*(1-t)+eg*t).T),.35+.5*np.abs(np.cos(a_))**4,0*s,np.full(len(s),.62)*(1-.5*t[:,0]),s*3))
    t=float(wave(np.array(600.),u)); e=np.array([1385-HC[0],150-HC[1],0])*(1-t)+np.array([1356-GC[0],270-GC[1],0])*t; eye=spine(np.array([e[0]]),np.array([e[1]]),np.array([118.]))[0]
    return [np.concatenate([o[i] for o in out]) for i in range(5)]+[eye]
SD3=np.random.RandomState(7).rand(NB+4*NL+NM+9000); SD=np.random.RandomState(5).rand(NB+4*NL+NM+9000); SD2=np.random.RandomState(6).rand(NB+4*NL+NM+9000)
def view(P,yaw,pitch,scale,cx,cy,f=3000.):
    c,s=math.cos(yaw),math.sin(yaw); x=P[...,0]*c+P[...,2]*s; z=-P[...,0]*s+P[...,2]*c; cp,sp=math.cos(pitch),math.sin(pitch); y=P[...,1]*cp-z*sp; z=P[...,1]*sp+z*cp; k=f/(f-z); return cx+x*k*scale,cy+y*k*scale,k,z
def splat(buf,x,y,rgb):
    h,w,_=buf.shape; xi=np.floor(x).astype(int); yi=np.floor(y).astype(int); ok=(xi>=0)&(yi>=0)&(xi<w-1)&(yi<h-1); xi,yi,fx,fy,rgb=xi[ok],yi[ok],(x-np.floor(x))[ok],(y-np.floor(y))[ok],rgb[ok]; b=yi*w+xi
    for dx,dy,q in ((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
        for c in range(3): buf[...,c]+=np.bincount(b+dx+dy*w,q*rgb[:,c],h*w).reshape(h,w)
RED=np.array([1.,.028,.022]); HOT=np.array([1.,.20,.07]); WINE=np.array([.50,.0,.055]); GOLD=np.array([1.,.50,.085]); PALE=np.array([1.,.80,.42])
def body(shape,ph,u,cx,cy,scale,yaw=0.,pitch=0.,amp=1.,still=0.,clock=0.,pose={},roll=0.,**_):
    'where the animal is solid, 0 .. 1, so that what stands behind it does not shine through'
    h,w=shape[0]//4,shape[1]//4; sc=w/1920; P,rim,gold,wt,run,eye=cloud(ph,u,amp,still,clock,pose); lv=np.concatenate([Lg[n]['v'] for n in LEG]); k=np.r_[np.arange(0,NB,3),NB+np.nonzero(lv>.30)[0][::2],np.nonzero(gold>.9)[0]]; P=P[k]
    if roll: px,py=R2(P[:,0],P[:,1],roll); P=np.stack([px,py,P[:,2]],-1)
    x,y,_,_=view(P,yaw,pitch,scale*sc,cx*sc,cy*sc); b=np.zeros((h,w,1)); xi,yi=x.astype(int),y.astype(int); ok=(xi>=0)&(yi>=0)&(xi<w)&(yi<h); m=np.bincount(yi[ok]*w+xi[ok],minlength=h*w).reshape(h,w)>0; m=ndi.binary_opening(ndi.binary_closing(np.pad(m,4),iterations=2),iterations=1)[4:-4,4:-4].astype(float); m=ndi.gaussian_filter(m,1.0); return np.clip(ndi.zoom(m,4,order=1,mode='nearest',grid_mode=True)*1.5-.45,0,1)
def draw(buf,ph,u,cx,cy,scale,yaw=0.,pitch=0.,amp=1.,still=0.,clock=0.,gain=1.,sub=3,shut=.026,mirror=None,wd=None,pose={},part=1.,roll=0.,asm=1.):
    'adds the animal to buf, its reflection in a floor at y = mirror to wd'
    sc=buf.shape[1]/1920
    a0,a1=[cloud(ph+o,u,amp,still,clock+o*.5,pose) for o in (-shut/2,shut/2)]; sub=2
    for j in range(sub):                                # a continuous shutter: every particle is caught at its own instant
        q_=((SD3[:len(a0[0])]+j*.5)%1)[:,None]; P=a0[0]*(1-q_)+a1[0]*q_; rim,gold,wt,run,eye=a0[1],a0[2],a0[3],a0[4],(a0[5]+a1[5])/2
        if asm<1: g=SD[:len(P)]; q_=ss(asm*1.75-.75*g); m=(1-q_); P=P+np.stack([-m*(700+1500*SD2[:len(P)]),m*(260*np.sin(g*40+asm*5)+120*(SD2[:len(P)]-.5)),m*400*np.cos(g*33)],-1); wt=wt*(.10+.90*q_)*np.clip(asm*5,0,1)
        if roll: px,py=R2(P[:,0],P[:,1],roll); P=np.stack([px,py,P[:,2]],-1); ex,ey=R2(eye[0],eye[1],roll); eye=np.array([ex,ey,eye[2]])
        x,y,k,z=view(P,yaw,pitch,scale*sc,cx*sc,cy*sc); near=np.clip((z+190)/380,0,1); top=np.clip(.55-P[:,1]/900,0,1); pu=np.clip(np.sin(run*3.1-clock*8.),0,1)**14
        c=(WINE*.55)[None]*(1-rim)[:,None]+RED[None]*(.30+.55*near*top+.5*rim)[:,None]+HOT[None]*(1.25*rim*(.35+.65*top))[:,None]; g=(GOLD[None]*(.55+.7*near)[:,None]+PALE[None]*(1.5*rim)[:,None]); c=c*(1-gold[:,None])+g*gold[:,None]; c=c+(HOT[None]*(1-gold[:,None])+PALE[None]*gold[:,None])*(pu*1.5)[:,None]
        C=c*(wt*(.30+.70*near)*gain/sub*(scale/.5)**2*sc*sc*.42*part)[:,None]; splat(buf,x,y,C)
        ex,ey,_,ez=view(eye[None],yaw,pitch,scale*sc,cx*sc,cy*sc); n=900; rr=np.abs(np.random.RandomState(3).randn(n))**1.6*3.4*sc*scale/.5; an=np.random.RandomState(4).rand(n)*6.28; splat(buf,ex+rr*np.cos(an)*1.35,ey+rr*np.sin(an),np.tile(PALE*(.36*gain/sub*part*min(1,asm*asm)),(n,1)))
        if mirror is not None: m=2*mirror*sc-y; fd=np.clip(1-(m-mirror*sc)/(330*sc),0,1)**1.5*(m>mirror*sc-2); r_=np.random.RandomState(j); splat(wd,x+r_.randn(len(x))*3*sc,m+r_.randn(len(x))*(2+13*(1-fd))*sc,C*fd[:,None]*.40)
    return buf
def finish(buf,bloom=1.,expo=1.):
    'bloom, and a film curve that keeps the reds red'
    H_,W_=buf.shape[:2]; b=buf.copy(); h=W_/1920
    for s,w in ((1.6,.42),(6,.30),(20,.22),(64,.17)):
        q=max(1,int(s*h/3)); hh,ww=(H_+q-1)//q,(W_+q-1)//q; pad=np.pad(buf,((0,hh*q-H_),(0,ww*q-W_),(0,0)),mode='edge') if q>1 else buf; lo=pad.reshape(hh,q,ww,q,3).mean((1,3)) if q>1 else pad; g=ndi.gaussian_filter(lo,(s*h/q,s*h/q,0)); g=g if q==1 else np.stack([ndi.zoom(g[...,c],q,order=1,mode='nearest',grid_mode=True) for c in range(3)],-1)[:H_,:W_]; b+=g*w*bloom
    b=b*expo; L=b.max(-1,keepdims=True)+1e-9; d=b/L*(1-np.exp(-L*1.25)); w=np.clip(1-np.exp(-np.clip(L-1.5,0,None)*.22),0,1)*.85; d=d*(1-w)+w*np.array([1,.93,.84]); return np.clip(d,0,1)**(1/2.2)
