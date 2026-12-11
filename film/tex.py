"""Engraving-style textures for the Loreto film: lapis sky, hatched ground, sea, clouds, gold leaf, border, vellum plate."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

INK = (58, 38, 26); GOLD = (201, 154, 62); WHITE = (244, 238, 222)
import os
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts') + '/'

def noise(h, w, scale, seed):
    r = np.random.default_rng(seed)
    n = r.random((max(2, h // scale + 2), max(2, w // scale + 2))).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)

def pigment(img, seed, amt=.10):
    """granular mineral pigment: coarse grains, not smooth noise"""
    h, w = img.shape[:2]
    g = .55 * noise(h, w, 3, seed) + .3 * noise(h, w, 9, seed + 1) + .15 * noise(h, w, 40, seed + 2)
    return np.clip(img.astype(np.float32) * (1 - amt / 2 + amt * g)[..., None], 0, 255)

def hatch(img, region, angle, step, col, alpha=.4, width=1, seed=0, wob=2.0, gap=.18, y_scale=None):
    """burin-style hatching: parallel, slightly wavy, broken lines, clipped to region (uint8 mask)"""
    h, w = img.shape[:2]
    rng = np.random.default_rng(seed)
    lay = np.zeros((h, w), np.uint8)
    th = math.radians(angle); dx, dy = math.cos(th), math.sin(th); nx, ny = -dy, dx
    diag = int(math.hypot(w, h)); cx, cy = w / 2, h / 2
    off = -diag / 2
    while off < diag / 2:
        s = -diag / 2
        while s < diag / 2:
            ln = rng.uniform(40, 140); 
            if rng.random() > gap:
                pts = []
                for k in range(0, int(ln) + 1, 20):
                    u = s + k
                    wo = wob * math.sin(u * .02 + off * .05)
                    pts.append((cx + dx * u + nx * (off + wo), cy + dy * u + ny * (off + wo)))
                cv2.polylines(lay, [np.array(pts, np.int32)], False, 255, int(max(1, width + rng.integers(0, 2) * (width > 1))), cv2.LINE_AA)
            s += ln + rng.uniform(4, 30)
        off += step * (1 + .3 * rng.random())
    m = (lay.astype(np.float32) / 255 * (region.astype(np.float32) / 255) * alpha)[..., None]
    return img * (1 - m) + np.array(col, np.float32) * m

def star8(img, x, y, r, col=GOLD):
    pts = []
    for i in range(16):
        a = i * math.pi / 8 - math.pi / 2; rr = r if i % 2 == 0 else r * .42
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    p = np.array(pts, np.int32)
    cv2.fillPoly(img, [p], col, cv2.LINE_AA); cv2.polylines(img, [p], True, INK, 1, cv2.LINE_AA)
    cv2.circle(img, (int(x - r * .12), int(y - r * .12)), max(1, int(r * .12)), (250, 232, 170), -1, cv2.LINE_AA)

def cloud_mask(w, h, seed):
    """scalloped cloud outline mask (flat bottom, round top)"""
    r = np.random.default_rng(seed); m = np.zeros((h, w), np.uint8)
    n = r.integers(5, 8); base = int(h * .78)
    xs = np.linspace(w * .14, w * .86, n)
    for i, x in enumerate(xs):
        rad = h * (.28 + .20 * math.sin(math.pi * i / (n - 1)) + .04 * r.random())
        cv2.circle(m, (int(x), int(base - rad * .62)), int(rad), 255, -1, cv2.LINE_AA)
    cv2.rectangle(m, (int(w * .1), base - int(h * .12)), (int(w * .9), base), 255, -1)
    cv2.ellipse(m, (int(w * .1), base - int(h * .06)), (int(h * .06), int(h * .06)), 0, 0, 360, 255, -1)
    cv2.ellipse(m, (int(w * .9), base - int(h * .06)), (int(h * .06), int(h * .06)), 0, 0, 360, 255, -1)
    m[base:] = 0
    return m

def cloud_sprite(w, h, seed):
    m = cloud_mask(w, h, seed)
    img = np.zeros((h, w, 4), np.uint8)
    rgb = np.zeros((h, w, 3), np.float32) + np.array([238, 234, 222], np.float32)
    rgb = pigment(rgb, seed, .08)
    reg = cv2.erode(m, np.ones((5, 5), np.uint8))
    low = np.zeros_like(m); low[int(h * .55):] = 255
    rgb = hatch(rgb, cv2.bitwise_and(reg, low), 8, 6, (96, 120, 176), .55, 1, seed, 1.0, .1)
    rgb = hatch(rgb, cv2.bitwise_and(reg, low), -35, 9, (96, 120, 176), .35, 1, seed + 1, 1.0, .25)
    cnt, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    rgb = np.ascontiguousarray(rgb.astype(np.uint8))
    cv2.drawContours(rgb, cnt, -1, INK, max(2, h // 70), cv2.LINE_AA)
    r = np.random.default_rng(seed)
    for _ in range(5):  # white lead dots triads
        x, y = int(r.uniform(.25, .75) * w), int(r.uniform(.2, .5) * h)
        for dx, dy in ((0, 0), (9, 3), (4, 9)): cv2.circle(rgb, (x + dx, y + dy), 3, (255, 255, 250), -1, cv2.LINE_AA)
    img[..., :3] = rgb; img[..., 3] = cv2.GaussianBlur(m, (0, 0), .8)
    return img

def sky(W, H, seed=0, hz=600, stars=70, clouds=3):
    stars = int(stars * W * H / (1920 * 1080) * 1.6)
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    img = (1 - t) * np.array([22, 34, 104], np.float32) + t * np.array([46, 70, 156], np.float32)
    img = np.repeat(img, W, 1)
    img = pigment(img, seed, .16)
    reg = np.full((H, W), 255, np.uint8)
    img = hatch(img, reg, 0, 8, (92, 120, 200), .30, 1, seed, 3.0, .25)
    top = np.zeros((H, W), np.uint8); top[:int(H * .5)] = 255
    img = hatch(img, top, 62, 11, (12, 20, 70), .28, 1, seed + 5, 1.5, .3)
    img = np.ascontiguousarray(np.clip(img, 0, 255).astype(np.uint8))
    r = np.random.default_rng(seed + 9)
    for _ in range(stars):
        x, y = r.uniform(0, W), r.uniform(0, hz * .95)
        if r.random() < .4: star8(img, x, y, r.uniform(9, 20))
        else:
            cv2.circle(img, (int(x), int(y)), int(r.integers(2, 4)), GOLD, -1, cv2.LINE_AA)
    for _ in range(40):  # white-lead triads
        x, y = int(r.uniform(0, W)), int(r.uniform(0, hz))
        for dx, dy in ((0, 0), (8, 3), (4, 8)): cv2.circle(img, (x + dx, y + dy), 2, (235, 240, 255), -1, cv2.LINE_AA)
    for i in range(clouds):
        cw = int(r.uniform(300, 440) if W < 1400 else r.uniform(380, 560)); ch = int(cw * .42)
        sp = cloud_sprite(cw, ch, seed + i)
        x = int(W * (.15 + .7 * (i + r.random() * .5) / max(1, clouds))); y = int(r.uniform(.12, .5) * hz)
        paste(img, sp, x - cw // 2, y)
    return img

def paste(img, sp, x, y):
    h, w = sp.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(img.shape[1], x + w), min(img.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    s = sp[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[..., 3:4].astype(np.float32) / 255
    img[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - a) + s[..., :3] * a).astype(np.uint8)

PAL = {  # ground pigments (RGB): body, hatch
    'grass': ((70, 126, 80), (28, 70, 52)), 'earth': ((190, 142, 82), (112, 74, 40)),
    'sand': ((214, 178, 112), (140, 100, 56)), 'meadow': ((98, 140, 72), (40, 86, 50)),
}

def hills(img, y0, seed, col, hatchcol, amp, k, outline=True, dots=True):
    """periodic hill band from its wavy ridge down to the bottom"""
    H, W = img.shape[:2]; xs = np.arange(W)
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 3)
    edge = y0 - amp * (np.sin(xs / W * 2 * math.pi * k + ph[0]) + .5 * np.sin(xs / W * 2 * math.pi * (2 * k + 1) + ph[1]) + .25 * np.sin(xs / W * 2 * math.pi * (5 * k + 2) + ph[2]))
    yy = np.arange(H)[:, None]; mask = (yy >= edge[None, :]).astype(np.uint8) * 255
    body = np.zeros_like(img, np.float32) + np.array(col, np.float32)
    body = pigment(body, seed, .14)
    reg = mask.copy()
    body = hatch(body, reg, 20 + 10 * (seed % 3), 9, hatchcol, .40, 1, seed, 2, .3)
    body = hatch(body, reg, -50, 13, hatchcol, .22, 1, seed + 1, 2, .4)
    m3 = (mask.astype(np.float32) / 255)[..., None]
    out = img.astype(np.float32) * (1 - m3) + body * m3
    out = np.ascontiguousarray(out.astype(np.uint8))
    if dots:  # white-lead dots on the ridge side
        for _ in range(int(W / 14)):
            x = int(r.uniform(0, W)); y = int(edge[x] + r.uniform(8, 80))
            if y < H: cv2.circle(out, (x, y), 2, (236, 240, 226), -1, cv2.LINE_AA)
    if outline:
        pts = np.stack([xs, edge], 1).astype(np.int32)
        cv2.polylines(out, [pts], False, INK, 3, cv2.LINE_AA)
        pts2 = np.stack([xs, edge + 5], 1).astype(np.int32)
        cv2.polylines(out, [pts2], False, (240, 236, 214), 1, cv2.LINE_AA)
    return out

def land(W, H, hz, kind='grass', seed=0):
    img = sky(W, H, seed, hz, stars=70)
    far = {'grass': (132, 132, 180), 'earth': (172, 150, 160), 'sand': (186, 160, 150), 'meadow': (128, 140, 184)}[kind]
    img = hills(img, hz - 10, seed + 11, far, (84, 84, 140), 34, 2, dots=False)
    c, hcol = PAL[kind]
    mid = tuple(int(v * .86) for v in c)
    img = hills(img, hz + 22, seed + 12, mid, hcol, 22, 3)
    img = hills(img, hz + 70, seed + 13, c, hcol, 16, 2)
    # foreground: row strokes growing with depth, tufts, flowers
    r = np.random.default_rng(seed + 20)
    y = hz + 80
    while y < H:
        d = (y - hz) / (H - hz); step = 9 + 24 * d
        for _ in range(int(W / (30 + 60 * (1 - d)))):
            x = r.uniform(0, W); l = 12 + 40 * d * r.uniform(.5, 1.3)
            cv2.line(img, (int(x), int(y)), (int(x + l), int(y + r.uniform(-2, 2))), tuple(int(v) for v in hcol), 1 + int(d > .5), cv2.LINE_AA)
            if r.random() < .25:  # tuft
                cv2.line(img, (int(x), int(y)), (int(x - 4 - 6 * d), int(y - 8 - 10 * d)), hcol, 1, cv2.LINE_AA)
                cv2.line(img, (int(x), int(y)), (int(x + 4 + 6 * d), int(y - 9 - 10 * d)), hcol, 1, cv2.LINE_AA)
            if r.random() < .05:
                cv2.circle(img, (int(x), int(y - 4)), 3 + int(2 * d), (232, 70, 52) if r.random() < .5 else (244, 238, 222), -1, cv2.LINE_AA)
        y += step
    shade = np.clip((np.arange(H) - hz) / (H - hz), 0, 1)[:, None, None]
    img = (img.astype(np.float32) * np.where(np.arange(H)[:, None, None] > hz + 80, 1 - .22 * shade, 1)).astype(np.uint8)
    return img

def sea(W, H, hz, seed=0, shore=False):
    img = sky(W, H, seed, hz, stars=70)
    far = (110, 138, 196)
    img = hills(img, hz - 6, seed + 3, far, (70, 90, 150), 8, 3, dots=False)   # far coast haze
    water = np.zeros((H, W, 3), np.float32) + np.array([36, 92, 160], np.float32)
    water = pigment(water, seed, .16)
    reg = np.zeros((H, W), np.uint8); reg[hz:] = 255
    water = hatch(water, reg, 2, 7, (140, 190, 226), .38, 1, seed, 3, .3)
    water = hatch(water, reg, 0, 11, (14, 40, 100), .35, 1, seed + 1, 3, .3)
    m = (reg.astype(np.float32) / 255)[..., None]
    out = np.ascontiguousarray((img * (1 - m) + water * m).astype(np.uint8))
    cv2.line(out, (0, hz), (W, hz), INK, 3, cv2.LINE_AA)
    r = np.random.default_rng(seed + 4); y = hz + 24
    while y < H:   # medieval curl rows
        d = (y - hz) / (H - hz); s = 18 + 52 * d
        x = -r.uniform(0, s)
        while x < W:
            cv2.ellipse(out, (int(x), int(y)), (int(s * .5), int(s * .28)), 0, 190, 350, (236, 240, 228), 2 + int(d * 2), cv2.LINE_AA)
            cv2.ellipse(out, (int(x), int(y + 3)), (int(s * .5), int(s * .28)), 0, 190, 350, INK, 1, cv2.LINE_AA)
            x += s * 1.15
        y += s * .62
    return out

def gold_leaf(W, H, seed=0, cell=44):
    img = np.zeros((H, W, 3), np.float32) + np.array([204, 156, 62], np.float32)
    r = np.random.default_rng(seed)
    for y in range(0, H, cell):
        for x in range(-(y // cell % 2) * cell // 2, W, cell):
            tone = r.uniform(.84, 1.12)
            x0, x1 = max(0, x), min(W, x + cell)
            img[y:y + cell, x0:x1] *= np.array([tone, tone * r.uniform(.97, 1.03), tone * r.uniform(.9, 1.0)], np.float32)
            img[y:y + 2, x0:x1] *= .72; 
            if x >= 0: img[y:y + cell, x:x + 2] *= .75
            if r.random() < .07: cv2.circle(img, (x0 + int(r.uniform(4, cell - 4)), y + int(r.uniform(4, cell - 4))), 2, (160, 60, 40), -1)
    img = pigment(img, seed, .08)
    return np.clip(img, 0, 255).astype(np.uint8)

def border(W, H, bw=46):
    """illuminated frame: red / blue blocks with white-lead dots and gold stars, gold inner line. RGBA"""
    out = np.zeros((H, W, 4), np.uint8); rgb = np.zeros((H, W, 3), np.uint8)
    RED, BLU = (196, 46, 30), (34, 54, 150)
    mask = np.zeros((H, W), np.uint8); mask[:] = 255; mask[bw:H - bw, bw:W - bw] = 0
    rgb[:] = BLU
    seg = 92
    def blocks(horizontal, p0, length, off):
        n = length // seg + 2
        for i in range(n):
            a = p0 + i * seg - off; c = RED if i % 2 == 0 else BLU
            if horizontal:
                for yy in (0, H - bw): cv2.rectangle(rgb, (a, yy), (a + seg, yy + bw), c, -1)
            else:
                for xx in (0, W - bw): cv2.rectangle(rgb, (xx, a), (xx + bw, a + seg), c, -1)
    blocks(True, 0, W, 0); blocks(False, bw, H - 2 * bw, 0)
    rgb = pigment(rgb, 3, .10).astype(np.uint8)
    for i in range(0, W, seg):
        for yy in (bw // 2, H - bw // 2):
            if (i // seg) % 2 == 0:
                for k in range(-3, 4): cv2.circle(rgb, (i + seg // 2 + k * 11, yy), 2, (246, 240, 226), -1, cv2.LINE_AA)
            else:
                pts = np.array([(i + 8 + j * 10, yy + (7 if j % 2 else -7)) for j in range(8)], np.int32)
                cv2.polylines(rgb, [pts], False, (246, 240, 226), 2, cv2.LINE_AA)
            cv2.line(rgb, (i, yy - bw // 2), (i, yy + bw // 2), INK, 2)
    for i in range(bw, H - bw, seg):
        for xx in (bw // 2, W - bw // 2):
            if (i // seg) % 2 == 1:
                for k in range(-3, 4): cv2.circle(rgb, (xx, i + seg // 2 + k * 11), 2, (246, 240, 226), -1, cv2.LINE_AA)
            else:
                pts = np.array([(xx + (7 if j % 2 else -7), i + 8 + j * 10) for j in range(8)], np.int32)
                cv2.polylines(rgb, [pts], False, (246, 240, 226), 2, cv2.LINE_AA)
            cv2.line(rgb, (xx - bw // 2, i), (xx + bw // 2, i), INK, 2)
    gl = gold_leaf(W, H, 5, 14)
    for (x0, y0, x1, y1) in ((bw - 7, bw - 7, W - bw + 7, bw), (bw - 7, H - bw, W - bw + 7, H - bw + 7), (bw - 7, bw - 7, bw, H - bw + 7), (W - bw, bw - 7, W - bw + 7, H - bw + 7)):
        rgb[y0:y1, x0:x1] = gl[y0:y1, x0:x1]
    cv2.rectangle(rgb, (bw - 7, bw - 7), (W - bw + 7, H - bw + 7), INK, 2, cv2.LINE_AA)
    cv2.rectangle(rgb, (1, 1), (W - 2, H - 2), INK, 3, cv2.LINE_AA)
    for (cx, cy) in ((bw // 2 + 1, bw // 2 + 1), (W - bw // 2 - 2, bw // 2 + 1), (bw // 2 + 1, H - bw // 2 - 2), (W - bw // 2 - 2, H - bw // 2 - 2)):
        cv2.rectangle(rgb, (cx - bw // 2, cy - bw // 2), (cx + bw // 2, cy + bw // 2), BLU, -1)
        star8(rgb, cx, cy, 17); cv2.rectangle(rgb, (cx - bw // 2, cy - bw // 2), (cx + bw // 2, cy + bw // 2), INK, 2)
    out[..., :3] = rgb; out[..., 3] = 255 * ((mask > 0) | (np.zeros_like(mask) > 0)).astype(np.uint8)
    return out

def font(name, size): return ImageFont.truetype(FONT + name + '.ttf', size)

def plate(W, H, pw=1320, ph=170, y=868):
    """vellum banderole, fixed place and size; returns RGBA full-frame layer + (x0,y0,x1,y1)"""
    lay = np.zeros((H, W, 4), np.uint8); x0 = (W - pw) // 2; y0 = y
    vel = np.zeros((ph, pw, 3), np.float32) + np.array([239, 226, 196], np.float32)
    vel = pigment(vel, 17, .10)
    vel = hatch(vel, np.full((ph, pw), 255, np.uint8), 2, 6, (200, 176, 130), .28, 1, 3, 2, .4)
    vel = np.clip(vel, 0, 255).astype(np.uint8).copy()
    ribbon = np.zeros((H, W, 3), np.uint8); alpha = np.zeros((H, W), np.uint8)
    tail = 64
    # fold tails (darker) behind, then main body
    for sgn in (-1, 1):
        xa = x0 if sgn < 0 else x0 + pw
        pts = np.array([(xa, y0 + 22), (xa + sgn * tail, y0 + 22), (xa + sgn * (tail - 26), y0 + ph // 2 + 22), (xa + sgn * tail, y0 + ph + 22), (xa, y0 + ph + 22)], np.int32)
        cv2.fillPoly(ribbon, [pts], (206, 186, 142), cv2.LINE_AA); cv2.fillPoly(alpha, [pts], 255, cv2.LINE_AA)
        cv2.polylines(ribbon, [pts], True, INK, 3, cv2.LINE_AA)
        tri = np.array([(xa, y0 + ph), (xa, y0 + ph + 22), (xa + sgn * 0, y0 + ph + 22)], np.int32)
    ribbon[y0:y0 + ph, x0:x0 + pw] = vel; alpha[y0:y0 + ph, x0:x0 + pw] = 255
    cv2.rectangle(ribbon, (x0, y0), (x0 + pw, y0 + ph), INK, 3, cv2.LINE_AA)
    cv2.rectangle(ribbon, (x0 + 10, y0 + 10), (x0 + pw - 10, y0 + ph - 10), (150, 110, 60), 2, cv2.LINE_AA)
    for xx in (x0 + 10, x0 + pw - 10):
        for yy in (y0 + 10, y0 + ph - 10): star8(ribbon, xx, yy, 9)
    sh = cv2.GaussianBlur(alpha, (0, 0), 6)
    lay[..., :3] = ribbon; lay[..., 3] = alpha
    shadow = (sh.astype(np.float32) / 255 * .35)
    return lay, shadow, (x0, y0, x0 + pw, y0 + ph)

def caption_layer(W, H, box, l1, l2):
    x0, y0, x1, y1 = box; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f1, f2 = font('uncial', 58), font('fell-i', 42)
    cx = (x0 + x1) // 2
    b1 = d.textbbox((0, 0), l1, font=f1); b2 = d.textbbox((0, 0), l2, font=f2)
    tot = (b1[3] - b1[1]) + (b2[3] - b2[1]) + 22; ty = y0 + (y1 - y0 - tot) // 2 - b1[1]
    d.text((cx - (b1[2] - b1[0]) // 2, ty), l1, font=f1, fill=(52, 30, 20, 255))
    ty2 = ty + (b1[3] - b1[1]) + 22 + b1[1] - b2[1] + 4
    d.text((cx - (b2[2] - b2[0]) // 2, ty2), l2, font=f2, fill=(88, 54, 30, 255))
    return np.array(im)
