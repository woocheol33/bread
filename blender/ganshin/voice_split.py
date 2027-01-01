"""통째로 녹음한 내레이션 하나를 대본 줄마다 자른다. 말 사이 쉬는 곳을 찾고, 대본 글자 수로 계산한 길이와 제일 잘 맞는 곳에서 끊는다."""
import os, glob, subprocess, tempfile, wave, sys
import numpy as np
SR = 44100
def load(f):
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(p, np.int16).astype(float)/32768
def save(x, f):
    with wave.open(f, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1)*32767).astype(np.int16).tobytes())
def loud(x, h=.01):
    n = int(h*SR); m = len(x)//n; e = np.sqrt((x[:m*n].reshape(m, n)**2).mean(1)+1e-12); return 20*np.log10(e)
def trim(x, pad=.04):
    e = loud(x); on = np.where(e > max(e.max()-38, -55))[0]
    return x if not len(on) else x[max(0, int((on[0]*.01-pad)*SR)):int((on[-1]*.01+.01+pad)*SR)]
def split(x, exp):
    """exp: 줄마다 예상 길이(초). 돌려주는 값: 줄마다 소리 조각."""
    x = trim(x); e = loud(x); q = e < max(np.percentile(e, 95)-30, -52); gaps = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if j-i >= 8: gaps.append(((i+j)/2*.01, (j-i)*.01))
            i = j
        else: i += 1
    T = len(x)/SR; K = len(exp); pts = [(0, 1)]+gaps+[(T, 1)]; M = len(pts)
    if M < K+1: raise SystemExit(f'쉬는 곳이 모자랍니다: 줄 {K}개인데 쉬는 곳이 {M-2}곳뿐입니다. 줄마다 짧게 쉬어서 다시 녹음하거나, 줄마다 따로 저장한 파일을 폴더에 넣어 주세요.')
    sc = (T-sum(sorted((g[1] for g in gaps), reverse=True)[:K-1])*.8)/sum(exp); INF = 1e18; cost = np.full((K+1, M), INF); back = np.zeros((K+1, M), int); cost[0][0] = 0; P = np.array([p[0] for p in pts]); G = np.array([p[1] for p in pts])
    for k in range(1, K+1):
        w = exp[k-1]*sc
        for m in range(k, M-(K-k)):
            d = P[m]-P[:m]-(G[m]+np.r_[0, G[1:m]])/2*(1 if m < M-1 else .5); c = cost[k-1][:m]+((d-w)/(.28*w+.25))**2; b = int(c.argmin()); cost[k][m] = c[b]-min(G[m], .9)*4*(m < M-1); back[k][m] = b
    cut = [M-1]
    for k in range(K, 0, -1): cut.append(back[k][cut[-1]])
    cut = cut[::-1]; return [trim(x[int(P[a]*SR):int(P[b]*SR)]) for a, b in zip(cut, cut[1:])]
def prepare(src, lines):
    """src 가 폴더면 줄 파일을 맞춰 이름 붙이고, 파일 하나면 자른다. 001.wav … 가 든 폴더를 돌려준다."""
    d = tempfile.mkdtemp(); ids = [i for i, _, _ in lines]
    if os.path.isdir(src):
        fs = sorted(f for f in glob.glob(src+'/*') if f.lower().endswith(('.wav', '.mp3', '.m4a', '.aac', '.flac', '.ogg')))
        if len(fs) != 1:
            num = {int(os.path.basename(f)[:3]): f for f in fs if os.path.basename(f)[:3].isdigit()}
            if set(ids) <= set(num): pair = [(i, num[i]) for i in ids]
            elif len(fs) == len(ids): pair = list(zip(ids, fs))
            else: raise SystemExit(f'음성 파일이 {len(fs)}개인데 대사는 {len(ids)}줄입니다. 파일 하나로 합치거나 줄 수를 맞춰 주세요.')
            for i, f in pair: save(trim(load(f)), f'{d}/{i:03d}.wav')
            return d
        src = fs[0]
    x = load(src); x = x/max(1e-6, np.abs(x).max())*.9; parts = split(x, [w for _, _, w in lines])
    bad = [(i, t, round(len(p)/SR, 1)) for (i, t, w), p in zip(lines, parts) if not .45 < len(p)/SR/w/(sum(map(len, parts))/SR/sum(w for _, _, w in lines)) < 2.0]
    for (i, _, _), p in zip(lines, parts): save(p, f'{d}/{i:03d}.wav')
    print(f'음성 {len(x)/SR:.0f}초를 {len(parts)}줄로 나눴습니다.'); [print('  길이가 예상과 많이 다른 줄:', *b) for b in bad]; return d
