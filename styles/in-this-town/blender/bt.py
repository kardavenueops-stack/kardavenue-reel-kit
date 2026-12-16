"""bt.py - Blender (bpy 4.2, Cycles CPU) toy-town kit for Video 30: rounded plastic blocks, toy people (original design),
houses with trim, snowy ground, warm window glow, deep-blue night sky with stars + moon, real card art planes."""
import bpy, math, os, random
from mathutils import Vector, Euler
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# Paths (were /home/claude/v30/...): override with env vars; defaults are relative to this kit / the current folder.
_HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.environ.get('ITT_TEX', os.path.join(_HERE, 'textures')) + '/'; os.makedirs(TEX, exist_ok=True)
ASSET = os.environ.get('ITT_ASSETS', 'assets') + '/'
FONT_DIR = os.environ.get('ITT_FONTS', os.path.join(_HERE, '..', '..', '..', 'skills', 'kard-avenue-reel', 'engine', 'fonts')) + '/'
_M = {}


def reset(res=(540, 960), spp=4):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = spp
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.denoising_prefilter = 'FAST'
    sc.cycles.max_bounces = 2; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1; sc.cycles.transparent_max_bounces = 4
    sc.cycles.transmission_bounces = 0; sc.cycles.volume_bounces = 0; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.cycles.denoising_input_passes = 'RGB_ALBEDO'
    sc.cycles.use_adaptive_sampling = False; sc.render.use_persistent_data = True
    sc.cycles.blur_glossy = 1.0; sc.cycles.sample_clamp_indirect = 3.
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0.; sc.view_settings.gamma = 1.
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
    _M.clear()
    return sc


# ------------------------------------------------------------------ materials
def mat(name, col, rough=.42, emit=0., ecol=None, spec=.35):
    k = (name, tuple(col), rough, emit)
    if k in _M: return _M[k]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*srgb(col), 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = (*srgb(ecol or col), 1); b.inputs['Emission Strength'].default_value = emit
    _M[k] = m; return m


def srgb(c):
    c = [v / 255. if max(c) > 1.001 else v for v in c]
    return tuple(((v + .055) / 1.055) ** 2.4 if v > .04045 else v / 12.92 for v in c)


