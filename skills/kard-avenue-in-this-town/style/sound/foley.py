"""foley.py - synthesize world sounds for Video 30 (snow steps, wind, pencil, chewing, crowd, claps, crackle, paper, coins, gift rustle).
Writes 48 kHz stereo wav into fx/ next to this script (override with env ITT_FX)."""
import numpy as np, os
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, lfilter
SR = 48000; OUT = os.environ.get('ITT_FX', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fx')); os.makedirs(OUT, exist_ok=True)
R = np.random.default_rng(11)


def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def T(d): return np.arange(int(d * SR)) / SR
def norm(x, p=.9): return x / (np.abs(x).max() + 1e-9) * p
def pink(n):
    w = R.normal(size=n); b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]; a = [1, -2.494956002, 2.017265875, -0.522189400]
    return lfilter(b, a, w)
def brown(n): x = np.cumsum(R.normal(size=n)); return hp(x - np.convolve(x, np.ones(4801) / 4801, 'same'), 20)
def save(name, x, p=.9, stereo_w=0.):
    x = norm(x, p)
    if stereo_w:
        d = int(stereo_w * SR); y = np.concatenate([np.zeros(d), x[:-d]]); st = np.stack([x, .7 * x + .3 * y], 1)
    else: st = np.stack([x, x], 1)
    wavfile.write(f'{OUT}/{name}.wav', SR, (np.clip(st, -1, 1) * 32767).astype(np.int16))


def grains(d, rate, lo, hi, decay=.0015, amp_env=None):
    """dense tiny clicks = crunch / crackle texture"""
    n = int(d * SR); x = np.zeros(n); k = R.poisson(rate * d)
    pos = R.integers(0, n, k); amps = R.exponential(1, k)
    if amp_env is not None: amps *= amp_env[pos]
    np.add.at(x, pos, amps * R.choice([-1, 1], k))
    ir = np.exp(-np.arange(int(decay * 8 * SR)) / (decay * SR)) * R.normal(size=int(decay * 8 * SR))
    return bp(np.convolve(x, ir)[:n], lo, hi)


# --- snow footsteps (crunch), 6 variants
for v in range(6):
    d = .32; t = T(d)
    env = np.where(t < .02, t / .02, np.exp(-(t - .02) / (.06 + .02 * R.random())))
    cr = lp(grains(d, 9000, 500, 3500, .0008, env), 3000) * (1 + .3 * R.random())
    th = bp(R.normal(size=len(t)), 150, 450) * np.exp(-t / .025) * .5
    save(f'step{v}', cr + th, .9)

