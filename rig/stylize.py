"""Подгонка чужих деталей (рук) под стиль рукописи:
чёрный контур -> коричневые чернила, кожа -> тёплая палитра тел, фактура пергамента и пятнистость красочного слоя."""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

INK = np.array([58, 38, 26.])
SKIN_LIGHT, SKIN_MID = np.array([243, 214, 182.]), np.array([214, 162, 122.])   # как у ног и шей на телах

def noise(h, w, seed, scales=((2, .55), (6, .3), (18, .15))):
    rng = np.random.default_rng(seed); n = np.zeros((h, w))
    for s, wgt in scales:
        g = rng.normal(size=(h // s + 2, w // s + 2))
        n += wgt * np.array(Image.fromarray(g.astype(np.float32)).resize((w, h), Image.BICUBIC))
    return (n - n.mean()) / (n.std() + 1e-6)

def stylize(im, seed=0, ink_lum=95):
    a = np.array(im.convert('RGBA')).astype(float); rgb, al = a[..., :3], a[..., 3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = rgb.mean(2); mx, mn = rgb.max(2), rgb.min(2); sat = (mx - mn) / (mx + 1e-6)
    ink = (lum < ink_lum) & (al > 0)
    skin = (r > g) & (g > b) & (r - b > 30) & ~ink
    cloth = ~ink & ~skin & (al > 0)
    out = rgb.copy()
    # контур: чернила, толщина как у тел — чуть утолщаем
    inkm = ndi.binary_dilation(ink, iterations=1) & (al > 0)
    k = np.clip((lum - 20) / 75, 0, 1)[..., None]
    out[inkm] = (INK * (1 - .35 * k[inkm]))
    # кожа: переносим светлоту на тёплую палитру
    t = np.clip((lum - 150) / 90, 0, 1)[..., None]
    sk = SKIN_MID * (1 - t) + SKIN_LIGHT * t
    out[skin & ~inkm] = sk[skin & ~inkm]
    # ткань: оставляем серой (её перекрашивает мастерская), но даём тёплый пергаментный оттенок
    c = cloth & ~inkm
    out[c] = out[c] * np.array([1.03, 1.0, .95])
    # фактура: мелкая пятнистость красочного слоя + зерно
    n = noise(*lum.shape, seed)
    tile = np.load(__file__.replace('stylize.py', 'fabric_tile.npy'))
    th, tw = tile.shape; rep = np.tile(tile, (lum.shape[0] // th + 1, lum.shape[1] // tw + 1))[:lum.shape[0], :lum.shape[1]]
    amt = np.where(skin, .05, .085)
    f = 1 + .035 * n + amt * rep          # фактура ткани с настоящих тел
    body = ~inkm & (al > 0)
    out[body] = out[body] * f[body][:, None]
    # лёгкая неровность края, как у вырезанных тел
    al2 = np.array(Image.fromarray(al.astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6))).astype(float)
    res = np.dstack([np.clip(out, 0, 255), al2]).astype(np.uint8)
    return Image.fromarray(res, 'RGBA')
