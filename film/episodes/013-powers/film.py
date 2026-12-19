from choir import *
import choir as C

C.TITLES[:] = ['Powers', 'One choir', 'Nine choirs', 'Powers', 'Colossians 1:16', 'Ephesians 6:12',
               'One word, two sides', 'The middle triad', 'Thomas Aquinas', 'Restraining evil',
               'Scripture', 'A mosaic in Venice', 'Tomorrow: Principalities', 'Via Sacra']
DEVIL = 'demons/devil-trident'

def bound(S, t, x, y, h, dx=0):
    """the power standing over a chained devil"""
    S.creature('power', x, y, h, flicker=False)
    S.creature(DEVIL, x + dx + .02 * h, y + .62 * h, .42 * h, bob=3, phase=2, flicker=False)
    S.p('chain-shackle', x + dx - .1 * h, y + .8 * h, .2 * h, rot=-8)

def s0(f, i, t, u):
    S = full('dusk', i, t, u, .07)
    S.rays(540, 560, 340, .35)
    bound(S, t, 540, 520, 820)
    return S.f

def s1(f, i, t, u):
    S = full('gold', i, t, u)
    S.rays(540, 640, 460, .55)
    S.creature('power', 540, 700, 980, flicker=False)
    return S.f

def s2(f, i, t, u):
    S = full('sky', i, t, u, .02)
    host(S, t * 2 + 1.2, lit=1 if t > 1.2 else None)
    S.clouds(1350)
    return S.f

def s4(f, i, t, u):
    S = full('meadow', i, t, u)
    S.rays(770, 420, 260, .45)
    S.creature('power', 770, 440, 470, a=smooth((t - 1.2) / .7), flicker=False)
    S.clouds(1240, .8)
    S.fig('P', 300, 1452, 860, shadow=False)
    return S.f

def s5(f, i, t, u):
    S = full('dusk', i, t, u)
    S.creature('demons/fly-demon', 790, 400, 300, a=.85 * smooth((t - 1.6) / .6), phase=1, flicker=False)
    S.creature(DEVIL, 720, 740, 300, a=.85 * smooth((t - 2.1) / .6), phase=2, flicker=False)
    S.fig('P', 300, 1452, 860, shadow=False)
    return S.f

def s6(f, i, t, u):
    S = Shot(f, i, t)
    S.creature('power', 340, 860, 520, flicker=False)
    S.creature(DEVIL, 745, 930, 280, a=smooth((t - 1.8) / .6), phase=2, flicker=False)
    return S.f

def s7(f, i, t, u):
    S = full('gold', i, t, u)
    S.rays(540, 650, 420, .5)
    for j, n in enumerate(['dominion', 'virtue', 'power']):
        S.creature(n, 228 + 312 * j, 930 + (90 if j != 1 else -150), 410, a=(.45 if j < 2 else 1) * 1, phase=j, flicker=False)
    return S.f

def s8(f, i, t, u):
    S = full('meadow', i, t, u)
    S.rays(760, 420, 260, .5 * smooth((t - 1.4) / .8))
    S.creature('power', 760, 440, 500, a=smooth((t - 1.4) / .8), flicker=False)
    S.clouds(1240, .8)
    S.p('lectern', 520, 1430, 380, anchor=1)
    S.fig('Q', 300, 1452, 820, shadow=False)
    return S.f

def s9(f, i, t, u):
    S = full('dusk', i, t, u, .05)
    k = smooth((t - 1.8) / 1.2)
    S.creature('power', 540, 520, 760, flicker=False)
    S.creature(DEVIL, 560 + 160 * (1 - k), 1020 + 60 * (1 - k), 330, phase=2, flicker=False)
    S.p('chain-shackle', 470, 1140, 150, rot=-8, a=k)
    return S.f

def s10(f, i, t, u):
    S = full('gold', i, t, u)
    S.creature('power', 540, 720, 900, a=.25 + .75 * smooth((t - .2) / 1.8), flicker=False)
    return S.f

def s11(f, i, t, u):
    S = full('gold', i, t, u, .06)
    bound(S, t, 540, 520, 800)
    S.sparkle(330, 300, 40); S.sparkle(760, 470, 46, 1.3)
    return S.f

def s12(f, i, t, u):
    S = full('land', i, t, u, .05)
    S.p('hill-trees', 230, 1250, 360); S.p('hill-trees', 860, 1260, 340, flip=True)
    S.p('castle-many-towers', 540, 1240, 300)
    S.creature('principality', 540, 600, 760, flicker=False)
    return S.f

C.SCENES.update({0: s0, 1: s1, 2: s2, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10, 11: s11, 12: s12, 13: s12})
folio(6, 'Ephesians 6:12', 'One word', ['he same word can name', 'angels who serve God', 'and spirits who', 'oppose him.'], 'T', red=(1, 3))

if __name__ == '__main__': run()
