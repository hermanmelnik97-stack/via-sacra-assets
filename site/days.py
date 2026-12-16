"""What the page says about each day: the saint or feast in a few plain lines, the O Antiphon, the table, and what we wait for.
Only facts we can stand behind; where a day has no tradition of its own, the season speaks."""
import datetime as dt

ABOUT = {
    '12-11': "Pope from 366 to 384. He asked Saint Jerome to revise the Latin Bible, the work that became the Vulgate, and wrote verses for the tombs of the Roman martyrs.",
    '12-12': "In December 1531 Our Lady appeared to Saint Juan Diego on the hill of Tepeyac, near Mexico City. Her image on his cloak is kept in the basilica there.",
    '12-13': "A young Christian of Syracuse in Sicily, martyred in 304. Her name comes from lux, light, and her feast falls in the darkest weeks of the year.",
    '12-14': "Carmelite friar and poet, who worked with Saint Teresa of Avila to reform their order. He wrote The Dark Night of the Soul and is a Doctor of the Church.",
    '12-16': "Holy Roman Empress, crowned in Rome in 962. As a widow she gave her wealth to the poor and founded monasteries. She died at Selz in Alsace in 999.",
    '12-17': "From tonight until 23 December the Church sings the O Antiphons at Vespers, one ancient title of Christ each evening.",
    '12-18': "The second O Antiphon calls on the God who spoke to Moses from the burning bush and gave the Law on Sinai.",
    '12-19': "The third O Antiphon: Christ as the shoot from the root of Jesse, the father of King David.",
    '12-20': "The fourth O Antiphon: Christ as the key of David, who opens what no one can shut.",
    '12-21': "The fifth O Antiphon, sung near the longest night of the year: Christ as the dawn, the sun of justice.",
    '12-22': "The sixth O Antiphon: Christ as the king the nations long for, the cornerstone that joins them into one.",
    '12-23': "The last O Antiphon: Emmanuel, God with us. Read backwards, the first letters of the seven Latin titles spell ERO CRAS, 'tomorrow I will come'.",
    '12-24': "The last day of Advent. Christmas begins tonight with the Vigil Mass and the Mass at midnight.",
    '12-25': "The birth of Jesus Christ in Bethlehem. The Christmas season runs from today to the Baptism of the Lord.",
    '12-26': "A deacon of the Church in Jerusalem, stoned to death for his faith, the first Christian martyr. His story is told in the Acts of the Apostles, chapters 6 and 7.",
    '12-27': "The beloved disciple, who stood at the foot of the Cross and wrote the fourth Gospel.",
    '12-28': "The children of Bethlehem killed by King Herod, who sought the newborn Christ (Matthew 2:16).",
    '12-29': "Archbishop of Canterbury, killed in his own cathedral in 1170 for defending the freedom of the Church against King Henry II.",
    '12-31': "Pope from 314 to 335, in the years when the Emperor Constantine ended the persecution of Christians.",
    '01-01': "The octave day of Christmas honours Mary as Mother of God. It is also the World Day of Peace.",
    '01-02': "Two bishops of Cappadocia in the 4th century and lifelong friends, Doctors of the Church who defended the faith in the Trinity.",
    '01-03': "The Church honours the name given to the Child: Jesus, 'God saves'.",
    '01-06': "The Magi from the East find the Child and offer gold, frankincense and myrrh. In some countries the Epiphany is kept on the nearest Sunday.",
    '01-07': "Dominican friar and lawyer of Barcelona, who compiled the Decretals of Pope Gregory IX, the Church's law for centuries.",
    'holy-family': "The Sunday after Christmas honours Jesus, Mary and Joseph as a family, in Nazareth.",
    'baptism': "Jesus is baptised by John in the Jordan. The Christmas season ends today.",
}

