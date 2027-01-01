"""Build 2027_red_goat.pptx: every object carries its own native PowerPoint animation.
The timeline (Slide.fx) is also what preview.py plays back."""
import os, math, copy, numpy as np
from PIL import Image
from lxml import etree
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
H=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(H,'..','assets'); OUT=os.path.join(H,'..','2027_red_goat.pptx')
W_,H_=1920,1080; PX=6350; FONT='맑은 고딕'
P='http://schemas.openxmlformats.org/presentationml/2006/main'
rs=np.random.RandomState(27)
GOLD='FFD98A'; WHITE='FFFFFF'

class Obj:
    def __init__(s,kind,name,x,y,w,h,**k): s.kind,s.name,s.x,s.y,s.w,s.h=kind,name,x,y,w,h; s.k=k
class Slide:
    def __init__(s,notes,trans): s.o=[]; s.fx=[[]]; s.notes=notes; s.trans=trans
    def pic(s,f,name,x,y,w,h=None):
        if h is None: i=Image.open(os.path.join(A,f)); h=w*i.height/i.width
        o=Obj('pic',name,x,y,w,h,file=f); s.o.append(o); return o
    def text(s,name,t,x,y,w,h,size,color=WHITE,bold=True,align='l',title=False):
        o=Obj('text',name,x,y,w,h,text=t,size=size,color=color,bold=bold,align=align,title=title); s.o.append(o); return o
    def click(s): s.fx.append([])
    def add(s,o,kind,t,d,**k): s.fx[-1].append(dict(o=o,kind=kind,t=t,d=d,**k))
    def fade(s,o,t,d=.6): s.add(o,'fade_in',t,d)
    def out(s,o,t,d=.5): s.add(o,'fade_out',t,d)
    def path(s,o,t,d,pts,acc=.3,dec=.5,repeat=False): s.add(o,'path',t,d,pts=[(a/W_,b/H_) for a,b in pts],acc=acc,dec=dec,repeat=repeat)
    def scale(s,o,t,d,sx,sy,acc=0,dec=0): s.add(o,'scale',t,d,sx=sx,sy=sy,acc=acc,dec=dec)
    def rot(s,o,t,d,deg): s.add(o,'rot',t,d,deg=deg)
    def stamp(s,o,t,d=.5,k=3): s.add(o,'stamp',t,d,k=k)

def sample(f,x,y,w,h,n,edge=.6):
    """n well spread points on a picture's outline and inside"""
    a=np.array(Image.open(os.path.join(A,f)).getchannel('A').resize((int(w),int(h))))>128
    e=a&~(np.roll(a,3,0)&np.roll(a,-3,0)&np.roll(a,3,1)&np.roll(a,-3,1)); res=[]
    for m,c in ((e,int(n*edge)),(a,n-int(n*edge))):
        q=np.argwhere(m)[:,::-1].astype(float); q=q[rs.permutation(len(q))[:4000]]; d=np.full(len(q),1e9); i=0
        for _ in range(c): res.append(q[i]); d=np.minimum(d,((q-q[i])**2).sum(1)); i=int(d.argmax())
    return np.array(res)+[x,y]
def embers(s,pts,src,t0,spread,dur,order=None,curl=.25):
    """one glowing ember per point, each flying from src[i] to pts[i] on its own curve"""
    n=len(pts); order=np.arange(n) if order is None else order
    for i in range(n):
        sz=rs.choice([42,54,70,92],p=[.35,.35,.2,.1]); p=pts[i]; o=s.pic(f'ember{rs.randint(3)}.png',f'불씨 {i+1:03d}',p[0]-sz/2,p[1]-sz/2,sz,sz)
        t=t0+spread*order[i]/n+rs.rand()*.15; d=dur*(.8+.4*rs.rand()); v=np.array(src[i])-p; nrm=np.array([-v[1],v[0]])*curl*(rs.rand()*1.6-.5)
        s.fade(o,t,.3); s.path(o,t,d,[v,v*.66+nrm+[0,-60],v*.25+nrm*.8+[0,-40],(0,0)],.25,.6)
DG={c:(lambda i:i.width/i.height)(Image.open(f'{A}/d{c}.png')) for c in '0267'}
def digits(s,txt,x,y,h,gap=10):
    r=[]
    for i,c in enumerate(txt): w=h*DG[c]; r.append(s.pic(f'd{c}.png',f'숫자 {c} ({i+1})',x,y,w,h)); x+=w+gap
    return r
def num_w(txt,h,gap=10): return sum(h*DG[c] for c in txt)+gap*(len(txt)-1)

