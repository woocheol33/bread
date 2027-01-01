"""2편 모션그래픽. 구조는 ep1_mg.py 와 같다."""
from comp import *
from ep1_mg import man
HL = ('박수', '각본', '대본', '헉', '짬뽕', '짜장', '찍먹', '틈', '영혼', '질문자', '월세', '설계', '노후', '칫솔', '거울', '밤티', '필터', '치킨집', '고릴라', '모자요', '아이', '낙타', '사자', '모래성', '야르', '위와', '반복', '모델', '양치')
FX = {7: ('헉!', 250, 170, R_, .05), 21: ('짜장', 1050, 180, Y, .35), 27: ('부먹', 1060, 190, R_, .3), 32: ('?', 260, 200, Y, .2), 47: ('팩트', 1060, 560, R_, .4), 49: ('찔림!', 1040, 190, R_, .2), 54: ('정상', 1060, 200, Y, .3), 63: ('모자', 1050, 190, Y, .35), 70: ('와르르', 300, 190, R_, .05)}
CLAP = {73}; DING = {14, 22, 44, 49, 69}; HITS = {2: (.05, .55), 20: (.05, .35, .65), 35: (.1,), 59: (.12, .32, .52, .75), 70: (.02,), 23: (.75,)}
def o12(im, t, D):
    v = int(9230*ease((t-.1)/1.3)); tc(im, f'조회수 {v:,}만', 62, 860, 545, Y, 1, 0, 8)
OVER = {12: o12}
def f23(t, D):
    im = bgburst('#4A2A5C', '#573369', t); d = ImageDraw.Draw(im); rr(d, 150, 40, 1130, 270, '#FFF8E6', 22)
    for x, h, s in ((300, 130, '기준'), (620, 70, '가'), (800, 130, '나'), (980, 190, '다')):
        g = ease((t-.1)/.5); d.rounded_rectangle([x-8, 232-h*g, x+8, 232], 6, fill='#1F7A55' if s == '나' else K); tc(im, s, 26, x+34, 222, WH, stroke=4)
    if t > .6: tc(im, '정답', 30, 860, 120, '#58D08A', back((t-.6)/.25), 8, 5)
    say = D*.28
    for i in range(7):
        x = 140+165*i; me = i == 6; p = back((t-.5-.12*i)/.25) if t > .5+.12*i else 0
        if p <= 0: continue
        man(d, x, 470, 2.5*min(1, p), '#F2C230' if me else '#8B95A8'); at = say+.2*i+(.5 if me else 0)
        if t > at:
            q = back((t-at)/.2); w = 46*q; rr(d, x-w, 318, x+w, 378, WH, 16); s = '다!' if not me else ('나?' if t < at+.55 else '다.'); sh = math.sin(t*60)*4 if me and t < at+.55 else 0; tc(im, s, 38, x+sh, 348, R_ if s[0] == '다' else '#58D08A', q, 0, 5)
    a = D*.74
    if t > a:
        p = back((t-a)/.3); rr(d, 300, 425, 980, 575, K, 24)
        for i in range(3): r = 34*p; x = 380+86*i; d.ellipse([x-r, 500-r, x+r, 500+r], fill=R_ if i == 0 else '#5A6478')
        tc(im, '3개 중 1개', 66, 790, 487, Y, p); tc(im, '짜고 틀린 문제에서 나온 대답 기준', 20, 790, 547, WH, stroke=3)
    return im
def f44(t, D):
    im = bgburst('#14502F', '#1A5F39', t); d = ImageDraw.Draw(im)
    for k, (x0, lab, n, at) in enumerate(((70, '직접 신청해야 가입', 37, .1), (760, '가만있으면 가입', 86, D*.48))):
        q = ease((t-at)/.35)
        if q <= 0: continue
        y = 50+40*(1-q); rr(d, x0, y, x0+450, y+520, '#FFF8E6', 24); tc(im, lab, 38, x0+225, y+42, K, stroke=0, name='DoHyeon'); g = ease((t-at-.3)/(D*.28)); m = int(round(n*g))
        for i in range(100):
            X, Yy = x0+45+40*(i % 10), y+90+29*(i//10); c = '#F2A61F' if i < m else '#C9CDD6'; d.rounded_rectangle([X-7, Yy-5, X+14, Yy+7], 4, fill=c); d.ellipse([X-17, Yy-6, X-6, Yy+6], fill=c)
        tc(im, f'{m}%', 86, x0+225, y+450, R_ if k else '#5A6478', 1+.15*max(0, 1-abs(t-at-.3-D*.28)/.2), 0, 8)
    u = ease((t-D*.4)/.2); rr(d, 560, 270, 720, 340, '#58D08A' if u > .5 else '#8B95A8', 35); x = 595+90*u; d.ellipse([x-28, 277, x+28, 333], fill=WH)
    if u > .5: tc(im, '딸깍', 36, 640, 235, Y, back((t-D*.4-.1)/.2), -5)
    return im
_g = {}
def f59(t, D):
    """앞 컷에 숨은 고릴라 3마리의 실제 정지화면. 좌표 = 1280 기준 고릴라 중심."""
    im = bgburst('#15171B', '#22252E', t); d = ImageDraw.Draw(im); folder = os.environ.get('CUTS', sys.argv[2] if len(sys.argv) > 2 else '')
    for i, (n, gx, gy) in enumerate(GOR):
        if n not in _g: _g[n] = Image.open(f'{folder}/{n:03d}_1.png').convert('RGB').resize((WW, HH))
        at = .1+D*.2*i
        if t < at: continue
        p = ease((t-at)/.18); z = 1+1.1*ease((t-at-.3)/.4); w, h = WW/z, HH/z; x = min(WW-w, max(0, gx-w/2)); y = min(HH-h, max(0, gy-h/2)); ph = _g[n].resize((350, 197), Image.BILINEAR, box=(x, y, x+w, y+h))
        c = Image.new('RGBA', (378, 262), '#FFFFFF'); c.paste(ph, (14, 14)); cd = ImageDraw.Draw(c); mx, my = 14+(gx-x)/w*350, 14+(gy-y)/h*197
        if t > at+.6: r = 44+14*(z-1); cd.ellipse([mx-r, my-r, mx+r, my+r], outline=R_, width=7)
        cd.text((160, 218), f'{i+1}번', font=font(32, 'BlackHanSans'), fill=K); put(im, c, 230+410*i, 250, 1.6-.6*p, (-5, 3, -3)[i])
    if t > D*.74: tc(im, '고릴라 3 : 0 나', 84, 640, 490, Y, back((t-D*.74)/.3), -3, 10)
    return im
GOR = ((3, 954, 200), (19, 1038, 350), (30, 1150, 340))
FULL = {23: f23, 44: f44, 59: f59}
