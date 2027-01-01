"""내레이션판 만들기.
  python v2_go.py info                          이어질 자세와 소리표
  GT=1 python v2_go.py draw <폴더> <i/n> [w h spp]   프레임 그리기 (ONLY=3,40  STEP=6 은 시험용)"""
import sys, os, json

from v2_move import *
import v2_move as MM, v2_narr as Q
NARR[0] = True; INF = f'{HERE}/../../ganshin/v2/ep1_narr_move.json'; E.STATE[0] = False
for n in E.NAMES[len(B):]: k = [i for i, q in enumerate(Q.N) if q[0] == n][0]; B.append(dict(cut=len(B)+1, sec=Q.dur(k), who='', line='가', src=''))
def times2(x):
    if x['cut'] > 130: return .1, x['sec']-.1
    return _t(x)
_t = MM.times; MM.times = times2; DONE = E.NAMES.index('stamp_')
ST = next(k for k, q in enumerate(Q.N) if q[0] == 'stamp_'); E.crate_state = lambda name: E.STATE.__setitem__(0, CUR[0] >= ST); CUR = [0]
def speed(k): o = B[E.NAMES.index(Q.N[k][0])]['sec']; return min(1.9, max(.82, o/Q.dur(k)))
def shot(k, prev): CUR[0] = k; reset(); i = E.NAMES.index(Q.N[k][0])+1; x = B[i-1]; B[i-1] = {**x, 'who': '', 'ow': x['who'], 'sec': max(x['sec'], Q.dur(k)*speed(k))}; c = C(i, prev); B[i-1] = x; return c      # 물건은 말하지 않는다
if __name__ == '__main__':
    if sys.argv[1] == 'info':
        last, O = {}, []
        for k in range(len(Q.N)):
            P = dict(last); c = shot(k, P); sp = speed(k); slow = Q.dur(k)*sp > B[E.NAMES.index(Q.N[k][0])]['sec']+.15; cur = {}; D = Q.dur(k)
            if c.D/sp > D+.05: print('동작이 잘림', k+1, c.name, c.D, D)
            for p in c.P: n = type(p).__name__+('o' if getattr(p, 'dusty', False) or getattr(p, 'old', False) else ''); cur.setdefault(n, []).append({e: c.posed[id(p)].get(e, 0) for e in EXP})
            for t in (0, D*.4, D-.05): [f(t*sp) for f in c.fs]
            last = {**last, **cur}; O.append(dict(name=c.name, slow=slow, sp=sp, D=D, sfx=sorted((round(t/sp, 2), s) for t, s in c.sfx if t/sp < D), prev=P))
        json.dump(O, open(INF, 'w'), ensure_ascii=False); print('ok', len(O))
    else:
        d = sys.argv[2]; i0, n = map(int, sys.argv[3].split('/')); w, h, spp = [int(v) for v in sys.argv[4:7]] or (640, 360, 4); I = json.load(open(INF)); os.makedirs(d, exist_ok=True); only = os.environ.get('ONLY'); only = [int(v) for v in only.split(',')] if only else range(1, len(Q.N)+1); st = int(os.environ.get('STEP', 1))
        for s in [v for q, v in enumerate(only) if q % n == i0]:
            T = round(Q.dur(s-1)*FPS); todo = [k for k in range(0, T, st) if not os.path.exists(f'{d}/{s:03d}_{k:03d}.jpg')]
            if not todo: continue
            m = I[s-1]; reset(); setup(w, h, spp); c = shot(s-1, m['prev']); setup(w, h, spp); sc = bpy.context.scene; sc.render.use_persistent_data = True; sc.cycles.denoising_quality = 'FAST'; sc.cycles.denoising_prefilter = 'NONE'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO'; sc.cycles.max_bounces = 2; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
            for k in todo:
                for f in c.fs: f(k/FPS*m['sp'])
                bpy.context.view_layer.update(); f = os.path.abspath(f'{d}/{s:03d}_{k:03d}.jpg'); sc.render.filepath = f[:-4]+'.part.jpg'; bpy.ops.render.render(write_still=True); os.replace(f[:-4]+'.part.jpg', f)
