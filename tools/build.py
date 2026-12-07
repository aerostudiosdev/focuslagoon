#!/usr/bin/env python3
"""Builds the static FocusLagoon website (German + English).

Edit the values in OWNER and the texts below, then run:  python3 tools/build.py
The HTML files in the repository root and in en/ are generated; don't edit them by hand.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Real data. Anything still None is shown as a highlighted placeholder.
# ---------------------------------------------------------------------------
OWNER = {
    "name": None,        # e.g. "Enzo Mustermann" (natural person) or company name + legal form
    "street": None,      # e.g. "Musterstraße 1"
    "city": None,        # e.g. "12345 Musterstadt"
    "country_de": None,  # e.g. "Deutschland"
    "country_en": None,  # e.g. "Germany"
    "email": None,       # contact / support address
}
UPDATED = {"de": "7. Dezember 2026", "en": "7 December 2026"}
APP_STORE_URL = None  # e.g. "https://apps.apple.com/app/id1234567890"


def v(key, label):
    val = OWNER.get(key)
    return val if val else f'<mark class="todo">[{label}]</mark>'


def email_link():
    e = OWNER.get("email")
    return f'<a href="mailto:{e}">{e}</a>' if e else '<mark class="todo">[E-MAIL]</mark>'


def address(lang):
    country = v("country_de", "LAND") if lang == "de" else v("country_en", "COUNTRY")
    if lang == "de":
        return f'{v("name", "VOR- UND NACHNAME")}<br>{v("street", "STRASSE UND HAUSNUMMER")}<br>{v("city", "PLZ ORT")}<br>{country}'
    return f'{v("name", "FULL NAME")}<br>{v("street", "STREET AND NUMBER")}<br>{v("city", "POSTCODE CITY")}<br>{country}'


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


def page(key, lang, title, description, body):
    path = PAGES[key][0 if lang == "de" else 1]
    up = "../" * path.count("/")
    other_lang = "en" if lang == "de" else "de"
    other = href(path, key, other_lang)
    nav = "\n".join(
        f'<a href="{href(path, k, lang)}"{" aria-current=page" if k == key else ""}>{label}</a>' for k, label in NAV[lang]
    )
    footer_links = " ".join(f'<a href="{href(path, k, lang)}">{label}</a>' for k, label in NAV[lang])
    full_title = "FocusLagoon" if key == "home" else f"{title} – FocusLagoon"
    alt_de = "https://aerostudiosdev.github.io/focuslagoon/" + PAGES[key][0]
    alt_en = "https://aerostudiosdev.github.io/focuslagoon/" + PAGES[key][1]
    html = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{description}">
<meta name="color-scheme" content="light dark">
<link rel="alternate" hreflang="de" href="{alt_de}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="icon" type="image/png" href="{up}assets/favicon.png">
<link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
<link rel="stylesheet" href="{up}assets/style.css">
</head>
<body>
<header class="site"><div class="wrap">
<a class="brand" href="{href(path, 'home', lang)}"><img src="{up}assets/icon-256.png" alt="">FocusLagoon</a>
<nav>
{nav}
</nav>
</div></header>
<main><div class="wrap">
{body.strip()}
</div></main>
<footer class="site"><div class="wrap">
<span>© 2026 FocusLagoon</span> {footer_links}
<a class="lang" href="{other}" hreflang="{other_lang}" lang="{other_lang}">{"English" if lang == "de" else "Deutsch"}</a>
</div></footer>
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
        return f'<a class="badge" href="{APP_STORE_URL}">{label}</a>'
    return f'<span class="badge soon">{"Bald im App Store" if lang == "de" else "Coming soon to the App Store"}</span>'


HOME = {
    "de": f"""
<section class="hero">
<img class="icon" src="assets/icon-256.png" alt="App-Icon von FocusLagoon: eine Schildkröte">
<h1>FocusLagoon</h1>
<p class="lead">Pomodoro mit Meeresfreunden. Such dir einen Wasserfreund aus, stell den Timer und leg das Handy weg. Er schwimmt mit dir, bis die Zeit um ist.</p>
{store_button("de")}
</section>
<ul class="features">
<li><strong>Fokus mit Gesellschaft</strong><span>Ein Pomodoro-Timer mit kurzen und langen Pausen, den du mit einer Perle einstellst.</span></li>
<li><strong>Deine eigene Lagune</strong><span>Jede Sitzung bringt Perlen für neue Freunde und Deko. Lagune, See, Fluss und Ozean.</span></li>
<li><strong>Sperrbildschirm und Dynamic Island</strong><span>Dein Begleiter ist auch dort, während du dich konzentrierst. Dazu Widgets.</span></li>
<li><strong>Kein Konto, keine Werbung</strong><span>Deine Daten bleiben auf deinem iPhone. Kein Tracking.</span></li>
</ul>
<div class="card sand">
<h3>Lagoon Plus (optional)</h3>
<p>Das Korallenriff mit sechs eigenen Freunden, doppelte Perlen, monatliches Perlengeschenk, tiefe Einblicke, mehr Klänge, Nachtmodus und das Perlmutt-Icon. Monatlich, jährlich (eine Woche kostenlos testen, Schüler und Studenten zahlen im ersten Jahr weniger) oder einmalig für immer.</p>
</div>
<p>Fragen oder Probleme? Schau auf der <a href="support.html">Support-Seite</a> vorbei.</p>
""",
    "en": f"""
