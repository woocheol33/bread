"""The animal as a set of flat facets.  A low-poly CC0 horse (Quaternius) gives the gallop; the same facets, on the same skeleton with other
proportions, are the goat.  Every facet is described the way a slide can play it: place, width, height, angle."""
import os, math, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); D=dict(np.load(HERE+'/horse_cc0.npz')); NM=[str(x) for x in D['names']]; W=D['W']/np.maximum(D['W'].sum(1,keepdims=True),1e-9); RST=D['rest']; HD=D['heads']; PAR=D['par']; POLY=[[v for v in p if v>=0] for p in D['polys']]
ss=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1)); ix=NM.index
def goat():
    S=np.ones((len(NM),3)); H=HD*np.array([1.06,.93,.84])
    for n in NM:
        i=ix(n)
        if n in('Body','Torso','Hips','Shoulders','Back'): S[i]=(1.16,.95,1.10)
        elif 'Leg' in n or 'Foot' in n: S[i]=(.92,.92,.84)
        elif n=='Neck': S[i]=(1.1,.78,.80); H[i]=(-.03,-2.30,4.28)
        elif n=='Head': S[i]=(1.14,.74,.96); H[i]=(-.03,-3.02,4.92)
        elif 'Tail' in n: S[i]=(.9,.42,.34); H[i]=np.array([-.02,2.52,4.12])+(HD[i]-HD[ix('Tail1')])*np.array([1,.42,-.25])
    return S,H
GS,GH=goat()
def extra(P,bones):
    'more points that ride on the skeleton; returns their numbers'
    global RST,W
    n=len(RST); w=np.zeros((len(P),len(NM)))
    for i,b in enumerate(bones):
        for k,q in b.items(): w[i,ix(k)]=q
    RST=np.vstack([RST,P]); W=np.vstack([W,w]); return list(range(n,n+len(P)))
def goat_to_horse(P,bone): i=ix(bone); return (np.array(P,float)-GH[i])/GS[i]+HD[i]
def pose(kind,ph,u):
    'vertices of the animal: kind Run / Jump, phase 0..1, and how far each vertex has become goat, head first'
    A=D[kind+'_B'] if kind!='Stand' else np.tile(np.eye(4),(2,len(NM),1,1)); n=len(A)-1; f=(ph%1 if kind=='Run' else min(max(ph,0),1))*n; i=min(int(f),n-1); B=A[i]*(1-(f-i))+A[i+1]*(f-i)
    def build(S,H,sc):
        R=B[:,:3,:3]; P=np.zeros_like(H); hp=np.einsum('bij,bj->bi',R,HD)+B[:,:3,3]
        for b in range(len(H)):
            p=PAR[b]
            if p<=0: P[b]=H[b]+(hp[b]-HD[b])*sc if b else hp[b]
            else: P[b]=P[p]+R[p]@(H[b]-H[p])
        L=np.einsum('bij,vbj->vbi',R,(RST[:,None]-HD[None])*S[None])+P[None]; return (L*W[...,None]).sum(1)
    a=build(np.ones_like(GS),HD,1.); 
    if np.max(u)<=0: return a
    g=build(GS,GH,.86); w=ss(np.asarray(u)*1.8-.8*np.clip((RST[:,1]+5)/8.5,0,1))[:,None] if np.ndim(u)==0 else u; return a*(1-w)+g*w
def view(P,yaw=.20,pitch=.06):
    'x right (the way it runs), y down, z towards the viewer'
    x,y,z=-P[...,1],-P[...,2],-P[...,0]; c,s=math.cos(yaw),math.sin(yaw); x,z=x*c+z*s*-1,x*s+z*c; cp,sp=math.cos(pitch),math.sin(pitch); return np.stack([x,y*cp-z*sp,y*sp+z*cp],-1)
def normal(q): return np.sum(np.cross(q-q[0],np.roll(q,-1,0)-q[0]),0)
