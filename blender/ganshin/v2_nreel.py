"""내레이션판 합성.  python v2_nreel.py <프레임폴더> <출력.mp4> [목소리폴더]
목소리폴더에 001.wav(대본 줄 번호)를 넣으면 그 길이로 컷이 늘거나 줄며 맞춰진다. 없으면 작게 웅얼거리는 임시 소리."""
import sys
from v2_reel import *
import v2_narr as Q
I = json.load(open(f'{HERE}/../../ganshin/v2/ep1_narr_move.json')); N = Q.N
BIGN = {'lever_': -.28, 'stamp_': .8, 'fly': 1.35, 'storage_wide': .9, 'hand_pen': 2.2, 'booth_boom': .5, 'note_help': -.55}
HL = ('반품당했습니다', '계획표한테요', '접니다', '주인', '멈췄대요', '맞았다고', '코를', '침이고요', '등록하러', '빨래', '불만이', '갓생이죠', '정상', '저네요', '망신', '방지', '재워요', '철컥', '진짜', '못하는', '하면', '잘하는', '잘함', '망할', '불량', '아님', '겁', '많음', '재고가', '똑같아요', '저였던', '하루면', '하루요', '도망쳤습니다', '러닝머신', '뒷문으로', '화요일입니다', '화요일이에요', '먼지', '내일부터', '저였어요', '가기', '싫은', '살고', '싶은', '콘센트에', '안목이', '기상', '건조기로', '작아져요', '직접', '보여', '준다', '별로라고', '딱', '하나만', '언제', '어디서', '착', '메일', '눌렀습니다', '날아갑니다', '띠링', '안', '다시', '보냈습니다', '봤어', '끝이냐고', '퇴근하세요', '퇴근이', '채워졌습니다', '윤년도', '그대로예요', '시작은', '누르세요', '취소됐습니다', '소파가요', '눕는답니다')
def wav(v, k):
    f = f'{v}/{k+1:03d}.wav' if v else ''
    if not f or not os.path.exists(f): return None
    with wave.open(f) as w: y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, w.getnchannels()).mean(1)/32768; r = w.getframerate()
    return np.interp(np.arange(0, len(y), r/SR), np.arange(len(y)), y)
def seg(j):
    k, folder, out, n, sp = j; name, line, src = N[k]; fs = sorted(f for f in glob.glob(f'{folder}/{k+1:03d}_*.jpg') if 'part' not in f); m = I[k]; cs = chunks(line) if line else []; tot = sum(len(c)+2 for c in cs); st, t = [], 0
    for c in cs: st.append(t); t += (len(c)+2)/tot*sp
    lays = [textlayer(c, 60 if len(c) < 18 else 52, HL) for c in cs]; tag = None; L = n/24; big = BIGN.get(name); big = None if big is None else (big/m['sp'] if big > 0 else m['D']+big)*L/m['D']
    if src: s = '출처 | '+src; f = font(20); w = int(f.getlength(s))+26; tag = Image.new('RGBA', (w, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(tag); d.rounded_rectangle([0, 0, w-1, 31], 8, fill=(15, 17, 23, 200)); d.text((13, 4), s, font=f, fill='#E6E9F0')
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W2}x{H2}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE); last = None
    for q in range(n):
        i = min(len(fs)-1, int(q/n*len(fs)))
        if last != i: base = Image.open(fs[i]).convert('RGB').resize((W2, H2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 70, 2)); last = i
        im = base.copy(); t = q/24
        if big is not None:
            h = t-big
            if 0 <= h < .16: im = Image.blend(im, Image.new('RGB', im.size, 'white'), .8*(1-h/.16))
            if 0 <= h < .5: speed(im, q//2, 1-h/.5)
        if name in ('run', 'tunnel'): speed(im, q//2, .55)
        if tag: im.paste(tag, (W2-tag.width-18, 16), tag)
        if cs: c = max(z for z in range(len(cs)) if st[z] <= t); u = (t-st[c])/.14; put(im, lays[c], 640, 640, min(1, 1220/lays[c].width)*(1 if u >= 1 else .75+.25*back(u)))
        pr.stdin.write(im.tobytes())
    pr.stdin.close(); pr.wait(); return out
def make(folder, out, v=None, only=None):
    ids = only or list(range(len(N))); tmp = tempfile.mkdtemp(); V = {k: wav(v, k) for k in ids}; D = {}
    for k in ids: D[k] = round((len(V[k])/SR+.1+Q.TAIL.get(N[k][0], 0) if V[k] is not None else I[k]['D'])*24)
    SPK = {k: (len(V[k])/SR if V[k] is not None else Q.speech(N[k][1])) for k in ids}
    with ProcessPoolExecutor(4) as ex: s = list(ex.map(seg, [(k, folder, f'{tmp}/{k:03d}.mp4', D[k], SPK[k]) for k in ids]))
    T = sum(D.values())/24; x = np.zeros(int(T*SR)+SR*3); mu = music(T)*(.2 if not v else .13); t = 0
    def add(y, at, g): a = max(0, int(at*SR)); n = min(len(y), len(x)-a); x[a:a+n] += y[:n]*g
    srt = []; f_ = lambda a: f'{int(a//3600):02d}:{int(a//60)%60:02d}:{int(a)%60:02d},{int(a*1000)%1000:03d}'
    for k in ids:
        d = D[k]/24; m = I[k]; name, line, _ = N[k]
        if name in ('silence', 'hand_pen', 'look', 'future_plan'): mu[int(t*SR):int((t+d)*SR)] *= .15
        for at, c in m['sfx']: y, g = SN[c]; add(y(), t+at*d/m['D'], g)
        if line:
            if V[k] is not None: add(V[k], t, 1)
            else: add(babble(line, 165, SPK[k]*.95, k), t, .1)
            cs = chunks(line); tot = sum(len(c)+2 for c in cs); a = t
            for c in cs: b = a+(len(c)+2)/tot*SPK[k]; srt.append(f'{len(srt)+1}\n{f_(a)} --> {f_(b)}\n{c}\n'); a = b
        t += d
    x = x[:int(T*SR)]; x[:len(mu)] += mu[:len(x)]; x = np.tanh(x); x = (x/np.abs(x).max()*.85*32767).astype(np.int16)
    with wave.open(f'{tmp}/a.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
    open(f'{tmp}/l.txt', 'w').writelines(f"file '{q}'\n" for q in s); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-i', f'{tmp}/a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', out], check=True); open(out[:-4]+'.srt', 'w').write('\n'.join(srt)); print(out, f'{int(T//60)}:{T%60:04.1f}')
if __name__ == '__main__': o = os.environ.get('ONLY'); make(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None, [int(q)-1 for q in o.split(',')] if o else None)