<section class="hero">
<img class="icon" src="../assets/icon-256.png" alt="FocusLagoon app icon: a turtle">
<h1>FocusLagoon</h1>
<p class="lead">Pomodoro with sea friends. Pick a water friend, set the timer and put your phone down. It swims with you until the time is up.</p>
{store_button("en")}
</section>
<ul class="features">
<li><strong>Focus with company</strong><span>A Pomodoro timer with short and long breaks that you set by dragging a pearl.</span></li>
<li><strong>Your own lagoon</strong><span>Every session earns pearls for new friends and decor. Lagoon, lake, river and ocean.</span></li>
<li><strong>Lock Screen and Dynamic Island</strong><span>Your companion stays with you there while you focus. Widgets included.</span></li>
<li><strong>No account, no ads</strong><span>Your data stays on your iPhone. No tracking.</span></li>
</ul>
<div class="card sand">
<h3>Lagoon Plus (optional)</h3>
<p>The coral reef with six friends of its own, double pearls, a monthly pearl gift, deep insights, more sounds, night mode and the mother-of-pearl icon. Monthly, yearly (try it free for a week; pupils and students pay less in the first year) or once for life.</p>
</div>
<p>Questions or problems? Visit the <a href="support.html">support page</a>.</p>
""",
}

# ---------------------------------------------------------------------------
# Privacy
# ---------------------------------------------------------------------------
PRIVACY = {
    "de": f"""
<h1>Datenschutzerklärung</h1>
<p class="stand">Stand: {UPDATED["de"]}</p>
<p class="lead">FocusLagoon ist ein Fokus-Timer. Er ist so gebaut, dass deine Daten bei dir bleiben: kein Konto, keine Werbung, kein Tracking.</p>

<h2>Verantwortlicher</h2>
<p>{address("de")}<br>E-Mail: {email_link()}</p>

<h2>Was auf deinem Gerät bleibt</h2>
<p>Deine Fokussitzungen, eingegebenen Aufgaben, deine Lagune, Perlen, Deko, Flaschenpost und Einstellungen werden auf deinem iPhone gespeichert. Es gibt kein Konto und keinen eigenen Server. Wir können diese Daten nicht sehen.</p>

<h2>Dein Vorname (freiwillig)</h2>
<p>Wenn du der App deinen Vornamen gibst, nutzt sie ihn nur, um dich in der App und in Mitteilungen auf deinem Gerät anzusprechen. Er wird mit deinen anderen Daten auf dem Gerät gespeichert (und in deiner iCloud-Kopie, wenn die iCloud-Sicherung an ist) und nie an uns, an die Nutzungsstatistik, an Absturzberichte oder einen anderen Dienst gesendet. Du kannst ihn jederzeit in den Einstellungen ändern oder löschen.</p>

<h2>iCloud-Sicherung</h2>
<p>Ist die iCloud-Sicherung an (Einstellungen → iCloud), legt die App eine Kopie deines Fortschritts, samt Sitzungsverlauf und Aufgabennamen, in deiner eigenen iCloud ab (Apples iCloud-Schlüssel-Wert-Speicher). So kommt er auf einem neuen Gerät oder nach einer Neuinstallation zurück, und deine Geräte mit demselben Apple Account können denselben Stand nutzen. Apple speichert diese Kopie unter deinem Apple Account; wir haben keinen Zugriff darauf. Du kannst die Sicherung jederzeit ausschalten, und „Alle Daten zurücksetzen“ löscht auch die Kopie. <a href="https://www.apple.com/de/legal/privacy/">Datenschutzerklärung von Apple</a>.</p>

