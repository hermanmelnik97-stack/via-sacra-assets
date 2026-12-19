"""Shared shot toolkit for the angelic-choir series (010 onward).
An episode's film.py sets TITLES and SCENES and calls run(); everything else is here:
grounds, sprites, kit figures from cast/, creatures with flicker, folio pages, the lower
parchment band, borders, stills and rendering. Layout rows come from layouts.json."""
from design import *
from presentation import finish
import bestiary as B
import info as I

TITLES = []
SCENES = {}
PAGES = {}

@cache(8)
def ground(kind):
    if kind == 'sky': return tex.sky(W, H, 3, 2140, stars=117, clouds=0)
    if kind == 'dusk': return tex.sky(W, H, 21, 2140, stars=40, clouds=0)
    if kind == 'gold': return tex.gold_leaf(W, H, 39, 57)
    if kind == 'land': return tex.land(W, H, 1180, 'grass', 5)
    if kind == 'meadow': return tex.land(W, H, 1260, 'meadow', 131)
    if kind == 'wine': return np.uint8(tex.pigment(np.full((H, W, 3), (88, 29, 39), np.float32), 31, .3))
    if kind == 'vellum': return np.array(Image.open('art/vellum.png').convert('RGB').resize((W, H)))
    raise ValueError(kind)

@cache(64)
def asset(n):
    if n.startswith('@'): im = Image.open('cast/' + n[1:] + '.png')
    elif os.path.isfile('art/' + n + '.png'): im = Image.open('art/' + n + '.png')
    else:
        im = prop(n)
        if im.height < 420:
            from PIL import ImageFilter
            im = im.resize((im.width * 3, im.height * 3), Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(radius=3, percent=135, threshold=5))
    return np.array(im.convert('RGBA'))

@cache(64)
def meta(n): return json.load(open('cast/' + n + '.json'))

def stampimg(f, img, x, y, height, ax=.5, ay=.5, angle=0, a=1, flip=False):
    if height < 2 or a <= 0: return
    h, w = img.shape[:2]; s = height / h
    m = cv2.getRotationMatrix2D((0., 0.), angle, s)
    if flip: m[:, 0] *= -1
    c, d = m[0, 0], m[0, 1]; e, g = m[1, 0], m[1, 1]
    x -= w * ax * c + h * ay * d; y -= w * ax * e + h * ay * g
    x1 = max(0, math.floor(x + min(0, w * c) + min(0, h * d))); x2 = min(1080, math.ceil(x + max(0, w * c) + max(0, h * d)))
    y1 = max(0, math.floor(y + min(0, w * e) + min(0, h * g))); y2 = min(1920, math.ceil(y + max(0, w * e) + max(0, h * g)))
    if x1 >= x2 or y1 >= y2: return
    m[0, 2] = x - x1; m[1, 2] = y - y1
    p = cv2.warpAffine(img, m, (x2 - x1, y2 - y1), flags=cv2.INTER_LINEAR)
    mix(f, p, x1, y1, a)