# --- indoor wooden steps (for nothing heavy; kept soft)
# --- wind: 12 s loop with gusts + soft whistle
d = 12; t = T(d); n = len(t)
g = .55 + .45 * np.sin(2 * np.pi * t / 5.3) * np.sin(2 * np.pi * t / 2.9 + 1)
w = lp(brown(n), 600) * g
f0 = 520 + 180 * np.sin(2 * np.pi * t / 4.1)                       # whistle
wh = bp(pink(n), 380, 900, 2) * (.25 + .25 * np.sin(2 * np.pi * t / 3.3) ** 2)
hs = bp(R.normal(size=n), 1800, 6000) * g ** 2
mid = np.zeros(n)
for a in range(0, n, SR // 4):
    c = 300 + 500 * (.5 + .5 * np.sin(2 * np.pi * a / SR / 3.7)); seg = bp(pink(min(SR // 4 + 4800, n - a)), c * .7, c * 1.4)
    mid[a:a + len(seg)] += seg * np.hanning(len(seg))
x = .6 * norm(w) + norm(mid * g) + .3 * norm(wh) + .12 * norm(hs)
fade = np.minimum(1, np.minimum(t / .5, (d - t) / .5)); save('wind', x * fade, .9, .011)

# --- room tone with fireplace / candle crackle: 10 s
d = 10; t = T(d); n = len(t)
hum = lp(pink(n), 300) * .5
crk = grains(d, 25, 1500, 9000, .0006) * 2.5 + grains(d, 6, 300, 3000, .004) * 1.5
save('room', (norm(hum) * .6 + norm(crk)) * np.minimum(1, np.minimum(t / .3, (d - t) / .3)), .9, .008)

# --- pencil writing: 4 s of strokes
d = 4; t = T(d); n = len(t); env = np.zeros(n); i = int(.05 * SR)
while i < n:
    L = int(R.uniform(.05, .17) * SR); gap = int(R.uniform(.02, .09) * SR)
    seg = np.sin(np.linspace(0, np.pi, min(L, n - i))) ** .6 * R.uniform(.6, 1)
    env[i:i + len(seg)] = seg; i += L + gap
scr = bp(R.normal(size=n), 1800, 5000) * (.6 + .4 * np.abs(np.sin(2 * np.pi * 37 * t)))
gr = grains(d, 400, 2000, 5000, .0004) * .8
save('pencil', (scr + gr) * env, .85)

# --- chewing / eating loop 3 s (crunchy bites ~4 Hz + mouth smacks)
d = 3; t = T(d); n = len(t); x = np.zeros(n)
for k, c in enumerate(np.arange(.05, d - .2, .24)):
    i = int((c + R.uniform(-.02, .02)) * SR); L = int(.18 * SR); tt = np.arange(L) / SR
    bite = grains(.18, 5000, 1200, 7000, .0006, np.exp(-tt / .04)) * .8 + lp(R.normal(size=L), 400) * np.exp(-tt / .03) * 1.5
    x[i:i + L] += bite[:n - i] * R.uniform(.6, 1)
save('chew', x, .85)
# single big chomp
d = .5; t = T(d); save('chomp', grains(d, 14000, 900, 8000, .0007, np.exp(-t / .07)) + 2.5 * bp(R.normal(size=len(t)), 60, 300) * np.exp(-t / .05), .95)

# --- crowd murmur (babble) 8 s and cheer 3 s
def babble(d, voices=14, bright=1.):
    t = T(d); n = len(t); x = np.zeros(n)
    for v in range(voices):
        f1 = R.uniform(350, 800) * bright; f2 = R.uniform(1000, 2200) * bright; rate = R.uniform(3.5, 6)
        syl = np.clip(np.sin(2 * np.pi * rate * t + R.uniform(0, 6)) + R.uniform(-.2, .4), 0, None) ** 1.5
        syl *= np.clip(np.sin(2 * np.pi * R.uniform(.2, .5) * t + R.uniform(0, 6)) + .6, 0, None)
        src = R.normal(size=n) * .4 + np.sign(np.sin(2 * np.pi * np.cumsum(R.uniform(110, 260) * (1 + .05 * np.sin(2 * np.pi * 3 * t))) / SR)) * .6
        x += (bp(src, f1 * .8, f1 * 1.2) + .6 * bp(src, f2 * .85, f2 * 1.15)) * syl
    return x
d = 8; t = T(d); save('crowd', babble(d) * np.minimum(1, np.minimum(t / .4, (d - t) / .4)), .9, .013)
d = 3; t = T(d)
ch = babble(d, 22, 1.25) * np.minimum(1, t / .12) * np.exp(-np.maximum(0, t - 1.2) * 1.2)
claps = grains(d, 40, 800, 5000, .006, np.minimum(1, t / .2) * np.exp(-np.maximum(0, t - 1.5) * 1.5)) * 6
yay = bp(R.normal(size=len(t)), 600, 3000) * np.minimum(1, t / .15) * np.exp(-np.maximum(0, t - .6) * 2.2) * 1.2
save('cheer2', norm(ch) + .7 * norm(claps) + .5 * norm(yay), .9, .015)
# "ooh" crowd (low vowel swell) 1.4 s
d = 1.4; t = T(d); o = babble(d, 16, .7) * np.sin(np.pi * np.minimum(1, t / d)) ** .8; save('ooh', o, .85, .012)

# --- paper: letter rustle 0.8 s, gift wrap tear 0.6 s, box lid pop
d = .8; t = T(d); save('rustle', grains(d, 900, 1500, 9000, .003, np.sin(np.pi * t / d)) + .3 * bp(R.normal(size=len(t)), 800, 4000) * np.sin(np.pi * t / d), .8)
d = .6; t = T(d); save('tear', grains(d, 3000, 1200, 9000, .0012, np.exp(-t / .2) * (t > .02)) + .5 * bp(R.normal(size=len(t)), 2000, 6000) * np.exp(-t / .12), .85)
d = .3; t = T(d); save('lid', 2 * bp(R.normal(size=len(t)), 150, 900) * np.exp(-t / .025) + grains(d, 2000, 1500, 6000, .001, np.exp(-t / .05)), .85)

# --- tokens: cardboard/coin drops on a cloth table (dull, short), 1 hit
for v in range(4):
    d = .25; t = T(d); f = R.uniform(2400, 3400)
    tick = np.sin(2 * np.pi * f * t) * np.exp(-t / .012) * .5 + bp(R.normal(size=len(t)), 300, 2500) * np.exp(-t / .015)
    save(f'tok{v}', lp(tick, 1600), .8)

# --- cardboard box handling (shop kid carries console box): soft thump
d = .3; t = T(d); save('box', bp(R.normal(size=len(t)), 90, 700) * np.exp(-t / .04), .8)
# --- lamp/marquee buzz 6 s
d = 6; t = T(d); save('buzz', (np.sin(2 * np.pi * 100 * t) + .4 * np.sin(2 * np.pi * 200 * t) + .2 * np.sign(np.sin(2 * np.pi * 100 * t))) * .3 + .2 * pink(len(t)) / 30, .4)
print('foley ok', sorted(os.listdir(OUT)))

# ---- v5: peaceful night city bed, soft claps, soft paper
d = 14; t = T(d); n = len(t)
air = bp(R.normal(size=n), 500, 2200, 1) * (.7 + .3 * np.sin(2 * np.pi * t / 6.1) ** 2)      # soft airy snow hush
breeze = bp(pink(n), 150, 700) * (.6 + .4 * np.sin(2 * np.pi * t / 7.7 + 1) ** 2)                 # gentle breeze, no howl
far = lp(brown(n), 160) * .5                                                                    # very distant city
x = .25 * norm(air) + norm(breeze)
save('night', x * np.minimum(1, np.minimum(t / .6, (d - t) / .6)), .9, .013)
d = 2.2; t = T(d)
cl = np.zeros(len(t))
for c in np.sort(R.uniform(0, 1.6, 26)):
    i = int(c * SR); L = int(.03 * SR); tt = np.arange(L) / SR
    cl[i:i + L] += bp(R.normal(size=L), R.uniform(900, 1400), R.uniform(2500, 4000)) * np.exp(-tt / .006) * R.uniform(.4, 1)
save('claps', cl * np.minimum(1, t / .1) * np.exp(-np.maximum(0, t - 1.1) * 2), .8, .01)
d = .45; t = T(d); save('papersoft', lp(grains(d, 700, 1200, 7000, .003, np.sin(np.pi * t / d) ** 1.5), 5000) + .2 * bp(R.normal(size=len(t)), 700, 3000) * np.sin(np.pi * t / d) ** 2, .6)
# quieter room: candle crackle only, tiny hum
d = 10; t = T(d); n = len(t)
save('room2', (norm(lp(pink(n), 250)) * .25 + .5 * norm(lp(grains(d, 10, 800, 3500, .0008), 3000))) * np.minimum(1, np.minimum(t / .3, (d - t) / .3)), .6)

# ---- card movement: soft airy swish (two lengths) + gentle settle tap
for nm, d in (('cardswish', .38), ('cardswish_l', .6)):
    t = T(d); n = len(t); env = np.sin(np.pi * t / d) ** 2
    c = 900 + 1400 * (t / d)
    x = np.zeros(n)
    for a in range(0, n, 2400):
        seg = bp(R.normal(size=min(2400 + 960, n - a)), c[a] * .6, c[a] * 1.5); x[a:a + len(seg)] += seg * np.hanning(len(seg))
    save(nm, lp(x, 4000) * env, .7, .012)
d = .12; t = T(d); save('cardtap', lp(bp(R.normal(size=len(t)), 500, 3000) * np.exp(-t / .012), 3500), .6)
