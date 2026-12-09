"""Нарезчик: лист наряда или лист кистей -> детали PNG + meta.json с точками суставов.

  python3 cut.py outfit SHEET.png OUTDIR
  python3 cut.py hands  SHEET.png OUTDIR

Точки суставов измеряются по самой детали (GPT ставит её не до пикселя),
а клетка шаблона говорит только, какая это деталь и где её искать."""
import sys, json, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from spec import *


def alpha_mask(a):
    """Прозрачный лист -> альфа; непрозрачный -> всё, что не почти-белое."""
    if (a[..., 3] < 128).mean() > 0.2:
        return a[..., 3] > 60
    m = a[..., :3].min(2) < 232
    return ndi.binary_fill_holes(ndi.binary_closing(m, iterations=2))


def piece(a, m, box, min_px=1500):
    """Все заметные куски внутри клетки (ноги могут быть двумя кусками)."""
    x0, y0, x1, y1 = [int(v) for v in box]
    sub = m[y0:y1, x0:x1].copy()
    lab, n = ndi.label(sub)
    if n == 0:
        return None
    sz = ndi.sum(sub, lab, range(1, n + 1))
    keep = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s >= min_px])
    if not keep.any():
        return None
    ys, xs = np.where(keep)
    bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    rgba = a[y0 + by0:y0 + by1, x0 + bx0:x0 + bx1].copy()
    k = keep[by0:by1, bx0:bx1]
    rgba[..., 3] = np.where(k, np.maximum(rgba[..., 3], 255 if (a[..., 3] < 128).mean() <= 0.2 else 0), 0)
    if (a[..., 3] < 128).mean() > 0.2:
        rgba[..., 3] = np.where(k, a[y0 + by0:y0 + by1, x0 + bx0:x0 + bx1, 3], 0)
    return rgba, k


def span_centre(row):
    xs = np.where(row)[0]
    return float((xs[0] + xs[-1]) / 2), float(xs[-1] - xs[0] + 1)


def ends(k, frac=.06):
    """Верхний и нижний сустав прямой вертикальной детали: центр торца,
    отступ на половину ширины, чтобы точка была в центре круглого конца."""
    h = k.shape[0]; n = max(2, int(h * frac))
    rows = np.where(k.any(1))[0]; t, b = rows[0], rows[-1]
    tx, tw = span_centre(k[t:t + n].any(0)); bx, bw = span_centre(k[b - n:b + 1].any(0))
    return {'top': [tx, t + tw / 2], 'bottom': [bx, b - bw / 2]}


def notch(k):
    """Вырез ворота: ямка верхнего края, край поднимается с обеих сторон."""
    h, w = k.shape
    top = np.where(k.any(0), k.argmax(0), h).astype(float)
    r = max(3, int(.45 * H)); best = (-1, None)
    for x in range(r, w - r):
        if top[x] >= h: continue
        L = top[x - r:x].min(); R = top[x + 1:x + r + 1].min()
        sc = top[x] - max(L, R)
        if sc > best[0]: best = (sc, x)
    sc, x = best
    if x is None or sc < .06 * H:
        cx, _ = span_centre(k[int(top.min()) + 2]); return [cx, float(top.min())]
    run = [i for i in range(x - r, x + r) if 0 <= i < w and top[i] >= top[x] - .04 * H]
    return [float(np.mean(run)), float(top[x])]


def outfit(sheet, out):
    a = np.array(Image.open(sheet).convert('RGBA')); m = alpha_mask(a); meta = {'H': H, 'parts': {}}
    for name, (x0, y0, x1, y1, _) in CELLS.items():
        r = piece(a, m, (x0, y0, x1, y1))
        if r is None:
            print('missing', name); continue
        rgba, k = r
        Image.fromarray(rgba).save(f'{out}/{name}.png')
        rows = np.where(k.any(1))[0]; t, b = rows[0], rows[-1]
        if name.startswith('robe'):
            wx, _ = span_centre(k[t:t + 4].any(0))
            p = {'waist': [wx, float(t)], 'ground': float(b)}
        elif name == 'torso':
            n = notch(k); wx, _ = span_centre(k[b - 3:b + 1].any(0)); w = k.shape[1]
            top = np.where(k.any(0), k.argmax(0), k.shape[0])
            fx, bx = int(w * .74), int(w * .30)
            p = {'neck': n, 'waist': [wx, float(b)],
                 'shoulderF': [float(fx), float(top[fx] + .16 * H)],
                 'shoulderB': [float(bx), float(top[bx] + .16 * H)]}
        else:
            p = ends(k)
        meta['parts'][name] = {'file': f'{name}.png', 'w': k.shape[1], 'h': k.shape[0], 'pivots': p}
    json.dump(meta, open(f'{out}/meta.json', 'w'), indent=1)
    return meta


def hands(sheet, out):
    a = np.array(Image.open(sheet).convert('RGBA')); m = alpha_mask(a); cw, ch = HAND_CELL
    meta = {'scale': HAND_SCALE, 'parts': {}}
    for i, n in enumerate(HANDS):
        x0, y0 = (i % 6) * cw, (i // 6) * (ch + 12)
        r = piece(a, m, (x0 + 4, y0 + 30, x0 + cw - 4, y0 + ch), 600)
        if r is None:
            print('missing hand', n); continue
        rgba, k = r
        Image.fromarray(rgba).save(f'{out}/hand_{n}.png')
        rows = np.where(k.any(1))[0]; wx, _ = span_centre(k[rows[0]:rows[0] + 4].any(0))
        meta['parts'][n] = {'file': f'hand_{n}.png', 'w': k.shape[1], 'h': k.shape[0], 'pivots': {'wrist': [wx, float(rows[0])]}}
    json.dump(meta, open(f'{out}/meta.json', 'w'), indent=1)
    return meta


if __name__ == '__main__':
    kind, sheet, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
    (outfit if kind == 'outfit' else hands)(sheet, out)
