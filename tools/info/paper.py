"""Materials for the info style: vellum sheet, pen-ink treatment, mineral pigment. All uint8 / OpenCV."""
import math, numpy as np, cv2

def _noise(h, w, cell, rng):
    n = rng.random((h // cell + 3, w // cell + 3)).astype(np.float32)
    return cv2.resize(n, (w + 3 * cell, h + 3 * cell), interpolation=cv2.INTER_CUBIC)[cell:cell + h, cell:cell + w]

def fbm(h, w, cells, rng, pers=.55):
    out = np.zeros((h, w), np.float32); a = 1; t = 0
    for c in cells: out += a * _noise(h, w, c, rng); t += a; a *= pers
    out /= t; return (out - out.min()) / (out.max() - out.min() + 1e-6)

def vellum(w, h, seed=0):
    """calf vellum: warm cream, large mottling, hair-follicle specks, fibres, cockling light, darker edges"""
    rng = np.random.default_rng(seed)
    base = np.array([228, 213, 180], np.float32)
    mott = fbm(h, w, [420, 200, 90], rng)                       # large uneven tone
    warm = fbm(h, w, [600, 260], rng)                           # patches toward ochre
    col = base[None, None] * (.90 + .14 * mott)[..., None]
    col = col * (1 - .10 * warm[..., None]) + np.array([196, 160, 104], np.float32) * (.10 * warm[..., None])
    # cockling: relief lit from top-left
    hgt = fbm(h, w, [300, 140, 60], rng)
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=5)
    lit = -(gx + gy); lit = lit / (np.abs(lit).max() + 1e-6)
    col *= (1 + .06 * lit)[..., None]
    # fibres: short thin strokes, mostly lighter, some darker, then softened
    fib = np.zeros((h, w), np.float32)
    n = int(w * h / 90)
    xs, ys = rng.integers(0, w, n), rng.integers(0, h, n)
    ang = rng.normal(.35, .6, n); ln = rng.uniform(6, 26, n); v = rng.choice([-1., 1.], n, p=[.35, .65]) * rng.uniform(.3, 1, n)
    for x, y, a, l, s in zip(xs, ys, ang, ln, v):
        cv2.line(fib, (int(x), int(y)), (int(x + l * math.cos(a)), int(y + l * math.sin(a))), float(s), 1, cv2.LINE_AA)
    fib = cv2.GaussianBlur(fib, (0, 0), .7)
    col *= (1 + .085 * fib)[..., None]
    # follicle specks and a few tiny dark flecks
    sp = np.zeros((h, w), np.float32); k = int(w * h / 1400)
    for x, y, r in zip(rng.integers(0, w, k), rng.integers(0, h, k), rng.uniform(.6, 1.6, k)):
        cv2.circle(sp, (int(x), int(y)), max(1, int(round(r))), float(rng.uniform(.3, 1)), -1, cv2.LINE_AA)
    sp = cv2.GaussianBlur(sp, (0, 0), .8)
    col *= (1 - .18 * sp)[..., None]
    # fine grain
    tooth = fbm(h, w, [10, 5, 2], rng, .6)                      # paper tooth: fine relief, lit
    tx = cv2.Sobel(tooth, cv2.CV_32F, 1, 0, ksize=3) + cv2.Sobel(tooth, cv2.CV_32F, 0, 1, ksize=3)
    col *= (1 - .16 * tx / (np.abs(tx).max() + 1e-6))[..., None]
    col *= (.955 + .09 * rng.random((h, w)).astype(np.float32))[..., None]
    # faint stains (tide lines)
    st = fbm(h, w, [500, 220], rng); ring = np.exp(-((st - .62) / .015) ** 2) * (st > .5)
    col *= (1 - .05 * ring)[..., None]
    return np.clip(col, 0, 255).astype(np.uint8)

def edge_darken(img, amt=.22, width=.18):
    h, w = img.shape[:2]
    y = np.minimum(np.arange(h), np.arange(h)[::-1]) / (h * width); x = np.minimum(np.arange(w), np.arange(w)[::-1]) / (w * width)
    m = np.clip(np.minimum(y[:, None], x[None, :]), 0, 1); m = 1 - amt * (1 - m) ** 2
    out = img.astype(np.float32) * m[..., None]
    out = out * (1 - .5 * (1 - m)[..., None]) + np.array([150, 112, 64], np.float32) * (.5 * (1 - m)[..., None])
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- ink and paint on a layer (RGBA uint8, supersampled)
def roughen(rgba, rng, amp=1.6, cell=10):
    """wobbly pen edge: tiny displacement + jagged alpha threshold"""
    h, w = rgba.shape[:2]
    dx = (_noise(h, w, cell, rng) - .5) * 2 * amp; dy = (_noise(h, w, cell, rng) - .5) * 2 * amp
    mx, my = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    out = cv2.remap(rgba, mx + dx, my + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = out[..., 3].astype(np.float32) / 255
    j = _noise(h, w, 3, rng)                                     # ragged fibre bleed on the edge
    a = np.clip((a - .5 + .28 * (j - .5)) * 3 + .5, 0, 1) * (a > .02)
    out[..., 3] = (a * 255).astype(np.uint8)
    return out

def ink(rgba, rng):
    """iron-gall ink: uneven density, darker pooled rim, slightly transparent body"""
    a = rgba[..., 3].astype(np.float32) / 255
    h, w = a.shape
    inner = cv2.erode((a > .5).astype(np.uint8), np.ones((5, 5), np.uint8))
    rim = ((a > .5) & (inner == 0)).astype(np.float32); rim = cv2.GaussianBlur(rim, (0, 0), 1.2)
    dens = .78 + .22 * fbm(h, w, [60, 14, 4], rng)
    rgb = rgba[..., :3].astype(np.float32) * (1 - .25 * rim[..., None]) * (1.08 - .12 * dens[..., None])
    a = a * np.clip(dens + .25 * rim, 0, 1)
    return np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8)

def pigment(rgba, rng, mask):
    """mineral paint (lapis, vermilion, gold-ochre): coarse grains, pooled darker edges, worn lighter spots"""
    h, w = mask.shape
    m = mask.astype(np.float32)
    grains = .5 * _noise(h, w, 3, rng) + .3 * _noise(h, w, 8, rng) + .2 * _noise(h, w, 40, rng)
    sharp = (rng.random((h, w)) < .03).astype(np.float32); sharp = cv2.GaussianBlur(sharp, (0, 0), 1.0) * 6
    edge = m - cv2.GaussianBlur(cv2.erode(m, np.ones((9, 9), np.uint8)), (0, 0), 4)
    wear = np.clip((fbm(h, w, [30, 10, 4], rng) - .8) * 6, 0, 1)
    k = (.78 + .38 * grains - .12 * sharp - .25 * np.clip(edge, 0, 1))[..., None]
    rgb = rgba[..., :3].astype(np.float32)
    out = rgb * k
    out = out * (1 - .35 * wear[..., None]) + np.array([214, 198, 168], np.float32) * (.35 * wear[..., None])
    res = rgba.copy(); sel = m > 0
    res[..., :3][sel] = np.clip(out, 0, 255).astype(np.uint8)[sel]
    a = rgba[..., 3].astype(np.float32) * np.where(sel, .92 + .08 * grains, 1)
    res[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
    return res

def treat(rgba, seed=0):
    """full treatment for one supersampled layer: rough edge, paint where saturated, ink elsewhere"""
    rng = np.random.default_rng(seed)
    r = roughen(rgba, rng)
    c = r[..., :3].astype(np.int16)
    sat = (c.max(-1) - c.min(-1)) > 70
    paint = sat & (r[..., 3] > 0)
    out = ink(r, rng)
    big = cv2.morphologyEx(paint.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)).astype(bool)   # big fills only
    if big.any(): out = pigment(out, rng, big)
    return out

# ---------------------------------------------------------------- pen strokes with pressure (draw into a PIL ImageDraw at any scale)
def pen_path(d, pts, w, col, rng, taper=.35):
    """polyline drawn as a ribbon: width swells in the middle, thin at both ends, slight hand wobble"""
    pts = np.array(pts, np.float32); n = len(pts)
    if n < 2: return
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; L = seg[-1] + 1e-6
    wob = np.cumsum(rng.normal(0, .25, n)); wob -= np.linspace(wob[0], wob[-1], n)
    left, right = [], []
    for i in range(n):
        a = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]; a /= np.hypot(*a) + 1e-6; nrm = np.array([-a[1], a[0]])
        u = seg[i] / L; prof = min(1, min(u, 1 - u) / taper + .25) * (1 + .12 * math.sin(u * 9 + rng.random()))
        c = pts[i] + nrm * wob[i]
        left.append(tuple(c + nrm * w * prof / 2)); right.append(tuple(c - nrm * w * prof / 2))
    d.polygon(left + right[::-1], fill=col)

def pen_line(d, p0, p1, w, col, rng, **k):
    n = max(8, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 12))
    pen_path(d, [(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t) for t in np.linspace(0, 1, n)], w, col, rng, **k)

def pen_circle(d, cx, cy, r, w, col, rng):
    """drawn in one stroke, a little out of round, ends overlap"""
    a0 = rng.uniform(0, 6.28); n = 140; ov = .12
    pts = [(cx + r * (1 + .012 * math.sin(3 * t + a0)) * math.cos(t), cy + r * (1 + .012 * math.sin(3 * t + a0)) * math.sin(t))
           for t in np.linspace(a0, a0 + 2 * math.pi + ov, n)]
    pen_path(d, pts, w, col, rng, taper=.08)
