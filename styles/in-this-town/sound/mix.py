"""mix.py - Video 30 sound design: VO + world beds (wind / room / crowd) + synced foley + transition whooshes.
python3 mix.py out.wav   (reads reel.json for scene timing; frames are already rendered, so this only replaces audio)"""
import json, math, os, random, sys, numpy as np
from scipy.io import wavfile
SR = 48000
_HERE = os.path.dirname(os.path.abspath(__file__))  # fx/ and sfx/ live next to this script; reel.json and assets/vo.wav are read from the current (video) folder
FX = os.path.join(_HERE, 'fx') + '/'; SFX = os.path.join(_HERE, 'sfx') + '/'
cfg = json.load(open('reel.json')); SC = cfg['scenes']
starts = np.cumsum([0] + [s['dur'] for s in SC]); L = float(starts[-1])
mix = np.zeros((int(L * SR) + SR, 2)); cache = {}


def load(p):
    if p not in cache:
        sr, a = wavfile.read(p); a = a.astype(np.float32) / 32768
        if a.ndim == 1: a = np.stack([a, a], 1)
        cache[p] = a
    return cache[p]


WORLD = {'pencil', 'claps', 'chomp', 'tok0', 'tok1', 'tok2', 'tok3', 'lid', 'rustle', 'tear', 'chew', 'ooh', 'box'}
def put(t, name, g, dur=None, fade=.004, pan=0.):
    if os.path.basename(str(name)).split('.')[0] in WORLD: return
    a = load(name if '/' in name else (FX + name + '.wav' if not name.startswith('n_') and name not in SFXN else SFX + name + '.wav'))
    if dur: a = a[:int(dur * SR)].copy(); f = min(len(a), int(.015 * SR)); a[-f:] *= np.linspace(1, 0, f)[:, None]
    a = a * g * np.array([1 - max(0, pan), 1 + min(0, pan)])
    i = int(t * SR)
    if i < 0: a = a[-i:]; i = 0
    n = min(len(a), len(mix) - i); mix[i:i + n] += a[:n]


