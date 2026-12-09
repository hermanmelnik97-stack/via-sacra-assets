// Via Sacra rig: фигура из деталей по суставам. Без зависимостей, canvas 2D.
// Детали и точки суставов приходят из cut.py (meta.json). Углы в градусах:
// 0 = рука висит вниз, плюс = вперёд и вверх (фигура смотрит вправо).

export async function loadSet(base) {
  const meta = await (await fetch(base + 'meta.json')).json();
  const img = {};
  await Promise.all(Object.entries(meta.parts).map(([k, p]) => new Promise(r => {
    const i = new Image(); i.onload = r; i.onerror = r; i.src = base + p.file; img[k] = i;
  })));
  return { meta, img };
}

export function loadImage(src) {
  return new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = src; });
}

const rad = d => d * Math.PI / 180;

export class Figure {
  // outfit, hands: результат loadSet; head: Image (из kit/heads)
  constructor(outfit, hands, head, o = {}) {
    this.o = outfit; this.h = hands; this.head = head;
    this.H = outfit.meta.H;
    this.headHeight = o.headHeight ?? 1.45;  // высота картинки головы с шеей, в H
    this.neckSink = o.neckSink ?? 0.30;      // насколько шея уходит под ворот, в H
    this.fit = o.fit || {};                  // ручная посадка головы: {dx, dy, scale, rot} в H и градусах
    this.shoulders = o.shoulders || null;    // ручные плечи: {F:[x,y], B:[x,y]} в пикселях торса
  }

  // нарисовать деталь так, чтобы её точка p оказалась в (0,0) текущей системы
  part(ctx, set, name, pivot, scale = 1) {
    const p = set.meta.parts[name]; if (!p) return;
    const [px, py] = p.pivots[pivot];
    ctx.drawImage(set.img[name], -px * scale, -py * scale, p.w * scale, p.h * scale);
  }

  arm(ctx, side, a) {
    const P = this.o.meta.parts, up = P.upper_arm.pivots, fo = P.forearm.pivots;
    const L1 = up.bottom[1] - up.top[1], L2 = fo.bottom[1] - fo.top[1];
    const hs = 1 / (this.h.meta.scale || 2);
    ctx.save();
    ctx.rotate(-rad(a.sh));
    this.part(ctx, this.o, 'upper_arm', 'top');
    ctx.translate(up.bottom[0] - up.top[0], L1);
    ctx.rotate(-rad(a.el));
    this.part(ctx, this.o, 'forearm', 'top');
    ctx.translate(fo.bottom[0] - fo.top[0], L2);
    ctx.rotate(-rad(a.wr || 0));
    if (a.flip) ctx.scale(-1, 1);
    this.part(ctx, this.h, a.hand || 'relaxed', 'wrist', hs);
    ctx.restore();
  }

  // точка торса -> экран (для ручек в мастерской; поза без наклона)
  torsoPoint(pose, px, py) {
    const P = this.o.meta.parts, s = pose.s ?? 1, robe = P['robe_' + (pose.robe || 'stand')], t = P.torso.pivots;
    const waistY = -(robe.pivots.ground - robe.pivots.waist[1]);
    return [pose.x + (px - t.waist[0]) * s, pose.y + (waistY + py - t.waist[1]) * s];
  }

