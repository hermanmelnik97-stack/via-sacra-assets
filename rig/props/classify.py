"""Раскладывает предметы из workshop/props.json на три группы и пишет data/props_meta.json.

Группы:
  env       окружение: пейзаж, вода, деревья, горы, постройки, животные, птицы
  hand      ручные: то, что фигура держит в руке (и крылья, которые надеваются на спину)
  interior  интерьер: архитектура помещения и мебель

Поля одной записи (ключ "категория/имя"):
  group   env | hand | interior
  role    роль в сцене, по ней раскладывает tools/scene.py
            env:      far (горы, дальний план), hill, building, tree, plant, water, animal, bird, flyer, beast, sea
            interior: wall (арки, колонны, двери, окна, ниши), feature (камин, алтарь, кафедра), seat, furniture, floor (мелочь на полу)
            hand:     pole (посох, копьё, крест), blade (меч, топор, молот), small (книга, чаша, чётки), wings
  fh      рост предмета в ростах стоящей фигуры (фигура = 6.8 H)
  grip    только hand: [u, v] точка хвата в долях картинки; u = null значит «середина древка на этой высоте»
  front   только hand: 1 = рисуется поверх кисти (мелкие вещи), 0 = под кистью (древко, рукоять)
  tags    слова для подбора по смыслу (holy, clergy, soldier, royal, common, poor, ancient, angel, passion, ot, saint)
Правка: меняйте правила ниже и запускайте python3 rig/props/classify.py.
"""
import json, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
idx = json.load(open(f'{R}/workshop/props.json'))

def has(n, *w):
    return any(x in n for x in w)

# ---------------------------------------------------------------- ручные: вид хвата и рост
POLE = dict(role='pole', fh=1.02, grip=[None, .5], front=0)
BLADE_DOWN = dict(role='blade', fh=.42, grip=[None, .14], front=0)      # рукоять сверху (мечи на листах остриём вниз)
BLADE_UP = dict(role='blade', fh=.40, grip=[None, .86], front=0)        # рукоять снизу (топор, молот, булава)
SMALL = lambda fh=.16, v=.62: dict(role='small', fh=fh, grip=[.5, v], front=1)

def hand_kind(cat, n):
    if cat == 'wings':
        return dict(role='wings', fh=.62, tags=['angel'])
    if n == 'halo':
        return dict(role='halo', fh=.2, tags=['holy'])
    if has(n, 'crozier', 'staff', 'spear', 'processional', 'halberd', 'crook', 'fleur-de-lis-sceptre', 'sponge-on-reed', 'oar', 'broom', 'scythe', 'flag', 'banner', 'fishing-rod', 'torch'):
        d = dict(POLE)
        if has(n, 'torch'): d.update(fh=.34, grip=[None, .7])
        if has(n, 'broom'): d.update(fh=.62, grip=[None, .35])
        if has(n, 'flag', 'banner'): d.update(fh=1.05, grip=[None, .62])
        if has(n, 'scythe', 'oar', 'fishing-rod'): d.update(fh=.85)
        return d
    if has(n, 'patriarchal-cross', 'crucifix-tall', 'cross-botonnee') or n in ('cross', 'orthodox-cross'):
        return dict(role='pole', fh=.36, grip=[None, .8], front=0)
    if has(n, 'sword', 'dagger'):
        return dict(BLADE_DOWN, fh=.3 if 'dagger' in n else .44)
    if has(n, 'axe', 'mace', 'hammer', 'pickaxe', 'sickle', 'mattock', 'chisel', 'saw', 'pincers', 'spade', 'whip'):
        d = dict(BLADE_UP)
        if has(n, 'pickaxe', 'spade', 'mattock'): d.update(fh=.5)
        if has(n, 'pincers', 'chisel', 'sickle'): d.update(fh=.24)
        if n == 'axe-in-stump': return None
        return d
    if has(n, 'shield'):
        return dict(role='small', fh=.3, grip=[.5, .5], front=1)
    if has(n, 'bow', 'crossbow', 'lute', 'harp', 'trumpet'):
        return dict(role='small', fh=.3 if n != 'trumpet' else .2, grip=[.5, .6], front=1)
    if has(n, 'scroll', 'book', 'letter', 'tablets'):
        return SMALL(.2 if 'tablets' in n else .15, .6)
    if has(n, 'chalice', 'goblet', 'ciborium', 'monstrance'):
        return SMALL(.17 if n != 'monstrance' else .24, .8)
    if has(n, 'rosary'):
        return SMALL(.2, .12)
    if has(n, 'censer'):
        return SMALL(.3, .03)
    if has(n, 'lantern', 'candle', 'oil-lamp', 'crossed-candles'):
        return SMALL(.15, .85)
    if has(n, 'keys'):
        return SMALL(.17, .6)
    if has(n, 'basket', 'bucket', 'satchel', 'purse', 'money-bag', 'sack'):
        return SMALL(.16, .12)
    if has(n, 'lily', 'palm', 'rose', 'wheat', 'shamrock'):
        return SMALL(.24 if 'palm' in n or 'lily' in n else .16, .85)
    return SMALL()

