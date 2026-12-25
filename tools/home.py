"""The home page: one dive from the surface of the lagoon to the sea floor.

Every zone is a <section class="zone"> with its depth in metres; assets/dive.css paints the water so that each zone
ends in the colour the next one begins with. Friends come from tools/friends.json, drawings from tools/art.mjs."""
import html
import json
from pathlib import Path

import scenery

ROOT = Path(__file__).resolve().parent.parent
FRIENDS = json.loads((ROOT / "tools/friends.json").read_text(encoding="utf-8"))
BY_ID = {f["id"]: f for f in FRIENDS}
BOXES = json.loads((ROOT / "tools/boxes.json").read_text(encoding="utf-8"))
# Drawings with a night of their own (from 1.1 on), written by tools/art.mjs.
NIGHTS = set(json.loads((ROOT / "tools/nights.json").read_text(encoding="utf-8")))

# The places in the order the journey opens them. `minutes`: focus time until a place is discovered.
# `live`: who swims in its bubble, with x, y and size in percent of the bubble (state 0 sits, 1 swims, 5 walks).
# who lives where in the bubble: name, left, top, size (percent of the bubble), state. As in the app, one that floats has the
# water line at 66 % of its height, one that sits has its perch at 74 %.
PLACES = [
    {"id": "lagoon", "minutes": 0, "de": ("Lagune", "in der Lagune", "Eine sonnige Bucht mit warmem Sand. Hier beginnt jede Reise."),
     "en": ("Lagoon", "in the lagoon", "A sunny bay with warm sand. Where every journey starts."),
     "live": [("turtle", 24, 34, 34, 1), ("seahorse", 60, 26, 22, 1), ("pufferfish", 66, 52, 20, 1), ("hermitCrab", 44, 76, 15, 0)]},
    {"id": "lake", "minutes": 120, "de": ("See", "im See", "Stilles grünes Wasser, Seerosen und ein leises Froschkonzert."),
     "en": ("Lake", "in the lake", "Still green water, lily pads and a quiet frog chorus."),
     "live": [("koi", 22, 44, 28, 1), ("axolotl", 54, 60, 26, 1), ("duckling", 40, 24.100, 18, 1), ("frog", 27.800, 24.200, 15, 0)]},
    {"id": "river", "minutes": 300, "de": ("Fluss", "im Fluss", "Klares, fließendes Wasser über glatten Steinen."),
     "en": ("River", "in the river", "Clear, moving water over smooth stones."),
     "live": [("salmon", 34, 42, 28, 1), ("catfish", 56, 60, 28, 1), ("beaver", 21.500, 14.600, 19, 0), ("crayfish", 44, 77, 16, 0)]},
    {"id": "ocean", "minutes": 500, "de": ("Ozean", "im Ozean", "Offenes blaues Wasser, so weit du schauen kannst."),
     "en": ("Ocean", "in the ocean", "Open blue water as far as you can see."),
     "live": [("whale", 20, 30, 42, 1), ("octopus", 57, 54, 27, 1), ("dolphin", 57, 20, 26, 1), ("sunfish", 19, 14, 20, 1)]},
    {"id": "polar", "minutes": 850, "de": ("Eismeer", "im Eismeer", "Oben Eis, darunter klares, kaltes Wasser."),
     "en": ("Polar Sea", "in the polar sea", "Ice above, crisp water below."),
     "live": [("sealPup", 28, 48, 30, 1), ("narwhal", 52, 62, 32, 1), ("penguin", 25, 17.100, 22, 0), ("puffin", 55.400, 15.900, 17, 0)]},
    {"id": "deepSea", "minutes": 1250, "de": ("Tiefsee", "in der Tiefsee", "Dunkel und ruhig, beleuchtet von Tieren, die leuchten."),
     "en": ("Deep Sea", "in the deep sea", "Dark and calm, lit by creatures that glow."),
     "live": [("anglerfish", 26, 38, 30, 1), ("jellyfish", 58, 20, 26, 1), ("dumboOctopus", 54, 58, 22, 1), ("lanternfish", 30, 18, 20, 1)]},
    {"id": "coralReef", "minutes": None, "de": ("Korallenriff", "im Korallenriff", "Warmes, flaches Wasser, Sonnenflecken auf dem Sand und Korallen in allen Farben."),
     "en": ("Coral Reef", "in the coral reef", "Warm, shallow water, sunlight dancing on the sand and corals in every colour."),
     "live": [("blueTang", 26, 36, 26, 1), ("clownfish", 56, 54, 22, 1), ("reefShark", 50, 20, 30, 1), ("lionfish", 28, 60, 24, 1)]},
]
PLACE = {p["id"]: p for p in PLACES}

