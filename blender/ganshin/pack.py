"""N편 묶음 만들기: 대본 txt/md, 자막, 컷 영상, 더블클릭 실행 파일.  python pack.py <편> <프레임폴더> [완성본.srt]
프레임이 다 나온 컷만 영상으로 만든다."""
import sys, os, glob, shutil, subprocess, importlib
from concurrent.futures import ThreadPoolExecutor
ep, fr = sys.argv[1:3]; srt = (sys.argv+[None])[3]; R = os.path.abspath(f'{os.path.dirname(os.path.abspath(__file__))}/../../ganshin'); m = importlib.import_module('v2_narr'+('' if ep == '1' else ep)); P = f'{R}/PC용'
title = m.__doc__.split('\n')[0].split('. ', 1)[1].replace(' (간신 내레이션)', ''); L = [(i+1, t, s) for i, (_, t, s) in enumerate(m.N)]
open(f'{R}/v2/ep{ep}_타입캐스트_한목소리.txt', 'w').write('\n'.join(t for _, t, _ in L if t)+'\n')
open(f'{R}/v2/ep{ep}_내레이션_대본.md', 'w').write(f'# {ep}편. {title} (간신 혼자 말하는 내레이션)\n\n'+'\n'.join(f'{i}. '+(t or '(말 없이 그림만)')+(f'  \n   출처: {s}' if s else '') for i, t, s in L)+'\n')
srt and shutil.copy(srt, f'{R}/v2/ep{ep}_자막.srt'); d = f'{P}/{ep}편/컷'; os.makedirs(d, exist_ok=True); v = f'{P}/{ep}편/목소리_여기에'; os.makedirs(v, exist_ok=True)
if ep != '1': shutil.copy(f'{P}/1편/목소리_여기에/여기에_음성을_넣으세요.txt', v); shutil.copy(f'{P}/1편_만들기.command', f'{P}/{ep}편_만들기.command')
def cut(i): subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '12', '-i', f'{fr}/{i:03d}_%03d.jpg', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-threads', '1', f'{d}/{i:03d}.mp4'], check=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(cut, [i for i, _, _ in L if len(glob.glob(f'{fr}/{i:03d}_???.jpg')) >= round(m.dur(i-1)*12)]))
print(ep, title, len(glob.glob(d+'/*.mp4')), '컷')
