"""glow_living.py - layered 2.5D parallax shots for the Glow Up reel (traced character layer over an inpainted plate).
python3 glow_living.py NAME OUTDIR [t1 t2 ...]   (no times = full shot)"""
import sys, os, json, math
import numpy as np, cv2
import living as LV
import worlds as Wd
import glow_worlds as G

ART = (.03, .97, .095, .535)
LV.CARDS.update({
 'n1_lucario':  dict(src='lc/n1_lucario.jpg',  art=ART, bands=[(.0, .1)], extra_lock=[], layers=[('simmask_n1_lucario.png', 1.0, .0, 0.)], plate=None, grow=15, sharp=True),
 'n4_blastoise':dict(src='lc/n4_blastoise.jpg',art=ART, bands=[(.0, .1)], extra_lock=[], layers=[('simmask_n4_blastoise.png', 1.0, .0, 0.)], plate=None, grow=15, sharp=True),
 'n5_hatterene':dict(src='lc/n5_hatterene.jpg',art=ART, bands=[(.0, .1)], extra_lock=[], layers=[('simmask_n5_hatterene.png', 1.0, .0, 0.)], plate=None, grow=15, sharp=True),
 'n8_meowth':   dict(src='lc/n8_meowth.jpg',   art=ART, bands=[(.0, .1)], extra_lock=[], layers=[('simmask_n8_meowth.png', 1.0, .0, 0.)], plate=None, grow=15, sharp=True),
})
cfg = json.load(open(os.environ.get('REEL', 'reel.json')))
DUR = {s['world']['card']: s['dur'] for s in cfg['scenes'] if s.get('world_fn') == 'living'}
SH = {
 'n1_lucario':  dict(rack=.5, keys=[(0, .44, .30, .80, -.16, .06), (.55, .48, .36, .70, -.02, .04), (1.0, .50, .46, .585, .04, 0)], world='arena',
                     foot=('NOW · MEGA LUCARIO Z ex · 110/078 SAR', 'AURA SEEKER (JP) · ILLUS. REND')),
 'n4_blastoise':dict(rack=.4, keys=[(0, .52, .36, .76, .16, .06), (1.0, .50, .46, .585, -.05, 0)], world='sun',
                     foot=('NOW · BLASTOISE · 081/078 AR', 'AURA SEEKER (JP) · ILLUS. NURIKABE')),
 'n5_hatterene':dict(rack=.4, keys=[(0, .50, .33, .80, -.10, .05), (.5, .50, .32, .86, .04, .03), (1.0, .50, .46, .60, .08, 0)], world='forest',
                     foot=('NOW · HATTERENE · 084/078 AR', 'AURA SEEKER (JP) · ILLUS. MASHU')),
 'n8_meowth':   dict(rack=.4, keys=[(0, .52, .30, .78, .12, .05), (1.0, .50, .46, .60, -.06, 0)], world='manga',
                     foot=('NOW · MEOWTH ex · 121/088 SIR', 'PERFECT ORDER · ILLUS. NATSUMI YOSHIDA')),
}
def shot(name):
    s = dict(SH[name]); d = DUR.get(name, 3.0); s['dur'] = d; s['sharp'] = True
    s['keys'] = [(k[0] * d,) + tuple(k[1:]) for k in s['keys']]
    return s
WN = {}
LV.world_bg = lambda t: G.world(WN['w'], t, WN['d'])
def wm(im, sh):
    c = np.asarray(im).astype(np.float32) / 255
    c = c * (1 - .58 * np.clip((Wd.gy - 1420) / 220, 0, 1))[..., None]     # calm the card text under the caption band
    c = Wd.footer(c, *sh['foot'])
    return LV.Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
if __name__ == '__main__':
    name, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
    D = LV.load(name); sh = shot(name); WN['w'] = sh['world']; WN['d'] = sh['dur']; rng = np.random.default_rng(1)
    ts = [float(x) for x in sys.argv[3:]]
    n = int(round(sh['dur'] * LV.FPS)) + 18
    ts = ts or [i / LV.FPS for i in range(n)]
    for t in ts:
        p = f'{od}/f_{int(round(t * LV.FPS)):04d}.jpg'
        if len(sys.argv) == 3 and os.path.exists(p): continue
        wm(LV.frame(D, sh, t, rng), sh).save(p, quality=93)