# Letters from the bottle, as they are in the app (some friends sign theirs).
LETTERS = {
    "de": [("Notiz an mich: Das Handy war gar nicht so spannend.", "eine Krabbe"),
           ("Ich kann stundenlang unter Wasser schlafen, mit einem einzigen Atemzug. Ein guter Atemzug reicht weit.", "Schildkröte"),
           ("Ich hab deine Ablenkungen in ein Glas gesteckt und den Deckel zugedreht. Gern geschehen.", "Oktopus"),
           ("Lieber Mensch, hör auf zu scrollen. Gruß, eine Möwe, die es auch nicht schafft.", ""),
           ("Ich hab mich mal bei einer Deadline aufgeblasen. Nicht zu empfehlen.", "Kugelfisch"),
           ("Der Mond bewegt den ganzen Ozean und schaut nie auf sein Handy.", ""),
           ("Ich muss immer wieder zum Atmen auftauchen, auch mitten in der schönsten Tiefe. Pausen gehören zum Tauchen dazu.", "Kleiner Wal"),
           ("Grüße vom Leuchtturm. Wir haben dich arbeiten sehen. Stark.", "")],
    "en": [("Note to self: the phone was not that interesting.", "a crab"),
           ("I can sleep underwater for hours on a single breath. One good breath goes a long way.", "Turtle"),
           ("I put your distractions in a jar and screwed the lid on. You’re welcome.", "Octopus"),
           ("Dear human, please stop scrolling. Love, a seagull who can’t stop either.", ""),
           ("I puffed up once during a deadline. Do not recommend.", "Pufferfish"),
           ("The moon moves the whole ocean and never checks its messages.", ""),
           ("I have to come up for air again and again, even in the loveliest deep. Breaks are part of diving.", "Little Whale"),
           ("Greetings from the lighthouse. We saw you working. Nice.", "")],
}

ICON_DOWN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.400" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14m0 0-6-6m6 6 6-6"/></svg>'
ICON_UP = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.400" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5m0 0-6 6m6-6 6 6"/></svg>'
ICON_MOON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.300 14.600A8.600 8.600 0 0 1 9.400 3.700a.6.6 0 0 0-.8-.7 9.800 9.800 0 1 0 12.400 12.400.6.6 0 0 0-.7-.8z"/></svg>'


def fmt(n):
    return f"{n:g}"


def moonlit(name, img, cls="", style="", up="{UP}"):
    """The picture `img` of a drawing; one that has a night of its own shows that when it is dark."""
    if name not in NIGHTS:
        return img
    more = (f' class="{cls}"' if cls else "") + (f' style="{style}"' if style else "")
    return f'<picture{more}><source class="night-pic" media="(prefers-color-scheme: dark)" srcset="{up}assets/art/{name}-night.webp">{img}</picture>'


def pal(riv, cls="", state=1, w=520, h=520, kind="friends", style="", eager=False, up="{UP}", alt="", extra="", dark=False):
    """A friend: its picture, which assets/live.js swaps for the living one. `dark`: it lives where it is always night."""
    s = f' style="{style}"' if style else ""
    k = "" if kind == "friends" else f' data-kind="{kind}"'
    load = ' fetchpriority="low"' if eager else ' loading="lazy"'
    own = f"{kind}/{riv}" in NIGHTS  # it has a night of its own
    img = f'<img src="{up}assets/art/{kind}/{riv}{"-night" if dark and own else ""}.webp" alt="{alt}" width="{w}" height="{h}"{load} decoding="async">'
    img = img if dark else moonlit(f"{kind}/{riv}", img, up=up)
    cls = f"{cls} lively" if own else cls
    extra += " data-dark" if dark and own else ""
    return f'<span class="pal {cls}" data-riv="{riv}" data-state="{state}"{k}{s}{extra}>{img}</span>'


def friend(fid, cls="", state=1, style="", **more):
    return pal(BY_ID[fid]["file"], cls, state, style=style, **more)


def decor(name, x, bottom, size, cls="", flip=False, live=False, style="", dark=False):
    """A piece of decor with its foot at `bottom` (percent). `size`: up to 20 a share of the scene's width, above that pixels.
    `dark`: it stands where it is always night."""
    s = f"--x:{fmt(x)}%;--b:{fmt(bottom)}%;--s:{fmt(size)}{'%' if size <= 20 else 'px'};{'--f:-1;' if flip else ''}{style}"
    if live:
        return pal(name, f"decor {cls}", 0, 560, 560, "decor", s, dark=dark)
    return decor_image(name, cls, s, dark)


