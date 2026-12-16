"""The Church's day for the calendar arch: season, feast or saint, fast, and the kit figure for each.

Figures are kit specs: head, body, hold {F: right hand (viewer-left), B: left hand}, ps (prop size factor),
wings, halo. A spec with 'prop' only shows that prop (the Holy Name, for example).
Feasts and the season outrank the saint of the day (Advent Sundays, 17-24 December, Christmas, Holy Family, Epiphany).
"""
import datetime as dt

ORD = ['', 'First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth', 'Ninth', 'Tenth', 'Eleventh', 'Twelfth',
       'Thirteenth', 'Fourteenth', 'Fifteenth', 'Sixteenth', 'Seventeenth', 'Eighteenth', 'Nineteenth', 'Twentieth'] + \
      ['Twenty-' + w.lower() for w in ['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth', 'Ninth']] + \
      ['Thirtieth', 'Thirty-first', 'Thirty-second', 'Thirty-third', 'Thirty-fourth']
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']

# ------------------------------------------------------------------ figures
F = dict
POPE = lambda h: F(head=h, body='s10-00', hold={'B': 'saint-symbols/patriarchal-cross'}, ps=1.0)
BISHOP = lambda h, b=None: F(head=h, body='s3-03', hold={'B': 'liturgy-passion/crozier', **({'F': b} if b else {})}, ps=1.0)
PROPHET = lambda h, thing, ps=1.3: F(head=h, body='s5-00', hold={'B': thing}, ps=ps)
MARY = F(head='w-04', body='s2-00', hold={'B': 'liturgy-passion/lily'}, ps=1.0)
ANGEL = F(head='m-young-01', body='s1-00', hold={'B': 'household/scroll'}, ps=1.3, wings='wings/wing-folded-a-gold')

SEASON_FIG = {
    'Advent': (F(**PROPHET('m-old-06', 'household/scroll')), 'Isaias propheta'),
    'Christmas': (ANGEL, 'Gloria in excelsis'),
    'Lent': (F(head='m-old-04', body='s3-04', hold={'B': 'liturgy-passion/crucifix'}, ps=1.0), 'Tempus paenitentiae'),
    'Easter': (F(head='m-young-04', body='s1-02', hold={'F': 'liturgy-passion/palm'}, ps=1.0, wings='wings/wing-spread-a-gold'), 'Alleluia'),
    'Ordinary Time': (F(head='m-mix-05', body='s3-01', hold={'B': 'household/book-open'}, ps=1.0), 'Tempus per annum'),
}

