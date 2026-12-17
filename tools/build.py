#!/usr/bin/env python3
"""Builds the static FocusLagoon website (German + English).

Edit the values in OWNER and the texts below, then run:  python3 tools/build.py
The HTML files in the repository root and in en/ are generated; don't edit them by hand.
"""
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Real data. Anything still None is shown as a highlighted placeholder.
# ---------------------------------------------------------------------------
OWNER = {
    "name": "Enzo Kaiser",   # full name (or company with legal form), shown only in the imprint
    # Postal address for the imprint (§ 5 DDG asks for one), one entry per line, e.g. ["Musterstraße 1", "12345 Musterstadt"].
    # Empty on purpose for now: nothing is shown until it is filled in. A business address service works too.
    # This repository is public, so whatever goes here can be read on GitHub, history included.
    "address": [],
    "email": "kaiserv54@gmail.com",  # contact address; written into the pages obfuscated, put together by a script
}
UPDATED = {"de": "17. Dezember 2026", "en": "17 December 2026"}
PRIVACY_UPDATED = {"de": "17. Dezember 2026", "en": "17 December 2026"}
# App Store. The Apple ID is fixed; the link only goes live when APP_LIVE is True.
# At launch: set APP_LIVE = True, run this script, push. Nothing else to change.
APP_STORE_ID = "6842024713"
APP_LIVE = False
APP_STORE_URL = f"https://apps.apple.com/app/id{APP_STORE_ID}" if APP_LIVE else None
# Safari on iPhone and iPad shows its own "open in the App Store" banner for this tag.
SMART_BANNER = f'\n<meta name="apple-itunes-app" content="app-id={APP_STORE_ID}">' if APP_LIVE else ""


def v(key, label):
    val = OWNER.get(key)
    return val if val else f'<mark class="todo">[{label}]</mark>'


def address_lines():
    return "".join(f"{html.escape(line)}<br>" for line in OWNER.get("address") or [])


def email_link():
    e = OWNER.get("email")
    if not e:
        return '<mark class="todo">[E-MAIL]</mark>'
    user, domain = e.split("@")
    # Put together by a script so address harvesters don't find it in the HTML.
    return f'<a class="mail" data-u="{user[::-1]}" data-d="{domain[::-1]}">{user} [at] {domain}</a>'


PAGES = {
    # key: (de path, en path)
    "home": ("index.html", "en/index.html"),
    "privacy": ("datenschutz.html", "en/privacy.html"),
    "terms": ("nutzungsbedingungen.html", "en/terms.html"),
    "support": ("support.html", "en/support.html"),
    "imprint": ("impressum.html", "en/imprint.html"),
}
NAV = {
    "de": [("support", "Support"), ("privacy", "Datenschutz"), ("terms", "Nutzungsbedingungen"), ("imprint", "Impressum")],
    "en": [("support", "Support"), ("privacy", "Privacy"), ("terms", "Terms"), ("imprint", "Imprint")],
}


def href(from_path, key, lang):
    target = PAGES[key][0 if lang == "de" else 1]
    depth = from_path.count("/")
    return "../" * depth + target



BASE_URL = "https://aerostudiosdev.github.io/focuslagoon/"
import hashlib
CSS_VERSION = hashlib.md5((ROOT / "assets/style.css").read_bytes()).hexdigest()[:8]
JS_VERSION = hashlib.md5((ROOT / "assets/site.js").read_bytes()).hexdigest()[:8]

# Which friend floats above which text page.
PAGE_BUDDY = {"privacy": "turtle", "terms": "whale", "support": "seaotter", "imprint": "penguin"}

SUBTITLE = {
    "privacy": {"de": "Deine Daten bleiben bei dir.", "en": "Your data stays with you."},
    "terms": {"de": "Was gilt, wenn du FocusLagoon nutzt und Plus kaufst.", "en": "What applies when you use FocusLagoon and buy Plus."},
    "support": {"de": "Hilfe, Antworten und ein offenes Ohr.", "en": "Help, answers and a friendly ear."},
    "imprint": {"de": "Angaben zum Anbieter.", "en": "Who is behind FocusLagoon."},
}

ICON_DOWNLOAD = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m0 0-5-5m5 5 5-5M5 20h14"/></svg>'
ICON_MAIL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 7 8 6 8-6"/></svg>'


def bubbles(n=14, seed=7):
    import random
    r = random.Random(seed)
    spans = []
    for _ in range(n):
        spans.append(
            f'<span style="--x:{r.uniform(2, 98):.1f}%;--s:{r.choice([6, 8, 10, 12, 14, 18, 22])}px;'
            f'--d:{r.uniform(9, 18):.1f}s;--delay:-{r.uniform(0, 18):.1f}s"></span>'
        )
    return f'<div class="bubbles" aria-hidden="true">{"".join(spans)}</div>'


WEED = '<svg class="weed {cls}" viewBox="0 0 40 120" style="--d:{d}s;--h:{h}px"><path d="M20 120C6 96 31 80 18 56 8 36 27 22 20 0c13 24-4 38 6 58 11 23-13 38-2 62z"/></svg>'
WEEDS = "".join(
    WEED.format(cls=c, d=d, h=h)
    for c, d, h in [("w1", 7, 120), ("w2", 9, 84), ("w3", 8, 104), ("w4", 10, 70), ("w5", 7.5, 96)]
)
FLOOR = f"""<div class="floor" aria-hidden="true">{WEEDS}<svg class="sand" viewBox="0 0 1440 120" preserveAspectRatio="none">
<path class="f1" d="M0 64c120-26 260-34 420-16s300 34 470 22 330-46 550-30v100H0z"/>
<path class="f2" d="M0 84c160-22 330-26 520-10s340 24 520 12 260-26 400-18v52H0z"/>
<path class="f3" d="M0 104c200-12 420-14 640-6s420 12 560 6 180-8 240-6v22H0z"/>
</svg></div>"""


def swimmer(friend, cls):
    return f'<div class="swimmer {cls}" aria-hidden="true"><img src="{{UP}}assets/img/friends/{friend}.webp" alt="" loading="lazy"></div>'


def water_open(cls, extra=""):
    return f'<div class="water {cls}">{bubbles()}{extra}'


def water_close():
    return f"{FLOOR}</div>"


