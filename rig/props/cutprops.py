import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

def is_alpha(a): return (a[...,3] < 128).mean() > 0.2

def mask(a):
    if is_alpha(a):
        return a[...,3] > 40
    rgb = a[...,:3].astype(int)
    sat = rgb.max(2) - rgb.min(2)
    m = (rgb.min(2) < 205) | (sat > 25)
    m = ndi.binary_closing(m, iterations=2)
    holes = ndi.binary_fill_holes(m) & ~m
    lab, n = ndi.label(holes)
    if n:
        sz = ndi.sum(holes, lab, range(1, n+1))
        m |= np.isin(lab, [i+1 for i, v in enumerate(sz) if v < 600])
    return ndi.binary_opening(m, iterations=2)

def row_bands(m):
    prof = m.sum(1) > 2
    bands, inside = [], False
    for y, v in enumerate(prof):
        if v and not inside: s = y; inside = True
        if not v and inside:
            bands.append([s, y]); inside = False
    if inside: bands.append([s, len(prof)])
    bands = [b for b in bands if b[1]-b[0] > 12]
    # merge bands separated by tiny gaps (spray drops, halos)
    out = [bands[0]]
    for b in bands[1:]:
        if b[0] - out[-1][1] < 10 or (b[1]-b[0]) < 40: out[-1][1] = b[1]
        else: out.append(b)
    return out

def cut(path, expect=None, strict=False, merges=None):
    a = np.array(Image.open(path).convert('RGBA'))
    m = mask(a)
    rows = []
    for y0, y1 in [(0, m.shape[0])]:
        sub = m[y0:y1]
        if strict:
            core = ndi.binary_erosion(a[...,3] > 220, iterations=3) if is_alpha(a) else ndi.binary_erosion(sub, iterations=3)
            lab, n = ndi.label(core)
            # grow labels back into the full mask
            dist, (iy, ix) = ndi.distance_transform_edt(lab == 0, return_indices=True)
            lab = np.where(sub & (dist < 12), lab[iy, ix], 0)
        else:
            lab, n = ndi.label(ndi.binary_dilation(sub, iterations=1))
            lab = lab * sub
        objs = ndi.find_objects(lab)
        sz = ndi.sum(sub, lab, range(1, n+1))
        big = [i for i in range(n) if sz[i] > 1800]
        groups = {i: [i] for i in big}
        for i in range(n):
            if i in groups or objs[i] is None or sz[i] < 15: continue
            cy = (objs[i][0].start+objs[i][0].stop)/2; cx = (objs[i][1].start+objs[i][1].stop)/2
            def d(j):
                o = objs[j]; dx = max(o[1].start-cx, 0, cx-o[1].stop); dy = max(o[0].start-cy, 0, cy-o[0].stop)
                return dx*dx+dy*dy
            groups[min(big, key=d)].append(i)
        items = []
        for g, members in groups.items():
            k = np.isin(lab, [i+1 for i in members])
            ys, xs = np.where(k)
            by0, by1, bx0, bx1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1
            items.append(((by0+by1)/2+y0, (bx0+bx1)/2, by1-by0, (bx0, by0, bx1, by1), k))
    items.sort(key=lambda t: t[0])
    mh = np.median([t[2] for t in items])
    rows, cur = [], [items[0]]
    for t in items[1:]:
        if t[0] - cur[-1][0] > 0.3*mh: rows.append(cur); cur = [t]
        else: cur.append(t)
    rows.append(cur)
    out = []
    for ri, r in enumerate(rows):
        r = sorted(r, key=lambda t: t[1])
        groups = [[t] for t in r]
        for i in sorted((merges or {}).get(ri, []), reverse=True):
            groups[i] += groups.pop(i+1)
        want = expect[ri] if expect and ri < len(expect) else len(groups)
        while len(groups) > want:
            gaps = [min(b[3][0] for b in groups[i+1]) - max(b[3][2] for b in groups[i]) for i in range(len(groups)-1)]
            i = int(np.argmin(gaps)); groups[i] += groups.pop(i+1)
        imgs = []
        for g in groups:
            k = np.zeros(m.shape, bool)
            for t in g: k |= t[4]
            ys, xs = np.where(k); y0_, y1_, x0_, x1_ = ys.min(), ys.max()+1, xs.min(), xs.max()+1
            rgba = a[y0_:y1_, x0_:x1_].copy(); kk = k[y0_:y1_, x0_:x1_]
            if is_alpha(a): rgba[...,3] = np.where(kk, rgba[...,3], 0)
            else:
                kk = ndi.binary_erosion(kk, iterations=1)
                rgba[...,3] = (ndi.gaussian_filter(kk.astype(float), .7)*255).astype(np.uint8)
            imgs.append(rgba)
        out.append(imgs)
    return out

if __name__ == '__main__':
    print(sys.argv[1].split('/')[-1], [len(r) for r in cut(sys.argv[1])])
