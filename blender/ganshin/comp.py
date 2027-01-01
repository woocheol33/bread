"""합성기: 블렌더 컷(두 자세) + 자막 팝업 + 모션그래픽 + 전환 + 효과음 → mp4.
사용: python comp.py <편 번호> <컷 폴더> <출력.mp4> [음성폴더]   음성폴더에 001.wav, 002.wav … 가 있으면 그 길이에 맞춰 컷이 늘어난다."""
import sys, os, re, math, random, importlib, subprocess, tempfile, wave
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS, WW, HH, SR = 24, 1280, 720, 44100
FD = os.path.join(HERE, '../honey_adele/fonts/'); _f = {}
def font(s, n='DoHyeon'):
    k = (s, n)
    if k not in _f: _f[k] = ImageFont.truetype(f"{FD}{n}-Regular.ttf", int(s))
    return _f[k]
Y, R_, B_, K, WH = '#FFD83D', '#E2352B', '#1E5BD6', '#15171B', '#FFFFFF'
def ease(x): x = min(1, max(0, x)); return 1-(1-x)**3
def back(x): x = min(1, max(0, x)); return 1+2.7*(x-1)**3+1.7*(x-1)**2
PAL = [('#1E5BD6', '#FFD83D'), ('#E2352B', '#FFFFFF'), ('#1F7A55', '#FFD83D'), ('#7B4FC9', '#FFFFFF'), ('#E8622C', '#15171B')]

