#!/usr/bin/env python3
"""
Via Sacra figure assembler (headless port of workshop/index.html).

Builds one medieval-manuscript figure from a head + an armless body + two arms,
using exactly the rules and the learned placement from the Workshop.

    python3 tools/assemble.py render m-young-01 s3-01 out.png            # auto fit, random arms
    python3 tools/assemble.py render m-young-01 s3-01 out.png --seed 7   # reproducible
    python3 tools/assemble.py random 12 outdir/ --sex m                  # 12 random valid figures
    python3 tools/assemble.py pairs --sex f --robe 0 --limit 20          # list valid head/body pairs
    python3 tools/assemble.py sheet outdir/                              # contact sheet of PNGs in outdir

As a library:  from assemble import Kit;  k = Kit();  k.render(head, body, seed=1).save('x.png')

Read docs/COMPOSITION_RULES.md first: every number below is explained there.
All coordinates are in units of H, the body's own height unit (bodies.json -> H, about body height / 6.8).
"""
import argparse, json, math, os, random, re, sys
from statistics import median
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WS = os.path.join(ROOT, 'workshop')
DATA = os.path.join(ROOT, 'data')

LEFT_ARM = True      # True = random_arms also fills the left slot (B). Off until proper left arms exist.
DEF = dict(dx=0.06, dy=-0.09, scale=1.36, rot=0.0)          # global fallback head fit
HEAD_H = 1.45        # head (with neck) height in H at scale 1.0
NECK_DROP = 0.30     # bottom of the neck sits 0.30 H below the collar notch
ARM_K = 2.9          # arm image height = 2.9 H * s  (arms.json 'ref' = reference height)
ARM_ANCHOR = 0.28    # shoulder cap sits 0.28 of arm-image width from its left edge
LEAN = 14            # right hanging arms lean 14 deg outward (the drawings lean inward)
ARM_FALLBACK = {     # used until saved fits teach better numbers (slot F = right arm, B = left arm)
    'F': {False: dict(x=-0.88, y=0.06, s=1.12, front=True), True: dict(x=-0.80, y=0.15, s=1.12, front=True)},
    'B': {False: dict(x=0.80, y=0.07, s=1.0, front=True), True: dict(x=1.06, y=0.15, s=1.0, front=False)},
}


def med(a):
    return float(median(a)) if len(a) else None


def is_raised(arm_id):
    """open / fist / low arms are 'raised'; down / downfist / downopen hang."""
    return any(f'-{p}-' in (arm_id or '') for p in ('open', 'fist', 'low'))


def is_down(arm_id):
    return any(f'-{p}-' in (arm_id or '') for p in ('down', 'downfist', 'downopen'))


CANON_LEFT = {'short': ['arm2-short-down-c'], 'bare': ['arm2-bare-down-c'], 'mail': ['arm2-mail-open-a', 'arm2-mail-open-b'],
              '*': ['arm2-wide-down-b', 'arm2-wide-downfist-b']}

SHEET_SLEEVE = {'s18': 'bare', 's19': 'bare', 's20': 'short', 's21': 'bare', 's22': 'tight', 's23': 'tight'}

def _skin(p):
    r, g, b = p[..., 0], p[..., 1], p[..., 2]
    return (p[..., 3] > 200) & (r > g) & (g >= b) & (r - b > 22) & ((r + g + b) / 3 > 95)

def skin_like(img, ref):
    """shift the skin of img to the median skin colour of ref (cloth and ink untouched)"""
    a = np.array(img).astype(np.float32); r = np.array(ref).astype(np.float32)
    ma, mr = _skin(a), _skin(r)
    if ma.sum() < 30 or mr.sum() < 30:
        return img
    gain = np.median(r[mr][:, :3], 0) / np.maximum(1, np.median(a[ma][:, :3], 0))
    a[..., :3] = np.where(ma[..., None], np.clip(a[..., :3] * gain, 0, 255), a[..., :3])
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

