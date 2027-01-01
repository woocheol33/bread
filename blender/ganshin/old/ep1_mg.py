"""1편 모션그래픽. FULL = 화면 전체 2D, OVER = 컷 위에 얹기, FX = 큰 글자 도장(글자, x, y, 색, 시작 비율)."""
from comp import *
HL = ('갓생', '당근', '혼인신고', '작심삼일', '유죄', '국보', '사람', '프로', '평가', '수비', '화요일', '백수', '야르', '밤티', '양심', '치킨', '민트초코', '칫솔', '레벨', '듀오링고', '부엉이', 'AI에게', '숙성', '충전기', '박수', '황공', '짝')
FX = {4: ('하루에?!', 300, 150, R_, .15), 13: ('3초', 200, 170, R_, .25), 19: ('L', 1100, 560, R_, .8), 23: ('+7달러', 420, 150, Y, .6), 50: ('진짜로', 1060, 560, Y, .2), 55: ('진심', 950, 190, Y, .4), 66: ('전설 획득', 330, 560, Y, .2), 71: ('불가', 250, 330, R_, .2), 80: ('짝', 1040, 190, Y, .3)}
CLAP = {3, 31, 57, 75, 81}; DING = {2, 42, 64, 67, 68}; HITS = {51: (.02,), 73: (.02,), 19: (.05, .8), 26: (.1,), 23: (.6,), 64: (.35, .62), 66: (.1,)}
def counter(im, t, D, a, b, lab, x=640, y=120, size=84, at=.05, sec=1.2):
    v = int(a+(b-a)*ease((t-at)/sec)); tc(im, f'{lab}{v:,}', size, x, y, Y, 1+.08*(t-at < sec), 0, 9)
def o8(im, t, D): counter(im, t, D, 0, 540000000, '조회수 ', y=560, size=64)
def o40(im, t, D): counter(im, t, D, 0, 1825, '내일 x ', 1020, 330, 64)
def o75(im, t, D): counter(im, t, D, 0, 7200, '짝 x ', 870, 540, 74, .3, D*.7)
def o14(im, t, D):
    tc(im, '10명 중 6명', 76, 930, 540, Y, back((t-D*.45)/.3) if t > D*.45 else 0, -3)
def o62(im, t, D): tc(im, '하겠다 승!', 84, 1010, 545, Y, back((t-D*.45)/.3) if t > D*.45 else 0, -4)
OVER = {8: o8, 14: o14, 40: o40, 62: o62, 75: o75}
def man(d, x, y, s, c, lie=False, run=0):
    """픽토그램 간신: 모자 + 몸."""
    if lie:
        rr(d, x-10*s, y-9*s, x+16*s, y+4*s, c, 5); rr(d, x-22*s, y-9*s, x-11*s, y+3*s, '#EDBE93', 4); rr(d, x-28*s, y-14*s, x-22*s, y+8*s, K, 3); return
    b = abs(math.sin(run*9))*5*s if run else 0; y -= b; w = math.sin(run*9)*7*s if run else 0
    for k in (-1, 1): d.line([(x+k*4*s, y+14*s), (x+k*4*s+k*w, y+25*s)], fill=K, width=int(6*s))
    rr(d, x-10*s, y-7*s, x+10*s, y+16*s, c, 6); rr(d, x-8*s, y-22*s, x+8*s, y-7*s, '#EDBE93', 4); d.rectangle([x-9*s, y-18*s, x+9*s, y-14*s], fill=K); d.rectangle([x-20*s, y-25*s, x+20*s, y-21*s], fill=K); rr(d, x-7*s, y-34*s, x+7*s, y-22*s, K, 3)
def f64(t, D):
    im = bgburst('#173B5C', '#1D4A73', t); d = ImageDraw.Draw(im); q = ease(t/.35)
    rr(d, 70-700*(1-q), 90, 610-700*(1-q), 560, '#5A6478', 28); u = ease((t-D*.28)/.35); rr(d, 670+700*(1-u), 90, 1210+700*(1-u), 560, '#FFF8E6', 28)
    if q > .9:
        tc(im, '의욕만 올림', 50, 340, 140, WH); rr(d, 130, 200, 550, 250, '#39404F', 24); g = ease((t-.35)/.8); rr(d, 130, 200, 130+420*g, 250, R_, 24); tc(im, f'의욕 {int(100*g)}%', 34, 340, 224, WH, stroke=4); man(d, 340, 430, 6, '#CF2127', True); tc(im, '운동: 별로 안 늘어남', 40, 340, 520, WH, back((t-D*.22)/.3) if t > D*.22 else 0)
    if u > .9:
        tc(im, '언제, 어디서까지 정함', 44, 940, 140, Y)
        for j, (s, at) in enumerate((('언제?  밤 9시', .45), ('어디서?  욕실', .55))):
            if t > D*at: p = back((t-D*at)/.25); rr(d, 740, 180+66*j, 1140, 236+66*j, '#1F7A55', 16); tc(im, s, 38, 940, 206+66*j, WH, p, stroke=4)
        man(d, 900, 480, 3.1, '#CF2127', False, t if t > D*.66 else 0)
        if t > D*.68: tc(im, '확 늘어남!', 58, 1060, 440, R_, back((t-D*.68)/.3), 8)
    return im
def f68(t, D):
    im = bgburst('#3E9B2E', '#4BB038', t); d = ImageDraw.Draw(im); tc(im, '7일 연속 기록', 58, 640, 100, WH, back(t/.3))
    for i in range(7):
        x = 250+130*i; at = .25+i*D*.055; on = t > at; p = back((t-at)/.25) if on else 1; r = 48*p; d.ellipse([x-r, 230-r, x+r, 230+r], fill='#F28A2E' if on else '#2C6E20')
        if on: d.polygon([(x, 230-36*p), (x+24*p, 230+6*p), (x+14*p, 230+28*p), (x-14*p, 230+28*p), (x-24*p, 230+6*p)], fill=Y)
        tc(im, f'{i+1}일', 30, x, 304, WH, stroke=4)
    a = D*.5
    if t > a:
        g = ease((t-a)/.8); rr(d, 250, 380, 250+190, 440, '#DDF5D6', 14); tc(im, '기록 없는 사람', 32, 560, 410, WH, stroke=5); rr(d, 250, 470, 250+190*(1+2.6*g), 540, Y, 14); tc(im, f'{1+2.6*g:.1f}배', 72, 1060, 500, Y, 1+.1*(g < 1), -5)
        tc(im, '코스 끝낼 가능성', 30, 420, 504, WH, stroke=5)
    return im
FULL = {64: f64, 68: f68}
