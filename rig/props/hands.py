"""Находит точку кисти на каждой руке (workshop/arms/*.webp) и пишет её в workshop/arms.json как "hand": [x, y] в пикселях картинки руки.
Кисть = кожа, самая дальняя от плеча (плечо: 0.28 ширины, верхний край). Для голых и коротких рукавов кожа идёт по всему предплечью,
поэтому берём только самые дальние 7%."""
import json, os
import numpy as np
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
A = json.load(open(f'{R}/workshop/arms.json'))
for k in A:
    a = np.array(Image.open(f'{R}/workshop/arms/{k}.webp').convert('RGBA')).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    skin = (r > g) & (g > b) & (r - b > 48) & (r > 150) & (al > 200)
    ys, xs = np.where(skin); w = a.shape[1]
    d = np.hypot(xs - .28 * w, ys)
    p = 93 if k.split('-')[1] in ('bare', 'short') else 80
    sel = d >= np.percentile(d, p)
    A[k]['hand'] = [round(float(xs[sel].mean()), 1), round(float(ys[sel].mean()), 1)]
json.dump(A, open(f'{R}/workshop/arms.json', 'w'), indent=0)
print('hands', len(A))
