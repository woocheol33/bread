"""The horse becomes the goat without breaking stride: body, legs, mane, tail, eyes all flow over, head first.   morph.py M:0 | G:0 | K2:0 | look"""
import sys, papercut as P
from papercut import *
from scipy.optimize import linear_sum_assignment
CW,CHH=1900,1700                                         # canvas in silhouette units, the body centre in the middle
def parts(kind):
    'masks of body and legs on canvases centred on their joints, plus the recipe of every strip and eye'
    R.reset(64,64,1); rec=[]; dots=[]; o0,d0=P.strip,P.dot
    class Dummy: pass
    def rs_(Pt,w,col,z,pv,mats,t=.03): rec.append((np.array(Pt,float)-np.array(pv),w,col,z)); return Dummy()
    def rd_(x,y,r,col,z,pv,mats): dots.append((x-pv[0],y-pv[1],r,col,z)); return Dummy()
    grab={}; s0=P.stack
    def st(m,cols,u,pv,z0=0,step=.085,inset=None,mats={},dirx=-.18,diry=-.35): grab.setdefault('s',[]).append((np.array(m),cols,pv,z0,step)); return s0(np.zeros((64,64)),[],u,pv) if False else bpy.data.objects.new('E',None)
    P.strip,P.dot,P.stack=rs_,rd_,st; root,J=rig(kind); P.strip,P.dot,P.stack=o0,d0,s0
    def centre(m,pv):
        c=np.zeros((int(CHH*U),int(CW*U))); oy,ox=int(c.shape[0]/2-(pv[1]*U+40)),int(c.shape[1]/2-(pv[0]*U+40)); h,w=m.shape; y0,x0=max(0,oy),max(0,ox); y1,x1=min(c.shape[0],oy+h),min(c.shape[1],ox+w); c[y0:y1,x0:x1]=m[y0-oy:y1-oy,x0-ox:x1-ox]; return c
    S=grab['s']; out=dict(body=centre(S[0][0],S[0][2]),C=S[0][2],legs={},strips=rec,dots=dots)
    for i,n in enumerate(('hb','hf','fb','ff')): up,lo=S[1+2*i],S[2+2*i]; out['legs'][n]=dict(up=centre(up[0],up[2]),lo=centre(lo[0],lo[2]),pv=np.array(up[2],float),kn=np.array(lo[2],float))
    if kind=='goat': out['horn']=centre(S[9][0],S[9][2])
    return out
sdf=lambda m:np.clip(ndi.distance_transform_edt(m>.5)-ndi.distance_transform_edt(m<=.5),-400,400)
ss=lambda u:np.clip(u,0,1)**2*(3-2*np.clip(u,0,1)); hx3=lambda c:np.array([int(c[i:i+2],16) for i in (0,2,4)],float); lerpc=lambda a,b,t:'%02X%02X%02X'%tuple(int(round(v)) for v in hx3(a)*(1-t)+hx3(b)*t)
def prepare():
    global Hh,Gg,SB,SL,PAIR,NEW,DEAD
    Hh,Gg=parts('horse'),parts('goat'); SB=(sdf(Hh['body']),sdf(Gg['body'])); SL={n:{k:(sdf(Hh['legs'][n][k]),sdf(Gg['legs'][n][k])) for k in('up','lo')} for n in Hh['legs']}
    a,b=Hh['strips'],Gg['strips']; cost=np.array([[np.hypot(*(p[0].mean(0)-q[0].mean(0)))+abs(p[1]-q[1])*4 for q in b] for p in a]); i,j=linear_sum_assignment(cost); PAIR=list(zip(i,j)); NEW=[k for k in range(len(b)) if k not in set(j)]; DEAD=[k for k in range(len(a)) if k not in set(i)]
def blend(a,b,t,soft=9.):
    b_=4*t*(1-t); d=a*(1-t)+b*t+soft*U*b_; return 1/(1+np.exp(-ndi.gaussian_filter(d,1.2+1.6*float(np.max(b_)))/1.1))
