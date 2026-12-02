"""pl.py - clean 2.5D parallax shots (v2): traced layer over a shadowed plate, text locked on top, one continuous camera.
python3 pl.py NAME OUTDIR [t1 t2 ...]     NAME in SPECS. Reads durations from reel.json (scene with world {'card': NAME}).
Fixes v1: the hole behind the layer is filled from the surroundings, blurred and darkened (reads as the layer's own
shadow), the shift is small, and a soft contact shadow sits under the layer - no smears or doubled outlines.
"""
import sys, os, json, math
import numpy as np, cv2
from PIL import Image, ImageDraw
import worlds as Wd
import glow_worlds as G

W, H, FPS = 1080, 1920, 30
SPECS = {
 'n1_lucario': dict(src='assets/n1_lucario.png', mask='lc/n1_lucario_v3.npy', S=2, art=(.03, .97, .125, .535), lock_bands=[], K=150, card=True, world='arena',
                    keys=[(0, .45, .31, .80, -.14, .05), (.55, .48, .36, .70, -.01, .03), (1.0, .50, .46, .585, .05, 0)],
                    foot=('NOW · MEGA LUCARIO Z ex · 110/078 SAR', 'AURA SEEKER (JP) · ILLUS. REND')),
 'n2_crasher': dict(src='assets/n2_crasher.png', mask='lc/n2_crasher_v2.npy', S=2, art=(.03, .97, .095, .865), lock_bands=[(.62, .735)], K=150, card=True, world='ink',
                    keys=[(0, .52, .34, .78, .12, .05), (1.0, .50, .47, .60, -.06, 0)],
                    foot=("NOW · CRASHER WAKE'S PASSION · 113/078 SAR", 'AURA SEEKER (JP) · ILLUS. TETSUO HARA')),
 'stamp':      dict(src='lc/stamp_full.png', mask='lc/stamp_full_mask.png', S=1, art=(0, 1, 0, 1), lock_bands=[], K=240, card=False, world='gallery', lift=True,
                    keys=[(0, .62, .53, .82, .16, .07), (1.0, .672, .585, .97, -.08, -.02)],
                    foot=('ILLUSTRATION CONTEST 2022 · GRAND PRIZE', 'ARCANINE · PROMO 338/S-P · ILLUS. REND')),
}


def ease(x):
    x = min(max(x, 0), 1); return .35 * x + .65 * x * x * (3 - 2 * x)


def cam(keys, t):
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t <= t1: x = ease((t - t0) / (t1 - t0)); return [p + (q - p) * x for p, q in zip(a, b)]
    return list(keys[-1][1:])


