#!/usr/bin/env python3
"""Builds the Pavé Cafe website (site/) from menu.json and settings.json.
Run: python3 tools/build_site.py   (re-run after changing menu.json or settings.json)"""
import html, json, os, re
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
menu = json.load(open(os.path.join(ROOT, 'menu.json')))
e = html.escape
S = json.load(open(os.path.join(ROOT, 'settings.json')))
SITE_URL = S['site_url'].strip().rstrip('/')
if SITE_URL and not re.match(r'^https://[^/\s]+(/[^\s]*)?$', SITE_URL):
    raise SystemExit('settings.json: site_url must start with https://, e.g. https://pavecafe.pk')
TEL = 'tel:' + re.sub(r'[^0-9+]', '', S['phone'])
MAP = quote(S['map_query'])


def img(size, rel):
    """images/photos/06-Steaks/x.jpg -> img/m/06-Steaks/x.jpg"""
    return 'img/%s/%s' % (size, rel.split('images/photos/', 1)[1])


def P(path):
    return 'img/' + path


HEAD = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#233721">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
{{og}}
<meta name="apple-mobile-web-app-title" content="Pavé">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Libre+Caslon+Text:ital,wght@0,400;0,700;1,400&family=Jost:wght@400;500;600&display=swap">
{preload}<link rel="stylesheet" href="assets/site.css?v={{ver}}">
<link rel="icon" href="favicon.ico" sizes="32x32">
<link rel="icon" type="image/png" sizes="48x48" href="icons/favicon-48.png">
<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''

def nav(page):
    cur = lambda p: ' aria-current="page"' if p == page else ''
    home = '' if page == 'home' else 'index.html'
    solid = '' if page == 'home' else ' solid'
    return f'''<nav class="nav{solid}" aria-label="Main">
  <div class="l"><a href="menu.html"{cur('menu')}>Menu</a><a href="menu.html#winter-menu">Winter Menu</a><a href="{home}#about">About</a></div>
  <a class="logo" href="index.html" aria-label="Pavé Cafe home"><b>PAVÉ</b><span>CAFE</span></a>
  <div class="r"><a href="{home}#member">Membership</a><a href="{home}#visit">Contact</a><a class="btn line" href="{home}#reserve">Book a Table</a></div>
  <button class="menu-toggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="drawer"><i></i><i></i><i></i></button>
</nav>
<div class="drawer" id="drawer"><a href="index.html">Home</a><a href="menu.html">Menu</a><a href="{home}#about">About</a><a href="{home}#member">Membership</a><a href="{home}#visit">Contact</a><a class="btn cream" href="{home}#reserve" style="font-family:Jost">Book a Table</a></div>
'''

FOOT = '''<footer>
  <div class="logo"><b style="font-size:54px">PAVÉ</b><span style="font-size:13px">CAFE</span></div>
  <div class="links"><a href="menu.html">Menu</a><a href="menu.html#winter-menu">Winter Menu</a><a href="index.html#reserve">Book a Table</a><a href="index.html#member">Membership</a><a href="index.html#visit">Contact</a></div>
  <small>© 2026 Pavé Cafe · Photos: Unsplash</small>
</footer>
<script src="assets/config.js?v={ver}"></script>
<script src="assets/site.js?v={ver}" defer></script>
</body>
</html>
'''

# ---------- home ----------
signature = [
    ('06-Steaks/01-Pave-Mushroom-Steak.jpg', 'Pavé Mushroom Steak', 'Grilled tenderloin, mushroom sauce, mash'),
    ('07-Pastas/01-Alfredo-Pasta.jpg', 'Pavé Alfredo', 'Roast chicken in alfredo &amp; mushroom sauce'),
    ('09-Pizza/01-Pave-Pizza.jpg', 'Pavé Pizza', 'Steak strips, mushroom, olive, jalapeño'),
    ('04-Poultry/03-Chicken-Parmigiana.jpg', 'Chicken Parmigiana', 'Crusted chicken, marinara, spaghetti, cheese'),
]
price = {m['name']: m['price'] for m in menu}
alias = {'Pavé Mushroom Steak': 'Pave Mushroom Steak', 'Pavé Alfredo': 'Pave Alfredo Pasta', 'Pavé Pizza': 'Pave Pizza', 'Chicken Parmigiana': 'Classic Chicken Parmigiana'}