<h2>Käufe (Lagoon Plus und Unterstützung)</h2>
<p>Zahlungen wickelt ausschließlich Apple über den App Store ab. Um zu prüfen, welche Käufe du hast, fragt die App den App Store auf deinem Gerät. Das bleibt zwischen deinem Gerät und Apple; wir erhalten keine Zahlungsdaten und weder deinen Namen noch deine E-Mail-Adresse. Von Apple bekommen wir nur zusammengefasste Verkaufsberichte, aus denen wir dich nicht erkennen können.</p>

<h2>Mitteilungen, Widgets und Live-Aktivitäten</h2>
<p>Erinnerungen und Hinweise zum Sitzungsende werden lokal auf deinem Gerät geplant; es ist kein Push-Server beteiligt. Widget und Live-Aktivität zeigen Daten aus der App an, die nur zwischen der App und ihrem Widget auf deinem Gerät geteilt werden.</p>

<h2>Anonyme Nutzungsstatistik (TelemetryDeck)</h2>
<p>Damit wir sehen, welche Funktionen helfen und ob Menschen wiederkommen, sendet die App anonyme Nutzungsereignisse an TelemetryDeck (TelemetryDeck GmbH, Deutschland), zum Beispiel „eine 25-minütige Fokussitzung wurde beendet“ oder „eine Deko wurde gekauft“. Jedes Ereignis enthält App-Version, iOS-Version, Gerätemodell, Sprache, Region und Zeitzone sowie eine zufällige Kennung, die die App nur dafür erzeugt. Diese Kennung ist weder mit deinem Apple Account noch mit einer Kennung deines Geräts verbunden, und TelemetryDeck hasht sie vor dem Speichern noch einmal. Aufgabennamen oder andere Eingaben sind nie enthalten.</p>
<p>Du kannst das jederzeit unter Einstellungen → Datenschutz → Anonyme Statistik ausschalten; dann werden die zufällige Kennung und noch nicht gesendete Ereignisse von deinem Gerät gelöscht. Rechtsgrundlage ist unser berechtigtes Interesse an der Verbesserung der App (Art. 6 Abs. 1 lit. f DSGVO). <a href="https://telemetrydeck.com/privacy/">Datenschutzerklärung von TelemetryDeck</a>.</p>

<h2>Absturzberichte (Sentry)</h2>
<p>Stürzt die App ab, sendet sie einen Absturzbericht an Sentry (Functional Software, Inc., USA), damit wir den Fehler finden und beheben können. Der Bericht enthält, was abgestürzt ist und an welcher Stelle im Programmcode, dazu App-Version, iOS-Version und Gerätemodell. Er enthält keine Nutzerkennung, keine Bildschirmfotos, keine Aufgabentexte und keinen Namen. Deine IP-Adresse wird beim Senden technisch übermittelt, aber nicht gespeichert.</p>
<p>Absturzberichte hängen am selben Schalter wie die anonyme Statistik: Schaltest du sie aus, werden auch keine Absturzberichte gesendet. Rechtsgrundlage ist unser berechtigtes Interesse an einer fehlerfreien App (Art. 6 Abs. 1 lit. f DSGVO). Die Übermittlung in die USA stützt sich auf das EU-US Data Privacy Framework beziehungsweise die EU-Standardvertragsklauseln. <a href="https://sentry.io/privacy/">Datenschutzerklärung von Sentry</a>.</p>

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
<p class="stand">Last updated: {UPDATED["en"]}</p>
<p class="lead">FocusLagoon is a focus timer. It is built so that your data stays with you: no account, no ads, no tracking.</p>

<h2>Who is responsible</h2>
<p>{address("en")}<br>Email: {email_link()}</p>

<h2>What stays on your device</h2>
<p>Your focus sessions, the tasks you type, your lagoon, pearls, decor, messages in a bottle and your settings are stored on your iPhone. There is no account and no server of ours. We cannot see this data.</p>

<h2>Your first name (optional)</h2>
<p>If you give the app your first name, it only uses it to address you in the app and in notifications on your device. It is stored with your other data on your device (and in your iCloud copy, if iCloud Backup is on) and is never sent to us, to usage statistics, to crash reports or to any other service. You can change or delete it at any time in Settings.</p>

