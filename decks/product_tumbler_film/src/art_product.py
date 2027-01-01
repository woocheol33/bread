"""Hand painted parts for the tumbler film (uses the painter from ../../2027_red_goat_film/src/art.py)."""
import os, sys, math, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','2027_red_goat_film','src'))
import art; from art import Canvas, hx, noise, ndi, Image, ImageDraw, ImageFont, Pool, SNOW, NAVY, COB, YEL, RED, DRED, BLU, CREAM, GRN, DGRN
art.A=A=os.path.join(HERE,'..','assets'); TW,TH,C0=360,760,180
TERRA,FOREST,MUST,STEEL,COPPER,INK=map(hx,('E2512B','1F5B47','F2B431','B9CBD8','D9814A','1C2340'))
COLORS={'terra':TERRA,'navy':hx('25407F'),'forest':FOREST,'mustard':MUST,'cream':hx('F3E6CC')}
def barrel(c,y0,y1,w0,w1,col,e=.13,top=None,hole=False,var=8,seed=0):
    'a round body seen slightly from above, modelled with vertical brush work'
    X=np.linspace(-1,1,60); low=[(C0+x*w1,y1+math.sqrt(max(0,1-x*x))*w1*e) for x in X[::-1]]; up=[(C0+x*w0,y0+math.sqrt(max(0,1-x*x))*w0*e*(-1)) for x in X]
    m=c.put(c.poly(up+low),col,var,88,0,1.3); yy,xx=np.mgrid[0:c.h,0:c.w]/art.K; t=np.clip((yy-y0)/(y1-y0+1e-6),0,1); u=(xx-C0)/(w0+(w1-w0)*t)+noise(c.h,c.w,1.6,c.rs,88)*.05+noise(c.h,c.w,12,c.rs)*.03
    def lay(z,k,a): z=(np.clip(z,0,1)*m*a)[...,None]; c.rgb=c.rgb*(1-z)+k*z
    lay((u-.38)*8,col*.74,.8); lay((u-.70)*9,col*.50+hx('2A1540')*.12,.85); lay((.05-np.abs(u-.93))*40,col*.75+hx('8C7BC0')*.35,.6); lay((.17-np.abs(u+.50))*16,col*.55+hx('FFFFFF')*.45,.7); lay((.05-np.abs(u+.55))*30,hx('FFFFFF'),.75); lay((-.86-u)*12,col*.8,.6)
    if top is not None:
        el=c.poly([(C0+math.cos(a)*w0,y0+math.sin(a)*w0*e) for a in np.linspace(0,2*math.pi,80)]); c.put(el,top,6,-8,0,1)
        if hole: c.put(c.poly([(C0+math.cos(a)*w0*.80,y0+2+math.sin(a)*w0*e*.74) for a in np.linspace(0,2*math.pi,80)]),col*.33,6,-8,0,1); c.put(c.strokes([([(C0+math.cos(a)*w0*.78,y0+3+math.sin(a)*w0*e*.7) for a in np.linspace(.5,2.4,20)],2.5,1)]),col*.8+50,4,amp=.5)
    return m
def lid(c,col=NAVY):
    c.put(c.strokes([([(C0-52,80),(C0-58,44),(C0-34,20),(C0,14),(C0+34,20),(C0+58,44),(C0+52,80)],12,12)]),col*1.05,8,0,0,1.2); c.put(c.strokes([([(C0-54,70),(C0-56,46),(C0-34,24),(C0-4,18)],3,2)]),hx('8FA6E0'),5,amp=.8)
    barrel(c,86,140,82,94,col,top=col*1.35+12)
    c.put(c.strokes([([(C0+x*88,100+math.sqrt(1-x*x)*11),(C0+x*94,142+math.sqrt(1-x*x)*11)],1.6,1.6) for x in np.linspace(-.9,.9,17)]),col*.55,4,90,0,.6)
def ring(c): barrel(c,146,160,95,95,YEL)
def inner(c):
    barrel(c,128,640,62,58,STEEL,top=hx('E6F0F5'),hole=True); [c.put(c.strokes([([(C0+x*62,y+math.sqrt(1-x*x)*8) for x in np.linspace(-.97,.97,24)],2,2)]),hx('7E95A8'),4,amp=.6) for y in (150,162,174)]