def price_of(name):
    for key in (name, alias.get(name, '')):
        if key in price:
            return 'RS {:,}'.format(price[key])
    return ''

dishes = '\n'.join(
    f'''    <article class="dish rv d{i}"><div class="plate"><img src="{P('m/' + f)}" alt="{e(n)}" loading="lazy" decoding="async" width="200" height="200"></div><h4>{e(n)}</h4><p>{d}</p><div class="pr">{price_of(n)}</div></article>'''
    for i, (f, n, d) in enumerate(signature)
)

marquee_words = ['Steaks', 'Fresh Pasta', 'Wood-fired Pizza', 'Sea Food', 'Burgers', 'Winter Menu', 'Starters']
marquee_one = ''.join(f'<span>{w}</span><i>✦</i>' for w in marquee_words)

home = HEAD.format(
    title='Pavé Cafe — Steaks, Pasta &amp; Pizza',
    desc='Pavé Cafe: steaks, fresh pasta, wood-fired pizza, sea food and burgers. Book a table or become a member.',
    preload='<link rel="preload" as="image" href="img/l/04-Poultry/04-Chicken-Teriyaki.jpg" fetchpriority="high">\n',
) + nav('home') + f'''
<header class="hero">
  <img class="bg zoom" src="img/l/04-Poultry/04-Chicken-Teriyaki.jpg" alt="" fetchpriority="high" decoding="async">
  <div class="shade"></div><div class="frame"></div>
  <div class="center">
    <h1 class="logo xl intro-in d1"><b>PAVÉ</b><span>CAFE</span></h1>
    <p class="tag intro-in d2">Slow mornings, long lunches &amp; warm evenings.</p>
    <div class="ctas intro-in d3"><a class="btn cream" href="#reserve">Book a Table</a><a class="btn line" href="menu.html">View Menu</a></div>
  </div>
  <div class="meta intro-in d4"><span>{e(S['hours_short'])}</span><span class="scroll-cue">Scroll</span><span>Become a member ✦</span></div>
</header>
<a class="badge" href="#reserve" aria-label="Book a table"><svg viewBox="0 0 150 150" aria-hidden="true"><defs><path id="c" d="M75,75 m-56,0 a56,56 0 1,1 112,0 a56,56 0 1,1 -112,0"/></defs><text font-family="Jost" font-size="11.5" letter-spacing="3.2" fill="#233721" font-weight="600"><textPath href="#c">BOOK A TABLE · RESERVE NOW · BOOK A TABLE · </textPath></text></svg><b>P</b></a>

<main id="main">
<section class="intro" id="about">
  <div class="float" data-speed="0.25" style="width:250px;height:250px;left:-40px;top:90px"><img src="{P('m/03-Salads/01-Caesar-Salad.jpg')}" alt="" loading="lazy" decoding="async"></div>
  <div class="float" data-speed="0.12" style="width:170px;height:170px;left:170px;bottom:60px"><img src="{P('s/02-Soup/01-Mushroom-Veloute-Soup.jpg')}" alt="" loading="lazy" decoding="async"></div>
  <div class="float" data-speed="0.32" style="width:290px;height:290px;right:-60px;top:150px"><img src="{P('m/07-Pastas/02-Penne-Pasta.jpg')}" alt="" loading="lazy" decoding="async"></div>
  <div class="float keep" data-speed="0.18" style="width:130px;height:130px;right:260px;top:70px"><img src="{P('s/01-Starters/01-Quesadilla.jpg')}" alt="" loading="lazy" decoding="async"></div>
  <div class="eyebrow rv">Welcome to Pavé</div>
  <h2 class="rv d1">A neighbourhood cafe where good food, honest cooking and <em>unhurried</em> company come together.</h2>
  <p class="rv d2">From a quesadilla at noon to a tenderloin at midnight, every plate is made in-house and served the way we like to eat ourselves.</p>
</section>

<div class="marquee" aria-hidden="true"><div class="track">{marquee_one * 2}{marquee_one * 2}</div></div>

<div class="wrap">
  <section class="split">
    <div class="media dbl rv"><div class="ph rv-img"><img data-speed="0.1" src="img/l/06-Steaks/03-Chimichurri-Beef.jpg" alt="Chimichurri beef at Pavé" loading="lazy" decoding="async"></div><div class="stamp" data-speed="0.2"><img src="{P('s/05-Sea-Food/03-Pink-Salmon.jpg')}" alt="" loading="lazy" decoding="async"></div></div>
    <div class="rv d1"><span class="num">01 — The Kitchen</span><h3>Grill, pasta &amp; the sea</h3><p>Tenderloin with mushroom sauce, pan-seared salmon, hand-rolled lasagna. A short, honest menu cooked to order.</p><a class="btn solid" href="menu.html">Explore the Menu</a></div>
  </section>
  <section class="split rev">
    <div class="media dbl rv"><div class="ph rv-img"><img data-speed="0.1" src="img/l/10-Winter-Menu/05-Jumbo-Prawn.jpg" alt="Grilled jumbo prawns at Pavé" loading="lazy" decoding="async"></div><div class="stamp" data-speed="0.2"><img src="{P('s/10-Winter-Menu/02-Sea-Food-Basket.jpg')}" alt="" loading="lazy" decoding="async"></div></div>
    <div class="rv d1"><span class="num">02 — Winter Menu</span><h3>Prawns, soup &amp; the sea</h3><p>Jumbo prawns in garlic butter, chili garlic and Tuscan prawns, a sea food basket and a thick cheddar soup.</p><a class="btn line" style="color:var(--green)" href="menu.html#winter-menu">See the Winter Menu</a></div>
  </section>
</div>

<section class="band"><img data-speed="0.18" src="img/l/09-Pizza/01-Pave-Pizza.jpg" alt="Pavé pizza" loading="lazy" decoding="async"><p class="cap rv">Wood-fired pizza, straight from the oven to your table.</p></section>

<section class="sig"><div class="wrap">
  <div class="head"><div class="rv"><div class="eyebrow">Signature</div><h3>Plates our guests<br>come back for</h3></div><a class="btn line rv d1" href="menu.html">Full Menu</a></div>
  <div class="dishes">
{dishes}
  </div>
</div></section>

<section class="reserve" id="reserve">
  <img data-speed="0.15" src="img/l/05-Sea-Food/05-Sea-Food-Platter.jpg" alt="" loading="lazy" decoding="async">
  <div class="wrap">
  <form class="card dbl rv" id="reserve-form" novalidate>
    <div class="eyebrow">Reservations</div>
    <h3>Save your table</h3>
    <p class="lead">Send us a request and our team will confirm it by call or WhatsApp. For 10 or more guests, please call.</p>
    <div class="fields">
      <div class="f"><label for="r-name">Name</label><input id="r-name" name="name" autocomplete="name" required minlength="2" maxlength="60" placeholder="Your full name"></div>
      <div class="f"><label for="r-phone">Phone / WhatsApp</label><input id="r-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" required maxlength="24" placeholder="03XX XXXXXXX"></div>
      <div class="f s2"><label for="r-date">Date</label><input id="r-date" name="date" type="date" required></div>
      <div class="f s2"><label for="r-time">Time</label><select id="r-time" name="time" required></select></div>
      <div class="f s2"><label for="r-guests">Guests</label><select id="r-guests" name="guests" required>{''.join(f'<option value="{n}"{" selected" if n == 2 else ""}>{n} {"guest" if n == 1 else "guests"}</option>' for n in range(1, 21))}</select></div>
      <div class="f s6" data-branch-field="r-branch"><label for="r-branch">Restaurant</label></div>
      <div class="f s6"><label for="r-note">Note <span style="text-transform:none;letter-spacing:0">(optional)</span></label><textarea id="r-note" name="note" maxlength="300" rows="2" placeholder="Birthday, high chair, outdoor seating…"></textarea></div>
    </div>
    <div class="hp" aria-hidden="true"><label>Website <input name="website" tabindex="-1" autocomplete="off"></label></div>
    <button class="btn solid" type="submit">Request a Table</button>
    <p class="fine">Your booking is a request until our team confirms it.</p>
    <div class="msg" role="status" aria-live="polite"></div>
  </form>
  </div>
</section>

<div class="wrap">
  <section class="member" id="member">
    <div class="copy rv">
      <div class="eyebrow">Pavé Membership</div>
      <h3>Become a member</h3>
      <p>Free to join. Give your phone number at the counter and your visits start adding up.</p>
      <ul class="perks"><li>Loyalty points on every visit</li><li>A treat on your birthday</li><li>First to hear about new dishes</li></ul>
    </div>
    <form class="card dbl rv d1" id="member-form" novalidate>
      <div class="eyebrow">Sign up</div>
      <h3 style="font-size:38px">Join the Pavé family</h3>
      <div class="fields" style="margin-top:28px">
        <div class="f"><label for="m-name">Name</label><input id="m-name" name="name" autocomplete="name" required minlength="2" maxlength="60" placeholder="Your full name"></div>
        <div class="f"><label for="m-phone">Phone / WhatsApp</label><input id="m-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" required maxlength="24" placeholder="03XX XXXXXXX"></div>
        <div class="f"><label for="m-birthday">Birthday</label><input id="m-birthday" name="birthday" type="date" required min="1900-01-01" autocomplete="bday"></div>
        <div class="f" data-branch-field="m-branch"><label for="m-branch">Restaurant</label></div>
        <div class="f s6"><label for="m-fav">Favourite dish or address <span style="text-transform:none;letter-spacing:0">(optional)</span></label><input id="m-fav" name="favourite" maxlength="200" placeholder="e.g. Pavé Mushroom Steak"></div>
      </div>
      <label class="tick"><input type="checkbox" name="offers" value="yes"><span>Yes, send me Pavé offers and news on WhatsApp. You can stop them at any time.</span></label>
      <div class="hp" aria-hidden="true"><label>Website <input name="website" tabindex="-1" autocomplete="off"></label></div>
      <button class="btn solid" type="submit">Become a Member</button>
      <div class="msg" role="status" aria-live="polite"></div>
    </form>
  </section>
</div>

<div class="wrap"><section class="visit" id="visit">
  <div class="rv"><h5>Address</h5><p>{',<br>'.join(e(a) for a in S['address'])}</p><a class="u" href="https://maps.google.com/?q={MAP}" target="_blank" rel="noopener">Get directions</a></div>
  <div class="rv d1"><h5>Opening hours</h5><p>{'<br>'.join(e(h) for h in S['hours'])}</p><a class="u" href="{TEL}">Call us · {e(S['phone'])}</a>{'<br><a class="u" href="mailto:' + e(S['email']) + '">' + e(S['email']) + '</a>' if S.get('email') else ''}</div>
  <div class="map dbl rv d2"><iframe title="Map to Pavé Cafe" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={MAP}&amp;z=14&amp;output=embed"></iframe></div>
</section></div>
</main>
''' + FOOT

