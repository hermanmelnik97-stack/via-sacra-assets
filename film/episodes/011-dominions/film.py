from choir import *
import choir as C

C.TITLES[:] = ['Dominions', 'Nine choirs', 'Dominions', 'The second triad', 'Contemplation', 'Ordering creation',
               'Thomas Aquinas', 'Summa Theologiae', 'No description', 'Dignity and authority',
               'Earthly affairs', 'Tomorrow: Virtues', 'Via Sacra']

def s0(f, i, t, u):
    S = full('sky', i, t, u, .03)
    S.rays(540, 730, 300, .4 * smooth((t - 2.6) / .8))
    host(S, t + 2, lit=1 if t > 2.6 else None)
    S.clouds(1350)
    return S.f

def s1(f, i, t, u):
    S = full('sky', i, t, u, .02)
    host(S, t * 2 + 1.2)
    S.clouds(1350)
    return S.f

def triad(S, t, names, y=930, h=410):
    for j, n in enumerate(names):
        S.creature(n, 228 + 312 * j, y + (90 if j != 1 else -150), h, a=1, phase=j, flicker=False)

def s3(f, i, t, u):
    S = full('gold', i, t, u)
    S.rays(540, 650, 420, .5)
    triad(S, t, ['virtue', 'dominion', 'power'])
    return S.f

def s4(f, i, t, u):
    S = full('sky', i, t, u)
    S.rays(540, 360, 300, .7)
    S.p('glory', 540, 330, 360, a=.9)
    for j, n in enumerate(['cherub', 'seraph', 'throne']):
        S.creature(n, 222 + 318 * j, 840 + (60 if j != 1 else -90), 320, phase=j)
    S.clouds(1330)
    return S.f

def s5(f, i, t, u):
    S = full('land', i, t, u)
    S.p('hill-trees', 260, 1250, 380); S.p('hill-trees', 830, 1260, 360, flip=True)
    S.p('castle-many-towers', 540, 1230, 340)
    for j, n in enumerate(['virtue', 'dominion', 'power']):
        S.creature(n, 222 + 318 * j, 560 + (60 if j != 1 else -110), 380, phase=j, flicker=False)
    return S.f

def s6(f, i, t, u):
    S = full('meadow', i, t, u)
    S.rays(760, 420, 260, .5 * smooth((t - 1.8) / .8))
    S.creature('dominion', 760, 440, 520, a=smooth((t - 1.8) / .8), flicker=False)
    S.clouds(1240, .8)
    S.p('lectern', 520, 1430, 380, anchor=1)
    S.fig('Q', 300, 1452, 820, shadow=False)
    return S.f

def s7(f, i, t, u):
    S = Shot(f, i, t)
    S.creature('dominion', 540, 867, 660, flicker=False)
    return S.f

def s8(f, i, t, u):
    S = full('gold', i, t, u)
    k = smooth((t - .3) / 2.4)
    S.creature('dominion', 540, 720, 880, a=.25 + .75 * k, flicker=False)
    return S.f

def s9(f, i, t, u):
    S = full('gold', i, t, u, .07)
    S.creature('dominion', 540, 720, 960, flicker=False)
    S.sparkle(355, 380, 46); S.sparkle(838, 610, 52, 1.4)
    return S.f

def s10(f, i, t, u):
    S = full('land', i, t, u)
    S.p('hill-trees', 260, 1250, 380); S.p('hill-trees', 830, 1260, 360, flip=True)
    S.p('castle-many-towers', 540, 1230, 340)
    S.creature('dominion', 540, 330, 400, flicker=False)
    S.creature('virtue', 250, 700, 300, a=smooth((t - 2) / .6), phase=1, flicker=False)
    S.creature('power', 830, 700, 300, a=smooth((t - 2.4) / .6), phase=2, flicker=False)
    return S.f

def s11(f, i, t, u):
    S = full('sky', i, t, u, .05)
    S.rays(540, 760, 420, .35)
    S.creature('virtue', 540, 780, 900, flicker=False)
    S.clouds(1340)
    return S.f

C.SCENES.update({0: s0, 1: s1, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10, 11: s11, 12: s11})
folio(7, 'Summa Theologiae I, 108', 'Dominions', ['magine a choir', 'concerned with the', 'coordination of', 'divine service.'], 'I', red=(3,))

if __name__ == '__main__': run()
