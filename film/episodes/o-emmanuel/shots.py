import sys, os, json, math, subprocess, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(FILM, '..', 'tools')); sys.path.insert(0, FILM)
PROJ = os.environ.get('PROJ', '.')   # project folder: vo/, seg/, still/
from multiprocessing import Pool
import tex
from scene import Scene, Props, Kit

W, H, FPS = 1080, 1920, 24
DUR = json.load(open(os.path.join(PROJ, 'vo', 'dur.json')))
LEAD, TAIL = 0.35, 0.3          # silence before the voice / after it inside a shot
HORIZON = 0.50; GROUND = 0.76

# ---- cast (no hand props unless the story needs them)
MARY = dict(head='w-05', body='s9-03')
ANG = [dict(head='m-young-01', body='s5-01', wings='wings/wing-spread-a-white'),
       dict(head='m-young-02', body='s1-00', wings='wings/wing-spread-a-gold'),
       dict(head='m-young-04', body='s1-02', wings='wings/wing-spread-a-blue'),
       dict(head='m-young-03', body='s1-00', wings='wings/wing-spread-b-cream')]
PIL = [('m-old-02', 's6-04'), ('m-old-04', 's15-04'), ('m-mix-03', 's7-04'), ('m-mix-10', 's8-03')]
SOL = [('m-mix-05', 's6-00'), ('m-mix-07', 's8-00'), ('m-mix-12', 's9-01')]


def _a(id, x, y, s=1, rot=0, front=True, flip=False): return dict(id='arm2-' + id, x=x, y=y, s=s, rot=rot, front=front, flip=flip)
STD = dict(F=_a('long-down-a', -.88, .06, 1.12, 14), B=_a('wide-down-b', .8, .07))
ARMS = {  # arm placement learned from Herman's saved fits for the same body
    's6-04': dict(F=_a('bare-fist-a', -.759, .168, 1.2), B=_a('bare-down-b', .675, .112, 1, -14, True, True)),
    's15-04': STD, 's7-04': STD,
    's8-03': dict(F=_a('long-down-a', -.897, -.095, 1.14, 14), B=_a('wide-down-b', .78, .1)),
    's1-00': dict(F=_a('wide-downopen-a', -1.156, .031), B=_a('wide-downopen-b', 1.076, .092, 1, 0, False)),
    's5-01': STD, 's1-02': STD, 's1-01': STD,
}

def fig(id, head, body, x, d=.05, sc=1., flip=False, wings=None, halo=False, alt=0, anim=None, hold=None, seed=0):
    return dict(id=id, figure=dict(head=head, body=body, wings=wings, halo=halo, seed=seed, hold=hold, arms=ARMS.get(body, STD)), x=x, depth=d, scale=sc, flip=flip, alt=alt, anim=anim or {})
def angel(id, k, x, d=.05, sc=1., alt=0, flip=False, bob=.012, seed=0):
    a = ANG[k % 4]; return fig(id, a['head'], a['body'], x, d, sc, flip, a['wings'], True, alt, {'bob': bob, 'freq': .45, 'phase': k}, None, seed + k)
def prop(id, key, x, d, sc=1., alt=0, flip=False, anim=None):
    return dict(id=id, prop=key, x=x, depth=d, scale=sc, flip=flip, alt=alt, anim=anim or {})

HOUSE = 'buildings-eras/house-simple'

# ---- shots (vertical 1080x1920), no gold-screen links: hard cuts between scenes
def S(line, **k):
    d = DUR[line]; k.update(line=line, voice=d, len=LEAD + d + TAIL); return k

from scene import auto_interior
MONKS = [('m-old-02', 's6-04'), ('m-old-04', 's15-04'), ('m-mix-03', 's7-04'), ('m-mix-10', 's8-03')]