# ---------- menu ----------
cats = []
for m in menu:
    if m['category'] not in cats:
        cats.append(m['category'])
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
side_pick = {'Steaks': '06-Steaks/03-Chimichurri-Beef.jpg'}

sections = []
for c in cats:
    items = [m for m in menu if m['category'] == c]
    side = img('m', 'images/photos/' + side_pick[c]) if c in side_pick else img('m', items[0]['image'])
    rows = '\n'.join(
        f'''      <div class="it"><div class="p"><img src="{img('s', m['image'])}" alt="{e(m['name'])}" loading="lazy" decoding="async" width="86" height="86"></div><div><h4>{e(m['name'])}</h4>{'<p>' + e(m['description']) + '</p>' if m.get('description') else ''}</div><div class="pr">Rs {m['price']:,}</div></div>'''
        for m in items
    )
    sections.append(f'''  <section class="mcat" id="{slug(c)}">
    <div class="side rv"><div class="ph dbl" style="padding:10px;color:var(--green)"><img src="{side}" alt="" loading="lazy" decoding="async"></div><h2>{e(c)}</h2><small>{len(items)} items</small></div>
    <div class="mlist">
{rows}
    </div>
  </section>''')

on = ' class="on"'
tabs = ''.join(f'<a href="#{slug(c)}"{on if i == 0 else ""}>{e(c)}</a>' for i, c in enumerate(cats))
menu_page = HEAD.format(
    title='Menu — Pavé Cafe',
    desc='The full Pavé Cafe menu: starters, soup, salads, mains, sea food, steaks, pasta, burgers, pizza and the winter menu.',
    preload='',
) + nav('menu') + f'''
<main id="main">
<div class="phead"><div class="eyebrow">Made with love, served with joy</div><h1>Our Menu</h1><p>Prices in Pakistani Rupees. All prices are exclusive of taxes.</p></div>
<div class="tabs" role="navigation" aria-label="Menu sections">{tabs}</div>
<div class="wrap">
{chr(10).join(sections)}
  <div class="menu-cta"><a class="btn solid" href="index.html#reserve">Book a Table</a></div>
</div>
</main>
''' + FOOT

