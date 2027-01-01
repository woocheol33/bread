"""내 컴퓨터에서 그림 뽑기.  python render_local.py <편> <편 폴더> [hq]
없는 컷만 뽑아 <편 폴더>/컷/001.mp4 … 로 넣는다. 중간에 꺼도 다음에 이어서 한다.
hq: 모든 컷을 1280x720 원래 크기로 다시 뽑는다(기본은 960x540 을 키운 것). NP=동시에 돌릴 개수, ONLY=3,40 은 그 컷만."""
import sys, os, glob, shutil, subprocess, importlib, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); ep, home = sys.argv[1], os.path.abspath(sys.argv[2]); hq = 'hq' in sys.argv[3:]
m = importlib.import_module('v2_narr'+('' if ep == '1' else ep)); n = len(m.N); need = {k+1: round(m.dur(k)*12) for k in range(n)}
final = f'{home}/컷'; cuts = f'{home}/컷_고화질' if hq else final; fr = f'{home}/그림_작업중'+('_고화질' if hq else ''); w, h, spp = (1280, 720, 8) if hq else (960, 540, 4)
os.makedirs(cuts, exist_ok=True); os.makedirs(fr, exist_ok=True); only = os.environ.get('ONLY'); ids = [int(v) for v in only.split(',')] if only else list(range(1, n+1)); missing = lambda: [i for i in ids if not os.path.exists(f'{cuts}/{i:03d}.mp4')]
def encode():
    """프레임이 다 나온 컷을 영상으로 바꾸고 프레임을 지운다."""
    for i in missing():
        f = [x for x in glob.glob(f'{fr}/{i:03d}_???.jpg')]
        if len(f) < need[i]: continue
        t = f'{cuts}/{i:03d}.tmp.mp4'; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '12', '-i', f'{fr}/{i:03d}_%03d.jpg', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', t], check=True); os.replace(t, f'{cuts}/{i:03d}.mp4')
        for x in f: os.remove(x)
todo = missing(); print(f'{ep}편: 뽑을 컷 {len(todo)}개 / 전체 {n}개', flush=True)
if todo:
    cpu = os.cpu_count() or 4; NP = int(os.environ.get('NP', max(1, min(3, cpu//3)))); NP = min(NP, len(todo)); env = {**os.environ, 'GT': str(max(1, (cpu-1)//NP)), 'ONLY': ','.join(map(str, todo))}; total = sum(need[i] for i in todo)
    log = open(f'{fr}/기록.txt', 'a'); P = [subprocess.Popen([sys.executable, 'v2_go'+('' if ep == '1' else ep)+'.py', 'draw', fr, f'{i}/{NP}', str(w), str(h), str(spp)], cwd=H, env=env, stdout=log, stderr=log) for i in range(NP)]
    have = lambda: sum(min(need[i], len(glob.glob(f'{fr}/{i:03d}_???.jpg'))) if not os.path.exists(f'{cuts}/{i:03d}.mp4') else need[i] for i in todo); t0, a = time.time(), have()
    try:
        while any(p.poll() is None for p in P):
            time.sleep(10); encode(); b = have(); r = (b-a)/(time.time()-t0); print(f'  {b}/{total}장'+(f', 남은 시간 약 {max(1, round((total-b)/r/60))}분' if r > 0 else ''), flush=True)
    except KeyboardInterrupt:
        for p in P: p.terminate()
        sys.exit('멈췄습니다. 다시 실행하면 이어서 합니다.')
    encode()
    if missing(): sys.exit(f'{len(missing())}컷이 안 나왔습니다. 다시 실행해 보고, 그래도 안 되면 {fr}/기록.txt 를 클로드에게 보여 주세요.')
if hq and not only:
    shutil.move(final, f'{home}/컷_예전'+time.strftime('_%m%d_%H%M%S')); os.replace(cuts, final)
shutil.rmtree(fr, ignore_errors=True); print('그림 완성')
