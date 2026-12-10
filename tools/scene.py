#!/usr/bin/env python3
"""
Via Sacra scenes: figures from the kit + props (environment, hand-held, interior) on one stage, frame by frame.

Made for the video generator: a scene is a background plus layers with depth; `Scene.frame(t, cam)` returns one
RGB frame for time t and a camera, so a film moves the camera, adds parallax, and animates any layer.

    python3 tools/scene.py auto outdoor out.png --seed 3 --theme medieval --figures 3
    python3 tools/scene.py auto interior out.png --seed 5 --theme church
    python3 tools/scene.py auto outdoor spec.json --seed 3          # write the spec instead of a picture
    python3 tools/scene.py render spec.json out.png
    python3 tools/scene.py film spec.json out.mp4 --seconds 6 --pan 0.12 --zoom 1.0 1.12
    python3 tools/scene.py layers spec.json outdir/                  # background + every layer as PNG + placement JSON

From the film code:
    from scene import Scene, auto_outdoor
    sc = Scene(auto_outdoor(seed=3))           # or Scene(json.load(open('spec.json')))
    sc.el('fig0')['x'] += 0.1                   # any element can be moved between frames
    rgb = sc.frame(t, dict(x=0.05 * t, y=0, zoom=1 + 0.02 * t))   # numpy HxWx3 uint8

Spec (all sizes relative, so one spec renders at any resolution):
  size      [W, H] px                         default [1920, 1080]
  kind      outdoor | interior
  bg        gold | lapis | parchment | sky    (outdoor sky; interior uses the wall)
  ground    y of feet at depth 0, fraction of H          default .93
  horizon   y of feet at depth 1, fraction of H          default .58 outdoor, .70 interior
  fig       height of a standing figure (with head) at depth 0, fraction of H   default .62
  decor     size multiplier for every prop that is not held                     default .72
            RULE: figures are bigger than the decor and stand in front of it. Props are scaled by `decor`, nothing in front of
            depth .35 may be taller than .9 figure, no building / tree / beast / furniture appears on screen taller than
            `decor_cap` (.85) of a front figure (mountains, hills, water and the room wall are backdrop and exempt), figures sit at the smallest depth, far props fade toward the background
            colour (haze) and figures cast a soft ground shadow, so they never melt into the scenery.
  far_scale size multiplier at depth 1                   default .45
  zoom_max  sprites are prepared for this camera zoom    default 1.3
  palette   {ground: [r,g,b], wall: [...], floor: [[...],[...]]}  optional
  items     list of elements, each:
     id     unique name (optional)
     prop   'category/name' (see data/props_meta.json)   -- or --
     figure {head, body, hold: {F: prop, B: prop}, wings: prop, halo: true, seed, arms}
     x      horizontal position of the base, fraction of W at camera x = 0 (outside 0..1 = off screen, for pans)
     depth  0 = front, 1 = far
     alt    lift above the ground in figure heights (birds in the sky, windows on a wall)
     scale  extra size multiplier            flip  mirror the whole element
     z      tie-break inside the same depth (bigger = in front)
     anim   {bob: amp, sway: deg, walk: speed (W per s), drift: [vx, amp], phase: p}
Camera: {x: pan in frame widths, y: pan in frame heights, zoom}; far layers move less (parallax 1 - .8 depth).
"""
import argparse, json, math, os, random, subprocess, sys
import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assemble import Kit, ROOT  # noqa: E402

INK = (58, 38, 26)
GOLD = (196, 152, 64)


# ============================================================================ props catalogue
class Props:
    def __init__(self, root=ROOT):
        self.meta = json.load(open(os.path.join(root, 'data', 'props_meta.json')))
        self.root = root
        self._im = {}

    def image(self, key):
        if key not in self._im:
            self._im[key] = Image.open(os.path.join(self.root, 'kit', 'props', key + '.png')).convert('RGBA')
        return self._im[key]

    def find(self, group=None, role=None, tags=None, exclude=(), cats=None):
        """Keys matching group/role; tags = any-of; cats = allowed categories."""
        out = []
        for k, m in self.meta.items():
            if group and m['group'] != group: continue
            if role and m['role'] not in ([role] if isinstance(role, str) else role): continue
            if cats and k.split('/')[0] not in cats: continue
            if tags and not set(tags) & set(m['tags']): continue
            if any(e in k for e in exclude): continue
            out.append(k)
        return sorted(out)