# ---------- 404 ----------
not_found = HEAD.format(title='Page not found — Pavé Cafe', desc='This page could not be found.', preload='') + nav('404') + '''
<main id="main">
<div class="phead"><div class="eyebrow">404</div><h1>Page not found</h1><p>This page has moved or never existed.</p>
<p style="margin-top:28px"><a class="btn solid" href="index.html">Home</a> <a class="btn line" style="color:var(--green)" href="menu.html">Menu</a></p></div>
</main>
''' + FOOT


def finish(page, path):
    og_image = (SITE_URL + '/' if SITE_URL else '') + 'img/l/04-Poultry/04-Chicken-Teriyaki.jpg'
    og = f'<meta property="og:image" content="{og_image}">'
    if SITE_URL and path:
        url = SITE_URL + '/' + ('' if path == 'index.html' else path)
        og += f'\n<meta property="og:url" content="{url}">\n<link rel="canonical" href="{url}">'
    if not path:
        # The 404 page is shown at any address, e.g. /a/b: its links must start from the site's top folder.
        base = (re.sub(r'^https://[^/]+', '', SITE_URL) or '') + '/'
        og += f'\n<meta name="robots" content="noindex">\n<base href="{base}">'
    return page.replace('{og}', og).replace('{ver}', ver)


import time
ver = str(int(time.time()))
open(os.path.join(SITE, 'index.html'), 'w').write(finish(home, 'index.html'))
open(os.path.join(SITE, 'menu.html'), 'w').write(finish(menu_page, 'menu.html'))
open(os.path.join(SITE, '404.html'), 'w').write(finish(not_found, ''))

