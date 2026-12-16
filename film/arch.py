"""Via Sacra calendar arch: the month arch of a book of hours, painted for one day.
Vellum, gold leaf, lapis and pen ink from paper.py / tex.py; zodiac figures and props from the kit.

    python3 film/arch.py                      # today, now (Europe/Rome), -> arch.png
    python3 film/arch.py 2026-12-16 11 out.png
"""
import sys, os, math, datetime as dt
import numpy as np, cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import tex
from paper import vellum, treat, pen_path, pen_line, pen_circle, fbm

W, H = 2000, 1110
CX, CY = 1000, 1040
SS = 2
INK = (52, 34, 24); RED = (164, 40, 28); LAPIS = (30, 50, 128); WHITE = (246, 240, 224); OCHRE = (226, 190, 104)
RING = dict(out=960, rim=942, day=850, g1=838, name=776, g2=766, zod=578, g3=566, moon=498, g4=486)
MONTHS = ['Ianuarius', 'Februarius', 'Martius', 'Aprilis', 'Maius', 'Iunius', 'Iulius', 'Augustus', 'September', 'October', 'November', 'December']
SIGNS = ['Capricornus', 'Aquarius', 'Pisces', 'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpius', 'Sagittarius']
SIGN_START = [20, 19, 21, 20, 21, 21, 23, 23, 23, 23, 22, 22]
LIT = dict(violet=(92, 64, 130), rose=(196, 120, 142), white=(240, 228, 196), red=(164, 40, 28), green=(60, 104, 66))