ANTIPHON = {
    '12-17': ('O Sapientia', 'O Wisdom, coming forth from the mouth of the Most High, reaching from end to end and ordering all things mightily and sweetly: come, and teach us the way of prudence.'),
    '12-18': ('O Adonai', 'O Adonai, leader of the house of Israel, who appeared to Moses in the fire of the burning bush and gave him the law on Sinai: come, and redeem us with outstretched arm.'),
    '12-19': ('O Radix Jesse', 'O Root of Jesse, standing as a sign for the peoples, before whom kings shall keep silent and to whom the nations shall pray: come to deliver us, and delay no longer.'),
    '12-20': ('O Clavis David', 'O Key of David, sceptre of the house of Israel, you open and no one shuts, you shut and no one opens: come, and lead the prisoner out of the prison house, who sits in darkness and the shadow of death.'),
    '12-21': ('O Oriens', 'O Dayspring, splendour of light eternal and sun of justice: come, and give light to those who sit in darkness and the shadow of death.'),
    '12-22': ('O Rex Gentium', 'O King of the nations and their desire, the cornerstone who makes both one: come, and save the human race, which you fashioned from clay.'),
    '12-23': ('O Emmanuel', 'O Emmanuel, our King and Lawgiver, the hope of the nations and their Saviour: come, and save us, O Lord our God.'),
}

DISH = {
    '12-06': ('Speculaas', 'Spiced biscuits pressed in wooden moulds, baked for Saint Nicholas in the Netherlands and Belgium.'),
    '12-13': ('Lussekatter', 'Saffron buns in an S shape, eaten on Saint Lucy\'s morning in Sweden.'),
    '12-24': ('A meatless Christmas Eve supper', 'In Poland the Wigilia supper of twelve meatless dishes; in Italian-American homes the Feast of the Seven Fishes.'),
    '12-25': ('Panettone', 'The tall sweet bread of Milan, now on Christmas tables across the world.'),
    '12-26': ('Canelons de Sant Esteve', 'In Catalonia, cannelloni filled with the meat left from Christmas Day.'),
    '12-31': ('Cotechino with lentils', 'Eaten in Italy on the last night of the year; the lentils stand for coins and good fortune.'),
    '01-02': ('Vasilopita', 'Saint Basil\'s cake of the Greek tradition, baked with a coin inside.'),
    '01-06': ('King cake', 'The galette des rois in France, the rosca de reyes in Spain and Mexico, with a small figure hidden inside.'),
}
SEASON_DISH = {
    'Advent': ('Lebkuchen', 'Spiced honey cakes baked through Advent in Germany since the Middle Ages, when monastery bakers made them.'),
    'Christmas': ('Mince pies', 'Small spiced pies eaten through the twelve days of Christmas in England.'),
    'Lent': ('A simple meatless table', 'Lent is a season of fasting; on Fridays Catholics abstain from meat.'),
    'Easter': ('Easter bread', 'Sweet breads of the season: the colomba in Italy, kulich in the East, hot cross buns in England.'),
}
SEASON_ABOUT = {
    'Advent': 'Advent: four weeks of waiting for the coming of Christ, at Christmas and at the end of time.',
    'Christmas': 'The Christmas season, from Christmas Day to the Baptism of the Lord.',
    'Lent': 'Lent: forty days of prayer, fasting and almsgiving before Easter.',
    'Easter': 'The fifty days of Easter, from Easter Sunday to Pentecost.',
    'Ordinary Time': 'Ordinary Time, when the Church follows the life and teaching of Christ week by week.',
}

def awaiting(d, easter, ash, pent):
    y = d.year
    marks = [(dt.date(y, 12, 25), 'Christmas'), (dt.date(y + 1, 1, 6), 'the Epiphany'), (dt.date(y, 1, 6), 'the Epiphany'),
             (ash, 'Ash Wednesday'), (easter, 'Easter'), (pent, 'Pentecost')]
    nxt = sorted((m for m in marks if m[0] > d), key=lambda m: m[0])
    if not nxt: return None
    day, name = nxt[0]; n = (day - d).days
    return f"{n} day{'s' if n != 1 else ''} to {name}"