  // pose: { x, y (точка на земле), s (масштаб), robe, lean, tilt, F:{sh,el,wr,hand}, B:{...}, bob }
  draw(ctx, pose) {
    const P = this.o.meta.parts, s = pose.s ?? 1;
    const robeName = 'robe_' + (pose.robe || 'stand');
    const robe = P[robeName], torso = { ...P.torso.pivots, ...(this.shoulders ? { shoulderF: this.shoulders.F, shoulderB: this.shoulders.B } : {}) };
    ctx.save();
    ctx.translate(pose.x, pose.y - (pose.bob || 0) * s);
    ctx.scale(s * (pose.mirror ? -1 : 1), s);
    // начало координат — точка на земле; талия над ней
    const waistY = -(robe.pivots.ground - robe.pivots.waist[1]);
    const wx = robe.pivots.waist[0];
    // торс вращается вокруг талии
    const T = (px, py) => {               // точка торса -> координаты относительно талии
      const dx = px - torso.waist[0], dy = py - torso.waist[1], r = -rad(pose.lean || 0);
      return [dx * Math.cos(r) - dy * Math.sin(r), dx * Math.sin(r) + dy * Math.cos(r)];
    };
    ctx.translate(0, waistY);

    // 1 дальняя рука (чуть темнее)
    const back = pose.B || { sh: -5, el: 5, hand: 'relaxed' };
    const [bx, by] = T(...torso.shoulderB);
    ctx.save(); ctx.translate(bx, by);
    ctx.filter = 'brightness(0.82)';
    this.arm(ctx, 'B', back); ctx.filter = 'none'; ctx.restore();

    // 2 низ одежды
    ctx.save(); ctx.translate(-0, 0);
    ctx.drawImage(this.o.img[robeName], -wx, -robe.pivots.waist[1], robe.w, robe.h);
    ctx.restore();

    // 3 голова (под торсом — край ворота закрывает срез шеи)
    const [nx, ny] = T(...torso.neck);
    const fit = { ...this.fit, ...(pose.headFit || {}) };
    const hh = this.headHeight * this.H * (fit.scale || 1), hk = hh / this.head.height, hw = this.head.width * hk;
    ctx.save(); ctx.translate(nx + (fit.dx || 0) * this.H, ny + this.neckSink * this.H + (fit.dy || 0) * this.H);
    ctx.rotate(-rad((pose.lean || 0) + (pose.tilt || 0) + (fit.rot || 0)));
    ctx.drawImage(this.head, -hw * (pose.headX ?? 0.5), -hh, hw, hh);
    ctx.restore();

    // 4 торс
    ctx.save(); ctx.rotate(-rad(pose.lean || 0));
    this.part(ctx, this.o, 'torso', 'waist');
    ctx.restore();

    // 5 ближняя рука
    const [fx, fy] = T(...torso.shoulderF);
    ctx.save(); ctx.translate(fx, fy);
    this.arm(ctx, 'F', pose.F || { sh: 5, el: 5, hand: 'relaxed' });
    ctx.restore();
    ctx.restore();
  }
}

// Готовые позы. t — время в секундах для анимированных.
export const POSES = {
  stand:   () => ({ robe: 'stand', F: { sh: 4, el: 6, hand: 'relaxed' }, B: { sh: -4, el: 4, hand: 'relaxed' } }),
  bless:   () => ({ robe: 'stand', F: { sh: 28, el: 112, hand: 'blessing' }, B: { sh: -2, el: 10, hand: 'relaxed' } }),
  point:   () => ({ robe: 'stand', lean: -3, F: { sh: 82, el: 4, hand: 'pointing' }, B: { sh: -3, el: 6, hand: 'relaxed' } }),
  open:    () => ({ robe: 'stand', F: { sh: 38, el: 14, hand: 'open' }, B: { sh: -28, el: -8, hand: 'open' } }),
  offer:   () => ({ robe: 'stand', lean: -4, F: { sh: 32, el: 40, hand: 'cupped' }, B: { sh: 22, el: 48, hand: 'cupped' } }),
  pray:    () => ({ robe: 'kneel', lean: -5, tilt: -8, F: { sh: 14, el: 118, hand: 'praying' }, B: { sh: 10, el: 118, hand: 'praying' } }),
  seated:  () => ({ robe: 'seat', F: { sh: 18, el: 62, hand: 'relaxed' }, B: { sh: 12, el: 62, hand: 'relaxed' } }),
  walk: t => {
    const ph = (t * 1.6) % 1, k = Math.sin(ph * 2 * Math.PI);
    return { robe: ph < .5 ? 'walk_a' : 'walk_b', bob: Math.abs(k) * 6, lean: -2,
      F: { sh: 14 * k, el: 10 + 6 * Math.max(0, k), hand: 'relaxed' }, B: { sh: -14 * k, el: 10, hand: 'relaxed' } };
  },
};

// Плавный переход между позами: числа смешиваются, кисть и низ одежды меняются на середине.
const ease = k => k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
export function mix(a, b, k) {
  k = ease(Math.max(0, Math.min(1, k)));
  const m = (x, y) => {
    if (typeof x === 'number' || typeof y === 'number') return (x ?? 0) + ((y ?? 0) - (x ?? 0)) * k;
    if (x && typeof x === 'object') { const o = {}; for (const key of new Set([...Object.keys(x), ...Object.keys(y || {})])) o[key] = m(x[key], y?.[key]); return o; }
    return k < .5 ? x : y;
  };
  return m(a, b);
}
