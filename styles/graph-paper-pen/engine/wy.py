# -*- coding: utf-8 -*-
"""方格纸红蓝笔（graph-paper-pen）· 统一入口。需要 Python 3.10+（numpy、scipy、Pillow）、Node 22+、ffmpeg、Chrome/Edge。
wy.cmd / wy 默认用 D:/Miniconda/envs/ag/python.exe，可用环境变量 WY_PY 换。

  wy new <片名> [--date 2026-12-07] [--sample 10-25]   建工程：ep.json、文案v1.md 模板、样片/、正片/
  wy parse  <阶段目录>                                 文案 → script.json（样片只取 ep.json 的 sample 句号）
  wy voice  <阶段目录> [句号…]                         配缺的句子（服务没开就启动，锁超时重试）
  wy asr    <阶段目录> [句号…]                         逐句 Whisper 识别，原稿 vs 识别 → asr.txt / asr_redo.txt
  wy pick   <阶段目录> 句号…                           重配三选一：识别最像原稿的一版留下
  wy build  <阶段目录> [--est]                         时间轴 data.js + voice.wav + 字幕 out/<名>.srt
  wy page   <阶段目录>                                 scenes/*.part.html + fig/*.js → page.html
  wy shots  <阶段目录> 句号:比例 …                     单帧 → shots/ + 两列拼图 sheet.jpg
  wy mix    <阶段目录>                                 BGM（音量见 ep.json）+ 旁白侧链压低 → mix.wav
  wy render <阶段目录> [--chunk 90]                    分段渲染、拼接、合混音 → out/<名>.mp4
  wy status <阶段目录>                                 配音、页面、混音、成品进度
  wy stop                                              关 TTS 服务并确认 9872 不再监听

阶段目录 = 某期的 样片/ 或 正片/（可写相对路径）。句号一律用文案里的真实句号，样片和正片共用。
"""
import io, os, re, sys, json, glob, shutil, subprocess, wave, datetime, difflib

ENGINE = os.path.dirname(os.path.abspath(__file__))
STYLE = os.path.dirname(ENGINE)
# 本机路径：默认是作者机器上的布局，别的机器用环境变量覆盖
ENV = os.environ.get
ROOT = ENV('WY_ROOT', 'D:/AI Video')                                   # 工作区根目录，新工程建在 <ROOT>/01-视频工程
TTS = ENV('WY_TTS', ROOT + '/07-音频与配音/TTS')                       # 带 speak.py / run.py 的 GPT-SoVITS 配音工程
TTS_PY = ENV('WY_TTS_PY', TTS + '/.venv/Scripts/python.exe')           # 跑 speak.py 的 python
ASR_PY = ENV('WY_ASR_PY', TTS + '/GPT-SoVITS-v5/.venv/Scripts/python.exe')   # 有 faster_whisper + CUDA 的 python
AG_PY = ENV('WY_PY', sys.executable)                                   # 跑 music.py 的 python（numpy、scipy）
CN = '零一二三四五六七八九'

def rd(p): return io.open(p, encoding='utf-8').read()
def wr(p, s): io.open(p, 'w', encoding='utf-8').write(s)
def jload(p): return json.load(io.open(p, encoding='utf-8'))
def jdump(o, p): wr(p, json.dumps(o, ensure_ascii=False, indent=1))
def die(m): sys.exit('wy: ' + m)

def stage(a):
    d = os.path.abspath(a)
    if not os.path.isdir(d): die('没有这个目录 ' + a)
    return d
def ep_of(d):
    p = os.path.join(os.path.dirname(d), 'ep.json')
    if not os.path.exists(p): die('找不到 ' + p)
    e = jload(p); e['_root'] = os.path.dirname(d); e['_stage'] = os.path.basename(d)
    return e
def outname(e):
    return e['out_name'] + ('_样片' if e['_stage'] == '样片' else '')
def rng(s):
    a, b = s.split('-'); return int(a), int(b)