HAND_TAGS = {
    'crozier': ['clergy'], 'mitre': ['clergy'], 'papal-tiara': ['clergy'], 'chalice': ['clergy', 'holy'], 'ciborium': ['clergy'],
    'monstrance': ['clergy'], 'censer': ['clergy'], 'processional-cross': ['clergy'], 'gospel-book': ['clergy', 'holy'],
    'rosary': ['monk', 'nun', 'holy'], 'illuminated-book': ['monk', 'holy'], 'book': ['monk', 'holy', 'royal'], 'scroll': ['ancient', 'holy'],
    'sword': ['soldier', 'saint'], 'dagger': ['soldier'], 'spear': ['soldier', 'passion'], 'halberd': ['soldier'], 'axe': ['soldier', 'common'],
    'mace': ['soldier'], 'shield': ['soldier'], 'bow': ['soldier'], 'crossbow': ['soldier'], 'banner': ['soldier', 'holy'], 'flag': ['soldier', 'royal'],
    'fleur-de-lis-sceptre': ['royal'], 'crown': ['royal'], 'orb': ['royal'], 'keys': ['saint', 'holy'], 'palm': ['saint', 'holy'], 'lily': ['saint', 'holy'],
    'wheel': ['saint'], 'arrows': ['saint', 'soldier'], 'gridiron': ['saint'], 'tower': ['saint'], 'pincers-tooth': ['saint'], 'ointment-jar': ['saint', 'holy'],
    'staff': ['ancient', 'poor', 'common', 'holy'], 'shepherd-crook': ['ancient', 'common', 'poor'], 'basket': ['common', 'poor'], 'bread': ['common', 'poor'],
    'bucket': ['common'], 'sack': ['common', 'poor'], 'money-bag': ['common', 'royal'], 'purse': ['common'], 'lantern': ['common', 'monk'], 'candle': ['monk', 'nun', 'holy'],
    'hammer': ['common', 'passion'], 'saw': ['common'], 'scythe': ['common'], 'sickle': ['common'], 'spade': ['common'], 'pickaxe': ['common'],
    'tablets-of-law': ['ancient'], 'shofar': ['ancient'], 'sling': ['ancient'], 'harp': ['ancient', 'royal'], 'lute': ['common', 'royal'], 'trumpet': ['angel', 'royal'],
    'crucifix': ['holy', 'clergy', 'monk'], 'cross': ['holy', 'clergy'], 'nails': ['passion'], 'crown-of-thorns': ['passion'], 'sponge-on-reed': ['passion'],
    'skull': ['monk', 'saint'], 'veronica-veil': ['passion', 'holy'],
}

