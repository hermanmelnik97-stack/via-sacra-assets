"""Режет листы kit/props-src/<cat>.png на предметы: kit/props/<cat>/<name>.png, workshop/props/<cat>/<name>.webp, workshop/props.json.
Имена по рядам в labels.py. Новый лист: положить в kit/props-src, добавить строку в labels.py, запустить python3 rig/props/export.py"""
import sys, os, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutprops import cut
from labels import SHEETS
from PIL import Image, ImageDraw
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MERGES = {'liturgy-passion': {1: [1, 2]}}
index = {}
for sid, cat, strict, rows in SHEETS:
    names = [r.split() for r in rows]
    src = f'{R}/kit/props-src/{cat}.png'
    got = cut(src, expect=[len(n) for n in names], strict=strict, merges=MERGES.get(cat))
    assert [len(r) for r in got] == [len(n) for n in names], (cat, [len(r) for r in got])
    os.makedirs(f'{R}/kit/props/{cat}', exist_ok=True); os.makedirs(f'{R}/workshop/props/{cat}', exist_ok=True)
    seen = set()
    for ri, (imgs, nm) in enumerate(zip(got, names)):
        for ci, (rgba, n) in enumerate(zip(imgs, nm)):
            assert n not in seen, (cat, n); seen.add(n)
            im = Image.fromarray(rgba)
            im.save(f'{R}/kit/props/{cat}/{n}.png')
            w = im.copy(); w.thumbnail((256, 256), Image.LANCZOS)
            w.save(f'{R}/workshop/props/{cat}/{n}.webp', quality=90, method=4)
            index[f'{cat}/{n}'] = {'cat': cat, 'name': n, 'w': im.width, 'h': im.height, 'sheet': f'kit/props-src/{cat}.png', 'row': ri, 'col': ci}
    print(cat, sum(len(r) for r in got))
json.dump(index, open(f'{R}/workshop/props.json', 'w'), indent=0, ensure_ascii=False)
print('total', len(index))
