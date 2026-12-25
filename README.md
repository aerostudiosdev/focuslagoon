# FocusLagoon website

Static site for the FocusLagoon iOS app, served by GitHub Pages at https://aerostudiosdev.github.io/focuslagoon/

The HTML pages are generated. Change texts or contact data in `tools/build.py`, then run `python3 tools/build.py`.

| Page | German | English |
| --- | --- | --- |
| Home | `/` | `/en/` |
| Privacy | `/datenschutz.html` | `/en/privacy.html` |
| Terms | `/nutzungsbedingungen.html` | `/en/terms.html` |
| Support | `/support.html` | `/en/support.html` |
| Imprint | `/impressum.html` | `/en/imprint.html` |

## How the home page is put together

Scrolling dives from the surface of the lagoon to the sea floor. Every station is a `.zone` with its own water: `--a` is the colour at its top, `--b` the one at its bottom and the next zone's `--a`.

| File | What it does |
| --- | --- |
| `tools/build.py` | Writes every page. Holds the text pages, the contact data and the switch `APP_LIVE` |
| `tools/home.py`, `tools/features.py` | The stations of the dive, German and English side by side |
| `tools/scenery.py` | Hills, waves, sand, rocks and corals drawn as SVG, coloured by the CSS |
| `tools/friends.json` | Names, homes, prices and lines of the friends |
| `assets/style.css` | What all pages share |
| `assets/dive.css`, `assets/night.css` | The home page, and all colours for the night |
| `assets/dive.js`, `assets/page.js`, `assets/talk.js` | Scrolling, the timer to try, friends that swim and answer; the same for the text pages |
| `assets/live.js`, `assets/rive/` | Plays the friends live in a worker, with the Rive runtime (2.61.0, MIT) hosted here |

Without JavaScript, or with Reduce Motion, the page shows stills of the same drawings instead.

## New drawings or screenshots

```bash
npm install --prefix tools                      # once
node tools/art.mjs ../FocusLagoon/assets        # friends, decor and worlds from the app
node tools/art.mjs --only shots --shots <folder with the raw screenshots>
python3 tools/build.py
node tools/art.mjs --only share                 # the picture for shared links, a photo of the finished page
python3 tools/build.py
```

The raw screenshots come from the app's `art/work/store-shots/raw-1.1` unless `--shots` names another folder; `shots` in `tools/art.json` says which ones the site shows. What isn't there keeps its old picture. The same step makes the icon in its three sizes.

`tools/art.json` lists which friends, decor and worlds the site uses. Add `--pick turtle,whale` to redraw only some of them.

Drawings made for 1.1 bring more with them: a night of their own, their own answer to a tap, and friends that look around and turn by themselves. `art.mjs` notices, writes a second still for the night and lists them in `tools/nights.json`; the pages pick the rest up on their own.

A place is put together from its backdrop, the moving water line and the seabed. The seabeds are finished drawings, one for the day and one for the night, in `tools/floors`. `liveDecor` in `tools/art.json` lists the decor that comes to life on the page; everything else stays a picture. What lives where it is always dark (`dark=True` in `home.py` and `features.py`) wears its night by day, too.

## What stays the way it is

- No cookies, nothing stored in the browser, no analytics and no request to any other server. The privacy policy promises it, so fonts, pictures and the Rive runtime with its WASM file all live in `assets/`.
- `main` is public the moment it is pushed. New versions are prepared on their own branch.
- Lighthouse for phones stays at 90 or more.
