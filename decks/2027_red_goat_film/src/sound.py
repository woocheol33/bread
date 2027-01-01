"""Sound for the desk film, synthesised from nothing: room tone, mouse, key, hooves, rush, impact, bells.  sound.py timeline.json out.wav"""
import sys, json, wave, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; rs=np.random.RandomState(5); J=json.load(open(sys.argv[1])); N=int((J['len']+.6)*SR); L=np.zeros(N); Rr=np.zeros(N); WET=np.zeros(N)
def f(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x)
    return x
T=lambda d:np.arange(int(d*SR))/SR; nz=lambda d:rs.randn(int(d*SR))
def put(t,x,g=1.,pan=0.,wet=.2):
    i=int(t*SR); 
    if i<0 or i>=N: return
    x=x[:N-i]*g; L[i:i+len(x)]+=x*np.cos((pan+1)*np.pi/4); Rr[i:i+len(x)]+=x*np.sin((pan+1)*np.pi/4); WET[i:i+len(x)]+=x*wet
def click(t,g=.10): t_=T(.03); put(t,f(nz(.03),1800,7000)*np.exp(-t_*260),g,.25,.05); put(t+.055,f(nz(.02),2200,8000)*np.exp(-T(.02)*340),g*.6,.25,.05)
def thock(t): a=T(.16); put(t,f(nz(.16),300,3200)*np.exp(-a*60),.42,0,.25); put(t,np.sin(2*np.pi*(118*a-60*a*a))*np.exp(-a*34),.75,0,.2); b=T(.05); put(t+.19,f(nz(.05),900,5200)*np.exp(-b*120),.14,0,.2)
def hoof(t,g,pan): a=T(.17); put(t,np.sin(2*np.pi*(92*a-120*a*a))*np.exp(-a*30),g,pan,.18); put(t,f(nz(.17),220,1500)*np.exp(-a*48),g*.5,pan,.2)
def bell(t,hz,g,pan=0,d=2.2): a=T(d); x=sum(v*np.sin(2*np.pi*hz*m*a+p)*np.exp(-a*k) for m,v,k,p in ((1,1,2.4,0),(2.01,.45,3.6,1),(3.02,.22,5.5,2),(5.4,.10,9,.4))); put(t,x*np.minimum(1,a*400),g,pan,.55)
def sweep(t0,t1,g):
    d=t1-t0; a=T(d); u=a/d; x=nz(d); y=np.zeros_like(x); hop=1024; win=np.hanning(hop*2)
    for i in range(0,len(x)-2*hop,hop): c=250*(16**u[i]); y[i:i+2*hop]+=f(x[i:i+2*hop],c*.6,min(c*1.8,15000))*win
    put(t0,y*u**2.2,g,0,.35); k=T(d); put(t0,np.sin(2*np.pi*np.cumsum(70*(4**u))/SR)*u**3*.5,g*.5,0,.3)
def pad(t0,d,hz,g):
    a=T(d); e=np.minimum(1,a/1.2)*np.minimum(1,(d-a)/1.6)
    for h in hz:
        for det,pan in ((-.25,-.6),(.25,.6)): x=sum(np.sin(2*np.pi*(h+det)*m*a+rs.rand()*6)/m**1.6 for m in range(1,7)); put(t0,f(x,None,1500)*e,g/len(hz),pan,.5)
put(0,f(nz(J['len']+.5),60,420),.006,-.2,0)                                             # the room
for t in J['clicks']: click(t)
for t in J['ticks']: a=T(.012); put(t,f(nz(.012),3000,9000)*np.exp(-a*500),.035,.3,.02)
thock(J['f5']); D2=73.42; pad(J['show'],J['change']-J['show']+.25,(D2,D2*1.5,D2*2,D2*2.4),.085)              # D minor under the night
for t,g,p in J['hooves']: hoof(t,g,p)
sweep(J['change']-1.5,J['change'],.30); c=J['change']; a=T(2.8); put(c,np.sin(2*np.pi*(34*a+16*(1-np.exp(-a*9))/1.0))*np.exp(-a*1.9),1.0,0,.25); put(c,f(nz(1.6),None,2600)*np.exp(-T(1.6)*5.5),.42,0,.55); put(c,f(nz(2.4),4200,None)*np.exp(-T(2.4)*2.6),.075,0,.7)
G=98.0; pad(c+.05,J['len']-c+.3,(G,G*1.5,G*2,G*2.52,G*3),.12)                                             # and G major for the dawn
for i,m in enumerate((1,1.26,1.498,2,2.52,3)): bell(c+.12+i*.085,G*4*m,.055,(-1)**i*.5)
for i,t in enumerate(J['digits']): a=T(.3); put(t,np.sin(2*np.pi*(70*a-50*a*a))*np.exp(-a*16),.42,(i-1.5)*.35,.25)
for i,t in enumerate(J['lands']): hoof(t,.42,(i-1.5)*.4); bell(t,G*4*(1,1.26,1.498,2)[i],.085,(i-1.5)*.4)
for i,t in enumerate(J['letters']): bell(t,G*4*(1,1.122,1.26,1.498,1.682,2,2.244,2.52,3)[i],.060,(i-4)*.15,1.5)
t_=T(2.6); ir=rs.randn(len(t_))*np.exp(-t_*2.7); ir2=rs.randn(len(t_))*np.exp(-t_*2.7); ir,ir2=[f(x,180,5200)/np.sqrt((x**2).sum()) for x in (ir,ir2)]
L+=fftconvolve(WET,ir)[:N]*.55; Rr+=fftconvolve(WET,ir2)[:N]*.55; M=np.stack([L,Rr],1); M=np.tanh(M/ max(1e-6,np.percentile(np.abs(M),99.95))*.85); k=int(.5*SR); M[-k:]*=np.linspace(1,0,k)[:,None]; M*=.89/np.abs(M).max()
w=wave.open(sys.argv[2],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((M*32767).astype('<i2').tobytes()); w.close(); print('peak',np.abs(M).max().round(2),'rms',np.sqrt((M**2).mean()).round(3))
