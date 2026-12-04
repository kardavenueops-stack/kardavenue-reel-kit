"""Rebuild vo_reel2.wav: VO_1 lines 1–10 and 14–15 + VO_2 (new collectible lines 11–13), pauses tightened, VO_2 level-matched."""
import json, re, subprocess, wave, numpy as np
SR = 48000
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
def speech(f, x):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'silencedetect=n=-35dB:d=0.25', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(v) for v in re.findall(r'silence_start: ([\d.]+)', out)]; en = [float(v) for v in re.findall(r'silence_end: ([\d.]+)', out)]
    pairs = [p for p in zip(st, en) if p[0] >= .05 and p[1] < len(x) / SR - .05]
    segs = []; cur = 0
    for s, e in pairs: segs.append((cur, s)); cur = e
    segs.append((cur, len(x) / SR)); return segs
v1 = load('src/vo.wav'); v2 = load('src/vo2.wav')
s1 = speech('src/vo.wav', v1)
LID1 = [0, 0, 1, 1, 2, 2, 3, 3, 4, 5, 6, 6, 7, 7, 7, 8, 8, 8, 8, 9, 9, 10, 11, 11, 12, 12, 13, 14]
assert len(s1) == len(LID1)
S2 = [(0, 1.40, 10), (1.72, 3.87, 10), (4.36, 5.54, 11), (5.91, 9.92, 11), (10.29, 11.78, 11), (12.09, 13.76, 11), (14.23, 17.47, 12), (17.65, 19.07, 12)]
def rms(x): return float(np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)))
g = rms(np.concatenate([v1[int(a * SR):int(b * SR)] for a, b in s1])) / rms(np.concatenate([v2[int(a * SR):int(b * SR)] for a, b, _ in S2]))
v2 = v2 * g
segs = [(v1, a, b, l) for (a, b), l in zip(s1, LID1) if l <= 9] + [(v2, a, b, l) for a, b, l in S2] + [(v1, a, b, 13 if l == 13 else 14) for (a, b), l in zip(s1, LID1) if l >= 13]
TXT = json.load(open('timeline.json'))['lines']
NEW = {10: "Ini kartu dua kandidatnya: Akainu dan Aokiji, versi Manga Rare.",
       11: "Kenapa Manga Rare spesial? Ini salah satu kartu yang paling langka di One Piece Card Game, dan paling diburu kolektor. Latarnya penuh panel manga, kayak halaman komik yang jadi kartu!",
       12: "Dan OP-16 jadi set pertama dengan tiga Manga Rare sekaligus: tiga admiral Marineford!"}
BETWEEN, INSIDE, SPECIAL, LEAD = .36, .24, {0: .45, 5: .30}, .25
room = np.random.default_rng(1).normal(0, 1, SR).astype(np.float32) * 6e-4
pieces = [np.zeros(int(LEAD * SR), np.float32)]; t = LEAD; out = []
for i, (src, a, b, l) in enumerate(segs):
    seg = src[int(a * SR):int(b * SR)]; out.append((t, t + len(seg) / SR, l)); pieces.append(seg); t += len(seg) / SR
    if i + 1 < len(segs):
        nl = segs[i + 1][3]; k = INSIDE if nl == l else SPECIAL.get(l, BETWEEN)
        if segs[i + 1][0] is src and 0 < segs[i + 1][1] - b < 3:
            gap = segs[i + 1][1] - b; k = min(k, gap); m = (b + segs[i + 1][1]) / 2
            p = src[int((m - k / 2) * SR):int((m + k / 2) * SR)]
        else: p = room[:int(k * SR)]
        pieces.append(p); t += len(p) / SR
y = np.concatenate(pieces + [np.zeros(int(.5 * SR), np.float32)])
w = wave.open('assets/vo_reel2.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
T = json.load(open('timeline.json')); lines = []
for L in range(15):
    ss = [(a, b) for a, b, l in out if l == L]
    lines.append({'s': round(ss[0][0], 3), 'e': round(ss[-1][1], 3), 'parts': [[round(a, 3), round(b, 3)] for a, b in ss], 'vo': NEW.get(L, TXT[L]['vo'])})
T['lines'] = lines; T['total'] = round(len(y) / SR, 2); json.dump(T, open('timeline.json', 'w'), indent=1, ensure_ascii=False)
print('gain', round(g, 2), 'total', T['total'])
for i, l in enumerate(lines[8:], 8): print(i, l['s'], l['e'], l['parts'])
