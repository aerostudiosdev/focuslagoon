"""The lower half of the dive: features to try (twilight), Lagoon Plus and the promise (deep sea), the sea floor."""
import json
import random

import scenery

# The sleeping apps: nobody's real apps, just the kinds that pull you away. Each has a colour, a glyph and where its eyes sit.
APPS = [
    ("chat", "#5aa9e6", '<path d="M10 14.500c0-4 3.200-6.500 7-6.500h14c3.800 0 7 2.500 7 6.500v9c0 4-3.200 6.500-7 6.500h-9l-7.500 7v-7.300c-2.700-.8-4.500-3-4.500-6.200z"/>', (19, 19, 29, 19)),
    ("clips", "#ef7d6c", '<rect x="8" y="11" width="32" height="26" rx="8"/><path fill="#ef7d6c" d="M21.500 27.200v5.600c0 .8.8 1.200 1.400.8l4.300-2.800c.6-.4.6-1.200 0-1.600l-4.300-2.800c-.6-.4-1.400 0-1.400.8z"/>', (18, 20, 30, 20)),
    ("photos", "#f3b34c", '<path d="M24 7a8 8 0 0 1 7.500 5.200A8 8 0 0 1 38.700 24a8 8 0 0 1-7.200 11.800A8 8 0 0 1 24 41a8 8 0 0 1-7.500-5.200A8 8 0 0 1 9.300 24a8 8 0 0 1 7.200-11.800A8 8 0 0 1 24 7z"/>', (19, 22, 29, 22)),
    ("news", "#8a93a6", '<path d="M10 11h22v22.500a3.500 3.500 0 0 0 7 0V19h-5v-8H10v22a5 5 0 0 0 5 5h20.500"/><rect x="10" y="10" width="23" height="28" rx="4"/><path stroke="#8a93a6" stroke-width="2.400" stroke-linecap="round" d="M15.500 29h12M15.500 33h8"/>', (17, 19, 26, 19)),
    ("shop", "#b58ad6", '<path d="M12 16h24l2.400 19.500a4 4 0 0 1-4 4.500H13.600a4 4 0 0 1-4-4.500z"/><path fill="none" stroke="#fff" stroke-width="3.200" stroke-linecap="round" d="M17.500 17v-2.500a6.500 6.500 0 0 1 13 0V17"/>', (19, 25, 29, 25)),
    ("game", "#58b98a", '<path d="M15 13h18c5 0 7.500 3.500 8.500 9l1.300 8c.8 5.200-4.600 7.600-7.800 3.700L31 29H17l-4 4.700C9.800 37.600 4.400 35.200 5.200 30l1.300-8c1-5.500 3.500-9 8.500-9z"/>', (17, 20, 31, 20)),
    ("music", "#e889ab", '<path d="M18 11.500 37 8v21.500a5.500 5.500 0 1 1-4-5.300V16l-11 2v15.500a5.500 5.500 0 1 1-4-5.300z"/><ellipse cx="15" cy="33.500" rx="7.500" ry="6.500"/><ellipse cx="32.500" cy="30" rx="7.500" ry="6.500"/>', (12.5, 32.5, 32.5, 29)),
    ("heart", "#6d8fe0", '<path d="M24 39.500C10.500 31 7 24.500 7 18.800 7 13.500 11 10 15.600 10c3.500 0 6.700 2 8.400 5.200C25.700 12 28.900 10 32.400 10 37 10 41 13.500 41 18.800c0 5.700-3.500 12.200-17 20.700z"/>', (17.5, 21, 30.5, 21)),
]


def app_icon(name, color, glyph, eyes):
    x1, y1, x2, y2 = eyes
    awake = "".join(f'<circle cx="{x}" cy="{y}" r="2.500"/>' for x, y in ((x1, y1), (x2, y2)))
    asleep = "".join(f'<path d="M{x - 3} {y}q3 3.200 6 0"/>' for x, y in ((x1, y1), (x2, y2)))
    return (f'<svg viewBox="0 0 48 48" aria-hidden="true"><g fill="#fff">{glyph}</g><g class="eyes" fill="{color}">{awake}</g>'
            f'<g class="shut" fill="none" stroke="{color}" stroke-width="2.200" stroke-linecap="round">{asleep}</g></svg>')


