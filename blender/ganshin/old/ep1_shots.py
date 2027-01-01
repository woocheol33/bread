"""1편 컷. 사용: python ep1_shots.py <출력폴더> [w=1280 h=720 spp=12] [only=1,2,5-9] [one=1]"""
from stage import *
from ep1_script import L

# 1월 1일
@shot
def _(p): room(w=20); Bot((1.3, .5, .55), -18); box((1.3, 1, .55), '#8A5A34', None, (1.3, .5, .27)); g = ganshin((-.9, 0, .06*p), 22, M(p)); g.arm('l', 0, 150+8*p, 4).arm('r', 0, 150+8*p, 4); day(); W()
@shot
def _(p):
    room(w=20); Bot((1.7, .4, 0), -12, 'happy', 1.2).arm('l', 95, 20); scroll(-.5, .3, 1.5, 2.3, .15, "새해 계획", ["05:00 기상", "05:01 찬물 샤워", "05:02 명상", "05:03 영어", "05:04 러닝", "05:05 반성", "05:06 또 반성", "05:07 뿌듯해하기"], .22, .14)
    box((1.5, 3, .02), '#FFF8E6', None, (-.5, -1.3, .02), bev=0); [text("또 뭔가 하기", .17, '#222222', None, (-.5, -.2-i*.34, .04), (0, 0, 0)) for i in range(6)]; day(); W(.2)
@shot
def _(p): burst('#E2356B', '#F0588A'); ganshin((0, 0, 0), 0, M(p)).clasp(0 if p else 30).nod(6*p); day(); C()
@shot
def _(p): burst('#22304F', '#2C3D63'); Bot((0, 0, .1), 0, 'flat', 1.5); day(); camera((0, -3.3, 1.9), (0, 0, 1.65), 42)
@shot
def _(p): room(w=20); sofa(); lying(p, .68+.25*(1-p)); day(); W(0, 5.4, .8)
# 3일 뒤
@shot
def _(p):
    dark('#5A2340', '#7A2F57'); sofa(c='#C2436B'); lying(p, .6, mouth=M(p, 'grin')); r = random.Random(2)
    for i in range(9): text("♥" if 0 else "", .1, '#FFFFFF'); x, z = r.uniform(-2.6, 2.6), r.uniform(1.5, 2.7)+.1*p; [ball(.1, '#FF7AA2', None, (x+k*.07, 1, z+.05), emit=1) for k in (-1, 1)]; cyl(.01, .2, '#FF7AA2', None, (x, 1, z-.08), r2=.16, emit=1)
    sign("혼인신고서", .2, 1.2, .5, '#FFF8E6', '#CF2127', None, (1.5, -.5, .5), (0, 6, 0)); light(300, .5, (1, .75, .85)); W(0, 5.6, 1.1)
@shot
def _(p): dark('#0E1326', '#0E1326'); phone(.9, "", "하루 만에\n인생을\n고치는 법", .25); ganshin((-1.2, -.3, 0), 30, M(p, 'flat')).arm('r', 70+15*p, 10, 20); light(240, .35, (.7, .8, 1)); W()
@shot
def _(p):
    burst('#1E5BD6', '#3C7BF0'); text("5억 4천만", .95, '#FFE27A', None, (0, 1, 2.0), ext=.12, emit=.3); g = ganshin((0, -.6, 0), 180 if 0 else 0, M(p, 'flat')); g.root.scale = (.62,)*3; g.nod(14).arm('l', 10, 50, 40).arm('r', 10, 50+20*p, 40); day(); W(0, 5.6, 1.2)
@shot
def _(p):
    dark('#0E1326', '#0E1326'); phone(1.35, "", "너, 새해 계획\n곧\n포기할걸?", .2, .7); box((1.1, .3, .3), SKIN, None, (.15-.2*p, .1, 1.35), bev=.08); box((.35, .42, .42), SKIN, None, (-.45-.2*p, .1, 1.35), bev=.1); box((.3, .12, .12), SKIN, None, (-.72-.2*p, .05, 1.45), bev=.04)
    ganshin((-1.5, 0, 0), 20, 'open').bow(-14-8*p).arm('l', 30, 60, 30).arm('r', 30, 60, 30); day(); W(-.1)
@shot
def _(p): dark('#4A4A66', '#3A4468'); sofa(c='#56628F'); g = lying(p, .68); g.arm('r', 150, 30, 60*p); night(); camera((-1.2, -3.4, 1.9), (-.2, .1, .75), 40)
# 재판
def judge(p, m): 
    box((3, .8, 1.5), '#744C31', None, (0, .2, .75), bev=.05); box((3.2, .95, .1), '#8A5A34', None, (0, .2, 1.52)); g = ganshin((0, .75, .95), 0, m, '#22252B'); g.arm('r', 150-75*p, 6, 25)
    e = empty(g.arms['r'][1], (0, 0, -.38)); box((.06, .5, .06), '#6B4327', e, (0, -.15, 0)); box((.2, .18, .3), '#8A5A34', e, (0, -.42, 0)); return g
