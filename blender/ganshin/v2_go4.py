"""4편 내레이션판 만들기.
  python v2_go4.py info                          이어질 자세와 소리표 (ganshin/v2/ep4_narr_move.json)
  GT=1 python v2_go4.py draw <폴더> <i/n> [w h spp]   프레임 그리기 (ONLY=3,40  STEP=6 은 시험용)"""
import sys, os, json
from v2_move4 import *
HERE = os.path.dirname(os.path.abspath(__file__)); INF = f'{HERE}/../../ganshin/v2/ep4_narr_move.json'
def shot(k, prev): reset(); return C(k, prev)
if __name__ == '__main__':
    if sys.argv[1] == 'info':
        last, O = {}, []
        for k in range(len(Q.N)):
            P = dict(last); c = shot(k, P); cur = {}; D = c.D
            for p in c.P:
                n = type(p).__name__
                if n in EXP and id(p) in c.T: cur.setdefault(n, []).append({e: c.T[id(p)][e] for e in EXP[n]})
            for t in (0, D*.4, D-.05): [f(t) for f in c.fs]
            last = {**last, **{n: v[:3] for n, v in cur.items()}}; O.append(dict(name=c.name, slow=False, sp=1, D=D, sfx=sorted((t, s) for t, s in c.sfx if t < D), prev=P))
        json.dump(O, open(INF, 'w'), ensure_ascii=False); print('ok', len(O))
    else:
        d = sys.argv[2]; i0, n = map(int, sys.argv[3].split('/')); w, h, spp = [int(v) for v in sys.argv[4:7]] or (640, 360, 4); I = json.load(open(INF)); os.makedirs(d, exist_ok=True); only = os.environ.get('ONLY'); only = [int(v) for v in only.split(',')] if only else range(1, len(Q.N)+1); st = int(os.environ.get('STEP', 1))
        for s in [v for q, v in enumerate(only) if q % n == i0]:
            T = round(Q.dur(s-1)*FPS); todo = [k for k in range(0, T, st) if not os.path.exists(f'{d}/{s:03d}_{k:03d}.jpg')]
            if not todo: continue
            reset(); setup(w, h, spp); c = C(s-1, I[s-1]['prev']); setup(w, h, spp); sc = bpy.context.scene; sc.render.use_persistent_data = True; sc.cycles.denoising_quality = 'FAST'; sc.cycles.denoising_prefilter = 'NONE'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO'; sc.cycles.max_bounces = 2; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
            for k in todo:
                for f in c.fs: f(k/FPS)
                bpy.context.view_layer.update(); f = os.path.abspath(f'{d}/{s:03d}_{k:03d}.jpg'); sc.render.filepath = f[:-4]+'.part.jpg'; bpy.ops.render.render(write_still=True); os.replace(f[:-4]+'.part.jpg', f)