def decor_image(name, cls, style, dark=False, up="{UP}", lazy=' loading="lazy"'):
    """The picture of a piece of decor."""
    def img(suffix="", more=""):
        return f'<img{more} src="{up}assets/art/decor/{name}{suffix}.webp" alt="" width="360" height="360"{lazy} decoding="async"'
    if f"decor/{name}" not in NIGHTS:
        return img(more=f' class="decor {cls}"') + f' style="{style}">'
    if dark:
        return img("-night", f' class="decor moonlit {cls}"') + f' style="{style}">'
    return moonlit(f"decor/{name}", img() + ">", f"decor moonlit {cls}", style, up)


def focus_time(minutes, lang):
    h, m = divmod(minutes, 60)
    if lang == "de":
        return f"{h} Std." + (f" {m} Min." if m else "")
    return f"{h} hr" + (f" {m} min" if m else "")


def place_note(p, lang):
    de = lang == "de"
    if p["minutes"] == 0:
        return "Von Anfang an offen" if de else "Open from the start"
    if p["minutes"] is None:
        return "Eine eigene Welt mit Lagoon Plus" if de else "A world of its own with Lagoon Plus"
    t = focus_time(p["minutes"], lang)
    return f"Entdeckt nach {t} Fokus" if de else f"Discovered after {t} of focus"


def price_note(f, lang):
    de = lang == "de"
    where = PLACE[f["home"]][lang][1]
    where = f"Lebt {where}" if de else f"Lives {where}"
    if f["kind"] == "support":
        how = "zieht als Dankeschön ein, wenn du FocusLagoon unterstützt" if de else "moves in as a thank-you when you support FocusLagoon"
    elif f["price"] == 0 and f["kind"] == "pearls":
        how = "von Anfang an dabei" if de else "with you from the start"
    elif f["price"] == 0:
        how = "kommt mit Lagoon Plus" if de else "comes with Lagoon Plus"
    else:
        n = f"{f['price']:,}".replace(",", "." if de else ",")
        how = f"{n} Perlen" if de else f"{n} pearls"
        if f["kind"] == "plus":
            how += " mit Lagoon Plus" if de else " with Lagoon Plus"
    return f"{where} · {how}"


def picture(name, night=True, cls="", alt="", size=1000, eager=False):
    """A place, by day and (where the device or the visitor wants it) by night."""
    dark = f'<source class="night-pic" media="(prefers-color-scheme: dark)" srcset="{{UP}}assets/art/{name}-night.webp">' if night else ""
    return f'<picture class="{cls}">{dark}<img src="{{UP}}assets/art/{name}.webp" alt="{alt}" width="{size}" height="{size}" loading="lazy" decoding="async"></picture>'


def bubble_shine():
    return '<svg class="shine" viewBox="0 0 100 100" aria-hidden="true"><path d="M9.500 38A42.500 42.500 0 0 1 37 9.800" fill="none" stroke="#fff" stroke-width="1.900" stroke-linecap="round" opacity=".6"/><circle cx="44.500" cy="8.800" r="1.100" fill="#fff" opacity=".6"/><path d="M89.500 66A42.500 42.500 0 0 1 72 86.500" fill="none" stroke="#fff" stroke-width="1.300" stroke-linecap="round" opacity=".35"/></svg>'


# ---------------------------------------------------------------- The zones

