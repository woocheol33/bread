"""A slide made of nothing but shapes and text: writer, and a simulator that shows the same timeline."""
import math, numpy as np
from pptx import Presentation
from pptx.util import Emu, Pt
from lxml import etree
from PIL import Image, ImageDraw, ImageFont, ImageChops
W,HH=1920,1080; E=6350; NS='xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
hx=lambda c:'%02X%02X%02X'%tuple(c[:3])
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('"','&quot;')
class Ob: pass
class Deck:
    def __init__(s): s.o=[]; s.fx=[]; s.bg=None
    def shape(s,name,rest,pts=None,prst=None,fill=None,grad=None,ang=90,line=None,lw=0,text=None,size=0,shadow=None,alpha=100,radial=False,curve=False):
        'rest = cx, cy, w, h, angle(rad); pts in 0..1 of the box, or several rings; grad = [(pos,colour,alpha)]'
        o=Ob(); o.__dict__.update(name=name,rest=np.array(rest,float),pts=pts,prst=prst,fill=fill,grad=grad,ang=ang,line=line,lw=lw,text=text,size=size,shadow=shadow,alpha=alpha,radial=radial,curve=curve,id=len(s.o)+2); s.o.append(o); return o
    def keys(s,o,t,d,U,K,n=1,enter=False): s.fx.append(dict(k='keys',o=o,t=t,d=d,U=np.asarray(U,float),K=np.asarray(K,float),n=n,enter=enter))
    def fade(s,o,t,d): s.fx.append(dict(k='in',o=o,t=t,d=d))
    def out(s,o,t,d): s.fx.append(dict(k='out',o=o,t=t,d=d))
    def path(s,o,t,d,pts,acc=0,dec=0,n=1): s.fx.append(dict(k='path',o=o,t=t,d=d,pts=np.array(pts,float),acc=acc,dec=dec,n=n))
    def cut(s,o,t): s.fx.append(dict(k='cut',o=o,t=t,d=.001))
    def pop(s,o,t,d,over=1.18): U=[0,.55,.8,1]; x,y,w,h,a=o.rest; s.keys(o,t,d,U,[[x,y,w*z,h*z,a] for z in(0,over,.95,1)],enter=True)
    # ------------------------------------------------------------------ PowerPoint
    def fillx(s,o):
        if o.grad:
            g=''.join(f'<a:gs pos="{int(p*1000)}"><a:srgbClr val="{hx(c)}">'+(f'<a:alpha val="{int(a*1000)}"/>' if a<100 else '')+'</a:srgbClr></a:gs>' for p,c,a in o.grad); return f'<a:gradFill rotWithShape="1"><a:gsLst>{g}</a:gsLst>'+('<a:path path="circle"><a:fillToRect l="50000" t="50000" r="50000" b="50000"/></a:path>' if o.radial==1 else '<a:path path="circle"><a:fillToRect l="35000" t="28000" r="65000" b="72000"/></a:path>' if o.radial else f'<a:lin ang="{int(o.ang*60000)}" scaled="0"/>')+'</a:gradFill>'
        if o.fill is None: return '<a:noFill/>'
        return f'<a:solidFill><a:srgbClr val="{hx(o.fill)}">'+(f'<a:alpha val="{int(o.alpha*1000)}"/>' if o.alpha<100 else '')+'</a:srgbClr></a:solidFill>'
    def save(s,out,title,notes):
        p=Presentation(); p.slide_width,p.slide_height=W*E,HH*E; sl=p.slides.add_slide(p.slide_layouts[6]); p.core_properties.title=title; p.core_properties.author=''; tree=sl.shapes._spTree
        for o in s.o:
            cx,cy,w,h,a=o.rest; w=max(w,.5); h=max(h,.5); ext=f'<a:xfrm rot="{int(round(math.degrees(a)%360*60000))%21600000}"><a:off x="{int((cx-w/2)*E)}" y="{int((cy-h/2)*E)}"/><a:ext cx="{max(1,int(w*E))}" cy="{max(1,int(h*E))}"/></a:xfrm>'
            if o.pts is not None:
                N=10000; rings=o.pts if isinstance(o.pts[0][0],(list,tuple,np.ndarray)) else [o.pts]; pa=''
                for q in rings:
                    f=lambda v:f'<a:pt x="{int(round(v[0]*N))}" y="{int(round(v[1]*N))}"/>'
                    if o.curve:                                  # smooth closed curve through the points
                        m=len(q); q=np.array(q); pa+=f'<a:moveTo>{f(q[0])}</a:moveTo>'
                        for i in range(m): a0,a1,a2,a3=q[(i-1)%m],q[i],q[(i+1)%m],q[(i+2)%m]; pa+=f'<a:cubicBezTo>{f(a1+(a2-a0)/6)}{f(a2-(a3-a1)/6)}{f(a2)}</a:cubicBezTo>'
                    else: pa+=f'<a:moveTo>{f(q[0])}</a:moveTo>'+''.join(f'<a:lnTo>{f(v)}</a:lnTo>' for v in q[1:])
                    pa+='<a:close/>'
                geo=f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{N}" h="{N}">{pa}</a:path></a:pathLst></a:custGeom>'
            else: geo=f'<a:prstGeom prst="{o.prst or "rect"}">{"<a:avLst><a:gd name=%sadj%s fmla=%sval 1400%s/></a:avLst>"%((chr(34),)*4) if o.prst=="donut" else "<a:avLst/>"}</a:prstGeom>'
            ln=f'<a:ln w="{int(o.lw*E)}"><a:solidFill><a:srgbClr val="{hx(o.line)}"/></a:solidFill><a:round/></a:ln>' if o.line is not None else '<a:ln><a:noFill/></a:ln>'; ef=''
            if o.shadow: bl,dy,c,al=o.shadow; ef=f'<a:effectLst><a:outerShdw blurRad="{int(bl*E)}" dist="{int(dy*E)}" dir="5400000" algn="ctr" rotWithShape="0"><a:srgbClr val="{hx(c)}"><a:alpha val="{int(al*1000)}"/></a:srgbClr></a:outerShdw></a:effectLst>'
            if o.text: tx=f'<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"><a:noAutofit/></a:bodyPr><a:lstStyle/><a:p><a:pPr algn="ctr"/><a:r><a:rPr lang="ko-KR" altLang="en-US" sz="{int(o.size*75*96/144/1)}" b="1" dirty="0">{s.fillx(o)}{ef}<a:latin typeface="맑은 고딕"/><a:ea typeface="맑은 고딕"/></a:rPr><a:t>{esc(o.text)}</a:t></a:r></a:p></p:txBody>'; fi='<a:noFill/>'; ef=''
            else: tx='<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="ko-KR"/></a:p></p:txBody>'; fi=s.fillx(o)
            tree.append(etree.fromstring(f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{o.id}" name="{esc(o.name)}"/><p:cNvSpPr{" txBox="+chr(34)+"1"+chr(34) if o.text else ""}/><p:nvPr/></p:nvSpPr><p:spPr>{ext}{geo}{fi}{ln}{ef}</p:spPr>{tx}</p:sp>'))
        bg=''.join(f'<a:gs pos="{int(a*1000)}"><a:srgbClr val="{hx(c)}"/></a:gs>' for a,c in s.bg); sl._element.cSld.insert(0,etree.fromstring(f'<p:bg {NS}><p:bgPr><a:gradFill rotWithShape="1"><a:gsLst>{bg}</a:gsLst><a:lin ang="5400000" scaled="0"/></a:gradFill><a:effectLst/></p:bgPr></p:bg>'))
        c=[2]
        def nid(): c[0]+=1; return c[0]
        ms=lambda t:int(round(t*1000)); X=[]
        for e in sorted(s.fx,key=lambda e:e['t']):
            o=e['o']; tg=f'<p:tgtEl><p:spTgt spid="{o.id}"/></p:tgtEl>'; k=e['k']; d=max(1,ms(e['t']+e['d'])-ms(e['t'])); cls={'keys':'entr' if e.get('enter') else 'emph','in':'entr','out':'exit','cut':'exit','path':'path'}[k]; pid=10 if k in('in','out') else 1 if k=='cut' else 0; at=''
            vis=lambda v,dl:f'<p:set><p:cBhvr><p:cTn id="{nid()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="{dl}"/></p:stCondLst></p:cTn>{tg}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="{v}"/></p:to></p:set>'
            n=e.get('n',1)
            if n!=1: at+=f' repeatCount="{"indefinite" if n=="inf" else int(n*1000)}"'
            if e.get('acc'): at+=f' accel="{int(e["acc"]*1e5)}"'
            if e.get('dec'): at+=f' decel="{int(e["dec"]*1e5)}"'
            X.append(f'<p:par><p:cTn id="{nid()}" presetID="{pid}" presetClass="{cls}" presetSubtype="0"{at} fill="hold" nodeType="withEffect"><p:stCondLst><p:cond delay="{ms(e["t"])}"/></p:stCondLst><p:childTnLst>')
            if k=='in': X.append(vis('visible',0)+f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{nid()}" dur="{d}"/>{tg}</p:cBhvr></p:animEffect>')
            elif k=='out': X.append(f'<p:animEffect transition="out" filter="fade"><p:cBhvr><p:cTn id="{nid()}" dur="{d}"/>{tg}</p:cBhvr></p:animEffect>'+vis('hidden',d-1))
            elif k=='cut': X.append(vis('hidden',0))
            elif k=='path':
                q=e['pts']/[W,HH]; g=lambda v:f'{v[0]:.5f} {v[1]:.5f}'; X.append(f'<p:animMotion origin="layout" path="M {g(q[0])}'+(f' L {g(q[1])}' if len(q)==2 else ''.join(f' C {g(q[i])} {g(q[i+1])} {g(q[i+2])}' for i in range(1,len(q),3)))+f'" pathEditMode="relative"><p:cBhvr><p:cTn id="{nid()}" dur="{d}" fill="hold"/>{tg}<p:attrNameLst><p:attrName>ppt_x</p:attrName><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr></p:animMotion>')
            else:
                if e['enter']: X.append(vis('visible',0))
                K=e['K']; U=e['U']; R=o.rest; ch=[('ppt_x',(K[:,0]-R[0])/W,.35/W,0),('ppt_y',(K[:,1]-R[1])/HH,.35/HH,0),('ppt_w',K[:,2]/max(R[2],.5),.5/max(R[2],8),1),('ppt_h',K[:,3]/max(R[3],.5),.5/max(R[3],8),1),('style.rotation',np.degrees(K[:,4]-0*R[4]),.35,2)]
                for nm,v,tol,m in ch:
                    if m==0 and np.abs(v).max()<tol and e is s.only.get(o.id): continue
                    if m==1 and np.abs(v-1).max()<.004 and e is s.only.get(o.id): continue
                    if m==2 and np.abs(v-np.degrees(R[4])).max()<.1 and e is s.only.get(o.id): continue
                    I=rdp(U,v,tol); f=(lambda q:f'<p:strVal val="#{nm}{q:+.5f}"/>') if m==0 else (lambda q:f'<p:strVal val="#{nm}*{max(q,.0001):.4f}"/>') if m==1 else (lambda q:f'<p:fltVal val="{q:.2f}"/>')
                    X.append(f'<p:anim calcmode="lin" valueType="num"><p:cBhvr additive="base"><p:cTn id="{nid()}" dur="{d}" fill="hold"/>{tg}<p:attrNameLst><p:attrName>{nm}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst>'+''.join(f'<p:tav tm="{int(round(U[i]*1e5))}"><p:val>{f(v[i])}</p:val></p:tav>' for i in I)+'</p:tavLst></p:anim>'); s.nk+=len(I)
            X.append('</p:childTnLst></p:cTn></p:par>')
        t=f'<p:timing {NS}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst><p:par><p:cTn id="{nid()}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst><p:par><p:cTn id="{nid()}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{"".join(X)}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'
        sl._element.append(etree.fromstring(t,etree.XMLParser(huge_tree=True))); sl.notes_slide.notes_text_frame.text=notes; p.save(out); return len(s.o),len(s.fx)
    nk=0
    @property
    def only(s):
        if not hasattr(s,'_only'):
            c={}
            for e in s.fx:
                if e['k']=='keys': c.setdefault(e['o'].id,[]).append(e)
            s._only={i:l[0] for i,l in c.items() if len(l)==1}
        return s._only
    # ------------------------------------------------------------------ simulator
    def frame(s,t,sc=1.):
        ev={}; [ev.setdefault(e['o'].id,[]).append(e) for e in sorted(s.fx,key=lambda e:e['t'])]; w,h=int(W*sc),int(HH*sc); F=grad_img(w,h,[(a,c,100) for a,c in s.bg],90).convert('RGBA')
        for o in s.o:
            es=ev.get(o.id,[]); v=not(es and (es[0]['k']=='in' or es[0].get('enter'))); al=1.; x=o.rest.copy(); dx=np.zeros(2)
            for e in es:
                if t<e['t']: break
                n=e.get('n',1); u=(t-e['t'])/e['d']; u=u%1 if n=='inf' or u<n else 1.
                if e['k']=='in': v=True; al=u
                elif e['k']=='cut': v=False
                elif e['k']=='out': al=1-u; v=u<1
                elif e['k']=='path':
                    a,d=e['acc'],e['dec']; q=e['pts']; m=1/(1-a/2-d/2); z=u*u*m/(2*a) if a and u<a else 1-(1-u)**2*m/(2*d) if d and u>1-d else m*(u-a/2)
                    if len(q)==2: dx=q[0]*(1-z)+q[1]*z
                    else: k=(len(q)-1)//3; i=min(int(z*k),k-1); f=z*k-i; b=q[3*i:3*i+4]; dx=b[0]*(1-f)**3+3*b[1]*f*(1-f)**2+3*b[2]*f*f*(1-f)+b[3]*f**3
                else: v=True; x=np.array([np.interp(u,e['U'],e['K'][:,j]) for j in range(5)])
            if not v or al<=.01: continue
            cx,cy,bw,bh,a=x*[sc,sc,sc,sc,1]; cx+=dx[0]*sc; cy+=dx[1]*sc; r=math.hypot(bw,bh)/2+4
            if bw<.3 or bh<.3 or cx+r<0 or cy+r<0 or cx-r>w or cy-r>h: continue
            c,sn=math.cos(a),math.sin(a)
            if o.text:
                fo=font(int(o.size*sc*bw/max(1e-3,o.rest[2]*sc))) ; L=Image.new('L',(w,h)); ImageDraw.Draw(L).text((cx,cy),o.text,font=fo,fill=255,anchor='mm'); rings=None
            else:
                if o.pts is not None: rings=o.pts if isinstance(o.pts[0][0],(list,tuple,np.ndarray)) else [o.pts]
                elif o.prst=='ellipse': rings=[[(.5+.5*math.cos(q),.5+.5*math.sin(q)) for q in np.linspace(0,6.283,40)[:-1]]]
                elif o.prst=='donut': rings=[[(.5+q_*math.cos(q),.5+q_*math.sin(q)) for q in np.linspace(0,6.283,60)[:-1]] for q_ in (.5,.486)]
                else: rings=[[(0,0),(1,0),(1,1),(0,1)]]
                P=[[(cx+((p[0]-.5)*bw)*c-((p[1]-.5)*bh)*sn,cy+((p[0]-.5)*bw)*sn+((p[1]-.5)*bh)*c) for p in q] for q in rings]
                if not o.grad and al>.99 and o.alpha>99 and len(P)==1:
                    d=ImageDraw.Draw(F); d.polygon(P[0],fill=tuple(o.fill)+(255,)); 
                    if o.line is not None: d.line(P[0]+[P[0][0]],fill=tuple(o.line)+(255,),width=max(1,int(round(o.lw*sc))),joint='curve')
                    continue
                L=Image.new('L',(w,h)); d=ImageDraw.Draw(L)
                d.polygon(P[0],fill=255)
                for q in P[1:]: z=Image.new('L',(w,h)); ImageDraw.Draw(z).polygon(q,fill=255); L=ImageChops.difference(L,z)
            if o.grad:
                b=L.getbbox()
                if not b: continue
                g=grad_img(b[2]-b[0],b[3]-b[1],o.grad,o.ang,o.radial); A=np.array(g); A[...,3]=(A[...,3]*(np.array(L.crop(b))/255.)*al).astype('uint8'); F.alpha_composite(Image.fromarray(A),b[:2])
            else: lay=Image.new('RGBA',(w,h),tuple(o.fill)+(0,)); lay.putalpha(L.point(lambda q:int(q*al*o.alpha/100))); F.alpha_composite(lay)
        return F.convert('RGB')
_f={}
def font(z):
    import os
    z=max(4,z)
    if z not in _f: _f[z]=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),'NotoSansKR-Bold.ttf'),z)
    return _f[z]