# ---------------------------------------------------------------- окружение и интерьер
NOT_HAND = {   # предметы из «ручных» листов, которые в руке не держат
    'saint-symbols': {'church': ('env', 'building', .9), 'stag-cross': ('env', 'animal', .55), 'deer': ('env', 'animal', .5),
                      'greyhound': ('env', 'animal', .38), 'crab-cross': ('env', 'animal', .14), 'ship': ('env', 'sea', .9),
                      'millstone': ('interior', 'floor', .16), 'windlass': ('interior', 'floor', .3), 'plough': ('env', 'animal', .3),
                      'anvil': ('interior', 'floor', .18), 'vase': ('interior', 'floor', .2), 'axe-in-stump': ('env', 'plant', .22),
                      'reliquary': ('interior', 'floor', .28), 'basket-fruit-flowers': ('interior', 'floor', .16), 'basket-roses': ('interior', 'floor', .16)},
    'liturgy-passion': {'ark-of-covenant': ('interior', 'feature', .38), 'burning-bush': ('env', 'plant', .42), 'golden-calf': ('env', 'animal', .3),
                        'incense-altar': ('interior', 'feature', .32), 'church': ('env', 'building', .9), 'tower': ('env', 'building', 1.1),
                        'stone': ('env', 'plant', .12), 'bowl': ('interior', 'floor', .1), 'rooster': ('env', 'bird', .16),
                        'purple-robe': ('interior', 'floor', .3), 'thirty-silver': ('interior', 'floor', .08), 'wheel': ('interior', 'floor', .3),
                        'gridiron': ('interior', 'floor', .34)},
    'weapons-tools': {'anvil-stump': ('interior', 'floor', .26), 'ladder': ('interior', 'floor', .75), 'saddle': ('interior', 'floor', .2),
                      'drum': ('interior', 'floor', .18), 'telescope': ('interior', 'floor', .26), 'net': ('interior', 'floor', .3),
                      'amphora': ('interior', 'floor', .24), 'mortar-pestle': ('interior', 'floor', .12), 'compass-rose': ('interior', 'floor', .14),
                      'scales': ('interior', 'floor', .2), 'chain': ('interior', 'floor', .12), 'shackles': ('interior', 'floor', .1),
                      'rope': ('interior', 'floor', .12), 'anchor': ('env', 'sea', .3), 'quiver': ('interior', 'floor', .2), 'horseshoe': ('interior', 'floor', .06),
                      'bridle': ('interior', 'floor', .16)},
    'household': {'amphora': ('interior', 'floor', .24), 'jug': ('interior', 'floor', .14), 'barrel': ('interior', 'floor', .26), 'cauldron': ('interior', 'floor', .16),
                  'frying-pan': ('interior', 'floor', .08), 'plate': ('interior', 'floor', .05), 'bowl': ('interior', 'floor', .08), 'cup': ('interior', 'floor', .07),
                  'cheese': ('interior', 'floor', .07), 'roast-chicken': ('interior', 'floor', .08), 'basket-food': ('interior', 'floor', .14),
                  'wheat-sheaf': ('interior', 'floor', .22), 'abacus': ('interior', 'floor', .16), 'hourglass': ('interior', 'floor', .12),
                  'inkwell': ('interior', 'floor', .06), 'writing-slate': ('interior', 'floor', .12), 'box': ('interior', 'floor', .14),
                  'chest-blue': ('interior', 'floor', .2), 'casket-open': ('interior', 'floor', .14), 'coins': ('interior', 'floor', .06),
                  'towel-folded': ('interior', 'floor', .08), 'blanket': ('interior', 'floor', .1), 'mirror': ('interior', 'floor', .14),
                  'necklace': ('interior', 'floor', .08), 'ring': ('interior', 'floor', .04), 'wax-seal': ('interior', 'floor', .05),
                  'comb': ('interior', 'floor', .06), 'scissors': ('interior', 'floor', .08), 'oil-lamp': ('interior', 'floor', .08),
                  'figs': ('interior', 'floor', .05), 'olives': ('interior', 'floor', .06), 'apple': ('interior', 'floor', .05), 'grapes': ('interior', 'floor', .08),
                  'fish': ('interior', 'floor', .07), 'quill': ('interior', 'floor', .1)},
}

def env_role(cat, n):
    if cat == 'animals':
        size = {'horse': .95, 'donkey': .78, 'mule': .82, 'sheep': .42, 'ram': .45, 'lamb': .32, 'goat': .45, 'ox': .7, 'calf': .5, 'cow': .68,
                'bull': .72, 'boar': .42, 'dog': .4, 'wolf': .42, 'fox': .3, 'cat': .24, 'rabbit': .16, 'hare': .18, 'lion': .58, 'bear': .62,
                'doe': .62, 'stag': .78, 'fawn': .3, 'camel': 1.1, 'elephant': 1.25}
        return 'animal', next(v for k, v in size.items() if n.startswith(k))
    if cat == 'birds-beasts':
        if has(n, 'flying', 'swallow'): return 'flyer', .12
        if has(n, 'dove', 'crow', 'raven', 'sparrow', 'owl', 'eagle'): return 'bird', .16 if n != 'eagle' else .26
        if has(n, 'rooster', 'hen', 'chick', 'duck', 'goose', 'swan', 'peacock', 'pelican', 'heron', 'stork'):
            return 'bird', {'chick': .07, 'hen': .17, 'rooster': .2, 'duck': .14, 'goose': .2, 'swan': .24, 'peacock': .32, 'pelican': .3, 'heron': .36, 'stork': .38}[n]
        if has(n, 'fish', 'dolphin', 'whale', 'tuna', 'eel', 'sea-', 'merman'): return 'sea', .3 if n != 'whale' else .6
        if has(n, 'snake', 'lizard', 'frog', 'tortoise', 'scorpion', 'grasshopper', 'bee', 'ladybird', 'dragonfly'): return 'animal', .1
        return 'beast', .8 if n not in ('cockatrice', 'wyvern') else .55
    if cat == 'water':
        if has(n, 'fountain', 'well', 'font', 'basin'): return 'feature', .55
        if has(n, 'waterfall', 'spring', 'cliff', 'island', 'sea-rocks', 'shore-rocks'): return 'hill', 1.1
        return 'water', .55
    if cat == 'trees-plants':
        if has(n, 'tree', 'cypress', 'olive', 'palm', 'fir'): return 'tree', 1.45 if 'cypress' not in n else 1.6
        if has(n, 'bush', 'holly', 'vine', 'thorn', 'plant-blue', 'tulips'): return 'plant', .4
        return 'plant', .22
    if cat == 'mountains-rocks':
        if n.startswith(('mountain', 'peaks')): return 'far', 2.4
        if n.startswith(('hill', 'dune', 'sand', 'desert', 'mesa')): return 'hill', 1.2
        return 'hill', .9 if n.startswith(('cliff', 'plateau', 'crag')) else .5
    if cat in ('castles-churches', 'buildings-eras', 'houses-large', 'ancient-large'):
        if cat == 'castles-churches' and n.startswith(('cave', 'tomb', 'rock-tomb')): return 'hill', .95
        if n.startswith(('ruin', 'column')): return 'building', .9
        big = has(n, 'castle', 'cathedral', 'palace', 'basilica', 'ziggurat', 'pyramid', 'apartment', 'factory')
        return 'building', 2.0 if big else 1.45
    raise KeyError((cat, n))