def page(key, lang, title, description, body):
    import re
    path = PAGES[key][0 if lang == "de" else 1]
    up = "../" * path.count("/")
    other_lang = "en" if lang == "de" else "de"
    nav_items = []
    for k, label in NAV[lang]:
        if k == "imprint":
            continue
        cls = ' class="hide-sm"' if k in ("terms", "imprint") else (' class="hide-xs"' if k == "privacy" else "")
        cur = ' aria-current="page"' if k == key else ""
        nav_items.append(f'<a href="{href(path, k, lang)}"{cls}{cur}>{label}</a>')
    nav_items.append(
        f'<a class="lang" href="{href(path, key, other_lang)}" hreflang="{other_lang}" lang="{other_lang}">{"EN" if lang == "de" else "DE"}</a>'
    )
    footer_links = "\n".join(f'<a href="{href(path, k, lang)}">{label}</a>' for k, label in NAV[lang])
    full_title = (
        ("FocusLagoon – Pomodoro mit Meeresfreunden" if lang == "de" else "FocusLagoon – Pomodoro with sea friends")
        if key == "home"
        else f"{title} – FocusLagoon"
    )

    if key == "home":
        main = body.strip().replace("{UP}", up)
    else:
        m = re.search(r"<h1>(.*?)</h1>\s*", body)
        h1 = m.group(1)
        body = body[: m.start()] + body[m.end():]
        stand = ""
        sm = re.search(r'<p class="stand">(.*?)</p>\s*', body)
        if sm:
            stand = sm.group(1)
            body = body[: sm.start()] + body[sm.end():]
        sub = SUBTITLE[key][lang] + (f" · {stand}" if stand else "")
        buddy = PAGE_BUDDY[key]
        main = f"""{water_open("page-hero")}
<div class="wrap">
<img class="buddy" src="{up}assets/img/friends/{buddy}.webp" alt="" width="260" height="160">
<h1>{h1}</h1>
<p>{sub}</p>
</div>
{water_close()}
<div class="narrow"><article class="doc">
{body.strip().replace("{UP}", up)}
</article></div>"""

    ROBOTS = '<meta name="robots" content="noindex, nofollow, noarchive">\n' if key == "imprint" else ""
    html = f"""<!DOCTYPE html>
<html lang="{lang}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{full_title}</title>
<meta name="description" content="{description}">
<meta name="theme-color" content="#faf7f1" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#081a1f" media="(prefers-color-scheme: dark)">{SMART_BANNER}
<meta property="og:type" content="website">
<meta property="og:title" content="{full_title}">
<meta property="og:description" content="{description}">
<meta property="og:image" content="{BASE_URL}assets/og.png">
<meta property="og:url" content="{BASE_URL}{path.replace("index.html", "")}">
<meta name="twitter:card" content="summary_large_image">
{ROBOTS}<link rel="canonical" href="{BASE_URL}{path.replace("index.html", "")}">
<link rel="alternate" hreflang="de" href="{BASE_URL}{PAGES[key][0].replace("index.html", "")}">
<link rel="alternate" hreflang="en" href="{BASE_URL}{PAGES[key][1].replace("index.html", "")}">
<link rel="icon" type="image/png" href="{up}assets/favicon.png">
<link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
<link rel="preload" href="{up}assets/fonts/nunito-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/style.css?v={CSS_VERSION}">
<script>document.documentElement.classList.replace("no-js","js");setTimeout(function(){{if(!window.__lagoon)document.documentElement.classList.remove("js")}},2500)</script>
</head>
<body>
<header class="site-head"><div class="wrap">
<a class="brand" href="{href(path, 'home', lang)}"><img src="{up}assets/icon-256.png" alt="" width="34" height="34">FocusLagoon</a>
<nav aria-label="{"Hauptmenü" if lang == "de" else "Main"}">
{chr(10).join(nav_items)}
</nav>
</div></header>
<main>
{main}
</main>
<footer class="site-foot"><div class="wrap">
<a class="brand" href="{href(path, 'home', lang)}"><img src="{up}assets/icon-256.png" alt="" width="28" height="28">FocusLagoon</a>
{footer_links}
<a href="{href(path, key, other_lang)}" hreflang="{other_lang}" lang="{other_lang}">{"English" if lang == "de" else "Deutsch"}</a>
<p class="copy">© 2026 FocusLagoon · {"Mit Liebe für ruhige Köpfe gemacht." if lang == "de" else "Made with love for calm minds."}</p>
</div></footer>
<script src="{up}assets/site.js?v={JS_VERSION}" defer></script>
</body>
</html>
"""
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


# ---------------------------------------------------------------------------
# Home
# ---------------------------------------------------------------------------
def store_button(lang):
    if APP_STORE_URL:
        label = "Im App Store laden" if lang == "de" else "Download on the App Store"
        return f'<a class="pebble" href="{APP_STORE_URL}">{ICON_DOWNLOAD}{label}</a>'
    return f'<span class="pebble">{"Bald im App Store" if lang == "de" else "Coming soon to the App Store"}</span>'


AVATARS = ["turtle", "frog", "duckling", "koi", "axolotl", "kingfisher", "seaOtter", "beaver", "salmon",
           "clownfish", "pufferfish", "octopus", "jellyfish", "seahorse", "dolphin", "whale"]
FRIEND_NAMES = {
    "de": {"turtle": "Schildkröte", "frog": "Frosch", "duckling": "Entenküken", "koi": "Koi", "axolotl": "Axolotl",
           "kingfisher": "Eisvogel", "seaOtter": "Seeotter", "beaver": "Biber", "salmon": "Lachs", "clownfish": "Clownfisch",
           "pufferfish": "Kugelfisch", "octopus": "Oktopus", "jellyfish": "Qualle", "seahorse": "Seepferdchen",
           "dolphin": "Delfin", "whale": "Wal"},
    "en": {"turtle": "Turtle", "frog": "Frog", "duckling": "Duckling", "koi": "Koi", "axolotl": "Axolotl",
           "kingfisher": "Kingfisher", "seaOtter": "Sea otter", "beaver": "Beaver", "salmon": "Salmon", "clownfish": "Clownfish",
           "pufferfish": "Pufferfish", "octopus": "Octopus", "jellyfish": "Jellyfish", "seahorse": "Seahorse",
           "dolphin": "Dolphin", "whale": "Whale"},
}


def avatars(lang):
    return "\n".join(
        f'<img src="{{UP}}assets/img/avatars/{a}.webp" alt="{FRIEND_NAMES[lang][a]}" title="{FRIEND_NAMES[lang][a]}" width="72" height="72" loading="lazy" class="reveal pop">'
        for a in AVATARS
    )


ICON_NO_ACCOUNT = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="24" cy="17" r="7"/><path d="M10 40c1.5-8 7-12 14-12s12.5 4 14 12"/><path d="M8 8l32 32"/></svg>'
ICON_NO_ADS = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="11" width="36" height="26" rx="6"/><path d="M15 30l4-12 4 12m-6.5-4h5M28 18v12h3a6 6 0 0 0 0-12z"/><path d="M8 8l32 32"/></svg>'
ICON_DEVICE = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="13" y="5" width="22" height="38" rx="6"/><path d="M24 17l-5 2.5v5c0 3.5 2.2 6 5 7.5 2.8-1.5 5-4 5-7.5v-5z"/><path d="M21.5 24.5l2 2 3.5-3.5"/></svg>'


