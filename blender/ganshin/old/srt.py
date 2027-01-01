"""화면 자막과 같은 타이밍의 .srt. 사용: python srt.py <편> <출력.srt> [음성폴더]"""
import sys
from comp import plan, chunks, FPS
def ts(x): ms = round(x*1000); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
m, P = plan(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else None); t, n, o = 0, 0, []
for c in P:
    D = c['n']/FPS; cs = chunks(c['t']); tot = sum(len(q)+2 for q in cs); a = t
    for q in cs: b = a+(len(q)+2)/tot*D; n += 1; o.append(f"{n}\n{ts(a)} --> {ts(b)}\n{q}\n"); a = b
    t += D
open(sys.argv[2], 'w', encoding='utf-8-sig').write('\n'.join(o)); print(n, 'captions', round(t, 1), 's')