def interior(seed, n=3, extra=()):
    kit, props = Kit(), Props()
    spec = auto_interior(seed, 'church', n, (W, H), roles=['monk'] * n, seated=[])
    spec['items'] = [it for it in spec['items'] if not it['id'].startswith('small')]
    for i, it in enumerate([x for x in spec['items'] if x['id'].startswith('fig')]):
        h, b = MONKS[i % 4]; it['figure'] = dict(head=h, body=b, wings=None, halo=False, seed=i, hold=None, arms=ARMS.get(b, STD)); it['flip'] = False
    spec['items'] += list(extra); spec['horizon'] = .72; spec['fig'] = .36
    for it in spec['items']:
        if it['id'].startswith('arch'): it['scale'] *= 1.45
        if it['id'].startswith('win'): it['scale'] *= 1.1
        if it['id'] == 'feature': it['scale'] = it.get('scale', 1) * 1.3
    return spec

def build_shots():
    sh = []
    # 0 title: bell tower, monks walking to vespers
    sh.append(S('l0', bg=('land', 'meadow', 21), cap=('O Emmanuel', '23 December'), extra=.8,
        items=[prop('hl', 'trees-plants/cypress', .07, .55, 1.1), prop('hr', 'trees-plants/cypress-slim', .93, .55, 1.1),
               prop('hill', 'mountains-rocks/hill-cypresses', .5, .85, 1.5), prop('bt', 'houses-large/church-bell-tower', .72, .5, 1.5),
               prop('c1', 'x/cloud0', .25, .8, 1.3, 1.1, anim={'drift': (.02, .01)}), prop('c2', 'x/cloud1', .8, .8, 1.2, 1.5, anim={'drift': (-.02, .01)}),
               fig('m0', *MONKS[0], .22, .03, 1.0, anim={'walk': .03, 'bob': .01, 'freq': 1.8}),
               fig('m1', *MONKS[1], .46, .06, .95, anim={'walk': .03, 'bob': .01, 'freq': 1.8, 'phase': 1})],
        cam=lambda u: dict(zoom=1.0 + .12 * u, y=-.03 * u)))
    # 1 seven evenings: monks in church
    sh.append(S('l1', interior_spec=interior(3, 3), cap=('Seven evenings', '17 to 23 December'),
        cam=lambda u: dict(zoom=1.0 + .1 * u)))
    # 2 four names
    sh.append(S('l2', interior_spec=interior(8, 2), cap=('Wisdom, Lord', 'Root of Jesse, Key of David'),
        cam=lambda u: dict(zoom=1.08 - .08 * u, x=-.03 * u)))
    # 3 dayspring, king, emmanuel (outdoor, sun, cradle)
    sh.append(S('l3', bg=('land', 'grass', 23), cap=('Dayspring, King', 'Emmanuel, God with us'),
        items=[prop('sun', 'saint-symbols/ihs-sunburst', .5, .95, 1.6, .35),
               prop('m1', 'mountains-rocks/hill-fields', .2, .9, 1.5), prop('m2', 'mountains-rocks/hill-cypresses', .85, .88, 1.5),
               prop('cr', 'architecture-furniture/cradle', .5, .05, 1.0),
               angel('a0', 0, .2, .04, .85, .02), angel('a1', 1, .8, .04, .85, .02, flip=True)],
        cam=lambda u: dict(zoom=1.0 + .1 * u, y=.06 * (1 - u))))
    # 4 the names, first letters picked out (overlay)
    sh.append(S('l4', interior_spec=interior(5, 1, [prop('lec', 'architecture-furniture/lectern', .72, .03, 1.0)]), cap=('In Latin', 'the first letter of each name'),
        ov='names', cam=lambda u: dict(zoom=1.0 + .06 * u)))
    # 5 SARCORE
    sh.append(S('l5', interior_spec=interior(11, 2), cap=('S A R C O R E', 'it means nothing, yet'), ov='sarcore',
        cam=lambda u: dict(zoom=1.04 + .04 * u)))
    # 6 ERO CRAS
    sh.append(S('l6', bg=('land', 'meadow', 25), cap=('Ero cras', 'Tomorrow, I will be there'), ov='ero',
        items=[prop('hl', 'trees-plants/cypress', .07, .55, 1.1), prop('hr', 'trees-plants/cypress-slim', .93, .55, 1.1),
               prop('hill', 'mountains-rocks/hill-cypresses', .5, .85, 1.5), prop('c1', 'x/cloud2', .25, .8, 1.3, 1.1, anim={'drift': (.02, .01)}),
               angel('a0', 0, .5, .05, 1.0, .12), fig('m0', *MONKS[0], .18, .03, .95), fig('m1', *MONKS[1], .84, .03, .95, flip=True)],
        cam=lambda u: dict(zoom=1.0 + .1 * u, y=-.02 * u)))
    # 7 eighth century
    sh.append(S('l7', bg=('land', 'earth', 27), cap=('Since the eighth century', 'sung every December'),
        items=[prop('m1', 'mountains-rocks/hill-terraced', .2, .9, 1.5), prop('bas', 'castles-churches/basilica-blue', .7, .75, 1.6),
               prop('t1', 'trees-plants/cypress', .06, .4, 1.2),
               fig('m0', *MONKS[2], .2, .03, .95, anim={'walk': .03, 'bob': .01, 'freq': 1.8}),
               fig('m1', *MONKS[3], .45, .05, .92, anim={'walk': .03, 'bob': .01, 'freq': 1.8, 'phase': 1})],
        cam=lambda u: dict(zoom=1.0 + .1 * u, x=.05 * u)))
    # 8 end
    sh.append(S('l8', interior_spec=interior(14, 3), cap=('Christmas Eve', '24 December'), extra=1.6,
        cam=lambda u: dict(zoom=1.12 - .12 * u)))
    for s in sh:
        for it in s.get('items', []):
            k = it.get('prop', '')
            if k.startswith('mountains-rocks/mountain') or k.startswith('mountains-rocks/peaks'): it['scale'] *= .55
            elif k.startswith('mountains-rocks/hill') or k.startswith('mountains-rocks/dune'): it['scale'] *= .75
    for s in sh:
        s['len'] += s.get('extra', 0); s['n'] = int(round(s['len'] * FPS))
    return sh


