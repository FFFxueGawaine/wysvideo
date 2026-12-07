# 用法（wy pick 调用，cwd = 阶段目录）：python pick_best.py <语速> 句号…
# 对指定句子多配几次，用 Whisper 识别，和原稿相似度最高的那版留作 voice/NNN.wav
import os, sys, json, io, re, subprocess, shutil, difflib
import torch; os.add_dll_directory(os.path.join(os.path.dirname(torch.__file__), 'lib'))
from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cuda', compute_type='float16')
L = {x['n']: x['tts'] for x in json.load(io.open('script.json', encoding='utf-8'))}
D2='零一二三四五六七八九'
norm = lambda s: re.sub(r'[\s，。：；！？、,.?!:;…]', '', re.sub(r'\d', lambda m: D2[int(m.group(0))], s.lower().replace('-', '负')))
def asr(f):
    segs, _ = m.transcribe(f, language='zh', condition_on_previous_text=False, initial_prompt='以下是普通话的句子。')
    return ''.join(s.text for s in segs)
W = os.getcwd().replace(os.sep, '/')
SPEED = sys.argv[1]
for n in map(int, sys.argv[2:]):
    best = None
    if os.path.exists(f'voice/{n:03d}.wav'):
        shutil.copy(f'voice/{n:03d}.wav', f'voice/orig_{n:03d}.wav'); r = asr(f'voice/orig_{n:03d}.wav'); best = (difflib.SequenceMatcher(None, norm(L[n]), norm(r)).ratio(), f'voice/orig_{n:03d}.wav'); print(f'{n:03d}-orig {best[0]:.2f} {r}', flush=True)
    for k in range(3):
        if best and best[0] > 0.95: break
        out = f'voice/cand_{n:03d}_{k}.wav'
        for p in (out, out[:-4] + '.json'):
            if os.path.exists(p): os.remove(p)
        for tr in range(6):
          subprocess.run([r'D:/AI Video/07-音频与配音/TTS/.venv/Scripts/python.exe', '-X', 'utf8', 'D:/AI Video/07-音频与配音/TTS/speak.py', '--dialogue', f'{W}/dlg/{n:03d}.json', '--speed', SPEED, '--output', f'{W}/{out}'], capture_output=True)
          if os.path.exists(out): break
          import time; time.sleep(20)
          for p in (out, out[:-4] + '.json', out[:-4] + '.pending.wav'):
            if os.path.exists(p): os.remove(p)
        if not os.path.exists(out): print(n, k, 'FAIL'); continue
        r = asr(out); sc = difflib.SequenceMatcher(None, norm(L[n]), norm(r)).ratio()
        print(f'{n:03d}-{k} {sc:.2f} {r}', flush=True)
        if not best or sc > best[0]: best = (sc, out)
        if sc > 0.95: break
    if best:
        shutil.copy(best[1], f'voice/{n:03d}.wav'); print(f'{n:03d} keep {best[1]} {best[0]:.2f}')