def deck():
    S=[]
    AX,AY,AWW=1020,215,790                                   # animal box, slides 1-2
    hz=Image.open(f'{A}/horse.png'); gz=Image.open(f'{A}/goat.png'); hh=AWW*hz.height/hz.width; gh=AWW*gz.height/gz.width; GY=AY+hh-gh
    N=130; HP=sample('horse.png',AX,AY,AWW,hh,N); GP=sample('goat.png',AX,GY,AWW,gh,N); X0,DY,DH=120,400,250
    # 1 ---------------------------------------------------------------- 2026 red horse
    s=Slide('슬라이드가 뜨면 자동 재생됩니다. 불씨 130개가 날아와 적마가 됩니다. 끝나면 클릭해서 다음으로.','fade'); S.append(s)
    s.pic('sky_night.png','밤하늘',0,0,W_,H_); r=s.pic('ridge_night.png','밤의 산',0,0,W_,H_)
    o=np.argsort(HP[:,0]+rs.rand(N)*200); rk=np.empty(N,int); rk[o]=np.arange(N)
    embers(s,HP,[(rs.randint(200,1900),1120+rs.randint(0,200)) for _ in range(N)],.3,2.2,1.9,rk)
    a=s.pic('horse.png','적마',AX,AY,AWW); s.fade(a,4.1,.9)
    for i,d in enumerate(digits(s,'2026',X0,DY,DH)): s.fade(d,4.3+i*.22,.3); s.stamp(d,4.3+i*.22)
    t=s.text('제목','붉은 말의 해를 보내며',X0,290,860,90,36,title=True); s.fade(t,5.5,.7); s.path(t,5.5,.7,[(-60,0),(-40,0),(-20,0),(0,0)],0,.8)
    t=s.text('부제','병오년(丙午年) 적마',X0,680,860,60,24); s.fade(t,6.0,.7); s.path(t,6.0,.7,[(-60,0),(-40,0),(-20,0),(0,0)],0,.8)
    # 2 ---------------------------------------------------------------- horse -> goat
    s=Slide('자동 재생. 적마가 불씨로 흩어졌다가 붉은 산양으로 다시 모이고, 6이 7로 바뀝니다.','fade'); S.append(s)
    s.pic('sky_night.png','밤하늘',0,0,W_,H_); s.pic('ridge_night.png','밤의 산',0,0,W_,H_)
    dawn=s.pic('sky_dawn.png','새벽하늘',0,0,W_,H_); dr=s.pic('ridge_dawn.png','새벽 산',0,0,W_,H_); s.fade(dawn,2.2,2.6); s.fade(dr,2.2,2.6)
    hp=HP[np.argsort(HP[:,0])]; gp=GP[np.argsort(GP[:,0])]; c=np.array([AX+AWW/2,AY+hh/2])
    for i in range(N):
        sz=rs.choice([42,54,70,92],p=[.35,.35,.2,.1]); p=gp[i]; e=s.pic(f'ember{rs.randint(3)}.png',f'불씨 {i+1:03d}',p[0]-sz/2,p[1]-sz/2,sz,sz)
        v=hp[i]-p; out=(hp[i]-c)/np.linalg.norm(hp[i]-c+1e-6)*(260+rs.rand()*420); sw=np.array([-out[1],out[0]])*.8; t=.5+rs.rand()*.7
        s.fade(e,0,.25); s.path(e,t,2.6+rs.rand()*.5,[v,v+out*1.3+sw,out*1.1+sw*1.4+[0,-80],(0,0)],.15,.45)
    a=s.pic('goat.png','적양',AX,GY,AWW); s.fade(a,4.0,.9)
    ds=digits(s,'2027',X0,DY,DH); s.fade(ds[3],4.6,.3); s.stamp(ds[3],4.6,.55,4)
    t=s.text('제목','적마에서 적양으로',X0,290,860,90,36,title=True); s.fade(t,5.3,.7); s.path(t,5.3,.7,[(-60,0),(-40,0),(-20,0),(0,0)],0,.8)
    t=s.text('부제','정미년(丁未年) 붉은 산양의 해',X0,680,860,60,24); s.fade(t,5.8,.7); s.path(t,5.8,.7,[(-60,0),(-40,0),(-20,0),(0,0)],0,.8)
    # 3 ---------------------------------------------------------------- the gate
    s=Slide('자동 재생. 문이 열리고 문 안으로 들어갑니다. 끝난 화면이 다음 슬라이드의 첫 화면과 이어집니다.','fade'); S.append(s)
    s.pic('sky_dawn.png','새벽하늘',0,0,W_,H_); s.pic('ridge_dawn.png','새벽 산',0,0,W_,H_)
    L=s.pic('door_l.png','왼쪽 문',480,228,480,852); R=s.pic('door_r.png','오른쪽 문',960,228,480,852); F=s.pic('gate_frame.png','문틀',0,0,W_,H_)
    t=s.text('제목','새해의 문',770,65,380,140,36,GOLD,align='c',title=True)
    s.fade(t,.5,.7); k=.07; dx=240*(1-k)
    for o,g in ((L,-1),(R,1)): s.scale(o,1.5,2.0,k,1,.4,.4); s.path(o,1.5,2.0,[(0,0),(g*dx/3,0),(g*dx*2/3,0),(g*dx,0)],.4,.4); s.out(o,3.3,.35)
    s.out(t,2.7,.5); s.scale(F,3.2,1.9,2.7,2.7,.5,.2); s.path(F,3.2,1.9,[(0,0),(0,-70),(0,-140),(0,-210)],.5,.2); s.out(F,4.7,.4)
    # 4 ---------------------------------------------------------------- climbing
    s=Slide('첫 도약은 자동, 이후 클릭할 때마다 산양이 한 칸씩 올라갑니다(클릭 3번). 문구는 바로 고쳐 쓸 수 있습니다.','fade'); S.append(s)
    s.pic('sky_dawn.png','새벽하늘',0,0,W_,H_); s.pic('ridge_dawn.png','새벽 산',0,0,W_,H_)
    xs=[270,725,1180,1635]; tops=[850,715,580,445]; gw=330; g_h=gw*gz.height/gz.width; rocks=[]
    for i in range(4): rocks.append(s.pic(f'rock{i}.png',f'바위 {i+1}',xs[i]-235,tops[i]-22,470,H_-tops[i]+70))
    for i,o in enumerate(rocks): s.fade(o,.1+i*.18,.2); s.path(o,.1+i*.18,.9,[(0,700),(0,350),(0,100),(0,0)],0,.9)
    t=s.text('제목','한 걸음씩, 더 높이',120,95,1000,110,40,title=True); s.fade(t,.5,.7)
    fin=(xs[3],tops[3]); pos=[(-260,900)]+[(x,y) for x,y in zip(xs,tops)]
    goat=s.pic('goat.png','적양',fin[0]-gw/2,fin[1]+14-g_h,gw)
    WT=[('건강','몸도 마음도 튼튼하게'),('행복','웃는 날이 더 많게'),('도전','망설임 없이 한 발 더'),('성취','마침내 정상까지')]
    for i in range(4):
        if i: s.click()
        b=1.3 if i==0 else 0; p,q=[np.array(pos[j],float)-fin for j in (i,i+1)]; up=min(p[1],q[1])-(250 if i<3 else 170)
        s.path(goat,b,.85,[p,(p[0]+(q[0]-p[0])*.3,up),(p[0]+(q[0]-p[0])*.75,up),q],.15,.15); s.rot(goat,b,.3,-16); s.rot(goat,b+.45,.4,16)
        if i==0: s.fade(goat,b,.05)
        s.path(rocks[i],b+.83,.45,[(0,0),(0,26),(0,10),(0,0)],0,.5)
        y=tops[i]+58; h=s.text(f'소망 {i+1}',WT[i][0],xs[i]-200,y,400,76,32,GOLD,align='c'); l=s.text(f'소망 {i+1} 설명',WT[i][1],xs[i]-200,y+72,400,48,16,align='c')
        s.fade(h,b+.9,.25); s.stamp(h,b+.9,.4,2.2); s.fade(l,b+1.2,.5)
    # 5 ---------------------------------------------------------------- summit
    s=Slide('자동 재생. 해가 뜨고 불씨가 2027로 모입니다. 마지막 불씨는 계속 떠오르니 이 화면을 띄워 두셔도 됩니다.','fade'); S.append(s)
    s.pic('sky_dawn.png','새벽하늘',0,0,W_,H_); sun=s.pic('sun.png','해',1010,-210,1100,1100); s.path(sun,.2,3.8,[(0,620),(0,400),(0,150),(0,0)],.1,.7); s.pic('ridge_dawn.png','새벽 산',0,0,W_,H_)
    pk=s.pic('rock2.png','정상',1230,690,660,470)
    DH=330; w=num_w('2027',DH); x=110; y=230; pts=[]; cx=x
    for c,n in zip('2027',(42,40,42,30)): pts.append(sample(f'd{c}.png',cx,y,DH*DG[c],DH,n,.85)); cx+=DH*DG[c]+10
    pts=np.concatenate(pts); n=len(pts); o=np.argsort(pts[:,0]+rs.rand(n)*160); rk=np.empty(n,int); rk[o]=np.arange(n)
    embers(s,pts,[(1560+rs.randn()*130,330+rs.randn()*110) for _ in range(n)],2.0,1.9,1.7,rk,.35)
    for i,d in enumerate(digits(s,'2027',x,y,DH)): s.fade(d,4.3+i*.3,.6)
    g=s.pic('goat.png','적양',1560-240,712-480*gz.height/gz.width,480); s.fade(g,1.0,.5); s.path(g,1.0,1.0,[(-420,420),(-330,-160),(-60,-200),(0,0)],.1,.2)
    t=s.text('제목','새해 복 많이 받으세요',110,610,1100,120,48,title=True); s.fade(t,5.6,.9); s.path(t,5.6,.9,[(0,50),(0,30),(0,10),(0,0)],0,.8)
    t=s.text('부제','2027 정미년, 붉은 산양처럼 힘차게',110,735,1100,60,24); s.fade(t,6.3,.9)
    for i in range(26):
        sz=rs.choice([22,32,46]); e=s.pic(f'ember{rs.randint(3)}.png',f'떠오르는 불씨 {i+1:02d}',rs.randint(40,1860),1095,sz,sz); q=(rs.rand()-.5)*260
        s.path(e,3+rs.rand()*6,6+rs.rand()*5,[(0,0),(q,-400),(-q,-800),(q*.6,-1180)],0,0,True)
    return S