def home(lang):
    de = lang == "de"
    T = (lambda d, e: d if de else e)
    return f"""
{water_open("hero", swimmer("whale", "far"))}
<div class="wrap">
<div>
<span class="pill"><span class="pearl"></span>{T("Pomodoro mit Meeresfreunden", "Pomodoro with sea friends")}</span>
<h1>{T("Konzentrier dich. Mit einem Freund aus dem Meer.", "Focus. With a friend from the sea.")}</h1>
<p class="lead">{T("Such dir einen Wasserfreund aus, stell den Timer und leg das Handy weg. Er schwimmt mit dir, bis die Zeit um ist, und zieht dann in deine Lagune.", "Pick a water friend, set the timer and put your phone down. It swims with you until the time is up, then moves into your lagoon.")}</p>
<div class="actions">
{store_button(lang)}
<a class="pebble ghost" href="#so-gehts">{T("So funktioniert’s", "How it works")}</a>
</div>
<p class="note">{T("Kostenlos · Kein Konto · Keine Werbung · Für iPhone und iPad", "Free · No account · No ads · For iPhone and iPad")}</p>
</div>
<div class="hero-visual">
<div class="phone"><img src="{{UP}}assets/img/shots/{lang}/focus.webp" alt="{T("Eine laufende Fokussitzung: die Schildkröte im Timer-Ring, darunter die Restzeit", "A running focus session: the turtle inside the timer ring, the time left below")}" width="640" height="1391"></div>
<img class="buddy" src="{{UP}}assets/img/friends/turtle.webp" alt="" width="560" height="304">
<img class="buddy b2" src="{{UP}}assets/img/friends/pufferfish.webp" alt="" width="560" height="482">
</div>
</div>
{water_close()}

<section id="so-gehts">
<div class="wrap">
<div class="section-head reveal">
<span class="eyebrow">{T("So einfach geht’s", "Simple as that")}</span>
<h2>{T("Fokus fühlt sich mit Gesellschaft leichter an.", "Focus is easier with company.")}</h2>
<p class="lead">{T("Ein Pomodoro-Timer, der dich nicht antreibt, sondern begleitet.", "A Pomodoro timer that doesn’t push you. It keeps you company.")}</p>
</div>
<div class="steps">
<div class="step reveal"><div class="num">1</div><h3>{T("Freund wählen", "Pick a friend")}</h3><p>{T("Schildkröte, Frosch, Wal und viele mehr. Jeder Freund hat sein eigenes Zuhause.", "Turtle, frog, whale and many more. Every friend has a home of its own.")}</p></div>
<div class="step reveal"><div class="num">2</div><h3>{T("Perle ziehen, Handy weg", "Drag the pearl, phone down")}</h3><p>{T("Stell die Zeit mit einer Perle ein. Kurze und lange Pausen kommen von selbst.", "Set the time by dragging a pearl. Short and long breaks follow on their own.")}</p></div>
<div class="step reveal"><div class="num">3</div><h3>{T("Lagune wachsen sehen", "Watch your lagoon grow")}</h3><p>{T("Jede Sitzung bringt Perlen für neue Freunde und Deko. Deine Lagune wird mit dir lebendig.", "Every session earns pearls for new friends and decor. Your lagoon comes alive with you.")}</p></div>
</div>
</div>
</section>

<section class="alt">
<div class="wrap">
<div class="section-head reveal">
<span class="eyebrow">{T("Eine ganze Welt", "A whole world")}</span>
<h2>{T("Entdecke neue Orte, während du dich konzentrierst.", "Discover new places as you focus.")}</h2>
<p class="lead">{T("Lagune, See, Fluss und Ozean. Jeder Ort mit eigenem Wasser, Licht und Leben.", "Lagoon, lake, river and ocean. Each with its own water, light and life.")}</p>
</div>
</div>
<div class="worlds">
<figure class="world reveal"><div class="phone"><img src="{{UP}}assets/img/shots/{lang}/lagoon.webp" alt="{T("Die Lagune mit Schildkröte, Seepferdchen und Deko", "The lagoon with turtle, seahorse and decor")}" width="640" height="1391" loading="lazy"></div><h3>{T("Lagune", "Lagoon")}</h3><p>{T("Wo alles anfängt", "Where it all begins")}</p></figure>
<figure class="world reveal"><div class="phone"><img src="{{UP}}assets/img/shots/{lang}/lake.webp" alt="{T("Der See mit Frosch, Entenküken, Koi und Axolotl", "The lake with frog, duckling, koi and axolotl")}" width="640" height="1391" loading="lazy"></div><h3>{T("See", "Lake")}</h3><p>{T("Schilf, Seerosen und ein Frosch", "Reeds, water lilies and a frog")}</p></figure>
<figure class="world reveal"><div class="phone"><img src="{{UP}}assets/img/shots/{lang}/map.webp" alt="{T("Die Weltkarte mit Lagune, See, Fluss, Ozean und Korallenriff", "The world map with lagoon, lake, river, ocean and coral reef")}" width="640" height="1391" loading="lazy"></div><h3>{T("Deine Welt", "Your world")}</h3><p>{T("Fluss und Ozean warten schon auf der Karte", "River and ocean are already waiting on the map")}</p></figure>
<figure class="world reveal"><div class="phone"><img src="{{UP}}assets/img/shots/{lang}/reef.webp" alt="{T("Das Korallenriff mit seinen Bewohnern", "The coral reef with its residents")}" width="640" height="1391" loading="lazy"></div><h3>{T("Korallenriff", "Coral reef")}</h3><p>{T("Eine eigene Welt mit Lagoon Plus", "A world of its own with Lagoon Plus")}</p></figure>
</div>
</section>

<section>
<div class="wrap">
<div class="section-head reveal">
<span class="eyebrow">{T("Deine Freunde", "Your friends")}</span>
<h2>{T("Sie schwimmen herum, besuchen deine Deko und blinzeln dich an.", "They swim around, visit your decor and blink at you.")}</h2>
</div>
<div class="friends-stage" aria-hidden="true">
<img src="{{UP}}assets/img/friends/frog.webp" alt="" width="560" height="486" loading="lazy" class="reveal">
<img src="{{UP}}assets/img/friends/seaotter.webp" alt="" width="560" height="288" loading="lazy" class="reveal">
<img src="{{UP}}assets/img/friends/clownfish.webp" alt="" width="560" height="397" loading="lazy" class="reveal">
<img src="{{UP}}assets/img/friends/whale.webp" alt="" width="560" height="312" loading="lazy" class="reveal">
</div>
<div class="avatars">
{avatars(lang)}
</div>
<p class="avatars-note">{T("16 Freunde zum Freischalten, jeder an seinem Ort. Weitere kommen mit Updates.", "16 friends to unlock, each in its own place. More arrive with updates.")}</p>
</div>
</section>

<section class="alt">
<div class="wrap">
<div class="section-head reveal">
<span class="eyebrow">{T("Mehr als ein Timer", "More than a timer")}</span>
<h2>{T("Kleine Dinge, die dich dranbleiben lassen.", "Little things that keep you going.")}</h2>
</div>
<div class="bento">
<div class="tile watery s4 reveal">
<h3>{T("Auf dem Sperrbildschirm und in der Dynamic Island", "On the Lock Screen and in the Dynamic Island")}</h3>
<p>{T("Dein Begleiter bleibt bei dir, auch wenn das Handy liegt. Dazu Widgets für Home- und Sperrbildschirm.", "Your companion stays with you even while your phone rests. Plus widgets for the Home and Lock Screen.")}</p>
<div class="art">
<div class="island"><img src="{{UP}}assets/img/avatars/turtle.webp" alt="" width="52" height="52"><div class="t">{T("Fokus", "Focus")}<span>{T("mit Schildkröte", "with Turtle")}</span></div><div class="time">18:42</div></div>
<div class="widget-row">
<div class="widget"><small>{T("Heute", "Today")}</small><b>75 min</b><div class="bar"><i></i></div><img src="{{UP}}assets/img/friends/turtle.webp" alt=""></div>
<div class="widget"><small>{T("Serie", "Streak")}</small><b>13 {T("Tage", "days")}</b><div class="bar"><i style="width:90%"></i></div><img src="{{UP}}assets/img/friends/frog.webp" alt="" style="width:64px"></div>
</div>
</div>
</div>
<div class="tile s2 reveal">
<h3>{T("Flaschenpost", "Messages in a bottle")}</h3>
<p>{T("Manchmal bringt dein Begleiter eine Nachricht mit. Manche schreibt jeder Freund selbst.", "Sometimes your companion brings back a note. Some are written by each friend itself.")}</p>
<img class="note-card" src="{{UP}}assets/img/shots/{lang}/note.webp" alt="{T("Eine Flaschenpost von der Schildkröte", "A message in a bottle from the turtle")}" width="700" height="673" loading="lazy">
</div>
<div class="tile s3 reveal">
<h3>{T("Statistik, die sich füllt", "Stats that fill up")}</h3>
<p>{T("Ein Tagesziel wie ein kleines Becken, Serien und eine Wochenkarte zum Teilen.", "A daily goal that fills like a little tank, streaks and a week card to share.")}</p>
<div class="cut-phone"><div class="phone"><img src="{{UP}}assets/img/shots/{lang}/stats.webp" alt="{T("Die Statistik mit Tagesziel, Serie und Wochenverlauf", "The stats with daily goal, streak and the week")}" width="640" height="1391" loading="lazy"></div></div>
</div>
<div class="tile s3 reveal">
<h3>{T("Richte deine Lagune ein", "Make it yours")}</h3>
<p>{T("Zieh Deko über den Sand, dreh sie um oder verstau sie. Deine Freunde kommen vorbei und schauen sie sich an.", "Drag decor across the sand, turn it around or put it away. Your friends drop by to take a look.")}</p>
<div class="cut-phone"><div class="phone"><img src="{{UP}}assets/img/shots/{lang}/arrange.webp" alt="{T("Der Einrichten-Modus im See", "Arrange mode in the lake")}" width="640" height="1391" loading="lazy"></div></div>
</div>
<div class="tile s6 sleep reveal">
<div class="copy">
<h3>{T("Apps schlafen, bis du wieder auftauchst", "Apps sleep until you surface again")}</h3>
<p>{T("Während du dich fokussierst, legt sich die Lagune über die Apps, die dich rausziehen. In jeder Pause sind sie wieder da. Das läuft freiwillig über Apples Bildschirmzeit, und welche Apps du wählst, sieht nicht einmal FocusLagoon.", "While you focus, the lagoon settles over the apps that pull you away. Every break, they’re back. It’s optional and runs on Apple’s Screen Time, and not even FocusLagoon sees which apps you pick.")}</p>
</div>
<div class="phone shield-phone" role="img" aria-label="{T("Eine schlafende App: Deine Schildkröte taucht noch mit dir. Diese App wartet am Ufer, bis ihr um 09:58 auftaucht.", "A sleeping app: Your turtle is still diving with you. This app waits on the shore until you surface at 9:58 AM.")}">
<div class="shield">
<img src="{{UP}}assets/img/avatars/turtle.webp" alt="" width="64" height="64" loading="lazy">
<span class="t">{T("Deine Schildkröte taucht noch mit dir", "Your turtle is still diving with you")}</span>
<span class="s">{T("Diese App wartet am Ufer, bis ihr um 09:58 auftaucht.", "This app waits on the shore until you surface at 9:58 AM.")}</span>
<span class="btn">{T("Zurück zur Lagune", "Back to the lagoon")}</span>
<span class="need">{T("Ich brauche sie", "I need it")}</span>
</div>
</div>
</div>
<div class="tile watery s4 ipad reveal">
<h3>{T("Auch auf dem iPad", "On iPad, too")}</h3>
<p>{T("Mit eigenem Layout für den großen Bildschirm, im Hoch- und im Querformat. Dein Fortschritt kommt über iCloud mit.", "With a layout of its own for the big screen, in portrait and landscape. Your progress comes along through iCloud.")}</p>
<div class="tablet"><img src="{{UP}}assets/img/shots/{lang}/ipad.webp" alt="{T("FocusLagoon auf dem iPad: eine laufende Fokussitzung im Querformat", "FocusLagoon on iPad: a running focus session in landscape")}" width="1400" height="1050" loading="lazy"></div>
</div>
<div class="tile night s2 reveal">
<span class="plus-tag">Lagoon Plus</span>
<h3>{T("Nachtmodus", "Night mode")}</h3>
<p>{T("Die ganze App dunkel, jeder Ort bei Nacht. Oder automatisch, so wie dein Gerät eingestellt ist.", "The whole app in the dark, every place at night. Or automatically, following your device.")}</p>
<div class="cut-phone"><div class="phone"><img src="{{UP}}assets/img/shots/night.webp" alt="{T("Der Fluss bei Nacht", "The river at night")}" width="640" height="1391" loading="lazy"></div></div>
</div>
</div>
</div>
</section>

{water_open("plus", swimmer("pufferfish", "far slow"))}
<div class="wrap">
<div class="plus-card reveal">
<div class="copy">
<span class="eyebrow">Lagoon Plus</span>
<h2>{T("Tauch tiefer ein.", "Dive deeper.")}</h2>
<p>{T("Optional, für alle, die mehr wollen und FocusLagoon unterstützen möchten.", "Optional, for everyone who wants more and would like to support FocusLagoon.")}</p>
<ul class="perks">
<li><span class="pearl"></span>{T("Das Korallenriff: eine eigene Welt mit sechs Freunden", "The coral reef: a world of its own with six friends")}</li>
<li><span class="pearl"></span>{T("Doppelte Perlen und jeden Monat ein Perlengeschenk", "Double pearls and a pearl gift every month")}</li>
<li><span class="pearl"></span>{T("Tiefe Einblicke: wann, mit wem und woran du am besten fokussierst", "Deep insights: when, with whom and on what you focus best")}</li>
<li><span class="pearl"></span>{T("Mehr Klänge, Nachtmodus, das Perlmutt-Icon und die Sandbank-Leiste fürs iPhone", "More sounds, night mode, the mother-of-pearl icon and the Sandbank tab bar on iPhone")}</li>
</ul>
<div class="plans"><span>{T("Monatlich", "Monthly")}</span><span>{T("Jährlich · 1 Woche gratis", "Yearly · 1 week free")}</span><span>{T("Schüler & Studenten", "Pupils & students")}</span><span>{T("Einmal für immer", "Once for life")}</span></div>
</div>
<div class="pic" role="img" aria-label="{T("Das Korallenriff mit seinen Bewohnern", "The coral reef with its residents")}"></div>
</div>
</div>
{water_close()}

<section>
<div class="wrap">
<div class="section-head reveal">
<span class="eyebrow">{T("Versprochen", "Promise")}</span>
<h2>{T("Deine Daten bleiben bei dir.", "Your data stays with you.")}</h2>
</div>
<div class="promise">
<div class="reveal">{ICON_NO_ACCOUNT}<h3>{T("Kein Konto", "No account")}</h3><p>{T("Einfach öffnen und loslegen. Keine Anmeldung, keine E-Mail.", "Just open it and start. No sign-up, no email.")}</p></div>
<div class="reveal">{ICON_NO_ADS}<h3>{T("Keine Werbung", "No ads")}</h3><p>{T("Nichts, was dich ablenkt. Kein Tracking über andere Apps.", "Nothing to distract you. No tracking across other apps.")}</p></div>
<div class="reveal">{ICON_DEVICE}<h3>{T("Auf deinem Gerät", "On your device")}</h3><p>{T("Fortschritt und Aufgaben bleiben auf deinem iPhone oder iPad und in deiner eigenen iCloud.", "Progress and tasks stay on your iPhone or iPad and in your own iCloud.")}</p></div>
</div>
<p class="center" style="text-align:center;margin-top:28px"><a href="{{UP}}{PAGES["privacy"][0 if de else 1]}">{T("Zur Datenschutzerklärung", "Read the privacy policy")}</a></p>
</div>
</section>

{water_open("final", swimmer("clownfish", "near") + swimmer("turtle", "back"))}
<div class="wrap reveal">
<img class="icon" src="{{UP}}assets/icon-256.png" alt="" width="116" height="116">
<h2>{T("Bereit für deine erste Sitzung?", "Ready for your first session?")}</h2>
<p class="lead">{T("Dein erster Freund wartet schon in der Lagune.", "Your first friend is already waiting in the lagoon.")}</p>
{store_button(lang)}
<p class="note">{T("Für iPhone und iPad · In 7 Sprachen: Deutsch, Englisch, Spanisch, Französisch, Italienisch, Portugiesisch und Japanisch", "For iPhone and iPad · In 7 languages: English, German, Spanish, French, Italian, Portuguese and Japanese")}</p>
</div>
{water_close()}
"""


