"""明快、有推进感的背景配乐（替换数二系列偏慢的 84 BPM 铺底）-> music.wav (48 kHz stereo)
    python music.py <seconds> [--style a|b] [--out music.wav]
  a：120 BPM，C 大调 Am–F–C–G，四拍底鼓 + 反拍镲 + 八分音符跳动贝斯 + 十六分琶音（默认）
  b：128 BPM，D 大调 Bm–G–D–A，更密的十六分贝斯和军鼓，能量更高
结构：前 4 小节只有铺底和琶音（滤波打开）；之后每 8 小节一段，第 4 段一次「小落差」（去鼓 2 小节）+ 军鼓滚奏回归，避免五分钟一成不变。
"""
import sys, argparse, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

ap = argparse.ArgumentParser(); ap.add_argument('dur', type=float); ap.add_argument('--style', default='a'); ap.add_argument('--out', default='music.wav')
o = ap.parse_args()
SR, DUR = 48000, o.dur
if o.style == 'b':
    BPM, ROOTS, Q3 = 128, [47, 43, 50, 45], [(0, 3, 7), (0, 4, 7), (0, 4, 7), (0, 4, 7)]   # Bm G D A
else:
    BPM, ROOTS, Q3 = 120, [45, 41, 48, 43], [(0, 3, 7), (0, 4, 7), (0, 4, 7), (0, 4, 7)]   # Am F C G
beat = 60 / BPM; bar = 4 * beat; s16 = beat / 4
n = int(SR * DUR) + SR; L = np.zeros(n); R = np.zeros(n)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
rng = np.random.default_rng(7)
nbars = int(DUR / bar) + 1

def section(b):          # 0 = intro, 1 = normal, 2 = breakdown（去鼓）
    if b < 4: return 0
    k = (b - 4) % 32
    return 2 if k in (24, 25) else 1

def put(sig, t0, gl, gr):
    a = int(t0 * SR); m = min(len(sig), n - a)
    if m > 0: L[a:a + m] += sig[:m] * gl; R[a:a + m] += sig[:m] * gr

def env(ln, a, d):
    tt = np.arange(ln) / SR; return np.minimum(1, tt / max(a, 1e-4)) * np.exp(-tt / d)

def saw(f, tt, k=8):
    return sum(np.sin(2 * np.pi * f * j * tt) / j for j in range(1, k + 1)) * 0.6

# ---------- 鼓 ----------
def kick():
    ln = int(0.32 * SR); tt = np.arange(ln) / SR
    f = 50 + 90 * np.exp(-tt * 28); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-tt * 9) * 0.9 + rng.standard_normal(ln) * np.exp(-tt * 300) * 0.08
def clap():
    ln = int(0.22 * SR); tt = np.arange(ln) / SR
    x = rng.standard_normal(ln) * (np.exp(-tt * 22) + 0.6 * np.exp(-((tt - 0.012) % 0.011) * 400) * (tt < 0.035))
    return sosfilt(butter(2, [900, 6000], 'bp', fs=SR, output='sos'), x) * 0.55
def hat(open_=False):
    ln = int((0.16 if open_ else 0.04) * SR); tt = np.arange(ln) / SR
    x = rng.standard_normal(ln) * np.exp(-tt * (18 if open_ else 90))
    return sosfilt(butter(2, 8000, 'hp', fs=SR, output='sos'), x) * (0.22 if open_ else 0.14)
K, C, HC, HO = kick(), clap(), hat(), hat(True)

