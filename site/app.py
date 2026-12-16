"""Via Sacra daily calendar: today's painted arch, what the day is in the Church, and an email signup."""
import os, sys, re, html, threading, datetime as dt, sqlite3
from zoneinfo import ZoneInfo
from flask import Flask, Response, request, jsonify, send_from_directory, abort

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'film')); sys.path.insert(0, HERE)
from calendar_data import day_info, easter, holy_family, baptism
import days as D

TZ = ZoneInfo(os.environ.get('SITE_TZ', 'Europe/Rome'))
CACHE = os.environ.get('ARCH_CACHE', '/tmp/arch'); os.makedirs(CACHE, exist_ok=True)
app = Flask(__name__, static_folder=os.path.join(HERE, 'static'), static_url_path='/static')
esc = html.escape
COLOUR_HEX = dict(violet='#5b4680', rose='#c27a8e', white='#b99a52', red='#a3281c', green='#3f6b45')

# ---------------------------------------------------------------- arch images, painted by the engine and kept per two hours
_lock = threading.Lock()
def bucket(h): return (int(h) // 2) * 2 + 1
def arch_path(d, b): return os.path.join(CACHE, f'{d.isoformat()}-{b:02d}.webp')
def paint(d, b):
    p = arch_path(d, b)
    if os.path.exists(p): return p
    with _lock:
        if os.path.exists(p): return p
        import arch
        from PIL import Image
        im = Image.fromarray(arch.paint(d, b + .0))
        tmp = p + '.tmp'; im.save(tmp, 'WEBP', quality=86, method=4); os.replace(tmp, p)
    return p

@app.route('/arch/<date>-<int:b>.webp')
def arch_img(date, b):
    try: d = dt.date.fromisoformat(date)
    except ValueError: abort(404)
    if b not in range(1, 24, 2): abort(404)
    r = send_from_directory(CACHE, os.path.basename(paint(d, b)), mimetype='image/webp')
    r.headers['Cache-Control'] = 'public, max-age=86400'
    return r

# ---------------------------------------------------------------- subscribers
DB_URL = os.environ.get('DATABASE_URL')
def db():
    if DB_URL:
        import psycopg
        c = psycopg.connect(DB_URL, autocommit=True)
        c.execute('create table if not exists subscribers (email text primary key, created_at timestamptz default now(), source text)')
        return c, '%s'
    os.makedirs('/data', exist_ok=True)
    c = sqlite3.connect('/data/subscribers.db', isolation_level=None)
    c.execute('create table if not exists subscribers (email text primary key, created_at text default current_timestamp, source text)')
    return c, '?'

EMAIL = re.compile(r'^[^@\s]{1,64}@[^@\s]{1,190}\.[A-Za-z]{2,}$')
@app.post('/subscribe')
def subscribe():
    data = request.get_json(silent=True) or request.form
    email = (data.get('email') or '').strip().lower()
    if not EMAIL.match(email): return jsonify(ok=False, error='Please check the address.'), 400
    c, ph = db()
    try: c.execute(f'insert into subscribers (email, source) values ({ph}, {ph}) on conflict (email) do nothing', (email, 'calendar'))
    finally: c.close()
    return jsonify(ok=True)

@app.get('/health')
def health(): return 'ok'

# ---------------------------------------------------------------- the page
def facts(d):
    i = day_info(d); y = d.year; E = easter(y); key = d.strftime('%m-%d')
    title = i['feast'][0] if i['feast'] else i['name']
    if i['feast'] and i['feast'] in (None,): pass
    about_key = 'holy-family' if (i['feast'] and i['feast'][0] == 'The Holy Family') else 'baptism' if (i['feast'] and i['feast'][0] == 'The Baptism of the Lord') else key
    about = D.ABOUT.get(about_key) if i['feast'] else None
    dish = D.DISH.get(key) or D.SEASON_DISH.get(i['season'])
    ant = D.ANTIPHON.get(key)
    wait = D.awaiting(d, E, E - dt.timedelta(46), E + dt.timedelta(49))
    saint = i['feast'][0] if i['feast'] and i['feast'][1] in 'mM' else None
    return dict(i=i, title=title, about=about, season_about=D.SEASON_ABOUT[i['season']], dish=dish, antiphon=ant, wait=wait, saint=saint)

PAGE = open(os.path.join(HERE, 'page.html'), encoding='utf-8').read()

@app.get('/')
def home():
    now = dt.datetime.now(TZ); today = now.date()
    q = request.args.get('d')
    try: d = dt.date.fromisoformat(q) if q else today
    except ValueError: d = today
    if abs((d - today).days) > 400: d = today
    b = bucket(now.hour) if d == today else 13
    threading.Thread(target=paint, args=(d, b), daemon=True).start()
    F = facts(d); i = F['i']
    rows = []
    rows.append(('Season', f"{esc(i['name'])}"))
    rows.append(('Colour', f"<span class='dot' style='background:{COLOUR_HEX[i['colour']]}'></span>{esc(i['colour'].capitalize())}"))
    if F['saint']: rows.append(('Saint of the day', esc(F['saint'])))
    rows.append(('Fasting', esc(i['fast'])))
    if F['wait']: rows.append(('Awaiting', esc(F['wait'])))
    if F['dish']: rows.append(('On the table', f"<b>{esc(F['dish'][0])}</b><span class='note'>{esc(F['dish'][1])}</span>"))
    rows_html = ''.join(f'<div class="row"><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows)
    ant = ''
    if F['antiphon']:
        ant = f"<blockquote class='ant'><p class='lab'>The antiphon tonight · {esc(F['antiphon'][0])}</p><p>{esc(F['antiphon'][1])}</p></blockquote>"
    about = F['about'] or F['season_about']
    prev_d, next_d = d - dt.timedelta(1), d + dt.timedelta(1)
    nav = f"<a href='/?d={prev_d.isoformat()}' rel='nofollow'>← {prev_d.day} {prev_d.strftime('%B')}</a>" + \
          (f"<a href='/'>Today</a>" if d != today else '') + f"<a href='/?d={next_d.isoformat()}' rel='nofollow'>{next_d.day} {next_d.strftime('%B')} →</a>"
    out = PAGE
    for k, v in dict(
        DATE_LONG=f"{i['weekday']}, {d.day} {d.strftime('%B %Y')}", TITLE=esc(F['title']), ABOUT=esc(about), ROWS=rows_html, ANTIPHON=ant,
        ARCH=f"/arch/{d.isoformat()}-{b:02d}.webp", ALT=esc(f"Calendar arch for {d.day} {d.strftime('%B')}: {F['title']}, {i['name']}"),
        NAV=nav, COLOUR=COLOUR_HEX[i['colour']], ISO=d.isoformat()).items():
        out = out.replace('{{' + k + '}}', v)
    return Response(out, mimetype='text/html')

def warm():
    now = dt.datetime.now(TZ)
    try: paint(now.date(), bucket(now.hour))
    except Exception as e: print('warm failed', e, flush=True)
threading.Thread(target=warm, daemon=True).start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))