HOME = {"de": home("de"), "en": home("en")}

# ---------------------------------------------------------------------------
# Privacy
# ---------------------------------------------------------------------------
PRIVACY = {
    "de": f"""
<h1>Datenschutzerklärung</h1>
<p class="stand">Stand: {PRIVACY_UPDATED["de"]}</p>
<p class="lead">FocusLagoon ist ein Fokus-Timer. Er ist so gebaut, dass deine Daten bei dir bleiben: kein Konto, keine Werbung, kein Tracking.</p>

<h2>Verantwortlicher</h2>
<p>Verantwortlich ist der Anbieter von FocusLagoon (siehe <a href="impressum.html">Impressum</a>). Erreichbar per E-Mail: {email_link()}</p>

<h2>Was auf deinem Gerät bleibt</h2>
<p>Deine Fokussitzungen, eingegebenen Aufgaben, deine Lagune, Perlen, Deko, Flaschenpost und Einstellungen werden auf deinem Gerät (iPhone oder iPad) gespeichert. Es gibt kein Konto und keinen eigenen Server. Wir können diese Daten nicht sehen.</p>

<h2>Dein Vorname (freiwillig)</h2>
<p>Wenn du der App deinen Vornamen gibst, nutzt sie ihn nur, um dich in der App und in Mitteilungen auf deinem Gerät anzusprechen. Er wird mit deinen anderen Daten auf dem Gerät gespeichert (und in deiner iCloud-Kopie, wenn die iCloud-Sicherung an ist) und nie an uns oder einen anderen Dienst gesendet. Du kannst ihn jederzeit in den Einstellungen ändern oder löschen.</p>

<h2>iCloud-Sicherung</h2>
<p>Ist die iCloud-Sicherung an (Einstellungen → iCloud), legt die App eine Kopie deines Fortschritts, samt Sitzungsverlauf und Aufgabennamen, in deiner eigenen iCloud ab (Apples iCloud-Schlüssel-Wert-Speicher). So kommt er auf einem neuen Gerät oder nach einer Neuinstallation zurück, und deine Geräte mit demselben Apple Account können denselben Stand nutzen. Apple speichert diese Kopie unter deinem Apple Account; wir haben keinen Zugriff darauf. Du kannst die Sicherung jederzeit ausschalten, und „Alle Daten zurücksetzen“ löscht auch die Kopie. <a href="https://www.apple.com/de/legal/privacy/">Datenschutzerklärung von Apple</a>.</p>

<h2>Käufe (Lagoon Plus und Unterstützung)</h2>
<p>Zahlungen wickelt ausschließlich Apple über den App Store ab. Um zu prüfen, welche Käufe du hast, fragt die App den App Store auf deinem Gerät. Das bleibt zwischen deinem Gerät und Apple; wir erhalten keine Zahlungsdaten und weder deinen Namen noch deine E-Mail-Adresse. Von Apple bekommen wir nur zusammengefasste Verkaufsberichte, aus denen wir dich nicht erkennen können.</p>

<h2>Mitteilungen, Widgets und Live-Aktivitäten</h2>
<p>Erinnerungen und Hinweise zum Sitzungsende werden lokal auf deinem Gerät geplant; es ist kein Push-Server beteiligt. Widget und Live-Aktivität zeigen Daten aus der App an, die nur zwischen der App und ihrem Widget auf deinem Gerät geteilt werden.</p>

<h2>Apps schlafen lassen (Bildschirmzeit)</h2>
<p>Wenn du möchtest, legt FocusLagoon während einer Fokussitzung Apps schlafen, die du auswählst. Dafür nutzt die App Apples Bildschirmzeit-Schnittstelle (Family Controls) und fragt dich vorher um Erlaubnis. Die Apps wählst du in Apples eigener Liste aus. FocusLagoon bekommt davon nur Kennungen, die allein Apple lesen kann: Welche Apps, Kategorien oder Websites du gewählt hast, erfährt die App nie, und wie lange du welche App nutzt, sieht sie auch nicht. Deine Auswahl bleibt auf deinem Gerät. Sie wird nicht an uns gesendet und nicht in die iCloud-Sicherung der App übernommen.</p>
<p>Tippst du auf dem Bildschirm einer schlafenden App auf „Zurück zur Lagune“, merkt sich die App nur den Zeitpunkt, damit deine Statistik zeigen kann, wie oft du widerstanden hast. Um welche App es ging, weiß sie nicht. Du kannst das jederzeit in der App ausschalten (Einstellungen → Apps schlafen lassen) und die Erlaubnis in den iOS-Einstellungen unter Bildschirmzeit wieder entziehen.</p>

<h2>Keine Nutzungsstatistik, keine Absturzberichte</h2>
<p>Die App sendet derzeit weder Nutzungsstatistik noch Absturzberichte. Führt eine spätere Version so etwas ein, steht es vorher hier: welcher Dienst, welche Daten und mit welchem Schalter du es in der App ausschaltest.</p>

<h2>Kein Tracking, keine Werbung</h2>
<p>FocusLagoon enthält keine Werbung und kein Tracking. Nichts wird genutzt, um dich über andere Apps oder Websites hinweg zu verfolgen, und es werden keine Daten an Werbende oder Datenhändler weitergegeben oder verkauft.</p>

<h2>Diese Website</h2>
<p>Diese Website wird von GitHub Pages bereitgestellt (GitHub Inc., USA). Beim Aufruf verarbeitet GitHub technisch notwendige Daten wie deine IP-Adresse, um die Seite auszuliefern und vor Missbrauch zu schützen. Die Website setzt keine Cookies, lädt keine externen Schriften und enthält keine Analyse-Werkzeuge. Rechtsgrundlage ist unser berechtigtes Interesse an einer sicheren Bereitstellung (Art. 6 Abs. 1 lit. f DSGVO). <a href="https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement">Datenschutzerklärung von GitHub</a>.</p>
<p>Schreibst du uns eine E-Mail, nutzen wir deine Adresse und deine Nachricht nur, um dir zu antworten, und löschen sie, wenn die Anfrage erledigt ist und keine gesetzliche Aufbewahrungspflicht besteht.</p>

<h2>Kinder</h2>
<p>FocusLagoon erhebt wissentlich von niemandem personenbezogene Daten, auch nicht von Kindern.</p>

<h2>Daten löschen</h2>
<p>Einstellungen → Alle Daten zurücksetzen löscht deinen Fortschritt, auf dem Gerät und in iCloud. Löschst du die App, werden alle ihre Daten von deinem Gerät entfernt; die iCloud-Kopie bleibt, damit du deinen Fortschritt später zurückholen kannst. Um auch sie zu löschen, setz die App vor dem Löschen über „Alle Daten zurücksetzen“ zurück. Käufe gehören zu deinem Apple Account und lassen sich jederzeit wiederherstellen.</p>

<h2>Deine Rechte</h2>
<p>Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch gegen Verarbeitungen, die auf berechtigtem Interesse beruhen (Art. 15 bis 21 DSGVO). Schreib uns dazu an {email_link()}. Da wir dich in der Regel nicht identifizieren können, haben wir meist keine Daten, die wir dir zuordnen könnten. Du kannst dich außerdem bei einer Datenschutz-Aufsichtsbehörde beschweren.</p>

<h2>Änderungen</h2>
<p>Wenn sich diese Erklärung ändert, aktualisieren wir diese Seite und das Datum oben.</p>
""",
    "en": f"""
<h1>Privacy Policy</h1>
<p class="stand">Last updated: {PRIVACY_UPDATED["en"]}</p>
<p class="lead">FocusLagoon is a focus timer. It is built so that your data stays with you: no account, no ads, no tracking.</p>

<h2>Who is responsible</h2>
<p>The controller is the provider of FocusLagoon (see <a href="imprint.html">Imprint</a>). Contact by email: {email_link()}</p>

<h2>What stays on your device</h2>
<p>Your focus sessions, the tasks you type, your lagoon, pearls, decor, messages in a bottle and your settings are stored on your device (iPhone or iPad). There is no account and no server of ours. We cannot see this data.</p>

<h2>Your first name (optional)</h2>
<p>If you give the app your first name, it only uses it to address you in the app and in notifications on your device. It is stored with your other data on your device (and in your iCloud copy, if iCloud Backup is on) and is never sent to us or to any other service. You can change or delete it at any time in Settings.</p>

<h2>iCloud Backup</h2>
<p>If iCloud Backup is on (Settings → iCloud), the app keeps a copy of your progress, including your session history and task names, in your own iCloud (Apple's iCloud key-value storage). That way it comes back on a new device or after reinstalling, and your devices signed in to the same Apple Account can share it. Apple stores this copy under your Apple Account; we have no access to it. You can turn it off at any time, and Reset All Data deletes the copy too. <a href="https://www.apple.com/legal/privacy/">Apple's privacy policy</a>.</p>

<h2>Purchases (Lagoon Plus and support)</h2>
<p>All payments are handled by Apple through the App Store. To check which purchases you have, the app asks the App Store on your device. This stays between your device and Apple; we receive no payment details and neither your name nor your email address. Apple only gives us aggregated sales reports that don't identify you.</p>

<h2>Notifications, widgets and Live Activities</h2>
<p>Reminders and "session finished" notifications are scheduled locally on your device; no push server is involved. The widget and the Live Activity show data from the app, shared only between the app and its widget on your device.</p>

<h2>Letting apps sleep (Screen Time)</h2>
<p>If you want, FocusLagoon puts apps you choose to sleep during a focus session. For this, the app uses Apple's Screen Time interface (Family Controls) and asks for your permission first. You choose the apps in Apple's own list. FocusLagoon only receives identifiers that Apple alone can read: it never learns which apps, categories or websites you chose, and it doesn't see how long you use any app either. Your choice stays on your device. It is not sent to us and is not included in the app's iCloud Backup.</p>
<p>If you tap "Back to the lagoon" on the screen a sleeping app shows, the app only notes the time, so your stats can show how often you resisted. It doesn't know which app it was. You can turn this off in the app at any time (Settings → Let apps sleep) and withdraw the permission in iOS Settings under Screen Time.</p>

<h2>No usage statistics, no crash reports</h2>
<p>The app currently sends neither usage statistics nor crash reports. If a later version adds them, this page will say so first: which service, which data, and the switch in the app that turns it off.</p>

<h2>No tracking, no ads</h2>
<p>FocusLagoon contains no advertising and no tracking. Nothing is used to follow you across other apps or websites, and no data is shared with or sold to advertisers or data brokers.</p>

<h2>This website</h2>
<p>This website is hosted on GitHub Pages (GitHub Inc., USA). When you visit it, GitHub processes technically necessary data such as your IP address to deliver the page and protect it from abuse. The website sets no cookies, loads no external fonts and contains no analytics. Legal basis: our legitimate interest in providing it securely (Art. 6(1)(f) GDPR). <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub's privacy statement</a>.</p>
<p>If you email us, we use your address and message only to reply, and delete them once the request is settled and no legal retention duty applies.</p>

<h2>Children</h2>
<p>FocusLagoon does not knowingly collect personal data from anyone, including children.</p>

<h2>Deleting your data</h2>
<p>Settings → Reset All Data deletes your progress, on your device and in iCloud. Deleting the app removes all of its data from your device; the iCloud copy stays, so you can bring your progress back later. To delete that copy as well, use Reset All Data before deleting the app. Purchases belong to your Apple Account and can be restored at any time.</p>

<h2>Your rights</h2>
<p>You have the right to access, rectification, erasure, restriction of processing, data portability and to object to processing based on legitimate interest (Art. 15–21 GDPR). Write to {email_link()}. As we usually cannot identify you, we generally hold no data we could attribute to you. You may also complain to a data protection supervisory authority.</p>

<h2>Changes</h2>
<p>If this policy changes, we will update this page and the date above.</p>
""",
}