def torn(seed, w=300, h=200, step=11, fray=2.2):
    """The outline of a letter's paper: straight edges, slightly torn, corners worn (like the app's PaperNote)."""
    r = random.Random(seed)
    pts = []
    n, m = round(w / step), round(h / step)
    f = lambda: r.random() * fray
    c = lambda: 2 + r.random() * 3
    pts += [(max(c(), i * step), f()) for i in range(n)]
    pts += [(w - f(), max(c(), i * step)) for i in range(m)]
    pts += [(min(w - c(), w - i * step), h - f()) for i in range(n)]
    pts += [(f(), min(h - c(), h - i * step)) for i in range(m)]
    return "polygon(" + ",".join(f"{100 * x / w:.1f}% {100 * y / h:.1f}%" for x, y in pts) + ")"


def snaps(lang, T):
    """Five pictures from the app itself: what the page tells about but can't be tried here."""
    shots = [
        ("map", T('Deine Seekarte', 'Your sea chart'),
         T('Jede Fokussitzung bringt dich ein Stück weiter, bis hinunter in die Tiefsee.', 'Every focus session takes you a little further, all the way down to the deep sea.'),
         T('Die Seekarte in der App: der Weg von der Lagune über See, Fluss und Ozean bis ins Eismeer', 'The sea chart in the app: the way from the lagoon past the lake, the river and the ocean to the Polar Sea')),
        ("friends", T('Ein Blick ins Eismeer', 'A look at the Polar Sea'),
         T('Robben auf dem Eis, ein Papageitaucher darüber, Narwal und Pinguin darunter. Hier ist immer etwas los.', 'Seals on the ice, a puffin above it, a narwhal and a penguin below. There’s always something going on.'),
         T('Das Eismeer in der App, über und unter dem Eis', 'The Polar Sea in the app, above and below the ice')),
        ("guest", T('Seltene Gäste', 'Rare guests'),
         T('Ab und zu kommt jemand für ein paar Tage vorbei. Tauchst du in der Zeit ab, bleibt eine Postkarte im Gästebuch.', 'Now and then someone stops by for a few days. Dive in while they’re here, and a postcard stays in your guest book.'),
         T('Die Postkarte des Graureihers: Grüße vom Fluss', 'The gray heron’s postcard: Greetings from the river')),
        ("color", T('Tricks und Farben', 'Tricks and colors'),
         T('Wer oft mit dir taucht, sammelt Sterne. Der vierte bringt einen Trick, der fünfte eine zweite Farbe.', 'Friends that dive with you often collect stars. The fourth brings a trick, the fifth a second color.'),
         T('Die Karte des Oktopus mit fünf Sternen, dem Trick Jonglieren und der Farbe Bernstein', 'The octopus’s card with five stars, the trick Juggling and the color Amber')),
        ("share", T('Dein Tauchgang zum Teilen', 'Your dive, ready to share'),
         T('Als kurzer Clip oder als Bild. Woran du gearbeitet hast, bleibt privat.', 'As a short clip or an image. What you worked on stays private.'),
         T('Eine fertige Sitzung zum Teilen: 25 Minuten Fokus mit dem Pinguin', 'A finished session to share: 25 minutes of focus with the penguin')),
    ]
    items = "".join(
        f'<li><div class="phone"><span class="pane"><img src="{{UP}}assets/art/shots/{lang}/{s}.webp" alt="{alt}" width="480" height="1043" loading="lazy" decoding="async"></span></div><h4>{name}</h4><p>{text}</p></li>'
        for s, name, text, alt in shots)
    return f"""<div class="snaps">
<h3>{T('Was unterwegs auf dich wartet', 'What’s waiting along the way')}</h3>
<div class="reel" role="region" tabindex="0" aria-label="{T('Bilder aus der App', 'Pictures from the app')}"><ul>{items}</ul></div>
</div>"""


