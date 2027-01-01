"""What the animal does at every moment of the film (seconds), shared by the slide and the video."""
import math, numpy as np
from scipy.interpolate import PchipInterpolator as PI
T0,TM,TG,TJ,TL,TS=.35,3.55,5.75,6.75,7.72,8.35            # in from the left | starts to change | is the goat | takes off | lands | stands
ss=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u))); FL=928; S=.60; TOPY=492; SF=.365
LEAP=dict(hb=(52,10),hf=(40,20),fb=(-58,20),ff=(-42,42)); TUCK=dict(hb=(-30,46),hf=(-20,54),fb=(-44,86),ff=(-28,96)); LAND=dict(hb=(-26,36),hf=(-36,32),fb=(-18,10),ff=(-4,6)); STAND=dict(hb=(7,0),hf=(-7,0),fb=(5,0),ff=(-9,4))
def mixp(t):
    K=[(TJ-.08,LEAP),(TJ+.34,LEAP),(TJ+.72,TUCK),(TL,LAND),(TL+.16,LAND),(TS,STAND),(99,STAND)]
    for (a,p),(b,q) in zip(K,K[1:]):
        if t<=b: u=ss((t-a)/(b-a)); return {n:(p[n][0]*(1-u)+q[n][0]*u,p[n][1]*(1-u)+q[n][1]*u) for n in p}
X=PI([T0,1.3,1.9,TM,TG,TJ,TJ+.45,TL,TL+.2,99],[-500,640,900,960,980,930,930,960,960,960]); SC=PI([T0,1.9,TM,4.6,TG,TJ,TJ+.45,TL,99],[.40,.60,.60,.625,.59,.57,.48,SF,SF]); YW=PI([T0,1.9,2.8,TM,4.6,TG,TJ,TL,TS,99],[-.75,-.30,.20,.10,-.06,-.36,-.20,-.10,-.14,-.14])
def at(t):
    u=min(1,max(0,(t-TM)/(TG-TM))); sc=float(SC(t)); feet=735*(1-ss(u))+628*ss(u); fl=FL; ph=(t-T0)*2.05; gr=ss((t-TJ+.10)/.16); hop=-30*abs(math.sin(math.pi*ph))*sc/.6*(1-gr); y=fl-feet*sc+hop+18; roll=math.radians(-3+3.5*math.sin(2*math.pi*ph+.4))*(1-gr)
    if t>TJ:
        v=(t-TJ)/(TL-TJ); yl=TOPY-628*SF+10
        if v<1: y0=FL-628*sc+18; y=y0*(1-v)+yl*v-330*4*v*(1-v)*.30; roll+=math.radians(-20*math.cos(math.pi*min(1,v*1.05)))*ss(v*6)*ss((1-v)*5)
        else: d=t-TL; y=yl+26*math.exp(-d*7)*math.sin(min(d*16,math.pi*3)); roll=0
    return dict(ph=ph,u=u,cx=float(X(t)),cy=y,scale=sc,yaw=float(YW(t)),pitch=.05,amp=1.,still=gr,clock=t*1.0 if t<TS else TS+(t-TS)*.45,pose=mixp(t),roll=roll,asm=min(1,max(0,(t-T0)/1.55)),mirror=FL if t<TJ+.55 else None,part=1.,refl=1-ss((t-TJ)/.5))
