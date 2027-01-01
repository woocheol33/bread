"""Opening of the video: a fast sweep over a capture of the slide in PowerPoint's own editor, then into the slide show.
opening.py capture.webp showrecording.mp4 start speed out.mp4"""
import sys, subprocess, numpy as np
from PIL import Image
cap,rec,st,sp,out=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
im=np.array(Image.open(cap).convert('RGB')); im=np.concatenate([im[:122],im[165:]]); DY=43                      # without the licence notice under the ribbon
H_,W_=im.shape[:2]; big=Image.fromarray(im).resize((W_*2,H_*2),Image.LANCZOS)
ease=lambda u:(lambda v:v*v*v*(v*(6*v-15)+10))(min(1,max(0,u)))
SL=((478+1841)/2,194-DY+1363*9/32,1363.); FULL=(W_/2-60,H_/2,H_*16/9)
K=[(0,(1020,330,430)),(.12,(1020,330,430)),(.62,(1260,640,760)),(1.18,FULL),(1.62,FULL),(2.05,SL)]
def cam(t):
    for (a,p),(b,q) in zip(K,K[1:]):
        if t<=b: u=ease((t-a)/(b-a)); return p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u,np.exp(np.log(p[2])+(np.log(q[2])-np.log(p[2]))*u)
    return SL
def shot(t):
    x,y,w=cam(t); w=min(w,H_*16/9); h=w*9/16; x=min(max(x,w/2),W_-w/2); y=min(max(y,h/2),H_-h/2); return np.array(big.resize((1920,1080),Image.BICUBIC,box=((x-w/2)*2,(y-h/2)*2,(x+w/2)*2,(y+h/2)*2)),np.float32)
N=int(2.05*60); ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-ss',str(st),'-t',str(14.5*sp),'-i',rec,'-filter_complex',f'[1:v]crop=1916:1076:0:0,scale=1920:1080:flags=lanczos,setpts=(PTS-STARTPTS)/{sp},fps=60,format=yuv420p,setsar=1,settb=1/60[b];[0:v]format=yuv420p,setsar=1,settb=1/60[a];[a][b]xfade=transition=fade:duration=0.15:offset={N/60-.15:.4f}[v]','-map','[v]','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in range(N): ff.stdin.write((sum(shot((i+j/18)/60) for j in range(9))/9).clip(0,255).astype('uint8').tobytes())
ff.stdin.close(); ff.wait()
