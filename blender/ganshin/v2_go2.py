"""2편 내레이션판 만들기. 명령은 v2_go.py 와 같다.
  python v2_go2.py info                               이어질 자세와 소리표 (ganshin/v2/ep2_narr_move.json)
  GT=1 python v2_go2.py draw <폴더> <i/n> [w h spp]    프레임 그리기 (ONLY=3,40  STEP=6 은 시험용)"""
import sys, os, json
from v2_move2 import *
INF = f'{os.path.dirname(os.path.abspath(__file__))}/../../ganshin/v2/ep2_narr_move.json'
def shot(k, prev): reset(); return C(k, prev)
def frame(c, t): [f(t) for f in c.fs]
if __name__ == '__main__':
    if sys.argv[1] == 'info':
        last, O = {}, []
        for k in range(len(Q.N)):
            P = dict(last); c = shot(k, P); D = Q.dur(k); cur = {}
            for p in c.P: cur.setdefault(type(p).__name__, [])
            for t in (0, D*.3, D*.6, D-.05): frame(c, t); bpy.context.view_layer.update()
            for p in c.P: cur[type(p).__name__].append({e: round(p.p[e], 3) for e in EXP if e in p.p})      # 마지막 프레임의 자세를 다음 컷에 넘긴다
            last = {**last, **cur}; O.append(dict(name=c.name, sp=1, D=D, sfx=sorted((max(0, round(t, 2)), s) for t, s in c.sfx if t < D), prev=P))
        json.dump(O, open(INF, 'w'), ensure_ascii=False); print('ok', len(O))
    else:
        d = sys.argv[2]; i0, n = map(int, sys.argv[3].split('/')); w, h, spp = [int(v) for v in sys.argv[4:7]] or (640, 360, 4); I = json.load(open(INF)); os.makedirs(d, exist_ok=True); only = os.environ.get('ONLY'); only = [int(v) for v in only.split(',')] if only else range(1, len(Q.N)+1); st = int(os.environ.get('STEP', 1))
        for s in [v for q, v in enumerate(only) if q % n == i0]:
            T = round(Q.dur(s-1)*FPS); todo = [k for k in range(0, T, st) if not os.path.exists(f'{d}/{s:03d}_{k:03d}.jpg')]
            if not todo: continue
            reset(); setup(w, h, spp); c = C(s-1, I[s-1]['prev']); setup(w, h, spp); sc = bpy.context.scene; sc.render.use_persistent_data = True; sc.cycles.denoising_quality = 'FAST'; sc.cycles.denoising_prefilter = 'NONE'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO'; sc.cycles.max_bounces = 2; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
            for k in todo:
                frame(c, k/FPS); bpy.context.view_layer.update(); f = os.path.abspath(f'{d}/{s:03d}_{k:03d}.jpg'); sc.render.filepath = f[:-4]+'.part.jpg'; bpy.ops.render.render(write_still=True); os.replace(f[:-4]+'.part.jpg', f)