def chunks(t):
    out = []
    t = re.sub(r'(?<=\d)([.,])(?=\d)', lambda m: {'.': '\x01', ',': '\x02'}[m[1]], t)   # 7,200 / 3.6 은 자르지 않는다
    for p in re.findall(r'[^.?!,…]+[.?!,…]*[\'"]?|[.…]+', t):
        p = p.strip()
        if not p: continue
        if out and (len(out[-1]) < 6 or len(p) < 4) and len(out[-1])+len(p) < 24: out[-1] += ' '+p
        else: out.append(p)
    r = []
    for p in out:
        while len(p) > 28:
            i = p.rfind(' ', 0, len(p)//2+4); i = i if i > 4 else p.find(' ', 8)
            if i < 0: break
            r.append(p[:i]); p = p[i+1:]
        r.append(p)
    return [x.replace('\x01', '.').replace('\x02', ',').replace('…', '...') for x in r]
def textlayer(s, size, hl=(), stroke=7, fill=WH, name='DoHyeon'):
    f = font(size, name); ws = s.split(' '); sp = f.getlength(' '); wd = [f.getlength(w) for w in ws]; tot = int(sum(wd)+sp*(len(ws)-1))
    im = Image.new('RGBA', (tot+stroke*2+8, int(size*1.35)+stroke*2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = stroke+4
    for w, l in zip(ws, wd):
        c = Y if fill == WH and (re.search(r'\d', w) or any(h in w for h in hl)) else fill
        d.text((x, stroke), w, font=f, fill=c, stroke_width=stroke, stroke_fill=K); x += l+sp
    return im
def put(img, lay, cx, cy, s=1, rot=0):
    if s <= .02: return
    if s != 1: lay = lay.resize((max(1, int(lay.width*s)), max(1, int(lay.height*s))), Image.BILINEAR)
    if rot: lay = lay.rotate(rot, expand=True, resample=Image.BILINEAR)
    img.paste(lay, (int(cx-lay.width/2), int(cy-lay.height/2)), lay)
def rr(d, x0, y0, x1, y1, c, r=18, o=None):
    if x1-x0 > 2 and y1-y0 > 2: d.rounded_rectangle([x0, y0, x1, y1], min(r, (x1-x0)/2, (y1-y0)/2), fill=c, outline=o, width=5 if o else 0)
def bgburst(c1, c2, t, cx=640, cy=330):
    im = Image.new('RGB', (WW, HH), c1); d = ImageDraw.Draw(im)
    for i in range(0, 32, 2):
        a, b = math.tau*i/32+t*.12, math.tau*(i+1)/32+t*.12; d.polygon([(cx, cy), (cx+1400*math.cos(a), cy+1400*math.sin(a)), (cx+1400*math.cos(b), cy+1400*math.sin(b))], fill=c2)
    return im
def tc(img, s, size, cx, cy, fill=WH, pop=1, rot=0, stroke=6, name='BlackHanSans', hl=()): put(img, textlayer(s, size, hl, stroke, fill, name), cx, cy, pop, rot)

def plan(ep, vdir=None):
    m = importlib.import_module(f'ep{ep}_script'); P = []
    for i, a in enumerate(m.L, 1):
        d = m.dur(a[1], a[2]); v = os.path.join(vdir, f'{i:03d}.wav') if vdir else ''
        if v and os.path.exists(v):
            with wave.open(v) as w: d = w.getnframes()/w.getframerate()+.25
        else: v = ''
        P.append(dict(i=i, sec=a[0], new=i == 1 or m.L[i-2][0] != a[0], who=a[1], t=a[2], src=a[4].replace('·', '|').replace('—', '-').replace('í', 'i'), n=max(12, round(d*FPS)), v=v, title=m.SC[a[0]].replace('·', '-')))
    return m, P

def frames(job):
    ep, c, folder, out, FX, HL = job; rnd = random.Random(c['i']); MG = importlib.import_module(f'ep{ep}_mg')
    N = c['n']; ims = []
    for p in (0, 1):
        f = f"{folder}/{c['i']:03d}_{p}.png"
        if os.path.exists(f): ims.append(Image.open(f).convert('RGB').resize((WW, HH), Image.LANCZOS))
    cs = chunks(c['t']); tot = sum(len(x)+2 for x in cs); st, acc = [], 0
    for x in cs: st.append(acc); acc += (len(x)+2)/tot*N
    lays = [textlayer(x, 50 if len(x) < 22 else 44, HL) for x in cs]; shout = '!' in c['t']; mode = c['i'] % 4
    src = None
    if c['src']:
        f = font(21); w = int(f.getlength(c['src']))+28; src = Image.new('RGBA', (w, 34), (0, 0, 0, 0)); d = ImageDraw.Draw(src); d.rounded_rectangle([0, 0, w-1, 33], 8, fill=(15, 17, 23, 205)); d.text((14, 4), c['src'], font=f, fill='#E6E9F0')
    tag = None
    if c['new']:
        f = font(34, 'BlackHanSans'); w = int(f.getlength(c['title']))+44; tag = Image.new('RGBA', (w, 58), (0, 0, 0, 0)); d = ImageDraw.Draw(tag); d.rounded_rectangle([0, 0, w-1, 57], 10, fill=R_); d.text((22, 9), c['title'], font=f, fill=WH)
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{WW}x{HH}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE)
    for k in range(N):
        t = k/FPS; ci = max(j for j in range(len(cs)) if st[j] <= k); ck = k-st[ci]
        if ims:
            im = ims[(k//4) % len(ims)] if k < N-4 else ims[0]; u = k/N
            z = {0: 1+.07*u, 1: 1.08-.07*u, 2: 1.05, 3: 1+.05*u}[mode]; ox = {2: (-.02+.04*u)}.get(mode, 0); oy = 0
            if ci % 2: z += .13; oy = -.03
            z += .16*(1-ease(k/6))
            dx = dy = 0
            if shout and ck < 9: dx, dy = rnd.uniform(-9, 9)*(1-ck/9), rnd.uniform(-7, 7)*(1-ck/9); z += .03
            w, h = WW/z, HH/z; x = min(WW-w, max(0, (WW-w)/2+ox*WW+dx)); y = min(HH-h, max(0, (HH-h)/2+oy*HH+dy)); im = im.resize((WW, HH), Image.BILINEAR, box=(x, y, x+w, y+h))
        else:
            im = bgburst('#22304F', '#2C3D63', t)
        d = ImageDraw.Draw(im)
        if c['i'] in MG.FULL: im = MG.FULL[c['i']](t, N/FPS); d = ImageDraw.Draw(im)
        if shout and ims and ck < 8:
            for _ in range(26):
                a = rnd.uniform(0, math.tau); r0 = rnd.uniform(430, 560); wd = rnd.uniform(.004, .012)
                d.polygon([(640+r0*1.25*math.cos(a), 330+r0*.8*math.sin(a)), (640+1100*math.cos(a-wd), 330+1100*math.sin(a-wd)), (640+1100*math.cos(a+wd), 330+1100*math.sin(a+wd))], fill=WH)
        if c['i'] in MG.OVER: MG.OVER[c['i']](im, t, N/FPS)
        if c['i'] in FX:
            s, x, y, col, at = FX[c['i']]; q = t-at*N/FPS
            if q >= 0: tc(im, s, 96, x, y, col, pop=1.9-.9*ease(q/.16), rot=6, stroke=10)
        if src: q = ease((t-.15)/.3); im.paste(src, (int(WW/2-src.width/2), int(594+40*(1-q))), src) if q > .05 else None
        l = lays[ci]; s = min(1, 1200/l.width); put(im, l, 640, 664, s*(1 if ck >= 4 else (.72, 1.1, 1.05, 1)[int(ck)]))
        if tag and t < 1.9: q = ease(t/.3)*(1-ease((t-1.6)/.3)); im.paste(tag, (int(-tag.width+(tag.width+34)*q), 34), tag)
        if c['new'] and c['i'] > 1 and k < 9:
            ca, cb = PAL[c['sec'] % len(PAL)]; u = k/9; d = ImageDraw.Draw(im)
            for j, col in enumerate((ca, cb, K)): x = -500+2500*(u*1.15-.0)+j*-230; d.polygon([(x, 0), (x+2400, 0), (x+2200, HH), (x-200, HH)], fill=col) if j < 2 or True and x < WW+300 else None
        pr.stdin.write(im.convert('RGB').tobytes())
    pr.stdin.close(); pr.wait(); return out

# ---------------------------------------------------------------- 소리
def env(n, a=.005, r=.15): t = np.arange(n)/SR; return np.minimum(1, t/a)*np.exp(-t/r)
def tone(f, d, r=.15, w='sin'): n = int(d*SR); t = np.arange(n)/SR; x = np.sin(2*np.pi*f*t); x = np.sign(x)*.4 if w == 'sq' else x; return x*env(n, r=r)
def noise(d, r=.05, seed=0): n = int(d*SR); return np.random.default_rng(seed).normal(0, 1, n)*env(n, .001, r)
def pop(): n = int(.07*SR); t = np.arange(n)/SR; return np.sin(2*np.pi*(500*t+3200*t*t))*env(n, r=.025)
def thud(): n = int(.35*SR); t = np.arange(n)/SR; return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*30))))*env(n, r=.1)*1.3
def whoosh(): n = int(.4*SR); x = np.convolve(np.random.default_rng(1).normal(0, 1, n), np.ones(24)/24, 'same'); return x*np.sin(np.pi*np.arange(n)/n)**2*2
def clap(s=0): return (noise(.09, .018, s)+np.pad(noise(.08, .03, s+1), (int(.01*SR), 0))[:int(.09*SR)])*.5
def ding(): a = np.zeros(int(.7*SR)); p = tone(1318, .6, .2); q = tone(1760, .5, .2); o = int(.09*SR); a[:len(p)] += p; a[o:o+len(q)] += q; return a
def alarm(): return np.concatenate([np.concatenate([tone(1050, .09, .2, 'sq'), np.zeros(int(.05*SR))]) for _ in range(6)])
def music(T):
    out = np.zeros(int(T*SR)+SR); beat = 60/112; roots = [130.8, 110, 146.8, 98]; pat = [0, 7, 12, 7, 3, 7, 12, 15]; rg = random.Random(4); i = 0
    while i*beat/2 < T:
        t0 = int(i*beat/2*SR); r = roots[(i//16) % 4]
        def add(x, g, o=0): out[t0+o:t0+o+len(x)] += x[:max(0, len(out)-t0-o)]*g
        if i % 4 == 0: add(tone(r/2*(1 if i % 8 == 0 else 1.5), .35, .14), .5)
        if i % 2 == 1 or rg.random() < .5: add(tone(r*2*2**(pat[i % 8]/12), .22, .07), .16)
        add(noise(.03, .008, i), .05 if i % 2 else .025); i += 1
    return out[:int(T*SR)]
def audio(P, path, MG):
    T = sum(c['n'] for c in P)/FPS; x = np.zeros(int(T*SR)+SR*2); hasv = any(c['v'] for c in P); x[:int(T*SR)] += music(T)*(.16 if hasv else .3); t = 0
    def add(s, at, g): i = int(at*SR); n = min(len(s), len(x)-i); x[i:i+n] += s[:n]*g
    for c in P:
        D = c['n']/FPS; cs = chunks(c['t']); tot = sum(len(q)+2 for q in cs); a = t
        for j, q in enumerate(cs):
            add(thud() if '!' in q else pop(), a, .5 if '!' in q else .16); a += (len(q)+2)/tot*D
        if c['new']: add(whoosh(), max(0, t-.1), .5)
        if c['who'] == '알람': add(alarm(), t, .16)
        if c['i'] in MG.CLAP:
            k = 0
            while k*.17 < D-.1: add(clap(k), t+k*.17, .35); k += 1
        if c['i'] in MG.DING: add(ding(), t+.1, .22)
        for s in MG.HITS.get(c['i'], ()): add(thud(), t+s*D, .6)
        if c['v']:
            with wave.open(c['v']) as w: y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768; y = y.reshape(-1, w.getnchannels()).mean(1); sr = w.getframerate()
            y = np.interp(np.arange(0, len(y), sr/SR), np.arange(len(y)), y); add(y, t+.05, 1)
        t += D
    x = np.tanh(x[:int(T*SR)]*1.1); x = (x/np.abs(x).max()*.85*32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())

if __name__ == '__main__':
    ep, folder, out = sys.argv[1:4]; m, P = plan(ep, sys.argv[4] if len(sys.argv) > 4 else None); MG = importlib.import_module(f'ep{ep}_mg'); tmp = tempfile.mkdtemp()
    only = os.environ.get('ONLY'); P = [c for c in P if not only or c['i'] in [int(v) for v in only.split(',')]]
    for c in P: assert c['i'] in MG.FULL or os.path.exists(f"{folder}/{c['i']:03d}_1.png"), ('컷 없음', c['i'])
    with ProcessPoolExecutor(int(os.environ.get('NP', '4'))) as ex: seg = list(ex.map(frames, [(ep, c, folder, f"{tmp}/{c['i']:03d}.mp4", MG.FX, MG.HL) for c in P]))
    open(f'{tmp}/l.txt', 'w').writelines(f"file '{s}'\n" for s in seg); audio(P, f'{tmp}/a.wav', MG)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-i', f'{tmp}/a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', out], check=True)
    print(out, round(sum(c['n'] for c in P)/FPS, 1), 's')
