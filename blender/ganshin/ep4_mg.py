"""4편 모션그래픽. 구조는 ep1_mg.py 와 같다."""
from comp import *
from ep1_mg import man
HL = ('유명해지고', '아무도', '내향인이', '내향인이라', '치킨', '로고', '명함', '브랜드는', '밤티', '박수', '비둘기', '죄책감', '지루', '야르', '명언', '포기', '지문', '사골', '습관', '붕어빵', '팥', '도둑', '이름', '현관', '딩동', '짝', '황공', '퍼스널')
FX = {2: ('모순', 1060, 190, R_, .2), 13: ('0개', 230, 190, R_, .05), 22: ('찌익', 260, 190, R_, .3), 29: ('K.O.', 1050, 190, R_, .1), 34: ('포기', 1060, 190, R_, .4), 59: ('꾹!', 260, 190, R_, .05), 70: ('누구?', 250, 180, Y, .1), 74: ('딩동', 260, 200, Y, .1)}
CLAP = {80}; DING = {11, 31, 65, 74, 79}; HITS = {29: (.1,), 46: (.3,), 51: (.38,), 59: (.05, .5), 76: (.5,), 64: (.7,)}
OVER = {}
CD = (('문제', '왜 씹힌 기분일까'), ('이유', '한 글자라 차갑다'), ('경험', '네 했다가 불려 감'), ('발견', '점 찍으면 더 무섭다'), ('방법', '네 뒤에 한마디'), ('목록', '위험한 답장 5'), ('쓴소리', '상사는 기억도 못 함'))
PS = ((250, 130), (640, 95), (1030, 150), (1080, 330), (960, 500), (330, 500), (200, 325))
def f49(t, D):
    im = bgburst('#173F33', '#1D4D3F', t); d = ImageDraw.Draw(im); n = 0; st = (D-1.2)/7.5
    for i, ((a, b), (x, y)) in enumerate(zip(CD, PS)):
        q = back((t-.45-st*i)/.25) if t > .45+st*i else 0
        if q <= 0: continue
        n += 1; d.line([(640, 310), (640+(x-640)*min(1, q), 310+(y-310)*min(1, q))], fill=WH, width=6)
        w, h = 140*q, 48*q; rr(d, x-w, y-h, x+w, y+h, K, 18); tc(im, a, 32, x, y-16, Y, q, stroke=0); tc(im, b, 25, x, y+22, WH, q, stroke=0, name='DoHyeon')
    r = 95*back(t/.35); d.ellipse([640-r, 310-r, 640+r, 310+r], fill=Y); tc(im, '네', 110, 640, 305, K, back(t/.35), 0, 0)
    tc(im, f'글 {n}개', 52, 1140, 52, Y, 1.25 if n == 7 and t < .45+st*6+.3 else 1, 0, 7); return im
def fish(d, x, y, s):
    d.ellipse([x-70*s, y-36*s, x+50*s, y+36*s], fill='#D98A2B'); d.polygon([(x+38*s, y), (x+92*s, y-36*s), (x+80*s, y), (x+92*s, y+36*s)], fill='#D98A2B'); d.ellipse([x-50*s, y-14*s, x-40*s, y-4*s], fill=K)
    for k in range(3): d.arc([x-28*s+22*k*s, y-16*s, x-6*s+22*k*s, y+16*s], -80, 80, fill='#9C5A17', width=int(4*s))
def f51(t, D):
    im = bgburst('#E8622C', '#F0743F', t); d = ImageDraw.Draw(im); k = D/4.2; t = t/k
    fly = min(1, max(0, (t-1.7)/.45)); sh = math.sin(t*70)*6 if 2.1 < t < 2.3 else 0
    if t > .05:
        q = back(t/.4); px, py = 240+400*fly, 330-240*math.sin(math.pi*fly)
        if fly < 1:
            for i, (a, b) in enumerate(((-36, 30), (0, 30), (36, 30), (-18, 0), (18, 0), (0, -28), (30, 8))): d.ellipse([px+a*q-22, py+b*q-22, px+a*q+22, py+b*q+22], fill='#5A2A1E', outline='#7A3B2A', width=3)
        tc(im, '생각', 52, 240, 500, WH, q)
    if t > .6: tc(im, '+', 110, 430, 330, WH, back((t-.6)/.3), 90*(1-ease((t-.6)/.3)))
    if t > 1:
        q = back((t-1)/.3); o = 46*(1-ease((t-2.05)/.12)) if t > 2.05 else 46
        rr(d, 640-110*q+sh, 330-o-46*q, 640+110*q+sh, 330-o+8, K, 20); rr(d, 640-110*q+sh, 330+o-8, 640+110*q+sh, 330+o+46*q, '#2A2D35', 20); rr(d, 745+sh, 318, 830+sh, 342, '#8A5A34', 8); tc(im, '틀', 52, 640, 500, WH, q)
    if 2.1 < t < 3: tc(im, '철컥', 56, 640, 200, Y, back((t-2.1)/.2), 8)
    if t > 2.5: tc(im, '=', 110, 880, 330, WH, back((t-2.5)/.25))
    if t > 2.7: q = back((t-2.7)/.3); fish(d, 1070, 330, 1.45*q); tc(im, '글 한 편', 52, 1070, 500, WH, q); [d.arc([1020+45*i, 190-20*((t*1.5+i*.3) % 1), 1046+45*i, 250-20*((t*1.5+i*.3) % 1)], 90, 270 if i % 2 else 200, fill=WH, width=5) for i in range(3)]
    return im