def script(d): return jload(os.path.join(d, 'script.json'))
def dur_of(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).decode())
def duration(d): return jload_js(os.path.join(d, 'data.js'))['duration']
def jload_js(p):
    s = rd(p); return json.loads(s[s.index('{'):s.rindex('}') + 1])
def port_open():
    out = subprocess.run(['netstat', '-ano'], capture_output=True, text=True, errors='ignore').stdout
    return re.search(r'127\.0\.0\.1:9872\s+\S+\s+LISTENING', out) is not None

# ---------------- 数字、读音 ----------------
def num(n):
    n = int(n)
    if n < 10: return CN[n]
    if n < 20: return '十' + (CN[n % 10] if n % 10 else '')
    if n < 100: return CN[n // 10] + '十' + (CN[n % 10] if n % 10 else '')
    if n < 1000:
        r = n % 100; t = CN[n // 100] + '百'
        if r == 0: return t
        if r < 10: return t + '零' + CN[r]
        return t + ('一' if r < 20 else '') + num(r)
    return ''.join(CN[int(c)] for c in str(n))
def to_tts(s, e):
    s = s.replace('“', '').replace('”', '').replace('"', '')
    s = re.sub(r'20\d\d', lambda m: ''.join(CN[int(c)] for c in m.group(0)), s)
    s = re.sub(r'(\d+)\.(\d+)', lambda m: num(m.group(1)) + '点' + ''.join(CN[int(c)] for c in m.group(2)), s)
    for a, b in e.get('tts_replace', []): s = s.replace(a, b)
    s = re.sub(r'(\d)([A-Za-z])', r'\1 \2', s)
    s = re.sub(r'\d+', lambda m: num(m.group(0)), s)
    return re.sub(r'\s+', ' ', s).strip()

# ---------------- new ----------------
def cmd_new(a):
    name = a[0]; date = datetime.date.today().isoformat()
    if '--date' in a: date = a[a.index('--date') + 1]
    base = a[a.index('--base') + 1] if '--base' in a else os.path.join(ROOT, '01-视频工程')   # --base 只用于测试
    root = os.path.join(base, name, date + '_v1')
    if os.path.exists(root): die('已存在 ' + root)
    shutil.copytree(os.path.join(STYLE, 'template'), root)
    e = jload(os.path.join(root, 'ep.json'))
    sample = a[a.index('--sample') + 1] if '--sample' in a else e['sample']
    e['title'] = name; e['out_name'] = name; e['sample'] = sample
    jdump(e, os.path.join(root, 'ep.json'))
    for p in glob.glob(os.path.join(root, '**', '*.*'), recursive=True):
        if p.endswith(('.md', '.html', '.js')):
            wr(p, rd(p).replace('{{片名}}', name).replace('{{日期}}', date).replace('{{样片}}', sample))
    print(root)
    print('下一步：写 文案v1.md → wy parse 样片 → 画样片 scenes/ → wy voice 样片 → wy asr 样片 → wy build 样片 → wy page 样片 → wy shots 样片 …')

# ---------------- parse ----------------
def cmd_parse(a):
    d = stage(a[0]); e = ep_of(d)
    src = os.path.join(e['_root'], e.get('script', '文案v1.md'))
    out, chap, title = [], False, ''
    for raw in io.open(src, encoding='utf-8'):
        s = raw.strip()
        if s.startswith('## ') or s.startswith('### '): chap = True; title = re.sub(r'^#+\s*', '', s); continue   # 章、节标题前多留 1.2 s 换场
        m = re.match(r'^(\d+)\.\s+(.*)$', s)
        if not m: continue
        say = m.group(2).replace('【停】', '').strip(); n = int(m.group(1))
        o = {'n': n, 'say': say, 'tts': e.get('tts_override', {}).get(str(n)) or to_tts(say, e), 'stop': '【停】' in m.group(2)}
        if chap: o['chap'] = title; chap = False
        if re.search('[A-Za-z]', o['tts']): o['lang'] = '中英混合'
        out.append(o)
    ns = [o['n'] for o in out]
    if ns != list(range(1, len(ns) + 1)): die('句号不连续：%s' % [n for i, n in enumerate(ns) if n != i + 1][:5])
    if e['_stage'] == '样片':
        a0, b0 = rng(e['sample']); out = [o for o in out if a0 <= o['n'] <= b0]
        out[0]['chap'] = out[0].get('chap') or '样片'
    old = {}
    if os.path.exists(os.path.join(d, 'script.json')): old = {o['n']: o for o in script(d)}
    os.makedirs(os.path.join(d, 'voice'), exist_ok=True)
    stale = []
    for o in out:   # 改过稿的句子：旧配音移走，等重配
        f = os.path.join(d, 'voice', '%03d.wav' % o['n'])
        if o['n'] in old and old[o['n']]['tts'] != o['tts'] and os.path.exists(f):
            os.replace(f, f[:-4] + '.old.wav'); stale.append(o['n'])
    reused = []
    smp = os.path.join(e['_root'], '样片')
    if e['_stage'] == '正片' and os.path.exists(os.path.join(smp, 'script.json')):
        S = {o['n']: o for o in script(smp)}
        for o in out:
            f = os.path.join(d, 'voice', '%03d.wav' % o['n']); g = os.path.join(smp, 'voice', '%03d.wav' % o['n'])
            if o['n'] in S and S[o['n']]['tts'] == o['tts'] and os.path.exists(g) and not os.path.exists(f):
                shutil.copy(g, f); reused.append(o['n'])
    jdump(out, os.path.join(d, 'script.json'))
    print('script.json %d 句（%d–%d）' % (len(out), out[0]['n'], out[-1]['n']))
    if reused: print('沿用样片配音：%s' % reused)
    if stale: print('文案改过、旧配音改名 .old.wav 待重配：%s' % stale)
    for o in out: print(o['n'], o.get('lang', ''), o['tts'])

# ---------------- voice ----------------
def write_dlg(d, e, o):
    os.makedirs(os.path.join(d, 'dlg'), exist_ok=True)
    x = {'voice': e.get('voice', 'wolaolaolao'), 'text': o['tts'], 'pause': 0}
    if 'lang' in o: x['language'] = o['lang']
    p = os.path.join(d, 'dlg', '%03d.json' % o['n']); wr(p, json.dumps([x], ensure_ascii=False)); return p
def speak(d, e, o, out):
    for p in (out, out[:-4] + '.json', out[:-4] + '.pending.wav'):
        if os.path.exists(p): os.remove(p)
    p = write_dlg(d, e, o)
    r = subprocess.run([TTS_PY, '-X', 'utf8', TTS + '/speak.py', '--dialogue', p.replace(os.sep, '/'), '--speed', str(e.get('speed', 0.9)), '--output', out.replace(os.sep, '/')], capture_output=True, text=True, errors='ignore')
    wr(out[:-4] + '.log', r.stdout + r.stderr)
    return os.path.exists(out) and os.path.getsize(out) > 1000
def ensure_service():
    if port_open(): return
    print('启动 TTS 服务…', flush=True)
    os.makedirs(TTS + '/logs', exist_ok=True)
    subprocess.Popen([TTS_PY, '-X', 'utf8', TTS + '/run.py'], cwd=TTS, stdout=open(TTS + '/logs/run_wy.log', 'w'), stderr=subprocess.STDOUT, creationflags=0x00000008 | 0x00000200)
    import time
    for _ in range(72):
        if port_open(): return
        time.sleep(5)
    die('TTS 服务 6 分钟没起来，看 ' + TTS + '/logs/run_wy.log')
def cmd_voice(a):
    d = stage(a[0]); e = ep_of(d); sel = set(map(int, a[1:]))
    L = [o for o in script(d) if not sel or o['n'] in sel]
    for k in range(8):
        miss = [o for o in L if not os.path.exists(os.path.join(d, 'voice', '%03d.wav' % o['n']))]
        if not miss: print('ALL VOICED %d 句' % len(L)); return
        print('第 %d 轮，缺 %s' % (k + 1, [o['n'] for o in miss]), flush=True)
        ensure_service()
        for o in miss:
            ok = speak(d, e, o, os.path.join(d, 'voice', '%03d.wav' % o['n']))
            print('%03d %s' % (o['n'], 'ok' if ok else 'FAIL'), flush=True)
    die('8 轮后仍有缺句，看 voice/*.log')

# ---------------- asr / pick（GPT-SoVITS-v5 的 python，有 faster_whisper + CUDA）----------------
def cmd_asr(a):
    d = stage(a[0]); subprocess.check_call([ASR_PY, '-X', 'utf8', os.path.join(ENGINE, 'asr_lines.py')] + a[1:], cwd=d)
def cmd_pick(a):
    d = stage(a[0]); e = ep_of(d)
    if not a[1:]: die('要写句号：wy pick 正片 12 19')
    S = {o['n']: o for o in script(d)}
    for n in map(int, a[1:]): write_dlg(d, e, S[n])
    ensure_service()
    subprocess.check_call([ASR_PY, '-X', 'utf8', os.path.join(ENGINE, 'pick_best.py'), str(e.get('speed', 0.9))] + a[1:], cwd=d)

# ---------------- build ----------------
def srt_t(x):
    ms = int(round(x * 1000)); return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
def cmd_build(a):
    d = stage(a[0]); e = ep_of(d); est = '--est' in a
    G = e.get('gaps', {}); g_line, g_stop, g_chap = G.get('line', 0.7), G.get('stop', 0.8), G.get('chapter', 1.2)
    L = script(d); t = 1.0; out = []; real = 0
    for i, l in enumerate(L):
        f = 'voice/%03d.wav' % l['n']; fp = os.path.join(d, f)
        if os.path.exists(fp) and os.path.getsize(fp) > 1000: du = dur_of(fp); real += 1
        elif est: du = len(re.sub(r'[\s，。：；！？、“”"（）()]', '', l['say'])) / 4.6
        else: die('缺配音 ' + f + '（先 wy voice，或 wy build --est 估时长）')
        if (l.get('chap') or l['n'] in e.get('breaks', [])) and i: t += g_chap
        out.append({'n': l['n'], 'say': l['say'], 'file': f, 'start': round(t, 3), 'dur': round(du, 3)})
        t += du + g_line + (g_stop if l.get('stop') else 0)
    dur = round(t + 3.5, 2)
    wr(os.path.join(d, 'data.js'), 'window.DATA = ' + json.dumps({'duration': dur, 'lines': out}, ensure_ascii=False) + ';\n')
    print('时长 %.2f s（%.2f 分）  已配音 %d/%d' % (dur, dur / 60, real, len(out)))
    os.makedirs(os.path.join(d, 'out'), exist_ok=True)
    wr(os.path.join(d, 'out', outname(e) + '.srt'), ''.join('%d\n%s --> %s\n%s\n\n' % (i + 1, srt_t(l['start']), srt_t(l['start'] + l['dur']), l['say']) for i, l in enumerate(out)))
    if real == len(out):
        sr = 32000; buf = bytearray(int(dur * sr) * 2)
        for l in out:
            w = wave.open(os.path.join(d, l['file']), 'rb')
            if w.getframerate() != sr: die('%s 采样率 %d，应为 32000' % (l['file'], w.getframerate()))
            data = w.readframes(w.getnframes()); w.close(); o = int(l['start'] * sr) * 2; buf[o:o + len(data)] = data
        tmp = os.path.join(d, 'v32.wav'); w = wave.open(tmp, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(buf)); w.close()
        subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-ar', '48000', '-ac', '2', os.path.join(d, 'voice.wav')]); os.remove(tmp)
        print('voice.wav、out/%s.srt' % outname(e))

# ---------------- page ----------------
def include(p, seen=()):
    s = rd(p)
    def rep(m):
        q = os.path.normpath(os.path.join(os.path.dirname(p), m.group(1).strip()))
        if q in seen: die('循环 include ' + q)
        return include(q, seen + (q,))
    return re.sub(r'^\s*(?:<!--|//)\s*@include\s+(.+?)\s*(?:-->)?\s*$', rep, s, flags=re.M)
def cmd_page(a):
    d = stage(a[0]); e = ep_of(d)
    def rel(p):   # 同盘写相对路径；跨盘（工程放在 C: 临时目录等）写 file:/// 绝对地址
        try: return os.path.relpath(p, d).replace(os.sep, '/')
        except ValueError:
            from pathlib import Path; return Path(p).resolve().as_uri()
    css = [rel(os.path.join(ENGINE, 'lib/katex/katex.min.css')), rel(os.path.join(ENGINE, 'theme.css')), rel(os.path.join(ENGINE, 'page.css'))]
    for p in (os.path.join(e['_root'], 'style.css'), os.path.join(d, 'style.css')):
        if os.path.exists(p): css.append(rel(p))
    parts = sorted(glob.glob(os.path.join(d, 'scenes', '*.part.html')))
    if not parts: die('scenes/ 里没有 *.part.html')
    figs = sorted(glob.glob(os.path.join(d, 'fig', '*.js')))
    body = '\n'.join(include(p) for p in parts)
    js = '\n'.join(include(p) for p in figs)
    route = e.get('route_html', '')
    page = ('<!doctype html><html><head><meta charset="utf-8">\n'
            + ''.join('<link rel="stylesheet" href="%s">\n' % c for c in css)
            + '<script src="%s"></script>\n<script src="data.js"></script>\n' % rel(os.path.join(ENGINE, 'lib/katex/katex.min.js'))
            + '</head><body><div id="stage">\n' + body + '\n' + route
            + '\n<div id="sub" style="opacity:1"><span id="subt"></span></div>\n</div>\n'
            + '<script src="%s"></script>\n<script>\n%s\n</script>\n</body></html>\n' % (rel(os.path.join(ENGINE, 'runtime.js')), js))
    wr(os.path.join(d, 'page.html'), page)
    print('page.html  %d 场  %d 个图脚本' % (body.count('class="scene"'), len(figs)))

# ---------------- shots / mix / render ----------------
def node(args, d, **kw): return subprocess.run(['node', os.path.join(ENGINE, 'export.mjs'), '--dir', d] + args, **kw)
def cmd_shots(a):
    d = stage(a[0]); D = jload_js(os.path.join(d, 'data.js')); LNm = {l['n']: l for l in D['lines']}
    ts = []
    for s in a[1:]:
        n, f = (s.split(':') + ['0.5'])[:2]; l = LNm[int(n)]; ts.append('%.2f' % (l['start'] + l['dur'] * float(f)))
    for f in glob.glob(os.path.join(d, 'shots', '*.jpg')): os.remove(f)
    node(['--shots', ','.join(ts)], d, check=True, stdout=subprocess.DEVNULL)
    from PIL import Image
    fs = sorted(glob.glob(os.path.join(d, 'shots', '*.jpg')), key=lambda f: float(os.path.basename(f)[1:-4]))
    W, H = 960, 540; r = (len(fs) + 1) // 2; s = Image.new('RGB', (W * 2, H * r), 'white')
    for i, f in enumerate(fs): s.paste(Image.open(f).resize((W, H)), ((i % 2) * W, (i // 2) * H))
    s.save(os.path.join(d, 'sheet.jpg'), quality=82); print(os.path.join(d, 'sheet.jpg'))
def cmd_mix(a):
    d = stage(a[0]); e = ep_of(d); D = duration(d)
    subprocess.check_call([AG_PY, os.path.join(ENGINE, 'music.py'), str(D), '--style', e.get('music_style', 'a'), '--out', os.path.join(d, 'music.wav')])
    v = e.get('bgm_volume', 0.08)
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(d, 'voice.wav'), '-i', os.path.join(d, 'music.wav'), '-filter_complex',
        '[1:a]volume=%s[m];[0:a]asplit[v][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[md];[v][md]amix=inputs=2:duration=first:normalize=0,afade=t=out:st=%.2f:d=2[o]' % (v, D - 2),
        '-map', '[o]', '-ar', '48000', os.path.join(d, 'mix.wav')])
    print('mix.wav（BGM %s）' % v)
def cmd_render(a):
    d = stage(a[0]); e = ep_of(d); D = duration(d)
    chunk = float(a[a.index('--chunk') + 1]) if '--chunk' in a else 90.0
    pd = os.path.join(d, 'out', 'parts'); os.makedirs(pd, exist_ok=True)
    lst = []; i = 0; t = 0.0
    while t < D:
        t2 = min(t + chunk, D); f = os.path.join(pd, 'p%02d.mp4' % i)
        if not (os.path.exists(f) and os.path.getsize(f) > 0):
            for tr in (1, 2):
                print('段 %d  %.1f–%.1f  第 %d 次' % (i, t, t2, tr), flush=True)
                with open(os.path.join(pd, 'log%d.txt' % i), 'w') as lg:
                    try:
                        r = node(['--workers', str(e.get('workers', 5)), '--from', str(t), '--to', str(t2), '--out', f], d, stdout=lg, stderr=subprocess.STDOUT, timeout=900)
                        if r.returncode == 0 and os.path.exists(f): break
                    except subprocess.TimeoutExpired: pass
                if os.path.exists(f): os.remove(f)
            if not os.path.exists(f): die('段 %d 渲染失败，看 out/parts/log%d.txt' % (i, i))
        lst.append("file 'p%02d.mp4'" % i); i += 1; t = t2
    wr(os.path.join(pd, 'list.txt'), '\n'.join(lst) + '\n')
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(pd, 'list.txt'), '-c', 'copy', '-an', os.path.join(pd, 'video.mp4')])
    out = os.path.join(d, 'out', outname(e) + '.mp4')
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(pd, 'video.mp4'), '-i', os.path.join(d, 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out])
    print('DONE %s  %.1f s' % (out, dur_of(out)))
    print('改画面后只删受影响的 out/parts/pNN.mp4 再 render，其余段复用。')