duck = np.ones(n)          # 底鼓侧链：铺底和贝斯在每拍开头让一下，制造「呼吸感」
for b in range(nbars):
    sec = section(b); t_bar = b * bar
    if t_bar >= DUR: break
    if sec == 1:
        for q in range(4):
            t = t_bar + q * beat; put(K, t, 0.5, 0.5)
            a = int(t * SR); m = min(int(0.22 * SR), n - a)
            if m > 0: duck[a:a + m] = np.minimum(duck[a:a + m], 0.35 + 0.65 * np.linspace(0, 1, m) ** 1.5)
            if q in (1, 3): put(C, t, 0.5, 0.5)
            put(HO, t + beat / 2, 0.35, 0.65)
        for k in range(16):
            if k % 2 == 1 or o.style == 'b': put(HC * (0.7 + 0.3 * (k % 4 == 2)), t_bar + k * s16, 0.6, 0.4)
        if o.style == 'b' and b % 2 == 1: put(C * 0.35, t_bar + 3.75 * beat, 0.5, 0.5)
    if section(b + 1) == 1 and sec != 1:          # 回到正段前一小节：军鼓滚奏
        for k in range(16):
            if k >= 8 or sec == 0: put(C * (0.15 + 0.5 * k / 16), t_bar + k * s16, 0.5, 0.5)

# ---------- 和声：铺底 + 贝斯 + 琶音 ----------
for b in range(nbars):
    t_bar = b * bar
    if t_bar >= DUR: break
    ci = (b // 2) % 4; r0 = ROOTS[ci]; tri = [r0 + 12 + x for x in Q3[ci]]
    sec = section(b)
    # 铺底：每两小节一个和弦，锯齿 + 低通
    if b % 2 == 0:
        ln = int(2 * bar * SR) + int(0.3 * SR); tt = np.arange(ln) / SR
        e = np.minimum(1, tt / 0.15) * np.minimum(1, (ln / SR - tt) / 0.3)
        pad = sum(saw(mid(m + 12) * (1 + d), tt, 6) for m in tri for d in (-0.003, 0.003))
        pad = sosfilt(butter(2, 2600 if sec else 900 + 300 * b, 'lp', fs=SR, output='sos'), pad) * e * 0.035
        put(pad, t_bar, 0.5, 0.5)
    # 贝斯：八分音符根音-八度跳（b 风格十六分）
    if sec != 0:
        step = s16 if o.style == 'b' else beat / 2; cnt = int(round(bar / step))
        for k in range(cnt):
            m = r0 - 12 + (12 if (k % 2 == 1 and o.style == 'a') else 0)
            ln = int(step * 0.9 * SR); tt = np.arange(ln) / SR
            v = sosfilt(butter(2, 700, 'lp', fs=SR, output='sos'), saw(mid(m), tt, 10)) * env(ln, 0.004, 0.12) * 0.22
            put(v, t_bar + k * step, 0.5, 0.5)
    # 琶音：十六分，明亮的方波拨弦，左右交替
    pat = [0, 1, 2, 1, 0, 2, 1, 2] if o.style == 'a' else [0, 2, 1, 2, 0, 1, 2, 1]
    for k in range(16):
        m = tri[pat[k % 8]] + 12 + (12 if k % 8 == 6 else 0)
        ln = int(0.25 * SR); tt = np.arange(ln) / SR; f = mid(m)
        v = (np.sign(np.sin(2 * np.pi * f * tt)) * 0.35 + np.sin(2 * np.pi * f * tt)) * env(ln, 0.002, 0.07)
        v = sosfilt(butter(2, 5000, 'lp', fs=SR, output='sos'), v) * 0.05 * (1.15 if k % 4 == 0 else 0.85)
        pan = 0.3 if k % 2 else 0.7
        put(v, t_bar + k * s16, 1 - pan, pan)

# 铺底和贝斯走侧链（近似：整轨乘以 duck，鼓本身影响很小）
L *= duck; R *= duck
for dl, g in ((beat * 0.75, 0.18),):           # 附点八分延迟，增加律动
    d = int(dl * SR); L[d:] += g * R[:-d]; R[d:] += g * L[:-d]
L = L[:int(SR * DUR)]; R = R[:int(SR * DUR)]
m = len(L); fade = np.ones(m); fi = int(1.5 * SR); fo = int(5 * SR)
fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
out = np.stack([L, R], 1) * fade[:, None]
out /= np.abs(out).max() / 0.85
wavfile.write(o.out, SR, (out * 32767).astype(np.int16))
print('wrote', o.out, DUR, 'style', o.style, BPM, 'BPM')
