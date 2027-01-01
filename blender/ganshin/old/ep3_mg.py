"""3편 모션그래픽. 구조는 ep1_mg.py 와 같다."""
from comp import *
from ep1_mg import man
HL = ('소파', '칫솔', '개근상', '국가대표', '반복이', '머리', '8차선', '풀이', '밤티', '런던', '택시', '해마', '해마가', '월세', '환불', '야르', '자율', '원래가', '자주', '자주였', '치킨', '단골', '퇴근', '박수', '짝', '황공', '16차선', '공사', '거울')
FX = {3: ('개근!', 250, 190, R_, .5), 9: ('드르렁', 300, 540, Y, .2), 18: ('밤티', 1060, 190, R_, .3), 24: ('왜 왔지', 950, 520, Y, .5), 34: ('환불 불가', 980, 180, R_, .3), 44: ('0일째', 1030, 180, R_, .3), 49: ('자주!', 260, 190, Y, .55), 64: ('골!!', 560, 540, Y, .3), 71: ('짝', 1050, 190, Y, .1)}
CLAP = {65, 67, 72}; DING = {3, 5, 42, 53, 58, 75}; HITS = {1: (.5,), 49: (.5,), 36: (.3, .5, .7), 37: (.5, .58, .66), 40: (.25, .45, .8), 61: (.03,)}
OVER = {}
def bean(d, x, y, s, hot=0, grow=0):
    """분홍 콩(해마). hot = 뒤쪽이 노랗게 빛나는 정도."""
    d.ellipse([x-90*s, y-34*s, x+60*s, y+34*s], fill='#E58FA6'); r = 40*s*(1+grow); d.ellipse([x+18*s, y-r, x+18*s+2*r, y+r], fill=Y if hot else '#E58FA6')
def f30(t, D):
    im = bgburst('#1B2647', '#212E55', t); d = ImageDraw.Draw(im); u = ease((t-.9)/.7); tc(im, '훈련생 79명', 58, 640, 62, WH, back(t/.3))
    for i in range(79):
        x0, y0 = 355+30*(i % 20), 210+44*(i//20)
        if i < 39: x1, y1, c = 130+34*(i % 10), 400+36*(i//10), Y
        elif i < 59: j = i-39; x1, y1, c = 850+34*(j % 10), 400+36*(j//10), '#6FB1FF'
        else: j = i-59; x1, y1, c = 560+20*(j % 8), 420+20*(j//8), '#7B8294'
        x, y = x0+(x1-x0)*u, y0+(y1-y0)*u; r = 12 if i < 59 else 12-5*u; d.ellipse([x-r, y-r, x+r, y+r], fill=c if u > .3 else WH)
    if u > .9:
        tc(im, '합격 39명', 42, 283, 350, Y); tc(im, '합격 못 함 20명', 42, 1003, 350, '#9CCBFF'); tc(im, '재검사 안 한 20명', 22, 630, 490, WH, stroke=3, name='DoHyeon')
    a = D*.34
    if t > a:
        q = back((t-a)/.3); g = ease((t-a-.5)/.8); bean(d, 283, 220, .95*q, g > .1, .22*g); bean(d, 1003, 220, .95*q)
        if t > a+.7: tc(im, '뒤쪽이 커짐', 44, 283, 150, Y, back((t-a-.7)/.25), -4)
        if t > D*.68: tc(im, '변화 안 보임', 44, 1003, 150, WH, back((t-D*.68)/.25), 4)
        tc(im, '그림 크기는 실제 비율이 아닙니다', 20, 640, 552, WH, stroke=3, name='DoHyeon')
    return im
def f37(t, D):
    im = bgburst('#3A2260', '#452A70', t); d = ImageDraw.Draw(im); P3 = ((240, 440, '배우기 전'), (640, 190, '석 달쯤 배운 뒤'), (1040, 360, '연습을 멈춘 뒤')); tc(im, '움직임을 보는 부위의 회백질', 40, 640, 48, WH, name='DoHyeon')
    d.line([(120, 500), (1160, 500)], fill='#8D7AB5', width=5)
    for x, y, s in P3: d.ellipse([x-9, 491, x+9, 509], fill=WH); tc(im, s, 32, x, 540, WH, stroke=5, name='DoHyeon')
    u = ease(t/(D*.28)); v = ease((t-D*.62)/(D*.2)); x1, y1 = 240+400*u, 440-250*u; d.line([(240, 440), (x1, y1)], fill='#FF8FB0', width=16); d.ellipse([x1-16, y1-16, x1+16, y1+16], fill='#FF8FB0')
    if v > 0: x2, y2 = 640+400*v, 190+170*v; d.line([(640, 190), (x2, y2)], fill='#FF8FB0', width=16); d.ellipse([x2-16, y2-16, x2+16, y2+16], fill='#FF8FB0')
    for i, c in enumerate((R_, Y, '#3C7BF0')):
        st = D*(.5+.08*i)
        if t < st: w = t*3.4+i*2.1; bx, by = x1+78*math.cos(w), y1-62-46*abs(math.sin(w))
        else: bx, by = 560+80*i, min(474, 130+1500*(t-st)**2)
        d.ellipse([bx-24, by-24, bx+24, by+24], fill=c)
        if t > st+.45: tc(im, '툭', 34, bx, 425, WH, back((t-st-.45)/.2), (-8, 5, -4)[i], 5)
    if v > .9: tc(im, '다시 줄어듦', 56, 1040, 285, Y, back((t-D*.8)/.25), -5)
    tc(im, '높이는 흐름만 나타냅니다', 18, 1120, 572, WH, stroke=3, name='DoHyeon'); return im
def f40(t, D):
    im = bgburst('#5FB4E8', '#72C0F0', t); d = ImageDraw.Draw(im); X = lambda v: 110+1060*v/254; r = t/D
    v = 18*ease(r/.2) if r < .25 else 18+48*ease((r-.25)/.17) if r < .55 else 66+188*ease((r-.55)/.24)
    rr(d, 90, 440, 1190, 500, '#4A4F5A', 30)
    if v > 18: rr(d, X(18), 446, X(v), 494, '#F7DC7A', 20)
    for k in range(0, 255, 20): d.line([(X(k), 500), (X(k), 514)], fill=K, width=3)
    for val, s, h, c, fg, sz, at in ((18, '빠르면 18일', 90, WH, '#1F7A55', 36, .2), (66, '중간값 66일', 215, Y, R_, 58, .42), (254, '느리면 254일', 110, '#C9CDD6', K, 36, .79)):
        if r < at: continue
        q = back((r-at)*D/.3); x = X(val); d.line([(x, 440), (x, 440-h*q)], fill=K, width=7); w = (font(sz).getlength(s)+36)*q/2; cx = min(1180-w, max(100+w, x+w)) if val != 254 else x-w; rr(d, cx-w, 440-h*q-sz*1.5, cx+w, 440-h*q, c, 10); tc(im, s, sz, cx, 440-h*q-sz*.78, fg, q, 0, 0, 'DoHyeon')
    x = X(v); b = abs(math.sin(t*12))*10; d.rounded_rectangle([x-8, 372-b, x+8, 452-b], 6, fill='#1E5BD6'); d.rounded_rectangle([x-8, 350-b, x+22, 382-b], 6, fill=WH, outline=K, width=3)
    tc(im, f'{int(round(v))}일', 92, 640, 78, WH, 1, 0, 9)
    if r > .84: tc(im, '사람마다 이만큼 다름', 42, 640, 548, WH, back((r-.84)*D/.25))
    return im
FULL = {30: f30, 37: f37, 40: f40}