class Shot:
    """drawing context for one frame: z is the slow camera push, coordinates are 1080x1370 scene space"""
    def __init__(self, f, i, t, z=1):
        self.f, self.i, self.t, self.z = f, i, t, z
        self.clock = float(t + starts[i])
    def at(self, x, y): return 540 + (x - 540) * self.z, 800 + (y - 800) * self.z
    def p(self, n, x, y, h, rot=0, a=1, flip=False, anchor=.5):
        X, Y = self.at(x, y); stampimg(self.f, asset(n), X, Y, h * self.z, .5, anchor, rot, a, flip)
    def creature(self, n, x, y, h, a=1, bob=13, phase=0, flicker=True):
        y += bob * math.sin(1.7 * self.clock + phase)
        im = B.creature_layer(n if '/' in n else 'angels/' + n, self.clock, h / 1920, phase, flicker)
        X, Y = self.at(x, y); stampimg(self.f, im, X, Y, h * self.z, a=a)
    def fig(self, n, x, feet, h, flip=False, a=1, shadow=True):
        image = asset('@' + n); info = meta(n); fx, fy = info['feet']; sh, sw = image.shape[:2]; s = h / fy
        X, Y = self.at(x, feet)
        if shadow and Y < 1380 and a > .02:
            cv2.ellipse(self.f, (int(X), int(Y)), (int(h * self.z * .178), int(h * .016)), 0, 0, 360, (68, 46, 38), -1, cv2.LINE_AA)
        stampimg(self.f, image, X, Y, sh * s * self.z, fx / sw, fy / sh, 0, a, flip)
    def sparkle(self, x, y, r, delay=0):
        q = .5 + .5 * math.sin(self.t * 4 + delay)
        if q < .1: return
        X, Y = self.at(x, y); x, y, r = int(X), int(Y), int(r * q)
        pts = np.array([(x - r, y), (x - 3, y - 3), (x, y - r), (x + 3, y - 3), (x + r, y), (x + 3, y + 3), (x, y + r), (x - 3, y + 3)], np.int32)
        cv2.fillPoly(self.f, [pts], (255, 244, 190), cv2.LINE_AA)
    def clouds(self, y, a=.94):
        for j in range(3): self.p('cloud', 87 + 436 * j + 29 * math.sin(self.clock * .53 + j), y + 105 * (j % 2), 185, a=a)
    def rays(self, x, y, r, a=.5):
        """soft gold radiance behind a figure; blurred at quarter size and cached"""
        X, Y = self.at(x, y)
        glow = _glow(int(X) // 4, int(Y) // 4, max(2, int(r * self.z) // 4))
        self.f[:] = cv2.addWeighted(self.f, 1, glow, a, 0)

@cache(32)
def _glow(x, y, r):
    g = np.zeros((H // 4, W // 4, 3), np.uint8)
    cv2.circle(g, (x, y), r, (255, 214, 120), -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(g, (0, 0), r / 3)
    return cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)

CH = "seraph cherub throne dominion virtue power principality archangel angel".split()

def full(kind, i, t, u, push=.04):
    return Shot(ground(kind).copy(), i, t, 1 + push * smooth(u))

def host(S, t, lit=None):
    """the nine choirs as three triads, top to bottom, appearing in rank order"""
    for j, n in enumerate(CH):
        r, c = divmod(j, 3)
        x, y = 230 + 310 * c, 330 + 400 * r
        a = smooth((t - .14 * j) / .4 + .6)
        if lit is not None and r != lit: a *= .35
        S.creature(n, x, y, 300, a=a, bob=6, phase=j, flicker=False)

# ---------------------------------------------------------------- folio pages: framed miniature + rubricated gloss
def folio(k, kicker, title, lines, letter, red=(), box=(122, 468, 958, 1266), ground='gold', cues=None):
    """register a bestiary page for shot k; the creature or figure is painted over it by the scene"""
    PAGES[k] = (kicker, title, lines, letter, red, box, ground, cues)

@cache(4)
def page(k):
    kicker, title, lines, letter, red, box, gr, cues = PAGES[k]
    I.R = np.random.default_rng(42 + k)
    p = B.Page(21 + k); P = p.P
    I.title_block(P, kicker, title, -1)
    B.miniature(P, *box, gr, -1.5)
    B.body(P, lines, 185, box[3] + 104, -.4, letter=letter, size=56 if max(map(len, lines)) < 30 else 50, lead=92, red=red)
    if cues:
        for layer, t0 in zip(P.layers[-len(lines):], cues): layer.update(t0=t0, dur=.55)
    return p

def paint(i, t):
    from illuminations import compose
    scene = compose(i, t, stampimg)
    if scene is not None: return scene
    now = t; u = t / (nf[i] / 24)
    is_page = sequence_row(i)[0] != 'full'
    if is_page: f = np.clip(page(i).frame(t), 0, 255).astype('uint8')
    else: f = None
    S = SCENES[i]
    f = S(f, i, t, u)
    j = max(k for k, (ss, _) in enumerate(pieces[i]) if ss == 0 or now >= ss + .04)
    finish(f, i, t, TITLES[i], pieces[i][j][1])
    if i == len(nf) - 1: f = cv2.convertScaleAbs(f, alpha=1 - .96 * smooth((now - nf[i] / 24 + .58) / .55))
    return f
def still(i):
    for j, t in enumerate([.76, nf[i] / 24 * .58, nf[i] / 24 - .87]):
        f = paint(i, t); cv2.imwrite('still/%02d-%d.jpg' % (i, j), cv2.resize(f, (324, 576), interpolation=cv2.INTER_AREA)[:, :, ::-1])
def bigstill(i):
    for j, t in enumerate([.76, nf[i] / 24 * .58, nf[i] / 24 - .87]):
        cv2.imwrite('still/%02d-%d.jpg' % (i, j), paint(i, t)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
def render(i):
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-s', '1080x1920', '-pix_fmt', 'rgb24', '-r', '24', '-i', '-', '-filter_threads', '1', '-c:v', 'libx264', '-threads', '2', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', 'seg/s%02d.mp4' % i], stdin=subprocess.PIPE)
    for j in range(nf[i]): proc.stdin.write(paint(i, j / 24))
    proc.stdin.close(); status = proc.wait()
    if status: raise RuntimeError(f'ffmpeg failed on shot {i}: {status}')
    print('Rendered', i, flush=True)
def run():
    from multiprocessing import Pool
    mode = sys.argv[1]
    fn = {'still': still, 'full': bigstill, 'all': render}[mode]
    ids = list(map(int, sys.argv[2:])) or range(len(nf))
    with Pool(int(os.environ.get('WORKERS', 2))) as pool: pool.map(fn, ids, chunksize=1)
    
    
@cache(1)
def _rows(): return json.load(open('layouts.json'))
def sequence_row(i): return _rows()[i]
