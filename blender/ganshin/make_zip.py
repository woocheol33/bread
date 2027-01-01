"""맥북으로 넘길 압축파일 만들기.  python make_zip.py <출력.zip>"""
import sys, os, glob, zipfile
B = os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..'); P = f'{B}/ganshin/PC용'; V = f'{B}/ganshin/v2'; T = 'AI간신_맥북용'; L = []
def add(f, a): L.append((f, f'{T}/{a}'))
add(f'{P}/읽어주세요.md', '읽어주세요.md')
for f in glob.glob(f'{P}/*.command'): add(f, os.path.basename(f))
for e in '1234':
    for f in sorted(glob.glob(f'{P}/{e}편/컷/???.mp4')): add(f, f'{e}편/컷/{os.path.basename(f)}')
    add(f'{P}/{e}편/목소리_여기에/여기에_음성을_넣으세요.txt', f'{e}편/목소리_여기에/여기에_음성을_넣으세요.txt'); add(f'{V}/ep{e}_타입캐스트_한목소리.txt', f'{e}편/대본_타입캐스트.txt'); add(f'{V}/ep{e}_내레이션_대본.md', f'{e}편/대본_번호와_출처.md')
for f in glob.glob(f'{B}/blender/ganshin/*.py'): add(f, f'도구/blender/ganshin/{os.path.basename(f)}')
for n in ('BlackHanSans', 'DoHyeon'): add(f'{B}/blender/honey_adele/fonts/{n}-Regular.ttf', f'도구/blender/honey_adele/fonts/{n}-Regular.ttf')
for f in glob.glob(f'{V}/*.json'): add(f, f'도구/ganshin/v2/{os.path.basename(f)}')
with zipfile.ZipFile(sys.argv[1], 'w') as z:
    for f, a in sorted(L, key=lambda q: q[1]):
        assert os.path.exists(f), f; z.write(f, a, zipfile.ZIP_STORED if f.endswith('.mp4') else zipfile.ZIP_DEFLATED)
print(len(L), '파일', round(os.path.getsize(sys.argv[1])/2**20), 'MB')