def res(Pt,n=9): k=np.linspace(0,1,len(Pt)); t=np.linspace(0,1,n); return np.stack([np.interp(t,k,Pt[:,0]),np.interp(t,k,Pt[:,1])],-1)
def wave(x,u): return ss(u*1.75-(.75*(1-np.clip((x+760)/1500,0,1))))         # 0..1, the head turns first, the tail last
def sculpt(u):
    mats={}; root=bpy.data.objects.new('root',None); bpy.context.collection.objects.link(root); J={}; z2=(0,0); cen=(CW/2-40/U,CHH/2-40/U)
    hh,ww=SB[0].shape; X=(np.arange(ww)-ww/2)/U; tx=wave(X,u)[None,:]*np.ones((hh,1)); b=stack(blend(SB[0],SB[1],tx),RED,U,cen,0,.10,mats=mats); b.parent=root; J['body']=b
    for n in ('hb','hf','fb','ff'):
        h,g=Hh['legs'][n],Gg['legs'][n]; ph,pg=h['pv']-Hh['C'],g['pv']-Gg['C']; t=float(wave(ph[0]*.5+pg[0]*.5,u)); far=n in('hf','ff'); cols=RED[:4] if far else RED[:5]; p=ph*(1-t)+pg*t; kh,kg=h['kn']-h['pv'],g['kn']-g['pv']; k_=kh*(1-t)+kg*t
        e=stack(blend(*SL[n]['up'],t,6.),cols,U,cen,0,.06,mats=mats); e.parent=root; e.location=(p[0]/100,-(.30 if not far else -.45),-p[1]/100); J[n]=e; lo=blend(*SL[n]['lo'],t,6.); q=stack(lo,cols[:4],U,cen,-.05,.05,mats=mats); q.parent=e; q.location=(k_[0]/100,0,-k_[1]/100); J[n+'k']=q
        ys=np.nonzero(lo.max(1)>.5)[0].max(); yy=np.arange(hh)[:,None]; hf=sheet(lo*np.clip(yy-(ys-30*U*1.0)+.5,0,1),.5,.17,lerpc(GOLD[2],'2A1210',t),U,cen,mats=mats)
        if hf: hf.parent=q
    put=lambda Pt,w,c,z:setattr(strip(Pt,w,c,z,(0,0),mats),'parent',root) if w>1.5 else None
    for i,j in PAIR:
        a,g=Hh['strips'][i],Gg['strips'][j]; A_,B_=res(a[0]),res(g[0]); t=float(wave((A_.mean(0)[0]+B_.mean(0)[0])/2,u)); arc=4*t*(1-t); M=A_*(1-t)+B_*t+np.array([-40,-70])*arc; put(M,(a[1]*(1-t)+g[1]*t)*(1-.15*arc),lerpc(a[2],g[2],t),a[3]*(1-t)+g[3]*t+.25*arc)
    for j in NEW: g=Gg['strips'][j]; B_=res(g[0]); t=float(ss(wave(B_.mean(0)[0],u)*1.9-.9)); put(B_[0]+(B_-B_[0])*(.3+.7*t),g[1]*t,g[2],g[3])
    for i in DEAD: a=Hh['strips'][i]; A_=res(a[0]); t=float(wave(A_.mean(0)[0],u)); put(A_[0]+(A_-A_[0])*(1-t),a[1]*(1-t),a[2],a[3])
    tH=float(ss(u*1.75-.12))
    if tH>.02:                                            # the horn grows out of the brow, round to the back
        c=(np.array([1140,212])-Gg['C'])*U; Yy,Xx=np.mgrid[0:hh,0:ww]; an=np.degrees(np.arctan2(-(Yy-hh/2-c[1]),Xx-ww/2-c[0])); an=np.where(an<-60,an+360,an); m=Gg['horn']*np.clip((tH*265-45-an)/7+.5,0,1)
        if (m>.5).sum()>200: h=stack(ndi.gaussian_filter(m,1),GOLD[:4],U,cen,.52,.07,[0,.16,.40,.66],mats); h.parent=root
    t=float(wave(600,u))
    for a,g in zip(Hh['dots'],Gg['dots']): v=[p*(1-t)+q*t for p,q in zip((a[0],a[1],a[2],a[4]),(g[0],g[1],g[2],g[4]))]; dot(v[0],v[1],v[2],a[3],v[3]+.05,(0,0),mats).parent=root
    return root,J
def stride(J,ph,u):
    'the gallop, with the horse cut-out\'s own pose corrected only as long as it is a horse'
    gallop(J,ph,'goat',1-.10*u)
    for n,a in HORSE0.items(): e=J[n].rotation_euler; w=1-float(wave(300 if n[0]=='f' else -300,u)); J[n].rotation_euler=(0,e[1]+math.radians(a)*w,0)
MN=36; E0=33
def where(t,u): a=math.pi*t/CYN; w=2*math.pi*t/CYN; return (960,615+46*u-18*abs(math.sin(a)),.95+.03*u,0,-8+3*u+5*math.sin(w),0)
def shot(name,t,u,samples=22):
    s,L=setup(samples); root,J=sculpt(u); root.scale=(SC,)*3; [setattr(o,'rotation_mode','XYZ') for o in [root]+list(J.values())]
    for j in (-.5,0,.5):
        x,y,z,rx,ry,rz=where(t+j,u); root.location=L.location=spot(x,y,z); root.rotation_euler=[math.radians(v) for v in (rx,ry,rz)]; stride(J,(t+j)/CYN,u)
        for o,q in [(root,'location'),(root,'rotation_euler'),(L,'location')]+[(e,'rotation_euler') for k,e in J.items() if k!='body']: o.keyframe_insert(q,frame=10+j)
    s.frame_set(10); R.save(name)
def M(p,of): prepare(); [shot(f'fl/M{i:02d}',E0+i,(i+.5)/MN) for i in range(p,MN,of)]
def G(p,of):
    'twelve strides of the finished goat, in step with the last frame of M'
    play('G','goat',CYN,p,of,lambda t:where(t+E0+MN,1.),lambda J,t:gallop(J,(t+E0+MN)/CYN,'goat',.90))
def K2(p,of):
    'out of the gallop up to the first number; joins K at frame 16'
    RUN=dict(hb=40,hf=30,fb=-36,ff=-20,hbk=20,hfk=30,fbk=20,ffk=30); k=[(0,960,655,.98,0,-4,0,RUN),(4,930,690,1.0,0,6,0,LAND),(10,600,190,.93,0,-16,-14,LEAP),(16,CX[0],KY+10,KS,0,8,0,LAND)]; play('N','goat',17,p,of,lambda t:curve(k,t),lambda J,t:pose(J,poses(k,t)))
if __name__=='__main__':
    for a in sys.argv[1:]:
        q=a.split(':')
        if q[0]=='look': prepare(); [shot(f'look{i}',E0+i*6,u,10) for i,u in enumerate((.2,.42,.62,.85))]
        else: {'M':M,'G':G,'K2':K2}[q[0]](int(q[1]),2)
        print('OK',a,flush=True)