from PIL import Image, ImageDraw
NAMES = ['Sapientia', 'Adonai', 'Radix', 'Clavis', 'Oriens', 'Rex', 'Emmanuel']
RED = (150, 38, 30)
_ovc = {}
def _panel(h):
    if h not in _ovc:
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((110, 170, W - 110, 170 + h), 28, fill=(244, 236, 214, 235), outline=tex.INK + (255,), width=5)
        _ovc[h] = np.array(im)
    return _ovc[h]
def _blend(f, layer):
    a = layer[..., 3:4].astype(np.float32) / 255
    return (f * (1 - a) + layer[..., :3] * a).astype(np.uint8)
def _text(d, xy, s, size, col, anchor='mm', alpha=255):
    d.text(xy, s, font=tex.font('uncial', size), fill=col + (alpha,), anchor=anchor)
def overlay(f, kind, t, s):
    if not kind: return f
    D = s['voice']; tt = max(0, t - LEAD); u = np.clip(tt / D, 0, 1)
    if kind == 'names':
        h = 880; f = _blend(f, _panel(h)); im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        # names appear while they are spoken (names are spoken in the last ~60% of the line)
        for i, nm in enumerate(NAMES):
            ts = .36 + .6 * i / 7
            a = int(255 * np.clip((u - ts) / .04, 0, 1))
            if a <= 0: continue
            y = 270 + i * 112; fnt = tex.font('uncial', 92)
            w0 = d.textlength(nm, font=fnt); x0 = W / 2 - w0 / 2
            d.text((x0, y), nm[0], font=fnt, fill=RED + (a,), anchor='lm')
            d.text((x0 + d.textlength(nm[0], font=fnt), y), nm[1:], font=fnt, fill=tex.INK + (a,), anchor='lm')
        return _blend(f, np.array(im))
    if kind in ('sarcore', 'ero'):
        h = 520; f = _blend(f, _panel(h)); im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        L = 'SARCORE'; xs = [W / 2 + (i - 3) * 112 for i in range(7)]
        if kind == 'sarcore':
            for i, c in enumerate(L):
                a = int(255 * np.clip((u - .05 - i * .06) / .05, 0, 1)); _text(d, (xs[i], 430), c, 84, RED, alpha=a)
            sw = np.clip((u - .62) / .3, 0, 1)
            if sw > 0:
                d.text((W / 2, 580), 'read backwards', font=tex.font('fell', 56), fill=tex.INK + (int(255 * sw),), anchor='mm')
        else:
            # letters slide from the S-A-R-C-O-R-E order to E-R-O-C-R-A-S
            sw = np.clip((u - .08) / .3, 0, 1); sw = sw * sw * (3 - 2 * sw)
            for i, c in enumerate(L):
                j = 6 - i; x = xs[i] + (xs[j] - xs[i]) * sw + 26 * sw * (1 if i < 3 else -1 if i > 3 else 0) * -1 * -1
                _text(d, (x, 430 - 40 * math.sin(sw * math.pi)), c, 84, RED)
            a = int(255 * np.clip((u - .55) / .2, 0, 1))
            d.text((W / 2, 580), 'ERO CRAS', font=tex.font('uncial', 70), fill=tex.INK + (a,), anchor='mm')
        return _blend(f, np.array(im))
    return f