def load(name):
    P = SPECS[name]; S = P['S']
    src = Image.open(P['src']).convert('RGBA'); w, h = src.size; CW, CH = w * S, h * S
    card = np.asarray(src.resize((CW, CH), Image.LANCZOS)).astype(np.float32) / 255
    rgb = card[..., :3].copy(); shape = card[..., 3].copy()
    if P['mask'].endswith('.npy'): m = np.load(P['mask']).astype(np.float32)
    else: m = np.asarray(Image.open(P['mask']).convert('L')).astype(np.float32) / 255
    m = cv2.resize(m, (CW, CH), interpolation=cv2.INTER_LINEAR)
    m = np.clip(cv2.GaussianBlur(m, (0, 0), .9 * S), 0, 1)
    yy, xx = np.mgrid[0:CH, 0:CW]; u, v = xx / CW, yy / CH
    u0, u1, v0, v1 = P['art']; art = ((u > u0) & (u < u1) & (v > v0) & (v < v1)).astype(np.float32)
    # lock: everything outside the art window + dark text in the bands stays fixed on top
    lum = rgb @ np.array([.299, .587, .114], np.float32)
    hsv = cv2.cvtColor((rgb * 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
    band = np.zeros_like(art, bool)
    for a, b in P['lock_bands']: band |= (v > a) & (v < b)
    txt = band & (((lum < .30) & (hsv[..., 1] < 110)) | (lum > .88))
    txt = cv2.dilate(txt.astype(np.uint8), np.ones((3 * S, 3 * S), np.uint8)).astype(np.float32)
    lock = np.clip(1 - art + txt, 0, 1); lock = cv2.GaussianBlur(lock, (0, 0), .8 * S)
    lay_a = m * (1 - lock)
    # plate: fill the hole from the surroundings (half-res inpaint), blur, darken -> reads as the layer's shadow
    hole = cv2.dilate((m > .2).astype(np.uint8), np.ones((14 * S, 14 * S), np.uint8))
    small = cv2.resize((rgb * 255).astype(np.uint8), (CW // 3, CH // 3), interpolation=cv2.INTER_AREA)
    hs = cv2.resize(hole, (CW // 3, CH // 3), interpolation=cv2.INTER_NEAREST)
    fill = cv2.inpaint(small, hs, 7, cv2.INPAINT_TELEA)
    fill = cv2.GaussianBlur(cv2.resize(fill, (CW, CH), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255, (0, 0), 6 * S)
    hf = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 3 * S)[..., None]
    plate = rgb * (1 - hf) + fill * .62 * hf
    if not P['card']: pass   # keep the scan's own alpha (real card edge + corner)
    else:
        mm = Image.new('L', (CW, CH), 0); ImageDraw.Draw(mm).rounded_rectangle([0, 0, CW - 1, CH - 1], radius=int(.045 * CW), fill=255)
        shape = np.minimum(shape, np.asarray(mm).astype(np.float32) / 255) if shape.min() < 1 else np.asarray(mm).astype(np.float32) / 255
    ys, xs = np.nonzero(m > .5)
    return dict(P=P, rgb=rgb, plate=plate, lay=np.dstack([rgb, lay_a]), lock=lock[..., None], art=art[..., None], shape=shape, CW=CW, CH=CH,
                c=(xs.mean(), ys.mean()))


def shift(img, dx, dy, sc, cx, cy, CW, CH):
    M = np.array([[sc, 0, (1 - sc) * cx + dx], [0, sc, (1 - sc) * cy + dy]], np.float32)
    return cv2.warpAffine(img, M, (CW, CH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def compose(D, t, dur, yaw, pitch):
    P = D['P']; CW, CH = D['CW'], D['CH']; K = P['K']; cx, cy = D['c']
    lift = ease(t / dur) if P.get('lift') else 0
    dx, dy = -yaw * K, -pitch * K - 18 * lift * P['S'] * 2
    sc = 1 + .010 + .05 * lift
    img = D['plate'].copy()
    la = shift(D['lay'], dx, dy, sc, cx, cy, CW, CH)
    sh = shift(D['lay'][..., 3], dx * .35 + (10 + 30 * lift) * P['S'], dy * .35 + (14 + 40 * lift) * P['S'], sc, cx, cy, CW, CH)
    sh = cv2.GaussianBlur(sh, (0, 0), (8 + 16 * lift) * P['S'])[..., None]
    img = img * (1 - (.42 + .25 * lift) * sh * D['art'])
    a = la[..., 3:4]
    img = img * (1 - a) + la[..., :3] * a
    img = img * (1 - D['lock']) + D['rgb'] * D['lock']
    return img


F = 2600.0
def project(cx, cy, zoom, yaw, pitch, CW, CH):
    pts = np.array([[0, 0], [CW, 0], [CW, CH], [0, CH]], np.float32)
    X = pts[:, 0] - cx * CW; Y = pts[:, 1] - cy * CH
    X2 = X * math.cos(yaw); Z2 = -X * math.sin(yaw)
    Y3 = Y * math.cos(pitch) - Z2 * math.sin(pitch); Z3 = Y * math.sin(pitch) + Z2 * math.cos(pitch)
    f = F / (F + Z3)
    return pts, np.stack([W / 2 + X2 * f * zoom, H * .47 + Y3 * f * zoom], 1).astype(np.float32)


def frame(D, t, dur):
    P = D['P']
    keys = [(k[0] * dur,) + tuple(k[1:]) for k in P['keys']]
    cx, cy, zoom, yaw, pitch = cam(keys, t)
    img = compose(D, t, dur, yaw, pitch)
    src, dst = project(cx, cy, zoom, yaw, pitch, D['CW'], D['CH'])
    Mh = cv2.getPerspectiveTransform(src, dst)
    rgb = cv2.warpPerspective(img, Mh, (W, H), flags=cv2.INTER_LINEAR)
    a = cv2.warpPerspective(D['shape'], Mh, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    bg = G.world(P['world'], t, dur)
    out = bg * (1 - .7 * cv2.GaussianBlur(a[..., 0], (0, 0), 35)[..., None]) * (1 - a) + rgb * a
    if not P['card']:
        out = Wd.focus_blur(out, 'y', .48, .55, 7)
    sw = (t / dur) * 1.6 - .3                      # one soft light sweep across the frame
    band = np.exp(-(((Wd.gx / W) * .75 + (Wd.gy / H) * .55 - sw) / .07) ** 2) * .22
    out = Wd.screen(out, np.dstack([band * a[..., 0]] * 3))
    out = Wd.vignette(out, .5)
    out = out * (1 - .58 * np.clip((Wd.gy - 1420) / 220, 0, 1))[..., None]
    out = Wd.grain(out, t, .012)
    return Wd.footer(out, *P['foot'])


if __name__ == '__main__':
    name, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
    cfg = json.load(open(os.environ.get('REEL', 'reel.json')))
    dur = [s['dur'] for s in cfg['scenes'] if s.get('world_fn') == 'parallax' and s['world']['card'] == name][0]
    D = load(name)
    ts = [float(x) for x in sys.argv[3:]] or [i / FPS for i in range(int(round(dur * FPS)) + 15)]
    for t in ts:
        p = f'{od}/f_{int(round(t * FPS)):04d}.jpg'
        if len(sys.argv) == 3 and os.path.exists(p): continue
        fr = frame(D, t, dur)
        cv2.imwrite(p, cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
