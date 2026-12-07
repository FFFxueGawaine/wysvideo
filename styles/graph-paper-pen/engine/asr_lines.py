# 逐句识别 voice/NNN.wav（不把原稿当提示），输出原稿 vs 识别
import os, sys, json, glob, io
import torch; os.add_dll_directory(os.path.join(os.path.dirname(torch.__file__), 'lib'))
from faster_whisper import WhisperModel
dev = 'cpu' if '--cpu' in sys.argv else 'cuda'
m = WhisperModel('medium', device=dev, compute_type='int8' if dev == 'cpu' else 'float16')
lines = {x['n']: x['tts'] for x in json.load(io.open('script.json', encoding='utf-8'))}
out = []
for f in sorted([f for f in glob.glob('voice/[0-9][0-9][0-9].wav') if (not [a for a in sys.argv[1:] if a != '--cpu']) or os.path.basename(f)[:3] in sys.argv[1:]]):
    n = int(os.path.basename(f)[:3])
    segs, _ = m.transcribe(f, language='zh', condition_on_previous_text=False, initial_prompt='以下是普通话的句子。')
    r = ''.join(s.text for s in segs)
    out.append(f'{n:03d} 稿：{lines[n]}\n    识：{r}\n')
io.open('asr_redo.txt' if [a for a in sys.argv[1:] if a != '--cpu'] else 'asr.txt', 'w', encoding='utf-8').write('\n'.join(out)); print('\n'.join(out))