# ============================================================================ backgrounds
def _noise(h, w, scale, seed):
    rng = np.random.default_rng(seed)
    n = rng.random((max(2, h // scale + 2), max(2, w // scale + 2))).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)


def paint_sky(W, H, kind, seed=0):
    if kind == 'gold':
        img = np.zeros((H, W, 3), np.float32) + np.array(GOLD, np.float32)
        cell = max(24, W // 28)
        rng = np.random.default_rng(seed)
        for y in range(0, H, cell):
            for x in range(-(y // cell % 2) * cell // 2, W, cell):
                img[y:y + cell, max(0, x):x + cell] *= rng.uniform(.9, 1.08)
        img *= (0.92 + 0.16 * _noise(H, W, 40, seed + 1))[..., None]
        img[::cell, :] *= .86
        for y in range(0, H, cell):
            off = -(y // cell % 2) * cell // 2
            for x in range(off, W, cell):
                if x >= 0: img[y:y + cell, x:x + 1] *= .88
        return img.clip(0, 255).astype(np.uint8)
    if kind == 'lapis':
        g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        img = (1 - g) * np.array([30, 52, 120], np.float32) + g * np.array([52, 86, 160], np.float32)
        img = np.repeat(img, W, 1) * (0.9 + 0.2 * _noise(H, W, 30, seed))[..., None]
        rng = np.random.default_rng(seed)
        for _ in range(W * H // 9000):            # little gold stars, as in painted vaults
            x, y, r = rng.integers(0, W), rng.integers(0, H), max(2, W // 500)
            cv2.circle(img, (int(x), int(y)), int(r), (215, 175, 80), -1, cv2.LINE_AA)
        return img.clip(0, 255).astype(np.uint8)
    if kind == 'sky':
        g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        img = (1 - g) * np.array([120, 160, 205], np.float32) + g * np.array([225, 225, 210], np.float32)
        return (np.repeat(img, W, 1) * (0.96 + 0.08 * _noise(H, W, 60, seed))[..., None]).clip(0, 255).astype(np.uint8)
    img = np.zeros((H, W, 3), np.float32) + np.array([236, 222, 190], np.float32)
    return (img * (0.92 + 0.12 * _noise(H, W, 25, seed))[..., None]).clip(0, 255).astype(np.uint8)


def paint_ground(img, y0, col, seed=0):
    """Earth band from y0 down, wavy ink edge, darker towards the front."""
    H, W = img.shape[:2]
    xs = np.arange(W)
    edge = y0 + (H * .012) * np.sin(xs / W * 2 * math.pi * 1.5 + seed) + (H * .006) * np.sin(xs / W * 2 * math.pi * 5.3 + seed * 2)
    yy = np.arange(H)[:, None]
    mask = yy >= edge[None, :]
    g = np.clip((yy - y0) / max(1, H - y0), 0, 1).astype(np.float32)
    base = np.array(col, np.float32)
    band = base[None, None, :] * (1.05 - .25 * g)[..., None] * (0.9 + 0.2 * _noise(H, W, 18, seed + 7))[..., None]
    out = img.astype(np.float32)
    out[mask] = band[mask]
    pts = np.stack([xs, edge], 1).astype(np.int32)
    cv2.polylines(out, [pts], False, INK, max(2, H // 300), cv2.LINE_AA)
    return out.clip(0, 255).astype(np.uint8)


def paint_interior(W, H, floor_y, pal, seed=0):
    wall = np.array(pal.get('wall', [214, 196, 160]), np.float32)
    img = np.zeros((H, W, 3), np.float32) + wall
    img *= (0.95 + 0.07 * _noise(H, W, 60, seed))[..., None]
    bh = max(18, H // 22); bw = bh * 2
    for r, y in enumerate(range(int(floor_y) - bh, -bh, -bh)):          # ashlar blocks
        cv2.line(img, (0, y), (W, y), (150, 128, 96), max(1, H // 700), cv2.LINE_AA)
        off = (r % 2) * bw // 2
        for x in range(-off, W, bw):
            cv2.line(img, (x, y), (x, y + bh), (150, 128, 96), max(1, H // 700), cv2.LINE_AA)
    # floor: two-colour tiles in rows that shrink toward the wall
    c1, c2 = [np.array(c, np.float32) for c in pal.get('floor', [[176, 74, 52], [226, 206, 166]])]
    y, row, th = float(floor_y), 0, H * .028
    while y < H:
        h = th * (1 + row * .35)
        tw = h * 2.2
        for i, x in enumerate(np.arange(-(row % 2) * tw / 2, W, tw)):
            c = c1 if (i + row) % 2 else c2
            cv2.rectangle(img, (int(x), int(y)), (int(x + tw), int(y + h)), c.tolist(), -1)
            cv2.rectangle(img, (int(x), int(y)), (int(x + tw), int(y + h)), INK, max(1, H // 800), cv2.LINE_AA)
        y += h; row += 1
    cv2.line(img, (0, int(floor_y)), (W, int(floor_y)), INK, max(2, H // 300), cv2.LINE_AA)
    shade = np.clip((np.arange(H) - floor_y) / (H - floor_y + 1), 0, 1)[:, None, None]
    img = np.where(np.arange(H)[:, None, None] >= floor_y, img * (1.02 - .18 * shade), img)
    return img.clip(0, 255).astype(np.uint8)


# ============================================================================ scene
class Scene:
    def __init__(self, spec, kit=None, props=None):
        self.spec = spec
        self.kit = kit or Kit()
        self.props = props or Props()
        self.W, self.H = spec.get('size', [1920, 1080])
        self.kind = spec.get('kind', 'outdoor')
        self.ground = spec.get('ground', .93) * self.H
        self.horizon = spec.get('horizon', .58 if self.kind == 'outdoor' else .70) * self.H
        self.fig = spec.get('fig', .62) * self.H
        self.decor = spec.get('decor', .72)
        self.far_scale = spec.get('far_scale', .45)
        self.zmax = spec.get('zoom_max', 1.3)
        self.items = spec['items']
        for i, it in enumerate(self.items):
            it.setdefault('id', f'e{i}')
        self._sprites = {}
        self.bg = self._background()

    def el(self, id_):
        return next(it for it in self.items if it['id'] == id_)

    # ---------------------------------------------------------------- geometry
    def sc(self, d):
        return 1 - (1 - self.far_scale) * d

    def feet_y(self, d):
        return self.ground + (self.horizon - self.ground) * d

    def _background(self):
        pal = self.spec.get('palette', {})
        if self.kind == 'interior':
            return paint_interior(self.W, self.H, self.feet_y(self.spec.get('wall_depth', .62)), pal, self.spec.get('seed', 0))
        img = paint_sky(self.W, self.H, self.spec.get('bg', 'gold'), self.spec.get('seed', 0))
        return paint_ground(img, self.feet_y(1.0) - self.H * .02, pal.get('ground', [112, 128, 70]), self.spec.get('seed', 0))

    # ---------------------------------------------------------------- sprites (prepared once, at zoom_max)
    def sprite(self, it):
        if it['id'] in self._sprites:
            return self._sprites[it['id']]
        d = it.get('depth', 0); s = self.sc(d) * it.get('scale', 1) * self.zmax
        if 'figure' in it:
            f = it['figure']
            b = self.kit.bodies[f['body']]
            px = self.fig * s / (8.0 * b['H'])             # output px per body px (whole figure with head is about 8 H)
            im, info = self.kit.render(f['head'], f['body'], seed=f.get('seed', 0), scale=px, hold=f.get('hold'), wings=f.get('wings'),
                                       halo=f.get('halo'), arms=f.get('arms'), info=True, allow_invalid=True)
            ax, ay = info['feet']
        else:
            m = self.props.meta[it['prop']]
            src = self.props.image(it['prop'])
            fh = m['fh'] * self.decor
            if d < .35 and m['role'] not in ('wall', 'water'):
                fh = min(fh, .9)                              # nothing in the foreground outgrows a figure
            if m['role'] not in ('far', 'hill', 'wall', 'water', 'sea'):
                fh = min(fh, self.spec.get('decor_cap', .85) / max(self.sc(d), 1e-3))   # on screen never taller than .85 of a front figure
            h = max(4, int(round(fh * self.fig * s)))
            im = src.resize((max(2, int(round(src.width * h / src.height))), h), Image.LANCZOS)
            ax, ay = im.width / 2, im.height
            hz = self.spec.get('haze', .35) * max(0.0, d - .25) / .75
            if hz > 0:                                         # far scenery melts a little into the background colour
                a = np.array(im).astype(np.float32); tone = self.bg.reshape(-1, 3).mean(0)
                a[..., :3] = a[..., :3] * (1 - hz) + tone * hz
                im = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
        if it.get('flip'):
            im = im.transpose(Image.FLIP_LEFT_RIGHT); ax = im.width - ax
        a = np.array(im)
        spr = (a, float(ax), float(ay))
        self._sprites[it['id']] = spr
        return spr

    def prepare(self):
        for it in self.items:
            self.sprite(it)
        return self

    # ---------------------------------------------------------------- one frame
    def placement(self, it, t, cam):
        """Screen affine for an element: sprite px -> frame px."""
        d = it.get('depth', 0); an = it.get('anim', {}); ph = an.get('phase', hash(it['id']) % 628 / 100)
        x = it['x'] + an.get('walk', 0) * t
        y_lift = it.get('alt', 0) * self.fig * self.sc(d)
        rot = 0.0
        if 'bob' in an:
            y_lift += an['bob'] * self.fig * (0.5 + 0.5 * math.sin(t * 2 * math.pi * an.get('freq', 1.6 if an.get('walk') else .35) + ph))
        if 'sway' in an:
            rot = an['sway'] * math.sin(t * 2 * math.pi * .25 + ph)
        if 'drift' in an:
            vx, amp = an['drift']; x += vx * t; y_lift += amp * self.fig * math.sin(t * 2.2 + ph)
        par = 1 - .8 * d
        sx = (x - cam.get('x', 0) * par) * self.W
        sy = self.feet_y(d) - y_lift - cam.get('y', 0) * par * self.H
        z = cam.get('zoom', 1)
        cx, cy = self.W / 2, self.H * .62
        a, ax, ay = self.sprite(it)
        k = z / self.zmax                             # sprite was prepared at zoom_max
        th = math.radians(rot); c, s_ = math.cos(th) * k, math.sin(th) * k
        X, Y = (sx - cx) * z + cx, (sy - cy) * z + cy
        M = np.array([[c, -s_, X - (c * ax - s_ * ay)], [s_, c, Y - (s_ * ax + c * ay)]], np.float32)
        return a, M

    def order(self):
        return sorted(self.items, key=lambda it: (-it.get('depth', 0), it.get('z', 0)))

    def frame(self, t=0.0, cam=None):
        cam = cam or {}
        z = cam.get('zoom', 1)
        if z != 1 or cam.get('y'):
            cx, cy = self.W / 2, self.H * .62
            M = np.array([[z, 0, cx - z * cx], [0, z, cy - z * cy - cam.get('y', 0) * .2 * self.H * z]], np.float32)
            out = cv2.warpAffine(self.bg, M, (self.W, self.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        else:
            out = self.bg.copy()
        if cam.get('x'):                                     # the sky/ground drift a little with the pan
            out = np.roll(out, -int(cam['x'] * .1 * self.W) % self.W, axis=1)
        for it in self.order():
            if it.get('hidden'):
                continue
            a, M = self.placement(it, t, cam)
            h, w = a.shape[:2]
            if 'figure' in it or self.props.meta.get(it.get('prop'), {}).get('role') in ('animal', 'seat', 'furniture', 'feature'):
                d = it.get('depth', 0); z = cam.get('zoom', 1)
                fx = M[0, 0] * self.sprite(it)[1] + M[0, 1] * self.sprite(it)[2] + M[0, 2]
                fy = M[1, 0] * self.sprite(it)[1] + M[1, 1] * self.sprite(it)[2] + M[1, 2]
                if it.get('alt', 0) == 0:
                    rw = int(w * M[0, 0] * .42); rh = max(2, int(self.fig * self.sc(d) * z * .025))
                    x0s, y0s = max(0, int(fx - rw * 1.6)), max(0, int(fy - rh * 3))
                    x1s, y1s = min(self.W, int(fx + rw * 1.6)), min(self.H, int(fy + rh * 3))
                    if x1s > x0s and y1s > y0s:
                        sh = np.zeros((y1s - y0s, x1s - x0s), np.float32)
                        cv2.ellipse(sh, (int(fx - x0s), int(fy - y0s)), (max(1, rw), rh), 0, 0, 360, .32, -1, cv2.LINE_AA)
                        sh = cv2.GaussianBlur(sh, (0, 0), max(1, rh * .6))[..., None] * (it.get('fade') if it.get('fade') is not None else 1)
                        out[y0s:y1s, x0s:x1s] = (out[y0s:y1s, x0s:x1s].astype(np.float32) * (1 - sh) + np.array(INK, np.float32) * sh).astype(np.uint8)
            pts = M @ np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float32).T
            x0, y0 = max(0, int(pts[0].min()) - 1), max(0, int(pts[1].min()) - 1)
            x1, y1 = min(self.W, int(pts[0].max()) + 2), min(self.H, int(pts[1].max()) + 2)
            if x1 <= x0 or y1 <= y0:
                continue
            M2 = M.copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
            layer = cv2.warpAffine(a, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if M[0, 0] < .9 else cv2.INTER_LINEAR,
                                   borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
            al = layer[..., 3:4].astype(np.float32) / 255
            if it.get('fade') is not None:
                al *= it['fade']
            roi = out[y0:y1, x0:x1].astype(np.float32)
            out[y0:y1, x0:x1] = (roi * (1 - al) + layer[..., :3].astype(np.float32) * al).astype(np.uint8)
        return out

    # ---------------------------------------------------------------- export
    def layers(self, outdir):
        os.makedirs(outdir, exist_ok=True)
        Image.fromarray(self.bg).save(os.path.join(outdir, 'background.png'))
        place = []
        for it in self.order():
            a, ax, ay = self.sprite(it)
            Image.fromarray(a).save(os.path.join(outdir, f"{it['id']}.png"))
            d = it.get('depth', 0)
            place.append(dict(id=it['id'], file=f"{it['id']}.png", anchor=[ax, ay], x=it['x'] * self.W, y=self.feet_y(d) - it.get('alt', 0) * self.fig * self.sc(d),
                              depth=d, parallax=1 - .8 * d, prepared_zoom=self.zmax, anim=it.get('anim', {})))
        json.dump(dict(size=[self.W, self.H], layers=place), open(os.path.join(outdir, 'layers.json'), 'w'), indent=1)
        return place


# ============================================================================ automatic scenes
def _is_seated(kit, b):
    return kit.is_seated(b)


def pick_figure(kit, props, rng, role, seated=False, sex=None):
    """A valid head/body for a role, with props that fit the role in the hands."""
    body_role = {'angel': 'holy', 'saint': 'holy'}.get(role, role)
    bodies = [b for b in kit.index['bodies'] if kit.body_tag(b)['role'] == body_role and _is_seated(kit, b) == seated
              and (not sex or kit.body_tag(b)['sex'] in (sex, 'u'))]
    if not bodies:
        bodies = [b for b in kit.index['bodies'] if _is_seated(kit, b) == seated]
    rng.shuffle(bodies)
    for b in bodies:
        heads = [h for h in kit.index['heads'] if not kit.why(h, b) and not kit.head_tag(h)['grot']]
        if heads:
            head = rng.choice(heads); break
    f = dict(head=head, body=b, seed=rng.randrange(10 ** 6), hold={})
    want = {'angel': ['angel', 'holy'], 'saint': ['saint', 'holy'], 'holy': ['holy', 'saint'], 'royal': ['royal'], 'clergy': ['clergy'],
            'monk': ['monk'], 'nun': ['nun', 'monk'], 'soldier': ['soldier'], 'ancient': ['ancient'], 'poor': ['poor'], 'common': ['common']}.get(role, ['common'])
    SKIP = ('crown', 'mitre', 'tiara', 'halo', 'wing', 'nails', 'thorns', 'comb', 'ring', 'broken-chains', 'bucket-pouring', 'cord-knot', 'scapular', 'medal', 'ihs')
    right = props.find('hand', ['pole', 'blade', 'small'], tags=want, exclude=SKIP)
    if right and rng.random() < .85:
        f['hold']['F'] = rng.choice(right)
    smalls = props.find('hand', 'small', tags=want, exclude=SKIP + ('shield',))
    if role == 'soldier' and rng.random() < .6:
        smalls = props.find('hand', 'small', tags=['soldier'], cats=['weapons-tools'])
        smalls = [s for s in smalls if 'shield' in s] or smalls
    if smalls and rng.random() < .45:
        f['hold']['B'] = rng.choice(smalls)
    if role in ('angel', 'saint', 'holy') or (role in ('clergy', 'monk', 'nun') and rng.random() < .3):
        f['halo'] = True
    if role == 'angel':
        f['wings'] = rng.choice([w for w in props.find('hand', 'wings') if 'black' not in w])
    # holding something: prefer grip-ready arms (right arm hanging holds poles; a raised left hand shows the small thing)
    rr = random.Random(f['seed'])
    f['arms'] = kit.random_arms(b, rr)
    return f


THEMES = {
    'medieval': dict(build=['medieval', 'holy'], trees=['tree', 'fir', 'cypress', 'tree-oak'], bg='gold', ground=[112, 128, 70], roles=['common', 'clergy', 'soldier', 'royal', 'monk', 'holy']),
    'ancient': dict(build=['ancient'], trees=['olive', 'palm', 'cypress'], bg='gold', ground=[170, 140, 82], roles=['ancient', 'holy', 'poor', 'common']),
    'desert': dict(build=['ancient'], trees=['palm', 'olive'], bg='gold', ground=[196, 160, 92], roles=['ancient', 'holy', 'poor']),
    'sea': dict(build=['medieval', 'sea'], trees=['tree', 'cypress'], bg='lapis', ground=[150, 140, 96], roles=['common', 'holy', 'poor']),
    'holy': dict(build=['holy'], trees=['cypress', 'olive', 'tree'], bg='gold', ground=[104, 124, 72], roles=['holy', 'angel', 'clergy', 'saint']),
}


def auto_outdoor(seed=0, theme='medieval', figures=3, size=(1920, 1080), roles=None, kit=None, props=None):
    kit = kit or Kit(); props = props or Props(); rng = random.Random(seed); T = THEMES[theme]
    items = []
    add = lambda **k: items.append(k)
    # far: mountains / hills across the horizon
    far = props.find('env', 'far') if theme != 'desert' else props.find('env', 'hill', tags=['desert'])
    for i, x in enumerate(np.linspace(-.05, 1.05, rng.randint(3, 4))):
        add(id=f'far{i}', prop=rng.choice(far), x=float(x + rng.uniform(-.06, .06)), depth=rng.uniform(.9, 1.0), scale=rng.uniform(.85, 1.15), flip=rng.random() < .5)
    hills = props.find('env', 'hill', tags=['desert'] if theme == 'desert' else None, exclude=('waterfall', 'island', 'shore', 'cliff-tower', 'sea-rocks', 'cave', 'tomb', 'spring'))
    for i in range(rng.randint(1, 3)):
        add(id=f'hill{i}', prop=rng.choice(hills), x=rng.uniform(0, 1), depth=rng.uniform(.75, .88), scale=rng.uniform(.8, 1.1))
    if theme == 'sea':
        wk = rng.choice(['water/water-calm', 'water/water-calm-2', 'water/waves-medium'])
        im = props.image(wk); sc_ = 1.0
        pw = im.width / im.height * props.meta[wk]['fh'] * .62 * .72 * (1 - .55 * .72) * sc_ * 9 / 16   # piece width in frame widths
        for i, x in enumerate(np.arange(-.3, 1.4, pw * .97)):
            add(id=f'sea{i}', prop=wk, x=float(x), depth=.72, scale=sc_, z=-2)
        add(id='ship', prop='saint-symbols/ship', x=rng.uniform(.6, .85), depth=.68, scale=1.3, anim=dict(bob=.006, sway=1.5))
    # buildings
    builds = props.find('env', 'building', tags=T['build'], cats=['castles-churches', 'buildings-eras', 'houses-large', 'ancient-large'])
    builds = [b for b in builds if 'modern' not in props.meta[b]['tags']]
    for i in range(rng.randint(1, 3)):
        side = [rng.uniform(.02, .25), rng.uniform(.72, .98), rng.uniform(.3, .7)][i]
        add(id=f'build{i}', prop=rng.choice(builds), x=side, depth=rng.uniform(.45, .65), flip=rng.random() < .3)
    # trees and plants
    trees = [t for t in props.find('env', 'tree') if any(w in t for w in T['trees'])]
    for i in range(rng.randint(2, 4)):
        add(id=f'tree{i}', prop=rng.choice(trees), x=rng.uniform(0, 1), depth=rng.uniform(.4, .75), anim=dict(sway=.8))
    plants = props.find('env', 'plant', cats=['trees-plants'])
    for i in range(rng.randint(2, 5)):
        add(id=f'plant{i}', prop=rng.choice(plants), x=rng.choice([rng.uniform(.0, .15), rng.uniform(.85, 1.0)]), depth=rng.uniform(.06, .2), z=5, anim=dict(sway=1.5))
    # animals and birds
    if rng.random() < .7:
        an = props.find('env', 'animal', cats=['animals'])
        if theme in ('ancient', 'desert'): an = [a for a in an if any(w in a for w in ('sheep', 'lamb', 'goat', 'donkey', 'camel', 'ox', 'ram'))]
        for i in range(rng.randint(1, 3)):
            add(id=f'animal{i}', prop=rng.choice(an), x=rng.uniform(.05, .95), depth=rng.uniform(.18, .4), flip=rng.random() < .5, anim=dict(bob=.003))
    for i in range(rng.randint(0, 2)):
        add(id=f'flyer{i}', prop=rng.choice(props.find('env', ['flyer'])), x=rng.uniform(.1, .9), depth=rng.uniform(.3, .6), alt=rng.uniform(1.0, 1.6),
            anim=dict(drift=[rng.choice([-1, 1]) * .03, .03]))
    # figures
    roles = roles or [rng.choice(T['roles']) for _ in range(figures)]
    xs = np.linspace(.5 - .14 * (len(roles) - 1), .5 + .14 * (len(roles) - 1), len(roles)) if len(roles) > 1 else [.5]
    for i, (role, x) in enumerate(zip(roles, xs)):
        f = pick_figure(kit, props, rng, role)
        add(id=f'fig{i}', figure=f, x=float(x + rng.uniform(-.03, .03)), depth=rng.uniform(.0, .05), z=10, flip=x > .55, anim=dict(bob=.004), role=role)
    return dict(size=list(size), kind='outdoor', bg=T['bg'], seed=seed, palette=dict(ground=T['ground']), items=items)


INTERIORS = {
    'church': dict(arch=['arch-pointed-red', 'arch-gothic-vault', 'arch-round-blue', 'arch-tracery'], feature=['altar', 'pulpit', 'niche-statue'],
                   furn=['lectern', 'bench'], small=['reliquary', 'vase', 'basket-roses', 'oil-lamp'], roles=['clergy', 'monk', 'holy', 'nun', 'common'],
                   window='window-lancet', wall=[214, 198, 166], floor=[[176, 74, 52], [226, 206, 166]]),
    'hall': dict(arch=['arch-round-red', 'arch-round', 'arch-round-cream', 'column', 'column-twisted'], feature=['fireplace'], furn=['table-draped', 'chest-fleur-de-lis', 'cabinet-gothic'],
                 small=['barrel', 'amphora', 'chest-blue', 'jug'], roles=['royal', 'soldier', 'common', 'clergy'], window='window-double',
                 wall=[210, 190, 150], floor=[[60, 88, 140], [222, 200, 156]]),
    'study': dict(arch=['arch-round', 'arch-round-cream'], feature=['fireplace', 'niche-statue'], furn=['lectern', 'bookshelf', 'table', 'cabinet'],
                  small=['hourglass', 'inkwell', 'writing-slate', 'abacus', 'chest'], roles=['monk', 'clergy', 'holy'], window='window-shutters',
                  wall=[206, 186, 150], floor=[[150, 110, 70], [210, 180, 130]]),
    'home': dict(arch=['arch-round', 'door-wood'], feature=['oven', 'fireplace'], furn=['table', 'bed', 'cradle', 'wardrobe', 'chest'],
                 small=['cauldron', 'jug', 'basket-food', 'bucket', 'barrel', 'bread'], roles=['common', 'poor', 'holy'], window='window-shutters',
                 wall=[204, 180, 140], floor=[[140, 100, 64], [196, 164, 116]]),
}


def auto_interior(seed=0, theme='church', figures=3, size=(1920, 1080), roles=None, seated=None, kit=None, props=None):
    kit = kit or Kit(); props = props or Props(); rng = random.Random(seed); T = INTERIORS[theme]
    items = []; add = lambda **k: items.append(k)
    WD = .62
    key = lambda n: next(k for k in props.meta if k.endswith('/' + n) and props.meta[k]['group'] in ('interior', 'hand', 'env'))
    # back wall: an arcade of one arch type, windows between
    arch = key(rng.choice(T['arch'])); AS = 1.6
    aw = props.image(arch).width / props.image(arch).height * props.meta[arch]['fh'] * .62 * .72 * (1 - .55 * WD) * AS   # width in frame heights (fig .62, decor .72)
    n = int(math.ceil((16 / 9) / aw)) + 2
    for i in range(n):
        add(id=f'arch{i}', prop=arch, x=(i - .5) * aw * 9 / 16, depth=WD, scale=AS, z=0)
    win = key(T['window'])
    for i in range(1, n, 2):
        add(id=f'win{i}', prop=win, x=(i - .5) * aw * 9 / 16, depth=WD + .01, alt=.8, scale=1.5, z=-1)
    # feature in the middle of the back
    add(id='feature', prop=key(rng.choice(T['feature'])), x=rng.choice([.5, .5, .3, .7]), depth=.5, z=1)
    # furniture at the sides
    for i, side in enumerate([rng.uniform(.04, .2), rng.uniform(.8, .96)][:rng.randint(1, 2)]):
        add(id=f'furn{i}', prop=key(rng.choice(T['furn'])), x=side, depth=rng.uniform(.3, .45), flip=side > .5, z=2)
    for i in range(rng.randint(1, 3)):
        add(id=f'small{i}', prop=key(rng.choice(T['small'])), x=rng.choice([rng.uniform(.03, .2), rng.uniform(.8, .97)]), depth=rng.uniform(.02, .18), z=6)
    # figures, some seated on a throne / bench behind them
    roles = roles or [rng.choice(T['roles']) for _ in range(figures)]
    xs = np.linspace(.5 - .15 * (len(roles) - 1), .5 + .15 * (len(roles) - 1), len(roles)) if len(roles) > 1 else [.5]
    seat_i = seated if seated is not None else ([rng.randrange(len(roles))] if rng.random() < .6 else [])
    for i, (role, x) in enumerate(zip(roles, xs)):
        sit = i in seat_i
        f = pick_figure(kit, props, rng, role, seated=sit)
        d = rng.uniform(.0, .05)
        if sit:
            seat = 'throne' if role in ('royal', 'holy', 'saint') else ('bishops-throne' if role == 'clergy' else rng.choice(['chair-carved', 'bench', 'chair']))
            add(id=f'seat{i}', prop=key(seat), x=float(x) + .012, depth=d + .015, z=9, scale=1.05)
            f['hold'].pop('F', None) if f['hold'].get('F') and props.meta[f['hold']['F']]['role'] == 'pole' else None
        add(id=f'fig{i}', figure=f, x=float(x), depth=d, z=10, flip=x > .55, anim=dict(bob=.003), role=role)
    return dict(size=list(size), kind='interior', seed=seed, wall_depth=WD, palette=dict(wall=T['wall'], floor=T['floor']), items=items)


# ============================================================================ film helper
def film(scene, out, seconds=6, fps=30, pan=(0.0, 0.1), zoom=(1.0, 1.1), crf=18):
    """Simple test move: eased pan + push-in, raw frames piped to ffmpeg."""
    W, H = scene.W, scene.H
    scene.prepare()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n = int(seconds * fps)
    for i in range(n):
        u = i / max(1, n - 1); e = u * u * (3 - 2 * u)
        cam = dict(x=pan[0] + (pan[1] - pan[0]) * e, zoom=zoom[0] + (zoom[1] - zoom[0]) * e)
        p.stdin.write(scene.frame(i / fps, cam).tobytes())
    p.stdin.close(); p.wait()
    return out


def _j(o):
    return o.item() if hasattr(o, 'item') else str(o)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    a1 = sp.add_parser('auto'); a1.add_argument('kind', choices=['outdoor', 'interior']); a1.add_argument('out')
    a1.add_argument('--seed', type=int, default=0); a1.add_argument('--theme'); a1.add_argument('--figures', type=int, default=3)
    a1.add_argument('--roles', help='comma list: holy,angel,clergy,monk,nun,soldier,royal,common,poor,ancient,saint')
    a1.add_argument('--size', default='1920x1080')
    a2 = sp.add_parser('render'); a2.add_argument('spec'); a2.add_argument('out'); a2.add_argument('--t', type=float, default=0)
    a3 = sp.add_parser('film'); a3.add_argument('spec'); a3.add_argument('out'); a3.add_argument('--seconds', type=float, default=6)
    a3.add_argument('--fps', type=int, default=30); a3.add_argument('--pan', type=float, default=.1); a3.add_argument('--zoom', type=float, nargs=2, default=[1.0, 1.1])
    a4 = sp.add_parser('layers'); a4.add_argument('spec'); a4.add_argument('outdir')
    a = ap.parse_args()
    if a.cmd == 'auto':
        W, H = map(int, a.size.split('x')); roles = a.roles.split(',') if a.roles else None
        spec = (auto_outdoor(a.seed, a.theme or 'medieval', a.figures, (W, H), roles) if a.kind == 'outdoor'
                else auto_interior(a.seed, a.theme or 'church', a.figures, (W, H), roles))
        if a.out.endswith('.json'):
            json.dump(spec, open(a.out, 'w'), indent=1, default=_j); print('spec', a.out)
        else:
            Image.fromarray(Scene(spec).frame(0)).save(a.out); json.dump(spec, open(os.path.splitext(a.out)[0] + '.json', 'w'), indent=1, default=_j); print('saved', a.out)
    elif a.cmd == 'render':
        Image.fromarray(Scene(json.load(open(a.spec))).frame(a.t)).save(a.out); print('saved', a.out)
    elif a.cmd == 'film':
        film(Scene(json.load(open(a.spec))), a.out, a.seconds, a.fps, (-a.pan / 2, a.pan / 2), a.zoom); print('saved', a.out)
    elif a.cmd == 'layers':
        Scene(json.load(open(a.spec))).layers(a.outdir); print('layers', a.outdir)


if __name__ == '__main__':
    main()
