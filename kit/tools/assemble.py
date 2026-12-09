"""Конструктор фигур Via Sacra.
Корпус рисуется без шеи, с пустым вырезом ворота. Голова кладётся ПОД корпус,
край ворота сам закрывает срез шеи. Точки стыка находятся по контуру.

  python3 tools/assemble.py HEAD.png BODY.png OUT.png [--H 120] [--sink 0.3]
"""
import sys, json, numpy as np
from PIL import Image

def load(p): return Image.open(p).convert('RGBA')
def mask(im):
    """Непрозрачная часть, только самый крупный кусок (без крошек)."""
    from scipy import ndimage as ndi
    m = np.array(im)[..., 3] > 60
    lab, n = ndi.label(m)
    if n > 1:
        sz = ndi.sum(m, lab, range(1, n + 1)); m = lab == (sz.argmax() + 1)
    return m

def neckline(body, H=None):
    """Вырез ворота: ямка верхнего края, у которой край поднимается и слева, и справа
    в пределах 0.45 H. Возвращает центр дна ямки и её ширину."""
    m = mask(body); h, w = m.shape
    top = np.where(m.any(0), m.argmax(0), h).astype(float)
    if H is None:
        rows = np.where(m.any(1))[0]; H = (rows[-1] - rows[0]) / 7.0
    r = max(3, int(.45 * H)); best = (-1, None)
    for x in range(r, w - r):
        if top[x] >= h: continue
        L = top[x - r:x].min(); R = top[x + 1:x + r + 1].min()
        if L >= h or R >= h: continue
        sc = top[x] - max(L, R)
        if sc > best[0]: best = (sc, x)
    sc, x = best
    if x is None or sc < .08 * H:                        # ямки нет: центр верхнего края
        xs = np.where(top == top.min())[0]; return float(xs.mean()), float(top.min()), 0
    # центр дна ямки: столбцы рядом с x, почти такие же глубокие
    xs = [i for i in range(x - r, x + r) if 0 <= i < w and top[i] >= top[x] - .04 * H]
    run = [i for i in xs if abs(i - x) <= r]
    return float(np.mean(run)), float(top[x]), len(run)

def neck(head):
    """Низ шеи: центр нижнего края головы."""
    m = mask(head); bot = np.where(m.any(1))[0][-1]
    xs = np.where(m[bot - 2])[0]
    return float(xs.mean()), float(bot)

def assemble(head, body, H, sink=0.22, head_scale=1.40):
    """H — высота головы в пикселях листа корпусов (одна на весь лист).
    head_scale — высота картинки головы с шеей в долях H (у нарезанных голов ~1.4).
    sink — насколько низ шеи уходит под край ворота, в долях H."""
    s = H * head_scale / head.height
    hd = head.resize((max(1, round(head.width * s)), max(1, round(head.height * s))), Image.LANCZOS)
    hx, hy = neck(hd); bx, by, _ = neckline(body, H)
    ox, oy = round(bx - hx), round(by + sink * H - hy)
    L, T = min(0, ox), min(0, oy)
    W = max(body.width, ox + hd.width) - L; Ht = max(body.height, oy + hd.height) - T
    c = Image.new('RGBA', (W, Ht), (0, 0, 0, 0))
    c.alpha_composite(hd, (ox - L, oy - T))
    c.alpha_composite(body, (-L, -T))
    return c

if __name__ == '__main__':
    a = sys.argv[1:]; H = float(a[a.index('--H') + 1]) if '--H' in a else 120
    sink = float(a[a.index('--sink') + 1]) if '--sink' in a else 0.30
    assemble(load(a[0]), load(a[1]), H, sink).save(a[2])