def img_mat(path, name=None, emit=.0, rough=.35, alpha=True):
    name = name or os.path.basename(path)
    k = ('img', name, emit)
    if k in _M: return _M[k]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(path); tx.interpolation = 'Cubic'
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if alpha: nt.links.new(tx.outputs['Alpha'], b.inputs['Alpha'])
    if emit:
        nt.links.new(tx.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None
    _M[k] = m; return m


# ------------------------------------------------------------------ primitives
def _fin(o, m, bevel=.05, seg=3, smooth=True, parent=None):
    if m is not None: o.data.materials.append(m)
    if bevel:
        md = o.modifiers.new('bev', 'BEVEL'); md.width = bevel; md.segments = seg; md.limit_method = 'ANGLE'
        md.harden_normals = False
    if smooth:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    if parent is not None: o.parent = parent
    return o


def box(loc, size, m, bevel=.05, seg=3, rot=(0, 0, 0), parent=None, name='box'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _fin(o, m, min(bevel, min(size) * .45), seg, True, parent)


def cyl(loc, r, h, m, rot=(0, 0, 0), verts=24, bevel=.02, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=verts); o = bpy.context.object
    return _fin(o, m, bevel, 2, True, parent)


def sphere(loc, r, m, parent=None, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2); o = bpy.context.object
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent is not None: o.parent = parent
    return o


def plane(loc, w, h, m, rot=(math.pi / 2, 0, 0), parent=None, name='plane'):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = (w, h, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    if parent is not None: o.parent = parent
    return o


def prism_roof(loc, w, d, h, m, rot_z=0., overhang=.25):
    """Gable roof: triangular prism along x."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=1, depth=1, location=(0, 0, 0)); o = bpy.context.object
    o.rotation_euler = (0, math.pi / 2, 0); bpy.ops.object.transform_apply(rotation=True)
    # after rotation the triangle lies in the y-z plane; scale to size
    o.scale = (w + overhang * 2, (d + overhang * 2) / 1.732, h / 1.5); bpy.ops.object.transform_apply(scale=True)
    o.rotation_euler = (math.pi / 2 * 0, 0, rot_z); o.location = loc
    mz = min(v.co.z for v in o.data.vertices)
    for v in o.data.vertices: v.co.z -= mz
    return _fin(o, m, .04, 2, False)


def empty(loc=(0, 0, 0), parent=None, name='e'):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o); o.location = loc
    if parent is not None: o.parent = parent
    return o


# ------------------------------------------------------------------ textures drawn in code (original art)
def face_tex(kind='smile'):
    p = f'{TEX}face_{kind}.png'
    if os.path.exists(p): return p
    S = 512; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ink = (25, 22, 24, 255)
    if kind in ('smile', 'o', 'flat', 'happy'):
        for x in (180, 332): d.ellipse([x - 34, 178, x + 34, 272], fill=ink)
        for x in (170, 322): d.ellipse([x - 12, 194, x + 8, 218], fill=(255, 255, 255, 255))
    if kind == 'smile': d.arc([180, 250, 332, 370], 20, 160, fill=ink, width=18)
    elif kind == 'happy': d.chord([180, 262, 332, 382], 0, 180, fill=ink)
    elif kind == 'o': d.ellipse([226, 300, 286, 370], fill=ink)
    elif kind == 'flat': d.line([226, 316, 286, 316], fill=ink, width=12)
    im = im.filter(ImageFilter.GaussianBlur(1.2)); im.save(p); return p


def batik_png():
    p = TEX + 'batik.png'
    if os.path.exists(p): return p
    n = 512; im = Image.new('RGB', (n, n), (88, 46, 26)); d = ImageDraw.Draw(im)
    st = 64
    for y in range(0, n + st, st):
        for x in range(0, n + st, st):
            for a in (0, 1):
                bb = [x - 30, y - 12, x + 30, y + 12]
                e = Image.new('L', (80, 80), 0); ImageDraw.Draw(e).ellipse([10, 28, 70, 52], fill=255); e = e.rotate(45 + 90 * a)
                im.paste((220, 164, 78), (x - 40, y - 40), e)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(160, 32, 36))
            d.ellipse([x + st // 2 - 7, y + st // 2 - 7, x + st // 2 + 7, y + st // 2 + 7], fill=(242, 204, 128))
    im.save(p); return p


def sign_png(text, fg=(255, 226, 160), bg=(30, 26, 40), size=90, border=(214, 150, 52), name=None):
    p = TEX + (name or ('sign_' + ''.join(c for c in text if c.isalnum()) + f'_{size}_{fg}_{bg}'.replace(' ', ''))) + '.png'
    if os.path.exists(p):
        im = Image.open(p); return p, im.width / im.height
    from PIL import ImageFont
    f = ImageFont.truetype(FONT_DIR + 'Telegraf-UltraBold.otf', size)
    bb = f.getbbox(text); w, h = bb[2] - bb[0] + 80, bb[3] - bb[1] + 60
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
    if border: d.rectangle([6, 6, w - 7, h - 7], outline=border, width=8)
    d.text((40 - bb[0], 30 - bb[1]), text, font=f, fill=fg); im.save(p); return p, w / h


# ------------------------------------------------------------------ world: sky, ground, lights
def night_world(strength=1.0, top=(14, 30, 78), hor=(60, 80, 140)):
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; grad = nt.nodes.new('ShaderNodeTexGradient'); grad.gradient_type = 'LINEAR'
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, -math.pi / 2, 0)
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*srgb(hor), 1); ramp.color_ramp.elements[1].color = (*srgb(top), 1)
    ramp.color_ramp.elements[0].position = .5; ramp.color_ramp.elements[1].position = .85
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], grad.inputs['Vector'])
    nt.links.new(grad.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return w


def sky_dome(moon=True, stars=True, moon_dir=(0.35, 1., .55), radius=200):
    """Visible star sky drawn as an emissive texture on a big inverted sphere (cheap, crisp)."""
    p = TEX + 'stars.png'
    if not os.path.exists(p):
        W_, H_ = 4096, 2048; im = Image.new('RGB', (W_, H_), (0, 0, 0)); d = ImageDraw.Draw(im); rnd = random.Random(4)
        for _ in range(2600):
            x, y = rnd.randrange(W_), rnd.randrange(int(H_ * .52)); b = rnd.randint(110, 255); r = rnd.choice([1, 1, 1, 2, 2, 3])
            d.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(255, b + 20)))
        im.save(p)
    m = bpy.data.materials.new('sky'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); add = nt.nodes.new('ShaderNodeMixRGB'); add.blend_type = 'ADD'; add.inputs[0].default_value = 1
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(p)
    grad = nt.nodes.new('ShaderNodeTexGradient'); tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = .45; ramp.color_ramp.elements[0].color = (*srgb((70, 92, 160)), 1)
    ramp.color_ramp.elements[1].position = .72; ramp.color_ramp.elements[1].color = (*srgb((16, 30, 82)), 1)
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], add.inputs[1]); nt.links.new(tx.outputs['Color'], add.inputs[2])
    nt.links.new(add.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, segments=48, ring_count=24); o = bpy.context.object; o.name = 'sky'
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    if moon:
        v = Vector(moon_dir).normalized() * radius * .8
        s = sphere(tuple(v), radius * .045, mat('moon', (255, 246, 222), emit=6., ecol=(255, 240, 200)))
        s.visible_shadow = False
    return o


def lights(moon_rot=(math.radians(55), 0, math.radians(30)), moon_e=1.4, fill=.6):
    bpy.ops.object.light_add(type='SUN', rotation=moon_rot); s = bpy.context.object.data; s.energy = moon_e; s.angle = math.radians(4); s.color = srgb((170, 195, 255))
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(-60), 0, math.radians(200))); f = bpy.context.object.data; f.energy = fill * .35; f.color = srgb((120, 140, 220)); f.angle = math.radians(40)


def ground(size=120, col=(222, 230, 245)):
    bpy.ops.mesh.primitive_plane_add(size=size); o = bpy.context.object; o.data.materials.append(mat('snow', col, rough=.8, spec=.2)); return o


def point(loc, col=(255, 190, 110), e=60, r=.15):
    bpy.ops.object.light_add(type='POINT', location=loc); l = bpy.context.object.data; l.energy = e; l.color = srgb(col); l.shadow_soft_size = r
    return bpy.context.object


# ------------------------------------------------------------------ town pieces
WALLS = [(178, 68, 58), (92, 128, 176), (220, 214, 196), (110, 150, 112), (230, 196, 120), (150, 112, 170)]
ROOFS = [(90, 60, 52), (60, 66, 80), (120, 70, 50)]
def TRIMM(): return mat('trim', (245, 245, 240), .5)


def house(x, y, rot=0., w=4.2, d=4., h=3.2, wall=0, roof=0, seed=0, lit=1., door=(170, 40, 46), floors=1):
    """Two-storey toy house with gable roof (snow on it), trim, glowing windows, door + porch light. Front faces -y (local)."""
    rnd = random.Random(seed); root = empty((x, y, 0), name=f'house{seed}'); root.rotation_euler = (0, 0, rot)
    wm = mat(f'wall{wall}', WALLS[wall % len(WALLS)], .55)
    box((0, 0, h / 2), (w, d, h), wm, .05, parent=root)
    box((0, 0, .12), (w + .14, d + .14, .24), mat('base', (120, 120, 130), .7), .03, parent=root)
    snowm = mat('snowroof', (240, 244, 252), .7)
    r = prism_roof((0, 0, 0), w, d, 1.6, mat(f'roof{roof}', ROOFS[roof % 3], .6)); r.parent = root; r.location = (0, 0, h)
    s = prism_roof((0, 0, 0), w * .98, d * 1.0, 1.62, snowm, overhang=.28); s.parent = root; s.location = (0, 0, h + .12); s.scale = (1.01, 1.0, .98)
    # windows on front (-y face)
    for wx in (-w * .28, w * .28):
        for wz in ([h * .62] if floors == 1 else [h * .3, h * .72]):
            on = lit * (.6 + .4 * rnd.random())
            box((wx, -d / 2 - .02, wz), (.9, .1, .95), TRIMM(), .03, parent=root)
            box((wx, -d / 2 - .06, wz), (.72, .06, .76), mat(f'winx{int(on*10)}', (255, 196, 110), .5, emit=4.5 * on, ecol=(255, 180, 90)) if on > .2 else mat('dark', (40, 44, 60)), .01, parent=root)
            box((wx, -d / 2 - .09, wz), (.06, .02, .76), TRIMM(), .0, parent=root); box((wx, -d / 2 - .09, wz), (.72, .02, .06), TRIMM(), .0, parent=root)
            box((wx, -d / 2 - .22, wz - .5), (1.0, .32, .1), snowm, .03, parent=root)
    box((0, -d / 2 - .05, .95), (1.0, .1, 1.9), mat(f'door{door}', door, .45), .04, parent=root)
    sphere((.3, -d / 2 - .14, .95), .06, mat('gold', (230, 180, 70), .25), parent=root)
    return root


def tree(x, y, s=1., lights_on=True, star=True, seed=1):
    root = empty((x, y, 0), name='tree')
    cyl((0, 0, .45 * s), .2 * s, .9 * s, mat('trunk', (110, 74, 48), .7), parent=root)
    g = [mat('pine1', (36, 96, 70), .6), mat('pine2', (44, 112, 82), .6)]
    for i, (z, r) in enumerate([(1.2, 1.5), (2.2, 1.15), (3.1, .8)]):
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r * s, radius2=.08 * s, depth=1.5 * s, location=(0, 0, z * s)); o = bpy.context.object
        _fin(o, g[i % 2], .06, 2, True, root)
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r * s * .7, radius2=.05 * s, depth=.5 * s, location=(0, 0, (z + .45) * s)); o = bpy.context.object
        _fin(o, mat('snowroof', (240, 244, 252), .7), .02, 1, True, root)
    rnd = random.Random(seed)
    if lights_on:
        for k in range(26):
            a = rnd.uniform(0, 6.28); z = rnd.uniform(.7, 3.4); r = max(.2, (1.5 - (z - .7) * .42)) * .78
            c = [(255, 200, 90), (230, 40, 50), (255, 230, 170)][k % 3]
            sphere((math.cos(a) * r * s, math.sin(a) * r * s, z * s), .07 * s, mat(f'bulb{k%3}', c, .3, emit=8, ecol=c), parent=root, seg=10)
    if star:
        bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=.32 * s, radius2=0, depth=.12 * s, location=(0, 0, 4.05 * s), rotation=(math.pi / 2, 0, 0))
        _fin(bpy.context.object, mat('star', (255, 214, 100), .3, emit=12, ecol=(255, 200, 90)), 0, 1, False, root)
    return root


def lamp(x, y, h=3.0):
    root = empty((x, y, 0))
    cyl((0, 0, h / 2), .07, h, mat('iron', (40, 42, 50), .4), parent=root)
    box((0, 0, h + .2), (.36, .36, .4), mat('lampglass', (255, 210, 140), .3, emit=10, ecol=(255, 190, 110)), .04, parent=root)
    box((0, 0, h + .45), (.5, .5, .1), mat('iron', (40, 42, 50), .4), .03, parent=root)
    l = point((x, y, h + .2), e=90, r=.2)
    return root


def gift(x, y, z=0., s=.6, col=(200, 34, 44), rib=(240, 190, 80), rot=0., name='gift'):
    root = empty((x, y, z), name=name); root.rotation_euler = (0, 0, rot)
    cm = mat(f'giftc{col}', col, .35); rm = mat(f'gift{rib}', rib, .25, spec=.6)
    box((0, 0, s * .42), (s, s, s * .84), cm, .03, parent=root)
    box((0, 0, s * .42), (s * 1.01, s * .16, s * .85), rm, .01, parent=root); box((0, 0, s * .42), (s * .16, s * 1.01, s * .85), rm, .01, parent=root)
    lid = empty((0, 0, s * .84), parent=root, name=name + '_lid')
    box((0, 0, s * .08), (s * 1.08, s * 1.08, s * .16), cm, .03, parent=lid); box((0, 0, s * .08), (s * .18, s * 1.1, s * .18), rm, .01, parent=lid)
    for a in (-.6, .6):
        box((a * s * .25, 0, s * .22), (s * .3, s * .12, s * .16), rm, .04, rot=(0, a, 0), parent=lid)
    return root, lid


def card(path, loc, h=1.0, rot=(math.pi / 2, 0, 0), emit=.35, parent=None, name='card'):
    im = Image.open(path); ar = im.width / im.height
    m = img_mat(path, emit=emit, rough=.3)
    o = plane(loc, h * ar, h, m, rot=rot, parent=parent, name=name)
    # thin card body behind for thickness
    return o


# ------------------------------------------------------------------ toy person (original design)
SKIN = (246, 206, 160)


def person(loc=(0, 0, 0), rot=0., shirt=(60, 110, 200), pants=(40, 50, 80), skin=SKIN, hat='beanie', hat_col=(46, 120, 86), scarf=(200, 34, 44),
           face='smile', hair_col=(90, 56, 36), shirt_img=None, name='p', s=.5):
    """Blocky toy figure: 2x2x1 torso, 1x2x1 limbs, rounded head - all with soft bevels. s = metres per unit."""
    root = empty(loc, name=name); root.rotation_euler = (0, 0, rot)
    sm = mat(f'shirt{shirt}', shirt, .5) if shirt_img is None else img_mat(shirt_img, 'shirtimg', 0, .6, alpha=False)
    pm = mat(f'pants{pants}', pants, .55); km = mat(f'skin{skin}', skin, .45)
    P = {}
    hips = empty((0, 0, 2 * s), parent=root, name=name + '_hips'); P['hips'] = hips
    torso = box((0, 0, 1 * s), (2 * s, 1 * s, 2 * s), sm, .12 * s, parent=hips)
    for side in (-1, 1):
        leg = empty((side * .5 * s, 0, 0), parent=hips, name=f'{name}_leg{side}')
        box((0, 0, -1 * s), (.98 * s, .98 * s, 2 * s), pm, .1 * s, parent=leg); P[f'leg{side}'] = leg
        arm = empty((side * 1.5 * s, 0, 1.8 * s), parent=hips, name=f'{name}_arm{side}')
        box((0, 0, -.8 * s), (.98 * s, .98 * s, 2 * s), sm if shirt_img is None else mat(f'sleeve{shirt}', shirt, .5), .1 * s, parent=arm)
        box((0, 0, -1.75 * s), (.96 * s, .96 * s, .3 * s), km, .1 * s, parent=arm)
        P[f'arm{side}'] = arm
    head = empty((0, 0, 2 * s), parent=hips, name=name + '_head'); P['head'] = head
    box((0, 0, .15 * s), (.7 * s, .7 * s, .3 * s), km, .05 * s, parent=head)
    hd = box((0, 0, .82 * s), (1.25 * s, 1.18 * s, 1.2 * s), km, .32 * s, 4, parent=head)
    fp = plane((0, -.6 * s, .78 * s), 1.0 * s, 1.0 * s, img_mat(face_tex(face), 'face_' + face, 0, .5), parent=head, name=name + '_face')
    if hat == 'beanie':
        hm = mat(f'hat{hat_col}', hat_col, .8)
        box((0, 0, 1.38 * s), (1.32 * s, 1.26 * s, .5 * s), hm, .2 * s, parent=head)
        box((0, 0, 1.12 * s), (1.38 * s, 1.32 * s, .22 * s), mat('knit', (240, 240, 236), .85), .08 * s, parent=head)
        sphere((0, 0, 1.72 * s), .22 * s, mat('knit', (240, 240, 236), .85), parent=head, seg=16)
    elif hat == 'hair':
        hm = mat(f'hair{hair_col}', hair_col, .6)
        box((0, .05 * s, 1.35 * s), (1.32 * s, 1.26 * s, .32 * s), hm, .14 * s, parent=head)
        box((0, .55 * s, 1.0 * s), (1.3 * s, .22 * s, .7 * s), hm, .1 * s, parent=head)
    elif hat == 'santa':
        hm = mat('santa', (210, 36, 46), .7)
        box((0, 0, 1.4 * s), (1.3 * s, 1.24 * s, .5 * s), hm, .2 * s, parent=head)
        box((0, 0, 1.12 * s), (1.4 * s, 1.34 * s, .24 * s), mat('knit', (240, 240, 236), .85), .1 * s, parent=head)
        sphere((.5 * s, .2 * s, 1.75 * s), .2 * s, mat('knit', (240, 240, 236), .85), parent=head, seg=16)
    if scarf:
        box((0, 0, 2.05 * s), (1.6 * s, 1.15 * s, .3 * s), mat(f'scarf{scarf}', scarf, .8), .12 * s, parent=hips)
        box((.45 * s, -.6 * s, 1.6 * s), (.36 * s, .14 * s, .8 * s), mat(f'scarf{scarf}', scarf, .8), .06 * s, parent=hips)
    P['root'] = root; P['s'] = s
    return P


def pose(P, t=0., walk=0., arms=None, head_yaw=0., head_pitch=0., bob=0., lean=0.):
    """arms = (left_pitch, right_pitch, left_roll, right_roll) radians (pitch negative = forward/up)."""
    sw = math.sin(t * 7.5) * walk
    s = P['s']
    P['hips'].location.z = 2 * s + abs(math.sin(t * 7.5)) * .08 * walk + bob
    P['hips'].rotation_euler = (lean, 0, 0)
    P['leg-1'].rotation_euler = (sw * .6, 0, 0); P['leg1'].rotation_euler = (-sw * .6, 0, 0)
    if arms is None: arms = (-sw * .7, sw * .7, 0, 0)
    P['arm-1'].rotation_euler = (arms[0], -arms[2], 0); P['arm1'].rotation_euler = (arms[1], arms[3], 0)
    P['head'].rotation_euler = (head_pitch, 0, head_yaw)


def camera(loc, target, lens=32, dof=None):
    sc = bpy.context.scene
    if sc.camera is None:
        bpy.ops.object.camera_add(); sc.camera = bpy.context.object
    c = sc.camera; c.location = loc; d = Vector(target) - Vector(loc); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    c.data.lens = lens; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 24 * 1.0
    if dof:
        c.data.dof.use_dof = True; c.data.dof.focus_distance = dof[0]; c.data.dof.aperture_fstop = dof[1]
    else: c.data.dof.use_dof = False
    return c


def render(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