# ---------------------------------------------------------------------------
# Terms
# ---------------------------------------------------------------------------
TERMS = {
    "de": f"""
<h1>Nutzungsbedingungen</h1>
<p class="stand">Stand: {UPDATED["de"]}</p>

<h2>1. Geltungsbereich und Lizenz</h2>
<p>Diese Bedingungen gelten für die App FocusLagoon für iPhone und iPad (Anbieter siehe <a href="impressum.html">Impressum</a>). Für die Nutzung gilt die <a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">Standard-Lizenzvereinbarung für Apps von Apple (EULA)</a>. Diese Seite ergänzt sie um Informationen zu Käufen in der App.</p>

<h2>2. Kostenlose Nutzung</h2>
<p>FocusLagoon ist kostenlos nutzbar. Perlen, die Währung im Spiel, verdienst du durch Fokussitzungen; sie lassen sich nicht kaufen, haben keinen Geldwert und können nicht ausgezahlt oder übertragen werden.</p>

<h2>3. Lagoon Plus</h2>
<p>Lagoon Plus schaltet zusätzliche Inhalte und Funktionen frei. Es gibt diese Möglichkeiten:</p>
<ul>
<li><strong>Monatsabo</strong>: verlängert sich automatisch jeden Monat.</li>
<li><strong>Jahresabo</strong>: verlängert sich automatisch jedes Jahr. Wenn angeboten, beginnt es mit einer kostenlosen Testwoche; kündigst du mindestens 24 Stunden vor ihrem Ende, zahlst du nichts.</li>
<li><strong>Jahresabo für Schüler und Studenten</strong>: das Jahresabo mit einem günstigeren Preis im ersten Jahr, danach zum normalen Jahrespreis. Es richtet sich an Schüler und Studenten; einen Nachweis verlangen wir nicht.</li>
<li><strong>Lebenslang</strong>: eine einmalige Zahlung, kein Abo. Plus bleibt dauerhaft freigeschaltet.</li>
</ul>
<p>Die aktuellen Preise siehst du in der App und im App Store, bevor du kaufst. Preise können sich für neue Käufe ändern; bei einer Preiserhöhung eines laufenden Abos informiert dich Apple vorher und holt, wo nötig, deine Zustimmung ein.</p>

<h2>4. Zahlung, Verlängerung und Kündigung</h2>
<p>Die Zahlung wird bei Bestätigung des Kaufs deinem Apple Account belastet. Ein Abo verlängert sich automatisch zum jeweiligen Preis, wenn du es nicht mindestens 24 Stunden vor Ende des laufenden Zeitraums kündigst; die Verlängerung wird innerhalb von 24 Stunden vor Ende des Zeitraums berechnet. Du kannst Abos jederzeit in den Einstellungen deines Geräts unter deinem Apple Account → Abonnements verwalten und kündigen, oder direkt in FocusLagoon über Einstellungen → Abo verwalten. Nach einer Kündigung bleibt Plus bis zum Ende des bezahlten Zeitraums aktiv. Ein ungenutzter Teil einer kostenlosen Testphase verfällt, wenn du ein Abo kaufst.</p>

<h2>5. Unterstützungskäufe</h2>
<p>Auf der Unterstützungsseite kannst du FocusLagoon freiwillig mit einmaligen Käufen unterstützen. Als Dankeschön zieht ein besonderer Freund in deine Lagune ein. Diese Käufe sind keine Spenden, sondern normale Käufe in der App.</p>

<h2>6. Wiederherstellen und Erstattungen</h2>
<p>Käufe gehören zu deinem Apple Account. Über „Käufe wiederherstellen“ in der App bekommst du sie auf jedem Gerät mit demselben Apple Account zurück. Erstattungen und ein gesetzliches Widerrufsrecht laufen über Apple, weil Apple der Verkäufer ist: <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</p>

<h2>7. Verfügbarkeit und Inhalte</h2>
<p>Wir entwickeln FocusLagoon weiter. Dabei können sich Inhalte und Funktionen ändern. Was du mit Lagoon Plus bezahlt hast, nehmen wir dir nicht ohne gleichwertigen Ersatz weg. Dein Fortschritt liegt auf deinem Gerät und, wenn du sie einschaltest, in deiner iCloud-Sicherung; für Datenverlust durch Löschen der App ohne Sicherung können wir nichts tun.</p>

<h2>8. Haftung</h2>
<p>Wir haften unbeschränkt bei Vorsatz und grober Fahrlässigkeit sowie bei Verletzung von Leben, Körper oder Gesundheit. Im Übrigen gelten die Bestimmungen der Apple-EULA, soweit gesetzlich zulässig. Gesetzliche Verbraucherrechte bleiben unberührt.</p>

<h2>9. Kontakt</h2>
<p>Fragen zu diesen Bedingungen: {email_link()}.</p>
""",
    "en": f"""
<h1>Terms of Use</h1>
<p class="stand">Last updated: {UPDATED["en"]}</p>

<h2>1. Scope and licence</h2>
<p>These terms apply to the FocusLagoon app for iPhone and iPad (provider: see <a href="imprint.html">Imprint</a>). Your use of the app is governed by <a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">Apple's Standard Licensed Application End User License Agreement (EULA)</a>. This page adds information about in-app purchases.</p>

<h2>2. Free use</h2>
<p>FocusLagoon is free to use. Pearls, the in-game currency, are earned through focus sessions; they cannot be bought, have no monetary value and cannot be cashed out or transferred.</p>

<h2>3. Lagoon Plus</h2>
<p>Lagoon Plus unlocks additional content and features. The options are:</p>
<ul>
<li><strong>Monthly</strong>: renews automatically every month.</li>
<li><strong>Yearly</strong>: renews automatically every year. Where offered, it starts with a free trial week; cancel at least 24 hours before it ends and you pay nothing.</li>
<li><strong>Yearly for pupils and students</strong>: the yearly plan with a lower price for the first year, then the regular yearly price. It is meant for pupils and students; we don't ask for proof.</li>
<li><strong>Lifetime</strong>: a one-time payment, not a subscription. Plus stays unlocked permanently.</li>
</ul>
<p>Current prices are shown in the app and on the App Store before you buy. Prices may change for new purchases; if the price of a running subscription goes up, Apple informs you in advance and asks for your consent where required.</p>

<h2>4. Payment, renewal and cancellation</h2>
<p>Payment is charged to your Apple Account when you confirm the purchase. A subscription renews automatically at the then-current price unless you cancel at least 24 hours before the end of the current period; renewal is charged within 24 hours before the period ends. You can manage and cancel subscriptions at any time in your device's settings under your Apple Account → Subscriptions, or in FocusLagoon under Settings → Manage Subscription. After cancelling, Plus stays active until the end of the paid period. Any unused part of a free trial is forfeited when you purchase a subscription.</p>

<h2>5. Support purchases</h2>
<p>On the support screen you can voluntarily support FocusLagoon with one-time purchases. As a thank-you, a special friend moves into your lagoon. These are regular in-app purchases, not donations.</p>

<h2>6. Restoring and refunds</h2>
<p>Purchases belong to your Apple Account. "Restore Purchases" in the app brings them back on any device using the same Apple Account. Refunds and any statutory right of withdrawal are handled by Apple, as Apple is the seller: <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</p>

<h2>7. Availability and content</h2>
<p>We keep developing FocusLagoon, so content and features may change. We won't take away what you paid for with Lagoon Plus without equivalent replacement. Your progress lives on your device and, if you turn it on, in your iCloud Backup; we cannot recover data lost by deleting the app without a backup.</p>

<h2>8. Liability</h2>
<p>We are liable without limitation for intent and gross negligence and for injury to life, body or health. Otherwise the provisions of Apple's EULA apply to the extent permitted by law. Statutory consumer rights remain unaffected.</p>

<h2>9. Contact</h2>
<p>Questions about these terms: {email_link()}.</p>
""",
}

