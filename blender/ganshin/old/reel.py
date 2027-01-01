"""프레임 단위로 움직이는 컷(anim.py)용 합성기. python reel.py <모듈접두어 r1> <프레임폴더> <출력.mp4> [음성폴더]"""
import sys, os, glob, importlib, subprocess, tempfile, wave, math
from concurrent.futures import ProcessPoolExecutor
from comp import *
A = 12
# 컷 번호: [(시작 비율, 소리)]
HIT = {1: [(.32, 'w'), (.62, 't')], 2: [(0, 's'), (.5, 'w')], 3: [(.05, 'p'), (.2, 'p'), (.35, 'p'), (.5, 'p'), (.65, 'p')], 4: [(.55, 't')], 6: [(.3, 'w'), (.5, 't'), (.6, 't')], 7: [(.36, 's'), (.6, 'w'), (.8, 't')], 8: [(.1, 'w'), (.35, 'w'), (.6, 'w')], 10: [(.15, 't'), (.35, 'p')], 11: [(.46, 'd')], 12: [(.1, 'w'), (.35, 't')],
       13: [(.05, 'w'), (.3, 'w')], 14: [(.12, 't'), (.53, 't')], 16: [(.15, 't')], 19: [(.5, 'w')], 20: [(.05, 't'), (.3, 't'), (.55, 't')], 21: [(.15, 'w'), (.55, 't')], 22: [(.22, 'd'), (.62, 't'), (.72, 'd')], 23: [(.05, 'w')], 24: [(.05, 'w')], 25: [(.1, 's')], 26: [(.6, 'd')]}
HLR = ('갓생', '껌', '하루치', '눕는', '3일', '3분', '인생', '나만', '때려치울', 'CCTV', '너부터', '누워서', '눈동자', '더', '일으켜', '일어나는', '사람', '종이만', '내일부터', '그 말')
FXR = {5: ('하루치!', 300, 170, R_, .3), 6: ('와르르', 950, 180, R_, .5), 10: ('쿵', 950, 190, Y, .18), 20: ('살려 줘', 1000, 560, Y, .45), 26: ('뜨끔', 1040, 190, R_, .55)}
def steps(n=3): x = np.zeros(int(.5*SR)); [x.__setitem__(slice(int(i*.14*SR), int(i*.14*SR)+len(y)), y) for i in range(n) for y in [noise(.05, .012, i)*.5]]; return x
SND = {'t': lambda: thud()*.7, 'w': lambda: whoosh()*.6, 'p': lambda: pop()*.3, 'd': lambda: ding()*.25, 's': lambda: steps()*.6}
def seg(job):
    i, who, t, src, n, folder, out = job; fs = sorted(glob.glob(f'{folder}/{i:03d}_*.png')); ims = {}; cs = chunks(t); tot = sum(len(x)+2 for x in cs); st, acc = [], 0
    for x in cs: st.append(acc); acc += (len(x)+2)/tot*n
    fill = {'AI님': '#9BE4FF', '휴대폰': '#FFB3A8'}.get(who, WH); lays = [textlayer(x, 52 if len(x) < 20 else 46, HLR, fill=fill) for x in cs]; tag = None
    if src:
        src = src.replace('·', '|'); f = font(21); w = int(f.getlength(src))+28; tag = Image.new('RGBA', (w, 34), (0, 0, 0, 0)); d = ImageDraw.Draw(tag); d.rounded_rectangle([0, 0, w-1, 33], 8, fill=(15, 17, 23, 205)); d.text((14, 4), src, font=f, fill='#E6E9F0')
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{WW}x{HH}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE)
    for k in range(n):
        j = min(len(fs)-1, int(k/n*len(fs)) if n > len(fs)*2+4 else k*A//FPS)
        if j not in ims: ims = {j: Image.open(fs[j]).convert('RGB').resize((WW, HH), Image.LANCZOS)}
        im = ims[j].copy(); c = max(q for q in range(len(cs)) if st[q] <= k); ck = k-st[c]
        if i in FXR:
            s, x, y, col, at = FXR[i]; q = k/FPS-at*n/FPS
            if q >= 0: tc(im, s, 92, x, y, col, pop=1.9-.9*ease(q/.16), rot=6, stroke=10)
        if tag: im.paste(tag, (int(WW/2-tag.width/2), 592), tag)
        put(im, lays[c], 640, 664, min(1, 1200/lays[c].width)*(1 if ck >= 4 else (.72, 1.1, 1.05, 1)[int(ck)])); pr.stdin.write(im.tobytes())
    pr.stdin.close(); pr.wait(); return out
if __name__ == '__main__':
    pre, folder, out = sys.argv[1:4]; v = sys.argv[4] if len(sys.argv) > 4 else None; Q = importlib.import_module(pre+'_script'); tmp = tempfile.mkdtemp(); J, P = [], []
    for i, (who, t, src) in enumerate(Q.L, 1):
        d = Q.dur(t); vf = f'{v}/{i:03d}.wav' if v else ''
        if vf and os.path.exists(vf):
            with wave.open(vf) as w: d = max(d, w.getnframes()/w.getframerate()+.15)
        else: vf = ''
        n = round(d*A)*2; J.append((i, who, t, src, n, folder, f'{tmp}/{i:03d}.mp4')); P.append(dict(i=i, who='알람' if i == 0 else who, t=t, n=n, v=vf, new=False, sec=1))
    with ProcessPoolExecutor(int(os.environ.get('NP', '4'))) as ex: s = list(ex.map(seg, J))
    class M: CLAP = (); DING = (); HITS = {}
    audio(P, f'{tmp}/a.wav', M); T = sum(p['n'] for p in P)/FPS
    with wave.open(f'{tmp}/a.wav') as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768
    x = np.concatenate([x, np.zeros(SR)]); t = 0
    for p in P:
        for at, k in HIT.get(p['i'], ()): y = SND[k](); a = int((t+at*p['n']/FPS)*SR); m = min(len(y), len(x)-a); x[a:a+m] += y[:m]
        if p['i'] == 1: y = alarm()[:int(.7*SR)]*.12; x[:len(y)] += y
        t += p['n']/FPS
    x = np.tanh(x[:int(T*SR)]); x = (x/np.abs(x).max()*.85*32767).astype(np.int16)
    with wave.open(f'{tmp}/b.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
    open(f'{tmp}/l.txt', 'w').writelines(f"file '{q}'\n" for q in s)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-i', f'{tmp}/b.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', out], check=True); print(out, round(T, 1), 's')
