"""Bestiary / angel-choir episodes: whole-figure creatures (kit/creatures) on illuminated grounds, cut with info pages.
PROJ=<folder with vo/> python3 bestiary.py thrones [still i t | all]"""
import sys, os, json, math, subprocess, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from PIL import Image, ImageDraw
import tex
import info as I
from paper import vellum, pen_line, pen_path, pen_circle
from scene import Scene, Props, Kit

W, H, FPS = 1080, 1920, 24
PROJ = os.environ.get('PROJ', '.')
LEAD, TAIL = .35, .35
CR = os.path.join(ROOT, 'kit', 'creatures')
_spr = {}
def sprite(name):
    if name not in _spr: _spr[name] = np.array(Image.open(os.path.join(CR, name + '.png')).convert('RGBA'))
    return _spr[name]

# ---------------------------------------------------------------- creature motion: float, breathe, flames flicker
def creature_layer(name, t, hfrac, seed=0, flicker=True):
    im = sprite(name); h0 = int(H * hfrac); w0 = int(im.shape[1] * h0 / im.shape[0])
    s = 1 + .012 * math.sin(t * 1.3 + seed)
    a = cv2.resize(im, (int(w0 * s), int(h0 * s)), interpolation=cv2.INTER_AREA)
    if flicker:
        r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
        fire = ((r > 170) & (g < 150) & (b < 90) & (r - g > 60)).astype(np.float32)
        fire = cv2.GaussianBlur(fire, (0, 0), 6)
        hh, ww = fire.shape; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
        dx = 3.5 * np.sin(yy * .045 + t * 7 + seed) * fire; dy = 4.5 * np.sin(xx * .05 + t * 9) * fire
        a = cv2.remap(a, (xx + dx).astype(np.float32), (yy + dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return a

def paste(f, a, cx, cy, alpha=1.0):
    h, w = a.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya: return f
    s = a[ya - y0:yb - y0, xa - x0:xb - x0]; al = s[..., 3:4].astype(np.float32) / 255 * alpha
    f[ya:yb, xa:xb] = f[ya:yb, xa:xb] * (1 - al) + s[..., :3] * al
    return f

def ground_shadow(f, cx, cy, w):
    m = np.zeros((H, W), np.float32); cv2.ellipse(m, (int(cx), int(cy)), (int(w / 2), int(w / 10)), 0, 0, 360, 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), 18)[..., None]; return f * (1 - .25 * m)

_ICON = {}
def icon_panel(f, cx, cy, w, h):
    """painted panel on the church wall: gold-leaf frame, lapis field with grain"""
    k = (w, h)
    if k not in _ICON:
        rng = np.random.default_rng(4); gold = tex.gold_leaf(w, h, 3).astype(np.float32)
        lap = np.zeros((h, w, 3), np.float32) + np.array([38, 58, 132], np.float32)
        g = .5 * cv2.resize(rng.random((h // 3, w // 3)).astype(np.float32), (w, h)) + .5 * cv2.resize(rng.random((h // 12, w // 12)).astype(np.float32), (w, h))
        lap *= (.8 + .4 * g)[..., None]; m = 34; img = gold.copy(); img[m:h - m, m:w - m] = lap[m:h - m, m:w - m]
        cv2.rectangle(img, (2, 2), (w - 3, h - 3), (58, 38, 26), 5); cv2.rectangle(img, (m, m), (w - m, h - m), (58, 38, 26), 4)
        _ICON[k] = img
    x0, y0 = int(cx - w / 2), int(cy - h / 2); f[y0:y0 + h, x0:x0 + w] = _ICON[k]; return f

# ---------------------------------------------------------------- info page as a shot (one vellum sheet, pen-written layers)
class Page:
    def __init__(self, seed):
        self.bg = vellum(W, H, seed).astype(np.float32); self.P = I.Panel(0); self.over = I.Panel(0)
    def frame(self, t, f=None, layers=None):
        f = self.bg.copy() if f is None else f
        for L in (self.P.layers if layers is None else layers):
            r = I.reveal(L, t)
            if r <= 0: continue
            img = L['img']; h, w = img.shape[:2]; a = img[..., 3].astype(np.float32) / 255; x, y = L['x'], L['y']
            if L['mode'] in ('wipe', 'down'):
                e = np.clip((r * (w + 60) - np.arange(w)) / 60, 0, 1)[None, :] if L['mode'] == 'wipe' else np.clip((r * (h + 60) - np.arange(h)) / 60, 0, 1)[:, None]
                a = a * e
            else: a = a * I.ease(r)
            ya, yb = max(0, y), min(H, y + h); sl = slice(ya - y, yb - y); aa = a[sl, :, None]; bgp = f[ya:yb, x:x + w]
            f[ya:yb, x:x + w] = bgp * (1 - aa) + img[sl, :, :3] * (bgp / 228.) * aa
        return f


# ---------------------------------------------------------------- bestiary folio parts: framed miniature, initial with pen flourishing, body text
SS = I.SS
BLUE, GREEN, PINK, GOLDC, WHITE = (44, 66, 146), (52, 120, 92), (214, 160, 140), (204, 158, 66), (240, 232, 214)
def miniature(P, x0, y0, x1, y1, ground='gold', t0=.3, parts='both', over=None):
    """bestiary frame: blue top/bottom and green sides with white-dot roundels, red quatrefoil corners, gold fillet, patterned ground"""
    def gnd(d, im):
        X0, Y0, X1, Y1 = [v * SS for v in (x0 + 46, y0 + 46, x1 - 46, y1 - 46)]
        if ground == 'gold': d.rectangle((X0, Y0, X1, Y1), fill=GOLDC + (255,))
        else:
            d.rectangle((X0, Y0, X1, Y1), fill=PINK + (255,)); rng = np.random.default_rng(7)
            for gy in range(int(Y0 + 40 * SS), int(Y1), 110 * SS):
                for gx in range(int(X0 + 40 * SS) + (gy // (110 * SS)) % 2 * 55 * SS, int(X1), 110 * SS):     # gold trefoils and white sprigs
                    for a in (0, 2.1, 4.2):
                        d.ellipse((gx + 16 * SS * math.cos(a) - 12 * SS, gy + 16 * SS * math.sin(a) - 12 * SS, gx + 16 * SS * math.cos(a) + 12 * SS, gy + 16 * SS * math.sin(a) + 12 * SS), fill=GOLDC + (255,))
                    pen_path(d, [(gx + 30 * SS, gy + 34 * SS), (gx + 44 * SS, gy + 60 * SS), (gx + 40 * SS, gy + 82 * SS)], 3 * SS, WHITE + (255,), I.R)
    def frame(d, im):
        X0, Y0, X1, Y1 = [v * SS for v in (x0, y0, x1, y1)]; b = 46 * SS
        d.rectangle((X0, Y0, X1, Y0 + b), fill=BLUE + (255,)); d.rectangle((X0, Y1 - b, X1, Y1), fill=BLUE + (255,))
        d.rectangle((X0, Y0 + b, X0 + b, Y1 - b), fill=GREEN + (255,)); d.rectangle((X1 - b, Y0 + b, X1, Y1 - b), fill=GREEN + (255,))
        r = 13 * SS
        for x in range(int(X0 + b * 1.5), int(X1 - b), int(b)):
            for y in (Y0 + b / 2, Y1 - b / 2): d.ellipse((x - r, y - r, x + r, y + r), outline=WHITE + (255,), width=4 * SS); d.ellipse((x - 4 * SS, y - 4 * SS, x + 4 * SS, y + 4 * SS), fill=WHITE + (255,))
        for y in range(int(Y0 + b * 1.5), int(Y1 - b), int(b)):
            for x in (X0 + b / 2, X1 - b / 2): d.ellipse((x - r, y - r, x + r, y + r), outline=WHITE + (255,), width=4 * SS); d.ellipse((x - 4 * SS, y - 4 * SS, x + 4 * SS, y + 4 * SS), fill=WHITE + (255,))
        for cx, cy in ((X0 + b / 2, Y0 + b / 2), (X1 - b / 2, Y0 + b / 2), (X0 + b / 2, Y1 - b / 2), (X1 - b / 2, Y1 - b / 2)):
            d.rectangle((cx - b / 2, cy - b / 2, cx + b / 2, cy + b / 2), fill=WHITE + (255,))
            for a in range(4):
                q = a * math.pi / 2; d.ellipse((cx + 11 * SS * math.cos(q) - 10 * SS, cy + 11 * SS * math.sin(q) - 10 * SS, cx + 11 * SS * math.cos(q) + 10 * SS, cy + 11 * SS * math.sin(q) + 10 * SS), fill=(190, 52, 34, 255))
        g = 8 * SS
        d.rectangle((X0 + b, Y0 + b, X1 - b, Y0 + b + g), fill=GOLDC + (255,)); d.rectangle((X0 + b, Y1 - b - g, X1 - b, Y1 - b), fill=GOLDC + (255,))
        d.rectangle((X0 + b, Y0 + b, X0 + b + g, Y1 - b), fill=GOLDC + (255,)); d.rectangle((X1 - b - g, Y0 + b, X1 - b, Y1 - b), fill=GOLDC + (255,))
        for (a, c) in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0)),
                       ((X0 + b, Y0 + b), (X1 - b, Y0 + b)), ((X1 - b, Y0 + b), (X1 - b, Y1 - b)), ((X1 - b, Y1 - b), (X0 + b, Y1 - b)), ((X0 + b, Y1 - b), (X0 + b, Y0 + b))):
            pen_line(d, a, c, 4 * SS, I.INK + (255,), I.R, taper=.05)
    if parts in ('both', 'ground'): P.layer(gnd, t0, .6, 'fade')
    if parts in ('both', 'frame'): (over or P).layer(frame, t0 + .2, 1.0, 'down')

def flourish(P, x, y0, y1, t0):
    """pen flourishing down the margin from the initial: a stem with alternating red and blue curls"""
    def f(d, im):
        pen_line(d, (x * SS, y0 * SS), (x * SS + 2, y1 * SS), 3 * SS, I.RED + (255,), I.R, taper=.05)
        for k, y in enumerate(range(int(y0) + 30, int(y1) - 10, 46)):
            col = (I.RED if k % 2 else BLUE) + (255,); sgn = -1 if k % 2 else 1
            pts = [(x + sgn * (8 + 22 * math.sin(a)) , y + 18 * (1 - math.cos(a)) - 8) for a in np.linspace(0, 3.6, 14)]
            pen_path(d, [(px * SS, py * SS) for px, py in pts], 3 * SS, col, I.R, taper=.3)
            d.ellipse(((pts[-1][0] - 4) * SS, (pts[-1][1] - 4) * SS, (pts[-1][0] + 4) * SS, (pts[-1][1] + 4) * SS), fill=col)
        pen_path(d, [((x + 50 * math.sin(a)) * SS, (y1 + 28 * (1 - math.cos(a))) * SS) for a in np.linspace(0, 4, 18)], 3 * SS, BLUE + (255,), I.R, taper=.2)
    P.layer(f, t0, 1.2, 'down')

def body(P, lines, x, y, t0, letter=None, size=46, lead=70, red=()):
    """rubricated text block: a two-line initial in red with blue pen filigree, flourishing down the margin"""
    if letter:
        def ini(d, im):
            d.text(((x - 6) * SS, (y + 52) * SS), letter, font=I.F('uncial', 150), fill=I.RED + (255,), anchor='lm')
            for k in range(5): pen_path(d, [((x - 20 + 8 * k) * SS, (y - 30 + 34 * k) * SS), ((x - 34 + 8 * k) * SS, (y - 14 + 34 * k) * SS)], 2.6 * SS, BLUE + (255,), I.R)
        P.layer(ini, t0, .5, 'fade'); flourish(P, x - 44, y + 120, y + lead * max(3, len(lines)) + 40, t0 + .3)
    for k, s in enumerate(lines):
        xx = x + (120 if letter and k < 2 else 0)
        P.layer(I.text(s, (xx, y + k * lead), I.F('fell', size), I.RED if k in red else I.INK, 'lm'), t0 + .4 + k * .45, .6)

_FIG = {}
def kitfig(head, bodyn, hold, hfrac):
    k = (head, bodyn, tuple(sorted(hold.items())), hfrac)
    if k not in _FIG:
        im = np.array(Kit().render(head, bodyn, hold=hold, seed=3, scale=2, allow_invalid=True)); fh = int(H * hfrac)
        _FIG[k] = cv2.resize(im, (int(im.shape[1] * fh / im.shape[0]), fh), interpolation=cv2.INTER_AREA)
    return _FIG[k]


# ---------------------------------------------------------------- reel of the nine choirs: known ones in colour, the rest silhouettes with "?"
NAMES9 = ['seraph', 'cherub', 'throne', 'dominion', 'virtue', 'power', 'principality', 'archangel', 'angel']
CW, CH = 800, 340
_CARDS = {}
def card(k, known):
    key = (k, known)
    if key in _CARDS: return _CARDS[key]
    from paper import treat
    S2 = 2; im = Image.new('RGBA', (CW * S2, CH * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    X0, Y0, X1, Y1 = 0, 0, CW * S2 - 1, CH * S2 - 1; b = 30 * S2
    d.rectangle((X0, Y0, X1, Y1), fill=BLUE + (255,)); d.rectangle((X0 + b, Y0 + b, X1 - b, Y1 - b), fill=(GOLDC if known else (92, 78, 66)) + (255,))
    r = 9 * S2
    for x in range(int(b * 1.5), int(X1 - b), int(b)):
        for y in (b / 2, Y1 - b / 2): d.ellipse((x - r, y - r, x + r, y + r), outline=WHITE + (255,), width=3 * S2)
    for y in range(int(b * 1.5), int(Y1 - b), int(b)):
        for x in (b / 2, X1 - b / 2): d.ellipse((x - r, y - r, x + r, y + r), outline=WHITE + (255,), width=3 * S2)
    for cx, cy in ((b / 2, b / 2), (X1 - b / 2, b / 2), (b / 2, Y1 - b / 2), (X1 - b / 2, Y1 - b / 2)): d.ellipse((cx - 12 * S2, cy - 12 * S2, cx + 12 * S2, cy + 12 * S2), fill=(190, 52, 34, 255))
    for (a, c) in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0)), ((b, b), (X1 - b, b)), ((X1 - b, b), (X1 - b, Y1 - b)), ((X1 - b, Y1 - b), (b, Y1 - b)), ((b, Y1 - b), (b, b))):
        pen_line(d, a, c, 4 * S2, I.INK + (255,), I.R, taper=.04)
    num = f'{k + 1}.'
    if known:
        d.text((330 * S2, 120 * S2), num, font=I.F('uncial', 52), fill=I.RED + (255,), anchor='lm')
        d.text((330 * S2, 200 * S2), CHOIRS[k], font=I.F('uncial', 70 if len(CHOIRS[k]) < 11 else 54), fill=I.INK + (255,), anchor='lm')
    else:
        d.text((330 * S2, 120 * S2), num, font=I.F('uncial', 52), fill=(214, 196, 160, 255), anchor='lm')
        d.text((330 * S2, 200 * S2), '? ? ?', font=I.F('uncial', 70), fill=(214, 196, 160, 255), anchor='lm')
    a = treat(np.array(im), 300 + k + 50 * known); a = cv2.resize(a, (CW, CH), interpolation=cv2.INTER_AREA).astype(np.float32)
    # the figure: colour when known, an ink silhouette with a red question mark when not
    sp = sprite('angels/' + NAMES9[k]); hh = CH - 90; ww = int(sp.shape[1] * hh / sp.shape[0])
    if ww > 270: ww = 270; hh = int(sp.shape[0] * ww / sp.shape[1])
    sp = cv2.resize(sp, (ww, hh), interpolation=cv2.INTER_AREA).astype(np.float32)
    if not known:
        al = sp[..., 3:4] / 255; sp = np.dstack([np.zeros_like(sp[..., :3]) + np.array([40, 30, 26], np.float32), sp[..., 3]])
    x0, y0 = 45 + (270 - ww) // 2, (CH - hh) // 2; al = sp[..., 3:4] / 255
    a[y0:y0 + hh, x0:x0 + ww, :3] = a[y0:y0 + hh, x0:x0 + ww, :3] * (1 - al) + sp[..., :3] * al
    if not known:
        q = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); ImageDraw.Draw(q).text((45 + 135, CH // 2 + 8), '?', font=tex.font('uncial', 150), fill=(196, 52, 36, 255), anchor='mm', stroke_width=4, stroke_fill=(240, 232, 214, 255))
        q = np.array(q).astype(np.float32); qa = q[..., 3:4] / 255; a[..., :3] = a[..., :3] * (1 - qa) + q[..., :3] * qa
    _CARDS[key] = a; return a

def reel_frame(f, t, s):
    """the drum: cards on a cylinder seen from the front; spins one turn and stops on today's choir, which then turns from silhouette to colour"""
    today = s['today']; t0, t1 = .8, 4.2
    u = np.clip((t - t0) / (t1 - t0), 0, 1); e = 1 - (1 - u) ** 3
    pos = today - 9 + 9 * e                       # one full turn, ending on today
    rev = np.clip((t - t1 - .2) / .9, 0, 1)
    cx, cy, R, step = W / 2, 1140, 560, math.radians(30)
    X0, Y0, X1, Y1 = 162, 672, 918, 1608          # inside of the window frame: cards are cut by it, as by a drum's casing
    cw = 720; draw = []
    for n in range(-5, 6):
        k = int(round(pos)) + n; th = (k - pos) * step
        if abs(th) > math.radians(85): continue
        draw.append((math.cos(th), k, th))
    for c, k, th in sorted(draw):
        kk = k % 9; known = kk < today
        img = card(kk, known)
        if kk == today:
            img = card(kk, False) * (1 - rev) + card(kk, True) * rev if rev > 0 else card(kk, False)
        h = max(2, int(CH * cw / CW * c)); im = cv2.resize(img, (cw, h), interpolation=cv2.INTER_AREA)
        yc = cy + R * math.sin(th); x0, y0 = int(cx - cw / 2), int(yc - h / 2)
        ya, yb = max(Y0, y0), min(Y1, y0 + h)
        if yb <= ya: continue
        al = im[ya - y0:yb - y0, :, 3:4] / 255
        f[ya:yb, x0:x0 + cw] = f[ya:yb, x0:x0 + cw] * (1 - al) + im[ya - y0:yb - y0, :, :3] * al
    for sx in (-1, 1):   # red pointers at today's place, outside the frame
        x = cx + sx * 458; pts = np.array([[x + sx * 18, cy - 18], [x + sx * 18, cy + 18], [x - sx * 2, cy]], np.int32)
        cv2.fillPoly(f, [pts], (158, 40, 30), cv2.LINE_AA); cv2.polylines(f, [pts], True, (58, 38, 26), 2, cv2.LINE_AA)
    return f

# ---------------------------------------------------------------- episode: Thrones (third choir)
DUR = None
def L(i): return LEAD + DUR[f'l{i}'] + TAIL

CHOIRS = ['Seraphim', 'Cherubim', 'Thrones', 'Dominions', 'Virtues', 'Powers', 'Principalities', 'Archangels', 'Angels']

def shots():
    global DUR
    with open(os.path.join(PROJ, 'vo', 'dur.json')) as handle:
        DUR = json.load(handle)
    S = []
    # 0 hook: the wheels of eyes, alone in a starry lapis sky
    S.append(dict(kind='sky', len=L(0) + .4, cap=('Thrones', 'the third choir of angels'), seed=3,
                  cr=[('angels/throne', .5, .40, .40, 0)], cam=lambda u: 1 + .10 * u))
    # 1 the nine choirs on a drum: spins, stops on today's choir, which turns from silhouette to colour
    def p1(P, d, over):
        I.title_block(P, 'the nine choirs', 'Episode three', t0=.1)
        miniature(P, 110, 620, 970, 1660, 'pink', .2, 'ground'); miniature(P, 110, 620, 970, 1660, 'pink', .2, 'frame', over)
        P.layer(I.text('today', (W / 2, 1750), I.F('fell-i', 50), I.RED), 4.6, .5)
    S.append(dict(kind='page', len=L(1), build=p1, seed=21, reel=True, today=2))
    # 2 Ezekiel sees the wheels by the river
    S.append(dict(kind='scene', len=L(2), cap=('Ezekiel', 'wheels full of eyes, a throne above'), seed=5,
                  fig=('m-old-01', 's8-01', .26), cr=[('angels/throne', .64, .30, .30, 1)], cam=lambda u: 1 + .08 * u))
    # 3 later Christian art: a calm folio, the wheels as a painted miniature in a ruled frame
    def p3(P, d):
        I.title_block(P, 'later', 'In Christian art', t0=.1)
        P.layer(lambda dd, im: [pen_line(dd, (a[0] * I.SS, a[1] * I.SS), (b[0] * I.SS, b[1] * I.SS), 5 * I.SS, I.RED + (255,), I.R, taper=.08)
                                for a, b in (((190, 520), (890, 520)), ((890, 520), (890, 1260)), ((890, 1260), (190, 1260)), ((190, 1260), (190, 520)))], .5, .8)
        P.layer(I.text('the wheels become', (W / 2, 1360), I.F('fell-i', 50)), 1.4, .6)
        P.layer(I.text('the Thrones', (W / 2, 1450), I.F('uncial', 80), I.RED), 1.9, .6)
    S.append(dict(kind='page', len=L(3), build=p3, seed=25, cr=[('angels/throne', .5, .465, .30, 0)], fade=.9))
    # 4 Saint Paul, Colossians 1:16 (KJV): Paul with sword and book in a framed miniature, the verse below
    def p4(P, d):
        P.layer(I.text('Colossians 1:16', (W / 2, 210), I.F('fell-i', 46), I.RED), .05, .5)
        miniature(P, 150, 260, 930, 1110, 'pink', .15)
        body(P, ['or by him were all things created,', 'visible and invisible,', 'whether they be thrones,', 'or dominions, or principalities,', 'or powers.'],
             230, 1230, 1.2, letter='F', size=44, lead=78, red=(2,))
    S.append(dict(kind='page', len=L(4), build=p4, seed=22, figs=[('m-old-05', 's8-01', {'F': 'liturgy-passion/sword', 'B': 'household/book-closed'}, .42, .355, .36, .7)],
                  cr=[('angels/throne', .69, .25, .10, 1, 1.4)]))
    # 5 the three triads: the nine choirs as a miniature, the first triad in red below
    def p5(P, d):
        P.layer(I.text('the hierarchy', (W / 2, 210), I.F('fell-i', 46), I.RED), .05, .5)
        miniature(P, 120, 260, 960, 1260, 'gold', .15)
        for k in range(3): P.layer(I.text(['first', 'second', 'third'][k] + ' triad', (W / 2, 330 + k * 316), I.F('fell-i', 32), I.INK), 1.0 + k * .7, .4)
        body(P, ['hree triads of three choirs.', 'The first stands nearest to God:', 'Seraphim, Cherubim, Thrones.'], 230, 1380, 2.6, letter='T', size=46, lead=80, red=(2,))
    names = ['seraph', 'cherub', 'throne', 'dominion', 'virtue', 'power', 'principality', 'archangel', 'angel']
    S.append(dict(kind='page', len=L(5), build=p5, seed=23,
                  cr=[('angels/' + n, .5 + (k % 3 - 1) * .245, (480 + (k // 3) * 316) / H, .125 if n != 'throne' else .14, k, 1.0 + (k // 3) * .7 + (k % 3) * .12) for k, n in enumerate(names)]))
    # 6 judgments carried out, order passed on to the choirs below
    S.append(dict(kind='sky', len=L(6), cap=("God's judgments", 'and his order, passed on'), seed=7,
                  cr=[('angels/throne', .5, .25, .30, 0), ('angels/dominion', .22, .57, .30, 1), ('angels/power', .78, .57, .30, 2)],
                  cam=lambda u: 1 + .06 * u))
    # 7 toward God: the Thrones in glory; a Principality in the margin stands for the choir of nations
    def p7(P, d):
        P.layer(I.text('their service', (W / 2, 210), I.F('fell-i', 46), I.RED), .05, .5)
        miniature(P, 150, 260, 930, 1010, 'gold', .15)
        body(P, ['heir service is turned', 'toward God.', 'Nations and kingdoms belong', 'to another choir,', 'later in the series.'], 230, 1130, 1.3, letter='T', size=44, lead=78, red=(3,))
    S.append(dict(kind='page', len=L(7), build=p7, seed=24,
                  cr=[('angels/throne', .5, .33, .30, 0, .6), ('angels/principality', .84, .70, .15, 2, 3.4)]))
    # 8 tomorrow: the Dominions
    S.append(dict(kind='sky', len=L(8) + 1.4, cap=('Tomorrow: Dominions', 'follow for the whole hierarchy'), seed=11,
                  cr=[('angels/dominion', .5, .40, .46, 0)], cam=lambda u: 1.08 - .08 * u))
    for s in S: s['n'] = int(round(s['len'] * FPS))
    S[-1]['final'] = True
    return S

# ---------------------------------------------------------------- render
HZ = int(.58 * H)
def base(s):
    if s['kind'] == 'sky':
        return tex.sky(W, H, s['seed'], H + 200, stars=120, clouds=2)
    if s['kind'] == 'scene':
        return tex.land(W, H, HZ, 'grass', s['seed'])
    return None

def cam(f, z):
    if abs(z - 1) < 1e-3: return f
    M = cv2.getRotationMatrix2D((W / 2, H * .45), 0, z); return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)

def render(idx, s, out, frames=None):
    bd = tex.border(W, H); pl, shd, box = tex.plate(W, H, 940, 200, 1520); cap = tex.caption_layer(W, H, box, *s['cap']) if s.get('cap') else None
    bgimg = base(s); page = None; sc = None; figim = None
    if s['kind'] == 'page':
        page = Page(s['seed']); s['build'](page.P, s['len']) if not s.get('reel') else s['build'](page.P, s['len'], page.over)
    if s['kind'] == 'church':
        kit, props = Kit(), Props()
        from scene import auto_interior
        spec = auto_interior(s['seed'], 'church', 0, (W, H), roles=[], seated=[]); spec['items'] = [i for i in spec['items'] if not i['id'].startswith(('small', 'furn'))]
        spec['horizon'] = .74; spec['decor'] = .72
        for it in spec['items']:
            if it['id'].startswith('arch'): it['scale'] *= 1.45
        sc = Scene(spec, kit, props)
    if s['kind'] == 'scene':
        kit = Kit(); h, b, fx = s['fig']; figim = np.array(kit.render(h, b, seed=2, scale=2))
        fh = int(H * .40); figim = cv2.resize(figim, (int(figim.shape[1] * fh / figim.shape[0]), fh), interpolation=cv2.INTER_AREA)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f'{out}/s{idx:02d}.mp4'], stdin=subprocess.PIPE)
    for i in (frames if frames is not None else range(s['n'])):
        t = i / FPS; u = t / s['len']
        if page is not None:
            f = page.frame(t)
            if s.get('reel'): f = reel_frame(f, t, s); f = page.frame(t, f, page.over.layers)
            for h_, b_, hold, x, y, hf, t0 in s.get('figs', []):
                al = I.ease(min(1, max(0, (t - t0) / .8)))
                if al > 0: f = paste(f, kitfig(h_, b_, hold, hf), x * W, y * H, al)
            for c in s.get('cr', []):    # miniatures painted onto the page
                name, x, y, hf, sd = c[:5]; t0 = c[5] if len(c) > 5 else s.get('fade', 0)
                al = I.ease(min(1, max(0, (t - t0) / .8)))
                if al > 0: f = paste(f, creature_layer(name, t, hf, sd), x * W, y * H + 6 * math.sin(t * 1.1 + sd), al)
        else:
            f = (sc.frame(t, {'x': 0, 'y': 0, 'zoom': 1}) if sc else bgimg).astype(np.float32).copy()
            if figim is not None:
                fx = s['fig'][2] * W; fy = HZ + int(.16 * H)
                f = ground_shadow(f, fx, fy, figim.shape[1] * .9); f = paste(f, figim, fx, fy - figim.shape[0] / 2)
            if s['kind'] == 'church':
                f = icon_panel(f, W / 2, .34 * H, 640, 760)
            for name, x, y, hf, sd in s['cr']:
                a = creature_layer(name, t, hf, sd)
                if s['kind'] == 'sky' and y > .5: f = ground_shadow(f, x * W, y * H + a.shape[0] * .5, a.shape[1] * .6)
                f = paste(f, a, x * W, y * H + 14 * math.sin(t * 1.1 + sd * 2))
            f = cam(np.clip(f, 0, 255).astype(np.uint8), s['cam'](u)).astype(np.float32)
            if cap is not None:   # banderole unrolls, text is pen-wiped on
                pu = np.clip((t - .12) / .3, 0, 1); pu = 1 - (1 - pu) ** 2
                if pu > 0:
                    x0, y0, x1, y1 = box; ymid = (y0 + y1) // 2 + 11; hh = int((y1 - y0 + 24) / 2 * pu) + 1; ya, yb = max(0, ymid - hh), min(H, ymid + hh)
                    ff = f[ya:yb] * (1 - shd[ya:yb, :, None]); a = pl[ya:yb, :, 3:4].astype(np.float32) / 255; ff = ff * (1 - a) + pl[ya:yb, :, :3] * a
                    wu = np.clip((t - .3) / .9, 0, 1)
                    if pu > .98 and wu > 0:
                        xe = int(x0 + (x1 - x0 + 40) * wu); c = cap[ya:yb].copy(); c[:, xe:, 3] = 0
                        soft = np.clip((xe - np.arange(W)) / 40., 0, 1); c[..., 3] = (c[..., 3] * soft[None, :]).astype(np.uint8)
                        a = c[..., 3:4].astype(np.float32) / 255; ff = ff * (1 - a) + c[..., :3] * a
                    f[ya:yb] = ff
        a = bd[..., 3:4].astype(np.float32) / 255; f = f * (1 - a) + bd[..., :3] * a
        if s.get('final') and s['len'] - t < 1.4:
            k = np.clip(1 - (s['len'] - t) / 1.4, 0, 1); f = f * (1 - k) + np.array([22, 34, 104], np.float32) * k
        p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); return idx

if __name__ == '__main__':
    SH = shots()
    out = os.path.join(PROJ, 'seg'); os.makedirs(out, exist_ok=True)
    if sys.argv[2] == 'still':
        i = int(sys.argv[3]); os.makedirs(os.path.join(PROJ, 'still'), exist_ok=True)
        render(i, SH[i], os.path.join(PROJ, 'still'), [int(float(sys.argv[4]) * FPS)]); sys.exit()
    json.dump(dict(len=[s['len'] for s in SH], lead=LEAD), open(os.path.join(PROJ, 'timeline.json'), 'w'))
    for i, s in enumerate(SH): render(i, s, out); print('done', i, flush=True)
