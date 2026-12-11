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
        a = cv2.remap(a, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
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
        self.bg = vellum(W, H, seed).astype(np.float32); self.P = I.Panel(0)
    def frame(self, t):
        f = self.bg.copy()
        for L in self.P.layers:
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

# ---------------------------------------------------------------- episode: Thrones (third choir)
DUR = json.load(open(os.path.join(PROJ, 'vo', 'dur.json')))
def L(i): return LEAD + DUR[f'l{i}'] + TAIL

CHOIRS = ['Seraphim', 'Cherubim', 'Thrones', 'Dominions', 'Virtues', 'Powers', 'Principalities', 'Archangels', 'Angels']

def shots():
    S = []
    # 0 hook: the wheels of eyes, alone in a starry lapis sky
    S.append(dict(kind='sky', len=L(0) + .4, cap=('Thrones', 'the third choir of angels'), seed=3,
                  cr=[('angels/throne', .5, .40, .40, 0)], cam=lambda u: 1 + .10 * u))
    # 1 the nine choirs, two done, today the third
    def p1(P, d):
        I.title_block(P, 'the nine choirs', 'Episode three', t0=.1)
        for k, n in enumerate(CHOIRS):
            y = 560 + k * 102; col = I.RED if k == 2 else (I.INK if k < 2 else (120, 100, 80))
            sz = 74 if k == 2 else 56
            P.layer(I.text(f'{k + 1}.  {n}', (300, y), I.F('uncial', sz), col, 'lm'), .6 + k * .18, .45)
            if k < 2: P.layer(lambda dd, im, y=y: pen_path(dd, [(222 * I.SS, (y - 2) * I.SS), (238 * I.SS, (y + 16) * I.SS), (270 * I.SS, (y - 22) * I.SS)], 7 * I.SS, I.RED + (255,), I.R, taper=.2), 2.6 + k * .3, .4)
    S.append(dict(kind='page', len=L(1), build=p1, seed=21))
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
    # 4 Saint Paul, Colossians 1:16 (KJV)
    def p4(P, d):
        I.title_block(P, 'Colossians 1:16', 'Saint Paul', t0=.1)
        lines = ['For by him were all things created,', 'that are in heaven, and that are in earth,', 'visible and invisible,',
                 'whether they be thrones,', 'or dominions, or principalities, or powers.']
        for k, s in enumerate(lines):
            P.layer(I.text(s, (W / 2, 640 + k * 96), I.F('fell-i', 50), I.RED if k == 3 else I.INK), .7 + k * .55, .7)
    S.append(dict(kind='page', len=L(4), build=p4, seed=22))
    # 5 the three triads, Thrones close the first
    def p5(P, d):
        I.title_block(P, 'the hierarchy', 'Three triads', t0=.1)
        for k in range(3):
            y = 600 + k * 330
            P.layer(I.text(['First', 'Second', 'Third'][k] + ' triad', (W / 2, y), I.F('fell-i', 46), I.RED), .6 + k * .9, .5)
            for j in range(3):
                n = CHOIRS[k * 3 + j]; x = W / 2 + (j - 1) * 290; hi = (k == 0 and j == 2)
                P.layer(I.text(n, (x, y + 110), I.F('uncial', 44 if len(n) < 10 else 34), I.RED if hi else I.INK), .9 + k * .9 + j * .15, .4)
                if hi: P.layer(I.rule(x - 100, x + 100, y + 160), 1.6, .4)
        P.layer(I.text('nearest to God', (W / 2, 520), I.F('fell-i', 40)), 3.6, .6)
    S.append(dict(kind='page', len=L(5), build=p5, seed=23))
    # 6 judgments carried out, order passed on to the choirs below
    S.append(dict(kind='sky', len=L(6), cap=("God's judgments", 'and his order, passed on'), seed=7,
                  cr=[('angels/throne', .5, .25, .30, 0), ('angels/dominion', .22, .57, .30, 1), ('angels/power', .78, .57, .30, 2)],
                  cam=lambda u: 1 + .06 * u))
    # 7 toward God; the nations belong to another choir
    def p7(P, d):
        I.title_block(P, 'their service', 'Turned toward God', t0=.1)
        P.layer(I.text('Thrones', (W / 2, 640), I.F('uncial', 96), I.RED), .6, .7)
        P.layer(I.text('stand before God', (W / 2, 740), I.F('fell-i', 50)), 1.2, .6)
        P.layer(I.rule(330, W - 330, 860, I.INK, 3), 2.0, .5)
        P.layer(I.text('nations and kingdoms', (W / 2, 990), I.F('fell-i', 50)), 2.6, .6)
        P.layer(I.text('another choir', (W / 2, 1090), I.F('uncial', 70)), 3.2, .6)
        P.layer(I.text('later in the series', (W / 2, 1180), I.F('fell-i', 40), I.RED), 3.8, .6)
    S.append(dict(kind='page', len=L(7), build=p7, seed=24))
    # 8 tomorrow: the Dominions
    S.append(dict(kind='sky', len=L(8) + 1.4, cap=('Tomorrow: Dominions', 'follow for the whole hierarchy'), seed=11,
                  cr=[('angels/dominion', .5, .40, .46, 0)], cam=lambda u: 1.08 - .08 * u))
    for s in S: s['n'] = int(round(s['len'] * FPS))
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
        page = Page(s['seed']); s['build'](page.P, s['len'])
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
            for name, x, y, hf, sd in s.get('cr', []):    # miniature painted onto the page
                a = creature_layer(name, t, hf, sd); al = I.ease(min(1, max(0, (t - s.get('fade', 0)) / .8)))
                f = paste(f, a, x * W, y * H, al)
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
        if idx == len(SH) - 1 and s['len'] - t < 1.4:
            k = np.clip(1 - (s['len'] - t) / 1.4, 0, 1); f = f * (1 - k) + np.array([22, 34, 104], np.float32) * k
        p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); return idx

SH = shots()
if __name__ == '__main__':
    out = os.path.join(PROJ, 'seg'); os.makedirs(out, exist_ok=True)
    if sys.argv[2] == 'still':
        i = int(sys.argv[3]); os.makedirs(os.path.join(PROJ, 'still'), exist_ok=True)
        render(i, SH[i], os.path.join(PROJ, 'still'), [int(float(sys.argv[4]) * FPS)]); sys.exit()
    json.dump(dict(len=[s['len'] for s in SH], lead=LEAD), open(os.path.join(PROJ, 'timeline.json'), 'w'))
    for i, s in enumerate(SH): render(i, s, out); print('done', i, flush=True)