def cmd_status(a):
    d = stage(a[0]); e = ep_of(d)
    L = script(d) if os.path.exists(os.path.join(d, 'script.json')) else []
    v = [o['n'] for o in L if os.path.exists(os.path.join(d, 'voice', '%03d.wav' % o['n']))]
    print('%s / %s' % (e['title'], e['_stage']))
    print('  文案句数 %d，已配音 %d，缺 %s' % (len(L), len(v), [o['n'] for o in L if o['n'] not in v][:20]))
    for f in ('data.js', 'page.html', 'voice.wav', 'mix.wav', 'out/%s.mp4' % outname(e)):
        p = os.path.join(d, f); print('  %-28s %s' % (f, datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%m-%d %H:%M') if os.path.exists(p) else '—'))
    print('  TTS 服务 9872：%s' % ('在监听（用完 wy stop）' if port_open() else '未运行'))
def cmd_stop(a):
    if not port_open(): print('9872 未监听'); return
    subprocess.run(['cmd', '/c', TTS.replace('/', '\\') + '\\停止小菲.cmd'], stdin=subprocess.DEVNULL, capture_output=True)
    import time
    for _ in range(12):
        if not port_open(): print('TTS 服务已停，9872 不再监听'); return
        time.sleep(2)
    die('9872 仍在监听，手动检查')

CMDS = {k[4:]: v for k, v in globals().items() if k.startswith('cmd_')}
if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in CMDS: print(__doc__); sys.exit(1)
    if sys.argv[1] not in ('new', 'stop') and len(sys.argv) < 3: die('要写阶段目录（样片 或 正片）')
    CMDS[sys.argv[1]](sys.argv[2:])
