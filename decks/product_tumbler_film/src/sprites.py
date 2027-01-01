"""Soft 2D sprites: glows, steam, dust, confetti, shadows, badges, cropped flight frames."""
import os, math, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi
HERE=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(HERE,'..','assets3d'); FILM=os.path.join(HERE,'..','..','2027_red_goat_film','src'); rs=np.random.RandomState(4)
def out(rgb,a,n): a=np.clip(a,0,1); Image.fromarray(np.dstack([np.broadcast_to(np.array(rgb,float),a.shape+(3,)) if np.ndim(rgb)==1 else rgb,a*255]).clip(0,255).astype('uint8')).save(f'{A}/{n}.png')
def rad(n,ax=1,ay=1): g=(np.arange(n)+.5)/n*2-1; X,Y=np.meshgrid(g,g); return np.hypot(X/ax,Y/ay)
def main():
    r=rad(160)
    for i,c in enumerate(((255,196,110),(255,226,170),(255,150,80),(255,240,214),(255,178,92))):
        core=1/(1+np.exp((r-.20-.05*i)*40)); g=np.clip(1-r,0,1)**2.4; k=core[...,None]; out(np.array((255,250,238))*k+np.array(c)*(1-k),core*.95+g*.75,f'spark{i}')
    for i,(s,o) in enumerate(((.5,.95),(.72,.75),(.92,.5))): out((255,255,255),np.clip((s-r)/(.06+.34*i),0,1)*o,f'flake{i}')
    r=rad(700); out((255,214,140),np.clip(1-r,0,1)**1.8*.95,'glow'); out((255,248,232),np.clip(1-r,0,1)**1.1*1.2,'flash')
    h,w=300,1000; y,x=np.mgrid[0:h,0:w]; d=np.hypot((x-w/2)/(w/2),(y-h/2)/(h/2)); out((12,8,16),np.clip(1-d,0,1)**1.5*.72,'shadow')
    for v in range(3):                                                   # steam: folded noise rising and thinning out
        h,w=900,420; n=lambda s:(lambda q:(q-q.mean())/q.std())(ndi.gaussian_filter(rs.randn(h,w),s)); y,x=np.mgrid[0:h,0:w]; u=(x-w/2)/(w/2); t=1-y/h; warp=.30*np.sin(t*7+v*2)*t+n((60,40))*.13*t+.05*n((20,14))*t; q=(u-warp)/(.10+.42*t); body=np.exp(-q*q*1.6)*(.45+.55*np.clip(.5+.6*n((46,10)),0,1)); body*=np.clip(t*7,0,1)*np.clip((1-t)*1.5,0,1)**1.2; out((255,252,248),ndi.gaussian_filter(body,3)*.62,f'steam{v}')
    for i in range(3): h=w=300; a=np.clip(1-rad(300),0,1)**1.4*np.clip(.62+.33*(lambda q:q/q.std())(ndi.gaussian_filter(rs.randn(h,w),20)),0,1); out((255,255,255),a*.8,f'dust{i}')
    for i,c in enumerate(('F4B63A','FFF3DC','1D3768','1C5542','B8281A','8FC7D8')):  # confetti, each caught at another angle
        im=Image.new('RGBA',(240,240)); d=ImageDraw.Draw(im); a=rs.rand()*3; L,Wd=86,[44,14,30,52,20,36][i]; co,si=math.cos(a),math.sin(a); P=[(120+co*p*L-si*q*Wd,120+si*p*L+co*q*Wd) for p,q in ((-1,-1),(1,-1),(1,1),(-1,1))]; col=tuple(int(c[k:k+2],16) for k in (0,2,4)); d.polygon(P,fill=col+(255,)); M=[((P[0][0]+P[1][0])/2,(P[0][1]+P[1][1])/2),((P[3][0]+P[2][0])/2,(P[3][1]+P[2][1])/2)]; d.polygon([P[0],M[0],M[1],P[3]],fill=tuple(int(v*.72) for v in col)+(255,)); im.resize((120,120),Image.LANCZOS).save(f'{A}/conf{i}.png')
    for i in range(6): im=Image.new('RGBA',(320,320)); d=ImageDraw.Draw(im); d.ellipse([20,20,300,300],fill=(200,56,28,255)); d.text((160,156),str(i+1),font=ImageFont.truetype(FILM+'/BlackHanSans-Regular.ttf',170),fill=(255,246,230,255),anchor='mm'); im.resize((160,160),Image.LANCZOS).save(f'{A}/num{i+1}.png')
    im=Image.new('L',(2600,900)); d=ImageDraw.Draw(im)
    for _ in range(90): y=rs.randint(20,880); x=rs.randint(0,1500); d.line([(x,y),(x+rs.randint(400,1100),y)],fill=rs.randint(50,200),width=rs.randint(2,9))
    a=np.array(im)/255.; a=ndi.gaussian_filter(a,(1.2,40)); out((255,255,255),a*1.1,'speed')
    h,w=300,300; d=rad(300); drop=Image.new('L',(300,300)); q=ImageDraw.Draw(drop); q.ellipse([90,120,210,240],fill=255); q.polygon([(150,30),(98,150),(202,150)],fill=255); m=ndi.gaussian_filter(np.array(drop)/255.,3); y,x=np.mgrid[0:300,0:300]; hl=np.exp(-(((x-122)/16)**2+((y-165)/30)**2)); out(np.array((150,205,235))*(1-hl[...,None])+255*hl[...,None],m*.9,'drop')
def planks():
    i=Image.open(f'{A}/plank.png')
    for n,a in (('plank_l',8),('plank_r',-8)): i.rotate(a,Image.BICUBIC,expand=True).save(f'{A}/{n}.png')
def crops():
    import json; M={}
    for f in sorted(glob.glob(f'{A}/fl/*.png')):
        i=Image.open(f); b=i.getchannel('A').point(lambda v:255 if v>3 else 0).getbbox(); b=(b[0]//2*2,b[1]//2*2,b[2],b[3]); n='fl_'+os.path.basename(f); c=i.crop(b)
        k,num=os.path.basename(f)[0],int(os.path.basename(f)[1:3]); last=dict(A=21,B=19,C=21,D=19,E=29,F=19,G=17)[k]
        if 1<=num<last-2: q=.62 if c.width*c.height>260000 else .8; c=c.resize((max(1,int(c.width*q)),max(1,int(c.height*q))),Image.LANCZOS)     # motion-blurred: fewer pixels lose nothing
        c.save(f'{A}/{n}',optimize=True); M[n]=[b[0],b[1],b[2]-b[0]]
    json.dump(M,open(f'{A}/flights.json','w'))
if __name__=='__main__':
    import sys; {'main':main,'planks':planks,'crops':crops}[sys.argv[1]]()
