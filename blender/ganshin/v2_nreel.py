"""내레이션판 합성.  EP=1 python v2_nreel.py <그림폴더> <출력.mp4> [목소리]
그림폴더: 001_000.jpg … 프레임, 또는 001.mp4 … 컷 영상. 목소리: 통째로 녹음한 파일 하나(wav mp3 m4a), 또는 줄마다 001.wav 가 든 폴더.
목소리가 있으면 그 길이로 컷과 자막이 맞춰지고, 없으면 작게 웅얼거리는 임시 소리가 들어간다."""
import sys, os, importlib
from v2_reel import *
EP = os.environ.get('EP', '1'); Q = importlib.import_module('v2_narr' + ('' if EP == '1' else EP))
I = json.load(open(f'{HERE}/../../ganshin/v2/ep{EP}_narr_move.json')); N = Q.N
BIGN = {'lever_': -.28, 'stamp_': .8, 'fly': 1.35, 'storage_wide': .9, 'hand_pen': 2.2, 'booth_boom': .5, 'note_help': -.55}
HL = '''반품당했습니다 계획표한테요 접니다 주인 멈췄대요 울렸다가 맞았다고 골거든요 침이고요 등록하러 매일 빨래 불만이 갓생이죠 정상 저네요 5억이 방지 재워요 철컥 못하는 잘하는 잘함 망할 겁 불량 하나뿐이래요 일곱 똑같아요 저였던 하루면 하루요 도망쳤습니다 위로요 도망가는 뒷문으로 화요일입니다 화요일이에요 먼지 내일부터 저였어요 미래를 살고 콘센트에 안목이 소원이잖아 작아져요 너희가 직접 준다 별로라고 하나만 누르기 정하면 어디서 착 칸만 보내기 난리가 내일 눌렀습니다 날아갑니다 조용하네요 답장 안 발생 터졌습니다 다시 끝이냐고 퇴근하세요 퇴근이 채워졌습니다 윤년도 그대로예요 시작은 칸 누르세요 취소됐습니다 쿵 소파가요 눕는답니다'''.split()
HL = getattr(Q, 'HL', HL)
import unicodedata
plain = lambda s: ''.join(c if '가' <= c <= '힣' else unicodedata.normalize('NFD', c)[0] for c in s)      # 글꼴에 없는 악센트 글자
def hot(c):
    """이 조각에서 노란색으로 칠할 말(딱 맞는 것만, 둘까지)."""
    return [w for w in c.split(' ') if w.strip('.,?!') in HL][:2]
def wav(v, k):
    f = f'{v}/{k+1:03d}.wav' if v else ''
    if not f or not os.path.exists(f): return None
    with wave.open(f) as w: y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, w.getnchannels()).mean(1)/32768; r = w.getframerate()
    return np.interp(np.arange(0, len(y), r/SR), np.arange(len(y)), y)