# ---------------------------------------------------------------------------
# Support
# ---------------------------------------------------------------------------
SUPPORT = {
    "de": f"""
<h1>Support</h1>
<div class="contact">
<img class="avatar" src="{{UP}}assets/img/avatars/seaOtter.webp" alt="" width="66" height="66">
<div><b>Schreib mir einfach.</b><span>Ich lese jede Nachricht und antworte meist innerhalb von ein, zwei Tagen.</span></div>
<a class="pebble mailbtn" href="#">{ICON_MAIL}E-Mail schreiben</a>
</div>
<p>Adresse: {email_link()}. Hilfreich sind dein Gerät (iPhone oder iPad und welches Modell), die iOS-Version und die App-Version (in FocusLagoon unter Einstellungen, ganz unten).</p>
<h2>Häufige Fragen</h2>
<details><summary>Wie stelle ich meine Käufe wieder her?</summary><p>Öffne in FocusLagoon die Einstellungen und tippe auf „Käufe wiederherstellen“. Du musst mit demselben Apple Account angemeldet sein, mit dem du gekauft hast.</p></details>
<details><summary>Wie kündige ich Lagoon Plus?</summary><p>In FocusLagoon unter Einstellungen → Abo verwalten, oder in der Einstellungen-App: dein Name → Abonnements → FocusLagoon. Plus bleibt bis zum Ende des bezahlten Zeitraums aktiv.</p></details>
<details><summary>Wie bekomme ich mein Geld zurück?</summary><p>Erstattungen laufen über Apple, nicht über uns: <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</p></details>
<details><summary>Was ist das Angebot für Schüler und Studenten?</summary><p>Das Jahresabo mit einem günstigeren Preis im ersten Jahr, danach gilt der normale Jahrespreis. Wir verlangen keinen Nachweis und vertrauen dir.</p></details>
<details><summary>Wie lasse ich Apps schlafen, während ich mich fokussiere?</summary><p>Öffne in FocusLagoon die Einstellungen und tippe unter „App-Sperre“ auf „Apps schlafen lassen“. iOS fragt einmal nach der Erlaubnis für Bildschirmzeit, dann wählst du Apps, Kategorien oder Websites in Apples eigener Liste. Gesperrt sind sie nur, solange die Fokus-Uhr läuft. Ausschalten kannst du das an derselben Stelle.</p></details>
<details><summary>Ich brauche kurz eine gesperrte App. Was nun?</summary><p>Tippe auf dem Sperrbild der App auf „Ich brauche sie“ und pausiere den Fokus in der Lagune. Solange du pausierst, ist alles frei. Auch in jeder Pause und am Ende der Sitzung sind die Apps sofort wieder da.</p></details>
<details><summary>Eine App bleibt gesperrt oder wird gar nicht gesperrt.</summary><p>Bleibt eine App gesperrt, obwohl der Fokus vorbei ist, öffne sie einfach noch einmal. Das passiert, wenn dein Gerät aus war, als der Fokus endete. Ein offener Fokus ohne feste Zeit sperrt höchstens 3 Stunden. Wird nichts gesperrt, fehlt meist die Erlaubnis: Erlaube FocusLagoon in der Einstellungen-App unter Bildschirmzeit. Ist Bildschirmzeit auf dem Gerät aus oder eingeschränkt, zum Beispiel durch die Familienfreigabe, kann FocusLagoon dort keine Apps sperren.</p></details>
<details><summary>Sieht FocusLagoon, welche Apps ich sperre?</summary><p>Nein. Die Auswahl bleibt bei Apple auf deinem Gerät. FocusLagoon erfährt weder, welche Apps du gewählt hast, noch wie lange du sie nutzt. Mehr dazu in der <a href="datenschutz.html">Datenschutzerklärung</a>.</p></details>
<details><summary>Ich habe ein neues iPhone oder iPad. Wie kommt mein Fortschritt mit?</summary><p>Schalte vorher in FocusLagoon unter Einstellungen die iCloud-Sicherung ein. Auf dem neuen Gerät mit demselben Apple Account kommt dein Fortschritt dann von selbst zurück.</p></details>
<details><summary>Ich bekomme keine Erinnerungen.</summary><p>Prüfe in der Einstellungen-App unter Mitteilungen → FocusLagoon, ob Mitteilungen erlaubt sind, und ob ein Fokus-Modus sie gerade stummschaltet.</p></details>
<details><summary>Kann ich Perlen kaufen?</summary><p>Nein. Perlen verdienst du nur durch Fokussitzungen. Plus-Mitglieder bekommen doppelte Perlen und einmal im Monat ein Perlengeschenk.</p></details>
<details><summary>Wie lösche ich meine Daten?</summary><p>Einstellungen → Alle Daten zurücksetzen löscht deinen Fortschritt auf dem Gerät und in iCloud. Mehr dazu in der <a href="datenschutz.html">Datenschutzerklärung</a>.</p></details>
""",
    "en": f"""
<h1>Support</h1>
<div class="contact">
<img class="avatar" src="{{UP}}assets/img/avatars/seaOtter.webp" alt="" width="66" height="66">
<div><b>Just write to me.</b><span>I read every message and usually reply within a day or two.</span></div>
<a class="pebble mailbtn" href="#">{ICON_MAIL}Send an email</a>
</div>
<p>Address: {email_link()}. Helpful: your device (iPhone or iPad, and which model), iOS version and app version (in FocusLagoon Settings, at the bottom).</p>
<h2>Frequently asked questions</h2>
<details><summary>How do I restore my purchases?</summary><p>Open Settings in FocusLagoon and tap "Restore Purchases". Make sure you're signed in with the Apple Account you bought with.</p></details>
<details><summary>How do I cancel Lagoon Plus?</summary><p>In FocusLagoon under Settings → Manage Subscription, or in the Settings app: your name → Subscriptions → FocusLagoon. Plus stays active until the end of the paid period.</p></details>
<details><summary>How do I get a refund?</summary><p>Refunds are handled by Apple, not by us: <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</p></details>
<details><summary>What is the offer for pupils and students?</summary><p>The yearly plan with a lower price for the first year, then the regular yearly price. We don't ask for proof; we trust you.</p></details>
<details><summary>How do I let apps sleep while I focus?</summary><p>Open Settings in FocusLagoon and tap "Let apps sleep" under "App lock". iOS asks once for Screen Time permission, then you choose apps, categories or websites in Apple's own list. They are only locked while the focus clock is running. You can turn it off in the same place.</p></details>
<details><summary>I need a locked app for a moment. What now?</summary><p>On the app's lock screen, tap "I need it" and pause the focus in the lagoon. While you pause, everything is free. The apps are also back in every break and as soon as the session ends.</p></details>
<details><summary>An app stays locked, or isn't locked at all.</summary><p>If an app stays locked although the focus is over, just open it once more. That happens when your device was off when the focus ended. An open focus without a set time locks for 3 hours at most. If nothing gets locked, the permission is usually missing: allow FocusLagoon in the Settings app under Screen Time. If Screen Time is off or restricted on the device, for example by Family Sharing, FocusLagoon can't lock apps there.</p></details>
<details><summary>Can FocusLagoon see which apps I lock?</summary><p>No. Your selection stays with Apple on your device. FocusLagoon learns neither which apps you chose nor how long you use them. More in the <a href="privacy.html">Privacy Policy</a>.</p></details>
<details><summary>I got a new iPhone or iPad. How do I move my progress?</summary><p>Turn on iCloud Backup in FocusLagoon Settings first. On the new device, signed in to the same Apple Account, your progress comes back by itself.</p></details>
<details><summary>I don't get reminders.</summary><p>In the Settings app, check Notifications → FocusLagoon, and whether a Focus mode is silencing them.</p></details>
<details><summary>Can I buy pearls?</summary><p>No. Pearls are earned only through focus sessions. Plus members get double pearls and a monthly pearl gift.</p></details>
<details><summary>How do I delete my data?</summary><p>Settings → Reset All Data deletes your progress on the device and in iCloud. More in the <a href="privacy.html">Privacy Policy</a>.</p></details>
""",
}