def copper(c): barrel(c,178,636,80,66,COPPER,top=hx('F4B98A'),hole=True); [c.put(c.strokes([([(C0+x*74,y+math.sqrt(1-x*x)*9) for x in np.linspace(-.95,.95,24)],1.6,1.6)]),hx('A8542A'),4,amp=.8) for y in range(230,630,44)]
def shell(c,col=TERRA,hole=True):
    m=barrel(c,172,650,96,77,col,top=np.clip(col*1.12+10,0,255),hole=hole); light=col.sum()>560; w=hx('E2512B') if light else SNOW; cur=lambda x,y:(C0+x,y+math.sqrt(max(0,1-(x/92)**2))*12)
    peaks=[(-92,520),(-62,440),(-44,470),(-10,385),(22,452),(40,425),(70,490),(92,520)]; body=c.poly([cur(*p) for p in peaks]+[cur(x,560) for x in range(92,-93,-8)]); ink=FOREST if light else hx('7FB2DA') if col[2]>col[0]*2 and col[2]>110 else NAVY*1.15
    c.put(body*m,ink,8,-50,0,1.5,inside=m)
    for (x,y),s in (((-62,440),.55),((-10,385),1),((40,425),.6)): c.put(c.poly([cur(x,y-2),cur(x+20*s,y+42*s),cur(x+9*s,y+35*s),cur(x+2,y+52*s),cur(x-7*s,y+34*s),cur(x-19*s,y+44*s)]),SNOW,3,-50,0,1,inside=m)
    c.put(c.poly([cur(44+17*math.cos(a),345+17*math.sin(a)) for a in np.linspace(0,6.28,30)]),YEL if col is not MUST else RED,6,0,0,1,inside=m)
    for y in (566,578): c.put(c.strokes([([cur(x,y) for x in np.linspace(-84,84,30)],2.2,2.2)]),w,4,amp=.8,inside=m)
def base(c,col=NAVY): barrel(c,652,684,79,77,col)
PARTS={'lid':lid,'ring':ring,'inner':inner,'copper':copper,'shell':shell,'base':base}
def part(n): c=Canvas(TW,TH,70+len(n)); PARTS[n](c); c.save('p_'+n)
def whole(n):
    col=COLORS[n]; dark=hx('7A3B22') if n=='cream' else INK*1.5 if n=='navy' else NAVY; c=Canvas(TW,TH,90+len(n)); base(c,dark); shell(c,col,False); ring(c) if n!='mustard' else barrel(c,146,160,95,95,TERRA); lid(c,dark); c.save('t_'+n)
def bean(v):
    c=Canvas(64,64,v); P=[(32+(21-v)*math.cos(a),32+(15+v)*math.sin(a)) for a in np.linspace(0,6.28,40)]; col=[hx('B9713F'),hx('D58F52'),hx('9A552E')][v]; m=c.put(c.poly(P),col,10,20,0,1.2); c.put(c.strokes([([(16,30),(28,35),(36,28),(49,33)],2.2,2)]),hx('4A2010'),4,amp=.6); c.put(c.strokes([([(20,23),(30,20),(40,21)],2,1)]),hx('F6CFA0'),4,amp=.6,inside=m); i=Image.fromarray(np.dstack([c.rgb,c.a*255]).clip(0,255).astype('uint8')).rotate([25,-40,80][v],Image.BICUBIC); i.save(f'{A}/bean{v}.png')
def name(a): ch,n=a; c=Canvas(460,480,5); m=art.glyph(c,ch,'BlackHanSans',400,236,236); s=m.copy(); [s.__imul__(1) for _ in ()]; ext=m.copy(); [np.maximum(ext,ndi.shift(m,(k*.5,-k),order=0),out=ext) for k in range(1,int(26*art.K))]; c.put(ext,hx('8E2A14'),8,-25,0,1.5); c.put(m,CREAM,8,-55,0,1.6); c.save(n)
def sheet(a):
    n,col,var=a; K0=art.K; art.K=.62; c=Canvas(2560,1560,len(n)+3); edge=c.poly([(36,36),(2524,36),(2524,1524),(36,1524)]); c.put(art.rough(edge,c.rs,9,5),hx('FFFDF6'),2,-8,0,4); e2=c.poly([(54,54),(2506,54),(2506,1506),(54,1506)]); c.put(art.rough(e2,c.rs,9,6),hx(col),var,-8,0,4); c.save('sheet_'+n); art.K=K0
