"""Склеивает предметы workshop/props/<категория>/*.webp в атласы (по одному на категорию) для публикации Мастерской.

    python3 tools/pack_props.py OUT_DIR

Пишет OUT_DIR/atlas/<категория>.webp и OUT_DIR/props_atlas.json: {id: [файл, x, y, w, h]}, плюс размеры атласов в ключе "_size".
В репозиторий атласы не кладутся: это сборка для публикации, поштучные файлы остаются источником.
"""
import json, os, sys
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
out = sys.argv[1]; os.makedirs(out + '/atlas', exist_ok=True)
W, PAD = 4096, 2
idx = json.load(open(f'{R}/workshop/props.json'))
cats = {}
for k, v in idx.items(): cats.setdefault(v['cat'], []).append(k)
res = {'_size': {}}
for cat, ids in sorted(cats.items()):
    ims = {k: Image.open(f'{R}/workshop/props/{k}.webp').convert('RGBA') for k in ids}
    order = sorted(ids, key=lambda k: -ims[k].height)
    x = y = sh = 0; pos = {}
    for k in order:
        w, h = ims[k].size
        if x + w + PAD > W: x, y, sh = 0, y + sh + PAD, 0
        pos[k] = (x, y); x += w + PAD; sh = max(sh, h)
    H = y + sh
    A = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for k, (px, py) in pos.items(): A.paste(ims[k], (px, py))
    f = f'atlas/{cat}.webp'; A.save(f'{out}/{f}', quality=92, method=4, alpha_quality=100)
    res['_size'][f] = [W, H]
    for k, (px, py) in pos.items(): res[k] = [f, px, py, ims[k].width, ims[k].height]
    print(cat, len(ids), W, H, os.path.getsize(f'{out}/{f}') // 1024, 'KB')
json.dump(res, open(out + '/props_atlas.json', 'w'), separators=(',', ':'))