class Kit:
    def __init__(self, root=ROOT):
        self.root = root
        j = lambda *p: json.load(open(os.path.join(root, *p)))
        self.index = j('workshop', 'index.json')
        self.bodies = j('workshop', 'bodies.json')
        self.arms = j('workshop', 'arms.json')
        self.tags = j('workshop', 'tags.json')
        self.over = j('data', 'tag_overrides.json')
        self.arm_tags = j('data', 'arm_tags.json')
        self.fits = self._load_fits()
        self.arm_fits = self._load_arm_fits()
        self._img = {}
        self._tint = {}

    # ------------------------------------------------------------------ data
    def _load_fits(self):
        """every save from the Workshop (data/workshop_fits.json): head fit, arms, props"""
        self.wfits = json.load(open(os.path.join(self.root, 'data', 'workshop_fits.json'), encoding='utf-8'))
        return [dict(head=f['head'], body=f['body'], dx=f['dx'], dy=f['dy'], scale=f['scale'], rot=f['rot'], over=f['over']) for f in self.wfits]

    def _load_arm_fits(self):
        out = []
        for f in self.wfits:
            for slot, k in (('F', 'arm'), ('B', 'back')):
                A = f.get(k)
                if A and A.get('id', '').startswith('arm2-'):
                    out.append(dict(head=f['head'], body=f['body'], slot=slot, **A))
        return out

    # ------------------------------------------------------------------ tags and rules
    def body_tag(self, n):
        t = {'sex': 'u', 'role': 'common', **self.tags['bodies'].get(n, {}), **self.over['bodies'].get(n, {})}
        if 'robe' not in t:
            t['robe'] = t['role'] in ('monk', 'clergy', 'nun')
        return t

    def head_tag(self, n):
        return {'sex': 'm', 'grot': False, 'hat': 'none', **self.tags['heads'].get(n, {}), **self.over['heads'].get(n, {})}

    def why(self, head, body):
        """'' if the pair is allowed, otherwise the reason. THE TWO PAIRING RULES (plus children)."""
        H, B = self.head_tag(head), self.body_tag(body)
        if (H['sex'] == 'child') != (B['sex'] == 'child'):
            return 'child head on adult body' if H['sex'] == 'child' else 'adult head on child body'
        if B['sex'] == 'child':
            return ''
        if B['sex'] != 'u' and H['sex'] != B['sex']:
            return 'male head on female body' if B['sex'] == 'f' else 'female head on male body'
        if H['grot'] and B['robe']:
            return 'grotesque head on robe / vestment'
        return ''

    def side(self, arm_id):
        return self.arm_tags.get(arm_id, {}).get('side') or 'R'

    def both(self, arm_id):
        return bool(self.arm_tags.get(arm_id, {}).get('both'))

    # ------------------------------------------------------------------ learned head fit
    @staticmethod
    def _norm(lst, base):
        moved = [f for f in lst if f['dx'] or f['dy']]
        return dict(dx=med([f['dx'] for f in moved]) if moved else base['dx'],
                    dy=med([f['dy'] for f in moved]) if moved else base['dy'],
                    scale=med([f['scale'] for f in lst]) if lst else base['scale'],
                    rot=med([f.get('rot', 0) for f in lst]) if lst else base['rot'])

    def auto_fit(self, head, body, fits=None):
        """Global median -> per-head norm -> per-body correction -> over/under by body (or sheet) majority."""
        F = self.fits if fits is None else fits
        G = self._norm(F, DEF) if len(F) >= 5 else DEF
        head_norm = lambda h: (self._norm([f for f in F if f['head'] == h], G) if any(f['head'] == h for f in F) else G)
        h = head_norm(head)
        on_body = [f for f in F if f['body'] == body]
        ddx = ddy = 0.0; ks = 1.0; over = False
        if on_body:
            r = []
            for f in on_body:
                n = head_norm(f['head'])
                r.append((f['dx'] - n['dx'], f['dy'] - n['dy'], f['scale'] / n['scale']))
            ddx, ddy, ks = (med([x[i] for x in r]) for i in range(3))
            over = sum(f['over'] for f in on_body) * 2 > len(on_body)
        else:
            sheet = body.split('-')[0]
            same = [f for f in F if f['body'].split('-')[0] == sheet]
            over = len(same) >= 2 and sum(f['over'] for f in same) * 2 > len(same)
        result = dict(dx=round(h['dx'] + ddx, 3), dy=round(h['dy'] + ddy, 3), scale=round(h['scale'] * ks, 2), rot=round(h['rot'], 1), over=over)
        # Calibrated neck joins. Explicit fits passed to render() still take priority.
        if fits is None:
            result.update({
                ("w-02", "s2-00"): dict(dx=-.015, dy=.105, over=False),
                ("w-13", "s4-01"): dict(dx=-.202, dy=.136, over=False),
            }.get((head, body), {}))
        return result

    # ------------------------------------------------------------------ learned arm placement
    # Herman's corrections 2026-12-16: the wide sleeve with a fist hangs further out and higher than other hanging arms
    ARM_PLACE = {'arm2-wide-downfist-a': dict(x=-1.31, y=-0.04)}

    def arm_default(self, slot, raised, body, arm_id=None):
        rows = [f for f in self.arm_fits if f['slot'] == slot and is_raised(f['id']) == raised]
        same = [f for f in rows if f['id'] == arm_id]; same_mine = [f for f in same if f['body'] == body]
        mine = [f for f in rows if f['body'] == body]
        if not same_mine and arm_id in self.ARM_PLACE:
            base = self.arm_default(slot, raised, body); base.update(self.ARM_PLACE[arm_id]); return base
        use = same_mine or (same if len(same) >= 2 else None) or mine or (rows if len(rows) >= 3 else None)
        fb = ARM_FALLBACK[slot][raised]
        if not use:
            return dict(fb)
        return dict(x=round(med([f['x'] for f in use]), 3), y=round(med([f['y'] for f in use]), 3), s=round(med([f['s'] for f in use]), 3),
                    front=sum(f['front'] for f in use) * 2 >= len(use))

    def make_arm(self, slot, arm_id, body):
        want = 'R' if slot == 'F' else 'L'
        nat = self.side(arm_id)
        flip = nat != want          # only legal when the arm is tagged both
        if flip and not self.both(arm_id):
            raise ValueError(f'{arm_id} is a {nat} arm and is not tagged "both": it may not be mirrored onto the {want} side')
        raised = is_raised(arm_id)
        rot = (-LEAN if flip else LEAN) if (is_down(arm_id) and nat == 'R') else 0
        return dict(id=arm_id, flip=flip, rot=rot, raised=raised, **self.arm_default(slot, raised, body, arm_id))

    def body_sleeve(self, body):
        """the sleeve that matches this body: the one Herman put on it most often in the Workshop, else the one most
        used on its sheet, else the sheet's known cut (armour and Egyptian dress bare-armed, children short, modern tight)"""
        from collections import Counter
        mine = Counter(f['id'].split('-')[1] for f in self.arm_fits if f['body'] == body and f['slot'] == 'F')
        if mine: return mine.most_common(1)[0][0]
        sheet = body.split('-')[0]
        if sheet in SHEET_SLEEVE: return SHEET_SLEEVE[sheet]
        near = Counter(f['id'].split('-')[1] for f in self.arm_fits if f['body'].split('-')[0] == sheet and f['slot'] == 'F')
        return near.most_common(1)[0][0] if near else 'long'

    def random_arms(self, body, rng):
        ids = list(self.arms)
        sleeve = lambda i: i.split('-')[1]
        pool = lambda sv, side: [i for i in ids if sleeve(i) == sv and (self.side(i) == side or self.both(i))]
        ok = lambda sv: pool(sv, 'R') and pool(sv, 'L')
        sv = self.body_sleeve(body)
        if not ok(sv): sv = 'long'

        def choose(side, p_raised, not_id=None):
            P = [i for i in pool(sv, side) if i != not_id]
            nat = [i for i in P if self.side(i) == side and not self.both(i)]   # своя сторона важнее зеркальных
            L = nat or P
            w = [i for i in L if is_raised(i) == (rng.random() < p_raised)]
            return rng.choice(w or L or [i for i in ids if i != not_id])
        a = choose('R', 0.35)
        if not LEFT_ARM:     # Herman 2026-12-10: the kit has no usable left arm (L-tagged arms are right arms; mirrored ones look wrong)
            return dict(F=self.make_arm('F', a, body), B=None)
        # Herman's canon (2026-12-20): the default left arm hangs down: wide-down-b or wide-downfist-b for sleeves,
        # short-down-c for a short sleeve, bare-down-c without a sleeve. Raised or gesturing left arms only for an activity
        # (holding something, talking): render() swaps in a raised arm when the left hand holds a prop.
        canon = CANON_LEFT.get(sv, CANON_LEFT['*'])
        canon = [i for i in canon if i in self.arms and i != a]
        bb = rng.choice(canon) if canon else choose('L', 0.2, a)
        return dict(F=self.make_arm('F', a, body), B=self.make_arm('B', bb, body))

    # ------------------------------------------------------------------ valid pairs
    def pairs(self, sex=None, robe=None, role=None):
        for b in self.index['bodies']:
            B = self.body_tag(b)
            if sex and B['sex'] not in (sex, 'u'):
                continue
            if robe is not None and bool(B['robe']) != bool(robe):
                continue
            if role and B['role'] != role:
                continue
            for h in self.index['heads']:
                if not self.why(h, b):
                    yield h, b

    # ------------------------------------------------------------------ images
    def _open(self, rel):
        if rel not in self._img:
            self._img[rel] = Image.open(os.path.join(self.root, rel)).convert('RGBA')
        return self._img[rel]

    def shoulder_color(self, body):
        """Median garment colour under the right shoulder: a 0.35H x 0.4H window at neck.x-0.1H, neck.y+0.3H."""
        b = self.bodies[body]; H = b['H']; im = np.array(self._open(f'workshop/bodies/{body}.webp'))
        x0, y0 = int(round(b['neck'][0] - .1 * H)), int(round(b['neck'][1] + .3 * H)); w, h = int(round(.35 * H)), int(round(.4 * H))
        win = im[y0:y0 + h, x0:x0 + w].reshape(-1, 4)
        win = win[(win[:, 3] >= 250) & (win[:, :3].mean(1) >= 70)]
        if not len(win):
            return (200, 200, 200)
        return tuple(int(np.median(win[:, i])) for i in range(3))

    def tinted_arm(self, arm_id, col):
        """Recolour the sleeve to the garment colour, keep ink and skin (hand) untouched."""
        if self.arms[arm_id].get('notint') or col is None:
            return self._open(f'workshop/arms/{arm_id}.webp')
        key = (arm_id, col)
        if key in self._tint:
            return self._tint[key]
        a = np.array(self._open(f'workshop/arms/{arm_id}.webp')).astype(np.float32)
        r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
        lum = (r + g + b) / 3
        skin = (r > g) & (g > b) & (r - b > 48) & (r > 150)
        cloth = (al > 0) & ~skin & (lum > 80)
        ref = np.median(lum[cloth]) if cloth.any() else 185.0
        k = np.minimum(1.3, lum / ref)
        for i, c in enumerate(col):
            a[..., i] = np.where(cloth, np.minimum(255, c * k), a[..., i])
        out = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
        self._tint[key] = out
        return out


    # ------------------------------------------------------------------ props learned from Herman's saves (data/prop_fits.json)
    def hand_points(self, body, arms):
        b = self.bodies[body]; H = b['H']; nx, ny = b['neck']; out = {}
        for slot in ('F', 'B'):
            A = (arms or {}).get(slot)
            if not A: continue
            m = self.arms[A['id']]; k = ARM_K * H / m['ref'] * A.get('s', 1)
            hx_, hy_ = m.get('hand', [m['w'] * .8, m['h'] * .9])
            u, v = -m['w'] * k * ARM_ANCHOR + hx_ * k, hy_ * k
            th = math.radians(A.get('rot', 0)); c, s_ = math.cos(th), math.sin(th); fx = -1 if A.get('flip') else 1
            out[slot] = (c * fx * u - s_ * v + nx + A['x'] * H, s_ * fx * u + c * v + ny + A['y'] * H)
        return out

    def _prop_stats(self):
        if hasattr(self, '_pst'): return self._pst
        recs = [f for f in self.wfits if f.get('props')]
        st = {}
        for r in recs:
            if r['body'] not in self.bodies: continue
            if any(a and a.get('id') not in self.arms for a in (r.get('arm'), r.get('back'))): continue
            hp = self.hand_points(r['body'], {'F': r.get('arm'), 'B': r.get('back')}); H = self.bodies[r['body']]['H']
            for q in r['props']:
                if q['at'] == 'free' or q['at'] not in hp: continue
                ax, ay = hp[q['at']][0] + q['x'] * H, hp[q['at']][1] + q['y'] * H
                eff = min(hp, key=lambda k: math.hypot(hp[k][0] - ax, hp[k][1] - ay))      # the hand it really sits in
                st.setdefault(q['id'], []).append(dict(at=eff, x=(ax - hp[eff][0]) / H, y=(ay - hp[eff][1]) / H, s=q['s'], rot=q['rot'], front=q['front']))
        self._pst = st; return st

    def _cls(self, key):
        m = self._props().get(key, {})
        if re.search(r'book', key) and 'bookshelf' not in key: return 'book'
        return m.get('role') or 'small'

    def prop_def(self, key):
        """Workshop propDef: medians of every save of this prop in its usual place; else the usual size of its category"""
        rows = [q for f in self.wfits for q in (f.get('props') or []) if q['id'] == key]
        if rows:
            at = max(('F', 'B', 'free'), key=lambda a: sum(q['at'] == a for q in rows)); R = [q for q in rows if q['at'] == at]
            m = lambda k: round(med([q.get(k) or 0 for q in R]), 3)
            return dict(at=at, x=m('x'), y=m('y'), s=m('s'), rot=m('rot'), front=sum(q['front'] for q in R) * 2 >= len(R), flip=sum(q['flip'] for q in R) * 2 > len(R))
        cat = key.split('/')[0]; c = [q for f in self.wfits for q in (f.get('props') or []) if q['id'].split('/')[0] == cat]
        return dict(s=round(med([q['s'] for q in c]), 3)) if len(c) >= 3 else None

    POLE = re.compile(r'(staff|crozier|crook|sceptre|banner|flag|spear|lance|processional|patriarchal-cross|trident|scythe)')
    TOOL = re.compile(r'(hammer|axe|pickaxe|sickle|mace|sword|saw|knife|club|sling|arrows)')

    def prop_class(self, key):
        m = self._props().get(key, {})
        if self.POLE.search(key) or m.get('role') == 'pole': return 'pole'
        if 'shield' in key: return 'shield'
        if self.TOOL.search(key) or m.get('role') == 'blade': return 'tool'
        if re.search(r'(bucket|basket|sack|cauldron)', key): return 'load'
        return 'show'

    def auto_props(self, head, body, hold, arms=None):
        """hold {'F'|'B': prop key} -> props placed by the Workshop's own rules (mkProp):
        exact save of this pair > usual place of this prop > category size; books to the left hand and >= 1.4; long thin things <= 0.62."""
        r = next((f for f in self.wfits if f['head'] == head and f['body'] == body and f.get('props')), None)
        want = sorted(k for k in (hold or {}).values() if k)
        if r and sorted(q['id'] for q in r['props'] if q['at'] != 'free') == want:
            return [dict(q) for q in r['props']]
        PM = self._props(); out = []
        has = {'F': bool((arms or {}).get('F')), 'B': bool((arms or {}).get('B'))} if arms else {'F': True, 'B': True}
        for slot, key in (hold or {}).items():
            if not key: continue
            m = PM.get(key, {}); im = self.prop_image(key); d = self.prop_def(key)
            q = dict(at=slot, x=0, y=0, s=1, rot=0, front=m.get('front') == 1, flip=False)
            S = self._prop_stats().get(key)       # saves of this prop, measured from the hand it really sits in
            if S:
                at = max(('F', 'B'), key=lambda a: sum(x['at'] == a for x in S)); T = [x for x in S if x['at'] == at]
                q.update(at=at, x=round(med([x['x'] for x in T]), 3), y=round(med([x['y'] for x in T]), 3), s=round(med([x['s'] for x in T]), 3),
                         rot=round(med([x['rot'] for x in T]), 1), front=sum(x['front'] for x in T) * 2 >= len(T))
            elif d and d.get('s') and not d.get('at'): q['s'] = d['s']
            cls = self.prop_class(key)
            if not S:     # no saves of this prop: the class rule from Herman's corrections (2026-12-16)
                if cls == 'pole': q.update(at='F', s=.4, front=False)
                elif cls in ('tool', 'load'): q.update(at='F', front=False)
                elif cls == 'shield': q.update(s=max(q['s'], 1.3), front=True)
                elif cls == 'show': q.update(at='B', s=max(q['s'], 1.35), front=True)
            book = bool(re.search(r'(^|/)(book|gospel-book|illuminated-book|[a-z-]*-book)(-|$)', key)) and 'bookshelf' not in key
            elong = max(im.size) / max(1, min(im.size)) >= 2.6 or (m.get('role') == 'pole' and (m.get('fh') or 0) >= .8)
            if book: q['at'] = 'B'; q['s'] = max(q['s'], 1.4)
            elif elong or cls == 'pole': q['s'] = min(q['s'], .45 if cls == 'pole' else .62)
            if not has.get(q['at']): q['at'] = 'B' if q['at'] == 'F' else 'F'
            out.append(dict(id=key, **q))
        return out

    # ------------------------------------------------------------------ render
    @staticmethod
    def _matrix(tx, ty, rot_deg, flip, x0, y0, w, h, iw, ih, S, ox, oy):
        """Affine map image px -> canvas px for a part: translate(tx,ty) rotate(rot) [flip] then rect (x0,y0,w,h) in local H-space px."""
        th = math.radians(rot_deg); c, s = math.cos(th), math.sin(th)
        sx = w / iw; sy = h / ih
        fx = -1.0 if flip else 1.0
        # local point = (x0 + u*sx, y0 + v*sy); flip about local x=0; rotate; translate; scale to canvas
        a = fx * sx; b = fx * x0; d = sy; e = y0
        # after flip: X = fx*(x0+u*sx) ; Y = y0 + v*sy ; rotate: X' = c X - s Y ; Y' = s X + c Y
        m = np.array([[c * fx * sx, -s * sy, c * fx * x0 - s * y0 + tx],
                      [s * fx * sx, c * sy, s * fx * x0 + c * y0 + ty],
                      [0, 0, 1]], dtype=np.float64)
        T = np.array([[S, 0, ox * S], [0, S, oy * S], [0, 0, 1]], dtype=np.float64)
        return T @ m

    # ------------------------------------------------------------------ props carried by the figure
    def _props(self):
        if not hasattr(self, '_pm'):
            self._pm = json.load(open(os.path.join(self.root, 'data', 'props_meta.json')))
        return self._pm

    def prop_image(self, key):
        return self._open(f'kit/props/{key}.png')

    def is_seated(self, body):
        b = self.bodies[body]
        return b['seated'] if 'seated' in b else b['h'] / b['H'] < 6.5

    def _grip(self, im, meta):
        """Grip point in prop-image px. u=None: centre of the shaft at that height."""
        u, v = meta.get('grip', [.5, .5])
        y = min(im.height - 1, max(0, int(v * im.height)))
        if u is None:
            a = np.array(im)[..., 3]
            for dy in range(0, im.height // 4):
                for yy in (y - dy, y + dy):
                    if 0 <= yy < im.height:
                        xs = np.where(a[yy] > 128)[0]
                        if len(xs):
                            # the narrowest run near the image centre is the shaft
                            runs = np.split(xs, np.where(np.diff(xs) > 1)[0] + 1)
                            r = min(runs, key=lambda r: abs(r.mean() - im.width / 2) + 0.3 * len(r))
                            return float(r.mean()), float(yy)
            return im.width / 2, float(y)
        return u * im.width, float(y)

    def render(self, head, body, fit=None, arms=None, seed=None, scale=3, tint=None, allow_invalid=False,
               hold=None, wings=None, halo=None, info=False, props=None, legacy_hold=False):
        """Return an RGBA PIL image of the assembled figure.

        fit   {dx,dy,scale,rot,over}  default: learned auto_fit
        arms  {'F': arm dict or None, 'B': arm dict or None}  default: random_arms(seed)
              an arm dict is {id,x,y,s,rot,flip,front}; build with make_arm()
        hold  {'F': prop key, 'B': prop key}: object in the right (F) / left (B) hand, e.g. 'liturgy-passion/crozier'.
              Size, grip point and layer come from data/props_meta.json (fh in figure heights = 6.8 H).
        wings prop key of a wing ('wings/wing-spread-a-gold'): drawn as a pair behind the figure.
        halo  prop key ('liturgy-passion/halo') or True: drawn behind the head.
        info  True: return (image, info) with feet, hands and H in output pixels, for scene assembly.
        """
        reason = self.why(head, body)
        if reason and not allow_invalid:
            raise ValueError(f'{head} on {body}: {reason}')
        rng = random.Random(seed)
        b = self.bodies[body]; H = b['H']; nx, ny = b['neck']
        fit = fit or self.auto_fit(head, body)
        arms = arms if arms is not None else self.random_arms(body, rng)
        if hold and props is None and not legacy_hold:
            props, hold = self.auto_props(head, body, hold, arms), None
            if any(q['at'] == 'B' for q in props) and arms.get('F'):     # the holding left hand is raised, as in Herman's saves
                B = arms.get('B'); sv = arms['F']['id'].split('-')[1]
                if not B or not B.get('raised'):
                    raised = [i for i in self.arms if i.split('-')[1] == sv and self.side(i) == 'L' and not self.both(i) and is_raised(i)]
                    if raised: arms = dict(arms, B=self.make_arm('B', rng.choice(raised), body))
        bim = self._open(f'workshop/bodies/{body}.webp'); him = self._open(f'workshop/heads/{head}.webp')
        hh = HEAD_H * H * fit['scale']; hw = him.width * hh / him.height
        hx, hy = nx + fit['dx'] * H, ny + NECK_DROP * H + fit['dy'] * H
        parts = []   # (z-name, image, matrix-args, brightness)
        parts.append(('head', him, dict(tx=hx, ty=hy, rot=fit['rot'], flip=False, x0=-hw / 2, y0=-hh, w=hw, h=hh), 1.0))
        col = tint or self.shoulder_color(body)
        tinted = {s: self.tinted_arm(arms[s]['id'], col) for s in ('F', 'B') if arms.get(s)}
        if 'F' in tinted and 'B' in tinted:          # the left-arm drawings have paler, greyer skin: match it to the right hand
            tinted['B'] = skin_like(tinted['B'], tinted['F'])
        for slot in ('F', 'B'):
            A = arms.get(slot)
            if not A:
                continue
            m = self.arms[A['id']]; k = ARM_K * H / m['ref'] * A.get('s', 1)
            parts.append((slot, tinted[slot], dict(tx=nx + A['x'] * H, ty=ny + A['y'] * H, rot=A.get('rot', 0), flip=A.get('flip', False),
                                                                     x0=-m['w'] * k * ARM_ANCHOR, y0=0, w=m['w'] * k, h=m['h'] * k), 1.0))
        PM = self._props(); FIG = 6.8 * H
        hand_pts = {}
        for slot in ('F', 'B'):
            A = arms.get(slot)
            if not A:
                continue
            g = [p for p in parts if p[0] == slot][0][2]
            hx_, hy_ = self.arms[A['id']].get('hand', [self.arms[A['id']]['w'] * .8, self.arms[A['id']]['h'] * .9])
            m = self.arms[A['id']]; k = ARM_K * H / m['ref'] * A.get('s', 1)
            u, v = g['x0'] + hx_ * k, g['y0'] + hy_ * k
            th = math.radians(g['rot']); c, s_ = math.cos(th), math.sin(th); fx = -1 if g['flip'] else 1
            hand_pts[slot] = (c * fx * u - s_ * v + g['tx'], s_ * fx * u + c * v + g['ty'])
        for slot, key in (hold or {}).items():
            if not key or slot not in hand_pts:
                continue
            mt = PM[key]; im = self.prop_image(key)
            ph = mt['fh'] * FIG; ky = ph / im.height
            kx = ky * mt.get('wscale', .6 if mt['role'] == 'pole' else 1.0)   # icon poles are drawn chunky: slim them
            gx, gy = self._grip(im, mt)
            if mt['role'] == 'pole' and mt['fh'] >= .8:          # long pole stands on the ground at the feet
                gy = im.height - (b['h'] - hand_pts[slot][1]) / ky
                gx = self._grip(im, dict(grip=[None, gy / im.height]))[0]
            parts.append(('P' + slot, im, dict(tx=hand_pts[slot][0], ty=hand_pts[slot][1], rot=0, flip=False,
                                               x0=-gx * kx, y0=-gy * ky, w=im.width * kx, h=ph), 1.0))
        Q = []   # Workshop-style props: {at F|B|free, id, x, y (H from hand / from feet), s, rot, flip, front}
        for q in (props or []):
            if q['at'] != 'free' and q['at'] not in hand_pts: continue
            mt = PM.get(q['id'], {}); im = self.prop_image(q['id'])
            g0, g1 = (.5, .3) if mt.get('role') == 'wings' else (.5, .5) if mt.get('role') == 'halo' else \
                     ((mt['grip'][0] if mt['grip'][0] is not None else self._grip(im, dict(grip=[None, mt['grip'][1]]))[0] / im.width), mt['grip'][1]) if mt.get('grip') else (.5, 1)
            hH = (mt.get('fh') or .3) * FIG * q.get('s', 1); ww = im.width / im.height * hH
            ax, ay = (nx + q['x'] * H, b['h'] + q['y'] * H) if q['at'] == 'free' else (hand_pts[q['at']][0] + q['x'] * H, hand_pts[q['at']][1] + q['y'] * H)
            n = f'Q{len(Q)}'; Q.append((n, 2 if q.get('front') else 1 if q['at'] != 'free' else 0))
            parts.append((n, im, dict(tx=ax, ty=ay, rot=q.get('rot', 0), flip=q.get('flip', False), x0=-g0 * ww, y0=-g1 * hH, w=ww, h=hH), 1.0))
        if halo:
            im = self.prop_image(halo) if isinstance(halo, str) else drawn_halo(); d = hw * 1.25
            theta = math.radians(fit["rot"])
            radius_offset = hh * (.554 if head=="m-old-06" else .597)
            cy = hy - radius_offset*math.cos(theta)
            cx_halo = hx + radius_offset*math.sin(theta) + (.002*hw if head=="m-old-06" else 0)
            d=max(d,hh*1.12)*1.066
            parts.append(('halo', im, dict(tx=cx_halo, ty=cy, rot=fit['rot'], flip=False, x0=-d / 2, y0=-d * im.height / im.width / 2, w=d,
                                           h=d * im.height / im.width), 1.0))
        if wings:
            im = self.prop_image(wings); folded = 'folded' in wings
            wh = (.6 if folded else .62) * FIG; ww = im.width * wh / im.height
            # spread: base of the wing (lower left of the image) at the shoulder; folded: top of the wing rises above the shoulder
            ax, ay = (.25, .16) if folded else (.1, .86)
            dx, dy = (.62, -.7) if folded else (.28, .35)
            for side, flip in (('W1', False), ('W2', True)):
                sx = nx + (dx if not flip else -dx) * H
                parts.append((side, im, dict(tx=sx, ty=ny + dy * H, rot=0, flip=flip, x0=-ax * ww, y0=-ay * wh, w=ww, h=wh), .92 if flip else 1.0))
        # canvas bounds (body px), including rotated part corners
        pts = [(0, 0), (b['w'], b['h'])]
        for _, im, g, _ in parts:
            th = math.radians(g['rot']); c, s = math.cos(th), math.sin(th); fx = -1 if g['flip'] else 1
            for u, v in ((g['x0'], g['y0']), (g['x0'] + g['w'], g['y0']), (g['x0'], g['y0'] + g['h']), (g['x0'] + g['w'], g['y0'] + g['h'])):
                X, Y = fx * u, v
                pts.append((c * X - s * Y + g['tx'], s * X + c * Y + g['ty']))
        minx = min(p[0] for p in pts) - 6; miny = min(p[1] for p in pts) - 6; maxx = max(p[0] for p in pts) + 6; maxy = max(p[1] for p in pts) + 6
        ox, oy = -minx, -miny; S = scale
        W, Hh = int(math.ceil((maxx - minx) * S)), int(math.ceil((maxy - miny) * S))
        canvas = Image.new('RGBA', (W, Hh), (0, 0, 0, 0))

        def put(im, g, bright):
            M = self._matrix(g['tx'], g['ty'], g['rot'], g['flip'], g['x0'], g['y0'], g['w'], g['h'], im.width, im.height, S, ox, oy)
            inv = np.linalg.inv(M)
            layer = im.transform((W, Hh), Image.AFFINE, tuple(inv[:2].reshape(-1)), resample=Image.BICUBIC)
            if bright != 1.0:
                arr = np.array(layer).astype(np.float32); arr[..., :3] *= bright; layer = Image.fromarray(arr.clip(0, 255).astype(np.uint8), 'RGBA')
            canvas.alpha_composite(layer)

        P = {n: (im, g, br) for n, im, g, br in parts}
        order = [w for w in ('W2', 'W1') if w in P] + [n for n, L in Q if L == 0]
        def arm_with_prop(slot):
            mt = PM.get((hold or {}).get(slot) or '', {})
            pre = ['P' + slot] if 'P' + slot in P and not mt.get('front') else []
            post = ['P' + slot] if 'P' + slot in P and mt.get('front') else []
            return pre + [slot] + post
        if 'B' in P and not arms['B']['front']: order += arm_with_prop('B')
        if 'F' in P and not arms['F']['front']: order += arm_with_prop('F')
        if 'halo' in P: order.append('halo')
        if not fit['over']: order.append('head')
        order.append('body')
        if fit['over']: order.append('head')
        order += [n for n, L in Q if L == 1]
        if 'F' in P and arms['F']['front']: order += arm_with_prop('F')
        if 'B' in P and arms['B']['front']: order += arm_with_prop('B')
        order += [n for n, L in Q if L == 2]
        for n in order:
            if n == 'body':
                g = dict(tx=0, ty=0, rot=0, flip=False, x0=0, y0=0, w=b['w'], h=b['h'])
                put(bim, g, 1.0)
            else:
                put(*P[n])
        bbox = canvas.getbbox() or (0, 0, W, Hh)
        out = canvas.crop(bbox)
        if not info:
            return out
        to = lambda x, y: ((x + ox) * S - bbox[0], (y + oy) * S - bbox[1])
        return out, dict(feet=to(b['w'] / 2, b['h']), hands={k: to(*v) for k, v in hand_pts.items()},
                         H=H * S, seated=self.is_seated(body), head_top=to(hx, hy - hh))


# ---------------------------------------------------------------------- drawn halo
_HALO = None
def drawn_halo(n=640):
    """Herman: the cut-out halos look wrong, so halos are drawn: a flat gold disc behind the head, ink outline,
    darker rim band, an inner ring and a ring of punched dots (gold leaf, as in the manuscripts)."""
    global _HALO
    if _HALO is not None:
        return _HALO
    import cv2
    rng = np.random.default_rng(3); c = n // 2; r = int(n * .47)
    img = np.zeros((n, n, 4), np.uint8)
    base = np.zeros((n, n, 3), np.float32) + np.array([226, 176, 72], np.float32)
    g = cv2.resize(rng.random((n // 4, n // 4)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    base *= (.92 + .16 * g)[..., None]
    yy, xx = np.mgrid[0:n, 0:n]; dd = np.hypot(xx - c, yy - c)
    base *= np.where(dd > r * .86, .82, 1.0)[..., None]
    rgb = np.ascontiguousarray(np.clip(base, 0, 255).astype(np.uint8))
    cv2.circle(rgb, (c, c), int(r * .80), (150, 104, 40), 3, cv2.LINE_AA)
    for i in range(36):
        a = 2 * math.pi * i / 36
        cv2.circle(rgb, (int(c + r * .92 * math.cos(a)), int(c + r * .92 * math.sin(a))), 5, (120, 76, 30), -1, cv2.LINE_AA)
        cv2.circle(rgb, (int(c + r * .92 * math.cos(a) - 1), int(c + r * .92 * math.sin(a) - 1)), 2, (250, 232, 170), -1, cv2.LINE_AA)
    cv2.circle(rgb, (c, c), r, (58, 38, 26), 7, cv2.LINE_AA)
    img[..., :3] = rgb
    m = np.zeros((n, n), np.uint8); cv2.circle(m, (c, c), r + 3, 255, -1, cv2.LINE_AA); img[..., 3] = m
    _HALO = Image.fromarray(img, 'RGBA')
    return _HALO


# ---------------------------------------------------------------------- CLI
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    r = sp.add_parser('render'); r.add_argument('head'); r.add_argument('body'); r.add_argument('out')
    r.add_argument('--seed', type=int); r.add_argument('--scale', type=float, default=3)
    r.add_argument('--arm-right'); r.add_argument('--arm-left'); r.add_argument('--no-arms', action='store_true'); r.add_argument('--force', action='store_true')
    rd = sp.add_parser('random'); rd.add_argument('n', type=int); rd.add_argument('outdir'); rd.add_argument('--sex'); rd.add_argument('--robe', type=int); rd.add_argument('--role'); rd.add_argument('--seed', type=int, default=1); rd.add_argument('--scale', type=float, default=3)
    pr = sp.add_parser('pairs'); pr.add_argument('--sex'); pr.add_argument('--robe', type=int); pr.add_argument('--role'); pr.add_argument('--limit', type=int, default=50)
    sh = sp.add_parser('sheet'); sh.add_argument('dir'); sh.add_argument('--cols', type=int, default=6)
    a = ap.parse_args()
    k = Kit()
    if a.cmd == 'render':
        arms = {}
        if a.no_arms:
            arms = {'F': None, 'B': None}
        elif a.arm_right or a.arm_left:
            arms = {'F': k.make_arm('F', a.arm_right, a.body) if a.arm_right else None, 'B': k.make_arm('B', a.arm_left, a.body) if a.arm_left else None}
        else:
            arms = None
        k.render(a.head, a.body, arms=arms, seed=a.seed, scale=a.scale, allow_invalid=a.force).save(a.out)
        print('saved', a.out)
    elif a.cmd == 'random':
        rng = random.Random(a.seed); os.makedirs(a.outdir, exist_ok=True)
        allp = list(k.pairs(a.sex, a.robe, a.role)); rng.shuffle(allp)
        for i, (h, b) in enumerate(allp[:a.n]):
            p = os.path.join(a.outdir, f'{i:02d}_{h}__{b}.png')
            k.render(h, b, seed=a.seed * 1000 + i, scale=a.scale).save(p); print(p)
    elif a.cmd == 'pairs':
        for i, (h, b) in enumerate(k.pairs(a.sex, a.robe, a.role)):
            if i >= a.limit: break
            print(h, b)
    elif a.cmd == 'sheet':
        fs = sorted(f for f in os.listdir(a.dir) if f.endswith('.png') and not f.startswith('_'))
        ims = [Image.open(os.path.join(a.dir, f)).convert('RGBA') for f in fs]
        cw = max(i.width for i in ims); ch = max(i.height for i in ims); rows = math.ceil(len(ims) / a.cols)
        sheet = Image.new('RGBA', (cw * a.cols, ch * rows), (236, 226, 204, 255))
        for n, im in enumerate(ims):
            sheet.alpha_composite(im, ((n % a.cols) * cw + (cw - im.width) // 2, (n // a.cols) * ch + (ch - im.height)))
        sheet.save(os.path.join(a.dir, '_sheet.png')); print('sheet', len(ims))


if __name__ == '__main__':
    main()