def seg(j):
    k, folder, out, n, sp = j; name, line, src = N[k]; fs = sorted(f for f in glob.glob(f'{folder}/{k+1:03d}_*.jpg') if 'part' not in f); m = I[k]; z = Q.spans(line, sp) if line else []; cs = [b for _, b in z]; st = [a+Q.LEAD.get(name, 0) for a, _ in z]
    lays = [textlayer(c, 66 if len(c) < 13 else 58, hot(c)) for c in cs]; tag = None; L = n/24; big = BIGN.get(name) if EP == '1' else None; big = None if big is None else (big/m['sp'] if big > 0 else m['D']+big)*L/m['D']
    if EP != '1': b_ = [t for t, c in m['sfx'] if c == 'B']; big = b_[0]*L/m['D'] if b_ else None
    if src: s = '출처 | '+plain(src); f = font(20); w = int(f.getlength(s))+26; tag = Image.new('RGBA', (w, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(tag); d.rounded_rectangle([0, 0, w-1, 31], 8, fill=(15, 17, 23, 200)); d.text((13, 4), s, font=f, fill='#E6E9F0')
    g = getattr(Q, 'LIFT', 1); lut = None
    if g < 1:      # 컷마다 밝기를 한 번만 재서(깜빡임 방지) 어두우면 밝힌다
        l = np.mean([np.asarray(Image.open(fs[int(q*(len(fs)-1))]).convert('L').resize((64, 36))).mean() for q in (.2, .5, .8)]); g = 1-(1-g)*min(1, max(0, (90-l)/30)); lut = [round(255*(i/255)**g) for i in range(256)]*3
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W2}x{H2}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE); last = None
    for q in range(n):
        i = min(len(fs)-1, int(q/n*len(fs)))
        if last != i: base = Image.open(fs[i]).convert('RGB').resize((W2, H2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 70, 2)); base = base.point(lut) if lut else base; last = i
        im = base.copy(); t = q/24
        if big is not None:
            h = t-big
            if 0 <= h < .16: im = Image.blend(im, Image.new('RGB', im.size, 'white'), .8*(1-h/.16))
            if 0 <= h < .5: speed(im, q//2, 1-h/.5)
        if EP == '1' and name in ('run', 'tunnel'): speed(im, q//2, .55)
        if tag: im.paste(tag, (W2-tag.width-18, 16), tag)
        if cs and t >= st[0]: c = max(z for z in range(len(cs)) if st[z] <= t); u = (t-st[c])/.14; put(im, lays[c], 640, 640, min(1, 1220/lays[c].width)*(1 if u >= 1 else .75+.25*back(u)))
        pr.stdin.write(im.tobytes())
    pr.stdin.close(); pr.wait(); return out
def unpack(folder, tmp):
    """컷 영상(001.mp4)으로 받았으면 프레임으로 푼다."""
    c = sorted(glob.glob(f'{folder}/???.mp4'))
    if not c: return folder
    miss = [k+1 for k in range(len(N)) if not os.path.exists(f'{folder}/{k+1:03d}.mp4')]
    if miss: sys.exit(f'아직 안 뽑은 그림이 {len(miss)}컷 있습니다 (번호 {miss[0]}~{miss[-1]}). 그림_뽑기.command 를 먼저 실행하세요.')
    d = f'{tmp}/fr'; os.makedirs(d)
    for f in c: subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-start_number', '0', '-q:v', '2', f'{d}/{os.path.basename(f)[:3]}_%03d.jpg'], check=True)
    return d
def make(folder, out, v=None, only=None):
    if v: import voice_split; v = voice_split.prepare(v, [(k+1, q[1], Q.speech(q[1])) for k, q in enumerate(N) if q[1]])
    ids = only or list(range(len(N))); tmp = tempfile.mkdtemp(); folder = unpack(folder, tmp); V = {k: wav(v, k) for k in ids}; D = {}
    for k in ids: lead = Q.LEAD.get(N[k][0], 0); D[k] = round((lead+len(V[k])/SR+.1+Q.TAIL.get(N[k][0], 0) if V[k] is not None else max(I[k]['D'], lead+Q.speech(N[k][1])+.25 if lead else 0))*24)
    SPK = {k: (len(V[k])/SR if V[k] is not None else Q.speech(N[k][1])) for k in ids}
    with ProcessPoolExecutor(4) as ex: s = list(ex.map(seg, [(k, folder, f'{tmp}/{k:03d}.mp4', D[k], SPK[k]) for k in ids]))
    T = sum(D.values())/24; x = np.zeros(int(T*SR)+SR*3); mu = music(T)*(.2 if not v else .13); t = 0
    def add(y, at, g): a = max(0, int(at*SR)); n = min(len(y), len(x)-a); x[a:a+n] += y[:n]*g
    srt = []; f_ = lambda a: f'{int(a//3600):02d}:{int(a//60)%60:02d}:{int(a)%60:02d},{int(a*1000)%1000:03d}'
    for k in ids:
        d = D[k]/24; m = I[k]; name, line, _ = N[k]
        if name in ('silence', 'hand_pen', 'look', 'future_plan', 'h7', 'wait_', 'bot_ah', 'baby_end', 'pair', 'j11'): mu[int(t*SR):int((t+d)*SR)] *= .15
        for at, c in m['sfx']: y, g = SN[c]; add(y(), t+at*d/m['D'], g)
        if line:
            t += Q.LEAD.get(name, 0)
            if V[k] is not None: add(V[k], t, 1)
            else: add(babble(line, 165, SPK[k]*.95, k), t, .1)
            z = Q.spans(line, SPK[k])
            for j_, (a, c) in enumerate(z): b = t+(z[j_+1][0] if j_+1 < len(z) else SPK[k]); a += t; srt.append(f'{len(srt)+1}\n{f_(a)} --> {f_(b)}\n{c}\n')
            t -= Q.LEAD.get(name, 0)
        t += d
    x = x[:int(T*SR)]; x[:len(mu)] += mu[:len(x)]; x = np.tanh(x); x = (x/np.abs(x).max()*.85*32767).astype(np.int16)
    with wave.open(f'{tmp}/a.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
    open(f'{tmp}/l.txt', 'w').writelines(f"file '{q}'\n" for q in s); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-i', f'{tmp}/a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', out], check=True); open(out[:-4]+'.srt', 'w').write('\n'.join(srt)); print(out, f'{int(T//60)}:{T%60:04.1f}')
if __name__ == '__main__': o = os.environ.get('ONLY'); make(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None, [int(q)-1 for q in o.split(',')] if o else None)