def twilight(lang, T):
    from home import LETTERS, decor, friend, moonlit, pal, bubble_shine, picture, BY_ID, ICON_MOON
    icons = "".join(
        f'<button type="button" class="app" style="--app:{c}" data-app="{n}" aria-label="{T("Eine App", "An app")}">{app_icon(n, c, g, e)}<i class="z" aria-hidden="true">z</i></button>'
        for n, c, g, e in APPS)
    letter, sign = LETTERS[lang][1]
    days = T("MDMDFSS", "MTWTFSS")
    week = [62, 38, 84, 0, 55, 70, 50]
    bars = "".join(f'<span style="--v:{v}"{" class=today" if i == 6 else ""}><i></i><small>{days[i]}</small></span>' for i, v in enumerate(week))
    words = {
        "letters": LETTERS[lang], "torn": [torn(s) for s in range(4)], "next": T("Noch eine öffnen", "Open another one"),
        "of": T("von {n} Min.", "of {n} min"), "left": T("Noch {n} Min.", "{n} min to go"), "goal": T("Tagesziel erreicht", "Daily goal reached"),
        "add": T("+25 Min. Fokus", "+25 min of focus"), "new": T("Neuer Tag", "New day"),
        "sleep": T("Fokus starten", "Start focus"), "wake": T("Pause machen", "Take a break"),
        "tap": T("Und jetzt tipp eine App an.", "Now tap one of the apps."), "free": T("In der Pause sind alle wieder wach.", "In the break they’re all awake again."),
    }
    pieces = [("treasure", "chest", 17, 26, 132), ("arch", "coral-arch", 33, 40, 168), ("anem", "anemone", 51.5, 21, 120), ("teapot", "teapot", 64.5, 32, 96), ("dome", "diving-helmet", 77, 18, 122), ("star", "starfish", 43, 7, 58)]
    names = {"treasure": T("Schatztruhe", "Treasure chest"), "arch": T("Korallenbogen", "Coral arch"), "anem": T("Anemone", "Anemone"), "teapot": T("Teekanne", "Teapot"), "dome": T("Taucherhelm", "Diving helmet"), "star": T("Seestern", "Starfish")}
    more = {"anem": " roomy", "teapot": " roomy"}  # only where there is room
    PIECE = '<img src="{{UP}}assets/art/decor/{}.webp" alt="" width="360" height="360" loading="lazy" decoding="async" draggable="false">'
    movable = "".join(
        f'<button type="button" class="piece{more.get(k, str())}" style="--x:{x}%;--b:{b}%;--s:{s}px" aria-label="{names[k]}">{moonlit(f"decor/{f}", PIECE.format(f))}</button>'
        for k, f, x, b, s in pieces)
    return f"""
<section class="zone twilight" id="{T('extras', 'extras')}" data-depth="420" data-name="{T('Dämmerzone', 'Twilight zone')}">
{scenery.rocks_side('left', 5)}{scenery.rocks_side('right', 11)}
<div class="wrap">
<h2 class="mid">{T('Kleine Dinge, die dich dranbleiben lassen.', 'Little things that keep you going.')}</h2>

<div class="feature sleepers">
<div class="copy">
<h3>{T('Apps schlafen, bis du wieder auftauchst', 'Apps sleep until you surface again')}</h3>
<p>{T('Während du dich fokussierst, legt sich die Lagune über die Apps, die dich rausziehen. In jeder Pause sind sie wieder da. Das läuft freiwillig über Apples Bildschirmzeit, und welche Apps du wählst, sieht nicht einmal FocusLagoon.', 'While you focus, the lagoon settles over the apps that pull you away. Every break, they’re back. It’s optional and runs on Apple’s Screen Time, and not even FocusLagoon sees which apps you pick.')}</p>
<p class="js-only tryit"><button type="button" class="pebble small lull" aria-pressed="true">{T('Pause machen', 'Take a break')}</button><span class="hint" aria-live="polite">{T('Tipp eine App an.', 'Tap one of the apps.')}</span></p>
</div>
<div class="phone short">
<div class="screen homescreen asleep">
<div class="status"><b>9:41</b><i class="hole"></i><span class="signal"></span></div>
<div class="apps">{icons}</div>
<div class="shield" aria-live="polite">
<img src="{{UP}}assets/art/faces/turtle.webp" alt="" width="168" height="168" loading="lazy" decoding="async">
<span class="t">{T('Deine Schildkröte taucht noch mit dir', 'Your turtle is still diving with you')}</span>
<span class="s">{T('Diese App wartet am Ufer, bis ihr um 09:58 auftaucht.', 'This app waits on the shore until you surface at 9:58 AM.')}</span>
<button type="button" class="btn" tabindex="-1">{T('Zurück zur Lagune', 'Back to the lagoon')}</button>
<span class="need">{T('Ich brauche sie', 'I need it')}</span>
</div>
</div>
</div>
</div>

<div class="feature glance">
<div class="phone short">
<div class="screen widgets">
<div class="status"><b>9:41</b><span class="signal"></span></div>
<button type="button" class="island" aria-expanded="false" aria-label="Dynamic Island">
<span class="mini"><svg viewBox="0 0 60 60" aria-hidden="true"><circle cx="30" cy="30" r="27"/><circle class="run" cx="30" cy="30" r="27" pathLength="100" stroke-dasharray="26 100" transform="rotate(-90 30 30)"/></svg><img src="{{UP}}assets/art/faces/turtle.webp" alt="" width="168" height="168" loading="lazy" decoding="async"></span>
<span class="what"><b>{T('Fokuszeit', 'Focus session')}</b><small>{T('Ihr seid mittendrin', 'Right in the middle')}</small></span>
<span class="time" data-left="1122">18:42</span>
</button>
<div class="widget today-w"><img src="{{UP}}assets/art/faces/octopus.webp" alt="" width="168" height="168" loading="lazy" decoding="async"><b>75 <small>{T('von 100 Min.', 'of 100 min')}</small></b><span class="bar"><i style="width:75%"></i></span><small class="streak">{T('13 Tage in Folge', '13 day streak')}</small></div>
<div class="widget now-w"><span class="mini"><svg viewBox="0 0 60 60" aria-hidden="true"><circle cx="30" cy="30" r="27"/><circle class="run" cx="30" cy="30" r="27" pathLength="100" stroke-dasharray="26 100" transform="rotate(-90 30 30)"/></svg><img src="{{UP}}assets/art/faces/turtle.webp" alt="" width="168" height="168" loading="lazy" decoding="async"></span><b class="time" data-left="1122">18:42</b><small>{T('Fokuszeit', 'Focus session')}</small></div>
</div>
</div>
<div class="copy">
<h3>{T('Auf dem Sperrbildschirm und in der Dynamic Island', 'On the Lock Screen and in the Dynamic Island')}</h3>
<p>{T('Dein Begleiter bleibt bei dir, auch wenn das Handy liegt. Dazu Widgets für Home- und Sperrbildschirm.', 'Your companion stays with you even while your phone rests. Plus widgets for the Home and Lock Screen.')}</p>
</div>
</div>

<div class="pair">
<div class="feature post">
<div class="sea-post">
<button type="button" class="bottle" aria-label="{T('Flaschenpost öffnen', 'Open the message in a bottle')}">{pal('bottle', '', 0, 360, 360, 'decor')}</button>
<blockquote class="letter" style="clip-path:{torn(1)}" aria-live="polite"><p>{letter}</p><footer>{('– ' if lang == 'de' else '— ') + sign}</footer></blockquote>
</div>
<div class="copy">
<h3>{T('Flaschenpost', 'Messages in a bottle')}</h3>
<p>{T('Manchmal bringt dein Begleiter eine Nachricht mit. Manche schreibt jeder Freund selbst.', 'Sometimes your companion brings back a note. Some are written by each friend itself.')}</p>
<p class="js-only tryit"><button type="button" class="pebble small ghost more">{T('Noch eine öffnen', 'Open another one')}</button></p>
</div>
</div>

<div class="feature stats">
<div class="tank-card" data-goal="100" data-min="50">
<div class="tank"><i class="fill"></i>{friend('axolotl', 'swims', 1)}
<div class="amount"><b class="n">50</b> <span class="of">{T('von 100 Min.', 'of 100 min')}</span><small class="left">{T('Noch 50 Min.', '50 min to go')}</small></div>
<span class="streak"><b>13</b> {T('Tage in Folge', 'day streak')}</span></div>
<div class="bars" aria-hidden="true">{bars}</div>
</div>
<div class="copy">
<h3>{T('Statistik, die sich füllt', 'Stats that fill up')}</h3>
<p>{T('Ein Tagesziel wie ein kleines Becken, Serien und eine Wochenkarte zum Teilen.', 'A daily goal that fills like a little tank, streaks and a week card to share.')}</p>
<p class="js-only tryit"><button type="button" class="pebble small ghost pour">{T('+25 Min. Fokus', '+25 min of focus')}</button></p>
</div>
</div>
</div>
</div>

<div class="feature arrange">
<div class="wrap copy">
<h3>{T('Richte deine Lagune ein', 'Make it yours')}</h3>
<p>{T('Zieh Deko über den Sand, dreh sie um oder verstau sie. Deine Freunde kommen vorbei und schauen sie sich an.', 'Drag decor across the sand, turn it around or put it away. Your friends drop by to take a look.')}</p>
</div>
<div class="sandbox">{scenery.sandbar('', 4)}<div class="pieces">{movable}{friend('hermitCrab', 'visitor walks', 5, '--s:104px')}</div></div>
</div>

<div class="wrap">
{snaps(lang, T)}
<div class="feature pad">
<div class="tablet"><img src="{{UP}}assets/art/shots/{lang}/ipad.webp" alt="{T('FocusLagoon auf dem iPad: eine laufende Fokussitzung im Querformat', 'FocusLagoon on iPad: a running focus session in landscape')}" width="1400" height="1050" loading="lazy" decoding="async"></div>
<div class="copy">
<h3>{T('Auch auf dem iPad', 'On iPad, too')}</h3>
<p>{T('Mit eigenem Layout für den großen Bildschirm, im Hoch- und im Querformat. Dein Fortschritt kommt über iCloud mit.', 'With a layout of its own for the big screen, in portrait and landscape. Your progress comes along through iCloud.')}</p>
</div>
</div>

<div class="feature nightly">
<div class="copy">
<h3>{T('Nachtmodus', 'Night mode')}</h3>
<p>{T('Die ganze App dunkel, jeder Ort bei Nacht. Oder automatisch, so wie dein Gerät eingestellt ist. Kommt mit Lagoon Plus.', 'The whole app in the dark, every place at night. Or automatically, following your device. Comes with Lagoon Plus.')}</p>
<p class="js-only tryit"><button type="button" class="switch" role="switch" aria-checked="false"><i class="thumb">{ICON_MOON}</i><span class="sr">{T('Diese Seite bei Nacht zeigen', 'Show this page at night')}</span></button><span class="hint">{T('Gilt auch für diese Seite.', 'Works on this page, too.')}</span></p>
</div>
<div class="globe small"><div class="globe-in">{picture('worlds/river', alt=T('Der Fluss, bei Tag und bei Nacht', 'The river, by day and by night'))}{friend('platypus', 'who', 1, '--x:26%;--y:40%;--s:34%')}{friend('catfish', 'who roomy', 1, '--x:52%;--y:62%;--s:30%')}</div>{bubble_shine()}</div>
</div>
</div>
<script type="application/json" class="words">{json.dumps(words, ensure_ascii=False)}</script>
</section>"""


