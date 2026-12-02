"""vo_pad.py - lengthen a voiceover by stretching chosen pauses (never by slowing the voice).

python3 vo_pad.py IN.wav GAPS.json OUT.wav [--lead 0.30] [--tail 0.35]
GAPS.json: [[gap_start, gap_end, new_len, "label"], ...] in seconds of IN.wav (from silencedetect).
Each gap keeps its own edges; the added time is filled with that gap's own room tone (tiled from its middle),
so joins are inaudible. --lead trims dead air before the first word to that length. Writes OUT.wav and
OUT.tmap.json ({"tmap": [[src_a, src_b, new_t], ...], "total": s}) for mapping script lines/keywords to the new timeline.
Video 1 (Debut vs Now): 59.5 s -> 65.8 s; longest pauses on chapter changes (~1 s) and the debut->now turn (1.3 s).
"""
import sys, json, wave, subprocess, numpy as np
a = sys.argv; IN, GAPS, OUT = a[1], a[2], a[3]
lead = float(a[a.index('--lead') + 1]) if '--lead' in a else None
tail = float(a[a.index('--tail') + 1]) if '--tail' in a else .35
SR = 24000
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', IN, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
G = sorted(json.load(open(GAPS)))
def tone(n, src):
    src = src if len(src) > 200 else np.zeros(400, np.float32)
    return np.tile(src, n // len(src) + 2)[:n]
cur = 0.
if lead is not None:   # first speech = end of the leading silence
    out = subprocess.run(['ffmpeg', '-i', IN, '-af', 'silencedetect=n=-35dB:d=0.2', '-f', 'null', '-'], capture_output=True, text=True).stderr
    import re; e = re.findall(r'silence_end: (-?[\d.]+)', out); s0 = re.findall(r'silence_start: (-?[\d.]+)', out)
    if e and float(e[0]) < 2.5: cur = max(0, float(e[0]) - lead)    # first silence end = first word
pieces, tmap, t = [], [], 0.
for g in G:
    s, e, L = g[0], g[1], g[2]
    seg = x[int(cur * SR):int(s * SR)]; tmap.append((cur, s, t)); pieces.append(seg); t += len(seg) / SR
    gap = x[int(s * SR):int(e * SR)]; h = len(gap) // 2; need = max(0, int(L * SR) - len(gap))
    pieces += [gap[:h], tone(need, gap[int(len(gap) * .3):int(len(gap) * .7)]), gap[h:]]; t += (len(gap) + need) / SR; cur = e
seg = x[int(cur * SR):]; tmap.append((cur, len(x) / SR, t)); pieces.append(seg); pieces.append(tone(int(tail * SR), x[-int(.15 * SR):]))
y = np.concatenate(pieces)
w = wave.open(OUT, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
json.dump({'tmap': tmap, 'total': len(y) / SR}, open(OUT.rsplit('.', 1)[0] + '.tmap.json', 'w'))
print('total', round(len(y) / SR, 2))