@shot
def _(p): court(); judge(p, 'open'); day(); W(0, 6, 1.75, 1.7)
def dock(x=0, y=-.1, w=1.5): box((w, .1, .85), '#6B4327', None, (x, y-.5, .42), bev=.03); box((w+.1, .16, .08), '#8A5A34', None, (x, y-.5, .87), bev=.02)
@shot
def _(p): court(); dock(); ganshin((0, 0, 0), 0, M(p, 'sad')).arm('l', 20, 60+15*p, 60).arm('r', 20, 60+15*p, 60).nod(0, 0, 8*p-4); day(); C(0, 4, 1.3)
@shot
def _(p):
    court(); judge(0, 'open').bow(10+4*p); box((1.9, .08, 1.25), '#FFFFFF', None, (1.55, -.5, 2.05), (0, 6, 0), bev=.02); box((1.7, .05, 1.0), '#7A95C9', None, (1.55, -.55, 2.1), (0, 6, 0), bev=.01)
    e = empty(None, (1.55, -.62, 2.0), (0, 6, 0)); box((.9, .1, .22), '#3E6FB0', e, (0, 0, -.18), bev=.04); box((.5, .1, .17), '#CF2127', e, (.08, -.03, .02), bev=.04); box((.16, .1, .17), SKIN, e, (-.27, -.03, .02), bev=.03); box((.12, .1, .2), '#15161A', e, (-.42, -.03, .02), bev=.02); text("증거 1호", .16, '#CF2127', e, (0, -.05, .38)); day(); W(.4, 5.6, 1.9, 1.9)