def deep(lang, T, icons):
    from home import friend, picture, NIGHTS
    rivets = "".join(f'<i style="--a:{a}deg"></i>' for a in range(0, 360, 30))
    reef = [("blueTang", 24, 34, 28, 1), ("clownfish", 56, 58, 22, 1), ("reefShark", 46, 16, 34, 1), ("lionfish", 24, 62, 24, 1)]
    fish = "".join(friend(f, "who", st, f"--x:{x}%;--y:{y}%;--s:{s}%") for f, x, y, s, st in reef)
    hidden = [("giant-isopod", 8, 78, 130), ("lanternfish", 34, 12, 120), ("jellyfish", 80, 22, 150), ("nautilus", 60, 84, 120), ("dumbo-octopus", 90, 66, 140), ("moray", 22, 48, 170)]
    shy = "".join(f'<img src="{{UP}}assets/art/friends/{f}{"-night" if f"friends/{f}" in NIGHTS else ""}.webp" alt="" width="520" height="520" loading="lazy" decoding="async" style="--x:{x}%;--y:{y}%;--s:{s}px">' for f, x, y, s in hidden)
    privacy = "datenschutz.html" if lang == "de" else "en/privacy.html"
    return f"""
<section class="zone deep" id="plus" data-depth="1600" data-name="{T('Tiefsee', 'Deep sea')}">
<div class="wrap plus">
<div class="porthole"><div class="glass">{picture('worlds/coralReef', alt=T('Das Korallenriff mit seinen Bewohnern', 'The coral reef with its residents'))}{fish}</div><div class="frame" aria-hidden="true">{rivets}</div></div>
<div class="copy">
<p class="kicker"><i class="pearl"></i>Lagoon Plus</p>
<h2>{T('Tauch tiefer ein.', 'Dive deeper.')}</h2>
<p class="lead">{T('Optional, für alle, die mehr wollen und FocusLagoon unterstützen möchten.', 'Optional, for everyone who wants more and would like to support FocusLagoon.')}</p>
<ul class="perks">
<li><i class="pearl"></i>{T('Das Korallenriff: eine eigene Welt mit sechs Freunden', 'The coral reef: a world of its own with six friends')}</li>
<li><i class="pearl"></i>{T('Doppelte Perlen und jeden Monat ein Perlengeschenk', 'Double pearls and a pearl gift every month')}</li>
<li><i class="pearl"></i>{T('Tiefe Einblicke: wann, mit wem und woran du am besten fokussierst', 'Deep insights: when, with whom and on what you focus best')}</li>
<li><i class="pearl"></i>{T('Mehr Klänge, Nachtmodus, das Perlmutt-Icon und die Sandbank-Leiste fürs iPhone', 'More sounds, night mode, the mother-of-pearl icon and the Sandbank tab bar on iPhone')}</li>
</ul>
<ul class="plans"><li>{T('Monatlich', 'Monthly')}</li><li>{T('Jährlich · 1 Woche gratis', 'Yearly · 1 week free')}</li><li>{T('Schüler & Studenten', 'Pupils & students')}</li><li>{T('Einmal für immer', 'Once for life')}</li></ul>
</div>
</div>
<div class="dark" id="{T('versprochen', 'promise')}" data-depth="2900">
<div class="hidden-life" aria-hidden="true">{shy}</div><i class="lamp" aria-hidden="true"></i>
{friend('anglerfish', 'angler', 1, dark=True)}
<div class="wrap">
<h2>{T('Deine Daten bleiben bei dir.', 'Your data stays with you.')}</h2>
<div class="promise">
<div>{icons[0]}<h3>{T('Kein Konto', 'No account')}</h3><p>{T('Einfach öffnen und loslegen. Keine Anmeldung, keine E-Mail.', 'Just open it and start. No sign-up, no email.')}</p></div>
<div>{icons[1]}<h3>{T('Keine Werbung', 'No ads')}</h3><p>{T('Nichts, was dich ablenkt. Kein Tracking über andere Apps.', 'Nothing to distract you. No tracking across other apps.')}</p></div>
<div>{icons[2]}<h3>{T('Auf deinem Gerät', 'On your device')}</h3><p>{T('Fortschritt und Aufgaben bleiben auf deinem iPhone oder iPad und in deiner eigenen iCloud.', 'Progress and tasks stay on your iPhone or iPad and in your own iCloud.')}</p></div>
</div>
<p class="policy"><a href="{{UP}}{privacy}">{T('Zur Datenschutzerklärung', 'Read the privacy policy')}</a></p>
</div>
</div>
</section>"""