def eye(d, x, y, s, look): d.ellipse([x-26*s, y-16*s, x+26*s, y+16*s], fill=WH); d.ellipse([x-9*s+look, y-9*s, x+9*s+look, y+9*s], fill=K)
def f61(t, D):
    im = bgburst('#3B2A6B', '#47337E', t); d = ImageDraw.Draw(im); rnd = random.Random(6); real = t > D*.72
    pts = [(rnd.uniform(70, 1210), rnd.uniform(110, 540)) for _ in range(90)]; pts = [p for p in pts if abs(p[0]-640) > 150][:46]
    for i, (x, y) in enumerate(pts):
        a = D*.1+i*.03; s = back((t-a)/.2) if t > a else 0
        if real and i % 8: s *= 1-ease((t-D*.72-.01*i)/.2)
        if s > .05: eye(d, x, y, s, 8 if x < 640 else -8)
    man(d, 640, 400, 6.2, '#F29CB0'); tc(im, '하트', 30, 640, 430, R_, 1, 0, 4)
    tc(im, '실제로 본 사람' if real else '내가 느끼는 시선', 60, 640, 62, Y if real else WH, back((t-(D*.72 if real else .1))/.3)); return im
def f63(t, D):
    im = bgburst('#22304F', '#293A5F', t); d = ImageDraw.Draw(im); tc(im, '장롱에 숨은 시간', 50, 640, 62, WH); fx, last = 240, -1
    for i, (h, a, b) in enumerate(((360, '2시간', '1일째'), (240, '80분', '5일째'), (135, '45분', '10일째'), (60, '20분', '20일째'), (30, '10분', '30일째'))):
        at = .2+D*.15*i
        if t < at: continue
        g = back((t-at)/.3); x = 240+200*i; H = h*g; last = i; rr(d, x-60, 540-H, x+60, 540, '#8A5A34', 10); d.line([(x, 540-H+6), (x, 536)], fill='#5A3A20', width=4); tc(im, a, 40, x, 540-H-34 if i != 4 else 540-H-34, Y, min(1, g)); tc(im, b, 28, x, 562, WH, stroke=4)
    if last >= 0:
        x = 240+200*last+100; man(d, x, 505 if last == 4 else 470, 1.9, '#CF2127')
    if t > D*.84: tc(im, '다 보임', 60, 1120, 330, R_, back((t-D*.84)/.25), -8)
    return im
def f64(t, D):
    im = bgburst('#1F5C7A', '#266B8D', t); d = ImageDraw.Draw(im); g = min(1, max(0, (t-D*.3)/(D*.45))); n = int(200000*g**2.2)
    for i in range(36):
        on = i/36 <= g and g > 0; x = 110+30*i; h = 14+300*((i+1)/36)**2.2; d.rounded_rectangle([x, 545-h, x+24, 545], 5, fill=Y if on else '#3A7C9C')
    k = int(35*g); man(d, 122+30*k, 545-14-300*((k+1)/36)**2.2-50, 1.9, '#CF2127', False, t if 0 < g < 1 else 0)
    tc(im, f'독자 {n:,}명', 84, 480, 130, WH, 1+.12*(g >= 1)*max(0, 1-(t-D*.75)/.3), 0, 9); tc(im, '매주 두 번씩, 3년 가까이' if g > 0 else '2012년 11월, 시작', 38, 480, 220, Y, name='DoHyeon'); return im
FULL = {49: f49, 51: f51, 61: f61, 63: f63, 64: f64}