IMPRINT = {
    "de": f"""
<h1>Impressum</h1>
<p>Angaben gemäß § 5 DDG:<br>{v("name", "VOR- UND NACHNAME")}<br>{address_lines()}E-Mail: {email_link()}</p>
""",
    "en": f"""
<h1>Imprint</h1>
<p>Information according to § 5 DDG (German law):<br>{v("name", "FULL NAME")}<br>{address_lines()}Email: {email_link()}</p>
""",
}

META = {
    "home": {"de": ("FocusLagoon", "FocusLagoon: Pomodoro-Fokus-Timer mit Meeresfreunden für iPhone und iPad."), "en": ("FocusLagoon", "FocusLagoon: a Pomodoro focus timer with sea friends for iPhone and iPad.")},
    "privacy": {"de": ("Datenschutz", "Datenschutzerklärung der App FocusLagoon."), "en": ("Privacy Policy", "Privacy policy of the FocusLagoon app.")},
    "terms": {"de": ("Nutzungsbedingungen", "Nutzungsbedingungen und Abo-Bedingungen von FocusLagoon."), "en": ("Terms of Use", "Terms of use and subscription terms of FocusLagoon.")},
    "support": {"de": ("Support", "Hilfe und Kontakt für FocusLagoon."), "en": ("Support", "Help and contact for FocusLagoon.")},
    "imprint": {"de": ("Impressum", "Impressum von FocusLagoon."), "en": ("Imprint", "Imprint of FocusLagoon.")},
}