@shot
def _(p):
    court(); screen(.55, 2.05, 3.4, 1.5, '#22304F', 1.6)
    for i in range(10):
        x, z = -.75+.65*(i % 5), 2.4-.7*(i//5); c = '#F2C230' if i < 6 else '#5A6478'; box((.3, .06, .3), c, None, (x, 1.45, z-.1), bev=.06, emit=.5); ball(.12, c, None, (x, 1.45, z+.17), emit=.5)
    dock(-2, 0, 1.2); Bot((-2, 0, .35), 14, 'happy', 1.1).arm('r', 90+20*p, 10); day(); W(-.1, 6.4, 1.3)
@shot
def _(p): court(); dock(); g = ganshin((0, 0, 0), -16, 'open'); g.bow(16).arm('r', 88+8*p, -6, 0).arm('l', 10, 40, 80); day(); camera((1.5, -3.6, 1.2), (.1, -.2, 1.3), 38)
@shot
def _(p): court(); dock(0, 0, 1.3); Bot((0, 0, .5), 0, 'flat', 1.25); day(); camera((0, -3.5, 1.8), (0, 0, 1.55), 40)
@shot
def _(p): court(); judge(0, 'open').bow(22+6*p); day(); camera((0, -3.6, 1.5), (0, .3, 2.05), 38)
@shot
def _(p):
    court(); dock(0, -.2, 4.6)
    for i, x in enumerate((-1.65, -.55, .55, 1.65)): g = ganshin((x, 0, .1*((i+p) % 2)), -x*6, 'sad' if (i+p) % 2 else 'open'); g.arm('r', 0, 155 if (i+p) % 2 else 12, 6); g.root.scale = (.85,)*3
    day(); W(0, 5.9, 1.1)
# 헬스장
@shot
def _(p):
    court(); e = empty(None, (.9, -.2, 1.35), (0, 12-10*p, 0)); box((.5, .5, 2.1), '#F2C230', e, (-.45, 0, .1), bev=.08); box((1.0, .5, .5), '#F2C230', e, (.25, 0, -.7), bev=.08)
    g = ganshin((-1.3, 0, 0), 24, 'open', '#22252B'); g.bow(14).arm('r', 88, -10, 0).arm('l', 20, 50, 60); day(); W(0, 5.6, 1.25)
@shot
def _(p): gym(); g = ganshin((0, 0, 0), 0, M(p)); g.arm('r', 0, 150, 0).arm('l', 15, 45, 95); card(None, (.82, -.12, 2.05), (0, 8*p, 0), 1.3); day(); W(.1, 5.6, 1.25)
@shot
def _(p): gym(); sign("★ 신규 회원 환영 ★".replace("★", "!"), .34, 4.2, .7, '#F2C230', '#CF2127', None, (0, 1, 2.95)); ganshin((0, -.2, 0), 0, 'flat').nod(-4); confetti(30, 4, p); day(); W(0, 6.4, 1.5)
def price(x, t, sub, h, c, s=1): box((.9*s, .5, h), c, None, (x, .9, h/2), bev=.06); text(t, .5*s, '#FFFFFF', None, (x, .6, h+.38*s), emit=.4); text(sub, .2, '#FFFFFF', None, (x, .58, .25))
@shot
def _(p): burst('#1F7A55', '#2A9468'); price(.1, "10달러", "10회권", 1.0, '#5FD08F'); Bot((-1.9, 0, 0), 18, 'happy', 1.1).arm('r', 80+20*p, 10); day(); W(-.4, 6, 1.1)
@shot
def _(p): burst('#8E1C2A', '#A82637'); price(-.9, "10달러", "10회권", 1.0, '#5FD08F'); price(1.0, "17달러", "월 회원", 1.7, '#F2C230', 1.25); Bot((-2.5, -.1, 0), 18, 'flat', .9); day(); W(-.3, 6.2, 1.25)
@shot
def _(p):
    dark('#3A2A22', '#4A1620'); cyl(.5, .9, '#E9EDF2', None, (.2, 0, .45)); cyl(.55, .08, '#E3B23C', None, (.2, 0, .93)); card(None, (.2, 0, 1.4), (0, 0, 14-28*p), 1.3); 
    for k in (-1, 1): [cyl(.02, 1.0, '#CFE8F5', None, (.2+k*.48, y, 1.45)) for y in (-.35, .35)]
    box((1.02, .78, .03), '#CFE8F5', None, (.2, 0, 1.96), bev=0); sign("국보 제1호 회원권", .17, 1.7, .32, '#E3B23C', '#222222', None, (.2, -.55, .5)); ganshin((-1.5, -.1, 0), 22, M(p)).arm('r', 75, 20, 10); [cyl(.05, .8, '#E3B23C', None, (x, -.9, .4)) for x in (-.7, 1.1)]; cyl(.025, 1.8, '#CF2127', None, (.2, -.9, .72), (0, 90, 0))
    light(150, .25, (1, .9, .8)); spot(.2, 500); W(-.4, 5.6, 1.15)
# 사람을 고쳐라
@shot
def _(p):
    dark('#3A2A22', '#55402F'); [cyl(.5, .5, '#E9EDF2', None, (x, .2, .25)) for x in (-1.9, 0, 1.9)]; scroll(-1.9, .2, .7, 1.0, .55, "계획", ["새것"], .2, .16); card(None, (1.9, .1, .95), (0, 8*p, 0), 1.4); g = ganshin((0, .2, .5), 0, M(p, 'sad')); g.root.scale = (.85,)*3; g.nod(0, 0, 10*p-5)
    sign("중고", .22, .7, .34, '#F2C230', '#CF2127', g.body, (.1, -.3, .05), (0, -10, 0)); r = random.Random(4); [ball(.03, '#CFC4B4', None, (r.uniform(-.8, .8), r.uniform(-.5, .2), r.uniform(.5, 2.4)+.1*p)) for _ in range(22)]
    light(220, .35, (1, .92, .8)); spot(0, 420); W(0, 6, 1.25)
@shot
def _(p): burst('#F2B81F', '#F7CF55'); post(-1.5, "할 일", '#8B95A8', '#FFFFFF', tilt=-28-30*p, z=1.3); post(1.5, "사람", '#CF2127', '#FFFFFF', z=1.9, size=.36); ganshin((0, -.3, 0), 0, M(p)).arm('r', 20, 80+12*p, 10).arm('l', 20, 30, 80); day(); W(0, 6, 1.15)
@shot
def _(p):
    room('#DCE8F5', '#C79A68', '#4FA3E0', 20); box((2.5, 1.4, .4), '#FFFFFF', None, (-.1, .2, .35), bev=.1); box((.3, 1.5, 1.2), '#8A5A34', None, (-1.45, .2, .6)); g = buff((0, 0, 0), 0, 'open'); g.lie((.85, .2, .8), 90); g.arm('l', 60 if p else 10, 30, 30).arm('r', 10 if p else 60, 30, 30)
    for x in (-.35, .15, .6): box((.1, 1.5, .1), '#CF2127', None, (x, .2, 1.05), bev=.02)
    day(); camera((-.1, -4.2, 2.7), (-.1, .1, .75), 38)
@shot
def _(p):
    burst('#7B4FC9', '#8F66D8'); [box((1.9, 1, h), '#E9EDF2', None, (x, .3, h/2), bev=.03) for x, h in ((-1.15, .5), (1.15, .5))]; text("누움 프로", .2, '#CF2127', None, (-1.15, -.22, .25)); text("운동 프로", .2, '#1E5BD6', None, (1.15, -.22, .25))
    buff((1.15, .3, .5), 0, 'grin').arm('l', 10, 85, 100).arm('r', 10, 85, 100); g = ganshin(mouth=M(p)); g.lie((-.45, .2, .8), 90); cyl(.14, .04, '#E3B23C', g.body, (0, -.25, .3), (90, 0, 0)); confetti(26, 7, p); day(); W(0, 6, 1.2)
@shot
def _(p):
    dark('#2A2F4A', '#1B2038'); box((1.6, 1.2, .9), '#E3B23C', None, (1.1, .4, .45), bev=.05); Bot((1.1, .3, .9), -10, 'happy', 1.1); g = ganshin((-.9, -.1, -.38), 30, M(p, 'sad')); g.bow(12).clasp(0).nod(16); light(160, .3); spot(.9, 420); W(0, 5.6, 1.1)
@shot
def _(p):
    dark('#2A2F4A', '#1B2038'); screen(.6, 1.6, 3.2, 1.9, '#22304F'); text("시청 기록", .2, '#FFFFFF', None, (.6, 1.25, 2.3), emit=.5)
    for i, t in enumerate(("운동 영상 (누워서)", "운동 영상 (누워서)", "운동 영상 (옆으로 누워서)")): box((2.8, .04, .34), '#CF2127' if i == 2 else '#3C5AA0', None, (.6, 1.3, 1.9-.42*i), bev=.02); text(t, .17, '#FFFFFF', None, (.6, 1.24, 1.9-.42*i), emit=.4)
    Bot((-1.8, 0, 0), 18, 'flat', 1.15).arm('r', 90, 10); light(280, .4); W(0, 5.8, 1.15)
@shot
def _(p): burst('#1E5BD6', '#3C7BF0'); g = ganshin((0, 0, .05*p), 0, 'open'); g.clasp(0 if p else 32); [box((.07, .04, .3+.1*p), '#8FE3FF', g.head, (k*.14, -.27, .1), bev=.03, emit=.5) for k in (-1, 1)]; day(); C(0, 3.5, 1.4)
# 축구
@shot
def _(p): pitch(); goal(); g = ganshin(mouth='grin'); g.lie((.85, .2, .22), 90); g.arm('r', 20, 10, 130); ball(.2, '#FFFFFF', None, (-1.9, -1, .2)); light(600, .7); W(0, 6.6, 1.1, 2)
@shot
def _(p):
    pitch(); goal(.9); g = ganshin((1.1, .3, 0), -18, 'open'); g.arm('l', 40, 70, 20).arm('r', 40, 70, 20)
    for i, (t, x, z, c) in enumerate((("평가", -2.3, 2.0, '#CF2127'), ("비교", -1.3, 1.15, '#1E5BD6'), ("실패", -2.5, .7, '#22252B'))): ball(.42, c, None, (x+.45*p, -.6, z)); text(t, .26, '#FFFFFF', None, (x+.45*p, -1.06, z), emit=.4)
    light(600, .7); W(-.3, 6.2, 1.15)
@shot
def _(p): pitch(); goal(); g = ganshin((0, 0, 0), 0, 'grin'); g.arm('l', 10, 48, 100).arm('r', 10, 48, 100).nod(8+4*p); [box((.28, .26, .28), '#58B86B', g.arms[k][1], (0, 0, -.34), bev=.08) for k in 'lr']; light(600, .7); camera((0, -3.9, .7), (0, 0, 1.2), 36)
@shot
def _(p):
    pitch(); screen(0, 2.95, 3.2, 1.15, '#15171B', 2.5); text("간신 0 : 0 인생", .38, '#FFE27A', None, (0, 2.35, 3.1), emit=.8); text("경기 시간 10년", .2, '#FF5A4A', None, (0, 2.35, 2.68), emit=.8); goal(0, .9)
    g = ganshin((0, .1, 0), 0, 'flat').beard(2, '#6B625A'); g.nod(-6, 12*p-6)
    for a in range(0, 91, 18): cyl(.006, 1.0, '#FFFFFF', None, (-1.64+.5*math.sin(R(a)), .88, 1.95-.5*math.cos(R(a))), (0, -a, 0), seg=5)
    light(600, .7); W(0, 7, 1.6)
# 화요일
@shot
def _(p): room('#39415F', '#6B4A33', None, 20); table(); g = ganshin((0, .55, .12), 0, M(p, 'flat')); g.arm('r', 105, 4, 50).arm('l', 40, 0, 40); cyl(.03, .5, '#F2C230', g.arms['r'][1], (0, -.1, -.4), (60, 0, 0)); box((.7, .5, .02), '#FFF8E6', None, (-.1, -.45, .85), bev=0); box((.95, .04, .28), '#CF2127', g.head, (0, -.01, .44), bev=.02) if 0 else None; light(200, .35, amb=(.5, .6, 1)); spot(0, 300); camera((0, -3.9, 1.5), (0, 0, 1.35), 36)
@shot
def _(p):
    box((30, .1, 20), '#0E0B24', None, (0, 5, 0), bev=0)
    for i in range(13):
        m = .55+.34*i
        for a in range(24): box((m*.27, .1, .07), ['#4FC3F7', '#7B4FC9', '#1E5BD6'][(i+p) % 3], None, (m*math.cos(R(a*15)), 1.2-.0*i+(6-i)*.28, 1.3+m*math.sin(R(a*15))), (0, -a*15-90, 0), bev=0, emit=1.2)
    g = ganshin((0, 0, 1.0), 0, 'open'); g.root.rotation_euler = (R(-24), R(18-36*p), 0); g.root.scale = (.72,)*3; g.arm('l', 60, 100, 20).arm('r', 60, 100, 20); light(260, .2); W(0, 5, 1.35)
def five(p, talk):
    dark('#4A4A66', '#39415F')
    for i in range(5):
        x, y = -2.5+i*1.25, .2+.0*i; sofa(x, y+.25, '#56628F', .6); g = ganshin((x, y, .05), 0, ('open' if p else 'flat') if talk else 'flat'); g.root.scale = (.62,)*3; g.beard(i*2 if i < 3 else i+2, '#3A3430' if i < 3 else '#D8D8D8'); g.arm('r', 40, 0, 70); sign(f"{i+1}년 뒤", .17, .85, .3, '#F2C230', '#222222', None, (x, y+.4, 2.1))
    light(300, .5, amb=(.55, .65, 1)); W(0, 6.5, 1.0)
@shot
def _(p): five(p, True)
@shot
def _(p):
    room('#F1E8D6', '#D9A566', '#2F7D5B', 20); box((3.6, .08, 2.3), '#FFFFFF', None, (.7, 1.6, 1.75), bev=.03)
    for i in range(20): c = '#CF2127'; x, z = -.72+.7*(i % 5), 2.55-.52*(i//5); box((.62, .05, .44), '#FFE9E9', None, (x, 1.54, z), bev=.02); text("화", .28, c, None, (x, 1.5, z))
    ganshin((-1.9, -.1, 0), 22, M(p)).arm('r', 95+10*p, 20, 10); day(); W(-.1, 6.2, 1.35)
@shot
def _(p):
    dark('#4A4A66', '#39415F'); r = random.Random(5)
    for i in range(46): a = r.uniform(0, 1); z = r.uniform(.1, .95)*(1-a*.8); s = r.choice((-1, 1)); sign("내일", .17, .6, .28, r.choice(['#F2C230', '#F7CF55', '#FFFFFF']), '#CF2127', None, (s*a*2.6, r.uniform(-.5, .8), z), (r.randint(-30, 30), r.randint(-40, 40), r.randint(-30, 30)))
    g = ganshin((0, .1, .75), 0, M(p)).beard(5, '#E4E4E4'); g.arm('l', 30, 110+15*p, 10).arm('r', 30, 110+15*p, 10); light(330, .5, amb=(.6, .7, 1)); W(0, 6, 1.35)
@shot
def _(p):
    burst('#E8622C', '#F58A3C', y=3.5); g = ganshin((0, 0, .75+.15*p), 62, 'open'); g.bow(22).arm('l', 20, 120, 10).arm('r', 20, 120, 10)
    for i in range(4): cyl(.3-.06*i, .35, ['#FFE27A', '#FFB03A', '#F2602B', '#CF2127'][i], None, (-.42-.16*i, .1, .78+.15*p-.24*i), (0, 30, 0), r2=.1, emit=2)
    day(); W(0, 6.4, 1.5)
@shot
def _(p): park(); g = ganshin((0, 0, .5*(1-p)), 0, M(p)); g.arm('l', 20, 130, 5).arm('r', 20, 130, 5); light(520, .8); W(0, 6, 1.2)
@shot
def _(p): park(); box((3.4, 1.9, .03), '#F29CB0', None, (0, .1, .02), bev=0); g = ganshin(mouth=M(p)); g.lie((.55, .3, .25), 90); g.arm('l', 150, 20, 60).arm('r', 150, 20, 60); cat(1.35, -.3, .02, 30, True); light(520, .8); camera((.1, -4.2, 2.5), (.1, 0, .5), 36)
# AI님 금지
@shot
def _(p): room(w=20); Bot((1.1, 0, 0), -20, 'happy', 1.25); g = ganshin((-.9, 0, 0), 32, M(p)); g.bow(14).arm('l', 70+6*p, -8, 10).arm('r', 70+6*p, -8, 10); box((.5, .02, .6), '#FFF8E6', None, (-.1, -.55, 1.1), (0, 0, 30), bev=0); day(); W(0, 5.4, 1.1)
@shot
def _(p): burst('#1E5BD6', '#3C7BF0'); b = Bot((0, 0, .1), 0, 'happy', 1.5); b.arm('r', 120+15*p, 10); cyl(.05, .6, '#F2C230', b.arms['r'][0], (0, -.12, -.36), (70, 0, 0)); day(); camera((0, -3.7, 1.7), (0, 0, 1.5), 40)
@shot
def _(p):
    burst('#A01018' if p else '#CF2127', '#CF2127' if p else '#A01018'); sign("AI에게 맡기지 말 것", .33, 3.6, .7, '#FFFFFF', '#CF2127', None, (0, .8, 2.85)); [ball(.2, '#FFE27A' if (k > 0) == bool(p) else '#7A2A22', None, (k*2.3, .8, 2.85), emit=3 if (k > 0) == bool(p) else 0) for k in (-1, 1)]
    Bot((1.35, .2, 0), -14, 'sad', 1.1); ganshin((0, -.3, 0), 0, 'open').arm('l', 10, 88, 0).arm('r', 10, 88, 0); day(); W(.1, 6.3, 1.45)
@shot
def _(p): dark('#2B3350', '#232A44'); Bot((0, 0, .1), 0, 'sad', 1.5); light(150, .3, amb=(.5, .6, 1)); spot(0, 260); camera((0, -3.3, 1.9), (0, 0, 1.6), 42)
@shot
def _(p): room(w=20); Bot((1.2, 0, 0), -20, 'sad', 1.3); g = ganshin((-.75, 0, 0), 72, 'open'); g.bow(62+16*p).arm('l', 130, 0, 0).arm('r', 130, 0, 0); day(); W(.1, 5.2, 1.0)
@shot
def _(p):
    park(); box((1.9, 1, .12), '#F2C230', None, (.1, .2, .35), (0, -14, 0)); [cyl(.04, .4, '#FFFFFF', None, (x, -.1, .2)) for x in (-.6, .8)]; b = Bot((0, .2, .5), 0, 'flat', 1.15); b.root.rotation_euler = (R(-28), 0, 0); box((.8, .06, .2), '#15171B', b.head, (0, -.34, .37), bev=.03, rough=.1)
    cyl(.05, 2.5, '#FFFFFF', None, (1.5, .5, 1.25)); cyl(1.1, .45, '#CF2127', None, (1.5, .5, 2.55), r2=.05, seg=8); cyl(.12, .28, '#F28A2E', None, (-1.2, -.3, .14), r2=.16); light(520, .8); W(.2, 5.8, 1.3)
@shot
def _(p): burst('#CF2127', '#E2454B'); ganshin((0, 0, 0), 0, 'open').nod(0, 0, 8-16*p); day(); camera((0, -2.1-.25*p, 1.55), (0, 0, 1.5), 40)
# 알람
@shot
def _(p):
    room('#DCE8F5', '#D9A566', '#4FA3E0', 20); phone(.5, "쿵", "양심\n알람", .32, .5); g = ganshin(mouth='sad'); g.lie((1.0, -.35, .2), 90); g.arm('l', 60+20*p, 40, 10).arm('r', 60+20*p, 40, 10); [box((.5, .05, .05), '#CF2127', None, (.5+k*1.3, .2, 2.2), (0, k*30, 0)) for k in (-1, 1)]; day(); W(.1, 5.8, 1.1)
@shot
def _(p): burst('#22304F', '#2C3D63'); phone(0, "11:00", "지금 이걸 하면서\n뭘 피하고\n있지?", .17, .2, 3-6*p); day(); W(0, 4.9, 1.3)
@shot
def _(p):
    room('#E7DCC2', '#9A7B52', '#7A5A3A', 20); cyl(.5, .5, '#6B3A24', None, (.5, -.1, .25), r2=.72); cyl(.72, .5, '#6B3A24', None, (.5, -.1, .75), r2=.5); cyl(.42, .05, '#2B1710', None, (.5, -.1, 1.0)); cyl(.5, .45, '#6B3A24', None, (2.1, .9, .22), r2=.68); cyl(.68, .5, '#6B3A24', None, (2.1, .9, .7), r2=.4)
    for i in range(3): e = empty(None, (.3+.2*i, -.15-.035*i, 1.12+.06*i), (0, -20+20*i, 0)); box((.42, .03, .28), '#FFF8E6', e, bev=.01); box((.1, .04, .1), '#CF2127', e, (0, -.01, 0), (0, 45, 0), bev=.01)
    sign("답장 3주 숙성", .17, 1.15, .3, '#F2C230', '#222222', None, (.5, -.85, .5)); g = ganshin((-.95, 0, 0), 34, M(p)); g.bow(12).arm('r', 75, -10, 10+10*p).arm('l', 30, 10, 40); day(); W(.1, 5.4, 1.1)
@shot
def _(p): burst('#7B4FC9', '#8F66D8'); phone(0, "1:30", "지난 두 시간을\n누가 찍었다면\n넌 뭘 원하는\n사람 같아?", .165, .2, 6*p-3, '#CF2127'); day(); W(0, 4.9, 1.3)
@shot
def _(p):
    room(w=20); sofa(.5); g = lying(p, .68, .1, 1.3, 'sad'); g.arm('l', 170, 0, 0).arm('r', 170-8*p, 0, 0); cyl(.02, .9, '#FFFFFF', None, (-2.1, .2, .5), (0, 60, 0)); box((.26, .2, .34), '#FFFFFF', None, (-1.75, .1, .72), bev=.05); text("충전기", .2, '#CF2127', None, (-1.85, -.1, 1.15)); day(); W(-.3, 5.4, .95)
@shot
def _(p): room(w=20); Bot((0, 0, .5), 0, 'flat', 1.4); day(); camera((0, -3.2, .7), (0, 0, 1.75), 38)
@shot
def _(p): room(w=20); sofa(0); g = ganshin(mouth=M(p)); g.lie((.75, .1, .68), 90); g.clasp(0 if p else 34); box((.8, .8, .3), '#F2C230', None, (.55, .1, .72), bev=.12); day(); camera((-.2, -3.6, 2.5), (-.2, .1, .75), 38)
# 밤
def lamp(x=1, y=-.35): cyl(.14, .06, '#22304F', None, (x, y, .86)); cyl(.03, .5, '#22304F', None, (x, y, 1.1)); cyl(.22, .25, '#FFD45A', None, (x, y, 1.42), r2=.12, emit=1.2); l = bpy.data.lights.new("p", 'POINT'); l.energy = 40; l.color = (1, .75, .4); link(bpy.data.objects.new("p", l), None, (x-.2, y-.5, 1.5))
@shot
def _(p): room('#2E3554', '#6B4A33', None, 20); table(); g = ganshin((-.3, .55, .1), 0, M(p, 'flat')); g.arm('r', 48, -8, 40+12*p).arm('l', 48, -8, 40); lamp(); sign("되기 싫은 나", .24, 1.7, .5, '#5A6478', '#FFFFFF', None, (-1.5, 2, 2.7)); sign("되고 싶은 나", .24, 1.7, .5, '#F2C230', '#222222', None, (1.3, 2, 2.7)); night(); W(-.1, 6, 1.5)
def clock(x, z, t): box((1.5, .1, .6), '#15171B', None, (x, 1.9, z), bev=.06); text(t, .36, '#FF5A4A', None, (x, 1.82, z), emit=1.5)
@shot
def _(p):
    room('#2E3554', '#4A3A3A', None, 20); clock(-1.3, 2.3, "02:00"); g = ganshin((-.5, .3, -.35), 20, 'flat' if p else 'open'); g.bow(20).nod(-24, 0, 18); box((.9, .7, .35), '#CF2127', None, (1.0, -.2, .18), bev=.03); text("치킨", .26, '#FFFFFF', None, (1.0, -.57, .18)); [box((.3, .2, .18), '#C77B30', None, (.8+.2*i, -.2, .42), (0, i*25, 20*i), bev=.08) for i in range(3)]
    [text("Z", .2+.1*i, '#FFFFFF', None, (-.1+.25*i, 0, 1.6+.28*i+.06*p), (90, 12, 0), emit=.6) for i in range(3)]; night(); spot(.9, 160, (1, .8, .5)); W(.1, 5.2, 1.1)
@shot
def _(p):
    room('#2E3554', '#4A3A3A', None, 20); clock(-1.3, 2.3, "02:00"); box((2.6, 1.3, .4), '#FFFFFF', None, (0, .2, .35), bev=.1); box((.3, 1.4, 1.1), '#8A5A34', None, (-1.45, .2, .55)); box((.5, .8, .2), '#E9EDF2', None, (-1.0, .2, .62), bev=.08); g = ganshin(mouth='grin'); g.lie((.8, .2, .78), 90); box((1.5, 1.2, .36), '#4FA3E0', None, (.5, .2, .78), bev=.14)
    [text("Z", .2+.1*i, '#FFE27A', None, (.1+.3*i, 0, 1.35+.28*i+.06*p), (90, 12, 0), emit=.8) for i in range(3)]; night(); W(0, 5.2, 1.15)
@shot
def _(p): burst('#E8622C', '#F58A3C'); sign("야식 끊기", .42, 2.3, .8, '#22252B', '#FFFFFF', None, (0, .9, 3.0)); ganshin((0, 0, 0), 0, 'open').arm('r', 0, 140+15*p, 10).arm('l', 15, 45, 95); day(); W(0, 6.3, 1.55)
@shot
def _(p):
    burst('#22304F', '#2C3D63')
    for x, h, c, t, s in ((-.5, 1.18, '#8B95A8', "47.1%", "끊겠다"), (1.1, 1.47, '#F2C230', "58.9%", "하겠다")): box((1.0, .5, h), c, None, (x, .8, h/2), bev=.05); text(t, .4, '#FFFFFF', None, (x, .5, h+.32), emit=.4); text(s, .22, '#FFFFFF' if x < 0 else '#222222', None, (x, .5, .3))
    Bot((-2.1, 0, 0), 20, 'flat', 1.05).arm('r', 80+16*p, 10); day(); W(-.3, 5.9, 1.15)
@shot
def _(p):
    burst('#1FA38A', '#2DBBA0'); g = ganshin((-.9, 0, 0), 26, 'sad' if p else 'open'); g.bow(-12).arm('l', 20, 50, 70).arm('r', 60, 50, 50); cyl(.55, .08, '#FFFFFF', None, (.9, -.2, .8), r2=.65); cyl(.3, .76, '#22304F', None, (.9, -.2, .38)); r = random.Random(8)
    for i in range(6): box((.32, .26, .22), '#8CEBCB', None, (.65+.25*(i % 3), -.3+.2*(i//3), .95+.14*(i % 2)), (r.randint(0, 40), r.randint(0, 40), i*40), bev=.09); [ball(.025, '#4A2A1A', None, (.6+.28*(i % 3)+r.uniform(-.1, .1), -.44+.2*(i//3), 1.0+.1*(i % 2))) for _ in range(3)]
    sign("밤 9시 양치", .27, 1.9, .55, '#FFFFFF', '#1F7A55', None, (.9, .8, 2.3)); day(); W(0, 5.4, 1.2)
def gamebg():
    box((20, 10, .1), '#58B86B', None, (0, 0, -.05), bev=0); box((20, .1, 9), '#5FB4F0', None, (0, 3.4, 4), bev=0, emit=.3)
    for x, z in ((-3, 3), (2.8, 3.2), (.2, 3.6)): box((1.3, .2, .3), '#FFFFFF', None, (x, 3.1, z), bev=.1)
    for i in range(5): box((.7, .7, .7), '#B5723A', None, (-4.4+.72*i, 1.9, .35)); box((.7, .7, .7), '#B5723A', None, (4.4-.72*i, 1.9, .35)) if i < 3 else None
S.append(None)  # 모션그래픽: 시간 정하기 사례
@shot
def _(p):
    gamebg(); box((1.1, .9, .6), '#8B95A8', None, (.9, 0, .3), bev=.18); brush(None, (.9, -.05, .85), (0, 0, 0), 1.2); ball(.9, '#FFE27A', None, (.9, 1.5, 1.2), emit=.8+.6*p); ganshin((-1.1, 0, 0), 35, M(p)).arm('r', 60+10*p, 10, 10)
    e = sign("", .1, 1.9, .8, '#22304F', '#FFFFFF', None, (.9, 1.0, 2.75)); text("첫 번째 퀘스트", .17, '#F2C230', e, (0, -.05, .17)); text("칫솔 들기", .22, '#FFFFFF', e, (0, -.05, -.14)); day(); W(-.1, 6.2, 1.5)
@shot
def _(p):
    dark('#1B1440', '#241A55'); r = random.Random(p+3)
    for k in (-1, 1):
        x, z = k*1.6, 3.4
        for i in range(6): nx, nz = x+r.uniform(-.35, .35), z-.5; l = math.hypot(nx-x, nz-z); box((.06, .05, l), '#FFF2A0', None, ((x+nx)/2, 1.5, (z+nz)/2), (0, math.degrees(math.atan2(nx-x, nz-z)), 0), bev=0, emit=6); x, z = nx, nz
    g = ganshin((0, 0, 0), 0, 'open'); g.arm('r', 0, 152, 0).arm('l', 15, 50, 90); brush(None, (.8, -.1, 2.05), (0, 0, 0), .8); ball(.12, '#FFFFFF', None, (.8, -.2, 2.72), emit=8); light(280, .35, amb=(.6, .5, 1)); camera((0, -5, .5), (0, 0, 1.55), 34)
@shot
def _(p): gamebg(); text("Lv.1 → Lv.1".replace("→", "▶") if 0 else "Lv.1  >  Lv.1", .5, '#FFE27A', None, (0, 1.2, 2.75), emit=.5, ext=.04); Bot((.95, 0, 0), -10, 'flat', 1.2).arm('l', 150, 10); g = ganshin((-.95, 0, .12*p), 10, 'open'); g.arm('r', 0, 150, 0).arm('l', 0, 150, 0); brush(None, (-.17, -.1, 1.95+.12*p), (0, 0, 0), .7); confetti(50, 9, p); day(); W(0, 6.3, 1.5)
# 그래서
S.append(None)  # 모션그래픽: 듀오링고 사례
@shot
def _(p):
    dark('#16261B', '#1E3A28'); e = empty(None, (.5, 1.6, .1), (0, 3*p, 0)); G = '#58CC5A'; box((2.3, 1.1, 2.7), G, e, (0, 0, 1.4), bev=.5); box((1.2, .2, 1.0), '#B6F0A0', e, (0, -.5, .8), bev=.1)
    for k in (-1, 1): ball(.42, '#FFFFFF', e, (k*.48, -.45, 2.0), emit=.5); ball(.19, '#17181C', e, (k*.4, -.83, 1.95)); cyl(.3, .6, G, e, (k*.85, 0, 2.75), (0, k*20, 0), r2=.02, seg=4)
    cyl(.2, .35, '#F2A03D', e, (0, -.75, 1.72), (90, 0, 0), r2=.02, seg=4); g = ganshin((-.9, -.9, 0), 6, 'open'); g.root.scale = (.7,)*3; g.bow(-6).arm('l', 20, 60, 60).arm('r', 20, 60, 60).nod(0, 10*p-5); light(200, .35, (.8, 1, .85)); W(0, 5.8, 1.35)
@shot
def _(p): room(w=20); g = ganshin((0, 0, 0), 0, M(p)); g.bow(20).nod(18); day(); camera((0, -2.5, 1.9), (0, -.3, 1.4), 34)
@shot
def _(p):
    burst('#CF2127', '#E2454B'); g = ganshin((0, 0, 0), 0, 'open'); g.nod(0, 14-28*p); [box((.2, .12, 1.3), '#FFFFFF', None, (0, -.75-.02*(k > 0), .95), (0, k*45, 0), bev=.04) for k in (-1, 1)]; day(); W(0, 4.8, 1.25)
@shot
def _(p):
    park(); box((1.1, 4, .02), '#E8D3A0', None, (-.9, 1.6, .02), (0, 0, 28), bev=0); box((1.1, 4, .02), '#E8D3A0', None, (1.1, 1.6, .02), (0, 0, -28), bev=0); post(-2.0, "그냥 살던 나", '#8B95A8', '#FFFFFF', 1.5, .2, 1.5, .45, 0, .8); post(2.0, "되고 싶은 나", '#F2C230', '#222222', 1.7, .22, 1.6, .5, 0, .8)
    g = ganshin((.1, -.3, 0), 24, M(p)); g.arm('r', 30, 120, 0).arm('l', -20, 10, 20); e = brush(None, (.75, -.55, 1.75), (0, 10, 0), 1.0); box((.5, .03, .32), '#CF2127', e, (.3, 0, .5), (0, 0, 8*p), bev=.01); light(520, .8); W(0, 6, 1.2)
# 반전
@shot
def _(p): dark(); phone(.3, "쿵", "지난 두 시간을\n누가 찍었다면\n넌 뭘 원하는\n사람 같아?", .165, .6, 4*p-2, '#CF2127'); ganshin((-1.4, -.3, 0), 30, 'open').bow(-10).arm('l', 30, 60, 40).arm('r', 30, 60, 40); light(330, .4); W(-.3, 5.6, 1.25)
@shot
def _(p): burst('#F2B81F', '#F7CF55'); ganshin((0, 0, 0), 0, M(p)).arm('l', 10, 48, 100).arm('r', 10, 48, 100).nod(12); confetti(20, 11, p); day(); camera((0, -3.8, .8), (0, 0, 1.3), 38)
@shot
def _(p):
    dark(); screen(.5, 1.75, 3.5, 2.1, '#3C5AA0'); ball(.06, '#FF3A2A', None, (-.95, 1.25, 2.6), emit=4*p); text("녹화", .16, '#FFFFFF', None, (-.65, 1.25, 2.6), emit=.5); text("박수 7,200번", .3, '#FFE27A', None, (1.25, 1.2, 2.5), emit=.6)
    g = ganshin((-.2, 1.0, .72), 0, 'grin'); g.root.scale = (.68,)*3; g.clasp(0 if p else 34); Bot((-2.0, -.2, 0), 18, 'flat', 1.1).arm('r', 85, 10); light(340, .45); W(0, 5.9, 1.3)
@shot
def _(p):
    dark(); screen(0, 2.95, 3.6, 1.2, '#15171B'); text("AI님  7,200 : 0  나", .36, '#FFE27A', None, (0, 1.25, 2.95), emit=.8); g = ganshin((0, -.1, 0), 0, 'sad'); g.nod(-22).arm('l', 42, 0, 45).arm('r', 42, 0, 45-10*p); light(230, .35); W(0, 6.2, 1.5)
@shot
def _(p): dark('#1B2038', '#0C0F1C'); ganshin((0, 0, 0), 0, 'sad').nod(-10, 0, 3*p); light(30, .06); spot(0, 900); W(0, 7.4, 1.25, 2.2)
@shot
def _(p): dark('#1B2038', '#0C0F1C'); Bot((.95, 0, 0), -22, 'happy', 1.15).arm('l', 50+10*p, 8); ganshin((-.8, 0, 0), 24, 'sad').nod(6); light(70, .12); spot(0, 900); W(0, 5.2, 1.15)
@shot
def _(p): dark('#1B2038', '#0C0F1C'); g = ganshin((0, 0, 0), 8, M(p, 'sad')); [box((.06, .04, .22), '#8FE3FF', g.head, (.14, -.27, .12-.05*p), bev=.03, emit=.6)]; light(110, .15); spot(0, 700); C(0, 3.1, 1.45)
@shot
def _(p): dark('#1B2038', '#0C0F1C'); b = Bot((0, 0, .1), 0, 'happy', 1.5); b.arm('l', 78, -52 if p else 20).arm('r', 78, -52 if p else 20); light(110, .15); spot(0, 800); camera((0, -3.7, 1.5), (0, 0, 1.3), 40)
@shot
def _(p): burst('#F2B81F', '#FFE27A'); g = ganshin((0, 0, .18*p), 0, 'open'); g.clasp(0 if p else 36).nod(10); confetti(70, 13, p); day(); W(0, 4.9, 1.3)
@shot
def _(p): burst('#22304F', '#2C3D63'); phone(0, "9:00", "지금 이걸 하면서\n뭘 피하고\n있지?", .17, .2, 5-10*p); day(); W(0, 4.9, 1.3)
@shot
def _(p):
    room('#CFEAF0', '#9CCAD6', '#4FA3E0', 20); box((1.5, .06, 1.5), '#E9F8FF', None, (1.5, 2.4, 1.9), bev=.03, rough=.05); box((1.5, .7, .25), '#FFFFFF', None, (1.5, 1.7, .9), bev=.1); g = ganshin((-.1, 0, 0), 8, 'grin'); g.arm('r', 95, -24, 78+14*p).arm('l', 10, 48, 100); e = brush(g.head, (.22+.07*p, -.34, .12), (0, 90, 0), .6)
    for i in range(5): ball(.05+.02*(i % 3), '#FFFFFF', g.head, (-.12+.07*i, -.3, .08-.03*(i % 2)))
    day(); C(0, 3.9, 1.3)


if __name__ == '__main__': main(L)
