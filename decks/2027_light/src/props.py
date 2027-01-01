"""Everything on the stage except the animal: skies, streaks of light, filaments, woven numbers, the greeting."""
import os, math, numpy as np, beast as B
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi
HERE=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(HERE,'..','assets'); rs=np.random.RandomState(8)
def rgba(f,n,crop=True):
    'light on black -> picture with transparency'
    a=f.max(-1); c=f/np.maximum(a,1e-4)[...,None]; im=Image.fromarray((np.dstack([c,a])*255).clip(0,255).astype('uint8')); b=im.getchannel('A').point(lambda v:255 if v>2 else 0).getbbox() if crop else None; im=im.crop(b) if b else im; im.save(f'{A}/{n}.png'); return b
def sky(n,top,mid,hor,y0,glow,gc):
    Y,X=np.mgrid[0:1080,0:1920].astype(float); y=Y/y0; k=np.clip(y,0,1)[...,None]; c=np.array(top)*(1-k)+np.array(mid)*k; d=np.exp(-np.abs(Y-y0)/np.where(Y<y0,190,70))*np.exp(-((X-960)/820)**2); c=c+np.array(hor)*(d*glow)[...,None]; l=np.exp(-np.abs(Y-y0)/5.)*np.exp(-((X-960)/620)**2); c=c+np.array(gc)*(l*glow)[...,None]; fl=(Y>y0)[...,None]; c=np.where(fl,c*(.55+.45*np.exp(-(Y-y0)/60.))[...,None],c)
    c=1-np.exp(-c); Image.fromarray(((c**(1/2.2))*255+rs.randn(1080,1920,1)*1.3).clip(0,255).astype('uint8')).save(f'{A}/{n}.jpg',quality=95)
def glyph(ch,font,size,pad=150): f=ImageFont.truetype(os.path.join(HERE,font),size); b=f.getbbox(ch); i=Image.new('L',(b[2]-b[0]+2*pad,b[3]-b[1]+2*pad)); ImageDraw.Draw(i).text((pad-b[0],pad-b[1]),ch,font=f,fill=255); return np.array(i)>128
def woven(ch,n,size,levels,top,bot,gain,curl=0.,fill=.25):
    'a number woven from the same threads: lines that follow its outline, one inside the other'
    m=glyph(ch,'Montserrat-ExtraBold.ttf',size); h,w=m.shape; d=ndi.gaussian_filter(ndi.distance_transform_edt(m)-ndi.distance_transform_edt(~m),2.0); gy,gx=np.gradient(d); ys,xs=np.nonzero(d>-4); N=int(len(ys)*2.6); i=rs.randint(0,len(ys),N); x,y=xs[i]+rs.rand(N),ys[i]+rs.rand(N); D=d[ys[i],xs[i]]; mx=d.max(); tg=np.round(np.clip(D/mx,0,1)*(levels-1))/(levels-1)*mx; tg=np.where(rs.rand(N)<fill,D,tg); g=np.hypot(gx[ys[i],xs[i]],gy[ys[i],xs[i]])+1e-3; st=(tg-D)
    x=x+gx[ys[i],xs[i]]/g*st+rs.randn(N)*.7; y=y+gy[ys[i],xs[i]]/g*st+rs.randn(N)*.7; e=np.exp(-np.clip(tg,0,None)/5.); t=np.clip((y-150)/(h-300),0,1)[:,None]; c=np.array(top)*(1-t)+np.array(bot)*t; c=c*(.20+.55*(tg/mx)+1.7*e)[:,None]*(.5+rs.rand(N))[:,None]; b=np.zeros((h,w,3)); B.splat(b,x,y,c*gain); return rgba(B.finish(b,.9),n)