def bed(t0, t1, name, g, xf=.25, off=0.):
    return                                   # world beds off (v11: movement sounds only)
    a = load(FX + name + '.wav'); n = int((t1 - t0 + 2 * xf) * SR); s = int(off * SR) % len(a)
    seg = np.concatenate([a[s:], a] * (n // len(a) + 2))[:n].copy()
    f = int(xf * SR); seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(max(0, t0 - xf) * SR); seg = seg[int(max(0, xf - t0) * SR):] if t0 < xf else seg
    m = min(len(seg), len(mix) - i); mix[i:i + m] += seg[:m] * g


SFXN = {'whoosh2', 'swoosh', 'impact', 'pop', 'page', 'bookthud', 'n_mouse', 'hl_sweep_170', 'n_mwhoosh', 'flash', 'reveal', 'tap'}


def steps(t0, times, g, pan=0., var=0):
    return                                   # footsteps off (v11)
    for k, t in enumerate(times): put(t0 + t - .01, f'gstep{(k + var) % 7}', g * random.uniform(.85, 1.), pan=pan)


def EVS(n):
    p = os.environ.get('ITT_OUT', '.') + f'/r2_{n}/events.json'
    return json.load(open(p))['steps'] if os.path.exists(p) else []


def walk_times(a, b, phase=0.):
    """footfalls where sin((t+phase)*7.5) crosses zero (the rig's walk cycle)"""
    k0 = math.ceil((a + phase) * 7.5 / math.pi); out = []
    while (k0 * math.pi / 7.5 - phase) < b: out.append(k0 * math.pi / 7.5 - phase); k0 += 1
    return out


random.seed(3)
S = {s['frames'].split('w_')[-1] if 'frames' in s else 'end': (float(starts[i]), s['dur'], s.get('world', {})) for i, s in enumerate(SC)}
def at(n): return S[n][0]

# ---- transitions: one soft whoosh on every cut
for i in range(1, len(SC)): put(starts[i] - .08, 'swoosh', .13)

# 1 hook: snowy street, kid walks to the shop window
t0, d, _ = S['hook']; bed(t0, t0 + d, 'night', .32)
steps(t0, EVS('hook'), .2)
put(t0 + .1, 'whoosh2', .2)
# 2 letter: candle-lit room, pencil on paper
t0, d, _ = S['letter']; bed(t0, t0 + d, 'room2', .30); put(t0 + .05, 'paperswing', .3); put(t0 + .15, FX + 'pencil.wav', .32, dur=d - .6)
# 3 Ancient Mew card
t0, d, w = S['mew']; put(t0 + .05, 'cardswish_l', .35); put(t0 + .75, 'cardtap', .18); put(t0 + w['title_at'], 'impact', .18)
# 4 cinema: queue chatter, marquee buzz, kid walks out
t0, d, _ = S['cinema']; bed(t0, t0 + d, 'night', .22, off=3);
steps(t0, EVS('cinema'), .18)
# 5/9 booklets: cover opens, two pages turn
for nm in ('bmew', 'bsnor'):
    t0, d, _ = S[nm]; bed(t0, t0 + d, 'room2', .18, off=4)
    put(t0 + .10, 'paperswing', .5); put(t0 + .42, 'paperswing', .32); put(t0 + .62, 'paperswing', .28)
# 6 runes: one click per decoded letter
t0, d, _ = S['runes']; put(t0 + .05, 'n_mwhoosh', .18)
for k in (1.1, 1.51, 1.93): put(t0 + k, 'n_mouse', .3, dur=.25)
# 7 feast: dinner chatter + chewing, gift tears open, Snorlax pops
t0, d, w = S['feast']; bed(t0, t0 + d, 'room2', .25, off=2);
put(t0 + w['pop_at'] + .05, 'pop', .2); put(t0 + w['pop_at'] + .1, 'cardswish', .28)
# 8 shop: street wind, kid walks out carrying the console box, passers-by
t0, d, _ = S['shop']; bed(t0, t0 + d, 'night', .28, off=6);
steps(t0, EVS('shop'), .18)
# 10 eat: highlighter sweep, then a big chomp + chewing
t0, d, w = S['eat']; put(t0 + w['hl_at'] - .3, 'hl_sweep_170', .25); put(t0 + w['hl_at'], 'chomp', .22)
# 11 tokens rain onto the table
t0, d, _ = S['tokens']; bed(t0, t0 + d, 'room2', .2, off=6);
rnd = random.Random(4)
for j in range(16):
    x, y, c0, sp, wv = rnd.uniform(-2.1, 2.1), rnd.uniform(-.7, .6), rnd.uniform(-.6, 1.0), rnd.uniform(2.6, 3.6), rnd.uniform(3, 7)
    tl = c0 + (4.6 - .93) / sp
    if 0 <= tl < d: put(t0 + tl, f'tok{j % 4}', .12, pan=x / 3)
# 12 roof: high wind, fans turn around and cheer at the name
t0, d, w = S['roof']; bed(t0, t0 + d, 'night', .45, off=1); put(t0 + w['name_at'] - .15, 'swoosh', .28); put(t0 + w['name_at'] + .05, 'claps', .22)
# 13 Moonbreon card: soft snow wind, camera glide, switch to JP card
t0, d, _ = S['moon']; bed(t0, t0 + d, 'night', .14, off=8); put(t0 + .1, 'n_mwhoosh', .22); put(t0 + 1.55, 'cardswish_l', .32); put(t0 + 2.9, 'cardtap', .15)
# 14 fans at the billboard: crowd, banner drops, cheer
t0, d, w = S['fans']; bed(t0, t0 + d, 'night', .18, off=4);
put(t0 + w['swap_at'] - .05, 'swoosh', .3); put(t0 + w['swap_at'] + .3, 'claps', .25)
# 15 home: living room, batik gift unfolds
t0, d, w = S['home']; bed(t0, t0 + d, 'room2', .28, off=7); put(t0 + w['pop_at'] - .05, 'paperswing', .3); put(t0 + w['pop_at'] + .12, 'pop', .18); put(t0 + w['pop_at'] + .15, 'cardswish', .28)
# 16 batik one by one / 17 spins
t0, d, _ = S['batik4']; per = (d - .2) / 4
for k in range(4):
    put(t0 + k * per - .02, 'cardswish', .32, pan=.3)
    if k < 3: put(t0 + (k + .78) * per, 'cardswish', .18, pan=-.2)
t0, d, _ = S['bswap']
for k in (.28, .78, 1.29): put(t0 + k * d / 2.216, 'cardswish', .3)
# 18 cheer: everyone in batik jumps
t0, d, _ = S['cheer']; bed(t0, t0 + d, 'night', .12, off=2); put(t0 + .02, 'claps', .255)
# 19 tree: four gift lids pop one by one
t0, d, _ = S['tree4']; bed(t0, t0 + d, 'night', .22, off=5)
for i in range(4): put(t0 + .25 + i * .25, 'lid', .14, pan=(-.45, -.15, .15, .45)[i]); put(t0 + .3 + i * .25, 'cardswish', .2, pan=(-.45, -.15, .15, .45)[i])
# 20 lineup
t0, d, w = S['lineup']; put(t0 + .05, 'cardswish_l', .32); put(t0 + .8, 'cardswish', .2); put(t0 + w['comment_at'], 'pop', .32)
# 21 end card: wind tail
t0, d, _ = S['end']; bed(t0, t0 + d, 'night', .10, off=9)

# ---- VO on top, gentle duck of everything else under speech
sr, v = wavfile.read('assets/vo.wav'); v = v.astype(np.float32) / 32768
if v.ndim == 2: v = v.mean(1)
env = np.convolve(np.abs(v), np.ones(4800) / 4800, 'same'); duck = 1 - .35 * np.clip(env / .05, 0, 1)
mix *= 1.15; n = min(len(v), len(mix)); mix[:n] *= duck[:n, None]; mix[:n] += v[:n, None]
mix = mix[:int(L * SR)]
mix = np.tanh(mix * 1.05) * .95
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else 'mix_v4.wav', SR, (mix * 32767).astype(np.int16))
print('mix', round(L, 2), 's')
