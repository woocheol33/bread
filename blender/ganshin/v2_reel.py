"""1편 v2 합성: 프레임 + 말하는 시각에 맞춘 자막 + 이름표 + 출처 + 효과음 + 음악.
  python v2_reel.py <프레임폴더> <출력.mp4> [음성폴더]     음성폴더에 001.wav(컷 번호) 가 있으면 그 목소리를, 없으면 웅얼웅얼 소리를 넣는다."""
import sys, os, glob, json, subprocess, tempfile, wave, re
from concurrent.futures import ProcessPoolExecutor
from comp import *
from PIL import ImageFilter
B = json.load(open(f'{HERE}/../../ganshin/v2/ep1_board.json')); I = json.load(open(f'{HERE}/../../ganshin/v2/ep1_move.json')); A = 12
W2, H2 = 1280, 720
COL = {'A': ('AI님', '#9BE4FF', 205), '계획표': ('계획표', '#FFB3A8', 330), '다이어리': ('다이어리', '#F0A8C0', 290), '회원권': ('회원권', '#FFD24A', 250), '러닝머신': ('러닝머신', '#BFE8D4', 150), '알람시계': ('알람시계', '#FF9C90', 430), '간신': ('간신', '#FFFFFF', 170), '경비원': ('경비원', '#9DB8FF', 360), '소파': ('소파', '#8FB8FF', 105), '동생': ('미래 다이어리', '#D9C0C8', 350), '미래 계획표': ('미래 계획표', '#D9D2C0', 190), '미래 상자': ('5년 뒤 간신', '#C9D6EE', 135), '전부': ('전부', '#FFFFFF', 300)}
HL = ('주인이요', '검사', '등록하러요', '널어요', '매일', '정상이네요', '취침', '망신', '재운', '하면', '잘해', '잘함', '하루면', '하루요', '도망가요', '뛴다', '뛰는', '동생이', '먼지', '내일부터', '고쳐', '꿈이에요', '딱', '하나만요', '한', '칸이면', '칸이에요', '퇴근이', '퇴근하세요', '무서운데도', '안', '누워요')
def src_short(s): s = re.split(r'[.。](?=\s)|,\s*(?=미루)', s)[0]; return s.replace('·', '|')
def seg(j):
    i, folder, out = j; x = B[i-1]; m = I[str(i)]; fs = sorted(f for f in glob.glob(f'{folder}/{i:03d}_*.jpg') if 'part' not in f); n = max(6, round(x['sec']*A))*2; cs = chunks(x['line']) if x['line'] else []; tot = sum(len(c)+2 for c in cs); st, t = [], m['a']
    for c in cs: st.append(t); t += (len(c)+2)/tot*(m['z']-m['a'])
    who = COL.get(x['who']); lays = [textlayer(c, 60 if len(c) < 18 else 50, HL) for c in cs]; nm = tag = None
    if who: f = font(25); w = int(f.getlength(who[0]))+30; nm = Image.new('RGBA', (w, 38), (0, 0, 0, 0)); d = ImageDraw.Draw(nm); d.rounded_rectangle([0, 0, w-1, 37], 12, fill=who[1]); d.text((15, 4), who[0], font=f, fill='#17181C')
    if x['src']: s = src_short(x['src']); s = '출처 | '+s.replace('원문 | ', ''); f = font(20); w = int(f.getlength(s))+26; tag = Image.new('RGBA', (w, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(tag); d.rounded_rectangle([0, 0, w-1, 31], 8, fill=(15, 17, 23, 200)); d.text((13, 4), s, font=f, fill='#E6E9F0')
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W2}x{H2}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE); last = None
    for k in range(n):
        q = min(len(fs)-1, int(k/n*len(fs)))
        if last != q: base = Image.open(fs[q]).convert('RGB').resize((W2, H2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 70, 2)); last = q
        im = base.copy(); t = k/24
        if tag: im.paste(tag, (W2-tag.width-18, 16), tag)
        if cs and t >= st[0]:
            c = max(q for q in range(len(cs)) if st[q] <= t); u = (t-st[c])/.16; s = min(1, 1220/lays[c].width)*(1 if u >= 1 else .75+.25*back(u)); put(im, lays[c], 640, 652, s); im.paste(nm, (640-nm.width//2, 566), nm)
        pr.stdin.write(im.tobytes())
    pr.stdin.close(); pr.wait(); return out
def snore(): n = int(.6*SR); t = np.arange(n)/SR; return np.sign(np.sin(2*np.pi*(62+14*np.sin(t*9))*t))*np.sin(np.pi*t/.6)**2*.5
def boom(): n = int(.8*SR); t = np.arange(n)/SR; return np.sin(2*np.pi*(38*t+5*(1-np.exp(-t*14))))*env(n, r=.3)*1.5
def pokp(): n = int(.12*SR); t = np.arange(n)/SR; return np.sin(2*np.pi*(300*t+4500*t*t))*env(n, r=.05)
SN = {'t': (thud, .6), 'w': (whoosh, .5), 'p': (pop, .3), 'd': (ding, .2), 'n': (snore, .3), 'B': (boom, .7), 'P': (pokp, .5), 'A': (lambda: alarm(), .11), 'r': (lambda: noise(.12, .05, 3), .09), 'c': (lambda: noise(.03, .006, 1), .6)}
def babble(line, f, d, seed):
    """글자마다 짧은 소리 하나. 진짜 목소리가 오기 전까지 말하는 느낌만 준다."""
    L = [c for c in line if c.isalnum()]; out = np.zeros(int(d*SR)+SR//5); g = random.Random(seed); up = line.rstrip().endswith('?')
    for k, c in enumerate(L):
        u = k/max(1, len(L)-1); p = f*(1+.12*g.uniform(-1, 1)+(.28*max(0, u-.7)/.3 if up else -.1*u)); n = int(.085*SR); t = np.arange(n)/SR; v = (np.sin(2*np.pi*p*t)+.45*np.sin(4*np.pi*p*t)+.25*np.sin(6*np.pi*p*t))*np.sin(np.pi*t/.085)**.6; a = int(k*d/len(L)*SR); out[a:a+n] += v*.5
    return out
def make(folder, out, v=None, only=None):
    ids = only or list(range(1, len(B)+1)); tmp = tempfile.mkdtemp()
    with ProcessPoolExecutor(4) as ex: s = list(ex.map(seg, [(i, folder, f'{tmp}/{i:03d}.mp4') for i in ids]))
    D = [max(6, round(B[i-1]['sec']*A))/A for i in ids]; T = sum(D); x = np.zeros(int(T*SR)+SR*3); mu = music(T)*.2; QUIET = (58, 89, 108)
    def add(y, at, g): a = int(at*SR); n = min(len(y), len(x)-a); x[a:a+n] += y[:n]*g
    t = 0
    for i, d in zip(ids, D):
        m = I[str(i)]; b = B[i-1]
        if i in QUIET: mu[int(t*SR):int((t+d)*SR)] *= .12
        for at, k in m['sfx']: y, g = SN[k]; add(y(), t+at, g)
        if b['line']:
            f = f'{v}/{i:03d}.wav' if v else ''
            if f and os.path.exists(f):
                with wave.open(f) as w: y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, w.getnchannels()).mean(1)/32768; r = w.getframerate(); add(np.interp(np.arange(0, len(y), r/SR), np.arange(len(y)), y), t+m['a'], 1)
            else: add(babble(b['line'], COL[b['who']][2], (m['z']-m['a'])*.92, i), t+m['a'], .2)
        t += d
    x = x[:int(T*SR)]; x[:len(mu)] += mu[:len(x)]; x = np.tanh(x); x = (x/np.abs(x).max()*.85*32767).astype(np.int16)
    with wave.open(f'{tmp}/a.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
    open(f'{tmp}/l.txt', 'w').writelines(f"file '{q}'\n" for q in s); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-i', f'{tmp}/a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', out], check=True); print(out, round(T, 1), '초')
if __name__ == '__main__':
    o = os.environ.get('ONLY'); make(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None, [int(q) for q in o.split(',')] if o else None)
