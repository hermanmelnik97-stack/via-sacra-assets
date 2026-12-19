from choir import *
import choir as C

C.TITLES[:] = ['Virtues', 'Nine choirs', 'Virtues', 'Dominions', 'Divine power', 'Thomas Aquinas',
               'The created world', 'Miracles', 'Scripture', 'In art', 'The middle triad',
               'Tomorrow: Powers', 'Via Sacra']

def world(S, t):
    S.p('river', 540, 1330, 260, a=.95)
    S.p('hill-trees', 230, 1250, 380); S.p('hill-cypresses', 860, 1250, 340, flip=True)

def s0(f, i, t, u):
    S = full('meadow', i, t, u, .06)
    S.rays(540, 560, 360, .55)
    world(S, t)
    S.creature('virtue', 540, 600, 880, flicker=False)
    S.sparkle(700, 360, 52); S.sparkle(330, 520, 34, 2)
    return S.f

def s1(f, i, t, u):
    S = full('sky', i, t, u, .02)
    host(S, t * 2 + 1.2)
    S.clouds(1350)
    return S.f

def s3(f, i, t, u):
    S = full('gold', i, t, u)
    S.rays(540, 600, 400, .45)
    S.creature('dominion', 540, 640, 760, flicker=False)
    for j, n in enumerate(['virtue', 'power']):
        S.creature(n, 210 + 660 * j, 1160, 320, a=smooth((t - 2.3 - .3 * j) / .5), phase=j, flicker=False)
    return S.f

def s4(f, i, t, u):
    S = full('sky', i, t, u, .05)
    S.rays(620, 560, 300 + 60 * smooth(u), .6)
    S.creature('virtue', 540, 720, 900, flicker=False)
    S.sparkle(760, 520, 60)
    S.clouds(1340)
    return S.f

def s5(f, i, t, u):
    S = full('meadow', i, t, u)
    S.rays(760, 420, 260, .5 * smooth((t - 1.6) / .8))
    S.creature('virtue', 760, 440, 520, a=smooth((t - 1.6) / .8), flicker=False)
    S.clouds(1240, .8)
    S.p('lectern', 520, 1430, 380, anchor=1)
    S.fig('Q', 300, 1452, 820, shadow=False)
    return S.f

def s6(f, i, t, u):
    S = full('land', i, t, u)
    world(S, t)
    S.p('cloud', 256 + 20 * t, 829, 172); S.p('cloud', 816 - 12 * t, 851, 169)
    S.creature('virtue', 540, 430, 560, flicker=False)
    return S.f

def s7(f, i, t, u):
    S = full('meadow', i, t, u)
    world(S, t)
    S.p('cloud-rays', 540, 420, 520, a=smooth(t / .8))
    S.creature('virtue', 540, 700, 520, flicker=False)
    S.sparkle(400, 820, 44); S.sparkle(690, 600, 52, 1.1); S.sparkle(560, 980, 38, 2.2)
    return S.f

def s8(f, i, t, u):
    S = Shot(f, i, t)
    S.creature('virtue', 540, 867, 660, flicker=False)
    return S.f

def s9(f, i, t, u):
    S = full('wine', i, t, u)
    S.p('illuminated-book', 540, 1210, 340, a=.5 + .5 * smooth(t / .6))
    S.creature('virtue', 540, 560, 700, a=.5 + .5 * smooth((t - .2) / .6), flicker=False)
    return S.f

def s10(f, i, t, u):
    S = full('gold', i, t, u)
    S.rays(540, 650, 420, .5)
    for j, n in enumerate(['dominion', 'virtue', 'power']):
        S.creature(n, 228 + 312 * j, 930 + (90 if j != 1 else -150), 410, a=1, phase=j, flicker=False)
    return S.f

def s11(f, i, t, u):
    S = full('dusk', i, t, u, .05)
    S.creature('power', 540, 780, 900, flicker=False)
    S.clouds(1340)
    return S.f

C.SCENES.update({0: s0, 1: s1, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10, 11: s11, 12: s11})
folio(8, 'Scripture and tradition', 'Virtues', ['cripture provides no', 'detailed description', 'of their appearance.'], 'S', red=(2,))

if __name__ == '__main__': run()