CONTENT = {"home": HOME, "privacy": PRIVACY, "terms": TERMS, "support": SUPPORT, "imprint": IMPRINT}

def not_found():
    base = "/focuslagoon/"
    html = f"""<!DOCTYPE html>
<html lang="de" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Nicht gefunden – FocusLagoon</title>
<meta name="robots" content="noindex">
<link rel="icon" type="image/png" href="{base}assets/favicon.png">
<link rel="stylesheet" href="{base}assets/style.css?v={CSS_VERSION}">
<script>document.documentElement.classList.replace("no-js","js");setTimeout(function(){{if(!window.__lagoon)document.documentElement.classList.remove("js")}},2500)</script>
</head>
<body>
<header class="site-head"><div class="wrap">
<a class="brand" href="{base}"><img src="{base}assets/icon-256.png" alt="" width="34" height="34">FocusLagoon</a>
</div></header>
<main>
{water_open("page-hero lost")}
<div class="wrap">
<img class="buddy" src="{base}assets/img/friends/pufferfish.webp" alt="" width="260" height="224">
<h1>Hier schwimmt nichts.</h1>
<p>Diese Seite gibt es nicht. · This page doesn’t exist.</p>
<p class="actions"><a class="pebble" href="{base}">Zur Startseite</a> <a class="pebble ghost" href="{base}en/">Home (English)</a></p>
</div>
{water_close()}
</main>
<script src="{base}assets/site.js?v={JS_VERSION}" defer></script>
</body>
</html>
"""
    (ROOT / "404.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    not_found()
    for key, texts in CONTENT.items():
        for lang in ("de", "en"):
            title, desc = META[key][lang]
            page(key, lang, title, desc, texts[lang])
    missing = [k for k, val in OWNER.items() if not val]
    print("built", 2 * len(CONTENT), "pages; still empty:", ", ".join(missing) or "nothing")