# month-day -> (title, rank, colour or None, figure). rank: S solemnity, F feast, M memorial, m optional / martyrology
SAINTS = {
    '12-03': ('Saint Francis Xavier', 'M', None, F(head='m-mix-12', body='s10-02', hold={'B': 'liturgy-passion/crucifix'}, ps=1.0)),
    '12-06': ('Saint Nicholas', 'm', None, BISHOP('m-old-09', 'saint-symbols/money-bag')),
    '12-07': ('Saint Ambrose', 'M', None, BISHOP('m-old-04', 'household/book-closed')),
    '12-08': ('The Immaculate Conception', 'S', 'white', MARY),
    '12-11': ('Saint Damasus, pope', 'm', None, POPE('m-old-03')),
    '12-12': ('Our Lady of Guadalupe', 'm', 'white', F(MARY, hold={'B': 'saint-symbols/rose'})),
    '12-13': ('Saint Lucy', 'M', 'red', F(head='w-06', body='s9-03', hold={'B': 'household/oil-lamp', 'F': 'liturgy-passion/palm'}, ps=1.0)),
    '12-14': ('Saint John of the Cross', 'M', None, F(head='m-mix-05', body='s3-01', hold={'B': 'liturgy-passion/crucifix'}, ps=1.0)),
    '12-16': ('Saint Adelaide', 'm', None, F(head='w-11', body='s4-03', hold={'B': 'saint-symbols/church'}, ps=.32)),
    '12-17': ('O Sapientia', 'O', None, PROPHET('m-old-06', 'household/scroll')),
    '12-18': ('O Adonai', 'O', None, PROPHET('m-old-01', 'liturgy-passion/tablets-of-law', .9)),
    '12-19': ('O Radix Jesse', 'O', None, PROPHET('m-old-09', 'household/scroll')),
    '12-20': ('O Clavis David', 'O', None, F(head='m-old-05', body='s1-04', hold={'B': 'liturgy-passion/keys-crossed'}, ps=1.0)),
    '12-21': ('O Oriens', 'O', None, F(prop='saint-symbols/ihs-sunburst')),
    '12-22': ('O Rex Gentium', 'O', None, F(head='m-old-02', body='s12-00', hold={'F': 'saint-symbols/fleur-de-lis-sceptre'}, ps=1.0)),
    '12-23': ('O Emmanuel', 'O', None, PROPHET('m-old-06', 'household/scroll')),
    '12-24': ('Christmas Eve', 'O', None, ANGEL),
    '12-25': ('The Nativity of the Lord', 'S', 'white', F(ANGEL, hold={'B': 'household/scroll'})),
    '12-26': ('Saint Stephen, first martyr', 'F', 'red', F(head='m-young-03', body='s10-01', hold={'F': 'liturgy-passion/palm', 'B': 'liturgy-passion/stone'}, ps=1.0)),
    '12-27': ('Saint John, Apostle', 'F', 'white', F(head='m-young-02', body='s1-00', hold={'B': 'liturgy-passion/chalice'}, ps=1.1)),
    '12-28': ('The Holy Innocents', 'F', 'red', F(head='child-03', body='s20-01', hold={'F': 'liturgy-passion/palm'}, ps=.8)),
    '12-29': ('Saint Thomas Becket', 'm', 'red', BISHOP('m-old-10', 'liturgy-passion/sword')),
    '12-31': ('Saint Sylvester, pope', 'm', None, POPE('m-old-07')),
    '01-01': ('Mary, Mother of God', 'S', 'white', MARY),
    '01-02': ('Saints Basil and Gregory', 'M', None, BISHOP('m-old-11', 'household/book-closed')),
    '01-03': ('The Most Holy Name of Jesus', 'm', None, F(prop='saint-symbols/ihs-sunburst')),
    '01-06': ('The Epiphany of the Lord', 'S', 'white', F(head='m-old-02', body='s12-00', hold={'B': 'household/goblet'}, ps=1.4)),
    '01-07': ('Saint Raymond of Penyafort', 'm', None, F(head='m-mix-15', body='s10-03', hold={'B': 'household/book-closed'}, ps=1.0)),
}
HOLY_FAMILY = ('The Holy Family', 'F', 'white', F(head='m-old-08', body='s3-00', hold={'B': 'liturgy-passion/lily'}, ps=1.0))
BAPTISM = ('The Baptism of the Lord', 'F', 'white', F(head='m-old-04', body='s6-04', hold={'B': 'liturgy-passion/scallop-shell'}, ps=1.2))

