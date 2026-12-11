"""Via Sacra info style: one long vellum scroll, the camera slides down it; elements are written on with a pen wipe.
python3 info.py video | python3 info.py stills"""
import sys, math, subprocess, numpy as np, cv2
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get('OUT', '.')
import tex
from paper import vellum, treat, pen_line, pen_circle, pen_path
R = np.random.default_rng(3)
from PIL import Image, ImageDraw

W, H, FPS = 1080, 1920, 24
INK, GOLD, RED, LAPIS = tex.INK, (196, 150, 60), (158, 40, 30), (36, 56, 132)
VELLUM = np.array([238, 226, 198], np.float32)
SS = 2  # supersample for drawing
PANELS = 6
F = lambda n, s: tex.font(n, s * SS)

# ---------------------------------------------------------------- scroll background
def scroll_bg():
    sheets = [vellum(W, H, 10 + i) for i in range(PANELS)]
    bg = np.vstack(sheets).astype(np.float32)
    x = np.minimum(np.arange(W), np.arange(W)[::-1]) / (W * .16); m = 1 - .22 * (1 - np.clip(x, 0, 1)) ** 2
    bg = bg * m[None, :, None] + np.array([150, 112, 64], np.float32) * (.4 * (1 - m))[None, :, None]
    bg = np.clip(bg, 0, 255).astype(np.uint8)
    for k in range(1, PANELS):           # seam between sheets: soft shadow, then the rubric divider over it
        y = k * H; sh = np.exp(-((np.arange(-60, 60)) / 22.) ** 2)[:, None, None]
        bg[y - 60:y + 60] = (bg[y - 60:y + 60] * (1 - .25 * sh)).astype(np.uint8)
    over = Image.new('RGBA', (W * SS, H * PANELS * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(over)
    for y in range(64, H * PANELS, 64):  # drypoint ruling: faint, not quite straight
        pen_line(d, (150 * SS, y * SS + R.normal(0, 2)), ((W - 150) * SS, y * SS + R.normal(0, 2)), 1.6 * SS, (150, 120, 80, 70), R, taper=.05)
    for x in (150, W - 150):
        pen_line(d, (x * SS, 0), (x * SS + R.normal(0, 4), H * PANELS * SS), 1.8 * SS, (150, 110, 70, 80), R, taper=.01)
    for k in range(1, PANELS):
        y = k * H * SS
        pen_line(d, (170 * SS, y), ((W - 170) * SS, y + 3), 5 * SS, RED + (255,), R)
        pen_line(d, (190 * SS, y + 16 * SS), ((W - 190) * SS, y + 15 * SS), 2.6 * SS, RED + (255,), R)
        c = W / 2 * SS; q = 28 * SS
        d.polygon([(c, y - q), (c + q, y + 6 * SS), (c, y + 40 * SS), (c - q, y + 6 * SS)], fill=GOLD + (255,))
        for sx in (-1, 1):
            e = c + sx * 72 * SS; d.ellipse((e - 11 * SS, y - 4 * SS, e + 11 * SS, y + 18 * SS), fill=LAPIS + (255,))
    ov = np.array(over)
    ov = np.vstack([treat(ov[i * H * SS:(i + 1) * H * SS], 50 + i) for i in range(PANELS)])
    ov = cv2.resize(ov, (W, H * PANELS), interpolation=cv2.INTER_AREA)
    a = ov[..., 3:4].astype(np.float32) / 255
    out = bg * (1 - a) + (ov[..., :3].astype(np.float32) * bg / 228.) * a
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- layers
class Panel:
    def __init__(self, i): self.i, self.layers = i, []
    def layer(self, draw_fn, t0, dur=.7, mode='wipe', **k):
        im = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(im), im)
        bb = im.getbbox()
        if not bb: return
        p = 24 * SS; x0, y0 = max(0, bb[0] - p) // SS * SS, max(0, bb[1] - p) // SS * SS
        x1, y1 = min(W * SS, bb[2] + p), min(H * SS, bb[3] + p)
        a = treat(np.array(im)[y0:y1, x0:x1], len(self.layers) + 100 * self.i)
        a = cv2.resize(a, ((x1 - x0) // SS, (y1 - y0) // SS), interpolation=cv2.INTER_AREA)
        bb = (x0 // SS, y0 // SS)
        self.layers.append(dict(x=bb[0], y=bb[1] + self.i * H, img=a, t0=t0, dur=dur, mode=mode, **k))

def text(s, xy, font, col=INK, anchor='mm'):
    return lambda d, im: d.text((xy[0] * SS, xy[1] * SS), s, font=font, fill=col + (255,), anchor=anchor)

def initial(ch, x, y, size):
    """illuminated initial: gold square, lapis field, red letter, ink rule"""
    def f(d, im):
        s = size * SS; X, Y = x * SS, y * SS
        d.rectangle((X, Y, X + s, Y + s), fill=GOLD)
        for p0, p1 in (((X, Y), (X + s, Y)), ((X + s, Y), (X + s, Y + s)), ((X + s, Y + s), (X, Y + s)), ((X, Y + s), (X, Y))): pen_line(d, p0, p1, 5 * SS, INK + (255,), R, taper=.1)
        m = s * .09; d.rectangle((X + m, Y + m, X + s - m, Y + s - m), fill=LAPIS)
        for k in range(12):
            a = k * math.pi / 6; d.ellipse((X + s / 2 + math.cos(a) * s * .36 - 5, Y + s / 2 + math.sin(a) * s * .36 - 5,
                                            X + s / 2 + math.cos(a) * s * .36 + 5, Y + s / 2 + math.sin(a) * s * .36 + 5), fill=(240, 232, 214))
        d.text((X + s / 2, Y + s / 2 + s * .04), ch, font=F('uncial', int(size * .7)), fill=(244, 236, 214, 255), anchor='mm')
    return f

def rule(x0, x1, y, col=RED, w=4):
    return lambda d, im: pen_line(d, (x0 * SS, y * SS), (x1 * SS, y * SS + 2), w * 1.4 * SS, col + (255,), R)

def title_block(P, kicker, title, t0=-.45):
    P.layer(text(kicker, (W / 2, 250), F('fell-i', 46), RED), t0)
    P.layer(text(title, (W / 2, 340), F('uncial', 92 if len(title) < 15 else 76)), t0 + .3, .9)
    P.layer(rule(260, W - 260, 410), t0 + .9, .6)

def build():
    ps = [Panel(i) for i in range(PANELS)]
    # 0 opening card
    P = ps[0]
    P.layer(initial('O', W / 2 - 170, 520, 340), .2, .8, 'fade')
    P.layer(text('The O Antiphons', (W / 2, 1010), F('uncial', 96)), .8, 1.0)
    P.layer(rule(300, W - 300, 1090), 1.5, .6)
    P.layer(text('seven evenings before Christmas', (W / 2, 1160), F('fell-i', 52), RED), 1.8, .9)
    # 1 big number with count-up
    P = ps[1]; title_block(P, 'in one number', 'How many')
    for n in range(1, 8):
        P.layer(text(str(n), (W / 2, 880), F('uncial', 520), RED), 1.0 + (n - 1) * .16, .01, 'step', until=(1.0 + n * .16) if n < 7 else 99)
    P.layer(text('antiphons', (W / 2, 1210), F('uncial', 84)), 2.3, .7)
    P.layer(text('sung 17 to 23 December', (W / 2, 1310), F('fell-i', 54)), 2.7, .7)
    # 2 timeline
    P = ps[2]; title_block(P, 'how old it is', 'A long road')
    X = 300; ys = [640, 960, 1280]
    def tl(d, im):
        ed = [560] + [v for y in ys for v in (y - 38, y + 38)] + [1400]
        for a, b in zip(ed[::2], ed[1::2]): pen_line(d, (X * SS, a * SS), (X * SS + 2, b * SS), 6 * SS, INK + (255,), R, taper=.15)
    P.layer(tl, .9, 1.6, 'down')
    items = [('8th c.', 'already sung in monasteries'), ('Trent', 'fixed to 17 to 23 December'), ('Today', 'Vespers and the Mass of the day')]
    for k, (y, (a, b)) in enumerate(zip(ys, items)):
        t = 1.1 + k * .6
        P.layer(lambda d, im, y=y: (d.ellipse(((X - 30) * SS, (y - 30) * SS, (X + 30) * SS, (y + 30) * SS), fill=GOLD + (255,)), pen_circle(d, X * SS, y * SS, 30 * SS, 4.5 * SS, INK + (255,), R),
                                   d.ellipse(((X - 12) * SS, (y - 12) * SS, (X + 12) * SS, (y + 12) * SS), fill=RED + (255,))), t, .3, 'fade')
        P.layer(text(a, (X + 70, y - 22), F('uncial', 70), RED, 'lm'), t + .15, .5)
        P.layer(text(b, (X + 72, y + 46), F('fell-i', 44), INK, 'lm'), t + .35, .6)
    # 3 diagram: wheel of names, the hidden word
    P = ps[3]; title_block(P, 'the hidden message', 'Read it backwards')
    names = ['Sapientia', 'Adonai', 'Radix', 'Clavis', 'Oriens', 'Rex', 'Emmanuel']
    cx, cy, RR = W / 2, 980, 330
    def arcs(d, im):
        g = math.asin(64 / RR)
        for k in range(7):
            a0 = -math.pi / 2 + k * 2 * math.pi / 7 + g; a1 = a0 + 2 * math.pi / 7 - 2 * g
            pen_path(d, [((cx + RR * math.cos(t)) * SS, (cy + RR * math.sin(t)) * SS) for t in np.linspace(a0, a1, 30)], 5 * SS, INK + (255,), R, taper=.2)
    P.layer(arcs, .9, .9, 'fade')
    for k, nm in enumerate(names):
        a = -math.pi / 2 + k * 2 * math.pi / 7; px, py = cx + RR * math.cos(a), cy + RR * math.sin(a)
        t = 1.2 + k * .22
        P.layer(lambda d, im, px=px, py=py, c=nm[0]: (pen_circle(d, px * SS, py * SS, 54 * SS, 4.5 * SS, INK + (255,), R),
                                                     d.text((px * SS, (py + 4) * SS), c, font=F('uncial', 72), fill=RED + (255,), anchor='mm')), t, .25, 'fade')
        lx, ly = cx + (RR + 120) * math.cos(a), cy + (RR + 100) * math.sin(a)
        P.layer(text(nm, (lx, ly), F('fell-i', 38)), t + .1, .4)
    for k, c in enumerate('ERO CRAS'):
        if c == ' ': continue
        P.layer(text(c, (cx - 210 + k * 60, cy), F('uncial', 92), RED), 3.2 + k * .18, .35, 'rise')
    P.layer(text('Tomorrow, I will be there', (W / 2, 1560), F('fell-i', 56)), 4.6, .8)
    # 4 quote with illuminated initial
    P = ps[4]; title_block(P, 'the words', '23 December')
    P.layer(initial('O', 160, 560, 230), .9, .6, 'fade')
    lines = [' Emmanuel,', 'Rex et legifer noster,', 'exspectatio gentium,', 'et Salvator earum:', 'veni ad salvandum nos,', 'Domine, Deus noster.']
    for k, s in enumerate(lines):
        x, y = (420, 620) if k == 0 else (160, 870 + (k - 1) * 92)
        P.layer(text(s, (x, y), F('uncial', 66), RED if k == 0 else INK, 'lm'), 1.2 + k * .4, .6)
    P.layer(text('O Emmanuel, our King and Lawgiver,', (W / 2, 1420), F('fell-i', 44)), 3.4, .7)
    P.layer(text('come and save us.', (W / 2, 1480), F('fell-i', 44)), 3.8, .5)
    # 5 closing
    P = ps[5]
    P.layer(text('Tomorrow', (W / 2, 820), F('uncial', 120), RED), .3, .8)
    P.layer(text('is Christmas Eve', (W / 2, 960), F('uncial', 84)), .9, .8)
    P.layer(rule(300, W - 300, 1050), 1.5, .5)
    P.layer(text('Send this to someone who loves a hidden message', (W / 2, 1140), F('fell-i', 42)), 1.8, .9)
    return ps

HOLD = [3.2, 3.9, 3.6, 5.8, 4.6, 3.6]; PAN = 1.1

def schedule():
    starts, t = [], 0.0
    for h in HOLD: starts.append(t); t += h + PAN
    return starts, t - PAN

def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def cam_y(t, starts):
    for i, s in enumerate(starts):
        e = s + HOLD[i]
        if t < e: return i * H + 8 * math.sin((t - s) * .8)    # small drift while holding
        if i + 1 < len(starts) and t < starts[i + 1]:
            u = ease((t - e) / PAN); return (i + u) * H + 8 * math.sin(HOLD[i] * .8) * (1 - u)
    return (len(starts) - 1) * H

def reveal(L, lt):
    u = (lt - L['t0']) / max(L['dur'], 1e-3)
    if L['mode'] == 'step': return 1.0 if L['t0'] <= lt < L['until'] else 0.0
    return min(1, max(0, u))

def frame(t, bg, ps, starts, bd):
    y0 = cam_y(t, starts); yi = int(round(y0))
    f = bg[yi:yi + H].astype(np.float32).copy()
    for P in ps:
        if abs(P.i * H - y0) > H: continue
        lt = t - starts[P.i]
        for L in P.layers:
            r = reveal(L, lt)
            if r <= 0: continue
            img = L['img']; h, w = img.shape[:2]; a = img[..., 3].astype(np.float32) / 255
            x, y = L['x'], L['y'] - yi
            if L['mode'] in ('wipe', 'down'):          # pen wipe with a soft leading edge
                if L['mode'] == 'wipe': e = np.clip((r * (w + 60) - np.arange(w)) / 60, 0, 1)[None, :]
                else: e = np.clip((r * (h + 60) - np.arange(h)) / 60, 0, 1)[:, None]
                a = a * e
            elif L['mode'] == 'fade': a = a * ease(r)
            elif L['mode'] == 'rise': a = a * ease(r); y += int(40 * (1 - ease(r)))
            ya, yb = max(0, y), min(H, y + h)
            if yb <= ya: continue
            sl = slice(ya - y, yb - y)
            aa = a[sl, :, None]
            bgp = f[ya:yb, x:x + w]; f[ya:yb, x:x + w] = bgp * (1 - aa) + (img[sl, :, :3] * (bgp / 228.)) * aa
    a = bd[..., 3:4].astype(np.float32) / 255
    return np.clip(f * (1 - a) + bd[..., :3] * a, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    bg, ps = scroll_bg(), build(); starts, tot = schedule(); bd = tex.border(W, H)
    bg = np.vstack([bg, bg[-H:]])
    if sys.argv[1] == 'stills':
        ims = []
        for i in range(PANELS):
            ims.append(Image.fromarray(frame(starts[i] + HOLD[i] - .05, bg, ps, starts, bd)).resize((360, 640)))
        ims.append(Image.fromarray(frame(starts[2] + HOLD[2] + PAN * .5, bg, ps, starts, bd)).resize((360, 640)))
        sh = Image.new('RGB', (360 * 7, 640)); [sh.paste(im, (k * 360, 0)) for k, im in enumerate(ims)]
        sh.save(os.path.join(OUT, 'sheet.jpg'), quality=88); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', os.path.join(OUT, 'info.mp4')], stdin=subprocess.PIPE)
    for k in range(int((tot + .5) * FPS)):
        p.stdin.write(frame(k / FPS, bg, ps, starts, bd).tobytes())
    p.stdin.close(); p.wait(); print('ok', tot)
