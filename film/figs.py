"""Kit figures for the calendar arch, built with the engine's learned prop placement."""
import os, sys, random
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
_kit = None
def kit():
    global _kit
    if _kit is None:
        from assemble import Kit; _kit = Kit()
    return _kit

def skin_hands(im):
    """the kit's left hands come untinted: give them skin"""
    a = np.array(im).astype(np.float32); rgb, al = a[..., :3], a[..., 3]
    sat = rgb.max(-1) - rgb.min(-1); lum = rgb.mean(-1)
    grey = (sat < 26) & (lum > 70) & (lum < 225) & (al > 0)
    # only greys that touch skin-coloured pixels count as hands: chain mail, white robes and grey hair stay
    import cv2
    skin = ((rgb[..., 0] > rgb[..., 2] + 30) & (rgb[..., 0] > 150) & (al > 0)).astype(np.uint8)
    n, lab = cv2.connectedComponents(grey.astype(np.uint8))
    near = cv2.dilate(skin, np.ones((9, 9), np.uint8)) > 0
    keep = np.zeros_like(grey)
    for i in range(1, n):
        m = lab == i
        if m.sum() < 6000 and (m & near).any(): keep |= m
    tone = np.array([226, 182, 150], np.float32) * (lum[..., None] / 190)
    rgb[keep] = np.clip(tone[keep], 0, 255)
    return Image.fromarray(np.dstack([rgb, al]).astype(np.uint8))

def figure(spec, seed=1):
    if 'prop' in spec:
        im = Image.open(os.path.join(ROOT, 'kit/props', spec['prop'] + '.png')).convert('RGBA')
        return im.crop(im.getbbox())
    k = kit(); h, b = spec['head'], spec['body']
    why = k.why(h, b)
    if why: raise ValueError(f'{h} on {b}: {why}')
    # a saint (anyone with a halo) never takes a grotesque head, whatever the body
    if spec.get('halo', True) and k.head_tag(h).get('grot'): raise ValueError(f'{h} is grotesque: not for a saint')
    hold = spec.get('hold') or {}
    arms = k.random_arms(b, random.Random(seed))
    # a hand that holds something should be a fist, not an open palm
    for t in range(seed, seed + 60):
        a = k.random_arms(b, random.Random(t))
        if all(('fist' in a[sl]['id']) == bool(hold.get(sl)) or not hold.get(sl) for sl in ('F', 'B')): arms = a; break
    pr = k.auto_props(h, b, hold, arms) if hold else None
    if pr:
        for q in pr:
            q['s'] = q.get('s', 1) * spec.get('ps', 1)
            if any(w in q['id'] for w in ('crozier', 'cross', 'sceptre', 'staff', 'spear', 'crook')): q['x'] = min(q['x'], .02)   # the shaft sits in the fist
    im = k.render(h, b, arms=arms, props=pr, seed=seed, halo=spec.get('halo', True), wings=spec.get('wings'))
    im = skin_hands(im)
    return im.crop(im.getbbox())
