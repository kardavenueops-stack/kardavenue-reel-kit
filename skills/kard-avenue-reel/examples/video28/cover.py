import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920; A = 'assets/'; FT = 'fonts/Telegraf-UltraBold.otf'; FR = 'fonts/Telegraf-Regular.otf'
def F(s, f=FT): return ImageFont.truetype(f, s)
# background: her Zacian entry, blurred ~30% and dimmed under a black gradient, plus faint pencil-sketch texture
z = Image.open(A + 'zacian.png').convert('RGB'); s = max(W / z.width, H / z.height); z = z.resize((int(z.width * s), int(z.height * s)), Image.LANCZOS)
z = z.crop(((z.width - W) // 2, (z.height - H) // 2, (z.width - W) // 2 + W, (z.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(18))
bg = np.asarray(z).astype(np.float32) / 255 * .38
yy = np.linspace(0, 1, H)[:, None, None]; bg = bg * (1 - np.clip((yy - .55) * 2.2, 0, 1) * .9) * (1 - (1 - yy / .3).clip(0, 1) ** 2 * .45)
xx = np.linspace(-1, 1, W)[None, :, None]; bg = bg * (1 - .45 * np.abs(xx) ** 2)
im = Image.fromarray((np.clip(bg, 0, 1) * 255).astype('uint8')).convert('RGBA')
def card(name, h, rot, glow):
    c = Image.open(A + name).convert('RGBA'); c = c.resize((int(c.width * h / c.height), h), Image.LANCZOS)
    pad = 120; L = Image.new('RGBA', (c.width + 2 * pad, c.height + 2 * pad), (0, 0, 0, 0))
    g = Image.new('RGBA', L.size, (0, 0, 0, 0)); g.paste(glow + (255,), (pad, pad), c.getchannel('A')); g = g.filter(ImageFilter.GaussianBlur(45))
    sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 200), (pad + 20, pad + 34), c.getchannel('A')); sh = sh.filter(ImageFilter.GaussianBlur(30))
    L.alpha_composite(g); L.alpha_composite(g); L.alpha_composite(sh); L.alpha_composite(c)
    return L.rotate(rot, Image.BICUBIC, expand=True)
def put(L, cx, cy):
    global im
    bb = L.getchannel('A').point(lambda v: 255 if v > 250 else 0).getbbox()   # centre the card body itself, not the glow
    ox, oy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    big = Image.new('RGBA', (W + 2000, H + 2000), (0, 0, 0, 0)); big.alpha_composite(L, (int(cx - ox) + 1000, int(cy - oy) + 1000))
    im.alpha_composite(big.crop((1000, 1000, 1000 + W, 1000 + H)))
put(card('electivire.png', 1000, 8, (255, 200, 90)), 165, 900)
put(card('pikachu35.png', 1000, -8, (255, 200, 90)), 915, 900)
# artist cut-out: solid, rim light, black gradient from the bottom hides the photo's lower edge
p = Image.open(A + 'rianti.png').convert('RGBA'); p = p.crop(p.getbbox())
pa = np.asarray(p).copy(); yy_, xx_ = np.mgrid[0:pa.shape[0], 0:pa.shape[1]].astype(np.float32)
# the photo crops the crown flat: round it off along the head's own outline (ellipse fitted to the hair edge, rows 90-300)
ea, ey0, eb, exc = 429.5, 399.6, 339.6, 1135.
d = (1 - np.sqrt(((xx_ - exc) / ea) ** 2 + ((yy_ - ey0) / eb) ** 2)) * eb   # ~px inside the head outline
soft = np.clip(d / 2.5 + .5, 0, 1)                                         # crisp cut, just anti-aliased
pa[..., 3] = np.where(yy_ < 230, pa[..., 3] * soft, pa[..., 3]).astype('uint8')
p = Image.fromarray(pa, 'RGBA'); p = p.crop(p.getbbox())
ph = 1120; p = p.resize((int(p.width * ph / p.height), ph), Image.LANCZOS)
pd = Image.new('RGBA', (p.width + 60, p.height + 30), (0, 0, 0, 0)); pd.paste(p, (30, 30)); p = pd   # room so the rim glow isn't clipped flat
a = np.asarray(p.getchannel('A')).astype(np.float32) / 255; ed = np.clip(a - cv2.erode(a, np.ones((11, 11), np.uint8)), 0, 1)
rim = Image.fromarray((cv2.GaussianBlur(ed, (0, 0), 7) * 255).astype('uint8'))
R = Image.new('RGBA', p.size, (255, 255, 255, 0)); R.putalpha(rim.point(lambda v: int(v * .8)))
sh = Image.new('RGBA', (p.width + 200, p.height + 200), (0, 0, 0, 0)); sh.paste((0, 0, 0, 230), (120, 130), p.getchannel('A')); sh = sh.filter(ImageFilter.GaussianBlur(34))
px, py = (W - p.width) // 2, 300
im.alpha_composite(sh, (px - 100, py - 100)); im.alpha_composite(p, (px, py)); im.alpha_composite(R, (px, py))
gr = np.zeros((H, W, 4), np.uint8); g = np.clip((np.arange(H) - 1100) / 300, 0, 1)[:, None]; gr[..., 3] = (g * 255).astype('uint8')
im.alpha_composite(Image.fromarray(gr, 'RGBA'))
d = ImageDraw.Draw(im)
logo = Image.open(A + '07_kard_logo.png').convert('RGBA'); logo = logo.resize((370, int(logo.height * 370 / logo.width)), Image.LANCZOS); im.alpha_composite(logo, ((W - 370) // 2, 150))
pill = 'ARTIST SPOTLIGHT'; f = F(34); tw = d.textlength(pill, font=f) + 8 * len(pill)
d.rounded_rectangle(((W - tw) / 2 - 26, 1420, (W + tw) / 2 + 26, 1482), radius=31, fill=(250, 250, 250))
x = (W - tw) / 2
for ch in pill: d.text((x, 1451), ch, font=f, fill=(10, 10, 10), anchor='lm'); x += d.textlength(ch, font=f) + 8
d.text((W / 2, 1560), 'RIANTI HIDAYAT', font=F(112), fill=(250, 250, 250), anchor='mm')
d.text((W / 2, 1648), 'Dari coretan di buku tulis, jadi kartu Pokémon', font=F(40, FR), fill=(225, 225, 225), anchor='mm')
im.convert('RGB').save('Rianti_Hidayat_Cover.png')