# ---- render one shot -----------------------------------------------------------------------------
def make_bg(s):
    hz = int(HORIZON * H)
    if s['bg'][0] == 'land': return tex.land(W, H, hz, s['bg'][1], s['bg'][2] * 7)
    return tex.sea(W, H, hz, s['bg'][1] * 7)

def add_clouds(props):
    for i in range(3):
        sp = tex.cloud_sprite(600, 250, 40 + i)
        from PIL import Image
        props._im[f'x/cloud{i}'] = Image.fromarray(sp, 'RGBA')
        props.meta[f'x/cloud{i}'] = dict(group='env', role='far', fh=.55, tags=[])

GLM = None
def glint(f, t):
    """light only on gold: sweeping band, per-leaf-square tilt, capped toward a warm gold"""
    global GLM
    r, g, b = f[..., 0].astype(np.int16), f[..., 1].astype(np.int16), f[..., 2].astype(np.int16)
    gold = ((r > 150) & (g > 100) & (b < 120) & (r - b > 70) & (g - b > 30)).astype(np.float32)
    if GLM is None:
        rng = np.random.default_rng(5); cell = 26
        tl = rng.uniform(.3, 1, (H // cell + 2, W // cell + 2)).astype(np.float32)
        GLM = cv2.resize(tl, ((W // cell + 2) * cell, (H // cell + 2) * cell), interpolation=cv2.INTER_NEAREST)[:H, :W]
    period = 6.0; ph = (t % period) / period
    xc = -.3 * W + ph * 1.6 * W; xs = np.arange(W, dtype=np.float32)
    band = np.exp(-((xs - xc) / 160.) ** 2)[None, :] * (np.arange(H, dtype=np.float32)[:, None] * .0006 + .5)
    k = (gold * band * GLM)[..., None]
    tgt = np.array([255, 226, 140], np.float32)
    out = f.astype(np.float32) * (1 - .55 * k) + tgt * .55 * k
    return np.clip(out, 0, 255).astype(np.uint8)

def iris(f, bgold, r, cx=W // 2, cy=H // 2):
    """picture visible inside circle radius r, gold leaf outside, pearl ring on the edge"""
    m = np.zeros((H, W), np.uint8); cv2.circle(m, (cx, cy), int(max(0, r)), 255, -1, cv2.LINE_AA)
    a = (m.astype(np.float32) / 255)[..., None]
    out = (f.astype(np.float32) * a + bgold.astype(np.float32) * (1 - a)).astype(np.uint8)
    if 4 < r < 1500:
        cv2.circle(out, (cx, cy), int(r), tex.INK, 5, cv2.LINE_AA)
        n = int(2 * math.pi * r / 26)
        for i in range(n):
            ang = 2 * math.pi * i / n; cv2.circle(out, (int(cx + (r + 14) * math.cos(ang)), int(cy + (r + 14) * math.sin(ang))), 4, (246, 240, 226), -1, cv2.LINE_AA)
        cv2.circle(out, (cx, cy), int(r + 24), tex.INK, 3, cv2.LINE_AA)
    return out

def render_shot(args):
    idx, outdir = args[0], args[-1]
    s = args[1] if isinstance(args[1], dict) else build_shots()[idx]
    kit, props = Kit(), Props(); add_clouds(props)
    if 'interior_spec' in s:
        spec = s['interior_spec']; spec.setdefault('decor', .72); spec['zoom_max'] = 1.3; sc = Scene(spec, kit, props)
    else:
        spec = dict(size=[W, H], kind='outdoor', ground=GROUND, horizon=HORIZON, fig=.34, items=s['items'], decor=.72, zoom_max=1.3)
        sc = Scene(spec, kit, props); sc.bg = make_bg(s)
    bd = tex.border(W, H); pl, shd, box = tex.plate(W, H, 940, 200, 1520); cap = tex.caption_layer(W, H, box, *s['cap'])
    gl = tex.gold_leaf(W, H, 11); grain = (.96 + .08 * tex.noise(H, W, 2, 77))[..., None].astype(np.float32)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', f'{outdir}/s{idx:02d}.mp4'], stdin=subprocess.PIPE)
    n = s['n']; anim = s.get('anim'); camf = s['cam']; extra = s.get('extra', 0)
    for i in s.get('frames', range(n)):
        t = i / FPS; u = t / s['len']
        if anim: anim(sc, t, u)
        f = sc.frame(t, camf(u))
        f = np.clip(f.astype(np.float32) * grain, 0, 255).astype(np.uint8)
        f = glint(f, t + idx * 1.7)
        # plate: unrolls from the centre, text is pen-wiped on
        pu = np.clip((t - .12) / .3, 0, 1); pu = 1 - (1 - pu) ** 2
        if pu > 0:
            x0, y0, x1, y1 = box; ymid = (y0 + y1) // 2 + 11; hh = int((y1 - y0 + 24) / 2 * pu) + 1
            ya, yb = max(0, ymid - hh), min(H, ymid + hh)
            ff = f[ya:yb].astype(np.float32)
            ff *= (1 - shd[ya:yb, :, None])
            a = pl[ya:yb, :, 3:4].astype(np.float32) / 255; ff = ff * (1 - a) + pl[ya:yb, :, :3] * a
            wu = np.clip((t - .3) / .9, 0, 1)
            if pu > .98 and wu > 0:
                xe = int(x0 + (x1 - x0 + 40) * wu); c = cap[ya:yb].copy(); c[:, xe:, 3] = 0
                soft = np.clip((xe - np.arange(W)) / 40., 0, 1); c[..., 3] = (c[..., 3] * soft[None, :]).astype(np.uint8)
                a = c[..., 3:4].astype(np.float32) / 255; ff = ff * (1 - a) + c[..., :3] * a
            f[ya:yb] = np.clip(ff, 0, 255).astype(np.uint8)
        a = bd[..., 3:4].astype(np.float32) / 255; f = (f * (1 - a) + bd[..., :3] * a).astype(np.uint8)
        # iris: open at the start, close at the end
        tl = s['len'] - t
        f = overlay(f, s.get('ov'), t, s)
        if idx == 8 and tl < 1.6:
            k = np.clip(1 - tl / 1.6, 0, 1); f = (f.astype(np.float32) * (1 - k) + np.array([22, 34, 104], np.float32) * k).astype(np.uint8)
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close(); p.wait()
    return idx

if __name__ == '__main__':
    shots = build_shots(); out = os.path.join(PROJ, 'seg'); os.makedirs(out, exist_ok=True)
    only = [int(a) for a in sys.argv[2:]] if len(sys.argv) > 2 and sys.argv[1] != "still" else None
    if sys.argv[1] == 'still':   # quick check: stills at given fractions
        from PIL import Image
        i = int(sys.argv[2]); s = shots[i]; fr = [int(float(x) * FPS) for x in sys.argv[3:]]
        s['frames'] = fr; os.makedirs(os.path.join(PROJ, 'still'), exist_ok=True)
        render_shot((i, s, os.path.join(PROJ, 'still'))); sys.exit()
    tl = [s['len'] for s in shots]; json.dump(dict(len=tl, voice=[s['voice'] for s in shots], lead=LEAD), open(os.path.join(PROJ, 'timeline.json'), 'w'))
    with Pool(2) as pool:
        for r in pool.imap_unordered(render_shot, [(i, None, out) for i, s in enumerate(shots) if only is None or i in only]): print('done', r, flush=True)