def grad_img(w,h,g,ang,radial=False):
    y,x=np.mgrid[0:h,0:w]; u=(x+.5)/w; v=(y+.5)/h
    if radial: cx,cy=(.5,.5) if radial==1 else (.35,.28); q=np.hypot(u-cx,v-cy)/(.707 if radial==1 else .97)
    else: a=math.radians(ang); q=(u-.5)*math.cos(a)+(v-.5)*math.sin(a); q=q/(abs(math.cos(a))+abs(math.sin(a)))+.5
    q=np.clip(q,0,1)*100; ps=[a for a,_,_ in g]; return Image.fromarray(np.stack([np.interp(q,ps,[c[i] for _,c,_ in g]) for i in range(3)]+[np.interp(q,ps,[a*2.55 for _,_,a in g])],-1).astype('uint8'))
def rdp(U,v,tol):
    keep={0,len(U)-1}; st=[(0,len(U)-1)]
    while st:
        a,b=st.pop()
        if b-a<2: continue
        e=np.abs(v[a+1:b]-(v[a]+(v[b]-v[a])*(U[a+1:b]-U[a])/max(1e-9,U[b]-U[a]))); i=int(e.argmax())
        if e[i]>tol: i+=a+1; keep.add(i); st+=[(a,i),(i,b)]
    return sorted(keep)