def floor(lang, T, store):
    from home import decor, friend, ICON_UP
    return f"""
<section class="zone ground" id="{T('grund', 'sea-floor')}" data-depth="3800" data-name="{T('Meeresgrund', 'Sea floor')}">
<div class="wrap final">
<img class="icon" src="{{UP}}assets/art/icon.webp" alt="" width="232" height="232" loading="lazy" decoding="async">
<h2>{T('Bereit für deine erste Sitzung?', 'Ready for your first session?')}</h2>
<p class="lead">{T('Dein erster Freund wartet schon in der Lagune.', 'Your first friend is already waiting in the lagoon.')}</p>
<div class="actions">{store}<a class="pebble ghost surface-again" href="#top">{ICON_UP}{T('Wieder auftauchen', 'Back to the surface')}</a></div>
<p class="note">{T('Für iPhone und iPad · In 7 Sprachen: Deutsch, Englisch, Spanisch, Französisch, Italienisch, Portugiesisch und Japanisch', 'For iPhone and iPad · In 7 languages: English, German, Spanish, French, Italian, Portuguese and Japanese')}</p>
</div>
<div class="grave" aria-hidden="true">{scenery.seabed()}
{decor('shipwreck', 15, 34, 300, live=True, dark=True, style='--mx:20%')}{decor('glow-coral', 33, 26, 130, live=True, dark=True, style='--mx:52%')}{decor('lantern', 63, 24, 150, live=True, dark=True, style='--mx:82%')}{decor('chest', 72, 14, 130, flip=True, live=True, dark=True, style='--mx:70%')}{decor('tube-worms', 84, 30, 140, 'roomy', live=True, dark=True)}{decor('glow-mushrooms', 48, 12, 90, live=True, dark=True, style='--mx:36%')}
{friend('giantIsopod', 'strolls', 5, '--s:120px;--b:9%', dark=True)}
</div>
</section>"""