def surface(lang, T, store):
    return f"""
<section class="zone surface" id="top" data-depth="0" data-name="{T('Oberfläche', 'Surface')}">
<div class="sky" aria-hidden="true"><i class="stars"></i>{scenery.CLOUDS}</div>
<button class="sun js-only" type="button" aria-label="{T('Nacht werden lassen', 'Turn it to night')}" data-day="{T('Tag werden lassen', 'Turn it to day')}"><i class="sun-disc"></i><i class="moon-disc"></i></button>
<div class="far" aria-hidden="true">{scenery.isles()}<i class="wave back"></i><i class="light"></i></div>
<div class="wrap hero">
<div class="hero-text">
<h1>{T('<span>Konzentrier dich.</span> Ein Freund taucht mit.', '<span>Focus.</span> A friend dives in with you.')}</h1>
<p class="lead">{T('Such dir einen Wasserfreund aus, stell den Timer und leg das Handy weg. Er schwimmt mit dir, bis die Zeit um ist, und zieht dann in deine Lagune.', 'Pick a water friend, set the timer and put your phone down. It swims with you until the time is up, then moves into your lagoon.')}</p>
<div class="actions">{store}<a class="pebble ghost" href="#{T('lagune', 'lagoon')}">{ICON_DOWN}{T('Abtauchen', 'Dive in')}</a></div>
<p class="note">{T('<span>Kostenlos · Kein Konto</span><i> · </i><span>Keine Werbung · Für iPhone und iPad</span>', '<span>Free · No account</span><i> · </i><span>No ads · For iPhone and iPad</span>')}</p>
</div>
<div class="hero-scene">
<div class="float">
{scenery.ring('back')}
<div class="phone"><span class="pane"><img src="{{UP}}assets/art/shots/{lang}/focus.webp" alt="{T('Eine laufende Fokussitzung: die Schildkröte im Timer-Ring, darunter die Restzeit', 'A running focus session: the turtle inside the timer ring, the time left below')}" width="640" height="1391" fetchpriority="high"></span></div>
</div>
{friend('duckling', 'on-water', 1)}
</div>
</div>
<div class="sea" aria-hidden="true"><i class="wave front"></i><i class="crest"></i><i class="veil"></i></div>
<div class="hero-scene over" aria-hidden="true"><div class="float">{scenery.ring('front')}</div></div>
{friend('turtle', 'diver', 1, eager=True)}
</section>"""


def lagoon(lang, T):
    pick = ["turtle", "pufferfish", "seahorse", "parrotfish", "hermitCrab"]
    faces = "".join(
        f'<button type="button" class="face" role="radio" aria-checked="{"true" if i == 0 else "false"}" data-id="{f}" aria-label="{BY_ID[f][lang]["name"]}"><img src="{{UP}}assets/art/faces/{BY_ID[f]["file"]}.webp" alt="" width="168" height="168" loading="lazy" decoding="async"></button>'
        for i, f in enumerate(pick))
    ticks = "".join(f'<circle cx="160" cy="20" r="2.600" transform="rotate({a} 160 160)"/>' for a in range(0, 360, 45))
    return f"""
<section class="zone lagoon" id="{T('lagune', 'lagoon')}" data-depth="5" data-name="{T('Lagune', 'Lagoon')}">
<div class="wrap try">
<div class="copy">
<h2>{T('Fokus fühlt sich mit Gesellschaft leichter an.', 'Focus is easier with company.')}</h2>
<p class="lead">{T('Ein Pomodoro-Timer, der dich nicht antreibt, sondern begleitet. Hier kannst du ihn gleich ausprobieren.', 'A Pomodoro timer that doesn’t push you. It keeps you company. Give it a try right here.')}</p>
<ol class="steps">
<li data-step="1"><span class="bead"><b>1</b></span><div><h3>{T('Freund wählen', 'Pick a friend')}</h3><p>{T('Schildkröte, Frosch, Wal und viele mehr. Jeder Freund hat sein eigenes Zuhause.', 'Turtle, frog, whale and many more. Every friend has a home of its own.')}</p></div></li>
<li data-step="2"><span class="bead"><b>2</b></span><div><h3>{T('Perle ziehen, Handy weg', 'Drag the pearl, phone down')}</h3><p>{T('Stell die Zeit mit einer Perle ein. Kurze und lange Pausen kommen von selbst.', 'Set the time by dragging a pearl. Short and long breaks follow on their own.')}</p></div></li>
<li data-step="3"><span class="bead"><b>3</b></span><div><h3>{T('Lagune wachsen sehen', 'Watch your lagoon grow')}</h3><p>{T('Jede Sitzung bringt Perlen für neue Freunde und Deko. Deine Lagune wird mit dir lebendig.', 'Every session earns pearls for new friends and decor. Your lagoon comes alive with you.')}</p></div></li>
</ol>
</div>
<div class="session" data-lang="{lang}" data-min="{T('Min.', 'min')}">
<div class="faces js-only" role="radiogroup" aria-label="{T('Freund wählen', 'Pick a friend')}">{faces}</div>
<div class="dial">
<svg viewBox="0 0 320 320" aria-hidden="true"><circle class="track" cx="160" cy="160" r="140"/><circle class="arc" cx="160" cy="160" r="140" pathLength="120" stroke-dasharray="25 200" transform="rotate(-90 160 160)"/><g class="ticks">{ticks}</g></svg>
{friend('turtle', 'mate', 1)}
<div class="knob js-only" role="slider" tabindex="0" aria-label="{T('Fokuszeit', 'Focus time')}" aria-valuemin="5" aria-valuemax="120" aria-valuenow="25" aria-valuetext="25 {T('Minuten', 'minutes')}"><i class="pearl"></i></div>
</div>
<div class="readout" aria-live="polite"><b class="time">25:00</b><span class="hint">{T('Zieh die Perle und stell deine Zeit ein', 'Drag the pearl to set your time')}</span></div>
<button class="pebble go js-only" type="button">{T('Fokus starten', 'Start focus')}</button>
<script type="application/json" class="words">{json.dumps({
    "start": T('Fokus starten', 'Start focus'), "again": T('Noch eine Runde', 'One more round'), "hint": T('Zieh die Perle und stell deine Zeit ein', 'Drag the pearl to set your time'),
    "lapse": T('Zeitraffer: {n} Minuten in ein paar Sekunden', 'Time-lapse: {n} minutes in a few seconds'), "running": T('Handy weg, wir tauchen', 'Phone down, we’re diving'),
    "done": T('Fokus geschafft', 'Focus complete'), "minutes": T('Minuten', 'minutes'),
    "friends": {f: {"riv": BY_ID[f]["file"], "joined": BY_ID[f][lang]["joined"], "lines": BY_ID[f][lang]["lines"]} for f in pick}}, ensure_ascii=False)}</script>
</div>
</div>
<div class="bed" aria-label="{T('Deine Lagune', 'Your lagoon')}" role="img">
<div class="cliff">{scenery.ledge()}
{decor('seaweed', 7, 83, 10.5, live=True)}{decor('coral', 19.500, 80.500, 10.5, live=True)}{decor('chest', 33, 78, 11.5, live=True)}{decor('sand-castle', 50.500, 79.500, 11.800, live=True)}{decor('starfish', 61, 76, 4.200, 'tilt', live=True)}{decor('fan-coral', 71, 81.500, 10.5, live=True)}{decor('shells', 13, 75.500, 5.400, live=True)}
<div class="on-rock" aria-hidden="true">{decor('tube-sponges', 75.5, 66.4, 7, live=True)}{decor('sea-urchin', 74.5, 41, 4.2, live=True)}{decor('brain-coral', 70.4, 41.2, 6, live=True)}{decor('anchor', 68.5, 21, 9.5, live=True)}{decor('anemone', 19, 45.8, 6, live=True)}{decor('staghorn-coral', 44, 26.8, 7, live=True)}</div>
<div class="cave">{friend('moray', 'peeks', 1)}</div></div>
<div class="school home" data-school="lagoon">{friend('mantaRay', 'swim far-off', 1, '--x:62%;--y:10%;--s:190px', extra=' data-speed="16"')}</div>
</div>
</section>"""


