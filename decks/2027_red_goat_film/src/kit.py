"""A tiny motion kit: one timeline, written out as native PowerPoint animations (save) and played back for checking (Player)."""
import os, math, numpy as np
from functools import lru_cache
from PIL import Image
from lxml import etree
W,H,PX=1920,1080,6350; P='http://schemas.openxmlformats.org/presentationml/2006/main'
class Pic:
    def __init__(s,f,name,x,y,w,h,alt): s.f,s.name,s.x,s.y,s.w,s.h,s.alt=f,name,x,y,w,h,alt
class Film:
    def __init__(s,assets): s.A=assets; s.o=[]; s.fx=[]
    def pic(s,f,name,x,y,w,alt=''):
        f=f if '.' in f else f+'.png'; i=Image.open(os.path.join(s.A,f)); o=Pic(f,name,x,y,w,w*i.height/i.width,alt); s.o.append(o); return o
    def _a(s,o,kind,t,d,**q):
        for x in (o if isinstance(o,(list,tuple)) else [o]): s.fx.append(dict(o=x,kind=kind,t=t,d=d,**q))
    def show(s,o,t,d=.01): s._a(o,'in',t,d)
    def hide(s,o,t,d=.01): s._a(o,'out',t,d)
    def pop(s,o,t,d=.35,over=1.15,start=0): s._a(o,'pop',t,d,over=over,start=start)
    def scale(s,o,t,d,k,acc=0,dec=0): s._a(o,'scale',t,d,k=k,acc=acc,dec=dec)
    def rot(s,o,t,d,deg,rev=False,n=1): s._a(o,'rot',t,d,deg=deg,rev=rev,n=n)
    def path(s,o,t,d,pts,acc=0,dec=0,n=1):
        'pts: start + bezier triples, or 2 points for a straight line; offsets in slide pixels from the resting place'
        p=[np.array(q,float) for q in pts]
        if len(p)==2: p=[p[0],p[0]+(p[1]-p[0])/3,p[0]+(p[1]-p[0])*2/3,p[1]]
        s._a(o,'path',t,d,pts=p,acc=acc,dec=dec,n=n)
    def length(s): return max(e['t']+e['d']*(2 if e.get('rev') else 1)*e.get('n',1) for e in s.fx if e.get('n',1)!='inf')
    # ---- PowerPoint
    def save(s,out,title,notes,bg):
        from pptx import Presentation
        from pptx.util import Emu
        from pptx.dml.color import RGBColor
        pr=Presentation(); pr.slide_width=Emu(W*PX); pr.slide_height=Emu(H*PX); sl=pr.slides.add_slide(pr.slide_layouts[6]); sl.background.fill.solid(); sl.background.fill.fore_color.rgb=RGBColor.from_string(bg); ids={}
        for o in s.o:
            q=sl.shapes.add_picture(os.path.join(s.A,o.f),*[Emu(int(round(v*PX))) for v in (o.x,o.y,o.w,o.h)]); q.name=o.name; q._element.nvPicPr.cNvPr.set('descr',o.alt); ids[o]=q.shape_id
        sl.notes_slide.notes_text_frame.text=notes; cm=sl._element.find(f'{{{P}}}clrMapOvr'); cm.addnext(s.timing(ids)); pr.core_properties.title=title; pr.core_properties.author=''; pr.save(out)
    def timing(s,ids):
        c=[2]
        def nid(): c[0]+=1; return c[0]
        f=lambda v:f'{v:.5f}'.rstrip('0').rstrip('.') if abs(v)>5e-6 else '0'; ms=lambda v:max(1,int(round(v*1000))); X=[]
        for e in sorted(s.fx,key=lambda e:e['t']):
            tg=f'<p:tgtEl><p:spTgt spid="{ids[e["o"]]}"/></p:tgtEl>'; k=e['kind']; d=ms(e['d']); pid,cls,sub={'in':(10,'entr',0),'out':(10,'exit',0),'pop':(23,'entr',16),'scale':(6,'emph',0),'rot':(8,'emph',0),'path':(0,'path',0)}[k]
            at=''.join(f' {a}="{int(e[b]*100000)}"' for a,b in (('accel','acc'),('decel','dec')) if e.get(b)); n=e.get('n',1)
            if n!=1: at=f' repeatCount="{"indefinite" if n=="inf" else int(n*1000)}"'+at
            vis=lambda v,dl:f'<p:set><p:cBhvr><p:cTn id="{nid()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="{dl}"/></p:stCondLst></p:cTn>{tg}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="{v}"/></p:to></p:set>'
            X.append(f'<p:par><p:cTn id="{nid()}" presetID="{pid}" presetClass="{cls}" presetSubtype="{sub}"{at} fill="hold" nodeType="withEffect"><p:stCondLst><p:cond delay="{int(round(e["t"]*1000))}"/></p:stCondLst><p:childTnLst>')
            if k=='in': X.append(vis('visible',0)+(f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{nid()}" dur="{d}"/>{tg}</p:cBhvr></p:animEffect>'))
            elif k=='out': X.append(f'<p:animEffect transition="out" filter="fade"><p:cBhvr><p:cTn id="{nid()}" dur="{d}"/>{tg}</p:cBhvr></p:animEffect>'+vis('hidden',d-1))
            elif k=='pop':
                X.append(vis('visible',0))
                for q in 'wh': X.append(f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{nid()}" dur="{d}" fill="hold"/>{tg}<p:attrNameLst><p:attrName>ppt_{q}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst>'+''.join(f'<p:tav tm="{tm}"><p:val><p:strVal val="{v}"/></p:val></p:tav>' for tm,v in ((0,f'#ppt_{q}*{e["start"]}'),(60000,f'#ppt_{q}*{e["over"]}'),(82000,f'#ppt_{q}*0.96'),(100000,f'#ppt_{q}')))+'</p:tavLst></p:anim>')
            elif k=='path':
                p=[q/[W,H] for q in e['pts']]; g=lambda q:f'{f(q[0])} {f(q[1])}'; pth='M '+g(p[0])+''.join(f' C {g(p[i])} {g(p[i+1])} {g(p[i+2])}' for i in range(1,len(p),3))
                X.append(f'<p:animMotion origin="layout" path="{pth}" pathEditMode="relative" ptsTypes="{"A"*len(p)}"><p:cBhvr><p:cTn id="{nid()}" dur="{d}" fill="hold"/>{tg}<p:attrNameLst><p:attrName>ppt_x</p:attrName><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr></p:animMotion>')
            elif k=='scale': X.append(f'<p:animScale><p:cBhvr><p:cTn id="{nid()}" dur="{d}" fill="hold"/>{tg}</p:cBhvr><p:by x="{int(e["k"]*100000)}" y="{int(e["k"]*100000)}"/></p:animScale>')
            elif k=='rot': X.append(f'<p:animRot by="{int(e["deg"]*60000)}"><p:cBhvr><p:cTn id="{nid()}" dur="{d}"{" autoRev="+chr(34)+"1"+chr(34) if e["rev"] else ""} fill="hold"/>{tg}<p:attrNameLst><p:attrName>r</p:attrName></p:attrNameLst></p:cBhvr></p:animRot>')
            X.append('</p:childTnLst></p:cTn></p:par>')
        return etree.fromstring(f'<p:timing xmlns:p="{P}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst><p:par><p:cTn id="{nid()}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst><p:par><p:cTn id="{nid()}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{"".join(X)}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')
def ease(u,a,d):
    if a+d<=0: return u
    v=1/(1-a/2-d/2); return v*u*u/(2*a) if u<a else v*(u-a/2) if u<=1-d else 1-v*(1-u)**2/(2*d)
def bez(p,w):
    'position at the fraction w of the arc length'
    t=np.linspace(0,1,25)[:,None]; q=np.vstack([(1-t)**3*p[i]+3*(1-t)**2*t*p[i+1]+3*(1-t)*t*t*p[i+2]+t**3*p[i+3] for i in range(0,len(p)-1,3)]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    return q[-1] if L[-1]<1e-6 else np.array([np.interp(w*L[-1],L,q[:,0]),np.interp(w*L[-1],L,q[:,1])])
class Player:
    def __init__(s,film,w=1280): s.f=film; s.k=w/W; s.w,s.h=w,round(H*s.k); s.ev={o:sorted([e for e in film.fx if e['o'] is o],key=lambda e:e['t']) for o in film.o}; s.cache={}
    def img(s,o):
        if o not in s.cache: s.cache[o]=Image.open(os.path.join(s.f.A,o.f)).convert('RGBA').resize((max(1,round(o.w*s.k)),max(1,round(o.h*s.k))),Image.LANCZOS)
        return s.cache[o]
    def frame(s,t):
        F=Image.new('RGBA',(s.w,s.h),(227,230,218,255))
        for o in s.f.o:
            E=s.ev[o]; v=next((e['kind']=='out' for e in E if e['kind'] in('in','out','pop')),True); al=1.; z=1.; r=0.; x=y=0.
            for e in E:
                if t<e['t']: break
                n=e.get('n',1); per=e['d']*(2 if e.get('rev') else 1); u=(t-e['t'])/per
                if n=='inf' or u<n: u%=1
                else: u=1
                if e.get('rev'): u=1-abs(2*u-1)
                k=e['kind']
                if k=='in': v=True; al=u
                elif k=='out':
                    al=1-u
                    if u>=1: v=False
                elif k=='pop': v=True; al=1; zp=np.interp(u,[0,.6,.82,1],[e['start'],e['over'],.96,1]); z=zp
                elif k=='scale': z*=1+(e['k']-1)*ease(u,e['acc'],e['dec'])
                elif k=='rot': r+=e['deg']*u
                else: x,y=bez(e['pts'],ease(u,e['acc'],e['dec']))
            if not v or al<=0 or z<.01: continue
            cx,cy=(o.x+o.w/2+x)*s.k,(o.y+o.h/2+y)*s.k; R=math.hypot(o.w,o.h)*s.k*z/2
            if cx+R<0 or cy+R<0 or cx-R>s.w or cy-R>s.h: continue
            i=s.img(o)
            if abs(z-1)>.004: i=i.resize((max(1,round(i.width*z)),max(1,round(i.height*z))),Image.BILINEAR)
            if abs(r)>.05: i=i.rotate(-r,Image.BICUBIC,expand=True)
            if al<1: i=i.copy(); i.putalpha(i.getchannel('A').point(lambda q:int(q*al)))
            X,Y=round(cx-i.width/2),round(cy-i.height/2)
            if X<s.w and Y<s.h and X+i.width>0 and Y+i.height>0: F.alpha_composite(i,(max(X,0),max(Y,0)),(max(-X,0),max(-Y,0)))
        return F.convert('RGB')