def props():
    c=Canvas(340,340,1); ci=lambda r:c.poly([(170+r*math.cos(a),170+r*math.sin(a)) for a in np.linspace(0,6.283,90)]); c.put(ci(142),NAVY,8,-20,0,2); c.put(ci(120),CREAM,4,-20,0,2); c.put(c.strokes([([(170+96*math.cos(a),170+96*math.sin(a)),(170+110*math.cos(a),170+110*math.sin(a))],5 if k%3==0 else 2.5,5 if k%3==0 else 2.5) for k,a in enumerate(np.arange(12)*math.pi/6)]),NAVY,4,amp=.8); c.save('clock')
    for n,l,w,col in (('hand_h',58,8,NAVY),('hand_m',88,5,TERRA)): c=Canvas(340,340,2); c.put(c.strokes([([(170,182),(170,170-l)],w,w*.6)]),col,5,90,0,.8); c.put(c.strokes([([(169,170),(171,170)],9,9)]),col,4,amp=.5); c.save(n)
    c=Canvas(300,300,3); c.put(c.poly([(150+105*math.cos(a),150+105*math.sin(a)) for a in np.linspace(0,6.283,60)]),YEL,10,-20,0,4); c.put(c.strokes([([(90+i*9,105+i*18),(205-i*4,85+i*19)],7,4) for i in range(6)]),hx('FFDE7A'),6,-10,.3,2,inside=(c.a>.9)*1.); c.save('sun')
    c=Canvas(300,300,4); d=c.poly([(150+100*math.cos(a),150+100*math.sin(a)) for a in np.linspace(0,6.283,60)]); h=c.poly([(196+88*math.cos(a),124+88*math.sin(a)) for a in np.linspace(0,6.283,60)]); c.put(d*(1-h),hx('FFF2C2'),7,-20,0,3); c.save('moon')
    for v in range(3): c=Canvas(120,260,10+v); c.put(c.strokes([([(60+20*math.sin(t*6.3+v*1.8)*(1-.3*t),240-t*215) for t in np.linspace(0,1,24)],8,3)]),SNOW,2,80,.25,2); c.a*=.85; c.save(f'steam{v}')
    c=Canvas(900,90,5); m=c.put(c.poly([(20,30),(880,30),(880,58),(20,58)]),hx('B5652F'),14,0,0,2); c.put(c.strokes([([(30,35),(870,35)],3,3)]),hx('E39A5C'),6,amp=1.5); c.save('plank')
    c=Canvas(220,200,6); m=c.put(c.poly([(110,15),(205,185),(15,185)]),NAVY,9,60,0,2.5); c.put(c.strokes([([(108,40),(40,172)],6,4)]),hx('5E7BC4'),6,inside=m); c.save('fulcrum')
    c=Canvas(300,150,7); sp=[(18,112),(90,84),(180,58),(284,38)]; L=[]; 
    for t in np.linspace(.12,1,42): x=18+266*t; y=112-74*t+6*math.sin(t*3); q=34*math.sin(min(1,t*1.15)*math.pi*.92)+6; L+= [([(x,y),(x+q*.55,y-q)],3.6,1.4),([(x,y),(x+q*.85,y+q*.42)],3.6,1.4)]
    c.put(c.strokes(L),SNOW,4,20,0,1.2); c.put(c.strokes(L[::5]),hx('C6D4F0'),4,20,0,1.2); c.put(c.strokes([(sp,3,1.6)]),hx('8AA0CC'),4,amp=.8); c.save('feather')
    for i in range(6): c=Canvas(90,90,30+i); c.put(c.poly([(45+33*math.cos(a),45+33*math.sin(a)) for a in np.linspace(0,6.283,40)]),TERRA,8,-30,0,2); f=art.glyph(c,str(i+1),'BlackHanSans',46,45,45); c.put(f,CREAM,2,amp=.6); c.save(f'num{i+1}')
    for v in range(2): c=Canvas(120,160,40+v); s=1 if v else -1; c.put(c.strokes([([(60+s*(r*math.cos(a)-30),80+r*math.sin(a)*1.2) for a in np.linspace(-.8,.8,12)],6,4) for r in (38,62)]),NAVY,5,amp=1.5); c.save(f'shake{v}')
    c=Canvas(420,110,50); c.scribble(360,30,300,80,172,13,10,hx('2B2350')); c.a*=.35; c.save('floor')
    c=Canvas(620,620,51); c.put(c.poly([(310+255*math.cos(a),310+255*math.sin(a)) for a in np.linspace(0,6.283,90)]),MUST,13,-15,0,5); c.put(c.strokes([([(120+i*9,180+i*30),(470-i*6,130+i*32)],13,8) for i in range(9)]),hx('FFCB5C'),8,-10,.35,2,inside=(c.a>.9)*1.); c.save('disc')
    for i,col in enumerate((TERRA,YEL,SNOW,BLU,FOREST)): c=Canvas(110,64,60+i); c.put(c.strokes([([(18,36),(60,30),(94,32)],12,5)]),col,8,-8,.12,2); c.save(f'dab{i}')
    for i in range(3): c=Canvas(64,64,70+i); c.put(c.strokes([([(30,32),(34,31)],[22,17,13][i],[20,18,12][i])]),SNOW,2,amp=2.5); c.save(f'snow{i}')
JOBS=[(part,n) for n in PARTS]+[(whole,n) for n in COLORS]+[(bean,v) for v in range(3)]+[(name,('온','name0')),(name,('기','name1')),(props,)]+[(sheet,a) for a in (('cream','F6EAD0',3),('snow','A9CBE4',4),('aqua','3E9C95',5),('must','F4B93C',5),('coral','F2876B',5),('forest','17493D',4))]+[(art.tree,v) for v in range(4)]
def run(j): j[0](*j[1:])
if __name__=='__main__':
    with Pool(4) as p: p.map(run,[j for j in JOBS if len(sys.argv)<2 or j[0].__name__ in sys.argv[1:]],1)
    import shutil; [shutil.copy(os.path.join(HERE,'..','..','2027_red_goat_film','assets',f'goat_{k}.png'),A) for k in ('stand','leap')]