def worlds(lang, T):
    first = "lake"
    chips = "".join(
        f'<button type="button" class="orb" role="tab" id="orb-{p["id"]}" aria-selected="{"true" if p["id"] == first else "false"}" aria-controls="world" data-id="{p["id"]}"'
        f' data-into="{html.escape(p[lang][2])}" data-note="{html.escape(place_note(p, lang))}" data-live=\'{json.dumps([[BY_ID[f]["file"], x, y, s, st] for f, x, y, s, st in p["live"]], separators=(",", ":"))}\''
        f'{" data-plus" if p["minutes"] is None else ""}><span class="orb-pic">{picture("worlds/" + p["id"], alt="", cls="")}</span><span class="orb-name">{p[lang][0]}</span></button>'
        for p in PLACES)
    soon = "".join(f'<span class="orb soon"><span class="orb-pic"></span><span class="orb-name">{n}<small>{T("Bald", "Soon")}</small></span></span>' for n in (T("Mangroven", "Mangroves"), T("Kelpwald", "Kelp Forest")))
    p = PLACE[first]
    live = "".join(friend(f, "who", st, f"--x:{fmt(x)}%;--y:{fmt(y)}%;--s:{fmt(s)}%") for f, x, y, s, st in p["live"])
    return f"""
<section class="zone worlds" id="{T('orte', 'places')}" data-depth="30" data-name="{T('Riffkante', 'Drop-off')}">
<div class="wrap">
<div class="head">
<h2>{T('Entdecke neue Orte, während du dich konzentrierst.', 'Discover new places as you focus.')}</h2>
<p class="lead">{T('Sieben Welten, jede mit eigenem Wasser, Licht und Leben. Deine Fokuszeit bringt dich von einer zur nächsten.', 'Seven worlds, each with its own water, light and life. Your focus time takes you from one to the next.')}</p>
</div>
<div class="globe-row">
<div class="globe" id="world" role="tabpanel" aria-labelledby="orb-{first}">
<div class="globe-in">{picture("worlds/" + first, alt="")}{live}</div>{bubble_shine()}
</div>
<div class="about" aria-live="polite"><h3>{p[lang][0]}</h3><p class="into">{p[lang][2]}</p><p class="unlock"><i class="pearl"></i><span>{place_note(p, lang)}</span></p></div>
</div>
<div class="orbs" role="tablist" aria-label="{T('Orte', 'Places')}">{chips}{soon}</div>
</div>
</section>"""