# ------------------------------------------------------------------ OOXML
def timing(s,ids):
    n=[2]
    def nid(): n[0]+=1; return n[0]
    f=lambda v:f'{v:.5f}'.rstrip('0').rstrip('.') or '0'; ms=lambda v:int(round(v*1000)); X=[]
    for gi,g in enumerate(s.fx):
        g=sorted(g,key=lambda e:e['t'])
        X.append(f'<p:par><p:cTn id="{nid()}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/>'+('<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>' if gi==0 else '')+f'</p:stCondLst><p:childTnLst><p:par><p:cTn id="{nid()}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>')
        for j,e in enumerate(g):
            sp=ids[e['o']]; tg=f'<p:tgtEl><p:spTgt spid="{sp}"/></p:tgtEl>'; d=ms(e['d']); k=e['kind']
            pid,cls,sub={'fade_in':(10,'entr',0),'fade_out':(10,'exit',0),'path':(0,'path',0),'scale':(6,'emph',0),'rot':(8,'emph',0),'stamp':(23,'entr',32)}[k]
            at=''.join(f' {a}="{int(e[b]*100000)}"' for a,b in (('accel','acc'),('decel','dec')) if e.get(b))
            if e.get('repeat'): at=' repeatCount="indefinite"'+at
            grp=' grpId="0"' if e['o'].kind=='text' else ''
            vis=lambda v,dl:f'<p:set><p:cBhvr><p:cTn id="{nid()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="{dl}"/></p:stCondLst></p:cTn>{tg}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="{v}"/></p:to></p:set>'
            node='clickEffect' if gi and j==0 else 'withEffect'
            X.append(f'<p:par><p:cTn id="{nid()}" presetID="{pid}" presetClass="{cls}" presetSubtype="{sub}"{at} fill="hold"{grp} nodeType="{node}"><p:stCondLst><p:cond delay="{ms(e["t"])}"/></p:stCondLst><p:childTnLst>')
            if k=='fade_in': X.append(vis('visible',0)+f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{nid()}" dur="{d}"/>{tg}</p:cBhvr></p:animEffect>')
            elif k=='fade_out': X.append(f'<p:animEffect transition="out" filter="fade"><p:cBhvr><p:cTn id="{nid()}" dur="{d}"/>{tg}</p:cBhvr></p:animEffect>'+vis('hidden',d-1))
            elif k=='path':
                a,b,c,z=e['pts']; pth='M '+' '.join(map(f,a))+' C '+' '.join(f(v) for q in (b,c,z) for v in q)
                X.append(f'<p:animMotion origin="layout" path="{pth}" pathEditMode="relative" ptsTypes="AAAA"><p:cBhvr><p:cTn id="{nid()}" dur="{d}" fill="hold"/>{tg}<p:attrNameLst><p:attrName>ppt_x</p:attrName><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr></p:animMotion>')
            elif k=='scale': X.append(f'<p:animScale><p:cBhvr><p:cTn id="{nid()}" dur="{d}" fill="hold"/>{tg}</p:cBhvr><p:by x="{int(e["sx"]*100000)}" y="{int(e["sy"]*100000)}"/></p:animScale>')
            elif k=='rot': X.append(f'<p:animRot by="{int(e["deg"]*60000)}"><p:cBhvr><p:cTn id="{nid()}" dur="{d}" fill="hold"/>{tg}<p:attrNameLst><p:attrName>r</p:attrName></p:attrNameLst></p:cBhvr></p:animRot>')
            elif k=='stamp':
                X.append(vis('visible',0))
                for q in 'wh': X.append(f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{nid()}" dur="{d}" fill="hold"/>{tg}<p:attrNameLst><p:attrName>ppt_{q}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst><p:tav tm="0"><p:val><p:strVal val="{e["k"]}*#ppt_{q}"/></p:val></p:tav><p:tav tm="100000"><p:val><p:strVal val="#ppt_{q}"/></p:val></p:tav></p:tavLst></p:anim>')
            X.append('</p:childTnLst></p:cTn></p:par>')
        X.append('</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>')
    tx=sorted({ids[e['o']] for g in s.fx for e in g if e['o'].kind=='text'}); bl='<p:bldLst>'+''.join(f'<p:bldP spid="{i}" grpId="0"/>' for i in tx)+'</p:bldLst>'
    return etree.fromstring(f'<p:timing xmlns:p="{P}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(X)}</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>{bl}</p:timing>')
ALT={'적마':'붉은 말 조각','적양':'금빛 뿔을 가진 붉은 산양 조각','문틀':'붉은 궁궐 문'}
def build():
    pr=Presentation(); pr.slide_width=Emu(W_*PX); pr.slide_height=Emu(H_*PX); lay=pr.slide_layouts[5]
    for ph in list(lay.placeholders)+list(pr.slide_master.placeholders):
        if ph.placeholder_format.type is not None and ph.placeholder_format.idx==0: ph.left,ph.top,ph.width,ph.height=[Emu(v*PX) for v in (120,95,1680,120)]
    th=[r.target_part for r in pr.slide_master.part.rels.values() if r.reltype.endswith('/theme')][0]
    b=th.blob.decode('utf8'); import re
    b=re.sub(r'(<a:(?:major|minor)Font>\s*<a:latin typeface=")[^"]*("[^>]*>\s*<a:ea typeface=")[^"]*',lambda m:m[1]+FONT+m[2]+FONT,b); th._blob=b.encode('utf8')
    for s in deck():
        sl=pr.slides.add_slide(lay); ids={}; sl.background.fill.solid(); sl.background.fill.fore_color.rgb=RGBColor(8,8,20); tree=sl.shapes._spTree
        for o in s.o:
            box=[Emu(int(round(v*PX))) for v in (o.x,o.y,o.w,o.h)]
            if o.kind=='pic':
                q=sl.shapes.add_picture(os.path.join(A,o.k['file']),*box); q._element.nvPicPr.cNvPr.set('descr',ALT.get(o.name,''))
            else:
                if o.k['title']: q=sl.shapes.title; tree.remove(q._element); tree.append(q._element); q.left,q.top,q.width,q.height=box
                else: q=sl.shapes.add_textbox(*box)
                tf=q.text_frame; tf.word_wrap=True; tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0; tf.vertical_anchor=MSO_ANCHOR.MIDDLE
                p=tf.paragraphs[0]; p.alignment=PP_ALIGN.CENTER if o.k['align']=='c' else PP_ALIGN.LEFT; r=p.add_run(); r.text=o.k['text']; r.font.size=Pt(o.k['size']); r.font.bold=o.k['bold']; r.font.color.rgb=RGBColor.from_string(o.k['color'])
            q.name=o.name; ids[o]=q.shape_id
        sl.notes_slide.notes_text_frame.text=s.notes
        el=sl._element; tr=etree.fromstring(f'<p:transition xmlns:p="{P}" spd="med"><p:fade/></p:transition>')
        cm=el.find(f'{{{P}}}clrMapOvr'); cm.addnext(tr); tr.addnext(timing(s,ids))
    pr.core_properties.title='2027 적마에서 적양으로'; pr.core_properties.author=''; pr.save(OUT); print(OUT,os.path.getsize(OUT)//1024,'KB',[(len(s.o),sum(map(len,s.fx))) for s in deck()])
if __name__=='__main__': build()