<h2>iCloud Backup</h2>
<p>If iCloud Backup is on (Settings → iCloud), the app keeps a copy of your progress, including your session history and task names, in your own iCloud (Apple's iCloud key-value storage). That way it comes back on a new device or after reinstalling, and your devices signed in to the same Apple Account can share it. Apple stores this copy under your Apple Account; we have no access to it. You can turn it off at any time, and Reset All Data deletes the copy too. <a href="https://www.apple.com/legal/privacy/">Apple's privacy policy</a>.</p>

<h2>Purchases (Lagoon Plus and support)</h2>
<p>All payments are handled by Apple through the App Store. To check which purchases you have, the app asks the App Store on your device. This stays between your device and Apple; we receive no payment details and neither your name nor your email address. Apple only gives us aggregated sales reports that don't identify you.</p>

<h2>Notifications, widgets and Live Activities</h2>
<p>Reminders and "session finished" notifications are scheduled locally on your device; no push server is involved. The widget and the Live Activity show data from the app, shared only between the app and its widget on your device.</p>

<h2>Anonymous usage statistics (TelemetryDeck)</h2>
<p>To learn which features help and whether people come back, the app sends anonymous usage events to TelemetryDeck (TelemetryDeck GmbH, Germany), for example "a 25-minute focus session was completed" or "a decoration was bought". Each event carries the app version, iOS version, device model, language, region and time zone, and a random ID the app creates only for this purpose. That ID is not linked to your Apple Account or to any identifier of your device, and TelemetryDeck hashes it again before storing it. Events never contain task names or anything else you type.</p>
<p>You can turn this off at any time in Settings → Privacy → Anonymous Statistics; the random ID and any events not yet sent are then deleted from your device. Legal basis: our legitimate interest in improving the app (Art. 6(1)(f) GDPR). <a href="https://telemetrydeck.com/privacy/">TelemetryDeck's privacy policy</a>.</p>

<h2>Crash reports (Sentry)</h2>
<p>If the app crashes, it sends a crash report to Sentry (Functional Software, Inc., USA) so we can find and fix the bug. The report says what crashed and where in the code, plus the app version, iOS version and device model. It contains no user ID, no screenshots, no task texts and no name. Your IP address is transmitted technically when sending, but not stored.</p>
<p>Crash reports use the same switch as the anonymous statistics: turn that off and no crash reports are sent either. Legal basis: our legitimate interest in an app that works (Art. 6(1)(f) GDPR). Transfers to the USA rely on the EU-US Data Privacy Framework or the EU Standard Contractual Clauses. <a href="https://sentry.io/privacy/">Sentry's privacy policy</a>.</p>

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
<p>Diese Bedingungen gelten für die iOS-App FocusLagoon, angeboten von {v("name", "VOR- UND NACHNAME")} (siehe <a href="impressum.html">Impressum</a>). Für die Nutzung gilt die <a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">Standard-Lizenzvereinbarung für Apps von Apple (EULA)</a>. Diese Seite ergänzt sie um Informationen zu Käufen in der App.</p>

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
<p>These terms apply to the iOS app FocusLagoon, offered by {v("name", "FULL NAME")} (see <a href="imprint.html">Imprint</a>). Your use of the app is governed by <a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">Apple's Standard Licensed Application End User License Agreement (EULA)</a>. This page adds information about in-app purchases.</p>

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
<p class="lead">Etwas klappt nicht, oder du hast eine Idee? Schreib mir, ich lese jede Nachricht.</p>
<div class="card">
<p><strong>E-Mail:</strong> {email_link()}</p>
<p class="stand">Hilfreich: dein iPhone-Modell, die iOS-Version und die App-Version (Einstellungen in FocusLagoon, ganz unten).</p>
</div>
<h2>Häufige Fragen</h2>
<details><summary>Wie stelle ich meine Käufe wieder her?</summary><p>Öffne in FocusLagoon die Einstellungen und tippe auf „Käufe wiederherstellen“. Du musst mit demselben Apple Account angemeldet sein, mit dem du gekauft hast.</p></details>
<details><summary>Wie kündige ich Lagoon Plus?</summary><p>In FocusLagoon unter Einstellungen → Abo verwalten, oder in den iPhone-Einstellungen: dein Name → Abonnements → FocusLagoon. Plus bleibt bis zum Ende des bezahlten Zeitraums aktiv.</p></details>
<details><summary>Wie bekomme ich mein Geld zurück?</summary><p>Erstattungen laufen über Apple, nicht über uns: <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</p></details>
<details><summary>Ich habe ein neues iPhone. Wie kommt mein Fortschritt mit?</summary><p>Schalte vorher in FocusLagoon unter Einstellungen die iCloud-Sicherung ein. Auf dem neuen Gerät mit demselben Apple Account kommt dein Fortschritt dann von selbst zurück.</p></details>
<details><summary>Ich bekomme keine Erinnerungen.</summary><p>Prüfe in den iPhone-Einstellungen unter Mitteilungen → FocusLagoon, ob Mitteilungen erlaubt sind, und ob ein Fokus-Modus sie gerade stummschaltet.</p></details>
<details><summary>Kann ich Perlen kaufen?</summary><p>Nein. Perlen verdienst du nur durch Fokussitzungen. Plus-Mitglieder bekommen doppelte Perlen und einmal im Monat ein Perlengeschenk.</p></details>
<details><summary>Wie lösche ich meine Daten?</summary><p>Einstellungen → Alle Daten zurücksetzen löscht deinen Fortschritt auf dem Gerät und in iCloud. Mehr dazu in der <a href="datenschutz.html">Datenschutzerklärung</a>.</p></details>
""",
    "en": f"""
<h1>Support</h1>
<p class="lead">Something not working, or got an idea? Write to me, I read every message.</p>
<div class="card">
<p><strong>Email:</strong> {email_link()}</p>
<p class="stand">Helpful: your iPhone model, iOS version and app version (FocusLagoon Settings, at the bottom).</p>
</div>
<h2>Frequently asked questions</h2>
<details><summary>How do I restore my purchases?</summary><p>Open Settings in FocusLagoon and tap "Restore Purchases". Make sure you're signed in with the Apple Account you bought with.</p></details>
<details><summary>How do I cancel Lagoon Plus?</summary><p>In FocusLagoon under Settings → Manage Subscription, or in the iPhone Settings app: your name → Subscriptions → FocusLagoon. Plus stays active until the end of the paid period.</p></details>
<details><summary>How do I get a refund?</summary><p>Refunds are handled by Apple, not by us: <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</p></details>
<details><summary>I got a new iPhone. How do I move my progress?</summary><p>Turn on iCloud Backup in FocusLagoon Settings first. On the new device, signed in to the same Apple Account, your progress comes back by itself.</p></details>
<details><summary>I don't get reminders.</summary><p>In the iPhone Settings app, check Notifications → FocusLagoon, and whether a Focus mode is silencing them.</p></details>
<details><summary>Can I buy pearls?</summary><p>No. Pearls are earned only through focus sessions. Plus members get double pearls and a monthly pearl gift.</p></details>
<details><summary>How do I delete my data?</summary><p>Settings → Reset All Data deletes your progress on the device and in iCloud. More in the <a href="privacy.html">Privacy Policy</a>.</p></details>
""",
}

# ---------------------------------------------------------------------------
# Imprint
# ---------------------------------------------------------------------------
IMPRINT = {
    "de": f"""
<h1>Impressum</h1>
<h2>Angaben gemäß § 5 DDG</h2>
<p>{address("de")}</p>
<h2>Kontakt</h2>
<p>E-Mail: {email_link()}</p>
<h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2>
<p>{v("name", "VOR- UND NACHNAME")}, Anschrift wie oben</p>
<h2>Verbraucherstreitbeilegung</h2>
<p>Wir sind nicht bereit und nicht verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>
""",
    "en": f"""
<h1>Imprint</h1>
<p class="stand">Legal notice required by German law (§ 5 DDG).</p>
<p>{address("en")}</p>
<h2>Contact</h2>
<p>Email: {email_link()}</p>
<h2>Consumer dispute resolution</h2>
<p>We are neither willing nor obliged to take part in dispute resolution proceedings before a consumer arbitration board.</p>
""",
}

META = {
    "home": {"de": ("FocusLagoon", "FocusLagoon: Pomodoro-Fokus-Timer mit Meeresfreunden für iPhone."), "en": ("FocusLagoon", "FocusLagoon: a Pomodoro focus timer with sea friends for iPhone.")},
    "privacy": {"de": ("Datenschutz", "Datenschutzerklärung der App FocusLagoon."), "en": ("Privacy Policy", "Privacy policy of the FocusLagoon app.")},
    "terms": {"de": ("Nutzungsbedingungen", "Nutzungsbedingungen und Abo-Bedingungen von FocusLagoon."), "en": ("Terms of Use", "Terms of use and subscription terms of FocusLagoon.")},
    "support": {"de": ("Support", "Hilfe und Kontakt für FocusLagoon."), "en": ("Support", "Help and contact for FocusLagoon.")},
    "imprint": {"de": ("Impressum", "Impressum von FocusLagoon."), "en": ("Imprint", "Imprint of FocusLagoon.")},
}

CONTENT = {"home": HOME, "privacy": PRIVACY, "terms": TERMS, "support": SUPPORT, "imprint": IMPRINT}

if __name__ == "__main__":
    for key, texts in CONTENT.items():
        for lang in ("de", "en"):
            title, desc = META[key][lang]
            page(key, lang, title, desc, texts[lang])
    missing = [k for k, val in OWNER.items() if not val]
    print("built", sum(2 for _ in CONTENT), "pages; placeholders left:", ", ".join(missing) or "none")