# Settings the visitor's browser needs: where the forms go, the branch, the phone shown when a form can not be sent.
config = {'apiBase': S['api_base'].strip().rstrip('/'), 'branches': S['branches'], 'phone': S['phone']}
open(os.path.join(SITE, 'assets', 'config.js'), 'w').write(
    '/* Made by tools/build_site.py from settings.json: change settings.json, not this file. */\n'
    'window.PAVE_CONFIG = ' + json.dumps(config, ensure_ascii=False, indent=2) + '\n')

robots = 'User-agent: *\nAllow: /\n'
if SITE_URL:
    robots += f'Sitemap: {SITE_URL}/sitemap.xml\n'
    day = time.strftime('%Y-%m-%d')
    urls = ''.join(f'  <url><loc>{SITE_URL}/{p}</loc><lastmod>{day}</lastmod></url>\n' for p in ('', 'menu.html'))
    open(os.path.join(SITE, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
elif os.path.exists(os.path.join(SITE, 'sitemap.xml')):
    os.remove(os.path.join(SITE, 'sitemap.xml'))
open(os.path.join(SITE, 'robots.txt'), 'w').write(robots)

# Still to fill in before the site goes live.
todo = []
if not SITE_URL: todo.append('site_url (the website address)')
if re.search(r'127\.0\.0\.1|localhost', S['api_base']) or not S['api_base'].startswith('https://'): todo.append('api_base (the software address, https://)')
if 'X' in S['phone']: todo.append('phone')
if 'Your street' in ' '.join(S['address']): todo.append('address')
if todo:
    print('Not ready to go live, settings.json still needs:', ', '.join(todo))
print('built', len(menu), 'items in', len(cats), 'sections')