def letter(i,ch):
    m=glyph(ch,'NotoSansKR-Bold.ttf',190,70).astype(float); m=ndi.gaussian_filter(m,.8); h,w=m.shape; t=np.linspace(0,1,h)[:,None,None]; c=np.array([1,.985,.95])*(1-t)+np.array([1,.86,.68])*t; g=ndi.gaussian_filter(m,16)*.34+ndi.gaussian_filter(m,5)*.20; a=m+(1-m)*g; c=(c*m[...,None]+np.array([1,.34,.14])*((1-m)*g)[...,None])/np.maximum(a,1e-4)[...,None]; Image.fromarray((np.dstack([np.broadcast_to(c,(h,w,3)),a])*255).clip(0,255).astype('uint8')).save(f'{A}/g{i}.png')
def small():
    for i,(c,core) in enumerate((((1,.10,.05),.5),((1,.42,.14),.9),((1,.78,.42),1.1),((.85,.02,.10),.35))):
        h,w=40,1200; Y,X=np.mgrid[0:h,0:w].astype(float); u=X/w; L=np.sin(np.pi*np.clip(u,0,1))**1.2*(1-u)**.8*2; y=(Y-h/2+.5); f=np.exp(-(y/1.5)**2)*1.5+np.exp(-np.abs(y)/5.5)*.28; b=(f*L)[...,None]*np.array(c)+(np.exp(-(y/1.1)**2)*L*core)[...,None]*np.array([1,.8,.6]); rgba(1-np.exp(-b*1.5),f'streak{i}',False)
    Y,X=np.mgrid[0:120,0:120]; r=np.hypot(X-59.5,Y-59.5)/60
    for i,c in enumerate(((1,.16,.06),(1,.50,.16),(1,.84,.55))): b=(np.exp(-(r/.07)**2)*2.2)[...,None]*np.array([1,.86,.7])+(np.clip(1-r,0,1)**3.2*.8)[...,None]*np.array(c); rgba(1-np.exp(-b*1.4),f'dot{i}',False)
    for v in range(6):                                                   # loose filaments of silk
        h,w=260,620; n=5200; b=np.zeros((h,w,3)); gold=v%3==2
        for k in range(3): s=rs.rand(n); x=30+560*s; y=130+70*np.sin(s*(3+v*.5)+v*1.3+k*.16)*np.sin(np.pi*s)**.5+k*5*np.sin(s*9+k); a=(np.sin(np.pi*s)**1.3); c=(B.GOLD if gold else B.RED*.8+B.HOT*.45)[None]*(a*(.16+.1*k))[:,None]; B.splat(b,x+rs.randn(n)*.6,y+rs.randn(n)*.6,c)
        rgba(B.finish(b,1.),f'silk{v}',False)
    r=np.hypot(*(np.mgrid[0:900,0:900]-449.5))/450; rgba(1-np.exp(-(np.clip(1-r,0,1)**2.6)[...,None]*np.array([1.,.42,.18])*1.5),'flash',False); Y,X=np.mgrid[0:200,0:1400]; b=np.exp(-((X-700)/300.)**2)*np.exp(-np.abs(Y-100)/5.)*1.3+np.exp(-((X-700)/380.)**2-((Y-100)/40.)**2)*.35; rgba(1-np.exp(-b[...,None]*np.array([1.,.52,.24])*1.5),'ring',False)
if __name__=='__main__':
    os.makedirs(A,exist_ok=True); import sys
    sky('sky0',(.0006,.0003,.0012),(.004,.0008,.003),(.030,.004,.007),928,1.,(.12,.02,.02)); sky('sky1',(.0025,.0004,.003),(.022,.002,.006),(.22,.018,.014),928,1.,(.9,.20,.08)); sky('sky2',(.009,.0006,.005),(.065,.004,.008),(.46,.055,.020),928,1.,(1.6,.62,.26))
    small(); import json; M={}
    for c in '026': M['y6'+c]=woven(c,'y6_'+c,640,5,(.55,.02,.04),(.34,.0,.02),.17,fill=.10)
    for c in '027': M['y7'+c]=woven(c,'y7_'+c,560,11,(1.,.74,.34),(1.,.13,.05),.34)
    for i,c in enumerate('새해복많이받으세요'): letter(i,c)