# ---------------------------------------------------------------- the day's facts (same rules as the site's js/arch.js)
def easter(y):
    a, b, c = y % 19, y // 100, y % 100; d, e = b // 4, b % 4; f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30; i, k = c // 4, c % 4; l = (32 + 2 * e + 2 * i - h - k) % 7; m = (a + 11 * h + 22 * l) // 451
    return dt.date(y, (h + l - 7 * m + 114) // 31, (h + l - 7 * m + 114) % 31 + 1)

def colour(d):
    y = d.year; E = easter(y); ash = E - dt.timedelta(46); pent = E + dt.timedelta(49)
    x = dt.date(y, 12, 25); A = x - dt.timedelta(28 if x.isoweekday() == 7 else 21 + x.isoweekday())
    j6 = dt.date(y, 1, 6); bap = j6 + dt.timedelta((6 - j6.weekday()) % 7 or 7)
    sun = d.isoweekday() == 7
    if A <= d < x: return 'rose' if sun and (d - A).days // 7 == 2 else 'violet'
    if d >= x or d <= bap: return 'white'
    if ash <= d < E:
        if d == E - dt.timedelta(7) or d == E - dt.timedelta(2): return 'red'
        return 'rose' if sun and (d - ash).days // 7 == 3 else 'violet'
    if E <= d <= pent: return 'red' if d == pent else 'white'
    return 'green'

def moon_f(t):
    age = ((t - dt.datetime(2000, 1, 6, 18, 14)).total_seconds() / 86400) % 29.530588853
    return age / 29.530588853

# ---------------------------------------------------------------- geometry
def P(r, a): return (CX + r * math.cos(a), CY - r * math.sin(a))
def arcpts(r, a0=math.pi, a1=0, n=None):
    n = n or max(24, int(abs(a1 - a0) * r / 10)); return [P(r, a0 + (a1 - a0) * t / (n - 1)) for t in range(n)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
RAD = np.hypot(xx - CX, yy - CY); ABOVE = yy <= CY
def ring(r0, r1): return ((RAD >= r0) & (RAD < r1) & ABOVE)

def glyphs_on_arc(d, text, r, a_mid, font, fill, spacing=1.0, up=True):
    """write text along a circle, centred at angle a_mid, letters upright to the centre"""
    widths = [font.getlength(ch) for ch in text]; tot = sum(widths) * spacing
    a = a_mid + tot / 2 / (r * SS)
    for ch, w in zip(text, widths):
        aa = a - w * spacing / 2 / (r * SS)
        put_glyph(d, ch, P(r, aa), 90 - math.degrees(aa), font, fill)
        a -= w * spacing / (r * SS)

def put_glyph(d, ch, xy, rot, font, fill):
    im = d._image
    bb = font.getbbox(ch); gw, gh = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
    g = Image.new('RGBA', (int(gw), int(gh)), (0, 0, 0, 0)); ImageDraw.Draw(g).text((4 - bb[0], 4 - bb[1]), ch, font=font, fill=fill)
    g = g.rotate(-rot, resample=Image.BICUBIC, expand=True)
    x, y = xy[0] * SS - g.width / 2, xy[1] * SS - g.height / 2
    im.alpha_composite(g, (int(x), int(y)))

def moon_poly(cx, cy, r, f, n=40):
    """lit part of the moon as a polygon (screen coords)"""
    k = (1 - math.cos(2 * math.pi * f)) / 2; wax = f < .5; s = 1 if wax else -1
    edge = [(cx + s * r * math.sin(t), cy - r * math.cos(t)) for t in np.linspace(0, math.pi, n)]
    term = [(cx + s * r * (1 - 2 * k) * math.sin(t), cy + r * math.cos(t)) for t in np.linspace(0, math.pi, n)]
    return edge + term

# ---------------------------------------------------------------- painting
def paint(day, hour=11.0, seed=4):
    rng = np.random.default_rng(seed)
    t = dt.datetime(day.year, day.month, day.day, int(hour), int(hour % 1 * 60))
    m = day.month - 1; n = (dt.date(day.year + (m == 11), m % 12 + 2 if m < 11 else 1, 1) - dt.timedelta(1)).day
    ang = lambda i: math.pi - (i - .5) / n * math.pi
    lit = LIT[colour(day)]

    # grounds ---------------------------------------------------------------
    bg = vellum(W, H, seed).astype(np.float32)
    paper = bg / 226.
    lap = np.zeros((H, W, 3), np.float32)
    rr = np.clip(RAD / RING['out'], 0, 1)[..., None]
    lap[:] = (1 - rr) * np.array([44, 66, 150], np.float32) + rr * np.array([24, 38, 112], np.float32)
    lap = tex.pigment(lap, seed, .18)
    full = np.full((H, W), 255, np.uint8)
    lap = tex.hatch(lap, full, 0, 7, (86, 112, 196), .28, 1, seed, 3.0, .25)
    top = (ring(RING['zod'], RING['g2']) * 255).astype(np.uint8)
    lap = tex.hatch(lap, top, 62, 10, (12, 20, 70), .22, 1, seed + 5, 1.5, .3)
    lap = lap * (.86 + .14 * paper)
    gold = cv2.GaussianBlur(tex.gold_leaf(W, H, seed, 64), (0, 0), 1.4).astype(np.float32)
    gold *= (.9 + .2 * fbm(H, W, [160, 40, 8], rng))[..., None]
    burn = (.86 + .3 * np.clip(1 - np.hypot(xx - CX * .7, yy - 200) / 1500, 0, 1))[..., None]   # light from the top left
    gold = np.clip(gold * burn, 0, 255)

    img = bg.copy()
    M_lap = ring(RING['zod'], RING['g2']) | (RAD < RING['g4']) & ABOVE
    M_gold = ring(RING['rim'], RING['out']) | ring(RING['day'] - 12, RING['day']) | ring(RING['g2'], RING['name']) | ring(RING['g3'], RING['zod']) | ring(RING['g4'], RING['moon'])
    M_gold |= (yy >= CY) & (yy < CY + 26) & (xx > CX - RING['out'] - 6) & (xx < CX + RING['out'] + 6)
    # today: a disc of the day's colour on the day ring, rimmed in gold
    tx, ty = P((RING['day'] + RING['rim']) / 2, ang(day.day))
    disc = np.hypot(xx - tx, yy - ty)
    M_gold |= disc < 44
    M_today = disc < 35
    # the sun (by day) or the moon (by night) on the inner sky
    daytime = 6 <= hour < 18
    a = math.pi - ((hour - 6) / 12 if daytime else ((hour + 6) % 24) / 12) * math.pi
    a = min(math.pi - .3, max(.3, a)); sx, sy = P(372, a)
    sd = np.hypot(xx - sx, yy - sy)
    if daytime: M_gold |= sd < 50
    def put(mask, src):
        nonlocal img; img = np.where(mask[..., None], src, img)
    put(M_lap, lap); put(M_gold, gold)
    tcol = np.array(lit, np.float32)[None, None] * np.ones((H, W, 1), np.float32)
    tcol = tex.pigment(tcol, seed + 7, .16) * (.9 + .1 * paper)
    put(M_today, tcol)
    if daytime:
        sg = np.clip(1 - sd / 50, 0, 1)[..., None]
        sun = np.array([200, 150, 58], np.float32) * (.8 + .45 * sg) + np.array([40, 30, 0], np.float32) * sg
        sun = tex.pigment(sun, seed + 3, .12)
        put(sd < 50, sun)
    img = np.clip(img, 0, 255).astype(np.uint8)

    # stars and white-lead triads on the lapis ----------------------------------
    r = np.random.default_rng(seed + 9)
    for _ in range(170):
        inner = r.random() < .42
        rad = (40 + (RING['g4'] - 70) * math.sqrt(r.random())) if inner else r.uniform(RING['zod'] + 16, RING['g2'] - 16)
        aa = r.uniform(.05, math.pi - .05); x, y = P(rad, aa)
        if y > CY - 30 or (daytime and math.hypot(x - sx, y - sy) < 125): continue
        if r.random() < .35: tex.star8(img, x, y, r.uniform(7, 13))
        else: cv2.circle(img, (int(x), int(y)), int(r.integers(2, 4)), tex.GOLD, -1, cv2.LINE_AA)
    for _ in range(16):
        rad = r.uniform(RING['zod'] + 20, RING['g2'] - 20); x, y = P(rad, r.uniform(.1, math.pi - .1))
        if y > CY - 30: continue
        for dx, dy in ((0, 0), (7, 3), (3, 7)): cv2.circle(img, (int(x) + dx, int(y) + dy), 2, (236, 240, 255), -1, cv2.LINE_AA)

    # the heavenly city on clouds at the foot of the inner sky ------------------
    city = Image.open(os.path.join(ROOT, 'kit/props/heaven/heavenly-city.png')).convert('RGBA')
    cw = 430; city = city.resize((cw, int(city.height * cw / city.width)), Image.LANCZOS)
    cimg = Image.fromarray(img).convert('RGBA'); cimg.alpha_composite(city, (int(CX - cw / 2), int(CY - city.height + 6)))
    # zodiac figures: the sign the month opens in (left) and the one it turns to (right)
    for side, sign in ((-1, SIGNS[m]), (1, SIGNS[(m + 1) % 12])):
        fig = zodiac_figure(sign)
        if fig is None: continue
        if side > 0 and sign not in FACE_LEFT: fig = fig.transpose(Image.FLIP_LEFT_RIGHT)
        if side < 0 and sign in FACE_LEFT: fig = fig.transpose(Image.FLIP_LEFT_RIGHT)
        tall = fig.height > fig.width * 1.2
        fh = 330 if tall else 190
        sc = min(fh / fig.height, (175 if tall else 200) / fig.width)
        fig = fig.resize((int(fig.width * sc), int(fig.height * sc)), Image.LANCZOS)
        aa = math.pi * (.5 + side * (-.385 if tall else -.36) * -1) if False else (math.pi * (.885 if side < 0 else .115) if tall else math.pi * (.83 if side < 0 else .17))
        fx, fy = P((RING['zod'] + RING['g2']) / 2, aa)
        cimg.alpha_composite(fig, (int(fx - fig.width / 2), int(fy - fig.height / 2)))
    img = np.array(cimg.convert('RGB'))

    # pen work at 2x ----------------------------------------------------------
    lay = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    S = lambda pts: [(x * SS, y * SS) for x, y in pts]
    ink = INK + (255,)
    for key in ('out', 'rim', 'day', 'g1', 'name', 'g2', 'zod', 'g3', 'moon', 'g4'):
        pen_path(d, S(arcpts(RING[key])), (4.2 if key in ('out', 'g4') else 3) * SS, ink, rng, taper=.02)
    for r_ in (RING['day'] + 6, RING['rim'] - 6, RING['name'] + 5, RING['g1'] - 5, RING['moon'] + 5, RING['g3'] - 5):
        pen_path(d, S(arcpts(r_)), 1.3 * SS, (RED[0], RED[1], RED[2], 190), rng, taper=.02)
    for yb in (CY, CY + 26):
        pen_line(d, ((CX - RING['out'] - 6) * SS, yb * SS), ((CX + RING['out'] + 6) * SS, yb * SS), 3.4 * SS, ink, rng, taper=.02)
    # day ring: rules between days, numbers in red and blue ink
    fnum = tex.font('fell', 40 * SS); fnow = tex.font('fell', 46 * SS)
    for i in range(1, n + 1):
        if i > 1: pen_line(d, [v * SS for v in P(RING['day'], ang(i - .5))], [v * SS for v in P(RING['rim'], ang(i - .5))], 1.6 * SS, (120, 88, 50, 200), rng, taper=.1)
        a_ = ang(i); pos = P((RING['day'] + RING['rim']) / 2 + 2, a_)
        if i == day.day:
            pen_circle(d, tx * SS, ty * SS, 44 * SS, 3 * SS, ink, rng); pen_circle(d, tx * SS, ty * SS, 35 * SS, 2.2 * SS, ink, rng)
            put_glyph(d, str(i), pos, 90 - math.degrees(a_), fnow, (WHITE if sum(lit) < 420 else INK) + (255,))
        else:
            put_glyph(d, str(i), pos, 90 - math.degrees(a_), fnum, (RED if i % 2 else LAPIS) + (255,))
    # name band: the month and the two signs, in rubric
    fu = tex.font('uncial', 34 * SS)
    rn = (RING['g1'] + RING['name']) / 2 - 2
    glyphs_on_arc(d, 'Mensis ' + MONTHS[m], rn, math.pi / 2, fu, RED + (255,), 1.05)
    glyphs_on_arc(d, SIGNS[m], rn, math.pi * .80, fu, LAPIS + (255,), 1.08)
    glyphs_on_arc(d, SIGNS[(m + 1) % 12], rn, math.pi * .20, fu, LAPIS + (255,), 1.08)
    for a_ in (math.pi * .66, math.pi * .34):    # small gold-and-red stops between the words
        x, y = P(rn, a_)
        for dx_, dy_ in ((0, -9), (-8, 5), (8, 5)): d.ellipse(((x + dx_ - 4) * SS, (y + dy_ - 4) * SS, (x + dx_ + 4) * SS, (y + dy_ + 4) * SS), fill=RED + (255,))
    # where the sun enters the next sign
    cut = ang(SIGN_START[m] - .5)
    for off in (-.006, .006):
        pen_line(d, [v * SS for v in P(RING['zod'], cut + off)], [v * SS for v in P(RING['g2'], cut + off)], 3 * SS, OCHRE + (255,), rng, taper=.02)
    for k in range(1, 6):
        x, y = P(RING['zod'] + (RING['g2'] - RING['zod']) * k / 6, cut); d.ellipse(((x - 4) * SS, (y - 4) * SS, (x + 4) * SS, (y + 4) * SS), fill=RED + (255,))
    # moon ring: tonight's moon for every day of the month
    for i in range(1, n + 1):
        cx_, cy_ = P((RING['moon'] + RING['g3']) / 2, ang(i)); rm = 17
        d.ellipse(((cx_ - rm) * SS, (cy_ - rm) * SS, (cx_ + rm) * SS, (cy_ + rm) * SS), fill=LAPIS + (255,))
        f = moon_f(dt.datetime(day.year, day.month, i, 21))
        if .03 < f < .97: d.polygon(S(moon_poly(cx_, cy_, rm - 1, f)), fill=OCHRE + (255,))
        pen_circle(d, cx_ * SS, cy_ * SS, rm * SS, 1.8 * SS, ink, rng)
        if i == day.day: pen_circle(d, cx_ * SS, cy_ * SS, (rm + 8) * SS, 3 * SS, RED + (255,), rng)
    # the sun: gold disc, straight and flaming rays; or tonight's moon
    if daytime:
        for k in range(32):
            q = k / 32 * 2 * math.pi
            if k % 2 == 0:
                pts = [(sx + (54 + u) * math.cos(q), sy + (54 + u) * math.sin(q)) for u in np.linspace(0, 52, 12)]
                pen_path(d, S(pts), 8 * SS, OCHRE + (255,), rng, taper=.5)
            else:
                pts = [(sx + (54 + u) * math.cos(q) + 5 * math.sin(u / 6) * -math.sin(q), sy + (54 + u) * math.sin(q) + 5 * math.sin(u / 6) * math.cos(q)) for u in np.linspace(0, 38, 14)]
                pen_path(d, S(pts), 3.2 * SS, (240, 210, 130, 255), rng, taper=.5)
        pen_circle(d, sx * SS, sy * SS, 50 * SS, 3.2 * SS, ink, rng)
        for k in range(28):                                   # punched dots, as goldsmiths tooled the leaf
            q = k / 28 * 2 * math.pi; px_, py_ = sx + 40 * math.cos(q), sy + 40 * math.sin(q)
            d.ellipse(((px_ - 2.2) * SS, (py_ - 2.2) * SS, (px_ + 2.2) * SS, (py_ + 2.2) * SS), fill=(120, 76, 24, 230))
        for k in range(12):
            q = k / 12 * 2 * math.pi; px_, py_ = sx + 22 * math.cos(q), sy + 22 * math.sin(q)
            d.ellipse(((px_ - 2) * SS, (py_ - 2) * SS, (px_ + 2) * SS, (py_ + 2) * SS), fill=(120, 76, 24, 230))
    else:
        rm = 54; d.ellipse(((sx - rm) * SS, (sy - rm) * SS, (sx + rm) * SS, (sy + rm) * SS), fill=(20, 32, 96, 255))
        f = moon_f(t)
        if .03 < f < .97: d.polygon(S(moon_poly(sx, sy, rm - 2, f)), fill=(236, 222, 170, 255))
        pen_circle(d, sx * SS, sy * SS, rm * SS, 3 * SS, ink, rng)
    # spandrels: pen flourishing in red and blue, the scribe's filigree

    ov = treat(np.array(lay), seed)
    ov = cv2.resize(ov, (W, H), interpolation=cv2.INTER_AREA)
    a = ov[..., 3:4].astype(np.float32) / 255
    out = img.astype(np.float32) * (1 - a) + ov[..., :3].astype(np.float32) * (.82 + .18 * paper) * a
    # outside the arch the page stays bare vellum; soften the outer edge into it
    out = np.clip(out, 0, 255).astype(np.uint8)
    inside = ((RAD < RING['out'] + 12) & (yy < CY + 40)) | ((yy >= CY - 2) & (yy < CY + 40) & (np.abs(xx - CX) < RING['out'] + 12))
    al = cv2.GaussianBlur(inside.astype(np.float32), (0, 0), 1.2)
    return np.dstack([out, (al * 255).astype(np.uint8)])[:CY + 40]

FACE_LEFT = set()   # signs whose kit figure faces left as drawn

def zodiac_figure(sign):
    """the kit's own pictures for the signs we have; others fall back to nothing for now"""
    if sign == 'Capricornus':
        return Image.open(os.path.join(ROOT, 'kit/props/animals/goat-white.png')).convert('RGBA')
    if sign == 'Aries':
        return Image.open(os.path.join(ROOT, 'kit/props/animals/ram.png')).convert('RGBA')
    if sign == 'Taurus':
        return Image.open(os.path.join(ROOT, 'kit/props/animals/bull-curled-horns.png')).convert('RGBA')
    if sign == 'Leo':
        return Image.open(os.path.join(ROOT, 'kit/props/animals/lion.png')).convert('RGBA')
    if sign == 'Scorpius':
        return Image.open(os.path.join(ROOT, 'kit/props/birds-beasts/scorpion.png')).convert('RGBA')
    if sign == 'Pisces':
        return Image.open(os.path.join(ROOT, 'kit/props/birds-beasts/fish.png')).convert('RGBA')
    if sign == 'Sagittarius':
        return archer()
    return None

def archer():
    from assemble import Kit
    import random
    k = Kit(); h, b = 'm-young-10', 's1-07'
    arms = k.random_arms(b, random.Random(0))
    pr = k.auto_props(h, b, {'F': 'weapons-tools/bow'}, arms)
    for q in pr: q['s'] = q.get('s', 1) * 2.3
    im = k.render(h, b, arms=arms, props=pr, seed=0)
    a = np.array(im).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3]
    sat = rgb.max(-1) - rgb.min(-1); lum = rgb.mean(-1)
    grey = (sat < 26) & (lum > 70) & (lum < 225) & (al > 0)          # the kit's untinted hand: give it skin
    skin = np.array([226, 182, 150], np.float32) * (lum[..., None] / 190)
    rgb[grey] = np.clip(skin[grey], 0, 255)
    return Image.fromarray(np.dstack([rgb, al]).astype(np.uint8)).crop(im.getbbox())

def flourish(d, rng, side):
    """filigree in the corner above the arch: tendrils that end in small spirals, red over blue"""
    x0 = CX + side * (RING['out'] + 10); ys = CY - RING['out'] - 40
    for k in range(5):
        col = (RED if k % 2 else LAPIS) + (255,)
        a0 = rng.uniform(.25, 1.2)
        pts = []
        sx = CX + side * rng.uniform(520, 930); sy = rng.uniform(40, 240)
        for u in np.linspace(0, 1, 40):
            rr = 120 * (1 - u) + 10
            pts.append((sx + side * (u * 160 + rr * .3 * math.cos(u * 9 + a0)), sy + u * 40 + rr * .3 * math.sin(u * 9 + a0)))
        if all(math.hypot(x - CX, y - CY) > RING['out'] + 14 for x, y in pts):
            pen_path(d, [(x * SS, y * SS) for x, y in pts], 2.2 * SS, col, rng, taper=.4)
            ex, ey = pts[-1]; d.ellipse(((ex - 5) * SS, (ey - 5) * SS, (ex + 5) * SS, (ey + 5) * SS), fill=col)

if __name__ == '__main__':
    a = sys.argv[1:]
    now = dt.datetime.now()
    day = dt.date.fromisoformat(a[0]) if a else now.date()
    hour = float(a[1]) if len(a) > 1 else now.hour + now.minute / 60
    out = a[2] if len(a) > 2 else 'arch.png'
    Image.fromarray(paint(day, hour)).save(out)
    print(out)