# ------------------------------------------------------------------ the year
def easter(y):
    a, b, c = y % 19, y // 100, y % 100; d, e = b // 4, b % 4; f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30; i, k = c // 4, c % 4; l = (32 + 2 * e + 2 * i - h - k) % 7; m = (a + 11 * h + 22 * l) // 451
    return dt.date(y, (h + l - 7 * m + 114) // 31, (h + l - 7 * m + 114) % 31 + 1)

def advent1(y):
    x = dt.date(y, 12, 25); return x - dt.timedelta(28 if x.isoweekday() == 7 else 21 + x.isoweekday())

def baptism(y):
    j6 = dt.date(y, 1, 6); return j6 + dt.timedelta((6 - j6.weekday()) % 7 or 7)

def holy_family(y):
    for d in range(26, 32):
        if dt.date(y, 12, d).isoweekday() == 7: return dt.date(y, 12, d)
    return dt.date(y, 12, 30)

def day_info(d):
    """season, week, name of the day, colour, feast (title, rank, figure) and fast for one date"""
    y = d.year; E = easter(y); ash = E - dt.timedelta(46); pent = E + dt.timedelta(49); A = advent1(y); bap = baptism(y)
    sun = d.isoweekday() == 7; wk = 0
    if A <= d < dt.date(y, 12, 25):
        season = 'Advent'; wk = (d - A).days // 7 + 1; colour = 'rose' if sun and wk == 3 else 'violet'
        name = f'{ORD[wk]} Sunday of Advent' if sun else f'{ORD[wk]} week of Advent'
    elif d >= dt.date(y, 12, 25) or d <= bap:
        season = 'Christmas'; colour = 'white'
        name = 'Christmas Day' if (d.month, d.day) == (12, 25) else 'Octave of Christmas' if (d.month == 12 or d.day == 1) else 'Christmas season'
    elif ash <= d < E:
        season = 'Lent'; colour = 'violet'; wk = ((d - ash).days - 4) // 7 + 1
        if d == ash: name = 'Ash Wednesday'
        elif d == E - dt.timedelta(7): name, colour = 'Palm Sunday', 'red'
        elif d > E - dt.timedelta(7): name = 'Holy Week'
        else: name = f'{ORD[wk]} Sunday of Lent' if sun else (f'{ORD[wk]} week of Lent' if wk >= 1 else 'After Ash Wednesday')
        if sun and wk == 4: colour = 'rose'
        if d == E - dt.timedelta(2): name, colour = 'Good Friday', 'red'
    elif E <= d <= pent:
        season = 'Easter'; colour = 'white'; wk = (d - E).days // 7 + 1
        name = 'Easter Sunday' if d == E else 'Pentecost' if d == pent else (f'{ORD[wk]} Sunday of Easter' if sun else f'{ORD[wk]} week of Easter')
        if d == pent: colour = 'red'
    else:
        season = 'Ordinary Time'; colour = 'green'
        K = A - dt.timedelta(7)
        wk = (d - bap).days // 7 + 1 if d < ash else 34 - max(0, -(-(K - d).days // 7))
        name = f'{ORD[wk]} Sunday in Ordinary Time' if sun else f'{ORD[wk]} week in Ordinary Time'
    key = d.strftime('%m-%d')
    feast = SAINTS.get(key)
    if d == holy_family(y if d.month == 12 else y - 1) and d.month == 12: feast = HOLY_FAMILY
    if d == bap and d.month == 1: feast = BAPTISM
    # Advent Sundays outrank every saint; 17-24 December are the O Antiphon days
    if feast and sun and season in ('Advent', 'Lent') and feast[1] != 'S': feast = None
    if feast and feast[2]: colour = feast[2]
    if d == E - dt.timedelta(2) or d == ash: fast = 'Fast and abstinence'
    elif d.isoweekday() == 5 and not (feast and feast[1] == 'S') and not (season == 'Christmas' and d <= dt.date(y, 12, 31) and d >= dt.date(y, 12, 25) and d.day == 25):
        fast = 'Friday abstinence'
    else: fast = 'No fast today'
    red_letter = sun or bool(feast and feast[1] in ('S', 'F')) or d in (ash, E, pent)
    return dict(season=season, week=wk, name=name, colour=colour, feast=feast, fast=fast, red=red_letter, sunday=sun,
                weekday=d.strftime('%A'))

# the season's second figure, for days with no saint or feast
SEASON_FIG2 = {
    'Advent': (BAPTISM[3], 'Iohannes Baptista'),
    'Christmas': (F(head='m-mix-20', body='s15-00', hold={'B': 'weapons-tools/shepherd-crook'}, ps=1.0, halo=False), 'Pastores'),
    'Lent': (F(head='w-07', body='s2-00', hold={'B': 'liturgy-passion/ointment-jar'}, ps=1.4), 'Maria Magdalena'),
    'Easter': (F(head='w-07', body='s2-00', hold={'B': 'liturgy-passion/ointment-jar'}, ps=1.4), 'Maria Magdalena'),
    'Ordinary Time': (F(head='m-old-12', body='s3-00', hold={'B': 'household/scroll'}, ps=1.3), 'Doctores Ecclesiae'),
}