def ocean(lang, T):
    # where they start, and stay with Reduce Motion: (friend, x, y, x on phones, size, speed)
    stage = [("whale", "58%", "3%", "36%", 400, 22), ("dolphin", "20%", "44%", "2%", 250, 48), ("octopus", "76%", "52%", "60%", 230, 26), ("sunfish", "44%", "58%", "30%", 220, 18), ("clownfish", "8%", "70%", "8%", 130, 38), ("seaOtter", "64%", "40%", "64%", 210, 30)]
    swimmers = "".join(friend(f, "swim" + (" roomy" if i > 3 else ""), 1, f"--x:{x};--mx:{mx};--y:{y};--s:{s}px", extra=f' data-id="{f}" data-speed="{v}"') for i, (f, x, y, mx, s, v) in enumerate(stage))
    groups = ""
    for p in PLACES:
        own = [f for f in FRIENDS if f["home"] == p["id"]]
        faces = "".join(
            f'<button type="button" class="face" data-id="{f["id"]}" aria-pressed="{"true" if f["id"] == "whale" else "false"}" aria-label="{f[lang]["name"]}" title="{f[lang]["name"]}"><img src="{{UP}}assets/art/faces/{f["file"]}.webp" alt="" width="168" height="168" loading="lazy" decoding="async"></button>'
            for f in own)
        groups += f'<div class="home-of"><h3>{p[lang][0]}</h3><div class="faces">{faces}</div></div>'
    w = BY_ID["whale"]
    n = {k: sum(f["kind"] == k for f in FRIENDS) for k in ("pearls", "plus", "support")}
    data = {f["id"]: {"r": f["file"], "n": f[lang]["name"], "p": price_note(f, lang), "l": f[lang]["lines"], **({"d": 1} if f"friends/{f['file']}" in NIGHTS else {})} for f in FRIENDS}
    return f"""
<section class="zone ocean" id="{T('freunde', 'friends')}" data-depth="180" data-name="{T('Offener Ozean', 'Open ocean')}">
<div class="wrap head">
<h2>{T('Sie schwimmen herum, besuchen deine Deko und blinzeln dich an.', 'They swim around, visit your decor and blink at you.')}</h2>
<p class="lead">{T('Tipp einen an. Jeder hat etwas zu sagen.', 'Tap one. They all have something to say.')}</p>
</div>
<div class="school open" data-school="ocean" aria-hidden="true">{swimmers}</div>
<div class="wrap album">
<div class="who-card" aria-live="polite">
{friend('whale', 'big', 1)}
<div class="who-text"><h3>{w[lang]['name']}</h3><p class="line">{w[lang]['lines'][0]}</p><p class="price">{price_note(w, lang)}</p></div>
</div>
<div class="homes">
<p class="count">{T(f'{len(FRIENDS)} Freunde. {n["pearls"]} verdienst du dir mit Perlen, {n["plus"]} kommen mit Lagoon Plus dazu und {n["support"]} ziehen als Dankeschön ein.', f'{len(FRIENDS)} friends. You earn {n["pearls"]} with pearls, {n["plus"]} come with Lagoon Plus and {n["support"]} move in as a thank-you.')}</p>
{groups}
</div>
</div>
<script type="application/json" id="friends-data">{json.dumps(data, ensure_ascii=False, separators=(",", ":"))}</script>
</section>"""


def home(lang, store_button, icons):
    de = lang == "de"
    T = (lambda d, e: d if de else e)
    from features import twilight, deep, floor
    store = store_button(lang)
    return "".join([
        surface(lang, T, store), lagoon(lang, T), worlds(lang, T), ocean(lang, T),
        twilight(lang, T), deep(lang, T, icons), floor(lang, T, store),
    ])