def interior_role(n):
    if n.startswith(('arch', 'column', 'arcade', 'capital', 'door', 'window', 'grille', 'niche')):
        fh = 1.35 if n.startswith(('arch', 'column', 'arcade')) else (1.05 if n.startswith('door') else .55)
        if n == 'capital': fh = .25
        if n == 'arcade': fh = 1.2
        if n == 'niche-statue': fh = .9
        return 'wall', fh
    if n.startswith(('fireplace', 'oven', 'altar', 'pulpit', 'stairs', 'steps')): return 'feature', {'fireplace': .85, 'oven': .65, 'altar': .95, 'pulpit': 1.0}.get(n, .9 if 'stairs' in n else .35)
    if n in ('throne', 'bishops-throne', 'chair', 'chair-carved', 'bench', 'stool', 'folding-stool'):
        return 'seat', {'throne': .9, 'bishops-throne': .95, 'chair': .6, 'chair-carved': .62, 'bench': .42, 'stool': .32, 'folding-stool': .36}[n]
    return 'furniture', {'bed-canopy': .95, 'bed': .55, 'bed-low': .4, 'cradle': .3, 'wardrobe': 1.0, 'bookshelf': .9, 'chest': .28, 'chest-fleur-de-lis': .28,
                         'cabinet': .85, 'cabinet-gothic': .9, 'table-draped': .45, 'lectern': .62, 'table': .42}[n]

ENV_TAGS = {'ancient': ('temple', 'ziggurat', 'pyramid', 'villa', 'roman', 'egyptian', 'assyrian', 'dome', 'house-stepped', 'palm', 'olive', 'camel', 'tholos', 'dolmen', 'cave', 'tomb'),
            'medieval': ('castle', 'tower', 'wall', 'gate', 'church', 'cathedral', 'chapel', 'timbered', 'jettied', 'guildhall', 'manor', 'house-stone', 'house-gabled', 'fir'),
            'modern': ('apartment', 'factory', 'warehouse', 'garage', 'house-modern', 'townhouse', 'house-balcony'),
            'renaissance': ('palazzo', 'church-dome', 'church-clock', 'town-hall'),
            'holy': ('church', 'cathedral', 'chapel', 'cross', 'basilica', 'altar', 'font', 'niche', 'pulpit', 'lectern', 'lamb', 'dove', 'pelican'),
            'desert': ('dune', 'desert', 'sand', 'mesa', 'camel', 'palm'), 'sea': ('sea', 'shore', 'island', 'ship', 'wave', 'whale', 'fish')}

meta = {}
for key, v in idx.items():
    cat, n = v['cat'], v['name']
    rec = None
    if cat in NOT_HAND and n in NOT_HAND[cat]:
        g, role, fh = NOT_HAND[cat][n]; rec = dict(group=g, role=role, fh=fh)
    elif cat in ('saint-symbols', 'liturgy-passion', 'weapons-tools', 'household', 'wings'):
        k = hand_kind(cat, n)
        rec = dict(group='hand', **k) if k else dict(group='env', role='plant', fh=.22)
    elif cat == 'architecture-furniture':
        role, fh = interior_role(n); rec = dict(group='interior', role=role, fh=fh)
    else:
        role, fh = env_role(cat, n); rec = dict(group='env', role=role, fh=fh)
    tags = set(rec.pop('tags', []))
    for word, t in HAND_TAGS.items():
        if word in n: tags |= set(t)
    for t, words in ENV_TAGS.items():
        if has(n, *words): tags.add(t)
    if cat in ('liturgy-passion',): tags.add('holy')
    if cat in ('saint-symbols',): tags.add('saint')
    if cat == 'ancient-large': tags.add('ancient')
    rec['tags'] = sorted(tags)
    meta[key] = rec

json.dump(meta, open(f'{R}/data/props_meta.json', 'w'), indent=0, ensure_ascii=False)
from collections import Counter
print(Counter(m['group'] for m in meta.values()))
print(Counter((m['group'], m['role']) for m in meta.values()))
